"""Pesca: una localidad con «peces_solo_locales» no deja que se cuelen los peces globales ni los de otros mapas."""
from juego.extras import peces_de
from editor import esquema


def _nombres(peces):
    return [p["nombre"] for p in peces]


def test_peces_solo_locales_filtra_globales_y_otros_mapas():
    peces = [
        {"nombre": "global de mar", "aguas": ["mar"], "peso": 10},
        {"nombre": "local de mar", "aguas": ["mar"], "mapas": ["shanghai"], "peso": 10},
        {"nombre": "local de rio", "aguas": ["rio"], "mapas": ["shanghai"], "peso": 10},
        {"nombre": "de chengdu", "aguas": ["mar"], "mapas": ["chengdu"], "peso": 10},
        {"nombre": "excluido a proposito", "aguas": ["mar"], "mapas": ["shanghai"], "mapas_excluidas": ["shanghai"], "peso": 10},
    ]
    # Sin solo_locales, como antes: globales y locales; fuera los de otros mapas y los excluidos.
    assert _nombres(peces_de(peces, "mar", "shanghai")) == ["global de mar", "local de mar"]
    # Con solo_locales, solo los peces que tienen esta localidad en «mapas».
    assert _nombres(peces_de(peces, "mar", "shanghai", solo_locales=True)) == ["local de mar"]
    assert _nombres(peces_de(peces, "rio", "shanghai", solo_locales=True)) == ["local de rio"]
    # Si no hay pez local de ese agua, pica el pescado local que haya (nunca un global).
    assert set(_nombres(peces_de(peces, "lago", "shanghai", solo_locales=True))) == {"local de mar", "local de rio"}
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