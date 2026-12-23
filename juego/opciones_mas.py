"""Las opciones de las mecánicas que se suman a una sección ya existente de Opciones, sin tocar menus_opciones.py, que ya
no cabe más.

Cada módulo da las suyas con opciones(si_no, lista_p, D), como los del campo (opciones_campo.py), y se apunta en la lista
de su sección. Salen al final de ella, en el orden en que se leen aquí."""
from . import acciones_lugar, avisar, dinero_movimientos, encargos_red, perfil_juego, por_contestar, sucesos_fases
from .i18n import tr


def _por_seccion():
    """{título de la sección: módulos}. Los títulos son los mismos textos con que menus_opciones.py abre cada una."""
    return {
        tr("Voz"): (),
        tr("Movimiento y conducción"): (),
        tr("Orientación y avisos"): (),
        tr("Combate y dificultad"): (),
        tr("La calle: gente, policía y bandas"): (),
        tr("Vida, reputación y consecuencias"): (perfil_juego, dinero_movimientos, sucesos_fases, acciones_lugar),
        tr("El móvil y el portátil"): (avisar, por_contestar),
        tr("Jugar en línea"): (encargos_red,),
    }


def extra(titulo, si_no, lista_p, D):
    """Las opciones que se suman a la sección de ese título."""
    ops = []
    for modulo in _por_seccion().get(titulo, ()):
        ops += modulo.opciones(si_no, lista_p, D)
    return ops
