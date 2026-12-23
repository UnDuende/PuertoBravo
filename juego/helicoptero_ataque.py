"""El helicóptero de la policía que dispara (foro): con la búsqueda al máximo y según lo dura que sea la policía.

Lo llama calle.py mientras el helicóptero te tiene localizado. Nunca dispara sin avisar: primero se oye el altavoz, con una
cuenta de unos segundos, y entonces suelta una ráfaga. A cubierto (pegado a una fachada, con Mayúsculas X, bajo techo o con
las manos arriba) no dispara. Con «Lo dura que es la policía» en más suave no lo hace nunca, ni en un servidor con la
policía del servidor; con dura y con implacable avisa con menos tiempo, dispara más seguido y acierta más.

Los números y las frases, en calle_cielo.json, sección helicoptero_ataque. El helicóptero en sí (cuándo llega, cómo te
pierde, cómo se le derriba) sigue en calle.py."""
import random

from .ajustes import Ajustes
from .i18n import tr
from .subsistemas import Subsistema, registrar

GRADOS = ("normal", "dura", "implacable")

AJ = Ajustes("helicoptero_ataque", {
    "nivel": 5, "tiros": 6, "tiro_cada": 0.16,
    "primera_espera": 10, "espera_normal": 28, "espera_dura": 18, "espera_implacable": 11,
    "aviso_normal": 6, "aviso_dura": 5, "aviso_implacable": 4,
    "acierto_normal": 25, "acierto_dura": 35, "acierto_implacable": 50,
    "dano_normal": 6, "dano_dura": 8, "dano_implacable": 11,
    "agachado": 60, "vehiculo_dano": 150, "vehiculo_pasa": 25,
}, {
    "frases_aviso": [tr("¡Última advertencia! ¡Alto o abrimos fuego!"), tr("¡Deténgase ahora mismo o disparamos!"), tr("¡Tenemos orden de disparar! ¡Al suelo!")],
    "frases_consejo": [tr("Tienes {s} segundos: pégate a una fachada, ponte a cubierto con Mayúsculas X o entra en un edificio.")],
    "frases_consejo_coche": [tr("Tienes {s} segundos: métete en un garaje, o bájate y pégate a una fachada.")],
    "frases_sin_tiro": [tr("El helicóptero no tiene tiro: estás a cubierto.")],
    "frases_dispara": [tr("¡El helicóptero te dispara!")],
    "frases_falla": [tr("La ráfaga pasa a tu lado.")],
}, cero=("primera_espera", "acierto_normal", "acierto_dura", "acierto_implacable", "agachado", "vehiculo_pasa"))


def opciones(si_no, lista_p, D):
    return [
        si_no("helicoptero_dispara", tr("El helicóptero de la policía dispara"),
              tr("Con sí, que es lo de serie, el helicóptero que acude con el nivel de búsqueda más alto también dispara, según lo dura que sea la policía: con más suave, nunca. "
                 "Siempre avisa antes por el altavoz: con la policía normal tienes {n} segundos; con dura, {d}, y con implacable, {i}. Si para entonces estás pegado a una fachada, a cubierto con "
                 "Mayúsculas X, dentro de un edificio o con las manos arriba, no dispara. Agacharte ayuda, y en un vehículo se lleva casi todo el golpe la chapa. "
                 "Con no, el helicóptero solo te localiza. Las cifras se cambian en el editor de mods. En un servidor con policía común no sale.").format(
                  n=AJ.entero("aviso_normal"), d=AJ.entero("aviso_dura"), i=AJ.entero("aviso_implacable")),
              depende=D("helicoptero_policia", cuando=lambda c: c["helicoptero_policia"] and c["policia_dureza"] != "suave")),
    ]


@registrar
class HelicopteroAtaque(Subsistema):
    nombre = "helicoptero_ataque"

    def __init__(self, p):
        super().__init__(p)
        self.fase = "espera"                     # espera | aviso | rafaga
        self.t = 0.0                             # segundos que le quedan a la fase
        self.visto = None                        # (helicóptero, momento) de la última vez que te tenía a la vista
        self.tiros = 0
        self.dados = 0

    def grado(self):
        """Lo dura que es la policía, o None si el helicóptero no dispara."""
        p = self.p
        g = p.sis.policia_dureza.grado()
        if not p.cfg["helicoptero_dispara"] or p.en_servidor or g not in GRADOS or p.j.estrellas < AJ("nivel"):
            return None
        return g

    def a_salvo(self):
        p = self.p
        return bool(p.oculto_del_cielo() or p.cubierto or p.rendido or p.interior or p.transicion)

    def actualizar(self, h, dt):
        """Cada fotograma en que el helicóptero te tiene localizado (calle._helicoptero)."""
        p = self.p
        g = self.grado()
        if g is None:
            self.fase, self.visto = "espera", None
            return
        if self.visto is None or self.visto[0] is not h or p.t - self.visto[1] > 1.0:      # acaba de llegar, o te ha vuelto a encontrar
            self.fase, self.t = "espera", AJ("primera_espera")
        self.visto = (h, p.t)
        self.t -= dt
        if self.t > 0:
            return
        if self.fase == "espera":
            if self.a_salvo():
                self.t = 1.0
            else:
                self._avisar(g)
        elif self.fase == "aviso":
            if self.a_salvo():
                p.decir(AJ.frase("frases_sin_tiro"))
                self._esperar(g)
            else:
                v = h["veh"]
                self.fase, self.tiros, self.dados = "rafaga", max(1, AJ.entero("tiros")), 0
                p.son("disparo_rafaga", xy=(v.x, v.y), ref=30, maxd=450, vol=0.9)
                p.decir(AJ.frase("frases_dispara"), True, prioridad="urgente")
        else:
            self._tiro(g, h["veh"])

    def _esperar(self, g):
        self.fase, self.t = "espera", AJ("espera_" + g) * random.uniform(0.8, 1.3)

    def _avisar(self, g):
        p = self.p
        s = AJ("aviso_" + g)
        self.fase, self.t = "aviso", s
        p._heli_voz(tr("Helicóptero de la policía: ") + AJ.frase("frases_aviso") + " "
                    + AJ.frase("frases_consejo_coche" if p.j.veh else "frases_consejo", s=int(round(s))))
        p.son("amartillar", vol=0.8, cat="interfaz")
        p.app.vibrar(0.3, 0.6, 300)

    def _tiro(self, g, v):
        """Una bala de la ráfaga."""
        p, j = self.p, self.p.j
        self.t = AJ("tiro_cada")
        self.tiros -= 1
        prob = AJ("acierto_" + g) / 100.0 * p.sis.marli.esquiva() * (AJ("agachado") / 100.0 if j.agachado and not j.veh else 1.0)
        if not self.a_salvo() and random.random() < prob:
            self.dados += 1
            dano = AJ("dano_" + g)
            if j.veh:
                p.son("bala_impacto", vol=0.6)
                p.danar_vehiculo(j.veh, dano * AJ("vehiculo_dano") / 100.0)
                if random.random() * 100 < AJ("vehiculo_pasa"):
                    p.danar_jugador(dano * 0.5, (v.x, v.y))
            else:
                p.danar_jugador(dano, (v.x, v.y))
        else:
            p.son("bala_silbido", pan=random.uniform(-0.9, 0.9), vol=0.5)
        if self.tiros <= 0:
            if not self.dados:
                p.decir(AJ.frase("frases_falla"))
            self._esperar(g)
