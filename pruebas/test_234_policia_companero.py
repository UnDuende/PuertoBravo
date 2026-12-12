"""La policía, por los dos lados (policia_equipo.py, agente.py, agente_servicio.py y calle.py).

Rendirse con la búsqueda alta: la pista al llegar al nivel tres, la ayuda de la cárcel, el agente que no llega hasta ti y
la detención con el juicio y la cárcel. La patrulla llena: lo dice una vez, sin un error en bucle que tapa el motor, y
explica qué hacer con quien no cabe; una unidad viene a recogerle. Y, de agente: el compañero o la compañera que trae la
patrulla, el rango alto (patrulla fija, mejor equipo, escuadrón contra las bandas, detenidos vivos y el informe de cada
baja) y la cámara corporal.

Se juega como una persona: Mayúsculas H para rendirse, Intro para esposar y subir al detenido, Mayúsculas J y la emisora.
"""
import pygame
import pytest

from juego import agente as AG, config, opciones_dep, policia_equipo as EQ
from juego.menus import Dialogo, Menu, Opcion

from pruebas.test_171_calle import _empezar, _persona, _hasta, _todo
from pruebas.test_171_tanda5 import _texto, _elegir
from pruebas.test_190_policia_refuerzos_traslado import _turno, _robo, _esposar, datos_de_serie  # noqa: F401
from ayudas.menus import cambiar_opciones, cambiar_opcion


def _apuntar_sonidos(monkeypatch, p):
    oidos = []
    real_app, real_p = p.app.son, p.son
    monkeypatch.setattr(p.app, "son", lambda nombre, *a, **k: (oidos.append(nombre), real_app(nombre, *a, **k))[1])
    monkeypatch.setattr(p, "son", lambda nombre, *a, **k: (oidos.append(nombre), real_p(nombre, *a, **k))[1])
    return oidos


# ---------------------------------------------------------------------- A. rendirse con la búsqueda alta
def test_al_llegar_al_nivel_tres_se_dice_como_rendirse(robot, datos_de_serie):
    p = _empezar(robot)
    p.cfg["sin_policia"] = False
    p.t_policia = 1e9
    p.poner_busqueda(2)
    robot.frames(2)
    assert "Mayúsculas H" not in robot.dicho()
    p.poner_busqueda(3)
    robot.frames(2)
    assert p.j.estrellas == 3
    assert "Mayúsculas H" in _todo(robot) and "disparan" in _todo(robot)


def test_la_ayuda_de_la_carcel_explica_como_rendirse(robot):
    c = cambiar_opcion(robot, "justicia_carcel")
    assert "Mayúsculas H" in c.ayuda and "cualquier nivel" in c.ayuda


def test_rendido_a_nivel_cuatro_con_la_carcel_te_detienen_aunque_el_agente_no_llegue(robot, datos_de_serie, monkeypatch):
    p = _empezar(robot, justicia_carcel=True, invulnerable=False)
    j = p.j
    j.dinero = 3000
    p.poner_busqueda(4)
    robot.frames(2)
    p.t_policia = 1e9                                            # solo el agente que ponemos
    agente = _persona(p, "policia", 6, nombre="Policía", arma="subfusil", hostil=True, estado="ataca", t_disparo=0.05, activo=True)
    real = p._andar_hacia
    monkeypatch.setattr(p, "_andar_hacia", lambda q, *a, **k: None if q is agente else real(q, *a, **k))      # una esquina le bloquea
    salud = j.salud
    robot.tecla(pygame.K_h, pygame.KMOD_SHIFT)
    assert p.rendido and "Levantas las manos" in robot.dicho()
    assert _hasta(robot, lambda: j.stats.get("detenciones", 0) == 1, EQ.AJ("rendicion_espera") + 10), _todo(robot)[-600:]
    assert j.salud == salud and j.estrellas == 0 and j.stats.get("rendiciones") == 1


# ---------------------------------------------------------------------- B. la patrulla llena
def _cuatro_detenidos(robot, p):
    AG.AJ.n["entrega_metros"] = 0.5                              # que no los entregue por estar el robo junto a una comisaría
    a = _robo(robot, p, n=4, plan="quieto")
    for _ in range(4):
        _esposar(robot, p, a)
    robot.frames(2)
    c = p.trabajo["custodia"]
    assert len(c) == 4
    pat = p.trabajo["patrulla"]
    pat.x, pat.y = p.mundo.punto_libre(p.j.x + 3, p.j.y)
    for e in c:
        e["p"].x, e["p"].y = p.mundo.punto_libre(pat.x + 1, pat.y + 1)
    return c, pat


def test_la_patrulla_llena_lo_dice_una_vez_y_no_suena_en_bucle(robot, datos_de_serie, monkeypatch):
    p = _turno(robot, policia_traslado="tu")
    c, pat = _cuatro_detenidos(robot, p)
    oidos = _apuntar_sonidos(monkeypatch, p)
    robot.app.voz.registro.clear()
    p._subir(pat, False, callar=True)                            # te subes con los cuatro al lado
    robot.frames(90)
    assert sum(1 for e in c if e["bordo"]) == AG.AJ.entero("traslado_plazas") == 3
    fuera = next(e for e in c if not e["bordo"])
    assert oidos.count("error") <= 1, oidos.count("error")        # antes, un error cada fotograma encima del motor
    dicho = _todo(robot)
    assert dicho.count(fuera["nombre"] + " no cabe") == 1, dicho
    assert "Mayúsculas J" in dicho and "unidad" in dicho


def test_una_unidad_recoge_al_que_no_cabe(robot, datos_de_serie):
    p = _turno(robot, policia_traslado="tu")
    c, pat = _cuatro_detenidos(robot, p)
    p._subir(pat, False, callar=True)
    robot.frames(3)
    fuera = next(e for e in c if not e["bordo"])
    EQ.AJ.n["recogida_llegada"] = 3
    robot.tecla(pygame.K_j, mod=pygame.KMOD_SHIFT)
    _elegir(robot, "Emisora: pedir una unidad")
    assert fuera.get("unidad") and any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_recogida_pedida"))
    dinero = p.j.dinero
    p.j.veh.x += 250                                             # te vas con los otros tres: él espera a la unidad
    p.j.x, p.j.y = p.j.veh.x, p.j.veh.y
    assert _hasta(robot, lambda: fuera not in c, 8)
    assert p.j.policia.get("traslados") == 1 and not p.j.policia.get("fugas")
    assert p.j.dinero - dinero == int(AG.AJ("traslado_extra") * EQ.AJ("recogida_paga") / 100.0)
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_recogida_llega"))


def test_pedir_refuerzos_sin_aviso_trae_una_unidad_para_el_esposado(robot, datos_de_serie):
    """Con la patrulla lejos y el aviso ya cerrado, «pedir refuerzos» manda una unidad a por el esposado."""
    p = _turno(robot, policia_traslado="tu")
    AG.AJ.n["entrega_metros"] = 0.5
    a = _robo(robot, p, n=1, plan="quieto")
    s = _esposar(robot, p, a)
    robot.frames(2)
    assert p.trabajo["aviso"] is None and len(p.trabajo["custodia"]) == 1
    EQ.AJ.n["recogida_llegada"] = 2
    assert p.sis.policia_servicio.pedir_refuerzos()
    assert _hasta(robot, lambda: not p.trabajo["custodia"], 6)
    assert s not in p.personas and p.j.policia.get("traslados") == 1


# ---------------------------------------------------------------------- C. el compañero o la compañera de patrulla
def test_la_companera_va_en_el_coche_y_trae_la_patrulla_para_subir_al_detenido(robot, datos_de_serie):
    p = _turno(robot, policia_traslado="tu", policia_companero="companera")
    AG.AJ.n["entrega_metros"] = 0.5
    st = p.j.policia_equipo
    assert st.companero["sexo"] == "companera" and st.companero["nombre"] in EQ.AJ.lista("companeras")
    assert "tu compañera" in _todo(robot)
    robot.frames(2)
    eq = p.sis.policia_equipo
    q = eq.companero()
    assert q is not None and q in p.personas and q.tipo == "policia" and not q.hostil
    pat = p.trabajo["patrulla"]
    p._subir(pat, False, callar=True)
    robot.frames(2)
    assert q not in p.personas                                    # va contigo en el coche
    p.salir_vehiculo(forzado=True)
    robot.frames(2)
    assert q in p.personas
    EQ.AJ.n.update(companero_trae_min=1, companero_trae_max=2)
    a = _robo(robot, p, n=1, plan="quieto")                       # el robo, lejos de la patrulla
    assert pat.dist(*p.pos()) > EQ.AJ("companero_metros")
    s = _esposar(robot, p, a)
    assert _hasta(robot, lambda: pat.dist(*p.pos()) < 15, 8), (pat.dist(*p.pos()), _todo(robot)[-400:])
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_trae"))
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_trae_llega")) and q in p.personas
    p.j.x, p.j.y = p.mundo.punto_libre(pat.x + 2, pat.y)
    s.x, s.y = p.j.x + 1, p.j.y
    robot.tecla(pygame.K_RETURN)
    assert p.trabajo["custodia"][0]["bordo"] and s not in p.personas
    p.terminar_turno()
    robot.frames(2)
    assert q not in p.personas and eq.companero() is None


def test_sin_compania_no_hay_companero(robot, datos_de_serie):
    assert config.POR_DEFECTO["policia_companero"] == "no"
    p = _turno(robot)
    robot.frames(3)
    assert p.sis.policia_equipo.companero() is None and not any(getattr(q, "companero", False) for q in p.personas)


# ---------------------------------------------------------------------- D. el rango alto
def _rango(p, n):
    p.j.stats["serv_policia"] = AG.AJ.entero("ascenso_cada") * n
    assert p.rango_policia() == n


def test_con_rango_patrulla_fija_mejor_equipo_y_la_misma_persona(robot, datos_de_serie):
    p = _turno(robot, policia_companero="al_azar")
    base = p.trabajo["patrulla"].salud_max
    p.terminar_turno()
    _rango(p, EQ.AJ.entero("rango_patrulla_fija"))
    j = p.j
    j.blindaje = 0.0
    assert p.empezar_turno(p.lugares["comisaria"])
    pat = p.trabajo["patrulla"]
    assert pat.nombre == EQ.AJ.lista("nombre_patrulla_fija")[0]
    assert pat.salud_max == pytest.approx(base * EQ.AJ("patrulla_fija_blindaje") / 100.0)
    assert "pistola" in j.armas and j.blindaje == EQ.AJ("equipo_chaleco")
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_equipo"))
    nombre = j.policia_equipo.companero["nombre"]
    p.terminar_turno()
    assert "pistola" not in j.armas                               # el arma del equipo se devuelve
    for _ in range(4):
        assert p.empezar_turno(p.lugares["comisaria"])
        assert j.policia_equipo.companero["nombre"] == nombre     # patrulla fija: siempre la misma persona
        p.terminar_turno()


def test_los_detenidos_vivos_valen_mas_y_cada_baja_queda_en_el_informe(robot, datos_de_serie):
    p = _turno(robot)
    a = _robo(robot, p, n=2, plan="quieto")
    vivo, caido = a["sospechosos"]
    caido.ha_resistido = True                                     # te atacó: la baja está justificada
    p.danar_persona(caido, 999)
    _esposar(robot, p, a)
    assert _hasta(robot, lambda: p.trabajo["aviso"] is None, 5)
    texto = _todo(robot)
    assert any(f.replace("{euros}", str(EQ.AJ.entero("vivo_extra"))) in texto for f in EQ.AJ.lista("frases_vivos"))
    assert EQ.AJ.frase("frases_informe", nombre=caido.nombre, motivo=EQ.AJ.lista("motivo_resistia")[0]) in texto
    inf = p.j.policia_equipo.informes
    assert len(inf) == 1 and inf[0]["nombre"] == caido.nombre and inf[0]["motivo"] == EQ.AJ.lista("motivo_resistia")[0]
    ops = AG.opciones_comisaria(p, p.lugares["comisaria"], Menu, Opcion)
    o = next(o for o in ops if _texto(o).startswith("Tus informes de bajas: 1"))
    o.accion()
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and caido.nombre in _texto(m.opciones[0])
    robot.app.cerrar(m)
    # sin la opción, ni extra ni informe
    p.cfg["policia_rango"] = False
    p.trabajo["espera"] = 0.0
    robot.app.voz.registro.clear()
    a = _robo(robot, p, n=1, plan="quieto")
    _esposar(robot, p, a)
    assert _hasta(robot, lambda: p.trabajo["aviso"] is None, 5)
    assert not any(f.replace("{euros}", str(EQ.AJ.entero("vivo_extra"))) in _todo(robot) for f in EQ.AJ.lista("frases_vivos"))


def test_con_rango_alto_el_escuadron_acompana_en_la_redada_y_se_va_al_acabar(robot, datos_de_serie):
    from pruebas.test_184_policia_bandas import _poli
    p = _poli(robot, rango=EQ.AJ.entero("rango_escuadron"))
    assert p.pb_redada("Los Calaveras")
    robot.frames(2)
    esc = [q for q in p.personas if getattr(q, "escuadron", False)]
    assert len(esc) == EQ.AJ.entero("escuadron_n") and all(q.tipo == "aliado" for q in esc)
    assert any(f.split("{")[0] in _todo(robot) for f in EQ.AJ.lista("frases_escuadron"))
    p.fallar_mision("prueba")
    robot.saltar_dialogos()
    robot.frames(3)
    assert not any(getattr(q, "escuadron", False) for q in p.personas)
    # con menos rango, no hay escuadrón
    _rango(p, EQ.AJ.entero("rango_escuadron") - 1)
    assert p.sis.policia_equipo.escuadron_operacion("redada") == 0


# ---------------------------------------------------------------------- E. la cámara corporal
def _camara_y_denuncias(**ajustes):
    EQ.AJ.n.update(denuncia_pct=100, denuncia_min=0, denuncia_max=0.1, **ajustes)


def test_la_camara_se_enciende_y_se_apaga_en_la_emisora(robot, datos_de_serie, monkeypatch):
    p = _turno(robot, policia_camara=True)
    assert "Tu cámara corporal está apagada" in _todo(robot)
    oidos = _apuntar_sonidos(monkeypatch, p)
    robot.tecla(pygame.K_j, mod=pygame.KMOD_SHIFT)
    _elegir(robot, "Cámara corporal: apagada")
    assert p.j.policia_equipo.camara and "go_grabar" in oidos
    robot.tecla(pygame.K_j, mod=pygame.KMOD_SHIFT)
    _elegir(robot, "Cámara corporal: encendida")
    assert not p.j.policia_equipo.camara and "go_grabado" in oidos
    d = p.j.a_dict()
    assert d["peq_camara"] is False and "peq_companero" in d


def test_con_el_aviso_grabado_la_denuncia_se_desestima(robot, datos_de_serie):
    p = _turno(robot, policia_camara=True)
    _camara_y_denuncias(chantaje_pct=0)
    p.sis.policia_equipo.cambiar_camara()
    a = _robo(robot, p, n=1, plan="quieto")
    _esposar(robot, p, a)
    assert _hasta(robot, lambda: any(f in _todo(robot) for f in EQ.AJ.lista("frases_denuncia_grabada")), 6), _todo(robot)[-500:]
    assert not p.j.policia.get("apercibimientos") and p.j.policia_equipo.denuncias.get("desestimadas") == 1


def test_sin_grabacion_la_denuncia_puede_costar_un_apercibimiento(robot, datos_de_serie):
    p = _turno(robot, policia_camara=True)
    _camara_y_denuncias(chantaje_pct=0, denuncia_prospera=100)
    a = _robo(robot, p, n=1, plan="quieto")
    _esposar(robot, p, a)
    assert _hasta(robot, lambda: p.j.policia.get("apercibimientos") == 1, 6), _todo(robot)[-500:]
    assert EQ.AJ.lista("motivo_denuncia")[0] in _todo(robot)


def test_el_chantaje_sin_grabacion_se_paga_o_se_rechaza(robot, datos_de_serie):
    p = _turno(robot, policia_camara=True)
    _camara_y_denuncias(chantaje_pct=100, denuncia_prospera=0)
    a = _robo(robot, p, n=1, plan="quieto")
    _esposar(robot, p, a)
    assert _hasta(robot, lambda: isinstance(robot.app.pila[-1], Menu) and "si no le das" in robot.app.pila[-1].titulo, 6)
    dinero = p.j.dinero
    _elegir(robot, "Pagarle")
    assert p.j.dinero == dinero - EQ.AJ.entero("chantaje_euros") and not p.j.policia.get("apercibimientos")


def test_lo_que_haces_mal_con_la_camara_encendida_se_investiga(robot, datos_de_serie):
    p = _turno(robot, policia_camara=True)
    EQ.AJ.n["denuncia_pct"] = 0
    p.sis.policia_equipo.cambiar_camara()
    a = _robo(robot, p, n=1, plan="quieto")
    s = a["sospechosos"][0]
    p.rendir_persona(s)
    dinero = p.j.dinero
    p.danar_persona(s, 999)                                        # abatir a quien ya se había rendido
    assert _hasta(robot, lambda: p.trabajo is None or p.trabajo.get("aviso") is None, 5)
    assert EQ.AJ.lista("frases_camara_investiga")[0] in _todo(robot)
    assert p.j.policia_equipo.investigaciones == 1 and p.j.dinero == dinero      # la paga del aviso, retenida
    assert EQ.AJ.frase("frases_informe", nombre=s.nombre, motivo=EQ.AJ.lista("motivo_rendido")[0]) in _todo(robot)


# ---------------------------------------------------------------------- las opciones
def test_las_opciones_estan_en_la_calle_con_su_ayuda(robot):
    assert config.POR_DEFECTO["policia_rango"] is True and config.POR_DEFECTO["policia_camara"] is False
    assert config.OPCIONES["policia_companero"] == ["no", "al_azar", "companero", "companera"]
    assert config.OPCIONES["policia_denuncias"] == ["pocas", "normal", "muchas"]
    claves = ("policia_companero", "policia_rango", "policia_camara", "policia_denuncias")
    assert set(claves) <= set(opciones_dep.FOTO)
    hechos = cambiar_opciones(robot, claves, con={"oficio_policia": True, "policia_camara": True})
    for k, r in hechos.items():
        assert r.seccion.startswith("La calle") and len(r.ayuda) > 80, k
    assert "compañera" in hechos["policia_companero"].ayuda and "grabación" in hechos["policia_camara"].ayuda
