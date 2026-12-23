"""El campo en el móvil: una sola entrada, «El campo», con lo de cada mecánica del campo, la caza y la pesca.

Cada subsistema que quiera salir aquí define opciones_campo(Opcion) y devuelve sus opciones (vacío si ahora no tiene
nada que ofrecer: la opción apagada, sin granja, en un servidor que no lo permite...). Así cada mecánica no añade su
propia entrada al menú principal del móvil, que ya tiene mucho."""
from .i18n import tr
from .menus import Menu, Opcion


def opciones(p):
    """Todas las opciones del campo que hay ahora, en el orden de los subsistemas."""
    ops = []
    for s in p.sis:
        f = getattr(s, "opciones_campo", None)
        if f is not None:
            ops += list(f(Opcion) or [])
    return ops


def opcion_movil(p):
    """La entrada del móvil, o nada si ninguna mecánica del campo tiene algo que ofrecer."""
    if not opciones(p):
        return []

    def abrir():
        ops = opciones(p)
        volver = Opcion(tr("Volver"), lambda: p.app.cerrar(m), ayuda=tr("Vuelve al móvil. También sirve Escape."))
        m = Menu(p.app, tr("El campo: granja, cultivos, ganado, caza y pesca"), ops + [volver])
        p.app.abrir(m)
    o = Opcion(tr("El campo: granja, cultivos, ganado, caza y pesca"), abrir,
               ayuda=tr("Lo tuyo en el campo, junto: la parcela y el huerto, el ganado, el bosque, el coto de caza, la pesca y lo demás que tengas. "
                        "Cada cosa sale aquí si tienes su opción encendida en Opciones, El campo, la caza y la pesca."))
    o.grupo_movil = "tu"
    return [o]


def aplicaciones(p):
    """Las aplicaciones del móvil que dan los subsistemas con aplicacion_movil(Opcion): una lista de opciones, vacía si
    ahora no hay nada. Cada una dice su categoría en grupo_movil (menus_movil.GRUPOS_MOVIL)."""
    ops = []
    for s in p.sis:
        f = getattr(s, "aplicacion_movil", None)
        if f is not None:
            ops += list(f(Opcion) or [])
    return ops
