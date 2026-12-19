"""j.despensa_campo (despensa_campo.py): la cesta de la granja y lo que se lleva a los restaurantes."""
from .subsistemas import Estado


class EstadoDespensaCampo(Estado):
    """Lo que se guarda de la despensa campestre. Las claves llevan el prefijo dc_."""
    CAMPOS = (("rest_dia", "dc_rest_dia", -1),          # el día del último reparto a un restaurante
              ("rest_hecho", "dc_rest_hecho", 0),       # unidades de granja servidas ese día (tope diario)
              ("stats", "dc_stats", {}))                # unidades llevadas a casa y vendidas a restaurantes