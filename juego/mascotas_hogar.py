"""Dónde vive cada uno de tus animales, y el vecino que los cuida (foro, mensaje 1327).

Cada animal está atado a la vivienda donde lo dejaste: tu gato vive en una casa concreta y tu perro, cuando lo mandas a
casa, espera en esa casa y no en otra, aunque tengas varias y en varias localidades. Una casa alquilada no es tuya para
vivir: allí no hay ningún animal tuyo.

- Al alquilar una casa donde vive un animal, con la opción «Al alquilar o vender una casa con animales» en preguntar
  (lo de serie), eliges adónde se muda; con «llevarlo solo», va a otra casa tuya y se dice. Al venderla, se va con tus
  cosas a la casa que elijas. Si una casa deja de ser tuya de cualquier otra forma, el animal se muda solo a otra tuya y
  se dice; sin ninguna, el gato lo cuidan en la protectora hasta que tengas otra, y el perro vuelve contigo.
- En el móvil, «Tus animales» dice dónde está cada uno y deja elegir en qué casa vive (perros_guardia.py pone ahí también
  los perros que guardan tus sitios).
- Un vecino de confianza, al que pagas cada día, les da de comer y de beber y los cuida mientras trabajas, viajas o estás
  en prisión, y te avisa si alguno se pone malo.

Las partidas de antes no tenían la casa apuntada: la primera vez, el gato y el perro que estaba en casa se quedan en la
casa de la localidad donde estás (o en la primera tuya), que es donde el juego los ponía. Estado en j.mascotas_mas
(estado_evolucion.py); números y frases en mascotas_aj.py y en los datos (evolucion.json, sección mascotas_mas).
"""
import random

from .i18n import tr
from .ajustes import quien_es
from .menus import Menu, Opcion
from .mascotas_aj import AJ

MODOS_TRASLADO = ("preguntar", "solo")


def _cfg(p, clave, serie):
    try:
        return p.cfg[clave]
    except (KeyError, TypeError, AttributeError):
        return serie


def activo(p):
    return bool(_cfg(p, "mascotas_mas", True))


def frase(clave, sexo="h", **kw):
    """Una frase de los datos con {o} según el animal sea macho o hembra, y las marcas de tu protagonista resueltas."""
    return quien_es(AJ.frase(clave, **kw)).replace("{o}", "a" if sexo == "m" else "o")


def sexo_txt(sexo):
    return tr("hembra") if sexo == "m" else tr("macho")


# ====================================================================== las viviendas
def es_vivienda(p, lid):
    """Una casa tuya sin alquilar, o la de tu pareja si vives allí: donde puede vivir un animal."""
    l = p.lug(lid) if lid else None
    if l is not None and getattr(p.j, "convive", None) and lid == getattr(p.j, "convive_casa", ""):
        return True
    return l is not None and lid in p.j.propiedades and l.tipo == "casa" and not p.alquilada(lid)


def viviendas(p, excepto=None):
    ids = list(p.j.propiedades) + ([p.j.convive_casa] if getattr(p.j, "convive", None) and getattr(p.j, "convive_casa", "") not in p.j.propiedades else [])
    return [l for l in (p.lug(i) for i in ids if i) if l is not None and l.id != excepto and es_vivienda(p, l.id)]


def preferida(p, excepto=None, cerca_de=None):
    """La vivienda a la que va un animal que no tiene otra: la de la misma localidad (la de `cerca_de`, o la tuya de ahora)
    o la primera que tengas."""
    vs = viviendas(p, excepto)
    if not vs:
        return None
    mapa = getattr(cerca_de, "mapa", None) or p.mundo.id
    return next((l for l in vs if l.mapa == mapa), vs[0])


def casa_gato(p):
    """La casa donde vive tu gato, o None si no tienes gato o no tiene casa (lo cuidan en la protectora)."""
    g = p.j.mascotas_mas.gato
    if not g:
        return None
    if "casa" not in g:                                          # partida de antes: se queda donde el juego lo ponía
        l = preferida(p)
        g["casa"] = l.id if l else ""
    return p.lug(g["casa"]) if g.get("casa") else None


def casa_perro(p):
    """La casa donde espera tu perro, si está en casa."""
    j, st = p.j, p.j.mascotas_mas
    if not j.perro or not j.perro_en_casa:
        return None
    if not st.perro_casa:                                        # partida de antes
        l = p.casa_del_perro()
        st.perro_casa = l.id if l else ""
    return p.lug(st.perro_casa) if st.perro_casa else None


def gato_vive_en(p, l):
    c = casa_gato(p)
    return c is not None and l is not None and c.id == l.id and es_vivienda(p, l.id)


def perro_vive_en(p, l):
    c = casa_perro(p)
    return c is not None and l is not None and c.id == l.id


def animales_en(p, lid):
    """Los animales que viven en esa casa: [("gato" o "perro", nombre, sexo)]."""
    j, st = p.j, p.j.mascotas_mas
    hay = []
    g = casa_gato(p)
    if g is not None and g.id == lid:
        hay.append(("gato", st.gato.get("nombre", ""), st.gato.get("sexo", "h")))
    c = casa_perro(p)
    if c is not None and c.id == lid:
        hay.append(("perro", j.perro, st.perro_sexo or "h"))
    return hay


def nombres_y(nombres):
    nombres = [n for n in nombres if n]
    if len(nombres) <= 1:
        return "".join(nombres)
    return tr("{a} y {b}").format(a=", ".join(nombres[:-1]), b=nombres[-1])


# ====================================================================== mudarse
def mudar(p, que, l):
    """Lleva a ese animal («gato» o «perro») a la casa `l`."""
    st = p.j.mascotas_mas
    if que == "gato" and st.gato:
        st.gato["casa"] = l.id
    elif que == "perro":
        st.perro_casa = l.id


def mudar_todos(p, desde, a):
    """Los animales que viven en `desde` se mudan a `a`. Devuelve sus nombres."""
    nombres = []
    for que, nombre, _ in animales_en(p, desde.id):
        mudar(p, que, a)
        nombres.append(nombre)
    return nombres


def al_dejar_casa(p, l, otra):
    """La casa `l` va a dejar de ser tuya (venta_casa.vender): sus animales se van a `otra`. Devuelve las frases."""
    destino = otra if otra is not None and otra.id != l.id else preferida(p, excepto=l.id, cerca_de=l)
    if destino is None:
        return []
    return [frase("frases_traslado", animal=n, casa=p.nombre_lugar(destino)) for n in mudar_todos(p, l, destino)]


def antes_de_alquilar(p, l, seguir):
    """Antes de alquilar una casa donde vive un animal: con «preguntar» y varias casas a las que ir, eliges adónde se muda y
    luego sigue el alquiler; si no, sigue sin más y revisar() lo lleva solo a otra y lo dice."""
    app = p.app
    quienes = animales_en(p, l.id)
    destinos = viviendas(p, excepto=l.id)
    if not activo(p) or not quienes or len(destinos) <= 1 or _cfg(p, "animales_traslado", "preguntar") != "preguntar":
        seguir()
        return
    nombres = nombres_y([n for _, n, _ in quienes])

    def a(dest):
        def f():
            app.cerrar(m)
            mudar_todos(p, l, dest)
            p.son("puerta_entrar", cat="interfaz", vol=0.5)
            seguir()
            p.decir(frase("frases_traslado", animal=nombres, casa=p.nombre_lugar(dest)))
        return f
    m = Menu(app, tr("En esta casa vive {n}. ¿Adónde se muda?").format(n=nombres),
             [Opcion(p.nombre_lugar(dest), a(dest), ayuda=tr("Se va a vivir a esa casa tuya, y después se alquila esta.")) for dest in destinos]
             + [Opcion(tr("Cancelar: no alquilar"), lambda: app.cerrar(m))])
    app.abrir(m)


def revisar(p):
    """Si la casa de un animal ya no es tuya o está alquilada, se muda a otra y se dice. Devuelve las frases dichas."""
    j, st = p.j, p.j.mascotas_mas
    textos = []
    g = st.gato
    if g and activo(p):
        antes = casa_gato(p)
        if antes is None or not es_vivienda(p, antes.id):
            nueva = preferida(p, cerca_de=antes)
            if nueva is not None:
                g["casa"] = nueva.id
                textos.append(frase("frases_traslado_solo", g.get("sexo", "h"), animal=g.get("nombre", ""), antes=p.nombre_lugar(antes), casa=p.nombre_lugar(nueva))
                              if antes is not None else frase("frases_traslado", g.get("sexo", "h"), animal=g.get("nombre", ""), casa=p.nombre_lugar(nueva)))
            elif g.get("casa"):
                g["casa"] = ""
                textos.append(frase("frases_sin_casa_gato", g.get("sexo", "h"), animal=g.get("nombre", "")))
    if j.perro and j.perro_en_casa:
        antes = casa_perro(p)
        if antes is None or not es_vivienda(p, antes.id):
            nueva = preferida(p, excepto=antes.id if antes else None, cerca_de=antes)
            sexo = st.perro_sexo or "h"
            if nueva is not None:
                st.perro_casa = nueva.id
                if antes is not None:
                    textos.append(frase("frases_traslado_solo", sexo, animal=j.perro, antes=p.nombre_lugar(antes), casa=p.nombre_lugar(nueva)))
            else:
                st.perro_casa, j.perro_en_casa = "", False             # vuelve contigo: la partida lo pone a tu lado al pisar tierra
                textos.append(frase("frases_sin_casa_perro", sexo, animal=j.perro))
    return textos


# ====================================================================== el vecino que los cuida
def vecino_puede(p):
    return activo(p) and bool(_cfg(p, "vecino_animales", True))


def hay_animales(p):
    j, st = p.j, p.j.mascotas_mas
    return bool(j.perro or st.gato or st.perros)


def contratar_vecino(p):
    st = p.j.mascotas_mas
    nombre = random.choice(AJ.lista("nombres_vecino") or [tr("tu vecina")])
    st.vecino = {"nombre": nombre, "desde": p.dia}
    p.son("dinero", cat="interfaz", vol=0.5)
    return frase("frases_vecino", vecino=nombre[:1].upper() + nombre[1:])


def despedir_vecino(p):
    st = p.j.mascotas_mas
    nombre = (st.vecino or {}).get("nombre", "")
    st.vecino = {}
    return tr("Le das las gracias a {v}: desde hoy ya no cuida de tus animales.").format(v=nombre)


def vecino_cuida(p):
    return vecino_puede(p) and bool(p.j.mascotas_mas.vecino)


def al_dia(p):
    """Cada medianoche: el vecino cobra y da de comer a tus animales (o se va si no le llega el pago)."""
    j, st = p.j, p.j.mascotas_mas
    if not st.vecino:
        return False
    if not vecino_puede(p) or not hay_animales(p):
        return False
    nombre = st.vecino.get("nombre", "")
    precio = AJ.entero("vecino_precio")
    if precio and j.dinero + j.banco < precio:
        st.vecino = {}
        p.decir(frase("frases_vecino_deja", vecino=nombre[:1].upper() + nombre[1:]))
        return False
    pagado = min(j.dinero, precio)
    j.dinero -= pagado
    j.banco -= precio - pagado
    g = st.gato
    if g:
        g["hambre"] = 0
        g["vinculo"] = min(100, int(g.get("vinculo", 0)) + AJ.entero("vecino_vinculo"))
    if j.perro and (j.perro_en_casa or p.jus_preso()):
        j.perro_hambre = 0.0
    if j.perro and st.enfermo and (j.perro_en_casa or p.jus_preso()):
        p.decir(frase("frases_vecino_enfermo", st.perro_sexo or "h", vecino=nombre[:1].upper() + nombre[1:], animal=j.perro))
    return True
