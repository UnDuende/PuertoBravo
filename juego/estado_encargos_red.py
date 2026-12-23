"""Lo que los encargos entre jugadores (encargos_red.py) guardan del jugador, en j.encargos_red: los números de los últimos pagos
que ha cobrado en un servidor. El servidor los lee del personaje guardado para saber que ya están, y si vuelve a mandar uno
porque se cortó la conexión, no se cobra otra vez."""
from .subsistemas import Estado


class EstadoEncargosRed(Estado):
    CAMPOS = (("cobrados", "encargos_cobrados", []),)
