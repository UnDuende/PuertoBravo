"""Los minijuegos del tiempo libre que se juegan de oído (versión 1.8.0).

Todos comparten la puntería por tono (Mira y el barrido de la fuerza): un tono corto suena del lado hacia el que tienes
que girar, más agudo cuanto más cerca estás, y cuando estás bien suena un toque doble, centrado. La fuerza (o la altura
del dardo) es un barrido: un tono que sube y baja solo, y pulsas Intro cuando suena el toque doble. Lo usan el billar,
los dardos, los bolos, el golf y la caza.

Las teclas de dentro son las de las demás pantallas del juego, así que con el mando ya tienen su botón (mando.PANTALLA):
las flechas, Intro, Escape, Tabulador, la N, la D y F1. Están en la ayuda (ayuda.TECLAS_OCIO) y F1 las dice dentro.
Los números, las frases y el contenido salen de ocio.py, que los lee de los datos.
"""
from . import azar_comun, contenido
from .i18n import tr
import math
import random

import pygame

from . import caza_mayor
from . import ocio
from .ocio import AJ

INTRO = (pygame.K_RETURN, pygame.K_KP_ENTER)


def _lim(x, a=-1.0, b=1.0):
    return max(a, min(b, x))


def _metros(d):
    """Los metros dichos: con un decimal si son menos de diez, como en el green."""
    return str(round(d, 1)).replace(".0", "").replace(".", ",") if d < 10 else str(int(round(d)))


class JuegoSonoro:
    """Lo común: la cola de lo que va pasando, la mira, el barrido de la fuerza, las teclas comunes y el final."""
    pausa_mundo = True
    juego = ""

    def __init__(self, app, p, ctx, rng=None):
        self.app = app
        self.p = p
        self.ctx = ctx
        self.rival = ctx.get("rival") or {"tipo": "solo"}
        self.rng = rng or random.Random()
        self.cola = []
        self.mira = None
        self.barrido = None
        self.t_ping = 0.0
        self.reloj = 0.0
        self.acabado = False
        self.dicho_mira = False

    # ------------------------------------------------------------------ utilidades
    def decir(self, t, interrumpir=True):
        self.app.decir(t, interrumpir)

    def son(self, nombre, **kw):
        return self.app.son(nombre, **kw)

    def despues(self, seg, fn):
        self.cola.append([float(seg), fn])

    @property
    def ocupado(self):
        return bool(self.cola) or self.acabado

    def solo(self):
        return self.rival.get("tipo") == "solo"

    def nombre_rival(self):
        return self.rival.get("nombre") or tr("tu rival")

    def _habil(self):
        try:
            return 1.0 + 0.03 * self.p.nivel("punteria")
        except Exception:
            return 1.0

    # ------------------------------------------------------------------ puntería por tono
    def apuntar(self, objetivo, tol, al_fijar, explicar=True):
        """Empieza a apuntar: las flechas izquierda y derecha mueven la mira e Intro la fija. al_fijar(error)."""
        tol = tol * self._habil()
        paso = min(AJ("punteria_paso"), tol * 1.8)                # así siempre hay una posición buena
        x = objetivo
        while abs(x - objetivo) < 0.25:
            x = self.rng.uniform(-0.9, 0.9)
        self.mira = {"x": x, "obj": objetivo, "tol": tol, "paso": paso, "fn": al_fijar}
        self.barrido = None
        self.t_ping = 0.15
        if explicar and not self.dicho_mira:
            self.dicho_mira = True
            return tr(" Apunta con las flechas izquierda y derecha: el tono suena del lado hacia el que tienes que girar, más agudo cuanto más cerca, y da un toque doble cuando estás bien. Intro fija la puntería.")
        return ""

    def medir_fuerza(self, objetivo, tol, al_fijar):
        """El barrido: un tono que sube y baja solo; Intro lo para. al_fijar(error, valor)."""
        self.barrido = {"v": 0.0, "dir": 1, "obj": _lim(objetivo, 0.05, 0.98), "tol": tol * self._habil(), "fn": al_fijar, "dentro": False}
        self.mira = None
        self.t_ping = 0.0

    def _ping_mira(self):
        m = self.mira
        err = m["x"] - m["obj"]
        if abs(err) <= m["tol"]:
            self.son("punteria_centro", vol=0.7)
        else:
            self.son("punteria_tono", pan=_lim(-err * 2.5), tono=0.7 + 0.8 * max(0.0, 1.0 - abs(err)), vol=0.6)

    def _paso_barrido(self, dt):
        b = self.barrido
        b["v"] += b["dir"] * AJ("barrido_velocidad") * dt
        if b["v"] >= 1.0:
            b["v"], b["dir"] = 1.0, -1
        elif b["v"] <= 0.0:
            b["v"], b["dir"] = 0.0, 1
        dentro = abs(b["v"] - b["obj"]) <= b["tol"]
        if dentro and not b["dentro"]:
            self.son("punteria_centro", vol=0.8)
        b["dentro"] = dentro
        self.t_ping -= dt
        if self.t_ping <= 0:
            self.t_ping = 0.09
            if not dentro:
                self.son("punteria_tono", tono=0.55 + b["v"] * 1.1, vol=0.35)

    # ------------------------------------------------------------------ bucle
    def al_entrar(self):
        self.decir(self.intro())

    def intro(self):
        return ""

    def actualizar(self, dt):
        self.reloj += dt
        for e in list(self.cola):
            e[0] -= dt
            if e[0] <= 0 and e in self.cola:
                self.cola.remove(e)
                e[1]()
                if self.acabado:
                    return
        if self.acabado:
            return
        if self.mira is not None:
            self.t_ping -= dt
            if self.t_ping <= 0:
                self.t_ping = AJ("punteria_ping")
                self._ping_mira()
        elif self.barrido is not None:
            self._paso_barrido(dt)
        self.paso(dt)

    def paso(self, dt):
        pass

    def tecla(self, ev):
        k = ev.key
        if self.acabado:
            return
        if k == pygame.K_ESCAPE:
            self.abandonar()
            return
        if k == pygame.K_F1:
            self.decir(self.ayuda())
            return
        if k == pygame.K_TAB:
            self.decir(self.marcador())
            return
        if k == pygame.K_n:
            self.decir(self.situacion())
            return
        if self.cola and self.bloquea_cola():
            return
        if self.mira is not None:
            if k in (pygame.K_LEFT, pygame.K_RIGHT):
                m = self.mira
                nx = m["x"] + (m["paso"] if k == pygame.K_RIGHT else -m["paso"])
                if -1.0 <= nx <= 1.0:
                    m["x"] = nx
                    self._ping_mira()
                    self.t_ping = AJ("punteria_ping")
                else:
                    self.son("menu_borde")
                return
            if k in INTRO:
                m = self.mira
                self.mira = None
                m["fn"](m["x"] - m["obj"])
                return
        if self.barrido is not None and k in INTRO:
            b = self.barrido
            self.barrido = None
            b["fn"](b["v"] - b["obj"], b["v"])
            return
        self.tecla_juego(k)

    def bloquea_cola(self):
        return True

    def tecla_juego(self, k):
        pass

    # ------------------------------------------------------------------ textos
    def ayuda(self):
        from . import ayuda as A
        lineas = A.TECLAS_OCIO.get(self.juego, []) + A.TECLAS_OCIO.get("comunes", [])
        mando = getattr(self.app, "mando", None)
        if mando is not None:                                    # con mando, cada tecla dicha con su botón (1.8.4)
            return mando.lineas_teclas(lineas, getattr(self, "botones_mando", None) or __import__("juego.mando", fromlist=["x"]).PANTALLA)
        return ". ".join(f"{tecla}: {que}" for tecla, que in lineas) + "."

    def marcador(self):
        return ""

    def situacion(self):
        return self.marcador()

    # ------------------------------------------------------------------ final
    def abandonar(self):
        self.acabar("abandona", 0, tr("Lo dejas a medias."))

    def acabar(self, resultado, puntos=0.0, texto=""):
        if self.acabado:
            return
        self.acabado = True
        self.cola = []
        self.mira = self.barrido = None
        self.app.cerrar(self)
        ocio.terminar(self.p, self.ctx, resultado, puntos, texto)

    def resultado_contra(self, mio, suyo, mayor=True):
        if self.solo():
            return "solo"
        if mio == suyo:
            return "empate"
        return "gana" if (mio > suyo) == mayor else "pierde"


# ======================================================================== billar
class Billar(JuegoSonoro):
    """Bola ocho: tus siete lisas y luego la negra. Mientras metes, sigues tirando; al fallar, tira tu rival."""
    juego = "billar"

    def __init__(self, app, p, ctx, rng=None):
        super().__init__(app, p, ctx, rng)
        n = max(1, AJ.entero("billar_bolas"))
        self.mias = [self._bola(i + 1) for i in range(n)]
        self.suyas = n
        self.negra = None
        self.sel = 0
        self.bola = None
        self.err_dir = 0.0
        self.bonus_rival = 0.0
        self.turno = "yo"

    def _bola(self, numero):
        r = self.rng
        return {"n": numero, "obj": r.uniform(-0.7, 0.7), "fuerza": r.uniform(0.3, 0.85), "dif": r.uniform(0.05, 0.7),
                "tronera": r.choice(AJ.lista("troneras") or [tr("una tronera")])}

    def objetivos(self):
        if not self.mias:
            if self.negra is None:
                self.negra = self._bola(8)
            return [self.negra]
        return self.mias

    def _bola_txt(self, b):
        dif = tr("tiro fácil") if b["dif"] < 0.25 else tr("tiro difícil") if b["dif"] > 0.5 else tr("tiro normal")
        quien = tr("La negra") if b["n"] == 8 else tr("La {n}").format(n=b["n"])
        return tr("{quien}, hacia {t}: {d}").format(quien=quien, t=b["tronera"], d=dif)

    def intro(self):
        return (tr("Billar, bola ocho, contra {r}. Tú llevas las lisas, del uno al siete, y {r} las rayadas. Mete las tuyas y después la negra; mientras metes, sigues. "
                   "Flechas arriba y abajo eligen bola, Intro empieza a apuntar. F1 dice las teclas. ").format(r=self.nombre_rival()) + self._turno_txt())

    def _turno_txt(self):
        obj = self.objetivos()
        self.sel = min(self.sel, len(obj) - 1)
        return tr("Te toca. Te quedan {n}. ").format(n=len(self.mias)) + self._bola_txt(obj[self.sel]) + "."

    def tecla_juego(self, k):
        if self.turno != "yo":
            return
        obj = self.objetivos()
        if k in (pygame.K_UP, pygame.K_DOWN):
            self.sel = (self.sel + (1 if k == pygame.K_DOWN else -1)) % len(obj)
            self.son("menu_mover")
            self.decir(self._bola_txt(obj[self.sel]) + ".")
        elif k in INTRO:
            self.bola = obj[self.sel]
            t = self.apuntar(self.bola["obj"], AJ("punteria_tolerancia"), self._fijar_dir)
            self.decir(tr("Apuntas a la {n}.").format(n=self.bola["n"]) + t)

    def _fijar_dir(self, err):
        self.err_dir = err
        self.son("menu_ok", vol=0.5)
        self.medir_fuerza(self.bola["fuerza"], AJ("barrido_tolerancia"), self._golpe)
        self.decir(tr("Ahora la fuerza: el tono sube y baja; pulsa Intro cuando suene el toque doble."))

    def _golpe(self, err_f, v):
        b = self.bola
        q = 0.6 * ocio.calidad(self.err_dir, AJ("punteria_tolerancia") * self._habil()) + 0.4 * ocio.calidad(err_f, AJ("barrido_tolerancia") * self._habil())
        exito = self.rng.random() < _lim(q * 1.05 - b["dif"] * 0.35 + 0.1, 0.03, 0.97)
        falta = not exito and err_f > 0.3 and self.rng.random() < 0.4
        self.son("billar_tacada", vol=0.5 + 0.5 * v)

        def resolver():
            if exito:
                self.son("billar_tronera", pan=_lim(b["obj"]))
                if b["n"] == 8:
                    self.acabar(self.resultado_contra(1, 0), 1, tr("¡Metes la negra! Ganas la partida."))
                    return
                self.mias.remove(b)
                self.sel = 0
                self.decir(tr("¡Dentro la {n}! ").format(n=b["n"]) + (tr("Ya solo te queda la negra. ") if not self.mias else "") + self._turno_txt())
            elif falta:
                self.son("error", vol=0.5)
                self.bonus_rival = 0.15
                self.decir(tr("Le pegas demasiado fuerte y se cuela la blanca: falta. {r} tira con bola en mano.").format(r=self.nombre_rival()))
                self._turno_rival()
            else:
                self.decir(tr("Fallas: la {n} toca la banda y se queda fuera. Tira {r}.").format(n=b["n"], r=self.nombre_rival()))
                self._turno_rival()
        self.despues(0.7, resolver)

    def _turno_rival(self):
        self.turno = "rival"
        t = 1.2
        tiros = []                                               # (cuándo, si la mete, si era la negra, cuántas le quedan después)
        for _ in range(12):
            negra = self.suyas == 0
            q = ocio.calidad_rival(self.rival, self.rng) + self.bonus_rival
            mete = self.rng.random() < _lim(q - 0.12, 0.05, 0.9)
            if mete and not negra:
                self.suyas -= 1
            tiros.append((t, mete, negra, self.suyas))
            if not mete or negra:
                break
            t += 1.6
        self.bonus_rival = 0.0
        for t0, mete, negra, quedan in tiros:
            def tiro(mete=mete, negra=negra, quedan=quedan):
                self.son("billar_tacada", vol=0.6, pan=0.3)
                if not mete:
                    self.despues(0.6, self._vuelve_a_ti)
                    return
                self.despues(0.5, lambda: self.son("billar_tronera", pan=0.4))
                if negra:
                    self.despues(0.6, lambda: self.acabar(self.resultado_contra(0, 1), 0, tr("{r} mete la negra y gana la partida.").format(r=self.nombre_rival())))
                    return
                self.decir(tr("{r} mete una. Le quedan {n}.").format(r=self.nombre_rival(), n=quedan) if quedan else tr("{r} mete la última: ahora va a por la negra.").format(r=self.nombre_rival()), False)
            self.despues(t0, tiro)

    def _vuelve_a_ti(self):
        self.turno = "yo"
        self.decir(tr("{r} falla. ").format(r=self.nombre_rival()) + self._turno_txt())

    def marcador(self):
        return tr("Te quedan {n} bolas; a {r}, {m}.").format(n=len(self.mias), r=self.nombre_rival(), m=self.suyas) + (" " + tr("Te toca a ti.") if self.turno == "yo" else "")

    def situacion(self):
        obj = self.objetivos()
        return self._bola_txt(obj[min(self.sel, len(obj) - 1)]) + ". " + self.marcador()


# ======================================================================== dardos
class Dardos(JuegoSonoro):
    juego = "dardos"

    def __init__(self, app, p, ctx, rng=None):
        super().__init__(app, p, ctx, rng)
        self.zonas = ocio.lista(p, "zonas_dardos") or [{"id": "diana", "nombre": tr("la diana"), "puntos": 50, "tolerancia": 0.05}]
        self.zona = 0
        self.ronda = 1
        self.dardo = 1
        self.total = 0
        self.total_rival = 0
        self.esta_ronda = []
        self.err_dir = 0.0
        self.tirando = False

    def _tol(self, z):
        return max(0.02, float(z.get("tolerancia", 0.08)))

    def _zona_txt(self):
        z = self.zonas[self.zona]
        return tr("Tiras a {n}: {p} puntos").format(n=z["nombre"], p=z.get("puntos", 0))

    def intro(self):
        return (tr("Dardos contra {r}: {n} rondas de {d} dardos; gana quien sume más. ").format(r=self.nombre_rival(), n=AJ.entero("dardos_rondas"), d=AJ.entero("dardos_por_ronda"))
                if not self.solo() else tr("Dardos, solo: {n} rondas de {d} dardos, a por tu récord. ").format(n=AJ.entero("dardos_rondas"), d=AJ.entero("dardos_por_ronda"))) + \
            tr("Flechas arriba y abajo eligen a qué zona tiras; cuanto más vale, más pequeña es. Intro empieza a apuntar. ") + self._zona_txt() + "."

    def tecla_juego(self, k):
        if self.tirando:
            return
        if k in (pygame.K_UP, pygame.K_DOWN):
            self.zona = (self.zona + (1 if k == pygame.K_DOWN else -1)) % len(self.zonas)
            self.son("menu_mover")
            self.decir(self._zona_txt() + ".")
        elif k in INTRO:
            self.tirando = True
            z = self.zonas[self.zona]
            t = self.apuntar(self.rng.uniform(-0.4, 0.4), self._tol(z), self._fijar_dir)
            self.decir(tr("Dardo {d} de la ronda {r}.").format(d=self.dardo, r=self.ronda) + t)

    def _fijar_dir(self, err):
        self.err_dir = err
        z = self.zonas[self.zona]
        self.medir_fuerza(self.rng.uniform(0.35, 0.75), max(AJ("barrido_tolerancia") * 0.6, self._tol(z) * 1.4), self._tirar)
        self.decir(tr("La altura: Intro cuando suene el toque doble."))

    def puntos_de(self, z, e):
        """Puntos de un dardo según lo lejos que cae (e: veces la tolerancia de la zona) y su frase."""
        pts = int(z.get("puntos", 0))
        if e <= 1:
            return pts, tr("¡En {n}! {p} puntos.").format(n=z["nombre"], p=pts)
        if e <= 2.2:
            return pts // 2, tr("Casi: {p} puntos.").format(p=pts // 2)
        if e <= 5:
            n = self.rng.randint(1, 20)
            return n, tr("Cae en el {n}.").format(n=n)
        return 0, tr("Fuera de la diana.")

    def _tirar(self, err_h, v):
        z = self.zonas[self.zona]
        tol_d = self._tol(z) * self._habil()
        tol_h = max(AJ("barrido_tolerancia") * 0.6, self._tol(z) * 1.4) * self._habil()
        e = max(abs(self.err_dir) / tol_d, abs(err_h) / tol_h)
        pts, frase = self.puntos_de(z, e)
        self.son("dardo", pan=_lim(self.err_dir * 2))
        self.total += pts
        self.esta_ronda.append(pts)

        def despues():
            self.tirando = False
            if self.dardo < AJ.entero("dardos_por_ronda"):
                self.dardo += 1
                self.decir(frase + " " + tr("Dardo {d}.").format(d=self.dardo) + " " + self._zona_txt() + ".")
                return
            txt = frase + " " + tr("Esta ronda, {p} puntos. Llevas {t}.").format(p=sum(self.esta_ronda), t=self.total)
            self.esta_ronda = []
            self.dardo = 1
            if not self.solo():
                self._ronda_rival(txt)
            else:
                self._siguiente_ronda(txt)
        self.despues(0.5, despues)

    def _ronda_rival(self, antes):
        r = self.rival
        ag = int(r.get("agresividad", 50))
        z = next((x for x in self.zonas if x["id"] == ("triple" if ag > 65 else "veinte" if ag < 30 else "diana")), self.zonas[0])
        pts = []
        for _ in range(AJ.entero("dardos_por_ronda")):
            q = ocio.calidad_rival(r, self.rng)
            pts.append(self.puntos_de(z, (1.0 - q) * 5.0)[0])
        self.total_rival += sum(pts)
        self.decir(antes)
        self.tirando = True
        for k in range(len(pts)):
            self.despues(1.6 + k * 0.8, lambda k=k: self.son("dardo", pan=0.4, vol=0.7))

        def fin():
            self.tirando = False
            self._siguiente_ronda(tr("{r} tira: {v}. Suma {s}. Vais {t} a {u}.").format(r=self.nombre_rival(), v=", ".join(str(x) for x in pts), s=sum(pts), t=self.total, u=self.total_rival))
        self.despues(1.6 + len(pts) * 0.8, fin)

    def _siguiente_ronda(self, antes):
        if self.ronda >= AJ.entero("dardos_rondas"):
            res = self.resultado_contra(self.total, self.total_rival)
            fin = tr("Fin de la partida: {t} puntos.").format(t=self.total) if self.solo() else tr("Fin de la partida: tú {t}, {r} {u}.").format(t=self.total, r=self.nombre_rival(), u=self.total_rival)
            self.acabar(res, self.total, antes + " " + fin)
            return
        self.ronda += 1
        self.decir(antes + " " + tr("Ronda {r}.").format(r=self.ronda) + " " + self._zona_txt() + ".")

    def marcador(self):
        t = tr("Ronda {r} de {n}, dardo {d}. Llevas {t} puntos").format(r=self.ronda, n=AJ.entero("dardos_rondas"), d=self.dardo, t=self.total)
        return t + (tr("; {r}, {u}.").format(r=self.nombre_rival(), u=self.total_rival) if not self.solo() else ".")

    def situacion(self):
        return self._zona_txt() + ". " + self.marcador()


# ======================================================================== bolos
class Bolos(JuegoSonoro):
    juego = "bolos"

    def __init__(self, app, p, ctx, rng=None):
        super().__init__(app, p, ctx, rng)
        self.tirada = 1
        self.bola = 1
        self.en_pie = 10
        self.primera = 0
        self.total = 0
        self.total_rival = 0
        self.err_dir = 0.0
        self.obj = 0.0
        self.tirando = False

    def intro(self):
        n = AJ.entero("bolos_tiradas")
        return (tr("Bolos contra {r}: {n} tiradas de dos bolas. ").format(r=self.nombre_rival(), n=n) if not self.solo() else tr("Bolos, solo: {n} tiradas, a por tu récord. ").format(n=n)) + \
            tr("Un pleno suma {a} de más y un semipleno, {b}. Pulsa Intro para coger la bola y apuntar.").format(a=AJ.entero("bolos_pleno_extra"), b=AJ.entero("bolos_semipleno_extra"))

    def _lado_txt(self, x):
        return tr("a la izquierda") if x < -0.15 else tr("a la derecha") if x > 0.15 else tr("en el centro")

    def tecla_juego(self, k):
        if k in INTRO and not self.tirando:
            self.tirando = True
            self.obj = self.rng.uniform(-0.25, 0.25) if self.bola == 1 else self.rng.uniform(-0.6, 0.6)
            que = tr("Apuntas al centro de los bolos.") if self.bola == 1 else tr("Quedan {n} en pie, {l}.").format(n=self.en_pie, l=self._lado_txt(self.obj))
            self.decir(tr("Tirada {t}, bola {b}. ").format(t=self.tirada, b=self.bola) + que + self.apuntar(self.obj, AJ("punteria_tolerancia"), self._fijar_dir))

    def _fijar_dir(self, err):
        self.err_dir = err
        self.medir_fuerza(self.rng.uniform(0.6, 0.85), AJ("barrido_tolerancia"), self._tirar)
        self.decir(tr("La fuerza: Intro cuando suene el toque doble."))

    def derribo(self, q, en_pie, rng=None):
        rng = rng or self.rng
        if q >= 0.97:
            return en_pie if rng.random() < 0.85 or en_pie < 10 else en_pie - 1
        return int(_lim(round(en_pie * q ** 1.3 + rng.gauss(0, 0.8)), 0, en_pie - 1 if en_pie == 10 else en_pie))

    def _tirar(self, err_f, v):
        q = 0.65 * ocio.calidad(self.err_dir, AJ("punteria_tolerancia") * self._habil()) + 0.35 * ocio.calidad(err_f, AJ("barrido_tolerancia") * self._habil())
        n = self.derribo(q, self.en_pie)
        self.son("bolos_rodar", pan=_lim(self.err_dir * 1.5), vol=0.8)

        def caen():
            if n:
                self.son("bolos_pleno", vol=0.3 + 0.7 * n / 10.0)
            self._anotar(n)
        self.despues(1.4, caen)

    def _anotar(self, n):
        self.en_pie -= n
        if self.bola == 1:
            self.primera = n
            if self.en_pie == 0:
                pts = 10 + AJ.entero("bolos_pleno_extra")
                self._cerrar_tirada(pts, tr("¡Pleno! Los diez bolos. {p} puntos.").format(p=pts))
                return
            self.bola = 2
            self.tirando = False
            self.decir(tr("Derribas {n}. Quedan {q} en pie. Intro para la segunda bola.").format(n=n, q=self.en_pie) if n else tr("¡Al canal! No tiras ninguno. Intro para la segunda bola."))
            return
        total = self.primera + n
        pts = total + (AJ.entero("bolos_semipleno_extra") if total == 10 else 0)
        frase = tr("¡Semipleno! {p} puntos.").format(p=pts) if total == 10 else tr("Derribas {n}: {t} en esta tirada.").format(n=n, t=total)
        self._cerrar_tirada(pts, frase)

    def tirada_rival(self):
        q1 = ocio.calidad_rival(self.rival, self.rng)
        n1 = self.derribo(q1, 10)
        if n1 == 10:
            return 10 + AJ.entero("bolos_pleno_extra"), tr("pleno")
        n2 = self.derribo(ocio.calidad_rival(self.rival, self.rng), 10 - n1)
        return n1 + n2 + (AJ.entero("bolos_semipleno_extra") if n1 + n2 == 10 else 0), (tr("semipleno") if n1 + n2 == 10 else str(n1 + n2))

    def _cerrar_tirada(self, pts, frase):
        self.total += pts
        txt = frase + " " + tr("Llevas {t}.").format(t=self.total)
        if not self.solo():
            rp, que = self.tirada_rival()
            self.total_rival += rp
            self.despues(1.2, lambda: self.son("bolos_rodar", pan=0.3, vol=0.6))
            self.despues(2.6, lambda: self.son("bolos_pleno", vol=0.6, pan=0.3))
            self.decir(txt)

            def dicho():
                self._siguiente(tr("{r} tira: {q}, {p} puntos. Vais {t} a {u}.").format(r=self.nombre_rival(), q=que, p=rp, t=self.total, u=self.total_rival))
            self.despues(3.0, dicho)
            return
        self._siguiente(txt)

    def _siguiente(self, antes):
        if self.tirada >= AJ.entero("bolos_tiradas"):
            fin = tr("Fin de la partida: {t} puntos.").format(t=self.total) if self.solo() else tr("Fin de la partida: tú {t}, {r} {u}.").format(t=self.total, r=self.nombre_rival(), u=self.total_rival)
            self.acabar(self.resultado_contra(self.total, self.total_rival), self.total, antes + " " + fin)
            return
        self.tirada += 1
        self.bola = 1
        self.en_pie = 10
        self.tirando = False
        self.decir(antes + " " + tr("Tirada {t}: Intro para coger la bola.").format(t=self.tirada))

    def marcador(self):
        t = tr("Tirada {t} de {n}, bola {b}. Llevas {p} puntos").format(t=self.tirada, n=AJ.entero("bolos_tiradas"), b=self.bola, p=self.total)
        return t + (tr("; {r}, {u}.").format(r=self.nombre_rival(), u=self.total_rival) if not self.solo() else ".") + (" " + tr("Quedan {n} bolos en pie.").format(n=self.en_pie) if self.bola == 2 else "")


# ======================================================================== golf
class Golf(JuegoSonoro):
    juego = "golf"

    def __init__(self, app, p, ctx, rng=None):
        super().__init__(app, p, ctx, rng)
        hoyos = ocio.lista(p, "hoyos_golf") or [{"id": "h1", "nombre": tr("Hoyo 1"), "par": 4, "metros": 320}]
        self.hoyos = hoyos[:max(1, min(len(hoyos), int(ctx.get("hoyos", 3) or 3)))]
        palos = ocio.lista(p, "palos_golf") or [{"id": "putter", "nombre": "Putter", "metros": 25, "precision": 1.5, "green": True}]
        self.palos = sorted(palos, key=lambda x: -float(x.get("metros", 0)))
        self.k = -1
        self.golpes_total = 0
        self.par_total = 0
        self.rival_total = 0
        self.err_dir = 0.0
        self.tirando = False
        self._nuevo_hoyo()

    def _nuevo_hoyo(self):
        self.k += 1
        h = self.hoyos[self.k]
        self.hoyo = h
        self.dist = float(h.get("metros", 300))
        self.golpes = 0
        self.green = False
        self.rough = False
        kmh = self.rng.uniform(0, AJ("golf_viento_max")) * self.p.cl_viento()      # con levante, más viento (clima.py)
        a = self.rng.uniform(0, 2 * math.pi)
        self.viento = (kmh, kmh * math.sin(a), kmh * math.cos(a))      # fuerza, de lado (positivo: de la izquierda) y de cara (positivo)
        self.palo = self._palo_bueno()

    def _palo_bueno(self):
        if self.green:
            return next((k for k, x in enumerate(self.palos) if x.get("green")), len(self.palos) - 1)
        cand = [k for k, x in enumerate(self.palos) if not x.get("green") and float(x.get("metros", 0)) >= self.dist]
        return cand[-1] if cand else 0

    def _ideal(self):
        return -(self.viento[1] / max(1.0, AJ("golf_viento_max"))) * AJ("golf_viento_efecto")

    def viento_txt(self):
        kmh, lado, cara = self.viento
        if kmh < 3:
            return tr("Casi no hay viento.")
        de = tr("de la izquierda") if lado > 2 else tr("de la derecha") if lado < -2 else ""
        fr = tr("de cara") if cara > 2 else tr("de espaldas") if cara < -2 else ""
        t = tr("Viento de {k} kilómetros por hora, {d}.").format(k=int(kmh), d=" y ".join(x for x in (de, fr) if x) or tr("suave"))
        tol = AJ("punteria_tolerancia") * float(self.palos[self.palo].get("precision", 1))
        toques = int(round(abs(self._ideal()) / min(AJ("punteria_paso"), tol * self._habil() * 1.8)))
        if toques and not self.green:
            t += " " + tr("Para compensarlo, apunta unos {n} toques a la {l} de la bandera.").format(n=toques, l=tr("izquierda") if self._ideal() < 0 else tr("derecha"))
        return t

    def _hoyo_txt(self):
        h = self.hoyo
        return tr("{n}, par {p}, {m} metros. {d}").format(n=h["nombre"], p=h.get("par", 4), m=int(h.get("metros", 0)), d=h.get("desc", ""))

    def _palo_txt(self):
        x = self.palos[self.palo]
        return tr("{n}, hasta {m} metros").format(n=x["nombre"], m=int(x.get("metros", 0)))

    def intro(self):
        quien = tr("Juegas contra {r}. ").format(r=self.nombre_rival()) if not self.solo() else ""
        return (tr("Golf en {n} hoyos. ").format(n=len(self.hoyos)) + quien + tr("Flechas arriba y abajo eligen palo; Intro, apuntar hacia la bandera; la N dice el viento y la distancia. ")
                + self._hoyo_txt() + " " + self.viento_txt() + " " + tr("Llevas {p}.").format(p=self._palo_txt()))

    def tecla_juego(self, k):
        if self.tirando:
            return
        if k in (pygame.K_UP, pygame.K_DOWN):
            if self.green:
                self.decir(tr("En el green solo se usa el putter."))
                return
            cand = [i for i, x in enumerate(self.palos) if not x.get("green")]
            pos = cand.index(self.palo) if self.palo in cand else 0
            self.palo = cand[(pos + (1 if k == pygame.K_DOWN else -1)) % len(cand)]
            self.son("menu_mover")
            self.decir(self._palo_txt() + ".")
        elif k in INTRO:
            self.tirando = True
            x = self.palos[self.palo]
            t = self.apuntar(0.0 if self.green else self._ideal(), AJ("punteria_tolerancia") * float(x.get("precision", 1)), self._fijar_dir)
            self.decir(tr("{p}. Apunta a la bandera.").format(p=x["nombre"]) + t)

    def _fijar_dir(self, err):
        self.err_dir = err
        x = self.palos[self.palo]
        alcance = float(x.get("metros", 100)) * (0.8 if self.rough else 1.0)
        self.medir_fuerza(min(0.98, self.dist / max(1.0, alcance)), AJ("barrido_tolerancia") * float(x.get("precision", 1)), self._golpe)
        self.decir(tr("La fuerza: Intro cuando suene el toque doble. Faltan {m} metros.").format(m=_metros(self.dist)))

    def _golpe(self, err_f, v):
        x = self.palos[self.palo]
        alcance = float(x.get("metros", 100)) * (0.8 if self.rough else 1.0)
        recorre = alcance * v * self.rng.gauss(1.0, 0.03) * (1 - self.viento[2] * 0.004)
        lateral = self.err_dir * AJ("golf_desvio") * max(0.2, recorre / 100.0)
        nueva = math.hypot(self.dist - recorre, lateral)
        self.golpes += 1
        self.son("golf_golpe", vol=0.4 + 0.6 * v)
        frases = []
        if abs(lateral) > 3:
            frases.append(tr("La bola se va {l}, a {m} metros de la línea.").format(l=tr("a la derecha") if lateral > 0 else tr("a la izquierda"), m=int(abs(lateral))))
        else:
            frases.append(tr("Sale recta."))
        agua = False
        if not self.green and abs(lateral) > AJ("golf_calle") and self.hoyo.get("agua") and self.rng.random() * 100 < AJ("golf_agua_prob"):
            agua = True
            self.golpes += 1
            frases.append(tr("¡Al agua! Un golpe de castigo y repites desde donde estabas."))
            nueva = self.dist
        dentro = nueva <= AJ("golf_hoyo")
        tope = int(self.hoyo.get("par", 4)) + AJ.entero("golf_golpes_tope")

        def cae():
            if agua:
                self.son("salpicadura", vol=0.7)
            elif dentro:
                self.son("golf_hoyo")
            self.dist = nueva
            if dentro:
                self._fin_hoyo(" ".join(frases) + " " + tr("¡Dentro!"))
                return
            if self.golpes >= tope:
                self.golpes = tope
                self._fin_hoyo(" ".join(frases) + " " + tr("Ya van demasiados: recoges la bola."))
                return
            self.rough = not agua and abs(lateral) > AJ("golf_calle")
            antes_green = self.green
            self.green = self.dist <= AJ("golf_green")
            if self.green:
                frases.append(tr("Quedas en el green, a {m} metros del hoyo.").format(m=_metros(self.dist)))
            else:
                frases.append(tr("Faltan {m} metros{r}.").format(m=int(round(self.dist)), r=tr(", en el rough: con hierba alta pegas menos") if self.rough else ""))
            if self.green != antes_green or not self.green:
                self.palo = self._palo_bueno()
            frases.append(tr("Golpe {g}. Llevas {p}.").format(g=self.golpes + 1, p=self._palo_txt()))
            self.tirando = False
            self.decir(" ".join(frases))
        self.despues(1.2, cae)

    def golpes_rival(self, h):
        q = ocio.calidad_rival(self.rival, self.rng)
        return max(2, int(h.get("par", 4)) + int(round(self.rng.gauss((1 - q) * 2.6 - 0.8, 0.8))))

    def _fin_hoyo(self, antes):
        h = self.hoyo
        par = int(h.get("par", 4))
        self.golpes_total += self.golpes
        self.par_total += par
        dif = self.golpes - par
        nombre = {-3: tr("albatros"), -2: tr("eagle, dos bajo par"), -1: tr("birdie, uno bajo par"), 0: tr("el par"), 1: tr("bogey, uno sobre par"), 2: tr("doble bogey")}.get(dif, tr("{n} sobre par").format(n=dif) if dif > 0 else tr("{n} bajo par").format(n=-dif))
        txt = antes + " " + (tr("¡Hoyo en uno!") if self.golpes == 1 else tr("Hoyo en {g} golpes: {n}.").format(g=self.golpes, n=nombre))
        if not self.solo():
            rg = self.golpes_rival(h)
            self.rival_total += rg
            txt += " " + tr("{r} lo hace en {g}.").format(r=self.nombre_rival(), g=rg)
        if self.k + 1 >= len(self.hoyos):
            dif_t = self.golpes_total - self.par_total
            fin = tr("Fin de la vuelta: {g} golpes, {d}.").format(g=self.golpes_total, d=tr("al par") if dif_t == 0 else tr("{n} sobre par").format(n=dif_t) if dif_t > 0 else tr("{n} bajo par").format(n=-dif_t))
            if not self.solo():
                fin += " " + tr("{r}, {g}.").format(r=self.nombre_rival(), g=self.rival_total)
            self.acabar(self.resultado_contra(self.golpes_total, self.rival_total, mayor=False), self.golpes_total, txt + " " + fin)
            return
        self._nuevo_hoyo()
        self.tirando = False
        self.decir(txt + " " + self._hoyo_txt() + " " + self.viento_txt() + " " + tr("Llevas {p}.").format(p=self._palo_txt()))

    def marcador(self):
        t = tr("Hoyo {k} de {n}, golpe {g}. Llevas {t} golpes en la vuelta").format(k=self.k + 1, n=len(self.hoyos), g=self.golpes + 1, t=self.golpes_total)
        return t + (tr("; {r}, {u}.").format(r=self.nombre_rival(), u=self.rival_total) if not self.solo() else ".")

    def situacion(self):
        return (tr("Faltan {m} metros{g}.").format(m=int(round(self.dist)), g=tr(", en el green") if self.green else tr(", en el rough") if self.rough else "")
                + " " + self.viento_txt() + " " + tr("Llevas {p}.").format(p=self._palo_txt()))


# ======================================================================== tenis
class Tenis(JuegoSonoro):
    juego = "tenis"
    PUNTOS = ("nada", "quince", "treinta", "cuarenta")
    LADOS = {pygame.K_LEFT: -1, pygame.K_UP: 0, pygame.K_RIGHT: 1}

    def __init__(self, app, p, ctx, rng=None):
        super().__init__(app, p, ctx, rng)
        self.mis = self.sus = 0
        self.mis_j = self.sus_j = 0
        self.saca = "yo"
        self.fase = "saque"
        self.lado = 0
        self.t_bote = 0.0
        self.bola_id = 0
        self.rally = 0

    def bloquea_cola(self):
        return self.fase != "viene"

    def intro(self):
        return (tr("Tenis contra {r}, a {n} juegos. La pelota se oye venir: el golpe de {r}, el bote y entonces golpeas tú, con la flecha del lado por el que llega: "
                   "izquierda, de revés; derecha, de derecha; arriba, una volea por el centro. Ni antes del bote ni muy tarde. ").format(r=self.nombre_rival(), n=AJ.entero("tenis_juegos"))
                + self._saque_txt())

    def _saque_txt(self):
        return tr("Sacas tú: pulsa Intro.") if self.saca == "yo" else tr("Saca {r}: atento.").format(r=self.nombre_rival())

    def al_entrar(self):
        super().al_entrar()
        self._preparar_saque(primera=True)

    def _preparar_saque(self, primera=False):
        self.fase = "saque"
        self.rally = 0
        if self.saca == "rival":
            self.despues(2.5 if not primera else 6.0, self._saca_rival)

    def _saca_rival(self):
        if self.acabado:
            return
        self.fase = "viene"
        self._bola(saque=True)

    def _bola(self, saque=False):
        self.bola_id += 1
        mia = self.bola_id
        self.lado = self.rng.choice((-1, 0, 1))
        hab = float(self.rival.get("habilidad", 50))
        viaje = AJ("tenis_viaje") * (1.15 - hab * 0.003) * max(0.7, 1 - self.rally * 0.03) * (0.9 if saque else 1.0)
        self.son("tenis_golpe", pan=self.lado * 0.3, vol=0.45)
        self.t_bote = self.reloj + viaje
        self.fase = "viene"

        def bote():
            if self.bola_id == mia and not self.acabado:
                self.son("tenis_bote", pan=self.lado * 0.9, vol=0.8)

        def tarde():
            if self.bola_id == mia and self.fase == "viene" and not self.acabado:
                self._punto(False, tr("No llegas."))
        self.despues(viaje, bote)
        self.despues(viaje + AJ("tenis_ventana"), tarde)

    def tecla_juego(self, k):
        if self.fase == "saque" and self.saca == "yo" and k in INTRO:
            self.fase = "jugando"
            self.son("tenis_golpe", vol=0.9)
            hab = float(self.rival.get("habilidad", 50))
            if self.rng.random() < 0.08:
                self.despues(0.6, lambda: self._punto(True, tr("¡Saque directo!")))
            elif self.rng.random() < 0.55 + hab * 0.004:
                self.despues(0.9, self._bola)
            else:
                self.despues(0.9, lambda: self._punto(True, tr("{r} no devuelve el saque.").format(r=self.nombre_rival())))
            return
        if self.fase != "viene" or k not in self.LADOS:
            return
        d = self.reloj - self.t_bote
        self.bola_id += 1                                   # lo que quedaba de esta pelota ya no cuenta
        self.cola = []
        if d < -0.05:
            self._punto(False, tr("Te adelantas: golpeas antes del bote y la mandas fuera."))
            return
        if self.LADOS[k] != self.lado:
            self._punto(False, tr("Te pilla a contrapié: venía {l}.").format(l={-1: tr("por la izquierda"), 0: tr("por el centro"), 1: tr("por la derecha")}[self.lado]))
            return
        ventana = AJ("tenis_ventana")
        cal = max(0.0, 1.0 - abs(d - ventana * 0.35) / ventana)
        self.son("tenis_golpe", vol=0.6 + 0.4 * cal, pan=self.lado * 0.2)
        self.rally += 1
        self.fase = "jugando"
        hab = float(self.rival.get("habilidad", 50))
        devuelve = self.rng.random() < _lim(0.5 + hab * 0.004 - cal * 0.3 - self.rally * 0.02, 0.12, 0.92)
        if devuelve:
            self.despues(0.5, self._bola)
        else:
            self.despues(0.8, lambda: self._punto(True, tr("¡Buen golpe! {r} no llega.").format(r=self.nombre_rival()) if cal > 0.6 else tr("{r} la manda a la red.").format(r=self.nombre_rival())))

    def _marcador_juego(self):
        a, b = self.mis, self.sus
        if a >= 3 and b >= 3:
            if a == b:
                return tr("iguales")
            return tr("ventaja para ti") if a > b else tr("ventaja para {r}").format(r=self.nombre_rival())
        return tr("{a} a {b}").format(a=tr(self.PUNTOS[min(a, 3)]), b=tr(self.PUNTOS[min(b, 3)]))

    def _punto(self, mio, frase):
        if self.acabado:
            return
        self.fase = "punto"
        self.cola = []
        self.bola_id += 1
        if mio:
            self.mis += 1
        else:
            self.sus += 1
        self.son("diana_ok" if mio else "error", vol=0.5)
        a, b = self.mis, self.sus
        juego = (a >= 4 and a - b >= 2) or (b >= 4 and b - a >= 2)
        if not juego:
            self.decir(frase + " " + self._marcador_juego() + ". " + self._saque_txt())
            self._preparar_saque()
            return
        if a > b:
            self.mis_j += 1
        else:
            self.sus_j += 1
        self.mis = self.sus = 0
        n = AJ.entero("tenis_juegos")
        txt = frase + " " + (tr("Juego para ti.") if a > b else tr("Juego para {r}.").format(r=self.nombre_rival())) + " " + \
            tr("Juegos: tú {a}, {r} {b}.").format(a=self.mis_j, r=self.nombre_rival(), b=self.sus_j)
        if self.mis_j >= n or self.sus_j >= n:
            self.acabar(self.resultado_contra(self.mis_j, self.sus_j), self.mis_j, txt + " " + (tr("¡Ganas el partido!") if self.mis_j > self.sus_j else tr("Pierdes el partido.")))
            return
        self.saca = "rival" if self.saca == "yo" else "yo"
        self.decir(txt + " " + self._saque_txt())
        self._preparar_saque()

    def marcador(self):
        return tr("Juegos: tú {a}, {r} {b}. En este juego, {m}. {s}").format(a=self.mis_j, r=self.nombre_rival(), b=self.sus_j, m=self._marcador_juego(), s=self._saque_txt())


# ======================================================================== pulsos
class Pulsos(JuegoSonoro):
    juego = "pulsos"

    def __init__(self, app, p, ctx, rng=None):
        super().__init__(app, p, ctx, rng)
        self.pos = 0.0
        self.t_golpe = 0.0
        self.ultimo_golpe = -10.0
        self.cuenta = 3
        self.empezado = False
        self.aviso = 0

    def bloquea_cola(self):
        return False

    def intro(self):
        g = int(ocio.fuerza_gimnasio(self.p) * 100)
        return tr("Pulsos contra {r}. Agarráis las manos sobre la mesa. Al golpe del ritmo, pulsa Intro para empujar: a tiempo empujas fuerte, a destiempo pierdes fuerza. "
                  "El golpe suena más agudo cuanto más ganas. Lo que has entrenado en el gimnasio te ayuda: vas al {g} por ciento. Tres, dos, uno…").format(r=self.nombre_rival(), g=g)

    def al_entrar(self):
        from . import accesibilidad
        if not self.empezado and not int(self.ctx.get("apuesta", 0) or 0) and accesibilidad.resuelve_solo(self.p, "pulsos"):
            # sin apuesta, el pulso se resuelve solo con un resultado medio: ni ganas ni pierdes (1.8.3, nunca en las apuestas)
            self.acabar(self.resultado_contra(1, 1), 0, accesibilidad.frase_resuelto())
            return
        super().al_entrar()
        self.t_golpe = 4.0

    def _fuerza_rival(self):
        return float(self.rival.get("fuerza", self.rival.get("habilidad", 50))) / 100.0

    def paso(self, dt):
        if self.empezado:
            self.pos -= AJ("pulso_rival") * (0.6 + 0.8 * self._fuerza_rival()) * dt
        self.t_golpe -= dt
        if self.t_golpe <= 0:
            self.t_golpe += AJ("pulso_ritmo")
            self.empezado = True
            self.ultimo_golpe = self.reloj
            self.son("pulso_ritmo", tono=0.8 + 0.4 * (self.pos + 1) / 2.0, vol=0.8)
        self._comprobar()

    def _comprobar(self):
        if self.pos >= 1.0:
            self.son("pulso_mesa", pan=0.4)
            self.acabar(self.resultado_contra(1, 0), 1, tr("¡Le tumbas el brazo a {r} contra la mesa!").format(r=self.nombre_rival()))
        elif self.pos <= -1.0:
            self.son("pulso_mesa", pan=-0.4)
            self.acabar(self.resultado_contra(0, 1), 0, tr("{r} te tumba el brazo contra la mesa.").format(r=self.nombre_rival()))
        else:
            nivel = 1 if self.pos > 0.5 else -1 if self.pos < -0.5 else 0
            if nivel != self.aviso:
                self.aviso = nivel
                if nivel:
                    self.decir(tr("¡Le estás doblando el brazo!") if nivel > 0 else tr("¡Te está ganando! Aprieta."), False)

    def tecla_juego(self, k):
        if k not in INTRO or not self.empezado:
            return
        ritmo = AJ("pulso_ritmo")
        d = min(abs(self.reloj - self.ultimo_golpe), abs(self.ultimo_golpe + ritmo - self.reloj))
        from .accesibilidad import factor_tiempo
        ventana = min(ritmo * 0.45, AJ("pulso_ventana") * factor_tiempo(self.p))      # con el tiempo de más, más margen al golpe (1.8.3)
        if d <= ventana:
            extra = 1.0 + ocio.fuerza_gimnasio(self.p) * AJ("pulso_gimnasio") / 100.0
            self.pos += AJ("pulso_empuje") * extra * (1.0 - 0.5 * d / ventana)
        else:
            self.pos -= AJ("pulso_empuje") * 0.4
            self.son("error", vol=0.25)
        self._comprobar()

    def marcador(self):
        pct = int(round((self.pos + 1) * 50))
        return tr("Vas al {p} por ciento: con cien ganas, con cero pierdes.").format(p=pct)


# ======================================================================== carrera de caballos
class CarreraCaballos(JuegoSonoro):
    """La carrera, de oído. En un servidor que repite las carreras (ctx["carrera"]["sv"]), la apuesta se paga cuando el
    servidor la acepta y la carrera sale de la semilla que da entonces; hasta que llega, no salen."""
    juego = "caballos"
    ESPERA_MAX = 15.0                                            # segundos que se espera al servidor antes de dejarlo

    def __init__(self, app, p, ctx, rng=None):
        super().__init__(app, p, ctx, rng)
        self.servidor = bool(ctx["carrera"].get("sv"))
        self.hist, self.llegada = (None, None) if self.servidor else ocio.simular_caballos(ctx["carrera"], self.rng)
        self.espera = 0.0
        self.salir_ya = False
        self.k = -1
        self.t_paso = 0.0
        self.canal = None
        self.nombres = {x["id"]: x["nombre"] for x in ctx["carrera"]["corredores"]}

    def bloquea_cola(self):
        return False

    def _mio(self):
        return self.nombres.get(self.ctx["caballo"], "")

    def intro(self):
        cab = self._mio()
        donde = tr("Estás en la grada del hipódromo.") if self.ctx.get("directo") else \
            tr("En la sala de apuestas del casino la dan en las pantallas, con el locutor.") if self.ctx.get("pantallas") else tr("En la casa de apuestas ponen la radio de las carreras.")
        return donde + " " + tr("Has apostado {v} a {c}, a {t}. Intro dice cómo van; Escape deja de oírla y te dicen el resultado.").format(
            v=ocio.euros(self.ctx["apuesta"]), c=cab, t=tr("ganador") if self.ctx["tipo"] == "ganador" else tr("colocado"))

    def al_entrar(self):
        super().al_entrar()
        if not self.ctx.get("directo") and not self.ctx.get("pantallas"):
            self.son("radio_cambio", vol=0.6)
        self.despues(5.0, self._salida)

    def _salida(self):
        if self.hist is None:                                    # el servidor aún no ha aceptado la apuesta: salen al llegar
            self.salir_ya = True
            return
        self.son("hipodromo_salida")
        self.canal = self.son("caballos_galope", bucle=True, vol=0.75 if self.ctx.get("directo") else 0.35)
        self.k = 0
        self.t_paso = 0.0

    def _top(self, orden):
        n = [self.nombres[i] for i in orden[:3]] + ["", "", ""]
        return {"a": n[0], "b": n[1], "c": n[2]}

    def _puesto_mio(self, orden):
        return orden.index(self.ctx["caballo"]) + 1

    def _esperar_servidor(self, dt):
        est = self.p.sis.contenido.caballo_estado()
        if est.get("estado") == "ok":
            if not self.p.pagar(self.ctx["apuesta"]):
                return self._cancelar("")
            self.ctx = dict(self.ctx, bid=est["bid"])
            self.hist, self.llegada = azar_comun.caballos_correr(self.ctx["carrera"]["corredores"], azar_comun.Generador(est["semilla"], 0), ocio.PASOS_CABALLOS)
            if self.salir_ya:
                self._salida()
        elif est.get("estado") == "no":
            self._cancelar(est.get("motivo") or tr("La casa de apuestas no acepta la apuesta."))
        else:
            self.espera += dt
            if self.espera > self.ESPERA_MAX:
                self._cancelar(tr("La casa de apuestas no contesta. No se ha hecho la apuesta ni has pagado nada."))

    def _cancelar(self, texto):
        """La apuesta no se ha hecho: sin cobrar ni contar la partida."""
        self.acabado = True
        self.cola = []
        self.app.cerrar(self)
        if texto:
            self.app.son("error")
            self.p.decir(texto, True)

    def paso(self, dt):
        if self.hist is None:
            if not self.acabado:
                self._esperar_servidor(dt)
            return
        if self.k < 0:
            return
        total = len(self.hist)
        self.t_paso += dt
        cada = AJ("caballos_duracion") / total
        while self.t_paso >= cada and self.k < total - 1:
            self.t_paso -= cada
            self.k += 1
            orden = self.hist[self.k]
            if self.k == 2:
                self.decir(AJ.frase("frases_caballos_salida", **self._top(orden)), False)
            elif self.k == total // 2:
                self.decir(AJ.frase("frases_caballos_medio", **self._top(orden)) + " " + self._tuyo(orden), False)
            elif self.k == int(total * 0.8):
                self.decir(AJ.frase("frases_caballos_final", **self._top(orden)) + " " + self._tuyo(orden), False)
        if self.k >= total - 1:
            self._meta()

    def _tuyo(self, orden):
        return tr("{c}, el tuyo, va {p}.").format(c=self._mio(), p=_ordinal(self._puesto_mio(orden)))

    def _meta(self):
        if self.acabado:
            return
        if self.canal is not None:
            try:
                self.canal.parar()
            except Exception:
                pass
            self.canal = None
        premio, puesto = ocio.cobrar_caballos(self.p, self.ctx, self.llegada)
        txt = AJ.frase("frases_caballos_meta", **self._top(self.llegada)) + " " + tr("{c} llega {p}.").format(c=self._mio(), p=_ordinal(puesto))
        if premio:
            mas = {"ap": self.ctx["bid"]} if self.ctx.get("bid") is not None else {}
            contenido.ingreso(self.p, "caballos", premio, **mas)  # en un servidor con el azar encendido, se justifica; si las repite, la repite
            self.p.dar_dinero(premio)
            txt += " " + tr("¡Cobras {v}!").format(v=ocio.euros(premio))
        else:
            txt += " " + tr("Pierdes la apuesta.")
        ctx = dict(self.ctx, apuesta=0)
        self.ctx = ctx
        self.acabar("gana" if premio else "pierde", premio, txt)

    def tecla_juego(self, k):
        if k in INTRO:
            self.decir(self.marcador())

    def marcador(self):
        if self.hist is None:
            return tr("La casa de apuestas aún no ha confirmado tu apuesta.")
        if self.k < 0:
            return tr("Aún no han salido.")
        orden = self.hist[self.k]
        return tr("Van {a}, {b} y {c}.").format(**self._top(orden)) + " " + self._tuyo(orden)

    def abandonar(self):
        if self.hist is None:
            return self._cancelar(tr("Te vas antes de que acepten la apuesta: no la has hecho."))
        self._meta()

    def cerrado(self):
        if self.canal is not None:
            try:
                self.canal.parar()
            except Exception:
                pass
            self.canal = None


def _ordinal(n):
    return {1: tr("primero"), 2: tr("segundo"), 3: tr("tercero"), 4: tr("cuarto"), 5: tr("quinto"), 6: tr("sexto"), 7: tr("séptimo"), 8: tr("octavo")}.get(n, tr("el {n}").format(n=n))


# ======================================================================== caza
class Caza(JuegoSonoro):
    juego = "caza"

    def __init__(self, app, p, ctx, rng=None):
        super().__init__(app, p, ctx, rng)
        self.tiempo = float(ctx.get("segundos") or AJ("caza_segundos"))
        self.rumbo = 0.0
        self.animales = []
        self.t_nuevo = self.rng.uniform(2.0, 4.0)
        self.agachado = False
        self.cartuchos = int(ctx.get("cartuchos", 0))
        self.t_reclamo = -99.0
        self.ultimo = None
        self.t_ultimo = -99.0
        self.cazadas = []
        self.avisos = []
        self.jefe = ocio.presa_de(p, ctx["jefe"]) if ctx.get("jefe") else None      # el rececho de un animal jefe: solo sale él
        self.presas = [self.jefe] if self.jefe else ocio.presas_normales(p)
        self.ventaja = ctx.get("ventaja")                        # la pieza que has rastreado: la primera que sale, y más cerca
        self.ventaja_factor = float(ctx.get("ventaja_factor", 1.0))

    def bloquea_cola(self):
        return False

    def intro(self):
        if self.jefe:
            return (tr("Empieza el rececho. Ten paciencia: un animal así se oye poco y se va al menor ruido. Flechas izquierda y derecha para girarte, flecha arriba para "
                       "acercarte despacio, flecha abajo para agacharte e Intro para disparar. Escape vuelve a la caseta. Tienes {c}.").format(c=self._cartuchos_txt()))
        pr = ocio.presa_de(self.p, self.ventaja) if self.ventaja else None
        if pr:
            return ocio.segun_genero(pr, tr("Entras en el coto por donde dejaste el rastro del {n}: debe de andar cerca. Tienes {c}."),
                                     tr("Entras en el coto por donde dejaste el rastro de la {n}: debe de andar cerca. Tienes {c}.")).format(n=pr["nombre"], c=self._cartuchos_txt())
        return (tr("Entras en el coto. {t} Escucha: los animales se oyen de donde están, más fuerte cuanto más cerca, y apagados si están a tu espalda. "
                   "Flechas izquierda y derecha para girarte; cuando miras hacia lo último que has oído, suena el toque doble. Flecha arriba para acercarte despacio, "
                   "flecha abajo para agacharte, la D para el reclamo e Intro para disparar. Escape vuelve al coto. Tienes {c}.").format(t=ocio.temporada_txt(self.p), c=self._cartuchos_txt()))

    def _cartuchos_txt(self):
        n = self._quedan()
        return tr("{n} disparos").format(n=n) if n != 1 else tr("un disparo")

    def _quedan(self):
        if self.ctx.get("alquilada"):
            return self.cartuchos
        a = self.p.j.armas.get(self.ctx["arma"]) or {}
        return int(a.get("cargador", 0)) + int(a.get("reserva", 0))

    def _gastar(self):
        if self.ctx.get("alquilada"):
            self.cartuchos -= 1
            return
        a = self.p.j.armas.get(self.ctx["arma"])
        if a is None:
            return
        if a.get("cargador", 0) > 0:
            a["cargador"] -= 1
        elif a.get("reserva", 0) > 0:
            a["reserva"] -= 1

    def _rel(self, a):
        return (a["ang"] - self.rumbo + 180) % 360 - 180

    def _nuevo(self):
        if not self.presas:
            return
        reclamo = self.reloj - self.t_reclamo < AJ("caza_reclamo_espera")
        pr = next((x for x in self.presas if x["id"] == self.ventaja), None) if self.ventaja else None
        cerca = self.ventaja_factor if pr else 1.0
        self.ventaja = None
        if pr is None:
            pesos = [max(0.01, float(x.get("prob", 10))) * (2.5 if reclamo and x.get("responde_reclamo") else 1.0) for x in self.presas]
            pr = self.rng.choices(self.presas, weights=pesos)[0]
        base = float(pr.get("distancia", 50))
        self.animales.append({"presa": pr, "ang": self.rumbo + self.rng.uniform(-150, 150), "dist": self.rng.uniform(base * 1.2, base * 2.2) * cerca,
                              "t_son": self.rng.uniform(0.4, 1.5), "vida": self.rng.uniform(25, 45)})

    def _sonar(self, a):
        rel = self._rel(a)
        detras = abs(rel) > 90
        vol = _lim(1.0 - a["dist"] / 160.0, 0.15, 1.0) * (0.6 if detras else 1.0)
        self.son(a["presa"].get("sonido") or "caza_crujido", pan=_lim(math.sin(math.radians(rel))), vol=vol, tono=0.85 if detras else 1.0)
        self.ultimo = a
        self.t_ultimo = self.reloj

    def paso(self, dt):
        self.tiempo -= dt
        if self.tiempo <= 0:
            self._fin(tr("Cae la tarde y se acaba la jornada."))
            return
        self.t_nuevo -= dt
        if self.t_nuevo <= 0:
            self.t_nuevo = AJ("caza_cada") * self.rng.uniform(0.6, 1.4)
            if len(self.animales) < (1 if self.jefe else 2) and not (self.jefe and self.cazadas):
                self._nuevo()
        reclamo = self.reloj - self.t_reclamo < AJ("caza_reclamo_espera")
        for a in list(self.animales):
            a["vida"] -= dt
            if a["vida"] <= 0:
                self.animales.remove(a)
                if self.ultimo is a:
                    self.ultimo = None
                continue
            a["ang"] += self.rng.gauss(0, 3) * dt
            a["dist"] = max(8.0, a["dist"] + self.rng.gauss(0, 1.5) * dt - (4.0 * dt if reclamo and a["presa"].get("responde_reclamo") else 0))
            a["t_son"] -= dt
            if a["t_son"] <= 0:
                a["t_son"] = self.rng.uniform(0.8, 1.8) if reclamo and a["presa"].get("responde_reclamo") else self.rng.uniform(1.4, 3.2)
                self._sonar(a)
        # la mira por tono hacia lo último que has oído
        if self.ultimo is not None and self.ultimo in self.animales and self.reloj - self.t_ultimo < 8:
            self.t_ping -= dt
            if self.t_ping <= 0:
                self.t_ping = AJ("punteria_ping") * 1.6
                self._ping()

    def _tol(self):
        return 8.0 * self._habil()

    def _ping(self):
        rel = self._rel(self.ultimo)
        if abs(rel) <= self._tol():
            self.son("punteria_centro", vol=0.45)
        else:
            self.son("punteria_tono", pan=_lim(rel / 60.0), tono=0.7 + 0.8 * (1 - min(1.0, abs(rel) / 180.0)), vol=0.3)

    def tecla_juego(self, k):
        if k in (pygame.K_LEFT, pygame.K_RIGHT):
            self.rumbo = (self.rumbo + (AJ("caza_giro") if k == pygame.K_RIGHT else -AJ("caza_giro"))) % 360
            self.son("paso_hierba0", vol=0.25)
            if self.ultimo is not None and self.ultimo in self.animales:
                self._ping()
        elif k == pygame.K_UP:
            a = self.ultimo if self.ultimo in self.animales else None
            self.son("paso_hierba1", vol=0.35 if not self.agachado else 0.2)
            if a is None:
                self.decir(tr("Avanzas despacio entre los matorrales."), True)
                return
            a["dist"] = max(8.0, a["dist"] - AJ("caza_acercarse"))
            oido = float(a["presa"].get("oido", 50)) / 100.0
            if self.rng.random() < oido * (0.2 if self.agachado else 0.45):
                embiste = self.p.sis.caza_mayor.embestir(a["presa"], False, self.rng) if a["dist"] <= caza_mayor.AJ("embestida_cerca") else ""
                self._huye(a, embiste or ocio.segun_genero(a["presa"], tr("Te ha oído: el {n} sale corriendo."), tr("Te ha oído: la {n} sale corriendo.")).format(n=a["presa"]["nombre"]),
                           sonido=not embiste)
            else:
                self.decir(tr("Te acercas sin hacer ruido. Está a unos {m} metros.").format(m=int(a["dist"])), True)
        elif k == pygame.K_DOWN:
            self.agachado = not self.agachado
            self.son("agacharse" if self.agachado else "levantarse", vol=0.6)
            self.decir(tr("Te agachas: haces menos ruido al acercarte.") if self.agachado else tr("Te levantas."), True)
        elif k == pygame.K_d:
            self.t_reclamo = self.reloj
            self.son("caza_reclamo")
            self.decir(tr("Usas el reclamo. Si hay algo que responda, se acercará."), False)
        elif k in INTRO:
            self._disparar()

    def _huye(self, a, frase, sonido=True):
        if a in self.animales:
            self.animales.remove(a)
        if self.ultimo is a:
            self.ultimo = None
        if sonido:
            self.son("caza_huye", pan=_lim(math.sin(math.radians(self._rel(a)))))
        self.decir(frase, True)

    def _disparar(self):
        if self._quedan() <= 0:
            self.son("sin_balas")
            self.decir(tr("No te quedan disparos."), True)
            return
        self._gastar()
        arma = self.p.armas_d.get(self.ctx["arma"]) if hasattr(self.p, "armas_d") else None
        self.son((arma or {}).get("sonido", "disparo_escopeta"), vol=0.8)
        vivos = [a for a in self.animales if abs(self._rel(a)) <= 30]
        if not vivos:
            for a in list(self.animales):
                if self.rng.random() < 0.7:
                    self.animales.remove(a)
            self.ultimo = None
            self.decir(tr("Disparas a nada: el estruendo espanta todo lo que había cerca. Te quedan {c}.").format(c=self._cartuchos_txt()), True)
            return
        a = min(vivos, key=lambda x: abs(self._rel(x)))
        pr = a["presa"]
        alcance = float((arma or {}).get("alcance", 60)) * 2.0
        limpio = ocio.calidad(self._rel(a) / 90.0, self._tol() / 90.0) * max(0.0, 1.0 - a["dist"] / max(20.0, alcance))      # lo centrado y lo cerca del tiro
        q = limpio * (0.55 + float(pr.get("tamano", 40)) / 200.0)
        if self.rng.random() < _lim(q * 1.2, 0.02, 0.95):
            self.animales.remove(a)
            if self.ultimo is a:
                self.ultimo = None
            self._abatida(a, limpio)
            return
        herida = self.p.sis.rastreo_caza.herida(pr, self.rng)          # con el rastreo encendido, puede quedar herida y dejar rastro
        embiste = self.p.sis.caza_mayor.embestir(pr, bool(herida), self.rng) if herida or a["dist"] <= caza_mayor.AJ("embestida_cerca") else ""
        if embiste:
            self._huye(a, (herida + " " if herida else "") + embiste + " " + tr("Te quedan {c}.").format(c=self._cartuchos_txt()), sonido=False)
        elif herida:
            self._huye(a, herida + " " + tr("Te quedan {c}.").format(c=self._cartuchos_txt()))
        else:
            self._huye(a, ocio.segun_genero(pr, tr("Fallas. El {n} huye entre los matorrales. Te quedan {c}."),
                                            tr("Fallas. La {n} huye entre los matorrales. Te quedan {c}.")).format(n=pr["nombre"], c=self._cartuchos_txt()))

    def _abatida(self, a, limpio=0.5):
        p = self.p
        pr = a["presa"]
        frase = ocio.segun_genero(pr, tr("¡Abates un {n} a {m} metros!"), tr("¡Abates una {n} a {m} metros!")).format(n=pr["nombre"], m=int(a["dist"]))
        motivo = "protegida" if pr.get("protegida") else ("licencia" if ocio.licencia_para(p, pr) else None) or (None if ocio.en_temporada(p, pr) else "veda")
        if motivo:
            if self.rng.random() * 100 < AJ("caza_guarda_prob"):
                self.decir(frase + " " + ocio.multa_caza(p, pr, motivo), True)
                return
            frase += " " + AJ.frase("frases_caza_sin_guarda")
        if self.jefe:
            p.sis.caza_mayor.jefe_abatido(pr)
            self.tiempo = min(self.tiempo, 4.0)                  # cobrado el animal, se acaba el rececho
        if pr.get("carne", 0) or pr.get("piel", 0):
            c = ocio.nueva_pieza(p, pr, limpio, self.rng, furtiva=bool(motivo) and p.sis.caza_furtiva.si())
            ocio.estado(p)["capturas"].append(c)
            self.cazadas.append(c)
            p.j.stats["caza"] = p.j.stats.get("caza", 0) + 1
            if ocio.calidad_activa(p):
                frase += " " + tr("Pieza de calidad {c} de {max}.").format(c=c["calidad"], max=AJ.entero("caza_calidad_max"))
            for t in (p.sis.encargos_caza.al_abatir(pr, legal=not motivo), p.sis.caza_mayor.al_abatir(c, pr, self.rng)):
                if t:
                    frase += " " + t
        self.son("recoger", vol=0.6)
        self.decir(frase + " " + tr("Te quedan {c}.").format(c=self._cartuchos_txt()), True)

    def _fin(self, frase):
        self.p.pasar_horas(AJ("caza_horas"))
        n = len(self.cazadas)
        txt = frase + " " + (tr("Hoy has cobrado {n} piezas. ").format(n=n) if n else tr("Hoy no has cobrado nada. ")) + ocio.capturas_txt(self.p)
        self.ctx["horas"] = 0
        self.acabar("solo", n, txt)

    def abandonar(self):
        self._fin(tr("Vuelves a la caseta del coto."))

    def marcador(self):
        return tr("Llevas {n} piezas hoy. Te quedan {c} y {s} segundos de jornada.").format(n=len(self.cazadas), c=self._cartuchos_txt(), s=int(self.tiempo))

    def situacion(self):
        if self.ultimo is None or self.ultimo not in self.animales:
            return tr("No oyes nada ahora mismo. ") + self.marcador()
        a = self.ultimo
        rel = self._rel(a)
        lado = tr("delante") if abs(rel) < 20 else tr("detrás") if abs(rel) > 135 else tr("a tu derecha") if rel > 0 else tr("a tu izquierda")
        lejos = tr("cerca") if a["dist"] < 35 else tr("lejos") if a["dist"] > 80 else tr("a media distancia")
        return tr("Lo último que has oído está {l}, {d}.").format(l=lado, d=lejos) + " " + self.marcador()


# ======================================================================== pruebas deportivas
class Prueba(JuegoSonoro):
    juego = "pruebas"

    def __init__(self, app, p, ctx, rng=None):
        super().__init__(app, p, ctx, rng)
        self.pr = ctx["prueba"]
        self.tramos = [dict(t) for t in self.pr.get("tramos", [])] or [{"modo": "correr", "metros": 5000}]
        self.k = 0
        self.m = 0.0
        self.t = 0.0
        self.aguante = 100.0
        self.efic = 0.5
        self.ultima = None
        self.t_ultima = -10.0
        self.sprint = 0.0
        self.relax = 0.0
        self.sin_aire = 0
        self.estado = "salida"
        self.t_aviso = AJ("prueba_aviso_cada")
        self.canal = None
        self.lado_paso = 0
        self.rivales = [] if ctx.get("desafio") else self._rivales()

    def bloquea_cola(self):
        return False

    def _modo(self):
        return self.tramos[self.k].get("modo", "correr")

    def _rivales(self):
        n = int(self.pr.get("rivales", 4) or 0)
        cand = ocio.rivales_para(self.p, "pruebas")
        self.rng.shuffle(cand)
        out = []
        for i in range(n):
            r = cand[i] if i < len(cand) else {"nombre": tr("el dorsal {n}").format(n=20 + i), "habilidad": self.rng.randint(35, 70)}
            f = 0.8 + float(r.get("habilidad", 50)) / 100.0 * 0.25
            tiempos = [float(t.get("metros", 0)) / (AJ("vel_" + t.get("modo", "correr")) * f * self.rng.uniform(0.95, 1.05)) for t in self.tramos]
            out.append({"nombre": r["nombre"], "tiempos": tiempos, "total": sum(tiempos) + 25.0 * (len(self.tramos) - 1)})
        return out

    def _dist_rival(self, r, t):
        """Los metros que lleva un rival a los t segundos de carrera."""
        hecho = 0.0
        for k, tt in enumerate(r["tiempos"]):
            if t <= tt:
                return hecho + float(self.tramos[k].get("metros", 0)) * t / tt
            t -= tt + (25.0 if k < len(self.tramos) - 1 else 0)
            hecho += float(self.tramos[k].get("metros", 0))
            if t < 0:
                return hecho
        return hecho

    def _mis_metros(self):
        return sum(float(x.get("metros", 0)) for x in self.tramos[:self.k]) + self.m

    def intro(self):
        tramos = ", ".join(tr("{m} metros de {modo}").format(m=t.get("metros", 0), modo=ocio.modo_txt(t.get("modo"))) for t in self.tramos)
        rivales = tr("Corren contigo {n}.").format(n=len(self.rivales)) if self.rivales else ""
        return (tr("{n}: {t}. {r} Avanza pulsando a ritmo las flechas izquierda y derecha, una y otra: ni muy deprisa ni muy despacio. Flecha arriba aprieta un rato, "
                   "y gasta fuerzas; flecha abajo afloja para recuperarlas. Nadando, flecha arriba es respirar: hazlo cada {b} brazadas. Tabulador dice cómo vas. Preparados…")
                .format(n=self.pr["nombre"], t=tramos, r=rivales, b=AJ.entero("prueba_respirar_cada")))

    def al_entrar(self):
        super().al_entrar()
        self.despues(8.0, self._salida)

    def _salida(self):
        self.son("silbato")
        self.estado = "marcha"
        self._empezar_tramo()
        self.decir(tr("¡Salida!"), True)

    def _empezar_tramo(self):
        if self._modo() == "nadar":
            self.son("salpicadura", vol=0.8)
        if self._modo() == "bici":
            self.canal = self.son("motor_bici", bucle=True, vol=0.5)

    def _parar_canal(self):
        if self.canal is not None:
            try:
                self.canal.parar()
            except Exception:
                pass
            self.canal = None

    def _vel(self):
        v = AJ("vel_" + self._modo()) * (0.5 + 0.7 * self.efic)
        if self.sprint > 0:
            v *= 1.25
        if self.relax > 0:
            v *= 0.8
        if self.aguante <= 0:
            v *= 0.6
        return v

    def paso(self, dt):
        if self.estado == "transicion":
            self.t += dt * AJ("prueba_escala") * 0.3
            return
        if self.estado != "marcha":
            return
        sim = dt * AJ("prueba_escala")
        self.m += self._vel() * sim
        self.t += sim
        if self.reloj - self.t_ultima > AJ("ritmo_" + self._modo()) * 2:      # sin pulsar a ritmo, se pierde el paso
            self.efic = max(0.0, self.efic - dt * 0.8)
        if self.sprint > 0:
            self.sprint -= dt
        if self.relax > 0:
            self.relax -= dt
            self.aguante = min(100.0, self.aguante + 12 * dt)
        else:
            self.aguante = min(100.0, self.aguante + 1.5 * dt)
        self.t_aviso -= dt
        if self.t_aviso <= 0:
            self.t_aviso = AJ("prueba_aviso_cada")
            self.decir(self.marcador(), False)
        metros = float(self.tramos[self.k].get("metros", 0))
        if self.m >= metros:
            self._fin_tramo()

    def _fin_tramo(self):
        self._parar_canal()
        if self.k + 1 < len(self.tramos):
            de, a = ocio.modo_txt(self._modo()), ocio.modo_txt(self.tramos[self.k + 1].get("modo"))
            self.estado = "transicion"
            self.son("llegada", vol=0.6)
            self.decir(AJ.frase("frases_triatlon_transicion", de=de, a=a), True)
            return
        self.estado = "meta"
        self._meta()

    def tecla_juego(self, k):
        if self.estado == "transicion" and k in INTRO:
            self.t += 15.0
            self.k += 1
            self.m = 0.0
            self.estado = "marcha"
            self.ultima = None
            self._empezar_tramo()
            self.decir(tr("¡Al {v}!").format(v=ocio.modo_txt(self._modo())), True)
            return
        if self.estado != "marcha":
            return
        modo = self._modo()
        if k in (pygame.K_LEFT, pygame.K_RIGHT):
            if k == self.ultima:
                self.efic = max(0.0, self.efic - 0.15)
                self.son("error", vol=0.2)
            else:
                ideal = AJ("ritmo_" + modo)
                dev = abs((self.reloj - self.t_ultima) - ideal) / ideal
                self.efic = _lim(0.7 * self.efic + 0.3 * max(0.0, 1.0 - dev), 0.0, 1.0)
                pan = -0.3 if k == pygame.K_LEFT else 0.3
                if modo == "nadar":
                    self.son("brazada", pan=pan, vol=0.6)
                    self.sin_aire += 1
                    if self.sin_aire > AJ.entero("prueba_respirar_cada") + 1:
                        self.aguante = max(0.0, self.aguante - 8)
                        if self.sin_aire % 3 == 0:
                            self.decir(tr("¡Respira! Flecha arriba."), False)
                elif modo == "correr":
                    self.lado_paso = 1 - self.lado_paso
                    self.son(f"paso_calzada{self.lado_paso}", pan=pan, vol=0.5)
            self.ultima = k
            self.t_ultima = self.reloj
        elif k == pygame.K_UP:
            if modo == "nadar":
                self.sin_aire = 0
                self.son("salpicadura", vol=0.25)
            elif self.aguante >= AJ("prueba_sprint_aguante"):
                self.aguante -= AJ("prueba_sprint_aguante")
                self.sprint = AJ("prueba_sprint_seg")
                self.decir(tr("¡Aprietas!"), False)
            else:
                self.son("error", vol=0.3)
                self.decir(tr("No te quedan fuerzas para apretar."), False)
        elif k == pygame.K_DOWN:
            self.relax = AJ("prueba_sprint_seg")
            self.decir(tr("Aflojas un poco para recuperar."), False)

    def _puesto(self):
        mis = self._mis_metros()
        return 1 + sum(1 for r in self.rivales if self._dist_rival(r, self.t) > mis)

    def marcador(self):
        metros = float(self.tramos[self.k].get("metros", 0))
        quedan = max(0, int(metros - self.m))
        t = tr("{modo}: quedan {q} metros. Llevas {t}. Fuerzas {a} por ciento.").format(modo=ocio.modo_txt(self._modo()).capitalize(), q=quedan, t=ocio.tiempo_txt(self.t), a=int(self.aguante))
        if self.rivales:
            t += " " + tr("Vas {p} de {n}.").format(p=_ordinal(self._puesto()), n=len(self.rivales) + 1)
        return t

    def _meta(self):
        p = self.p
        pr = self.pr
        puesto = 1 + sum(1 for r in self.rivales if r["total"] < self.t)
        txt = tr("¡Meta! {t}.").format(t=ocio.tiempo_txt(self.t))
        if self.rivales:
            txt += " " + tr("Llegas {p} de {n}.").format(p=_ordinal(puesto), n=len(self.rivales) + 1)
            premios = pr.get("premios") or []
            if puesto <= len(premios) and int(premios[puesto - 1]):
                p.dar_dinero(int(premios[puesto - 1]))
                txt += " " + tr("Premio de {v}.").format(v=ocio.euros(premios[puesto - 1]))
            marca, quien = ocio.record_circuito(p, pr)
            if marca and self.t < marca:
                ocio.estado(p)["circuito"][pr["id"]] = round(self.t, 1)
                txt += " " + AJ.frase("frases_record_circuito", quien=quien)
        self.ctx["record"] = "prueba_" + pr["id"]
        self.ctx["record_menor"] = True
        p.j.stats["pruebas"] = p.j.stats.get("pruebas", 0) + 1
        p.pasar_horas(min(4.0, self.t / 3600.0 + 0.5))
        self.acabar("gana" if self.rivales and puesto == 1 else "solo", round(self.t, 1), txt)

    def abandonar(self):
        self._parar_canal()
        self.acabar("abandona", 0, tr("Te retiras de la prueba."))

    def cerrado(self):
        self._parar_canal()
