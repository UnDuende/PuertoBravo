"""Políticas optativas de reposición y reserva de cada negocio con mostrador."""
from .i18n import tr
from .logistica_locales import Politica, dividir_ingreso, faltan_para_pedir, motivo_no_pedir, stock_previsto

CAPACIDAD_MOSTRADOR = 20


def gestionado(p, lid):
    """Un local con política explícita no usa la reposición antigua del bolsillo."""
    return lid in p.j.clientela.politicas


def politica(p, lid):
    datos = p.j.clientela.politicas.get(lid)
    if not datos or not datos.get("activa"):
        return None
    try:
        return Politica(*(int(datos[k]) for k in ("minimo", "objetivo", "tope_diario", "reserva")))
    except (TypeError, ValueError, KeyError):
        return None


def reserva_al_liquidar(p, lid, ganancia):
    """Separa la reserva de reposición de la caja que se recoge con prima."""
    if getattr(p, "en_servidor", False) or not p.sis.clientela.activa():
        return ganancia
    plan = politica(p, lid)
    if not plan:
        return ganancia
    cajas = p.j.clientela.reservas
    caja = int(cajas.get(lid, 0))
    retenido, pagar = dividir_ingreso(ganancia, caja, plan.reserva)
    if retenido:
        cajas[lid] = caja + retenido
    return pagar


def secciones(p, local, estado):
    from . import dependiente, locales
    vende = estado.get("vendes")
    return [(s, arts) for s, arts in dependiente.catalogo(p, local, locales.mostrador_local(p, local))
            if arts and (vende is None or s["id"] in vende)]


def precio_genero(arts):
    from . import dependiente
    return sum(a["precio"] for a in arts) / len(arts) * dependiente.AJ("genero_coste") / 100


def previsto(p, local, sid, n):
    repartos = p.sis.clientela.en_camino(local)
    llenados = [(r.get("llenar") or {}).get(sid, 0) for r in repartos]
    sumas = [(r.get("sumar") or {}).get(sid, 0) for r in repartos]
    return stock_previsto(n, llenados, sumas)


def tramo_almacen(p, local, estado, sid, cantidad):
    """Lo que el almacén de la localidad puede despachar ya: el género ya está pagado; solo viaja el flete.
    Sin almacén configurado en la localidad, el primer valor es False y el pedido sigue el camino del proveedor."""
    from . import almacenes_locales as almacen
    d = (getattr(p.j.clientela, "almacenes", None) or {}).get(local.mapa)
    if d is None:
        return False, 0, 0, None
    n = min(cantidad, int((d.get("stock") or {}).get(sid, 0)))
    if n <= 0:
        return True, 0, 0, None
    oferta = almacen.cotizar(p, local, estado, sid, n)
    if not oferta:
        return True, 0, 0, None
    flete, vehiculo = oferta
    return True, n, flete, vehiculo


def cotizar(p, local, estado, sid, ahora, manual=False):
    plan = politica(p, local.id)
    if p.en_servidor or not plan:
        return 0, 0, "politica"
    if not manual and not p.sis.clientela._empresa(local)[3]:
        return 0, 0, "plantilla"
    if any((r.get("llenar") or {}).get(sid, 0) for r in p.sis.clientela.en_camino(local)):
        return 0, 0, "en_camino"
    arts = next((articulos for s, articulos in secciones(p, local, estado) if s["id"] == sid), [])
    if not arts:
        return 0, 0, "genero"
    n = int((estado.get("genero") or {}).get(sid, 0))
    estimado = previsto(p, local, sid, n)
    cantidad = max(0, plan.objetivo - estimado) if manual else faltan_para_pedir(n, estimado, plan)
    if not cantidad:
        return 0, 0, ""
    st = p.j.clientela
    dia_anterior, gastado = st.gastos.get(local.id, (-1, 0))
    gastado = gastado if dia_anterior == ahora // 1440 else 0
    con_dep, n_dep, flete, _ = tramo_almacen(p, local, estado, sid, cantidad)
    if con_dep:
        if not n_dep:
            return cantidad, 0, "almacen"
        caja = int(st.reservas.get(local.id, 0))
        return n_dep, flete, motivo_no_pedir(flete, caja + int(st.fondo_comun), gastado, plan.tope_diario)
    coste = int(round(cantidad * precio_genero(arts)))
    caja = int(st.reservas.get(local.id, 0))
    return cantidad, coste, motivo_no_pedir(coste, caja + st.fondo_comun, gastado, plan.tope_diario)


def pedir(p, local, estado, sid, ahora, oferta, manual=False):
    cantidad, coste, motivo = cotizar(p, local, estado, sid, ahora, manual=manual)
    if (cantidad, coste, motivo) != oferta:
        return "cambio"
    if not cantidad or motivo:
        return motivo or "lleno"
    st = p.j.clientela
    dia = ahora // 1440
    dia_anterior, gastado = st.gastos.get(local.id, (-1, 0))
    con_dep, n_dep, flete, vehiculo = tramo_almacen(p, local, estado, sid, cantidad)
    if con_dep:
        from . import almacenes_locales as almacen
        if not n_dep:
            return "almacen"
        oferta_dep = almacen.cotizar(p, local, estado, sid, n_dep)
        if not oferta_dep or oferta_dep[0] != flete:
            return "cambio"
        d = st.almacenes[local.mapa]
        if not almacen.extraer(d["stock"], sid, n_dep):
            return "cambio"
        n = int((estado.get("genero") or {}).get(sid, 0))
        estimado = previsto(p, local, sid, n)
        necesidad = max(0, politica(p, local.id).objetivo - estimado) if manual else faltan_para_pedir(n, estimado, politica(p, local.id))
        st.repartos.append({"local": local.id, "llenar": {}, "sumar": {sid: n_dep}, "llega": ahora + almacen.AJ.entero("reparto_minutos"),
                            "empresa": almacen.nombre_reparto(p, local.mapa, vehiculo), "vehiculo": vehiculo, "origen": local.mapa})
        caja = int(st.reservas.get(local.id, 0))
        de_local = min(caja, flete)
        st.reservas[local.id] = caja - de_local
        st.fondo_comun -= flete - de_local
        almacen.anotar_flete_mensajeria(p, local.mapa, flete, vehiculo)
        st.gastos[local.id] = (dia, (gastado if dia_anterior == dia else 0) + flete)
        return "" if n_dep >= necesidad else "almacen_parcial"
    caja = int(st.reservas.get(local.id, 0))
    if p.sis.clientela.con_repartidor():
        p.sis.clientela._pedir(local, {}, callado=True, sumar={sid: cantidad}, ahora=ahora)
    else:
        genero = estado.setdefault("genero", {})
        genero[sid] = int(genero.get(sid, 0)) + cantidad
    de_local = min(caja, coste)
    st.reservas[local.id] = caja - de_local
    st.fondo_comun -= coste - de_local
    st.gastos[local.id] = (dia, (gastado if dia_anterior == dia else 0) + coste)
    return ""


def cotizar_excepcion(p, local, estado, sid, ahora):
    """Solicitud puntual: congela fecha, política, saldos y reparto de coste."""
    cliente = p.sis.clientela
    if local.mapa in (getattr(p.j.clientela, "almacenes", None) or {}):
        return None, "tope"  # los portes del almacén no tienen excepción
    if any(sid in (r.get("llenar") or {}) or sid in (r.get("sumar") or {}) for r in cliente.en_camino(local)):
        return None, "en_camino"
    n, coste, motivo = cotizar(p, local, estado, sid, ahora, manual=True)
    if not n or motivo != "tope":
        return None, motivo or "cambio"
    st = p.j.clientela
    dia = ahora // 1440
    dia_anterior, gastado = st.gastos.get(local.id, (-1, 0))
    gastado = gastado if dia_anterior == dia else 0
    reserva = int(st.reservas.get(local.id, 0))
    reparto_local = min(reserva, coste)
    comun = int(st.fondo_comun)
    if reparto_local + comun < coste:
        return None, "caja"
    plan = politica(p, local.id)
    return (dia, n, coste, reparto_local, coste - reparto_local, gastado + coste - plan.tope_diario,
            gastado, reserva, comun, plan, cliente.con_repartidor()), ""


def pedir_excepcion(p, local, estado, sid, ahora, oferta):
    actual, motivo = cotizar_excepcion(p, local, estado, sid, ahora)
    if actual is None or actual != oferta:
        return motivo or "cambio"
    dia, cantidad, coste, de_local, de_comun, _, gastado, reserva, comun, _, con_repartidor = actual
    st = p.j.clientela
    if con_repartidor:
        p.sis.clientela._pedir(local, {}, callado=True, sumar={sid: cantidad}, ahora=ahora)
    else:
        genero = estado.setdefault("genero", {})
        genero[sid] = int(genero.get(sid, 0)) + cantidad
    st.reservas[local.id] = reserva - de_local
    st.fondo_comun = comun - de_comun
    st.gastos[local.id] = (dia, gastado + coste)
    return ""


def pagar_limpieza(p, local, e, dia, coste):
    """Al cierre se gasta lo que quede tras el género del día liquidado."""
    if p.en_servidor:
        return "politica"
    st = p.j.clientela
    datos = st.politicas.get(local.id) or {}
    if "tope_diario" not in datos:
        return "limpieza_tope_sin_configurar"
    plantilla = e if e.get("modo") == "propio" else p.j.empresa.get(local.id, {})
    if not plantilla.get("encargado"):
        return "limpieza_encargado"
    dia_anterior, gastado = st.gastos.get(local.id, (-1, 0))
    if dia_anterior > dia:
        return "limpieza_tope"
    gastado = gastado if dia_anterior == dia else 0
    reserva = int(st.reservas.get(local.id, 0))
    comun = int(st.fondo_comun)
    motivo = motivo_no_pedir(coste, reserva + comun, gastado, int(datos["tope_diario"]))
    if motivo:
        return "limpieza_" + motivo
    de_local = min(reserva, coste)
    if coste:
        st.reservas[local.id] = reserva - de_local
        st.fondo_comun = comun - (coste - de_local)
        st.gastos[local.id] = (dia, gastado + coste)
    return ""


def revisar(p, local, estado, ahora):
    """Contabiliza el pedido una vez y solo si existe saldo en la reserva del local."""
    st = p.j.clientela
    st.incidencias.pop(local.id, None)
    if p.en_servidor or not politica(p, local.id):
        return
    if not p.sis.clientela._empresa(local)[3]:
        st.incidencias[local.id] = "plantilla"
        return
    for s, _ in secciones(p, local, estado):
        sid = s["id"]
        oferta = cotizar(p, local, estado, sid, ahora)
        if not oferta[0]:
            continue
        problema = pedir(p, local, estado, sid, ahora, oferta)
        if problema:
            st.incidencias[local.id] = problema


def aportar(p, origen, cantidad):
    """Transferencia manual, nunca iniciada por el encargado."""
    if p.en_servidor or origen not in ("banco", "dinero") or cantidad <= 0:
        return False
    saldo = getattr(p.j, origen)
    if saldo < cantidad:
        return False
    setattr(p.j, origen, saldo - cantidad)
    p.j.clientela.fondo_comun += cantidad
    return True


def motivo_txt(motivo):
    return {"limpieza_tope": tr("limpieza aplazada: el género tiene prioridad y no alcanza el tope diario"),
            "limpieza_caja": tr("limpieza aplazada: no alcanzan la reserva y la caja común"),
            "limpieza_encargado": tr("limpieza aplazada: no hay encargado activo"),
            "limpieza_tope_sin_configurar": tr("limpieza aplazada: configura el tope diario del local"),
            "limpieza_coste": tr("limpieza aplazada: precio no válido"),
            "almacen": tr("el almacén de la localidad no tiene ese género: cotiza su llenado"),
            "almacen_parcial": tr("se envió solo lo que tenía el almacén: revisa su llenado"),
            "caja": tr("no alcanzan la reserva del local y la caja común"), "tope": tr("se alcanzó el tope diario"),
            "plantilla": tr("no hay quien atienda"), "coste": tr("precio no válido"),
            "politica": tr("activa primero la política de ese local"), "en_camino": tr("ya hay un reparto en camino"),
            "lleno": tr("no hace falta más género"), "genero": tr("el local no vende ese género"),
            "cambio": tr("cambió el pedido, revísalo de nuevo")}.get(motivo, "")
