"""Salidas en familia y la vida de los hijos adultos (1.8.4, issue 96). Sobre los hijos de familia.py.

Las salidas. Con los hijos que viven contigo (o, si no viven contigo, cuando pasas a recogerlos) se sale como con la
pareja: dar un paseo, ir al parque, al cine, comer fuera, a la feria, a un museo, a la bolera o a las pistas, cada plan
para las edades que le van (nada de ir de copas). Muchos planes son los mismos de las citas (adultos.json, actividades):
de allí salen el sitio más cercano que sirve y lo que cuesta; los demás dicen sus lugares y su precio. Se sale con un
hijo o con toda la familia; tu pareja, si vive con vosotros, puede venir. La salida es una escena por partes, con su
sonido: salís, por el camino puede pasar algo (un perro, una caída, la furgoneta de los helados, alguien que pide...)
en lo que decides tú, el plan y la vuelta. Cuesta lo suyo, lleva su tiempo, y acerca: el cariño y el cuidado de tus
hijos, la afinidad con tu pareja y tu ánimo. Una al día por hijo. Opción «Salidas en familia»: normal, tranquilas (sin
sucesos por el camino), movidas (casi siempre pasa algo) o no.

Cómo crece. Cada momento con tus hijos y cada salida deja su huella en cuatro rasgos (estudios, valores, salud y
confianza, de 0 a 100); y lo que ve en casa también: tu fama en la calle, el peligro en casa y el descuido la bajan; tu
prestigio entre los vecinos la sube. Con eso, el cariño y algo de azar, se decide el camino que coge de adulto.

Los hijos adultos. Con un hijo o una hija ya mayor, además de hablar: saber de su vida (estudios o trabajo, pareja y
problemas), aconsejarle (te hace caso según lo que te quiere y cómo es, con consecuencias), pasar un rato juntos (las
salidas) y ayudarle con dinero, con tus contactos (los de los vecinos, para un trabajo honrado, o los de la calle, con
lo que eso trae) o con un puesto en uno de tus negocios. Su vida avanza con los días: cambia de trabajo, encuentra
pareja, se casa, tiene problemas que se arreglan o empeoran, y te llama para contártelo si os lleváis bien. Opción «La
vida de tus hijos adultos»: normal, tranquila (menos problemas y menos mal camino), agitada (más) o no (solo hablar).

Igual para protagonistas hombres y mujeres y para hijos e hijas. Sin conexión, como los hijos. Todo el contenido está
en data/datos/familia_vida.json, editable con el editor de mods.
"""
import random

from .i18n import tr
from .ajustes import Ajustes
from .menus import Menu, Opcion

RASGOS = ("estudios", "valores", "salud", "confianza")

AJ = Ajustes("familia_vida", {
    "salida_desde": 10, "salida_hasta": 21, "salida_lectivo_desde": 17, "precio_bebe_pct": 0, "precio_nino_pct": 60,
    "precio_adolescente_pct": 100, "precio_adulto_pct": 100, "camino_horas": 0.5, "suceso_pct": 45, "suceso_movidas_pct": 80,
    "pareja_afinidad": 4, "animo_salida": 5, "carino_hermanos": 2,
    "crianza_inicial": 50, "fama_umbral": 40, "fama_valores_dia": 0.6, "prestigio_umbral": 50, "prestigio_valores_dia": 0.4,
    "peligro_valores_dia": 1.0, "descuido_confianza_dia": 0.5,
    "cambio_dias": 3, "agitada_dias": 2, "tranquila_dias": 4, "avanza_pct": 40, "pareja_pct": 30, "problema_pct": 20,
    "problema_tranquila": 0.4, "problema_agitada": 1.8, "problema_dias": 4, "resuelve_pct": 20, "empeora_pct": 25,
    "noticia_carino": 40, "consejo_base": 40, "consejo_carino_pct": 50, "consejo_ok_carino": 4, "consejo_mal_carino": 3,
    "rato_carino": 8, "saber_minutos": 20, "dinero_carino_cada": 100, "dinero_carino_max": 12,
    "sueldo_negocio": 350, "negocio_dias": 7, "negocio_carino": 6, "contacto_prestigio": 50, "contacto_fama": 40, "contacto_carino": 4,
}, {
    "frases_salida": [tr("Salís de casa hacia {lugar}. {n} va delante, a ratos corriendo y a ratos volviéndose para ver si le sigues.")],
    "frases_salida_adulto": [tr("Quedas con {n} en {lugar}. Llega puntual y te da un abrazo de los de antes.")],
    "frases_pareja_viene": [tr("{pareja} viene también: salís los de casa, en familia.")],
    "frases_vuelta": [tr("Volvéis a casa a las {hora}, cansados y contentos.")],
    "frases_vuelta_adulto": [tr("Os despedís en la puerta. {n}: «Tenemos que hacer esto más a menudo». Son las {hora}.")],
    "frases_saber": [tr("Llamas a {n} y te pone al día de su vida.")],
    "frases_saber_distante": [tr("{n} contesta con frases cortas. Te cuenta lo justo: hace tiempo que no estáis cerca.")],
    "frases_noticia_llamada": [tr("Te llama {n}: {noticia}")],
    "frases_sin_problema": [tr("No hay nada que le preocupe de verdad. Le va bien.")],
    "frases_consejo_ok": [tr("{n} se queda pensando un buen rato. Luego asiente: «Tienes razón. Lo voy a hacer».")],
    "frases_consejo_mal": [tr("{n} se cruza de brazos: «Ya soy mayor, [papá|mamá]. Sé lo que hago».")],
    "frases_dinero": [tr("Le das a {n} {euros} euros. «Te lo devolveré», te dice. Sabes que no hace falta.")],
    "frases_dinero_empeora": [tr("Le das {euros} euros a {n}. Por cómo los guarda, sabes que no van a ir a donde dice.")],
    "frases_negocio_si": [tr("{n} empieza a trabajar en {negocio}. El primer día llega antes que nadie.")],
    "frases_negocio_deja": [tr("Hablas con {n}: deja de trabajar en {negocio}. Lo entiende.")],
    "frases_negocio_sueldo": [tr("Pagas a {n} su sueldo de la semana en tu negocio: {euros} euros.")],
    "frases_contacto": [tr("Haces un par de llamadas por {n}. {resultado}")],
    "frases_rato_fin": [tr("Ha sido un buen rato. {n} te mira de una manera que hacía tiempo que no veías.")],
}, cero=("salida_desde", "salida_lectivo_desde", "precio_bebe_pct", "precio_nino_pct", "precio_adolescente_pct", "precio_adulto_pct", "camino_horas",
         "suceso_pct", "suceso_movidas_pct", "pareja_afinidad", "animo_salida", "carino_hermanos", "fama_valores_dia", "prestigio_valores_dia",
         "peligro_valores_dia", "descuido_confianza_dia", "avanza_pct", "pareja_pct", "problema_pct", "problema_tranquila", "problema_agitada",
         "resuelve_pct", "empeora_pct", "noticia_carino", "consejo_base", "consejo_carino_pct", "consejo_ok_carino", "consejo_mal_carino",
         "rato_carino", "saber_minutos", "dinero_carino_max", "sueldo_negocio", "negocio_carino", "contacto_prestigio", "contacto_fama",
         "contacto_carino"))

# De serie, por si faltan los datos: lo mínimo para que todo funcione.
_PLANES_SERIE = [
    {"id": "paseo", "nombre": tr("Dar un paseo"), "plan": "paseo", "etapas": ["bebe", "nino", "adolescente", "adulto"], "horas": 1.5, "ambiente": "amb_puerto",
     "carino": 5, "cuidado": 6, "desarrollo": {"salud": 1}, "ayuda": tr("Un paseo sin prisa, cerca de donde estáis. Gratis."),
     "escenas_nino": [tr("{n} va de tu mano contándote todo lo que ve.")], "escenas_adulto": [tr("Paseáis despacio y habláis de vuestras cosas.")]},
]
_OCUPACIONES_SERIE = [
    {"id": "busca_trabajo", "nombre": tr("Busca trabajo"), "inicio": True, "siguientes": ["trabajo_oficio"], "texto": tr("{n} está buscando trabajo.")},
    {"id": "trabajo_oficio", "nombre": tr("Trabaja de lo suyo"), "siguientes": [], "texto": tr("{n} trabaja de lo suyo y le va bien.")},
    {"id": "en_tu_negocio", "nombre": tr("Trabaja en tu negocio"), "tuyo": True, "siguientes": [], "texto": tr("{n} trabaja en {negocio}.")},
]
_PAREJAS_SERIE = [
    {"id": "sin_pareja", "nombre": tr("Sin pareja"), "inicio": True, "siguientes": [], "texto": tr("No sale con nadie.")},
]

PLANES, SUCESOS, CRIANZA, OCUPACIONES, PAREJAS, PROBLEMAS, CONSEJOS, CONTACTOS = [], [], {}, [], [], [], [], []


def _n(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def _rasgos(v):
    """{rasgo: número} de un campo de los datos (desarrollo, requiere...), sin lo que no sea un rasgo."""
    return {k: _n(x) for k, x in v.items() if k in RASGOS} if isinstance(v, dict) else {}


def _dicts(datos, clave, serie=()):
    v = [dict(x) for x in datos.get(clave) or [] if isinstance(x, dict) and x.get("id")]
    return v or [dict(x) for x in serie]


def configurar(datos):
    AJ.configurar(datos)                                         # se importa después de configurar_todos: sus ajustes, aquí
    PLANES[:] = _dicts(datos, "planes_hijos", _PLANES_SERIE)
    for x in PLANES:
        x["etapas"] = _textos(x.get("etapas"))
        x["desarrollo"] = _rasgos(x.get("desarrollo"))
    SUCESOS[:] = _dicts(datos, "sucesos_salida")
    for s in SUCESOS:
        s["etapas"] = _textos(s.get("etapas"))
        s["opciones"] = [dict(o, desarrollo=_rasgos(o.get("desarrollo"))) for o in s.get("opciones") or [] if isinstance(o, dict) and o.get("texto")]
    CRIANZA.clear()
    for x in _dicts(datos, "crianza_hijos"):
        CRIANZA[str(x["id"])] = _rasgos(x.get("desarrollo"))
    OCUPACIONES[:] = _dicts(datos, "ocupaciones_hijo", _OCUPACIONES_SERIE)
    PAREJAS[:] = _dicts(datos, "parejas_hijo", _PAREJAS_SERIE)
    PROBLEMAS[:] = _dicts(datos, "problemas_hijo")
    CONSEJOS[:] = _dicts(datos, "consejos_hijo")
    CONTACTOS[:] = _dicts(datos, "contactos_hijo")
    for lista in (OCUPACIONES, CONSEJOS):
        for x in lista:
            x["requiere"] = _rasgos(x.get("requiere"))
            x["requiere_bajo"] = _rasgos(x.get("requiere_bajo"))


configurar({})


def _por_id(lista, ident):
    return next((x for x in lista if str(x["id"]) == str(ident)), None)


def ocupacion(ident):
    return _por_id(OCUPACIONES, ident)


def estado_pareja(ident):
    return _por_id(PAREJAS, ident)


def problema(ident):
    return _por_id(PROBLEMAS, ident)


# ====================================================================== las opciones
def salidas_activas(p):
    from . import familia
    return familia.activo(p) and p.cfg["salidas_hijos"] != "no"


def vida_adulta_activa(p):
    from . import familia
    return familia.activo(p) and p.cfg["hijos_adultos"] != "no"


def _huecos(texto, h=None, **kw):
    from .familia import huecos
    if h is not None:
        v = h.get("vida") if isinstance(h.get("vida"), dict) else {}
        kw.setdefault("pareja", v.get("pareja_nombre") or tr("su pareja"))
        kw.setdefault("novio", tr("su novia") if v.get("pareja_genero") == "m" else tr("su novio"))
    return huecos(texto, h, **kw)


# ====================================================================== cómo crece
def crianza(h):
    c = h.get("crianza")
    if not isinstance(c, dict):
        c = h["crianza"] = {}
    for k in RASGOS:
        c[k] = max(0.0, min(100.0, _n(c.get(k), AJ("crianza_inicial"))))
    return c


def sumar(h, desarrollo):
    """Suma lo que deja un momento o una salida en los rasgos de tu hijo."""
    if not desarrollo:
        return
    c = crianza(h)
    for k, v in desarrollo.items():
        if k in c:
            c[k] = max(0.0, min(100.0, c[k] + _n(v)))


def al_momento(p, h, m):
    """Un momento con tu hijo ya vivido (familia.fam_hacer): lo que deja en cómo crece."""
    sumar(h, CRIANZA.get(str(m.get("id"))))


def _dia_crianza(p, h):
    """Cada medianoche, lo que ve en casa un hijo que vive contigo."""
    from .familia import AJ as FAJ
    c = crianza(h)
    j = p.j
    if j.reputacion >= AJ("fama_umbral"):
        c["valores"] = max(0.0, c["valores"] - AJ("fama_valores_dia"))
    if j.ciudadania >= AJ("prestigio_umbral"):
        c["valores"] = min(100.0, c["valores"] + AJ("prestigio_valores_dia"))
    if _n(p.fam().get("alarma"), 0) >= FAJ("peligro_umbral"):
        c["valores"] = max(0.0, c["valores"] - AJ("peligro_valores_dia"))
    if _n(h.get("cuidado"), 50) < FAJ("cuidado_bajo"):
        c["confianza"] = max(0.0, c["confianza"] - AJ("descuido_confianza_dia"))


# ====================================================================== la vida de un hijo adulto
def _cumple(x, c):
    return all(c.get(k, 0) >= v for k, v in x.get("requiere", {}).items()) and all(c.get(k, 0) < v for k, v in x.get("requiere_bajo", {}).items())


def _factor_mal(p, h):
    """Lo fácil que es que tu hijo se tuerza: la opción, sus valores y lo que te quiere."""
    modo = p.cfg["hijos_adultos"]
    f = AJ("problema_tranquila") if modo == "tranquila" else AJ("problema_agitada") if modo == "agitada" else 1.0
    c = crianza(h)
    riesgo = 1.0 + max(0.0, 50.0 - c["valores"]) / 50.0 + max(0.0, 40.0 - _n(h.get("carino"), 50)) / 80.0
    return f * riesgo * p.sis.marli.hogar()                  # El Guardián del Hogar de Marli


def _elegir(p, h, candidatos):
    """Uno de los candidatos, por su peso; los de mal camino pesan más o menos según cómo le criaste y la opción."""
    if not candidatos:
        return None
    mal = _factor_mal(p, h)
    pesos = [max(0.01, _n(x.get("peso"), 1)) * (mal if x.get("mal") else 1.0) for x in candidatos]
    return random.choices(candidatos, weights=pesos)[0]


def vida(p, h):
    """La vida de tu hijo adulto: {"ocupacion", "pareja", "problema", ...}. La primera vez se decide con cómo le criaste."""
    v = h.get("vida")
    if isinstance(v, dict) and v.get("ocupacion"):
        v.setdefault("pareja", "sin_pareja")
        v.setdefault("problema", "")
        v.setdefault("noticias", [])
        return v
    c = crianza(h)
    cand = [o for o in OCUPACIONES if o.get("inicio") and not o.get("tuyo") and _cumple(o, c)] or [o for o in OCUPACIONES if o.get("inicio") and not o.get("tuyo")] \
        or [o for o in OCUPACIONES if not o.get("tuyo")] or OCUPACIONES
    o = _elegir(p, h, cand)
    pa = next((x for x in PAREJAS if x.get("inicio")), PAREJAS[0] if PAREJAS else {"id": "sin_pareja"})
    v = h["vida"] = {"ocupacion": o["id"] if o else "", "pareja": pa["id"], "problema": "", "problema_dia": 0, "dia": p.dia, "noticias": []}
    return v


def _noticia(p, h, texto, avisar=True):
    v = vida(p, h)
    v["noticias"] = (v["noticias"] + [texto])[-5:]
    if avisar and _n(h.get("carino"), 50) >= AJ("noticia_carino"):
        p.son("movil", cat="interfaz", vol=0.5)
        p.decir(_huecos(AJ.frase("frases_noticia_llamada"), h, noticia=texto))


def _txt(x, h, **kw):
    return _huecos(str(x.get("texto") or x.get("nombre") or ""), h, **kw)


def _negocios(p):
    j = p.j
    ids = [i for i in j.propiedades if p.lug(i) is not None and p.lug(i).tipo == "negocio"]
    try:
        ids += [i for i in p.imp()["locales"] if p.lug(i) is not None and i not in ids]
    except Exception:
        pass
    return [p.lug(i) for i in ids]


def _poner_ocupacion(p, h, o, avisar=True, negocio=None):
    v = vida(p, h)
    v["ocupacion"] = o["id"]
    if negocio is not None:
        v["negocio"] = negocio.id
        v["negocio_pago"] = p.dia
    elif not o.get("tuyo"):
        v.pop("negocio", None)
    _noticia(p, h, _txt(o, h, negocio=negocio.nombre if negocio is not None else ""), avisar)


def _poner_pareja(p, h, e, avisar=True):
    v = vida(p, h)
    if e.get("nueva") or (e["id"] != "sin_pareja" and not v.get("pareja_nombre")):
        from .familia import AJ as FAJ
        g = random.choice("hm")
        v["pareja_genero"] = g
        v["pareja_nombre"] = random.choice(FAJ.lista("nombres_nina" if g == "m" else "nombres_nino") or [tr("Alex")])
    v["pareja"] = e["id"]
    _noticia(p, h, _txt(e, h), avisar)
    if e["id"] == "sin_pareja":
        v.pop("pareja_nombre", None)


def _poner_problema(p, h, pr, avisar=True):
    v = vida(p, h)
    v["problema"] = pr["id"] if pr else ""
    v["problema_dia"] = p.dia
    if pr is None:
        return
    if pr.get("ocupacion") and ocupacion(pr["ocupacion"]):
        v["ocupacion"] = pr["ocupacion"]
        v.pop("negocio", None)
    if pr.get("pareja") and estado_pareja(pr["pareja"]):
        v["pareja"] = pr["pareja"]
        v.pop("pareja_nombre", None)
    _noticia(p, h, _huecos(str(pr.get("noticia") or pr.get("texto") or ""), h), avisar)


def _dias_cambio(p):
    modo = p.cfg["hijos_adultos"]
    return max(1, AJ.entero("agitada_dias" if modo == "agitada" else "tranquila_dias" if modo == "tranquila" else "cambio_dias"))


def _problemas_posibles(p, h):
    v = vida(p, h)
    trabaja = not (ocupacion(v["ocupacion"]) or {}).get("inicio") or v["ocupacion"] in ("trapicheos",)
    out = []
    for pr in PROBLEMAS:
        if pr.get("ocupacion") and (not trabaja or v["ocupacion"] == pr["ocupacion"]):
            continue                                             # no se queda sin trabajo quien no lo tiene
        if pr.get("pareja") and v["pareja"] in (pr["pareja"], "sin_pareja", "conociendo"):
            continue                                             # no le dejan si no sale con nadie
        out.append(pr)
    return out


def avanzar(p, h, avisar=True):
    """Unos días después: su vida sigue. Trabajo, pareja y problemas, con azar y con lo que le diste."""
    v = vida(p, h)
    v["dia"] = p.dia
    c = crianza(h)
    o = ocupacion(v["ocupacion"])
    if o and o.get("tuyo") and (p.lug(v.get("negocio")) is None or p.lug(v.get("negocio")) not in _negocios(p)):
        nuevo = next((x for x in OCUPACIONES if x.get("inicio") and not x.get("mal") and not x.get("tuyo")), None)
        if nuevo:
            _poner_ocupacion(p, h, nuevo, avisar)              # el negocio ya no es tuyo: vuelve a buscarse la vida
        o = ocupacion(v["ocupacion"])
    elif o and o.get("siguientes") and random.random() * 100 < AJ("avanza_pct"):
        sig = [ocupacion(i) for i in o["siguientes"]]
        sig = [x for x in sig if x and not x.get("tuyo") and _cumple(x, c)]
        nuevo = _elegir(p, h, sig)
        if nuevo:
            _poner_ocupacion(p, h, nuevo, avisar)
    e = estado_pareja(v["pareja"])
    if e and e.get("siguientes") and random.random() * 100 < AJ("pareja_pct"):
        sig = [estado_pareja(i) for i in e["siguientes"]]
        sig = [x for x in sig if x]
        if sig:
            nuevo = sig[0] if random.random() < 0.65 else random.choice(sig)      # lo normal es que vaya a más
            if nuevo["id"] == "sin_pareja" and e["id"] not in ("conociendo",) and not v["problema"]:
                pr = next((x for x in PROBLEMAS if x.get("pareja") == "sin_pareja"), None)
                if pr:
                    _poner_problema(p, h, pr, avisar)            # una ruptura de verdad duele
                else:
                    _poner_pareja(p, h, nuevo, avisar)
            else:
                _poner_pareja(p, h, nuevo, avisar)
    pr = problema(v["problema"]) if v["problema"] else None
    if pr is not None:
        if p.dia - int(_n(v.get("problema_dia"), p.dia)) >= AJ("problema_dias"):
            if pr.get("peor") and problema(pr["peor"]) and random.random() * 100 < AJ("empeora_pct") * _factor_mal(p, h) / 1.5:
                _poner_problema(p, h, problema(pr["peor"]), avisar)
            elif random.random() * 100 < AJ("resuelve_pct"):
                v["problema"] = ""
                _noticia(p, h, _huecos(tr("Lo que le preocupaba a {n} se ha arreglado solo, con el tiempo."), h), avisar)
    elif PROBLEMAS and random.random() * 100 < AJ("problema_pct") * _factor_mal(p, h):
        cand = _problemas_posibles(p, h)
        if cand:
            _poner_problema(p, h, _elegir(p, h, cand), avisar)


def _dia_adulto(p, h):
    v = vida(p, h)
    if v.get("negocio") and (ocupacion(v["ocupacion"]) or {}).get("tuyo") and p.dia - int(_n(v.get("negocio_pago"), p.dia)) >= AJ("negocio_dias"):
        v["negocio_pago"] = p.dia
        euros = AJ.entero("sueldo_negocio")
        if euros:
            p._fam_cobrar(euros)
            p.decir(_huecos(AJ.frase("frases_negocio_sueldo"), h, euros=euros))
    if p.dia - int(_n(v.get("dia"), p.dia)) >= _dias_cambio(p):
        avanzar(p, h)


def al_dia(p):
    """Cada medianoche (familia.dia_familia): cómo crecen los que viven contigo y cómo sigue la vida de los adultos."""
    for h in p.fam_hijos():
        if p.fam_es_adulto(h):
            if vida_adulta_activa(p):
                _dia_adulto(p, h)
        elif p.fam_contigo(h):
            _dia_crianza(p, h)


def vida_txt(p, h):
    """Lo que sabes de su vida, para decirlo: trabajo, pareja y problema."""
    v = vida(p, h)
    partes = []
    o = ocupacion(v["ocupacion"])
    neg = p.lug(v.get("negocio")) if v.get("negocio") else None
    if o:
        partes.append(_txt(o, h, negocio=neg.nombre if neg is not None else tr("tu negocio")))
    e = estado_pareja(v["pareja"])
    if e:
        partes.append(_txt(e, h))
    pr = problema(v["problema"]) if v["problema"] else None
    partes.append(_txt(pr, h) if pr else _huecos(AJ.frase("frases_sin_problema"), h))
    return " ".join(x for x in partes if x)


def resumen_corto(p, h):
    v = vida(p, h)
    o = ocupacion(v["ocupacion"])
    pr = problema(v["problema"]) if v["problema"] else None
    t = _huecos(o["nombre"], h) if o else ""
    if pr:
        t += ("; " if t else "") + _huecos(pr["nombre"], h).lower()
    return t


# ====================================================================== las salidas
def _etapa(p, h):
    return p.fam_etapa(h)["id"]


def planes_para(p, hijos):
    """Los planes que valen para todos esos hijos (por su etapa)."""
    etapas = {_etapa(p, h) for h in hijos}
    return [x for x in PLANES if etapas and etapas <= set(x["etapas"])]


def _actividad(p, plan):
    """El plan de pareja del que sale (adultos.json, actividades), si lo nombra."""
    if not plan.get("plan"):
        return None
    return next((a for a in p.dato_adulto("actividades") if a.get("id") == plan["plan"]), None)


def sitio(p, plan, cerca):
    """El sitio de la salida: el más cercano que sirve (como en las citas); para un paseo, donde estáis."""
    from . import encuentros
    act = _actividad(p, plan)
    lugares = _textos(plan.get("lugares")) or (encuentros.sitios_de(act) if act else [])
    if not lugares:
        return cerca
    return encuentros.sitio_para(p, {"id": plan["id"], "lugares": lugares}, cerca)


def precio_persona(p, plan):
    """Lo que cuesta una persona adulta: la mitad del plan de pareja (que es para dos), o lo que diga el plan."""
    if "precio" in plan:
        return max(0.0, _n(plan.get("precio"), 0)) / 2.0
    act = _actividad(p, plan)
    if act is None:
        return 0.0
    from . import encuentros
    return max(0.0, _n(encuentros.precio_plan(p, act), 0)) / 2.0


def precio(p, plan, hijos, con_pareja=False, invitas=True):
    base = precio_persona(p, plan)
    total = base * ((1 if invitas else 0) + (1 if con_pareja else 0))
    for h in hijos:
        total += base * AJ("precio_%s_pct" % _etapa(p, h) if ("precio_%s_pct" % _etapa(p, h)) in AJ.n else "precio_nino_pct") / 100.0
    return int(round(total))


def motivo_salida(p, h):
    """Por qué no se puede salir ahora con este hijo, o cadena vacía."""
    from .encuentros import dia_semana
    if p.en_servidor:
        return tr("En un servidor en línea no hay hijos.")
    if (h.get("hoy") or {}).get("salida") == p.dia:
        return tr("ya habéis salido hoy")
    if p.j.estrellas:
        return tr("con la policía buscándote no es momento de salir con tus hijos")
    if not p.fam_es_adulto(h) and p.fam_retirado(h):
        return tr("está unos días fuera de casa, por los servicios sociales")
    hora = p.reloj / 60.0
    if not AJ("salida_desde") <= hora < AJ("salida_hasta"):
        return tr("ahora no es hora: se sale de {a} a {b}").format(a=AJ.entero("salida_desde"), b=AJ.entero("salida_hasta"))
    if _etapa(p, h) == "adolescente":
        return p.sis.instituto.motivo_salida(h)                 # en el instituto o con sus amigos; sin instituto, nada (instituto.py)
    if _etapa(p, h) == "nino" and dia_semana(p) < 5 and hora < AJ("salida_lectivo_desde"):
        return tr("entre semana tiene clase: después de las {h}").format(h=AJ.entero("salida_lectivo_desde"))
    return ""


def hijos_para_salir(p):
    """Los hijos menores que viven hoy contigo y pueden salir ahora."""
    return [h for h in p.fam_hijos() if not p.fam_es_adulto(h) and p.fam_contigo(h) and not motivo_salida(p, h)]


def _pareja_puede(p, hijos):
    """Tu pareja, si vive con vosotros y es madre o padre de estos hijos: puede venir."""
    pers = p.conviviente()
    if not pers or not hijos or any(p.fam_es_adulto(h) for h in hijos):
        return None
    return pers if all(h.get("pareja") == pers["id"] or p.fam_custodia(h) == "comun" for h in hijos) else None


def _suceso(p, hijos):
    modo = p.cfg["salidas_hijos"]
    if modo == "tranquilas" or not SUCESOS:
        return None
    prob = AJ("suceso_movidas_pct") if modo == "movidas" else AJ("suceso_pct")
    if random.random() * 100 >= prob:
        return None
    etapas = {_etapa(p, h) for h in hijos}
    cand = [s for s in SUCESOS if etapas & set(s["etapas"]) and p.j.reputacion >= _n(s.get("fama_min"), 0)]
    return random.choice(cand) if cand else None


def salir(p, plan, hijos, con_pareja=False, cerca=None, al_acabar=None):
    """La salida, por partes: salís, el camino (y lo que pase), el plan y la vuelta. Se paga al final; con Escape antes,
    ni se paga ni cuenta."""
    from .menus_iglesia import Ceremonia
    app = p.app
    h = hijos[0]
    adulto = p.fam_es_adulto(h)
    pers = _pareja_puede(p, hijos) if con_pareja else None
    cerca = cerca or p.fam_casa(h) or p.lugar_cercano(1e9)
    donde = sitio(p, plan, cerca)
    coste = precio(p, plan, hijos, con_pareja=pers is not None)
    if coste and p.j.dinero < coste:
        p.pagar_sin_fiar(coste)                                  # dice cuánto cuesta y cuánto llevas
        return None
    nombres = tr(" y ").join(x.get("nombre") or tr("el bebé") for x in hijos)
    estado = {"final": "", "extra": [], "coste": 0}
    e = Ceremonia(p, tr("{plan} con {n}").format(plan=plan["nombre"], n=nombres), al_acabar=al_acabar, final=lambda: estado["final"])
    lugar_txt = donde.nombre if donde is not None and (plan.get("lugares") or _actividad(p, plan) and _actividad(p, plan).get("lugares")) else tr("el barrio")

    def empezar():
        e.son("puerta_entrar", vol=0.5)
        t = _huecos(AJ.frase("frases_salida_adulto" if adulto else "frases_salida"), h, lugar=lugar_txt)
        if pers is not None:
            t += " " + _huecos(AJ.frase("frases_pareja_viene"), h, pareja=pers["nombre"])
        e.decir(t)
    e.paso(0.4, tr("salís"), empezar)
    s = _suceso(p, hijos)
    if s is not None:
        def suceso():
            if s.get("sonido"):
                e.son(s["sonido"], vol=0.7)
            texto = _huecos(str(s.get("texto") or ""), h)
            if not s["opciones"]:
                e.decir(texto + (" " + _huecos(str(s.get("frase") or ""), h) if s.get("frase") else ""))
                return

            def tomar(o):
                def f():
                    euros = int(_n(o.get("coste"), 0))
                    if euros and p.j.dinero < euros + coste:
                        e.decir(tr("No llevas bastante dinero encima para eso."))
                        return
                    estado["coste"] += euros
                    estado["extra"].append(o)
                    e.decir(_huecos(str(o.get("frase") or ""), h))
                return f
            e.elegir(texto, [(_huecos(str(o["texto"]), h), _huecos(str(o.get("ayuda") or ""), h), tomar(o)) for o in s["opciones"]])
        e.paso(3.0, tr("el camino"), suceso)

    def llegar():
        if plan.get("ambiente"):
            e.bucle(plan["ambiente"], 0.3)
        if plan.get("sonido"):
            e.son(plan["sonido"], vol=0.6)
        esc = _textos(plan.get("escenas_" + _etapa(p, h))) or _textos(plan.get("escenas_nino")) or [tr("Lo pasáis muy bien juntos.")]
        e.decir(_huecos(random.choice(esc), h))
    e.paso(3.0, plan["nombre"], llegar)
    esc = _textos(plan.get("escenas_" + _etapa(p, h)))
    if len(esc) > 1:
        e.paso(4.0, plan["nombre"], lambda: e.decir(_huecos(random.choice(esc), h)))

    def acabar():
        total = coste + estado["coste"]
        if total and not p.pagar_sin_fiar(total):
            return
        hechos = salida_hecha(p, plan, hijos, pers, estado["extra"])
        estado["final"] = hechos
        e.decir(hechos)
    e.paso(4.0, tr("la vuelta"), acabar)
    app.abrir(e)
    return e


def salida_hecha(p, plan, hijos, pers=None, extra=()):
    """Las consecuencias de una salida ya vivida y pagada. Devuelve la frase de la vuelta."""
    h = hijos[0]
    for x in hijos:
        x.setdefault("hoy", {})["salida"] = p.dia
        carino = _n(plan.get("carino"), 0) + (AJ("carino_hermanos") if len(hijos) > 1 else 0)
        if p.fam_es_adulto(x):
            carino += AJ("rato_carino")
        else:
            x["cuidado"] = max(0.0, min(100.0, _n(x.get("cuidado"), 50) + _n(plan.get("cuidado"), 0)))
        for o in extra:
            carino += _n(o.get("carino"), 0)
            sumar(x, o.get("desarrollo"))
        x["carino"] = max(0.0, min(100.0, _n(x.get("carino"), 50) + carino))
        x["ultimo"] = p.dia
        sumar(x, plan.get("desarrollo"))
    if pers is not None:
        p.sumar_afinidad(pers["id"], AJ.entero("pareja_afinidad"))
        if hasattr(p, "visto_con_pareja"):
            p.visto_con_pareja(pers["id"])
    p.pasar_horas(_n(plan.get("horas"), 1.5) + 2 * AJ("camino_horas"))
    p.cambiar_animo(AJ("animo_salida"))
    p.j.stats["salidas_familia"] = p.j.stats.get("salidas_familia", 0) + 1
    adulto = p.fam_es_adulto(h)
    t = _huecos(AJ.frase("frases_vuelta_adulto" if adulto else "frases_vuelta"), h, hora=p.hora_txt())
    if adulto:
        t += " " + _huecos(AJ.frase("frases_rato_fin"), h)
    return t


# ====================================================================== con tu hijo adulto
def saber(p, h, al_acabar=None):
    """Saber de su vida: en qué anda, con quién y qué le preocupa."""
    from .menus_iglesia import Ceremonia
    e = Ceremonia(p, tr("La vida de {n}").format(n=h.get("nombre") or tr("tu hijo")), al_acabar=al_acabar)
    lejos = _n(h.get("carino"), 50) < 20
    e.paso(0.3, tr("la llamada"), lambda: (e.son("movil", vol=0.5), e.decir(_huecos(AJ.frase("frases_saber_distante" if lejos else "frases_saber"), h))))
    e.paso(2.5, tr("lo que te cuenta"), lambda: e.decir(vida_txt(p, h)))
    noticias = vida(p, h)["noticias"][-2:]
    if noticias and not lejos:
        e.paso(4.0, tr("lo último"), lambda: e.decir(tr("Lo último que te contó: {t}").format(t=noticias[-1])))

    def fin():
        if (h.get("hoy") or {}).get("saber") != p.dia:
            h.setdefault("hoy", {})["saber"] = p.dia
            h["carino"] = min(100.0, _n(h.get("carino"), 50) + 1)
            h["ultimo"] = p.dia
        p.pasar_horas(AJ("saber_minutos") / 60.0)
    e.paso(3.0, tr("os despedís"), fin)
    p.app.abrir(e)
    return e


def consejos_para(p, h):
    v = vida(p, h)
    c = crianza(h)
    out = []
    for k in CONSEJOS:
        para = _textos(k.get("para"))
        para_pareja = _textos(k.get("para_pareja"))
        if (v["ocupacion"] in para or (v["problema"] and v["problema"] in para) or v["pareja"] in para_pareja) and _cumple(k, c):
            out.append(k)
    return out


def prob_consejo(p, h, k):
    c = crianza(h)
    prob = _n(k.get("base"), AJ("consejo_base")) + (_n(h.get("carino"), 50) - 50) * AJ("consejo_carino_pct") / 100.0 + (c["valores"] - 50) / 4.0
    return max(5.0, min(95.0, prob))


def aconsejar(p, h, k, azar=random.random):
    """Le das un consejo: te hace caso o no, y lo que pasa. Devuelve la frase. Uno al día."""
    v = vida(p, h)
    h.setdefault("hoy", {})["consejo"] = p.dia
    p.pasar_horas(0.5)
    if azar() * 100 >= prob_consejo(p, h, k):
        h["carino"] = max(0.0, _n(h.get("carino"), 50) - AJ("consejo_mal_carino"))
        return _huecos(AJ.frase("frases_consejo_mal"), h)
    h["carino"] = min(100.0, _n(h.get("carino"), 50) + AJ("consejo_ok_carino") + _n(k.get("carino"), 0))
    t = [_huecos(AJ.frase("frases_consejo_ok"), h)]
    pr = problema(v["problema"]) if v["problema"] else None
    if k.get("resuelve") and pr is not None and pr["id"] in _textos(k.get("para")):
        v["problema"] = ""
        if pr.get("mal"):
            sumar(h, {"valores": 10})
    if k.get("ocupacion_si_mal") and (ocupacion(v["ocupacion"]) or {}).get("mal") and ocupacion(k["ocupacion_si_mal"]):
        _poner_ocupacion(p, h, ocupacion(k["ocupacion_si_mal"]), avisar=False)
        t.append(_txt(ocupacion(v["ocupacion"]), h))
    if k.get("ocupacion") and ocupacion(k["ocupacion"]) and v["ocupacion"] in _textos(k.get("para")):
        if (ocupacion(v["ocupacion"]) or {}).get("mal"):
            sumar(h, {"valores": 10})
        _poner_ocupacion(p, h, ocupacion(k["ocupacion"]), avisar=False)
        t.append(_txt(ocupacion(v["ocupacion"]), h))
    if k.get("pareja_avanza"):
        e = estado_pareja(v["pareja"])
        sig = [estado_pareja(i) for i in (e or {}).get("siguientes", [])]
        sig = [x for x in sig if x and x["id"] != "sin_pareja"]
        if sig:
            _poner_pareja(p, h, sig[0], avisar=False)
            t.append(_txt(sig[0], h))
    return " ".join(t)


def dar_dinero(p, h, euros):
    """Le das dinero. Arregla los problemas de dinero si llega; si apuesta, lo empeora. Devuelve la frase o None."""
    if not p.pagar_sin_fiar(euros):
        return None
    v = vida(p, h)
    pr = problema(v["problema"]) if v["problema"] else None
    h.setdefault("hoy", {})["dinero"] = p.dia
    if pr is not None and pr.get("dinero_empeora"):
        peor = problema(pr.get("peor"))
        if peor is not None:
            _poner_problema(p, h, peor, avisar=False)
        return _huecos(AJ.frase("frases_dinero_empeora"), h, euros=euros)
    sube = min(AJ("dinero_carino_max"), euros / max(1.0, AJ("dinero_carino_cada")))
    h["carino"] = min(100.0, _n(h.get("carino"), 50) + sube)
    t = _huecos(AJ.frase("frases_dinero"), h, euros=euros)
    if pr is not None and pr.get("dinero") and euros >= _n(pr.get("dinero"), 0):
        v["problema"] = ""
        t += " " + _huecos(tr("Con eso, {n} sale del apuro."), h)
    return t


def contacto_ok(p, k):
    if k.get("requiere") == "fama":
        return p.j.reputacion >= AJ("contacto_fama")
    return p.j.ciudadania >= AJ("contacto_prestigio")


def usar_contacto(p, h, k):
    v = vida(p, h)
    h.setdefault("hoy", {})["contacto"] = p.dia
    o = ocupacion(k.get("ocupacion"))
    h["carino"] = min(100.0, _n(h.get("carino"), 50) + _n(k.get("carino"), AJ("contacto_carino")))
    if _n(k.get("valores"), 0):
        sumar(h, {"valores": _n(k.get("valores"), 0)})
    if o is not None:
        _poner_ocupacion(p, h, o, avisar=False)
    if o is not None and not o.get("mal") and v["problema"] == "despido":
        v["problema"] = ""
    return _huecos(AJ.frase("frases_contacto"), h, resultado=_huecos(str(k.get("resultado") or ""), h))


def dar_puesto(p, h, l):
    o = next((x for x in OCUPACIONES if x.get("tuyo")), None)
    if o is None:
        return ""
    if (ocupacion(vida(p, h)["ocupacion"]) or {}).get("mal"):
        sumar(h, {"valores": 10})
    v = vida(p, h)
    if v["problema"] == "despido":
        v["problema"] = ""
    h["carino"] = min(100.0, _n(h.get("carino"), 50) + AJ("negocio_carino"))
    _poner_ocupacion(p, h, o, avisar=False, negocio=l)
    return _huecos(AJ.frase("frases_negocio_si"), h, negocio=l.nombre)


def quitar_puesto(p, h):
    v = vida(p, h)
    l = p.lug(v.get("negocio"))
    nuevo = next((x for x in OCUPACIONES if x.get("inicio") and not x.get("mal") and not x.get("tuyo")), None)
    if nuevo:
        _poner_ocupacion(p, h, nuevo, avisar=False)
    return _huecos(AJ.frase("frases_negocio_deja"), h, negocio=l.nombre if l is not None else tr("tu negocio"))


# ====================================================================== las pantallas
def _menu_planes(p, hijos, refrescar=None, l=None):
    app = p.app
    planes = planes_para(p, hijos)
    pers = _pareja_puede(p, hijos)
    adulto = any(p.fam_es_adulto(h) for h in hijos)

    def ir(plan, con):
        def f():
            app.cerrar(m)
            salir(p, plan, hijos, con_pareja=con, cerca=l, al_acabar=refrescar)
        return f

    ops = []
    for plan in planes:
        euros = precio(p, plan, hijos)
        cuanto = tr(", {e} euros").format(e=euros) if euros else tr(", gratis")
        horas = _n(plan.get("horas"), 1.5) + 2 * AJ("camino_horas")
        ayuda = (str(plan.get("ayuda") or "") + " " + tr("Unas {h} horas, con la ida y la vuelta.").format(h=str(round(horas, 1)).replace(".0", "").replace(".", ","))).strip()
        ops.append(Opcion(plan["nombre"] + cuanto, ir(plan, False), callado=True, ayuda=_huecos(ayuda, hijos[0])))
        if pers is not None:
            euros2 = precio(p, plan, hijos, con_pareja=True)
            ops.append(Opcion(tr("{plan} con {pareja}{cuanto}").format(plan=plan["nombre"], pareja=pers["nombre"],
                                                                     cuanto=tr(", {e} euros").format(e=euros2) if euros2 else tr(", gratis")),
                              ir(plan, True), callado=True, ayuda=_huecos(ayuda + " " + tr("En familia: os acerca también a vosotros dos."), hijos[0])))
    if not ops:
        ops.append(Opcion(tr("No hay ningún plan para esa edad"), ayuda=tr("Los planes y sus edades están en los datos.")))
    ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
    titulo = tr("Pasar un rato con {n}: ¿qué hacéis?") if adulto else tr("Salir con {n}: ¿adónde vais?")
    m = Menu(app, titulo.format(n=tr(" y ").join(h.get("nombre") or tr("el bebé") for h in hijos)), ops)
    app.abrir(m)
    return m


def _menu_ayudar(p, h, refrescar):
    app = p.app
    v = vida(p, h)

    def hecho(t):
        if t:
            app.decir(t, True)
        app.cerrar(m)
        if refrescar:
            refrescar()

    def ops():
        lista = []
        hoy = h.get("hoy") or {}
        pr = problema(v["problema"]) if v["problema"] else None
        cantidades = [100, 500]
        if pr is not None and pr.get("dinero") and int(_n(pr["dinero"])) not in cantidades:
            cantidades.append(int(_n(pr["dinero"])))
        for euros in cantidades:
            if hoy.get("dinero") == p.dia:
                break
            ayuda = tr("Le saca del apuro.") if pr is not None and pr.get("dinero") and euros >= _n(pr["dinero"]) else tr("Le alegra el mes; te quiere un poco más.")
            if pr is not None and pr.get("dinero_empeora"):
                ayuda = tr("Ojo: con lo que le pasa, el dinero puede ir a donde no debe.")
            lista.append(Opcion(tr("Darle {e} euros").format(e=euros), lambda euros=euros: hecho(dar_dinero(p, h, euros)), ayuda=ayuda))
        if hoy.get("dinero") == p.dia:
            lista.append(Opcion(tr("Ya le has dado dinero hoy"), ayuda=tr("Hoy ya le has dado dinero: mañana podrás volver a dárselo.")))
        for k in CONTACTOS:
            if hoy.get("contacto") == p.dia:
                break
            if contacto_ok(p, k):
                lista.append(Opcion(_huecos(str(k.get("nombre") or k["id"]), h), lambda k=k: hecho(usar_contacto(p, h, k)), ayuda=_huecos(str(k.get("ayuda") or ""), h)))
        o = ocupacion(v["ocupacion"])
        if o and o.get("tuyo"):
            l = p.lug(v.get("negocio"))
            lista.append(Opcion(tr("Que deje de trabajar en {neg}").format(neg=l.nombre if l is not None else tr("tu negocio")), lambda: hecho(quitar_puesto(p, h)),
                                ayuda=tr("Deja su puesto y vuelve a buscarse la vida. Dejas de pagarle el sueldo.")))
        else:
            for l in _negocios(p):
                lista.append(Opcion(tr("Darle trabajo en {neg}").format(neg=l.nombre), lambda l=l: hecho(dar_puesto(p, h, l)),
                                    ayuda=tr("Trabaja en tu negocio. Le pagas {e} euros cada {d} días. Os acerca, y le saca del mal camino si andaba en él.").format(
                                        e=AJ.entero("sueldo_negocio"), d=AJ.entero("negocio_dias"))))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Ayudar a {n}").format(n=h.get("nombre") or tr("tu hijo")), ops)
    app.abrir(m)
    return m


def _menu_consejo(p, h, refrescar):
    app = p.app

    def dar(k):
        def f():
            t = aconsejar(p, h, k)
            app.cerrar(m)
            app.decir(t, True)
            if refrescar:
                refrescar()
        return f
    ops = [Opcion(_huecos(str(k["texto"]), h), dar(k), ayuda=_huecos(str(k.get("ayuda") or ""), h) + " " + tr("Te hará caso según lo que te quiera y cómo es."))
           for k in consejos_para(p, h)]
    if not ops:
        ops.append(Opcion(tr("Ahora no hay nada que aconsejarle"), ayuda=tr("Cuando cambie algo en su vida, o tenga un problema, habrá de qué hablar.")))
    ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
    m = Menu(app, tr("Aconsejar a {n}").format(n=h.get("nombre") or tr("tu hijo")), ops)
    app.abrir(m)
    return m


def opciones_hijo(p, h, l=None, refrescar=None):
    """Lo que se añade al menú de un hijo (menus_familia.menu_hijo): salir con él o ella y, de adulto, su vida."""
    ops = []
    if p.en_servidor:
        return ops
    nombre = h.get("nombre") or tr("el bebé")
    adulto = p.fam_es_adulto(h)
    if adulto and vida_adulta_activa(p):
        ops.append(Opcion(lambda: tr("Su vida: {t}").format(t=resumen_corto(p, h)), lambda: saber(p, h, al_acabar=refrescar), callado=True,
                          ayuda=_huecos(tr("Saber de su vida: en qué anda, con quién y qué le preocupa. Pasa un rato."), h)))
        ops.append(Opcion(lambda: tr("Aconsejar a {n}").format(n=nombre) + (tr(": ya le has aconsejado hoy") if (h.get("hoy") or {}).get("consejo") == p.dia else ""),
                          lambda: p.app.decir(tr("Hoy ya le has aconsejado."), True) if (h.get("hoy") or {}).get("consejo") == p.dia else _menu_consejo(p, h, refrescar),
                          ayuda=_huecos(tr("Sobre sus estudios, su trabajo, su pareja o lo que le preocupa. Te hace caso según lo que te quiere y cómo le criaste; si no, se enfada un poco."), h)))
        ops.append(Opcion(tr("Ayudar a {n}").format(n=nombre), lambda: _menu_ayudar(p, h, refrescar),
                          ayuda=_huecos(tr("Con dinero, con tus contactos o con un puesto en uno de tus negocios."), h)))
    if salidas_activas(p) and (not adulto or vida_adulta_activa(p)) and planes_para(p, [h]):
        texto = (tr("Pasar un rato con {n}") if adulto else tr("Salir con {n}")).format(n=nombre)      # si no vive contigo, pasas a recogerle
        ops.append(Opcion(lambda: texto + (": " + motivo_salida(p, h) if motivo_salida(p, h) else ""),
                          lambda: p.app.decir(motivo_salida(p, h)[:1].upper() + motivo_salida(p, h)[1:], True) if motivo_salida(p, h) else _menu_planes(p, [h], refrescar, l),
                          ayuda=_huecos(tr("Al parque, al cine, a comer fuera, de paseo... Lo que va con su edad. Cuesta lo suyo y lleva su tiempo; os acerca. Una vez al día."), h)))
    return ops


def opciones_familia(p, l=None, refrescar=None):
    """En Tu familia: salir todos juntos, con los hijos que están hoy contigo."""
    if p.en_servidor or not salidas_activas(p):
        return []
    hijos = hijos_para_salir(p)
    if len(hijos) < 2 or not planes_para(p, hijos):
        return []
    return [Opcion(tr("Salir en familia, con {n}").format(n=tr(" y ").join(h.get("nombre") or tr("el bebé") for h in hijos)),
                   lambda: _menu_planes(p, hijos, refrescar, l),
                   ayuda=tr("Todos los hijos que están hoy contigo, y tu pareja si quiere venir. Los planes que valen para todas sus edades."))]
