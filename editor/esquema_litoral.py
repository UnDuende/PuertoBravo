"""Esquema del editor para el litoral (litoral.py; evolucion.json: litoral, productos_litoral y recetas_litoral): los números y
las frases del permiso de marisqueo y la salina, el marisco y las algas, y lo que se elabora con ellos."""
from juego.i18n import tr
from juego import litoral


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_EUROS = tr("En euros.")
_NUM = {
    "precio_var": (tr("Lo que sube o baja cada día el precio de lo del litoral, por ciento"), "", 0, 100),
    "vender_horas": (tr("Horas que lleva vender lo del litoral"), "", 0, 24),
    "permiso_precio": (tr("Lo que cuesta el permiso de marisqueo"), _EUROS, 0, 100000),
    "permiso_dias": (tr("Días que vale el permiso de marisqueo"), tr("El año del juego son cuatro estaciones."), 1, 1000),
    "eras": (tr("Eras de la salina que se pueden alquilar a la vez"), "", 1, 100),
    "era_precio": (tr("Lo que cuesta alquilar y llenar una era"), _EUROS, 0, 10000),
    "era_horas": (tr("Horas que lleva llenar una era"), "", 0, 24),
    "dias_sal": (tr("Días de sol que tarda en evaporarse el agua de una era"), tr("Cada día de lluvia, uno más."), 1, 100),
    "sal_kg": (tr("Kilos de sal que da una era"), tr("El agua del mar tiene un tres y medio por ciento de sal."), 0.1, 10000),
    "flor_kg": (tr("Kilos de flor de sal que da una era"), tr("La capa fina de arriba: poca, y vale más."), 0, 1000),
    "rastrillar_horas": (tr("Horas que lleva rastrillar la sal"), "", 0, 24),
    "precio_sal": (tr("Precio del kilo de sal"), _EUROS, 0, 1000),
    "precio_flor": (tr("Precio del kilo de flor de sal"), _EUROS, 0, 10000),
}
_FRASES = {
    "frases_permiso": (tr("Sacar el permiso de marisqueo"), "{euros} y {dias}"),
    "frases_sin_permiso": (tr("Falta el permiso de marisqueo"), "{producto}"),
    "frases_veda": (tr("Está en veda"), "{producto} y {cuando}"),
    "frases_cupo": (tr("Ya se ha sacado el cupo de hoy"), "{producto}"),
    "frases_sacar": (tr("Sacar marisco o algas"), "{kg} y {producto}"),
    "frases_golpe": (tr("Un golpe de mar"), ""),
    "frases_sin_entrada": (tr("Falta con qué elaborar"), "{kg}, {entrada} y {hay}"),
    "frases_elaborar": (tr("Elaborar"), "{sale}, {kg} y {entrada}"),
    "frases_era": (tr("Alquilar y llenar una era"), "{euros} y {dias}"),
    "frases_sin_eras": (tr("No se pueden alquilar más eras"), "{n}"),
    "frases_no_es_tiempo": (tr("No es tiempo de salina"), ""),
    "frases_rastrillar": (tr("Rastrillar la sal"), "{n}, {sal} y {flor}"),
    "frases_lluvia": (tr("La lluvia retrasa la sal"), ""),
    "frases_venta": (tr("Vender lo del litoral"), "{lista} y {euros}"),
    "frases_nada_vender": (tr("No hay nada que vender"), ""),
}
_SONIDOS = {
    "sonidos_llenar": tr("Cómo suena llenar una era"),
    "sonidos_rastrillar": tr("Cómo suena rastrillar la sal"),
    "sonidos_golpe": tr("Cómo suena un golpe de mar"),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in litoral.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in litoral.AJ._l:
        if k in _SONIDOS:
            campos.append(c(k, _SONIDOS[k], "refs", tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), ref="sonido", grupo=tr("Sonidos")))
            continue
        if k == "estaciones_sal":
            campos.append(c(k, tr("Estaciones en las que se trabaja la salina"), "textos", tr("Una por línea: primavera, verano, otoño o invierno."), grupo=tr("Números")))
            continue
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


_PRODUCTO = [
    c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: almejas, percebes, algas...")),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Sin artículo, como va detrás de «kilos de»: almejas, mejillones de roca.")),
    c("temporada", tr("Estaciones en las que se puede sacar"), "textos", tr("Una por línea; el resto del año está en veda. Vacío: todo el año.")),
    c("kg", tr("Cupo: kilos que se pueden sacar en un día"), "decimal", tr("Como en la vida real, por persona y día."), minimo=0.1, maximo=10000, defecto=3, req=True),
    c("precio_kg", tr("Precio del kilo en la lonja"), "decimal", tr("En euros, antes de lo que sube o baja cada día."), minimo=0, maximo=10000, defecto=5),
    c("horas", tr("Horas que lleva sacar el cupo"), "decimal", "", minimo=0, maximo=24, defecto=3),
    c("permiso", tr("Hace falta el permiso de marisqueo"), "si_no", tr("Las algas de la orilla no lo necesitan.")),
    c("riesgo_pct", tr("Probabilidad de un golpe de mar, por ciento"), "decimal", tr("Cada vez que se saca. Con cero, ningún riesgo."), minimo=0, maximo=100, defecto=0),
    c("riesgo_salud", tr("Salud que quita un golpe de mar"), "decimal", "", minimo=0, maximo=100, defecto=0),
    c("sonido", tr("Cómo suena sacarlo"), "ref", ref="sonido"),
]

_RECETA = [
    c("id", tr("Identificador"), req=True),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Como sale en el menú: Algas secas.")),
    c("entrada", tr("Lo que gasta"), req=True, ayuda=tr("El identificador de algo del litoral: algas.")),
    c("kg", tr("Kilos que gasta cada vez"), "decimal", "", minimo=0.1, maximo=100000, defecto=10, req=True),
    c("sale", tr("Unidades que salen cada vez"), "entero", "", minimo=1, maximo=100000, defecto=1, req=True),
    c("una", tr("Una unidad, con su artículo"), req=True, ayuda=tr("Una bolsa de un kilo de algas secas.")),
    c("unidades", tr("Las unidades, en plural y sin número"), req=True, ayuda=tr("Bolsas de un kilo de algas secas: va detrás de un número.")),
    c("horas", tr("Horas que lleva cada vez"), "decimal", "", minimo=0, maximo=48, defecto=2),
    c("coste", tr("Lo demás que cuesta cada vez"), "entero", _EUROS, minimo=0, maximo=100000, defecto=0),
    c("precio", tr("Precio de cada unidad en la lonja"), "decimal", tr("En euros, antes de lo que sube o baja cada día."), minimo=0, maximo=100000, defecto=5),
    c("sonido", tr("Cómo suena elaborarlo"), "ref", ref="sonido"),
]

ESQUEMAS = {
    "ajuste_litoral": {"titulo": tr("El litoral: números y frases"), "campos": _campos()},
    "producto_litoral": {"titulo": tr("Marisco o algas del litoral"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _PRODUCTO},
    "receta_litoral": {"titulo": tr("Lo que se elabora con lo del litoral"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _RECETA},
}
SECCIONES = [("litoral", tr("El litoral: números y frases"), "ajuste_litoral"),
             ("productos_litoral", tr("El litoral: marisco y algas"), "producto_litoral"),
             ("recetas_litoral", tr("El litoral: lo que se elabora"), "receta_litoral")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "especies_acuicultura"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
