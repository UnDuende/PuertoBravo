"""Esquema del editor para el trabajo en la funeraria (issue 168), en data/datos/evolucion.json: el coche fúnebre
(juego/coche_funebre.py), el sepulturero y sus tareas (sepulturero.py), el taller de ataúdes con sus maderas, sus pasos y
sus piezas (carpinteria_ataudes.py) y tu propia funeraria (funeraria_propia.py)."""
from juego.i18n import tr
from juego import coche_funebre, sepulturero, carpinteria_ataudes, funeraria_propia


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("Por ciento, de 0 a 100.")
_SEG = tr("Segundos de juego.")
_FRASES = tr("Una por línea; se dice una al azar.")

_MODULOS = {"coche_funebre": coche_funebre, "sepulturero": sepulturero, "carpinteria": carpinteria_ataudes, "funeraria_propia": funeraria_propia}
_TITULOS = {"coche_funebre": tr("El coche fúnebre: paga, calma, plazos, rutas y sucesos"),
            "sepulturero": tr("El sepulturero: paga, turnos y frases"),
            "carpinteria": tr("El taller de ataúdes: tiempos, notas, paga y tu propio taller"),
            "funeraria_propia": tr("Tu propia funeraria: familias, almacén, flores y el lado turbio")}

# (etiqueta, ayuda, mínimo, máximo) de cada número
_NUMEROS = {
    "coche_funebre": {
        "paga": (tr("Paga de un entierro en la ciudad"), "", 0, 100000), "paga_region": (tr("Paga de un entierro en otro pueblo de la comarca"), "", 0, 100000),
        "region_pct": (tr("Probabilidad de que el entierro sea en otro pueblo"), _PCT, 0, 100),
        "vel_calma": (tr("Velocidad tranquila: por encima, la calma baja"), tr("En las unidades de velocidad del juego."), 1, 100),
        "vel_lluvia": (tr("Velocidad tranquila con lluvia"), "", 1, 100), "radio": (tr("Metros a los que se cuenta que has llegado"), "", 5, 100),
        "plazo_base": (tr("Segundos de margen de cada tramo"), _SEG, 0, 3600), "plazo_metro": (tr("Segundos de plazo por cada metro del tramo"), "", 0, 10),
        "misa_seg": (tr("Segundos que dura el funeral en la iglesia"), _SEG, 0, 600), "casa_seg": (tr("Segundos parado ante la casa del difunto"), _SEG, 0, 600),
        "frenazo_resta": (tr("Calma que quita un frenazo"), "", 0, 100), "claxon_resta": (tr("Calma que quita el claxon"), "", 0, 100),
        "golpe_resta": (tr("Calma que quita un golpe"), "", 0, 100), "rapido_resta": (tr("Calma que quita cada segundo deprisa"), "", 0, 100),
        "aviso_seg": (tr("Segundos como poco entre dos quejas de la familia"), _SEG, 0, 120),
        "exigente_pct": (tr("Lo que pesa cada brusquedad con la opción exigente"), _PCT, 0, 500),
        "tranquilo_pct": (tr("Lo que pesa con la opción sin apurarte"), _PCT, 0, 500),
        "tarde_pct": (tr("Lo que se descuenta por llegar tarde"), _PCT, 0, 100), "calma_min_pct": (tr("Lo menos que se cobra, por mala que sea la calma"), _PCT, 0, 100),
        "irse_resta": (tr("Calma que quita irse antes de que acabe el funeral"), "", 0, 100),
        "atasco_pct": (tr("Probabilidad de un atasco"), _PCT, 0, 100), "obra_pct": (tr("Probabilidad de una calle cortada por obras"), _PCT, 0, 100),
        "casa_pct": (tr("Probabilidad de que pidan pasar por la casa del difunto"), _PCT, 0, 100),
        "atasco_seg": (tr("Segundos de más que dan por un atasco"), _SEG, 0, 600), "obra_seg": (tr("Segundos de más que dan por un desvío"), _SEG, 0, 600),
        "propina_casa": (tr("Propina por pasar por la casa"), "", 0, 10000), "cortejo_seg": (tr("Segundos entre dos veces que se oye el cortejo"), tr("Cero: no se oye."), 0, 600),
        "impecable": (tr("Calma a partir de la que la conducción es impecable"), "", 0, 100)},
    "sepulturero": {
        "paga_bien": (tr("Paga por cada tarea bien hecha"), "", 0, 100000), "regular_pct": (tr("Lo que se paga una tarea regular"), _PCT, 0, 100),
        "santos_pct": (tr("Lo que se paga de más en Todos los Santos"), _PCT, 0, 500), "noche_pct": (tr("Lo que se paga de más de noche"), _PCT, 0, 500),
        "entierro_pct": (tr("Probabilidad de que haya entierro en el turno de día"), _PCT, 0, 100),
        "tareas_dia": (tr("Tareas de cada día en el turno de día"), "", 0, 20), "tareas_santos": (tr("Tareas de más en Todos los Santos"), "", 0, 20),
        "tareas_noche": (tr("Tareas de la ronda de noche"), "", 1, 20), "horas_dia": (tr("Horas del turno de día"), "", 1, 24),
        "horas_noche": (tr("Horas del turno de noche"), "", 1, 24), "noche_desde": (tr("Hora desde la que hay turno de noche"), "", 0, 23),
        "noche_hasta": (tr("Hora hasta la que hay turno de noche"), "", 0, 23), "seg_paso": (tr("Segundos entre dos momentos del turno"), _SEG, 1, 60),
        "prestigio_bien": (tr("Prestigio por un turno bien hecho"), "", 0, 10)},
    "carpinteria": {
        "encargos_dia": (tr("Encargos de la funeraria cada día"), "", 0, 20), "min_paso": (tr("Minutos de cada paso bien hecho"), "", 0, 600),
        "min_mal_paso": (tr("Minutos que se pierden con un paso equivocado"), "", 0, 600), "min_herramienta": (tr("Minutos en coger una herramienta"), "", 0, 60),
        "nota_mal_paso": (tr("Nota que quita un paso equivocado"), "", 0, 100), "nota_herramienta": (tr("Nota que quita la herramienta equivocada"), "", 0, 100),
        "nota_madera": (tr("Nota que quita la madera equivocada"), "", 0, 100), "tarde_pct": (tr("Lo que se descuenta por pasarse del plazo"), _PCT, 0, 100),
        "buena_nota": (tr("Nota a partir de la que la pieza está bien hecha"), "", 0, 100),
        "taller_buenos": (tr("Piezas bien hechas para poder montar tu taller"), "", 0, 1000), "taller_precio": (tr("Lo que cuesta montar tu taller"), "", 0, 10000000),
        "comarca_pct": (tr("Lo que pagan las funerarias de la comarca, por ciento del precio de venta"), _PCT, 0, 500),
        "paga_min_pct": (tr("Lo menos que se cobra, por mal que salga"), _PCT, 0, 100), "prestigio_bien": (tr("Prestigio por un encargo bien hecho"), "", 0, 10)},
    "funeraria_propia": {
        "familias_min": (tr("Familias que vienen como poco cada día"), "", 0, 100), "familias_max": (tr("Y como mucho"), "", 0, 100),
        "por_empleado": (tr("Familias de más que se atienden por cada empleado"), "", 0, 20), "capacidad": (tr("Familias que se atienden sin empleados"), "", 0, 100),
        "flores_entierro": (tr("Ramos que gasta cada entierro"), "", 0, 50), "flores_precio": (tr("Lo que cuesta cada ramo al proveedor"), "", 0, 10000),
        "flores_venta": (tr("Lo que se cobra por cada ramo vendido"), "", 0, 10000), "flores_dia": (tr("Ramos que se venden cada día"), "", 0, 100),
        "flores_santos": (tr("Ramos que se venden en Todos los Santos"), "", 0, 1000), "sin_flores_pct": (tr("Lo que se cobra de un entierro sin flores"), _PCT, 0, 100),
        "atender_dia": (tr("Familias que puedes atender tú cada día"), "", 0, 20), "caro_pct": (tr("Lo que se cobra al ofrecer lo más caro"), _PCT, 100, 500),
        "amigo_pct": (tr("Lo que se cobra con un precio de amigo"), _PCT, 0, 100), "prestigio_bien": (tr("Prestigio por aconsejar bien"), "", 0, 10),
        "prestigio_caro": (tr("Prestigio que se pierde por ofrecer lo más caro"), "", 0, 10), "prestigio_amigo": (tr("Prestigio por un precio de amigo"), "", 0, 10),
        "rumor_pct": (tr("Probabilidad de oír que la policía hace preguntas"), _PCT, 0, 100),
        "turbio_pct": (tr("Probabilidad de que llegue un encargo turbio"), _PCT, 0, 100), "turbio_paga": (tr("Lo que paga en negro"), "", 0, 10000000),
        "turbio_sube": (tr("Lo que sabe la policía de más con cada encargo"), tr("De 0 a 100."), 0, 100),
        "investigacion_baja": (tr("Lo que se enfría cada día"), "", 0, 100), "investigacion_pct": (tr("Probabilidad de investigación cada noche, por cada punto que sabe la policía"), _PCT, 0, 100),
        "busqueda": (tr("Búsqueda de la policía que trae la investigación"), tr("Puntos de búsqueda: 1 es una estrella; 20, cinco."), 0, 40),
        "multa": (tr("Multa de la investigación"), "", 0, 10000000), "precinto_dias": (tr("Días que queda precintada"), "", 0, 60),
        "sospecha": (tr("Lo que se sabe de tu doble vida"), "", 0, 100), "callar_precio": (tr("Lo que cuesta que callen"), "", 0, 10000000),
        "callar_baja": (tr("Lo que baja lo que sabe la policía al pagar"), "", 0, 100)},
}
_LISTAS = {
    "difuntos": tr("Quién va en el coche fúnebre, uno por línea, con don o doña: don Julián Ferrer."),
    "recogidas": tr("Los lugares donde se recoge el ataúd, por su identificador, uno por línea. Las funerarias del mapa cuentan siempre."),
    "iglesias": tr("Las iglesias del funeral, por su identificador, una por línea. La de la misma localidad."),
    "cementerios": tr("Los cementerios, por su identificador, uno por línea."),
    "region": tr("Las iglesias de los pueblos de la comarca, con su camposanto, por su identificador, una por línea."),
    "familias": tr("Quién viene a organizar un entierro, una por línea, con su artículo y en minúscula."),
}


def _campos(seccion):
    aj = _MODULOS[seccion].AJ
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = _NUMEROS[seccion].get(k, (k, "", 0, 1000000))
        tipo = "entero" if float(serie).is_integer() else "decimal"
        campos.append(c(k, e, tipo, ayuda, minimo=minimo, maximo=maximo, defecto=int(serie) if tipo == "entero" else serie, grupo=tr("Números")))
    for k in aj._l:
        ayuda = _LISTAS.get(k) or (tr("Los sonidos del juego, uno por línea; suena uno al azar.") if k.startswith(("sonidos_", "bucles_")) else _FRASES)
        campos.append(c(k, k.replace("frases_", tr("Frases: ")).replace("_", " "), "textos", ayuda, grupo=tr("Listas y frases")))
    return campos


ESQUEMAS = {"ajuste_" + s: {"titulo": t, "resumen": (lambda d, t=t: t), "campos": _campos(s)} for s, t in _TITULOS.items()}
ESQUEMAS["tarea_cementerio"] = {"titulo": tr("Tarea del cementerio"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Cómo se llama el momento"), req=True, ayuda=tr("Lo dice el Tabulador: cavar la fosa.")),
    c("turno", tr("En qué turno sale"), "opcion", req=True, ops=[("entierro", tr("en un entierro, en orden")), ("dia", tr("de día, entre entierros")),
                                                               ("santos", tr("de más en Todos los Santos")), ("cierre", tr("al acabar el turno de día")),
                                                               ("noche", tr("en la ronda de noche"))]),
    c("orden", tr("Orden en el entierro o al cerrar"), "entero", minimo=0, maximo=100, defecto=0),
    c("suceso", tr("Es un suceso de noche"), "si_no", tr("Con el turno de noche tranquilo, no sale."), defecto=False),
    c("sonido", tr("Sonido"), "texto", tr("Uno de los sonidos del juego, o vacío.")),
    c("texto", tr("La situación y la pregunta"), "largo", req=True),
    c("opciones", tr("Lo que puedes hacer"), "lista", tr("Tres: una bien, una regular y una mal. El juego las desordena."), sub="opcion_oficio", req=True)]}
ESQUEMAS["madera_ataud"] = {"titulo": tr("Madera del taller"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Cómo es"), ayuda=tr("Lo dice la estantería: clara y blanda.")),
    c("coste", tr("Lo que cuesta, trabajando por tu cuenta"), "entero", minimo=0, maximo=1000000, defecto=60),
    c("kg", tr("Kilos de tablones de cada pieza"), "decimal",
      tr("Si el identificador es el de un árbol de tu parcela forestal (pino, roble) y tienes esos kilos de tablones, por tu cuenta los usas en "
         "lugar de pagar la madera. Un ataúd de pino lleva unos 35 kilos."), minimo=0, maximo=1000),
    c("calidad", tr("Lo que vale una pieza de esta madera"), "entero", _PCT, minimo=1, maximo=500, defecto=100),
    c("sonido", tr("Sonido al tocarla"), "texto", tr("Uno de los sonidos del juego."))]}
ESQUEMAS["paso_carpinteria"] = {"titulo": tr("Paso del taller"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Lo que haces"), req=True, ayuda=tr("Como se elige: cortar las tablas a medida.")),
    c("hecho", tr("Cómo se dice al acabarlo"), ayuda=tr("Las tablas, cortadas.")),
    c("herramienta", tr("Herramienta, su identificador"), req=True, ayuda=tr("El mismo en todos los pasos que la usan: sierra, lija...")),
    c("herramienta_nombre", tr("Cómo se dice la herramienta"), req=True, ayuda=tr("Con su artículo: la sierra.")),
    c("sonido", tr("Sonido de la herramienta"), "texto", tr("Suena en la estantería y al hacer el paso."))]}
ESQUEMAS["pieza_carpinteria"] = {"titulo": tr("Pieza del taller: ataúd o mueble"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Cómo es"), "largo"),
    c("mueble", tr("Es un mueble"), "si_no", tr("Solo se hace en tu propio taller, para vender."), defecto=False),
    c("encargo", tr("La funeraria la encarga"), "si_no", defecto=True),
    c("maderas", tr("Maderas que valen"), "textos", tr("Identificadores, uno por línea.")),
    c("pasos", tr("Pasos, en orden"), "textos", tr("Identificadores de los pasos, uno por línea."), req=True),
    c("plazo_horas", tr("Plazo del encargo, en horas"), "entero", minimo=1, maximo=72, defecto=6),
    c("paga", tr("Lo que paga la funeraria por el encargo"), "entero", minimo=0, maximo=1000000, defecto=100),
    c("venta", tr("Lo que se vende, por tu cuenta"), "entero", minimo=0, maximo=1000000, defecto=300),
    c("servicio", tr("Lo que cobra tu funeraria por un entierro con este ataúd"), "entero", tr("Cero: no es un ataúd."), minimo=0, maximo=1000000, defecto=0),
    c("proveedor", tr("Lo que cuesta al proveedor"), "entero", minimo=0, maximo=1000000, defecto=500)]}
SECCIONES = [("coche_funebre", _TITULOS["coche_funebre"], "ajuste_coche_funebre"),
             ("sepulturero", _TITULOS["sepulturero"], "ajuste_sepulturero"),
             ("tareas_cementerio", tr("El sepulturero: las tareas de cada turno"), "tarea_cementerio"),
             ("carpinteria", _TITULOS["carpinteria"], "ajuste_carpinteria"),
             ("maderas_ataud", tr("El taller de ataúdes: las maderas"), "madera_ataud"),
             ("pasos_carpinteria", tr("El taller de ataúdes: los pasos y sus herramientas"), "paso_carpinteria"),
             ("piezas_carpinteria", tr("El taller de ataúdes: los ataúdes y los muebles"), "pieza_carpinteria"),
             ("funeraria_propia", _TITULOS["funeraria_propia"], "ajuste_funeraria_propia")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "llamar_encargado"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
