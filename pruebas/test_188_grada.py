"""La grada del Estadio Municipal (foro, mensaje 1271): la grada que suena distinto con el Atlético y con el rival, la ropa
del equipo en las tiendas y lo que se nota al llevarla, la vuvuzela con sus quejas y las broncas con sus consecuencias;
las opciones, los datos, el editor, los sonidos en todos los packs y el mando."""
import os

import pygame

from juego import catalogo_sonidos, ciudad_viva, config, estadio as E, grada as G, mando, menus_grada as MG, menus_juego, opciones_dep as dep, rutas, sintesis
from juego import ayuda as A
from juego.entidades import Jugador
from juego.menus import Menu

from test_181_estadio_universidad import _dia_de_partido_en_casa, _elegir, _entrar, _hasta_elegir, _hasta_el_final, _ir, _partida
from ayudas.menus import cambiar_opcion

NUEVOS = ("estadio_ocasion_propia", "estadio_ocasion_rival", "estadio_gol_rival", "estadio_tarjeta_rival", "vuvuzela", "estadio_lanzamiento", "estadio_altercado")
OPCIONES = {"estadio_lados": True, "estadio_aficion": True, "estadio_vuvuzela": "normal", "estadio_broncas": "normales"}


def _sonidos(robot):
    """Apunta cada sonido que suena por la interfaz (los de la escena del partido)."""
    oidos = []
    app = robot.app
    antes = app.son

    def son(nombre, **kw):
        oidos.append(nombre)
        return antes(nombre, **kw)
    app.son = son
    return oidos


def _al_partido(robot, p, con=None):
    """Va al estadio el día de un partido en casa, compra la entrada y entra: devuelve la escena."""
    k, _ = _dia_de_partido_en_casa(p)
    l = _ir(robot, p, "estadio", hora=p.est_minuto() - 30, dia=p.est_dia(k))
    _entrar(robot, p, l)
    p.j.dinero = max(p.j.dinero, 2000)
    _elegir(robot, "Comprar entrada")
    _elegir(robot, con or "Ir sol")
    c = robot.app.pila[-1]
    assert isinstance(c, MG.Grada), c
    return c, l, k


def _textos(robot):
    return [o.texto for o in robot.app.pila[-1].opciones]


# ====================================================================== opciones, datos y editor
def test_opciones_datos_y_editor():
    for k, v in OPCIONES.items():
        assert config.POR_DEFECTO[k] == v and k in dep.FOTO, k
    assert config.OPCIONES["estadio_vuvuzela"] == list(G.VUVUZELA) and config.OPCIONES["estadio_broncas"] == list(G.BRONCAS)
    from editor.esquema import ESQUEMAS, SECCIONES
    assert ("grada_estadio" in {s for s, _, _ in SECCIONES})
    campos = {c["k"] for c in ESQUEMAS["ajuste_grada"]["campos"]}
    assert set(G.AJ._n) <= campos and set(G.AJ._l) <= campos
    assert "frases_tarjeta_rival" in {c["k"] for c in ESQUEMAS["ajuste_estadio"]["campos"]}
    for clave in ("prenda", "complemento"):
        assert {"aficion", "tiendas"} <= {c["k"] for c in ESQUEMAS[clave]["campos"]}, clave
    import json
    d = json.load(open(os.path.join(rutas.base(), "data", "datos", "estadio_universidad.json"), encoding="utf-8"))
    assert set(G.AJ._n) | set(G.AJ._l) <= set(d["grada_estadio"][0])
    v = json.load(open(os.path.join(rutas.base(), "data", "datos", "vida.json"), encoding="utf-8"))
    del_equipo = [x["id"] for s in ("prendas", "complementos") for x in v[s] if x.get("aficion")]
    assert sorted(del_equipo) == ["bufanda_atletico", "camiseta_atletico", "gorra_atletico"]


def test_las_opciones_se_cambian_en_opciones(robot):
    robot.nueva_partida()
    cambiar_opcion(robot, "estadio_vuvuzela")
    cambiar_opcion(robot, "estadio_broncas")
    cambiar_opcion(robot, "estadio_lados")


def test_los_sonidos_nuevos_estan_en_todos_los_packs():
    S = sintesis.generar()
    fichas = {s for lista in catalogo_sonidos.SONIDOS.values() for s, _, _ in lista}
    extra = os.path.join(rutas.base(), "componentes_extra")
    for n in NUEVOS:
        assert n in S and n in fichas, n
        for pack in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
            assert os.path.exists(os.path.join(rutas.PACKS, pack, n + ".flac")), (pack, n)
        for comp in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia"):
            assert os.path.exists(os.path.join(extra, comp, "pack", n + ".flac")), (comp, n)


def test_mando_y_teclas_de_la_grada():
    assert mando.GRADA["lt"] == pygame.K_v and mando.GRADA["rb"] == pygame.K_g and MG.Grada.botones_mando is mando.GRADA
    for k in (pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_TAB, pygame.K_n, pygame.K_F1):
        assert k in mando.GRADA.values()
    assert [t for t, _ in A.TECLAS_GRADA[-2:]] == ["V", "G"]


# ====================================================================== cada lado suena distinto
def test_la_grada_suena_distinto_con_cada_lado_y_si_falta_el_sonido_el_de_antes(robot):
    p = _partida(robot)
    assert G.sonido(p, "estadio_ocasion_propia", "estadio_ocasion") == "estadio_ocasion_propia"
    oidos = _sonidos(robot)
    E.AJ.n["ocasiones_min"] = E.AJ.n["ocasiones_max"] = 6
    E.AJ.n["tarjetas_max"] = 6
    _al_partido(robot, p)
    _hasta_el_final(robot)
    assert "estadio_ocasion_propia" in oidos and "estadio_ocasion_rival" in oidos and "estadio_ocasion" not in oidos
    # sin el sonido nuevo en el pack, el de antes
    guardado = p.app.mez.sonidos.pop("estadio_ocasion_rival")
    try:
        assert G.sonido(p, "estadio_ocasion_rival", "estadio_ocasion") == "estadio_ocasion"
    finally:
        p.app.mez.sonidos["estadio_ocasion_rival"] = guardado
    p.cfg["estadio_lados"] = False
    assert G.sonido(p, "estadio_ocasion_propia", "estadio_ocasion") == "estadio_ocasion" and MG.lado_tarjeta(p, None) == ""


def test_con_la_opcion_apagada_suena_como_antes(robot):
    p = _partida(robot, estadio_lados=False)
    oidos = _sonidos(robot)
    E.AJ.n["ocasiones_min"] = E.AJ.n["ocasiones_max"] = 6
    _al_partido(robot, p)
    _hasta_el_final(robot)
    assert "estadio_ocasion" in oidos and not set(oidos) & {"estadio_ocasion_propia", "estadio_ocasion_rival", "estadio_gol_rival", "estadio_tarjeta_rival"}


# ====================================================================== la ropa del equipo
def test_la_ropa_del_atletico_en_modas_carmela_y_en_el_estadio(robot):
    p = _partida(robot)
    l = _ir(robot, p, "ropa_pb", hora=12 * 60)
    p.j.dinero = 500
    menus_juego.lugar(p, l)
    _elegir(robot, "Lo del Atlético Bravo: 3")
    _elegir(robot, "Camiseta del Atlético Bravo")
    _elegir(robot, "Bufanda del Atlético Bravo")
    assert sorted(G.piezas(p)) == ["Bufanda del Atlético Bravo", "Camiseta del Atlético Bravo"] and G.con_colores(p)
    while not isinstance(robot.app.pila[-1], type(p)):
        robot.tecla(pygame.K_ESCAPE)
    # en una tienda que no la vende, no está; con la opción apagada, tampoco
    l2 = _ir(robot, p, "sl_ropa", hora=12 * 60)
    menus_juego.lugar(p, l2)
    assert not any(t.startswith("Lo del Atlético") for t in _textos(robot))
    while not isinstance(robot.app.pila[-1], type(p)):
        robot.tecla(pygame.K_ESCAPE)
    p.cfg["estadio_aficion"] = False
    menus_juego.lugar(p, _ir(robot, p, "ropa_pb", hora=12 * 60))
    assert not any(t.startswith("Lo del Atlético") for t in _textos(robot))
    assert not G.con_colores(p)
    while not isinstance(robot.app.pila[-1], type(p)):
        robot.tecla(pygame.K_ESCAPE)
    p.cfg["estadio_aficion"] = True
    # en el estadio, la grada lo nota y el apoyo cuenta más
    _al_partido(robot, p)
    cima = _hasta_elegir(robot)
    assert isinstance(cima, Menu) and any(f in cima.titulo for f in G.AJ.lista("frases_aficion_grada")), cima.titulo
    _hasta_el_final(robot)
    assert p.est()["apoyo"] == 1.0 + 2 * G.AJ("aficion_apoyo")
    assert p.j.stats.get("partidos_con_colores") == 1


def test_por_la_calle_con_los_colores_alguien_te_lo_dice(robot):
    p = _partida(robot)
    p.j.ropa = "camiseta del atlético bravo"
    G.AJ.n["calle_pct"] = 100
    _ir(robot, p, "ropa_pb", hora=12 * 60)
    p.j.grada.calle_t = -1                                   # lo que haya pasado al llegar no cuenta
    p.app.voz.registro.clear()
    p.eventos.emitir("tiempo", minutos=1, dt=0.1)
    assert any(f in robot.dicho() for f in G.AJ.lista("frases_aficion_calle") + G.AJ.lista("frases_aficion_calle_partido"))
    p.app.voz.registro.clear()
    p.eventos.emitir("tiempo", minutos=1, dt=0.1)              # no a cada momento
    assert not any(f in robot.dicho() for f in G.AJ.lista("frases_aficion_calle"))
    p.j.ropa = "ropa de calle"
    p.j.grada.calle_t = -1
    p.eventos.emitir("tiempo", minutos=1, dt=0.1)
    assert not any(f in robot.dicho() for f in G.AJ.lista("frases_aficion_calle"))


# ====================================================================== la vuvuzela
def test_la_vuvuzela_molesta_se_quejan_avisan_y_te_la_quitan(robot):
    p = _partida(robot)
    k, _ = _dia_de_partido_en_casa(p)
    l = _ir(robot, p, "estadio", hora=p.est_minuto() - 30, dia=p.est_dia(k))
    _entrar(robot, p, l)
    p.j.dinero = 500
    _elegir(robot, "Comprar una vuvuzela")
    assert p.j.grada.vuvuzela and p.j.dinero == 500 - G.AJ.entero("vuvuzela_precio")
    assert any(t.startswith("Llevas tu vuvuzela") for t in _textos(robot))
    _elegir(robot, "Comprar entrada")
    _elegir(robot, "Ir sol")
    c = robot.app.pila[-1]
    oidos = _sonidos(robot)
    dicho = []
    for _ in range(G.AJ.entero("vuvuzela_quitar")):
        robot.tecla(pygame.K_v)
        dicho.append(robot.app.voz.registro[-1])
    assert "vuvuzela" in oidos
    todo = " ".join(dicho)
    assert any(f in todo for f in G.AJ.lista("frases_vuvuzela_queja")) and any(f in todo for f in G.AJ.lista("frases_vuvuzela_aviso"))
    assert any(f in todo for f in G.AJ.lista("frases_vuvuzela_quitada")) and not p.j.grada.vuvuzela
    robot.tecla(pygame.K_v)
    assert "No llevas vuvuzela" in robot.dicho() and isinstance(robot.app.pila[-1], MG.Grada) and c.molestia > 0


def test_la_vuvuzela_en_un_gol_no_molesta_y_la_molestia_se_pasa(robot):
    p = _partida(robot)
    p.j.grada.vuvuzela = True
    c, _, _ = _al_partido(robot, p)
    c.ultimo_momento = ("gol", "p")
    for _ in range(10):
        robot.tecla(pygame.K_v)
    assert c.molestia == 0 and p.j.grada.vuvuzela
    c.ultimo_momento = ("ocasion", "r")
    robot.tecla(pygame.K_v)
    assert c.molestia == G.AJ("vuvuzela_molestia")
    G.pasa_momento(c)
    assert c.molestia == G.AJ("vuvuzela_molestia") - G.AJ("vuvuzela_baja")


def test_la_vuvuzela_con_la_pareja_y_la_opcion(robot):
    p = _partida(robot)
    pers = next(iter(p.dato_adulto("personas")))
    p.j.pareja = pers["id"]
    p.relacion(pers["id"])["estado"] = "pareja"
    p.relacion(pers["id"])["afinidad"] = 50
    p.j.grada.vuvuzela = True
    antes = 50
    _al_partido(robot, p, "Con tu pareja")
    for _ in range(G.AJ.entero("vuvuzela_queja")):
        robot.tecla(pygame.K_v)
    assert p.relacion(pers["id"]).get("afinidad", 0) < antes
    assert any(f.replace("{n}", pers["nombre"]) in robot.dicho() for f in G.AJ.lista("frases_vuvuzela_comp"))
    p.cfg["estadio_vuvuzela"] = "no"
    assert not G.tiene_vuvuzela(p) and MG.opciones_estadio(p) == []


# ====================================================================== las broncas
def test_lanzar_algo_al_campo_y_que_te_vean_con_consecuencias_duras(robot):
    p = _partida(robot, estadio_broncas="duras")
    p.cfg["antecedentes"] = True
    G.AJ.n["lanzar_pillado_pct"] = 100
    c, l, k = _al_partido(robot, p)
    oidos = _sonidos(robot)
    dinero = p.j.dinero
    robot.tecla(pygame.K_g)
    assert robot.app.pila[-1].titulo == "La grada"
    _elegir(robot, "Lanzar algo al campo")
    _elegir(robot, "La botella de agua")
    assert "estadio_lanzamiento" in oidos
    assert not any(isinstance(x, ciudad_viva.Escena) for x in robot.app.pila) and c.expulsado
    assert p.j.grada.vetado_hasta == p.dia + G.AJ.entero("veto_dias_duras") and p.j.grada.expulsiones == 1
    assert p.j.dinero == dinero - G.AJ.entero("multa_lanzar")
    assert any(a["t"] == "Lanzar objetos al campo" for a in p.j.antecedentes)
    assert p.j.stats.get("partidos_vistos", 0) == 0 and f"{p.est()['temporada']}:{k}" not in p.est()["vistos"]
    # vetado: la taquilla no te deja
    m = _entrar(robot, p, l)
    assert m.opciones[0].texto.startswith("Tienes prohibida la entrada al estadio hasta el día")
    assert MG.vetado(p) and "prohibida la entrada" in robot.dicho()
    p.dia = p.j.grada.vetado_hasta + 1
    assert G.vetado(p) is None


def test_un_altercado_que_nadie_ve_y_quien_va_contigo(robot):
    p = _partida(robot)
    p.j.conocidos.append({"nombre": "Germán", "genero": "h", "edad": 30, "oficio": "pescador", "caracter": "amistoso", "mapa": p.mundo.id, "dia": 1, "ultimo": 0, "amistad": 40})
    E.AJ.n["viene_pct"] = 100
    G.AJ.n["altercado_pillado_pct"] = 0
    G.AJ.n["grave_pillado_pct"] = 0
    G.AJ.n["altercado_pelea_pct"] = 100
    salud = p.j.salud
    c, _, _ = _al_partido(robot, p, "Llamar a Germán")
    oidos = _sonidos(robot)
    robot.tecla(pygame.K_g)
    _elegir(robot, "Montar un altercado")
    _elegir(robot, "Encararte con los aficionados del")
    assert "estadio_altercado" in oidos and isinstance(robot.app.pila[-1], MG.Grada) and not c.expulsado
    assert p.j.salud == salud - G.AJ("altercado_salud")
    assert next(x for x in p.j.conocidos if x["nombre"] == "Germán")["amistad"] == 40 - G.AJ.entero("afinidad_bronca")
    assert p.j.grada.vetado_hasta == -1 and p.j.stats.get("altercados_estadio") == 1


def test_solo_te_echan_y_sin_broncas(robot):
    p = _partida(robot, estadio_broncas="leves")
    G.AJ.n["lanzar_pillado_pct"] = 100
    c, _, _ = _al_partido(robot, p)
    dinero = p.j.dinero
    robot.tecla(pygame.K_g)
    _elegir(robot, "Lanzar algo al campo")
    _elegir(robot, "Un mechero")
    assert c.expulsado and p.j.grada.vetado_hasta == -1 and p.j.dinero == dinero
    p.cfg["estadio_broncas"] = "no"                               # sin broncas ni vuvuzela, el menú de la grada no tiene nada
    p.j.grada.vuvuzela = False
    c2 = MG.Grada(p, "Partido de prueba", [], "Rival").paso(60, "la espera", lambda: None)
    robot.app.abrir(c2)
    robot.tecla(pygame.K_g)
    assert not isinstance(robot.app.pila[-1], Menu) and "las broncas están quitadas en Opciones" in robot.dicho()


def test_en_un_servidor_no_hay_multa():
    class P:
        en_servidor = True
        dia = 10
    p = P()
    p.cfg = {"vida_estadio": True, "estadio_broncas": "duras"}
    p.j = Jugador()
    p.j.stats = {}
    p.antecedentes = []
    p.hon_antecedente = lambda g, t: p.antecedentes.append((g, t))
    p.son = lambda *a, **k: None
    dinero = p.j.dinero = 1000
    viejo = E.LIGAS[:]
    if not E.LIGAS:
        E.LIGAS.append({"id": "x"})
    try:
        t = G.castigo(p, 2, "lanzar")
    finally:
        E.LIGAS[:] = viejo
    assert p.j.dinero == dinero and p.j.grada.vetado_hasta == 10 + G.AJ.entero("veto_dias_duras") and p.antecedentes and "multa" not in t


def test_lo_de_la_grada_se_guarda(robot):
    p = robot.nueva_partida()
    p.j.grada.vuvuzela = True
    p.j.grada.vetado_hasta = 33
    d = p.j.a_dict()
    assert d["gr_vuvuzela"] is True and d["gr_vetado_hasta"] == 33
    j = Jugador()
    j.de_dict(d)
    assert j.grada.vuvuzela and j.grada.vetado_hasta == 33
    j2 = Jugador()
    j2.de_dict({k: v for k, v in d.items() if not k.startswith("gr_")})     # una partida de antes
    assert not j2.grada.vuvuzela and j2.grada.vetado_hasta == -1
