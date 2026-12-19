"""Comprueba la incorporación de alcornoque, nogal y castaño en especies_bosque (evolucion.json)."""
import json
import os
from pathlib import Path

os.environ.setdefault("PUERTOBRAVO_IDIOMA", "es")
os.environ.setdefault("PUERTOBRAVO_SIN_PAUSA", "1")

RAIZ = Path(__file__).resolve().parent.parent
EV = RAIZ / "data" / "datos" / "evolucion.json"


def test_alcornoque_nogal_castano_presentes():
    with open(EV, encoding="utf-8") as f:
        d = json.load(f)
    especies = d["especies_bosque"]
    ids = [x["id"] for x in especies]
    assert len(ids) == len(set(ids))
    assert {"alcornoque", "nogal", "castano"}.issubset(set(ids))
    por_id = {x["id"]: x for x in especies}
    assert por_id["nogal"]["madera"] == "nogal"
    for k in ("alcornoque", "nogal", "castano"):
        e = por_id[k]
        assert e["precio_planton"] > 0 and e["dias"] > 0 and e["madera_kg"] > 0
        assert e["sonido"] == "tierra_pala"
