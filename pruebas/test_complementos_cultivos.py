"""Comprueba los cultivos, hortalizas, frutales y recetas de obrador añadidos en trabajos_mundo.json."""
import json
import os
from pathlib import Path

os.environ.setdefault("PUERTOBRAVO_IDIOMA", "es")
os.environ.setdefault("PUERTOBRAVO_SIN_PAUSA", "1")

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data" / "datos" / "trabajos_mundo.json"


def _cargar():
    with open(DATOS, encoding="utf-8") as f:
        return json.load(f)


def test_nuevos_cultivos_hortalizas_frutales_presentes():
    d = _cargar()
    ids_cultivos = {x["id"] for x in d["cultivos"]}
    ids_hortalizas = {x["id"] for x in d["hortalizas"]}
    ids_frutales = {x["id"] for x in d["frutales"]}
    ids_recetas = {x["id"] for x in d["recetas_obrador"]}

    assert {"arroz", "sandia", "azafran"}.issubset(ids_cultivos)
    assert {
        "repollo", "remolacha", "nabo", "champinon",
        "oregano", "albahaca", "perejil", "comino", "cilantro",
    }.issubset(ids_hortalizas)
    assert {"caqui", "nispero", "avellano", "algarrobo", "laurel"}.issubset(ids_frutales)
    assert {
        "vinagre_vino", "fruta_seca", "sirope_fruta", "pimientos_asados",
        "conserva_verduras", "verdura_congelada", "encurtidos", "biogas",
    }.issubset(ids_recetas)


def test_ids_sin_duplicados_y_campos_validos():
    d = _cargar()
    for seccion in ("cultivos", "hortalizas", "frutales", "recetas_obrador"):
        ids = [x["id"] for x in d[seccion]]
        assert len(ids) == len(set(ids)), f"IDs duplicados en {seccion}"
    for r in d["recetas_obrador"]:
        assert r["kg"] > 0
        assert r["sale"] > 0
        assert r["precio"] > 0
        if r.get("sonido"):
            assert r["sonido"] == "obrador_prensa"
