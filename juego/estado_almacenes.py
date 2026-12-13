"""Lo que la gestión de stock de tus negocios guarda del protagonista, en j.almacenes (gestion_locales.py,
almacenes_locales.py, lotes_almacenes.py y produccion_legal.py).

Las claves llevan delante alm_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las
lee como una partida nueva, sin políticas, sin almacenes y con la caja común vacía. El dinero de la reserva de cada
negocio no está aquí: es la caja del propio negocio (j.cajas), la misma de «Vas tú a recogerlo»."""
from .subsistemas import Estado


class EstadoAlmacenes(Estado):
    CAMPOS = (("politicas", "alm_politicas", {}),          # {id del negocio: {"activa", "minimo", "objetivo", "tope_diario", "reserva"}}
              ("gastos", "alm_gastos", {}),                # {id del negocio: [día, euros gastados ese día por el encargado]}
              ("incidencias", "alm_incidencias", {}),      # {id del negocio: motivo de lo último que no se pudo pedir}
              ("caja", "alm_caja", 0),                     # la caja común de los negocios, en euros
              ("almacenes", "alm_almacenes", {}),          # {id de la localidad: {"capacidad", "stock": {sección: n}, "minimos", "avisados"}}
              ("vehiculos", "alm_vehiculos", {}),          # {id de la localidad: [número de tus vehículos asignados al reparto]}
              ("fletes", "alm_fletes", {}),                # {id de tu mensajería: fletes cobrados a tus locales, a liquidar a medianoche}
              ("limpieza_umbral", "alm_limpieza_umbral", {}),  # {id del negocio: por debajo de cuánto limpia el encargado}
              ("limpieza_ultima", "alm_limpieza_ultima", {}),  # {id del negocio: el último día en que se limpió a fondo}
              ("limpieza_avisos", "alm_limpieza_avisos", {}),  # {id del negocio: por qué no se limpió anoche}
              ("produccion", "alm_produccion", {}))        # {id de la planta: {"dia": la última noche que lo intentó, "ok": si produjo}}
