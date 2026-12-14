"""Tragaperras distintas en cada sitio, cada una con su forma de jugar (1.8.6, issue 135).

Antes había una sola máquina, la misma en el casino que en el rincón del bar. Ahora cada sitio tiene las suyas, según su
clase (bar, taberna, casino, salón recreativo...) o el sitio exacto, y cada máquina juega a su manera:

- clásica: tres rodillos; tres iguales pagan según el símbolo y dos iguales, lo que diga la máquina.
- retener: la de frutas de los bares; si la tirada no paga, puedes retener los rodillos que quieras y volver a tirar una vez
  gratis los demás.
- líneas: cinco rodillos y tres filas; eliges cuántas líneas juegas; tres o más iguales seguidos desde la izquierda pagan, y
  tres estrellas en cualquier sitio dan giros gratis.
- rueda: una rueda de la fortuna con sus casillas; gira, va frenando con su carraca y se para en un premio o en nada.
- escalera: tras un premio, puedes doblarlo a alto o bajo con una carta, y seguir subiendo, o cobrar.
- bote: tres rodillos con un bote que crece con cada apuesta de todos los que juegan; tres coronas se lo llevan entero.
- historia: tres rodillos con su tema y un relato por capítulos, con premios al acabar cada uno (tragaperras_historia.py).

Cada máquina dice sus reglas con F1 en su opción. Opción «Las tragaperras» (Opciones, La calle): variadas, lo de serie, o
la de siempre en todas partes. Las máquinas, sus símbolos, premios, apuestas y sitios están en los datos (evolucion.json,
sección maquinas_tragaperras, y los números en tragaperras) y en el editor. El bote de cada máquina se guarda en j.negocios_mas.botes.
"""
import random

from . import azar_comun, contenido
from . import tragaperras_historia as TH
from .i18n import tr
from .ajustes import Ajustes
from .menus import Menu, Opcion
from .formato import euros

AJ = Ajustes("tragaperras", {"bote_inicial": 2000, "bote_pct": 5, "giros_gratis": 5, "doblar_max": 5}, {}, cero=("bote_pct", "giros_gratis", "doblar_max"))

_CLASICA = {"id": "clasica", "nombre": tr("La tragaperras de siempre"), "modo": "clasica", "apuestas": [5, 25, 100], "dobles": 2,
            "desc": tr("Tres rodillos. Tres símbolos iguales multiplican la apuesta, más cuanto mejor es el símbolo, y dos iguales la doblan."),
            "simbolos": [{"id": "cereza", "nombre": tr("cereza"), "peso": 30, "paga": 5}, {"id": "limon", "nombre": tr("limón"), "peso": 26, "paga": 8},
                         {"id": "campana", "nombre": tr("campana"), "peso": 20, "paga": 15}, {"id": "herradura", "nombre": tr("herradura"), "peso": 14, "paga": 30},
                         {"id": "siete", "nombre": tr("siete"), "peso": 10, "paga": 100}], "sitios": ["casino"]}

MAQUINAS_SERIE = [
    _CLASICA,
    {"id": "frutas_bar", "nombre": tr("La máquina de frutas"), "modo": "retener", "apuestas": [1, 2, 5], "dobles": 2, "sitios": ["bar", "taberna", "comida"],
     "desc": tr("La del rincón del bar. Tres rodillos de frutas; si la tirada no paga, retienes los rodillos que quieras y vuelves a tirar los demás, una vez y gratis."),
     "simbolos": [{"id": "cereza", "nombre": tr("cereza"), "peso": 32, "paga": 4}, {"id": "pera", "nombre": tr("pera"), "peso": 26, "paga": 6},
                  {"id": "sandia", "nombre": tr("sandía"), "peso": 20, "paga": 10}, {"id": "uva", "nombre": tr("uva"), "peso": 14, "paga": 20},
                  {"id": "bar", "nombre": tr("barra"), "peso": 8, "paga": 50}]},
    {"id": "cinco_rodillos", "nombre": tr("Tesoros del Puerto, de cinco rodillos"), "modo": "lineas", "apuestas": [1, 2, 5], "lineas": [1, 5, 10], "sitios": ["casino", "recreativo"],
     "desc": tr("Cinco rodillos y tres filas. Eliges cuántas líneas juegas y cuánto por línea. Tres o más iguales seguidos desde la izquierda pagan; tres estrellas en cualquier sitio dan giros gratis."),
     "simbolos": [{"id": "ancla", "nombre": tr("ancla"), "peso": 30, "paga": 2}, {"id": "concha", "nombre": tr("concha"), "peso": 26, "paga": 3},
                  {"id": "brujula", "nombre": tr("brújula"), "peso": 18, "paga": 6}, {"id": "cofre", "nombre": tr("cofre"), "peso": 12, "paga": 15},
                  {"id": "faro", "nombre": tr("faro"), "peso": 8, "paga": 40}, {"id": "estrella", "nombre": tr("estrella"), "peso": 6, "paga": 0, "dispersa": True}]},
    {"id": "rueda", "nombre": tr("La rueda de la fortuna"), "modo": "rueda", "apuestas": [10, 50, 200], "sitios": ["casino", "recreativo", "feria"],
     "desc": tr("Una rueda grande con sus casillas. Gira, va frenando y se para en una: nada, recuperar la apuesta o multiplicarla."),
     "simbolos": [{"id": "nada", "nombre": tr("nada"), "peso": 40, "paga": 0}, {"id": "x1", "nombre": tr("recuperas la apuesta"), "peso": 25, "paga": 1},
                  {"id": "x2", "nombre": tr("el doble"), "peso": 18, "paga": 2}, {"id": "x5", "nombre": tr("cinco veces"), "peso": 10, "paga": 5},
                  {"id": "x20", "nombre": tr("veinte veces"), "peso": 5, "paga": 20}, {"id": "x50", "nombre": tr("cincuenta veces"), "peso": 2, "paga": 50}]},
    {"id": "escalera", "nombre": tr("La escalera"), "modo": "escalera", "apuestas": [2, 10, 25], "dobles": 2, "sitios": ["recreativo", "bar"],
     "desc": tr("Tres rodillos, y tras un premio puedes doblarlo: sale una carta y dices si la siguiente es más alta o más baja. Aciertas, se dobla; fallas, lo pierdes. O cobras cuando quieras."),
     "simbolos": [{"id": "trebol", "nombre": tr("trébol"), "peso": 30, "paga": 4}, {"id": "dado", "nombre": tr("dado"), "peso": 26, "paga": 6},
                  {"id": "diamante", "nombre": tr("diamante"), "peso": 20, "paga": 12}, {"id": "corona", "nombre": tr("corona"), "peso": 14, "paga": 25},
                  {"id": "rayo", "nombre": tr("rayo"), "peso": 10, "paga": 60}]},
    {"id": "bote", "nombre": tr("El Gran Bote"), "modo": "bote", "apuestas": [5, 20, 50], "dobles": 2, "sitios": ["casino"],
     "desc": tr("Tres rodillos con un bote que crece con cada apuesta de todos los que juegan. Tres coronas se llevan el bote entero."),
     "simbolos": [{"id": "cereza", "nombre": tr("cereza"), "peso": 34, "paga": 4}, {"id": "campana", "nombre": tr("campana"), "peso": 26, "paga": 10},
                  {"id": "lingote", "nombre": tr("lingote"), "peso": 20, "paga": 25}, {"id": "diamante", "nombre": tr("diamante"), "peso": 14, "paga": 60},
                  {"id": "corona", "nombre": tr("corona"), "peso": 6, "paga": 0, "bote": True}]},
]
_DATOS = {"maquinas": [dict(m) for m in MAQUINAS_SERIE]}
MODOS = ("clasica", "retener", "lineas", "rueda", "escalera", "bote", "historia")


def _enteros(v, serie):
    """Una lista de números escrita a mano en el editor (textos): los que se entienden, o los de serie."""
    out = []
    for x in v if isinstance(v, list) else []:
        try:
            n = int(float(str(x).strip()))
        except (TypeError, ValueError):
            continue
        if n > 0:
            out.append(n)
    return out or list(serie)


def configurar(d):
    v = [dict(m) for m in d.get("maquinas_tragaperras", []) if isinstance(m, dict) and m.get("id") and m.get("modo") in MODOS and m.get("simbolos")]
    for m in v:
        m["apuestas"] = _enteros(m.get("apuestas"), [5])
        m["lineas"] = _enteros(m.get("lineas"), [1])
    _DATOS["maquinas"] = v or [dict(m) for m in MAQUINAS_SERIE]


def maquinas():
    return _DATOS["maquinas"]


def maquina(mid):
    return next((m for m in maquinas() if m["id"] == mid), None)


def _clase(l):
    """Las clases de sitio que puede tener un lugar: su tipo y sus marcas (casino, recreativo, feria...)."""
    if l is None:
        return set()
    clases = {getattr(l, "tipo", "")}
    for k in ("casino", "recreativo", "feria", "discoteca"):
        if l.get(k) if hasattr(l, "get") else False:
            clases.add(k)
    if l.get("especial") if hasattr(l, "get") else None:
        clases.add(l.get("especial"))
    return clases


def en_sitio(p, l):
    """Las máquinas de un sitio: con la opción en «la de siempre», solo la clásica."""
    try:
        if p.cfg["tragaperras"] == "clasica":
            return [maquina("clasica") or _CLASICA]
    except (KeyError, TypeError):
        pass
    clases = _clase(l)
    ident = getattr(l, "id", None)
    out = [m for m in maquinas() if (ident in (m.get("sitios") or []) or clases & set(m.get("sitios") or [])) and (m["modo"] != "historia" or TH.activa(p))]
    return out or [maquina("clasica") or _CLASICA]


def _tirar(m, rng=random):
    sims = m["simbolos"]
    return rng.choices(sims, weights=[max(0, s.get("peso", 1)) for s in sims])[0]


def _nombres(r):
    return ", ".join(s["nombre"] for s in r)


def _paga_tres(m, r, apuesta):
    """Lo que paga una tirada de tres rodillos: (euros, frase)."""
    if r[0]["id"] == r[1]["id"] == r[2]["id"]:
        g = apuesta * int(r[0].get("paga", 0))
        return g, (tr("¡Premio! Tres de {s}: {euros}.").format(s=r[0]["nombre"], euros=euros(g)) if g else "")
    if r[0]["id"] == r[1]["id"] or r[1]["id"] == r[2]["id"] or r[0]["id"] == r[2]["id"]:
        g = apuesta * int(m.get("dobles", 0))
        return g, (tr("Pareja: {euros}.").format(euros=euros(g)) if g else "")
    return 0, ""


class Jugada:
    """Una sesión en una máquina: la apuesta elegida y, según el modo, lo que queda pendiente (retener, doblar, giros)."""

    def __init__(self, p, m, rng=None):
        self.p = p
        self.m = m
        self.rng = rng or random
        self.apuesta = int((m.get("apuestas") or [5])[0])
        self.lineas = int((m.get("lineas") or [1])[0])
        self.ultima = []                 # la última tirada
        self.retenidos = set()           # retener: los rodillos que se quedan
        self.puede_retener = False
        self.premio = 0                  # escalera: lo que llevas para doblar o cobrar
        self.carta = 0
        self.gratis = 0                  # líneas: giros gratis que quedan
        self.az = None                   # en un servidor que lleva el azar: [sid, número de tirada, decisiones] (azar_comun.py)
        self.de_gratis = False
        self.cofres = None               # historia: el premio de un capítulo, por elegir
        self.mult_gratis = 1             # historia: lo que multiplican los giros gratis de un capítulo

    def son(self, nombre, vol=0.6):
        self.p.son(nombre, cat="interfaz", vol=vol)

    # ------------------------------------------------------------------ tirar
    def tirar(self):
        """Una tirada pagada (o gratis, si hay giros gratis). Devuelve la frase."""
        p, m = self.p, self.m
        if self.cofres:
            return tr("Antes elige tu premio del capítulo.")
        coste = self.apuesta * (self.lineas if m["modo"] == "lineas" else 1)
        if self.gratis > 0:
            self.gratis -= 1
            coste = 0
        elif not p.pagar(coste):
            return ""
        self._semilla(coste)
        if m["modo"] == "bote":
            b = self._botes()
            b[m["id"]] = float(b.get(m["id"], AJ.entero("bote_inicial"))) + coste * AJ("bote_pct") / 100.0
        self.son("rueda_fortuna" if m["modo"] == "rueda" else "tragaperras_giro")
        texto = getattr(self, "_t_" + m["modo"])()
        return texto + " " + tr("Tienes {euros}.").format(euros=euros(p.j.dinero))

    def _semilla(self, coste):
        """En un servidor que lleva el azar, la tirada sale de su semilla y de su número: así él la puede repetir."""
        sis = getattr(getattr(self.p, "sis", None), "contenido", None)
        s = sis.azar_tirada(self.m["id"]) if sis is not None and getattr(self.p, "en_servidor", False) else None
        self.az, self.de_gratis = None, coste == 0
        if s is not None:
            self.az = [s[0], s[2], None]
            self.rng = azar_comun.Generador(s[1], s[2])
        if sis is not None and coste and self.m["modo"] == "bote":
            sis.apuesta_bote(self.m["id"], coste)

    def _ganar(self, g):
        sis = getattr(self.p, "sis", None)                       # la mesa con la que el servidor repite las tiradas no tiene subsistemas
        if g > 0 and self.az is None and sis is not None:
            g = int(round(g * sis.marli.suerte()))               # Los Caminos Abiertos de Marli, sin conexión (marli.py)
        if g > 0:
            mas = {"m": self.m["id"], "a": self.apuesta, "l": self.lineas, "gratis": int(self.de_gratis)}
            if self.az is not None:
                mas["az"] = list(self.az)
            contenido.ingreso(self.p, "tragaperras", g, **mas)       # en un servidor, el premio se comprueba antes de reconocerlo
            self.p.dar_dinero(g)
            self.son("tragaperras_premio", vol=0.7)

    def _t_clasica(self):
        r = [_tirar(self.m, self.rng) for _ in range(3)]
        self.ultima = r
        g, t = _paga_tres(self.m, r, self.apuesta)
        self._ganar(g)
        return _nombres(r) + ". " + (t or tr("Nada."))

    def _t_retener(self):
        r = [_tirar(self.m, self.rng) for _ in range(3)]
        self.ultima, self.retenidos = r, set()
        g, t = _paga_tres(self.m, r, self.apuesta)
        self._ganar(g)
        self.puede_retener = not g
        return _nombres(r) + ". " + (t or tr("Nada. Puedes retener rodillos y volver a tirar los demás gratis."))

    def retener(self, i):
        if not self.puede_retener:
            return tr("Ahora no se puede retener: primero tira.")
        self.retenidos ^= {i}
        return (tr("Retienes el rodillo {n}: {s}.") if i in self.retenidos else tr("Sueltas el rodillo {n}.")).format(n=i + 1, s=self.ultima[i]["nombre"])

    def volver_a_tirar(self):
        if not self.puede_retener:
            return tr("Ahora no hay nada que volver a tirar.")
        self.puede_retener = False
        if self.az is not None:
            self.az[2] = sorted(self.retenidos)
        r = [self.ultima[i] if i in self.retenidos else _tirar(self.m, self.rng) for i in range(3)]
        self.ultima = r
        self.son("tragaperras_giro", vol=0.5)
        g, t = _paga_tres(self.m, r, self.apuesta)
        self._ganar(g)
        return _nombres(r) + ". " + (t or tr("Nada.")) + " " + tr("Tienes {euros}.").format(euros=euros(self.p.j.dinero))

    def _t_lineas(self):
        filas = [[_tirar(self.m, self.rng) for _ in range(5)] for _ in range(3)]
        self.ultima = filas
        dibujos = azar_comun.DIBUJOS
        total, con_premio = 0, 0
        for d in dibujos[:self.lineas]:
            simbolos = [filas[d[c]][c] for c in range(5)]
            primero = simbolos[0]
            if primero.get("dispersa"):
                continue
            n = 1
            while n < 5 and simbolos[n]["id"] == primero["id"]:
                n += 1
            if n >= 3:
                g = self.apuesta * int(primero.get("paga", 0)) * (n - 2)
                total += g
                con_premio += 1
        estrellas = sum(1 for f in filas for s in f if s.get("dispersa"))
        texto = tr("En el centro: {s}.").format(s=_nombres(filas[1]))
        if total:
            self._ganar(total)
            texto += " " + tr("Premio en {n} líneas: {euros}.").format(n=con_premio, euros=euros(total))
        else:
            texto += " " + tr("Ninguna línea paga.")
        if estrellas >= 3 and AJ.entero("giros_gratis"):
            self.gratis += AJ.entero("giros_gratis")
            self.son("tragaperras_bote", vol=0.6)
            texto += " " + tr("¡{n} estrellas! Tienes {g} giros gratis.").format(n=estrellas, g=self.gratis)
        elif self.gratis:
            texto += " " + tr("Te quedan {g} giros gratis.").format(g=self.gratis)
        return texto

    def _t_historia(self):
        return TH.tirada(self)

    def _t_rueda(self):
        s = _tirar(self.m, self.rng)
        self.ultima = [s]
        g = self.apuesta * int(s.get("paga", 0))
        self._ganar(g)
        return tr("La rueda frena y se para en: {s}.").format(s=s["nombre"]) + (" " + tr("Te llevas {euros}.").format(euros=euros(g)) if g else "")

    def _t_escalera(self):
        r = [_tirar(self.m, self.rng) for _ in range(3)]
        self.ultima = r
        g, t = _paga_tres(self.m, r, self.apuesta)
        if g:
            self.premio = g
            self.carta = self.rng.randint(2, 13)
            self.son("tragaperras_premio", vol=0.6)
            return _nombres(r) + ". " + t + " " + tr("Puedes cobrarlo o doblarlo: la carta es un {c}. ¿La siguiente, más alta o más baja?").format(c=self.carta)
        self.premio = 0
        return _nombres(r) + ". " + tr("Nada.")

    def doblar(self, alto):
        if not self.premio:
            return tr("No tienes nada que doblar.")
        nueva = self.rng.randint(1, 14)
        while nueva == self.carta:
            nueva = self.rng.randint(1, 14)
        self.son("mesa_carta", vol=0.6)
        if self.az is not None:
            self.az[2] = (self.az[2] or []) + [bool(alto)]
        acierto = nueva > self.carta if alto else nueva < self.carta
        if acierto:
            self.premio *= 2
            self.carta = nueva
            if self.premio >= self.apuesta * int(self.m.get("dobles", 2)) * 2 ** AJ.entero("doblar_max"):
                return tr("Sale un {n}: ¡aciertas! Llegas a lo más alto de la escalera.").format(n=nueva) + " " + self.cobrar()
            return tr("Sale un {n}: ¡aciertas! Llevas {euros}. La carta es un {n}: ¿más alta o más baja?").format(n=nueva, euros=euros(self.premio))
        self.premio = 0
        return tr("Sale un {n}: fallas y lo pierdes todo.").format(n=nueva)

    def cobrar(self):
        if not self.premio:
            return tr("No tienes nada que cobrar.")
        g, self.premio = self.premio, 0
        self._ganar(g)
        return tr("Cobras {euros}. Tienes {total}.").format(euros=euros(g), total=euros(self.p.j.dinero))

    def _botes(self):
        return self.p.j.negocios_mas.botes

    def bote(self):
        sis = getattr(getattr(self.p, "sis", None), "contenido", None)
        if sis is not None and self.m["id"] in sis.botes and contenido.comun(self.p, "tragaperras"):
            return int(sis.botes[self.m["id"]])                  # el bote de todos, que lleva el servidor
        return int(self._botes().get(self.m["id"], AJ.entero("bote_inicial")))

    def _t_bote(self):
        r = [_tirar(self.m, self.rng) for _ in range(3)]
        self.ultima = r
        if all(s.get("bote") for s in r):
            g = self.bote()
            self._botes()[self.m["id"]] = AJ.entero("bote_inicial")
            contenido.ingreso(self.p, "tragaperras", g, m=self.m["id"], a=self.apuesta, l=self.lineas, gratis=int(self.de_gratis), **({"az": list(self.az)} if self.az else {}))
            self.p.dar_dinero(g)
            self.son("tragaperras_bote", vol=0.8)
            return _nombres(r) + ". " + tr("¡¡EL GRAN BOTE!! Te llevas {euros}.").format(euros=euros(g))
        g, t = _paga_tres(self.m, [s if not s.get("bote") else dict(s, paga=0) for s in r], self.apuesta)
        self._ganar(g)
        return _nombres(r) + ". " + (t or tr("Nada.")) + " " + tr("El bote va por {euros}.").format(euros=euros(self.bote()))


def menu_maquina(p, m, rng=None):
    app = p.app
    j = Jugada(p, m, rng)

    def decir(f):
        def g():
            t = f()
            if t:
                app.decir(t, True)
            menu.refrescar(False)
        return g

    def cambiar_apuesta():
        ap = list(m.get("apuestas") or [5])
        j.apuesta = ap[(ap.index(j.apuesta) + 1) % len(ap)] if j.apuesta in ap else ap[0]
        app.decir(tr("Apuestas {euros}.").format(euros=euros(j.apuesta)), True)
        menu.refrescar(False)

    def cambiar_lineas():
        ls = list(m.get("lineas") or [1])
        j.lineas = ls[(ls.index(j.lineas) + 1) % len(ls)] if j.lineas in ls else ls[0]
        app.decir(tr("Juegas {n} líneas: {euros} por tirada.").format(n=j.lineas, euros=euros(j.apuesta * j.lineas)), True)
        menu.refrescar(False)

    def ops():
        lista = [Opcion(lambda: (tr("Tirar gratis: quedan {g}").format(g=j.gratis) if j.gratis else tr("Tirar por {euros}").format(
                     euros=euros(j.apuesta * (j.lineas if m["modo"] == "lineas" else 1)))), decir(j.tirar), callado=True, ayuda=m.get("desc") or None),
                 Opcion(lambda: tr("Apuesta: {euros}").format(euros=euros(j.apuesta)), cambiar_apuesta, callado=True,
                        ayuda=tr("Intro cambia entre las apuestas de esta máquina."))]
        if m["modo"] == "lineas":
            lista.append(Opcion(lambda: tr("Líneas: {n}").format(n=j.lineas), cambiar_lineas, callado=True,
                                ayuda=tr("Cuantas más líneas, más formas de ganar, y más cuesta cada tirada: la apuesta por cada línea.")))
        if m["modo"] == "retener":
            for i in range(3):
                lista.append(Opcion(lambda i=i: (tr("Rodillo {n}: {s}").format(n=i + 1, s=j.ultima[i]["nombre"]) + (tr(", retenido") if i in j.retenidos else "")) if j.ultima else tr("Rodillo {n}").format(n=i + 1),
                                    decir(lambda i=i: j.retener(i)), callado=True, ayuda=tr("Tras una tirada sin premio, Intro retiene o suelta este rodillo.")))
            lista.append(Opcion(tr("Volver a tirar los que no retienes, gratis"), decir(j.volver_a_tirar), callado=True,
                                ayuda=tr("Una vez tras cada tirada sin premio.")))
        if m["modo"] == "escalera":
            lista += [Opcion(tr("Doblar: más alta"), decir(lambda: j.doblar(True)), callado=True, ayuda=tr("Si la siguiente carta es más alta, se dobla el premio; si no, lo pierdes.")),
                      Opcion(tr("Doblar: más baja"), decir(lambda: j.doblar(False)), callado=True, ayuda=tr("Si la siguiente carta es más baja, se dobla el premio; si no, lo pierdes.")),
                      Opcion(lambda: tr("Cobrar: {euros}").format(euros=euros(j.premio)), decir(j.cobrar), callado=True, ayuda=tr("Te llevas lo que llevas."))]
        if m["modo"] == "historia":
            lista[1:1] = TH.opciones(j, decir)
        if m["modo"] == "bote":
            lista.append(Opcion(lambda: tr("El bote: {euros}").format(euros=euros(j.bote())), ayuda=tr("Crece con cada apuesta. Tres coronas se lo llevan entero.")))
        lista.append(Opcion(tr("Las reglas"), lambda: app.decir(m.get("desc", ""), True), ayuda=tr("Cómo se juega en esta máquina.")))
        lista.append(Opcion(tr("Dejar la máquina"), lambda: app.cerrar(menu), ayuda=tr("Vuelves al sitio. Lo que has ganado ya está en tu dinero.")))
        return lista
    menu = Menu(app, lambda: tr("{nombre}. Tienes {euros}").format(nombre=m["nombre"], euros=euros(p.j.dinero)), ops,
                intro=(TH.intro(p, m) if m["modo"] == "historia" else m.get("desc")) or None)
    app.abrir(menu)
    return j


def abrir(p, l=None, rng=None):
    """Las tragaperras del sitio: si hay una, esa; si hay varias, se elige."""
    l = l if l is not None else getattr(p, "_local", None)
    ms = en_sitio(p, l)
    if len(ms) == 1:
        return menu_maquina(p, ms[0], rng)
    app = p.app
    m = Menu(app, tr("Las máquinas"), [Opcion(x["nombre"], (lambda x=x: menu_maquina(p, x, rng)), ayuda=x.get("desc") or None) for x in ms] + [Opcion(tr("Volver"), lambda: app.cerrar(m))],
             intro=tr("Al moverte, cada máquina dice cómo se juega en F1"))
    app.abrir(m)
    return None


def opcion(p, si_no=None, lista_p=None):
    """La opción, para Opciones, La calle."""
    return lista_p("tragaperras", tr("Las tragaperras"), {"variadas": tr("variadas"), "clasica": tr("la de siempre en todas partes")},
                   tr("Con variadas, que es lo de serie, cada sitio tiene sus máquinas y cada una se juega a su manera: la de frutas de los bares deja retener "
                      "rodillos, la de cinco rodillos juega por líneas con giros gratis, la rueda de la fortuna gira y frena, la escalera deja doblar el premio "
                      "a alto o bajo y el Gran Bote crece con cada apuesta. Con la de siempre, una sola máquina de tres rodillos en todas partes, como antes."))
