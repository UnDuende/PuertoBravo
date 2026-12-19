"""Esquema del editor para el rastreo de caza (rastreo_caza.py y evolucion.json)."""
from juego.i18n import tr
from juego import rastreo_caza


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "rastreo_horas": (tr("Horas que cuesta seguir un rastro"), "", 0.25, 24),
    "rastreo_prob": (tr("Probabilidad base de éxito del rastreo"), tr("Por ciento."), 0, 100),
    "rastreo_perro": (tr("Lo que sube la probabilidad con el perro"), tr("Puntos de porcentaje."), 0, 100),
    "rastreo_precio_perro": (tr("Alquiler del perro del coto"), tr("En euros."), 0, 100000),
    "rastreo_punteria": (tr("Puntos de éxito por nivel de puntería"), "", 0, 50),
    "rastreo_cerca": (tr("Distancia inicial de la pieza rastreada"), tr("Por ciento de la distancia normal."), 30, 100),
    "rastreo_sangre": (tr("Puntos extra si la pieza va herida"), tr("Puntos de porcentaje."), 0, 100),
}
_FRASES = {
    "frases_sin_presas": (tr("Aviso de que no hay presas legales"), ""),
    "frases_ya_siguiendo": (tr("Aviso de que ya sigues una pieza"), "{presa}"),
    "frases_sigue": (tr("Rastro encontrado"), "{presa}, {h} y {perro}"),
    "frases_pierde": (tr("Rastro perdido"), "{presa}, {h} y {perro}"),
    "frases_sin_dinero": (tr("Aviso de que no llega para el perro"), "{euros}"),
    "frases_no_toca": (tr("Aviso de presa fuera de temporada o de coto"), ""),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in rastreo_caza.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in rastreo_caza.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_rastreo_caza": {"titulo": tr("Rastreo de caza: números y frases"), "campos": _campos()},
}
SECCIONES = [("rastreo_caza", tr("Rastreo de caza: números y frases"), "ajuste_rastreo_caza")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES