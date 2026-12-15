"""Las pantallas de la grada del Estadio Municipal (grada.py): el partido visto desde la grada, con la vuvuzela (V) y el menú
de la grada (G) para lanzar algo al campo o montar un altercado, y la vuvuzela en la puerta del estadio.

La escena del partido es la de siempre (ciudad_viva.Escena), con dos teclas más; con el mando, el gatillo izquierdo y el
botón superior derecho (mando.GRADA). Si seguridad te echa, la escena se acaba ahí, como si te fueras antes.
"""
import pygame

from . import ayuda as A, grada as G, mando
from .ciudad_viva import Escena
from .ajustes import quien_es
from .i18n import tr
from .formato import euros
from .menus import Menu, Opcion


class Grada(Escena):
    """Un partido del Atlético visto desde la grada del estadio."""
    botones_mando = mando.GRADA

    def __init__(self, p, titulo, compania=None, rival="", al_acabar=None):
        super().__init__(p, titulo, al_acabar=al_acabar)
        self.compania = list(compania or [])
        self.n_comp = self.compania[0]["nombre"] if self.compania else ""
        self.rival = rival
        self.molestia = 0.0                      # lo que molesta la vuvuzela a los de al lado en este partido
        self.comp_molesto = False                # quien va contigo ya se ha cansado de la vuvuzela
        self.ultimo_momento = ("", "")           # (tipo, lado) de lo último que ha pasado en el campo
        self.expulsado = False

    def actualizar(self, dt):
        antes = self.hechos
        super().actualizar(dt)
        if self.hechos > antes:
            G.pasa_momento(self)

    def tecla(self, ev):
        if not self.acabado and ev.key == pygame.K_v:
            return self.vuvuzela()
        if not self.acabado and ev.key == pygame.K_g:
            return self.menu_grada()
        return super().tecla(ev)

    def ayuda(self):
        md = getattr(self.app, "mando", None)
        if md is not None:
            return md.lineas_teclas(A.TECLAS_GRADA, self.botones_mando)
        return ". ".join(f"{tecla}: {que}" for tecla, que in A.TECLAS_GRADA) + "."

    # ------------------------------------------------------------------ la vuvuzela
    def vuvuzela(self):
        p = self.p
        if G.vuvuzela_grado(p) == "no":
            self.app.son("error")
            return self.app.decir(tr("En el estadio no hay vuvuzelas: está quitado en Opciones."), True)
        if not G.tiene_vuvuzela(p):
            self.app.son("error")
            return self.app.decir(tr("No llevas vuvuzela. La venden en la puerta del estadio, antes de entrar."), True)
        self.son("vuvuzela", vol=0.9)
        self.decir(G.tocar(p, self), True)

    # ------------------------------------------------------------------ el menú de la grada
    def menu_grada(self):
        p, app = self.p, self.app
        ops = []
        if G.tiene_vuvuzela(p):
            ops.append(Opcion(tr("Tocar la vuvuzela"), lambda: (app.cerrar(m), self.vuvuzela()),
                              ayuda=tr("Un bocinazo. Cada toque molesta un poco a los de al lado; en un gol del Atlético no molesta a nadie. También con la V.")))
        if G.broncas(p) != "no":
            ops.append(Opcion(tr("Lanzar algo al campo"), lambda: self._menu_bronca("lanzar", m),
                              ayuda=tr("Si te ve seguridad, te echan del estadio, y según Opciones te prohíben volver, te multan o te queda un antecedente.")))
            ops.append(Opcion(tr("Montar un altercado en la grada"), lambda: self._menu_bronca("altercado", m),
                              ayuda=tr("Te puedes llevar un golpe. Si te ve seguridad, te echan del estadio, y según Opciones te prohíben volver, te multan o te queda un antecedente.")))
        if not ops:
            app.son("error")
            return app.decir(tr("Desde la grada solo queda ver el partido. La vuvuzela se compra en la puerta; las broncas están quitadas en Opciones."), True)
        ops.append(Opcion(tr("Volver al partido"), lambda: app.cerrar(m), ayuda=tr("Como Escape.")))
        m = Menu(app, tr("La grada"), ops)
        app.abrir(m)
        return m

    def _menu_bronca(self, que, previo):
        p, app = self.p, self.app
        lista = G.objetos(p) if que == "lanzar" else G.altercados(p, self.rival)

        def hacer(gravedad, texto):
            def f():
                app.cerrar(m)
                if previo in app.pila:
                    app.cerrar(previo)
                self.son("estadio_lanzamiento" if que == "lanzar" else "estadio_altercado", vol=0.9)
                dicho, pillado = G.bronca(p, self, gravedad, que, texto)
                if pillado:
                    self.expulsar(dicho)
                else:
                    self.decir(dicho, True)
            return f
        grave = tr("Grave: es más fácil que te vean, y con consecuencias normales ya hay multa.")
        ops = [Opcion(texto[:1].upper() + texto[1:], hacer(g, texto), callado=True, ayuda=grave if g >= 2 else tr("Leve: lo más fácil es que nadie se fije."))
               for g, texto in lista]
        ops.append(Opcion(tr("Mejor no"), lambda: app.cerrar(m), ayuda=tr("Como Escape.")))
        m = Menu(app, tr("Qué lanzas al campo") if que == "lanzar" else tr("Qué haces"), ops)
        app.abrir(m)
        return m

    def expulsar(self, texto):
        """Seguridad te saca del estadio: la escena se acaba como si te fueras antes, con lo que ha pasado."""
        if self.acabado:
            return
        self.expulsado = True
        if self.al_salir:
            self.al_salir()
        self.final = texto
        self._cerrar()


# ====================================================================== en el estadio y en la taquilla
def opciones_estadio(p, refrescar=None):
    """En el menú del estadio: la vuvuzela del vendedor de la puerta, si se vende y no la tienes."""
    if G.vuvuzela_grado(p) == "no":
        return []
    if G.tiene_vuvuzela(p):
        return [Opcion(tr("Llevas tu vuvuzela"), ayuda=tr("Durante el partido, la V la toca y la G abre el menú de la grada. Si molestas mucho, te la quitan."))]
    precio = G.precio_vuvuzela(p)

    def comprar():
        if G.comprar_vuvuzela(p) and refrescar:
            refrescar()
    texto = tr("Comprar una vuvuzela al vendedor de la puerta: {euros}").format(euros=euros(precio)) if precio else tr("Coger una vuvuzela del vendedor de la puerta")
    return [Opcion(texto, comprar, callado=True,
                   ayuda=tr("Para tocarla durante el partido con la V. Cada toque molesta un poco a los de al lado: si te pasas, se quejan, te avisa seguridad y te la quitan."))]


def vetado(p):
    """Si tienes prohibida la entrada, lo dice con su sonido y devuelve True."""
    t = G.vetado_txt(p)
    if not t:
        return False
    p.app.son("error")
    p.app.decir(quien_es(t), True)
    return True


def lado_tarjeta(p, rng):
    """A quién le sacan la tarjeta: «p» al Atlético, «r» al rival. Sin la opción de los lados, como antes, a nadie en concreto."""
    if not G.lados(p):
        return ""
    return "r" if rng.random() < 0.5 else "p"
