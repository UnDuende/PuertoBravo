"""j.despensa_campo (despensa_campo.py): lo que vendes a los restaurantes cada día, el compostador y las catas."""
from .subsistemas import Estado


class EstadoDespensaCampo(Estado):
    """Lo que se guarda de la despensa del campo. Las claves llevan el prefijo dc_."""
    CAMPOS = (("rest_dia", "dc_rest_dia", -1),          # el día de la última venta a un restaurante
              ("rest_hecho", "dc_rest_hecho", 0),       # unidades vendidas ese día (para el tope diario)
              ("compost", "dc_compost", 0.0),           # kilos de compost en el compostador de la granja
              ("cata_dia", "dc_cata_dia", -999),        # el día de la última cata en tu casa rural
              ("stats", "dc_stats", {}))                # lo llevado a casa, lo vendido, los desayunos, las catas y el compost
