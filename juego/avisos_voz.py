"""Hablar menos y decir antes lo que importa (Opciones, Voz).

- «Los avisos de lo que pasa» (avisos_detalle): completos, como siempre, o cortos. Con cortos, los avisos que explican lo que
  viene detrás dicen solo lo que ha pasado (corto), y lo que hacen otros a tu alrededor (la ambulancia, los bomberos, tus
  guardaespaldas) solo se dice si estás cerca (entorno). Lo que no se dice se guarda siempre entero en el historial.
- «Lo importante primero» (voz_prioridad): cuándo hay prisa. Los turnos los lleva voz_turnos.py; aquí se dice cómo está la
  partida: al volante en marcha, con la policía detrás o con un enemigo cerca.

Quien avisa de algo elige con Partida.decir(prioridad=) si es urgente, normal o secundario; quien cuenta un suceso del
entorno o explica de más llama a p.sis.avisos_voz.entorno() o corto()."""
import math

from . import voz
from .i18n import tr
from .subsistemas import Subsistema, registrar
from .voz_turnos import AJ


@registrar
class AvisosVoz(Subsistema):
    nombre = "avisos_voz"

    def __init__(self, p):
        super().__init__(p)
        self._dicho = {}                         # {texto: cuándo}, lo que se repite con cada tecla (sin_repetir)
        p.app.voz.turnos.estado = self.estado    # cada partida nueva se apunta: la voz es la misma para todas

    # ------------------------------------------------------------------ cuándo hay prisa
    def estado(self):
        """Cómo está la partida para los turnos de la voz: «fuera», «pausa», «calma» o «prisa»."""
        p = self.p
        app = p.app
        if app.partida is not p:
            return "fuera"
        if not app.pila or app.pila[-1] is not p or (app.cfg["callar_sin_foco"] and not getattr(app, "con_foco", True)):
            return "pausa"
        return "prisa" if self.prisa() else "calma"

    def prisa(self):
        p, j = self.p, self.j
        modo = p.cfg["voz_prioridad"]
        if modo == "no":
            return False
        if j.estrellas or (modo == "conducir" and j.veh is not None and abs(j.veh.vel) > AJ("velocidad_prisa")):
            return True
        x, y = p.pos()
        cerca = AJ("peligro_metros")
        return any(q.hostil and not q.muerto and q.dist(x, y) <= cerca for q in p.personas)

    # ------------------------------------------------------------------ completos o cortos
    def cortos(self):
        return self.p.cfg["avisos_detalle"] == "cortos"

    def corto(self, texto, breve="", interrumpir=False, prioridad="normal"):
        """Un aviso que además explica: con los avisos cortos dice `breve`, o su primera frase, y el historial lo guarda entero."""
        if not texto:
            return
        if self.cortos():
            self.p.decir(breve or voz.primera_frase(texto), interrumpir, prioridad=prioridad, completo=texto)
        else:
            self.p.decir(texto, interrumpir, prioridad=prioridad)

    def entorno(self, texto, x, y, prioridad="secundario", breve=None):
        """Lo que hacen otros en (x, y). Con los avisos cortos, de lejos solo va al historial: ya se oye, y no te toca hacer nada.
        Con `breve`, de cerca se dice eso en vez del texto entero."""
        if self.cortos():
            px, py = self.p.pos()
            if math.hypot(x - px, y - py) > AJ("cerca_metros"):
                self.p.voz.apuntar(texto)
                return
            if breve:
                self.p.decir(breve, prioridad=prioridad, completo=texto)
                return
        self.p.decir(texto, prioridad=prioridad)

    # ------------------------------------------------------------------ lo que sale con cada tecla
    def toca(self, clave, ahora):
        """¿Toca volver a decir algo que sale con cada tecla? Una vez cada pocos segundos."""
        if ahora - self._dicho.get(clave, -1e9) < AJ("repetir_segundos"):
            return False
        self._dicho[clave] = ahora
        return True


def opciones(si_no, lista_p, D):
    return [
        lista_p("avisos_detalle", tr("Los avisos de lo que pasa"),
                {"completos": tr("completos"), "cortos": tr("cortos, solo lo que ha pasado")},
                tr("Con completos, que es lo de serie, cada aviso cuenta también lo que trae detrás. Con cortos se dice solo lo que ha pasado: «Empieza a llover», sin explicar que se frena peor. "
                   "Y lo que hacen otros a tu alrededor, como la ambulancia, los bomberos o tus guardaespaldas, solo se dice si estás cerca o te toca hacer algo; si no, lo cuenta su sonido. "
                   "Nada se pierde: el aviso entero va siempre al historial, y lo repasas con Re Pág. Los avisos de peligro no se quitan. Cámbialo con las flechas izquierda y derecha.")),
        lista_p("voz_prioridad", tr("Lo importante primero"),
                {"no": tr("no, cada aviso cuando llega"), "persecuciones": tr("en las persecuciones y las peleas"), "conducir": tr("en las persecuciones, las peleas y siempre al conducir")},
                tr("Para que en un momento de prisa no se acumulen los avisos y oigas a tiempo lo que tienes delante. Con no, que es lo de serie, se dicen en el orden en que llegan. "
                   "Con las otras dos, mientras hay prisa, los cruces, los giros del GPS, los controles, los pinchos y el peligro se dicen en el acto, aunque haya que cortar otra cosa; "
                   "los avisos normales esperan a que haya hueco y se dicen siempre, y los secundarios, como la radio de la policía, los tuyos que caen o se levantan o el tiempo que hace, esperan a un silencio y, "
                   "si tardan demasiado, se quedan solo en el historial. Lo que preguntas con una tecla se contesta siempre al momento. Todo queda en el historial, con Re Pág.")),
    ]
