"""El trabajo de periodista con la carrera de Periodismo (periodismo.py) y el furgón blindado robado (furgon_blindado.py),
propuestas del foro. Jugado como una persona: llegar a la redacción, Intro, elegir en los menús; ir al sitio del tema,
entrevistar y escribir la crónica; robar el furgón, oír qué se puede hacer con él y abrirlo. Con sus opciones en «no»,
el juego de siempre."""
import json
import os
import random

import pygame

from juego import config, desguace, furgon_blindado as FB, opciones_dep, periodismo as PR, rutas, universidad
from juego.entidades import Jugador, Vehiculo
from juego.i18n import tr
from juego.menus import Menu
from ayudas import partida, elegir, texto, al_juego
from ayudas.menus import opciones_del_menu, secciones_del_menu

SONIDOS = ("pr_redaccion", "pr_teclear", "pr_entrevista", "fb_radial", "fb_abrir", "fb_tinta")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _p(robot, **kw):
    p = partida(robot, dinero=1000, **kw)
    p.j.salud = p.j.salud_max
    return p


def _ir(p, x, y, mapa=None):
    if mapa and p.mundo.id != mapa:
        p.cambiar_mapa(mapa, x, y)
    p.j.x, p.j.y = x, y


def _entrar(robot, p, lugar):
    al_juego(robot)
    l = p.lugares[lugar]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    x, y, _ = p.mundo.plaza_junto_a(l)
    p.j.x, p.j.y = x, y
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    robot.saltar_dialogos()
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()[-300:]
    return m


def _textos(m):
    m.refrescar(False)
    return [texto(o) for o in m.opciones]


def _graduar(p):
    p.uni_graduar(universidad.carrera("grado_periodismo"))


# ====================================================================== opciones y datos
def test_las_opciones_con_su_ayuda_y_en_la_foto(robot):
    assert config.POR_DEFECTO["periodismo"] == "si" and config.OPCIONES["periodismo"] == ["si", "sin_riesgos", "no"]
    assert config.POR_DEFECTO["furgon_blindado"] == "si" and config.OPCIONES["furgon_blindado"] == ["si", "facil", "no"]
    robot.nueva_partida()
    ops = opciones_del_menu(robot)
    secciones = secciones_del_menu(robot)
    for k, sec in (("periodismo", tr("Vida, reputación y consecuencias")), ("furgon_blindado", tr("Golpes, oficios y encargos"))):
        assert k in opciones_dep.FOTO, k
        assert ops[k].ayuda and len(ops[k].ayuda) > 200, k
        seccion = next(t for t, claves in secciones if k in claves)
        assert seccion.startswith(sec), (k, seccion)


def test_los_datos_traen_todo_y_los_sonidos_estan_en_todos_los_packs():
    with open(os.path.join(rutas.DATOS, "vida_civica.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["ajuste_periodismo"][0]) == set(PR.AJ._n) | set(PR.AJ._l) | {"id"}
    medios = {m["id"] for m in d["medios_prensa"]}
    assert "el_faro" in medios and any(m["a_distancia"] for m in d["medios_prensa"])
    assert all(set(e.get("medios_bien") or []) <= medios for e in d["enfoques_prensa"])
    assert any(e.get("denuncia") for e in d["enfoques_prensa"])
    clases = set(PR.CLASES)
    assert all(set(f.get("clases") or []) <= clases and f.get("quien_f") for f in d["fuentes_prensa"])      # para hombre y mujer
    for c in clases:
        assert any(not f.get("clases") or c in f["clases"] for f in d["fuentes_prensa"]), c
    assert {t["quien"] for t in d["temas_prensa"] if t.get("turbio")} == set(PR.QUIENES)
    with open(os.path.join(rutas.DATOS, "golpes_oficios.json"), encoding="utf-8") as f:
        g = json.load(f)
    assert set(g["ajuste_furgon_blindado"][0]) == set(FB.AJ._n) | set(FB.AJ._l) | {"id"}
    with open(os.path.join(rutas.DATOS, "estadio_universidad.json"), encoding="utf-8") as f:
        u = json.load(f)
    grado = next(c for c in u["carreras_universidad"] if c["id"] == "grado_periodismo")
    assert len(grado["asignaturas"]) == 4 and len(grado["preguntas"]) >= 5 and grado["jornada_nombre"] and grado["precio"] > 0
    assert [t["asignatura"] for t in grado["temas"]] == grado["asignaturas"]
    from editor import esquema
    for seccion in ("ajuste_periodismo", "temas_prensa", "fuentes_prensa", "enfoques_prensa", "medios_prensa", "ajuste_furgon_blindado"):
        assert any(s[0] == seccion for s in esquema.SECCIONES), seccion
    carpetas = [os.path.join(RAIZ, "data", "sonidos", x) for x in ("por_defecto", "realista", "alternativo", "retro", "envolvente")]
    carpetas += [os.path.join(RAIZ, "componentes_extra", x, "pack") for x in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia")]
    for c in carpetas:
        for s in SONIDOS:
            assert os.path.exists(os.path.join(c, s + ".flac")), (c, s)


def test_lo_guardado_se_lee_igual():
    j = Jugador()
    j.periodismo.contratado = True
    j.periodismo.buenas = 3
    j.periodismo.demandas = [{"dia": 4, "quien": "una banda", "titular": "T", "calidad": 20}]
    otro = Jugador()
    otro.de_dict(json.loads(json.dumps(j.a_dict())))
    assert otro.periodismo.contratado and otro.periodismo.buenas == 3 and otro.periodismo.demandas[0]["dia"] == 4
    viejo = Jugador()
    viejo.de_dict({k: v for k, v in j.a_dict().items() if not k.startswith("per_")})          # una partida de antes
    assert not viejo.periodismo.contratado and viejo.periodismo.cronicas == 0


# ====================================================================== periodismo
def test_sin_el_grado_no_hay_mesa_y_con_el_grado_si(robot):
    p = _p(robot)
    m = _entrar(robot, p, "periodico")
    assert "Pedir trabajo de periodista" in _textos(m), _textos(m)
    elegir(robot, "Pedir trabajo de periodista")
    assert "Grado en Periodismo" in robot.dicho() and not p.j.periodismo.contratado
    _graduar(p)
    m.refrescar(False)
    elegir(robot, "Pedir trabajo de periodista")
    assert p.j.periodismo.contratado and "mesa" in robot.dicho()
    assert "Tu mesa en la redacción: temas y crónicas" in _textos(m)
    assert any("Tu trabajo de periodista" == texto(o) for o in p.sis.civica.opciones_movil())


def test_una_cronica_de_lo_que_ha_pasado_de_verdad_de_principio_a_fin(robot):
    p = _p(robot)
    _graduar(p)
    st, s = p.j.periodismo, p.sis.periodismo
    st.contratado = True
    p.pe_apuntar("delito_visto", texto="un atraco a mano armada")       # lo que vio la gente ayer o hoy
    temas = s.temas(random.Random(3))
    t = next(x for x in temas if x["id"].startswith("delito_visto"))
    assert "atraco a mano armada" in t["titulo"] and t["clase"] == "sucesos"
    m = _entrar(robot, p, "periodico")
    elegir(robot, "Tu mesa en la redacción")
    elegir(robot, "Pedir un tema")
    elegir(robot, "Sucesos: " + t["titulo"][:20])
    assert st.actual and st.actual["tema"]["id"] == t["id"] and p.gps and "GPS" in robot.dicho()
    al_juego(robot)
    _ir(p, t["x"], t["y"], t["mapa"])
    s._al_tiempo(1, 0.1)
    assert st.actual["llegado"] and "Tu trabajo de periodista" in robot.dicho()
    PR.AJ.n["tacto_negarse"] = 0
    PR.AJ.n["reconoce_pct"] = 0
    s.observar()
    for f, quien in s.fuentes():
        s.entrevistar(f, quien, "tacto")
    assert st.actual["datos"] > 2 and len(st.actual["hechas"]) >= 2
    dinero = p.j.dinero
    m = _entrar(robot, p, "periodico")
    elegir(robot, "Tu mesa en la redacción")
    elegir(robot, "Escribir la crónica")
    elegir(robot, "El Faro")
    elegir(robot, "Riguroso")
    assert p.j.dinero > dinero and st.cronicas == 1 and st.actual is None
    assert "Tu crónica para El Faro" in robot.dicho()
    assert any(r.get("tipo") == "cronica_propia" for r in p.pe_registro(p.dia))      # mañana, en el Diario
    assert st.ultima and st.ultima["medio"] == "El Faro"


def test_la_radio_compra_a_distancia_y_se_comparte_en_la_red(robot):
    p = _p(robot)
    _graduar(p)
    st, s = p.j.periodismo, p.sis.periodismo
    st.contratado = True
    t = s.temas(random.Random(5))[0]
    s.elegir(t)
    st.actual["datos"] = 8.0
    radio = s.medio("radio_puerto")
    assert radio in s.medios_aqui(None) and s.medio("el_faro") not in s.medios_aqui(None)
    enf = next(e for e in s.enfoques() if e["id"] == "humano")
    s.escribir(radio, enf, random.Random(1))
    assert st.cronicas == 1 and st.ultima["medio"] == "Radio Puerto"
    seguidores = p.vp()["red"]["seguidores"]
    assert s.compartir() and p.vp()["red"]["seguidores"] > seguidores and st.ultima["compartida"]


def test_investigar_algo_turbio_trae_presiones_y_el_sobre(robot):
    p = _p(robot)
    _graduar(p)
    st, s = p.j.periodismo, p.sis.periodismo
    st.contratado = True
    PR.AJ.n["presion_pct"] = 100
    PR.AJ.n["directo_negarse"] = 0
    t = next(x for x in s.temas(random.Random(2)) if x["turbio"])
    s.elegir(t)
    _ir(p, t["x"], t["y"], t["mapa"])
    f, quien = s.fuentes()[0]
    s.entrevistar(f, quien, "directo")
    assert st.actual["presion"] == "llamada" and s.puede_escribir() == s.presion_txt()
    dinero, prestigio = p.j.dinero, p.j.ciudadania
    s.responder_presion("sobre")
    assert p.j.dinero > dinero and p.j.ciudadania < prestigio and st.sobres == 1 and st.actual is None


def test_las_demandas_y_las_represalias_y_sin_riesgos_no_hay(robot):
    p = _p(robot)
    st, s = p.j.periodismo, p.sis.periodismo
    st.contratado = True
    st.demandas = [{"dia": p.dia, "quien": "un empresario", "titular": "T", "calidad": 10}]
    st.represalias = [{"dia": p.dia, "quien": "una banda"}]
    p.j.banco = 5000
    salud = p.j.salud
    s._al_dia(p.dia)
    assert p.j.banco == 5000 - PR.AJ.entero("demanda_euros") and p.j.salud < salud and not st.demandas and not st.represalias
    p.cfg["periodismo"] = "sin_riesgos"
    t = next(x for x in s.temas(random.Random(4)) if x["turbio"])
    s.elegir(t)
    st.actual["datos"] = 0.5
    enf = next(e for e in s.enfoques() if e["id"] == "sensacionalista")
    s.escribir(s.medio("el_muelle"), enf, random.Random(1))
    assert not st.demandas and not st.represalias
    p.cfg["periodismo"] = "no"
    assert p.sis.civica.opciones_movil() == [] or all("periodista" not in texto(o) for o in p.sis.civica.opciones_movil())
    from juego import periodismo_menus
    assert periodismo_menus.opciones_lugar(p, p.lugares["periodico"]) == []


# ====================================================================== el furgón blindado
def _apartado(p):
    """Lejos de tu casa (la partida empieza junto a ella, con su garaje): junto al estadio, sin nadie alrededor."""
    l = p.lugares["estadio"]
    x, y, _ = p.mundo.plaza_junto_a(l)
    _ir(p, x, y, l.mapa)


def _furgon(p, dentro=True):
    v = Vehiculo(p.modelos["blindado"], p.j.x + 2, p.j.y, 0)
    p.vehiculos.append(v)
    if dentro:
        p._subir(v, True, callar=True)
        v.vel = 0.0
    return v


def test_al_robarlo_se_dice_que_hacer_y_lo_busca_la_policia(robot):
    p = _p(robot)
    al_juego(robot)
    v = _furgon(p)
    p.sis.furgon._al_tiempo(1, 0.1)
    dicho = robot.dicho()
    assert v.fb_sacas >= 3 and v.fb_baliza and "garaje" in dicho and "radial" in dicho and "baliza" in dicho
    assert p.j.puntos_busqueda > 0
    assert any(texto(o) == "El furgón blindado" for o in p.sis.furgon.opciones_movil())
    assert "lo de dentro" in desguace.por_que_no(v)


def test_abrirlo_en_tu_garaje_con_la_baliza_puesta_trae_a_la_policia(robot):
    p = _p(robot)
    al_juego(robot)
    assert p.sis.furgon.garaje() is not None                  # la partida empieza en tu casa, con garaje
    v = _furgon(p)
    fb = p.sis.furgon
    fb._al_tiempo(1, 0.1)
    p.limpiar_busqueda(hablar=False)
    FB.AJ.n["tinta_garaje"] = 0
    assert "garaje" in fb.abrir() and fb.tarea["sitio"] == "garaje"
    dinero = p.j.dinero
    for _ in range(int(FB.AJ("garaje_segundos") / 0.5) + 2):
        fb._al_tiempo(0.1, 0.5)
    assert v.fb_sacas == 0 and p.j.dinero > dinero and p.j.puntos_busqueda > 0 and "baliza seguía" in robot.dicho()


def test_abrirlo_en_un_sitio_apartado_con_la_radial(robot):
    p = _p(robot)
    al_juego(robot)
    _apartado(p)
    v = _furgon(p)
    fb = p.sis.furgon
    fb._al_tiempo(1, 0.1)
    p.limpiar_busqueda(hablar=False)
    assert "radial" in fb.abrir() and fb.tarea is None          # sin radial no se puede
    p.j.objetos["radial"] = 1
    v.fb_baliza = False
    FB.AJ.n["tinta_apartado"] = 0
    dinero, negro = p.j.dinero, p.hon().get("negro", 0)
    assert fb.abrir() and fb.tarea and fb.tarea["sitio"] == "apartado"
    for _ in range(int(FB.AJ("apartado_segundos") / 0.5) + 2):
        fb._al_tiempo(0.1, 0.5)
    assert fb.tarea is None and v.fb_sacas == 0 and p.j.dinero > dinero + 1000 and p.hon()["negro"] > negro
    assert "cede" in robot.dicho() and p.j.stats["furgones_abiertos"] == 1
    assert "vacío" in fb.abrir()


def test_con_gente_cerca_o_moviendose_no_se_abre(robot):
    p = _p(robot)
    al_juego(robot)
    _apartado(p)
    v = _furgon(p)
    fb = p.sis.furgon
    fb._al_tiempo(1, 0.1)
    p.limpiar_busqueda(hablar=False)
    p.j.objetos["radial"] = 1
    from juego.entidades import Persona
    for k in range(3):
        p.personas.append(Persona("civil", p.j.x + 5 + k, p.j.y + 3))
    assert "demasiada gente" in fb.abrir()
    p.personas = []
    assert fb.abrir() and fb.tarea
    v.vel = 5.0
    fb._al_tiempo(0.1, 0.5)
    assert fb.tarea is None and "moviendo" in robot.dicho()


def test_la_baliza_mantiene_la_busqueda_y_se_arranca(robot):
    p = _p(robot)
    al_juego(robot)
    v = _furgon(p)
    fb = p.sis.furgon
    fb._al_tiempo(1, 0.1)
    p.limpiar_busqueda(hablar=False)
    fb._t_baliza = -999
    fb._al_tiempo(1, 0.1)
    assert p.j.puntos_busqueda > 0 and "baliza" in robot.dicho()
    p.limpiar_busqueda(hablar=False)
    assert fb.arrancar_baliza() and fb.tarea["que"] == "baliza"
    for _ in range(int(FB.AJ("baliza_segundos") / 0.5) + 2):
        fb._al_tiempo(0.1, 0.5)
    assert not v.fb_baliza and "tiras" in robot.dicho()
    fb._t_baliza = -999
    fb._al_tiempo(1, 0.1)
    assert p.j.puntos_busqueda == 0


def test_reventarlo_deja_las_sacas_y_con_la_opcion_en_no_como_antes(robot):
    p = _p(robot)
    al_juego(robot)
    v = _furgon(p, dentro=False)
    v.fb_sacas = 4
    FB.AJ.n["tinta_reventar"] = 100
    antes = len(p.objetos)
    p.explotar(v)
    sacas = [o for o in p.objetos[antes:] if o.tipo == "dinero"]
    assert len(sacas) == 1 and 0 < sacas[0].valor < 4 * FB.AJ("saca_max") and "tinta" in robot.dicho()
    p.cfg["furgon_blindado"] = "no"
    v2 = _furgon(p, dentro=False)
    antes = len(p.objetos)
    p.explotar(v2)
    sacas = [o for o in p.objetos[antes:] if o.tipo == "dinero"]
    assert len(sacas) == 1 and FB.AJ("antes_min") <= sacas[0].valor <= FB.AJ("antes_max")
    v3 = _furgon(p)
    p.sis.furgon._al_tiempo(1, 0.1)
    assert getattr(v3, "fb_sacas", None) is None and p.sis.furgon.opciones_movil() == []
