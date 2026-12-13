from types import SimpleNamespace as Datos
from unittest import TestCase
from unittest.mock import Mock, patch

from juego import almacenes_locales as almacen, gestion_locales as gestion


class PruebasGestionLocales(TestCase):
    def setUp(self):
        self.local = Datos(id="local", mapa="puerto", nombre="Tienda")
        self.e = {"genero": {"bebidas": 2}}
        self.st = Datos(politicas={"local": {"activa": True, "minimo": 3, "objetivo": 8, "tope_diario": 60, "reserva": 100}},
                        reservas={"local": 50}, gastos={}, incidencias={}, repartos=[], fondo_comun=20, almacenes={}, vehiculos_reparto={})
        cliente = Datos(_empresa=lambda l: (None, None, None, True), en_camino=lambda l: [r for r in self.st.repartos if r["local"] == l.id],
                        negocios=lambda: [(self.local, self.e)], con_repartidor=lambda: False, activa=lambda: True, _pedir=Mock())
        self.p = Datos(en_servidor=False, j=Datos(clientela=self.st, banco=1000, dinero=120), sis=Datos(clientela=cliente), dia=5, reloj=0)
        self.seccion = [({"id": "bebidas", "nombre": "Bebidas"}, [{"precio": 20}])]

    def test_el_encargado_no_saca_de_la_cuenta_ni_del_bolsillo(self):
        self.st.fondo_comun = 5
        with patch.object(gestion, "secciones", return_value=self.seccion), patch.object(gestion, "precio_genero", return_value=10):
            gestion.revisar(self.p, self.local, self.e, 7200)
        self.assertEqual(self.st.incidencias["local"], "caja")
        self.assertEqual((self.p.j.banco, self.p.j.dinero, self.st.reservas["local"], self.st.fondo_comun), (1000, 120, 50, 5))
        self.assertEqual(self.e["genero"]["bebidas"], 2)

    def test_la_reserva_y_el_limite_diario_son_por_local(self):
        self.assertEqual(gestion.reserva_al_liquidar(self.p, "local", 70), 20)
        with patch.object(gestion, "secciones", return_value=self.seccion), patch.object(gestion, "precio_genero", return_value=10):
            gestion.revisar(self.p, self.local, self.e, 7200)
            self.assertEqual(self.e["genero"]["bebidas"], 8)
            self.e["genero"]["bebidas"] = 3
            gestion.revisar(self.p, self.local, self.e, 7260)
        self.assertEqual(self.st.reservas["local"], 40)
        self.assertEqual(self.st.gastos["local"], (5, 60))
        self.assertEqual(self.st.incidencias["local"], "tope")

    def test_aporte_es_manual_y_no_permita_saldo_negativo(self):
        self.assertTrue(gestion.aportar(self.p, "banco", 75))
        self.assertTrue(gestion.aportar(self.p, "dinero", 20))
        self.assertFalse(gestion.aportar(self.p, "dinero", 101))
        self.assertEqual((self.p.j.banco, self.p.j.dinero, self.st.fondo_comun), (925, 100, 115))

    def test_deposito_compra_con_saldo_y_respeta_capacidad(self):
        self.assertTrue(almacen.configurar(self.p, "puerto", 10))
        with patch.object(almacen, "catalogo", return_value={"bebidas": ("Bebidas", 3)}):
            self.assertEqual(almacen.comprar(self.p, "puerto", "bebidas", 6, 18), "")
            self.assertTrue(almacen.comprar(self.p, "puerto", "bebidas", 5, 15))
        self.assertEqual(self.st.almacenes["puerto"]["stock"], {"bebidas": 6})
        self.assertEqual(self.st.fondo_comun, 2)
        self.assertFalse(almacen.configurar(self.p, "puerto", 5))

    def test_traslado_resta_stock_y_reserva_el_vehiculo(self):
        self.st.fondo_comun = 100
        self.st.almacenes["puerto"] = {"capacidad": 20, "stock": {"bebidas": 9}}
        with patch.object(gestion, "secciones", return_value=self.seccion), patch.object(almacen, "vehiculos", return_value=[(3, "Furgoneta", 40)]), patch.dict(
                "sys.modules", {"juego.dependiente": Datos(AJ=Datos(entero=lambda _: 8))}):
            self.assertTrue(almacen.asignar(self.p, "puerto", 3))
            oferta = almacen.cotizar_envio(self.p, self.local, self.e, "bebidas", 3)
            self.assertEqual(oferta[:4], (15, 3, 15, 0))
            self.assertEqual(almacen.enviar(self.p, "local", "bebidas", 3, oferta), "")
            self.assertEqual(almacen.cotizar(self.p, self.local, self.e, "bebidas", 2), (20, None))
            self.assertEqual(almacen.cotizar(self.p, self.local, self.e, "bebidas", 4), (20, None))
            self.e["genero"]["bebidas"] = 15
            self.assertIsNone(almacen.cotizar(self.p, self.local, self.e, "bebidas", 4))
            self.e["genero"]["bebidas"] = 2
        self.assertEqual(self.st.almacenes["puerto"]["stock"], {"bebidas": 6})
        self.assertEqual((self.st.reservas["local"], self.st.fondo_comun, self.st.gastos["local"]), (35, 100, (5, 15)))
        self.assertEqual(self.st.repartos[0]["sumar"], {"bebidas": 3})

    def test_guardado_antiguo_no_activa_politicas_ni_pierde_pedidos(self):
        from juego.estado_evolucion import EstadoClientela
        e = EstadoClientela()
        encargo = {"local": "local", "llega": 8000, "llenar": {"bebidas": 8}, "empresa": "Flete"}
        e.de_dict({"cl_repartos": [encargo]})
        self.assertEqual(e.politicas, {})
        self.assertEqual(e.fondo_comun, 0)
        self.assertEqual(e.repartos, [encargo])
        e.reservas["local"] = 37
        e.vehiculos_reparto["puerto"] = 3
        nuevo = EstadoClientela()
        nuevo.de_dict(e.a_dict())
        self.assertEqual(nuevo.reservas, {"local": 37})
        self.assertEqual(nuevo.vehiculos_reparto, {"puerto": 3})
        self.assertEqual(nuevo.repartos, [encargo])

    def test_doble_asignacion_no_mueve_el_vehiculo_de_otro_almacen(self):
        self.st.almacenes["puerto"] = {"capacidad": 20, "stock": {}}
        self.st.vehiculos_reparto["otro"] = 3
        with patch.object(almacen, "vehiculos", return_value=[(3, "Furgoneta", 40)]):
            self.assertFalse(almacen.asignar(self.p, "puerto", 3))
        self.assertEqual(self.st.vehiculos_reparto, {"otro": 3})

    def test_no_se_cobra_cuando_cambia_la_oferta(self):
        self.st.almacenes["puerto"] = {"capacidad": 20, "stock": {"bebidas": 8}}
        with patch.object(almacen, "cotizar", return_value=(20, None)):
            self.assertTrue(almacen.enviar(self.p, "local", "bebidas", 3, (15, 3)))
        self.assertEqual(self.st.fondo_comun, 20)
        self.assertEqual(self.st.almacenes["puerto"]["stock"], {"bebidas": 8})
        self.assertEqual(self.st.repartos, [])

    def test_pedido_manual_recotiza_y_no_repite_cargo(self):
        self.st.reservas["local"] = 70
        with patch.object(gestion, "secciones", return_value=self.seccion), patch.object(gestion, "precio_genero", return_value=10):
            cotizacion = gestion.cotizar(self.p, self.local, self.e, "bebidas", 7200, manual=True)
            self.assertEqual(cotizacion, (6, 60, ""))
            self.assertEqual(gestion.pedir(self.p, self.local, self.e, "bebidas", 7200, cotizacion, manual=True), "")
            self.assertEqual(gestion.pedir(self.p, self.local, self.e, "bebidas", 7200, cotizacion, manual=True), "cambio")
        self.assertEqual(self.st.reservas["local"], 10)
        self.assertEqual(self.st.gastos["local"], (5, 60))

    def test_reserva_primero_y_caja_comun_solo_por_la_diferencia(self):
        with patch.object(gestion, "secciones", return_value=self.seccion), patch.object(gestion, "precio_genero", return_value=10):
            gestion.revisar(self.p, self.local, self.e, 7200)
        self.assertEqual((self.st.reservas["local"], self.st.fondo_comun, self.st.gastos["local"]), (0, 10, (5, 60)))
        self.assertEqual((self.p.j.banco, self.p.j.dinero), (1000, 120))

    def test_segundo_vehiculo_asignado_cubre_reparto_simultaneo(self):
        self.st.almacenes["puerto"] = {"capacidad": 20, "stock": {"bebidas": 9}}
        self.st.repartos.append({"local": "otra", "vehiculo": 3})
        with patch.object(gestion, "secciones", return_value=self.seccion), patch.object(almacen, "vehiculos", return_value=[(3, "Pickup", 25), (4, "Furgoneta", 40)]), patch.dict(
                "sys.modules", {"juego.dependiente": Datos(AJ=Datos(entero=lambda _: 8))}):
            self.assertTrue(almacen.asignar(self.p, "puerto", 3))
            self.assertTrue(almacen.asignar(self.p, "puerto", 4))
            self.assertFalse(almacen.quitar(self.p, "puerto", 3))
            self.assertEqual(almacen.cotizar(self.p, self.local, self.e, "bebidas", 3), (15, 4))
