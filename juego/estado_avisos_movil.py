"""Lo que guardan del protagonista las mecánicas del móvil y de sus avisos: los últimos movimientos de tu dinero
(j.movimientos, dinero_movimientos.py) y lo que has contestado en «Por contestar» (j.contestado, por_contestar.py).

Las claves van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las lee vacías."""
from .subsistemas import Estado


class EstadoMovimientos(Estado):
    CAMPOS = (("lista", "dm_lista", []),)              # [{"dia", "hora", "mano", "banco", "veces", "c"?, "l"?, "m"?, "f"?}], el último al final


class EstadoContestado(Estado):
    CAMPOS = (("hecho", "pc_hecho", {}),               # {clave de una petición: día en que se contestó}
              ("tonos", "pc_tonos", {}),             # {"urgente": sonido, "contestar": sonido}: los que has elegido (avisar.py)
              ("fiesta", "pc_fiesta", {}))             # {"id", "dia", "pid"}: la fiesta a la que tu pareja quería ir
