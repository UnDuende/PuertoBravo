"""La gestión de stock de tus negocios en el móvil: qué se acaba, qué viene, la política de cada local, la caja común, la
limpieza automática y los almacenes (menus_almacenes_locales.py)."""
from . import almacenes_locales as alm, gestion_locales as gestion, menus_almacenes_locales as malm
from .formato import euros
from .i18n import tr
from .menus import EntradaTexto, Menu, Opcion, pedir_numero

dato, confirmar, informar = malm.dato, malm.confirmar, malm.informar


def opciones_movil(p):
    if not alm.activo(p) or not p.sis.clientela.negocios():
        return []
    return [Opcion(tr("Gestión de stock de tus negocios"), lambda: abrir(p),
                   ayuda=tr("Por local, qué se acaba y qué viene de camino; la política con la que repone el encargado, la caja común, la limpieza "
                            "automática y los almacenes de cada localidad. Mientras no actives la política de un local, repone como dice Opciones."))]


def _local(p, lid):
    return next(((l, e) for l, e in p.sis.clientela.negocios() if l.id == lid), (None, None))


def abrir(p):
    app, st = p.app, p.j.almacenes

    def lista(filtro):
        def ops():
            filas = []
            for l, e in sorted(p.sis.clientela.negocios(), key=lambda x: (x[0].mapa, x[0].nombre)):
                pedidos = p.sis.clientela.en_camino(l)
                motivo = "; ".join(filter(None, (gestion.motivo_txt(st.incidencias.get(l.id)), gestion.motivo_txt(st.limpieza_avisos.get(l.id)))))
                plan = gestion.politica(p, l.id)
                minimo = plan.minimo if plan else 0
                bajo = sum(int((e.get("genero") or {}).get(s["id"], 0)) <= minimo for s, _ in alm.secciones(p, l, e))
                if filtro == "atencion" and not (motivo or bajo) or filtro == "reparto" and not pedidos:
                    continue
                texto = tr("{local}, {localidad}: {bajo} secciones con poco género, {repartos} repartos de camino.").format(
                    local=l.nombre, localidad=alm.nombre_localidad(p, l.mapa), bajo=bajo, repartos=len(pedidos))
                if motivo:
                    texto = tr("{texto} Atención: {motivo}.").format(texto=texto, motivo=motivo)
                filas.append(Opcion(texto, lambda l=l: detalle(p, [l.id], l.nombre), ayuda=tr("Intro abre el local: su género, su política, su caja y su limpieza.")))
            return filas or [dato(tr("No hay negocios en esta lista."))]
        app.abrir(Menu(app, tr("Negocios"), ops))

    def ops():
        out = [Opcion(tr("Necesitan atención"), lambda: lista("atencion"), ayuda=tr("Los locales con poco género o con algo que no se pudo hacer, y por qué.")),
               Opcion(tr("Tienen repartos en camino"), lambda: lista("reparto"), ayuda=tr("Los locales a los que va género.")),
               Opcion(tr("Todos los negocios con mostrador"), lambda: lista("todos"), ayuda=tr("Todos tus locales con mostrador.")),
               Opcion(lambda: tr("Caja común de los negocios: {euros}").format(euros=euros(st.caja)), lambda: fondo(p),
                      ayuda=tr("Con ella paga el encargado lo que no cubre la caja de cada local. Intro para meter o sacar dinero.")),
               Opcion(tr("Almacenes por localidad"), lambda: malm.abrir(p), ayuda=tr("Un almacén por localidad: género guardado, vehículos y repartos a tus locales.")),
               Opcion(tr("Configurar todos los locales"), lambda: detalle(p, [l.id for l, _ in p.sis.clientela.negocios()], tr("Todos los locales")),
                      ayuda=tr("Pone la misma política a todos tus negocios con mostrador. Luego puedes ajustar cada uno."))]
        if gestion.limpieza_activa(p):
            out.append(Opcion(tr("Limpieza automática de todos los locales"), lambda: limpieza_todos(p),
                              ayuda=tr("Pone en todos tus locales por debajo de cuánta limpieza la hace el encargado al cierre. No toca el género ni las cajas.")))
        return out
    app.abrir(Menu(app, tr("Gestión de stock de tus negocios"), ops))


def _pedir_porcentaje(p, titulo, hecho):
    def leer(t):
        t = str(t).strip()
        if not t.isdecimal() or not 0 <= int(t) <= 100:
            return informar(p, tr("Escribe un porcentaje entre 0 y 100. Cero apaga la limpieza automática."), "")
        hecho(int(t))
    p.app.abrir(EntradaTexto(p.app, titulo, leer, maximo=3))


def limpieza_todos(p):
    st = p.j.almacenes

    def preparar(n):
        ids = [l.id for l, _ in p.sis.clientela.negocios()]
        cambios = [lid for lid in ids if int(st.limpieza_umbral.get(lid, 0)) != n]
        if not cambios:
            return informar(p, "", tr("Todos tus locales ya tienen ese ajuste de limpieza."), "menu_borde")
        if n:
            texto = tr("¿Limpiar al cierre los {n} locales que bajen de {umbral} de 100? Cambian {cambios}. Ahora no se cobra nada.").format(
                n=len(ids), umbral=n, cambios=len(cambios))
        else:
            texto = tr("¿Apagar la limpieza automática en los {n} locales? Cambian {cambios}.").format(n=len(ids), cambios=len(cambios))

        def aplicar():
            for lid in cambios:
                gestion.poner_limpieza(p, lid, n)
            informar(p, "", tr("Limpieza automática cambiada en {n} locales.").format(n=len(cambios)), "menu_ok")
        confirmar(p.app, texto, aplicar)
    _pedir_porcentaje(p, tr("Limpieza para todos los locales: por debajo de este porcentaje; cero la apaga"), preparar)


def detalle(p, ids, nombre):
    app, st = p.app, p.j.almacenes
    ids = list(ids)
    tope = alm.tope_seccion()
    d = dict(st.politicas.get(ids[0]) or gestion.politica_serie()) if len(ids) == 1 else gestion.politica_serie()
    tocado = set()                                  # en varios a la vez, «activa» solo se pisa si la cambias aquí a propósito

    def cambiar(k, titulo, n_max):
        def leer(t):
            t = str(t).strip()
            if not t.isdecimal() or not 0 <= int(t) <= n_max:
                return informar(p, tr("Esa cantidad no vale: de 0 a {n}.").format(n=n_max), "")
            d[k] = int(t)
            m.refrescar()
        app.abrir(EntradaTexto(app, titulo, leer, maximo=8))

    def guardar():
        if not 0 <= d["minimo"] < d["objetivo"] <= tope:
            return informar(p, tr("Cuándo pedir tiene que ser menos que hasta cuánto, y eso no puede pasar de {n}, lo que cabe en cada sección.").format(n=tope), "")
        n = gestion.guardar_politica(p, ids, d, tocado_activa=len(ids) == 1 or "activa" in tocado)
        app.cerrar(m)
        informar(p, "", tr("Política guardada en {n} locales.").format(n=n) if n != 1 else tr("Política guardada."), "menu_ok")

    def pedido(lid, sid, nombre_seccion, excepcion=False):
        l, e = _local(p, lid)
        if l is None:
            return informar(p, tr("Ese negocio ya no es tuyo."), "")
        ahora = alm.minuto(p)
        if excepcion:
            oferta, problema = gestion.cotizar_excepcion(p, l, e, sid, ahora)
            if oferta is None:
                return informar(p, gestion.motivo_txt(problema), "")
            n, coste, de_local, de_comun, exceso = oferta

            def hacer_excepcion():
                actual, estado = _local(p, lid)
                error = gestion.pedir_excepcion(p, actual, estado, sid, alm.minuto(p), oferta) if actual else "cambio"
                m.refrescar(False)
                informar(p, gestion.motivo_txt(error), tr("Pedido excepcional hecho. El tope diario no cambia."))
            texto = tr("¿Autorizar solo este pedido? {local}, {n} unidades de {seccion} por {euros}: {de_local} de su caja y {de_comun} de la caja común. "
                       "Pasa del tope diario en {exceso}.").format(local=l.nombre, n=n, seccion=nombre_seccion, euros=euros(coste),
                                                                  de_local=euros(de_local), de_comun=euros(de_comun), exceso=euros(exceso))
            return confirmar(app, texto, hacer_excepcion)
        oferta = gestion.cotizar(p, l, e, sid, ahora, manual=True)
        n, coste, problema = oferta
        if not n or problema:
            return informar(p, gestion.motivo_txt(problema or "lleno"), "")

        def hacer():
            actual, estado = _local(p, lid)
            error = gestion.pedir(p, actual, estado, sid, alm.minuto(p), oferta, manual=True) if actual else "cambio"
            m.refrescar(False)
            informar(p, gestion.motivo_txt(error), tr("Pedido hecho."))
        de_local, de_comun = alm.reparto_pago(p, lid, coste)
        texto = tr("¿Pedir {n} unidades de {seccion} por {euros}? {de_local} de la caja del local y {de_comun} de la caja común.").format(
            n=n, seccion=nombre_seccion, euros=euros(coste), de_local=euros(de_local), de_comun=euros(de_comun))
        confirmar(app, texto, hacer)

    def traspasar(lid):
        n = alm.caja_local(p, lid)

        def hacer():
            if alm.caja_local(p, lid) != n:
                return informar(p, tr("Cambió lo que hay en la caja. Revísalo otra vez."), "")
            gestion.traspasar_caja(p, lid)
            m.refrescar(False)
            informar(p, "", tr("Pasado a la caja común, que tiene {euros}.").format(euros=euros(st.caja)), "caja")
        confirmar(app, tr("¿Pasar {euros} de la caja del local a la caja común?").format(euros=euros(n)), hacer)

    def cambia_limpieza(lid):
        def poner(n):
            gestion.poner_limpieza(p, lid, n)
            m.refrescar()
        _pedir_porcentaje(p, tr("Limpiar por debajo de este porcentaje. Cero la apaga"), poner)

    def ops_local(lid):
        lista = []
        local, e = _local(p, lid)
        if local is None:
            return [dato(tr("Ese negocio ya no es tuyo."))]
        ahora = alm.minuto(p)
        for s, _ in alm.secciones(p, local, e):
            n = int((e.get("genero") or {}).get(s["id"], 0))
            vienen = max(0, alm.previsto(p, local, s["id"], n) - n)
            lista.append(Opcion(tr("{seccion}: {n} de {tope} en el estante, {vienen} de camino").format(seccion=s["nombre"], n=n, tope=tope, vienen=vienen),
                                lambda s=s: pedido(lid, s["id"], s["nombre"]),
                                ayuda=tr("Intro calcula un pedido hasta la cantidad de la política, del almacén si lo hay o del proveedor. Se lee el precio y se confirma.")))
            if gestion.cotizar_excepcion(p, local, e, s["id"], ahora)[0] is not None:
                lista.append(Opcion(tr("Autorizar solo este pedido: {seccion}").format(seccion=s["nombre"]), lambda s=s: pedido(lid, s["id"], s["nombre"], excepcion=True),
                                    ayuda=tr("El tope diario no deja pedirlo. Lee el precio y de qué caja sale antes de decidir. No sube el tope.")))
        for r in sorted(p.sis.clientela.en_camino(local), key=lambda r: r["llega"]):
            lista.append(dato(tr("Reparto de {quien}: llega en {n} minutos.").format(quien=r["empresa"], n=max(0, r["llega"] - ahora))))
        if gestion.limpieza_activa(p):
            umbral = int(st.limpieza_umbral.get(lid, 0))
            limpio = int(p.sis.negocios_vivos.limpieza(local))
            texto = (tr("Limpieza automática por debajo de {umbral} de 100. Ahora está en {n}").format(umbral=umbral, n=limpio) if umbral
                     else tr("Limpieza automática apagada. Ahora está en {n} de 100").format(n=limpio))
            lista.append(Opcion(texto, lambda: cambia_limpieza(lid),
                                ayuda=tr("Intro cambia el umbral. Si la limpieza baja de ahí, el encargado limpia al cierre y lo paga como el género: de la caja del "
                                         "local y la caja común, dentro del tope diario y después del género. Si ese día ya se limpió, no se repite.")))
        caja = alm.caja_local(p, lid)
        lista.append(dato(tr("Caja del local: {euros}.").format(euros=euros(caja))))
        if caja > 0:
            lista.append(Opcion(tr("Pasar la caja del local a la caja común"), lambda: traspasar(lid),
                                ayuda=tr("Todo lo que hay en la caja de este local, reserva incluida, pasa a la caja común.")))
        return lista

    def ops():
        lista = ops_local(ids[0]) if len(ids) == 1 else []
        lista.append(Opcion(lambda: tr("Reposición con esta política: {estado}").format(estado=tr("sí") if d["activa"] else tr("no")),
                            lambda: (d.update(activa=not d["activa"]), tocado.add("activa"), m.refrescar()),
                            ayuda=tr("Con sí, al guardar, el encargado repone solo con esta política, en lugar de lo que dice Opciones en Cuando se acaba el género. "
                                     "Con no, el local sigue como dice Opciones.")))
        for k, txt, n_max, ayuda in (
                ("minimo", tr("Pedir al quedar estas unidades por sección"), tope - 1, tr("Cuando una sección baja hasta aquí, el encargado pide.")),
                ("objetivo", tr("Reponer hasta estas unidades por sección"), tope, tr("Nunca más de lo que cabe en la sección.")),
                ("tope_diario", tr("Lo más que gasta el encargado en un día, en euros"), 10 ** 7, tr("En género, fletes y limpieza, todo junto.")),
                ("reserva", tr("Reserva que el local se queda en su caja, en euros"), 10 ** 7,
                 tr("Cada medianoche, antes de pagarte, el local se queda lo que le falte para tener esto en su caja."))):
            lista.append(Opcion(lambda k=k, txt=txt: tr("{que}: {n}").format(que=txt, n=d[k]), lambda k=k, txt=txt, n_max=n_max: cambiar(k, txt, n_max),
                                ayuda=ayuda + " " + tr("Intro para cambiarlo; se guarda con Guardar la política.")))
        lista.append(Opcion(tr("Guardar la política"), guardar, ayuda=tr("No pide nada ahora ni cambia cómo cobras tus negocios.")))
        return lista
    m = Menu(app, nombre, ops)
    app.abrir(m)


def fondo(p):
    app, st = p.app, p.j.almacenes

    def mover(meter, sitio):
        if meter:
            titulo = tr("Cuántos euros metes desde el banco") if sitio == "banco" else tr("Cuántos euros metes desde lo que llevas")
        else:
            titulo = tr("Cuántos euros sacas al banco") if sitio == "banco" else tr("Cuántos euros sacas en efectivo")

        def revisar(n):
            if meter:
                texto = tr("¿Meter {euros} en la caja común?").format(euros=euros(n))
            else:
                texto = tr("¿Sacar {euros} de la caja común?").format(euros=euros(n))

            def hacer():
                ok = gestion.aportar(p, sitio, n) if meter else gestion.retirar(p, sitio, n)
                m.refrescar(False)
                informar(p, "" if ok else tr("No hay tanto."), tr("Hecho. La caja común tiene {euros}.").format(euros=euros(st.caja)), "dinero")
            confirmar(app, texto, hacer)
        pedir_numero(app, titulo, revisar)

    m = Menu(app, tr("Caja común de los negocios"), lambda: [
        dato(tr("Hay {euros}.").format(euros=euros(st.caja))),
        Opcion(tr("Meter dinero desde el banco"), lambda: mover(True, "banco"), ayuda=tr("Pasa dinero de tu cuenta a la caja común.")),
        Opcion(tr("Meter dinero de lo que llevas"), lambda: mover(True, "dinero"), ayuda=tr("Pasa dinero de tu bolsillo a la caja común.")),
        Opcion(tr("Sacar dinero al banco"), lambda: mover(False, "banco"), ayuda=tr("Pasa dinero de la caja común a tu cuenta.")),
        Opcion(tr("Sacar dinero en efectivo"), lambda: mover(False, "dinero"), ayuda=tr("Te llevas dinero de la caja común en el bolsillo.")),
    ])
    app.abrir(m)
