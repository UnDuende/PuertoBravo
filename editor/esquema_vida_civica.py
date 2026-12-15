"""Esquema del editor para la vida cívica (data/datos/vida_civica.json; juego/emergencias.py, juego/juicios_orales.py y
juego/informante.py): los rescates graves con sus escenarios y los avisos de los vecinos, los juicios orales con sus papeles
y sus casos, el informante del periódico con los corruptos a los que se investiga, y el trabajo de periodista con sus temas,
la gente a la que se entrevista, los enfoques y los medios."""
from juego.i18n import tr
from juego import emergencias, informante, juicios_orales, periodismo


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("Por ciento, de 0 a 100.")
_SEG = tr("En segundos de verdad.")

# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM_EMERGENCIAS = {
    "facil": (tr("Con rescates fáciles, por cuánto se multiplica el tiempo"), "", 1, 5),
    "dificil": (tr("Con rescates difíciles, por cuánto se multiplica el tiempo"), "", 0.1, 1),
    "aguante_1": (tr("Segundos que aguanta una persona leve"), tr("Si el escenario no dice otra cosa."), 5, 3600),
    "aguante_2": (tr("Segundos que aguanta una persona de gravedad media"), "", 5, 3600),
    "aguante_3": (tr("Segundos que aguanta una persona grave"), "", 5, 3600),
    "vol_1": (tr("Volumen de una persona leve"), tr("De 0 a 1."), 0, 1), "vol_2": (tr("Volumen de una persona de gravedad media"), "", 0, 1),
    "vol_3": (tr("Volumen de una persona grave"), "", 0, 1),
    "vol_fila": (tr("Lo que queda del volumen por cada fila de distancia"), tr("De 0 a 1."), 0.05, 1),
    "vol_lado": (tr("Lo que queda del volumen si está a un lado"), tr("De 0 a 1."), 0.05, 1),
    "cada_1": (tr("Segundos entre grito y grito de una persona leve"), "", 0.5, 60), "cada_2": (tr("Segundos entre queja y queja, gravedad media"), "", 0.5, 60),
    "cada_3": (tr("Segundos entre quejido y quejido de una persona grave"), "", 0.5, 60),
    "sacar_seg": (tr("Segundos para sacar a alguien de la entrada"), _SEG, 1, 120), "fondo_seg": (tr("Segundos de más por cada fila hacia el fondo"), _SEG, 0, 120),
    "cerrar_seg": (tr("Segundos para cerrar el gas"), _SEG, 1, 120), "cortar_seg": (tr("Segundos para cortar las chispas"), _SEG, 1, 120),
    "gas_dano": (tr("Salud que quita pasar por el gas"), "", 0, 100), "chispas_dano": (tr("Salud que quitan las chispas"), "", 0, 100),
    "colapso_dano": (tr("Salud que quita el derrumbe si te pilla dentro"), "", 0, 100), "explosion_dano": (tr("Salud que quita la explosión si estás cerca"), "", 0, 100),
    "crujido_max": (tr("Segundos entre crujidos al principio"), "", 1, 60), "crujido_min": (tr("Segundos entre crujidos al final"), "", 0.5, 60),
    "poco_pct": (tr("Tiempo que queda para avisar de que se cae"), _PCT, 1, 90),
    "prestigio_salvado": (tr("Prestigio por cada persona sacada"), "", 0, 100), "prestigio_grave": (tr("Prestigio de más por cada persona grave sacada"), "", 0, 100),
    "paga_salvado": (tr("Euros por cada persona sacada en una guardia"), "", 0, 100000), "animo_perdido": (tr("Ánimo que quita cada persona perdida"), "", 0, 100),
    "horas": (tr("Horas que pasan en una guardia"), "", 0, 24),
    "confianza_salvado": (tr("Confianza del barrio por cada persona sacada"), tr("De 0 a la confianza máxima."), 0, 1000),
    "confianza_saludo": (tr("Confianza para que te paren por la calle"), "", 0, 1000), "confianza_aviso": (tr("Confianza para que te avisen de cosas"), "", 0, 1000),
    "confianza_max": (tr("Confianza máxima de un barrio"), "", 1, 1000), "olvido_dia": (tr("Confianza que se olvida cada día"), "", 0, 100),
    "saludo_pct": (tr("Probabilidad de que te paren, cada rato que paseas por el barrio"), _PCT, 0, 100),
    "aviso_pct": (tr("Probabilidad cada noche de que un vecino te avise"), _PCT, 0, 100), "recuerdos_max": (tr("Personas perdidas que se recuerdan"), "", 1, 100),
}
_FRASES_EMERGENCIAS = {
    "frases_intro": (tr("Al entrar"), "{barrio}, {nombre}"), "frases_hoy": (tr("Si ya has hecho la guardia hoy"), ""),
    "frases_sin_escenarios": (tr("Sin escenarios en ese sitio"), ""), "frases_nadie": (tr("Espacio donde no hay nadie"), ""),
    "frases_ocupado": (tr("Si pulsas algo mientras sacas a alguien"), ""), "frases_empiezas_sacar": (tr("Al empezar a sacar a alguien"), "{quien}"),
    "frases_salvado": (tr("Al sacar a alguien, si el escenario no dice otra cosa"), "{quien}"), "frases_perdido": (tr("Al perder a alguien"), "{quien}"),
    "frases_empiezas_gas": (tr("Al empezar a cerrar el gas"), ""), "frases_gas_cerrado": (tr("Gas cerrado"), ""),
    "frases_empiezas_chispas": (tr("Al empezar a cortar las chispas"), ""), "frases_chispas_cortadas": (tr("Chispas cortadas"), ""),
    "frases_gas_dano": (tr("Al pasar por el gas"), ""), "frases_chispas_dano": (tr("Al pasar por las chispas"), ""),
    "frases_explosion": (tr("La explosión"), ""), "frases_poco": (tr("Cuando queda poco"), ""), "frases_colapso": (tr("Cuando todo se viene abajo"), ""),
    "frases_salida": (tr("Flecha abajo en la entrada"), ""), "frases_borde": (tr("Contra una pared"), ""),
    "frases_fin": (tr("Al salir"), "{salvados}, {total}"), "frases_fin_todos": (tr("Si has sacado a todos"), ""),
    "frases_fin_perdidos": (tr("Si has perdido a alguien"), "{lista}"), "frases_paga": (tr("Lo que te pagan"), "{euros}"),
    "frases_saludo": (tr("Un vecino te para por la calle"), "{barrio}"),
    "gravedad_1": (tr("Cómo se dice que suena una persona leve"), ""), "gravedad_2": (tr("Cómo suena una persona de gravedad media"), ""),
    "gravedad_3": (tr("Cómo suena una persona grave"), ""),
    "cerca_0": (tr("Distancia: en tu sitio"), ""), "cerca_1": (tr("Distancia: cerca"), ""), "cerca_2": (tr("Distancia: al fondo"), ""),
}
_NUM_JUICIOS = {
    "facil": (tr("Con juicios fáciles, por cuánto se multiplica lo que hace falta para convencer"), "", 0.1, 1),
    "dificil": (tr("Con juicios difíciles, por cuánto se multiplica"), "", 1, 5),
    "fallo_resta": (tr("Lo que resta señalar algo que no se contradice"), "", 0, 20), "fallos_max": (tr("Fallos hasta que la sala deja de escucharte"), "", 1, 20),
    "argumentos_max": (tr("Argumentos en los alegatos"), "", 1, 10), "sin_base": (tr("Lo que vale un argumento sin la contradicción que lo sostiene"), tr("Puede ser negativo."), -20, 20),
    "casos_dia": (tr("Casos que hay cada día para cada papel"), "", 1, 20), "horas": (tr("Horas que dura una vista"), "", 0, 24),
    "categoria_pct": (tr("Lo que sube la paga por cada nivel de abogado"), _PCT, 0, 100), "perder_pct": (tr("Lo que se cobra al perder"), _PCT, 0, 100),
    "prestigio_inocente": (tr("Prestigio por absolver a un inocente"), "", 0, 100), "prestigio_revision": (tr("Prestigio por ganar una revisión"), "", 0, 100),
    "prestigio_culpable": (tr("Prestigio por condenar a un culpable, de fiscal o de juez"), "", 0, 100),
    "prestigio_pena": (tr("Prestigio de más por acertar la pena, de juez"), "", 0, 100), "prestigio_error": (tr("Prestigio que quita condenar a un inocente o soltar a un culpable"), "", 0, 100),
    "animo_gana": (tr("Ánimo al sacar a un inocente"), "", 0, 100), "animo_peso": (tr("Ánimo que quita cada día de peso"), "", 0, 100),
    "peso_dias": (tr("Días que pesa condenar a un inocente"), "", 0, 365), "peso_revision_dias": (tr("Días que pesa perder una revisión"), "", 0, 365),
    "revision_peso": (tr("Peso de las revisiones entre los casos del día"), _PCT, 0, 100), "revision_extra": (tr("Lo que sube ese peso por cada revisión ganada"), _PCT, 0, 100),
    "revision_max": (tr("Peso máximo de las revisiones"), _PCT, 0, 100), "vistos_max": (tr("Casos recientes que no se repiten"), "", 0, 50),
}
_FRASES_JUICIOS = {
    "frases_entrada": (tr("Al entrar en la sala"), ""), "frases_rol_defensa": (tr("Si defiendes"), "{acusado}, {cargo}"),
    "frases_rol_fiscal": (tr("Si acusas"), "{acusado}, {cargo}"), "frases_rol_juez": (tr("Si juzgas"), "{acusado}, {cargo}"),
    "frases_revision": (tr("Si es una revisión"), "{acusado}, {anos}"), "frases_hoy": (tr("Si ya has trabajado hoy"), ""),
    "frases_sin_casos": (tr("Sin casos"), ""), "frases_requisito_titulo": (tr("Falta el título"), "{rol}, {lista}"),
    "frases_requisito_experiencia": (tr("Falta experiencia"), "{rol}, {n}, {tienes}"),
    "frases_contradiccion": (tr("Al señalar una contradicción que ayuda"), "{texto}"), "frases_contradiccion_otra": (tr("Al señalar una que ayuda a la otra parte"), "{texto}"),
    "frases_ya_dicha": (tr("Si ya estaba señalada"), ""), "frases_no_contradice": (tr("Si no se contradice"), ""),
    "frases_sin_fallos": (tr("Con demasiados fallos"), ""), "frases_mismo": (tr("Si eliges dos veces lo mismo"), ""),
    "frases_argumento_sin_base": (tr("Un argumento sin base"), ""), "frases_retirar": (tr("Al retirar la acusación"), ""),
    "frases_absuelto": (tr("La absolución"), "{acusado}"), "frases_condenado": (tr("La condena"), "{acusado}, {pena}"),
    "frases_justo": (tr("Si se ha hecho justicia"), ""), "frases_injusto_inocente": (tr("Si se condena a un inocente"), "{acusado}"),
    "frases_culpable_libre": (tr("Si tu cliente culpable sale libre"), ""), "frases_revision_gana": (tr("Al ganar una revisión"), "{acusado}, {anos}"),
    "frases_revision_pierde": (tr("Al perder una revisión"), "{acusado}"), "frases_peso": (tr("Cada día de peso"), "{quien}"),
    "frases_agradece": (tr("La llamada de las gracias, si el caso no dice otra"), "{acusado}"), "frases_paga": (tr("Lo que cobras"), "{euros}"),
    "frases_mas_revisiones": (tr("Cuando llegan más revisiones"), ""), "pena_leve": (tr("Cómo se dice una pena leve"), ""),
    "pena_media": (tr("Cómo se dice una pena media"), ""), "pena_grave": (tr("Cómo se dice una pena grave"), ""),
}
_NUM_INFORMANTE = {
    "prestigio_publicar": (tr("Prestigio por cada portada"), "", 0, 100), "prestigio_cae": (tr("Prestigio de más cuando cae un corrupto"), "", 0, 100),
    "buscar_pct": (tr("Probabilidad de encontrar algo en el archivo"), _PCT, 0, 100), "buscar_horas": (tr("Horas buscando en el archivo"), "", 0, 24),
    "oficio_pct": (tr("Probabilidad de una prueba tras una buena jornada"), _PCT, 0, 100),
    "represalia_pct": (tr("Probabilidad de represalia tras una portada"), _PCT, 0, 100), "represalia_animo": (tr("Ánimo que quita una represalia"), "", 0, 100),
    "calle_pct": (tr("Probabilidad de que te comenten algo por la calle, cada rato"), _PCT, 0, 100), "max_pruebas": (tr("Pruebas que puedes llevar encima"), "", 1, 100),
}
_FRASES_INFORMANTE = {
    "frases_conocer": (tr("Al conocer a tu contacto"), "{contacto}"), "frases_prueba": (tr("Al conseguir una prueba"), "{nombre}, {texto}, {contacto}"),
    "frases_entregar": (tr("Al entregar una prueba"), "{contacto}, {nombre}, {n}, {total}"), "frases_publicar": (tr("Cuando un expediente está listo"), "{contacto}"),
    "frases_sin_pruebas": (tr("Si no llevas pruebas"), "{contacto}"), "frases_publicado": (tr("El día que sale"), "{titular}"),
    "frases_reputacion": (tr("Cómo queda la reputación del corrupto"), "{nombre}, {rep}"), "frases_represalia": (tr("Una represalia, si el corrupto no tiene las suyas"), "{nombre}"),
    "frases_calle": (tr("Lo que te dicen por la calle"), "{nombre}"), "frases_buscar_nada": (tr("Si no encuentras nada"), ""),
    "frases_buscar_hoy": (tr("Si ya has buscado hoy"), ""), "frases_sin_corruptos": (tr("Si no queda nadie a quien investigar"), ""),
    "frases_llevas_muchas": (tr("Si llevas demasiadas"), ""), "frases_llamar": (tr("Al llamar a tu contacto"), "{contacto}, {estado}"),
}
_NUM_PERIODISMO = {
    "temas_dia": (tr("Temas que hay cada día"), "", 1, 20), "cronicas_dia": (tr("Crónicas que se pueden entregar cada día"), "", 1, 20),
    "radio_llegada": (tr("Metros del sitio del tema a los que ya estás allí"), "", 5, 300),
    "entrevista_minutos": (tr("Minutos que dura una entrevista"), "", 0, 240), "observar_minutos": (tr("Minutos que se tarda en fijarse en el sitio"), "", 0, 240),
    "escribir_minutos": (tr("Minutos que se tarda en escribir la crónica"), "", 0, 480), "obs_datos": (tr("Datos por fijarte en el sitio"), "", 0, 20),
    "tacto_datos": (tr("Con tacto: por cuánto se multiplican los datos"), "", 0.1, 5), "tacto_negarse": (tr("Con tacto: por cuánto se multiplica la gente que se cierra"), "", 0, 5),
    "directo_datos": (tr("Directo: por cuánto se multiplican los datos"), "", 0.1, 5), "directo_negarse": (tr("Directo: por cuánto se multiplica la gente que se cierra"), "", 0, 5),
    "anonimato_datos": (tr("Con anonimato: por cuánto se multiplican los datos"), "", 0.1, 5),
    "anonimato_negarse": (tr("Con anonimato: por cuánto se multiplica la gente que se cierra"), "", 0, 5),
    "calidad_por_dato": (tr("Calidad por cada dato"), "", 1, 100), "calidad_clase": (tr("Calidad de más si el enfoque le va al tema"), "", 0, 100),
    "calidad_categoria": (tr("Calidad de más por cada categoría"), "", 0, 100), "calidad_azar": (tr("Lo que la suerte sube o baja la calidad"), "", 0, 100),
    "nota_excelente": (tr("Calidad para una crónica excelente"), "", 1, 100), "nota_buena": (tr("Calidad para una crónica buena"), tr("Las buenas suben de categoría."), 1, 100),
    "nota_floja": (tr("Calidad para una crónica floja"), tr("Por debajo, mala."), 1, 100),
    "paga_min_pct": (tr("Lo que se cobra aunque la calidad sea cero"), _PCT, 0, 100), "categoria_pct": (tr("Lo que sube la paga por cada categoría"), _PCT, 0, 100),
    "categoria_cronicas": (tr("Crónicas buenas para subir de categoría"), "", 1, 100), "prestigio_buena": (tr("Prestigio por cada crónica buena"), "", 0, 100),
    "demanda_datos": (tr("Datos con los que ya no prospera una demanda"), "", 1, 100), "demanda_euros": (tr("Euros que cuesta perder una demanda"), "", 0, 100000),
    "demanda_gana": (tr("Calidad de la crónica para ganar la demanda"), "", 0, 100), "demanda_dias": (tr("Días hasta que se resuelve una demanda"), "", 1, 30),
    "presion_pct": (tr("Probabilidad de que te presionen al investigar algo turbio"), _PCT, 0, 100),
    "represalia_pct": (tr("Probabilidad de represalia tras una denuncia contra una banda"), _PCT, 0, 100),
    "represalia_salud": (tr("Salud que quita una represalia"), "", 0, 100), "represalia_animo": (tr("Ánimo que quita una represalia"), "", 0, 100),
    "sobre_euros": (tr("Euros del sobre para callar"), "", 0, 100000), "sobre_prestigio": (tr("Prestigio que quita aceptar el sobre"), "", 0, 100),
    "debil_dias": (tr("Días que queda tocado quien manda tras una buena denuncia"), "", 0, 30),
    "reconoce_pct": (tr("Probabilidad de que el testigo de tu propio delito te reconozca"), _PCT, 0, 100),
    "compartir_seguidores": (tr("Seguidores de más al compartir una crónica en la red"), "", 0, 1000),
}
_FRASES_PERIODISMO = {
    "frases_sin_titulo": (tr("Si pides trabajo sin el título"), "{jefa}, {grado}"), "frases_contratar": (tr("Al darte la mesa"), "{jefa}"),
    "frases_entrar": (tr("Al sentarte a tu mesa"), "{jefa}"), "frases_temas": (tr("Al ver los temas"), "{jefa}"), "frases_sin_temas": (tr("Si no hay temas"), ""),
    "frases_elegir": (tr("Al quedarte un tema"), "{tema}, {donde}"), "frases_llegar": (tr("Al llegar al sitio"), "{donde}"),
    "frases_lejos": (tr("Si no estás en el sitio"), "{donde}"), "frases_observar": (tr("Al fijarte en el sitio"), "{lo}"),
    "frases_negarse": (tr("Si no quieren hablar"), "{quien}"), "frases_entrevista": (tr("La entrevista"), "{quien}, {dice}"),
    "frases_ya_hablaste": (tr("Si ya has hablado con esa persona"), ""), "frases_reconoce": (tr("Si un testigo de tu delito te reconoce"), "{quien}"),
    "frases_sin_datos": (tr("Si no tienes nada que contar"), ""), "frases_escribir": (tr("Al escribir"), ""),
    "frases_cronica": (tr("La crónica entregada"), "{medio}, {titular}, {nota}, {euros}"), "frases_publicada": (tr("El día que sale"), "{titular}"),
    "frases_sube": (tr("Al subir de categoría"), "{jefa}, {categoria}"), "frases_hoy_basta": (tr("Si ya has entregado bastantes hoy"), ""),
    "frases_dejar": (tr("Al dejar un tema"), "{jefa}"), "frases_demanda": (tr("Al llegar una demanda"), "{quien}, {titular}"),
    "frases_demanda_gana": (tr("Si ganas la demanda"), "{quien}"), "frases_demanda_pierde": (tr("Si pierdes la demanda"), "{quien}, {euros}"),
    "frases_presion_banda": (tr("La presión de una banda"), "{tema}"), "frases_presion_politico": (tr("La presión de un político"), "{tema}"),
    "frases_presion_empresario": (tr("La presión de un empresario"), "{tema}"), "frases_sobre": (tr("Al aceptar el sobre"), "{euros}"),
    "frases_seguir": (tr("Al seguir adelante pese a la presión"), ""), "frases_represalia_banda": (tr("La represalia de una banda"), ""),
    "frases_represalia_otro": (tr("La represalia de otros"), "{quien}"), "frases_tocado": (tr("Cuando tu denuncia deja tocado a quien manda"), "{nombre}"),
    "frases_compartir": (tr("Lo que publicas en la red"), "{medio}, {titular}"), "frases_fuera_servidor": (tr("En un servidor"), ""),
    "tema_delito": (tr("Tema de un delito que alguien vio"), "{delito}, {barrio}, {desc}"), "tema_rescate": (tr("Tema de un rescate"), "{que}, {barrio}"),
    "tema_juicio": (tr("Tema de un juicio"), "{que}"), "tema_fiesta": (tr("Tema de unas fiestas"), "{barrio}"),
    "tema_catastrofe": (tr("Tema de una catástrofe"), "{cat}, {barrio}"), "tema_politica": (tr("Tema de la política"), "{que}"),
    "tema_alcalde": (tr("Tema de quien manda"), "{alcalde}"), "tema_deportes": (tr("Tema del fútbol"), "{que}"),
    "observar": (tr("Lo que apuntas al fijarte en el sitio"), ""),
}
_LISTAS = {
    "contacto": (tr("Nombre de tu contacto en la redacción"), tr("Uno por línea; se elige uno al azar cada vez: mejor solo uno.")),
    "lugares": (tr("Identificadores de los sitios"), tr("Uno por línea: los lugares donde se hace esto.")),
    "lugares_buscar": (tr("Sitios donde se buscan pruebas"), tr("Identificadores de lugares, uno por línea.")),
    "oficios": (tr("Oficios que pueden dar pruebas"), tr("Identificadores de los oficios que se juegan, uno por línea.")),
    "jefa": (tr("Nombre de quien te da los temas en la redacción"), tr("Uno por línea; se elige uno al azar cada vez: mejor solo uno.")),
    "grados": (tr("Títulos que valen para trabajar de periodista"), tr("Identificadores de títulos o carreras, uno por línea.")),
    "categorias": (tr("Las categorías, de la primera a la última"), tr("Una por línea. [o|a] cambia con tu protagonista.")),
}


def _campos(aj, numeros, frases):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = numeros[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer() and k not in ("facil", "dificil")
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"),
                        defecto=int(serie) if entero else serie))
    for k in aj._l:
        if k in _LISTAS:
            e, ayuda = _LISTAS[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Sitios y nombres")))
            continue
        e, huecos = frases[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


_LADO = [(-1, tr("A la izquierda")), (0, tr("En el centro")), (1, tr("A la derecha"))]
_FONDO = [(0, tr("En la entrada")), (1, tr("A media altura")), (2, tr("Al fondo"))]
_GRAVEDAD = [(1, tr("Leve: grita fuerte")), (2, tr("Media: se queja")), (3, tr("Grave: casi no se oye"))]

ESQUEMAS = {
    "ajuste_emergencias": {"titulo": tr("Rescates graves: números y frases"), "campos": _campos(emergencias.AJ, _NUM_EMERGENCIAS, _FRASES_EMERGENCIAS)},
    "victima_rescate": {"titulo": tr("Persona atrapada"), "resumen": lambda d: d.get("quien", "?"), "campos": [
        c("quien", tr("Quién es"), req=True, ayuda=tr("Como se dice: «una mujer mayor con la pierna atrapada».")),
        c("lado", tr("Lado"), "opcion", ops=_LADO, defecto=0), c("fondo", tr("Profundidad"), "opcion", ops=_FONDO, defecto=0),
        c("gravedad", tr("Gravedad"), "opcion", tr("Cuanto más grave, menos se oye y menos aguanta."), ops=_GRAVEDAD, defecto=1),
        c("sonido", tr("Cómo suena"), "ref", tr("Un grito, un llanto, un quejido, una tos..."), ref="sonido"),
        c("aguante", tr("Segundos que aguanta"), "entero", tr("Vacío: lo de su gravedad."), minimo=0, maximo=3600),
        c("al_sacar", tr("Al sacarla"), "largo")]},
    "peligro_rescate": {"titulo": tr("Peligro del rescate"), "resumen": lambda d: d.get("tipo", "?"), "campos": [
        c("tipo", tr("Qué es"), "opcion", ops=[("gas", tr("Una fuga de gas: se cierra")), ("chispas", tr("Chispas: se cortan"))], req=True, defecto="gas"),
        c("lado", tr("Lado"), "opcion", ops=_LADO, defecto=0), c("fondo", tr("Profundidad"), "opcion", ops=_FONDO, defecto=1),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
        c("texto", tr("Al pasar por él"), "largo"), c("al_quitar", tr("Al cerrarlo o cortarlo"), "largo")]},
    "emergencia": {"titulo": tr("Escenario de rescate"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice: «el derrumbe de un bloque de viviendas».")),
        c("clase", tr("Clase"), "opcion", ops=[(k, k) for k in emergencias.CLASES], defecto="derrumbe"),
        c("catastrofe", tr("Es del rescate de una catástrofe"), "si_no", tr("Sí: sale al ayudar en el rescate tras una catástrofe, no en las guardias."), defecto=False),
        c("lugares", tr("Lugares de la guardia"), "textos", tr("Identificadores de lugares, uno por línea.")),
        c("tipos", tr("Clases de sitio de la guardia"), "textos", tr("hospital, comisaria..., uno por línea.")),
        c("peso", tr("Cuánto sale"), "entero", minimo=0, maximo=1000, defecto=10),
        c("intro", tr("Lo que se cuenta al entrar"), "largo"),
        c("aviso", tr("Sonido del aviso"), "ref", ref="sonido"), c("fondo_son", tr("Sonido de fondo"), "ref", ref="sonido"),
        c("crujido", tr("Sonido de lo que cruje"), "ref", ref="sonido"), c("colapso", tr("Sonido del final"), "ref", ref="sonido"),
        c("segundos", tr("Segundos hasta que todo se viene abajo"), "entero", minimo=20, maximo=3600, defecto=80),
        c("explota", tr("Segundos hasta que el gas explota con las chispas"), "entero", tr("Cero: no explota."), minimo=0, maximo=3600),
        c("frase_poco", tr("Cuando queda poco"), "largo"), c("frase_colapso", tr("Al venirse abajo"), "largo"), c("frase_explosion", tr("La explosión"), "largo"),
        c("victimas", tr("Personas atrapadas"), "lista", sub="victima_rescate"), c("peligros", tr("Peligros"), "lista", sub="peligro_rescate")]},
    "aviso_vecino": {"titulo": tr("Aviso de un vecino"), "resumen": lambda d: (d.get("texto") or "?")[:70], "campos": [
        c("id", tr("Identificador"), req=True), c("texto", tr("Lo que te dicen"), "largo", tr("Hueco: {barrio}."), req=True),
        c("efecto", tr("Lo que trae"), "opcion", ops=[("prueba", tr("Una prueba para la redacción")), ("animo", tr("Ánimo")), ("dinero", tr("Dinero")), ("nada", tr("Solo el aviso"))], defecto="nada"),
        c("valor", tr("Cuánto"), "entero", tr("El ánimo o los euros."), minimo=0, maximo=100000)]},
    "ajuste_juicios_orales": {"titulo": tr("Juicios orales: números y frases"), "campos": _campos(juicios_orales.AJ, _NUM_JUICIOS, _FRASES_JUICIOS)},
    "rol_juicio": {"titulo": tr("Papel en un juicio"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
        c("id", tr("Papel"), "opcion", ops=[("defensa", tr("Defensa")), ("fiscal", tr("Fiscal")), ("juez", tr("Juez"))], req=True, defecto="defensa"),
        c("nombre", tr("Nombre"), req=True), c("nombre_f", tr("Nombre en femenino")), c("desc", tr("Lo que es, para la ayuda de F1"), "largo"),
        c("requisito_titulos", tr("Títulos que valen"), "textos", tr("Identificadores de títulos, uno por línea; vale cualquiera.")),
        c("experiencia", tr("Experiencia que hace falta"), "entero", tr("Juicios ganados y jornadas bien hechas de abogado."), minimo=0, maximo=1000),
        c("paga", tr("Paga por vista"), "entero", minimo=0, maximo=100000, defecto=150)]},
    "declaracion_juicio": {"titulo": tr("Declaración"), "resumen": lambda d: d.get("quien", "?"), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Para las contradicciones.")), c("quien", tr("Quién declara"), req=True),
        c("texto", tr("Lo que dice"), "largo", req=True), c("sonido", tr("Sonido"), "ref", ref="sonido")]},
    "prueba_juicio": {"titulo": tr("Prueba del juicio"), "resumen": lambda d: d.get("nombre", "?"), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("texto", tr("Lo que dice"), "largo", req=True)]},
    "contradiccion_juicio": {"titulo": tr("Contradicción"), "resumen": lambda d: f"{d.get('a', '?')} / {d.get('b', '?')}", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Los argumentos que se apoyan en ella lo usan.")),
        c("a", tr("Una declaración o prueba"), req=True), c("b", tr("La otra"), req=True),
        c("texto", tr("Lo que se dice al señalarla"), "largo"),
        c("favorece", tr("A quién ayuda"), "opcion", ops=[("defensa", tr("A la defensa")), ("acusacion", tr("A la acusación"))], defecto="defensa"),
        c("puntos", tr("Cuánto convence"), "entero", minimo=0, maximo=20, defecto=2),
        c("prueba", tr("Da una prueba contra el corrupto del caso"), "si_no", defecto=False)]},
    "argumento_juicio": {"titulo": tr("Argumento"), "resumen": lambda d: f"{d.get('rol', '?')}: {(d.get('texto') or '?')[:60]}", "campos": [
        c("rol", tr("Para"), "opcion", ops=[("defensa", tr("La defensa")), ("fiscal", tr("La fiscalía"))], req=True, defecto="defensa"),
        c("texto", tr("Lo que dices"), req=True), c("puntos", tr("Cuánto convence"), "entero", tr("Puede ser negativo."), minimo=-20, maximo=20),
        c("requiere", tr("Contradicción en la que se apoya"), ayuda=tr("Su identificador. Sin ella encontrada, no convence.")),
        c("r", tr("Cómo reacciona la sala"), "largo")]},
    "juicio_oral": {"titulo": tr("Caso de un juicio oral"), "resumen": lambda d: d.get("titulo", d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("titulo", tr("Título"), req=True),
        c("acusado", tr("Acusado o acusada"), req=True, ayuda=tr("Nombre y oficio.")), c("cargo", tr("De qué se le acusa"), req=True),
        c("resumen", tr("El caso"), "largo"),
        c("culpable", tr("Lo hizo de verdad"), "si_no", defecto=False),
        c("pena_justa", tr("La pena justa, si lo hizo"), "opcion", ops=[(k, k) for k in juicios_orales.PENAS], defecto="media"),
        c("dificultad", tr("Lo que cuesta convencer"), "entero", minimo=1, maximo=20, defecto=3),
        c("roles", tr("Papeles"), "textos", tr("defensa, fiscal, juez; uno por línea. Vacío: los tres.")),
        c("revision", tr("Es una revisión de un preso inocente"), "si_no", tr("Solo para la defensa, sin cobrar."), defecto=False),
        c("anos", tr("Años que lleva preso"), "entero", minimo=0, maximo=60),
        c("agradece", tr("Su llamada de agradecimiento"), "largo"),
        c("corrupto", tr("Corrupto que hay detrás"), ayuda=tr("El identificador de uno de «La vida cívica: los corruptos».")),
        c("declaraciones", tr("Declaraciones"), "lista", sub="declaracion_juicio"), c("pruebas", tr("Pruebas"), "lista", sub="prueba_juicio"),
        c("contradicciones", tr("Contradicciones"), "lista", sub="contradiccion_juicio"), c("argumentos", tr("Argumentos"), "lista", sub="argumento_juicio"),
        c("fin_absuelto", tr("Si sale absuelto"), "largo"), c("fin_condenado", tr("Si se le condena"), "largo")]},
    "ajuste_informante": {"titulo": tr("Informante del periódico: números y frases"), "campos": _campos(informante.AJ, _NUM_INFORMANTE, _FRASES_INFORMANTE)},
    "prueba_corrupto": {"titulo": tr("Prueba contra un corrupto"), "resumen": lambda d: (d.get("texto") or "?")[:70], "campos": [
        c("texto", tr("Lo que es"), "largo", req=True),
        c("fuente", tr("De dónde sale"), "opcion", ops=[("cualquiera", tr("De cualquier sitio")), ("vecinos", tr("De los vecinos que confían en ti")),
                                                        ("juicio", tr("De un juicio")), ("oficio", tr("De una jornada de oficio")), ("buscar", tr("Buscando en el archivo"))],
          defecto="cualquiera")]},
    "corrupto_prensa": {"titulo": tr("Corrupto"), "resumen": lambda d: f"{d.get('nombre', '?')}, {d.get('cargo', '')}", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("cargo", tr("Cargo"), req=True),
        c("genero", tr("Género"), "opcion", ops=[("h", tr("Hombre")), ("m", tr("Mujer"))], defecto="h"),
        c("reputacion", tr("Reputación al empezar"), "entero", minimo=1, maximo=1000, defecto=100),
        c("baja", tr("Lo que baja con cada portada"), "entero", minimo=1, maximo=1000, defecto=35),
        c("pruebas_publicar", tr("Pruebas para cada portada"), "entero", minimo=1, maximo=20, defecto=2),
        c("pruebas", tr("Pruebas, en orden"), "lista", sub="prueba_corrupto"),
        c("titulares", tr("Titulares, en orden"), "textos", tr("Uno por portada. Hueco: {nombre}.")),
        c("cae", tr("Cuando cae"), "largo"), c("represalias", tr("Sus represalias"), "textos", tr("Una por línea."))]},
    "ajuste_periodismo": {"titulo": tr("Trabajar de periodista: números y frases"), "campos": _campos(periodismo.AJ, _NUM_PERIODISMO, _FRASES_PERIODISMO)},
    "tema_prensa": {"titulo": tr("Tema de la ciudad para la prensa"), "resumen": lambda d: (d.get("titulo") or d.get("id", "?"))[:70], "campos": [
        c("id", tr("Identificador"), req=True),
        c("titulo", tr("De qué va"), "largo", tr("Huecos: {barrio}, {banda}, {alcalde}, {ciudad}."), req=True),
        c("clase", tr("Sección"), "opcion", ops=[(k, k) for k in periodismo.CLASES], defecto="sociedad"),
        c("lugares", tr("Lugares donde pasa"), "textos", tr("Identificadores de lugares, uno por línea. Vacío: un sitio cualquiera de la localidad.")),
        c("turbio", tr("Es una investigación turbia"), "si_no", tr("Sí: puede traer presiones y represalias."), defecto=False),
        c("quien", tr("Quién puede presionar"), "opcion", ops=[("", tr("Nadie")), ("banda", tr("Una banda")), ("politico", tr("Un político")),
                                                              ("empresario", tr("Un empresario"))], defecto=""),
        c("peso", tr("Cuánto sale"), "entero", minimo=0, maximo=1000, defecto=10)]},
    "fuente_prensa": {"titulo": tr("Persona a la que se entrevista"), "resumen": lambda d: d.get("quien", d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("quien", tr("Quién es, en masculino"), req=True, ayuda=tr("Como se dice: «un vecino de toda la vida».")),
        c("quien_f", tr("Quién es, en femenino"), ayuda=tr("Vacío: siempre en masculino.")),
        c("clases", tr("Secciones en las que sale"), "textos", tr("sucesos, politica, deportes, sociedad, catastrofe, investigacion; una por línea. Vacío: en todas.")),
        c("desc", tr("Lo que se sabe de esta persona, para la ayuda de F1"), "largo"),
        c("frases", tr("Lo que dice"), "textos", tr("Una por línea; se dice una al azar. Huecos: {barrio}, {tema}, {donde}.")),
        c("datos", tr("Datos que da si habla"), "decimal", minimo=0, maximo=50, defecto=2),
        c("negarse", tr("Probabilidad de que no quiera hablar"), "entero", _PCT, minimo=0, maximo=100, defecto=20),
        c("oficial", tr("Es una fuente oficial"), "si_no", tr("Sí: un agente, un portavoz... Nunca reconoce a nadie."), defecto=False)]},
    "enfoque_prensa": {"titulo": tr("Enfoque de una crónica"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Lo que es, para la ayuda de F1"), "largo"),
        c("clases", tr("Secciones a las que les va bien"), "textos", tr("Una por línea: suben la calidad.")),
        c("calidad", tr("Por cuánto se multiplica la calidad"), "decimal", minimo=0.1, maximo=5, defecto=1),
        c("paga", tr("Por cuánto se multiplica la paga"), "decimal", minimo=0.1, maximo=5, defecto=1),
        c("prestigio", tr("Prestigio que da, con una crónica perfecta"), "decimal", tr("Puede ser negativo."), minimo=-20, maximo=20),
        c("fama", tr("Fama que da"), "decimal", tr("Puede ser negativo."), minimo=-20, maximo=20),
        c("demanda", tr("Probabilidad de demanda sin datos"), "entero", _PCT, minimo=0, maximo=100),
        c("minimo_datos", tr("Datos que hacen falta para que no se caiga"), "decimal", minimo=0, maximo=100),
        c("denuncia", tr("Es una denuncia"), "si_no", tr("Sí: toca a quien manda, y trae represalias y demandas."), defecto=False),
        c("titulares", tr("Titulares"), "textos", tr("Uno por línea. Hueco: {tema}.")),
        c("medios_bien", tr("Medios que lo pagan mejor"), "textos", tr("Identificadores de medios, uno por línea."))]},
    "medio_prensa": {"titulo": tr("Medio de comunicación"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Lo que es"), "largo"),
        c("lugares", tr("Su redacción"), "textos", tr("Identificadores de lugares, uno por línea.")),
        c("tipos", tr("Clases de sitio que son su redacción"), "textos", tr("periodico..., uno por línea.")),
        c("a_distancia", tr("Compra crónicas a distancia, desde el móvil"), "si_no", defecto=False),
        c("paga", tr("Paga de base por crónica"), "entero", minimo=0, maximo=100000, defecto=100)]},
}
SECCIONES = [("ajuste_emergencias", tr("La vida cívica: rescates graves, números y frases"), "ajuste_emergencias"),
             ("emergencias", tr("La vida cívica: escenarios de rescate"), "emergencia"),
             ("avisos_vecinos", tr("La vida cívica: avisos de los vecinos"), "aviso_vecino"),
             ("ajuste_juicios_orales", tr("La vida cívica: juicios orales, números y frases"), "ajuste_juicios_orales"),
             ("roles_juicio", tr("La vida cívica: papeles en un juicio"), "rol_juicio"),
             ("juicios_orales", tr("La vida cívica: casos de juicios orales"), "juicio_oral"),
             ("ajuste_informante", tr("La vida cívica: informante, números y frases"), "ajuste_informante"),
             ("corruptos_prensa", tr("La vida cívica: los corruptos"), "corrupto_prensa"),
             ("ajuste_periodismo", tr("La vida cívica: trabajar de periodista, números y frases"), "ajuste_periodismo"),
             ("temas_prensa", tr("La vida cívica: temas de la ciudad para la prensa"), "tema_prensa"),
             ("fuentes_prensa", tr("La vida cívica: gente a la que se entrevista"), "fuente_prensa"),
             ("enfoques_prensa", tr("La vida cívica: enfoques de las crónicas"), "enfoque_prensa"),
             ("medios_prensa", tr("La vida cívica: medios de comunicación"), "medio_prensa")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "marli_escenas"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
