"""j.maquinaria_campo (maquinaria_campo.py): las máquinas de la granja, su gasóleo, estado y alquileres.

Las claves del guardado llevan el prefijo mq_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoMaquinariaCampo(Estado):
    """Lo que se guarda de la maquinaria agrícola."""
    CAMPOS = (("maquinas", "mq_maquinas", {}),     # {id: {"estado": %, "gasoil": litros, "averiada": bool, "alquiler": {"dias", "hechos"}}}
              ("stats", "mq_stats", {}))           # lo comprado, alquilado, averiado, reparado y vendido