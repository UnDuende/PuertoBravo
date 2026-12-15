"""Esquema del editor para Marli, la curandera de Fuentefría (data/datos/marli.json; juego/marli.py, juego/marli_menus.py y
juego/marli_historia.py): los números y las frases, sus protecciones, lo que le interesa, lo que enseña, lo que dice de tu
vida y de tus sueños, los rumores y las escenas de «El secreto de los niños desaparecidos». Añade al paso de misión el campo
«Escena de la historia de Marli» y a lo que pide una misión de tu vida, «Poder jugar la historia de Marli»."""
from juego.i18n import tr
from juego import marli


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_AMISTAD = tr("La amistad")
_G_PRECIOS = tr("Las consultas")
_G_PROT = tr("Las protecciones")
_G_MONTE = tr("El monte y lo que enseña")
_G_VIDA = tr("Llamadas, rumores y la historia")
_PCT = tr("Por ciento, de 0 a 100.")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUM = {
    "amistad_conocer": (tr("Amistad al conocerla"), _G_AMISTAD, tr("De 0 a 100, como toda la amistad."), 0, 100),
    "amistad_visita": (tr("Amistad por visitarla, una vez al día"), _G_AMISTAD, "", 0, 100),
    "amistad_charla": (tr("Amistad por charlar, una vez al día"), _G_AMISTAD, "", 0, 100),
    "amistad_consulta": (tr("Amistad por una consulta de pago"), _G_AMISTAD, "", 0, 100),
    "amistad_regalo_max": (tr("Amistad como mucho por algo que le das"), _G_AMISTAD, tr("Cada ingrediente dice la suya; esto es el tope."), 0, 100),
    "coqueteo_amistad": (tr("Amistad para que le guste el coqueteo"), _G_AMISTAD, tr("Con menos, te frena."), 0, 100),
    "coqueteo_romance": (tr("Lo que sube el romance cada vez"), _G_AMISTAD, "", 0, 100),
    "romance_noche": (tr("Romance para quedarte una noche"), _G_AMISTAD, tr("Solo con el contenido para adultos."), 0, 100),
    "consulta_precio": (tr("Precio de que te lea"), _G_PRECIOS, tr("En euros."), 0, 100000),
    "interpretar_precio": (tr("Precio de interpretar un sueño"), _G_PRECIOS, "", 0, 100000),
    "consejo_precio": (tr("Precio de un consejo"), _G_PRECIOS, "", 0, 100000),
    "suaves_pct": (tr("Con protecciones suaves, qué parte del efecto queda"), _G_PROT, _PCT, 0, 100),
    "ultima_hora_salud": (tr("Salud con la que te deja la Protección de Última Hora"), _G_PROT, "", 1, 100),
    "vision_metros": (tr("Metros a los que la Visión Oculta descubre a alguien"), _G_PROT, "", 5, 300),
    "vision_cada": (tr("Segundos entre sonido y sonido de la Visión Oculta"), _G_PROT, "", 1, 60),
    "premonicion_metros": (tr("Metros a los que avisa la Premonición"), _G_PROT, "", 5, 300),
    "premonicion_cada": (tr("Segundos como poco entre dos avisos de la Premonición"), _G_PROT, "", 1, 600),
    "hierbas_minutos": (tr("Minutos que se tarda en buscar hierbas"), _G_MONTE, "", 1, 1440),
    "hierbas_hallazgos": (tr("Hierbas distintas como mucho en cada búsqueda"), _G_MONTE, "", 1, 20),
    "hierbas_raras_pct": (tr("Probabilidad como poco de hallar una hierba rara, sabiendo reconocerla"), _G_MONTE, _PCT, 0, 100),
    "aprender_minutos": (tr("Minutos que se tarda en aprender algo"), _G_MONTE, "", 1, 1440),
    "preparar_minutos": (tr("Minutos que se tarda en preparar algo"), _G_MONTE, "", 1, 1440),
    "llamada_noche_pct": (tr("Probabilidad de que te llame una noche"), _G_VIDA, _PCT, 0, 100),
    "cafe_dias": (tr("Días sin ir a verla para que te invite a café"), _G_VIDA, "", 1, 365),
    "cafe_animo": (tr("Ánimo por debajo del que te invita a café"), _G_VIDA, "", 0, 100),
    "rumor_calle_pct": (tr("Probabilidad al día de oír un rumor por la calle en Fuentefría"), _G_VIDA, _PCT, 0, 100),
    "historia_amistad": (tr("Amistad para que te pida ayuda con su historia"), _G_VIDA, "", 0, 100),
    "aniversario_dias": (tr("Días tras la historia hasta la llamada del aniversario"), _G_VIDA, "", 1, 3650),
    "reconoce_pct": (tr("Probabilidad al día de que te reconozca un niño rescatado"), _G_VIDA, _PCT, 0, 100),
    "amistad_final": (tr("Amistad que da acabar la historia"), _G_VIDA, "", 0, 100),
    "prestigio_final": (tr("Prestigio que da acabar la historia"), _G_VIDA, "", 0, 100),
    "muelle_dias": (tr("Días que se lee en El Muelle lo que publica la historia"), _G_VIDA, tr("Si la escena no dice los suyos."), 1, 365),
    "muelle_max": (tr("Publicaciones de la historia que se guardan como mucho"), _G_VIDA, "", 1, 100),
}
_HUECOS_VIDA = tr("{pareja}, {ex}, {hijo}, {decision} (lo último que decidiste en una historia) y {nombre}; [o|a] cambia con tu protagonista")
_FRASES = {
    "frases_primera": (tr("La primera vez que vas: se dicen todas, en orden"), ""), "frases_saludo": (tr("Al llegar"), ""),
    "frases_saludo_tormenta": (tr("Al llegar de noche con tormenta, antes de saludar"), ""), "frases_saludo_madrugada": (tr("Al llegar de madrugada"), ""),
    "frases_despedida": (tr("Al despedirte"), ""), "frases_charla": (tr("Al charlar: sus opiniones y sus secretos"), ""),
    "frases_sin_dinero": (tr("Sin dinero para una consulta o una protección"), "{euros}"), "frases_consulta_hecha": (tr("Si ya te ha hecho una consulta hoy"), ""),
    "frases_gratis": (tr("Tras la historia, en vez de cobrar"), ""), "frases_lectura_nada": (tr("Si no ve nada"), ""),
    "frases_sueno_sin": (tr("Sin sueños en tu diario"), ""), "frases_sueno_intro": (tr("Antes de interpretar un sueño"), "{sueno}"),
    "frases_proteccion_dada": (tr("Al darte una protección"), "{nombre}"), "frases_proteccion_fin": (tr("Al acabarse una protección"), "{nombre}"),
    "frases_espera": (tr("Si aún no puede repetirla"), "{nombre}, {dias}"), "frases_falta_amistad": (tr("Si aún no te tiene confianza"), ""),
    "frases_faltan_ingredientes": (tr("Si faltan ingredientes"), "{faltan}"), "frases_regalo_gusta": (tr("Al darle algo que no paga"), ""),
    "frases_regalo_paga": (tr("Al darle algo que paga"), "{euros}"), "frases_hierbas_nada": (tr("Sin hierbas al volver del monte"), ""),
    "frases_hierbas": (tr("Con hierbas al volver del monte"), "{lista}"), "frases_aprender": (tr("Al aprender algo"), "{nombre}"),
    "frases_preparar": (tr("Al preparar algo"), "{nombre}"), "frases_coqueteo_bien": (tr("Si le gusta el coqueteo"), ""),
    "frases_coqueteo_pronto": (tr("Si vas deprisa"), ""), "frases_noche": (tr("La noche en la cabaña, con un fundido"), ""),
    "frases_llamada_noche": (tr("Su llamada de noche"), ""), "frases_llamada_cafe": (tr("Su invitación a café"), ""),
    "frases_llamada_tu": (tr("Al llamarla tú"), ""), "frases_premonicion": (tr("El aviso de la Premonición"), ""),
    "frases_vision": (tr("La Visión Oculta descubre a alguien"), "{n}"), "frases_ultima_hora": (tr("La Protección de Última Hora te salva"), ""),
    "frases_boda": (tr("En tu boda"), ""), "frases_reconoce": (tr("Un niño rescatado te reconoce"), ""),
    "frases_aniversario": (tr("La llamada del aniversario"), ""), "frases_rumor_calle": (tr("Un rumor por la calle"), "{rumor}"),
    "frases_rumor_taberna": (tr("Un rumor en una taberna"), "{rumor}"), "frases_rumor_nada": (tr("Si ya has oído todos"), ""),
    "frases_aclara_cierto": (tr("Te aclara un rumor que es verdad"), "{aclaracion}"), "frases_aclara_falso": (tr("Te aclara un rumor que es mentira"), "{aclaracion}"),
    "frases_aclara_medias": (tr("Te aclara un rumor a medias"), "{aclaracion}"), "frases_amanecer": (tr("Lo raro de la madrugada en la cabaña"), ""),
    "frases_alojada": (tr("En El Muelle, mientras vive en tu casa"), ""), "frases_conocida_lejos": (tr("Lo que se dice de ella antes de conocerla"), ""),
    "frases_muelle": (tr("Al publicarse algo de la historia en El Muelle, si la escena no dice lo suyo"), ""),
    "frases_historia_sigue": (tr("Cuando acaba la espera entre dos misiones de la historia"), "{titulo}, {lugar}"),
}
_ENTEROS = ("muelle_dias", "muelle_max", "consulta_precio", "interpretar_precio", "consejo_precio", "hierbas_hallazgos", "cafe_dias", "aniversario_dias", "vision_metros", "premonicion_metros")


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in marli.AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUM[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS or float(serie).is_integer() else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in marli.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + tr("Huecos: ") + (huecos + ", " if huecos else "") + _HUECOS_VIDA + "."), grupo=tr("Frases")))
    return campos


_CUANDO = [("siempre", tr("Siempre")), ("pareja", tr("Tienes pareja")), ("sin_pareja", tr("No tienes pareja")), ("ex", tr("Tienes una expareja")),
           ("hijos", tr("Tienes hijos")), ("secuestro", tr("Alguien de los tuyos está secuestrado")), ("banda", tr("Tienes banda")),
           ("policia", tr("Eres policía")), ("buscado", tr("Te busca la policía")), ("enemigos", tr("Tienes rivales o una banda va a por ti")),
           ("decision", tr("Has tomado una decisión en alguna historia")), ("rico", tr("Tienes mucho dinero")), ("pobre", tr("Casi no tienes dinero")),
           ("animo_bajo", tr("Tienes el ánimo bajo")), ("fama_alta", tr("Mucha fama o mucho prestigio"))]
_CLASES_ING = [("hierba", tr("Una hierba del monte")), ("metal", tr("Un metal de la mina, en gramos")), ("piedra", tr("Una piedra de la mina")),
               ("antiguo", tr("Un objeto antiguo de la mochila"))]
_EFECTOS = [("animo", tr("Sube el ánimo")), ("salud", tr("Devuelve salud")), ("identificar", tr("Un saber: reconocer las plantas raras"))] + \
    [(k, tr("Pone la protección {k}").format(k=k)) for k in marli.PROTECCIONES]
_CLASES_ESCENA = [("aviso", tr("Aviso del contenido antes de empezar")), ("sueno", tr("Un sueño que queda en el diario")),
                  ("comentario", tr("Frases que dependen de tu vida")), ("turba", tr("La turba en la puerta")), ("grabacion", tr("Escuchar una grabación por capas")),
                  ("madrugada", tr("Esperar a una hora")), ("tiempo", tr("Pasan unas horas, y se cuenta qué pasa")),
                  ("muelle", tr("Se publica algo en El Muelle")), ("rescate", tr("El rescate, sala a sala y contra el reloj")), ("soborno", tr("La llamada del soborno")),
                  ("juicio", tr("El juicio, según las pruebas")), ("final", tr("Lo que te da al acabar"))]


def _es(*clases):
    return lambda d: d.get("clase") in clases


ESQUEMAS = {
    "ajuste_marli": {"titulo": tr("Marli, la curandera: números y frases"), "resumen": lambda d: tr("Una consulta, {n} euros").format(n=d.get("consulta_precio", 80)),
                     "campos": _campos_ajuste()},
    "ingrediente_receta_marli": {"titulo": tr("Lo que pide"), "resumen": lambda d: f"{d.get('id', '?')} x{d.get('cantidad', 1)}", "campos": [
        c("id", tr("Ingrediente"), req=True, ayuda=tr("El identificador de uno de «Marli: lo que le interesa».")),
        c("cantidad", tr("Cuánto"), "entero", tr("En gramos, si es un metal."), minimo=1, maximo=1000, defecto=1)]},
    "proteccion_marli": {"titulo": tr("Protección de Marli"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), "opcion", tr("Cada una hace lo suyo en el juego; aquí se cambian sus números y sus textos."), ops=[(k, k) for k in marli.PROTECCIONES], req=True),
        c("nombre", tr("Nombre"), req=True),
        c("desc", tr("Lo que hace, para la ayuda de F1"), "largo"),
        c("amistad", tr("Amistad que hace falta"), "entero", minimo=0, maximo=100, defecto=20),
        c("precio", tr("Precio en euros"), "entero", minimo=0, maximo=1000000, defecto=150),
        c("minutos", tr("Minutos que dura"), "entero", tr("Del juego. 1440 es un día."), minimo=1, maximo=100000, defecto=120),
        c("espera_dias", tr("Días hasta que la vuelve a dar"), "entero", minimo=0, maximo=365, defecto=2),
        c("efecto", tr("Efecto"), "decimal", tr("El velo: por cuánto se multiplica la distancia a la que te notan (0,6). El instinto: la probabilidad de que te acierten (0,75). "
                                               "Los caminos: la suerte (1,15). El guardián: las desgracias en casa (0,5). En las demás no cuenta."), minimo=0.05, maximo=5, defecto=1),
        c("sonido", tr("Sonido"), "ref", tr("Al dártela y, en la premonición y la visión, al avisar."), ref="sonido"),
        c("ingredientes", tr("Lo que pide"), "lista", sub="ingrediente_receta_marli")]},
    "ingrediente_marli": {"titulo": tr("Lo que le interesa a Marli"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('clase', '?')})", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice: «romero del monte», «un rubí».")),
        c("clase", tr("Qué es"), "opcion", ops=_CLASES_ING, req=True, defecto="hierba", recarga=True),
        c("ref", tr("De la mina o de la mochila, cuál"), ayuda=tr("El identificador del metal o la piedra de la joyería, o del objeto de valor de la mochila."),
          si=lambda d: d.get("clase") in ("metal", "piedra", "antiguo")),
        c("hallar", tr("Probabilidad de hallarla al buscar por el monte"), "decimal", _PCT, minimo=0, maximo=100, si=lambda d: d.get("clase") == "hierba"),
        c("raro", tr("Es rara: solo se ve sabiendo reconocer plantas"), "si_no", defecto=False, si=lambda d: d.get("clase") == "hierba"),
        c("amistad", tr("Amistad al dársela"), "entero", minimo=0, maximo=100, defecto=1),
        c("paga", tr("Lo que te paga, en euros"), "entero", tr("Cero: no lo paga, pero le gusta."), minimo=0, maximo=1000000, defecto=0)]},
    "receta_marli": {"titulo": tr("Lo que enseña Marli"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('clase', '?')})", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice: «un ungüento de árnica».")),
        c("clase", tr("Qué es"), "opcion", ops=[("pocion", tr("Una poción")), ("amuleto", tr("Un amuleto")), ("saber", tr("Un saber"))], req=True, defecto="pocion"),
        c("desc", tr("Lo que hace, para la ayuda de F1"), "largo"),
        c("amistad", tr("Amistad para que te lo enseñe"), "entero", minimo=0, maximo=100, defecto=20),
        c("solo_historia", tr("Solo tras acabar su historia"), "si_no", defecto=False),
        c("efecto", tr("Efecto"), "opcion", ops=_EFECTOS, req=True, defecto="animo"),
        c("valor", tr("Cuánto"), "entero", tr("El ánimo o la salud que da."), minimo=0, maximo=100),
        c("minutos", tr("Minutos de la protección"), "entero", tr("Si pone una protección."), minimo=0, maximo=100000),
        c("ingredientes", tr("Lo que pide"), "lista", sub="ingrediente_receta_marli")]},
    "lectura_marli": {"titulo": tr("Lo que Marli dice de tu vida"), "resumen": lambda d: f"{d.get('tipo', 'lectura')}: {d.get('cuando', 'siempre')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("tipo", tr("Cuándo lo dice"), "opcion", ops=[("lectura", tr("Al leerte")), ("consejo", tr("Al aconsejarte"))], req=True, defecto="lectura"),
        c("cuando", tr("Solo si"), "opcion", ops=_CUANDO, req=True, defecto="siempre"),
        c("frases", tr("Frases"), "textos", tr("Una por línea; dice una al azar. Huecos: ") + _HUECOS_VIDA + ".")]},
    "sueno_marli": {"titulo": tr("Lo que dice Marli de un sueño"), "resumen": lambda d: d.get("sueno") or d.get("tono", "?"), "campos": [
        c("id", tr("Identificador"), req=True),
        c("tono", tr("Para los sueños de este tono"), "opcion", ops=[("agradable", tr("Agradable")), ("pesadilla", tr("Pesadilla")), ("raro", tr("Sin lógica")), ("erotico", tr("Erótico"))]),
        c("sueno", tr("O solo para este sueño"), ayuda=tr("El identificador de un sueño; manda sobre el tono. El de su historia es mrl_ninos.")),
        c("frases", tr("Frases"), "textos", tr("Una por línea; dice una al azar."))]},
    "rumor_marli": {"titulo": tr("Rumor sobre Marli"), "resumen": lambda d: (d.get("texto") or "?")[:70], "campos": [
        c("id", tr("Identificador"), req=True),
        c("texto", tr("Lo que se dice"), "largo", req=True),
        c("verdad", tr("Si es verdad"), "opcion", ops=[("cierto", tr("Es verdad")), ("falso", tr("Es mentira")), ("a_medias", tr("A medias"))], req=True, defecto="a_medias"),
        c("aclaracion", tr("Lo que dice Marli al preguntarle"), "largo"),
        c("donde", tr("Dónde se oye"), "opcion", ops=[("todos", tr("En todas partes")), ("taberna", tr("En las tabernas")), ("calle", tr("Por la calle")), ("muelle", tr("En El Muelle"))], defecto="todos"),
        c("fase", tr("Cuándo"), "opcion", ops=[("siempre", tr("Siempre")), ("turba", tr("Tras la ropa en su puerta y antes del rescate")), ("despues", tr("Tras el rescate"))], defecto="siempre")]},
    "opcion_escena_marli": {"titulo": tr("Opción de una escena"), "resumen": lambda d: (d.get("texto") or "?")[:70], "campos": [
        c("texto", tr("Lo que eliges"), req=True), c("ayuda", tr("Explicación para F1"), "largo"),
        c("requiere", tr("Solo si"), "opcion", tr("En la turba."), ops=[("ninguno", tr("Siempre")), ("banda", tr("Tienes banda")), ("casa", tr("Tienes casa"))], defecto="ninguno"),
        c("minimo", tr("Cuántos de tu banda como poco"), "entero", minimo=0, maximo=1000),
        c("exito_pct", tr("Probabilidad de que salga bien"), "decimal", _PCT, minimo=0, maximo=100),
        c("bonus", tr("Qué la sube"), "opcion", ops=[("ninguno", tr("Nada")), ("prestigio", tr("Tu prestigio")), ("policia", tr("Ser policía")), ("fama", tr("Tu fama"))], defecto="ninguno"),
        c("dice_bien", tr("Si sale bien"), "largo"), c("dice_mal", tr("Si sale mal"), "largo"), c("dice", tr("Lo que pasa"), "largo"),
        c("prestigio", tr("Prestigio"), "entero", minimo=-100, maximo=100), c("fama", tr("Fama"), "entero", minimo=-100, maximo=100),
        c("amistad", tr("Amistad con Marli"), "entero", minimo=-100, maximo=100),
        c("aloja", tr("Marli se queda en tu casa"), "si_no", defecto=False),
        c("pruebas", tr("Pruebas para el juicio"), "entero", minimo=-20, maximo=20),
        c("dinero", tr("Dinero que te dan"), "entero", minimo=0, maximo=10000000),
        c("minutos", tr("Minutos que tarda, en el rescate"), "entero", minimo=0, maximo=600),
        c("salva", tr("Personas que salen contigo"), "entero", minimo=0, maximo=100),
        c("riesgo", tr("Probabilidad de hacer ruido"), "decimal", _PCT, minimo=0, maximo=100),
        c("esperan", tr("Personas que se quedan esperando a que vuelvas"), "entero", minimo=0, maximo=100),
        c("recoge", tr("Vuelves a por los que esperan"), "si_no", defecto=False),
        c("muelle_mal", tr("Si sale mal, lo que se publica al día siguiente en El Muelle"), "largo", tr("En la turba. Vacío: nada."))]},
    "reloj_marli": {"titulo": tr("El tiempo que pasa"), "resumen": lambda d: (tr("{n} horas").format(n=d["horas"]) if d.get("horas") else tr("hasta las {h}").format(h=d.get("hasta", "?"))), "campos": [
        c("horas", tr("Horas que pasan"), "decimal", tr("Pasan siempre. Si lo dejas en cero, cuenta «hasta las»."), minimo=0, maximo=72),
        c("hasta", tr("Hasta las"), "entero", tr("La hora a la que se llega, de 0 a 23."), minimo=0, maximo=23),
        c("desde", tr("Solo si son más de las"), "entero", tr("Con «hasta las», el reloj solo pasa si la hora de ahora está entre esta y aquella: "
                                                            "de las 7 hasta las 21 es «si aún es de día, hasta que anochezca». Vacío: siempre."), minimo=0, maximo=23),
        c("dormir", tr("Se pasa durmiendo"), "si_no", tr("Como al dormir: el hambre, la sed y el cansancio pasan como de noche."), defecto=False)]},
    "publicacion_marli": {"titulo": tr("Publicación en El Muelle"), "resumen": lambda d: (d.get("texto") or "?")[:70], "campos": [
        c("autor", tr("Quién lo publica"), ayuda=tr("Vacío: un vecino cualquiera, con un nombre al azar.")),
        c("texto", tr("Lo que publica"), "largo", req=True)]},
    "sala_marli": {"titulo": tr("Sala del rescate"), "resumen": lambda d: (d.get("texto") or "?")[:70], "campos": [
        c("texto", tr("Lo que encuentras"), "largo", req=True), c("sonido", tr("Sonido"), "ref", ref="sonido"),
        c("opciones", tr("Lo que puedes hacer"), "lista", sub="opcion_escena_marli")]},
    "variante_marli": {"titulo": tr("Variante de un comentario"), "resumen": lambda d: d.get("cuando", "siempre"), "campos": [
        c("cuando", tr("Solo si"), "opcion", ops=_CUANDO, req=True, defecto="siempre"),
        c("lineas", tr("Frases"), "lista", sub="linea", como_pares=("quien", "texto"))]},
    "pruebas_juicio_marli": {"titulo": tr("Lo que vale cada prueba en el juicio"), "campos": [
        c(k, e, "entero", minimo=-20, maximo=20) for k, e in (("grabacion", tr("Acertar con la grabación")), ("rescate_bien", tr("Un rescate casi completo")),
                                                              ("rescate_regular", tr("Un rescate a medias")), ("cuaderno", tr("Cada prueba del rescate")),
                                                              ("prensa", tr("Darlo a la prensa")), ("testigo", tr("La testigo, protegida")))]},
    "escena_marli": {"titulo": tr("Escena de la historia de Marli"), "resumen": lambda d: f"{d.get('id', '?')} ({d.get('clase', '?')})", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Un paso «dar» de una misión con «Escena de la historia de Marli» la abre.")),
        c("clase", tr("Clase"), "opcion", ops=_CLASES_ESCENA, req=True, defecto="comentario", recarga=True),
        c("reloj", tr("El tiempo que pasa antes"), "objeto", tr("Lo que cuenta la historia que pasa antes de esta escena: el reloj del juego lo pasa también, "
                                                              "según la opción «El reloj en la historia de Marli». Vacío: nada."), sub="reloj_marli"),
        c("clave", tr("Nombre de la decisión que deja"), ayuda=tr("Para que los pasos de después dependan de lo elegido (si_clave y si_opcion)."),
          si=_es("turba", "grabacion", "rescate", "soborno", "juicio")),
        c("texto", tr("Lo que se cuenta"), "largo", si=_es("aviso", "turba", "madrugada", "tiempo", "muelle", "rescate", "soborno", "juicio", "final")),
        c("frase_saltar", tr("Al dejar la historia para otro momento"), "largo", si=_es("aviso")),
        c("nombre", tr("Nombre del sueño"), si=_es("sueno")), c("tono", tr("Tono del sueño"), si=_es("sueno")),
        c("resumen", tr("Lo que queda en el diario de sueños"), "largo", si=_es("sueno")),
        c("pasos", tr("Pasos del sueño"), "lista", tr("Como los de los sueños al dormir."), sub="paso_sueno", si=_es("sueno")),
        c("despertar", tr("Hora de despertar"), "entero", tr("Mientras se sueña, el reloj pasa durmiendo hasta esta hora, de 0 a 23. Vacío: no pasa."),
          minimo=0, maximo=23, si=_es("sueno")),
        c("publicaciones", tr("Lo que se publica"), "lista", tr("Sale arriba del todo en El Muelle, en el móvil."), sub="publicacion_marli", si=_es("muelle")),
        c("variantes", tr("Variantes"), "lista", tr("Se dice la primera que se cumpla."), sub="variante_marli", si=_es("comentario")),
        c("sonido", tr("Sonido"), "ref", ref="sonido", si=_es("turba")),
        c("opciones", tr("Opciones"), "lista", sub="opcion_escena_marli", si=_es("turba", "soborno")),
        c("grabacion", tr("La grabación"), "objeto", tr("Como las de golpes_oficios.json: capas, eventos, pistas, pregunta y respuestas."), sub="grabacion_marli", si=_es("grabacion")),
        c("hora", tr("Hora"), "entero", minimo=0, maximo=23, si=_es("madrugada")),
        c("total", tr("Personas que hay dentro"), "entero", minimo=1, maximo=100, si=_es("rescate")),
        c("minutos", tr("Minutos hasta que amanece"), "entero", minimo=1, maximo=600, si=_es("rescate")),
        c("bien", tr("Salvados para un rescate casi completo"), "entero", minimo=0, maximo=100, si=_es("rescate")),
        c("regular", tr("Salvados para un rescate a medias"), "entero", minimo=0, maximo=100, si=_es("rescate")),
        c("salas", tr("Salas"), "lista", sub="sala_marli", si=_es("rescate")),
        c("frase_tiempo", tr("Al amanecer"), "largo", si=_es("rescate")), c("frase_ruido", tr("Al hacer ruido"), "largo", si=_es("rescate")),
        c("frase_fin", tr("Al salir"), "largo", tr("Huecos: {salvados}, {total}."), si=_es("rescate")),
        c("dinero", tr("Dinero del soborno"), "entero", minimo=0, maximo=10000000, si=_es("soborno")),
        c("pruebas", tr("Lo que vale cada prueba"), "objeto", sub="pruebas_juicio_marli", si=_es("juicio")),
        c("condena", tr("Pruebas para la condena"), "entero", minimo=0, maximo=100, si=_es("juicio")),
        c("parcial", tr("Pruebas para una condena a medias"), "entero", minimo=0, maximo=100, si=_es("juicio")),
        c("frase_condena", tr("Si se le condena"), "largo", si=_es("juicio")), c("frase_parcial", tr("Si se condena a medias"), "largo", si=_es("juicio")),
        c("frase_absuelto", tr("Si sale absuelto"), "largo", si=_es("juicio")),
        c("receta", tr("Lo que te enseña"), ayuda=tr("El identificador de una de «Lo que enseña Marli»."), si=_es("final")),
        c("dias", tr("Días"), "entero", tr("En el final, los que pasan desde la madrugada del rescate hasta la llamada del aniversario. En lo que se publica "
                                           "en El Muelle, los que se lee; vacío, los de los números de Marli."), minimo=1, maximo=3650, si=_es("final", "muelle"))]},
    "grabacion_marli": {"titulo": tr("La grabación"), "campos": [
        c("id", tr("Identificador"), req=True), c("titulo", tr("Título"), req=True),
        c("oficios", tr("Oficios"), "textos", tr("Déjalo vacío: es de la historia.")),
        c("duracion", tr("Segundos"), "entero", minimo=5, maximo=600, defecto=24), c("fondo", tr("Fondo"), "ref", ref="sonido"),
        c("eventos", tr("Lo que suena"), "lista", sub="evento_grabacion_marli"),
        c("pregunta", tr("La pregunta"), "largo"), c("respuestas", tr("Respuestas"), "textos", tr("Una por línea.")),
        c("correcta", tr("Número de la respuesta buena"), "entero", minimo=1, maximo=10, defecto=1)]},
    "evento_grabacion_marli": {"titulo": tr("Lo que suena en la grabación"), "resumen": lambda d: f"{d.get('t', '?')} s: {d.get('capa', '?')}", "campos": [
        c("t", tr("Segundo"), "decimal", minimo=0, maximo=600), c("capa", tr("Capa"), "opcion", ops=[(k, k) for k in ("voces", "motor", "pasos", "fondo")], req=True),
        c("sonido", tr("Sonido"), "ref", ref="sonido"), c("frase", tr("Lo que se dice")), c("baja", tr("En voz baja"), "si_no", defecto=False),
        c("pan", tr("Lado"), "decimal", tr("De -1, izquierda, a 1, derecha."), minimo=-1, maximo=1), c("pista", tr("La pista que se anota"))]},
}
SECCIONES = [("ajuste_marli", tr("Marli, la curandera: números y frases"), "ajuste_marli"),
             ("marli_protecciones", tr("Marli: sus protecciones"), "proteccion_marli"),
             ("marli_ingredientes", tr("Marli: lo que le interesa"), "ingrediente_marli"),
             ("marli_recetas", tr("Marli: lo que enseña"), "receta_marli"),
             ("marli_lecturas", tr("Marli: lo que dice de tu vida"), "lectura_marli"),
             ("marli_suenos", tr("Marli: lo que dice de tus sueños"), "sueno_marli"),
             ("marli_rumores", tr("Marli: los rumores"), "rumor_marli"),
             ("marli_escenas", tr("Marli: las escenas de su historia"), "escena_marli")]

_CAMPO_PASO = c("marli", tr("Escena de la historia de Marli"), ayuda=tr("En un paso de dar: el identificador de una de «Marli: las escenas de su historia». La misión espera a que acabe."),
                si=lambda d: d.get("tipo") == "dar")
_CAMPO_VIDA = c("marli_historia", tr("Poder jugar la historia de Marli"), "entero",
                tr("Uno: haber conocido a Marli, tenerle algo de confianza y la opción «Historias con temas delicados» encendida."), minimo=0, maximo=1)
_CAMPO_ESPERA = c("marli_dias", tr("Días de espera desde la misión anterior de la historia de Marli"), "entero",
                  tr("Cuando la historia cuenta que pasan días, la misión espera esos días desde la última que acabaste. Con la opción «El reloj en "
                     "la historia de Marli» en no, no se espera."), minimo=0, maximo=365)


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    paso = esquemas.get("paso")
    if paso is not None and not any(x["k"] == "marli" for x in paso["campos"]):
        paso["campos"].append(dict(_CAMPO_PASO))
    vida = esquemas.get("requisitos_vida")
    for campo in (_CAMPO_VIDA, _CAMPO_ESPERA):
        if vida is not None and not any(x["k"] == campo["k"] for x in vida["campos"]):
            vida["campos"].append(dict(campo))
    pos = next((k for k, x in enumerate(secciones) if x[0] == "ajuste_tiempo_real"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES

