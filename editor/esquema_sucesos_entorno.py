"""Esquema del editor para los sucesos según el entorno (sección ajuste_sucesos_entorno y entornos_suceso de vida.json;
juego/sucesos_entorno.py): los números y las frases, los entornos (la ciudad, los pueblos, el campo, las granjas, el mar...)
y lo que se añade a los sucesos callejeros (en qué entornos salen y las clases «animal» y «auxilio») y a las situaciones
de la calle (en qué entornos salen). También los números y las frases de pararse al volante cuando pasa algo cerca
(sección ajuste_sucesos_volante; juego/sucesos_volante.py)."""
from juego.i18n import tr
from juego import sucesos_entorno, sucesos_volante


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_M = tr("En metros.")
# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM = {
    "radio_lugar": (tr("Metros de un sitio a los que ya cuenta su entorno"), tr("Cerca de una granja, de un coto o de un sitio de naturaleza, el entorno es el suyo."), 0, 500),
    "radio_coger": (tr("Metros a los que coges un animal extraviado"), _M, 1, 30),
    "radio_entrega": (tr("Metros del sitio al que lo llevas para entregarlo"), _M, 2, 60),
    "radio_llegar": (tr("Metros a los que llegas al sitio de una llamada de auxilio en tierra"), _M, 2, 60),
    "radio_llegar_mar": (tr("Y en el mar"), tr("En metros. Con un barco hace falta más margen."), 5, 200),
    "animal_min": (tr("Lo más cerca que aparece un animal extraviado"), _M, 5, 200),
    "animal_max": (tr("Lo más lejos"), _M, 5, 300),
    "animal_vel": (tr("Metros por segundo que anda el animal suelto"), tr("Cero: no se mueve."), 0.05, 5),
    "son_cada": (tr("Segundos entre un sonido del suceso y el siguiente"), tr("El animal o lo que pasa en el sitio, para guiarte de oído."), 1, 60),
    "son_lejos": (tr("Metros hasta los que se oye"), _M, 0, 1000),
    "sigue_cada": (tr("Segundos entre un sonido del animal y el siguiente mientras lo llevas"), "", 1, 120),
    "variacion": (tr("Cuánto cambia el dinero de cada vez, por ciento"), tr("Arriba o abajo. Cero: siempre lo de los datos."), 0, 90),
    "pocos": (tr("Con pocos sucesos, la probabilidad de que salga uno que toca"), tr("De 0,05 a 1."), 0.05, 1),
    "muchos": (tr("Con muchos sucesos, cuánto antes llega el siguiente, veces"), tr("Más de 1: antes."), 1, 10),
}
_ENTEROS = ("radio_lugar", "radio_coger", "radio_entrega", "radio_llegar", "radio_llegar_mar", "animal_min", "animal_max", "son_lejos", "variacion")
_LISTAS = {
    "entornos_calle": (tr("Entornos de un suceso de la calle que no dice los suyos"), tr("Uno por línea, con el identificador del entorno: ciudad, pueblo, rural...")),
    "entornos_buenas": (tr("Entornos de una situación de la calle que no dice los suyos"), tr("Uno por línea.")),
    "entornos_animal": (tr("Entornos de un animal extraviado que no dice los suyos"), tr("Uno por línea.")),
    "entornos_auxilio": (tr("Entornos de una llamada de auxilio que no dice los suyos"), tr("Uno por línea.")),
    "tipos_dueno": (tr("Tipos de sitio donde puede vivir el dueño de un animal"), tr("Uno por línea: casa, negocio, proveedor... Se elige uno al azar de la localidad.")),
    "tipos_autoridades": (tr("Tipos de sitio de las autoridades del pueblo"), tr("Uno por línea: comisaria, ayuntamiento... Se va al más cercano.")),
    "tipos_puerto": (tr("Tipos de sitio donde se lleva a puerto"), tr("Uno por línea: muelle, embarcadero... Se va al más cercano.")),
    "tipos_hospital": (tr("Tipos de sitio donde se lleva a un herido"), tr("Uno por línea: hospital... Se va al más cercano.")),
    "duenos": (tr("Nombres de los dueños de los animales"), tr("Uno por línea, sin artículo delante: Remedios, la de la vaquería.")),
}
_FRASES = {
    "frases_coger": (tr("Coges al animal, si el suceso no dice lo suyo"), "{animal}"), "frases_bajate": (tr("Hay que bajarse del vehículo para cogerlo"), "{animal}"),
    "frases_dueno": (tr("Das con su dueño y vas a llevárselo"), "{dueno}, {lugar}"), "frases_llevar": (tr("Vas a llevarlo a un sitio"), "{lugar}"),
    "frases_sin_destino": (tr("No hay adónde llevarlo"), ""), "frases_escapa": (tr("Se te hace tarde y el animal se escapa"), "{animal}"),
    "frases_soltar": (tr("Lo dejas ir"), ""), "frases_sin_arma": (tr("Hace falta un arma de fuego"), ""),
    "frases_llegas": (tr("Llegas al sitio, si el suceso no dice lo suyo"), ""), "frases_cobras": (tr("Lo que cobras"), "{euros}"),
    "frases_servidor": (tr("Por qué no salen en un servidor"), ""),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in sucesos_entorno.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = k in _ENTEROS
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in sucesos_entorno.AJ._l:
        if k in _LISTAS:
            e, ayuda = _LISTAS[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ".") if huecos else ""), grupo=tr("Frases")))
    return campos


def _campos_volante():
    aj = sucesos_volante.AJ
    numeros = {
        "vel_despacio": (tr("Kilómetros por hora a los que aún se frena solo"), tr("Conduciendo tú, si vas a esta velocidad o menos cuando empieza un suceso cerca, el vehículo frena solo."), 1, 200),
        "frenada": (tr("Cómo de fuerte frena, en metros por segundo cada segundo"), tr("Con 6, a 40 kilómetros por hora se para en unos dos segundos."), 1, 30),
        "radar_alcance": (tr("Metros hasta los que el radar encuentra lo del suceso"), tr("Lo demás se ve en el radar más cerca."), 10, 1000),
    }
    frases = {
        "frases_piloto": tr("El piloto se para"), "frases_frenas": tr("Frenas tú solo"), "frases_objeto": tr("Hay algo que recoger: bájate"),
    }
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = numeros[k]
        campos.append(c(k, e, "entero", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie)))
    for k in aj._l:
        campos.append(c(k, frases[k], "textos", tr("Una por línea; se dice una al azar."), grupo=tr("Frases")))
    return campos


def _es_clase(*clases):
    return lambda d: d.get("clase", "objeto") in clases


LLEVAR = [("dueno", tr("A su dueño: a un sitio al azar de los tipos de dueño, con su nombre")), ("autoridades", tr("A las autoridades del pueblo: al sitio más cercano")),
          ("puerto", tr("A puerto: al muelle o al embarcadero más cercano")), ("hospital", tr("Al hospital más cercano"))]

ESQUEMAS = {
    "ajuste_sucesos_entorno": {"titulo": tr("Sucesos según el entorno: números y frases"), "campos": _campos()},
    "ajuste_sucesos_volante": {"titulo": tr("Pararse al volante cuando pasa algo cerca: números y frases"), "campos": _campos_volante()},
    "entorno_suceso": {"titulo": tr("Entorno de los sucesos"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Lo que se marca en «Entornos donde sale» de un suceso: ciudad, pueblo, rural, campo, granja, isla, mar...")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice en Opciones: la ciudad, los pueblos del campo, el mar abierto.")),
        c("lugares", tr("Sitios concretos que son de este entorno"), "refs", tr("Cerca de uno de ellos, el entorno es este. Lo más concreto: gana a todo lo demás."), ref="lugar"),
        c("naturaleza", tr("Entornos de naturaleza que son de este entorno"), "refs", tr("Un sitio cercano o un barrio con uno de estos entornos de naturaleza es de este entorno."),
          ref="entorno_naturaleza"),
        c("tipos_lugar", tr("Tipos de sitio que son de este entorno"), "textos", tr("Uno por línea: coto, pesca... Cerca de un sitio de estos tipos, el entorno es este.")),
        c("ambientes", tr("Ambientes de barrio que son de este entorno"), "textos", tr("Uno por línea, con el nombre del sonido de ambiente del barrio: amb_campo, amb_montana... "
          "Con tipos de localidad abajo, solo en esas.")),
        c("tipos_mapa", tr("Tipos de localidad que son de este entorno"), "textos", tr("Uno por línea: ciudad, pueblo, isla, mar. Lo menos concreto: vale si no encaja nada de lo de arriba."))]},
    "opcion_suceso": {"titulo": tr("Lo que puedes hacer"), "resumen": lambda d: d.get("texto", "")[:70], "campos": []},
}
SECCIONES = [("ajuste_sucesos_entorno", tr("Sucesos según el entorno: números y frases"), "ajuste_sucesos_entorno"),
             ("ajuste_sucesos_volante", tr("Pararse al volante cuando pasa algo cerca: números y frases"), "ajuste_sucesos_volante"),
             ("entornos_suceso", tr("Sucesos según el entorno: los entornos"), "entorno_suceso")]

CAMPOS_SUCESO = [
    c("entornos", tr("Entornos donde sale"), "refs", tr("La ciudad, los pueblos, el campo, las granjas, el mar... Sin marcar ninguno, los de su clase, que dicen los números y frases de los "
      "sucesos según el entorno."), ref="entorno_suceso"),
    c("animal", tr("El animal, con su artículo"), ayuda=tr("Como va en las frases: la vaca, las gallinas, el caballo."), si=_es_clase("animal")),
    c("sonido_animal", tr("Cómo suena el animal"), "ref", tr("Suena donde está, cada pocos segundos, para encontrarlo de oído; y a tu lado mientras lo llevas."), ref="sonido", si=_es_clase("animal")),
    c("al_coger", tr("Lo que se dice al cogerlo"), "largo", si=_es_clase("animal")),
    c("distancia", tr("A qué distancia pasa, de cuánto a cuánto"), "par", tr("En metros."), etiquetas=(tr("Lo más cerca"), tr("Lo más lejos")), si=_es_clase("auxilio")),
    c("zona", tr("Metros de duda sobre dónde es"), "entero", tr("Cero: el GPS lleva justo al sitio. Con más, lleva a la zona y hay que dar con él de oído."), minimo=0, maximo=500, si=_es_clase("auxilio")),
    c("sitio", tr("Cómo se llama el sitio en el GPS"), si=_es_clase("auxilio")),
    c("sonido_lugar", tr("Lo que suena en el sitio"), "ref", tr("Cada pocos segundos, para guiarte de oído: un silbato, el casco que cruje, un fuego."), ref="sonido", si=_es_clase("auxilio")),
    c("al_llegar", tr("Lo que se dice al llegar"), "largo", si=_es_clase("auxilio")),
    c("pregunta", tr("La pregunta del menú de lo que puedes hacer"), si=_es_clase("animal", "auxilio")),
    c("opciones", tr("Lo que puedes hacer"), "lista", tr("Seguir tu camino está siempre. En una llamada de auxilio sin opciones, se resuelve sola al llegar."), sub="opcion_suceso",
      si=_es_clase("animal", "auxilio")),
    c("a_puerto", tr("Sin opciones: hay que llevarlos a puerto para acabar"), "si_no", tr("El premio se cobra al llegar al muelle más cercano."), si=lambda d: d.get("clase") == "auxilio" and not d.get("opciones")),
    c("prestigio", tr("Sin opciones: prestigio que da"), "decimal", minimo=-100, maximo=100, si=lambda d: d.get("clase") == "auxilio" and not d.get("opciones")),
]
CAMPOS_OPCION = [
    c("llevar", tr("Adónde hay que llevarlo para acabar"), "opcion", tr("Vacío: se resuelve al momento. Con un sitio, el GPS te guía y lo de abajo pasa al llegar. "
      "En la frase, {dueno} es el dueño y {lugar}, el sitio."), ops=[("", tr("A ningún sitio"))] + LLEVAR, grupo=tr("Requisitos")),
    c("pide_arma", tr("Hace falta un arma de fuego"), "si_no", grupo=tr("Requisitos")),
    c("sonido", tr("Sonido al elegirla"), "ref", tr("Suena en el sitio del suceso."), ref="sonido", grupo=tr("Requisitos")),
]
CAMPO_BUENA = c("entornos", tr("Entornos donde sale"), "refs", tr("Sin marcar ninguno, los de las situaciones de la calle, que dicen los números y frases de los sucesos según el entorno."),
                ref="entorno_suceso")


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    esquemas["opcion_suceso"]["campos"] = [dict(cp) for cp in esquemas["opcion_buena"]["campos"]] + [dict(cp) for cp in CAMPOS_OPCION]
    suceso = esquemas["suceso"]["campos"]
    for cp in suceso:
        if cp["k"] == "clase" and not any(v == "animal" for v, _ in cp["ops"]):
            cp["ops"] = list(cp["ops"]) + [("animal", tr("Un animal extraviado: se coge a pie y se decide qué hacer con él")),
                                           ("auxilio", tr("Una llamada de auxilio: se va al sitio y se decide qué hacer, en el campo o en el mar"))]
            cp["ayuda"] = tr("El juego sabe llevar estas seis. Al cambiarla aparecen sus campos.")
        elif cp["k"] in ("gracias", "premio"):
            viejo = cp.get("si")
            cp["si"] = (lambda d, viejo=viejo: d.get("clase") == "auxilio" or viejo is None or viejo(d))
    pos = next((k for k, cp in enumerate(suceso) if cp["k"] == "violento"), 2) + 1
    suceso[pos:pos] = [dict(CAMPOS_SUCESO[0])]
    fin = next((k for k, cp in enumerate(suceso) if cp["k"] == "pierdes"), len(suceso))
    suceso[fin:fin] = [dict(cp) for cp in CAMPOS_SUCESO[1:]]
    buena = esquemas["buena_accion"]["campos"]
    buena.insert(next((k for k, cp in enumerate(buena) if cp["k"] == "texto"), 1), dict(CAMPO_BUENA))
    claves = [x[0] for x in secciones]                           # junto a los sucesos callejeros, detrás de su gas pimienta
    pos = claves.index("defensa") + 1 if "defensa" in claves else claves.index("sucesos") + 1 if "sucesos" in claves else len(secciones)
    secciones[pos:pos] = SECCIONES
