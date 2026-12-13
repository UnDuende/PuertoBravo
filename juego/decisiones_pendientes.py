"""El móvil reúne decisiones de la alcaldía y avisos de género; cada fuente sigue llevando lo suyo."""
from dataclasses import dataclass
from typing import Callable

from . import alcaldia, menus_alcaldia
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
    efecto = menus_alcaldia.efecto_municipal_txt(p, mid, op)
    return tr('Si vence: {texto}. {efecto}').format(texto=op['texto'], efecto=efecto).strip()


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
                texto = tr('{loc}: {asunto}').format(loc=loc, asunto=d['texto'])
                if not movil:
                    texto += ' ' + tr('En tu despacho.')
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
                texto = tr('Votación en {loc}: {ordenanza}').format(loc=loc, ordenanza=d['nombre'])
                if not remoto:
                    texto += ' ' + tr('En tu despacho.')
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
                      lambda aviso=a: cl.abrir_aviso(aviso, lambda: p.app.pila[-1].refrescar(False)))
    return sorted(filas.values(), key=lambda f: (f.hasta, f.clave))


def _hoy(p, f):
    return f.hasta <= (p.dia + 1) * 1440


def _plazo(p, f):
    dia, minuto = divmod(f.hasta, 1440)
    h, m = divmod(minuto, 60)
    if _hoy(p, f):
        return tr('Vence hoy a medianoche') if not minuto else tr('Vence hoy a las {h:02d}:{m:02d}').format(h=h, m=m)
    if not minuto:
        return tr('Vence al terminar el día {dia}').format(dia=dia - 1)
    return tr('Vence el día {dia} a las {h:02d}:{m:02d}').format(dia=dia, h=h, m=m)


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
            f.abrir()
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
            ops.append(Opcion(tr('No hay decisiones a la vista.')))
        if ocultas:
            ops.append(Opcion(tr('Ocultar lo pospuesto') if mostrar else tr('Mostrar lo pospuesto'), alternar))
        return ops

    menu = MenuDecisiones(app, titulo, opciones)
    app.abrir(menu)


def opciones_movil(p):
    if p.en_servidor:
        return []
    return [Opcion(tr('Decisiones pendientes'), lambda: abrir(p),
                   ayuda=tr('Asuntos de la alcaldía y avisos de género por plazo. Intro abre la lista. Aquí no se cobra ni se decide nada.'))]
