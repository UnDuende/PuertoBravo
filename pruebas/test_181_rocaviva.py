"""Rocaviva: Deudas de Sangre (1.8.1): la ciudad de la sierra como mod de serie (data/mods/rocaviva.json, escrito por
componentes_extra/mod_rocaviva/crear.py) y como componente aparte. Se carga, se llega desde Puerto Bravo, cada misión
se puede empezar y jugar, las tres ramas y los cinco finales se alcanzan, solo se juega sin conexión sin cambiar la
huella del mundo del servidor, está traducida entera y cada frase de la historia tiene su voz en español y en inglés."""
import json
import os
import sys

import pytest

from juego import mundo as M
from juego import voces as V

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(RAIZ, "componentes_extra", "mod_rocaviva")
MOD = os.path.join(RAIZ, "data", "mods", "rocaviva.json")
HUELLA = "1d0b33876ae40ff3"
TRONCO = ("rv01", "rv02", "rv03", "rv04", "rv05", "rv06", "rv07", "rv08")
RAMAS = {1: ("rc1", "rc2", "rc3", "rc4", "rc5"), 2: ("ro1", "ro2", "ro3", "ro4", "ro5"), 3: ("rh1", "rh2", "rh3", "rh4", "rh5")}
TRATO = {1: "rv_trato_c", 2: "rv_trato_o", 3: "rv_trato_h"}
FINALES = ("rvf1", "rvf2", "rvf3", "rvf4", "rvf5")
SONIDOS = ("amb_rv_fundicion", "amb_rv_mercado", "amb_rv_cantera", "amb_rv_embalse", "lugar_rv_presa", "motor_rv_volquete")


def _mod():
    return json.load(open(MOD, encoding="utf-8"))


def _mision(p, ident):
    return next(m for m in p.datos["misiones"] if m["id"] == ident)


def _saltar_dialogos(robot):
    """Como robot.saltar_dialogos, pero sin contestar los menús de decisión: esos los elige la prueba."""
    import pygame
    from juego.menus import Dialogo
    for _ in range(40):
        if not isinstance(robot.app.pila[-1], Dialogo):
            return
        robot.tecla(pygame.K_ESCAPE)


def _jugar(robot, p, nombre, elegir):
    """Pasa por todos los pasos de la misión en marcha. Las peleas y las persecuciones se montan de verdad (en la localidad
    que toque) y las decisiones se toman en su menú con la opción de `elegir`. Los diálogos y los pasos de ir a un sitio
    tienen que acabar solos, como los acaba quien juega; el resto (pelear, perseguir, robar...), que ya se prueba aparte,
    se da por hecho tras montarlo y queda apuntado en `p.forzados_prueba`."""
    vistos = []
    p.forzados_prueba = []
    for _ in range(40):
        if not p.mision:
            break
        paso = p.mision["def"]["pasos"][p.mision["paso"]]
        vistos.append(paso["tipo"])
        robot.frames(3)
        if paso["tipo"] in ("eliminar", "perseguir"):
            l = p._lugar_paso(paso)
            if l.mapa != p.mundo.id:
                p.cambiar_mapa(l.mapa, l.x, l.y)
            if paso["tipo"] == "eliminar" and not p.mision["enemigos"]:
                p.j.x, p.j.y = l.x, l.y
                robot.frames(40)
                assert p.mision["enemigos"], (nombre, "sin enemigos")
            if paso["tipo"] == "perseguir" and p.mision.get("veh_objetivo") is None:
                p.j.x, p.j.y = l.x + 30, l.y
                robot.frames(40)
                assert p.mision.get("veh_objetivo") is not None, (nombre, "sin vehículo al que perseguir")
        elif paso["tipo"] == "decision":
            menu = p.mision.get("pantalla")
            assert menu is not None and menu in robot.app.pila, (nombre, "sin menú de decisión")
            menu.opciones[elegir[paso["clave"]] - 1].accion()
            robot.frames(3)
            assert p.decisiones[paso["clave"]]["opcion"] == elegir[paso["clave"]]
            continue
        elif paso["tipo"] == "dialogo":
            _saltar_dialogos(robot)
        elif paso["tipo"] == "ir":
            l = p._lugar_paso(paso)
            if l.mapa != p.mundo.id:
                p.cambiar_mapa(l.mapa, l.x, l.y)
            if p.j.veh is not None:
                p.salir_vehiculo(forzado=True)
            p.j.x, p.j.y = l.x, l.y
            robot.frames(5)
            _saltar_dialogos(robot)
        if p.mision and p.mision["def"]["pasos"][p.mision["paso"]] is paso:
            assert paso["tipo"] not in ("dialogo", "ir"), (nombre, p.mision["paso"], paso["tipo"], "no acaba solo")
            p.forzados_prueba.append(paso["tipo"])
            p._siguiente_paso()
    assert not p.mision, (nombre, vistos)
    return vistos


# ------------------------------------------------------------------------------------ carga y ciudad
def test_rocaviva_se_carga_con_toda_la_ciudad(robot):
    p = robot.nueva_partida()
    assert not [e for e in p.datos["errores_mods"] if "rocaviva" in e.lower()]
    rv = p.mapas["rocaviva"]
    assert rv.nombre == "Rocaviva" and rv.tipo == "ciudad" and len(rv.barrios) == 8
    tipos = {l.tipo for l in rv.lugares.values()}
    for t in ("tienda", "taberna", "comida", "hospital", "comisaria", "taller", "desguace", "banco", "casa", "negocio", "empleo", "pizzeria", "estacion",
              "tren", "aeropuerto", "embarcadero", "nautica", "salida", "pesca", "tesoro", "carrera", "farmacia", "gimnasio", "academia", "casino", "cine",
              "hotel", "concesionario", "ropa", "loteria", "empenos", "periodico", "taxi", "ong", "protectora", "feria", "tranvia"):
        assert t in tipos, t
    assert any(l.get("surtidor") for l in rv.lugares.values())                       # una gasolinera
    bandas = {b["nombre"] for b in p.datos["bandas"]}
    assert {"Los Canteros", "Los del Horno", "Los Ribereños"} <= bandas
    con_banda = {b["id"]: b.get("banda") for b in rv.barrios}
    assert con_banda["rv_casco"] == "Los Canteros" and con_banda["rv_horno"] == "Los del Horno" and con_banda["rv_puerto"] == "Los Ribereños"
    ambientes = {b["ambiente"] for b in rv.barrios}
    assert {"amb_rv_fundicion", "amb_rv_mercado", "amb_rv_cantera", "amb_rv_embalse"} <= ambientes
    assert {"rv_volquete", "rv_furgon", "rv_berlina", "rv_moto_monte", "rv_barcaza"} <= set(p.modelos)
    assert any(i["lugar"] == "rv_iglesia" for i in p.datos["iglesias"])              # la colegiata, con sus misas
    assert any(t["lugar"] == "rv_taller" for t in p.datos["talleres_mapa"])          # el turno de mecánico
    assert any(any(pa.get("mapa") == "rocaviva" for pa in lt.get("paradas", [])) for lt in p.datos["lineas_tren"])


def test_el_mod_pasa_el_revisor_del_editor():
    from editor import esquema, modelo
    assert any(c["k"] == "sin_conexion" for c in esquema.ESQUEMAS["info"]["campos"])
    errores = _errores_sin_duplicados(modelo, modelo.Mod.desde_crudo(_mod()))
    assert not errores, errores


def _errores_sin_duplicados(modelo, mod):
    """El revisor ve el propio archivo de data/mods como otro mod con los mismos identificadores: esos avisos no cuentan."""
    errores, _ = modelo.comprobar(mod, modelo.Catalogo())
    return [e for e in errores if "otro mod" not in e and "ya existe" not in e and "duplic" not in e.lower()]


def test_de_serie_y_como_componente():
    sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
    import comprobar_limpio
    assert "rocaviva.pbm" in comprobar_limpio.MODS_DE_SERIE
    assert 'copy /y "data\\mods\\rocaviva.json"' in open(os.path.join(RAIZ, "compilar.bat"), encoding="utf-8", errors="replace").read()
    assert "!data/mods/rocaviva.json" in open(os.path.join(RAIZ, ".gitignore"), encoding="utf-8").read()
    spec = json.load(open(os.path.join(BASE, "componente.json"), encoding="utf-8"))
    assert spec["id"] == "mod-rocaviva" and spec["tipo"] == "mod"
    for cod in ("en", "pt", "ru", "vi", "pl", "zh", "de"):
        assert spec["nombres"][cod] and spec["descripciones"][cod]
        assert {"origen": f"../../traduccion/{cod}/mods/rocaviva.json", "destino": f"data/idiomas/{cod}/mods/rocaviva.json"} in spec["archivos"]
    for cod in ("es", "en"):
        assert {"carpeta": f"../../data/voces/rocaviva_{cod}", "destino": f"data/voces/rocaviva_{cod}"} in spec["archivos"]
    assert _mod()["info"]["sin_conexion"] is True


# ------------------------------------------------------------------------------------ cómo se llega
def test_se_llega_desde_puerto_bravo(robot):
    p = robot.nueva_partida()
    salida = p.lugares["pb_salida_rocaviva"]
    assert salida.mapa == "puerto_bravo" and salida.get("a_mapa") == "rocaviva" and p.lugares[salida.get("a_lugar")].mapa == "rocaviva"
    vuelta = p.lugares["rv_salida"]
    assert vuelta.get("a_mapa") == "puerto_bravo" and vuelta.get("a_lugar") == "pb_salida_rocaviva"
    assert p.lugares["mar_rocaviva"].get("a_lugar") == "rv_embarcadero"                      # por mar, río arriba
    assert p.saltos_por_tierra("puerto_bravo", "rocaviva") == 1                              # en tren, a la vecina
    assert p.conexion_hacia("rocaviva") is not None
    dest = p.lugares["rv_salida"]
    p.cambiar_mapa("rocaviva", dest.x, dest.y)
    assert p.mundo.id == "rocaviva" and p.j.mapa == "rocaviva"
    robot.frames(30)


# ------------------------------------------------------------------------------------ sin conexión
def test_solo_sin_conexion_y_la_huella_no_cambia(robot):
    from juego import enlinea
    d = M.cargar_datos(traducir=False)
    assert enlinea.huella_datos(d) == HUELLA
    fuera = M.solo_sin_conexion(d, "mapas")
    assert fuera == {"rocaviva", "new_calder", "tierra_mansa", "san_damian"} and "pb_salida_rocaviva" in M.solo_sin_conexion(d, "lugares")
    out = enlinea.mundo_servidor()
    assert out["huella"] == HUELLA and "rocaviva" not in out["mapas"]
    assert not [l for l in out["mapas"]["puerto_bravo"]["lugares"] if l["id"] in ("pb_salida_rocaviva",)]
    assert not [m for m in out["misiones"] if m.startswith(("rv", "rc", "ro", "rh"))]
    assert json.load(open(os.path.join(RAIZ, "servidor", "mundo.json"), encoding="utf-8"))["huella"] == HUELLA
    # en una partida en línea no se puede ir ni empezar sus misiones, y se dice
    p = robot.nueva_partida()
    p.completadas.append("m01")
    assert p.mapa_jugable("rocaviva")
    assert "rv01" in [m["id"] for m in p.misiones_disponibles()]
    p.en_servidor = True
    try:
        assert not p.mapa_jugable("rocaviva") and p.mapa_jugable("puerto_bravo")
        assert "rv01" not in [m["id"] for m in p.misiones_disponibles()]
        robot.dicho()
        dest = p.lugares["rv_salida"]
        p.cambiar_mapa("rocaviva", dest.x, dest.y)
        assert p.mundo.id == "puerto_bravo"
        assert "solo se juega sin conexión" in robot.dicho()
        from juego import menus_lugares
        menus_lugares.salida(p, p.lugares["pb_salida_rocaviva"])
        assert "solo se juega sin conexión" in robot.dicho()
    finally:
        p.en_servidor = False


def test_un_mod_sin_la_marca_entra_en_la_huella():
    d = {"mapas": [], "lugares": [], "misiones": [], "armas": [], "vehiculos": []}
    M.apuntar_sin_conexion(d, {"mapas": [{"id": "x", "lugares": [{"id": "y"}]}], "misiones": [{"id": "z"}]})
    assert d["solo_sin_conexion"]["mapas"] == ["x"] and "y" in d["solo_sin_conexion"]["lugares"] and d["solo_sin_conexion"]["misiones"] == ["z"]
    assert M.solo_sin_conexion({}, "mapas") == set()                    # unos datos sin la clave (de antes) no fallan


# ------------------------------------------------------------------------------------ la historia
def test_treinta_y_cinco_misiones_y_cinco_finales():
    mis = [m for m in _mod()["misiones"]]
    assert len(mis) >= 35
    finales = [m for m in mis if m.get("final")]
    assert {m["id"] for m in finales} == set(FINALES)
    decisiones = {p["clave"] for m in mis for p in m["pasos"] if p["tipo"] == "decision"}
    assert {"rv_bando", "rv_carta", "rv_trato_c", "rv_trato_o", "rv_trato_h"} <= decisiones
    tipos = {p["tipo"] for m in mis for p in m["pasos"]}
    assert {"robar", "entregar", "eliminar", "perseguir", "seguir", "escoltar", "sigilo", "vigilar", "ruta", "carrera", "policia", "decision"} <= tipos
    en_pb = [m["id"] for m in mis if m["lugar"] in ("bar_gaviota", "hotel")] + [m["id"] for m in mis for p in m["pasos"] if p.get("lugar") in ("taberna_puerto", "hotel", "puerto_bravo_tren", "pb_salida_rocaviva")]
    assert len(set(en_pb)) >= 4                                          # tramas que cruzan las dos ciudades


@pytest.mark.parametrize("bando,leal,carta,final", [(1, 1, 2, "rvf2"), (2, 1, 2, "rvf3"), (3, 1, 2, "rvf4"), (1, 2, 2, "rvf5"), (2, 2, 1, "rvf1"), (3, 2, 2, "rvf5")])
def test_cada_rama_se_juega_y_llega_a_su_final(robot, bando, leal, carta, final):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    p.completadas.append("m01")
    elegir = {"rv_bando": bando, TRATO[bando]: leal, "rv_carta": carta, "rv_pagare": 1, "rv_rey": 1}
    for ident in TRONCO + RAMAS[bando][:3] + ("rv09", "rv10") + RAMAS[bando][3:] + ("rv11",):
        m = _mision(p, ident)
        disponibles = {x["id"] for x in p.misiones_disponibles()}
        assert ident in disponibles, (ident, sorted(i for i in disponibles if i[:2] in ("rv", "rc", "ro", "rh")))
        p.iniciar_mision(m)
        _jugar(robot, p, ident, elegir)
        p.completadas.append(ident) if ident not in p.completadas else None
        if ident == "rv08":                                                # las otras dos ramas quedan cerradas
            otras = {i for b, r in RAMAS.items() if b != bando for i in r}
            abiertas = otras & {x["id"] for x in p.misiones_disponibles()}
            assert not abiertas, (abiertas, p.decisiones.get("rv_bando"))
    disponibles = {x["id"] for x in p.misiones_disponibles()}
    assert disponibles & set(FINALES) == {final}, (final, disponibles & set(FINALES))
    p.iniciar_mision(_mision(p, final))
    _jugar(robot, p, final, elegir)
    assert p.decisiones["_final"]["mision"] == final


def test_las_demas_misiones_se_pueden_empezar(robot):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    for ident in ("rvs1", "rvs2", "rvh1", "rvh2"):
        m = _mision(p, ident)
        p.iniciar_mision(m)
        assert p.mision and p.mision["def"] is m, ident
        vistos = _jugar(robot, p, ident, {})
        assert vistos == [x["tipo"] for x in m["pasos"]], (ident, vistos)          # paso a paso, sin saltarse ninguno
        assert ident in p.completadas and "dialogo" not in p.forzados_prueba, ident


# ------------------------------------------------------------------------------------ voces y traducciones
def _frases(idioma):
    cat = json.load(open(os.path.join(RAIZ, "traduccion", idioma, "mods", "rocaviva.json"), encoding="utf-8"))["textos"] if idioma != "es" else {}
    for m in _mod()["misiones"]:
        for k, paso in enumerate(m["pasos"]):
            if paso.get("tipo") == "dialogo":
                for n, (quien, texto) in enumerate(paso["lineas"]):
                    yield m["id"], k, n, quien, cat.get(texto, texto)


@pytest.mark.parametrize("idioma", ["es", "en"])
def test_cada_frase_tiene_su_voz(idioma):
    carpeta = os.path.join(RAIZ, "data", "voces", f"rocaviva_{idioma}")
    faltan = []
    for mid, k, n, quien, texto in _frases(idioma):
        for suf, _pj, _g in V.formas(quien if idioma == "es" else quien, texto):
            if not os.path.exists(os.path.join(carpeta, V.nombre(mid, k, n) + suf + ".ogg")):
                faltan.append(V.nombre(mid, k, n) + suf)
    assert not faltan, faltan[:20]


@pytest.mark.parametrize("idioma", ["en", "pt", "ru", "vi", "pl", "zh", "de"])
def test_esta_traducida_entera(idioma):
    sys.path.insert(0, os.path.join(RAIZ, "herramientas", "i18n"))
    import extraer
    textos = []

    def rec(o):
        if isinstance(o, str):
            if extraer.es_texto(o):
                textos.append(o)
        elif isinstance(o, dict):
            for v in o.values():
                rec(v)
        elif isinstance(o, list):
            for v in o:
                rec(v)
    rec(_mod())
    assert len(textos) > 700
    mod = json.load(open(os.path.join(RAIZ, "traduccion", idioma, "mods", "rocaviva.json"), encoding="utf-8"))["textos"]
    cat = json.load(open(os.path.join(RAIZ, "data", "idiomas", idioma, "textos.json"), encoding="utf-8"))["textos"]
    assert not [t for t in textos if not mod.get(t)]
    assert not [t for t in textos if not cat.get(t)]
    assert not [t for t in textos if ":" in t and "rv_" in t]           # las condiciones de los finales no son frases


def test_los_sonidos_nuevos_estan_en_todos_los_packs():
    from juego import catalogo_sonidos, sintesis
    nombres = {n for grupo in catalogo_sonidos.SONIDOS.values() for n, *_ in grupo}
    assert set(SONIDOS) <= nombres and sintesis.VERSION_CACHE >= 40
    for pack in ("por_defecto", "alternativo", "envolvente", "realista", "retro"):
        archivos = sintesis.archivos_de(os.path.join(RAIZ, "data", "sonidos", pack))
        assert set(SONIDOS) <= set(archivos), pack
    genny = os.path.join(RAIZ, "componentes_extra", "sonidos_genny", "pack")
    assert all(os.path.exists(os.path.join(genny, n + ".flac")) for n in SONIDOS)
