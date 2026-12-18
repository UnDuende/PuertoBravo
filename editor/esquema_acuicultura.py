"""Esquema del editor para la acuicultura (PR 239; evolucion.json: acuicultura y especies_acuicultura).

Números y frases del estanque de engorde, y las especies que se pueden criar con sus precios y plazos.
"""
from juego.i18n import tr
from juego import acuicultura


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G = tr("Estanque de engorde")
_G_ESP = tr("Especies")

_NUMEROS = {
    "lote": (tr("Alevines que entran en un lote"), _G, tr("El estanque solo admite un lote a la vez."), 1, 10000, True),
    "salud_inicial": (tr("Salud del agua al sembrar el lote, de 0 a 100"), _G, "", 1, 100, False),
    "hambre_salud": (tr("Salud que pierde el lote por cada día sin pienso"), _G, "", 0, 100, False),
    "mejora_salud": (tr("Salud que recupera cada día alimentado y sano"), _G, tr("Con cero, el agua no se recupera sola."), 0, 100, False),
    "enfermedad_pct": (tr("Probabilidad diaria de enfermedad con el agua sana, por ciento"), _G, tr("Con el agua por debajo de 60 sube bastante. Con cero, no aparece."), 0, 100, False),
    "enfermedad_muerte_pct": (tr("Porcentaje del lote que puede morir al día con enfermedad"), _G, "", 0, 100, False),
    "tratamiento_precio": (tr("Lo que cobra el veterinario por tratar el estanque"), _G, "", 0, 1000000, True),
    "tratamiento_salud": (tr("Salud que devuelve el tratamiento"), _G, "", 0, 100, False),
    "horas_alimentar": (tr("Horas que lleva echar el pienso"), _G, "", 0.1, 24, False),
    "horas_tratar": (tr("Horas que lleva el tratamiento"), _G, "", 0.1, 24, False),
    "horas_cosechar": (tr("Horas que lleva cosechar y vender el lote"), _G, "", 0.1, 24, False),
    "precio_var": (tr("Variación diaria del precio de venta, por ciento"), _G, "", 0, 100, False),
    "temporal_pct": (tr("Probabilidad diaria de temporal, por ciento"), _G, tr("Con cero, no hay temporales."), 0, 100, False),
    "temporal_dano": (tr("Salud que resta un temporal al agua"), _G, "", 0, 100, False),
}

_FRASES = {
    "frases_compra": (tr("Alevines comprados"), "{n}, {especie} y {euros}"),
    "frases_estanque_lleno": (tr("El estanque ya tiene lote"), "{n} y {especie}"),
    "frases_sin_lote": (tr("Sin lote en el estanque"), ""),
    "frases_alimentar": (tr("Pienso echado"), "{euros} y {especie}"),
    "frases_ya_alimentado": (tr("Ya alimentado hoy"), ""),
    "frases_sin_enfermedad": (tr("El estanque sano"), ""),
    "frases_tratado_hoy": (tr("El veterinario ya vino hoy"), ""),
    "frases_tratamiento": (tr("Tratamiento del agua"), "{h} y {euros}"),
    "frases_espera": (tr("Aún no ha engordado"), "{dias}"),
    "frases_cosecha": (tr("Cosecha y venta en la lonja"), "{kg}, {especie} y {euros}"),
    "frases_enfermedad": (tr("El agua se contamina"), "{especie} y {enfermedad}"),
    "frases_muertes": (tr("Muertes en el estanque"), "{n}, {especie} y {vivos}"),
    "frases_pierde_todo": (tr("Se pierde todo el lote"), ""),
    "frases_temporal": (tr("Un temporal daña el estanque"), "{n} y {especie}"),
    "frases_listo": (tr("El lote ya está listo"), "{especie}"),
}


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in acuicultura.AJ._n.items():
        e, grupo, ayuda, minimo, maximo, entero = _NUMEROS[k]
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in acuicultura.AJ._l:
        if k == "enfermedades":
            campos.append(c(k, tr("Enfermedades que pueden aparecer"), "textos",
                            tr("Una por línea; se elige una al azar cuando el agua se contamina."), grupo=tr("Frases")))
            continue
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_acuicultura": {"titulo": tr("La acuicultura: números y frases"),
                           "resumen": lambda d: tr("{get} alevines por lote, pienso diario y cosecha").format(get=d.get("lote", 100)),
                           "campos": _campos_ajuste()},
    "especie_acuicultura": {"titulo": tr("Especie del estanque"),
                            "resumen": lambda d: tr("{get}: {get2} días y {get3} euros por kg").format(
                                get=d.get("nombre", "?"), get2=d.get("dias_engorde", 5), get3=d.get("precio_kg", 3.2)),
                            "campos": [
                                c("id", tr("Identificador"), req=True),
                                c("nombre", tr("Nombre de la especie"), req=True, ayuda=tr("Va en mitad de una frase: un lote de alevines de dorada.")),
                                c("precio_allevin", tr("Precio del lote de alevines"), "entero", minimo=0, maximo=1000000, defecto=45, req=True),
                                c("dias_engorde", tr("Días que tarda en engordar"), "entero", minimo=1, maximo=365, defecto=5, req=True),
                                c("pienso_dia", tr("Pienso diario del lote completo"), "decimal", minimo=0, maximo=100000, defecto=12, req=True),
                                c("kg_100", tr("Kilos que da un lote de cien, sano"), "decimal", minimo=1, maximo=10000, defecto=90, req=True),
                                c("precio_kg", tr("Precio base por kilo en la lonja"), "decimal", minimo=0.1, maximo=1000, defecto=3.2, req=True)]},
}
SECCIONES = [("acuicultura", tr("La acuicultura: números y frases"), "ajuste_acuicultura"),
             ("especies_acuicultura", tr("Especies del estanque"), "especie_acuicultura")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    if not any(x[0] == "acuicultura" for x in secciones):
        secciones.extend(SECCIONES)