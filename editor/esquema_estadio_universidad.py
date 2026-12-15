"""Esquema del editor para el estadio, la universidad y la biblioteca (versión 1.8.1; data/datos/estadio_universidad.json,
juego/estadio.py, juego/universidad.py y juego/biblioteca.py): los números y las frases de cada uno, las ligas del
Atlético Bravo con sus equipos, las carreras con sus asignaturas y sus preguntas de examen, y los libros con sus capítulos."""
from juego.i18n import tr
from juego import biblioteca, estadio, grada, universidad


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


# ---------------------------------------------------------------------- el estadio
_G_CAL = tr("Calendario y liga")
_G_FUERZA = tr("Fuerza y goles")
_G_IR = tr("Ir al estadio")
_G_AP = tr("Apuestas")
_NUM_ESTADIO = {
    "cada_dias": (tr("Días entre una jornada y la siguiente"), _G_CAL, "", 1, 60),
    "hora": (tr("Hora a la que se juegan los partidos"), _G_CAL, "", 0, 23),
    "primer_partido": (tr("Días desde el inicio de la temporada hasta el primer partido"), _G_CAL, "", 0, 60),
    "descanso_dias": (tr("Días de descanso entre una temporada y la siguiente"), _G_CAL, "", 0, 365),
    "duracion_minutos": (tr("Minutos que dura un partido, con el descanso"), _G_CAL, tr("Hasta entonces no se sabe el resultado."), 30, 300),
    "goles_media": (tr("Goles por equipo y partido, de media"), _G_FUERZA, "", 0.1, 10),
    "ventaja_local": (tr("Ventaja de jugar en casa, por ciento"), _G_FUERZA, "", 0, 200),
    "fuerza_inicial": (tr("Fuerza del Atlético Bravo al empezar"), _G_FUERZA, tr("La de los rivales, en cada liga."), 1, 100),
    "fuerza_ascenso": (tr("Fuerza que gana al subir de categoría"), _G_FUERZA, "", 0, 50),
    "fuerza_descenso": (tr("Fuerza que pierde al bajar"), _G_FUERZA, "", 0, 50),
    "fuerza_apoyo": (tr("Fuerza que suma cada partido al que vas"), _G_FUERZA, tr("Se nota la temporada siguiente."), 0, 10),
    "apoyo_max": (tr("Fuerza que suma la grada, como mucho, en una temporada"), _G_FUERZA, "", 0, 50),
    "entrada": (tr("Precio de la entrada en una liga que no dice el suyo"), _G_IR, "", 0, 10000),
    "abre_antes": (tr("Minutos antes del partido en que abre la taquilla"), _G_IR, "", 0, 600),
    "tarde": (tr("Minutos después de empezar en que aún se puede entrar"), _G_IR, "", 0, 120),
    "partido_horas": (tr("Horas que pasan viendo un partido"), _G_IR, "", 0.25, 6),
    "seg_corto": (tr("Segundos reales de un momento corto del partido"), _G_IR, tr("Con Intro se pasa antes."), 0.5, 60),
    "seg_medio": (tr("Segundos de un momento normal"), _G_IR, "", 0.5, 60),
    "seg_largo": (tr("Segundos de un momento largo"), _G_IR, "", 0.5, 120),
    "ocasiones_min": (tr("Ocasiones de gol en un partido, como poco"), _G_IR, "", 0, 30),
    "ocasiones_max": (tr("Y como mucho"), _G_IR, "", 0, 30),
    "tarjetas_max": (tr("Tarjetas en un partido, como mucho"), _G_IR, "", 0, 20),
    "relleno": (tr("Momentos de juego sin nada especial"), _G_IR, "", 0, 20),
    "animo_gana": (tr("Ánimo si gana el Atlético, una vez al día"), _G_IR, "", 0, 100),
    "animo_empata": (tr("Ánimo si empata"), _G_IR, "", 0, 100),
    "animo_pierde": (tr("Ánimo que se pierde si pierde"), _G_IR, "", 0, 100),
    "animo_ascenso": (tr("Ánimo cuando sube de categoría"), _G_IR, "", 0, 100),
    "afinidad_partido": (tr("Afinidad que da ir con tu pareja o con quien va contigo"), _G_IR, "", 0, 100),
    "amistad_partido": (tr("Amistad que da ir con un amigo"), _G_IR, "", 0, 100),
    "viene_pct": (tr("Probabilidad de que un amigo pueda venir, por ciento"), _G_IR, "", 0, 100),
    "cita_antes": (tr("Ir al fútbol como plan de Vida social: minutos antes del partido en que quedáis en la puerta"), _G_IR,
                   tr("Al quedar para el plan Ir al fútbol, la hora es la del partido menos estos minutos."), 0, 120),
    "plan_dias": (tr("Ir al fútbol como plan de Vida social: días por delante en que se puede quedar"), _G_IR,
                  tr("Solo salen los partidos de casa de estos días; si no hay ninguno, se dice cuándo es el próximo."), 0, 60),
    "bocadillo_precio": (tr("Precio del bocadillo y el refresco del descanso"), _G_IR, "", 0, 1000),
    "bocadillo_hambre": (tr("Hambre que quita"), _G_IR, "", 0, 100),
    "bocadillo_sed": (tr("Sed que quita"), _G_IR, "", 0, 100),
    "oir_estadio": (tr("Metros desde los que se oye el público en la calle"), _G_IR, "", 10, 2000),
    "apuesta_margen": (tr("Margen de la casa de apuestas, por ciento"), _G_AP, tr("Cuanto más alto, peores cuotas."), 0, 90),
    "simulaciones": (tr("Partidos simulados para calcular las cuotas"), _G_AP, "", 50, 5000),
}
_ENT_ESTADIO = ("cada_dias", "hora", "primer_partido", "descanso_dias", "duracion_minutos", "entrada", "abre_antes", "tarde", "ocasiones_min", "ocasiones_max",
                "tarjetas_max", "relleno", "bocadillo_precio", "simulaciones", "viene_pct", "cita_antes", "plan_dias")
_FR_ESTADIO = {
    "nombre_equipo": (tr("Nombre del equipo de la ciudad"), ""), "lugares": (tr("Lugares que son su estadio"), tr("identificadores de lugar")),
    "apuestas": (tr("Cantidades que se pueden apostar"), tr("una por línea, en euros")),
    "jugadores": (tr("Jugadores del Atlético"), ""), "arbitros": (tr("Árbitros"), ""),
    "frases_megafonia": (tr("La megafonía antes del partido"), "{local}, {visitante} y {rival}"), "frases_salida": (tr("Salen los equipos"), ""),
    "frases_inicio": (tr("Empieza el partido"), "{arbitro}"), "frases_gol_propio": (tr("Gol del Atlético"), "{minuto} y {jugador}"),
    "frases_gol_rival": (tr("Gol del rival"), "{minuto} y {rival}"), "frases_ocasion_propia": (tr("Ocasión del Atlético"), "{minuto} y {jugador}"),
    "frases_ocasion_rival": (tr("Ocasión del rival"), "{minuto} y {rival}"), "frases_tarjeta": (tr("Tarjeta al Atlético, o a nadie en concreto"), "{minuto} y {arbitro}"),
    "frases_tarjeta_rival": (tr("Tarjeta al rival"), "{minuto}, {arbitro} y {rival}"),
    "frases_relleno": (tr("Juego sin nada especial"), ""), "frases_descanso": (tr("El descanso"), "{marcador}"), "frases_segunda": (tr("La segunda parte"), ""),
    "frases_final_gana": (tr("Final: gana el Atlético"), "{marcador}"), "frases_final_empata": (tr("Final: empate"), "{marcador}"),
    "frases_final_pierde": (tr("Final: pierde el Atlético"), "{marcador}"), "frases_clasificacion": (tr("Cómo queda en la tabla"), "{puesto}, {total} y {puntos}"),
    "frases_bocadillo": (tr("El bocadillo del descanso"), ""), "frases_cantar": (tr("Cantas con la grada"), ""),
    "frases_radio_inicio": (tr("Empieza el partido por la radio"), "{local} y {visitante}"), "frases_publico_calle": (tr("El público se oye desde la calle"), ""),
    "frases_comp_gol": (tr("Quien va contigo, en un gol"), "{n}"), "frases_comp_rival": (tr("Quien va contigo, en un gol del rival"), "{n}"),
    "frases_comp_descanso": (tr("Quien va contigo, en el descanso"), "{n}"), "frases_comp_final": (tr("Quien va contigo, al acabar"), "{n}"),
    "frases_comp_viene": (tr("Un amigo o tu pareja viene"), "{n}"), "frases_comp_no": (tr("Un amigo no puede venir"), "{n}"),
    "frases_cita_propone": (tr("Ir al fútbol como plan: lo que te dice quien te invita"), "{rival}"),
    "frases_cita_puerta": (tr("Ir al fútbol como plan: te espera en la puerta del estadio"), "{n}, {partido} y {hora}"),
    "frases_cita_grada": (tr("Ir al fútbol como plan: os sentáis juntos en la grada"), "{n}"),
    "frases_cita_sin_partido": (tr("Ir al fútbol como plan: no hay partido en casa estos días"), "{cuando}"),
    "frases_cita_sin_temporada": (tr("Ir al fútbol como plan: no quedan partidos en casa esta temporada"), ""),
    "frases_cita_ya_no_da_tiempo": (tr("Ir al fútbol como plan: el partido es hoy y ya no da tiempo a quedar"), "{cuando}, {n} y {proximo}"),
    "frases_cita_trabaja": (tr("Ir al fútbol como plan: quien va contigo trabaja a la hora del partido"), "{cuando} y {n}"),
    "frases_radio_gana": (tr("Radio: ganó el Atlético"), "{goles}, {rival}, {puesto} y {liga}"), "frases_radio_empata": (tr("Radio: empató"), "{goles}, {rival}, {puesto} y {liga}"),
    "frases_radio_pierde": (tr("Radio: perdió"), "{goles}, {rival}, {puesto} y {liga}"), "frases_radio_ascenso": (tr("Radio: va en puesto de ascenso"), ""),
    "frases_radio_proximo": (tr("Radio: el próximo partido"), "{dia}, {hora} y {rival}"), "frases_ascenso": (tr("Sube de categoría"), "{puesto} y {liga}"),
    "frases_descenso": (tr("Baja de categoría"), "{puesto} y {liga}"), "frases_sigue": (tr("Acaba la temporada sin subir ni bajar"), "{puesto} y {liga}"),
    "frases_nueva_temporada": (tr("Empieza una temporada"), "{n}, {liga} y {dia}"), "frases_apuesta_gana": (tr("Ganas una apuesta"), "{rival} y {euros}"),
    "frases_apuesta_pierde": (tr("Pierdes una apuesta"), "{rival} y {goles}"), "frases_aficion": (tr("Lo que dicen los aficionados"), ""),
}

# ---------------------------------------------------------------------- la grada: la ropa del equipo, la vuvuzela y las broncas
_G_AFI = tr("La ropa del equipo")
_G_VUV = tr("La vuvuzela")
_G_BRO = tr("Las broncas")
_NUM_GRADA = {
    "aficion_apoyo": (tr("Apoyo de más por cada prenda del Atlético que llevas a un partido"), _G_AFI, tr("Cada partido al que vas suma uno; esto, por prenda. Se nota la temporada siguiente."), 0, 10),
    "aficion_animo": (tr("Ánimo que da ir con los colores, una vez al día"), _G_AFI, "", 0, 100),
    "calle_cada_min": (tr("Minutos de juego, como poco, entre un comentario por la calle y otro"), _G_AFI, "", 1, 10000),
    "calle_pct": (tr("Probabilidad de que te digan algo por la calle cada vez, por ciento"), _G_AFI, "", 0, 100),
    "vuvuzela_precio": (tr("Precio de la vuvuzela"), _G_VUV, tr("En un servidor en línea sin liga, gratis."), 0, 10000),
    "vuvuzela_molestia": (tr("Molestia que da cada toque"), _G_VUV, "", 0.1, 100),
    "vuvuzela_baja": (tr("Molestia que se pasa con cada momento del partido"), _G_VUV, "", 0, 100),
    "vuvuzela_queja": (tr("Molestia con la que se quejan los de al lado"), _G_VUV, "", 0.1, 1000),
    "vuvuzela_aviso": (tr("Molestia con la que te avisa seguridad"), _G_VUV, "", 0.1, 1000),
    "vuvuzela_quitar": (tr("Molestia con la que te la quitan"), _G_VUV, "", 0.1, 1000),
    "vuvuzela_tolerante": (tr("Con la gente que aguanta más, por cuánto se multiplican esos límites"), _G_VUV, "", 0.05, 100),
    "vuvuzela_estricta": (tr("Con la gente que se queja enseguida, por cuánto se multiplican"), _G_VUV, "", 0.05, 100),
    "vuvuzela_animo": (tr("Ánimo que da tocarla en un gol del Atlético, una vez al día"), _G_VUV, "", 0, 100),
    "vuvuzela_afinidad": (tr("Afinidad que pierde quien va contigo si molestas"), _G_VUV, "", 0, 100),
    "lanzar_pillado_pct": (tr("Probabilidad de que seguridad te vea lanzar algo leve, por ciento"), _G_BRO, "", 0, 100),
    "grave_pillado_pct": (tr("Y lo que sube si es grave, por ciento"), _G_BRO, tr("Vale para lanzar y para los altercados."), 0, 100),
    "altercado_pillado_pct": (tr("Probabilidad de que te vean en un altercado leve, por ciento"), _G_BRO, "", 0, 100),
    "altercado_pelea_pct": (tr("Probabilidad de llevarte un golpe en un altercado, por ciento"), _G_BRO, "", 0, 100),
    "altercado_salud": (tr("Salud que quita ese golpe"), _G_BRO, "", 0, 100),
    "veto_dias": (tr("Días sin poder entrar al estadio, con consecuencias normales"), _G_BRO, "", 0, 365),
    "veto_dias_duras": (tr("Días sin poder entrar, con consecuencias duras"), _G_BRO, "", 0, 365),
    "multa_lanzar": (tr("Multa por lanzar algo al campo"), _G_BRO, tr("Con consecuencias normales, solo si es grave; con duras, siempre. En un servidor en línea no hay multa."), 0, 100000),
    "multa_altercado": (tr("Multa por un altercado"), _G_BRO, "", 0, 100000),
    "afinidad_bronca": (tr("Afinidad que pierde quien va contigo en una bronca"), _G_BRO, "", 0, 100),
    "animo_bronca": (tr("Ánimo que se pierde en una bronca"), _G_BRO, "", 0, 100),
}
_ENT_GRADA = ("aficion_animo", "calle_cada_min", "calle_pct", "vuvuzela_precio", "vuvuzela_animo", "vuvuzela_afinidad", "lanzar_pillado_pct", "grave_pillado_pct",
              "altercado_pillado_pct", "altercado_pelea_pct", "altercado_salud", "veto_dias", "veto_dias_duras", "multa_lanzar", "multa_altercado", "afinidad_bronca",
              "animo_bronca")
_FR_GRADA = {
    "objetos_lanzar": (tr("Lo que se puede lanzar al campo"), tr("cada uno con su gravedad delante, 1 leve o 2 grave, y un igual: 2=la botella de agua")),
    "altercados": (tr("Los altercados que se pueden montar"), tr("cada uno con su gravedad delante, 1 leve o 2 grave, y un igual. Hueco: {rival}")),
    "frases_aficion_grada": (tr("La grada te ve con los colores del Atlético"), ""), "frases_aficion_comp": (tr("Quien va contigo te ve con los colores"), "{n}"),
    "frases_aficion_charla": (tr("Los aficionados te ven con los colores"), ""), "frases_aficion_calle": (tr("Por la calle con los colores"), ""),
    "frases_aficion_calle_partido": (tr("Por la calle con los colores, el día de partido"), ""),
    "frases_vuvuzela_compra": (tr("Compras la vuvuzela"), ""), "frases_vuvuzela": (tr("Tocas la vuvuzela"), ""),
    "frases_vuvuzela_gol": (tr("Tocas la vuvuzela en un gol del Atlético"), ""), "frases_vuvuzela_queja": (tr("Se quejan los de al lado"), ""),
    "frases_vuvuzela_aviso": (tr("Te avisa seguridad"), ""), "frases_vuvuzela_quitada": (tr("Te quitan la vuvuzela"), ""),
    "frases_vuvuzela_comp": (tr("Quien va contigo se cansa de la vuvuzela"), "{n}"),
    "frases_lanzar_libre": (tr("Lanzas algo y nadie te ve"), "{objeto}"), "frases_altercado_libre": (tr("Un altercado que nadie ve"), "{que}"),
    "frases_altercado_pelea": (tr("Te llevas un golpe en el altercado"), ""), "frases_pillado": (tr("Seguridad te echa del estadio"), ""),
    "frases_veto": (tr("Te prohíben la entrada"), "{dias}"), "frases_multa": (tr("La multa"), "{euros}"),
    "frases_vetado": (tr("La taquilla no te deja entrar"), "{dia}"), "frases_bronca_comp": (tr("Quien va contigo, en una bronca"), "{n}"),
}

# ---------------------------------------------------------------------- la universidad
_G_HOR = tr("Horario y clases")
_G_EX = tr("Exámenes y beca")
_G_VIDA = tr("Vida de estudiante")
_G_TIT = tr("El título")
_NUM_UNI = {
    "abre": (tr("Hora a la que abre la universidad"), _G_HOR, "", 0, 23), "cierra": (tr("Hora a la que cierra"), _G_HOR, "", 1, 24),
    "clase_desde": (tr("Primera hora de clase"), _G_HOR, "", 0, 23), "clase_hasta": (tr("Última hora a la que empieza una clase"), _G_HOR, "", 0, 23),
    "clase_horas": (tr("Horas que dura una clase"), _G_HOR, "", 0.25, 8),
    "seg_corto": (tr("Segundos reales de un momento corto de la clase"), _G_HOR, tr("Con Intro se pasa antes."), 0.5, 60),
    "seg_medio": (tr("Segundos de un momento normal"), _G_HOR, "", 0.5, 60), "seg_largo": (tr("Segundos de un momento largo"), _G_HOR, "", 0.5, 120),
    "prep_apuntes": (tr("Preparación que da tomar apuntes"), _G_HOR, "", 0, 100), "prep_preguntar": (tr("Preparación que da preguntar"), _G_HOR, "", 0, 100),
    "prep_charlar": (tr("Preparación que da charlar con un compañero"), _G_HOR, "", 0, 100), "prep_dormir": (tr("Preparación que da dormirte"), _G_HOR, "", 0, 100),
    "prep_estudio": (tr("Preparación que da estudiar en la biblioteca"), _G_HOR, "", 0, 100),
    "prep_nota": (tr("Nota que suma cada punto de preparación"), _G_EX, "", 0, 10), "prep_max_nota": (tr("Nota que puede sumar la preparación, como mucho"), _G_EX, "", 0, 9),
    "nota_aprobado": (tr("Nota para aprobar"), _G_EX, "", 0, 10), "preguntas_examen": (tr("Preguntas de un examen"), _G_EX, "", 1, 20),
    "recuperar_dias": (tr("Días para volver a presentarse tras un suspenso"), _G_EX, "", 0, 60), "examen_horas": (tr("Horas que dura un examen"), _G_EX, "", 0.25, 6),
    "beca_media": (tr("Nota media para la beca"), _G_EX, "", 0, 10), "beca_prestigio": (tr("O prestigio para la beca"), _G_EX, "", 0, 100),
    "beca_renta": (tr("Y dinero, como mucho, para tenerla por prestigio"), _G_EX, "", 0, 10000000),
    "fiesta_dia": (tr("Día de la fiesta de la facultad"), _G_VIDA, tr("0 es lunes, 4 viernes y 6 domingo."), 0, 6), "fiesta_hora": (tr("Hora a la que empieza"), _G_VIDA, "", 0, 23),
    "fiesta_horas": (tr("Horas que dura"), _G_VIDA, "", 0.5, 12), "fiesta_animo": (tr("Ánimo que da"), _G_VIDA, "", 0, 100),
    "fiesta_sueno": (tr("Sueño que da, con la vida realista"), _G_VIDA, "", 0, 100), "clase_sueno": (tr("Sueño que da una clase, con la vida realista"), _G_VIDA, "", 0, 100),
    "amistad_charla": (tr("Amistad con un compañero al charlar en clase"), _G_VIDA, "", 0, 100), "amistad_fiesta": (tr("Amistad con tus compañeros en la fiesta"), _G_VIDA, "", 0, 100),
    "amistad_numero": (tr("Amistad con la que un compañero te da su número"), _G_VIDA, "", 0, 100),
    "titulo_prestigio": (tr("Prestigio que da graduarse"), _G_TIT, "", 0, 100), "titulo_animo": (tr("Ánimo que da graduarse"), _G_TIT, "", 0, 100),
    "graduacion_horas": (tr("Horas que dura la graduación"), _G_TIT, "", 0.25, 8),
    "plus_nomina": (tr("Nómina de más en el contrato fijo de tu grado, por ciento"), _G_TIT, "", 0, 500),
    "atajo_ascenso": (tr("Méritos menos para ascender en ese contrato"), _G_TIT, "", 0, 10),
    "abogado_descuento": (tr("Descuento en abogados con Derecho, por ciento"), _G_TIT, "", 0, 100),
}
_ENT_UNI = ("abre", "cierra", "clase_desde", "clase_hasta", "preguntas_examen", "recuperar_dias", "beca_renta", "fiesta_dia", "fiesta_hora", "atajo_ascenso")
_FR_UNI = {
    "lugares": (tr("Lugares que son la universidad"), tr("identificadores de lugar")), "frases_entrar": (tr("Al entrar"), "{lugar}"),
    "frases_cerrada": (tr("Está cerrada"), "{abre}"),
    "frases_fuera_horario": (tr("Ahora no hay clase (fuera de horario)"), "{desde}, {ultima} (la hora a la que empieza la última clase) y {acaba}"), "frases_clase_entra": (tr("Empieza la clase"), "{profesor} y {asignatura}"),
    "frases_clase_fin": (tr("Acaba la clase"), "{profesor}"), "frases_apuntes": (tr("Tomas apuntes"), ""), "frases_preguntar": (tr("Preguntas"), "{profesor}"),
    "frases_charlar": (tr("Charlas con un compañero"), "{companero}"), "frases_numero": (tr("Un compañero te da su número"), "{companero}"),
    "frases_dormir": (tr("Te duermes"), ""), "frases_examen_entra": (tr("Empieza el examen"), "{asignatura} y {profesor}"),
    "frases_examen_fin": (tr("Entregas el examen"), "{profesor}"), "frases_aprobado": (tr("Aprobado"), "{nota}, {asignatura} y {profesor}"),
    "frases_suspenso": (tr("Suspenso"), "{nota}, {profesor} y {dias}"), "frases_beca_si": (tr("Te dan la beca"), ""), "frases_beca_no": (tr("No te dan la beca"), "{media}"),
    "frases_beca_pierdes": (tr("Pierdes la beca"), ""), "frases_fiesta": (tr("La fiesta, momento a momento"), ""), "frases_fiesta_bailar": (tr("Bailas en la fiesta"), ""),
    "frases_fiesta_charlar": (tr("Charlas en la fiesta"), ""), "frases_graduacion": (tr("La graduación, momento a momento"), ""),
    "frases_titulo": (tr("Te gradúas"), "{nombre} y {abre}"), "frases_estudio": (tr("Estudias en la biblioteca"), "{asignatura}"),
    "nombres_companeros": (tr("Nombres de los compañeros de clase"), ""),
}

# ---------------------------------------------------------------------- la biblioteca
_G_BH = tr("Horario y préstamos")
_G_BL = tr("Leer y estudiar")
_G_BE = tr("Lo que se aprende")
_NUM_BIB = {
    "abre": (tr("Hora a la que abre la biblioteca"), _G_BH, "", 0, 23), "cierra": (tr("Hora a la que cierra"), _G_BH, "", 1, 24),
    "cierra_domingo": (tr("Cierra los domingos: 1 sí, 0 no"), _G_BH, "", 0, 1), "prestamo_dias": (tr("Días de un préstamo"), _G_BH, "", 1, 365),
    "prestamo_max": (tr("Libros en préstamo a la vez, como mucho"), _G_BH, "", 1, 50), "multa_dia": (tr("Multa por cada día de retraso"), _G_BH, "", 0, 1000),
    "multa_max": (tr("Multa máxima por un libro"), _G_BH, "", 0, 100000), "recordar_cada": (tr("Cada cuántos días te recuerdan un retraso"), _G_BH, tr("Con cero, nunca."), 0, 60),
    "capitulo_horas": (tr("Horas que pasan escuchando un capítulo"), _G_BL, "", 0.05, 8), "capitulo_animo": (tr("Ánimo que da un capítulo"), _G_BL, "", 0, 100),
    "animo_dia_max": (tr("Ánimo que dan los audiolibros, como mucho, al día"), _G_BL, "", 0, 100),
    "estudio_horas": (tr("Horas que pasan estudiando una lección"), _G_BL, "", 0.1, 8), "lecciones_dia": (tr("Lecciones que se pueden estudiar al día"), _G_BL, "", 1, 50),
    "repaso_pct": (tr("Lo que enseña repasar un libro ya terminado, por ciento"), _G_BL, "", 0, 100),
    "letras_segundo": (tr("Letras por segundo que lee el lector"), _G_BL, tr("Para calcular la pausa entre una parte y la siguiente."), 1, 100),
    "seg_min": (tr("Pausa mínima entre partes, en segundos"), _G_BL, "", 0.5, 60), "seg_max": (tr("Pausa máxima"), _G_BL, "", 1, 120),
    "mecanica_descuento": (tr("Descuento en el taller con la mecánica al cien, por ciento"), _G_BE, "", 0, 100),
    "auxilios_extra": (tr("Salud de más de un botiquín con primeros auxilios al cien"), _G_BE, "", 0, 200),
    "idiomas_plus": (tr("Paga de más en los trabajos con idiomas al cien, por ciento"), _G_BE, "", 0, 100),
    "xp_por_punto": (tr("Práctica que da cada punto de un libro de pesca o de conducción"), _G_BE, "", 0, 1000),
}
_ENT_BIB = ("abre", "cierra", "cierra_domingo", "prestamo_dias", "prestamo_max", "multa_dia", "multa_max", "recordar_cada", "lecciones_dia")
_FR_BIB = {
    "lugares": (tr("Lugares que son la biblioteca"), tr("identificadores de lugar")), "frases_entrar": (tr("Al entrar"), ""),
    "frases_cerrada": (tr("Está cerrada"), "{abre} y {cierra}"), "frases_carne": (tr("Te hacen el carné"), "{numero}, {max} y {dias}"),
    "frases_prestamo": (tr("Te llevas un libro"), "{titulo} y {dia}"), "frases_devolver": (tr("Devuelves un libro a tiempo"), "{titulo}"),
    "frases_devolver_tarde": (tr("Devuelves un libro tarde"), "{titulo}, {dias} y {euros}"), "frases_vence": (tr("Mañana vence un préstamo"), "{titulo}"),
    "frases_retraso": (tr("Llevas retraso"), "{titulo} y {dias}"), "frases_capitulo": (tr("Empieza un capítulo"), "{titulo}, {n}, {total}, {capitulo} y {lector}"),
    "frases_leccion": (tr("Empieza una lección"), "{titulo}, {n}, {total} y {capitulo}"), "frases_fin_capitulo": (tr("Acaba un capítulo"), "{n} y {titulo}"),
    "frases_fin_libro": (tr("Acaba un libro"), "{titulo}"), "frases_aprendes": (tr("Aprendes una lección"), "{saber} y {nivel}"),
}


def _campos_ajuste(aj, numeros, enteros, frases):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        campos.append(c(k, e, "entero" if k in enteros else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        e, huecos = frases[k]
        if k.startswith("frases_"):
            ayuda = (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip()
        else:
            ayuda = tr("Uno por línea.") + (" " + huecos[:1].upper() + huecos[1:] + "." if huecos else "")
        campos.append(c(k, e, "textos", ayuda, grupo=tr("Frases y listas")))
    return campos


TIPOS_LIBRO = [("audiolibro", tr("Audiolibro: una historia por capítulos, que sube el ánimo")), ("estudio", tr("Para aprender: lecciones que suben un saber"))]
SABERES = [(k, v) for k, v in biblioteca.SABERES.items()]

ESQUEMAS = {
    "ajuste_estadio": {"titulo": tr("El estadio y el Atlético Bravo: números y frases"),
                       "resumen": lambda d: tr('una jornada cada {get} días, a las {get2}').format(get=d.get("cada_dias", 3), get2=d.get("hora", 18)),
                       "campos": _campos_ajuste(estadio.AJ, _NUM_ESTADIO, _ENT_ESTADIO, _FR_ESTADIO)},
    "ajuste_grada": {"titulo": tr("La grada del estadio: la ropa del equipo, la vuvuzela y las broncas"),
                     "resumen": lambda d: tr('vuvuzela a {get} euros, {get2} días sin entrar si te echan').format(get=d.get("vuvuzela_precio", 8), get2=d.get("veto_dias", 7)),
                     "campos": _campos_ajuste(grada.AJ, _NUM_GRADA, _ENT_GRADA, _FR_GRADA)},
    "liga": {"titulo": tr("Liga del Atlético Bravo"), "resumen": lambda d: tr('{get}: {get2} equipos').format(get=d.get("nombre", "?"), get2=len(d.get("equipos") or [])), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre de la categoría"), req=True),
        c("nivel", tr("Nivel"), "entero", tr("De la más baja, 1, a la más alta. El Atlético empieza en la más baja."), minimo=1, maximo=50, defecto=1, req=True),
        c("ascienden", tr("Equipos que suben al acabar"), "entero", tr("En la más alta no sube nadie."), minimo=0, maximo=20, defecto=2),
        c("descienden", tr("Equipos que bajan"), "entero", tr("En la más baja no baja nadie."), minimo=0, maximo=20, defecto=2),
        c("precio", tr("Precio de la entrada"), "entero", minimo=0, maximo=10000, defecto=12),
        c("equipos", tr("Los rivales"), "lista", tr("Sin contar al Atlético Bravo. Juegan todos contra todos, ida y vuelta."), sub="equipo_liga", req=True)]},
    "equipo_liga": {"titulo": tr("Equipo rival"), "resumen": lambda d: tr('{get}, fuerza {get2}').format(get=d.get("nombre", "?"), get2=d.get("fuerza", 50)), "campos": [
        c("nombre", tr("Nombre"), req=True),
        c("fuerza", tr("Fuerza"), "decimal", tr("De 1 a 100. Decide los goles, junto con la del rival y jugar en casa."), minimo=1, maximo=100, defecto=50, req=True)]},
    "ajuste_universidad": {"titulo": tr("La universidad: números y frases"),
                           "resumen": lambda d: tr('clases de {get} a {get2}, aprobado con {get3}').format(get=d.get("clase_desde", 9), get2=d.get("clase_hasta", 19), get3=d.get("nota_aprobado", 5)),
                           "campos": _campos_ajuste(universidad.AJ, _NUM_UNI, _ENT_UNI, _FR_UNI)},
    "carrera_universidad": {"titulo": tr("Carrera de la universidad"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("No puede coincidir con el de un título de academia.")), c("nombre", tr("Nombre"), req=True),
        c("facultad", tr("Facultad")), c("desc", tr("De qué va"), "largo"), c("abre", tr("Lo que abre el título"), "largo", tr("Se dice al graduarse.")),
        c("precio", tr("Matrícula de cada asignatura"), "entero", minimo=0, maximo=1000000, defecto=300),
        c("clases", tr("Clases de cada asignatura antes del examen"), "entero", minimo=1, maximo=50, defecto=3),
        c("prestigio", tr("Prestigio que piden para matricularse"), "entero", minimo=0, maximo=100),
        c("equivale", tr("Títulos de academia a los que equivale"), "textos", tr("Sus identificadores, uno por línea: administracion, direccion, oficios, sanitario, transporte, hosteleria, comercio...")),
        c("empleos", tr("Contratos fijos donde sirve"), "textos", tr("Sus identificadores, uno por línea: hosteleria, comercio, industria, transporte, emergencias. Allí pagan más y se asciende antes.")),
        c("abogado", tr("Abarata los abogados"), "si_no", tr("Como Derecho.")),
        c("jornada_nombre", tr("Trabajo para titulados que abre"), ayuda=tr("Sale en la Oficina de empleo. Sin nombre, ninguno.")),
        c("jornada_paga", tr("Lo que paga ese trabajo"), "entero", minimo=0, maximo=100000),
        c("asignaturas", tr("Asignaturas, en orden"), "textos", tr("Una por línea."), req=True),
        c("profesores", tr("Profesores"), "textos", tr("Uno por línea, con su artículo: la profesora Ibáñez.")),
        c("lecciones", tr("Lo que explican en clase, en general"), "textos", tr("Una por línea. Se usan en las asignaturas que no tienen sus propios temas. Huecos: {profesor} y {asignatura}.")),
        c("temas", tr("Los temas de cada asignatura"), "lista", tr("Lo que se explica en clase de cada asignatura. En cada clase se cuentan unas cuantas (la opción Lecciones por clase), sin repetir hasta haberlas oído todas."),
          sub="tema_asignatura"),
        c("preguntas", tr("Preguntas de examen"), "lista", tr("En cada examen salen unas cuantas al azar."), sub="pregunta_examen")]},
    "tema_asignatura": {"titulo": tr("Temas de una asignatura"), "resumen": lambda d: tr("{a}: {n} lecciones").format(a=d.get("asignatura", "?"), n=len(d.get("lecciones") or [])), "campos": [
        c("asignatura", tr("Asignatura"), req=True, ayuda=tr("Su nombre, tal como está en la lista de asignaturas de la carrera.")),
        c("lecciones", tr("Lecciones"), "textos", tr("Una por línea: lo que explica el profesor. Huecos: {profesor} y {asignatura}."), req=True)]},
    "pregunta_examen": {"titulo": tr("Pregunta de examen"), "resumen": lambda d: str(d.get("pregunta", "?")), "campos": [
        c("pregunta", tr("Pregunta"), req=True), c("opciones", tr("Respuestas"), "textos", tr("Una por línea. Se dicen en otro orden en cada examen."), req=True),
        c("correcta", tr("Cuál es la buena"), "entero", tr("La primera es la 0, la segunda la 1..."), minimo=0, maximo=20, defecto=0)]},
    "ajuste_biblioteca": {"titulo": tr("La biblioteca: números y frases"),
                          "resumen": lambda d: tr('préstamos de {get} días, multa de {get2} al día').format(get=d.get("prestamo_dias", 14), get2=d.get("multa_dia", 1)),
                          "campos": _campos_ajuste(biblioteca.AJ, _NUM_BIB, _ENT_BIB, _FR_BIB)},
    "libro_biblioteca": {"titulo": tr("Libro de la biblioteca"), "resumen": lambda d: str(d.get("titulo", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("titulo", tr("Título"), req=True), c("autor", tr("Autor"), ayuda=tr("Inventado, o el tuyo: nunca copies obras con derechos.")),
        c("lector", tr("Quién lo lee"), ayuda=tr("Se dice al empezar cada capítulo de un audiolibro.")),
        c("tipo", tr("Tipo"), "opcion", ops=TIPOS_LIBRO, defecto="audiolibro", req=True), c("desc", tr("De qué va"), "largo"),
        c("saber", tr("Qué enseña"), "opcion", tr("Solo los libros para aprender."), ops=SABERES),
        c("puntos", tr("Lo que enseña cada lección"), "decimal", tr("Sobre cien, o en mano en la cocina. En pesca y conducción, práctica de la habilidad."), minimo=0, maximo=100, defecto=10),
        c("capitulos", tr("Capítulos o lecciones"), "lista", tr("Cada uno se escucha o se estudia de una vez."), sub="capitulo_libro", req=True)]},
    "capitulo_libro": {"titulo": tr("Capítulo o lección"), "resumen": lambda d: str(d.get("titulo", "?")), "campos": [
        c("titulo", tr("Título")), c("partes", tr("El texto, por partes"), "textos", tr("Una parte por línea: el lector las lee en orden, con una pausa entre una y otra."), req=True)]},
}
SECCIONES = [("vida_estadio", tr("El estadio y el Atlético Bravo: números y frases"), "ajuste_estadio"),
             ("grada_estadio", tr("La grada del estadio: la ropa del equipo, la vuvuzela y las broncas"), "ajuste_grada"), ("ligas", tr("Ligas del Atlético Bravo"), "liga"),
             ("vida_universidad", tr("La universidad: números y frases"), "ajuste_universidad"), ("carreras_universidad", tr("Carreras de la universidad"), "carrera_universidad"),
             ("vida_biblioteca", tr("La biblioteca: números y frases"), "ajuste_biblioteca"), ("libros_biblioteca", tr("Libros de la biblioteca"), "libro_biblioteca")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "congregaciones"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
