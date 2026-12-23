"""Lo que guardan los sucesos por fases (sucesos_fases.py) y las acciones de los sitios (acciones_lugar.py)."""
from .subsistemas import Estado


class EstadoSucesosFases(Estado):
    """j.sucesos_fases: los sucesos en marcha, cuándo acabó cada uno y cuántas veces ha pasado."""
    CAMPOS = (("activos", "sf_activos", {}),         # {suceso: {"fase": número desde 0, "desde": día, "hasta": día en que pasa a la siguiente}}
              ("ultimo", "sf_ultimo", {}),           # {suceso: el día en que acabó}
              ("veces", "sf_veces", {}))


class EstadoAccionesLugar(Estado):
    """j.acciones_lugar: cuándo y cuántas veces has hecho cada acción, y el dinero que te han dado hoy."""
    CAMPOS = (("ultima", "acl_ultima", {}), ("veces", "acl_veces", {}),
              ("hoy", "acl_hoy", {}))                # {"dia": día, "euros": lo que te han dado}
