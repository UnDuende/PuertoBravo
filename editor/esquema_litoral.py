"""Esquema del editor para el litoral (litoral.py; evolucion.json: litoral, productos_litoral y recetas_litoral):
los números del ajuste, los productos que se sacan cada día y las recetas de sus elaborados."""
from juego.i18n import tr
from juego import litoral
from .esquema_ganaderia import c, _HORAS, _PCT


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    nums = {
        "precio_var": (tr("Lo que sube o baja cada día el precio de lo del litoral"), _PCT, 0, 100),
        "vender_horas": (tr("Horas que lleva vender lo del litoral en la lonja"), _HORAS, 0, 24),
    }
    frases = {
        "frases_temporada": (tr("No es temporada"), "{producto} y {temporada}"),
        "frases_ya_hoy": (tr("Ya lo has sacado hoy"), "{producto}"),
        "frases_recoger": (tr("Sacar un lote del litoral"), "{kilos}, {producto} y {horas}"),
        "frases_sin_entrada": (tr("Falta para elaborar"), "{entrada}, {cantidad} y {hay}"),
        "frases_sin_pescado": (tr("No hay pesca fresca para la harina"), ""),
        "frases_elaborar": (tr("Elaborar un producto del litoral"), "{salida}, {cantidad} y {entrada}"),
        "frases_venta": (tr("Vender lo del litoral"), "{lista} y {euros}"),
        "frases_nada_vender": (tr("No hay nada que vender"), ""),
    }
    for k, (e, ayuda, minimo, maximo) in nums.items():
        serie = litoral.AJ._n[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in litoral.AJ._l:
        e, huecos = frases[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


_PRODUCTO = [
    c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: almejas, mejillones, algas...")),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Como sale en el menú: Almejas, Algas, Agua de mar.")),
    c("temporada", tr("Estaciones en las que se saca"), "textos", tr("Una por línea. Vacío: todo el año.")),
    c("kg", tr("Kilos que se sacan cada día"), "entero", "", minimo=0, maximo=100000, defecto=20, req=True),
    c("precio_kg", tr("Precio de referencia por kilo"), "decimal", tr("En euros. Con 0 no se vende."), minimo=0, maximo=10000, defecto=1),
    c("horas", tr("Horas que lleva sacar el lote"), "decimal", "", minimo=0, maximo=24, defecto=2),
    c("coste", tr("Lo que cuesta sacar el lote"), "entero", tr("En euros."), minimo=0, maximo=100000, defecto=0),
]

_RECETA = [
    c("id", tr("Identificador"), req=True),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice en el menú: Alga desecada.")),
    c("entrada", tr("Identificador de lo que gasta"), req=True,
      ayuda=tr("Un producto del litoral, una receta anterior (sal_marina) o pescado, la pesca fresca sin veda ni curar.")),
    c("kg", tr("Kilos o piezas que gasta cada lote"), "decimal", tr("Con entrada pescado, el número de piezas."), minimo=0.1, maximo=100000, defecto=10, req=True),
    c("sale", tr("Unidades que salen de cada lote"), "entero", "", minimo=1, maximo=100000, defecto=5, req=True),
    c("una", tr("Una unidad, con su artículo"), req=True),
    c("unidades", tr("Las unidades, en plural y sin número"), req=True),
    c("horas", tr("Horas que lleva cada lote"), "entero", "", minimo=1, maximo=24, defecto=3),
    c("coste", tr("Lo demás que cuesta cada lote"), "entero", tr("Materiales, envases, combustible..."), minimo=0, maximo=100000, defecto=0),
    c("precio", tr("Precio de cada unidad en la lonja"), "decimal", tr("En euros, con la variación del día."), minimo=0, maximo=100000, defecto=5),
]

ESQUEMAS = {
    "ajuste_litoral": {"titulo": tr("El litoral: números y frases"), "campos": _campos()},
    "producto_litoral": {"titulo": tr("Producto del litoral"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _PRODUCTO},
    "receta_litoral": {"titulo": tr("Receta del litoral"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _RECETA},
}
SECCIONES = [("litoral", tr("El litoral: números y frases"), "ajuste_litoral"),
             ("productos_litoral", tr("El litoral: productos"), "producto_litoral"),
             ("recetas_litoral", tr("El litoral: recetas"), "receta_litoral")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES