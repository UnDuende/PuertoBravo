"""Las palabras sueltas en minúscula de los datos que se leen («2 jabalíes en 3 días», «40 kilos de pino», «cóctel|cócteles»)
se traducen y salen para traducir, aunque parezcan un identificador; los identificadores de verdad, no."""
import os
import sys

from juego import i18n

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas", "i18n"))
import extraer                                                      # noqa: E402


def test_los_campos_que_son_texto_se_traducen_aunque_sean_una_palabra():
    for clave, valor in (("plural", "conejos"), ("madera", "pino"), ("unidad", "copa"), ("unidades", "sacos"), ("corto", "bloque"), ("antecedente", "hurto")):
        assert not i18n.es_identificador(valor, clave), clave
    assert i18n.es_identificador("conejo", "id") and i18n.es_identificador("pino", "especie")


def test_salen_para_traducir_los_plurales_las_maderas_y_las_unidades():
    textos = extraer.de_los_datos()
    for t in ("jabalíes", "conejos", "perdices", "pinos", "pino", "vacas", "cóctel|cócteles", "copa", "sacos", "chalé", "receptación"):
        assert t in textos, t
    assert "{que}" not in textos and "domino_venganza" not in textos and "#ffffff" not in textos
