"""El juicio y la cárcel como algo que se juega (versión 1.8.1). Opcional: con la opción «El juicio y la cárcel» en no,
que es lo de serie, la detención es la de siempre (una noche en el calabozo, la multa y las armas).

- Una detención grave (nivel de búsqueda 3 o más, de serie) no acaba en el calabozo: la causa se arma con lo que de verdad
  ha pasado (los delitos que te vieron cometer, el nivel de búsqueda, las armas y lo que te requisaron, los helicópteros),
  con testigos con nombre. A la mañana siguiente, el juez de guardia: eliges abogado (de oficio, un bufete o el mejor, y el
  que ya tengas contratado en la vida honrada cuenta) y pagas la fianza para esperar el juicio en libertad, o te quedas en
  prisión provisional en Monteferro.
- En libertad, puedes sobornar o intimidar a un testigo, con lo que eso arriesga, y tienes que presentarte en los
  juzgados (en el Ayuntamiento de Puerto Bravo) el día del juicio. Si no vas, orden de busca: sube la búsqueda y pierdes
  la fianza.
- El juicio se vive por partes y por oído (menus_justicia.py): la acusación, las pruebas de la policía, los testigos, tu
  abogado, cómo te declaras y la sentencia. Declararte culpable rebaja la pena; inocente, puede absolverte o salir caro.
- La cárcel es la Prisión de Monteferro, la misma en la que Dani pasó tres años. Dentro el tiempo corre más deprisa y
  se vive: el patio, el comedor, el taller que paga algo, los presos con nombre y carácter (charlas, favores, bandas y
  peleas), las visitas de tu pareja, tus amistades y tu familia, la redención por buena conducta y, con quien se fía de ti,
  la fuga, que deja la búsqueda muy alta.
- Después, los contactos de la cárcel te pasan encargos o entran en tu banda, y haber salido de la cárcel pesa en las
  entrevistas de trabajo (honrado.py) hasta que el certificado del taller o el tiempo lo arreglan.

En un servidor en línea no hay nada de esto: la detención la lleva el servidor y es la de siempre. Los números, las
frases, los cargos, los abogados, los jueces, los juzgados, los presos, las bandas de la cárcel, los planes de fuga y las
familias que visitan están en los datos (justicia.json); las pantallas, en menus_justicia.py.
"""
from .i18n import tr
import math
import random

from . import gente as G
from .ajustes import Ajustes

AJ = Ajustes("justicia", {
    # la causa y la fianza
    "nivel_juicio": 3, "fianza_base": 400, "fianza_nivel": 500, "fianza_pct": 10, "testigos_max": 3, "sumario_dias": 2,
    # el juicio
    "juicio_dias": 3, "juicio_hora": 10, "juicio_margen": 2, "juicio_abre": 8, "rebeldia_estrellas": 3, "rebelde_juicio_dias": 1,
    "pena_minima": 1, "pena_max": 60, "multa_dia": 300, "conformidad_pct": 60, "inocente_pct": 115, "perdon_pct": 90,
    "absolucion_base": 10, "absolucion_testigo": 15, "absolucion_prueba": 4, "absolucion_max": 85, "grave_dias": 5, "caduca_carcel": 40,
    "confianza_rebaja": 25, "confianza_absolucion": 8,
    # los testigos
    "soborno_testigo": 400, "soborno_pillado": 20, "intimidar_fama": 20, "intimidar_valiente": 25, "intimidar_normal": 55, "intimidar_miedoso": 85,
    "obstruccion_estrellas": 2, "juez_nota_pct": 25,
    # el horario de la cárcel
    "despertar": 8, "taller_desde": 9, "taller_hasta": 17, "patio_desde": 10, "patio_hasta": 19, "comedor_mediodia": 13, "comedor_noche": 20,
    "visita_desde": 11, "visita_hasta": 19, "visita_dia_a": 6, "visita_dia_b": 7, "salida_hora": 9,
    # la vida dentro
    "conducta_inicial": 50, "conducta_dia": 2, "conducta_redencion": 60, "redencion_dia": 0.5,
    "taller_horas": 4, "taller_paga": 12, "taller_conducta": 2, "taller_certificado": 5, "patio_horas": 2, "comedor_horas": 1, "comedor_animo": 2,
    "charla_confianza": 6, "favor_confianza": 15, "favor_riesgo": 20, "favor_conducta": 15, "rechazo_confianza": 3,
    "banda_confianza": 40, "fuga_confianza": 60, "contacto_confianza": 50, "presos_patio": 4,
    "pelea_pct": 15, "pelea_banda_extra": 10, "pelea_ayuda_banda": 20, "pelea_pillado": 50, "pelea_conducta": 20, "pelea_dano": 20, "pelea_animo": 6,
    "aislamiento_dias": 2, "aviso_conducta": 5, "aviso_confianza": 5,
    "visita_pct": 70, "visita_afinidad_min": 35, "visita_animo": 10, "visita_afinidad": 5, "visita_dinero": 20,
    # la fuga
    "fuga_estrellas": 4, "fuga_dias_extra": 10, "fugado_control_pct": 30, "fugado_estrellas": 2,
    # después
    "contacto_llamada_pct": 25, "encargo_dias": 3, "contacto_lealtad": 80, "estigma_dias": 30, "estigma_prestigio": 15,
    # las escenas
    "seg_corto": 4, "seg_medio": 7, "seg_largo": 10,
}, {
    # la detención y el juez de guardia
    "frases_calabozo": [tr("Te esposan y te llevan a {comisaria}. Te toman las huellas, te hacen la foto de frente y de perfil y pasas la noche en el calabozo, con un banco de cemento y una manta que pica.")],
    "frases_guardia_entrada": [tr("Por la mañana, dos agentes te llevan a los juzgados de guardia. Esperas en un pasillo con otros detenidos hasta que dicen tu nombre.")],
    "frases_guardia_juez": [tr("{juez} lee el atestado sin levantar la vista y luego te mira por encima de las gafas.")],
    "frases_guardia_cargos": [tr("Se te acusa de {cargos}.")],
    "frases_guardia_fianza": [tr("Fianza: {fianza}. Si la pagas, esperas el juicio en libertad: el {dia} a las {hora}, en {juzgado}. Si no, prisión provisional en Monteferro hasta el juicio.")],
    "frases_fianza_pagada": [tr("Pagas la fianza. Un funcionario te devuelve el cinturón y los cordones de los zapatos. Estás en libertad hasta el juicio: no faltes.")],
    "frases_preventiva": [tr("Sin fianza, te quedas en prisión provisional. Un furgón te lleva por la carretera de la sierra hacia Monteferro.")],
    "frases_abogado": [tr("{abogado} se hace cargo de tu defensa.")],
    "frases_recordatorio": [tr("Mañana a las {hora} tienes juicio en {juzgado}. Si no vas, el juzgado dictará orden de busca.")],
    "frases_recordatorio_hoy": [tr("Hoy a las {hora} es tu juicio, en {juzgado}. Tienes hasta las {tope} para presentarte.")],
    "frases_rebeldia": [tr("No te has presentado a tu juicio. El juzgado dicta orden de busca y captura, y la fianza se pierde.")],
    "frases_rebelde_detenido": [tr("En comisaría ven la orden de busca: no hay juez de guardia ni fianza que valga. Te llevan derecho a Monteferro, y el juicio será en cuanto haya sala.")],
    "frases_revocada": [tr("Te han detenido otra vez mientras esperabas juicio: la fianza queda revocada. Los cargos nuevos se suman a la causa y esperarás el juicio en prisión.")],
    # los testigos
    "frases_testigo_vio": [tr("{n} declaró en comisaría que te vio: {que}."), tr("{n} dice que lo vio todo desde su portal: {que}.")],
    "frases_soborno_ok": [tr("Quedas con {n} en un bar del puerto. Mira el sobre, lo mira otra vez y se lo guarda: «Yo no me acuerdo de nada»."),
                          tr("{n} cuenta los billetes por debajo de la mesa y asiente sin decir palabra.")],
    "frases_soborno_pillado": [tr("{n} coge el sobre y, al salir, se va derecho a la comisaría. Ahora también te acusan de intentar comprar a un testigo.")],
    "frases_intimidar_ok": [tr("Esperas a {n} en su portal y le explicas, despacio, lo que les pasa a los que hablan demasiado. Le tiembla la voz: «No vi nada, ¿vale? Nada»."),
                            tr("Le dejas claro a {n} que sabes dónde vive. No hace falta decir más.")],
    "frases_intimidar_no": [tr("{n} te aguanta la mirada: «¿Me estás amenazando? Muy bien». Saca el móvil y llama a la policía delante de ti.")],
    # el juicio
    "frases_juicio_entrada": [tr("Un ujier abre la puerta de la sala. Bancos de madera, un ventilador que no gira y el escudo en la pared. Te sientas junto a tu abogado.")],
    "frases_juicio_juez": [tr("«En pie». Entra {juez} y se sienta en el estrado. «Se abre la sesión»."
                              )],
    "frases_juicio_fiscal": [tr("La fiscal, {fiscal}, se levanta: «Señoría, el acusado está aquí por {cargos}. Pedimos {pide} de prisión»."
                                )],
    "frases_juicio_pruebas": [tr("La fiscal presenta lo que encontró la policía.")],
    "frases_testigo_firme": [tr("Sube al estrado {n}. Jura decir la verdad y lo cuenta: {que}. Te señala sin dudar."),
                             tr("{n} declara como testigo. Habla despacio y no se contradice: {que}.")],
    "frases_testigo_sobornado": [tr("Sube al estrado {n}. «La verdad es que no me acuerdo bien. Era de noche, y yo estaba lejos». La fiscal resopla."),
                                 tr("{n} declara que ya no lo tiene nada claro. La fiscal le recuerda lo que dijo en comisaría; {n} se encoge de hombros.")],
    "frases_testigo_asustado": [tr("Sube al estrado {n}, con la cara blanca y sin mirarte. «No vi nada. Me confundí»."),
                                tr("{n} se retracta de todo con un hilo de voz. No levanta la vista del suelo.")],
    "frases_juez_nota": [tr("{juez} mira al testigo, te mira a ti y pide que conste en acta. Manda investigar si alguien le ha presionado.")],
    "frases_juicio_declarar": [tr("{juez} se dirige a ti: «Acusado, ¿cómo se declara?»")],
    "frases_culpable": [tr("«Culpable, señoría». Tu abogado asiente: con la conformidad, la fiscal rebaja lo que pide.")],
    "frases_inocente": [tr("«Inocente, señoría». Se oye un murmullo en la sala.")],
    "frases_silencio": [tr("No dices nada. Tu abogado habla por ti: «Mi cliente se acoge a su derecho a no declarar»."
                           )],
    "frases_ultima": [tr("«¿Tiene algo que decir antes de que el juicio quede visto para sentencia?»")],
    "frases_perdon": [tr("Pides perdón a la sala. No sabes si te creen, pero lo dices de verdad.")],
    "frases_sentencia_absuelto": [tr("{juez} lee la sentencia: «Se absuelve al acusado por falta de pruebas». Tu abogado te da una palmada en la espalda.")],
    "frases_sentencia_condena": [tr("{juez} lee la sentencia: «Se condena al acusado a {dias} de prisión, a cumplir en el centro penitenciario de Monteferro»."
                                    )],
    "frases_sentencia_multa": [tr("{juez} lee la sentencia: la pena es tan corta que se cambia por una multa de {euros}.")],
    "frases_sentencia_cumplida": [tr("Con los días que ya has pasado en prisión provisional, la condena está cumplida. Quedas en libertad.")],
    "frases_fianza_devuelta": [tr("Te devuelven la fianza: {euros}.")],
    # la cárcel
    "frases_ingreso": [tr("El furgón para delante de la Prisión de Monteferro. La cancela se abre, se cierra detrás de ti y el ruido se te mete en el estómago."),
                       tr("Cacheo, ducha fría, un chándal gris y una bolsa con una toalla, una pastilla de jabón y un rollo de papel."),
                       tr("Un funcionario te lleva por la galería hasta tu celda. Las puertas metálicas se cierran a lo lejos, una detrás de otra.")],
    "frases_ingreso_dani": [tr("El funcionario de la puerta te reconoce: «Roca. Pensé que no te volvería a ver por aquí». Tres años aquí dentro, y has vuelto.")],
    "frases_ingreso_otra": [tr("El funcionario de la puerta te mira la ficha: «Otra vez aquí. Ya conoces el camino».")],
    "frases_celda": [tr("Compartes celda con {n}, a quien llaman {apodo}. {desc}")],
    "frases_despertar": [tr("A las ocho, el timbre y el recuento: cada uno de pie junto a su puerta mientras el funcionario pasa con la lista.")],
    "frases_dormir": [tr("Se apagan las luces de la galería. Alguien tose dos celdas más allá; alguien llora bajito. Al final te duermes.")],
    "frases_esperar": [tr("Esperas en la celda hasta las {hora}, mirando el techo.")],
    "frases_patio": [tr("Sales al patio. Un balón que bota contra el muro, unas pesas que caen sobre el cemento y los corrillos de siempre, cada uno en su esquina.")],
    "frases_comedor": [tr("Haces la fila con la bandeja. Lentejas, un trozo de pan y una pieza de fruta. Te sientas donde puedes."),
                       tr("En el comedor, el ruido de las bandejas y las cucharas. Hoy hay arroz con algo que dicen que es pollo.")],
    "frases_comedor_postre": [tr("{n} te mira la bandeja: «¿Te vas a comer ese flan?»")],
    "frases_taller": [tr("En el taller montáis pinzas de la ropa para una empresa de fuera. Cuatro horas de clic, clic, clic."),
                      tr("Hoy toca el taller de carpintería: lijas tablas para unos bancos del ayuntamiento."),
                      tr("En el taller de costura se cosen bolsas de tela. El encargado pasa y te corrige la puntada sin enfadarse.")],
    "frases_taller_paga": [tr("Al acabar, el encargado apunta tus horas: {euros} más en tu peculio.")],
    "frases_certificado": [tr("El encargado del taller te firma un certificado: buena conducta y horas de trabajo en el taller. Fuera, en una entrevista de trabajo, te abrirá alguna puerta.")],
    "frases_favor_pillado": [tr("Un funcionario te pilla en mitad del favor. Parte de conducta y una mirada que dice que te tiene fichad[o|a].")],
    "frases_pelea_provoca": [tr("{n} se te planta delante y te empuja contra la valla: «Esta esquina es nuestra»."),
                             tr("{n} te tira la bandeja de un manotazo y espera a ver qué haces. Todo el patio se calla.")],
    "frases_pelea_gana": [tr("{n} acaba en el suelo. Nadie te dice nada, pero desde hoy en el patio te miran de otra manera.")],
    "frases_pelea_pierde": [tr("Acabas en el suelo con la boca sangrando. {n} se aleja riéndose con los suyos.")],
    "frases_pelea_funcionarios": [tr("Suena el silbato y llegan los funcionarios corriendo. Os separan a empujones.")],
    "frases_aislamiento": [tr("Parte disciplinario: {dias} en aislamiento. Una celda sola, una hora de patio sola y nada que hacer.")],
    "frases_aviso_funcionario": [tr("Levantas la mano y llamas al funcionario. {n} se aparta, pero los del patio han visto quién ha avisado.")],
    "frases_apartarte": [tr("Te apartas sin decir nada. {n} se ríe, y otros también.")],
    "frases_banda": [tr("{n} habla con los suyos. Desde hoy eres de {banda}: te cubren las espaldas y esperan que tú cubras las suyas.")],
    "frases_visita_nadie": [tr("Esperas en el locutorio toda la hora de visitas. Nadie ha venido a verte.")],
    "frases_visita_entrada": [tr("Te sientas al otro lado del cristal y descuelgas el telefonillo.")],
    "frases_visita_pareja": [tr("{n} se sienta al otro lado del cristal y pone la mano contra él. «Te echo de menos. Aguanta, que esto se acaba»."),
                             tr("{n} ha venido. Te cuenta cosas de fuera, pequeñas, para que no se te olvide cómo es.")],
    "frases_visita_amigo": [tr("{n} ha venido a verte. «Menuda pinta. ¿Te tratan bien?» Os reís, aunque no tenga gracia."),
                            tr("{n} te trae noticias del barrio y te promete que a la salida te invita a algo.")],
    "frases_visita_familia": [tr("{n} ha venido a verte. Habláis de cosas de casa, y al despedirse te dice que se cuida.")],
    "frases_visita_dinero": [tr("Te han dejado {euros} en el peculio para el economato.")],
    "frases_redencion": [tr("Con el taller y tu buena conducta, la junta te descuenta días: ya llevas {dias} redimidos.")],
    "frases_salida": [tr("Te devuelven tu ropa en una bolsa de plástico y el dinero del peculio. La cancela se abre y te deja fuera, con el viento de la sierra en la cara.")],
    "frases_salida_dani": [tr("Otra vez esta puerta. La primera vez te prometiste que no volverías. Esta vez, quizá, lo cumplas.")],
    # la fuga
    "frases_fuga_alarma": [tr("Suena la alarma de la prisión. Los focos barren el muro y los perros ladran en la galería.")],
    "frases_fuga_exito": [tr("Estás fuera. Corres monte abajo sin mirar atrás. En unos minutos, toda la policía de la sierra te buscará.")],
    "frases_fuga_fracaso": [tr("Te cogen. Esposas, gritos, una celda de aislamiento y un parte que te añade {dias} a la condena.")],
    "frases_fugado_control": [tr("Una patrulla te mira dos veces: tu cara está en la lista de fugados. Te buscan.")],
    "frases_entrega": [tr("Te entregas. Te esposan sin violencia y te devuelven a Monteferro a cumplir lo que te quedaba.")],
    # los contactos
    "frases_contacto_llama": [tr("Te llama {n}, de la cárcel: «Tengo algo para ti. Ya sabes dónde encontrarme». Lo tienes en el móvil, en Vida, en El juicio y la cárcel.")],
    "frases_contacto_banda": [tr("{n} entra en {banda}: «Dentro me cubriste. Ahora te cubro yo»."
                                 )],
    "frases_contacto_encargo": [tr("{n} te pasa un encargo: lo ha oído en el patio, de boca de alguien que ya ha salido.")],
    "frases_estigma": [tr("En la entrevista te preguntan qué has hecho este último tiempo. Cuando dices que vienes de la cárcel, se hace un silencio.")],
})

CARGOS = {}            # tipo de cargo -> {"id", "nombre", "dias", "prueba"}
TIPOS_CARGO = ("resistencia", "delitos", "armas", "mercancia", "robados", "helicoptero", "obstruccion", "amenazas", "rebeldia", "fuga")
ABOGADOS = []          # [{"id", "nombre", "precio", "rebaja", "absolucion", "desc", "defensa": [...]}]
JUECES = []            # [{"id", "nombre", "genero", "factor", "desc"}]
JUZGADOS = []          # [{"id", "lugar", "nombre"}]
PRESOS = []            # [{"id", "nombre", "apodo", "genero", "caracter", "banda", "oficio", "desc", "charla", "favores", "conoce", "reencuentro"}]
BANDAS = []            # [{"id", "nombre", "desc", "rival"}]
PLANES = []            # [{"id", "nombre", "preso", "desc", "pasos": [{"texto", "opciones": [{"texto", "riesgo", "bien", "mal"}]}]}]
FAMILIAS = []          # [{"id", "personaje", "nombre", "frases"}]
OFICIOS = ("", "fuga", "encargos", "banda")
CARACTERES_TESTIGO = ("valiente", "normal", "miedoso")
PRISION = "mf_prision"  # el lugar del mapa que es la cárcel: la de Monteferro, donde Dani pasó tres años


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def configurar(datos):
    CARGOS.clear()
    for d in datos.get("cargos_justicia") or []:
        if isinstance(d, dict) and d.get("id") in TIPOS_CARGO:
            CARGOS[d["id"]] = {"id": d["id"], "nombre": str(d.get("nombre") or d["id"]), "dias": max(0.0, _num(d.get("dias"), 1.0)),
                               "prueba": str(d.get("prueba") or "")}
    for t in TIPOS_CARGO:                  # lo que falte en los datos, con lo de serie
        CARGOS.setdefault(t, dict(_CARGOS_SERIE[t], id=t))
    ABOGADOS.clear()
    for d in datos.get("abogados") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            ABOGADOS.append({"id": str(d["id"]), "nombre": str(d["nombre"]), "precio": max(0, int(_num(d.get("precio"), 0))),
                             "rebaja": max(0.0, min(90.0, _num(d.get("rebaja"), 0))), "absolucion": max(0.0, min(90.0, _num(d.get("absolucion"), 0))),
                             "desc": str(d.get("desc") or ""), "defensa": _textos(d.get("defensa"))})
    if not ABOGADOS:
        ABOGADOS.append({"id": "oficio", "nombre": tr("la abogada de oficio"), "precio": 0, "rebaja": 0.0, "absolucion": 0.0, "desc": "", "defensa": []})
    JUECES.clear()
    for d in datos.get("jueces") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            JUECES.append({"id": str(d["id"]), "nombre": str(d["nombre"]), "genero": "h" if d.get("genero") == "h" else "m",
                           "factor": max(10.0, min(300.0, _num(d.get("factor"), 100))), "desc": str(d.get("desc") or "")})
    if not JUECES:
        JUECES.append({"id": "jueza", "nombre": tr("la jueza de guardia"), "genero": "m", "factor": 100.0, "desc": ""})
    JUZGADOS.clear()
    for d in datos.get("juzgados") or []:
        if isinstance(d, dict) and d.get("id") and d.get("lugar"):
            JUZGADOS.append({"id": str(d["id"]), "lugar": str(d["lugar"]), "nombre": str(d.get("nombre") or d["lugar"])})
    PRESOS.clear()
    for d in datos.get("presos") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            PRESOS.append({"id": str(d["id"]), "nombre": str(d["nombre"]), "apodo": str(d.get("apodo") or d["nombre"]),
                           "genero": "m" if d.get("genero") == "m" else "h", "caracter": str(d.get("caracter") or ""),
                           "banda": str(d.get("banda") or ""), "oficio": d.get("oficio") if d.get("oficio") in OFICIOS else "",
                           "desc": str(d.get("desc") or ""), "charla": _textos(d.get("charla")), "favores": _textos(d.get("favores")),
                           "conoce": str(d.get("conoce") or ""), "reencuentro": _textos(d.get("reencuentro"))})
    BANDAS.clear()
    for d in datos.get("bandas_carcel") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            BANDAS.append({"id": str(d["id"]), "nombre": str(d["nombre"]), "desc": str(d.get("desc") or ""), "rival": str(d.get("rival") or "")})
    PLANES.clear()
    for d in datos.get("planes_fuga") or []:
        if not isinstance(d, dict) or not d.get("id"):
            continue
        pasos = []
        for s in d.get("pasos") or []:
            if not isinstance(s, dict) or not s.get("texto"):
                continue
            ops = [{"texto": str(o["texto"]), "riesgo": max(0.0, min(100.0, _num(o.get("riesgo"), 20))), "bien": str(o.get("bien") or ""), "mal": str(o.get("mal") or "")}
                   for o in (s.get("opciones") or []) if isinstance(o, dict) and o.get("texto")]
            if ops:
                pasos.append({"texto": str(s["texto"]), "opciones": ops})
        if pasos:
            PLANES.append({"id": str(d["id"]), "nombre": str(d.get("nombre") or d["id"]), "preso": str(d.get("preso") or ""), "desc": str(d.get("desc") or ""), "pasos": pasos})
    FAMILIAS.clear()
    for d in datos.get("familias_carcel") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            FAMILIAS.append({"id": str(d["id"]), "personaje": str(d.get("personaje") or ""), "nombre": str(d["nombre"]), "frases": _textos(d.get("frases"))})


_CARGOS_SERIE = {
    "resistencia": {"nombre": tr("resistencia y desobediencia a los agentes, con búsqueda de nivel {n}"), "dias": 1.0,
                    "prueba": tr("El atestado: te persiguieron con búsqueda de nivel {n} hasta que te cogieron.")},
    "delitos": {"nombre": "{n}", "dias": 0.15, "prueba": ""},
    "armas": {"nombre": tr("tenencia ilícita de armas: {n}"), "dias": 1.0, "prueba": tr("Las armas que te requisaron: {n}.")},
    "mercancia": {"nombre": tr("tráfico, con {n} unidades de mercancía"), "dias": 0.1, "prueba": tr("La mercancía que llevabas encima: {n} unidades, en una bolsa precintada.")},
    "robados": {"nombre": tr("receptación de {n} objetos robados"), "dias": 0.5, "prueba": tr("Lo robado que llevabas en la mochila: {n} objetos, con sus denuncias.")},
    "helicoptero": {"nombre": tr("daños a {n} helicópteros de la policía"), "dias": 4.0, "prueba": tr("Las fotos de los restos de {n} helicópteros de la policía.")},
    "obstruccion": {"nombre": tr("intento de comprar a un testigo"), "dias": 3.0, "prueba": tr("El sobre con el dinero que le diste a un testigo, con tus huellas.")},
    "amenazas": {"nombre": tr("amenazas a un testigo"), "dias": 3.0, "prueba": tr("La denuncia del testigo al que amenazaste.")},
    "rebeldia": {"nombre": tr("no presentarte a tu juicio"), "dias": 2.0, "prueba": tr("La orden de busca y captura por no presentarte al juicio.")},
    "fuga": {"nombre": tr("quebrantamiento de condena: la fuga"), "dias": 10.0, "prueba": tr("El informe de la prisión sobre tu fuga.")},
}
for _t in TIPOS_CARGO:
    CARGOS[_t] = dict(_CARGOS_SERIE[_t], id=_t)


def activo(p):
    """¿Va el juicio y la cárcel en esta partida? Solo sin conexión: en un servidor la detención es la de siempre."""
    return bool(p.cfg["justicia_carcel"]) and not p.en_servidor


def hueco(texto, **kw):
    from .ajustes import quien_es
    for k, v in kw.items():
        texto = texto.replace("{" + k + "}", str(v))
    return quien_es(texto)


def euros_txt(n):
    return tr("1 euro") if int(n) == 1 else tr("{n} euros").format(n=int(n))


def dias_txt(n):
    n = int(n)
    return tr("1 día") if n == 1 else tr("{n} días").format(n=n)


def lista_txt(cosas):
    cosas = [c for c in cosas if c]
    if not cosas:
        return ""
    return cosas[0] if len(cosas) == 1 else ", ".join(cosas[:-1]) + tr(" y ") + cosas[-1]


def preso_def(ident):
    return next((x for x in PRESOS if x["id"] == ident), None)


def banda_def(ident):
    return next((x for x in BANDAS if x["id"] == ident), None)


def abogado_def(ident):
    return next((x for x in ABOGADOS if x["id"] == ident), None)


def juez_def(ident):
    return next((x for x in JUECES if x["id"] == ident), JUECES[0] if JUECES else None)


def es_juzgado(p, l):
    """¿Este lugar es el de los juzgados, con la opción encendida? Entonces abre su menú."""
    return l is not None and activo(p) and any(z["lugar"] == l.id for z in JUZGADOS)


class Justicia:
    """Mixin de Partida."""

    def justicia_iniciar(self):
        self._jus_bucle = None              # el ambiente de la galería mientras estás dentro
        self._jus_menu = None               # el menú de la cárcel, si está abierto
        self._jus_pausa = False             # Escape en el menú de la cárcel: el menú de pausa, una vez

    def es_juzgado_activo(self, l):
        """¿Este lugar abre el menú de los juzgados? Para el aviso de «Pulsa Intro para entrar»."""
        return es_juzgado(self, l)

    # ------------------------------------------------------------------ el estado guardado
    def jus(self):
        d = self.j.justicia
        if not isinstance(d, dict):
            d = self.j.justicia = {}
        d.setdefault("causa", None)          # la causa pendiente de juicio
        d.setdefault("preso", None)          # si estás dentro: la condena, la conducta, el peculio...
        d.setdefault("fugado", None)         # {"dias": lo que te quedaba, "dia": el de la fuga}
        d.setdefault("contactos", [])        # los presos que te dejaron su contacto
        d.setdefault("trato", {})            # {preso: confianza}, que se guarda de una vez para otra
        d.setdefault("sumario", [])          # los delitos que te han visto cometer estos días: {"t", "p", "d"}
        d.setdefault("salida", -999)         # el día que saliste por última vez
        d.setdefault("certificado", False)   # el certificado del taller, para las entrevistas de trabajo
        d.setdefault("condenas", 0)
        d.setdefault("ingresos", 0)
        d.setdefault("encargo", -999)
        d.setdefault("aviso", -999)
        d.setdefault("control", None)        # [día, minuto] del control que puede reconocerte si estás fugad[o|a]
        d.setdefault("n", 0)
        return d

    def jus_preso(self):
        return self.jus().get("preso") if activo(self) else None

    def jus_causa(self):
        return self.jus().get("causa") if activo(self) else None

    def jus_tras_rebobinar(self, actual, copia):
        """Al reintentar una misión, el jugador vuelve a como estaba al empezarla o en el punto de control, pero lo de la
        justicia no se deshace: la causa, la cárcel, la fuga y el sumario son los de ahora («actual»). Solo la fianza
        pagada después de la copia se da por devuelta, porque el dinero ya vuelve con la copia: si no, se cobraría dos
        veces al acabar el juicio."""
        self.j.justicia = actual
        c = actual.get("causa") if isinstance(actual, dict) else None
        if c and c.get("pagada"):
            antes = ((copia.get("justicia") or {}).get("causa") or {}) if isinstance(copia, dict) else {}
            c["pagada"] = min(int(c["pagada"]), int(antes.get("pagada", 0) or 0)) if antes.get("id") == c.get("id") else 0

    def jus_buscado(self):
        """¿Te busca la justicia aunque no te busque una patrulla? Fugad[o|a] o en rebeldía: no hay multa que lo arregle."""
        d = self.jus()
        c = d.get("causa")
        return activo(self) and (bool(d.get("fugado")) or bool(c and c.get("situacion") == "rebelde"))

    # ------------------------------------------------------------------ lo que se apunta mientras juegas
    def jus_apuntar(self, texto, puntos):
        """Un delito que alguien ha visto: entra en el sumario por si te detienen estos días (combate.delito)."""
        if not activo(self) or not texto or puntos <= 0:
            return
        s = self.jus()["sumario"]
        s.append({"t": str(texto), "p": round(float(puntos), 2), "d": self.dia})
        del s[:-30]

    def _jus_sumario(self):
        dias = AJ.entero("sumario_dias")
        return [x for x in self.jus()["sumario"] if isinstance(x, dict) and x.get("d", -999) >= self.dia - dias]

    # ------------------------------------------------------------------ la detención
    def jus_aplica(self, nivel):
        """¿Esta detención va al juez? Con la opción, una detención grave; y cualquiera si estás fugad[o|a], en rebeldía o
        esperando juicio en libertad con una grave."""
        if not activo(self):
            return False
        from . import epocas
        if epocas.en_otra(self):                                 # en 1929 no hay juez de hoy ni Monteferro: la detención es la de allí (1.8.4)
            return False
        d = self.jus()
        if d.get("fugado") or (d.get("causa") and d["causa"].get("situacion") == "rebelde"):
            return True
        return nivel >= AJ.entero("nivel_juicio")

    def jus_armar_causa(self, nivel, armas=(), requisado=0, robados=0, helicopteros=0):
        """La causa, con lo que de verdad ha pasado: cada cargo con los días que vale y la prueba que lo sostiene."""
        cargos, pruebas = [], []

        def cargo(tipo, n, cuenta=1.0, texto=None):
            c = CARGOS[tipo]
            dias = c["dias"] * cuenta
            cargos.append({"id": tipo, "t": hueco(texto or c["nombre"], n=n), "d": round(dias, 2)})
            if c.get("prueba"):
                pruebas.append(hueco(c["prueba"], n=n))
        if nivel >= 1:
            cargo("resistencia", nivel, nivel)
        sumario = self._jus_sumario()
        vistos = []
        for x in sumario:
            if x["t"] not in vistos:
                vistos.append(x["t"])
        puntos = sum(float(x.get("p", 0)) for x in sumario)
        if vistos:
            cargo("delitos", lista_txt(vistos[:4]), min(puntos, 60.0))
        if armas:
            cargo("armas", lista_txt(list(armas)), len(armas))
        if requisado:
            cargo("mercancia", requisado, requisado)
        if robados:
            cargo("robados", robados, robados)
        if helicopteros:
            cargo("helicoptero", helicopteros, helicopteros)
        testigos = []
        if vistos:
            usados = set()
            for _ in range(min(AJ.entero("testigos_max"), 1 + nivel // 2)):
                g = random.choice("hm")
                nombre = f"{random.choice(G.nombres(g))} {random.choice(G.lista('apellidos'))}"
                if nombre in usados:
                    continue
                usados.add(nombre)
                testigos.append({"n": nombre, "g": g, "caracter": random.choice(CARACTERES_TESTIGO), "que": random.choice(vistos), "estado": "firme"})
        self.jus()["sumario"] = []
        self._jus_indicios = self.pc_para_causa()               # lo que encontró la policía: huellas, casquillos, cámaras, el coche (pruebas_crimen.py)
        pruebas += self._jus_indicios
        return cargos, pruebas, testigos

    def jus_fianza(self, nivel):
        j = self.j
        base = AJ("fianza_base") + AJ("fianza_nivel") * max(0, nivel - 2)
        return int(round((base + (j.dinero + j.banco) * AJ("fianza_pct") / 100.0) / 10.0) * 10)

    def jus_juzgado(self, mapa=None):
        """Los juzgados de esta localidad, o los primeros que haya (los de Puerto Bravo)."""
        mapa = mapa or self.mundo.id
        for z in JUZGADOS:
            l = self.lug(z["lugar"])
            if l is not None and l.mapa == mapa:
                return z, l
        for z in JUZGADOS:
            l = self.lug(z["lugar"])
            if l is not None:
                return z, l
        return None, None

    def jus_tras_detencion(self, comisaria, nivel, armas, requisado, robados, helicopteros, fin):
        """Te han detenido con la opción encendida y la detención es grave (combate.detener). Lo de la comisaría ya está
        hecho (las armas y lo requisado); falta la noche en el calabozo y el juez de guardia, o la cárcel derecha."""
        from . import menus_justicia as MJ
        d = self.jus()
        nombres = [self.armas_d[a]["nombre"] for a in armas if a in self.armas_d]
        cargos, pruebas, testigos = self.jus_armar_causa(nivel, nombres, requisado, robados, helicopteros)
        self.j.stats["juicios_detenciones"] = self.j.stats.get("juicios_detenciones", 0) + 1
        texto = AJ.frase("frases_calabozo", comisaria=comisaria.nombre)
        if d.get("fugado"):                                     # te cogen fugad[o|a]: a cumplir lo que quedaba, y algo más
            f = d["fugado"]
            d["fugado"] = None
            dias = int(f.get("dias", 0)) + AJ.entero("fuga_dias_extra") + int(round(sum(c["d"] for c in cargos)))
            texto += " " + tr("Al tomarte las huellas salta la alarma: eres una persona fugada. No habrá juicio: vuelves a Monteferro a cumplir lo que te quedaba, con {dias} más por la fuga.").format(
                dias=dias_txt(AJ.entero("fuga_dias_extra")))

            def a_la_carcel():
                fin()
                self.jus_ingresar(dias, preventiva=False)
            return self.app.abrir(MJ.dialogo(self, texto, a_la_carcel))
        c = d.get("causa")
        if c and c.get("situacion") in ("rebelde", "libertad"):     # ya había una causa: los cargos nuevos se suman y no hay fianza
            c["cargos"] += cargos
            c["pruebas"] += pruebas
            c["testigos"] += testigos
            c["indicios"] = int(c.get("indicios", 0)) + len(getattr(self, "_jus_indicios", []))
            c["nivel"] = max(int(c.get("nivel", 0)), nivel)
            if c["situacion"] == "rebelde":
                texto += " " + AJ.frase("frases_rebelde_detenido")
            else:
                texto += " " + AJ.frase("frases_revocada")
                c["pagada"] = 0                                 # la fianza se pierde
            c["situacion"] = "preventiva"
            c["juicio"] = self.dia + AJ.entero("rebelde_juicio_dias")

            def a_preventiva():
                fin()
                self.jus_ingresar(0, preventiva=True)
            return self.app.abrir(MJ.dialogo(self, texto, a_preventiva))
        d["n"] = int(d.get("n", 0)) + 1
        z, _l = self.jus_juzgado(comisaria.mapa)
        juez = random.choice(JUECES)
        fiscal_g = random.choice("hm")
        d["causa"] = {"id": d["n"], "dia": self.dia, "nivel": nivel, "comisaria": comisaria.nombre, "cargos": cargos, "pruebas": pruebas,
                      "testigos": testigos, "fianza": self.jus_fianza(nivel), "situacion": "guardia", "juicio": self.dia + AJ.entero("juicio_dias"),
                      "abogado": "", "juez": juez["id"], "juzgado": z["id"] if z else "",
                      "fiscal": f"{random.choice(G.nombres(fiscal_g))} {random.choice(G.lista('apellidos'))}", "pagada": 0,
                      "indicios": len(getattr(self, "_jus_indicios", []))}

        def guardia():
            fin()
            MJ.juez_de_guardia(self)
        self.app.abrir(MJ.dialogo(self, texto, guardia))

    def jus_pide(self, c=None, culpable=False):
        """Los días que pide la fiscal, y los que te caerían, según los cargos, la jueza y tu abogado."""
        c = c or self.jus_causa()
        base = sum(float(x.get("d", 0)) for x in c["cargos"])
        juez = juez_def(c.get("juez"))
        base *= (juez["factor"] if juez else 100.0) / 100.0
        rebaja, _abs = self.jus_defensa(c)
        pena = base * (1 - rebaja / 100.0) * self.pc_factor_pena(c)      # sin pruebas ni testigos, la pena baja (pruebas_crimen.py)
        pena *= self.po_factor_pena(c)                           # un favor de quien puede ayudarte en el juicio (poder.py)
        if culpable:
            pena *= AJ("conformidad_pct") / 100.0
        return min(AJ("pena_max"), base), min(AJ("pena_max"), pena)

    def jus_defensa(self, c):
        """Lo que rebaja la pena tu abogado y lo que suma a la absolución. Si en la vida honrada ya tienes abogado de
        confianza, te defiende él, y suma lo suyo al de oficio."""
        a = abogado_def(c.get("abogado")) or abogado_def("oficio") or ABOGADOS[0]
        rebaja, absol = a["rebaja"], a["absolucion"]
        if c.get("abogado") == "confianza":
            rebaja, absol = AJ("confianza_rebaja"), AJ("confianza_absolucion")
        elif c.get("abogado") == "banda":                        # el abogado de la banda (tratos_hampa.py)
            rebaja, absol = self.sis.tratos_hampa.defensa()
        return rebaja, absol

    def jus_abogado_nombre(self, c):
        if c.get("abogado") == "confianza":
            return tr("tu abogado de confianza")
        if c.get("abogado") == "banda":
            return self.sis.tratos_hampa.abogado_nombre()
        a = abogado_def(c.get("abogado")) or abogado_def("oficio") or ABOGADOS[0]
        return a["nombre"]

    def jus_absolucion(self, c):
        """Probabilidad, por ciento, de que te absuelvan si te declaras inocente."""
        _r, absol = self.jus_defensa(c)
        fuera = sum(1 for t in c["testigos"] if t.get("estado") in ("sobornado", "asustado"))
        firmes = sum(1 for t in c["testigos"] if t.get("estado") == "firme")
        p = AJ("absolucion_base") + absol + fuera * AJ("absolucion_testigo") - (len(c["pruebas"]) + firmes) * AJ("absolucion_prueba")
        p += self.pc_absolucion(c, firmes)                       # las pruebas del crimen pesan como testigos; sin nada, mejor (pruebas_crimen.py)
        p += self.po_absolucion(c)                               # un favor de quien puede ayudarte en el juicio (poder.py)
        return max(0.0, min(AJ("absolucion_max"), p))

    def jus_sentencia(self, c, culpable=False, perdon=False, rng=random):
        """El fallo: ("absuelto", 0), ("multa", euros), ("carcel", días). Inocente: puede absolverte; si no, te cae algo más."""
        if not culpable and rng.random() * 100 < self.jus_absolucion(c):
            return "absuelto", 0
        _pide, pena = self.jus_pide(c, culpable)
        if not culpable:
            pena *= AJ("inocente_pct") / 100.0
        if perdon:
            pena *= AJ("perdon_pct") / 100.0
        pena = min(AJ("pena_max"), pena)
        if pena < AJ("pena_minima"):
            return "multa", int(max(1, round(pena * AJ("multa_dia") / 10.0)) * 10)
        return "carcel", int(math.ceil(pena))

    # ------------------------------------------------------------------ la fianza y el abogado
    def jus_cobrar(self, n):
        """Del bolsillo y, si no llega, del banco: la fianza y el abogado se pagan con transferencia. True si se ha podido."""
        j = self.j
        if j.dinero + j.banco < n:
            self.app.son("error")
            self.decir(tr("No te llega: entre el bolsillo y el banco tienes {n}.").format(n=euros_txt(j.dinero + j.banco)), True)
            return False
        del_bolsillo = min(j.dinero, n)
        j.dinero -= del_bolsillo
        j.banco -= n - del_bolsillo
        self.son("dinero", cat="interfaz")
        return True

    def jus_contratar(self, ident):
        c = self.jus_causa()
        if c is None:
            return False
        if ident == "confianza":
            if not self.hon_abogado():
                return False
            c["abogado"] = "confianza"
        elif ident == "banda":                                   # dice él mismo cómo te saca (tratos_hampa.py)
            return self.sis.tratos_hampa.abogado_en_causa(c)
        else:
            a = abogado_def(ident)
            if a is None or (a["precio"] and not self.jus_cobrar(a["precio"])):
                return False
            c["abogado"] = a["id"]
        self.decir(AJ.frase("frases_abogado", abogado=self.jus_abogado_nombre(c)))
        return True

    def jus_pagar_fianza(self):
        c = self.jus_causa()
        if c is None or not self.jus_cobrar(int(c["fianza"])):
            return False
        c["pagada"] = int(c["fianza"])
        c["situacion"] = "libertad"
        self.j.stats["fianzas"] = self.j.stats.get("fianzas", 0) + 1
        return True

    def jus_juicio_cuando(self, c=None):
        c = c or self.jus_causa()
        z = next((x for x in JUZGADOS if x["id"] == c.get("juzgado")), JUZGADOS[0] if JUZGADOS else None)
        from .iglesias import hora_dicha
        return self.fecha_txt(c["juicio"]), hora_dicha(AJ.entero("juicio_hora") * 60), (z["nombre"] if z else tr("los juzgados"))

    # ------------------------------------------------------------------ los testigos
    def jus_sobornar(self, t):
        c = self.jus_causa()
        precio = int(AJ("soborno_testigo") * max(1, int(c.get("nivel", 3))))
        if t.get("estado") != "firme" or not self.jus_cobrar(precio):
            return None
        self.j.stats["testigos_comprados"] = self.j.stats.get("testigos_comprados", 0) + 1
        if random.random() * 100 < AJ("soborno_pillado"):
            t["estado"] = "denuncio"
            self._jus_cargo_nuevo("obstruccion")
            self.cambiar_ciudadania(-4)
            self.poner_busqueda(AJ.entero("obstruccion_estrellas"))
            return AJ.frase("frases_soborno_pillado", n=t["n"])
        t["estado"] = "sobornado"
        return AJ.frase("frases_soborno_ok", n=t["n"])

    def jus_intimidar(self, t):
        if t.get("estado") != "firme":
            return None
        if self.j.reputacion < AJ("intimidar_fama"):
            self.app.son("error")
            return tr("En la calle nadie te teme todavía: {n} no se va a asustar. Hace falta más fama.").format(n=t["n"])
        self.j.stats["testigos_amenazados"] = self.j.stats.get("testigos_amenazados", 0) + 1
        self.cambiar_ciudadania(-3)
        prob = AJ("intimidar_" + t["caracter"]) if t.get("caracter") in CARACTERES_TESTIGO else AJ("intimidar_normal")
        if random.random() * 100 < prob:
            t["estado"] = "asustado"
            return AJ.frase("frases_intimidar_ok", n=t["n"])
        t["estado"] = "denuncio"
        self._jus_cargo_nuevo("amenazas")
        self.poner_busqueda(AJ.entero("obstruccion_estrellas"))
        return AJ.frase("frases_intimidar_no", n=t["n"])

    def _jus_cargo_nuevo(self, tipo, n=""):
        c = self.jus_causa()
        if c is None:
            return
        k = CARGOS[tipo]
        c["cargos"].append({"id": tipo, "t": hueco(k["nombre"], n=n), "d": k["dias"]})
        if k.get("prueba"):
            c["pruebas"].append(hueco(k["prueba"], n=n))

    # ------------------------------------------------------------------ el juicio
    def jus_puede_juicio(self):
        """¿Se puede entrar ya al juicio? Devuelve ("", minutos que faltan) o (por qué no, 0)."""
        c = self.jus_causa()
        if c is None or c.get("situacion") != "libertad":
            return tr("No tienes ningún juicio pendiente en libertad."), 0
        hora = AJ.entero("juicio_hora") * 60
        if self.dia < c["juicio"]:
            f, h, z = self.jus_juicio_cuando(c)
            return tr("Tu juicio es el {dia} a las {hora}.").format(dia=f, hora=h), 0
        if self.reloj < AJ.entero("juicio_abre") * 60:
            return tr("Los juzgados aún no han abierto."), 0
        return "", max(0.0, hora - self.reloj)

    def jus_fallo(self, c, veredicto, dias, culpable):
        """Lo que pasa tras la sentencia: la fianza que se devuelve, el antecedente y la cárcel si toca. Devuelve el texto."""
        d, j = self.jus(), self.j
        partes = []
        if c.get("pagada"):
            j.dinero += int(c["pagada"])
            partes.append(AJ.frase("frases_fianza_devuelta", euros=euros_txt(c["pagada"])))
            c["pagada"] = 0
        principal = c["cargos"][0]["t"] if c.get("cargos") else tr("lo que pasó")
        j.stats["juicios"] = j.stats.get("juicios", 0) + 1
        preso = d.get("preso")
        if veredicto == "absuelto":
            j.stats["absoluciones"] = j.stats.get("absoluciones", 0) + 1
            d["causa"] = None
            self.cambiar_ciudadania(1)
            if preso:
                self.jus_liberar(silencio=True)
            return " ".join(partes)
        d["condenas"] = int(d.get("condenas", 0)) + 1
        if veredicto == "multa":
            pagado = min(j.dinero, int(dias))
            j.dinero -= pagado
            self.hon_antecedente(1 if culpable else 2, tr("Condena a una multa por {cargo}").format(cargo=principal))
            d["causa"] = None
            if preso:
                self.jus_liberar(silencio=True)
            return " ".join(partes)
        grave = dias >= AJ("grave_dias")
        a = self.hon_antecedente(3 if grave else 2, tr("Condena de {dias} de prisión por {cargo}").format(dias=dias_txt(dias), cargo=principal))
        if a is not None:
            a["c"] += AJ.entero("caduca_carcel")                    # haber estado en la cárcel tarda más en caducar
        d["causa"] = None
        if preso:
            cumplidos = self.dia - int(preso.get("desde", self.dia))
            if cumplidos >= dias:
                partes.append(AJ.frase("frases_sentencia_cumplida"))
                self.jus_liberar(silencio=True)
            else:
                preso["preventiva"] = False
                preso["dias"] = int(dias)
        return " ".join(partes)

    # ------------------------------------------------------------------ la cárcel
    def jus_ingresar(self, dias, preventiva=False):
        """Entras en Monteferro: con una condena de tantos días o en prisión provisional hasta el juicio."""
        from . import menus_justicia as MJ
        d, j = self.jus(), self.j
        d["ingresos"] = int(d.get("ingresos", 0)) + 1
        j.stats["ingresos_prision"] = j.stats.get("ingresos_prision", 0) + 1
        companeros = self.jus_presos_modulo()
        celda = random.choice(companeros)["id"] if companeros else ""
        dani = next((x for x in companeros if x.get("conoce") and x["conoce"] == j.personaje), None)
        if dani:                                                # a Dani le toca su compañero de entonces, si está
            celda = dani["id"]
        d["preso"] = {"desde": self.dia, "dias": int(dias), "preventiva": bool(preventiva), "conducta": AJ("conducta_inicial"), "redimidos": 0.0,
                      "taller_dia": -1, "taller_dias": 0, "celda": celda, "banda": "", "aislado": -1, "peculio": 0, "hoy": {}, "visita": -1, "incidente": -1}
        self._jus_a_la_carcel()
        self.sis.prision_fuera.entras()
        MJ.ingreso(self)

    def _jus_a_la_carcel(self):
        """El cuerpo va a Monteferro, a la puerta de la prisión: así, al salir, sales por ella."""
        j = self.j
        if j.veh:
            self.salir_vehiculo(forzado=True)
        self.salir_interior(silencio=True)
        l = self.lug(PRISION)
        if l is not None:
            if l.mapa != self.mundo.id:
                self.cambiar_mapa(l.mapa, l.x, l.y)
            else:
                self.teletransportar(l.x, l.y)
        self.cancelar_gps()
        j.estrellas = 0
        j.puntos_busqueda = 0.0

    def jus_ir_al_juzgado(self):
        z, l = self.jus_juzgado()
        if l is None:
            return
        if l.mapa != self.mundo.id:
            self.cambiar_mapa(l.mapa, l.x, l.y)
        else:
            self.teletransportar(l.x, l.y)

    def jus_presos_modulo(self):
        """Los presos de tu módulo: el de hombres o el de mujeres, según tu personaje."""
        g = self.j.genero if self.j.genero in ("h", "m") else "h"
        return [x for x in PRESOS if x["genero"] == g] or list(PRESOS)

    def jus_salida_dia(self, preso=None):
        """El día en que sales, con lo redimido. None en prisión provisional."""
        preso = preso or self.jus_preso()
        if not preso or preso.get("preventiva"):
            return None
        return int(preso["desde"]) + int(preso["dias"]) - int(preso.get("redimidos", 0))

    def jus_confianza(self, ident):
        return int(self.jus()["trato"].get(ident, 0))

    def jus_sumar_confianza(self, ident, n):
        t = self.jus()["trato"]
        t[ident] = max(0, min(100, int(t.get(ident, 0)) + int(n)))
        return t[ident]

    def jus_conducta(self, n):
        preso = self.jus_preso()
        if preso:
            preso["conducta"] = max(0.0, min(100.0, float(preso["conducta"]) + n))

    def jus_conducta_txt(self, preso=None):
        preso = preso or self.jus_preso()
        c = float(preso["conducta"]) if preso else 0
        return tr("mala") if c < 30 else tr("regular") if c < AJ("conducta_redencion") else tr("buena") if c < 85 else tr("ejemplar")

    def jus_aislado(self):
        preso = self.jus_preso()
        return bool(preso) and int(preso.get("aislado", -1)) >= self.dia

    def jus_hora(self):
        return int(self.reloj // 60) % 24

    def jus_abierto(self, que):
        """¿Está abierto ahora el patio, el comedor, el taller o el locutorio? Devuelve el minuto en que abre si no."""
        from .encuentros import dia_semana
        h = self.jus_hora()
        ds = dia_semana(self) + 1
        finde = ds in (AJ.entero("visita_dia_a"), AJ.entero("visita_dia_b"))
        com = (AJ.entero("comedor_mediodia"), AJ.entero("comedor_noche"))
        if que == "comedor":
            if h in com:
                return None
            sig = next((x for x in com if x > h), None)
            return (sig * 60, 0) if sig is not None else (com[0] * 60, 1)
        if que == "patio":
            a, b = AJ.entero("patio_desde"), AJ.entero("patio_hasta")
            if a <= h < b and h not in com:
                return None
            if h < a:
                return a * 60, 0
            if h < b:
                return (h + 1) * 60, 0
            return a * 60, 1
        if que == "taller":
            a, b = AJ.entero("taller_desde"), AJ.entero("taller_hasta")
            if not finde and a <= h <= b and h not in com:
                return None
            if not finde and h < a:
                return a * 60, 0
            if not finde and h <= b:
                return (h + 1) * 60, 0
            n = 1
            while True:                                         # el próximo día de diario
                if dia_semana(self, self.dia + n) + 1 not in (AJ.entero("visita_dia_a"), AJ.entero("visita_dia_b")):
                    return a * 60, n
                n += 1
        if que == "visitas":
            a, b = AJ.entero("visita_desde"), AJ.entero("visita_hasta")
            if finde and a <= h < b and h not in com:
                return None
            if finde and h < a:
                return a * 60, 0
            if finde and h < b:
                return (h + 1) * 60, 0
            n = 1
            while dia_semana(self, self.dia + n) + 1 not in (AJ.entero("visita_dia_a"), AJ.entero("visita_dia_b")):
                n += 1
            return a * 60, n
        return None

    def jus_esperar_a(self, minuto, dias=0):
        """Esperar en la celda hasta esa hora (de hoy o de dentro de unos días)."""
        falta = dias * 1440 + minuto - self.reloj
        if falta > 0:
            self.son("pasan_horas", cat="interfaz")
            self.pasar_horas(falta / 60.0)

    def jus_dia(self):
        """Cada medianoche que pasas dentro: la conducta, la redención y el taller."""
        preso = self.jus_preso()
        if not preso:
            return
        ayer = self.dia - 1
        if int(preso.get("incidente", -1)) != ayer and int(preso.get("aislado", -1)) < ayer:
            self.jus_conducta(AJ("conducta_dia"))
        if not preso.get("preventiva") and preso["conducta"] >= AJ("conducta_redencion") and int(preso.get("taller_dia", -1)) == ayer:
            antes = int(preso["redimidos"])
            preso["redimidos"] = float(preso["redimidos"]) + AJ("redencion_dia")
            if int(preso["redimidos"]) > antes:
                self.decir(AJ.frase("frases_redencion", dias=dias_txt(int(preso["redimidos"]))))

    def jus_liberar(self, silencio=False, fuga=False):
        """Sales de la cárcel: el peculio, los contactos y la puerta de Monteferro."""
        d, j = self.jus(), self.j
        preso = d.get("preso")
        if not preso:
            return
        peculio = int(preso.get("peculio", 0))
        j.dinero += peculio
        for x in self.jus_presos_modulo():
            if x["oficio"] in ("encargos", "banda") and self.jus_confianza(x["id"]) >= AJ("contacto_confianza") and x["id"] not in d["contactos"]:
                d["contactos"].append(x["id"])
        if int(preso.get("taller_dias", 0)) >= AJ("taller_certificado"):
            d["certificado"] = True
        self.sis.prision_fuera.sales(fuga)                       # lo que ha pasado fuera, para contarlo (prision_fuera.py)
        d["preso"] = None
        if not fuga:
            d["salida"] = self.dia
            j.stats["dias_prision"] = j.stats.get("dias_prision", 0) + max(0, self.dia - int(preso.get("desde", self.dia)))
        self._jus_parar_bucle()
        self._jus_cerrar_menu()
        if not silencio:
            self.son("cancela_prision", cat="interfaz")

    def _jus_parar_bucle(self):
        if getattr(self, "_jus_bucle", None) is not None:
            self._jus_bucle.parar()
            self._jus_bucle = None

    def _jus_cerrar_menu(self):
        m = getattr(self, "_jus_menu", None)
        self._jus_menu = None
        if m is not None and m in self.app.pila:
            m.al_cerrar = None
            self.app.cerrar(m)

    def jus_revisar(self):
        """Después de que pase el tiempo dentro: ¿toca salir, o el juicio? True si se ha abierto otra pantalla."""
        from . import menus_justicia as MJ
        preso = self.jus_preso()
        if not preso:
            return False
        c = self.jus_causa()
        if preso.get("preventiva") and c and (self.dia > c["juicio"] or (self.dia == c["juicio"] and self.reloj >= AJ.entero("juicio_hora") * 60)):
            MJ.juicio(self, desde_prision=True)
            return True
        salida = self.jus_salida_dia(preso)
        if salida is not None and (self.dia > salida or (self.dia == salida and self.reloj >= AJ.entero("salida_hora") * 60)):
            MJ.salida(self)
            return True
        return False

    # ------------------------------------------------------------------ la fuga
    def jus_fuga_hecha(self):
        d = self.jus()
        preso = d.get("preso")
        if not preso:
            return
        salida = self.jus_salida_dia(preso)
        quedan = (salida - self.dia) if salida is not None else int(round(self.jus_pide(d["causa"])[1])) if d.get("causa") else 0
        d["fugado"] = {"dias": max(1, quedan), "dia": self.dia}
        d["causa"] = None
        self.j.stats["fugas"] = self.j.stats.get("fugas", 0) + 1
        self.jus_liberar(silencio=True, fuga=True)
        l = self.lug(PRISION)
        if l is not None:                                       # monte abajo, lejos de la puerta
            x, y = self.mundo.punto_libre(l.x + random.uniform(-40, 40), l.y + random.uniform(25, 50))
            self.teletransportar(x, y)
        self.son("alarma_fuga", cat="interfaz")
        self.poner_busqueda(AJ.entero("fuga_estrellas"))

    def jus_fuga_fallida(self):
        preso = self.jus_preso()
        if not preso:
            return
        preso["aislado"] = self.dia + AJ.entero("aislamiento_dias")
        preso["conducta"] = 0.0
        preso["redimidos"] = 0.0
        preso["incidente"] = self.dia
        if preso.get("preventiva"):
            self._jus_cargo_nuevo("fuga")
        else:
            preso["dias"] = int(preso["dias"]) + AJ.entero("fuga_dias_extra")
        self.j.stats["fugas_fallidas"] = self.j.stats.get("fugas_fallidas", 0) + 1

    def jus_entregarse(self):
        """Fugad[o|a], te entregas: vuelves a cumplir lo que te quedaba, sin lo de la fuga."""
        d = self.jus()
        f = d.get("fugado")
        if not f:
            return
        d["fugado"] = None
        self.limpiar_busqueda(hablar=False)
        self.decir(AJ.frase("frases_entrega"))
        self.jus_ingresar(int(f.get("dias", 1)), preventiva=False)

    # ------------------------------------------------------------------ cada día y cada rato, fuera
    def dia_justicia(self):
        if not activo(self):
            return
        d = self.jus()
        self.jus_dia()
        if d.get("fugado"):                                     # hoy, a alguna hora, una patrulla puede reconocerte
            d["control"] = [self.dia, random.randint(9 * 60, 22 * 60)] if random.random() * 100 < AJ("fugado_control_pct") else None
        if not d.get("preso") and d["contactos"] and random.random() * 100 < AJ("contacto_llamada_pct"):
            n = preso_def(random.choice(d["contactos"]))
            if n:
                self.son("movil", cat="interfaz")
                self.decir(AJ.frase("frases_contacto_llama", n=n["apodo"]))

    def jus_actualizar(self, dt):
        """Cada fotograma con el juego en la cima. True si estás dentro: entonces el mundo no se mueve, y el menú de la cárcel
        vuelve a abrirse (al cerrar el de pausa, o al cargar una partida guardada en la cárcel)."""
        d = self.j.justicia if isinstance(self.j.justicia, dict) else {}
        if not d:
            return False
        if not activo(self):
            if d.get("preso") and not self.en_servidor:          # la opción se ha apagado con la condena a medias: sales
                self.jus_liberar(silencio=True)
                self.jus()["causa"] = None
                self.decir(tr("Con El juicio y la cárcel apagado en Opciones, sales de Monteferro y la causa se archiva."))
            return False
        if d.get("preso"):
            if self.transicion or (self.app.pila and self.app.pila[-1] is not self):
                return True
            from . import menus_justicia as MJ
            if self.jus_revisar():
                return True
            MJ.menu_prision(self)
            return True
        c = d.get("causa")
        if c and c.get("situacion") == "libertad":
            hora = AJ.entero("juicio_hora") * 60
            tope = hora + AJ("juicio_margen") * 60
            if self.dia > c["juicio"] or (self.dia == c["juicio"] and self.reloj >= tope):
                self._jus_rebeldia(c)
            elif self.dia == c["juicio"] - 1 and self.reloj >= 18 * 60 and d.get("aviso") != [self.dia, 1]:
                d["aviso"] = [self.dia, 1]
                f, h, z = self.jus_juicio_cuando(c)
                self.decir(AJ.frase("frases_recordatorio", hora=h, juzgado=z))
            elif self.dia == c["juicio"] and self.reloj >= AJ.entero("juicio_abre") * 60 and d.get("aviso") != [self.dia, 2]:
                d["aviso"] = [self.dia, 2]
                f, h, z = self.jus_juicio_cuando(c)
                from .iglesias import hora_dicha
                self.decir(AJ.frase("frases_recordatorio_hoy", hora=h, juzgado=z, tope=hora_dicha(tope)))
        ctl = d.get("control")
        if d.get("fugado") and ctl and ctl[0] == self.dia and self.reloj >= ctl[1] and not self.interior and self.j.estrellas == 0:
            d["control"] = None
            self.decir(AJ.frase("frases_fugado_control"))
            self.poner_busqueda(AJ.entero("fugado_estrellas"))
        return False

    def _jus_rebeldia(self, c):
        c["situacion"] = "rebelde"
        c["pagada"] = 0
        self._jus_cargo_nuevo("rebeldia")
        self.j.stats["rebeldias"] = self.j.stats.get("rebeldias", 0) + 1
        self.son("mision_fallo", cat="interfaz")
        self.decir(AJ.frase("frases_rebeldia"), True)
        self.poner_busqueda(AJ.entero("rebeldia_estrellas"))

    # ------------------------------------------------------------------ después: los contactos y el trabajo
    def jus_contacto_encargo(self):
        """Un encargo que te pasa un contacto de la cárcel: el tablón de la taberna más cercana, uno solo."""
        x, y = self.pos()
        tabernas = [l for l in self.mundo.lugares.values() if l.tipo == "taberna"]
        if not tabernas:
            return None, None
        l = min(tabernas, key=lambda q: math.hypot(q.x - x, q.y - y))
        ofertas = self.ofertas_contrato(l, 1)
        return (l, ofertas[0]) if ofertas else (l, None)

    def jus_contacto_banda(self, ident):
        """Un contacto de la cárcel entra en tu banda, si hay sitio."""
        from . import sistemas
        d, j = self.jus(), self.j
        x = preso_def(ident)
        if x is None:
            return False, ""
        if not j.territorios:
            return False, tr("Para tener banda necesitas un territorio. Conquista un barrio primero.")
        if j.banda >= sistemas.cupo(j):
            return False, sistemas.sin_sitio_en_banda(j)
        j.banda += 1
        if not j.banda_nombre:
            j.banda_nombre = random.choice(G.lista("bandas_propias"))
        self.banda_alta(x["apodo"], x["genero"], nervios=70, lealtad=AJ.entero("contacto_lealtad"))
        d["contactos"] = [c for c in d["contactos"] if c != ident]
        j.stats["contactos_banda"] = j.stats.get("contactos_banda", 0) + 1
        self.son("pareja", cat="interfaz", vol=0.5)
        t = AJ.frase("frases_contacto_banda", n=x["apodo"], banda=j.banda_nombre)
        return True, t[:1].upper() + t[1:]

    def jus_entrevista_motivo(self, c):
        """Haber salido de la cárcel hace poco pesa en las entrevistas de trabajo (honrado.hon_firma_motivo). El
        certificado del taller lo arregla. Cadena vacía si no pesa."""
        if not activo(self):
            return ""
        d = self.jus()
        if d.get("certificado") or self.dia - int(d.get("salida", -999)) > AJ("estigma_dias"):
            return ""
        if c.get("confianza"):
            return AJ.frase("frases_estigma") + " " + tr("Es un empleo de confianza: con la cárcel tan reciente, no te cogen. El certificado del taller de la prisión lo cambiaría.")
        from .honrado import _n
        falta = _n(c["puestos"][0], "prestigio") + AJ("estigma_prestigio")
        if self.j.ciudadania < falta:
            return AJ.frase("frases_estigma") + " " + tr("Con la cárcel tan reciente, te piden más prestigio entre los vecinos: {falta} y tienes {tienes}. El certificado del taller de la prisión lo cambiaría.").format(
                falta=int(falta), tienes=int(self.j.ciudadania))
        return ""

    def jus_estado_txt(self):
        """Una línea para el móvil."""
        if not self.cfg["justicia_carcel"]:
            return tr("Desactivado en Opciones: la detención es la de siempre.")
        if self.en_servidor:
            return tr("En un servidor en línea no hay juicio ni cárcel: la detención la lleva el servidor y es la de siempre.")
        d = self.jus()
        if d.get("preso"):
            return tr("Estás en la Prisión de Monteferro.")
        if d.get("fugado"):
            return tr("Estás fugad[o|a]: te quedaban {dias}.").format(dias=dias_txt(d["fugado"].get("dias", 0)))
        c = d.get("causa")
        if c:
            f, h, z = self.jus_juicio_cuando(c)
            if c["situacion"] == "rebelde":
                return tr("Hay orden de busca contra ti: no fuiste a tu juicio.")
            return tr("Juicio pendiente: el {dia} a las {hora}, en {juzgado}.").format(dia=f, hora=h, juzgado=z)
        return tr("No tienes causas pendientes.")


def motivo_candidatura(p):
    """Por qué el registro no admite tu candidatura a una alcaldía (alcaldia.py), con cada motivo por separado: el foro
    (mensaje 982) no sabía si era la policía o una causa ya juzgada. Cadena vacía si nada lo impide."""
    if p.j.estrellas or p.j.puntos_busqueda > 0:
        return tr("Con la policía detrás, el registro no admite tu candidatura. Espera a que se olvide de ti.")
    if hasattr(p, "jus_preso") and p.jus_preso():
        return tr("Desde la cárcel no se puede presentar una candidatura.")
    c = p.jus_causa() if hasattr(p, "jus_causa") else None
    if c:
        return tr("Tienes una causa pendiente en los juzgados, con juicio el día {d}: hasta que acabe, el registro no admite tu candidatura.").format(d=c.get("juicio", "?"))
    return ""
