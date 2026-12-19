"""New Calder, 1929 (1.8.3): la ciudad de la Ley Seca como mod de serie (data/mods/new_calder.json, escrito por
componentes_extra/mod_new_calder/crear.py) y como componente aparte. Se carga, se entra a pie por el baúl de la herencia
desde la notaría de Puerto Bravo (y no volando ni en tren: el mapa es de 1929), cada misión se puede empezar y jugar, las
tres ramas y los seis finales se alcanzan, toda combinación de decisiones tiene final, el epílogo vuelve al presente,
solo se juega sin conexión sin cambiar la huella del mundo del servidor, está traducida entera y cada frase de la
historia tiene su voz en español y en inglés."""
import itertools
import json
import os
import sys

import pytest

from juego import mundo as M
from juego import voces as V

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(RAIZ, "componentes_extra", "mod_new_calder")
MOD = os.path.join(RAIZ, "data", "mods", "new_calder.json")
HUELLA = "1d0b33876ae40ff3"
LLEGADA = ("nc00", "nc01", "nc02", "nc03", "nc04", "nc05", "nc06", "nc07")
RAMAS = {1: ("nv1", "nv2", "nv3", "nv4", "nv5"), 2: ("ns1", "ns2", "ns3", "ns4", "ns5"), 3: ("nk1", "nk2", "nk3", "nk4", "nk5")}
TRATO = {1: "nc_trato_v", 2: "nc_trato_s", 3: "nc_trato_k"}
FINALES = ("ncf1", "ncf2", "ncf3", "ncf4", "ncf5", "ncf6")
ENCARGOS = ("nca1", "nca2", "nca3", "nca4", "nca5", "nca6")
SONIDOS = ("amb_nc_jazz", "amb_nc_muelles", "amb_nc_irpinia", "amb_nc_saltmarsh", "amb_nc_gull", "lugar_nc_gramofono", "motor_nc_berlina",
           "disparo_nc_tambor", "nc_baul", "nc_sirena_vapor")
DECISIONES = {"nc_callery": (1, 2, 3), "nc_bando": (1, 2, 3), "nc_trato": (1, 2), "nc_chema": (1, 2), "nc_libro": (1, 2, 3)}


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
    for _ in range(60):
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


def _combinaciones():
    """Todas las partidas posibles: {clave de decisión: opción}, con el trato de la rama que se elige."""
    for callery, bando, trato, chema, libro in itertools.product(*DECISIONES.values()):
        yield {"nc_callery": callery, "nc_bando": bando, TRATO[bando]: trato, "nc_chema": chema, "nc_libro": libro}


def _finales_con(p, elegir):
    """Los finales que se abren con esas decisiones, con la historia hecha hasta la noche del Consorcio."""
    p.decisiones = {k: {"opcion": v} for k, v in elegir.items()}
    return [f for f in FINALES if p.cumple_decision(_mision(p, f))]


# ------------------------------------------------------------------------------------ carga y ciudad
def test_new_calder_se_carga_con_toda_la_ciudad(robot):
    p = robot.nueva_partida()
    assert not [e for e in p.datos["errores_mods"] if "new_calder" in e.lower() or "new calder" in e.lower()]
    nc = p.mapas["new_calder"]
    assert nc.nombre == "New Calder" and nc.tipo == "ciudad" and len(nc.barrios) == 8 and nc.epoca == 1929
    tipos = {l.tipo for l in nc.lugares.values()}
    for t in ("tienda", "taberna", "comida", "hospital", "comisaria", "taller", "desguace", "banco", "casa", "negocio", "empleo", "salida", "pesca",
              "tesoro", "carrera", "farmacia", "gimnasio", "academia", "casino", "cine", "hotel", "concesionario", "ropa", "loteria", "empenos",
              "periodico", "taxi", "ong", "protectora", "feria", "tranvia", "club", "armeria", "pescaderia"):
        assert t in tipos, t
    assert not tipos & {"aeropuerto", "tren", "estacion"}                      # en 1929 no se llega en avión, tren ni autobús desde hoy
    assert "proveedor" not in tipos                                          # el proveedor es del contenido para adultos: el almacén se visita
    assert any(l.get("surtidor") for l in nc.lugares.values())                 # una gasolinera
    bandas = {b["nombre"] for b in p.datos["bandas"]}
    assert {"Familia Varrone", "Familia Scarano", "Los de Kinnane"} <= bandas
    con_banda = {b["id"]: b.get("banda") for b in nc.barrios}
    assert con_banda["nc_irpinia"] == "Familia Varrone" and con_banda["nc_saltmarsh"] == "Familia Scarano" and con_banda["nc_muelles"] == "Los de Kinnane"
    assert {"amb_nc_irpinia", "amb_nc_saltmarsh", "amb_nc_muelles", "amb_nc_gull"} <= {b["ambiente"] for b in nc.barrios}
    assert {"nc_berlina", "nc_reparto", "nc_hielo", "nc_limusina", "nc_sidecar"} <= set(p.modelos)
    assert {"nc_tambor", "nc_revolver", "nc_recortada", "nc_navaja"} <= {a["id"] for a in p.datos["armas"]}
    assert any(i["lugar"] == "nc_san_rocco" for i in p.datos["iglesias"])
    assert any(t["lugar"] == "nc_taller" for t in p.datos["talleres_mapa"])
    paradas = sorted((l for l in nc.lugares.values() if l.tipo == "tranvia"), key=lambda l: l.get("orden"))
    assert len(paradas) == 8 and [l.get("orden") for l in paradas] == list(range(1, 9))


def test_el_mod_pasa_el_revisor_del_editor():
    from editor import modelo
    errores, _ = modelo.comprobar(modelo.Mod.desde_crudo(_mod()), modelo.Catalogo())
    errores = [e for e in errores if "otro mod" not in e and "ya existe" not in e and "duplic" not in e.lower()]
    assert not errores, errores


def test_el_editor_conoce_la_salida_a_pie_y_la_epoca():
    from editor import esquema
    lugar = {c["k"] for c in esquema.ESQUEMAS["lugar"]["campos"]}
    assert {"a_pie", "opcion", "llegada", "sonido_paso"} <= lugar
    assert "epoca" in {c["k"] for c in esquema.ESQUEMAS["mapa"]["campos"]}


def test_de_serie_y_como_componente():
    sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
    import comprobar_limpio
    assert "new_calder.pbm" in comprobar_limpio.MODS_DE_SERIE
    assert 'copy /y "data\\mods\\new_calder.json"' in open(os.path.join(RAIZ, "compilar.bat"), encoding="utf-8", errors="replace").read()
    assert "!data/mods/new_calder.json" in open(os.path.join(RAIZ, ".gitignore"), encoding="utf-8").read()
    spec = json.load(open(os.path.join(BASE, "componente.json"), encoding="utf-8"))
    assert spec["id"] == "mod-new_calder" and spec["tipo"] == "mod"         # 1.8.4, issue 85: el mismo id que el de serie, para no ofrecerlo dos veces
    for cod in ("en", "pt", "ru", "vi", "pl", "zh", "de"):
        assert spec["nombres"][cod] and spec["descripciones"][cod]
        assert {"origen": f"../../traduccion/{cod}/mods/new_calder.json", "destino": f"data/idiomas/{cod}/mods/new_calder.json"} in spec["archivos"]
    for cod in ("es", "en"):
        assert {"carpeta": f"../../data/voces/new_calder_{cod}", "destino": f"data/voces/new_calder_{cod}"} in spec["archivos"]
    assert _mod()["info"]["sin_conexion"] is True


# ------------------------------------------------------------------------------------ el baúl: cómo se entra
def test_se_entra_a_pie_por_el_baul_tras_la_notaria(robot):
    from juego import menus_lugares
    p = robot.nueva_partida()
    baul = p.lugares["pb_baul_new_calder"]
    assert baul.mapa == "puerto_bravo" and baul.get("a_mapa") == "new_calder" and baul.get("a_pie")
    assert p.lugares[baul.get("a_lugar")].mapa == "new_calder"
    vuelta = p.lugares["nc_volver"]
    assert vuelta.get("a_mapa") == "puerto_bravo" and vuelta.get("a_lugar") == "pb_baul_new_calder" and vuelta.get("a_pie")
    assert not p.lugar_abierto(baul)                                            # cerrado hasta que la notaria te lo entrega
    p.completadas += ["m01", "nc00"]
    assert p.lugar_abierto(baul)
    # no es una carretera: ni el tren, ni los camiones, ni la policía la cuentan, y no se llega volando
    assert p.saltos_por_tierra("puerto_bravo", "new_calder") is None
    assert "new_calder" not in p.km_por_tierra("puerto_bravo")
    from juego import vuelo
    assert "new_calder" not in vuelo.MAPA_AIRE
    assert p.conexion_hacia("new_calder") is baul                               # el GPS te lleva al baúl
    # a pie se cruza; en coche, no
    p.j.x, p.j.y = baul.x, baul.y
    robot.dicho()
    menus_lugares.salida(p, baul)
    menu = robot.app.pila[-1]
    assert "diario" in menu.opciones[0].texto
    menu.opciones[0].accion()
    robot.frames(20)
    assert p.mundo.id == "new_calder" and "1929" in robot.dicho()
    menus_lugares.salida(p, p.lugares["nc_volver"])
    robot.app.pila[-1].opciones[0].accion()
    robot.frames(20)
    assert p.mundo.id == "puerto_bravo"


def test_en_coche_no_se_entra_en_el_baul(robot):
    from juego import menus_lugares
    p = robot.nueva_partida()
    p.completadas += ["m01", "nc00"]
    baul = p.lugares["pb_baul_new_calder"]
    p.j.veh = p.crear_vehiculo("utilitario", baul.x, baul.y, 0)
    robot.dicho()
    menus_lugares.salida(p, baul)
    assert "bájate" in robot.dicho().lower() and p.mundo.id == "puerto_bravo"


# ------------------------------------------------------------------------------------ sin conexión
def test_solo_sin_conexion_y_la_huella_no_cambia(robot):
    from juego import enlinea
    d = M.cargar_datos(traducir=False)
    assert enlinea.huella_datos(d) == HUELLA
    assert "new_calder" in M.solo_sin_conexion(d, "mapas") and "pb_baul_new_calder" in M.solo_sin_conexion(d, "lugares")
    out = enlinea.mundo_servidor()
    assert out["huella"] == HUELLA and "new_calder" not in out["mapas"]
    assert not [l for l in out["mapas"]["puerto_bravo"]["lugares"] if l["id"] == "pb_baul_new_calder"]
    assert not [m for m in out["misiones"] if m.startswith(("nc", "nv", "ns", "nk"))]
    p = robot.nueva_partida()
    p.completadas.append("m01")
    assert "nc00" in [m["id"] for m in p.misiones_disponibles()]
    p.en_servidor = True
    try:
        assert not p.mapa_jugable("new_calder") and "nc00" not in [m["id"] for m in p.misiones_disponibles()]
    finally:
        p.en_servidor = False


# ------------------------------------------------------------------------------------ la historia
def test_la_historia_entera():
    mis = _mod()["misiones"]
    ids = {m["id"] for m in mis}
    assert set(LLEGADA) | set(FINALES) | set(ENCARGOS) | {"nc08", "nc09", "nc10", "nc11", "nce1"} <= ids
    assert all(i in ids for r in RAMAS.values() for i in r)
    assert len(mis) >= 40
    assert {m["id"] for m in mis if m.get("final")} == set(FINALES)
    decisiones = {p["clave"] for m in mis for p in m["pasos"] if p["tipo"] == "decision"}
    assert {"nc_callery", "nc_bando", "nc_trato_v", "nc_trato_s", "nc_trato_k", "nc_chema", "nc_libro"} <= decisiones
    tipos = {p["tipo"] for m in mis for p in m["pasos"]}
    assert {"robar", "entregar", "eliminar", "perseguir", "seguir", "escoltar", "sigilo", "vigilar", "ruta", "carrera", "policia", "decision"} <= tipos
    quienes = {q for m in mis for p in m["pasos"] if p["tipo"] == "dialogo" for q, _ in p["lineas"]}
    assert quienes <= {"Narrador", "Dani", "Encarna", "Pilar", "Remedios", "Chema", "Lucia", "Aurelio", "Nunzia", "Tano", "Fergus", "Maeve",
                       "Callery", "Briggs", "Pell", "Isaac", "Halvorsen", "Ottavio"}, quienes
    en_pb = [m["id"] for m in mis if m["lugar"] in ("ayuntamiento", "bar_gaviota")]
    assert {"nc00", "nce1"} <= set(en_pb)                                         # empieza y acaba en el presente


def test_toda_combinacion_de_decisiones_tiene_final(robot):
    p = robot.nueva_partida()
    sin = [c for c in _combinaciones() if not _finales_con(p, c)]
    assert not sin, sin[:5]
    vistos = {f for c in _combinaciones() for f in _finales_con(p, c)}
    assert vistos == set(FINALES)


def _camino(p, final):
    """Unas decisiones con las que se llega a ese final."""
    return next(c for c in _combinaciones() if final in _finales_con(p, c))


@pytest.mark.parametrize("final", FINALES)
def test_cada_final_se_juega_de_principio_a_fin(robot, final):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    elegir = _camino(p, final)
    p.decisiones = {}
    p.completadas.append("m01")
    bando = elegir["nc_bando"]
    orden = LLEGADA + RAMAS[bando][:3] + ("nc08",) + RAMAS[bando][3:] + ("nc09", "nc10", "nc11")
    for ident in orden:
        disponibles = {x["id"] for x in p.misiones_disponibles()}
        assert ident in disponibles, (ident, sorted(i for i in disponibles if i[:2] in ("nc", "nv", "ns", "nk")))
        p.iniciar_mision(_mision(p, ident))
        _jugar(robot, p, ident, elegir)
        if ident not in p.completadas:
            p.completadas.append(ident)
        if ident == "nc07":                                                # las otras dos ramas quedan cerradas
            otras = {i for b, r in RAMAS.items() if b != bando for i in r}
            assert not otras & {x["id"] for x in p.misiones_disponibles()}
    disponibles = {x["id"] for x in p.misiones_disponibles()}
    assert final in disponibles, (final, disponibles & set(FINALES))
    p.iniciar_mision(_mision(p, final))
    _jugar(robot, p, final, elegir)
    assert p.decisiones["_final"]["mision"] == final
    p.completadas.append(final) if final not in p.completadas else None
    # el epílogo, en el presente, con un solo recuerdo de herencia: el de este final
    assert "nce1" in {x["id"] for x in p.misiones_disponibles()}
    if p.mundo.id != "puerto_bravo":
        l = p.lugares["ayuntamiento"]
        p.cambiar_mapa("puerto_bravo", l.x, l.y)
    epi = _mision(p, "nce1")
    herencias = [k for k, paso in enumerate(epi["pasos"]) if paso["tipo"] == "dialogo" and (paso.get("si_clave") or paso.get("si_cruce")) and p.cumple_decision(paso)]
    assert len(herencias) >= 1
    p.iniciar_mision(epi)
    _jugar(robot, p, "nce1", elegir)


def test_los_encargos_se_pueden_empezar(robot):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    for ident in ENCARGOS:
        m = _mision(p, ident)
        elegir = {paso["clave"]: 1 for paso in m["pasos"] if paso["tipo"] == "decision"}
        l = p.lugares[m["lugar"]]
        if l.mapa != p.mundo.id:
            p.cambiar_mapa(l.mapa, l.x, l.y)
        p.iniciar_mision(m)
        assert p.mision and p.mision["def"] is m, ident
        vistos = _jugar(robot, p, ident, elegir)
        assert ident in p.completadas and vistos[0] == "dialogo" and "dialogo" not in p.forzados_prueba, (ident, vistos)


# ------------------------------------------------------------------------------------ voces, traducciones y sonidos
def _frases(idioma):
    cat = json.load(open(os.path.join(RAIZ, "traduccion", idioma, "mods", "new_calder.json"), encoding="utf-8"))["textos"] if idioma != "es" else {}
    for m in _mod()["misiones"]:
        for k, paso in enumerate(m["pasos"]):
            if paso.get("tipo") == "dialogo":
                for n, (quien, texto) in enumerate(paso["lineas"]):
                    yield m["id"], k, n, quien, cat.get(texto, texto)


@pytest.mark.parametrize("idioma", ["es", "en"])
def test_cada_frase_tiene_su_voz(idioma):
    carpeta = os.path.join(RAIZ, "data", "voces", f"new_calder_{idioma}")
    faltan = []
    for mid, k, n, quien, texto in _frases(idioma):
        for suf, _pj, _g in V.formas(quien, texto):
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
    mod = json.load(open(os.path.join(RAIZ, "traduccion", idioma, "mods", "new_calder.json"), encoding="utf-8"))["textos"]
    cat = json.load(open(os.path.join(RAIZ, "data", "idiomas", idioma, "textos.json"), encoding="utf-8"))["textos"]
    assert not [t for t in textos if not mod.get(t)]
    assert not [t for t in textos if not cat.get(t)]
    assert not [t for t in textos if ":" in t and "nc_" in t]           # las condiciones de los finales no son frases


def test_los_sonidos_nuevos_estan_en_todos_los_packs():
    from juego import catalogo_sonidos, sintesis
    nombres = {n for grupo in catalogo_sonidos.SONIDOS.values() for n, *_ in grupo}
    assert set(SONIDOS) <= nombres
    for pack in ("por_defecto", "alternativo", "envolvente", "realista", "retro"):
        archivos = sintesis.archivos_de(os.path.join(RAIZ, "data", "sonidos", pack))
        assert set(SONIDOS) <= set(archivos), pack
    genny = os.path.join(RAIZ, "componentes_extra", "sonidos_genny", "pack")
    assert all(os.path.exists(os.path.join(genny, n + ".flac")) for n in SONIDOS)
