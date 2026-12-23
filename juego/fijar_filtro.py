"""A quién fija la Q (foro): a todos los enemigos, como siempre, o solo a las bandas, a la policía o a los peatones.

Alt Q pasa de uno a otro y lo dice; también está en Opciones, Combate y dificultad, y en el menú de acciones del mando.
Vale para todo el mundo, sin trucos. Mayúsculas Q sigue fijando a cualquiera, elijas lo que elijas.

- Todos: los enemigos, como siempre.
- Bandas: la gente de una banda, te haya atacado o no, y los demás que van a por ti sin ser policías ni peatones.
- Policía: los agentes, sus coches y su helicóptero, te busquen o no.
- Peatones: la gente de la calle. Con «Poder atacar a la gente de la calle» en no, no se les fija, y se dice por qué.

Lo que el juego fija solo (al caer uno, el siguiente; al disparar sin haber fijado) prefiere a los del grupo elegido,
pero siempre entre quienes van a por ti: nunca pasa solo a alguien que no te ha hecho nada."""
import pygame

from .entidades import Persona
from .i18n import tr
from .subsistemas import Subsistema, registrar

FILTROS = ("todos", "bandas", "policia", "peatones")


def nombre(f):
    return {"todos": tr("a todos los enemigos"), "bandas": tr("solo a las bandas"), "policia": tr("solo a la policía"),
            "peatones": tr("solo a los peatones")}[f]


def opciones(si_no, lista_p, D):
    return [
        lista_p("fijar_filtro", tr("A quién fija la Q"), {f: nombre(f) for f in FILTROS},
                tr("A quién recorre la Q al fijar un blanco. A todos los enemigos, que es lo de serie: a quien va a por ti, como siempre. Solo a las bandas: "
                   "a la gente de cualquier banda, te haya atacado o no, y a los demás que van a por ti sin ser policías. Solo a la policía: a los agentes, sus coches y su helicóptero, "
                   "te busquen o no. Solo a los peatones: a la gente de la calle, si tienes en sí que se la pueda atacar. Se cambia también jugando, sin venir aquí, con Alt Q, y con el "
                   "mando, en el menú de acciones. Mayúsculas Q sigue fijando a cualquiera.")),
    ]


@registrar
class FijarFiltro(Subsistema):
    nombre = "fijar_filtro"

    def actual(self):
        f = self.p.cfg["fijar_filtro"]
        return f if f in FILTROS else "todos"

    # ------------------------------------------------------------------ las teclas
    def tecla_alt(self, k):
        """Alt Q. Devuelve True si la tecla era suya."""
        if k != pygame.K_q:
            return False
        self.cambiar()
        return True

    def cambiar(self):
        p = self.p
        f = FILTROS[(FILTROS.index(self.actual()) + 1) % len(FILTROS)]
        p.cfg["fijar_filtro"] = f
        p.son("tono_apuntado", cat="interfaz", vol=0.6)
        if p.objetivo is not None and f != "todos" and self.grupo(p.objetivo) != f:
            p.objetivo = None                                    # el que tenías fijado no es de estos
        n = len(self.lista())
        p.decir(tr("La Q fija {a_quien}.").format(a_quien=nombre(f)) + " " + (
            self.nadie() if not n else tr("Hay uno cerca.") if n == 1 else tr("Hay {n} cerca.").format(n=n)), True)

    # ------------------------------------------------------------------ a quién se fija
    def grupo(self, e):
        """«bandas», «policia», «peatones» o None: de qué grupo es alguien, o un vehículo."""
        if isinstance(e, Persona):
            if e.tipo in ("policia", "perro_policia"):
                return "policia"
            if e.tipo == "banda" or (e.tipo == "enemigo" and (e.hostil or e.tag == "aviso")):
                return "bandas"
            if e.tipo == "civil":
                return "peatones"
            return None
        if e not in self.p.vehiculos:                            # otro jugador de un servidor
            return None
        if self.p.es_patrulla(e) or e.tag == "helicoptero":
            return "policia"
        return "bandas" if e.hostil else None

    def lista(self):
        """Lo que recorre la Q ahora."""
        f = self.actual()
        if f == "todos":
            return self.p._objetivos(False)
        return [e for e in self.p._objetivos(True) if self.grupo(e) == f]

    def sola(self):
        """Lo que fija el juego por su cuenta: los del grupo elegido que van a por ti y, si no hay, los demás que van a por ti."""
        todos = self.p._objetivos(False)
        f = self.actual()
        return [e for e in todos if self.grupo(e) == f] or todos if f != "todos" else todos

    def nadie(self):
        """Lo que se dice si no hay nadie de ese grupo cerca."""
        f = self.actual()
        if f == "todos":
            return tr("No hay enemigos cerca.")
        if f == "peatones":
            from . import caos
            if not caos.peatones_ok(self.p):
                return tr("Ahora no se puede atacar a la gente de la calle, así que no se la fija. Se cambia en Opciones, La calle.")
            return tr("No hay peatones cerca.")
        return tr("No hay gente de las bandas cerca.") if f == "bandas" else tr("No hay policías cerca.")
