"""j.recursos_rurales_extra: ostras, carpa, anguila, trufa, avellanas, piñones y mantillo forestal."""
from .subsistemas import Estado


class EstadoRecursosRuralesExtra(Estado):
    CAMPOS = (("marisco_extra", "rre_marisco_extra", {}),
              ("bosque_extra", "rre_bosque_extra", {}),
              ("calidad_agua", "rre_calidad_agua", 100),
              ("trampas_retiradas", "rre_trampas_retiradas", 0),
              ("stats", "rre_stats", {}))
