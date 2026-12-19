"""j.encargos_caza (encargos_caza.py): el encargo del coto, su avance, su plazo y las rondas contra furtivos."""
from .subsistemas import Estado


class EstadoEncargosCaza(Estado):
    """Lo que se guarda de los encargos de caza: el contrato activo, lo cobrado y las rondas."""
    CAMPOS = (("contrato", "ec_contrato", ""),        # id del encargo activo, vacío si no hay
              ("progreso", "ec_progreso", 0),          # piezas válidas entregadas al encargo
              ("dia_limite", "ec_limite", -1),         # día en que vence el encargo
              ("ultima_ronda", "ec_ronda", -1),        # día de la última ronda contra furtivos
              ("stats", "ec_stats", {}))               # {"aceptados": n, "cumplidos": n, "fallidos": n, "furtivos": n}