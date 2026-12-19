"""j.campo_crimen y j.campo_conflictos: lo malo del campo, lo que le pasa a tu granja y lo que haces tú fuera de la ley."""
from .subsistemas import Estado


class EstadoCampoConflictos(Estado):
    """campo_conflictos.py: los cuatreros, los jabalíes y lo que robas tú. Las claves llevan el prefijo cc_."""
    CAMPOS = (("rastro", "cc_rastro", 0),            # el día en que se vio rondar a los cuatreros (vendrán pronto)
              ("guardia", "cc_guardia", -1),         # la noche en que haces guardia en la granja
              ("robo", "cc_robo", {}),               # el último robo de ganado: {"dia", "especie", "n", "denunciado", "recupera"}
              ("cerca", "cc_cerca", False),          # el pastor eléctrico contra los jabalíes
              ("ultima", "cc_ultima", {}),           # {actividad: día} de la última vez
              ("stats", "cc_stats", {}))


class EstadoCampoCrimen(Estado):
    """campo_crimen.py: los delitos del campo. Las claves llevan el prefijo ck_."""
    CAMPOS = (("inspeccion", "ck_inspeccion", {}),   # la inspección que te ha pillado y espera respuesta: {"dia", "multa", "puntos", "delito"}
              ("engorde", "ck_engorde", {}),         # {especie: día hasta el que lleva anabolizantes}
              ("soborno", "ck_soborno", -9999),      # el día del último soborno
              ("ultima", "ck_ultima", {}),           # {actividad: día} de la última vez
              ("stats", "ck_stats", {}))
