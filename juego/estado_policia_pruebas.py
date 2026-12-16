"""Lo que policia_pruebas.py guarda del protagonista, en j.policia_pruebas: las pruebas que llevas encima para entregar en
la comisaría (lo que soltaron los caídos y lo que quitaste al desarmar, estando de servicio) y cuántas has entregado.

Las claves llevan delante ppr_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las
lee como una partida nueva."""
from .subsistemas import Estado


class EstadoPoliciaPruebas(Estado):
    CAMPOS = (("bolsa", "ppr_bolsa", []),                # [{"tipo": arma | objeto | dinero, "id", "nombre", "valor"}]
              ("entregadas", "ppr_entregadas", 0))       # las pruebas que has entregado en toda la partida
