"""Esquema del editor para el voluntariado del pueblo (servicios_rurales.py; evolucion.json: servicios_rurales, las
labores, y ajuste_servicios_rurales, los números y las frases)."""
from juego.i18n import tr


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


ESQUEMAS = {
    "ajuste_servicios_rurales": {"titulo": tr("El voluntariado del pueblo: números y frases"), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("semana_max", tr("Labores que se pueden hacer en una semana"), "entero", tr("Contando las del pueblo; además, una al día como mucho entre estas y la ONG."),
          minimo=1, maximo=7, defecto=3, grupo=tr("Números")),
        c("animo", tr("Ánimo que sube cada labor"), "entero", "", minimo=0, maximo=100, defecto=3, grupo=tr("Números")),
        c("frases_hoy_ya", tr("Hoy ya has echado una mano"), "textos", tr("Una por línea; se dice una al azar."), grupo=tr("Frases")),
        c("frases_semana", tr("Ya has hecho bastante esta semana"), "textos", tr("Una por línea; se dice una al azar."), grupo=tr("Frases")),
    ]},
    "servicio_rural": {"titulo": tr("Labor del voluntariado del pueblo"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: clinica_rural, bomberos_voluntarios...")),
        c("nombre", tr("Nombre del servicio"), req=True, ayuda=tr("Como aparece en el menú de la cooperativa, en Echar una mano en el pueblo.")),
        c("horas", tr("Horas que lleva"), "decimal", "", minimo=0, maximo=24, req=True, defecto=2),
        c("coste", tr("Coste en euros de material o donación"), "entero", tr("0 si no cuesta dinero."), minimo=0, maximo=100000, defecto=0),
        c("ciudadania", tr("Prestigio que suma entre los vecinos"), "decimal", "", minimo=0, maximo=100, defecto=1.5),
        c("prestigio", tr("Prestigio que suma en la cooperativa"), "entero", tr("De 0 a 100; con prestigio, la cooperativa te paga mejor lo que da tu ganado."), minimo=0, maximo=100, defecto=2),
        c("cada", tr("Días que hay que esperar para repetirlo"), "entero", "", minimo=1, maximo=365, req=True, defecto=3),
        c("ayuda", tr("Explicación para F1"), "texto", "", req=True),
        c("hecho", tr("Frase al hacerlo"), "texto", tr("Se dice al terminar la labor. [o|a] cambia con tu protagonista."), req=True),
        c("sonido", tr("Cómo suena"), "ref", tr("Sin valor, el de la ONG."), ref="sonido"),
    ]},
}
SECCIONES = [("ajuste_servicios_rurales", tr("El voluntariado del pueblo: números y frases"), "ajuste_servicios_rurales"),
             ("servicios_rurales", tr("El voluntariado del pueblo: labores"), "servicio_rural")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES