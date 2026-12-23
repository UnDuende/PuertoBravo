"""Que muchos mods convivan sin pisarse (issues 180 a 184, la parte que entra en la 1.8.7).

- 180 y 182: al cargar, y en el comprobador del editor, se avisa cuando un mod sustituye una cosa del juego o de otro mod
  con el mismo identificador, nombrando a los dos; no si tiene ámbito, si es un ajuste, si lo declara a propósito o si es
  un parche de un mod que necesita. Un lugar repetido en dos localidades, también.
- 184: las reglas del mundo, las bandas y las misiones que dicen su localidad, su época o su perfil solo valen allí.
- 181: la partida guarda los mods con que se juega y, al cargarla, dice una vez los que faltan; una partida de antes, sin
  la lista, se carga como siempre.
- 182: el identificador fijo de la ficha del mod vale en «requiere» e «incompatible»; el editor propone identificadores
  con el prefijo del mod.
- 183 y 184: un protagonista fijo nunca toma el nombre ni la voz del de serie, y el comprobador avisa de un Roca suelto, que no se cambiaría.
- El juego de serie y sus mods no dan ningún aviso nuevo.
"""
import json
import os
import shutil
from types import SimpleNamespace

import pytest

from editor import modelo
from editor.esquema import ESQUEMAS, SECCIONES
from editor.esquema_ficha_mod import AYUDA_ID
from juego import ambito, choques_mods, epocas, ficha_mod, gente, reglas, reparto, rutas, vigia, vozgen
from juego import menus_juego as MJ, menus_partidas
from juego import mundo as M

ALFA = "san_lucero"


def _lugar_base(ident):
    with open(os.path.join(rutas.DATOS, "ciudad.json"), encoding="utf-8") as f:
        return dict(next(l for l in json.load(f)["lugares"] if l.get("id") == ident))


def _mision(ident, lugar="bar_gaviota", **mas):
    return dict({"id": ident, "titulo": "Una misión de prueba", "capitulo": 5, "lugar": lugar,
                 "pasos": [{"tipo": "ir", "lugar": lugar, "texto": "Ve allí."}]}, **mas)


@pytest.fixture
def carpeta(tmp_path, monkeypatch):
    """Una carpeta de mods con los de serie y los que se le pongan: poner({archivo: mod}). Al acabar, todo como estaba."""
    for nombre in os.listdir(rutas.MODS):
        if os.path.isfile(os.path.join(rutas.MODS, nombre)):
            shutil.copy(os.path.join(rutas.MODS, nombre), tmp_path / nombre)
    monkeypatch.setattr(rutas, "MODS", str(tmp_path))

    def poner(mods):
        for nombre, mod in mods.items():
            (tmp_path / nombre).write_text(json.dumps(mod, ensure_ascii=False), encoding="utf-8")
        ambito.reiniciar()
        return M.cargar_datos()
    yield poner
    monkeypatch.undo()
    ambito.reiniciar()
    M.cargar_datos()


def _de(errores, texto):
    return [e for e in errores if texto in e]


# ------------------------------------------------------------------ 180 y 182: lo que se pisa
def test_un_mod_que_sustituye_cosas_del_juego_se_avisa_y_si_es_a_proposito_no(carpeta):
    m01 = dict(next(x for x in M.cargar_datos(con_mods=False)["misiones"] if x["id"] == "m01"), titulo="Otra")
    sin_querer = {"misiones": [m01], "lugares": [dict(_lugar_base("bar_gaviota"), nombre="Otro bar")], "capitulos": {"1": "Otro capítulo"}}
    a_proposito = dict(sin_querer, info={"nombre": "Parche", "sustituye_a_proposito": True})
    d = carpeta({"mod_x.json": sin_querer, "mod_y.json": a_proposito})
    juego = _de(d["errores_mods"], "sustituye cosas del juego")
    assert len(juego) == 1 and juego[0].startswith("mod_x.json"), d["errores_mods"]
    assert "misiones «m01»" in juego[0] and "lugares «bar_gaviota»" in juego[0] and "capitulos «1»" in juego[0]
    # el que lo declara no avisa por lo del juego, pero sí por pisar al otro mod (gana el que se carga después)
    entre = _de(d["errores_mods"], "ponen los dos lo mismo")
    assert len(entre) == 1 and entre[0].startswith("mod_y.json y mod_x.json") and "misiones «m01»" in entre[0]
    assert next(x for x in d["misiones"] if x["id"] == "m01")["titulo"] == "Otra"         # sigue ganando el último, como siempre
    assert sum(1 for x in d["misiones"] if x["id"] == "m01") == 1


def test_dos_mods_con_la_misma_mision_y_un_parche_que_lo_dice(carpeta):
    a = {"info": {"nombre": "A", "id": "autor.a"}, "misiones": [_mision("comun_1")]}
    b = {"info": {"nombre": "B", "id": "autor.b"}, "misiones": [_mision("comun_1", titulo="De B")]}
    c = {"info": {"nombre": "C", "requiere": ["autor.b"]}, "misiones": [_mision("comun_1", titulo="De C")]}
    d = carpeta({"mod_a.json": a, "mod_b.json": b, "mod_c.json": c})
    entre = _de(d["errores_mods"], "ponen los dos lo mismo")
    assert entre == [e for e in entre if e.startswith("mod_b.json y mod_a.json")] and len(entre) == 1, d["errores_mods"]
    assert "misiones «comun_1»" in entre[0]
    assert next(x for x in d["misiones"] if x["id"] == "comun_1")["titulo"] == "De C"      # el parche de B, sin aviso


def test_un_lugar_con_el_id_de_otro_en_otra_localidad(carpeta):
    base = next(l for l in json.load(open(os.path.join(rutas.DATOS, "mapas", ALFA + ".json"), encoding="utf-8"))["lugares"] if l.get("bloque"))
    lugar = {"id": "bar_gaviota", "nombre": "Bar de Lucero", "tipo": "bar", "mapa": ALFA, "bloque": base["bloque"],
             "lado": base.get("lado", "S"), "pos": (int(base.get("pos", 36)) + 24) % 72}
    d = carpeta({"mod_l.json": {"lugares": [lugar]}})
    rep = _de(d["errores_mods"], "está en varias localidades")
    assert len(rep) == 1 and "«bar_gaviota»" in rep[0] and ALFA in rep[0] and "mod_l.json" in rep[0] and "puerto_bravo" in rep[0], d["errores_mods"]


def test_lo_que_tiene_ambito_o_es_un_ajuste_no_se_avisa(carpeta):
    mod = {"domicilio": [{"id": "general", "frases_llega": ["Llega el de mi mod."]}],          # un ajuste del juego: lo normal
           "jornadas": [{"id": "camarero", "mapas": [ALFA], "paga": 180}],                     # con ámbito: no pisa la general
           "misiones": [_mision("propia_1")]}
    otro = {"jornadas": [{"id": "camarero", "epocas": [1929], "paga": 4}]}
    d = carpeta({"mod_z.json": mod, "mod_w.json": otro})
    assert d["errores_mods"] == []


def test_el_juego_y_sus_mods_de_serie_no_avisan_de_nada(datos_de_serie):
    ambito.reiniciar()
    sin = M.cargar_datos(con_mods=False)
    assert ficha_mod.activos() == []
    d = M.cargar_datos()
    assert d["errores_mods"] == []
    archivos = sorted(f.rsplit(".", 1)[0] for f in os.listdir(rutas.MODS) if f.endswith(".json"))
    con_id = {a: json.load(open(os.path.join(rutas.MODS, a + ".json"), encoding="utf-8")).get("info", {}).get("id") for a in archivos}
    assert [f["id"] for f in ficha_mod.activos()] == [con_id[a] or a for a in archivos]      # sin «id» en su ficha: el nombre del archivo
    assert {m["id"] for m in sin["misiones"]} <= {m["id"] for m in d["misiones"]}
    assert not any(ambito.tiene(m) for m in d["misiones"])                 # ninguna misión de serie dice dónde se ofrece
    cat = modelo.Catalogo()
    for nombre in os.listdir(rutas.MODS):
        if nombre.endswith(".json"):
            errores, avisos = modelo.comprobar(modelo.Mod.cargar(os.path.join(rutas.MODS, nombre)), cat)
            assert not [a for a in avisos if "sustituye cosas" in a or "pone también" in a or "dice Roca" in a], (nombre, avisos)


# ------------------------------------------------------------------ 182: el identificador de la ficha
def test_requiere_e_incompatible_valen_con_el_id_de_la_ficha(carpeta):
    d = carpeta({
        "base_x.json": {"info": {"nombre": "Base", "id": "autor.base"}, "misiones": [_mision("base_1")]},
        "parche.json": {"info": {"nombre": "Parche", "requiere": ["autor.base"]}, "misiones": [_mision("parche_1")]},
        "viejo.json": {"info": {"nombre": "Viejo", "requiere": ["base_x"]}, "misiones": [_mision("viejo_1")]},
        "falta.json": {"info": {"nombre": "Falta", "requiere": ["autor.nada"]}, "misiones": [_mision("falta_1")]},
        "choca.json": {"info": {"nombre": "Choca", "incompatible": ["autor.base"]}, "misiones": [_mision("choca_1")]},
        "malo.json": {"info": {"nombre": "Malo", "id": "Mal id!"}, "misiones": [_mision("malo_1")]},
    })
    ids = {m["id"] for m in d["misiones"]}
    assert {"base_1", "parche_1", "viejo_1", "malo_1"} <= ids and not {"falta_1", "choca_1"} & ids
    assert _de(d["errores_mods"], "autor.nada") and _de(d["errores_mods"], "no se lleva bien con autor.base")
    assert _de(d["errores_mods"], "«Mal id!»")
    activos = {f["archivo"]: f for f in ficha_mod.activos()}
    assert activos["base_x"]["id"] == "autor.base" and activos["malo"]["id"] == "malo" and "falta" not in activos


# ------------------------------------------------------------------ 184: lo que dice dónde vale
def test_reglas_bandas_y_misiones_con_ambito_solo_valen_alli(carpeta):
    evento = sorted(vigia.EVENTOS)[0]
    mod = {"reglas": [{"id": "regla_lucero", "mapas": [ALFA], "cuando": evento, "hacer": [{"que": "decir", "texto": "En Lucero."}]},
                      {"id": "regla_1929", "epocas": [1929], "cuando": evento, "hacer": [{"que": "decir", "texto": "En 1929."}]}],
           "bandas": [{"id": "lucerinos", "nombre": "Los Lucerinos", "mapas": [ALFA], "tipos": ["pandillero"]}],
           "misiones": [_mision("mision_lucero", mapas=[ALFA]), _mision("mision_suelta")]}
    carpeta({"mod_mundo.json": mod})
    de_serie = {r["id"] for r in reglas.reglas()}
    assert "regla_lucero" not in de_serie and "regla_1929" not in de_serie
    assert "Los Lucerinos" not in gente.nombres_bandas(gente.TODAS)
    assert ambito.situar(ALFA) is True
    assert {"regla_lucero"} <= {r["id"] for r in reglas.reglas()} and "regla_1929" not in {r["id"] for r in reglas.reglas()}
    assert de_serie - {"regla_lucero"} <= {r["id"] for r in reglas.reglas()}       # las de siempre siguen
    assert "Los Lucerinos" in gente.nombres_bandas(gente.TODAS)
    assert ambito.situar("new_calder", 1929) is True
    assert "regla_1929" in {r["id"] for r in reglas.reglas()} and "regla_lucero" not in {r["id"] for r in reglas.reglas()}
    assert "Los Lucerinos" not in gente.nombres_bandas(gente.TODAS)
    # la misión: se mira la localidad de la partida, su época y su perfil
    d = M._ULTIMOS_DEL_JUEGO
    lucero, suelta = (next(m for m in d["misiones"] if m["id"] == i) for i in ("mision_lucero", "mision_suelta"))
    en = lambda mapa, epoca=None: SimpleNamespace(mundo=SimpleNamespace(id=mapa, epoca=epoca, perfil=None), mapas={})
    assert epocas.vale_aqui(en(ALFA), lucero) and not epocas.vale_aqui(en("puerto_bravo"), lucero)
    assert epocas.vale_aqui(en("puerto_bravo"), suelta) and epocas.vale_aqui(en("new_calder", 1929), suelta)


def test_una_mision_de_un_mundo_solo_se_ofrece_en_el(robot, carpeta):
    app = robot.app
    app.datos = carpeta({"mod_mundo.json": {"misiones": [_mision("mision_lucero", mapas=[ALFA])]}})
    app.mapas = M.crear_mapas(app.datos)
    app.mundo = app.mapas["puerto_bravo"]
    p = robot.nueva_partida()
    p.t_evento = 1e9
    p.completadas = [m["id"] for m in p.datos["misiones"] if m["id"] != "mision_lucero"]
    assert "mision_lucero" not in {m["id"] for m in p.misiones_disponibles()}
    l = p.lugares["sl_estacion"]
    p.cambiar_mapa(ALFA, l.x, l.y)
    assert "mision_lucero" in {m["id"] for m in p.misiones_disponibles()}


def test_una_mision_con_ambito_y_el_mismo_id_sustituye_como_siempre(carpeta):
    d = carpeta({"mod_m.json": {"misiones": [dict(_mision("m01"), mapas=[ALFA])]}})
    assert sum(1 for m in d["misiones"] if m["id"] == "m01") == 1


# ------------------------------------------------------------------ 181: los mods de la partida guardada
def test_la_partida_guarda_sus_mods_y_avisa_si_falta_uno(robot):
    shutil.rmtree(rutas.data(menus_partidas.CARPETA), ignore_errors=True)
    app = robot.app
    p = robot.nueva_partida()
    assert MJ.escribir_ranura(p, "1")
    d = MJ.leer_ranura("1")
    assert d["mods"] == ficha_mod.activos() and d["mods"]               # los de serie, con su nombre y su versión
    assert all({"id", "archivo", "nombre", "version"} <= set(f) for f in d["mods"])
    d["mods"].append({"id": "mod_perdido", "archivo": "mod_perdido", "nombre": "El Mod Perdido", "version": "2.0"})
    MJ.cifrado.escribir_json(MJ._archivo("1"), d)
    del app.voz.registro[:]
    assert MJ.cargar(app, "1") and app.partida is not p                # se carga igual
    dicho = robot.dicho()
    assert "El Mod Perdido" in dicho and dicho.count("El Mod Perdido") == 1, dicho
    # una partida de antes, sin la lista: como siempre, sin aviso
    d.pop("mods")
    MJ.cifrado.escribir_json(MJ._archivo("2"), d)
    del app.voz.registro[:]
    antes = app.partida
    assert MJ.cargar(app, "2") and app.partida is not antes
    assert "Mod Perdido" not in robot.dicho() and "se jugó con" not in robot.dicho()


def test_faltan_por_id_o_por_archivo():
    ahora = [{"id": "autor.base", "archivo": "base_x"}, {"id": "rocaviva", "archivo": "rocaviva"}]
    guardados = [{"id": "autor.base", "archivo": "otro_nombre"}, {"id": "base_x", "archivo": "base_x"},
                 {"id": "rocaviva", "archivo": "rocaviva"}, {"id": "costa_dorada", "archivo": "costa_dorada"}]
    assert ficha_mod.faltan(guardados, ahora) == [{"id": "costa_dorada", "archivo": "costa_dorada"}]
    assert ficha_mod.faltan(None, ahora) == [] and ficha_mod.faltan([], ahora) == []


# ------------------------------------------------------------------ 182: el editor
def test_el_editor_propone_ids_con_el_prefijo_del_mod():
    mod = modelo.Mod()
    mod.info = {"nombre": "Mi Pueblo", "id": "autor.pueblo"}
    assert modelo.proponer_id(mod, "mision", []) == "autor_pueblo_mision_1"
    assert modelo.proponer_id(mod, "mision", [{"id": "autor_pueblo_mision_1"}]) == "autor_pueblo_mision_2"
    mod.info = {"nombre": "Señor Peñas"}
    assert modelo.proponer_id(mod, "arma", []) == "senor_penas_arma_1"
    mod.ruta = os.path.join("x", "mi_cosa.pbm")
    assert modelo.proponer_id(mod, "lugar", []) == "mi_cosa_lugar_1"
    sin_id = next(esq for _, _, esq in SECCIONES if esq in ESQUEMAS and not any(cp["k"] == "id" for cp in ESQUEMAS[esq]["campos"]))
    assert modelo.proponer_id(mod, sin_id, []) is None
    assert AYUDA_ID in next(cp for cp in ESQUEMAS["mision"]["campos"] if cp["k"] == "id")["ayuda"]
    info = {cp["k"]: cp for cp in ESQUEMAS["info"]["campos"]}
    assert {"id", "requiere", "incompatible", "sustituye_a_proposito"} <= set(info) and all(info[k]["ayuda"] for k in ("id", "requiere"))
    assert {"mapas", "epocas", "perfil"} <= {cp["k"] for cp in ESQUEMAS["mision"]["ambito"]}
    # lo que se escribe en la ficha vuelve igual al guardar
    crudo = {"info": {"nombre": "P", "id": "autor.p", "requiere": ["autor.base"], "sustituye_a_proposito": True},
             "misiones": [_mision("autor_p_mision_1", mapas=[ALFA], epocas=[1929])]}
    vuelta = modelo.Mod.desde_crudo(crudo).crudo()
    assert {k: vuelta["info"][k] for k in ("id", "requiere", "sustituye_a_proposito")} == {"id": "autor.p", "requiere": ["autor.base"], "sustituye_a_proposito": True}
    assert vuelta["misiones"][0]["mapas"] == [ALFA] and vuelta["misiones"][0]["epocas"] == [1929]


def test_el_comprobador_del_editor_avisa_de_lo_que_pisa(tmp_path, monkeypatch):
    monkeypatch.setattr(rutas, "MODS", str(tmp_path))
    (tmp_path / "vecino.json").write_text(json.dumps({"info": {"nombre": "El vecino", "id": "autor.vecino"},
                                                      "misiones": [_mision("comun_1")]}), encoding="utf-8")
    cat = modelo.Catalogo()
    m01 = next(x for x in cat.base["misiones"] if x["id"] == "m01")
    mod = modelo.Mod.desde_crudo({"info": {"nombre": "Mío"}, "misiones": [dict(m01), _mision("comun_1")]})
    mod.ruta = str(tmp_path / "mio.pbm")
    avisos = modelo.comprobar(mod, cat)[1]
    assert any("sustituye cosas del juego" in a and "misiones «m01»" in a for a in avisos), avisos
    assert any("El vecino pone también" in a and "misiones «comun_1»" in a for a in avisos), avisos
    mod.info = {"nombre": "Mío", "sustituye_a_proposito": True, "requiere": ["autor.vecino"]}
    avisos = modelo.comprobar(mod, cat)[1]
    assert not any("sustituye cosas del juego" in a or "pone también" in a for a in avisos), avisos


# ------------------------------------------------------------------ 183 y 184: el protagonista fijo
def _historia(prota="vera", texto="Dani entra. El señor Roca la espera."):
    return {"id": "hist_1", "titulo": "Historia", "lugar": "bar_gaviota", "protagonista": prota,
            "reparto": [{"rol": "vera", "nombre": "Vera", "apellido": "Luz", "genero": "m"}],
            "pasos": [{"tipo": "dialogo", "lineas": [["vera", texto]]}]}


def test_un_protagonista_fijo_no_toma_el_nombre_ni_la_voz_del_de_serie():
    e = reparto.Escena(_historia())
    assert e.texto("Hola, Dani.") == "Hola, Vera." and e.quien("protagonista") == "Vera"
    rep = {"protagonista": {"dani_h": "voz_de_dani", "dani_m": "voz_de_dani_m"}, "personajes": {}}
    pj = SimpleNamespace(voz="dani", genero="h")
    assert vozgen._voz_de_frase(rep, pj, "protagonista", e) is None              # sin voz propia: ninguna, nunca la de Dani
    assert vozgen._voz_de_frase(rep, pj, vozgen.PROTA, e) is None
    narrada = reparto.Escena(_historia(prota="narrador"))
    assert vozgen._voz_de_frase(rep, pj, vozgen.PROTA, narrada) is None
    jugador = reparto.Escena(_historia(prota="jugador"))
    assert vozgen._voz_de_frase(rep, pj, "protagonista", jugador) == "voz_de_dani"     # el jugador sigue con la suya
    con_voz = _historia()
    con_voz["reparto"][0]["voz"] = "cris"
    assert vozgen._voz_de_frase(rep | {"protagonista": {"cris_m": "voz_de_cris"}}, pj, "protagonista", reparto.Escena(con_voz)) == "voz_de_cris"


def test_el_comprobador_avisa_de_dani_roca_con_un_protagonista_propio():
    avisos = reparto.problemas(_historia())[1]
    assert any("dice Roca" in a and "«vera»" in a for a in avisos), avisos
    for bien in ("Soy {nombre} {apellido}.", "Dani Roca nunca llega tarde, dice Dani."):          # esto el juego lo cambia por Vera
        assert not any("dice Roca" in a for a in reparto.problemas(_historia(texto=bien))[1])
    assert not any("dice Roca" in a for a in reparto.problemas(_historia(prota="jugador"))[1])


def test_la_lista_de_choques_dice_las_primeras_y_cuantas_mas():
    ch = choques_mods.Choques()
    ch.juego({"misiones": [{"id": f"m{n}"} for n in range(12)], "capitulos": {}, "mapas": []})
    ch.empezar("grande.json", {}, "grande")
    for n in range(12):
        ch.anotar("misiones", f"m{n}")
    frases = ch.frases()
    assert len(frases) == 1 and "y 4 más" in frases[0] and "misiones «m7»" in frases[0] and "misiones «m8»" not in frases[0]
