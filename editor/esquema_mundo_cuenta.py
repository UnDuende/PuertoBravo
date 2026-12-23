"""Esquema del editor para «el mundo cuenta lo que pasa», y el tiempo y el calendario (1.8.3; data/datos/mundo_cuenta.json;
juego/narrador.py, periodico.py, cronica.py, clima.py y fiestas.py): el narrador de los sucesos y la calma, los narradores,
el periódico y sus titulares, contra quién se airea, la tertulia y lo que dices al llamar, la crónica, sus hitos y los
títulos de una vida, el clima, los tiempos, las estaciones de la ciudad y las fiestas con fecha."""
from juego.i18n import tr
from juego import narrador, periodico, cronica, clima, nochevieja


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_P = tr("De 0 a 100, por ciento.")
_S = tr("Segundos de juego, de los de verdad.")
_MIN = tr("Minutos del reloj del juego: un segundo de verdad son medio minuto.")
_X = tr("1 es lo normal; 1,5, la mitad más; 0,5, la mitad.")
_H = tr("Hora del reloj del juego, de 0 a 23.")
_E = tr("Euros.")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_G1, _G2, _G3 = tr("El narrador"), tr("Los buenos días"), tr("La calma después del peligro")
_NUM_NARRADOR = {
    "tranquilo_factor": (tr("Tranquilo: cuánto más espera entre sucesos"), _G1, _X, 0.1, 20),
    "tranquilo_violentos": (tr("Tranquilo: lo que pesan los sucesos violentos"), _G1, tr("1 igual que los demás; 0,5, la mitad de veces."), 0, 5),
    "escalada_ciclo": (tr("En escalada: minutos que dura cada curva"), _G1, _MIN, 10, 2880),
    "escalada_alto": (tr("En escalada: la espera en lo alto de la curva"), _G1, tr("Multiplica la espera de siempre: menos de 1, más seguidos."), 0.05, 10),
    "escalada_bajo": (tr("En escalada: la espera en lo bajo de la curva"), _G1, tr("Multiplica la espera de siempre: más de 1, más espaciados."), 0.05, 10),
    "escalada_respiro_pct": (tr("En escalada: parte final de la curva sin sucesos"), _G1, _P, 0, 90),
    "loco_min": (tr("Loco: la espera más corta"), _G1, tr("Multiplica la espera de siempre."), 0.01, 10),
    "loco_max": (tr("Loco: la espera más larga"), _G1, tr("Multiplica la espera de siempre."), 0.01, 20),
    "buenos_dias_hora": (tr("Hora de los buenos días"), _G2, _H, 0, 23),
    "calma_corta": (tr("Minutos de calma con la opción corta"), _G3, _MIN, 0, 1440),
    "calma_larga": (tr("Minutos de calma con la opción larga"), _G3, _MIN, 0, 1440),
    "calma_persecucion": (tr("Segundos de persecución que piden calma"), _G3, _S, 1, 3600),
    "calma_abatidos": (tr("Enemigos caídos que piden calma"), _G3, tr("Con cero, un tiroteo no la pide."), 0, 50),
    "calma_ventana": (tr("En cuántos segundos tienen que caer"), _G3, _S, 5, 3600),
}
_FRASES_NARRADOR = {"clases_violentas": (tr("Clases de suceso violentas"), tr("Una por línea: atraco, banda, acoso u objeto.")),
                    "frases_calma": tr("Empieza la calma"), "frases_calma_fin": tr("Se acaba la calma")}

_G4, _G5, _G6 = tr("El periódico"), tr("Los efectos de las noticias"), tr("La redacción")
_NUM_PERIODICO = {
    "precio": (tr("Precio en el quiosco"), _G4, _E, 0, 1000),
    "precio_movil": (tr("Precio de la edición digital"), _G4, _E, 0, 1000),
    "guardar_max": (tr("Periódicos que se guardan para releer"), _G4, "", 1, 100),
    "exagera_pct": (tr("Probabilidad de que un titular exagere"), _G4, _P, 0, 100),
    "exagera_min": (tr("Al exagerar, multiplica la cifra como poco"), _G4, "", 1, 20),
    "exagera_max": (tr("Al exagerar, multiplica la cifra como mucho"), _G4, "", 1, 50),
    "error_pct": (tr("Probabilidad de equivocarse de barrio"), _G4, _P, 0, 100),
    "titulares_seccion": (tr("Titulares como mucho en cada sección"), _G4, "", 1, 30),
    "azar_n": (tr("Noticias de la ciudad al azar cada día, como mucho"), _G4, "", 0, 20),
    "vigila_dias": (tr("Días de vigilancia de una noticia de la policía"), _G5, "", 0, 60),
    "vigila_patrullas": (tr("Patrullas de más en ese barrio"), _G5, "", 0, 10),
    "gente_dias": (tr("Días con más gente por unas rebajas"), _G5, "", 0, 60),
    "gente_factor": (tr("Cuánta más gente"), _G5, _X, 0.1, 10),
    "tapar_precio": (tr("Precio por tapar lo tuyo"), _G6, _E, 0, 1000000),
    "tapar_por_titular": (tr("Lo que sube por cada cosa tuya que te vieron hoy"), _G6, _E, 0, 1000000),
    "airear_precio": (tr("Precio por airear algo contra otro"), _G6, tr("El de serie; cada blanco puede tener el suyo."), 0, 1000000),
    "comprar_precio": (tr("Precio del periódico entero"), _G6, _E, 0, 100000000),
    "ingresos_dia": (tr("Lo que deja el periódico cada medianoche si es tuyo"), _G6, _E, 0, 1000000),
}
_FRASES_PERIODICO = {
    "nombre": (tr("Nombre del periódico"), ""), "nombre_portada": (tr("Nombre de la sección: portada"), ""), "nombre_sucesos": (tr("Nombre de la sección: sucesos"), ""),
    "nombre_sociedad": (tr("Nombre de la sección: sociedad"), ""), "nombre_deportes": (tr("Nombre de la sección: deportes"), ""),
    "nombre_economia": (tr("Nombre de la sección: economía"), ""), "nombre_tiempo": (tr("Nombre de la sección: el tiempo"), ""),
    "nombre_calle": (tr("Nombre de la sección: lo que se dice en la calle"), ""),
    "descripcion": (tr("Cómo te describen los testigos"), tr("{aspecto} es lo que llevas puesto; con marcas de género del protagonista: [un hombre|una mujer].")),
    "descripcion_sin": (tr("Cómo te describen si no se sabe qué llevas"), tr("Con marcas de género del protagonista.")),
    "frases_comprar": (tr("Compras el periódico"), "{nombre}"), "frases_sin_noticias": (tr("Un día sin noticias"), ""),
    "frases_tiempo_hoy": (tr("El tiempo de hoy"), "{tiempo}"), "frases_tiempo_manana": (tr("El tiempo de mañana"), "{tiempo}"),
    "frases_estacion": (tr("La estación"), "{estacion}, {dias}"), "frases_fiesta": (tr("Una fiesta que viene"), "{dias}, {fiesta}"),
    "frases_fiesta_hoy": (tr("La fiesta de hoy"), "{fiesta}"), "frases_tapar": (tr("Pagas para tapar"), ""), "frases_airear": (tr("Pagas para airear"), ""),
    "frases_dueno": (tr("Compras el periódico entero"), "{nombre}"), "frases_ingresos": (tr("Lo que deja tu periódico"), "{euros}"),
}

_G8 = tr("La tertulia")
_NUM_TERTULIA = {
    "hora_desde": (tr("Hora a la que empieza"), _G8, _H, 0, 23),
    "hora_hasta": (tr("Hora a la que acaba"), _G8, tr("Si es menor que la de empezar, acaba de madrugada."), 0, 23),
    "fama_alta": (tr("Fama desde la que hablan de ti con miedo"), _G8, tr("De 0 a 100."), 0, 100),
    "fama_baja": (tr("Fama hasta la que la ciudad se aburre"), _G8, tr("De 0 a 100."), 0, 100),
    "prestigio_alto": (tr("Prestigio desde el que te dan las gracias"), _G8, tr("De 0 a 100."), 0, 100),
}
_FRASES_TERTULIA = {
    "programa": (tr("Nombre del programa"), ""), "oyentes": (tr("Nombres de los oyentes que llaman"), tr("Uno por línea.")),
    "frases_entrada": (tr("Empieza el programa"), "{programa}"), "frases_presenta": (tr("Presenta a quien llama"), "{nombre}, {barrio}"),
    "frases_delitos": (tr("Opina de lo que te vieron hacer"), "{barrio}, {desc}"), "frases_tiroteo": (tr("Opina de los tiros"), ""),
    "frases_tiempo": (tr("Opina del tiempo"), "{tiempo}"), "frases_fiesta": (tr("Opina de una fiesta"), "{fiesta}"),
    "frases_fama_alta": (tr("Habla de ti con miedo"), "{tu}"), "frases_fama_baja": (tr("Se aburre"), ""),
    "frases_prestigio_alto": (tr("Te da las gracias"), "{tu}"), "frases_generico": (tr("Opina de cualquier cosa"), ""),
    "frases_tu_llamada": (tr("Te dan paso cuando llamas tú"), ""), "frases_ya_has_llamado": (tr("Ya has llamado esta noche"), ""),
    "frases_fuera_hora": (tr("No es hora de tertulia"), "{desde}, {hasta}"),
}

_G9 = tr("La crónica")
_NUM_CRONICA = {
    "maximo": (tr("Entradas como mucho en la crónica"), _G9, tr("Las más viejas se van borrando."), 10, 100000),
    "portadas_ano": (tr("Portadas del periódico que entran cada año"), _G9, tr("Con cero, ninguna."), 0, 1000),
}
_FRASES_CRONICA = {
    "frases_mision": (tr("Una misión de la historia"), "{titulo}"), "frases_fiesta": (tr("Una fiesta"), "{nombre}"),
    "frases_clima_temporal": (tr("Un temporal"), ""), "frases_clima_gota_fria": (tr("Una gota fría"), ""), "frases_portada": (tr("Una portada"), "{titular}"),
    "frases_periodico_dueno": (tr("Compras el periódico"), ""), "frases_fin_vida": (tr("Dejas a un protagonista por otro"), "{nombre}, {titulo}"),
    "frases_ano": (tr("Encabezado de cada año"), "{n}"), "frases_vacia": (tr("La crónica está en blanco"), ""),
    "frases_resumen": (tr("El resumen de tu vida"), "{nombre}, {titulo}, {desc}"),
}

_G10, _G11, _G12, _G13 = tr("El tiempo"), tr("El temporal y la gota fría"), tr("El seguro"), tr("Los carteristas y el calor")
_NUM_CLIMA = {
    "dias_estacion": (tr("Días que dura cada estación"), _G10, tr("Con cero, los del calendario del campo y la caza (caza_dias_estacion). Con otra cifra, esa, para toda la ciudad, el campo y la caza."), 0, 365),
    "cambia_variado": (tr("Probabilidad cada hora de que cambie el tiempo, con variado"), _G10, _P, 0, 100),
    "cambia_muy": (tr("Probabilidad cada hora de que cambie el tiempo, con muy variado"), _G10, _P, 0, 100),
    "muy_horas": (tr("Con muy variado, lo que multiplica lo que dura cada tiempo"), _G10, _X, 0.05, 10),
    "prevision_pct": (tr("Probabilidad de que acierte la previsión"), _G10, _P, 0, 100),
    "sirena_cada": (tr("Segundos entre una sirena del ferry y la siguiente, con niebla"), _G10, _S, 5, 3600),
    "ola_cada": (tr("Segundos entre una ola y la siguiente en el barco, con temporal"), _G11, _S, 2, 3600),
    "ola_dano": (tr("Daño de cada ola al barco"), _G11, "", 0, 100),
    "calado_cada": (tr("Segundos entre un charco y el siguiente, con gota fría"), _G11, _S, 2, 3600),
    "calado_pct": (tr("Probabilidad de que el coche se cale en cada charco"), _G11, _P, 0, 100),
    "calado_vel": (tr("Velocidad desde la que se cala"), _G11, tr("Metros por segundo."), 0, 100),
    "saqueo_cada": (tr("Segundos entre un género arrastrado y el siguiente"), _G11, _S, 5, 3600),
    "saqueo_pct": (tr("Probabilidad de que el agua arrastre género cerca"), _G11, _P, 0, 100),
    "garaje_pct": (tr("Probabilidad de que se inunde un garaje tuyo"), _G12, _P, 0, 100),
    "garaje_dano": (tr("Estado que pierde el vehículo del garaje inundado"), _G12, _P, 0, 100),
    "seguro_min": (tr("Lo que paga el seguro como poco"), _G12, _E, 0, 1000000),
    "seguro_max": (tr("Lo que paga el seguro como mucho"), _G12, _E, 0, 1000000),
    "inflar_factor": (tr("Al hinchar el parte, cuánto más pides"), _G12, _X, 1, 20),
    "inflar_pillado_pct": (tr("Probabilidad de que el perito no se lo crea"), _G12, _P, 0, 100),
    "inflar_multa": (tr("Multa si te pillan"), _G12, _E, 0, 1000000),
    "carterista_cada": (tr("Segundos entre un intento de carterista y el siguiente"), _G13, _S, 5, 3600),
    "carterista_min": (tr("Lo que te quita como poco"), _G13, _E, 0, 100000),
    "carterista_max": (tr("Lo que te quita como mucho"), _G13, _E, 0, 100000),
    "carterista_gente": (tr("Gente alrededor que hace falta"), _G13, tr("A menos de doce metros."), 1, 50),
    "sombra_desde": (tr("Con calor, hora desde la que la gente se queda a la sombra"), _G13, _H, 0, 23),
    "sombra_hasta": (tr("Hora hasta la que se queda a la sombra"), _G13, _H, 0, 24),
    "sombra_peatones": (tr("Gente en la calle a esas horas"), _G13, _X, 0, 5),
}
_FRASES_CLIMA = {
    "frases_calado": (tr("El coche se cala"), "{tecla}"), "frases_ola": (tr("Una ola golpea el barco"), ""), "frases_mar_peligro": (tr("La primera ola"), ""),
    "frases_saqueo": (tr("El agua arrastra género"), "{objeto}, {situar}"), "frases_garaje": (tr("Se inunda tu garaje"), "{casa}, {vehiculo}"),
    "frases_seguro_ok": (tr("El seguro paga"), "{euros}"), "frases_seguro_inflar_ok": (tr("El parte hinchado cuela"), "{euros}"),
    "frases_seguro_inflar_mal": (tr("Te pillan hinchando el parte"), "{euros}"), "frases_sin_seguro": (tr("No tienes seguro"), ""),
    "frases_ferry_cerrado": (tr("El ferry no sale por el temporal"), ""), "frases_carterista": (tr("Te roba un carterista"), "{euros}"),
    "frases_prevision": (tr("La previsión de mañana"), "{tiempo}"), "nombre_despejado": (tr("Cómo se llama el cielo despejado"), ""),
    "cielo_despejado": (tr("Lo que dice la T con el cielo despejado"), ""),
}
_ENTEROS = ("escalada_ciclo", "escalada_respiro_pct", "buenos_dias_hora", "calma_abatidos", "precio", "precio_movil", "guardar_max", "exagera_pct", "error_pct",
            "titulares_seccion", "azar_n", "vigila_dias", "vigila_patrullas", "gente_dias", "tapar_precio", "tapar_por_titular", "airear_precio", "comprar_precio",
            "ingresos_dia", "exagera_min", "exagera_max", "hora_desde", "hora_hasta", "fama_alta", "fama_baja", "prestigio_alto", "maximo", "portadas_ano",
            "dias_estacion", "cambia_variado", "cambia_muy", "prevision_pct", "ola_dano", "calado_pct", "saqueo_pct", "garaje_pct", "garaje_dano", "seguro_min",
            "seguro_max", "inflar_pillado_pct", "inflar_multa", "carterista_min", "carterista_max", "carterista_gente", "sombra_desde", "sombra_hasta")


# La Nochevieja vivida en la plaza (1.8.4, foro; juego/nochevieja.py): sus números, sus frases y sus guiones
_G14, _G15, _G16 = tr("Lo que acerca la noche"), tr("Quién viene"), tr("El ritmo de la noche")
_NUM_NOCHEVIEJA = {
    "afinidad": (tr("Afinidad que sube con tu pareja o con quien va contigo"), _G14, "", 0, 100),
    "amistad": (tr("Amistad que sube con tus amistades y conocidos"), _G14, "", 0, 100),
    "carino": (tr("Cariño que sube con tus hijos"), _G14, "", 0, 100),
    "abrazo_extra": (tr("Lo de más por un abrazo o un baile; el beso, el doble"), _G14, "", 0, 100),
    "animo": (tr("Ánimo que sube al acabar la noche"), _G14, "", 0, 100),
    "encuentro_pct": (tr("Probabilidad de encontrarte con un conocido entre la gente"), _G14, _P, 0, 100),
    "encuentro_amistad": (tr("Amistad que sube con ese encuentro"), _G14, "", 0, 100),
    "viene_pct": (tr("Probabilidad de que una amistad diga que sí"), _G15, _P, 0, 100),
    "conocido_pct": (tr("Probabilidad de que un conocido diga que sí"), _G15, _P, 0, 100),
    "hijo_adulto_pct": (tr("Probabilidad de que un hijo adulto diga que sí"), _G15, _P, 0, 100),
    "planton": (tr("Lo que baja si invitas y no vas"), _G15, tr("Afinidad, cariño o amistad. Con cero, nadie se lo toma mal."), 0, 100),
    "invitar_dias": (tr("Días antes en que se puede invitar desde el móvil"), _G15, "", 0, 60),
    "amigos_max": (tr("Amistades que salen para invitar, como mucho"), _G15, "", 0, 50),
    "conocidos_max": (tr("Conocidos que salen para invitar, como mucho"), _G15, "", 0, 50),
    "minutos_despues": (tr("Minutos de reloj que pasan tras la medianoche"), _G16, _MIN, 0, 600),
    "nudos_fallo_pct": (tr("Probabilidad de que se te escurra la cinta de los nudos"), _G16, _P, 0, 100),
    "seg_corto": (tr("Segundos de un momento corto"), _G16, _S, 0.5, 60),
    "seg_medio": (tr("Segundos de un momento normal"), _G16, _S, 0.5, 60),
    "seg_largo": (tr("Segundos de un momento largo"), _G16, _S, 0.5, 60),
    "cuenta_desde": (tr("Desde qué número se cuenta hacia atrás"), _G16, tr("Como mucho, los números de la lista de la cuenta atrás."), 1, 60),
}
_N = "{n}"
_FRASES_NOCHEVIEJA = {
    "fiestas": (tr("Las fiestas que se viven así"), tr("Una por línea: el identificador de una fiesta del calendario. De serie, nochevieja.")),
    "frases_opcion": (tr("Cómo se llama la opción en el sitio"), ""), "frases_llegada_sol": (tr("Llegas sin nadie"), ""),
    "frases_llegada_comp": (tr("Llegas con los tuyos"), "{lista}"), "frases_te_esperan": (tr("Te esperan en la plaza, varios"), "{lista}"),
    "frases_te_espera": (tr("Te espera en la plaza, una sola persona"), _N),
    "frases_comp_pareja": (tr("Lo que dice tu pareja"), _N), "frases_comp_hijo": (tr("Lo que dice un hijo"), _N),
    "frases_comp_amigo": (tr("Lo que dice una amistad"), _N), "frases_comp_conocido": (tr("Lo que dice un conocido"), _N),
    "frases_comp_acompanante": (tr("Lo que dice quien va contigo"), _N), "frases_encuentro": (tr("Te encuentras con un conocido"), _N),
    "frases_baile_comp": (tr("Bailas con alguien de los tuyos"), _N), "frases_baile_gente": (tr("Bailas con la gente"), ""),
    "frases_escuchar": (tr("Te quedas escuchando"), ""), "frases_aviso_cuenta": (tr("Empieza la cuenta atrás"), ""),
    "frases_numeros": (tr("Los números de la cuenta atrás"), tr("Una por línea, del más alto al uno.")),
    "frases_cuartos": (tr("Suenan los cuartos: cómo recibes las campanadas"), ""), "frases_nudos": (tr("Los doce nudos, bien"), ""),
    "frases_nudos_fallo": (tr("Los doce nudos, con la cinta escurrida"), ""), "frases_mano": (tr("Las campanadas de la mano"), ""),
    "frases_silencio": (tr("Las campanadas en silencio"), ""), "frases_campanadas": (tr("La duodécima campanada"), ""),
    "frases_deseo_pide": (tr("Pides un deseo"), ""), "frases_deseo_salud": (tr("El deseo de salud"), ""), "frases_deseo_amor": (tr("El deseo de amor"), ""),
    "frases_deseo_suerte": (tr("El deseo de suerte"), ""), "frases_deseo_paz": (tr("El deseo de un año tranquilo"), ""),
    "frases_feliz": (tr("Feliz año: qué haces"), ""), "frases_abrazo_uno": (tr("Abrazas a alguien"), _N), "frases_beso": (tr("Besas a tu pareja"), _N),
    "frases_abrazo_todos": (tr("Abrazas a todos los tuyos"), ""), "frases_desconocidos": (tr("Felicitas el año a desconocidos"), ""),
    "frases_brindis_pide": (tr("El brindis: por qué brindas"), ""), "frases_brindis_ausentes": (tr("Por los que no están"), ""),
    "frases_brindis_nosotros": (tr("Por los que estamos"), ""), "frases_brindis_ano": (tr("Por el año que empieza"), ""),
    "frases_fuegos_comp": (tr("Alguien de los tuyos con los fuegos"), _N), "frases_final": (tr("La plaza se vacía"), "{hora}"),
    "frases_final_comp": (tr("Os despedís"), "{lista}"), "frases_salir": (tr("Te vas antes de las campanadas"), ""),
    "frases_invitar_viene": (tr("Al invitar: dice que sí"), _N), "frases_invitar_no": (tr("Al invitar: dice que no"), _N),
    "frases_invitar_hijo": (tr("Al invitar a un hijo pequeño"), _N), "frases_invitar_quitar": (tr("Dejas de invitar a alguien"), _N),
    "frases_planton": (tr("Al día siguiente, si invitaste y no fuiste"), _N),
}
_TIEMPO_NV = [("", tr("Con cualquier tiempo")), ("seco", tr("Sin lluvia")), ("lluvia", tr("Solo con lluvia"))]
_MOMENTOS_NV = (("llegada", tr("La llegada")), ("ambiente", tr("El ambiente")), ("gente", tr("La gente")),
                ("actuaciones", tr("Las actuaciones")), ("cuenta_atras", tr("Antes de la cuenta atrás")), ("fuegos", tr("Los fuegos")),
                ("despedida", tr("La despedida")))


def _campos(aj, numeros, frases):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        f = frases[k]
        e, huecos = f if isinstance(f, tuple) else (f, "")
        ayuda = huecos if k in ("clases_violentas", "oyentes", "fiestas", "frases_numeros") else (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip()
        campos.append(c(k, e, "textos", ayuda, grupo=tr("Frases")))
    return campos


_EST = [("primavera", tr("Primavera")), ("verano", tr("Verano")), ("otoño", tr("Otoño")), ("invierno", tr("Invierno"))]
_SECC = [(s, periodico.nombre_seccion(s)) for s in periodico.SECCIONES]
_EFECTO = [("patrullas", tr("Más patrullas en el barrio")), ("gente", tr("Más gente en el barrio"))]
_NARR = [(m, m) for m in narrador.MODOS if m != "como_hoy"]
_GT = tr("Cuándo sale")
_GE = tr("Efectos")


def _num_campo(k, e, ayuda, minimo, maximo, entero=False, grupo=None, defecto=None):
    d = c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo)
    if grupo:
        d["grupo"] = grupo
    if defecto is not None:
        d["defecto"] = defecto
    return d


ESQUEMAS = {
    "ajuste_narrador": {"titulo": tr("El narrador de los sucesos y la calma: números y frases"),
                        "resumen": lambda d: tr('Calma corta de {a} minutos').format(a=d.get("calma_corta", 30)), "campos": _campos(narrador.AJ, _NUM_NARRADOR, _FRASES_NARRADOR)},
    "narrador": {"titulo": tr("Narrador de los sucesos"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '')}", "campos": [
        c("id", tr("Identificador"), "opcion", tr("El valor de la opción Cómo vienen los sucesos al que pone voz."), req=True, ops=_NARR),
        c("nombre", tr("Nombre"), ayuda=tr("Quién es: la vecina del quinto...")),
        c("sonido", tr("Sonido de los buenos días"), ayuda=tr("Identificador de un sonido del juego.")),
        c("frases_buenos_dias", tr("Sus buenos días"), "textos", tr("Una por línea; se dice una al azar. Vacío, no saluda. Con marcas de género del protagonista.")),
    ]},
    "ajuste_periodico": {"titulo": tr("El periódico de la mañana: números y frases"),
                         "resumen": lambda d: tr('A {a} euros en el quiosco').format(a=d.get("precio", 2)), "campos": _campos(periodico.AJ, _NUM_PERIODICO, _FRASES_PERIODICO)},
    "titular_diario": {"titulo": tr("Titular del periódico"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('seccion', '')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("seccion", tr("Sección"), "opcion", "", req=True, ops=_SECC, grupo=_GT),
        c("fuente", tr("De dónde sale"), "opcion", tr("De una estadística que subió ayer, de lo apuntado ayer o de la ciudad, al azar."), req=True,
          ops=[("stat", tr("Una estadística que subió ayer")), ("registro", tr("Lo apuntado ayer")), ("azar", tr("Al azar, cosas de la ciudad"))], grupo=_GT),
        c("stat", tr("Estadística"), ayuda=tr("Con De una estadística: enemigos, atracos, vehiculos_robados, detenciones, buenas_acciones, bodas, hijos, carreras, peces..."), grupo=_GT),
        c("tipo", tr("Lo apuntado"), ayuda=tr("Con Lo apuntado: delito_visto, tiempo o fiesta."), grupo=_GT),
        _num_campo("minimo", tr("Cuántas veces hace falta"), tr("Lo que tiene que haber subido, o las veces apuntado."), 0, 10000, True, _GT),
        _num_campo("peso", tr("Probabilidad de salir cada día"), tr("Con Al azar. De 0 a 100."), 0, 100, True, _GT),
        c("tuyo", tr("Habla de ti"), "si_no", tr("Se tapa pagando en la redacción."), grupo=_GE),
        c("portada", tr("Sale también en portada"), "si_no", "", grupo=_GE),
        c("efecto", tr("Efecto en la ciudad"), "opcion", tr("Sin valor, ninguno. Va al barrio de la noticia."), ops=_EFECTO, grupo=_GE),
        c("frases", tr("Titulares"), "textos", tr("Uno por línea; sale uno al azar. Huecos: {n}, {barrio}, {desc}, {delito} y {que}.")),
        c("exagera", tr("Titulares exagerados"), "textos", tr("Uno por línea. Vacío, nunca exagera.")),
    ]},
    "blanco_prensa": {"titulo": tr("Contra quién se airea una noticia"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula, con su artículo: un concejal.")),
        c("frases", tr("Titulares"), "textos", tr("Uno por línea. Huecos: {barrio} y {banda}.")),
        c("efecto", tr("Efecto en la ciudad"), "opcion", tr("Sin valor, ninguno."), ops=_EFECTO),
        _num_campo("dias", tr("Días que dura el efecto"), "", 0, 365, True),
        _num_campo("precio", tr("Precio"), tr("Con cero, el de los datos del periódico."), 0, 10000000, True),
        _num_campo("ciudadania", tr("Lo que cambia tu prestigio"), tr("Puede restar."), -100, 100),
        _num_campo("fama", tr("Lo que cambia tu fama"), tr("Puede restar."), -100, 100),
    ]},
    "ajuste_tertulia": {"titulo": tr("La tertulia de la radio: números y frases"),
                        "resumen": lambda d: tr('De las {a} a las {b}').format(a=d.get("hora_desde", 22), b=d.get("hora_hasta", 2)), "campos": _campos(periodico.AJT, _NUM_TERTULIA, _FRASES_TERTULIA)},
    "llamada_tertulia": {"titulo": tr("Lo que dices al llamar a la tertulia"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('texto', '')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("texto", tr("Lo que dices"), req=True),
        c("respuesta", tr("Lo que te contesta el presentador"), "textos", tr("Una por línea; se dice una al azar.")),
        _num_campo("fama", tr("Lo que cambia tu fama"), tr("Puede restar."), -100, 100),
        _num_campo("prestigio", tr("Lo que cambia tu prestigio"), tr("Puede restar."), -100, 100),
    ]},
    "ajuste_cronica": {"titulo": tr("La crónica de Puerto Bravo: números y frases"),
                       "resumen": lambda d: tr('{a} entradas como mucho').format(a=d.get("maximo", 400)), "campos": _campos(cronica.AJ, _NUM_CRONICA, _FRASES_CRONICA)},
    "hito_cronica": {"titulo": tr("Hito de la crónica"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('stat', '')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("stat", tr("Estadística"), req=True, ayuda=tr("Una estadística de la partida, o prestigio, fama, dinero, propiedades o misiones.")),
        c("umbrales", tr("Cifras que se apuntan"), "textos", tr("Una por línea: al pasar cada una, entra en la crónica.")),
        c("frases", tr("Lo que se escribe"), "textos", tr("Una por línea; se escribe una al azar. Hueco: {n}, la cifra.")),
    ]},
    "titulo_vida": {"titulo": tr("Título de una vida"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('titulo', '')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("titulo", tr("Título"), req=True, ayuda=tr("Con marcas de género del protagonista: [El buen vecino|La buena vecina].")),
        c("desc", tr("Lo que dice de ti"), ayuda=tr("Una frase.")),
        c("condiciones", tr("Condiciones"), "textos", tr("Una por línea, como prestigio>=70 o enemigos>=50; tienen que cumplirse todas. Sirven las estadísticas y prestigio, fama, dinero, propiedades y misiones.")),
        _num_campo("prioridad", tr("Prioridad"), tr("Si se cumplen varios, gana el más alto."), -1000, 1000, True),
    ]},
    "ajuste_clima": {"titulo": tr("El clima y las estaciones: números y frases"),
                     "resumen": lambda d: tr('Cambia el {a} por ciento de las horas').format(a=d.get("cambia_variado", 14)), "campos": _campos(clima.AJ, _NUM_CLIMA, _FRASES_CLIMA)},
    "tiempo_clima": {"titulo": tr("Un tiempo"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '')}", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Los de serie: lluvia, niebla, levante, calor, temporal y gota_fria.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula: niebla.")),
        c("cielo", tr("Lo que dice la T"), ayuda=tr("Hay niebla espesa: se ve muy poco.")),
        c("anuncio", tr("Al empezar"), "textos", tr("Una por línea; se dice una al azar.")),
        c("anuncio_corto", tr("Al empezar, con los avisos cortos"), "textos", tr("Solo lo que cambia, sin explicarlo: Empieza a llover. Una por línea. Vacío, se dice la primera frase del aviso entero.")),
        c("fin", tr("Al acabar"), "textos", tr("Una por línea; se dice una al azar.")),
        c("sonido", tr("Sonido de fondo"), ayuda=tr("Identificador de un sonido en bucle. Vacío, ninguno (la lluvia tiene el suyo).")),
        _num_campo("vol", tr("Volumen del fondo"), tr("De 0 a 1."), 0, 1, grupo=tr("Sonido")),
        c("lluvia", tr("Llueve"), "si_no", tr("El asfalto mojado y la lluvia de siempre."), grupo=tr("Qué trae")),
        c("temporal", tr("Solo con la opción Temporales y gota fría"), "si_no", "", grupo=tr("Qué trae")),
        c("ferry_cierra", tr("No sale el ferry"), "si_no", "", grupo=tr("Qué trae")),
        c("mar_peligro", tr("El mar golpea el barco"), "si_no", "", grupo=tr("Qué trae")),
        c("inunda", tr("Inunda las calles"), "si_no", tr("Los coches se calan, los garajes cogen agua y el agua arrastra género."), grupo=tr("Qué trae")),
        c("sirena", tr("Suena la sirena del ferry"), "si_no", "", grupo=tr("Qué trae")),
        c("sombra", tr("A mediodía la gente se queda a la sombra"), "si_no", "", grupo=tr("Qué trae")),
        c("costa", tr("Su sonido solo en el puerto y la playa"), "si_no", "", grupo=tr("Qué trae")),
    ] + [_num_campo("peso_" + k, tr("Cuánto sale en {e}").format(e=e.lower()), tr("Con cero, nunca en esa estación."), 0, 1000, True, tr("Cuándo sale"))
         for k, e in (("primavera", tr("Primavera")), ("verano", tr("Verano")), ("otono", tr("Otoño")), ("invierno", tr("Invierno")))] + [
        _num_campo("horas_min", tr("Horas que dura como poco"), "", 0.5, 240, grupo=tr("Cuándo sale")),
        _num_campo("horas_max", tr("Horas que dura como mucho"), "", 0.5, 240, grupo=tr("Cuándo sale")),
        _num_campo("vista", tr("Lo que ven la policía y los testigos"), _X, 0.05, 5, grupo=_GE),
        _num_campo("sed", tr("La sed"), _X, 0, 10, grupo=_GE),
        _num_campo("viento", tr("El viento en el golf, el paracaídas y el vuelo"), _X, 0, 10, grupo=_GE),
        _num_campo("pesca", tr("Lo que tardan en picar"), _X, 0.1, 10, grupo=_GE),
        _num_campo("peatones", tr("Gente en la calle"), _X, 0, 5, grupo=_GE),
        _num_campo("trafico", tr("Tráfico"), _X, 0, 5, grupo=_GE),
    ]},
    "estacion_ciudad": {"titulo": tr("Una estación en la ciudad"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '')}", "campos": [
        c("id", tr("Estación"), "opcion", tr("La del calendario del campo y la caza."), req=True, ops=_EST),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula: verano.")),
        c("anuncio", tr("Al empezar"), "textos", tr("Una por línea; se dice una al azar.")),
        c("anuncio_corto", tr("Al empezar, con los avisos cortos"), "textos", tr("Solo lo que cambia, sin explicarlo: Empieza a llover. Una por línea. Vacío, se dice la primera frase del aviso entero.")),
        c("ambiente", tr("Lo que dice la T"), ayuda=tr("Es verano: la ciudad está llena de turistas.")),
        _num_campo("peatones", tr("Gente en la calle"), _X, 0, 5, grupo=_GE),
        _num_campo("trafico", tr("Tráfico"), _X, 0, 5, grupo=_GE),
        _num_campo("comida", tr("Precios de la comida"), _X, 0.1, 5, grupo=_GE),
        _num_campo("patrullas", tr("Patrullas de más"), "", 0, 10, True, grupo=_GE),
        _num_campo("carteristas", tr("Carteristas entre el gentío"), _P, 0, 100, True, grupo=_GE),
        _num_campo("playa", tr("Gente en los barrios de playa"), _X, 0, 5, grupo=_GE),
    ]},
    "fiesta_calendario": {"titulo": tr("Una fiesta del calendario"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula, con su artículo: la noche de San Juan.")),
        c("mapa", tr("Localidad"), ayuda=tr("Identificador del mapa: puerto_bravo, villaseca... Vacío, en todas.")),
        c("lugar", tr("Su sitio"), ayuda=tr("Identificador del lugar: allí suena y se montan los puestos.")),
        c("estacion", tr("Estación"), "opcion", tr("Con el día, la fecha. Sin valor, usa la iglesia."), ops=_EST, grupo=tr("La fecha")),
        _num_campo("dia", tr("Día de la estación"), tr("Del 1 a lo que dure la estación."), 1, 365, True, tr("La fecha")),
        c("iglesia", tr("O en la fiesta de esta iglesia"), ayuda=tr("Identificador de una iglesia de iglesias.json: la fiesta va en los días de su patrón."), grupo=tr("La fecha")),
        _num_campo("hora_desde", tr("Hora a la que empieza"), _H, 0, 23, True, tr("La fecha")),
        _num_campo("hora_hasta", tr("Hora a la que acaba"), tr("Si es menor, de madrugada."), 0, 24, True, tr("La fecha")),
        _num_campo("anuncio_dias", tr("Días antes que se anuncia"), "", 0, 60, True, tr("La fecha")),
        c("frases_anuncio", tr("El anuncio"), "textos", tr("Una por línea. Huecos: {nombre}, {dias} y {lugar}.")),
        c("frases_empieza", tr("Al empezar"), "textos", tr("Una por línea. Hueco: {nombre}.")),
        c("frases_ambiente", tr("De vez en cuando, cerca"), "textos", tr("Una por línea.")),
        c("frases_medianoche", tr("A medianoche"), "textos", tr("Una por línea. Vacío, nada.")),
        c("sonido", tr("Sonido de fondo"), ayuda=tr("En bucle, desde su sitio."), grupo=tr("Sonido")),
        c("sonido_medianoche", tr("Sonido a medianoche"), ayuda=tr("Como las campanadas. Vacío, ninguno."), grupo=tr("Sonido")),
        _num_campo("peatones", tr("Gente en la calle"), _X, 0, 5, grupo=_GE),
        _num_campo("patrullas", tr("Patrullas de más"), "", 0, 10, True, grupo=_GE),
        _num_campo("carteristas", tr("Carteristas entre el gentío"), _P, 0, 100, True, grupo=_GE),
        c("puesto", tr("Se puede montar un puesto"), "si_no", "", grupo=tr("El puesto")),
        _num_campo("puesto_precio", tr("Lo que cuesta el sitio"), _E, 0, 100000, True, tr("El puesto")),
        _num_campo("puesto_min", tr("Lo que se vende como poco"), _E, 0, 100000, True, tr("El puesto")),
        _num_campo("puesto_max", tr("Lo que se vende como mucho"), _E, 0, 100000, True, tr("El puesto")),
        _num_campo("puesto_horas", tr("Horas que pasan"), "", 0.5, 24, grupo=tr("El puesto")),
    ]},
    "ajuste_nochevieja": {"titulo": tr("La Nochevieja en la plaza: números y frases"),
                          "resumen": lambda d: tr("Sube {a} de afinidad").format(a=d.get("afinidad", 8)), "campos": _campos(nochevieja.AJ, _NUM_NOCHEVIEJA, _FRASES_NOCHEVIEJA)},
    "guion_nochevieja": {"titulo": tr("Un guion de la Nochevieja en la plaza"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '')}", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Los de serie: orquesta, puerto, lluvia y coro.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("La orquesta en el balcón.")),
        c("tiempo", tr("Con qué tiempo sale"), "opcion", tr("Cada noche sale uno al azar de los que valen con el tiempo que hace."), ops=_TIEMPO_NV),
        c("sonido_actuacion", tr("Sonido de las actuaciones"), ayuda=tr("Identificador de un sonido del juego: fiesta_verbena, concierto_pop...")),
    ] + [c(k, e, "textos", tr("Una por línea; se dice una al azar.") if k != "actuaciones" else tr("Una por línea; salen dos al azar, y en la primera se elige qué haces."))
         for k, e in _MOMENTOS_NV]},
}
SECCIONES = [("narrador_sucesos", tr("El narrador de los sucesos y la calma: números y frases"), "ajuste_narrador"),
             ("narradores", tr("Los narradores y sus buenos días"), "narrador"),
             ("periodico_diario", tr("El periódico de la mañana: números y frases"), "ajuste_periodico"),
             ("titulares_diario", tr("El periódico: los titulares"), "titular_diario"),
             ("blancos_prensa", tr("El periódico: contra quién se airea"), "blanco_prensa"),
             ("tertulia_radio", tr("La tertulia de la radio: números y frases"), "ajuste_tertulia"),
             ("llamadas_tertulia", tr("La tertulia: lo que dices al llamar"), "llamada_tertulia"),
             ("cronica", tr("La crónica de Puerto Bravo: números y frases"), "ajuste_cronica"),
             ("hitos_cronica", tr("La crónica: los hitos"), "hito_cronica"),
             ("titulos_vida", tr("La crónica: los títulos de una vida"), "titulo_vida"),
             ("clima", tr("El clima y las estaciones: números y frases"), "ajuste_clima"),
             ("tiempos", tr("El clima: los tiempos"), "tiempo_clima"),
             ("estaciones_ciudad", tr("Las estaciones en la ciudad"), "estacion_ciudad"),
             ("fiestas_calendario", tr("Las fiestas del calendario"), "fiesta_calendario"),
             ("nochevieja", tr("La Nochevieja en la plaza: números y frases"), "ajuste_nochevieja"),
             ("guiones_nochevieja", tr("La Nochevieja en la plaza: los guiones"), "guion_nochevieja")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    secciones.extend(SECCIONES)
