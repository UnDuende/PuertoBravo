"""Esquema del editor para la vida social del foro (1.8.3; data/datos/social_foro.json; juego/llevar_conocido.py,
coche_pareja.py, suenos.py, dormir_calle.py y contactos_carcel.py): que te lleve alguien que conoces, el coche de tu
pareja, los sueños de la gente y su catálogo, dormir en la calle y sus sitios, y tus contactos de la cárcel. Añade además
a la ficha de las personas y de los perfiles de Brava Cita sus sueños, su orgullo y su coche, y a la de los presos lo que
cuentan de su vida fuera."""
from juego.i18n import tr
from juego import agresion_social, coche_pareja, contactos_carcel, dormir_calle, llevar_conocido, recuperar_regalo, suenos


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_QUIEN = tr("Quién te lleva")
_G_SI = tr("Si dice que sí")
_G_VIAJE = tr("El viaje")
_G_PRESTA = tr("El préstamo")
_G_DEV = tr("Al devolverlo")
_G_PIDE = tr("Te pide el tuyo")
_G_RECLAMO = tr("Si te lo devuelve mal")
_G_PRECIO = tr("Lo que te pide por él")
_G_NEGOCIAR = tr("Negociar")
_G_ACEPTA = tr("Si acepta tu ayuda")
_G_CUMPLE = tr("Al cumplirse")
_G_RIESGO = tr("Los riesgos")
_G_EFECTO = tr("Lo que te pasa")
_G_HABLAR = tr("Hablar y quedar")
_G_FAVOR = tr("Favores y soplos")

_NUM_LLEVAR = {
    "afinidad_amigos": (tr("Relación que hace falta, con tu pareja y tus amistades"), _G_QUIEN, tr("De 0 a 100. Tu pareja siempre puede."), 0, 100),
    "afinidad_conocidos": (tr("Relación que hace falta, con cualquier conocido"), _G_QUIEN, tr("De 0 a 100."), 0, 100),
    "confianza_baja": (tr("Multiplica esa relación con la confianza baja"), _G_QUIEN, tr("Opciones, La confianza que hace falta para que te lleven."), 0.05, 5),
    "confianza_alta": (tr("Multiplica esa relación con la confianza alta"), _G_QUIEN, "", 0.05, 5),
    "si_base": (tr("Probabilidad base de que diga que sí, por ciento"), _G_SI, "", 0, 100),
    "si_afinidad": (tr("Lo que suma la relación"), _G_SI, tr("Con relación 100 suma esto entero; con 50, la mitad."), 0, 100),
    "si_pareja": (tr("Lo que suma ser tu pareja"), _G_SI, "", 0, 100),
    "noche_desde": (tr("Hora desde la que es de madrugada"), _G_SI, tr("De 0 a 23."), 0, 23),
    "noche_hasta": (tr("Hora hasta la que es de madrugada"), _G_SI, "", 0, 24),
    "noche_resta": (tr("Lo que resta pedirlo de madrugada"), _G_SI, "", 0, 100),
    "busqueda_max": (tr("Con más estrellas de búsqueda que estas, no te lleva"), _G_SI, "", 0, 6),
    "espera_min": (tr("Segundos que tarda en llegar, como poco"), _G_VIAJE, tr("Si se lo pides por teléfono."), 1, 600),
    "espera_max": (tr("Segundos que tarda en llegar, como mucho"), _G_VIAJE, "", 1, 600),
    "metros_tu_coche": (tr("Metros a los que tiene que estar tu coche"), _G_VIAJE, tr("Para que te lleve en el tuyo."), 1, 500),
    "charla_poca_min": (tr("Segundos entre frase y frase con poca charla, como poco"), _G_VIAJE, tr("Opciones, La charla cuando te llevan en coche."), 1, 3600),
    "charla_poca_max": (tr("Segundos entre frase y frase con poca charla, como mucho"), _G_VIAJE, "", 1, 3600),
    "charla_normal_min": (tr("Segundos entre frase y frase de vez en cuando, como poco"), _G_VIAJE, "", 1, 3600),
    "charla_normal_max": (tr("Segundos entre frase y frase de vez en cuando, como mucho"), _G_VIAJE, "", 1, 3600),
    "charla_mucha_min": (tr("Segundos entre frase y frase con mucha charla, como poco"), _G_VIAJE, "", 1, 3600),
    "charla_mucha_max": (tr("Segundos entre frase y frase con mucha charla, como mucho"), _G_VIAJE, "", 1, 3600),
    "afinidad_viaje": (tr("Relación que sube con la charla de un viaje"), _G_VIAJE, tr("Una vez por viaje."), 0, 100),
    "despedida_segundos": (tr("Segundos hasta que se despide al bajarte"), _G_VIAJE, "", 0, 60),
    "metros_junto": (tr("Metros de su coche a los que se cuenta que estáis juntos"), _G_VIAJE,
                     tr("Si vas en su coche, o a pie a esta distancia mientras te espera, su ficha de Vida social es como estar en persona."), 0, 50),
}
_FRASES_LLEVAR = {
    "frases_si": tr("Dice que sí, en persona"), "frases_si_telefono": (tr("Dice que sí, por teléfono"), "{n} y {cuanto}"),
    "frases_si_tu_coche": tr("Dice que sí, en tu coche"), "frases_si_tu_coche_telefono": (tr("Dice que sí, en tu coche, por teléfono"), "{n} y {cuanto}"),
    "frases_no": tr("Dice que no"), "frases_no_noche": tr("Dice que no, de madrugada"), "frases_no_policia": tr("Dice que no, con la policía detrás"),
    "frases_llega": tr("Llega con su coche"), "frases_llega_a_pie": tr("Llega andando a tu coche"), "frases_espera": tr("Te espera"),
    "frases_marcha": tr("Arranca"), "frases_llegada": tr("Habéis llegado"), "frases_destino": tr("Pregunta a dónde"),
    "frases_adios": tr("Se despide y se va con su coche"), "frases_adios_tu_coche": tr("Se despide y te devuelve las llaves"),
    "frases_parar": tr("Para donde le pides"), "frases_no_llega": tr("No encuentra cómo llegar"),
    "frases_charla": tr("La charla por el camino"), "frases_charla_pareja": tr("La charla, si es tu pareja"),
    "frases_charla_noche": tr("La charla, de noche"), "frases_charla_lluvia": tr("La charla, con lluvia"),
    "frases_coche_gesto": tr("En el coche: un baile o un masaje, cuando bajéis"), "frases_coche_cita": tr("En el coche: la cita, que te lleve al sitio"),
    "frases_coche_noche": tr("En el coche: la noche, en una casa o un hotel"), "frases_coche_otro": tr("En el coche: un plan o la boda, cuando bajéis"),
}

_NUM_COCHE = {
    "afinidad_minima": (tr("Relación que hace falta"), _G_PRESTA, tr("De 0 a 100."), 0, 100),
    "citas_minimas": (tr("Citas que hace falta haber tenido"), _G_PRESTA, "", 0, 1000),
    "si_base": (tr("Probabilidad base de que diga que sí, por ciento"), _G_PRESTA, "", 0, 100),
    "si_afinidad": (tr("Lo que suma la relación"), _G_PRESTA, tr("Con relación 100 suma esto entero."), 0, 100),
    "noche_resta": (tr("Lo que resta pedirlo de madrugada"), _G_PRESTA, tr("La madrugada es la de Que te lleve alguien que conoces."), 0, 100),
    "incidente_resta": (tr("Lo que resta si la última vez se lo devolviste mal"), _G_PRESTA, "", 0, 100),
    "incidentes_dias": (tr("Días que se acuerda de que se lo devolviste mal"), _G_PRESTA, "", 0, 3650),
    "espera_dias": (tr("Días hasta poder volver a pedírselo"), _G_PRESTA, "", 0, 365),
    "plazo_corto": (tr("Horas de plazo, cortas"), _G_PRESTA, tr("Opciones, Cuánto tiempo te deja su coche."), 1, 720),
    "plazo_normal": (tr("Horas de plazo, normales"), _G_PRESTA, "", 1, 720),
    "plazo_largo": (tr("Horas de plazo, largas"), _G_PRESTA, "", 1, 720),
    "metros_devolver": (tr("Metros a los que tiene que estar su coche al devolverlo"), _G_DEV, "", 1, 1000),
    "dano_pct": (tr("Golpes que nota: daño perdido, por ciento"), _G_DEV, "", 0, 100),
    "gasolina_pct": (tr("Por debajo de este depósito, por ciento, se queja"), _G_DEV, "", 0, 100),
    "tarde_minutos": (tr("Minutos de cortesía tras el plazo"), _G_DEV, "", 0, 1440),
    "enfado_dano": (tr("Relación que baja por los golpes"), _G_DEV, "", 0, 100),
    "enfado_gasolina": (tr("Relación que baja por la gasolina"), _G_DEV, "", 0, 100),
    "enfado_tarde": (tr("Relación que baja por llegar tarde"), _G_DEV, "", 0, 100),
    "enfado_policia": (tr("Relación que baja por la policía"), _G_DEV, "", 0, 100),
    "enfado_perdido": (tr("Relación que baja si lo pierdes"), _G_DEV, tr("Si te lo roban o lo destrozas."), 0, 100),
    "suave": (tr("Multiplica el enfado con poco enfado"), _G_DEV, tr("Opciones, Cuánto se enfada si le devuelves mal el coche."), 0.05, 5),
    "fuerte": (tr("Multiplica el enfado con mucho enfado"), _G_DEV, "", 0.05, 5),
    "afinidad_bien": (tr("Relación que sube si está como lo dejó"), _G_DEV, "", 0, 100),
    "pagar_pct": (tr("Lo que le pagas si lo pierdes, por ciento de su precio"), _G_DEV, "", 0, 100),
    "pide_prob": (tr("Probabilidad cada medianoche de que te pida el tuyo, por ciento"), _G_PIDE, "", 0, 100),
    "pide_pocas": (tr("Multiplica esa probabilidad con pocas veces"), _G_PIDE, "", 0.05, 10),
    "pide_a_menudo": (tr("Multiplica esa probabilidad con a menudo"), _G_PIDE, "", 0.05, 10),
    "pide_dias_min": (tr("Días que se lo queda, como poco"), _G_PIDE, "", 1, 365),
    "pide_dias_max": (tr("Días que se lo queda, como mucho"), _G_PIDE, "", 1, 365),
    "pide_afinidad_si": (tr("Relación que sube si se lo dejas"), _G_PIDE, "", 0, 100),
    "pide_afinidad_no": (tr("Relación que baja si no se lo dejas"), _G_PIDE, "", 0, 100),
    "vuelve_dano_pct": (tr("Probabilidad de que te lo devuelva con un golpe, por ciento"), _G_PIDE, "", 0, 100),
    "vuelve_dano": (tr("Daño de ese golpe"), _G_PIDE, "", 0, 1000),
    "vuelve_gasolina_pct": (tr("Probabilidad de que te lo devuelva sin gasolina, por ciento"), _G_PIDE, "", 0, 100),
    "vuelve_gasolina": (tr("Gasolina que le deja entonces, por ciento del depósito"), _G_PIDE, "", 0, 100),
    "reclamo_dias": (tr("Días que tienes para reclamarle"), _G_RECLAMO, tr("Opciones, Reclamar si te devuelve mal el coche."), 1, 365),
    "reclamo_enfado": (tr("Relación que baja si le reclamas"), _G_RECLAMO, "", 0, 100),
    "reclamo_cuidado": (tr("Multiplica la probabilidad de que vuelva mal la siguiente vez"), _G_RECLAMO, tr("Después de reclamarle: con 0,4, menos de la mitad."), 0, 1),
    "pasar_afinidad": (tr("Relación que sube si lo dejas pasar"), _G_RECLAMO, "", 0, 100),
    "arreglo_base": (tr("Probabilidad de que pague el arreglo, por ciento"), _G_RECLAMO, "", 0, 100),
    "arreglo_afinidad": (tr("Lo que le suma la relación"), _G_RECLAMO, tr("Con relación 100 suma esto entero."), 0, 100),
    "arreglo_si": (tr("Relación que baja si lo paga"), _G_RECLAMO, "", 0, 100),
    "arreglo_no": (tr("Relación que baja si no lo paga"), _G_RECLAMO, "", 0, 100),
}
_FRASES_COCHE = {
    "frases_si": (tr("Te lo deja"), "{n} y {plazo}"), "frases_no": tr("No te lo deja"), "frases_no_incidente": tr("No, por lo de la última vez"),
    "frases_no_policia": tr("No, con la policía detrás"), "frases_esta_aqui": (tr("Dónde está su coche"), "{coche} y {situar}"),
    "frases_recordar": tr("Te recuerda que se lo devuelvas"), "frases_tarde": tr("Llegas tarde"), "frases_bien": tr("Se lo devuelves bien"),
    "frases_danado": tr("Con golpes"), "frases_gasolina": tr("Sin gasolina"), "frases_retraso": tr("Tarde"), "frases_policia": tr("Con la policía detrás"),
    "frases_perdido": tr("Lo has perdido"), "frases_pagar": (tr("Le pagas"), "{euros}"), "frases_pide": (tr("Te pide el tuyo"), "{n} y {coche}"),
    "frases_prestas": (tr("Se lo dejas"), "{n} y {coche}"), "frases_no_prestas": (tr("No se lo dejas"), "{n} y {coche}"),
    "frases_vuelve": (tr("Te lo devuelve"), "{n}, {coche} y {casa}"), "frases_vuelve_dano": (tr("Te lo devuelve con un golpe"), "{n}, {coche} y {casa}"),
    "frases_vuelve_gasolina": (tr("Te lo devuelve sin gasolina"), "{n}, {coche} y {casa}"),
    "frases_vuelve_calle": (tr("Te lo devuelve, si estaba en la calle"), "{n} y {coche}"),
    "frases_vuelve_dano_calle": (tr("Te lo devuelve con un golpe, si estaba en la calle"), "{n} y {coche}"),
    "frases_vuelve_gasolina_calle": (tr("Te lo devuelve sin gasolina, si estaba en la calle"), "{n} y {coche}"),
    "frases_vuelve_y_gasolina": tr("Además del golpe, sin gasolina"),
    "frases_reclamas": tr("Le reclamas"), "frases_dejas_pasar": tr("Lo dejas pasar"),
    "frases_paga": (tr("Paga el arreglo"), "{n} y {coche}"), "frases_no_paga": (tr("No paga el arreglo"), "{n} y {coche}"),
}
_LISTAS_COCHE = {"modelos": (tr("Coches que puede tener una persona"), tr("Identificadores de vehículos, uno por línea. A cada persona le toca uno, siempre el mismo, salvo que sus datos digan el suyo."))}

_NUM_REGALO = {
    "precio_pareja": (tr("Precio si es tu pareja, por ciento de lo que vale"), _G_PRECIO, "", 1, 1000),
    "precio_amistad": (tr("Precio con buena relación, por ciento"), _G_PRECIO, "", 1, 1000),
    "precio_normal": (tr("Precio con una relación normal, por ciento"), _G_PRECIO, "", 1, 1000),
    "precio_mal": (tr("Precio si os lleváis mal, por ciento"), _G_PRECIO, "", 1, 1000),
    "afinidad_amistad": (tr("Relación desde la que es buena"), _G_PRECIO, tr("De 0 a 100."), 0, 100),
    "afinidad_mal": (tr("Relación por debajo de la que os lleváis mal"), _G_PRECIO, tr("De 0 a 100."), 0, 100),
    "tomado_pct": (tr("Lo que cuenta un local que habías tomado, por ciento"), _G_PRECIO, tr("De lo que vale el local: no te llevas los papeles, solo vuelve a pagarte."), 1, 1000),
    "facil": (tr("Multiplica el precio con fácil"), _G_PRECIO, tr("Opciones, Recuperar lo que regalaste. Lo que acepta se divide por esto."), 0.05, 10),
    "dificil": (tr("Multiplica el precio con difícil"), _G_PRECIO, "", 0.05, 10),
    "regateo_pct": (tr("Lo que ofreces al regatear, por ciento de lo que pide"), _G_NEGOCIAR, "", 1, 100),
    "regateo_base": (tr("Probabilidad de que acepte el regateo, por ciento"), _G_NEGOCIAR, "", 0, 100),
    "regateo_afinidad": (tr("Lo que le suma la relación"), _G_NEGOCIAR, tr("Con relación 100 suma esto entero."), 0, 100),
    "gratis_afinidad": (tr("Probabilidad de que te lo devuelva sin pagar con relación 100, por ciento"), _G_NEGOCIAR, "", 0, 100),
    "no_regateo": (tr("Relación que baja si no acepta el regateo"), _G_NEGOCIAR, "", 0, 100),
    "no_gratis": (tr("Relación que baja si no te lo devuelve"), _G_NEGOCIAR, "", 0, 100),
    "si_gratis": (tr("Relación que baja aunque te lo devuelva sin pagar"), _G_NEGOCIAR, "", 0, 100),
    "espera_dias": (tr("Días hasta poder volver a negociar si dice que no"), _G_NEGOCIAR, "", 0, 365),
}
_FRASES_REGALO = {
    "frases_vendido": (tr("Se lo compras"), "{n}, {local} y {euros}"), "frases_regateo_si": (tr("Acepta el regateo"), "{n}, {local} y {euros}"),
    "frases_regateo_no": (tr("No acepta el regateo"), "{n}, {local} y {euros}"), "frases_gratis_si": (tr("Te lo devuelve sin pagar"), "{n} y {local}"),
    "frases_gratis_no": (tr("No te lo devuelve"), "{n} y {local}"), "frases_espera": (tr("Aún no quiere volver a hablarlo"), "{n} y {dias}"),
}

_NUM_SUENOS = {
    "afinidad_minima": (tr("Relación con la que te cuenta su sueño"), _G_ACEPTA, tr("De 0 a 100. Tu pareja siempre."), 0, 100),
    "orgullo_base": (tr("Orgullo de quien no lo dice en sus datos"), _G_ACEPTA, tr("De 0 a 100: más alto, más le cuesta aceptar."), 0, 100),
    "orgullo_afinidad": (tr("Orgullo que quita la relación"), _G_ACEPTA, tr("Con relación 100 quita esto entero."), 0, 100),
    "orgullo_pareja": (tr("Orgullo que quita ser tu pareja"), _G_ACEPTA, "", 0, 100),
    "orgullo_facil": (tr("Multiplica el orgullo con poco orgullo"), _G_ACEPTA, tr("Opciones, Lo que les cuesta aceptar tu ayuda."), 0, 5),
    "orgullo_dificil": (tr("Multiplica el orgullo con mucho orgullo"), _G_ACEPTA, "", 0, 5),
    "rechazo_dias": (tr("Días hasta poder volver a ofrecerle ayuda si dice que no"), _G_ACEPTA, "", 0, 365),
    "afinidad_ayuda": (tr("Relación que sube si acepta dinero"), _G_ACEPTA, tr("Si le das todo lo que cuesta su sueño, esto entero; si le das una parte, esa parte."), 0, 100),
    "ahorro_dia_pct": (tr("Lo que ahorra cada día, por ciento de su sueño"), _G_CUMPLE, tr("Con 1, unos cien días para conseguirlo sola."), 0, 100),
    "afinidad_cumplir": (tr("Relación que sube si se cumple con tu ayuda"), _G_CUMPLE, "", 0, 100),
    "animo_cumplir": (tr("Ánimo que te sube"), _G_CUMPLE, "", 0, 100),
    "prestigio_cumplir": (tr("Prestigio que te da"), _G_CUMPLE, "", 0, 100),
    "invita_animo": (tr("Ánimo que te sube cuando te invita en su negocio"), _G_CUMPLE, "", 0, 100),
    "nuevo_rapido": (tr("Días hasta otro sueño, enseguida"), _G_CUMPLE, tr("Opciones, Cada cuánto tienen un sueño nuevo."), 1, 3650),
    "nuevo_normal": (tr("Días hasta otro sueño, a los pocos días"), _G_CUMPLE, "", 1, 3650),
    "nuevo_lento": (tr("Días hasta otro sueño, al cabo de un mes"), _G_CUMPLE, "", 1, 3650),
    "plazo_min": (tr("Días mínimos hasta cumplirse un sueño pagado, en unos días"), _G_CUMPLE,
                  tr("Opciones, Cuánto tarda en cumplirse un sueño pagado. Entre el mínimo y el máximo, al azar."), 1, 365),
    "plazo_max": (tr("Días máximos hasta cumplirse un sueño pagado, en unos días"), _G_CUMPLE, "", 1, 365),
    "plazo_semana": (tr("Días hasta cumplirse un sueño pagado, en una semana"), _G_CUMPLE, "", 1, 365),
}
_FRASES_SUENOS = {
    "frases_sueno": (tr("Te cuenta su sueño"), "{n}, {sueno}, {ahorro} y {total}"), "frases_acepta_dinero": tr("Acepta tu dinero"),
    "frases_rechaza": tr("No acepta tu ayuda"), "frases_cumplido": (tr("Se cumple con tu ayuda"), "{n} y {sueno}"),
    "frases_cumplido_solo": (tr("Lo consigue sola"), "{n}, {sueno} y {Sueno}, lo que dice cuando se cumple"),
    "frases_negocio": (tr("Le regalas un negocio"), "{n} y {local}"), "frases_vehiculo": (tr("Le regalas un vehículo"), "{n} y {coche}"),
    "frases_invita": (tr("Te invita a su negocio"), "{n} y {local}"), "frases_local": (tr("Te saluda en su negocio"), "{n} y {local}"),
    "frases_nuevo": (tr("Tiene otro sueño"), "{n} y {sueno}"), "frases_ya_hoy": tr("Ya habéis hablado hoy"),
    "frases_acepta_lejos": tr("Acepta tu dinero desde lejos, por transferencia"), "frases_rechaza_lejos": tr("No acepta tu ayuda desde lejos"),
    "frases_en_camino": (tr("Ya lo tiene todo y lo prepara unos días"), "{n} y {sueno}"),
    "frases_cumplido_lejos": (tr("Se cumple con tu ayuda y te lo cuenta por el móvil"), "{n}, {sueno} y {Sueno}"),
}

_NUM_DORMIR = {
    "horas_noche": (tr("Horas de una noche"), _G_EFECTO, "", 0.5, 24),
    "horas_cabezada": (tr("Horas de una cabezada"), _G_EFECTO, "", 0.5, 24),
    "riesgo_bajo": (tr("Multiplica el riesgo con el riesgo bajo"), _G_RIESGO, tr("Opciones, El riesgo de dormir en la calle."), 0, 10),
    "riesgo_alto": (tr("Multiplica el riesgo con el riesgo alto"), _G_RIESGO, "", 0, 10),
    "robo_pct": (tr("Probabilidad de que te roben, por ciento"), _G_RIESGO, tr("Antes del riesgo del sitio, el barrio y la hora."), 0, 100),
    "policia_pct": (tr("Probabilidad de que te despierte la policía, por ciento"), _G_RIESGO, "", 0, 100),
    "amable_pct": (tr("Probabilidad de que alguien te deje una manta, por ciento"), _G_RIESGO, "", 0, 100),
    "noche_factor": (tr("Multiplica el riesgo de noche"), _G_RIESGO, "", 0, 10),
    "banda_factor": (tr("Multiplica el riesgo en el barrio de una banda"), _G_RIESGO, tr("Y en los barrios peligrosos de la lista; divide en los tranquilos."), 0.1, 10),
    "busqueda_policia": (tr("Si te busca la policía, probabilidad de que te encuentre, por ciento"), _G_RIESGO, tr("Y te detiene."), 0, 100),
    "robo_min_pct": (tr("Lo que te roban de lo que llevas, por ciento, como poco"), _G_EFECTO, "", 0, 100),
    "robo_max_pct": (tr("Lo que te roban de lo que llevas, por ciento, como mucho"), _G_EFECTO, "", 1, 100),
    "multa": (tr("La multa, en euros"), _G_EFECTO, "", 0, 100000),
    "multa_pct": (tr("Probabilidad de multa en vez de mandarte circular, por ciento"), _G_EFECTO, "", 0, 100),
    "descanso": (tr("Lo que descansas en la calle"), _G_EFECTO, tr("De 0 a 1, y luego por lo del sitio: 1 es como en una cama."), 0.05, 1),
    "descanso_lluvia": (tr("Multiplica el descanso con lluvia"), _G_EFECTO, "", 0.05, 1),
    "descanso_frio": (tr("Multiplica el descanso con frío"), _G_EFECTO, "", 0.05, 1),
    "lluvia_salud": (tr("Salud que quita la lluvia"), _G_EFECTO, "", 0, 100),
    "lluvia_animo": (tr("Ánimo que quita la lluvia"), _G_EFECTO, "", 0, 100),
    "frio_salud": (tr("Salud que quita el frío"), _G_EFECTO, "", 0, 100),
    "frio_animo": (tr("Ánimo que quita el frío"), _G_EFECTO, "", 0, 100),
    "animo_dormir": (tr("Ánimo que quita dormir en la calle"), _G_EFECTO, "", 0, 100),
    "salud_dormir": (tr("Salud que recuperas durmiendo bien"), _G_EFECTO, tr("Por lo que descansas."), 0, 100),
    "manta_alivio": (tr("Lo que deja la manta de la lluvia o el frío"), _G_EFECTO, tr("De 0 a 1: con 0,5, la mitad."), 0, 1),
}
_FRASES_DORMIR = {
    "frases_acostarse": (tr("Te echas a dormir"), "{sitio}"), "frases_despertar": (tr("Te despiertas"), "{sitio}, {hora} y {descanso}"),
    "frases_robo": (tr("Te han robado"), "{euros}"), "frases_policia_multa": (tr("La policía te multa"), "{euros}"),
    "frases_policia_circular": (tr("La policía te manda circular"), "{hora}"), "frases_policia_buscado": tr("Te buscaban y te reconocen"),
    "frases_lluvia": tr("La lluvia"), "frases_frio": tr("El frío"), "frases_amable": tr("Alguien te deja una manta"),
    "descansos": tr("Cómo has dormido: mal, regular y bien, por ese orden"),
}
_LISTAS_DORMIR = {
    "estaciones_frias": (tr("Estaciones en las que hace frío"), tr("Una por línea, como en los datos de la ciudad: invierno, otoño...")),
    "barrios_peligrosos": (tr("Barrios peligrosos de más"), tr("Identificadores de barrios, uno por línea. Los de una banda ya lo son.")),
    "barrios_tranquilos": (tr("Barrios tranquilos"), tr("Identificadores de barrios, uno por línea.")),
}

_NUM_CARCEL = {
    "llamada_confianza": (tr("Confianza que sube al llamarle"), _G_HABLAR, "", 0, 100),
    "llamada_mal_pct": (tr("Probabilidad de que te pille de mal humor, por ciento"), _G_HABLAR, "", 0, 100),
    "llamada_mal_confianza": (tr("Confianza que baja si te pilla de mal humor"), _G_HABLAR, "", 0, 100),
    "quedar_confianza": (tr("Confianza que sube al quedar"), _G_HABLAR, tr("Si no apareces, baja la mitad."), 0, 100),
    "quedar_animo": (tr("Ánimo que te sube al quedar"), _G_HABLAR, "", 0, 100),
    "quedar_horas": (tr("Horas que te espera"), _G_HABLAR, "", 0.5, 72),
    "quedar_metros": (tr("Metros del sitio a los que se cuenta que has llegado"), _G_HABLAR, "", 1, 200),
    "olvido_dias": (tr("Días sin hablar desde los que se enfría la confianza"), _G_HABLAR, "", 1, 3650),
    "olvido_confianza": (tr("Confianza que baja cada día que pasa así"), _G_HABLAR, "", 0, 100),
    "favor_pct": (tr("Probabilidad de que te pida un favor al hablar, por ciento"), _G_FAVOR, "", 0, 100),
    "soplo_pct": (tr("Probabilidad de que te dé un soplo al hablar, por ciento"), _G_FAVOR, "", 0, 100),
    "favor_pocas": (tr("Multiplica esas probabilidades con pocas veces"), _G_FAVOR, tr("Opciones, Favores y soplos de tus contactos de la cárcel."), 0, 10),
    "favor_a_menudo": (tr("Multiplica esas probabilidades con a menudo"), _G_FAVOR, "", 0, 10),
    "favor_min": (tr("Dinero que te pide, como poco"), _G_FAVOR, "", 1, 1000000),
    "favor_max": (tr("Dinero que te pide, como mucho"), _G_FAVOR, "", 1, 1000000),
    "favor_confianza": (tr("Confianza que sube si se lo prestas"), _G_FAVOR, "", 0, 100),
    "favor_negar": (tr("Confianza que baja si no se lo prestas o no te lo devuelve"), _G_FAVOR, "", 0, 100),
    "favor_devuelve_pct": (tr("Probabilidad de que te lo devuelva, por ciento"), _G_FAVOR, tr("Más con mucha confianza, menos con poca."), 0, 100),
    "favor_interes_pct": (tr("Lo que te devuelve de más, por ciento"), _G_FAVOR, "", 0, 1000),
    "favor_dias": (tr("Días hasta que te lo devuelve"), _G_FAVOR, "", 1, 365),
    "soplo_min": (tr("Dinero de un soplo, como poco"), _G_FAVOR, "", 1, 1000000),
    "soplo_max": (tr("Dinero de un soplo, como mucho"), _G_FAVOR, "", 1, 1000000),
    "soplo_metros": (tr("Metros del sitio del soplo a los que lo encuentras"), _G_FAVOR, "", 1, 200),
    "soplo_horas": (tr("Horas que dura un soplo"), _G_FAVOR, "", 0.5, 240),
    "soplo_estrella_pct": (tr("Probabilidad de que la policía se fije al cogerlo, por ciento"), _G_FAVOR, "", 0, 100),
}
_FRASES_CARCEL = {
    "frases_llamada": tr("Le llamas, sea quien sea"), "frases_llamada_encargos": tr("Le llamas, si pasa encargos"), "frases_llamada_banda": tr("Le llamas, si es de una banda"),
    "frases_llamada_mal": tr("Te pilla de mal humor"), "frases_quedar": (tr("Quedáis"), "{apodo} y {lugar}"), "frases_quedada": tr("Os veis"),
    "frases_planton": tr("No apareces"), "frases_favor": (tr("Te pide dinero"), "{apodo} y {euros}"), "frases_favor_si": tr("Se lo prestas"),
    "frases_favor_no": tr("No se lo prestas"), "frases_devuelve": (tr("Te lo devuelve"), "{apodo} y {euros}"), "frases_no_devuelve": tr("No te lo devuelve"),
    "frases_soplo": (tr("Te da un soplo"), "{apodo} y {lugar}"), "frases_soplo_cobrar": (tr("Encuentras lo del soplo"), "{apodo} y {euros}"),
    "frases_soplo_tarde": tr("Llegas tarde al soplo"),
}
_LISTAS_CARCEL = {"tipos_quedar": (tr("Tipos de lugar donde se queda"), tr("Uno por línea: taberna, bar... Se queda en el más cercano."))}

_G_AG_CULPA = tr("Cuándo es cosa tuya")
_G_AG_EFECTO = tr("Lo que pasa")
_NUM_AGRESION = {
    "culpa_segundos": (tr("Segundos desde tu último ataque en que un golpe a su coche es cosa tuya"), _G_AG_CULPA, tr("Un disparo o una granada tuya hace poco."), 0, 120),
    "embestir_metros": (tr("Metros entre tu vehículo y el suyo para que el golpe sea una embestida tuya"), _G_AG_CULPA, "", 0, 50),
    "afinidad_herida": (tr("Relación que baja si sobrevive"), _G_AG_EFECTO, tr("De 0 a 100."), 0, 100),
    "miedo_dias": (tr("Días que te tiene miedo"), _G_AG_EFECTO, tr("0, para siempre."), 0, 3650),
    "denuncia_pct": (tr("Probabilidad de que te denuncie si sobrevive, por ciento"), _G_AG_EFECTO, "", 0, 100),
    "denuncia_puntos": (tr("Búsqueda que te cae por la denuncia"), _G_AG_EFECTO, "", 0, 10),
    "muerte_puntos": (tr("Búsqueda que te cae si muere"), _G_AG_EFECTO, tr("Si alguien lo ve; como un homicidio."), 0, 10),
    "animo_muerte": (tr("Ánimo que pierdes si muere"), _G_AG_EFECTO, "", 0, 100),
    "animo_herida": (tr("Ánimo que pierdes si sobrevive"), _G_AG_EFECTO, "", 0, 100),
}
_FRASES_AGRESION = {
    "frases_huye": tr("Huye en su coche"), "frases_huye_a_pie": tr("Sale malherido o malherida del coche y huye a pie"),
    "frases_muere": (tr("Muere en su coche"), "{n}, {el} (él o ella)"), "frases_fin": tr("Se acaba lo vuestro"),
    "frases_denuncia": tr("Te denuncia"), "frases_no_denuncia": tr("No te denuncia"), "frases_rechazo": tr("En su ficha y al pedirle algo: te tiene miedo"),
}

_ENTEROS = {"reclamo_dias", "reclamo_enfado", "pasar_afinidad", "arreglo_si", "arreglo_no", "no_regateo", "no_gratis", "si_gratis",
            "culpa_segundos", "miedo_dias", "denuncia_pct", "afinidad_herida", "animo_muerte", "animo_herida", "busqueda_max", "citas_minimas", "espera_dias", "pide_dias_min", "pide_dias_max", "rechazo_dias", "nuevo_rapido", "nuevo_normal", "nuevo_lento",
            "favor_min", "favor_max", "soplo_min", "soplo_max", "favor_dias", "olvido_dias", "multa"}


def _campos(aj, numeros, frases, listas=None, huecos_base="{n}"):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        if listas and k in listas:
            e, ayuda = listas[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        e, huecos = frases[k] if isinstance(frases[k], tuple) else (frases[k], huecos_base)
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")
                                         + tr(" {o} cambia si es hombre o mujer; [o|a], según seas protagonista hombre o mujer.")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    # su aspecto, para cuando sigue tu historia con la muerte permanente (vida_sigue.py, 1.8.4, foro)
    "aspecto_persona": {"titulo": tr("Su aspecto"), "campos": [
        c("pelo", tr("Su corte de pelo"), "ref", tr("Sin valor, el de siempre."), ref="peinado"),
        c("barba", tr("Su barba"), "ref", tr("Solo si puede tener barba. Sin valor, sin barba."), ref="barba"),
        c("tatuajes", tr("Sus tatuajes"), "lista", sub="tatuaje_persona"),
        c("peso", tr("Su peso"), "entero", tr("De 0 a 100, como el peso del cuerpo. Vacío, según su edad."), minimo=0, maximo=100),
        c("forma", tr("Su forma"), "entero", tr("De 0 a 100, como la forma del cuerpo. Vacío, según su edad."), minimo=0, maximo=100)]},
    "tatuaje_persona": {"titulo": tr("Tatuaje"), "resumen": lambda d: f"{d.get('t', '?')}, {d.get('z', '?')}", "campos": [
        c("t", tr("Tatuaje"), "ref", ref="tatuaje", req=True), c("z", tr("Zona del cuerpo"), "ref", ref="zona_tatuaje", req=True)]},
    "ajuste_llevar_conocido": {"titulo": tr("Que te lleve alguien que conoces: números y frases"),
                               "resumen": lambda d: tr("Con relación {a}, sí al {b} por ciento").format(a=d.get("afinidad_amigos", 35), b=d.get("si_base", 55)),
                               "campos": _campos(llevar_conocido.AJ, _NUM_LLEVAR, _FRASES_LLEVAR)},
    "ajuste_coche_pareja": {"titulo": tr("El coche de tu pareja: números y frases"),
                            "resumen": lambda d: tr("Con relación {a}, {b} horas de plazo").format(a=d.get("afinidad_minima", 65), b=d.get("plazo_normal", 10)),
                            "campos": _campos(coche_pareja.AJ, _NUM_COCHE, _FRASES_COCHE, _LISTAS_COCHE)},
    "ajuste_recuperar_regalo": {"titulo": tr("Recuperar lo que regalaste: números y frases"),
                                "ayuda": tr("El negocio que regalas a alguien para su sueño: cuánto te pide por vendértelo, cuándo acepta un regateo o devolvértelo, y lo que dice."),
                                "campos": _campos(recuperar_regalo.AJ, _NUM_REGALO, _FRASES_REGALO)},
    "ajuste_suenos_gente": {"titulo": tr("Los sueños de la gente: números y frases"),
                            "resumen": lambda d: tr("Ahorran el {a} por ciento al día").format(a=d.get("ahorro_dia_pct", 1)),
                            "campos": _campos(suenos.AJ, _NUM_SUENOS, _FRASES_SUENOS)},
    "sueno": {"titulo": tr("Sueño de una persona"), "resumen": lambda d: tr("{n}: {e} euros").format(n=d.get("nombre", "?"), e=d.get("dinero", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El que se pone en los sueños de una persona. Con el de uno que ya existe, el de tu mod lo sustituye.")),
        c("nombre", tr("Qué sueña"), req=True, ayuda=tr("En minúscula, tras «su sueño es»: «tener su propio bar».")),
        c("tipo", tr("Qué necesita"), "opcion", tr("Siempre se le puede ayudar con dinero. Con un negocio, también regalándole uno tuyo; con un vehículo, uno de tus garajes. "
                                                   "Con estudios y viaje, el dinero se ofrece como pagarle los estudios o el viaje."),
          ops=[("dinero", tr("Dinero")), ("negocio", tr("Un negocio")), ("vehiculo", tr("Un vehículo")), ("estudios", tr("Estudios")), ("viaje", tr("Un viaje"))], defecto="dinero"),
        c("dinero", tr("Lo que cuesta, en euros"), "entero", tr("Lo que tiene que ahorrar, o lo que le das."), minimo=1, maximo=100000000, defecto=1000),
        c("negocios", tr("Negocios comprados que le sirven"), "refs", tr("Negocios que se compran (tipo negocio). Si es un negocio tuyo de estos, se lo puedes regalar."), ref="lugar"),
        c("tipos_local", tr("Tipos de local tomado que le sirven"), "textos", tr("Uno por línea: bar, taberna, taller... Los locales que has tomado de estos tipos, se los puedes regalar.")),
        c("modelos", tr("Vehículos que le sirven"), "refs", tr("Sin marcar ninguno, cualquier coche o moto de tus garajes."), ref="modelo"),
        c("cumplido", tr("Lo que dice su ficha cuando se cumple"), ayuda=tr("Con mayúscula: «Tiene su propio bar». Si fue con un negocio, se añade cuál.")),
        c("oficio", tr("Su oficio desde que se cumple"), ayuda=tr("Vacío, sigue con el de siempre. Con mayúscula y sin punto: sustituye a la primera frase de su ficha y es lo que "
                                                                 "contesta si se le pregunta. Huecos: {o}, que es «a» en ella, y {h:él|ella}: «Dueñ{o} de su propio bar».")),
        c("plazo", tr("A corto o a largo plazo"), "opcion", tr("Solo para describirlo."), ops=[("corto", tr("Corto")), ("largo", tr("Largo"))], defecto="largo"),
        c("cualquiera", tr("Lo puede soñar cualquiera"), "si_no", tr("A quien no tiene sueños en sus datos le tocan uno o dos de estos, siempre los mismos.")),
    ]},
    "ajuste_dormir_calle": {"titulo": tr("Dormir en la calle: números y frases"),
                            "resumen": lambda d: tr("Robo {a} por ciento, policía {b}").format(a=d.get("robo_pct", 14), b=d.get("policia_pct", 12)),
                            "campos": _campos(dormir_calle.AJ, _NUM_DORMIR, _FRASES_DORMIR, _LISTAS_DORMIR, huecos_base="")},
    "sitio_dormir": {"titulo": tr("Sitio donde dormir en la calle"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Cómo se dice"), req=True, ayuda=tr("En minúscula: «el cajero de {lugar}». {lugar} es el lugar que está cerca.")),
        c("coche", tr("Es tu coche"), "si_no", tr("Dormir dentro de un coche tuyo parado.")),
        c("defecto", tr("Es el sitio de siempre"), "si_no", tr("Donde duermes si no hay otro cerca: un banco de la calle.")),
        c("tipos_lugar", tr("Junto a lugares de estos tipos"), "textos", tr("Uno por línea: banco, casa, tienda...")),
        c("metros", tr("Metros a los que tiene que estar ese lugar"), "decimal", "", minimo=1, maximo=500, defecto=20),
        c("barrios", tr("En estos barrios"), "textos", tr("Identificadores de barrios, uno por línea: playa.")),
        c("riesgo", tr("Riesgo"), "decimal", tr("1 es lo normal; más alto, más fácil que te roben o te despierte la policía."), minimo=0, maximo=10, defecto=1),
        c("abrigo", tr("Cuánto abriga"), "decimal", tr("De 0 a 1: con 1, ni la lluvia ni el frío."), minimo=0, maximo=1, defecto=0),
        c("descanso", tr("Cuánto se descansa"), "decimal", tr("De 0 a 1: con 1, como en una cama, antes de lo de la calle."), minimo=0.05, maximo=1, defecto=0.6),
    ]},
    "ajuste_contactos_carcel": {"titulo": tr("Tus contactos de la cárcel, fuera: números y frases"),
                                "resumen": lambda d: tr("Favores {a} por ciento, soplos {b}").format(a=d.get("favor_pct", 25), b=d.get("soplo_pct", 25)),
                                "campos": _campos(contactos_carcel.AJ, _NUM_CARCEL, _FRASES_CARCEL, _LISTAS_CARCEL, huecos_base="{apodo}")},
    "ajuste_agresion_social": {"titulo": tr("Si atacas a alguien de tu vida social: números y frases"),
                               "resumen": lambda d: tr("Denuncia el {a} por ciento").format(a=d.get("denuncia_pct", 60)),
                               "campos": _campos(agresion_social.AJ, _NUM_AGRESION, _FRASES_AGRESION)},
}
SECCIONES = [("llevar_conocido", tr("Que te lleve alguien que conoces: números y frases"), "ajuste_llevar_conocido"),
             ("coche_pareja", tr("El coche de tu pareja: números y frases"), "ajuste_coche_pareja"),
             ("suenos_gente", tr("Los sueños de la gente: números y frases"), "ajuste_suenos_gente"),
             ("recuperar_regalo", tr("Recuperar lo que regalaste: números y frases"), "ajuste_recuperar_regalo"),
             ("suenos", tr("Los sueños de la gente: sueños"), "sueno"),
             ("dormir_calle", tr("Dormir en la calle: números y frases"), "ajuste_dormir_calle"),
             ("sitios_dormir", tr("Dormir en la calle: sitios"), "sitio_dormir"),
             ("contactos_carcel", tr("Tus contactos de la cárcel, fuera: números y frases"), "ajuste_contactos_carcel"),
             ("agresion_social", tr("Si atacas a alguien de tu vida social: números y frases"), "ajuste_agresion_social")]

_CAMPOS_PERSONA = [
    c("suenos", tr("Sus sueños"), "refs", tr("Por orden: el primero es el de ahora y, cuando lo cumpla, vienen los demás. Sin ninguno, le tocan uno o dos de los que puede soñar cualquiera."),
      ref="sueno"),
    c("orgullo", tr("Su orgullo"), "entero", tr("De 0 a 100: más alto, más le cuesta aceptar tu ayuda para su sueño. Vacío, el de los números de los sueños."), minimo=0, maximo=100),
    c("coche", tr("Su coche"), "ref", tr("El que lleva cuando te lleva o te lo presta. Sin valor, uno de los de los números del coche de tu pareja, siempre el mismo."), ref="modelo"),
    c("aspecto", tr("Su aspecto"), "objeto", tr("Su pelo, su barba, sus tatuajes, su peso y su forma: los que tiene si sigue tu historia al morir, con la muerte "
                                               "permanente. Sin valor, uno según su edad."), sub="aspecto_persona"),
]
_CAMPOS_PRESO = [
    c("fuera", tr("Lo que cuenta de su vida fuera"), "textos", tr("Una por línea; si te dejó su contacto, te lo cuenta al llamarle. Huecos: {apodo}.")),
]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    for nombre in ("persona", "perfil_citas"):
        esq = esquemas.get(nombre)
        if esq is None:
            continue
        pos = next((k for k, x in enumerate(esq["campos"]) if x["k"] in ("desc", "bio")), len(esq["campos"]) - 1) + 1
        for campo in _CAMPOS_PERSONA:
            if not any(x["k"] == campo["k"] for x in esq["campos"]):
                esq["campos"].insert(pos, dict(campo))
                pos += 1
    esq = esquemas.get("preso")
    if esq is not None:
        pos = next((k for k, x in enumerate(esq["campos"]) if x["k"] == "reencuentro"), len(esq["campos"]) - 1) + 1
        for campo in _CAMPOS_PRESO:
            if not any(x["k"] == campo["k"] for x in esq["campos"]):
                esq["campos"].insert(pos, dict(campo))
                pos += 1
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mascotas_perdidas"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
