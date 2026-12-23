"""El oficio de policía: pedir refuerzos por la emisora, llevar tú a los detenidos a comisaría y la taquilla con el
uniforme y la dotación del turno (agente_servicio.py).

Se juega como una persona: el aviso de robo con atracadores que huyen, Mayúsculas J y la emisora, Intro para esposar y
para meter al detenido en el coche patrulla, y el menú de la comisaría.
"""
import math

import pygame
import pytest

from juego import agente as AG, config, disfraces, mundo as M, opciones_dep
from juego.menus import Menu, Opcion

from pruebas.test_171_tanda5 import _agente, _aviso, _solo_avisos, _todo, _texto, _elegir
from pruebas.test_183_policia import _hasta
from ayudas.menus import cambiar_opciones


@pytest.fixture
def datos_de_serie():
    yield
    M.cargar_datos()


def _turno(robot, **opciones):
    p = _agente(robot, **opciones)
    assert p.ingresar_policia() and p.empezar_turno(p.lugares["comisaria"])
    return p


def _robo(robot, p, n=2, plan="huye"):
    """Un aviso de robo con n atracadores, ya en el sitio, y todos con el mismo plan."""
    _solo_avisos(p, "robo")
    p.datos["avisos_policia"] = [dict(p.datos["avisos_policia"][0], n_min=n, n_max=n)]
    a = _aviso(robot, p)
    coms = [c for c in p.mundo.lugares.values() if c.tipo == "comisaria"]
    lejos = lambda q: min(math.hypot(q.x - c.x, q.y - c.y) for c in coms) > 200        # al lado de una comisaría, al detenido se le entrega allí mismo
    if not lejos(a["lugar"]):
        otros = [q for q in p.mundo.lugares.values() if lejos(q)]
        l = next((q for q in otros if q.tipo == a["lugar"].tipo), None) or next(q for q in otros if q.tipo == "tienda")     # de ese tipo puede no haber otro
        a["lugar"], a["lugar_xy"] = l, (l.x, l.y)
    l = a["lugar"]
    p.j.x, p.j.y = p.mundo.punto_libre(l.x, l.y)
    robot.frames(2)
    assert a["fase"] == "actuar" and len(a["sospechosos"]) == n
    for s in a["sospechosos"]:
        s.rendido = False                       # en esos dos fotogramas alguno puede rendirse por azar
        if plan == "huye":
            s.plan, s.estado, s.t_estado, s.hostil = "huye", "huye", 60.0, False
        else:
            s.plan, s.estado, s.hostil = "quieto", "quieto", False
    return a


def _menu_emisora(robot):
    robot.tecla(pygame.K_j, mod=pygame.KMOD_SHIFT)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and _texto(m.opciones[0]).startswith("Emisora: pedir refuerzos"), [_texto(o) for o in m.opciones]
    return m


# ---------------------------------------------------------------------- refuerzos
def test_los_refuerzos_llegan_y_detienen_a_los_que_huyen(robot, datos_de_serie):
    p = _turno(robot)
    AG.AJ.n["refuerzos_llegada"] = 2
    a = _robo(robot, p, n=2)
    dinero = p.j.dinero
    _menu_emisora(robot)
    _elegir(robot, "Emisora: pedir refuerzos")
    assert any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_refuerzos_pedidos"))
    assert a["refuerzos"]["pedidos"] == 1 and a["paga_mult"] == pytest.approx(0.9)
    assert _hasta(robot, lambda: a["refuerzos"]["agentes"], 4)
    agentes = list(a["refuerzos"]["agentes"])
    assert all(ag in p.personas and ag.tipo == "policia" for ag in agentes)
    assert _hasta(robot, lambda: p.trabajo["aviso"] is None, 90), _todo(robot)[-800:]
    assert a["detenidos"] == 2 and a["escapados"] == 0 and a["abatidos"] == 0 and a.get("por_refuerzos") == 2
    assert any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_refuerzos_detienen"))
    assert not any(ag in p.personas for ag in agentes)                  # se van al cerrar el aviso
    assert p.j.dinero > dinero and p.j.policia.get("apercibimientos", 0) == 0


def test_con_refuerzos_quien_huye_no_se_pierde_tan_pronto(robot, datos_de_serie):
    p = _turno(robot)
    AG.AJ.n["refuerzos_llegada"] = 60
    a = _robo(robot, p, n=1)
    s = a["sospechosos"][0]
    x, y = p.pos()
    s.x, s.y = x + AG.AJ("huida_perder_metros") + 20, y
    sv = p.sis.policia_servicio
    assert sv.perdido(a, s, x, y)
    assert sv.pedir_refuerzos()
    assert not sv.perdido(a, s, x, y) and sv.sostiene(a)


def test_hay_un_tope_de_peticiones_y_una_opcion_para_apagarlos(robot, datos_de_serie):
    p = _turno(robot)
    sv = p.sis.policia_servicio
    assert not sv.pedir_refuerzos() and "ningún aviso en curso" in robot.dicho()
    AG.AJ.n.update(refuerzos_max=1, refuerzos_llegada=60)
    a = _robo(robot, p, n=1)
    assert sv.pedir_refuerzos()
    assert not sv.pedir_refuerzos()
    assert "no hay más unidades libres" in robot.dicho() and a["refuerzos"]["pedidos"] == 1
    assert a["paga_mult"] == pytest.approx(0.9)
    p.cfg["policia_refuerzos"] = False
    assert sv.opciones_emisora(Opcion, lambda f: f) == []
    assert not sv.pedir_refuerzos() and "desactivados en Opciones" in robot.dicho()


# ---------------------------------------------------------------------- el traslado de los detenidos
def _esposar(robot, p, a):
    s = a["sospechosos"][0]
    p.rendir_persona(s)
    p.j.x, p.j.y = s.x + 1.0, s.y
    robot.tecla(pygame.K_RETURN)
    return s


def test_los_lleva_una_unidad_como_antes(robot, datos_de_serie):
    p = _turno(robot)
    assert config.POR_DEFECTO["policia_traslado"] == "unidad"
    a = _robo(robot, p, n=1, plan="quieto")
    s = _esposar(robot, p, a)
    assert s not in p.personas and a["detenidos"] == 1
    assert any(f in _todo(robot) for f in AG.AJ.lista("frases_detenido"))
    robot.frames(2)
    assert p.trabajo["aviso"] is None and not p.trabajo.get("custodia")


def test_llevarlo_tu_a_comisaria_cobra_un_extra(robot, datos_de_serie):
    p = _turno(robot, policia_traslado="tu")
    pat = p.trabajo["patrulla"]
    com = p.lugares["comisaria"]
    a = _robo(robot, p, n=1, plan="quieto")
    s = _esposar(robot, p, a)
    assert s in p.personas and getattr(s, "esposado", False) and not s.hostil
    assert any(f in _todo(robot) for f in AG.AJ.lista("frases_esposado_tuyo"))
    robot.frames(2)
    t = p.trabajo
    assert t["aviso"] is None and len(t["custodia"]) == 1                 # el aviso se cobra; él sigue contigo
    ganado = t["ganado"]
    # te sigue esposado
    p.j.x += 10
    robot.frames(60)
    assert s.dist(*p.pos()) < 4
    # Intro junto al coche patrulla, traído hasta aquí, le mete detrás
    pat.x, pat.y = p.j.x + 3, p.j.y
    robot.tecla(pygame.K_RETURN)
    assert t["custodia"][0]["bordo"] and s not in p.personas
    assert any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_subir_detenido"))
    t["espera"] = 0.0
    robot.frames(30)
    assert t["aviso"] is None                                             # con detenidos a tu cargo no entran avisos
    assert p.gps is not None and any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_traslado_gps"))
    robot.tecla(pygame.K_o)
    assert "Detenidos a tu cargo" in robot.app.voz.registro[-1]
    # en el coche, hasta la puerta de la comisaría
    p._subir(pat, False, callar=True)
    dinero = p.j.dinero
    pat.x, pat.y, pat.vel = com.x + 5, com.y, 0.0
    robot.frames(3)
    assert not t["custodia"] and p.j.policia["traslados"] == 1
    assert p.j.dinero - dinero == AG.AJ.entero("traslado_extra") and t["ganado"] - ganado == AG.AJ.entero("traslado_extra")
    assert any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_entrega"))


def test_si_tardas_demasiado_se_escapa_o_se_lo_lleva_otra_unidad(robot, datos_de_serie):
    p = _turno(robot, policia_traslado="tu")
    a = _robo(robot, p, n=2, plan="quieto")
    s1 = _esposar(robot, p, a)
    s2 = _esposar(robot, p, a)
    robot.frames(2)
    c = p.trabajo["custodia"]
    assert len(c) == 2
    c[1]["bordo"] = True                                                  # uno ya va en el coche
    p.personas.remove(s2)
    pat = p.trabajo["patrulla"]
    pat.x, pat.y = p.j.x + 3, p.j.y                                       # lejos de la comisaría: allí se entregaría
    for e in c:
        e["resta"] = 0.5
    dinero = p.j.dinero
    robot.frames(30)
    assert not c and s1 not in p.personas and p.j.policia.get("fugas") == 1
    assert any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_custodia_escapa"))
    assert any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_traslado_tarde"))
    assert p.j.dinero == dinero and not p.j.policia.get("traslados")


def test_al_acabar_el_turno_una_unidad_recoge_a_los_que_llevas(robot, datos_de_serie):
    p = _turno(robot, policia_traslado="tu")
    a = _robo(robot, p, n=1, plan="quieto")
    s = _esposar(robot, p, a)
    robot.frames(2)
    dinero = p.j.dinero
    p.terminar_turno()
    assert s not in p.personas and p.j.dinero == dinero
    assert any(f in _todo(robot) for f in AG.AJ.lista("frases_fin_custodia"))


# ---------------------------------------------------------------------- aturdir a un sospechoso
def test_rociado_o_aturdido_un_sospechoso_se_rinde(robot, datos_de_serie):
    p = _turno(robot)
    AG.AJ.n["aturdido_rinde"] = 100
    a = _robo(robot, p, n=1)
    s = a["sospechosos"][0]
    s.t_gas = 5.0                                                         # lo que hace defensa.gasear al darle
    robot.frames(2)
    assert getattr(s, "rendido", False)
    assert any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_aturdido_rinde"))


# ---------------------------------------------------------------------- la taquilla
def _taquilla(robot, p):
    ops = AG.opciones_comisaria(p, p.lugares["comisaria"], Menu, Opcion)
    o = next(o for o in ops if _texto(o) == "Tu taquilla")
    o.accion()
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "Tu taquilla"
    return m


def test_la_taquilla_da_el_uniforme_y_la_dotacion_y_se_devuelve(robot, datos_de_serie):
    p = _agente(robot)
    assert p.ingresar_policia()
    uni = next(u for u in disfraces.UNIFORMES if u.get("policia"))
    assert uni["id"] in p.dis()["tienes"]                                 # te lo dan al ingresar
    j = p.j
    j.armas["gas_pimienta"] = {"cargador": 1, "reserva": 0}                # un espray tuyo, casi vacío
    m = _taquilla(robot, p)
    assert any(_texto(o).startswith("Tu placa: agente número") for o in m.opciones)
    assert any("Se recoge con el turno empezado" in _texto(o) for o in m.opciones)
    _elegir(robot, "Ponerte el uniforme")
    sv = p.sis.policia_servicio
    assert sv.uniforme_puesto() and sv.factor_paga() == pytest.approx(1.0 + AG.AJ("uniforme_paga") / 100.0)
    assert sv.extra_alto() == AG.AJ("uniforme_alto")
    robot.app.cerrar(m)
    assert p.empezar_turno(p.lugares["comisaria"])
    m = _taquilla(robot, p)
    _elegir(robot, "Recoger la dotación del turno")
    assert "pistola_aturdidora" in j.armas and j.armas["gas_pimienta"]["cargador"] == 5
    assert any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_taquilla_dotacion"))
    assert any(_texto(o).startswith("Ya has recogido la dotación") for o in m.opciones)
    robot.app.cerrar(m)
    p.terminar_turno()
    assert "pistola_aturdidora" not in j.armas and "gas_pimienta" in j.armas     # lo prestado vuelve; lo tuyo, no
    assert any(f.split("{")[0] in _todo(robot) for f in AG.AJ.lista("frases_dotacion_devuelta"))
    assert not j.policia.get("dotacion")
    p.dejar_policia()
    assert uni["id"] not in p.dis()["tienes"] and p.dis()["puesto"] != uni["id"]     # el uniforme del cuerpo se queda


def test_sin_la_taquilla_no_hay_taquilla(robot, datos_de_serie):
    p = _agente(robot, policia_taquilla=False)
    assert p.ingresar_policia()
    ops = AG.opciones_comisaria(p, p.lugares["comisaria"], Menu, Opcion)
    assert not any(_texto(o) == "Tu taquilla" for o in ops)
    assert not p.sis.policia_servicio.uniforme_puesto()


# ---------------------------------------------------------------------- las opciones
def test_las_opciones_estan_en_la_calle_con_su_ayuda(robot):
    assert config.POR_DEFECTO["policia_refuerzos"] is True and config.POR_DEFECTO["policia_taquilla"] is True
    assert config.OPCIONES["policia_traslado"] == ["unidad", "tu"]
    assert {"policia_refuerzos", "policia_traslado", "policia_taquilla"} <= set(opciones_dep.FOTO)
    hechos = cambiar_opciones(robot, ("policia_refuerzos", "policia_traslado", "policia_taquilla"), con={"oficio_policia": True})
    for k, r in hechos.items():
        assert r.seccion.startswith("La calle"), k
    assert hechos["policia_traslado"].despues == "tu" and hechos["policia_refuerzos"].despues is False
