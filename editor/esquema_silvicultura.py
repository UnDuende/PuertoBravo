"""Esquema del editor para los aprovechamientos del bosque (silvicultura.py; evolucion.json: silvicultura, productos_silvicultura
y recetas_silvicultura): los números y las frases, lo que dan los árboles y lo que se elabora con ello."""
from juego.i18n import tr
from juego import silvicultura


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_EUROS = tr("En euros.")
_NUM = {
    "precio_var": (tr("Lo que sube o baja cada día el precio de lo del bosque, por ciento"), "", 0, 100),
    "vender_horas": (tr("Horas que lleva vender lo del bosque"), "", 0, 24),
    "plaga_pct": (tr("Probabilidad diaria de plaga en sus estaciones, por ciento"), tr("Con cero, no hay plagas."), 0, 100),
    "plaga_pierde": (tr("Árboles que seca una plaga, por ciento"), "", 0, 100),
    "tratamiento_horas": (tr("Horas que lleva tratar el arbolado"), "", 0, 24),
    "tratamiento_precio": (tr("Lo que cuesta tratar el arbolado contra la plaga"), _EUROS, 0, 100000),
    "tratamiento_dias": (tr("Días que protege el tratamiento"), tr("El año del juego son cuatro estaciones."), 1, 1000),
    "mejora_horas": (tr("Horas que lleva podar y abonar"), "", 0, 24),
    "mejora_precio": (tr("Lo que cuestan la poda y el abono"), _EUROS, 0, 100000),
    "mejora_dias": (tr("Días que dura el efecto de la poda y el abono"), "", 1, 1000),
    "mejora_pct": (tr("Lo que dan de más los árboles podados y abonados, por ciento"), "", 0, 200),
    "certificado_horas": (tr("Horas que lleva certificar la gestión"), "", 0, 24),
    "certificado_precio": (tr("Lo que cuesta certificar la gestión del bosque"), _EUROS, 0, 100000),
    "certificado_dias": (tr("Días que dura la certificación"), "", 1, 1000),
    "certificado_pct": (tr("Lo que se paga de más por lo del bosque y la madera con la gestión certificada, por ciento"), tr("En la vida real, poco: un cinco o un diez por ciento."), 0, 100),
}
_FRASES = {
    "frases_temporada": (tr("No es temporada"), "{producto} y {cuando}"),
    "frases_sin_arboles": (tr("No hay árboles que lo den"), "{producto}"),
    "frases_ya_hoy": (tr("Ya se ha recogido hoy"), "{producto}"),
    "frases_agotado": (tr("Ya no queda más esta temporada"), "{producto}"),
    "frases_recoger": (tr("Recoger"), "{kg}, {producto} y {quedan}"),
    "frases_recoger_fin": (tr("Recoger lo último de la temporada"), "{kg} y {producto}"),
    "frases_sin_entrada": (tr("Falta con qué elaborar"), "{kg}, {entrada} y {hay}"),
    "frases_elaborar": (tr("Elaborar"), "{sale}, {kg} y {entrada}"),
    "frases_venta": (tr("Vender lo del bosque"), "{lista} y {euros}"),
    "frases_nada_vender": (tr("No hay nada que vender"), ""),
    "frases_tratamiento": (tr("Tratar el arbolado"), "{euros} y {dias}"),
    "frases_mejora": (tr("Podar y abonar"), "{euros}, {dias} y {pct}"),
    "frases_certificado": (tr("Certificar la gestión"), "{euros}, {dias} y {pct}"),
    "frases_sigue": (tr("Todavía hace efecto"), "{dias}"),
    "frases_plaga": (tr("Entra una plaga"), "{n}"),
    "frases_mantillo": (tr("Echar el mantillo en la parcela de cultivo"), "{kg}"),
}
_SONIDOS = {
    "sonidos_tratar": tr("Cómo suena tratar el arbolado"),
    "sonidos_podar": tr("Cómo suena podar"),
    "sonidos_elaborar": tr("Cómo suena elaborar, si la receta no trae el suyo"),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in silvicultura.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in silvicultura.AJ._l:
        if k in _SONIDOS:
            campos.append(c(k, _SONIDOS[k], "refs", tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), ref="sonido", grupo=tr("Sonidos")))
            continue
        if k == "estaciones_plaga":
            campos.append(c(k, tr("Estaciones en las que puede entrar una plaga"), "textos", tr("Una por línea: primavera, verano, otoño o invierno."), grupo=tr("Números")))
            continue
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


_PRODUCTO = [
    c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: corcho, castanas, setas...")),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Sin artículo, como va detrás de «kilos de»: corcho, castañas, leña.")),
    c("temporada", tr("Estaciones en las que se recoge"), "textos", tr("Una por línea: primavera, verano, otoño o invierno. Vacío: todo el año.")),
    c("especies", tr("Árboles que lo dan"), "textos", tr("Los identificadores de las especies del bosque, uno por línea: alcornoque, pino... Vacío: todos.")),
    c("kg_arbol", tr("Kilos que da cada árbol hecho en una temporada"), "decimal", tr("Un alcornoque da su corcho una vez cada nueve años en la vida real; en el juego, "
                                                                                     "que va más deprisa, una vez al año, con kilos en proporción."), minimo=0, maximo=10000, defecto=5, req=True),
    c("kg_dia", tr("Kilos que se recogen como mucho en una jornada"), "decimal", tr("Lo que da de sí un día de trabajo."), minimo=0.1, maximo=100000, defecto=50, req=True),
    c("precio_kg", tr("Precio del kilo en la cooperativa"), "decimal", tr("En euros, antes de lo que sube o baja cada día."), minimo=0, maximo=100000, defecto=1),
    c("horas", tr("Horas que lleva una jornada de recogida"), "decimal", "", minimo=0, maximo=24, defecto=4),
    c("coste", tr("Lo que cuesta cada jornada"), "entero", tr("En euros: el perro trufero que se alquila, por ejemplo. Cero si no cuesta nada."), minimo=0, maximo=100000, defecto=0),
    c("sonido", tr("Cómo suena recogerlo"), "ref", ref="sonido"),
    c("abono", tr("Sirve de abono para la parcela de cultivo"), "si_no", tr("Con sí, como el mantillo, se puede echar en tu parcela.")),
]

_RECETA = [
    c("id", tr("Identificador"), req=True),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Como sale en el menú: Carbón vegetal.")),
    c("entrada", tr("Lo que gasta"), req=True,
      ayuda=tr("El identificador de un producto del bosque, o tablones: y la especie para los tablones de la serrería, por ejemplo tablones:roble.")),
    c("kg", tr("Kilos que gasta cada vez"), "decimal", "", minimo=0.1, maximo=100000, defecto=10, req=True),
    c("sale", tr("Unidades que salen cada vez"), "entero", "", minimo=1, maximo=100000, defecto=1, req=True),
    c("una", tr("Una unidad, con su artículo"), req=True, ayuda=tr("Un saco de cinco kilos de carbón vegetal.")),
    c("unidades", tr("Las unidades, en plural y sin número"), req=True, ayuda=tr("Sacos de cinco kilos de carbón vegetal: va detrás de un número.")),
    c("horas", tr("Horas que lleva cada vez"), "decimal", "", minimo=0, maximo=48, defecto=2),
    c("coste", tr("Lo demás que cuesta cada vez"), "entero", tr("En euros: envases, combustible, los aros de una barrica..."), minimo=0, maximo=100000, defecto=0),
    c("precio", tr("Precio de cada unidad en la cooperativa"), "decimal", tr("En euros, antes de lo que sube o baja cada día."), minimo=0, maximo=100000, defecto=5),
    c("sonido", tr("Cómo suena elaborarlo"), "ref", ref="sonido"),
]

ESQUEMAS = {
    "ajuste_silvicultura": {"titulo": tr("Los aprovechamientos del bosque: números y frases"), "campos": _campos()},
    "producto_silvicultura": {"titulo": tr("Lo que da el bosque"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _PRODUCTO},
    "receta_silvicultura": {"titulo": tr("Lo que se elabora con lo del bosque"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _RECETA},
}
SECCIONES = [("silvicultura", tr("Los aprovechamientos del bosque: números y frases"), "ajuste_silvicultura"),
             ("productos_silvicultura", tr("Los aprovechamientos del bosque: lo que dan los árboles"), "producto_silvicultura"),
             ("recetas_silvicultura", tr("Los aprovechamientos del bosque: lo que se elabora"), "receta_silvicultura")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "especies_bosque"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
