"""Los vehículos eléctricos y la puerta del autobús (issue 169).

- Batería en vez de depósito: un modelo con la marca «electrico» (vehiculos.json) gasta, con la opción de combustible
  activada, igual que uno de gasolina, pero lo que lleva es una batería: su «deposito» son kilovatios hora. Se carga en
  el punto de carga de cualquier gasolinera (se paga por kilovatio hora), con la asistencia en carretera o, con la opción
  «carga_en_casa», durmiendo en una casa tuya con el vehículo en su garaje. Un bidón de gasolina no le sirve.
- Los eléctricos de serie (el taxi, el turismo y el autobús) son solo sin conexión: en un servidor no salen en el tráfico,
  ni en los concesionarios, las paradas o las estaciones, y no cambian la huella del mundo. Sin conexión salen por la
  calle con la opción «electricos_calle». El taxi
  eléctrico se alquila en las paradas de taxis y el autobús eléctrico se coge en las estaciones de autobuses: los dos
  van en el campo «vehiculos_oficio» del local (trabajos.py).
- La puerta del autobús (opción «puerta_autobus»): en todos los autobuses, los modelos con el trabajo de autobús, se oye
  la puerta que se abre y se cierra en cada parada del trabajo de conductor, al subir y bajar tú, y en el autobús que te
  lleva de una localidad a otra (pasajeros.py y pantallas.py).

Los números, las frases y los sonidos están en data/datos/aliento_motos.json (sección vehiculos_electricos), que un mod
puede cambiar.
"""
from types import SimpleNamespace

from .ajustes import Ajustes
from .i18n import tr

AJ = Ajustes("vehiculos_electricos", {
    "precio_kwh": 0.45, "puerta_cierra": 1.0, "puerta_subir": 1.6,
}, {
    "modelos_nuevos": ["taxi_electrico", "coche_electrico", "autobus_electrico"],
    "sonido_puerta_abrir": ["puerta_autobus_abrir"],
    "sonido_puerta_cerrar": ["puerta_autobus_cerrar"],
    "sonido_carga": ["carga_electrica"],
    "frases_sin_bateria": [tr("Te has quedado sin batería. El motor eléctrico se apaga. Con el móvil, en Servicios, puedes llamar a la asistencia en carretera.")],
    "frases_casi": [tr("Casi no queda batería. Cárgala ya.")],
    "frases_reserva": [tr("Queda poca batería.")],
    "frases_no_arranca": [tr("No arranca: la batería está vacía.")],
    "frases_bidon": [tr("{vehiculo} no lleva gasolina, sino batería: se carga en el punto de carga de una gasolinera, o en el garaje de tu casa mientras duermes.")],
    "frases_asistencia": [tr("En media hora llega la asistencia con una batería portátil y le carga {kwh} kilovatios hora.")],
    "frases_carga_casa": [tr("En el garaje, {n} vehículos eléctricos se han cargado del todo.")],
    "frases_carga_casa_uno": [tr("En el garaje, {vehiculo} se ha cargado del todo.")],
}, cero=("precio_kwh", "puerta_cierra"))


def electrico(modelo):
    """¿Lleva batería en vez de depósito?"""
    return bool((modelo or {}).get("electrico"))


def precio_kwh(lugar=None):
    """Lo que cuesta el kilovatio hora: el del punto de carga de esa gasolinera, si lo pone, o el general."""
    try:
        return float(lugar.get("precio_kwh") or AJ("precio_kwh")) if lugar is not None else AJ("precio_kwh")
    except (TypeError, ValueError):
        return AJ("precio_kwh")


def sonido(clave):
    lista = AJ.lista(clave)
    return lista[0] if lista else ""


def frase(clave, **kw):
    return AJ.frase(clave, **kw)


def fuera_de_linea(p, ident):
    """¿Es un vehículo marcado «solo_sin_conexion» y se juega en un servidor? Entonces no existe: los eléctricos nuevos
    quedan fuera de la huella del mundo, para que un servidor de la versión anterior siga valiendo."""
    return bool(getattr(p, "en_servidor", False)) and str(ident) in set(((p.datos.get("solo_sin_conexion") or {}).get("vehiculos")) or ())


def en_calle(p, ident):
    """¿Puede salir este modelo en el tráfico o aparcado? Los eléctricos nuevos, solo con su opción y sin conexión."""
    return (bool(p.cfg["electricos_calle"]) or ident not in AJ.lista("modelos_nuevos")) and not fuera_de_linea(p, ident)


def es_autobus(modelo):
    """Los autobuses: los modelos de tierra con el trabajo de conductor de autobús, de serie o de un mod."""
    modelo = modelo or {}
    return modelo.get("trabajo") == "autobus" and not modelo.get("barco") and not modelo.get("vuela")


def puerta_autobus(cfg, modelo):
    """¿Suena la puerta neumática del autobús en este modelo?"""
    return bool(cfg["puerta_autobus"]) and es_autobus(modelo)


def al_dormir_en_casa(p, lugar):
    """Con la carga en casa, los eléctricos del garaje de esta casa amanecen con la batería llena. Devuelve el texto."""
    from . import combustible, sistemas
    if not (p.cfg["carga_en_casa"] and p.combustible_activo()):
        return ""
    cargados = []
    for d in p.j.garajes.get(lugar.id, []):
        modelo = p.modelos.get(d.get("modelo"))
        if not modelo or not electrico(modelo):
            continue
        cap = combustible.deposito(modelo) * sistemas.factor_deposito(SimpleNamespace(mejoras=dict(d.get("mejoras") or {})))
        lleva = d.get("litros")                                  # sin apuntar: se guardó sin mirar la batería
        if cap > 0 and (lleva is None or float(lleva) < cap - 0.5):
            d["litros"] = round(cap, 1)
            cargados.append(d.get("nombre") or modelo["nombre"])
    if not cargados:
        return ""
    if len(cargados) == 1:
        return " " + frase("frases_carga_casa_uno", vehiculo=cargados[0])
    return " " + frase("frases_carga_casa", n=len(cargados))


def opciones(si_no):
    """Las opciones de Movimiento y conducción: los eléctricos por la calle, la carga en casa y la puerta del autobús."""
    return [si_no("electricos_calle", tr("Los vehículos eléctricos también por la calle"),
                  tr("Con sí, que es lo de serie, el taxi eléctrico, el turismo eléctrico Voltio Sereno y el autobús urbano eléctrico circulan en el tráfico "
                     "y aparecen aparcados por los barrios, como los demás. Son solo para jugar sin conexión: en un servidor no salen. Con no, el Voltio Sereno solo se compra en los concesionarios, el taxi eléctrico "
                     "se alquila en las paradas de taxis y el autobús eléctrico se coge en las estaciones de autobuses, pero no salen por la calle.")),
            si_no("carga_en_casa", tr("Los eléctricos se cargan en el garaje de casa"),
                  tr("Con el combustible activado, los vehículos eléctricos llevan batería en vez de depósito: gastan al rodar, la tecla V dice cuánta queda "
                     "y se cargan en el punto de carga de cualquier gasolinera, pagando cada kilovatio hora, o llamando a la asistencia en carretera. "
                     "Con sí, que es lo de serie, además, si duermes en una casa tuya, los eléctricos que tengas guardados en su garaje amanecen "
                     "con la batería llena, sin pagar nada. Con no, solo se cargan en las gasolineras y con la asistencia. Un bidón de gasolina no les sirve."),
                  depende="combustible"),
            si_no("puerta_autobus", tr("La puerta del autobús"),
                  tr("Con sí, que es lo de serie, en todos los autobuses, de combustible o eléctricos, se oye la puerta neumática que se abre y se cierra: "
                     "en cada parada del trabajo de conductor de autobús, antes y después de que bajen y suban los viajeros; cuando tú subes o bajas de un autobús; "
                     "y en el autobús que te lleva de una localidad a otra desde la estación. Con no, suenan como una puerta de coche, como antes."))]
