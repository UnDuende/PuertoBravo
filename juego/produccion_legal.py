"""Piloto local: producción nocturna, depósito de la localidad y venta directa.

El depósito del piloto es un inventario, no un edificio ni una empresa de reparto. La partida de serie no tiene el
almacén de la rama privada. No se usa el reparto de proveedor: fija un nivel de estante, no transporta cantidades.
"""
from . import dependiente, locales
from .i18n import tr
from .menus import Menu, Opcion

PRODUCCION = {}


def configurar(datos):
    """Carga solo las fichas de negocios presentes en el mundo activo."""
    lugares = {l['id'] for m in datos['mapas'] for l in m.get('lugares', []) if l.get('tipo') == 'negocio'}
    PRODUCCION.clear()
    for ficha in datos.get('produccion_legal', []):
        if (ficha.get('id') in lugares and isinstance(ficha.get('seccion'), str) and ficha['seccion']
                and all(type(ficha.get(k)) is int and ficha[k] > 0 for k in ('ritmo', 'tope', 'precio', 'tope_deposito'))):
            PRODUCCION[ficha['id']] = ficha.copy()


def planta(p, l):
    if not p.en_servidor and l is not None and l.id in p.j.propiedades:
        return PRODUCCION.get(l.id)
    return None


def dia(p):
    """Produce una vez por medianoche, hasta el tope; no fabrica en red ni en un negocio ajeno."""
    if p.en_servidor:
        return
    estado = p.j.produccion_legal
    hechas = []
    for lid in sorted(PRODUCCION):
        l = p.lugares.get(lid)
        ficha = planta(p, l)
        if ficha is None or estado.dias.get(lid) == p.dia:
            continue
        estado.dias[lid] = p.dia
        antes = estado.stock.get(lid, 0)
        unidades = max(0, min(ficha['ritmo'], ficha['tope'] - antes))
        if unidades:
            estado.stock[lid] = antes + unidades
            hechas.append(tr('{n} de {seccion} en {planta}').format(n=unidades, seccion=ficha['seccion'], planta=l.nombre))
    if hechas:
        p.decir(tr('Tu producción de hoy: {lista}.').format(lista=', '.join(hechas)))


def _deposito(p, l):
    return p.j.produccion_legal.depositos.get(l.mapa, {})


def depositar(p, l, n):
    """Mueve unidades de la planta al depósito; el sobrante se queda en la planta."""
    ficha = planta(p, l)
    if ficha is None or n <= 0:
        return 0
    seccion = ficha['seccion']
    e = p.j.produccion_legal
    antes = _deposito(p, l).get(seccion, 0)
    mueve = min(n, e.stock.get(l.id, 0), max(0, ficha['tope_deposito'] - antes))
    if mueve:
        e.stock[l.id] -= mueve
        e.depositos.setdefault(l.mapa, {})[seccion] = antes + mueve
    return mueve


def surtir(p, l):
    """Retira del depósito solo el género que cabe en los mostradores propios de esa localidad."""
    ficha = planta(p, l)
    if ficha is None:
        return 0
    seccion = ficha['seccion']
    deposito = _deposito(p, l)
    movidas = 0
    tope = dependiente.AJ.entero('genero_tope')
    cl = p.sis.clientela
    for local, estado in cl.negocios():
        if not deposito.get(seccion, 0):
            break
        if local.mapa != l.mapa or (estado.get('vendes') is not None and seccion not in estado['vendes']):
            continue
        mostrador = locales.mostrador_local(p, local)
        if not mostrador or not any(s['id'] == seccion for s, _ in dependiente.catalogo(p, local, mostrador)):
            continue
        if any(seccion in (r.get('llenar') or {}) or seccion in (r.get('sumar') or {}) for r in cl.en_camino(local)):
            continue                                              # no mezclar un pedido externo ya en camino con el piloto
        genero = estado.setdefault('genero', {})
        antes = genero.get(seccion, 0)
        mueve = min(max(0, tope - antes), deposito[seccion])
        if mueve:
            genero[seccion] = antes + mueve
            deposito[seccion] -= mueve
            movidas += mueve
    return movidas


def _vender(p, l):
    ficha = planta(p, l)
    e = p.j.produccion_legal
    n = e.stock.get(l.id, 0)
    if ficha is None or n <= 0:
        p.app.son('menu_borde')
        return p.decir(tr('No queda producción sin vender.'), True)
    total = n * ficha['precio']
    app = p.app
    confirmado = False

    def si():
        nonlocal confirmado
        if confirmado:
            return
        confirmado = True
        app.cerrar(menu)
        if planta(p, l) != ficha or e.stock.get(l.id, 0) != n:
            return p.decir(tr('Cambió la producción. Abre la venta otra vez.'), True)
        e.stock[l.id] = 0
        p.dar_dinero(total, tr('Venta de la producción de {planta}').format(planta=l.nombre))

    menu = Menu(app, tr('¿Vender las {n} unidades por {euros} euros?').format(n=n, euros=total),
                [Opcion(tr('No, de momento'), lambda: app.cerrar(menu)), Opcion(tr('Sí, vender'), si)])
    app.abrir(menu)


def opciones_lugar(p, l, menu):
    if not isinstance(menu, Menu) or menu is p:
        return
    ficha = planta(p, l)
    if ficha is None:
        return

    def existencias():
        p.decir(tr('En la planta: {n} de {seccion}. En el depósito de la localidad: {d}.').format(
            n=p.j.produccion_legal.stock.get(l.id, 0), seccion=ficha['seccion'], d=_deposito(p, l).get(ficha['seccion'], 0)), True)

    def mover(accion):
        n = accion()
        p.son('carga_cajas', cat='interfaz', vol=0.7) if n else p.app.son('menu_borde')
        p.decir(tr('Unidades movidas: {n}.').format(n=n), True)
        existencias()

    def guardar():
        app = p.app

        def elegir(n):
            app.cerrar(submenu)
            mover(lambda: depositar(p, l, n))

        submenu = Menu(app, tr('¿Cuánto quieres guardar en el depósito?'),
                       [Opcion(tr('Guardar hasta {n} unidades').format(n=n), lambda n=n: elegir(n)) for n in (1, 5, 10)]
                       + [Opcion(tr('Guardar todo lo que quepa'), lambda: elegir(p.j.produccion_legal.stock.get(l.id, 0)))])
        app.abrir(submenu)

    extra = [Opcion(tr('Consultar existencias de la planta y el depósito'), existencias),
             Opcion(tr('Guardar producción en el depósito local'), guardar,
                    ayuda=tr('Mueve género propio al depósito. Lo que no cabe se queda en la planta.')),
             Opcion(tr('Surtir tus locales desde el depósito'), lambda: mover(lambda: surtir(p, l)),
                    ayuda=tr('En este piloto, el traslado es inmediato. No compra género ni contrata flete.')),
             Opcion(tr('Vender la producción que queda en la planta'), lambda: _vender(p, l),
                    ayuda=tr('Vende al por mayor lo que queda en esta planta, sin tocar el depósito.'))]
    for o in extra:
        menu.opciones.insert(max(0, len(menu.opciones) - 1), o)
