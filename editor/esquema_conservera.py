"""Esquema del editor para el ahumadero y las conservas (conservera.py; evolucion.json: conservera y recetas_conservera): los
números y las frases, y las recetas con lo que cuestan, lo que tardan y lo que suben el valor de la pesca."""
from juego.i18n import tr
from juego import conservera


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "materiales_pct": (tr("Lo que pagas en tu propio local, por ciento de lo que cobra el obrador"), tr("Solo los materiales: la sal, la leña y las latas."), 0, 100),
    "tandas": (tr("Tandas que puedes tener curándose a la vez"), "", 1, 50),
}
_FRASES = {
    "frases_sin_pesca": (tr("No hay pesca fresca"), ""),
    "frases_veda": (tr("La pesca está en veda"), ""),
    "frases_dejar": (tr("Dejar la pesca para curarla"), "{n}, {receta}, {euros} y {horas}"),
    "frases_tandas": (tr("Ya hay demasiadas tandas"), "{n}"),
    "frases_no_lista": (tr("Todavía no está lista"), "{horas}"),
    "frases_recoger": (tr("Recoger lo curado"), "{n}, {receta} y {euros}"),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in conservera.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        campos.append(c(k, e, "entero", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie)))
    for k in conservera.AJ._l:
        if k == "tipos_local":
            campos.append(c(k, tr("Tipos de local tuyo donde se puede curar"), "textos",
                            tr("Uno por línea: el tipo de lugar, como bar, taberna o comida. En la pescadería y la lonja se cura siempre."), grupo=tr("Números")))
            continue
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_conservera": {"titulo": tr("El ahumadero: números y frases"), "campos": _campos()},
    "receta_conservera": {"titulo": tr("Receta del ahumadero"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: salazon, ahumado, conserva...")),
        c("nombre", tr("Nombre de la receta"), req=True, ayuda=tr("Con su artículo, como va en mitad de una frase: dejas tres piezas para la salazón.")),
        c("plantilla", tr("Cómo se llama lo curado"), req=True, ayuda=tr("Con el hueco {pez}, que es el nombre de la captura con su artículo: {pez} en salazón da una sardina en salazón.")),
        c("coste_pct", tr("Lo que cobra el obrador, por ciento de lo que vale la pesca"), "entero", tr("Por la sal, la leña, las latas y la mano de obra."), minimo=0, maximo=100, req=True, defecto=15),
        c("horas", tr("Horas que tarda"), "decimal", tr("Hasta que se puede recoger."), minimo=0.25, maximo=720, req=True, defecto=24),
        c("factor", tr("Cuánto multiplica lo que vale la pesca"), "decimal", "", minimo=1, maximo=10, req=True, defecto=1.5),
        c("sonido", tr("Cómo suena al dejarla"), "ref", ref="sonido"),
    ]},
}
SECCIONES = [("conservera", tr("El ahumadero: números y frases"), "ajuste_conservera"),
             ("recetas_conservera", tr("El ahumadero: recetas"), "receta_conservera")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
