"""j.conservera (conservera.py): la pesca que tienes curándose y lo que llevas curado."""
from .subsistemas import Estado


class EstadoConservera(Estado):
    """Lo que se guarda del ahumadero: las tandas que esperan y cuánto has curado. Las claves llevan el prefijo ah_."""
    CAMPOS = (("tandas", "ah_tandas", []),      # [{"lugar": id, "receta": id, "piezas": [capturas], "listo": minuto del juego}]
              ("stats", "ah_stats", {}))        # {"procesados": piezas, "valor": euros}
