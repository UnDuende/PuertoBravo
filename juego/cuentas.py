"""Lo que llevas encima y lo que tienes en el banco: el punto por donde pasa todo el dinero.

Más de cien sitios del juego cambian j.dinero y j.banco directamente. Aquí las dos cuentas siguen siendo números sueltos del
jugador, y se guardan igual, pero cada cambio se le cuenta a quien lo esté escuchando (dinero_movimientos.py), con el
módulo del que viene. Sin nadie escuchando (el editor, un jugador recién creado) no pasa nada."""
import sys
import weakref

_OYENTES = weakref.WeakKeyDictionary()                       # {jugador: WeakMethod}: ni el jugador ni la partida se quedan en memoria por esto


def escuchar(jugador, metodo):
    """metodo(cuenta, cuanto, origen) se llama en cada cambio de ese jugador. Solo hay uno por jugador: el último."""
    _OYENTES[jugador] = weakref.WeakMethod(metodo)


def oyente(jugador):
    r = _OYENTES.get(jugador)
    return r() if r is not None else None


DE_PASO = ("pagar", "dar_dinero", "pagar_sin_fiar")            # cobran por cuenta de quien las llama: el origen es él


def origen(marco, de_paso=DE_PASO, tope=12):
    """De dónde viene un cambio: (módulo de juego/, función, motivo dicho al llamar a dar_dinero). Sin módulo del juego
    detrás, vacío."""
    motivo = ultimo = ""
    while marco is not None and tope > 0:
        paquete, _, modulo = str(marco.f_globals.get("__name__", "")).rpartition(".")
        funcion = marco.f_code.co_name
        if paquete != "juego":
            return ultimo, "", motivo
        if funcion not in de_paso:
            return modulo, funcion, motivo
        ultimo = modulo
        if funcion == "dar_dinero" and not motivo:
            motivo = str(marco.f_locals.get("motivo") or "")
        marco = marco.f_back
        tope -= 1
    return ultimo, "", motivo


class Cuenta:
    """Un atributo del jugador que es dinero. El número vive en el propio jugador, con su nombre de siempre."""

    def __init__(self, nombre):
        self.nombre = nombre

    def __get__(self, jugador, clase=None):
        if jugador is None:
            return self
        try:
            return jugador.__dict__[self.nombre]
        except KeyError:
            raise AttributeError(self.nombre) from None

    def __set__(self, jugador, valor):
        antes = jugador.__dict__.get(self.nombre, valor)
        jugador.__dict__[self.nombre] = valor
        if valor == antes:
            return
        avisar = oyente(jugador)
        if avisar is not None:
            avisar(self.nombre, valor - antes, origen(sys._getframe(1)))
