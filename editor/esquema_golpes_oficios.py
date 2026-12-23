"""Esquema del editor para golpes, oficios y encargos (1.8.3; data/datos/golpes_oficios.json; juego/golpes_oficios.py y sus
módulos): preparar el golpe escuchando, los disfraces y uniformes, los duelos a navaja, las grabaciones por capas y el
detective privado, los sitios abandonados, el fraude al seguro, los recados de los vecinos, los rituales del oficio, las
asignaturas sueltas, las carreras ilegales y el furgón blindado robado. Cada parte tiene sus números y frases, y sus catálogos."""
import re

from juego.i18n import tr
from juego import reconocimiento, disfraces, duelos, grabaciones, sitios_abandonados, fraude_seguro, recados, rituales, asignaturas, carreras_ilegales, furgon_blindado


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_NUM = tr("Números")
_G_OPC = tr("Según la opción")
_FRASES = tr("Frases")
_LISTAS = tr("Listas")
_GENERO = [("h", tr("En masculino")), ("m", tr("En femenino"))]


def _campos(aj, numeros, frases, listas=None, enteros=()):
    """Los campos de una sección de números y frases: cada número con su etiqueta, ayuda, mínimo y máximo; cada lista de
    frases con los huecos que usan las de serie."""
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        if k in aj._cero and minimo > 0:
            minimo = 0
        campos.append(c(k, e, "entero" if k in enteros else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k, serie in aj._l.items():
        if listas and k in listas:
            e, ayuda = listas[k]
            campos.append(c(k, e, "textos", ayuda, grupo=_LISTAS))
            continue
        huecos = ", ".join(sorted(set(re.findall(r"\{[a-zA-Z_]+\}", " ".join(serie)))))
        ayuda = tr("Una por línea; se dice una al azar.") + (" " + tr("Huecos: {h}.").format(h=huecos) if huecos else "")
        if any("[" in x and "|" in x for x in serie):
            ayuda += " " + tr("[o|a] se dice según tu protagonista.")
        campos.append(c(k, frases.get(k, k), "textos", ayuda, grupo=_FRASES))
    return campos


# ====================================================================== preparar el golpe escuchando
_NUM_REC = {
    "radio_min": (tr("Metros como mínimo entre el sitio y cada cosa que se graba"), _G_NUM, "", 1, 200),
    "radio_max": (tr("Metros como mucho entre el sitio y cada cosa que se graba"), _G_NUM, "", 2, 300),
    "metros_grabar": (tr("Metros a los que hay que acercarse para grabar"), _G_NUM, "", 1, 50),
    "dias_valido": (tr("Días que vale lo grabado"), _G_NUM, tr("Con cero, no caduca."), 0, 60),
    "minutos_max": (tr("Minutos de juego que dura una salida a grabar"), _G_NUM, "", 1, 600),
    "lejos_metros": (tr("Metros desde los que el móvil deja de grabar"), _G_NUM, tr("Si te alejas tanto del sitio."), 10, 2000),
}
_FR_REC = {"frases_empezar": tr("Al salir a grabar"), "frases_grabado": tr("Al grabar una cosa"), "frases_todo": tr("Al tenerlo todo"),
           "frases_fin": tr("Al dejar de grabar"), "frases_lejos": tr("Al alejarte demasiado"), "frases_plan": tr("Al empezar el golpe con un plan")}

# ====================================================================== disfraces
_NUM_DIS = {
    "radio_zona": (tr("Metros alrededor de un sitio donde pega el uniforme"), _G_NUM, tr("Ahí suena su puerta de servicio y te pueden calar."), 5, 300),
    "metros_mira": (tr("Metros a los que te ve quien te puede calar"), _G_NUM, "", 1, 100),
    "sube": (tr("Sospecha que sube por segundo cuando te ve"), _G_NUM, tr("De 0 a 100: al llegar a 100, te descubre."), 0.1, 100),
    "baja": (tr("Sospecha que baja por segundo cuando no te ve"), _G_NUM, "", 0.1, 100),
    "suave": (tr("Cuánto sube la sospecha con la opción suave"), _G_OPC, tr("Multiplica lo que sube; 1 es lo normal."), 0.05, 10),
    "atentos": (tr("Cuánto sube la sospecha con la opción atentos"), _G_OPC, "", 0.05, 10),
    "aviso_cada": (tr("Segundos entre un sonido de sospecha y el siguiente"), _G_NUM, "", 0.2, 10),
    "aviso_pct": (tr("Sospecha desde la que se avisa con la frase"), _G_NUM, tr("De 0 a 100."), 1, 100),
    "busqueda": (tr("Nivel de búsqueda al descubrirte"), _G_NUM, tr("Con cero, no te buscan."), 0, 5),
    "veto_dias": (tr("Días que no puedes volver a ese sitio"), _G_NUM, "", 0, 60),
    "robar_prob": (tr("Por ciento de que te pillen cogiendo un uniforme del vestuario"), _G_NUM, "", 0, 100),
    "botin_min": (tr("Lo mínimo que te llevas del almacén"), _G_NUM, tr("En euros."), 0, 100000),
    "botin_max": (tr("Lo máximo que te llevas del almacén"), _G_NUM, "", 1, 100000),
    "almacen_sospecha": (tr("Sospecha que sube al colarte en el almacén"), _G_NUM, "", 0, 100),
    "puerta_metros": (tr("Metros entre el sitio y su puerta de servicio"), _G_NUM, "", 1, 60),
    "vigila_radio": (tr("Metros a los que da vueltas quien vigila"), _G_NUM, "", 1, 60),
    "vigila_vueltas": (tr("Vueltas por segundo de quien vigila"), _G_NUM, tr("0,05 es una vuelta cada veinte segundos."), 0.001, 2),
}
_FR_DIS = {"frases_comprar": tr("Al comprar un uniforme"), "frases_robar_bien": tr("Al cogerlo del vestuario"), "frases_robar_mal": tr("Si te pillan en el vestuario"),
           "frases_ponerse": tr("Al ponértelo"), "frases_quitarse": tr("Al quitártelo"), "frases_mira": tr("Cuando alguien te mira"),
           "frases_alejado": tr("Cuando deja de mirarte"), "frases_descubierto": tr("Cuando te descubre"), "frases_puerta": tr("En la puerta de servicio"),
           "frases_almacen": tr("Al llevarte algo del almacén"), "frases_vetado": tr("Si ya no te dejan pasar")}
_ENT_DIS = ("busqueda", "veto_dias", "robar_prob", "botin_min", "botin_max")

# ====================================================================== duelos
_NUM_DUE = {
    "aguante": (tr("Tu aguante: tajos que aguantas"), _G_NUM, "", 1, 20),
    "aguante_rival": (tr("El aguante del rival"), _G_NUM, "", 1, 20),
    "ventana": (tr("Segundos para parar el acero"), _G_NUM, tr("Con la velocidad del juego y el tiempo de más, algo más."), 0.1, 10),
    "facil": (tr("Tiempo para parar con la opción fácil"), _G_OPC, tr("Multiplica los segundos; 1 es lo normal."), 0.1, 10),
    "dificil": (tr("Tiempo para parar con la opción difícil"), _G_OPC, "", 0.1, 10),
    "nivel_resta": (tr("Cuánto tiempo quita un rival muy bueno"), _G_NUM, tr("0,35: un rival de nivel 100 te deja un 35 por ciento menos."), 0, 0.9),
    "espera_min": (tr("Segundos como mínimo entre un ataque y el siguiente"), _G_NUM, "", 0.1, 20),
    "espera_max": (tr("Segundos como mucho entre un ataque y el siguiente"), _G_NUM, "", 0.1, 20),
    "hueco": (tr("Segundos que dura el hueco para atacar"), _G_NUM, "", 0.1, 10),
    "apuesta_min": (tr("Apuesta mínima de un reto en un bar"), _G_NUM, tr("En euros. Con cero, sin apuesta."), 0, 100000),
    "apuesta_max": (tr("Apuesta máxima de un reto en un bar"), _G_NUM, "", 0, 100000),
    "fama": (tr("Fama que ganas al vencer"), _G_NUM, "", 0, 50),
    "animo": (tr("Ánimo que ganas al vencer o pierdes al caer"), _G_NUM, "", 0, 50),
    "dano_perder": (tr("Salud que pierdes al caer"), _G_NUM, "", 0, 100),
    "resolver": (tr("Se resuelve solo con los reflejos que se resuelven solos"), _G_NUM, tr("1 sí, 0 no. Nunca con dinero apostado."), 0, 1),
}
_FR_DUE = {"frases_reto": tr("El reto en el bar"), "frases_empieza": tr("Al empezar"), "frases_paras": tr("Al parar"), "frases_te_corta": tr("Cuando te alcanza"),
           "frases_aciertas": tr("Cuando aciertas"), "frases_fallas": tr("Cuando fallas"), "frases_ganas": tr("Al ganar"), "frases_pierdes": tr("Al perder"),
           "frases_rindes": tr("Al rendirte"), "frases_resuelto": tr("Cuando se resuelve solo")}
_LI_DUE = {"tipos_reto": (tr("Tipos de lugar con reto a navaja"), tr("Uno por línea, con el nombre interno del tipo: taberna, bar.")),
           "lugares_reto": (tr("Lugares sueltos con reto"), tr("Identificadores de lugar, uno por línea."))}
_ENT_DUE = ("aguante", "aguante_rival", "apuesta_min", "apuesta_max", "resolver")

# ====================================================================== grabaciones y detective
_NUM_GRA = {
    "paso_seg": (tr("Segundos que salta una flecha al rebobinar o adelantar"), _G_NUM, "", 0.5, 30),
    "marca_seg": (tr("Segundos que tienes para apuntar una pista tras oírla"), _G_NUM, "", 0.5, 30),
    "baja_vol": (tr("Volumen de lo que se dice en voz baja sin aislar las voces"), _G_NUM, tr("1 es normal. Aislando las voces se oye bien."), 0.01, 1),
    "licencia": (tr("Precio de la licencia de detective"), _G_NUM, tr("En euros. Con cero, gratis."), 0, 1000000),
    "pago_policia": (tr("Lo que paga la comisaría por resolver una grabación"), _G_NUM, tr("Si eres agente."), 0, 100000),
    "pago_pistas_pct": (tr("Lo que pesan las pistas en el pago"), _G_NUM, tr("Por ciento del pago que depende de cuántas pistas apuntes."), 0, 100),
    "prestigio": (tr("Prestigio al cerrar un caso"), _G_NUM, "", 0, 50),
    "testigo_metros": (tr("Metros entre el lugar y quien sabe algo"), _G_NUM, "", 1, 200),
    "seguir_seg": (tr("Segundos que dura un seguimiento"), _G_NUM, "", 5, 600),
    "seguir_cerca": (tr("Metros a los que te ve si te acercas"), _G_NUM, "", 1, 50),
    "seguir_lejos": (tr("Metros a los que lo pierdes"), _G_NUM, "", 5, 300),
    "seguir_vel": (tr("Velocidad de quien sigues"), _G_NUM, tr("Metros por segundo."), 0.1, 10),
    "perder_seg": (tr("Segundos fuera de distancia antes de que salga mal"), _G_NUM, "", 1, 120),
    "horas_caso": (tr("Horas que espera un cliente"), _G_NUM, "", 1, 500),
}
_FR_GRA = {"frases_pista": tr("Al apuntar una pista"), "frases_sin_pista": tr("Al apuntar sin pista"), "frases_fin_cinta": tr("Al acabar la grabación"),
           "frases_licencia": tr("Al sacar la licencia"), "frases_encargo": tr("Al aceptar un caso"), "frases_testigo_ir": tr("Al ir a por quien sabe algo"),
           "frases_seguir": tr("Al empezar a seguir"), "frases_seguir_cerca": tr("Si te acercas demasiado"), "frases_seguir_lejos": tr("Si lo pierdes"),
           "frases_seguir_bien": tr("Si el seguimiento sale bien"), "frases_acierto": tr("Al cerrar bien un caso"), "frases_fallo": tr("Al cerrarlo mal"),
           "frases_policia_acierto": tr("En la comisaría, si aciertas"), "frases_policia_fallo": tr("En la comisaría, si fallas"), "frases_caduca": tr("Si el cliente se cansa")}
_LI_GRA = {"capas": (tr("Las capas de una grabación"), tr("Una por línea: clave=nombre que se dice. Las claves voces, motor, pasos y fondo son las de los sonidos de cada grabación."))}
_ENT_GRA = ("licencia", "pago_policia", "pago_pistas_pct", "prestigio", "horas_caso")

# ====================================================================== sitios abandonados
_NUM_SIT = {
    "radio": (tr("Metros alrededor del sitio donde están los escombros"), _G_NUM, "", 3, 200),
    "escombros": (tr("Montones de escombros si el sitio no dice cuántos"), _G_NUM, "", 1, 50),
    "escombro_min": (tr("Metros como mínimo de cada montón al sitio"), _G_NUM, "", 1, 200),
    "escombro_max": (tr("Metros como mucho de cada montón al sitio"), _G_NUM, "", 2, 300),
    "resena_dias": (tr("Cada cuántos días llega una reseña"), _G_NUM, tr("Con cero, ninguna."), 0, 60),
    "resenas_max": (tr("Reseñas que se guardan"), _G_NUM, "", 1, 100),
    "prestigio": (tr("Prestigio al inaugurarlo"), _G_NUM, "", 0, 50),
    "animo": (tr("Ánimo al inaugurarlo"), _G_NUM, "", 0, 100),
    "caja_max_dias": (tr("Días de ingresos que se acumulan como mucho"), _G_NUM, tr("Si no pasas a recoger la caja."), 1, 365),
    "horas_entregar": (tr("Horas que pasan al entregar un lote"), _G_NUM, "", 0, 24),
    "donde_max": (tr("Sitios que se nombran para conseguir cada cosa"), _G_NUM, tr("Los más cercanos. Con cero, no se dice dónde."), 0, 10),
}
_FR_SIT = {"frases_llegar": tr("Al llegar"), "frases_limpiar": tr("Al empezar a limpiar"), "frases_escombro": tr("Al quitar escombros"),
           "frases_limpio": tr("Al acabar de limpiar"), "frases_fase": tr("La fase siguiente"), "frases_entregar": tr("Al entregar un lote"),
           "frases_fase_hecha": tr("Al acabar una fase"), "frases_inauguracion": tr("La inauguración"), "frases_caja": tr("Al recoger la caja"),
           "frases_resena": tr("Una reseña"), "frases_conseguir": tr("Al conseguir material"),
           "frases_donde": tr("Dónde se consigue lo que falta (hueco {donde})")}
_ENT_SIT = ("escombros", "resena_dias", "resenas_max", "caja_max_dias", "donde_max")

# ====================================================================== fraude al seguro
_NUM_FS = {
    "minutos": (tr("Minutos de juego que dura la búsqueda de un coche"), _G_NUM, "", 1, 600),
    "vel_min": (tr("Velocidad por debajo de la cual el perito no se lo cree"), _G_NUM, tr("Metros por segundo: nota cero."), 0.1, 50),
    "vel_buena": (tr("Velocidad de la caída perfecta"), _G_NUM, tr("Metros por segundo: nota diez."), 0.2, 60),
    "vel_max": (tr("Velocidad desde la que la caída es una bestialidad"), _G_NUM, tr("Metros por segundo: la nota baja y te puedes lesionar."), 0.3, 80),
    "pago_min": (tr("Lo que paga la aseguradora con nota cero"), _G_NUM, tr("En euros."), 0, 100000),
    "pago_max": (tr("Lo que paga con nota diez"), _G_NUM, "", 0, 100000),
    "dano_min": (tr("Daño de la caída siempre"), _G_NUM, "", 0, 100),
    "dano_ms": (tr("Daño de más por cada metro por segundo"), _G_NUM, "", 0, 20),
    "lesion_pct": (tr("Por ciento de lesionarte muy deprisa"), _G_NUM, "", 0, 100),
    "pillado_pct": (tr("Por ciento de que te pille el perito la primera vez del día"), _G_NUM, "", 0, 100),
    "sospecha_pct": (tr("Por ciento de más por cada vez del mismo día"), _G_NUM, "", 0, 100),
    "dia_max": (tr("Veces como mucho al día"), _G_NUM, "", 1, 50),
    "suave_dano": (tr("Daño con la opción suave"), _G_OPC, tr("Multiplica el daño; 1 es lo normal."), 0, 10),
    "suave_pillado": (tr("Que te pillen con la opción suave"), _G_OPC, tr("Multiplica la probabilidad."), 0, 10),
    "realista_dano": (tr("Daño con la opción realista"), _G_OPC, "", 0, 10),
    "realista_pillado": (tr("Que te pillen con la opción realista"), _G_OPC, "", 0, 10),
    "busqueda": (tr("Nivel de búsqueda si te pillan"), _G_NUM, tr("Con cero, no te buscan."), 0, 5),
}
_FR_FS = {"frases_empezar": tr("Al empezar a buscar"), "frases_fin": tr("Al dejarlo"), "frases_caida": tr("La caída"),
          "frases_perito_floja": tr("El perito, con una caída floja"), "frases_perito_buena": tr("El perito, con una caída buena"),
          "frases_perito_bestia": tr("El perito, con una caída bestia"), "frases_cobras": tr("Al cobrar"), "frases_pillado": tr("Si te pilla"),
          "frases_harto": tr("Si ya lo has hecho demasiadas veces")}
_ENT_FS = ("pago_min", "pago_max", "dia_max", "busqueda")

# ====================================================================== recados
_NUM_RCD = {
    "prob": (tr("Por ciento de que llegue un recado cada mañana"), _G_NUM, "", 0, 100),
    "poco": (tr("Recados con la opción pocas veces"), _G_OPC, tr("Multiplica la probabilidad."), 0, 10),
    "a_menudo": (tr("Recados con la opción a menudo"), _G_OPC, "", 0, 10),
    "max": (tr("Recados pendientes como mucho"), _G_NUM, "", 1, 20),
    "radio": (tr("Metros alrededor del sitio donde está lo que buscas"), _G_NUM, "", 3, 200),
    "llegar_metros": (tr("Metros a los que se da por llegado"), _G_NUM, "", 2, 100),
    "horas": (tr("Horas que espera un vecino"), _G_NUM, "", 1, 500),
    "prestigio": (tr("Prestigio por recado"), _G_NUM, "", 0, 50),
    "animo": (tr("Ánimo por recado"), _G_NUM, "", 0, 50),
}
_FR_RCD = {"frases_aceptar": tr("Al aceptar"), "frases_hecho": tr("Al acabar"), "frases_caduca": tr("Si el vecino se cansa"), "frases_dejar": tr("Al dejarlo")}
_LI_RCD = {"vecinos": (tr("Los vecinos que piden recados"), tr("Uno por línea: nombre|h o nombre|m, para hablar de cada uno en masculino o en femenino."))}
_ENT_RCD = ("max",)

# ====================================================================== rituales
_NUM_RIT = {
    "prob": (tr("Por ciento de que propongan un ritual al acabar un turno"), _G_NUM, tr("Como mucho uno al día."), 0, 100),
    "a_menudo": (tr("Rituales con la opción a menudo"), _G_OPC, tr("Multiplica la probabilidad."), 0, 10),
    "poco": (tr("Rituales con la opción pocas veces"), _G_OPC, "", 0, 10),
    "rel_gana": (tr("Relación que sube al ganar"), _G_NUM, "", 0, 100),
    "rel_pierde": (tr("Relación que sube aunque pierdas"), _G_NUM, "", 0, 100),
    "rel_max": (tr("Relación máxima con los compañeros"), _G_NUM, "", 1, 1000),
    "umbral": (tr("Relación desde la que te invitan"), _G_NUM, "", 0, 1000),
    "animo": (tr("Ánimo al ganar"), _G_NUM, "", 0, 50),
    "invitan_pct": (tr("Por ciento de que te inviten tras un turno"), _G_NUM, "", 0, 100),
    "invitan_animo": (tr("Ánimo cuando te invitan"), _G_NUM, "", 0, 50),
    "espera_min": (tr("Minutos de juego que te esperan para un ritual"), _G_NUM, tr("Te apuntas desde el móvil, Encargos y oficios."), 1, 1440),
    "senal_min": (tr("Segundos como mínimo hasta la señal"), _G_NUM, "", 0.2, 30),
    "senal_max": (tr("Segundos como mucho hasta la señal"), _G_NUM, "", 0.2, 30),
    "ventana": (tr("Segundos de reacción de serie"), _G_NUM, "", 0.1, 10),
    "rival_min": (tr("Segundos que tarda el rival más rápido"), _G_NUM, tr("Si no pulsas antes, gana él."), 0.1, 10),
    "rival_max": (tr("Segundos que tarda el rival más lento"), _G_NUM, "", 0.1, 10),
    "rondas": (tr("Rondas de los juegos de señal"), _G_NUM, tr("Gana quien se lleve más de la mitad."), 1, 15),
    "ritmo_seg": (tr("Segundos de la carrera de flechas"), _G_NUM, "", 1, 60),
    "compas_seg": (tr("Segundos entre un golpe del compás y el siguiente"), _G_NUM, "", 0.2, 5),
    "compas_golpes": (tr("Golpes del compás"), _G_NUM, "", 2, 64),
    "compas_margen": (tr("Segundos de margen para acertar un golpe"), _G_NUM, "", 0.02, 2),
}
_FR_RIT = {"frases_aviso": tr("El aviso al acabar el turno"), "frases_propuesta": tr("La propuesta"), "frases_gana": tr("Al ganar"), "frases_pierde": tr("Al perder"), "frases_no": tr("Al decir que no"),
           "frases_invitan": tr("Cuando te invitan"), "frases_relacion": tr("La relación")}
_ENT_RIT = ("rel_gana", "rel_pierde", "rel_max", "umbral", "rondas", "compas_golpes")

# ====================================================================== asignaturas
_NUM_ASI = {
    "aprobado_pct": (tr("Por ciento de preguntas bien para aprobar"), _G_NUM, "", 1, 100),
    "repetir_dias": (tr("Días hasta poder volver a presentarte"), _G_NUM, "", 0, 60),
    "retorica_pct": (tr("Lo que rebaja la pena el alegato de Retórica"), _G_NUM, tr("Por ciento."), 0, 100),
    "derecho_pct": (tr("Lo que rebaja las multas Derecho práctico"), _G_NUM, tr("Por ciento."), 0, 100),
    "quimica_coste": (tr("Lo que cuesta el material de un botiquín casero"), _G_NUM, tr("En euros."), 0, 10000),
    "quimica_horas": (tr("Horas que lleva prepararlo"), _G_NUM, "", 0, 24),
    "guia_min": (tr("Lo mínimo que pagan los turistas"), _G_NUM, tr("En euros."), 0, 10000),
    "guia_max": (tr("Lo máximo que pagan los turistas"), _G_NUM, "", 0, 10000),
    "guia_horas": (tr("Horas de una visita guiada"), _G_NUM, "", 0, 24),
    "musica_min": (tr("Lo mínimo que dan de propina al tocar"), _G_NUM, tr("En euros."), 0, 10000),
    "musica_max": (tr("Lo máximo que dan de propina"), _G_NUM, "", 0, 10000),
    "musica_horas": (tr("Horas que tocas"), _G_NUM, "", 0, 24),
    "prestigio": (tr("Prestigio al aprobar"), _G_NUM, "", 0, 50),
}
_FR_ASI = {"frases_aprueba": tr("Al aprobar"), "frases_suspende": tr("Al suspender"), "frases_alegato": tr("El alegato en el juicio"),
           "frases_quimica": tr("Al preparar el botiquín"), "frases_guia": tr("La visita guiada"), "frases_musica": tr("Al tocar")}
_LI_ASI = {"tipos_guia": (tr("Tipos de lugar donde haces de guía"), tr("Uno por línea, con el nombre interno: monumento.")),
           "tipos_musica": (tr("Tipos de lugar donde tocas"), tr("Uno por línea: taberna, bar, comida."))}
_ENT_ASI = ("aprobado_pct", "repetir_dias", "quimica_coste", "guia_min", "guia_max", "musica_min", "musica_max")

# ====================================================================== carreras ilegales
_NUM_CI = {
    "prob": (tr("Por ciento de que haya carrera una noche"), _G_NUM, "", 0, 100),
    "muchas": (tr("Carreras con la opción muchas noches"), _G_OPC, tr("Multiplica la probabilidad."), 0, 10),
    "pocas": (tr("Carreras con la opción pocas noches"), _G_OPC, "", 0, 10),
    "desde": (tr("Hora desde la que se corre"), _G_NUM, tr("De 0 a 23."), 0, 23),
    "hasta": (tr("Hora hasta la que se corre"), _G_NUM, "", 0, 23),
    "aviso": (tr("Hora a la que llega el mensaje"), _G_NUM, "", 0, 23),
    "radio_salida": (tr("Metros del sitio a los que te preguntan si corres"), _G_NUM, "", 3, 200),
    "puntos": (tr("Puntos de control de una carrera"), _G_NUM, "", 1, 20),
    "tramo_min": (tr("Metros como mínimo entre dos puntos"), _G_NUM, "", 20, 5000),
    "tramo_max": (tr("Metros como mucho entre dos puntos"), _G_NUM, "", 30, 10000),
    "radio_punto": (tr("Metros a los que se pasa un punto"), _G_NUM, "", 3, 100),
    "apuesta_min": (tr("Apuesta mínima"), _G_NUM, tr("En euros."), 0, 1000000),
    "apuesta_max": (tr("Apuesta máxima"), _G_NUM, "", 0, 1000000),
    "rivales_min": (tr("Rivales como mínimo"), _G_NUM, "", 1, 10),
    "rivales_max": (tr("Rivales como mucho"), _G_NUM, "", 1, 10),
    "policia_pct": (tr("Por ciento de que aparezca la policía en cada punto"), _G_NUM, "", 0, 100),
    "mucha": (tr("Policía con el riesgo mucho"), _G_OPC, tr("Multiplica la probabilidad."), 0, 10),
    "poca": (tr("Policía con el riesgo poco"), _G_OPC, "", 0, 10),
    "busqueda": (tr("Nivel de búsqueda si aparece"), _G_NUM, "", 0, 5),
    "fama": (tr("Fama al ganar"), _G_NUM, "", 0, 50),
    "sin_coche_seg": (tr("Segundos fuera del vehículo antes de abandonar"), _G_NUM, "", 1, 120),
    "rechazo_min": (tr("Minutos hasta que te vuelven a preguntar en un sitio"), _G_NUM, "", 0, 1440),
}
_FR_CI = {"frases_mensaje": tr("El mensaje"), "frases_propuesta": tr("La propuesta"), "frases_salida": tr("La salida"), "frases_punto": tr("En cada punto"),
          "frases_policia": tr("Cuando aparece la policía"), "frases_gana": tr("Al ganar"), "frases_pierde": tr("Al perder"),
          "frases_abandona": tr("Al abandonar"), "frases_no": tr("Al decir que no")}
_LI_CI = {"tipos_siempre": (tr("Tipos de lugar donde siempre hay pique de noche"), tr("Uno por línea: taller.")),
          "lugares_quedada": (tr("Lugares donde se convocan las carreras"), tr("Identificadores, uno por línea. Sin ninguno, talleres, concesionarios, monumentos, negocios y sitios de comida."))}
_NUM_FB = {
    "sacas_min": (tr("Sacas que lleva un furgón, como poco"), _G_NUM, "", 1, 50), "sacas_max": (tr("Sacas que lleva, como mucho"), _G_NUM, "", 1, 50),
    "saca_min": (tr("Euros de una saca, como poco"), _G_NUM, "", 0, 1000000), "saca_max": (tr("Euros de una saca, como mucho"), _G_NUM, "", 0, 1000000),
    "busqueda_robo": (tr("Nivel de búsqueda al robarlo"), _G_NUM, tr("De 0 a 5."), 0, 5), "delito_robo": (tr("Puntos de delito al robarlo"), _G_NUM, "", 0, 50),
    "baliza_nivel": (tr("Nivel de búsqueda que mantiene la baliza mientras vas en él"), _G_OPC, tr("Con sí. Cero: la baliza no hace nada."), 0, 5),
    "baliza_cada": (tr("Segundos entre aviso y aviso de la baliza"), _G_OPC, "", 1, 600),
    "baliza_segundos": (tr("Segundos que se tarda en arrancar la baliza"), _G_NUM, "", 1, 600),
    "garaje_segundos": (tr("Segundos para abrir la caja en tu garaje"), _G_NUM, "", 1, 600),
    "apartado_segundos": (tr("Segundos para abrirla en un sitio apartado, con la radial"), _G_NUM, "", 1, 600),
    "cerca": (tr("Metros del furgón a los que se puede trabajar en él"), _G_NUM, "", 1, 50),
    "radio_garaje": (tr("Metros de la casa a los que cuenta como tu garaje"), _G_NUM, "", 1, 200),
    "atras_metros": (tr("Metros de la parte de atrás del furgón a los que Intro abre su menú"), _G_NUM, tr("Más lejos, solo si no hay otra cosa a mano."), 0, 20),
    "apartado_civiles": (tr("Metros sin nadie alrededor para que el sitio sea apartado"), _G_NUM, "", 0, 500),
    "apartado_policia": (tr("Metros sin policía alrededor para poder abrirlo"), _G_NUM, "", 0, 1000),
    "ruido_metros": (tr("Metros a los que se oye la radial"), _G_NUM, tr("Si alguien está así de cerca, te denuncian."), 0, 500),
    "tinta_reventar": (tr("Por ciento de sacas que manchan la tinta al reventarlo"), _G_OPC, tr("Con sí."), 0, 100),
    "tinta_apartado": (tr("Por ciento de sacas que manchan la tinta al abrirlo con la radial"), _G_OPC, "", 0, 100),
    "tinta_garaje": (tr("Por ciento de sacas que manchan la tinta al abrirlo en tu garaje"), _G_OPC, "", 0, 100),
    "manchado_pct": (tr("Lo que vale el dinero manchado"), _G_NUM, tr("Por ciento de lo que valía."), 0, 100),
    "busqueda_baliza": (tr("Nivel de búsqueda si lo abres con la baliza puesta"), _G_OPC, "", 0, 5),
    "busqueda_reventar": (tr("Nivel de búsqueda al reventarlo"), _G_NUM, "", 0, 5),
    "antes_min": (tr("Con la opción en no: euros del suelo, como poco"), _G_OPC, "", 0, 1000000),
    "antes_max": (tr("Con la opción en no: euros del suelo, como mucho"), _G_OPC, "", 0, 1000000),
}
_FR_FB = {"frases_robo": tr("Al robarlo"), "frases_robo_baliza": tr("Lo que se añade si lleva baliza"), "frases_baliza": tr("La radio, siguiendo la baliza"),
          "frases_baliza_empieza": tr("Al empezar a arrancar la baliza"), "frases_baliza_fuera": tr("Al arrancarla"),
          "frases_abrir_garaje": tr("Al empezar a abrirlo en tu garaje"), "frases_abrir_apartado": tr("Al empezar a abrirlo con la radial"),
          "frases_mitad": tr("A la mitad"), "frases_abierto": tr("Al abrirlo"), "frases_tinta": tr("Las sacas con tinta"), "frases_negro": tr("Sobre el dinero negro"),
          "frases_baliza_trae": tr("Si la baliza seguía puesta"), "frases_vacio": tr("Si ya está vacío"), "frases_reventar": tr("Al reventarlo"),
          "frases_reventar_tinta": tr("Al reventarlo, las sacas con tinta"), "frases_reventar_vacio": tr("Al reventarlo vacío"), "frases_parado": tr("Si se mueve"),
          "frases_lejos": tr("Si no estás junto al furgón"), "frases_busqueda": tr("Si te busca la policía"), "frases_sin_sitio": tr("Si hay gente cerca"),
          "frases_policia_cerca": tr("Si hay policía cerca"), "frases_sin_herramienta": tr("Sin radial, fuera de tu garaje"), "frases_para": tr("Al parar"),
          "frases_motivo_policia": tr("Por qué paras: la policía"), "frases_motivo_lejos": tr("Por qué paras: te alejas"), "frases_motivo_mueve": tr("Por qué paras: se mueve"),
          "frases_testigo": tr("Si alguien oye la radial"), "frases_desguace": tr("Lo que dicen en el desguace"), "frases_como": tr("Cómo se saca el dinero")}
_LI_FB = {"herramienta": (tr("Objetos que sirven para cortar la puerta fuera de tu garaje"), tr("Identificadores de objetos, uno por línea: radial."))}
_ENT_FB = ("sacas_min", "sacas_max", "saca_min", "saca_max", "busqueda_robo", "baliza_nivel", "busqueda_baliza", "busqueda_reventar", "antes_min", "antes_max")
_ENT_CI = ("desde", "hasta", "aviso", "puntos", "apuesta_min", "apuesta_max", "rivales_min", "rivales_max", "busqueda", "rechazo_min")


def _r(clave, defecto="?"):
    return lambda d: str(d.get(clave) or d.get("id") or defecto)


ESQUEMAS = {
    "ajuste_reconocimiento_golpe": {"titulo": tr("Preparar el golpe escuchando: números y frases"), "resumen": lambda d: tr("Graba a {m} metros").format(m=d.get("metros_grabar", 7)),
                                    "campos": _campos(reconocimiento.AJ, _NUM_REC, _FR_REC)},
    "punto_golpe": {"titulo": tr("Cosa que se graba en un reconocimiento"), "resumen": _r("nombre"), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Lo usan los planes (lo que requieren) y los objetivos.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: una cámara de seguridad.")),
        c("sonido", tr("Sonido"), ayuda=tr("El que suena en bucle donde está: go_camara, go_puerta_servicio, go_cuadro, go_perro_guardia, charla...")),
        c("desc", tr("Lo que se dice al grabarlo"), "largo")]},
    "plan_golpe": {"titulo": tr("Plan de entrada de un golpe"), "resumen": _r("nombre"), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("fuerza es el de siempre: no puede faltar.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("[o|a] se dice según tu protagonista.")),
        c("desc", tr("Descripción"), "largo"), c("frase", tr("Lo que se dice al empezar el golpe"), "largo"),
        c("requiere", tr("Cosa grabada que hace falta"), ayuda=tr("El identificador de una cosa que se graba.")),
        c("uniforme", tr("Hace falta un uniforme que pegue en el sitio"), "si_no"),
        c("alarma_pct", tr("Por ciento de evitar la alarma antes de tiempo"), "entero", minimo=0, maximo=100),
        c("heroe_pct", tr("Por ciento de evitar que alguien se haga el héroe"), "entero", minimo=0, maximo=100),
        c("policia_seg", tr("Segundos de más hasta que llega la policía"), "entero", minimo=0, maximo=600),
        c("caja_pct", tr("Por ciento que se acorta la caja"), "entero", tr("Negativo, se alarga."), minimo=-100, maximo=90)]},
    "objetivo_golpe": {"titulo": tr("Sitio donde se puede hacer un reconocimiento"), "resumen": _r("nombre"), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("tipos", tr("Tipos de lugar"), "textos", tr("Uno por línea: banco, tienda, proveedor, casino...")),
        c("lugares", tr("Lugares sueltos"), "textos", tr("Identificadores, uno por línea.")),
        c("puntos", tr("Cosas que se graban allí"), "textos", tr("Identificadores, uno por línea."), req=True)]},
    "ajuste_disfraces_uniformes": {"titulo": tr("Disfraces y uniformes: números y frases"), "resumen": lambda d: tr("Sospecha +{s} por segundo").format(s=d.get("sube", 16)),
                                   "campos": _campos(disfraces.AJ, _NUM_DIS, _FR_DIS, enteros=_ENT_DIS)},
    "uniforme": {"titulo": tr("Uniforme"), "resumen": _r("nombre"), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: el uniforme de repartidor.")),
        c("desc", tr("Descripción"), "largo"),
        c("precio", tr("Precio en la tienda"), "entero", minimo=0, maximo=100000),
        c("tienda", tr("Tipos de lugar donde se compra"), "textos", tr("Uno por línea: ropa.")),
        c("robar_en", tr("Tipos de lugar o lugares de cuyo vestuario se coge"), "textos", tr("Uno por línea.")),
        c("abre", tr("Tipos de lugar donde pega"), "textos", tr("Uno por línea: ahí suena su puerta de servicio y vale para el plan disfrazado.")),
        c("calan", tr("Quien te puede calar"), "textos", tr("Uno por línea, con su artículo: el encargado, la encargada.")),
        c("legitimo_agente", tr("Es tu uniforme de verdad si eres agente de policía"), "si_no", defecto=False),
        c("legitimo_empleos", tr("Es tu uniforme de verdad con el contrato fijo de"), "textos", tr("Uno por línea: emergencias, transporte, industria...")),
        c("legitimo_titulos", tr("Es tu uniforme de verdad con el título de"), "textos", tr("Uno por línea: sanitario, oficios...")),
        c("legitimo_negocios", tr("Es tu uniforme de verdad si tienes el negocio nuevo"), "textos", tr("Uno por línea, su clase: seguridad...")),
        c("policia", tr("Es un disfraz de policía"), "si_no", tr("Engaña de lejos a la gente de la calle, pero los agentes de cerca lo calan y es un delito llevarlo delante de ellos (opción «Disfraz de policía»)."))]},
    "ajuste_duelos_navaja": {"titulo": tr("Duelos a navaja: números y frases"), "resumen": lambda d: tr("{s} segundos para parar").format(s=d.get("ventana", 0.9)),
                             "campos": _campos(duelos.AJ, _NUM_DUE, _FR_DUE, _LI_DUE, enteros=_ENT_DUE)},
    "rival_navaja": {"titulo": tr("Rival a navaja"), "resumen": lambda d: tr("{n}, {a}").format(n=d.get("nombre", "?"), a=d.get("apodo", "")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("genero", tr("Cómo se le habla"), "opcion", "", ops=_GENERO, defecto="h"), c("apodo", tr("Apodo")),
        c("nivel", tr("Nivel"), "entero", tr("De 0 a 100: cuanto más, menos tiempo para parar."), minimo=0, maximo=100, defecto=50)]},
    "ajuste_investigacion_grabaciones": {"titulo": tr("Grabaciones y detective privado: números y frases"), "resumen": lambda d: tr("Licencia de {e} euros").format(e=d.get("licencia", 1200)),
                                         "campos": _campos(grabaciones.AJ, _NUM_GRA, _FR_GRA, _LI_GRA, enteros=_ENT_GRA)},
    "evento_grabacion": {"titulo": tr("Momento de una grabación"), "resumen": lambda d: tr("Segundo {t}: {c}").format(t=d.get("t", 0), c=d.get("capa", "?")), "campos": [
        c("t", tr("Segundo"), "decimal", minimo=0, maximo=600, req=True),
        c("capa", tr("Capa"), "opcion", tr("Al aislar una capa, solo se oye lo suyo."), ops=[("voces", tr("Voces")), ("motor", tr("Motor")), ("pasos", tr("Pasos")), ("fondo", tr("Fondo"))], defecto="voces"),
        c("sonido", tr("Sonido"), ayuda=tr("El nombre de un sonido del juego.")),
        c("frase", tr("Lo que se dice"), "largo", tr("Con la voz del lector, en ese momento.")),
        c("baja", tr("En voz baja"), "si_no", tr("Solo se entiende aislando las voces.")),
        c("pan", tr("Lado"), "decimal", tr("De -1, izquierda, a 1, derecha."), minimo=-1, maximo=1),
        c("pista", tr("Pista que se apunta"), "largo", tr("Si al oírlo bien se pulsa Intro."))]},
    "grabacion_capas": {"titulo": tr("Grabación por capas"), "resumen": _r("titulo"), "campos": [
        c("id", tr("Identificador"), req=True), c("titulo", tr("Título"), req=True),
        c("oficios", tr("Para quién"), "textos", tr("Uno por línea: policia, detective.")),
        c("duracion", tr("Segundos que dura"), "entero", minimo=2, maximo=600, defecto=24),
        c("fondo", tr("Sonido de fondo"), ayuda=tr("Suena en bucle debajo de todo: amb_puerto, murmullo...")),
        c("eventos", tr("Lo que se oye"), "lista", tr("En orden de tiempo."), sub="evento_grabacion", req=True),
        c("pregunta", tr("La pregunta del final"), "largo"),
        c("respuestas", tr("Respuestas"), "textos", tr("Una por línea."), req=True),
        c("correcta", tr("Cuál es la buena"), "entero", tr("La primera es la 1."), minimo=1, maximo=20, defecto=1)]},
    "caso_detective": {"titulo": tr("Caso del detective privado"), "resumen": _r("titulo"), "campos": [
        c("id", tr("Identificador"), req=True),
        c("tipo", tr("Tipo"), "opcion", "", ops=[("infidelidad", tr("Infidelidad")), ("desaparecido", tr("Desaparecido")), ("fraude", tr("Fraude"))], defecto="infidelidad"),
        c("titulo", tr("Título"), req=True), c("cliente", tr("Cliente"), req=True),
        c("genero", tr("Quien se investiga es"), "opcion", tr("Para hablar de esa persona en masculino o en femenino."), ops=_GENERO, defecto="h"),
        c("encargo", tr("El encargo"), "largo", req=True),
        c("testigo_tipos", tr("Dónde está quien sabe algo"), "textos", tr("Tipos de lugar, uno por línea.")),
        c("testigo", tr("Lo que cuenta"), "textos", tr("Una por línea; se dice una.")),
        c("seguir", tr("Hay que seguir a alguien"), "si_no"),
        c("grabacion", tr("Grabación que se escucha al final"), ayuda=tr("El identificador de una grabación por capas.")),
        c("pago", tr("Lo que paga"), "entero", minimo=0, maximo=1000000, defecto=400)]},
    "ajuste_sitios_recuperar": {"titulo": tr("Sitios abandonados: números y frases"), "resumen": lambda d: tr("{n} montones de escombros").format(n=d.get("escombros", 6)),
                                "campos": _campos(sitios_abandonados.AJ, _NUM_SIT, _FR_SIT, enteros=_ENT_SIT)},
    "fase_sitio": {"titulo": tr("Fase de un sitio abandonado"), "resumen": _r("nombre"), "campos": [
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: las parcelas.")),
        c("pide", tr("Lo que pide"), "textos", tr("Uno por línea: material=cantidad, por ejemplo madera=3."), req=True),
        c("frase", tr("Lo que se dice al acabarla"), "largo"),
        c("sonido", tr("Cómo suena el sitio desde entonces"), ayuda=tr("go_obras, musica_local, multitud..."))]},
    "sitio_abandonado": {"titulo": tr("Sitio abandonado"), "resumen": _r("nombre"), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("lugar", tr("Lugar junto al que está"), "ref", ref="lugar", req=True), c("desc", tr("Descripción"), "largo"),
        c("escombros", tr("Montones de escombros"), "entero", minimo=0, maximo=50, defecto=6),
        c("sonido_abandonado", tr("Cómo suena abandonado"), ayuda=tr("go_abandonado.")),
        c("sonido_abierto", tr("Cómo suena abierto"), ayuda=tr("musica_local, multitud...")),
        c("ingresos", tr("Lo que da al día abierto"), "entero", minimo=0, maximo=100000, defecto=100),
        c("fases", tr("Fases"), "lista", tr("En orden: cada una pide su lote."), sub="fase_sitio", req=True),
        c("resenas", tr("Reseñas"), "textos", tr("Una por línea.")),
        c("quienes", tr("Quién escribe las reseñas"), "textos", tr("Un nombre por línea."))]},
    "material_sitio": {"titulo": tr("Material para un sitio"), "resumen": _r("nombre"), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("precio", tr("Precio de cada lote"), "entero", minimo=0, maximo=100000, defecto=20),
        c("tipos", tr("Tipos de lugar donde se consigue"), "textos", tr("Uno por línea."), req=True),
        c("lugares", tr("Lugares concretos donde también se consigue"), "textos", tr("Identificadores de lugar, uno por línea. Se nombran los primeros al decir dónde se consigue."))]},
    "ajuste_fraude_seguro": {"titulo": tr("Fraude al seguro: números y frases"), "resumen": lambda d: tr("Caída perfecta a {v} metros por segundo").format(v=d.get("vel_buena", 8)),
                             "campos": _campos(fraude_seguro.AJ, _NUM_FS, _FR_FS, enteros=_ENT_FS)},
    "ajuste_agencia_recados": {"titulo": tr("Recados de los vecinos: números y frases"), "resumen": lambda d: tr("{p} por ciento cada mañana").format(p=d.get("prob", 70)),
                               "campos": _campos(recados.AJ, _NUM_RCD, _FR_RCD, _LI_RCD, enteros=_ENT_RCD)},
    "encargo_recado": {"titulo": tr("Recado de un vecino"), "resumen": _r("titulo"), "campos": [
        c("id", tr("Identificador"), req=True),
        c("tipo", tr("Tipo"), "opcion", "", ops=[("buscar", tr("Buscar algo que suena")), ("llevar", tr("Recoger algo y llevarlo")), ("cargar", tr("Cargar unas cajas"))], defecto="buscar"),
        c("titulo", tr("Título"), req=True), c("aviso", tr("El aviso"), "largo", tr("Huecos: {vecino} y {lugar}.")),
        c("donde", tr("Tipos de lugar donde ocurre"), "textos", tr("Uno por línea.")),
        c("desde", tr("Tipos de lugar donde se recoge"), "textos", tr("Al llevar.")),
        c("sonido", tr("Lo que suena donde está"), ayuda=tr("mascota_gato, go_abuela, carga_cajas...")),
        c("cosa", tr("Cómo se llama lo que buscas"), ayuda=tr("Con su artículo.")),
        c("n", tr("Cajas"), "entero", tr("Al cargar."), minimo=1, maximo=20),
        c("encontrar", tr("Lo que se dice al encontrarlo o recogerlo"), "largo"),
        c("volver", tr("Hay que devolverlo a casa"), "si_no"),
        c("pago_min", tr("Lo que paga como poco"), "entero", minimo=0, maximo=100000, defecto=20),
        c("pago_max", tr("Lo que paga como mucho"), "entero", minimo=0, maximo=100000, defecto=60)]},
    "ajuste_rituales_turno": {"titulo": tr("Rituales del oficio: números y frases"), "resumen": lambda d: tr("{p} por ciento tras un turno").format(p=d.get("prob", 35)),
                              "campos": _campos(rituales.AJ, _NUM_RIT, _FR_RIT, enteros=_ENT_RIT)},
    "ritual_oficio": {"titulo": tr("Ritual del oficio"), "resumen": _r("nombre"), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: la apuesta del café.")),
        c("juego", tr("Juego"), "opcion", "", ops=[("senal", tr("Intro al oír la señal")), ("ritmo", tr("Alternar flechas")), ("orden", tr("Repetir una serie")), ("compas", tr("Seguir un compás"))], defecto="senal"),
        c("oficios", tr("Turnos donde sale"), "textos", tr("Principios de la clave del turno, uno por línea: jornada:, oficio:, taller:, museo:, jornada:marinero... Sin ninguno, en todos.")),
        c("intro", tr("Cómo se juega"), "largo"),
        c("sonido", tr("Sonido de la señal o del golpe")), c("fondo", tr("Sonido de fondo")),
        c("objetivo", tr("Objetivo"), "entero", tr("En la carrera, empujones que hacen falta; en la serie, largo de la primera."), minimo=0, maximo=100),
        c("apuesta", tr("Lo que se apuesta"), "entero", tr("En euros. Con dinero en juego no se resuelve solo."), minimo=0, maximo=100000),
        c("premio", tr("Premio al ganar"), "entero", minimo=0, maximo=100000)]},
    "ajuste_asignaturas_cortas": {"titulo": tr("Asignaturas sueltas: números y frases"), "resumen": lambda d: tr("Aprobado con el {p} por ciento").format(p=d.get("aprobado_pct", 60)),
                                  "campos": _campos(asignaturas.AJ, _NUM_ASI, _FR_ASI, _LI_ASI, enteros=_ENT_ASI)},
    "pregunta_asignatura": {"titulo": tr("Pregunta de una asignatura suelta"), "resumen": _r("p"), "campos": [
        c("p", tr("Pregunta"), req=True), c("r", tr("Respuestas"), "textos", tr("Una por línea. Se dicen en otro orden."), req=True),
        c("ok", tr("Cuál es la buena"), "entero", tr("La primera es la 0."), minimo=0, maximo=20, defecto=0)]},
    "asignatura_suelta": {"titulo": tr("Asignatura suelta"), "resumen": _r("nombre"), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("profesor", tr("Profesor o profesora"), ayuda=tr("Con su artículo.")),
        c("efecto", tr("Lo que abre"), "opcion", "", ops=[("retorica", tr("Un alegato en el juicio")), ("derecho", tr("Multas más baratas")), ("quimica", tr("Botiquín casero")),
                                                         ("idiomas", tr("Guía de turistas")), ("musica", tr("Tocar en los bares"))], defecto="retorica"),
        c("juego", tr("Cómo se aprueba"), "opcion", "", ops=[("preguntas", tr("Preguntas")), ("orden", tr("Repetir una serie")), ("compas", tr("Seguir un compás")),
                                                            ("senal", tr("Reaccionar a una señal"))], defecto="preguntas"),
        c("precio", tr("Precio"), "entero", minimo=0, maximo=100000, defecto=150), c("horas", tr("Horas que dura la sesión"), "decimal", minimo=0, maximo=24, defecto=2),
        c("intro", tr("Explicación"), "largo"), c("abre", tr("Lo que se dice que abre"), "largo"),
        c("objetivo", tr("Objetivo del juego"), "entero", tr("Largo de la serie o golpes del compás."), minimo=0, maximo=64),
        c("sonido", tr("Sonido del compás o de la señal")),
        c("sonidos", tr("Los cuatro sonidos de la serie"), "textos", tr("Uno por línea, en el orden de las flechas izquierda, arriba, derecha y abajo. Sin ninguno, los tonos del Simón.")),
        c("preguntas", tr("Preguntas"), "lista", tr("Salen hasta cinco al azar."), sub="pregunta_asignatura")]},
    "ajuste_carreras_ilegales": {"titulo": tr("Carreras ilegales: números y frases"), "resumen": lambda d: tr("De {a} a {b} horas").format(a=d.get("desde", 22), b=d.get("hasta", 4)),
                                 "campos": _campos(carreras_ilegales.AJ, _NUM_CI, _FR_CI, _LI_CI, enteros=_ENT_CI)},
    "ajuste_furgon_blindado": {"titulo": tr("El furgón blindado robado: números y frases"), "campos": _campos(furgon_blindado.AJ, _NUM_FB, _FR_FB, _LI_FB, enteros=_ENT_FB)},
    "piloto_ilegal": {"titulo": tr("Piloto de las carreras ilegales"), "resumen": lambda d: tr("{n}, {a}").format(n=d.get("nombre", "?"), a=d.get("apodo", "")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("genero", tr("Cómo se le habla"), "opcion", "", ops=_GENERO, defecto="h"), c("apodo", tr("Apodo")),
        c("coche", tr("Su vehículo"), ayuda=tr("Con su artículo: un deportivo amarillo.")),
        c("velocidad", tr("Velocidad media"), "decimal", tr("Metros por segundo por la ciudad: 20 es rápido; 25, muy rápido."), minimo=5, maximo=80, defecto=20)]},
}

SECCIONES = [
    ("reconocimiento_golpe", tr("Preparar el golpe escuchando: números y frases"), "ajuste_reconocimiento_golpe"),
    ("puntos_golpe", tr("Cosas que se graban en un reconocimiento"), "punto_golpe"),
    ("planes_golpe", tr("Planes de entrada de un golpe"), "plan_golpe"),
    ("objetivos_golpe", tr("Sitios donde se hace un reconocimiento"), "objetivo_golpe"),
    ("disfraces_uniformes", tr("Disfraces y uniformes: números y frases"), "ajuste_disfraces_uniformes"),
    ("uniformes", tr("Uniformes"), "uniforme"),
    ("duelos_navaja", tr("Duelos a navaja: números y frases"), "ajuste_duelos_navaja"),
    ("rivales_navaja", tr("Rivales a navaja"), "rival_navaja"),
    ("investigacion_grabaciones", tr("Grabaciones y detective privado: números y frases"), "ajuste_investigacion_grabaciones"),
    ("grabaciones_capas", tr("Grabaciones por capas"), "grabacion_capas"),
    ("casos_detective", tr("Casos del detective privado"), "caso_detective"),
    ("sitios_recuperar", tr("Sitios abandonados: números y frases"), "ajuste_sitios_recuperar"),
    ("sitios_abandonados", tr("Sitios abandonados"), "sitio_abandonado"),
    ("materiales_sitio", tr("Materiales para los sitios abandonados"), "material_sitio"),
    ("fraude_seguro", tr("Fraude al seguro: números y frases"), "ajuste_fraude_seguro"),
    ("agencia_recados", tr("Recados de los vecinos: números y frases"), "ajuste_agencia_recados"),
    ("encargos_recados", tr("Recados de los vecinos"), "encargo_recado"),
    ("rituales_turno", tr("Rituales del oficio: números y frases"), "ajuste_rituales_turno"),
    ("rituales_oficio", tr("Rituales del oficio"), "ritual_oficio"),
    ("asignaturas_cortas", tr("Asignaturas sueltas: números y frases"), "ajuste_asignaturas_cortas"),
    ("asignaturas_sueltas", tr("Asignaturas sueltas"), "asignatura_suelta"),
    ("carreras_ilegales", tr("Carreras ilegales: números y frases"), "ajuste_carreras_ilegales"),
    ("pilotos_ilegales", tr("Pilotos de las carreras ilegales"), "piloto_ilegal"),
    ("ajuste_furgon_blindado", tr("El furgón blindado robado: números y frases"), "ajuste_furgon_blindado"),
]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    secciones.extend(SECCIONES)
