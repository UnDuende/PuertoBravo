"""Los turnos de la voz: con prisa, lo urgente primero (Opciones, Voz, «Lo importante primero»).

Con la opción en no, que es lo de serie, no hace nada: cada aviso va al lector en cuanto llega, como siempre. Con ella,
mientras hay prisa (al conducir, en una persecución o en una pelea), cada aviso tiene su prioridad (Partida.decir y
App.decir, prioridad=):

- urgente: lo que tienes delante, el peligro. Se dice en el acto y corta lo que no lo sea. Dos urgentes no se cortan.
- normal: espera a que acabe lo que se está diciendo. No se pierde nunca: si no hay hueco, al rato se dice igual. Si un
  aviso urgente lo corta casi al empezar, se vuelve a decir después.
- secundario: espera a que haya un hueco de silencio. Si tarda demasiado, ya no vale y se queda solo en el historial.

Lo que contesta a una tecla tuya se dice siempre al momento. Todo lo que llega está ya en el historial (voz.py lo guarda
antes de pedir turno), así que esperar o caducar nunca lo pierde. El juego no sabe cuándo acaba de hablar un lector de
pantalla: se calcula por lo largo de la frase; con la voz de Windows, se le pregunta."""
import time

from .ajustes import Ajustes

ORDEN = {"urgente": 0, "normal": 1, "secundario": 2}
# Lo que se da por hecho según el canal, si quien avisa no dice otra cosa: el GPS y los cruces son la carretera; la radio
# de la policía cuenta lo que hacen otros.
POR_CANAL = {"gps": "urgente", "cruces_gps": "urgente", "policia": "secundario"}
SOLO_ULTIMO = ("gps", "cruces_gps", "cruces")      # de estos solo vale el último: el cruce de antes ya ha pasado

AJ = Ajustes("voz_avisos", {
    "letras_segundo": 18, "frase_minima": 0.6, "normal_espera": 6, "secundario_caduca": 12, "secundario_silencio": 0.8,
    "cerca_metros": 40, "velocidad_prisa": 3, "peligro_metros": 40, "repetir_segundos": 4,
}, cero=("normal_espera", "secundario_caduca", "secundario_silencio", "cerca_metros", "velocidad_prisa", "peligro_metros", "repetir_segundos"))


class Aviso:
    __slots__ = ("texto", "prioridad", "canal", "t", "vuelve")

    def __init__(self, texto, prioridad, canal, t, vuelve=False):
        self.texto, self.prioridad, self.canal, self.t, self.vuelve = texto, prioridad, canal, t, vuelve

    @property
    def orden(self):
        return ORDEN[self.prioridad]


class Turnos:
    """La cola de una Voz. `hablar(texto, interrumpir)` lo dice de verdad; `estado()` dice cómo está el juego: «fuera» (sin
    partida), «pausa» (un menú encima de la partida), «calma» o «prisa». Lo pone la partida (avisos_voz.py)."""

    def __init__(self, voz):
        self.voz = voz
        self.reloj = time.monotonic
        self.estado = lambda: "fuera"
        self.cola = []
        self.actual = None                       # el Aviso que se está diciendo
        self.empezo = self.hasta = self.urgente_hasta = -1e9

    def activos(self):
        cfg = getattr(self.voz, "cfg", None)
        return cfg is not None and cfg["voz_prioridad"] != "no"

    def hablando(self):
        seguro = self.voz.hablando()             # la voz de Windows lo sabe; de un lector, se calcula
        return self.reloj() < self.hasta if seguro is None else seguro

    def _decir(self, aviso, interrumpir=False):
        ahora = self.reloj()
        dura = max(AJ("frase_minima"), len(aviso.texto) / AJ("letras_segundo"))
        libre = interrumpir or ahora >= self.hasta
        self.empezo = ahora if libre else self.hasta
        self.hasta = self.empezo + dura
        self.actual = aviso
        if aviso.prioridad == "urgente":
            self.urgente_hasta = self.hasta
        self.voz.hablar(aviso.texto, interrumpir)

    def poner(self, texto, interrumpir, prioridad, canal):
        """Un aviso que llega. Lo dice ahora, si le toca, o lo deja en la cola."""
        ahora = self.reloj()
        if prioridad == "normal":
            prioridad = POR_CANAL.get(canal, "normal")
            if interrumpir:                      # lo que contesta a una tecla tuya
                return self._decir(Aviso(texto, "normal", canal, ahora, True), True)
        aviso = Aviso(texto, prioridad, canal, ahora)
        estado = self.estado()
        if estado in ("fuera", "pausa") or (estado == "calma" and not self.cola):
            return self._decir(aviso, interrumpir)
        if canal in SOLO_ULTIMO:
            self.cola = [x for x in self.cola if x.canal != canal]
        hablando = self.hablando()
        if prioridad == "urgente":
            if hablando and ahora < self.urgente_hasta:
                self.cola.append(aviso)
                return
            cortado = self.actual if hablando else None
            if cortado is not None and cortado.prioridad == "normal" and not cortado.vuelve and ahora - self.empezo < (self.hasta - self.empezo) / 2:
                cortado.vuelve = True            # se cortó casi al empezar: se dice otra vez, una sola
                self.cola.insert(0, cortado)
            return self._decir(aviso, hablando)
        self.cola.append(aviso)
        self.paso()

    def paso(self):
        """En cada fotograma: el siguiente de la cola, si hay hueco."""
        if not self.cola:
            return
        estado = self.estado()
        ahora = self.reloj()
        if estado == "fuera":                    # se acabó la partida: lo suyo está en el historial
            self.cola = []
            return
        self.cola = [x for x in self.cola if x.prioridad != "secundario" or ahora - x.t <= AJ("secundario_caduca")]
        if estado == "pausa" or not self.cola:
            return
        if not self.activos():
            pendientes, self.cola = self.cola, []
            for x in pendientes:
                self._decir(x)
            return
        siguiente = min(self.cola, key=lambda x: (x.orden, x.t))
        tarde = next((x for x in self.cola if x.prioridad == "normal" and ahora - x.t >= AJ("normal_espera")), None)
        if self.hablando():
            if tarde is None or self.hasta - ahora > AJ("normal_espera"):
                return
            siguiente = tarde                    # ha esperado bastante: detrás de lo que suena, sin cortarlo
        elif tarde is not None and siguiente.prioridad != "urgente":
            siguiente = tarde
        elif siguiente.prioridad == "secundario" and ahora - self.hasta < AJ("secundario_silencio"):
            return
        self.cola.remove(siguiente)
        self._decir(siguiente)
