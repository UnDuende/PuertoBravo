"""Las ideas de los jugadores tras la 1.8.2 (1.8.3): el idioma de las voces grabadas (automático o fijo, por historia, y el
de las voces generadas del protagonista), sacar a los tuyos cuando los detienen (fianza en la comisaría, abogado, esperar
o asaltar el furgón o la comisaría, con su lealtad), el astillero con mejoras para tu barco que se notan al navegar y van
con él, el teatro y los conciertos con su cartelera, vividos por partes y como planes de Vida social, y la funeraria para
despedir a los tuyos. Con las opciones apagadas, las partidas antiguas, el servidor, los datos y el editor, y los sonidos."""
import os

import pygame

from juego import (astillero as AST, catalogo_sonidos, detenidos as DET, encuentros, espectaculos as ESP, funeraria as FUN, i18n, menus_juego, mundo as M,
                   rutas, sintesis, sistemas, voces, vozgen)
from juego.ciudad_viva import Escena
from juego.entidades import Jugador
from juego.menus import Menu
from pruebas.cuentas import SONIDOS

NUEVOS = ("calabozo_puerta", "furgon_traslado", "coche_funebre", "tierra_pala", "astillero_ambiente", "casco_lijado", "helice_montar", "ecosonda",
          "foco_barco", "bodega_cierre", "publico_sala", "telon", "aplausos_teatro", "risas_publico", "afinar_orquesta", "concierto_rock",
          "concierto_pop", "flamenco_palmas", "musica_clasica", "opera_aria")


def _partida(robot):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    return p


def _banda(p, n=3):
    j = p.j
    j.territorios = [b["id"] for m in p.mapas.values() if m.tipo == "ciudad" for b in m.barrios][:3]
    j.banda_nombre = "Los Mirlos"
    j.banda = n
    j.banda_gente = []
    for f in p.banda_fichas():
        f["lealtad"] = 60
    return p.banda_fichas()


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


def _pasar_escena(robot, tope=120, elegir=0):
    """Deja pasar una escena con Intro; en cada momento de elegir, toma la opción `elegir`. Devuelve lo que queda arriba."""
    for _ in range(tope):
        cima = robot.app.pila[-1]
        if isinstance(cima, Escena):
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
        elif isinstance(cima, Menu) and any(isinstance(x, Escena) for x in robot.app.pila):
            cima.i = min(elegir, len(cima.opciones) - 1)
            robot.tecla(pygame.K_RETURN)
        else:
            return cima
    return robot.app.pila[-1]


def _ir(robot, p, lid, hora=None, dia=None):
    l = p.lugares[lid]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    if dia is not None:
        p.dia = dia
    if hora is not None:
        p.reloj = float(hora)
    robot.frames(1)
    return l


# ====================================================================== 1. el idioma de las voces grabadas
def test_idioma_de_las_voces_automatico_y_fijo_por_historia(robot, monkeypatch):
    p = _partida(robot)
    assert voces.eleccion() == "auto" and p.cfg["voces_idioma"] == "auto"
    assert voces.orden_idiomas("auto", "ru") == ["ru", "en", "es"]
    assert voces.orden_idiomas("pl", "vi") == ["pl", "vi", "en", "es"]
    assert {"es", "en", "pl"} <= set(voces.idiomas_grabados())
    # automático: en ruso, sin grabaciones en ruso, inglés; en español, español
    assert voces.idioma_de_historia("historia_principal", "auto", "ru") == "en"
    assert voces.idioma_de_historia("historia_principal", "auto", "es") == "es"
    # fijo: polaco donde lo hay (desde la PR 86 también Rocaviva); donde no lo hay (Bahía del Ocaso), el siguiente que tenga
    assert voces.idioma_de_historia("historia_principal", "pl", "ru") == "pl"
    assert voces.idioma_de_historia("rocaviva", "pl", "ru") == "pl"
    assert voces.idioma_de_historia("valdeolmos", "ru", "ru") == "en"
    # las grabaciones que se buscan de verdad: con el juego en ruso, las de la carpeta inglesa; con polaco fijo, las polacas
    monkeypatch.setattr(i18n, "actual", lambda: "ru")
    voces.refrescar()
    ruta = voces.buscar("m01", 0, 0)
    assert ruta and os.sep + "historia_principal_en" + os.sep in ruta
    p.cfg["voces_idioma"] = "pl"
    voces.refrescar()
    ruta = voces.buscar("m01", 0, 0)
    assert ruta and os.sep + "historia_principal_pl" + os.sep in ruta
    rc = voces.buscar("rc1", 0, 0)
    assert rc and os.sep + "rocaviva_pl" + os.sep in rc                # desde la PR 86, Rocaviva también en polaco
    # el generador del protagonista, en el mismo idioma que las voces, si lo tiene (Phonon: español e inglés)
    assert vozgen.idioma() == "en"
    p.cfg["voces_idioma"] = "es"
    assert vozgen.idioma() == "es"
    p.cfg["voces_idioma"] = "auto"
    voces.refrescar()


def test_la_opcion_del_idioma_de_las_voces_se_cambia_con_las_flechas(robot):
    p = _partida(robot)
    menus_juego.opciones(robot.app)
    _elegir(robot, "Voz")
    m = robot.app.pila[-1]
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith("Idioma de las voces grabadas"))
    assert "automático" in m.opciones[m.i].texto and "inglés" in (m.opciones[m.i].ayuda or "")
    robot.tecla(pygame.K_RIGHT)
    assert p.cfg["voces_idioma"] == voces.idiomas_grabados()[0]
    robot.tecla(pygame.K_LEFT)
    assert p.cfg["voces_idioma"] == "auto"


# ====================================================================== 2. sacar a los tuyos
def test_detenido_aviso_al_movil_y_fianza_en_la_comisaria(robot):
    p = _partida(robot)
    f = _banda(p)[0]
    assert p.det_detener(f, "redada")
    d = f["det"]
    assert d["fianza"] >= 600 and d["traslado"] == p.dia + 2 and d["sale"] > p.dia + 5 and f["baja"] >= p.dia
    assert "Fianza" in robot.dicho() or "fianza" in robot.dicho()
    c = p.lug(d["comisaria"])
    assert c is not None and c.tipo == "comisaria"
    # en Tu banda, los tuyos detenidos
    ops = DET.opciones_banda(p, Menu, __import__("juego.menus", fromlist=["x"]).Opcion)
    assert ops and "1" in ops[0].texto
    # en la comisaría donde está, la fianza; pagarla le saca y sube la lealtad suya y de la banda
    _ir(robot, p, c.id, hora=12 * 60)
    p.j.dinero = 5000
    otros = [o["lealtad"] for o in p.banda_fichas() if o is not f]
    menus_juego.lugar(p, c)
    _elegir(robot, "Pagar la fianza de " + f["n"])
    assert "det" not in f and not f.get("detenido") and f["baja"] < p.dia and f["lealtad"] == 80
    assert [o["lealtad"] for o in p.banda_fichas() if o is not f] == [x + 3 for x in otros]
    assert p.j.stats["banda_liberados"] == 1 and p.j.dinero == 5000 - d["fianza"]


def test_abogado_de_pago_de_oficio_y_esperar(robot):
    p = _partida(robot)
    a, b, c = _banda(p)
    for x in (a, b, c):
        p.det_detener(x)
    pago = next(x for x in p.det_abogados() if x["precio"])
    oficio = next((x for x in p.det_abogados() if not x["precio"]), None)
    p.j.dinero = 20000
    ok, texto = p.det_mandar_abogado(a, pago)
    assert ok and a["det"]["sale"] == p.dia + 1
    if oficio is not None:
        antes = b["det"]["sale"] - p.dia
        ok, _ = p.det_mandar_abogado(b, oficio)
        assert ok and b["det"]["sale"] - p.dia < antes
    c["lealtad"] = 25
    sale_c = c["det"]["sale"]
    p.dia += 1
    p.dia_detenidos()
    assert "det" not in a and a["lealtad"] == 80                      # el abogado le ha sacado
    p.dia = sale_c
    p.dia_detenidos()
    assert p.banda_ficha(c["id"]) is None                             # esperó sin que nadie hiciera nada y, muy quemado, se va
    assert p.j.stats["banda_abandonados"] >= 1


def test_el_traslado_y_asaltar_el_furgon(robot):
    p = _partida(robot)
    f = _banda(p)[0]
    p.det_detener(f)
    assert p.det_puede_asaltar(f, "furgon")                           # hoy no sale el furgón
    assert p.det_puede_asaltar(f, "comisaria") == ""
    p.dia = f["det"]["traslado"]
    p.dia_detenidos()
    assert "Monteferro" in robot.dicho()
    assert p.det_puede_asaltar(f, "furgon") == ""
    assert p.det_asaltar(f, "furgon")
    ms = p.mision
    assert ms and ms["def"]["id"] == "rescate_furgon" and [x["tipo"] for x in ms["def"]["pasos"]] == ["ir", "eliminar", "recoger", "policia"]
    assert ms["def"]["pasos"][0]["limite"] > 0
    ms["def"]["al_completar"]()                                       # sale bien: libre, con la lealtad más alta
    assert "det" not in f and f["lealtad"] == 90 and p.j.stats["banda_rescates"] == 1
    p.abandonar_mision()
    # al día siguiente del traslado ya está en Monteferro: ni furgón ni comisaría
    g = p.banda_fichas()[1]
    p.det_detener(g)
    p.dia = g["det"]["traslado"]
    p.dia_detenidos()                                                  # sigue en el calabozo y ve el aviso del furgón
    p.dia += 1
    p.dia_detenidos()
    assert g["det"]["prision"] and p.det_puede_asaltar(g, "comisaria") and p.det_fianza(g) > g["det"]["fianza"]


def test_si_vuelves_despues_del_traslado_te_dan_otro_dia(robot):
    p = _partida(robot)
    f = _banda(p)[0]
    p.det_detener(f)
    f["det"]["sale"] = p.dia + 30                                     # que no salga solo antes (la espera es al azar, de seis a diez días)
    p.dia = f["det"]["traslado"] + 3                                  # estabas fuera cuando salía el furgón
    p.dia_detenidos()
    assert not f["det"]["prision"]
    assert f["det"]["traslado"] == p.dia + 1
    assert "mañana" in robot.dicho()
    p.dia = f["det"]["traslado"]
    p.dia_detenidos()
    assert not f["det"]["prision"] and p.det_puede_asaltar(f, "furgon") == ""
    p.dia += 1
    p.dia_detenidos()
    assert f["det"]["prision"]


def test_detenidos_con_la_opcion_apagada_y_en_un_servidor(robot):
    p = _partida(robot)
    f = _banda(p)[0]
    p.cfg["detenidos_banda"] = False
    assert not p.det_detener(f) and "det" not in f
    assert DET.opciones_banda(p, Menu, __import__("juego.menus", fromlist=["x"]).Opcion) == []
    p.cfg["detenidos_banda"] = True
    p.en_servidor = True
    assert not p.det_activo()
    p.en_servidor = False
    # una partida de antes: las fichas sin «det» siguen igual
    j = Jugador()
    j.de_dict({"banda": 2, "banda_gente": [{"n": "Lolo", "id": 1, "baja": 0}]})
    assert j.espectaculos == {} and j.banda_gente[0].get("det") is None


def test_la_redada_de_la_banda_usa_los_detenidos(robot, monkeypatch):
    p = _partida(robot)
    _banda(p, 12)
    import juego.banda_propia as BP
    monkeypatch.setattr(BP.random, "random", lambda: 0.0)
    avisos = []
    p._bp_policia(avisos)
    assert len(p.det_lista()) == 1


# ====================================================================== 3. el astillero
def _barco(p, modelo="lancha", **extra):
    l = p.lugares["nautica_pb"]
    emb = p.lug(l.get("embarcadero"))
    mo = p.modelos[modelo]
    b = dict({"modelo": modelo, "nombre": mo["nombre"], "salud": mo["salud"], "en": emb.id}, **extra)
    p.j.barcos.append(b)
    return l, emb, b


def test_el_astillero_monta_mejoras_que_se_notan_y_van_con_el_barco(robot):
    p = _partida(robot)
    l, emb, b = _barco(p)
    _ir(robot, p, l.id, hora=11 * 60)
    p.j.dinero = 100000
    menus_juego.lugar(p, l)
    _elegir(robot, "El astillero: mejorar tu barco")
    assert "astillero_ambiente" in [c.nombre for c in robot.app.mez.canales if c]
    _elegir(robot, b["nombre"])
    _elegir(robot, "Motor marino")
    _elegir(robot, "Casco reforzado")
    _elegir(robot, "Sonar y ecosonda")
    _elegir(robot, "Bodega con nevera")
    _elegir(robot, "Luces de navegación")
    assert b["astillero"] == {"motor_barco": 1, "casco": 1, "sonar": 1, "bodega": 1, "luces": 1}
    assert b["salud"] == p.modelos["lancha"]["salud"] * 1.25
    assert p.j.stats["mejoras_barco"] == 5
    ficha = p.ast_ficha(b)
    assert "mejoras del astillero" in ficha and "sonar" in ficha and "bodega" in ficha
    # la ficha comparada: un modelo de serie frente al tuyo mejorado
    from juego import ficha_vehiculo
    nombre, mo, mej = ficha_vehiculo.tuyo_para_comparar(p, barco=True)
    assert mej == {"barco:motor_barco": 1, "barco:casco": 1, "barco:sonar": 1, "barco:bodega": 1, "barco:luces": 1}
    assert "con tus mejoras" in ficha_vehiculo.comparar(p.modelos["lancha"], nombre, mo, mej) or "mejoras" in ficha_vehiculo.comparar(p.modelos["lancha"], nombre, mo, mej)
    # al zarpar, las lleva puestas: más velocidad, más casco
    while robot.app.pila[-1] is not p:
        robot.app.cerrar(robot.app.pila[-1])
    _ir(robot, p, emb.id)
    menus_juego.lugar(p, emb)
    _elegir(robot, "Zarpar con tu barco")
    v = p.j.veh
    assert v is not None and v.mejoras_barco == b["astillero"]
    assert abs(sistemas.factor_velocidad(v) - 1.08) < 1e-6 and abs(v.salud_max - p.modelos["lancha"]["salud"] * 1.25) < 1e-6
    # el sonar hace picar antes; la bodega hace que valga más; las luces, de noche, hacen oír las balizas de más lejos
    assert p.ast_pesca_espera() == 0.75 and p.ast_valor_pez() == 1.15
    p.reloj = 23 * 60.0
    assert p.ast_alcance_mar() == 1.5
    p.reloj = 12 * 60.0
    assert p.ast_alcance_mar() == 1.0
    # al atracar, el barco vuelve al amarre con todo
    v.salud = 50.0
    muelle = next(x for x in p.mundo.lugares.values() if x.tipo == "muelle" and p.lug(x.get("a_lugar")) is not None)
    p.j.x, p.j.y = v.x, v.y = muelle.x, muelle.y
    v.vel = 0
    menus_juego.lugar(p, muelle)
    _elegir(robot, "Atracar")
    nuevo = p.j.barcos[-1]
    assert nuevo["astillero"] == b["astillero"] and nuevo["salud"] == 50.0 and p.j.barco_actual is None


def test_el_astillero_repara_los_golpes_aunque_el_casco_este_al_maximo(robot):
    p = _partida(robot)
    tope = p.modelos["lancha"]["salud"] * 1.75
    l, emb, b = _barco(p, astillero={"casco": 3}, salud=tope / 4)
    _ir(robot, p, l.id, hora=11 * 60)
    p.j.dinero = 100000
    menus_juego.lugar(p, l)
    _elegir(robot, "El astillero: mejorar tu barco")
    _elegir(robot, b["nombre"])
    coste = p.ast_coste_reparar(b)
    assert coste > 0
    assert "está al 25 por ciento" in next(o.texto for o in robot.app.pila[-1].opciones if o.texto.startswith("Reparar los golpes"))
    reloj = p.reloj
    _elegir(robot, "Reparar los golpes del casco")
    assert b["salud"] == tope and p.j.dinero == 100000 - coste and p.reloj > reloj
    assert p.j.stats["reparaciones_barco"] == 1 and "como nuevo" in robot.dicho()
    # ya entero: no se cobra nada otra vez
    _elegir(robot, "Reparar los golpes del casco: está como nuevo")
    assert p.j.dinero == 100000 - coste and p.j.stats["reparaciones_barco"] == 1
    # cuanto más tocado, más cuesta
    b["salud"] = tope / 2
    medio = p.ast_coste_reparar(b)
    assert 0 < medio < coste


def test_barco_con_combustible_gasta_reposta_y_remolque(robot):
    p = _partida(robot)
    p.cfg["combustible"] = True
    l, emb, b = _barco(p, astillero={"deposito_barco": 1})
    p.j.dinero = 5000
    _ir(robot, p, emb.id)
    menus_juego.lugar(p, emb)
    _elegir(robot, "Zarpar con tu barco")
    v = p.j.veh
    cap = AST.deposito(p.modelos["lancha"]) * 1.35
    assert p.gasta(v) and abs(__import__("juego.combustible", fromlist=["x"]).capacidad(v) - cap) < 1e-6
    v.litros = 0.5
    v.vel = 10.0
    for _ in range(40):
        if not p.gastar_combustible(v, 1.0):
            break
    assert v.seco and "gasóleo" in robot.dicho()
    assert p.asistencia_carretera()                                   # en el mar: Salvamento remolca a puerto
    assert p.j.barco_actual is None and p.mundo.tipo != "mar" and p.j.barcos[-1]["litros"] >= 20
    assert p.j.stats["remolques_barco"] == 1
    # sin el astillero, el barco no gasta, como siempre
    p.cfg["astillero"] = False
    assert AST.opcion_nautica(p, l, Menu, __import__("juego.menus", fromlist=["x"]).Opcion) is None


# ====================================================================== 4. teatro y conciertos
def test_la_cartelera_y_una_funcion_vivida_por_partes(robot):
    p = _partida(robot)
    assert len(ESP.SALAS) >= 5 and len(ESP.FUNCIONES) >= 10
    assert {f["genero"] for f in ESP.FUNCIONES} >= {"comedia", "drama", "musical", "pop", "rock", "flamenco", "clasica", "opera"}
    f = next(x for x in ESP.FUNCIONES if x["id"] == "cuatro_bodas")
    sala = next(s for s in ESP.SALAS if s["id"] == f["sala"])
    dia = next(d for d in range(1, 9) if encuentros.dia_semana(p, d) in f["dias"])
    l = _ir(robot, p, sala["lugar"], hora=f["hora"] - 30, dia=dia)
    p.j.dinero = 500
    animo = p.j.animo = 40.0
    menus_juego.lugar(p, l)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any(t.startswith("Taquilla: Cuatro bodas") for t in textos) and any(t.startswith("La cartelera de") for t in textos)
    assert any(t.startswith("Ver la película de hoy") for t in textos)  # el cine sigue poniendo su película
    _elegir(robot, "Taquilla")
    _elegir(robot, "Ir sol")
    assert isinstance(robot.app.pila[-1], Escena) and p.j.dinero == 500 - f["precio"]
    _pasar_escena(robot)
    assert p.j.stats["funciones_teatro"] == 1 and p.j.animo > animo and "cuatro_bodas" in p.esp()["vistas"]
    assert "Sales de" in robot.dicho() or "función" in robot.dicho()


def test_el_teatro_y_el_concierto_son_planes_de_vida_social(robot):
    p = _partida(robot)
    acts = {a["id"]: a for a in encuentros.planes(p)}
    assert "teatro" in acts and "concierto" in acts
    assert ESP.es_plan(acts["teatro"]) and ESP.tipo_plan(acts["concierto"]) == "concierto"
    pers = p.dato_adulto("personas")[0]
    huecos = encuentros.huecos_plan(p, pers, acts["teatro"])
    assert huecos and all("en la puerta" in t for t, _ in huecos)
    assert encuentros.precio_plan(p, acts["concierto"]) > 0
    # con la opción apagada, no se proponen
    p.cfg["espectaculos"] = False
    ids = {a["id"] for a in encuentros.planes(p)}
    assert "teatro" not in ids and "concierto" not in ids
    p.cfg["espectaculos"] = True
    # la cita: con la función de hoy, se entra juntos y al acabar cuenta como una cita
    f = next(x for x in ESP.FUNCIONES if x["tipo"] == "concierto" and x["sala"] == "cine_verano")
    dia = next(d for d in range(1, 9) if encuentros.dia_semana(p, d) in f["dias"])
    l = _ir(robot, p, "cine_playa", hora=f["hora"] - 20, dia=dia)
    p.j.dinero = 1000
    assert ESP.cita(p, pers, acts["concierto"], l)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and pers["nombre"] in m.titulo
    _elegir(robot, "Entrar juntos")
    _pasar_escena(robot)
    assert p.j.stats["conciertos_vistos"] == 1


def test_espectaculos_con_la_opcion_apagada(robot):
    p = _partida(robot)
    p.cfg["espectaculos"] = False
    l = p.lugares["cine_pb"]
    assert not ESP.es_sala(p, l) and ESP.opciones_lugar(p, l, Menu, __import__("juego.menus", fromlist=["x"]).Opcion) == []


# ====================================================================== 5. la funeraria
def test_despedir_a_los_tuyos_en_el_cementerio(robot):
    p = _partida(robot)
    fs = _banda(p, 4)
    p.fun_caido(fs[0])
    assert len(p.fun_caidos()) == 1 and "funeraria" in robot.dicho()
    from juego import museos
    lid = museos.CEMENTERIOS[0]["lugar"]
    l = _ir(robot, p, lid, hora=12 * 60)
    p.j.dinero = 5000
    lealtad = [o["lealtad"] for o in p.banda_fichas()]
    menus_juego.lugar(p, l)
    _elegir(robot, "La funeraria")
    _elegir(robot, fs[0]["n"])
    assert isinstance(robot.app.pila[-1], Escena) and p.j.dinero == 5000 - FUN.AJ.entero("precio")
    _pasar_escena(robot)
    assert not p.fun_caidos() and p.j.stats["funerales_banda"] == 1
    assert [o["lealtad"] for o in p.banda_fichas()] == [x + 4 for x in lealtad]


def test_si_nadie_le_despide_la_banda_lo_nota(robot):
    p = _partida(robot)
    fs = _banda(p, 3)
    p.fun_caido(fs[0])
    antes = [o["lealtad"] for o in p.banda_fichas()]
    p.dia += FUN.AJ.entero("plazo_dias") + 1
    p.dia_funeraria()
    assert [o["lealtad"] for o in p.banda_fichas()] == [x - 3 for x in antes]
    p.cfg["funerales_banda"] = False
    p.fun_caido(fs[1])
    assert len(p.fun_caidos()) == 1


# ====================================================================== 6. datos, editor y sonidos
def test_los_datos_y_el_editor(robot):
    d = M.cargar_datos()
    for k in M.SECCIONES_FORO_183:
        assert d[k], k
    from editor import esquema as E
    for t in ("ajuste_detenidos_banda", "ajuste_funeraria", "ajuste_astillero", "mejora_barco", "ajuste_espectaculos", "sala_espectaculo", "funcion_espectaculo"):
        assert t in E.ESQUEMAS, t
    assert all(s in [x[0] for x in E.SECCIONES] for s in M.SECCIONES_FORO_183)
    # la huella del mundo del servidor no cambia: no hay lugares nuevos
    from juego import enlinea
    assert enlinea.huella_datos(d) == "1d0b33876ae40ff3"


def test_los_sonidos_nuevos_en_todos_los_packs(robot):
    S = sintesis.generar()
    assert set(NUEVOS) <= set(S) and sintesis.VERSION_CACHE >= 44 and len(S) == SONIDOS
    for n in NUEVOS:
        assert n in catalogo_sonidos.FICHAS, n
    for carpeta in ("por_defecto", "alternativo", "envolvente", "realista", "retro"):
        archivos = set(sintesis.archivos_de(os.path.join(rutas.DATA, "sonidos", carpeta)))
        assert set(NUEVOS) <= archivos and len(archivos) == SONIDOS, carpeta
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack")
    assert set(NUEVOS) <= set(sintesis.archivos_de(genny))
