"""Qué lugares se compran y qué les hace falta para estar en venta (issue 178).

La tabla está en los datos (evolucion.json, sección venta_lugares, editable en el editor): por cada tipo de lugar que se
compra, si hace falta un precio mayor que cero, si hace falta lo que da al día (ingresos mayor que cero) y si un precio
cero escrito a propósito quiere decir «no se vende» sin más aviso (el piso de la abuela es tuyo desde el principio).

Un lugar de esos tipos al que le falta lo que necesita no se vende nunca por cero: su menú dice que no está en venta y por
qué, la hipoteca, los plazos y el mercado no lo ofrecen, al servidor se le manda con precio cero (y el servidor no vende
nada a cero), y al cargar los datos queda un aviso con la localidad y el lugar, para que quien hizo el mod lo arregle."""
from .i18n import tr
from . import registro

# {"id": tipo de lugar, "precio": le hace falta precio, "ingresos": le hace falta lo que da al día, "cero_no_se_vende": un 0 escrito es «no se vende»}
REGLAS_SERIE = [{"id": "casa", "precio": True, "ingresos": False, "cero_no_se_vende": True},
                {"id": "negocio", "precio": True, "ingresos": True, "cero_no_se_vende": False},
                {"id": "taller_armas", "precio": True, "ingresos": False, "cero_no_se_vende": False},
                {"id": "exportacion", "precio": True, "ingresos": False, "cero_no_se_vende": False},
                {"id": "contrabando", "precio": True, "ingresos": False, "cero_no_se_vende": False}]
REGLAS = {}
AVISOS_SUELTOS = 3          # hasta estos avisos por localidad se dicen uno a uno; con más, uno que los junta
NOMBRADOS = 5               # y en ese, cuántos lugares se nombran (los demás, en el registro)


def reglas_de(lista):
    """La tabla de los datos, por tipo; sin tabla en los datos, la de serie."""
    filas = [x for x in (lista if isinstance(lista, list) else []) if isinstance(x, dict) and x.get("id")] or REGLAS_SERIE
    return {str(x["id"]): {"precio": bool(x.get("precio", True)), "ingresos": bool(x.get("ingresos", False)),
                           "cero_no_se_vende": bool(x.get("cero_no_se_vende", False))} for x in filas}


def configurar(d):
    REGLAS.clear()
    REGLAS.update(reglas_de(d.get("venta_lugares")))


REGLAS.update(reglas_de(None))


def _tipo(l):
    t = getattr(l, "tipo", None)
    return t if t is not None else (l.get("tipo") if isinstance(l, dict) else None)


def _numero(v):
    """El número de un campo, o None si no lo es (falta, va vacío, es un texto o un sí/no)."""
    if isinstance(v, bool) or v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def entero(l, clave):
    """Un número de un lugar como entero, con 0 si falta o no es un número."""
    n = _numero(l.get(clave))
    return int(n) if n is not None else 0


LLEVADOS = ("tributo", "propio")          # los modos de un local tomado (locales.MODOS): es tuyo aunque no lo compraras


def controlado(p, l):
    """¿Es un local que has tomado, sin comprarlo: lo controlas, sin ser tuyo con papeles?"""
    e = (p.j.locales or {}).get(l.id)
    return isinstance(e, dict) and e.get("modo") in LLEVADOS and l.id not in (p.j.propiedades or ())


def es_tuyo(p, l):
    """¿Es tuyo este lugar: comprado, heredado, tomado a la fuerza, de tu imperio o, en un servidor, a tu nombre?
    Nadie atraca, sabotea ni destroza su propio negocio, aunque antes fuera de un rival."""
    if l is None:
        return False
    j = p.j
    if l.id in (j.propiedades or ()):
        return True
    if controlado(p, l):
        return True
    if p.en_servidor:
        d = (p.sv.get("props") or {}).get(l.id)          # aún sin la lista del servidor: no hay nada a tu nombre
        if d is not None and d.get("cuenta") == p.sv.get("cuenta"):
            return True
    return p.imp_tuyo(l)


def se_compra(l, reglas=None):
    """Si es de los tipos de lugar que se compran."""
    return _tipo(l) in (REGLAS if reglas is None else reglas)


def _falta(l, reglas):
    """(por qué no se vende, si hay que avisar), o ("", False) si se vende o no es de los que se compran."""
    r = reglas.get(_tipo(l))
    if r is None:
        return "", False
    if r["precio"]:
        n = _numero(l.get("precio"))
        if n is None or n <= 0:
            cero_a_proposito = r["cero_no_se_vende"] and n == 0
            return tr("No tiene precio de venta."), not cero_a_proposito
    if r["ingresos"]:
        n = _numero(l.get("ingresos"))
        if n is None or n <= 0:
            return tr("No dice cuánto da al día, así que no daría nada."), True
    return "", False


def motivo(l, reglas=None):
    """Por qué este lugar no está en venta, en una frase; "" si se vende (o no es de los que se compran)."""
    return _falta(l, REGLAS if reglas is None else reglas)[0]


def se_vende(l, reglas=None):
    """Si es de los que se compran y tiene lo que le hace falta para venderse."""
    return se_compra(l, reglas) and not motivo(l, reglas)


def precio_valido(l):
    """El precio del lugar; 0 si es de los que se compran y no está en venta. Las estaciones y los helipuertos guardan en
    «precio» el billete: ese se deja como está."""
    return 0 if motivo(l) else entero(l, "precio")


def no_en_venta_txt(l):
    """Lo que dice su menú: que no está en venta, y por qué."""
    t = _tipo(l)
    cabeza = (tr("Esta vivienda no está en venta.") if t in ("casa", "casa_pareja") else
              tr("Este negocio no está en venta.") if t == "negocio" else tr("Este local no está en venta."))
    return cabeza + " " + motivo(l)


def problemas(lugares, reglas):
    """[(id del lugar, tipo, motivo)] de los que hay que avisar: les falta lo que necesitan para venderse."""
    out = []
    for l in lugares:
        if isinstance(l, dict):
            txt, avisar = _falta(l, reglas)
            if avisar:
                out.append((str(l.get("id", "?")), str(_tipo(l)), txt))
    return out


def frases(mapa, malos):
    """Los avisos de una localidad: uno por lugar si son pocos; si son muchos, uno que los junta."""
    if len(malos) <= AVISOS_SUELTOS:
        return [tr("Localidad {mapa}, lugar {lugar}, de tipo {tipo}: {motivo} No se vende: ponle un precio mayor que cero, "
                   "y en un negocio también lo que da al día.").format(mapa=mapa, lugar=lid, tipo=t, motivo=txt) for lid, t, txt in malos]
    nombrados = ", ".join(lid for lid, _t, _x in malos[:NOMBRADOS])
    if len(malos) <= NOMBRADOS:
        return [tr("Localidad {mapa}: {n} lugares de compra no se venden porque les falta el precio o lo que dan al día: {lista}.").format(
            mapa=mapa, n=len(malos), lista=nombrados)]
    return [tr("Localidad {mapa}: {n} lugares de compra no se venden porque les falta el precio o lo que dan al día: {lista} y {resto} más. "
               "La lista entera está en el registro.").format(mapa=mapa, n=len(malos), lista=nombrados, resto=len(malos) - NOMBRADOS)]


def revisar(d):
    """Al cargar los datos: avisa en los errores de los mods de cada lugar de compra al que le falta el precio o lo que da."""
    reglas = reglas_de(d.get("venta_lugares"))
    for m in d.get("mapas", []):
        if not isinstance(m, dict):
            continue
        malos = problemas(m.get("lugares") or [], reglas)
        for lid, t, txt in malos:
            registro.aviso("mods", "Lugar de compra que no se vende", mapa=m.get("id", "?"), lugar=lid, tipo=t, motivo=txt)
        if malos:
            d.setdefault("errores_mods", []).extend(frases(str(m.get("id", "?")), malos))
