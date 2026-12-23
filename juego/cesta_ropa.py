"""La cesta de las tiendas de ropa: eliges varias prendas, pares de calzado y complementos (también lo táctico) y lo pagas
todo de una vez. Opción «cesta_ropa» (Opciones, Vida, reputación y consecuencias):

- «flechas», de serie: Intro compra y te pone la cosa al momento, como siempre, y la flecha derecha la echa a la cesta.
- «siempre»: Intro también la echa a la cesta.
- «no»: sin cesta.

De cada cosa cabe una, porque lo que compras es tuyo para siempre. Lo que ya es tuyo no se echa, salvo que esté gastado:
entonces se cambia por uno nuevo. La cesta es de la tienda en la que estás: no sale de ella ni se guarda en la partida.
"""
import pygame

from .i18n import tr
from .ajustes import Ajustes, quien_es
from .compra import MenuCesta
from .formato import euros
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar
from . import vestuario

MODOS = ("flechas", "siempre", "no")

AJ = Ajustes("cesta_ropa", {}, {
    "frases_echar": [tr("{cosa}, a la cesta.")],
    "frases_quitar": [tr("Dejas en su sitio {cosa}.")],
    "frases_pagar": [tr("Pagas {euros}. Todo en una bolsa: queda en tu vestuario.")],
    "frases_dejar": [tr("Dejas la cesta en la entrada y sales con las manos vacías.")],
})


class MenuTienda(Menu):
    """El menú de la tienda: al salir con algo en la cesta, pregunta antes."""
    cesta = None

    def _volver(self):
        if self.cesta.cosas:
            self.cesta.preguntar_salida(self)
        else:
            super()._volver()

    def tecla(self, ev):
        if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE) and self.cesta.cosas:
            self.app.son("menu_atras")
            self._volver()
        else:
            super().tecla(ev)


@registrar
class CestaRopa(Subsistema):
    nombre = "cesta_ropa"

    def __init__(self, p):
        super().__init__(p)
        self.cosas = []                                          # [(tipo, cosa)]: prenda, calzado o complemento

    def modo(self):
        v = self.p.cfg["cesta_ropa"]
        return v if v in MODOS else "flechas"

    def entrar(self):
        """Al abrir la tienda: una cesta vacía."""
        self.cosas = []

    # ------------------------------------------------------------------ lo que lleva
    def lleva(self, tipo, cosa):
        return any(t == tipo and c["nombre"] == cosa["nombre"] for t, c in self.cosas)

    def total(self):
        return sum(int(c.get("precio", 0) or 0) for _, c in self.cosas)

    def resumen(self):
        n = len(self.cosas)
        if not n:
            return tr("Tu cesta: vacía")
        return tr("Tu cesta: {n} cosa, {e}").format(n=n, e=euros(self.total())) if n == 1 else tr("Tu cesta: {n} cosas, {e}").format(n=n, e=euros(self.total()))

    def echar(self, tipo, cosa):
        """Echa una cosa a la cesta. Devuelve la frase."""
        app, ru = self.p.app, self.p.sis.ropa_usada
        nombre = cosa["nombre"]
        if self.lleva(tipo, cosa):
            app.son("menu_borde")
            return tr("Ya la llevas en la cesta. {r}.").format(r=self.resumen())
        if vestuario.es_tuyo(self.p, tipo, nombre) and not ru.para_renovar(nombre, vestuario.CLASE[tipo]):
            app.son("menu_borde")
            return tr("Ya es tuyo: no hace falta comprarlo otra vez.")
        self.cosas.append((tipo, cosa))
        app.son("cesta")
        return AJ.frase("frases_echar", cosa=nombre) + " " + self.resumen() + "."

    def quitar(self, tipo, cosa):
        """Devuelve una cosa a su sitio. Devuelve la frase."""
        app = self.p.app
        if not self.lleva(tipo, cosa):
            app.son("menu_borde")
            return tr("Eso no lo llevas en la cesta.")
        self.cosas = [(t, c) for t, c in self.cosas if not (t == tipo and c["nombre"] == cosa["nombre"])]
        app.son("cesta", tono=0.8)
        return AJ.frase("frases_quitar", cosa=cosa["nombre"].lower()) + " " + self.resumen() + "."

    def ajuste(self, tipo, cosa, refrescar):
        """Lo que hacen las flechas izquierda y derecha sobre una cosa de la tienda, o None sin cesta."""
        if self.modo() == "no":
            return None

        def f(d):
            txt = self.echar(tipo, cosa) if d > 0 else self.quitar(tipo, cosa)
            refrescar()
            self.p.app.decir(txt, True)
        return f

    # ------------------------------------------------------------------ pagar
    def pagar(self, poner=False):
        """Paga la cesta de una vez. Con poner, te lo pones todo. Devuelve la frase, o "" si no se ha pagado."""
        p, cosas, total = self.p, list(self.cosas), self.total()
        if not cosas or not p.pagar(total):
            return ""
        self.cosas = []
        animo, puesto = 0, []
        for tipo, cosa in cosas:
            vestuario.guardar(p, tipo, cosa)
            p.sis.ropa_usada.nueva(vestuario.CLASE[tipo], cosa["nombre"])
            animo += int(cosa.get("animo", 0) or 0)
            if poner:
                puesto.append(vestuario.PONER[tipo](p, cosa))
        if animo:
            p.cambiar_animo(animo)
        return quien_es(" ".join([AJ.frase("frases_pagar", euros=euros(total))] + puesto + ([p.aspecto_txt()] if poner else [])))

    # ------------------------------------------------------------------ los menús
    def menu(self, app, titulo, ops, intro=None):
        """El menú principal de la tienda, que pregunta al salir con algo en la cesta."""
        m = MenuTienda(app, titulo, ops, intro=intro)
        m.cesta = self
        return m

    def lista(self, app, titulo, ops, intro=None):
        """La lista de las prendas de un estilo: con las flechas se echan a la cesta sin releer la opción."""
        return (Menu if self.modo() == "no" else MenuCesta)(app, titulo, ops, intro=intro)

    def opcion(self, refrescar, vacia=True):
        """«Tu cesta», para el menú de la tienda y sus listas."""
        if self.modo() == "no" or not (vacia or self.cosas):
            return []
        return [Opcion(self.resumen, lambda: self.abrir(refrescar),
                       ayuda=tr("Lo que has echado a la cesta, para pagarlo todo de una vez. En cada lista de la tienda, la flecha derecha echa una cosa a la cesta y la "
                                "izquierda la devuelve."))]

    def abrir(self, refrescar=None):
        app = self.p.app

        def pagar(poner):
            def f():
                txt = self.pagar(poner)
                if txt:
                    app.cerrar(m)
                    if refrescar:
                        refrescar()
                    app.decir(txt, True)
            return f

        def quitar(tipo, cosa):
            def f(d=-1):
                if d < 0:
                    txt = self.quitar(tipo, cosa)
                    m.refrescar(False)
                    app.decir(txt, True)
            return f

        def vaciar():
            self.cosas = []
            app.son("cesta", tono=0.8)
            app.cerrar(m)
            if refrescar:
                refrescar()
            app.decir(tr("Vacías la cesta: cada cosa, a su sitio."), True)

        def ops():
            if not self.cosas:
                return [Opcion(tr("La cesta está vacía"), ayuda=tr("En cada lista de la tienda, la flecha derecha echa una cosa a la cesta."))]
            e = euros(self.total())
            return [Opcion(tr("Pagar todo y ponértelo: {e}").format(e=e), pagar(True), callado=True,
                           ayuda=tr("Pagas de una vez y te lo pones. Si llevas dos cosas de la misma clase, te quedas con la última puesta y la otra va a tu vestuario.")),
                    Opcion(tr("Pagar todo y guardarlo: {e}").format(e=e), pagar(False), callado=True,
                           ayuda=tr("Pagas de una vez y sigues con lo que llevas puesto. Lo nuevo te espera en tu vestuario, en Vestirte."))] \
                + [Opcion(tr("{nombre}: {e}").format(nombre=c["nombre"], e=euros(int(c.get("precio", 0) or 0))), quitar(t, c), ajuste=quitar(t, c), callado=True,
                          ayuda=tr("Con Intro o con la flecha izquierda la devuelves a su sitio.")) for t, c in self.cosas] \
                + [Opcion(tr("Vaciar la cesta"), vaciar, callado=True, ayuda=tr("Devuelves todo a su sitio, sin pagar nada."))]
        m = MenuCesta(app, lambda: self.resumen(), ops, intro=tr("Llevas {d}").format(d=euros(self.j.dinero)))
        app.abrir(m)

    def preguntar_salida(self, tienda):
        app = self.p.app

        def dejar():
            self.cosas = []
            app.cerrar(m)
            app.cerrar(tienda)
            app.decir(quien_es(AJ.frase("frases_dejar")), True)

        def ir_a_pagar():
            app.cerrar(m)
            self.abrir(lambda: tienda.refrescar(False))
        m = Menu(app, tr("Vas a salir con cosas en la cesta. {r}").format(r=self.resumen()), [
            Opcion(tr("Ver la cesta y pagar"), ir_a_pagar, ayuda=tr("Repasas lo que llevas y lo pagas todo de una vez.")),
            Opcion(tr("Dejar la cesta y salir"), dejar, ayuda=tr("No te llevas nada ni pagas nada.")),
            Opcion(tr("Seguir comprando"), lambda: app.cerrar(m), ayuda=tr("Vuelves a la tienda con la cesta como estaba."))])
        app.abrir(m)


def opciones(si_no, lista_p, D):
    return [lista_p("cesta_ropa", tr("La cesta de las tiendas de ropa"),
                    {"flechas": tr("con las flechas"), "siempre": tr("siempre"), "no": tr("no")},
                    tr("Para comprar varias prendas, pares de calzado y complementos y pagarlos de una vez. Con las flechas, que es lo de serie, Intro compra una cosa y te la "
                       "pone al momento, como siempre, y la flecha derecha la echa a la cesta; la izquierda la devuelve. Con siempre, Intro también la echa a la cesta. Con no, "
                       "no hay cesta. La cesta sale en el menú de la tienda, con lo que suma: ahí se paga todo, se quita una cosa o se vacía. Si sales con algo dentro, el "
                       "juego pregunta antes."))]
