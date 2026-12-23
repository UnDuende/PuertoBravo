"""De agente, el aviso cuando otra unidad o quien patrulla contigo se lleva a un sospechoso y quedan más (aviso_pendientes.py).

Lo contaron en el foro: con refuerzos y compañera a la vez, el detenido se lo llevaba otra unidad, la O seguía diciendo que
huía a pie, el GPS apuntaba a otro sitio y el aviso no se acababa nunca."""
from juego import agente as AG

from pruebas.test_171_tanda5 import _todo
from pruebas.test_183_policia import _hasta
from pruebas.test_190_policia_refuerzos_traslado import _robo, _turno, datos_de_serie  # noqa: F401


def _uno_huye_y_otro_se_rinde(robot, p):
    a = _robo(robot, p, n=2)
    huye, rendido = a["sospechosos"]
    x, y = p.pos()
    huye.x, huye.y = p.mundo.punto_libre(x + 25, y)
    rendido.x, rendido.y = p.mundo.punto_libre(x - 20, y)
    rendido.plan, rendido.estado = "quieto", "quieto"
    p.rendir_persona(rendido)
    robot.frames(2)
    assert huye.nombre in p.trabajo["texto"] and p.gps["sigue"] is huye
    return a, huye, rendido


def test_con_refuerzos_y_companera_la_o_y_el_gps_pasan_a_quien_queda(robot, datos_de_serie):
    p = _turno(robot, policia_companero="companera", policia_companero_ayuda="no")
    a, huye, rendido = _uno_huye_y_otro_se_rinde(robot, p)
    sv = p.sis.policia_servicio
    ag = type(rendido)("policia", huye.x, huye.y, "Agente de refuerzo 1")
    sv._ref(a)["pedidos"] = 1
    sv._detiene_refuerzo(a, ag, huye)                  # lo que hace la patrulla de refuerzo al alcanzarle
    robot.frames(3)
    assert p.trabajo["aviso"] is a
    assert huye.nombre not in p.trabajo["texto"] and rendido.nombre in p.trabajo["texto"], p.trabajo["texto"]
    assert p.gps is not None and p.gps["sigue"] is rendido
    assert "Queda uno por detener" in _todo(robot)
    p.j.x, p.j.y = rendido.x + 1.0, rendido.y
    robot.frames(2)
    assert p.agente_intro()
    robot.frames(3)
    assert p.trabajo["aviso"] is None and a["detenidos"] == 2 and p.gps is None


def test_si_la_companera_detiene_lejos_al_ultimo_el_aviso_se_cobra(robot, datos_de_serie):
    """El último lo esposa ella lejos de ti y del sitio del aviso: antes la central lo daba por abandonado, sin paga."""
    p = _turno(robot, policia_companero="companera", policia_companero_ayuda="no")
    a = _robo(robot, p, n=1)
    s = a["sospechosos"][0]
    q = p.sis.policia_equipo.companero()
    a["lugar_xy"] = (p.pos()[0] + AG.AJ("abandono_metros") + 200, p.pos()[1])      # has corrido lejos del sitio del aviso
    p.sis.patrulla_ordenes._esposar(a, q, s)
    dinero = p.j.dinero
    robot.frames(3)
    assert p.trabajo["aviso"] is None and p.j.dinero > dinero, _todo(robot)[-500:]


def test_el_aviso_se_cierra_solo_si_no_avanza(robot, datos_de_serie):
    from juego.aviso_pendientes import AJ
    p = _turno(robot, policia_companero_ayuda="no")
    a = _robo(robot, p, n=2, plan="quieto")
    libre, rendido = a["sospechosos"]
    p.rendir_persona(rendido)
    robot.frames(2)
    AJ.n["plazo_normal"], AJ.n["plazo_aviso"] = 6, 3
    assert _hasta(robot, lambda: p.trabajo["aviso"] is None, 20)
    assert a["detenidos"] == 1 and a["escapados"] == 1 and rendido not in p.personas
    t = _todo(robot)
    assert "se cierra" in t and rendido.nombre in t


def test_con_no_el_aviso_espera_lo_que_haga_falta(robot, datos_de_serie):
    from juego.aviso_pendientes import AJ
    p = _turno(robot, policia_companero_ayuda="no", policia_aviso_plazo="no")
    a = _robo(robot, p, n=1, plan="quieto")
    AJ.n["plazo_normal"], AJ.n["plazo_aviso"] = 2, 1
    p.rendir_persona(a["sospechosos"][0])
    robot.frames(200)
    assert p.trabajo["aviso"] is a


def test_un_gps_tuyo_no_se_toca(robot, datos_de_serie):
    p = _turno(robot, policia_companero_ayuda="no")
    a, huye, rendido = _uno_huye_y_otro_se_rinde(robot, p)
    p.gps = None
    x, y = p.pos()
    mio = p.fijar_gps(x + 90, y, "Mi sitio")
    p.sis.policia_servicio._detiene_refuerzo(a, rendido, huye)
    robot.frames(3)
    assert p.gps is mio
