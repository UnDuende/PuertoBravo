"""Los menús del contrabando pesado (contrabando_pesado.py): la mercancía de las bandas en la central de cargas, el retén de
la carretera, los cargamentos por avión en el almacén y la trastienda oculta de un negocio tuyo."""
from .contrabando_pesado import AJ
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion


def _decir(p, texto):
    if texto:
        p.app.decir(texto, True)


def _sospecha_txt(n):
    return (tr("Apenas levanta sospechas.") if n < 15 else tr("Levanta algunas sospechas.") if n < 35
            else tr("Levanta muchas sospechas: los retenes difíciles salen más."))


def _deudas(p, refrescar):
    cp = p.sis.contrabando

    def saldar(banda):
        def f():
            texto = cp.saldar(banda)
            _decir(p, texto)
            refrescar()
        return f
    return [Opcion(tr("Pagar a {banda} lo que le debes: {e}").format(banda=b, e=euros(n)), saldar(b),
                   ayuda=tr("Lo que te reclaman por la mercancía suya que se perdió. Hasta que lo pagues, no te dan más, y al pagarlo se fían algo más de ti."))
            for b, n in sorted(cp.deudas().items())]


# ====================================================================== la central de cargas
def opciones_central(p, l, refrescar):
    """Lo que añade el contrabando al menú de la central de cargas (menus_carretera.central)."""
    cp = p.sis.contrabando
    if not cp.activo("contrabando_trailer"):
        return []

    def abrir():
        def esconder(o):
            def f():
                texto = cp.esconder(o)
                if cp.alijo():
                    p.app.cerrar(m)
                _decir(p, texto)
                refrescar()
            return f

        def ops():
            out = [Opcion(lambda: cp.alijo_txt(), ayuda=tr("Lo que llevas escondido entre la carga, si llevas algo."))]
            if not cp.alijo():
                for o in cp.ofertas(l):
                    motivo = cp.motivo_banda(o["banda"])
                    out.append(Opcion(tr("{banda}: {nombre}. Te pagan {paga} al entregarla{motivo}").format(
                        banda=o["banda"], nombre=o["nombre"], paga=euros(o["paga"]), motivo=". " + motivo if motivo else ""), esconder(o),
                        ayuda=" ".join(x for x in (o["desc"], tr("Vale {valor}: si se pierde, es dinero de la banda.").format(valor=euros(o["valor"])),
                                                   _sospecha_txt(o["sospecha"]), tr("Va escondida con el encargo que llevas, hasta su destino.")) if x)))
            out += _deudas(p, lambda: m.refrescar(False))
            out += [Opcion(tr("Cómo funciona"), lambda: p.app.decir(AJ.frase("frases_explica"), True), ayuda=tr("Esconder, los retenes y la confianza de las bandas.")),
                    Opcion(tr("Volver"), lambda: p.app.cerrar(m))]
            return out
        m = Menu(p.app, tr("Mercancía de las bandas"), ops,
                 intro=tr("Lo que las bandas quieren mover hoy escondido en tu tráiler. Hace falta llevar un encargo cargado. F1 explica cada una"))
        p.app.abrir(m)
    return [Opcion(tr("Mercancía de las bandas"), abrir,
                   ayuda=tr("Las bandas te ofrecen esconder su mercancía entre la carga del encargo que llevas. Se cobra al descargar, pero por el camino puede haber retenes."))]


# ====================================================================== el retén
def reten(p, viaje=None, azar=None):
    """Te para un retén: en la carretera que conduces (`viaje`) o, si llegas de un salto, a la entrada de la localidad.
    Devuelve el menú, o None si no hay retenes en los datos."""
    cp = p.sis.contrabando
    extra = {} if azar is None else {"azar": azar}
    r = cp.elegir_reten(**extra)
    if r is None:
        return None
    app = p.app
    if viaje is not None:
        viaje.en_parada = -1
        viaje.vel = 0.0
        app.son("freno_aire", vol=0.5)
    app.son(r["sonido"], vol=0.6)
    estado = {"tipo": r["tipo"]}

    def fin(texto):
        app.cerrar(m)
        _decir(p, texto)

    def al_cerrar():
        if viaje is not None and viaje.en_parada == -1:
            viaje.salir_parada()

    def pagar(n):
        def f():
            ok, texto = cp.sobornar(n)
            if ok:
                fin(texto)
        return f

    def regatear():
        ok, texto = cp.regatear(r, **extra)
        if ok:
            fin(texto)
            return
        estado["tipo"] = "honrado"
        m.refrescar(False)
        _decir(p, texto + " " + tr("Decide: dejar que abran la caja, dar la vuelta, saltarte el retén o abandonar el tráiler."))

    def abrir(pct):
        return lambda: fin(cp.registro(pct, **extra)[1])

    def saltar():
        fin(cp.saltar(**extra)[1])

    def vuelta():
        app.cerrar(m)
        viaje.dar_la_vuelta()
        app.decir(AJ.frase("frases_vuelta"))

    def abandonar():
        app.cerrar(m)
        lugar = viaje.origen.nombre if viaje is not None else p.mundo.nombre
        if viaje is not None:
            viaje.parar_aqui()
        _decir(p, cp.abandonar(lugar))

    def ops():
        out = [Opcion(lambda: cp.alijo_txt(), ayuda=tr("Lo que llevas escondido entre la carga."))]
        tipo = estado["tipo"]
        if tipo == "barato":
            out += [Opcion(tr("Darle {e} con los papeles").format(e=euros(r["soborno"])), pagar(r["soborno"]),
                           ayuda=tr("Un billete doblado dentro del albarán. Con este agente suele bastar.")),
                    Opcion(tr("Enseñarle solo los papeles"), abrir(AJ("registro_pct")),
                           ayuda=tr("No pagas nada. Puede que eche un vistazo a la caja, y si lo encuentra, se acabó.")), ]
        elif tipo == "sospecha":
            out += [Opcion(tr("Pagarle lo que pide: {e}").format(e=euros(cp.pide(r))), pagar(cp.pide(r)),
                           ayuda=tr("Ha notado algo raro y quiere más que de costumbre. Pagando, te deja seguir.")),
                    Opcion(tr("Ofrecerle {e}, lo de siempre").format(e=euros(r["soborno"])), regatear,
                           ayuda=tr("Más barato, pero puede ofenderse y querer abrir la caja.")),
                    Opcion(tr("Enseñarle solo los papeles"), abrir(AJ("registro_sospecha_pct")),
                           ayuda=tr("No pagas nada, pero ya sospecha: lo más seguro es que abra la caja."))]
        else:
            out.append(Opcion(tr("Dejar que abran la caja"), abrir(AJ("registro_sospecha_pct")),
                              ayuda=tr("Con suerte, lo escondido no se ve entre la carga. Si lo encuentran, te lo requisan y te multan.")))
            if viaje is not None:
                out.append(Opcion(tr("Dar la vuelta antes de que abran"), vuelta,
                                  ayuda=tr("Vuelves al principio de la carretera con todo: la carga y lo escondido. El encargo sigue, y tendrás que intentarlo otra vez.")))
            out += [Opcion(tr("Saltarte el retén acelerando"), saltar,
                           ayuda=tr("Puede salir bien, y sigues con la policía buscándote, o pueden cerrarte el paso y encontrarlo todo. El tráiler se lleva un golpe.")),
                    Opcion(tr("Abandonar el tráiler y huir a pie"), abandonar,
                           ayuda=tr("Te escapas campo a través, pero pierdes el tráiler, el encargo y lo escondido, y la banda pierde su dinero."))]
        return out
    pista = {"barato": tr("Parece de los que se arreglan con poco."), "sospecha": tr("Ha notado algo raro: va a pedir más."),
             "honrado": tr("No va a aceptar dinero: tienes que decidir.")}[r["tipo"]]
    m = Menu(app, tr("Retén en la carretera"), ops, al_cerrar=al_cerrar, escapable=False,
             intro=" ".join(x for x in (AJ.frase("frases_reten"), r["texto"], pista) if x))
    app.abrir(m)
    return m


def tras_salto(p):
    """Al llegar de un salto por carretera con algo escondido: a veces hay un retén a la entrada."""
    if p.sis.contrabando.km_reten(1.0) is not None:
        return reten(p)
    return None


# ====================================================================== el almacén: los cargamentos por avión
def opciones_almacen(p, l, refrescar):
    """Lo que añade el avión al menú de tu almacén de contrabando (menus_imperio.contrabando)."""
    cp = p.sis.contrabando
    if not cp.activo("contrabando_avion"):
        return []
    app = p.app

    def abrir():
        motivo = cp.motivo_avion()
        if motivo:
            app.son("error")
            _decir(p, motivo)
            return

        def elegir(o):
            def f():
                motivo = cp.motivo_vuelo(o)
                if motivo:
                    app.son("error")
                    _decir(p, motivo)
                    return
                pista(o)
            return f

        def ops():
            out = []
            for o in cp.vuelos(l):
                motivo = cp.motivo_banda(o["banda"])
                out.append(Opcion(tr("{nombre}, de {banda}: {n} cajas, {k} para ti{motivo}").format(
                    nombre=o["nombre"], banda=o["banda"], n=o["cajas"], k=cp.parte(o), motivo=". " + motivo if motivo else ""), elegir(o),
                    ayuda=" ".join(x for x in (o["desc"], tr("Vale {valor}: si te pillan, es dinero de la banda.").format(valor=euros(o["valor"])),
                                               tr("Las cajas que son tuyas van a este almacén.")) if x)))
            if not out:
                out.append(Opcion(tr("Hoy no hay más vuelos"), ayuda=tr("Mañana habrá otros.")))
            out += _deudas(p, lambda: m.refrescar(False))
            out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return out
        m = Menu(app, tr("Cargamentos por avión"), ops, intro=tr("Cargamentos grandes que llegan de noche en un avión de carga. F1 explica cada uno"))
        app.abrir(m)

    def pista(o):
        def pagar(pago):
            def f():
                estado, texto = cp.despegar(o, pago)
                if estado == "no":
                    _decir(p, texto)
                    return
                app.cerrar(mp)
                if estado == "nuevo":
                    agente(o, pago, texto)
                    return
                _decir(p, texto)
                refrescar()
            return f
        mp = Menu(app, tr("Los agentes de la pista"), [
            Opcion(tr("Pagar {e}, generoso").format(e=euros(cp.precio_pista("generoso"))), pagar("generoso"),
                   ayuda=tr("Con todos contentos, el riesgo es muy pequeño y nadie nuevo se cuela en la guardia.")),
            Opcion(tr("Pagar {e}, lo normal").format(e=euros(cp.precio_pista("normal"))), pagar("normal"),
                   ayuda=tr("Lo de siempre. Hay algo de riesgo, y a veces está de guardia alguien que no conoces.")),
            Opcion(tr("No pagar a nadie"), pagar("nada"), ayuda=tr("Gratis, pero es muy probable que alguien hable.")),
            Opcion(tr("Dejarlo"), lambda: app.cerrar(mp), ayuda=tr("No sale ningún avión."))],
            intro=tr("Cuanto más pagas a los agentes de la pista, menos riesgo. El avión sale en cuanto elijas"))
        app.abrir(mp)

    def agente(o, pago, texto):
        def que(x):
            def f():
                app.cerrar(ma)
                _decir(p, cp.agente_nuevo(o, pago, x))
                refrescar()
            return f
        ma = Menu(app, tr("Un agente que no conoces"), [
            Opcion(tr("Pagarle {e}").format(e=euros(AJ.entero("avion_nuevo_pide"))), que("pagar"), ayuda=tr("Se calla, y el riesgo queda como lo pagaste.")),
            Opcion(tr("No pagarle"), que("no"), ayuda=tr("Te lo ahorras, pero el riesgo es el de no pagar a nadie.")),
            Opcion(tr("Que el avión dé la vuelta"), que("volver"), ayuda=tr("No se pierde nada, pero lo pagado no vuelve y la banda se fía algo menos."))],
            escapable=False, intro=texto)
        app.abrir(ma)
    return [Opcion(tr("Cargamentos por avión"), abrir,
                   ayuda=tr("Cuando una banda se fía de ti y ya has entregado cargamentos en tráiler, mueves cargamentos grandes por avión sobornando a los agentes de la pista."))]


# ====================================================================== la trastienda de un negocio tuyo
def opciones_negocio(p, l, refrescar):
    """Lo que añade la trastienda oculta al menú de un negocio tuyo (menus_lugar._negocio)."""
    cp = p.sis.contrabando
    if not cp.puede_trastienda(l):
        return []

    def hacer(f):
        def g():
            _decir(p, f())
            refrescar()
        return g
    if cp.trastienda(l) is None:
        return [Opcion(tr("Levantar una trastienda oculta: {e}").format(e=euros(AJ.entero("trastienda_precio"))), hacer(lambda: cp.construir(l)),
                       ayuda=tr("Una pared falsa con una trastienda detrás para guardar cajas de tu almacén de contrabando, donde las redadas del almacén no llegan. "
                                "Caben {n}. Alguna inspección puede dar con ella.").format(n=AJ.entero("trastienda_tope")))]
    lote = AJ.entero("trastienda_lote")
    return [Opcion(lambda: tr("Trastienda oculta: {n} cajas de {tope}. En el almacén hay {a}").format(n=cp.trastienda(l), tope=AJ.entero("trastienda_tope"), a=p.con()["cajas"]),
                   ayuda=tr("Lo que guardas aquí no lo encuentran las redadas del almacén. Para venderlo, súbelo antes al almacén.")),
            Opcion(tr("Esconder {n} cajas del almacén aquí").format(n=lote), hacer(lambda: cp.mover(l, lote)), ayuda=tr("Tu gente las trae del almacén.")),
            Opcion(tr("Llevar {n} cajas al almacén").format(n=lote), hacer(lambda: cp.mover(l, -lote)), ayuda=tr("Para venderlas desde el almacén."))]
