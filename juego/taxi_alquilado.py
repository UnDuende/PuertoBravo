"""El taxi alquilado en la parada y la grúa alquilada en el negocio de grúas, con sus llaves: trabajar sin robar nada.

Con la opción «Alquilar un taxi con sus llaves» (de serie, sí), en una parada de taxis pagas el alquiler y una fianza, te
dan las llaves y sales con el taxi a la calle, ya trabajando: la J termina el servicio, como siempre. Cuando acabes, lo
devuelves en cualquier parada de taxis, aparcado junto a ella o montado en él, y te devuelven la fianza. Si el taxi acaba
destrozado, la fianza se pierde. Subirte a él nunca es robarlo. Con no, como antes: te lo dejan aparcado en la calle, sin
fianza, y lo usas mientras quieras.

La grúa (issue 224), con la opción «Alquilar una grúa con sus llaves» (de serie, sí): en un negocio de grúas que no es
tuyo (los de «especial» gruas en los datos, como Grúas y Depósito Hierro) pagas el alquiler y la fianza, te dan las llaves
y sales con la grúa ya haciendo el servicio; la devuelves en cualquier negocio de grúas, igual que el taxi. Con no, la grúa
solo se tiene comprando el negocio o un taller.

En un servidor en línea, el taxi como antes (sin fianza) y la grúa no se alquila: el dinero lo lleva el servidor y el
negocio de grúas es solo sin conexión. Los precios están en los datos (vida.json, tarifas: alquiler_taxi, fianza_taxi,
alquiler_grua y fianza_grua). La fianza de los dos se guarda con el vehículo en fianza_taxi, como siempre.
"""
from .i18n import tr
from .formato import euros
from .menus import Opcion

METROS_DEVOLVER = 40              # el taxi tiene que estar así de cerca de la parada para devolverlo


def con_llaves(p):
    return bool(p.cfg["taxi_llaves"]) and not p.en_servidor


def fianza(p):
    return max(0, int(p.precio("fianza_taxi", 60)))


def alquilados(p, trabajo="taxi"):
    """Los vehículos de ese oficio (taxi o grúa) que tienes alquilados con sus llaves, en esta localidad."""
    return [v for v in p.vehiculos if not v.muerto and getattr(v, "fianza_taxi", 0) > 0 and (v.modelo.get("trabajo") or "taxi") == trabajo]


def taxis_alquilados(p):
    return alquilados(p, "taxi")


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


# ====================================================================== la grúa
def grua_con_llaves(p):
    return bool(p.cfg["grua_llaves"]) and not p.en_servidor


def fianza_grua(p):
    return max(0, int(p.precio("fianza_grua", 150)))


def es_de_gruas(l):
    return l is not None and l.get("especial") == "gruas"


def opciones_gruas(p, l, cerrar):
    """Lo de la grúa alquilada en el menú de un negocio de grúas que no es tuyo: alquilarla con sus llaves y devolverla."""
    if not grua_con_llaves(p) or not es_de_gruas(l) or p.modelos.get("grua") is None:
        return []
    ops = []
    for v in alquilados(p, "grua"):
        ops.append(Opcion(tr("Devolver la grúa alquilada y recuperar la fianza: {euros}").format(euros=euros(v.fianza_taxi)),
                          lambda v=v: devolver_grua(p, l, v, cerrar),
                          ayuda=tr("Devuelves las llaves y te devuelven la fianza. La grúa tiene que estar aquí: aparcada en la puerta, o montad[o|a] en ella. "
                                   "Si llevas un coche enganchado, suéltalo antes. Si estabas trabajando con ella, se termina el servicio.")))
    precio, f = p.precio("alquiler_grua", 60), fianza_grua(p)
    ops.append(Opcion(tr("Alquilar una grúa con sus llaves y empezar a trabajar: {precio}, más {fianza} de fianza").format(precio=euros(precio), fianza=euros(f)),
                      lambda: alquilar_grua(p, l, cerrar),
                      ayuda=tr("Te dan las llaves de una grúa aparcada en la puerta, te subes y empiezas el servicio de grúa al momento: subirte no es robarla. "
                               "La J termina el servicio. Cuando acabes, devuélvela en cualquier negocio de grúas y te devuelven la fianza; si la destrozas, la pierdes.")))
    return ops


def alquilar_grua(p, l, cerrar):
    j = p.j
    if alquilados(p, "grua"):
        p.app.son("error")
        return p.decir(tr("Ya tienes una grúa alquilada: devuélvela antes de alquilar otra."), True)
    if j.estrellas or p.mision:
        p.app.son("error")
        return p.decir(tr("Con la policía buscándote o en plena misión, no te alquilan ninguna grúa."), True)
    precio, f = p.precio("alquiler_grua", 60), fianza_grua(p)
    if not p.pagar(precio + f):
        return None
    cerrar()
    if j.veh:
        p.salir_vehiculo(forzado=True)
    x, y, d = p.mundo.plaza_junto_a(l)
    p._despejar_plaza(x, y)
    v = p.crear_vehiculo("grua", x, y, d, "aparcado")
    v.cerrado = False
    v.propio = True                                              # con sus llaves: subirte no es robarla
    v.alquilado = True                                           # no es tuya para venderla en un desguace
    v.de_trabajo = True
    v.fianza_taxi = f
    p.son("llaves_local", cat="interfaz", vol=0.7)
    p.son("grua_cabrestante", cat="interfaz", vol=0.5)
    p.decir(tr("Te dan las llaves de la grúa. Cuando acabes, devuélvela en cualquier negocio de grúas y te devuelven la fianza."), True)
    p.salir_interior(silencio=True)
    j.x, j.y = v.x, v.y
    p._subir(v, False)
    p.alternar_trabajo()
    return v


def devolver_grua(p, l, v, cerrar):
    j = p.j
    if v.muerto or v not in p.vehiculos:
        p.app.son("error")
        return p.decir(tr("Esa grúa ya no existe: la fianza se pierde."), True)
    if v.dist(l.x, l.y) > METROS_DEVOLVER:
        p.app.son("error")
        return p.decir(tr("La grúa no está aquí: tráela hasta el negocio de grúas. {situar}.").format(situar=p.situar(v.x, v.y, tr("Está"))), True)
    if getattr(v, "remolque", None) is not None:
        p.app.son("error")
        return p.decir(tr("Llevas un coche enganchado: suéltalo antes de devolver la grúa."), True)
    cerrar()
    if p.trabajo and p.trabajo.get("veh") is v:
        p.terminar_trabajo(tr("Fin del servicio."))
    if j.veh is v:
        p.salir_vehiculo(forzado=True)
    n = int(getattr(v, "fianza_taxi", 0))
    v.fianza_taxi = 0
    p.quitar_vehiculo(v)
    p.son("llaves_local", cat="interfaz", vol=0.7)
    p.decir(tr("Devuelves las llaves de la grúa. Te devuelven la fianza."), True)
    if n > 0:
        p.dar_dinero(n, tr("Fianza de la grúa"))
    return True


def opcion_grua(si_no):
    """En Opciones, Vida, reputación y consecuencias (menus_opciones.py)."""
    return si_no("grua_llaves", tr("Alquilar una grúa con sus llaves, para trabajar y devolverla"),
                 tr("Con sí, que es lo de serie, en un negocio de grúas que no es tuyo, como Grúas y Depósito Hierro en el Polígono, pagas el alquiler y una "
                    "fianza, te dan las llaves y sales con la grúa ya haciendo el servicio de grúa: subirte no es robarla, y la J termina el servicio. Al acabar, "
                    "la devuelves en cualquier negocio de grúas, aparcada en la puerta o montado en ella, y te devuelven la fianza; si la destrozas, la pierdes. "
                    "Con no, como antes: la grúa solo se tiene comprando el negocio de grúas o un taller. En un servidor en línea no se alquila, porque el negocio "
                    "de grúas es solo sin conexión. Los precios, en el editor de mods."))
