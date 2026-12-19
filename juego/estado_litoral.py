"""j.litoral (litoral.py): tu permiso de marisqueo, lo que has sacado del litoral y tus eras de la salina."""
from .subsistemas import Estado


class EstadoLitoral(Estado):
    """Lo que se guarda del litoral."""
    CAMPOS = (("permiso", "lt_permiso", -1),          # el día en que sacaste el permiso de marisqueo (-1: nunca)
              ("sacado", "lt_sacado", {}),            # {marisco: último día que sacaste su cupo}
              ("brutos", "lt_brutos", {}),            # {marisco o algas: kilos que tienes}
              ("productos", "lt_productos", {}),      # {receta: unidades elaboradas}
              ("eras", "lt_eras", []),                # el día en que estará lista la sal de cada era alquilada
              ("sal", "lt_sal", 0.0),                 # kilos de sal rastrillada
              ("flor", "lt_flor", 0.0),               # kilos de flor de sal
              ("stats", "lt_stats", {}))              # kilos, sal, golpes de mar y euros
