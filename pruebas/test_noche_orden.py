"""La noche en pareja, en su orden (issue 157): primero se cuenta la noche y después el día nuevo; dura al menos hasta la
mañana; abrir el menú y salir con Escape no la gasta, y Escape en mitad de la escena no deja nada a medias. (Que nadie te busque
al reintentar una misión tras detenerte está en test_228_detenido_en_mision.py.)"""
import pygame
import pytest

from ayudas import al_juego, elegir, partida
from juego import menus_adultos
from juego.menus import Dialogo


def _en_casa(robot, hora=18, **cfg):
    p = partida(robot, dinero=5000, adultos=True, noche_por_pasos=False, escenas_directas=False, vida_en_persona=False, suenos_noche="no",
                tener_hijos=False, **cfg)
    casa = p.lugares["casa_abuela"]
    if casa.id not in p.j.propiedades:
        p.j.propiedades.append(casa.id)
    p.teletransportar(casa.x, casa.y)
    p.j.pareja = "lucia"
    p.relacion("lucia").update(estado="pareja", afinidad=80, ultimo=p.dia)
    p.reloj = hora * 60.0
    return p


def _abrir(robot, p):
    menus_adultos.vida_social(p, directo="lucia")
    elegir(robot, "Pasar la noche juntos")
    assert robot.app.pila[-1].titulo.startswith("La noche con")


@pytest.mark.parametrize("hora", [18, 23, 2])
def test_primero_la_noche_y_luego_el_dia_nuevo(robot, hora):
    p = _en_casa(robot, hora)
    dia = p.dia
    dichos = []
    p.eventos.escuchar("dia_nuevo", lambda dia: dichos.append((dia, type(robot.app.pila[-1]).__name__)))
    _abrir(robot, p)
    elegir(robot, "Una noche tranquila")
    assert isinstance(robot.app.pila[-1], Dialogo) and p.dia == dia and not dichos      # se cuenta la noche: el día aún no cambia
    robot.tecla(pygame.K_RETURN)
    assert p.dia == dia
    robot.saltar_dialogos()
    assert p.dia == dia + (hora > 8) and 8 * 60 <= p.reloj < 12 * 60
    assert dichos == ([(dia + 1, "Partida")] if hora > 8 else [])
    assert "Por la mañana, son las" in robot.dicho() and p.j.stats["noches"] == 1


def test_escape_en_el_menu_no_gasta_la_noche_y_en_la_escena_no_deja_nada_a_medias(robot):
    p = _en_casa(robot)
    r = p.relacion("lucia")
    _abrir(robot, p)
    robot.tecla(pygame.K_ESCAPE)
    al_juego(robot)
    assert "noche" not in r.get("hoy", {}) and r["afinidad"] == 80
    dia = p.dia
    _abrir(robot, p)                                             # se puede volver a entrar
    elegir(robot, "Una noche tranquila")
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is p and r["hoy"]["noche"] == dia and p.dia == dia + 1 and p.reloj >= 8 * 60 and p.j.stats["noches"] == 1


def test_con_el_modo_exigente_se_guarda_y_se_dice(robot):
    p = _en_casa(robot, modo_guardar="casa")
    _abrir(robot, p)
    elegir(robot, "Una noche tranquila")
    robot.saltar_dialogos()
    assert "uardad" in robot.dicho()[-200:], robot.dicho()[-300:]


def test_de_dia_pasan_solo_las_horas(robot):
    from juego import noches
    p = _en_casa(robot, 10)
    assert noches.horas_hasta_la_manana(p, 7) == (7, False)
    p.reloj = 17 * 60
    assert noches.horas_hasta_la_manana(p, 7) == (15, True)
