"""Depósitos de género y reparto entre los locales de la misma localidad."""
from . import gestion_locales as gestion
from .ajustes import Ajustes
from .logistica_locales import coste_pedido, extraer, puede_almacenar
from .i18n import tr

AJ = Ajustes("gestion_locales", {"porte": 20, "rebaja_propia": 25, "reparto_minutos": 60, "capacidad_tope": 1000})


def locales_en(p, mid):
    return [(l, e) for l, e in p.sis.clientela.negocios() if l.mapa == mid]


def salidas_en_camino(p, mid):
    reserva = {}
    for r in p.j.clientela.repartos:
        if r.get("origen") == mid:
            for sid, cantidad in r.get("sumar", {}).items():
                reserva[sid] = reserva.get(sid, 0) + int(cantidad)
    return reserva


def configurar(p, mid, capacidad):
    depositos = p.j.clientela.almacenes
    anterior = depositos.get(mid, {})
    stock = anterior.get("stock", {})
    if not locales_en(p, mid) or not max(1, sum(stock.values()) + sum(salidas_en_camino(p, mid).values())) <= capacidad <= AJ.entero("capacidad_tope"):
        return False
    depositos[mid] = {**anterior, "capacidad": capacidad, "stock": stock}
    return True


def catalogo(p, mid):
    opciones = {}
    for l, e in locales_en(p, mid):
        for sec, arts in gestion.secciones(p, l, e):
            precio = gestion.precio_genero(arts)
            sid = sec["id"]
            if sid not in opciones or precio < opciones[sid][1]:
                opciones[sid] = sec["nombre"], precio
    return opciones


def comprar(p, mid, sid, n, coste_aceptado):
    st = p.j.clientela
    d = st.almacenes.get(mid)
    gen = catalogo(p, mid).get(sid)
    if not d or not gen or not puede_almacenar(d["stock"], salidas_en_camino(p, mid), d["capacidad"], n):
        return tr("No queda espacio para ese género en el almacén.")
    coste, _ = coste_pedido(n, gen[1], 0)
    if coste != coste_aceptado:
        return tr("Cambió el precio. Revisa el pedido de nuevo.")
    if st.fondo_comun < coste:
        return tr("No alcanza la caja común.")
    st.fondo_comun -= coste
    d["stock"][sid] = int(d["stock"].get(sid, 0)) + n
    if d["stock"][sid] >= d.get("minimos", {}).get(sid, 0):
        d.get("avisados", {}).pop(sid, None)
    return ""


def cotizar_llenado(p, mids=None):
    """Distribuye el espacio libre por niveles, sin sacar género que ya está en el depósito."""
    st = p.j.clientela
    saldos = int(st.fondo_comun)
    filas = []
    if p.en_servidor:
        return (saldos, filas)
    for mid in sorted(st.almacenes if mids is None else set(mids) & st.almacenes.keys()):
        d = st.almacenes[mid]
        secciones = catalogo(p, mid)
        fisico = dict(d["stock"])
        transito = salidas_en_camino(p, mid)
        libre = max(0, int(d["capacidad"]) - sum(fisico.values()) - sum(transito.values()))
        niveles = {sid: int(fisico.get(sid, 0)) + int(transito.get(sid, 0)) for sid in secciones}
        cantidades = {}
        for _ in range(libre if niveles else 0):
            sid = min(niveles, key=lambda k: (niveles[k], k))
            niveles[sid] += 1
            cantidades[sid] = cantidades.get(sid, 0) + 1
        cargos = [(sid, secciones[sid][0], n, coste_pedido(n, secciones[sid][1], 0)[0]) for sid, n in sorted(cantidades.items())]
        filas.append((mid, cargos, fisico, transito, d["capacidad"]))
    return saldos, filas


def comprar_llenado(p, mids, oferta):
    vigente = cotizar_llenado(p, mids)
    if vigente != oferta:
        return tr("Cambió el saldo, el catálogo o el espacio. Vuelve a cotizar. No se compró nada.")
    saldo, filas = oferta
    coste = sum(cargo for _, linea, *_ in filas for _, _, _, cargo in linea)
    if coste > saldo:
        return tr("No alcanza la caja común. No se compró nada.")
    if not any(linea for _, linea, *_ in filas):
        return tr("No hay espacio libre ni secciones para abastecer.")
    st = p.j.clientela
    for mid, linea, _, _, _ in filas:
        d = st.almacenes[mid]
        for sid, _, n, _ in linea:
            d["stock"][sid] = int(d["stock"].get(sid, 0)) + n
            if d["stock"][sid] >= d.get("minimos", {}).get(sid, 0):
                d.get("avisados", {}).pop(sid, None)
    st.fondo_comun = saldo - coste
    return ""


def vehiculos(p, mid):
    from .constructor import CARGA
    capacidades = {x["id"]: int(float(x.get("carga", 0))) for x in CARGA if x["id"] in ("pickup", "furgoneta")}
    if p.mundo.id == mid:
        for v in p.mis_vivos():
            n = capacidades.get(v.modelo["id"], 0)
            if n > 0 and getattr(v, "mio_n", 0) > 0 and v is not p.j.veh and not v.ocupado and v.ardiendo < 0:
                yield v.mio_n, v.nombre, n
    for v in p.mis_lejos:
        n = capacidades.get(v.get("modelo"), 0)
        numero = int(v.get("n", 0))
        if v.get("mapa") == mid and n > 0 and numero > 0 and not v.get("ardiendo") and v.get("salud", 1) > 0:
            yield numero, v.get("nombre", v["modelo"]), n


def asignados(p, mid):
    guardado = p.j.clientela.vehiculos_reparto.get(mid, [])
    return [guardado] if isinstance(guardado, int) else list(guardado)


def asignar(p, mid, numero):
    st = p.j.clientela
    if mid not in st.almacenes or not locales_en(p, mid):
        return False
    if not any(k == numero for k, _, _ in vehiculos(p, mid)):
        return False
    if any(m != mid and numero in asignados(p, m) for m in st.vehiculos_reparto):
        return False
    st.vehiculos_reparto[mid] = list(dict.fromkeys([*asignados(p, mid), numero]))
    return True


def quitar(p, mid, numero):
    if any(r.get("vehiculo") == numero for r in p.j.clientela.repartos):
        return False
    p.j.clientela.vehiculos_reparto[mid] = [n for n in asignados(p, mid) if n != numero]
    return True


def mensajeria_propia(p, mid):
    """Tu empresa de mensajería en esta localidad, si la tienes: un negocio tuyo con vehículo de paquetería."""
    mapa = (getattr(p, "mapas", None) or {}).get(mid)
    for l in (getattr(mapa, "lugares", None) or {}).values():
        if l.tipo == "negocio" and l.id in (getattr(p.j, "propiedades", None) or []):
            modelo = (getattr(p, "modelos", None) or {}).get(l.get("vehiculo") or "")
            if modelo and modelo.get("trabajo") == "paqueteria":
                return l
    return None


def nombre_reparto(p, mid, vehiculo):
    """Quién trae el género del almacén: tu vehículo, tu mensajería si la tienes, o un reparto contratado."""
    if vehiculo is not None:
        return tr("Tu reparto")
    l = mensajeria_propia(p, mid)
    return l.nombre if l is not None else tr("Reparto contratado")


def anotar_flete_mensajeria(p, mid, porte, vehiculo):
    """Con mensajería propia, el flete que paga el local se anota una vez como ingreso de ella; se liquida por la noche."""
    if vehiculo is not None or mensajeria_propia(p, mid) is None:
        return
    fletes = getattr(p.j.clientela, "mensajeria_fletes", None)
    if fletes is not None:
        fletes[mid] = int(fletes.get(mid, 0)) + int(porte)


def cotizar(p, local, estado, sid, n):
    from . import dependiente
    st = p.j.clientela
    d = st.almacenes.get(local.mapa)
    if not d or not 0 < n <= int(d["stock"].get(sid, 0)):
        return None
    if any((r.get("llenar") or {}).get(sid, 0) for r in p.sis.clientela.en_camino(local)):
        return None
    if not any(s["id"] == sid for s, _ in gestion.secciones(p, local, estado)):
        return None
    tiene = int((estado.get("genero") or {}).get(sid, 0))
    if gestion.previsto(p, local, sid, tiene) + n > gestion.CAPACIDAD_MOSTRADOR:
        return None
    flota = asignados(p, local.mapa)
    ocupado = {r.get("vehiculo") for r in st.repartos}
    aptos = [(capacidad, k) for k, _, capacidad in vehiculos(p, local.mapa) if k in flota and k not in ocupado and capacidad >= n]
    interno = min(aptos)[1] if aptos else None
    _, coste = coste_pedido(n, 0, AJ.entero("porte"), min(100, AJ.entero("rebaja_propia")) if interno else 0)
    return coste, interno


def cotizar_envio(p, local, estado, sid, n):
    """Incluye el reparto del flete y congela el tope y los saldos para confirmar."""
    if p.en_servidor:
        return None
    oferta = cotizar(p, local, estado, sid, n)
    if oferta is None:
        return None
    precio, veh = oferta
    st = p.j.clientela
    tope = (st.politicas.get(local.id) or {}).get("tope_diario")
    if tope is None:
        return None
    dia = p.dia
    dia_anterior, gastado = st.gastos.get(local.id, (-1, 0))
    gastado = gastado if dia_anterior == dia else 0
    reserva, comun = int(st.reservas.get(local.id, 0)), int(st.fondo_comun)
    if gestion.motivo_no_pedir(precio, reserva + comun, gastado, tope):
        return None
    de_local = min(precio, reserva)
    return precio, veh, de_local, precio - de_local, dia, gastado, reserva, comun, tope


def enviar(p, lid, sid, n, oferta):
    st = p.j.clientela
    local, estado = next(((l, e) for l, e in p.sis.clientela.negocios() if l.id == lid), (None, None))
    actual = cotizar_envio(p, local, estado, sid, n) if local else None
    if actual != oferta or actual is None:
        return tr("Cambió el stock, el espacio o el vehículo. Revisa el traslado de nuevo.")
    precio, veh, de_local, de_comun, dia, gastado, reserva, comun, _ = actual
    if not extraer(st.almacenes[local.mapa]["stock"], sid, n):
        return tr("No queda ese género en el almacén.")
    st.reservas[lid] = reserva - de_local
    st.fondo_comun = comun - de_comun
    st.gastos[lid] = dia, gastado + precio
    ahora = p.dia * 1440 + int(p.reloj % 1440)
    st.repartos.append({"local": local.id, "llenar": {}, "sumar": {sid: n}, "llega": ahora + AJ.entero("reparto_minutos"),
                       "empresa": nombre_reparto(p, local.mapa, veh), "vehiculo": veh, "origen": local.mapa})
    anotar_flete_mensajeria(p, local.mapa, precio, veh)
    return ""
