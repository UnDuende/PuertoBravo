"""Los menús de los sitios del issue 156: la central de cargas (encargos y tráileres) y el parque de rampas."""
from .i18n import tr
from . import carretera as C, contenido, ficha_vehiculo, menus_contrabando, parque_rampas
from .formato import euros
from .menus import Menu, Opcion


def es_suyo(p, l):
    return C.es_central(l) or parque_rampas.es_suyo(l)


def menu_lugar(p, l):
    if C.es_central(l):
        return central(p, l)
    return p.sis.parque_rampas.menu(l)


def central(p, l):
    app, car = p.app, p.sis.carretera
    if not car.trailers():
        app.son("error")
        app.decir(f"{l.nombre}. " + ((contenido.fuera(p, "trailers") or tr("En un servidor en línea no hay encargos de carga.")) if car.en_linea()
                                     else tr("Con los tráileres quitados en Opciones, aquí no te dan trabajo.")), True)
        return

    def decir(texto):
        if texto:
            app.decir(texto, True)

    def aceptar(o):
        if C.es_trailer(p.j.veh):
            app.cerrar(m)
            decir(car.aceptar(o))
            return
        sub = Menu(app, tr("No llevas un tráiler"), [
            Opcion(tr("Coger un tráiler de la empresa y cargar: cobras {e}").format(e=euros(int(o["paga"] * C.AJT("empresa_pct") / 100.0))),
                   lambda: (app.cerrar(sub), app.cerrar(m), car.de_la_empresa(l), decir(car.aceptar(o, empresa=True))),
                   ayuda=tr("Te subes a uno de la central y cargas ahora mismo. Lo que se paga, a medias con la empresa.")),
            Opcion(tr("Dejarlo"), lambda: app.cerrar(sub), ayuda=tr("Vuelve con tu tráiler, al volante, y elige otra vez."))])
        app.abrir(sub)

    def comprar():
        decir(car.comprar(l))
        m.refrescar(False)

    def anular():
        decir(car.cancelar())
        m.refrescar(False)

    def ops():
        out = [Opcion(lambda: car.encargo_txt(), ayuda=tr("El encargo que llevas, si lo hay."))]
        if car.encargo():
            out.append(Opcion(tr("Anular el encargo: {e}").format(e=euros(C.AJT.entero("cancelar_multa"))), anular,
                              ayuda=tr("La carga se queda aquí y la central te cobra las molestias.")))
        else:
            for o in car.ofertas(l):
                out.append(Opcion(car.oferta_txt(o), lambda o=o: aceptar(o), ayuda=car.oferta_ayuda(o)))
        mo = C.modelo_trailer(p.datos)
        if mo is not None:
            out.append(Opcion(tr("Comprar un {nombre}: {e}").format(nombre=mo["nombre"], e=euros(C.AJT.entero("trailer_precio"))), comprar,
                              ayuda=ficha_vehiculo.ayuda_compra(p, mo)))
        out += menus_contrabando.opciones_central(p, l, lambda: m.refrescar(False))      # la mercancía de las bandas, escondida en el tráiler
        out += [Opcion(tr("Cómo funcionan los encargos"), lambda: app.decir(C.AJT.frase("frases_explica"), True),
                       ayuda=tr("Cargar, llevar la carga por carretera y descargar.")),
                Opcion(lambda: tr("Llevas {n} encargos entregados y {e} ganados, con {km} kilómetros de carretera").format(
                    n=p.j.carretera.entregas, e=euros(int(p.j.carretera.ganado)), km=int(p.j.carretera.km)), ayuda=tr("Tus cuentas de camioner[o|a].")),
                Opcion(tr("Volver"), lambda: app.cerrar(m))]
        return out
    m = Menu(app, lambda: tr("{nombre}. Tienes {dinero} euros").format(nombre=l.nombre, dinero=p.j.dinero), ops,
             intro=tr("Cada encargo dice la carga, las toneladas, adónde va, los kilómetros y lo que pagan. F1 explica cada uno"))
    app.abrir(m)
