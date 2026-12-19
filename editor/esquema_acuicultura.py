"""Esquema del editor para la acuicultura (acuicultura.py; evolucion.json: acuicultura y especies_acuicultura): los números y
las frases del estanque de engorde, y las especies que se pueden criar con sus precios, sus plazos y lo que pesan."""
from juego.i18n import tr
from juego import acuicultura


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G = tr("Estanque de engorde")

_NUMEROS = {
    "lote": (tr("Alevines que entran en un lote"), tr("El estanque admite un lote a la vez."), 1, 100000, True),
    "supervivencia": (tr("Peces que llegan a la cosecha sin enfermedades ni temporales, por ciento"), tr("Lo normal en una granja de peces anda entre 85 y 95."), 1, 100, True),
    "salud_inicial": (tr("Salud del lote al sembrarlo, de 0 a 100"), "", 1, 100, False),
    "hambre_salud": (tr("Salud que pierde el lote por cada día sin pienso"), "", 0, 100, False),
    "mejora_salud": (tr("Salud que recupera cada día que come y está sano"), tr("Con cero, no se recupera solo."), 0, 100, False),
    "enfermedad_pct": (tr("Probabilidad diaria de enfermar, por ciento"), tr("Con cero, no enferman nunca."), 0, 100, False),
    "enfermedad_salud_baja": (tr("Lo que sube esa probabilidad con la salud por debajo de 60"), tr("Puntos que se suman, por ciento."), 0, 100, False),
    "enfermedad_muerte_pct": (tr("Parte del lote que se muere cada día que está enfermo, por ciento"), "", 0, 100, False),
    "tratamiento_precio": (tr("Lo que cobra el veterinario por tratar el estanque"), tr("En euros."), 0, 1000000, True),
    "tratamiento_salud": (tr("Salud que devuelve el tratamiento"), "", 0, 100, False),
    "cuidador_dia": (tr("Jornal diario de quien echa el pienso"), tr("En euros, aparte del pienso."), 0, 100000, True),
    "horas_alimentar": (tr("Horas que lleva echar el pienso"), "", 0.1, 24, False),
    "horas_tratar": (tr("Horas que lleva el tratamiento"), "", 0.1, 24, False),
    "horas_cosechar": (tr("Horas que lleva cosechar el lote"), "", 0.1, 24, False),
    "precio_var": (tr("Lo que sube o baja cada día el precio en la lonja, por ciento"), "", 0, 100, False),
    "temporal_pct": (tr("Probabilidad diaria de temporal en sus estaciones, por ciento"), tr("Con cero, no hay temporales."), 0, 100, False),
    "temporal_dano": (tr("Salud que resta un temporal al lote"), "", 0, 100, False),
    "suciedad_dia": (tr("Lo que se ensucia el agua cada día con un lote entero, de 100"), tr("Con medio lote, la mitad. Con cero, el agua no se ensucia."), 0, 100, False),
    "suciedad_max": (tr("Suciedad a partir de la cual el agua daña a los peces, de 100"), "", 1, 100, False),
    "suciedad_dano": (tr("Salud que pierde el lote cada día con el agua muy sucia"), "", 0, 100, False),
    "suciedad_enfermedad": (tr("Lo que sube la probabilidad de enfermar con el agua muy sucia"), tr("Puntos que se suman, por ciento."), 0, 100, False),
    "limpiar_precio": (tr("Lo que cuesta limpiar el estanque y renovar el agua"), tr("En euros."), 0, 1000000, True),
    "limpiar_horas": (tr("Horas que lleva limpiar el estanque"), "", 0.1, 24, False),
    "lodo_kg": (tr("Kilos de lodo que salen al limpiar por cada punto de suciedad"), tr("El lodo abona la parcela de cultivo."), 0, 1000, False),
}

_FRASES = {
    "frases_compra": (tr("Sembrar los alevines"), "{n}, {especie} y {euros}"),
    "frases_estanque_lleno": (tr("El estanque ya tiene lote"), "{n} y {especie}"),
    "frases_sin_lote": (tr("Sin lote en el estanque"), ""),
    "frases_alimentar": (tr("Echar el pienso"), "{euros}"),
    "frases_ya_alimentado": (tr("Ya han comido hoy"), ""),
    "frases_cuidador": (tr("Pagar a quien eche el pienso"), "{euros}"),
    "frases_cuidador_fuera": (tr("Despedir a quien echa el pienso"), ""),
    "frases_cuidador_sin_dinero": (tr("No hay dinero para el pienso y el jornal"), ""),
    "frases_sin_enfermedad": (tr("El estanque está sano"), ""),
    "frases_tratado_hoy": (tr("El veterinario ya vino hoy"), ""),
    "frases_tratamiento": (tr("El veterinario trata el agua"), "{enfermedad} y {euros}"),
    "frases_espera": (tr("Todavía no han engordado"), "{dias}"),
    "frases_cosecha": (tr("Cosechar y vender en la lonja"), "{kg}, {especie} y {euros}"),
    "frases_cosecha_llevar": (tr("Cosechar y llevárselo"), "{kg} y {especie}"),
    "frases_enfermedad": (tr("El lote enferma"), "{especie} y {enfermedad}"),
    "frases_muertes": (tr("Se mueren peces"), "{n}, {especie} y {vivos}"),
    "frases_pierde_todo": (tr("Se muere todo el lote"), ""),
    "frases_temporal": (tr("Un temporal daña el estanque"), "{n} y {especie}"),
    "frases_listo": (tr("El lote ya está para cosechar"), "{especie}"),
    "frases_sucia": (tr("El agua está muy sucia"), ""),
    "frases_limpiar": (tr("Limpiar el estanque"), "{euros} y {kg}"),
    "frases_limpia": (tr("El agua está limpia"), ""),
    "frases_epoca": (tr("No es época de sembrar esa especie"), "{especie} y {cuando}"),
}


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in acuicultura.AJ._n.items():
        e, ayuda, minimo, maximo, entero = _NUMEROS[k]
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=_G,
                        defecto=int(serie) if entero else serie))
    for k in acuicultura.AJ._l:
        if k == "enfermedades":
            campos.append(c(k, tr("Enfermedades que pueden coger"), "textos",
                            tr("Una por línea, como va en mitad de una frase: tienen piojos de mar. Se elige una al azar."), grupo=tr("Frases")))
            continue
        if k.startswith("sonidos_"):
            campos.append(c(k, tr("Cómo suena echar el pienso") if k == "sonidos_alimentar" else tr("Cómo suena sacar el lote con la red"), "refs",
                            tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), ref="sonido", grupo=tr("Sonidos")))
            continue
        if k == "estaciones_temporal":
            campos.append(c(k, tr("Estaciones en las que hay temporales"), "textos",
                            tr("Una por línea: primavera, verano, otoño o invierno."), grupo=_G))
            continue
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_acuicultura": {"titulo": tr("La acuicultura: números y frases"),
                           "resumen": lambda d: tr("{n} alevines por lote").format(n=d.get("lote", 1000)),
                           "campos": _campos_ajuste()},
    "especie_acuicultura": {"titulo": tr("Especie del estanque"),
                            "resumen": lambda d: tr("{nombre}: {dias} días de engorde").format(nombre=d.get("nombre", "?"), dias=d.get("dias_engorde", 33)),
                            "campos": [
                                c("id", tr("Identificador"), req=True),
                                c("nombre", tr("Nombre de la especie"), req=True, ayuda=tr("Va en mitad de una frase: alevines de dorada, kilos de dorada.")),
                                c("precio_alevin", tr("Precio de un lote de alevines"), "entero", tr("En euros."), minimo=0, maximo=1000000, defecto=300, req=True),
                                c("dias_engorde", tr("Días que tardan en llegar a ración"), "entero", tr("En la vida real, entre medio año y dos años: el año del juego son cuatro estaciones."),
                                  minimo=1, maximo=1000, defecto=33, req=True),
                                c("pienso_dia", tr("Pienso diario de un lote entero"), "decimal", tr("En euros."), minimo=0, maximo=100000, defecto=30, req=True),
                                c("peso_racion", tr("Kilos que pesa cada pez al cosecharlo"), "decimal", tr("Una dorada de ración pesa unos 0,4 kilos."), minimo=0.01, maximo=100, defecto=0.4, req=True),
                                c("precio_kg", tr("Precio del kilo en la lonja"), "decimal", tr("En euros, antes de lo que sube o baja cada día."), minimo=0.1, maximo=1000, defecto=5.5, req=True),
                                c("estaciones_siembra", tr("Estaciones en las que hay alevines para sembrar"), "textos",
                                  tr("Una por línea: primavera, verano, otoño o invierno. Vacío: todo el año. Solo cuenta con la opción El agua y las épocas del estanque."))]},
}
SECCIONES = [("acuicultura", tr("La acuicultura: números y frases"), "ajuste_acuicultura"),
             ("especies_acuicultura", tr("La acuicultura: especies del estanque"), "especie_acuicultura")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    if not any(x[0] == "acuicultura" for x in secciones):
        secciones.extend(SECCIONES)
