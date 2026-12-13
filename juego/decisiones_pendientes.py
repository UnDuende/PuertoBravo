"""Decisiones pendientes, en el móvil: los asuntos, las crisis y los plenos de la alcaldía y los avisos de género de tus
locales, por plazo. Solo reúne y abre lo de cada sitio; cada uno sigue decidiendo y cobrando lo suyo (alcaldia.py,
menus_alcaldia.py, clientela.py). Se ve con la opción movil_decisiones."""
from dataclasses import dataclass
from typing import Callable

from . import agenda, alcaldia, menus_alcaldia, poder as PO
from .i18n import tr
from .menus import Menu, Opcion


@dataclass(frozen=True)
class Decision:
    clave: tuple
    hasta: int
    texto: str
    ayuda: str
    abrir: Callable


def _ahora(p):
    return p.dia * 1440 + int(p.reloj % 1440)


def _ir_al_despacho(p, mid):
    l = p.alc_despacho(mid)
    if l is None:
        p.decir(tr('No encuentro el despacho de esta localidad.'), True)
        return
    app = p.app

    def marcar():
        app.cerrar(menu)
        p.gps_a_lugar(l, desvio=True)

    menu = Menu(app, tr('Hay que ir a {lugar}.').format(lugar=l.nombre), [
        Opcion(tr('Marcar en el GPS como desvío'), marcar,
               ayuda=tr('No abre el despacho ni toma la decisión. Puedes volver a tu objetivo con Mayúsculas O.')),
        Opcion(tr('Volver'), lambda: app.cerrar(menu))])
    app.abrir(menu)


def _si_vence(p, mid, d):
    op = d['opciones'][d['ignorar']]
    texto = str(op['texto']).rstrip('. ')
    efecto = menus_alcaldia.efecto_municipal_txt(p, mid, op)
    if not efecto:
        return tr('Si vence: {texto}.').format(texto=texto)
    return tr('Si vence: {texto}. {efecto}.').format(texto=texto, efecto=PO.may(efecto))


def _refrescar_cima(p):
    cima = p.app.pila[-1] if p.app.pila else None
    if hasattr(cima, "refrescar"):
        cima.refrescar(False)


def reunir(p):
    """Lee las fuentes originales. No cambia el GPS, no resuelve nada ni cotiza pedidos nuevos."""
    if p.en_servidor:
        return []
    ahora = _ahora(p)
    filas = {}

    def sumar(clave, hasta, texto, ayuda, abrir):
        if hasta > ahora:
            filas.setdefault(clave, Decision(clave, hasta, texto, ayuda, abrir))

    if alcaldia.gobierno(p):
        for mid in p.alc_gobernadas():
            loc = p.alc_nombre_loc(mid)
            for _, a, d in p.alc_asuntos(mid):
                plazo = int(a['plazo'])
                movil = d.get('movil') or p.alc_titere(mid)
                texto = (tr('{loc}: {asunto}') if movil else tr('{loc}: {asunto} En tu despacho.')).format(loc=loc, asunto=d['texto'])
                sumar(('asunto', mid, a['id'], a['dia']), (plazo + 1) * 1440, texto, _si_vence(p, mid, d),
                      (lambda m=mid, aviso=a: menus_alcaldia.abrir_asunto(p, m, aviso, desde_movil=not p.alc_titere(m)))
                      if movil else (lambda m=mid: _ir_al_despacho(p, m)))
            a = p.alc_l(mid).get('crisis')
            d = alcaldia.crisis_def(a.get('id')) if a else None
            if d:
                sumar(('crisis', mid, a['id'], a['dia']), (int(a['plazo']) + 1) * 1440,
                      tr('Crisis en {loc}: {asunto}').format(loc=loc, asunto=d['texto']),
                      _si_vence(p, mid, d), lambda m=mid: menus_alcaldia.menu_crisis(p, m))
            pleno = p.alc_pleno(mid)
            en_campana = alcaldia.es_pb(p, mid) and p.poc().get('campana')
            d = alcaldia.ordenanza_def(pleno['ordenanza']) if pleno and not en_campana else None
            if d:
                remoto = p.alc_titere(mid)
                texto = (tr('Votación en {loc}: {ordenanza}.') if remoto else tr('Votación en {loc}: {ordenanza}. En tu despacho.')).format(loc=loc, ordenanza=d['nombre'])
                sumar(('pleno', mid, pleno['ordenanza'], pleno['dia']), int(pleno['dia']) * 1440, texto,
                      tr('Si no intervienes, se vota con los apoyos que ya tienes.'),
                      (lambda m=mid: menus_alcaldia.menu_pleno(p, m)) if remoto else (lambda m=mid: _ir_al_despacho(p, m)))
    cl = p.sis.clientela
    if cl.activa():
        for a in cl.j.clientela.avisos:
            l = p.lugares.get(a['local'])
            if a['tipo'] == 'genero' and l is not None:
                sumar(('genero', l.id, a.get('sid') or '', a['hasta']), int(a['hasta']),
                      tr('{local}: {aviso}').format(local=l.nombre, aviso=a['texto']),
                      tr('Si vence: no se hace ningún pedido y el local sigue con el género que tenga.'),
                      lambda aviso=a: cl.abrir_aviso(aviso, lambda: _refrescar_cima(p)))
    return sorted(filas.values(), key=lambda f: (f.hasta, f.clave))


def _hoy(p, f):
    return f.hasta <= (p.dia + 1) * 1440


def _plazo(p, f):
    """«Vence hoy a las 8 de la tarde», «Vence a medianoche, al acabar mañana»: las horas como las dice la agenda."""
    if f.hasta % 1440 == 0:
        if _hoy(p, f):
            return tr('Vence hoy a medianoche')
        return tr('Vence a medianoche, al acabar {cuando}').format(cuando=agenda.cuando_txt(p, f.hasta - 1, hora=False))
    return tr('Vence {cuando}').format(cuando=agenda.cuando_txt(p, f.hasta))


class MenuDecisiones(Menu):
    """Conserva el foco por asunto al volver. Si desaparece, queda el más cercano."""
    def refrescar(self, hablar=True):
        anterior = getattr(self.opciones[self.i], 'decision', None) if self.opciones and self.i < len(self.opciones) else None
        super().refrescar(False)
        if anterior is not None:
            self.i = next((i for i, o in enumerate(self.opciones) if getattr(o, 'decision', None) == anterior), self.i)
        if hablar:
            self.leer()


def abrir(p):
    app = p.app
    ocultas = set()
    mostrar = False

    def visibles():
        return [f for f in reunir(p) if mostrar or f.clave not in ocultas]

    def titulo():
        filas = visibles()
        hoy = sum(_hoy(p, f) for f in filas)
        return tr('Decisiones pendientes. Vencen hoy: {hoy}. Pueden esperar: {resto}.').format(hoy=hoy, resto=len(filas) - hoy)

    def posponer(clave):
        ocultas.add(clave)
        menu.refrescar(False)
        p.decir(tr('Oculta en esta lista por ahora. El plazo sigue siendo el mismo.'), True)

    def alternar():
        nonlocal mostrar
        mostrar = not mostrar
        menu.refrescar(True)

    def ver(clave):
        f = next((f for f in reunir(p) if f.clave == clave), None)
        if f is None:
            menu.refrescar(False)
            p.decir(tr('El asunto ya no está pendiente.'), True)
            return
        def abrir_original():
            app.cerrar(detalle)
            if f.abrir() is False:
                menu.refrescar(False)
                p.app.son("error")
                p.decir(tr('El asunto ya no está pendiente.'), True)
        def ocultar():
            app.cerrar(detalle)
            posponer(clave)
        detalle = Menu(app, f.texto, [Opcion(tr('Abrir la decisión original'), abrir_original, ayuda=f.ayuda),
                       Opcion(tr('Posponer en esta lista'), ocultar,
                              ayuda=tr('Solo la oculta mientras usas esta pantalla. No cambia el plazo ni los avisos del juego.')),
                       Opcion(tr('Volver'), lambda: app.cerrar(detalle))])
        app.abrir(detalle)

    def opciones():
        ops = []
        for f in visibles():
            o = Opcion(_plazo(p, f) + '. ' + f.texto, lambda clave=f.clave: ver(clave), ayuda=f.ayuda)
            o.decision = f.clave
            ops.append(o)
        if not ops:
            ops.append(Opcion(tr('No hay decisiones a la vista.'), ayuda=tr('Aquí salen los asuntos, las crisis y los plenos de la alcaldía que gobiernas '
                                                                           'y los pedidos de género de tus locales que esperan respuesta.')))
        if ocultas:
            ops.append(Opcion(tr('Ocultar lo pospuesto') if mostrar else tr('Mostrar lo pospuesto'), alternar,
                              ayuda=tr('Vuelve a poner en la lista, o a quitar, lo que has pospuesto. Lo pospuesto sigue con su plazo y se olvida al salir de esta lista.')))
        return ops

    menu = MenuDecisiones(app, titulo, opciones)
    app.abrir(menu)


def opciones_movil(p):
    if p.en_servidor or not alcaldia._cfg(p, "movil_decisiones", True):
        return []
    return [Opcion(tr('Decisiones pendientes'), lambda: abrir(p),
                   ayuda=tr('Asuntos de la alcaldía y avisos de género por plazo. Intro abre la lista. Aquí no se cobra ni se decide nada.'))]


def opcion_confirmar(si_no, D):
    """La entrada de la sección «La alcaldía» de Opciones (menus_opciones)."""
    return si_no("alcaldia_confirmar_gasto", tr("La alcaldía: confirmar los gastos de las arcas"),
                 tr("Con sí, que es lo de serie, antes de una decisión, una crisis o una negociación del pleno que saca dinero de las arcas, el juego te dice "
                    "lo que cuesta, lo que hay y lo que quedaría, y pide que lo confirmes. Con no, se paga en cuanto eliges."),
                 depende=D("politica_municipal", "alcaldia", cuando=lambda c: c["politica_municipal"] == "efectos" and c["alcaldia"] == "todo", cadena=False))


def opcion_movil(si_no):
    """La entrada de la sección «El móvil y el portátil» de Opciones (menus_opciones)."""
    return si_no("movil_decisiones", tr("Decisiones pendientes en el móvil"),
                 tr("Con sí, que es lo de serie, el móvil tiene «Decisiones pendientes»: los asuntos, las crisis y los plenos de la alcaldía y los pedidos "
                    "de género de tus locales, ordenados por lo que antes vence, para abrir cada uno desde ahí. Con no, no sale, y cada cosa se ve en su sitio."))
