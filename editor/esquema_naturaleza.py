"""Esquema del editor para la naturaleza (data/datos/naturaleza.json; juego/naturaleza.py, issue 203): los números y las
frases, los entornos (el campo abierto, la granja, la ribera, la espesura, las dunas...) y los animales que se dejan ver.
Y los campos de los lugares y los barrios que los usan: el entorno de un sitio o de una zona, y si es una cuadra o un camino
para montar a caballo (juego/deportes.py)."""
from juego.i18n import tr
from juego import naturaleza


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_MIN = tr("En minutos del juego.")
# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM = {
    "paseo_horas": (tr("Horas que dura un paseo"), tr("En horas del juego."), 0.1, 12),
    "paseo_animo": (tr("Ánimo que sube un paseo"), "", 0, 50),
    "observar_minutos": (tr("Lo que se tarda en observar animales"), _MIN, 1, 600),
    "escuchar_minutos": (tr("Lo que dura sentarse a escuchar"), _MIN, 0, 600),
    "escuchar_animo": (tr("Ánimo que sube sentarse a escuchar"), "", 0, 50),
    "nuevo_animo": (tr("Ánimo que sube un animal nuevo en el cuaderno"), "", 0, 50),
    "prob_ver": (tr("Probabilidad de ver un animal al observar"), tr("Por ciento, de 0 a 100, si hay alguno que se pueda ver ahí y entonces."), 1, 100),
    "noche_desde": (tr("Hora a la que empieza la noche para los animales"), tr("De 0 a 23."), 0, 23),
    "noche_hasta": (tr("Hora a la que acaba la noche"), tr("De 0 a 23."), 0, 23),
    "sonido_cada": (tr("Segundos entre los sonidos sueltos de una zona"), tr("De media, en segundos de verdad. Cambian algo al azar."), 5, 600),
    "sonido_vol": (tr("Volumen de los sonidos sueltos"), tr("De 0,05 a 1."), 0.05, 1),
    "sonido_cerca": (tr("Lo más cerca que suenan"), tr("En metros."), 1, 200),
    "sonido_lejos": (tr("Lo más lejos que suenan"), tr("En metros."), 1, 300),
    "sonidos_pocos": (tr("Con pocos sonidos, lo que se multiplican"), tr("Menos de 1: suenan menos."), 0.05, 1),
    "sonidos_muchos": (tr("Con muchos sonidos, lo que se multiplican"), tr("Más de 1: suenan más."), 1, 10),
    "ver_faciles": (tr("Con animales fáciles, lo que se multiplica la probabilidad"), "", 1, 10),
    "ver_dificiles": (tr("Con animales difíciles, lo que se multiplica la probabilidad"), "", 0.05, 1),
}
_FRASES = {"frases_nada": (tr("Al observar sin ver nada"), ""), "frases_nuevo": (tr("Un animal nuevo en el cuaderno"), "{animal}, {n}, {total}"),
           "frases_otra_vez": (tr("Un animal que ya tenías"), "{animal}, {veces}"), "frases_cuaderno_vacio": (tr("El cuaderno en blanco"), ""),
           "frases_cuaderno": (tr("Lo que dice el cuaderno"), "{n}, {total}, {lista}"), "frases_completo": (tr("El cuaderno completo"), "")}
MOMENTOS = [("siempre", tr("A cualquier hora")), ("dia", tr("Solo de día")), ("noche", tr("Solo de noche"))]


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in naturaleza.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in naturaleza.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_naturaleza": {"titulo": tr("Naturaleza: números y frases"), "campos": _campos()},
    "entorno_naturaleza": {"titulo": tr("Entorno de naturaleza"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Lo que se pone en el campo «Entorno de naturaleza» de un lugar o de un barrio: pradera, ribera, espesura...")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como va en «Pasear un rato por...»: campo abierto, la ribera del río.")),
        c("paseo", tr("Frases al pasear de día"), "textos", tr("Una por línea; se dice una al azar.")),
        c("paseo_noche", tr("Frases al pasear de noche"), "textos", tr("Vacío, las de día.")),
        c("escuchar", tr("Frases al sentarse a escuchar"), "textos", tr("Una por línea.")),
        c("sonidos", tr("Sonidos sueltos de día"), "refs", tr("Suenan de vez en cuando a tu alrededor al ir a pie por una zona con este entorno, y al pasear o escuchar aquí."), ref="sonido"),
        c("sonidos_noche", tr("Sonidos sueltos de noche"), "refs", tr("Vacío, los de día."), ref="sonido")]},
    "animal_naturaleza": {"titulo": tr("Animal que se deja ver"), "resumen": lambda d: tr("{n}: {m}").format(n=d.get("nombre", "?"), m=d.get("momento", "siempre")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo, como va en el cuaderno: una garza real, el gallo del corral.")),
        c("entornos", tr("Entornos donde se ve"), "refs", ref="entorno_naturaleza", req=True),
        c("momento", tr("Cuándo se ve"), "opcion", ops=MOMENTOS, defecto="siempre"),
        c("estaciones", tr("Estaciones en que se ve"), "refs", tr("Sin marcar ninguna, todo el año."), ref="estacion_campo"),
        c("prob", tr("Lo fácil que es verlo"), "entero", tr("De 1 a 100: entre los que se pueden ver ahí y entonces, cuanto más, más sale."), minimo=1, maximo=100, defecto=30),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
        c("frase", tr("Lo que se cuenta al verlo"), "largo", req=True)]},
}
SECCIONES = [("ajuste_naturaleza", tr("Naturaleza: números y frases"), "ajuste_naturaleza"),
             ("entornos_naturaleza", tr("Naturaleza: entornos"), "entorno_naturaleza"),
             ("animales_naturaleza", tr("Naturaleza: animales que se dejan ver"), "animal_naturaleza")]
def _no_salida(d):
    """Los campos de naturaleza no tienen sentido en una salida del mapa (y así su formulario conserva letras de acceso libres)."""
    return d.get("tipo") != "salida"


CAMPOS_LUGAR = [
    c("naturaleza", tr("Entorno de naturaleza"), "ref", tr("Con un entorno, es un sitio de naturaleza: en su menú se pasea, se observan animales y se sienta uno a escuchar. "
      "Vacío, nada de eso."), ref="entorno_naturaleza", si=_no_salida),
    c("montar_caballo", tr("Se monta a caballo aquí"), "si_no", tr("Con sí, quien tenga caballo puede montarlo por aquí, como en los cotos."), si=_no_salida),
    c("cuadra_caballos", tr("Es una cuadra: clases de equitación y venta de caballos"), "si_no", tr("Con sí, aquí se dan clases de equitación y se compra un caballo, como en el hipódromo."), si=_no_salida),
]
CAMPO_BARRIO = c("naturaleza", tr("Entorno de naturaleza"), "ref", tr("Con un entorno, al ir a pie por este barrio suenan de vez en cuando a tu alrededor sus sonidos sueltos: "
                 "pájaros, ganado, el viento en las dunas. Vacío, solo su sonido de ambiente."), ref="entorno_naturaleza")


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    for cp in CAMPOS_LUGAR:
        esquemas["lugar"]["campos"].append(dict(cp))
    esquemas["barrio"]["campos"].append(dict(CAMPO_BARRIO))
    pos = next((k for k, x in enumerate(secciones) if x[0] == "produccion_legal"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
