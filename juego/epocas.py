"""Las épocas (1.8.4, foro): el presente y las localidades de otro tiempo, como New Calder en 1929, cada uno con lo suyo.

Una localidad de otro tiempo lleva su año en los datos («epoca» en el mapa; sin él, es de hoy). Aquí está lo que lo
respeta:

- Lo que pasa en segundo plano no mezcla las épocas: los tuyos detenidos van a una comisaría de hoy, las bandas de 1929
  solo pelean por los barrios de 1929 (y las de hoy por los de hoy), y tu casa, tu familia y tu pareja son del presente.
  Las funciones de abajo (mapas_de, del_presente, de_aqui...) son las que usan esos sistemas para elegir sitio.
- Lo que llevas encima según la época (opción «epoca_equipo»): con «todo», como siempre, te lo llevas todo; con «armas»,
  al cruzar a otra época las armas que no son de allí se quedan guardadas en el baúl y te las devuelven al volver; con
  «epoca», además, lo moderno de la mochila se queda en el baúl al ir al pasado (lo antiguo sí viene al presente: es una
  antigüedad) y tu mecánico no te lleva un vehículo de una época a otra. Al cruzar, la voz dice qué se queda y qué te llevas.
- La época de cada arma, vehículo y objeto de valor está en los datos («epoca»: un año, o «siempre»). Sin marca, un arma
  cuerpo a cuerpo vale para cualquier época y todo lo demás es de hoy. Las tiendas solo venden lo de su época.
- La gente reacciona, si quieres (opción «epoca_reacciones»), cuando llevas en la mano o conduces algo que en esa época
  no existe: en 1929, un arma de hoy; en el presente, una antigualla de 1929.
- Coleccionismo (opción «epoca_coleccion»): en el presente, la casa de empeños paga más por las piezas de otra época.
- La guía de llegada (opción «epoca_guia»): al llegar a una localidad de otra época, el diario dice qué se puede hacer
  allí (el texto, «guia_llegada», viene en el mapa).
- El baúl de la herencia (opción «epoca_baul_casa», 1.8.4, foro): en la notaría se mira dentro (los recuerdos de la
  herencia y lo guardado, que se saca si se puede tener aquí) y se lleva a una de tus casas; en casa se abre igual, el
  diario se lee allí y al cerrarlo vuelves allí, y se devuelve a la notaría. Los ladrones de casa (capo.py) pueden
  llevarse algo de lo guardado, nunca los recuerdos. Sin esa casa, o sin la opción, vuelve solo a la notaría.
- Las misiones de cada época (opción «epoca_misiones»): la lista del móvil y el diario muestran solo las de la época
  en la que estás; la de una misión es la del sitio donde empieza.
- El presente en pausa (opción «epoca_presente», 1.8.5, foro 965): mientras estás en otra época, lo de hoy ni corre ni
  te avisa; está en presente_pausa.py, que se entera de cada cruce por el evento «epoca_cambia».

Los números y las frases están en los datos (foro_183.json, sección epocas) y en el editor de mods.
"""
from . import ambito, contenido, vehiculos_electricos
from .i18n import tr
import random

from .ajustes import Ajustes

SIEMPRE = "siempre"
PRESENTE = "presente"            # la clave del baúl para lo de hoy

AJ = Ajustes("epocas", {
    "reaccion_cada": 80, "reaccion_cada_mucho": 35, "reaccion_pct": 40, "reaccion_pct_mucho": 75, "reaccion_metros": 9,
    "coleccion_pct": 250, "robo_baul_pct": 50, "robo_baul_cosas": 2,
}, {
    "frases_ida_dejas": [tr("Lo que en {epoca} no existe se queda guardado en el baúl: {dejas}."),
                         tr("Antes de abrir el diario dejas en el baúl lo que no es de {epoca}: {dejas}.")],
    "frases_vuelta_dejas": [tr("Lo que era de {antes} se queda entre las páginas del diario, en el baúl: {dejas}. Lo recuperas cuando vuelvas."),
                            tr("Al cerrar el diario, lo de {antes} se queda guardado en el baúl: {dejas}. Te espera para la próxima vez.")],
    "frases_recuperas": [tr("Recuperas del baúl lo que habías dejado: {recuperas}."),
                         tr("Sacas del baúl lo tuyo: {recuperas}.")],
    "frases_llevas": [tr("Te llevas: {llevas}."), tr("Llevas encima: {llevas}.")],
    "frases_llevas_nada": [tr("Te llevas solo los puños y lo puesto.")],
    "frases_aviso_anacronismo": [tr("Llevas encima cosas que en {epoca} no existen: {cosas}. Si las enseñas, la gente lo notará.")],
    "frases_reaccion_pasado": [tr("{n} se queda mirando tu {cosa}: «¿Qué demonios es eso? No he visto nada igual en mi vida»."),
                               tr("Al ver tu {cosa}, {n} da un paso atrás: «Santo cielo, ¿de dónde has sacado ese cacharro?»."),
                               tr("{n} silba bajito: «Vaya invento. Eso no lo venden ni en los almacenes del centro»."),
                               tr("{n} cuchichea con quien va al lado y señala tu {cosa}: «Eso es cosa de los federales, seguro»."),
                               tr("{n} se santigua al ver tu {cosa}: «Eso parece cosa del demonio, o de los ingenieros»."),],
    "frases_reaccion_presente": [tr("{n} se fija en tu {cosa}: «¡Hala! ¿Eso es de verdad? Parece sacado de una película en blanco y negro»."),
                                 tr("{n} se ríe: «¿Y esa antigualla? Mi bisabuelo tenía algo así en una foto»."),
                                 tr("{n} se acerca a mirar tu {cosa}: «Eso vale una fortuna para un coleccionista, ¿lo sabías?»."),
                                 tr("{n} saca el móvil para hacerle una foto a tu {cosa}: «Esto no lo ve uno todos los días»."),],
    "frases_mecanico": [tr("Tu mecánico no puede llevarte {vehiculo} a {epoca}: es de otra época, y allí no se puede llegar con él."),],
    "frases_coleccion": [tr("Pieza de {epoca}: el prestamista llama a un coleccionista y paga más.")],
    "frases_baul_llevar": [tr("En la notaría firmas el recibo y dos mozos suben el baúl a una furgoneta. Ya está en {casa}, con todo lo que tenía dentro.")],
    "frases_baul_devolver": [tr("Llamas a la notaría y vienen a por el baúl. Vuelve a estar allí, con todo lo que tenía dentro.")],
    "frases_baul_sin_casa": [tr("No tienes ninguna casa en el presente donde guardarlo: el baúl se queda en la notaría.")],
    "frases_baul_en_casa": [tr("El baúl de la herencia está en {casa}. El diario se abre allí.")],
    "frases_vuelta_casa": [tr("Cierras el diario. El olor a papel viejo se va, y vuelves a estar en {casa}, con el baúl abierto delante.")],
    "frases_robo_baul": [tr("Del baúl de la herencia se han llevado {cosas}. El diario y los recuerdos de la familia no les han interesado.")],
    "frases_baul_sacas": [tr("Sacas del baúl {cosa}.")],
    "frases_baul_no_sacar": [tr("{cosa} es de {epoca}: aquí no la puedes sacar. Vuelve contigo cuando abras el diario y cruces a su época.")],
    "frases_presente_vuelta": [tr("Cierras el diario. En el presente no ha pasado el tiempo mientras estabas fuera: todo sigue como lo dejaste.")],
}, cero=("reaccion_pct", "reaccion_pct_mucho", "robo_baul_pct", "robo_baul_cosas"))


# ====================================================================== las épocas de los mapas
def _anio(v):
    """Un año de otra época, o None si es la de hoy. «siempre» y 0 no son una época."""
    try:
        n = int(v)
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def epoca_mapa(p, mapa):
    """La época de una localidad (su id o la localidad): el año, o None si es la de hoy."""
    m = p.mapas.get(mapa) if isinstance(mapa, str) else mapa
    return _anio(getattr(m, "epoca", None)) if m is not None else None


def actual(p):
    """La época de la localidad donde estás."""
    return epoca_mapa(p, getattr(p, "mundo", None))


def en_otra(p):
    return actual(p) is not None


def de_lugar(p, l):
    return epoca_mapa(p, getattr(l, "mapa", None)) if l is not None else None


def del_presente(p, l):
    """¿Ese lugar es de hoy? Lo que es de tu vida de ahora (tu casa, tu familia, tu banda) solo usa lugares así."""
    return l is not None and getattr(l, "mapa", None) in p.mapas and de_lugar(p, l) is None


def de_aqui(p, l):
    """¿Ese lugar es de la época en la que estás?"""
    return l is not None and getattr(l, "mapa", None) in p.mapas and de_lugar(p, l) == actual(p)


def mapas_de(p, epoca):
    """Las localidades de una época (None, las de hoy)."""
    return [m for m in p.mapas.values() if epoca_mapa(p, m) == epoca]


def mapa_presente(p):
    """La localidad de hoy de referencia: la tuya si estás en el presente; si no, Puerto Bravo."""
    if actual(p) is None:
        return p.mundo
    return p.mapas.get("puerto_bravo") or next((m for m in p.mapas.values() if epoca_mapa(p, m) is None and m.tipo != "mar"), p.mundo)


def mapa_de_barrio(p, bid, preferido=None):
    """La localidad (Mundo) de un barrio por su id, mirando antes la preferida (la de donde estás); None si no se encuentra."""
    mapas = list((getattr(p, "mapas", None) or {}).values())
    if preferido is not None:
        mapas = [preferido] + [m for m in mapas if m is not preferido]
    return next((m for m in mapas if any(b.get("id") == bid for b in getattr(m, "barrios", []) or [])), None)


def epoca_barrio(p, bid):
    """La época del barrio (por su id): la de su localidad. None si es de hoy o no se encuentra."""
    for m in p.mapas.values():
        for b in getattr(m, "barrios", []) or []:
            if b.get("id") == bid:
                return epoca_mapa(p, m)
    return None


def misma_epoca_barrio(p, bid, epoca):
    """¿El barrio (por su id) es de una localidad de esa época?"""
    return epoca_barrio(p, bid) == epoca


def nombre(epoca):
    """Cómo se dice una época en una frase: «1929», o «el presente»."""
    return tr("el presente") if epoca is None else str(epoca)


# ====================================================================== la época de lo que llevas
def epoca_de(d, clase="arma"):
    """La época de un arma, un vehículo o un objeto de valor: SIEMPRE, un año, o None (de hoy). Sin marca en los datos,
    un arma cuerpo a cuerpo vale para cualquier época y todo lo demás es de hoy."""
    if not isinstance(d, dict):
        return None
    v = d.get("epoca")
    if isinstance(v, str) and v.strip().lower() in (SIEMPRE, "todas", "cualquiera"):
        return SIEMPRE
    if v not in (None, ""):
        n = _anio(v)
        if n is not None:
            return n
        try:
            if int(v) == 0:
                return SIEMPRE
        except (TypeError, ValueError):
            pass
    if clase == "arma" and d.get("tipo") == "cuerpo":
        return SIEMPRE
    return None


def vale_en(d, epoca, clase="arma"):
    """¿Eso existe en esa época?"""
    e = epoca_de(d, clase)
    return e == SIEMPRE or e == epoca


def se_vende_aqui(p, d, clase="arma"):
    """Las tiendas solo venden lo de su época: en 1929 no hay subfusiles compactos, y hoy no se hacen berlinas de 1928.
    En un servidor, tampoco los vehículos que solo son sin conexión (vehiculos_electricos.py)."""
    if clase == "vehiculo" and vehiculos_electricos.fuera_de_linea(p, d.get("id")):
        return False
    return vale_en(d, actual(p), clase)


def _clave(e):
    return PRESENTE if e is None else str(e)


# ====================================================================== las opciones
def modo(p):
    v = p.cfg["epoca_equipo"]
    return v if v in ("todo", "armas", "epoca") else "todo"


def separa_armas(p):
    return modo(p) in ("armas", "epoca") and contenido.permite(p, "epocas")


def separa_objetos(p):
    return modo(p) == "epoca" and contenido.permite(p, "epocas")


def separa_vehiculos(p):
    return modo(p) == "epoca" and contenido.permite(p, "epocas")


# ====================================================================== el baúl
def baul(p):
    j = p.j
    if not isinstance(getattr(j, "baul_epoca", None), dict):
        j.baul_epoca = {}
    b = j.baul_epoca
    for k in ("armas", "objetos", "arma"):
        if not isinstance(b.get(k), dict):
            b[k] = {}
    if not isinstance(b.get("vistas"), list):
        b["vistas"] = []
    return b


def _nombre_arma(p, ident):
    a = p.armas_d.get(ident) or {}
    return a.get("nombre") or ident


def _nombre_objeto(ident):
    from .mochila import CATALOGO
    return (CATALOGO.get(ident) or {}).get("nombre") or ident


def _objeto_d(ident):
    from .mochila import CATALOGO
    return CATALOGO.get(ident) or {}


def _lista(cosas):
    cosas = [c for c in cosas if c]
    if not cosas:
        return ""
    return cosas[0] if len(cosas) == 1 else ", ".join(cosas[:-1]) + tr(" y ") + cosas[-1]


def guardado_txt(p):
    """Lo que hay guardado en el baúl, dicho en una frase. Vacío si no hay nada."""
    b = baul(p)
    partes = []
    for k in sorted(set(b["armas"]) | set(b["objetos"])):
        cosas = [_nombre_arma(p, i) for i in b["armas"].get(k, {})] + [_nombre_objeto(x.get("id")) for x in b["objetos"].get(k, [])]
        if cosas:
            partes.append(tr("de {epoca}: {cosas}").format(epoca=nombre(None if k == PRESENTE else k), cosas=_lista(cosas)))
    return "; ".join(partes)


def cruzar(p, antes, despues):
    """Cruzas de la época `antes` a `despues` (años, o None para hoy): según la opción, lo que no es de allí se queda en
    el baúl y lo de allí que habías dejado vuelve contigo. Devuelve lo que dice la voz."""
    if antes == despues or not contenido.permite(p, "epocas"):
        return ""
    j = p.j
    b = baul(p)
    dejas, recuperas = [], []
    # 1. lo que no es de la época a la que vas, al baúl
    if separa_armas(p):
        for ident in [i for i in list(j.armas) if i != "punos"]:
            a = p.armas_d.get(ident)
            if a is None or vale_en(a, despues, "arma"):
                continue
            k = _clave(epoca_de(a, "arma"))
            b["armas"].setdefault(k, {})[ident] = dict(j.armas.pop(ident))
            if j.arma == ident:
                b["arma"][k] = ident
                j.arma = "punos"
            if getattr(j, "arma_guardada", "") == ident:
                j.arma_guardada = ""
            dejas.append(_nombre_arma(p, ident))
    if separa_objetos(p) and despues is not None:            # lo antiguo puede llegar a hoy; lo moderno no va al pasado
        quedan = []
        for x in list(j.mochila):
            o = _objeto_d(x.get("id"))
            if not o or vale_en(o, despues, "objeto"):
                quedan.append(x)
                continue
            b["objetos"].setdefault(_clave(epoca_de(o, "objeto")), []).append(dict(x))
            dejas.append(_nombre_objeto(x.get("id")))
        j.mochila = quedan
    # 2. lo de la época a la que vas, del baúl a tus manos
    k = _clave(despues)
    for ident, mun in (b["armas"].pop(k, None) or {}).items():
        if ident not in p.armas_d:
            continue
        if ident in j.armas:                                     # la conseguiste otra vez allí: se junta la munición
            j.armas[ident]["reserva"] = int(j.armas[ident].get("reserva", 0)) + int(mun.get("cargador", 0)) + int(mun.get("reserva", 0))
        else:
            j.armas[ident] = mun
        recuperas.append(_nombre_arma(p, ident))
    for x in b["objetos"].pop(k, None) or []:
        j.mochila.append(x)
        recuperas.append(_nombre_objeto(x.get("id")))
    mano = b["arma"].pop(k, None)
    if mano and mano in j.armas and j.arma == "punos":
        j.arma = mano
    # 3. la guía hablada
    textos = []
    if dejas:
        clave = "frases_ida_dejas" if despues is not None else "frases_vuelta_dejas"
        textos.append(AJ.frase(clave, epoca=nombre(despues), antes=nombre(antes), dejas=_lista(dejas)))
    if recuperas:
        textos.append(AJ.frase("frases_recuperas", recuperas=_lista(recuperas)))
    if dejas or recuperas:
        llevas = [_nombre_arma(p, i) for i in j.armas if i != "punos"]
        if j.mochila:
            llevas.append(tr("un objeto en la mochila") if len(j.mochila) == 1 else tr("{n} objetos en la mochila").format(n=len(j.mochila)))
        textos.append(AJ.frase("frases_llevas", llevas=_lista(llevas)) if llevas else AJ.frase("frases_llevas_nada"))
    elif p.cfg["epoca_reacciones"] != "no":
        raras = anacronismos(p, despues)
        if raras:
            textos.append(AJ.frase("frases_aviso_anacronismo", epoca=nombre(despues), cosas=_lista(raras)))
    return " ".join(t for t in textos if t)


def anacronismos(p, epoca):
    """Lo que llevas encima que en esa época no existe: [nombre]."""
    j = p.j
    out = [_nombre_arma(p, i) for i in j.armas if i != "punos" and i in p.armas_d and not vale_en(p.armas_d[i], epoca, "arma")]
    if epoca is not None:                                        # en el pasado se nota lo moderno de la mochila; en el presente, lo antiguo no llama la atención
        out += [_nombre_objeto(x.get("id")) for x in j.mochila if _objeto_d(x.get("id")) and not vale_en(_objeto_d(x.get("id")), epoca, "objeto")]
    return out


def guia_llegada(p, mapa):
    """Lo que el diario cuenta al llegar a una localidad de otra época: qué se puede hacer allí (opción «epoca_guia»)."""
    cual = p.cfg["epoca_guia"]
    texto = str(getattr(mapa, "guia_llegada", "") or "")
    if cual == "no" or not texto or epoca_mapa(p, mapa) is None:
        return ""
    b = baul(p)
    if cual == "primera" and mapa.id in b["vistas"]:
        return ""
    if mapa.id not in b["vistas"]:
        b["vistas"].append(mapa.id)
    from .ajustes import quien_es
    return quien_es(tr(texto))


def vale_aqui(p, x):
    """¿Vale aquí una entrada que dice dónde («mapas», «epocas», «perfil»: ambito.py), como una misión de un mod que solo se
    ofrece en sus localidades? Se mira la localidad donde estás, su época y su perfil. Sin nada de eso, vale en todas."""
    if not ambito.tiene(x):
        return True
    m = getattr(p, "mundo", None)
    return ambito.encaja(x, getattr(m, "id", None), actual(p), getattr(m, "perfil", None))


def situar(p):
    """La partida está en una localidad (al empezar, al cargarla y al cambiar): las bandas de su época y los datos con
    ámbito (ambito.py) que valen allí, con su localidad, su época y su perfil."""
    from . import gente
    m = getattr(p, "mundo", None)
    ambito.situar(getattr(m, "id", None), actual(p), getattr(m, "perfil", None))      # puede reconfigurar los módulos
    gente.EPOCA[0] = actual(p)
    gente.MAPA[0] = getattr(m, "id", None)


def al_cambiar_mapa(p, antes_id):
    """Lo llama la partida después de cambiar de localidad. Si ha cambiado la época, el baúl y la guía hablada."""
    situar(p)
    antes = epoca_mapa(p, antes_id) if antes_id in p.mapas else None
    despues = actual(p)
    if antes == despues:
        return
    textos = [cruzar(p, antes, despues), guia_llegada(p, p.mundo)]
    if getattr(p, "eventos", None) is not None:
        p.eventos.emitir("epoca_cambia", antes=antes, despues=despues, textos=textos)     # el presente en pausa (presente_pausa.py)
    textos = [t for t in textos if t]
    if textos:
        p.son("menu_ok", cat="interfaz", vol=0.5)
        p.decir(" ".join(textos))


# ====================================================================== el vehículo y el mecánico
def motivo_traer(p, modelo, mapa_origen):
    """Por qué tu mecánico no te trae ese vehículo aquí (cadena vacía si puede): con la opción en «epoca», ni un coche
    de hoy a 1929 ni uno de 1929 a hoy."""
    if not separa_vehiculos(p):
        return ""
    aqui = actual(p)
    origen = epoca_mapa(p, mapa_origen) if mapa_origen in p.mapas else aqui
    if origen == aqui and vale_en(modelo or {}, aqui, "vehiculo"):
        return ""
    return AJ.frase("frases_mecanico", vehiculo=(modelo or {}).get("nombre", tr("ese vehículo")), epoca=nombre(aqui))


# ====================================================================== la gente reacciona
def _visible(p):
    """Lo que se ve de otra época: el vehículo que conduces o el arma que llevas en la mano. (nombre, es_vehiculo) o None."""
    j = p.j
    e = actual(p)
    if j.veh is not None and not vale_en(j.veh.modelo, e, "vehiculo"):
        return j.veh.nombre, True
    a = p.armas_d.get(j.arma)
    if a is not None and j.arma != "punos" and not vale_en(a, e, "arma"):
        return a["nombre"].lower(), False
    return None


def actualizar(p, dt):
    """De vez en cuando, alguien de la calle se fija en lo que llevas y no es de su época (opción «epoca_reacciones»)."""
    cual = p.cfg["epoca_reacciones"]
    if cual == "no" or not contenido.permite(p, "epocas"):
        return
    mucho = cual == "a_menudo"
    t = getattr(p, "_ep_t", None)
    if t is None:
        t = AJ("reaccion_cada_mucho" if mucho else "reaccion_cada") * random.uniform(0.3, 0.7)
    t -= dt
    p._ep_t = t
    if t > 0:
        return
    p._ep_t = max(8.0, AJ("reaccion_cada_mucho" if mucho else "reaccion_cada")) * random.uniform(0.7, 1.3)
    j = p.j
    if j.estrellas or p.mision or random.random() * 100 >= AJ("reaccion_pct_mucho" if mucho else "reaccion_pct"):
        return
    cosa = _visible(p)
    if cosa is None:
        return
    x, y = p.pos()
    radio = AJ("reaccion_metros") * (2.0 if cosa[1] else 1.0)
    cerca = [q for q in p.personas if q.tipo == "civil" and not q.muerto and not getattr(q, "hostil", False) and not getattr(q, "tag", None) and q.dist(x, y) < radio]
    if not cerca:
        return
    q = min(cerca, key=lambda o: o.dist(x, y))
    from .charla import ficha
    n = ficha(q)["nombre"]
    frase = AJ.frase("frases_reaccion_pasado" if actual(p) is not None else "frases_reaccion_presente", n=n, cosa=cosa[0])
    p.son("murmullo", xy=(q.x, q.y), vol=0.4)
    p.decir(frase)


# ====================================================================== coleccionismo
def prima_coleccion(p, d, clase="objeto"):
    """Cuánto más paga la casa de empeños del presente por una pieza de otra época (veces lo normal). 1.0 si nada."""
    if not p.cfg["epoca_coleccion"] or actual(p) is not None or not contenido.permite(p, "epocas"):
        return 1.0
    e = epoca_de(d, clase)
    if e in (None, SIEMPRE):
        return 1.0
    return max(1.0, AJ("coleccion_pct") / 100.0)


def coleccion_txt(p, d, clase="objeto"):
    """Lo que se añade a lo que se vende en el empeño si es pieza de coleccionista. Vacío si no."""
    if prima_coleccion(p, d, clase) <= 1.0:
        return ""
    return " " + AJ.frase("frases_coleccion", epoca=nombre(epoca_de(d, clase)))


# ====================================================================== en el baúl, en persona
def es_baul(p, l):
    """¿Ese lugar es el baúl de la herencia, la puerta del presente a otra época que se cruza a pie (el de New Calder)?"""
    return (l is not None and getattr(l, "tipo", "") == "salida" and bool(l.get("a_pie")) and l.get("a_mapa") in p.mapas
            and getattr(l, "mapa", None) in p.mapas and de_lugar(p, l) is None and epoca_mapa(p, l.get("a_mapa")) is not None)


def lugar_baul(p):
    """El baúl que ya es tuyo (el lugar de la notaría, con su misión hecha), o None."""
    return next((l for l in p.lugares.values() if es_baul(p, l) and p.lugar_abierto(l)), None)


def _casas_presente(p):
    """Tus casas de hoy, donde puede ir el baúl."""
    out = []
    for pid in p.j.propiedades:
        c = p.lug(pid)
        if c is not None and c.tipo == "casa" and del_presente(p, c):
            out.append(c)
    return out


def casa_baul(p):
    """La casa donde tienes el baúl (el lugar), o None si está en la notaría. Si ya no tienes esa casa, o la opción
    no deja tenerlo en casa, vuelve a la notaría: lo que hay dentro está siempre a salvo."""
    if not p.cfg["epoca_baul_casa"] or not contenido.permite(p, "epocas"):
        return None
    cid = baul(p).get("casa") or ""
    return next((c for c in _casas_presente(p) if c.id == cid), None)


def destino_vuelta(p, dest):
    """Al cerrar el diario se vuelve al baúl: si lo tienes en casa, a tu casa. (lugar de llegada, frase de llegada o "")"""
    if dest is None or not es_baul(p, dest):
        return dest, ""
    casa = casa_baul(p)
    if casa is None:
        return dest, ""
    return casa, AJ.frase("frases_vuelta_casa", casa=p.nombre_lugar(casa))


def _nombre_cosa(p, clase, x):
    return _nombre_arma(p, x) if clase == "arma" else _nombre_objeto(x.get("id"))


def cosas_baul(p):
    """Lo que hay guardado en el baúl, una a una: [(clave de época, "arma" u "objeto", ident o dict)]."""
    b = baul(p)
    out = []
    for k in sorted(set(b["armas"]) | set(b["objetos"])):
        out += [(k, "arma", i) for i in b["armas"].get(k, {})]
        out += [(k, "objeto", x) for x in b["objetos"].get(k, [])]
    return out


def se_puede_sacar(p, k, clase, x):
    """El baúl está siempre en el presente: se saca lo que puede estar aquí según la opción del equipo (lo de hoy, lo de
    siempre y las antigüedades de la mochila; un arma de otra época, solo con «todo, como siempre»)."""
    if clase == "objeto":
        return True
    a = p.armas_d.get(x)
    return a is not None and (not separa_armas(p) or vale_en(a, None, "arma"))


def sacar(p, k, clase, x):
    """Saca una cosa del baúl. Devuelve (hecho, frase)."""
    b = baul(p)
    j = p.j
    nombre_c = _nombre_cosa(p, clase, x)
    if not se_puede_sacar(p, k, clase, x):
        return False, AJ.frase("frases_baul_no_sacar", cosa=nombre_c, epoca=nombre(None if k == PRESENTE else k))
    if clase == "arma":
        mun = (b["armas"].get(k) or {}).pop(x, None)
        if mun is None:
            return False, ""
        if x in j.armas:
            j.armas[x]["reserva"] = int(j.armas[x].get("reserva", 0)) + int(mun.get("cargador", 0)) + int(mun.get("reserva", 0))
        else:
            j.armas[x] = mun
        if b["arma"].get(k) == x:
            b["arma"].pop(k, None)
    else:
        peso = _objeto_d(x.get("id")).get("peso", 1)
        if hasattr(p, "moc_libre") and p.moc_libre() < peso:
            return False, tr("No te cabe en la mochila: {cosa}. {moc}.").format(cosa=nombre_c, moc=p.moc_txt())
        lista = b["objetos"].get(k) or []
        if x not in lista:
            return False, ""
        lista.remove(x)
        j.mochila.append(x)
    for d in (b["armas"], b["objetos"]):
        for kk in [kk for kk, v in d.items() if not v]:
            d.pop(kk, None)
    return True, AJ.frase("frases_baul_sacas", cosa=nombre_c)


def llevar_a_casa(p, casa):
    """El baúl, de la notaría a tu casa. Devuelve la frase."""
    baul(p)["casa"] = casa.id
    p.son("nc_baul", cat="interfaz", vol=0.6)
    return AJ.frase("frases_baul_llevar", casa=p.nombre_lugar(casa))


def devolver(p):
    """El baúl, de tu casa a la notaría. Devuelve la frase."""
    baul(p)["casa"] = ""
    p.son("nc_baul", cat="interfaz", vol=0.6)
    return AJ.frase("frases_baul_devolver")


def al_robo_casa(p, casa_id):
    """Te han entrado a robar en casa (capo.py): si el baúl está allí, se llevan algo de lo guardado. El diario y los
    recuerdos de la herencia no se los llevan nunca. Devuelve la frase, o "" si no tocan el baúl."""
    casa = casa_baul(p)
    if casa is None or casa.id != casa_id or random.random() * 100 >= AJ("robo_baul_pct"):
        return ""
    b = baul(p)
    cosas = cosas_baul(p)
    random.shuffle(cosas)
    llevadas = []
    for k, clase, x in cosas[:max(0, AJ.entero("robo_baul_cosas"))]:
        if clase == "arma":
            (b["armas"].get(k) or {}).pop(x, None)
            if b["arma"].get(k) == x:
                b["arma"].pop(k, None)
        else:
            lista = b["objetos"].get(k) or []
            if x in lista:
                lista.remove(x)
        llevadas.append(_nombre_cosa(p, clase, x))
    for d in (b["armas"], b["objetos"]):
        for kk in [kk for kk, v in d.items() if not v]:
            d.pop(kk, None)
    if not llevadas:
        return ""
    p.j.stats["robos_baul"] = p.j.stats.get("robos_baul", 0) + 1
    return AJ.frase("frases_robo_baul", cosas=_lista(llevadas))


def recuerdos_txt(p, l):
    """Los recuerdos de la herencia que hay en el baúl: lo que dicen sus datos (el diario, la llave, la foto...)."""
    from .ajustes import quien_es
    desc = str(getattr(l, "desc", "") or "")
    return quien_es(tr(desc)) if desc else ""


def menu_dentro(p, l):
    """Abrir el baúl: los recuerdos de la herencia y lo guardado, cosa a cosa. Intro saca lo que se puede sacar aquí."""
    from .menus import Menu, Opcion
    app = p.app

    def sacar_f(k, clase, x):
        def f():
            hecho, frase = sacar(p, k, clase, x)
            app.son("menu_ok" if hecho else "error")
            if frase:
                app.decir(frase, True)
            m.refrescar(False)
        return f

    def ops():
        out = []
        rec = recuerdos_txt(p, l)
        if rec:
            out.append(Opcion(tr("Los recuerdos de la herencia: {txt}").format(txt=rec),
                              ayuda=tr("Lo que te dejó la herencia. Siempre se queda en el baúl, esté en la notaría o en tu casa, y nadie se lo lleva.")))
        for k, clase, x in cosas_baul(p):
            ep = nombre(None if k == PRESENTE else k)
            if se_puede_sacar(p, k, clase, x):
                out.append(Opcion(tr("Sacar {cosa}, de {epoca}").format(cosa=_nombre_cosa(p, clase, x), epoca=ep), sacar_f(k, clase, x),
                                  ayuda=tr("Intro la saca del baúl: un arma, a tus armas; un objeto, a la mochila si te cabe.")))
            else:
                out.append(Opcion(tr("{cosa}, de {epoca}: se queda en el baúl").format(cosa=_nombre_cosa(p, clase, x), epoca=ep), sacar_f(k, clase, x),
                                  ayuda=tr("Con la opción «Lo que llevas encima al viajar en el tiempo», lo que no es de esta época se queda aquí y vuelve contigo al cruzar a la suya. "
                                           "Se cambia en Opciones, en Las épocas.")))
        if not cosas_baul(p):
            out.append(Opcion(tr("No tienes nada más guardado en el baúl"),
                              ayuda=tr("Con la opción «Lo que llevas encima al viajar en el tiempo», lo que no es de la época a la que vas se queda en el baúl y te lo devuelven al volver. "
                                       "Se cambia en Opciones, en Las épocas.")))
        return out
    p.son("nc_baul", cat="interfaz", vol=0.5)
    m = Menu(app, tr("Dentro del baúl de la herencia"), ops, intro=tr("Intro saca lo que elijas"))
    app.abrir(m)


def _elegir_casa(p):
    """Llevarte el baúl a una de tus casas: si tienes varias, eliges; si no tienes ninguna, se queda en la notaría."""
    from .menus import Menu, Opcion
    app = p.app
    casas = _casas_presente(p)
    if not casas:
        app.son("error")
        app.decir(AJ.frase("frases_baul_sin_casa"), True)
        return

    def llevar(c):
        def f():
            frase = llevar_a_casa(p, c)
            while app.pila and app.pila[-1] is not p:
                app.cerrar(app.pila[-1])
            app.decir(frase, True)
        return f
    if len(casas) == 1:
        llevar(casas[0])()
        return
    app.abrir(Menu(app, tr("A qué casa te llevas el baúl"),
                   [Opcion(p.nombre_lugar(c), llevar(c), ayuda=tr("El baúl va a esa casa con todo lo que tiene dentro. Allí lo abres, lees el diario y sacas tus cosas.")) for c in casas]))


def opciones_baul(p, l, Opcion, viaje=None):
    """En el baúl de la notaría: abrir el diario (viaje), mirar dentro y llevártelo a casa. Si lo tienes en casa, dónde está."""
    if not es_baul(p, l):
        return [viaje] if viaje is not None else []
    casa = casa_baul(p)
    if casa is not None:
        return [Opcion(AJ.frase("frases_baul_en_casa", casa=p.nombre_lugar(casa)), lambda: p.gps_a_lugar(casa),
                       ayuda=tr("Te llevaste el baúl a casa. Allí lo abres y lees el diario, y desde allí lo puedes devolver a la notaría. Intro marca tu casa en el GPS."))]
    out = [viaje] if viaje is not None else []
    out.append(Opcion(lambda: tr("Abrir el baúl y mirar dentro: {cosas}").format(cosas=guardado_txt(p) or tr("solo los recuerdos de la herencia")),
                      lambda: menu_dentro(p, l),
                      ayuda=tr("Los recuerdos de la herencia y lo que se quedó guardado al cruzar de época. Desde dentro sacas lo que se puede tener aquí.")))
    if p.cfg["epoca_baul_casa"] and contenido.permite(p, "epocas"):
        out.append(Opcion(tr("Llevarte el baúl a casa"), lambda: _elegir_casa(p),
                          ayuda=tr("El baúl va a una de tus casas, con todo lo que tiene dentro: si tienes varias, eliges cuál. Allí se abre igual, se lee el diario y se vuelve allí "
                                   "al cerrarlo; y desde allí lo puedes devolver a la notaría. En casa lo pueden robar si entran ladrones. Sin casa, se queda aquí.")))
    return out


def viajar_desde_casa(p, casa):
    """Abrir el diario en casa: como en la notaría, pero desde tu casa."""
    from . import menus_lugares
    l = lugar_baul(p)
    if l is None:
        return
    menus_lugares.cruzar_a_pie(p, l)


def opciones_casa(p, casa, Opcion):
    """En el menú de tu casa, si el baúl de la herencia está en ella: abrirlo, leer el diario y devolverlo a la notaría."""
    l = lugar_baul(p)
    c = casa_baul(p)
    if l is None or c is None or c.id != casa.id:
        return []
    from .menus import Menu
    app = p.app
    mb = None

    def devolver_f():
        frase = devolver(p)
        app.cerrar(mb)                                   # el menú de la casa, debajo, ya no lo ofrece
        app.decir(frase, True)

    def abrir():
        nonlocal mb
        mb = Menu(app, tr("El baúl de la herencia"), ops)
        app.abrir(mb)

    def ops():
        from .ajustes import quien_es
        texto = quien_es(tr(l.get("opcion"))) if l.get("opcion") else tr("Abrir el diario")
        return [Opcion(texto, lambda: viajar_desde_casa(p, c), ayuda=p.desc_localidad(p.mapas[l.get("a_mapa")])),
                Opcion(lambda: tr("Abrir el baúl y mirar dentro: {cosas}").format(cosas=guardado_txt(p) or tr("solo los recuerdos de la herencia")),
                       lambda: menu_dentro(p, l),
                       ayuda=tr("Los recuerdos de la herencia y lo que se quedó guardado al cruzar de época. Desde dentro sacas lo que se puede tener aquí.")),
                Opcion(tr("Devolver el baúl a la notaría"), devolver_f,
                       ayuda=tr("Vienen a por él y lo guardan otra vez en la notaría, con todo lo que tiene dentro. Allí se abre igual."))]
    return [Opcion(tr("El baúl de la herencia: abrirlo, leer el diario o devolverlo a la notaría"), abrir,
                   ayuda=tr("El baúl que te llevaste de la notaría. Aquí lees el diario y vuelves aquí al cerrarlo, miras lo que hay dentro y sacas tus cosas, "
                            "o lo devuelves a la notaría."))]


# ====================================================================== Opciones
def opciones(lista_p, si_no, D):
    """Las entradas de la sección «Las épocas: viajar en el tiempo» de Opciones (menus_juego.opciones)."""
    return [
        lista_p("epoca_equipo", tr("Lo que llevas encima al viajar en el tiempo"),
                {"todo": tr("todo, como siempre"), "armas": tr("las armas son de su época"), "epoca": tr("todo es de su época")},
                tr("Qué pasa con lo que llevas al cruzar a otra época, por ejemplo al abrir el diario del baúl y viajar a New Calder, en 1929. "
                   "Con todo, como siempre, que es lo de serie, te lo llevas todo y lo traes todo de vuelta. "
                   "Con las armas son de su época, las armas que no existen en la época a la que vas se quedan guardadas en el baúl, y te las devuelven al volver: "
                   "a 1929 no te llevas un subfusil de hoy, y al presente no te traes la navaja de barbero. Las de cuerpo a cuerpo de siempre, como los puños o el bate, van contigo. "
                   "Con todo es de su época, además, lo moderno de la mochila se queda en el baúl al ir al pasado (lo antiguo sí viene al presente, como una antigüedad), "
                   "y tu mecánico no te lleva un vehículo de una época a otra. Al cruzar, la voz te dice qué se queda en el baúl, qué recuperas y qué te llevas. "
                   "Junto al baúl, una opción dice lo que tienes guardado. Solo jugando en solitario.")),
        lista_p("epoca_reacciones", tr("La gente reacciona a lo que no es de su época"),
                {"a_veces": tr("a veces"), "a_menudo": tr("a menudo"), "no": tr("no")},
                tr("Si llevas en la mano un arma o conduces un vehículo que en esa época no existe, quien pasa cerca a veces lo comenta: en 1929, "
                   "un arma de hoy les asusta y les asombra; en el presente, una antigualla de 1929 les hace gracia o les recuerda a su bisabuelo. "
                   "Con a veces, que es lo de serie, de vez en cuando; con a menudo, más; con no, nadie dice nada. Al cruzar a otra época llevando cosas así, "
                   "la voz te avisa. Solo jugando en solitario.")),
        si_no("epoca_coleccion", tr("Las piezas de otra época valen más en el presente"),
              tr("Con sí, que es lo de serie, en el presente la casa de empeños paga bastante más por un arma o un objeto de otra época, por ejemplo un reloj de "
                 "bolsillo o un revólver de 1929: el prestamista llama a un coleccionista. Al venderlo, la opción lo dice. Los objetos de 1929 salen en 1929, al "
                 "atracar o en el bolsillo de alguien. Con no, se pagan como cualquier otra cosa.")),
        lista_p("epoca_guia", tr("Al llegar a otra época, el diario te dice qué puedes hacer"),
                {"primera": tr("la primera vez"), "siempre": tr("cada vez"), "no": tr("nunca")},
                tr("Al llegar a una localidad de otra época, como New Calder en 1929, la voz te cuenta qué se puede hacer allí: dónde sigue la historia, "
                   "dónde dormir y guardar tus cosas, cómo ganarte la vida y cómo volver al presente. Con la primera vez, que es lo de serie, solo al llegar "
                   "por primera vez; con cada vez, siempre que llegas; con nunca, no lo dice.")),
        si_no("epoca_baul_casa", tr("El baúl de la herencia te lo puedes llevar a casa"),
              tr("Con sí, que es lo de serie, en la notaría puedes llevarte el baúl de la herencia a una de tus casas, y desde casa devolverlo. En casa se abre igual: "
                 "lees el diario y, al cerrarlo, vuelves a tu casa; miras lo que hay dentro y sacas tus cosas. Si entran ladrones en esa casa, pueden llevarse algo de lo "
                 "guardado, nunca el diario ni los recuerdos de la herencia. Con no, el baúl está siempre en la notaría, y si lo tenías en casa vuelve allí con todo. "
                 "Solo jugando en solitario.")),
        lista_p("epoca_misiones", tr("Misiones que se ven en la lista y en el diario"),
                {"epoca": tr("solo las de tu época"), "todas": tr("las de todas las épocas")},
                tr("Con solo las de tu época, que es lo de serie, en el móvil la lista de misiones disponibles y el diario muestran solo las misiones de la época en la "
                   "que estás: en New Calder, en 1929, las del diario de tu bisabuelo o tu bisabuela; en el presente, las de hoy. Al final de la lista se dice cuántas "
                   "hay de otras épocas. La época de una misión es la del sitio donde empieza. Con las de todas las épocas, se ven todas, como antes.")),
        lista_p("epoca_presente", tr("El presente mientras estás en otra época"),
                {"pausa": tr("en pausa"), "sigue": tr("sigue su curso")},
                tr("Mientras estás en otra época, como New Calder en 1929, eres tu bisabuelo o tu bisabuela leyendo su diario. Con en pausa, que es lo de serie, "
                   "el presente se detiene: no te llegan los avisos de la agenda, ni las llamadas e invitaciones de tu gente, ni las noticias de hoy en la radio, "
                   "y no pasan los días de tus negocios, tu trabajo, tu pareja, tu familia ni tus pagos. Nada te despide ni se cobra, y por eso tampoco baja lo que "
                   "los vecinos piensan de ti. Al volver, los días que has pasado fuera no cuentan como días sin ver a los tuyos, ni sin pasar por tus negocios o tus "
                   "barrios, y el diario te dice que todo sigue como lo dejaste. Con sigue su curso, el presente sigue corriendo mientras estás fuera, como antes "
                   "de la versión 1.8.5. Solo jugando en solitario.")),
    ]


# ====================================================================== las misiones de cada época
def epoca_mision(p, m):
    """La época de una misión: la de la localidad donde empieza. None si es de hoy (o si su lugar no está cargado)."""
    l = p.lugares.get(m.get("lugar")) if isinstance(m, dict) else None
    return de_lugar(p, l) if l is not None else None


def solo_de_tu_epoca(p):
    return p.cfg["epoca_misiones"] != "todas" and any(epoca_mapa(p, m) is not None for m in p.mapas.values())


def filtrar_misiones(p, misiones):
    """Las misiones de la época en la que estás, según la opción. (las que se ven, cuántas quedan fuera)"""
    if not solo_de_tu_epoca(p):
        return list(misiones), 0
    aqui = actual(p)
    dentro = [m for m in misiones if epoca_mision(p, m) == aqui]
    return dentro, len(misiones) - len(dentro)


def otras_epocas_txt(p, n):
    """Lo que se dice al final de la lista cuando hay misiones de otra época que no se ven."""
    return tr("Hay {n} misiones de otra época que aquí no se ven: se ven allí, o con la opción «Misiones que se ven en la lista y en el diario», "
              "en Opciones, Las épocas.").format(n=n) if n != 1 else tr("Hay una misión de otra época que aquí no se ve: se ve allí, o con la opción "
                                                                       "«Misiones que se ven en la lista y en el diario», en Opciones, Las épocas.")
