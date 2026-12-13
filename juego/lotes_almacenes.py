"""Reposición en lote dentro de una localidad, sin compras automáticas para depósitos."""
from collections import defaultdict
from math import hypot

from . import almacenes_locales as alm, gestion_locales as gestion
from .i18n import tr


def _repartir_porte(porte, destinos):
    siguiente = anterior = 0
    total = sum(n for _, n in destinos)
    out = {}
    for lid, n in destinos:
        siguiente += n
        nuevo = porte * siguiente // total
        out[lid] = nuevo - anterior
        anterior = nuevo
    return out


def _paradas(mapa, lugares, entregas):
    """No hay un edificio de almacén: punto de salida abstracto; aproxima solo los tramos entre locales."""
    quedan = set(entregas)
    primero = min(quedan, key=lambda k: (lugares[k].x, lugares[k].y, k))
    orden = [(primero, 15)]
    quedan.remove(primero)
    while quedan:
        lid, minutos = orden[-1]
        a = lugares[lid]
        def distancia(k):
            b = lugares[k]
            ruta = mapa.ruta(a.x, a.y, b.x, b.y)
            puntos = [(a.x, a.y), *ruta, (b.x, b.y)]
            return sum(hypot(x-x2, y-y2) for (x,y),(x2,y2) in zip(puntos,puntos[1:]))
        k = min(quedan, key=lambda k: (distancia(k), k))
        orden.append((k, minutos + 3 + int(distancia(k) // 150)))
        quedan.remove(k)
    return orden


def cotizar(p, mid, dia):
    st = p.j.clientela
    excluidos = {}
    if p.en_servidor:
        return {'viajes': [], 'faltan': {}, 'pagos': {}, 'excluidos': excluidos, 'dia': dia}
    tiendas = alm.locales_en(p, mid)
    lugares = {l.id: l for l, _ in tiendas}
    faltas, cercanos = {}, {}
    for l, e in tiendas:
        plan = gestion.politica(p, l.id)
        if not plan:
            excluidos[l.id] = 'politica'; continue
        pendientes = p.sis.clientela.en_camino(l)
        por_sid = {}
        for s, articulos in gestion.secciones(p, l, e):
            sid = s['id']
            if any(sid in (r.get('llenar') or {}) or sid in (r.get('sumar') or {}) for r in pendientes):
                continue
            actual = gestion.previsto(p, l, sid, int((e.get('genero') or {}).get(sid, 0)))
            n = min(gestion.CAPACIDAD_MOSTRADOR, plan.objetivo) - actual
            if n > 0 and actual <= plan.minimo:
                por_sid[sid] = (n, gestion.precio_genero(articulos), actual)
            elif n > 0 and actual <= plan.minimo + 2:
                cercanos.setdefault(l.id,{})[sid] = n
        if por_sid:
            faltas[l.id] = por_sid
    def planear(faltas, cercanos):
        stock = dict((st.almacenes.get(mid) or {}).get('stock', {}))
        viajeros=[]; faltan={}; coste=defaultdict(int); extras=set()
        usados = {r.get('vehiculo') for r in st.repartos}
        flota = sorted(((k, nombre, cap) for k, nombre, cap in alm.vehiculos(p,mid) if k in alm.asignados(p,mid) and k not in usados),key=lambda x:(-x[2],x[0]))
        pendientes = sorted(((actual,lid,sid,n,uni) for lid,secciones in faltas.items() for sid,(n,uni,actual) in secciones.items()))
        quedan = {(lid,sid):n for _,lid,sid,n,_ in pendientes}
        libres = list(flota)
        while libres:
            necesidad = defaultdict(int)
            for (lid,sid), n in quedan.items():
                necesidad[sid] += n
            carga_posible = sum(min(n,int(stock.get(sid,0))) for sid,n in necesidad.items())
            if not carga_posible:
                break
            aptos = [x for x in libres if x[2] >= carga_posible]
            elegido = min(aptos, key=lambda x:(x[2],x[0])) if aptos else max(libres, key=lambda x:(x[2],-x[0]))
            libres.remove(elegido)
            k,nombre,cap = elegido
            entrega={}
            for _,lid,sid,_,_ in pendientes:
                n = min(cap, quedan[lid,sid], int(stock.get(sid,0)))
                if n <= 0: continue
                entrega.setdefault(lid,{})[sid]=n
                cap-=n; quedan[lid,sid]-=n;stock[sid]-=n
            if not entrega: continue
            paradas = [(lid, eta, entrega[lid]) for lid,eta in _paradas(p.mapas[mid], lugares, entrega)]
            porte = round(alm.AJ.entero('porte')*(100-alm.AJ.entero('rebaja_propia'))/100)
            viajeros.append((k,nombre,porte,paradas))
        # Sin flota libre se puede contratar el porte local, un destino por salida, como en el almacén existente.
        traslados={}
        for _,lid,sid,_,_ in pendientes:
            n=min(quedan[lid,sid],int(stock.get(sid,0)))
            if n<=0: continue
            quedan[lid,sid]-=n;stock[sid]-=n
            traslados.setdefault(lid,{})[sid]=n
        for lid,g in traslados.items():
            porte=alm.AJ.entero('porte');coste[lid]+=porte
            viajeros.append((None,alm.nombre_reparto(p,mid,None),porte,[(lid,25,g)]))
        # Solo aprovecha el último tramo de rutas propias ya necesarias, después de reservar todo lo urgente.
        caps = {k: capacidad for k, _, capacidad in flota}
        opcionales = {(lid,sid):n for lid,g in cercanos.items() for sid,n in g.items()}
        mapa = p.mapas[mid]
        for veh, _, porte, paradas in viajeros:
            if veh is not None:
                carga = sum(sum(g.values()) for _,_,g in paradas)
                ultimo, eta, _ = paradas[-1]
                a = lugares[ultimo]
                for lid in sorted(cercanos):
                    if carga >= caps[veh]:
                        break
                    b = lugares[lid]
                    existente = next((g for k,_,g in paradas if k==lid),None)
                    if existente is None:
                        puntos = [(a.x,a.y), *mapa.ruta(a.x,a.y,b.x,b.y), (b.x,b.y)]
                        metros = sum(hypot(x-x2,y-y2) for (x,y),(x2,y2) in zip(puntos,puntos[1:]))
                        if metros > 150:
                            continue
                    g = existente if existente is not None else {}
                    for sid in sorted(cercanos[lid]):
                        n = min(opcionales[lid,sid],caps[veh]-carga,int(stock.get(sid,0)))
                        if n<=0:
                            continue
                        g[sid] = g.get(sid,0) + n
                        opcionales[lid,sid]-=n; stock[sid]-=n; carga+=n
                        extras.add((lid,sid))
                    if g and existente is None:
                        eta += 3 + int(metros//150)
                        paradas.append((lid,eta,g))
                        a = b
                for lid,n in _repartir_porte(porte,[(lid,sum(g.values())) for lid,_,g in paradas]).items():
                    coste[lid]+=n
        for _,lid,sid,_,uni in pendientes:
            n=quedan[lid,sid]
            if n>0:
                faltan.setdefault(lid,{})[sid]=n
        return viajeros,faltan,coste,extras
    while True:
        viajes, faltan, costes, extras = planear(faltas, cercanos)
        pagos={}; comun=int(st.fondo_comun); rechazar=None
        for lid in sorted(costes, key=lambda k: (k not in faltas,k)):
            n=costes[lid]; reserva=int(st.reservas.get(lid,0)); dia_antes,gasto=st.gastos.get(lid,(-1,0)); gasto=gasto if dia_antes==dia else 0
            m=gestion.motivo_no_pedir(n,reserva+comun,gasto,gestion.politica(p,lid).tope_diario)
            if m:
                rechazar=(lid,m); break
            propia=min(reserva,n);comun-=n-propia
            pagos[lid]=(n,propia,n-propia,reserva,gasto)
        if rechazar is None:
            return dict(dia=dia,viajes=viajes,faltan=faltan,pagos=pagos,extras=sorted(extras),excluidos=excluidos,comun=st.fondo_comun,
                        stock=dict((st.almacenes.get(mid) or {}).get('stock',{})))
        lid,m=rechazar
        if lid in cercanos:
            cercanos.pop(lid)
        else:
            excluidos[lid]=m
            faltas.pop(lid,None)


def confirmar(p, mid, ahora, oferta):
    if not oferta.get('pagos') or oferta != cotizar(p,mid,ahora//1440):
        return False
    _aplicar(p, mid, ahora, oferta)
    return True


def _aplicar(p, mid, ahora, oferta):
    st=p.j.clientela
    viajes=[]; consumir=defaultdict(int)
    for veh,nombre,_,paradas in oferta['viajes']:
        for lid,eta,genero in paradas:
            for sid,n in genero.items():consumir[sid]+=n
            viajes.append(dict(local=lid,llenar={},sumar=dict(genero),llega=ahora+eta,empresa=nombre,vehiculo=veh,origen=mid))
    if consumir:
        d=st.almacenes[mid]
        for sid,n in consumir.items():
            queda=d['stock'][sid]-n
            if queda: d['stock'][sid]=queda
            else: del d['stock'][sid]
    st.repartos.extend(viajes)
    for lid,(n,propia,comun,reserva,gasto) in oferta['pagos'].items():
        st.reservas[lid]=reserva-propia;st.fondo_comun-=comun;st.gastos[lid]=(ahora//1440,gasto+n)
    for veh, _, porte, _ in oferta["viajes"]:
        if veh is None:
            alm.anotar_flete_mensajeria(p, mid, porte, None)
    avisar_minimos(p)


def avisar_minimos(p):
    for mid,d in p.j.clientela.almacenes.items():
        avisados=d.setdefault('avisados',{})
        for sid,minimo in d.get('minimos',{}).items():
            n=int(d['stock'].get(sid,0))
            if n >= minimo:
                avisados.pop(sid,None)
            elif not avisados.get(sid):
                avisados[sid]=True
                local=p.mapas.get(mid)
                dato=alm.catalogo(p,mid).get(sid,(sid,0))
                p.decir(tr('Almacén de {local}: quedan {n} unidades de {seccion}, por debajo del mínimo {minimo}. No se ha hecho ningún pedido.').format(
                    local=local.nombre if local else mid,n=n,seccion=dato[0],minimo=minimo))


def cotizar_todo(p, dia):
    """El mismo lote revisable de «Reponer lo que falta», juntando todas las localidades con almacén y locales."""
    out = {}
    for mid in sorted(getattr(p.j.clientela, 'almacenes', None) or {}):
        oferta = cotizar(p, mid, dia)
        if oferta.get('pagos') or oferta.get('excluidos') or oferta.get('faltan'):
            out[mid] = oferta
    return out


def confirmar_todo(p, ahora, ofertas):
    """Todo o nada: primero se recotiza cada localidad; si algo cambió, no se cobra nada."""
    for mid, oferta in ofertas.items():
        if oferta != cotizar(p, mid, ahora // 1440):
            return False
    pagos = [pago for oferta in ofertas.values() for pago in oferta.get('pagos', {}).values()]
    if not pagos or sum(pago[2] for pago in pagos) > p.j.clientela.fondo_comun:
        return False
    for mid, oferta in ofertas.items():
        if oferta.get('pagos'):
            _aplicar(p, mid, ahora, oferta)
    return True
