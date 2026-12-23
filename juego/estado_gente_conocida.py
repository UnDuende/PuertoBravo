"""Lo que gente_conocida.py guarda del protagonista, en j.gente_conocida: el último día que te cruzaste por la calle con
cada persona que conoces.

La clave lleva delante gco_ y va suelta dentro de «jugador», como las de los demás estados: una partida de antes la lee como
una partida nueva."""
from .subsistemas import Estado


class EstadoGenteConocida(Estado):
    CAMPOS = (("vistos", "gco_vistos", {}),)     # {clave de la persona: día}: cada una, como mucho una vez al día
