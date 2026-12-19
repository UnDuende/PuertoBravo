"""j.ganaderia (ganaderia.py): el ganado de tu granja, el pienso, lo que da, la carne, el estiércol, el seguro y la ayuda.

Las claves del guardado llevan el prefijo gb_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoGanaderia(Estado):
    """Lo que se guarda de la ganadería."""
    CAMPOS = (("rebano", "gb_rebano", {}),              # {especie: {"adultos", "crias": [días que faltan], "gestantes": [días], "salud", "hambre", "enfermo"}}
              ("pienso", "gb_pienso", 0.0),             # kilos de pienso en el almacén
              ("productos", "gb_productos", {}),        # {especie: lo que ha dado y no se ha vendido}
              ("carne", "gb_carne", {}),                # {especie: kilos en la cámara}
              ("despojos", "gb_despojos", {}),          # {especie: kilos de despojos sin vender}
              ("calidad", "gb_calidad", {}),            # {especie: {"buena": cantidad, "excelente": cantidad}}
              ("brotes", "gb_brotes", {}),              # {especie: {"id", "dias", "enfermos"}}
              ("vacuna", "gb_vacuna", {}),              # {especie: días de protección que quedan}
              ("retirada", "gb_retirada", {}),          # {especie: día en que acaba su periodo de retirada tras un tratamiento}
              ("cuarentena", "gb_cuarentena", False),   # sin brotes nuevos, pero se da algo menos
              ("estiercol", "gb_estiercol", 0.0),       # kilos de estiércol
              ("ultimo", "gb_ultimo", -1),              # el último día pasado por el ganado
              ("pasto", "gb_pasto", -1),                # el último día que salió a pastar
              ("seguro", "gb_seguro", False),           # el seguro agrario del ganado
              ("seguro_dia", "gb_seguro_dia", -1),      # el día del alta: la cuota se paga cada siete
              ("ayuda", "gb_ayuda", ""),                # la temporada de la última ayuda por cabeza pedida
              ("aviso", "gb_aviso", {}),                # {"pienso": día}: para no repetir el aviso cada día
              ("stats", "gb_stats", {}))                # lo comprado, vendido, nacido, sacrificado y perdido
