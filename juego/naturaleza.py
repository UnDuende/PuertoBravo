"""La naturaleza: pasear, observar animales y sentarse a escuchar el campo (issue 203).

Los sitios de naturaleza son lugares con un entorno («naturaleza» en el lugar: el campo abierto, la granja, la ribera, la
espesura, las dunas...). En su menú:
- Pasear un rato: pasa una hora, sube el ánimo y se cuenta el paseo, distinto de día y de noche.
- Observar animales: un rato quiet[o|a] y, si hay suerte, se deja ver uno de los animales de ese entorno, de esa hora y de
  esa estación; suena y se apunta en el cuaderno de campo. Hay que volver a distintas horas y estaciones para verlos todos.
- Sentarse a escuchar: un rato en silencio con los sonidos del sitio, que también sube el ánimo.
- El cuaderno de campo: lo que has visto, cuántas veces, y cuánto te falta.

Además, por las zonas de naturaleza (barrios con «naturaleza») suenan de vez en cuando, a tu alrededor, los sonidos sueltos
del entorno: pájaros, vacas, el gallo, el búho de noche, el viento en las dunas.

Opciones (Vida, reputación y consecuencias): «Naturaleza: pasear, observar animales y escuchar» (sí o no), «Sonidos sueltos
de la naturaleza» (normales, pocos, muchos o no) y «Animales que se dejan ver» (normales, fáciles o difíciles). Los números,
las frases, los entornos y los animales están en data/datos/naturaleza.json, editables con el editor de mods.
Subsistema p.sis.naturaleza; el estado en j.naturaleza (estado_naturaleza.py).
"""
import math
import random

from .ajustes import Ajustes
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar
from . import ocio

AJ = Ajustes("ajuste_naturaleza", {
    "paseo_horas": 1, "paseo_animo": 6, "observar_minutos": 45, "escuchar_minutos": 20, "escuchar_animo": 4, "nuevo_animo": 3,
    "prob_ver": 70, "noche_desde": 21, "noche_hasta": 6, "sonido_cada": 40, "sonido_vol": 0.45, "sonido_cerca": 12, "sonido_lejos": 45,
    "sonidos_pocos": 0.5, "sonidos_muchos": 1.8, "ver_faciles": 1.4, "ver_dificiles": 0.6,
}, {
    "frases_nada": [tr("Te quedas quiet[o|a] un buen rato. Se oye todo, pero hoy no se deja ver nada: otra vez será.")],
    "frases_nuevo": [tr("Lo apuntas en tu cuaderno de campo: {animal}. Llevas {n} de {total}.")],
    "frases_otra_vez": [tr("{animal}: ya lo tenías en el cuaderno. Lo has visto {veces} veces.")],
    "frases_cuaderno_vacio": [tr("Tu cuaderno de campo está en blanco. Busca un sitio tranquilo en el campo y observa.")],
    "frases_cuaderno": [tr("Tu cuaderno de campo: {n} de {total} animales vistos. {lista}.")],
    "frases_completo": [tr("¡Cuaderno de campo completo! Has visto todos los animales de la comarca.")],
}, cero=("paseo_animo", "escuchar_animo", "nuevo_animo", "escuchar_minutos", "noche_desde", "noche_hasta"))

ENTORNOS = {}          # {id: entorno de los datos}
ANIMALES = []          # los animales que se pueden ver, de los datos
_AZAR = random.Random()                                       # sus tiradas no tocan el azar del resto del juego


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def configurar(d):
    ENTORNOS.clear()
    for e in d.get("entornos_naturaleza", []):
        if isinstance(e, dict) and e.get("id"):
            ENTORNOS[str(e["id"])] = e
    ANIMALES[:] = [a for a in d.get("animales_naturaleza", []) if isinstance(a, dict) and a.get("id") and a.get("nombre")]


def entorno(ident):
    return ENTORNOS.get(str(ident)) if ident else None


def entorno_de(l):
    """El entorno de un lugar, o None si no es un sitio de naturaleza."""
    return entorno(l.get("naturaleza")) if l is not None else None


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def de_noche(p):
    h = int(p.reloj // 60) % 24
    desde, hasta = AJ.entero("noche_desde"), AJ.entero("noche_hasta")
    return h >= desde or h < hasta


def puede_verse(p, a, ent_id, noche=None):
    """¿Se puede ver este animal aquí y ahora? Por su entorno, su momento del día y su estación."""
    if ent_id not in (a.get("entornos") or []):
        return False
    noche = de_noche(p) if noche is None else noche
    momento = a.get("momento") or "siempre"
    if (momento == "dia" and noche) or (momento == "noche" and not noche):
        return False
    ests = a.get("estaciones") or []
    return not ests or ocio.estacion(p)[0] in ests


@registrar
class Naturaleza(Subsistema):
    nombre = "naturaleza"

    def __init__(self, p):
        super().__init__(p)
        self._t = 0.0
        self._siguiente = None

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    def activo(self):
        return _cfg(self.p, "naturaleza", True) is not False

    def st(self):
        return self.j.naturaleza

    # ------------------------------------------------------------------ los sonidos sueltos de cada zona
    def factor_sonidos(self):
        g = _cfg(self.p, "naturaleza_sonidos", "normales")
        return 0.0 if g == "no" else AJ("sonidos_pocos") if g == "pocos" else AJ("sonidos_muchos") if g == "muchos" else 1.0

    def entorno_aqui(self):
        """El entorno de la zona en la que estás (el barrio con «naturaleza»), o None."""
        p = self.p
        mundo = getattr(p, "mundo", None)
        if mundo is None or not hasattr(mundo, "barrio"):
            return None
        return entorno(mundo.barrio(*p.pos()).get("naturaleza"))

    def _al_tiempo(self, minutos=0, dt=0.0):
        p = self.p
        f = self.factor_sonidos() if self.activo() else 0.0
        ent = self.entorno_aqui() if f > 0 and p.j.veh is None else None
        if ent is None:
            self._t, self._siguiente = 0.0, None
            return
        if self._siguiente is None:
            self._siguiente = AJ("sonido_cada") / f * _AZAR.uniform(0.5, 1.5)
        self._t += float(dt or 0.0)
        if self._t < self._siguiente:
            return
        self._t, self._siguiente = 0.0, None
        self.sonido_suelto(ent)

    def sonido_suelto(self, ent, azar=_AZAR):
        """Un sonido del entorno a tu alrededor, a unos metros y en una dirección cualquiera. Devuelve su nombre."""
        p = self.p
        lista = _textos(ent.get("sonidos_noche")) if de_noche(p) else []
        lista = lista or _textos(ent.get("sonidos"))
        if not lista:
            return None
        nombre = azar.choice(lista)
        x, y = p.pos()
        ang = azar.uniform(0, 2 * math.pi)
        d = azar.uniform(AJ("sonido_cerca"), max(AJ("sonido_cerca"), AJ("sonido_lejos")))
        p.son(nombre, xy=(x + math.cos(ang) * d, y + math.sin(ang) * d), cat="ambiente", vol=AJ("sonido_vol"))
        return nombre

    # ------------------------------------------------------------------ lo que se hace en un sitio de naturaleza
    def _contar(self, horas=0.0, animo=0.0):
        p = self.p
        self.st().paseos = int(self.st().paseos) + 1
        if animo:
            p.cambiar_animo(animo)
        if horas:
            p.pasar_horas(horas)

    def pasear(self, l):
        p = self.p
        ent = entorno_de(l)
        if ent is None:
            return ""
        frases = (_textos(ent.get("paseo_noche")) if de_noche(p) else []) or _textos(ent.get("paseo"))
        lista = _textos(ent.get("sonidos_noche")) if de_noche(p) else []
        lista = lista or _textos(ent.get("sonidos"))
        if lista:
            p.son(_AZAR.choice(lista), cat="ambiente", vol=0.6)
        self._contar(AJ("paseo_horas"), AJ("paseo_animo"))
        return _AZAR.choice(frases) if frases else tr("Das un paseo tranquilo por {l}.").format(l=l.nombre)

    def escuchar(self, l):
        p = self.p
        ent = entorno_de(l)
        if ent is None:
            return ""
        lista = (_textos(ent.get("sonidos_noche")) if de_noche(p) else []) or _textos(ent.get("sonidos"))
        for k, nombre in enumerate(lista[:3]):
            p.son(nombre, cat="ambiente", vol=0.55 - 0.1 * k)
        frases = _textos(ent.get("escuchar"))
        self._contar(AJ("escuchar_minutos") / 60.0, AJ("escuchar_animo"))
        return _AZAR.choice(frases) if frases else tr("Te sientas a escuchar un rato. Se te van las prisas.")

    def factor_ver(self):
        g = _cfg(self.p, "naturaleza_avistamientos", "normales")
        return AJ("ver_faciles") if g == "faciles" else AJ("ver_dificiles") if g == "dificiles" else 1.0

    def posibles(self, ent_id, noche=None):
        return [a for a in ANIMALES if puede_verse(self.p, a, ent_id, noche)]

    def observar(self, l, azar=_AZAR):
        """Un rato quiet[o|a]: si hay suerte, un animal de aquí se deja ver y se apunta en el cuaderno. Devuelve lo que se dice."""
        p = self.p
        ent = entorno_de(l)
        if ent is None:
            return ""
        self._contar(AJ("observar_minutos") / 60.0)
        posibles = self.posibles(ent["id"])
        if not posibles or azar.random() * 100 >= min(100.0, AJ("prob_ver") * self.factor_ver()):
            return AJ.frase("frases_nada", rng=azar)
        pesos = [max(1.0, float(a.get("prob", 30) or 30)) for a in posibles]
        a = azar.choices(posibles, weights=pesos)[0]
        if a.get("sonido"):
            p.son(str(a["sonido"]), cat="ambiente", vol=0.7)
        return str(a.get("frase") or "") + " " + self.apuntar(a)

    def apuntar(self, a):
        """Apunta un animal en el cuaderno de campo; devuelve la frase que lo dice."""
        p, st = self.p, self.st()
        veces = int(st.vistos.get(a["id"], 0)) + 1
        st.vistos[a["id"]] = veces
        total = len(ANIMALES)
        if veces > 1:
            return AJ.frase("frases_otra_vez", animal=a["nombre"], veces=veces)
        st.primero[a["id"]] = int(p.dia)
        p.son("mision_ok", cat="interfaz", vol=0.5)
        if AJ("nuevo_animo"):
            p.cambiar_animo(AJ("nuevo_animo"))
        t = AJ.frase("frases_nuevo", animal=a["nombre"], n=self.vistos(), total=total)
        if not st.completo and total and self.vistos() >= total:
            st.completo = True
            p.son("aplausos", cat="interfaz", vol=0.6)
            t += " " + AJ.frase("frases_completo")
        return t

    def vistos(self):
        ids = {a["id"] for a in ANIMALES}
        return sum(1 for k in self.st().vistos if k in ids)

    def cuaderno_txt(self):
        st = self.st()
        vistos = [a for a in ANIMALES if a["id"] in st.vistos]
        if not vistos:
            return AJ.frase("frases_cuaderno_vacio")
        lista = ", ".join(tr("{animal}, {veces} veces").format(animal=a["nombre"], veces=st.vistos[a["id"]]) for a in vistos)
        return AJ.frase("frases_cuaderno", n=len(vistos), total=len(ANIMALES), lista=lista)

    def es_sitio(self, l):
        """¿Abre este lugar el menú de un sitio de naturaleza? Con su entorno, o si es una cuadra o un camino para montar."""
        return l is not None and ((self.activo() and entorno_de(l) is not None) or bool(l.get("montar_caballo")) or bool(l.get("cuadra_caballos")))

    def opciones_lugar(self, l):
        if not self.activo() or entorno_de(l) is None:
            return []
        p = self.p

        def decir(fn):
            def g():
                t = fn(l)
                if t:
                    p.app.decir(t, True)
            return g
        ent = entorno_de(l)
        return [
            Opcion(tr("Pasear un rato por {e}").format(e=ent.get("nombre", l.nombre)), decir(self.pasear), callado=True,
                   ayuda=tr("Una hora de paseo sin prisa: se cuenta lo que ves y oyes, distinto de día y de noche, y sube tu ánimo.")),
            Opcion(tr("Observar animales"), decir(self.observar), callado=True,
                   ayuda=tr("Te quedas quiet[o|a] un rato a ver qué se deja ver. Cada sitio tiene sus animales, unos de día y otros de noche, y algunos "
                            "solo en su estación. Lo que ves se apunta en tu cuaderno de campo.")),
            Opcion(tr("Sentarte a escuchar"), decir(self.escuchar), callado=True,
                   ayuda=tr("Un rato en silencio con los sonidos de este sitio. Descansa la cabeza y sube un poco el ánimo.")),
            Opcion(lambda: tr("Tu cuaderno de campo: {n} de {t}").format(n=self.vistos(), t=len(ANIMALES)), lambda: p.app.decir(self.cuaderno_txt(), True), callado=True,
                   ayuda=tr("Los animales que has visto y cuántas veces. Para completarlo hay que volver a distintos sitios, de día y de noche, y en cada estación.")),
        ]


def opciones(lista_p, si_no, D):
    """Las opciones, en Vida, reputación y consecuencias (menus_opciones.py)."""
    return [
        si_no("naturaleza", tr("Naturaleza: pasear, observar animales y escuchar"),
              tr("Con sí, que es lo de serie, en los sitios de naturaleza (los caminos, los prados, las granjas, la ribera del río, la espesura y las dunas "
                 "de Tierra Mansa, y los que traigan los mods) puedes pasear un rato, observar animales y apuntarlos en tu cuaderno de campo, o sentarte "
                 "a escuchar. Todo sube el ánimo. Y por esas zonas suenan a tu alrededor los pájaros, el ganado o el viento. Con no, no sale nada de esto.")),
        lista_p("naturaleza_sonidos", tr("Sonidos sueltos de la naturaleza"),
                {"normales": tr("normales"), "pocos": tr("pocos"), "muchos": tr("muchos"), "no": tr("no")},
                tr("Cada cuánto suena algo a tu alrededor al ir a pie por una zona de naturaleza: un pájaro, una vaca, el búho de noche, el viento en las "
                   "dunas. Con normales, que es lo de serie, lo de los datos; con pocos, la mitad; con muchos, casi el doble; con no, solo el ambiente de siempre."),
                depende=D("naturaleza")),
        lista_p("naturaleza_avistamientos", tr("Animales que se dejan ver"),
                {"normales": tr("normales"), "faciles": tr("fáciles"), "dificiles": tr("difíciles")},
                tr("Lo fácil que es ver un animal al observar. Con normales, que es lo de serie, lo de los datos; con fáciles, casi siempre se ve alguno; "
                   "con difíciles, hay que tener más paciencia."),
                depende=D("naturaleza")),
    ]
