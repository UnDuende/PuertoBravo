"""Los grupos de la lista de lugares (la L, y Lugares y GPS en el móvil): cuáles hay, en qué orden y qué lugares lleva cada
uno (issues 188 y 189).

Están en los datos, en la sección «categorias_lugar» (vida.json, o un mod), una entrada por grupo:

    {"id": "viajes", "nombre": "Viajes: ...", "orden": 120, "tipos": ["salida", "estacion", "tren"]}

- «nombre»: lo que se oye en la lista. «ayuda»: lo que dice F1 sobre el grupo (sin ella, la ayuda general).
- «orden»: dónde va; los de menos, antes. A igualdad, el orden en que vienen.
- «tipos»: los tipos de lugar que lleva. Un lugar entra si su tipo, el tipo que declara un mod (tipo_mod, de
  tipos_lugar.py) o su servicio (biblioteca, universidad, estadio) está en la lista. Un tipo puede ir en varios grupos.
- «filtro»: los grupos que no son de tipos: «todos», «propio» (tus casas y negocios, los locales que controlas y la casa de tu pareja), «nuevo»
  (sin visitar), «venta» (casas y negocios que no son tuyos) y «otros» (los lugares que no entran en ningún grupo de
  tipos, para que ninguno se quede solo en Todos los lugares). Con filtro y tipos, tienen que cumplirse los dos.
- «ocultar_vacia»: el grupo no sale si no tiene ningún lugar (el de Otros lugares). Sin ella, sale siempre, como todos.
- «oculta»: el grupo no sale (para quitar uno del juego en una localidad o una época).
- «mapas», «epocas» y «perfil»: como en cualquier entrada con ámbito (ambito.py). Se miran la localidad cuya lista se abre:
  la tuya, o la que eliges en Otras localidades. Así un mod de 1929 quita los aviones de su lista o añade los suyos.

Un lugar puede decir su grupo («categoria» en el lugar) y un tipo de un mod también («categoria» en tipos_lugar): entonces
va en ese grupo de tipos y en ningún otro (los de filtro, como Sin visitar, siguen valiendo).
"""
from . import ambito, tipos_lugar, venta_lugares
from .i18n import tr

SECCION = "categorias_lugar"
FILTROS = ("todos", "propio", "nuevo", "venta", "otros")


def _textos(v):
    if isinstance(v, str):
        v = [v]
    return frozenset(str(x).strip() for x in v if str(x).strip()) if isinstance(v, (list, tuple)) else frozenset()


def _orden(e):
    try:
        return float(e.get("orden") or 0)
    except (TypeError, ValueError):
        return 0.0


def filtro(c):
    return str(c.get("filtro") or "").strip()


def tipos(c):
    return _textos(c.get("tipos"))


def para(datos, mapa=None):
    """Los grupos de la lista de lugares de esa localidad (un Mundo, o None para los de todas), en su orden."""
    lista = ambito.completa(datos, SECCION) or []
    if mapa is not None:
        lista = ambito.resolver(lista, getattr(mapa, "id", None), getattr(mapa, "epoca", None), getattr(mapa, "perfil", None))
    elif isinstance(lista, list) and any(ambito.tiene(x) for x in lista if isinstance(x, dict)):
        lista = ambito.resolver(lista)
    cats = [e for e in lista or [] if isinstance(e, dict) and str(e.get("id") or "").strip() and not e.get("oculta")]
    cats = [e for _, e in sorted(enumerate(cats), key=lambda ne: (_orden(ne[1]), ne[0]))]
    return cats or [{"id": "todos", "nombre": tr("Todos los lugares"), "filtro": "todos"}]      # unos datos sin la sección


def propia(l, cats):
    """El grupo que dice el propio lugar o el tipo de su mod, si es uno de tipos de esta lista; o None."""
    de_tipos = {str(c["id"]) for c in cats if not filtro(c)}
    for x in (l.get("categoria") if hasattr(l, "get") else None, getattr(l, "categoria_mod", None)):
        if x and str(x) in de_tipos:
            return str(x)
    return None


def coincide(l, ts):
    return bool(ts) and (l.tipo in ts or getattr(l, "tipo_mod", None) in ts or tipos_lugar.servicio(l) in ts)


def clasificado(l, cats):
    """¿Entra el lugar en algún grupo de tipos?"""
    return propia(l, cats) is not None or any(coincide(l, tipos(c)) for c in cats if not filtro(c))


def _pasa(p, f, l, cats):
    j = p.j
    if f == "propio":
        # lo comprado, lo que controlas sin ser tuyo, lo de tu imperio y la casa de tu pareja que conoces (mudanza.py)
        return venta_lugares.es_tuyo(p, l) or l.tipo == "casa_pareja"
    if f == "nuevo":
        return l.id not in j.visitados
    if f == "venta":
        return l.tipo in ("casa", "negocio") and l.id not in j.propiedades      # lo tuyo ya no está en venta
    if f == "otros":
        return not clasificado(l, cats)
    return f == "todos"


def en(p, c, l, cats):
    """¿Va el lugar l en el grupo c (de la lista cats)?"""
    f = filtro(c)
    if f:
        if not _pasa(p, f, l, cats):
            return False
        if f == "otros" or not tipos(c):
            return True
    prop = propia(l, cats)
    if prop is not None and not f:
        return str(c["id"]) == prop
    return coincide(l, tipos(c))


def lugares(p, c, lista, cats):
    return [l for l in lista if en(p, c, l, cats)]


def revisar(datos):
    """Lo que no funcionaría de los grupos de la lista de lugares: frases para el informe de los mods."""
    avisos = []
    entradas = [e for e in (datos or {}).get(SECCION) or [] if isinstance(e, dict)]
    ids = {str(e.get("id")).strip() for e in entradas if str(e.get("id") or "").strip()}
    for e in entradas:
        if not str(e.get("id") or "").strip():
            avisos.append(tr("Grupos de la lista de lugares: hay una entrada sin identificador, y no sale en la lista."))
            continue
        f = filtro(e)
        if f and f not in FILTROS:
            avisos.append(tr("Grupos de la lista de lugares, «{id}»: el filtro «{filtro}» no existe; los que hay son todos, propio, nuevo, venta y otros.").format(
                id=e["id"], filtro=f))
        if not f and not tipos(e):
            avisos.append(tr("Grupos de la lista de lugares, «{id}»: no tiene tipos ni filtro, así que solo llevará los lugares que lo digan en su campo Grupo en la lista de lugares.").format(
                id=e["id"]))
    for e in tipos_lugar.entradas(datos):
        x = str(e.get("categoria") or "").strip()
        if x and x not in ids:
            avisos.append(tr("Tipos de lugar, «{tipo}»: el grupo «{grupo}» no está en los grupos de la lista de lugares; sus lugares van en el de su menú.").format(
                tipo=e["tipo"], grupo=x))
    for c in (datos or {}).get("mapas") or []:
        for l in (c.get("lugares") or []) if isinstance(c, dict) else []:
            x = str(l.get("categoria") or "").strip() if isinstance(l, dict) else ""
            if x and x not in ids:
                avisos.append(tr("El lugar «{lugar}» dice que va en el grupo «{grupo}», que no está en los grupos de la lista de lugares: va en el de su tipo.").format(
                    lugar=l.get("nombre") or l.get("id"), grupo=x))
    return avisos
