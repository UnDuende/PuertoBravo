"""El taxi alquilado en la parada, con sus llaves (propuesta del foro): trabajar de taxista sin robar nada.

Con la opción «Alquilar un taxi con sus llaves» (de serie, sí), en una parada de taxis pagas el alquiler y una fianza, te
dan las llaves y sales con el taxi a la calle, ya trabajando: la J termina el servicio, como siempre. Cuando acabes, lo
devuelves en cualquier parada de taxis, aparcado junto a ella o montado en él, y te devuelven la fianza. Si el taxi acaba
destrozado, la fianza se pierde. Subirte a él nunca es robarlo. Con no, como antes: te lo dejan aparcado en la calle, sin
fianza, y lo usas mientras quieras.

En un servidor en línea, como antes (sin fianza): el dinero lo lleva el servidor. Los precios están en los datos (vida.json,
tarifas: alquiler_taxi y fianza_taxi).
"""
from .i18n import tr
from .formato import euros
from .menus import Opcion

METROS_DEVOLVER = 40              # el taxi tiene que estar así de cerca de la parada para devolverlo


def con_llaves(p):
    return bool(p.cfg["taxi_llaves"]) and not p.en_servidor


def fianza(p):
    return max(0, int(p.precio("fianza_taxi", 60)))


def taxis_alquilados(p):
    """Los taxis que tienes alquilados con sus llaves, en esta localidad."""
    return [v for v in p.vehiculos if not v.muerto and getattr(v, "fianza_taxi", 0) > 0]


def opciones_parada(p, l, cerrar):
    """Lo del taxi alquilado en el menú de una parada de taxis: alquilarlo con sus llaves y devolverlo."""
    if not con_llaves(p):
        return []
    ops = []
    for v in taxis_alquilados(p):
        ops.append(Opcion(tr("Devolver el taxi alquilado y recuperar la fianza: {euros}").format(euros=euros(v.fianza_taxi)),
                          lambda v=v: devolver(p, l, v, cerrar),
                          ayuda=tr("Devuelves las llaves y te devuelven la fianza. El taxi tiene que estar aquí: aparcado junto a la parada, o montad[o|a] en él. "
                                   "Si estabas trabajando con él, se termina el servicio.")))
    precio, f = p.precio("alquiler_taxi", 40), fianza(p)
    ops.append(Opcion(tr("Alquilar un taxi con sus llaves y empezar a trabajar de taxista: {precio}, más {fianza} de fianza").format(precio=euros(precio), fianza=euros(f)),
                      lambda: alquilar(p, l, cerrar),
                      ayuda=tr("Te dan las llaves de un taxi aparcado en la puerta, te subes y empiezas a hacer carreras al momento: subirte no es robarlo. "
                               "La J termina el servicio. Cuando acabes, devuélvelo en cualquier parada de taxis y te devuelven la fianza; si lo destrozas, la pierdes.")))
    return ops


def alquilar(p, l, cerrar):
    j = p.j
    if taxis_alquilados(p):
        p.app.son("error")
        return p.decir(tr("Ya tienes un taxi alquilado: devuélvelo antes de alquilar otro."), True)
    if j.estrellas or p.mision:
        p.app.son("error")
        return p.decir(tr("Con la policía buscándote o en plena misión, en la parada no te alquilan ningún taxi."), True)
    precio, f = p.precio("alquiler_taxi", 40), fianza(p)
    if not p.pagar(precio + f):
        return None
    cerrar()
    if j.veh:
        p.salir_vehiculo(forzado=True)
    x, y, d = p.mundo.plaza_junto_a(l)
    p._despejar_plaza(x, y)
    v = p.crear_vehiculo("taxi", x, y, d, "aparcado")
    v.cerrado = False
    v.propio = True                                              # con sus llaves: subirte no es robarlo
    v.alquilado = True                                           # no es tuyo para venderlo en un desguace
    v.de_trabajo = True                                          # Mayúsculas L dice que es el del trabajo
    v.fianza_taxi = f
    p.son("llaves_local", cat="interfaz", vol=0.7)
    p.decir(tr("Te dan las llaves del taxi. Cuando acabes, devuélvelo en cualquier parada de taxis y te devuelven la fianza."), True)
    p.salir_interior(silencio=True)
    j.x, j.y = v.x, v.y
    p._subir(v, False)
    p.alternar_trabajo()
    return v


def devolver(p, l, v, cerrar):
    j = p.j
    if v.muerto or v not in p.vehiculos:
        p.app.son("error")
        return p.decir(tr("Ese taxi ya no existe: la fianza se pierde."), True)
    if v.dist(l.x, l.y) > METROS_DEVOLVER:
        p.app.son("error")
        return p.decir(tr("El taxi no está aquí: tráelo hasta la parada. {situar}.").format(situar=p.situar(v.x, v.y, tr("Está"))), True)
    cerrar()
    if p.trabajo and p.trabajo.get("veh") is v:
        p.terminar_trabajo(tr("Fin del servicio."))
    if j.veh is v:
        p.salir_vehiculo(forzado=True)
    n = int(getattr(v, "fianza_taxi", 0))
    v.fianza_taxi = 0
    p.quitar_vehiculo(v)
    p.son("llaves_local", cat="interfaz", vol=0.7)
    p.decir(tr("Devuelves las llaves del taxi en la parada. Te devuelven la fianza."), True)
    if n > 0:
        p.dar_dinero(n, tr("Fianza del taxi"))
    return True


def opcion(si_no):
    """En Opciones, Vida, reputación y consecuencias (menus_opciones.py)."""
    return si_no("taxi_llaves", tr("Alquilar un taxi con sus llaves, para trabajar y devolverlo"),
                 tr("Con sí, que es lo de serie, en una parada de taxis pagas el alquiler y una fianza, te dan las llaves y sales con el taxi ya trabajando de taxista: "
                    "subirte no es robarlo, y la J termina el servicio. Al acabar, lo devuelves en cualquier parada de taxis, aparcado junto a ella o montado en él, "
                    "y te devuelven la fianza; si lo destrozas, la pierdes. Con no, como antes: te lo dejan aparcado en la calle, sin fianza, y lo usas mientras quieras. "
                    "En un servidor en línea, siempre como antes. Los precios, en el editor de mods."))
