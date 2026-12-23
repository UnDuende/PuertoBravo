"""Un bus de eventos sencillo, para que una mecánica reaccione a otra sin llamarla directamente (issue 102, 1.8.5).

Cada partida tiene el suyo, en p.eventos. Quien quiere enterarse de algo se apunta con escuchar(), y quien lo provoca lo
avisa con emitir(). Así, por ejemplo, la lotería no necesita que el reloj sepa que existe: escucha «tiempo» y ya está.

Los eventos que emite la partida (añade aquí los nuevos, con lo que llevan):

    tiempo       cada vuelta del reloj del juego, con minutos= (los minutos del juego que han pasado) y dt= (los
                 segundos de verdad, para lo que va al ritmo del jugador: las ventanillas, el desarme...).
    dia_nuevo    al pasar la medianoche, también durmiendo y en un servidor, con dia= (el día que empieza).
    pasar_horas  al pasar horas de golpe sin jugar (dormir, esperar, comer, el hospital...), con horas= y dormir=; solo
                 sin conexión, porque en un servidor el reloj es de todos (Partida.pasar_horas).
    epoca_cambia al cruzar de una época a otra (epocas.al_cambiar_mapa), con antes= y despues= (el año, o None para hoy) y
                 textos= (la lista de lo que dirá la voz al llegar, a la que se puede añadir una frase).
    dicho        cada frase que dice la voz, también en los menús, con texto= (tal como se dice). Lo emite movil_vivo.py.
    claxon       al tocar el claxon al volante (la H), con veh= (el vehículo).
    evento       cada evento público del vigía (vigia.py, 1.8.6), con cual= (su nombre: hora, llueve, entra_lugar, detenido...,
                 la lista entera en vigia.EVENTOS) y datos= (lo que lleva). Lo escuchan las reglas del mundo (reglas.py), que
                 también lanzan los suyos propios por aquí. Cada evento público se emite además con su propio nombre.

Un error en quien escucha no se esconde: sale igual que si se le hubiera llamado directamente.
"""


class Eventos:
    def __init__(self):
        self._oyentes = {}

    def escuchar(self, nombre, funcion):
        """Apunta `funcion` al evento `nombre`. Se la llama con los datos del evento como argumentos con nombre."""
        lista = self._oyentes.setdefault(nombre, [])
        if funcion not in lista:
            lista.append(funcion)

    def dejar(self, nombre, funcion):
        """Deja de escuchar."""
        lista = self._oyentes.get(nombre) or []
        if funcion in lista:
            lista.remove(funcion)

    def oyentes(self, nombre):
        return list(self._oyentes.get(nombre) or [])

    def emitir(self, nombre, **datos):
        """Avisa a todos los que escuchan `nombre`, en el orden en que se apuntaron."""
        for funcion in list(self._oyentes.get(nombre) or []):
            funcion(**datos)
