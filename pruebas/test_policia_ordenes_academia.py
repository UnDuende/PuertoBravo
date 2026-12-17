"""Trabajar de policía y la policía (foro, 1.8.8): las órdenes a quien patrulla contigo por la emisora, el conductor que se
va tras la multa o el aviso, la academia de policía antes de la placa y lo dura que es la policía cuando te dispara.

Se juega como una persona: Mayúsculas J para la emisora, Intro para elegir, y la comisaría con sus opciones.
"""
import pygame
import pytest

from juego import academia_policia as AC, agente as AG, config, policia_dureza as DU, policia_equipo as EQ
from juego.menus import Menu, Opcion

from pruebas.test_171_tanda5 import _agente, _aviso, _solo_avisos, _todo, _texto, _elegir, _hasta
from pruebas.test_190_policia_refuerzos_traslado import _turno, _robo, datos_de_serie  # noqa: F401
from ayudas.menus import cambiar_opcion


def _oidos(monkeypatch, p):
    oidos = []
    real_app, real_p = p.app.son, p.son
    monkeypatch.setattr(p.app, "son", lambda nombre, *a, **k: (oidos.append(nombre), real_app(nombre, *a, **k))[1])
    monkeypatch.setattr(p, "son", lambda nombre, *a, **k: (oidos.append(nombre), real_p(nombre, *a, **k))[1])
    return oidos


def _emisora(robot):
    robot.tecla(pygame.K_j, mod=pygame.KMOD_SHIFT)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    return m


# ---------------------------------------------------------------------- A. las órdenes a quien patrulla contigo
def test_las_opciones_nuevas_estan_en_el_menu_con_su_ayuda(robot):
    assert config.POR_DEFECTO["policia_ordenes"] is True and config.POR_DEFECTO["policia_conductor_marcha"] is True
    assert config.POR_DEFECTO["policia_academia"] == "normal" and config.POR_DEFECTO["policia_dureza"] == "normal"
    c = cambiar_opcion(robot, "policia_ordenes", con={"oficio_policia": True, "policia_companero": "al_azar"})
    assert "emisora" in c.ayuda and "Mayúsculas J" in c.ayuda and "Solo jugando en solitario" in c.ayuda
    c = cambiar_opcion(robot, "policia_conductor_marcha", con={"oficio_policia": True})
    assert "multa" in c.ayuda and "se va" in c.ayuda
    c = cambiar_opcion(robot, "policia_academia", con={"oficio_policia": True})
    assert "academia" in c.ayuda and "directo" in c.ayuda and "tiro" in c.ayuda
    c = cambiar_opcion(robot, "policia_dureza")
    assert c.antes == "normal" and "Dificultad" in c.ayuda and "servidor" in c.ayuda


def test_tu_companera_persigue_a_un_sospechoso_le_esposa_y_te_trae_la_patrulla(robot, datos_de_serie, monkeypatch):
    p = _turno(robot, policia_companero="companera")
    robot.frames(2)
    eq = p.sis.policia_equipo
    q = eq.companero()
    assert q is not None and q in p.personas
    EQ.AJ.n.update(orden_informe_cada=1, orden_forcejeo=0.3, orden_reduce_pct=100, companero_trae_min=1, companero_trae_max=2)
    a = _robo(robot, p, n=2, plan="huye")
    uno, otro = a["sospechosos"]
    q.x, q.y = p.mundo.punto_libre(p.j.x + 1, p.j.y)
    oidos = _oidos(monkeypatch, p)
    m = _emisora(robot)
    assert _texto(m.opciones[0]).startswith("Emisora: pedir refuerzos")       # lo de antes, primero
    assert any(_texto(o).startswith("Tu compañera, " + q.nombre + ", ") and "cómo vas" in _texto(o) for o in m.opciones)
    assert any(_texto(o).startswith("Orden: ve a por " + uno.nombre) for o in m.opciones)
    _elegir(robot, "Orden: ve a por " + otro.nombre)
    ordenes = p.sis.patrulla_ordenes
    assert ordenes.orden == "detener" and ordenes.obj is otro and "emisora" in oidos
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_orden_detener"))
    # tú vas a por el otro: te alejas y ella sigue con el suyo, que no se da por perdido mientras ella le siga de cerca
    uno.plan, uno.estado, uno.hostil = "quieto", "quieto", False
    assert _hasta(robot, lambda: otro not in a["sospechosos"], 25), (q.dist(otro.x, otro.y), _todo(robot)[-600:])
    assert a["detenidos"] == 1 and a.get("por_companero") == 1 and a.get("vivos") == 1 and not a["escapados"]
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_companero_detiene")) and "esposas" in oidos
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_persigue_informe"))     # dice cómo le va
    assert ordenes.orden == "conmigo"


def test_si_se_le_suelta_lo_dice_y_sigue_detras(robot, datos_de_serie):
    p = _turno(robot, policia_companero="companero")
    robot.frames(2)
    q = p.sis.policia_equipo.companero()
    EQ.AJ.n.update(orden_forcejeo=0.2, orden_reduce_pct=0)
    a = _robo(robot, p, n=1, plan="quieto")
    s = a["sospechosos"][0]
    q.x, q.y = p.mundo.punto_libre(s.x + 1, s.y)
    assert p.sis.patrulla_ordenes.ordenar("detener", s)
    assert _hasta(robot, lambda: p.sis.patrulla_ordenes.aturdido > 0, 5), _todo(robot)[-400:]
    assert any(f.replace("{nombre}", q.nombre).replace("{sospechoso}", s.nombre) in _todo(robot) for f in EQ.AJ.lista("frases_se_suelta"))
    assert s in a["sospechosos"] and p.sis.patrulla_ordenes.obj is s and s.estado == "huye"


def test_te_sigue_con_la_patrulla_y_al_subirte_se_acaba_la_orden(robot, datos_de_serie, monkeypatch):
    p = _turno(robot, policia_companero="al_azar")
    robot.frames(2)
    pat = p.trabajo["patrulla"]
    q = p.sis.policia_equipo.companero()
    oidos = _oidos(monkeypatch, p)
    m = _emisora(robot)
    _elegir(robot, "Orden: sígueme con la patrulla")
    assert p.sis.patrulla_ordenes.orden == "patrulla" and q not in p.personas and "arranque" in oidos
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_orden_patrulla"))
    # andas una manzana: el coche va detrás de ti con el motor en marcha
    x0, y0 = pat.x, pat.y
    p.j.x, p.j.y = p.mundo.punto_libre(pat.x + 90, pat.y)
    lejos = pat.dist(p.j.x, p.j.y)
    robot.frames(150)
    assert (pat.x, pat.y) != (x0, y0) and pat.dist(p.j.x, p.j.y) < lejos and pat.canal is not None
    # ¿cómo vas?
    robot.app.voz.registro.clear()
    m = _emisora(robot)
    _elegir(robot, p.sis.policia_equipo.trato().capitalize())
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_estado_patrulla"))
    p._subir(pat, False, callar=True)
    robot.frames(2)
    assert p.sis.patrulla_ordenes.orden == "conmigo" and q not in p.personas


def test_esperame_aqui_y_traeme_la_patrulla(robot, datos_de_serie):
    p = _turno(robot, policia_companero="companera")
    robot.frames(2)
    q = p.sis.policia_equipo.companero()
    pat = p.trabajo["patrulla"]
    m = _emisora(robot)
    _elegir(robot, "Orden: espérame aquí")
    x, y = q.x, q.y
    p.j.x, p.j.y = p.mundo.punto_libre(p.j.x + 40, p.j.y)
    robot.frames(60)
    assert (q.x, q.y) == (x, y) and q in p.personas
    EQ.AJ.n.update(companero_trae_min=1, companero_trae_max=2)
    m = _emisora(robot)
    _elegir(robot, "Orden: tráeme la patrulla")
    assert _hasta(robot, lambda: pat.dist(*p.pos()) < 15, 6)
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_trae_llega"))
    assert p.sis.patrulla_ordenes.orden == "conmigo"


def test_sin_la_opcion_no_hay_ordenes(robot, datos_de_serie):
    p = _turno(robot, policia_companero="companera", policia_ordenes=False)
    robot.frames(2)
    m = _emisora(robot)
    assert not any(_texto(o).startswith("Orden:") for o in m.opciones)
    robot.tecla(pygame.K_ESCAPE)
    assert not p.sis.patrulla_ordenes.ordenar("espera")


# ---------------------------------------------------------------------- B. el conductor se va tras la multa o el aviso
def _conductor_parado(robot, p):
    _solo_avisos(p, "temerario")
    a = _aviso(robot, p)
    v = a["veh"]
    p._parar_vehiculo(a, "")
    p.trabajo["patrulla"].x, p.trabajo["patrulla"].y = p.mundo.punto_libre(v.x + 60, v.y + 60)
    p.j.x, p.j.y = p.mundo.punto_libre(v.x + 3, v.y)
    return a, v


@pytest.mark.parametrize("que", ["Ponerle una multa", "Dejarlo en un aviso"])
def test_tras_la_multa_o_el_aviso_el_conductor_arranca_y_se_va(robot, datos_de_serie, monkeypatch, que):
    p = _turno(robot)
    a, v = _conductor_parado(robot, p)
    oidos = _oidos(monkeypatch, p)
    robot.tecla(pygame.K_RETURN)
    _elegir(robot, que)
    assert p.trabajo["aviso"] is None
    assert v.ia == "trafico" and v.ocupado and v.tag is None and not v.hostil and "arranque" in oidos
    assert any(f in _todo(robot) for f in EQ.AJ.lista("frases_conductor_marcha"))
    x0, y0 = v.x, v.y
    p.j.x, p.j.y = p.mundo.punto_libre(v.x, v.y + 25)                 # te apartas: con el agente delante, el coche espera (es lo que debe)
    robot.frames(120)
    assert v.dist(x0, y0) > 5 or v not in p.vehiculos                 # se aleja calle abajo


def test_sin_la_opcion_o_con_el_coche_destrozado_se_queda(robot, datos_de_serie):
    p = _turno(robot, policia_conductor_marcha=False)
    a, v = _conductor_parado(robot, p)
    robot.tecla(pygame.K_RETURN)
    _elegir(robot, "Ponerle una multa")
    assert v.ia == "aparcado" and not v.ocupado and v in p.vehiculos
    p.cfg["policia_conductor_marcha"] = True
    p.trabajo["espera"] = 0.0
    a, v = _conductor_parado(robot, p)
    v.salud = v.salud_max * 0.1
    robot.tecla(pygame.K_RETURN)
    _elegir(robot, "Dejarlo en un aviso")
    assert v.ia == "aparcado" and not v.ocupado


# ---------------------------------------------------------------------- C. la academia de policía
def _comisaria(p):
    return AG.opciones_comisaria(p, p.lugares["comisaria"], Menu, Opcion)


def _op(ops, empieza):
    return next(o for o in ops if _texto(o).startswith(empieza))


def test_la_academia_clases_pruebas_y_jura(robot, datos_de_serie, monkeypatch):
    p = _agente(robot)
    j = p.j
    p.reloj = (p.reloj // 1440) * 1440 + 9 * 60                    # las nueve de la mañana
    AC.AJ.n.update(dias_normal=2, fisica_base=100, tiro_base=100)
    ops = _comisaria(p)
    o = _op(ops, "Matricularte en la academia de policía")
    assert "2 días" in _texto(o) and "400 euros" in _texto(o) and "Opciones" in o.ayuda
    assert not any(_texto(x).startswith("Ingresar en la policía") for x in ops)
    oidos = _oidos(monkeypatch, p)
    o.accion()
    assert not p.es_agente() and j.dinero == 1600 and j.policia_equipo.academia["dias"] == 2 and "timbre_clase" in oidos
    # una clase al día
    _op(_comisaria(p), "Ir a clase: la 1 de 2").accion()
    assert j.policia_equipo.academia["hechas"] == 1 and AC.AJ.lista("temas")[0] in _todo(robot)
    assert "Hoy ya has ido a clase" in _texto(_op(_comisaria(p), "Ir a clase"))
    _op(_comisaria(p), "Ir a clase").accion()
    assert j.policia_equipo.academia["hechas"] == 1
    p.dia += 1
    p.reloj = (p.reloj // 1440) * 1440 + 22 * 60                   # de noche no hay clase
    _op(_comisaria(p), "Ir a clase").accion()
    assert j.policia_equipo.academia["hechas"] == 1 and "no hay clase" in robot.dicho()
    p.reloj = (p.reloj // 1440) * 1440 + 1440 + 10 * 60
    _op(_comisaria(p), "Ir a clase").accion()
    assert j.policia_equipo.academia["hechas"] == 2 and any(f in _todo(robot) for f in AC.AJ.lista("frases_fin_clases"))
    # las pruebas: física y tiro aprueban con todo preparado; la teórica, contestando
    ops = _comisaria(p)
    _op(ops, "Prueba física").accion()
    p.reloj = (p.reloj // 1440) * 1440 + 10 * 60                   # cada prueba lleva sus horas: la siguiente, otra vez de mañana
    _op(_comisaria(p), "Prueba de tiro").accion()
    assert j.policia_equipo.academia["pruebas"].get("fisica") and j.policia_equipo.academia["pruebas"].get("tiro") and "examen_aprobado" in oidos
    assert not p.es_agente()
    p.reloj = (p.reloj // 1440) * 1440 + 10 * 60
    _op(_comisaria(p), "Prueba teórica").accion()
    for _ in range(AC.AJ.entero("n_preguntas")):
        m = robot.app.pila[-1]
        assert isinstance(m, Menu) and m.titulo.startswith("Pregunta")
        q = next(x for x in AC.PREGUNTAS if m.titulo.endswith(x["pregunta"]))
        _elegir(robot, q["opciones"][q["correcta"]])
    assert p.es_agente() and p.rango_policia_txt() == "agente en prácticas"
    assert j.policia_equipo.academia.get("graduado") and "titulo" in oidos
    assert any(f.split("{")[0] in _todo(robot) for f in AC.AJ.lista("frases_jura"))
    # quien ya pasó por la academia y deja la placa, vuelve con el curso de siempre
    p.dejar_policia()
    assert _texto(_op(_comisaria(p), "Ingresar en la policía")).startswith("Ingresar en la policía: curso")


def test_la_prueba_suspendida_se_repite_otro_dia(robot, datos_de_serie):
    p = _agente(robot)
    p.reloj = (p.reloj // 1440) * 1440 + 9 * 60
    AC.AJ.n.update(dias_normal=1, fisica_base=0, fisica_prep=0, fisica_nivel=0)
    assert p.sis.academia_policia.matricularse() and p.sis.academia_policia.ir_a_clase()
    assert p.sis.academia_policia.prueba_fisica() is False
    st = p.j.policia_equipo.academia
    assert st["repetir"]["fisica"] == p.dia + 1 and "a partir del día" in _texto(_op(_comisaria(p), "Prueba física"))
    assert p.sis.academia_policia.prueba_fisica() is None           # hoy no
    # la teórica sin saber nada: suspendes
    p.reloj = (p.reloj // 1440) * 1440 + 10 * 60
    assert p.sis.academia_policia.prueba_teorica() is not None
    for _ in range(AC.AJ.entero("n_preguntas")):
        _elegir(robot, "No lo sé")
    assert not st["pruebas"].get("teorica") and st["repetir"]["teorica"] == p.dia + 1


def test_con_ingreso_directo_como_antes(robot, datos_de_serie):
    p = _agente(robot, policia_academia="directo")
    ops = _comisaria(p)
    assert _op(ops, "Ingresar en la policía: curso de 400 euros") and not any("academia" in _texto(o) for o in ops)


def test_sin_aprecio_de_los_vecinos_no_te_matriculas(robot, datos_de_serie):
    p = _agente(robot)
    p.j.ciudadania = 5.0
    o = _op(_comisaria(p), "Matricularte")
    assert "vecinos" in _texto(o)
    assert not p.sis.academia_policia.matricularse() and not p.j.policia_equipo.academia


def test_la_academia_se_guarda_en_la_partida(robot, datos_de_serie):
    p = _agente(robot)
    p.reloj = (p.reloj // 1440) * 1440 + 9 * 60
    assert p.sis.academia_policia.matricularse() and p.sis.academia_policia.ir_a_clase()
    from juego.entidades import Jugador
    otro = Jugador()
    otro.de_dict(p.j.a_dict())
    assert otro.policia_equipo.academia["hechas"] == 1


# ---------------------------------------------------------------------- D. lo dura que es la policía
class _Agente:
    tipo = "policia"


def test_los_grados_de_la_policia_dura(robot):
    p = robot.nueva_partida()
    d = p.sis.policia_dureza
    ag = _Agente()
    p.j.estrellas = 5
    p.cfg["policia_dureza"] = "normal"
    assert (d.punteria(ag), d.dano(ag), d.cadencia(ag), d.caida(ag)) == (1.0, 1.0, 1.0, 0.6)
    p.cfg["policia_dureza"] = "suave"
    assert d.punteria(ag) < 1.0 and d.dano(ag) < 1.0 and d.cadencia(ag) > 1.0
    p.cfg["policia_dureza"] = "dura"
    dura5 = (d.punteria(ag), d.dano(ag))
    p.j.estrellas = 2
    dura2 = (d.punteria(ag), d.dano(ag))
    assert dura5[0] > dura2[0] > 1.0 and dura5[1] > dura2[1] > 1.0 and d.caida(ag) < 0.6
    p.j.estrellas = 5
    p.cfg["policia_dureza"] = "implacable"
    assert d.punteria(ag) > dura5[0] and d.dano(ag) > dura5[1] and d.cadencia(ag) < 1.0
    assert d.punteria(object()) == 1.0                               # solo la policía
    p.en_servidor = True
    assert d.grado() == "normal" and d.dano(ag) == 1.0               # en un servidor manda el servidor
    p.en_servidor = False


def _tiroteo(robot, p, grado, monkeypatch):
    from pruebas.test_171_calle import _persona, _vaciar
    _vaciar(p)
    p.cfg["policia_dureza"] = grado
    p.j.estrellas = 5
    p.j.salud, p.j.blindaje = 100.0, 0.0
    agente = _persona(p, "policia", 8, nombre="Policía", arma="pistola", hostil=True, estado="ataca", t_disparo=0.01, activo=True)
    agente.ha_resistido = True
    monkeypatch.setattr(p, "_andar_hacia", lambda *a, **k: None)
    monkeypatch.setattr(p.sis.heridas, "al_herido", lambda *a, **k: 0.0)
    disparos = []
    real = p.danar_jugador
    monkeypatch.setattr(p, "danar_jugador", lambda dano, origen: (disparos.append(dano), real(dano, origen))[1])
    robot.frames(90)
    monkeypatch.setattr(p, "danar_jugador", real)
    return disparos


def test_implacable_hace_mas_dano_que_normal(robot, monkeypatch, datos_de_serie):
    import random as R
    monkeypatch.setattr(R, "random", lambda: 0.0)                   # todos los disparos aciertan
    from pruebas.test_171_calle import _empezar
    p = _empezar(robot, invulnerable=True, sin_policia=False)        # el daño se apunta antes de que la invulnerabilidad lo pare
    p.t_policia = 1e9
    normal = _tiroteo(robot, p, "normal", monkeypatch)
    assert normal
    duro = _tiroteo(robot, p, "implacable", monkeypatch)
    assert duro and max(duro) > max(normal) * 1.5
