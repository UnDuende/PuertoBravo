"""Cómo se dicen las distancias: en metros, como siempre, o en pies y millas (Opciones, Orientación y avisos, «Distancias»).

Por dentro todo va en metros: los mapas, los datos, los mods y las frases, también las traducidas. Lo que se va a decir pasa
por en_unidad() justo antes de decirse (voz.py), que cambia ahí cada cantidad seguida de metros o de kilómetros, en el
idioma del juego. Así vale para todas las frases sin tener que cambiar ni una, igual que el dinero (formato.en_moneda).

Los metros pasan a pies y los kilómetros a millas, redondeados como los diría una persona. No se tocan las velocidades, las
superficies, los volúmenes ni los números escritos con letras («a dos metros»). Cada idioma tiene en _IDIOMAS cómo dice los
metros y los kilómetros, lo que va detrás cuando no es una distancia, y cómo se dicen los pies y las millas; un idioma que
no esté se queda en metros."""
import re

from . import i18n
from .i18n import tr

PIES_METRO = 3.28084
MILLAS_KM = 0.621371

_NUM = r"\d{1,3}(?:[.,\u00a0\u202f]\d{3})+(?!\d)|\d+(?:[.,]\d+)?"


def _dos(uno, varios):
    return lambda n, texto, palabra, original: uno if n == 1 else varios


def _ingles(uno, varios):
    # «a 50 meter dive»: delante de otro nombre, el inglés deja la unidad en singular
    return lambda n, texto, palabra, original: uno if n == 1 or (original != 1 and not palabra.endswith("s") and palabra != "km") else varios


def _eslavo(uno, pocos, muchos, decimal, casos, uno_oblicuo=()):
    """Ruso y polaco: la forma según el número, o según el caso en que venía la palabra (casos: {terminación: forma})."""
    def f(n, texto, palabra, original):
        for fin, forma in casos.items():
            if palabra.endswith(fin):
                return forma
        if n != int(n):
            return decimal
        n = int(n)
        if n == 1 or (uno_oblicuo and n % 10 == 1 and n % 100 != 11):
            return uno
        return pocos if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else muchos
    return f


# Por idioma: «m» y «km», las palabras que los dicen; «no», lo que va detrás cuando no es una distancia; «entre», la palabra
# de «entre 20 y 40 metros» con su «y»; «hasta», lo que une dos números de la misma distancia («de 20 a 40 metros»);
# «medio», lo que puede ir entre el número y la palabra; «pie» y «milla», cómo se dicen; «coma», la de los decimales; «genero», lo que cambia delante, porque milla no es masculino.
_IDIOMAS = {
    "es": {"m": r"metros?\b", "km": r"(?:kilómetros?|km)\b", "no": r"/|por (?:hora|segundo|minuto|cada)|cuadrad|cúbic|lisos|vallas", "entre": ("entre", "y"), "hasta": "a|o|u|por",
           "pie": _dos("pie", "pies"), "milla": _dos("milla", "millas"), "coma": ",",
           "genero": {"unos": "unas", "los": "las", "esos": "esas", "estos": "estas", "otros": "otras"}},
    "en": {"m": r"met(?:er|re)s?\b", "km": r"(?:kilomet(?:er|re)s?|km)\b", "no": r"/|per |an hour|a second|squared|cubed", "entre": ("between", "and"), "medio": r"(?:more|fewer|less) ", "hasta": "to|or|by",
           "pie": _ingles("foot", "feet"), "milla": _ingles("mile", "miles"), "coma": "."},
    "zh": {"m": r"米(?![饭粉线酒黄])", "km": "公里", "no": r"/|每", "entre": ("在", "和"), "hasta": "到|至|或|乘|×", "antes_no": r"(?<!时速)(?<!时速为)(?<!时速约)",
           "pie": _dos("英尺", "英尺"), "milla": _dos("英里", "英里"), "coma": "."},
    "vi": {"m": r"(?:mét|m)\b", "km": r"(?:ki-lô-mét|ki lô mét|kilômét|cây số|km)\b", "no": r"/|(?:một |mỗi |trên |trong )?(?:giờ|giây)|vuông|khối", "entre": ("giữa", "và"), "hasta": "đến|tới|hoặc|hay|nhân",
           "pie": _dos("feet", "feet"), "milla": _dos("dặm", "dặm"), "coma": ","},
    "pt": {"m": r"metros?\b", "km": r"(?:quil[ôó]metros?|km)\b", "no": r"/|por (?:hora|segundo|minuto|cada)|quadrad|cúbic|rasos", "entre": ("entre", "e"), "hasta": "a|ou|por",
           "pie": _dos("pé", "pés"), "milla": _dos("milha", "milhas"), "coma": ",",
           "genero": {"uns": "umas", "os": "as", "dos": "das", "nos": "nas", "aos": "às"}},
    "ru": {"m": r"(?:метр(?:а|ов|ах|ами|ам|е)?|м)\b", "km": r"(?:километр(?:а|ов|ах|ами|ам|е)?|км)\b", "no": r"/|в (?:час|секунду|минуту)|квадрат|кубич", "entre": ("между", "и"), "hasta": "до|или|на",
           "pie": _eslavo("фут", "фута", "футов", "фута", {"ах": "футах", "ами": "футами", "ам": "футам"}, True),
           "milla": _eslavo("миля", "мили", "миль", "мили", {"ах": "милях", "ами": "милями", "ам": "милям"}, True), "coma": ","},
    "pl": {"m": r"(?:metr(?:y|ów|ach|ami|om|a|ze|em)?|m)\b", "km": r"(?:kilometr(?:y|ów|ach|ami|om|a|ze|em)?|km)\b", "no": r"/|na (?:godzinę|sekundę|minutę)|kwadrat|sześcien", "entre": ("między", "a"),
           "hasta": "do|lub|albo|na", "pie": _eslavo("stopa", "stopy", "stóp", "stopy", {"ach": "stopach", "ami": "stopami", "om": "stopom"}),
           "milla": _eslavo("mila", "mile", "mil", "mili", {"ach": "milach", "ami": "milami", "om": "milom"}), "coma": ","},
    "de": {"m": r"Metern?\b", "km": r"(?:Kilometern?|km)\b", "no": r"/|pro (?:Stunde|Sekunde|Minute)|hoch zwei", "entre": ("zwischen", "und"), "hasta": "bis|oder|mal|zu|auf",
           "pie": _dos("Fuß", "Fuß"), "milla": _dos("Meile", "Meilen"), "coma": ","},
}
_PATRONES = {}


def _patron(idioma):
    if idioma not in _PATRONES:
        t = _IDIOMAS[idioma]
        previa = "|".join(sorted(t.get("genero", {}), key=len, reverse=True))
        entre, y = t["entre"]
        blanco = r"\s*" if idioma == "zh" else r"\s+"
        _PATRONES[idioma] = re.compile(
            (rf"(?:\b(?P<previa>{previa})(?P<hueco>\s+))?" if previa else "") + r"(?<![\d.,:])" + t.get("antes_no", "")
            + rf"(?:(?P<uno>{_NUM})(?P<une>{blanco}(?:{t['hasta']}){blanco}|\s?[-–]\s?|{blanco}{y}{blanco}))?"
            + rf"(?P<n>{_NUM})(?P<sep>[\s\u00a0-]*(?:{t.get("medio", "(?!)")})?)(?:(?P<m>{t['m']})|(?P<km>{t['km']}))(?!\s*(?:{t['no']}))", re.I)
    return _PATRONES[idioma]


def _numero(texto):
    """El número de una frase: con separador de miles si lleva tres cifras justas detrás, y si no, con decimales."""
    if re.fullmatch(r"\d{1,3}(?:[.,\u00a0\u202f]\d{3})+", texto):
        return float(re.sub(r"\D", "", texto))
    return float(texto.replace(",", "."))


def pies(metros):
    """Los pies de una distancia, redondeados como los diría una persona."""
    n = metros * PIES_METRO
    paso = 1 if n < 12 else 5 if n < 100 else 10 if n < 1000 else 50
    return max(1, int(round(n / paso)) * paso) if metros > 0 else 0


def millas(km):
    n = km * MILLAS_KM
    if n >= 10:
        return int(round(n))
    n = round(n, 1)
    return max(0.1, n) if km > 0 else 0


def _cifra(n, coma):
    return str(int(n)) if n == int(n) else ("%.1f" % n).replace(".", coma)


def en_unidad(texto, unidad, idioma=None):
    """Lo que se va a decir, con las distancias en la unidad elegida. En metros, el mismo texto."""
    if unidad != "pies" or not texto or not any("0" <= c <= "9" for c in texto):
        return texto
    idioma = idioma or i18n.actual()
    t = _IDIOMAS.get(idioma)
    if t is None:
        return texto

    def cambia(r):
        es_m = r.group("m") is not None
        pasa = pies if es_m else millas
        uno, une, original = r.group("uno"), r.group("une") or "", _numero(r.group("n"))
        antes = ""
        if uno is not None:
            seguidos = une.strip().lower() != t["entre"][1] or texto[:r.start("uno")].rstrip().lower().endswith(t["entre"][0])
            antes = (_cifra(pasa(_numero(uno)), t["coma"]) if seguidos else uno) + une      # «entre 20 y 40»; en «llevas 2 y 40 metros», solo lo último
        n = pasa(original)
        dicho = _cifra(n, t["coma"])
        previa = r.groupdict().get("previa") or ""
        if previa:
            otra = previa if es_m else t["genero"][previa.lower()]
            previa = (otra.capitalize() if previa[:1].isupper() else otra) + r.group("hueco")
        palabra = t["pie" if es_m else "milla"](n, dicho, (r.group("m") or r.group("km")).lower(), original)
        return previa + antes + dicho + r.group("sep") + palabra
    return _patron(idioma).sub(cambia, texto)


def opciones(si_no, lista_p, D):
    return [lista_p("distancias", tr("Distancias"),
                    {"metros": tr("en metros y kilómetros"), "pies": tr("en pies y millas")},
                    tr("En qué se dicen las distancias en todo el juego: el radar, el GPS, los avisos, los mapas, las carreteras y los menús. En metros y kilómetros es lo de serie. "
                       "Con pies y millas, lo que está a 50 metros se dice a 160 pies, redondeado, y lo que está a 12 kilómetros, a 7,5 millas. Solo cambia cómo se dice: "
                       "el juego mide igual, y las velocidades siguen en kilómetros por hora. Vale en todos los idiomas del juego. Cámbialo con las flechas izquierda y derecha."))]
