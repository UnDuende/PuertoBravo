"""Quien te lleva en coche (tu pareja, una amistad, tu chófer) arranca el motor aunque tengas apagado «Arrancar el motor
al subir» y arranques tú con Mayúsculas E: dice que arranca y de verdad se pone en marcha (aviso del foro)."""
import math
import random

import pygame
import pytest

from ayudas import partida
from juego import encuentros, llevar_conocido as LL


def _pareja(p):
    pers = next(x for x in p.dato_adulto("personas") if x.get("genero") == "m")
    r = p.relacion(pers["id"])
    r.update(afinidad=95, citas=10, estado="pareja")
    p.j.pareja = pers["id"]
    return pers


@pytest.mark.parametrize("en_tuyo", [False, True])
def test_tu_pareja_arranca_y_te_lleva(robot, monkeypatch, en_tuyo):
    p = partida(robot, motor_al_subir=False, pareja_familiar=True)
    pers = _pareja(p)
    monkeypatch.setattr(encuentros, "cara_a_cara", lambda _p, _x: True)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    if en_tuyo:                                             # tu coche, aparcado con el motor apagado con Mayúsculas E
        if p.j.veh is not None:
            p.salir_vehiculo(forzado=True)
        v = p.crear_vehiculo("utilitario", p.j.x + 3, p.j.y, 0, "aparcado", "Tu coche", None)
        v.mio = True
        v.motor_apagado = True
    destino = max((l for l in p.mundo.lugares.values() if l.mapa == p.mundo.id),
                  key=lambda l: math.hypot(l.x - p.j.x, l.y - p.j.y))
    ok, texto = LL.pedir(p, pers, destino, en_tuyo=en_tuyo)
    assert ok, texto
    c = LL.es_suyo(p)
    v = c["veh"]
    p.j.x, p.j.y = v.x + 1.5, v.y
    robot.tecla(pygame.K_f)
    robot.frames(3)
    assert p.j.veh is v and c["estado"] == "contigo", robot.dicho()[-300:]
    assert not v.motor_apagado
    x0, y0 = v.x, v.y
    robot.frames(240)
    assert math.hypot(v.x - x0, v.y - y0) > 5, robot.dicho()[-400:]
