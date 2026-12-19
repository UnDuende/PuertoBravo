"""Esquema del editor para las criptas del cementerio (criptas.py; museos.json: criptas y sitios_cripta): los números y las
frases, y cada cripta con lo que cuesta bajar, sus riesgos y las piezas que pueden salir (objetos de la mochila)."""
from juego.i18n import tr
from juego import criptas


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "dano_min": (tr("Daño mínimo de un derrumbe"), tr("Puntos de salud."), 0, 200),
    "dano_max": (tr("Daño máximo de un derrumbe"), tr("Puntos de salud."), 0, 200),
    "despacio_horas": (tr("Horas de más si avanzas despacio"), "", 0, 24),
    "despacio_derrumbe": (tr("Lo que queda de la probabilidad de derrumbe si avanzas despacio"), tr("0,5 la deja en la mitad."), 0, 1),
    "noche_vigilante": (tr("Lo que queda de la probabilidad de que te pille el vigilante de noche"), tr("Con el cementerio cerrado hay menos vigilancia."), 0, 1),
    "delito_puntos": (tr("Puntos de búsqueda del expolio de tumbas"), "", 0.1, 50),
    "prestigio_pillado": (tr("Prestigio que pierdes si te pillan"), "", 0, 100),
    "venta_pillado_pct": (tr("Probabilidad de que el prestamista hable al venderle una pieza, por ciento"), "", 0, 100),
    "donar_prestigio": (tr("Prestigio que ganas por cada pieza entregada al museo"), "", 0, 100),
    "donar_fama": (tr("Fama que gana el museo por cada pieza"), "", 0, 100),
    "seg_paso": (tr("Segundos entre los momentos de la bajada"), "", 1, 30),
}
_FRASES = {
    "frases_hoy": (tr("Ya has bajado hoy"), ""),
    "frases_bajada": (tr("La bajada"), ""),
    "frases_oscuridad": (tr("Abajo, a oscuras"), ""),
    "frases_como": (tr("La pregunta de cómo avanzas"), ""),
    "frases_despacio": (tr("Avanzar despacio"), ""),
    "frases_deprisa": (tr("Ir deprisa"), ""),
    "frases_hallazgo": (tr("Encontrar una pieza"), "{pieza}"),
    "frases_mochila_llena": (tr("La pieza no cabe en la mochila"), "{pieza}"),
    "frases_vacio": (tr("No encontrar nada"), ""),
    "frases_derrumbe": (tr("Un derrumbe"), "{dano}"),
    "frases_salida": (tr("La salida"), ""),
    "frases_vigilante": (tr("Te pilla el vigilante"), "{piezas}"),
    "frases_perista": (tr("El prestamista habla"), ""),
    "frases_donar": (tr("Entregar las piezas al museo"), "{piezas}"),
    "frases_fin": (tr("Lo último que se dice, con una pieza"), "{pieza}"),
    "frases_fin_nada": (tr("Lo último que se dice, sin nada"), ""),
}
_SONIDOS = {
    "bucles": (tr("Sonidos de fondo abajo"), tr("Uno por línea: el nombre del sonido, que suena en bucle mientras dura la bajada.")),
    "sonidos": (tr("Sonidos de la oscuridad"), tr("Uno por línea: se elige uno al azar al llegar abajo.")),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in criptas.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in criptas.AJ._l:
        if k in _SONIDOS:
            e, ayuda = _SONIDOS[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Números")))
            continue
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_criptas": {"titulo": tr("Las criptas: números y frases"), "campos": _campos()},
    "sitio_cripta": {"titulo": tr("Cripta"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo, como va en mitad de una frase: la cripta de la capilla vieja.")),
        c("coste", tr("Lo que cuestan los útiles"), "entero", tr("En euros: la linterna, la palanca, las pilas."), minimo=0, maximo=100000, defecto=20),
        c("horas", tr("Horas que lleva bajar"), "decimal", "", minimo=0.25, maximo=24, defecto=2),
        c("derrumbe_pct", tr("Probabilidad de que ceda el techo, por ciento"), "decimal", "", minimo=0, maximo=100, defecto=15),
        c("hallazgo_pct", tr("Probabilidad de encontrar algo, por ciento"), "decimal", "", minimo=0, maximo=100, defecto=50),
        c("vigilante_pct", tr("Probabilidad de que te pille el vigilante al salir, por ciento"), "decimal", tr("De día; de noche, menos."), minimo=0, maximo=100, defecto=20),
        c("piezas", tr("Piezas que pueden salir"), "textos", tr("Una por línea: el identificador de un objeto de la mochila (objetos de valor), como lucerna_bronce.")),
    ]},
}
SECCIONES = [("criptas", tr("Las criptas: números y frases"), "ajuste_criptas"),
             ("sitios_cripta", tr("Las criptas: cada cripta"), "sitio_cripta")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "cementerio"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
