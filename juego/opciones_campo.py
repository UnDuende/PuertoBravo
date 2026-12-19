"""Las opciones de El campo, la caza y la pesca: su propia sección en Opciones.

Cada mecánica del campo (la granja, la parcela, el huerto, la ganadería, el bosque, la caza, la pesca y lo que venga)
pone aquí la línea de sus opciones, y no en menus_opciones.py, que ya no cabe más. Cada módulo da las suyas con
opciones(si_no, lista_p, D), como los demás; aquí solo se juntan, en el orden en que se leen."""
from . import campo_conflictos, campo_crimen, campo_vida, ganaderia


def opciones(si_no, lista_p, D):
    """Las opciones de la sección, en su orden."""
    ops = []
    ops += ganaderia.opciones(si_no)                    # la ganadería de la granja, el pastoreo y el perro pastor
    ops += campo_vida.opciones(si_no, lista_p)          # la vida rural y las casas rurales
    ops += campo_conflictos.opciones(lista_p)           # los cuatreros, los jabalíes y robar ganado
    ops += campo_crimen.opciones(lista_p)               # los delitos del campo
    return ops
