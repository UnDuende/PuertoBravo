"""El truco a dos, sin flor, con la baraja española de cuarenta cartas.

Cada mano se reparten tres cartas y se juegan tres bazas: la mano la gana quien gana dos. Si una baza empata (parda),
gana la mano quien ganó la otra; si la primera es parda, quien gane la segunda, y si todas son pardas, el que es mano. El
orden de las cartas, de la que más gana a la que menos: el as de espadas, el as de bastos, el siete de espadas, el siete de
oros, los treses, los doses, los ases de copas y de oros, los reyes, los caballos, las sotas, los sietes de copas y de
bastos, los seises, los cincos y los cuatros.

El envido se canta en la primera baza, antes de jugar tu primera carta: con dos del mismo palo valen veinte más sus
números (las figuras no suman); si no, tu carta más alta. Envido vale dos; real envido, tres; falta envido, lo que le falta
al que va ganando para acabar la partida. Se puede subir (envido, envido, real envido, falta envido) y, si no se quiere, se
lleva uno, o lo que valía lo ya querido. Con empate en los tantos gana el que es mano.

El truco sube lo que vale la mano: truco, dos; retruco, tres; vale cuatro, cuatro. Solo puede subir quien aceptó la última
vez. Si no se quiere, el que cantó se lleva lo que valía antes. Al cantarte truco en la primera baza puedes cantar antes el
envido: el envido está primero. Irse al mazo da al otro lo que vale la mano, y uno más si aún se podía cantar el envido.
Gana quien llega antes a los tantos de los datos (treinta, de serie).

La clase Truco es la regla y la inteligencia del rival, sin menús ni sonidos; jugar() es el menú, con los ayudantes de
ocio_mesa.py. Los números están en data/datos/ocio_mesa.json, sección ocio_mesa.
"""
import random

from .i18n import tr
from .menus import Menu, Opcion
from . import mesa_reglas as R
from . import ocio_mesa as OM

OROS, COPAS, ESPADAS, BASTOS = 0, 1, 2, 3
_GRUPOS = ([(1, ESPADAS)], [(1, BASTOS)], [(7, ESPADAS)], [(7, OROS)], [(3, p) for p in range(4)], [(2, p) for p in range(4)],
           [(1, COPAS), (1, OROS)], [(12, p) for p in range(4)], [(11, p) for p in range(4)], [(10, p) for p in range(4)],
           [(7, COPAS), (7, BASTOS)], [(6, p) for p in range(4)], [(5, p) for p in range(4)], [(4, p) for p in range(4)])
FUERZA = {c: len(_GRUPOS) - 1 - k for k, g in enumerate(_GRUPOS) for c in g}       # 13 el as de espadas; 0 los cuatros
VALOR_ENVIDO = {"envido": 2, "real_envido": 3}
SUBIDAS = {1: "truco", 2: "retruco", 3: "vale_cuatro"}
NOMBRE_CANTO = {"envido": tr("envido"), "real_envido": tr("real envido"), "falta_envido": tr("falta envido"),
                "truco": tr("truco"), "retruco": tr("retruco"), "vale_cuatro": tr("vale cuatro")}


def tantos(cartas):
    """Los tantos del envido de tres cartas."""
    v = [0 if c[0] >= 10 else c[0] for c in cartas]
    mejor = max(v) if v else 0
    for palo in range(4):
        del_palo = sorted((0 if c[0] >= 10 else c[0] for c in cartas if c[1] == palo), reverse=True)
        if len(del_palo) >= 2:
            mejor = max(mejor, 20 + del_palo[0] + del_palo[1])
    return mejor


def ganador_baza(a, b):
    """0 si gana a, 1 si gana b, None si es parda."""
    fa, fb = FUERZA[a], FUERZA[b]
    return None if fa == fb else 0 if fa > fb else 1


def ganador_mano(bazas, mano):
    """Quién gana la mano con estas bazas (cada una: el jugador que la ganó o None si fue parda); None si aún no se sabe."""
    if len(bazas) < 2:
        return None
    a, b = bazas[0], bazas[1]
    if len(bazas) == 2:
        if a is not None and a == b:
            return a
        if a is None and b is not None:
            return b
        if a is not None and b is None:
            return a
        return None
    c = bazas[2]
    if c is None:
        return a if a is not None else b if b is not None else mano
    return c


def _jugar_carta(mano, enfrente, bazas, yo):
    """La carta que juega la máquina: sobre una carta, la más baja que gana (o empata si ya llevas una baza); saliendo,
    la del medio en la primera y la mejor después."""
    orden = sorted(mano, key=lambda c: FUERZA[c])
    if enfrente is not None:
        ganan = [c for c in orden if FUERZA[c] > FUERZA[enfrente]]
        if ganan:
            return ganan[0]
        if yo in bazas:
            empatan = [c for c in orden if FUERZA[c] == FUERZA[enfrente]]
            if empatan:
                return empatan[0]
        return orden[0]
    if not bazas and len(orden) == 3:
        return orden[1]
    return orden[-1]


def prob_ganar(yo, mia, conocidas, rival_n, bazas, mesa, lider, mano, rng, sims=40):
    """La probabilidad de ganar la mano, jugando el resto muchas veces con cartas del rival al azar."""
    resto = [c for c in FUERZA if c not in conocidas]
    if rival_n > len(resto):
        return 0.5
    ganadas = 0
    for _ in range(max(1, sims)):
        suya = rng.sample(resto, rival_n)
        manos = {yo: list(mia), 1 - yo: suya}
        bz = list(bazas)
        en_mesa = list(mesa)
        quien = lider
        g = ganador_mano(bz, mano)
        while g is None and len(bz) < 3 and (manos[0] or manos[1] or en_mesa):
            if not en_mesa:
                quien = lider
            j = quien if not en_mesa else 1 - en_mesa[0][0]
            if not manos[j]:
                break
            c = _jugar_carta(manos[j], en_mesa[0][1] if en_mesa else None, bz, j)
            manos[j].remove(c)
            en_mesa.append((j, c))
            if len(en_mesa) == 2:
                (i1, c1), (_, c2) = en_mesa
                r = ganador_baza(c1, c2)
                res = None if r is None else (i1 if r == 0 else 1 - i1)
                bz.append(res)
                lider = i1 if res is None else res
                en_mesa = []
                g = ganador_mano(bz, mano)
        if g == yo:
            ganadas += 1
    return ganadas / max(1, sims)


class Truco:
    """Una partida a dos: 0 eres tú y 1 el rival. Cada acción devuelve lo que ha pasado como sucesos."""

    def __init__(self, rng=None, niveles=None, objetivo=30, sims=40):
        self.rng = rng or random.Random()
        self.niveles = niveles or {}
        self.objetivo = int(objetivo)
        self.sims = int(sims)
        self.puntos = [0, 0]
        self.mano = self.rng.randrange(2)
        self.fin = False
        self.ganador = None
        self.nueva_mano(primera=True)

    def nueva_mano(self, primera=False):
        if not primera:
            self.mano = 1 - self.mano
        mazo = R.baraja(self.rng)
        self.cartas = [[mazo.pop() for _ in range(3)], [mazo.pop() for _ in range(3)]]
        self.iniciales = [list(self.cartas[0]), list(self.cartas[1])]
        self.jugadas = [[], []]
        self.bazas = []
        self.mesa = []
        self.lider = self.turno = self.mano
        self.valor = 1
        self.puede_subir = None
        self.cantos = []
        self.envido_hecho = False
        self.pendiente = None
        self.truco_suspendido = None
        self.terminada = False

    # ------------------------------------------------------------------ qué se puede hacer
    def puede_envido(self, i):
        return not self.envido_hecho and not self.bazas and not self.jugadas[i] and self.valor == 1 and not self.cantos

    def subidas_envido(self):
        if "falta_envido" in self.cantos:
            return []
        out = []
        if self.cantos.count("envido") < 2 and "real_envido" not in self.cantos:
            out.append("envido")
        if "real_envido" not in self.cantos:
            out.append("real_envido")
        return out + ["falta_envido"]

    def acciones(self, i):
        """Lo que puede hacer ahora el jugador i: [(qué, carta)]."""
        if self.fin or self.terminada:
            return []
        pr = self.pendiente
        if pr is not None:
            if pr["a"] != i:
                return []
            out = [("quiero", None), ("no_quiero", None)]
            if pr["tipo"] == "envido":
                out += [(c, None) for c in self.subidas_envido()]
            else:
                if pr["valor"] < 4:
                    out.append((SUBIDAS[pr["valor"]], None))
                if pr["valor"] == 2 and self.puede_envido(i):
                    out += [(c, None) for c in ("envido", "real_envido", "falta_envido")]
            return out
        if self.turno != i:
            return []
        out = [("carta", c) for c in self.cartas[i]]
        if self.puede_envido(i):
            out += [(c, None) for c in ("envido", "real_envido", "falta_envido")]
        if self.valor < 4 and self.puede_subir in (None, i) and (self.valor == 1 or self.puede_subir == i):
            out.append((SUBIDAS[self.valor], None))
        out.append(("mazo", None))
        return out

    def falta(self):
        return max(1, self.objetivo - max(self.puntos))

    # ------------------------------------------------------------------ hacer
    def accion(self, i, que, carta=None):
        if (que, carta) not in self.acciones(i):
            return None
        o = 1 - i
        suc = []
        pr = self.pendiente
        if que in ("envido", "real_envido", "falta_envido"):
            if pr is not None and pr["tipo"] == "truco":
                self.truco_suspendido = pr                      # el envido está primero
            self.cantos.append(que)
            self.pendiente = {"tipo": "envido", "de": i, "a": o}
            suc.append(("canta", i, que))
        elif que in ("truco", "retruco", "vale_cuatro"):
            if pr is not None:                                   # quiere lo que le cantaron y sube
                self.valor = pr["valor"]
                suc.append(("quiere", i, SUBIDAS[pr["valor"] - 1]))
            self.pendiente = {"tipo": "truco", "de": i, "a": o, "valor": self.valor + 1}
            suc.append(("canta", i, que))
        elif que == "quiero":
            suc.append(("quiere", i, self.cantos[-1] if pr["tipo"] == "envido" else SUBIDAS[pr["valor"] - 1]))
            if pr["tipo"] == "envido":
                suc += self._envido_querido()
            else:
                self.valor = pr["valor"]
                self.puede_subir = i
                self.pendiente = None
        elif que == "no_quiero":
            suc.append(("no_quiere", i, self.cantos[-1] if pr["tipo"] == "envido" else SUBIDAS[pr["valor"] - 1]))
            if pr["tipo"] == "envido":
                pts = sum(VALOR_ENVIDO.get(c, 0) for c in self.cantos[:-1]) or 1
                suc += self._sumar(pr["de"], pts, "envido")
                self._fin_envido()
            else:
                suc += self._sumar(pr["de"], self.valor, "truco")
                self._fin_mano(suc)
        elif que == "mazo":
            pts = self.valor + (1 if not self.envido_hecho and not self.bazas and not self.cantos else 0)
            suc.append(("mazo", i, None))
            suc += self._sumar(o, pts, "mazo")
            self._fin_mano(suc)
        elif que == "carta":
            suc += self._jugar(i, carta)
        return suc

    def _envido_querido(self):
        t = [tantos(self.iniciales[0]), tantos(self.iniciales[1])]
        g = self.mano if t[0] == t[1] else (0 if t[0] > t[1] else 1)
        pts = self.falta() if "falta_envido" in self.cantos else sum(VALOR_ENVIDO[c] for c in self.cantos)
        suc = [("tantos", self.mano, t[self.mano]), ("tantos", 1 - self.mano, t[1 - self.mano])]
        suc += self._sumar(g, pts, "envido")
        self._fin_envido()
        return suc

    def _fin_envido(self):
        self.envido_hecho = True
        self.pendiente = self.truco_suspendido
        self.truco_suspendido = None
        if self.fin:
            self.pendiente = None

    def _sumar(self, i, pts, por):
        self.puntos[i] += pts
        suc = [("puntos", i, (pts, por))]
        if self.puntos[i] >= self.objetivo and not self.fin:
            self.fin, self.ganador = True, i
            self.terminada = True
            suc.append(("partida", i, None))
        return suc

    def _jugar(self, i, c):
        self.cartas[i].remove(c)
        self.jugadas[i].append(c)
        self.mesa.append((i, c))
        suc = [("juega", i, c)]
        if len(self.mesa) < 2:
            self.turno = 1 - i
            return suc
        (i1, c1), (_, c2) = self.mesa
        r = ganador_baza(c1, c2)
        res = None if r is None else (i1 if r == 0 else 1 - i1)
        self.bazas.append(res)
        self.mesa = []
        suc.append(("baza", res, len(self.bazas)))
        g = ganador_mano(self.bazas, self.mano)
        if g is not None:
            suc.append(("gana_mano", g, self.valor))
            suc += self._sumar(g, self.valor, "truco")
            self._fin_mano(suc)
            return suc
        self.lider = self.turno = i1 if res is None else res
        return suc

    def _fin_mano(self, suc):
        self.terminada = True
        self.pendiente = None
        if not self.fin:
            suc.append(("nueva_mano", 1 - self.mano, None))
            self.nueva_mano()

    # ------------------------------------------------------------------ el rival
    def _p(self, i):
        conocidas = list(self.cartas[i]) + self.jugadas[0] + self.jugadas[1]
        return prob_ganar(i, self.cartas[i], conocidas, len(self.cartas[1 - i]), self.bazas, self.mesa, self.lider, self.mano, self.rng, self.sims)

    def decidir(self, i):
        """La acción del rival: (qué, carta)."""
        acc = self.acciones(i)
        if not acc:
            return None
        nivel = self.niveles.get(i, "normal")
        error = R._se_equivoca(nivel, self.rng)
        pr = self.pendiente
        t = tantos(self.iniciales[i])
        nombres = {a for a, _ in acc}
        if pr is not None and pr["tipo"] == "envido":
            if error:
                return self.rng.choice([a for a in acc if a[0] in ("quiero", "no_quiero")])
            if "falta_envido" in self.cantos:
                umbral = 31 if self.puntos[1 - i] < self.objetivo - 5 else 28
            else:
                umbral = 25 + 2 * len(self.cantos) + (2 if "real_envido" in self.cantos else 0)
            if t >= 32 and "falta_envido" in nombres and self.puntos[i] < self.puntos[1 - i]:
                return ("falta_envido", None)
            if t >= 31 and "real_envido" in nombres:
                return ("real_envido", None)
            return ("quiero", None) if t >= umbral or (t >= umbral - 3 and self.mano == i) else ("no_quiero", None)
        if pr is not None:
            if "envido" in nombres and t >= 28 and not error:
                return ("real_envido" if t >= 31 else "envido", None)
            p = self._p(i)
            if error:
                return self.rng.choice([a for a in acc if a[0] in ("quiero", "no_quiero")])
            subir = SUBIDAS.get(pr["valor"])
            if subir in nombres and p > 0.8:
                return (subir, None)
            return ("quiero", None) if p > 0.42 or (p > 0.3 and self.rng.random() < 0.25) else ("no_quiero", None)
        # su turno, sin nada pendiente
        if self.puede_envido(i) and not error and (t >= 27 or (t >= 23 and self.rng.random() < 0.15)):
            return ("falta_envido" if t >= 33 and self.puntos[i] < self.puntos[1 - i] else "real_envido" if t >= 31 else "envido", None)
        canto = SUBIDAS.get(self.valor)
        if canto in nombres:
            p = self._p(i)
            umbral = {1: 0.66, 2: 0.78, 3: 0.88}[self.valor]
            if p > umbral or (self.valor == 1 and self.rng.random() < (0.12 if not error else 0.4)):
                return (canto, None)
        cartas = [c for a, c in acc if a == "carta"]
        if error:
            return ("carta", self.rng.choice(cartas))
        return ("carta", _jugar_carta(cartas, self.mesa[0][1] if self.mesa else None, self.bazas, i))


# ===================================================================== el menú
def jugar(p, ctx, rng=None):
    app = p.app
    r = ctx["rivales"][0]
    juego = Truco(rng=rng, niveles={1: OM.nivel_de(p, r)}, objetivo=OM.AJ.entero("truco_tantos"), sims=OM.AJ.entero("truco_simulaciones"))
    nombre = r["nombre"]
    est = {"acabado": False}

    def q(i):
        return tr("tú") if i == 0 else nombre

    def mano_txt():
        if not juego.cartas[0]:
            return tr("No te quedan cartas.")
        orden = sorted(juego.cartas[0], key=lambda c: -FUERZA[c])
        return tr("Tu mano, de la que más gana a la que menos: {c}. Tienes {t} de envido.").format(c=R.cartas_txt(orden), t=tantos(juego.iniciales[0]))

    def mesa_txt():
        partes = []
        for k, res in enumerate(juego.bazas):
            partes.append(tr("baza {n}, parda").format(n=k + 1) if res is None else tr("baza {n}, para {q}").format(n=k + 1, q=q(res)))
        t = tr("Bazas: {v}.").format(v="; ".join(partes)) if partes else tr("Primera baza.")
        if juego.mesa:
            i, c = juego.mesa[0]
            t += " " + (tr("Has jugado el {c}.") if i == 0 else tr("{q} ha jugado el {c}.")).format(q=nombre, c=R.carta_txt(c))
        t += " " + tr("La mano vale {v}.").format(v=juego.valor) + " " + (tr("Eres mano.") if juego.mano == 0 else tr("Es mano {q}.").format(q=nombre))
        return t

    def marcador():
        t = tr("Llevas {a}; {q}, {b}. Se gana a {o}.").format(a=juego.puntos[0], q=nombre, b=juego.puntos[1], o=juego.objetivo)
        if juego.objetivo >= 30 and juego.objetivo // 2 <= juego.puntos[0] < juego.objetivo:
            t += " " + tr("Estás en las buenas.")
        return t

    def relato_de(suc):
        out = []
        for que, i, v in suc:
            if que == "canta":
                OM.sonar(app, "truco_canto", "mesa_cante", vol=0.8)
                out.append(tr("Cantas {c}.").format(c=NOMBRE_CANTO[v]) if i == 0 else tr("{q} canta: ¡{c}!").format(q=nombre, c=NOMBRE_CANTO[v]))
                if i == 1:
                    t = OM.comenta(p, r, "frases_envite")
                    if t:
                        out.append(t)
            elif que == "quiere":
                out.append(tr("Quieres.") if i == 0 else tr("{q}: quiero.").format(q=nombre))
            elif que == "no_quiere":
                out.append(tr("No quieres.") if i == 0 else tr("{q}: no quiero.").format(q=nombre))
            elif que == "tantos":
                out.append(tr("Tienes {t} de envido.").format(t=v) if i == 0 else tr("{q} tiene {t}.").format(q=nombre, t=v))
            elif que == "puntos":
                pts, por = v
                if i == 0:                          # frases enteras, para que cada idioma las diga a su manera
                    t = {"envido": tr("Te llevas {n} tantos del envido."), "truco": tr("Te llevas {n} tantos por la mano."),
                         "mazo": tr("Te llevas {n} tantos: tu rival se va al mazo.")}[por]
                else:
                    t = {"envido": tr("{q} se lleva {n} tantos del envido."), "truco": tr("{q} se lleva {n} tantos por la mano."),
                         "mazo": tr("{q} se lleva {n} tantos: te vas al mazo.")}[por]
                out.append(t.format(n=pts, q=nombre))
            elif que == "juega":
                app.son("mesa_carta", vol=0.7)
                out.append(tr("Juegas el {c}.").format(c=R.carta_txt(v)) if i == 0 else tr("{q} juega el {c}.").format(q=nombre, c=R.carta_txt(v)))
            elif que == "baza":
                out.append(tr("La baza {n} es parda.").format(n=v) if i is None else tr("Ganas la baza {n}.").format(n=v) if i == 0 else tr("{q} gana la baza {n}.").format(q=nombre, n=v))
            elif que == "gana_mano":
                out.append(tr("Ganas la mano.") if i == 0 else tr("{q} gana la mano.").format(q=nombre))
                t = OM.comenta(p, r, "frases_mala" if i == 0 else "frases_buena")
                if t:
                    out.append(t)
            elif que == "mazo":
                out.append(tr("Te vas al mazo.") if i == 0 else tr("{q} se va al mazo.").format(q=nombre))
            elif que == "nueva_mano":
                app.son("mesa_repartir", vol=0.6)
                out.append(marcador())
                out.append(tr("Nueva mano. Eres mano.") if juego.mano == 0 else tr("Nueva mano. Es mano {q}.").format(q=nombre))
                out.append(mano_txt())
        return out

    def avanzar(relato):
        for _ in range(40):
            if juego.fin:
                break
            a = juego.decidir(1)
            if a is None:
                break
            relato += relato_de(juego.accion(1, *a))
        if juego.fin:
            acabar(relato)
            return
        pr = juego.pendiente
        if pr is not None and pr["a"] == 0:
            relato.append(tr("¿Quieres?"))
        elif juego.turno == 0:
            relato.append(tr("Te toca.") + (" " + tr("{q} ha jugado el {c}.").format(q=nombre, c=R.carta_txt(juego.mesa[0][1])) if juego.mesa else ""))
        m.i = 0
        m.refrescar(False)
        app.decir(" ".join(relato), True)

    def acabar(relato):
        est["acabado"] = True
        relato.append(marcador())
        relato.append(tr("¡Ganas la partida!") if juego.ganador == 0 else tr("{q} gana la partida.").format(q=nombre))
        app.cerrar(m)
        OM.terminar(p, ctx, "gana" if juego.ganador == 0 else "pierde", " ".join(relato))

    def hacer(que, carta=None):
        def f():
            if est["acabado"]:
                return
            suc = juego.accion(0, que, carta)
            if suc is None:
                return
            avanzar(relato_de(suc))
        return f

    ayudas = {
        "quiero": tr("Aceptas lo que te han cantado."), "no_quiero": tr("No lo aceptas: el otro se lleva lo que valía antes, o un punto."),
        "envido": tr("Apuestas dos a tus tantos del envido. Se puede subir."), "real_envido": tr("Apuestas tres a tus tantos del envido."),
        "falta_envido": tr("Te juegas lo que le falta al que va ganando para acabar la partida."),
        "truco": tr("La mano pasa a valer dos, si lo quiere."), "retruco": tr("La mano pasa a valer tres, si lo quiere."),
        "vale_cuatro": tr("La mano pasa a valer cuatro, si lo quiere."), "mazo": tr("Dejas la mano: el otro se lleva lo que vale, y uno más si aún se podía cantar el envido."),
    }
    textos = {"quiero": tr("Quiero"), "no_quiero": tr("No quiero"), "envido": tr("Cantar envido"), "real_envido": tr("Cantar real envido"),
              "falta_envido": tr("Cantar falta envido"), "truco": tr("Cantar truco"), "retruco": tr("Cantar retruco"), "vale_cuatro": tr("Cantar vale cuatro"),
              "mazo": tr("Irte al mazo")}

    def ops():
        if est["acabado"]:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        o = []
        acc = juego.acciones(0)
        for c in sorted((c for a, c in acc if a == "carta"), key=lambda c: -FUERZA[c]):
            o.append(Opcion(tr("Jugar el {c}").format(c=R.carta_txt(c)), hacer("carta", c), callado=True,
                            ayuda=tr("La pones en la mesa. Gana la baza la carta más fuerte: las de arriba de tu mano ganan a las de abajo.")))
        pr = juego.pendiente
        for a, _ in acc:
            if a == "carta":
                continue
            texto = textos[a]
            if pr is not None and a in ("retruco", "vale_cuatro", "truco"):
                texto = tr("Quiero y subo: {c}").format(c=NOMBRE_CANTO[a])
            elif pr is not None and pr["tipo"] == "truco" and a in ("envido", "real_envido", "falta_envido"):
                texto = tr("El envido está primero: {c}").format(c=NOMBRE_CANTO[a])
            o.append(Opcion(texto, hacer(a), callado=True, ayuda=ayudas[a]))
        o.append(Opcion(mano_txt, ayuda=tr("Tus cartas, de la más fuerte a la más floja, y tus tantos del envido.")))
        o.append(Opcion(mesa_txt, ayuda=tr("Cómo van las bazas de esta mano, lo que hay en la mesa y lo que vale la mano.")))
        o.append(Opcion(marcador, ayuda=tr("Los tantos de cada uno.")))
        o.append(Opcion(tr("Explicar las reglas"), lambda: app.decir(OM.reglas(p, "truco"), True), ayuda=tr("Te lee las reglas de este juego.")))
        o.append(Opcion(tr("Dejar la partida"), lambda: OM.confirmar_abandono(p, lambda: (app.cerrar(m), OM.terminar(p, ctx, "abandona", tr("Dejas la partida.")))),
                        ayuda=tr("Cuenta como perdida.")))
        return o
    m = Menu(app, lambda: tr("Truco. ") + marcador(), ops, escapable=False)
    app.abrir(m)
    app.son("mesa_repartir", vol=0.7)
    avanzar([tr("Truco contra {q}, a {o} tantos, sin flor.").format(q=nombre, o=juego.objetivo),
             tr("Eres mano.") if juego.mano == 0 else tr("Es mano {q}.").format(q=nombre), mano_txt()])
    return m, juego
