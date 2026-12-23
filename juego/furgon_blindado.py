"""El furgón blindado que robas en la calle (propuesta de un jugador en el foro: «lo robé, se supone que lleva dinero y no
sé qué hacer con él; los desguaces no lo quieren»). Lo que se puede hacer con él, dicho en cuanto te subes:

- Reventarlo, con granadas o a golpes hasta que explote: las sacas quedan en el suelo, pero algunas revientan con la
  tinta antirrobo y esos billetes manchados valen poco. Toda la policía va hacia allí.
- Abrir la caja con calma: en el garaje de una casa tuya (allí tienes herramientas) o en un sitio apartado, donde no te vea
  nadie, con la radial de la ferretería. Lleva su rato, con el ruido de la radial, y si se acerca la policía o te mueves,
  se para. En el garaje salta menos la tinta.
- La baliza: el furgón lleva una baliza que dice a la central dónde está. Mientras vas en él, la policía no deja de
  buscarte; parad[o|a], se puede arrancar (lleva su rato). Si abres el furgón con la baliza puesta, la policía llega a
  donde estés.
- El dinero es negro (hon_negro): Hacienda puede preguntar por él.

Opción «Furgones blindados robados» (Opciones, Golpes, oficios y encargos): sí, lo de serie; fácil, sin baliza ni tinta;
o no, como antes: solo se saca el dinero reventándolo. En un servidor en línea, el furgón es como antes: lo arbitra él.
Las sacas que le quedan y la baliza van con el furgón: en la calle, en el propio vehículo; en un garaje, en otra localidad y
en la partida guardada, en su ficha (a_dict y de_dict, que llama realismo.averias_a_dict). Así uno abierto sigue abierto, y
uno que no trae el dato en su ficha (una partida anterior a la 1.8.9) está vacío. Su menú sale en el móvil, con Intro junto
a la parte de atrás y, si está guardado, en el menú de la casa.
Subsistema p.sis.furgon. Los números y las frases
(ajuste_furgon_blindado) están en data/datos/golpes_oficios.json y en el editor de mods.
"""
import math
import random

from . import genero
from .ajustes import Ajustes
from .entidades import Objeto
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

GRADOS = ("si", "facil", "no")
MODELO = "blindado"

AJ = Ajustes("ajuste_furgon_blindado", {
    "sacas_min": 3, "sacas_max": 6, "saca_min": 800, "saca_max": 1600, "busqueda_robo": 2, "delito_robo": 3,
    "baliza_nivel": 2, "baliza_cada": 20, "baliza_segundos": 40, "garaje_segundos": 25, "apartado_segundos": 40, "cerca": 8,
    "radio_garaje": 30, "atras_metros": 4, "apartado_civiles": 40, "apartado_policia": 120, "ruido_metros": 60,
    "tinta_reventar": 50, "tinta_apartado": 35, "tinta_garaje": 10, "manchado_pct": 25, "busqueda_baliza": 3, "busqueda_reventar": 3,
    "antes_min": 3000, "antes_max": 6000,
}, {
    "herramienta": ["radial"],
    "frases_robo": [tr("Te llevas un furgón blindado con {sacas} sacas de dinero en la caja fuerte. Ahora, despista a la policía. {baliza}Después llévalo al garaje de una casa "
                       "tuya, o a un sitio apartado con una radial de la ferretería, bájate y pulsa Intro junto a la parte de atrás para abrir la caja. También está en el "
                       "móvil: El furgón blindado.")],
    "frases_robo_baliza": [tr("Lleva una baliza que chiva dónde estás: para y arráncala, con Intro. ")],
    "frases_baliza": [tr("Por la radio de la policía: «La baliza del furgón robado lo sitúa cerca de {calle}.»")],
    "frases_baliza_empieza": [tr("Te pones a arrancar la baliza: cables, tornillos y un plástico que no cede.")],
    "frases_baliza_fuera": [tr("Arrancas la baliza y la tiras por la ventanilla. La central ya no sabe dónde está el furgón.")],
    "frases_abrir_garaje": [tr("Metes el furgón en el garaje, bajas la persiana y te pones con las herramientas. Esto lleva un rato.")],
    "frases_abrir_apartado": [tr("Enchufas la radial y te pones con la puerta de atrás. Chispas y un chirrido que se oye de lejos.")],
    "frases_mitad": [tr("La puerta empieza a ceder: ya va por la mitad.")],
    "frases_abierto": [tr("La puerta de la caja cede. Dentro, {sacas} sacas de dinero: {euros}.")],
    "frases_tinta": [tr("{n} de las sacas revientan con la tinta antirrobo: esos billetes salen manchados y un perista solo te da {euros} por ellos.")],
    "frases_negro": [tr("Es dinero que no puedes justificar: si Hacienda pregunta, tendrás que explicarlo.")],
    "frases_baliza_trae": [tr("La baliza seguía encendida: la policía sabe dónde has abierto el furgón y viene hacia aquí.")],
    "frases_vacio": [tr("El furgón está vacío: la caja ya está abierta.")],
    "frases_reventar": [tr("¡El furgón blindado revienta y las sacas de dinero quedan en el suelo! Toda la policía viene hacia aquí.")],
    "frases_reventar_tinta": [tr("{n} sacas revientan con la tinta antirrobo: lo que hay en el suelo vale menos.")],
    "frases_reventar_vacio": [tr("El furgón revienta, pero dentro no queda nada: ya lo habías vaciado.")],
    "frases_parado": [tr("Para el furgón primero.")],
    "frases_lejos": [tr("Tienes que estar junto al furgón.")],
    "frases_busqueda": [tr("Con la policía buscándote no te da tiempo: despístala antes.")],
    "frases_sin_sitio": [tr("Aquí te ve demasiada gente: hay {n} cerca. Llévalo al garaje de una casa tuya o a un sitio apartado: un camino, el polígono de noche, un descampado.")],
    "frases_policia_cerca": [tr("Hay policía cerca. Así no.")],
    "frases_sin_herramienta": [tr("Fuera de tu garaje hace falta una radial para cortar la puerta: se compra en la ferretería.")],
    "frases_para": [tr("Paras: {motivo}")],
    "frases_motivo_policia": [tr("viene la policía.")],
    "frases_motivo_lejos": [tr("te has alejado del furgón.")],
    "frases_motivo_mueve": [tr("el furgón se está moviendo.")],
    "frases_testigo": [tr("Alguien te ha visto cortando el furgón.")],
    "frases_desguace": [tr("¿Un furgón blindado? Eso no lo compra nadie: lo busca toda la policía. Lo que vale es lo de dentro: ábrelo tú, en tu garaje o donde no te vea nadie.")],
    "frases_como": [tr("Dos formas de sacar el dinero. Reventarlo, con granadas o a golpes: rápido, pero la tinta mancha más sacas y toda la policía va hacia allí. "
                       "O abrir la caja: en el garaje de una casa tuya, con tus herramientas, o en un sitio apartado con una radial de la ferretería. Antes, arranca la "
                       "baliza, o la policía sabrá dónde estás. Y el dinero es negro.")],
}, cero=("busqueda_robo", "delito_robo", "baliza_nivel", "tinta_reventar", "tinta_apartado", "tinta_garaje", "manchado_pct", "busqueda_baliza",
         "busqueda_reventar", "ruido_metros", "apartado_civiles", "apartado_policia"))

_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def grado(p):
    v = p.cfg["furgon_blindado"]
    return v if v in GRADOS else "si"


def activo(p):
    return grado(p) != "no" and not getattr(p, "en_servidor", False)


def es_furgon(v):
    """Un furgón blindado de la calle: los de una misión llevan su etiqueta y van por su cuenta."""
    return v is not None and v.modelo.get("id") == MODELO and not v.tag and not v.muerto


def a_dict(v, d):
    """Con la ficha del vehículo que se guarda (realismo.averias_a_dict): las sacas que le quedan (None, si aún no se sabe
    cuántas lleva porque nadie lo ha robado) y la baliza."""
    if v.modelo.get("id") == MODELO:
        d["fb_sacas"] = getattr(v, "fb_sacas", None)
        d["fb_baliza"] = bool(getattr(v, "fb_baliza", False))


def de_dict(v, d):
    """Al poner en la calle un furgón guardado. Sin el dato en su ficha está vacío: no se sabe si ya lo abriste."""
    if v.modelo.get("id") != MODELO:
        return
    n = d.get("fb_sacas", 0)
    v.fb_sacas = None if n is None else _sacas_ficha(d)
    v.fb_baliza = bool(d.get("fb_baliza"))


def vaciar_ficha(ficha):
    """El que devuelve el seguro tras reventar, sin sacas: las que llevaba se quedaron en el suelo."""
    if ficha.get("modelo") == MODELO:
        ficha["fb_sacas"], ficha["fb_baliza"] = 0, False


def _sacas_ficha(d):
    try:
        return max(0, int(d.get("fb_sacas") or 0))
    except (TypeError, ValueError):
        return 0


class Guardado:
    """Un furgón metido en el garaje de una casa tuya, con lo que hace falta para trabajar en él: escribe en su ficha."""
    vel, muerto = 0.0, False

    def __init__(self, p, ficha, casa):
        self.p, self.ficha, self.casa = p, ficha, casa
        self.x, self.y = casa.x, casa.y

    def sigue(self):
        return any(f is self.ficha for f in self.p.j.garajes.get(self.casa.id, []))

    def dist(self, x, y):
        return math.hypot(self.x - x, self.y - y)

    @property
    def fb_sacas(self):
        return _sacas_ficha(self.ficha)

    @fb_sacas.setter
    def fb_sacas(self, n):
        self.ficha["fb_sacas"] = n

    @property
    def fb_baliza(self):
        return bool(self.ficha.get("fb_baliza"))

    @fb_baliza.setter
    def fb_baliza(self, si):
        self.ficha["fb_baliza"] = si


def frase_desguace(v):
    """Lo que dice el del desguace de un furgón blindado robado con la opción puesta (desguace.por_que_no), o vacío."""
    return _frase("frases_desguace") if v is not None and v.modelo.get("id") == MODELO and getattr(v, "fb_sacas", None) is not None else ""


def _frase(k, rng=random, **kw):
    t = genero.resolver(AJ.frase(k, rng=rng, **kw))
    return t[:1].upper() + t[1:]


@registrar
class FurgonBlindado(Subsistema):
    nombre = "furgon"

    def __init__(self, p):
        super().__init__(p)
        self.tarea = None                                       # lo que estás haciendo con el furgón: {"que", "v", "t", "total", "canal", "sitio"}
        self._t_baliza = 0.0

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    def activo(self):
        return activo(self.p)

    # ------------------------------------------------------------------ cuál y dónde
    def cerca(self):
        """El furgón robado en el que vas o junto al que estás, o None."""
        p = self.p
        v = p.j.veh
        if es_furgon(v) and getattr(v, "fb_sacas", None) is not None:
            return v
        x, y = p.pos()
        lista = [v for v in p.vehiculos if es_furgon(v) and getattr(v, "fb_sacas", None) is not None and v.dist(x, y) <= AJ("cerca")]
        return min(lista, key=lambda v: v.dist(x, y)) if lista else None

    def garaje(self):
        """El garaje de una casa tuya, aquí al lado, o None."""
        p = self.p
        x, y = p.pos()
        for pid in p.j.propiedades:
            l = p.lug(pid)
            if l is not None and l.mapa == p.mundo.id and int(l.get("garaje", 0) or 0) > 0 and not p.alquilada(l.id) and math.hypot(l.x - x, l.y - y) <= AJ("radio_garaje"):
                return l
        return None

    def gente_cerca(self, radio):
        x, y = self.p.pos()
        return [q for q in self.p.personas if not q.muerto and q.tipo == "civil" and q.dist(x, y) < radio]

    def policia_cerca(self):
        p = self.p
        x, y = p.pos()
        r = AJ("apartado_policia")
        return (any(q.tipo == "policia" and not q.muerto and q.dist(x, y) < r for q in p.personas)
                or any(p.es_patrulla(v) and v.dist(x, y) < r for v in p.vehiculos))

    def sitio(self):
        """("garaje" | "apartado", motivo para no poder): dónde se puede abrir ahora."""
        if self.garaje() is not None:
            return "garaje", ""
        if self.policia_cerca():
            return "", _frase("frases_policia_cerca")
        gente = self.gente_cerca(AJ("apartado_civiles"))
        if gente:
            return "", _frase("frases_sin_sitio", n=len(gente))
        return "apartado", ""

    # ------------------------------------------------------------------ al robarlo
    def _al_robar(self, v, azar=_AZAR):
        p = self.p
        a, b = sorted((AJ.entero("sacas_min"), AJ.entero("sacas_max")))
        v.fb_sacas = azar.randint(max(1, a), max(1, b))
        v.fb_baliza = grado(p) == "si"
        self._t_baliza = p.t
        p.j.stats["furgones_robados"] = p.j.stats.get("furgones_robados", 0) + 1
        p.son("notificacion", cat="interfaz", vol=0.6)
        p.decir(_frase("frases_robo", sacas=v.fb_sacas, baliza=_frase("frases_robo_baliza") if v.fb_baliza else ""), True)
        if AJ("delito_robo"):
            p.delito(AJ("delito_robo"), tr("robo de un furgón blindado"), siempre=True)
        if AJ.entero("busqueda_robo"):
            p.poner_busqueda(AJ.entero("busqueda_robo"))

    # ------------------------------------------------------------------ cada momento
    def _al_tiempo(self, minutos, dt=0.0):
        p = self.p
        if not self.activo():
            return
        v = p.j.veh
        if es_furgon(v) and getattr(v, "robado", False) and getattr(v, "fb_sacas", None) is None:
            self._al_robar(v)
        if es_furgon(v) and getattr(v, "fb_baliza", False) and AJ.entero("baliza_nivel") and p.t - self._t_baliza >= AJ("baliza_cada"):
            self._t_baliza = p.t
            if p.j.estrellas < AJ.entero("baliza_nivel"):
                p.poner_busqueda(AJ.entero("baliza_nivel"))
                calle = p.mundo.describir(*p.pos()) if hasattr(p.mundo, "describir") else p.mundo.nombre
                p.decir(_frase("frases_baliza", calle=calle), canal="policia")
        if self.tarea and dt:
            self._seguir(dt)

    def _seguir(self, dt):
        p, ta = self.p, self.tarea
        v = ta["v"]
        x, y = p.pos()
        motivo = ""
        guardado = isinstance(v, Guardado)
        if v.muerto or (guardado and not v.sigue()) or (p.j.veh is not v and v.dist(x, y) > AJ("radio_garaje" if guardado else "cerca")):
            motivo = _frase("frases_motivo_lejos")
        elif abs(v.vel) > 0.5:
            motivo = _frase("frases_motivo_mueve")
        elif self.policia_cerca():
            motivo = _frase("frases_motivo_policia")
        if motivo:
            self._parar()
            p.son("error", cat="interfaz")
            p.decir(_frase("frases_para", motivo=motivo), True)
            return
        antes = ta["t"]
        ta["t"] -= dt
        if ta["que"] == "abrir":
            if antes > ta["total"] / 2 >= ta["t"]:
                p.decir(_frase("frases_mitad"))
            if ta["sitio"] == "apartado" and not ta.get("visto") and self.gente_cerca(AJ("ruido_metros")):
                ta["visto"] = True                               # el chirrido de la radial se oye de lejos
                p.decir(_frase("frases_testigo"))
                p.delito(2, tr("reventar un furgón blindado"))
        if ta["t"] <= 0:
            self._parar()
            p.decir(self._acabar_abrir(ta) if ta["que"] == "abrir" else self._acabar_baliza(ta), True)

    def _parar(self):
        ta, self.tarea = self.tarea, None
        if ta and ta.get("canal") is not None:
            ta["canal"].parar()

    # ------------------------------------------------------------------ lo que haces con él
    def motivo(self, v, que):
        """Por qué no se puede empezar ahora, o vacío."""
        p = self.p
        if v is None:
            return _frase("frases_lejos")
        if abs(v.vel) > 0.5:
            return _frase("frases_parado")
        if que == "abrir":
            if not v.fb_sacas:
                return _frase("frases_vacio")
            if p.j.estrellas > 0:
                return _frase("frases_busqueda")
            donde, mot = self.sitio()
            if mot:
                return mot
            if donde == "apartado" and not any(int(p.j.objetos.get(h, 0) or 0) > 0 for h in AJ.lista("herramienta")):
                return _frase("frases_sin_herramienta")
        return ""

    def abrir(self, v=None):
        p, v = self.p, v or self.cerca()
        mot = self.motivo(v, "abrir")
        if mot:
            p.son("error", cat="interfaz")
            return mot
        donde, _ = self.sitio()
        total = AJ("garaje_segundos" if donde == "garaje" else "apartado_segundos")
        self.tarea = {"que": "abrir", "v": v, "t": total, "total": total, "sitio": donde, "canal": p.son("fb_radial", bucle=True, xy=(v.x, v.y), vol=0.8)}
        return _frase("frases_abrir_" + donde)

    def arrancar_baliza(self, v=None):
        p, v = self.p, v or self.cerca()
        mot = self.motivo(v, "baliza")
        if mot:
            p.son("error", cat="interfaz")
            return mot
        if not getattr(v, "fb_baliza", False):
            return tr("Este furgón ya no lleva baliza.")
        total = AJ("baliza_segundos")
        self.tarea = {"que": "baliza", "v": v, "t": total, "total": total, "sitio": "", "canal": p.son("ganzua", bucle=True, vol=0.7)}
        return _frase("frases_baliza_empieza")

    def _acabar_baliza(self, ta):
        ta["v"].fb_baliza = False
        self.p.son("fp_sobre", cat="interfaz", vol=0.5)
        return _frase("frases_baliza_fuera")

    def _sacas(self, n, tinta_pct, azar=_AZAR):
        """(limpio, manchado, sacas manchadas): lo que vale lo de dentro, con la tinta antirrobo que salta en algunas."""
        limpio = manchado = 0
        manchadas = 0
        sin_tinta = grado(self.p) == "facil"
        for _ in range(max(0, int(n))):
            e = int(AJ.entre("saca_min", "saca_max", rng=azar))
            if not sin_tinta and azar.uniform(0, 100) < tinta_pct:
                manchadas += 1
                manchado += int(e * AJ("manchado_pct") / 100.0)
            else:
                limpio += e
        return limpio, manchado, manchadas

    def _acabar_abrir(self, ta, azar=_AZAR):
        p, v = self.p, ta["v"]
        p.son("fb_abrir", xy=(v.x, v.y), vol=0.9)
        limpio, manchado, manchadas = self._sacas(v.fb_sacas, AJ("tinta_garaje" if ta["sitio"] == "garaje" else "tinta_apartado"), azar)
        sacas, v.fb_sacas = v.fb_sacas, 0
        total = limpio + manchado
        p.dar_dinero(total)
        p.hon_negro(total)
        p.j.stats["furgones_abiertos"] = p.j.stats.get("furgones_abiertos", 0) + 1
        partes = [_frase("frases_abierto", sacas=sacas, euros=euros(limpio + manchado))]
        if manchadas:
            p.son("fb_tinta", xy=(v.x, v.y), vol=0.8)
            partes.append(_frase("frases_tinta", n=manchadas, euros=euros(manchado)))
        partes.append(_frase("frases_negro"))
        if getattr(v, "fb_baliza", False) and AJ.entero("busqueda_baliza"):
            partes.append(_frase("frases_baliza_trae"))
            p.poner_busqueda(AJ.entero("busqueda_baliza"))
        return " ".join(partes)

    def al_reventar(self, v, x, y, azar=_AZAR):
        """combate.explotar: el furgón revienta y deja las sacas en el suelo. Con la opción en no, como siempre."""
        p = self.p
        n = getattr(v, "fb_sacas", None)
        if n is not None and n <= 0:                             # ya estaba abierto: también con la opción en no
            p.decir(_frase("frases_reventar_vacio"))
        elif not self.activo():
            o = Objeto("dinero", tr("Sacas de dinero del furgón"), *p.mundo.punto_libre(x, y))
            o.valor = azar.randint(*sorted((AJ.entero("antes_min"), AJ.entero("antes_max"))))
            p.objetos.append(o)
            p.decir(_frase("frases_reventar"))
        else:
            if n is None:
                a, b = sorted((AJ.entero("sacas_min"), AJ.entero("sacas_max")))
                n = azar.randint(max(1, a), max(1, b))
            limpio, manchado, manchadas = self._sacas(n, AJ("tinta_reventar"), azar)
            o = Objeto("dinero", tr("Sacas de dinero del furgón"), *p.mundo.punto_libre(x, y))
            o.valor = limpio + manchado
            p.objetos.append(o)
            v.fb_sacas = 0
            p.decir(_frase("frases_reventar") + (" " + _frase("frases_reventar_tinta", n=manchadas) if manchadas else ""))
        if self.tarea and self.tarea.get("v") is v:
            self._parar()
        if (n is None or n > 0) and p.mundo.policia and AJ.entero("busqueda_reventar"):
            p.poner_busqueda(AJ.entero("busqueda_reventar"))

    # ------------------------------------------------------------------ el móvil
    def estado_txt(self, v):
        if not v.fb_sacas:
            return _frase("frases_vacio")
        partes = [tr("Furgón blindado: {n} sacas en la caja fuerte").format(n=v.fb_sacas)]
        if getattr(v, "fb_baliza", False):
            partes.append(tr("con la baliza puesta"))
        donde, mot = self.sitio()
        partes.append(tr("aquí se puede abrir en tu garaje") if donde == "garaje" else tr("aquí se puede abrir con una radial") if donde else mot.rstrip("."))
        return ". ".join(partes) + "."

    def opciones_movil(self, Opcion_=Opcion):
        if not self.activo() or self.cerca() is None:
            return []
        o = Opcion_(tr("El furgón blindado"), self.menu, ayuda=tr("Las sacas que lleva, la baliza, abrir la caja y cómo se saca el dinero. "
                                                                  "También sale con Intro junto a la parte de atrás del furgón."))
        o.grupo_movil = "ahora"                                  # es lo que tienes entre manos: con el móvil por categorías, arriba
        return [o]

    def intro(self):
        """Intro (partida.interactuar): junto a la parte de atrás del furgón, o parad[o|a] en él, su menú. True si se ha abierto.
        Pegad[o|a] atrás gana a lo de alrededor; más lejos, solo si no hay otra cosa a mano."""
        p = self.p
        v = self.cerca() if self.activo() and self.tarea is None else None
        if v is None or abs(v.vel) > 0.5:
            return False
        x, y = p.pos()
        r = math.radians(v.rumbo)
        atras = math.hypot(v.x - 3 * math.sin(r) - x, v.y - 3 * math.cos(r) - y)
        if p.j.veh is v or atras > AJ("atras_metros"):
            if p.lugar_al_alcance() or any(not q.muerto and q.dist(x, y) < 3.5 for q in p.personas) or any(o.dist(x, y) <= 3 for o in p.objetos):
                return False
        self.menu()
        return True

    def opciones_garaje(self, l):
        """En el menú de una casa tuya (menus_lugar.py): los furgones de su garaje que aún llevan sacas."""
        p = self.p
        if not self.activo() or l.id not in p.j.propiedades:
            return []
        out = []
        for f in p.j.garajes.get(l.id, []):
            if f.get("modelo") == MODELO and _sacas_ficha(f):
                g = Guardado(p, f, l)
                out.append(Opcion(tr("Abrir el furgón blindado del garaje: {n} sacas").format(n=g.fb_sacas), lambda g=g: self.menu(g),
                                  ayuda=tr("Lo trabajas dentro, con la persiana bajada y tus herramientas: arrancar la baliza y abrir la caja fuerte. Lleva su rato; "
                                           "no te alejes de la puerta.")))
        return out

    def menu(self, guardado=None):
        p = self.p

        def hacer(fn):
            def f():
                t = fn()
                if t:
                    p.app.decir(t, True)
                if self.tarea:                                    # se hace en el mundo, con su sonido: un menú abierto pararía el tiempo
                    while p.app.pila and p.app.pila[-1] is not p and p in p.app.pila:
                        p.app.cerrar(p.app.pila[-1])
                else:
                    m.refrescar(False)
            return f

        def ops():
            v = guardado if guardado is not None and guardado.sigue() else self.cerca()
            if v is None:
                return [Opcion(tr("Volver"), lambda: p.app.cerrar(m))]
            out = [Opcion(lambda: self.estado_txt(v), ayuda=tr("Cómo está el furgón y si aquí se puede abrir."))]
            if v.fb_sacas:
                out.append(Opcion(tr("Abrir la caja fuerte"), hacer(lambda: self.abrir(v)), callado=True,
                                  ayuda=tr("En el garaje de una casa tuya, o en un sitio apartado con una radial. Lleva su rato, parad[o|a] y sin la policía "
                                           "cerca: si te mueves o llega, se para.")))
            if getattr(v, "fb_baliza", False):
                out.append(Opcion(tr("Arrancar la baliza"), hacer(lambda: self.arrancar_baliza(v)), callado=True,
                                  ayuda=tr("Mientras la lleva, la policía sabe dónde está el furgón y no deja de buscarte.")))
            out.append(Opcion(tr("Cómo se saca el dinero"), lambda: p.app.decir(_frase("frases_como"), True), ayuda=tr("Las formas de sacarlo, con sus riesgos.")))
            out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
            return out
        m = Menu(p.app, tr("El furgón blindado"), ops)
        p.app.abrir(m)
        return m


def opciones(lista_p):
    return [lista_p("furgon_blindado", tr("Furgones blindados robados"),
                    {"si": tr("sí, con baliza y tinta"), "facil": tr("fácil, sin baliza ni tinta"), "no": tr("no, solo reventarlo")},
                    tr("Con sí, que es lo de serie, al robar un furgón blindado en la calle se te dice lo que puedes hacer con él. Su menú sale con Intro junto a la parte de atrás, "
                       "en el móvil, El furgón blindado, y, si lo guardas en tu garaje, en el menú de esa casa. Reventarlo, con granadas o a golpes, deja las sacas en el suelo; abrir la caja con calma se hace en el garaje de una "
                       "casa tuya o en un sitio apartado con una radial de la ferretería, parad[o|a] y sin la policía cerca. Lleva una baliza que chiva tu "
                       "posición mientras vas en él: arráncala antes de abrirlo. Algunas sacas revientan con tinta antirrobo y esos billetes valen poco, "
                       "más si lo revientas. El dinero es negro. Con fácil, sin baliza ni tinta. Con no, como antes: solo se saca el dinero reventándolo. "
                       "En un servidor en línea, siempre como antes."))]
