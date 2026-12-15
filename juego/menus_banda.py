"""Los menús de tu banda como organización (1.8.1, issue 73): la sede, la caja, los que piden entrar, los rangos, las tareas
nuevas, cómo funciona y disolverla. Todo sale de Territorios, Tu banda, en el móvil. La mecánica está en banda_propia.py."""
from .i18n import tr

from . import banda_propia as BP


def _decir(p, texto, error=False):
    if error and texto:
        p.app.son("error")
    if texto:
        p.app.decir(texto, True)


def opciones_banda(p, Menu, Opcion, refrescar):
    """Las opciones que se añaden al menú Tu banda (sistemas.menu_banda)."""
    j = p.j
    bp = p.bp()

    def caja_txt():
        return tr('La caja de la banda: {n} euros').format(n=bp["caja"])

    def sede_txt():
        s = BP.sede(j)
        return tr('La sede: {sede}').format(sede=s["nombre"]) if s else tr("La sede: todavía no tenéis")

    def candidatos_txt():
        n = len([c for c in bp["candidatos"] if int(c.get("hasta", 0)) >= p.dia])
        return tr('Gente que pide entrar: {n}').format(n=n) if n else tr("Gente que pide entrar: nadie, de momento")

    def mando_txt():
        cub = p.bp_cubiertos()
        n = j.banda
        c = p.bp_rangos_cuenta()
        partes = [tr('{k} {r}').format(k=c.get(r["id"], 0), r=r["nombre"]) for r in BP.RANGOS if c.get(r["id"])]
        txt = tr('Rangos: {lista}').format(lista=", ".join(partes) if partes else tr("nadie todavía"))
        if n > cub:
            txt += tr('. Cuidado: {k} van sin nadie que se ocupe de ellos').format(k=n - cub)
        else:
            txt += tr('. El mando alcanza: puede ocuparse de {k}').format(k=cub)
        return txt

    from . import detenidos
    return detenidos.opciones_banda(p, Menu, Opcion, refrescar) + [          # los tuyos detenidos (detenidos.py, 1.8.3)
        Opcion(mando_txt, lambda: menu_rangos(p, Menu, Opcion),
               ayuda=tr("Cuántos tienes de cada rango y si el mando alcanza. Tú te ocupas de unos pocos; cada capo y el lugarteniente se ocupan de otros tantos. "
                        "Los que se quedan sin nadie se van enfriando. Intro explica los rangos.")),
        Opcion(sede_txt, lambda: menu_sede(p, Menu, Opcion, refrescar),
               ayuda=tr("La sede deja mantener a más gente. Se compra y se amplía por escalones; cada una pide barrios y fama, y cuesta algo cada medianoche.")),
        Opcion(caja_txt, lambda: menu_caja(p, Menu, Opcion, refrescar),
               ayuda=tr("Lo que cobran los tuyos por protección va a la caja. La paga de cada medianoche sale primero de ahí y luego de tu bolsillo. Puedes meter y sacar.")),
        Opcion(candidatos_txt, lambda: menu_candidatos(p, Menu, Opcion, refrescar),
               ayuda=tr("Con fama, gente de la calle pide entrar en tu banda. Entran como novatos y piden menos que reclutar a alguien a ciegas. Se cansan de esperar en unos días.")),
        *p.sis.banda_encargos.opciones_banda(Opcion),             # mandar a los tuyos a un trabajo por su cuenta (banda_encargos.py)
        *p.sis.estilos.opciones_banda(Opcion),                    # el estilo de tu banda: con código, territorio, contrabando o golpes (estilos.py)
        *p.sis.asociacion.opciones_banda(Opcion),                 # la asociación de bandas: cuota, acuerdos, fondo y congresos (asociacion_bandas.py)
        *_opciones_foro(p, Opcion, refrescar),                    # las tareas a varios a la vez y prestar un vehículo (1.8.3)
        Opcion(tr("Cómo funciona una banda grande: rangos, mando, tareas, sede y caja"), lambda: como_funciona(p, Menu, Opcion),
               ayuda=tr("Una explicación corta, con las cifras de tu partida.")),
        Opcion(tr("Disolver la banda"), lambda: confirmar_disolver(p, Menu, Opcion),
               ayuda=tr("Te pregunta antes. Los tuyos se despiden, los barrios vuelven a quien los tenía, te quedas la caja y una parte de lo invertido, "
                        "y las bandas que iban a por ti tardan unos días en olvidarte. Puedes volver a fundar otra más adelante.")),
    ]


def _opciones_foro(p, Opcion, refrescar=None):
    """Tareas a varios a la vez (tareas_grupo.py) y prestar un vehículo a uno de los tuyos (prestamo_vehiculos.py), con sus opciones."""
    from . import prestamo_vehiculos as PV, tareas_grupo as TG
    ops = []
    if TG.activo(p):
        ops.append(Opcion(tr("Tareas, a varios a la vez"), lambda: TG.menu_tareas(p, refrescar),
                          ayuda=tr("Eliges la tarea y sale la lista de los tuyos como casillas, con lo que hace cada uno: marcas con Espacio a los que quieras y confirmas. "
                                   "También para quitarles la tarea a varios. Con filtros: sin tarea, con tarea, con esta tarea o con otra.")))
    if PV.activo(p):
        ops.append(Opcion(lambda: tr("Prestar un vehículo para llevar mercancía a otra localidad") + (tr(": {n} de viaje").format(n=len(p.pres_lista())) if p.pres_lista() else ""),
                          lambda: PV.menu_prestar(p, None, refrescar),
                          ayuda=tr("Uno de los tuyos se lleva un vehículo tuyo guardado y mercancía de tus armarios, y la vende en otra localidad, donde se paga mejor. "
                                   "Vuelve al día siguiente a medianoche con el dinero. Por el camino puede haber un control, un accidente, o quedarse con todo si no te es leal.")))
    return ops


def menu_rangos(p, Menu, Opcion):
    app = p.app

    def ops():
        c = p.bp_rangos_cuenta()
        lista = []
        for r in BP.RANGOS:
            hueco = p.bp_hueco_rango(r)
            extra = tr('. Caben {k} más').format(k=hueco) if hueco is not None else ""
            lista.append(Opcion(tr('{nombre}: {k}. Cobra el {s} por ciento de la paga{extra}').format(nombre=r["nombre"].capitalize(), k=c.get(r["id"], 0), s=r["sueldo_pct"], extra=extra),
                                ayuda=r["desc"] + " " + (tr('Para llegar aquí: {m} méritos y lealtad {l}.').format(m=r["meritos"], l=r["lealtad"]) if r["meritos"] or r["lealtad"] else "")
                                + (tr(' Se ocupa de {k} de los tuyos.').format(k=r["a_cargo"]) if r["a_cargo"] else "")))
        lista.append(Opcion(tr('Tú te ocupas de {k}; con tus mandos, de {t}. Sois {n}').format(k=BP.AJ.entero("jefe_a_cargo"), t=p.bp_cubiertos(), n=p.j.banda),
                            ayuda=tr("Se asciende desde la ficha de cada uno, en Tu gente, uno por uno. Los méritos se ganan con cada día de tarea, cada golpe y cada defensa.")))
        lista += p.sis.ascensos.opciones_rangos(Opcion)          # quien espera un ascenso que no cabe (ascensos.py, 1.8.5)
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Los rangos de tu banda"), ops)
    app.abrir(m)


def sedes_banda_lista(p):
    """Tus sedes en el mapa, o ninguna si van como antes."""
    return p.sis.sedes.lista() if p.sis.sedes.activo() else []


def menu_sede(p, Menu, Opcion, refrescar=None):
    app, j = p.app, p.j

    def comprar(s):
        def hacer():
            ok, texto = p.bp_comprar_sede(s)
            if not (ok and p.sis.sedes.tras_comprar(texto)):     # con la opción de elegir, se pregunta el barrio (sedes_banda.py)
                _decir(p, texto)
            m.refrescar(False)
            if refrescar:
                refrescar()

        def f():
            iguales = sum(1 for x in p.sis.sedes.lista() if x.get("tipo") == s["id"]) if p.sis.sedes.activo() else 0
            if not iguales:
                return hacer()
            def si():                                            # ya tienes una así: se pregunta, no se compra otra con un Intro de más (foro 1066)
                app.cerrar(c)
                hacer()
            c = Menu(app, tr("Ya tienes {n} así. ¿Comprar otra?").format(n=iguales), [
                Opcion(tr("Sí, comprar otra: {e} euros").format(e=p.bp_precio_sede(s)), si, ayuda=tr("Una sede más, en otro de tus barrios si puede ser. Sus plazas se suman.")),
                Opcion(tr("No"), lambda: app.cerrar(c), ayuda=tr("No compras nada."))])
            app.abrir(c)
        return f

    def ops():
        from . import sedes_banda      # sedes_banda importa este módulo en su cabecera
        actual = BP.sede(j)
        lista = [Opcion((tr('Ahora: {sede}. Deja mantener a {k} más y cuesta {c} euros cada medianoche').format(sede=actual["nombre"], k=actual["plazas"], c=actual["mantenimiento"])
                         if actual else tr("Ahora no tenéis sede: os veis en la calle")) + tr('. Podéis ser {cupo}').format(cupo=p.bp_cupo()),
                        ayuda=tr("El cupo de la banda sale de tus barrios, de tu sede y de tu fama, hasta un tope.")) ]
        for s in BP.SEDES:
            if actual and s["plazas"] <= actual["plazas"] and not sedes_banda.mapa_activo(p):
                continue                                         # en el mapa se puede tener otra más, de cualquier tamaño (sedes_banda.py)
            motivo = p.bp_sede_motivo(s)
            iguales = sum(1 for x in sedes_banda_lista(p) if x.get("tipo") == s["id"])
            texto = (tr('{sede}: tienes {n}. Otra, {k} plazas más, por {e} euros').format(sede=s["nombre"].capitalize(), n=iguales, k=s["plazas"], e=p.bp_precio_sede(s)) if iguales
                     else tr('{sede}: {k} más, por {e} euros').format(sede=s["nombre"].capitalize(), k=s["plazas"], e=p.bp_precio_sede(s))) + (tr(". ") + motivo if motivo else "")
            lista.append(Opcion(texto, comprar(s), ayuda=s["desc"] + " " + tr('Pide {b} barrios y algo de fama. Cuesta {c} euros cada medianoche. Si ya tienes sede, te dan la mitad de lo que costó.').format(
                b=s["barrios_min"], c=s["mantenimiento"])))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("La sede de la banda"), ops)
    app.abrir(m)


def menu_caja(p, Menu, Opcion, refrescar=None):
    app = p.app
    bp = p.bp()

    def hecho(texto, error=False):
        _decir(p, texto, error)
        m.refrescar(False)
        if refrescar:
            refrescar()

    def meter(n):
        return lambda: hecho(p.bp_meter_caja(min(n, p.j.dinero) if n else p.j.dinero))

    def ops():
        lista = [Opcion(lambda: tr('Hay {n} euros. Tú llevas {d} encima. La paga de esta noche: {s}').format(n=bp["caja"], d=p.j.dinero, s=p.bp_nomina()),
                        ayuda=tr("La paga sale primero de la caja. Si entre la caja y tu bolsillo no llega, el menos leal se va y los demás se enfadan."))]
        lista.append(Opcion(tr("Sacar todo lo de la caja"), lambda: hecho(p.bp_sacar_caja()),
                            ayuda=tr("Es dinero negro: lo de la protección no se puede justificar.")))
        for n in (100, 500, 1000):
            lista.append(Opcion(tr('Meter {n} euros en la caja').format(n=n), meter(n), ayuda=tr("Para que la paga de los tuyos no te pille sin dinero encima.")))
        lista.append(Opcion(tr("Meter todo lo que llevas encima"), meter(0), ayuda=tr("Para que la paga de los tuyos no te pille sin dinero encima.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("La caja de la banda"), ops)
    app.abrir(m)


def menu_candidatos(p, Menu, Opcion, refrescar=None):
    app = p.app
    bp = p.bp()

    def aceptar(c):
        def f():
            ok, texto = p.bp_aceptar_candidato(c)
            _decir(p, texto, not ok)
            m.refrescar(False)
            if refrescar:
                refrescar()
        return f

    def rechazar(c):
        def f():
            _decir(p, p.bp_rechazar_candidato(c))
            m.refrescar(False)
        return f

    def ops():
        vivos = [c for c in bp["candidatos"] if int(c.get("hasta", 0)) >= p.dia]
        lista = []
        for c in vivos:
            dias = int(c["hasta"]) - p.dia + 1
            lista.append(Opcion(tr('{n}: nervios {v} y lealtad {l}. Espera {d} días más. Aceptar, {e} euros').format(n=c["n"], v=c.get("nervios", 50), l=c.get("lealtad", 50), d=dias, e=p.bp_precio_candidato()),
                                aceptar(c), ayuda=tr("Intro le acepta: entra como novato. Para rechazarle, la opción siguiente.")))
            lista.append(Opcion(tr('Rechazar a {n}').format(n=c["n"]), rechazar(c), ayuda=tr('Le dices a {n} que no. Se va sin hacer ruido.').format(n=c["n"])))
        if not lista:
            lista.append(Opcion(tr("Nadie pide entrar ahora mismo"), ayuda=tr("Cuanta más fama tengas, más gente se acerca. Hace falta sitio en la banda.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Gente que pide entrar en tu banda"), ops)
    app.abrir(m)


def como_funciona(p, Menu, Opcion):
    app, j = p.app, p.j
    aj = BP.AJ
    lineas = [
        tr('El tamaño. Puedes mantener a {base} más uno por cada barrio, lo que quepa en tu sede y uno más por cada {f} puntos de fama (hasta {fm}), hasta un tope de {t}. Ahora, {cupo}.').format(
            base=aj.entero("cupo_base"), f=aj.entero("fama_por_plaza"), fm=aj.entero("fama_plazas_max"), t=BP.tope(p.j), cupo=p.bp_cupo()),
        tr('Contigo, pocos a la vez. Cuando llamas a los tuyos vienen como mucho {k}: primero los que tienen la tarea de acompañarte, luego los de más rango. Los que vigilan, defienden o cobran siguen a lo suyo.').format(k=aj.entero("acompanan_max")),
        tr("Los rangos. Se entra de novato y se sube a soldado, capo y lugarteniente con méritos y lealtad. Cada rango cobra más y rinde más. Si alguien se ha ganado el ascenso y no se lo das, se queja y se enfría; degradar duele mucho."),
        tr('El mando. Tú te ocupas de {k}; cada capo y el lugarteniente, de otros tantos. Quien se queda sin nadie que se ocupe de él pierde lealtad cada día.').format(k=aj.entero("jefe_a_cargo")),
        tr("Las tareas, desde la ficha de cada uno. Vigilar un barrio frustra ataques y cuida su lealtad. Defenderlo suma defensa y planta cara a los ataques, con heridos y alguna baja, "
           "pero solo cuenta cuando atacan el barrio a medianoche: no es un guardaespaldas en la calle. "
           "Cobrar protección llena la caja, pero al barrio no le gusta y la policía puede detenerle. Con el contenido para adultos, también vender y cocinar."),
        tr("La policía. Con mucha gente tuya en la calle, de vez en cuando detienen a alguno unos días."),
        tr('La caja. Lo de la protección va a la caja, y la paga de cada medianoche sale primero de ahí. Hay {n} euros.').format(n=p.bp()["caja"]),
        tr('Disolverla. Los tuyos se despiden, los barrios vuelven a la banda que los tenía antes o quedan libres, te quedas la caja y el {pct} por ciento de lo que has invertido. Las bandas que iban a por ti tardan unos {d} días en olvidarte, y puede que alguna venga a buscarte. Luego, a los {r} días, puedes fundar otra.').format(
            pct=aj.entero("devolucion_pct"), d=aj.entero("calma_dias"), r=aj.entero("refundar_dias")),
    ]
    ops = [Opcion(t, ayuda=tr("Una explicación corta, con las cifras de tu partida.")) for t in lineas] + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    m = Menu(app, tr("Cómo funciona una banda grande"), ops)
    app.abrir(m)


def confirmar_disolver(p, Menu, Opcion):
    app, j = p.app, p.j
    motivo = p.bp_disolver_motivo()
    if motivo:
        _decir(p, motivo, True)
        return

    def si():
        app.cerrar(conf)
        while app.pila and getattr(app.pila[-1], "_es_banda", False):
            app.cerrar(app.pila[-1])
        texto = p.bp_disolver()
        _decir(p, texto)
        from . import menus_juego
        menus_juego.autoguardar(p)

    resumen = tr('¿Disuelves {banda}? Se van {k} de los tuyos, devuelves {b} barrios, te quedas {c} euros de la caja y recuperas {d} de lo invertido').format(
        banda=j.banda_nombre or tr("tu banda"), k=j.banda, b=len(j.territorios), c=p.bp()["caja"], d=p.bp_devolucion())
    conf = Menu(app, resumen, [
        Opcion(tr("No, sigo al frente"), lambda: app.cerrar(conf), ayuda=tr("No cambia nada.")),
        Opcion(tr("Sí, disolver la banda"), si,
               ayuda=tr("No se puede deshacer. Vuelves a ir por libre: sin gente, sin barrios y sin sede. Las bandas enemigas tardan unos días en olvidarte.")),
    ])
    app.abrir(conf)


def opciones_miembro(p, f, Opcion, hecho):
    """Ascender y degradar, en la ficha de alguien de tu banda (golpes.menu_miembro)."""
    def ascender():
        ok, texto = p.bp_ascender(f)
        hecho(texto) if ok else _decir(p, texto, False)

    def degradar():
        ok, texto = p.bp_degradar(f)
        hecho(texto) if ok else _decir(p, texto, True)

    def asc_txt():
        sig, motivo = p.bp_ascenso(f)
        if sig is None:
            return tr('Ascender a {n}: ya tiene el rango más alto').format(n=f["n"])
        return tr('Ascender a {n} a {r}').format(n=f["n"], r=BP.rango_txt(f, sig)) + (". " + motivo if motivo else "")

    return [Opcion(asc_txt, ascender, ayuda=tr("Con méritos y lealtad bastantes, sube un rango: cobra más, rinde más y, si es capo o lugarteniente, se ocupa de otros. Le hace más leal.")),
            Opcion(lambda: tr('Degradar a {n}').format(n=f["n"]), degradar, ayuda=tr("Baja un rango y cobra menos. Le sienta muy mal: pierde mucha lealtad."))]


def opciones_tarea(p, f, Opcion, poner):
    """Las tareas de la banda que no dependen del contenido para adultos (golpes.menu_tarea)."""
    from .sistemas import _nombre_barrio
    j = p.j
    base = poner

    def poner(t, texto):                                         # quien se va a un barrio deja de ir contigo
        g = base(t, texto)

        def h():
            if t != "acompanar":
                for e in [e for e in p.personas if getattr(e, "de_banda", False) and getattr(e, "bid", None) == f["id"]]:
                    p.personas.remove(e)
            g()
        return h
    ops = [Opcion(tr("Acompañarte: de los primeros en venir cuando llamas"), poner("acompanar", tr('{n} irá contigo cuando llames a los tuyos.').format(n=f["n"])),
                  ayuda=tr("Cuando llamas a tu gente vienen pocos a la vez: los que tienen esta tarea, primero.")),]
    for bid in j.territorios:
        nombre = _nombre_barrio(p, bid)[0]
        ops.append(Opcion(tr('Vigilar {b}').format(b=nombre), poner("vigilar:" + bid, tr('{n} vigilará {b}: avisará si viene alguien y cuidará el barrio.').format(n=f["n"], b=nombre)),
                          ayuda=tr("Puede frustrar un ataque antes de que empiece, y el barrio se siente cuidado: su lealtad sube cada día.")))
        ops.append(Opcion(tr('Defender {b}').format(b=nombre), poner("defender:" + bid, tr('{n} defenderá {b}.').format(n=f["n"], b=nombre)),
                          ayuda=tr("Suma defensa ante un asalto y planta cara a los ataques, pero solo cuando atacan el barrio a medianoche: no te protege en la calle. En la pelea puede salir herido o caer.")))
        ops.append(Opcion(tr('Cobrar protección en {b}').format(b=nombre), poner("proteccion:" + bid, tr('{n} cobrará protección a los negocios de {b}. Lo traerá a la caja.').format(n=f["n"], b=nombre)),
                          ayuda=tr("Cada medianoche deja dinero en la caja de la banda. Al barrio no le gusta, y pueden detenerle por extorsión.")))
    ops += p.sis.banda_negocios.opciones_tarea(f, poner)        # llevar un negocio tuyo, de día o de noche (issue 140)
    ops += p.sis.banda_tareas.opciones_tarea(f, poner)          # robar coches, seguir, cobrar, reclutar, carteles... (issue 139)
    from . import prestamo_vehiculos as PV
    if PV.activo(p) and p.modo_adulto() and p.capo_activo() and not p.pres_de(f):
        ops.append(Opcion(tr("Llevar mercancía a otra localidad en un vehículo tuyo"), lambda: PV.menu_prestar(p, f),
                          ayuda=tr("Eliges el vehículo y la localidad. Vuelve al día siguiente a medianoche con el dinero, si todo va bien.")))
    return ops
