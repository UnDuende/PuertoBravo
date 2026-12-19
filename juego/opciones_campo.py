"""Las opciones de El campo, la caza y la pesca: su propia sección en Opciones.

Cada mecánica del campo (la granja, la parcela, el huerto, la ganadería, el bosque, la caza, la pesca y lo que venga)
pone aquí la línea de sus opciones, y no en menus_opciones.py, que ya no cabe más. Cada módulo da las suyas con
opciones(si_no, lista_p, D), como los demás; aquí solo se juntan, en el orden en que se leen."""
from . import acuicultura, bosque, conservera


def opciones(si_no, lista_p, D):
    """Las opciones de la sección, en su orden."""
    ops = []
    ops += acuicultura.opciones(si_no, lista_p, D)              # el estanque de engorde de la lonja
    ops += conservera.opciones(si_no, lista_p, D)               # el ahumadero y las conservas de pescado
    ops += bosque.opciones(si_no, lista_p, D)                   # la parcela forestal: árboles, tala, serrería e incendios
    return ops
