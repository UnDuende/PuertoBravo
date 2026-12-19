"""Las peleas clandestinas: un ring de noche en la trastienda de algunos locales, y denunciarlo en la comisaría.

- De noche (de las horas de los datos), en los locales de los tipos de los datos (las tabernas y los desguaces de serie),
  hay un ring clandestino: «Bajar al ring clandestino» sale en el menú del sitio (oficios_jugados.extras). Pagas tu
  parte de la bolsa y peleas de verdad, a puñetazos, con el combate de siempre (Q fija al rival, Espacio golpea): el
  mismo de los combates del gimnasio (extras2.empezar_combate), pero sin árbitro ni pabellón, ahí mismo. Una pelea por
  noche. Si ganas, te llevas la bolsa y fama en la calle; si caes, acabas en el hospital y la bolsa se queda allí.
- Ninguna bolsa sin riesgo: al acabar puede entrar la policía (una redada): te vas sin el dinero y con la búsqueda
  encima por pelea ilegal. El premio se justifica en un servidor como dinero de los bajos fondos.
- Denunciar: en una comisaría, si conoces un ring (has bajado a él), lo denuncias. Lo cierran unos días (los de los
  datos): ni se pelea ni se puede denunciar otra vez hasta que vuelve a abrir. Sube tu prestigio, con una recompensa
  pequeña; pero los del ring pueden enterarse de quién ha sido y venir a por ti.
- Opción «Las peleas clandestinas»: normal, suave (la mitad de redadas y de represalias) o no. En un servidor, con los
  delitos por tu cuenta (contenido.py).

Los números, las frases y las peleas, en evolucion.json (secciones ring_calle y luchas_ring), en el editor de mods.
Subsistema p.sis.ring_calle; lo tuyo, en j.ring_calle (estado_ring_calle.py).
"""
import random

from . import contenido
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
MODOS = ("normal", "suave", "no")

AJ = Ajustes("ring_calle", {
    "abre": 22, "cierra": 4, "redada_pct": 8, "redada_puntos": 2, "cierre_dias": 56, "recompensa_denuncia": 150,
    "prestigio_denuncia": 3, "represalia_pct": 30, "represalia_dano": 25, "fama_victoria": 1.5,
}, {
    "tipos_lugar": ["taberna", "desguace"],
    "sonidos_fondo": ["ring_clandestino"],
    "frases_cerrado_hora": [tr("A estas horas no hay nadie abajo. El ring abre de noche, de las {abre} a las {cierra}.")],
    "frases_hoy": [tr("Esta noche ya has peleado. Vuelve otra noche.")],
    "frases_clausurado": [tr("El ring está precintado por la policía desde tu denuncia. Abrirá otra vez dentro de {dias} días, si es que vuelve.")],
    "frases_entrada": [tr("Bajas a la trastienda. Humo, gritos y un círculo de serrín. Pagas tu parte de la bolsa, {euros}, y te quitas la chaqueta.")],
    "frases_gana": [tr("Te llevas la bolsa: {euros}. En la calle ya se habla de ti.")],
    "frases_redada": [tr("¡La policía! Entran por la puerta de atrás y todo el mundo sale corriendo. La bolsa se queda en la mesa y tú te vas con la policía detrás.")],
    "frases_denuncia": [tr("Cuentas en la comisaría lo del ring de {lugar}. Esa misma noche lo precintan. Te dan las gracias y una recompensa de {euros}.")],
    "frases_ya_denunciado": [tr("Ese ring ya está precintado.")],
    "frases_represalia": [tr("Los del ring de {lugar} se han enterado de quién los denunció. Te esperaban en un portal: te dan una paliza y pierdes {dano} de salud.")],
}, cero=("redada_pct", "recompensa_denuncia", "prestigio_denuncia", "represalia_pct", "represalia_dano", "fama_victoria"))


def _num(d, k, serie, minimo=0.0):
    try:
        return max(minimo, float(d.get(k, serie)))
    except (TypeError, ValueError):
        return float(serie)


def luchas(datos):
    """Las peleas de los datos de la partida (con los mods), con sus números comprobados."""
    out = []
    for x in datos.get("luchas_ring") or []:
        if isinstance(x, dict) and x.get("id") and x.get("nombre"):
            out.append({"id": str(x["id"]), "nombre": str(x["nombre"]), "entrada": int(_num(x, "entrada", 50)), "premio": int(_num(x, "premio", 300)),
                        "premio_victoria": int(_num(x, "premio_victoria", 0)), "victorias_tope": int(_num(x, "victorias_tope", 10)),
                        "asaltos": int(_num(x, "asaltos", 1, 1)), "salud": int(_num(x, "salud", 60, 1)), "salud_asalto": int(_num(x, "salud_asalto", 0)),
                        "salud_victoria": int(_num(x, "salud_victoria", 15)), "rivales": [str(r) for r in x.get("rivales") or [] if str(r).strip()] or [tr("el Rival")]})
    return out


def modo(p):
    v = p.cfg["ring_calle"]
    return v if v in MODOS else "normal"


@registrar
class RingCalle(Subsistema):
    nombre = "ring_calle"

    fondo = None                         # el público del sótano mientras dura la pelea: (canal, misión)

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._vigilar_fondo)

    def si(self):
        return modo(self.p) != "no" and contenido.permite(self.p, "ring_calle")

    def st(self):
        return self.j.ring_calle

    def riesgo(self):
        return 0.5 if modo(self.p) == "suave" else 1.0

    def luchas(self):
        return luchas(self.p.datos)

    def es_ring(self, l):
        return l is not None and l.tipo in AJ.lista("tipos_lugar")

    def abierto(self, hora=None):
        h = int(self.p.reloj // 60) % 24 if hora is None else hora
        a, b = AJ.entero("abre"), AJ.entero("cierra")
        return a <= h < b if a <= b else (h >= a or h < b)

    def noche(self):
        """La noche del ring: la de antes de las cuatro cuenta como la del día anterior."""
        return int(self.p.dia) - (1 if int(self.p.reloj // 60) % 24 < AJ.entero("cierra") else 0)

    def clausurado(self, l):
        hasta = int(self.st().cerrados.get(l.id, -1))
        return hasta > int(self.p.dia)

    # ------------------------------------------------------------------ pelear
    def pelear(self, l, ident):
        """Paga la bolsa y empieza la pelea, con el combate de puños de siempre. Devuelve lo que se dice si no se puede."""
        p, st = self.p, self.st()
        c = next((x for x in self.luchas() if x["id"] == ident), None)
        if not self.si() or c is None or not self.es_ring(l):
            return ""
        if self.clausurado(l):
            return AJ.frase("frases_clausurado", rng=AZAR, dias=int(st.cerrados[l.id]) - int(p.dia))
        if not self.abierto():
            return AJ.frase("frases_cerrado_hora", rng=AZAR, abre=AJ.entero("abre"), cierra=AJ.entero("cierra"))
        if int(st.ultimo) == self.noche():
            return AJ.frase("frases_hoy", rng=AZAR)
        if p.mision or p.trabajo:
            return tr("Termina antes lo que tienes entre manos.")
        if not p.pagar(c["entrada"]):
            return ""
        st.ultimo = self.noche()
        if l.id not in st.conocidos:
            st.conocidos.append(l.id)
        st.stats["peleas"] = int(st.stats.get("peleas", 0)) + 1
        p.decir(AJ.frase("frases_entrada", rng=AZAR, euros=euros(c["entrada"])))
        ganadas = int(p.j.stats.get("ring_" + c["id"], 0))
        g = min(ganadas, c["victorias_tope"])
        bolsa = c["premio"] + c["premio_victoria"] * g
        combate = dict(c, id="ring_" + c["id"], deportivo=False, premio=0, premio_victoria=0, inscripcion=0)
        p.empezar_combate(l, combate)
        p.mision["def"]["al_completar"] = lambda: self._ganada(l, bolsa)
        self._poner_fondo()
        return None

    # ------------------------------------------------------------------ el público, de fondo
    def _poner_fondo(self):
        """El público del sótano jalea en bucle mientras dura la pelea; se calla al acabar, de cualquier manera."""
        self._quitar_fondo()
        nombre = AJ.sonido("sonidos_fondo", AZAR)
        if nombre and self.p.mision:
            self.fondo = (self.p.son(nombre, cat="ambiente", bucle=True, vol=0.5), self.p.mision)

    def _quitar_fondo(self):
        if self.fondo is not None:
            self.fondo[0].parar()
            self.fondo = None

    def _vigilar_fondo(self, minutos=0, dt=0):
        if self.fondo is not None and self.p.mision is not self.fondo[1]:
            self._quitar_fondo()

    def _ganada(self, l, bolsa, azar=AZAR):
        p, st = self.p, self.st()
        st.stats["ganadas"] = int(st.stats.get("ganadas", 0)) + 1
        if azar.random() * 100 < AJ("redada_pct") * self.riesgo():
            st.stats["redadas"] = int(st.stats.get("redadas", 0)) + 1
            p.son("sirena", cat="interfaz")
            p.decir(AJ.frase("frases_redada", rng=azar), True)
            p.delito(AJ("redada_puntos"), tr("pelea ilegal"), siempre=True)
            return
        contenido.ingreso(p, "bajos_fondos", bolsa)
        p.dar_dinero(bolsa)
        p.hon_negro(bolsa)                                        # dinero de una pelea ilegal: no se puede justificar
        p.cambiar_reputacion(AJ("fama_victoria"))
        p.son("multitud", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_gana", rng=azar, euros=euros(bolsa)), True)

    # ------------------------------------------------------------------ denunciar
    def denunciar(self, ident, azar=AZAR):
        p, st = self.p, self.st()
        l = p.lugares.get(ident)
        if not self.si() or l is None or ident not in st.conocidos:
            return ""
        if self.clausurado(l):
            return AJ.frase("frases_ya_denunciado", rng=azar)
        st.cerrados[ident] = int(p.dia) + AJ.entero("cierre_dias")
        st.stats["denuncias"] = int(st.stats.get("denuncias", 0)) + 1
        premio = AJ.entero("recompensa_denuncia")
        if premio > 0:
            contenido.ingreso(p, "vida", premio)
            p.dar_dinero(premio)
        p.cambiar_ciudadania(AJ("prestigio_denuncia"))
        if azar.random() * 100 < AJ("represalia_pct") * self.riesgo():
            st.represalia = ident                                 # vienen a por ti al día siguiente
        p.son("sello_documentos", cat="interfaz")
        return AJ.frase("frases_denuncia", rng=azar, lugar=l.nombre, euros=euros(premio))

    def _al_dia(self, dia=None, azar=AZAR):
        st = self.st()
        if not st.represalia:
            return
        l = self.p.lugares.get(st.represalia)
        st.represalia = ""
        if l is None or not self.si():
            return
        dano = AJ.entero("represalia_dano")
        self.p.j.salud = max(1.0, float(self.p.j.salud) - dano)
        texto = AJ.frase("frases_represalia", rng=azar, lugar=l.nombre, dano=dano)
        self.p.sis.movil.notificar(texto)
        self.p.son("golpe", cat="interfaz")
        self.p.decir(texto)

    # ------------------------------------------------------------------ menús
    def opciones_lugar(self, l):
        """En los locales con ring, bajar a pelear; en una comisaría, denunciar los que conoces (oficios_jugados.extras)."""
        if not self.si() or l is None:
            return []
        if self.es_ring(l) and (self.abierto() or l.id in self.st().conocidos):
            return [Opcion(tr("Bajar al ring clandestino"), lambda: self.menu(l),
                           ayuda=tr("Peleas a puñetazos por una bolsa, de noche, una pelea por noche. Si ganas, la bolsa y fama en la calle; si caes, al hospital. "
                                    "Y puede entrar la policía."))]
        if l.tipo == "comisaria":
            ops = []
            for ident in self.st().conocidos:
                ring = self.p.lugares.get(ident)
                if ring is not None and not self.clausurado(ring):
                    ops.append(Opcion(tr("Denunciar el ring clandestino de {lugar}").format(lugar=ring.nombre), lambda i=ident: self._decir(self.denunciar(i)),
                                      ayuda=tr("Lo precintan una temporada. Sube tu prestigio y te dan una recompensa pequeña, pero los del ring pueden enterarse.")))
            return ops
        return []

    def _decir(self, t):
        if t:
            self.p.app.decir(t, True)

    def menu(self, l):
        app = self.p.app

        def pelear(c):
            def f():
                app.cerrar(m)
                t = self.pelear(l, c["id"])
                if t:
                    app.son("error")
                    app.decir(t, True)
            return f

        def ops():
            out = []
            for c in self.luchas():
                g = min(int(self.p.j.stats.get("ring_" + c["id"], 0)), c["victorias_tope"])
                out.append(Opcion(tr("{nombre}: pones {entrada} y la bolsa es de {bolsa}").format(nombre=c["nombre"][:1].upper() + c["nombre"][1:], entrada=euros(c["entrada"]),
                                                                                                 bolsa=euros(c["premio"] + c["premio_victoria"] * g)),
                                  pelear(c), callado=True,
                                  ayuda=tr("{n} asaltos. Con los puños: Q fija al rival y Espacio golpea. Cada victoria sube la bolsa y la dureza del siguiente.").format(n=c["asaltos"])
                                  if c["asaltos"] > 1 else tr("Un asalto. Con los puños: Q fija al rival y Espacio golpea. Cada victoria sube la bolsa y la dureza del siguiente.")))
            out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return out
        m = Menu(app, tr("El ring clandestino de {lugar}").format(lugar=l.nombre), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [lista_p("ring_calle", tr("Las peleas clandestinas"),
                    {"normal": tr("normal"), "suave": tr("suave"), "no": tr("no")},
                    tr("De noche, en la trastienda de las tabernas y los desguaces, hay un ring clandestino: pones tu parte de la bolsa y peleas a puñetazos de "
                       "verdad, con el combate de siempre. Si ganas, la bolsa, que es dinero negro, y fama en la calle; si caes, al hospital. Puede entrar la "
                       "policía y dejarte sin la bolsa y con la búsqueda encima. En una comisaría puedes denunciar un ring que conozcas: lo precintan una temporada "
                       "y sube tu prestigio, pero los del ring pueden venir a por ti. Con normal, que es lo de serie, todo el riesgo. Con suave, la mitad de "
                       "redadas y de represalias. Con no, no hay ring. En un servidor en línea, si tiene los delitos por tu cuenta."))]
