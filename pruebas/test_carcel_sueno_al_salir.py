"""Dormir en la cárcel la última noche de la condena: por la mañana sales por la puerta de Monteferro y ahí se acaba. El
sueño de esa noche en la celda no empieza ya fuera, en la puerta, ni con una persecución de la policía que parecía de
verdad (suenos_noche.TareaSueno; foro, mensaje 1285). Las demás noches dentro se sigue soñando como siempre."""
import pygame

from juego import suenos_noche as SN
from juego.menus import Dialogo, Menu
from ayudas import partida, elegir
import test_181_justicia_carcel as T


def _dormir_y_esperar(robot, segundos=40):
    """Dormir hasta mañana en la celda y dejar pasar el tiempo, como quien escucha: Intro en las escenas."""
    elegir(robot, "Dormir hasta mañana")
    sueno = False
    for _ in range(int(60 * segundos)):
        robot.frames(1)
        sueno = sueno or getattr(robot.app, "sueno_mundo", None) is not None or any(
            isinstance(x, SN.suenos_noche_escena.PantallaSueno) for x in robot.app.pila)
        c = robot.app.pila[-1]
        if isinstance(c, Dialogo) or type(c).__name__ == "Escena":
            robot.tecla(pygame.K_RETURN)
    return sueno


def test_la_ultima_noche_no_se_sueña_en_la_puerta_de_la_carcel(robot, monkeypatch):
    p = partida(robot, justicia_carcel=True, suenos_noche="cada_noche", suenos_modo="jugar")
    ficha = next(s for s in SN.catalogo(p) if s["id"] == "persecucion")      # la pesadilla de la policía detrás
    monkeypatch.setattr(SN.SuenosNoche, "tirar", lambda self, horas, rng=None: ficha)
    T._condenar(robot, p, 1)
    assert p.jus_salida_dia() == p.dia + 1
    sueno = _dormir_y_esperar(robot)
    assert robot.app.partida is p and not p.jus_preso() and p.jus()["salida"] == p.dia
    assert not sueno, "el sueño de la celda ha empezado ya fuera"
    assert p.j.estrellas == 0 and p.j.puntos_busqueda == 0
    assert "Estás en la puerta de la Prisión de Monteferro" in robot.dicho()
    assert robot.app.pila[-1] is p


def test_dentro_se_sigue_soñando(robot, monkeypatch):
    p = partida(robot, justicia_carcel=True, suenos_noche="cada_noche", suenos_modo="solo")
    T._condenar(robot, p, 4)
    assert _dormir_y_esperar(robot, 12), "en la celda no se ha soñado"
    assert p.jus_preso()
