"""Lo que queda a deber de una multa o una sanción que no te llega para pagar: una sola regla para todo el juego.

Con los impuestos y las facturas (honrado.py), lo que falta se apunta como deuda atrasada, con su recargo, y se cobra
con las próximas facturas (si no hay para pagarla, llega el embargo, como con cualquier otra deuda). Sin impuestos ni
facturas no hay quien la cobre: no se apunta, pero los vecinos se enteran (baja tu prestigio). La frase dice en cada
caso lo que pasa de verdad.
"""
from .formato import euros
from .i18n import tr
from . import honrado


def apuntar(p, falta):
    """Apunta lo que falta y devuelve la frase que lo explica (con espacio delante), o "" si no falta nada."""
    falta = int(falta)
    if falta <= 0:
        return ""
    p.cambiar_ciudadania(-1.0)
    if p.hon_impuestos():
        p.hon()["deuda"] += int(falta * (1.0 + honrado.AJ("recargo") / 100.0))
        return " " + tr("No te llega: quedan {e} a deber, que se cobran con recargo junto a las próximas facturas. Lo ves en el móvil, en Vida, reputación y consecuencias.").format(e=euros(falta))
    return " " + tr("No te llega: faltan {e}. Nadie te los va a cobrar, pero los vecinos se enteran y tu prestigio baja.").format(e=euros(falta))
