"""j.maquinaria_campo (maquinaria_campo.py): las máquinas de tu granja, su gasóleo, su estado y sus alquileres.

Las claves del guardado llevan el prefijo mq_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoMaquinariaCampo(Estado):
    """Lo que se guarda de la maquinaria agrícola."""
    CAMPOS = (("maquinas", "mq_maquinas", {}),          # {id: {"estado": 0-100, "gasoil": litros, "averiada": bool, "alquiler": {"dias", "hechos"}}}
              ("aviso_gastos", "mq_aviso_gastos", False),     # ya se ha dicho que los gastos fijos dejan el banco en números rojos
              ("stats", "mq_stats", {}))                # lo comprado, alquilado, cobrado, averiado, reparado y vendido
