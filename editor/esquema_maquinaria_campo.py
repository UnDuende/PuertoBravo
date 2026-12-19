"""Esquema del editor para la maquinaria agrícola (maquinaria_campo.py; evolucion.json: maquinaria_campo y maquinas_campo):
los números y las frases, y la ficha de cada máquina."""
from juego.i18n import tr
from juego import maquinaria_campo


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "gasoil_centimos": (tr("Precio del litro de gasóleo agrícola, en céntimos"), tr("El gasóleo del campo es más barato que el de los coches."), 1, 100000),
    "desgaste_dia": (tr("Estado que pierde la máquina por cada día de trabajo"), tr("De 0 a 100. Cosechar tu parcela gasta la mitad."), 0, 100),
    "estado_min": (tr("Estado por debajo del cual no sale hasta repararla"), tr("De 0 a 100."), 0, 100),
    "dias_max": (tr("Días que dura el alquiler más largo"), "", 1, 30),
    "reparacion_base": (tr("Lo que cobra el taller por un arreglo"), tr("En euros, además de lo de cada punto de estado."), 0, 1000000),
    "reparacion_punto": (tr("Lo que cobra el taller por cada punto de estado que falta"), tr("En euros."), 0, 100000),
    "averia_pct": (tr("Probabilidad de avería por cada día de alquiler, por ciento"), tr("El doble si la máquina está por debajo de la mitad."), 0, 100),
    "robo_gasoil_pct": (tr("Probabilidad de que te sifonen el gasóleo cada noche, por ciento"), "", 0, 100),
    "robo_gasoil_l": (tr("Litros que se llevan como mucho"), "", 1, 100000),
    "reventa_pct": (tr("Lo que te dan al venderla entera, por ciento del precio"), tr("Se paga según su estado, y menos si está averiada."), 1, 100),
    "cosecha_horas_pct": (tr("Lo que tardas en cosechar tu parcela con la cosechadora, por ciento"), tr("35 es algo más de un tercio de lo que se tarda a mano."), 0, 100),
    "horas_alquilar": (tr("Horas que lleva dejar la máquina a los vecinos"), "", 0, 24),
    "horas_repostar": (tr("Horas que lleva llenar el depósito"), "", 0, 24),
    "horas_reparar": (tr("Horas que lleva el taller"), "", 0, 48),
}
_FRASES = {
    "frases_comprada": (tr("Comprar una máquina"), "{maquina} y {euros}"),
    "frases_alquiler": (tr("Alquilarla a los vecinos"), "{maquina} y {dias}"),
    "frases_pago": (tr("Te la devuelven y pagan"), "{maquina}, {dias} y {euros}"),
    "frases_averia": (tr("Se rompe en pleno alquiler"), "{maquina}"),
    "frases_repostada": (tr("Llenar el depósito"), "{del_maquina}, {litros} y {euros}"),
    "frases_reparada": (tr("Llevarla al taller"), "{maquina} y {euros}"),
    "frases_robo_gasoil": (tr("Te sifonan el gasóleo"), "{del_maquina} y {litros}"),
    "frases_vendida": (tr("Venderla"), "{maquina} y {euros}"),
    "frases_gastos": (tr("Los gastos fijos te dejan en números rojos"), ""),
    "frases_cosecha": (tr("Cosechar tu parcela con ella"), "{maquina}"),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in maquinaria_campo.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in maquinaria_campo.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else ""),
                        grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_maquinaria_campo": {"titulo": tr("La maquinaria agrícola: números y frases"), "campos": _campos()},
    "maquina_campo": {"titulo": tr("Máquina agrícola"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: tractor, cosechadora...")),
        c("nombre", tr("Nombre, con su artículo"), req=True, ayuda=tr("Como se dice: el tractor, la cosechadora.")),
        c("del", tr("Cómo se dice detrás de «el depósito»"), req=True, ayuda=tr("del tractor, de la cosechadora.")),
        c("precio", tr("Precio de compra"), "entero", tr("En euros. Un tractor usado en buen estado cuesta varias decenas de miles."), minimo=1, maximo=10000000, req=True, defecto=14000),
        c("alquiler_dia", tr("Lo que pagan los vecinos por cada día de alquiler"), "entero", tr("En euros."), minimo=0, maximo=100000, req=True, defecto=120),
        c("consumo_dia", tr("Litros de gasóleo que gasta cada día de trabajo"), "decimal", "", minimo=0, maximo=10000, req=True, defecto=20),
        c("deposito", tr("Litros que caben en el depósito"), "decimal", "", minimo=1, maximo=100000, req=True, defecto=150),
        c("gasto_dia", tr("Seguro y revisiones de cada día"), "entero", tr("En euros, se use o no."), minimo=0, maximo=100000, defecto=3),
        c("temporada", tr("Estaciones en las que los vecinos la alquilan"), "textos", tr("Una por línea: primavera, verano, otoño o invierno.")),
        c("cosecha", tr("Sirve para cosechar tu parcela"), "si_no", tr("Con sí, cosechar tu parcela de la cooperativa lleva mucho menos tiempo.")),
        c("sonido", tr("Cómo suena su motor"), "ref", tr("Al comprarla, al alquilarla y al cosechar con ella. Sin valor, el motor del tractor."), ref="sonido"),
    ]},
}
SECCIONES = [("maquinaria_campo", tr("La maquinaria agrícola: números y frases"), "ajuste_maquinaria_campo"),
             ("maquinas_campo", tr("La maquinaria agrícola: máquinas"), "maquina_campo")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
