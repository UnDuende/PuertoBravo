"""Dónde empieza cada personaje y qué historia trae.

Un personaje de la lista puede declarar en sus datos:

    "historia": "sh",
    "inicio": {"mapa": "sh_1927", "lugar": "sh_people_square", "mision": "sh01",
               "intro": "..."}

`historia` agrupa las misiones de una misma línea argumental. Las misiones sin
`historia` son de todos: tutoriales y encargos sueltos. `inicio` solo se usa al
empezar una partida nueva; una partida guardada conserva su mapa y su sitio.

El personaje propio (`propio`) pertenece a la historia de serie si no dice otra
cosa. Un personaje sin `historia` sigue viendo todas las misiones, como antes.

Si `intro` trae texto, es la narración con la que se abre una partida nueva con
ese personaje, en lugar de la introducción de serie de Puerto Bravo: un párrafo
por línea, que cuenta el narrador. Vacío, suena la introducción de serie.
"""
PROPIO = "propio"


def _id(ident):
    if isinstance(ident, dict):
        return str(ident.get("id") or "")
    return str(ident or "")


def _personaje(p, ident=None):
    if ident is None:
        ident = getattr(getattr(p, "j", None), "personaje", "")
    ident = _id(ident)
    return next((x for x in p.datos.get("personajes", []) if x.get("id") == ident), {})


def _mision(p, ident):
    return next((m for m in p.datos.get("misiones", []) if m.get("id") == ident), None)


def historia(p, ident=None):
    """La línea argumental del personaje, o "" si no tiene una propia."""
    pj = _personaje(p, ident)
    propia = str(pj.get("historia", "") or "")
    if propia:
        return propia
    ini = pj.get("inicio")
    if isinstance(ini, dict):
        m = _mision(p, str(ini.get("mision", "") or ""))
        if m is not None:
            return str(m.get("historia", "") or "")
    return "base" if pj.get("id") == PROPIO else ""


def vale_mision(p, m):
    """¿Esta misión es de la historia del personaje? Las que no declaran historia, sí.

    Un personaje sin `historia` sigue viendo todo, como antes de este mecanismo.
    """
    propia = str((m or {}).get("historia", "") or "")
    linea = historia(p)
    return not propia or not linea or propia == linea


def resolver(p, ident=None):
    """El mapa, el lugar y la misión de inicio, o None si el personaje no trae `inicio`."""
    pj = _personaje(p, ident)
    ini = pj.get("inicio")
    if not isinstance(ini, dict):
        return None
    lugar = p.lugares.get(str(ini.get("lugar", "") or ""))
    if lugar is None:
        return None
    mapa = p.mapas.get(str(ini.get("mapa", "") or "") or lugar.mapa)
    if mapa is None:
        return None
    mision = str(ini.get("mision", "") or "")
    if mision and _mision(p, mision) is None:
        mision = ""
    return {"mapa": mapa, "lugar": lugar, "mision": mision, "intro": str(ini.get("intro", "") or "")}


def apertura(p, ident=None):
    """Los párrafos con los que el narrador abre una partida nueva con este personaje, o [] si suena la introducción de serie.

    Es el `intro` de su `inicio`, un párrafo por cada línea no vacía. Sin `intro` (o sin `inicio`), la partida abre con
    la introducción de serie de Puerto Bravo (ayuda.INTRO).
    """
    ini = resolver(p, ident)
    if not ini:
        return []
    return [t.strip() for t in ini["intro"].splitlines() if t.strip()]


def mundo_inicio(p, ident=None):
    """El mapa con el que empieza el personaje, o None para el de siempre."""
    ini = resolver(p, ident)
    return ini["mapa"] if ini else None


def colocar(p, ident=None):
    """Pone al jugador en su sitio de inicio y marca su primera misión.

    Sin `inicio`, se queda como siempre: a la puerta del bar donde empieza la
    historia de serie. `aplicar_personaje` va aquí para que el nombre y las
    ventajas estén puestos antes de calcular el sitio.
    """
    p.aplicar_personaje(ident)
    ini = resolver(p, ident)
    if ini:
        p.j.x, p.j.y = ini["lugar"].x, ini["lugar"].y
        p.mision_marcada = ini["mision"] or None
        return
    casa = p.mundo.lugares.get("bar_gaviota")
    if casa is not None:
        p.j.x, p.j.y = casa.x - 25, casa.y
