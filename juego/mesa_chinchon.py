"""El chinchón con la baraja española de cuarenta cartas, sin comodines, de dos a cuatro jugadores.

Cada uno tiene siete cartas. En tu turno robas una, del mazo o la de arriba del descarte, y tiras otra al descarte. Se
ligan cartas en tríos o cuatros del mismo número y en escaleras de tres o más del mismo palo, seguidas (el siete va
seguido de la sota). Puedes cerrar al tirar si las cartas que no ligas suman lo que dicen los datos o menos (cinco, de
serie): entonces se cuentan las sueltas de cada uno, las figuras a diez y las demás por su número; quien cierra con todo
ligado resta diez, y los demás pueden colocar sus sueltas en las jugadas de quien cierra. Quien pasa de cien puntos queda
eliminado, y gana el último que queda. Siete cartas seguidas del mismo palo son chinchón: se gana la partida entera.

La clase Chinchon es la regla y la inteligencia de los rivales, sin menús ni sonidos; jugar() es el menú, con los
ayudantes de ocio_mesa.py. Los números están en data/datos/ocio_mesa.json, sección ocio_mesa.
"""
import random
from itertools import combinations

from .i18n import tr
from .menus import Menu, Opcion
from . import mesa_reglas as R
from . import ocio_mesa as OM

ESCALERA = (1, 2, 3, 4, 5, 6, 7, 10, 11, 12)          # el orden de las escaleras: tras el siete, la sota


def valor(c):
    return 10 if c[0] >= 10 else c[0]


def jugadas_posibles(mano):
    """Todas las jugadas que se pueden ligar con estas cartas: tríos, cuatros y escaleras (también las partes de una larga)."""
    out = []
    por_numero = {}
    for c in mano:
        por_numero.setdefault(c[0], []).append(c)
    for cs in por_numero.values():
        for k in (3, 4):
            out += [tuple(sorted(x)) for x in combinations(cs, k)]
    for palo in range(4):
        pos = sorted(ESCALERA.index(c[0]) for c in mano if c[1] == palo)
        for a in range(len(pos)):
            for b in range(a + 2, len(pos)):
                tramo = pos[a:b + 1]
                if tramo[-1] - tramo[0] == len(tramo) - 1:
                    out.append(tuple((ESCALERA[i], palo) for i in tramo))
    return out


def mejor_reparto(mano):
    """(jugadas, sueltas) que dejan menos puntos sueltos."""
    jugadas = jugadas_posibles(mano)
    mejor = {"pts": sum(valor(c) for c in mano), "j": [], "s": list(mano)}

    def buscar(desde, usadas, elegidas):
        sueltas = [c for c in mano if c not in usadas]
        pts = sum(valor(c) for c in sueltas)
        if pts < mejor["pts"]:
            mejor.update(pts=pts, j=list(elegidas), s=sueltas)
        for k in range(desde, len(jugadas)):
            jg = jugadas[k]
            if not usadas.intersection(jg):
                buscar(k + 1, usadas | set(jg), elegidas + [jg])
    buscar(0, set(), [])
    return mejor["j"], mejor["s"]


def sueltas_pts(mano):
    return sum(valor(c) for c in mejor_reparto(mano)[1])


def es_chinchon(mano):
    return len(mano) == 7 and any(len(j) == 7 and len({c[1] for c in j}) == 1 for j in jugadas_posibles(mano))


def colocar(sueltas, jugadas):
    """Las sueltas de otro que se pueden colocar en las jugadas de quien cierra: (colocadas, las que quedan)."""
    jugadas = [list(j) for j in jugadas]
    quedan = list(sueltas)
    puestas = []
    cambio = True
    while cambio:
        cambio = False
        for c in list(quedan):
            for j in jugadas:
                if len({x[0] for x in j}) == 1:                  # trío: entra la cuarta del mismo número
                    vale = c[0] == j[0][0] and len(j) < 4
                else:
                    pos = sorted(ESCALERA.index(x[0]) for x in j)
                    vale = c[1] == j[0][1] and ESCALERA.index(c[0]) in (pos[0] - 1, pos[-1] + 1)
                if vale:
                    j.append(c)
                    quedan.remove(c)
                    puestas.append(c)
                    cambio = True
                    break
    return puestas, quedan


class Chinchon:
    def __init__(self, jugadores=2, rng=None, niveles=None, limite=100, cierre=5, menos_diez=10, chinchon_gana=True, colocar_sueltas=True):
        self.n = max(2, min(4, int(jugadores)))
        self.rng = rng or random.Random()
        self.niveles = niveles or {}
        self.limite = int(limite)
        self.cierre = int(cierre)
        self.menos_diez = int(menos_diez)
        self.chinchon_gana = bool(chinchon_gana)
        self.colocar_sueltas = bool(colocar_sueltas)
        self.puntos = [0] * self.n
        self.eliminados = set()
        self.repartidor = self.rng.randrange(self.n)
        self.fin = False
        self.ganador = None
        self.manos_jugadas = 0
        self.ultimo = None                # lo último que se ha contado: {"cierra", "chinchon", "cuentas": {j: (pts, sueltas, colocadas)}}
        self.nueva_mano()

    def en_juego(self):
        return [i for i in range(self.n) if i not in self.eliminados]

    def siguiente(self, i):
        for k in range(1, self.n + 1):
            j = (i + k) % self.n
            if j not in self.eliminados:
                return j
        return i

    def nueva_mano(self):
        self.mazo = R.baraja(self.rng)
        self.manos = [[] for _ in range(self.n)]
        for _ in range(7):
            for i in self.en_juego():
                self.manos[i].append(self.mazo.pop())
        self.descarte = [self.mazo.pop()]
        self.repartidor = self.siguiente(self.repartidor)
        self.turno = self.siguiente(self.repartidor)
        self.robada = False               # el del turno ya ha robado y le toca tirar
        self.cogida = None                # la que acaba de coger del descarte: esa no se puede volver a tirar

    # ------------------------------------------------------------------ jugar
    def robar(self, i, del_descarte=False):
        if i != self.turno or self.robada or self.fin:
            return None
        self.cogida = None
        if del_descarte and self.descarte:
            c = self.cogida = self.descarte.pop()
        else:
            if not self.mazo:                                    # se acaba el mazo: se baraja el descarte, menos la de arriba
                arriba = self.descarte.pop()
                self.mazo = self.descarte
                self.rng.shuffle(self.mazo)
                self.descarte = [arriba]
            c = self.mazo.pop()
        self.manos[i].append(c)
        self.robada = True
        return c

    def puede_cerrar(self, i, c):
        resto = [x for x in self.manos[i] if x != c]
        return self.robada and i == self.turno and c in self.manos[i] and c != self.cogida and sueltas_pts(resto) <= self.cierre

    def tirar(self, i, c, cerrar=False):
        """Tira una carta al descarte, y cierra si se pide y se puede. Devuelve True si se ha cerrado."""
        if i != self.turno or not self.robada or c not in self.manos[i] or c == self.cogida:
            return False
        cierra = cerrar and self.puede_cerrar(i, c)
        self.manos[i].remove(c)
        self.descarte.append(c)
        self.robada = False
        if cierra:
            self._contar(i)
            return True
        self.turno = self.siguiente(i)
        return False

    def _contar(self, quien):
        self.manos_jugadas += 1
        mano = self.manos[quien]
        if self.chinchon_gana and es_chinchon(mano):
            self.ultimo = {"cierra": quien, "chinchon": True, "cuentas": {}}
            self.fin, self.ganador = True, quien
            return
        jugadas, sueltas = mejor_reparto(mano)
        cuentas = {quien: (-self.menos_diez if not sueltas else sum(valor(c) for c in sueltas), sueltas, [])}
        for i in self.en_juego():
            if i == quien:
                continue
            _, s = mejor_reparto(self.manos[i])
            puestas = []
            if self.colocar_sueltas:
                puestas, s = colocar(s, jugadas)
            cuentas[i] = (sum(valor(c) for c in s), s, puestas)
        for i, (pts, _, _) in cuentas.items():
            self.puntos[i] += pts
        fuera = [i for i in self.en_juego() if self.puntos[i] > self.limite]
        self.ultimo = {"cierra": quien, "chinchon": False, "cuentas": cuentas, "fuera": fuera}
        quedan = [i for i in self.en_juego() if i not in fuera]
        if not quedan:                                           # todos pasan a la vez: gana el que menos tiene
            self.fin, self.ganador = True, min(self.en_juego(), key=lambda i: self.puntos[i])
            return
        self.eliminados.update(fuera)
        if len(quedan) == 1:
            self.fin, self.ganador = True, quedan[0]
            return
        self.nueva_mano()

    # ------------------------------------------------------------------ los rivales
    def _equivoca(self, i):
        return R._se_equivoca(self.niveles.get(i, "normal"), self.rng)

    def mejor_tirada(self, i):
        """La carta que conviene tirar: la que deja menos puntos sueltos; a igualdad, la que más vale."""
        mano = self.manos[i]
        return min((c for c in mano if c != self.cogida), key=lambda c: (sueltas_pts([x for x in mano if x != c]), -valor(c)))

    def turno_ia(self, i):
        """Juega el turno entero de un rival: [(qué, carta)] con qué en roba_mazo, roba_descarte, tira o cierra."""
        out = []
        arriba = self.descarte[-1] if self.descarte else None
        antes = sueltas_pts(self.manos[i])
        coger = False
        if arriba is not None:
            con = self.manos[i] + [arriba]
            despues = min(sueltas_pts([x for x in con if x != c]) for c in con if c != arriba)
            coger = despues < antes - 1
        if self._equivoca(i):
            coger = self.rng.random() < 0.3
        c = self.robar(i, coger)
        out.append(("roba_descarte" if coger else "roba_mazo", c))
        tira = self.mejor_tirada(i)
        if self._equivoca(i):
            _, sueltas = mejor_reparto(self.manos[i])
            tira = self.rng.choice([c for c in (sueltas or self.manos[i]) if c != self.cogida] or [self.mejor_tirada(i)])
        cerrar = self.puede_cerrar(i, tira)
        self.tirar(i, tira, cerrar)
        out.append(("cierra" if cerrar else "tira", tira))
        return out


def jugadas_txt(jugadas):
    out = []
    for j in jugadas:
        if len({c[0] for c in j}) == 1:
            out.append((tr("cuatro de {n}") if len(j) == 4 else tr("trío de {n}")).format(n=R.NOMBRE_NUMERO[j[0][0]]))
        else:
            orden = sorted(j, key=lambda c: ESCALERA.index(c[0]))
            out.append(tr("escalera de {p}: {v}").format(p=R.PALOS[j[0][1]], v=", ".join(R.NOMBRE_NUMERO[c[0]] for c in orden)))
    return "; ".join(out)


# ===================================================================== el menú
def jugar(p, ctx, rng=None):
    app = p.app
    riv = ctx["rivales"]
    n = 1 + len(riv)
    A = OM.AJ
    niveles = {i + 1: OM.nivel_de(p, r) for i, r in enumerate(riv)}
    juego = Chinchon(n, rng=rng, niveles=niveles, limite=A.entero("chinchon_limite"), cierre=A.entero("chinchon_cierre"),
                     menos_diez=A.entero("chinchon_menos_diez"), chinchon_gana=bool(A.entero("chinchon_gana")), colocar_sueltas=bool(A.entero("chinchon_colocar")))
    nombres = {0: tr("Tú")}
    for i, r in enumerate(riv):
        nombres[i + 1] = r["nombre"]
    quien_r = {i + 1: r for i, r in enumerate(riv)}
    est = {"acabado": False}

    def mano_txt():
        jugadas, sueltas = mejor_reparto(juego.manos[0])
        t = tr("Tu mano: {c}.").format(c=R.cartas_txt(sorted(juego.manos[0], key=lambda c: (c[1], ESCALERA.index(c[0])))))
        if jugadas:
            t += " " + tr("Ligas {v}.").format(v=jugadas_txt(jugadas))
        t += " " + (tr("Sueltas: {c}, que suman {n}.").format(c=R.cartas_txt(sueltas), n=sum(valor(c) for c in sueltas)) if sueltas else tr("Todo ligado."))
        return t

    def mesa_txt():
        arriba = juego.descarte[-1] if juego.descarte else None
        t = tr("Arriba del descarte: el {c}.").format(c=R.carta_txt(arriba)) if arriba else tr("El descarte está vacío.")
        return t + " " + tr("Quedan {k} cartas en el mazo.").format(k=len(juego.mazo))

    def marcador():
        partes = [tr("tú, {n}").format(n=juego.puntos[0])] + [tr("{q}, {n}").format(q=nombres[i], n=juego.puntos[i]) + (tr(", eliminado") if i in juego.eliminados else "")
                                                             for i in range(1, n)]
        return tr("Puntos: {v}. Se elimina quien pasa de {l}.").format(v="; ".join(partes), l=juego.limite)

    def cuenta_txt():
        u = juego.ultimo or {}
        out = []
        q = u.get("cierra")
        if u.get("chinchon"):
            app.son("mesa_cante", vol=0.9)
            return [tr("¡Chinchón! Siete seguidas del mismo palo.") if q == 0 else tr("¡{q} hace chinchón!").format(q=nombres[q])]
        out.append(tr("Cierras.") if q == 0 else tr("{q} cierra.").format(q=nombres[q]))
        for i, (pts, sueltas, puestas) in sorted(u.get("cuentas", {}).items()):
            nombre = tr("tú") if i == 0 else nombres[i]
            t = tr("{q}: menos {n}, todo ligado.").format(q=nombre, n=-pts) if pts < 0 else tr("{q}: {n} puntos.").format(q=nombre, n=pts)
            if puestas:
                t += " " + tr("Coloca {c}.").format(c=R.cartas_txt(puestas))
            out.append(t)
        for i in u.get("fuera", []):
            out.append(tr("Pasas de {l}: quedas eliminado.").format(l=juego.limite) if i == 0 else tr("{q} pasa de {l} y queda fuera.").format(q=nombres[i], l=juego.limite))
        return out

    def rivales(relato):
        for _ in range(200):
            if juego.fin or juego.turno == 0:
                break
            if 0 in juego.eliminados:
                break
            i = juego.turno
            manos_antes = juego.manos_jugadas
            for que, c in juego.turno_ia(i):
                if que == "roba_descarte":
                    relato.append(tr("{q} coge el {c} del descarte.").format(q=nombres[i], c=R.carta_txt(c)))
                elif que == "roba_mazo":
                    relato.append(tr("{q} roba del mazo.").format(q=nombres[i]))
                elif que == "tira":
                    relato.append(tr("{q} tira el {c}.").format(q=nombres[i], c=R.carta_txt(c)))
                else:
                    app.son("mesa_carta", vol=0.8)
                    relato.append(tr("{q} tira el {c} boca abajo y cierra.").format(q=nombres[i], c=R.carta_txt(c)))
                    t = OM.comenta(p, quien_r.get(i), "frases_buena")
                    if t:
                        relato.append(t)
            if juego.manos_jugadas != manos_antes:
                relato += cuenta_txt()
                if not juego.fin:
                    relato.append(marcador())
                    relato.append(nueva_mano_txt())
        seguir(relato)

    def nueva_mano_txt():
        app.son("mesa_repartir", vol=0.6)
        return tr("Nueva mano: reparte {q}.").format(q=nombres[juego.repartidor]) + " " + mano_txt()

    def seguir(relato):
        if juego.fin or 0 in juego.eliminados:
            acabar(relato)
            return
        if juego.turno != 0:
            rivales(relato)
            return
        relato.append(tr("Te toca: roba del mazo o coge la del descarte, el {c}.").format(c=R.carta_txt(juego.descarte[-1])) if juego.descarte else tr("Te toca robar."))
        m.i = 0
        m.refrescar(False)
        app.decir(" ".join(relato), True)

    def acabar(relato):
        est["acabado"] = True
        g = juego.ganador if juego.fin else None
        if 0 in juego.eliminados and not juego.fin:
            relato.append(tr("Quedas fuera de la partida."))
            g = -1
        relato.append(tr("¡Ganas la partida!") if g == 0 else tr("Gana {q}.").format(q=nombres[g]) if g in nombres else "")
        app.cerrar(m)
        if g in quien_r:
            ctx["rival"] = quien_r[g]
        OM.terminar(p, ctx, "gana" if g == 0 else "pierde", " ".join(x for x in relato if x))

    def robar(del_descarte):
        def f():
            if est["acabado"] or juego.turno != 0 or juego.robada:
                return
            c = juego.robar(0, del_descarte)
            app.son("mesa_carta", vol=0.6)
            m.i = 0
            m.refrescar(False)
            app.decir((tr("Coges el {c}.") if del_descarte else tr("Robas el {c}.")).format(c=R.carta_txt(c)) + " " + tr("Ahora tira una."), True)
        return f

    def tirar(c, cerrar):
        def f():
            if est["acabado"] or juego.turno != 0 or not juego.robada:
                return
            app.son("mesa_carta", vol=0.7)
            cerro = juego.tirar(0, c, cerrar)
            relato = [tr("Tiras el {c} boca abajo y cierras.").format(c=R.carta_txt(c)) if cerro else tr("Tiras el {c}.").format(c=R.carta_txt(c))]
            if cerro:
                relato += cuenta_txt()
                if not juego.fin:
                    relato.append(marcador())
                    relato.append(nueva_mano_txt())
            seguir(relato)
        return f

    def ops():
        if est["acabado"]:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        o = []
        if juego.turno == 0 and not juego.robada:
            o.append(Opcion(tr("Robar del mazo"), robar(False), callado=True, ayuda=tr("Coges la carta de arriba del mazo, sin verla antes.")))
            if juego.descarte:
                o.append(Opcion(lambda: tr("Coger el {c} del descarte").format(c=R.carta_txt(juego.descarte[-1])), robar(True), callado=True,
                                ayuda=tr("Te quedas con la carta que acaba de tirar el de antes. Todos saben qué has cogido.")))
        elif juego.turno == 0:
            mano = sorted(juego.manos[0], key=lambda c: (c[1], ESCALERA.index(c[0])))
            for c in mano:
                if juego.puede_cerrar(0, c):
                    resto = [x for x in juego.manos[0] if x != c]
                    pts = sueltas_pts(resto)
                    o.append(Opcion(tr("Cerrar tirando el {c}: {v}").format(c=R.carta_txt(c), v=tr("todo ligado, menos {n}").format(n=juego.menos_diez) if not pts else
                                                                                           tr("te quedan {n} sueltos").format(n=pts)), tirar(c, True), callado=True,
                                    ayuda=tr("Tiras esa boca abajo y cierras la mano: se cuentan las sueltas de cada uno.")))
            for c in (x for x in mano if x != juego.cogida):
                o.append(Opcion(tr("Tirar el {c}").format(c=R.carta_txt(c)), tirar(c, False), callado=True,
                                ayuda=tr("La dejas arriba del descarte: el siguiente la puede coger.")))
        o.append(Opcion(mano_txt, ayuda=tr("Tus cartas por palos, lo que ligas y lo que suman las sueltas: las figuras valen diez y las demás, su número.")))
        o.append(Opcion(mesa_txt, ayuda=tr("La carta de arriba del descarte y las que quedan en el mazo.")))
        o.append(Opcion(marcador, ayuda=tr("Los puntos de cada uno. Cuantos menos, mejor.")))
        o.append(Opcion(tr("Explicar las reglas"), lambda: app.decir(OM.reglas(p, "chinchon"), True), ayuda=tr("Te lee las reglas de este juego.")))
        o.append(Opcion(tr("Dejar la partida"), lambda: OM.confirmar_abandono(p, lambda: (app.cerrar(m), OM.terminar(p, ctx, "abandona", tr("Dejas la partida.")))),
                        ayuda=tr("Cuenta como perdida.")))
        return o
    m = Menu(app, lambda: tr("Chinchón. ") + marcador(), ops, escapable=False)
    app.abrir(m)
    app.son("mesa_repartir", vol=0.7)
    contra = ", ".join(nombres[i] for i in range(1, n))
    seguir([tr("Chinchón contra {r}, hasta {l} puntos. Reparte {q}.").format(r=contra, l=juego.limite, q=nombres[juego.repartidor]), mano_txt()])
    return m, juego
