"""Lo que prestigio_vivo.py guarda del protagonista, en j.prestigio: lo que pasa de 100 y cuándo hiciste la última buena obra.

Las claves llevan delante pv_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las
lee como una partida nueva, sin nada por encima de 100 y con las buenas obras recién hechas."""
from .subsistemas import Estado


class EstadoPrestigio(Estado):
    CAMPOS = (("sobre", "pv_sobre", 0.0),               # el prestigio que pasa de 100; j.ciudadania se queda en 100
              ("ultimo_bueno", "pv_ultimo_bueno", -1),  # el día de la última buena obra; -1, todavía no se ha mirado
              ("olvido_avisado", "pv_olvido_avisado", False),   # ya se dijo que los vecinos empiezan a olvidar
              ("sobre_avisado", "pv_sobre_avisado", False))     # ya se dijo que has pasado de 100
