"""Combate de oído de la 1.8.3: el golpe que viene, quién te apunta, esquivar y apuntar a mano.

- Aviso del golpe que viene y de que te apuntan (opción avisos_amenaza: no, golpes, todo o todo_voz): justo antes de que
  un enemigo te dé un golpe cuerpo a cuerpo suena un silbido desde donde está; y cuando un enemigo te encañona, antes de
  disparar, suena «te apuntan» desde su posición (con todo_voz, además se dice desde dónde, como mucho cada pocos
  segundos). Para esquivar el golpe: agáchate (la X, o B o Círculo en el mando) justo al oír el silbido; si llegas a
  tiempo, el golpe pasa por encima.
- Apuntar a mano (la Ayuda de puntería, valor a_mano): sin fijado automático. Con un arma de fuego en la mano y a pie, la
  A y la D (o la palanca derecha, a los lados) giran la mira poco a poco, y un clic suena más deprisa y más agudo cuanto
  más cerca está la mira del enemigo; en el blanco suena un doble toque. El disparo va adonde apunta la mira: si no hay
  nadie, se pierde. Al caminar, la mira vuelve hacia donde caminas.

Los números y las frases están en data/datos/accesibilidad.json (secciones amenazas y mira).
"""
import math
import random

from .i18n import tr
from .ajustes import Ajustes
from . import mundo as M

AJ = Ajustes("amenazas", {
    "golpe_aviso": 0.55, "esquiva_ventana": 0.7, "apuntan_aviso": 1.0, "apuntan_cada": 4, "voz_cada": 5, "golpe_vol": 0.9, "apuntan_vol": 0.8,
}, {
    "frases_esquiva": [tr("¡Esquivas el golpe!"), tr("Te agachas y el golpe pasa por encima.")],
    "frases_apuntan": [tr("Te apuntan {direccion}.")],
})

AJM = Ajustes("mira", {
    "paso_grados": 5, "cono_min": 3, "metros_blanco": 1.0, "bonus_pct": 8, "clic_cada_min": 0.1, "clic_cada_max": 0.8,
    "clic_vol": 0.5, "tono_min": 0.8, "tono_max": 2.2,
}, {
    "frases_explica": [tr("Apuntas a mano: la A y la D giran la mira, y el clic va más deprisa y más agudo al acercarte al blanco. "
                          "Con el doble toque, dispara.")],
}, cero=("bonus_pct",))


class Amenazas:
    """Mixin de Partida."""

    # ------------------------------------------------------------------ el golpe que viene y quién te apunta
    def amen_grado(self):
        return self.cfg["avisos_amenaza"]

    def amen_paso(self, p, cuerpo, dt=0.0):
        """Desde la pelea de cada enemigo (combate.py), antes de que golpee o dispare: los avisos."""
        grado = self.amen_grado()
        if grado == "no":
            return
        if cuerpo:
            if p.t_disparo >= AJ("golpe_aviso"):
                p.amen_golpe = False
            elif not getattr(p, "amen_golpe", False) and p.t_disparo > 0:
                p.amen_golpe = True
                p.amen_golpe_t = self.t
                self.son("tono_golpe", xy=(p.x, p.y), ref=4, maxd=30, vol=AJ("golpe_vol"), cat="interfaz")
                self.app.vibrar(0.0, 0.6, 80)
            return
        if grado == "golpes" or p.t_disparo >= AJ("apuntan_aviso") or p.t_disparo <= 0:
            return
        if self.t - getattr(p, "amen_apunta_t", -99.0) < AJ("apuntan_cada"):
            return
        p.amen_apunta_t = self.t
        self.son("tono_te_apuntan", xy=(p.x, p.y), ref=8, maxd=120, vol=AJ("apuntan_vol"), cat="interfaz")
        if grado == "todo_voz" and self.t - getattr(self, "_amen_voz_t", -99.0) >= AJ("voz_cada"):
            self._amen_voz_t = self.t
            self.decir(AJ.frase("frases_apuntan", direccion=self.direccion_txt(p.x, p.y)), canal="combate", prioridad="urgente")

    def amen_agacharse(self):
        """Te agachas (la X): si un golpe viene, cuenta como esquivarlo."""
        self._amen_esquiva_t = self.t

    def amen_esquivado(self, p):
        """El enemigo p va a dar su golpe: ¿lo has esquivado agachándote a tiempo tras el aviso?"""
        if self.amen_grado() == "no" or not getattr(p, "amen_golpe", False):
            return False
        p.amen_golpe = False
        t = getattr(self, "_amen_esquiva_t", -99.0)
        if not (getattr(p, "amen_golpe_t", -99.0) - 0.15 <= t and self.t - t <= AJ("esquiva_ventana")):
            return False
        self._amen_esquiva_t = -99.0
        self.son("esquiva", vol=0.8)
        self.j.stats["esquivados"] = self.j.stats.get("esquivados", 0) + 1
        self.decir(AJ.frase("frases_esquiva"), canal="combate")
        return True

    # ------------------------------------------------------------------ apuntar a mano
    def mira_a_mano(self):
        """¿Se apunta a mano ahora? Con la opción, a pie, fuera del agua y con un arma de fuego en la mano."""
        if self.cfg["punteria"] != "a_mano" or self.j.veh or getattr(self, "nadando", False):
            return False
        return self.arma().get("tipo") == "fuego"

    def mira(self):
        """El rumbo de la mira. Al caminar vuelve hacia donde caminas."""
        j = self.j
        if getattr(self, "_mira_cuerpo", None) != j.rumbo or getattr(self, "_mira", None) is None:
            self._mira_cuerpo = j.rumbo
            self._mira = float(j.rumbo)
        return self._mira

    def mira_girar(self, sentido):
        """La A o la D apuntando a mano: giran la mira. Devuelve True si la tecla era para eso."""
        if not self.mira_a_mano():
            return False
        antes = M.cardinal(self.mira())
        self._mira = (self.mira() + sentido * AJM("paso_grados")) % 360
        if "mira_mano" not in self.j.recordado:
            self.j.recordado.append("mira_mano")
            self.decir(AJM.frase("frases_explica"))
        elif M.cardinal(self._mira) != antes:
            self.decir(M.cardinal(self._mira).capitalize(), True)
        self._t_mira = 0.0                                     # el clic suena enseguida, para oír el cambio
        return True

    def _mira_candidatos(self, alcance):
        x, y = self.pos()
        return [e for e in self._objetivos(False) if e.dist(x, y) <= alcance]

    def mira_error(self, e):
        """Grados entre la mira y un enemigo, y el cono en el que se le da."""
        x, y = self.pos()
        d = max(0.5, e.dist(x, y))
        err = abs(M.norm180(M.rumbo_a(e.x - x, e.y - y) - self.mira()))
        cono = max(AJM("cono_min"), math.degrees(math.atan2(AJM("metros_blanco"), d)))
        return err, cono

    def mira_blanco(self, alcance):
        """El enemigo que tiene delante la mira, o None."""
        mejor = None
        for e in self._mira_candidatos(alcance):
            err, cono = self.mira_error(e)
            if err <= cono and (mejor is None or err < mejor[0]):
                mejor = (err, e)
        return mejor[1] if mejor else None

    def mira_fallo(self, a):
        """El disparo apuntando a mano que no va a nadie: la bala se pierde hacia donde apunta la mira."""
        x, y = self.pos()
        rad = math.radians(self.mira())
        d = min(25.0, float(a.get("alcance", 20)))
        self.son("bala_impacto", xy=(x + math.sin(rad) * d + random.uniform(-1, 1), y + math.cos(rad) * d + random.uniform(-1, 1)),
                 ref=8, maxd=120, vol=0.5)

    def mira_bonus(self):
        return AJM("bonus_pct") / 100.0 if self.mira_a_mano() else 0.0

    def actualizar_amenazas(self, dt):
        """El clic de la mira, apuntando a mano con enemigos al alcance."""
        if not self.mira_a_mano():
            return
        a = self.arma()
        cand = self._mira_candidatos(float(a.get("alcance", 30)) * 1.2)
        if not cand:
            return
        self._t_mira = getattr(self, "_t_mira", 0.0) - dt
        if self._t_mira > 0:
            return
        err, cono = min(self.mira_error(e) for e in cand)
        if err <= cono:
            self._t_mira = AJM("clic_cada_min") * 2.5
            self.son("tono_mira_blanco", vol=AJM("clic_vol"), cat="interfaz")
            return
        cerca = max(0.0, 1.0 - (err - cono) / 90.0)
        a_, b_ = sorted((AJM("clic_cada_min"), AJM("clic_cada_max")))
        self._t_mira = b_ - (b_ - a_) * cerca
        t0, t1 = sorted((AJM("tono_min"), AJM("tono_max")))
        self.son("tono_mira", vol=AJM("clic_vol"), tono=t0 + (t1 - t0) * cerca, cat="interfaz")
