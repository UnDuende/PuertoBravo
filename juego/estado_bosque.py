"""j.bosque (bosque.py): la parcela forestal, los árboles, los troncos y los tablones."""
from .subsistemas import Estado


class EstadoBosque(Estado):
    """Lo que se guarda de tu bosque: si tienes parcela, los árboles por especie y la madera sin vender."""
    CAMPOS = (("parcela", "bs_parcela", False),          # si ya compraste la parcela forestal
              ("rodales", "bs_rodales", {}),             # {especie: {"adultos": n, "jovenes": [días que faltan]}}
              ("troncos", "bs_troncos", {}),             # {especie: kilos de troncos}
              ("tablones", "bs_tablones", {}),           # {especie: kilos de tablones ya aserrados}
              ("ultimo", "bs_ultimo", -1),               # el último día pasado por el bosque
              ("aviso", "bs_aviso", {}),                 # {"incendio": día}: para no repetir avisos
              ("stats", "bs_stats", {}))                 # plantados, talados y vendidos