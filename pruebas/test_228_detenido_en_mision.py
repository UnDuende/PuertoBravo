"""Detenid[o|a] o caíd[o|a] en mitad de una misión (aviso en GitHub): al reintentarla desde el principio o desde el punto
de control, nadie te busca. Ni el nivel de búsqueda que llevabas al llegar al punto de control, ni la llamada a la policía
de alguien que vio un destrozo y que aún iba de camino. Si el tramo al que vuelves es huir de la policía, es ese tramo el
que la trae, con el nivel de sus datos y, tras la detención o la caída, con unos segundos de ventaja (opción
«ventaja_mision»). Con El juicio y la cárcel, la causa no se deshace al reintentar, y desde la cárcel no se reintenta.
Dejar la misión sigue como siempre."""
import math

import pygame
import pytest
from ayudas.menus import cambiar_opcion

from juego import caos, config, menus_justicia as MJ
from juego.opciones_dep import FOTO
from juego.entidades import Persona
from juego.menus import Dialogo, Menu

PRINCIPIO = "Reintentar desde el principio"
CONTROL = "Reintentar desde el último punto de control"
DEJARLO = "Dejarlo por ahora"


def _texto(o):
    return o.texto() if callable(o.texto) else o.texto


def _hasta(robot, condicion, segundos=30.0):
    for _ in range(int(segundos * 30)):
        if condicion():
            return True
        robot.frames(1)
    return bool(condicion())


def _empezar(robot):
    p = robot.nueva_partida()
    robot.saltar_dialogos()
    p.cfg["sucesos"] = False
    p.cfg["patrullas_calle"] = False
    p.cfg["ambulancias"] = False
    p.t_evento = 1e9
    p.j.dinero = 5000
    return p


def _mision(p, ultimo):
    """Una misión de tres tramos en la puerta de al lado: llegar, acabar con uno y, al final, «ultimo» (ir a otro sitio, o
    huir de la policía con nivel 2)."""
    x, y = p.pos()
    aqui = min(p.mundo.lugares.values(), key=lambda l: math.hypot(l.x - x, l.y - y))
    lejos = max(p.mundo.lugares.values(), key=lambda l: math.hypot(l.x - aqui.x, l.y - aqui.y))
    p.teletransportar(aqui.x, aqui.y)
    fin = {"tipo": "ir", "lugar": lejos.id, "texto": "Vete lejos."} if ultimo == "ir" else {"tipo": "policia", "nivel": 2, "texto": "Despista a la policía."}
    p._empezar_repetible({"id": "prueba_detenido", "titulo": "Prueba", "lugar": aqui.id, "recompensa": {"dinero": 1}, "pasos": [
        {"tipo": "ir", "lugar": aqui.id, "texto": "Ve."},
        {"tipo": "eliminar", "lugar": aqui.id, "texto": "A por él.", "enemigos": [{"n": 1, "tipo": "Matón", "arma": "pistola", "salud": 60}]},
        fin]})
    return p.mision


def _en_busqueda_en_el_ultimo_tramo(robot, p, ultimo):
    """Te buscan con nivel 4 al llegar al último tramo: su punto de control se guarda contigo en búsqueda. Y alguien que
    ha visto un destrozo acaba de llamar a la policía, y la llamada aún no ha llegado."""
    ms = _mision(p, ultimo)
    assert _hasta(robot, lambda: ms["paso"] == 1, 5)
    p.poner_busqueda(4)
    robot.frames(2)
    assert p.j.estrellas == 4
    for e in ms["enemigos"]:
        e.salud, e.muerto = 0, True
    assert _hasta(robot, lambda: ms["paso"] == 2, 5)
    assert ms["control"]["paso"] == 2 and ms["control"]["copia"]["estrellas"] == 4      # el punto de control, en búsqueda
    caos._denuncia_luego(p, 30, "daños a un vehículo")
    return ms


def _detenido(robot, p):
    """Te rindes con Mayúsculas H ante un agente y te detienen; tras el relato, el menú de la misión fallida."""
    p.t_policia = 1e9                                            # solo el agente que ponemos
    q = Persona("policia", *p.mundo.punto_libre(p.pos()[0] + 10, p.pos()[1]), "Policía")
    q.arma, q.hostil, q.estado = "pistola", True, "ataca"
    p.personas.append(q)
    robot.tecla(pygame.K_h, pygame.KMOD_SHIFT)
    assert p.rendido, robot.dicho()
    assert _hasta(robot, lambda: isinstance(robot.app.pila[-1], Dialogo))
    assert p.j.estrellas == 0 and "Te entregas con las manos arriba" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    menu = robot.app.pila[-1]
    assert isinstance(menu, Menu) and "Te han detenido" in str(menu.titulo)
    return menu


def _caido(robot, p):
    """Te matan: despiertas en el hospital y, tras el relato, el menú de la misión fallida."""
    p.danar_jugador(p.j.salud + 500, p.pos())
    assert _hasta(robot, lambda: isinstance(robot.app.pila[-1], Dialogo))
    assert "despiertas" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    menu = robot.app.pila[-1]
    assert isinstance(menu, Menu) and "Misión fallida" in str(menu.titulo)
    return menu


def _elegir(robot, menu, opcion):
    menu.i = next(k for k, o in enumerate(menu.opciones) if _texto(o).startswith(opcion))
    robot.tecla(pygame.K_RETURN)


def _nadie_te_busca(robot, p, segundos=40):
    """Durante más tiempo del que tarda en llegar una llamada a la policía, el nivel de búsqueda sigue a cero (sin que el
    enemigo de la misión te tumbe mientras tanto)."""
    p.cfg["invulnerable"] = True
    for _ in range(int(segundos)):
        robot.saltar_dialogos()
        robot.frames(30)
        assert p.j.estrellas == 0 and p.j.puntos_busqueda == 0, robot.dicho()
    assert not any(x.tipo == "policia" for x in p.personas)


@pytest.mark.parametrize("como", ["detenido", "caido"])
@pytest.mark.parametrize("opcion", [PRINCIPIO, CONTROL])
def test_al_reintentar_tras_la_detencion_o_la_caida_nadie_te_busca(robot, datos_de_serie, como, opcion):
    p = _empezar(robot)
    _en_busqueda_en_el_ultimo_tramo(robot, p, "ir")
    menu = _detenido(robot, p) if como == "detenido" else _caido(robot, p)
    assert [_texto(o).split(" de la")[0] for o in menu.opciones][:2] == [CONTROL, PRINCIPIO]
    _elegir(robot, menu, opcion)
    assert p.mision and p.mision["def"]["id"] == "prueba_detenido"
    assert p.j.estrellas == 0 and p.j.puntos_busqueda == 0
    _nadie_te_busca(robot, p)
    assert p.mision and p.mision["paso"] == (2 if opcion == CONTROL else 1)


@pytest.mark.parametrize("como", ["detenido", "caido"])
def test_dejar_la_mision_sigue_como_siempre(robot, datos_de_serie, como):
    p = _empezar(robot)
    _en_busqueda_en_el_ultimo_tramo(robot, p, "ir")
    menu = _detenido(robot, p) if como == "detenido" else _caido(robot, p)
    _elegir(robot, menu, DEJARLO)
    assert p.mision is None and "Misión abandonada" in robot.dicho()
    _nadie_te_busca(robot, p)
    assert robot.app.pila[-1] is p


# ---------------------------------------------------------------- la ventaja al volver al tramo de huir de la policía
def _en_el_tramo_de_huir(robot, p, opcion):
    """Tras elegir en el menú: si es desde el principio, vuelves a llegar al tramo de huir (llegar y acabar con uno)."""
    p.cfg["invulnerable"] = True
    ms = p.mision
    if opcion == PRINCIPIO:
        assert _hasta(robot, lambda: ms["paso"] == 1 and ms["enemigos"], 5)
        for e in ms["enemigos"]:
            e.salud, e.muerto = 0, True
    assert _hasta(robot, lambda: ms["paso"] == 2, 5)
    assert "Despista a la policía" in robot.dicho()


@pytest.mark.parametrize("como,opcion", [("detenido", CONTROL), ("caido", CONTROL), ("detenido", PRINCIPIO)])
def test_tras_la_detencion_o_la_caida_el_tramo_de_huir_da_unos_segundos_de_ventaja(robot, datos_de_serie, como, opcion):
    p = _empezar(robot)
    _en_busqueda_en_el_ultimo_tramo(robot, p, "policia")
    menu = _detenido(robot, p) if como == "detenido" else _caido(robot, p)
    _elegir(robot, menu, opcion)
    _en_el_tramo_de_huir(robot, p, opcion)
    assert "Tienes unos 20 segundos de ventaja antes de que la policía vuelva a buscarte" in robot.dicho()
    for _ in range(15):                                          # quince segundos sin que nadie te busque
        robot.frames(30)
        assert p.j.estrellas == 0 and p.j.puntos_busqueda == 0
    assert _hasta(robot, lambda: p.j.estrellas > 0, 10)          # y luego el tramo trae a la policía
    robot.frames(60)
    assert p.j.estrellas == 2                                    # con el nivel del tramo, no el 4 que llevabas al llegar
    assert robot.dicho().count("segundos de ventaja") == 1      # se dice una vez


def test_sin_la_opcion_la_policia_vuelve_enseguida(robot, datos_de_serie):
    p = _empezar(robot)
    p.cfg["ventaja_mision"] = False
    _en_busqueda_en_el_ultimo_tramo(robot, p, "policia")
    _elegir(robot, _detenido(robot, p), CONTROL)
    _en_el_tramo_de_huir(robot, p, CONTROL)
    assert _hasta(robot, lambda: p.j.estrellas > 0, 5) and "segundos de ventaja" not in robot.dicho()


def test_al_volver_al_punto_de_control_por_otro_motivo_no_hay_ventaja(robot, datos_de_serie):
    p = _empezar(robot)
    _en_busqueda_en_el_ultimo_tramo(robot, p, "policia")
    p.fallar_mision("Prueba.")                                   # ni detenid[o|a] ni caíd[o|a]
    _elegir(robot, robot.app.pila[-1], CONTROL)
    _en_el_tramo_de_huir(robot, p, CONTROL)
    assert _hasta(robot, lambda: p.j.estrellas > 0, 5) and "segundos de ventaja" not in robot.dicho()
    robot.frames(60)
    assert p.j.estrellas == 2


def test_la_opcion_esta_en_opciones_con_su_ayuda(robot):
    assert config.POR_DEFECTO["ventaja_mision"] is True and "ventaja_mision" in FOTO
    r = cambiar_opcion(robot, "ventaja_mision")
    assert r.texto_antes.startswith("Ventaja al volver a una misión tras ser detenido o caer") and r.antes is True and r.despues is False
    assert "unos segundos de ventaja" in r.ayuda


# ---------------------------------------------------------------- con El juicio y la cárcel
def _al_juzgado(robot, pagar):
    """La noche en el calabozo y el juez de guardia: abogado de oficio, y pagar la fianza o no. Devuelve lo que queda arriba."""
    for _ in range(300):
        cima = robot.app.pila[-1]
        if isinstance(cima, (Dialogo, MJ.Escena)):
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
        elif isinstance(cima, Menu) and str(cima.titulo).startswith("¿Quién te va a defender"):
            robot.tecla(pygame.K_ESCAPE)
        elif isinstance(cima, Menu) and str(cima.titulo).startswith("Fianza:"):
            _elegir(robot, cima, "Pagar la fianza" if pagar else "No pagar")
        else:
            return cima
    return robot.app.pila[-1]


def _detenido_con_juicio(robot, p):
    p.cfg["justicia_carcel"] = True
    _en_busqueda_en_el_ultimo_tramo(robot, p, "ir")
    p.t_policia = 1e9
    q = Persona("policia", *p.mundo.punto_libre(p.pos()[0] + 10, p.pos()[1]), "Policía")
    q.arma, q.hostil, q.estado = "pistola", True, "ataca"
    p.personas.append(q)
    robot.tecla(pygame.K_h, pygame.KMOD_SHIFT)
    assert _hasta(robot, lambda: p.jus_causa() is not None)


@pytest.mark.parametrize("opcion", [PRINCIPIO, CONTROL])
def test_con_el_juicio_la_causa_no_se_deshace_al_reintentar(robot, datos_de_serie, opcion):
    p = _empezar(robot)
    _detenido_con_juicio(robot, p)
    menu = _al_juzgado(robot, pagar=True)
    c = p.jus_causa()
    assert c["situacion"] == "libertad" and c["pagada"] > 0
    assert isinstance(menu, Menu) and "Te han detenido" in str(menu.titulo)
    _elegir(robot, menu, opcion)
    assert p.mision and p.jus_causa() is c and c["situacion"] == "libertad"    # la causa y el juicio siguen ahí
    assert c["pagada"] == 0 and p.j.dinero == 5000               # la fianza vuelve con el dinero de la copia, y no otra vez en el juicio


def test_desde_la_carcel_no_se_reintenta(robot, datos_de_serie):
    p = _empezar(robot)
    _detenido_con_juicio(robot, p)
    _al_juzgado(robot, pagar=False)
    assert p.jus_preso()
    menu = next(s for s in robot.app.pila if isinstance(s, Menu) and "Misión fallida" in str(s.titulo))
    opcion = next(o for o in menu.opciones if _texto(o).startswith(CONTROL))
    opcion.accion()
    assert p.mision is None and p.jus_preso() and "Estás en prisión: Prueba queda pendiente" in robot.dicho()
