"""Los vehículos eléctricos y la puerta del autobús (issue 169): el taxi, el turismo y el autobús eléctricos, por la calle,
en la parada de taxis y en la estación de autobuses; su batería con el combustible (puntos de carga, bidón, asistencia y
carga en casa); y la puerta neumática en todos los autobuses. Con una partida de verdad."""
import pygame

from juego import ficha_vehiculo, menus_juego, motos, vehiculos_calle as VC, vehiculos_electricos as EL
from juego import combustible as C
from juego.config import POR_DEFECTO
from juego.menus import Opcion
from ayudas import al_juego, elegir, partida, texto

NUEVOS = ("taxi_electrico", "coche_electrico", "autobus_electrico")


def _oir(p):
    sonados = []
    original = p.son

    def son(nombre, *a, **kw):
        sonados.append(nombre)
        return original(nombre, *a, **kw)
    p.son = son
    return sonados


def _ir(p, lid):
    l = p.lugares[lid]
    p.teletransportar(l.x, l.y)
    return l


def _opciones(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def test_los_tres_existen_con_sus_marcas(robot):
    p = partida(robot)
    for m in NUEVOS:
        mo = p.modelos[m]
        assert EL.electrico(mo) and mo["deposito"] and mo["desc"] and not motos.dos_ruedas(mo) and not motos.puede_caer(mo), m
    assert p.modelos["taxi_electrico"]["trabajo"] == "taxi" and p.modelos["autobus_electrico"]["trabajo"] == "autobus"
    assert p.modelos["coche_electrico"]["precio"] > 0 and "coche_electrico" in p.lug("concesionario").get("modelos")
    assert not p.modelos["taxi_electrico"].get("precio") and not p.modelos["autobus_electrico"].get("precio")      # de oficio, como el taxi y el autobús
    assert VC.clase_de(p.modelos["autobus_electrico"])["id"] == "pesado" and VC.clase_de(p.modelos["coche_electrico"])["id"] == "turismo"
    assert EL.electrico(p.modelos["moto_electrica"]) and motos.dos_ruedas(p.modelos["moto_electrica"])     # la moto eléctrica sigue siendo una moto
    # las opciones nuevas, de serie
    for k in ("electricos_calle", "carga_en_casa", "puerta_autobus"):
        assert POR_DEFECTO[k] is True
    assert "Eléctrico, con una batería de 75 kilovatios hora" in ficha_vehiculo.ficha(p.modelos["coche_electrico"])


def test_salen_por_la_calle_con_su_opcion(robot):
    p = partida(robot)
    l = _ir(p, "parada_taxi")                                    # en el Centro
    x, y = p.pos()
    en_barrio = [i for i in p.mundo.barrio(x, y)["vehiculos"] if i in p.modelos and p.mt_en_calle(i)]
    assert set(NUEVOS) <= set(en_barrio), en_barrio
    for mid in ("monteferro", "san_lucero"):
        assert any("taxi_electrico" in b["vehiculos"] for b in p.mapas[mid].barrios)
    p.cfg["electricos_calle"] = False
    assert not any(p.mt_en_calle(i) for i in NUEVOS) and p.mt_en_calle("taxi") and p.mt_en_calle("autobus")
    p.cfg["electricos_calle"] = True
    # el tráfico de verdad: al poblar el Centro salen eléctricos
    import random
    random.seed(7)
    vistos = set()
    for _ in range(25):
        for v in [v for v in p.vehiculos if v is not p.j.veh]:
            p.quitar_vehiculo(v)
        p.plazas_activas.clear()
        p.plazas_usadas.clear()
        p.t_poblar = 0
        robot.frames(2)
        vistos |= {v.modelo["id"] for v in p.vehiculos}
    assert vistos & set(NUEVOS), (l.nombre, vistos)


def test_el_autobus_electrico_en_la_estacion(robot):
    p = partida(robot)
    _ir(p, "estacion_pb")
    menus_juego.lugar(p, p.lugares["estacion_pb"])
    ops = _opciones(robot)
    assert any(t.startswith("Coger autobús urbano y empezar a trabajar") for t in ops), ops
    elegir(robot, "Coger autobús urbano eléctrico y empezar a trabajar")
    robot.saltar_dialogos()
    assert p.j.veh is not None and p.j.veh.modelo["id"] == "autobus_electrico" and p.trabajo and p.trabajo["tipo"] == "autobus"


def test_el_taxi_electrico_en_la_parada(robot):
    p = partida(robot, dinero=500)
    l = _ir(p, "parada_taxi")
    menus_juego.lugar(p, l)
    elegir(robot, "Alquilar taxi eléctrico para trabajar de taxista")
    al_juego(robot)
    taxis = [v for v in p.vehiculos if v.modelo["id"] == "taxi_electrico" and getattr(v, "alquilado", False)]
    assert len(taxis) == 1 and taxis[0].propio and p.j.dinero == 500 - p.precio("alquiler_taxi", 40)
    assert "Tu taxi eléctrico de alquiler te espera en la calle" in robot.dicho()


def test_la_puerta_suena_en_las_paradas_de_todos_los_autobuses(robot):
    p = partida(robot)
    for modelo in ("autobus_electrico", "autobus"):
        al_juego(robot)
        p.cfg["puerta_autobus"] = True
        _ir(p, "estacion_pb")
        if modelo == "autobus":
            menus_juego.lugar(p, p.lugares["estacion_pb"])
            elegir(robot, "Coger autobús urbano y empezar a trabajar")
        else:
            menus_juego.lugar(p, p.lugares["estacion_pb"])
            elegir(robot, "Coger autobús urbano eléctrico y empezar a trabajar")
        robot.saltar_dialogos()
        v = p.j.veh
        assert v.modelo["id"] == modelo and p.trabajo["tipo"] == "autobus"
        robot.frames(30 * 3)                                     # la puerta al subir: se abre y se cierra
        sonados = _oir(p)
        parada = p.trabajo["lugar"]
        v.x, v.y, v.vel = parada.x, parada.y, 0.0
        robot.frames(30 * 5)
        abrir, cerrar = EL.sonido("sonido_puerta_abrir"), EL.sonido("sonido_puerta_cerrar")
        assert abrir in sonados and cerrar in sonados and "paso_npc" in sonados, (modelo, sonados)
        assert sonados.index(abrir) < sonados.index("paso_npc") < len(sonados) - 1 - sonados[::-1].index(cerrar)
        assert "puerta_coche" not in sonados and p.trabajo["n"] >= 1 and "Parada hecha" in robot.dicho(), robot.dicho()[-400:]
        p.terminar_trabajo("")
        p.salir_vehiculo(forzado=True)
        robot.frames(30 * 3)
    # con la opción quitada, como antes: una puerta de coche por cada viajero
    v = p.crear_vehiculo("autobus", p.j.x + 3, p.j.y, 0, "aparcado")
    p.cfg["puerta_autobus"] = False
    sonados = _oir(p)
    p.pas_trabajo(v, "autobus")
    robot.frames(30 * 4)
    assert EL.sonido("sonido_puerta_abrir") not in sonados and sonados.count("puerta_coche") >= 1


def test_al_subir_y_en_el_autobus_entre_localidades(robot):
    from juego import pantallas
    p = partida(robot)
    robot.app.cfg["viajes_trayecto"] = True
    sonados = _oir(p)
    x, y = p.pos()
    v = p.crear_vehiculo("autobus_electrico", x + 2, y, 0, "aparcado")
    v.propio = True
    p.son_puerta(v)
    robot.frames(30 * 3)
    assert sonados.count(EL.sonido("sonido_puerta_abrir")) == 1 and sonados.count(EL.sonido("sonido_puerta_cerrar")) == 1
    # el autobús de la estación, como viajero
    app = robot.app
    oidos = []
    original = app.mez.sonar
    app.mez.sonar = lambda n, **kw: (oidos.append(n), original(n, **kw))[1]
    try:
        pantallas.viajar(app, 8.0, lambda: None, autobus=True, destino="San Lucero")
        robot.frames(30 * 3)
        assert isinstance(app.pila[-1], pantallas.Viaje)
        assert oidos[:3].count(EL.sonido("sonido_puerta_abrir")) == 1 and EL.sonido("sonido_puerta_cerrar") in oidos and "puerta_coche" not in oidos
    finally:
        app.mez.sonar = original
    al_juego(robot)


def test_la_bateria_con_el_combustible(robot):
    p = partida(robot, dinero=1000, combustible=True)
    l = _ir(p, "gasolinera")
    x, y = p.pos()
    v = p.crear_vehiculo("coche_electrico", x + 2, y, 0, "aparcado")
    v.propio = True
    v.litros = 15.0
    robot.tecla(pygame.K_f)
    robot.saltar_dialogos()
    assert p.j.veh is v, robot.dicho()
    assert "Batería al 20 por ciento, 15 kilovatios hora" in p.combustible_txt(v)
    # un bidón no le sirve
    p.j.objetos["bidon"] = 1
    p.usar_bidon()
    assert p.j.objetos["bidon"] == 1 and "no lleva gasolina, sino batería" in robot.dicho()
    # el punto de carga de la gasolinera, sin bajarte
    menus_juego.lugar(p, l)
    ops = _opciones(robot)
    assert any(t.startswith("Cargar del todo la batería de Voltio Sereno") for t in ops) and "Cargar diez kilovatios hora: 4 euros" in ops, ops
    elegir(robot, "Cargar del todo la batería")
    assert v.litros == C.capacidad(v) == 75 and p.j.dinero == 1000 - int(round(60 * EL.AJ("precio_kwh")))
    assert "Cargas 60 kilovatios hora en Voltio Sereno" in robot.dicho()
    al_juego(robot)
    # sin batería no arranca
    v.vel = 0.0
    v.litros = 0.0
    v.motor_apagado = True
    p.alternar_motor()
    assert "No arranca: la batería está vacía." in robot.dicho()


def test_se_cargan_en_el_garaje_de_casa(robot):
    p = partida(robot, combustible=True)
    casa = next(lid for lid in p.j.propiedades if p.lugares.get(lid) is not None and p.lugares[lid].tipo == "casa")
    l = p.lugares[casa]
    p.j.garajes[casa] = [{"modelo": "coche_electrico", "nombre": "Voltio Sereno", "salud": 115, "litros": 10.0},
                         {"modelo": "sedan", "nombre": "Atlas sedán", "salud": 120, "litros": 5.0}]
    _ir(p, casa)
    menus_juego.lugar(p, l)
    elegir(robot, "Descansar ocho horas")
    assert p.j.garajes[casa][0]["litros"] == 75 and p.j.garajes[casa][1]["litros"] == 5.0
    assert "Voltio Sereno se ha cargado del todo" in robot.dicho()
    al_juego(robot)
    # sin la opción, no
    p.cfg["carga_en_casa"] = False
    p.j.garajes[casa][0]["litros"] = 10.0
    menus_juego.lugar(p, l)
    elegir(robot, "Descansar ocho horas")
    assert p.j.garajes[casa][0]["litros"] == 10.0
    al_juego(robot)


def test_solo_sin_conexion_y_la_huella_no_cambia(robot):
    """En un servidor no existen: ni en el tráfico, ni en el concesionario, la parada o la estación, ni en el mundo que
    se manda al servidor; la huella del mundo es la de antes."""
    import json
    import os
    from juego import enlinea, epocas, mundo as M, rutas
    p = partida(robot)
    assert all(p.modelos[m].get("solo_sin_conexion") for m in NUEVOS)
    assert all(epocas.se_vende_aqui(p, p.modelos[m], "vehiculo") for m in NUEVOS) and p.otros_vehiculos_oficio(p.lugares["estacion_pb"])
    p.en_servidor = True
    try:
        assert not any(p.mt_en_calle(m) for m in NUEVOS) and p.mt_en_calle("taxi") and p.mt_en_calle("autobus")
        assert not epocas.se_vende_aqui(p, p.modelos["coche_electrico"], "vehiculo") and epocas.se_vende_aqui(p, p.modelos["sedan"], "vehiculo")
        assert p.otros_vehiculos_oficio(p.lugares["estacion_pb"]) == [] and p.otros_vehiculos_oficio(p.lugares["parada_taxi"]) == []
        assert not any(t.startswith("Coger autobús urbano eléctrico") for t in
                       [texto(o) for o in p.opciones_vehiculo_oficio(p.lugares["estacion_pb"], Opcion, lambda: None)])
    finally:
        p.en_servidor = False
    d = M.cargar_datos(traducir=False)
    assert enlinea.huella_datos(d) == "1d0b33876ae40ff3"
    with open(os.path.join(rutas.base(), "servidor", "mundo.json"), encoding="utf-8") as f:
        mundo = json.load(f)
    assert mundo["huella"] == "1d0b33876ae40ff3"
    assert not any(m in c.get("coches", []) for c in mundo["mapas"].values() for m in NUEVOS)
