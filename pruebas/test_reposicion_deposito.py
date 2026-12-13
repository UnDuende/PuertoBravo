from types import SimpleNamespace as Datos
from unittest import TestCase
from unittest.mock import Mock, patch

from juego import almacenes_locales as almacen, gestion_locales as gestion


class ReposicionDesdeAlmacen(TestCase):
    def setUp(self):
        self.local = Datos(id="local", mapa="puerto", nombre="Tienda")
        self.e = {"genero": {"bebidas": 2}}
        self.st = Datos(politicas={"local": {"activa": True, "minimo": 3, "objetivo": 8, "tope_diario": 60, "reserva": 100}},
                        reservas={"local": 50}, gastos={}, incidencias={}, repartos=[], fondo_comun=100,
                        almacenes={"puerto": {"capacidad": 100, "stock": {"bebidas": 9}}}, vehiculos_reparto={})
        self.cliente = Datos(_empresa=lambda l: (None, None, None, True), en_camino=lambda l: [r for r in self.st.repartos if r["local"] == l.id],
                             negocios=lambda: [(self.local, self.e)], con_repartidor=lambda: False, activa=lambda: True, _pedir=Mock())
        self.p = Datos(en_servidor=False, j=Datos(clientela=self.st, banco=1000, dinero=120), sis=Datos(clientela=self.cliente), dia=5, reloj=0)
        self.seccion = [({"id": "bebidas", "nombre": "Bebidas"}, [{"precio": 20}])]
        self.patches = [patch.object(gestion, "secciones", return_value=self.seccion),
                        patch.object(gestion, "precio_genero", return_value=10),
                        patch.object(almacen, "vehiculos", return_value=[(3, "Furgoneta", 40)]),
                        patch.dict("sys.modules", {"juego.dependiente": Datos(AJ=Datos(entero=lambda _: 8))})]
        for x in self.patches:
            self.enterContext(x)

    def test_solo_flete_y_reserva_primero(self):
        gestion.revisar(self.p, self.local, self.e, 7200)
        r, = self.st.repartos
        self.assertEqual((r["sumar"], r["origen"], r["llega"], r["empresa"]), ({"bebidas": 6}, "puerto", 7260, "Reparto contratado"))
        self.assertEqual(self.st.almacenes["puerto"]["stock"], {"bebidas": 3})
        self.assertEqual((self.st.reservas["local"], self.st.fondo_comun), (30, 100))   # 20 de flete, todo de la reserva
        self.assertEqual(self.st.gastos["local"], (5, 20))
        self.assertEqual(self.e["genero"], {"bebidas": 2})                              # llega en camino, no al instante
        self.cliente._pedir.assert_not_called()                                        # nunca compra afuera
        self.assertEqual((self.p.j.banco, self.p.j.dinero), (1000, 120))
        self.assertNotIn("local", self.st.incidencias)

    def test_flete_con_flota_propia_rebajado(self):
        self.assertTrue(almacen.asignar(self.p, "puerto", 3))
        gestion.revisar(self.p, self.local, self.e, 7200)
        r, = self.st.repartos
        self.assertEqual((r["empresa"], r["vehiculo"]), ("Tu reparto", 3))
        self.assertEqual((self.st.reservas["local"], self.st.fondo_comun), (35, 100))   # flete 15 con rebaja propia

    def test_reserva_corta_caja_comun_cubre(self):
        self.st.reservas["local"] = 5
        gestion.revisar(self.p, self.local, self.e, 7200)
        self.assertEqual((self.st.reservas["local"], self.st.fondo_comun), (0, 85))     # 5 reserva + 15 común... flete 20: 5+15
        self.assertEqual(self.st.gastos["local"], (5, 20))

    def test_almacen_vacio_no_compra_afuera(self):
        self.st.almacenes["puerto"]["stock"] = {}
        gestion.revisar(self.p, self.local, self.e, 7200)
        self.assertEqual(self.st.incidencias["local"], "almacen")
        self.assertEqual((self.st.repartos, self.st.reservas["local"], self.st.fondo_comun, self.e["genero"]["bebidas"]), ([], 50, 100, 2))
        self.cliente._pedir.assert_not_called()

    def test_parcial_avisa_y_no_duplica(self):
        self.st.almacenes["puerto"]["stock"] = {"bebidas": 4}
        gestion.revisar(self.p, self.local, self.e, 7200)
        self.assertEqual(self.st.incidencias["local"], "almacen_parcial")
        r, = self.st.repartos
        self.assertEqual(r["sumar"], {"bebidas": 4})
        self.assertEqual(self.st.almacenes["puerto"]["stock"], {})
        gestion.revisar(self.p, self.local, self.e, 7260)                               # ya viene en camino: no pide dos veces
        self.assertEqual(len(self.st.repartos), 1)
        self.assertEqual(self.st.gastos["local"], (5, 20))

    def test_tope_y_fondos_cubren_flete(self):
        self.st.politicas["local"]["tope_diario"] = 15
        gestion.revisar(self.p, self.local, self.e, 7200)
        self.assertEqual(self.st.incidencias["local"], "tope")
        self.assertEqual((self.st.repartos, self.st.reservas["local"], self.st.fondo_comun), ([], 50, 100))
        self.st.politicas["local"]["tope_diario"] = 60
        self.st.reservas["local"] = 0
        self.st.fondo_comun = 10
        gestion.revisar(self.p, self.local, self.e, 7200)
        self.assertEqual(self.st.incidencias["local"], "caja")
        self.assertEqual(self.st.repartos, [])

    def test_cambio_en_almacen_anula_sin_cobrar(self):
        ahora = 7200
        oferta = gestion.cotizar(self.p, self.local, self.e, "bebidas", ahora, manual=True)
        self.assertEqual(oferta, (6, 20, ""))
        self.st.almacenes["puerto"]["stock"]["bebidas"] = 1
        self.assertEqual(gestion.pedir(self.p, self.local, self.e, "bebidas", ahora, oferta, manual=True), "cambio")
        self.assertEqual((self.st.repartos, self.st.fondo_comun, self.st.reservas["local"]), ([], 100, 50))
        self.assertEqual(self.st.almacenes["puerto"]["stock"], {"bebidas": 1})

    def test_no_hay_excepcion_que_convierta_el_porte_en_compra(self):
        self.st.politicas["local"]["tope_diario"] = 15
        self.assertEqual(gestion.cotizar_excepcion(self.p, self.local, self.e, "bebidas", 7200), (None, "tope"))
        self.assertEqual(self.st.almacenes["puerto"]["stock"], {"bebidas": 9})
        self.assertEqual((self.st.repartos, self.st.reservas["local"], self.st.fondo_comun), ([], 50, 100))
        self.cliente._pedir.assert_not_called()

    def test_sin_almacen_compra_al_proveedor_como_antes(self):
        self.st.almacenes = {}
        gestion.revisar(self.p, self.local, self.e, 7200)
        self.assertEqual(self.e["genero"]["bebidas"], 8)                                # sin repartidor: suma directa
        self.assertEqual((self.st.reservas["local"], self.st.fondo_comun), (0, 90))     # 50 reserva + 10 común del coste 60
