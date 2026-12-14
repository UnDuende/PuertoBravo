"""Dónde caes al agua al tirarte desde el borde de una localidad, y por dónde sales luego nadando.

Al tirarte (o caerte) al agua desde un muelle o una playa apareces en el mar, nadando, junto a la salida al mar de la
localidad donde estás. Cuál, por este orden:

1. el punto del mar que diga la propia localidad en «salida_agua» (en el editor, Localidades, «Dónde caes al tirarte al
   agua»): un lugar de un mapa de mar;
2. si no, el embarcadero de la localidad más cercano a ti cuyo punto del mar devuelve a esta localidad;
3. si no, un muelle de cualquier mar que lleve a esta localidad, el que desembarca más cerca de ti;
4. si no, el embarcadero más cercano, vaya adonde vaya su punto del mar. Eso son unos datos a medias (un embarcadero de
   un mod que lleva al muelle de otra localidad), y se avisa al cargar los mods (revisar).

Al llegar nadando a ese muelle sales a tierra por donde él diga (Partida.nadar), así que lo normal es volver a tu
localidad. Sin embarcadero ni muelle hacia el mar, la localidad no tiene salida al mar y no se cae al agua.
"""
import math

from .i18n import tr


def _es_mar(p, mid):
    m = (getattr(p, "mapas", None) or {}).get(mid)
    return m is not None and getattr(m, "tipo", "") == "mar"


def salida(p):
    """(lugar de tierra o None, lugar del mar junto al que caes) para la localidad donde estás, o None si no da al mar."""
    m = p.mundo
    x, y = p.pos()
    propio = getattr(m, "salida_agua", None)
    if propio:
        dest = p.lug(propio)
        if dest is not None and _es_mar(p, dest.mapa):
            return None, dest
    cand = []
    for l in m.lugares_todos.values():
        if not _es_mar(p, l.get("a_mapa")):
            continue
        dest = p.lug(l.get("a_lugar"))
        if dest is None or not _es_mar(p, dest.mapa):
            continue
        cand.append((dest.get("a_mapa") == m.id, math.hypot(l.x - x, l.y - y), l, dest))
    vuelven = [c for c in cand if c[0]]
    if vuelven:
        c = min(vuelven, key=lambda c: c[1])
        return c[2], c[3]
    muelles = []
    for mar in p.mapas.values():
        if getattr(mar, "tipo", "") != "mar":
            continue
        for l in mar.lugares_todos.values():
            if l.get("a_mapa") != m.id:
                continue
            tierra = p.lug(l.get("a_lugar"))
            d = math.hypot(tierra.x - x, tierra.y - y) if tierra is not None and tierra.mapa == m.id else 1e9
            muelles.append((d, l))
    if muelles:
        return None, min(muelles, key=lambda c: c[0])[1]
    if cand:
        c = min(cand, key=lambda c: c[1])
        return c[2], c[3]
    return None


def revisar(d):
    """Lo que no cuadra de las salidas al mar de las localidades: frases para el informe de los mods."""
    mapas = [m for m in d.get("mapas") or [] if isinstance(m, dict) and m.get("id")]
    mares = {m["id"]: {l.get("id"): l for l in m.get("lugares") or [] if isinstance(l, dict)} for m in mapas if m.get("tipo") == "mar"}
    avisos = []
    for m in mapas:
        if m.get("tipo") == "mar":
            continue
        nombre = m.get("nombre") or m["id"]
        propio = str(m.get("salida_agua") or "").strip()
        if propio:
            if not any(propio in lugares for lugares in mares.values()):
                avisos.append(tr("Localidad {mapa}: «Dónde caes al tirarte al agua» dice {lugar}, que no es un lugar de ningún mar. "
                                 "Se usa su embarcadero.").format(mapa=nombre, lugar=propio))
            continue
        vuelve = any(l.get("a_mapa") == m["id"] for lugares in mares.values() for l in lugares.values())
        if vuelve:
            continue
        for l in m.get("lugares") or []:
            if not isinstance(l, dict) or l.get("a_mapa") not in mares:
                continue
            punto = mares[l["a_mapa"]].get(l.get("a_lugar"))
            if punto is None or not punto.get("a_mapa"):
                continue
            otra = next((x.get("nombre") or x["id"] for x in mapas if x["id"] == punto.get("a_mapa")), punto.get("a_mapa"))
            avisos.append(tr("Localidad {mapa}: su embarcadero {lugar} lleva a {punto}, en el mar, que es la entrada de {otra}. Quien se tire al agua "
                             "o salga en barco desde aquí aparecerá allí, y al volver nadando saldrá en {otra}. Pon en el mar un muelle que lleve a "
                             "{mapa}, o elígelo en «Dónde caes al tirarte al agua».").format(
                mapa=nombre, lugar=l.get("nombre") or l.get("id"), punto=punto.get("nombre") or punto.get("id"), otra=otra))
            break
    return avisos
