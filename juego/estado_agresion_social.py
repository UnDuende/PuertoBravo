"""Lo que agresion_social.py guarda del protagonista, en j.agresion_social: quién de tu vida social murió a tus manos y
quién te tiene miedo porque le atacaste.

Las claves llevan delante ags_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las
lee como una partida nueva."""
from .subsistemas import Estado


class EstadoAgresionSocial(Estado):
    CAMPOS = (("muertos", "ags_muertos", {}),            # {id: {"nombre", "dia"}}: ya no está en tu vida social
              ("miedo", "ags_miedo", {}))                # {id: día en que le atacaste}: no quiere saber nada de ti
