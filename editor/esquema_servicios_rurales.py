"""Esquema del editor para los servicios rurales y el voluntariado (servicios_rurales.py; evolucion.json:
servicios_rurales)."""
from juego.i18n import tr


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


ESQUEMAS = {
    "servicio_rural": {"titulo": tr("Servicio rural o labor de voluntariado"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: clinica_rural, bomberos_voluntarios...")),
        c("nombre", tr("Nombre del servicio"), req=True, ayuda=tr("Como aparece en el menú de la cooperativa.")),
        c("horas", tr("Horas que lleva"), "decimal", "", minimo=0, maximo=24, req=True, defecto=2),
        c("coste", tr("Coste en euros de material o donación"), "entero", tr("0 si no cuesta dinero."), minimo=0, maximo=100000, defecto=0),
        c("ciudadania", tr("Prestigio que suma entre los vecinos"), "decimal", "", minimo=0, maximo=100, defecto=1.5),
        c("prestigio", tr("Prestigio que suma en la cooperativa"), "entero", "", minimo=0, maximo=100, defecto=2),
        c("cada", tr("Días que hay que esperar para repetirlo"), "entero", "", minimo=1, maximo=365, req=True, defecto=3),
        c("ayuda", tr("Explicación para F1"), "texto", "", req=True),
        c("hecho", tr("Frase al hacerlo"), "texto", tr("Se dice al terminar la labor."), req=True),
    ]},
}
SECCIONES = [("servicios_rurales", tr("Servicios rurales y voluntariado"), "servicio_rural")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES