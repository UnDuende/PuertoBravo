"""Los hijos (1.8.3, issue 78 y propuesta del foro). Opcional: con la opción «Tener hijos» en no, que es lo de serie, no
hay nada de esto y la pareja sigue diciendo que no tenéis hijos.

Con la opción en sí, una pareja que vive junta puede tener hijos, igual para protagonistas hombres y mujeres y para
parejas de cualquier sexo:

- Se decide entre los dos: tu pareja tiene su opinión según su carácter (quiere, se lo piensa o no quiere) y según cómo
  os va. A veces lo saca ella.
- Por embarazo (lo gesta quien puede: tú, tu pareja o, en una pareja de dos mujeres, la que elijáis, con un tratamiento
  en el hospital) o por adopción, que es la vía de cualquier pareja: la solicitud y el papeleo, la visita a casa de la
  trabajadora social, la espera y conocer al niño o a la niña.
- El embarazo dura unos días del juego (sus meses, comprimidos), con sus visitas al hospital; el parto en el hospital es
  una escena por partes, con sonido, y el nombre lo eliges tú.
- El hijo o la hija crece por etapas (bebé, niño, adolescente, adulto), cada una de unos días del juego. Tiene sus
  necesidades y sus momentos (cuidarlo, darle de comer, el colegio, jugar, un cuento, el médico, su cumpleaños); si no le
  haces caso, la pareja y el niño lo notan. Criar cuesta dinero cada semana.
- Con una separación o un divorcio, la custodia (compartida o de tu pareja) y la pensión de alimentos.
- Tu vida delictiva tiene consecuencias razonables: los servicios sociales si en casa hay peligro, y la pregunta de tu
  hijo por a qué te dedicas. Nunca nada violento ni morboso hacia el niño.

En un servidor en línea no hay hijos. Todo el contenido (números, frases, nombres, etapas, momentos y gastos) está en
data/datos/familia.json (secciones familia, etapas_familia y momentos_familia), que un mod puede cambiar.
"""
from . import contenido
from .i18n import tr
from . import presente_pausa
import random
import re
import zlib

from .ajustes import Ajustes

AJ = Ajustes("familia", {
    "afinidad_hablar": 65, "citas_hablar": 4, "dudas_afinidad": 85, "no_quiere_prob": 20, "dudas_prob": 30, "propuesta_prob": 4,
    "concebir_prob": 35, "concebir_noche_prob": 30, "tratamiento_coste": 2500, "tratamiento_prob": 60, "embarazo_dias": 9, "visitas": 3, "visita_coste": 0,
    "parto_horas": 3, "parto_escena_horas": 5, "max_hijos": 4, "animo_nacer": 30, "afinidad_parto_tarde": 15, "prestigio_nacer": 2,
    "adopcion_coste": 1200, "adopcion_visita_dias": 2, "adopcion_espera_dias": 6, "adopcion_retraso_dias": 3,
    "ritmo_rapido": 0.5, "ritmo_lento": 2.0, "cuidados_poco": 0.5, "cuidados_mucho": 1.6,
    "cuidado_inicial": 75, "carino_inicial": 60, "cuidado_bajo": 30, "pareja_ayuda_pct": 40, "carino_dia": 3,
    "afinidad_descuido": 4, "carino_descuido": 6, "colegio_desde": 7, "colegio_hasta": 10, "salida_desde": 16, "salida_hasta": 19,
    "colegio_falta_cuidado": 10, "colegio_falta_carino": 5, "medico_dias": 6, "medico_cuidado": 20,
    "cumple_olvido": 15, "gasto_dias": 7, "pension_hijo": 90, "visita_minutos": 120, "visita_carino": 8,
    "peligro_estrellas": 3, "peligro_estrellas_pts": 15, "peligro_detencion": 30, "peligro_umbral": 40, "peligro_baja_dia": 5,
    "retirada_dias": 4, "pregunta_fama": 15, "pregunta_edad": 8, "verdad_carino": -5, "mentira_carino": 2, "evasiva_carino": -2,
    "mentira_pillada_prob": 10, "mentira_pillada_carino": 20,
    "imprevisto_sin_prob": 15, "imprevisto_con_prob": 1, "imprevisto_poco": 0.5, "imprevisto_mucho": 2.0,
    "gestar_edad_max": 50,               # con Envejecer, desde esta edad ya no se puede gestar (embarazo ni tratamiento); cero, sin límite
}, {
    "nombres_nino": ["Pablo", "Mateo", "Lucas", "Hugo", "Daniel", "Martín", "Leo", "Álvaro", "Marcos", "Bruno"],
    "nombres_nina": ["Lucía", "Martina", "Sofía", "Paula", "Julia", "Valeria", "Alba", "Carmen", "Noa", "Vega"],
    "frases_quiere": [tr("{n} se queda callad{pa} un momento y sonríe: «Llevo tiempo pensándolo. Sí, quiero tener un hijo contigo.»")],
    "frases_dudas": [tr("{n} te coge de la mano: «Me hace ilusión, pero aún no. Cuando estemos todavía mejor, lo hablamos otra vez.»")],
    "frases_no_quiere": [tr("{n} niega con la cabeza, con cariño: «Te quiero, pero no quiero tener hijos. Nunca lo he querido.»")],
    "frases_pronto": [tr("{n} se ríe, algo nervios{pa}: «¿Hijos? Vamos poco a poco, que aún nos estamos conociendo.»")],
    "frases_propuesta": [tr("{n} te dice, medio en broma y medio en serio, que le gustaría tener un hijo contigo. Cuando quieras, habladlo en su ficha.")],
    "frases_embarazo_pareja": [tr("{n} te espera con una prueba de embarazo en la mano y los ojos brillantes: «¡Vamos a tener un bebé!»")],
    "frases_embarazo_tu": [tr("Una prueba de embarazo, dos rayas. Se lo cuentas a {n}, que te abraza sin decir nada: vais a tener un bebé.")],
    # sin buscarlo: tras una noche sin protección, o porque la protección ha fallado (embarazo_imprevisto.py)
    "frases_imprevisto_pareja": [tr("{n} te enseña una prueba de embarazo, entre nervios{pa} y content{pa}: no lo buscabais, pero vais a tener un bebé.")],
    "frases_imprevisto_tu": [tr("Llevas unos días rara. Una prueba de embarazo, dos rayas: no lo buscabais. Se lo cuentas a {n}, que se sienta a tu lado y te coge la mano: vais a tener un bebé.")],
    "frases_rompe_aguas_pareja": [tr("¡Te llama {n}: ha roto aguas! Ve al hospital cuanto antes; tienes unas {horas} horas.")],
    "frases_rompe_aguas_tu": [tr("¡Has roto aguas! Ve al hospital cuanto antes; tienes unas {horas} horas. {n} va para allá.")],
    "frases_parto_sin_ti": [tr("No llegaste a tiempo: {n} ha dado a luz sin ti. Te espera para que conozcas al bebé y le pongáis nombre.")],
    "frases_parto_ambulancia": [tr("No llegas al hospital: una ambulancia te recoge y {n} va contigo. El parto es en el hospital.")],
    "frases_descuido_pareja": [tr("{pareja} te dice que {n} te echa de menos: últimamente no le haces caso y lo nota. En casa, desde su menú, pasad un rato juntos."), tr("{pareja} está cansad{pa} de ocuparse de todo: {n} necesita también de ti.")],
    "frases_descuido_hijo": [tr("{n} está triste y apagad{o}: hace días que nadie le hace caso. En casa, desde su menú, pasad un rato juntos.")],
    "frases_colegio_falta_pareja": [tr("{pareja} ha llevado a {n} al colegio: hoy te tocaba a ti.")],
    "frases_colegio_falta": [tr("{n} no ha ido hoy al colegio: nadie le llevó.")],
    "frases_recoger_falta_pareja": [tr("{pareja} ha ido a recoger a {n} al colegio: te estuvo esperando en la puerta.")],
    "frases_recoger_falta": [tr("Del colegio llaman: nadie ha ido a recoger a {n}. Una maestra se queda con {el} hasta que llega un vecino.")],
    "frases_recordar_colegio": [tr("Son las {hora}: hora de llevar a {n} al colegio. Se hace desde casa, en el menú de {n}.")],
    "frases_recordar_recoger": [tr("A las {hora} sale {n} del colegio: alguien tiene que ir a recogerl{lo}.")],
    "frases_cumple": [tr("¡Hoy es el cumpleaños de {n}: cumple {anios}! Celébralo con {el} antes de que acabe el día.")],
    "frases_cumple_olvido": [tr("Se te pasó el cumpleaños de {n}. No dice nada, pero lo nota.")],
    "frases_etapa_nino": [tr("{n} ya no es un bebé: ahora es {hijo} que corre por toda la casa y pregunta por todo.")],
    "frases_etapa_adolescente": [tr("{n} ya es adolescente: menos abrazos, más puerta cerrada y mucha música.")],
    "frases_etapa_adulto": [tr("{n} ya es adult{o}: tiene su vida. Llámal{lo} de vez en cuando; le hará ilusión.")],
    "frases_gasto": [tr("Pañales, comida, ropa y colegio: criar a tus hijos te cuesta {euros} euros esta semana.")],
    "frases_pension": [tr("Pagas {euros} euros de pensión de alimentos por vuestros hijos.")],
    "frases_aviso_servicios": [tr("Llaman a tu puerta los servicios sociales: han oído cosas de esta casa y les preocupa {n}. Te avisan con buenas palabras: si sigue habiendo peligro, tendrán que intervenir.")],
    "frases_retirada": [tr("Los servicios sociales se llevan a {n} unos días con {quien}, mientras tu casa no sea un lugar seguro. Puedes llamarl{lo}; volverá cuando las cosas se calmen.")],
    "frases_vuelve": [tr("Los servicios sociales te devuelven a {n}: la casa vuelve a ser un lugar tranquilo. {n} entra corriendo a su cuarto.")],
    "frases_separacion": [tr("Vuestros hijos se quedan una semana con cada uno mientras dura la separación.")],
    "frases_custodia_compartida": [tr("La custodia de vuestros hijos es compartida: una semana con cada uno.")],
    "frases_custodia_pareja": [tr("La custodia de vuestros hijos es para {pareja}; tú los verás cuando quieras y pagarás {euros} euros de pensión de alimentos cada {dias} días por cada uno.")],
    "frases_adopcion_lista": [tr("Te llaman de los servicios sociales: hay {hijo} esperando una familia. Id a conocerl{lo}.")],
    "frases_adopcion_retraso": [tr("El informe de la visita no es bueno: la adopción se retrasa unos días.")],
    "frases_visita": [tr("Pasas la tarde con {n}: un paseo por el puerto, un helado y mucha charla. Al despediros, no te suelta la mano.")],
    "frases_mentira_pillada": [tr("{n} ha oído lo que se dice de ti en la calle. Te mira de otra manera: sabe que le mentiste.")],
    "frases_visita_llegada_bebe": [tr("{n} te ve llegar y te echa los bracitos, balbuceando.")],
    "frases_visita_llegada_nino": [tr("{n} te ve llegar y corre hacia ti.")],
    "frases_visita_llegada_adolescente": [tr("{n} te ve llegar y sonríe, aunque intenta disimularlo.")],
    "frases_adopcion_a_casa": [tr("Salís los tres de la mano. A casa, {n}.")],
    "frases_adopcion_a_casa_bebe": [tr("Salís los tres; {n} se ha dormido en brazos. A casa.")],
    "frases_adopcion_a_casa_solo": [tr("Salís de la mano. A casa, {n}.")],
    "frases_adopcion_a_casa_solo_bebe": [tr("Sales con {n} dormid{o} en brazos. A casa.")],
    "frases_edad_gestar": [tr("La doctora os lo explica con delicadeza: a esta edad ya no es posible un embarazo. Si queréis un hijo, queda la adopción.")],
}, cero=(
    # Los que se pueden poner a cero desde el editor: apagan esa parte (gratis, sin castigo, nunca...).
    "afinidad_hablar", "citas_hablar", "dudas_afinidad", "no_quiere_prob", "dudas_prob", "propuesta_prob", "concebir_prob", "concebir_noche_prob",
    "tratamiento_coste", "tratamiento_prob", "visita_coste", "parto_escena_horas", "animo_nacer", "afinidad_parto_tarde",
    "prestigio_nacer", "adopcion_coste", "adopcion_retraso_dias", "cuidado_inicial", "carino_inicial", "cuidado_bajo",
    "pareja_ayuda_pct", "carino_dia", "afinidad_descuido", "carino_descuido", "colegio_desde", "salida_desde",
    "colegio_falta_cuidado", "colegio_falta_carino", "medico_cuidado", "cumple_olvido", "pension_hijo", "visita_minutos",
    "visita_carino", "peligro_estrellas_pts", "peligro_detencion", "peligro_baja_dia", "pregunta_fama", "pregunta_edad",
    "mentira_pillada_prob", "mentira_pillada_carino", "imprevisto_sin_prob", "imprevisto_con_prob", "gestar_edad_max"),
    negativos=("verdad_carino", "mentira_carino", "evasiva_carino"))       # el cariño al contestar: puede restar

# Las etapas, de serie: cuántos días del juego dura cada una, qué edades cubre, lo que cuesta a la semana y cuánto baja
# el cuidado al día. La última (adulto) dura para siempre.
_ETAPAS_SERIE = [
    {"id": "bebe", "nombre": tr("bebé"), "dias": 4, "edad_desde": 0, "edad_hasta": 2, "gasto_semana": 70, "cuidado_dia": 25,
     "frases_charla": [tr("{n} te agarra un dedo y no lo suelta. Balbucea algo que parece tu nombre.")]},
    {"id": "nino", "nombre": tr("niño"), "nombre_f": tr("niña"), "dias": 10, "edad_desde": 3, "edad_hasta": 12, "gasto_semana": 90, "cuidado_dia": 18,
     "frases_charla": [tr("{n} te cuenta lo que ha hecho hoy en el colegio sin respirar entre una cosa y otra."),
                       tr("{n} te pregunta por qué el mar es salado, y luego por qué el cielo es azul, y luego por qué.")]},
    {"id": "adolescente", "nombre": tr("adolescente"), "dias": 6, "edad_desde": 13, "edad_hasta": 17, "gasto_semana": 110, "cuidado_dia": 12,
     "frases_charla": [tr("{n} se quita un auricular para escucharte. Al final se ríe de algo que dices, aunque no quiera.")]},
    {"id": "adulto", "nombre": tr("adulto"), "nombre_f": tr("adulta"), "dias": 0, "edad_desde": 18, "edad_hasta": 18, "gasto_semana": 0, "cuidado_dia": 0,
     "frases_charla": [tr("Hablas un rato con {n}: te cuenta cómo le va la vida, y te da las gracias por llamar.")]},
]
ETAPAS = []

# Los momentos con tus hijos, de serie. «especial» lo lleva el código (el colegio, recogerlo, el médico, hablar, el
# cumpleaños); los demás son una escena corta: la primera frase, el rato que pasa (minutos) y la última.
_MOMENTOS_SERIE = [
    {"id": "cuidar", "nombre": tr("Cambiarle el pañal y bañarle"), "etapas": ["bebe"], "minutos": 30, "cuidado": 20, "carino": 3, "sonido": "bebe_balbuceo",
     "ayuda": tr("Lo que más necesita un bebé. Una vez al día."),
     "frases": [tr("Le cambias el pañal a {n} y le das un baño templado. Chapotea y se ríe.")], "finales": [tr("{n} huele a limpio y se queda tranquil{o}.")]},
    {"id": "biberon", "nombre": tr("Darle el biberón"), "etapas": ["bebe"], "minutos": 20, "cuidado": 15, "carino": 4, "sonido": "bebe_balbuceo",
     "ayuda": tr("Le da de comer. Una vez al día."),
     "frases": [tr("Calientas el biberón y lo pruebas en la muñeca. {n} se lo toma a sorbitos, mirándote.")], "finales": [tr("Se le escapa un eructo y se queda dormid{o} en tus brazos.")]},
    {"id": "dormir", "nombre": tr("Dormirle con una nana"), "etapas": ["bebe"], "minutos": 20, "cuidado": 10, "carino": 6, "sonido": "nana_cajita",
     "ayuda": tr("Una cajita de música y un poco de paciencia."),
     "frases": [tr("Das cuerda a la cajita de música y meces a {n} despacio.")], "finales": [tr("Se le cierran los ojos poco a poco. Duerme.")]},
    {"id": "comer", "nombre": tr("Comer juntos"), "etapas": ["nino", "adolescente"], "minutos": 40, "cuidado": 15, "carino": 4, "sonido": "comer",
     "ayuda": tr("Le da de comer y se habla de todo un poco. Una vez al día."),
     "frases": [tr("Ponéis la mesa entre los dos y coméis juntos.")], "finales": [tr("{n} recoge su plato sin que se lo pidas. Algo es algo.")]},
    {"id": "jugar", "nombre": tr("Jugar con {n}"), "etapas": ["bebe", "nino"], "minutos": 45, "cuidado": 8, "carino": 8, "sonido": "nino_risa",
     "ayuda": tr("Eliges a qué jugáis. Os acerca mucho."),
     "opciones": [tr("al escondite"), tr("a la pelota en el pasillo"), tr("a construir una torre"), tr("a los piratas")],
     "frases": [tr("Jugáis {opcion}. {n} se ríe a carcajadas.")], "finales": [tr("Acabáis en el suelo, sin aliento, riéndoos.")]},
    {"id": "cuento", "nombre": tr("Leerle un cuento"), "etapas": ["bebe", "nino"], "minutos": 20, "cuidado": 6, "carino": 7, "sonido": "cuento_pagina",
     "ayuda": tr("Eliges el cuento. Antes de dormir es cuando más le gusta."),
     "opciones": [tr("el de la ballena que quería volar"), tr("el del faro que no se apagaba"), tr("el del gato marinero"), tr("uno que te inventas")],
     "frases": [tr("Abres el libro y le lees a {n} {opcion}. Pone voces contigo.")], "finales": [tr("«Otro», pide {n}. Mañana, le dices.")]},
    {"id": "deberes", "nombre": tr("Ayudarle con los deberes"), "etapas": ["nino", "adolescente"], "minutos": 40, "cuidado": 10, "carino": 4, "sonido": "cuento_pagina",
     "ayuda": tr("Una hora de cuentas y de redacciones. Le va mejor en el colegio."),
     "frases": [tr("Os sentáis con los deberes de {n}: cuentas, una redacción y un mapa.")], "finales": [tr("Lo terminan entre los dos. {n} cierra el cuaderno con cara de alivio.")]},
    {"id": "paga", "nombre": tr("Darle la paga"), "etapas": ["adolescente"], "minutos": 5, "cuidado": 5, "carino": 5, "coste": 20, "sonido": "caja",
     "ayuda": tr("Un poco de dinero para sus cosas, una vez al día."),
     "frases": [tr("Le das la paga a {n}, que la guarda sin contarla.")], "finales": [tr("«Gracias», dice. Y esta vez lo dice mirándote.")]},
    {"id": "colegio", "especial": "colegio", "nombre": tr("Llevarle al colegio"), "etapas": ["nino"], "minutos": 40, "cuidado": 12, "carino": 4, "sonido": "colegio_timbre",
     "ayuda": tr("Por la mañana, entre semana. Si no le lleva nadie, no va."),
     "frases": [tr("Le pones la mochila a {n} y salís de casa de la mano."), tr("Vais andando al colegio; {n} te cuenta un sueño muy raro por el camino.")],
     "finales": [tr("Suena el timbre. {n} entra corriendo y se da la vuelta para decirte adiós.")]},
    {"id": "recoger", "especial": "recoger", "nombre": tr("Ir a recogerle al colegio"), "etapas": ["nino"], "minutos": 45, "cuidado": 10, "carino": 5, "sonido": "colegio_timbre",
     "ayuda": tr("Por la tarde, entre semana, estés donde estés: vas, le recoges y volvéis a casa."),
     "frases": [tr("Esperas en la puerta del colegio con los demás padres y madres.")], "finales": [tr("{n} sale corriendo y se te tira encima. Volvéis a casa con la merienda.")]},
    {"id": "medico", "especial": "medico", "nombre": tr("Llevarle al médico"), "etapas": ["bebe", "nino", "adolescente"], "minutos": 60, "cuidado": 20, "carino": 2, "sonido": "puerta_entrar",
     "ayuda": tr("En el hospital: la revisión con el pediatra cada pocos días."),
     "frases": [tr("Esperáis en la sala del pediatra. {n} mira los peces de la pecera.")], "finales": [tr("«Está estupendamente», dice el pediatra. {n} sale con una pegatina.")]},
    {"id": "hablar", "especial": "hablar", "nombre": tr("Hablar con {n}"), "etapas": ["nino", "adolescente", "adulto"], "minutos": 20, "cuidado": 5, "carino": 5, "sonido": "",
     "ayuda": tr("Un rato de charla. Puede salir lo que no esperas."), "frases": [], "finales": []},
    {"id": "cumple", "especial": "cumple", "nombre": tr("Celebrar su cumpleaños"), "etapas": ["bebe", "nino", "adolescente"], "minutos": 90, "cuidado": 10, "carino": 15, "coste": 120, "sonido": "cumple_fiesta",
     "opciones": [tr("una bicicleta"), tr("un libro de aventuras"), tr("un balón"), tr("unos auriculares")],
     "ayuda": tr("Solo el día de su cumpleaños: la tarta, las velas y un regalo."),
     "frases": [tr("Sacas la tarta con las velas encendidas y cantáis el cumpleaños feliz.")], "finales": [tr("{n} sopla las velas con todas sus fuerzas y abre tu regalo: {opcion}. Aplausos.")]},
]
MOMENTOS = []

CUSTODIAS = ("comun", "compartida", "pareja", "tuya")


def _n(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


def _lista(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def configurar(datos):
    """Las etapas y los momentos de los datos (o los de serie, si faltan o vienen mal)."""
    ETAPAS.clear()
    for d in datos.get("etapas_familia") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            ETAPAS.append({"id": str(d["id"]), "nombre": str(d["nombre"]), "nombre_f": str(d.get("nombre_f") or d["nombre"]),
                           "dias": max(0.0, _n(d.get("dias"), 0)), "edad_desde": max(0, int(_n(d.get("edad_desde"), 0))),
                           "edad_hasta": max(0, int(_n(d.get("edad_hasta"), 0))), "gasto_semana": max(0, int(_n(d.get("gasto_semana"), 0))),
                           "cuidado_dia": max(0.0, _n(d.get("cuidado_dia"), 0)), "frases_charla": _lista(d.get("frases_charla"))})
    if not ETAPAS:
        ETAPAS.extend({**x, "nombre_f": x.get("nombre_f", x["nombre"])} for x in _ETAPAS_SERIE)
    for e in ETAPAS:
        e["edad_hasta"] = max(e["edad_hasta"], e["edad_desde"])
    MOMENTOS.clear()
    for d in datos.get("momentos_familia") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            MOMENTOS.append({"id": str(d["id"]), "nombre": str(d["nombre"]), "especial": str(d.get("especial") or ""), "etapas": _lista(d.get("etapas")),
                             "minutos": max(0, int(_n(d.get("minutos"), 20))), "cuidado": _n(d.get("cuidado"), 0), "carino": _n(d.get("carino"), 0),
                             "coste": max(0, int(_n(d.get("coste"), 0))), "sonido": str(d.get("sonido") or ""), "ayuda": str(d.get("ayuda") or ""),
                             "opciones": _lista(d.get("opciones")), "frases": _lista(d.get("frases")), "finales": _lista(d.get("finales"))})
    if not MOMENTOS:
        MOMENTOS.extend({"especial": "", "coste": 0, "opciones": [], **x} for x in _MOMENTOS_SERIE)


def etapa(ident):
    return next((e for e in ETAPAS if e["id"] == ident), None)


def momento(ident):
    return next((m for m in MOMENTOS if m["id"] == ident), None)


def activo(p):
    """¿Hay hijos en esta partida? La opción, una vida sentimental y sin conexión."""
    return bool(p.cfg["tener_hijos"]) and contenido.permite(p, "familia") and p.vida_sentimental()


def huecos(texto, h=None, **kw):
    """Rellena los huecos de una frase: {n} el nombre, y lo que cambia si es niño o niña ({o}, {el}, {lo}, {hijo})."""
    from .ajustes import quien_es
    if h is not None:
        f = h.get("genero") == "m"
        kw.setdefault("n", h.get("nombre") or (tr("tu hija") if f else tr("tu hijo")))
        kw.setdefault("o", "a" if f else "o")
        kw.setdefault("el", tr("ella") if f else tr("él"))
        kw.setdefault("lo", "a" if f else "o")
        kw.setdefault("hijo", tr("una niña") if f else tr("un niño"))
    for k, v in kw.items():
        texto = texto.replace("{" + k + "}", str(v))
    if "{h:" in texto and h is not None:                         # {h:él|ella}: lo que cambia si es niño o niña, en cualquier idioma
        texto = _H_MARCA.sub(lambda m: m.group(2) if h.get("genero") == "m" else m.group(1), texto)
    if "{p:" in texto and kw.get("pa"):                          # {p:él|ella}: lo mismo con tu pareja
        texto = _P_MARCA.sub(lambda m: m.group(2) if kw["pa"] == "a" else m.group(1), texto)
    return quien_es(texto)


_H_MARCA = re.compile(r"\{h:([^{}|]*)\|([^{}]*)\}")
_P_MARCA = re.compile(r"\{p:([^{}|]*)\|([^{}]*)\}")


def frase(clave, h=None, **kw):
    return huecos(AJ.frase(clave), h, **kw)


def _pa(pers):
    """La terminación de tu pareja: «a» si es mujer."""
    return "a" if (pers or {}).get("genero") == "m" else "o"


class Familia:
    """Mixin de Partida."""

    # ------------------------------------------------------------------ el estado
    def fam(self):
        f = self.j.familia if isinstance(getattr(self.j, "familia", None), dict) else {}
        self.j.familia = f
        f.setdefault("hijos", [])
        f.setdefault("alarma", 0.0)
        f.setdefault("max_estrellas", 0)
        return f

    def fam_activa(self):
        return activo(self)

    def fam_hijos(self, pid=None):
        """Tus hijos (con alguien, si se dice con quién)."""
        return [h for h in self.fam()["hijos"] if isinstance(h, dict) and (pid is None or h.get("pareja") == pid)]

    def fam_ritmo(self):
        return {"rapido": AJ("ritmo_rapido"), "lento": AJ("ritmo_lento")}.get(self.cfg["familia_ritmo"], 1.0)

    def fam_cuidados(self):
        return {"poco": AJ("cuidados_poco"), "mucho": AJ("cuidados_mucho"), "nada": 0.0}.get(self.cfg["familia_cuidados"], 1.0)

    def fam_disposicion(self, pers):
        """Lo que piensa tu pareja de tener hijos, según su carácter: «si», «dudas» o «no». Fija en cada partida; una persona
        de los datos puede traerlo puesto (campo hijos)."""
        propio = str(pers.get("hijos") or "").strip()
        if propio in ("si", "dudas", "no"):
            return propio
        rng = random.Random(zlib.crc32(f"hijos:{self.j.semilla}:{pers['id']}".encode("utf-8")))
        x = rng.random() * 100
        return "no" if x < AJ("no_quiere_prob") else "dudas" if x < AJ("no_quiere_prob") + AJ("dudas_prob") else "si"

    def fam_puede_gestar(self, quien, pers):
        """¿Puede gestar quien lo haría («tu» o «pareja»)? Con Envejecer, hasta la edad de gestar_edad_max: pasada, como en
        la vida, ni embarazo ni tratamiento, y queda la adopción."""
        tope = AJ.entero("gestar_edad_max")
        if not tope or self.cfg["envejecer"] == "no":
            return True
        edad = self.vs_edad() if quien == "tu" else self.vs_edad_de(pers)
        return edad < tope

    def fam_vias(self, pers):
        """Las formas de tener un hijo con esta pareja: [(vía, quién lo gesta)]. La adopción, siempre; el embarazo y el
        tratamiento, si quien lo gestaría está en edad (fam_puede_gestar)."""
        vias = [v for v in self._fam_vias(pers) if v[0] == "adopcion" or self.fam_puede_gestar(v[1], pers)]
        return vias

    def _fam_vias(self, pers):
        yo, el = self.j.genero, pers.get("genero")
        vias = []
        if yo == "h" and el == "m":
            vias.append(("natural", "pareja"))
        elif yo == "m" and el == "h":
            vias.append(("natural", "tu"))
        elif yo == "m" and el == "m":
            vias += [("tratamiento", "tu"), ("tratamiento", "pareja")]
        vias.append(("adopcion", ""))
        return vias

    def fam_motivo_no(self, pers):
        """Por qué ahora no se puede hablar de tener un hijo con esta persona, o cadena vacía."""
        if self.en_servidor:
            return tr("En un servidor en línea no hay hijos.")
        if not activo(self):
            return tr("Tener hijos está desactivado. Se activa en Opciones, Vida, reputación y consecuencias.")
        j, f = self.j, self.fam()
        if j.pareja != pers["id"]:
            return tr("{n} y tú no sois pareja.").format(n=pers["nombre"])
        if j.convive != pers["id"]:
            return tr("Para tener hijos, primero tenéis que vivir juntos.")
        if f.get("embarazo") or f.get("adopcion"):
            return tr("Ya estáis esperando un hijo.")
        if len(self.fam_hijos()) >= AJ.entero("max_hijos"):
            return tr("Ya tenéis una familia grande: no queréis más hijos.")
        return ""

    def fam_hablar(self, pers):
        """Le hablas de tener un hijo. Devuelve (de acuerdo, frase)."""
        motivo = self.fam_motivo_no(pers)
        if motivo:
            return False, motivo
        f = self.fam()
        r = self.relacion(pers["id"])
        disp = self.fam_disposicion(pers)
        kw = dict(n=pers["nombre"], pa=_pa(pers))
        if disp == "no":
            self.son("afinidad_baja", cat="interfaz", vol=0.5)
            return False, huecos(AJ.frase("frases_no_quiere"), **kw)
        propuesta = f.get("propuesta") == pers["id"]
        if not propuesta and (r.get("afinidad", 0) < AJ("afinidad_hablar") or r.get("citas", 0) < AJ("citas_hablar")):
            return False, huecos(AJ.frase("frases_pronto"), **kw)
        if not propuesta and disp == "dudas" and r.get("afinidad", 0) < AJ("dudas_afinidad"):
            return False, huecos(AJ.frase("frases_dudas"), **kw)
        self.son("pareja", cat="interfaz", vol=0.7)
        return True, huecos(AJ.frase("frases_quiere"), **kw)

    def fam_empezar(self, pers, via, quien=""):
        """Decidís juntos cómo: buscar un embarazo, un tratamiento o adoptar. Devuelve la frase."""
        f = self.fam()
        f["plan"] = {"pareja": pers["id"], "via": via, "quien": quien, "desde": self.dia}
        f.pop("propuesta", None)
        n = pers["nombre"]
        if via == "natural":
            if self.fam_por_noches():
                return tr("Decidís buscar un bebé. Cuando paséis la noche juntos, podréis intentarlo; si sale, la noticia llega a medianoche.")
            return tr("Decidís buscar un bebé. Puede tardar unos días; os avisará la noticia.")
        if via == "tratamiento":
            return (tr("Decidís que lo gestes tú, con un tratamiento de fertilidad. Id al hospital cuando queráis intentarlo.") if quien == "tu"
                    else tr("Decidís que lo geste {n}, con un tratamiento de fertilidad. Id al hospital cuando queráis intentarlo.").format(n=n))
        return tr("Decidís adoptar. El primer paso es la solicitud en los servicios sociales, en el Ayuntamiento.")

    # ------------------------------------------------------------------ buscar un hijo en la noche (mensaje 802 del foro)
    def fam_por_noches(self):
        """¿Buscar un bebé se decide en cada noche juntos? Con el contenido para adultos y la opción (de serie)."""
        return activo(self) and contenido.permite(self, "familia") and self.modo_adulto() and self.cfg["hijos_noches"] == "noches"

    def fam_noche_caso(self, pers):
        """Antes de una noche con esta persona: «plan» si ya buscáis un bebé con ella, «proponer» si se puede hablar de
        buscarlo, o None si no hay nada que preguntar (sin la opción, sin vía natural, ya esperando uno...)."""
        if not self.fam_por_noches() or self.fam_motivo_no(pers) or self.fam_quien_natural(pers) is None:
            return None
        plan = self.fam().get("plan") or {}
        if plan.get("via") == "natural" and plan.get("pareja") == pers["id"]:
            return "plan"
        return None if plan else "proponer"

    def fam_quien_natural(self, pers):
        """Quién lo gestaría por la vía natural con esta pareja («tu» o «pareja»), o None si no la hay."""
        return next((q for v, q in self.fam_vias(pers) if v == "natural"), None)

    def fam_dejarlo(self):
        f = self.fam()
        f.pop("plan", None)
        if self.fam_adopcion_retirable():
            f.pop("adopcion", None)
            return tr("Retiráis la solicitud de adopción. Si algún día lo queréis, se puede volver a hablar.")
        return tr("Lo dejáis para más adelante.")

    # ------------------------------------------------------------------ el embarazo
    def fam_concebir(self, quien, imprevisto=False):
        """Empieza el embarazo. Devuelve la frase de la noticia; `imprevisto`, si no lo buscabais (embarazo_imprevisto.py)."""
        f = self.fam()
        plan = f.pop("plan", None) or {}
        pid = plan.get("pareja") or self.j.pareja
        pers = self.persona_social(pid) or {"nombre": tr("tu pareja")}
        dias = max(1, int(round(AJ("embarazo_dias") * self.fam_ritmo())))
        f["embarazo"] = {"pareja": pid, "quien": quien, "inicio": self.dia, "parto": self.dia + dias, "visitas": [],
                         "sexo": random.choice("hm"), "sabe": False}
        self.j.stats["embarazos"] = self.j.stats.get("embarazos", 0) + 1
        self.son("ecografia_latido", cat="interfaz", vol=0.6)
        self.cambiar_animo(15)
        clave = ("frases_imprevisto_" if imprevisto else "frases_embarazo_") + ("tu" if quien == "tu" else "pareja")
        return huecos(AJ.frase(clave), n=pers["nombre"], pa=_pa(pers))

    def fam_embarazo_txt(self):
        e = self.fam().get("embarazo")
        if not isinstance(e, dict):
            return ""
        pers = self.persona_social(e.get("pareja")) or {"nombre": tr("tu pareja")}
        total = max(1, int(_n(e.get("parto"), self.dia)) - int(_n(e.get("inicio"), self.dia)))
        mes = max(1, min(9, 1 + int(9 * (self.dia - int(_n(e.get("inicio"), self.dia))) / total)))
        faltan = max(0, int(_n(e.get("parto"), self.dia)) - self.dia)
        quien = tr("Estás embarazada") if e.get("quien") == "tu" else tr("{n} está embarazada").format(n=pers["nombre"])
        t = tr("{quien}: de {mes} meses; sale de cuentas {cuando}").format(
            quien=quien, mes=mes, cuando=tr("hoy") if faltan == 0 else tr("mañana") if faltan == 1 else tr("dentro de {d} días").format(d=faltan))
        if e.get("sabe"):
            t += ". " + (tr("Es una niña") if e.get("sexo") == "m" else tr("Es un niño"))
        if e.get("rompe") is not None:
            t = tr("¡Está de parto! Al hospital") + ". " + t
        return t

    def fam_visita_toca(self):
        """El número de la visita del embarazo que toca ahora (1, 2...), o 0."""
        e = self.fam().get("embarazo")
        if not isinstance(e, dict) or e.get("rompe") is not None:
            return 0
        v = max(1, AJ.entero("visitas"))
        ini, fin = int(_n(e.get("inicio"), self.dia)), int(_n(e.get("parto"), self.dia))
        hechas = list(e.get("visitas") or [])
        for k in range(1, v + 1):
            if k in hechas:
                continue
            desde = ini + int((fin - ini) * k / (v + 1))
            if self.dia >= desde and self.dia < fin:
                return k
        return 0

    def fam_visita_hecha(self, k):
        e = self.fam().get("embarazo")
        if isinstance(e, dict) and k not in e.setdefault("visitas", []):
            e["visitas"].append(k)

    def fam_hospital_cercano(self):
        """El hospital más cercano en esta localidad, o el primero que haya. Tu familia es del presente: aunque estés en
        otra época (New Calder, 1929), un hospital de hoy (epocas.py, 1.8.4)."""
        from . import epocas
        x, y = self.pos()
        aqui = [l for l in self.mundo.lugares.values() if l.tipo == "hospital"] if not epocas.en_otra(self) else []
        if aqui:
            return min(aqui, key=lambda l: (l.x - x) ** 2 + (l.y - y) ** 2)
        hoy = [l for l in self.lugares.values() if l.tipo == "hospital" and epocas.del_presente(self, l)]
        return next((l for l in hoy if l.mapa == "puerto_bravo"), hoy[0] if hoy else None)

    def fam_romper_aguas(self):
        """Llega el momento: aviso, GPS al hospital y un plazo para llegar."""
        e = self.fam().get("embarazo")
        if not isinstance(e, dict) or e.get("rompe") is not None:
            return
        pers = self.persona_social(e.get("pareja")) or {"nombre": tr("tu pareja")}
        e["rompe"] = self.dia * 1440 + self.reloj
        self.son("notificacion", cat="interfaz")
        self.son("ecografia_latido", cat="interfaz", vol=0.5)
        self.decir(huecos(AJ.frase("frases_rompe_aguas_tu" if e.get("quien") == "tu" else "frases_rompe_aguas_pareja"), n=pers["nombre"], horas=AJ.entero("parto_horas")))
        l = self.fam_hospital_cercano()
        if l is not None:
            self.gps_a_lugar(l, callar=True)

    def fam_nacer(self, nombre="", sexo=None, presente=True, via="parto", nacio=None, pareja=None, edad=None):
        """Nace (o llega) un hijo o una hija, con `edad` días de ritmo normal (los que lleva vivos, si se adopta). Devuelve
        el hijo."""
        f = self.fam()
        e = f.pop("embarazo", None) if via == "parto" else None
        pid = pareja or (e or {}).get("pareja") or self.j.pareja
        sexo = sexo or (e or {}).get("sexo") or random.choice("hm")
        h = {"id": max([int(_n(x.get("id"), 0)) for x in f["hijos"]] + [0]) + 1, "nombre": str(nombre or "").strip()[:30], "genero": sexo,
             "nacio": self.dia if nacio is None else int(nacio), "pareja": pid or "", "via": via, "cuidado": AJ("cuidado_inicial"),
             "carino": min(100, AJ("carino_inicial") + self.sis.vida_en_casa.al_nacer(e)), "hoy": {}, "medico": self.dia, "custodia": "comun", "etapa": ""}
        if edad is not None:
            h["edad"], h["edad_dia"] = max(0.0, float(edad)), self.dia
        h["cumple"] = self.fam_anios(h)
        h["etapa"] = self.fam_etapa(h)["id"]
        f["hijos"].append(h)
        self.j.stats["hijos"] = self.j.stats.get("hijos", 0) + 1
        self.cambiar_animo(AJ("animo_nacer"))
        if AJ("prestigio_nacer"):
            self.cambiar_ciudadania(AJ("prestigio_nacer"))
        if not presente and pid:
            r = self.j.relaciones.get(pid)
            if isinstance(r, dict):
                r["afinidad"] = max(0, int(r.get("afinidad", 0)) - AJ.entero("afinidad_parto_tarde"))
        return h

    # ------------------------------------------------------------------ la adopción
    def fam_servicios(self):
        """Dónde están los servicios sociales: el Ayuntamiento de esta localidad o el primero que haya; None si no hay."""
        from . import justicia
        ids = ["ayuntamiento"] + [z["lugar"] for z in justicia.JUZGADOS]
        cand = [self.lug(i) for i in ids if self.lug(i) is not None]
        return next((l for l in cand if l.mapa == self.mundo.id), cand[0] if cand else None)

    def fam_es_servicios(self, l):
        s = self.fam_servicios()
        return s is not None and l is not None and l.id == s.id

    def fam_adopcion_solicitar(self, edad):
        """Entregáis la solicitud: «bebe» o «nino». Devuelve (hecho, frase)."""
        f = self.fam()
        plan = f.get("plan") or {}
        if plan.get("via") != "adopcion":
            return False, tr("Primero tenéis que decidir juntos adoptar.")
        if not self.pagar_sin_fiar(AJ.entero("adopcion_coste")):
            return False, ""
        f.pop("plan", None)
        f["adopcion"] = {"pareja": plan.get("pareja") or self.j.pareja, "fase": "papeles", "edad": edad, "dia": self.dia,
                         "visita": self.dia + AJ.entero("adopcion_visita_dias")}
        self.son("firma_divorcio", cat="interfaz", vol=0.5)
        return True, tr("Entregáis la solicitud y los papeles. En unos {d} días, una trabajadora social irá a vuestra casa a conoceros.").format(d=AJ.entero("adopcion_visita_dias"))

    def fam_adopcion_visita(self):
        """La visita de la trabajadora social a casa: el informe. Devuelve (favorable, frase)."""
        a = self.fam().get("adopcion") or {}
        favorable = self.fam()["alarma"] < AJ("peligro_umbral") / 2 and not self.j.estrellas
        espera = AJ.entero("adopcion_espera_dias") + (0 if favorable else AJ.entero("adopcion_retraso_dias"))
        a.update({"fase": "espera", "listo": self.dia + max(1, int(round(espera * self.fam_ritmo())))})
        if favorable:
            return True, tr("La trabajadora social se despide con una sonrisa: el informe será bueno. Ahora toca esperar.")
        return False, AJ.frase("frases_adopcion_retraso")

    def fam_adoptar(self, nombre):
        """Conocéis al niño o a la niña y se viene a casa. Sin una adopción lista, nada (foro 1090)."""
        a = self.fam().get("adopcion") or {}
        if a.get("fase") != "lista":
            return None
        self.fam().pop("adopcion", None)
        anios = 0 if a.get("edad") == "bebe" else random.randint(3, 7)
        edad = self.fam_dias_para(anios) + 1e-6
        h = self.fam_nacer(nombre, sexo=a.get("sexo"), via="adopcion", nacio=self.dia - int(edad * self.fam_ritmo()), pareja=a.get("pareja"), edad=edad)
        self.j.stats["adopciones"] = self.j.stats.get("adopciones", 0) + 1
        return h

    # ------------------------------------------------------------------ crecer
    @staticmethod
    def _fam_duracion(e):
        return max(0.01, e["dias"])

    def fam_edad_dias(self, h):
        """Lo que ha crecido, en días de ritmo normal. Cada día se suma con el ritmo que había ese día (dia_familia lo va
        apuntando en «edad» y «edad_dia»), así que cambiar el ritmo a mitad de partida solo cambia lo que queda: ni
        rejuvenece ni envejece de golpe. Un hijo de una partida anterior, sin «edad», cuenta desde que nació con el ritmo
        de ahora, y desde la primera medianoche ya va por días."""
        ritmo = max(0.01, self.fam_ritmo())
        if "edad" in h:
            return max(0.0, _n(h.get("edad"), 0)) + max(0.0, self.dia - _n(h.get("edad_dia"), self.dia)) / ritmo
        return max(0.0, self.dia - _n(h.get("nacio"), self.dia)) / ritmo

    def _fam_apuntar_edad(self, h, crece=True):
        """A medianoche: deja apuntado lo crecido hasta hoy (con la opción apagada, la familia está en pausa: no crece)."""
        h["edad"] = self.fam_edad_dias(h) if crece or "edad" not in h else max(0.0, _n(h.get("edad"), 0))
        h["edad_dia"] = self.dia

    def fam_etapa(self, h):
        """La etapa en la que está ahora."""
        d = self.fam_edad_dias(h)
        for e in ETAPAS[:-1]:
            if d < self._fam_duracion(e):
                return e
            d -= self._fam_duracion(e)
        return ETAPAS[-1]

    def fam_anios(self, h):
        d = self.fam_edad_dias(h)
        for e in ETAPAS[:-1]:
            dur = self._fam_duracion(e)
            if d < dur:
                return e["edad_desde"] + min(e["edad_hasta"] - e["edad_desde"], int(d / dur * (e["edad_hasta"] - e["edad_desde"] + 1)))
            d -= dur
        return ETAPAS[-1]["edad_desde"]

    def fam_anios_exactos(self, h, dias=None):
        """Los años de un hijo con decimales: los de su etapa repartidos por igual entre sus días, hasta la mayoría de edad.
        Con `dias` (de ritmo normal), los que tendría con lo crecido en esos días."""
        d = self.fam_edad_dias(h) if dias is None else max(0.0, float(dias))
        for e in ETAPAS[:-1]:
            dur = self._fam_duracion(e)
            if d < dur:
                return e["edad_desde"] + d / dur * (e["edad_hasta"] - e["edad_desde"] + 1)
            d -= dur
        return float(ETAPAS[-1]["edad_desde"])

    def fam_dias_para(self, anios):
        """Los días de ritmo normal que lleva vivos quien tiene esa edad."""
        dias = 0.0
        for e in ETAPAS[:-1]:
            dur = self._fam_duracion(e)
            if anios <= e["edad_hasta"]:
                return dias + dur * (anios - e["edad_desde"]) / (e["edad_hasta"] - e["edad_desde"] + 1)
            dias += dur
        return dias

    def fam_etapa_nombre(self, h):
        e = self.fam_etapa(h)
        return tr(e["nombre_f"] if h.get("genero") == "m" else e["nombre"])      # «adulta» parece un identificador: se traduce aquí

    def fam_edad_txt(self, h):
        a = self.fam_anios(h)
        if self.fam_etapa(h)["id"] == ETAPAS[-1]["id"]:
            return self.fam_etapa_nombre(h)
        if a == 0:
            return tr("{etapa}, de meses").format(etapa=self.fam_etapa_nombre(h))
        return tr("{etapa}, de {a} años").format(etapa=self.fam_etapa_nombre(h), a=a) if a != 1 else tr("{etapa}, de un año").format(etapa=self.fam_etapa_nombre(h))

    # ------------------------------------------------------------------ con quién vive
    def fam_custodia(self, h):
        """La custodia de hoy: «comun» si vivís juntos sus padres, si no la que se decidió."""
        if h.get("pareja") and self.j.convive == h.get("pareja"):
            return "comun"
        c = h.get("custodia")
        return c if c in CUSTODIAS and c != "comun" else "compartida"

    def fam_es_adulto(self, h):
        return self.fam_etapa(h)["id"] == ETAPAS[-1]["id"]

    def fam_retirado(self, h):
        return int(_n(h.get("retirada"), 0)) > self.dia

    def fam_contigo(self, h):
        """¿Vive hoy contigo? (para cuidarle en casa)"""
        if self.fam_es_adulto(h) or self.fam_retirado(h):
            return False
        if getattr(self, "fp_fuera", None) and self.fp_fuera(h):   # la mandaste fuera unos días (familia_peligro.py)
            return False
        if self.fp_retenido("hijo", h.get("id")):                # se lo han llevado: sigue secuestrado (familia_peligro.py)
            return False
        c = self.fam_custodia(h)
        if c in ("comun", "tuya"):
            return True
        if c == "compartida":
            return (self.dia // 7) % 2 == 0
        return False

    def fam_casa_propia(self):
        """Tu casa: la que compartes con quien vives, si vives con alguien; si no, la primera casa tuya. None si no hay."""
        if self.j.convive and self.j.convive_casa and self.lug(self.j.convive_casa) is not None:
            return self.lug(self.j.convive_casa)
        from . import epocas                                     # una casa de otra época (New Calder, 1929) no es tu casa de hoy (1.8.4)
        casas = [self.lug(x) for x in self.j.propiedades if self.lug(x) is not None and self.lug(x).tipo == "casa" and epocas.del_presente(self, self.lug(x))]
        return casas[0] if casas else None

    def fam_casa(self, h):
        """La casa donde vive contigo: la que compartís o, si no, la tuya (la de tu pareja de ahora, si vivís juntos)."""
        if self.fam_custodia(h) == "comun" and self.j.convive_casa and self.lug(self.j.convive_casa) is not None:
            return self.lug(self.j.convive_casa)
        return self.fam_casa_propia()

    def fam_casa_adopcion(self, l=None):
        """Dónde se recibe a la trabajadora social: vuestra casa común o, sin ella, cualquier casa tuya (con `l`, si es esa)."""
        comun = self.casa_comun()
        if comun is not None:
            return comun if l is None or l.id == comun.id else None
        from . import epocas
        casas = [self.lug(x) for x in self.j.propiedades if self.lug(x) is not None and self.lug(x).tipo == "casa" and epocas.del_presente(self, self.lug(x))]
        if l is None:
            return casas[0] if casas else None
        return l if any(c.id == l.id for c in casas) else None

    def fam_adopcion_retirable(self):
        return (self.fam().get("adopcion") or {}).get("fase") in ("papeles", "visita", "espera")

    def fam_en_casa(self, h, l=None):
        """¿Estás con tu hijo en su casa? (en el menú de esa casa)"""
        if not self.fam_contigo(h):
            return False
        casa = self.fam_casa(h)
        return casa is not None and (l is None or l.id == casa.id)

    # ------------------------------------------------------------------ los momentos
    def fam_momentos(self, h, en_casa=False, en_hospital=False):
        """Los momentos que se pueden vivir ahora con este hijo: [(momento, motivo o cadena vacía)]."""
        from .encuentros import dia_semana
        e = self.fam_etapa(h)
        hora = int(self.reloj // 60) % 24
        lectivo = dia_semana(self) < 5
        out = []
        for m in MOMENTOS:
            if e["id"] not in m["etapas"]:
                continue
            esp = m["especial"]
            motivo = ""
            if (h.get("hoy") or {}).get(m["id"]) == self.dia:
                motivo = tr("ya lo habéis hecho hoy")
            elif esp == "cumple" and h.get("cumple_hoy") != self.dia:
                continue
            elif esp == "hablar" and (self.fam_es_adulto(h) or not self.fam_contigo(h)):
                pass                                             # por teléfono
            elif esp == "recoger":
                hoy = h.get("hoy") or {}
                if (not self.fam_contigo(h) or not lectivo or not AJ("salida_desde") <= hora < AJ("salida_hasta") or hoy.get("colegio") != self.dia
                        or hoy.get("sin_colegio") == self.dia):          # si hoy no ha ido, no hay que recogerle
                    continue
            elif esp == "medico":
                if not en_hospital:
                    continue
                if not self.fam_contigo(h):
                    motivo = tr("hoy no está contigo")
            elif not en_casa:
                continue
            elif esp == "colegio" and (not lectivo or not AJ("colegio_desde") <= hora < AJ("colegio_hasta")):
                continue
            out.append((m, motivo))
        return out

    def fam_hacer(self, h, m, opcion=""):
        """Las consecuencias de un momento ya vivido: cuidado, cariño, tiempo y dinero. Devuelve la frase final."""
        h.setdefault("hoy", {})[m["id"]] = self.dia
        h["cuidado"] = max(0.0, min(100.0, _n(h.get("cuidado"), 50) + m["cuidado"]))
        h["carino"] = max(0.0, min(100.0, _n(h.get("carino"), 50) + m["carino"]))
        h["ultimo"] = self.dia
        if m["especial"] == "medico":
            h["medico"] = self.dia
            self.sis.salud.al_medico_hijo(h)                     # si estaba malo, se cura antes (salud.py)
        if m["especial"] == "cumple":
            h["cumple"] = self.fam_anios(h)
            h.pop("cumple_hoy", None)
        if h.get("pareja") and self.fam_custodia(h) == "comun":
            r = self.j.relaciones.get(h["pareja"])
            if isinstance(r, dict) and m["carino"] > 0:
                r["afinidad"] = min(100, int(r.get("afinidad", 0)) + 1)       # a tu pareja le gusta verte con vuestro hijo
        self.j.stats["momentos_hijos"] = self.j.stats.get("momentos_hijos", 0) + 1
        __import__("juego.familia_vida", fromlist=["x"]).al_momento(self, h, m)     # lo que deja en cómo crece (issue 96)
        if m["minutos"]:
            self.pasar_horas(m["minutos"] / 60.0)
        self.cambiar_animo(2)
        return huecos(random.choice(m["finales"]), h, opcion=opcion) if m["finales"] else ""

    def fam_pregunta_toca(self, h):
        """¿Te pregunta hoy a qué te dedicas? Con fama en la calle, una vez de niño (desde cierta edad) y otra de adolescente."""
        e = self.fam_etapa(h)["id"]
        if e not in ("nino", "adolescente") or self.fam_anios(h) < AJ("pregunta_edad") or e in (h.get("pregunta") or []):
            return False
        return self.j.reputacion >= AJ("pregunta_fama")

    def fam_responder(self, h, como):
        """Contestas a qué te dedicas: «verdad», «mentira» o «evasiva». Devuelve la frase."""
        e = self.fam_etapa(h)["id"]
        h.setdefault("pregunta", []).append(e)
        h["carino"] = max(0.0, min(100.0, _n(h.get("carino"), 50) + AJ({"verdad": "verdad_carino", "mentira": "mentira_carino"}.get(como, "evasiva_carino"))))
        if como == "mentira":
            h["mentira"] = True
            return huecos(tr("{n} se queda tan tranquil{o} con tu respuesta. Por ahora."), h)
        h.pop("mentira", None)
        if como == "verdad":
            return huecos(tr("{n} se queda muy seri{o} un rato. «¿Y es peligroso?», pregunta. Le prometes que tendrás cuidado."), h)
        return huecos(tr("«Cosas de mayores», le dices. {n} no se queda nada convencid{o}."), h)

    # ------------------------------------------------------------------ separarse
    def fam_ruptura(self, r):
        """Se acaba una relación (marcar_ruptura): si es la de tus hijos, su custodia. Un matrimonio con la separación de
        divorcio.py, una semana con cada uno hasta el divorcio; si no estabais casados, la custodia queda decidida ya."""
        if not activo(self):
            return ""
        pid = next((k for k, v in self.j.relaciones.items() if v is r), None)
        if not pid:
            return ""
        from . import divorcio
        if r.get("compromiso") == "casados" and divorcio.activo(self):
            return self.fam_al_separar(pid)
        self.fam_al_separar(pid)
        return self.fam_custodia_final(pid)

    def fam_al_separar(self, pid):
        """Se rompe la pareja con la que tenéis hijos: hasta que se decida otra cosa, una semana con cada uno. Frase o vacía."""
        hijos = [h for h in self.fam_hijos(pid) if not self.fam_es_adulto(h)]
        f = self.fam()
        if isinstance(f.get("embarazo"), dict) and f["embarazo"].get("pareja") == pid:
            pass                                                 # el embarazo sigue: el bebé será de los dos
        if (f.get("plan") or {}).get("pareja") == pid:
            f.pop("plan", None)
        if (f.get("adopcion") or {}).get("pareja") == pid and (f["adopcion"].get("fase") != "lista"):
            f.pop("adopcion", None)
        if not hijos:
            return ""
        for h in hijos:
            h["custodia"] = "pareja" if f["alarma"] >= AJ("peligro_umbral") else "compartida"
        return AJ.frase("frases_separacion") if hijos[0]["custodia"] == "compartida" else self.fam_custodia_final(pid)

    def fam_custodia_final(self, pid):
        """La custodia definitiva, en el divorcio o al romper sin estar casados: compartida, o de tu pareja con pensión de
        alimentos si en tu casa hubo peligro o no les cuidaste. Devuelve la frase, o vacía si no tenéis hijos menores."""
        hijos = [h for h in self.fam_hijos(pid) if not self.fam_es_adulto(h)]
        if not hijos or not activo(self):
            return ""
        pers = self.persona_social(pid) or {"nombre": tr("tu ex")}
        cuidado = sum(_n(h.get("cuidado"), 50) for h in hijos) / len(hijos)
        para_pareja = self.fam()["alarma"] >= AJ("peligro_umbral") / 2 or cuidado < AJ("cuidado_bajo")
        for h in hijos:
            h["custodia"] = "pareja" if para_pareja else "compartida"
        if para_pareja:
            return frase("frases_custodia_pareja", pareja=pers["nombre"], euros=AJ.entero("pension_hijo"), dias=AJ.entero("gasto_dias"))
        return AJ.frase("frases_custodia_compartida")

    # ------------------------------------------------------------------ lo que sabe la IA y lo que se dice
    def fam_ia_txt(self, pid):
        """Lo que sabe tu pareja de vuestra familia, para la IA de conversación."""
        f = self.fam()
        partes = []
        e = f.get("embarazo")
        if isinstance(e, dict) and e.get("pareja") == pid:
            partes.append(tr("Estáis esperando un bebé: lo gesta {yo}.").format(yo=self.j.nombre) if e.get("quien") == "tu" else tr("Estás embarazada de vuestro primer bebé.") if not self.fam_hijos(pid) else tr("Estás embarazada."))
        if (f.get("adopcion") or {}).get("pareja") == pid:
            partes.append(tr("Estáis en trámites para adoptar."))
        hijos = self.fam_hijos(pid)
        if hijos:
            lista = ", ".join(tr("{n} ({edad})").format(n=h.get("nombre") or tr("el bebé"), edad=self.fam_edad_txt(h)) for h in hijos)
            partes.append(tr("Tenéis hijos en común: {lista}.").format(lista=lista))
        elif not partes:
            partes.append(tr("No tenéis hijos."))
        return " ".join(partes)

    def fam_resumen_txt(self):
        """Una línea de tu familia, para el móvil."""
        hijos = self.fam_hijos()
        partes = [tr("{n}, {edad}").format(n=h.get("nombre") or tr("tu bebé sin nombre"), edad=self.fam_edad_txt(h)) for h in hijos]
        if self.fam().get("embarazo"):
            partes.append(tr("un bebé en camino"))
        if self.fam().get("adopcion"):
            partes.append(tr("una adopción en marcha"))
        return "; ".join(partes) if partes else tr("aún no tenéis hijos")

    def fam_bloquea_sustancias(self):
        """Embarazada, nada de sustancias: lo dice y devuelve True."""
        e = self.fam().get("embarazo")
        if isinstance(e, dict) and e.get("quien") == "tu":
            self.app.son("error")
            self.decir(tr("Estás embarazada: ahora no."), True)
            return True
        return False

    # ------------------------------------------------------------------ el tiempo
    def _fam_cobrar(self, euros):
        j = self.j
        de_mano = min(j.dinero, int(euros))
        j.dinero -= de_mano
        j.banco -= int(euros) - de_mano

    def actualizar_familia(self, dt):
        """Cada poco: la búsqueda más alta del día (para los servicios sociales), el parto y los avisos del colegio."""
        if not activo(self) or presente_pausa.pausado(self):    # en otra época, tu familia de hoy no te llama (foro 965)
            return
        f = self.fam()
        if self.j.estrellas > f["max_estrellas"]:
            f["max_estrellas"] = self.j.estrellas
        self.t_familia = getattr(self, "t_familia", 0.0) - dt
        if self.t_familia > 0:
            return
        self.t_familia = 1.0
        e = f.get("embarazo")
        ahora = self.dia * 1440 + self.reloj
        if isinstance(e, dict):
            if e.get("rompe") is None and self.dia >= int(_n(e.get("parto"), self.dia)) and self.reloj >= 9 * 60:
                self.fam_romper_aguas()
            elif e.get("rompe") is not None and ahora - _n(e["rompe"], ahora) >= AJ("parto_horas") * 60 and not getattr(self, "fam_en_parto", False):
                from . import menus_familia
                menus_familia.parto_tarde(self)
        self._fam_horas_pasadas()

    def _fam_horas_pasadas(self):
        """Cada hora que ha pasado desde la última vez, una por una: dormir o saltar horas (pasar_horas) no se salta el
        colegio. Los recordatorios solo se dicen de la hora de ahora; lo que pasa si nadie le lleva o le recoge, de todas."""
        f = self.fam()
        ahora = self.dia * 24 + int(self.reloj // 60) % 24
        ultima = f.get("hora_abs")
        if not isinstance(ultima, (int, float)) or ultima > ahora:
            ultima = ahora - (1 if f.get("hora") != ahora % 24 else 0)     # una partida de antes: como hasta ahora, solo la hora de ahora
        ultima = max(int(ultima), ahora - 24 * 7)                          # tras una semana fuera, basta con la última
        f["hora_abs"] = ahora
        f["hora"] = ahora % 24
        for k in range(ultima + 1, ahora + 1):
            self._fam_hora(k % 24, dia=k // 24, avisar=k == ahora)

    def _fam_hora(self, hora, dia=None, avisar=True):
        """Al llegar una hora (de `dia`, hoy si no se dice): recordar el colegio, y lo que pasa si nadie lleva o recoge al
        niño. Con «Cuánto te necesitan tus hijos: nada», solo los avisos: ni reproches ni castigos."""
        from .encuentros import dia_semana
        dia = self.dia if dia is None else int(dia)
        if dia_semana(self, dia) >= 5:
            return
        castigo = bool(self.fam_cuidados())
        for h in self.fam_hijos():
            if "colegio" not in [m["id"] for m in MOMENTOS if self.fam_etapa(h)["id"] in m["etapas"]] or not self.fam_contigo(h):
                continue
            hoy = h.setdefault("hoy", {})
            pers = self.persona_social(h.get("pareja")) if self.fam_custodia(h) == "comun" else None
            kw = dict(pareja=(pers or {}).get("nombre", ""), pa=_pa(pers))
            if hora == AJ.entero("colegio_desde") and hoy.get("colegio") != dia:
                if avisar:
                    self.decir(frase("frases_recordar_colegio", h, hora=self.hora_txt()))
            elif hora == AJ.entero("colegio_hasta") and hoy.get("colegio") != dia:
                hoy["colegio"] = dia
                if pers:
                    self.decir(frase("frases_colegio_falta_pareja", h, **kw))
                    if castigo:
                        self._fam_reproche(h["pareja"], 1)
                else:
                    if castigo:
                        h["cuidado"] = max(0.0, _n(h.get("cuidado"), 50) - AJ("colegio_falta_cuidado"))
                        h["carino"] = max(0.0, _n(h.get("carino"), 50) - AJ("colegio_falta_carino"))
                    hoy["sin_colegio"] = dia
                    self.decir(frase("frases_colegio_falta", h))
            elif hora == AJ.entero("salida_desde") and hoy.get("colegio") == dia and hoy.get("sin_colegio") != dia and hoy.get("recoger") != dia:
                if avisar:
                    self.decir(frase("frases_recordar_recoger", h, hora=self.hora_txt()))
            elif hora == AJ.entero("salida_hasta") and hoy.get("colegio") == dia and hoy.get("sin_colegio") != dia and hoy.get("recoger") != dia:
                hoy["recoger"] = dia
                if pers:
                    self.decir(frase("frases_recoger_falta_pareja", h, **kw))
                    if castigo:
                        self._fam_reproche(h["pareja"], 1)
                else:
                    if castigo:
                        h["carino"] = max(0.0, _n(h.get("carino"), 50) - AJ("colegio_falta_carino"))
                    self.decir(frase("frases_recoger_falta", h))

    def _fam_reproche(self, pid, n):
        """Tu pareja te lo echa en cara: baja la afinidad, sin el sonido ni la marca de haber estado juntos de sumar_afinidad."""
        r = self.j.relaciones.get(pid)
        if isinstance(r, dict):
            r["afinidad"] = max(0, int(_n(r.get("afinidad"), 0)) - int(n))

    def dia_familia(self):
        """Cada medianoche: la propuesta de tu pareja, buscar el bebé, la adopción, crecer, cuidar, cumpleaños, gastos y
        pensión, y los servicios sociales."""
        if not activo(self):
            if not self.en_servidor:
                for h in self.fam_hijos():                       # en pausa: no crecen
                    self._fam_apuntar_edad(h, crece=False)
            return
        f = self.fam()
        j = self.j
        for h in self.fam_hijos():
            self._fam_apuntar_edad(h)
        self._fam_dia_pareja()
        self._fam_dia_peligro()
        a = f.get("adopcion")
        if isinstance(a, dict) and a.get("fase") == "espera" and self.dia >= int(_n(a.get("listo"), self.dia)):
            a["fase"] = "lista"
            a.setdefault("sexo", random.choice("hm"))
            self.son("notificacion", cat="interfaz")
            self.decir(frase("frases_adopcion_lista", {"genero": a["sexo"], "nombre": ""}))
        elif isinstance(a, dict) and a.get("fase") == "papeles" and self.dia >= int(_n(a.get("visita"), self.dia)):
            a["fase"] = "visita"
            self.son("notificacion", cat="interfaz")
            self.decir(tr("Los servicios sociales te avisan: la trabajadora social os espera en casa. Pasa por vuestra casa para recibirla."))
        mult = self.fam_cuidados()
        gasto = pension = 0
        cobra = self.dia >= int(_n(f.get("gasto_prox"), 0))
        for h in self.fam_hijos():
            et = self.fam_etapa(h)
            if et["id"] != h.get("etapa"):                       # cambia de etapa: se anuncia solo si es hacia delante
                ids = [x["id"] for x in ETAPAS]
                antes = ids.index(h["etapa"]) if h.get("etapa") in ids else -1
                h["etapa"] = et["id"]
                if ids.index(et["id"]) > antes and AJ.l.get("frases_etapa_" + et["id"]):
                    self.decir(frase("frases_etapa_" + et["id"], h))
            if self.fam_retirado(h) is False and h.get("retirada") and int(_n(h.get("retirada"), 0)) <= self.dia:
                h.pop("retirada", None)
                if f["alarma"] < AJ("peligro_umbral"):
                    self.son("nino_risa", cat="interfaz", vol=0.6)
                    self.decir(frase("frases_vuelve", h))
                else:
                    h["retirada"] = self.dia + AJ.entero("retirada_dias")
            if self.fam_es_adulto(h):
                continue
            anios = self.fam_anios(h)
            if h.get("cumple_hoy") is not None and h["cumple_hoy"] < self.dia:      # el cumpleaños de ayer, sin celebrar
                h.pop("cumple_hoy", None)
                h["cumple"] = anios
                if mult:
                    h["carino"] = max(0.0, _n(h.get("carino"), 50) - AJ("cumple_olvido"))
                    self.decir(frase("frases_cumple_olvido", h))
            if anios > int(_n(h.get("cumple"), anios)):
                if self.fam_contigo(h):                          # se celebra en casa, contigo; si hoy no está contigo, ni aviso ni olvido
                    h["cumple_hoy"] = self.dia
                    self.son("cumple_fiesta", cat="interfaz", vol=0.5)
                    self.decir(frase("frases_cumple", h, anios=tr("{a} años").format(a=anios) if anios != 1 else tr("un año")))
                else:
                    h["cumple"] = anios
            c = self.fam_custodia(h)
            if c == "pareja":
                pension += AJ.entero("pension_hijo")
                continue
            gasto += int(et["gasto_semana"] * (0.5 if c == "compartida" else 1.0))
            if not self.fam_contigo(h) or self.fam_casa(h) is None:
                continue                                         # sin casa donde cuidarle, no se le descuida
            baja = et["cuidado_dia"] * mult * (1.0 - AJ("pareja_ayuda_pct") / 100.0 if c == "comun" else 1.0)
            h["cuidado"] = max(0.0, _n(h.get("cuidado"), 50) - baja)
            if mult and self.dia - int(_n(h.get("ultimo"), self.dia)) >= 2:
                h["carino"] = max(0.0, _n(h.get("carino"), 50) - AJ("carino_dia") * mult)
            if mult and h["cuidado"] < AJ("cuidado_bajo"):        # no le haces caso: lo nota, y tu pareja también
                h["carino"] = max(0.0, _n(h.get("carino"), 50) - AJ("carino_descuido"))
                pers = self.persona_social(h.get("pareja")) if c == "comun" else None
                if pers:
                    self._fam_reproche(pers["id"], AJ.entero("afinidad_descuido"))
                    self.decir(frase("frases_descuido_pareja", h, pareja=pers["nombre"], pa=_pa(pers)))
                else:
                    self.decir(frase("frases_descuido_hijo", h))
            if mult and int(_n(h.get("medico"), self.dia)) + AJ("medico_dias") * 2 < self.dia:
                h["cuidado"] = max(0.0, h["cuidado"] - AJ("medico_cuidado") / 4)
            if h.get("mentira") and self.j.reputacion >= AJ("pregunta_fama") and random.random() * 100 < AJ("mentira_pillada_prob"):
                h.pop("mentira", None)
                h["carino"] = max(0.0, h["carino"] - AJ("mentira_pillada_carino"))
                self.decir(frase("frases_mentira_pillada", h))
        __import__("juego.familia_vida", fromlist=["x"]).al_dia(self)       # cómo crecen y la vida de los hijos adultos (issue 96)
        if cobra:
            f["gasto_prox"] = self.dia + AJ.entero("gasto_dias")
            if gasto:
                self._fam_cobrar(gasto)
                self.decir(huecos(AJ.frase("frases_gasto"), euros=gasto))
            if pension:
                self._fam_cobrar(pension)
                self.decir(huecos(AJ.frase("frases_pension"), euros=pension))

    def _fam_dia_pareja(self):
        """Tu pareja saca el tema, o, si lo buscáis, llega la noticia."""
        f, j = self.fam(), self.j
        plan = f.get("plan") or {}
        if plan and plan.get("pareja") != j.pareja:
            f.pop("plan", None)
            plan = {}
        intento = f.pop("intento", None)                         # la noche en la que lo intentasteis (buscar un hijo en la noche)
        if self.fam_por_noches():
            sale = intento is not None and random.random() * 100 < AJ("concebir_noche_prob")
        else:
            sale = random.random() * 100 < AJ("concebir_prob")
        if plan.get("via") == "natural" and j.convive == plan.get("pareja") and sale and self.fam_puede_gestar(plan.get("quien") or "pareja", self.persona_social(plan.get("pareja")) or {}):
            self.son("notificacion", cat="interfaz")
            self.decir(self.fam_concebir(plan.get("quien") or "pareja"))
            return
        pers = self.conviviente() if hasattr(self, "conviviente") else None
        if (pers is None or plan or f.get("embarazo") or f.get("adopcion") or f.get("propuesta") or self.fam_motivo_no(pers)
                or self.fam_disposicion(pers) == "no" or self.relacion(pers["id"]).get("afinidad", 0) < AJ("dudas_afinidad")):
            return
        if random.random() * 100 < AJ("propuesta_prob"):
            f["propuesta"] = pers["id"]
            self.son("pareja", cat="interfaz", vol=0.5)
            self.decir(huecos(AJ.frase("frases_propuesta"), n=pers["nombre"], pa=_pa(pers)))

    def _fam_dia_peligro(self):
        """Lo que ha pasado hoy en tu vida y que pone en peligro a tus hijos: los servicios sociales."""
        f, j = self.fam(), self.j
        detenciones = int(j.stats.get("detenciones", 0))
        pts = 0.0
        if f["max_estrellas"] >= AJ("peligro_estrellas"):
            pts += AJ("peligro_estrellas_pts")
        if detenciones > int(_n(f.get("detenciones"), detenciones)):
            pts += AJ("peligro_detencion")
        f["detenciones"] = detenciones
        f["max_estrellas"] = j.estrellas
        con = [h for h in self.fam_hijos() if self.fam_contigo(h)]
        if not con or not self.fam_cuidados():
            f["alarma"] = max(0.0, f["alarma"] - AJ("peligro_baja_dia"))
            return
        f["alarma"] = max(0.0, f["alarma"] + pts) if pts else max(0.0, f["alarma"] - AJ("peligro_baja_dia"))
        if f["alarma"] < AJ("peligro_umbral"):
            return
        self.son("inspeccion", cat="interfaz")
        if not f.get("aviso_servicios"):
            f["aviso_servicios"] = self.dia
            self.decir(frase("frases_aviso_servicios", con[0]))
            f["alarma"] = AJ("peligro_umbral") * 0.7
            return
        for h in con:
            pers = self.persona_social(h.get("pareja"))
            quien = pers["nombre"] if pers and self.fam_custodia(h) != "comun" else tr("sus abuelos")
            h["retirada"] = self.dia + AJ.entero("retirada_dias")
            self.decir(frase("frases_retirada", h, quien=quien))
        self.j.stats["retiradas_hijos"] = self.j.stats.get("retiradas_hijos", 0) + 1


configurar({})
