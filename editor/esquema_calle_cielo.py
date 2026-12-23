"""Esquema del editor para la calle, la policía y el cielo (data/datos/calle_cielo.json, 1.8.9): los avisos de policía que se
quedan a medias (juego/aviso_pendientes.py), el helicóptero que dispara (juego/helicoptero_ataque.py), los aparatos que
cruzan el cielo (juego/cielo_ambiente.py), los nombres de los peatones (juego/nombres_gente.py) y cruzarte por la calle con
gente que conoces (juego/gente_conocida.py)."""
from juego.i18n import tr
from juego import aviso_pendientes, cielo_ambiente, gente_conocida, helicoptero_ataque, nombres_gente
from .esquema_policia_equipo import _campos_de, c

_G_CIERRE = tr("El cierre de un aviso que no avanza")
_G_CUANDO = tr("Cuándo dispara")
_G_TIRO = tr("La ráfaga")
_G_CADA = tr("Cada cuánto")
_G_VUELO = tr("El vuelo")
_PCT = tr("Por ciento.")
_SEG = tr("En segundos de juego real, no del reloj de la partida.")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_AVISO = {
    "plazo_largo": (tr("Segundos sin avances con «mucha paciencia»"), _G_CIERRE, "", 5, 7200),
    "plazo_normal": (tr("Segundos sin avances con «sí»"), _G_CIERRE, "", 5, 7200),
    "plazo_corto": (tr("Segundos sin avances con «enseguida»"), _G_CIERRE, "", 5, 7200),
    "plazo_aviso": (tr("Segundos antes del cierre en que avisa la central"), _G_CIERRE, tr("0, sin aviso."), 0, 600),
    "paga_cierre": (tr("Lo que se cobra si el aviso se cierra solo, por ciento"), _G_CIERRE, "", 0, 100),
    "gps_metros": (tr("Metros a partir de los que el GPS te lleva a quien queda"), _G_CIERRE, tr("Más cerca, no hace falta."), 1, 500),
}
_HELI = {
    "nivel": (tr("Nivel de búsqueda desde el que dispara"), _G_CUANDO, tr("El 5 es el más alto. El helicóptero llega con el nivel que dicen los ajustes de la calle."), 1, 5),
    "primera_espera": (tr("Segundos desde que te localiza hasta el primer aviso"), _G_CUANDO, "", 0, 600),
    "espera_normal": (tr("Segundos entre ráfagas con la policía normal"), _G_CUANDO, "", 1, 600),
    "espera_dura": (tr("Segundos entre ráfagas con la policía dura"), _G_CUANDO, "", 1, 600),
    "espera_implacable": (tr("Segundos entre ráfagas con la policía implacable"), _G_CUANDO, "", 1, 600),
    "aviso_normal": (tr("Segundos para ponerte a cubierto con la policía normal"), _G_CUANDO, "", 1, 60),
    "aviso_dura": (tr("Segundos para ponerte a cubierto con la policía dura"), _G_CUANDO, "", 1, 60),
    "aviso_implacable": (tr("Segundos para ponerte a cubierto con la policía implacable"), _G_CUANDO, "", 1, 60),
    "tiros": (tr("Balas de cada ráfaga"), _G_TIRO, "", 1, 50),
    "tiro_cada": (tr("Segundos entre bala y bala"), _G_TIRO, "", 0.02, 5),
    "acierto_normal": (tr("Probabilidad de que acierte cada bala con la policía normal"), _G_TIRO, _PCT, 0, 100),
    "acierto_dura": (tr("Probabilidad de que acierte cada bala con la policía dura"), _G_TIRO, _PCT, 0, 100),
    "acierto_implacable": (tr("Probabilidad de que acierte cada bala con la policía implacable"), _G_TIRO, _PCT, 0, 100),
    "dano_normal": (tr("Daño de cada bala con la policía normal"), _G_TIRO, tr("De los 100 de salud, antes de la dificultad y el chaleco."), 1, 100),
    "dano_dura": (tr("Daño de cada bala con la policía dura"), _G_TIRO, "", 1, 100),
    "dano_implacable": (tr("Daño de cada bala con la policía implacable"), _G_TIRO, "", 1, 100),
    "agachado": (tr("Acierto si estás agachado o agachada, por ciento del normal"), _G_TIRO, "", 0, 100),
    "vehiculo_dano": (tr("Daño al vehículo en el que vas, por ciento del de la bala"), _G_TIRO, "", 1, 1000),
    "vehiculo_pasa": (tr("Probabilidad de que la bala que da al vehículo te roce a ti"), _G_TIRO, _PCT, 0, 100),
}
_CIELO = {
    "pocos_min": (tr("Con «pocos», segundos entre uno y otro, como poco"), _G_CADA, _SEG, 5, 36000),
    "pocos_max": (tr("Con «pocos», como mucho"), _G_CADA, "", 5, 36000),
    "normal_min": (tr("Con «normal», como poco"), _G_CADA, "", 5, 36000),
    "normal_max": (tr("Con «normal», como mucho"), _G_CADA, "", 5, 36000),
    "muchos_min": (tr("Con «muchos», como poco"), _G_CADA, "", 5, 36000),
    "muchos_max": (tr("Con «muchos», como mucho"), _G_CADA, "", 5, 36000),
    "dentro_espera": (tr("Segundos que espera si no es buen momento"), _G_CADA, tr("Dentro de un sitio, con la policía detrás o volando tú."), 1, 3600),
    "recorrido": (tr("Metros a los que se le empieza y se le deja de oír"), _G_VUELO, "", 100, 5000),
    "desvio_max": (tr("Metros a los que pasa de ti, como mucho"), _G_VUELO, tr("0, siempre justo por encima."), 0, 1000),
}
_NOMBRES = {
    "pocos": (tr("Peatones con nombre con «unos pocos»"), tr("Cuántos"), _PCT, 1, 100),
    "mitad": (tr("Peatones con nombre con «la mitad»"), tr("Cuántos"), _PCT, 1, 100),
    "todos": (tr("Peatones con nombre con «todos los que se pueda»"), tr("Cuántos"), _PCT, 1, 100),
    "repaso": (tr("Segundos entre repaso y repaso, por si cambia la lista"), tr("Cuántos"), "", 0.2, 60),
}
_G_TRATO = tr("Lo que cambia entre vosotros")
_CONOCIDA = {
    "espera_pocas": (tr("Segundos entre un cruce y otro con «pocas veces»"), _G_CADA, _SEG, 1, 36000),
    "espera_normal": (tr("Segundos entre un cruce y otro con «normal»"), _G_CADA, "", 1, 36000),
    "espera_muchas": (tr("Segundos entre un cruce y otro con «a menudo»"), _G_CADA, "", 1, 36000),
    "prob": (tr("Pasado ese tiempo, probabilidad de que lo sea cada peatón nuevo"), _G_CADA, _PCT, 0, 100),
    "desde": (tr("Hora desde la que salen"), _G_CADA, "", 0, 23),
    "hasta": (tr("Hora hasta la que salen"), _G_CADA, "", 1, 24),
    "avisa_metros": (tr("Metros a los que se dice que está cerca"), _G_CADA, "", 2, 200),
    "al_lado_metros": (tr("Metros a los que se considera que estáis juntos"), _G_TRATO, "", 1, 50),
    "afinidad": (tr("Afinidad por saludar a alguien de tu Vida social"), _G_TRATO, tr("Una vez al día por persona."), 0, 100),
    "amistad": (tr("Amistad por saludar a alguien de tus conocidos"), _G_TRATO, tr("Una vez al día por persona."), 0, 100),
    "culpa_segundos": (tr("Segundos tras atacar en los que un golpe se toma por tuyo"), _G_TRATO, "", 0.1, 60),
    "susto_segundos": (tr("Segundos desde que le haces daño hasta que se dice lo que ha pasado"), _G_TRATO, "", 0.1, 60),
}
_ET_AVISO = {"frases_cierre_aviso": tr("Antes de cerrarlo"), "frases_cierre": tr("Al cerrarlo"), "frases_cierre_rendidos": tr("Los rendidos que se lleva una unidad"),
             "frases_cierre_escapan": tr("Los que se escapan")}
_ET_HELI = {"frases_aviso": tr("Lo que dice el altavoz antes de disparar"), "frases_consejo": tr("Qué hacer, yendo a pie"), "frases_consejo_coche": tr("Qué hacer, yendo en un vehículo"),
            "frases_sin_tiro": tr("Si estás a cubierto y no dispara"), "frases_dispara": tr("Al disparar"), "frases_falla": tr("Si no te da ninguna bala")}
_ET_CONOCIDA = {
    "frases_cruce": tr("Al tener cerca a la persona"), "frases_saludo_amable": tr("Te saluda alguien amable"), "frases_saludo_hablador": tr("Te saluda alguien hablador"),
    "frases_saludo_seco": tr("Te saluda alguien seco"), "frases_saludo_timido": tr("Te saluda alguien tímido"), "frases_saludo_chulo": tr("Te saluda alguien chulo"),
    "frases_saludo_pareja": tr("Te saluda tu pareja"), "frases_saludo_otra_vez": tr("Si le saludas otra vez"), "frases_despedida": tr("Al despedirte"),
    "frases_ataque": tr("Si le haces daño y es de tu Vida social"), "frases_ataque_conocido": tr("Si le haces daño y es de tus conocidos"),
    "frases_grave": tr("Si le tumbas y sobrevive"), "frases_muere": tr("Si le matas"),
}

ESQUEMAS = {
    "ajuste_aviso_pendientes": {"titulo": tr("De agente: los avisos que se quedan a medias"),
                                "resumen": lambda d: tr("Se cierran a los {n} segundos sin avances").format(n=d.get("plazo_normal", 240)),
                                "campos": _campos_de(aviso_pendientes.AJ, _AVISO, etiquetas=_ET_AVISO,
                                                     huecos={"frases_cierre_aviso": "{s}", "frases_cierre_rendidos": "{nombres}", "frases_cierre_escapan": "{nombres}"})},
    "ajuste_helicoptero_ataque": {"titulo": tr("El helicóptero de la policía que dispara"),
                                  "resumen": lambda d: tr("Avisa {n} segundos antes, con la policía normal").format(n=d.get("aviso_normal", 6)),
                                  "campos": _campos_de(helicoptero_ataque.AJ, _HELI, etiquetas=_ET_HELI,
                                                       huecos={"frases_consejo": "{s}", "frases_consejo_coche": "{s}"})},
    "ajuste_cielo_ambiente": {"titulo": tr("Aviones y helicópteros que pasan: cada cuánto"),
                              "resumen": lambda d: tr("Con «normal», entre {a} y {b} segundos").format(a=d.get("normal_min", 240), b=d.get("normal_max", 540)),
                              "campos": _campos_de(cielo_ambiente.AJ, _CIELO)},
    "aparato_cielo": {"titulo": tr("Aparato que cruza el cielo"), "resumen": lambda d: d.get("nombre") or d.get("id", ""), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True),
        c("sonido", tr("Sonido"), "ref", tr("Suena en bucle mientras pasa."), ref="sonido", req=True, defecto="avion_cielo"),
        c("velocidad", tr("Metros por segundo"), "entero", minimo=1, maximo=400, defecto=60),
        c("altura", tr("Altura a la que se le oye, en metros"), "entero", minimo=1, maximo=1000, defecto=60),
        c("volumen", tr("Volumen, por ciento"), "entero", minimo=1, maximo=100, defecto=80),
        c("tono", tr("Tono del sonido"), "decimal", tr("1 es el suyo; menos, más grave."), minimo=0.3, maximo=2.0, defecto=1.0),
        c("peso", tr("Cuántas veces sale frente a los demás"), "decimal", tr("El doble de peso, el doble de veces."), minimo=0.1, maximo=100, defecto=1.0),
        c("frase", tr("Lo que se dice cuando pasa"), ayuda=tr("Hueco: {hacia}, el punto cardinal hacia el que va. Vacía, no se dice nada.")),
    ]},
    "ajuste_nombres_gente": {"titulo": tr("Peatones con los nombres del jugador"),
                             "resumen": lambda d: tr("Con «unos pocos», {n} de cada cien").format(n=d.get("pocos", 20)),
                             "campos": _campos_de(nombres_gente.AJ, _NOMBRES, ("repaso",))},
    "ajuste_gente_conocida": {"titulo": tr("Cruzarte por la calle con gente que conoces"),
                              "resumen": lambda d: tr("Con «normal», cada {n} segundos o más").format(n=d.get("espera_normal", 600)),
                              "campos": _campos_de(gente_conocida.AJ, _CONOCIDA, ("culpa_segundos", "susto_segundos"), etiquetas=_ET_CONOCIDA,
                                                   huecos=dict({k: "{n}, {o}" for k in gente_conocida.AJ._l}, frases_cruce="{quien}, {donde}"))},
}
SECCIONES = [("aviso_pendientes", tr("De agente: los avisos que se quedan a medias"), "ajuste_aviso_pendientes"),
             ("helicoptero_ataque", tr("El helicóptero de la policía que dispara"), "ajuste_helicoptero_ataque"),
             ("cielo_ambiente", tr("Aviones y helicópteros que pasan: cada cuánto"), "ajuste_cielo_ambiente"),
             ("aparatos_cielo", tr("Aviones y helicópteros que pasan: cuáles"), "aparato_cielo"),
             ("nombres_gente", tr("Peatones con los nombres del jugador"), "ajuste_nombres_gente"),
             ("gente_conocida", tr("Cruzarte por la calle con gente que conoces"), "ajuste_gente_conocida")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    nuevas = [x for x in SECCIONES if not any(s[0] == x[0] for s in secciones)]
    pos = next((k for k, x in enumerate(secciones) if x[0] == "policia_dureza"), len(secciones) - 1) + 1
    secciones[pos:pos] = nuevas
