"""Las opciones de El campo, la caza y la pesca: su propia sección en Opciones.

Cada mecánica del campo (la granja, la parcela, el huerto, la ganadería, el bosque, la caza, la pesca y lo que venga)
pone aquí la línea de sus opciones, y no en menus_opciones.py, que ya no cabe más. Cada módulo da las suyas con
opciones(si_no, lista_p, D), como los demás; aquí solo se juntan, en el orden en que se leen."""
from . import agroindustria, agronomia, huerto, sanidad_cultivos      # la parcela y lo que se hace con la cosecha


def opciones(si_no, lista_p, D):
    """Las opciones de la sección, en su orden."""
    ops = []
    ops += agronomia.opciones(si_no, D)                      # el silo de grano, la calidad y los pedidos mayoristas
    ops += sanidad_cultivos.opciones(lista_p, si_no, D)      # el suelo y las plagas de la parcela, y la ayuda de buenas prácticas
    ops += huerto.opciones(si_no, D)                         # el huerto y los frutales de la granja
    ops += agroindustria.opciones(si_no, D)                  # el obrador de la granja
    return ops
