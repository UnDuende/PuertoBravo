"""El Comprobar del editor mira las misiones que se exigen en círculo y los requisitos que no existen (PR 292)."""
import glob
import os

import pytest

from editor import modelo
from juego import rutas

pytestmark = pytest.mark.unit


@pytest.fixture(scope="module")
def cat():
    return modelo.Catalogo()


def _mision(ident, **mas):
    return dict({"id": ident, "titulo": ident, "capitulo": 1, "contacto": "Nadie", "lugar": "hospital", "resumen": "x",
                 "pasos": [{"tipo": "dialogo", "lineas": [["Narrador", "Hola."]]}], "recompensa": {"dinero": 1}}, **mas)


def _avisos(cat, *misiones):
    mod = modelo.Mod.desde_crudo({"info": {"nombre": "Prueba"}, "misiones": list(misiones)})
    errores, avisos = modelo.comprobar(mod, cat)
    return [t for t in errores + avisos if "círculo" in t or "nunca" in t or "no existe" in t or "decisión" in t]


def test_circulo_de_dos(cat):
    a = _avisos(cat, _mision("za", requiere=["zb"]), _mision("zb", requiere=["za"]))
    assert len(a) == 1 and "«za» pide «zb»" in a[0] and "«zb» pide «za»" in a[0]


def test_la_que_cuelga_de_un_circulo_tambien_se_dice(cat):
    a = _avisos(cat, _mision("za", requiere=["zb"]), _mision("zb", requiere=["za"]), _mision("zc", requiere=["za"]))
    assert len(a) == 2 and any("«zc»" in t for t in a)


def test_circulo_con_una_mision_del_juego(cat):
    """El mod cambia m01 para que pida una suya, que pide m01: el círculo pasa por el juego de serie."""
    m01 = next(m for m in cat.base["misiones"] if m["id"] == "m01")
    a = _avisos(cat, dict(m01, requiere=["za"]), _mision("za", requiere=["m01"]))
    assert any("círculo" in t and "m01" in t for t in a)


def test_una_de_varias_no_es_circulo_si_hay_otra_salida(cat):
    assert not _avisos(cat, _mision("za", requiere_alguna="zb m01"), _mision("zb", requiere=["za"]))
    assert any("círculo" in t for t in _avisos(cat, _mision("za", requiere_alguna="zb"), _mision("zb", requiere=["za"])))


def test_requisito_que_no_existe(cat):
    assert any("fantasma" in t for t in _avisos(cat, _mision("za", requiere=["fantasma"])))
    assert any("fantasma" in t for t in _avisos(cat, _mision("za", requiere_alguna="m01 fantasma")))
    # y no se repite como círculo
    assert not any("círculo" in t for t in _avisos(cat, _mision("za", requiere=["fantasma"])))


def test_decision_que_no_toma_nadie(cat):
    assert any("no_la_toma_nadie" in t for t in _avisos(cat, _mision("za", si_clave="no_la_toma_nadie")))


def test_lo_que_viene_con_el_juego_no_da_avisos(cat):
    for ruta in glob.glob(os.path.join(rutas.MODS, "*.json")):
        errores, avisos = modelo.comprobar(modelo.Mod.cargar(ruta), cat)
        assert not [t for t in errores + avisos if "círculo" in t or "decisión" in t or "una de estas" in t], ruta
