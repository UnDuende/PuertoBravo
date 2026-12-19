"""j.bosque (bosque.py): tu parcela forestal, sus árboles y la madera que tienes en el patio de la cooperativa."""
from .subsistemas import Estado


class EstadoBosque(Estado):
    """Lo que se guarda de tu bosque."""
    CAMPOS = (("parcela", "bs_parcela", False),          # si tienes la parcela forestal
              ("rodales", "bs_rodales", {}),             # {especie: {"adultos": para cortar, "jovenes": [días que les faltan]}}
              ("troncos", "bs_troncos", {}),             # {especie: kilos de troncos en el patio}
              ("tablones", "bs_tablones", {}),           # {especie: kilos de tablones}
              ("ultimo", "bs_ultimo", -1),               # el último día que ha pasado por el bosque
              ("desbrozado", "bs_desbrozado", -1),       # el último día que la desbrozaste
              ("talados", "bs_talados", {}),             # {"dia": día, "n": árboles talados ese día}
              ("stats", "bs_stats", {}))                 # plantados, talados, quemados y euros
