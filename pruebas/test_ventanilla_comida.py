"""Pedir comida desde el coche (ventanilla_comida.py): parar, pedir varias cosas, pagar una vez y comérselas o guardarlas."""
import pygame
import pytest

from juego import menus_juego, menus_lugar as ML
from juego.menus import Menu
from pruebas.ayudas import al_juego, elegir, partida, texto
from pruebas.ayudas.menus import cambiar_opcion


def _en_coche(robot, ident="chiringuito", modelo="utilitario", **opciones):
    p = partida(robot, dinero=100, **opciones)
    l = p.lugares[ident]
    p.j.x, p.j.y = l.x, l.y
    v = p.crear_vehiculo(modelo, l.x, l.y, 0)
    p.j.veh = v
    v.vel = 0
    return p, l


@pytest.mark.parametrize("genero", ["h", "m"])
def test_se_pide_varias_cosas_se_paga_una_vez_y_se_come_sin_bajar(robot, genero):
    p, l = _en_coche(robot, vida_realista=True)
    p.j.genero, p.j.hambre, p.j.sed = genero, 90, 90
    menus_juego.lugar(p, l)
    carta = ML.carta_de(p, l)
    comida = next(c for c in carta if c["tipo"] == "comida")
    bebida = next(c for c in carta if c["tipo"] == "bebida")
    elegir(robot, comida["nombre"])
    robot.tecla(pygame.K_RIGHT)
    assert "Tu pedido: 2 cosas" in robot.dicho() and p.j.dinero == 100
    robot.tecla(pygame.K_LEFT)
    elegir(robot, bebida["nombre"])
    v = p.sis.ventanilla_comida
    total = v.precio(l, comida) + v.precio(l, bebida)
    elegir(robot, f"Pagar el pedido: {total} euros")
    assert p.j.dinero == 100 - total and p.j.veh is not None
    elegir(robot, "Beber ahora")
    assert "Te bebes" in robot.dicho() and p.j.sed < 90
    elegir(robot, "Guardarlo para luego")
    assert robot.app.pila[-1] is p and [x["nombre"] for x in p.encima()] == [comida["nombre"]]
    lote = p.encima()[0]
    assert lote["cad"] == p.dia + 1 and p.lote_info(lote)["hambre"] == comida["hambre"]
    assert p.comer_lote(p.j.encima, lote) and p.j.hambre < 90 and not p.encima()
    assert not p.j.stats.get("comidas_caseras")                  # no la has cocinado tú


def test_en_marcha_no_se_pide_y_a_pie_se_entra(robot):
    p, l = _en_coche(robot)
    p.j.veh.vel = 10
    menus_juego.lugar(p, l)
    assert robot.app.pila[-1] is p and "Detén el vehículo" in robot.dicho()
    p.j.veh = None
    menus_juego.lugar(p, l)
    assert isinstance(robot.app.pila[-1], Menu) and "ventanilla" not in robot.app.pila[-1].titulo


def test_solo_donde_hay_ventanilla_y_con_la_opcion(robot):
    p, l = _en_coche(robot)
    v = p.sis.ventanilla_comida
    con = sorted(i for i, x in p.lugares.items() if x.get("ventanilla"))
    assert "chiringuito" in con and "asador" in con and len(con) <= 6
    assert all(ML.carta_de(p, p.lugares[i]) and p.lugares[i].mapa != "isla_tortuga" for i in con)      # con carta y donde llegan los coches
    assert "ventanilla" in v.anuncio(l) and v.anuncio(p.lugares["restaurante"]) == ""
    menus_juego.lugar(p, p.lugares["restaurante"])
    assert "Bájate del vehículo" in robot.dicho()
    p.cfg["ventanilla_comida"] = False
    assert v.anuncio(l) == ""
    menus_juego.lugar(p, l)
    assert robot.app.pila[-1] is p


def test_sin_dinero_no_se_lleva_nada_y_no_cabe_mas_de_lo_que_llevas(robot):
    p, l = _en_coche(robot)
    p.j.dinero = 0
    menus_juego.lugar(p, l)
    m = robot.app.pila[-1]
    for _ in range(p.encima_cabe() + 3):
        robot.tecla(pygame.K_RIGHT)
    assert "No puedes llevar más" in robot.dicho()
    elegir(robot, "Pagar el pedido")
    assert not p.encima() and robot.app.pila[-1] is m and p.j.dinero == 0
    elegir(robot, "Empezar el pedido de nuevo")
    assert not any(texto(o).startswith("Pagar") for o in m.opciones)
    al_juego(robot)


def test_la_opcion_se_cambia_en_opciones(robot):
    c = cambiar_opcion(robot, "ventanilla_comida")
    assert c.antes is True and "sin bajarte" in c.ayuda
