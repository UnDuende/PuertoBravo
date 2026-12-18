"""Esquema del editor para el bosque y la madera (bosque.py y data/datos/evolucion.json):
los números y las frases del ajuste y las especies de árbol que se pueden plantar."""
from juego.i18n import tr
from juego import bosque


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "precio_parcela": (tr("Precio de la parcela forestal"), tr("En euros. Se paga una sola vez."), 0, 1000000),
    "capacidad_arboles": (tr("Árboles que caben en la parcela"), tr("Adultos y jóvenes."), 1, 2000),
    "capacidad_madera": (tr("Kilos de madera que caben en el almacén"), tr("Troncos y tablones juntos."), 1, 100000),
    "incendio_pct": (tr("Probabilidad diaria de incendio"), tr("Por ciento."), 0, 100),
    "incendio_pierde": (tr("Parte del bosque que quema un incendio"), tr("Por ciento de los árboles."), 0, 100),
    "aserrado_precio": (tr("Lo que cobra la serrería por aserrar"), tr("En euros."), 0, 100000),
    "aserrado_horas": (tr("Horas que tarda el aserrado"), "", 0.25, 24),
    "aserrado_merma": (tr("Madera que se pierde al aserrar"), tr("Por ciento."), 0, 100),
    "aserrado_factor": (tr("Lo que sube el precio del kilo de tablones"), tr("Multiplica el precio del tronco."), 0, 10),
    "precio_var": (tr("Lo que sube o baja cada día el precio de la madera"), tr("Por ciento."), 0, 100),
}
_FRASES = {
    "frases_sin_parcela": (tr("Aviso de que falta la parcela forestal"), "{euros}"),
    "frases_compra_parcela": (tr("Comprar la parcela forestal"), ""),
    "frases_plantar": (tr("Plantar árboles"), "{n}, {especie} y {dias}"),
    "frases_talar": (tr("Talar árboles"), "{n}, {especie} y {kg}"),
    "frases_sin_sitio": (tr("Aviso de que no caben más árboles"), "{n}"),
    "frases_sin_madera": (tr("Aviso de que no cabe más madera"), "{n}"),
    "frases_incendio": (tr("Aviso de incendio"), "{n}"),
    "frases_aserrar": (tr("Llevar los troncos a la serrería"), "{kg} y {euros}"),
    "frases_sin_troncos": (tr("Aviso de que no hay troncos"), ""),
    "frases_venta_troncos": (tr("Vender los troncos"), "{kg} y {euros}"),
    "frases_venta_tablones": (tr("Vender los tablones"), "{kg} y {euros}"),
    "frases_sin_tablones": (tr("Aviso de que no hay tablones"), ""),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in bosque.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in bosque.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_bosque": {"titulo": tr("Bosque: números y frases"), "campos": _campos()},
    "especie_bosque": {"titulo": tr("Especie de árbol"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: pino, roble, eucalipto...")),
        c("nombre", tr("Nombre en plural"), req=True, ayuda=tr("Como se nombra la plantación: pinos, robles.")),
        c("singular", tr("Nombre en singular"), req=True, ayuda=tr("Con artículo: el pino, el roble.")),
        c("precio_planton", tr("Precio del plantón"), "entero", tr("En euros."), minimo=0, maximo=100000, req=True),
        c("dias", tr("Días que tarda en madurar"), "entero", "", minimo=1, maximo=1000, req=True, defecto=30),
        c("madera_kg", tr("Kilos de troncos al talar un adulto"), "decimal", "", minimo=0, maximo=100000),
        c("madera_precio", tr("Precio del kilo de troncos"), "decimal", tr("En euros."), minimo=0, maximo=100000),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
    ]},
}
SECCIONES = [("bosque", tr("Bosque: números y frases"), "ajuste_bosque"),
             ("especies_bosque", tr("Bosque: especies de árbol"), "especie_bosque")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES