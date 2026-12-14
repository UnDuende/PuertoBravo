"""Lo que naturaleza.py guarda del protagonista, en j.naturaleza: el cuaderno de campo (qué animales has visto y cuántas
veces, y el día de la primera), y cuántos paseos llevas.

Las claves llevan delante nat_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las
lee como una partida nueva, con el cuaderno en blanco."""
from .subsistemas import Estado


class EstadoNaturaleza(Estado):
    CAMPOS = (("vistos", "nat_vistos", {}),            # {animal: veces que lo has visto}
              ("primero", "nat_primero", {}),          # {animal: día en que lo viste por primera vez}
              ("paseos", "nat_paseos", 0),             # paseos, ratos de escuchar y esperas para observar
              ("completo", "nat_completo", False))     # ya se dijo que el cuaderno está completo
