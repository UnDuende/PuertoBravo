"""Los almacenes por localidad en el móvil: capacidad, compras, ventas, mínimos de aviso, vehículos y repartos a tus locales.

Todo se lee antes de cobrar: cada compra, venta, envío o lote dice qué, cuánto y de qué caja sale, y se confirma.
"""
from . import almacenes_locales as almacen, gestion_locales as gestion, lotes_almacenes as lotes
from .formato import euros
from .i18n import tr
from .menus import EntradaTexto, Menu, Opcion, pedir_numero

AYUDA_DATO = tr("Solo informa. Flechas para seguir leyendo.")


def dato(texto):
    """Una línea que solo se lee."""
    return Opcion(texto, ayuda=AYUDA_DATO)


def confirmar(app, texto, accion):
    """Pregunta sí o no; con sí, hace la acción."""
    def si():
        app.cerrar(m)
        accion()
    m = Menu(app, texto, [Opcion(tr("No, volver"), lambda: app.cerrar(m), ayuda=tr("No hace nada y vuelve atrás.")),
                          Opcion(tr("Sí, confirmar"), si, ayuda=tr("Hace lo que dice el título de este menú."))])
    app.abrir(m)


def informar(p, error, exito, sonido="reponer"):
    """Dice cómo ha ido, con su sonido: el de la acción si ha salido bien y el de error si no."""
    p.app.son("error" if error else sonido)
    p.app.decir(error or exito, True)


def abrir(p):
    app = p.app

    def ops():
        filas = [Opcion(almacen.nombre_localidad(p, mid) + (tr(": con almacén") if mid in p.j.almacenes.almacenes else tr(": sin almacén")),
                        lambda mid=mid: menu(p, mid), ayuda=tr("Intro abre el almacén de esta localidad: abrirlo, comprar, vender, mandar género a tus locales y sus vehículos."))
                 for mid in almacen.localidades(p)]
        if p.j.almacenes.almacenes:
            filas.append(Opcion(tr("Surtir todos los locales"), lambda: surtir_todo(p),
                                ayuda=tr("Un lote revisable con la reposición de todas las localidades, solo desde tus almacenes. Lo que el almacén no cubre "
                                         "queda sin pedir y se dice en la revisión. No cobra hasta confirmar.")))
            filas.append(Opcion(tr("Cotizar llenado de todos mis almacenes"), lambda: cotizar_llenado(p),
                                ayuda=tr("Calcula una compra conjunta para llenar todos tus almacenes con la caja común. No cobra hasta confirmar.")))
        return filas or [dato(tr("No tienes negocios con mostrador."))]
    app.abrir(Menu(app, tr("Almacenes por localidad"), ops))


def cotizar_llenado(p, mids=None, actualizado=None):
    app = p.app
    oferta = almacen.cotizar_llenado(p, mids)
    saldo, filas = oferta
    n = sum(cant for _, linea, *_ in filas for _, _, cant, _ in linea)
    total = sum(precio for _, linea, *_ in filas for _, _, _, precio in linea)
    activos = sum(bool(linea) for _, linea, *_ in filas)
    titulo = tr("Llenado: {n} almacenes, {unidades} unidades; total {coste} de la caja común, que tiene {saldo}.").format(
        n=activos, unidades=n, coste=euros(total), saldo=euros(saldo))
    ops = []
    if not n:
        ops.append(dato(tr("No hay espacio libre ni secciones para abastecer.")))
    elif total > saldo:
        ops.append(dato(tr("Faltan {euros} en la caja común. No se comprará nada.").format(euros=euros(total - saldo))))
    else:
        def aplicar():
            error = almacen.comprar_llenado(p, mids, oferta)
            if not error:
                app.cerrar(revision)
                if actualizado:
                    actualizado()
            informar(p, error, tr("Llenado registrado. Solo se cobró de la caja común."), "carga_cajas")
        ops.append(Opcion(tr("Confirmar compra completa"), lambda: confirmar(app, titulo, aplicar),
                          ayuda=tr("Compra todo lo de esta revisión con la caja común. Si algo ha cambiado, no compra nada.")))
    for mid, linea, *_ in filas:
        nombre = almacen.nombre_localidad(p, mid)
        if not linea:
            ops.append(dato(tr("{localidad}: sin compra.").format(localidad=nombre)))
            continue
        detalle = [dato(tr("{seccion}: {n} unidades, {euros}.").format(seccion=sec, n=cant, euros=euros(precio))) for _, sec, cant, precio in linea]
        sub = tr("{localidad}: {n} unidades, {euros}.").format(localidad=nombre, n=sum(x[2] for x in linea), euros=euros(sum(x[3] for x in linea)))
        ops.append(Opcion(sub, lambda sub=sub, detalle=detalle: app.abrir(Menu(app, sub, detalle)),
                          ayuda=tr("Intro lee lo que se compraría para este almacén, sección por sección.")))
    revision = Menu(app, titulo, ops)
    app.abrir(revision)


def _capacidad(p, mid, refrescar):
    def asignar(n):
        ok = almacen.configurar(p, mid, n)
        refrescar()
        informar(p, "" if ok else tr("La capacidad no puede ser menor que lo que ya hay dentro ni mayor que {n} unidades.").format(
            n=almacen.AJ.entero("capacidad_tope")), tr("Capacidad guardada."), "carga_cajas")
    pedir_numero(p.app, tr("Capacidad del almacén, en unidades. Hasta {n}").format(n=almacen.AJ.entero("capacidad_tope")), asignar,
                 tope=almacen.AJ.entero("capacidad_tope"))


def _comprar(p, mid, refrescar):
    app = p.app

    def seccion(sid, nombre):
        def cotizar(n):
            coste = almacen.coste_compra(p, mid, sid, n)
            texto = tr("¿Comprar {n} unidades de {seccion} por {euros} de la caja común?").format(n=n, seccion=nombre, euros=euros(coste))

            def hacer():
                error = almacen.comprar(p, mid, sid, n, coste)
                refrescar()
                informar(p, error, tr("Género guardado en el almacén. La caja común tiene {euros}.").format(euros=euros(p.j.almacenes.caja)), "carga_cajas")
            confirmar(app, texto, hacer)
        queda = almacen.libre(p, mid)
        if queda > 0:
            pedir_numero(app, tr("Cuántas unidades compras. Caben {n}").format(n=queda), cotizar, tope=queda)
        else:
            informar(p, tr("No queda espacio en el almacén."), "")
    lista = [Opcion(tr("{seccion}: diez unidades cuestan {euros}").format(seccion=dato_[0], euros=euros(almacen.coste_compra(p, mid, sid, 10))),
                    lambda sid=sid, dato_=dato_: seccion(sid, dato_[0]),
                    ayuda=tr("Intro pide cuántas unidades; luego se lee el precio y se confirma."))
             for sid, dato_ in almacen.catalogo(p, mid).items()]
    app.abrir(Menu(app, tr("Comprar género para el almacén"), lista or [dato(tr("Tus locales de aquí no venden nada que se pueda guardar."))]))


def _vender(p, mid, refrescar):
    app = p.app
    d = p.j.almacenes.almacenes[mid]

    def seccion(sid, nombre, hay):
        def cotizar(n):
            importe = almacen.precio_venta(p, mid, sid, n)
            texto = tr("¿Vender {n} unidades de {seccion} por {euros}? El dinero va a la caja común.").format(n=n, seccion=nombre, euros=euros(importe))

            def hacer():
                error = almacen.vender(p, mid, sid, n, importe)
                refrescar()
                informar(p, error, tr("Vendido. La caja común tiene {euros}.").format(euros=euros(p.j.almacenes.caja)), "dinero")
            confirmar(app, texto, hacer)
        pedir_numero(app, tr("Cuántas unidades vendes. Hay {n}").format(n=hay), cotizar, tope=hay)
    lista = [Opcion(tr("{seccion}: {n} unidades").format(seccion=almacen.nombre_en(p, mid, sid), n=n),
                    lambda sid=sid, n=n: seccion(sid, almacen.nombre_en(p, mid, sid), n),
                    ayuda=tr("Te pagan el {pct} por ciento de lo que cuesta comprarlo. Intro pide cuántas unidades y se confirma.").format(pct=almacen.AJ.entero("venta_pct")))
             for sid, n in sorted(d["stock"].items()) if int(n) > 0]
    app.abrir(Menu(app, tr("Vender género del almacén"), lista or [dato(tr("El almacén está vacío."))]))


def _flota(p, mid, refrescar):
    app = p.app

    def asignar(n):
        ok = almacen.asignar(p, mid, n)
        refrescar()
        informar(p, "" if ok else tr("Ese vehículo no está disponible."), tr("Vehículo asignado al reparto."), "menu_ok")

    def quitar(n):
        ok = almacen.quitar(p, mid, n)
        refrescar()
        informar(p, "" if ok else tr("Ese vehículo está de reparto: espera a que vuelva."), tr("Vehículo quitado del reparto."), "menu_ok")
    lista = [Opcion(tr("{vehiculo}: carga {n}").format(vehiculo=veh, n=n), lambda k=k: asignar(k),
                    ayuda=tr("Asigna al reparto de este almacén una pickup o furgoneta tuya que esté en esta localidad. Con ella, el flete es más barato."))
             for k, veh, n in almacen.vehiculos(p, mid) if k not in almacen.asignados(p, mid)]
    lista += [Opcion(tr("Quitar el vehículo número {n}").format(n=n), lambda n=n: quitar(n), ayuda=tr("Deja de usarlo para repartir. Si está de reparto, espera a que vuelva."))
              for n in almacen.asignados(p, mid)]
    app.abrir(Menu(app, tr("Vehículos de reparto"), lista or [dato(tr("No tienes pickups ni furgonetas en esta localidad."))]))


def _enviar(p, mid, refrescar):
    app = p.app
    st = p.j.almacenes

    def elegir_local(local, e):
        def elegir_seccion(sid, nombre):
            def cotizar(n):
                o = almacen.cotizar_envio(p, local, e, sid, n)
                if o is None:
                    return informar(p, tr("No se puede enviar: mira el género del almacén, lo que cabe en el local, sus cajas y su tope diario."), "")
                coste, veh, de_local, de_comun, _ = o
                texto = tr("¿Mandar {n} unidades de {seccion} a {local} con {medio}? Flete: {euros}; {de_local} de la caja del local y {de_comun} de la caja común.").format(
                    n=n, seccion=nombre, local=local.nombre, medio=almacen.nombre_reparto(p, mid, veh), euros=euros(coste),
                    de_local=euros(de_local), de_comun=euros(de_comun))

                def hacer():
                    error = almacen.enviar(p, local.id, sid, n, o)
                    refrescar()
                    informar(p, error, tr("Género en camino a {local}.").format(local=local.nombre))
                confirmar(app, texto, hacer)
            tope = min(int(st.almacenes[mid]["stock"].get(sid, 0)), almacen.hueco(p, local, e, sid))
            if tope <= 0:
                return informar(p, tr("En {local} no cabe más {seccion}.").format(local=local.nombre, seccion=nombre), "")
            pedir_numero(app, tr("Cuántas unidades envías. Hasta {n}").format(n=tope), cotizar, tope=tope)
        lista = [Opcion(tr("{seccion}: {n} en el almacén, caben {caben}").format(seccion=s["nombre"], n=st.almacenes[mid]["stock"][s["id"]],
                                                                                caben=almacen.hueco(p, local, e, s["id"])),
                        lambda s=s: elegir_seccion(s["id"], s["nombre"]), ayuda=tr("Intro pide cuántas unidades; luego se lee el flete y se confirma."))
                 for s, _ in almacen.secciones(p, local, e) if int(st.almacenes[mid]["stock"].get(s["id"], 0)) > 0]
        app.abrir(Menu(app, local.nombre, lista or [dato(tr("En el almacén no hay nada que venda este local."))]))
    app.abrir(Menu(app, tr("Enviar a un negocio"), [Opcion(l.nombre, lambda l=l, e=e: elegir_local(l, e), ayuda=tr("Intro elige qué le mandas."))
                                                   for l, e in almacen.locales_en(p, mid)] or [dato(tr("Ya no tienes locales en esta localidad."))]))


def _minimos(p, mid):
    app = p.app
    d = p.j.almacenes.almacenes[mid]

    def poner(sid, nombre):
        def guardar(t):
            t = str(t).strip()
            if not t.isdecimal() or int(t) > int(d["capacidad"]):
                return informar(p, tr("Escribe un mínimo de cero a la capacidad del almacén."), "")
            n = int(t)
            if n:
                d.setdefault("minimos", {})[sid] = n
            else:
                d.setdefault("minimos", {}).pop(sid, None)
            d.setdefault("avisados", {}).pop(sid, None)
            sub.refrescar(False)
            informar(p, "", tr("Mínimo de aviso guardado. No se compra nada solo."), "menu_ok")
            almacen.avisar_minimos(p)
        app.abrir(EntradaTexto(app, tr("Mínimo de aviso de {seccion}; cero lo apaga").format(seccion=nombre), guardar, maximo=4))

    def opciones():
        return [Opcion(tr("{seccion}: {n} unidades, aviso por debajo de {minimo}").format(seccion=dato_[0], n=d["stock"].get(sid, 0),
                                                                                         minimo=(d.get("minimos") or {}).get(sid, 0)),
                       lambda sid=sid, dato_=dato_: poner(sid, dato_[0]),
                       ayuda=tr("Intro cambia el mínimo. Si el almacén baja de ahí, se avisa con un sonido; no se compra nada."))
                for sid, dato_ in almacen.catalogo(p, mid).items()] or [dato(tr("Tus locales de aquí no venden nada que se pueda guardar."))]
    sub = Menu(app, tr("Mínimos de aviso del almacén"), opciones)
    app.abrir(sub)


def _cerrar(p, mid, m):
    def hacer():
        ok = almacen.cerrar(p, mid)
        informar(p, "" if ok else tr("Solo se cierra vacío y sin nada de camino: vende o manda antes lo que tenga."), tr("Almacén cerrado."), "menu_ok")
        if ok:
            p.app.cerrar(m)
    confirmar(p.app, tr("¿Cerrar el almacén de {localidad}?").format(localidad=almacen.nombre_localidad(p, mid)), hacer)


def menu(p, mid):
    app, st = p.app, p.j.almacenes

    def refrescar():
        m.refrescar(False)

    def ops():
        d = st.almacenes.get(mid)
        if d is None:
            return [Opcion(tr("Abrir un almacén aquí"), lambda: _capacidad(p, mid, refrescar),
                           ayuda=tr("Uno por localidad con negocios tuyos. Eliges cuántas unidades caben; abrirlo no cuesta nada y no trae género."))]
        lista = [dato(tr("Ocupación: {n} de {tope} unidades.").format(n=sum(int(x) for x in d["stock"].values()), tope=d["capacidad"]))]
        salidas = sum(almacen.salidas_en_camino(p, mid).values())
        if salidas:
            lista.append(dato(tr("{n} unidades de camino a tus locales.").format(n=salidas)))
        lista += [dato(tr("{seccion}: {n} unidades.").format(seccion=almacen.nombre_en(p, mid, sid), n=n)) for sid, n in sorted(d["stock"].items())]
        vehiculos = {k: (nombre, capacidad) for k, nombre, capacidad in almacen.vehiculos(p, mid)}
        ahora = almacen.minuto(p)
        for numero in almacen.asignados(p, mid):
            veh, capacidad_vehiculo = vehiculos.get(numero, (tr("Vehículo {n}").format(n=numero), 0))
            viaje = next((r for r in p.sis.clientela.repartos() if r.get("vehiculo") == numero), None)
            if viaje:
                lista.append(dato(tr("{vehiculo}: de reparto, vuelve en {n} minutos.").format(vehiculo=veh, n=max(0, viaje["llega"] - ahora))))
            elif capacidad_vehiculo:
                lista.append(dato(tr("{vehiculo}: disponible, carga {n}.").format(vehiculo=veh, n=capacidad_vehiculo)))
            else:
                lista.append(dato(tr("{vehiculo}: no está disponible.").format(vehiculo=veh)))
        lista += [
            Opcion(tr("Reponer lo que falta"), lambda: planificar(p, mid, refrescar),
                   ayuda=tr("Un lote revisable de esta localidad, solo desde tu almacén, para los locales con política activa. Lo que el almacén no tiene "
                            "queda sin pedir y se dice. No cobra hasta confirmar.")),
            Opcion(tr("Enviar género a un local"), lambda: _enviar(p, mid, refrescar),
                   ayuda=tr("Mandas tú lo que quieras a un local de aquí. Se paga solo el flete, con su caja y la caja común.")),
            Opcion(tr("Abastecer el almacén"), lambda: _comprar(p, mid, refrescar), ayuda=tr("Compras género para el almacén con la caja común.")),
            Opcion(tr("Cotizar llenado de este almacén"), lambda: cotizar_llenado(p, [mid], refrescar),
                   ayuda=tr("Calcula lo que cuesta llenar todo el espacio libre, repartido entre las secciones. No cobra hasta confirmar.")),
            Opcion(tr("Vender género del almacén"), lambda: _vender(p, mid, refrescar),
                   ayuda=tr("Recuperas dinero de lo guardado: te pagan una parte de lo que costó, a la caja común.")),
            Opcion(tr("Mínimos de aviso del almacén"), lambda: _minimos(p, mid), ayuda=tr("Por debajo de cuántas unidades de cada sección se avisa, con su sonido.")),
            Opcion(tr("Vehículos de reparto"), lambda: _flota(p, mid, refrescar), ayuda=tr("Asignas o quitas tus pickups y furgonetas de esta localidad.")),
            Opcion(tr("Cambiar la capacidad"), lambda: _capacidad(p, mid, refrescar), ayuda=tr("No puede quedar por debajo de lo que hay dentro y de camino.")),
            Opcion(tr("Cerrar el almacén"), lambda: _cerrar(p, mid, m), ayuda=tr("Solo vacío y sin nada de camino.")),
        ]
        return lista

    m = Menu(app, tr("Almacén de {localidad}").format(localidad=almacen.nombre_localidad(p, mid)), ops)
    app.abrir(m)


def _genero_txt(p, mid, lid, g):
    par = next(((l, e) for l, e in almacen.locales_en(p, mid) if l.id == lid), None)
    nombres = {s["id"]: s["nombre"] for s, _ in almacen.secciones(p, *par)} if par else {}
    return ", ".join(tr("{n} de {seccion}").format(n=n, seccion=nombres.get(s, almacen.nombre_en(p, mid, s))) for s, n in g.items())


def filas_lote(p, mid, oferta):
    """Las filas de la revisión de un lote: viajes, lo que el almacén no cubre, lo que paga cada local y los que quedan fuera."""
    filas = []
    nombre = {lid: (p.lugares[lid].nombre if lid in p.lugares else lid) for lid in {*oferta["pagos"], *oferta["faltan"], *oferta["excluidos"]}}
    for _, quien, porte, paradas in oferta["viajes"]:
        filas.append(dato(tr("Viaje de {quien}, flete {euros}.").format(quien=quien, euros=euros(porte))))
        for lid, eta, g in paradas:
            local = p.lugares[lid].nombre
            if any((lid, sid) in oferta.get("extras", []) for sid in g):
                filas.append(dato(tr("{local}: {genero}; llega en unos {minutos} minutos y aprovecha la ruta para completar.").format(
                    local=local, genero=_genero_txt(p, mid, lid, g), minutos=eta)))
            else:
                filas.append(dato(tr("{local}: {genero}; llega en unos {minutos} minutos.").format(local=local, genero=_genero_txt(p, mid, lid, g), minutos=eta)))
    for lid, g in oferta["faltan"].items():
        filas.append(dato(tr("Sin género en el almacén para {local}: {genero}. No se pide al proveedor; llena el almacén.").format(
            local=nombre[lid], genero=_genero_txt(p, mid, lid, g))))
    for lid, (coste, propia, comun) in oferta["pagos"].items():
        filas.append(dato(tr("{local} paga {euros}: {de_local} de su caja y {de_comun} de la caja común.").format(
            local=nombre[lid], euros=euros(coste), de_local=euros(propia), de_comun=euros(comun))))
    for lid, motivo in oferta["excluidos"].items():
        filas.append(dato(tr("{local} queda fuera: {motivo}.").format(local=nombre[lid], motivo=gestion.motivo_txt(motivo))))
    return filas


def planificar(p, mid, refrescar):
    app = p.app
    oferta = lotes.cotizar(p, mid, almacen.minuto(p) // 1440)
    total = sum(x[0] for x in oferta["pagos"].values())
    unidades = sum(sum(g.values()) for *_, paradas in oferta["viajes"] for _, _, g in paradas)
    faltan = sum(sum(g.values()) for g in oferta["faltan"].values())
    titulo = tr("{n} locales, {viajes} viajes, {unidades} unidades del almacén y {faltan} que el almacén no tiene; total {euros}.").format(
        n=len(oferta["pagos"]), viajes=len(oferta["viajes"]), unidades=unidades, faltan=faltan, euros=euros(total))
    filas = filas_lote(p, mid, oferta)

    def aplicar():
        if lotes.confirmar(p, mid, almacen.minuto(p), oferta):
            app.cerrar(revision)
            refrescar()
            informar(p, "", tr("Reposición en camino. No se ha comprado nada para el almacén."))
        else:
            informar(p, tr("Cambió el plan. Vuelve a revisar el lote; no se ha cobrado nada."), "")
    if oferta["pagos"]:
        filas.insert(0, Opcion(tr("Confirmar este lote"), lambda: confirmar(app, titulo, aplicar), ayuda=tr("Cobra lo que dice cada local y pone en camino los viajes.")))
    revision = Menu(app, titulo, filas or [dato(tr("No falta nada en tus locales con política activa."))])
    app.abrir(revision)


def surtir_todo(p):
    """«Surtir todos los locales»: el lote de cada localidad con almacén, en una revisión. Se hace cada localidad que sigue igual y cabe."""
    app = p.app
    ofertas = lotes.cotizar_todo(p, almacen.minuto(p) // 1440)
    total = sum(x[0] for o in ofertas.values() for x in o["pagos"].values())
    titulo = tr("Reposición de {n} localidades; total {euros}.").format(n=len(ofertas), euros=euros(total))
    filas = []
    for mid, oferta in ofertas.items():
        filas.append(dato(tr("Localidad: {localidad}.").format(localidad=almacen.nombre_localidad(p, mid))))
        filas.extend(filas_lote(p, mid, oferta))

    def aplicar():
        hechas, fallidas = lotes.confirmar_todo(p, almacen.minuto(p), ofertas)
        app.cerrar(revision)
        partes = []
        if hechas:
            partes.append(tr("Reposición en camino en {lista}.").format(lista=", ".join(almacen.nombre_localidad(p, m) for m in hechas)))
        for mid, motivo in fallidas:
            partes.append(tr("En {localidad} no se ha hecho nada: {motivo}.").format(localidad=almacen.nombre_localidad(p, mid), motivo=gestion.motivo_txt(motivo)))
        informar(p, "" if hechas else " ".join(partes), " ".join(partes))
    if any(o["pagos"] for o in ofertas.values()):
        filas.insert(0, Opcion(tr("Confirmar este lote"), lambda: confirmar(app, titulo, aplicar),
                               ayuda=tr("Se hace cada localidad que no ha cambiado y se puede pagar; de las demás se dice por qué no.")))
    revision = Menu(app, titulo, filas or [dato(tr("No falta nada en tus locales con política activa."))])
    app.abrir(revision)
