"""Los aviones, las avionetas y los helicópteros que cruzan el cielo, de ambiente (foro).

Cada pocos minutos pasa uno: se le oye venir por un lado, cruzar por encima y alejarse. No son vehículos de la partida, solo
su sonido: no salen en el radar, la Q no los fija y no se les puede disparar ni derribar. Los aparatos que sí se derriban son
los de siempre: el helicóptero de la policía y los de las misiones.

Con la opción de avisos, el juego dice qué aparato es: la primera vez de cada clase en cada sesión, siempre o nunca.

Qué aparatos hay está en calle_cielo.json, sección aparatos_cielo; cada cuánto pasan, en la sección cielo_ambiente."""
import math
import random

from . import epocas
from . import mundo as M
from .ajustes import Ajustes
from .i18n import tr
from .subsistemas import Subsistema, registrar

GRADOS = ("pocos", "normal", "muchos")

AJ = Ajustes("cielo_ambiente", {
    "pocos_min": 600, "pocos_max": 1200, "normal_min": 240, "normal_max": 540, "muchos_min": 80, "muchos_max": 200,
    "recorrido": 650, "desvio_max": 160, "dentro_espera": 20,
}, cero=("desvio_max",))

# Los de serie: lo mismo que trae calle_cielo.json, por si los datos son antiguos.
SERIE = (
    {"id": "avion_pasajeros", "nombre": tr("Avión de pasajeros"), "sonido": "avion_cielo", "velocidad": 75, "altura": 90, "volumen": 80, "tono": 1.0, "peso": 5,
     "frase": tr("Un avión de pasajeros cruza el cielo, muy alto, hacia el {hacia}.")},
    {"id": "avion_carga", "nombre": tr("Avión de carga"), "sonido": "avion_cielo", "velocidad": 60, "altura": 70, "volumen": 95, "tono": 0.82, "peso": 2,
     "frase": tr("Un avión de carga pasa pesado y ronco hacia el {hacia}.")},
    {"id": "avioneta", "nombre": tr("Avioneta"), "sonido": "motor_avioneta", "velocidad": 45, "altura": 45, "volumen": 80, "tono": 1.0, "peso": 4,
     "frase": tr("Una avioneta pasa zumbando hacia el {hacia}.")},
    {"id": "helicoptero_paseo", "nombre": tr("Helicóptero de paseo"), "sonido": "motor_helicoptero", "velocidad": 40, "altura": 40, "volumen": 75, "tono": 1.05, "peso": 3,
     "frase": tr("Un helicóptero de paseo pasa por encima hacia el {hacia}. No es de la policía.")},
)


def opciones(si_no, lista_p, D):
    return [
        lista_p("cielo_ambiente", tr("Aviones y helicópteros que pasan"),
                {"no": tr("no"), "pocos": tr("pocos"), "normal": tr("normal"), "muchos": tr("muchos")},
                tr("De vez en cuando se oye cruzar el cielo a un avión, una avioneta o un helicóptero de paseo: viene por un lado, pasa por encima y se aleja. Es ambiente: no salen en el radar, "
                   "no te buscan y no se les puede disparar. Con normal, que es lo de serie, pasa uno cada varios minutos; con pocos, muy de tarde en tarde; con muchos, cada dos por tres. "
                   "No pasan mientras te busca la policía, para que no los confundas con su helicóptero. Con no, el cielo está en silencio.")),
        lista_p("cielo_avisos", tr("Decir qué aparato pasa"),
                {"primera": tr("la primera vez"), "siempre": tr("siempre"), "no": tr("nunca")},
                tr("Si el juego dice con palabras qué es lo que cruza el cielo y hacia dónde va. Con la primera vez, que es lo de serie, lo dice una vez por cada clase de aparato en cada sesión, "
                   "para que aprendas a reconocerlos de oído. Con nunca, solo se oyen."),
                depende=D("cielo_ambiente", cuando=lambda c: c["cielo_ambiente"] != "no")),
    ]


def _n(x, clave, serie):
    try:
        v = float(x.get(clave, serie))
    except (TypeError, ValueError):
        return float(serie)
    return v if v > 0 else float(serie)


@registrar
class CieloAmbiente(Subsistema):
    nombre = "cielo_ambiente"

    def __init__(self, p):
        super().__init__(p)
        self.t = None                            # segundos hasta el próximo aparato
        self.paso = None                         # el que cruza ahora: {"canal", "x", "y", "dx", "dy", "vel", "resta", "mapa"}
        self.dichos = set()

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    def aparatos(self):
        lista = [x for x in self.p.datos.get("aparatos_cielo") or [] if x.get("id") and x.get("sonido")]
        return lista or list(SERIE)

    def puede(self):
        """¿Es un sitio y un momento en que se oiga el cielo?"""
        p = self.p
        return (p.cfg["cielo_ambiente"] in GRADOS and p.mundo.tipo != "recinto" and not p.interior and not p.transicion and not p.j.estrellas
                and p.heli is None and not epocas.en_otra(p) and not (p.j.veh is not None and p.volando()))

    def _sortear(self):
        g = self.p.cfg["cielo_ambiente"]
        self.t = AJ.entre(g + "_min", g + "_max") if g in GRADOS else None

    def callar(self):
        if self.paso is not None:
            self.paso["canal"].parar()
            self.paso = None

    def _al_tiempo(self, minutos, dt=0.0):
        p = self.p
        if self.paso is not None:
            self._mover(dt)
            return
        if p.cfg["cielo_ambiente"] not in GRADOS:
            self.t = None
            return
        if self.t is None:
            self._sortear()
        self.t -= dt
        if self.t > 0:
            return
        if not self.puede():
            self.t = AJ("dentro_espera")
            return
        ap = self.aparatos()
        self.pasar(random.choices(ap, weights=[_n(x, "peso", 1) for x in ap])[0])
        self._sortear()

    def pasar(self, a):
        """Echa a volar ese aparato: de un lado al otro, por encima de donde estás."""
        p = self.p
        x, y = p.pos()
        ang = random.uniform(0, 2 * math.pi)
        dx, dy = math.sin(ang), math.cos(ang)
        lado = random.uniform(-1, 1) * AJ("desvio_max")
        r = AJ("recorrido")
        x0, y0 = x - dx * r + dy * lado, y - dy * r - dx * lado
        c = p.son(str(a["sonido"]), bucle=True, xy=(x0, y0), ref=70, maxd=r, vol=_n(a, "volumen", 80) / 100.0, tono=_n(a, "tono", 1.0))
        c.alto = _n(a, "altura", 60)
        c.callar_dentro = True
        self.paso = {"canal": c, "x": x0, "y": y0, "dx": dx, "dy": dy, "vel": _n(a, "velocidad", 60), "resta": 2 * r, "mapa": p.mundo.id, "aparato": a, "dicho": False}

    def _mover(self, dt):
        p, v = self.p, self.paso
        if v["mapa"] != p.mundo.id or p.mundo.tipo == "recinto" or p.transicion or p.cfg["cielo_ambiente"] not in GRADOS:
            self.callar()
            return
        m = v["vel"] * dt
        v["x"], v["y"], v["resta"] = v["x"] + v["dx"] * m, v["y"] + v["dy"] * m, v["resta"] - m
        v["canal"].mover(v["x"], v["y"])
        if not v["dicho"] and v["resta"] < 1.35 * AJ("recorrido"):       # ya se le oye bien
            v["dicho"] = True
            self._decir(v)
        if v["resta"] <= 0:
            self.callar()

    def _decir(self, v):
        p = self.p
        modo = p.cfg["cielo_avisos"]
        a = v["aparato"]
        if modo == "no" or (modo == "primera" and a["id"] in self.dichos) or not a.get("frase") or p.mision_en_escena():
            return
        self.dichos.add(a["id"])
        p.decir(str(a["frase"]).replace("{hacia}", M.cardinal(M.rumbo_a(v["dx"], v["dy"]))))
