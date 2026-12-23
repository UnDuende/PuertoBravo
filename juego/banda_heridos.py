"""Los tuyos también reciben en los tiroteos (1.8.5, foro 1047). Opción «banda_heridos» (Opciones, Combate y dificultad).

Antes, los enemigos solo te disparaban a ti: tus guardaespaldas y los de tu banda no recibían nunca. Ahora:

- Un enemigo con arma de fuego, a veces, apunta a uno de los tuyos que esté a su alcance en lugar de a ti; más a
  menudo si está más cerca de él que tú. Le da según su puntería y la distancia, como a ti, y se le oye: el impacto, el
  quejido, y cuando queda tocado, se dice.
- Sin salud, cae noqueado: no te sigue ni dispara durante un rato, y luego se levanta solo con poca salud. Si te
  acercas con un botiquín (la tecla de curar a los tuyos), se levanta al momento.
- Con «realista», si le vuelven a dar estando en el suelo, muere: es una baja de tu banda, como cualquier otra (se le
  despide en el cementerio). Con «noqueados», que es lo de serie, nunca muere por esto. Con «no», como antes: no les dan.
- Mientras vas en un vehículo, los tuyos van contigo y los tiros los recibe el vehículo, como siempre.

Subsistema p.sis.heridos. No guarda nada en la partida: es cosa del tiroteo. Los números y las frases, en los datos
(evolucion.json, sección banda_heridos) y en el editor.
"""
import random

from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar

AJ = Ajustes("banda_heridos", {
    "blanco_pct": 30, "mas_cerca_pct": 50, "dano_pct": 40, "noqueado_seg": 40, "levanta_pct": 30, "herido_pct": 50,
}, {
    "frases_herido": [tr("¡Le han dado a {n}! Le cuesta seguir en pie."), tr("{n} se lleva un tiro y aguanta como puede.")],
    "frases_noqueado": [tr("¡{n} cae! Se queda en el suelo, fuera de combate. Se levantará en un rato, o antes con un botiquín.")],
    "frases_levanta": [tr("{n} se levanta del suelo, con dolor, y vuelve contigo.")],
    "frases_levanta_botiquin": [tr("Con el botiquín, {n} se pone en pie y vuelve a la pelea.")],
    "frases_muere": [tr("Han rematado a {n} en el suelo. Es una baja de los tuyos.")],
}, cero=("blanco_pct", "mas_cerca_pct", "dano_pct", "herido_pct"))

MODOS = ("noqueados", "realista", "no")


@registrar
class Heridos(Subsistema):
    nombre = "heridos"

    def modo(self):
        try:
            v = self.p.cfg["banda_heridos"]
        except (KeyError, TypeError, AttributeError):
            v = "noqueados"
        return v if v in MODOS else "noqueados"

    @staticmethod
    def noqueado(a):
        return float(getattr(a, "noqueado", 0.0) or 0.0) > 0

    # ------------------------------------------------------------------ el tiro
    def disparo_a_los_tuyos(self, enemigo, arma, d_jugador, alcance):
        """Un enemigo va a disparar (combate.py): a veces apunta a uno de los tuyos. True si el tiro fue para él."""
        p = self.p
        if self.modo() == "no" or p.j.veh or not AJ("blanco_pct"):
            return False
        cerca = [a for a in p.personas if a.tipo == "aliado" and not a.muerto and a.dist(enemigo.x, enemigo.y) <= alcance
                 and (not self.noqueado(a) or self.modo() == "realista")]
        if not cerca:
            return False
        a = min(cerca, key=lambda x: x.dist(enemigo.x, enemigo.y))
        d = a.dist(enemigo.x, enemigo.y)
        pct = AJ("blanco_pct") + (AJ("mas_cerca_pct") if d < d_jugador else 0)
        if self.noqueado(a):
            pct /= 3.0                                           # en el suelo es peor blanco: casi siempre siguen contigo
        if random.random() * 100 >= pct:
            return False
        prob = getattr(enemigo, "punteria", 0.5) * (1.0 - 0.6 * d / max(1.0, alcance))
        if random.random() < prob:
            p.son("bala_impacto", xy=(a.x, a.y), ref=6, maxd=60, vol=0.7)
            self.herir(a, float(arma.get("dano", 20)) * AJ("dano_pct") / 100.0)
        else:
            p.son("bala_silbido", xy=(a.x, a.y), ref=6, maxd=40, vol=0.5)
        return True

    def herir(self, a, dano):
        """Uno de los tuyos recibe un golpe del enemigo."""
        p = self.p
        if a.muerto or dano <= 0:
            return
        if not getattr(a, "salud_max", 0):
            a.salud_max = max(95.0, float(a.salud))
        if self.noqueado(a):
            if self.modo() == "realista":
                self._muere(a)
            return
        antes = float(a.salud)
        a.salud = antes - dano
        if a.salud <= 0:
            a.salud = 0.0
            a.noqueado = float(AJ("noqueado_seg"))
            a.t_disparo = max(float(getattr(a, "t_disparo", 0.0)), 1.0)
            p.son("dolor_npc", xy=(a.x, a.y), ref=6, tono=getattr(a, "tono", 1.0))
            p.app.vibrar(0.4, 0.4, 200)
            p.sis.avisos_voz.corto(AJ.frase("frases_noqueado", n=a.nombre), interrumpir=True, prioridad="secundario")
            return
        p.son("dolor_npc", xy=(a.x, a.y), ref=6, tono=getattr(a, "tono", 1.0))
        umbral = a.salud_max * AJ("herido_pct") / 100.0
        if antes > umbral >= a.salud:
            p.sis.avisos_voz.entorno(AJ.frase("frases_herido", n=a.nombre), a.x, a.y)

    def _muere(self, a):
        p, j = self.p, self.j
        a.muerto = True
        a.noqueado = 0.0
        a.t_estado = p.t
        p.son("muerte_npc", xy=(a.x, a.y), ref=6, tono=getattr(a, "tono", 1.0))
        if getattr(a, "de_banda", False):
            j.banda = max(0, j.banda - 1)
            p.fun_caido(p.banda_ficha(getattr(a, "bid", None)), avisar=False)      # para despedirle en el cementerio (funeraria.py)
            p.banda_quitar_ficha(getattr(a, "bid", None))
        p.sis.avisos_voz.corto(AJ.frase("frases_muere", n=a.nombre), interrumpir=True, prioridad="secundario")

    # ------------------------------------------------------------------ en el suelo
    def paso(self, a, dt):
        """Cada fotograma de uno de los tuyos (extras.py). True si está en el suelo: ni anda ni dispara."""
        if not self.noqueado(a):
            return False
        p = self.p
        levanta = float(getattr(a, "salud_max", 0) or 95.0) * AJ("levanta_pct") / 100.0
        if a.salud >= levanta:                                   # le han curado con un botiquín
            a.noqueado = 0.0
            p.son("levantarse", xy=(a.x, a.y), ref=5, vol=0.7)
            p.sis.avisos_voz.entorno(AJ.frase("frases_levanta_botiquin", n=a.nombre), a.x, a.y)
            return False
        a.noqueado = float(a.noqueado) - dt
        if a.noqueado > 0:
            return True
        a.noqueado = 0.0
        a.salud = max(float(a.salud), levanta)
        p.son("levantarse", xy=(a.x, a.y), ref=5, vol=0.7)
        p.sis.avisos_voz.entorno(AJ.frase("frases_levanta", n=a.nombre), a.x, a.y)
        return False


def opciones(lista_p, si_no):
    return [
        lista_p("banda_heridos", tr("Los tuyos reciben en los tiroteos"),
                {"noqueados": tr("noqueados"), "realista": tr("realista"), "no": tr("no")},
                tr("Tus guardaespaldas y los de tu banda también pueden recibir disparos de los enemigos: a veces van a por ellos en lugar de a por ti, "
                   "más si están más cerca. Pierden salud y, sin salud, caen noqueados un rato; se levantan solos con poca salud, o al momento si les curas "
                   "con un botiquín. Con noqueados, que es lo de serie, nunca mueren por esto; con realista, si les vuelven a dar en el suelo, mueren y es "
                   "una baja de tu banda; con no, como antes: los enemigos solo te disparan a ti.")),
    ]
