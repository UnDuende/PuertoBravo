"""Esquema del editor para el bosque y la madera (bosque.py; evolucion.json: bosque y especies_bosque): los números y las
frases de la parcela forestal, y las especies de árbol que se pueden plantar."""
from juego.i18n import tr
from juego import bosque


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "precio_parcela": (tr("Precio de la parcela forestal"), tr("En euros. Se paga una vez, en la cooperativa del campo."), 0, 10000000),
    "plazas": (tr("Sitios de la parcela"), tr("Cada árbol ocupa los sitios que diga su especie."), 1, 100000),
    "capacidad_madera": (tr("Kilos de madera que caben en el patio"), tr("Troncos y tablones juntos."), 1, 10000000),
    "plantar_horas": (tr("Horas que lleva plantar cada árbol"), "", 0, 24),
    "talar_horas": (tr("Horas que lleva talar cada árbol"), tr("Cortarlo, desramarlo y trocearlo."), 0.05, 24),
    "talar_dia": (tr("Árboles que se pueden talar al día"), "", 1, 1000),
    "incendio_verano_pct": (tr("Probabilidad diaria de incendio en las estaciones de incendios, por ciento"), "", 0, 100),
    "incendio_pct": (tr("Probabilidad diaria de incendio el resto del año, por ciento"), "", 0, 100),
    "incendio_pierde": (tr("Árboles que quema un incendio, por ciento"), "", 0, 100),
    "desbroce_horas": (tr("Horas que lleva desbrozar la parcela"), "", 0.5, 24),
    "desbroce_dias": (tr("Días que dura el desbroce"), tr("El año del juego son cuatro estaciones."), 1, 1000),
    "desbroce_factor": (tr("Lo que queda de la probabilidad de incendio con la parcela desbrozada"), tr("0,3 deja la probabilidad en menos de un tercio."), 0, 1),
    "aserrado_kg": (tr("Lo que cobra la serrería por cada kilo de troncos"), tr("En euros."), 0, 1000),
    "aserrado_merma": (tr("Madera que se pierde al aserrar, por ciento"), tr("En serrín, costeros y el agua que suelta la madera verde al secarse: en una serrería de verdad, unos dos tercios del peso del tronco."), 0, 99),
    "aserrado_horas": (tr("Horas que lleva la serrería"), "", 0.25, 48),
    "precio_var": (tr("Lo que sube o baja cada día el precio de la madera, por ciento"), "", 0, 100),
}
_FRASES = {
    "frases_sin_parcela": (tr("Falta la parcela forestal"), "{euros}"),
    "frases_compra_parcela": (tr("Comprar la parcela forestal"), "{plazas}"),
    "frases_no_es_tiempo": (tr("No es tiempo de plantar"), ""),
    "frases_plantar": (tr("Plantar varios árboles"), "{n}, {especie} y {dias}"),
    "frases_plantar_uno": (tr("Plantar un árbol"), "{uno} y {dias}"),
    "frases_sin_sitio": (tr("No caben más árboles"), "{libres}"),
    "frases_talar": (tr("Talar varios árboles"), "{n}, {especie} y {kg}"),
    "frases_talar_uno": (tr("Talar un árbol"), "{uno} y {kg}"),
    "frases_tope_dia": (tr("Ya se ha talado bastante hoy"), ""),
    "frases_sin_madera": (tr("No cabe más madera en el patio"), "{n}"),
    "frases_listos": (tr("Hay árboles para cortar"), "{n}"),
    "frases_incendio": (tr("Un incendio"), "{n}"),
    "frases_desbrozar": (tr("Desbrozar la parcela"), ""),
    "frases_aserrar": (tr("Llevar los troncos a la serrería"), "{kg} y {euros}"),
    "frases_sin_troncos": (tr("No hay troncos"), ""),
    "frases_venta_troncos": (tr("Vender los troncos"), "{kg} y {euros}"),
    "frases_venta_tablones": (tr("Vender los tablones"), "{kg} y {euros}"),
    "frases_sin_tablones": (tr("No hay tablones"), ""),
}
_SONIDOS = {
    "sonidos_talar": tr("Cómo suena talar"),
    "sonidos_desbrozar": tr("Cómo suena desbrozar"),
    "sonidos_aserrar": tr("Cómo suena la serrería"),
}
_ESTACIONES = {
    "estaciones_plantar": tr("Estaciones en las que se planta"),
    "estaciones_incendio": tr("Estaciones con más incendios"),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in bosque.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in bosque.AJ._l:
        if k in _SONIDOS:
            campos.append(c(k, _SONIDOS[k], "refs", tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), ref="sonido", grupo=tr("Sonidos")))
            continue
        if k in _ESTACIONES:
            campos.append(c(k, _ESTACIONES[k], "textos", tr("Una por línea: primavera, verano, otoño o invierno."), grupo=tr("Números")))
            continue
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_bosque": {"titulo": tr("El bosque: números y frases"), "campos": _campos()},
    "especie_bosque": {"titulo": tr("Especie de árbol"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: pino, roble, eucalipto...")),
        c("nombre", tr("Nombre en plural"), req=True, ayuda=tr("Sin artículo, como va detrás de un número: 3 pinos.")),
        c("uno", tr("Uno solo, con su artículo"), req=True, ayuda=tr("Como se dice uno: un pino, una encina.")),
        c("madera", tr("Nombre de su madera"), req=True, ayuda=tr("Como va detrás de «troncos de»: pino, roble.")),
        c("precio_planton", tr("Precio de cada plantón"), "entero", tr("En euros."), minimo=0, maximo=100000, req=True, defecto=2),
        c("dias", tr("Días que tarda en estar para cortar"), "entero", tr("En la vida real, de diez a cien años. En el juego todo va más deprisa, pero en el mismo orden."),
          minimo=1, maximo=10000, req=True, defecto=84),
        c("plazas", tr("Sitios de la parcela que ocupa"), "entero", tr("Un árbol de copa grande, como el roble, ocupa más."), minimo=1, maximo=100, defecto=1),
        c("madera_kg", tr("Kilos de troncos que da al cortarlo"), "decimal", tr("Un pino de unos treinta años, cerca de medio metro cúbico: unos 450 kilos."), minimo=0, maximo=100000, defecto=400),
        c("troncos_precio", tr("Precio del kilo de troncos"), "decimal", tr("En euros. La madera en tronco se paga a céntimos el kilo."), minimo=0, maximo=1000, defecto=0.05),
        c("tablon_precio", tr("Precio del kilo de tablones"), "decimal", tr("En euros. La madera aserrada vale bastante más."), minimo=0, maximo=1000, defecto=0.5),
        c("sonido", tr("Cómo suena al plantarlo"), "ref", ref="sonido"),
    ]},
}
SECCIONES = [("bosque", tr("El bosque: números y frases"), "ajuste_bosque"),
             ("especies_bosque", tr("El bosque: especies de árbol"), "especie_bosque")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
