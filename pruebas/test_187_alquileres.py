"""Issue 141 (1.8.6): alquilar un coche, una bici, un scooter o una moto de agua."""
import pygame
import pytest

from ayudas.menus import elegir
from juego import alquileres as AL, config


def test_la_opcion_existe():
    assert config.POR_DEFECTO["alquileres"] is True


def test_alquilar_un_coche_en_el_aeropuerto_y_lo_recogen_a_medianoche(robot):
    p = robot.nueva_partida()
    al = p.sis.alquileres
    l = p.lugares["puerto_bravo_aeropuerto"]
    assert any("coche de alquiler" in o.texto for o in al.opciones_lugar(l))
    p.j.dinero = 1000
    al.alquilar("coche")
    v = al._v
    assert v in p.vehiculos and p.j.alquiler.que == "coche" and p.j.dinero == 1000 - AL.AJ.entero("coche") - AL.AJ.entero("fianza")
    banco = p.j.banco
    al._al_dia(p.dia + 1)
    assert v not in p.vehiculos and not p.j.alquiler.que and p.j.banco == banco + AL.AJ.entero("fianza")


def test_bici_y_scooter_en_la_plaza(robot):
    p = robot.nueva_partida()
    textos = [o.texto for o in p.sis.alquileres.opciones_lugar(p.lugares["plaza_mayor"])]
    assert any("bici" in t for t in textos) and any("scooter" in t for t in textos)
    p.cfg["alquileres"] = False
    assert p.sis.alquileres.opciones_lugar(p.lugares["plaza_mayor"]) == []


@pytest.mark.parametrize("lugar", ["puerto_bravo_tren", "puerto_bravo_aeropuerto"])
@pytest.mark.parametrize(("activo", "vida", "visible"), [
    (True, None, True), (False, None, False), (True, "no", False), (True, "privado", True),
])
def test_alquilar_un_coche_desde_la_puerta(robot, lugar, activo, vida, visible):
    p = robot.nueva_partida()
    p.cfg["alquileres"] = activo
    l = p.lugares[lugar]
    p.j.x, p.j.y = l.x, l.y
    p.en_servidor = vida is not None
    if p.en_servidor:
        p.sv = {"info": {"contenido": {"sis": {"vida": vida}}}, "territorios": {"barrios": []}}
    try:
        robot.tecla(pygame.K_RETURN)
        menu = robot.app.pila[-1]
        assert menu.titulo.startswith(l.nombre)
        textos = [o.texto for o in menu.opciones]
        if l.tipo == "tren":
            assert any(t.startswith("Tren a ") for t in textos)
            assert "Trabajar de maquinista: próximas salidas" in textos
        else:
            assert any(t.startswith("Vuelo a ") for t in textos)
            assert any(t.startswith("Alquilar una avioneta:") for t in textos)
            assert any(t.startswith("Alquilar un helicóptero:") for t in textos)
        opcion = "Alquilar un coche de alquiler:"
        assert sum(t.startswith(opcion) for t in textos) == int(visible)
        if visible and not p.en_servidor:
            p.j.dinero = 1000
            elegir(robot, opcion, tecla=pygame.K_F1)
            assert "te devuelven la fianza" in robot.dicho()
            elegir(robot, opcion)
            assert p.j.alquiler.que == "coche" and p.sis.alquileres._v in p.vehiculos
            assert p.j.dinero == 1000 - AL.AJ.entero("coche") - AL.AJ.entero("fianza")
    finally:
        p.en_servidor = False
        p.sv = None
