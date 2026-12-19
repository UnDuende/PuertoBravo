"""Pesca: una localidad con «peces_solo_locales» no deja que se cuelen los peces globales ni los de otros mapas."""
import json

from juego import mundo as M, rutas
from juego.extras import peces_de
from editor import esquema


def _nombres(peces):
    return [p["nombre"] for p in peces]


def test_peces_solo_locales_filtra_globales_y_otros_mapas():
    peces = [
        {"nombre": "global de mar", "aguas": ["mar"], "peso": 10},
        {"nombre": "local de mar", "aguas": ["mar"], "mapas": ["bahia_cuervo"], "peso": 10},
        {"nombre": "local de rio", "aguas": ["rio"], "mapas": ["bahia_cuervo"], "peso": 10},
        {"nombre": "de valle_niebla", "aguas": ["mar"], "mapas": ["valle_niebla"], "peso": 10},
        {"nombre": "excluido a proposito", "aguas": ["mar"], "mapas": ["bahia_cuervo"], "mapas_excluidas": ["bahia_cuervo"], "peso": 10},
    ]
    # Sin solo_locales, como antes: globales y locales; fuera los de otros mapas y los excluidos.
    assert _nombres(peces_de(peces, "mar", "bahia_cuervo")) == ["global de mar", "local de mar"]
    # Con solo_locales, solo los peces que tienen esta localidad en «mapas».
    assert _nombres(peces_de(peces, "mar", "bahia_cuervo", solo_locales=True)) == ["local de mar"]
    assert _nombres(peces_de(peces, "rio", "bahia_cuervo", solo_locales=True)) == ["local de rio"]
    # Si no hay pez local de ese agua, pica el pescado local que haya (nunca un global).
    assert set(_nombres(peces_de(peces, "lago", "bahia_cuervo", solo_locales=True))) == {"local de mar", "local de rio"}
    # Si la localidad no tiene ningún pez local, no se cuelan los globales.
    assert peces_de(peces, "mar", "otra", solo_locales=True) == []


def test_mapa_excluido_sin_solo_locales_tampoco_pica():
    peces = [
        {"nombre": "de serie", "aguas": ["mar"], "peso": 10},
        {"nombre": "vetado aqui", "aguas": ["mar"], "mapas_excluidas": ["villaseca"], "peso": 10},
    ]
    assert _nombres(peces_de(peces, "mar", "villaseca")) == ["de serie"]
    assert set(_nombres(peces_de(peces, "mar", "puerto_bravo"))) == {"de serie", "vetado aqui"}
    # El respaldo antiguo (si no queda ninguno, todos) sigue valiendo si no hay ninguno excluido ni filtrado.
    assert _nombres(peces_de([{"nombre": "un paiche", "aguas": ["rio"], "mapas": ["selva"]}], "rio", "fuentefria")) == ["un paiche"]


def test_el_editor_ofrece_los_campos_nuevos():
    mapa = {c["k"] for c in esquema.ESQUEMAS["mapa"]["campos"]}
    pez = {c["k"] for c in esquema.ESQUEMAS["pez"]["campos"]}
    assert "peces_solo_locales" in mapa and "mapas_excluidas" in pez



def test_un_pez_de_un_mod_con_el_mismo_nombre_sustituye_al_de_serie(tmp_path, monkeypatch):
    """Un mod que trae un pez con el nombre de uno de serie lo cambia, no lo repite (mundo.cargar_datos)."""
    serie = M.cargar_datos(con_mods=False, traducir=False)["peces"]
    uno = serie[0]
    nuevo = dict(uno, valor=int(uno.get("valor", 0)) + 77, mapas=["bahia_cuervo"])
    mod = {"info": {"nombre": "Peces de prueba", "version": "1.0"}, "peces": [nuevo, {"nombre": "un pez inventado", "valor": 9, "peso": 1}]}
    (tmp_path / "peces_prueba.json").write_text(json.dumps(mod, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(rutas, "MODS", str(tmp_path))
    try:
        d = M.cargar_datos(traducir=False)
        assert not [e for e in d["errores_mods"] if "peces_prueba" in e], d["errores_mods"]
        mismos = [p for p in d["peces"] if p["nombre"] == uno["nombre"]]
        assert len(mismos) == 1 and mismos[0]["valor"] == nuevo["valor"] and mismos[0]["mapas"] == ["bahia_cuervo"]
        assert len(d["peces"]) == len(serie) + 1 and d["peces"][-1]["nombre"] == "un pez inventado"
    finally:
        monkeypatch.undo()
        M.cargar_datos()
