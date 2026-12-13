"""Búsqueda de receptadores: estado real de las plazas, GPS y viajes."""
from types import SimpleNamespace as Datos
from unittest import TestCase
from unittest.mock import Mock, patch

from juego import buscar_aparcados as buscar, desguace


MODELO = {"id": "sedan", "nombre": "Sedán", "valor": 500}


def plaza(ident, x, y=0):
    return {"id": ident, "x": x, "y": y}


def mapa(ident, plazas=(), tren=None):
    return Datos(id=ident, nombre=ident, aparcados=plazas, lugares={"tren": tren} if tren else {},
                 barrio=lambda x, y: {"vehiculos": ["moto", "sedan", "desconocido"]})


def partida(actual):
    p = Datos(mundo=actual, cfg={"localizador_receptadores": True}, en_servidor=False, mapas={actual.id: actual}, j=Datos(veh=None, semilla=27), dia=10, mision=None,
              vehiculos=[], plazas_activas={}, plazas_usadas=set(), mis_lejos=[], modelos={"sedan": MODELO, "moto": {}},
              mt_en_calle=lambda ident: ident != "moto", pos=lambda: (0, 0), mapa_jugable=lambda ident: True,
              sis=Datos(mundo_abierto=Datos(cerrada=lambda ident: "")), prima_receptador=Mock(return_value=40),
              situar=Mock(return_value="Sedán a 5 metros"), fijar_gps=Mock(), decir=Mock(), app=Mock(),
              conexion_hacia=Mock(return_value=None), saltos_por_tierra=Mock(return_value=None))
    p.app.pila = [p, object()]
    p.app.cerrar.side_effect = p.app.pila.remove
    return p


class PruebasBuscarAparcados(TestCase):
    def test_usa_el_sorteo_de_la_calle_con_modelos_permitidos(self):
        actual = mapa("origen", [plaza("a", 50)])
        p = partida(actual)
        with patch.object(desguace, "modelo_de_plaza", return_value="sedan") as sorteo:
            self.assertEqual(list(buscar.plazas(p, actual, "sedan")), [(50, 0)])
        sorteo.assert_called_once_with(p, actual.aparcados[0], ["sedan"], "origen")
        self.assertFalse(p.vehiculos)
        self.assertFalse(p.plazas_usadas)

    def test_elige_el_mas_cercano_y_respeta_el_estado_de_las_plazas(self):
        actual = mapa("origen", [plaza("usada", 1), plaza("ocupada", 2), plaza("propia", 3), plaza("libre", 45)])
        p = partida(actual)
        p.plazas_usadas.add("usada")
        p.plazas_activas["ocupada"] = Datos()
        p.vehiculos.extend([
            Datos(modelo=MODELO, ia="aparcado", muerto=False, ocupado=False, tag=None, x=3, y=0, mio=True),
            Datos(modelo=MODELO, ia="aparcado", muerto=False, ocupado=True, tag=None, x=4, y=0),
            Datos(modelo=MODELO, ia="aparcado", muerto=True, ocupado=False, tag=None, x=5, y=0),
            Datos(modelo=MODELO, ia="aparcado", muerto=False, ocupado=False, tag=None, x=7, y=0),
        ])
        with patch.object(desguace, "modelo_aparcado", return_value="sedan") as sorteo:
            buscar.marcar(p, Datos(), MODELO)
        sorteo.assert_called_once_with(p, actual, actual.aparcados[-1])
        p.fijar_gps.assert_called_once_with(7, 0, "Sedán")
        self.assertEqual(p.app.pila, [p])

    def test_en_mision_no_busca_ni_toca_el_gps(self):
        p = partida(mapa("origen"))
        p.mision = {"id": "encargo"}
        with patch.object(buscar, "plazas") as plazas:
            buscar.marcar(p, Datos(), MODELO)
        plazas.assert_not_called()
        self.assertIn("misión", p.app.decir.call_args.args[0])
        p.app.son.assert_called_once_with("error")
        p.fijar_gps.assert_not_called()
        p.app.cerrar.assert_not_called()

    def test_sin_prima_no_busca(self):
        p = partida(mapa("origen"))
        p.prima_receptador.return_value = 0
        buscar.marcar(p, Datos(), MODELO)
        self.assertIn("prima", p.app.decir.call_args.args[0])
        p.fijar_gps.assert_not_called()

    def test_tren_prefiere_menos_saltos_y_desempata_desde_la_estacion(self):
        tren = Datos(tipo="tren", x=0, y=0, nombre="Estación de tren")
        p = partida(mapa("origen", tren=tren))
        p.mapas.update(lejos=mapa("lejos", [plaza("a", 3)], tren), cerca=mapa("cerca", [plaza("b", 30)], tren),
                       segunda=mapa("segunda", [plaza("c", 50)], tren))
        p.saltos_por_tierra.side_effect = lambda origen, destino: 2 if destino == "lejos" else 1
        with patch.object(desguace, "modelo_aparcado", return_value="sedan"):
            buscar.marcar(p, Datos(), MODELO)
        p.fijar_gps.assert_called_once_with(0, 0, "Estación de tren", radio=6)
        self.assertIn("en cerca hay aparcado", p.decir.call_args.args[0])

    def test_autobus_es_alternativa_por_tierra_si_no_hay_tren(self):
        bus = Datos(tipo="estacion", x=10, y=0, nombre="Estación de autobuses")
        p = partida(mapa("origen"))
        p.mundo.lugares["bus"] = bus
        p.mapas["Valle"] = mapa("Valle", [plaza("a", 1)])
        p.mapas["Valle"].lugares["bus"] = bus
        p.saltos_por_tierra.return_value = 1
        with patch.object(desguace, "modelo_aparcado", return_value="sedan"):
            buscar.marcar(p, Datos(), MODELO)
        p.fijar_gps.assert_called_once_with(10, 0, "Estación de autobuses", radio=6)
        self.assertIn("autobús", p.decir.call_args.args[0])

    def test_por_mar_anuncia_sin_tocar_el_gps(self):
        p = partida(mapa("origen"))
        p.mapas["Isla"] = mapa("Isla", [plaza("a", 1)])
        bus = Datos(tipo="estacion", x=0, y=0, nombre="Estación de autobuses")
        p.mundo.lugares["bus"] = p.mapas["Isla"].lugares["bus"] = bus
        p.conexion_hacia.return_value = Datos(tipo="embarcadero")
        with patch.object(desguace, "modelo_aparcado", return_value="sedan"):
            buscar.marcar(p, Datos(), MODELO)
        self.assertIn("Isla", p.app.decir.call_args.args[0])
        self.assertIn("por mar", p.app.decir.call_args.args[0])
        p.fijar_gps.assert_not_called()

    def test_no_promete_una_plaza_remota_bloqueada_por_un_coche_propio(self):
        p = partida(mapa("origen"))
        p.mapas["otra"] = mapa("otra", [plaza("a", 10)])
        p.mis_lejos.append({"mapa": "otra", "modelo": "sedan", "x": 11, "y": 1})
        with patch.object(desguace, "modelo_aparcado", return_value="sedan"):
            buscar.marcar(p, Datos(), MODELO)
        self.assertIn("No hay aparcado ningún vehículo del modelo Sedán", p.app.decir.call_args.args[0])
        p.app.son.assert_called_once_with("error")
        p.fijar_gps.assert_not_called()

    def test_sin_la_opcion_o_en_un_servidor_no_busca(self):
        for cambio in ({"cfg": {"localizador_receptadores": False}}, {"en_servidor": True}):
            p = partida(mapa("origen", [plaza("a", 5)]))
            for k, v in cambio.items():
                setattr(p, k, v)
            with patch.object(buscar, "plazas") as plazas:
                buscar.marcar(p, Datos(), MODELO)
            plazas.assert_not_called()
            p.app.son.assert_called_once_with("error")
            self.assertIn("no está disponible", p.app.decir.call_args.args[0])
            p.fijar_gps.assert_not_called()


# ---------------------------------------------------------------- en una partida de verdad
def _receptadores(robot, monkeypatch, **opciones):
    """Una partida con los receptadores ya conocidos y el menú abierto; devuelve la partida, el modelo y lo que suena."""
    import pygame
    from juego import tactica
    p = robot.nueva_partida()
    for k, v in opciones.items():
        p.cfg[k] = v
    p.tac()["receptadores"] = True
    sonados = []
    original = p.app.son
    monkeypatch.setattr(p.app, "son", lambda nombre, *a, **kw: (sonados.append(nombre), original(nombre, *a, **kw))[1])
    tactica.menu_receptadores(p)
    m = p.app.pila[-1]
    m.i = 0
    l, mo, _ = p.receptadores_hoy()[0]
    return p, m, mo, sonados, pygame.K_RETURN


def test_en_una_partida_intro_marca_el_mas_cercano_con_su_sonido(robot, monkeypatch):
    p, m, mo, sonados, intro = _receptadores(robot, monkeypatch)
    x, y = p.pos()
    v = p.crear_vehiculo(mo["id"], x + 3, y, 0)
    assert "Intro marca en el GPS" in m.opciones[0].ayuda
    robot.tecla(intro)
    assert p.gps is not None and p.app.pila[-1] is p
    assert buscar.math.dist(p.gps["dest"], (x, y)) <= buscar.math.dist((v.x, v.y), (x, y)) + 0.01
    assert "notificacion" in sonados and "error" not in sonados
    assert "GPS marcado al más cercano" in robot.dicho()


def test_en_una_partida_sin_la_opcion_intro_no_hace_nada(robot, monkeypatch):
    p, m, mo, sonados, intro = _receptadores(robot, monkeypatch, localizador_receptadores=False)
    assert m.opciones[0].accion is None and "Intro marca en el GPS" not in m.opciones[0].ayuda
    gps = p.gps
    robot.tecla(intro)
    assert p.gps is gps and "notificacion" not in sonados and p.app.pila[-1] is m


def test_en_una_partida_durante_una_mision_suena_el_error(robot, monkeypatch):
    p, m, mo, sonados, intro = _receptadores(robot, monkeypatch)
    p.mision = {"id": "prueba"}
    gps = p.gps
    robot.tecla(intro)
    p.mision = None
    assert "error" in sonados and p.gps is gps and "durante una misión" in robot.dicho()
