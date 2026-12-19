"""El menú de tu granja: lo que se hace en ella, junto, de cada mecánica que vive en la granja.

La granja se compra en Villaseca (mundo_vida.py). Se entra a su menú desde la cooperativa del campo (menus_trabajos_mundo),
que es el sitio del campo en el mapa. Cada subsistema que hace algo en la granja define opciones_granja(Opcion) y devuelve
sus opciones (vacío si ahora no ofrece nada: la opción apagada, en un servidor que no lo permite...): el huerto y los
frutales (huerto.py), el obrador (agroindustria.py) y lo que venga, como el ganado. Así ninguno añade su propia entrada a
la cooperativa ni al móvil."""
from .i18n import tr
from .menus import Menu, Opcion


def tiene_granja(p):
    return bool(p.cfg["granja"]) and bool(p.j.mundo_vida.granja)


def opciones(p):
    """Las opciones de la granja de cada subsistema, en el orden de los subsistemas."""
    ops = []
    for s in p.sis:
        f = getattr(s, "opciones_granja", None)
        if f is not None:
            ops += list(f(Opcion) or [])
    return ops


def menu(p):
    app = p.app

    def ops():
        lista = opciones(p)
        if not lista:
            lista = [Opcion(tr("En tu granja no hay nada que hacer ahora."),
                            ayuda=tr("El huerto, los frutales y el obrador se encienden en Opciones, El campo, la caza y la pesca."))]
        return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a la cooperativa. También sirve Escape."))]
    m = Menu(app, tr("Tu granja"), ops)
    app.abrir(m)
    return m


def opciones_lugar(p):
    """La entrada «Tu granja» en la cooperativa, si tienes granja."""
    if not tiene_granja(p):
        return []
    return [Opcion(tr("Tu granja"), lambda: menu(p),
                   ayuda=tr("Lo que haces en tu granja: el huerto y su invernadero, los frutales, olivos y viñas, el obrador y lo demás que tengas."))]
