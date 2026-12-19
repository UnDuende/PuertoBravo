"""j.servicios_rurales (servicios_rurales.py): cuándo hiciste cada labor de voluntariado y cuántas llevas.

Las claves del guardado llevan el prefijo sr_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoServiciosRurales(Estado):
    """Lo que se guarda de los servicios rurales."""
    CAMPOS = (("ultimos", "sr_ultimos", {}),     # {id del servicio: día en que se hizo}
              ("stats", "sr_stats", {}))         # labores totales y por servicio