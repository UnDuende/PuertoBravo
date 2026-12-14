"""Póquer Texas hold'em (versión 1.8.0), en el casino y en la trastienda de las tabernas.

Se juega con menús: cada opción es una jugada (pasar, igualar, subir, ir con todo o retirarte) y el lector cuenta lo que
hacen los demás. Cada rival tiene su carácter en los datos (ocio.json, rivales_ocio): su habilidad, lo que le gusta ir de
farol y lo agresivo que es. Las mesas, con sus ciegas y su entrada, están en mesas_poquer.
"""
from .i18n import tr
import random
from collections import Counter

from . import ocio
from .ocio import AJ

PALOS = (tr("picas"), tr("corazones"), tr("diamantes"), tr("tréboles"))
FIGURAS = {11: tr("jota"), 12: tr("reina"), 13: tr("rey"), 14: tr("as")}
JUGADAS = (tr("carta alta"), tr("pareja"), tr("doble pareja"), tr("trío"), tr("escalera"), tr("color"), tr("full"), tr("póquer"), tr("escalera de color"))


def baraja():
    return [(r, s) for r in range(2, 15) for s in range(4)]


def carta_txt(c):
    return tr("{r} de {p}").format(r=FIGURAS.get(c[0], str(c[0])), p=PALOS[c[1]])


def cartas_txt(cs):
    return ", ".join(carta_txt(c) for c in cs) if cs else tr("ninguna")


def _escalera(rangos):
    rs = set(rangos)
    if 14 in rs:
        rs.add(1)
    for alta in range(14, 4, -1):
        if all(r in rs for r in range(alta - 4, alta + 1)):
            return alta
    return None


def valor(cartas):
    """El valor de la mejor jugada de cinco con esas cartas (de cinco a siete): una tupla que se compara, mayor es mejor."""
    rangos = sorted((c[0] for c in cartas), reverse=True)
    cuenta = Counter(rangos)
    palos = Counter(c[1] for c in cartas)
    color = next((s for s, n in palos.items() if n >= 5), None)
    if color is not None:
        del_color = sorted((c[0] for c in cartas if c[1] == color), reverse=True)
        e = _escalera(del_color)
        if e:
            return (8, e)
    grupos = sorted(cuenta.items(), key=lambda x: (-x[1], -x[0]))
    if grupos[0][1] == 4:
        return (7, grupos[0][0], max(r for r in rangos if r != grupos[0][0]))
    trios = sorted((r for r, n in cuenta.items() if n >= 3), reverse=True)
    if trios:
        resto = [r for r, n in cuenta.items() if n >= 2 and r != trios[0]]
        if resto:
            return (6, trios[0], max(resto))
    if color is not None:
        return (5,) + tuple(del_color[:5])
    e = _escalera(rangos)
    if e:
        return (4, e)
    if trios:
        return (3, trios[0]) + tuple([r for r in rangos if r != trios[0]][:2])
    pares = sorted((r for r, n in cuenta.items() if n >= 2), reverse=True)
    if len(pares) >= 2:
        return (2, pares[0], pares[1], max([r for r in rangos if r not in pares[:2]] or [0]))
    if pares:
        return (1, pares[0]) + tuple([r for r in rangos if r != pares[0]][:3])
    return (0,) + tuple(rangos[:5])


def jugada_txt(v):
    nombre = JUGADAS[v[0]]
    if v[0] == 8 and v[1] == 14:
        return tr("escalera real")
    if v[0] in (1, 3, 7):
        return tr("{j} de {r}").format(j=nombre, r=_plural(v[1]))
    if v[0] == 2:
        return tr("{j}, de {a} y de {b}").format(j=nombre, a=_plural(v[1]), b=_plural(v[2]))
    if v[0] == 6:
        return tr("full de {a} y {b}").format(a=_plural(v[1]), b=_plural(v[2]))
    if v[0] in (4, 8):
        return tr("{j} al {r}").format(j=nombre, r=FIGURAS.get(v[1], str(v[1])))
    if v[0] == 0:
        return tr("carta alta, {r}").format(r=FIGURAS.get(v[1], str(v[1])))
    return nombre


def _plural(r):
    return {11: tr("jotas"), 12: tr("reinas"), 13: tr("reyes"), 14: tr("ases")}.get(r, tr("{n}").format(n=r))


def fuerza(mano, mesa, rivales, sims, rng=random):
    """La probabilidad, de 0 a 1, de que esa mano gane contra tantos rivales con cartas al azar, jugando la partida muchas
    veces de mentira con lo que falta por salir."""
    vistas = set(mano) | set(mesa)
    resto = [c for c in baraja() if c not in vistas]
    rivales = max(1, min(rivales, 4))
    faltan = 5 - len(mesa)
    gana = 0.0
    for _ in range(max(1, sims)):
        saca = rng.sample(resto, faltan + 2 * rivales)
        tablero = list(mesa) + saca[:faltan]
        mia = valor(list(mano) + tablero)
        mejor = True
        empate = False
        for i in range(rivales):
            otra = valor(saca[faltan + 2 * i:faltan + 2 * i + 2] + tablero)
            if otra > mia:
                mejor = False
                break
            if otra == mia:
                empate = True
        gana += (0.5 if empate else 1.0) if mejor else 0.0
    return gana / max(1, sims)


def repartir_bote(jugadores, valores):
    """Reparte lo apostado entre los que siguen en la mano, con botes aparte cuando alguien ha ido con todo. valores:
    {índice: valor de su jugada}. Devuelve {índice: fichas que gana}."""
    vivos = [i for i, j in enumerate(jugadores) if not j["fuera"]]
    if len(vivos) == 1:
        return {vivos[0]: sum(j["total"] for j in jugadores)}
    niveles = sorted({j["total"] for j in jugadores if j["total"] > 0})
    previo = 0
    arrastre = 0
    gana = {}
    for nivel in niveles:
        bote = sum(min(j["total"], nivel) - min(j["total"], previo) for j in jugadores) + arrastre
        cand = [i for i in vivos if jugadores[i]["total"] >= nivel]
        previo = nivel
        if not cand:
            arrastre = bote
            continue
        arrastre = 0
        mejor = max(valores[i] for i in cand)
        ganadores = [i for i in cand if valores[i] == mejor]
        parte, sobra = divmod(bote, len(ganadores))
        for k, i in enumerate(ganadores):
            gana[i] = gana.get(i, 0) + parte + (sobra if k == 0 else 0)
    if arrastre:                                             # lo de quien se retiró por encima de todos: al mejor que queda
        mejor = max(valores[i] for i in vivos)
        i = next(i for i in vivos if valores[i] == mejor)
        gana[i] = gana.get(i, 0) + arrastre
    return gana


# ======================================================================== la mesa
class Mesa:
    """Una mesa de póquer: los jugadores, la mano en curso y las decisiones de los rivales."""

    def __init__(self, p, mesa, rivales, rng=None):
        self.p = p
        self.mesa = mesa
        self.rng = rng or random.Random()
        self.ciega = max(1, int(mesa.get("ciega", 5)))
        entrada = int(mesa.get("entrada", 200))
        self.jugadores = [{"nombre": tr("Tú"), "yo": True, "fichas": entrada, "rival": None}]
        for r in rivales:
            self.jugadores.append(self._sentar(r, entrada))
        self.boton = self.rng.randrange(len(self.jugadores))
        self.reserva = []
        self.fase = "espera"
        self.mesa_cartas = []
        self.relato = []
        self.manos = 0

    def _sentar(self, r, entrada):
        return {"nombre": r["nombre"], "yo": False, "fichas": int(entrada * self.rng.uniform(0.8, 1.5)), "rival": r}

    def yo(self):
        return self.jugadores[0]

    def bote(self):
        return sum(j["total"] for j in self.jugadores)

    def activos(self):
        return [i for i, j in enumerate(self.jugadores) if not j["fuera"]]

    def pueden_hablar(self):
        return [i for i, j in enumerate(self.jugadores) if not j["fuera"] and not j["todo"]]

    def coste(self, i):
        return self.apuesta_max - self.jugadores[i]["apuesta"]

    # ------------------------------------------------------------------ la mano
    def nueva_mano(self):
        self.jugadores = [j for j in self.jugadores if j["yo"] or j["fichas"] > 0]
        self.manos += 1
        self.baraja = baraja()
        self.rng.shuffle(self.baraja)
        self.mesa_cartas = []
        for j in self.jugadores:
            j.update(mano=[self.baraja.pop(), self.baraja.pop()], apuesta=0, total=0, fuera=j["fichas"] <= 0, todo=False, farol=False)
        n = len(self.jugadores)
        self.boton = (self.boton + 1) % n
        self.relato = []
        peq, gra = (self.boton + 1) % n, (self.boton + 2) % n
        if n == 2:
            peq, gra = self.boton, (self.boton + 1) % n
        self._poner(peq, self.ciega, tr("pone la ciega pequeña"))
        self._poner(gra, self.ciega * 2, tr("pone la ciega grande"))
        self.apuesta_max = max(j["apuesta"] for j in self.jugadores)
        self.subida_min = self.ciega * 2
        self.fase = "preflop"
        self.turno = (gra + 1) % n
        self.pendientes = set(self.pueden_hablar())

    def _poner(self, i, n, que):
        j = self.jugadores[i]
        n = min(n, j["fichas"])
        j["fichas"] -= n
        j["apuesta"] += n
        j["total"] += n
        if j["fichas"] == 0:
            j["todo"] = True
        self.relato.append(tr("{n} {q}: {f}").format(n=j["nombre"], q=que, f=n))

    def accion(self, i, que, hasta=0):
        """Una jugada: pasar, igualar, subir (hasta esa apuesta), todo o retirarse."""
        j = self.jugadores[i]
        nombre = j["nombre"]
        car = ocio.caracter_txt(j["rival"]) if j.get("rival") else ""
        quien = nombre + (", " + car if car else "") if not j["yo"] else tr("Tú")
        coste = self.coste(i)
        if que == "retirarse":
            j["fuera"] = True
            self.relato.append(tr("{q} se retira").format(q=quien) if not j["yo"] else tr("Te retiras"))
        elif que in ("pasar", "igualar") or (que == "subir" and hasta <= self.apuesta_max):
            if coste <= 0:
                self.relato.append(tr("{q} pasa").format(q=quien) if not j["yo"] else tr("Pasas"))
            else:
                pone = min(coste, j["fichas"])
                self._mover(j, pone)
                self.relato.append((tr("{q} iguala {n}").format(q=quien, n=pone) if not j["yo"] else tr("Igualas {n}").format(n=pone)) + (tr(", y va con todo") if j["todo"] else ""))
        else:
            if que == "todo":
                hasta = j["apuesta"] + j["fichas"]
            hasta = min(hasta, j["apuesta"] + j["fichas"])
            subida = hasta - self.apuesta_max
            self._mover(j, hasta - j["apuesta"])
            if subida > 0:
                self.subida_min = max(self.subida_min, subida)
                self.apuesta_max = hasta
                self.pendientes = set(k for k in self.pueden_hablar() if k != i)
            if j["todo"]:
                self.relato.append(tr("{q} va con todo: {n}").format(q=quien, n=hasta) if not j["yo"] else tr("Vas con todo: {n}").format(n=hasta))
            else:
                self.relato.append(tr("{q} sube a {n}").format(q=quien, n=hasta) if not j["yo"] else tr("Subes a {n}").format(n=hasta))
        self.pendientes.discard(i)
        if que != "retirarse" and (que != "pasar" or coste > 0):
            self.p.app.son("fichas", vol=0.5)

    def _mover(self, j, n):
        n = max(0, min(n, j["fichas"]))
        j["fichas"] -= n
        j["apuesta"] += n
        j["total"] += n
        if j["fichas"] == 0:
            j["todo"] = True

    def decide(self, i):
        """Lo que hace un rival: según la fuerza de su mano, lo que cuesta seguir, su habilidad y su carácter."""
        j = self.jugadores[i]
        r = j["rival"] or {}
        hab = float(r.get("habilidad", 50))
        farol = float(r.get("farol", 20))
        agr = float(r.get("agresividad", 40))
        otros = len(self.activos()) - 1
        sims = max(10, AJ.entero("poquer_simulaciones") * (60 + int(hab)) // 100)
        eq = fuerza(j["mano"], self.mesa_cartas, otros, sims, self.rng)
        eq = max(0.0, min(1.0, eq + self.rng.gauss(0, (100 - hab) / 400.0)))     # quien juega peor se equivoca más al medir su mano
        coste = self.coste(i)
        bote = self.bote()
        precio = coste / float(bote + coste) if coste else 0.0
        if not j["farol"] and self.rng.random() * 100 < farol * 0.35:
            j["farol"] = eq < 0.4
        sube_si = 0.66 - agr / 500.0
        if (j["farol"] or eq > sube_si + self.rng.uniform(-0.07, 0.07)) and self.rng.random() < 0.35 + agr / 200.0 and j["fichas"] > coste:
            tam = max(self.subida_min, int(bote * self.rng.uniform(0.4, 0.9)))
            hasta = self.apuesta_max + (tam // self.ciega) * self.ciega
            if hasta - j["apuesta"] >= j["fichas"] * 0.8:
                return ("todo", 0)
            return ("subir", hasta)
        if coste == 0:
            return ("pasar", 0)
        if j["farol"] and self.rng.random() < 0.6:
            return ("igualar", 0)
        if eq >= precio * (1.15 - hab / 400.0) or (coste <= self.ciega and eq > 0.2):
            return ("igualar", 0)
        return ("retirarse", 0)

    def ronda_cerrada(self):
        return not self.pendientes or len(self.activos()) <= 1

    def siguiente(self, i):
        n = len(self.jugadores)
        for k in range(1, n + 1):
            x = (i + k) % n
            if x in self.pendientes:
                return x
        return None

    def calle(self):
        """Sale la siguiente carta o cartas a la mesa. Devuelve False si ya no quedan y toca enseñar."""
        for j in self.jugadores:
            j["apuesta"] = 0
        self.apuesta_max = 0
        self.subida_min = self.ciega * 2
        if self.fase == "preflop":
            self.baraja.pop()
            self.mesa_cartas += [self.baraja.pop() for _ in range(3)]
            self.fase = "flop"
            self.relato.append(tr("Sale el flop: {c}").format(c=cartas_txt(self.mesa_cartas)))
        elif self.fase in ("flop", "turn"):
            self.baraja.pop()
            self.mesa_cartas.append(self.baraja.pop())
            self.relato.append((tr("Sale el turn: {c}") if self.fase == "flop" else tr("Sale el river: {c}")).format(c=carta_txt(self.mesa_cartas[-1])))
            self.fase = "turn" if self.fase == "flop" else "river"
        else:
            return False
        self.p.app.son("cartas", vol=0.6)
        self.pendientes = set(self.pueden_hablar()) if len(self.pueden_hablar()) > 1 else set()
        self.turno = self.siguiente(self.boton)
        return True

    def avanzar(self):
        """Juegan los rivales hasta que te toca a ti o se acaba la mano. Devuelve True si te toca."""
        for _ in range(200):
            if len(self.activos()) <= 1:
                self.fin_mano()
                return False
            if self.ronda_cerrada():
                if not self.calle():
                    self.fin_mano()
                    return False
                continue
            if self.turno is None or self.turno not in self.pendientes:
                self.turno = self.siguiente(self.turno if self.turno is not None else self.boton)
                if self.turno is None:
                    continue
            if self.jugadores[self.turno]["yo"]:
                return True
            que, hasta = self.decide(self.turno)
            self.accion(self.turno, que, hasta)
            self.turno = self.siguiente(self.turno)
        self.fin_mano()
        return False

    def fin_mano(self):
        vivos = self.activos()
        valores = {i: valor(self.jugadores[i]["mano"] + self.mesa_cartas) for i in vivos}
        if len(vivos) > 1:
            while len(self.mesa_cartas) < 5:                    # si todos van con todo, salen las que faltan
                self.mesa_cartas.append(self.baraja.pop())
            valores = {i: valor(self.jugadores[i]["mano"] + self.mesa_cartas) for i in vivos}
            self.relato.append(tr("En la mesa: {c}").format(c=cartas_txt(self.mesa_cartas)))
            for i in vivos:
                j = self.jugadores[i]
                if j["yo"]:
                    self.relato.append(tr("Tú enseñas {c}: {v}").format(c=cartas_txt(j["mano"]), v=jugada_txt(valores[i])))
                else:
                    self.relato.append(tr("{n} enseña {c}: {v}").format(n=j["nombre"], c=cartas_txt(j["mano"]), v=jugada_txt(valores[i]))
                                       + (tr(". ¡Iba de farol!") if j["farol"] and valores[i][0] <= 1 else ""))
        gana = repartir_bote(self.jugadores, valores)
        for i, n in gana.items():
            j = self.jugadores[i]
            j["fichas"] += n
            self.relato.append(tr("Te llevas {n} fichas").format(n=n) if j["yo"] else tr("{n} se lleva {f} fichas").format(n=j["nombre"], f=n))
        self.ultima_ganancia = gana.get(0, 0)
        self.fase = "espera"
        for j in self.jugadores:
            if not j["yo"] and j["fichas"] <= 0:
                self.relato.append(tr("{n} se ha quedado sin fichas y se levanta").format(n=j["nombre"]))
        self.jugadores = [j for j in self.jugadores if j["yo"] or j["fichas"] > 0]
        self.p.app.son("dinero" if gana.get(0) else "fichas", vol=0.6)

    def contar(self):
        t = ". ".join(self.relato)
        self.relato = []
        return (t + ".") if t else ""

    def jugadores_txt(self):
        out = []
        for j in self.jugadores[1:]:
            estado = tr("retirado") if j.get("fuera") else tr("con todo") if j.get("todo") else tr("apuesta {n}").format(n=j.get("apuesta", 0))
            car = ocio.caracter_txt(j["rival"]) if j.get("rival") else ""
            out.append(tr("{n}{c}: {f} fichas, {e}").format(n=j["nombre"], c=", " + car if car else "", f=j["fichas"], e=estado))
        return ". ".join(out) + "." if out else tr("No queda nadie en la mesa.")


# ======================================================================== menús
def menu_mesas(p, l, g):
    """Las mesas de póquer de un lugar. g es la ficha del juego en ocio, o None desde el casino de un negocio
    (negocios_mas): entonces la ayuda es solo la de cada mesa (issue 212)."""
    from .menus import Menu, Opcion
    app = p.app
    tipos_l = {l.tipo} | ({"casino"} if l.get("casino") else set())          # el gran casino es un negocio con mesas de casino (1.8.6)
    mesas = [m for m in ocio.lista(p, "mesas_poquer") if tipos_l & set(m.get("tipos") or []) or l.id in (m.get("lugares") or [])]
    if not mesas:
        app.son("error")
        p.decir(tr("Aquí no hay ninguna mesa de póquer."), True)
        return

    def sentarse(mesa):
        def f():
            entrada = int(mesa.get("entrada", 200))
            if not p.pagar(entrada):
                return
            app.cerrar(mm)
            jugar(p, mesa)
        return f
    mm = Menu(app, lambda: tr("Póquer. Tienes {v}").format(v=ocio.euros(p.j.dinero)),
              [Opcion(tr("{n}: ciegas de {a} y {b}, entrada de {e}").format(n=m["nombre"], a=m.get("ciega", 5), b=int(m.get("ciega", 5)) * 2, e=ocio.euros(m.get("entrada", 200))),
                      sentarse(m), ayuda=(m.get("desc", "") + " " + (g or {}).get("ayuda", "")).strip()) for m in mesas] + [Opcion(tr("Volver"), lambda: app.cerrar(mm))])
    app.abrir(mm)
    return mm


def jugar(p, mesa_d, rng=None):
    """Te sientas con la entrada en fichas. Al levantarte, las fichas que te queden vuelven a ser euros."""
    from .menus import Menu, Opcion
    app = p.app
    rng = rng or random.Random()
    cand = ocio.rivales_para(p, "poquer")
    rng.shuffle(cand)
    n = max(1, min(len(cand), int(mesa_d.get("rivales", AJ.entero("poquer_rivales")))))
    mesa = Mesa(p, mesa_d, cand[:n], rng)
    entrada = int(mesa_d.get("entrada", 200))
    est = {"mesa": mesa, "entrada": entrada}

    def levantarse():
        f = mesa.yo()["fichas"]
        app.cerrar(m)
        if f:
            p.dar_dinero(f)
        dif = f - entrada
        ocio.estado(p)["jugadas"]["poquer"] = int(ocio.estado(p)["jugadas"].get("poquer", 0)) + 1
        p.pasar_horas(min(4.0, 0.25 * max(1, mesa.manos)))
        p.decir(tr("Te levantas con {f} fichas: {r}. Tienes {v}.").format(f=f, r=tr("ganas {v}").format(v=ocio.euros(dif)) if dif > 0 else tr("pierdes {v}").format(v=ocio.euros(-dif)) if dif < 0 else tr("ni ganas ni pierdes"),
                                                                              v=ocio.euros(p.j.dinero)), True)

    def jugar_mano():
        if mesa.yo()["fichas"] <= 0:
            app.son("error")
            p.decir(tr("No te quedan fichas. Levántate o vuelve a comprar."), True)
            return
        if len(mesa.jugadores) < 2:
            p.decir(tr("Has dejado la mesa limpia: no queda nadie contra quien jugar."), True)
            return
        app.son("cartas")
        mesa.nueva_mano()
        _seguir(tr("Mano {n}. Tus cartas: {c}.").format(n=mesa.manos, c=cartas_txt(mesa.yo()["mano"])))

    def recomprar():
        if p.pagar(entrada):
            mesa.yo()["fichas"] += entrada
            est["entrada"] += entrada
            p.decir(tr("Compras {n} fichas más.").format(n=entrada), True)
            m.refrescar(False)

    def _seguir(antes=""):
        te_toca = mesa.avanzar()
        relato = mesa.contar()
        if te_toca:
            c = mesa.coste(0)
            fin = tr("Te toca. En el bote hay {b}.").format(b=mesa.bote()) + " " + (tr("Para seguir, {n}.").format(n=c) if c > 0 else tr("Puedes pasar."))
        else:
            fin = tr("Tienes {f} fichas.").format(f=mesa.yo()["fichas"])
        m.i = 0
        m.refrescar(False)
        app.decir(" ".join(x for x in (antes, relato, fin) if x), True)

    def jugada(que, hasta=0):
        def f():
            if mesa.fase == "espera" or mesa.turno != 0:
                return
            mesa.accion(0, que, hasta)
            mesa.turno = mesa.siguiente(0)
            _seguir()
        return f

    def ops():
        yo = mesa.yo()
        o = []
        if mesa.fase == "espera":
            o.append(Opcion(tr("Repartir otra mano") if mesa.manos else tr("Repartir la primera mano"), jugar_mano,
                            ayuda=tr("Dos cartas para cada uno, boca abajo, y cinco que irán saliendo en la mesa. Gana la mejor jugada de cinco, o quien siga cuando los demás se retiren.")))
            o.append(Opcion(lambda: tr("Tus fichas: {f}. Has comprado {e}").format(f=mesa.yo()["fichas"], e=est["entrada"]), ayuda=tr("Al levantarte, las fichas vuelven a ser euros.")))
            o.append(Opcion(lambda: mesa.jugadores_txt(), ayuda=tr("Quién hay en la mesa, sus fichas y su carácter.")))
            if yo["fichas"] < entrada:
                o.append(Opcion(tr("Comprar {n} fichas más").format(n=entrada), recomprar, ayuda=tr("Pagas la entrada otra vez.")))
            o.append(Opcion(tr("Levantarte de la mesa"), levantarse, ayuda=tr("Cambias tus fichas por euros y te vas.")))
            return o
        c = mesa.coste(0)
        if c <= 0:
            o.append(Opcion(tr("Pasar"), jugada("pasar"), ayuda=tr("No apuestas más, y sigues en la mano.")))
        elif c >= yo["fichas"]:
            o.append(Opcion(tr("Igualar con todo lo que te queda: {n}").format(n=yo["fichas"]), jugada("todo"), ayuda=tr("No te llega para igualar entero: juegas por lo que tienes.")))
        else:
            o.append(Opcion(tr("Igualar: {n} fichas").format(n=c), jugada("igualar"), ayuda=tr("Pones lo mismo que la apuesta más alta y sigues.")))
        minima = mesa.apuesta_max + mesa.subida_min
        if yo["fichas"] + yo["apuesta"] > minima:
            o.append(Opcion(tr("Subir a {n}").format(n=minima), jugada("subir", minima), ayuda=tr("La subida más pequeña. Los demás tendrán que igualarla.")))
            grande = mesa.apuesta_max + max(mesa.subida_min, mesa.bote())
            if grande > minima and yo["fichas"] + yo["apuesta"] > grande:
                o.append(Opcion(tr("Subir a {n}, lo que hay en el bote").format(n=grande), jugada("subir", grande), ayuda=tr("Una subida fuerte: asusta a quien no lleva nada, o hace que paguen caro.")))
        if yo["fichas"] > max(0, c):
            o.append(Opcion(tr("Ir con todo: {n} fichas").format(n=yo["fichas"] + yo["apuesta"]), jugada("todo"), ayuda=tr("Apuestas todas tus fichas.")))
        if c > 0:
            o.append(Opcion(tr("Retirarte"), jugada("retirarse"), ayuda=tr("Tiras tus cartas: pierdes lo que hayas puesto en esta mano.")))
        o.append(Opcion(lambda: tr("Tus cartas: {c}").format(c=cartas_txt(mesa.yo()["mano"])) + (". " + tr("Ahora llevas {v}").format(v=jugada_txt(valor(mesa.yo()["mano"] + mesa.mesa_cartas))) if mesa.mesa_cartas else ""),
                        ayuda=tr("Tus dos cartas y la jugada que haces con las de la mesa.")))
        o.append(Opcion(lambda: tr("La mesa: {c}").format(c=cartas_txt(mesa.mesa_cartas)), ayuda=tr("Las cartas comunes. Primero salen tres, el flop; luego una, el turn; y la última, el river.")))
        o.append(Opcion(lambda: tr("El bote: {b}. La apuesta más alta: {a}. Tus fichas: {f}").format(b=mesa.bote(), a=mesa.apuesta_max, f=mesa.yo()["fichas"]), ayuda=tr("Lo que hay en juego en esta mano.")))
        o.append(Opcion(lambda: mesa.jugadores_txt(), ayuda=tr("Cómo va cada uno. Su carácter dice cómo juega: el farolero sube con cualquier cosa y el prudente solo con buenas cartas.")))
        return o
    m = Menu(app, lambda: tr("{n}. Tienes {f} fichas").format(n=mesa_d["nombre"], f=mesa.yo()["fichas"]), ops, escapable=False,
             intro=tr("Te sientas con {f} fichas. {j}").format(f=entrada, j=mesa.jugadores_txt()))
    est["menu"] = m
    app.abrir(m)
    return m, mesa

