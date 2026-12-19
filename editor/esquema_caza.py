"""Esquema del editor para lo de la caza que va aparte del tiempo libre (ocio.json): los encargos del coto y la patrulla
contra furtivos, el rastreo, la caza mayor (animales jefe, batidas, embestidas, trofeos y guisos) y la caza furtiva."""
from juego import caza_furtiva, caza_mayor, encargos_caza, rastreo_caza
from juego.i18n import tr


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_POR_CIENTO = tr("Por ciento.")
_HUECOS = tr("[o|a] cambia con tu protagonista.")

# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM_ENCARGOS = {
    "furtivos_pct": (tr("Días con furtivos en el coto"), tr("Por ciento de los días. Cada día y cada coto, lo suyo."), 0, 100),
    "patrulla_horas": (tr("Horas que dura la patrulla contra furtivos"), "", 0.25, 12),
    "patrulla_pct": (tr("Probabilidad de sorprenderlos, si los hay"), _POR_CIENTO, 0, 100),
    "patrulla_recompensa": (tr("Lo que paga el coto por el aviso"), tr("En euros."), 0, 100000),
    "patrulla_fama": (tr("Reputación que sube al sorprenderlos"), tr("Puntos de reputación ciudadana."), 0, 20),
    "patrulla_riesgo": (tr("Probabilidad de que el furtivo se resista y te hiera"), _POR_CIENTO, 0, 100),
    "patrulla_dano": (tr("Salud que te quita si se resiste"), "", 0, 90),
}
_FR_ENCARGOS = {
    "frases_aceptado": (tr("Aceptas un encargo"), "{nombre}, {piezas}, {dias}, {euros}"),
    "frases_ya_activo": (tr("Ya llevas un encargo"), ""),
    "frases_sin_encargo": (tr("No llevas encargo"), ""),
    "frases_encargo_progreso": (tr("Una pieza más del encargo"), "{nombre}, {n}, {total}"),
    "frases_encargo_listo": (tr("El encargo, completo"), "{nombre}"),
    "frases_falta": (tr("Aún falta para el encargo"), "{nombre}, {n}, {total}"),
    "frases_vencido": (tr("El plazo ha vencido"), "{nombre}"),
    "frases_cobrado": (tr("Cobras el encargo"), "{nombre}, {euros}"),
    "frases_ronda_hoy": (tr("Ya has patrullado hoy"), ""),
    "frases_ronda_exito": (tr("Sorprendes a los furtivos"), "{euros}"),
    "frases_ronda_herido": (tr("Sorprendes a uno, pero se resiste y te hiere"), "{euros}"),
    "frases_ronda_escapan": (tr("Hay furtivos, pero se te escapan"), ""),
    "frases_ronda_nada": (tr("Hoy no hay furtivos"), ""),
}
_NUM_RASTREO = {
    "rastreo_horas": (tr("Horas que cuesta seguir un rastro"), "", 0.25, 24),
    "rastreo_prob": (tr("Probabilidad de dar con la pieza a pie"), _POR_CIENTO, 0, 100),
    "rastreo_perro": (tr("Lo que sube con un perro"), tr("Puntos de porcentaje, con el del coto o con el tuyo."), 0, 100),
    "rastreo_precio_perro": (tr("Alquiler del perro del coto"), tr("En euros."), 0, 100000),
    "rastreo_punteria": (tr("Lo que sube por cada nivel de puntería"), tr("Puntos de porcentaje."), 0, 50),
    "rastreo_cerca": (tr("A qué distancia empieza la pieza localizada"), tr("Por ciento de la distancia de siempre: con sesenta, bastante más cerca."), 30, 100),
    "rastreo_sangre": (tr("Lo que sube si la pieza va herida"), tr("Puntos de porcentaje, ese día."), 0, 100),
    "herida_pct": (tr("Probabilidad de que un tiro que no abate deje la pieza herida"), _POR_CIENTO, 0, 100),
    "perro_olfato_min": (tr("Olfato que tiene que tener la raza de tu perro para cazar"), tr("De uno a diez, como en las razas de perro: el beagle tiene diez."), 1, 10),
    "perro_olfato_extra": (tr("Lo que sube por cada punto de olfato de más"), tr("Puntos de porcentaje."), 0, 20),
}
_FR_RASTREO = {
    "frases_sin_presas": (tr("No hay nada en temporada"), ""),
    "frases_ya_siguiendo": (tr("Ya tienes una pieza localizada"), ""),
    "frases_sigue": (tr("Das con la pieza"), "{h}"),
    "frases_pierde": (tr("Pierdes el rastro"), "{h}"),
    "frases_sangre": (tr("La pieza va herida"), ""),
    "frases_herida": (tr("La hieres sin abatirla"), ""),
}
_NUM_MAYOR = {
    "rececho_cuota": (tr("Lo que cobra el guía por un rececho"), tr("En euros."), 0, 100000),
    "rececho_segundos": (tr("Segundos que dura un rececho"), "", 30, 900),
    "batida_cuota": (tr("Lo que cuesta tu puesto en la batida"), tr("En euros."), 0, 100000),
    "batida_horas": (tr("Horas que dura la batida"), "", 1, 12),
    "batida_ocasiones": (tr("Piezas que pueden entrar a tu puesto, como mucho"), "", 1, 10),
    "batida_prob": (tr("Probabilidad de cobrar cada una"), _POR_CIENTO, 0, 100),
    "batida_punteria": (tr("Lo que sube por cada nivel de puntería"), tr("Puntos de porcentaje."), 0, 20),
    "batida_caballo": (tr("Lo que sube si vas con tu caballo"), tr("Puntos de porcentaje."), 0, 50),
    "batida_caballo_forma": (tr("Forma que tiene que tener tu caballo"), tr("De cero a cien."), 0, 100),
    "batida_caballo_horas": (tr("Horas que ahorras con tu caballo"), "", 0, 6),
    "batida_perro": (tr("Lo que sube si tu perro se une a la rehala"), tr("Puntos de porcentaje."), 0, 50),
    "batida_embestida": (tr("Probabilidad de que una pieza cobrada en la batida intente embestir"), _POR_CIENTO, 0, 100),
    "embestida_cerca": (tr("Metros a los que una pieza acorralada puede embestir"), "", 1, 100),
    "embestida_acorralada": (tr("Embestidas de una pieza acorralada, frente a una herida"), tr("Por ciento: con cincuenta, la mitad."), 1, 100),
    "embestida_suaves": (tr("Embestidas y daño con la opción en suaves"), tr("Por ciento de lo normal."), 1, 100),
    "trofeo_pct": (tr("Probabilidad de que una pieza grande deje trofeo"), tr("Por ciento. Los animales jefe lo dejan siempre."), 0, 100),
    "taxidermia_precio": (tr("Lo que cobra el taxidermista por trofeo"), tr("En euros."), 0, 100000),
    "taxidermia_dias": (tr("Días que tarda en montarlo"), "", 0, 60),
    "trofeo_punto": (tr("Lo que paga el coleccionista por punto de trofeo"), tr("En euros."), 1, 10000),
    "guiso_kg": (tr("Kilos de carne de una olla de guiso"), "", 1, 100),
    "guiso_horas": (tr("Horas que se tarda en guisar"), "", 0.5, 12),
    "guiso_precio": (tr("Lo que paga la taberna por la olla"), tr("En euros. Ella pone lo demás."), 1, 100000),
    "guiso_ollas_dia": (tr("Ollas que compra la taberna al día"), "", 1, 20),
}
_FR_MAYOR = {
    "sonidos_batida_inicio": (tr("Cómo empieza la batida"), ""),
    "sonidos_batida": (tr("La rehala y los batidores"), ""),
    "sonidos_embestida": (tr("Cómo suena una embestida"), ""),
    "tipos_guiso": (tr("Tipos de lugar donde se guisa la caza"), tr("Uno por línea, con el nombre interno del tipo: taberna, por ejemplo.")),
    "frases_embestida": (tr("Una pieza se te echa encima"), ""),
    "frases_trofeo": (tr("La pieza deja trofeo"), ""),
    "frases_batida_inicio": (tr("Empieza la batida"), ""),
    "frases_batida_nada": (tr("No entra nada a tu puesto"), ""),
    "frases_guiso": (tr("Guisas para la taberna"), "{kg}, {h}, {euros}"),
}
_NUM_FURTIVA = {
    "negro_pct": (tr("Lo que pagan en el mercado negro por las piezas"), tr("Por ciento de lo que valen con precinto."), 1, 100),
    "negro_trofeo_pct": (tr("Lo que pagan allí por los trofeos"), tr("Por ciento de lo que pagaría un coleccionista."), 1, 100),
    "negro_riesgo": (tr("Probabilidad de que el comprador sea un agente"), _POR_CIENTO, 0, 100),
    "negro_multa": (tr("Multa si te pillan vendiendo"), tr("En euros."), 0, 100000),
    "carne_kg_precio": (tr("Lo que pagan por el kilo de carne sin inspeccionar"), tr("En euros."), 0, 1000),
    "carne_riesgo": (tr("Probabilidad de que alguien enferme con esa carne"), tr("Por ciento, más el riesgo de cada presa."), 0, 100),
    "carne_multa": (tr("Multa si alguien enferma"), tr("En euros."), 0, 100000),
    "carne_puntos": (tr("Búsqueda de la policía si alguien enferma"), tr("Con uno, una estrella; con cuatro, dos."), 0, 20),
    "comer_hambre": (tr("Hambre que quita comerte un trozo"), tr("De cero a cien."), 0, 100),
    "comer_intox_pct": (tr("Probabilidad de que te siente mal"), tr("Por ciento, más el riesgo de la presa. Solo con las enfermedades encendidas."), 0, 100),
    "medicinas_coste": (tr("Lo que cuesta un lote de medicinas veterinarias"), tr("En euros."), 1, 100000),
    "medicinas_min": (tr("Lo que te pagan por el lote, como poco"), tr("En euros."), 0, 100000),
    "medicinas_max": (tr("Lo que te pagan por el lote, como mucho"), tr("En euros."), 0, 100000),
    "medicinas_riesgo": (tr("Probabilidad de que el veterinario oficial te pille"), _POR_CIENTO, 0, 100),
    "medicinas_multa": (tr("Multa si te pilla"), tr("En euros."), 0, 100000),
    "medicinas_dias": (tr("Días entre un lote y el siguiente"), "", 1, 60),
    "medicinas_horas": (tr("Horas que se tarda en colocar un lote"), "", 0.5, 12),
}
_FR_FURTIVA = {
    "tipos_mercado_negro": (tr("Tipos de lugar del mercado negro de la caza"), tr("Uno por línea, con el nombre interno del tipo: empenos, contrabando...")),
    "tipos_carne": (tr("Tipos de lugar que compran la carne sin inspeccionar"), tr("Uno por línea: taberna, por ejemplo.")),
    "tipos_medicinas": (tr("Tipos de lugar donde se mueven las medicinas sin receta"), tr("Uno por línea: contrabando, por ejemplo.")),
    "frases_venta": (tr("Vendes en el mercado negro"), "{euros}"),
    "frases_pillado_venta": (tr("El comprador era un agente"), ""),
    "frases_carne": (tr("Vendes la carne sin inspeccionar"), "{euros}, {kg}"),
    "frases_carne_brote": (tr("Alguien enferma con la carne"), ""),
    "frases_comer": (tr("Te comes un trozo"), ""),
    "frases_medicinas": (tr("Colocas el lote de medicinas"), "{euros}: lo ganado, sin el coste del lote"),
    "frases_pillado_medicinas": (tr("El veterinario oficial te pilla"), ""),
}


def _campos(aj, numeros, frases):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = numeros[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in aj._l:
        e, huecos = frases[k]
        if k.startswith("sonidos_"):
            campos.append(c(k, e, "refs", tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), ref="sonido", grupo=tr("Sonidos")))
            continue
        if k.startswith("tipos_"):
            campos.append(c(k, e, "textos", huecos, grupo=tr("Dónde")))
            continue
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar.") + " " + ((tr("Huecos: ") + huecos + ". ") if huecos else "") + _HUECOS, grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_caza_encargos": {"titulo": tr("Caza: encargos del coto y patrulla contra furtivos"), "campos": _campos(encargos_caza.AJ, _NUM_ENCARGOS, _FR_ENCARGOS)},
    "encargo_caza": {"titulo": tr("Encargo del coto"), "resumen": lambda d: tr("{n}: {c} de {p} en {d} días").format(n=d.get("nombre", "?"), c=d.get("cantidad", 1), p=d.get("presa", "?"), d=d.get("dias", 3)), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: control_jabalies, conejos_huerta...")),
        c("nombre", tr("Nombre del encargo"), req=True),
        c("desc", tr("Descripción"), "largo", tr("Se oye con la ayuda de la opción, al elegir el encargo en la caseta.")),
        c("presa", tr("Especie que pide"), "ref", tr("Una de las presas de caza. Solo sale en los cotos donde vive."), ref="presa_caza", req=True),
        c("cantidad", tr("Cuántas piezas pide"), "entero", tr("Piezas abatidas en regla."), minimo=1, maximo=50, req=True, defecto=2),
        c("dias", tr("Días de plazo"), "entero", tr("Desde que se acepta hasta que vence."), minimo=1, maximo=60, req=True, defecto=3),
        c("recompensa", tr("Recompensa"), "entero", tr("En euros, al entregarlo completo. Las piezas se venden aparte."), minimo=0, maximo=1000000, req=True, defecto=150),
    ]},
    "ajuste_rastreo_caza": {"titulo": tr("Caza: el rastreo y el perro"), "campos": _campos(rastreo_caza.AJ, _NUM_RASTREO, _FR_RASTREO)},
    "ajuste_caza_mayor": {"titulo": tr("Caza: animales jefe, batidas, embestidas, trofeos y guisos"), "campos": _campos(caza_mayor.AJ, _NUM_MAYOR, _FR_MAYOR)},
    "ajuste_caza_furtiva": {"titulo": tr("Caza: la caza furtiva y su mercado negro"), "campos": _campos(caza_furtiva.AJ, _NUM_FURTIVA, _FR_FURTIVA)},
}
SECCIONES = [("caza_encargos", tr("Caza: encargos del coto y patrulla contra furtivos"), "ajuste_caza_encargos"),
             ("encargos_caza", tr("Caza: los encargos del coto"), "encargo_caza"),
             ("rastreo_caza", tr("Caza: el rastreo y el perro"), "ajuste_rastreo_caza"),
             ("caza_mayor", tr("Caza: animales jefe, batidas, embestidas, trofeos y guisos"), "ajuste_caza_mayor"),
             ("caza_furtiva", tr("Caza: la caza furtiva y su mercado negro"), "ajuste_caza_furtiva")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "licencias_ocio"), len(secciones) - 1) + 1      # junto a la caza del tiempo libre
    secciones[pos:pos] = SECCIONES
