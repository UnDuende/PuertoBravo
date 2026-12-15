"""Tu banda como una organización de verdad (issue 73 y el foro, 1.8.1): el cupo con barrios, sede y fama hasta un tope
alto, los que te acompañan a la vez, los rangos y los ascensos, el mando, las tareas que pasan aunque no estés (vigilar,
defender, cobrar protección), la policía, la caja, los que piden entrar, disolver la banda (despedidas, barrios devueltos,
la caja y lo invertido, la calma de las bandas enemigas y volver a fundar otra), las partidas antiguas, el servidor
(solo sin conexión; el tope de miembros como opción del dueño), el editor y los sonidos."""
import json
import os

import pygame

from juego import banda_propia as BP, catalogo_sonidos, menus_banda, mundo as M, rutas, sintesis, sistemas
from juego.entidades import Jugador
from pruebas.cuentas import SONIDOS

NUEVOS = ("banda_disuelta", "banda_ascenso", "banda_caja", "banda_candidato", "banda_sede", "banda_calma")


class _Siempre:
    """Un azar que siempre sale bien (random() da 0)."""

    def random(self):
        return 0.0

    def choice(self, x):
        return x[0]

    def uniform(self, a, b):
        return a

    def randint(self, a, b):
        return a


def _partida(robot):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    return p


def _barrios(p, n):
    ids = [b["id"] for m in p.mapas.values() if m.tipo == "ciudad" for b in m.barrios]
    return ids[:n]


def _banda(p, n, barrios=3, **attrs):
    j = p.j
    j.territorios = _barrios(p, barrios)
    j.banda_nombre = "Los Mirlos"
    j.banda = n
    j.banda_gente = []
    for f in p.banda_fichas():
        f.update({"lealtad": 70})
        f.update(attrs)
    return p.banda_fichas()


# ====================================================================== 1. tamaño y compañía
def test_el_cupo_sale_de_barrios_sede_y_fama_hasta_un_tope_alto(robot):
    p = _partida(robot)
    j = p.j
    assert BP.tope() == 60 > 10 and sistemas.tope_banda() == 60
    assert sistemas.cupo(j) == 0                                  # sin territorios no hay banda
    j.territorios = _barrios(p, 1)
    assert sistemas.cupo(j) == 2
    j.territorios = _barrios(p, 4)
    assert sistemas.cupo(j) == 5
    j.reputacion = 55
    assert BP.plazas_fama(j) == 5 and sistemas.cupo(j) == 10
    # la sede
    j.dinero = 10 ** 6
    s = BP.SEDES[0]
    ok, frase = p.bp_comprar_sede(s)
    assert ok and BP.sede(j) is s and sistemas.cupo(j) == 10 + s["plazas"] and s["nombre"] in frase
    grande = next(x for x in BP.SEDES if x["barrios_min"] > 4)
    assert "barrios" in p.bp_sede_motivo(grande) and p.bp_comprar_sede(grande)[0] is False
    j.territorios = _barrios(p, 30)
    j.reputacion = 500
    for x in BP.SEDES[1:]:
        assert p.bp_comprar_sede(x)[0], x["id"]
    assert BP.tope(j) > 60 and sistemas.cupo(j) <= BP.tope(j)        # con varias sedes, el tope crece (1.8.6, foro 1066)
    BP.MODO_TOPE["modo"] = "fijo"
    assert sistemas.cupo(j) == BP.tope(j) == 60                     # fijo, como antes: con todo, el tope
    assert "al completo" in sistemas.sin_sitio_en_banda(j)
    BP.MODO_TOPE["modo"] = "sedes"
    # lo invertido en la sede cuenta
    assert p.bp()["invertido"] > 0


def test_se_puede_tener_mucha_gente_pero_acompanan_pocos_a_la_vez(robot):
    p = _partida(robot)
    j = p.j
    j.reputacion = 100
    fichas = _banda(p, 30, barrios=30)
    assert len(fichas) == 30 and sistemas.cupo(j) >= 30
    n, frase = sistemas.llamar(p)
    tope = BP.AJ.entero("acompanan_max")
    assert n == tope and len(sistemas.miembros_presentes(p)) == tope and "se quedan esperando" in frase
    assert sistemas.llamar(p)[0] == 0 and "más a la vez no caben" in sistemas.llamar(p)[1]
    # vienen primero los que tienen la tarea de acompañarte; los que vigilan siguen a lo suyo
    sistemas.despedir(p)
    elegido = fichas[-1]
    elegido["tarea"] = "acompanar"
    for f in fichas[:5]:
        f["tarea"] = "vigilar:" + j.territorios[0]
    n, frase = sistemas.llamar(p)
    ids = [e.bid for e in sistemas.miembros_presentes(p)]
    assert elegido["id"] in ids and not set(f["id"] for f in fichas[:5]) & set(ids) and "siguen con sus tareas" in frase
    nombres = {e.nombre for e in sistemas.miembros_presentes(p)}
    assert f"{elegido['n']}, de Los Mirlos" in nombres


def test_reclutar_hasta_decenas_y_entran_de_novatos(robot):
    p = _partida(robot)
    j = p.j
    j.territorios = _barrios(p, 30)
    j.reputacion = 100
    j.dinero = 10 ** 6
    while sistemas.reclutar(p)[0]:
        pass
    assert j.banda == sistemas.cupo(j) > 10 and len(p.banda_fichas()) == j.banda
    assert all(f["rango"] == "novato" for f in p.banda_fichas())
    assert p.bp_sueldo(p.banda_fichas()[0]) == int(sistemas.SUELDO * 0.8)


# ====================================================================== 2. rangos y mando
def test_ascensos_con_meritos_y_lealtad_con_sus_topes(robot):
    p = _partida(robot)
    fichas = _banda(p, 12)
    f = fichas[0]
    f["rango"] = "novato"
    sig, motivo = p.bp_ascenso(f)
    assert sig["id"] == "soldado" and "méritos" in motivo and p.bp_ascender(f)[0] is False
    f["meritos"] = 5
    ok, frase = p.bp_ascender(f)
    assert ok and f["rango"] == "soldado" and f["n"] in frase and p.j.stats["ascensos_banda"] == 1
    f["meritos"], f["lealtad"] = 100, 50
    assert "lealtad" in p.bp_ascenso(f)[1]
    f["lealtad"] = 90
    assert p.bp_ascender(f)[0] and f["rango"] == "capo"
    # en una banda de 12, capos como mucho 2
    g = fichas[1]
    g.update(meritos=100, lealtad=90, rango="soldado")
    assert p.bp_ascender(g)[0] and g["rango"] == "capo"
    h = fichas[2]
    h.update(meritos=100, lealtad=90, rango="soldado")
    assert "no caben" in p.bp_ascenso(h)[1]
    # lugarteniente, solo uno
    assert p.bp_ascender(f)[0] and f["rango"] == "lugarteniente"
    assert "más alto" in p.bp_ascenso(f)[1]
    g["lealtad"] = 99
    assert "no caben" in p.bp_ascenso(g)[1]
    # degradar duele
    antes = g["lealtad"]
    ok, frase = p.bp_degradar(g)
    assert ok and g["rango"] == "soldado" and g["lealtad"] == antes - BP.AJ.entero("degradar_lealtad")
    # el rango se paga
    assert p.bp_sueldo(f) > p.bp_sueldo(g)
    # y se dice en la ficha
    assert "lugarteniente" in p.ficha_banda_txt(f) and "méritos" in p.ficha_banda_txt(f)


def test_sin_mandos_una_banda_grande_se_enfria_y_con_ellos_no(robot):
    p = _partida(robot)
    fichas = _banda(p, 20, barrios=20)
    for f in fichas:
        f["rango"] = "soldado"
    avisos = []
    p._bp_mando(avisos)
    sueltos = 20 - BP.AJ.entero("jefe_a_cargo")
    assert sum(1 for f in fichas if f["lealtad"] < 70) == sueltos and any(str(sueltos) in a for a in avisos)
    for f in fichas:
        f["lealtad"] = 70
    fichas[0]["rango"] = "lugarteniente"
    fichas[1]["rango"] = "capo"
    avisos = []
    p._bp_mando(avisos)
    assert p.bp_cubiertos() >= 20 and all(f["lealtad"] >= 70 for f in fichas) and not avisos


def test_la_paga_alta_compensa_parte_del_descontrol(robot):
    p = _partida(robot)
    fichas = _banda(p, 12, barrios=12)
    for f in fichas:
        f.update(rango="soldado", lealtad=50, alta=p.dia)
    p.j.banda_paga = "normal"
    p._lealtad_del_dia()
    p._bp_mando([])
    sueltos = 12 - BP.AJ.entero("jefe_a_cargo")
    assert sum(1 for f in fichas if f["lealtad"] == 48) == sueltos
    assert sum(1 for f in fichas if f["lealtad"] == 50) == 12 - sueltos
    for f in fichas:
        f["lealtad"] = 50
    p.j.banda_paga = "alta"
    p._lealtad_del_dia()
    p._bp_mando([])
    assert sum(1 for f in fichas if f["lealtad"] == 51) == sueltos
    assert sum(1 for f in fichas if f["lealtad"] == 52) == 12 - sueltos
    assert "descontrol resta 1 en vez de 2" in p.banda_paga_txt()


def test_quien_merece_ascender_y_no_asciende_se_queja(robot):
    p = _partida(robot)
    f = _banda(p, 3)[0]
    f.update(rango="novato", meritos=10, lealtad=80)
    avisos = []
    for _ in range(BP.AJ.entero("pide_ascenso_dias")):
        p._bp_mando(avisos)
    assert any(f["n"] in a for a in avisos) and f["lealtad"] < 80


def test_los_golpes_dan_meritos(robot):
    p = _partida(robot)
    f = _banda(p, 1)[0]
    antes = f["meritos"]
    p.bp_merito(f, BP.AJ.entero("merito_golpe"))
    assert f["meritos"] == antes + 3


# ====================================================================== 3. tareas, caja, policía y candidatos
def test_las_tareas_pasan_aunque_no_estes(robot, monkeypatch):
    p = _partida(robot)
    j = p.j
    fichas = _banda(p, 4)
    b0, b1 = j.territorios[0], j.territorios[1]
    fichas[0]["tarea"] = "proteccion:" + b0
    fichas[1]["tarea"] = "vigilar:" + b1
    fichas[2]["tarea"] = "defender:" + b1
    monkeypatch.setitem(BP.AJ.n, "proteccion_detencion", 0)
    lealtad_b0 = p.rec_barrio(b0)["lealtad"]
    lealtad_b1 = p.rec_barrio(b1)["lealtad"]
    p.dia += 1
    p.dia_banda_propia()
    assert p.bp()["caja"] >= BP.AJ.entero("proteccion_min") and j.stats["proteccion_cobrada"] == p.bp()["caja"]
    assert p.rec_barrio(b0)["lealtad"] < lealtad_b0 and p.rec_barrio(b1)["lealtad"] > lealtad_b1
    assert all(f["meritos"] >= 1 for f in fichas[:3]) and "caja" in robot.dicho()
    # defender suma defensa en ese barrio y no en otro
    assert p.rec_defensa(b1) > p.rec_defensa(b0) or p.rec_defensa(b1) == 100
    # la tarea se lee en la ficha
    assert "Cobra protección" in p.tarea_txt(fichas[0]) and "Vigila" in p.tarea_txt(fichas[1]) and "Defiende" in p.tarea_txt(fichas[2])
    # detenido cobrando
    monkeypatch.setitem(BP.AJ.n, "proteccion_detencion", 100)
    p.dia += 1
    p.dia_banda_propia()
    assert fichas[0]["baja"] > p.dia and fichas[0].get("detenido") and fichas[0]["tarea"] == ""
    # si el barrio deja de ser tuyo, se queda sin tarea
    j.territorios.remove(b1)
    p.dia += 1
    p.dia_banda_propia()
    assert fichas[1]["tarea"] == "" and fichas[2]["tarea"] == ""


def test_vigilar_y_defender_frenan_los_ataques(robot):
    p = _partida(robot)
    j = p.j
    fichas = _banda(p, 3)
    b = j.territorios[0]
    assert p.bp_repele(b, "Los Calaveras", _Siempre()) == ""
    fichas[0]["tarea"] = "vigilar:" + b
    t = p.bp_repele(b, "Los Calaveras", _Siempre())
    assert "Los Calaveras" in t and fichas[0]["n"] in t
    fichas[0]["tarea"] = "defender:" + b
    quien = fichas[0]["n"]
    t = p.bp_repele(b, "Los Calaveras", _Siempre())
    assert "Los Calaveras" in t and quien in t and quien not in [f["n"] for f in p.banda_fichas()]       # con el azar en contra, cae
    assert j.banda == 2 and j.stats["bajas_banda"] == 1
    # y desde los sucesos de cada medianoche
    p.cfg["sucesos"] = True
    p.cfg["reconquista"] = "normal"
    fichas = p.banda_fichas()
    for f in fichas:
        f["tarea"] = "vigilar:" + b
    j.territorios = [b]
    j.rep_bandas = {}

    class _Azar(_Siempre):
        def choice(self, x):
            return "ataque" if "ataque" in x else x[0]
    sistemas.sucesos_territorio(p, _Azar())
    assert j.amenaza is None and b in j.territorios


def test_los_defensores_aguantan_el_barrio_al_vencer_el_plazo(robot):
    """Si el plazo vence y no has ido, los que defendían el barrio hacen una última resistencia en vez de entregarlo."""
    p = _partida(robot)
    j = p.j
    _banda(p, 2)
    b = j.territorios[0]
    j.amenaza = {"territorio": b, "banda": "Los Calaveras", "dia": p.dia}
    p.dia += 1
    sistemas.sucesos_territorio(p, _Siempre())
    assert b not in j.territorios                                      # sin defensores, se pierde

    fichas = _banda(p, 2)
    fichas[0]["tarea"] = "defender:" + b
    j.territorios = [b]
    j.amenaza = {"territorio": b, "banda": "Los Calaveras", "dia": p.dia}
    p.dia += 1

    class _Azar(_Siempre):
        def __init__(self):
            self.valores = [0.0, 50.0]                                 # aguantan, y nadie sale herido

        def random(self):
            return self.valores.pop(0) if self.valores else 50.0

    sistemas.sucesos_territorio(p, _Azar())
    assert b in j.territorios and j.amenaza is None


def test_con_mucha_gente_la_policia_detiene_a_alguno(robot, monkeypatch):
    p = _partida(robot)
    fichas = _banda(p, 30, barrios=30)
    monkeypatch.setitem(BP.AJ.n, "policia_por_diez", 100)
    avisos = []
    p._bp_policia(avisos)
    assert avisos and sum(1 for f in fichas if f.get("detenido")) == 1
    _banda(p, 5)
    avisos = []
    p._bp_policia(avisos)
    assert not avisos


def test_la_caja_paga_primero_y_se_mete_y_se_saca(robot):
    p = _partida(robot)
    j = p.j
    _banda(p, 4)
    nomina = p.bp_nomina()
    p.bp()["caja"] = nomina + 10
    j.dinero = 0
    sistemas.paga(p)
    assert j.banda == 4 and p.bp()["caja"] == 10 and "caja" in robot.dicho()
    j.dinero = 500
    assert "Metes 200" in p.bp_meter_caja(200) and p.bp()["caja"] == 210 and j.dinero == 300
    assert "Sacas 210" in p.bp_sacar_caja() and p.bp()["caja"] == 0 and j.dinero == 510
    assert "vacía" in p.bp_sacar_caja()
    # sin caja ni dinero, se va uno
    j.dinero = 0
    sistemas.paga(p)
    assert j.banda == 3
    # la sede cuesta cada medianoche: primero de la caja
    j.dinero = 10 ** 6
    p.bp_comprar_sede(BP.SEDES[0])
    p.bp()["caja"] = 100
    p.dia += 1
    p.dia_banda_propia()
    assert p.bp()["caja"] == 100 - BP.SEDES[0]["mantenimiento"]


def test_con_fama_la_gente_pide_entrar(robot, monkeypatch):
    p = _partida(robot)
    j = p.j
    _banda(p, 1, barrios=5)
    j.reputacion = 50
    monkeypatch.setitem(BP.AJ.n, "candidato_prob", 100)
    avisos = []
    for _ in range(40):                                  # la probabilidad tiene un tope del 80 por ciento: alguna vez llega
        p._bp_candidatos(avisos)
        if avisos:
            break
    c = p.bp()["candidatos"][0]
    assert avisos and c["n"] in avisos[0]
    j.dinero = 1000
    ok, frase = p.bp_aceptar_candidato(c)
    assert ok and j.banda == 2 and p.banda_fichas()[-1]["n"] == c["n"] and p.banda_fichas()[-1]["rango"] == "novato"
    assert j.dinero == 1000 - p.bp_precio_candidato()
    for _ in range(40):                                  # el mismo tope del 80 por ciento: se repite hasta que llega
        p._bp_candidatos([])
        if p.bp()["candidatos"]:
            break
    d = p.bp()["candidatos"][0]
    assert "no" in p.bp_rechazar_candidato(d) and not p.bp()["candidatos"]
    # se cansan de esperar
    p._bp_candidatos([])
    p.dia += BP.AJ.entero("candidato_dias") + 1
    monkeypatch.setitem(BP.AJ.n, "candidato_prob", 0)
    monkeypatch.setitem(BP.AJ.n, "candidato_fama", 0)
    p._bp_candidatos([])
    assert not p.bp()["candidatos"]


# ====================================================================== 4. disolver la banda
def test_disolver_la_banda_lo_deja_todo_como_antes(robot):
    p = _partida(robot)
    j = p.j
    fichas = _banda(p, 6, barrios=3)
    fichas[0]["lealtad"] = 90
    fichas[1]["lealtad"] = 10
    barrios = list(j.territorios)
    m, b = p.rec_buscar(barrios[0])
    p.rec_barrio(barrios[0])["de"] = "Los Calaveras"
    sistemas.llamar(p)
    j.dinero = 10 ** 5
    p.bp_comprar_sede(BP.SEDES[0])
    invertido = p.bp()["invertido"]
    p.bp()["caja"] = 777
    j.rep_bandas = {"Los Calaveras": -80, "Los Tiburones": 40}
    j.tributos = {"Los Tiburones": {"euros": 10, "hasta": p.dia + 5}}
    dinero = j.dinero
    texto = p.bp_disolver()
    assert j.banda == 0 and j.banda_gente == [] and not j.territorios and not j.banda_nombre and not sistemas.miembros_presentes(p)
    assert j.barrios_banda[barrios[0]] == "Los Calaveras" and "Los Calaveras" in texto
    assert all(x not in j.barrios_banda or j.barrios_banda[x] for x in barrios)
    assert j.dinero == dinero + 777 + int(invertido * BP.AJ("devolucion_pct") / 100.0)
    assert BP.sede(j) is None and p.bp()["caja"] == 0 and p.bp()["invertido"] == 0 and not j.tributos
    assert fichas[0]["n"] in texto and "Los Mirlos" in texto and p.bp()["historial"][-1]["nombre"] == "Los Mirlos"
    assert j.stats["bandas_disueltas"] == 1 and p.bp()["calma"]
    # no se puede volver a reclutar enseguida
    j.territorios = _barrios(p, 1)
    assert sistemas.reclutar(p)[0] is False and "disolviste" in sistemas.reclutar(p)[1]
    j.territorios = []
    # la enemistad se enfría y, al final, independiente
    antes = j.rep_bandas["Los Calaveras"]
    p.dia += 1
    p.dia_banda_propia()
    assert j.rep_bandas["Los Calaveras"] == antes + BP.AJ("enfria_dia") and j.rep_bandas["Los Tiburones"] == 40
    p.dia += BP.AJ.entero("calma_dias")
    p.dia_banda_propia()
    assert p.bp()["calma"] is None and j.rep_bandas["Los Calaveras"] >= BP.AJ("fin_rep") and ("independiente" in robot.dicho() or "alguien más" in robot.dicho())
    # y se puede fundar otra
    j.territorios = _barrios(p, 1)
    j.dinero = 5000
    ok, frase = sistemas.reclutar(p)
    assert ok and j.banda == 1 and j.banda_nombre


def test_durante_la_calma_alguna_banda_viene_a_buscarte(robot, monkeypatch):
    p = _partida(robot)
    j = p.j
    _banda(p, 2)
    j.rep_bandas = {"Los Calaveras": -100}
    p.bp_disolver()
    monkeypatch.setitem(BP.AJ.n, "represalia_prob", 100)
    p.dia += 1
    p.dia_banda_propia()
    assert j.represalias and j.represalias[-1]["lugar"] == "Los Calaveras"


def test_el_menu_de_disolver_pregunta_y_no_deja_a_medias(robot):
    p = _partida(robot)
    j = p.j
    _banda(p, 3)
    from juego import menus_extra
    menus_extra.territorios(p)
    m = robot.app.pila[-1]
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith("Tu banda"))
    robot.tecla(pygame.K_RETURN)
    b = robot.app.pila[-1]
    textos = [o.texto for o in b.opciones]
    for t in ("La sede", "La caja de la banda", "Gente que pide entrar", "Rangos", "Cómo funciona una banda grande", "Disolver la banda"):
        assert any(x.startswith(t) for x in textos), t
    assert all(o.ayuda for o in b.opciones if o.texto != "Volver")
    b.i = textos.index("Disolver la banda")
    robot.tecla(pygame.K_RETURN)
    conf = robot.app.pila[-1]
    assert conf.titulo.startswith("¿Disuelves Los Mirlos?") and conf.opciones[0].texto.startswith("No")
    robot.tecla(pygame.K_RETURN)                                  # «No»: nada cambia
    assert j.banda == 3 and robot.app.pila[-1] is b
    robot.tecla(pygame.K_RETURN)
    conf = robot.app.pila[-1]
    conf.i = 1
    robot.tecla(pygame.K_RETURN)
    assert j.banda == 0 and not j.territorios and b not in robot.app.pila and "Los Mirlos" in robot.dicho()
    # sin banda, no hay nada que disolver; con una misión, tampoco
    assert "No tienes banda" in p.bp_disolver_motivo()
    _banda(p, 2)
    p.mision = {"id": "x"}
    try:
        assert "entre manos" in p.bp_disolver_motivo()
    finally:
        p.mision = None


def test_los_menus_de_la_banda_se_recorren(robot):
    p = _partida(robot)
    j = p.j
    fichas = _banda(p, 8)
    j.dinero = 10 ** 5
    from juego.menus import Menu, Opcion
    for abrir in (lambda: menus_banda.menu_rangos(p, Menu, Opcion), lambda: menus_banda.menu_sede(p, Menu, Opcion),
                  lambda: menus_banda.menu_caja(p, Menu, Opcion), lambda: menus_banda.menu_candidatos(p, Menu, Opcion),
                  lambda: menus_banda.como_funciona(p, Menu, Opcion)):
        abrir()
        m = robot.app.pila[-1]
        assert m.opciones and m.opciones[-1].texto == "Volver"
        robot.tecla(pygame.K_ESCAPE)
    # la sede se compra desde su menú
    menus_banda.menu_sede(p, Menu, Opcion)
    m = robot.app.pila[-1]
    m.i = 1
    robot.tecla(pygame.K_RETURN)
    assert BP.sede(j) is BP.SEDES[0]
    robot.tecla(pygame.K_ESCAPE)
    # las tareas nuevas, en la ficha de cada uno, sin el contenido para adultos
    from juego import golpes
    p.cfg["adultos"] = False
    golpes.menu_tarea(p, fichas[0])
    m = robot.app.pila[-1]
    textos = [o.texto for o in m.opciones]
    assert any(t.startswith("Vigilar") for t in textos) and any(t.startswith("Defender") for t in textos) and any(t.startswith("Cobrar protección") for t in textos)
    m.i = next(k for k, t in enumerate(textos) if t.startswith("Defender"))
    robot.tecla(pygame.K_RETURN)
    assert fichas[0]["tarea"].startswith("defender:")
    # ascender desde la ficha
    golpes.menu_miembro(p, fichas[1])
    m = robot.app.pila[-1]
    assert any(o.texto.startswith("Ascender a") for o in m.opciones) and any(o.texto.startswith("Degradar a") for o in m.opciones)


# ====================================================================== 5. partidas antiguas, servidor, editor y sonidos
def test_una_partida_antigua_carga_y_sus_miembros_son_soldados(robot):
    p = _partida(robot)
    d = json.loads(json.dumps(p.a_dict()))
    d["jugador"].pop("banda_propia", None)
    d["jugador"]["banda"] = 2
    d["jugador"]["territorios"] = _barrios(p, 2)
    d["jugador"]["banda_gente"] = [{"id": 1, "n": "Rosa", "lealtad": 60}, {"id": 2, "n": "Paco", "lealtad": 50}]
    from juego.partida import Partida
    q = Partida(robot.app, d)
    assert [f["rango"] for f in q.banda_fichas()] == ["soldado", "soldado"] and q.bp()["caja"] == 0 and q.bp()["calma"] is None
    q.dia += 1
    q.dia_banda_propia()
    assert sistemas.cupo(q.j) == 3
    j = Jugador()
    j.banda_propia = "basura"
    assert BP.estado(j)["candidatos"] == [] and BP.sede(j) is None


def test_en_un_servidor_no_hay_nada_de_esto(robot):
    p = _partida(robot)
    _banda(p, 3)
    p.en_servidor = True
    try:
        assert "servidor" in p.bp_disolver_motivo()
        dinero = p.j.dinero
        p.bp()["candidatos"] = []
        p.dia_banda_propia()
        assert p.j.dinero == dinero and not p.bp()["candidatos"]
        assert p.bp_repele(p.j.territorios[0], "Los Calaveras", _Siempre()) == ""
    finally:
        p.en_servidor = False


def test_el_dueno_del_servidor_pone_el_tope_de_miembros(tmp_path):
    import time
    import test_servidor as TS
    from servidor import opciones
    assert opciones.valores_de_serie()["banda_miembros_max"] == 0                  # de serie, sin límite
    assert "banda_miembros_max" in [getattr(o, "clave", None) or getattr(o, "k", None) or o[0] for o in opciones.de_seccion("bandas")]
    banco = TS.Banco(tmp_path, banda_miembros_max=2)
    try:
        x, y = TS.lejos_de_todo()
        a, b, c = TS.Cli(banco, "Ana"), TS.Cli(banco, "Blas"), TS.Cli(banco, "Ciro")
        for k, cli in enumerate((a, b, c)):
            cli.estado(x=x + 4 * k, y=y, di=20000)
        time.sleep(0.2)
        a.enviar({"t": "banda_crear", "nombre": "Los Linces"})
        a.leer("banda")
        a.enviar({"t": "banda_invitar", "a": b.id})
        b.leer("banda_invita")
        b.enviar({"t": "banda_resp", "si": True})
        assert len(b.leer("banda")["b"]["miembros"]) == 2
        a.enviar({"t": "banda_invitar", "a": c.id})
        assert "al completo" in a.leer("aviso", filtro=lambda m: "completo" in m["texto"])["texto"]
    finally:
        banco.parar()


def test_el_editor_lo_edita_todo_y_los_datos_estan():
    from editor.esquema import ESQUEMAS, SECCIONES
    secciones = {c: e for c, _, e in SECCIONES}
    for sec in ("banda_propia", "rangos_banda", "sedes_banda"):
        assert sec in secciones and secciones[sec] in ESQUEMAS, sec
    campos = {c["k"] for c in ESQUEMAS[secciones["banda_propia"]]["campos"]}
    assert campos == set(BP.AJ._n) | set(BP.AJ._l) | {"id"}
    for c in ESQUEMAS[secciones["banda_propia"]]["campos"]:
        if "defecto" in c and c["k"] != "id":
            assert c["minimo"] <= c["defecto"] <= c["maximo"], c["k"]
    d = M.cargar_datos()
    assert d["banda_propia"] and d["rangos_banda"] and d["sedes_banda"]
    assert [r["id"] for r in BP.RANGOS] == ["novato", "soldado", "capo", "lugarteniente"] and len(BP.SEDES) == 4
    assert BP.AJ.entero("tope") == 60
    # un mod que cambia el tope y añade una sede
    M.cargar_datos()


def test_un_mod_cambia_los_rangos_y_las_sedes():
    BP.configurar({"rangos_banda": [{"id": "chaval", "nombre": "chaval", "nivel": 0}, {"id": "jefe_zona", "nombre": "jefe de zona", "nivel": 5, "a_cargo": 30}],
                   "sedes_banda": [{"id": "x", "nombre": "un búnker", "precio": 1, "plazas": 99}]})
    try:
        assert [r["id"] for r in BP.RANGOS] == ["chaval", "jefe_zona"] and BP.RANGOS[1]["a_cargo"] == 30 and BP.SEDES[0]["plazas"] == 99
        assert BP.rango_de({"rango": "soldado"})["id"] == "chaval"       # un rango que ya no existe: el más bajo
    finally:
        M.cargar_datos()


def test_los_sonidos_nuevos_estan_en_todos_los_packs_con_su_grupo():
    S = sintesis.generar()
    assert sintesis.VERSION_CACHE >= 40 and len(S) == SONIDOS
    for n in NUEVOS:
        assert n in S and catalogo_sonidos.grupo_de(n) < len(catalogo_sonidos.GRUPOS) and catalogo_sonidos.describir(n), n
    for carpeta in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
        archivos = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(rutas.PACKS, carpeta)) if f.lower().endswith(rutas.EXT_AUDIO)}
        assert set(NUEVOS) <= archivos and len(archivos) == SONIDOS, carpeta
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack")
    assert set(NUEVOS) <= {os.path.splitext(f)[0] for f in os.listdir(genny)}
