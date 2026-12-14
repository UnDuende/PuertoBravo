"""El bingo de los casinos: noventa bolas, cartones de quince números, línea y bingo, de oído.

Cada cartón tiene tres filas de cinco números en nueve columnas (del 1 al 9, del 10 al 19... y del 80 al 90). Compras de
uno a los cartones que digan los datos, y con los de la sala se juega: el locutor canta las bolas, una cada pocos segundos,
con su voz y el sonido del bombo. Quien completa una fila canta línea y se lleva la parte de la línea; quien completa el
cartón entero canta bingo, se lleva la parte del bingo y se acaba la partida. Si cantan a la vez, se reparte. Los premios
son una parte de lo que se ha pagado por todos los cartones de la sala, y la casa se queda el resto.

La opción «El bingo» (Opciones, Juegos de mesa, karaoke y torneos) dice cómo se juega: se marca solo y cantas tú, lo
marcas y lo cantas tú, o se marca y se canta solo; o no hay bingo. Los precios, las partes de los premios, los segundos
entre bolas y lo que tarda la sala en cantar, con sus frases y los sitios donde hay bingo, están en data/datos/ocio_mesa.json,
sección bingo, y en el editor. En un servidor en línea no hay bingo.
"""
import random

import pygame

from . import ayuda as A
from . import mando, ocio, ocio_mesa
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion

AJ = Ajustes("bingo", {
    "cartones_max": 3, "rivales_min": 20, "rivales_max": 60, "pct_linea": 15, "pct_bingo": 55, "segundos_bola": 5, "reaccion": 3,
    "pausa_inicio": 4, "horas": 0.75, "animo_gana": 3,
}, {
    "precios": ["1", "3", "10"],
    "tipos": ["casino"],
    "lugares": [],
    "frases_bola": [tr("El {n}.")],
    "frases_linea_rival": [tr("¡Línea! La canta {quien}.")],
    "frases_bingo_rival": [tr("¡Bingo! Lo canta {quien}.")],
    "frases_falso": [tr("Cantas, pero no lo tienes. Alguien se ríe al fondo de la sala.")],
    "quienes": [tr("una señora de la tercera fila"), tr("un hombre con gorra, al fondo")],
}, cero=("pct_linea", "rivales_min", "rivales_max", "reaccion", "pausa_inicio", "horas", "animo_gana"))

MODOS = ("marca_solo", "a_mano", "todo_solo", "no")


def columna(n):
    """La columna de un número: 0 del 1 al 9, 1 del 10 al 19... y 8 del 80 al 90."""
    return min(8, n // 10)


def carton(rng=random):
    """Un cartón: tres filas, cada una con sus cinco números en orden. En cada columna, de uno a tres números."""
    for _ in range(200):
        cuantos = [1] * 9
        for c in rng.sample(range(9), 9):
            if sum(cuantos) >= 15:
                break
            cuantos[c] += rng.choice((0, 1, 1, 2)) if cuantos[c] < 3 else 0
        while sum(cuantos) < 15:
            c = rng.randrange(9)
            if cuantos[c] < 3:
                cuantos[c] += 1
        while sum(cuantos) > 15:
            c = rng.randrange(9)
            if cuantos[c] > 1:
                cuantos[c] -= 1
        filas = [[] for _ in range(3)]
        orden = sorted(range(9), key=lambda c: -cuantos[c])
        ok = True
        for c in orden:
            libres = sorted((f for f in range(3) if len(filas[f]) < 5), key=lambda f: len(filas[f]))
            if len(libres) < cuantos[c]:
                ok = False
                break
            for f in libres[:cuantos[c]]:
                filas[f].append(c)
        if not ok or any(len(f) != 5 for f in filas):
            continue
        out = [[0] * 5 for _ in range(3)]
        for c in range(9):
            desde, hasta = (1, 9) if c == 0 else (80, 90) if c == 8 else (c * 10, c * 10 + 9)
            en = [f for f in range(3) if c in filas[f]]
            nums = sorted(rng.sample(range(desde, hasta + 1), len(en)))
            for f, n in zip(en, nums):
                filas[f][filas[f].index(c)] = ("n", n)
        for f in range(3):
            out[f] = sorted(x[1] for x in filas[f])
        return out
    raise RuntimeError("no se ha podido hacer un cartón")


class Partida:
    """Una partida de bingo: el bombo, tus cartones con lo marcado y los de la sala, que se marcan solos."""

    def __init__(self, mios=1, rivales=30, rng=None, modo="marca_solo"):
        self.rng = rng or random.Random()
        self.modo = modo
        self.bombo = list(range(1, 91))
        self.rng.shuffle(self.bombo)
        self.salidas = []
        self.mios = [carton(self.rng) for _ in range(max(1, mios))]
        self.marcas = [set() for _ in self.mios]
        self.rivales = [carton(self.rng) for _ in range(max(0, rivales))]
        self.faltan_rival = [[5, 5, 5] for _ in self.rivales]
        self.donde_rival = {}
        for k, c in enumerate(self.rivales):
            for f, fila in enumerate(c):
                for n in fila:
                    self.donde_rival.setdefault(n, []).append((k, f))
        self.fase = "linea"              # linea, bingo o fin
        self.rival_listo = 0             # cuántos de la sala tienen ya lo que se juega ahora, sin cantarlo aún

    def total_cartones(self):
        return len(self.mios) + len(self.rivales)

    def sacar(self):
        """Saca una bola: la marca en los cartones de la sala (y en los tuyos si se marca solo). Devuelve el número."""
        if not self.bombo or self.fase == "fin":
            return None
        n = self.bombo.pop()
        self.salidas.append(n)
        for k, f in self.donde_rival.get(n, ()):
            self.faltan_rival[k][f] -= 1
        if self.modo != "a_mano":
            self.marcar(n)
        self.rival_listo = self.cuantos_rivales()
        return n

    def marcar(self, n):
        """Marca ese número en tus cartones. Devuelve en cuáles estaba (sus números, desde 1)."""
        donde = []
        for k, c in enumerate(self.mios):
            if any(n in fila for fila in c):
                self.marcas[k].add(n)
                donde.append(k + 1)
        return donde

    def cuantos_rivales(self):
        if self.fase == "linea":
            return sum(1 for f in self.faltan_rival if 0 in f)
        if self.fase == "bingo":
            return sum(1 for f in self.faltan_rival if sum(f) == 0)
        return 0

    def tengo(self):
        """Cuántos de tus cartones tienen lo que se juega ahora (una fila entera o el cartón entero), con lo que has marcado."""
        n = 0
        for c, m in zip(self.mios, self.marcas):
            filas = [all(x in m for x in fila) for fila in c]
            if (self.fase == "linea" and any(filas)) or (self.fase == "bingo" and all(filas)):
                n += 1
        return n

    def faltan_txt(self, k):
        c, m = self.mios[k], self.marcas[k]
        partes = []
        for f, fila in enumerate(c):
            falta = [x for x in fila if x not in m]
            partes.append(tr("fila {f}, completa").format(f=f + 1) if not falta else tr("fila {f}, te faltan {v}").format(f=f + 1, v=", ".join(str(x) for x in falta)))
        return tr("Cartón {k}: {v}.").format(k=k + 1, v="; ".join(partes))


# ===================================================================== en los sitios
def modo(p):
    v = p.cfg["bingo"]
    return v if v in MODOS else "marca_solo"


def hay_en(p, l):
    if l is None or modo(p) == "no" or getattr(p, "en_servidor", False):
        return False
    return getattr(l, "tipo", "") in AJ.lista("tipos") or getattr(l, "id", None) in AJ.lista("lugares")


def precios():
    out = []
    for x in AJ.lista("precios"):
        try:
            v = int(float(str(x).strip()))
        except ValueError:
            continue
        if v > 0:
            out.append(v)
    return out or [1]


def opciones_lugar(p, l):
    if not hay_en(p, l):
        return []
    return [Opcion(tr("Jugar al bingo"), lambda: menu(p, l),
                   ayuda=tr("La sala del bingo: compras cartones, el locutor canta las bolas y se juega la línea y el bingo con la gente de la sala. F1 dentro dice las teclas."))]


def menu(p, l, rng=None):
    app = p.app
    pr = precios()
    sel = {"precio": 0, "cartones": 1}

    def comprar():
        coste = pr[sel["precio"]] * sel["cartones"]
        if not p.pagar(coste):
            return
        app.cerrar(m)
        r = rng or random.Random()
        rivales = int(r.uniform(min(AJ.entero("rivales_min"), AJ.entero("rivales_max")), max(AJ.entero("rivales_min"), AJ.entero("rivales_max")) + 1))
        app.abrir(Sala(p, l, Partida(sel["cartones"], rivales, r, modo(p)), pr[sel["precio"]]))

    def ops():
        maximo = max(1, AJ.entero("cartones_max"))
        return [
            Opcion(lambda: tr("Precio del cartón: {v}").format(v=euros(pr[sel["precio"]])), None, ajuste=lambda d: sel.update(precio=(sel["precio"] + d) % len(pr)),
                   ayuda=tr("Con izquierda y derecha: las salas de cada precio. Cuanto más cuesta el cartón, más se gana.")),
            Opcion(lambda: tr("Cartones: {n}").format(n=sel["cartones"]), None, ajuste=lambda d: sel.update(cartones=(sel["cartones"] - 1 + d) % maximo + 1),
                   ayuda=tr("Con izquierda y derecha, de uno a {n}. Con más cartones tienes más números, y más que vigilar.").format(n=maximo)),
            Opcion(lambda: tr("Comprar y jugar: {v}").format(v=euros(pr[sel["precio"]] * sel["cartones"])), comprar,
                   ayuda=tr("Pagas los cartones y empieza la partida. Dentro, F1 dice las teclas.")),
            Opcion(tr("Cómo se juega"), lambda: app.decir(reglas(), True), ayuda=tr("Las reglas del bingo y las teclas.")),
            Opcion(tr("Volver"), lambda: app.cerrar(m)),
        ]
    m = Menu(app, lambda: tr("El bingo. Tienes {v}").format(v=euros(p.j.dinero)), ops, intro=tr("Elige la sala y cuántos cartones"))
    app.abrir(m)
    return m


def reglas():
    return tr("Cada cartón tiene tres filas de cinco números, del 1 al 90. El locutor saca las bolas del bombo y las canta. Quien completa una fila canta línea "
              "y se lleva {l} por ciento de lo que se ha pagado por todos los cartones de la sala; quien completa el cartón entero canta bingo, se lleva {b} por ciento "
              "y se acaba. Si cantan varios a la vez, se reparte. Si tienes la línea o el bingo y no lo cantas a tiempo, lo canta otro. "
              "Con la opción de serie se marca solo y cantas tú, con Intro; también puedes marcarlo tú, con Espacio, o que se cante solo. Dentro, F1 dice las demás teclas.").format(l=AJ.entero("pct_linea"), b=AJ.entero("pct_bingo"))


# ===================================================================== la sala
class Sala:
    """La pantalla de la partida: las bolas salen solas con el reloj; las teclas marcan, cantan y leen."""
    pausa_mundo = True
    juego = "bingo"

    def __init__(self, p, l, partida, precio):
        self.p = p
        self.app = p.app
        self.l = l
        self.b = partida
        self.precio = precio
        total = precio * partida.total_cartones()
        self.premio_linea = int(total * AJ("pct_linea") / 100)
        self.premio_bingo = int(total * AJ("pct_bingo") / 100)
        self.reloj = -AJ("pausa_inicio")
        self.espera_rival = None         # segundos hasta que la sala canta lo que tiene
        self.pausa = False
        self.acabado = False
        self.ganado = 0
        self.avisado = False
        self.salir_pide = False          # Escape una vez pregunta; dos seguidas, te vas
        self.carton = 0                  # el cartón que se lee con las flechas

    # ------------------------------------------------------------------ voz y sonido
    def decir(self, t, interrumpir=True):
        self.app.decir(t, interrumpir)

    def al_entrar(self):
        if self.acabado:
            return
        self.decir(tr("La sala del bingo: {c} cartones en juego. La línea paga {l} y el bingo, {b}. Tus cartones: {n}. F1, las teclas.").format(
            c=self.b.total_cartones(), l=euros(self.premio_linea), b=euros(self.premio_bingo), n=len(self.b.mios)))

    def cerrado(self):
        pass

    # ------------------------------------------------------------------ el reloj
    def actualizar(self, dt):
        if self.acabado or self.pausa:
            return
        if self.espera_rival is not None:
            self.espera_rival -= dt
            if self.espera_rival <= 0:
                self.espera_rival = None
                self._canta_la_sala()
                if self.acabado:
                    return
        self.reloj += dt
        if self.reloj >= AJ("segundos_bola") and self.espera_rival is None:
            self.reloj = 0.0
            self._bola()

    def _bola(self):
        n = self.b.sacar()
        if n is None:
            return self._fin(tr("Se acaban las bolas."))
        ocio_mesa.sonar(self.app, "bingo_bola", "mesa_dado", vol=0.7)
        self.avisado = False
        self.salir_pide = False
        texto = AJ.frase("frases_bola", n=n)
        if self.b.modo == "todo_solo" and self.b.tengo():
            self.decir(texto, True)
            return self._cantar(automatico=True)
        if self.b.modo == "marca_solo" and self.b.tengo():
            ocio_mesa.sonar(self.app, "bingo_tienes", "punteria_centro", vol=0.8)
            texto += " " + (tr("¡Tienes línea! Cántala con Intro.") if self.b.fase == "linea" else tr("¡Tienes bingo! Cántalo con Intro."))
            self.avisado = True
        self.decir(texto, True)
        if self.b.rival_listo:
            self.espera_rival = AJ("reaccion")

    # ------------------------------------------------------------------ cantar
    def _cantar(self, automatico=False):
        if self.acabado:
            return
        mios = self.b.tengo()
        if not mios:
            self.app.son("error")
            self.decir(AJ.frase("frases_falso"), True)
            return
        self._reparte(mios, self.b.cuantos_rivales(), tu_cantas=True)

    def _canta_la_sala(self):
        n = self.b.cuantos_rivales()
        if not n:
            return
        mios = self.b.tengo() if self.b.modo == "todo_solo" else 0
        self._reparte(mios, n, tu_cantas=False)

    def _reparte(self, mios, suyos, tu_cantas):
        fase = self.b.fase
        premio = self.premio_linea if fase == "linea" else self.premio_bingo
        ganadores = mios + suyos
        parte = premio // max(1, ganadores)
        texto = []
        if suyos:
            clave = "frases_linea_rival" if fase == "linea" else "frases_bingo_rival"
            quienes = AJ.lista("quienes")
            texto.append(AJ.frase(clave, quien=random.choice(quienes) if quienes else tr("alguien de la sala")))
        if mios:
            mio = parte * mios
            self.ganado += mio
            self.p.dar_dinero(mio)
            ocio_mesa.sonar(self.app, "bingo_premio", "tragaperras_premio", vol=0.85)
            if fase == "linea":
                texto.append(tr("¡Línea! Te llevas {v}.").format(v=euros(mio)) if not suyos else tr("¡Línea a la vez! Se reparte: te llevas {v}.").format(v=euros(mio)))
            else:
                texto.append(tr("¡Bingo! Te llevas {v}.").format(v=euros(mio)) if not suyos else tr("¡Bingo a la vez! Se reparte: te llevas {v}.").format(v=euros(mio)))
        elif suyos and self.b.tengo():
            texto.append(tr("¡Y tú también lo tenías! No lo has cantado a tiempo."))
        self.espera_rival = None
        if fase == "linea":
            self.b.fase = "bingo"
            self.b.rival_listo = self.b.cuantos_rivales()
            texto.append(tr("Sigue la partida: ahora, al bingo."))
            self.reloj = -1.5
            self.decir(" ".join(texto), True)
            if self.b.rival_listo:
                self.espera_rival = AJ("reaccion")
            return
        self.b.fase = "fin"
        self._fin(" ".join(texto))

    def _fin(self, texto):
        self.acabado = True
        o = ocio.estado(self.p)
        o["jugadas"]["bingo"] = int(o["jugadas"].get("bingo", 0)) + 1
        if self.ganado:
            o["ganadas"]["bingo"] = int(o["ganadas"].get("bingo", 0)) + 1
            if AJ.entero("animo_gana"):
                self.p.cambiar_animo(AJ.entero("animo_gana"))
        if AJ("horas"):
            self.p.pasar_horas(AJ("horas"))
        self.app.son("mision_ok" if self.ganado else "menu_ok", vol=0.6)
        gasto = self.precio * len(self.b.mios)
        resumen = tr("Se acaba la partida tras {n} bolas.").format(n=len(self.b.salidas)) + " " + (
            tr("Has ganado {v}, y los cartones te costaron {c}.").format(v=euros(self.ganado), c=euros(gasto)) if self.ganado else
            tr("Esta vez no ha habido suerte: pierdes {c}.").format(c=euros(gasto)))
        self.app.cerrar(self)
        self.p.decir((texto + " " + resumen + " " + tr("Tienes {v}.").format(v=euros(self.p.j.dinero))).strip(), True)

    # ------------------------------------------------------------------ teclas
    def tecla(self, ev):
        k = ev.key
        if self.acabado:
            return
        if k == pygame.K_F1:
            return self.decir(self.ayuda())
        if k == pygame.K_ESCAPE:
            return self._salir()
        if k in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self._cantar()
        if k == pygame.K_SPACE:
            return self._marcar()
        if k == pygame.K_n:
            return self.decir(self.ultima_txt())
        if k == pygame.K_d:
            return self.decir(" ".join(self.b.faltan_txt(i) for i in range(len(self.b.mios))))
        if k in (pygame.K_UP, pygame.K_DOWN):
            self.carton = (self.carton + (1 if k == pygame.K_DOWN else -1)) % len(self.b.mios)
            return self.decir(self.b.faltan_txt(self.carton))
        if k == pygame.K_LEFT:
            return self.decir(tr("Las últimas: {v}.").format(v=", ".join(str(x) for x in reversed(self.b.salidas[-8:]))) if self.b.salidas else tr("Aún no ha salido ninguna."))
        if k == pygame.K_TAB:
            return self.decir(self.marcador())
        if k == pygame.K_RIGHT:
            self.pausa = not self.pausa
            return self.decir(tr("El locutor espera.") if self.pausa else tr("Sigue la partida."))

    def _marcar(self):
        if not self.b.salidas:
            return self.decir(tr("Aún no ha salido ninguna bola."))
        if self.b.modo != "a_mano":
            return self.decir(tr("Se marca solo. Con la opción del bingo puedes marcarlo tú."))
        n = self.b.salidas[-1]
        donde = self.b.marcar(n)
        if not donde:
            return self.decir(tr("El {n} no está en tus cartones.").format(n=n))
        self.app.son("mesa_carta", vol=0.5)
        self.decir(tr("Marcas el {n} en el cartón {v}.").format(n=n, v=", ".join(str(x) for x in donde)))

    def _salir(self):
        if self.salir_pide:
            self.b.fase = "fin"
            return self._fin(tr("Te levantas y dejas la partida."))
        self.salir_pide = True
        self.decir(tr("¿Dejar la partida? Lo pagado no se devuelve. Pulsa Escape otra vez para irte."))

    def ultima_txt(self):
        if not self.b.salidas:
            return tr("Aún no ha salido ninguna bola.")
        return tr("La última, el {n}. Van {k} bolas.").format(n=self.b.salidas[-1], k=len(self.b.salidas))

    def marcador(self):
        t = tr("Se juega la línea, que paga {v}.").format(v=euros(self.premio_linea)) if self.b.fase == "linea" else tr("La línea ya ha salido; se juega el bingo, que paga {v}.").format(v=euros(self.premio_bingo))
        if self.ganado:
            t += " " + tr("Llevas ganado {v}.").format(v=euros(self.ganado))
        return t + " " + tr("Van {k} bolas.").format(k=len(self.b.salidas))

    def ayuda(self):
        lineas = A.TECLAS_OCIO.get("bingo", [])
        md = getattr(self.app, "mando", None)
        if md is not None:
            return md.lineas_teclas(lineas, mando.PANTALLA)
        return ". ".join(f"{tecla}: {que}" for tecla, que in lineas) + "."
