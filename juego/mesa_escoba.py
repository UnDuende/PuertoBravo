"""La escoba del quince con la baraja española, de dos a cuatro jugadores, cada uno por su cuenta.

Cada carta vale su número del as al siete; la sota, ocho; el caballo, nueve, y el rey, diez. Se reparten tres a cada uno y
cuatro boca arriba en la mesa (si suman quince, o treinta, se las lleva quien reparte y es escoba). En tu turno juegas una
carta: si con una o más de la mesa suma quince, te las llevas, y si dejas la mesa vacía es escoba. Si la carta que juegas
puede llevarse algo, tienes que llevártelo (eliges qué, si hay varias sumas); si no, se queda en la mesa. Cuando todos se
quedan sin cartas se reparten otras tres, y al acabar el mazo lo que queda en la mesa es para el último que se llevó algo.
Al final de cada mano: un punto por cada escoba, uno a quien tiene más cartas, uno a quien tiene más oros, uno por el siete
de oros (el guindis) y uno a quien tiene más sietes; si hay empate en algo, ese punto no es de nadie. Gana quien llega a los
tantos de los datos (veintiuno, de serie) con más que nadie.

La clase Escoba es la regla y la inteligencia de los rivales, sin menús ni sonidos; jugar() es el menú, con los ayudantes
de ocio_mesa.py. Los números están en data/datos/ocio_mesa.json, sección ocio_mesa.
"""
import random
from itertools import combinations

from .i18n import tr
from .menus import Menu, Opcion
from . import mesa_reglas as R
from . import ocio_mesa as OM

ORO = 0
GUINDIS = (7, ORO)


def valor(c):
    return {10: 8, 11: 9, 12: 10}.get(c[0], c[0])


def capturas(carta, mesa):
    """Las formas de sumar quince con esa carta y cartas de la mesa: lista de tuplas de cartas de la mesa."""
    falta = 15 - valor(carta)
    out = []
    for k in range(1, len(mesa) + 1):
        for comb in combinations(mesa, k):
            if sum(valor(c) for c in comb) == falta:
                out.append(comb)
    return out


class Escoba:
    def __init__(self, jugadores=2, rng=None, niveles=None, objetivo=21):
        self.n = max(2, min(4, int(jugadores)))
        self.rng = rng or random.Random()
        self.niveles = niveles or {}
        self.objetivo = int(objetivo)
        self.puntos = [0] * self.n
        self.repartidor = self.rng.randrange(self.n)
        self.fin = False
        self.ganador = None
        self.rondas = 0
        self.ultima_cuenta = None
        self.nueva_ronda()

    def nueva_ronda(self):
        self.mazo = R.baraja(self.rng)
        self.repartidor = (self.repartidor + 1) % self.n
        self.mesa = [self.mazo.pop() for _ in range(4)]
        self.cogidas = [[] for _ in range(self.n)]
        self.escobas = [0] * self.n
        self.ultimo_en_coger = None
        self.escoba_inicial = 0
        suma = sum(valor(c) for c in self.mesa)
        if suma in (15, 30):                                     # la mesa del reparto suma quince o treinta: escoba de quien reparte
            self.escoba_inicial = suma // 15
            self.escobas[self.repartidor] += self.escoba_inicial
            self.cogidas[self.repartidor] += self.mesa
            self.mesa = []
            self.ultimo_en_coger = self.repartidor
        self.repartir()
        self.turno = (self.repartidor + 1) % self.n

    def repartir(self):
        self.manos = [[self.mazo.pop() for _ in range(3)] for _ in range(self.n)]

    def jugadas(self, i):
        """Lo que puede hacer: [(carta, captura o None)]. Una carta que puede llevarse algo no se puede dejar en la mesa."""
        out = []
        for c in self.manos[i]:
            caps = capturas(c, self.mesa)
            out += [(c, cap) for cap in caps] if caps else [(c, None)]
        return out

    def jugar(self, i, carta, captura=None):
        """Juega una carta. Devuelve (escoba, fin_de_ronda); None si la jugada no vale."""
        if self.fin or i != self.turno or (carta, captura) not in self.jugadas(i):
            return None
        self.manos[i].remove(carta)
        escoba = False
        if captura:
            for c in captura:
                self.mesa.remove(c)
            self.cogidas[i] += list(captura) + [carta]
            self.ultimo_en_coger = i
            if not self.mesa:
                escoba = True
                self.escobas[i] += 1
        else:
            self.mesa.append(carta)
        self.turno = (i + 1) % self.n
        fin_ronda = False
        if not any(self.manos):
            if len(self.mazo) >= 3 * self.n:
                self.repartir()
            else:
                fin_ronda = True
                self._contar()
        return escoba, fin_ronda

    def _contar(self):
        """El final de la mano: lo que queda en la mesa, al último que se llevó algo, y los puntos."""
        sobra = list(self.mesa)
        if sobra and self.ultimo_en_coger is not None:
            self.cogidas[self.ultimo_en_coger] += sobra
        self.mesa = []
        lineas = []

        def mayoria(medida, clave):
            v = [medida(i) for i in range(self.n)]
            mejor = max(v)
            if v.count(mejor) == 1:
                g = v.index(mejor)
                self.puntos[g] += 1
                lineas.append((clave, g, mejor))
            else:
                lineas.append((clave, None, mejor))
        for i in range(self.n):
            if self.escobas[i]:
                self.puntos[i] += self.escobas[i]
                lineas.append(("escobas", i, self.escobas[i]))
        mayoria(lambda i: len(self.cogidas[i]), "cartas")
        mayoria(lambda i: sum(1 for c in self.cogidas[i] if c[1] == ORO), "oros")
        guindis = next((i for i in range(self.n) if GUINDIS in self.cogidas[i]), None)
        if guindis is not None:
            self.puntos[guindis] += 1
        lineas.append(("guindis", guindis, 1))
        mayoria(lambda i: sum(1 for c in self.cogidas[i] if c[0] == 7), "sietes")
        self.ultima_cuenta = {"lineas": lineas, "sobra": (self.ultimo_en_coger, sobra)}
        self.rondas += 1
        mejor = max(self.puntos)
        if mejor >= self.objetivo and self.puntos.count(mejor) == 1:
            self.fin, self.ganador = True, self.puntos.index(mejor)
        else:
            self.nueva_ronda()

    # ------------------------------------------------------------------ los rivales
    def _valor_jugada(self, i, carta, cap):
        if cap:
            cs = list(cap) + [carta]
            v = 10 + len(cs) + 3 * sum(1 for c in cs if c[1] == ORO) + 4 * sum(1 for c in cs if c[0] == 7) + (12 if GUINDIS in cs else 0)
            if len(cap) == len(self.mesa):
                v += 30                                          # escoba
            resto = sum(valor(c) for c in self.mesa if c not in cap)
        else:
            v = -valor(carta) * 0.3 - (4 if carta[1] == ORO else 0) - (5 if carta[0] == 7 else 0) - (10 if carta == GUINDIS else 0)
            resto = sum(valor(c) for c in self.mesa) + valor(carta)
        if 0 < resto <= 14 or (resto == 0 and not cap):
            v -= 8                                               # le dejas la escoba a tiro al siguiente
        return v

    def elegir(self, i):
        js = self.jugadas(i)
        if R._se_equivoca(self.niveles.get(i, "normal"), self.rng):
            return self.rng.choice(js)
        return max(js, key=lambda x: self._valor_jugada(i, x[0], x[1]))


# ===================================================================== el menú
def jugar(p, ctx, rng=None):
    app = p.app
    riv = ctx["rivales"]
    n = 1 + len(riv)
    niveles = {i + 1: OM.nivel_de(p, r) for i, r in enumerate(riv)}
    juego = Escoba(n, rng=rng, niveles=niveles, objetivo=OM.AJ.entero("escoba_tantos"))
    nombres = {0: tr("Tú")}
    for i, r in enumerate(riv):
        nombres[i + 1] = r["nombre"]
    quien_r = {i + 1: r for i, r in enumerate(riv)}
    est = {"acabado": False}

    def carta_v(c):
        return tr("{c}, que vale {v}").format(c=R.carta_txt(c), v=valor(c))

    def mano_txt():
        return tr("Tu mano: {c}.").format(c=", ".join(carta_v(c) for c in juego.manos[0]) or tr("ninguna"))

    def mesa_txt():
        if not juego.mesa:
            return tr("La mesa está vacía.")
        return tr("En la mesa: {c}. Suman {s}.").format(c=", ".join(carta_v(c) for c in juego.mesa), s=sum(valor(c) for c in juego.mesa))

    def marcador():
        partes = [tr("tú, {n}").format(n=juego.puntos[0])] + [tr("{q}, {n}").format(q=nombres[i], n=juego.puntos[i]) for i in range(1, n)]
        return tr("Tantos: {v}. Se gana a {o}.").format(v="; ".join(partes), o=juego.objetivo)

    def llevas_txt():
        c = juego.cogidas[0]
        return tr("Llevas {n} cartas, {o} oros y {s} sietes; {g}. Escobas: {e}. Quedan {k} cartas en el mazo.").format(
            n=len(c), o=sum(1 for x in c if x[1] == ORO), s=sum(1 for x in c if x[0] == 7), g=tr("tienes el guindis") if GUINDIS in c else tr("sin el guindis"),
            e=juego.escobas[0], k=len(juego.mazo))

    def cuenta_txt():
        u = juego.ultima_cuenta or {}
        out = []
        q, sobra = u.get("sobra", (None, []))
        if sobra and q is not None:
            out.append(tr("Lo que queda en la mesa es para ti.") if q == 0 else tr("Lo que queda en la mesa es para {q}.").format(q=nombres[q]))
        nombre = {"cartas": tr("las cartas"), "oros": tr("los oros"), "sietes": tr("los sietes")}
        for clave, g, v in u.get("lineas", []):
            if clave == "escobas":
                out.append(tr("Tus escobas: {n}.").format(n=v) if g == 0 else tr("Escobas de {q}: {n}.").format(q=nombres[g], n=v))
            elif clave == "guindis":
                if g is not None:
                    out.append(tr("El guindis es tuyo.") if g == 0 else tr("El guindis es de {q}.").format(q=nombres[g]))
            elif g is None:
                out.append(tr("En {c} hay empate: ese punto no es de nadie.").format(c=nombre[clave]))
            else:
                out.append(tr("Punto de {c} para ti, con {v}.").format(c=nombre[clave], v=v) if g == 0 else tr("Punto de {c} para {q}, con {v}.").format(c=nombre[clave], q=nombres[g], v=v))
        out.append(marcador())
        return out

    def escoba_dicha(i, relato):
        OM.sonar(app, "mesa_escoba", "mesa_cante", vol=0.85)
        relato.append(tr("¡Escoba!") if i == 0 else tr("¡Escoba de {q}!").format(q=nombres[i]))
        t = OM.comenta(p, quien_r.get(i) if i else quien_r.get(1), "frases_buena" if i else "frases_mala")
        if t:
            relato.append(t)

    def tras_jugada(i, res, relato):
        escoba, fin_ronda = res
        if escoba:
            escoba_dicha(i, relato)
        if fin_ronda:
            app.son("mesa_repartir", vol=0.6)
            relato.append(tr("Se acaba el mazo."))
            relato += cuenta_txt()
            if not juego.fin:
                relato.append(tr("Nueva mano: reparte {q}.").format(q=nombres[juego.repartidor]) + " " + mesa_txt())
                if juego.escoba_inicial:
                    escoba_dicha(juego.repartidor, relato)

    def rivales(relato):
        for _ in range(200):
            if juego.fin or juego.turno == 0:
                break
            i = juego.turno
            c, cap = juego.elegir(i)
            res = juego.jugar(i, c, cap)
            relato.append(tr("{q} juega el {c} y se lleva {v}.").format(q=nombres[i], c=R.carta_txt(c), v=R.cartas_txt(cap)) if cap else
                          tr("{q} deja el {c} en la mesa.").format(q=nombres[i], c=R.carta_txt(c)))
            tras_jugada(i, res, relato)
        if juego.fin:
            acabar(relato)
            return
        relato.append(tr("Te toca.") + " " + mesa_txt() + " " + mano_txt())
        m.i = 0
        m.refrescar(False)
        app.decir(" ".join(relato), True)

    def acabar(relato):
        est["acabado"] = True
        g = juego.ganador
        relato.append(tr("¡Llegas a {o} y ganas!").format(o=juego.objetivo) if g == 0 else tr("Gana {q}.").format(q=nombres[g]))
        app.cerrar(m)
        if g in quien_r:
            ctx["rival"] = quien_r[g]
        OM.terminar(p, ctx, "gana" if g == 0 else "pierde", " ".join(relato))

    def jugar_c(c, cap):
        def f():
            if est["acabado"] or juego.turno != 0:
                return
            res = juego.jugar(0, c, cap)
            if res is None:
                return
            app.son("mesa_carta", vol=0.7)
            relato = [tr("Juegas el {c} y te llevas {v}.").format(c=R.carta_txt(c), v=R.cartas_txt(cap)) if cap else tr("Dejas el {c} en la mesa.").format(c=R.carta_txt(c))]
            tras_jugada(0, res, relato)
            rivales(relato)
        return f

    def ops():
        if est["acabado"]:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        o = []
        if juego.turno == 0:
            for c, cap in juego.jugadas(0):
                if cap:
                    escoba = len(cap) == len(juego.mesa)
                    o.append(Opcion(tr("Jugar el {c} y llevarte {v}").format(c=R.carta_txt(c), v=R.cartas_txt(cap)) + (tr(": escoba") if escoba else ""), jugar_c(c, cap), callado=True,
                                    ayuda=tr("Suman quince: te llevas esas cartas y la tuya. Si dejas la mesa vacía, es escoba y vale un tanto.")))
                else:
                    o.append(Opcion(tr("Dejar el {c} en la mesa").format(c=R.carta_txt(c)), jugar_c(c, None), callado=True,
                                    ayuda=tr("Con esta no sumas quince con nada de la mesa: se queda allí. Ojo, si la mesa suma menos de quince, el siguiente puede hacer escoba.")))
        o.append(Opcion(mano_txt, ayuda=tr("Tus cartas con lo que vale cada una: del as al siete, su número; la sota, ocho; el caballo, nueve; el rey, diez.")))
        o.append(Opcion(mesa_txt, ayuda=tr("Las cartas que hay en la mesa y lo que suman.")))
        o.append(Opcion(llevas_txt, ayuda=tr("Lo que te has llevado en esta mano: cuenta para los puntos del final.")))
        o.append(Opcion(marcador, ayuda=tr("Los tantos de cada uno.")))
        o.append(Opcion(tr("Explicar las reglas"), lambda: app.decir(OM.reglas(p, "escoba"), True), ayuda=tr("Te lee las reglas de este juego.")))
        o.append(Opcion(tr("Dejar la partida"), lambda: OM.confirmar_abandono(p, lambda: (app.cerrar(m), OM.terminar(p, ctx, "abandona", tr("Dejas la partida.")))),
                        ayuda=tr("Cuenta como perdida.")))
        return o
    m = Menu(app, lambda: tr("Escoba. ") + marcador(), ops, escapable=False)
    app.abrir(m)
    app.son("mesa_repartir", vol=0.7)
    contra = ", ".join(nombres[i] for i in range(1, n))
    relato = [tr("Escoba del quince contra {r}, a {o} tantos. Reparte {q}.").format(r=contra, o=juego.objetivo, q=nombres[juego.repartidor]), mesa_txt()]
    if juego.escoba_inicial:
        escoba_dicha(juego.repartidor, relato)
    rivales(relato)
    return m, juego
