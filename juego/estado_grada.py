"""Lo que la grada del estadio (grada.py) guarda del protagonista, en j.grada: la vuvuzela, el veto y las expulsiones.

Las claves llevan delante gr_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las
lee como una partida nueva, sin vuvuzela y sin veto."""
from .subsistemas import Estado


class EstadoGrada(Estado):
    CAMPOS = (("vuvuzela", "gr_vuvuzela", False),        # tienes una vuvuzela
              ("vetado_hasta", "gr_vetado_hasta", -1),   # el último día en que no puedes entrar al estadio; -1, ninguno
              ("expulsiones", "gr_expulsiones", 0),      # las veces que te han echado del estadio
              ("calle_t", "gr_calle_t", -1))             # el minuto (día por 1440 más la hora) en que se miró la última vez si te dicen algo por la calle
