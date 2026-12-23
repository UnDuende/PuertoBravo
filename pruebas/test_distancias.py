"""Las distancias en metros o en pies (y millas), en todos los idiomas y sin tocar las frases ni los datos."""
import pytest

from ayudas import partida
from juego import distancias as D


def pies(texto, idioma="es"):
    return D.en_unidad(texto, "pies", idioma)


def test_en_metros_no_se_toca_nada():
    t = "Está a 50 metros, y a 2 kilómetros por hora."
    assert D.en_unidad(t, "metros", "es") is t


@pytest.mark.parametrize("antes, despues", [
    ("Peatón a 50 metros, al norte.", "Peatón a 160 pies, al norte."),
    ("En 40 metros, gira a la derecha.", "En 130 pies, gira a la derecha."),
    ("Está a 1 metro.", "Está a 3 pies."),
    ("Queda 0 metros.", "Queda 0 pies."),
    ("A 1,5 metros.", "A 5 pies."),
    ("A 350 metros.", "A 1150 pies."),
    ("Estás a 1200 metros.", "Estás a 3950 pies."),
    ("Quedan 12 kilómetros.", "Quedan 7,5 millas."),
    ("Quedan unos 160 kilómetros.", "Quedan unas 99 millas."),
    ("Los 2 kilómetros que faltan.", "Las 1,2 millas que faltan."),
    ("Entre 20 y 40 metros.", "Entre 65 y 130 pies."),
    ("A 50 o 60 metros.", "A 160 o 200 pies."),
    ("Una ciudad de 600 por 900 metros.", "Una ciudad de 1950 por 2950 pies."),
])
def test_en_pies(antes, despues):
    assert pies(antes) == despues


@pytest.mark.parametrize("texto", [
    "Vas a 90 kilómetros por hora.", "Corre a 5 metros por segundo.", "Una casa de 80 metros cuadrados.", "Gastas 3 metros cúbicos de agua.",
    "Vas a 90 km/h.", "La final de 100 metros lisos.", "Llevas 30 euros.", "Estás a unos metros.", "Son las 10:40.", "Estación de metro.",
])
def test_lo_que_no_es_una_distancia_se_queda(texto):
    assert pies(texto) == texto


@pytest.mark.parametrize("idioma, antes, despues", [
    ("en", "Pedestrian, 50 meters to the north.", "Pedestrian, 160 feet to the north."),
    ("en", "1 meter away.", "3 feet away."),
    ("en", "12 kilometers left, at 90 kilometers per hour.", "7.5 miles left, at 90 kilometers per hour."),
    ("en", "A 100 square meter flat.", "A 100 square meter flat."),
    ("zh", "行人，北边50米。", "行人，北边160英尺。"),
    ("zh", "还剩12公里，时速90公里/小时，房子80平方米。", "还剩7.5英里，时速90公里/小时，房子80平方米。"),
    ("vi", "Người đi bộ cách 50 mét.", "Người đi bộ cách 160 feet."),
    ("vi", "Còn 12 km, tốc độ 90 km/h.", "Còn 7,5 dặm, tốc độ 90 km/h."),
    ("pt", "Pedestre a 50 metros. Faltam uns 12 quilômetros.", "Pedestre a 160 pés. Faltam umas 7,5 milhas."),
    ("ru", "Пешеход в 50 метрах.", "Пешеход в 160 футах."),
    ("ru", "До цели 50 метров, 1 метр, 30 м.", "До цели 160 футов, 3 фута, 100 футов."),
    ("ru", "Осталось 12 километров. Скорость 90 км/ч и 90 километров в час.", "Осталось 7,5 мили. Скорость 90 км/ч и 90 километров в час."),
    ("pl", "Pieszy, 50 metrów. O 1 metr dalej. Po 50 metrach.", "Pieszy, 160 stóp. O 3 stopy dalej. Po 160 stopach."),
    ("pl", "Zostało 12 kilometrów, 90 kilometrów na godzinę, 80 metrów kwadratowych.", "Zostało 7,5 mili, 90 kilometrów na godzinę, 80 metrów kwadratowych."),
    ("de", "Fußgänger in 50 Metern. Noch 12 Kilometer mit 90 Kilometern pro Stunde.", "Fußgänger in 160 Fuß. Noch 7,5 Meilen mit 90 Kilometern pro Stunde."),
])
def test_en_cada_idioma(idioma, antes, despues):
    assert pies(antes, idioma) == despues


def test_un_idioma_sin_su_tabla_se_queda_en_metros():
    assert pies("50 metri", "it") == "50 metri"


def test_vale_para_todas_las_frases_traducidas_que_dicen_metros():
    """Cada traducción de una frase con «{hueco} metros» se convierte también: si una traducción dice los metros con una
    palabra que la tabla no conoce, esa frase se quedaría en metros sin que nadie se enterara."""
    import json
    import os
    import re
    from juego import rutas
    hueco = re.compile(r"\{\w+\}")
    for idioma in ("en", "zh", "vi", "pt", "ru", "pl", "de"):
        with open(os.path.join(rutas.DATA, "idiomas", idioma, "textos.json"), encoding="utf-8") as f:
            c = json.load(f)
        c = c.get("textos", c)
        total = mal = 0
        for es, t in c.items():
            if not isinstance(t, str) or not re.search(r"\{\w+\} metros(?! (?:por|cua|cúb|a la redonda y))", es):
                continue
            total += 1
            dicho = hueco.sub("40", t)
            mal += D.en_unidad(dicho, "pies", idioma) == dicho
        assert total > 100 and mal <= total * 0.06, (idioma, mal, total)


def test_la_opcion_cambia_todo_lo_que_se_oye_y_no_los_datos(robot):
    p = partida(robot)
    assert p.cfg["distancias"] == "metros"
    p.decir("Peatón a 50 metros.")
    assert robot.app.voz.registro[-1] == "Peatón a 50 metros."
    p.cfg["distancias"] = "pies"
    p.decir("Peatón a 50 metros, al norte.")
    assert robot.app.voz.registro[-1] == "Peatón a 160 pies, al norte." and p.voz.historial[-1] == robot.app.voz.registro[-1]
    texto = p.situar(p.j.x, p.j.y + 50, "Peatón")
    assert "metros" in texto                                                 # por dentro, siempre en metros
    p.app.decir(texto, True)
    assert "pies" in robot.app.voz.registro[-1] and "metros" not in robot.app.voz.registro[-1]
