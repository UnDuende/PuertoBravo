"""Los tres niveles de los avisos del móvil: urgente, por contestar y normal.

- Lo urgente (te roban el coche, atacan un barrio o una sede tuya, van a por tu familia, detienen a los tuyos) y lo que espera
  una respuesta (una invitación, un favor, una llamada con un aviso) tienen cada uno su sonido y su vibración del mando, para
  reconocerlos sin esperar a la frase. Lo demás suena con tu tono, como siempre.
- Qué es urgente y qué pide respuesta lo dicen los datos (sección «clases_aviso»): por la parte del juego que avisa y, si el
  aviso ya tiene un sonido suyo que no conviene cambiar, por el sonido.
- En el móvil, «Avisos urgentes» los reúne mientras no los leas; lo que espera respuesta está en «Por contestar»
  (por_contestar.py).

Quien quiera avisar de algo llama a p.sis.avisador.avisar(texto, nivel). Es la única puerta: suena, vibra, lo dice y queda en
las notificaciones. Los avisos que hacen sonar el móvil a mano pasan también por aquí (al_sonar, desde Partida.son).

Subsistema p.sis.avisador; los tonos elegidos, en j.contestado (estado_avisos_movil.py).
"""
import sys

from . import cuentas
from .ajustes import Ajustes
from .i18n import tr
from .menus import Opcion
from .movil_vivo import NIVELES
from .subsistemas import Subsistema, registrar

MODOS = ("todo", "sonido", "vibracion", "no")
AJ = Ajustes("ajuste_avisos_movil", {
    "volumen": 0.8,
    "urgente_grave": 1.0, "urgente_agudo": 1.0, "urgente_ms": 500,
    "contestar_grave": 0.2, "contestar_agudo": 0.7, "contestar_ms": 220,
}, cero=("urgente_grave", "urgente_agudo", "contestar_grave", "contestar_agudo", "urgente_ms", "contestar_ms"))

# Los sonidos de cada nivel, el de serie primero. Uno que falte en el pack se cambia por el siguiente.
TONOS = {"urgente": (("aviso_urgente", tr("el de urgencia")), ("fp_aviso", tr("tres golpes graves")), ("agenda_aviso", tr("campanilla")), ("timbre", tr("timbre"))),
         "contestar": (("aviso_contestar", tr("el de contestar")), ("agenda_aviso", tr("campanilla")), ("red_notificacion", tr("burbuja")), ("timbre", tr("timbre")))}
_CLASES = {"avisos": {}, "sonidos": {}}
_DE_PASO = ("son", "mv_al_sonar", "al_sonar", "sonar_y_decir", "avisar", "nivel_de")


def configurar(d):
    avisos, sonidos = {}, {}
    for x in d.get("clases_aviso") or []:
        if isinstance(x, dict) and x.get("id") in NIVELES:
            avisos.update({str(a): x["id"] for a in x.get("avisos") or []})
            sonidos.update({str(s): x["id"] for s in x.get("sonidos") or []})
    _CLASES.update(avisos=avisos, sonidos=sonidos)


@registrar
class Avisador(Subsistema):
    nombre = "avisador"

    def __init__(self, p):
        super().__init__(p)
        self._nivel = None                                   # el que pide avisar() mientras suena

    def modo(self):
        v = self.p.cfg["avisos_importantes"]
        return v if v in MODOS else MODOS[0]

    # ------------------------------------------------------------------ la puerta de los avisos
    def avisar(self, texto, nivel="normal", sonido="movil", vol=0.6, interrumpir=False):
        """Un aviso del móvil: suena según su nivel, vibra, se dice y queda en las notificaciones."""
        self._nivel = nivel if nivel in NIVELES else NIVELES[0]
        try:
            self.p.son(sonido, cat="interfaz", vol=vol)
        finally:
            self._nivel = None
        self.p.decir(texto, interrumpir, prioridad="urgente" if nivel == "urgente" else "normal")      # con prisa, lo urgente antes (voz_turnos.py)

    def nivel_de(self, nombre):
        """El nivel de un sonido que se va a oír: el que se pide, el del propio sonido o el de quien avisa."""
        if self._nivel:
            return self._nivel
        n = _CLASES["sonidos"].get(nombre)
        if n or nombre not in ("movil", "notificacion"):
            return n or NIVELES[0]
        modulo, funcion, _ = cuentas.origen(sys._getframe(1), _DE_PASO)
        return _CLASES["avisos"].get(modulo + "." + funcion, NIVELES[0])

    def al_sonar(self, nombre, kw):
        """Partida.son: qué suena en vez de `nombre`, o None si suena él mismo."""
        nivel = self.nivel_de(nombre)
        if nombre != "movil" and nivel == "normal":
            return None
        movil = self.p.sis.movil
        suena = movil.al_sonar(kw, nivel)
        if nivel == "normal" or not movil.activo():
            return suena if nombre == "movil" else None
        calla = movil.st().modo == "no_molestar"
        if calla and nivel == "urgente" and self.p.cfg["urgentes_siempre"]:
            calla = False
        modo = self.modo()
        if modo in ("todo", "vibracion") and not calla:
            self.p.app.vibrar(AJ(nivel + "_grave"), AJ(nivel + "_agudo"), AJ.entero(nivel + "_ms"))
        if calla:
            kw["vol"] = 0.0
            return None
        if modo not in ("todo", "sonido") or movil.st().modo == "vibracion" and not (nivel == "urgente" and self.p.cfg["urgentes_siempre"]):
            return suena if nombre == "movil" else None
        if nombre not in ("movil", "notificacion"):
            return None                                      # ya tiene su sonido propio (un secuestro, un barrio atacado)
        kw["vol"] = AJ("volumen")
        return self.tono(nivel)

    # ------------------------------------------------------------------ los tonos
    def tono(self, nivel):
        hay = [s for s, _ in TONOS[nivel] if s in self.p.mez.sonidos]
        elegido = self.j.contestado.tonos.get(nivel)
        return elegido if elegido in hay else hay[0] if hay else "movil"

    def opciones_tonos(self):
        """En «Ajustes del móvil»: el sonido de lo urgente y el de lo que espera respuesta."""
        def cambiar(nivel):
            def f():
                hay = [s for s, _ in TONOS[nivel] if s in self.p.mez.sonidos]
                if hay:
                    nuevo = self.j.contestado.tonos[nivel] = hay[(hay.index(self.tono(nivel)) + 1) % len(hay)]
                    self.p.app.son(nuevo, cat="interfaz")
                    self.p.app.decir(dict(TONOS[nivel])[nuevo], True)
            return f
        nombres = {"urgente": tr("Sonido de lo urgente: {t}"), "contestar": tr("Sonido de lo que espera respuesta: {t}")}
        return [Opcion(lambda n=n: nombres[n].format(t=dict(TONOS[n]).get(self.tono(n), tr("el de siempre"))), cambiar(n), callado=True,
                       ayuda=tr("Cada pulsación pasa al siguiente y lo oyes. Si suena, vibra o ninguna de las dos cosas se elige en Opciones, El móvil y el portátil."))
                for n in ("urgente", "contestar")]


def opciones(si_no, lista_p, D):
    return [lista_p("avisos_importantes", tr("Avisos urgentes y por contestar"),
                    {"todo": tr("sonido propio y vibración"), "sonido": tr("solo sonido propio"), "vibracion": tr("solo vibración"), "no": tr("como los demás")},
                    tr("Lo urgente, como que te roben el coche o ataquen un barrio tuyo, y lo que espera tu respuesta, como una invitación, se distinguen de los demás avisos del "
                       "móvil. Con sonido propio y vibración, que es lo de serie, cada uno tiene su sonido y una vibración del mando distinta. También puedes dejar solo el "
                       "sonido, solo la vibración, o que suenen como cualquier otro. Los sonidos se eligen en el móvil, en Ajustes del móvil.")),
            si_no("urgentes_siempre", tr("Lo urgente suena aunque no quieras que te molesten"),
                  tr("Con sí, los avisos urgentes suenan y vibran también con el móvil en no molestar o en vibración. Con no, que es lo de serie, callan como los demás y "
                     "quedan guardados en el móvil."), depende=D("avisos_importantes", cuando=lambda c: c["avisos_importantes"] != "no"))]
