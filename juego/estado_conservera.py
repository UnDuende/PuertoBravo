"""j.conservera (conservera.py): el pescado curado y las conservas que haces con tu pesca."""
from .subsistemas import Estado


class EstadoConservera(Estado):
    """Lo que se guarda del ahumadero: cuántas piezas has curado y cuánto valían."""
    CAMPOS = (("stats", "cv_stats", {}),)      # {"procesados": n, "valor": v}