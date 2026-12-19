"""Esquema del editor para la maquinaria agrícola (maquinaria_campo.py; evolucion.json: maquinaria_campo y
maquinas_campo): los números y frases del ajuste y la ficha de cada máquina."""
from juego.i18n import tr
from juego import maquinaria_campo


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "gasoil_precio": (tr("Precio del litro de gasóleo"), tr("En euros."), 0, 1000),
    "desgaste_dia": (tr("Estado que pierde la máquina por día de alquiler"), tr("Puntos de 0 a 100."), 0, 100),
    "estado_min": (tr("Estado mínimo para alquilar"), tr("Por debajo, primero hay que reparar."), 0, 100),
    "dias_max": (tr("Días máximos de un alquiler"), "", 1, 30),
    "reparacion_base": (tr("Coste fijo de una reparación"), tr("En euros."), 0, 1000000),
    "reparacion_punto": (tr("Coste por cada punto de estado que falta"), tr("En euros."), 0, 100000),
    "averia_pct": (tr("Probabilidad diaria de avería en alquiler, por ciento"), "", 0, 100),
    "robo_gasoil_pct": (tr("Probabilidad diaria de robo de gasóleo, por ciento"), "", 0, 100),
    "robo_gasoil_l": (tr("Litros que se llevan al robar gasóleo"), "", 0, 10000),
    "horas_alquilar": (tr("Horas que lleva dejar la máquina alquilada"), "", 0, 24),
    "horas_repostar": (tr("Horas que lleva llenar el depósito"), "", 0, 24),
    "horas_reparar": (tr("Horas que lleva reparar la máquina"), "", 0, 24),
}
_FRASES = {
    "frases_comprada": (tr("Comprar una máquina"), "{maquina} y {euros}"),
    "frases_ya_tienes": (tr("Ya tienes la máquina"), "{maquina}"),
    "frases_sin_maquina": (tr("No tienes esa máquina"), ""),
    "frases_alquilada": (tr("La máquina ya está alquilada"), "{maquina} y {dias}"),
    "frases_averiada": (tr("La máquina está averiada"), "{maquina}"),
    "frases_sin_estado": (tr("La máquina está demasiado gastada"), "{maquina} y {estado}"),
    "frases_sin_gasoil": (tr("Falta gasóleo para el alquiler"), "{maquina}, {dias}, {litros} y {hay}"),
    "frases_alquiler": (tr("Dejar la máquina alquilada"), "{maquina} y {dias}"),
    "frases_pago": (tr("Cobrar el alquiler"), "{maquina}, {dias} y {euros}"),
    "frases_averia": (tr("Avería en alquiler"), "{maquina}"),
    "frases_repostada": (tr("Repostar"), "{maquina}, {litros} y {euros}"),
    "frases_deposito_lleno": (tr("Depósito lleno"), "{maquina}"),
    "frases_reparada": (tr("Reparar la máquina"), "{maquina} y {euros}"),
    "frases_sin_reparacion": (tr("No hace falta repararla"), "{maquina}"),
    "frases_sin_averia": (tr("No está averiada"), "{maquina}"),
    "frases_robo_gasoil": (tr("Robo de gasóleo"), "{maquina} y {litros}"),
    "frases_vendida": (tr("Vender la máquina"), "{maquina} y {euros}"),
    "frases_en_alquiler_vender": (tr("No se puede vender alquilada"), "{maquina}"),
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
        c("nombre", tr("Nombre de la máquina"), req=True, ayuda=tr("Con su artículo: un tractor, una cosechadora.")),
        c("precio", tr("Precio de compra"), "entero", tr("En euros."), minimo=1, maximo=10000000, req=True, defecto=5000),
        c("precio_reventa", tr("Precio de venta con el estado al cien por cien"), "entero", tr("En euros; se cobra proporcional al estado."), minimo=0, maximo=10000000, req=True, defecto=2500),
        c("alquiler_dia", tr("Lo que pagan los vecinos por día de alquiler"), "entero", tr("En euros."), minimo=0, maximo=100000, req=True, defecto=80),
        c("consumo_dia", tr("Litros de gasóleo que gasta cada día de alquiler"), "decimal", "", minimo=0, maximo=10000, req=True, defecto=15),
        c("capacidad_gasoil", tr("Capacidad del depósito, en litros"), "decimal", "", minimo=1, maximo=100000, req=True, defecto=100),
    ]},
}
SECCIONES = [("maquinaria_campo", tr("La maquinaria agrícola: números y frases"), "ajuste_maquinaria_campo"),
             ("maquinas_campo", tr("La maquinaria agrícola: máquinas"), "maquina_campo")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES