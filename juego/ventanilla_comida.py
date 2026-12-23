"""Pedir comida desde el coche (opción «ventanilla_comida», encendida de serie): en unos pocos sitios de comida, los que
tienen el campo «ventanilla» en los datos, paras al lado, pulsas Intro y te atienden sin bajarte.

Se pide como en una tienda: Intro o la flecha derecha añade una cosa de la carta y la izquierda la quita; se paga todo de
una vez y te lo dan en una bolsa. Lo que pides va con lo que llevas encima (compra.py): te lo comes allí mismo o cuando
quieras, desde el móvil, en Inventario, y caduca al día siguiente. En un servidor va igual, porque cada uno paga lo suyo.
"""
from .i18n import tr
from .ajustes import Ajustes, quien_es
from .compra import AJ as AJ_COCINA, MenuCesta
from .formato import euros
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar
from . import menus_lugar as ML

AJ = Ajustes("ventanilla_comida", {"aguanta_dias": 1, "recargo_pct": 0}, {
    "frases_saludo": [tr("«Buenas, dime qué te pongo», dice una voz por el altavoz."), tr("Se abre la ventanilla: «¿Qué va a ser?».")],
    "frases_servir": [tr("Sale un brazo con la bolsa, todavía caliente: «Que aproveche».")],
    "sonidos_abrir": ["altavoz_ventanilla"], "sonidos_dar": ["caja"], "sonidos_cerrar": ["ventanilla_sube"],
}, cero=("aguanta_dias", "recargo_pct"))


@registrar
class VentanillaComida(Subsistema):
    nombre = "ventanilla_comida"

    def atiende(self, l):
        """¿Ese sitio te sirve ahora sin bajarte? Al volante de algo que ruede."""
        v = self.j.veh
        return bool(self.p.cfg["ventanilla_comida"]) and v is not None and bool(l.get("ventanilla")) and not v.modelo.get("vuela") and not v.modelo.get("barco") \
            and ML.carta_de(self.p, l) is not None

    def anuncio(self, l):
        """Lo que se añade al nombre del sitio al llegar en coche."""
        return tr(" Tiene ventanilla: para y pulsa Intro para pedir sin bajarte.") if self.atiende(l) else ""

    def precio(self, l, plato):
        return max(1, int(int(plato["precio"]) * ML.factor_comida(self.p, l) * (1.0 + AJ("recargo_pct") / 100.0)))

    def lote(self, l, plato, n):
        """Lo pedido, como lo que se lleva encima."""
        d = {"plato": f"ventanilla_{l.id}_{plato.get('id') or plato['nombre']}", "nombre": plato["nombre"], "n": n, "cad": self.p.dia + AJ.entero("aguanta_dias"), "fuera": True}
        for k in ("hambre", "sed", "salud", "animo", "cafeina"):
            if plato.get(k):
                d[k] = plato[k]
        if plato.get("tipo") == "bebida":
            d["bebida"] = True
        return d

    # ------------------------------------------------------------------ pedir
    def abrir(self, l):
        """La ventanilla. El coche tiene que estar parado."""
        p, app = self.p, self.p.app
        if abs(self.j.veh.vel) > 3:
            app.decir(tr("Detén el vehículo primero."), True)
            return
        app.son(AJ.sonido("sonidos_abrir"))
        carta, pedido = ML.carta_de(p, l), {}

        def cuantas():
            return sum(pedido.values())

        def total():
            return sum(self.precio(l, carta[i]) * n for i, n in pedido.items())

        def resumen():
            n = cuantas()
            return tr("Tu pedido: nada todavía") if not n else tr("Tu pedido: {n} cosa, {e}").format(n=n, e=euros(total())) if n == 1 \
                else tr("Tu pedido: {n} cosas, {e}").format(n=n, e=euros(total()))

        def mover(i):
            def f(d=1):
                nombre = carta[i]["nombre"]
                if d > 0 and cuantas() >= p.encima_cabe():
                    app.son("error")
                    app.decir(tr("No puedes llevar más cosas encima: caben {n}.").format(n=AJ_COCINA.entero("capacidad_encima")), True)
                    return
                if d < 0 and not pedido.get(i):
                    app.son("menu_borde")
                    app.decir(tr("De eso no has pedido."), True)
                    return
                pedido[i] = pedido.get(i, 0) + d
                if not pedido[i]:
                    del pedido[i]
                app.son("cesta", tono=1.0 if d > 0 else 0.8)
                m.refrescar(False)
                app.decir((tr("Añades {c}.") if d > 0 else tr("Quitas {c}.")).format(c=nombre.lower()) + " " + resumen() + ".", True)
            return f

        def texto(i):
            def f():
                t = tr("{nombre}: {e}").format(nombre=carta[i]["nombre"], e=euros(self.precio(l, carta[i])))
                return t + (tr(". Pides {n}").format(n=pedido[i]) if pedido.get(i) else "")
            return f

        def pagar():
            if not p.pagar(total()):
                return
            lotes = [self.lote(l, carta[i], n) for i, n in pedido.items()]
            pedido.clear()
            suyos = [p._meter(self.j.encima, x) for x in lotes]
            app.son(AJ.sonido("sonidos_dar"))
            app.pila.remove(m)                                   # se cambia un menú por otro, sin volver a leer lo de debajo
            self._bolsa(suyos)

        def vaciar():
            pedido.clear()
            m.refrescar(False)
            app.son("cesta", tono=0.8)
            app.decir(tr("Empiezas el pedido de nuevo."), True)

        def ops():
            lista = [Opcion(texto(i), mover(i), ajuste=mover(i), callado=True,
                            ayuda=ML._que_quita(p, c) + " " + tr("Intro o flecha derecha pide una; flecha izquierda la quita.")) for i, c in enumerate(carta)]
            if pedido:
                lista.append(Opcion(tr("Pagar el pedido: {e}").format(e=euros(total())), pagar, callado=True,
                                    ayuda=tr("Pagas y te lo dan en una bolsa por la ventanilla. Te lo comes ahora o te lo guardas.")))
                lista.append(Opcion(tr("Empezar el pedido de nuevo"), vaciar, callado=True, ayuda=tr("Quita todo lo que has pedido.")))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Sigues tu camino. También sirve Escape."))]

        m = _Ventanilla(app, lambda: tr("La ventanilla de {n}. {r}").format(n=l.nombre, r=resumen()), ops, intro=quien_es(AJ.frase("frases_saludo")))
        app.abrir(m)

    def _bolsa(self, lotes):
        """Con la bolsa en la mano: comer algo ya o guardarlo."""
        p, app = self.p, self.p.app

        def comer(lote):
            def f():
                txt = p.comer_lote(self.j.encima, lote)
                if not txt:
                    return
                if any(x is lote for x in self.j.encima):
                    m.refrescar(False)
                else:
                    lotes.remove(lote)
                    if not lotes:
                        app.cerrar(m)
                    m.refrescar(False)
                app.decir(txt, True)
            return f

        def ops():
            return [Opcion(lambda x=x: tr("Beber ahora: {t}").format(t=p.lote_txt(x)) if x.get("bebida") else tr("Comer ahora: {t}").format(t=p.lote_txt(x)), comer(x), callado=True,
                           ayuda=tr("Te lo tomas ya, sin bajarte.")) for x in lotes] \
                + [Opcion(tr("Guardarlo para luego"), lambda: app.cerrar(m),
                          ayuda=tr("Lo llevas encima: se come desde el móvil, en Inventario, antes de que caduque."))]
        m = Menu(app, tr("Tu bolsa"), ops)
        m.antes = quien_es(AJ.frase("frases_servir"))
        app.abrir(m)


class _Ventanilla(MenuCesta):
    """El menú de la ventanilla, que suena al cerrarse."""

    def cerrado(self):
        self.app.son(AJ.sonido("sonidos_cerrar"))


def opciones(si_no, lista_p, D):
    return [si_no("ventanilla_comida", tr("Pedir comida desde el coche"),
                  tr("Con sí, que es lo de serie, en unos pocos sitios de comida hay ventanilla: al llegar en coche o en moto se dice, y parando y pulsando Intro pides varias cosas de la "
                     "carta, pagas una vez y te las dan sin bajarte. Te las comes allí mismo o las llevas encima, en el Inventario del móvil, hasta el día siguiente. "
                     "Con no, hay que bajarse y entrar, como en los demás."))]
