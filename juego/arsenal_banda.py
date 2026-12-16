"""El armero de tu banda y el arma de cada uno (1.8.5, foro, mensaje 1012). Opción «arsenal_banda» (Opciones, Tu banda,
tu armero y tu taller).

Antes, al llamar a tu gente, cada uno sacaba un arma al azar, en la pelea siempre sonaba una pistola y hacían el mismo
daño, sin gastar balas. Ahora:

- El armero de la banda guarda armas y munición: las que dejas tú (las tuyas, con sus balas), las del armario de tus
  casas, y las que salen de tu taller de armas (taller_modelos.py). Se mira desde el móvil, en Tu banda.
- Cada uno de los tuyos puede llevar un arma principal y una secundaria del armero. Si no le das ninguna, sale con la de
  siempre. Pelea con su arma de verdad: su daño, su alcance, su ritmo y su sonido, los mismos que si la llevaras tú; con
  un arma de cuerpo a cuerpo se acerca a quien ataca. Con «con munición», que es lo de serie, al darle un arma de fuego
  se lleva del armero el cargador lleno y unos cargadores más; dispara lo que lleva, recarga entre cargador y cargador
  y, cuando se le acaba, recarga del armero de la banda, que es de donde se gasta (opción «Los tuyos recargan del
  armero»). Sin balas ni en el armero, lo dicen y pasan a la secundaria. Al quitarle el arma, lo que le quede de balas
  vuelve al armero.
- Con J, con uno de los tuyos al lado, su menú: su equipo, cambiarle el arma, que te espere ahí o que vuelva contigo, y su
  ficha. Con Mayúsculas J, «Elegir a uno de los tuyos» da órdenes solo a esa persona.
- Si alguien deja la banda, muere o lo detienen, su equipo se pierde.

Con «sin gastar munición», las armas cuentan pero las balas no se acaban; con «como antes», todo como antes de la 1.8.5.
Subsistema p.sis.arsenal; el estado en j.arsenal (estado_evolucion.py). Los números y las frases, en los datos
(evolucion.json, sección arsenal_banda) y en el editor.
"""
import random

from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .golpes import menu_miembro

AJ = Ajustes("arsenal_banda", {
    "balas_por_arma": 24, "espera_min": 0.35, "espera_mult": 2.5, "dano_pct": 85, "cuerpo_cerca": 8, "aviso_cada": 6, "historial": 30,
    "cargadores_lleva": 3, "recarga_seg": 1.8,
}, {
    "tipos": ["fuego", "cuerpo"],
    "frases_sin_balas": [tr("{n}: «¡Me he quedado sin balas!»"), tr("{n}: «¡Sin munición! Saco la otra.»")],
    "frases_cambio": [tr("{n} saca {arma}.")],
    "frases_dar": [tr("Le das a {n} {arma}. «Gracias. La cuidaré.»")],
    "frases_quitar": [tr("{n} te devuelve {arma}, que vuelve al armero.")],
    "frases_espera": [tr("{n}: «Aquí me quedo.»")],
    "frases_viene": [tr("{n}: «Voy contigo.»")],
    "frases_perdida": [tr("Has perdido lo que llevaba {n}: {cosas}.")],
    "frases_dar_balas": [tr("Se lleva del armero {b} balas de {arma}.")],
    "frases_recarga_armero": [tr("{n} recarga del armero de la banda: {b} balas de {arma}. En el armero quedan {q}."),
                              tr("{n}: «¡Me quedo sin balas, tiro del armero!». Coge {b} de {arma}; quedan {q}.")],
}, cero=("aviso_cada", "cargadores_lleva", "recarga_seg"))

MODOS = ("municion", "sin_municion", "no")
RECARGA = ("armero", "callado", "no")


def recarga(p):
    """La opción «Los tuyos recargan del armero»: armero (y lo dicen), callado (sin decirlo) o no (solo lo que llevan)."""
    try:
        v = p.cfg["arsenal_recarga"]
    except (KeyError, TypeError, AttributeError):
        v = "armero"
    return v if v in RECARGA else "armero"


def modo(p):
    try:
        v = p.cfg["arsenal_banda"]
    except (KeyError, TypeError, AttributeError):
        v = "municion"
    return v if v in MODOS else "municion"


def activo(p):
    return modo(p) != "no"


@registrar
class Arsenal(Subsistema):
    nombre = "arsenal"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    # ------------------------------------------------------------------ el armero
    def _arma(self, ident):
        return self.p.armas_d.get(ident) or {}

    def nombre_arma(self, ident):
        return self._arma(ident).get("nombre", ident).lower()

    def usable(self, ident):
        return self._arma(ident).get("tipo") in AJ.lista("tipos")

    def apuntar(self, texto):
        h = self.j.arsenal.historial
        h.append(tr("Día {d}: {t}").format(d=self.p.dia, t=texto))
        del h[:-AJ.entero("historial")]

    def meter(self, ident, n=1, balas=0, quien=""):
        st = self.j.arsenal
        if n:
            st.armas[ident] = int(st.armas.get(ident, 0)) + int(n)
        if balas:
            st.municion[ident] = int(st.municion.get(ident, 0)) + int(balas)
        self.apuntar(tr("entra {n} de {arma}{b}{q}").format(n=n, arma=self.nombre_arma(ident), b=tr(", con {b} balas").format(b=balas) if balas else "",
                                                           q=tr(", de {q}").format(q=quien) if quien else ""))

    def sacar(self, ident, n=1):
        st = self.j.arsenal
        if int(st.armas.get(ident, 0)) < n:
            return False
        st.armas[ident] = int(st.armas[ident]) - n
        if st.armas[ident] <= 0:
            st.armas.pop(ident)
        return True

    def total(self):
        return sum(int(v) for v in self.j.arsenal.armas.values())

    def resumen(self):
        st = self.j.arsenal
        if not st.armas and not any(st.municion.values()):
            return tr("El armero de la banda está vacío.")
        partes = [tr("{n} de {arma}").format(n=n, arma=self.nombre_arma(i)) for i, n in sorted(st.armas.items()) if n]
        balas = [tr("{n} balas de {arma}").format(n=n, arma=self.nombre_arma(i)) for i, n in sorted(st.municion.items()) if n]
        llevan = sum(1 for e in st.equipo.values() if e.get("pri") or e.get("sec"))
        t = tr("En el armero: ") + (", ".join(partes) if partes else tr("ninguna arma")) + ". "
        t += (tr("Munición: ") + ", ".join(balas) + ". ") if balas else tr("Sin munición. ")
        return t + (tr("{n} de los tuyos llevan armas del armero.").format(n=llevan) if llevan else "")

    # ------------------------------------------------------------------ el equipo de cada uno
    def equipo(self, fid):
        return self.j.arsenal.equipo.get(str(fid), {})

    def dar(self, f, ident, cual="pri"):
        """Le das un arma del armero como principal o secundaria; la que llevaba vuelve al armero, con sus balas. Con
        munición, se lleva del armero el cargador lleno y unos cargadores más."""
        if not self.sacar(ident):
            return ""
        eq = self.j.arsenal.equipo.setdefault(str(f["id"]), {})
        antes = eq.get(cual)
        eq[cual] = ident
        if antes:
            self.meter(antes, 1, balas=self._soltar_balas(eq, antes), quien=f["n"])
        self._armar_presente(f)
        self.p.son("recarga", cat="interfaz", vol=0.7)
        self.apuntar(tr("{n} lleva {arma}").format(n=f["n"], arma=self.nombre_arma(ident)))
        texto = AJ.frase("frases_dar", n=f["n"], arma=self.nombre_arma(ident))
        b = self._cargar(eq, ident)
        if b:
            texto += " " + AJ.frase("frases_dar_balas", b=b, arma=self.nombre_arma(ident))
        return texto

    def quitar(self, f, cual):
        eq = self.j.arsenal.equipo.get(str(f["id"]), {})
        ident = eq.pop(cual, None)
        if not ident:
            return ""
        self.meter(ident, 1, balas=self._soltar_balas(eq, ident), quien=f["n"])
        self._armar_presente(f)
        return AJ.frase("frases_quitar", n=f["n"], arma=self.nombre_arma(ident))

    # ------------------------------------------------------------------ las balas que lleva cada uno
    def _cap(self, ident):
        return max(1, int(self._arma(ident).get("cargador", 0) or 0))

    def balas_de(self, eq, ident):
        """Las balas que lleva de esa arma: {"c": en el cargador, "r": de reserva}. Sin apuntar, ninguna (las partidas de
        antes): recarga del armero al primer disparo."""
        m = eq.setdefault("municion", {})
        b = m.get(ident)
        if not isinstance(b, dict):
            b = m[ident] = {"c": 0, "r": 0}
        return b

    def lleva(self, eq, ident):
        b = (eq.get("municion") or {}).get(ident) or {}
        return int(b.get("c", 0) or 0) + int(b.get("r", 0) or 0)

    def _cargar(self, eq, ident, tope=None):
        """Se lleva del armero hasta el cargador lleno y los cargadores de más que diga el editor. Devuelve cuántas."""
        if modo(self.p) != "municion" or self._arma(ident).get("tipo") != "fuego":
            return 0
        st = self.j.arsenal
        b = self.balas_de(eq, ident)
        cap = self._cap(ident)
        quiere = cap * (1 + AJ.entero("cargadores_lleva")) - b["c"] - b["r"] if tope is None else tope
        n = max(0, min(int(st.municion.get(ident, 0)), quiere))
        if n <= 0:
            return 0
        st.municion[ident] = int(st.municion.get(ident, 0)) - n
        mete = min(n, cap - b["c"])
        b["c"] += mete
        b["r"] += n - mete
        return n

    def _soltar_balas(self, eq, ident):
        """Lo que lleva de esa arma vuelve con ella al armero, si ya no la lleva ni de principal ni de secundaria."""
        if ident in (eq.get("pri"), eq.get("sec")):
            return 0
        b = (eq.get("municion") or {}).pop(ident, None) or {}
        return int(b.get("c", 0) or 0) + int(b.get("r", 0) or 0)

    def arma_de(self, f):
        """La que saca al llamarle (sistemas.llamar): su principal o, si no tiene, la de siempre (None)."""
        if not activo(self.p):
            return None
        eq = self.equipo(f["id"])
        return eq.get("pri") or eq.get("sec") or None

    def _armar_presente(self, f):
        for a in self.p.personas:
            if getattr(a, "bid", None) == f["id"] and not a.muerto:
                a.arma = self.arma_de(f) or a.arma

    def equipo_txt(self, f):
        eq = self.equipo(f["id"])
        pri = self.nombre_arma(eq["pri"]) if eq.get("pri") else tr("la de siempre")
        sec = self.nombre_arma(eq["sec"]) if eq.get("sec") else tr("ninguna")
        t = tr("Arma principal: {a}. Secundaria: {b}.").format(a=pri, b=sec)
        if modo(self.p) == "municion":
            for i in dict.fromkeys(x for x in (eq.get("pri"), eq.get("sec")) if x and self._arma(x).get("tipo") == "fuego"):
                t += " " + tr("Lleva {b} balas de {arma}; en el armero, {n}.").format(b=self.lleva(eq, i), arma=self.nombre_arma(i),
                                                                                    n=int(self.j.arsenal.municion.get(i, 0)))
        return t

    # ------------------------------------------------------------------ en la pelea
    def ataque(self, a, e, dt):
        """Lo que hace uno de los tuyos al atacar a `e` (extras.actualizar_aliado): (daño, sonido, espera). Sin un arma del
        armero, lo de siempre; con sonido None, este turno no ataca."""
        legado = (22, "disparo_pistola", random.uniform(0.9, 1.5))
        fid = getattr(a, "bid", None)
        if not activo(self.p) or fid is None:
            return legado
        eq = self.equipo(fid)
        ident = a.arma if a.arma in (eq.get("pri"), eq.get("sec")) else None
        if ident is None:
            return legado
        d = self._arma(ident)
        dist = e.dist(a.x, a.y)
        espera = max(AJ("espera_min"), float(d.get("cadencia", 0.5)) * AJ("espera_mult")) * random.uniform(0.9, 1.2)
        dano = float(d.get("dano", 22)) * AJ("dano_pct") / 100.0
        if d.get("tipo") == "cuerpo":
            alcance = float(d.get("alcance", 2.5)) + 0.5
            if dist > alcance:
                if dist < AJ("cuerpo_cerca") and getattr(a, "espera", None) is None and getattr(a, "puesto", None) is None:
                    self.p._andar_hacia(a, e.x, e.y, 5.6, dt)          # va a por él
                return 0, None, 0.2
            return dano, d.get("sonido", "golpe"), espera
        if dist > float(d.get("alcance", 35)):
            return 0, None, 0.4
        if modo(self.p) == "municion":
            b = self.balas_de(eq, ident)
            if b["c"] <= 0:
                return self._recargar(a, eq, ident, b)
            b["c"] -= 1
        return dano, d.get("sonido", "disparo_pistola"), espera

    def _recargar(self, a, eq, ident, b):
        """Cargador vacío: mete otro de lo que lleva y, si no le queda, recarga del armero de la banda (y se gasta de allí).
        Sin balas ni en el armero, lo dice y pasa a la secundaria. Devuelve (daño, sonido, espera) de ese turno."""
        if b["r"] <= 0:
            st = self.j.arsenal
            if recarga(self.p) == "no" or int(st.municion.get(ident, 0)) <= 0:
                self._sin_balas(a, eq, ident)
                return 0, "sin_balas", 1.0
            n = self._cargar(eq, ident)
            self.apuntar(tr("{n} recarga {b} balas de {arma}").format(n=self._nombre(a), b=n, arma=self.nombre_arma(ident)))
            if recarga(self.p) == "armero":
                self.p.decir(AJ.frase("frases_recarga_armero", n=self._nombre(a), b=n, arma=self.nombre_arma(ident), q=int(st.municion.get(ident, 0))))
        else:
            mete = min(b["r"], self._cap(ident) - b["c"])
            b["c"] += mete
            b["r"] -= mete
        return 0, "recarga", max(AJ("espera_min"), AJ("recarga_seg")) * random.uniform(0.9, 1.2)

    @staticmethod
    def _nombre(a):
        return (getattr(a, "nombre", "") or tr("Uno de los tuyos")).split(",")[0]

    def _sin_balas(self, a, eq, ident):
        p = self.p
        n = getattr(a, "nombre", "") or tr("Uno de los tuyos")
        otra = eq.get("sec") if ident == eq.get("pri") else eq.get("pri")
        tiene = self.lleva(eq, otra) > 0 or (recarga(p) != "no" and int(self.j.arsenal.municion.get(otra, 0)) > 0) if otra else False
        if otra and otra != ident and (self._arma(otra).get("tipo") == "cuerpo" or tiene):
            a.arma = otra
            p.decir(AJ.frase("frases_sin_balas", n=n.split(",")[0]) + " " + AJ.frase("frases_cambio", n=n.split(",")[0], arma=self.nombre_arma(otra)))
            return
        if getattr(a, "_aviso_balas", -99) + AJ("aviso_cada") < getattr(p, "reloj", 0) / 1.0 or getattr(a, "_aviso_balas", None) is None:
            a._aviso_balas = getattr(p, "reloj", 0)
            p.decir(AJ.frase("frases_sin_balas", n=n.split(",")[0]))

    # ------------------------------------------------------------------ lo que se pierde
    def _al_dia(self, dia):
        p = self.p
        st = self.j.arsenal
        fichas = {str(f["id"]): f for f in (p.banda_fichas() if hasattr(p, "banda_fichas") else [])}
        for fid in list(st.equipo):
            f = fichas.get(fid)
            if f is None or f.get("detenido"):
                eq = st.equipo.pop(fid)
                cosas = [self.nombre_arma(x) for x in (eq.get("pri"), eq.get("sec")) if x]
                if cosas and f is not None:
                    p.decir(AJ.frase("frases_perdida", n=f["n"], cosas=", ".join(cosas)))

    # ------------------------------------------------------------------ menús
    def menu_armero(self):
        """El armero de la banda, desde el móvil: lo que hay, dejar tus armas y tus balas, y sacar una para ti."""
        p, app, j = self.p, self.p.app, self.p.j

        def dejar(ident):
            def f():
                m_ = j.armas.pop(ident, None)
                if m_ is None:
                    return
                if j.arma == ident:
                    j.arma = "punos"
                self.meter(ident, 1, int(m_.get("cargador", 0)) + int(m_.get("reserva", 0)), quien=tr("ti"))
                p.son("recarga", cat="interfaz", vol=0.7)
                app.decir(tr("Dejas en el armero {arma}, con sus balas.").format(arma=self.nombre_arma(ident)), True)
                m.refrescar(False)
            return f

        def coger(ident):
            def f():
                if not self.sacar(ident):
                    return
                st = self.j.arsenal
                balas = min(int(st.municion.get(ident, 0)), AJ.entero("balas_por_arma"))
                st.municion[ident] = int(st.municion.get(ident, 0)) - balas
                d = self._arma(ident)
                if ident in j.armas:
                    j.armas[ident]["reserva"] = int(j.armas[ident].get("reserva", 0)) + balas
                else:
                    j.armas[ident] = {"cargador": min(balas, int(d.get("cargador", 0) or 0)), "reserva": max(0, balas - int(d.get("cargador", 0) or 0))}
                self.apuntar(tr("sacas {arma}").format(arma=self.nombre_arma(ident)))
                p.son("recarga", cat="interfaz", vol=0.7)
                app.decir(tr("Te llevas del armero {arma}, con {b} balas.").format(arma=self.nombre_arma(ident), b=balas), True)
                m.refrescar(False)
            return f

        def dejar_balas(ident):
            def f():                                             # tus balas de reserva, sin soltar el arma (foro 1053)
                m_ = j.armas.get(ident) or {}
                n = int(m_.get("reserva", 0))
                if n <= 0:
                    p.app.son("error")
                    return app.decir(tr("No te quedan balas de reserva de {arma}.").format(arma=self.nombre_arma(ident)), True)
                m_["reserva"] = 0
                self.j.arsenal.municion[ident] = int(self.j.arsenal.municion.get(ident, 0)) + n
                self.apuntar(tr("dejas {n} balas de {arma}").format(n=n, arma=self.nombre_arma(ident)))
                p.son("recarga", cat="interfaz", vol=0.7)
                app.decir(tr("Dejas en el armero {n} balas de {arma}. Te quedas con las del cargador.").format(n=n, arma=self.nombre_arma(ident)), True)
                m.refrescar(False)
            return f

        def comprar_balas(ident, veces=1):
            def f():                                             # se encargan y las traen al armero (foro 1053)
                d = self._arma(ident)
                n, precio = int(d.get("balas", 0) or 0) * veces, int(d.get("precio_balas", 0) or 0) * veces
                if n <= 0 or precio <= 0 or not p.pagar(precio):
                    return
                self.j.arsenal.municion[ident] = int(self.j.arsenal.municion.get(ident, 0)) + n
                self.apuntar(tr("compras {n} balas de {arma}").format(n=n, arma=self.nombre_arma(ident)))
                p.son("dinero", cat="interfaz")
                app.decir(tr("Te traen al armero {n} balas de {arma}.").format(n=n, arma=self.nombre_arma(ident)), True)
                m.refrescar(False)
            return f

        def de_fuego():
            """Las armas de fuego que importan en el armero: las que hay, las que llevan los tuyos y las tuyas."""
            ids = set(i for i, n in self.j.arsenal.armas.items() if n) | set(i for eq in self.j.arsenal.equipo.values() for i in (eq.get("pri"), eq.get("sec")) if i)
            ids |= set(i for i in j.armas if i != "punos")
            return [i for i in sorted(ids) if self._arma(i).get("tipo") == "fuego" and int(self._arma(i).get("precio_balas", 0) or 0) > 0]

        def ops():
            lista = [Opcion(lambda: self.resumen(), ayuda=tr("Las armas y la munición de tu banda. Lo que das a cada uno se elige en su ficha, en Tu banda."))]
            if modo(p) == "municion":
                for ident in de_fuego():
                    d = self._arma(ident)
                    if ident in j.armas:
                        lista.append(Opcion(lambda ident=ident: tr("Dejar tus balas de reserva de {arma}: llevas {n}").format(arma=self.nombre_arma(ident), n=int(j.armas[ident].get("reserva", 0))),
                                            dejar_balas(ident), ayuda=tr("Pasan al armero para los tuyos. Te quedas el arma con lo que tenga el cargador.")))
                    lista.append(Opcion(tr("Comprar {b} balas de {arma} para el armero: {e} euros").format(b=d.get("balas", 0), arma=self.nombre_arma(ident), e=d.get("precio_balas", 0)),
                                        comprar_balas(ident), ayuda=tr("Te las traen al armero, para que las gasten los tuyos. Mayúsculas Intro compra varias cajas de una vez."),
                                        varios=lambda n, ident=ident: comprar_balas(ident, n)()))
            for ident in getattr(p, "orden_armas", list(j.armas)):
                if ident in j.armas and ident != "punos" and self.usable(ident):
                    lista.append(Opcion(tr("Dejar en el armero tu {arma}").format(arma=self.nombre_arma(ident)), dejar(ident),
                                        ayuda=tr("Con todas sus balas. Si la llevabas en la mano, te quedas con los puños.")))
            for ident, n in sorted(self.j.arsenal.armas.items()):
                if n:
                    lista.append(Opcion(tr("Coger para ti {arma}: hay {n}").format(arma=self.nombre_arma(ident), n=n), coger(ident),
                                        ayuda=tr("Te la llevas con hasta {b} balas del armero.").format(b=AJ.entero("balas_por_arma"))))
            if self.j.arsenal.historial:
                lista.append(Opcion(tr("Los últimos movimientos"), lambda: app.decir(". ".join(reversed(self.j.arsenal.historial[-8:])) + ".", True),
                                    ayuda=tr("Qué ha entrado y salido del armero, lo último primero.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            return lista
        m = Menu(app, tr("El armero de la banda"), ops, intro=tr("Armas y munición de tu banda"))
        p.son("recarga", cat="interfaz", vol=0.5)
        app.abrir(m)

    def opciones_armario(self, casa_id, Opcion, refrescar=None):
        """En el armario de una casa (mochila.py): llevar sus armas al armero de la banda, y traerlas."""
        p = self.p
        if not activo(p):
            return []
        a = p.almacen(casa_id)

        def llevar(ident):
            def g():
                m_ = a["armas"].pop(ident, None)
                if m_ is None:
                    return
                self.meter(ident, 1, int(m_.get("cargador", 0)) + int(m_.get("reserva", 0)), quien=tr("tu armario"))
                p.app.decir(tr("Llevas {arma} al armero de la banda, con sus balas.").format(arma=self.nombre_arma(ident)), True)
                if refrescar:
                    refrescar()
            return g

        def traer(ident):
            def g():
                if ident in a["armas"] or not self.sacar(ident):
                    return
                st = self.j.arsenal
                balas = min(int(st.municion.get(ident, 0)), AJ.entero("balas_por_arma"))
                st.municion[ident] = int(st.municion.get(ident, 0)) - balas
                a["armas"][ident] = {"cargador": 0, "reserva": balas}
                p.app.decir(tr("Traes del armero {arma} al armario, con {b} balas.").format(arma=self.nombre_arma(ident), b=balas), True)
                if refrescar:
                    refrescar()
            return g
        ops = [Opcion(tr("Llevar al armero de la banda: {arma}").format(arma=self.nombre_arma(i)), llevar(i), ayuda=tr("Deja esta arma en el armero de la banda para que la usen los tuyos.")) for i in list(a["armas"]) if self.usable(i)]
        ops += [Opcion(tr("Traer del armero de la banda: {arma}").format(arma=self.nombre_arma(i)), traer(i), ayuda=tr("Coge para ti esta arma del armero de la banda.")) for i, n in sorted(self.j.arsenal.armas.items())
                if n and i not in a["armas"]]
        return ops

    def opciones_banda(self, Opcion):
        """La entrada del armero en el menú de tu banda (menus_banda.py)."""
        if not activo(self.p):
            return []
        return [Opcion(lambda: tr("El armero de la banda: {n} armas").format(n=self.total()), self.menu_armero,
                       ayuda=tr("Las armas y la munición de tu banda: dejar las tuyas, coger una y ver lo que hay. Lo que lleva cada uno se elige en su ficha."))]

    def opciones_miembro(self, f, Opcion, hecho):
        """En su ficha (golpes.menu_miembro): su equipo y darle armas del armero."""
        if not activo(self.p):
            return []
        return [Opcion(lambda: self.equipo_txt(f) + tr(" Intro para cambiarlo"), lambda: self.menu_equipo(f, hecho),
                       ayuda=tr("Su arma principal y su secundaria, del armero de la banda. Sin ninguna, sale con la de siempre."))]

    def menu_equipo(self, f, hecho=None):
        p, app = self.p, self.p.app

        def poner(ident, cual):
            def g():
                t = self.dar(f, ident, cual)
                app.cerrar(m)
                if hecho:
                    hecho(t)
                else:
                    app.decir(t, True)
            return g

        def retirar(cual):
            def g():
                t = self.quitar(f, cual)
                app.cerrar(m)
                app.decir(t, True)
            return g

        ops = [Opcion(self.equipo_txt(f), ayuda=tr("Lo que lleva ahora este miembro de tu banda: armas, chaleco y munición."))]
        for cual, que in (("pri", tr("principal")), ("sec", tr("secundaria"))):
            for ident, n in sorted(self.j.arsenal.armas.items()):
                if n and self.usable(ident):
                    ops.append(Opcion(tr("Como {que}: {arma}, hay {n}").format(que=que, arma=self.nombre_arma(ident), n=n), poner(ident, cual),
                                      ayuda=tr("La saca del armero. Si ya llevaba una ahí, vuelve al armero.")))
            if self.equipo(f["id"]).get(cual):
                ops.append(Opcion(tr("Quitarle la {que}").format(que=que), retirar(cual), ayuda=tr("Vuelve al armero.")))
        if len(ops) == 1:
            ops.append(Opcion(tr("No hay armas en el armero"), ayuda=tr("Deja las tuyas desde el móvil, en Tu banda, El armero, o tráelas de tu taller de armas.")))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
        m = Menu(app, tr("El equipo de {n}").format(n=f["n"]), ops)
        app.abrir(m)

    # ------------------------------------------------------------------ J y Mayúsculas J con uno de los tuyos
    def _ficha(self, a):
        fid = getattr(a, "bid", None)
        return next((f for f in self.p.banda_fichas() if f["id"] == fid), None) if fid is not None and hasattr(self.p, "banda_fichas") else None

    def tuyo_al_lado(self, metros=3.0):
        x, y = self.p.pos()
        cerca = [a for a in self.p.personas if a.tipo == "aliado" and not a.muerto and getattr(a, "de_banda", False) and a.dist(x, y) <= metros]
        return min(cerca, key=lambda a: a.dist(x, y)) if cerca else None

    def hablar_tuyo(self):
        """J sin nadie más con quien hablar: si tienes al lado a alguien de tu banda, su menú. True si lo abre."""
        a = self.tuyo_al_lado()
        if a is None:
            return False
        self.menu_uno(a)
        return True

    def menu_uno(self, a):
        p, app = self.p, self.p.app
        f = self._ficha(a)
        n = (getattr(a, "nombre", "") or tr("Uno de los tuyos")).split(",")[0]

        def y_cierra(g):
            def h():
                app.cerrar(m)
                g()
            return h

        def esperar():
            a.espera = (a.x, a.y)
            p.son("orden_acompanantes", cat="interfaz", vol=0.7)
            p.decir(AJ.frase("frases_espera", n=n), True)

        def venir():
            a.espera = None
            p.son("orden_acompanantes", cat="interfaz", vol=0.7)
            p.decir(AJ.frase("frases_viene", n=n), True)

        def a_casa():
            if a in p.personas:
                p.personas.remove(a)
            p.decir(tr("{n} se va a casa. Vuelve cuando llames a los tuyos.").format(n=n), True)

        ops = []
        if f is not None and activo(p):
            ops.append(Opcion(lambda: self.equipo_txt(f) + tr(" Intro para cambiarlo"), lambda: self.menu_equipo(f), ayuda=tr("Su arma principal y su secundaria, del armero.")))
        if getattr(a, "espera", None) is None:
            ops.append(Opcion(tr("Espérame aquí"), y_cierra(esperar), ayuda=tr("Se queda donde está mientras los demás siguen contigo.")))
        else:
            ops.append(Opcion(tr("Ven conmigo"), y_cierra(venir), ayuda=tr("Deja de esperar y vuelve a tu lado.")))
        ops.append(Opcion(tr("Vete a casa"), y_cierra(a_casa), ayuda=tr("Deja de acompañarte. Sigue en tu banda.")))
        if f is not None:
            ops.append(Opcion(tr("Su ficha: hablar, invitarle, su tarea y su rango"), y_cierra(lambda: menu_miembro(p, f)), ayuda=tr("Lo mismo que desde el móvil, en Tu banda.")))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
        m = Menu(app, n, ops, intro=tr("Uno de los tuyos"))
        app.abrir(m)

    def opciones_viaje(self, Opcion, cerrar_y):
        """En Mayúsculas J: elegir a uno de los tuyos para darle una orden solo a él o a ella (foro_183c.menu_viaje)."""
        tuyos = [a for a in self.p.personas if a.tipo == "aliado" and not a.muerto and getattr(a, "de_banda", False)]
        if not tuyos:
            return []

        def elegir():
            app = self.p.app
            x, y = self.p.pos()
            ops = [Opcion(tr("{n}, a {d} metros").format(n=(getattr(a, "nombre", "") or "?").split(",")[0], d=int(a.dist(x, y))),
                          (lambda a=a: (app.cerrar(mm), self.menu_uno(a))), ayuda=tr("Un miembro de tu banda que está cerca. Intro para darle armas del armero o quitárselas.")) for a in sorted(tuyos, key=lambda a: a.dist(x, y))]
            ops.append(Opcion(tr("Volver"), lambda: app.cerrar(mm), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            mm = Menu(app, tr("¿A quién?"), ops)
            app.abrir(mm)
        return [Opcion(tr("Elegir a uno de los tuyos: {n}").format(n=len(tuyos)), cerrar_y(elegir),
                       ayuda=tr("Una orden solo para esa persona: que espere o que venga, su arma, que se vaya a casa o su ficha."))]


def opciones(lista_p, Depende=None):
    return [*_opcion_armas(lista_p), lista_p("arsenal_recarga", tr("Los tuyos recargan del armero"),
            {"armero": tr("sí, y lo dicen"), "callado": tr("sí, sin decirlo"), "no": tr("no, solo lo que llevan")},
            tr("Con las armas de tu banda con munición: al darle un arma de fuego a uno de los tuyos, se lleva del armero el cargador lleno y {n} cargadores más, "
               "dispara lo que lleva y recarga entre cargador y cargador. Con sí, y lo dicen, que es lo de serie, cuando se le acaba lo que lleva recarga del armero "
               "de la banda, que es de donde se gasta, y se dice cuántas coge y cuántas quedan; así usan toda la munición que dejas en el armero. Con sí, sin decirlo, "
               "igual pero sin avisar. Con no, solo usan lo que se llevaron al darles el arma: cuando se les acaba, lo dicen y pasan a la secundaria. Al quitarle el "
               "arma, lo que le quede vuelve al armero. Cuántos cargadores se llevan, en el editor de mods.").format(n=AJ.entero("cargadores_lleva")),
            depende=Depende("arsenal_banda", cuando=lambda c: c["arsenal_banda"] == "municion") if Depende else None)]


def _opcion_armas(lista_p):
    return [lista_p("arsenal_banda", tr("Las armas de tu banda"),
                    {"municion": tr("cada uno con la suya, con munición"), "sin_municion": tr("cada uno con la suya, sin gastar munición"), "no": tr("como antes")},
                    tr("Tu banda tiene un armero, en el móvil, en Tu banda: dejas tus armas con sus balas, las de tu taller de armas van allí, y coges las que quieras. "
                       "En la ficha de cada uno le das un arma principal y una secundaria; sin ninguna, sale con la de siempre. Pelean con su arma de verdad, con su "
                       "daño, su alcance y su sonido. Con J, con uno de los tuyos al lado, su menú; con Mayúsculas J, Elegir a uno de los tuyos. Con munición, que es lo de "
                       "serie, se llevan balas del armero, recargan y, sin balas, pasan a la secundaria; sin gastar munición, las balas no se acaban; como antes, sacan un arma "
                       "al azar y no hay armero."))]
