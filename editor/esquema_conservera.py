"""Esquema del editor para el ahumadero y las conservas (conservera.py y evolucion.json): el ajuste y las recetas."""
from juego.i18n import tr
from juego import conservera


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "factor_global": (tr("Multiplicador general de lo que pagan las conservas"), tr("Multiplica el factor de todas las recetas."), 0, 20),
}
_FRASES = {
    "frases_sin_pesca": (tr("Aviso de que no hay pescado fresco"), ""),
    "frases_veda": (tr("Aviso de que el pescado está en veda"), ""),
    "frases_procesado": (tr("Procesar pescado"), "{n}, {nombre}, {euros} y {valor}"),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in conservera.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in conservera.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_conservera": {"titulo": tr("Ahumadero: números y frases"), "campos": _campos()},
    "receta_conservera": {"titulo": tr("Receta de conserva"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: salazon, ahumado, conserva...")),
        c("nombre", tr("Nombre de la receta"), req=True, ayuda=tr("Como se llama el producto: salazón, ahumado, conserva.")),
        c("coste_pct", tr("Porcentaje del valor que cuesta procesar"), "entero", tr("Por ciento."), minimo=0, maximo=100, req=True, defecto=15),
        c("horas", tr("Horas que tarda"), "decimal", "", minimo=0, maximo=72, req=True, defecto=1),
        c("factor", tr("Cuánto multiplica el valor de la pesca"), "decimal", "", minimo=1, maximo=10, req=True, defecto=1.5),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
    ]},
}
SECCIONES = [("conservera", tr("Ahumadero: números y frases"), "ajuste_conservera"),
             ("recetas_conservera", tr("Ahumadero: recetas"), "receta_conservera")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES