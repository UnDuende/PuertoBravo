"""Esquema del editor para las criptas del cementerio (criptas.py y criptas_museo.py; museos.json): los números y las frases,
cada cripta con lo que cuesta bajar, sus riesgos y las piezas que pueden salir (objetos de la mochila), sus salas y sus
trampas; y lo del museo: el permiso y el taller, los materiales de cada pieza y las colecciones."""
from juego.i18n import tr
from juego import criptas, criptas_museo


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "dano_min": (tr("Daño mínimo de un derrumbe"), tr("Puntos de salud."), 0, 200),
    "dano_max": (tr("Daño máximo de un derrumbe"), tr("Puntos de salud."), 0, 200),
    "despacio_horas": (tr("Horas de más si avanzas despacio"), "", 0, 24),
    "despacio_derrumbe": (tr("Lo que queda de la probabilidad de derrumbe si avanzas despacio"), tr("0,5 la deja en la mitad."), 0, 1),
    "noche_vigilante": (tr("Lo que queda de la probabilidad de que te pille el vigilante de noche"), tr("Con el cementerio cerrado hay menos vigilancia."), 0, 1),
    "delito_puntos": (tr("Puntos de búsqueda del expolio de tumbas"), "", 0.1, 50),
    "prestigio_pillado": (tr("Prestigio que pierdes si te pillan"), "", 0, 100),
    "venta_pillado_pct": (tr("Probabilidad de que el prestamista hable al venderle una pieza, por ciento"), "", 0, 100),
    "donar_prestigio": (tr("Prestigio que ganas por cada pieza entregada al museo"), "", 0, 100),
    "donar_fama": (tr("Fama que gana el museo por cada pieza"), "", 0, 100),
    "seg_paso": (tr("Segundos entre los momentos de la bajada"), "", 1, 30),
    "piezas_max": (tr("Piezas que se sacan como mucho en una bajada"), "", 1, 20),
    "sala_horas": (tr("Horas de más por cada sala después de la primera"), "", 0, 24),
    "salud_minima": (tr("Salud con la que ya no se baja ni se sigue"), tr("Puntos de salud: con esa o menos, no se baja, y si te quedas así abajo, subes."), 0, 100),
    "atajo_vigilante": (tr("Lo que queda de la probabilidad de que te pille el vigilante si sales por un atajo"), tr("0,5 la deja en la mitad."), 0, 1),
    "perro_hallazgo": (tr("Lo que suma tu perro a la probabilidad de encontrar algo, por ciento"), "", 0, 100),
    "banda_vigilante": (tr("Lo que queda de la probabilidad de que te pille el vigilante si vas con uno de tu banda"), tr("0,5 la deja en la mitad."), 0, 1),
    "banda_dano": (tr("Lo que queda del daño de un derrumbe si vas con uno de tu banda"), tr("0,5 lo deja en la mitad. Además, no pierdes lo hallado."), 0, 1),
}
_FRASES = {
    "frases_hoy": (tr("Ya has bajado hoy"), ""),
    "frases_bajada": (tr("La bajada"), ""),
    "frases_oscuridad": (tr("Abajo, a oscuras"), ""),
    "frases_como": (tr("La pregunta de cómo avanzas"), ""),
    "frases_despacio": (tr("Avanzar despacio"), ""),
    "frases_deprisa": (tr("Ir deprisa"), ""),
    "frases_hallazgo": (tr("Encontrar una pieza"), "{pieza}"),
    "frases_mochila_llena": (tr("La pieza no cabe en la mochila"), "{pieza}"),
    "frases_vacio": (tr("No encontrar nada"), ""),
    "frases_derrumbe": (tr("Un derrumbe"), "{dano}"),
    "frases_salida": (tr("La salida"), ""),
    "frases_vigilante": (tr("Te pilla el vigilante"), "{piezas}"),
    "frases_perista": (tr("El prestamista habla"), ""),
    "frases_sin_salud": (tr("Tienes demasiado poca salud para bajar"), ""),
    "frases_bajada_permiso": (tr("La bajada, con permiso"), ""),
    "frases_con_perro": (tr("Bajas con tu perro"), "{nombre}"),
    "frases_con_banda": (tr("Bajas con uno de tu banda"), "{nombre}"),
    "frases_atajo": (tr("Descubres un atajo"), "{atajo}"),
    "frases_lado": (tr("Decir por qué lado suena la trampa"), "{lado}"),
    "frases_lado_losas": (tr("Decir qué losa suena firme"), "{lado}"),
    "frases_perro_avisa": (tr("Tu perro dice por dónde se pasa"), tr("{nombre} y {lado}")),
    "frases_sin_fuerzas": (tr("Te quedas sin salud abajo"), ""),
    "frases_derrumbe_banda": (tr("Un derrumbe, con uno de tu banda"), tr("{nombre} y {dano}")),
    "frases_hallazgo_permiso": (tr("Encontrar una pieza, con permiso"), "{pieza}"),
    "frases_bastante": (tr("Llevas todo lo que se puede sacar en una bajada"), ""),
    "frases_decidir": (tr("La pregunta de seguir o subir"), ""),
    "frases_sigues": (tr("Sigues más adentro"), ""),
    "frases_sales_atajo": (tr("Sales por el atajo"), "{atajo}"),
    "frases_fin_permiso": (tr("Lo último que se dice, con permiso y con piezas"), "{pieza}"),
    "frases_fin": (tr("Lo último que se dice, con una pieza"), "{pieza}"),
    "frases_fin_nada": (tr("Lo último que se dice, sin nada"), ""),
}
_SONIDOS = {
    "bucles": (tr("Sonidos de fondo abajo"), tr("Uno por línea: el nombre del sonido, que suena en bucle mientras dura la bajada.")),
    "sonidos": (tr("Sonidos de la oscuridad"), tr("Uno por línea: se elige uno al azar al llegar abajo.")),
}


_NUM_MUSEO = {
    "permiso_precio": (tr("Lo que cuesta el permiso de excavación"), tr("En euros."), 0, 100000),
    "permiso_dias": (tr("Días que vale el permiso"), tr("Contando el día en que se pide."), 1, 365),
    "permiso_veto_dias": (tr("Días sin poder pedirlo después de que te pillen expoliando"), tr("Con cero, se puede siempre."), 0, 365),
    "recompensa_pct": (tr("Recompensa por una pieza sacada con permiso y sin restaurar, por ciento de su valor"), "", 0, 100),
    "recompensa_restaurada_pct": (tr("Recompensa por una pieza restaurada, por ciento de su valor"), "", 0, 100),
    "recompensa_estropeada_pct": (tr("Recompensa por una pieza estropeada, por ciento de su valor"), "", 0, 100),
    "restaurada_prestigio": (tr("Prestigio de más por cada pieza restaurada"), "", 0, 100),
    "restaurar_precio": (tr("Lo que cuesta el material para restaurar una pieza"), tr("En euros."), 0, 100000),
    "restaurar_horas": (tr("Horas que lleva restaurar una pieza"), "", 0, 24),
    "encargo_por": (tr("Por cuánto se multiplica el precio si la restauran por encargo"), "", 1, 100),
    "pasadas_max": (tr("Pasadas que puede necesitar una pieza, como mucho"), tr("Cada una necesita entre dos y esas."), 2, 10),
    "seg_paso": (tr("Segundos entre los momentos del taller"), "", 1, 30),
}
_FRASES_MUSEO = {
    "frases_permiso": (tr("Te dan el permiso"), "{dias}"),
    "frases_permiso_veto": (tr("No te dan el permiso"), "{dias}"),
    "frases_permiso_fin": (tr("El permiso ha caducado"), ""),
    "frases_taller": (tr("Te sientas a restaurar"), "{pieza}"),
    "frases_con_que": (tr("La pregunta de con qué la limpias"), ""),
    "frases_explica": (tr("Cómo se sabe cuándo parar"), ""),
    "frases_mal_util": (tr("La limpias con lo que no es"), ""),
    "frases_sucia": (tr("Sigue sucia, si se dice con palabras"), ""),
    "frases_limpia": (tr("Ya está limpia, si se dice con palabras"), ""),
    "frases_sigues": (tr("La pregunta de otra pasada o parar"), ""),
    "frases_a_medias": (tr("Paras antes de tiempo"), ""),
    "frases_estropeada": (tr("Te pasas y se estropea"), ""),
    "frases_restaurada": (tr("Queda restaurada"), "{pieza}"),
    "frases_encargo": (tr("La restauran por encargo"), "{pieza}"),
    "frases_entregar": (tr("Entregar piezas al museo"), "{piezas}"),
    "frases_recompensa": (tr("La recompensa por lo sacado con permiso"), "{euros}"),
    "frases_coleccion": (tr("Completas una colección"), "{coleccion}"),
    "frases_coleccion_premio": (tr("El premio de la colección"), "{euros}"),
    "frases_coleccion_sin_premio": (tr("Colección completa, pero sin premio"), ""),
}
_PRIMERO = tr("Uno por línea, por orden: suena el primero que exista en el juego o en tu mod.")
_SONIDOS_MUSEO = {
    "sonidos_frotar": (tr("Cómo suena frotar una pieza"), _PRIMERO),
    "sonidos_estropeada": (tr("Cómo suena una pieza que se estropea"), _PRIMERO),
}


def _campos(aj, numeros, frases, sonidos):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = numeros[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in aj._l:
        if k in sonidos:
            e, ayuda = sonidos[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Números")))
            continue
        e, huecos = frases[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_criptas": {"titulo": tr("Las criptas: números y frases"), "campos": _campos(criptas.AJ, _NUM, _FRASES, _SONIDOS)},
    "sitio_cripta": {"titulo": tr("Cripta"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo, como va en mitad de una frase: la cripta de la capilla vieja.")),
        c("coste", tr("Lo que cuestan los útiles"), "entero", tr("En euros: la linterna, la palanca, las pilas."), minimo=0, maximo=100000, defecto=20),
        c("horas", tr("Horas que lleva bajar"), "decimal", "", minimo=0.25, maximo=24, defecto=2),
        c("derrumbe_pct", tr("Probabilidad de que ceda el techo, por ciento"), "decimal", "", minimo=0, maximo=100, defecto=15),
        c("hallazgo_pct", tr("Probabilidad de encontrar algo, por ciento"), "decimal", "", minimo=0, maximo=100, defecto=50),
        c("vigilante_pct", tr("Probabilidad de que te pille el vigilante al salir, por ciento"), "decimal", tr("De día; de noche, menos."), minimo=0, maximo=100, defecto=20),
        c("piezas", tr("Piezas que pueden salir"), "textos", tr("Una por línea: el identificador de un objeto de la mochila (objetos de valor), como lucerna_bronce.")),
    ]},
    "sala_cripta": {"titulo": tr("Sala de una cripta"), "resumen": lambda d: tr("{cripta}: {n}").format(cripta=d.get("cripta", "?"), n=d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("cripta", tr("Cripta"), req=True, ayuda=tr("El identificador de su cripta, como capilla_vieja. La primera sala de cada cripta es la de la entrada; una cripta sin salas es un solo nicho.")),
        c("nombre", tr("Nombre, con su artículo"), req=True, ayuda=tr("En minúscula: el osario.")),
        c("texto", tr("Lo que se dice al entrar"), req=True, ayuda=tr("Corto, y mejor lo que se oye que lo que se ve.")),
        c("sonidos", tr("Cómo suena al entrar"), "textos", tr("Uno por línea: suena uno al azar.")),
        c("lleva", tr("A qué salas se sigue"), "textos", tr("Uno por línea: el identificador de otra sala de la misma cripta. Vacío, es la última. Subir se puede siempre.")),
        c("atajo", tr("Su atajo a la calle, con su artículo"), ayuda=tr("Como el pozo de ventilación. Se descubre al llegar, y desde entonces sirve para entrar por esta sala y para salir. Vacío, no tiene.")),
        c("derrumbe_pct", tr("Probabilidad de que ceda el techo, por ciento"), "decimal", tr("Sin valor, la de la cripta."), minimo=0, maximo=100),
        c("hallazgo_pct", tr("Probabilidad de encontrar algo, por ciento"), "decimal", tr("Sin valor, la de la cripta."), minimo=0, maximo=100),
        c("trampa_pct", tr("Probabilidad de que haya una trampa, por ciento"), "decimal", "", minimo=0, maximo=100, defecto=0),
        c("trampas", tr("Trampas que puede tener"), "textos", tr("Uno por línea: el identificador de una trampa. Sale una al azar.")),
        c("piezas", tr("Piezas que pueden salir"), "textos", tr("Una por línea: el identificador de un objeto de la mochila. Vacío, las de la cripta.")),
    ]},
    "trampa_cripta": {"titulo": tr("Trampa de una cripta"), "resumen": lambda d: str(d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("tipo", tr("Cómo se pasa"), "opcion", tr("Por el lado contrario al ruido: algo suena por la izquierda o por la derecha. O tres losas: se oyen las tres y se pisa la que suena firme."),
          ops=[("lado", tr("por el lado contrario al ruido")), ("losas", tr("tres losas, se pisa la firme"))], defecto="lado"),
        c("aviso", tr("Lo que se dice antes de que suene"), req=True),
        c("pregunta", tr("La pregunta"), ayuda=tr("Va en el título del menú: ¿Por dónde pasas?")),
        c("ayuda", tr("La ayuda de F1 al elegir")),
        c("bien", tr("Lo que se dice si se pasa bien"), req=True),
        c("mal", tr("Lo que se dice si salta"), req=True, ayuda=tr("Huecos: ") + "{dano}."),
        c("sonidos", tr("Cómo suena antes de saltar"), "textos", _PRIMERO),
        c("sonidos_salta", tr("Cómo suena al saltar"), "textos", _PRIMERO),
        c("dano_min", tr("Daño mínimo"), "entero", tr("Puntos de salud. Una trampa nunca te mata."), minimo=0, maximo=200, defecto=8),
        c("dano_max", tr("Daño máximo"), "entero", tr("Puntos de salud."), minimo=0, maximo=200, defecto=18),
    ]},
    "ajuste_criptas_museo": {"titulo": tr("Las criptas en el museo: números y frases"), "campos": _campos(criptas_museo.AJ, _NUM_MUSEO, _FRASES_MUSEO, _SONIDOS_MUSEO)},
    "material_cripta": {"titulo": tr("Material de las piezas de las criptas"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("util", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("util", tr("Con qué se limpia, con su artículo"), req=True, ayuda=tr("En minúscula: el pincel seco. Al restaurar se elige entre los de todos los materiales.")),
        c("ayuda", tr("La ayuda de F1 de ese útil")),
        c("pista", tr("La pista"), ayuda=tr("Cómo está la pieza y cómo suena, para adivinar con qué se limpia.")),
        c("tono", tr("Lo aguda que suena al frotarla"), "decimal", tr("1 es lo normal; más, más aguda."), minimo=0.3, maximo=3, defecto=1.0),
        c("piezas", tr("Piezas de este material"), "textos", tr("Una por línea: el identificador de un objeto de la mochila. Una pieza que no esté en ningún material se limpia sin elegir con qué.")),
    ]},
    "coleccion_cripta": {"titulo": tr("Colección de las criptas"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre, con su artículo"), req=True, ayuda=tr("En minúscula: el ajuar de la capilla vieja.")),
        c("piezas", tr("Piezas que la forman"), "textos", tr("Una por línea: el identificador de un objeto de la mochila.")),
        c("premio", tr("Premio al completarla"), "entero", tr("En euros, una sola vez, y solo si todas se sacaron con permiso."), minimo=0, maximo=1000000, defecto=300),
        c("prestigio", tr("Prestigio al completarla"), "decimal", "", minimo=0, maximo=100, defecto=3),
        c("fama", tr("Fama que gana el museo"), "decimal", "", minimo=0, maximo=100, defecto=3),
        c("sala", tr("Sala donde se expone"), "ref", tr("Sin valor, no se expone."), ref="sala_museo"),
        c("cartela", tr("Lo que cuenta la audioguía")),
    ]},
}
SECCIONES = [("criptas", tr("Las criptas: números y frases"), "ajuste_criptas"),
             ("sitios_cripta", tr("Las criptas: cada cripta"), "sitio_cripta"),
             ("salas_cripta", tr("Las criptas: las salas"), "sala_cripta"),
             ("trampas_cripta", tr("Las criptas: las trampas"), "trampa_cripta"),
             ("criptas_museo", tr("Las criptas en el museo: números y frases"), "ajuste_criptas_museo"),
             ("materiales_cripta", tr("Las criptas en el museo: los materiales"), "material_cripta"),
             ("colecciones_cripta", tr("Las criptas en el museo: las colecciones"), "coleccion_cripta")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "cementerio"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
