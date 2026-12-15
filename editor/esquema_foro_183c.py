"""Esquema del editor para lo que pidieron los jugadores tras la 1.8.2, tercera tanda (1.8.3; data/datos/foro_183c.json;
juego/foro_183c.py): tu pareja que te lleva en su coche, las órdenes a quien va contigo en el vehículo, tus aliados y la
policía, el laboratorio que arde sin ti, el bombero que apaga su fuego, la camilla de la ambulancia, la boda por la iglesia
de quien ya está casado por lo civil y tus dos bandas con varios protagonistas. Sus números y sus frases."""
from juego.i18n import tr
from juego import foro_183c


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_PAR = tr("Tu pareja, en su coche")
_G_ORD = tr("Las órdenes en el vehículo")
_G_POL = tr("Tus aliados y la policía")
_G_LAB = tr("El laboratorio que arde sin ti")
_G_TRA = tr("El bombero y la camilla")
_G_BOD = tr("La boda por la iglesia")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUM = {
    "retraso_minutos": (tr("Minutos que se corre la cita cuando vais tarde en su coche"), _G_PAR, tr("Del reloj del juego. Nunca se cansa de esperarte si vais juntos."), 1, 240),
    "atasco_segundos": (tr("Segundos casi parados para que comente el atasco"), _G_PAR, "", 1, 600),
    "atasco_vel": (tr("Velocidad por debajo de la que cuenta como parado"), _G_PAR, tr("En metros por segundo."), 0.1, 20),
    "comenta_cada": (tr("Segundos, como poco, entre un comentario y otro"), _G_PAR, "", 1, 3600),
    "tiroteo_radio": (tr("Metros a los que un tiroteo la asusta"), _G_PAR, "", 5, 500),
    "huye_segundos": (tr("Segundos que conduce con prisa para salir de un tiroteo"), _G_PAR, tr("Corre más, pero para en los semáforos."), 1, 600),
    "cubrir_radio": (tr("Metros a los que disparan cuando te cubren"), _G_ORD, tr("Solo a quien se os echa encima."), 3, 200),
    "atacar_radio": (tr("Metros a los que disparan por la ventanilla"), _G_ORD, "", 3, 200),
    "normal_radio": (tr("Metros a los que disparan de serie"), _G_ORD, "", 3, 200),
    "atacar_acierto": (tr("Acierto disparando por la ventanilla, por ciento"), _G_ORD, "", 0, 100),
    "normal_acierto": (tr("Acierto de serie, por ciento"), _G_ORD, "", 0, 100),
    "agachados_punteria": (tr("Puntería que les queda a los enemigos con los tuyos agachados, por ciento"), _G_ORD, tr("100 es la de siempre."), 1, 100),
    "recoger_metros": (tr("Metros a los que tienen que estar los que esperan para volver a subir"), _G_ORD, "", 2, 300),
    "botin_radio": (tr("Metros a tu alrededor en los que tu pareja, tu banda y tus guardaespaldas recogen el botín del suelo"), _G_ORD, tr("Con la orden de recoger lo que se caiga."), 3, 200),
    "botin_recoger": (tr("Metros a los que se agachan a coger cada objeto"), _G_ORD, "", 0.5, 10),
    "mascotas_botin_radio": (tr("Metros a tu alrededor en los que tus mascotas recogen el botín del suelo"), _G_ORD, tr("Vale para cualquier mascota que te acompañe."), 3, 200),
    "mascotas_botin_recoger": (tr("Metros a los que tu mascota se agacha a coger cada objeto"), _G_ORD, "", 0.5, 10),
    "policia_defensa_pct": (tr("Búsqueda que te cae cuando tus aliados se defienden de la policía, por ciento"), _G_POL, tr("Lo que les mandas tú te cuenta entero."), 0, 100),
    "policia_cada": (tr("Segundos entre un aviso y otro de que disparan a la policía"), _G_POL, "", 1, 600),
    "lab_relaciona_pct": (tr("Probabilidad de que la policía te relacione con el laboratorio, por ciento"), _G_LAB, tr("Con la opción «si te relacionan», que es la de serie."), 0, 100),
    "lab_desleal_pct": (tr("Probabilidad de más si el cocinero no te es leal, por ciento"), _G_LAB, "", 0, 100),
    "lab_puntos": (tr("Puntos de búsqueda cuando te relacionan"), _G_LAB, tr("Unos 4 son dos estrellas."), 0, 50),
    "lab_cerca_metros": (tr("Metros a los que estás allí y te pueden ver"), _G_LAB, "", 1, 2000),
    "bomberos_manguera_seg": (tr("Segundos de manguera para apagar el fuego de un aviso"), _G_TRA, tr("Con la opción del bombero que apaga su fuego."), 0.5, 120),
    "camilla_segundos": (tr("Segundos que tardan en subir o bajar al herido de la camilla"), _G_TRA, "", 0.5, 60),
    "camilla_vel": (tr("Velocidad por debajo de la que se puede sacar la camilla"), _G_TRA, tr("En metros por segundo."), 0.1, 10),
    "boda_religiosa_animo": (tr("Ánimo que sube la boda religiosa"), _G_BOD, "", 0, 100),
    "boda_religiosa_afinidad": (tr("Afinidad que sube con tu pareja"), _G_BOD, "", 0, 100),
    "boda_religiosa_prestigio": (tr("Prestigio de más entre los vecinos"), _G_BOD, tr("Se suma al de la boda por la iglesia."), 0, 50),
    "boda_religiosa_horas": (tr("Horas que pasan"), _G_BOD, "", 0, 24),
}
_ENTEROS = ("retraso_minutos", "lab_relaciona_pct", "lab_desleal_pct", "policia_defensa_pct", "atacar_acierto", "normal_acierto", "agachados_punteria",
            "boda_religiosa_afinidad", "botin_radio", "mascotas_botin_radio")

_FRASES = {
    "frases_atasco": (tr("Tu pareja comenta el atasco"), "{n}"), "frases_tiroteo": (tr("Tu pareja se asusta con un tiroteo y acelera"), "{n}"),
    "frases_retraso": (tr("La cita se corre: llegaréis más tarde"), "{n}"), "frases_retraso_tiroteo": (tr("La cita se corre después de un tiroteo"), "{n}"),
    "frases_retraso_viene": (tr("La cita se corre mientras viene a por ti"), "{n}"),
    "frases_cubrir": (tr("Orden: cubridme"), "{n}"), "frases_atacar": (tr("Orden: disparad por la ventanilla"), "{n}"), "frases_alto": (tr("Orden: no disparéis"), "{n}"),
    "frases_agachados": (tr("Orden: agachaos"), "{n}"), "frases_bajar": (tr("Orden: bajaos y esperad"), "{n}"), "frases_subir": (tr("Vuelven a subir"), "{n}"),
    "frases_policia_si": (tr("Orden: también a la policía"), "{n}"), "frases_policia_no": (tr("Orden: dejad a la policía"), "{n}"),
    "frases_normal": (tr("Orden: como siempre"), "{n}"),
    "frases_atacar_pie": (tr("Orden a pie: disparad a los enemigos"), "{n}"), "frases_esperar_pie": (tr("Orden a pie: esperad aquí"), "{n}"),
    "frases_venir_pie": (tr("Orden a pie: venid conmigo"), "{n}"),
    "frases_botin_si": (tr("Orden: recoged el botín del suelo"), "{n}"), "frases_botin_no": (tr("Orden: dejad el botín del suelo"), "{n}"),
    "frases_botin_si_uno": (tr("Orden a tu pareja o acompañante: recoge el botín del suelo"), "{n}"),
    "frases_botin_no_uno": (tr("Orden a tu pareja o acompañante: deja el botín del suelo"), "{n}"),
    "frases_botin_coge": (tr("Uno de los tuyos recoge algo del suelo y te lo da"), "{n} y {cosa}"),
    "frases_mascota_botin_si": (tr("Orden: tu mascota busca el botín del suelo"), "{nombre}"), "frases_mascota_botin_no": (tr("Orden: tu mascota deja el botín del suelo"), "{nombre}"),
    "frases_mascota_botin_coge": (tr("Tu mascota recoge algo del suelo y te lo da"), "{nombre} y {cosa}"),
    "frases_aliado_policia": (tr("Uno de los tuyos dispara a la policía"), "{n} y {por}, quién carga con la búsqueda"),
    "frases_lab_investiga": (tr("La policía investiga y no te relaciona"), "{casa}"), "frases_lab_relaciona": (tr("La policía te relaciona con el laboratorio"), "{casa}"),
    "frases_bomberos_llegas": (tr("Llegas al incendio de tu aviso"), "{lugar}"), "frases_bomberos_aviso": (tr("Un fuego de la calle, para ti que vas en el camión"), "{nombre} y {situar}"),
    "frases_bomberos_falta": (tr("El fuego sigue: abre la manguera"), "{lugar}"),
    "frases_camilla_pide": (tr("Al llegar al herido, que despliegues la camilla"), ""), "frases_camilla_pide_hospital": (tr("En urgencias, que despliegues la camilla"), ""),
    "frases_camilla_fuera": (tr("Despliegas la camilla"), ""), "frases_camilla_lista": (tr("El herido ya está en la camilla"), ""),
    "frases_camilla_lista_hospital": (tr("El herido, en la camilla a la puerta de urgencias"), ""), "frases_camilla_dentro": (tr("Recoges la camilla con el herido"), ""),
    "frases_camilla_entregado": (tr("Recoges la camilla vacía en urgencias"), ""),
    "frases_camilla_sin": (tr("Fuera del trabajo: la primera al sacarla, la última al guardarla"), ""),
    "frases_boda_religiosa_entrada": (tr("La entrada de la boda religiosa"), "{pareja}"), "frases_boda_religiosa_homilia": (tr("La homilía de la boda religiosa"), "{cura}"),
    "frases_boda_religiosa_hecha": (tr("Ya os habéis casado por la iglesia"), "{iglesia} y {pareja}"),
    "frases_barrio_otra_vida": (tr("Ese barrio es de tu otra vida"), "{barrio}, {banda} y {n}"),
    "frases_barrio_ganado_otra": (tr("Le has ganado un barrio a tu otra vida"), "{barrio}, {banda} y {n}"),
    "frases_aviso_perdido": (tr("Al volver a la otra vida: qué barrio le quitaron"), "{otro} y {barrio}"),
}


def _campos():
    aj = foro_183c.AJ
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = _NUM[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_foro_183c": {"titulo": tr("Lo que pidieron los jugadores (1.8.3): números y frases"),
                         "resumen": lambda d: tr('La cita se corre {a} minutos; búsqueda por el laboratorio, {b} por ciento').format(
                             a=d.get("retraso_minutos", 20), b=d.get("lab_relaciona_pct", 25)),
                         "campos": _campos()},
}
SECCIONES = [("foro_183c", tr("Lo que pidieron los jugadores (1.8.3): pareja, órdenes, aliados, laboratorio, bombero, camilla, boda y bandas"), "ajuste_foro_183c")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "puertas_pasajeros"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
