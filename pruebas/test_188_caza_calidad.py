"""Caza: calidad de la pieza según el disparo, despiece en el coto y venta justificada en servidores con economía."""
import pygame

from juego import ocio
from juego import ocio_juegos as oj


def _de_lista(p, clave, ident):
    return next(x for x in p.datos.get(clave, []) if x.get("id") == ident)


def test_calidad_y_despiece_valen_mas_y_la_venta_se_justifica(robot, monkeypatch):
    p = robot.nueva_partida()
    p.j.ocio["capturas"] = [
        {"presa": "conejo", "nombre": "conejo", "carne": 20, "piel": 5, "calidad": 1},
        {"presa": "jabali", "nombre": "jabali", "carne": 100, "piel": 20, "calidad": 5},
    ]
    assert ocio.valor_pieza(p.j.ocio["capturas"][0]) == 25
    assert ocio.valor_pieza(p.j.ocio["capturas"][1]) == round(120 * (1.0 + 4 * ocio.AJ("caza_calidad_venta") / 100.0))

    # Una pieza antigua sin calidad cuenta como calidad 1 y sin despiece.
    vieja = {"presa": "conejo", "nombre": "conejo", "carne": 10, "piel": 2}
    assert ocio.valor_pieza(vieja) == 12

    ingresos = []
    monkeypatch.setattr(ocio.contenido, "ingreso", lambda p_, fuente, n, **m: ingresos.append((fuente, n)))
    dinero = p.j.dinero
    total = ocio.valor_capturas(p)
    ocio.vender_caza(p)
    assert ingresos == [("vida", total)]
    assert p.j.dinero == dinero + total and not p.j.ocio["capturas"]

    p.j.ocio["capturas"] = [
        {"presa": "jabali", "nombre": "jabali", "carne": 100, "piel": 20, "calidad": 5},
        vieja,
    ]
    antes_valor = ocio.valor_capturas(p)
    assert ocio.aderezar_caza(p)
    assert all(x.get("aderezada") for x in p.j.ocio["capturas"])
    assert ocio.valor_capturas(p) > antes_valor
    assert "despiezada" in ocio.capturas_txt(p)
    ingresos.clear()
    ocio.vender_caza(p)
    assert ingresos and ingresos[0][0] == "vida"


def test_la_pieza_abatida_guarda_la_calidad_del_tiro(robot, monkeypatch):
    p = robot.nueva_partida()
    p.cambiar_mapa("villaseca", *p.pos())
    p.j.dinero = 3000
    assert ocio.sacar_licencia(p, _de_lista(p, "licencias_ocio", "caza"))
    t = oj.Caza(robot.app, p, {"juego": "caza", "lugar": "vs_coto", "arma": "escopeta", "cartuchos": 5, "alquilada": True,
                               "rival": {"tipo": "solo"}, "apuesta": 0})
    robot.app.abrir(t)
    pr = _de_lista(p, "presas_caza", "conejo")
    a = {"presa": pr, "ang": t.rumbo + 30, "dist": 20.0, "t_son": 0.05, "vida": 99.0}
    t.animales = [a]
    robot.frames(3)
    assert t.ultimo is a
    robot.tecla(pygame.K_RIGHT)
    robot.tecla(pygame.K_RIGHT)
    robot.tecla(pygame.K_n)
    monkeypatch.setattr(t.rng, "random", lambda: 0.0)
    robot.tecla(pygame.K_RETURN)
    c = p.j.ocio["capturas"]
    assert len(c) == 1 and 1 <= c[0]["calidad"] <= ocio.AJ.entero("caza_calidad_max") and not c[0]["aderezada"]
    assert "calidad" in robot.dicho() and c[0]["presa"] == "conejo"
    robot.tecla(pygame.K_ESCAPE)