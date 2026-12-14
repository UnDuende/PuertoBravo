"""Los nombres femeninos de los datos (nombre_f) se traducen como los masculinos (issue 195, PR 196).

Los oficios jugados, los papeles del juicio, los rangos de la banda o las etapas de la familia tienen un «nombre» y un
«nombre_f» que suelen ser una palabra en minúscula, como un identificador. El extractor tiene que recogerlos los dos para
que lleguen a los catálogos, y el juego no puede tomar nombre_f por un identificador al traducir los datos.
"""
import os
import sys

from juego import i18n

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas", "i18n"))
import extraer                                                          # noqa: E402

NOMBRES = ("médico", "médica", "abogado", "periodista", "fotógrafo", "cartero", "cartera", "guía", "guardacostas",
           "carterista", "secuestrador", "secuestradora", "falsificador", "falsificadora", "chantajista", "tahúr",
           "contrabandista", "perista", "fiscal", "juez", "jueza", "novata", "niña", "adulta")


def test_el_extractor_recoge_el_nombre_y_el_nombre_femenino():
    r = extraer.de_los_datos()
    faltan = [n for n in NOMBRES if n not in r]
    assert not faltan, faltan
    assert any(x.endswith("evolucion.json") for x in r["médica"])
    assert any(x.endswith("vida_civica.json") for x in r["jueza"])


def test_nombre_f_no_es_un_identificador_y_se_traduce(monkeypatch):
    assert i18n.es_identificador("cartera", "nombre_f") is False
    assert i18n.es_identificador("cartera", "otra_clave") is True
    monkeypatch.setitem(i18n._estado, "idioma", "en")
    monkeypatch.setitem(i18n._estado, "textos", {"cartero": "postman", "cartera": "postwoman"})
    datos = {"oficios_jugados": [{"id": "cartero", "nombre": "cartero", "nombre_f": "cartera"}]}
    i18n.traducir_datos(datos)
    assert datos["oficios_jugados"][0] == {"id": "cartero", "nombre": "postman", "nombre_f": "postwoman"}
