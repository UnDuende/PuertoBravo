"""La vida del protagonista (issue 60, versión 1.8.2): tu aspecto, tu cuerpo, el salón de casa, el móvil y tus otros
protagonistas.

- Tu aspecto. En las tiendas de ropa que ya están (Modas Carmela, la Boutique Las Torres, Confecciones La Sierra y la
  Sastrería El Dedal) hay sillón de peluquería y barbería; en el Bazar Las Olas y en el Bazar Oriental, un estudio de
  tatuajes; en la Clínica La Colina y en el Bazar Las Olas, el láser que los quita. Cortes, barbas y tatuajes salen de
  los datos (vida_protagonista.json) con su precio, su estilo y lo que cuentan en la calle y en una entrevista de
  trabajo. El tatuaje va en una zona del cuerpo, es para siempre salvo con láser y puede doler: se vive por partes y se
  puede dejar a medias. El pelo y la barba crecen con los días. Lo mismo para las protagonistas y para quien quiera (1.8.3):
  la estética (depilación, uñas y maquillaje, en el salón de belleza de Las Torres, la peluquería de Modas Carmela y la
  clínica, o en casa) sale de los datos (cuidados) con el mismo peso que la barba: el vello vuelve con los días como la
  barba crece (en las protagonistas, de serie, como la barba en los protagonistas; «vello_generos»), las uñas se estropean,
  el maquillaje dura el día, y la gente, tu pareja, tu banda y la entrevista lo notan igual. Un protagonista también se
  puede depilar, hacer las uñas o maquillar; una protagonista no tiene barba. La gente lo nota y lo comenta: los peatones al saludarte
  o al pasar, tu pareja, tu banda y quien te entrevista para un contrato fijo. La conversación con inteligencia
  artificial también sabe cómo vas, y en un servidor tu aspecto va con lo que cuentas a los demás.
- Tu cuerpo (opcional, «Un cuerpo que cambia»): comer mucho sin moverte engorda; andar, nadar y el gimnasio queman y
  dan forma. Pesar más te hace más lento y te cansa antes en el agua; estar en forma te hace más rápido y pega más
  fuerte. La ropa te aprieta o te queda holgada, y la gente lo comenta.
- En casa: la tele por canales (las noticias de lo que de verdad pasa en tu partida, también lo que has hecho tú; un
  concurso de preguntas que respondes; el fútbol del Atlético Bravo cuando hay partido; películas y series) y una
  consola con dos juegos de oído. Pasa el tiempo y sube el ánimo, solo o con tu pareja, que comenta.
- El móvil: la red social El Muelle (lo que se cuenta en la ciudad, pistas de lo que pasa, reacciones a lo que has
  hecho, tus publicaciones y tus seguidores; presumir de un delito lo lee también la policía) y Brava Cita, la
  aplicación de citas, que acaba en la vida social de siempre: el contacto entra en ella y se queda para un plan.
- Varios protagonistas: hasta tres en la misma partida, cada uno con su dinero, sus casas, sus vehículos y su
  historia; el reloj, el día y la ciudad son los mismos. Los que no llevas siguen en la ciudad, se les encuentra, se
  les habla, se hace un trabajo juntos y se cambia a ellos. Desde la 1.8.3, la vida nueva también se hace a tu gusto con el
  mismo creador del personaje del principio (nombre, apellido, trato, voz, habilidades y ventaja), a un personaje propio se
  le cambian después el nombre, el apellido, cómo se pronuncia y la voz, y una vida que no es la primera se puede quitar
  de la partida: su dinero, su historia y sus vehículos se van con ella, y sus casas y negocios vuelven a estar en venta.

Las pantallas están en menus_vida_prot.py. Los números y las frases, en los datos (vida_protagonista.json, sección
vida_protagonista), y las listas (cortes, barbas, tatuajes, zonas, estudios, canales, programas, preguntas, juegos,
sucesos, publicaciones, perfiles y trabajos a dos), en sus secciones.
"""
from .i18n import tr
import math
import random
import zlib

from .ajustes import Ajustes
from . import registro

AJ = Ajustes("vida_protagonista", {
    # el aspecto
    "pelo_dura": 21, "pelo_natural_dias": 45, "barba_dura": 10, "afeitado_dura": 2, "barba_natural_dias": 12, "novedad_dias": 4,
    "vello_natural_dias": 14, "cuidado_dura": 10,
    "peinado_precio": 14, "repaso_precio": 12, "peinado_horas": 0.5, "peinado_salon_horas": 36, "peinarse_minutos": 5,
    "despeina_dormir_horas": 3, "despeina_lluvia_min": 15, "despeinado_comentario_pct": 25,
    "comentario_pct": 40, "comentario_calle_cada": 300, "comentario_calle_pct": 25, "fama_por_punto": 8, "trato_por_punto": 2,
    "entrevista_rechazo_pct": 20, "entrevista_merito": 1, "pareja_gusta": 3, "pareja_disgusta": 2, "banda_lealtad": 2,
    "laser_factor": 1.5, "dolor_animo": 1, "seg_corto": 3, "seg_medio": 5,
    # el cuerpo
    "peso_inicial": 50, "forma_inicial": 35, "gasto_base": 110, "gasto_km_pie": 20, "gasto_km_nado": 60, "gasto_gimnasio": 60,
    "peso_por_punto": 0.03, "adelgaza_por_punto": 0.02, "peso_dia_max": 2.5, "forma_gimnasio": 4, "forma_km": 0.3, "forma_km_max": 2,
    "forma_baja_dia": 0.5, "peso_lento": 65, "vel_peso": 0.005, "vel_forma": 0.002, "vel_min": 0.8, "vel_max": 1.1,
    "golpe_forma": 0.012, "golpe_min": 0.8, "golpe_max": 1.6, "aguante_peso": 0.012,
    "peso_delgado": 35, "peso_lleno": 62, "peso_sobrepeso": 75, "peso_obeso": 90, "forma_floja": 25, "forma_buena": 60, "forma_fuerte": 82,
    # la tele y la consola
    "tele_horas": 1, "tele_animo": 4, "sofa_factor": 2, "pelicula_horas": 2, "pelicula_animo": 6, "concurso_horas": 1, "concurso_premio": 120,
    "concurso_llamada": 2, "concurso_animo": 2, "noticias_n": 5, "pareja_tele_afinidad": 3, "consola_precio": 300, "juego_precio": 35,
    "consola_animo": 5, "consola_horas": 0.5, "record_animo": 3, "seg_tele": 4,
    # la red social y la aplicación de citas
    "red_feed": 8, "seguidores_iniciales": 12, "publicar_dia": 3, "likes_por_seguidor": 0.15, "seguidores_post": 3, "seguidores_fama": 0.2,
    "policia_pct": 35, "policia_puntos": 5, "likes_animo": 2, "perfiles_dia": 5, "perfil_vuelve_dias": 3, "perfil_vuelve_tarde": 7, "match_pct": 45, "match_atractivo": 7, "chat_afinidad": 4,
    "afinidad_inicial": 12, "mensajes_quedar": 2,
    # los protagonistas
    "max_protagonistas": 3, "horas_cambio": 2, "cruce_metros": 45, "pedir_pct": 30, "trabajo_exito": 55, "trabajo_por_nivel": 3,
}, {
    "barba_generos": ["h"],
    "vello_generos": ["m"],
    "estilos_imagen": [tr("clasico=clásico"), tr("moderno=moderno"), tr("rebelde=rebelde"), tr("deportivo=deportivo")],
    "estilos_entrevista": ["elegante=1", "trabajo=1", "fiesta=-1", "playa=-1"],
    "frases_calle_bien": [tr("{n}: ¡Anda, {que}! Te queda de miedo."), tr("{n} se te queda mirando: «Me gusta {que}. Con eso no te tose nadie»."),
                          tr("Al pasar, {n} comenta con quien va al lado: «Mira, {que}. Eso tiene estilo»."), tr("{n} levanta las cejas: «Vaya, {que}. Ahora sí que impones»."),
                          tr("{n}, de pasada: «¿Dónde te has hecho {que}? Está muy bien»."), tr("{n} te hace un gesto de aprobación con la cabeza. Se ha fijado en {que}.")],
    "frases_calle_mal": [tr("{n} pone cara rara al ver {que}, pero no dice nada."), tr("{n}: Con todo el cariño, {que} no te pega nada."),
                         tr("Al pasar, oyes a {n} cuchichear sobre {que}. No para bien."), tr("{n} aparta la vista: {que} le echa para atrás."),
                         tr("{n} se ríe por lo bajo: «¿Y eso de {que} quién te lo ha recomendado?».")],
    "frases_calle_neutro": [tr("{n}: ¿Te has hecho algo? Estás distint[o|a]."), tr("{n} se queda pensando: «Algo te has cambiado. Ya caerá».")],
    "frases_calle_fuerte": [tr("{n} te da una palmada en el hombro: «¡Cómo te estás poniendo! Se nota el gimnasio»."), tr("{n}: Estás hech[o|a] un toro. ¿Qué comes?")],
    "frases_calle_peso": [tr("{n}, con confianza: «Te veo más rellenit[o|a]. Será la buena vida»."), tr("{n}: Oye, ¿has cogido unos kilos? Te sientan bien, que conste.")],
    "frases_calle_delgado": [tr("{n}: ¡Qué delgad[o|a] te veo! ¿Estás bien?"), tr("{n} te mira de arriba abajo: «Has perdido peso. Come algo, anda»." )],
    "frases_pareja_gusta": [tr("{n} te pasa la mano por la cara: «Me encanta {que}. Me gustas así»."), tr("{n} sonríe al verte: «{que}. Por fin te haces caso. Te queda genial»."),
                            tr("{n} no deja de mirarte: le gusta {que}, y se le nota.")],
    "frases_pareja_no": [tr("{n} te mira un rato largo: «¿{que}? Tendrías que haberme preguntado»."), tr("{n} suspira: «No me convence {que}. Pero tú sabrás»."),
                         tr("{n}: Tú sabrás, pero {que}... yo te prefería como antes.")],
    "frases_pareja_neutro": [tr("{n} se fija en {que}: «Estás distint[o|a]. Me tengo que acostumbrar»."), tr("{n}: ¿{que}? Bueno, no está mal.")],
    "frases_pareja_cuerpo": [tr("{n} te abraza: «Se te nota el ejercicio. Me gusta»."), tr("{n}: Estás cogiendo peso, ¿eh? Mañana salimos a andar juntos.")],
    "frases_banda_bien": [tr("{n}: Jef[e|a], con {que} das miedo. Así me gusta."), tr("{n} silba al verte: «Eso es imagen, {que}. En la calle se va a notar»."),
                          tr("{n}: Con {que} ya nadie duda de quién manda.")],
    "frases_banda_mal": [tr("{n} carraspea: «Con todo el respeto, {que} no da miedo a nadie»."), tr("{n}: ¿{que}? Si te ven los de las otras bandas, se ríen.")],
    "frases_entrevista_bien": [tr("Quien te entrevista se fija en tu aspecto y asiente: das buena impresión."), tr("La primera impresión es buena: vas cuidad[o|a] y se nota.")],
    "frases_entrevista_mal": [tr("Quien te entrevista mira {que} un segundo de más. La primera impresión no ayuda."), tr("Notas que {que} pesa en la entrevista: te tratan con algo de distancia.")],
    "frases_entrevista_rechazo": [tr("La entrevista va regular. Te dan las gracias y te dicen que ya te llamarán. No te llaman: {que} no les ha convencido."),
                                  tr("Te miran de arriba abajo y la entrevista dura tres minutos. Con {que}, para este puesto no te ven. Prueba en unos días.")],
    "frases_pelo_crece": [tr("Te ha crecido el pelo: el corte ya no es lo que era. En una peluquería o una barbería te hacen un corte nuevo o un repaso del de siempre.")],
    "frases_peinarte": [tr("Te pasas el peine frente al espejo, con calma. El pelo, otra vez en su sitio."), tr("Cepillo, un poco de agua y listo: ya no parece que te acabes de levantar.")],
    "frases_peinarte_ya": [tr("Te repasas el pelo con el peine. Ya estaba bien, pero así va mejor.")],
    "frases_despeina_dormir": [tr("Te levantas con el pelo revuelto. Péinate en el baño o al vestirte en casa: es gratis y un momento.")],
    "frases_despeina_lluvia": [tr("La lluvia te ha dejado el pelo empapado y revuelto. Péinate en casa, en el hotel o en el gimnasio, o pásate por una peluquería.")],
    "frases_despeina_casco": [tr("Al quitarte el casco, el pelo se te queda aplastado y revuelto. Con un peine en casa, o en una peluquería, se arregla.")],
    "frases_despeina_mar": [tr("El agua del mar te deja el pelo revuelto y tieso de sal. Una ducha y el peine en casa, o una peluquería, y como nuevo.")],
    "frases_peinado_salon": [tr("Te dan la vuelta al sillón para que te veas: el pelo limpio, con volumen y bien peinado.")],
    "frases_calle_despeinado": [tr("{n} te mira el pelo y sonríe: «¿Te acabas de levantar? Pásate un peine, anda»."),
                                tr("{n}, con confianza: «Llevas el pelo hecho un desastre. Con un peine en casa se arregla en un momento».")],
    "tipos_espejo": ["hotel", "gimnasio"],
    "sonidos_peinarse": ["peine_pelo"], "sonidos_secador": ["secador_pelo"],     # peinarte y el secador de la peluquería (peinado.py)
    "frases_barba_crece": [tr("Te ha crecido la barba más de la cuenta: ya parece descuidada. Aféitate en casa o pásate por la barbería.")],
    "frases_afeitarte": [tr("Te afeitas con calma frente al espejo. La cara, como nueva."), tr("Espuma, cuchilla y agua fría. Afeitad[o|a] y list[o|a].")],
    "frases_vello_crece": [tr("Te ha vuelto a salir el vello y las cejas piden un repaso: ya se nota. Depílate en casa o pásate por un centro de estética.")],
    "frases_unas_crecen": [tr("Las uñas ya no son lo que eran: el esmalte se ha saltado y se nota. Arréglatelas en casa o en un centro de estética.")],
    "frases_cuidado_casa": [tr("En el baño, frente al espejo, con calma: {que}. Lo justo y sin gastar."), tr("Te lo haces tú en casa: {que}. No es como en el salón, pero apaña.")],
    "descuidos": [tr("depilacion=el vello sin arreglar"), tr("unas=las uñas estropeadas"), tr("maquillaje=el maquillaje corrido")],
    "frases_peso_sube": [tr("Te miras al pasar por un escaparate: has cogido peso. La ropa empieza a apretarte.")],
    "frases_peso_baja": [tr("Has perdido peso: lo notas al andar, más ligero, y en la ropa, que te queda holgada.")],
    "frases_forma_sube": [tr("Estás en mejor forma: subes las cuestas sin ahogarte y el brazo pega con más fuerza.")],
    "frases_forma_baja": [tr("Estás perdiendo forma: te cansas antes y los golpes ya no salen como antes.")],
    "frases_ropa_aprieta": [tr("Al ponerte la ropa notas que te aprieta: los botones tiran y la cintura no cierra bien.")],
    "frases_ropa_holgada": [tr("La ropa te queda holgada: tendrás que pensar en comprarte una talla menos.")],
    "frases_tele_encender": [tr("Te dejas caer en el sofá y enciendes la tele."), tr("Coges el mando y la tele se enciende con un chasquido.")],
    "frases_noticias_entrada": [tr("Las noticias de la comarca. Buenas noches. Estos son los titulares."), tr("Comienza el informativo de Bravo Televisión.")],
    "frases_noticias_cierre": [tr("Y hasta aquí el informativo. Mañana, más."), tr("Eso es todo por hoy. Buenas noches.")],
    "noticias_ciudad": [tr("El Ayuntamiento anuncia obras en el paseo marítimo para el mes que viene."), tr("Los comerciantes del Mercado Central se quejan de las cuestas de la ciudad."),
                        tr("Sube el precio del pescado en la lonja por el mal tiempo en alta mar.")],
    "frases_concurso_entrada": [tr("¡Bienvenidos a Saber y Ganar en Bravo! Cinco preguntas, y en casa jugáis con nosotros. ¡Empezamos!")],
    "frases_concurso_acierto": [tr("¡Correcto! Lo sabías."), tr("¡Respuesta correcta! El público aplaude.")],
    "frases_concurso_fallo": [tr("¡Oh, no! La respuesta correcta era: {correcta}."), tr("Fallo. Era {correcta}.")],
    "frases_concurso_premio": [tr("¡Todas bien! Llamas al programa y te toca el premio del espectador: {euros} euros, que te ingresan en el acto.")],
    "frases_concurso_final": [tr("Has acertado {n} de {total}. El presentador se despide hasta mañana.")],
    "frases_tele_pareja": [tr("{n} se acurruca a tu lado y comenta lo que ve."), tr("{n} te roba el mando y acabáis riéndoos de la tele."), tr("{n} se queda dormid[o|a] en tu hombro antes del final.")],
    "frases_concurso_pareja": [tr("{n} contesta antes que tú y se ríe cuando acierta."), tr("{n}: ¡Esa me la sabía yo!")],
    "frases_futbol_no": [tr("Hoy no juega el Atlético Bravo. En el canal de deportes ponen un resumen de la jornada y poco más.")],
    "frases_consola_pareja": [tr("{n} coge el otro mando y jugáis un rato a ver quién gana."), tr("{n} mira cómo juegas y te anima en las partes difíciles.")],
    "publicaciones_gente": [tr("{autor}: Hoy en {barrio} hay más tráfico que nunca. ¿Alguien sabe qué pasa?"), tr("{autor}: Mi vecino ha vuelto a cantar en la ducha a las tres de la mañana."),
                            tr("{autor}: El mejor café de {ciudad} está en la barra del puerto. No acepto discusiones."), tr("{autor}: Se busca gato atigrado perdido por {barrio}. Responde a Bigotes."),
                            tr("{autor}: ¿Soy yo o cada día hay más baches en la carretera de la costa?")],
    "frases_red_policia": [tr("Una hora después, un mensaje de un número desconocido: «Hemos leído tu publicación. Nos vemos pronto». La policía te busca."),
                           tr("Tu publicación se comparte demasiado: la policía la ha visto y viene a hacerte unas preguntas.")],
    "palabras_delito": [tr("atraco"), tr("robo"), tr("robado"), tr("pistola"), tr("pasta fácil"), tr("botín"), tr("tiros"), tr("la poli")],
    "frases_match": [tr("¡Coincidencia! A {n} también le has gustado. Ya podéis escribiros."), tr("¡Hay chispa! {n} te ha dado también a «Me gusta».")],
    "frases_no_match": [tr("Le das a «Me gusta» a {n}. Por ahora, nada: si le gustas, te avisará la aplicación.")],
    "frases_chat_bien": [tr("{n} te contesta enseguida, con un emoticono que se ríe."), tr("{n}: Jajaja, me caes bien. Sigue."), tr("{n} tarda en contestar, pero cuando lo hace, se enrolla.")],
    "frases_chat_mal": [tr("{n} te deja en visto un buen rato. Luego, un «vale» seco."), tr("{n}: Mmm. Eso no me lo esperaba.")],
    "frases_chat_quedar": [tr("{n}: ¡Venga, sí! Me apetece conocerte en persona. Ya tienes mi número."), tr("{n}: Vale, quedamos. Te paso mi número.")],
    "frases_chat_quedar_no": [tr("{n}: Mejor vamos más despacio. Escríbeme un poco más antes.")],
    "frases_mientras": [tr("Mientras no estabas, {n} ha seguido con su vida: algún recado, un par de cafés y la tele de por las noches."),
                        tr("{n} ha tenido unos días tranquilos. Ha dormido bien y tiene ganas de moverse.")],
    "frases_cruce": [tr("{n}, uno de tus protagonistas, está {donde}. Acércate y háblale con la J."), tr("Ves a {n} {donde}: es otra de tus vidas. Acércate y háblale con la J.")],
    "frases_charla_prot": [tr("{n} te cuenta cómo le va: tiene {dinero} euros y la cabeza en sus cosas."), tr("{n}: ¿Tú también por aquí? Pues a ver si hacemos algo juntos, que hace tiempo.")],
    "frases_cambio": [tr("Cambias de vida. Ahora eres {n}."), tr("La ciudad sigue girando. Ahora la vives como {n}.")],
    "frases_llamada_prot": [tr("{n} coge el teléfono: «Ando por {donde}. Todo bien, ¿y tú?»."), tr("{n}: Estoy en {donde}. Si quieres algo, ven a verme.")],
    "frases_pide_dinero_si": [tr("{n} te pasa {euros} euros: «Para lo que necesites. Ya me lo devolverás»."), tr("{n} saca la cartera: «Toma, {euros}. Hoy por ti...»." )],
    "frases_pide_dinero_no": [tr("{n}: Ahora mismo no tengo ni para mí. Lo siento.")],
    "frases_quitar_prot": [tr("{n} hace las maletas, devuelve las llaves y se va de Puerto Bravo para no volver. Esa vida ya no está en esta partida."),
                           tr("{n} se despide de la ciudad con un mensaje corto y un billete de ida. Esa vida se cierra aquí.")],
    "frases_retoque_prot": [tr("Desde hoy, en la ciudad, se le conoce como {n}."), tr("Papeles nuevos y la vida de siempre: ahora es {n}.")],
    "casas_iniciales": ["piso_playa", "piso_centro", "cb_casa", "sl_piso", "ff_cabana"],
}, cero=("comentario_pct", "comentario_calle_pct", "fama_por_punto", "trato_por_punto", "entrevista_rechazo_pct", "entrevista_merito", "pareja_gusta",
         "pareja_disgusta", "banda_lealtad", "dolor_animo", "forma_baja_dia", "gasto_km_nado", "gasto_gimnasio", "vel_peso", "vel_forma", "golpe_forma",
         "aguante_peso", "concurso_premio", "concurso_llamada", "pareja_tele_afinidad", "policia_pct", "likes_animo", "pedir_pct", "horas_cambio",
         "forma_km", "seguidores_fama", "afeitado_dura", "peinado_precio", "repaso_precio", "peinado_horas", "peinarse_minutos", "despeinado_comentario_pct"))

# las listas de los datos (vida_protagonista.json); configurar() las rellena en el sitio, así quien las importa las ve al día
PEINADOS = []        # {"id", "nombre", "dicho", "precio", "estilo", "calle", "entrevista", "dura", "desc", "largo"}
BARBAS = []          # {"id", "nombre", "dicho", "precio", "estilo", "calle", "entrevista", "dura", "afeitado"}
TATUAJES = []        # {"id", "nombre", "dicho", "precio", "estilo", "calle", "entrevista", "dolor", "horas", "desc"}
ZONAS = []           # {"id", "nombre", "de", "dolor", "visible", "precio_factor"}
ESTUDIOS = []        # {"id", "lugar", "nombre", "servicios": [pelo, barba, tatuaje, laser], "precio_factor", "desc"}
CANALES = []         # {"id", "nombre", "tipo": noticias, concurso, futbol, cine, "sonido", "desc"}
PROGRAMAS = []       # {"id", "nombre", "tipo": pelicula o serie, "genero", "escenas": [...], "horas"}
PREGUNTAS = []       # {"id", "pregunta", "opciones": [...], "correcta": índice}
JUEGOS = []          # {"id", "nombre", "tipo": ritmo o esquivar, "precio", "desc", "rondas", "velocidad"}
SUCESOS = []         # {"id", "stat", "noticias": [...], "red": [...], "delito": bool, "fama": n}
PUBLICACIONES = []   # {"id", "nombre", "texto", "requiere", "fama", "prestigio", "riesgo", "seguidores"}
PERFILES = []        # {"id", "nombre", "edad", "genero", "le_gustan", "oficio", "caracter", "bio", "estilo", "adultos"}
TRABAJOS = []        # {"id", "nombre", "desc", "pasos": [...], "habilidad", "pago", "delito", "horas", "exito"}
CUIDADOS = []        # {"id", "tipo": depilacion, unas o maquillaje, "nombre", "dicho", "precio", "estilo", "calle", "entrevista", "dura",
                     #  "donde": salon, casa o los dos, "descuida", "desc"} (1.8.3: la estética, para todos)

TIPOS_SERVICIO = ("pelo", "barba", "tatuaje", "laser", "estetica")
TIPOS_CUIDADO = ("depilacion", "unas", "maquillaje")
TIPOS_CANAL = ("noticias", "concurso", "futbol", "cine")
HISTORIA = ("completadas", "decisiones", "fallos", "saltadas")
VEHICULOS = ("veh", "veh_fuera", "mis_vehiculos", "mio_sec")


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


def _lista(datos, clave, req=("id",)):
    v = datos.get(clave, [])
    return [x for x in v if isinstance(x, dict) and all(x.get(k) not in (None, "", []) for k in req)] if isinstance(v, list) else []


def configurar(datos):
    PEINADOS[:] = _lista(datos, "peinados", ("id", "nombre"))
    BARBAS[:] = _lista(datos, "barbas", ("id", "nombre"))
    TATUAJES[:] = _lista(datos, "tatuajes", ("id", "nombre"))
    ZONAS[:] = _lista(datos, "zonas_tatuaje", ("id", "nombre"))
    ESTUDIOS[:] = [e for e in _lista(datos, "estudios_imagen", ("id", "lugar")) if any(s in TIPOS_SERVICIO for s in (e.get("servicios") or []))]
    CANALES[:] = [c for c in _lista(datos, "canales_tele", ("id", "nombre")) if c.get("tipo") in TIPOS_CANAL]
    PROGRAMAS[:] = [x for x in _lista(datos, "programas_tele", ("id", "nombre")) if isinstance(x.get("escenas"), list) and x["escenas"]]
    PREGUNTAS[:] = [x for x in _lista(datos, "preguntas_concurso", ("id", "pregunta")) if isinstance(x.get("opciones"), list) and len(x["opciones"]) >= 2
                    and 0 <= int(_num(x.get("correcta"), -1)) < len(x["opciones"])]
    JUEGOS[:] = [x for x in _lista(datos, "juegos_consola", ("id", "nombre")) if x.get("tipo") in ("ritmo", "esquivar")]
    SUCESOS[:] = _lista(datos, "sucesos_vida", ("id", "stat"))
    PUBLICACIONES[:] = _lista(datos, "publicaciones_red", ("id", "nombre", "texto"))
    PERFILES[:] = [x for x in _lista(datos, "perfiles_citas", ("id", "nombre")) if int(_num(x.get("edad"), 18)) >= 18]
    TRABAJOS[:] = [x for x in _lista(datos, "trabajos_juntos", ("id", "nombre")) if isinstance(x.get("pasos"), list) and x["pasos"]]
    CUIDADOS[:] = [x for x in _lista(datos, "cuidados", ("id", "nombre")) if x.get("tipo") in TIPOS_CUIDADO]


def estilos():
    """Los estilos de imagen (clásico, moderno...): {id: cómo se dice}."""
    r = {}
    for linea in AJ.lista("estilos_imagen"):
        ident, _, nombre = str(linea).partition("=")
        if ident.strip():
            r[ident.strip()] = (nombre or ident).strip()
    return r


def de_lista(lista, ident):
    return next((x for x in lista if x.get("id") == ident), None)


def precio_de(cosa, estudio=None, factor=1.0):
    return max(0, int(round(_num(cosa.get("precio"), 0) * _num((estudio or {}).get("precio_factor"), 1.0) * factor)))


def cuidados_de(tipo, donde=None):
    """Los cuidados de un tipo (depilación, uñas, maquillaje) que se hacen en el salón («salon») o en casa («casa»)."""
    return [x for x in CUIDADOS if x.get("tipo") == tipo and (donde is None or (x.get("donde") or "salon") in (donde, "los_dos"))]


def descuido_txt(tipo):
    for linea in AJ.lista("descuidos"):
        k, _, v = str(linea).partition("=")
        if k.strip() == tipo and v.strip():
            return v.strip()
    return tr("el arreglo descuidado")


def estudio_de(p, l):
    """Los estudios de imagen de un lugar (puede haber varios servicios en uno)."""
    return [e for e in ESTUDIOS if e.get("lugar") == getattr(l, "id", None)]


def _con_mayuscula(t):
    return t[:1].upper() + t[1:] if t else t


class VidaProtagonista:
    """Mixin de Partida."""

    def vida_prot_iniciar(self):
        self.vp_otros = []                # los demás protagonistas de esta partida, tal como se guardan
        self._vp_t = 0.0
        self._vp_t_calle = 0.0
        self._vp_npcs = {}                # id de protagonista: la persona que lo representa en la calle
        self._vp_vistos = set()

    # ------------------------------------------------------------------ el estado
    def vp(self):
        """Lo tuyo: aspecto, cuerpo, tele, red, citas. Una partida anterior empieza con valores neutros."""
        d = getattr(self.j, "vida_prot", None)
        if not isinstance(d, dict):
            d = self.j.vida_prot = {}
        dia = int(getattr(self, "dia", 1) or 1)
        d.setdefault("prot_id", "p1")
        d.setdefault("pelo", "")
        d.setdefault("pelo_dia", dia)
        d.setdefault("barba", "")
        d.setdefault("barba_dia", dia)
        cu = d.get("cuidados")
        if not isinstance(cu, dict):
            cu = d["cuidados"] = {}
        for t in TIPOS_CUIDADO:                                  # una partida anterior: sin nada hecho, el vello cuenta desde hoy
            if not isinstance(cu.get(t), dict):
                cu[t] = {"id": "", "dia": dia}
        if not isinstance(d.get("tatuajes"), list):
            d["tatuajes"] = []
        if not isinstance(d.get("novedad"), dict):
            d["novedad"] = {}
        d.setdefault("peso", float(AJ("peso_inicial")))
        d.setdefault("forma", float(AJ("forma_inicial")))
        d.setdefault("comido", 0.0)
        d.setdefault("gimnasio", 0)
        d.setdefault("pie0", None)
        d.setdefault("nado0", None)
        if not isinstance(d.get("hechos"), list):
            d["hechos"] = []
        if not isinstance(d.get("stats0"), dict):
            d["stats0"] = {}
        if not isinstance(d.get("tele"), dict):
            d["tele"] = {}
        d.setdefault("consola", False)
        if not isinstance(d.get("juegos"), list):
            d["juegos"] = []
        if not isinstance(d.get("records"), dict):
            d["records"] = {}
        r = d.get("red")
        if not isinstance(r, dict):
            r = d["red"] = {}
        r.setdefault("seguidores", int(AJ("seguidores_iniciales")))
        if not isinstance(r.get("posts"), list):
            r["posts"] = []
        if not isinstance(r.get("hoy"), dict):
            r["hoy"] = {}
        c = d.get("citas")
        if not isinstance(c, dict):
            c = d["citas"] = {}
        c.setdefault("dia", -1)
        for k in ("vistos", "pasados"):
            if not isinstance(c.get(k), list):
                c[k] = []
        if not isinstance(c.get("matches"), dict):
            c["matches"] = {}
        if not isinstance(c.get("pasado_dia"), dict):
            c["pasado_dia"] = {}             # {perfil: día en que lo pasaste}: vuelve pasados unos días (issue 82)
        return d

    def vp_aspecto_activo(self):
        return bool(self.cfg["aspecto_personal"])

    def vp_cuerpo_activo(self):
        return bool(self.cfg["cuerpo_cambia"])

    def vp_red_activa(self):
        return bool(self.cfg["red_social_movil"])

    def vp_protas_activo(self):
        return bool(self.cfg["varios_protagonistas"])

    def vp_puede_barba(self):
        return self.j.genero in AJ.lista("barba_generos")

    # ------------------------------------------------------------------ el aspecto
    def vp_peinado(self):
        return de_lista(PEINADOS, self.vp()["pelo"])

    def vp_barba(self):
        return de_lista(BARBAS, self.vp()["barba"]) if self.vp_puede_barba() else None

    def vp_pelo_fase(self):
        """0 recién arreglado, 1 creciendo, 2 sin arreglar."""
        d = self.vp()
        pe = self.vp_peinado()
        dias = self.dia - int(_num(d.get("pelo_dia"), self.dia))
        dura = max(1.0, _num((pe or {}).get("dura"), AJ("pelo_dura"))) if pe else max(1.0, AJ("pelo_natural_dias")) / 2.0
        return 0 if dias < dura else 1 if dias < dura * 2 else 2

    def vp_barba_fase(self):
        """Lo mismo con la barba: 0 como la dejaste, 1 creciendo, 2 descuidada. Sin barba posible, 0."""
        if not self.vp_puede_barba():
            return 0
        d = self.vp()
        ba = self.vp_barba()
        dias = self.dia - int(_num(d.get("barba_dia"), self.dia))
        if ba is None:
            return 0 if dias < max(1, AJ("barba_natural_dias")) / 2.0 else 1 if dias < AJ("barba_natural_dias") else 2
        dura = max(1.0, _num(ba.get("dura"), AJ("afeitado_dura") if ba.get("afeitado") else AJ("barba_dura")))
        return 0 if dias < dura else 1 if dias < dura * 2 else 2

    def vp_tatuajes(self):
        """[(tatuaje, zona, ficha)] de los que llevas."""
        out = []
        for t in self.vp()["tatuajes"]:
            if isinstance(t, dict):
                ta, zo = de_lista(TATUAJES, t.get("t")), de_lista(ZONAS, t.get("z"))
                if ta and zo:
                    out.append((ta, zo, t))
        return out

    def vp_tatuaje_txt(self, ta, zo, ficha=None):
        t = tr("{tatuaje} {zona}").format(tatuaje=ta.get("dicho") or ta["nombre"], zona=zo.get("de") or zo["nombre"])
        return t + (tr(", a medio hacer") if ficha and ficha.get("medias") else "")

    def vp_aspecto_txt(self):
        """Cómo vas: el pelo, la barba, los tatuajes y el cuerpo, en una frase."""
        partes = []
        pe = self.vp_peinado()
        fase = self.vp_pelo_fase()
        if pe:
            partes.append(tr("el pelo: {corte}").format(corte=pe["nombre"].lower()) + (tr(", que ya pide un repaso") if fase == 1 else tr(", ya sin arreglar") if fase == 2 else ""))
        else:
            partes.append(tr("el pelo de siempre") + (tr(", largo y sin arreglar") if fase == 2 else ""))
        if self.sis.peinado.despeinado():
            partes.append(tr("el pelo revuelto: péinate"))
        if self.vp_puede_barba():
            ba = self.vp_barba()
            bf = self.vp_barba_fase()
            if ba is None:
                partes.append(tr("barba descuidada") if bf == 2 else tr("barba de unos días") if bf == 1 else tr("sin barba"))
            elif ba.get("afeitado"):
                partes.append(tr("barba descuidada") if bf == 2 else tr("barba de tres días") if bf == 1 else tr("recién afeitad[o|a]"))
            else:
                partes.append(ba["nombre"].lower() + (tr(", ya descuidada") if bf == 2 else ""))
        partes += self.vp_cuidados_txt()
        tats = self.vp_tatuajes()
        if tats:
            partes.append(tr("tatuajes: {lista}").format(lista=", ".join(self.vp_tatuaje_txt(ta, zo, f) for ta, zo, f in tats)))
        cuerpo = self.vp_cuerpo_txt() if self.vp_cuerpo_activo() else ""
        if cuerpo:
            partes.append(cuerpo)
        return "; ".join(partes)

    def vp_aspecto_corto(self):
        """Para los demás (la conversación con IA, otros jugadores): solo lo que se ve."""
        if not self.vp_aspecto_activo() and not self.vp_cuerpo_activo():
            return ""
        partes = []
        if self.vp_aspecto_activo():
            pe = self.vp_peinado()
            if pe:
                partes.append(pe["nombre"].lower())
            elif self.vp_pelo_fase() == 2:
                partes.append(tr("pelo largo sin arreglar"))
            if self.sis.peinado.despeinado():
                partes.append(tr("el pelo revuelto"))
            ba = self.vp_barba()
            if ba and not ba.get("afeitado"):
                partes.append(ba["nombre"].lower())
            elif self.vp_barba_fase() == 2:
                partes.append(tr("barba descuidada"))
            for t in TIPOS_CUIDADO:
                cu = self.vp_cuidado(t)
                if cu is not None and self.vp_cuidado_fase(t) < 2 and (cu.get("donde") or "salon") != "casa":
                    partes.append(cu["nombre"].lower())
                elif self.vp_cuidado_descuidado(t):
                    partes.append(descuido_txt(t))
            for ta, zo, f in self.vp_tatuajes():
                if zo.get("visible", True):
                    partes.append(tr("tatuaje de {t}").format(t=self.vp_tatuaje_txt(ta, zo, f)))
        if self.vp_cuerpo_activo():
            c = self.vp_complexion()
            if c:
                partes.append(c)
        if self.sis.salud.aspecto_txt():
            partes.append(self.sis.salud.aspecto_txt())          # una cicatriz que se ve (salud.py)
        return ", ".join(partes)

    def vp_impresion(self, contexto, descuido=True):
        """Lo que suma o resta tu aspecto en la calle («calle») o en una entrevista («entrevista»), y lo que más se ve. Sin
        «descuido», no cuenta el pelo ni la barba que han crecido: solo lo que has elegido llevar."""
        if not self.vp_aspecto_activo():
            return 0, ""
        total, mas = 0, (0, "")
        pe = self.vp_peinado()
        cosas = []
        if pe:
            cosas.append((int(_num(pe.get(contexto), 0)), pe.get("dicho") or pe["nombre"].lower()))
        if descuido and self.vp_pelo_fase() == 2:
            cosas.append((-1 if contexto == "entrevista" else 0, tr("el pelo sin arreglar")))
        if descuido and self.sis.peinado.despeinado():          # recién levantado o con la lluvia: un peine lo arregla (peinado.py)
            cosas.append((-1 if contexto == "entrevista" else 0, tr("el pelo revuelto")))
        ba = self.vp_barba()
        if ba:
            cosas.append((int(_num(ba.get(contexto), 0)), ba.get("dicho") or ba["nombre"].lower()))
        if descuido and self.vp_barba_fase() == 2:
            cosas.append((-1 if contexto == "entrevista" else 0, tr("la barba descuidada")))
        for t in TIPOS_CUIDADO:                                  # la estética, con el mismo peso que la barba (1.8.3)
            cu = self.vp_cuidado(t)
            if cu is not None and self.vp_cuidado_fase(t) < 2:
                cosas.append((int(_num(cu.get(contexto), 0)), cu.get("dicho") or cu["nombre"].lower()))
            if descuido and self.vp_cuidado_descuidado(t):
                cosas.append((-1 if contexto == "entrevista" else 0, descuido_txt(t)))
        for ta, zo, f in self.vp_tatuajes():
            if contexto == "entrevista" and not zo.get("visible", True):
                continue
            v = int(_num(ta.get(contexto), 0)) + int(_num(zo.get(contexto), 0)) - (1 if f.get("medias") and contexto == "calle" else 0)
            cosas.append((v, self.vp_tatuaje_txt(ta, zo, f)))
        if contexto == "entrevista":
            from . import vestuario
            e = vestuario.estilo(self)
            for linea in AJ.lista("estilos_entrevista"):
                ident, _, valor = str(linea).partition("=")
                if ident.strip() == e:
                    cosas.append((int(_num(valor, 0)), tr("la ropa")))
        if contexto == "calle" and self.vp_cuerpo_activo() and self.vp()["forma"] >= AJ("forma_fuerte"):
            cosas.append((1, tr("lo fuerte que estás")))
        for v, que in cosas:
            total += v
            if abs(v) > abs(mas[0]):
                mas = (v, que)
        return max(-3, min(3, total)), mas[1]

    def vp_cambiar(self, que, ident, dicho):
        """Algo nuevo en tu aspecto: la gente lo comentará unos días."""
        d = self.vp()
        d["novedad"] = {"dia": self.dia, "que": que, "id": ident, "dicho": dicho, "vistos": []}

    def vp_novedad(self, quien):
        """La novedad que aún no ha comentado «quien» (calle, pareja, banda), o None."""
        nv = self.vp()["novedad"]
        if not nv or self.dia - int(_num(nv.get("dia"), -99)) > AJ("novedad_dias") or quien in (nv.get("vistos") or []):
            return None
        return nv

    def _vp_visto(self, nv, quien):
        if quien != "calle":                                    # la calle es mucha gente: comentan varios
            nv.setdefault("vistos", []).append(quien)

    def vp_cortar_pelo(self, pe):
        d = self.vp()
        d["pelo"], d["pelo_dia"] = pe["id"], self.dia
        d["despeinado"] = ""
        self.j.stats["cortes_pelo"] = self.j.stats.get("cortes_pelo", 0) + 1
        self.vp_cambiar("pelo", pe["id"], pe.get("dicho") or pe["nombre"].lower())

    def vp_arreglar_barba(self, ba):
        d = self.vp()
        d["barba"], d["barba_dia"] = ba["id"], self.dia
        if not ba.get("afeitado"):
            self.vp_cambiar("barba", ba["id"], ba.get("dicho") or ba["nombre"].lower())

    def vp_afeitarse(self):
        """En el baño de casa: gratis. Deja la cara afeitada (o la barba que llevas, recortada)."""
        if not self.vp_puede_barba():
            return tr("No tienes barba que afeitar.")
        d = self.vp()
        ba = self.vp_barba()
        if ba is None or ba.get("afeitado"):
            afeitado = next((b for b in BARBAS if b.get("afeitado")), None)
            d["barba"] = afeitado["id"] if afeitado else ""
        d["barba_dia"] = self.dia
        self.son("maquinilla_pelo", cat="interfaz", vol=0.5)
        return AJ.frase("frases_afeitarte") + ("" if ba is None or ba.get("afeitado") else " " + tr("Te recortas {b} para que no se descuide.").format(b=ba["nombre"].lower()))

    # ------------------------------------------------------------------ la estética: depilación, uñas y maquillaje (1.8.3)
    def vp_vello_natural(self):
        """¿El vello vuelve solo y se nota, como la barba en quien la tiene? De serie, en las protagonistas."""
        return self.j.genero in AJ.lista("vello_generos")

    def vp_cuidado(self, tipo):
        x = self.vp()["cuidados"].get(tipo) or {}
        return de_lista(CUIDADOS, x.get("id")) if x.get("id") else None

    def vp_cuidado_dias(self, tipo):
        x = self.vp()["cuidados"].get(tipo) or {}
        return self.dia - int(_num(x.get("dia"), self.dia))

    def vp_cuidado_fase(self, tipo):
        """Como la barba: 0 recién hecho, 1 pide un repaso, 2 ya no se nota (o, con el vello, ha vuelto)."""
        cu = self.vp_cuidado(tipo)
        dias = self.vp_cuidado_dias(tipo)
        if cu is None:
            if tipo == "depilacion" and self.vp_vello_natural():
                n = max(1.0, AJ("vello_natural_dias"))
                return 0 if dias < n / 2.0 else 1 if dias < n else 2
            return 0
        dura = max(0.5, _num(cu.get("dura"), AJ("cuidado_dura")))
        return 0 if dias < dura else 1 if dias < dura * 2 else 2

    def vp_cuidado_descuidado(self, tipo):
        """¿Se nota el descuido, como la barba descuidada? El vello que vuelve en quien lo tiene de serie, y lo que se
        estropea a la vista (las uñas pintadas, la depilación de las cejas). El maquillaje, cuando se va, no se nota."""
        if not self.vp_aspecto_activo() or self.vp_cuidado_fase(tipo) < 2:
            return False
        if tipo == "depilacion" and self.vp_vello_natural():
            return True
        cu = self.vp_cuidado(tipo)
        return bool(cu and cu.get("descuida"))

    def vp_cuidados_txt(self):
        """Lo que se dice de la estética en «cómo vas»: [partes]."""
        partes = []
        for t in TIPOS_CUIDADO:
            cu = self.vp_cuidado(t)
            fase = self.vp_cuidado_fase(t)
            if cu is not None and fase < 2:
                partes.append(cu["nombre"].lower() + (tr(", que ya pide un repaso") if fase == 1 and t != "maquillaje" else ""))
            elif self.vp_cuidado_descuidado(t):
                partes.append(descuido_txt(t))
            elif t == "depilacion" and self.vp_vello_natural() and fase == 1:
                partes.append(tr("el vello empieza a asomar"))
        return partes

    def vp_hacer_cuidado(self, cu, en_casa=False):
        """Te haces algo de estética: queda apuntado desde hoy y, si se ve, la gente lo comenta unos días."""
        d = self.vp()
        d["cuidados"][cu["tipo"]] = {"id": cu["id"], "dia": self.dia}
        self.j.stats["cuidados_esteticos"] = self.j.stats.get("cuidados_esteticos", 0) + 1
        if not en_casa or int(_num(cu.get("calle"), 0)) or int(_num(cu.get("entrevista"), 0)):
            self.vp_cambiar("cuidado", cu["id"], cu.get("dicho") or cu["nombre"].lower())

    def vp_cuidado_en_casa(self, cu):
        """En el baño de casa: gratis. Devuelve la frase."""
        self.vp_hacer_cuidado(cu, en_casa=True)
        self.son({"depilacion": "depilacion_cera", "unas": "lima_unas", "maquillaje": "maquillaje_brocha"}.get(cu["tipo"], "lima_unas"), cat="interfaz", vol=0.5)
        return AJ.frase("frases_cuidado_casa", que=(cu.get("dicho") or cu["nombre"].lower()))

    def vp_tatuar(self, ta, zo, medias=False):
        d = self.vp()
        previo = next((t for t in d["tatuajes"] if isinstance(t, dict) and t.get("t") == ta["id"] and t.get("z") == zo["id"]), None)
        if previo is not None:
            previo["medias"] = bool(medias)
        else:
            d["tatuajes"].append({"t": ta["id"], "z": zo["id"], "dia": self.dia, "medias": bool(medias)})
        self.j.stats["tatuajes"] = self.j.stats.get("tatuajes", 0) + (0 if previo is not None else 1)
        self.vp_cambiar("tatuaje", ta["id"], self.vp_tatuaje_txt(ta, zo, {"medias": medias}))

    def vp_zonas_libres(self):
        ocupadas = {t.get("z") for t in self.vp()["tatuajes"] if isinstance(t, dict) and not t.get("medias")}
        return [z for z in ZONAS if z["id"] not in ocupadas]

    def vp_quitar_tatuaje(self, ficha):
        d = self.vp()
        if ficha in d["tatuajes"]:
            d["tatuajes"].remove(ficha)
        self.j.stats["tatuajes_quitados"] = self.j.stats.get("tatuajes_quitados", 0) + 1

    # ------------------------------------------------------------------ lo que dice la gente
    def vp_comentario(self, quien, n="", pers=None):
        """Lo que dice alguien de tu aspecto la primera vez que te ve con algo nuevo (y, en la calle, de vez en cuando si
        llamas la atención). quien: «calle», «pareja» o «banda». Aplica lo que suponga y devuelve la frase, o vacío."""
        if not self.vp_aspecto_activo() and not self.vp_cuerpo_activo():
            return ""
        nv = self.vp_novedad(quien) if self.vp_aspecto_activo() else None
        if nv is None:
            return self._vp_comentario_cuerpo(quien, n)
        que = nv.get("dicho") or tr("ese cambio")
        if quien == "pareja":
            self._vp_visto(nv, quien)
            gusto = self.vp_gusto_de(pers) if pers else ""
            cosa = de_lista({"pelo": PEINADOS, "barba": BARBAS, "cuidado": CUIDADOS}.get(nv.get("que"), TATUAJES), nv.get("id")) or {}
            pid = (pers or {}).get("id")
            if gusto and cosa.get("estilo") == gusto:
                if pid and AJ.entero("pareja_gusta"):
                    self.sumar_afinidad(pid, AJ.entero("pareja_gusta"))
                return AJ.frase("frases_pareja_gusta", n=n, que=que)
            r = random.Random(zlib.crc32(f"{pid}:{nv.get('id')}".encode("utf-8"))).random()
            if r < 0.45:
                if pid and AJ.entero("pareja_disgusta"):
                    self.sumar_afinidad(pid, -AJ.entero("pareja_disgusta"))
                return AJ.frase("frases_pareja_no", n=n, que=que)
            return AJ.frase("frases_pareja_neutro", n=n, que=que)
        v, _ = self.vp_impresion("calle")
        if quien == "banda":
            self._vp_visto(nv, quien)
            if v >= 0 and AJ.entero("banda_lealtad"):
                for f in self.banda_fichas() if hasattr(self, "banda_fichas") else []:
                    f["lealtad"] = min(100, int(_num(f.get("lealtad"), 50)) + AJ.entero("banda_lealtad"))
            return AJ.frase("frases_banda_bien" if v >= 0 else "frases_banda_mal", n=n, que=que)
        clave = "frases_calle_bien" if v > 0 else "frases_calle_mal" if v < 0 else "frases_calle_neutro"
        return AJ.frase(clave, n=n, que=que)

    def _vp_comentario_cuerpo(self, quien, n):
        """Si no hay novedad del aspecto: algo sobre el cuerpo, cuando ha cambiado de verdad, una vez."""
        if not self.vp_cuerpo_activo():
            return ""
        d = self.vp()
        cambio = d.get("cuerpo_nuevo")
        if not cambio or quien in (d.get("cuerpo_vistos") or []):
            return ""
        d.setdefault("cuerpo_vistos", []).append(quien)
        if quien == "pareja":
            return AJ.frase("frases_pareja_cuerpo", n=n)
        clave = {"fuerte": "frases_calle_fuerte", "peso": "frases_calle_peso", "delgado": "frases_calle_delgado"}.get(cambio)
        return AJ.frase(clave, n=n) if clave and quien == "calle" else ""

    def vp_gusto_de(self, pers):
        """El estilo de imagen que le gusta a una persona de tu vida social: el de sus datos o uno fijo de la partida."""
        e = (pers or {}).get("estilo_imagen")
        lista = list(estilos())
        if e in lista:
            return e
        if not lista or not pers:
            return ""
        return random.Random(zlib.crc32(f"{getattr(self.j, 'semilla', 0)}-imagen-{pers.get('id')}".encode("utf-8"))).choice(lista)

    def vp_al_saludar(self, nombre, f):
        """Al saludar a alguien de la calle: tu aspecto cuenta en la confianza y, a veces, lo comenta."""
        if not self.vp_aspecto_activo():
            return ""
        v, _ = self.vp_impresion("calle")
        if v and AJ.entero("trato_por_punto"):
            f["confianza"] = max(-100, min(100, f["confianza"] + v * AJ.entero("trato_por_punto")))
        if random.random() * 100 < AJ("comentario_pct"):
            frase = self.vp_comentario("calle", nombre)
            if frase:
                return frase
        if self.sis.peinado.despeinado() and random.random() * 100 < AJ("despeinado_comentario_pct"):
            return AJ.frase("frases_calle_despeinado", n=nombre)      # con lo que se arregla: un peine (peinado.py)
        return ""

    def vp_factor_fama(self):
        """La fama que ganas en la calle, multiplicada por tu imagen: imponer ayuda, dar risa resta."""
        if not self.vp_aspecto_activo():
            return 1.0
        v, _ = self.vp_impresion("calle")
        return max(0.5, 1.0 + v * AJ("fama_por_punto") / 100.0)

    def vp_entrevista(self, c):
        """La primera impresión en la entrevista de un contrato fijo. Devuelve (rechazado, frase)."""
        if not self.vp_aspecto_activo():
            return False, ""
        v, que = self.vp_impresion("entrevista")
        if v < 0:
            elegido, que_elegido = self.vp_impresion("entrevista", descuido=False)       # dejarse crecer el pelo no te cierra la puerta: solo lo que eliges llevar
            if elegido < 0 and random.random() * 100 < -elegido * AJ("entrevista_rechazo_pct"):
                return True, AJ.frase("frases_entrevista_rechazo", que=que_elegido)
            return False, AJ.frase("frases_entrevista_mal", que=que)
        if v > 0:
            return False, AJ.frase("frases_entrevista_bien", que=que)
        return False, ""

    def _vp_calle(self, dt):
        """De vez en cuando, al pasar junto a alguien, comenta lo nuevo de tu aspecto o de tu cuerpo."""
        self._vp_t_calle -= dt
        if self._vp_t_calle > 0:
            return
        self._vp_t_calle = max(10.0, AJ("comentario_calle_cada")) * random.uniform(0.7, 1.3)
        j = self.j
        if j.veh or j.estrellas or self.mision or random.random() * 100 >= AJ("comentario_calle_pct"):
            return
        if self.vp_novedad("calle") is None and not self.vp().get("cuerpo_nuevo"):
            return
        x, y = self.pos()
        cerca = [q for q in self.personas if q.tipo == "civil" and not q.muerto and not q.hostil and not q.tag and q.dist(x, y) < 9]
        if not cerca:
            return
        q = min(cerca, key=lambda o: o.dist(x, y))
        from .charla import ficha
        f = ficha(q)
        frase = self.vp_comentario("calle", f["nombre"])
        if frase:
            self.son("murmullo", xy=(q.x, q.y), vol=0.4)
            self.decir(frase)

    # ------------------------------------------------------------------ el cuerpo
    def vp_complexion(self):
        """Cómo es tu cuerpo, dicho como lo vería otra persona."""
        d = self.vp()
        peso, forma = d["peso"], d["forma"]
        if peso >= AJ("peso_obeso"):
            t = tr("con bastante sobrepeso")
        elif peso >= AJ("peso_sobrepeso"):
            t = tr("con algunos kilos de más")
        elif peso >= AJ("peso_lleno"):
            t = tr("rellenit[o|a]")
        elif peso <= AJ("peso_delgado"):
            t = tr("muy delgad[o|a]")
        else:
            t = ""
        if forma >= AJ("forma_fuerte"):
            t = (t + tr(" y ") if t else "") + tr("muy fuerte")
        elif forma >= AJ("forma_buena"):
            t = (t + tr(" y ") if t else "") + tr("en forma")
        elif forma <= AJ("forma_floja"):
            t = (t + tr(" y ") if t else "") + tr("en baja forma")
        return t

    def vp_cuerpo_txt(self):
        c = self.vp_complexion()
        return tr("cuerpo: {c}").format(c=c) if c else tr("cuerpo: normal")

    def vp_peso_kilos(self):
        """El peso dicho en kilos, para la báscula: el índice 50 son unos 72 kilos (un poco más o menos según la altura)."""
        base = 72 if self.j.genero != "m" else 62
        return int(round(base * (0.7 + 0.6 * self.vp()["peso"] / 100.0)))

    def vp_comer(self, cuanto):
        """Se come algo: suma a lo de hoy. Lo que pasa del gasto del día engorda al acabar el día."""
        if self.vp_cuerpo_activo():
            d = self.vp()
            d["comido"] = _num(d.get("comido"), 0.0) + max(0.0, _num(cuanto, 0.0))

    def vp_entrenar(self):
        """Una sesión de gimnasio. Devuelve lo que se nota."""
        if not self.vp_cuerpo_activo():
            return ""
        d = self.vp()
        d["gimnasio"] = int(_num(d.get("gimnasio"), 0)) + 1
        antes = d["forma"]
        d["forma"] = min(100.0, d["forma"] + AJ("forma_gimnasio"))
        self.j.stats["entrenamientos"] = self.j.stats.get("entrenamientos", 0) + 1
        return tr(" Tu forma física pasa de {a} a {b} sobre cien.").format(a=int(antes), b=int(d["forma"]))

    def vp_factor_velocidad(self):
        if not self.vp_cuerpo_activo() or getattr(self, "en_servidor", False):
            return 1.0
        d = self.vp()
        f = 1.0 - max(0.0, d["peso"] - AJ("peso_lento")) * AJ("vel_peso") + (d["forma"] - 50.0) * AJ("vel_forma")
        return max(AJ("vel_min"), min(AJ("vel_max"), f))

    def vp_fuerza(self):
        """Lo que pegan tus puños y tus golpes cuerpo a cuerpo, multiplicado."""
        if not self.vp_cuerpo_activo() or getattr(self, "en_servidor", False):
            return 1.0
        return max(AJ("golpe_min"), min(AJ("golpe_max"), 1.0 + (self.vp()["forma"] - AJ("forma_inicial")) * AJ("golpe_forma")))

    def vp_factor_aguante(self):
        """Lo deprisa que te cansas nadando: más con kilos de más, menos en forma."""
        if not self.vp_cuerpo_activo() or getattr(self, "en_servidor", False):
            return 1.0
        d = self.vp()
        return max(0.6, 1.0 + max(0.0, d["peso"] - AJ("peso_lento")) * AJ("aguante_peso") - max(0.0, d["forma"] - 50.0) * AJ("aguante_peso") / 2)

    def _vp_dia_cuerpo(self):
        """Al acabar el día: lo comido contra lo gastado, y la forma que se gana o se pierde."""
        d = self.vp()
        s = self.j.stats
        pie, nado = _num(s.get("metros_pie"), 0.0), _num(s.get("metros_nadando"), 0.0)
        km_pie = max(0.0, pie - _num(d.get("pie0"), pie)) / 1000.0
        km_nado = max(0.0, nado - _num(d.get("nado0"), nado)) / 1000.0
        d["pie0"], d["nado0"] = pie, nado
        comido, gym = _num(d.get("comido"), 0.0), int(_num(d.get("gimnasio"), 0))
        d["comido"], d["gimnasio"] = 0.0, 0
        if not self.vp_cuerpo_activo():
            return ""
        cat_peso, cat_forma = self._vp_cat_peso(), self._vp_cat_forma()
        if comido > 0:                                           # un día sin comer nada (sin datos, o en la cárcel) no cuenta
            gasto = AJ("gasto_base") + km_pie * AJ("gasto_km_pie") + km_nado * AJ("gasto_km_nado") + gym * AJ("gasto_gimnasio")
            sobra = comido - gasto
            cambio = sobra * (AJ("peso_por_punto") if sobra > 0 else AJ("adelgaza_por_punto"))
            d["peso"] = max(10.0, min(110.0, d["peso"] + max(-AJ("peso_dia_max"), min(AJ("peso_dia_max"), cambio))))
        mueve = min(AJ("forma_km_max"), (km_pie + km_nado * 3) * AJ("forma_km"))
        if gym == 0 and mueve < 0.5:
            d["forma"] = max(5.0, d["forma"] - AJ("forma_baja_dia"))
        else:
            d["forma"] = min(100.0, d["forma"] + mueve)
        textos = []
        nuevo_peso, nueva_forma = self._vp_cat_peso(), self._vp_cat_forma()
        if nuevo_peso != cat_peso:
            sube = nuevo_peso > cat_peso
            textos.append(AJ.frase("frases_peso_sube" if sube else "frases_peso_baja") + " " + AJ.frase("frases_ropa_aprieta" if sube else "frases_ropa_holgada"))
            d["cuerpo_nuevo"], d["cuerpo_vistos"] = ("peso" if sube and nuevo_peso >= 1 else "delgado" if not sube and nuevo_peso <= -1 else ""), []
        if nueva_forma != cat_forma:
            sube = nueva_forma > cat_forma
            textos.append(AJ.frase("frases_forma_sube" if sube else "frases_forma_baja"))
            if sube and nueva_forma >= 1:
                d["cuerpo_nuevo"], d["cuerpo_vistos"] = "fuerte", []
        return " ".join(textos)

    def _vp_cat_peso(self):
        p = self.vp()["peso"]
        return -1 if p <= AJ("peso_delgado") else 0 if p < AJ("peso_lleno") else 1 if p < AJ("peso_sobrepeso") else 2 if p < AJ("peso_obeso") else 3

    def _vp_cat_forma(self):
        f = self.vp()["forma"]
        return -1 if f <= AJ("forma_floja") else 0 if f < AJ("forma_buena") else 1 if f < AJ("forma_fuerte") else 2

    # ------------------------------------------------------------------ lo que has hecho: las noticias y la red
    def _vp_hechos(self):
        """Mira cómo han cambiado tus estadísticas: cada suceso de los datos que ha subido queda apuntado con su día."""
        d = self.vp()
        s0 = d["stats0"]
        s = self.j.stats
        for su in SUCESOS:
            k = su["stat"]
            v = s.get(k, 0)
            if not isinstance(v, (int, float)):
                continue
            if k not in s0:
                s0[k] = v
                continue
            if v > s0[k]:
                d["hechos"].append({"id": su["id"], "dia": self.dia, "n": v - s0[k]})
                s0[k] = v
                del d["hechos"][:-30]
            elif v < s0[k]:
                s0[k] = v

    def vp_hechos_recientes(self, dias=3):
        """[(suceso, hecho)] de los últimos días, del más nuevo al más viejo, uno por suceso."""
        vistos, out = set(), []
        for h in reversed(self.vp()["hechos"]):
            if not isinstance(h, dict) or self.dia - int(_num(h.get("dia"), -99)) > dias or h.get("id") in vistos:
                continue
            su = de_lista(SUCESOS, h.get("id"))
            if su:
                vistos.add(h["id"])
                out.append((su, h))
        return out

    def _vp_tu(self, su):
        """Cómo te nombran: por tu nombre si es algo bueno o si tienes fama; si no, «alguien»."""
        j = self.j
        if su.get("delito") and float(j.reputacion or 0) < _num(su.get("fama"), 30):
            return tr("un individuo sin identificar")
        return getattr(j, "alias", "") or f"{j.nombre} {j.apellido}".strip()

    def vp_noticias(self):
        """Lo que cuenta el informativo de la tele: lo tuyo primero, luego la ciudad."""
        out = []
        for su, h in self.vp_hechos_recientes(2):
            lista = [t for t in (su.get("noticias") or []) if isinstance(t, str) and t.strip()]
            if lista:
                out.append(random.choice(lista).replace("{tu}", self._vp_tu(su)).replace("{n}", str(int(_num(h.get("n"), 1)))))
        for f in (getattr(self, "trucos_noticias", None), getattr(self, "est_noticias", None), getattr(self, "limpieza_noticias", None), getattr(self, "igl_anuncio_dia", None)):
            try:
                out += list(f() or []) if f else []
            except Exception:
                pass
        if self.dia_txt():
            out.append(self.dia_txt())
        try:
            out.append(self.noticia())
        except Exception:
            pass
        resto = list(AJ.lista("noticias_ciudad"))
        random.shuffle(resto)
        out += resto
        vistos, limpio = set(), []
        for t in out:
            if t and t not in vistos:
                vistos.add(t)
                limpio.append(t)
        return limpio[:max(1, AJ.entero("noticias_n"))]

    def _vp_autor(self, rng=random):
        from . import gente as G
        g = rng.choice("hm")
        return f"{rng.choice(G.nombres(g))} {rng.choice(G.lista('apellidos'))}"

    def vp_muro(self):
        """Lo que se lee hoy en la red social: reacciones a lo tuyo, pistas de lo que pasa, cotilleos y tus publicaciones."""
        rng = random.Random(f"muro:{getattr(self.j, 'semilla', 0)}:{self.dia}:{int(self.reloj // 120)}")
        x, y = self.pos()
        barrio, ciudad = self.mundo.barrio(x, y)["nombre"], self.mundo.nombre
        posts = []
        for su, h in self.vp_hechos_recientes(3):
            lista = [t for t in (su.get("red") or []) if isinstance(t, str) and t.strip()]
            if lista:
                posts.append(tr("{autor}: {texto}").format(autor=self._vp_autor(rng), texto=rng.choice(lista).replace("{tu}", self._vp_tu(su))))
        nv = self.vp_novedad("red") if self.vp_aspecto_activo() else None
        if nv:
            posts.append(tr("{autor}: Hoy he visto a {tu} con {que}. Ojo, que se lleva.").format(autor=self._vp_autor(rng), tu=self.j.nombre, que=nv.get("dicho", "")))
        pistas = []
        for f in (getattr(self, "igl_anuncio_dia", None), getattr(self, "est_noticias", None)):
            try:
                pistas += list(f() or []) if f else []
            except Exception:
                pass
        if self.dia_txt():
            pistas.append(self.dia_txt())
        try:
            pistas.append(self.rumor())
        except Exception:
            pass
        aviso = self.masc_aviso_txt() if hasattr(self, "masc_aviso_txt") else ""
        if aviso:
            posts.insert(0, aviso)                               # la mascota perdida: arriba del todo (mascotas.py)
        for t in pistas[:4]:
            posts.append(tr("{autor}: {texto}").format(autor=self._vp_autor(rng), texto=t))
        for t in reversed(self.vs_cotilleos_muro()):             # la prensa del corazón: tus citas (vida_sigue.py)
            posts.insert(0, t)
        for t in reversed(self.sis.marli.muro_historia()):       # lo que la historia de Marli dice que se ha publicado (marli.py)
            posts.insert(0, t)
        for t in self.ru_muro(rng):                              # El Muelle también se hace eco de lo que se dice (rumores.py)
            posts.append(tr("{autor}: {texto}").format(autor=self._vp_autor(rng), texto=t))
        for t in self.po_muro(rng):                              # y de la campaña, el pleno y los escándalos (politica.py)
            posts.append(tr("{autor}: {texto}").format(autor=self._vp_autor(rng), texto=t))
        for t in self.sis.marli.muro(rng):                       # y de lo que se dice de Marli, la curandera (marli.py)
            posts.append(tr("{autor}: {texto}").format(autor=self._vp_autor(rng), texto=t))
        gente = list(AJ.lista("publicaciones_gente"))
        rng.shuffle(gente)
        for t in gente[:3]:
            posts.append(t.replace("{autor}", self._vp_autor(rng)).replace("{barrio}", barrio).replace("{ciudad}", ciudad))
        mios = [x for x in self.vp()["red"]["posts"] if isinstance(x, dict)][-3:]
        for m in reversed(mios):
            posts.insert(0, tr("Tú, hace {dias}: {texto}. {likes} me gusta.").format(dias=self._vp_hace(m.get("dia")), texto=m.get("texto", ""), likes=int(_num(m.get("likes"), 0))))
        return posts[:max(3, AJ.entero("red_feed") + len(mios))]

    def _vp_hace(self, dia):
        n = self.dia - int(_num(dia, self.dia))
        return tr("un rato") if n <= 0 else tr("un día") if n == 1 else tr("{n} días").format(n=n)

    def vp_publicaciones_posibles(self):
        """Lo que puedes publicar ahora: [(publicación, motivo para no poder, o vacío)]."""
        d = self.vp()
        hechos = {su["id"] for su, _ in self.vp_hechos_recientes(3)}
        out = []
        for pu in PUBLICACIONES:
            req = str(pu.get("requiere") or "libre")
            motivo = ""
            if req == "aspecto" and self.vp_novedad("red") is None:
                motivo = tr("no te has cambiado nada estos días")
            elif req == "pareja" and not (self.j.pareja and self.vida_sentimental()):
                motivo = tr("no tienes pareja")
            elif req == "dinero" and self.j.dinero < 1000:
                motivo = tr("no llevas dinero para presumir")
            elif req == "cuerpo" and (not self.vp_cuerpo_activo() or d["forma"] < AJ("forma_buena")):
                motivo = tr("todavía no estás en forma")
            elif req not in ("libre", "aspecto", "pareja", "dinero", "cuerpo") and req not in hechos:
                continue                                         # un suceso que no ha pasado estos días: ni sale
            if d["red"]["hoy"].get(pu["id"]) == self.dia:
                motivo = tr("ya lo has publicado hoy")
            out.append((pu, motivo))
        return out

    def vp_publicar(self, pu=None, texto=None):
        """Publicas algo. Devuelve la frase de lo que pasa. Presumir de un delito lo lee también la policía."""
        d = self.vp()
        r = d["red"]
        hoy = sum(1 for x in r["posts"] if isinstance(x, dict) and x.get("dia") == self.dia)
        if hoy >= AJ.entero("publicar_dia"):
            return False, tr("Hoy ya has publicado bastante. Mañana más.")
        if pu is not None and r["hoy"].get(pu["id"]) == self.dia:     # una vez al día cada una, también fuera del menú (issue 122, B8b)
            return False, tr("Eso ya lo has publicado hoy. Mañana podrás volver a hacerlo.")
        if pu is not None:
            texto = pu["texto"].replace("{tu}", self.j.nombre).replace("{ciudad}", self.mundo.nombre)
            riesgo, fama, prestigio, extra = _num(pu.get("riesgo"), 0), _num(pu.get("fama"), 0), _num(pu.get("prestigio"), 0), _num(pu.get("seguidores"), 0)
            r["hoy"][pu["id"]] = self.dia
        else:
            texto = str(texto or "").strip()[:200]
            if not texto:
                return False, tr("No has escrito nada.")
            baja = texto.lower()
            delito = any(str(w).lower() in baja for w in AJ.lista("palabras_delito"))
            riesgo, fama, prestigio, extra = (AJ("policia_pct") if delito else 0), (1 if delito else 0), 0, 0
        seg = int(r["seguidores"])
        likes = max(0, int(round(seg * AJ("likes_por_seguidor") * random.uniform(0.6, 1.4) + random.randint(0, 3))))
        nuevos = max(0, int(round(AJ("seguidores_post") + extra + float(self.j.reputacion or 0) * AJ("seguidores_fama") * random.random())))
        r["seguidores"] = seg + nuevos
        r["posts"].append({"dia": self.dia, "texto": texto, "likes": likes})
        del r["posts"][:-20]
        self.j.stats["publicaciones"] = self.j.stats.get("publicaciones", 0) + 1
        self.son("red_publicar", cat="interfaz")
        partes = [tr("Publicado: «{texto}». {likes} me gusta y {n} seguidores nuevos: ya tienes {total}.").format(texto=texto, likes=likes, n=nuevos, total=r["seguidores"])]
        if fama:
            self.cambiar_reputacion(fama)
        if prestigio:
            self.cambiar_ciudadania(prestigio)
        if likes >= 10 and AJ.entero("likes_animo"):
            self.cambiar_animo(AJ.entero("likes_animo"))
        if riesgo and random.random() * 100 < riesgo and not self.cfg["sin_policia"] and not getattr(self, "en_servidor", False):
            partes.append(AJ.frase("frases_red_policia"))
            self.delito(AJ("policia_puntos"), tr("presumir de un delito en la red"), siempre=True)
        return True, " ".join(partes)

    # ------------------------------------------------------------------ la aplicación de citas
    def vp_mi_genero(self):
        g = self.cfg["mi_genero"]
        return g if g in ("h", "m") else self.j.genero

    def vp_vuelve_dias(self):
        """Los días que tarda en volver un perfil que pasaste (Opciones, Brava Cita), o None si no vuelve nunca."""
        return {"pronto": 1, "tarde": AJ.entero("perfil_vuelve_tarde"), "nunca": None}.get(self.cfg["citas_vuelven"], AJ.entero("perfil_vuelve_dias"))

    def vp_pasado_hace(self, c, pid):
        """¿Pasaste este perfil y aún no le toca volver? Los de partidas antiguas, sin día apuntado, vuelven ya."""
        dia = c["pasado_dia"].get(pid)
        if dia is None:
            return False
        dias = self.vp_vuelve_dias()
        return dias is None or self.dia - int(dia) < dias

    def vp_perfiles(self, todos=False):
        """Los perfiles que te enseña hoy la aplicación: te atraen, les atraes, son para adultos solo si está activado, no
        los conoces todavía y, si los pasaste, ya les toca volver (issue 82). `todos`: sin el tope del día."""
        c = self.vp()["citas"]
        if c["dia"] != self.dia:
            c["dia"], c["vistos"] = self.dia, []
        ya = {r["contacto"].get("perfil") for r in self.j.relaciones.values() if isinstance(r, dict) and isinstance(r.get("contacto"), dict)}
        mio = self.vp_mi_genero()
        out = []
        for pf in PERFILES:
            if pf.get("adultos") and not self.modo_adulto():
                continue
            if pf.get("genero") in ("h", "m") and not self.me_atrae(pf["genero"]):
                continue
            gusta = pf.get("le_gustan") or "todos"
            if gusta not in ("todos", mio) and not (isinstance(gusta, list) and mio in gusta):
                continue
            if pf["id"] in ya or pf["id"] in c["matches"] or self.vp_pasado_hace(c, pf["id"]):
                continue
            out.append(pf)
        rng = random.Random(f"citas:{getattr(self.j, 'semilla', 0)}:{self.dia}")
        rng.shuffle(out)
        if todos:
            return out
        return [pf for pf in out if pf["id"] not in c["vistos"]][:max(0, AJ.entero("perfiles_dia") - len(c["vistos"]))]

    def vp_atractivo(self, pf=None):
        """Lo que suma tu perfil: tu imagen, ir limpio, estar en forma y, si coincide, tu ropa con su estilo."""
        v, _ = self.vp_impresion("calle")
        if self.apesta():
            v -= 1
        if self.vp_cuerpo_activo() and self.vp()["forma"] >= AJ("forma_buena"):
            v += 1
        if pf and pf.get("estilo"):
            from . import vestuario
            if vestuario.estilo(self) == pf["estilo"]:
                v += 1
        return v

    def vp_like(self, pf):
        """Me gusta: hay coincidencia o no. Devuelve (coincide, frase)."""
        c = self.vp()["citas"]
        c["vistos"].append(pf["id"])
        prob = AJ("match_pct") + self.vp_atractivo(pf) * AJ("match_atractivo")
        rng = random.Random(f"match:{getattr(self.j, 'semilla', 0)}:{pf['id']}:{self.dia}")
        if rng.random() * 100 < max(5, min(100, prob)):
            c["matches"][pf["id"]] = {"af": 0, "msg": 0, "dia": self.dia}
            self.son("citas_match", cat="interfaz")
            self.j.stats["coincidencias"] = self.j.stats.get("coincidencias", 0) + 1
            return True, AJ.frase("frases_match", n=pf["nombre"])
        c["pasados"].append(pf["id"])
        c["pasado_dia"][pf["id"]] = self.dia
        self.son("citas_deslizar", cat="interfaz", vol=0.6)
        return False, AJ.frase("frases_no_match", n=pf["nombre"])

    def vp_pasar(self, pf):
        c = self.vp()["citas"]
        c["vistos"].append(pf["id"])
        c["pasados"].append(pf["id"])
        c["pasado_dia"][pf["id"]] = self.dia
        del c["pasados"][:-40]
        self.son("citas_deslizar", cat="interfaz", vol=0.6, tono=0.8)

    def vp_escribir(self, pf, tono):
        """Un mensaje en el chat: «pregunta», «broma», «cumplido» o «atrevido». Cada carácter recibe mejor unos que otros."""
        m = self.vp()["citas"]["matches"].get(pf["id"])
        if m is None:
            return tr("Ya no tienes conversación con {n}.").format(n=pf["nombre"])
        from . import gente as G
        car = G.habla_de(pf.get("caracter") or "amable")
        gustos = {"hablador": ("pregunta", "broma"), "amable": ("cumplido", "pregunta"), "chulo": ("broma", "atrevido"), "timido": ("pregunta",),
                  "seco": ("cumplido",)}.get(car, ("pregunta", "cumplido"))
        bien = tono in gustos or random.random() < 0.35
        if tono == "atrevido" and not self.modo_adulto():
            bien = False
        m["af"] = int(_num(m.get("af"), 0)) + (AJ.entero("chat_afinidad") if bien else -AJ.entero("chat_afinidad") // 2)
        m["msg"] = int(_num(m.get("msg"), 0)) + 1
        self.son("red_notificacion", cat="interfaz", vol=0.6)
        return AJ.frase("frases_chat_bien" if bien else "frases_chat_mal", n=pf["nombre"])

    def vp_quedar(self, pf):
        """Proponer quedar: si ha ido bien, esa persona entra en tu vida social como contacto y se queda para un plan.
        Devuelve (persona o None, frase)."""
        c = self.vp()["citas"]
        m = c["matches"].get(pf["id"])
        if m is None:
            return None, tr("Ya no tienes conversación con {n}.").format(n=pf["nombre"])
        if int(_num(m.get("msg"), 0)) < AJ.entero("mensajes_quedar") or int(_num(m.get("af"), 0)) < AJ.entero("chat_afinidad"):
            return None, AJ.frase("frases_chat_quedar_no", n=pf["nombre"])
        lugares = [l for l in self.mundo.lugares.values() if l.tipo in ("bar", "taberna", "comida", "pizzeria", "cine", "plaza", "feria") and not l.d.get("adultos")]
        if not lugares:
            lugares = [l for l in self.mundo.lugares.values() if l.tipo not in ("casa", "salida", "escondite")]
        if not lugares:
            return None, tr("En esta localidad no hay dónde quedar.")
        x, y = self.pos()
        lugar = random.Random(f"{pf['id']}:{self.dia}").choice(sorted(lugares, key=lambda l: math.hypot(l.x - x, l.y - y))[:6])
        acts = [a["id"] for a in self.dato_adulto("actividades")]
        regalos = [g["id"] for g in self.dato_adulto("regalos")]
        from .laboratorio import RITMOS
        pid = "contacto_cita_" + pf["id"]
        pers = {"id": pid, "nombre": pf["nombre"], "edad": int(_num(pf.get("edad"), 25)), "genero": pf.get("genero") if pf.get("genero") in ("h", "m") else "m",
                "oficio": tr(pf.get("oficio", "")), "caracter": pf.get("caracter", "amable"), "lugar": lugar.id, "desc": pf.get("bio") or tr(pf.get("oficio", "")),          # el oficio de una palabra («farmacéutica») parece un identificador: se traduce aquí
                "gustos": [g for g in (pf.get("gustos") or []) if g in acts] or random.sample(acts, min(2, len(acts))), "ritmo": random.choice(RITMOS),
                "perfil": pf["id"]}
        if pf.get("estilo"):
            pers["estilo"] = pf["estilo"]
        if regalos:
            pers["regalo"] = random.choice(regalos)
        from .noches import gustos_contacto
        pers.update(gustos_contacto(self))
        r = self.relacion(pid)
        r.update(contacto=pers, afinidad=max(int(r.get("afinidad", 5)), AJ.entero("afinidad_inicial") + int(_num(m.get("af"), 0)) // 2))
        c["matches"].pop(pf["id"], None)
        self.j.stats["citas_app"] = self.j.stats.get("citas_app", 0) + 1
        self.son("movil", cat="interfaz", vol=0.5)
        return pers, AJ.frase("frases_chat_quedar", n=pf["nombre"])

    # ------------------------------------------------------------------ los protagonistas
    def vp_a_dict(self, d):
        if self.vp_otros:
            d["protagonistas"] = [dict(x) for x in self.vp_otros]

    def vp_cargar(self, d):
        lista = d.get("protagonistas")
        self.vp_otros = [dict(x) for x in lista if isinstance(x, dict) and isinstance(x.get("jugador"), dict) and x.get("id")] if isinstance(lista, list) else []

    def vp_prot_id(self):
        return str(self.vp().get("prot_id") or "p1")

    def vp_nombre_otro(self, o):
        jd = o.get("jugador") or {}
        return f"{jd.get('nombre', '')} {jd.get('apellido', '')}".strip() or tr("tu otro protagonista")

    def vp_cambio_motivo(self):
        """Por qué no se puede cambiar de protagonista ahora, o vacío."""
        if getattr(self, "en_servidor", False):
            return tr("En un servidor en línea juegas con un solo personaje, el que lleva el servidor: no se cambia de protagonista.")
        if self.sis.suenos_noche.sonando():
            return tr("Estás soñando: despierta antes de cambiar de protagonista.")
        if not self.vp_protas_activo():
            return tr("Los varios protagonistas están apagados en Opciones, Vida, reputación y consecuencias.")
        if self.mision:
            return tr("Termina o abandona antes la misión que tienes en curso.")
        if self.j.estrellas:
            return tr("Con la policía buscándote no puedes cambiar de vida así como así.")
        if self.j.veh is not None and abs(self.j.veh.vel) > 1:
            return tr("Detén el vehículo primero.")
        if self.mundo.tipo in ("recinto", "mar"):
            return tr("Aquí no: vuelve antes a tierra firme y a la calle.")
        return ""

    def vp_crear_motivo(self):
        if getattr(self, "en_servidor", False):
            return tr("En un servidor en línea juegas con un solo personaje, el que lleva el servidor: no se cambia de protagonista.")
        if 1 + len(self.vp_otros) >= AJ.entero("max_protagonistas"):
            return tr("Ya tienes {n} protagonistas: no caben más en esta partida.").format(n=AJ.entero("max_protagonistas"))
        return ""

    def vp_dueno_casa(self, l):
        """Si esa casa es de otro de tus protagonistas, su nombre; si no, vacío."""
        for o in self.vp_otros:
            if l.id in ((o.get("jugador") or {}).get("propiedades") or []):
                return self.vp_nombre_otro(o)
        return ""

    def vp_crear(self, ident, genero_elegido=None, ajustar=None):
        """Un protagonista nuevo en esta misma partida: con lo de su personaje, sin historia y con una casa libre si la hay.
        `ident` es el id de uno de la lista o, desde la 1.8.3, el diccionario de un personaje hecho a tu gusto con el creador
        del principio (vida.personaje_propio), igual que al empezar la partida. `ajustar` (1.8.9), si viene, se llama con el
        protagonista nuevo puesto como el de ahora, para ponerle su edad, su aspecto y su familia (historia_mas.llevar_vida)."""
        motivo = self.vp_crear_motivo()
        if motivo:
            return None, motivo
        from .entidades import Jugador
        from . import genero
        viejo = self.j
        nuevo = Jugador()
        try:
            self.j = nuevo
            self.aplicar_personaje({"id": ident, "genero": genero_elegido} if genero_elegido else ident)
            ocupadas = set(viejo.propiedades) | {pid for o in self.vp_otros for pid in ((o.get("jugador") or {}).get("propiedades") or [])}
            casa = next((self.lug(c) for c in AJ.lista("casas_iniciales") if self.lug(c) is not None and c not in ocupadas), None)
            nuevo.propiedades = [casa.id] if casa is not None else []
            sitio = casa or self.lugares.get("bar_gaviota") or next(iter(self.lugares.values()))
            m = self.mapas.get(sitio.mapa) or self.mundo
            nuevo.x, nuevo.y = m.punto_libre(sitio.x, sitio.y)
            nuevo.mapa = m.id
            nuevo.semilla = random.getrandbits(32) if hasattr(nuevo, "semilla") else 0
            ids = {self.vp_prot_id()} | {o["id"] for o in self.vp_otros}
            nid = next(f"p{k}" for k in range(2, 99) if f"p{k}" not in ids)
            nuevo.vida_prot = {"prot_id": nid}
            if ajustar is not None:
                ajustar()
            jd = nuevo.a_dict()
        finally:
            self.j = viejo
            genero.poner(viejo.genero)
        o = {"id": nid, "jugador": jd, "historia": {"completadas": [], "decisiones": {}, "fallos": {}, "saltadas": []}, "desde": self.dia}
        self.vp_otros.append(o)
        self.j.stats["protagonistas"] = len(self.vp_otros) + 1
        return o, tr("{n} ya vive en la ciudad{casa}. Desde el móvil, en Protagonistas, puedes cambiar a su vida cuando quieras.").format(
            n=self.vp_nombre_otro(o), casa=tr(", en {c}").format(c=casa.nombre) if casa is not None else tr(", sin casa todavía: dormirá en hoteles")) \
            + " " + tr("Esto no guarda tu partida: esta vida nueva queda en ella cuando la guardes; si sales sin guardar, no.")

    # ------------------------------------------------------------------ a tu gusto y quitar una vida (1.8.3)
    def vp_es_propio(self, o=None):
        """¿Es un personaje hecho por el jugador? o=None, el que llevas ahora."""
        from .vida import PROPIO
        pj = self.j.personaje if o is None else (o.get("jugador") or {}).get("personaje")
        return pj == PROPIO

    def vp_identidad(self, o=None):
        """Lo que el creador deja cambiar de un protagonista hecho a tu gusto: nombre, apellido, trato, voz y cómo se pronuncia."""
        if o is None:
            j = self.j
            return {"nombre": j.nombre, "apellido": j.apellido, "genero": j.genero, "voz": getattr(j, "voz", "dani"), "dicho": getattr(j, "nombre_dicho", "")}
        jd = o.get("jugador") or {}
        return {"nombre": str(jd.get("nombre") or ""), "apellido": str(jd.get("apellido") or ""), "genero": jd.get("genero") or "h",
                "voz": jd.get("voz") or "dani", "dicho": str(jd.get("nombre_dicho") or "")}

    def vp_editar(self, o, pj):
        """Cambia el nombre, el apellido, cómo se pronuncia y la voz de un protagonista propio (o=None, el que llevas). El trato,
        las habilidades y lo que tiene no cambian. Con el de ahora, se le vuelven a generar las voces que le nombran."""
        if getattr(self, "en_servidor", False):
            return False, tr("En un servidor en línea juegas con un solo personaje, el que lleva el servidor: no se cambia de protagonista.")
        if not self.vp_es_propio(o):
            return False, tr("Solo se cambian el nombre y la voz de un protagonista hecho a tu gusto.")
        from .vida import limpiar_nombre, MAX_NOMBRE
        nombre = limpiar_nombre(pj.get("nombre"))[:MAX_NOMBRE]
        if not nombre:
            return False, tr("Falta el nombre.")
        apellido = limpiar_nombre(pj.get("apellido"))[:MAX_NOMBRE]
        voz = pj.get("voz") if pj.get("voz") in ("dani", "alex", "sam", "cris") else "dani"
        dicho = limpiar_nombre(pj.get("dicho"))
        registro.ocultar(nombre)
        if apellido:
            registro.ocultar(apellido)
        if o is None:
            self.j.nombre, self.j.apellido, self.j.voz, self.j.nombre_dicho = nombre, apellido, voz, dicho
            from . import vozgen
            vozgen.al_jugar(self)                                 # las frases que le nombran, con su nombre nuevo
        else:
            o["jugador"].update(nombre=nombre, apellido=apellido, voz=voz, nombre_dicho=dicho)
            for q in [q for k, q in self._vp_npcs.items() if k == o["id"]]:
                q.nombre = self.vp_nombre_otro(o)
        self.j.stats["retoques_protagonista"] = self.j.stats.get("retoques_protagonista", 0) + 1
        return True, AJ.frase("frases_retoque_prot", n=f"{nombre} {apellido}".strip()) + " " + tr("No guarda tu partida: el cambio queda en ella cuando la guardes.")

    def vp_quitar_motivo(self, o):
        """Por qué no se puede quitar esa vida de la partida, o vacío. o=None, la que llevas ahora."""
        if getattr(self, "en_servidor", False):
            return tr("En un servidor en línea juegas con un solo personaje, el que lleva el servidor: no hay otras vidas que quitar.")
        if o is None:
            if self.vp_prot_id() == "p1":
                return tr("Es tu primer protagonista, el del principio de la partida: esa vida no se puede quitar nunca.")
            return tr("Es la vida que llevas ahora. Cambia antes a otro de tus protagonistas y quítala desde su ficha, en Protagonistas.")
        if o not in self.vp_otros:
            return tr("Ese protagonista ya no está en esta partida.")
        if o.get("id") == "p1":
            return tr("Es tu primer protagonista, el del principio de la partida: esa vida no se puede quitar nunca.")
        return ""

    def vp_perdidas(self, o):
        """Lo que se va con esa vida: {dinero, banco, propiedades: [nombres], vehiculos, misiones, deudas}."""
        jd = o.get("jugador") or {}
        props = [self.lug(c).nombre if self.lug(c) is not None else str(c) for c in (jd.get("propiedades") or [])]
        n = len([x for x in (o.get("mis_vehiculos") or []) if isinstance(x, dict)])
        n += sum(len(v) for v in (jd.get("garajes") or {}).values() if isinstance(v, list))
        n += 1 if isinstance(o.get("veh"), dict) and o["veh"].get("mio") else 0
        his = o.get("historia") or {}
        return {"dinero": int(_num(jd.get("dinero"), 0)), "banco": int(_num(jd.get("banco"), 0)), "propiedades": props, "vehiculos": n,
                "misiones": len(his.get("completadas") or []), "deudas": len(jd.get("creditos") or [])}

    def vp_perdidas_txt(self, o):
        """La confirmación clara de lo que se pierde al quitar una vida."""
        pe = self.vp_perdidas(o)
        n = self.vp_nombre_otro(o)
        partes = [tr("su dinero: {d} euros encima y {b} en el banco").format(d=pe["dinero"], b=pe["banco"])]
        if pe["propiedades"]:
            partes.append(tr("sus propiedades ({lista}), que vuelven a estar en venta y las puede comprar cualquiera de tus protagonistas").format(lista=", ".join(pe["propiedades"])))
        else:
            partes.append(tr("no tiene casas ni negocios"))
        partes.append(tr("sus vehículos propios, {v} entre la calle y sus garajes, que desaparecen con esa vida").format(v=pe["vehiculos"]) if pe["vehiculos"] else tr("no tiene vehículos propios"))
        partes.append(tr("su historia: {m} misiones hechas, sus decisiones y sus contactos").format(m=pe["misiones"]))
        if pe["deudas"]:
            partes.append(tr("y sus créditos e hipotecas, que se cancelan con ella"))
        return tr("Quitar a {n} de la partida es para siempre. Se pierden {lista}. No se puede deshacer, salvo cargando una partida guardada antes de quitarla. "
                  "Tus demás protagonistas no pierden nada y queda un hueco libre para empezar otra vida.").format(n=n, lista="; ".join(partes))

    def vp_quitar(self, o, guardar=False):
        """Quita de la partida una vida que no es la primera ni la que llevas. No guarda nada salvo con guardar=True (el
        jugador lo ha elegido): entonces se guarda ya sin ella en la ranura de la partida, y lo que había queda como copia
        anterior. Sus propiedades dejan de ser de nadie, y por eso vuelven a estar en venta."""
        motivo = self.vp_quitar_motivo(o)
        if motivo:
            return False, motivo
        n = self.vp_nombre_otro(o)
        self.vp_otros.remove(o)
        q = self._vp_npcs.pop(o["id"], None)
        if q is not None and q in self.personas:
            self.personas.remove(q)
        self._vp_vistos.discard(o["id"])
        self.j.stats["protagonistas"] = len(self.vp_otros) + 1
        self.j.stats["vidas_quitadas"] = self.j.stats.get("vidas_quitadas", 0) + 1
        self.son("cambio_protagonista", cat="interfaz", vol=0.5)
        texto = AJ.frase("frases_quitar_prot", n=n)
        if guardar:
            from . import menus_juego
            r, donde = self.vp_destino_guardado()
            if menus_juego.escribir_ranura(self, r):
                self.son("guardado", cat="interfaz")
                return True, texto + " " + tr("Tu partida se ha guardado ya sin esa vida en {donde}; lo que había queda como copia anterior y se recupera en Cargar partida.").format(donde=donde)
            return True, texto + " " + tr("No se pudo guardar la partida: guárdala tú cuando puedas.")
        return True, texto + " " + tr("No se ha guardado nada: si sales sin guardar, esa vida sigue en tu partida guardada.")

    # ------------------------------------------------------------------ el guardado y el cambio (1.8.3)
    def vp_ultimo_guardado(self):
        """(dónde, fecha) del último guardado de esta partida en su ranura, o None si aún no está guardada en ninguna."""
        from . import menus_juego as mj
        r = getattr(self, "ranura", None)
        if r not in mj.NUMERADAS:
            return None
        d = mj.leer_ranura(r)
        if not d or (d.get("id_partida") and d.get("id_partida") != getattr(self, "id_partida", None)):
            return None
        return tr("la ranura {r}").format(r=r), str(d.get("fecha") or "")

    def vp_guardado_txt(self):
        """Lo que se pierde si sales sin guardar: se dice al preguntar y al cambiar."""
        ul = self.vp_ultimo_guardado()
        if ul is None:
            return tr("Esta partida aún no está guardada en ninguna ranura: si sales sin guardar, se pierde entera, con todas sus vidas.")
        donde, fecha = ul
        return tr("Tu último guardado, en {donde}, es del {fecha}: lo que hayas hecho después, con cualquiera de tus vidas, se pierde si sales sin guardar.").format(
            donde=donde, fecha=fecha or tr("día sin fecha"))

    def vp_destino_guardado(self):
        """(ranura, nombre) donde iría el guardado de «Guardar y cambiar»: la de esta partida, o la primera libre."""
        from . import menus_juego as mj
        r = mj.ranura_para(self, "auto", callar=True)
        return r, (tr("la ranura {r}").format(r=r) if r in mj.NUMERADAS else mj.NOMBRE_RANURA.get(r, str(r)))

    def vp_cambiar_a(self, o, aqui=False, guardar=False):
        """Pasas a llevar a otro protagonista. Tu vida de ahora se queda tal cual dentro de la partida, donde estás, y él
        toma el relevo con su dinero, sus casas, sus vehículos y su historia. El reloj y el día siguen siendo los mismos.
        El cambio NO escribe nada en disco (1.8.3): solo con guardar=True, que el jugador ha confirmado, se guarda antes en
        la ranura de la partida, y lo que había queda como copia anterior. Se dice en voz qué se ha guardado y qué no."""
        motivo = self.vp_cambio_motivo()
        if motivo:
            return False, motivo
        if o not in self.vp_otros:
            return False, tr("Ese protagonista ya no está en esta partida.")
        app = self.app
        from . import menus_juego
        guardado = ""
        if guardar:
            r, donde = self.vp_destino_guardado()
            if not menus_juego.escribir_ranura(self, r):
                return False, tr("No se pudo guardar la partida: no se ha cambiado de protagonista.")
            guardado = tr("Antes del cambio, tu partida se ha guardado en {donde}; lo que había queda como copia anterior y se recupera en Cargar partida.").format(donde=donde)
        self.cr_fin_vida()                                       # la vida que dejas queda en la crónica, con su título (cronica.py)
        d = self.a_dict()
        d["id_partida"] = menus_juego.id_partida(self)
        ranura = getattr(self, "ranura", None)
        actual = {"id": self.vp_prot_id(), "jugador": d["jugador"], "historia": {k: d.get(k) for k in HISTORIA}, "desde": self.dia}
        for k in VEHICULOS:
            if k in d:
                actual[k] = d.pop(k)
        otros = [x for x in self.vp_otros if x is not o] + [actual]
        from . import foro_183c
        avisos = foro_183c.avisos_al_volver(o)                   # los barrios que le quitó tu otra banda mientras no estabas (1.8.3)
        jd = dict(o["jugador"])
        if aqui:                                                 # os habéis cruzado: aparece justo donde estabas
            x, y = self.pos()
            jd.update(x=x, y=y, mapa=self.mundo.id)
        jd.setdefault("vida_prot", {})
        if isinstance(jd["vida_prot"], dict):
            jd["vida_prot"]["prot_id"] = o["id"]
        dias = max(0, self.dia - int(_num(o.get("desde"), self.dia)))
        for k in ("hambre", "sed", "sueno", "suciedad"):            # ha seguido con su vida: comido, dormido y aseado
            if k in jd:
                jd[k] = min(_num(jd[k], 0), 30.0)
        d["jugador"] = jd
        his = o.get("historia") or {}
        d["completadas"] = list(his.get("completadas") or [])
        d["decisiones"] = dict(his.get("decisiones") or {})
        d["fallos"] = dict(his.get("fallos") or {})
        d["saltadas"] = list(his.get("saltadas") or [])
        for k in VEHICULOS:
            if o.get(k) is not None:
                d[k] = o[k]
        d["protagonistas"] = otros
        d["lugar"] = ""
        app.empezar_partida(d, avisar=False)                    # no se ha cargado nada del disco: sin «guardado» ni «Partida cargada»
        np_ = app.partida
        if np_ is None or np_ is self:
            return False, tr("No se ha podido cambiar de protagonista.")
        np_.ranura = ranura                                       # con guardar=True, ya es la ranura donde se acaba de guardar
        if guardar:
            np_.son("guardado", cat="interfaz")
        np_.son("cambio_protagonista", cat="interfaz")
        if AJ("horas_cambio"):
            np_.pasar_horas(AJ("horas_cambio"))
        nombre = f"{np_.j.nombre} {np_.j.apellido}".strip()
        texto = AJ.frase("frases_cambio", n=nombre) + (" " + AJ.frase("frases_mientras", n=np_.j.nombre) if dias else "") \
            + " " + tr("Estás en {donde}. Son las {hora}. Tienes {dinero} euros.").format(donde=np_.mundo.describir(np_.j.x, np_.j.y), hora=np_.hora_txt(), dinero=np_.j.dinero) \
            + (" " + avisos if avisos else "") \
            + " " + (guardado or tr("El cambio no ha guardado nada.") + " " + np_.vp_guardado_txt())
        np_.j.stats["cambios_protagonista"] = np_.j.stats.get("cambios_protagonista", 0) + 1
        np_.decir(texto, True)
        return True, texto

    def vp_donde_esta(self, o):
        """(lugar o None, x, y, mapa) de otro protagonista ahora: de día en sus sitios, de noche en su casa."""
        jd = o.get("jugador") or {}
        mapa = jd.get("mapa") or self.mundo.id
        h = int(self.reloj // 60) % 24
        casas = [self.lug(c) for c in (jd.get("propiedades") or []) if self.lug(c) is not None and self.lug(c).tipo == "casa"]
        if (h >= 22 or h < 8) and casas:
            l = casas[0]
            return l, l.x, l.y, l.mapa
        m = self.mapas.get(mapa)
        if m is None:
            return None, _num(jd.get("x"), 0), _num(jd.get("y"), 0), mapa
        tipos = ("bar", "taberna", "comida", "gimnasio", "tienda", "cine", "ropa", "plaza", "pizzeria", "farmacia")
        sitios = sorted([l for l in m.lugares.values() if l.tipo in tipos], key=lambda l: l.id)
        if not sitios or (h >= 22 or h < 8):
            return None, _num(jd.get("x"), 0), _num(jd.get("y"), 0), mapa
        rng = random.Random(f"{o.get('id')}:{self.dia}:{h // 3}")
        l = rng.choice(sitios)
        return l, l.x, l.y, mapa

    def _vp_cruces(self):
        """Los otros protagonistas aparecen en la calle cuando te acercas a donde están."""
        if not self.vp_protas_activo() or not self.vp_otros or getattr(self, "en_servidor", False) or self.j.veh is not None and abs(self.j.veh.vel) > 8:
            for q in list(self._vp_npcs.values()):
                if q in self.personas:
                    self.personas.remove(q)
            self._vp_npcs.clear()
            return
        from .entidades import Persona
        x, y = self.pos()
        for o in self.vp_otros:
            q = self._vp_npcs.get(o["id"])
            l, ox, oy, mapa = self.vp_donde_esta(o)
            if mapa != self.mundo.id:
                if q is not None and q in self.personas:
                    self.personas.remove(q)
                self._vp_npcs.pop(o["id"], None)
                continue
            if q is not None and (q not in self.personas or q.muerto):
                if q.muerto and q in self.personas:
                    self.personas.remove(q)
                self._vp_npcs.pop(o["id"], None)
                q = None
            if q is None:
                if math.hypot(ox - x, oy - y) > AJ("cruce_metros") * 1.5:
                    continue
                px, py = self.mundo.punto_libre(ox + random.uniform(-3, 3), oy + random.uniform(-3, 3))
                q = Persona("civil", px, py, self.vp_nombre_otro(o))
                q.tag, q.estado, q.prot = "protagonista", "quieto", o["id"]
                q.salud = 100.0
                self.personas.append(q)
                self._vp_npcs[o["id"]] = q
            d = q.dist(x, y)
            if d > AJ("cruce_metros") * 2.5:
                if q in self.personas:
                    self.personas.remove(q)
                self._vp_npcs.pop(o["id"], None)
                self._vp_vistos.discard(o["id"])
                continue
            if d < AJ("cruce_metros") and o["id"] not in self._vp_vistos:
                self._vp_vistos.add(o["id"])
                self.son("cambio_protagonista", xy=(q.x, q.y), vol=0.35)
                from . import mundo as M
                self.decir(AJ.frase("frases_cruce", n=self.vp_nombre_otro(o), donde=tr("a {metros}, {direccion}").format(metros=M.metros(d), direccion=self.direccion_txt(q.x, q.y))))

    def vp_otro_de(self, q):
        return next((o for o in self.vp_otros if o["id"] == getattr(q, "prot", None)), None)

    def vp_dar_dinero(self, o, euros):
        if euros <= 0 or not self.pagar(euros):
            return False
        jd = o["jugador"]
        jd["dinero"] = int(_num(jd.get("dinero"), 0)) + euros
        return True

    def vp_pedir_dinero(self, o):
        """Una vez al día, el otro te deja una parte de lo que lleva."""
        jd = o["jugador"]
        n = self.vp_nombre_otro(o)
        if o.get("pedido") == self.dia:
            return tr("{n}: Hoy ya te he dejado algo. Mañana hablamos.").format(n=n)
        euros = int(_num(jd.get("dinero"), 0) * AJ("pedir_pct") / 100.0)
        o["pedido"] = self.dia
        if euros < 10:
            return AJ.frase("frases_pide_dinero_no", n=n)
        jd["dinero"] = int(_num(jd.get("dinero"), 0)) - euros
        self.dar_dinero(euros)
        return AJ.frase("frases_pide_dinero_si", n=n, euros=euros)

    def vp_trabajo_resultado(self, o, tr_):
        """¿Sale bien un trabajo a dos? Depende de la habilidad de los dos."""
        hab = tr_.get("habilidad") or "conduccion"
        try:
            mio = self.nivel(hab)
        except Exception:
            mio = 0
        suyo_xp = _num(((o.get("jugador") or {}).get("hab") or {}).get(hab), 0)
        suyo = int(math.sqrt(max(0.0, suyo_xp) / 60.0))
        prob = _num(tr_.get("exito"), AJ("trabajo_exito")) + (mio + suyo) * AJ("trabajo_por_nivel")
        return random.random() * 100 < max(10, min(95, prob))

    # ------------------------------------------------------------------ cada fotograma y cada día
    def actualizar_vida_prot(self, dt):
        self._vp_t -= dt
        if self._vp_t > 0:
            return
        self._vp_t = 2.0
        self._vp_hechos()
        if self.vp_aspecto_activo() or self.vp_cuerpo_activo():
            self._vp_calle(2.0)
        self._vp_cruces()

    def dia_vida_prot(self):
        """Medianoche: el pelo, la barba y el vello crecen, las uñas se estropean, el cuerpo hace cuentas y la red suma seguidores."""
        d = self.vp()
        textos = []
        if self.vp_aspecto_activo():
            if self.vp_pelo_fase() == 2 and d.get("aviso_pelo") != d.get("pelo_dia"):
                d["aviso_pelo"] = d.get("pelo_dia")
                textos.append(AJ.frase("frases_pelo_crece"))
            if self.vp_puede_barba() and self.vp_barba_fase() == 2 and d.get("aviso_barba") != d.get("barba_dia"):
                d["aviso_barba"] = d.get("barba_dia")
                textos.append(AJ.frase("frases_barba_crece"))
            for t, clave in (("depilacion", "frases_vello_crece"), ("unas", "frases_unas_crecen")):      # lo mismo con la estética (1.8.3)
                dia = (d["cuidados"].get(t) or {}).get("dia")
                if self.vp_cuidado_descuidado(t) and d.get("aviso_" + t) != dia:
                    d["aviso_" + t] = dia
                    textos.append(AJ.frase(clave))
        cuerpo = self._vp_dia_cuerpo()
        if cuerpo:
            textos.append(cuerpo)
        if self.vp_red_activa():
            r = d["red"]
            r["seguidores"] = int(r["seguidores"]) + max(0, int(float(self.j.reputacion or 0) * AJ("seguidores_fama") / 5))
        if textos:
            self.decir(" ".join(textos))
