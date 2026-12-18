"""j.agronomia (agronomia.py): el silo de grano, los lotes por calidad y los pedidos mayoristas."""
from .subsistemas import Estado


class EstadoAgronomia(Estado):
    """Lo que se guarda del silo: kilos por cultivo y calidad, pedidos del día y estadísticas."""
    CAMPOS = (
        ("silo", "ag_silo", {}),          # {cultivo: {calidad: kilos}}
        ("pedidos", "ag_pedidos", {}),    # {"dia": día, "items": [pedidos]}
        ("stats", "ag_stats", {"guardados": 0, "kilos_guardados": 0, "pedidos": 0, "euros_pedidos": 0, "euros_silo": 0}),
    )