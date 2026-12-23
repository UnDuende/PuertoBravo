"""Esquema del editor para las más formas de trabajar de mecánico (1.8.4, issue 89; data/datos/talleres.json,
juego/mecanico_mas.py): medio turno, turno de noche y guardias, horas extra, trabajos sueltos, mecánico a domicilio,
chapuzas de los vecinos, el orden de las herramientas y tu caja de herramientas."""
from juego.i18n import tr
from juego import mecanico_mas
from .esquema_talleres import MAQUINAS


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_TURNO = tr("Medio turno, noche y horas extra")
_G_SUELTO = tr("Trabajos sueltos")
_G_DOMICILIO = tr("A domicilio")
_G_CHAPUZA = tr("Chapuzas de los vecinos")
_G_ORDEN = tr("El orden y tu caja de herramientas")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "medio_coches": (tr("Coches de un medio turno"), _G_TURNO, "", 1, 20),
    "medio_pct": (tr("Sueldo del medio turno, por ciento del de un turno"), _G_TURNO, "", 0, 100),
    "noche_coches_min": (tr("Coches de un turno de noche, como poco"), _G_TURNO, "", 0, 20),
    "noche_coches_max": (tr("Y como mucho"), _G_TURNO, "", 1, 20),
    "noche_pct": (tr("Sueldo del turno de noche, por ciento del de un turno"), _G_TURNO, tr("Con contrato, lo que pasa de cien es el plus de noche."), 0, 1000),
    "urgente_pct": (tr("Probabilidad de que un coche de noche sea urgente, por ciento"), _G_TURNO, "", 0, 100),
    "urgente_paciencia": (tr("Minutos que espera uno urgente"), _G_TURNO, tr("Si lo sacas bien antes, cobras la prima de urgencia."), 1, 1000),
    "urgente_prima": (tr("Prima por cada urgencia sacada a tiempo"), _G_TURNO, "", 0, 10000),
    "extra_coches": (tr("Coches de horas extra que se pueden pedir en un turno"), _G_TURNO, tr("Cero: no hay horas extra."), 0, 10),
    "extra_paga": (tr("Paga de cada coche de horas extra"), _G_TURNO, "", 0, 10000),
    "cansancio_hora": (tr("Cansancio que suma cada hora del turno"), _G_TURNO, tr("De cero a cien, junto al sueño que traes."), 0, 100),
    "cansancio_sueno": (tr("Parte del sueño que cuenta como cansancio, por ciento"), _G_TURNO, tr("Solo con la vida realista."), 0, 100),
    "cansancio_max": (tr("Cansancio desde el que no te dejan hacer horas extra"), _G_TURNO, "", 0, 100),
    "guardia_averia_pct": (tr("De noche, probabilidad de que la grúa vaya a un coche averiado, por ciento"), _G_TURNO, "", 0, 100),
    "guardia_pct": (tr("Paga de la grúa de guardia, de noche, por ciento"), _G_TURNO, "", 0, 1000),
    "suelto_prob": (tr("Probabilidad de que haya un trabajo suelto, por ciento"), _G_SUELTO, "", 0, 100),
    "suelto_noche_prob": (tr("Y de noche"), _G_SUELTO, "", 0, 100),
    "sueltos_dia": (tr("Trabajos sueltos al día, como mucho"), _G_SUELTO, "", 0, 20),
    "suelto_pct": (tr("Lo que se cobra, por ciento de lo que paga el cliente"), _G_SUELTO, "", 0, 100),
    "suelto_min": (tr("Lo menos que se cobra por uno"), _G_SUELTO, "", 0, 10000),
    "domicilio_prob": (tr("Probabilidad de una llamada cada hora, por ciento"), _G_DOMICILIO, tr("Con la opción de las llamadas en normal; a menudo, el doble."), 0, 100),
    "domicilio_desde": (tr("Hora desde la que llaman"), _G_DOMICILIO, tr("De noche solo llaman las urgencias marcadas para la noche."), 0, 23),
    "domicilio_hasta": (tr("Hora hasta la que llaman"), _G_DOMICILIO, "", 0, 24),
    "domicilio_max": (tr("Llamadas esperando a la vez, como mucho"), _G_DOMICILIO, "", 1, 10),
    "domicilio_horas": (tr("Horas que espera quien llama"), _G_DOMICILIO, "", 1, 48),
    "urgente_mas_pct": (tr("Lo que se paga de más una urgencia, por ciento"), _G_DOMICILIO, "", 0, 500),
    "llegar_metros": (tr("Metros del sitio desde los que has llegado"), _G_DOMICILIO, "", 3, 200),
    "furgoneta_metros": (tr("Metros a los que puede estar aparcada tu furgoneta"), _G_DOMICILIO, "", 3, 500),
    "mecanica_min": (tr("Mano con la mecánica que hace falta para que te llamen"), _G_DOMICILIO, tr("De 0 a 100."), 0, 100),
    "caja_min": (tr("Herramientas en tu caja que hacen falta para que te llamen"), _G_DOMICILIO, "", 0, 50),
    "mal_pct": (tr("Lo que se cobra si el cliente no queda contento, por ciento"), _G_DOMICILIO, "", 0, 100),
    "chapuza_prob": (tr("Probabilidad de que un vecino te pida una chapuza cada hora, por ciento"), _G_CHAPUZA, tr("Sube con tu fama de manitas."), 0, 100),
    "chapuza_max": (tr("Chapuzas esperando a la vez, como mucho"), _G_CHAPUZA, "", 1, 10),
    "chapuza_horas": (tr("Horas que espera el vecino"), _G_CHAPUZA, "", 1, 240),
    "prestigio_bien": (tr("Prestigio de una chapuza bien hecha"), _G_CHAPUZA, "", 0, 100),
    "prestigio_mal": (tr("Prestigio que se pierde si la fastidias"), _G_CHAPUZA, "", 0, 100),
    "fama_bien": (tr("Fama de manitas que da una bien hecha"), _G_CHAPUZA, tr("De 0 a 100."), 0, 100),
    "fama_mal": (tr("Fama de manitas que quita una mal hecha"), _G_CHAPUZA, "", 0, 100),
    "orden_fuera": (tr("Lo que baja la nota cada herramienta fuera de su sitio al acabar"), _G_ORDEN, "", 0, 100),
    "orden_olvidada": (tr("Lo que baja la nota de un coche entregado con una herramienta dentro"), _G_ORDEN, "", 0, 100),
    "orden_pillada": (tr("Lo que baja si la oyes en la prueba final"), _G_ORDEN, "", 0, 100),
    "olvido_pct": (tr("Probabilidad de dejarte una herramienta del banco dentro del motor, por ciento"), _G_ORDEN, tr("Solo si al acabar de montar tienes cosas en el banco."), 0, 100),
    "pillar_pct": (tr("Probabilidad de oírla en la prueba final, por ciento"), _G_ORDEN, "", 0, 100),
    "orden_plus": (tr("Plus del jefe por dejarlo todo en orden"), _G_ORDEN, "", 0, 10000),
    "precio_herramienta": (tr("Lo que se descuenta por una herramienta perdida que no está en el catálogo"), _G_ORDEN, "", 0, 10000),
    "desgaste_aviso": (tr("Aguante desde el que avisa de que una herramienta está gastada, por ciento"), _G_ORDEN, "", 0, 100),
}
_FRASES = {
    "talleres_noche": (tr("Talleres que abren de noche"), tr("Uno por línea: el identificador del taller del mapa.")),
    "modelos_furgoneta": (tr("Modelos que sirven de furgoneta de trabajo"), tr("Uno por línea: el identificador del modelo.")),
    "vecinos": (tr("Vecinos que piden chapuzas"), tr("Uno por línea: el nombre, una barra y h o m (Remedios|m).")),
    "banco_taller": (tr("Cómo se llama el banco en el taller"), ""), "banco_fuera": (tr("Y fuera del taller"), ""),
    "frases_medio_inicio": (tr("Empieza un medio turno"), "{taller}, {jefe}"), "frases_noche_inicio": (tr("Empieza un turno de noche"), "{taller}, {jefe}"),
    "frases_urgente": (tr("Llega un coche urgente"), ""), "frases_extra_si": (tr("Te quedas a horas extra"), "{jefe}"),
    "frases_extra_cansado": (tr("Demasiado cansancio para horas extra"), ""), "frases_extra_hay": (tr("Al acabar los coches, si hay horas extra"), ""),
    "frases_suelto_si": (tr("Hay un trabajo suelto"), "{jefe}"), "frases_suelto_no": (tr("No hay trabajo suelto"), "{jefe}"),
    "frases_orden_bien": (tr("El jefe ve todo en orden"), "{jefe}, {euros}"), "frases_orden_fuera": (tr("El jefe ve herramientas fuera"), "{jefe}, {lista}"),
    "frases_orden_perdida": (tr("Falta una herramienta"), "{jefe}, {lista}, {euros}"),
    "frases_olvido_pillado": (tr("Oyes la herramienta olvidada en la prueba"), "{herramienta}"),
    "frases_olvido_perdido": (tr("La herramienta se va con el coche"), "{herramienta}"),
    "frases_mirar_vano_nada": (tr("Repasas el motor y no hay nada"), ""), "frases_mirar_vano_algo": (tr("Repasas el motor y encuentras algo"), "{herramienta}"),
    "frases_devolver": (tr("Devuelves una herramienta"), "{herramienta}, {sitio}"), "frases_devolver_caja": (tr("La guardas en tu caja"), "{herramienta}"),
    "frases_banco_dejar": (tr("La dejas en el banco"), "{herramienta}, {banco}"), "frases_banco_coger": (tr("La coges del banco"), "{herramienta}, {banco}"),
    "frases_llamada": (tr("Te llaman para ir a domicilio"), "{cliente}, {pide}"), "frases_domicilio_aceptar": (tr("Aceptas ir"), "{cliente}"),
    "frases_domicilio_llegas": (tr("Llegas a domicilio"), "{cliente}"), "frases_sin_furgoneta": (tr("Llegas sin furgoneta"), "{vehiculos} y {metros}"),
    "frases_bajate": (tr("Llegas aún montad[o|a]"), ""), "frases_domicilio_caduca": (tr("Se cansan de esperarte"), "{cliente}"),
    "frases_domicilio_fin": (tr("Cobras a domicilio"), "{cliente}, {euros}, {hora}"), "frases_domicilio_mal": (tr("Cobras, pero no queda contento"), "{cliente}, {euros}, {hora}"),
    "frases_domicilio_nada": (tr("Te vas sin arreglarlo"), "{hora}"),
    "frases_herramientas_suelo": (tr("Antes de irte, con herramientas en el suelo"), "{lista}"),
    "frases_perdidas_suelo": (tr("Te has ido sin ellas"), "{lista}"),
    "frases_chapuza_aviso": (tr("Un vecino te pide una chapuza"), "{vecino}, {pide}"), "frases_chapuza_aceptar": (tr("Aceptas la chapuza"), "{vecino}"),
    "frases_chapuza_llegas": (tr("Llegas a la chapuza"), "{vecino}"), "frases_chapuza_bien": (tr("Chapuza bien hecha"), "{vecino}, {euros}"),
    "frases_chapuza_mal": (tr("Chapuza mal hecha"), "{vecino}"), "frases_chapuza_se_sabe": (tr("En el barrio se sabe"), "{vecino}"),
    "frases_chapuza_caduca": (tr("El vecino se cansa de esperarte"), "{vecino}"),
    "frases_herramienta_gastada": (tr("Una herramienta de tu caja, muy gastada"), "{herramienta}"), "frases_herramienta_rota": (tr("Se rompe"), "{herramienta}"),
    "frases_caja_comprar": (tr("Compras una herramienta para tu caja"), "{herramienta}, {euros}"),
    "contento_domicilio": (tr("Lo que dice un cliente contento a domicilio"), ""), "enfado_domicilio": (tr("Y uno enfadado"), ""),
}
_DECIMALES = ("prestigio_bien", "prestigio_mal", "fama_bien", "fama_mal", "cansancio_hora")
_LISTAS = ("talleres_noche", "modelos_furgoneta", "vecinos")


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    aj = mecanico_mas.AJ
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "decimal" if k in _DECIMALES else "entero", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=serie if k in _DECIMALES else int(serie)))
    for k in aj._l:
        e, huecos = _FRASES[k]
        if k in _LISTAS:
            campos.append(c(k, e, "textos", huecos, grupo=tr("Listas")))
        else:
            campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


VEHICULOS = [("coche", tr("Un coche")), ("tractor", tr("Un tractor"))]
_AYUDA_AVERIAS = tr("Una por línea: el identificador de una avería del taller (de las de clase a domicilio, campo o pequeña). Se elige una al azar.")
_AYUDA_PAGO = tr("Lo que te paga, en mano: entre el mínimo y el máximo, al azar.")

ESQUEMAS = {
    "ajuste_mecanico_mas": {"titulo": tr("Más formas de trabajar de mecánico: números y frases"),
                            "resumen": lambda d: tr("Medio turno de {n} coches").format(n=d.get("medio_coches", 2)), "campos": _campos()},
    "llamada_mecanico": {"titulo": tr("Llamada de mecánico a domicilio"), "resumen": lambda d: str(d.get("titulo", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("titulo", tr("Qué pasa, en pocas palabras"), req=True, ayuda=tr("Se dice en la lista del móvil.")),
        c("pide", tr("Lo que te dice al llamar"), "largo", tr("Hueco: {lugar}. Para el género de quien llama, {o}: parad{o}.")),
        c("averias", tr("Averías que puede tener"), "textos", _AYUDA_AVERIAS, req=True),
        c("ids", tr("Lugares concretos donde puede estar"), "refs", tr("Si marcas alguno, solo ahí."), ref="lugar"),
        c("donde", tr("O tipos de lugar"), "textos", tr("Uno por línea: tienda, comida, casa, playa, granja... Sin ninguno ni lugares concretos, cualquiera.")),
        c("mapas", tr("Solo en estas localidades"), "textos", tr("Una por línea: el identificador del mapa. Sin ninguna, en todas.")),
        c("vehiculo", tr("Qué hay que arreglar"), "opcion", ops=VEHICULOS, defecto="coche"),
        c("pago_min", tr("Paga, como poco"), "entero", _AYUDA_PAGO, minimo=0, maximo=100000, defecto=40),
        c("pago_max", tr("Y como mucho"), "entero", minimo=0, maximo=100000, defecto=80),
        c("urgente", tr("Es urgente"), "si_no", tr("Se paga más y no espera tanto.")),
        c("noche", tr("Puede llamar de noche"), "si_no", tr("Con el turno de noche activado en Opciones: una guardia."))]},
    "chapuza_mecanico": {"titulo": tr("Chapuza de un vecino"), "resumen": lambda d: str(d.get("titulo", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("titulo", tr("Qué hay que hacer, en pocas palabras"), req=True),
        c("pide", tr("Lo que te escribe el vecino"), "largo"),
        c("averias", tr("Averías que puede ser"), "textos", _AYUDA_AVERIAS, req=True),
        c("pago_min", tr("Paga, como poco"), "entero", _AYUDA_PAGO, minimo=0, maximo=100000, defecto=10),
        c("pago_max", tr("Y como mucho"), "entero", minimo=0, maximo=100000, defecto=30)]},
    "caja_mecanico": {"titulo": tr("Herramienta para tu caja"), "resumen": lambda d: tr("{n}: {p} euros").format(n=d.get("nombre", "?"), p=d.get("precio", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como va en la tienda: Una carraca con su juego de vasos.")),
        c("herramienta", tr("Qué herramienta del taller es"), "ref", tr("Sin valor, es una máquina."), ref="herramienta_taller"),
        c("maquina", tr("O qué máquina"), "opcion", tr("Solo si no es una herramienta: la máquina de diagnosis de bolsillo."), ops=MAQUINAS),
        c("gama", tr("Gama"), ayuda=tr("Sencilla, buena, profesional...")),
        c("precio", tr("Precio"), "entero", minimo=0, maximo=100000, defecto=30),
        c("ahorro", tr("Tiempo que ahorra, por ciento"), "entero", minimo=0, maximo=80, defecto=0),
        c("aguante", tr("Usos que aguanta antes de romperse"), "entero", minimo=1, maximo=100000, defecto=50)]},
}
SECCIONES = [("mecanico_mas", tr("Más formas de trabajar de mecánico: números y frases"), "ajuste_mecanico_mas"),
             ("llamadas_mecanico", tr("Llamadas de mecánico a domicilio"), "llamada_mecanico"),
             ("chapuzas_mecanico", tr("Chapuzas de los vecinos"), "chapuza_mecanico"),
             ("caja_mecanico", tr("Herramientas para tu caja"), "caja_mecanico")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "tareas_taller"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
