"""Lo que ponen los subsistemas en el menú de cada sitio (oficios_jugados.extras: los oficios, los deportes, los
alquileres, la familia...) sale en todos los sitios de todos los mapas, sea cual sea el camino por el que el sitio abre su
menú (menus_lugar._menu_lugar, menus_lugares._menu, ocio.menu_lugar o uno propio), y una sola vez. Y lo que promete el
manual: el coche de alquiler en las estaciones y los aeropuertos, la bici y el scooter en la plaza Mayor y en las pistas
de la Playa Dorada, la moto de agua en los embarcaderos, el fútbol en el club y en el polideportivo, el hipódromo con sus
apuestas y la equitación, y montar a caballo en los cotos y en la granja."""
import pygame

from ayudas import partida, al_juego, texto, elegir
from juego import alquileres as AL, deportes as DP, encuentros, menus_juego, oficios_jugados
from juego.menus import Menu


def _abierto(robot, monkeypatch, **opciones):
    """Una partida con dinero en la que todo sitio está abierto: sin horarios ni misiones que lo cierren."""
    p = partida(robot, dinero=100000, **opciones)
    monkeypatch.setattr(encuentros, "local_abierto", lambda p, l: (True, ""))
    monkeypatch.setattr(type(p), "lugar_abierto", lambda self, l: True)
    monkeypatch.setattr(type(p), "mus_abierto", lambda self, m: True)       # ni el día de descanso de los museos
    return p


def _entrar(robot, p, l):
    """Entra en el sitio a pie, como al pulsar Intro en la puerta. Devuelve el menú que queda arriba, o None."""
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.teletransportar(l.x, l.y)
    menus_juego.lugar(p, l)
    robot.frames(1)
    arriba = robot.app.pila[-1]
    return arriba if isinstance(arriba, Menu) and arriba is not p else None


def _textos(m):
    return [texto(o) for o in m.opciones]


def test_lo_de_los_subsistemas_sale_una_vez_en_cada_sitio_de_cada_mapa(robot, monkeypatch):
    p = _abierto(robot, monkeypatch, vida_realista=False)
    faltan, repetidas, sin_menu = [], [], []
    vistos = 0
    for l in list(p.lugares.values()):
        m = _entrar(robot, p, l)
        esperadas = [texto(o) for o in oficios_jugados.extras(p, l)]
        if m is None:
            if esperadas and l.tipo != "muelle":                 # a un muelle del mar se llega en barco: a pie solo se oye
                sin_menu.append((l.mapa, l.id, esperadas))
        elif m.escapable:
            vistos += 1
            t = _textos(m)
            faltan += [(l.mapa, l.id, e) for e in esperadas if e not in t]
            repetidas += [(l.mapa, l.id, x) for x in set(t) if t.count(x) > 1]
        al_juego(robot)
    assert vistos > 400 and len({l.mapa for l in p.lugares.values()}) > 10
    assert not faltan, faltan
    assert not sin_menu, sin_menu
    assert not repetidas, repetidas


def test_lo_que_promete_el_manual_sale_en_su_sitio(robot, monkeypatch):
    p = _abierto(robot, monkeypatch, vida_realista=False)
    coche, bici, scooter = "Alquilar un coche de alquiler:", "Alquilar una bici de alquiler:", "Alquilar un scooter de alquiler:"
    promesas = {l.id: [coche] for l in p.lugares.values() if l.tipo in ("tren", "aeropuerto")}
    promesas.update({l.id: ["Alquilar una moto de agua:"] for l in p.lugares.values() if l.tipo == "embarcadero" and p.lug(l.get("a_lugar"))})
    promesas.update({"plaza_mayor": [bici, scooter], "pistas_playa": [bici, scooter, "Jugar al tenis"],
                     "club_deportivo_pb": ["Jugar un partido de fútbol con amigos", "Apuntarte a la liga del barrio:"],
                     "sl_gimnasio": ["Jugar un partido de fútbol con amigos", "Apuntarte a la liga del barrio:"],
                     "hipodromo": ["Apostar a las carreras de caballos", "Una clase de equitación:", "Comprar un caballo:"]})
    assert len([k for k, v in promesas.items() if v == [coche]]) >= 15
    mal = []
    for ident, quiere in promesas.items():
        m = _entrar(robot, p, p.lugares[ident])
        t = _textos(m) if m else []
        mal += [(ident, q, t) for q in quiere if sum(x.startswith(q) for x in t) != 1]
        al_juego(robot)
    assert not mal, mal
    p.j.deportes.caballo = {"n": "Lucero", "forma": 80}
    for ident in DP.CABALLO_MONTAR:
        m = _entrar(robot, p, p.lugares[ident])
        assert m is not None and sum(x.startswith("Montar a Lucero por el campo") for x in _textos(m)) == 1, (ident, m and _textos(m))
        al_juego(robot)


def test_sin_la_opcion_no_salen_y_la_plaza_mayor_se_queda_sin_menu(robot, monkeypatch):
    p = _abierto(robot, monkeypatch, vida_realista=False, alquileres=False, deportes=False, oficios_jugados=False, trabajos_turbios=False)
    p.cfg["clasificaciones"] = False
    for ident in ("puerto_bravo_tren", "pistas_playa", "club_deportivo_pb"):
        t = _textos(_entrar(robot, p, p.lugares[ident]))
        assert not any(x.startswith(("Alquilar un", "Jugar un partido de fútbol")) for x in t), t
        al_juego(robot)
    if not oficios_jugados.extras(p, p.lugares["plaza_mayor"]):
        assert _entrar(robot, p, p.lugares["plaza_mayor"]) is None
        assert "delfines" in robot.dicho()


def test_el_hipodromo_abre_su_menu_con_las_apuestas_las_primeras(robot, monkeypatch):
    p = _abierto(robot, monkeypatch, vida_realista=False)
    l = p.lugares["hipodromo"]
    p.teletransportar(l.x, l.y)
    robot.tecla(pygame.K_RETURN)                                 # en la puerta: Intro entra
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo.startswith(l.nombre)
    assert _textos(m)[0] == "Apostar a las carreras de caballos" and m.i == 0
    assert "tribuna de madera" in robot.dicho()                  # la descripción se dice al entrar
    for o in m.opciones:
        assert o.ayuda, texto(o)
    elegir(robot, "Una clase de equitación")
    assert p.j.deportes.equitacion == 1 and robot.app.pila[-1] is m
    m.i = 0
    robot.tecla(pygame.K_RETURN)                                 # Intro sobre la primera: las carreras, como antes
    carreras = robot.app.pila[-1]
    assert carreras is not m and any(x.startswith("Carrera 1") for x in _textos(carreras)), _textos(carreras)
    al_juego(robot)


def test_la_casa_de_apuestas_sigue_yendo_directa_a_las_carreras(robot, monkeypatch):
    p = _abierto(robot, monkeypatch, vida_realista=False)
    m = _entrar(robot, p, p.lugares["sl_apuestas"])
    assert any(x.startswith("Carrera 1") for x in _textos(m)), _textos(m)


def test_comprado_el_caballo_ya_no_se_ofrece(robot, monkeypatch):
    p = _abierto(robot, monkeypatch, vida_realista=False)
    p.j.deportes.equitacion = 3
    _entrar(robot, p, p.lugares["hipodromo"])
    elegir(robot, "Comprar un caballo")
    assert p.j.deportes.caballo
    al_juego(robot)
    m = _entrar(robot, p, p.lugares["hipodromo"])
    assert not any(x.startswith("Comprar un caballo") for x in _textos(m))
