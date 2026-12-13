"""Compras, capacidad y asignación de reparto desde el panel de stock."""
from . import almacenes_locales as almacen, gestion_locales as gestion, lotes_almacenes as lotes
from .i18n import tr
from .logistica_locales import coste_pedido
from .menus import Menu, Opcion, pedir_numero


def abrir(p):
    app = p.app
    mapas = {l.mapa for l, _ in p.sis.clientela.negocios()}
    filas = [Opcion(p.mapas[mid].nombre, lambda mid=mid: menu(p, mid)) for mid in sorted(mapas)]
    if p.j.clientela.almacenes:
        filas.append(Opcion(tr("Surtir todos los locales"), lambda: surtir_todo(p),
                           ayuda=tr("Un lote revisable con la reposición de todas las localidades, solo desde tus almacenes. Lo que el almacén no cubre queda sin pedir y se avisa en la revisión. No cobra hasta confirmar.")))
        filas.append(Opcion(tr("Cotizar llenado de todos mis almacenes"), lambda: cotizar_llenado(p),
                           ayuda=tr("Calcula una compra conjunta para todos tus almacenes existentes. No cobra hasta confirmar.")))
    app.abrir(Menu(app, tr("Almacenes por localidad"), filas))


def confirmar(app, texto, accion):
    def si():
        app.cerrar(m)
        accion()
    m = Menu(app, texto, [Opcion(tr("No, volver"), lambda: app.cerrar(m)), Opcion(tr("Sí, confirmar"), si)])
    app.abrir(m)


def cotizar_llenado(p, mids=None, actualizado=None):
    app = p.app
    oferta = almacen.cotizar_llenado(p, mids)
    saldo, filas = oferta
    n = sum(cant for _, linea, *_ in filas for _, _, cant, _ in linea)
    total = sum(euros for _, linea, *_ in filas for _, _, _, euros in linea)
    activos = sum(bool(linea) for _, linea, *_ in filas)
    titulo = tr("Llenado: {n} almacenes, {unidades} unidades; total {coste} euros de la caja común. Saldo {saldo} euros.").format(
        n=activos, unidades=n, coste=total, saldo=saldo)
    ops = []
    if not n:
        ops.append(Opcion(tr("No hay espacio libre ni secciones para abastecer")))
    elif total > saldo:
        ops.append(Opcion(tr("Faltan {n} euros en la caja común. No se comprará nada.").format(n=total-saldo)))
    else:
        def aplicar():
            error = almacen.comprar_llenado(p, mids, oferta)
            if not error:
                app.cerrar(revision)
                if actualizado:
                    actualizado()
            app.decir(error or tr("Llenado registrado. Solo se cobró de la caja común."), True)
        ops.append(Opcion(tr("Confirmar compra completa"), lambda: confirmar(app, titulo, aplicar)))
    for mid, linea, _, _, _ in filas:
        nombre = p.mapas[mid].nombre if mid in p.mapas else mid
        if not linea:
            ops.append(Opcion(tr("{nombre}: sin compra").format(nombre=nombre)))
            continue
        detalle = [Opcion(tr("{seccion}: {n} unidades, {euros} euros").format(seccion=sec,n=cant,euros=precio)) for _,sec,cant,precio in linea]
        sub = tr("{nombre}: {n} unidades, {euros} euros").format(nombre=nombre,n=sum(x[2] for x in linea),euros=sum(x[3] for x in linea))
        ops.append(Opcion(sub, lambda sub=sub, detalle=detalle: app.abrir(Menu(app,sub,detalle)), ayuda=tr("Intro lee el detalle de lo que se compraría para este almacén.")))
    revision = Menu(app,titulo,ops)
    app.abrir(revision)


def menu(p, mid):
    app, st = p.app, p.j.clientela
    nombre = p.mapas[mid].nombre

    def informar(error, exito):
        m.refrescar(False)
        app.son("error" if error else "reponer")
        app.decir(error or exito, True)

    def capacidad():
        def asignar(n):
            ok = almacen.configurar(p, mid, n)
            informar("" if ok else tr("La capacidad no puede ser inferior al stock que ya tienes."), tr("Capacidad guardada."))
        pedir_numero(app, tr("Capacidad del almacén, en unidades"), asignar, tope=almacen.AJ.entero("capacidad_tope"))

    def compra():
        def seccion(sid, dato):
            def cotizar(n):
                coste, _ = coste_pedido(n, dato[1], 0)
                texto = tr("¿Comprar {n} unidades de {s} por {euros} euros de la caja común?").format(n=n, s=dato[0], euros=coste)
                confirmar(app, texto, lambda: informar(almacen.comprar(p, mid, sid, n, coste), tr("Género guardado en el almacén.")))
            queda = d["capacidad"] - sum(d["stock"].values()) - sum(almacen.salidas_en_camino(p, mid).values())
            if queda > 0:
                pedir_numero(app, tr("Cuántas unidades compras"), cotizar, tope=queda)
            else:
                app.decir(tr("No queda espacio en el almacén."), True)
        d = st.almacenes[mid]
        lista = [Opcion(dato[0], lambda sid=sid, dato=dato: seccion(sid, dato)) for sid, dato in almacen.catalogo(p, mid).items()]
        app.abrir(Menu(app, tr("Comprar género para el almacén"), lista))

    def flota():
        def asignar(n):
            ok = almacen.asignar(p, mid, n)
            informar("" if ok else tr("El vehículo no está disponible."), tr("Asignación actualizada."))
        lista = [Opcion(tr("{veh}: capacidad {n}").format(veh=veh, n=n), lambda k=k: asignar(k),
                        ayuda=tr("Solo pickups y furgonetas propias disponibles en esta localidad."))
                 for k, veh, n in almacen.vehiculos(p, mid)]
        def quitar(n):
            ok = almacen.quitar(p, mid, n)
            informar("" if ok else tr("Ese vehículo está en reparto."), tr("Asignación quitada."))
        for n in almacen.asignados(p, mid):
            lista.append(Opcion(tr("Quitar vehículo asignado número {n}").format(n=n), lambda n=n: quitar(n)))
        app.abrir(Menu(app, tr("Asignar un vehículo de reparto"), lista))

    def enviar():
        def elegir_local(local, e):
            def elegir_seccion(sid):
                def cotizar(n):
                    o = almacen.cotizar_envio(p, local, e, sid, n)
                    if o is None:
                        return app.decir(tr("No se puede enviar: revisa el stock, el espacio, las cajas y el tope diario del local."), True)
                    coste, veh, reserva, comun, *_ = o
                    medio = tr("reparto propio") if veh else tr("reparto contratado")
                    texto = tr("¿Mandar {n} unidades a {l} con {medio}? Flete: {euros} euros, {reserva} de la reserva del local y {comun} de la caja común.").format(
                        n=n, l=local.nombre, euros=coste, medio=medio, reserva=reserva, comun=comun)
                    confirmar(app, texto, lambda: informar(almacen.enviar(p, local.id, sid, n, o), tr("Género en camino.")))
                pedir_numero(app, tr("Cuántas unidades envías"), cotizar, tope=int(st.almacenes[mid]["stock"].get(sid, 0)))
            lista = [Opcion(tr("{s}: hay {n} en el almacén").format(s=s["nombre"], n=st.almacenes[mid]["stock"][s["id"]]),
                            lambda sid=s["id"]: elegir_seccion(sid)) for s, _ in gestion.secciones(p, local, e)
                     if st.almacenes[mid]["stock"].get(s["id"], 0) > 0]
            app.abrir(Menu(app, local.nombre, lista or [Opcion(tr("No hay género que sirva para este local"))]))
        app.abrir(Menu(app, tr("Enviar a un negocio"), [Opcion(l.nombre, lambda l=l, e=e: elegir_local(l, e))
                                                       for l, e in almacen.locales_en(p, mid)]))

    def planificar():
        ahora = p.dia * 1440 + int(p.reloj % 1440)
        oferta = lotes.cotizar(p, mid, ahora // 1440)
        viajes, pagos = oferta["viajes"], oferta["pagos"]
        total = sum(x[0] for x in pagos.values())
        propio = sum(sum(g.values()) for _, _, _, paradas in viajes for _, _, g in paradas)
        faltan_n = sum(sum(g.values()) for g in oferta["faltan"].values())
        titulo = tr("{n} locales, {viajes} viajes; {propio} unidades del almacén, {fuera} sin stock en el almacén; total {total} euros").format(
            n=len(pagos), viajes=len(viajes), propio=propio, fuera=faltan_n, total=total)
        filas = filas_lote(p, mid, oferta)
        def aplicar():
            minuto = p.dia * 1440 + int(p.reloj % 1440)
            if lotes.confirmar(p, mid, minuto, oferta):
                app.cerrar(revision)
                informar("", tr("Reposición registrada. No se compró stock para el almacén."))
            else:
                app.decir(tr("Cambió el plan. Sal y vuelve a revisar el lote; no se ha cobrado nada."), True)
        if pagos:
            filas.insert(0, Opcion(tr("Confirmar este lote"), lambda: confirmar(app, titulo, aplicar)))
        revision = Menu(app,titulo,filas or [Opcion(tr("No hay faltantes para este lote"))])
        app.abrir(revision)

    def minimos():
        d = st.almacenes[mid]
        def poner(sid,nombre):
            from .menus import EntradaTexto
            def guardar(t):
                t = str(t).strip()
                if not t.isdecimal() or int(t) > d["capacidad"]:
                    return app.decir(tr("Escribe un mínimo de cero a la capacidad del almacén."),True)
                n = int(t)
                if n:
                    d.setdefault("minimos",{})[sid]=n
                else:
                    d.setdefault("minimos",{}).pop(sid,None)
                d.setdefault("avisados",{}).pop(sid,None)
                lotes.avisar_minimos(p)
                sub.refrescar(False)
                app.decir(tr("Mínimo de aviso actualizado. No se compra género automáticamente."),True)
            app.abrir(EntradaTexto(app,tr("Mínimo de aviso de {seccion}; cero apaga el aviso").format(seccion=nombre),guardar,maximo=4))
        def opciones():
            return [Opcion(tr("{s}: {n} unidades, mínimo de aviso {minimo}").format(s=dato[0], n=d["stock"].get(sid,0), minimo=d.get("minimos",{}).get(sid,0)),
                           lambda sid=sid,dato=dato: poner(sid,dato[0])) for sid,dato in almacen.catalogo(p,mid).items()]
        sub=Menu(app,tr("Mínimos de aviso del almacén"),opciones)
        app.abrir(sub)

    def ops():
        d = st.almacenes.get(mid)
        lista = [Opcion(tr("Configurar capacidad"), capacidad, ayuda=tr("Uno por localidad con negocios propios. No añade género.")),
                 Opcion(tr("Reponer lo que falta"), planificar, ayuda=tr("Un lote revisable de esta localidad, solo desde tu almacén. Lo que no cubra queda sin pedir y se avisa."))]
        if d is not None:
            lista.insert(0, Opcion(tr("Ocupación: {n} de {tope}").format(n=sum(d["stock"].values()), tope=d["capacidad"])))
            salidas = sum(almacen.salidas_en_camino(p, mid).values())
            if salidas:
                lista.append(Opcion(tr("{n} unidades en traslado").format(n=salidas)))
            nombres = almacen.catalogo(p, mid)
            for sid, n in sorted(d["stock"].items()):
                lista.append(Opcion(tr("{s}: {n} unidades").format(s=nombres.get(sid, (sid,))[0], n=n)))
            vehiculos = {k: (nombre, capacidad) for k, nombre, capacidad in almacen.vehiculos(p, mid)}
            ahora = p.dia * 1440 + int(p.reloj % 1440)
            for numero in almacen.asignados(p, mid):
                veh, capacidad_vehiculo = vehiculos.get(numero, (tr("Vehículo {n}").format(n=numero), 0))
                viaje = next((r for r in st.repartos if r.get("vehiculo") == numero), None)
                estado = (tr("en reparto, quedan {n} minutos").format(n=max(0, viaje["llega"] - ahora)) if viaje else
                          tr("disponible, capacidad {n}").format(n=capacidad_vehiculo) if capacidad_vehiculo else tr("no disponible"))
                lista.append(Opcion(f"{veh}: {estado}"))
            lista.extend([Opcion(tr("Mínimos de aviso del almacén"), minimos), Opcion(tr("Abastecer el almacén"), compra), Opcion(tr("Cotizar llenado de este almacén"), lambda: cotizar_llenado(p, [mid], lambda: m.refrescar(False))), Opcion(tr("Enviar género a un local"), enviar),
                          Opcion(tr("Asignar un vehículo de reparto"), flota)])
        return lista

    m = Menu(app, tr("Almacén: {nombre}").format(nombre=nombre), ops)
    app.abrir(m)


def filas_lote(p, mid, oferta):
    """Las filas de la revisión de un lote de reposición: viajes, lo que el almacén no cubre, pagos por local y los que quedan fuera."""
    viajes, faltan, pagos = oferta["viajes"], oferta["faltan"], oferta["pagos"]
    filas = []
    def genero_txt(lid, g):
        par = next(((l, e) for l, e in almacen.locales_en(p, mid) if l.id == lid), None)
        nombres = {s["id"]: s["nombre"] for s, _ in gestion.secciones(p, *par)} if par else {}
        return ", ".join(f"{n} {nombres.get(s, s)}" for s, n in g.items())
    for _, quien, porte, paradas in viajes:
        filas.append(Opcion(tr("Viaje de {quien}, porte {porte} euros").format(quien=quien, porte=porte)))
        for lid, eta, g in paradas:
            extra = tr("; aprovecha la ruta para completar stock") if any((lid, sid) in oferta.get("extras", []) for sid in g) else ""
            filas.append(Opcion(tr("{local}: {genero}; llega en unos {minutos} minutos de juego").format(local=p.lugares[lid].nombre, genero=genero_txt(lid, g), minutos=eta) + extra))
    for lid, g in faltan.items():
        filas.append(Opcion(tr("Sin stock en el almacén para {local}: {genero}. No se pide a proveedor; llena el almacén para el próximo lote.").format(local=p.lugares[lid].nombre, genero=genero_txt(lid, g))))
    for lid,(coste,propia,comun,_,_) in pagos.items():
        filas.append(Opcion(tr("{local}: {coste} euros, {propia} de su reserva y {comun} de la caja común").format(
            local=p.lugares[lid].nombre, coste=coste, propia=propia, comun=comun)))
    for lid,error in oferta["excluidos"].items():
        filas.append(Opcion(tr("{local}: queda fuera. {motivo}").format(local=p.lugares[lid].nombre, motivo=gestion.motivo_txt(error))))
    return filas


def surtir_todo(p):
    """«Surtir todos los locales»: la misma revisión de «Reponer lo que falta», juntando todas las localidades. Todo o nada."""
    app = p.app
    ahora = p.dia * 1440 + int(p.reloj % 1440)
    ofertas = lotes.cotizar_todo(p, ahora // 1440)
    total = sum(x[0] for o in ofertas.values() for x in o["pagos"].values())
    titulo = tr("Reposición de {n} localidades; total {total} euros").format(n=len(ofertas), total=total)
    filas = []
    for mid, oferta in ofertas.items():
        mapa = p.mapas.get(mid)
        filas.append(Opcion(tr("Localidad: {nombre}").format(nombre=mapa.nombre if mapa else mid)))
        filas.extend(filas_lote(p, mid, oferta))
    def aplicar():
        minuto = p.dia * 1440 + int(p.reloj % 1440)
        if lotes.confirmar_todo(p, minuto, ofertas):
            app.cerrar(revision)
            app.decir(tr("Reposición registrada. No se compró stock para los almacenes."), True)
        else:
            app.decir(tr("Cambió el plan. Sal y vuelve a revisar el lote; no se ha cobrado nada."), True)
    if any(o["pagos"] for o in ofertas.values()):
        filas.insert(0, Opcion(tr("Confirmar este lote"), lambda: confirmar(app, titulo, aplicar)))
    revision = Menu(app, titulo, filas or [Opcion(tr("No hay faltantes para este lote"))])
    app.abrir(revision)
