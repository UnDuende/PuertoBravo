"""Marli, la curandera de Fuentefría (marli.py, marli_menus.py), gracias a una propuesta en el foro: su cabaña con su paisaje
de sonido, las consultas que hablan de tu vida de verdad, sus siete protecciones con sus límites, lo que le das, las
hierbas del monte, lo que te enseña, el coqueteo, sus llamadas y los rumores. Jugado como una persona, con teclas y menús;
con sus opciones apagadas, el juego de siempre. Solo sin conexión (contenido_en_linea.json, nunca_en_linea: marli)."""
import json
import os
import random

import pygame

from juego import config, contenido, familia_vida, joyeria, marli as MR, marli_menus as MM, opciones_dep, rutas
from juego.entidades import Jugador, Persona
from juego.i18n import tr
from juego.menus import Menu
from ayudas import partida, elegir as _elegir, texto, al_juego
from ayudas.menus import opciones_del_menu, secciones_del_menu, cambiar_opcion

OPCIONES = ("marli", "marli_protecciones", "marli_llamadas", "marli_rumores", "marli_coqueteo", "historias_delicadas", "marli_reloj")


def elegir(robot, *a, **kw):
    """Elige como ayudas.elegir y deja pasar lo que diga Marli con su voz grabada (una escena encima del menú)."""
    m = _elegir(robot, *a, **kw)
    robot.saltar_dialogos()
    return m


def _sonidos(p):
    oidos = []
    for quien in (p, p.app):
        def envolver(antes):
            def son(n, *a, **kw):
                oidos.append(n)
                return antes(n, *a, **kw)
            return son
        quien.son = envolver(quien.son)
    return oidos


def _a_fuentefria(p, lugar=MR.LUGAR):
    l = p.lugares[lugar]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    if l.get("xy"):                                   # un sitio en mitad del monte: se llega andando hasta él
        p.j.x, p.j.y = l.x + 1.0, l.y
    else:
        x, y, _ = p.mundo.plaza_junto_a(l)
        p.j.x, p.j.y = x, y
    return l


def _entrar(robot, p):
    """Llega a la cabaña y pulsa Intro, como quien juega. Devuelve el menú de la cabaña."""
    al_juego(robot)
    _a_fuentefria(p)
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    m = next((x for x in reversed(robot.app.pila) if isinstance(x, Menu) and "Marli" in str(x.titulo)), None)
    assert m is not None, robot.dicho()[-400:]
    robot.saltar_dialogos()                       # lo que dice Marli al llegar, con su voz grabada, encima del menú
    assert robot.app.pila[-1] is m
    return m


def _p(robot, **kw):
    p = partida(robot, dinero=5000, historias_delicadas=False, **kw)
    p.j.salud = p.j.salud_max
    return p


def _dar_ingredientes(p, **cuantos):
    st = p.j.marli
    st.hierbas = dict(st.hierbas or {})
    for k, n in cuantos.items():
        ing = MR.ficha(p, "marli_ingredientes", k)
        if ing["clase"] == "hierba":
            st.hierbas[k] = n
        elif ing["clase"] == "metal":
            joyeria.estado(p)["metales"][ing["ref"]] = n
        elif ing["clase"] == "piedra":
            for i in range(n):
                joyeria.estado(p)["piedras"].append({"uid": f"t{k}{i}", "piedra": ing["ref"], "quilates": 1.0, "calidad": 50, "tallada": False})
        else:
            for _ in range(n):
                p.j.mochila.append({"id": ing["ref"], "robado": False})


# ====================================================================== las opciones y los datos
def test_cada_opcion_con_su_ayuda_en_vida_y_en_la_foto(robot):
    assert config.POR_DEFECTO["marli_protecciones"] == "normal" and config.OPCIONES["marli_protecciones"] == ["normal", "suaves", "no"]
    for k in ("marli", "marli_llamadas", "marli_rumores", "marli_coqueteo", "historias_delicadas"):
        assert config.POR_DEFECTO[k] is True, k
    robot.nueva_partida()
    ops = opciones_del_menu(robot)
    secciones = secciones_del_menu(robot)
    for k in OPCIONES:
        assert k in opciones_dep.FOTO, k
        assert ops[k].ayuda and len(ops[k].ayuda) > 80, k
        seccion = next(t for t, claves in secciones if k in claves)
        assert seccion.startswith(tr("Vida, reputación y consecuencias")), (k, seccion)
    r = cambiar_opcion(robot, "marli_protecciones", deshacer=False)
    assert r.antes == "normal" and r.despues == "suaves" and "protecciones" in r.ayuda


def test_los_datos_traen_todos_los_numeros_las_frases_y_las_siete_protecciones():
    with open(os.path.join(rutas.DATOS, "marli.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["ajuste_marli"][0]) == set(MR.AJ._n) | set(MR.AJ._l) | {"id"}
    assert [x["id"] for x in d["marli_protecciones"]] == list(MR.PROTECCIONES)
    ings = {x["id"] for x in d["marli_ingredientes"]}
    for x in d["marli_protecciones"] + d["marli_recetas"]:
        assert all(i["id"] in ings for i in x["ingredientes"]), x["id"]
    assert {x["clase"] for x in d["marli_ingredientes"]} == set(MR.CLASES_INGREDIENTE)
    assert all(x["cuando"] in MR.CUANDO for x in d["marli_lecturas"])
    assert {x["verdad"] for x in d["marli_rumores"]} == set(MR.VERDADES)
    assert any("Sabía que vendrías esta noche" in t for t in d["ajuste_marli"][0]["frases_saludo_tormenta"])
    assert any("He preparado café para los dos" in t for t in d["ajuste_marli"][0]["frases_llamada_cafe"])
    from editor import esquema
    for seccion in ("ajuste_marli", "marli_protecciones", "marli_ingredientes", "marli_recetas", "marli_lecturas", "marli_suenos", "marli_rumores", "marli_escenas"):
        assert any(s[0] == seccion for s in esquema.SECCIONES), seccion
    assert any(c["k"] == "marli" for c in esquema.ESQUEMAS["paso"]["campos"])


# ====================================================================== la cabaña
def test_la_cabana_se_abre_con_intro_suena_y_la_primera_vez_se_presenta(robot):
    p = _p(robot, voces_grabadas=False)                 # lo dice el lector, en la presentación del menú (con voces, test_227)
    oidos = _sonidos(p)
    m = _entrar(robot, p)
    st = p.j.marli
    assert st.conocida and st.visitas == 1 and st.amistad == MR.AJ("amistad_conocer") + MR.AJ("amistad_visita")
    assert "Me llamo Marli" in robot.dicho()
    paisaje = next(t for t in getattr(robot.app, "tareas_fondo", ()) if isinstance(t, MM.PaisajeCabana))
    assert paisaje.canales                                        # el fuego, lo que hierve y el viento, en bucle
    paisaje.proximo = paisaje.n + 1
    robot.frames(3)
    assert paisaje.sonados and paisaje.sonados[-1] in MM.SUELTOS + MM.NOCHE + MM.TORMENTA + (MM.MADRUGADA,)
    textos = [texto(o) for o in m.opciones]
    for t in ("Charlar con Marli", "Pedirle una consulta", "Sus protecciones", "Darle algo", "Buscar hierbas", "Que te enseñe", "Despedirte"):
        assert any(x.startswith(t) for x in textos), (t, textos)
    assert all(o.ayuda for o in m.opciones)
    elegir(robot, "Charlar con Marli")
    assert st.amistad == MR.AJ("amistad_conocer") + MR.AJ("amistad_visita") + MR.AJ("amistad_charla")
    elegir(robot, "Despedirte")
    robot.frames(2)
    assert m not in robot.app.pila
    assert paisaje.paso_fondo() and not paisaje.canales          # al salir, se calla
    assert "dialogo" not in oidos or "Me llamo Marli" in robot.dicho()


def test_de_noche_con_tormenta_sabia_que_vendrias(robot):
    p = _p(robot)
    p.j.marli.conocida = True
    p.lluvia = True
    p.reloj = 23 * 60
    _entrar(robot, p)
    assert "Sabía que vendrías esta noche" in robot.dicho()


# ====================================================================== las consultas
def test_la_lectura_habla_de_tu_pareja_y_cobra_una_vez_al_dia(robot):
    p = _p(robot, adultos=True)
    pers = p.dato_adulto("personas")[0]
    p.j.pareja = pers["id"]
    m = _entrar(robot, p)
    dinero = p.j.dinero
    elegir(robot, "Pedirle una consulta")
    elegir(robot, "Que te lea a ti")
    assert pers["nombre"] in robot.dicho()[-500:]
    assert p.j.dinero == dinero - MR.AJ("consulta_precio")
    elegir(robot, "Pedirle una consulta")
    elegir(robot, "Pedirle consejo")
    assert "Hoy ya te he mirado por dentro" in robot.dicho()[-300:] and p.j.dinero == dinero - MR.AJ("consulta_precio")
    assert robot.app.pila[-1] is m


def test_interpreta_un_sueno_de_tu_diario(robot):
    p = _p(robot)
    p.j.suenos_noche.diario = [{"dia": p.dia, "id": "caida", "nombre": "La caída", "tono": "pesadilla", "final": "corte", "texto": "caías desde un tejado"}]
    _entrar(robot, p)
    elegir(robot, "Pedirle una consulta")
    elegir(robot, "Que te interprete un sueño")
    elegir(robot, "Día")
    dicho = robot.dicho()[-500:]
    assert "caías desde un tejado" in dicho and ("pesadillas" in dicho or "Huías" in dicho)


def test_te_aclara_los_rumores_que_has_oido_en_la_taberna(robot):
    p = _p(robot)
    al_juego(robot)
    l = _a_fuentefria(p, "ff_meson")
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    elegir(robot, "Preguntar por la mujer del monte")
    st = p.j.marli
    assert len(st.oidos) == 1
    r = MR.ficha(p, "marli_rumores", st.oidos[0])
    assert r["texto"] in robot.dicho()[-500:]
    assert l.tipo == "taberna"
    _entrar(robot, p)
    elegir(robot, "Pedirle una consulta")
    elegir(robot, "Preguntarle por lo que dicen")
    elegir(robot, r["texto"][:20])
    assert st.aclarados == [r["id"]] and r["aclaracion"][:20] in robot.dicho()[-600:]
    assert any(r["texto"] in t and tr("no sabes si es verdad") not in t for t in MM.rumores_txt(p))


def test_en_el_muelle_se_habla_de_ella(robot):
    p = _p(robot)
    muro = p.sis.marli.muro(random.Random(3))
    assert muro and p.j.marli.oidos
    p.cfg["marli_rumores"] = False
    assert p.sis.marli.muro(random.Random(3)) == []


# ====================================================================== las protecciones
def test_el_velo_pide_amistad_ingredientes_y_dinero_dura_y_tarda_en_volver(robot):
    p = _p(robot)
    st = p.j.marli
    st.conocida, st.amistad = True, 10
    assert p.sis.marli.deteccion() == 1.0
    m = _entrar(robot, p)
    elegir(robot, "Sus protecciones")
    pm = robot.app.pila[-1]
    assert len([o for o in pm.opciones if texto(o) != "Volver"]) == 7
    assert all(len(o.ayuda) > 60 for o in pm.opciones[:7])
    elegir(robot, "El Velo de las Sombras")
    assert "no se lo doy a cualquiera" in robot.dicho()[-300:] and not p.sis.marli.activa("velo")
    st.amistad = 30
    elegir(robot, "El Velo de las Sombras")
    assert "Para eso me hace falta" in robot.dicho()[-300:]
    _dar_ingredientes(p, romero_monte=2, plata=5)
    dinero = p.j.dinero
    elegir(robot, "El Velo de las Sombras")
    assert p.sis.marli.activa("velo") and p.sis.marli.deteccion() == 0.6
    assert p.j.dinero == dinero - 150 and st.hierbas["romero_monte"] == 0 and joyeria.estado(p)["metales"]["plata"] == 0
    _dar_ingredientes(p, romero_monte=2, plata=5)
    elegir(robot, "El Velo de las Sombras")
    assert "no se repite tan pronto" in robot.dicho()[-300:]
    p.cfg["marli_protecciones"] = "suaves"
    assert abs(p.sis.marli.deteccion() - 0.8) < 1e-9
    p.cfg["marli_protecciones"] = "normal"
    al_juego(robot)
    p.pasar_horas(3)
    robot.frames(2)
    assert not p.sis.marli.activa("velo") and "Se te pasa El Velo de las Sombras" in robot.dicho()
    assert m not in robot.app.pila


def test_la_proteccion_de_ultima_hora_salva_una_sola_vez(robot):
    p = _p(robot)
    p.sis.marli.activar("ultima_hora", 600)
    p.danar_jugador(10000, None)
    assert 0 < p.j.salud <= MR.AJ("ultima_hora_salud") and "hospital" in robot.dicho()[-400:]
    assert p.gps is not None
    assert not p.sis.marli.activa("ultima_hora")
    assert not p.sis.marli.salvar_de_la_muerte()


def test_el_instinto_los_caminos_y_el_guardian_cambian_sus_cuentas(robot):
    p = _p(robot)
    sis = p.sis.marli
    assert sis.esquiva() == sis.suerte() == sis.hogar() == 1.0
    h = {"nombre": "Lía", "valores": 20, "carino": 30}
    sin = familia_vida._factor_mal(p, h)
    for k in ("instinto", "caminos", "guardian"):
        sis.activar(k, 120)
    assert sis.esquiva() == 0.75 and sis.suerte() == 1.15 and sis.hogar() == 0.5
    assert abs(familia_vida._factor_mal(p, h) - sin * 0.5) < 1e-9

    class Azar:
        def random(self):
            return 0.21                                # la plata sale con un 20 %: con los caminos abiertos, un 23 %

        def uniform(self, a, b):
            return a
    assert joyeria.activo(p)
    assert any("plata" in t for t in joyeria.hallazgo_mina(p, {}, 1, rng=Azar()))
    sis.st.activas = {"guardian": sis.st.activas["guardian"]}
    assert not any("plata" in t for t in joyeria.hallazgo_mina(p, {}, 1, rng=Azar()))
    p.cfg["marli_protecciones"] = "no"
    sis.activar("guardian", 120)
    assert sis.hogar() == 1.0


def test_la_premonicion_y_la_vision_suenan_antes_del_ataque(robot):
    p = _p(robot)
    oidos = _sonidos(p)
    x, y = p.pos()
    e = Persona("enemigo", x + 50, y)
    e.hostil, e.activo = True, False
    p.personas.append(e)
    p.sis.marli.activar("premonicion", 60)
    p.sis.marli.activar("vision", 60)
    robot.frames(3)
    assert "sueno_giro" in oidos and "Algo viene hacia ti" in robot.dicho()
    assert "detector_radar" in oidos and "Visión Oculta" in robot.dicho()


# ====================================================================== lo que le das, el monte, aprender y preparar
def test_le_das_un_objeto_antiguo_y_te_lo_paga(robot):
    p = _p(robot)
    _dar_ingredientes(p, monedas=1)
    _entrar(robot, p)
    amistad, dinero = p.j.marli.amistad, p.j.dinero
    elegir(robot, "Darle algo")
    elegir(robot, "Darle unas monedas antiguas")
    assert p.j.dinero == dinero + 40 and p.j.marli.amistad == amistad + 4
    assert not any(x.get("id") == "monedas" for x in p.j.mochila)


def test_buscar_hierbas_y_las_raras_solo_sabiendo_reconocerlas():
    class P:
        pass

    class Azar:
        def uniform(self, a, b):
            return 0.0

    p = P()
    p.datos = {"marli_ingredientes": [{"id": "romero", "nombre": "romero", "clase": "hierba", "hallar": 40},
                                      {"id": "flor", "nombre": "flor", "clase": "hierba", "hallar": 5, "raro": True}]}
    p.j = P()
    from juego.estado_marli import EstadoMarli
    p.j.marli = EstadoMarli()
    p.horas = []
    p.pasar_horas = lambda h: p.horas.append(h)
    p.hora_txt = lambda: "10:00"
    p.app = P()
    p.app.dichos = []
    p.app.son = lambda *a, **k: None
    p.app.decir = lambda t, *a: p.app.dichos.append(t)
    assert MM.buscar_hierbas(p, Azar()) == {"romero": 1} and p.horas == [1.0]
    p.j.marli.sabe = ["saber_plantas"]
    assert MM.buscar_hierbas(p, Azar()) == {"romero": 1, "flor": 1} and p.j.marli.hierbas == {"romero": 2, "flor": 1}


def test_te_ensena_un_unguento_lo_preparas_y_lo_usas_desde_el_movil(robot):
    p = _p(robot)
    st = p.j.marli
    st.conocida, st.amistad = True, 30
    _dar_ingredientes(p, arnica=2)
    _entrar(robot, p)
    elegir(robot, "Que te enseñe")
    elegir(robot, "un ungüento de árnica")
    assert "unguento_arnica" in st.sabe
    elegir(robot, "Preparar algo")
    elegir(robot, "un ungüento de árnica")
    assert st.preparados["unguento_arnica"] == 1 and st.hierbas["arnica"] == 0
    al_juego(robot)
    p.j.salud = 40
    MM.menu_movil(p)
    elegir(robot, "Tus preparados")
    elegir(robot, "un ungüento de árnica")
    assert p.j.salud == 65 and st.preparados["unguento_arnica"] == 0


# ====================================================================== el coqueteo, las llamadas y la boda
def test_el_coqueteo_si_os_atraeis_y_decide_ella(robot):
    p = _p(robot, adultos=True, atraccion="todos")
    st = p.j.marli
    st.conocida, st.amistad = True, 20
    _entrar(robot, p)
    elegir(robot, "Coquetear con Marli")
    assert "Vas muy deprisa" in robot.dicho()[-300:] and st.romance == 0
    st.amistad, st.coqueteo_dia = 50, -1
    elegir(robot, "Coquetear con Marli", refrescar=True)
    assert st.romance == MR.AJ("coqueteo_romance")
    p.cfg["atraccion"] = "hombres"
    assert not MM.puede_coquetear(p)


def test_te_invita_a_cafe_si_hace_mucho_que_no_vas(robot):
    p = _p(robot)
    st = p.j.marli
    st.conocida, st.amistad, st.ultima_visita = True, 40, p.dia - 20
    p.pasar_horas(24)
    assert "He preparado café para los dos" in robot.dicho()
    st.llamada_dia = -10
    p.cfg["marli_llamadas"] = False
    antes = robot.dicho()
    p.pasar_horas(24)
    assert robot.dicho().count("He preparado café") == antes.count("He preparado café")


def test_va_a_tu_boda(robot):
    p = _p(robot)
    st = p.j.marli
    st.conocida, st.amistad = True, 60
    p.j.stats["bodas"] = 1
    p.pasar_horas(24)
    assert "Marli" in robot.dicho() and st.bodas == 1


# ====================================================================== apagada, en un servidor, y las partidas de antes
def test_con_marli_apagada_la_cabana_esta_vacia_y_todo_es_como_siempre(robot):
    p = _p(robot, marli=False)
    p.sis.marli.activar("velo", 120)
    assert p.sis.marli.deteccion() == 1.0
    al_juego(robot)
    _a_fuentefria(p)
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    assert "no hay nadie" in robot.dicho()[-300:] and not p.j.marli.conocida
    assert p.sis.marli.opciones_movil() == [] and p.sis.marli.muro(random.Random(1)) == []


def test_en_un_servidor_dice_por_que_no_esta():
    from types import SimpleNamespace
    from juego import mundo
    d = mundo.cargar_datos(traducir=False)
    mundo.restaurar_configuracion()
    p = SimpleNamespace(en_servidor=True, cfg=dict(config.POR_DEFECTO), datos=d, sv={"info": {}, "funciones": []})
    assert not contenido.permite(p, "marli") and not contenido.permite(p, "desaparecidos")
    assert "curandera" in contenido.fuera(p, "marli") and "sin conexión" in contenido.fuera(p, "marli")
    assert MR.LUGAR in mundo.solo_sin_conexion(d, "lugares") and "ff_embotelladora" in mundo.solo_sin_conexion(d, "lugares")
    from juego import enlinea
    assert enlinea.huella_datos(d) == "1d0b33876ae40ff3"


def test_una_partida_de_antes_de_marli_se_carga_sin_conocerla(robot):
    p = _p(robot)
    p.j.marli.amistad = 55
    d = json.loads(json.dumps(p.a_dict()))
    assert d["jugador"]["mrl_amistad"] == 55
    d["jugador"] = {k: v for k, v in d["jugador"].items() if not k.startswith("mrl_")}
    viejo = Jugador()
    viejo.de_dict(d["jugador"])
    assert viejo.marli.amistad == 0 and not viejo.marli.conocida and viejo.marli.activas == {}
    p.cargar_dict(d)
    p.j.marli.amistad, p.j.marli.conocida = 0, False
    assert p.sis.marli.deteccion() == 1.0
    _entrar(robot, p)
    assert p.j.marli.conocida
