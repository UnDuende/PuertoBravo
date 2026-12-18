"""j.ganaderia (ganaderia.py): el ganado de tu granja, el pienso, lo que producen, la carne y el estiércol."""
from .subsistemas import Estado


# Las claves del guardado llevan el prefijo gb_ para no chocar con los campos de otras mecánicas.


class EstadoGanaderia(Estado):
    """Lo que se guarda de la ganadería: el rebaño por especie, las provisiones y los productos sin vender."""
    CAMPOS = (("rebano", "gb_rebano", {}),              # {especie: {"adultos", "crias": [días], "salud", "hambre", "enfermo"}}
              ("pienso", "gb_pienso", 0.0),             # raciones de pienso disponibles
              ("productos", "gb_productos", {}),        # {especie: cantidad sin vender}
              ("carne", "gb_carne", {}),                # {especie: kilos en el almacén de la granja}
              ("estiercol", "gb_estiercol", 0.0),       # unidades de estiércol
              ("ultimo", "gb_ultimo", -1),              # el último día pasado por el ganado
              ("aviso", "gb_aviso", {}),                # {"pienso": día}: para no repetir el aviso cada día
              ("stats", "gb_stats", {}))                # lo que llevas comprado, vendido y sacrificado