"""Esquema del editor para las emergencias del campo (emergencias_campo.py; evolucion.json: emergencias_campo, las
emergencias, y ajuste_emergencias_campo, los números y las frases)."""
from juego.i18n import tr


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_N = tr("Números")
_F = tr("Frases")
ESQUEMAS = {
    "ajuste_emergencias_campo": {"titulo": tr("Las emergencias del campo: números y frases"), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("aviso_pct", tr("Probabilidad de un aviso cada día"), "decimal", tr("Por ciento, si no hay ya uno."), minimo=0, maximo=100, defecto=8, grupo=_N),
        c("pocas_pct", tr("Lo que queda de esa probabilidad con la opción en pocas"), "entero", tr("Por ciento."), minimo=0, maximo=100, defecto=40, grupo=_N),
        c("practica_pct", tr("Lo que suma cada vez que has hecho la labor de práctica"), "decimal", tr("Puntos de probabilidad."), minimo=0, maximo=100, defecto=3, grupo=_N),
        c("practica_max", tr("Lo que suma la práctica como mucho"), "decimal", tr("Puntos de probabilidad."), minimo=0, maximo=100, defecto=15, grupo=_N),
        c("animo_bien", tr("Ánimo que sube si sale bien"), "entero", "", minimo=0, maximo=100, defecto=4, grupo=_N),
        c("animo_mal", tr("Ánimo que baja si sale mal"), "entero", "", minimo=0, maximo=100, defecto=4, grupo=_N),
        c("frases_aviso", tr("El aviso de la cooperativa"), "textos", tr("Una por línea. Hueco: {emergencia}."), grupo=_F),
        c("frases_pasado", tr("La emergencia ya ha pasado"), "textos", tr("Una por línea."), grupo=_F),
        c("sonidos_aviso", tr("Cómo suena el aviso de la cooperativa"), "refs", tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."),
          ref="sonido", grupo=tr("Sonidos")),
    ]},
    "emergencia_campo": {"titulo": tr("Emergencia del campo"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: fuego_monte, crecida...")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Va en el aviso y en la cooperativa: un fuego en el monte, el río que se sale.")),
        c("ayuda", tr("Ayuda"), ayuda=tr("Lo que se dice con F1 en la cooperativa.")),
        c("exito", tr("Frase si sale bien"), req=True, ayuda=tr("Frase entera. [o|a] cambia con tu protagonista.")),
        c("fallo", tr("Frase si sale mal"), req=True, ayuda=tr("Frase entera. [o|a] cambia con tu protagonista.")),
        c("estaciones", tr("Estaciones en que puede pasar"), "textos", tr("Una por línea: primavera, verano, otoño o invierno. Sin ninguna, en todas.")),
        c("lluvia", tr("Solo cuando llueve"), "si_no", tr("Con sí, el aviso solo llega si está lloviendo de verdad en el juego.")),
        c("seco", tr("Solo cuando no llueve"), "si_no", tr("Con sí, nunca llega con lluvia: un fuego, por ejemplo.")),
        c("horas", tr("Horas que lleva"), "decimal", "", minimo=0, maximo=24, defecto=3),
        c("exito_pct", tr("Probabilidad de que salga bien"), "decimal", tr("Por ciento, antes de lo que sume la práctica."), minimo=0, maximo=100, defecto=60),
        c("practica", tr("Labores del voluntariado que te preparan"), "textos", tr("Una por línea: los identificadores de las labores, como bomberos_voluntarios.")),
        c("ciudadania", tr("Prestigio entre los vecinos si sale bien"), "decimal", "", minimo=0, maximo=100, defecto=2),
        c("prestigio", tr("Prestigio en la cooperativa si sale bien"), "entero", "", minimo=0, maximo=100, defecto=2),
        c("premio", tr("Gratificación del ayuntamiento"), "entero", tr("En euros. Es voluntario: casi siempre, cero."), minimo=0, maximo=100000, defecto=0),
        c("herida", tr("Salud que pierdes si sale mal"), "decimal", "", minimo=0, maximo=100, defecto=10),
        c("sonido", tr("Cómo suena al acudir"), "ref", tr("Sin valor, la sirena de los bomberos."), ref="sonido"),
    ]},
}
SECCIONES = [("ajuste_emergencias_campo", tr("Las emergencias del campo: números y frases"), "ajuste_emergencias_campo"),
             ("emergencias_campo", tr("Las emergencias del campo"), "emergencia_campo")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
