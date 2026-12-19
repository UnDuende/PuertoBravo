"""Las opciones de El campo, la caza y la pesca: su propia sección en Opciones.

Cada mecánica del campo (la granja, la parcela, el huerto, la ganadería, el bosque, la caza, la pesca y lo que venga)
pone aquí la línea de sus opciones, y no en menus_opciones.py, que ya no cabe más. Cada módulo da las suyas con
opciones(si_no, lista_p, D), como los demás; aquí solo se juntan, en el orden en que se leen."""
from . import acuicultura, bosque, conservera, litoral, silvicultura
from . import agroindustria, agronomia, despensa_campo, huerto, sanidad_cultivos      # la parcela y lo que se hace con la cosecha
from . import agua_campo, certificacion_campo, registro_productos      # el agua y el tiempo, el cuaderno y los sellos
from . import caza_furtiva, caza_mayor, encargos_caza, ocio, rastreo_caza
from . import campo_conflictos, campo_crimen, campo_vida, ganaderia
from . import apicultura, ganado_aprovecha, riesgos_campo     # las colmenas, aprovechar el ganado y los riesgos de las faenas
from . import emergencias_campo, maquinaria_campo, servicios_rurales     # la maquinaria, el voluntariado y las emergencias del pueblo


def opciones(si_no, lista_p, D):
    """Las opciones de la sección, en su orden."""
    ops = []
    ops += acuicultura.opciones(si_no, lista_p, D)              # el estanque de engorde de la lonja
    ops += conservera.opciones(si_no, lista_p, D)               # el ahumadero y las conservas de pescado
    ops += litoral.opciones(si_no, lista_p, D)                  # el marisco con permiso, las algas y la salina
    ops += bosque.opciones(si_no, lista_p, D)                   # la parcela forestal: árboles, tala, serrería e incendios
    ops += silvicultura.opciones(si_no, lista_p, D)             # lo que dan los árboles sin talarlos, lo que se elabora y las plagas
    ops += agronomia.opciones(si_no, D)                      # el silo de grano, la calidad y los pedidos mayoristas
    ops += sanidad_cultivos.opciones(lista_p, si_no, D)      # el suelo y las plagas de la parcela, y la ayuda de buenas prácticas
    ops += huerto.opciones(si_no, D)                         # el huerto y los frutales de la granja
    ops += agroindustria.opciones(si_no, D)                  # el obrador de la granja
    ops += registro_productos.opciones(si_no, D)             # el cuaderno de campo
    ops += certificacion_campo.opciones(si_no, lista_p, D)   # los sellos, la inspección y lo fresco que se estropea
    ops += agua_campo.opciones(si_no, lista_p, D)            # el agua de riego de la parcela, la sequía, las heladas y el granizo
    ops += despensa_campo.opciones(lista_p, D)               # lo de tu granja en casa, en los restaurantes, en la casa rural y en el compost
    ops += ganaderia.opciones(si_no)                    # la ganadería de la granja, el pastoreo, el perro pastor y la retirada de los medicamentos
    ops += maquinaria_campo.opciones(lista_p)           # el tractor y la cosechadora de la granja
    ops += ganado_aprovecha.opciones(si_no)             # las pieles, el despiece, el compost, el heno, el pienso de tu trigo y el biogás
    ops += apicultura.opciones(lista_p)                 # las colmenas, la miel y la polinización
    ops += riesgos_campo.opciones(lista_p)              # los golpes de calor, las garrapatas, los cortes, las coces, la brucelosis y las picaduras
    ops += campo_vida.opciones(si_no, lista_p)          # la vida rural y las casas rurales
    ops += servicios_rurales.opciones(si_no)            # el voluntariado del pueblo, en la cooperativa
    ops += emergencias_campo.opciones(lista_p)          # las emergencias del campo, con su aviso
    ops += campo_conflictos.opciones(lista_p)           # los cuatreros, los jabalíes y robar ganado
    ops += campo_crimen.opciones(lista_p)               # los delitos del campo
    ops += ocio.opciones_caza(si_no)                             # la calidad de las piezas y el despiece en la caseta
    ops += rastreo_caza.opciones(si_no)                          # el rastreo, con el perro del coto o el tuyo
    ops += caza_mayor.opciones(si_no, lista_p)                   # los animales jefe, las batidas, las embestidas, los trofeos y los guisos
    ops += encargos_caza.opciones(si_no)                         # los encargos del coto y la patrulla contra furtivos
    ops += caza_furtiva.opciones(lista_p)                        # la caza furtiva y su mercado negro
    return ops
