"""La guerra con la baraja española, en los bares, las tabernas, los casinos y en casa.

Se reparte el mazo entero entre los jugadores, boca abajo, sin comodines. En cada mano todos destapan la carta de arriba
de su montón y la más alta se lleva todas las de la mesa, que van debajo de su montón. Si empatan las más altas, hay
guerra: los que han empatado ponen cartas boca abajo (las que digan los datos) y destapan otra; la más alta se lo lleva
todo, y si vuelven a empatar, otra guerra. Quien se queda sin cartas sale de la partida; gana quien se queda con el mazo
entero. Para que no dure siempre, tras las manos que digan los datos gana quien tenga más cartas.

La clase Guerra es la regla, sin menús ni sonidos; jugar() es el menú, con los ayudantes de ocio_mesa.py. Los números
(cartas boca abajo, si el as es la más alta, manos como mucho) están en data/datos/ocio_mesa.json, sección ocio_mesa.
"""
import random

from .i18n import tr
from .menus import Menu, Opcion
from . import mesa_reglas as R
from . import ocio_mesa as OM

ORDEN_AS_ALTO = (2, 3, 4, 5, 6, 7, 10, 11, 12, 1)
ORDEN_AS_BAJO = (1, 2, 3, 4, 5, 6, 7, 10, 11, 12)


class Guerra:
    """La partida: un montón por jugador (la carta de arriba es la primera de la lista)."""

    def __init__(self, jugadores=2, rng=None, as_alto=True, boca_abajo=1, max_manos=400):
        self.n = max(2, min(4, int(jugadores)))
        self.rng = rng or random.Random()
        self.orden = ORDEN_AS_ALTO if as_alto else ORDEN_AS_BAJO
        self.boca_abajo = max(0, int(boca_abajo))
        self.max_manos = max(1, int(max_manos))
        mazo = R.baraja(self.rng)
        self.montones = [[] for _ in range(self.n)]
        for k, c in enumerate(mazo):                 # se reparte el mazo entero, una a una
            self.montones[k % self.n].append(c)
        self.manos = 0
        self.fuera = []                              # los que se han quedado sin cartas, por orden
        self.ganador = None
        self.fin = False

    def valor(self, c):
        return self.orden.index(c[0])

    def vivos(self):
        return [i for i in range(self.n) if self.montones[i]]

    def total(self):
        return sum(len(m) for m in self.montones)

    def mano(self):
        """Una mano entera, con sus guerras. Devuelve lo que ha pasado, en orden:
        ("destapa", jugador, carta), ("guerra", [jugadores]), ("boca_abajo", jugador, n), ("gana", jugador, cartas), ("fuera", jugador)."""
        if self.fin:
            return []
        suc = []
        bote = []
        en_juego = self.vivos()
        while True:
            destapadas = {}
            for i in en_juego:
                if self.montones[i]:
                    c = self.montones[i].pop(0)
                    destapadas[i] = c
                    bote.append(c)
                    suc.append(("destapa", i, c))
            if not destapadas:                       # todos los de la guerra se han quedado sin cartas: el bote, a uno de ellos
                g = self.rng.choice(en_juego)
                break
            mejor = max(self.valor(c) for c in destapadas.values())
            arriba = [i for i, c in destapadas.items() if self.valor(c) == mejor]
            if len(arriba) == 1:
                g = arriba[0]
                break
            suc.append(("guerra", list(arriba)))
            siguen = []
            for i in arriba:
                pone = min(self.boca_abajo, max(0, len(self.montones[i]) - 1))     # siempre se guarda una para destaparla
                for _ in range(pone):
                    bote.append(self.montones[i].pop(0))
                if pone:
                    suc.append(("boca_abajo", i, pone))
                if self.montones[i]:
                    siguen.append(i)
            if len(siguen) == 1:                     # solo uno puede seguir la guerra: se lo lleva
                g = siguen[0]
                break
            en_juego = siguen or arriba
        self.rng.shuffle(bote)                       # debajo del montón, en cualquier orden: así ninguna partida se repite en bucle
        self.montones[g].extend(bote)
        suc.append(("gana", g, len(bote)))
        self.manos += 1
        for i in range(self.n):
            if not self.montones[i] and i not in self.fuera:
                self.fuera.append(i)
                suc.append(("fuera", i))
        vivos = self.vivos()
        if len(vivos) == 1:
            self.fin, self.ganador = True, vivos[0]
        elif self.manos >= self.max_manos:
            self.fin = True
            mas = max(len(self.montones[i]) for i in vivos)
            arriba = [i for i in vivos if len(self.montones[i]) == mas]
            self.ganador = arriba[0] if len(arriba) == 1 else None
        return suc


# ===================================================================== el menú
def jugar(p, ctx, rng=None):
    app = p.app
    riv = ctx["rivales"]
    n = 1 + len(riv)
    A = OM.AJ
    juego = Guerra(n, rng=rng, as_alto=bool(A.entero("guerra_as_alto")), boca_abajo=A.entero("guerra_boca_abajo"), max_manos=A.entero("guerra_manos"))
    nombres = {0: tr("Tú")}
    for i, r in enumerate(riv):
        nombres[i + 1] = r["nombre"]
    quien_r = {i + 1: r for i, r in enumerate(riv)}
    est = {"acabado": False}

    def cuantas_txt():
        partes = [tr("tienes {n}").format(n=len(juego.montones[0]))] + [tr("{q}, {n}").format(q=nombres[i], n=len(juego.montones[i])) for i in range(1, n)]
        return tr("Cartas: {v}.").format(v=", ".join(partes)) + " " + tr("Van {m} manos.").format(m=juego.manos)

    def relato_de(suc):
        out = []
        for s in suc:
            if s[0] == "destapa":
                out.append(tr("Destapas el {c}.").format(c=R.carta_txt(s[2])) if s[1] == 0 else tr("{q}, el {c}.").format(q=nombres[s[1]], c=R.carta_txt(s[2])))
            elif s[0] == "guerra":
                OM.sonar(app, "mesa_guerra", "mesa_cante", vol=0.8)
                out.append(tr("¡Guerra entre {v}!").format(v=", ".join(nombres[i].lower() if i == 0 else nombres[i] for i in s[1])))
            elif s[0] == "boca_abajo":
                out.append(tr("Pones {n} boca abajo.").format(n=s[2]) if s[1] == 0 else tr("{q} pone {n} boca abajo.").format(q=nombres[s[1]], n=s[2]))
            elif s[0] == "gana":
                if s[1] == 0:
                    out.append(tr("Te llevas {n} cartas.").format(n=s[2]))
                    if s[2] >= 6 and 1 in quien_r:
                        t = OM.comenta(p, quien_r[1], "frases_mala")
                        if t:
                            out.append(t)
                else:
                    out.append(tr("{q} se lleva {n} cartas.").format(q=nombres[s[1]], n=s[2]))
                    if s[2] >= 6:
                        t = OM.comenta(p, quien_r[s[1]], "frases_buena")
                        if t:
                            out.append(t)
            elif s[0] == "fuera":
                out.append(tr("Te quedas sin cartas.") if s[1] == 0 else tr("{q} se queda sin cartas y sale de la partida.").format(q=nombres[s[1]]))
        return out

    def acabar(relato):
        est["acabado"] = True
        g = juego.ganador
        if juego.manos >= juego.max_manos and len(juego.vivos()) > 1:
            relato.append(tr("Se llega a las {m} manos: gana quien tiene más cartas.").format(m=juego.max_manos))
        relato.append(tr("¡Te quedas con todas las cartas: ganas!") if g == 0 and len(juego.vivos()) == 1 else
                      tr("Ganas tú.") if g == 0 else tr("Empate.") if g is None else tr("Gana {q}.").format(q=nombres[g]))
        app.cerrar(m)
        if g not in (0, None):
            ctx["rival"] = quien_r.get(g, ctx["rival"])
        OM.terminar(p, ctx, "gana" if g == 0 else "empate" if g is None else "pierde", " ".join(relato))

    def destapar(hasta=1, parar_guerra=False):
        def f():
            if est["acabado"]:
                return
            relato = []
            for _ in range(hasta):
                antes = len(juego.montones[0])
                suc = juego.mano()
                if hasta == 1 or any(s[0] == "guerra" for s in suc) or juego.fin or (not juego.montones[0] and antes):
                    relato += relato_de(suc)
                if juego.fin or (parar_guerra and any(s[0] == "guerra" for s in suc)) or not juego.montones[0]:
                    break
            app.son("mesa_carta", vol=0.7)
            if hasta > 1:
                relato.append(cuantas_txt())
            if juego.fin or not juego.montones[0]:
                if not juego.fin:
                    juego.fin = True
                    vivos = juego.vivos()
                    mas = max(len(juego.montones[i]) for i in vivos)
                    arriba = [i for i in vivos if len(juego.montones[i]) == mas]
                    juego.ganador = arriba[0] if len(arriba) == 1 else None
                acabar(relato)
                return
            if hasta == 1:
                relato.append(tr("Tienes {n}.").format(n=len(juego.montones[0])))
            m.refrescar(False)
            app.decir(" ".join(relato), True)
        return f

    def ops():
        if est["acabado"]:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        return [
            Opcion(tr("Destapar tu carta"), destapar(), callado=True,
                   ayuda=tr("Todos destapan la carta de arriba de su montón: la más alta se lleva las de la mesa. Si empatan las más altas, hay guerra.")),
            Opcion(tr("Destapar hasta la próxima guerra"), destapar(60, True), callado=True,
                   ayuda=tr("Se juegan las manos seguidas hasta que haya una guerra, o sesenta como mucho; se dice cada guerra y cómo vais.")),
            Opcion(tr("Jugar hasta el final"), destapar(100000), callado=True,
                   ayuda=tr("Se juega sola hasta que alguien se queda con todo o se llega al tope de manos. Solo se dicen las guerras y el final.")),
            Opcion(cuantas_txt, ayuda=tr("Cuántas cartas tiene cada uno y cuántas manos van.")),
            Opcion(tr("Explicar las reglas"), lambda: app.decir(OM.reglas(p, "guerra"), True), ayuda=tr("Te lee las reglas de este juego.")),
            Opcion(tr("Dejar la partida"), lambda: OM.confirmar_abandono(p, lambda: (app.cerrar(m), OM.terminar(p, ctx, "abandona", tr("Dejas la partida.")))),
                   ayuda=tr("Cuenta como perdida.")),
        ]
    m = Menu(app, lambda: tr("La guerra. Tienes {n} cartas").format(n=len(juego.montones[0])), ops, escapable=False)
    app.abrir(m)
    app.son("mesa_repartir", vol=0.7)
    contra = ", ".join(nombres[i] for i in range(1, n))
    app.decir(tr("La guerra contra {r}. Se reparte el mazo entero: tienes {n} cartas. Intro sobre «Destapar tu carta».").format(r=contra, n=len(juego.montones[0])), True)
    return m, juego
