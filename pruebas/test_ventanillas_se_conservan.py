"""Las ventanillas se quedan como las dejaste: al hacer la carretera (conduciendo o como un viaje) y llegar, al guardar y
cargar la partida, y al aparcar el vehículo en una localidad e irte (ventanillas.a_dict y de_dict, con lo que se guarda
del vehículo; foro, mensaje 1293)."""
import json

import pygame

from juego import carretera_viaje as CV
from ayudas import partida
import test_201_issue166_carretera as T


def _llegar(robot, p, trayecto):
    l = p.lug("salida_norte")
    dest = p.lug(l.get("a_lugar"))
    vj = CV.empezar(p, l, dest, p.mapas[dest.mapa], trayecto=trayecto)
    robot.frames(3)
    robot.tecla(pygame.K_p, mod=pygame.KMOD_LSHIFT)               # en la carretera, Mayúsculas P
    if trayecto:
        robot.tecla(pygame.K_RETURN)                              # llegar ya
    else:
        vj.km, vj.vel = vj.total - 0.05, 60
    for _ in range(60 * 30):
        robot.frames(1)
        if robot.app.pila[-1] is p:
            break
    robot.frames(30)
    assert robot.app.pila[-1] is p and p.mundo.id == dest.mapa


def test_las_ventanillas_tras_la_carretera(robot):
    p = partida(robot)
    v = T._al_volante(p)
    for trayecto in (False, True):
        robot.tecla(pygame.K_p, mod=pygame.KMOD_LSHIFT)           # bajadas en la ciudad...
        assert v.ventanillas
        _llegar(robot, p, trayecto)                              # ...y subidas en la carretera
        assert p.j.veh is v and not v.ventanillas, trayecto
        if trayecto is False:
            p.cambiar_mapa(p.lug("salida_norte").mapa, *p.mundo.punto_libre(p.j.x, p.j.y))     # de vuelta, para salir otra vez


def test_se_guardan_con_el_vehiculo(robot):
    p = partida(robot)
    v = T._al_volante(p)
    robot.tecla(pygame.K_p, mod=pygame.KMOD_LSHIFT)
    assert v.ventanillas
    robot.app.empezar_partida(json.loads(json.dumps(p.a_dict())), avisar=False)      # guardar y cargar
    p = robot.app.partida
    robot.frames(3)
    assert p.j.veh is not None and p.j.veh is not v and p.j.veh.ventanillas
    d = {}
    p.averias_a_dict(p.j.veh, d)                                  # lo que se guarda del vehículo aparcado o de los tuyos
    w = p._veh_de_dict(dict(d, modelo=p.j.veh.modelo["id"]))
    assert w.ventanillas
    p.j.veh.ventanillas = False
    d = p.averias_a_dict(p.j.veh, {})
    assert "ventanillas" not in d                                 # subidas, como vienen de serie: no se apunta nada
    assert not p._veh_de_dict(dict(d, modelo=p.j.veh.modelo["id"])).ventanillas
