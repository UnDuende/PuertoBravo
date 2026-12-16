"""Issue 229: corriendo con Mayúsculas y las flechas, la Z abría tus sustancias (Mayúsculas+Z) en vez del botiquín."""
import pygame


def test_corriendo_la_z_usa_el_botiquin(robot, monkeypatch):
    p = robot.nueva_partida()
    robot.app.cfg["adultos"] = True
    robot.app.aplicar_adultos()
    usado = []
    monkeypatch.setattr(type(p), "usar_botiquin", lambda self: usado.append(1))
    robot.app.teclas.add(pygame.K_UP)                            # va andando con la flecha arriba
    robot.tecla(pygame.K_z, pygame.KMOD_LSHIFT)                  # y con la Mayúsculas de correr pulsa la Z
    robot.app.teclas.discard(pygame.K_UP)
    assert usado == [1] and robot.app.pila[-1] is p


def test_parado_mayusculas_z_sigue_abriendo_tus_sustancias(robot, monkeypatch):
    p = robot.nueva_partida()
    robot.app.cfg["adultos"] = True
    robot.app.aplicar_adultos()
    usado = []
    monkeypatch.setattr(type(p), "usar_botiquin", lambda self: usado.append(1))
    robot.tecla(pygame.K_z, pygame.KMOD_LSHIFT)
    assert usado == [] and robot.app.pila[-1] is not p
