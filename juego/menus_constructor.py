"""Los menús del modo constructor (constructor.py, 1.8.4, issue 91): las oficinas (urbanismo e inmobiliarias), las
parcelas, los trámites del permiso, el almacén de materiales, la obra de otros, tu solar y tu obra, tu edificio, el móvil
y el plano de oído (la pantalla Plano: una cuadrícula de la parcela que se recorre con las flechas). Todo con su ayuda F1."""
import pygame

from .i18n import tr
from .ajustes import quien_es
from .menus import Menu, Opcion, EntradaTexto
from . import constructor as C


def _elegir(p, titulo, opciones, al_elegir, intro=None):
    """Un menú para elegir una cosa: [(texto, valor, ayuda)]. Al elegir, se cierra y llama a al_elegir(valor)."""
    app = p.app

    def tomar(v):
        def f():
            app.cerrar(m)
            al_elegir(v)
        return f
    ops = [Opcion(t, tomar(v), ayuda=a) for t, v, a in opciones] + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    m = Menu(app, titulo, ops, intro=intro)
    app.abrir(m)
    return m


def _ratio(gana, puntos, objetivo):
    if puntos > 1 and objetivo:
        return max(0.0, min(1.0, puntos / float(objetivo)))
    return 0.75 if gana else 0.35


def _juego_obra(p, titulo, intro, al_acabar):
    """El juego de oído de la obra: Intro a cada golpe de la paleta, al compás (rituales.py)."""
    from . import rituales
    n = C.AJ.entero("compas_golpes")
    rituales.jugar(p, titulo, "compas", lambda gana, pts: al_acabar(_ratio(gana, pts, n)), intro=intro, sonido="ladrillo_paleta", fondo="lugar_obra", objetivo=n)


def _al_juego(p):
    app = p.app
    while app.pila and app.pila[-1] is not p:
        app.cerrar(app.pila[-1])


def _gps(p, lid):
    l = p.lugares.get(lid)
    if l is None:
        p.app.son("error")
        p.decir(tr("Ese sitio no está ahora en el mapa."), True)
        return
    _al_juego(p)
    p.gps_a_lugar(l)


def _oficina_abierta(p):
    h = (p.reloj // 60) % 24
    return C.AJ("oficina_abre") <= h < C.AJ("oficina_cierra")


def _cerrada_txt():
    return tr("La ventanilla atiende de {a} a {c}. Vuelve en ese horario para los trámites.").format(a=C.AJ.entero("oficina_abre"), c=C.AJ.entero("oficina_cierra"))


def _servidor(p):
    if getattr(p, "en_servidor", False):
        p.app.son("error")
        p.decir(C.SERVIDOR, True)
        return True
    return False


# ====================================================================== el lugar
def menu_lugar(p, l):
    if _servidor(p):
        return
    f = {"urbanismo": menu_oficina, "inmobiliaria": menu_oficina, "materiales": menu_materiales, "obra_ajena": menu_obra_ajena, "solar": menu_solar}.get(l.tipo)
    if f is None:
        p.app.decir(f"{l.nombre}. {l.desc}", True)
        return
    f(p, l)


def _descripcion(l):
    return Opcion(l.desc or l.nombre, ayuda=tr("Cómo es este sitio. Intro lo vuelve a leer."))


# ====================================================================== las oficinas
def menu_oficina(p, l):
    from .menus_juego import _menu_lugar
    frase = C.AJ.frase("frases_entrar_urbanismo" if l.tipo == "urbanismo" else "frases_entrar_inmobiliaria")
    p.son("puerta_entrar", cat="interfaz", vol=0.5)

    def ops():
        lista = [_descripcion(l)]
        if not _oficina_abierta(p):
            lista.append(Opcion(_cerrada_txt(), ayuda=tr("Fuera de horario solo se mira: las parcelas, sí; comprar, vender y los permisos, no.")))
        pars = C.parcelas_de_oficina(p, l)
        if pars:
            lista.append(Opcion(tr("Parcelas en venta o en alquiler: {n}").format(n=sum(1 for x in pars if C.disponible(p, x))), lambda: menu_parcelas(p, l),
                                ayuda=tr("Las parcelas que lleva esta oficina: su tamaño, sus plantas, lo que se permite construir, el precio y el alquiler por semana.")))
        if l.tipo == "urbanismo":
            for pid, pr in sorted(C.proyectos(p).items()):
                par = C.parcela(pid) or {}
                if par.get("mapa") != l.mapa:
                    continue
                lista.append(Opcion(lambda pr=pr: tr("Trámites de {n}: {l}").format(n=C.nombre_obra(pr), l=C.licencia_txt(p, pr)), lambda pid=pid: menu_tramites(p, l, pid),
                                    ayuda=tr("El permiso de obra, legalizar lo que no lo tiene, las multas, el permiso de uso del edificio terminado y, si eres alcalde o alcaldesa, firmarlo tú.")))
        lista += p.sis.casa_encargo.opciones_oficina(p, l, lambda: _oficina_abierta(p))      # una casa llave en mano (casa_encargo.py)
        vendibles = [pid for pid, pr in C.proyectos(p).items() if pr.get("modo") != "alquiler"]
        if vendibles:
            lista.append(Opcion(tr("Vender una parcela o un edificio tuyo"), lambda: menu_vender(p),
                                ayuda=tr("Lo que construiste se vende por lo que vale: su tamaño, su calidad y el terreno. Sin permiso, vale mucho menos.")))
        alquiladas = [pid for pid, pr in C.proyectos(p).items() if pr.get("modo") == "alquiler"]
        if alquiladas:
            lista.append(Opcion(tr("Dejar el alquiler de una parcela"), lambda: menu_dejar(p),
                                ayuda=tr("Se acaba el alquiler. Lo que hubieras construido en ella se queda con el dueño.")))
        lista.append(Opcion(tr("Cómo va lo de construir"), lambda: p.decir(_como_txt(), True), callado=True,
                            ayuda=tr("Los pasos, de la parcela al edificio, y dónde se hace cada cosa.")))
        return lista
    _menu_lugar(p, l, ops, intro=frase)


def _como_txt():
    return tr("Primero, una parcela: se compra o se alquila en su oficina. Después, en la parcela, decides qué construir y dibujas el plano, o eliges uno hecho. "
              "Con el plano, pides aquí, en urbanismo, el permiso de obra: cuesta una tasa y tarda unos días. Luego empiezas la obra en la parcela: con una "
              "constructora, que pone el material, o tú con obreros a jornal o con tus manos, comprando el material en un almacén. Sin permiso se puede, pero "
              "el inspector puede multarte y precintarla, y si no la legalizas a tiempo, la derriban. Al terminar, el edificio es tuyo y sale en el mapa. "
              "Con el permiso de obra, pide aquí el permiso de uso para que rinda lo que debe.")


def menu_parcelas(p, l):
    app = p.app

    def ops():
        lista = []
        for par in C.parcelas_de_oficina(p, l):
            lista.append(Opcion(lambda par=par: _parcela_txt(p, par), lambda par=par: menu_parcela(p, l, par),
                                ayuda=(str(par.get("desc", "")) + " " + tr("Intro para comprarla, alquilarla o marcarla en el GPS.")).strip()))
        return lista or [Opcion(tr("Aquí no hay parcelas ahora."), ayuda=tr("En esta localidad no queda ninguna parcela libre. Prueba en otra o vuelve más adelante."))]
    m = Menu(app, tr("Parcelas de {o}").format(o=l.nombre), ops)
    app.abrir(m)


def _usos_txt(par):
    return ", ".join(C.USOS.get(u, u) for u in par.get("usos") or [])


def _parcela_txt(p, par):
    zona = {"ciudad": tr("en la ciudad"), "campo": tr("en el campo"), "costa": tr("en la costa"), "montaña": tr("en la montaña")}.get(par.get("zona"), "")
    suelo = C.SUELOS.get(par.get("suelo"), "")
    t = tr("{n}, {z}: {w} por {h} casillas, unos {m} metros, hasta {pl} plantas, para {u}. {e}, o {r} a la semana").format(
        n=C._cap(par.get("nombre", "")), z=(zona + ", " + suelo) if suelo else zona, w=par.get("ancho"), h=par.get("fondo"), m=int(par.get("ancho", 1)) * int(par.get("fondo", 1)) * C.AJ.entero("metros_casilla"),
        pl=par.get("plantas_max"), u=_usos_txt(par), e=C.euros(C.precio_parcela(p, par)), r=C.euros(C.renta_parcela(p, par)))
    if not C.disponible(p, par):
        t += tr(". Ya no está disponible") if par["id"] not in C.proyectos(p) else tr(". Es tuya")
    return t


def menu_parcela(p, l, par):
    app = p.app
    pid = par["id"]

    def accion(f):
        def g():
            if not _oficina_abierta(p):
                app.son("error")
                p.decir(_cerrada_txt(), True)
                return
            if f(p, pid):
                app.cerrar(m)
        return g

    def ops():
        lista = [Opcion(_parcela_txt(p, par), ayuda=str(par.get("desc", "")))]
        if C.disponible(p, par):
            lista += [Opcion(tr("Comprarla por {e}").format(e=C.euros(C.precio_parcela(p, par))), accion(C.comprar_parcela), callado=True,
                             ayuda=tr("Es tuya para siempre: lo que construyas vale más con los años y se puede vender. Paga los impuestos de lo que construyas.")),
                      Opcion(tr("Alquilarla por {e} a la semana").format(e=C.euros(C.renta_parcela(p, par))), accion(C.alquilar_parcela), callado=True,
                             ayuda=tr("La primera semana se paga ahora; después, cada siete días, del bolsillo o del banco. Si dejas de pagar {n} semanas, el dueño "
                                      "recupera el terreno con lo que hayas construido. Lo construido en una parcela alquilada no se puede vender.").format(n=C.AJ.entero("alquiler_parcela_impagos")))]
        lista.append(Opcion(tr("Marcarla en el GPS"), lambda: _gps(p, C.lid_de(pid)), ayuda=tr("Para ir a verla antes de decidir. Está en el mapa como solar.")))
        return lista
    m = Menu(app, C._cap(par.get("nombre", pid)), ops)
    app.abrir(m)


def menu_vender(p):
    app = p.app
    opciones = [(tr("{n}: te dan {e}").format(n=C._cap(C.nombre_obra(pr)), e=C.euros(C.precio_venta(p, pr))), pid,
                 tr("Se firma al momento y el dinero va a tu bolsillo. Ya no podrás entrar ni construir en ella."))
                for pid, pr in sorted(C.proyectos(p).items()) if pr.get("modo") != "alquiler"]

    def vender(pid):
        if not _oficina_abierta(p):
            app.son("error")
            p.decir(_cerrada_txt(), True)
            return
        _confirmar(p, tr("¿Vender {n}? No se puede deshacer.").format(n=C.nombre_obra(C.proyecto(p, pid))), lambda: C.vender(p, pid))
    _elegir(p, tr("Qué vendes"), opciones, vender)


def menu_dejar(p):
    opciones = [(C._cap(C.nombre_obra(pr)), pid, tr("Se acaba el alquiler.")) for pid, pr in sorted(C.proyectos(p).items()) if pr.get("modo") == "alquiler"]
    _elegir(p, tr("Qué alquiler dejas"), opciones,
            lambda pid: _confirmar(p, tr("¿Dejar el alquiler de {n}? Lo construido se queda con el dueño.").format(n=C.nombre_obra(C.proyecto(p, pid))), lambda: C.dejar_alquiler(p, pid)))


def _confirmar(p, pregunta, si):
    app = p.app
    m = Menu(app, pregunta, [Opcion(tr("Sí"), lambda: (app.cerrar(m), si()), ayuda=tr("Confirmas lo que se te pregunta.")), Opcion(tr("No"), lambda: app.cerrar(m))])
    app.abrir(m)


def menu_tramites(p, l, pid):
    app = p.app

    def hacer(f):
        def g():
            if not _oficina_abierta(p):
                app.son("error")
                p.decir(_cerrada_txt(), True)
                return
            f(p, pid)
            m.refrescar(False)
        return g

    def ops():
        pr = C.proyecto(p, pid)
        if pr is None:
            return [Opcion(tr("Ya no es tuya."), ayuda=tr("Esta parcela ya no es tuya: no puedes hacer nada en ella."))]
        par = C.parcela(pid) or {}
        lista = [Opcion(C.estado_txt(p, pr), ayuda=tr("Cómo está lo de esta parcela."))]
        if pr.get("deuda"):
            lista.append(Opcion(tr("Pagar lo que debes de multas y derribos: {e}").format(e=C.euros(pr["deuda"])), hacer(C.pagar_deuda), callado=True,
                                ayuda=tr("Mientras debas algo, no te dan permisos ni puedes legalizar ni vender.")))
        motivo = C.motivo_licencia(p, pr)
        if not motivo:
            lista.append(Opcion(tr("Pedir el permiso de obra: tasa de {e}, tarda {d} días").format(e=C.euros(C.tasa_licencia(p, pr)), d=C.dias_licencia(p)),
                                hacer(C.pedir_licencia), callado=True,
                                ayuda=tr("Revisan el plano con las normas de la parcela: lo que se permite construir, las plantas, lo que pide el edificio y las ventanas. "
                                         "Si no cumple, lo deniegan y pierdes la tasa. Si cambias el plano después, el permiso ya no vale para el nuevo.")))
            lista.append(Opcion(tr("Pasar un sobre al funcionario: {e}").format(e=C.euros(C.coste_soborno(p, pr))), hacer(C.sobornar_funcionario), callado=True,
                                ayuda=tr("El permiso al día siguiente, sin mirar las normas. Si te pillan, un {r} por ciento de las veces, te denuncian, sale en la prensa, "
                                         "baja cómo te ven y te quedas sin permiso ni dinero.").format(r=C.AJ.entero("soborno_riesgo"))))
            if C.eres_alcalde(p, par.get("mapa")):
                lista.append(Opcion(quien_es(tr("Firmarlo tú, como alcalde[|sa]")), hacer(C.firmar_alcalde), callado=True,
                                    ayuda=tr("Al momento, gratis y sin mirar las normas. Pero la prensa lo cuenta y baja cómo te ven los vecinos; a veces es un escándalo.")))
        elif pr.get("licencia") != "si" or not C.licencia_valida(pr):
            lista.append(Opcion(tr("Permiso de obra: {m}").format(m=motivo), ayuda=motivo))
        if C.necesita_legalizar(pr):
            lista.append(Opcion(tr("Legalizar {n}: tasa con recargo, {e}").format(n=C.nombre_obra(pr), e=C.euros(C.coste_legalizar(p, pr))), hacer(C.legalizar), callado=True,
                                ayuda=tr("Se levanta el precinto y se acaba la orden de derribo. Solo si el plano cumple las normas de la parcela: si no, cámbialo antes.")))
        if pr.get("precinto") or pr.get("derribo"):
            lista.append(Opcion(tr("Untar al inspector: {e}").format(e=C.euros(C.coste_soborno_inspector(p, pr))), hacer(C.sobornar_inspector), callado=True,
                                ayuda=tr("Se levanta el precinto y el expediente desaparece, pero sigues sin permiso: puede volver otro. Si sale mal, un {r} por ciento de las veces, "
                                         "la multa se dobla y te denuncia.").format(r=C.AJ.entero("soborno_inspector_riesgo"))))
        h = pr.get("hecho")
        if h and not h.get("uso_ok"):
            lista.append(Opcion(tr("Pedir el permiso de uso de {n}").format(n=C.nombre_obra(pr)), hacer(C.pedir_uso), callado=True,
                                ayuda=tr("El inspector recorre el edificio. Hace falta que tenga permiso de obra y nada por arreglar. Sin él, rinde menos y los pisos se alquilan peor.")))
        return lista
    m = Menu(app, tr("Trámites de {n}").format(n=C.nombre_obra(C.proyecto(p, pid) or {"parcela": pid})), ops)
    app.abrir(m)


# ====================================================================== el almacén de materiales
def menu_materiales(p, l):
    from .menus_juego import _menu_lugar

    def ops():
        lista = [_descripcion(l)]
        v, cap = C.vehiculo_carga(p)
        lista.append(Opcion(tr("Llevas en el vehículo: {c}").format(c=C.carga_txt(p)) + (tr(". En {v} caben {n}").format(v=v.nombre, n=cap) if v is not None and cap else ""),
                            ayuda=tr("Lo cargado se descarga en tu obra, desde el menú de la parcela. Cargan una furgoneta, una pick-up, un camión, un tractor y otros vehículos de trabajo.")))
        obras = [(pid, pr) for pid, pr in sorted(C.proyectos(p).items()) if pr.get("obra") and C.es_propia(pr)]
        for pid, pr in obras:
            lista.append(Opcion(lambda pr=pr: tr("Material para {n}. Falta para esta fase: {f}").format(n=C.nombre_obra(pr), f=C.materiales_txt(C.falta_fase(pr))),
                                lambda pid=pid: menu_compra(p, l, pid),
                                ayuda=tr("Lo que falta para la fase de ahora, para toda la obra o un material suelto. Te lo lleva su camión mañana, con los portes, o lo cargas tú.")))
        lista.append(Opcion(tr("Comprar material suelto para cargarlo"), lambda: menu_compra(p, l, None),
                            ayuda=tr("Para llevarlo tú en un vehículo de carga. Sin obra no hay camión.")))
        lista.append(Opcion(tr("Precios"), lambda: p.decir("; ".join(tr("{m}, {e}").format(m=m.get("un", m["id"]), e=C.euros(C.precio_material(p, m["id"]))) for m in C.MATERIALES) + ".", True),
                            callado=True, ayuda=tr("Lo que cuesta cada unidad.")))
        return lista
    _menu_lugar(p, l, ops, intro=C.AJ.frase("frases_entrar_materiales"))


def menu_compra(p, l, pid):
    app = p.app
    pr = C.proyecto(p, pid) if pid else None

    def entregar(pedido):
        def elegir(entrega):
            if C.comprar_material(p, pid, pedido, entrega):
                m.refrescar(False)
        v, cap = C.vehiculo_carga(p)
        hueco = max(0, cap - C.carga_total(p))
        parte = C.parte_que_cabe(C.falta_fase(pr) if pr and pr.get("obra") else {}, pedido, hueco)
        opciones = []
        if pr is not None and pr.get("obra"):
            portes = int(round((C.AJ("portes_base") + C.AJ("portes_unidad") * sum(pedido.values())) * C.f_precios(p)))
            opciones.append((tr("Que lo lleve su camión: {e} de portes, llega en {d} días").format(e=C.euros(portes), d=C.AJ.entero("entrega_dias")), "camion",
                             tr("Llega a la obra solo, a medianoche.")))
        opciones.append((tr("Cargarlo en tu vehículo") + ((tr(": caben {n} más").format(n=hueco) if not parte or parte == pedido
                          else tr(": solo caben {n}; cargas esa parte por {e} y dejas el resto para otro viaje").format(n=hueco, e=C.euros(C.coste_materiales(p, parte)))) if cap else tr(": no hay un vehículo de carga al lado")),
                         "cargar", tr("Sin portes. Luego lo descargas en la obra.")))
        _elegir(p, tr("{m}: {e}. Cómo te lo llevas").format(m=C.materiales_txt(pedido), e=C.euros(C.coste_materiales(p, pedido))), opciones, elegir)

    def suelto():
        def cantidad(mid):
            _elegir(p, tr("Cuántas unidades"), [(tr("{n}: {e}").format(n=n, e=C.euros(C.precio_material(p, mid) * n)), n, "") for n in (1, 5, 10, 20, 40)],
                    lambda n: entregar({mid: n}))
        _elegir(p, tr("Qué material"), [(tr("{m}: {e} la unidad").format(m=C._cap(x.get("nombre", x["id"])), e=C.euros(C.precio_material(p, x["id"]))), x["id"], "")
                                       for x in C.MATERIALES], cantidad)

    def ops():
        lista = []
        if pr is not None and pr.get("obra"):
            f = C.falta_fase(pr)
            if f:
                lista.append(Opcion(tr("Lo que falta para la fase de ahora: {m}, {e}").format(m=C.materiales_txt(f), e=C.euros(C.coste_materiales(p, f))), lambda: entregar(C.falta_fase(pr)),
                                    ayuda=tr("Lo justo para seguir.")))
            t = C.falta_total(pr)
            if t:
                lista.append(Opcion(tr("Todo lo que falta hasta acabar: {m}, {e}").format(m=C.materiales_txt(t), e=C.euros(C.coste_materiales(p, t))), lambda: entregar(C.falta_total(pr)),
                                    ayuda=tr("Así la obra no se para por falta de material. Ojo con los robos de noche si no hay vigilante.")))
        lista.append(Opcion(tr("Un material suelto"), suelto, ayuda=tr("Eliges el material y cuántas unidades.")))
        return lista
    m = Menu(app, tr("Comprar material") + (": " + C.nombre_obra(pr) if pr else ""), ops)
    app.abrir(m)


# ====================================================================== la obra de otros
def menu_obra_ajena(p, l):
    from .menus_juego import _menu_lugar
    st = C.estado(p)

    def peon():
        if C.es_de_noche(p):
            p.app.son("error")
            p.decir(tr("De noche no hay nadie para contratarte. Ven de día."), True)
            return
        if st.get("peon_dia") == p.dia:
            p.app.son("error")
            p.decir(tr("Hoy ya has echado tu jornada de peón. Vuelve mañana."), True)
            return
        if p.j.estrellas:
            p.app.son("error")
            p.decir(tr("Con la policía buscándote no te contratan."), True)
            return
        _al_juego(p)
        _juego_obra(p, tr("Jornada de peón"), tr("Intro a cada golpe de la paleta, al compás del capataz."), lambda r: C.jornada_peon(p, r))

    def robar():
        if not C.es_de_noche(p):
            p.app.son("error")
            p.decir(tr("Con la obra llena de gente, ni lo intentes. Vuelve de noche."), True)
            return
        if st.get("robo_dia") == C.noche(p):
            p.app.son("error")
            p.decir(tr("Esta noche ya has entrado: el vigilante está con la mosca detrás de la oreja."), True)
            return
        C.robar_material(p)
        m.refrescar(False)

    def ops():
        return [_descripcion(l),
                Opcion(tr("Trabajar una jornada de peón, al compás: unos {e}").format(e=C.euros(C.AJ("peon_paga") * p.mult_trabajo("albanil"))), peon, callado=True,
                       ayuda=tr("De día. Sacos, carretillas y andamio, con un juego de oído al compás: cuanto mejor, más cobras. Sube tu mano en la obra y el oficio de albañil. "
                                "Una jornada al día.")),
                Opcion(tr("Saltar la valla y llevarte material"), robar, callado=True,
                       ayuda=tr("De noche, con un vehículo de carga al lado. Lo que te llevas va a tu carga, y de ahí a tu obra. El vigilante te ve un {r} por ciento de las veces y llama a "
                                "la policía. Si un inspector encuentra material robado en tu obra, multa.").format(r=C.AJ.entero("robo_material_riesgo")))]
    m = _menu_lugar(p, l, ops)


# ====================================================================== tu solar y tu obra
def menu_solar(p, l):
    from .menus_juego import _menu_lugar
    pid = l.d.get("parcela")
    pr = C.proyecto(p, pid)
    if pr is None:
        par = C.parcela(pid) or {}
        of = par.get("oficina")
        _menu_lugar(p, l, [_descripcion(l), Opcion(lambda: _parcela_txt(p, par), ayuda=str(par.get("desc", ""))),
                           Opcion(tr("Marcar en el GPS la oficina donde se vende"), lambda: _gps(p, of), ayuda=tr("Allí se compra o se alquila."))])
        return
    if pr.get("obra"):
        p.son("lugar_obra", cat="interfaz", vol=0.4)
    menu_proyecto(p, pid, l)


def _edificios_ops(p, pr):
    par = C.parcela(pr["parcela"]) or {}
    res = []
    for ed in C.EDIFICIOS:
        permitido = ed.get("uso") in (par.get("usos") or [])
        t = tr("{n}: {e} la casilla con una constructora normal").format(n=C._cap(ed.get("nombre", ed["id"])), e=C.euros(float(ed.get("coste_casilla", 0)) * C.f_precios(p)))
        if not permitido:
            t += tr(". Aquí no se permite: solo sin permiso")
        res.append((t, ed["id"], (str(ed.get("desc", "")) + " " + tr("Pide: {o}.").format(
            o=", ".join((C.estancia(e) or {}).get("nombre", e) for e in ed.get("obligatorias") or []))).strip()))
    return res


def menu_proyecto(p, pid, l=None):
    """Lo que se hace con tu parcela: el edificio, el plano, la obra, el mantenimiento. Con l, estás allí; sin él, desde el móvil."""
    app = p.app
    aqui = l is not None
    st = C.estado(p)

    def pr_():
        return C.proyecto(p, pid)

    def elegir_edificio():
        def f(eid):
            pr = pr_()
            if pr is None:
                return
            pr["edificio"] = eid
            p.decir(tr("Vas a construir {un}.").format(un=(C.edificio(eid) or {}).get("un", "")) + " " + _sugerir_txt(pr), True)
            m.refrescar(False)
        _elegir(p, tr("Qué vas a construir"), _edificios_ops(p, pr_()), f)

    def planos():
        pr = pr_()
        par = C.parcela(pid) or {}
        lista = [(pl.get("nombre", pl["id"]), pl["id"], tr("Se pone desde la esquina de la calle. Luego se ajusta en el plano.")) for pl in C.PLANOS
                 if pl.get("edificio") == pr.get("edificio") and C.plano_de_datos(pl, par) is not None]
        lista += [(tr("{n}, de otro edificio").format(n=pl.get("nombre", pl["id"])), pl["id"], tr("Sirve igual: luego lo ajustas.")) for pl in C.PLANOS
                  if pl.get("edificio") != pr.get("edificio") and C.plano_de_datos(pl, par) is not None]
        if not lista:
            app.son("error")
            p.decir(tr("Ninguno de los planos hechos cabe en esta parcela. Dibújalo tú."), True)
            return

        def poner(plid):
            pl = next(x for x in C.PLANOS if x["id"] == plid)
            pr["plano"] = C.plano_de_datos(pl, par)
            if not pr.get("edificio"):
                pr["edificio"] = pl.get("edificio")
            p.son("cursor_mapa", cat="interfaz")
            p.decir(C.leer_plano(pr), True)
            m.refrescar(False)
        _elegir(p, tr("Planos hechos que caben"), lista, poner)

    def disenar():
        pr = pr_()
        if pr.get("obra"):
            app.son("error")
            p.decir(tr("Con la obra en marcha no se cambia el plano."), True)
            return
        app.abrir(Plano(p, pid))

    def empezar():
        pr = pr_()
        motivo = C.motivo_obra(p, pr)
        if motivo:
            app.son("error")
            p.decir(motivo, True)
            return
        opciones = []
        for con in C.CONSTRUCTORAS:
            if con.get("tipo") == "empresa":
                opciones.append((tr("{n}: {e}, unos {d} días. Calidad de {a} a {b}").format(n=con.get("nombre", ""), e=C.euros(C.presupuesto(p, pr, con)),
                                                                                          d=C.dias_empresa(p, pr, con), a=int(con.get("calidad_min", 0)), b=int(con.get("calidad_max", 0))),
                                 con["id"], str(con.get("desc", "")) + " " + tr("Lo pagas todo ahora y ponen ellos el material.")))
            else:
                opciones.append((C._cap(con.get("nombre", "")), con["id"], str(con.get("desc", ""))))

        def con_elegida(cid):
            con = C.constructora(cid)
            if con.get("tipo") == "obreros":
                _elegir(p, tr("Cuántos obreros contratas"), [(tr("{n}: {e} al día").format(n=n, e=C.euros(C.AJ("obrero_jornal") * n * C.f_precios(p))), n,
                                                              tr("Cada uno avanza una parte de la obra al día, si hay material.")) for n in range(1, C.AJ.entero("obreros_max") + 1)],
                        lambda n: (C.empezar_obra(p, pid, cid, n), m.refrescar(False)))
            else:
                C.empezar_obra(p, pid, cid)
                m.refrescar(False)
        aviso = "" if C.licencia_valida(pr) else tr("Ojo: sin permiso de obra. ")
        _elegir(p, aviso + tr("Quién construye"), opciones, con_elegida)

    def escuchar():
        pr = pr_()
        o = pr.get("obra") or {}
        fase = C.FASES[C.fase_actual(pr)]
        if not pr.get("precinto") and (not C.es_propia(pr) or o.get("obreros")) and not C.es_de_noche(p):
            p.son(fase.get("sonido") or "martillo", cat="interfaz", vol=0.8)
        else:
            p.son("cursor_mapa", cat="interfaz", vol=0.3)                  # parada: solo el viento entre las vallas
        p.decir(C.obra_txt(p, pr), True)

    def trabajar():
        pr = pr_()
        motivo = C.motivo_jornada(p, pr)
        if motivo:
            app.son("error")
            p.decir(quien_es(motivo), True)
            return
        fase = C.FASES[C.fase_actual(pr)]
        _al_juego(p)
        _juego_obra(p, tr("Una jornada en tu obra"), tr("Ahora toca {f}. Intro a cada golpe, al compás.").format(f=fase.get("nombre", "")), lambda r: C.jornada(p, pid, r))

    def renombrar():
        pr = pr_()

        def hecho(t):
            t = (t or "").strip()
            pr["hecho"]["nombre"] = t
            C.colocar(p, forzar=True)
            p.decir(tr("Ahora se llama {n}.").format(n=C.nombre_obra(pr)), True)
        app.abrir(EntradaTexto(app, tr("Nombre del edificio"), hecho, inicial=pr["hecho"].get("nombre", ""), maximo=40,
                               ayuda=tr("Como saldrá en el mapa, en el GPS y en tus propiedades. En blanco, el de siempre.")))

    def ops():
        pr = pr_()
        if pr is None:
            return [Opcion(tr("Ya no es tuya."), ayuda=tr("Esta parcela ya no es tuya: no puedes hacer nada en ella."))]
        h = pr.get("hecho")
        o = pr.get("obra")
        lista = [Opcion(C.estado_txt(p, pr), ayuda=tr("Cómo está. Intro lo vuelve a leer."))]
        if h and aqui and C.puede_esconderse(p, l):
            lista.append(Opcion(tr("Esconderte en el cuarto secreto"), lambda: (_al_juego(p), C.esconderse(p, l)), callado=True,
                                ayuda=tr("Con hasta {n} estrellas de búsqueda. Pasan unas horas y dejan de buscarte.").format(n=C.AJ.entero("escondite_estrellas"))))
        if h:
            for k, a in enumerate(h.get("averias", [])):
                lista.append(Opcion(tr("Arreglar {a}: {e}").format(a=a.get("nombre", ""), e=C.euros(a.get("coste", 0))), lambda k=k: (C.arreglar(p, pid, k), m.refrescar(False)),
                                    callado=True, ayuda=tr("Cada avería resta lo que rinde y lo que vale, y sin arreglarlas no hay permiso de uso.")))
            lista.append(Opcion(lambda: tr("Seguro del edificio: {v}").format(v=tr("sí, {e} al día").format(e=C.euros(C.cuota_seguro(p, pr_()))) if pr_()["hecho"].get("seguro") else tr("no")),
                                lambda: (C.alternar_seguro(p, pid), m.refrescar(False)),
                                ayuda=tr("Intro lo contrata o lo da de baja. Con seguro, un incendio solo te cuesta la franquicia: {e}.").format(e=C.euros(C.AJ("seguro_franquicia") * C.f_precios(p)))))
            lista.append(Opcion(tr("Ponerle nombre"), renombrar, ayuda=tr("El nombre con el que sale en el mapa.")))
        if not o:
            ed = C.edificio(pr.get("edificio"))
            lista.append(Opcion(lambda: (tr("Cambiar el uso: ahora es {un}") if pr_().get("hecho") else tr("Qué construir: {un}")).format(
                un=(C.edificio(pr_().get("edificio")) or {}).get("un", tr("sin decidir"))), elegir_edificio,
                ayuda=tr("Casa, chalé, bloque de pisos, tienda, bar, taller, nave, gimnasio, granja, gasolinera, hotel o escondite. Lo que se permite depende de la parcela.")))
            if ed:
                lista.append(Opcion(tr("Dibujar el plano casilla a casilla") if not h else tr("Reformar o ampliar el plano"), disenar,
                                    ayuda=tr("Una cuadrícula de la parcela: flechas para moverte, Intro para poner una estancia, una puerta o una ventana, Av Pág y Re Pág para "
                                             "cambiar de planta, Tabulador para leer el plano entero. F1 dentro lo explica todo.")))
                lista.append(Opcion(tr("Elegir un plano hecho"), planos, ayuda=tr("Planos de los datos que caben en esta parcela. Luego se ajustan.")))
            if pr.get("plano"):
                lista.append(Opcion(tr("Leer el plano"), lambda: p.decir(C.leer_plano(pr_()), True), callado=True, ayuda=tr("Lo que hay en cada planta y lo que le falta.")))
            if aqui and ed and pr.get("plano"):
                lista.append(Opcion(tr("Empezar la obra") if not h else tr("Empezar la obra de reforma"), empezar,
                                    ayuda=tr("Eliges quién construye: una constructora, que pone el material y tarda lo suyo, una cuadrilla a jornal o tus manos. "
                                             "Con permiso de obra, sin sustos; sin él, el inspector puede venir.")))
            elif not aqui and ed and pr.get("plano"):
                lista.append(Opcion(tr("La obra se empieza en la parcela"), ayuda=tr("Ve a la parcela y elige Empezar la obra.")))
        else:
            if aqui:
                lista.append(Opcion(tr("Escuchar la obra"), escuchar, callado=True, ayuda=tr("Cómo suena y cómo va: la fase, lo que falta y quién trabaja.")))
            if C.es_propia(pr):
                if aqui:
                    lista.append(Opcion(lambda: quien_es(tr("Trabajar una jornada en tu obra, al compás. Tu mano: {n} de 100")).format(n=int(C.estado(p).get("habilidad", 0))),
                                        trabajar, callado=True,
                                        ayuda=tr("Seis horas de ladrillo, cemento y andamio, con un juego de oído al compás: cuanto mejor y más mano, más avanza y mejor queda. "
                                                 "Una jornada al día. Sube el oficio de albañil.")))
                lista.append(Opcion(lambda: tr("Obreros a jornal: {n}. Contratar uno más, {e} al día").format(n=(pr_().get("obra") or {}).get("obreros", 0),
                                                                                                             e=C.euros(C.AJ("obrero_jornal") * C.f_precios(p))),
                                    lambda: (C.contratar_obreros(p, pid, 1), m.refrescar(False)),
                                    ayuda=tr("Cada obrero cobra cada medianoche y avanza una parte de la obra si hay material. Si no hay para pagarles, se van. Hasta {n}.").format(
                                        n=C.AJ.entero("obreros_max"))))
                if o.get("obreros"):
                    lista.append(Opcion(tr("Despedir a un obrero"), lambda: (C.contratar_obreros(p, pid, -1), m.refrescar(False)), ayuda=tr("Te ahorras su jornal.")))
                lista.append(Opcion(lambda: tr("Vigilante de noche: {v}").format(v=tr("sí, {e} al día").format(e=C.euros(C.AJ("vigilante_jornal")))
                                                                                if (pr_().get("obra") or {}).get("vigilante") else tr("no")),
                                    lambda: (C.poner_vigilante(p, pid), m.refrescar(False)),
                                    ayuda=tr("Sin vigilante, de noche pueden robarte el material de la obra.")))
                lista.append(Opcion(lambda: tr("Material en la obra: {m}").format(m=C.materiales_txt({k: v for k, v in (pr_().get("obra") or {}).get("material", {}).items() if v > 0})),
                                    ayuda=tr("Se gasta al empezar cada fase. Se compra en un almacén de materiales.")))
                if aqui and C.carga_total(p) > 0:
                    lista.append(Opcion(tr("Descargar lo que llevas: {c}").format(c=C.carga_txt(p)), lambda: (C.descargar(p, pid), m.refrescar(False)), callado=True,
                                        ayuda=tr("Con el vehículo de la carga aquí al lado.")))
            if pr.get("precinto") or pr.get("derribo"):
                lista.append(Opcion(tr("Precintada: legalízala o unta al inspector en la oficina de urbanismo"),
                                    ayuda=tr("Hasta el {f} para legalizarla; después, orden de derribo.").format(f=p.fecha_txt(int(pr.get("plazo") or p.dia)))))
        if not aqui:
            lista.append(Opcion(tr("Marcarla en el GPS"), lambda: _gps(p, C.lid_de(pid)), ayuda=tr("Para ir allí.")))
        return lista
    titulo = (lambda: C._cap(C.nombre_obra(pr_() or {"parcela": pid}))) if not aqui else None
    if aqui:
        from .menus_juego import _menu_lugar
        m = _menu_lugar(p, l, ops)
    else:
        m = Menu(app, titulo, ops)
        app.abrir(m)
    return m


def _sugerir_txt(pr):
    ed = C.edificio(pr.get("edificio")) or {}
    if pr.get("plano") and C.casillas(pr["plano"]):
        return tr("Ya tienes plano: revísalo, que este edificio pide {o}.").format(o=", ".join((C.estancia(e) or {}).get("nombre", e) for e in ed.get("obligatorias") or []))
    return tr("Ahora dibuja el plano o elige uno hecho. Pide: {o}.").format(o=", ".join((C.estancia(e) or {}).get("nombre", e) for e in ed.get("obligatorias") or []))


# ====================================================================== tu edificio terminado
def opciones_lugar(p, l, menu):
    """En el menú de un edificio tuyo construido: la obra, el mantenimiento y, si tiene, el cuarto secreto."""
    if not isinstance(menu, Menu) or menu is p or not C.es_edificio(l) or getattr(p, "en_servidor", False):
        return
    pid = l.d.get("constructor")
    if C.proyecto(p, pid) is None or l.id not in p.j.propiedades:
        return
    extra = [Opcion(tr("Tu obra: estado, averías, seguro, reformas y nombre"), lambda: menu_proyecto(p, pid, l),
                    ayuda=tr("Lo construiste tú: lo que vale, sus permisos, lo que hay que arreglar, el seguro, reformarlo, ampliarlo o cambiarle el uso. Se vende en una oficina."))]
    if C.puede_esconderse(p, l):
        extra.insert(0, Opcion(tr("Esconderte en el cuarto secreto"), lambda: (_al_juego(p), C.esconderse(p, l)), callado=True,
                               ayuda=tr("Con hasta {n} estrellas de búsqueda. Pasan unas horas y dejan de buscarte.").format(n=C.AJ.entero("escondite_estrellas"))))
    from .menus import SALIDAS
    fuente = menu._fuente
    base = list(fuente() if callable(fuente) else fuente)
    textos_base = {o.texto for o in base}
    # Opciones que otros menús del lugar acaban de añadir (lavadora, terapia, agua de la fuente...): al envolver la
    # fuente para refrescar no se pueden perder.
    previas = [o for o in menu.opciones if o.texto not in textos_base and not o.texto.startswith(SALIDAS)]

    def ops():
        lista = list(fuente() if callable(fuente) else fuente)
        textos = {o.texto for o in lista}
        pos = len(lista) - 1 if lista and lista[-1].texto.startswith(SALIDAS) else len(lista)
        din = []
        for o in previas:
            if o.texto not in textos:
                din.append(o)
                textos.add(o.texto)
        nuevas = [o for o in extra if o.texto not in textos]
        return lista[:pos] + din + nuevas + lista[pos:]
    menu._fuente = ops
    menu.refrescar(False)


# ====================================================================== el móvil
def opciones_movil(p, Opcion_=Opcion):
    """La entrada del móvil (y del portátil): tus parcelas, tus obras y tus edificios."""
    if getattr(p, "en_servidor", False):
        if C._cfg(p, "constructor") == "no":
            return []
        return [Opcion_(tr("Modo constructor: solo sin conexión"), lambda: p.decir(C.SERVIDOR, True), ayuda=C.SERVIDOR)]
    prs = C.proyectos(p)
    if not prs and not C.activo(p):
        return []
    return [Opcion_(lambda: tr("Tus obras y parcelas: {n}").format(n=len(C.proyectos(p))), lambda: menu_obras(p),
                    ayuda=tr("Cada parcela tuya: cómo va la obra, el permiso, el material, los obreros, el mantenimiento y el GPS para ir. "
                             "Y dónde se compran las parcelas y el material."))]


def menu_obras(p):
    app = p.app

    def ops():
        lista = []
        for pid, pr in sorted(C.proyectos(p).items()):
            lista.append(Opcion(lambda pr=pr: C._cap(C.nombre_obra(pr)) + ". " + (C.obra_txt(p, pr) or C.licencia_txt(p, pr)), lambda pid=pid: menu_proyecto(p, pid),
                                ayuda=tr("Intro para ver lo que se puede hacer desde aquí y marcarla en el GPS.")))
        lista.append(Opcion(tr("Dónde se compran parcelas y material"), lambda: _menu_sitios(p),
                            ayuda=tr("Las oficinas de urbanismo, las inmobiliarias, los almacenes de materiales y las obras de otros, para marcarlos en el GPS.")))
        lista.append(Opcion(lambda: tr("Tu mano en la obra: {n} de 100").format(n=int(C.estado(p).get("habilidad", 0))),
                            ayuda=tr("Sube con cada jornada en tu obra o de peón en la de otros.")))
        lista.append(Opcion(lambda: tr("Llevas cargado: {c}").format(c=C.carga_txt(p)), ayuda=tr("Se descarga en tu obra.")))
        return lista
    m = Menu(app, tr("Tus obras y parcelas"), ops)
    app.abrir(m)


def _menu_sitios(p):
    tipos = {"urbanismo": tr("oficina de urbanismo"), "inmobiliaria": tr("inmobiliaria"), "materiales": tr("almacén de materiales"), "obra_ajena": tr("obra")}
    opciones = [(tr("{n}, {t}, en {m}").format(n=d.get("nombre", ""), t=tipos.get(d.get("tipo"), ""), m=(p.mapas.get(d.get("mapa")).nombre if p.mapas.get(d.get("mapa")) else "")),
                 d["id"], str(d.get("desc", ""))) for d in C.LUGARES]
    _elegir(p, tr("Dónde está cada cosa"), opciones, lambda lid: _gps(p, lid))


# ====================================================================== el plano de oído
K = pygame


class Plano:
    """Dibujar el plano de la parcela de oído: una cuadrícula que se recorre con las flechas, planta a planta."""
    pausa_mundo = True
    botones_mando = {"a": K.K_RETURN, "b": K.K_ESCAPE, "start": K.K_ESCAPE, "y": K.K_F1, "back": K.K_F1, "x": K.K_TAB, "lb": K.K_PAGEDOWN, "rb": K.K_PAGEUP,
                     "arriba": K.K_UP, "abajo": K.K_DOWN, "izquierda": K.K_LEFT, "derecha": K.K_RIGHT,
                     "rt": K.K_p, "lt": K.K_DELETE, "r3": K.K_l, "l3": K.K_HOME}      # 1.8.4: lo que solo se hacía con el teclado

    def __init__(self, p, pid):
        self.p, self.app, self.pid = p, p.app, pid
        self.pr = C.proyecto(p, pid)
        self.par = C.parcela(pid) or {}
        if not self.pr.get("plano"):
            self.pr["plano"] = C.plano_vacio(self.par)
        self.plano = self.pr["plano"]
        self.x = self.y = self.z = 0
        self.ultima = None
        self.dentro = False

    @property
    def ed(self):
        return C.edificio(self.pr.get("edificio")) or {}

    def tope(self):
        return max(1, int(C._num(self.ed.get("plantas_max"), 2)))

    def ayuda(self):
        return tr("El plano de {p}, de {w} casillas de ancho por {h} de fondo; cada casilla, unos {m} metros cuadrados. La fila 1 da a la calle. "
                  "Flechas para moverte de casilla en casilla: te dice qué hay. Intro abre lo que se puede poner aquí: una estancia, la puerta de la calle o una ventana, "
                  "o vaciarla. La P repite aquí la última estancia que pusiste. Suprimir o Retroceso vacía la casilla. Re Pág sube de planta y Av Pág baja. "
                  "Tabulador lee el plano entero y lo que falta; la L lee la fila. Inicio vuelve a la esquina. Escape termina: el plano se guarda solo.").format(p=self.par.get("nombre", ""), w=self.plano["ancho"], h=self.plano["fondo"], m=C.AJ.entero("metros_casilla"))

    def al_entrar(self):
        self.app.mez.entorno = "interior"
        if self.dentro:
            self.app.decir(self._celda_txt(), True)
            return
        self.dentro = True
        self.app.decir(tr("Plano de {un}. ").format(un=self.ed.get("un", tr("tu edificio"))) + self.ayuda() + " " + self._celda_txt(), True)

    def _celda_txt(self):
        c = C.letra(self.plano, self.x, self.y, self.z)
        e = C.estancia_letra(c)
        if e is None:
            t = tr("Vacío")
        else:
            t = C._cap(e.get("nombre", "?"))
            hab = next((h for h in C.habitaciones(self.plano) if h["z"] == self.z and (self.x, self.y) in h["celdas"]), None)
            if hab and len(hab["celdas"]) > 1:
                t += tr(", de {n} casillas").format(n=len(hab["celdas"]))
        if C.tiene(self.plano, "puertas", self.x, self.y, self.z):
            t += tr(", con la puerta de la calle")
        if C.tiene(self.plano, "ventanas", self.x, self.y, self.z):
            t += tr(", con ventana")
        fila = tr("fila {y} de {h}, junto a la calle").format(y=self.y + 1, h=self.plano["fondo"]) if self.y == 0 else tr("fila {y} de {h}").format(y=self.y + 1, h=self.plano["fondo"])
        return tr("{t}. Columna {x} de {w}, {f}, {p}.").format(t=t, x=self.x + 1, w=self.plano["ancho"], f=fila, p=C.planta_txt(self.z))

    def _mover(self, dx, dy):
        nx, ny = self.x + dx, self.y + dy
        if not (0 <= nx < self.plano["ancho"] and 0 <= ny < self.plano["fondo"]):
            self.app.son("menu_borde")
            self.app.decir(tr("Límite de la parcela. ") + (tr("Ahí está la calle.") if ny < 0 else ""), True)
            return
        self.x, self.y = nx, ny
        self.app.son("cursor_mapa", vol=0.5, pan=max(-1.0, min(1.0, (self.x / max(1, self.plano["ancho"] - 1)) * 2 - 1)) if self.plano["ancho"] > 1 else 0.0)
        self.app.decir(self._celda_txt(), True)

    def _planta(self, dz):
        nz = self.z + dz
        if nz < 0:
            self.app.son("menu_borde")
            self.app.decir(tr("No hay nada por debajo de la planta baja."), True)
            return
        if nz >= self.tope():
            self.app.son("menu_borde")
            self.app.decir(tr("{un} tiene como mucho {n} plantas.").format(un=C._cap(self.ed.get("un", tr("este edificio"))), n=self.tope()), True)
            return
        self.z = nz
        self.app.son("paso_acera0", vol=0.5)
        self.app.decir(C._cap(C.planta_txt(self.z)) + ". " + self._celda_txt(), True)

    def _poner(self, letra_):
        if letra_ != "." and self.z > 0:
            e = C.estancia_letra(letra_) or {}
            if e.get("solo_baja"):
                self.app.son("error")
                self.app.decir(tr("{e} solo puede ir en la planta baja.").format(e=C._cap(e.get("nombre", ""))), True)
                return
        C.poner(self.plano, self.x, self.y, self.z, letra_)
        if letra_ != ".":
            self.ultima = letra_
            self.app.son("ladrillo_paleta", vol=0.35)
        else:
            self.app.son("menu_atras", vol=0.5)
        self.app.decir(self._celda_txt(), True)

    def _alternar(self, clave):
        if C.letra(self.plano, self.x, self.y, self.z) == ".":
            self.app.son("error")
            self.app.decir(tr("Primero pon una estancia en esta casilla."), True)
            return
        if clave == "puertas" and self.z != 0:
            self.app.son("error")
            self.app.decir(tr("La puerta de la calle va en la planta baja."), True)
            return
        C.alternar(self.plano, clave, self.x, self.y, self.z)
        self.app.son("puerta_entrar" if clave == "puertas" else "cursor_mapa", vol=0.5)
        self.app.decir(self._celda_txt(), True)

    def _menu(self):
        app = self.app
        obligatorias = self.ed.get("obligatorias") or []
        orden = sorted(C.ESTANCIAS, key=lambda e: (e.get("id") not in obligatorias, C.ESTANCIAS.index(e)))
        ops = []
        if self.ultima:
            e = C.estancia_letra(self.ultima) or {}
            ops.append(Opcion(tr("Repetir aquí: {e}").format(e=e.get("nombre", "")), lambda: (app.cerrar(m), self._poner(self.ultima)), callado=True,
                              ayuda=tr("Lo mismo que la tecla P.")))
        for e in orden:
            extra = tr(", la pide {un}").format(un=self.ed.get("un", "")) if e.get("id") in obligatorias else ""
            if e.get("coste_extra"):
                extra += tr(", {e} de más").format(e=C.euros(float(e["coste_extra"]) * C.f_precios(self.p)))
            ops.append(Opcion(tr("Poner aquí {e}{x}").format(e=e.get("nombre", ""), x=extra), lambda le=e.get("letra"): (app.cerrar(m), self._poner(le)), callado=True,
                              ayuda=(str(e.get("desc", "")) + (" " + tr("Solo en la planta baja.") if e.get("solo_baja") else "") +
                                     (" " + tr("Necesita una ventana.") if e.get("ventana") else "")).strip()))
        ops += [Opcion(tr("Poner o quitar la puerta de la calle"), lambda: (app.cerrar(m), self._alternar("puertas")), callado=True,
                       ayuda=tr("En la planta baja, en una casilla con estancia. Hace falta al menos una.")),
                Opcion(tr("Poner o quitar una ventana"), lambda: (app.cerrar(m), self._alternar("ventanas")), callado=True,
                       ayuda=tr("Los salones, los dormitorios, las tiendas, los comedores, las habitaciones de hotel y los pisos necesitan al menos una.")),
                Opcion(tr("Vaciar la casilla"), lambda: (app.cerrar(m), self._poner(".")), callado=True, ayuda=tr("Lo mismo que Suprimir.")),
                Opcion(tr("Subir de planta"), lambda: (app.cerrar(m), self._planta(1)), callado=True, ayuda=tr("Lo mismo que Re Pág.")),
                Opcion(tr("Bajar de planta"), lambda: (app.cerrar(m), self._planta(-1)), callado=True, ayuda=tr("Lo mismo que Av Pág.")),
                Opcion(tr("Leer el plano entero"), lambda: (app.cerrar(m), app.decir(C.leer_plano(self.pr), True)), callado=True, ayuda=tr("Lo mismo que el Tabulador.")),
                Opcion(tr("Terminar"), lambda: (app.cerrar(m), self._terminar()), callado=True, ayuda=tr("Lo mismo que Escape. El plano se guarda solo."))]
        m = Menu(app, self._celda_txt(), ops)
        app.abrir(m)

    def _fila_txt(self):
        cosas = []
        for x in range(self.plano["ancho"]):
            e = C.estancia_letra(C.letra(self.plano, x, self.y, self.z))
            cosas.append((e or {}).get("nombre", tr("vacío")))
        return tr("Fila {y}, {p}: {c}.").format(y=self.y + 1, p=C.planta_txt(self.z), c=", ".join(cosas))

    def _terminar(self):
        self.app.son("puerta_entrar", vol=0.5)
        self.app.cerrar(self)
        self.app.decir(C.leer_plano(self.pr), True)

    def tecla(self, ev):
        k = ev.key
        if k == K.K_LEFT:
            self._mover(-1, 0)
        elif k == K.K_RIGHT:
            self._mover(1, 0)
        elif k == K.K_UP:
            self._mover(0, -1)
        elif k == K.K_DOWN:
            self._mover(0, 1)
        elif k == K.K_PAGEUP:
            self._planta(1)
        elif k == K.K_PAGEDOWN:
            self._planta(-1)
        elif k in (K.K_RETURN, K.K_KP_ENTER, K.K_SPACE):
            self._menu()
        elif k in (K.K_DELETE, K.K_BACKSPACE):
            self._poner(".")
        elif k == K.K_p:
            if self.ultima:
                self._poner(self.ultima)
            else:
                self.app.son("error")
                self.app.decir(tr("Aún no has puesto ninguna estancia: pulsa Intro para elegir una."), True)
        elif k == K.K_TAB:
            self.app.decir(C.leer_plano(self.pr), True)
        elif k == K.K_l:
            self.app.decir(self._fila_txt(), True)
        elif k == K.K_HOME:
            self.x = self.y = 0
            self.app.decir(self._celda_txt(), True)
        elif k == K.K_F1:
            self.app.decir(self.ayuda(), True)
        elif k == K.K_ESCAPE:
            self._terminar()
        else:
            self.app.decir(self._celda_txt(), True)

    def actualizar(self, dt):
        pass

    def cerrado(self):
        pass
