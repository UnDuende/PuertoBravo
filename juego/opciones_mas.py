"""Las opciones de las mecánicas que se suman a una sección ya existente de Opciones, sin tocar menus_opciones.py, que ya
no cabe más.

Cada módulo da las suyas con opciones(si_no, lista_p, D), como los del campo (opciones_campo.py), y se apunta en la lista
de su sección. Salen al final de ella, en el orden en que se leen aquí."""
from . import aviso_pendientes, cielo_ambiente, fijar_filtro, gente_conocida, helicoptero_ataque, nombres_gente
from .i18n import tr


def _por_seccion():
    """{título de la sección: módulos}. Los títulos son los mismos textos con que menus_opciones.py abre cada una."""
    return {
        tr("Voz"): (),
        tr("Movimiento y conducción"): (),
        tr("Orientación y avisos"): (),
        tr("Combate y dificultad"): (fijar_filtro,),
        tr("La calle: gente, policía y bandas"): (nombres_gente, gente_conocida, aviso_pendientes, helicoptero_ataque, cielo_ambiente),
        tr("Vida, reputación y consecuencias"): (),
        tr("El móvil y el portátil"): (),
        tr("Jugar en línea"): (),
    }


def extra(titulo, si_no, lista_p, D):
    """Las opciones que se suman a la sección de ese título."""
    ops = []
    for modulo in _por_seccion().get(titulo, ()):
        ops += modulo.opciones(si_no, lista_p, D)
    return ops
