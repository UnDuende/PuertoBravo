"""Joyerías y el oficio de joyero (1.8.4, idea del foro). Opción «Joyería, oro y piedras preciosas» (Opciones, Golpes,
oficios y encargos): normal (lo de serie), generosa (más hallazgos en la mina y la mano sube el doble), exigente (menos
hallazgos y sube la mitad) o no. Y sus dos subopciones: la seguridad de las joyerías y lo que investiga la policía.

La cadena, de la materia prima a la venta, sobre lo que ya había:
- La mina de Monteferro (trabajos_mundo.py, faenas.py): al acabar un turno entero, a veces sale entre el mineral oro,
  plata o una piedra en bruto (diamante, rubí, esmeralda o zafiro), con sus quilates y su calidad. Va a tu joyero.
- La joyería (lugares de tipo «joyeria», en la ciudad y en los mods): el tasador dice lo que vale cada cosa; se vende
  la piedra y el metal; se compran piezas con su certificado; se encargan con el metal, la piedra y un grabado, y se
  recogen unos días después; se talla una piedra (la casa o tú, si tienes mano); y se trabaja de joyero u orfebre en el
  taller: turnos con encargos de los clientes y piezas tuyas en el banco, con un juego de oído al compás (el de los
  rituales). La habilidad sube con cada turno y cada pieza, y con ella el valor de lo que haces; el rango del oficio
  sube como en los demás (vida.py).
- Las joyas en las relaciones: se regalan a la pareja o a quien estés conociendo, desde «Regalo» (menus_adultos.py),
  con sus gustos y su cumpleaños (vida_sigue.py) y más si llevan grabado su nombre; el anillo de pedida ayuda al
  pedirle que os prometáis (honrado.py) y las alianzas se ponen en la boda; y en el testamento se dice quién hereda las
  joyas (vida_sigue.py): si sigue tu historia, las grabadas son un recuerdo de familia.
- El atraco: la joyería se atraca como cualquier local con caja (atracos.py), pero con guardias según su seguridad
  (el campo «seguridad» del lugar, de 1 a 3) y búsqueda de cuatro o cinco estrellas. Lo que te llevas son piezas
  robadas: en la joyería las reconocen (no tienen certificado a tu nombre) y en una casa de empeños las compra el
  perista, al precio del mercado negro del barrio (tactica.py). Cada venta puede acabar en una investigación por
  receptación; y si te detienen, la policía se queda con ellas (mochila.py).

Todo es igual para protagonistas hombres y mujeres: cualquier pieza se regala a cualquiera y el oficio es para todos.
En un servidor en línea no hay joyería: el dinero lo arbitra el servidor. Los números, las frases, los materiales y las
piezas están en data/datos/joyeria.json, editables con el editor de mods.
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes, quien_es

AJ = Ajustes("joyeria", {
    "metal_compra_pct": 125, "metal_venta_pct": 80, "piedra_bruto_pct": 40, "talla_pct": 15, "talla_min": 20, "talla_rotura": 30,
    "venta_pct": 60, "compra_pct": 130, "encargo_dias": 3, "encargo_calidad": 80, "casa_quilates": 0.5, "casa_calidad": 70,
    "grabado_precio": 30, "banco_precio": 20,
    "taller_paga": 90, "taller_paga_calidad": 120, "taller_horas": 4, "pieza_horas": 2, "habilidad_turno": 3, "habilidad_pieza": 1, "compas_golpes": 8,
    "regalo_base": 16, "regalo_ref": 400, "regalo_max": 40, "grabado_bonus": 6, "pedida_rebaja": 10, "pedida_animo": 10, "boda_afinidad": 5, "boda_prestigio": 2,
    "atraco_caja_pct": 30, "piezas_s1": 3, "piezas_s2": 5, "piezas_s3": 8, "guardias_s1": 1, "guardias_s2": 2, "guardias_s3": 4,
    "busqueda_s1": 4, "busqueda_s2": 4, "busqueda_s3": 5,
    "perista_pct": 30, "investigacion_pct": 20, "investigacion_poca": 0.5, "investigacion_mucha": 2, "receptacion_puntos": 60, "tasador_aviso_pct": 50,
    "generosa": 2, "exigente": 0.5,
}, {
    "frases_hallazgo": [tr("Al vaciar la última vagoneta, algo brilla entre el mineral: {cosas}. Te lo guardas en el bolsillo del mono. En una joyería te lo tasan.")],
    "frases_entrar": [tr("Suena la campanilla de la puerta. Vitrinas iluminadas, moqueta gruesa y un reloj de pared que no se atreve a hacer ruido. {joyero} levanta la vista de la lupa.")],
    "frases_tasacion": [tr("{joyero} se pone la lupa y le da vueltas: {cosa}. Vale unos {euros} euros.")],
    "frases_robada": [tr("{joyero} deja la pieza en el mostrador muy despacio: «Esta figura en la lista de joyas robadas». No te la compra.")],
    "frases_avisa": [tr("Mientras sales, oyes cómo descuelga el teléfono. Mejor no quedarse por aquí.")],
    "frases_rota": [tr("Un golpe de más y la piedra se raja de lado a lado. Se ha perdido.")],
    "frases_tallada": [tr("Las facetas salen limpias: {cosa}. Ahora brilla de verdad.")],
    "frases_pieza_hecha": [tr("Pules la última vuelta y la levantas a la luz: {cosa}, con su certificado del taller. Vale unos {euros} euros.")],
    "frases_turno": [tr("Un turno en el banco del taller: {encargo}. Te pagan {euros} euros.")],
    "frases_encargo": [tr("{joyero} lo apunta en su libreta: «Pase dentro de {dias} días a recogerlo».")],
    "frases_encargo_listo": [tr("{joyero} saca una cajita de terciopelo: {cosa}. Está lista.")],
    "frases_regalo": [tr("Le das la cajita. {n} la abre despacio y se queda sin palabras: {cosa}.")],
    "frases_grabado_regalo": [tr("Lee el grabado en voz baja, «{grabado}», y te abraza.")],
    "frases_pedida": [tr("Sacas el anillo de pedida del bolsillo: {cosa}. A {n} se le escapa una risa nerviosa antes de decir nada.")],
    "frases_alianzas": [tr("Os ponéis las alianzas que trajiste: {cosa}. Durante el banquete, {n} no deja de mirar la suya.")],
    "frases_atraco": [tr("Las vitrinas reventadas: te llevas {n} piezas de {joyeria}. Para venderlas, un perista en una casa de empeños; en la joyería las reconocerían.")],
    "frases_perista": [tr("El prestamista las mira sin lupa y sin preguntas: {euros} euros por {cosa}.")],
    "frases_investigacion": [tr("La policía sigue el rastro de las joyas robadas de {joyeria}: alguien ha dado tu descripción en la casa de empeños.")],
    "frases_herencia": [tr("Te quedan las joyas de {difunto}: {cosas}. Las grabadas, ahora, son un recuerdo de familia.")],
    "frases_herencia_otra": [tr("Las joyas de {difunto} se las queda {quien}, como dejó escrito.")],
}, cero=("talla_pct", "talla_rotura", "encargo_dias", "grabado_precio", "banco_precio", "grabado_bonus", "pedida_rebaja", "pedida_animo", "boda_afinidad",
         "boda_prestigio", "atraco_caja_pct", "perista_pct", "investigacion_pct", "receptacion_puntos", "tasador_aviso_pct", "habilidad_pieza"))

# Lo de serie, por si faltan en los datos. Material: {"id", "nombre", "un" (con su artículo), "tipo" (metal o piedra),
# "precio" (euros el gramo o el quilate), "prob" (por ciento por vagoneta), "min" y "max" (gramos o quilates)}.
MATERIALES_SERIE = [
    {"id": "oro", "nombre": tr("oro"), "un": tr("unos gramos de oro"), "tipo": "metal", "precio": 55, "prob": 10, "min": 2, "max": 6},
    {"id": "plata", "nombre": tr("plata"), "un": tr("unos gramos de plata"), "tipo": "metal", "precio": 2, "prob": 20, "min": 10, "max": 40},
    {"id": "diamante", "nombre": tr("diamante"), "un": tr("un diamante"), "tipo": "piedra", "precio": 1200, "prob": 1.5, "min": 0.1, "max": 1.2},
    {"id": "rubi", "nombre": tr("rubí"), "un": tr("un rubí"), "tipo": "piedra", "precio": 700, "prob": 2.5, "min": 0.2, "max": 1.5},
    {"id": "esmeralda", "nombre": tr("esmeralda"), "un": tr("una esmeralda"), "tipo": "piedra", "precio": 600, "prob": 3, "min": 0.2, "max": 1.8},
    {"id": "zafiro", "nombre": tr("zafiro"), "un": tr("un zafiro"), "tipo": "piedra", "precio": 500, "prob": 3.5, "min": 0.2, "max": 2},
]
# Pieza: {"id", "nombre", "un", "gramos", "piedra" (lleva piedra si se quiere), "habilidad" (la que pide hacerla tú),
# "hechura" (euros del trabajo, a calidad 50), "uso" (pedida o boda), "regalo" (el gusto que toca: joya o reloj), "desc"}
PIEZAS_SERIE = [
    {"id": "anillo_pedida", "nombre": tr("anillo de pedida"), "un": tr("un anillo de pedida"), "gramos": 4, "piedra": True, "habilidad": 25, "hechura": 150, "uso": "pedida", "regalo": "joya"},
    {"id": "alianzas", "nombre": tr("alianzas de boda"), "un": tr("unas alianzas de boda"), "gramos": 10, "piedra": False, "habilidad": 10, "hechura": 120, "uso": "boda", "regalo": "joya"},
    {"id": "sortija", "nombre": tr("sortija"), "un": tr("una sortija"), "gramos": 5, "piedra": True, "habilidad": 15, "hechura": 90, "regalo": "joya"},
]
MATERIALES = [dict(x) for x in MATERIALES_SERIE]
PIEZAS = [dict(x) for x in PIEZAS_SERIE]
TIPO = "joyeria"


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def configurar(d):
    ms = [x for x in d.get("materiales_joyeria", []) if isinstance(x, dict) and x.get("id") and x.get("tipo") in ("metal", "piedra")]
    MATERIALES[:] = ms if any(m["tipo"] == "metal" for m in ms) else [dict(x) for x in MATERIALES_SERIE]
    ps = [x for x in d.get("piezas_joyeria", []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    PIEZAS[:] = ps or [dict(x) for x in PIEZAS_SERIE]


def material(mid):
    return next((m for m in MATERIALES if m["id"] == mid), None)


def pieza_def(pid):
    return next((x for x in PIEZAS if x["id"] == pid), None)


def metales():
    return [m for m in MATERIALES if m["tipo"] == "metal"]


def piedras_def():
    return [m for m in MATERIALES if m["tipo"] == "piedra"]


# ====================================================================== activo y opciones
def _cfg(p, k):
    """Una opción de la joyería, con su valor de serie si la configuración no la trae (una partida o un servidor de antes)."""
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        from . import config
        return config.POR_DEFECTO.get(k, "normal")


def activo(p):
    """¿Hay joyería? Con la opción y fuera de un servidor en línea, donde el dinero lo arbitra él."""
    return _cfg(p, "joyeria") != "no" and contenido.permite(p, "joyeria")


def grado(p):
    g = _cfg(p, "joyeria")
    return AJ(g) if g in ("generosa", "exigente") else 1.0


def nivel_seguridad(p, l):
    """De 1 a 3: lo del lugar (campo «seguridad»), movido por la opción."""
    n = int(round(_num(getattr(l, "d", {}).get("seguridad") if l is not None else None, 2)))
    n += {"baja": -1, "alta": 1}.get(_cfg(p, "joyeria_seguridad"), 0)
    return max(1, min(3, n))


def factor_investigacion(p):
    g = _cfg(p, "joyeria_investigacion")
    return 0.0 if g == "nunca" else AJ("investigacion_poca") if g == "poca" else AJ("investigacion_mucha") if g == "mucha" else 1.0


def prob_investigacion(p):
    """La probabilidad de que una venta al perista acabe en una investigación por receptación."""
    return min(1.0, AJ("investigacion_pct") * factor_investigacion(p) / 100.0)


def es_suyo(p, l):
    """¿Abre este lugar el menú de la joyería?"""
    return l is not None and getattr(l, "tipo", None) == TIPO and activo(p)


def joyero_de(l):
    """Quien atiende: el campo «joyero» del lugar, con su artículo si lo lleva."""
    return str(getattr(l, "d", {}).get("joyero") or tr("El joyero")) if l is not None else tr("El joyero")


# ====================================================================== el estado guardado
def estado(p):
    """j.joyeria: {"metales": {id: gramos}, "piedras": [piedra], "piezas": [pieza], "habilidad", "n", "encargos", "hoy", "certs"}."""
    d = getattr(p.j, "joyeria", None)
    if not isinstance(d, dict):
        d = p.j.joyeria = {}
    d.setdefault("metales", {})
    d.setdefault("piedras", [])
    d.setdefault("piezas", [])
    d.setdefault("habilidad", 0.0)
    d.setdefault("n", 0)
    d.setdefault("encargos", [])
    d.setdefault("hoy", {})
    return d


def _uid(p):
    d = estado(p)
    d["n"] = int(d.get("n", 0)) + 1
    return d["n"]


def habilidad(p):
    return float(estado(p).get("habilidad", 0.0))


def subir_habilidad(p, n):
    d = estado(p)
    antes = int(d["habilidad"])
    d["habilidad"] = min(100.0, float(d["habilidad"]) + max(0.0, n) * grado(p))
    if int(d["habilidad"]) // 10 > antes // 10:
        p.son("ascenso", cat="interfaz", vol=0.6)
        p.decir(tr("Tu mano de joyero sube: {n} de 100.").format(n=int(d["habilidad"])))


def certificado(p, l=None):
    """Un número de certificado de autenticidad: la joyería y un número."""
    pre = "".join(c for c in str(getattr(l, "id", "") or "PB").upper() if c.isalnum())[:4] or "PB"
    return "%s-%04d" % (pre, _uid(p))


# ====================================================================== lo que vale cada cosa
def valor_piedra(pd, tallada=None):
    m = material(pd.get("piedra")) or {}
    v = _num(m.get("precio"), 500) * _num(pd.get("quilates"), 0.5) * (0.5 + _num(pd.get("calidad"), 50) / 100.0)
    if not (pd.get("tallada") if tallada is None else tallada):
        v *= AJ("piedra_bruto_pct") / 100.0
    return int(max(1, v))


def valor_metal(mid, gramos):
    m = material(mid) or {}
    return int(max(0, _num(m.get("precio"), 1) * gramos))


def valor_pieza(pz):
    """Lo que vale una pieza: su metal, su piedra (tallada) y la hechura según la calidad."""
    d = pieza_def(pz.get("pieza")) or {}
    v = valor_metal(pz.get("metal"), _num(d.get("gramos"), 5))
    if pz.get("piedra"):
        v += valor_piedra(dict(pz["piedra"], tallada=True))
    v += _num(d.get("hechura"), 100) * (0.5 + _num(pz.get("calidad"), 50) / 100.0)
    return int(max(1, v))


def nueva_pieza(p, pieza_id, metal, piedra=None, calidad=50, grabado="", cert="", robada=False, origen=""):
    pz = {"uid": _uid(p), "pieza": pieza_id, "metal": metal, "piedra": dict(piedra, tallada=True) if piedra else None, "calidad": int(max(0, min(100, calidad))),
          "grabado": str(grabado or "")[:40], "cert": cert, "robada": bool(robada), "origen": origen}
    pz["valor"] = valor_pieza(pz)
    return pz


# ====================================================================== cómo se dice
def calidad_txt(c):
    c = _num(c, 50)
    return tr("excelente") if c >= 85 else tr("muy buena") if c >= 70 else tr("buena") if c >= 50 else tr("regular") if c >= 30 else tr("mala")


def quilates_txt(q):
    q = round(_num(q, 0), 2)
    return tr("1 quilate") if q == 1 else tr("{q} quilates").format(q=("%g" % q).replace(".", ","))


def piedra_txt(pd, con_un=True):
    m = material(pd.get("piedra")) or {}
    base = m.get("un") if con_un else m.get("nombre")
    base = base or pd.get("piedra", "")
    estado_ = tr("tallado") if pd.get("tallada") else tr("en bruto")
    return tr("{piedra} {estado} de {q}, de calidad {c}").format(piedra=base, estado=estado_, q=quilates_txt(pd.get("quilates")), c=calidad_txt(pd.get("calidad")))


def metal_txt(mid, gramos):
    m = material(mid) or {}
    return tr("{g} gramos de {metal}").format(g=int(gramos), metal=m.get("nombre", mid))


def pieza_txt(pz, corto=False):
    d = pieza_def(pz.get("pieza")) or {}
    m = material(pz.get("metal")) or {}
    t = tr("{pieza} de {metal}").format(pieza=d.get("un") or d.get("nombre") or pz.get("pieza", ""), metal=m.get("nombre", pz.get("metal", "")))
    if pz.get("piedra"):
        pm = material(pz["piedra"].get("piedra")) or {}
        t += tr(" con {piedra} de {q}").format(piedra=pm.get("un", ""), q=quilates_txt(pz["piedra"].get("quilates")))
    if corto:
        return t
    if pz.get("grabado"):
        t += tr(", con el grabado «{g}»").format(g=pz["grabado"])
    if pz.get("recuerdo"):
        t += tr(", recuerdo de {quien}").format(quien=pz["recuerdo"])
    t += tr(", calidad {c}").format(c=calidad_txt(pz.get("calidad")))
    if pz.get("robada"):
        t += tr(", robada")
    elif pz.get("cert"):
        t += tr(", certificado {n}").format(n=pz["cert"])
    return t


def lista_txt(cosas):
    cosas = [c for c in cosas if c]
    if not cosas:
        return ""
    return cosas[0] if len(cosas) == 1 else ", ".join(cosas[:-1]) + tr(" y ") + cosas[-1]


def joyero_txt(p):
    """Resumen del joyero para el inventario."""
    d = estado(p)
    n_pz, n_pd = len(d["piezas"]), len(d["piedras"])
    gramos = sum(int(g) for g in d["metales"].values() if g)
    if not (n_pz or n_pd or gramos):
        return tr("Tu joyero: vacío")
    partes = []
    if n_pz:
        partes.append(tr("1 joya") if n_pz == 1 else tr("{n} joyas").format(n=n_pz))
    if n_pd:
        partes.append(tr("1 piedra") if n_pd == 1 else tr("{n} piedras").format(n=n_pd))
    if gramos:
        partes.append(tr("{g} gramos de metal").format(g=gramos))
    return tr("Tu joyero: {l}").format(l=lista_txt(partes))


# ====================================================================== la mina
def hallazgo_mina(p, mina, vagonetas, rng=random):
    """Al acabar un turno entero en la mina: lo que sale entre el mineral. Devuelve la lista de lo hallado (textos)."""
    if not activo(p) or vagonetas <= 0:
        return []
    d = estado(p)
    halla = []
    for m in MATERIALES:
        prob = _num(m.get("prob"), 0) * grado(p) / 100.0 * p.sis.marli.suerte()      # Los Caminos Abiertos de Marli
        for _ in range(int(vagonetas)):
            if rng.random() >= prob:
                continue
            a, b = sorted((_num(m.get("min"), 1), _num(m.get("max"), 1)))
            if m["tipo"] == "metal":
                g = max(1, int(round(rng.uniform(a, b))))
                d["metales"][m["id"]] = int(d["metales"].get(m["id"], 0)) + g
                halla.append(metal_txt(m["id"], g))
            else:
                pd = {"uid": _uid(p), "piedra": m["id"], "quilates": round(rng.uniform(a, b), 2), "calidad": rng.randint(20, 90), "tallada": False}
                d["piedras"].append(pd)
                halla.append(piedra_txt(pd))
            break                                                # de cada material, una vez por turno como mucho
    if halla:
        p.j.stats["joyeria_hallazgos"] = p.j.stats.get("joyeria_hallazgos", 0) + len(halla)
        p.son("vitrina", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_hallazgo", cosas=lista_txt(halla)))
    return halla


# ====================================================================== comprar y vender en la joyería
def precio_venta_piedra(pd):
    return max(1, int(valor_piedra(pd) * AJ("venta_pct") / 100.0))


def precio_venta_pieza(pz):
    return max(1, int(_num(pz.get("valor"), valor_pieza(pz)) * AJ("venta_pct") / 100.0))


def precio_venta_metal(mid, gramos):
    return max(0, int(valor_metal(mid, gramos) * AJ("metal_venta_pct") / 100.0))


def precio_compra_metal(mid, gramos):
    return max(1, int(round(valor_metal(mid, gramos) * AJ("metal_compra_pct") / 100.0)))


def precio_compra_pieza(pz):
    return max(1, int(valor_pieza(pz) * AJ("compra_pct") / 100.0))


def piedra_de_la_casa(mid):
    """La piedra que pone la casa si no traes la tuya."""
    return {"piedra": mid, "quilates": AJ("casa_quilates"), "calidad": AJ.entero("casa_calidad"), "tallada": True}


def vender_piedra(p, uid):
    d = estado(p)
    pd = next((x for x in d["piedras"] if x.get("uid") == uid), None)
    if pd is None:
        return 0
    euros = precio_venta_piedra(pd)
    d["piedras"].remove(pd)
    contenido.ingreso(p, "joyeria", euros)                         # en un servidor con los delitos en privado, se justifica
    p.dar_dinero(euros)
    p.decir(tr("Vendes {cosa} por {e} euros.").format(cosa=piedra_txt(pd), e=euros), True)
    return euros


def vender_metal(p, mid):
    d = estado(p)
    g = int(d["metales"].get(mid, 0))
    if g <= 0:
        return 0
    euros = precio_venta_metal(mid, g)
    d["metales"].pop(mid, None)
    contenido.ingreso(p, "joyeria", euros)                         # en un servidor con los delitos en privado, se justifica
    p.dar_dinero(euros)
    p.decir(tr("Vendes {cosa} por {e} euros.").format(cosa=metal_txt(mid, g), e=euros), True)
    return euros


def comprar_metal(p, mid, gramos):
    if not p.pagar(precio_compra_metal(mid, gramos)):
        return False
    d = estado(p)
    d["metales"][mid] = int(d["metales"].get(mid, 0)) + int(gramos)
    p.decir(tr("Compras {cosa}. Ahora tienes {total}.").format(cosa=metal_txt(mid, gramos), total=metal_txt(mid, d["metales"][mid])), True)
    return True


def robada_en_mostrador(p, l, pz, rng=random):
    """Intentas vender o tasar en la joyería una pieza robada: no la quieren y pueden llamar a la policía."""
    p.app.son("error")
    p.decir(quien_es(AJ.frase("frases_robada", joyero=joyero_de(l))), True)
    if rng.random() < min(1.0, AJ("tasador_aviso_pct") / 100.0 * factor_investigacion(p)):
        p.decir(AJ.frase("frases_avisa"))
        p.delito(AJ("receptacion_puntos"), tr("intentar vender joyas robadas"), denuncia=True)
        return True
    return False


def vender_pieza(p, l, uid, rng=random):
    d = estado(p)
    pz = next((x for x in d["piezas"] if x.get("uid") == uid), None)
    if pz is None:
        return 0
    if pz.get("robada"):
        robada_en_mostrador(p, l, pz, rng)
        return 0
    euros = precio_venta_pieza(pz)
    d["piezas"].remove(pz)
    contenido.ingreso(p, "joyeria", euros)                         # en un servidor con los delitos en privado, se justifica
    p.dar_dinero(euros)
    p.decir(tr("Vendes {cosa} por {e} euros.").format(cosa=pieza_txt(pz, corto=True), e=euros), True)
    return euros


def comprar_pieza(p, l, pieza_id, metal, piedra_id=None):
    pz = nueva_pieza(p, pieza_id, metal, piedra_de_la_casa(piedra_id) if piedra_id else None, AJ.entero("casa_calidad"), cert=certificado(p, l), origen="joyeria")
    if not p.pagar(precio_compra_pieza(pz)):
        return None
    estado(p)["piezas"].append(pz)
    p.son("vitrina", cat="interfaz")
    p.decir(tr("Te la envuelven en una cajita: {cosa}.").format(cosa=pieza_txt(pz)), True)
    return pz


def tasar(p, l):
    """El tasador repasa el joyero: cada cosa con lo que vale. Las robadas, las reconoce."""
    d = estado(p)
    jo = joyero_de(l)
    frases = []
    for pd in d["piedras"]:
        frases.append(AJ.frase("frases_tasacion", joyero=jo, cosa=piedra_txt(pd), euros=valor_piedra(pd)))
    for mid, g in d["metales"].items():
        if g:
            frases.append(AJ.frase("frases_tasacion", joyero=jo, cosa=metal_txt(mid, g), euros=valor_metal(mid, g)))
    robadas = [pz for pz in d["piezas"] if pz.get("robada")]
    for pz in d["piezas"]:
        if not pz.get("robada"):
            frases.append(AJ.frase("frases_tasacion", joyero=jo, cosa=pieza_txt(pz), euros=int(pz.get("valor") or valor_pieza(pz))))
    if not frases and not robadas:
        p.decir(tr("{j} mira tu joyero vacío y sonríe: «Cuando traiga algo, se lo miro».").format(j=jo), True)
        return []
    p.son("vitrina", cat="interfaz", vol=0.5)
    p.decir(" ".join(frases), True)
    if robadas:
        robada_en_mostrador(p, l, robadas[0])
    return frases


# ====================================================================== tallar
def tallar_casa(p, uid):
    """La casa talla tu piedra por un tanto del valor tallado: sin riesgo y con la calidad que tenga."""
    d = estado(p)
    pd = next((x for x in d["piedras"] if x.get("uid") == uid), None)
    if pd is None or pd.get("tallada"):
        return False
    if not p.pagar(precio_talla(pd)):
        return False
    pd["tallada"] = True
    p.son("taller_carcel", cat="interfaz", vol=0.5)
    p.decir(AJ.frase("frases_tallada", cosa=piedra_txt(pd)), True)
    return True


def precio_talla(pd):
    return max(1, int(valor_piedra(pd, tallada=True) * AJ("talla_pct") / 100.0))


def puede_tallar(p):
    return habilidad(p) >= AJ("talla_min")


def tallar_tu(p, uid, ratio, rng=random):
    """La tallas tú, con el juego de oído: ratio (0 a 1) es cómo te ha salido. Con poca mano, se puede romper."""
    d = estado(p)
    pd = next((x for x in d["piedras"] if x.get("uid") == uid), None)
    if pd is None or pd.get("tallada"):
        return None
    hab = habilidad(p)
    margen = max(0.0, (hab - AJ("talla_min")) / max(1.0, 100.0 - AJ("talla_min")))
    rotura = AJ("talla_rotura") / 100.0 * (1.0 - margen) * (1.5 - ratio)
    subir_habilidad(p, AJ("habilidad_pieza"))
    if rng.random() < rotura:
        d["piedras"].remove(pd)
        p.son("cristal", cat="interfaz", vol=0.5)
        p.decir(AJ.frase("frases_rota"), True)
        return False
    pd["tallada"] = True
    pd["calidad"] = int(max(0, min(100, _num(pd.get("calidad"), 50) + (ratio - 0.5) * 30 + hab / 10.0)))
    p.son("vitrina", cat="interfaz", vol=0.5)
    p.decir(AJ.frase("frases_tallada", cosa=piedra_txt(pd)), True)
    return True


# ====================================================================== hacer una pieza tú
def motivo_hacer(p, pieza_id, metal, piedra_uid=None):
    """Por qué no puedes hacer esa pieza en el banco del taller, o vacío."""
    pd_def = pieza_def(pieza_id)
    if pd_def is None:
        return tr("Esa pieza no existe.")
    if habilidad(p) < _num(pd_def.get("habilidad"), 0):
        return tr("Para {pieza} hace falta más mano: {n} de 100, y tienes {h}. Trabaja turnos en el taller.").format(
            pieza=pd_def.get("un", pd_def["nombre"]), n=int(_num(pd_def.get("habilidad"), 0)), h=int(habilidad(p)))
    g = int(round(_num(pd_def.get("gramos"), 5)))
    if int(estado(p)["metales"].get(metal, 0)) < g:
        return tr("Te faltan gramos: {pieza} lleva {cosa}. Cómpralo aquí o sácalo de la mina.").format(pieza=pd_def.get("un", pd_def["nombre"]), cosa=metal_txt(metal, g))
    if piedra_uid is not None:
        pd = next((x for x in estado(p)["piedras"] if x.get("uid") == piedra_uid), None)
        if pd is None:
            return tr("Esa piedra ya no está en tu joyero.")
        if not pd.get("tallada"):
            return tr("La piedra está en bruto: tállala antes.")
    return ""


def hacer_pieza(p, l, pieza_id, metal, piedra_uid, ratio, grabado=""):
    """Haces la pieza en el banco del taller: gasta el metal y la piedra; la calidad sale de tu mano y del juego de oído."""
    mot = motivo_hacer(p, pieza_id, metal, piedra_uid)
    if mot:
        p.app.son("error")
        p.decir(mot, True)
        return None
    d = estado(p)
    pd_def = pieza_def(pieza_id)
    d["metales"][metal] = int(d["metales"].get(metal, 0)) - int(round(_num(pd_def.get("gramos"), 5)))
    if d["metales"][metal] <= 0:
        d["metales"].pop(metal, None)
    piedra = None
    if piedra_uid is not None:
        piedra = next(x for x in d["piedras"] if x.get("uid") == piedra_uid)
        d["piedras"].remove(piedra)
    calidad = habilidad(p) * 0.6 + max(0.0, min(1.0, ratio)) * 40
    pz = nueva_pieza(p, pieza_id, metal, piedra, calidad, grabado=grabado, cert=certificado(p, l), origen="tuya")
    d["piezas"].append(pz)
    p.j.stats["joyas_hechas"] = p.j.stats.get("joyas_hechas", 0) + 1
    subir_habilidad(p, AJ("habilidad_pieza") * (1 + ratio))
    p.pasar_horas(AJ("pieza_horas"))
    p.son("vitrina", cat="interfaz")
    p.decir(quien_es(AJ.frase("frases_pieza_hecha", cosa=pieza_txt(pz), euros=pz["valor"], joyero=joyero_de(l))), True)
    return pz


# ====================================================================== el oficio: turnos en el taller
def motivo_taller(p):
    if p.online_activo():
        return tr("Jugando con amigos no se trabaja en el taller: el mundo se para mientras trabajas.")
    if p.j.estrellas:
        return tr("Con la policía buscándote, aquí no te dejan ni pasar al taller.")
    if p.mision:
        return tr("No puedes trabajar durante una misión.")
    if getattr(p, "trabajo", None):
        return tr("Termina antes el trabajo que tienes entre manos.")
    return ""


def encargo_cliente(p, rng=random):
    """Lo que pide hoy un cliente del taller, según tu mano: una pieza que puedas hacer, o la más sencilla."""
    hab = habilidad(p)
    vale = [x for x in PIEZAS if _num(x.get("habilidad"), 0) <= hab + 15] or sorted(PIEZAS, key=lambda x: _num(x.get("habilidad"), 0))[:1]
    pz = rng.choice(vale)
    m = rng.choice(metales())
    return pz, m


def turno_taller(p, pieza, metal, ratio):
    """Cobras el turno: la base y lo que suma la calidad, con tu rango del oficio. Sube la mano."""
    d = estado(p)
    d["hoy"]["taller"] = p.dia
    calidad = max(0.0, min(1.0, ratio * 0.7 + habilidad(p) / 100.0 * 0.3))
    euros = int((AJ("taller_paga") + AJ("taller_paga_calidad") * calidad) * p.mult_trabajo("joyero"))
    p.pasar_horas(AJ("taller_horas"))
    contenido.ingreso(p, "joyeria", euros)                         # en un servidor con los delitos en privado, se justifica
    p.dar_dinero(euros)
    p.j.stats["joyeria_turnos"] = p.j.stats.get("joyeria_turnos", 0) + 1
    p.servicio_hecho("joyero", tr("joyer[o|a]"))
    subir_habilidad(p, AJ("habilidad_turno") * (0.5 + ratio))
    encargo = tr("{pieza} de {metal} para un cliente, calidad {c}").format(pieza=pieza.get("un", pieza["nombre"]), metal=metal["nombre"], c=calidad_txt(calidad * 100))
    p.decir(AJ.frase("frases_turno", encargo=encargo, euros=euros) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)
    return euros


def turno_hecho_hoy(p):
    return estado(p)["hoy"].get("taller") == p.dia


# ====================================================================== encargos a la joyería
def precio_encargo(pieza_id, metal, piedra=None, de_la_casa=False, grabado=""):
    """Lo que cuesta encargar una pieza: la hechura del maestro, el metal y la piedra si la pone la casa, y el grabado."""
    d = pieza_def(pieza_id) or {}
    v = _num(d.get("hechura"), 100) * (0.5 + AJ("encargo_calidad") / 100.0) + valor_metal(metal, _num(d.get("gramos"), 5)) * AJ("metal_compra_pct") / 100.0
    if piedra and de_la_casa:
        v += valor_piedra(piedra, tallada=True) * AJ("compra_pct") / 100.0
    elif piedra and not piedra.get("tallada"):
        v += precio_talla(piedra)
    if grabado:
        v += AJ("grabado_precio")
    return int(max(1, v))


def encargar(p, l, pieza_id, metal, piedra_uid=None, piedra_casa=None, grabado=""):
    """Encargas una pieza: se paga ahora y se recoge en esta joyería pasados unos días."""
    d = estado(p)
    piedra = None
    if piedra_uid is not None:
        piedra = next((x for x in d["piedras"] if x.get("uid") == piedra_uid), None)
        if piedra is None:
            return None
    elif piedra_casa:
        piedra = piedra_de_la_casa(piedra_casa)
    euros = precio_encargo(pieza_id, metal, piedra, de_la_casa=piedra_uid is None, grabado=grabado)
    if not p.pagar(euros):
        return None
    if piedra_uid is not None:
        d["piedras"].remove(piedra)
    e = {"pieza": pieza_id, "metal": metal, "piedra": dict(piedra, tallada=True) if piedra else None, "grabado": str(grabado or "")[:40],
         "lugar": getattr(l, "id", ""), "listo": p.dia + AJ.entero("encargo_dias")}
    d["encargos"].append(e)
    p.son("caja", cat="interfaz", vol=0.5)
    p.decir(AJ.frase("frases_encargo", joyero=joyero_de(l), dias=AJ.entero("encargo_dias")), True)
    return e


def encargos_aqui(p, l):
    return [e for e in estado(p)["encargos"] if e.get("lugar") == getattr(l, "id", None)]


def recoger_encargos(p, l):
    """Recoges lo que esté listo en esta joyería. Devuelve las piezas."""
    d = estado(p)
    listas = [e for e in encargos_aqui(p, l) if int(e.get("listo", 0)) <= p.dia]
    out = []
    for e in listas:
        d["encargos"].remove(e)
        pz = nueva_pieza(p, e["pieza"], e["metal"], e.get("piedra"), AJ.entero("encargo_calidad"), grabado=e.get("grabado", ""), cert=certificado(p, l), origen="encargo")
        d["piezas"].append(pz)
        out.append(pz)
        p.son("vitrina", cat="interfaz")
        p.decir(AJ.frase("frases_encargo_listo", joyero=joyero_de(l), cosa=pieza_txt(pz)), True)
    return out


def grabar(p, uid, texto):
    pz = next((x for x in estado(p)["piezas"] if x.get("uid") == uid), None)
    texto = str(texto or "").strip()[:40]
    if pz is None or not texto:
        return False
    if not p.pagar(AJ.entero("grabado_precio")):
        return False
    pz["grabado"] = texto
    p.son("taller_carcel", cat="interfaz", vol=0.4)
    p.decir(tr("Te lo graban por dentro: «{g}».").format(g=texto), True)
    return True


# ====================================================================== las joyas en las relaciones
def afinidad_regalo(pz, pers):
    """Lo que acerca regalar esta pieza: según lo que vale, más si lleva su nombre grabado."""
    v = _num(pz.get("valor"), valor_pieza(pz))
    afin = AJ("regalo_base") * max(0.5, min(3.0, v / max(1.0, AJ("regalo_ref"))))
    if pz.get("grabado") and str(pers.get("nombre", "")).split(" ")[0].lower() in pz["grabado"].lower():
        afin += AJ("grabado_bonus")
    return int(round(min(AJ("regalo_max"), afin)))


def regalar(p, pid, pers, uid, mano=True):
    """Le regalas una pieza de tu joyero. Lo de un regalo al día lo mira quien llama (menus_adultos.py). Devuelve la afinidad,
    o None si ya no la tienes."""
    d = estado(p)
    pz = next((x for x in d["piezas"] if x.get("uid") == uid), None)
    if pz is None:
        return None
    d["piezas"].remove(pz)
    if hasattr(p, "sis"):
        p.sis.joyas.al_regalar(pid, pz)                          # la lleva puesta (joyas_puestas.py, 1.8.5)
    pdef = pieza_def(pz.get("pieza")) or {}
    afin = afinidad_regalo(pz, pers)
    if pers.get("regalo") in ("joya", "reloj") and pers.get("regalo") == pdef.get("regalo", "joya"):
        afin *= 2
    afin, gusto_txt = p.vs_regalo(pid, pers, pdef.get("regalo", "joya"), afin)
    if not mano:
        from . import encuentros
        afin = max(1, int(round(afin * encuentros.AJ("regalo_envio_pct") / 100.0)))
    p.sumar_afinidad(pid, afin)
    r = p.relacion(pid)
    r.setdefault("joyas", []).append(pieza_txt(pz, corto=True))
    p.j.stats["joyas_regaladas"] = p.j.stats.get("joyas_regaladas", 0) + 1
    if p.j.convive == pid:
        p.peticion_cumplida("regalo")
    p.son("regalo", cat="interfaz")
    txt = AJ.frase("frases_regalo", n=pers["nombre"], cosa=pieza_txt(pz, corto=True))
    if pz.get("grabado"):
        txt += " " + AJ.frase("frases_grabado_regalo", grabado=pz["grabado"])
    p.decir(txt + " " + tr("Ahora {a}.").format(a=p.afinidad_txt(r)), True)
    if gusto_txt:
        p.decir(gusto_txt)
    return afin


def piezas_de_uso(p, uso):
    return sorted((x for x in estado(p)["piezas"] if (pieza_def(x.get("pieza")) or {}).get("uso") == uso), key=lambda x: -int(x.get("valor", 0)))


def rebaja_pedida(p):
    """Cuánto rebaja el anillo de pedida la afinidad que hace falta para prometeros (honrado.py)."""
    return AJ("pedida_rebaja") if activo(p) and piezas_de_uso(p, "pedida") else 0


def al_prometerse(p, pers):
    """Os prometéis: si llevas un anillo de pedida, se lo pones. Devuelve la frase, o vacío."""
    if not activo(p):
        return ""
    anillos = piezas_de_uso(p, "pedida")
    if not anillos:
        return ""
    pz = anillos[0]
    estado(p)["piezas"].remove(pz)
    r = p.relacion(pers["id"])
    r.setdefault("joyas", []).append(pieza_txt(pz, corto=True))
    p.cambiar_animo(AJ("pedida_animo"))
    p.son("anillos", cat="interfaz", vol=0.7)
    return AJ.frase("frases_pedida", cosa=pieza_txt(pz, corto=True), n=pers["nombre"])


def al_casarse(p, pers):
    """En la boda: si llevas las alianzas, os las ponéis. Suma afinidad y prestigio."""
    if not activo(p):
        return ""
    al = piezas_de_uso(p, "boda")
    if not al:
        return ""
    pz = al[0]
    estado(p)["piezas"].remove(pz)
    r = p.relacion(pers["id"])
    r.setdefault("joyas", []).append(pieza_txt(pz, corto=True))
    p.sumar_afinidad(pers["id"], AJ.entero("boda_afinidad"))
    p.cambiar_ciudadania(AJ("boda_prestigio"))
    p.son("anillos", cat="interfaz")
    t = AJ.frase("frases_alianzas", cosa=pieza_txt(pz, corto=True), n=pers["nombre"])
    p.decir(t)
    return t


def al_heredar(p, quien, relevo, difunto):
    """En el relevo (vida_sigue.py): si las joyas son de quien sigue, se quedan y las grabadas son un recuerdo; si no, se van."""
    d = estado(p)
    if not d["piezas"]:
        return ""
    if quien and quien != relevo:
        d["piezas"] = []
        return AJ.frase("frases_herencia_otra", difunto=difunto, quien=p.vs_nombre_de(quien))
    for pz in d["piezas"]:
        if pz.get("grabado") and not pz.get("robada"):
            pz["recuerdo"] = difunto
    return AJ.frase("frases_herencia", difunto=difunto, cosas=lista_txt([pieza_txt(x, corto=True) for x in d["piezas"][:4]]))


# ====================================================================== el atraco y lo robado
def preparar_atraco(p, l, m):
    """El atraco a una joyería (atracos.atracar_local): los guardias y la búsqueda según la seguridad, la caja en
    dinero (poca) y, al despistar a la policía, las piezas de las vitrinas a tu joyero."""
    if not activo(p) or getattr(l, "tipo", None) != TIPO:
        return
    s = nivel_seguridad(p, l)
    guardias = AJ.entero("guardias_s%d" % s)
    busqueda = max(1, min(5, AJ.entero("busqueda_s%d" % s)))
    for paso in m.get("pasos", []):
        if paso.get("tipo") == "eliminar" and paso.get("enemigos"):
            for g in paso["enemigos"]:
                if isinstance(g, dict) and "n" in g:
                    g["n"] = guardias
                    if s >= 3:
                        g["clase"] = "vigilante_armado"
        elif paso.get("tipo") == "policia":
            paso["nivel"] = busqueda
    r = m.setdefault("recompensa", {})
    r["dinero"] = int(int(r.get("dinero", 0)) * AJ("atraco_caja_pct") / 100.0)
    antes = m.get("al_completar")
    n = AJ.entero("piezas_s%d" % s)

    def hecho():
        if callable(antes):
            antes()
        botin_atraco(p, l, n)
    m["al_completar"] = hecho


def botin_atraco(p, l, n, rng=random):
    """Las piezas de las vitrinas, robadas: con el número de certificado de la joyería, que las delata."""
    d = estado(p)
    out = []
    for _ in range(max(0, int(n))):
        pdef = rng.choice(PIEZAS)
        m = rng.choice(metales())
        piedra = piedra_de_la_casa(rng.choice(piedras_def())["id"]) if pdef.get("piedra") and piedras_def() and rng.random() < 0.7 else None
        pz = nueva_pieza(p, pdef["id"], m["id"], piedra, rng.randint(55, 90), cert=certificado(p, l), robada=True, origen=getattr(l, "id", ""))
        d["piezas"].append(pz)
        out.append(pz)
    p.j.stats["joyerias_atracadas"] = p.j.stats.get("joyerias_atracadas", 0) + 1
    p.son("vitrina", cat="interfaz")
    p.decir(AJ.frase("frases_atraco", n=len(out), joyeria=getattr(l, "nombre", "")))
    return out


def robadas(p):
    return [x for x in estado(p)["piezas"] if x.get("robada")]


def precio_perista(p, pz, l=None):
    """Lo que paga el perista de una casa de empeños: un tanto del valor y, con el mercado negro, el precio del barrio hoy."""
    f = 1.0
    try:
        from . import tactica
        if l is not None and tactica.activo(p) and getattr(l, "mapa", None) == p.mundo.id:
            f = p.factor_barrio(p.mundo.barrio(l.x, l.y)["id"])
    except Exception:
        f = 1.0
    return max(1, int(_num(pz.get("valor"), valor_pieza(pz)) * AJ("perista_pct") / 100.0 * f))


def vender_perista(p, l, uid, rng=random):
    """Vendes una pieza robada en la casa de empeños. Puede acabar en una investigación por receptación."""
    d = estado(p)
    pz = next((x for x in d["piezas"] if x.get("uid") == uid and x.get("robada")), None)
    if pz is None:
        return 0
    euros = precio_perista(p, pz, l)
    d["piezas"].remove(pz)
    p.hon_negro(euros)                                           # dinero que no puedes justificar (honrado.py)
    contenido.ingreso(p, "joyeria", euros)                         # en un servidor con los delitos en privado, se justifica
    p.dar_dinero(euros)
    p.son("receptador", cat="interfaz", vol=0.6)
    p.decir(AJ.frase("frases_perista", euros=euros, cosa=pieza_txt(pz, corto=True)), True)
    if rng.random() < prob_investigacion(p):
        origen = p.lug(pz.get("origen")) if pz.get("origen") else None
        p.decir(AJ.frase("frases_investigacion", joyeria=origen.nombre if origen is not None else tr("la joyería")))
        p.delito(AJ("receptacion_puntos"), tr("receptación de joyas robadas"), denuncia=True)
    return euros


def requisar(p):
    """Al detenerte, la policía se queda con las joyas robadas (mochila.moc_requisar). Devuelve cuántas."""
    d = getattr(p.j, "joyeria", None)
    if not isinstance(d, dict) or not d.get("piezas"):
        return 0
    n = len([x for x in d["piezas"] if x.get("robada")])
    d["piezas"] = [x for x in d["piezas"] if not x.get("robada")]
    return n


# ====================================================================== Opciones
def opciones(lista_p, si_no, D):
    """Las entradas de la joyería en la sección «Golpes, oficios y encargos» de Opciones (golpes_oficios.opciones)."""
    servidor = tr("En un servidor en línea no hay joyería.")
    return [
        lista_p("joyeria", tr("Joyería, oro y piedras preciosas"),
                {"normal": tr("normal"), "generosa": tr("generosa, más hallazgos y la mano sube el doble"), "exigente": tr("exigente, menos hallazgos y la mano sube la mitad"),
                 "no": tr("no")},
                tr("La cadena de la mina a la venta. Al acabar un turno entero en la mina de Monteferro, a veces sale oro, plata o una piedra en bruto: diamante, rubí, esmeralda "
                   "o zafiro, con sus quilates y su calidad. En la Joyería Brillante de Las Torres el tasador dice lo que vale; se vende, se compran joyas con su certificado, "
                   "se encargan con un grabado y se recogen a los pocos días, se tallan las piedras y se trabaja de joyero o joyera en el taller, con un juego de oído al compás: "
                   "tu mano sube, y con ella el valor de lo que haces. Las joyas se regalan desde la ficha de cada persona, en Regalo; el anillo de pedida ayuda a que tu pareja "
                   "diga que sí al prometeros y las alianzas se ponen en la boda; en el testamento dices quién hereda tus joyas. La joyería se puede atracar, con mucha búsqueda, "
                   "y lo robado se vende al perista de una casa de empeños. Con normal, que es lo de serie, como se ha dicho; con generosa, el doble de hallazgos y la mano sube el "
                   "doble; con exigente, la mitad; con no, no hay nada de esto y la joyería solo se ve por fuera. ") + servidor),
        lista_p("joyeria_seguridad", tr("Seguridad de las joyerías"),
                {"normal": tr("la de cada joyería"), "baja": tr("baja, menos guardias"), "alta": tr("alta, más guardias y más búsqueda")},
                tr("Cada joyería tiene su nivel de seguridad, de 1 a 3: cuántos guardias hay al atracarla, cuántas piezas te llevas y la búsqueda, de cuatro o cinco estrellas. "
                   "Con la de cada joyería, que es lo de serie, la de los datos; con baja, un nivel menos; con alta, un nivel más. ") + servidor,
                depende=D("joyeria", cuando=lambda c: c["joyeria"] != "no")),
        lista_p("joyeria_investigacion", tr("La policía investiga las joyas robadas"),
                {"normal": tr("normal"), "poca": tr("poco"), "mucha": tr("mucho"), "nunca": tr("nunca")},
                tr("Cada vez que vendes una joya robada al perista, la policía puede tirar del hilo y buscarte por receptación; y si la intentas vender o tasar en una joyería, "
                   "pueden llamar a la policía. Con normal, que es lo de serie, la probabilidad de los datos; con poco, la mitad; con mucho, el doble; con nunca, no investiga. "
                   "Si te detienen, las joyas robadas se quedan en comisaría siempre. ") + servidor,
                depende=D("joyeria", cuando=lambda c: c["joyeria"] != "no")),
    ]
