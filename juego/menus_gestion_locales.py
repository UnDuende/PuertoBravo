"""Panel por teclado de stock, repartos y políticas de los negocios propios."""
from . import dependiente, gestion_locales as gestion, menus_almacenes_locales
from .i18n import tr
from .menus import EntradaTexto, Menu, Opcion, pedir_numero


def opciones_movil(p):
    if p.en_servidor or not p.sis.clientela.activa() or not p.sis.clientela.negocios():
        return []
    return [Opcion(tr("Gestión de stock de tus negocios"), lambda: abrir(p),
                   ayuda=tr("Consulta por local qué se acaba, qué viene en camino y cuánto puede gastar el encargado."))]


def abrir(p):
    app, st = p.app, p.j.clientela

    def lista(filtro):
        def ops():
            filas = []
            for l, e in sorted(p.sis.clientela.negocios(), key=lambda x: (x[0].mapa, x[0].nombre)):
                pedidos = p.sis.clientela.en_camino(l)
                motivo = gestion.motivo_txt(st.incidencias.get(l.id))
                minimo = (gestion.politica(p, l.id).minimo if gestion.politica(p, l.id) else 0)
                bajo = sum(int((e.get("genero") or {}).get(s["id"], 0)) <= minimo for s, _ in gestion.secciones(p, l, e))
                if filtro == "atencion" and not (motivo or bajo) or filtro == "reparto" and not pedidos:
                    continue
                filas.append(Opcion(tr("{local}, {mapa}: {bajo} secciones con poco stock, {pendientes} repartos").format(
                    local=l.nombre, mapa=p.mapas[l.mapa].nombre, bajo=bajo, pendientes=len(pedidos)) + (". " + motivo if motivo else ""),
                    lambda l=l: detalle(p, [l.id], l.nombre), ayuda=tr("Intro lee el detalle y permite ajustar la reposición.")))
            return filas or [Opcion(tr("No hay negocios en esta lista"))]
        app.abrir(Menu(app, tr("Negocios"), ops))

    app.abrir(Menu(app, tr("Gestión de stock de tus negocios"), [
        Opcion(tr("Necesitan atención"), lambda: lista("atencion")),
        Opcion(tr("Tienen repartos en camino"), lambda: lista("reparto")),
        Opcion(tr("Todos los negocios con mostrador"), lambda: lista("todos")),
        Opcion(tr("Caja común de los negocios"), lambda: fondo(p)),
        Opcion(tr("Almacenes por localidad"), lambda: menus_almacenes_locales.abrir(p)),
        Opcion(tr("Configurar todos los locales"), lambda: detalle(p, [l.id for l, _ in p.sis.clientela.negocios()], tr("Todos los locales")),
               ayuda=tr("Aplica los mismos límites a todos tus negocios con mostrador. Luego puedes ajustar cada uno.")),
    ]))


def detalle(p, ids, nombre):
    app, st = p.app, p.j.clientela
    tope = gestion.CAPACIDAD_MOSTRADOR
    objetivo_inicial = dependiente.AJ.entero("genero_tope")
    ids = list(ids)
    actual = st.politicas.get(ids[0]) if len(ids) == 1 else None
    d = dict(actual or {"minimo": min(3, tope - 1), "objetivo": objetivo_inicial, "tope_diario": 0, "reserva": 0, "activa": False})
    tocado = set()                                  # en bloque, «activa» solo se pisa si la cambias aquí a propósito

    def cambiar(k, titulo, n_max):
        def guardar(t):
            t = str(t).strip()
            if not t.isdecimal() or not 0 <= int(t) <= n_max:
                app.decir(tr("Cantidad no válida."), True)
                return
            d[k] = int(t)
            m.refrescar()
        app.abrir(EntradaTexto(app, titulo, guardar, maximo=8))

    def guardar():
        if not 0 <= d["minimo"] < d["objetivo"] <= tope:
            return app.decir(tr("El umbral debe ser menor que el objetivo y el objetivo no puede superar el estante."), True)
        vigentes = {l.id for l, _ in p.sis.clientela.negocios()}
        for lid in set(ids) & vigentes:
            nuevo = dict(d)
            if len(ids) > 1 and "activa" not in tocado and lid in st.politicas:
                nuevo["activa"] = bool(st.politicas[lid].get("activa"))
            st.politicas[lid] = nuevo
        app.cerrar(m)
        app.decir(tr("Ajustes de stock guardados."), True)

    def saldo(lid):
        return tr("Reserva del local: {euros} euros").format(euros=st.reservas.get(lid, 0))

    def pedido(lid, sid, nombre_seccion, excepcion=False):
        def contexto():
            l, e = next(((l, e) for l, e in p.sis.clientela.negocios() if l.id == lid), (None, None))
            return l, e, p.dia * 1440 + int(p.reloj % 1440)
        l, e, ahora = contexto()
        if l is None:
            return app.decir(tr("Ese negocio ya no está disponible."), True)
        if excepcion:
            oferta, problema = gestion.cotizar_excepcion(p, l, e, sid, ahora)
            if oferta is None:
                return app.decir(gestion.motivo_txt(problema), True)
            _, n, coste, reserva, comun, exceso, *_ = oferta

            def hacer_excepcion():
                actual, estado, minuto = contexto()
                error = gestion.pedir_excepcion(p, actual, estado, sid, minuto, oferta) if actual else "cambio"
                m.refrescar(False)
                app.decir(gestion.motivo_txt(error) if error else tr("Pedido excepcional registrado. El tope diario no cambia."), True)

            texto = tr("¿Autorizar solo este pedido? {local}, {n} unidades de {seccion}. Total {coste} euros: {reserva} de la reserva y {comun} de la caja común. Supera el tope diario en {exceso} euros.").format(
                local=l.nombre, n=n, seccion=nombre_seccion, coste=coste, reserva=reserva, comun=comun, exceso=exceso)
            return menus_almacenes_locales.confirmar(app, texto, hacer_excepcion)
        oferta = gestion.cotizar(p, l, e, sid, ahora, manual=True)
        n, coste, problema = oferta
        if not n or problema:
            return app.decir(gestion.motivo_txt(problema or "lleno"), True)
        def hacer():
            l, e, ahora = contexto()
            problema = gestion.pedir(p, l, e, sid, ahora, oferta, manual=True) if l else "cambio"
            m.refrescar(False)
            app.decir(gestion.motivo_txt(problema) if problema else tr("Pedido registrado."), True)
        texto = tr("¿Pedir {n} unidades de {seccion} por {euros} euros, dentro del tope del local?").format(n=n, seccion=nombre_seccion, euros=coste)
        menus_almacenes_locales.confirmar(app, texto, hacer)

    def recuperar_reserva(lid):
        n = int(st.reservas.get(lid, 0))
        if n <= 0:
            return
        def hacer():
            actual = int(st.reservas.get(lid, 0))
            if actual != n:
                return app.decir(tr("Cambió el saldo. Revisa otra vez la reserva."), True)
            st.reservas.pop(lid, None)
            st.fondo_comun += n
            m.refrescar(False)
            app.decir(tr("Reserva traspasada a la caja común."), True)
        menus_almacenes_locales.confirmar(app, tr("¿Traspasar {n} euros de la reserva del local a la caja común?").format(n=n), hacer)

    def ops():
        lista = []
        if len(ids) == 1:
            lid = ids[0]
            local, e = next(((l, e) for l, e in p.sis.clientela.negocios() if l.id == lid), (None, None))
            if local:
                for s, _ in gestion.secciones(p, local, e):
                    n = int((e.get("genero") or {}).get(s["id"], 0))
                    previsto = gestion.previsto(p, local, s["id"], n)
                    lista.append(Opcion(tr("{seccion}: {n} en estante, {llegan} en camino").format(seccion=s["nombre"], n=n, llegan=max(0, previsto - n)),
                                        lambda s=s: pedido(lid, s["id"], s["nombre"]), ayuda=tr("Intro cotiza el pedido sin cobrar todavía.")))
                ahora = p.dia * 1440 + int(p.reloj % 1440)
                for s, _ in gestion.secciones(p, local, e):
                    oferta, _ = gestion.cotizar_excepcion(p, local, e, s["id"], ahora)
                    if oferta is not None:
                        lista.append(Opcion(tr("Autorizar solo este pedido: {seccion}").format(seccion=s["nombre"]),
                                            lambda s=s: pedido(lid, s["id"], s["nombre"], excepcion=True),
                                            ayuda=tr("Lee el precio y cuánto sale de cada caja antes de decidir. No sube el tope diario.")))
                for r in sorted(p.sis.clientela.en_camino(local), key=lambda r: r["llega"]):
                    lista.append(Opcion(tr("Reparto en {n} minutos: {quien}").format(n=max(0, r["llega"] - ahora), quien=r["empresa"])))
            lista.append(Opcion(saldo(lid)))
            if st.reservas.get(lid, 0) > 0:
                lista.append(Opcion(tr("Traspasar la reserva a la caja común"), lambda lid=lid: recuperar_reserva(lid)))
        lista.append(Opcion(lambda: tr("Reposición gestionada: {estado}").format(estado=tr("sí") if d["activa"] else tr("no")),
                            lambda: (d.update(activa=not d["activa"]), tocado.add("activa"), m.refrescar()), ayuda=tr("Al guardar, sustituye en este local la reposición general de Opciones. Con no, solo se hacen los pedidos que confirmes.")))
        for k, txt, n_max in (("minimo", tr("Pedir al quedar esta cantidad por sección"), tope - 1),
                              ("objetivo", tr("Cantidad deseada por sección"), tope),
                              ("tope_diario", tr("Tope diario de gasto en euros"), 10**7),
                              ("reserva", tr("Reserva que el local guarda antes de pagarte, en euros"), 10**7)):
            lista.append(Opcion(lambda k=k, txt=txt: f"{txt}: {d[k]}", lambda k=k, txt=txt, n_max=n_max: cambiar(k, txt, n_max)))
        lista.append(Opcion(tr("Guardar ajustes"), guardar, ayuda=tr("No hace un pedido ahora ni cambia el método de cobro.")))
        return lista
    m = Menu(app, nombre, ops)
    app.abrir(m)


def fondo(p):
    app, st = p.app, p.j.clientela

    def monto(origen):
        titulo = tr("Cuántos euros aportas desde el banco") if origen == "banco" else tr("Cuántos euros aportas desde el efectivo")
        def revisar(n):
            def aceptar():
                if not gestion.aportar(p, origen, n):
                    app.decir(tr("No tienes esa cantidad disponible."), True)
                else:
                    app.cerrar(confirma)
                    m.refrescar(False)
                    app.decir(tr("Aporte registrado. La caja común tiene {n} euros.").format(n=st.fondo_comun), True)
            confirma = Menu(app, tr("¿Aportar {n} euros a la caja común?").format(n=n), [
                Opcion(tr("Confirmar aporte"), aceptar), Opcion(tr("No aportar"), lambda: app.cerrar(confirma))])
            app.abrir(confirma)
        pedir_numero(app, titulo, revisar)

    m = Menu(app, tr("Caja común de los negocios"), [
        Opcion(lambda: tr("Saldo disponible: {n} euros").format(n=st.fondo_comun)),
        Opcion(tr("Aportar desde el banco"), lambda: monto("banco")),
        Opcion(tr("Aportar desde el efectivo"), lambda: monto("dinero")),
    ])
    app.abrir(m)
