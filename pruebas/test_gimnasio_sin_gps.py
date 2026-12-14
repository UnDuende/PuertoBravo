"""En un combate del gimnasio (boxeo o artes marciales mixtas) el GPS no marca nada ni pita mientras peleas, aunque des
pasos por el ring; al acabar, la vuelta a la puerta del gimnasio sigue siendo automática (aviso del foro)."""
import pygame

from ayudas import partida


def _pelear_y_moverse(robot, p):
    for _ in range(20):
        robot.saltar_dialogos()
        robot.frames(3)
    assert p.mision is not None and p.mision["generado"]
    robot.frames(30, mantener=(pygame.K_RIGHT,))
    robot.frames(30, mantener=(pygame.K_UP,))
    assert p.mision is not None
    assert p.gps is None, p.gps
    assert p.gps_mision(hablar=False) is False and p.gps is None       # «vuelve a la misión» tampoco lo marca


def test_boxeo_sin_gps_durante_el_combate(robot):
    p = partida(robot)
    l = p.lugares["gimnasio_pb"]
    p.teletransportar(l.x, l.y)
    p.empezar_boxeo(l)
    _pelear_y_moverse(robot, p)


def test_mma_sin_gps_en_ningun_asalto(robot):
    p = partida(robot)
    l = p.lugares["gimnasio_pb"]
    p.teletransportar(l.x, l.y)
    p.empezar_mma(l)
    _pelear_y_moverse(robot, p)
    for e in list(p.mision["enemigos"]):                    # gana el primer asalto: empieza el siguiente
        p.danar_persona(e, 9999)
    for _ in range(10):
        robot.saltar_dialogos()
        robot.frames(3)
    assert p.mision is not None and p.mision["paso"] == 1
    _pelear_y_moverse(robot, p)


def test_otras_misiones_de_eliminar_siguen_con_gps(robot):
    p = partida(robot)
    l = p.lugares["gimnasio_pb"]
    lejos = next(x for x in p.lugares.values() if x.mapa == p.mundo.id and abs(x.x - p.j.x) + abs(x.y - p.j.y) > 80)
    p._empezar_repetible({"id": "prueba_gps", "titulo": "Prueba", "lugar": l.id,
                          "pasos": [{"tipo": "eliminar", "lugar": lejos.id, "texto": "A por ellos.", "enemigos": [{"n": 1}]}],
                          "recompensa": {"dinero": 1}})
    robot.saltar_dialogos()
    robot.frames(3)
    assert p.gps is not None and p.gps["nombre"] == lejos.nombre
