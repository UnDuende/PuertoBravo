"""Las opciones de las mecánicas que se suman a una sección ya existente de Opciones, sin tocar menus_opciones.py, que ya
no cabe más.

Cada módulo da las suyas con opciones(si_no, lista_p, D), como los del campo (opciones_campo.py), y se apunta en la lista
de su sección. Salen al final de ella, en el orden en que se leen aquí."""
from . import acciones_lugar, avisar, aviso_pendientes, avisos_voz, carretera_entorno, casa_limpia, cesta_ropa, cielo_ambiente, coche_pareja, cocina_pasos, dinero_movimientos, distancias, encargos_red, ferrocarril_sucesos, fijar_filtro, fin_cita, gente_conocida, helicoptero_ataque, nombres_gente, perfil_juego, por_contestar, prision_fuera, puerta_sucio, recuperar_regalo, sucesos_fases, ventanilla_comida, vida_en_casa
from .i18n import tr


def _por_seccion():
    """{título de la sección: módulos}. Los títulos son los mismos textos con que menus_opciones.py abre cada una."""
    return {
        tr("Voz"): (avisos_voz,),
        tr("Movimiento y conducción"): (carretera_entorno, ferrocarril_sucesos),
        tr("Orientación y avisos"): (distancias,),
        tr("Combate y dificultad"): (fijar_filtro,),
        tr("La calle: gente, policía y bandas"): (nombres_gente, gente_conocida, aviso_pendientes, helicoptero_ataque, cielo_ambiente),
        tr("Vida, reputación y consecuencias"): (perfil_juego, dinero_movimientos, sucesos_fases, acciones_lugar, cesta_ropa, puerta_sucio, casa_limpia, cocina_pasos, ventanilla_comida, coche_pareja, recuperar_regalo, vida_en_casa, fin_cita, prision_fuera),
        tr("El móvil y el portátil"): (avisar, por_contestar),
        tr("Jugar en línea"): (encargos_red,),
    }


def extra(titulo, si_no, lista_p, D):
    """Las opciones que se suman a la sección de ese título."""
    ops = []
    for modulo in _por_seccion().get(titulo, ()):
        ops += modulo.opciones(si_no, lista_p, D)
    return ops
