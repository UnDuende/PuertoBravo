"""j.criptas (criptas.py): cuándo bajaste por última vez a las criptas y lo que llevas hecho allí."""
from .subsistemas import Estado


class EstadoCriptas(Estado):
    CAMPOS = (("ultimo", "cr_ultimo", -1),       # el último día que bajaste
              ("stats", "cr_stats", {}))         # bajadas, piezas, vendidas, donadas y veces que te han pillado
