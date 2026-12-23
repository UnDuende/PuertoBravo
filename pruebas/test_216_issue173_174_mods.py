"""Varios mods de conversión total a la vez (issues 173, 174 y 176).

- 173: cada entrada puede decir dónde vale («mapas», «epocas», «perfil»); cada localidad tiene sus sueldos, su combustible,
  su justicia, sus entradas, su equipo, sus listas de lugares y sus modelos del receptador, y al cambiar de localidad
  cambian. Dos mods que cambian la misma entrada para todo el juego, se avisa.
- 174: los tipos de lugar que declara un mod abren el menú que dicen; uno sin menú o sin dueño, se avisa.
- 176: el karma de una recompensa, el objeto de verdad de un suceso, las buenas acciones y los sucesos de su localidad o
  su época, y el aviso de los campos que el juego no lee.
"""
import json
import os
import shutil

import pytest

from juego import ambito, biblioteca, combustible, epocas, estadio, extras2, gente, justicia, menus_lugar, museos, rutas, tactica, tipos_lugar
from juego import mundo as M
from juego.menus import Menu

ALFA, BETA = "san_lucero", "new_calder"


def _buscar_lugar(ident):
    """El lugar de los datos o de los mods de serie con ese id, para poner otro en la misma manzana."""
    archivos = [os.path.join(rutas.DATOS, "ciudad.json")] + [os.path.join(rutas.DATOS, "mapas", f) for f in os.listdir(os.path.join(rutas.DATOS, "mapas"))]
    archivos += [os.path.join(rutas.MODS, f) for f in os.listdir(rutas.MODS) if f.endswith(".json")]
    for ruta in archivos:
        with open(ruta, encoding="utf-8") as f:
            d = json.load(f)
        for l in list(d.get("lugares") or []) + [x for m in d.get("mapas") or [] if isinstance(m, dict) for x in m.get("lugares") or []]:
            if isinstance(l, dict) and l.get("id") == ident:
                return l
    raise KeyError(ident)


def _al_lado(ident, nuevo, nombre, tipo, mapa):
    base = _buscar_lugar(ident)
    return {"id": nuevo, "nombre": nombre, "tipo": tipo, "mapa": mapa, "bloque": base["bloque"], "lado": base.get("lado", "S"),
            "pos": (int(base.get("pos", 36)) + 24) % 72, "desc": nombre}


def _mods():
    """Cuatro mods de prueba: uno para San Lucero, otro para la época de 1929, y dos que chocan para todo el juego."""
    libro = {"id": "libro_alfa", "titulo": "Crónica de Lucero", "mapas": [ALFA], "capitulos": [{"titulo": "Uno", "partes": ["Érase una vez."]}]}
    buena = {"id": "buena_alfa", "mapas": [ALFA], "texto": "Un vecino de Lucero necesita ayuda.",
             "opciones": [{"texto": "Ayudarle", "prestigio": 1, "dice": "Le ayudas."}]}
    alfa = {
        "combustible": [{"id": "general", "mapas": [ALFA], "precio_litro": 2.5}],
        "jornadas": [{"id": "camarero", "mapas": [ALFA], "paga": 180}],
        "tarifas": [{"id": "cine", "mapas": [ALFA], "precio": 40}],
        "justicia": [{"id": "general", "mapas": [ALFA], "fianza_base": 999, "multa_dia": 77}],
        "vida_estadio": [{"id": "general", "mapas": [ALFA], "nombre_equipo": ["Deportivo Lucero"], "entrada": 25}],
        "vida_museos": [{"id": "general", "mapas": [ALFA], "entrada": 9}],
        "tactica": [{"id": "general", "mapas": [ALFA], "modelos_receptador": ["carro_alfa"], "sustituir": True}],
        "vida_biblioteca": [{"id": "general", "mapas": [ALFA], "lugares": ["sl_biblioteca_vieja"]}],
        "libros_biblioteca": [libro],
        "buenas_acciones": [buena],
        "gente": [{"mapas": [ALFA], "nombres_h": ["Lucerino"], "sustituir": True}],
        "tipos_lugar": [{"tipo": "biblioteca_1937", "menu": "biblioteca", "servicio": "biblioteca", "mapas": [ALFA], "prioridad": 10},
                        {"tipo": "rarisimo", "menu": "no_existe"}],
        "lugares": [_al_lado("sl_estacion", "sl_biblioteca_nueva", "Biblioteca del Alfa", "biblioteca_1937", ALFA),
                    _al_lado("sl_embarcadero", "sl_cosa_rara", "Cosa sin dueño", "tipo_sin_dueno", ALFA)],
    }
    beta = {
        "combustible": [{"id": "general", "epocas": [1929], "precio_litro": 0.3}],
        "jornadas": [{"id": "camarero", "epocas": [1929], "paga": 4}],
        "vida_estadio": [{"id": "general", "epocas": [1929], "nombre_equipo": ["Calder Rovers"]}],
        "tactica": [{"id": "general", "epocas": ["1929"], "modelos_receptador": ["ford_t"]}],
        "sucesos": [{"id": "suceso_beta", "clase": "objeto", "nombre": "Una petaca perdida", "epocas": [1929], "aviso": "Suceso. {situar}.",
                     "objeto": "Petaca", "objeto_id": "botiquin", "cantidad": 2, "premio": [10, 20]}],
        "tipos_lugar": [{"tipo": "colmado_1929", "menu": "tienda", "surtido": "ultramarinos", "epocas": [1929]}],
        "lugares": [_al_lado("nc_panaderia", "nc_colmado", "Colmado de Vito", "colmado_1929", BETA)],
    }
    gamma = {"domicilio": [{"id": "general", "frases_llega": ["Llega el de gamma."]}]}
    delta = {"domicilio": [{"id": "general", "frases_llega": ["Llega el de delta."]}],
             "sucesos": [{"id": "suceso_delta", "clase": "objeto", "nombre": "Algo", "aviso": "Algo. {situar}.", "campo_raro": 1}]}
    return {"mod_alfa.json": alfa, "mod_beta.json": beta, "mod_gamma.json": gamma, "mod_delta.json": delta}


@pytest.fixture
def con_mods(tmp_path, monkeypatch):
    """La carpeta de mods con los de serie y los cuatro de prueba. Al acabar, los datos de siempre y el ámbito de partida."""
    for nombre in os.listdir(rutas.MODS):
        if os.path.isfile(os.path.join(rutas.MODS, nombre)):
            shutil.copy(os.path.join(rutas.MODS, nombre), tmp_path / nombre)
    mods = _mods()
    for nombre, mod in mods.items():
        (tmp_path / nombre).write_text(json.dumps(mod, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(rutas, "MODS", str(tmp_path))
    yield tmp_path
    monkeypatch.undo()
    ambito.reiniciar()
    M.cargar_datos()


def _valores(d):
    camarero = next(x for x in d["jornadas"] if x.get("id") == "camarero")
    cine = next(x for x in d["tarifas"] if x.get("id") == "cine")
    return {"paga": camarero["paga"], "litro": combustible.PRECIO_LITRO, "fianza": justicia.AJ("fianza_base"), "multa": justicia.AJ("multa_dia"),
            "cine": cine["precio"], "equipo": estadio.nombre_propio(), "entrada": estadio.AJ("entrada"), "museo": museos.AJ("entrada"),
            "receptador": list(tactica.AJ.lista("modelos_receptador")), "bibliotecas": list(biblioteca.AJ.lista("lugares")),
            "libro": biblioteca.libro("libro_alfa") is not None, "nombres": list(gente.lista("nombres_h")),
            "buena": any(b.get("id") == "buena_alfa" for b in d["buenas_acciones"])}


def test_cada_localidad_y_cada_epoca_tienen_lo_suyo(con_mods):
    ambito.reiniciar()
    base = _valores(M.cargar_datos(con_mods=False))
    pena_max = justicia.AJ("pena_max")
    d = M.cargar_datos()
    avisos = " | ".join(d["errores_mods"])
    assert "mod_gamma.json y mod_delta.json" in avisos or "mod_delta.json y mod_gamma.json" in avisos      # chocan para todo el juego
    assert "campo_raro" in avisos and "no_existe" in avisos and "tipo_sin_dueno" in avisos
    assert len(d["errores_mods"]) == 4, d["errores_mods"]          # los mods de serie no dan ningún aviso
    sin_sitio = _valores(d)
    assert sin_sitio == base                                         # sin localidad, lo de siempre: nada con ámbito
    assert ambito.situar(ALFA) is True
    alfa = _valores(d)
    assert alfa["paga"] == 180 and alfa["litro"] == 2.5 and alfa["fianza"] == 999 and alfa["multa"] == 77 and alfa["cine"] == 40
    assert alfa["equipo"] == "Deportivo Lucero" and alfa["entrada"] == 25 and alfa["museo"] == 9
    assert alfa["receptador"] == ["carro_alfa"]                     # con «sustituir», solo los suyos
    assert "sl_biblioteca_vieja" in alfa["bibliotecas"] and set(base["bibliotecas"]) <= set(alfa["bibliotecas"])      # las listas se suman
    assert alfa["libro"] and alfa["buena"] and alfa["nombres"] == ["Lucerino"]
    assert justicia.AJ("pena_max") == pena_max                     # lo que no dice, de serie
    assert ambito.situar(BETA, 1929) is True
    beta = _valores(d)
    assert beta["paga"] == 4 and beta["litro"] == 0.3 and beta["equipo"] == "Calder Rovers"
    assert beta["receptador"][0] == "ford_t" and set(base["receptador"]) <= set(beta["receptador"])
    assert beta["fianza"] == base["fianza"] and beta["cine"] == base["cine"] and not beta["libro"] and not beta["buena"]
    assert ambito.situar(ALFA, 1929) is True                        # la localidad manda sobre la época
    assert _valores(d)["paga"] == 180 and _valores(d)["equipo"] == "Deportivo Lucero"
    assert ambito.situar("puerto_bravo") is True
    assert _valores(d) == base
    assert ambito.situar("puerto_bravo") is False                   # el mismo sitio: no se hace nada


def test_cambiar_de_localidad_en_la_partida(robot, con_mods):
    ambito.reiniciar()
    app = robot.app
    app.datos = M.cargar_datos()
    app.mapas = M.crear_mapas(app.datos)
    app.mundo = app.mapas["puerto_bravo"]
    p = robot.nueva_partida()
    p.t_evento = 1e9
    precio_cine = p.precio("cine", 0)
    litro = combustible.PRECIO_LITRO
    l = p.lugares["sl_estacion"]
    p.cambiar_mapa(ALFA, l.x, l.y)
    assert p.mundo.id == ALFA and combustible.PRECIO_LITRO == 2.5 and p.precio("cine", 0) == 40
    assert estadio.nombre_propio() == "Deportivo Lucero"
    assert any(b["id"] == "buena_alfa" for b in p.hon_buenas())
    # la biblioteca de un tipo del mod: es biblioteca y abre su menú
    bib = p.lugares["sl_biblioteca_nueva"]
    assert bib.tipo_mod == "biblioteca_1937" and bib.tipo == "monumento" and tipos_lugar.servicio(bib) == "biblioteca"
    assert biblioteca.es_biblioteca(p, bib)
    p.j.x, p.j.y = bib.x, bib.y
    p.reloj = 11 * 60
    menus_lugar.lugar(p, bib)
    assert isinstance(app.pila[-1], Menu) and app.pila[-1] is not p
    assert any("libro" in str(o.texto() if callable(o.texto) else o.texto).lower() or "préstamo" in str(o.texto() if callable(o.texto) else o.texto).lower()
               for o in app.pila[-1].opciones), [o.texto for o in app.pila[-1].opciones]
    while app.pila[-1] is not p:
        app.pila.pop()
    # New Calder, 1929: lo de la época, y el colmado es una tienda de ultramarinos
    l = p.lugares["nc_volver"]
    p.cambiar_mapa(BETA, l.x, l.y)
    assert epocas.actual(p) == 1929 and combustible.PRECIO_LITRO == 0.3 and p.precio("cine", 0) == precio_cine
    assert next(x for x in p.datos["jornadas"] if x["id"] == "camarero")["paga"] == 4
    assert not any(b["id"] == "buena_alfa" for b in p.hon_buenas())
    colmado = p.lugares["nc_colmado"]
    assert colmado.tipo == "tienda" and colmado.get("surtido") == "ultramarinos" and p.tipo_tienda(colmado)["id"] == "ultramarinos"
    assert colmado.sonido == "lugar_tienda"
    p.j.x, p.j.y = colmado.x, colmado.y
    menus_lugar.lugar(p, colmado)
    textos = [str(o.texto() if callable(o.texto) else o.texto) for o in app.pila[-1].opciones]
    assert any("Atracar la tienda" in t for t in textos), textos
    while app.pila[-1] is not p:
        app.pila.pop()
    assert any(s["id"] == "suceso_beta" for s in p.sucesos_posibles())
    l = p.lugares["pb_baul_new_calder"]
    p.cambiar_mapa("puerto_bravo", l.x, l.y)
    assert combustible.PRECIO_LITRO == litro and p.precio("cine", 0) == precio_cine
    assert not any(s["id"] == "suceso_beta" for s in p.sucesos_posibles())


def test_el_juego_de_serie_no_cambia(datos_de_serie):
    ambito.reiniciar()
    d = M.cargar_datos()
    assert not d["errores_mods"]
    propios = {t["tipo"] for t in d["tipos_lugar"]}                  # los que declara un mod de serie (San Damián) son solo de sus lugares
    assert propios == {t["tipo"] for t in json.load(open(os.path.join(rutas.MODS, "san_damian.json"), encoding="utf-8"))["tipos_lugar"]}
    assert ambito.preparar(d) == {}                                 # nada con ámbito: no se toca nada
    mapas = M.crear_mapas(d)
    assert {m.id for m in mapas.values() for l in m.lugares_todos.values() if getattr(l, "tipo_mod", None)} == {"san_damian"}
    assert not tipos_lugar.revisar(d)


def test_el_karma_y_el_objeto_de_un_suceso(robot):
    p = robot.nueva_partida()
    p.t_evento = 1e9
    m = dict(next(x for x in p.datos["misiones"] if not x.get("repetible") and not x.get("honrada") and not x.get("club")))
    m["recompensa"] = {"karma": 30}
    p.j.ciudadania = 20.0
    p.mision = {"def": m}
    p._completar_mision()
    assert p.j.ciudadania == 50.0
    m2 = dict(m, id=m["id"] + "_b", recompensa={"karma": -500})        # fuera de los topes: -100, y el prestigio no baja de 0
    p.mision = {"def": m2}
    p._completar_mision()
    assert p.j.ciudadania == 0.0
    # el suceso trae un objeto de verdad: lo que se recoge va a lo que llevas
    s = {"id": "s", "clase": "objeto", "objeto": "Botiquín", "objeto_id": "botiquin", "cantidad": 3}
    o = p.objeto_de_suceso(s, p.j.x, p.j.y)
    assert o.tipo == extras2.SUCESO_OBJETO and o.cantidad == 3
    antes = p.j.objetos.get("botiquin", 0)
    p.objetos.append(o)
    p.evento = {"tipo": "s", "clase": "objeto", "t": 100.0, "objeto": o, "suceso": s}
    dinero = p.j.dinero
    p.recoger(o)
    p._eventos(0.1)
    assert p.j.objetos.get("botiquin", 0) == antes + 3 and p.j.dinero == dinero and p.evento is None
    assert p.objeto_de_suceso(dict(s, objeto_id="no_existe"), 0, 0).tipo == "dinero"
    assert p.objeto_de_suceso(dict(s, objeto_id="movil"), 0, 0).tipo == "valor"
    assert p.objeto_de_suceso({"id": "x", "clase": "objeto"}, 0, 0).tipo == "dinero"


def test_el_editor_ve_el_ambito_los_tipos_y_los_campos_sin_uso(con_mods):
    from editor import modelo
    from editor.esquema import ESQUEMAS
    cat = modelo.Catalogo()
    mod = modelo.Mod.desde_crudo(_mods()["mod_alfa.json"] | {"combustible": [{"id": "general", "mapas": [ALFA], "precio_litro": 2},
                                                                              {"id": "general", "epocas": [1929], "precio_litro": 1},
                                                                              {"id": "general", "precio_litro": 3, "litro_raro": 1}]})
    mod.ruta = os.path.join(str(con_mods), "mod_alfa.json")
    errores, avisos = modelo.comprobar(mod, cat)
    assert not any("repetido" in e for e in errores), errores      # el mismo id con otro ámbito no se repite
    texto = " | ".join(avisos)
    assert "litro_raro" in texto                                   # un campo que el juego no lee
    assert not any("tipo «biblioteca_1937»" in e or "valor desconocido: biblioteca_1937" in e for e in errores), errores
    assert any("valor desconocido: tipo_sin_dueno" in e for e in errores), errores
    assert any(k == "karma" for k in (c["k"] for c in ESQUEMAS["recompensa"]["campos"]))
    assert {"mapas", "epocas", "perfil", "sustituir"} <= {c["k"] for c in ESQUEMAS["ajuste_combustible"]["ambito"]}
    assert {"tipo", "menu", "servicio", "prioridad", "mapas", "epocas"} <= {c["k"] for c in ESQUEMAS["tipo_lugar_mod"]["campos"]}
    assert all(c.get("ayuda") for c in ESQUEMAS["tipo_lugar_mod"]["campos"])
    # el mismo id sin ámbito que otro mod de la carpeta: se avisa
    otro = modelo.Mod.desde_crudo({"domicilio": [{"id": "general", "frases_llega": ["Hola."]}]})
    otro.ruta = os.path.join(str(con_mods), "mod_nuevo.json")
    assert any("mod_gamma.json" in a for a in modelo.comprobar(otro, cat)[1])
