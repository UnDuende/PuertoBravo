"""Esquema del editor para las noches con alguien, contenido para adultos (issue 53): los tipos de noche, la tienda íntima,
las fantasías, los ambientes y los números y frases de los gustos de cada persona (data/datos/noches.json)."""
from juego.i18n import tr


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


SITIOS = [("casa", tr("En una casa tuya")), ("hotel", tr("En un hotel")), ("barco", tr("En tu barco")), ("playa", tr("En la playa, de noche"))]

_CON_N = tr("Una por línea, con {n}, el nombre de la otra persona.")

# clave: (etiqueta, pestaña, ayuda, mínimo, máximo, de serie)
_NUMEROS = {
    "afinidad_noche": (tr("Afinidad que da una noche juntos"), tr("Noches"), "", 0, 50, 5),
    "afinidad_preferida": (tr("Afinidad si es su tipo de noche preferido"), tr("Noches"), tr("En lugar de la de arriba."), 0, 50, 9),
    "articulo_animo": (tr("Ánimo de más con lo comprado para ese tipo de noche"), tr("Noches"), tr("Las velas en una romántica, el aceite en una tranquila..."), 0, 50, 6),
    "articulo_afinidad": (tr("Y afinidad de más"), tr("Noches"), "", 0, 50, 4),
    "ambiente_pct": (tr("Por ciento de noches con ambiente, si alguno encaja"), tr("Noches"), tr("Con cero, nunca hay ambiente."), 0, 100, 85),
    "minutos_ir_juntos": (tr("Minutos de juego que te acompaña de camino al sitio de la noche"), tr("Noches"),
                          tr("Si no estáis en la puerta, vais juntos: pasado este rato, se despide."), 30, 1440, 240),
    "hora_manana": (tr("Hora hasta la que dura una noche, como poco"), tr("Noches"), tr("De 1 a 23. De serie, las 8: aunque el tipo de noche dure menos."), 1, 23, 8),
    "hora_tarde": (tr("Desde qué hora del día se duerme hasta la mañana"), tr("Noches"), tr("De 1 a 23. Antes de esta hora pasan solo las horas de su tipo de noche."), 1, 23, 16),
    "afinidad_encanta": (tr("Afinidad si la fantasía le encanta"), tr("Fantasías"), "", 0, 50, 8),
    "animo_encanta": (tr("Y ánimo de más"), tr("Fantasías"), "", 0, 50, 8),
    "afinidad_curiosidad": (tr("Afinidad si le daba curiosidad y le ha gustado"), tr("Fantasías"), tr("Desde entonces, le encanta."), 0, 50, 4),
    "animo_curiosidad": (tr("Y ánimo de más"), tr("Fantasías"), "", 0, 50, 4),
    "curiosidad_gusta_pct": (tr("Por ciento de veces que lo que le da curiosidad le acaba gustando"), tr("Fantasías"), tr("Si no, pide parar a mitad, y desde entonces no lo quiere."), 0, 100, 60),
    "afinidad_no_gusto": (tr("Afinidad que se pierde si no le ha gustado"), tr("Fantasías"), "", 0, 50, 3),
    "afinidad_parar_preguntando": (tr("Afinidad que se recupera si al parar le preguntas cómo está"), tr("Fantasías"), "", 0, 50, 2),
    "afinidad_respeto": (tr("Afinidad por preguntar antes y respetar un no"), tr("Fantasías"), tr("Si se lo propones sin preguntar y dice que no, no suma nada."), 0, 50, 2),
    "afinidad_deseo_cumplido": (tr("Afinidad de más si le propones lo que te contó que le gustaría"), tr("Fantasías"), "", 0, 50, 4),
    "propone_pct": (tr("Por ciento de días en que es tu pareja quien propone"), tr("Fantasías"), tr("Algo que le encanta, o que le da curiosidad y ya te contó. Con cero, nunca."), 0, 100, 25),
    "propone_afinidad": (tr("Afinidad que hace falta para que lo proponga quien aún no es tu pareja"), tr("Fantasías"), "", 0, 100, 55),
    "preguntar_afinidad": (tr("Afinidad que hace falta para preguntarle qué le gustaría probar"), tr("Gustos"), tr("A tu pareja se le puede preguntar siempre."), 0, 100, 45),
    "afinidad_deseo": (tr("Afinidad que da que te cuente lo que le gustaría probar"), tr("Gustos"), "", 0, 50, 1),
    "peso_encanta": (tr("Sin gustos en su ficha: cuánto pesa que le encante"), tr("Gustos"), tr("Para quien no los tiene, se sortean con estos pesos para cada partida."), 0, 100, 25),
    "peso_curiosidad": (tr("Que le dé curiosidad"), tr("Gustos"), "", 0, 100, 45),
    "peso_no": (tr("Que no lo quiera"), tr("Gustos"), "", 0, 100, 30),
    "contacto_encanta": (tr("Gente de la calle con tu número: cuántas fantasías le encantan"), tr("Gustos"), tr("Se sortean al daros el número."), 0, 20, 2),
    "contacto_curiosidad": (tr("Cuántas le dan curiosidad"), tr("Gustos"), "", 0, 20, 3),
    "contacto_no": (tr("Cuántas no quiere"), tr("Gustos"), "", 0, 20, 2),
}
_FRASES = {
    "frases_ir_juntos": (tr("No estáis en la puerta del sitio: id juntos"), tr("Una por línea, con {n} y {donde}.")),
    "frases_manana": (tr("Por la mañana, cada uno a lo suyo"), tr("Una por línea.")),
    "frases_llegais_noche": (tr("Llegáis juntos al sitio de la noche"), tr("Una por línea, con {n} y {donde}.")),
    "frases_pregunta": (tr("Le preguntas antes"), tr("Una por línea, con {n} y {f}, la fantasía.")),
    "frases_si_encanta": (tr("Dice que sí: le encanta"), _CON_N),
    "frases_si_curiosidad": (tr("Dice que sí: le da curiosidad"), _CON_N),
    "frases_no": (tr("Dice que no, tras preguntarle"), _CON_N),
    "frases_no_respetado": (tr("Respetas su no"), _CON_N),
    "frases_no_directo": (tr("Dice que no, sin habérselo preguntado"), _CON_N),
    "frases_encanta_despues": (tr("Después de una fantasía que le encanta"), _CON_N),
    "frases_gusta_despues": (tr("Después de una que le ha gustado probar"), _CON_N),
    "frases_para": (tr("Pide parar a mitad"), _CON_N),
    "frases_parar_preguntando": (tr("Paras y le preguntas cómo está"), _CON_N),
    "frases_parar_callando": (tr("Paras sin decir nada"), _CON_N),
    "frases_deseo_limite": (tr("Te cuenta algo que no quiere"), tr("Una por línea, con {n} y {f}.")),
    "frases_deseo_nada": (tr("Ya te lo ha contado todo"), _CON_N),
    "frases_propone_pareja": (tr("Es tu pareja quien propone"), tr("Una por línea, con {n} y {f}.")),
    "frases_propone_no": (tr("Le dices que hoy no"), _CON_N),
    "frases_falta_articulo": (tr("Falta lo que hace falta de la tienda"), tr("Una por línea, con {a}: lo que falta.")),
}

ESQUEMAS = {
    "tipo_noche": {"titulo": tr("Tipo de noche, contenido para adultos"),
                   "resumen": lambda d: tr('{get}: {len} frases').format(get=(d.get('nombre', '?')), len=(len(d.get('frases') or []))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El juego trae romantico, apasionado, jugueton y tranquilo. Con uno de esos, el tuyo lo sustituye; con otro, es un tipo nuevo.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice en el menú de la noche: Una noche romántica.")),
        c("animo", tr("Ánimo que da"), "entero", minimo=0, maximo=100, defecto=20),
        c("horas", tr("Horas que pasan"), "decimal", minimo=0.5, maximo=24, defecto=8),
        c("articulo", tr("Lo de la tienda íntima que la mejora"), "ref", tr("Si lo llevas, se gasta y se nota: más ánimo y más afinidad."), ref="articulo_intimo"),
        c("aventura", tr("Puede salir en una aventura con alguien de la calle"), "si_no"),
        c("frases", tr("Lo que se cuenta"), "textos", tr("Una por línea, con {n} si quieres el nombre. Salen en rueda: no se repiten hasta haber salido todas."))]},
    "articulo_intimo": {"titulo": tr("Artículo de la tienda íntima, contenido para adultos"),
                        "resumen": lambda d: tr('{get}: {get2} euros').format(get=(d.get('nombre', '?')), get2=(d.get('precio', 0))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("preservativos son los que protegen; los demás los usan los tipos de noche, las fantasías y los ambientes por su identificador.")),
        c("nombre", tr("Nombre"), req=True), c("precio", tr("Precio"), "entero", req=True, minimo=0, maximo=100000, defecto=20),
        c("unidades", tr("Unidades que trae"), "entero", tr("Vacío, una."), minimo=1, maximo=100),
        c("afinidad", tr("Afinidad como regalo"), "entero", minimo=0, maximo=50),
        c("duradero", tr("No se gasta"), "si_no", tr("Como la venda o las esposas: se compra una vez y vale para siempre.")),
        c("frase_noche", tr("Lo que se cuenta cuando mejora una noche"), "largo"),
        c("desc", tr("Descripción"), "largo")]},
    "fantasia": {"titulo": tr("Fantasía para una noche, contenido para adultos"),
                 "resumen": lambda d: f"{d.get('nombre', '?')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como sale en la lista: Juegos con los pies.")),
        c("propuesta", tr("Cómo se dice dentro de una frase"), req=True, ayuda=tr("En minúscula, para {f}: un juego con los pies.")),
        c("tipo", tr("Tipo de noche en que se apoya"), "ref", tr("De él salen el ánimo y las horas."), ref="tipo_noche", req=True),
        c("articulo", tr("Lo que hace falta de la tienda íntima"), "ref", tr("Vacío, nada. Si no se marca que no se gasta, se gasta al probarla."), ref="articulo_intimo"),
        c("desc", tr("Descripción"), "largo", tr("La ayuda de la opción. Sin nada explícito.")),
        c("cuenta", tr("Cómo te cuenta que le gustaría probarla"), "largo", tr("Al preguntarle qué le gustaría probar. Con {n}.")),
        c("frases", tr("Lo que se cuenta esa noche"), "textos", tr("Una por línea, con {n}. Sensual y sugerente, sin detalle explícito. Salen en rueda."))]},
    "ambiente_noche": {"titulo": tr("Ambiente de una noche, contenido para adultos"),
                       "resumen": lambda d: tr('{get}: {len} frases').format(get=(d.get('nombre', '?')), len=(len(d.get('frases') or []))), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("sitios", tr("Dónde"), "refs", tr("Dónde estáis de verdad. Sin marcar ninguno, en cualquier sitio."), ref="sitio_noche"),
        c("desde", tr("Desde la hora"), "entero", tr("Las dos horas vacías, a cualquier hora. Si la de fin es menor, cruza la medianoche."), minimo=0, maximo=23),
        c("hasta", tr("Hasta la hora"), "entero", minimo=0, maximo=23),
        c("tiempo", tr("Con qué tiempo"), "opcion", tr("Sin valor, con cualquiera."), ops=[("lluvia", tr("Con lluvia o tormenta")), ("despejado", tr("Con el cielo despejado"))]),
        c("articulo", tr("Solo si llevas esto de la tienda íntima"), "ref", tr("No se gasta por el ambiente."), ref="articulo_intimo"),
        c("trabajo", tr("Solo si tienes un contrato fijo"), "si_no", tr("Para el rápido antes del trabajo.")),
        c("horas", tr("Horas que pasan"), "decimal", tr("Vacío, las del tipo de noche."), minimo=0.5, maximo=24),
        c("peso", tr("Cuánto pesa"), "entero", tr("Si encajan varios, se sortea con estos pesos."), minimo=0, maximo=100, defecto=5),
        c("animo", tr("Ánimo de más"), "entero", minimo=0, maximo=50),
        c("sonido", tr("Sonido al empezar"), "ref", ref="sonido"),
        c("frases", tr("Lo que se cuenta"), "textos", _CON_N + tr(" Salen en rueda."), req=True)]},
    "ajuste_noches": {"titulo": tr("Noches en pareja: gustos, fantasías y frases, contenido para adultos"),
                      "resumen": lambda d: tr('Le encanta, {get} de afinidad; propone el {get2} por ciento de los días').format(get=(d.get('afinidad_encanta', 8)), get2=(d.get('propone_pct', 25))),
                      "campos": [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
                      + [c(k, e, "entero", a, minimo=mn, maximo=mx, defecto=d, grupo=g) for k, (e, g, a, mn, mx, d) in _NUMEROS.items()]
                      + [c("tipos_hotel", tr("Tipos de lugar que cuentan como hotel"), "textos", tr("Uno por línea. Si estás en la puerta de uno, la noche es allí."), grupo=tr("Sitios")),
                         c("ambientes_playa", tr("Ambientes de barrio que cuentan como playa"), "textos", tr("El sonido de ambiente del barrio, uno por línea: amb_playa. De noche, en un barrio así, la noche es en la playa."), grupo=tr("Sitios"))]
                      + [c(k, e, "textos", a, grupo=tr("Frases")) for k, (e, a) in _FRASES.items()]},
}

SECCIONES = [
    ("tipos_noche", tr("Tipos de noche, contenido para adultos"), "tipo_noche"),
    ("articulos_intimos", tr("La tienda íntima, contenido para adultos"), "articulo_intimo"),
    ("fantasias", tr("Fantasías para una noche, contenido para adultos"), "fantasia"),
    ("ambientes_noche", tr("Ambientes de la noche según el sitio, la hora y el tiempo, contenido para adultos"), "ambiente_noche"),
    ("ajustes_noches", tr("Noches en pareja: gustos, fantasías y frases, contenido para adultos"), "ajuste_noches"),
]

# Lo que añade a la ficha de una persona: lo que le encanta, lo que le da curiosidad, lo que no quiere y su noche preferida
CAMPOS_PERSONA = [
    c("noche", tr("Tipo de noche que prefiere"), "ref", tr("Si elegís ese, os acerca más. Vacío, la romántica."), ref="tipo_noche"),
    c("encanta", tr("Fantasías que le encantan"), "refs", tr("Probarlas os acerca mucho. Si no se marcan en ninguna de las tres listas, se sortea para cada partida."), ref="fantasia"),
    c("curiosidad", tr("Fantasías que le dan curiosidad"), "refs", tr("Al probarlas, a veces le encantan y otras pide parar."), ref="fantasia"),
    c("no_quiere", tr("Fantasías que no quiere"), "refs", tr("Si se las propones, dice que no, y un no se respeta."), ref="fantasia"),
]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    campos = esquemas["persona"]["campos"]
    pos = next(k for k, x in enumerate(campos) if x["k"] == "desc")
    campos[pos:pos] = [dict(x) for x in CAMPOS_PERSONA]
    pos = next(k for k, x in enumerate(secciones) if x[0] == "relatos_privados") + 1
    secciones[pos:pos] = SECCIONES
