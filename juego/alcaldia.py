"""Ser alcalde o alcaldesa (1.8.4, issue 87). Opción «La alcaldía» (Opciones, sección propia): todo (de serie), solo
candidatura o no; con sus grados (la dificultad de la campaña, las crisis, los asuntos del día, el riesgo de la corrupción y
tomar el ayuntamiento sin elecciones). Va sobre la política municipal de la 1.8.3 (politica.py y poder.py): necesita
«Política municipal» con efectos.

1. Llegar.
   - Presentarse: en el ayuntamiento de cada localidad (el despacho de sus datos; en Puerto Bravo, el Ayuntamiento), con
     prestigio bastante entre los vecinos, sin antecedentes graves ni causas pendientes, con la fianza y con las firmas de
     apoyo que se recogen por la calle (una misión corta), pagando a quien las recoja (alguna sale falsa) o con tu banda.
     Cada mandato cumplido rebaja lo que se pide y suma apoyo: se empieza en un pueblo y se sube a la ciudad.
   - La campaña, jugada: el programa (las promesas de los datos: cada una gusta o disgusta a cada grupo), los mítines en
     plazas, mercados, lonjas y tabernas (vas al sitio y eliges de qué hablas), el puerta a puerta, la entrevista y el
     debate en la radio, y las preguntas de los periodistas. Cada decisión mueve el apoyo de los comerciantes, los
     pescadores, los mineros, la gente joven, los mayores y la gente del campo, según lo que pese cada grupo en esa
     localidad. En Puerto Bravo te presentas contra los candidatos de siempre (politica.py): sales en sus encuestas, en la
     radio y en el recuento.
   - La campaña sucia: comprar votos, sacar los trapos sucios de un rival (en Puerto Bravo, con sus secretos de poder.py)
     o que tu banda «convenza» a un barrio. Si sale, la comisión electoral anula tu candidatura y la policía te busca.
   - Sin elecciones: un alcalde títere (chantajeado con un secreto suyo) o una moción de censura con los concejales que
     compras o que te deben un favor. Gobiernas desde la sombra, por el móvil, pero el hilo se va notando: si un
     periodista o una jueza tiran de él, cae tu títere y la causa es para ti.
2. Gobernar: el despacho con tu secretaria o secretario, que lee los asuntos del día (algunos llegan al móvil); el
   presupuesto (impuestos, licencias y multas; policía, bomberos, limpieza y autobuses) que los vecinos notan en la calle;
   el pleno desde el otro lado (propones la ordenanza y buscas los votos); las obras, que tardan días y cambian la
   localidad (tráfico, peatones, cámaras, tarifas del hospital o del autobús, el agua de la playa...); las crisis; la
   valoración en la radio, El Muelle y las encuestas; la reelección; y la corrupción, con su investigación, que acaba en
   el juicio de la 1.8.1 (justicia.py): juicio, destitución, inhabilitación y cárcel. Tu otra vida sigue y la doble vida
   sube. Si la aprobación se hunde sin mayoría propia, la oposición te echa con una moción de censura.
3. En un servidor en línea no hay nada de esto: la alcaldía es la del servidor, si quien lo lleva la enciende (alcaldia_red.py
   y servidor/alcaldia.py), y si no, el ayuntamiento y el móvil dicen por qué.

Todo el contenido (números, frases, localidades, grupos, promesas, partidas del presupuesto, ordenanzas, obras, crisis,
asuntos, corrupción, delitos, preguntas y escenarios) está en data/datos/alcaldia.json, editable con el editor de mods.
Las pantallas están en menus_alcaldia.py.
"""
import random

from .i18n import tr
from .ajustes import Ajustes
from . import poder as PO

JUG = "_tu"                    # el protagonista como candidato o alcalde en la política de Puerto Bravo (politica.py)

AJ = Ajustes("alcaldia", {
    # presentarse
    "antecedentes_peso_max": 2, "experiencia_prestigio": 10, "experiencia_apoyo": 3, "fianza_devuelve_pct": 10,
    "firmas_paradas": 3, "firmas_euros": 12, "firmas_falsas_pct": 25, "firmas_banda": 3,
    # la campaña
    "apoyo_base": 20, "apoyo_prestigio": 0.25, "apoyo_factor": 0.8, "grupo_ciudad_factor": 0.15, "programa_max": 3, "programa_factor": 1,
    "mitin_puntos": 5, "mitin_horas": 2, "puerta_puntos": 3, "puerta_horas": 3, "radio_factor": 1, "debate_factor": 1.5, "debate_rival": 3,
    "periodista_prob": 40, "periodista_silencio": 3, "facil": 0.85, "dificil": 1.2,
    "comprar_euros": 1500, "comprar_puntos": 6, "comprar_pillado": 20, "trapos_euros": 800, "trapos_ok": 55, "trapos_puntos": 8, "trapos_pillado": 15,
    "banda_min": 3, "banda_puntos": 7, "banda_pillado": 20, "pillado_estrellas": 2, "rivales": 2, "promesa_cumplida": 3, "promesa_rota": 4,
    # gobernar
    "arcas_dias": 10, "gasto_fijo_pct": 70, "deuda_dias": 5, "olvido_pct": 3, "reposo": 45, "prestigio_dia": 0.3, "aprobacion_alta": 60,
    "aprobacion_baja": 30, "encuesta_dias": 5,
    # el pleno
    "pleno_aviso": 2, "pleno_afinidad": 35, "pleno_ruido": 2, "negociar_euros": 3000, "negociar_votos": 2, "negociar_grupo": 2,
    "sobornar_euros": 1000, "sobornar_pillado": 15, "sobornar_max": 4, "convencer_prob": 35, "convencer_votos": 2,
    # las obras
    "obra_barata_coste": 60, "obra_barata_defecto": 45, "mordida_pct": 10, "obra_ver_dias": 1, "obra_ver_pillar": 70, "obra_reparar_pct": 40, "obras_max": 2,
    # los asuntos del día y las crisis
    "asuntos_normal": 1, "asuntos_muchos": 2, "asuntos_pocos": 0.4, "asuntos_max": 5, "asunto_plazo": 2,
    "crisis_normal": 6, "crisis_a_menudo": 12, "crisis_pocas": 2.5, "crisis_plazo": 1, "servicio_ahorro": 50,
    # la corrupción y su investigación
    "inv_baja": 1, "inv_rumor": 30, "inv_periodista": 55, "inv_juez": 85, "riesgo_alto": 1.6, "riesgo_bajo": 0.5, "periodista_soborno": 3000,
    "periodista_pillado": 30, "periodista_baja": 25, "causa_dias": 4, "causa_aprobacion": 15, "inhabilitacion_dias": 60, "multa_corrupcion": 5000,
    "corrupcion_estrellas": 2,
    # la moción de censura y el títere
    "mocion_aprobacion": 25, "mocion_prob": 15, "mocion_soborno": 2500, "mocion_pillado": 15,
    "titere_hilo": 2, "titere_aviso": 60, "titere_caer": 100, "titere_informante": 1500, "titere_informante_ok": 60, "titere_corte": 30,
    # la doble vida
    "dv_dia": 0.5, "dv_fama_min": 20, "dv_corrupcion": 6, "dv_aprobacion": 0.1,
}, {
    "tipos_localidad": ["ciudad", "pueblo"],
    "niveles_txt": [tr("muy bajo"), tr("bajo"), tr("normal"), tr("alto"), tr("muy alto")],
    "secretos_alcalde": [tr("cobra un tanto por ciento de cada contrato de las fiestas"), tr("tiene a media familia colocada en el ayuntamiento sin oposición"),
                         tr("se quedó con un solar municipal a través de una empresa de su cuñado")],
    "frases_registro": [tr("En la ventanilla del registro sellan tus papeles: {firmas} firmas y la fianza de {euros} euros. Eres candidat[o|a] a la alcaldía de {loc}. La campaña empieza unos días antes de las elecciones.")],
    "frases_firmas_mision": [tr("Recoger firmas para tu candidatura en {loc}: ve a {lugar}. Habla con la gente: cada parada, un buen puñado de firmas.")],
    "frases_firmas_ok": [tr("Llevas {n} firmas de las {total} que piden en {loc}.")],
    "frases_firmas_pagadas": [tr("Una gestoría te trae {n} firmas por {euros} euros. Llevas {total}.")],
    "frases_firmas_falsas": [tr("En el registro revisan las firmas que pagaste: {n} son falsas o repetidas. Las quitan y te miran raro.")],
    "frases_firmas_banda": [tr("Los tuyos pasan la tarde con una carpeta por los bares. Vuelven con {n} firmas.")],
    "frases_campana_tuya": [tr("Empieza la campaña en {loc}: elecciones dentro de {dias} días. Te presentas contra {rivales}. Tu campaña está en el móvil, en La alcaldía.")],
    "frases_mitin_ir": [tr("Mitin en {lugar}: ve allí. Te esperan con un megáfono y unas cuantas sillas.")],
    "frases_mitin": [tr("Hablas de {tema} en {lugar}. {reaccion}")],
    "frases_mitin_bien": [tr("Aplauden con ganas; alguien grita tu nombre.")], "frases_mitin_mal": [tr("Hay más silbidos que aplausos.")],
    "frases_mitin_tibio": [tr("Te escuchan con educación; algunos se llevan un folleto.")],
    "frases_puerta": [tr("Tres horas de timbre en timbre por {loc}. {grupo} te abren la puerta más que nadie.")],
    "frases_radio": [tr("Entrevista en la radio. La periodista te pregunta:")],
    "frases_debate": [tr("Debate en la radio con {rivales}. Pregunta del moderador:")],
    "frases_debate_fin": [tr("Se acaba el debate. {veredicto}")],
    "frases_debate_bien": [tr("En la calle dicen que lo ganaste tú.")], "frases_debate_mal": [tr("Los oyentes se quedan con lo de tus rivales.")],
    "frases_periodista": [tr("Una periodista de El Faro te deja una pregunta en el móvil para mañana: {pregunta}")],
    "frases_periodista_silencio": [tr("No contestaste a la prensa. «{n} no responde», titula El Faro.")],
    "frases_comprar": [tr("Sobres con {euros} euros por los portales de {loc}. Unos cuantos votos más para ti.")],
    "frases_pillado": [tr("Te han pillado: {que}. La comisión electoral anula tu candidatura y la policía pregunta por ti.")],
    "frases_trapos_ok": [tr("Lo de {n} sale en la radio: {secreto}. Se le hunde la campaña.")],
    "frases_trapos_no": [tr("El informante cobra y no trae nada que sirva contra {n}.")],
    "frases_banda": [tr("Los tuyos pasan por {loc} explicando a quién conviene votar. Nadie quiere problemas.")],
    "frases_ganas": [tr("Eres {cargo} de {loc}: {esc} de los {n} concejales son tuyos. Mañana tienes el despacho esperándote, con {sec}.")],
    "frases_ganas_minoria": [tr("Tu lista es la más votada en {loc}: eres {cargo} con {esc} de {n} concejales, en minoría. El pleno no te lo pondrá fácil.")],
    "frases_reelegid": [tr("Los vecinos de {loc} repiten contigo: sigues de {cargo}, con {esc} concejales.")],
    "frases_pierdes": [tr("No ha podido ser en {loc}: {pct} por ciento de los votos. {concejal}")],
    "frases_concejal": [tr("Entras en el pleno con {esc} concejales, en la oposición.")],
    "frases_fianza_vuelve": [tr("Te devuelven la fianza: {euros} euros.")], "frases_fianza_pierde": [tr("No llegas al mínimo de votos: la fianza se queda en las arcas del ayuntamiento.")],
    "frases_npc_elecciones": [tr("Elecciones en {loc}: gana {n}, {programa}.")],
    "frases_despacho": [tr("Tu despacho en {loc}. {sec} te espera con la agenda: {asuntos}.")],
    "frases_asunto_movil": [tr("{sec} te deja un asunto en el móvil, en La alcaldía: {texto}")],
    "frases_crisis": [tr("Crisis en {loc}: {texto} Decide en el móvil, en La alcaldía, o en el despacho.")],
    "frases_crisis_sola": [tr("Nadie decidió nada sobre {nombre} en {loc}. {texto}")],
    "frases_obra_empieza": [tr("Firmado el contrato: {obra} en {loc}, con {empresa}. Tardará {dias} días.")],
    "frases_obra_fin": [tr("Inauguración en {loc}: {obra}. Cortas la cinta entre aplausos.")],
    "frases_obra_defecto": [tr("Escándalo en {loc}: {obra} sale con grietas y fallos el mismo día de la inauguración. La empresa barata recortó por todas partes.")],
    "frases_obra_ver": [tr("Visitas las obras de {obra}. Los obreros aceleran cuando te ven y sales en la foto.")],
    "frases_obra_pillas": [tr("En la visita lo ves claro: {empresa} está poniendo material de saldo en {obra}. Les obligas a rehacerlo.")],
    "frases_mordida": [tr("Un sobre de {euros} euros de {empresa}, por las molestias. Te lo guardas.")],
    "frases_pleno_propuesta": [tr("Llevas al pleno de {loc} {ordenanza}. Se vota dentro de {dias} días: busca los votos.")],
    "frases_pleno_tuyo": [tr("Pleno de {loc} sobre {ordenanza}, a propuesta tuya: {a} a favor y {c} en contra. {resultado}")],
    "frases_negociar": [tr("Pactas con la oposición: a cambio de una partida para {grupo}, {votos} concejales más votarán a favor.")],
    "frases_convencer_ok": [tr("Te reúnes con los indecisos y les convences: {votos} votos más.")], "frases_convencer_no": [tr("Los indecisos te escuchan y siguen indecisos.")],
    "frases_soborno_ok": [tr("{n} concejales cobran {euros} euros y votarán lo que digas.")],
    "frases_soborno_pillado": [tr("Uno de los concejales lo cuenta en la radio. Se anula lo comprado, se abre una investigación y la policía pregunta por ti.")],
    "frases_encuesta": [tr("Encuesta de El Faro en {loc}: la gestión de {n} aprueba un {pct} por ciento."), tr("Radio Puerto: en {loc}, {pct} de cada cien vecinos aprueban a {n}.")],
    "frases_muro_bien": [tr("Hay que reconocerlo: desde que {n} está en el ayuntamiento de {loc} las cosas van mejor.")],
    "frases_muro_mal": [tr("¿Alguien sabe para qué cobra {n} en el ayuntamiento de {loc}? Porque yo no lo veo.")],
    "frases_deuda": [tr("Las arcas de {loc} están en números rojos: los bancos no prestan más y los servicios se recortan solos.")],
    "frases_rumor": [tr("Corre por {loc} que en el ayuntamiento hay sobres. Aún nadie da nombres.")],
    "frases_periodista_inv": [tr("Un periodista de El Faro te llama: está preguntando por tus sobres y quiere tu versión. Decide en el móvil, en La alcaldía.")],
    "frases_periodista_pagado": [tr("El periodista coge el dinero y el reportaje se queda en un cajón. De momento.")],
    "frases_periodista_pagado_mal": [tr("El periodista graba la conversación en la que le ofreces dinero. Sale mañana en portada.")],
    "frases_periodista_niegas": [tr("Lo niegas todo. Publica lo que tiene, que no es mucho, pero los vecinos se quedan con la duda.")],
    "frases_limpiarte": [tr("Cortas por lo sano: se acabaron los sobres. La investigación se enfría.")],
    "frases_causa": [tr("Una jueza abre diligencias contra ti por {delitos}. Juicio el {dia} en los juzgados. Mientras, sigues en el cargo, con todo el mundo mirando.")],
    "frases_causa_sin_juicio": [tr("Te condenan por {delitos}: {euros} euros de multa, antecedentes y fuera del cargo. No podrás presentarte en {dias} días.")],
    "frases_absuelto": [tr("Absuelt[o|a]. Vuelves al ayuntamiento con la cabeza alta, aunque hay quien no se lo cree.")],
    "frases_condenado": [tr("Condenad[o|a]: pierdes el cargo y quedas inhabilitad[o|a] {dias} días para cualquier cargo público.")],
    "frases_cese_dimision": [tr("Dimites como {cargo} de {loc}. Gobierna en funciones {n} hasta las elecciones.")],
    "frases_cese_mocion": [tr("Moción de censura en {loc}: la oposición suma los votos y te echa. Ahora manda {n}.")],
    "frases_cese_elecciones": [tr("Dejas la alcaldía de {loc} a {n}.")],
    "frases_cese_condena": [tr("Fuera de la alcaldía de {loc} por la condena. Gobierna en funciones {n}.")],
    "frases_titere_ok": [tr("{n} escucha lo que sabes, traga saliva y asiente: desde hoy, en {loc} se hace lo que tú digas. Se lo dices por el móvil.")],
    "frases_titere_denuncia": [tr("{n} no se deja: llama a la policía delante de ti.")],
    "frases_titere_secreto_ok": [tr("El informante cobra y habla bajito: {n} {secreto}.")], "frases_titere_secreto_no": [tr("El informante cobra, pero de {n} no sabe nada que valga.")],
    "frases_mocion_compra": [tr("Un concejal de {loc} cobra {euros} euros y firmará la moción. Tienes {votos} de los {mayoria} que hacen falta.")],
    "frases_mocion_ok": [tr("Prospera la moción de censura en {loc}, con {votos} votos. Nuev{o} {cargo}: {n}.")],
    "frases_titere_aviso": [tr("Un periodista pregunta por qué {n} te llama tanto. Hay quien empieza a atar cabos en {loc}.")],
    "frases_titere_cae": [tr("Una jueza tira del hilo en {loc}: {n} lo cuenta todo y cae. La causa es para ti.")],
    "frases_titere_corte": [tr("Dejas de llamar a {n}. En {loc} se gobierna sin ti.")],
    "frases_inauguracion_sin_ti": [tr("En {loc} terminan {obra}.")],
})

# Los grupos de vecinos que votan: {"id", "nombre" (con artículo), "grupo_ciudad" (el de grupos_ciudad.py con el que se
# lleva su opinión de ti, si lo hay)}
GRUPOS_SERIE = [
    {"id": "comerciantes", "nombre": tr("los comerciantes"), "grupo_ciudad": "comerciantes"},
    {"id": "pescadores", "nombre": tr("los pescadores"), "grupo_ciudad": "pescadores"},
    {"id": "mineros", "nombre": tr("los mineros"), "grupo_ciudad": ""},
    {"id": "jovenes", "nombre": tr("la gente joven"), "grupo_ciudad": "estudiantes"},
    {"id": "mayores", "nombre": tr("los mayores"), "grupo_ciudad": "feligreses"},
]
# Cada localidad con su alcaldía. Las de los mods sin entrada toman la plantilla de su tipo («_ciudad» o «_pueblo»).
LOCALIDADES_SERIE = [
    {"id": "puerto_bravo", "politica": True, "concejales": 25, "prestigio": 55, "firmas": 300, "fianza": 3000, "presupuesto": 9000, "sueldo": 150,
     "despacho": "ayuntamiento", "grupos": {"comerciantes": 30, "pescadores": 25, "jovenes": 20, "mayores": 20, "mineros": 5}},
    {"id": "_ciudad", "concejales": 21, "prestigio": 55, "firmas": 250, "fianza": 2500, "presupuesto": 7000, "sueldo": 130,
     "grupos": {"comerciantes": 30, "jovenes": 25, "mayores": 25, "pescadores": 10, "mineros": 10}},
    {"id": "_pueblo", "concejales": 9, "prestigio": 30, "firmas": 40, "fianza": 400, "presupuesto": 1200, "sueldo": 50,
     "grupos": {"comerciantes": 25, "mayores": 45, "jovenes": 15, "pescadores": 15}},
]
PROMESAS_SERIE = [{"id": "mas_policia", "nombre": tr("más policía en la calle"), "lema": tr("Que se acabe el miedo"), "patrullas": 1,
                   "grupos": {"mayores": 6, "comerciantes": 3, "jovenes": -5}}]
# Las partidas del presupuesto: de ingreso (impuestos, licencias, multas) o de servicio (policía, bomberos, limpieza,
# autobuses), con su nivel de -2 a 2 y lo que hace cada nivel. «ingresos_nivel» y «coste_nivel» van en tanto por ciento del
# presupuesto de la localidad, para que valgan igual en un pueblo que en la capital.
PARTIDAS_SERIE = [
    {"id": "impuestos", "nombre": tr("Impuestos y tasas"), "tipo": "ingreso", "ingresos_nivel": 12, "efectos_nivel": {"impuestos": 0.1},
     "grupos_nivel": {"comerciantes": -0.6, "mayores": -0.4}},
    {"id": "policia", "nombre": tr("Policía local"), "tipo": "servicio", "coste_nivel": 8, "efectos_nivel": {"patrullas": 1},
     "grupos_nivel": {"mayores": 0.4, "jovenes": -0.3}},
]
ORDENANZAS_SERIE = [{"id": "calle_peatonal", "nombre": tr("la calle peatonal del centro"), "lema": tr("El centro, para quien va a pie"), "dias": 30,
                     "trafico": -1, "peatones": 1, "grupos": {"comerciantes": -3, "jovenes": 3, "mayores": 3}}]
OBRAS_SERIE = [{"id": "parque", "nombre": tr("un parque nuevo"), "desc": tr("Árboles, bancos, una fuente y columpios donde había un solar."),
                "coste": 30000, "dias": 4, "peatones": 1, "grupos": {"mayores": 4, "jovenes": 3}}]
CRISIS_SERIE = [{"id": "temporal", "nombre": tr("el temporal"), "texto": tr("Un temporal inunda las calles bajas."), "sonido": "tiempo_temporal",
                 "opciones": [{"texto": tr("Todos los servicios a la calle y pagar las reparaciones"), "arcas": -12000, "aprobacion": 4},
                              {"texto": tr("Esperar a que pase"), "aprobacion": -6, "precios": 1.05, "dias": 5}], "ignorar": 1}]
ASUNTOS_SERIE = [{"id": "paso_peatones", "texto": tr("Una vecina pide un paso de peatones delante del colegio."), "movil": True,
                  "opciones": [{"texto": tr("Que lo pinten esta semana"), "arcas": -1500, "grupos": {"mayores": 2}}, {"texto": tr("No hay presupuesto"), "grupos": {"mayores": -1}}],
                  "ignorar": 1}]
CORRUPCION_SERIE = [{"id": "recalificacion", "nombre": tr("Recalificar unos terrenos para un constructor amigo"), "desc": tr("Un sobre grande, de una vez. Si sale, es de los que hunden carreras."),
                     "euros": 25000, "investigacion": 35, "delito": "abuso_cargo"}]
# Los delitos de un cargo público, con sus días de cárcel (en días de juego) y de inhabilitación. Nombres del juego,
# genéricos: no son los de ninguna ley concreta.
DELITOS_SERIE = [
    {"id": "soborno", "nombre": tr("aceptar sobornos"), "dias": 8, "inhabilitacion": 60},
    {"id": "abuso_cargo", "nombre": tr("abuso del cargo"), "dias": 6, "inhabilitacion": 80},
    {"id": "desvio_fondos", "nombre": tr("desvío de dinero público"), "dias": 10, "inhabilitacion": 90},
    {"id": "trafico_influencias", "nombre": tr("tráfico de influencias"), "dias": 5, "inhabilitacion": 50},
    {"id": "fraude_electoral", "nombre": tr("fraude electoral"), "dias": 6, "inhabilitacion": 60},
    {"id": "coacciones", "nombre": tr("coacciones a cargos públicos"), "dias": 7, "inhabilitacion": 60},
]
PREGUNTAS_SERIE = [{"id": "seguridad", "tipo": "radio", "texto": tr("¿Qué hará con la inseguridad?"),
                    "respuestas": [{"texto": tr("Más policía y mano firme"), "grupos": {"mayores": 4, "jovenes": -3}, "fuerza": 1},
                                   {"texto": tr("Más alumbrado y más vida en la calle"), "grupos": {"jovenes": 3, "comerciantes": 2}, "fuerza": 1}]}]
ESCENARIOS_SERIE = [{"id": "plaza", "nombre": tr("la plaza"), "tipos": ["monumento"], "grupos": {"mayores": 1.2, "comerciantes": 1, "jovenes": 1}}]

GRUPOS = [dict(x) for x in GRUPOS_SERIE]
LOCALIDADES = [dict(x) for x in LOCALIDADES_SERIE]
PROMESAS = [dict(x) for x in PROMESAS_SERIE]
PARTIDAS = [dict(x) for x in PARTIDAS_SERIE]
ORDENANZAS = [dict(x) for x in ORDENANZAS_SERIE]
OBRAS = [dict(x) for x in OBRAS_SERIE]
CRISIS = [dict(x) for x in CRISIS_SERIE]
ASUNTOS = [dict(x) for x in ASUNTOS_SERIE]
CORRUPCION = [dict(x) for x in CORRUPCION_SERIE]
DELITOS = [dict(x) for x in DELITOS_SERIE]
PREGUNTAS = [dict(x) for x in PREGUNTAS_SERIE]
ESCENARIOS = [dict(x) for x in ESCENARIOS_SERIE]

SECCIONES = ("alcaldia", "localidades_alcaldia", "grupos_alcaldia", "promesas_alcaldia", "partidas_alcaldia", "ordenanzas_alcaldia", "obras_alcaldia",
             "crisis_alcaldia", "asuntos_alcaldia", "corrupcion_alcaldia", "delitos_alcaldia", "preguntas_alcaldia", "escenarios_alcaldia")

# Lo que cambia en la ciudad: los efectos de politica.py (patrullas, impuestos, cierre_bares, camaras_puerto, licencias,
# precios) y los de la alcaldía: ingresos (multiplica lo que entra en las arcas), trafico y peatones (de más o de menos en
# la localidad), camaras (tipos de lugar que tienen cámara), tarifas ({tarifa: factor}, vida.json) y limpieza (puntos del agua).
SUMAN = ("patrullas", "cierre_bares", "trafico", "peatones")
MULTIPLICAN = ("impuestos", "licencias", "precios", "ingresos")


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _dic_num(v):
    out = {}
    for k, x in (v.items() if isinstance(v, dict) else ()):
        n = _num(x, None)
        if n is not None and str(k).strip():
            out[str(k)] = n
    return out


def _efectos(d):
    """Un objeto con sus efectos normalizados (en el sitio)."""
    for k in SUMAN:
        d[k] = _num(d.get(k), 0)
    for k in MULTIPLICAN:
        d[k] = max(0.0, _num(d.get(k), 1.0)) or 1.0
    d["camaras_puerto"] = bool(d.get("camaras_puerto"))
    d["camaras"] = [str(x) for x in d.get("camaras") or [] if str(x).strip()] if isinstance(d.get("camaras"), list) else []
    d["tarifas"] = _dic_num(d.get("tarifas"))
    d["limpieza"] = _num(d.get("limpieza"), 0)
    d["grupos"] = _dic_num(d.get("grupos"))
    return d


def _base(x):
    if not isinstance(x, dict) or not x.get("id"):
        return None
    d = dict(x)
    d["id"] = str(d["id"])
    d["nombre"] = str(d.get("nombre") or d["id"])
    return d


def _opciones(x):
    ops = []
    for o in x.get("opciones") or []:
        if isinstance(o, dict) and o.get("texto"):
            ops.append(_efectos(dict(o)))
    return ops


def _norm(seccion, x):
    d = _base(x)
    if d is None:
        return None
    if seccion in ("promesas_alcaldia", "ordenanzas_alcaldia", "obras_alcaldia", "corrupcion_alcaldia"):
        _efectos(d)
    if seccion == "ordenanzas_alcaldia":
        d["dias"] = max(1, int(_num(d.get("dias"), 20)))
        d["apoyos"] = []
    if seccion == "obras_alcaldia":
        d["coste"] = max(0, int(_num(d.get("coste"), 10000)))
        d["dias"] = max(1, int(_num(d.get("dias"), 3)))
        d["requiere"] = [str(t) for t in d.get("requiere") or []] if isinstance(d.get("requiere"), list) else []
    if seccion == "partidas_alcaldia":
        d["tipo"] = "servicio" if d.get("tipo") == "servicio" else "ingreso"
        for k in ("efectos_nivel", "tarifas_nivel", "grupos_nivel"):
            d[k] = _dic_num(d.get(k))
        for k in ("ingresos_nivel", "coste_nivel", "limpieza_nivel"):
            d[k] = _num(d.get(k), 0)
    if seccion in ("crisis_alcaldia", "asuntos_alcaldia"):
        d["opciones"] = _opciones(d)
        if not d["opciones"]:
            return None
        d["ignorar"] = max(0, min(len(d["opciones"]) - 1, int(_num(d.get("ignorar"), len(d["opciones"]) - 1))))
        d["texto"] = str(d.get("texto") or d["nombre"])
    if seccion == "preguntas_alcaldia":
        d["respuestas"] = [dict(r, grupos=_dic_num(r.get("grupos"))) for r in d.get("respuestas") or [] if isinstance(r, dict) and r.get("texto")]
        if not d["respuestas"]:
            return None
    if seccion == "localidades_alcaldia":
        d["grupos"] = _dic_num(d.get("grupos"))
        for k in ("concejales", "prestigio", "firmas", "fianza", "presupuesto", "sueldo"):
            if k in d:
                d[k] = max(0, int(_num(d[k], 0)))
    if seccion == "escenarios_alcaldia":
        d["tipos"] = [str(t) for t in d.get("tipos") or []] if isinstance(d.get("tipos"), list) else []
        d["grupos"] = _dic_num(d.get("grupos"))
    if seccion == "corrupcion_alcaldia":
        for k in ("euros", "euros_dia", "arcas_dia", "investigacion", "investigacion_dia"):
            d[k] = _num(d.get(k), 0)
    if seccion == "delitos_alcaldia":
        d["dias"] = max(0.0, _num(d.get("dias"), 5))
        d["inhabilitacion"] = max(0, int(_num(d.get("inhabilitacion"), 60)))
    return d


_LISTAS = {"localidades_alcaldia": (LOCALIDADES, LOCALIDADES_SERIE), "grupos_alcaldia": (GRUPOS, GRUPOS_SERIE), "promesas_alcaldia": (PROMESAS, PROMESAS_SERIE),
           "partidas_alcaldia": (PARTIDAS, PARTIDAS_SERIE), "ordenanzas_alcaldia": (ORDENANZAS, ORDENANZAS_SERIE), "obras_alcaldia": (OBRAS, OBRAS_SERIE),
           "crisis_alcaldia": (CRISIS, CRISIS_SERIE), "asuntos_alcaldia": (ASUNTOS, ASUNTOS_SERIE), "corrupcion_alcaldia": (CORRUPCION, CORRUPCION_SERIE),
           "delitos_alcaldia": (DELITOS, DELITOS_SERIE), "preguntas_alcaldia": (PREGUNTAS, PREGUNTAS_SERIE), "escenarios_alcaldia": (ESCENARIOS, ESCENARIOS_SERIE)}


def configurar(datos):
    for clave, (lista, serie) in _LISTAS.items():
        v = datos.get(clave)
        nuevos = [q for q in (_norm(clave, x) for x in v) if q] if isinstance(v, list) else []
        lista[:] = nuevos or [q for q in (_norm(clave, x) for x in serie) if q]


def _por_id(lista, ident):
    return next((x for x in lista if x["id"] == ident), None)


def grupo_def(g):
    return _por_id(GRUPOS, g) or {"id": g, "nombre": g, "grupo_ciudad": ""}


def promesa_def(i):
    return _por_id(PROMESAS, i)


def partida_def(i):
    return _por_id(PARTIDAS, i)


def ordenanza_def(i):
    """Una ordenanza de la alcaldía (las que propones tú). Va con los efectos en el formato de politica.py."""
    return _por_id(ORDENANZAS, i)


def obra_def(i):
    return _por_id(OBRAS, i)


def crisis_def(i):
    return _por_id(CRISIS, i)


def asunto_def(i):
    return _por_id(ASUNTOS, i)


def corrupcion_def(i):
    return _por_id(CORRUPCION, i)


def delito_def(i):
    return _por_id(DELITOS, i) or {"id": i, "nombre": i, "dias": 5, "inhabilitacion": 60}


def pregunta_def(i):
    return _por_id(PREGUNTAS, i)


def escenario_def(i):
    return _por_id(ESCENARIOS, i)


def sumar(fuentes):
    """Los efectos sumados de varias fuentes (programa, ordenanzas, obras, servicios...)."""
    ef = {k: 0 for k in SUMAN}
    ef.update({k: 1.0 for k in MULTIPLICAN})
    ef.update(camaras_puerto=False, camaras=[], tarifas={}, limpieza=0.0)
    for f in fuentes:
        if not f:
            continue
        for k in SUMAN:
            ef[k] += _num(f.get(k), 0)
        for k in MULTIPLICAN:
            ef[k] *= _num(f.get(k), 1.0) or 1.0
        ef["camaras_puerto"] = ef["camaras_puerto"] or bool(f.get("camaras_puerto"))
        ef["camaras"] += [t for t in f.get("camaras") or [] if t not in ef["camaras"]]
        for t, v in (f.get("tarifas") or {}).items():
            ef["tarifas"][t] = ef["tarifas"].get(t, 1.0) * (_num(v, 1.0) or 1.0)
        ef["limpieza"] += _num(f.get("limpieza"), 0)
    ef["patrullas"] = int(round(ef["patrullas"]))
    ef["cierre_bares"] = int(round(ef["cierre_bares"]))
    return ef


# ====================================================================== opciones
def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def nivel(p):
    """«todo», «candidatura» o «no». Necesita la política municipal con efectos; en un servidor en línea, siempre «no»."""
    if getattr(p, "en_servidor", False) or PL.nivel(p) != "efectos":
        return "no"
    v = _cfg(p, "alcaldia", "todo")
    return v if v in ("todo", "candidatura") else "no"


def gobierno(p):
    """¿Se gobierna de verdad (presupuesto, obras, pleno, crisis, asuntos, corrupción)? Con «todo»."""
    return nivel(p) == "todo"


def factor_campana(p):
    v = _cfg(p, "alcaldia_campana", "normal")
    return AJ(v) if v in ("facil", "dificil") else 1.0


def riesgo(p):
    v = _cfg(p, "alcaldia_corrupcion", "normal")
    return AJ("riesgo_" + v) if v in ("alto", "bajo") else 1.0


def eres_alcalde(p, mapa=None):
    """La localidad de la que eres alcalde o alcaldesa (o la que gobiernas con un títere), o None. Con «mapa», solo esa.
    Para otros módulos: el constructor (issue 91) firma sus propias licencias si la obra es en tu localidad."""
    if not hasattr(p, "alc_gobernadas") or nivel(p) == "no":
        return None
    for mid in p.alc_gobernadas():
        if mapa is None or mid == mapa:
            return mid
    return None


def opciones(lista_p, si_no, D):
    """Las entradas de la sección «La alcaldía» de Opciones (menus_juego.opciones)."""
    CON = D("politica_municipal", "alcaldia", cuando=lambda c: c["politica_municipal"] == "efectos" and c["alcaldia"] != "no", cadena=False)
    TODO = D("politica_municipal", "alcaldia", cuando=lambda c: c["politica_municipal"] == "efectos" and c["alcaldia"] == "todo", cadena=False)
    SERV = tr("En un servidor en línea, la alcaldía es la del servidor: solo la hay si quien lo lleva la enciende, con sus reglas; si no, se juega sin conexión.")
    return [
        lista_p("alcaldia", tr("La alcaldía: ser alcalde o alcaldesa"),
                {"todo": tr("todo: candidatura, alcaldía, presupuesto y obras"), "candidatura": tr("solo la candidatura"), "no": tr("no")},
                tr("Presentarte a las elecciones de cualquier localidad con alcalde, también las de los mods, y gobernarla. Se pide prestigio entre los vecinos, "
                   "no tener antecedentes graves ni causas pendientes, una fianza y firmas de apoyo, que se recogen por la calle; cada mandato cumplido rebaja lo "
                   "que piden y suma apoyo: se empieza en un pueblo y se sube. La campaña se juega: el programa, los mítines en plazas, mercados, lonjas y tabernas, "
                   "el puerta a puerta, la entrevista y el debate en la radio y las preguntas de la prensa; cada decisión gana o pierde apoyo entre los comerciantes, "
                   "los pescadores, los mineros, la gente joven, los mayores y la gente del campo. También hay campaña sucia, con sus riesgos. Con todo, que es lo de "
                   "serie, si ganas gobiernas: el despacho en el ayuntamiento con tu secretaria o secretario y los asuntos del día, el presupuesto, el pleno, las "
                   "obras que cambian la localidad, los servicios, las crisis, la valoración en la radio y en El Muelle, la reelección y la corrupción, que puede "
                   "acabar en juicio, destitución y cárcel. Con solo la candidatura, puedes presentarte y ganar, cobrar el sueldo y aplicar tu programa, pero el "
                   "ayuntamiento se gobierna solo. Con no, nada de esto. Necesita la política municipal con efectos. ") + SERV,
                depende=D("politica_municipal", cuando=lambda c: c["politica_municipal"] == "efectos")),
        lista_p("alcaldia_campana", tr("La alcaldía: dificultad de la campaña"),
                {"normal": tr("normal"), "facil": tr("fácil"), "dificil": tr("difícil")},
                tr("Cuánto apoyo tienen tus rivales en las elecciones. Con normal, que es lo de serie, el de siempre; con fácil, menos; con difícil, más."), depende=CON),
        lista_p("alcaldia_crisis", tr("La alcaldía: crisis"),
                {"normal": tr("de vez en cuando"), "a_menudo": tr("a menudo"), "pocas": tr("pocas veces"), "nunca": tr("nunca")},
                tr("Cada cuánto llega una crisis a la localidad que gobiernas: un temporal, una huelga, un incendio, un escándalo o una guerra de bandas. Se decide "
                   "en el despacho o en el móvil, y cuesta dinero y apoyo; si no decides, pasa lo peor. Con de vez en cuando, que es lo de serie, alguna cada pocas "
                   "semanas; con a menudo, el doble; con pocas veces, menos; con nunca, no hay."), depende=TODO),
        lista_p("alcaldia_asuntos", tr("La alcaldía: asuntos del día"),
                {"normal": tr("uno al día"), "muchos": tr("muchos"), "pocos": tr("pocos")},
                tr("Cuántos asuntos te deja tu secretaria o secretario: peticiones, quejas, informes y visitas, algunos en el móvil. Con uno al día, que es lo de "
                   "serie; con muchos, dos; con pocos, uno cada dos o tres días. Si no los atiendes en su plazo, se resuelven solos, y no siempre bien."), depende=TODO),
        lista_p("alcaldia_corrupcion", tr("La alcaldía: riesgo de la corrupción"),
                {"normal": tr("normal"), "alto": tr("alto"), "bajo": tr("bajo")},
                tr("Lo deprisa que avanza una investigación cuando aceptas sobres, recalificas terrenos, colocas a tu banda o miras hacia otro lado, y lo deprisa "
                   "que se nota el hilo de un alcalde títere. Primero corren rumores, luego pregunta un periodista y al final una jueza abre una causa: juicio, "
                   "destitución, inhabilitación y, si el juicio y la cárcel están encendidos, cárcel. Con normal, que es lo de serie; con alto, más deprisa; con "
                   "bajo, más despacio."), depende=TODO),
        si_no("alcaldia_sin_elecciones", tr("La alcaldía: tomar el ayuntamiento sin elecciones"),
              tr("Con sí, que es lo de serie, en el móvil, en La alcaldía, puedes poner un alcalde títere chantajeándolo con un secreto suyo, o sacar adelante "
                 "una moción de censura con los concejales que compras o que te deben un favor. Gobiernas desde la sombra, por el móvil; si un periodista o una "
                 "jueza tiran del hilo, cae tu títere y la causa es para ti. Con no, solo se llega por las urnas."), depende=TODO),
    ]


def loc_def(p, mid):
    """Los datos de la alcaldía de esa localidad: su entrada o la plantilla de su tipo, o None si no tiene alcalde."""
    m = getattr(p, "mapas", {}).get(mid)
    if m is None or getattr(m, "tipo", "") not in AJ.lista("tipos_localidad") or getattr(m, "epoca", None):
        return None
    d = _por_id(LOCALIDADES, mid)
    plantilla = _por_id(LOCALIDADES, "_" + m.tipo) or {}
    out = dict(plantilla)
    out.update(d or {})
    out["id"] = mid
    out.setdefault("grupos", {"comerciantes": 1})
    for k, serie in (("concejales", 9), ("prestigio", 30), ("firmas", 40), ("fianza", 400), ("presupuesto", 1200), ("sueldo", 50)):
        out[k] = int(_num(out.get(k), serie))
    return out


def es_pb(p, mid):
    """¿Es la localidad cuya alcaldía lleva politica.py (Puerto Bravo)?"""
    d = loc_def(p, mid)
    return bool(d and d.get("politica"))


def niveles_txt(n):
    lista = AJ.lista("niveles_txt")
    k = max(0, min(len(lista) - 1, int(n) + 2))
    return lista[k] if lista else str(n)


# ====================================================================== el mixin
class Alcaldia:
    """Mixin de Politica (y así de Partida). Lo de cada localidad va en la ciudad (Partida.poder_ciudad["alcaldias"]) y
    lo tuyo (tu candidatura, tus cargos, tu investigación) con el protagonista (Jugador.poder["alcaldia"])."""

    # ------------------------------------------------------------------ el estado
    def alc_c(self):
        d = self.poc().setdefault("alcaldias", {})
        if not isinstance(d, dict):
            d = self.poc()["alcaldias"] = {}
        return d

    def alc_l(self, mid):
        c = self.alc_c()
        l = c.get(mid)
        if not isinstance(l, dict):
            l = c[mid] = {}
        for k, v in (("alcalde", None), ("eleccion", None), ("campana", None), ("jugador", None), ("titere", None), ("arcas", None),
                     ("niveles", {}), ("ordenanzas", []), ("pleno", None), ("obras", []), ("hechas", []), ("temporales", []), ("asuntos", []),
                     ("crisis", None), ("grupos", {}), ("programa", []), ("corrupcion", []), ("secreto", None), ("mocion", {}), ("anterior", None),
                     ("encuesta", -99), ("asunto_resto", 0.0)):
            if k not in l:
                l[k] = v.copy() if isinstance(v, (dict, list)) else v
        return l

    def alc_yo(self):
        d = self.po().setdefault("alcaldia", {})
        if not isinstance(d, dict):
            d = self.po()["alcaldia"] = {}
        for k, v in (("cand", None), ("firmas", {}), ("cargo", None), ("titeres", []), ("concejal", None), ("mandatos", 0), ("inhabilitado", -1),
                     ("inv", 0.0), ("fase", 0), ("delitos", []), ("causa", None), ("hilo", {}), ("periodista", False)):
            if k not in d:
                d[k] = v.copy() if isinstance(v, (dict, list)) else v
        return d

    def alc_localidades(self):
        return [mid for mid in getattr(self, "mapas", {}) if loc_def(self, mid) and (not hasattr(self, "mapa_jugable") or self.mapa_jugable(mid))]

    def alc_pb(self):
        """La localidad cuya alcaldía lleva politica.py (Puerto Bravo), o None."""
        return next((m for m in getattr(self, "mapas", {}) if es_pb(self, m)), None)

    def alc_nombre_loc(self, mid):
        m = self.mapas.get(mid)
        return m.nombre if m is not None else mid

    def alc_sec(self, mid):
        s = (loc_def(self, mid) or {}).get("secretaria")
        if isinstance(s, dict) and s.get("nombre"):
            return s["nombre"]
        return tr("Tu secretaria") if self.alc_l(mid).setdefault("_sec", random.choice("hm")) == "m" else tr("Tu secretario")

    # ------------------------------------------------------------------ quién manda
    def _alc_npc(self, rng=random, programa=None):
        g = rng.choice("hm")
        from . import gente as G
        try:
            n = "{} {}".format(rng.choice(G.nombres(g)), rng.choice(G.lista("apellidos")))
        except (IndexError, KeyError, TypeError):
            n = tr("Pilar Ramos") if g == "m" else tr("Luis Ramos")
        prog = programa or (rng.choice(PL.PROGRAMAS)["id"] if PL.PROGRAMAS else "")
        return {"nombre": n, "genero": g, "programa": prog}

    def alc_alcalde(self, mid):
        """{"nombre", "genero", "programa"} de quien manda (tú, tu títere o quien sea)."""
        l = self.alc_l(mid)
        if l.get("jugador"):
            return {"nombre": l["jugador"]["nombre"], "genero": l["jugador"]["genero"], "programa": "", "tu": True}
        if es_pb(self, mid):
            a = self.po_alcalde()
            if a:
                return {"nombre": a["nombre"], "genero": a["genero"], "programa": (PO.persona_def(a["id"]) or {}).get("programa", ""), "pid": a["id"]}
        if not isinstance(l.get("alcalde"), dict):
            d = loc_def(self, mid) or {}
            a = d.get("alcalde")
            l["alcalde"] = dict(a) if isinstance(a, dict) and a.get("nombre") else self._alc_npc()
            l["alcalde"].setdefault("genero", "h")
            l["alcalde"].setdefault("programa", "continuidad")
        return l["alcalde"]

    def alc_cargo(self, g):
        return PO.AJ.frase("cargo_alcalde_m" if g == "m" else "cargo_alcalde_h")

    def alc_eres_alcalde(self, mid):
        return bool(self.alc_l(mid).get("jugador")) and self.alc_yo().get("cargo") == mid

    def alc_titere(self, mid):
        return bool(self.alc_l(mid).get("titere")) and mid in self.alc_yo()["titeres"]

    def alc_gobiernas(self, mid):
        return self.alc_eres_alcalde(mid) or self.alc_titere(mid)

    def alc_gobernadas(self):
        yo = self.alc_yo()
        out = [yo["cargo"]] if yo.get("cargo") and self.alc_eres_alcalde(yo["cargo"]) else []
        return out + [m for m in yo["titeres"] if m not in out and self.alc_titere(m)]

    def alc_persona(self):
        """El protagonista como persona de poder.py, para la política de Puerto Bravo: candidat[o|a] o alcalde. None si no."""
        pb = self.alc_pb()
        if pb is None:
            return None
        yo = self.alc_yo()
        es = self.alc_eres_alcalde(pb) or (yo.get("cand") or {}).get("loc") == pb or self.poc().get("alcalde") == JUG
        if not es:
            return None
        l = self.alc_l(pb)
        j = self.j
        nombre = (l.get("jugador") or {}).get("nombre") or "{} {}".format(j.nombre, j.apellido).strip()
        g = (l.get("jugador") or {}).get("genero") or j.genero
        cargo = self.alc_cargo(g) if l.get("jugador") else (tr("candidata a la alcaldía") if g == "m" else tr("candidato a la alcaldía"))
        return {"id": JUG, "nombre": nombre, "genero": g, "cargo": cargo, "programa": "", "favores": [], "secretos": [], "relevos": [], "precio": 0,
                "aguante": 50, "caracter": "", "destinos": [], "lugar": "", "miedo": ""}

    def alc_programa(self, mid):
        """Tu programa como el de un candidato de politica.py: las promesas sumadas."""
        l = self.alc_l(mid)
        yo = self.alc_yo()
        ids = l.get("programa") if l.get("jugador") else ((yo.get("cand") or {}).get("programa") or [])
        ef = sumar([promesa_def(i) for i in ids or []])
        nombres = [promesa_def(i)["nombre"] for i in ids or [] if promesa_def(i)]
        d = {k: ef[k] for k in ("patrullas", "cierre_bares", "impuestos", "licencias", "precios", "camaras_puerto")}
        d.update(id=JUG, nombre=tr("de tu programa"), lema=", ".join(nombres) or tr("sin promesas"))
        return d

    # ------------------------------------------------------------------ presentarse
    def alc_requisitos(self, mid):
        d = loc_def(self, mid) or {}
        yo = self.alc_yo()
        rebaja = AJ("experiencia_prestigio") * int(yo.get("mandatos", 0))
        return {"prestigio": max(0, int(d.get("prestigio", 30) - rebaja)), "firmas": int(d.get("firmas", 40)), "fianza": int(d.get("fianza", 400))}

    def alc_campana(self, mid):
        """La campaña de esa localidad: {"cands", "apoyo", ...} (en Puerto Bravo, la de politica.py), o None."""
        if es_pb(self, mid):
            return self.poc().get("campana")
        return self.alc_l(mid).get("campana")

    def alc_eleccion(self, mid):
        return self.poc().get("eleccion") if es_pb(self, mid) else self.alc_l(mid).get("eleccion")

    def alc_motivo_registro(self, mid):
        """Por qué no puedes presentarte en esa localidad (vacío si puedes)."""
        if nivel(self) == "no":
            return tr("La alcaldía está apagada en Opciones o no hay política municipal con efectos.")
        yo = self.alc_yo()
        if (yo.get("cand") or {}).get("loc"):
            return tr("Ya eres candidat[o|a] en {loc}.").format(loc=self.alc_nombre_loc(yo["cand"]["loc"]))
        if self.alc_gobiernas(mid):
            return tr("Ya gobiernas aquí: te presentarás a la reelección cuando toque.")
        if yo.get("cargo"):
            return tr("Ya eres alcalde o alcaldesa en {loc}: no se puede tener dos alcaldías.").format(loc=self.alc_nombre_loc(yo["cargo"]))
        if int(yo.get("inhabilitado", -1)) >= self.dia:
            return tr("Estás inhabilitad[o|a] para cargos públicos hasta el día {d}.").format(d=yo["inhabilitado"])
        if self.alc_campana(mid):
            return tr("Las listas ya están cerradas: la campaña ha empezado. Prepárate para las próximas.")
        from .justicia import motivo_candidatura                 # cada motivo por separado (foro 982)
        if motivo_candidatura(self):
            return motivo_candidatura(self)
        if hasattr(self, "hon_graves") and (self.hon_graves() or self.hon_peso() > AJ("antecedentes_peso_max")):
            return tr("Tus antecedentes penales no te dejan: espera a que caduquen.")
        r = self.alc_requisitos(mid)
        if self.j.ciudadania < r["prestigio"]:
            return tr("Te falta prestigio entre los vecinos: piden {n} y tienes {t}.").format(n=r["prestigio"], t=int(self.j.ciudadania))
        f = yo["firmas"]
        n = int(f.get("n", 0)) if f.get("loc") == mid else 0
        if n < r["firmas"]:
            return tr("Te faltan firmas de apoyo: piden {n} y tienes {t}. Recógelas por la calle desde el móvil, en La alcaldía.").format(n=r["firmas"], t=n)
        return ""

    def alc_grupos_iniciales(self, mid):
        from . import grupos_ciudad as GC
        yo = self.alc_yo()
        base = AJ("apoyo_base") + self.j.ciudadania * AJ("apoyo_prestigio") + AJ("experiencia_apoyo") * int(yo.get("mandatos", 0))
        out = {}
        for g in (loc_def(self, mid) or {}).get("grupos", {}):
            v = base
            gc = grupo_def(g).get("grupo_ciudad")
            if gc and GC.activo(self) and hasattr(self, "gr_opinion"):
                v += self.gr_opinion(gc) * AJ("grupo_ciudad_factor")
            out[g] = round(max(0.0, min(100.0, v)), 1)
        return out

    def alc_registrar(self, mid):
        t = self.alc_motivo_registro(mid)
        if t:
            self.app.son("error")
            self.decir(PO.huecos(t), True)
            return ""
        r = self.alc_requisitos(mid)
        if not self.pagar(r["fianza"]):
            return ""
        yo = self.alc_yo()
        yo["cand"] = {"loc": mid, "programa": [], "grupos": self.alc_grupos_iniciales(mid), "extra": 0.0, "hoy": {}, "radio": False, "debate": False,
                      "pregunta": None, "fianza": r["fianza"], "reeleccion": False, "sucio": []}
        firmas = int(yo["firmas"].get("n", 0))
        yo["firmas"] = {}
        self.son("sello_biblioteca", cat="interfaz")
        self.j.stats["candidaturas"] = self.j.stats.get("candidaturas", 0) + 1
        return PO.huecos(AJ.frase("frases_registro", firmas=firmas, euros=r["fianza"], loc=self.alc_nombre_loc(mid)))

    def alc_firmas(self, mid):
        f = self.alc_yo()["firmas"]
        return int(f.get("n", 0)) if f.get("loc") == mid else 0

    def _alc_sumar_firmas(self, mid, n):
        yo = self.alc_yo()
        if yo["firmas"].get("loc") != mid:
            yo["firmas"] = {"loc": mid, "n": 0}
        yo["firmas"]["n"] = int(yo["firmas"].get("n", 0)) + int(n)
        return yo["firmas"]["n"]

    def _alc_lugares(self, mid, tipos=None):
        return [l for l in self.lugares.values() if l.mapa == mid and not getattr(l, "interior", False) and (tipos is None or l.tipo in tipos)]

    def alc_firmas_mision(self, mid, rng=random):
        """Una misión corta: unas paradas por la localidad, en sitios con gente. Al acabar, las firmas."""
        if self.mision or self.trabajo:
            self.app.son("error")
            self.decir(tr("Termina antes lo que tienes entre manos."), True)
            return False
        tipos = set()
        for e in ESCENARIOS:
            tipos.update(e["tipos"])
        cand = self._alc_lugares(mid, tipos) or self._alc_lugares(mid)
        if not cand:
            self.app.son("error")
            self.decir(tr("Aquí no hay dónde recoger firmas."), True)
            return False
        rng.shuffle(cand)
        paradas = cand[:max(1, AJ.entero("firmas_paradas"))]
        total = self.alc_requisitos(mid)["firmas"]
        por = max(1, int(round(total / len(paradas) * (0.8 + self.j.ciudadania / 250.0))))
        loc = self.alc_nombre_loc(mid)
        pasos = [{"tipo": "ir", "lugar": l.id, "texto": AJ.frase("frases_firmas_mision", loc=loc, lugar=l.nombre)} for l in paradas]

        def hecho():
            n = self._alc_sumar_firmas(mid, por * len(paradas))
            self.son("sello_biblioteca", cat="interfaz")
            self.decir(AJ.frase("frases_firmas_ok", n=n, total=total, loc=loc))
        self._empezar_repetible({"id": "alc_firmas", "titulo": tr("Firmas para tu candidatura en {loc}").format(loc=loc), "lugar": paradas[0].id,
                                 "pasos": pasos, "recompensa": {}, "al_completar": hecho})
        return True

    def alc_firmas_pagar(self, mid, rng=random):
        total = self.alc_requisitos(mid)["firmas"]
        falta = max(0, total - self.alc_firmas(mid))
        if not falta:
            return tr("Ya tienes todas las firmas.")
        euros = falta * AJ.entero("firmas_euros")
        if not self.pagar(euros):
            return ""
        n = self._alc_sumar_firmas(mid, falta)
        t = AJ.frase("frases_firmas_pagadas", n=falta, euros=euros, total=n)
        falsas = int(round(falta * AJ("firmas_falsas_pct") / 100.0 * rng.uniform(0.5, 1.5)))
        if falsas > 0:
            self._alc_sumar_firmas(mid, -falsas)
            t += " " + AJ.frase("frases_firmas_falsas", n=falsas)
        return t

    def alc_firmas_banda(self, mid):
        if int(self.j.banda or 0) <= 0:
            return ""
        if self.alc_yo()["firmas"].get("banda_dia") == self.dia:
            return tr("Los tuyos ya han salido hoy con la carpeta.")
        n = int(self.j.banda) * AJ.entero("firmas_banda")
        self._alc_sumar_firmas(mid, n)
        self.alc_yo()["firmas"]["banda_dia"] = self.dia
        if hasattr(self, "hon_sospechar"):
            self.hon_sospechar(2)
        return AJ.frase("frases_firmas_banda", n=n)

    # ------------------------------------------------------------------ la campaña
    def alc_cand(self, mid=None):
        c = self.alc_yo().get("cand")
        return c if c and (mid is None or c.get("loc") == mid) else None

    def _alc_grupos_c(self, mid):
        """Los apoyos que mueve la campaña: los de tu candidatura o, si te presentas a la reelección, los de tu gestión."""
        c = self.alc_cand(mid)
        if c and c.get("reeleccion"):
            return self.alc_l(mid)["grupos"]
        return c["grupos"] if c else {}

    def alc_apoyo(self, mid):
        """Tus puntos en la encuesta (en la escala de los candidatos de politica.py)."""
        c = self.alc_cand(mid)
        if not c:
            return 0.0
        gr = self._alc_grupos_c(mid)
        pesos = (loc_def(self, mid) or {}).get("grupos", {})
        tot = sum(pesos.values()) or 1.0
        media = sum(pesos[g] * float(gr.get(g, 30)) for g in pesos) / tot
        extra = float(c.get("extra", 0))
        if c.get("reeleccion"):
            for i in self.alc_l(mid).get("programa") or []:
                p = promesa_def(i)
                if p and p.get("cumple"):
                    extra += AJ("promesa_cumplida") if self._alc_cumplida(mid, p) else -AJ("promesa_rota")
        return max(1.0, media * AJ("apoyo_factor") + extra + AJ("experiencia_apoyo") * int(self.alc_yo().get("mandatos", 0)))

    def _alc_cumplida(self, mid, p):
        c = p.get("cumple") or {}
        l = self.alc_l(mid)
        if isinstance(c, dict) and c.get("obra"):
            return any(h.get("id") == c["obra"] for h in l["hechas"])
        if isinstance(c, dict) and c.get("ordenanza"):
            if es_pb(self, mid):
                return any(o.get("id") == c["ordenanza"] for o in self.poc().get("ordenanzas", []))
            return any(o.get("id") == c["ordenanza"] for o in l["ordenanzas"])
        return True

    def _alc_sync(self, mid):
        ca = self.alc_campana(mid)
        if ca and JUG in ca.get("cands", []):
            ca["apoyo"][JUG] = round(self.alc_apoyo(mid), 2)

    def _alc_mover(self, mid, deltas, factor=1.0):
        gr = self._alc_grupos_c(mid)
        for g, v in (deltas or {}).items():
            if g in gr:
                gr[g] = round(max(0.0, min(100.0, float(gr[g]) + float(v) * factor)), 1)
        self._alc_sync(mid)

    def alc_promesa(self, mid, pid):
        """Poner o quitar una promesa del programa. Al ponerla, mueve los apoyos de cada grupo."""
        c = self.alc_cand(mid)
        p = promesa_def(pid)
        if not c or not p or c.get("reeleccion"):
            return ""
        if pid in c["programa"]:
            c["programa"].remove(pid)
            self._alc_mover(mid, p["grupos"], -AJ("programa_factor"))
            return tr("Quitas del programa: {n}.").format(n=p["nombre"])
        if len(c["programa"]) >= AJ("programa_max"):
            return tr("Tu programa ya tiene {n} promesas: quita una antes.").format(n=AJ.entero("programa_max"))
        c["programa"].append(pid)
        self._alc_mover(mid, p["grupos"], AJ("programa_factor"))
        return tr("En tu programa: {n}. «{lema}».").format(n=p["nombre"], lema=p.get("lema", ""))

    def alc_en_campana(self, mid):
        return bool(self.alc_cand(mid)) and bool(self.alc_campana(mid)) and JUG in (self.alc_campana(mid) or {}).get("cands", [])

    def alc_motivo_accion(self, mid, accion):
        if not self.alc_en_campana(mid):
            return tr("La campaña aún no ha empezado.")
        c = self.alc_cand(mid)
        if c["hoy"].get(accion) == self.dia:
            return tr("Eso ya lo has hecho hoy. Mañana más.")
        if accion in ("radio", "debate") and c.get(accion):
            return tr("Eso ya lo has hecho en esta campaña.")
        return ""

    def alc_escenarios(self, mid):
        """[(escenario, lugar)] donde dar un mitin en esa localidad."""
        out = []
        for e in ESCENARIOS:
            ls = self._alc_lugares(mid, set(e["tipos"]))
            if ls:
                out.append((e, ls[0]))
        return out

    def alc_mitin(self, mid, eid, lid):
        t = self.alc_motivo_accion(mid, "mitin")
        if t or self.mision or self.trabajo:
            self.app.son("error")
            self.decir(t or tr("Termina antes lo que tienes entre manos."), True)
            return False
        l = self.lugares.get(lid)
        if l is None:
            return False
        self.alc_cand(mid)["hoy"]["mitin"] = self.dia

        def llegar():
            from . import menus_alcaldia
            menus_alcaldia.menu_discurso(self, mid, eid, lid)
        self._empezar_repetible({"id": "alc_mitin", "titulo": tr("Mitin en {lugar}").format(lugar=l.nombre), "lugar": l.id, "recompensa": {},
                                 "pasos": [{"tipo": "ir", "lugar": l.id, "texto": AJ.frase("frases_mitin_ir", lugar=l.nombre)}], "al_completar": llegar})
        return True

    def alc_discurso(self, mid, eid, lid, pid, rng=random):
        """El mitin: hablas de una promesa delante del público de ese sitio."""
        e = escenario_def(eid) or {"grupos": {}}
        p = promesa_def(pid)
        if not p or not self.alc_cand(mid):
            return ""
        f = AJ("mitin_puntos") / 5.0 * rng.uniform(0.7, 1.3) * (1 + self.j.ciudadania / 200.0)
        deltas = {}
        for g, v in p["grupos"].items():
            deltas[g] = v * e["grupos"].get(g, 0.4) * f
        for g, m in e["grupos"].items():                          # el público agradece que vayas, con poco que les guste
            deltas[g] = deltas.get(g, 0) + m * f
        self._alc_mover(mid, deltas)
        neto = sum(deltas.values())
        self.son("aplausos" if neto > 3 else "abucheos" if neto < 0 else "multitud", cat="interfaz")
        l = self.lugares.get(lid)
        reac = AJ.frase("frases_mitin_bien" if neto > 3 else "frases_mitin_mal" if neto < 0 else "frases_mitin_tibio")
        self.pasar_horas(AJ("mitin_horas"))
        return AJ.frase("frases_mitin", tema=p["nombre"], lugar=l.nombre if l else "", reaccion=reac)

    def alc_puerta(self, mid, rng=random):
        t = self.alc_motivo_accion(mid, "puerta")
        if t:
            self.app.son("error")
            return t
        c = self.alc_cand(mid)
        c["hoy"]["puerta"] = self.dia
        pesos = (loc_def(self, mid) or {}).get("grupos", {})
        gs = [g for g in pesos if pesos[g] > 0]
        g = max(gs, key=lambda x: pesos[x] * rng.uniform(0.5, 1.5)) if gs else None
        f = AJ("puerta_puntos") * (1 + self.j.ciudadania / 200.0)
        self._alc_mover(mid, {x: f * (1.0 if x == g else 0.3) for x in gs})
        self.son("timbre", cat="interfaz")
        self.pasar_horas(AJ("puerta_horas"))
        return AJ.frase("frases_puerta", loc=self.alc_nombre_loc(mid), grupo=PO.may(grupo_def(g)["nombre"]) if g else "")

    def alc_preguntas(self, tipo, n, rng=random):
        lista = [q for q in PREGUNTAS if q.get("tipo") == tipo] or [q for q in PREGUNTAS]
        lista = list(lista)
        rng.shuffle(lista)
        return lista[:max(1, n)]

    def alc_responder(self, mid, qid, k, factor=1.0):
        """Una respuesta (radio, debate o prensa): mueve los apoyos. Devuelve su fuerza (para el debate)."""
        q = pregunta_def(qid)
        if not q or not (0 <= k < len(q["respuestas"])):
            return 0.0
        r = q["respuestas"][k]
        self._alc_mover(mid, r["grupos"], factor)
        c = self.alc_cand(mid)
        if c and _num(r.get("apoyo"), 0):
            c["extra"] = float(c.get("extra", 0)) + _num(r.get("apoyo"), 0) * factor
            self._alc_sync(mid)
        return _num(r.get("fuerza"), 0)

    def alc_radio_hecha(self, mid):
        c = self.alc_cand(mid)
        if c:
            c["radio"] = True
            c["hoy"]["radio"] = self.dia

    def alc_debate_fin(self, mid, fuerza, rng=random):
        """El debate: según tus respuestas, tus rivales ganan o pierden apoyo."""
        c = self.alc_cand(mid)
        ca = self.alc_campana(mid)
        if not c or not ca:
            return ""
        c["debate"] = True
        c["hoy"]["debate"] = self.dia
        bien = fuerza + rng.uniform(-1, 1) > 1.5
        for x in ca["cands"]:
            if x != JUG:
                ca["apoyo"][x] = max(1.0, ca["apoyo"][x] + (-1 if bien else 1) * AJ("debate_rival") * rng.uniform(0.5, 1.2))
        if bien:
            c["extra"] = float(c.get("extra", 0)) + AJ("debate_rival")
        self._alc_sync(mid)
        self.son("aplausos" if bien else "abucheos", cat="interfaz")
        return AJ.frase("frases_debate_fin", veredicto=AJ.frase("frases_debate_bien" if bien else "frases_debate_mal"))

    def alc_rivales(self, mid):
        ca = self.alc_campana(mid) or {}
        return [x for x in ca.get("cands", []) if x != JUG]

    def alc_nombre_cand(self, mid, cid):
        if cid == JUG:
            return "{} {}".format(self.j.nombre, self.j.apellido).strip()
        if es_pb(self, mid):
            q = self.po_persona(cid)
            return q["nombre"] if q else cid
        q = ((self.alc_campana(mid) or {}).get("nombres") or {}).get(cid) or {}
        return q.get("nombre", cid)

    def alc_encuesta_txt(self, mid):
        ca = self.alc_campana(mid)
        if not ca:
            return ""
        tot = sum(ca["apoyo"].values()) or 1
        orden = sorted(ca["cands"], key=lambda c: -ca["apoyo"].get(c, 0))
        partes = [tr("{n}, {pct} por ciento").format(n=tr("tú") if c == JUG else self.alc_nombre_cand(mid, c), pct=int(round(100 * ca["apoyo"][c] / tot))) for c in orden]
        e = self.alc_eleccion(mid)
        return tr("Elecciones en {loc} dentro de {dias} días. Encuesta: {lista}.").format(loc=self.alc_nombre_loc(mid), dias=max(0, int(e or self.dia) - self.dia), lista="; ".join(partes))

    # ------------------------------------------------------------------ la campaña sucia
    def _alc_pillado(self, mid, que, delito="fraude_electoral"):
        """Te pillan: se anula tu candidatura, la policía te busca y queda para la investigación."""
        ca = self.alc_campana(mid)
        c = self.alc_cand(mid)
        if ca and JUG in ca["cands"] and len(ca["cands"]) > 1:
            ca["cands"].remove(JUG)
            ca["apoyo"].pop(JUG, None)
        if c and c.get("reeleccion") and self.alc_eres_alcalde(mid):
            pass                                                  # quien gobierna sigue gobernando hasta las elecciones, pero ya no se presenta
        self.alc_yo()["cand"] = None
        if not self.cfg["sin_policia"]:
            self.poner_busqueda(max(1, AJ.entero("pillado_estrellas")))
        self._alc_inv(AJ("inv_rumor"), delito)
        t = AJ.frase("frases_pillado", que=que)
        self.po_noticia(t, portada=True)
        self.app.son("error")
        return t

    def alc_comprar(self, mid, rng=random):
        if not self.alc_en_campana(mid):
            return ""
        euros = AJ.entero("comprar_euros")
        if not self.pagar(euros):
            return ""
        if rng.random() * 100 < AJ("comprar_pillado") * riesgo(self):
            return self._alc_pillado(mid, tr("compras votos con sobres"))
        c = self.alc_cand(mid)
        c["extra"] = float(c.get("extra", 0)) + AJ("comprar_puntos")
        c["sucio"].append("comprar")
        self._alc_sync(mid)
        if hasattr(self, "hon_sospechar"):
            self.hon_sospechar(AJ("dv_corrupcion") / 2.0)
        return AJ.frase("frases_comprar", euros=euros, loc=self.alc_nombre_loc(mid))

    def alc_trapos(self, mid, cid, rng=random):
        """Sacar los trapos sucios de un rival (fuera de Puerto Bravo: un informante; en Puerto Bravo, con sus secretos)."""
        ca = self.alc_campana(mid)
        if not self.alc_en_campana(mid) or cid not in ca["cands"] or cid == JUG:
            return ""
        euros = AJ.entero("trapos_euros")
        if not self.pagar(euros):
            return ""
        n = self.alc_nombre_cand(mid, cid)
        if rng.random() * 100 < AJ("trapos_pillado") * riesgo(self):
            return self._alc_pillado(mid, tr("pagas por basura contra {n}").format(n=n), "coacciones")
        if rng.random() * 100 >= AJ("trapos_ok"):
            return AJ.frase("frases_trapos_no", n=n)
        ca["apoyo"][cid] = max(1.0, ca["apoyo"][cid] - AJ("trapos_puntos"))
        secreto = rng.choice(AJ.lista("secretos_alcalde")) if AJ.lista("secretos_alcalde") else ""
        t = AJ.frase("frases_trapos_ok", n=n, secreto=secreto)
        self.po_noticia(t)
        self.son("po_secreto", cat="interfaz")
        return t

    def alc_banda_barrio(self, mid, rng=random):
        if not self.alc_en_campana(mid) or int(self.j.banda or 0) < AJ("banda_min"):
            return ""
        c = self.alc_cand(mid)
        if c["hoy"].get("banda") == self.dia:
            return tr("Los tuyos ya han hecho la ronda hoy.")
        c["hoy"]["banda"] = self.dia
        if rng.random() * 100 < AJ("banda_pillado") * riesgo(self):
            return self._alc_pillado(mid, tr("tu banda amenaza a los vecinos para que te voten"), "coacciones")
        c["extra"] = float(c.get("extra", 0)) + AJ("banda_puntos")
        c["sucio"].append("banda")
        self._alc_sync(mid)
        if hasattr(self, "hon_sospechar"):
            self.hon_sospechar(AJ("dv_corrupcion"))
        return AJ.frase("frases_banda", loc=self.alc_nombre_loc(mid))

    # ------------------------------------------------------------------ las elecciones
    def alc_en_campana_pb(self, ca, rng=random):
        """politica.py abre la campaña de Puerto Bravo: si te presentas (o vas a la reelección), entras en ella."""
        if nivel(self) == "no" or not isinstance(ca, dict):
            return
        pb = self.alc_pb()
        if pb is None:
            return
        self._alc_reeleccion(pb)
        if not self.alc_cand(pb):
            return
        f = factor_campana(self)
        for c in ca["cands"]:
            ca["apoyo"][c] = ca["apoyo"][c] * f
        if JUG not in ca["cands"]:
            ca["cands"].append(JUG)
        ca["apoyo"][JUG] = round(self.alc_apoyo(pb), 2)
        if ca.get("fraude") == JUG:
            ca["fraude"] = None
        self._alc_aviso_campana(pb)

    def _alc_reeleccion(self, mid):
        """Quien gobierna se presenta solo a la reelección."""
        if self.alc_eres_alcalde(mid) and not self.alc_cand():
            self.alc_yo()["cand"] = {"loc": mid, "programa": list(self.alc_l(mid)["programa"]), "grupos": None, "extra": 0.0, "hoy": {}, "radio": False,
                                     "debate": False, "pregunta": None, "fianza": 0, "reeleccion": True, "sucio": []}

    def _alc_aviso_campana(self, mid):
        ca = self.alc_campana(mid)
        if not ca:
            return
        rivales = ", ".join(self.alc_nombre_cand(mid, c) for c in ca["cands"] if c != JUG)
        e = self.alc_eleccion(mid)
        t = AJ.frase("frases_campana_tuya", loc=self.alc_nombre_loc(mid), dias=max(0, int(e or self.dia) - self.dia), rivales=rivales)
        self.son("po_recuento", cat="interfaz", vol=0.5)
        self.decir(t)

    def _alc_campana_nueva(self, mid, rng=random):
        """Fuera de Puerto Bravo: quien manda y uno o dos rivales, con su programa."""
        l = self.alc_l(mid)
        a = self.alc_alcalde(mid)
        nombres, apoyo, cands = {}, {}, []
        f = factor_campana(self) if self.alc_cand(mid) or self.alc_eres_alcalde(mid) else 1.0
        if not l.get("jugador"):
            nombres["npc0"] = dict(a)
            cands.append("npc0")
        for k in range(max(1, AJ.entero("rivales"))):
            nombres["r%d" % (k + 1)] = self._alc_npc(rng)
            cands.append("r%d" % (k + 1))
        for c in cands:
            apoyo[c] = rng.uniform(*sorted((PL.AJP("apoyo_min"), PL.AJP("apoyo_max")))) * f
            if c == "npc0" and l.get("titere"):
                apoyo[c] = self._alc_apoyo_gestion(mid)
        l["campana"] = {"cands": cands, "apoyo": apoyo, "nombres": nombres}
        self._alc_reeleccion(mid)
        if self.alc_cand(mid):
            l["campana"]["cands"].append(JUG)
            l["campana"]["apoyo"][JUG] = round(self.alc_apoyo(mid), 2)
            self._alc_aviso_campana(mid)

    def _alc_apoyo_gestion(self, mid):
        return max(1.0, self.alc_aprobacion(mid) * AJ("apoyo_factor"))

    def _alc_recuento(self, mid, rng=random, hablar=True):
        """Fuera de Puerto Bravo: el recuento. Concejales por reparto proporcional (el método de los cocientes); manda quien tiene mayoría absoluta o, si nadie, la lista más votada."""
        l = self.alc_l(mid)
        ca = l.get("campana")
        if not ca:
            self._alc_campana_nueva(mid, rng)
            ca = l["campana"]
        d = loc_def(self, mid) or {}
        votos = {c: max(1.0, ca["apoyo"].get(c, 30) + rng.uniform(-PL.AJP("ruido"), PL.AJP("ruido"))) for c in ca["cands"]}
        tot = sum(votos.values())
        pct = {c: int(round(100 * v / tot)) for c, v in votos.items()}
        esc = PL.escanos(votos, int(d.get("concejales", 9)))
        mayoria = int(d.get("concejales", 9)) // 2 + 1
        ganador = next((c for c in votos if esc[c] >= mayoria), None) or max(votos, key=votos.get)
        l["campana"] = None
        l["eleccion"] = self.dia + max(PL.AJP.entero("campana_dias") + 1, PL.AJP.entero("dias_elecciones"))
        titere_sigue = l.get("titere") and ganador == "npc0"
        if ganador != JUG:
            nuevo = dict(ca["nombres"].get(ganador) or self._alc_npc(rng))
            l["alcalde"] = nuevo
            if not self.alc_cand(mid):
                pr = PL.programa_def(nuevo.get("programa"))
                self.po_noticia(AJ.frase("frases_npc_elecciones", loc=self.alc_nombre_loc(mid), n=nuevo["nombre"], programa=tr("la alcaldía {v}").format(v=pr["nombre"]) if pr else ""))
        if l.get("titere") and not titere_sigue:
            self._alc_fin_titere(mid, hablar=False)
        self.alc_tras_recuento(mid, ganador, votos, esc, pct, hablar=hablar)
        return ganador

    def alc_tras_recuento(self, mid, ganador, votos, esc, pct, hablar=True):
        """Lo que pasa contigo tras un recuento (también el de Puerto Bravo, desde politica.py)."""
        if nivel(self) == "no":
            return
        yo = self.alc_yo()
        l = self.alc_l(mid)
        era = self.alc_eres_alcalde(mid)
        if era:
            yo["mandatos"] = int(yo.get("mandatos", 0)) + 1
        if (yo.get("concejal") or {}).get("loc") == mid:
            yo["concejal"] = None
        if es_pb(self, mid) and l.get("titere") and ganador != l["titere"].get("pid"):
            self._alc_fin_titere(mid, hablar=False)
        c = self.alc_cand(mid)
        partes = []
        n = self.alc_concejales(mid)
        if c and JUG in votos:
            if not c.get("reeleccion") and c.get("fianza"):
                if pct.get(JUG, 0) >= AJ("fianza_devuelve_pct"):
                    self.j.banco += int(c["fianza"])
                    partes.append(AJ.frase("frases_fianza_vuelve", euros=c["fianza"]))
                else:
                    l["arcas"] = (l["arcas"] or 0) + int(c["fianza"])
                    partes.append(AJ.frase("frases_fianza_pierde"))
            if ganador == JUG:
                cargo = self.alc_cargo(self.j.genero)
                if era:
                    l["jugador"]["concejales"] = esc.get(JUG, 0)
                    partes.insert(0, AJ.frase("frases_reelegid", loc=self.alc_nombre_loc(mid), cargo=cargo, esc=esc.get(JUG, 0)))
                else:
                    self._alc_posesion(mid, esc.get(JUG, 0), c)
                    clave = "frases_ganas" if esc.get(JUG, 0) > n // 2 else "frases_ganas_minoria"
                    partes.insert(0, AJ.frase(clave, cargo=cargo, loc=self.alc_nombre_loc(mid), esc=esc.get(JUG, 0), n=n, sec=self.alc_sec(mid)))
                self.son("aplausos", cat="interfaz")
            else:
                if era:
                    self._alc_cesar(mid, "elecciones", hablar=False, relevo=False)
                if esc.get(JUG, 0):
                    yo["concejal"] = {"loc": mid, "esc": int(esc[JUG])}
                partes.insert(0, AJ.frase("frases_pierdes", loc=self.alc_nombre_loc(mid), pct=pct.get(JUG, 0),
                                          concejal=AJ.frase("frases_concejal", esc=esc[JUG]) if esc.get(JUG, 0) else ""))
            yo["cand"] = None
            self.po_noticia(partes[0], portada=True)
            if hablar:
                self.decir(PO.huecos(" ".join(partes)))
        elif era:
            self._alc_cesar(mid, "elecciones", hablar=hablar, relevo=False)

    def _alc_posesion(self, mid, esc, c):
        """Tomas posesión: el despacho, las arcas, tu programa y los apoyos de la campaña."""
        l = self.alc_l(mid)
        yo = self.alc_yo()
        d = loc_def(self, mid) or {}
        a = self.alc_alcalde(mid)
        l["anterior"] = a.get("pid") if es_pb(self, mid) else dict(a)
        l["jugador"] = {"nombre": "{} {}".format(self.j.nombre, self.j.apellido).strip(), "genero": self.j.genero, "desde": self.dia, "concejales": int(esc)}
        l["grupos"] = dict(c.get("grupos") or self.alc_grupos_iniciales(mid))
        l["programa"] = list(c.get("programa") or [])
        l["niveles"] = {}
        l["corrupcion"] = []
        if l.get("arcas") is None:
            l["arcas"] = int(d.get("presupuesto", 1200) * AJ("arcas_dias"))
        yo["cargo"] = mid
        yo["concejal"] = None
        if es_pb(self, mid):
            self.poc()["alcalde"] = JUG
        self.j.stats["alcaldias"] = self.j.stats.get("alcaldias", 0) + 1

    def _alc_cesar(self, mid, motivo, hablar=True, relevo=True):
        """Dejas la alcaldía (dimisión, moción, elecciones o condena). Con relevo, alguien gobierna en funciones."""
        l = self.alc_l(mid)
        yo = self.alc_yo()
        cargo = self.alc_cargo((l.get("jugador") or {}).get("genero", self.j.genero))
        l["jugador"] = None
        if yo.get("cargo") == mid:
            yo["cargo"] = None
        c = self.alc_cand(mid)
        if c and c.get("reeleccion"):
            yo["cand"] = None
        l["niveles"], l["corrupcion"], l["asuntos"], l["crisis"], l["pleno"] = {}, [], [], None, None
        n = ""
        if es_pb(self, mid):
            d = self.poc()
            if d.get("pleno") and d["pleno"].get("alc"):
                d["pleno"] = None
            if relevo:
                self.po_al_caer(JUG)
                ant = l.get("anterior")
                if not (isinstance(ant, str) and PO.persona_def(ant) and not self.po_caida(ant)):
                    pos = self.po_candidatos_posibles()
                    ant = pos[0]["id"] if pos else None
                d["alcalde"] = ant
            a = self.po_alcalde()
            n = a["nombre"] if a else ""
        else:
            if relevo:
                ant = l.get("anterior")
                l["alcalde"] = dict(ant) if isinstance(ant, dict) and ant.get("nombre") else self._alc_npc()
                e = l.get("eleccion")
                l["eleccion"] = min(int(e if e is not None else self.dia + 99), self.dia + PL.AJP.entero("campana_dias") + 1)
            n = self.alc_alcalde(mid)["nombre"]
        t = AJ.frase("frases_cese_" + motivo, cargo=cargo, loc=self.alc_nombre_loc(mid), n=n)
        if t:
            self.po_noticia(t, portada=True)
            if hablar:
                self.decir(t)
        return t

    def alc_dimitir(self, mid):
        if not self.alc_eres_alcalde(mid):
            return ""
        return self._alc_cesar(mid, "dimision", hablar=False)

    # ------------------------------------------------------------------ la valoración
    def alc_aprobacion(self, mid):
        l = self.alc_l(mid)
        pesos = (loc_def(self, mid) or {}).get("grupos", {})
        tot = sum(pesos.values()) or 1.0
        if not l["grupos"]:
            l["grupos"] = {g: float(AJ("reposo")) for g in pesos}
        return sum(pesos[g] * float(l["grupos"].get(g, AJ("reposo"))) for g in pesos) / tot

    def _alc_tocar(self, mid, grupos=None, todos=0.0):
        l = self.alc_l(mid)
        self.alc_aprobacion(mid)
        for g in l["grupos"]:
            l["grupos"][g] = round(max(0.0, min(100.0, float(l["grupos"][g]) + float((grupos or {}).get(g, 0)) + float(todos))), 1)

    # ------------------------------------------------------------------ el presupuesto
    def alc_nivel_partida(self, mid, pid):
        return int(self.alc_l(mid)["niveles"].get(pid, 0))

    def alc_cambiar_partida(self, mid, pid, d):
        if not self.alc_gobiernas(mid) or not gobierno(self) or not partida_def(pid):
            return None
        n = max(-2, min(2, self.alc_nivel_partida(mid, pid) + int(d)))
        self.alc_l(mid)["niveles"][pid] = n
        return n

    def _alc_fuentes_partidas(self, mid):
        out = []
        for p in PARTIDAS:
            n = self.alc_nivel_partida(mid, p["id"])
            if not n:
                continue
            f = {}
            for k, v in p["efectos_nivel"].items():
                f[k] = 1.0 + v * n if k in MULTIPLICAN else v * n
            f["tarifas"] = {t: max(0.1, 1.0 + v * n) for t, v in p["tarifas_nivel"].items()}
            out.append(f)
        return out

    def alc_fuentes(self, mid, local=True):
        """Lo que cambia en esa localidad: las obras terminadas (gobierne quien gobierne), y si gobiernas tú, tu programa,
        el presupuesto, tus ordenanzas, lo de las crisis y lo que dejas pasar."""
        l = self.alc_l(mid)
        out = [obra_def(h.get("id")) for h in l["hechas"] if not h.get("defecto")]
        if self.alc_gobiernas(mid) or l.get("jugador"):
            if not es_pb(self, mid) and l.get("jugador"):
                out.append(self.alc_programa(mid))
            if gobierno(self):
                out += self._alc_fuentes_partidas(mid)
                out += [dict(t) for t in l["temporales"] if int(t.get("hasta", 0)) >= self.dia]
                out += [corrupcion_def(c) for c in l["corrupcion"]]
                if not es_pb(self, mid):
                    out += [ordenanza_def(o.get("id")) for o in l["ordenanzas"] if int(o.get("hasta", 0)) >= self.dia]
        return [f for f in out if f]

    def alc_efectos_extra(self):
        """Para politica.po_efectos: lo de la alcaldía que cambia la ciudad. Lo de Puerto Bravo vale en todas partes (como su
        alcalde); lo de las demás localidades, mientras estás allí."""
        if nivel(self) == "no":
            return []
        out = []
        aqui = getattr(getattr(self, "mundo", None), "id", None)
        for mid in list(self.alc_c()):
            if (mid == aqui or es_pb(self, mid)) and loc_def(self, mid):
                out += self.alc_fuentes(mid)
        return out

    def alc_cuentas(self, mid):
        """(ingresos, gastos) de un día en las arcas."""
        l = self.alc_l(mid)
        d = loc_def(self, mid) or {}
        pres = float(d.get("presupuesto", 1200))
        ef = sumar(self.alc_fuentes(mid))
        ing = pres * (1 + sum(p["ingresos_nivel"] * self.alc_nivel_partida(mid, p["id"]) for p in PARTIDAS) / 100.0) * ef["ingresos"]
        gas = pres * (AJ("gasto_fijo_pct") + sum(p["coste_nivel"] * self.alc_nivel_partida(mid, p["id"]) for p in PARTIDAS)) / 100.0     # el coste de cada nivel, en tanto por ciento del presupuesto
        gas += sum(_num((corrupcion_def(c) or {}).get("arcas_dia"), 0) for c in l["corrupcion"])
        if l.get("jugador"):
            gas += float(d.get("sueldo", 50))
        return int(round(ing)), int(round(gas))

    # ------------------------------------------------------------------ el pleno
    def alc_concejales(self, mid):
        if es_pb(self, mid):
            return PL.AJP.entero("concejales")
        return int((loc_def(self, mid) or {}).get("concejales", 9))

    def alc_tuyos(self, mid):
        l = self.alc_l(mid)
        if l.get("jugador"):
            return int(l["jugador"].get("concejales", 0))
        if l.get("titere"):
            return int(l["titere"].get("concejales", 0))
        return 0

    def alc_pleno(self, mid):
        if es_pb(self, mid):
            pl = self.poc().get("pleno")
            return pl if pl and pl.get("alc") else None
        return self.alc_l(mid).get("pleno")

    def alc_motivo_pleno(self, mid):
        if not self.alc_gobiernas(mid) or not gobierno(self):
            return tr("Solo quien gobierna lleva ordenanzas al pleno.")
        if es_pb(self, mid) and self.poc().get("pleno"):
            return tr("Ya hay un pleno convocado: espera a que se vote.")
        if self.alc_pleno(mid):
            return tr("Ya hay un pleno convocado: espera a que se vote.")
        return ""

    def alc_ordenanzas_posibles(self, mid):
        if es_pb(self, mid):
            vigor = {o.get("id") for o in self.poc().get("ordenanzas", []) if int(o.get("hasta", 0)) >= self.dia}
        else:
            vigor = {o.get("id") for o in self.alc_l(mid)["ordenanzas"] if int(o.get("hasta", 0)) >= self.dia}
        return [o for o in ORDENANZAS if o["id"] not in vigor]

    def alc_proponer(self, mid, oid):
        t = self.alc_motivo_pleno(mid)
        o = ordenanza_def(oid)
        if t or not o:
            if t:
                self.app.son("error")
            return t
        dias = max(1, AJ.entero("pleno_aviso"))
        pl = {"dia": self.dia + dias, "ordenanza": oid, "votos": 0, "comprados": 0, "alc": True, "convencer": False, "negociado": 0}
        if es_pb(self, mid):
            self.poc()["pleno"] = pl
        else:
            self.alc_l(mid)["pleno"] = pl
        t = AJ.frase("frases_pleno_propuesta", loc=self.alc_nombre_loc(mid), ordenanza=o["nombre"], dias=dias)
        self.po_noticia(t)
        return t

    def alc_base_pleno(self, mid, o, rng=random):
        """Los votos a favor sin contar lo que muevas: los tuyos y una parte del resto, según tu aprobación y lo que guste la ordenanza."""
        n = self.alc_concejales(mid)
        t = min(n, self.alc_tuyos(mid))
        pesos = (loc_def(self, mid) or {}).get("grupos", {})
        tot = sum(pesos.values()) or 1.0
        gusto = sum(pesos.get(g, 0) * v for g, v in (o.get("grupos") or {}).items()) / tot
        afin = AJ("pleno_afinidad") / 100.0 + (self.alc_aprobacion(mid) - 50) / 200.0 + gusto / 20.0
        afin = max(0.0, min(1.0, afin))
        return t + (n - t) * afin + rng.uniform(-AJ("pleno_ruido"), AJ("pleno_ruido"))

    def alc_pleno_mover(self, mid, votos):
        pl = self.alc_pleno(mid)
        if pl:
            pl["votos"] = int(pl.get("votos", 0)) + int(votos)

    def alc_negociar(self, mid, gid):
        pl = self.alc_pleno(mid)
        l = self.alc_l(mid)
        if not pl:
            return ""
        euros = AJ.entero("negociar_euros")
        l["arcas"] = int(l.get("arcas") or 0) - euros
        pl["negociado"] = int(pl.get("negociado", 0)) + 1
        self.alc_pleno_mover(mid, AJ.entero("negociar_votos"))
        self._alc_tocar(mid, {gid: AJ("negociar_grupo")})
        self.son("po_favor", cat="interfaz")
        return AJ.frase("frases_negociar", grupo=grupo_def(gid)["nombre"], votos=AJ.entero("negociar_votos"))

    def alc_convencer(self, mid, rng=random):
        pl = self.alc_pleno(mid)
        if not pl or pl.get("convencer"):
            return tr("Ya hablaste con los indecisos.") if pl else ""
        pl["convencer"] = True
        if rng.random() * 100 < AJ("convencer_prob") + self.j.ciudadania / 4.0:
            self.alc_pleno_mover(mid, AJ.entero("convencer_votos"))
            return AJ.frase("frases_convencer_ok", votos=AJ.entero("convencer_votos"))
        return AJ.frase("frases_convencer_no")

    def alc_sobornar_pleno(self, mid, n=1, rng=random):
        pl = self.alc_pleno(mid)
        if not pl:
            return ""
        n = max(0, min(AJ.entero("sobornar_max") - int(pl.get("comprados", 0)), int(n)))
        if n <= 0:
            return tr("Ya no quedan concejales dispuestos a venderse.")
        euros = n * AJ.entero("sobornar_euros")
        if not self.pagar(euros):
            return ""
        pl["comprados"] = int(pl.get("comprados", 0)) + n
        if rng.random() * 100 < AJ("sobornar_pillado") * riesgo(self):
            pl["votos"] = 0
            pl["comprados"] = AJ.entero("sobornar_max")
            self._alc_inv(AJ("inv_rumor"), "coacciones")
            if not self.cfg["sin_policia"]:
                self.poner_busqueda(1)
            t = AJ.frase("frases_soborno_pillado")
            self.po_noticia(t, portada=True)
            self.app.son("error")
            return t
        self.alc_pleno_mover(mid, n)
        self.son("po_chantaje", cat="interfaz")
        return AJ.frase("frases_soborno_ok", n=n, euros=euros)

    def _alc_votar(self, mid, rng=random, hablar=True):
        """Fuera de Puerto Bravo: la votación de tu ordenanza (en Puerto Bravo la hace politica.po_votar_pleno)."""
        l = self.alc_l(mid)
        pl = l.get("pleno")
        l["pleno"] = None
        o = ordenanza_def(pl["ordenanza"]) if pl else None
        if not o:
            return None
        n = self.alc_concejales(mid)
        a = max(0, min(n, int(round(self.alc_base_pleno(mid, o, rng))) + int(pl.get("votos", 0))))
        c = n - a
        sale = a > c
        t = AJ.frase("frases_pleno_tuyo", loc=self.alc_nombre_loc(mid), ordenanza=o["nombre"], a=a, c=c,
                     resultado=PL.AJP.frase("frases_pleno_sale" if sale else "frases_pleno_cae"))
        self.po_noticia(t)
        if hablar:
            self.son("po_mazo", cat="interfaz")
            self.decir(t)
        self.alc_tras_pleno(mid, o, sale)
        return sale

    def alc_tras_pleno(self, mid, o, sale):
        if not o:
            return
        if sale:
            if not es_pb(self, mid):
                l = self.alc_l(mid)
                l["ordenanzas"] = [x for x in l["ordenanzas"] if x.get("id") != o["id"]] + [{"id": o["id"], "hasta": self.dia + int(o.get("dias", 20))}]
            self._alc_tocar(mid, o.get("grupos"))
        else:
            self._alc_tocar(mid, todos=-1)

    # ------------------------------------------------------------------ las obras
    def alc_obras_posibles(self, mid):
        l = self.alc_l(mid)
        hechas = {h.get("id") for h in l["hechas"]} | {o.get("id") for o in l["obras"]}
        n = self.alc_concejales(mid)
        tipos = {x.tipo for x in self._alc_lugares(mid)} | {x.tipo for x in self.lugares.values() if x.mapa == mid}
        out = []
        for o in OBRAS:
            if o["id"] in hechas:
                continue
            if o.get("requiere") and not set(o["requiere"]) & tipos:
                continue
            if int(_num(o.get("concejales_min"), 0)) > n or n > int(_num(o.get("concejales_max"), 999)):
                continue
            out.append(o)
        return out

    def alc_coste_obra(self, o, barata):
        return int(round(o["coste"] * (AJ("obra_barata_coste") / 100.0 if barata else 1.0)))

    def alc_contratar(self, mid, oid, barata=False, mordida=False, rng=random):
        o = obra_def(oid)
        l = self.alc_l(mid)
        if not o or not self.alc_gobiernas(mid) or not gobierno(self):
            return ""
        if len(l["obras"]) >= AJ("obras_max"):
            self.app.son("error")
            return tr("Ya hay {n} obras en marcha: espera a que acabe alguna.").format(n=AJ.entero("obras_max"))
        coste = self.alc_coste_obra(o, barata)
        if int(l.get("arcas") or 0) < coste:
            self.app.son("error")
            return tr("No hay dinero en las arcas: la obra cuesta {c} euros y hay {a}.").format(c=coste, a=int(l.get("arcas") or 0))
        l["arcas"] = int(l["arcas"]) - coste
        empresa = tr("una empresa barata que no pregunta") if barata else tr("una constructora seria")
        l["obras"].append({"id": oid, "barata": bool(barata), "fin": self.dia + o["dias"], "defecto": bool(barata and rng.random() * 100 < AJ("obra_barata_defecto")),
                           "visto": -1, "empresa": empresa})
        self.son("go_obras", cat="interfaz")
        t = AJ.frase("frases_obra_empieza", obra=o["nombre"], loc=self.alc_nombre_loc(mid), empresa=empresa, dias=o["dias"])
        if barata and mordida:
            euros = int(round(o["coste"] * AJ("mordida_pct") / 100.0))
            self.j.dinero += euros
            self._alc_inv(AJ("inv_rumor") / 2.0, "soborno")
            t += " " + AJ.frase("frases_mordida", euros=euros, empresa=empresa)
        self.po_noticia(t)
        return t

    def alc_ver_obra(self, mid, k):
        """Ir a ver las obras: una misión corta a un sitio de la localidad. Al llegar, aceleran y, si recortan, lo ves."""
        l = self.alc_l(mid)
        if not (0 <= k < len(l["obras"])) or self.mision or self.trabajo:
            self.app.son("error")
            return False
        ob = l["obras"][k]
        o = obra_def(ob["id"])
        tipos = set(o.get("requiere") or []) if o else set()
        cand = self._alc_lugares(mid, tipos) if tipos else []
        cand = cand or self._alc_lugares(mid)
        if not cand:
            return False
        sitio = cand[0]

        def llegar():
            self.decir(self.alc_obra_vista(mid, ob))
        self._empezar_repetible({"id": "alc_obra", "titulo": tr("Ver las obras de {obra}").format(obra=o["nombre"] if o else ""), "lugar": sitio.id, "recompensa": {},
                                 "pasos": [{"tipo": "ir", "lugar": sitio.id, "texto": tr("Las obras de {obra} están junto a {lugar}. Ve a verlas.").format(obra=o["nombre"] if o else "", lugar=sitio.nombre)}],
                                 "al_completar": llegar})
        return True

    def alc_obra_vista(self, mid, ob, rng=random):
        o = obra_def(ob.get("id"))
        if not o or ob.get("visto") == self.dia:
            return ""
        ob["visto"] = self.dia
        ob["fin"] = max(self.dia + 1, int(ob["fin"]) - AJ.entero("obra_ver_dias"))
        self._alc_tocar(mid, todos=0.5)
        self.son("go_obras", cat="interfaz")
        t = AJ.frase("frases_obra_ver", obra=o["nombre"])
        if ob.get("defecto") and rng.random() * 100 < AJ("obra_ver_pillar"):
            ob["defecto"] = False
            t += " " + AJ.frase("frases_obra_pillas", empresa=ob.get("empresa", ""), obra=o["nombre"])
        return t

    def _alc_dia_obras(self, mid):
        l = self.alc_l(mid)
        for ob in [x for x in l["obras"] if int(x.get("fin", 0)) <= self.dia]:
            l["obras"].remove(ob)
            o = obra_def(ob.get("id"))
            if not o:
                continue
            l["hechas"].append({"id": o["id"], "dia": self.dia, "defecto": bool(ob.get("defecto"))})
            loc = self.alc_nombre_loc(mid)
            if ob.get("defecto"):
                t = AJ.frase("frases_obra_defecto", obra=o["nombre"], loc=loc)
                self._alc_tocar(mid, todos=-4)
                self._alc_inv(AJ("inv_rumor") / 3.0, "")
                self.po_noticia(t, portada=True)
            else:
                t = AJ.frase("frases_obra_fin", obra=o["nombre"], loc=loc) if self.alc_gobiernas(mid) else AJ.frase("frases_inauguracion_sin_ti", obra=o["nombre"], loc=loc)
                self._alc_tocar(mid, o["grupos"])
                self.po_noticia(t)
                if o.get("limpieza") and hasattr(self, "limpieza_zona"):
                    self.limpieza_cambiar(self.limpieza_zona(mid, "mar"), o["limpieza"], hablar=False)
            if self.alc_gobiernas(mid):
                self.son("aplausos" if not ob.get("defecto") else "abucheos", cat="interfaz")
                self.decir(t)

    def alc_reparar(self, mid, oid):
        l = self.alc_l(mid)
        h = next((x for x in l["hechas"] if x.get("id") == oid and x.get("defecto")), None)
        o = obra_def(oid)
        if not h or not o:
            return ""
        coste = int(o["coste"] * AJ("obra_reparar_pct") / 100.0)
        if int(l.get("arcas") or 0) < coste:
            self.app.son("error")
            return tr("No hay dinero en las arcas para repararla: cuesta {c} euros.").format(c=coste)
        l["arcas"] = int(l["arcas"]) - coste
        h["defecto"] = False
        self.son("go_obras", cat="interfaz")
        return tr("Reparada {obra}, por {c} euros. Ahora sí funciona.").format(obra=o["nombre"], c=coste)

    # ------------------------------------------------------------------ asuntos y crisis
    def alc_impacto_arcas(self, mid, op):
        arcas = _num(op.get("arcas"), 0)
        return int(arcas * (1 - AJ("servicio_ahorro") / 100.0)) if arcas < 0 and op.get("servicio") and self.alc_nivel_partida(mid, op["servicio"]) > 0 else int(arcas)

    def _alc_aplicar(self, mid, op):
        l = self.alc_l(mid)
        l["arcas"] = int(l.get("arcas") or 0) + self.alc_impacto_arcas(mid, op)
        self._alc_tocar(mid, op.get("grupos"), _num(op.get("aprobacion"), 0))
        if _num(op.get("prestigio"), 0):
            self.cambiar_ciudadania(_num(op.get("prestigio"), 0))
        if _num(op.get("euros"), 0):
            self.j.dinero += int(_num(op.get("euros"), 0))
        if _num(op.get("investigacion"), 0):
            self._alc_inv(_num(op.get("investigacion"), 0), op.get("delito") or "soborno")
        if int(_num(op.get("dias"), 0)) > 0:
            t = {k: op[k] for k in SUMAN + MULTIPLICAN + ("camaras_puerto", "camaras", "tarifas") if k in op}
            t["hasta"] = self.dia + int(_num(op.get("dias"), 0))
            l["temporales"].append(t)
        if op.get("limpieza") and hasattr(self, "limpieza_zona"):
            self.limpieza_cambiar(self.limpieza_zona(mid, "mar"), op["limpieza"], hablar=False)
        if op.get("sonido"):
            self.son(op["sonido"], cat="interfaz")

    def alc_asuntos(self, mid, movil=False):
        out = []
        for k, a in enumerate(self.alc_l(mid)["asuntos"]):
            d = asunto_def(a.get("id"))
            if d and (not movil or d.get("movil")):
                out.append((k, a, d))
        return out

    def alc_resolver_asunto(self, mid, k, i):
        l = self.alc_l(mid)
        if not (0 <= k < len(l["asuntos"])):
            return ""
        d = asunto_def(l["asuntos"][k].get("id"))
        if not d or not (0 <= i < len(d["opciones"])):
            return ""
        del l["asuntos"][k]
        op = d["opciones"][i]
        self._alc_aplicar(mid, op)
        self.son("sello_biblioteca", cat="interfaz")
        return str(op.get("resultado") or tr("Hecho: {t}.").format(t=op["texto"]))

    def _alc_nuevo_asunto(self, mid, rng=random):
        l = self.alc_l(mid)
        v = _cfg(self, "alcaldia_asuntos", "normal")
        l["asunto_resto"] = float(l.get("asunto_resto", 0)) + AJ("asuntos_" + v if v in ("muchos", "pocos") else "asuntos_normal")
        while l["asunto_resto"] >= 1 and len(l["asuntos"]) < AJ("asuntos_max"):
            l["asunto_resto"] -= 1
            usados = {a.get("id") for a in l["asuntos"]}
            cand = [a for a in ASUNTOS if a["id"] not in usados and self._alc_vale(mid, a)]
            if not cand:
                break
            a = rng.choice(cand)
            l["asuntos"].append({"id": a["id"], "dia": self.dia, "plazo": self.dia + AJ.entero("asunto_plazo")})
            if a.get("movil") and self.alc_gobiernas(mid):
                self.son("notificacion", cat="interfaz")
                self.decir(AJ.frase("frases_asunto_movil", sec=self.alc_sec(mid), texto=a["texto"]))
        l["asunto_resto"] = min(1.0, l["asunto_resto"])

    def _alc_vale(self, mid, x):
        """¿Pega en esta localidad? Un asunto o una crisis con «grupo» solo si ese grupo pesa aquí; con «requiere», si hay ese tipo de sitio."""
        pesos = (loc_def(self, mid) or {}).get("grupos", {})
        if x.get("grupo") and pesos.get(x["grupo"], 0) <= 0:
            return False
        req = x.get("requiere")
        if isinstance(req, list) and req:
            return any(l.tipo in req for l in self.lugares.values() if l.mapa == mid)
        return True

    def _alc_vencidos(self, mid):
        l = self.alc_l(mid)
        for a in [a for a in l["asuntos"] if int(a.get("plazo", 0)) < self.dia]:
            l["asuntos"].remove(a)
            d = asunto_def(a.get("id"))
            if d:
                self._alc_aplicar(mid, d["opciones"][d["ignorar"]])
        cr = l.get("crisis")
        if cr and int(cr.get("plazo", 0)) < self.dia:
            l["crisis"] = None
            d = crisis_def(cr.get("id"))
            if d:
                op = d["opciones"][d["ignorar"]]
                self._alc_aplicar(mid, op)
                t = AJ.frase("frases_crisis_sola", nombre=d["nombre"], loc=self.alc_nombre_loc(mid), texto=op["texto"])
                self.po_noticia(t, portada=True)
                self.decir(t)

    def alc_nueva_crisis(self, mid, cid=None, rng=random):
        l = self.alc_l(mid)
        cand = [c for c in CRISIS if self._alc_vale(mid, c)] if cid is None else [crisis_def(cid)]
        cand = [c for c in cand if c]
        if not cand or l.get("crisis"):
            return None
        c = rng.choice(cand)
        l["crisis"] = {"id": c["id"], "dia": self.dia, "plazo": self.dia + AJ.entero("crisis_plazo")}
        t = AJ.frase("frases_crisis", loc=self.alc_nombre_loc(mid), texto=c["texto"])
        self.po_noticia(t, portada=True)
        if c.get("sonido"):
            self.son(c["sonido"], cat="interfaz")
        self.son("notificacion", cat="interfaz")
        self.decir(t)
        return c

    def alc_resolver_crisis(self, mid, i):
        l = self.alc_l(mid)
        cr = l.get("crisis")
        d = crisis_def(cr.get("id")) if cr else None
        if not d or not (0 <= i < len(d["opciones"])):
            return ""
        l["crisis"] = None
        op = d["opciones"][i]
        self._alc_aplicar(mid, op)
        t = str(op.get("resultado") or tr("Decidido: {t}.").format(t=op["texto"]))
        self.po_noticia(tr("{loc}, {crisis}: {t}").format(loc=self.alc_nombre_loc(mid), crisis=d["nombre"], t=op["texto"]))
        return t

    # ------------------------------------------------------------------ la corrupción
    def alc_corrupcion_posible(self, mid):
        out = []
        for c in CORRUPCION:
            if c.get("requiere") == "banda" and int(self.j.banda or 0) <= 0:
                continue
            if c["id"] in self.alc_l(mid)["corrupcion"]:
                continue
            out.append(c)
        return out

    def alc_corromper(self, mid, cid):
        c = corrupcion_def(cid)
        l = self.alc_l(mid)
        if not c or not self.alc_gobiernas(mid) or not gobierno(self):
            return ""
        if c.get("euros"):
            self.j.dinero += int(c["euros"])
        if c.get("euros_dia") or c.get("arcas_dia") or c.get("investigacion_dia") or any(c.get(k) for k in SUMAN) or c.get("tarifas"):
            if cid not in l["corrupcion"]:
                l["corrupcion"].append(cid)
        self._alc_inv(c.get("investigacion", 0), c.get("delito") or "soborno")
        if hasattr(self, "hon_sospechar"):
            self.hon_sospechar(AJ("dv_corrupcion"))
        self.j.stats["corrupcion"] = self.j.stats.get("corrupcion", 0) + 1
        self.son("dinero", cat="interfaz")
        return str(c.get("resultado") or tr("Hecho: {n}.").format(n=c["nombre"]))

    def alc_dejar(self, mid, cid):
        l = self.alc_l(mid)
        if cid in l["corrupcion"]:
            l["corrupcion"].remove(cid)
            return tr("Se acabó: {n}.").format(n=(corrupcion_def(cid) or {}).get("nombre", cid))
        return ""

    def _alc_inv(self, n, delito=""):
        yo = self.alc_yo()
        n = float(n or 0) * riesgo(self)
        if n <= 0:
            return
        yo["inv"] = round(min(100.0, float(yo.get("inv", 0)) + n), 2)
        if delito and delito not in yo["delitos"]:
            yo["delitos"].append(delito if delito_def(delito) else (DELITOS[0]["id"] if DELITOS else delito))     # un delito que un mod quitó: el primero que haya

    def alc_inv_txt(self):
        yo = self.alc_yo()
        v = float(yo.get("inv", 0))
        if yo.get("causa"):
            return tr("Hay una causa abierta contra ti.")
        if v < AJ("inv_rumor"):
            return tr("Nadie sospecha nada.")
        if v < AJ("inv_periodista"):
            return tr("Corren rumores de sobres en el ayuntamiento.")
        if v < AJ("inv_juez"):
            return tr("Un periodista está preguntando por ti.")
        return tr("La jueza está a punto de abrir diligencias.")

    def alc_periodista(self, que, rng=random):
        """La respuesta al periodista que investiga: pagar, negar o dejar los sobres."""
        yo = self.alc_yo()
        if not yo.get("periodista"):
            return ""
        yo["periodista"] = False
        if que == "pagar":
            if not self.pagar(AJ.entero("periodista_soborno")):
                yo["periodista"] = True
                return ""
            if rng.random() * 100 < AJ("periodista_pillado") * riesgo(self):
                self._alc_inv(AJ("inv_rumor"), "soborno")
                t = AJ.frase("frases_periodista_pagado_mal")
                self.po_noticia(t, portada=True)
                for mid in self.alc_gobernadas():
                    self._alc_tocar(mid, todos=-5)
                return t
            yo["inv"] = max(0.0, float(yo["inv"]) - AJ("periodista_baja"))
            return AJ.frase("frases_periodista_pagado")
        if que == "limpiar":
            for mid in self.alc_gobernadas():
                self.alc_l(mid)["corrupcion"] = []
            yo["inv"] = max(0.0, float(yo["inv"]) - AJ("periodista_baja"))
            yo["fase"] = 1
            return AJ.frase("frases_limpiarte")
        for mid in self.alc_gobernadas():
            self._alc_tocar(mid, todos=-3)
        return AJ.frase("frases_periodista_niegas")

    def _alc_dia_inv(self, rng=random):
        yo = self.alc_yo()
        activa = False
        for mid in self.alc_gobernadas():
            for cid in self.alc_l(mid)["corrupcion"]:
                c = corrupcion_def(cid)
                if c:
                    activa = True
                    self._alc_inv(c.get("investigacion_dia", 0), c.get("delito") or "soborno")
                    if c.get("euros_dia"):
                        self.j.dinero += int(c["euros_dia"])
        if not activa and not yo.get("causa"):
            yo["inv"] = max(0.0, float(yo.get("inv", 0)) - AJ("inv_baja"))
            if yo["inv"] < AJ("inv_rumor") / 2.0:
                yo["fase"] = 0
                if yo["inv"] <= 0:
                    yo["delitos"] = []
        v = float(yo.get("inv", 0))
        if yo.get("causa"):
            return
        if v >= AJ("inv_juez") and yo["delitos"]:
            self._alc_abrir_causa()
        elif v >= AJ("inv_periodista") and int(yo.get("fase", 0)) < 2:
            yo["fase"] = 2
            yo["periodista"] = True
            self.son("movil", cat="interfaz")
            self.decir(AJ.frase("frases_periodista_inv"))
        elif v >= AJ("inv_rumor") and int(yo.get("fase", 0)) < 1:
            yo["fase"] = 1
            mid = (self.alc_gobernadas() or [self.mundo.id])[0]
            self.po_noticia(AJ.frase("frases_rumor", loc=self.alc_nombre_loc(mid)))
            if hasattr(self, "hon_sospechar"):
                self.hon_sospechar(AJ("dv_corrupcion"))

    def _alc_delitos_txt(self, ids):
        nombres = [delito_def(i)["nombre"] for i in ids]
        return ", ".join(nombres[:-1]) + (" " + tr("y") + " " if len(nombres) > 1 else "") + nombres[-1] if nombres else tr("corrupción")

    def _alc_abrir_causa(self):
        """La jueza abre la causa: con el juicio y la cárcel encendidos, un juicio de verdad (justicia.py); si no, la condena llega sola."""
        yo = self.alc_yo()
        ids = list(yo["delitos"]) or ["soborno"]
        txt = self._alc_delitos_txt(ids)
        for mid in self.alc_gobernadas():
            self._alc_tocar(mid, todos=-AJ("causa_aprobacion"))
        if hasattr(self, "hon_sospechar"):
            self.hon_sospechar(AJ("dv_corrupcion") * 3)
        from . import justicia as JU
        if JU.activo(self):
            d = self.jus()
            cargos = [{"id": "alc_" + i, "t": PO.may(delito_def(i)["nombre"]), "d": float(delito_def(i)["dias"])} for i in ids]
            pruebas = [tr("Los papeles del ayuntamiento: contratos, facturas y actas")]
            if d.get("causa"):
                c = d["causa"]
                c["cargos"] += cargos
                c["pruebas"] += pruebas
            else:
                d["n"] = int(d.get("n", 0)) + 1
                z, _l = self.jus_juzgado()
                juez = random.choice(JU.JUECES) if JU.JUECES else {"id": ""}
                from . import gente as G
                fg = random.choice("hm")
                c = {"id": d["n"], "dia": self.dia, "nivel": 3, "comisaria": tr("la fiscalía"), "cargos": cargos, "pruebas": pruebas, "testigos": [],
                     "fianza": 0, "situacion": "libertad", "juicio": self.dia + max(1, AJ.entero("causa_dias")), "abogado": "", "juez": juez["id"],
                     "juzgado": z["id"] if z else "", "fiscal": "{} {}".format(random.choice(G.nombres(fg)), random.choice(G.lista("apellidos"))), "pagada": 0, "indicios": 0}
                d["causa"] = c
            yo["causa"] = {"id": c["id"], "condenas": int(d.get("condenas", 0)), "delitos": ids}
            fecha = self.fecha_txt(c["juicio"]) if hasattr(self, "fecha_txt") else c["juicio"]
            t = AJ.frase("frases_causa", delitos=txt, dia=fecha)
            self.po_noticia(t, portada=True)
            self.son("mazo_juez", cat="interfaz")
            self.decir(t)
            return t
        euros = AJ.entero("multa_corrupcion")
        pago = min(self.j.dinero + self.j.banco, euros)
        del_bolsillo = min(self.j.dinero, pago)
        self.j.dinero -= del_bolsillo
        self.j.banco -= pago - del_bolsillo
        if hasattr(self, "hon_antecedente"):
            self.hon_antecedente(3, tr("Condena por {d}").format(d=txt))
        dias = max(delito_def(i)["inhabilitacion"] for i in ids)
        t = AJ.frase("frases_causa_sin_juicio", delitos=txt, euros=euros, dias=dias)
        self._alc_condena(dias)
        self.po_noticia(t, portada=True)
        self.son("mazo_juez", cat="interfaz")
        self.decir(PO.huecos(t))
        return t

    def _alc_condena(self, dias):
        yo = self.alc_yo()
        for mid in list(self.alc_gobernadas()):
            if self.alc_eres_alcalde(mid):
                self._alc_cesar(mid, "condena", hablar=False)
            else:
                self._alc_fin_titere(mid, hablar=False)
        yo["inhabilitado"] = self.dia + int(dias)
        yo["inv"], yo["fase"], yo["delitos"], yo["causa"], yo["cand"] = 0.0, 0, [], None, None

    def _alc_revisar_causa(self):
        """¿Ha acabado tu juicio? Culpable: fuera del cargo e inhabilitación. Absuelto: vuelves con la cabeza alta."""
        yo = self.alc_yo()
        c = yo.get("causa")
        if not c:
            return
        d = self.jus()
        actual = d.get("causa")
        if actual and actual.get("id") == c.get("id"):
            return
        culpable = int(d.get("condenas", 0)) > int(c.get("condenas", 0))
        if culpable:
            dias = max(delito_def(i)["inhabilitacion"] for i in c.get("delitos") or ["soborno"])
            self._alc_condena(dias)
            self.decir(PO.huecos(AJ.frase("frases_condenado", dias=dias)))
        else:
            yo["causa"], yo["inv"], yo["fase"], yo["delitos"] = None, 0.0, 0, []
            for mid in self.alc_gobernadas():
                self._alc_tocar(mid, todos=AJ("causa_aprobacion") / 2.0)
            self.decir(PO.huecos(AJ.frase("frases_absuelto")))

    # ------------------------------------------------------------------ el poder sin elecciones
    def alc_motivo_sombra(self, mid):
        if not gobierno(self) or not _cfg(self, "alcaldia_sin_elecciones", True):
            return tr("Tomar el ayuntamiento sin elecciones está apagado en Opciones.")
        if self.alc_gobiernas(mid):
            return tr("Ya mandas aquí.")
        if self.alc_l(mid).get("jugador"):
            return tr("Aquí gobierna otro protagonista tuyo.")
        if int(self.alc_yo().get("inhabilitado", -1)) >= self.dia:
            return tr("Estás inhabilitad[o|a]: nadie se arriesga contigo.")
        return ""

    def alc_secreto_alcalde(self, mid):
        """El secreto del alcalde que sabes: (texto, persona de poder.py o None), o None."""
        if es_pb(self, mid):
            a = self.po_alcalde()
            if a and a["id"] != JUG:
                for sid, est in self.po_sabe(a["id"]).items():
                    s = self.po_secreto(a["id"], sid)
                    if s and est == "sabido":
                        return (s["texto"], a["id"], sid)
            return None
        s = self.alc_l(mid).get("secreto")
        return (s, None, None) if s else None

    def alc_informante(self, mid, rng=random):
        """Fuera de Puerto Bravo: pagar a un informante por un secreto del alcalde (en Puerto Bravo, desde Lo que sé de la gente)."""
        a = self.alc_alcalde(mid)
        euros = AJ.entero("titere_informante")
        if not self.pagar(euros):
            return ""
        if rng.random() * 100 >= AJ("titere_informante_ok"):
            return PO.huecos(AJ.frase("frases_titere_secreto_no", n=a["nombre"]), a["genero"])
        s = rng.choice(AJ.lista("secretos_alcalde")) if AJ.lista("secretos_alcalde") else ""
        self.alc_l(mid)["secreto"] = s
        self.son("po_secreto", cat="interfaz")
        return PO.huecos(AJ.frase("frases_titere_secreto_ok", n=a["nombre"], secreto=s), a["genero"])

    def alc_titere_chantaje(self, mid, rng=random):
        t = self.alc_motivo_sombra(mid)
        s = self.alc_secreto_alcalde(mid)
        if t or not s:
            self.app.son("error")
            return t or tr("No sabes nada del alcalde con lo que apretarle.")
        a = self.alc_alcalde(mid)
        texto, pid, sid = s
        prob = self._po_prob(pid, "denuncia") if pid else 25.0
        if pid:
            self.po()["saber"][pid][sid] = "chantajeado"
        else:
            self.alc_l(mid)["secreto"] = None
        if rng.random() * 100 < prob:
            self._po_denuncia()
            self._alc_inv(AJ("inv_rumor"), "coacciones")
            return PO.huecos(AJ.frase("frases_titere_denuncia", n=a["nombre"]), a["genero"])
        self._alc_hacer_titere(mid, a, "chantaje", self.alc_concejales(mid) // 2 + 1, pid)
        return PO.huecos(AJ.frase("frases_titere_ok", n=a["nombre"], loc=self.alc_nombre_loc(mid)), a["genero"])

    def _alc_hacer_titere(self, mid, a, via, concejales, pid=None):
        l = self.alc_l(mid)
        l["titere"] = {"nombre": a["nombre"], "genero": a.get("genero", "h"), "via": via, "concejales": int(concejales), "pid": pid, "desde": self.dia}
        if l.get("arcas") is None:
            l["arcas"] = int((loc_def(self, mid) or {}).get("presupuesto", 1200) * AJ("arcas_dias"))
        if not l["grupos"]:
            self.alc_aprobacion(mid)
        yo = self.alc_yo()
        if mid not in yo["titeres"]:
            yo["titeres"].append(mid)
        yo["hilo"][mid] = 0.0
        self.son("po_chantaje", cat="interfaz")
        if hasattr(self, "hon_sospechar"):
            self.hon_sospechar(AJ("dv_corrupcion"))
        self.j.stats["titeres"] = self.j.stats.get("titeres", 0) + 1

    def _alc_fin_titere(self, mid, hablar=True):
        l = self.alc_l(mid)
        tit = l.get("titere")
        l["titere"] = None
        yo = self.alc_yo()
        if mid in yo["titeres"]:
            yo["titeres"].remove(mid)
        yo["hilo"].pop(mid, None)
        l["corrupcion"], l["niveles"], l["asuntos"], l["crisis"] = [], {}, [], None
        if es_pb(self, mid):
            if self.poc().get("pleno") and self.poc()["pleno"].get("alc"):
                self.poc()["pleno"] = None
        else:
            l["pleno"] = None
        if hablar and tit:
            self.decir(PO.huecos(AJ.frase("frases_titere_corte", n=tit["nombre"], loc=self.alc_nombre_loc(mid)), tit.get("genero", "h")))

    def alc_cortar_titere(self, mid):
        if not self.alc_titere(mid):
            return ""
        tit = self.alc_l(mid)["titere"]
        self._alc_fin_titere(mid, hablar=False)
        return PO.huecos(AJ.frase("frases_titere_corte", n=tit["nombre"], loc=self.alc_nombre_loc(mid)), tit.get("genero", "h"))

    def alc_mocion_votos(self, mid):
        yo = self.alc_yo()
        n = int(self.alc_l(mid)["mocion"].get("comprados", 0))
        if (yo.get("concejal") or {}).get("loc") == mid:
            n += int(yo["concejal"].get("esc", 0))
        return n

    def alc_mayoria(self, mid):
        return self.alc_concejales(mid) // 2 + 1

    def alc_mocion_comprar(self, mid, rng=random):
        t = self.alc_motivo_sombra(mid)
        if t:
            self.app.son("error")
            return t
        euros = AJ.entero("mocion_soborno")
        if not self.pagar(euros):
            return ""
        mo = self.alc_l(mid)["mocion"]
        if rng.random() * 100 < AJ("mocion_pillado") * riesgo(self):
            mo["comprados"] = 0
            self._alc_inv(AJ("inv_rumor"), "coacciones")
            if not self.cfg["sin_policia"]:
                self.poner_busqueda(1)
            t = AJ.frase("frases_soborno_pillado")
            self.po_noticia(t, portada=True)
            self.app.son("error")
            return t
        mo["comprados"] = int(mo.get("comprados", 0)) + 1
        self._alc_inv(AJ("inv_rumor") / 6.0, "coacciones")
        self.son("po_chantaje", cat="interfaz")
        return AJ.frase("frases_mocion_compra", loc=self.alc_nombre_loc(mid), euros=euros, votos=self.alc_mocion_votos(mid), mayoria=self.alc_mayoria(mid))

    def alc_mocion_favor(self, mid):
        """En Puerto Bravo, un favor de «votos en el pleno» (poder.py) también firma la moción."""
        f = next((x for x in self.po_favores() if x.get("tipo") == "pleno"), None) if es_pb(self, mid) else None
        if not f:
            return ""
        self.po()["favores"].remove(f)
        mo = self.alc_l(mid)["mocion"]
        mo["comprados"] = int(mo.get("comprados", 0)) + PO.AJ.entero("pleno_votos")
        self.son("po_favor", cat="interfaz")
        return AJ.frase("frases_mocion_compra", loc=self.alc_nombre_loc(mid), euros=0, votos=self.alc_mocion_votos(mid), mayoria=self.alc_mayoria(mid))

    def alc_mocion(self, mid, titere=False, rng=random):
        """Presentar la moción de censura: con mayoría, mandas tú (si eres concejal) o tu títere."""
        t = self.alc_motivo_sombra(mid)
        if t:
            self.app.son("error")
            return t
        votos = self.alc_mocion_votos(mid)
        if votos < self.alc_mayoria(mid):
            self.app.son("error")
            return tr("Faltan votos: tienes {v} y hacen falta {m}.").format(v=votos, m=self.alc_mayoria(mid))
        yo = self.alc_yo()
        l = self.alc_l(mid)
        l["mocion"] = {}
        mio = not titere and (yo.get("concejal") or {}).get("loc") == mid and not yo.get("cargo")
        if mio:
            c = {"grupos": self.alc_grupos_iniciales(mid), "programa": []}
            self._alc_posesion(mid, votos, c)
            g, n = self.j.genero, "{} {}".format(self.j.nombre, self.j.apellido).strip()
        else:
            if es_pb(self, mid):
                actual = self.poc().get("alcalde")
                pos = [q for q in self.po_candidatos_posibles() if q["id"] != actual]
                if not pos:
                    return tr("No hay nadie en el pleno dispuesto a ser tu títere.")
                q = pos[0]
                self.poc()["alcalde"] = q["id"]
                a = {"nombre": q["nombre"], "genero": q["genero"]}
                self._alc_hacer_titere(mid, a, "mocion", votos, q["id"])
            else:
                a = self._alc_npc(rng)
                l["anterior"] = dict(self.alc_alcalde(mid))
                l["alcalde"] = a
                self._alc_hacer_titere(mid, a, "mocion", votos)
            g, n = a["genero"], a["nombre"]
            self._alc_inv(AJ("inv_rumor") / 2.0, "coacciones")
        t = PO.huecos(AJ.frase("frases_mocion_ok", loc=self.alc_nombre_loc(mid), votos=votos, cargo=self.alc_cargo(g), n=n), g)
        self.po_noticia(t, portada=True)
        self.son("po_mazo", cat="interfaz")
        return t

    def _alc_dia_titere(self, mid, rng=random):
        yo = self.alc_yo()
        tit = self.alc_l(mid).get("titere")
        if not tit:
            return
        antes = float(yo["hilo"].get(mid, 0))
        ahora = antes + AJ("titere_hilo") * riesgo(self) * (1 + len(self.alc_l(mid)["corrupcion"]))
        yo["hilo"][mid] = round(ahora, 2)
        if antes < AJ("titere_aviso") <= ahora:
            self.son("movil", cat="interfaz")
            self.decir(PO.huecos(AJ.frase("frases_titere_aviso", n=tit["nombre"], loc=self.alc_nombre_loc(mid)), tit.get("genero", "h")))
        if ahora >= AJ("titere_caer"):
            t = PO.huecos(AJ.frase("frases_titere_cae", n=tit["nombre"], loc=self.alc_nombre_loc(mid)), tit.get("genero", "h"))
            self._alc_fin_titere(mid, hablar=False)
            if es_pb(self, mid) and tit.get("pid"):
                self.po_caer(tit["pid"], hablar=False)
            elif not es_pb(self, mid):
                l = self.alc_l(mid)
                l["alcalde"] = self._alc_npc(rng)
                e = l.get("eleccion")
                l["eleccion"] = min(int(e if e is not None else self.dia + 99), self.dia + PL.AJP.entero("campana_dias") + 1)
            self.po_noticia(t, portada=True)
            self.decir(t)
            self._alc_inv(AJ("inv_juez"), "trafico_influencias" if tit.get("via") == "mocion" else "coacciones")

    # ------------------------------------------------------------------ cada día
    def _alc_dia_gobierno(self, mid, rng=random):
        l = self.alc_l(mid)
        d = loc_def(self, mid) or {}
        mio = self.alc_eres_alcalde(mid)
        if mio:
            self.j.banco += int(d.get("sueldo", 50))
        pesos = d.get("grupos", {})
        self.alc_aprobacion(mid)
        deriva = {g: 0.0 for g in l["grupos"]}
        if gobierno(self):
            ing, gas = self.alc_cuentas(mid)
            l["arcas"] = int(l.get("arcas") or 0) + ing - gas
            for p in PARTIDAS:
                n = self.alc_nivel_partida(mid, p["id"])
                for g, v in p["grupos_nivel"].items():
                    if g in deriva:
                        deriva[g] += v * n
                if p.get("limpieza_nivel") and n and hasattr(self, "limpieza_zona"):
                    self.limpieza_cambiar(self.limpieza_zona(mid, "mar"), p["limpieza_nivel"] * n, hablar=False)
            if int(l["arcas"]) < -float(d.get("presupuesto", 1200)) * AJ("deuda_dias"):
                for p in PARTIDAS:
                    if p["tipo"] == "servicio" and self.alc_nivel_partida(mid, p["id"]) > -2:
                        l["niveles"][p["id"]] = self.alc_nivel_partida(mid, p["id"]) - 1
                for g in deriva:
                    deriva[g] -= 2
                t = AJ.frase("frases_deuda", loc=self.alc_nombre_loc(mid))
                self.po_noticia(t)
                if self.alc_gobiernas(mid):
                    self.decir(t)
        for g in l["grupos"]:
            v = float(l["grupos"][g]) + deriva.get(g, 0)
            v += (AJ("reposo") - v) * AJ("olvido_pct") / 100.0
            l["grupos"][g] = round(max(0.0, min(100.0, v)), 1)
        apr = self.alc_aprobacion(mid)
        if mio and AJ("prestigio_dia"):
            if apr >= AJ("aprobacion_alta"):
                self.cambiar_ciudadania(AJ("prestigio_dia"))
            elif apr <= AJ("aprobacion_baja"):
                self.cambiar_ciudadania(-AJ("prestigio_dia"))
        if mio and hasattr(self, "hon_sospechar") and (self.j.reputacion >= AJ("dv_fama_min") or int(self.j.banda or 0) > 0):
            self.hon_sospechar(AJ("dv_dia") * (1 + self.j.reputacion / 50.0))
        if mio and hasattr(self, "hon") and float(self.hon().get("sospecha", 0)) > 0:
            self._alc_tocar(mid, todos=-float(self.hon()["sospecha"]) * AJ("dv_aprobacion") / 10.0)
        if self.dia - int(l.get("encuesta", -99)) >= AJ("encuesta_dias"):
            l["encuesta"] = self.dia
            a = self.alc_alcalde(mid) if not l.get("titere") else l["titere"]
            self.po_noticia(AJ.frase("frases_encuesta", rng=rng, loc=self.alc_nombre_loc(mid), n=a["nombre"], pct=int(round(apr))))
            self.po_noticia(AJ.frase("frases_muro_bien" if apr >= 50 else "frases_muro_mal", rng=rng, loc=self.alc_nombre_loc(mid), n=a["nombre"]))
        if not gobierno(self):
            return
        self._alc_vencidos(mid)
        self._alc_nuevo_asunto(mid, rng)
        v = _cfg(self, "alcaldia_crisis", "normal")
        if v != "nunca" and not l.get("crisis") and rng.random() * 100 < AJ("crisis_" + v if v in ("a_menudo", "pocas") else "crisis_normal"):
            self.alc_nueva_crisis(mid, rng=rng)
        if not es_pb(self, mid) and l.get("pleno") and self.dia >= int(l["pleno"].get("dia", 0)):
            self._alc_votar(mid, rng)
        for o in [o for o in l["ordenanzas"] if int(o.get("hasta", 0)) < self.dia]:
            l["ordenanzas"].remove(o)
        l["temporales"] = [t for t in l["temporales"] if int(t.get("hasta", 0)) >= self.dia]
        if mio and apr < AJ("mocion_aprobacion") and self.alc_tuyos(mid) < self.alc_mayoria(mid) and rng.random() * 100 < AJ("mocion_prob"):
            self._alc_cesar(mid, "mocion")
        if self.alc_titere(mid):
            self._alc_dia_titere(mid, rng)

    def _alc_dia_elecciones(self, mid, rng=random):
        l = self.alc_l(mid)
        if l["eleccion"] is None:
            l["eleccion"] = self.dia + rng.randint(*sorted((PL.AJP.entero("primera_min"), PL.AJP.entero("primera_max")))) + PL.AJP.entero("campana_dias")
        if self.dia >= int(l["eleccion"]):
            self._alc_recuento(mid, rng)
        elif int(l["eleccion"]) - self.dia <= PL.AJP.entero("campana_dias"):
            if not l.get("campana"):
                self._alc_campana_nueva(mid, rng)
            elif self.alc_cand(mid):
                self.po_noticia(self.alc_encuesta_txt(mid))

    def dia_alcaldia(self, rng=random):
        """A medianoche (desde politica.dia_politica): las elecciones de cada localidad, el gobierno de las tuyas, las obras,
        la investigación y tu juicio."""
        if nivel(self) == "no":
            return
        for mid in self.alc_localidades():
            if not es_pb(self, mid):
                self._alc_dia_elecciones(mid, rng)
            l = self.alc_l(mid)
            if self.alc_gobiernas(mid):
                self._alc_dia_gobierno(mid, rng)
            if l["obras"]:
                self._alc_dia_obras(mid)
        c = self.alc_cand()
        if c and self.alc_en_campana(c["loc"]):
            if c.get("pregunta"):
                c["pregunta"] = None
                self._alc_mover(c["loc"], {g: -AJ("periodista_silencio") for g in self._alc_grupos_c(c["loc"])})
                self.po_noticia(AJ.frase("frases_periodista_silencio", n=self.alc_nombre_cand(c["loc"], JUG)))
            if rng.random() * 100 < AJ("periodista_prob"):
                q = self.alc_preguntas("periodista", 1, rng)
                if q:
                    c["pregunta"] = q[0]["id"]
                    self.son("movil", cat="interfaz")
                    self.decir(AJ.frase("frases_periodista", pregunta=q[0]["texto"]))
        self._alc_dia_inv(rng)
        if hasattr(self, "jus"):
            self._alc_revisar_causa()

    # ------------------------------------------------------------------ el mundo que cambia
    def alc_despacho(self, mid):
        """El lugar del despacho (y del registro) de esa localidad, o None."""
        d = loc_def(self, mid) or {}
        l = self.lugares.get(d.get("despacho") or "")
        if l is not None and l.mapa == mid:
            return l
        return None

    def alc_es_despacho(self, l):
        """¿Abre este lugar el ayuntamiento? (para «Pulsa Intro para entrar» y menus_juego). En un servidor también, para decir que no hay."""
        if l is None:
            return False
        if getattr(self, "en_servidor", False):
            return _cfg(self, "alcaldia", "todo") != "no" and es_pb(self, l.mapa) and self.alc_despacho(l.mapa) is l
        return nivel(self) != "no" and loc_def(self, l.mapa) is not None and self.alc_despacho(l.mapa) is l

    def alc_actualizar_mundo(self):
        """Cada pocos segundos (desde politica.actualizar_politica): el tráfico, los peatones, las cámaras y las tarifas de la
        localidad donde estás, según sus obras y su gobierno."""
        m = getattr(self, "mundo", None)
        tarifas = {}
        if m is None:
            return
        base = getattr(m, "_alc_base", None)
        if base is None:
            base = m._alc_base = (getattr(m, "trafico", 0), getattr(m, "peatones", 0))
        ef = sumar(self.alc_fuentes(m.id)) if nivel(self) != "no" and loc_def(self, m.id) and m.id in self.alc_c() else None
        if ef is None:
            m.trafico, m.peatones = base
            tipos = []
        else:
            m.trafico = max(0, int(base[0] + ef["trafico"])) if base[0] else 0
            m.peatones = max(0, int(base[1] + ef["peatones"])) if base[1] else 0
            tarifas = ef["tarifas"]
            tipos = ef["camaras"]
        self._alc_tarifas = self.sis.alcaldia_red.tarifas() if getattr(self, "en_servidor", False) else tarifas      # en un servidor, las de sus proyectos
        for l in self.lugares.values():
            d = getattr(l, "d", None)
            if not isinstance(d, dict) or l.mapa != m.id:
                continue
            if l.tipo in tipos and "camara" not in d:
                d["camara"] = "si"
                d["_alc_camara"] = True
            elif l.tipo not in tipos and d.get("_alc_camara"):
                d.pop("camara", None)
                d.pop("_alc_camara", None)

    def alc_tarifa(self, clave, valor):
        """vida.precio: una tarifa de la localidad donde estás, con lo que ha cambiado la alcaldía (el hospital, el autobús, las multas...)."""
        f = self.__dict__.get("_alc_tarifas")
        if not f or clave not in f or not isinstance(valor, (int, float)) or isinstance(valor, bool):
            return valor
        v = valor * f[clave]
        return int(round(v)) if isinstance(valor, int) else v


# Al final, porque politica.py hereda de Alcaldia: así da igual cuál de los dos se cargue antes.
from . import politica as PL  # noqa: E402
