"""Esquema del editor para las peleas clandestinas (ring_calle.py; evolucion.json: ring_calle y luchas_ring): los números y
las frases del ring y de la denuncia, y cada pelea con su bolsa, sus asaltos y sus rivales."""
from juego.i18n import tr
from juego import ring_calle


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "abre": (tr("Hora a la que abre el ring"), tr("De 0 a 23."), 0, 23),
    "cierra": (tr("Hora a la que cierra el ring"), tr("De 0 a 23; si es menor que la de abrir, cierra de madrugada."), 0, 23),
    "redada_pct": (tr("Probabilidad de redada al acabar una pelea, por ciento"), "", 0, 100),
    "redada_puntos": (tr("Puntos de búsqueda de la pelea ilegal si hay redada"), "", 0.1, 50),
    "cierre_dias": (tr("Días que está precintado un ring denunciado"), tr("El año del juego son cuatro estaciones."), 1, 10000),
    "recompensa_denuncia": (tr("Recompensa por denunciar un ring"), tr("En euros."), 0, 100000),
    "prestigio_denuncia": (tr("Prestigio que ganas al denunciar"), "", 0, 100),
    "represalia_pct": (tr("Probabilidad de que los del ring vengan a por ti, por ciento"), "", 0, 100),
    "represalia_dano": (tr("Salud que te quita la paliza"), "", 0, 200),
    "fama_victoria": (tr("Fama en la calle por cada pelea ganada"), "", 0, 100),
}
_FRASES = {
    "frases_cerrado_hora": (tr("El ring está cerrado a estas horas"), "{abre} y {cierra}"),
    "frases_hoy": (tr("Ya has peleado esta noche"), ""),
    "frases_clausurado": (tr("El ring está precintado"), "{dias}"),
    "frases_entrada": (tr("Bajar al ring"), "{euros}"),
    "frases_gana": (tr("Ganar la pelea"), "{euros}"),
    "frases_redada": (tr("Una redada"), ""),
    "frases_denuncia": (tr("Denunciar el ring"), "{lugar} y {euros}"),
    "frases_ya_denunciado": (tr("El ring ya está denunciado"), ""),
    "frases_represalia": (tr("Los del ring vienen a por ti"), "{lugar} y {dano}"),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in ring_calle.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in ring_calle.AJ._l:
        if k == "sonidos_fondo":
            campos.append(c(k, tr("El público de fondo mientras peleas"), "refs",
                            tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar, en bucle, hasta que acaba la pelea."), ref="sonido", grupo=tr("Sonidos")))
            continue
        if k == "tipos_lugar":
            campos.append(c(k, tr("Tipos de lugar con ring"), "textos", tr("Uno por línea: el tipo de lugar, como taberna o desguace."), grupo=tr("Números")))
            continue
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_ring_calle": {"titulo": tr("Las peleas clandestinas: números y frases"), "campos": _campos()},
    "lucha_ring": {"titulo": tr("Pelea clandestina"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: una pelea a puño limpio, la jaula del almacén.")),
        c("entrada", tr("Lo que pones de la bolsa"), "entero", tr("En euros. Si caes, lo pierdes."), minimo=0, maximo=1000000, defecto=50),
        c("premio", tr("La bolsa si ganas"), "entero", tr("En euros."), minimo=0, maximo=1000000, defecto=300),
        c("premio_victoria", tr("Lo que sube la bolsa con cada victoria"), "entero", tr("En euros."), minimo=0, maximo=1000000, defecto=60),
        c("victorias_tope", tr("Victorias que cuentan para subir la bolsa y la dureza"), "entero", "", minimo=0, maximo=1000, defecto=10),
        c("asaltos", tr("Asaltos"), "entero", tr("Cada uno contra un rival distinto, sin descanso."), minimo=1, maximo=10, defecto=1),
        c("salud", tr("Salud del primer rival"), "entero", "", minimo=1, maximo=1000, defecto=60),
        c("salud_asalto", tr("Salud de más en cada asalto"), "entero", "", minimo=0, maximo=1000, defecto=0),
        c("salud_victoria", tr("Salud de más por cada victoria tuya"), "entero", "", minimo=0, maximo=1000, defecto=15),
        c("rivales", tr("Rivales"), "textos", tr("Uno por línea, con su artículo: el Toro, la Navaja.")),
    ]},
}
SECCIONES = [("ring_calle", tr("Las peleas clandestinas: números y frases"), "ajuste_ring_calle"),
             ("luchas_ring", tr("Las peleas clandestinas: cada pelea"), "lucha_ring")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "bajos_fondos"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
