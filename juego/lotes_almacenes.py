"""Reponer en lote desde el almacén de una localidad: «Reponer lo que falta» y «Surtir todos los locales».

Junta lo que falta en los locales con política activa (las secciones en su mínimo o por debajo) y lo reparte con tus
vehículos asignados al almacén, de mayor a menor, en una ruta por cercanía; lo que no cabe en ellos va con un reparto
contratado (o tu mensajería), uno por local. Los vehículos propios aprovechan el último tramo para completar las secciones
que están cerca del mínimo, si el local queda cerca. Cada local paga su parte del flete con su caja y la caja común,
dentro de su tope diario; el que no llega queda fuera del lote y se dice por qué. Nunca compra género para el almacén: lo
que no hay se dice, y el almacén se llena aparte.
"""
from collections import defaultdict
from math import hypot

from . import almacenes_locales as alm, gestion_locales as gestion
from .logistica_locales import motivo_no_pedir


def _repartir_porte(porte, destinos):
    """El porte de un viaje, repartido entre las paradas por las unidades que deja en cada una, sin perder un euro."""
    total = sum(n for _, n in destinos) or 1
    out, llevado, anterior = {}, 0, 0
    for lid, n in destinos:
        llevado += n
        nuevo = porte * llevado // total
        out[lid] = out.get(lid, 0) + nuevo - anterior
        anterior = nuevo
    return out


def _metros(mapa, a, b):
    puntos = [(a.x, a.y), *mapa.ruta(a.x, a.y, b.x, b.y), (b.x, b.y)]
    return sum(hypot(x - x2, y - y2) for (x, y), (x2, y2) in zip(puntos, puntos[1:]))


def _orden_paradas(mapa, lugares, entregas):
    """La ruta: del primer local (el almacén no es un edificio del mapa) al más cercano cada vez. [(local, minutos)]."""
    quedan = set(entregas)
    primero = min(quedan, key=lambda k: (lugares[k].x, lugares[k].y, k))
    orden = [(primero, alm.AJ.entero("ruta_salida"))]
    quedan.remove(primero)
    while quedan:
        ultimo, minutos = orden[-1]
        distancias = {k: _metros(mapa, lugares[ultimo], lugares[k]) for k in quedan}
        k = min(quedan, key=lambda x: (distancias[x], x))
        orden.append((k, minutos + alm.AJ.entero("ruta_parada") + int(distancias[k] // alm.AJ("ruta_metros"))))
        quedan.remove(k)
    return orden


def _necesidades(p, mid):
    """(faltas {local: {sección: (unidades, previsto)}}, cercanos {local: {sección: unidades}}, excluidos {local: motivo})."""
    faltas, cercanos, excluidos = {}, {}, {}
    margen = alm.AJ.entero("cercano_margen")
    for l, e in alm.locales_en(p, mid):
        plan = gestion.politica(p, l.id)
        if not plan:
            excluidos[l.id] = "politica"
            continue
        for s, _ in alm.secciones(p, l, e):
            sid = s["id"]
            if any(sid in (r.get("llenar") or {}) or sid in (r.get("sumar") or {}) for r in p.sis.clientela.en_camino(l)):
                continue
            actual = alm.previsto(p, l, sid, int((e.get("genero") or {}).get(sid, 0)))
            n = min(plan.objetivo, alm.tope_seccion()) - actual
            if n > 0 and actual <= plan.minimo:
                faltas.setdefault(l.id, {})[sid] = (n, actual)
            elif n > 0 and actual <= plan.minimo + margen:
                cercanos.setdefault(l.id, {})[sid] = n
    return faltas, cercanos, excluidos


def _cargar(pendientes, quedan, stock, cap):
    """Llena un vehículo de cap unidades con lo pendiente, lo más urgente primero. {local: {sección: n}}."""
    entrega = {}
    for _, lid, sid in pendientes:
        n = min(cap, quedan[lid, sid], int(stock.get(sid, 0)))
        if n <= 0:
            continue
        entrega.setdefault(lid, {})[sid] = n
        cap -= n
        quedan[lid, sid] -= n
        stock[sid] -= n
    return entrega


def _viajes_propios(p, mid, pendientes, quedan, stock, lugares):
    """Con tus vehículos libres: primero el más pequeño en el que cabe todo, y si no cabe en ninguno, el más grande."""
    ocupados = alm.en_reparto(p)
    libres = sorted(((k, nombre, cap) for k, nombre, cap in alm.vehiculos(p, mid) if k in alm.asignados(p, mid) and k not in ocupados),
                    key=lambda x: (-x[2], x[0]))
    viajes = []
    while libres:
        necesidad = defaultdict(int)
        for (_, sid), n in quedan.items():
            necesidad[sid] += n
        posible = sum(min(n, int(stock.get(sid, 0))) for sid, n in necesidad.items())
        if not posible:
            break
        aptos = [x for x in libres if x[2] >= posible]
        elegido = min(aptos, key=lambda x: (x[2], x[0])) if aptos else max(libres, key=lambda x: (x[2], -x[0]))
        libres.remove(elegido)
        k, nombre, cap = elegido
        entrega = _cargar(pendientes, quedan, stock, cap)
        if entrega:
            paradas = [(lid, eta, entrega[lid]) for lid, eta in _orden_paradas(p.mapas[mid], lugares, entrega)]
            viajes.append([k, nombre, alm.flete(k), paradas, cap])
    return viajes


def _viajes_contratados(p, mid, pendientes, quedan, stock):
    """Lo que no cabe en tus vehículos: un reparto contratado (o tu mensajería) por local."""
    traslados = {}
    for _, lid, sid in pendientes:
        n = min(quedan[lid, sid], int(stock.get(sid, 0)))
        if n <= 0:
            continue
        quedan[lid, sid] -= n
        stock[sid] -= n
        traslados.setdefault(lid, {})[sid] = n
    return [[None, alm.nombre_reparto(p, mid, None), alm.flete(None), [(lid, alm.AJ.entero("contratado_minutos"), g)], 0]
            for lid, g in traslados.items()]


def _completar_rutas(p, mid, viajes, cercanos, stock, lugares):
    """Tus vehículos con sitio aprovechan el último tramo para lo que está cerca del mínimo. [(local, sección)] añadidos."""
    extras = []
    mapa = p.mapas[mid]
    for veh, _, _, paradas, cap in viajes:
        if veh is None:
            continue
        carga = sum(sum(g.values()) for _, _, g in paradas)
        ultimo = lugares[paradas[-1][0]]
        for lid in sorted(cercanos):
            if carga >= cap:
                break
            existente = next((g for k, _, g in paradas if k == lid), None)
            metros = 0.0 if existente is not None else _metros(mapa, ultimo, lugares[lid])
            if metros > alm.AJ("ruta_metros"):
                continue
            g = existente if existente is not None else {}
            for sid in sorted(cercanos[lid]):
                n = min(cercanos[lid][sid], cap - carga, int(stock.get(sid, 0)))
                if n <= 0:
                    continue
                g[sid] = g.get(sid, 0) + n
                cercanos[lid][sid] -= n
                stock[sid] -= n
                carga += n
                extras.append((lid, sid))
            if g and existente is None:
                paradas.append((lid, paradas[-1][1] + alm.AJ.entero("ruta_parada") + int(metros // alm.AJ("ruta_metros")), g))
                ultimo = lugares[lid]
    return extras


def _planear(p, mid, faltas, cercanos, lugares):
    """(viajes, faltan, costes por local, extras) con lo que hay en el almacén."""
    stock = dict((p.j.almacenes.almacenes.get(mid) or {}).get("stock", {}))
    pendientes = sorted((actual, lid, sid) for lid, secs in faltas.items() for sid, (_, actual) in secs.items())
    quedan = {(lid, sid): n for lid, secs in faltas.items() for sid, (n, _) in secs.items()}
    viajes = _viajes_propios(p, mid, pendientes, quedan, stock, lugares)
    viajes += _viajes_contratados(p, mid, pendientes, quedan, stock)
    extras = _completar_rutas(p, mid, viajes, {k: dict(v) for k, v in cercanos.items()}, stock, lugares)
    costes = defaultdict(int)
    for _, _, porte, paradas, _ in viajes:
        for lid, n in _repartir_porte(porte, [(lid, sum(g.values())) for lid, _, g in paradas]).items():
            costes[lid] += n
    faltan = {}
    for (lid, sid), n in quedan.items():
        if n > 0:
            faltan.setdefault(lid, {})[sid] = n
    return [tuple(v[:4]) for v in viajes], faltan, dict(costes), sorted(set(extras))


def _pagos(p, dia, costes, faltas):
    """Cada local paga lo suyo con su caja y la caja común, que se va gastando. (pagos, (local, motivo) del primero que no llega)."""
    pagos = {}
    comun = int(p.j.almacenes.caja)
    for lid in sorted(costes, key=lambda k: (k not in faltas, k)):
        n = costes[lid]
        reserva = alm.caja_local(p, lid)
        plan = gestion.politica(p, lid)
        motivo = motivo_no_pedir(n, reserva + comun, alm.gastado_hoy(p, lid, dia), plan.tope_diario if plan else 10 ** 9)
        if motivo:
            return pagos, (lid, motivo)
        propia = min(reserva, n)
        comun -= n - propia
        pagos[lid] = (n, propia, n - propia)
    return pagos, None


def cotizar(p, mid, dia):
    """El lote de una localidad, para revisarlo antes de confirmar. No cobra nada."""
    vacio = {"dia": dia, "viajes": [], "faltan": {}, "pagos": {}, "extras": [], "excluidos": {}, "comun": int(p.j.almacenes.caja), "stock": {}}
    if not alm.activo(p):
        return vacio
    faltas, cercanos, excluidos = _necesidades(p, mid)
    lugares = {l.id: l for l, _ in alm.locales_en(p, mid)}
    while True:
        viajes, faltan, costes, extras = _planear(p, mid, faltas, cercanos, lugares)
        pagos, rechazo = _pagos(p, dia, costes, faltas)
        if rechazo is None:
            return {**vacio, "viajes": viajes, "faltan": faltan, "pagos": pagos, "extras": extras, "excluidos": excluidos,
                    "stock": dict((p.j.almacenes.almacenes.get(mid) or {}).get("stock", {}))}
        lid, motivo = rechazo
        if lid in cercanos:
            cercanos.pop(lid)                                    # primero se deja lo que solo estaba cerca del mínimo
        else:
            excluidos[lid] = motivo
            faltas.pop(lid, None)


def _aplicar(p, mid, ahora, oferta):
    for veh, nombre, porte, paradas in oferta["viajes"]:
        for lid, eta, genero in paradas:
            for sid, n in genero.items():
                alm.extraer(p.j.almacenes.almacenes[mid]["stock"], sid, n)
            p.sis.clientela.reparto_almacen(p.lugares[lid], genero, ahora + eta, nombre, veh, mid)
        alm.anotar_flete(p, mid, porte, veh)
    for lid, (n, _, _) in oferta["pagos"].items():
        alm.cobrar(p, lid, n, ahora // 1440)
    alm.avisar_minimos(p)


def confirmar(p, mid, ahora, oferta):
    """Hace el lote revisado si nada ha cambiado. True si se ha hecho."""
    if not oferta.get("pagos") or oferta != cotizar(p, mid, ahora // 1440):
        return False
    _aplicar(p, mid, ahora, oferta)
    return True


def cotizar_todo(p, dia):
    """El lote de cada localidad con almacén y algo que reponer: {localidad: lote}."""
    out = {}
    for mid in sorted(p.j.almacenes.almacenes):
        oferta = cotizar(p, mid, dia)
        if oferta["pagos"] or oferta["excluidos"] or oferta["faltan"]:
            out[mid] = oferta
    return out


def _resumen(oferta):
    return oferta["viajes"], oferta["faltan"], {lid: x[0] for lid, x in oferta["pagos"].items()}


def confirmar_todo(p, ahora, ofertas):
    """Cada localidad por su lado: se hace la que sigue igual y se puede pagar; de las otras se dice por qué no.
    Devuelve (localidades hechas, [(localidad, motivo)])."""
    hechas, fallidas = [], []
    for mid, vieja in ofertas.items():
        if not vieja["pagos"]:
            continue
        nueva = cotizar(p, mid, ahora // 1440)
        if _resumen(nueva) == _resumen(vieja):
            _aplicar(p, mid, ahora, nueva)
            hechas.append(mid)
        elif any(m == "caja" for m in nueva["excluidos"].values()) and not any(m == "caja" for m in vieja["excluidos"].values()):
            fallidas.append((mid, "caja"))
        else:
            fallidas.append((mid, "cambio"))
    return hechas, fallidas
