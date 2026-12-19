"""j.servicios_rurales (servicios_rurales.py): cuándo hiciste cada labor del voluntariado del pueblo y cuántas llevas.

Las claves del guardado llevan el prefijo sr_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoServiciosRurales(Estado):
    """Lo que se guarda del voluntariado del pueblo."""
    CAMPOS = (("ultimos", "sr_ultimos", {}),     # {id de la labor: día en que se hizo}
              ("stats", "sr_stats", {}))         # labores en total y de cada una
