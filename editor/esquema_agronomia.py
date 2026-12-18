"""Esquema del editor para el silo de grano y los pedidos mayoristas (agronomia.py y evolucion.json)."""
from juego.i18n import tr
from juego import agronomia


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "capacidad_silo": (tr("Kilos que caben en el silo"), tr("Capacidad total del silo de la cooperativa."), 1, 1000000),
    "horas_guardar": (tr("Horas que tarda guardar la cosecha"), "", 0.25, 24),
    "calidad_buena": (tr("Salud mínima para calidad buena"), tr("Sobre 100 puntos de salud del cultivo."), 0, 300),
    "calidad_excelente": (tr("Salud mínima para calidad excelente"), "", 0, 300),
    "factor_normal": (tr("Multiplicador de precio de la calidad normal"), "", 0, 10),
    "factor_buena": (tr("Multiplicador de precio de la calidad buena"), "", 0, 10),
    "factor_excelente": (tr("Multiplicador de precio de la calidad excelente"), "", 0, 10),
    "precio_var": (tr("Variación diaria del precio al contado"), tr("Por ciento."), 0, 100),
    "pedidos_dia": (tr("Pedidos mayoristas que publica la cooperativa cada día"), "", 1, 20),
    "pedido_kg_min": (tr("Kilos mínimos de un pedido mayorista"), "", 1, 100000),
    "pedido_kg_max": (tr("Kilos máximos de un pedido mayorista"), "", 1, 100000),
    "pedido_prima": (tr("Prima del pedido mayorista sobre el precio normal"), tr("Por ciento."), 0, 1000),
    "pedido_peso_normal": (tr("Peso de la calidad normal en los pedidos"), "", 0, 100),
    "pedido_peso_buena": (tr("Peso de la calidad buena en los pedidos"), "", 0, 100),
    "pedido_peso_excelente": (tr("Peso de la calidad excelente en los pedidos"), "", 0, 100),
}
_FRASES = {
    "frases_guardar": (tr("Guardar la cosecha en el silo"), "{kg}, {cultivo}, {calidad}, {libre} y {capacidad}"),
    "frases_guardar_parcial": (tr("Guardar solo lo que cabe en el silo"), "{n}, {kg}, {cultivo}, {calidad} y {resto}"),
    "frases_silo_lleno": (tr("Aviso de silo lleno"), "{capacidad}"),
    "frases_sin_cosecha": (tr("Aviso de que no hay cosecha en la parcela"), ""),
    "frases_venta_silo": (tr("Vender un lote del silo"), "{kg}, {cultivo}, {calidad} y {euros}"),
    "frases_sin_lote": (tr("Aviso de que el lote ya no está"), ""),
    "frases_pedido_hecho": (tr("Entregar un pedido mayorista"), "{kg}, {cultivo}, {calidad} y {euros}"),
    "frases_sin_existencia": (tr("Aviso de que falta existencia de esa calidad"), "{kg}, {cultivo} y {calidad}"),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in agronomia.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in agronomia.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_agronomia": {"titulo": tr("Silo de grano y pedidos: números y frases"), "campos": _campos()},
}
SECCIONES = [("agronomia", tr("Silo de grano y pedidos: números y frases"), "ajuste_agronomia")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES