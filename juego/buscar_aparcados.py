"""El móvil consulta las plazas de los modelos que buscan los receptadores, sin poblar el mapa."""
import math
from types import SimpleNamespace

from . import desguace
from .i18n import tr


def _disponible(p, v, modelo_id):
    return (v.modelo["id"] == modelo_id and v.ia == "aparcado" and not v.muerto and not v.ocupado
            and v is not p.j.veh and not v.tag
            and not getattr(v, "con_chofer", False) and not getattr(v, "traido", False)
            and not getattr(v, "mio", False) and not getattr(v, "propio", False)
            and getattr(v, "id_red", None) is None and getattr(v, "remolcado_por", None) is None)


def _estacion(mapa, tipo="tren"):
    return next((l for l in mapa.lugares.values() if l.tipo == tipo), None)


def plazas(p, mapa, modelo_id):
    """Da (x, y) de los coches disponibles o de las plazas que les corresponden hoy."""
    local = mapa is p.mundo
    propios = ([(v.x, v.y) for v in p.vehiculos if getattr(v, "mio", False)] if local else
               [(float(v["x"]), float(v["y"])) for v in p.mis_lejos if v.get("mapa") == mapa.id and v.get("modelo") in p.modelos])
    if local:
        for v in p.vehiculos:
            if _disponible(p, v, modelo_id):
                yield v.x, v.y
    for plaza in mapa.aparcados:
        if local and (plaza["id"] in p.plazas_activas or plaza["id"] in p.plazas_usadas):
            continue
        if not desguace.plaza_tapada(plaza, propios) and desguace.modelo_aparcado(p, mapa, plaza) == modelo_id:
            yield plaza["x"], plaza["y"]


def mas_cercano(puntos, origen):
    return min(puntos, key=lambda xy: math.dist(xy, origen), default=None)


def _otra_localidad(p, modelo_id):
    origen = p.mundo
    tren = _estacion(origen)
    bus = _estacion(origen, "estacion")
    opciones = []
    for mapa in p.mapas.values():
        if mapa is origen or not p.mapa_jugable(mapa.id) or p.sis.mundo_abierto.cerrada(mapa.id):
            continue
        puntos = list(plazas(p, mapa, modelo_id))
        if not puntos:
            continue
        saltos = p.saltos_por_tierra(origen.id, mapa.id)
        llegada = _estacion(mapa)
        if saltos and tren is not None and llegada is not None:
            distancia = min(math.dist(xy, (llegada.x, llegada.y)) for xy in puntos)
            opciones.append(((0, saltos, distancia, mapa.id), mapa, "tren", tren))
        elif saltos:
            llegada = _estacion(mapa, "estacion")
            if bus is not None and llegada is not None:
                distancia = min(math.dist(xy, (llegada.x, llegada.y)) for xy in puntos)
                opciones.append(((1, saltos, distancia, mapa.id), mapa, "bus", bus))
            else:
                opciones.append(((2, saltos, 0, mapa.id), mapa, "tierra", None))
        else:
            conexion = p.conexion_hacia(mapa.id)
            if conexion is not None and conexion.tipo in ("embarcadero", "muelle"):
                medio = "mar"
            elif _estacion(origen, "aeropuerto") is not None and _estacion(mapa, "aeropuerto") is not None:
                medio = "aire"
            else:
                medio = "sin_ruta"
            opciones.append(((3 if medio == "mar" else 4, 0, 0, mapa.id), mapa, medio, None))
    if opciones:
        return min(opciones, key=lambda o: o[0])[1:]
    return None


def _cerrar_menus(p):
    while p.app.pila and p.app.pila[-1] is not p:
        p.app.cerrar(p.app.pila[-1])


def _no_se_puede(p, texto):
    p.app.son("error")
    p.app.decir(texto, True)


def _marcar_otra(p, modelo):
    opcion = _otra_localidad(p, modelo["id"])
    if opcion is None:
        _no_se_puede(p, tr("No hay aparcado ningún vehículo del modelo {modelo} que puedas llevarte, ni aquí ni en otra localidad.").format(modelo=modelo["nombre"]))
        return
    mapa, medio, estacion = opcion
    datos = dict(modelo=modelo["nombre"], localidad=mapa.nombre)
    if estacion is not None:
        _cerrar_menus(p)
        p.fijar_gps(estacion.x, estacion.y, estacion.nombre, radio=6)
        if medio == "tren":
            texto = tr("Según las plazas de hoy, en {localidad} hay aparcado un vehículo del modelo {modelo}. GPS marcado a {estacion}: toma el tren.")
        else:
            texto = tr("Según las plazas de hoy, en {localidad} hay aparcado un vehículo del modelo {modelo}. No hay tren desde aquí: GPS marcado a {estacion}, toma el autobús.")
        p.decir(texto.format(estacion=estacion.nombre, **datos), True)
        return
    if medio == "mar":
        texto = tr("Según las plazas de hoy, en {localidad} hay aparcado un vehículo del modelo {modelo}. Se llega por mar, y el GPS no marca esa ruta.")
    elif medio == "aire":
        texto = tr("Según las plazas de hoy, en {localidad} hay aparcado un vehículo del modelo {modelo}. No se llega por tierra, y el GPS no marca una ruta aérea.")
    else:
        texto = tr("Según las plazas de hoy, en {localidad} hay aparcado un vehículo del modelo {modelo}, pero desde aquí no encuentro cómo llegar en transporte público, y el GPS no marca la ruta.")
    p.app.decir(texto.format(**datos), True)


def marcar(p, receptor, modelo):
    """Intro sobre un modelo de Receptadores: el GPS al más cercano aparcado, o a la estación si está en otra localidad."""
    if getattr(p, "en_servidor", False) or not p.cfg["localizador_receptadores"]:
        _no_se_puede(p, tr("El localizador de los receptadores no está disponible."))
        return
    if p.mision:
        _no_se_puede(p, tr("No puedes buscar vehículos para los receptadores durante una misión."))
        return
    if not p.prima_receptador(SimpleNamespace(modelo=modelo), receptor):
        _no_se_puede(p, tr("Ese receptador ya no paga una prima por ese modelo."))
        return
    punto = mas_cercano(plazas(p, p.mundo, modelo["id"]), p.pos())
    if punto is None:
        return _marcar_otra(p, modelo)
    nombre = modelo["nombre"]
    _cerrar_menus(p)
    p.fijar_gps(*punto, nombre)
    p.decir(tr("GPS marcado al más cercano: {sitio}.").format(sitio=p.situar(*punto, nombre)), True)
