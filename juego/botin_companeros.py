"""Tus acompañantes recogen lo que haya en el suelo (1.8.8, foro).

- Con la orden «Recoged lo que se caiga por el suelo» (Mayúsculas J, a pie), tu banda, tus guardaespaldas y tu pareja o
  quien te acompañe de la vida social recogen el dinero, la munición, las armas y los objetos de valor que queden cerca
  de ti, sin que tengas que ir tú de un cuerpo a otro. Siguen la misma regla que tú: la munición solo la cogen si ya
  llevas esa arma, el arma entera solo si no la tenías, y en un servidor en línea no aparecen armas ni objetos de valor
  caídos.
- En el menú de tu mascota (por ejemplo, el perro, Mayúsculas Y) está la orden «Tráeme lo que haya por el suelo»: hace
  lo mismo a tu alrededor, siempre que pueda y no esté asustada, enferma o sin fuerzas. Vale para cualquier mascota que
  te acompañe, no solo para el perro: se reconoce por su tipo («perro», «gato», «mascota…», «animal…») o por llevar
  marcado `es_mascota = True`.
"""
import math

from .i18n import tr


def es_botin(o):
    """Lo que se recoge del suelo de un caído: dinero, munición, un arma o un objeto de valor."""
    return (getattr(o, "tipo", "") in ("dinero", "municion", "arma", "valor") and not getattr(o, "recogido", False)
            and getattr(o, "tag", None) in (None, "botin"))


def puede_guardar(p, o):
    """¿Te sirve y tienes sitio para guardarlo? Lo mismo que al recogerlo tú, para no mandar a nadie a por algo inútil."""
    if o.tipo == "dinero":
        return True
    if o.tipo == "valor":
        from . import mochila
        cosa = mochila.CATALOGO.get(getattr(o, "item", ""))
        return bool(cosa and cosa["peso"] <= p.moc_libre())
    a = p.armas_d.get(getattr(o, "arma", ""))
    if not a:
        return False
    n = int(getattr(o, "valor", 0) or 0)
    if o.tipo == "arma":
        return a["id"] not in p.j.armas or n > 0
    return a["id"] in p.j.armas and n > 0


def es_mascota(actor):
    """¿Es una mascota que te acompaña? No se limita al perro: vale cualquier tipo de mascota o animal."""
    if actor is None or isinstance(actor, dict):
        return False
    if getattr(actor, "es_mascota", False) or getattr(actor, "mascota", False):
        return True
    t = str(getattr(actor, "tipo", "") or "").lower()
    return t in ("perro", "gato", "mascota", "animal") or t.startswith(("mascota_", "animal_", "pet_"))


def _tipo(actor):
    if isinstance(actor, dict):
        return "acompanante"
    return str(getattr(actor, "tipo", "") or "")


def _categoria(actor):
    t = _tipo(actor)
    if t == "acompanante":
        return "acompanante"
    if t == "aliado":
        return "aliado"
    return "mascota" if es_mascota(actor) else ""


def _pos(actor):
    if isinstance(actor, dict):
        return actor["x"], actor["y"]
    return actor.x, actor.y


def _nombre(actor):
    if isinstance(actor, dict):
        return actor.get("nombre") or tr("Tu acompañante")
    return getattr(actor, "nombre", "") or (tr("Tu mascota") if es_mascota(actor) else tr("Uno de los tuyos"))


def _disponible(p, actor):
    """¿Está ahora mismo contigo, a pie y en condiciones de ir a por algo?"""
    if actor is None or p.j.veh is not None:
        return False
    if isinstance(actor, dict):
        return actor is getattr(p, "acompanante", None)
    if getattr(actor, "muerto", False) or getattr(actor, "atrop_suelo", 0.0) > 0:
        return False
    if getattr(actor, "tipo", "") == "aliado":
        return getattr(actor, "puesto", None) is None and getattr(actor, "espera", None) is None
    if es_mascota(actor):
        perro = p.perro() if hasattr(p, "perro") else None
        if perro is actor:
            if p.perro_asustado() or getattr(p.sis.mascotas, "enfermo", lambda: False)() or p.j.perro_hambre >= 100:
                return False
            if getattr(getattr(p.j, "mascotas_mas", None), "espera", None) is not None:
                return False
        return True
    return False


def _posibles(p):
    out = []
    for q in p.personas:
        if (_tipo(q) == "aliado" or es_mascota(q)) and _disponible(p, q):
            out.append(q)
    a = getattr(p, "acompanante", None)
    if a is not None and _disponible(p, a):
        out.append(a)
    return out


def _le_toca(p, a, o):
    """Entre varios de la misma clase, el que esté más cerca se ocupa de cada objeto: así no se amontonan todos."""
    ax, ay = _pos(a)
    da = math.hypot(ax - o.x, ay - o.y)
    cat = _categoria(a)
    for otro in _posibles(p):
        if otro is a or _categoria(otro) != cat:
            continue
        bx, by = _pos(otro)
        db = math.hypot(bx - o.x, by - o.y)
        if db < da - 0.05 or (abs(db - da) <= 0.05 and id(otro) < id(a)):
            return False
    return True


def _a_la_vista(p, ax, ay, bx, by):
    """¿Hay camino recto y despejado hasta el objeto? Así nadie se queda empujando una pared por un botín al otro lado."""
    d = math.hypot(bx - ax, by - ay)
    pasos = max(1, int(d / 0.8))
    for i in range(1, pasos):
        t = i / pasos
        if not p.mundo.transitable(ax + (bx - ax) * t, ay + (by - ay) * t):
            return False
    return True


def buscar(p, actor, radio):
    """El objeto que le toca recoger si está a menos de «radio» de él y de ti; el más cercano. None si no hay."""
    ax, ay = _pos(actor)
    x, y = p.pos()
    mejor, mejor_d = None, None
    for o in p.objetos:
        if not es_botin(o) or not puede_guardar(p, o):
            continue
        if math.hypot(o.x - x, o.y - y) > radio:
            continue
        d = math.hypot(o.x - ax, o.y - ay)
        if d > radio or not _le_toca(p, actor, o):
            continue
        if d > 1.2 and not _a_la_vista(p, ax, ay, o.x, o.y):
            continue
        if mejor_d is None or d < mejor_d:
            mejor, mejor_d = o, d
    return mejor


def _texto_cosa(p, o):
    if o.tipo == "dinero":
        return tr("una cartera con {n} euros").format(n=int(o.valor))
    if o.tipo == "valor":
        from . import mochila
        cosa = mochila.CATALOGO.get(o.item, {"nombre": o.nombre})
        return cosa["nombre"]
    a = p.armas_d.get(getattr(o, "arma", ""), {"nombre": o.nombre})
    n = int(getattr(o, "valor", 0) or 0)
    if o.tipo == "arma":
        return a["nombre"] if not n else (tr("{nombre}, con una bala").format(nombre=a["nombre"]) if n == 1 else tr("{nombre}, con {n} balas").format(nombre=a["nombre"], n=n))
    return tr("una bala de {nombre}").format(nombre=a["nombre"]) if n == 1 else tr("{n} balas de {nombre}").format(n=n, nombre=a["nombre"])


def recoger_objeto(p, actor, o):
    """El acompañante coge el objeto y se lo da al protagonista. Devuelve True si lo ha recogido."""
    if o not in p.objetos or not puede_guardar(p, o):
        return False
    cosa = _texto_cosa(p, o)
    if o.tipo == "dinero":
        p.dar_dinero(int(o.valor), None)
    elif o.tipo == "valor":
        if not p.moc_meter(o.item, bool(getattr(o, "robado", False)), callar=True):
            return False
    elif o.tipo in ("arma", "municion"):
        j = p.j
        a = p.armas_d.get(getattr(o, "arma", ""))
        if not a:
            return False
        n = int(getattr(o, "valor", 0) or 0)
        if a["id"] not in j.armas:
            if o.tipo != "arma":
                return False
            cap = int(a.get("cargador", 0) or 0)
            j.armas[a["id"]] = {"cargador": min(cap, n), "reserva": max(0, n - cap)}
        else:
            if n <= 0:
                return False
            j.armas[a["id"]]["reserva"] += n
    if o in p.objetos:
        p.objetos.remove(o)
    o.recogido = True
    p.son("recoger", cat="interfaz", vol=0.5)
    from . import foro_183c
    if es_mascota(actor):
        p.decir(foro_183c.AJ.frase("frases_mascota_botin_coge", nombre=_nombre(actor), cosa=cosa))
    else:
        p.decir(foro_183c.AJ.frase("frases_botin_coge", n=_nombre(actor), cosa=cosa))
    return True


def paso_aliado(p, a, dt):
    """Un paso de un aliado que va a por el botín en el suelo. Devuelve True si está ocupado con eso (no te sigue)."""
    if not getattr(p, "orden_recoge_botin", False) or not _disponible(p, a):
        return False
    from . import foro_183c
    o = buscar(p, a, foro_183c.AJ("botin_radio"))
    if o is None:
        return False
    d = math.hypot(o.x - a.x, o.y - a.y)
    if d <= foro_183c.AJ("botin_recoger"):
        return recoger_objeto(p, a, o)
    p._andar_hacia(a, o.x, o.y, 4.8 if d > 8 else 2.8, dt)
    return True


def _mover_acompanante(p, a, tx, ty, vel, dt):
    """Mueve a tu acompañante (que es un diccionario, no una Persona) hacia el objeto, sin atravesar paredes."""
    ax, ay = a["x"], a["y"]
    d = math.hypot(tx - ax, ty - ay)
    if d <= 1e-6:
        return False
    paso = min(d, vel * dt)
    nx, ny = ax + (tx - ax) / d * paso, ay + (ty - ay) / d * paso
    if p.mundo.transitable(nx, ny):
        a["x"], a["y"] = nx, ny
    elif p.mundo.transitable(nx, ay):
        a["x"] = nx
    elif p.mundo.transitable(ax, ny):
        a["y"] = ny
    else:
        return False
    return True


def paso_acompanante(p, dt):
    """Un paso de tu pareja o acompañante yendo a por el botín. Devuelve True si está ocupado con eso."""
    a = getattr(p, "acompanante", None)
    if not a or not getattr(p, "orden_recoge_botin", False) or not _disponible(p, a):
        return False
    from . import foro_183c
    o = buscar(p, a, foro_183c.AJ("botin_radio"))
    if o is None:
        return False
    d = math.hypot(o.x - a["x"], o.y - a["y"])
    if d <= foro_183c.AJ("botin_recoger"):
        return recoger_objeto(p, a, o)
    if not _mover_acompanante(p, a, o.x, o.y, 6.5 if d > 12 else 4.0, dt):
        return False
    a["t_paso"] = a.get("t_paso", 0.0) - dt
    if a["t_paso"] <= 0:
        if "andar" not in a:
            a["andar"] = sum(map(ord, str(a.get("pid", "")))) % 9
        andar = a["andar"]
        a["t_paso"] = (.31 if d > 12 else .42) + .008 * andar
        p.son("paso_npc", xy=(a["x"], a["y"]), ref=4, maxd=40, vol=0.8, tono=.94 + .015 * andar)
    return True


def paso_mascota(p, actor, dt):
    """Un paso de cualquier mascota que va a por lo del suelo. Devuelve True si está ocupado con eso (no te sigue)."""
    if not getattr(p, "orden_mascotas_botin", False) or not es_mascota(actor) or not _disponible(p, actor):
        return False
    from . import foro_183c
    o = buscar(p, actor, foro_183c.AJ("mascotas_botin_radio"))
    if o is None:
        return False
    dist = math.hypot(o.x - actor.x, o.y - actor.y)
    if dist <= foro_183c.AJ("mascotas_botin_recoger"):
        return recoger_objeto(p, actor, o)
    p._andar_hacia(actor, o.x, o.y, 5.4 if dist > 8 else 3.2, dt)
    return True


def alternar_tuyos(p, activo=None):
    """La orden a tu banda, tus guardaespaldas y tu pareja o acompañante: recoger el botín o dejar de hacerlo."""
    nuevo = (not getattr(p, "orden_recoge_botin", False)) if activo is None else bool(activo)
    p.orden_recoge_botin = nuevo
    from . import foro_183c
    lista = foro_183c.aliados_contigo(p)
    if lista:
        nombre = _nombre(lista[0])
    elif getattr(p, "acompanante", None):
        nombre = _nombre(p.acompanante)
    else:
        nombre = tr("Los tuyos")
    p.son("orden_acompanantes", cat="interfaz", vol=0.7)
    singular = not lista and bool(getattr(p, "acompanante", None))
    clave = ("frases_botin_si" if nuevo else "frases_botin_no") + ("_uno" if singular else "")
    p.decir(foro_183c.AJ.frase(clave, n=nombre), True)
    return nuevo


def alternar_mascotas(p, activo=None):
    """La orden a tus mascotas: traer lo que haya en el suelo o dejar de hacerlo. Devuelve el estado nuevo."""
    nuevo = (not getattr(p, "orden_mascotas_botin", False)) if activo is None else bool(activo)
    p.orden_mascotas_botin = nuevo
    from . import foro_183c
    mascota = next((q for q in p.personas if es_mascota(q) and not getattr(q, "muerto", False)), None)
    if mascota is not None:
        nombre = _nombre(mascota)
    else:
        nombre = getattr(p.j, "perro", None) or tr("Tu mascota")
    p.decir(foro_183c.AJ.frase("frases_mascota_botin_si" if nuevo else "frases_mascota_botin_no", nombre=nombre), True)
    return nuevo