"""Las opciones de El campo, la caza y la pesca: su propia sección en Opciones.

Cada mecánica del campo (la granja, la parcela, el huerto, la ganadería, el bosque, la caza, la pesca y lo que venga)
pone aquí la línea de sus opciones, y no en menus_opciones.py, que ya no cabe más. Cada módulo da las suyas con
opciones(si_no, lista_p, D), como los demás; aquí solo se juntan, en el orden en que se leen."""
from . import caza_furtiva, caza_mayor, encargos_caza, ocio, rastreo_caza


def opciones(si_no, lista_p, D):
    """Las opciones de la sección, en su orden."""
    ops = []
    ops += ocio.opciones_caza(si_no)                             # la calidad de las piezas y el despiece en la caseta
    ops += rastreo_caza.opciones(si_no)                          # el rastreo, con el perro del coto o el tuyo
    ops += caza_mayor.opciones(si_no, lista_p)                   # los animales jefe, las batidas, las embestidas, los trofeos y los guisos
    ops += encargos_caza.opciones(si_no)                         # los encargos del coto y la patrulla contra furtivos
    ops += caza_furtiva.opciones(lista_p)                        # la caza furtiva y su mercado negro
    return ops
