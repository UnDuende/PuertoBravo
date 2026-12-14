"""Cerrar el juego con Alt+F4 no quita la baliza del GPS: la F4 que llega con Alt es la del cierre de la ventana, no la
del juego, y se guardaba apagada para la partida siguiente (aviso del foro)."""
import pygame

from ayudas import partida


def test_alt_f4_no_cambia_la_baliza(robot):
    p = partida(robot)
    assert p.cfg["baliza"] is True
    robot.tecla(pygame.K_F4, mod=pygame.KMOD_LALT)
    robot.frames(2)
    assert p.cfg["baliza"] is True
    robot.tecla(pygame.K_F4)                                 # la F4 sola sigue poniéndola y quitándola
    robot.frames(2)
    assert p.cfg["baliza"] is False
    robot.tecla(pygame.K_F4)
    assert p.cfg["baliza"] is True
