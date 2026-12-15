"""Menús de los negocios del crimen (imperio.py): la nave de exportación, el almacén de contrabando, el taller de armas, las
escondites del contrabando, la gestión de la discoteca y el sabotaje de las empresas de la bolsa."""
from .i18n import tr
from .menus import Menu, Opcion
from . import imperio as I
from . import menus_contrabando, venta_lugares


def _volver_al_juego(p):
    app = p.app
    while len(app.pila) > 1 and app.pila[-1] is not p:
        app.pila.pop()


def _hacer(p, f, menu=None, cerrar=False):
    """Una opción que hace algo y devuelve (hecho, texto): lo dice, con su sonido de error si no se ha podido. `menu` es
    una función que devuelve el menú que hay que volver a leer después (el menú aún no existe cuando se crean sus opciones)."""
    def g():
        r = f()
        ok, texto = r if isinstance(r, tuple) else (bool(r), r)
        if not ok and texto:
            p.app.son("error")
        if cerrar and ok:
            _volver_al_juego(p)
        if texto:
            p.app.decir(texto, True)
        m = menu() if callable(menu) else menu
        if m is not None and not cerrar and m in p.app.pila:
            m.refrescar(False)
    return g


def _menu_lugar(p, l, ops, intro=None):
    from .menus_juego import _menu_lugar as ml
    return ml(p, l, ops, intro=intro)


def _comprar(p, l, que):
    if not venta_lugares.se_vende(l):                            # sin precio no se vende, y menos por cero (issue 178)
        return [Opcion(venta_lugares.no_en_venta_txt(l), ayuda=tr("Aquí no hay nada que comprar. Si es de un mod, a quien lo hizo le falta ponerle precio.")), _como(p)]

    def comprar():
        ok, texto = p.imp_comprar(l)
        if ok:
            p.app.cerrar(p.app.pila[-1])
        if texto:
            p.app.decir(texto + (" " + tr("Vuelve a entrar para gestionarlo.") if ok else ""), True)
    return [Opcion(tr('Comprar {que} por {precio} euros').format(que=que, precio=venta_lugares.precio_valido(l)), comprar, ayuda=l.desc),
            Opcion(tr("Cómo funcionan los negocios del crimen"), lambda: p.app.decir(I.como_funciona(p), True),
                   ayuda=tr("Te explica de una vez la nave de exportación, el almacén de contrabando, el taller de armas y la discoteca."))]


def _blanquear(p, l, aj, factor=1.0, como=""):
    """La opción de blanquear dinero negro en este negocio, con su submenú de cantidades."""
    def abrir():
        def dar(n):
            def f():
                k, texto = p.imp_blanquear(l, aj, n, factor() if callable(factor) else factor, como)
                if k:
                    p.son("dinero", cat="interfaz")
                else:
                    p.app.son("error")
                p.app.decir(texto, True)
                m.refrescar(False)
            return f
        m = Menu(p.app, lambda: tr('Blanquear. Dinero sin justificar: {negro} euros. Llevas {dinero}. Hoy caben {tope} más').format(
            negro=int(p.negro()), dinero=p.j.dinero, tope=p.imp_blanqueo_tope(l, aj, factor() if callable(factor) else factor)),
                 lambda: [Opcion(tr('Blanquear {n} euros').format(n=n), dar(n), ayuda=tr('Usas ese efectivo, se pierde un {pct} por ciento y pasa una hora. Si llevas menos, o queda menos sin justificar o del tope de hoy, se blanquea lo que se pueda. Alguna vez Hacienda empieza a hacer preguntas.').format(pct=aj.entero("blanqueo_comision")))
                          for n in (500, 1000, 2500, 5000)],
                 intro=tr('Se pierde un {pct} por ciento por el camino, y aquí no se blanquea más de lo que diga el tope del día').format(pct=aj.entero("blanqueo_comision")))
        p.app.abrir(m)
    if not p.blanqueo_activo():
        return []
    return [Opcion(tr("Blanquear dinero negro aquí"), abrir, ayuda=tr("Pasas dinero que no puedes justificar por las cuentas de este negocio: sale limpio, menos la comisión. Tiene tope al día."))]


def _como(p):
    return Opcion(tr("Cómo funcionan los negocios del crimen"), lambda: p.app.decir(I.como_funciona(p), True),
                  ayuda=tr("Te explica de una vez la nave de exportación, el almacén de contrabando, el taller de armas y la discoteca."))


def _no_se_puede(p, l):
    motivo = p.imp_motivo()
    if motivo:
        p.app.son("error")
        p.app.decir(f"{l.nombre}. {l.desc} {motivo}", True)
        return True
    if p.imp_tuyo(l) and p.imp_precintado(l):
        p.app.son("error")
        p.app.decir(tr('{nombre}. Está precintado por la policía: no puedes entrar hasta dentro de {dias}.').format(nombre=l.nombre, dias=I._dias(p.imp_precintado(l))), True)
        return True
    return False


# ====================================================================== la nave de exportación
def exportacion(p, l):
    app, j = p.app, p.j
    if _no_se_puede(p, l):
        return
    if not p.imp_tuyo(l):
        _menu_lugar(p, l, _comprar(p, l, tr("la nave")))
        return

    def pedidos():
        def buscar(x):
            def f():
                ok, texto = p.exp_buscar(l, x)
                if not ok:
                    app.son("error")
                    app.decir(texto, True)
            return f

        def ops():
            lista = []
            for x in p.exp_pedidos():
                mo = p.modelos.get(x["modelo"]) or {"nombre": x["modelo"]}
                quedan = int(x["hasta"]) - p.dia + 1
                if x["lleno"]:
                    lista.append(Opcion(tr('{nombre}: ya lo tienes en la nave').format(nombre=mo["nombre"]), ayuda=tr("Este pedido ya tiene su coche. Se paga al embarcar.")))
                    continue
                lista.append(Opcion(tr('{nombre}, {rareza}. Pagan unos {euros} euros si llega entero. Caduca en {dias}. {desc}').format(
                    nombre=mo["nombre"], rareza=p.exp_rareza_txt(x["rareza"]), euros=p.exp_pago(x, 100), dias=I._dias(quedan), desc=x["desc"]).strip(), buscar(x),
                    ayuda=tr("Intro te da un encargo: el coche aparece aparcado en algún sitio de la ciudad, lo robas y lo traes a la nave. Cuanto mejor llegue, más pagan. También vale uno que robes por tu cuenta: tráelo conduciendo.")))
            return lista or [Opcion(tr("Hoy no hay pedidos"), ayuda=tr("Mañana llegarán más."))]
        app.abrir(Menu(app, tr("Pedidos de los clientes de fuera"), ops, intro=tr("Intro en uno te da el encargo de robarlo")))

    def coches():
        lista = [Opcion(tr('{nombre}: {estado}, al {pct} por ciento').format(nombre=c["nombre"], estado=p.exp_estado_txt(c["estado"]).lower(), pct=c["estado"]),
                        ayuda=tr("Un coche guardado para su pedido. Se paga al embarcar la carga.")) for c in p.exp()["coches"]]
        app.abrir(Menu(app, tr("Coches en la nave"), lista or [Opcion(tr("La nave está vacía"), ayuda=tr("Trae coches de los pedidos."))]))

    def embarcar():
        def ops():
            n = len(p.exp()["coches"])
            if not n:
                return [Opcion(tr("No hay coches que embarcar"), ayuda=tr("Primero llena algún pedido."))]
            return [Opcion(tr('Embarcar sin más: {n} coches, unos {euros} euros. Riesgo de inspección: {riesgo} por ciento').format(n=n, euros=p.exp_valor_carga(), riesgo=int(p.exp_riesgo())),
                           _hacer(p, lambda: p.exp_embarcar(l), cerrar=True), ayuda=tr("Sale el contenedor con todo lo que hay en la nave. Si hay inspección, lo pierdes todo, te busca la policía y la nave queda precintada.")),
                    Opcion(tr('Untar al inspector, {coste} euros: el riesgo baja al {riesgo} por ciento').format(coste=p.exp_soborno(), riesgo=int(p.exp_riesgo(True))),
                           _hacer(p, lambda: p.exp_embarcar(l, soborno=True), cerrar=True), ayuda=tr("Pagas ahora, salga bien o mal. El riesgo no desaparece del todo."))]
        app.abrir(Menu(app, tr("Embarcar la carga"), ops, intro=tr("Pasan unas horas hasta que el contenedor sale. Cuantos más coches y más envíos seguidos, más fácil es una inspección")))

    def dejar():
        ok, texto = p.exp_meter_vehiculo(l, j.veh)
        if not ok:
            app.son("error")
        else:
            mm.refrescar(False)
        app.decir(texto, True)

    def ops():
        lista = []
        if j.veh is not None:
            v = j.veh
            lista.append(Opcion(lambda: tr('Meter {nombre} en la nave para un pedido').format(nombre=v.nombre) if j.veh is v else tr("Ya está dentro"), dejar,
                                ayuda=tr("Si alguien lo ha pedido y está en buen estado, se queda en la nave hasta que embarques la carga.")))
        lista += [
            Opcion(lambda: tr('Pedidos abiertos: {n}').format(n=sum(1 for x in p.exp_pedidos() if not x["lleno"])), pedidos,
                   ayuda=tr("Los coches que quieren los clientes de fuera, lo que pagan y cuándo caduca cada pedido. Los raros pagan más.")),
            Opcion(lambda: tr('Coches en la nave: {n} de {plazas}').format(n=len(p.exp()["coches"]), plazas=p.exp_plazas(l)), coches,
                   ayuda=tr("Los que ya tienes guardados, con su estado.")),
            Opcion(tr("Embarcar la carga"), embarcar, ayuda=tr("Mandas fuera todos los coches de la nave en un contenedor y cobras al momento, si no hay inspección.")),
        ] + _blanquear(p, l, I.AJ_EXP, como=tr("Haces facturas de exportación por")) + [_como(p)]
        return lista
    mm = _menu_lugar(p, l, ops, intro=tr('Hoy los de fuera pagan al {pct} por ciento').format(pct=int(p.exp_mercado())))


# ====================================================================== el almacén de contrabando
def contrabando(p, l):
    app = p.app
    if _no_se_puede(p, l):
        return
    if not p.imp_tuyo(l):
        _menu_lugar(p, l, _comprar(p, l, tr("el almacén")))
        return

    def rutas():
        def salir(r):
            return _hacer(p, lambda: p.con_empezar(l, r))

        def ops():
            lista = []
            for r in p.con_rutas_hoy():
                medio = tr("por mar") if r["medio"] == "mar" else tr("por aire")
                lista.append(Opcion(tr('{nombre}: {n} cajas de {mercancia}, a unos {valor} euros cada una. {medio}, de {desde} a {hasta}{ahora}').format(
                    nombre=r["nombre"], n=r["cajas"], mercancia=r["mercancia"], valor=r["valor"], medio=medio.capitalize(), desde=r["desde"], hasta=r["hasta"] % 24,
                    ahora=tr(". Es la hora") if p.con_hora_ok(r) else ""), salir(r), ayuda=r["desc"] or tr("Intro sale a por la carga.")))
            return lista or [Opcion(tr("Hoy no hay más rutas"), ayuda=tr("Mañana habrá otras."))]
        app.abrir(Menu(app, tr("Rutas de contrabando de hoy"), ops, intro=tr("Cada una se mueve solo a sus horas. Intro sale a por la carga")))

    def vender(n):
        def f():
            euros, texto = p.con_vender(l, n)
            if not euros:
                app.son("error")
            app.decir(texto, True)
            mm.refrescar(False)
        return f

    def ops():
        c = p.con()
        lote = I.AJ_CON.entero("venta_lote")
        return [
            Opcion(lambda: tr('Rutas de hoy: {n}').format(n=len(p.con_rutas_hoy())), rutas, ayuda=tr("Las cargas que esperan hoy: por mar, de noche, o por aire, en una pista escondida.")),
            Opcion(lambda: tr('Cajas guardadas: {n} de {tope}. Hoy pagan unos {precio} euros la caja').format(n=c["cajas"], tope=p.sis.seguridad.tope("almacen", I.AJ_CON.entero("almacen_tope")), precio=int(float(c.get("valor", 0)) * p.con_mercado() / 100.0)),
                   ayuda=tr("El precio cambia cada día. Cuantas más cajas guardes, más fácil es una redada.")),
            Opcion(tr('Vender {n} cajas').format(n=lote), vender(lote), ayuda=tr("Al precio de hoy, a un comprador de confianza. Dinero en mano y sin justificar.")),
            Opcion(tr("Vender todas las cajas"), vender(10 ** 6), ayuda=tr("Todas al precio de hoy.")),
        ] + p.sis.seguridad.opcion_ampliar("almacen", I.AJ_CON.entero("almacen_tope"), Opcion, lambda: mm.refrescar(False)) \
            + menus_contrabando.opciones_almacen(p, l, lambda: mm.refrescar(False)) \
            + _blanquear(p, l, I.AJ_CON, como=tr("Haces pasar por ventas del almacén")) + [_como(p)]      # ampliarlo (seguridad_privada.py, 1.8.5)
    mm = _menu_lugar(p, l, ops)


# ====================================================================== el taller de armas
def taller_armas(p, l):
    app = p.app
    if p.en_servidor:
        app.son("error")
        app.decir(tr('{nombre}. {desc} En un servidor en línea no hay taller de armas: el dinero lo arbitra el servidor. Para vender un arma a otro jugador, dásela en mano desde el menú de los jugadores que tienes cerca y que te pague con dinero: eso sí lo lleva el servidor.').format(nombre=l.nombre, desc=l.desc), True)
        return
    if _no_se_puede(p, l):
        return
    if not p.imp_tuyo(l):
        _menu_lugar(p, l, _comprar(p, l, tr("el taller")))
        return

    def pedidos():
        def entregar(x):
            return _hacer(p, lambda: p.arm_entregar(l, x))

        def ops():
            lista = [Opcion(tr('{banda}: {n} {arma}, a {precio} euros cada una. Caduca en {dias}. {desc}').format(
                banda=x["banda"], n=x["n"], arma=p.arm_nombre(x["arma"]), precio=x["precio"], dias=I._dias(int(x["hasta"]) - p.dia + 1), desc=x["desc"]).strip(), entregar(x),
                ayuda=tr("Intro sale a llevárselas: hacen falta las armas que piden. Se cobra al entregar, y la banda te aprecia más. A veces es una trampa, y a veces aparece la policía."))
                for x in p.arm_pedidos()]
            return lista or [Opcion(tr("Hoy no hay pedidos"), ayuda=tr("Mañana llamarán otros."))]
        app.abrir(Menu(app, tr("Pedidos de las bandas"), ops))

    def riesgo_txt():
        r = p.arm_riesgo()
        return tr("bajo") if r < 5 else tr("medio") if r < 15 else tr("alto")

    def ops():
        a = p.arm()
        precio = I.AJ_ARM.entero("material_precio")
        return [
            Opcion(lambda: tr('Armas hechas: {n} de {tope}. Material para {m} más. Riesgo de redada: {riesgo}').format(
                n=a["armas"], tope=I.AJ_ARM.entero("armas_tope"), m=int(a["material"]) // max(1, I.AJ_ARM.entero("material_por_arma")), riesgo=riesgo_txt()),
                ayuda=tr('Cada noche el taller fabrica hasta {n} armas, si tiene material. Cuanto más vendes, más se habla, y más fácil es una redada.').format(n=I.AJ_ARM.entero("produccion_dia"))),
            Opcion(tr('Comprar 5 lotes de material: {euros} euros').format(euros=5 * precio), _hacer(p, lambda: p.arm_material(5), lambda: mm), ayuda=tr("Acero, muelles y cañones sin marcar.")),
            Opcion(tr('Comprar 20 lotes de material: {euros} euros').format(euros=20 * precio), _hacer(p, lambda: p.arm_material(20), lambda: mm), ayuda=tr("Para muchos días de trabajo.")),
            Opcion(lambda: tr('Pedidos de las bandas: {n}').format(n=len(p.arm_pedidos())), pedidos, ayuda=tr("Lo que piden las bandas de la comarca, cuántas, a qué precio y hasta cuándo.")),
            *p.sis.taller_armas.opciones_lugar(l, Opcion),           # qué fabricar, existencias y mejoras (taller_modelos.py, 1.8.5)
            Opcion(tr('Vender {n} sueltas a {precio} euros cada una').format(n=I.AJ_ARM.entero("suelto_lote"), precio=p.arm_precio_suelto()),
                   lambda: (lambda r: (app.son("error") if not r[0] else p.son("dinero", cat="interfaz"), app.decir(r[1], True), mm.refrescar(False)))(p.arm_vender_suelto()),
                   ayuda=tr("A compradores sueltos, sin salir de aquí: menos dinero que un pedido, y se habla más del taller.")),
        ] + _blanquear(p, l, I.AJ_ARM, como=tr("Facturas trabajos de cerrajería por")) + [_como(p)]
    mm = _menu_lugar(p, l, ops)


# ====================================================================== los escondites del contrabando
def escondite(p, l):
    p.app.decir(tr('{nombre}. {desc} Aquí se recogen las cargas de contrabando: las rutas se eligen en un almacén tuyo.').format(nombre=l.nombre, desc=l.desc), True)


# ====================================================================== la discoteca
def opciones_discoteca(p, l, refrescar):
    """Lo que añade la discoteca al menú de un negocio tuyo marcado como discoteca en los datos."""
    if not p.es_discoteca(l) or p.imp_motivo():
        return []
    app = p.app
    d = p.disco(l)

    def elegir(tipo, titulo, ayuda, con_nadie=True):
        def abrir():
            def poner(ident):
                def f():
                    app.cerrar(m)
                    texto = p.disco_poner(l, tipo, ident)
                    if texto:
                        app.decir(texto, True)
                    refrescar()
                return f
            ops = [Opcion(tr('{nombre}{coste}. {desc}').format(nombre=o["nombre"].capitalize() if tipo == "musica" else o["nombre"],
                                                                coste=tr(', {coste} euros la noche').format(coste=o["coste"]) if o["coste"] else "", desc=o["desc"]).strip(),
                          poner(o["id"]), ayuda=ayuda) for o in I.opciones_disco(tipo)]
            if con_nadie:
                ops.append(Opcion(tr("Sin nadie"), poner(""), ayuda=tr("Te ahorras el sueldo, pero la discoteca lo nota.")))
            m = Menu(app, titulo, ops)
            app.abrir(m)
        return abrir

    def promo():
        def lanzar(o):
            def f():
                ok, texto = p.disco_promocionar(l, o["id"])
                if not ok and texto:
                    app.son("error")
                elif ok:
                    p.son("caja", cat="interfaz")
                if texto:
                    app.decir(texto, True)
                refrescar()
            return f
        app.abrir(Menu(app, tr("Promocionar la discoteca"), [Opcion(tr('{nombre}: {coste} euros, {dias}. {desc}').format(nombre=o["nombre"].capitalize(), coste=o["coste"], dias=I._dias(o["dias"]), desc=o["desc"]).strip(),
                                                                       lanzar(o), ayuda=tr("Se paga ahora y sube la fama cada noche mientras dura.")) for o in I.opciones_disco("promocion")]))

    def sotano():
        def mover(que, n):
            def f():
                app.decir(p.disco_sotano(l, que, n), True)
                m.refrescar(False)
            return f
        ops = []
        if p.imp_tuyos("contrabando"):
            ops += [Opcion(tr("Bajar 5 cajas del almacén de contrabando"), mover("cajas", 5), ayuda=tr("Aquí están más seguras que en el almacén.")),
                    Opcion(tr("Subir 5 cajas al almacén, para venderlas"), mover("cajas", -5), ayuda=tr("Las cajas se venden desde el almacén."))]
        if p.imp_tuyos("taller_armas"):
            ops += [Opcion(tr("Bajar 5 armas del taller"), mover("armas", 5), ayuda=tr("Si hay redada en el taller, estas no se las llevan.")),
                    Opcion(tr("Subir 5 armas al taller, para venderlas"), mover("armas", -5), ayuda=tr("Las armas se venden desde el taller."))]
        ops += p.sis.seguridad.opcion_ampliar("sotano", I.AJ_DIS.entero("sotano_tope"), Opcion) if ops else []      # ampliarlo (seguridad_privada.py, 1.8.5)
        m = Menu(app, lambda: tr('El sótano: {cajas} cajas y {armas} armas, de {tope}').format(cajas=d["cajas"], armas=d["armas"], tope=p.sis.seguridad.tope("sotano", I.AJ_DIS.entero("sotano_tope"))),
                 ops or [Opcion(tr("No tienes almacén ni taller de los que traer nada"), ayuda=tr("Compra el almacén de contrabando o el taller oculto."))])
        app.abrir(m)

    def nombre(campo):
        o = I.opcion_disco(d[campo])
        return o["nombre"] if o else tr("nadie")

    promo_txt = lambda: (tr('Promoción en marcha: {nombre}, {dias} más').format(nombre=I.opcion_disco(d["promo"])["nombre"], dias=I._dias(int(d["promo_hasta"]) - p.dia + 1))
                         if int(d.get("promo_hasta", -1)) >= p.dia and I.opcion_disco(d["promo"]) else tr("Promocionar la discoteca"))
    return [
        Opcion(lambda: tr('Discoteca. Fama: {fama} sobre 100. {moda}{noche}').format(fama=int(d["fama"]), moda=_moda_txt(p, d), noche=d["noche"] or tr("Aún no ha abierto contigo")),
               ayuda=tr("Cuánta gente viene depende de su fama. Cada noche baja un poco si no la cuidas: un buen DJ, la música de moda y las promociones la suben, y las peleas la hunden. "
                        "La moda de la semana es lo que más se baila en la ciudad, no lo que suena en tu discoteca: aquí suena siempre la música que tú eliges.")),
        Opcion(lambda: tr('DJ: {nombre}').format(nombre=nombre("dj")), elegir("dj", tr("Contratar un DJ"), tr("Cobra cada noche. Sube la fama, y más si pincha la música que tienes puesta.")),
               ayuda=tr("Intro elige el DJ entre los que hay, con lo que cobra cada noche, o te quedas sin ninguno.")),
        Opcion(lambda: tr('Seguridad: {nombre}').format(nombre=nombre("seg")), elegir("seguridad", tr("Contratar seguridad"), tr("Cobra cada noche. Para las peleas, y hace menos probable una redada.")),
               ayuda=tr("Intro elige quién lleva la puerta, con lo que cobra cada noche, o te quedas sin nadie.")),
        Opcion(lambda: tr('Música: {nombre}').format(nombre=nombre("musica")), elegir("musica", tr("Elegir la música"), tr("Cada música trae su público. La que está de moda esta semana, más."), con_nadie=False),
               ayuda=tr("Intro elige lo que suena, y se queda así hasta que tú la cambies: la moda de cada semana no la toca. Cada música trae su público; si coincide con la que se lleva esta semana, viene más gente.")),
        Opcion(promo_txt, promo, ayuda=tr("Carteles, anuncios o un famoso invitado: sube la fama unos días.")),
        Opcion(tr("El sótano"), sotano, ayuda=tr("Un sitio donde guardar cajas del contrabando y armas del taller, a salvo de las redadas de allí. Aquí solo puede haber redada si hay redada en la discoteca."))] \
        + _blanquear(p, l, I.AJ_DIS, factor=lambda: p.disco_blanqueo_factor(l), como=tr("Haces pasar por la caja de la noche"))


def _moda_txt(p, d):
    """Tu música y la moda de la semana, dichas aparte para que no se confundan."""
    moda = I.opcion_disco(p.disco_moda())
    tuya = I.opcion_disco(d["musica"])
    if not moda:
        return ""
    if tuya and tuya["id"] == moda["id"]:
        return tr("Pones {m}, que es justo lo que se lleva esta semana. ").format(m=moda["nombre"])
    if tuya:
        return tr("Tu música sigue siendo {t}; esta semana, entre la gente, se lleva {m}. ").format(t=tuya["nombre"], m=moda["nombre"])
    return tr("Esta semana, entre la gente, se lleva {m}. ").format(m=moda["nombre"])


# ====================================================================== sabotaje: lo que se añade al menú de un local de una empresa
def opciones_lugar(p, l, menu):
    """Desde un local de una empresa de la bolsa: sabotear uno de sus camiones o destrozar el local."""
    from . import bolsa as B
    if not isinstance(menu, Menu) or menu is p or p.imp_motivo() or p.de_servicio() or venta_lugares.es_tuyo(p, l):
        return                                                   # el tuyo no se sabotea, aunque fuera de una empresa rival
    extra = []
    for e in B.con_camiones_en(l.id):
        extra.append(Opcion(tr('Sabotear un camión de {empresa}').format(empresa=e["nombre"]), _hacer(p, (lambda e=e: p.sabotear_camion(l, e["id"]))),
                            ayuda=tr("Un encargo: perseguir y destrozar uno de sus camiones, o cortarle los frenos aparcado. Si sale bien, sus acciones caen y la competencia te paga algo. La policía te buscará.")))
    if B.duenas_de(l.id) and l.tipo != "banco":
        nombres = I._lista_txt([e["nombre"] for e in B.duenas_de(l.id)])
        extra.append(Opcion(tr('Destrozar el local, que es de {empresa}').format(empresa=nombres), _hacer(p, lambda: p.destrozar_local(l), cerrar=True),
                            ayuda=tr("Con algo en la mano que no sean los puños. Rompes lo que puedas y te vas: salta la alarma, te busca la policía, el local te recuerda y sus acciones caen.")))
    if not extra:
        return
    from .menus import SALIDAS
    fuente = menu._fuente
    textos = {o.texto for o in extra}

    def ops():                                                   # como el atraco: se quedan aunque el menú se vuelva a leer
        lista = list(fuente() if callable(fuente) else fuente)
        if any(o.texto in textos for o in lista):
            return lista
        pos = len(lista) - 1 if lista and lista[-1].texto.startswith(SALIDAS) else len(lista)
        lista[pos:pos] = extra
        return lista
    menu._fuente = ops
    menu.refrescar(False)
