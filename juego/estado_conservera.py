"""j.conservera (conservera.py): la pesca que tienes curándose y lo que llevas curado."""
from .subsistemas import Estado


class EstadoConservera(Estado):
    """Lo que se guarda del ahumadero: las tandas que esperan y cuánto has curado."""
    CAMPOS = (("tandas", "cv_tandas", []),      # [{"lugar": id, "receta": id, "piezas": [capturas], "listo": minuto del juego}]
              ("stats", "cv_stats", {}))        # {"procesados": piezas, "valor": euros}
