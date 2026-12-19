"""Esquema del editor para el botiquín y las medicinas (farmacia_clinica.py; evolucion.json: farmacia_clinica): los
números, qué remedios dan sueño, qué mezclas no se hacen y las frases."""
from juego.i18n import tr
from juego import farmacia_clinica


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "caduca_dias": (tr("Días que tarda en caducar una caja"), tr("En días del juego; un año del juego son cuatro estaciones."), 1, 10000),
    "max_cajas": (tr("Cajas de cada remedio que caben en el botiquín"), "", 1, 50),
    "sueno_velocidad": (tr("Lo rápido que vas el día que un remedio te da sueño"), tr("De 0 a 1: con 0,92, un poco más despacio."), 0.1, 1),
    "mezcla_salud": (tr("Salud que quita una mezcla que no se debe hacer"), "", 0, 100),
    "mezcla_animo": (tr("Ánimo que quita una mezcla que no se debe hacer"), "", 0, 100),
}
_LISTAS = {
    "con_sueno": (tr("Enfermedades cuyo remedio da sueño"), tr("Una por línea, con su identificador: resfriado, alergia...")),
    "no_mezclar": (tr("Remedios que no se toman el mismo día"), tr("Una pareja por línea, con los identificadores de sus enfermedades unidos por +: resfriado+resaca.")),
    "frases_compra": (tr("Frases: comprar para el botiquín"), tr("Una por línea. Huecos: {remedio}, {euros} y {dias}.")),
    "frases_caducado": (tr("Frases: se caduca una caja"), tr("Una por línea. Hueco: {remedio}.")),
    "frases_no_hace_falta": (tr("Frases: no tienes lo que cura"), tr("Una por línea. Hueco: {remedio}.")),
    "frases_ya_hoy": (tr("Frases: ya has tomado la dosis de hoy"), tr("Una por línea. Hueco: {remedio}.")),
    "frases_sueno": (tr("Frases: te da sueño"), tr("Una por línea.")),
    "frases_mezcla": (tr("Frases: una mezcla que sienta mal"), tr("Una por línea. Hueco: {remedio}.")),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in farmacia_clinica.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"),
                        defecto=int(serie) if entero else serie))
    for k in farmacia_clinica.AJ._l:
        e, ayuda = _LISTAS[k]
        campos.append(c(k, e, "textos", ayuda, grupo=tr("Frases") if k.startswith("frases_") else tr("Números")))
    return campos


ESQUEMAS = {"ajuste_farmacia_clinica": {"titulo": tr("El botiquín y las medicinas: números y frases"), "campos": _campos()}}
SECCIONES = [("farmacia_clinica", tr("El botiquín y las medicinas: números y frases"), "ajuste_farmacia_clinica")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "salud_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
