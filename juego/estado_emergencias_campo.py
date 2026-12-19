"""j.emergencias_campo (emergencias_campo.py): el aviso de emergencia del campo que hay ahora y cuántas veces has acudido.

Las claves del guardado llevan el prefijo emc_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoEmergenciasCampo(Estado):
    """Lo que se guarda de las emergencias del campo."""
    CAMPOS = (("aviso", "emc_aviso", {}),         # {"id": emergencia, "dia": día del aviso}
              ("stats", "emc_stats", {}))         # las veces que has acudido y las que salieron bien
