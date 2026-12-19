"""La ropa gastada: renovarla, arreglarla, tirarla o donarla. Opción «ropa_arreglos» (Opciones, Vida, reputación y
consecuencias, junto a «Ropa sucia y olor») para lo de zurcir y la costurera; lo demás va siempre con tu armario.

Con «Ropa sucia y olor», la ropa que llevas se gasta con los días y con cada lavado (vida_sigue.py). Para que lo que te
echan en cara tenga arreglo:

- En la tienda de ropa, lo que ya es tuyo y está gastado se puede comprar otra vez, nuevo: pagas su precio, estrenas la
  prenda y la gastada se queda en el contenedor de ropa usada de la tienda. Sin gastar, te la pones gratis, como siempre.
- En casa, en «Tu ropa», «Arreglar o deshacerte de tu ropa»: zurcirla tú (gratis, una hora; tapa lo más gastado, pero no
  la deja nueva) y tirar a la basura lo que ya no quieres (lo que llevas puesto no: antes te cambias).
- En las tiendas de ropa con arreglos de costura (la sastrería...), pagando: la dejan casi como nueva.
- Donar lo que no usas, también la ropa que se les ha quedado pequeña a tus hijos: en el comedor social, en el banco de
  alimentos y en el contenedor de ropa usada de las tiendas de ropa. No da dinero; da un poco de ánimo, una vez al día.

Lo que se guarda: el desgaste de cada prenda sigue en j.mente["ropa"] (vida_sigue.py), y lo que tienes, en tu vestuario
(vestuario.py). Los números y las frases, en los datos (mente_vida.json, sección ropa_olor) y en el editor. En un
servidor en línea no hay ropa que se gaste, ni nada de esto.
"""
from .i18n import tr
from .ajustes import quien_es
from .formato import euros
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from . import vestuario
from . import vida_sigue as VS
from .vida_sigue import AJR

CLASES = ("prendas", "calzado", "complementos")


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


@registrar
class RopaUsada(Subsistema):
    nombre = "ropa_usada"

    # ------------------------------------------------------------------ el estado
    def arreglos(self):
        return bool(self.p.cfg["ropa_arreglos"]) and VS.ropa_activa(self.p)

    def desgaste(self, nombre):
        """Lo gastada que está una prenda tuya (0 nueva, 100 deshecha)."""
        e = self.p.mv()["ropa"].get(str(nombre or "").lower())
        return _num(e.get("g")) if isinstance(e, dict) else 0.0

    def _ficha(self, nombre):
        r = self.p.mv()["ropa"]
        clave = str(nombre or "").lower()
        e = r.get(clave)
        if not isinstance(e, dict):
            e = r[clave] = {"m": {}, "g": 0.0}
        return e

    def para_renovar(self, nombre):
        """¿Está tan gastada que tiene sentido comprar otra igual?"""
        return VS.ropa_activa(self.p) and self.desgaste(nombre) >= AJR("renovar_desde")

    def estado_txt(self, nombre):
        g = self.desgaste(nombre)
        if not VS.ropa_activa(self.p) or g < AJR("renovar_desde"):
            return ""
        return tr("con mucho desgaste") if g >= AJR("gastada") else tr("con algo de desgaste")

    # ------------------------------------------------------------------ renovar en la tienda
    def renovar(self, cosa):
        """Comprar otra vez una prenda tuya gastada: la nueva sustituye a la vieja. Devuelve (hecho, frase)."""
        p = self.p
        if not p.pagar(int(_num(cosa.get("precio"), 0))):
            return False, ""
        self.p.mv()["ropa"][cosa["nombre"].lower()] = {"m": {}, "g": 0.0}
        p.son("caja", cat="interfaz")
        if cosa.get("animo"):
            p.cambiar_animo(int(cosa["animo"]))
        txt = vestuario.poner_prenda(p, cosa)
        return True, quien_es(AJR.frase("frases_renovar", prenda=cosa["nombre"].lower())) + " " + txt

    def menu_renovar(self, cosa, refrescar):
        """En la tienda, al elegir algo tuyo que está gastado: ponértelo así o comprarlo nuevo."""
        app = self.p.app

        def poner():
            app.cerrar(m)
            app.son("menu_ok")
            app.decir(vestuario.poner_prenda(self.p, cosa) + " " + self.p.aspecto_txt(), True)
            refrescar()

        def nueva():
            ok, txt = self.renovar(cosa)
            if ok:
                app.cerrar(m)
                app.decir(txt + " " + self.p.aspecto_txt(), True)
                refrescar()
        m = Menu(app, tr("{n}. La prenda que ya tienes va {e}").format(n=cosa["nombre"], e=self.estado_txt(cosa["nombre"])), [
            Opcion(tr("Comprar una nueva: {e}").format(e=euros(int(_num(cosa.get("precio"), 0)))), nueva,
                   ayuda=tr("Estrenas la prenda: la gastada se queda en el contenedor de ropa usada de la tienda.")),
            Opcion(tr("Ponerte la tuya, gratis"), poner, ayuda=tr("Te pones la que ya tienes, tal como está.")),
            Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))])
        app.abrir(m)

    # ------------------------------------------------------------------ arreglar
    def zurcir(self, nombre):
        """En casa: gratis, una hora. Tapa lo más gastado, pero no la deja nueva. Devuelve la frase."""
        p = self.p
        e = self._ficha(nombre)
        g = _num(e.get("g"))
        if g < AJR("zurcir_desde") or g <= AJR("zurcir_minimo"):
            return tr("No le hace falta: un zurcido ahora no se notaría.")
        e["g"] = max(AJR("zurcir_minimo"), g - AJR("zurcir_casa"))
        p.son(AJR.sonido("sonidos_zurcir"), cat="interfaz", vol=0.5)
        if AJR("zurcir_horas"):
            p.pasar_horas(AJR("zurcir_horas"))
        return quien_es(AJR.frase("frases_zurcir", prenda=nombre))

    def precio_arreglo(self, nombre):
        pr = vestuario.prenda(self.p, nombre) or {}
        return max(AJR.entero("arreglo_precio_min"), int(round(_num(pr.get("precio"), 0) * AJR("arreglo_pct") / 100.0)))

    def arreglar(self, nombre):
        """En una tienda con arreglos de costura, pagando: casi como nueva. Devuelve (hecho, frase)."""
        p = self.p
        e = self._ficha(nombre)
        g = _num(e.get("g"))
        if g <= AJR("arreglo_minimo"):
            return False, tr("Está bien así: no le hace falta ningún arreglo.")
        if not p.pagar(self.precio_arreglo(nombre)):
            return False, ""
        e["g"] = max(AJR("arreglo_minimo"), g - AJR("arreglo_sastre"))
        p.son(AJR.sonido("sonidos_arreglo"), cat="interfaz", vol=0.6)
        p.pasar_horas(1)
        return True, quien_es(AJR.frase("frases_arreglo", prenda=nombre))

    # ------------------------------------------------------------------ deshacerse
    def puesto(self, clase, nombre):
        j = self.p.j
        if clase == "prendas":
            return j.ropa == nombre
        if clase == "calzado":
            return j.calzado == nombre
        return nombre in j.accesorios.values()

    def quitar(self, clase, nombre):
        """Saca algo de tu vestuario (tirarlo o donarlo). Lo puesto no: devuelve la frase del porqué, o ""."""
        if self.puesto(clase, nombre):
            return tr("Lo llevas puesto: antes ponte otra cosa.")
        v = vestuario.vestuario(self.p)
        if nombre in v[clase]:
            v[clase].remove(nombre)
        if clase == "prendas":
            self.p.mv()["ropa"].pop(str(nombre).lower(), None)
        return ""

    def tirar(self, clase, nombre):
        no = self.quitar(clase, nombre)
        if no:
            self.p.app.son("menu_borde")
            return no
        self.p.son("basura_bolsa", cat="interfaz", vol=0.6)
        return quien_es(AJR.frase("frases_tirar", prenda=nombre.lower()))

    def donar(self, cosas):
        """Dona lo elegido [(clase, nombre)] y la ropa pequeña de tus hijos si va en la lista (clase «hijos»). Devuelve la frase."""
        p = self.p
        hechas = 0
        for clase, nombre in cosas:
            if clase == "hijos":
                hechas += self._donar_hijos()
            elif not self.quitar(clase, nombre):
                hechas += 1
        if not hechas:
            return tr("No hay nada que donar.")
        p.son(AJR.sonido("sonidos_donar"), cat="interfaz", vol=0.5)
        st = p.mv()
        if AJR("donar_animo") and st.get("donado_dia") != p.dia:
            st["donado_dia"] = p.dia
            p.cambiar_animo(AJR.entero("donar_animo"))
        return quien_es(AJR.frase("frases_donar"))

    def ropa_pequena_hijos(self):
        """[(hijo, [ids])]: la ropa del armario de cada hijo que ya no es de su edad."""
        rh = self.p.sis.ropa_hijos
        if not rh.activa():
            return []
        out = []
        for h in self.p.fam_hijos():
            suyas = {x["id"] for x in rh.de_su_edad(h)}
            viejas = [i for i in rh.ropa(h)["armario"] if i not in suyas]
            if viejas:
                out.append((h, viejas))
        return out

    def _donar_hijos(self):
        n = 0
        for h, viejas in self.ropa_pequena_hijos():
            arm = self.p.sis.ropa_hijos.ropa(h)["armario"]
            for i in viejas:
                arm.remove(i)
                n += 1
        return n

    # ------------------------------------------------------------------ los menús
    def _nombre(self, clase, nombre):
        x = vestuario.prenda(self.p, nombre) if clase == "prendas" else vestuario.calzado(self.p, nombre) if clase == "calzado" else vestuario.complemento(self.p, nombre)
        return (x or {}).get("nombre", nombre).lower()

    def _texto(self, clase, nombre, precio=None):
        partes = [self._nombre(clase, nombre).capitalize()]
        if clase == "prendas" and self.estado_txt(nombre):
            partes.append(self.estado_txt(nombre))
        if self.puesto(clase, nombre):
            partes.append(tr("lo llevas puesto"))
        if precio is not None:
            partes.append(euros(precio))
        return ", ".join(partes)

    def menu_casa(self):
        """En casa, desde «Tu ropa»: zurcir y tirar."""
        p, app = self.p, self.p.app
        v = vestuario.vestuario(p)

        def una(clase, nombre):
            def abrir():
                def zurcir():
                    app.decir(self.zurcir(nombre), True)
                    sub.refrescar(False)

                def tirar():
                    if not self.puesto(clase, nombre):
                        app.cerrar(sub)
                    app.decir(self.tirar(clase, nombre), True)
                    m.refrescar(False)

                def ops():
                    lista = []
                    if clase == "prendas" and self.arreglos() and self.desgaste(nombre) >= AJR("zurcir_desde"):
                        lista.append(Opcion(tr("Zurcir tú: gratis, una hora"), zurcir,
                                            ayuda=tr("Aguja e hilo en casa: tapa lo más gastado y la gente deja de notarlo, pero no queda nueva. "
                                                     "En la sastrería la dejan casi como nueva, pagando; en una tienda de ropa la compras otra vez.")))
                    lista.append(Opcion(tr("Tirar a la basura"), tirar,
                                        ayuda=tr("Deja de ser tuya. Si te sirve a otra persona, mejor dónala en el comedor social, en el banco de alimentos o en el "
                                                 "contenedor de ropa usada de una tienda de ropa. Lo que llevas puesto no se tira: antes te cambias.")))
                    lista.append(Opcion(tr("Volver"), lambda: app.cerrar(sub), ayuda=tr("Vuelve atrás. También sirve Escape.")))
                    return lista
                sub = Menu(app, lambda: self._texto(clase, nombre), ops)
                app.abrir(sub)
            return abrir

        def ops():
            lista = [Opcion(lambda c=c, n=n: self._texto(c, n), una(c, n), ayuda=tr("Intro para zurcir o tirar."))
                     for c in CLASES for n in list(v[c])]
            if not lista:
                lista.append(Opcion(tr("No tienes ropa guardada"), ayuda=tr("Lo que compras en las tiendas de ropa queda en tu vestuario.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            return lista
        m = Menu(app, tr("Arreglar o deshacerte de tu ropa"), ops,
                 intro=tr("Cada prenda con lo gastada que está. La gastada se zurce aquí, se arregla en la sastrería o se compra otra vez en una tienda de ropa"))
        app.abrir(m)

    def opcion_casa(self):
        """La opción de «Tu ropa» en casa, o [] en un servidor."""
        if self.p.en_servidor:
            return []
        return [Opcion(tr("Arreglar o deshacerte de tu ropa"), self.menu_casa,
                       ayuda=tr("Zurcir la ropa gastada, gratis, y tirar lo que ya no quieres. Lo que se puede aprovechar, mejor donarlo en el comedor social, en el banco "
                                "de alimentos o en el contenedor de ropa usada de las tiendas de ropa."))]

    def menu_donar(self):
        p, app = self.p, self.p.app
        v = vestuario.vestuario(p)

        def donar(cosas):
            def f():
                app.decir(self.donar(cosas), True)
                m.refrescar(False)
            return f

        def ops():
            lista = [Opcion(lambda c=c, n=n: self._texto(c, n), donar([(c, n)]), callado=True,
                            ayuda=tr("La dejas para quien la necesite. Lo que llevas puesto no: antes te cambias."))
                     for c in CLASES for n in list(v[c]) if not self.puesto(c, n)]
            pequenas = self.ropa_pequena_hijos()
            if pequenas:
                n = sum(len(x) for _, x in pequenas)
                lista.append(Opcion(tr("La ropa que se les ha quedado pequeña a tus hijos: {n} prendas").format(n=n), donar([("hijos", "")]), callado=True,
                                    ayuda=tr("Lo que ya no es de su edad. A otros niños les vendrá bien.")))
            if not lista:
                lista.append(Opcion(tr("No tienes nada que donar"), ayuda=tr("Lo que llevas puesto no se dona: antes te cambias.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            return lista
        m = Menu(app, tr("Donar ropa que ya no usas"), ops, intro=tr("No te dan dinero, pero ayuda a quien lo necesita"))
        app.abrir(m)

    def menu_arreglos(self, l):
        p, app = self.p, self.p.app
        v = vestuario.vestuario(p)

        def arreglar(n):
            def f():
                ok, txt = self.arreglar(n)
                if txt:
                    app.decir(txt, True)
                if ok:
                    m.refrescar(False)
            return f

        def ops():
            lista = [Opcion(lambda n=n: self._texto("prendas", n, self.precio_arreglo(n)), arreglar(n), callado=True,
                            ayuda=tr("Cosen, cambian lo roto y repasan las costuras: queda casi como nueva. Tarda una hora."))
                     for n in list(v["prendas"]) if self.desgaste(n) > AJR("arreglo_minimo")]
            if not lista:
                lista.append(Opcion(tr("Tu ropa no necesita arreglos"), ayuda=tr("Cuando se gaste, aquí te la arreglan.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            return lista
        m = Menu(app, tr("Arreglos de costura en {n}").format(n=l.nombre), ops, intro=tr("Tienes {d} euros").format(d=p.j.dinero))
        app.abrir(m)

    def opciones_lugar(self, l):
        """En los sitios que recogen ropa (donar) y en los que tienen arreglos de costura."""
        p = self.p
        if p.en_servidor or l is None:
            return []
        ops = []
        if getattr(l, "tipo", "") in AJR.lista("tipos_donar"):
            ops.append(Opcion(tr("Donar ropa que ya no usas"), self.menu_donar,
                              ayuda=tr("Lo que no llevas puesto, y la ropa que se les ha quedado pequeña a tus hijos. No da dinero; ayuda a quien lo necesita y te sube "
                                       "un poco el ánimo, una vez al día.")))
        if self.arreglos() and getattr(l, "id", None) in AJR.lista("lugares_arreglos"):
            ops.append(Opcion(tr("Arreglos de costura"), lambda: self.menu_arreglos(l),
                              ayuda=tr("Tu ropa gastada, casi como nueva, por una parte de lo que costó. En casa también la puedes zurcir, gratis, pero queda peor.")))
        return ops


def opciones(si_no, Depende):
    return [si_no("ropa_arreglos", tr("Arreglar la ropa gastada"),
                  tr("Con sí, que es lo de serie, la ropa que se gasta se zurce en casa, gratis y en una hora (tapa lo más gastado, pero no queda nueva), o se arregla "
                     "pagando en las tiendas de ropa con arreglos de costura, como la sastrería, donde queda casi como nueva. Con no, solo se renueva: en la tienda de ropa, "
                     "lo tuyo que está gastado se compra otra vez, nuevo. Siempre puedes tirar lo que ya no quieres, desde Tu ropa en casa, o donarlo en el comedor social, "
                     "en el banco de alimentos o en el contenedor de ropa usada de las tiendas de ropa. En un servidor en línea la ropa no se gasta."),
                  depende=Depende("ropa_olor", cuando=lambda c: c["ropa_olor"] != "no"))]
