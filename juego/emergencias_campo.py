"""Las emergencias del campo: cuando pasa algo en la comarca (un fuego en el monte en verano, el río que se sale con la
lluvia, un excursionista perdido, un árbol caído que corta el camino, un foco de enfermedad en una granja), la cooperativa
pide gente que eche una mano.

- No es un trabajo que se coge cuando se quiere: el aviso llega solo, de tarde en tarde y según lo que pasa de verdad en
  el juego (la estación, si está lloviendo), te lo dice el móvil y dura hasta el final del día siguiente. Se acude desde
  la cooperativa del campo.
- Es voluntario: casi nunca se cobra (a lo sumo, una gratificación del ayuntamiento por un trabajo concreto, contenido.
  ingreso «vida»). Si sale bien, sube tu prestigio entre los vecinos y en la cooperativa; si sale mal, te llevas un golpe
  de verdad (campo_lances.herir) y el mal trago.
- Sale mejor si has hecho guardias con los bomberos voluntarios o has patrullado el monte (servicios_rurales.py).
- Las catástrofes grandes (mundo_vida.py) tienen su propio rescate; estas son las pequeñas de cada temporada.

Las emergencias (emergencias_campo) y los números y frases (ajuste_emergencias_campo) están en evolucion.json, con el
editor. Opción «Las emergencias del campo» (El campo, la caza y la pesca): normal, pocas o no. En un servidor, con la
capacidad «vida». Subsistema p.sis.emergencias_campo; el estado en j.emergencias_campo (estado_emergencias_campo.py).
"""
import random

from . import campo_lances as L
from . import contenido, ocio
from . import trabajos_mundo as TM
from .ajustes import Ajustes, quien_es
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_emergencias_campo", {
    "aviso_pct": 8, "pocas_pct": 40, "practica_pct": 3, "practica_max": 15, "animo_mal": 4, "animo_bien": 4,
}, {
    "frases_aviso": [tr("La cooperativa del campo pide gente: {emergencia}. Si puedes echar una mano, pásate hoy o mañana.")],
    "frases_pasado": [tr("Ya no hace falta: la emergencia del campo se ha resuelto sin ti.")],
    "sonidos_aviso": ["aviso_emergencia_campo"],
}, cero=("practica_pct", "practica_max", "animo_mal", "animo_bien"))

EMERGENCIAS = []       # las de los datos (emergencias_campo): se llenan en configurar()
AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
GRADOS = ("normal", "pocas", "no")


def configurar(datos):
    EMERGENCIAS[:] = [dict(x) for x in datos.get("emergencias_campo", []) if isinstance(x, dict) and x.get("id") and x.get("nombre") and x.get("exito")
                      and x.get("fallo")]


def emergencia(ident):
    return next((x for x in EMERGENCIAS if x["id"] == ident), None)


def _num(x, k, serie=0.0):
    try:
        v = x.get(k)
        return float(serie if v is None or v == "" else v)
    except (TypeError, ValueError):
        return float(serie)


@registrar
class EmergenciasCampo(Subsistema):
    nombre = "emergencias_campo"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def grado(self):
        g = self.p.cfg["emergencias_campo"]
        return g if g in GRADOS else "normal"

    def si(self):
        return self.grado() != "no" and contenido.permite(self.p, "emergencias_campo")

    def st(self):
        return self.j.emergencias_campo

    def posibles(self):
        """Las emergencias que pueden pasar hoy: las de esta estación (o de cualquiera) y, las de lluvia, solo si llueve."""
        est = ocio.estacion(self.p)[0]
        return [x for x in EMERGENCIAS if (not x.get("estaciones") or est in x["estaciones"]) and (not x.get("lluvia") or self.p.lluvia)
                and not (x.get("seco") and self.p.lluvia)]

    def aviso(self):
        """La emergencia que hay ahora (su ficha), o None. Dura el día del aviso y el siguiente."""
        a = self.st().aviso or {}
        x = emergencia(a.get("id"))
        return x if x is not None and int(self.p.dia) - int(a.get("dia", -9)) <= 1 else None

    def _al_dia(self, dia=None, azar=AZAR):
        if not self.si():
            return
        st = self.st()
        if st.aviso and self.aviso() is None:
            st.aviso = {}
        if st.aviso:
            return
        pct = AJ("aviso_pct") * (AJ("pocas_pct") / 100.0 if self.grado() == "pocas" else 1.0)
        posibles = self.posibles()
        if not posibles or azar.random() * 100 >= pct:
            return
        x = azar.choice(posibles)
        st.aviso = {"id": x["id"], "dia": int(self.p.dia)}
        t = AJ.frase("frases_aviso", rng=azar, emergencia=x["nombre"])
        self.p.sis.movil.notificar(t)
        self.p.son(AJ.sonido("sonidos_aviso", azar), vol=0.5)           # la campana de la cooperativa toca a rebato
        self.p.decir(t)

    def practica(self, x):
        """Lo que suma a la probabilidad lo aprendido en el voluntariado: las guardias con los bomberos y la patrulla del monte."""
        sr = self.p.sis.servicios_rurales
        veces = sum(sr.veces(i) for i in (x.get("practica") or []))
        return min(AJ("practica_max"), veces * AJ("practica_pct"))

    def acudir(self, azar=AZAR):
        p, x = self.p, self.aviso()
        if x is None:
            return tr("Ahora no hay ninguna emergencia en el campo.")
        st = self.st()
        st.aviso = {}
        L.horas(p, _num(x, "horas", 3))
        pct = min(95.0, _num(x, "exito_pct", 60) + self.practica(x))
        st.stats = dict(st.stats or {}, acudidas=int((st.stats or {}).get("acudidas", 0) or 0) + 1)
        p.son(str(x.get("sonido") or "sirena_bomberos"), vol=0.6)
        if azar.random() * 100 >= pct:
            L.herir(p, _num(x, "herida", 10))
            p.cambiar_animo(-AJ("animo_mal"))
            return quien_es(str(x["fallo"]))
        p.cambiar_ciudadania(_num(x, "ciudadania", 2))
        if int(_num(x, "prestigio")) and p.sis.campo_vida.si():
            p.sis.campo_vida.prestigio(int(_num(x, "prestigio")))
        p.cambiar_animo(AJ("animo_bien"))
        st.stats = dict(st.stats, bien=int(st.stats.get("bien", 0) or 0) + 1)
        t = quien_es(str(x["exito"]))
        premio = int(_num(x, "premio"))
        if premio > 0:
            contenido.ingreso(p, "vida", premio)
            p.j.banco += premio
            t += " " + tr("El ayuntamiento te da una gratificación de {euros}, al banco.").format(euros=euros(premio))
        return t

    # ------------------------------------------------------------------ dónde sale
    def opciones_lugar(self, l):
        """En la cooperativa del campo (oficios_jugados.extras), mientras dura el aviso."""
        x = self.aviso() if self.si() else None
        if x is None or l is None or TM.campo_de(l) is None:
            return []

        def ir():
            t = self.acudir()
            if t:
                self.p.app.decir(t, True)
            self.p.app.pila[-1].refrescar(False)
        return [Opcion(tr("Acudir a la emergencia: {emergencia}").format(emergencia=x["nombre"]), ir, callado=True,
                       ayuda=quien_es(tr("{ayuda} Son unas {horas} horas. Es voluntario: si sale bien, los vecinos y la cooperativa no lo olvidan; si sale "
                                         "mal, puedes acabar herid[o|a].").format(ayuda=str(x.get("ayuda") or ""), horas=int(_num(x, "horas", 3)))))]

    def opciones_campo(self, Opcion_):
        """En «El campo» del móvil: el aviso que hay, para que sepas que te esperan en la cooperativa."""
        x = self.aviso() if self.si() else None
        if x is None:
            return []
        return [Opcion_(tr("Emergencia en el campo: {emergencia}").format(emergencia=x["nombre"]),
                        ayuda=tr("La cooperativa del campo pide gente hasta mañana. Se acude desde allí."))]


def opciones(lista_p):
    return [lista_p("emergencias_campo", tr("Las emergencias del campo"), {"normal": tr("normal"), "pocas": tr("pocas"), "no": tr("no")},
                    tr("De tarde en tarde, cuando pasa algo en la comarca (un fuego en el monte en verano, el río que se sale cuando llueve, un excursionista "
                       "perdido, un árbol caído, un foco de enfermedad en una granja), el móvil te avisa de que la cooperativa del campo pide gente, y puedes "
                       "acudir desde allí hasta el día siguiente. Es voluntario: si sale bien, sube tu prestigio entre los vecinos y en la cooperativa; si sale "
                       "mal, te llevas un golpe. Las guardias con los bomberos voluntarios y la patrulla del monte te enseñan. Con normal, que es lo de serie, "
                       "el aviso de siempre; con pocas, menos a menudo. Con no, nada de esto. En un servidor en línea, con la vida diaria encendida."))]
