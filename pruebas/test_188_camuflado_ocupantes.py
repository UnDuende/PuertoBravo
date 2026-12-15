"""El coche camuflado de la vigilancia de fondo (issue del foro): sus dos ocupantes existen de verdad. Antes la frase
decía que había dos personas dentro, pero el coche no tenía a nadie: se podía forzar la cerradura y llevártelo sin que
nadie saliera, el nombre seguía diciendo que llevaba dos agentes dentro, y si te lo llevabas seguía contando como
testigo de la policía y desaparecía al cabo de un rato. Ahora, al tocarlo, se bajan los dos agentes y el coche deja de
ser camuflado; y si te lo llevas de cualquier otra forma, también deja de serlo y nunca se borra de debajo de ti."""
import random

import pygame

from juego import vigilancia as VG


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    base = dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", testigos="no", vigilancia_fondo="normal")
    for k, v in {**base, **opciones}.items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.t_poblar = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = [q for q in p.personas if q.tipo == "perro"]
    return p


def _camuflado(robot, monkeypatch):
    p = _partida(robot)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    cam = p._vg_poner()
    monkeypatch.undo()
    assert cam is not None
    return p, cam


def test_el_coche_camuflado_lleva_a_sus_dos_ocupantes_dentro(robot, monkeypatch):
    p, cam = _camuflado(robot, monkeypatch)
    assert cam.ocupado and cam.cerrado and cam.tag == "camuflado"
    assert cam.nombre in VG.AJ.lista("nombre_camuflado")      # sale una de sus frases, al azar
    assert cam.canal is not None
    # tocarlo no te deja subir a escondidas: se bajan los dos agentes y el coche deja de ser camuflado
    p.j.x, p.j.y = p.mundo.punto_libre(cam.x + 2.2, cam.y)
    robot.tecla(pygame.K_f)
    assert p.j.veh is None and p.forzando is None
    assert cam in p.vehiculos and p.vg_camuflado() is None
    assert cam.tag is None and cam.nombre == cam.modelo["nombre"] and not cam.ocupado and cam.canal is None
    agentes = [q for q in p.personas if q.tipo == "policia" and q.nombre == VG.AJ.frase("nombre_paisano")]
    assert len(agentes) == VG.AJ.entero("camuflado_agentes")
    assert all(q.hostil and q.estado == "ataca" and q.arma for q in agentes)
    assert "Policía" in robot.dicho() and p.j.puntos_busqueda > 0
    # la puerta sigue cerrada: si vuelves a forzarla, ya es un robo de coche normal y ellos están fuera


def test_llevarse_el_coche_de_paisano_no_deja_un_testigo_dentro(robot, monkeypatch):
    p, cam = _camuflado(robot, monkeypatch)
    p._subir(cam, True)
    assert p.j.veh is cam and p.vg_camuflado() is None
    assert cam.nombre == cam.modelo["nombre"] and cam.tag is None and not cam.ocupado
    assert not p.vg_te_ve(cam.x, cam.y)
    # el coche es tuyo y ya no es un puesto de vigilancia: puedes alejarte con él todo lo que quieras
    p.j.x, p.j.y = cam.x + 400, cam.y + 400
    p._vg_hasta = -1.0
    p.vg_revisar()
    assert cam in p.vehiculos and p.j.veh is cam and p.vg_camuflado() is None


def test_el_coche_camuflado_se_retira_cuando_toca_si_no_es_tuyo(robot, monkeypatch):
    p, cam = _camuflado(robot, monkeypatch)
    p._vg_hasta = p.t - 1.0
    p.vg_revisar()
    assert cam not in p.vehiculos and p.vg_camuflado() is None
    assert cam.canal is None


def test_el_coche_camuflado_se_deja_de_vigilar_aunque_lo_abras_por_otra_via(robot, monkeypatch):
    p, cam = _camuflado(robot, monkeypatch)
    p.j.x, p.j.y = p.mundo.punto_libre(cam.x + 2.2, cam.y)
    assert p._vg_soltar(cam) is None
    assert cam.nombre == cam.modelo["nombre"] and cam.tag is None and not cam.ocupado and p.vg_camuflado() is None
    assert p.vg_forcejeo_camuflado(cam) is False
    assert not any(q.tipo == "policia" for q in p.personas)