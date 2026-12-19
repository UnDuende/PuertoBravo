"""Esquema del editor para la vida del protagonista (versión 1.8.2, issue 60; data/datos/vida_protagonista.json,
juego/vida_protagonista.py): los números y las frases, los cortes de pelo, las barbas, la estética (depilación, uñas y
maquillaje, 1.8.3), los tatuajes y sus zonas, los
estudios en lugares que ya existen, los canales de la tele, los programas, las preguntas del concurso, los juegos de la
consola, los sucesos que cuentan la tele y la red, lo que se puede publicar, los perfiles de la aplicación de citas y los
trabajos a dos entre tus protagonistas."""
from juego.i18n import tr
from juego import vida_protagonista


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_ASPECTO = tr("El aspecto y lo que dice la gente")
_G_CUERPO = tr("El cuerpo")
_G_TELE = tr("La tele y la consola")
_G_RED = tr("La red social y las citas")
_G_PROTAS = tr("Los protagonistas")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "pelo_dura": (tr("Días que dura un corte que no dice los suyos"), _G_ASPECTO, tr("Luego pide un repaso, y al doble ya está sin arreglar."), 1, 365),
    "pelo_natural_dias": (tr("Días hasta que el pelo de siempre está sin arreglar"), _G_ASPECTO, "", 2, 365),
    "barba_dura": (tr("Días que dura una barba arreglada"), _G_ASPECTO, "", 1, 365),
    "afeitado_dura": (tr("Días que dura un afeitado antes de que asome la barba"), _G_ASPECTO, "", 0, 60),
    "barba_natural_dias": (tr("Días sin afeitar hasta que la barba se ve descuidada"), _G_ASPECTO, "", 1, 365),
    "novedad_dias": (tr("Días que la gente comenta un cambio de aspecto"), _G_ASPECTO, "", 1, 60),
    "vello_natural_dias": (tr("Días sin depilar hasta que el vello se ve sin arreglar"), _G_ASPECTO,
                           tr("Como la barba: en quien tiene el vello en la lista de géneros con vello que se nota (de serie, las protagonistas)."), 1, 365),
    "cuidado_dura": (tr("Días que dura un cuidado de estética que no dice los suyos"), _G_ASPECTO, tr("Luego pide un repaso, y al doble ya no se nota."), 0.5, 365),
    "peinado_precio": (tr("Precio de lavar y peinar en una peluquería"), _G_ASPECTO, tr("Lo multiplica el factor de precio del estudio."), 0, 100000),
    "repaso_precio": (tr("Precio de un repaso al corte de siempre"), _G_ASPECTO, tr("Lo multiplica el factor de precio del estudio."), 0, 100000),
    "peinado_horas": (tr("Horas que se tarda en lavar y peinar o en un repaso"), _G_ASPECTO, "", 0, 12),
    "peinado_salon_horas": (tr("Horas que aguanta un peinado de peluquería"), _G_ASPECTO, tr("Mientras dura, dormir no te revuelve el pelo, una vez."), 1, 240),
    "peinarse_minutos": (tr("Minutos que se tarda en peinarse"), _G_ASPECTO, "", 0, 60),
    "despeina_dormir_horas": (tr("Horas de sueño desde las que te levantas con el pelo revuelto"), _G_ASPECTO, "", 0.5, 24),
    "despeina_lluvia_min": (tr("Minutos andando bajo la lluvia hasta que el pelo se revuelve"), _G_ASPECTO, tr("Con la opción del pelo revuelto en realista."), 1, 600),
    "despeinado_comentario_pct": (tr("Por ciento de que alguien te diga que vas despeinado al saludarle"), _G_ASPECTO, "", 0, 100),
    "comentario_pct": (tr("Probabilidad de que lo comente alguien al saludarte, por ciento"), _G_ASPECTO, "", 0, 100),
    "comentario_calle_cada": (tr("Segundos reales entre comentarios al pasar por la calle, como poco"), _G_ASPECTO, "", 10, 100000),
    "comentario_calle_pct": (tr("Probabilidad de un comentario al pasar, por ciento"), _G_ASPECTO, "", 0, 100),
    "fama_por_punto": (tr("Fama de más que ganas por cada punto de imagen en la calle, por ciento"), _G_ASPECTO, tr("Con imagen negativa, de menos."), 0, 100),
    "trato_por_punto": (tr("Confianza de más al saludar por cada punto de imagen"), _G_ASPECTO, "", 0, 50),
    "entrevista_rechazo_pct": (tr("Probabilidad de que no te cojan por cada punto de mala impresión, por ciento"), _G_ASPECTO, "", 0, 100),
    "entrevista_merito": (tr("Méritos con los que empiezas en el contrato si das buena impresión"), _G_ASPECTO, "", 0, 20),
    "pareja_gusta": (tr("Relación que sube si a tu pareja le gusta tu cambio"), _G_ASPECTO, "", 0, 100),
    "pareja_disgusta": (tr("Relación que baja si no le gusta"), _G_ASPECTO, "", 0, 100),
    "banda_lealtad": (tr("Lealtad que gana tu banda si tu imagen impone"), _G_ASPECTO, "", 0, 100),
    "laser_factor": (tr("Lo que cuesta quitar un tatuaje con láser, veces su precio"), _G_ASPECTO, "", 0.1, 20),
    "dolor_animo": (tr("Ánimo que se pierde cada vez que aguantas el dolor de un tatuaje"), _G_ASPECTO, "", 0, 100),
    "seg_corto": (tr("Segundos reales de un momento corto de una escena"), _G_ASPECTO, tr("Con Intro se pasa antes."), 0.5, 60),
    "seg_medio": (tr("Segundos de un momento normal"), _G_ASPECTO, "", 0.5, 60),
    "peso_inicial": (tr("Peso al empezar, sobre cien"), _G_CUERPO, tr("Cincuenta es lo normal."), 10, 100),
    "forma_inicial": (tr("Forma física al empezar, sobre cien"), _G_CUERPO, "", 5, 100),
    "gasto_base": (tr("Comida al día que no engorda"), _G_CUERPO, tr("En puntos de hambre: una comida normal son unos 45."), 0, 1000),
    "gasto_km_pie": (tr("Comida que se quema por cada kilómetro a pie"), _G_CUERPO, "", 0, 1000),
    "gasto_km_nado": (tr("Comida que se quema por cada kilómetro nadando"), _G_CUERPO, "", 0, 1000),
    "gasto_gimnasio": (tr("Comida que se quema en cada entrenamiento"), _G_CUERPO, "", 0, 1000),
    "peso_por_punto": (tr("Peso que se gana por cada punto de comida de más"), _G_CUERPO, "", 0.001, 1),
    "adelgaza_por_punto": (tr("Peso que se pierde por cada punto de comida de menos"), _G_CUERPO, "", 0.001, 1),
    "peso_dia_max": (tr("Peso que cambia como mucho en un día"), _G_CUERPO, "", 0.1, 20),
    "forma_gimnasio": (tr("Forma que da cada entrenamiento en el gimnasio"), _G_CUERPO, "", 0.1, 50),
    "forma_km": (tr("Forma que da cada kilómetro andando"), _G_CUERPO, tr("Nadar cuenta el triple."), 0, 10),
    "forma_km_max": (tr("Forma que dan andar y nadar en un día, como mucho"), _G_CUERPO, "", 0.1, 50),
    "forma_baja_dia": (tr("Forma que se pierde cada día sin moverse"), _G_CUERPO, "", 0, 20),
    "peso_lento": (tr("Peso desde el que vas más lento"), _G_CUERPO, "", 10, 110),
    "vel_peso": (tr("Velocidad que se pierde por cada punto de peso de más"), _G_CUERPO, "", 0, 0.1),
    "vel_forma": (tr("Velocidad que se gana por cada punto de forma por encima de cincuenta"), _G_CUERPO, "", 0, 0.1),
    "vel_min": (tr("Velocidad a pie más baja, veces la normal"), _G_CUERPO, "", 0.3, 1),
    "vel_max": (tr("Velocidad a pie más alta, veces la normal"), _G_CUERPO, "", 1, 2),
    "golpe_forma": (tr("Fuerza de los golpes por cada punto de forma"), _G_CUERPO, "", 0, 0.1),
    "golpe_min": (tr("Fuerza de los golpes más baja, veces la normal"), _G_CUERPO, "", 0.1, 1),
    "golpe_max": (tr("Fuerza de los golpes más alta, veces la normal"), _G_CUERPO, "", 1, 5),
    "aguante_peso": (tr("Cansancio de más al nadar por cada punto de peso de más"), _G_CUERPO, "", 0, 0.2),
    "peso_delgado": (tr("Peso por debajo del cual se te ve muy delgado"), _G_CUERPO, "", 1, 100),
    "peso_lleno": (tr("Peso desde el que se te ve rellenito"), _G_CUERPO, "", 1, 110),
    "peso_sobrepeso": (tr("Peso desde el que tienes kilos de más"), _G_CUERPO, "", 1, 110),
    "peso_obeso": (tr("Peso desde el que tienes bastante sobrepeso"), _G_CUERPO, "", 1, 110),
    "forma_floja": (tr("Forma por debajo de la cual estás en baja forma"), _G_CUERPO, "", 1, 100),
    "forma_buena": (tr("Forma desde la que estás en forma"), _G_CUERPO, "", 1, 100),
    "forma_fuerte": (tr("Forma desde la que estás muy fuerte"), _G_CUERPO, "", 1, 100),
    "tele_horas": (tr("Horas de ver la tele un rato"), _G_TELE, "", 0.1, 12),
    "tele_animo": (tr("Ánimo que da la tele"), _G_TELE, "", 0, 100),
    "sofa_factor": (tr("Veces que multiplica el ánimo un buen sofá"), _G_TELE, "", 1, 10),
    "pelicula_horas": (tr("Horas de una película que no dice las suyas"), _G_TELE, "", 0.1, 12),
    "pelicula_animo": (tr("Ánimo que da una película, una vez al día"), _G_TELE, "", 0, 100),
    "concurso_horas": (tr("Horas del concurso"), _G_TELE, "", 0.1, 12),
    "concurso_premio": (tr("Premio del espectador por acertarlo todo"), _G_TELE, tr("Con cero, no hay premio."), 0, 100000),
    "concurso_llamada": (tr("Lo que cuesta la llamada al concurso"), _G_TELE, "", 0, 1000),
    "concurso_animo": (tr("Ánimo por cada acierto"), _G_TELE, "", 0, 100),
    "noticias_n": (tr("Noticias del informativo"), _G_TELE, "", 1, 20),
    "pareja_tele_afinidad": (tr("Relación que sube al ver algo con tu pareja, una vez al día"), _G_TELE, "", 0, 100),
    "consola_precio": (tr("Precio de la consola"), _G_TELE, "", 0, 100000),
    "juego_precio": (tr("Precio de un juego que no dice el suyo"), _G_TELE, "", 0, 100000),
    "consola_animo": (tr("Ánimo que da jugar a la consola, una vez al día"), _G_TELE, "", 0, 100),
    "consola_horas": (tr("Horas de una partida en la consola"), _G_TELE, "", 0.05, 12),
    "record_animo": (tr("Ánimo de más por batir tu récord"), _G_TELE, "", 0, 100),
    "seg_tele": (tr("Segundos reales entre noticia y noticia o escena y escena"), _G_TELE, "", 0.5, 60),
    "red_feed": (tr("Publicaciones que se leen de una vez en la red"), _G_RED, "", 3, 50),
    "seguidores_iniciales": (tr("Seguidores al empezar"), _G_RED, "", 0, 100000),
    "publicar_dia": (tr("Publicaciones al día, como mucho"), _G_RED, "", 1, 50),
    "likes_por_seguidor": (tr("«Me gusta» por cada seguidor"), _G_RED, "", 0, 1),
    "seguidores_post": (tr("Seguidores nuevos por publicación"), _G_RED, "", 0, 1000),
    "seguidores_fama": (tr("Seguidores de más por cada punto de fama"), _G_RED, "", 0, 10),
    "policia_pct": (tr("Probabilidad de que la policía lea lo que escribes sobre un delito, por ciento"), _G_RED, "", 0, 100),
    "policia_puntos": (tr("Puntos de búsqueda si la policía lo lee"), _G_RED, "", 0.1, 100),
    "likes_animo": (tr("Ánimo cuando algo tuyo gusta mucho"), _G_RED, "", 0, 100),
    "perfiles_dia": (tr("Perfiles nuevos al día en la aplicación de citas"), _G_RED, "", 1, 50),
    "perfil_vuelve_dias": (tr("Días que tarda en volver un perfil que pasaste"), _G_RED, tr("Con la opción de serie. Con al día siguiente, uno; con nunca, no vuelve."), 1, 365),
    "perfil_vuelve_tarde": (tr("Días que tarda en volver con la opción al cabo de una semana"), _G_RED, "", 1, 365),
    "match_pct": (tr("Probabilidad de coincidir, por ciento"), _G_RED, "", 0, 100),
    "match_atractivo": (tr("Probabilidad de más por cada punto de atractivo"), _G_RED, tr("Tu imagen, ir limpio, estar en forma y la ropa de su estilo."), 0, 50),
    "chat_afinidad": (tr("Afinidad que da un buen mensaje"), _G_RED, "", 1, 50),
    "afinidad_inicial": (tr("Relación con la que entra en tu vida social"), _G_RED, "", 0, 100),
    "mensajes_quedar": (tr("Mensajes antes de poder quedar"), _G_RED, "", 0, 20),
    "max_protagonistas": (tr("Protagonistas en una partida, como mucho"), _G_PROTAS, "", 1, 10),
    "horas_cambio": (tr("Horas que pasan al cambiar de protagonista"), _G_PROTAS, "", 0, 48),
    "cruce_metros": (tr("Metros a los que te cruzas con otro de tus protagonistas"), _G_PROTAS, "", 5, 500),
    "pedir_pct": (tr("Parte de su dinero que te deja si se lo pides, por ciento"), _G_PROTAS, "", 0, 100),
    "trabajo_exito": (tr("Probabilidad de que salga bien un trabajo a dos que no dice la suya, por ciento"), _G_PROTAS, "", 0, 100),
    "trabajo_por_nivel": (tr("Probabilidad de más por cada nivel de la habilidad de los dos"), _G_PROTAS, "", 0, 50),
}
_FRASES = {
    "barba_generos": (tr("Géneros con barba"), tr("h, hombre; m, mujer. Uno por línea.")),
    "vello_generos": (tr("Géneros en los que el vello vuelve y se nota, como la barba"), tr("h, hombre; m, mujer. Uno por línea. Los demás también se pueden depilar.")),
    "descuidos": (tr("Cómo se dice el descuido de cada cuidado"), tr("Uno por línea: el tipo (depilacion, unas o maquillaje), un signo igual y cómo se dice.")),
    "estilos_imagen": (tr("Estilos de imagen"), tr("Uno por línea: el identificador, un signo igual y cómo se dice.")),
    "estilos_entrevista": (tr("Lo que suma cada estilo de ropa en una entrevista"), tr("Uno por línea: el estilo, un signo igual y el número.")),
    "frases_calle_bien": (tr("La gente, de tu cambio, si impones"), "{n} y {que}"), "frases_calle_mal": (tr("La gente, de tu cambio, si da risa"), "{n} y {que}"),
    "frases_calle_neutro": (tr("La gente, de un cambio que ni fu ni fa"), "{n} y {que}"), "frases_calle_fuerte": (tr("La gente, de que estás fuerte"), "{n}"),
    "frases_calle_peso": (tr("La gente, de que has cogido peso"), "{n}"), "frases_calle_delgado": (tr("La gente, de que has adelgazado mucho"), "{n}"),
    "frases_pareja_gusta": (tr("Tu pareja, si le gusta tu cambio"), "{n} y {que}"), "frases_pareja_no": (tr("Tu pareja, si no le gusta"), "{n} y {que}"),
    "frases_pareja_neutro": (tr("Tu pareja, si no lo tiene claro"), "{n} y {que}"), "frases_pareja_cuerpo": (tr("Tu pareja, de tu cuerpo"), "{n}"),
    "frases_banda_bien": (tr("Tu banda, si tu imagen impone"), "{n} y {que}"), "frases_banda_mal": (tr("Tu banda, si da risa"), "{n} y {que}"),
    "frases_entrevista_bien": (tr("Entrevista: buena impresión"), "{que}"), "frases_entrevista_mal": (tr("Entrevista: mala impresión"), "{que}"),
    "frases_entrevista_rechazo": (tr("Entrevista: no te cogen"), "{que}"),
    "frases_pelo_crece": (tr("Te ha crecido el pelo"), ""), "frases_barba_crece": (tr("La barba está descuidada"), ""), "frases_afeitarte": (tr("Te afeitas en casa"), ""),
    "frases_vello_crece": (tr("El vello ha vuelto y se nota"), ""), "frases_unas_crecen": (tr("Las uñas se han estropeado"), ""),
    "frases_cuidado_casa": (tr("Te haces algo de estética en casa"), "{que}"),
    "frases_peinarte": (tr("Te peinas con el pelo revuelto"), ""), "frases_peinarte_ya": (tr("Te peinas, aunque ya ibas bien"), ""),
    "frases_despeina_dormir": (tr("Te levantas con el pelo revuelto, la primera vez"), ""), "frases_despeina_lluvia": (tr("La lluvia te revuelve el pelo"), ""),
    "frases_despeina_casco": (tr("El casco te aplasta el pelo"), ""), "frases_despeina_mar": (tr("El mar te revuelve el pelo"), ""),
    "frases_peinado_salon": (tr("Te peinan en la peluquería"), ""), "frases_calle_despeinado": (tr("La gente, de tu pelo revuelto"), "{n}"),
    "tipos_espejo": (tr("Tipos de lugar donde te puedes peinar"), tr("Uno por línea: hotel, gimnasio... En casa, siempre, en el baño y al vestirte.")),
    "frases_peso_sube": (tr("Has cogido peso"), ""), "frases_peso_baja": (tr("Has perdido peso"), ""), "frases_forma_sube": (tr("Estás en mejor forma"), ""),
    "frases_forma_baja": (tr("Pierdes forma"), ""), "frases_ropa_aprieta": (tr("La ropa aprieta"), ""), "frases_ropa_holgada": (tr("La ropa queda holgada"), ""),
    "frases_tele_encender": (tr("Enciendes la tele"), ""), "frases_noticias_entrada": (tr("Empieza el informativo"), ""), "frases_noticias_cierre": (tr("Acaba el informativo"), ""),
    "noticias_ciudad": (tr("Noticias de la ciudad, de relleno"), ""), "frases_concurso_entrada": (tr("Empieza el concurso"), ""),
    "frases_concurso_acierto": (tr("Concurso: aciertas"), ""), "frases_concurso_fallo": (tr("Concurso: fallas"), "{correcta}"),
    "frases_concurso_premio": (tr("Concurso: el premio del espectador"), "{euros}"), "frases_concurso_final": (tr("Concurso: el final"), "{n} y {total}"),
    "frases_tele_pareja": (tr("Tu pareja ve la tele contigo"), "{n}"), "frases_concurso_pareja": (tr("Tu pareja juega al concurso"), "{n}"),
    "frases_futbol_no": (tr("Hoy no hay fútbol"), ""), "frases_consola_pareja": (tr("Tu pareja juega a la consola contigo"), "{n}"),
    "publicaciones_gente": (tr("Lo que publica la gente de la ciudad"), "{autor}, {barrio} y {ciudad}"), "frases_red_policia": (tr("La policía lee tu publicación"), ""),
    "palabras_delito": (tr("Palabras que delatan un delito en lo que escribes"), ""), "frases_match": (tr("Coincidís en la aplicación de citas"), "{n}"),
    "frases_no_match": (tr("No coincidís, por ahora"), "{n}"), "frases_chat_bien": (tr("Le gusta tu mensaje"), "{n}"), "frases_chat_mal": (tr("No le gusta tu mensaje"), "{n}"),
    "frases_chat_quedar": (tr("Acepta quedar"), "{n}"), "frases_chat_quedar_no": (tr("Todavía no quiere quedar"), "{n}"),
    "frases_mientras": (tr("Lo que ha hecho tu otro protagonista mientras no estabas"), "{n}"), "frases_cruce": (tr("Te cruzas con otro de tus protagonistas"), "{n} y {donde}"),
    "frases_charla_prot": (tr("Charlas con otro de tus protagonistas"), "{n} y {dinero}"), "frases_cambio": (tr("Cambias de protagonista"), "{n}"),
    "frases_llamada_prot": (tr("Llamas a otro de tus protagonistas"), "{n} y {donde}"), "frases_pide_dinero_si": (tr("Te deja dinero"), "{n} y {euros}"),
    "frases_pide_dinero_no": (tr("No te puede dejar dinero"), "{n}"),
    "frases_quitar_prot": (tr("Quitas una vida de la partida"), "{n}"), "frases_retoque_prot": (tr("Cambias el nombre o la voz de un protagonista"), "{n}"),
    "casas_iniciales": (tr("Casas donde empieza a vivir un protagonista nuevo, por orden"), tr("El identificador de cada lugar, uno por línea: la primera que no sea de otro.")),
}

_SONIDOS = {
    "sonidos_peinarse": tr("Cómo suena peinarte"),
    "sonidos_secador": tr("Cómo suena el secador de la peluquería"),
}


def _campos():
    aj = vida_protagonista.AJ
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        decimal = not float(serie).is_integer() or maximo <= 2
        campos.append(c(k, e, "decimal" if decimal else "entero", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        if k in _SONIDOS:
            campos.append(c(k, _SONIDOS[k], "refs", tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), ref="sonido", grupo=tr("Sonidos")))
            continue
        e, huecos = _FRASES[k]
        ayuda = huecos if k in ("barba_generos", "vello_generos", "descuidos", "estilos_imagen", "estilos_entrevista", "casas_iniciales", "tipos_espejo") else \
            (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip()
        campos.append(c(k, e, "textos", ayuda, grupo=tr("Frases y listas")))
    return campos


_G_MASC = tr("Las mascotas perdidas")
_NUM_MASC = {
    "aviso_prob": (tr("Por ciento de que alguien pierda su mascota cada día"), tr("Con la opción de serie; a menudo y pocas veces lo multiplican."), 0, 100),
    "poco": (tr("Multiplicador con pocas veces"), "", 0, 10), "a_menudo": (tr("Multiplicador con a menudo"), "", 0, 10),
    "radio": (tr("Metros, como mucho, entre donde la vieron y donde está"), "", 5, 500),
    "radio_min": (tr("Metros, como poco, entre donde la vieron y donde está"), "", 0, 500),
    "horas": (tr("Horas que dura el aviso"), tr("Luego la encuentran sus dueños por su cuenta."), 1, 240),
    "recompensa_min": (tr("Recompensa más baja"), "", 0, 100000), "recompensa_max": (tr("Recompensa más alta"), "", 0, 100000),
    "prestigio": (tr("Prestigio que da devolverla"), "", 0, 100), "animo": (tr("Ánimo que da devolverla"), "", 0, 100),
    "escapa_prob": (tr("Por ciento de que se escape al ir a cogerla"), "", 0, 100), "escapa_max": (tr("Veces que se puede escapar, como mucho"), "", 0, 20),
    "escapa_min_m": (tr("Metros que se aleja al escaparse, como poco"), "", 1, 200), "escapa_max_m": (tr("Metros que se aleja al escaparse, como mucho"), "", 1, 200),
    "olfato_metros": (tr("Metros a los que tu perro la huele"), tr("Con cero, tu perro no avisa."), 0, 500),
    "entrega_metros": (tr("Metros a los que se entrega a sus dueños"), "", 2, 100),
}
_FRASES_MASC = {
    "duenos": (tr("Nombres de quien la pierde"), ""), "frases_aviso": (tr("El aviso en El Muelle"), "{nombre}, {mascota}, {barrio}, {euros}, {o}"),
    "frases_aceptar": (tr("Al aceptar buscarla"), "{nombre}, {dueno}, {lugar}, {barrio}, {suena}, {o}"), "frases_cerca": (tr("Cerca de donde la vieron"), "{nombre}, {suena}, {o}"),
    "frases_coger": (tr("Al cogerla"), "{nombre}, {o}"), "frases_escapa": (tr("Cuando se escapa"), "{nombre}, {o}"),
    "frases_llevar": (tr("A quién se la llevas"), "{nombre}, {dueno}, {lugar}, {o}"), "frases_entregar": (tr("Al devolverla"), "{nombre}, {dueno}, {euros}"),
    "frases_tarde": (tr("Si la encuentran sin ti"), "{nombre}, {dueno}, {o}"), "frases_perro": (tr("Tu perro la huele"), "{perro}, {nombre}"),
    "frases_dejar": (tr("Si dejas de buscarla"), "{nombre}, {dueno}"),
}


def _campos_mascotas():
    from juego import mascotas
    aj = mascotas.AJ
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = _NUM_MASC[k]
        decimal = not float(serie).is_integer() or k in ("poco", "a_menudo")
        campos.append(c(k, e, "decimal" if decimal else "entero", ayuda, minimo=minimo, maximo=maximo, grupo=_G_MASC,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        e, huecos = _FRASES_MASC[k]
        ayuda = tr("Uno por línea.") if k == "duenos" else (tr("Una por línea; se dice una al azar. ") + tr("Huecos: ") + huecos + ".")
        campos.append(c(k, e, "textos", ayuda, grupo=tr("Frases y listas")))
    return campos


_G_PERRO = tr("Tu perro: adiestramiento y defensa")
_NUM_PERRO = {
    "nivel_atacar": (tr("Adiestramiento que pide la orden de atacar, de 0 a 100"), "", 0, 100),
    "sesion_puntos": (tr("Lo que enseña una sesión tuya a un perro de inteligencia 5"), tr("Se multiplica por la inteligencia entre cinco."), 0.1, 100),
    "sesion_horas": (tr("Horas de una sesión"), "", 0.1, 12), "sesiones_dia": (tr("Sesiones tuyas al día, como mucho"), "", 1, 24),
    "sesion_confianza": (tr("Confianza que gana con cada sesión"), "", 0, 100),
    "clase_precio": (tr("Precio de una clase con el adiestrador de la protectora"), "", 0, 100000),
    "clase_factor": (tr("Veces lo que enseña una clase frente a una sesión tuya"), "", 0.1, 20),
    "factor_rapido": (tr("Veces lo que aprende con la opción aprende deprisa"), "", 0.1, 20),
    "factor_lento": (tr("Veces lo que aprende con la opción aprende despacio"), "", 0.01, 5),
    "proteccion_guardian": (tr("Protección desde la que una raza es guardiana, de 1 a 10"), "", 1, 10),
    "confianza_atacar": (tr("Confianza que hace falta para lanzarse, con lealtad 5"), "", 0, 100),
    "lealtad_rebaja": (tr("Confianza de menos que pide por cada punto de lealtad por encima de 5"), tr("Y de más por cada punto por debajo."), 0, 50),
    "radio": (tr("Metros alrededor de ti en los que busca a quien te agrede"), "", 5, 200),
    "mordisco_dano": (tr("Daño de un mordisco con fuerza 5"), tr("Se multiplica por la fuerza entre cinco, y algo más con el adiestramiento."), 0.1, 500),
    "mordisco_cada": (tr("Segundos entre mordiscos"), "", 0.2, 30), "aturde": (tr("Segundos que pierde al disparar quien recibe un mordisco"), "", 0, 30),
    "carrera": (tr("Metros por segundo que corre al atacar, con velocidad 5"), "", 1, 30),
    "persigue_segundos": (tr("Segundos que insiste antes de volver a tu lado"), "", 3, 600),
    "derribar_salud": (tr("Salud con la que deja a alguien de la calle al derribarlo"), tr("No lo mata: lo tira y sale corriendo."), 1, 100),
    "hambre_max": (tr("Hambre desde la que no tiene fuerzas para pelear, de 0 a 100"), "", 0, 100),
}
_FRASES_PERRO = {
    "frases_ataca": (tr("Se lanza a por quien te agrede"), "{perro}, {n} y {o}"), "frases_muerde": (tr("Muerde"), "{perro} y {n}"),
    "frases_derriba": (tr("Derriba a alguien de la calle"), "{perro}, {n} y {o}"), "frases_abatido": (tr("Abate a un enemigo"), "{perro} y {n}"),
    "frases_vuelve": (tr("Vuelve a tu lado"), "{perro}"), "frases_quieto": (tr("Le dices quieto"), "{perro} y {o}"),
    "frases_sesion": (tr("Una sesión tuya de adiestramiento"), "{perro} y {o}"), "frases_clase": (tr("Una clase con el adiestrador"), "{perro}"),
    "frases_aprende": (tr("Aprende a atacar a quien te agrede"), "{perro}"),
}


def _campos_perro():
    from juego import perros
    aj = perros.AJ
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = _NUM_PERRO[k]
        decimal = not float(serie).is_integer() or k in ("clase_factor", "factor_rapido", "factor_lento", "mordisco_cada", "aturde", "sesion_horas")
        campos.append(c(k, e, "decimal" if decimal else "entero", ayuda, minimo=minimo, maximo=maximo, grupo=_G_PERRO,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        e, huecos = _FRASES_PERRO[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + tr("Huecos: ") + huecos + ".", grupo=tr("Frases y listas")))
    return campos


_DE_DIEZ = tr("De 1 a 10.")


def _campos_raza():
    return [c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula, sin artículo: «pastor alemán».")),
            c("desc", tr("Cómo es"), "largo", tr("Se dice en la protectora y en el menú de tu perro.")),
            c("fuerza", tr("Fuerza: lo que muerde"), "entero", _DE_DIEZ, minimo=1, maximo=10, defecto=5),
            c("velocidad", tr("Velocidad: lo que corre al atacar"), "entero", _DE_DIEZ, minimo=1, maximo=10, defecto=5),
            c("inteligencia", tr("Inteligencia: lo que aprende en cada sesión"), "entero", _DE_DIEZ, minimo=1, maximo=10, defecto=5),
            c("lealtad", tr("Lealtad: lo poco que necesita fiarse de ti para lanzarse"), "entero", _DE_DIEZ, minimo=1, maximo=10, defecto=5),
            c("proteccion", tr("Protección: si es guardián"), "entero", tr("De 1 a 10. Desde la protección de guardián (de serie, 7), te defiende con la opción de serie."), minimo=1, maximo=10, defecto=5),
            c("olfato", tr("Olfato: lo lejos que rastrea a una persona"), "entero", _DE_DIEZ, minimo=1, maximo=10, defecto=5),
            c("peso", tr("Lo que sale en la protectora"), "entero", tr("Cuanto más, más a menudo. Con cero, no sale."), minimo=0, maximo=100, defecto=2)]


ESTILOS = [("clasico", tr("clásico")), ("moderno", tr("moderno")), ("rebelde", tr("rebelde")), ("deportivo", tr("deportivo"))]
ESTILOS_ROPA = [("calle", tr("de calle")), ("deporte", tr("deportivo")), ("elegante", tr("elegante")), ("trabajo", tr("de trabajo")), ("fiesta", tr("de fiesta")),
                ("playa", tr("de playa")), ("abrigo", tr("abrigado")), ("tactica", tr("táctico"))]
SERVICIOS = [("pelo", tr("Cortes de pelo")), ("barba", tr("Barbas y afeitados")), ("tatuaje", tr("Tatuajes")), ("laser", tr("Quitar tatuajes con láser")),
             ("estetica", tr("Estética: depilación, uñas y maquillaje"))]
TIPOS_CUIDADO = [("depilacion", tr("Depilación")), ("unas", tr("Uñas")), ("maquillaje", tr("Maquillaje"))]
DONDE_CUIDADO = [("salon", tr("En un centro de estética")), ("casa", tr("En el baño de casa, gratis")), ("los_dos", tr("En los dos sitios"))]
TIPOS_CANAL = [("noticias", tr("El informativo")), ("concurso", tr("Un concurso de preguntas")), ("futbol", tr("El fútbol del Atlético Bravo")), ("cine", tr("Películas y series"))]
CARACTERES = [("amable", tr("amable")), ("hablador", tr("hablador")), ("chulo", tr("chulo")), ("timido", tr("tímido")), ("seco", tr("seco"))]
REQUIERE = [("libre", tr("Nada: siempre")), ("aspecto", tr("Haberte cambiado el aspecto estos días")), ("pareja", tr("Tener pareja")),
            ("dinero", tr("Llevar más de mil euros")), ("cuerpo", tr("Estar en forma"))]
_EFECTOS = tr("De menos tres a tres. Positivo suma, negativo resta.")
_G_EFECTOS = tr("Efecto")


def _cosa_imagen(extra=()):
    return [c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
            c("dicho", tr("Cómo lo dice la gente"), ayuda=tr("Con su artículo: «ese rapado», «la calavera». Sin valor, el nombre.")),
            c("precio", tr("Precio"), "entero", minimo=0, maximo=1000000, defecto=20),
            c("estilo", tr("Estilo"), "opcion", tr("A quien le guste ese estilo, le encantará."), ops=ESTILOS),
            c("calle", tr("En la calle"), "entero", _EFECTOS, minimo=-3, maximo=3, defecto=0, grupo=_G_EFECTOS),
            c("entrevista", tr("En una entrevista de trabajo"), "entero", _EFECTOS, minimo=-3, maximo=3, defecto=0, grupo=_G_EFECTOS)] + list(extra) + \
        [c("desc", tr("Cómo queda"), "largo")]


ESQUEMAS = {
    "ajuste_vida_prot": {"titulo": tr("La vida del protagonista: números y frases"),
                         "resumen": lambda d: tr("consola de {e} euros").format(e=d.get("consola_precio", 300)), "campos": _campos()},
    "peinado": {"titulo": tr("Corte de pelo"), "resumen": lambda d: tr("{n}: {e} euros").format(n=d.get("nombre", "?"), e=d.get("precio", 0)), "campos": _cosa_imagen([
        c("dura", tr("Días que dura"), "entero", tr("Luego pide un repaso, y al doble está sin arreglar."), minimo=1, maximo=365, defecto=21),
        c("maquinilla", tr("Se hace con maquinilla"), "si_no")])},
    "barba": {"titulo": tr("Barba"), "resumen": lambda d: tr("{n}: {e} euros").format(n=d.get("nombre", "?"), e=d.get("precio", 0)), "campos": _cosa_imagen([
        c("dura", tr("Días que dura"), "entero", minimo=1, maximo=365, defecto=10),
        c("afeitado", tr("Es un afeitado, sin barba"), "si_no", tr("El que se hace en casa al afeitarte es el primero así."))])},
    "cuidado": {"titulo": tr("Cuidado de estética"), "resumen": lambda d: tr("{n}: {e} euros").format(n=d.get("nombre", "?"), e=d.get("precio", 0)), "campos": _cosa_imagen([
        c("tipo", tr("Qué es"), "opcion", tr("La depilación vuelve con los días como la barba; las uñas se estropean; el maquillaje dura el día."), ops=TIPOS_CUIDADO, req=True, defecto="depilacion"),
        c("dura", tr("Días que dura"), "decimal", tr("Luego pide un repaso, y al doble ya no se nota. El maquillaje, medio día: lo que queda de hoy."), minimo=0.5, maximo=365, defecto=10),
        c("donde", tr("Dónde se hace"), "opcion", tr("En casa se hace gratis, en el baño."), ops=DONDE_CUIDADO, defecto="salon"),
        c("descuida", tr("Cuando se pasa, se nota el descuido"), "si_no", tr("Como una barba descuidada: en una entrevista resta. Las uñas pintadas, por ejemplo."))])},
    "tatuaje": {"titulo": tr("Tatuaje"), "resumen": lambda d: tr("{n}: {e} euros").format(n=d.get("nombre", "?"), e=d.get("precio", 0)), "campos": _cosa_imagen([
        c("dolor", tr("Lo que duele"), "entero", tr("De 1 a 4. Se suma al de la zona."), minimo=0, maximo=4, defecto=1),
        c("horas", tr("Horas que lleva"), "decimal", minimo=0.25, maximo=12, defecto=1.5)])},
    "zona_tatuaje": {"titulo": tr("Zona del cuerpo para un tatuaje"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: «el antebrazo».")),
        c("de", tr("Cómo se dice detrás del tatuaje"), ayuda=tr("«del antebrazo»: «el ancla del antebrazo».")),
        c("dolor", tr("Lo que duele"), "entero", tr("De 0 a 4. Se suma al del tatuaje."), minimo=0, maximo=4, defecto=1),
        c("visible", tr("Se ve con ropa"), "si_no", tr("Si no se ve, en una entrevista no cuenta."), defecto=True),
        c("precio_factor", tr("Precio, veces el del tatuaje"), "decimal", minimo=0.1, maximo=10, defecto=1.0),
        c("calle", tr("En la calle, además"), "entero", _EFECTOS, minimo=-3, maximo=3, defecto=0, grupo=_G_EFECTOS),
        c("entrevista", tr("En una entrevista, además"), "entero", _EFECTOS, minimo=-3, maximo=3, defecto=0, grupo=_G_EFECTOS),
        c("desc", tr("Qué hay que saber"), "largo")]},
    "estudio_imagen": {"titulo": tr("Peluquería, centro de estética o estudio de tatuajes"), "resumen": lambda d: tr("{n}, en {l}").format(n=d.get("nombre", "?"), l=d.get("lugar", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("lugar", tr("Lugar del mapa"), "ref", tr("Un lugar que ya está en el mapa: su menú tendrá estos servicios."), ref="lugar", req=True),
        c("nombre", tr("Nombre"), req=True), c("servicios", tr("Lo que se hace"), "refs", ref="servicio_imagen", req=True),
        c("cuidados", tr("Qué estética hace, si no es toda"), "textos", tr("Uno por línea: depilacion, unas o maquillaje. Sin valor, todo.")),
        c("precio_factor", tr("Precios, veces los de serie"), "decimal", minimo=0.1, maximo=20, defecto=1.0),
        c("desc", tr("Cómo es"), "largo")]},
    "canal_tele": {"titulo": tr("Canal de la tele"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("tipo", tr("Qué pone"), "opcion", ops=TIPOS_CANAL, req=True, defecto="noticias"),
        c("sonido", tr("Sintonía"), "ref", ref="sonido"), c("desc", tr("Lo que se dice en el menú, tras el nombre"))]},
    "programa_tele": {"titulo": tr("Película o serie"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Título"), req=True), c("genero", tr("Género"), ayuda=tr("drama, comedia, terror...")),
        c("tipo", tr("Película o serie"), "opcion", ops=[("pelicula", tr("Película")), ("serie", tr("Serie"))], defecto="pelicula"),
        c("horas", tr("Horas que dura"), "decimal", minimo=0.25, maximo=6, defecto=2),
        c("desc", tr("De qué va"), "largo"), c("escenas", tr("Lo que pasa, escena a escena"), "textos", tr("Una por línea, en orden."), req=True)]},
    "pregunta_concurso": {"titulo": tr("Pregunta del concurso"), "resumen": lambda d: str(d.get("pregunta", "?"))[:60], "campos": [
        c("id", tr("Identificador"), req=True), c("pregunta", tr("Pregunta"), req=True),
        c("opciones", tr("Respuestas posibles"), "textos", tr("Una por línea; dos como poco."), req=True),
        c("correcta", tr("Cuál es la buena"), "entero", tr("La primera es la 0, la segunda la 1..."), minimo=0, maximo=9, defecto=0)]},
    "juego_consola": {"titulo": tr("Juego de la consola"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("tipo", tr("Cómo se juega"), "opcion", ops=[("ritmo", tr("De ritmo: la nota a un lado o al otro")), ("esquivar", tr("De esquivar: cambiar de carril"))], req=True, defecto="ritmo"),
        c("precio", tr("Precio"), "entero", tr("El primero de la lista viene con la consola."), minimo=0, maximo=100000, defecto=35),
        c("rondas", tr("Rondas"), "entero", minimo=3, maximo=100, defecto=12),
        c("velocidad", tr("Segundos de cada ronda al empezar"), "decimal", tr("Cada ronda va un poco más deprisa."), minimo=0.4, maximo=5, defecto=1.4),
        c("desc", tr("De qué va"), "largo")]},
    "suceso_vida": {"titulo": tr("Suceso que cuentan la tele y la red"), "resumen": lambda d: tr("{i}: {s}").format(i=d.get("id", "?"), s=d.get("stat", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("stat", tr("Estadística de la partida de la que sale"), req=True, ayuda=tr("Como misiones, atracado o bodas: cuando sube, ha pasado.")),
        c("delito", tr("Es un delito"), "si_no", tr("Sin fama, no te nombran: «un individuo sin identificar».")),
        c("fama", tr("Fama desde la que te nombran"), "entero", minimo=0, maximo=1000, defecto=30),
        c("noticias", tr("Lo que dice el informativo"), "textos", tr("Una por línea. Huecos: {tu} y {n}, cuántas veces.")),
        c("red", tr("Lo que dice la gente en la red"), "textos", tr("Una por línea. Huecos: {tu} y {n}."))]},
    "publicacion_red": {"titulo": tr("Lo que puedes publicar"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Cómo sale en el menú"), req=True),
        c("texto", tr("Lo que se publica"), req=True, ayuda=tr("Huecos: {tu} y {ciudad}.")),
        c("requiere", tr("Qué hace falta"), ayuda=tr("libre, aspecto, pareja, dinero, cuerpo, o el identificador de un suceso que haya pasado estos días.")),
        c("seguidores", tr("Seguidores de más"), "entero", minimo=0, maximo=10000, defecto=1),
        c("fama", tr("Fama que da"), "decimal", minimo=-100, maximo=100, defecto=0),
        c("prestigio", tr("Prestigio que da"), "decimal", tr("Negativo, lo quita."), minimo=-100, maximo=100, defecto=0),
        c("riesgo", tr("Probabilidad de que lo lea la policía, por ciento"), "entero", minimo=0, maximo=100, defecto=0)]},
    "perfil_citas": {"titulo": tr("Perfil de la aplicación de citas"), "resumen": lambda d: tr("{n}, {e}").format(n=d.get("nombre", "?"), e=d.get("edad", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("apellido", tr("Apellido"), "texto", tr("Su apellido: se dice junto al nombre, para distinguir a dos que se llaman igual. Si lo dejas vacío, el juego le pone uno de la lista de apellidos de la gente, siempre el mismo. Si escribes el apellido en el nombre, se deja tal cual.")),
        c("edad", tr("Edad"), "entero", tr("Dieciocho como poco."), minimo=18, maximo=99, defecto=30),
        c("genero", tr("Género"), "opcion", ops=[("h", tr("Hombre")), ("m", tr("Mujer"))], req=True, defecto="m"),
        c("le_gustan", tr("A quién busca"), "opcion", ops=[("todos", tr("A todo el mundo")), ("h", tr("A hombres")), ("m", tr("A mujeres"))], defecto="todos"),
        c("oficio", tr("Trabajo")), c("caracter", tr("Carácter"), "opcion", tr("Decide qué mensajes le gustan."), ops=CARACTERES, defecto="amable"),
        c("estilo", tr("Estilo de ropa que le gusta"), "opcion", ops=ESTILOS_ROPA),
        c("gustos", tr("Planes que le gustan"), "refs", ref="actividad"),
        c("adultos", tr("Solo con el contenido para adultos"), "si_no"),
        c("bio", tr("Lo que cuenta de sí"), "largo")]},
    "ajuste_mascotas": {"titulo": tr("Mascotas perdidas: números, frases y dueños"), "resumen": lambda d: tr("recompensa de {a} a {b} euros").format(a=d.get("recompensa_min", 40), b=d.get("recompensa_max", 150)),
                        "campos": _campos_mascotas()},
    "mascota_perdida": {"titulo": tr("Mascota que se puede perder"), "resumen": lambda d: tr("{n}, {e}").format(n=d.get("nombre", "?"), e=d.get("desc", "")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("especie", tr("Qué es"), "opcion", ops=[("gato", tr("Un gato")), ("perro", tr("Un perro"))], req=True, defecto="gato"),
        c("desc", tr("Cómo es"), ayuda=tr("Con su artículo: «un gato atigrado». Se dice en el aviso y al encontrarlo.")),
        c("genero", tr("Macho o hembra"), "opcion", tr("Cambia {o} en las frases: perdido o perdida."), ops=[("h", tr("Macho")), ("m", tr("Hembra"))], defecto="h"),
        c("sonido", tr("Sonido donde está"), "ref", tr("Suena en bucle en su sitio. Sin valor, el del gato o el del perro."), ref="sonido"),
    ]},
    "ajuste_perro": {"titulo": tr("Tu perro: adiestramiento, defensa y frases"), "resumen": lambda d: tr("atacar con un adiestramiento de {n}").format(n=d.get("nivel_atacar", 30)),
                     "campos": _campos_perro()},
    "raza_perro": {"titulo": tr("Raza de perro"), "resumen": lambda d: tr("{n}: fuerza {f}, protección {p}").format(n=d.get("nombre", "?"), f=d.get("fuerza", 5), p=d.get("proteccion", 5)),
                   "campos": _campos_raza()},
    "trabajo_juntos": {"titulo": tr("Trabajo a dos entre protagonistas"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("De qué va"), "largo"),
        c("habilidad", tr("Habilidad que cuenta"), "ref", ref="habilidad", defecto="conduccion"),
        c("pago", tr("Lo que se gana, entre los dos"), "entero", minimo=0, maximo=10000000, defecto=100),
        c("exito", tr("Probabilidad de que salga bien, por ciento"), "entero", minimo=0, maximo=100, defecto=55),
        c("horas", tr("Horas que lleva"), "decimal", minimo=0.25, maximo=24, defecto=2),
        c("delito", tr("Puntos de búsqueda si sale mal"), "decimal", tr("Con cero, no es delito."), minimo=0, maximo=100, defecto=0),
        c("pasos", tr("Lo que pasa, paso a paso"), "textos", tr("Uno por línea. Huecos: {n}, tu otro protagonista."), req=True),
        c("bien", tr("Si sale bien"), ayuda=tr("Huecos: {n} y {e}, lo ganado.")), c("mal", tr("Si sale mal"), ayuda=tr("Huecos: {n}."))]},
}
SECCIONES = [("vida_protagonista", tr("La vida del protagonista: números y frases"), "ajuste_vida_prot"), ("peinados", tr("Cortes de pelo"), "peinado"),
             ("barbas", tr("Barbas"), "barba"), ("cuidados", tr("Estética: depilación, uñas y maquillaje"), "cuidado"), ("tatuajes", tr("Tatuajes"), "tatuaje"), ("zonas_tatuaje", tr("Zonas del cuerpo para tatuarse"), "zona_tatuaje"),
             ("estudios_imagen", tr("Peluquerías y estudios de tatuajes"), "estudio_imagen"), ("canales_tele", tr("Canales de la tele"), "canal_tele"),
             ("programas_tele", tr("Películas y series"), "programa_tele"), ("preguntas_concurso", tr("Preguntas del concurso"), "pregunta_concurso"),
             ("juegos_consola", tr("Juegos de la consola"), "juego_consola"), ("sucesos_vida", tr("Sucesos que cuentan la tele y la red"), "suceso_vida"),
             ("publicaciones_red", tr("Lo que se puede publicar en la red"), "publicacion_red"), ("perfiles_citas", tr("Perfiles de la aplicación de citas"), "perfil_citas"),
             ("trabajos_juntos", tr("Trabajos a dos entre protagonistas"), "trabajo_juntos"),
             ("mascotas", tr("Mascotas perdidas: números, frases y dueños"), "ajuste_mascotas"), ("mascotas_perdidas", tr("Mascotas que se pueden perder"), "mascota_perdida"),
             ("perro_adiestrado", tr("Tu perro: adiestramiento, defensa y frases"), "ajuste_perro"), ("razas_perro", tr("Razas de perro"), "raza_perro")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "sedes_banda"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
