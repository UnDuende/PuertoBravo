"""Más formas de trabajar de mecánico y dejar las herramientas (issue 89, versión 1.8.4; talleres.py y menus_taller.py).

El oficio de mecánico de la issue 72 era un turno fijo al día. Desde esta versión, además:

- Elegir la duración: medio turno (menos coches y media paga, no cuenta para el contrato), el turno de siempre, y al acabar
  los coches, horas extra (la O): un coche más, pagado aparte, si no estás demasiado cansado o cansada.
- Turno de noche y guardias: algunos talleres abren de noche, con menos coches, mejor paga y averías urgentes; y con la
  grúa, de noche, salen más coches averiados y se cobra el plus de guardia.
- Trabajos sueltos: preguntar en un taller si hay algo; un coche, sin turno, cobrado por trabajo.
- Mecánico o mecánica a domicilio: con tu caja de herramientas y una furgoneta, te llaman al móvil (un coche que no
  arranca en un aparcamiento, una batería en la carretera de la playa, un tractor atascado en el barro). Vas, y allí lo
  arreglas solo con lo que llevas en tu caja.
- Chapuzas para los vecinos: más barato y en mano. Hechas bien dan prestigio; si la fastidias, se sabe.
- Dejar las herramientas: la G la devuelve a su sitio (o a tu caja), la B la deja en el banco o el carrito, junto al coche,
  y la coge de allí; al coger otra en la estantería, la que llevabas se queda en el banco. Al acabar, el jefe revisa: lo
  que se ha quedado fuera baja la nota, lo que se ha ido dentro de un motor se descuenta de la paga, y el orden da un plus.
  A domicilio, lo que te dejas en el suelo se pierde.
- Tu caja de herramientas: se compra en cualquier taller, cada herramienta en su gama; se gasta con el uso, se rompe o se
  pierde, y las mejores ahorran tiempo.

Todo se ajusta en Opciones, en la sección del oficio de mecánico. En un servidor en línea todo funciona: lo que se cobra
va al servidor como un encargo repetible, que reconoce con su tope, como la prima del turno. Los números, las frases, las
llamadas, las chapuzas y la caja están en talleres.json (mecanico_mas, llamadas_mecanico, chapuzas_mecanico y
caja_mecanico); las averías de fuera del taller, en averias_taller, con las clases «domicilio» y «campo».
"""
import math
import random

from .i18n import tr
from . import presente_pausa, taller_pistas as TP
from .ajustes import Ajustes

AJ = Ajustes("mecanico_mas", {
    # medio turno, noche, horas extra y la guardia de la grúa
    "medio_coches": 2, "medio_pct": 50, "noche_coches_min": 1, "noche_coches_max": 2, "noche_pct": 160, "urgente_pct": 45, "urgente_paciencia": 45,
    "urgente_prima": 30, "extra_coches": 1, "extra_paga": 40, "cansancio_hora": 8, "cansancio_sueno": 40, "cansancio_max": 85,
    "guardia_averia_pct": 80, "guardia_pct": 150,
    # trabajos sueltos
    "suelto_prob": 70, "suelto_noche_prob": 30, "sueltos_dia": 3, "suelto_pct": 35, "suelto_min": 20,
    # a domicilio
    "domicilio_prob": 18, "domicilio_desde": 8, "domicilio_hasta": 21, "domicilio_max": 2, "domicilio_horas": 3, "urgente_mas_pct": 40,
    "llegar_metros": 14, "furgoneta_metros": 35, "mecanica_min": 5, "caja_min": 2, "mal_pct": 50,
    # chapuzas
    "chapuza_prob": 10, "chapuza_max": 2, "chapuza_horas": 30, "prestigio_bien": 1.5, "prestigio_mal": 3, "fama_bien": 4, "fama_mal": 10,
    # el orden y la caja
    "orden_fuera": 4, "orden_olvidada": 15, "orden_pillada": 6, "olvido_pct": 25, "pillar_pct": 50, "orden_plus": 10, "precio_herramienta": 40,
    "desgaste_aviso": 20,
}, {
    "talleres_noche": ["chispas", "costa"],
    "modelos_furgoneta": ["furgoneta", "pickup"],
    "vecinos": ["Remedios|m", "Anselmo|h"],
    "banco_taller": [tr("el banco de trabajo")],
    "banco_fuera": [tr("el suelo, junto al coche")],
    "frases_medio_inicio": [tr("Hoy solo echas medio turno en {taller}.")],
    "frases_noche_inicio": [tr("Turno de noche en {taller}.")],
    "frases_urgente": [tr("¡Es urgente! Tiene que estar arreglado cuanto antes.")],
    "frases_extra_si": [tr("{jefe}: «¿Te quedas a uno más? Te lo pago aparte».")],
    "frases_extra_cansado": [tr("Estás reventad[o|a]: hoy no das para horas extra.")],
    "frases_extra_hay": [tr("Ya no quedan coches del turno. Si aún tienes fuerzas, puedes quedarte a hacer horas extra: tecla O.")],
    "frases_suelto_si": [tr("{jefe}: «Justo tengo uno. Te lo pago por trabajo».")],
    "frases_suelto_no": [tr("{jefe}: «Hoy no tengo nada suelto».")],
    "frases_orden_bien": [tr("{jefe} mira el banco: todo en su sitio. Te da {euros} de más.")],
    "frases_orden_fuera": [tr("{jefe} resopla: «{lista}. Cada cosa en su sitio»." )],
    "frases_orden_perdida": [tr("{jefe}: «Falta {lista}. Te lo descuento: {euros}».")],
    "frases_olvido_pillado": [tr("Al arrancar suena un traqueteo metálico: te habías dejado {herramienta} dentro del motor. La sacas.")],
    "frases_olvido_perdido": [tr("{herramienta} se ha ido dentro del motor del coche que acabas de entregar.")],
    "frases_mirar_vano_nada": [tr("Repasas el vano del motor: no te dejas nada dentro.")],
    "frases_mirar_vano_algo": [tr("Repasas el vano del motor: ¡ahí está {herramienta}! La sacas.")],
    "frases_devolver": [tr("Devuelves {herramienta} a {sitio}.")],
    "frases_devolver_caja": [tr("Guardas {herramienta} en tu caja.")],
    "frases_banco_dejar": [tr("Dejas {herramienta} en {banco}.")],
    "frases_banco_coger": [tr("Coges {herramienta} de {banco}.")],
    "frases_llamada": [tr("Suena el móvil. {cliente}: «{pide}»")],
    "frases_domicilio_aceptar": [tr("Le dices a {cliente} que vas para allá.")],
    "frases_domicilio_llegas": [tr("Llegas con tu furgoneta. {cliente} te espera junto a su vehículo.")],
    "frases_sin_furgoneta": [tr("Aquí no tienes tu furgoneta: sin ella no llevas la caja ni las piezas. Vale {vehiculos}; una grúa o un coche, no. Vuelve y aparca a menos de {metros} metros.")],
    "frases_bajate": [tr("Ya estás. Bájate y acércate al coche.")],
    "frases_domicilio_caduca": [tr("{cliente}: «Al final ha venido la grúa. Gracias de todos modos».")],
    "frases_domicilio_fin": [tr("{cliente} te paga {euros}. Son las {hora}.")],
    "frases_domicilio_mal": [tr("{cliente} paga a regañadientes: {euros}. Son las {hora}.")],
    "frases_domicilio_nada": [tr("Te vas sin arreglarlo y sin cobrar. Son las {hora}.")],
    "frases_herramientas_suelo": [tr("Te dejas en el suelo {lista}. B para recogerlas, o Intro otra vez para irte sin ellas.")],
    "frases_perdidas_suelo": [tr("Te has dejado en el suelo {lista}: ya no la verás más.")],
    "frases_chapuza_aviso": [tr("Te escribe {vecino}: «{pide}»")],
    "frases_chapuza_aceptar": [tr("Le dices a {vecino} que te pasas por su casa.")],
    "frases_chapuza_llegas": [tr("{vecino} te abre el garaje: «Ahí lo tienes».")],
    "frases_chapuza_bien": [tr("{vecino} te da {euros} en mano: «Eres un sol».")],
    "frases_chapuza_mal": [tr("{vecino} mira el coche con cara larga.")],
    "frases_chapuza_se_sabe": [tr("Al día siguiente, medio barrio sabe que a {vecino} le dejaste el coche peor que estaba.")],
    "frases_chapuza_caduca": [tr("{vecino}: «Al final lo he llevado al taller»." )],
    "frases_herramienta_gastada": [tr("{herramienta} está muy gastada: no aguantará mucho más. En cualquier taller, en Tu caja de herramientas, compras otra que la sustituye.")],
    "frases_herramienta_rota": [tr("¡Crac! {herramienta} se ha roto. En cualquier taller, en Tu caja de herramientas, compras otra.")],
    "frases_caja_comprar": [tr("Compras {herramienta} para tu caja por {euros}.")],
    "contento_domicilio": [tr("«¡Qué alivio! Me has salvado el día».")],
    "enfado_domicilio": [tr("«Para esto, mejor llamo a la grúa»." )],
}, cero=("noche_coches_min", "urgente_pct", "urgente_prima", "extra_coches", "extra_paga", "cansancio_hora", "cansancio_sueno", "guardia_averia_pct",
         "suelto_prob", "suelto_noche_prob", "sueltos_dia", "suelto_min", "domicilio_prob", "domicilio_desde", "urgente_mas_pct", "mecanica_min", "caja_min",
         "mal_pct", "chapuza_prob", "prestigio_bien", "prestigio_mal", "fama_bien", "fama_mal", "orden_fuera", "orden_olvidada", "orden_pillada",
         "olvido_pct", "pillar_pct", "orden_plus", "precio_herramienta", "desgaste_aviso"))

APARTE = ("suelto_taller", "domicilio", "chapuza")         # lo que no es un turno: se cobra aparte (terminar_aparte)
FORMAS = ("todas", "de_dia", "solo_turno")
FRECUENCIA = {"normal": 1.0, "a_menudo": 2.0, "pocas": 0.4, "nunca": 0.0}
ORDEN = {"normal": 1.0, "estricto": 1.6, "relajado": 0.5, "no": 0.0}
DESGASTE = {"normal": 1.0, "rapido": 2.0, "lento": 0.5, "no": 0.0}

# ---------------------------------------------------------------------- lo de serie, por si faltan los datos
LLAMADAS_SERIE = [{"id": "no_arranca", "titulo": tr("Un coche que no arranca"), "pide": tr("El coche no arranca y estoy en {lugar}. ¿Puedes venir?"),
                   "donde": ["tienda", "comida", "casa"], "averias": ["bateria_descargada"], "pago_min": 50, "pago_max": 90}]
CHAPUZAS_SERIE = [{"id": "luz", "titulo": tr("Una luz que no va"), "pide": tr("No me va una luz de atrás. ¿Me lo miras?"), "averias": ["bombilla"],
                   "pago_min": 8, "pago_max": 15}]
CAJA_SERIE = [{"id": "carraca_sencilla", "herramienta": "carraca", "nombre": tr("Una carraca con su juego de vasos"), "gama": tr("sencilla"), "precio": 35,
               "ahorro": 0, "aguante": 50}]

LLAMADAS = []
CHAPUZAS = []
CAJA = []


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def configurar(datos):
    LLAMADAS[:] = [_encargo(d) for d in (datos.get("llamadas_mecanico") or LLAMADAS_SERIE) if isinstance(d, dict) and d.get("id") and _textos(d.get("averias"))]
    CHAPUZAS[:] = [_encargo(d) for d in (datos.get("chapuzas_mecanico") or CHAPUZAS_SERIE) if isinstance(d, dict) and d.get("id") and _textos(d.get("averias"))]
    CAJA[:] = []
    for d in datos.get("caja_mecanico") or CAJA_SERIE:
        if isinstance(d, dict) and d.get("id") and d.get("nombre") and (d.get("herramienta") or d.get("maquina")):
            CAJA.append({"id": str(d["id"]), "herramienta": str(d.get("herramienta") or ""), "maquina": str(d.get("maquina") or ""), "nombre": str(d["nombre"]),
                         "gama": str(d.get("gama") or ""), "precio": max(0, int(_num(d.get("precio"), 30))), "ahorro": max(0.0, min(80.0, _num(d.get("ahorro"), 0))),
                         "aguante": max(1, int(_num(d.get("aguante"), 50)))})


def _encargo(d):
    a, b = sorted((max(0, int(_num(d.get("pago_min"), 40))), max(0, int(_num(d.get("pago_max"), 80)))))
    return {"id": str(d["id"]), "titulo": str(d.get("titulo") or d["id"]), "pide": str(d.get("pide") or ""), "averias": _textos(d.get("averias")),
            "ids": _textos(d.get("ids")), "donde": _textos(d.get("donde")), "mapas": _textos(d.get("mapas")),
            "vehiculo": "tractor" if d.get("vehiculo") == "tractor" else "coche", "pago_min": a, "pago_max": b,
            "urgente": bool(d.get("urgente")), "noche": bool(d.get("noche"))}


# ====================================================================== utilidades
def _T():
    from . import talleres
    return talleres


def euros(n):
    return _T().euros(n)


def quien(linea):
    n, _, g = str(linea).partition("|")
    return {"nombre": n.strip() or tr("Un vecino"), "genero": "m" if g.strip() == "m" else "h"}


def huecos(texto, q=None, **kw):
    from .familia import huecos as _h
    return _h(texto, q, **kw)


def lista_txt(cosas):
    from .golpes_comun import lista_txt as lt
    return lt(cosas)


def ahora(p):
    return p.dia * 1440 + p.reloj


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError):
        return serie


def formas(p):
    v = _cfg(p, "taller_formas", "todas")
    return v if v in FORMAS else "todas"


def activo(p):
    """¿Hay más formas que el turno de siempre? Con el oficio de mecánico y la opción que no las quita."""
    return _T().activo(p) and formas(p) != "solo_turno"


def noche_activa(p):
    return activo(p) and formas(p) == "todas"


def f_orden(p):
    return ORDEN.get(_cfg(p, "taller_orden", "normal"), 1.0) if _T().activo(p) else 0.0


def f_desgaste(p):
    return DESGASTE.get(_cfg(p, "taller_desgaste", "normal"), 1.0)


def es_noche(p):
    return p.tal_es_noche()


def estado(p):
    """Lo de esta versión, guardado en j.talleres["mas"]: tu caja, las llamadas y chapuzas, lo que tienes entre manos y los
    trabajos sueltos de hoy. Una partida anterior no lo tiene: se pone con sus valores de serie."""
    d = p.tal()
    e = d.get("mas")
    if not isinstance(e, dict):
        e = d["mas"] = {}
    e.setdefault("caja", {})
    e.setdefault("ofertas", [])
    e.setdefault("actual", None)
    e.setdefault("domicilios", 0)
    e.setdefault("chapuzas", 0)
    e.setdefault("fama", 50.0)                 # lo que se dice de ti como manitas entre los vecinos
    e.setdefault("sueltos", {"dia": -1, "n": 0, "hay": {}})
    e.setdefault("t_hora", -1)
    return e


def cansancio(p, t=None):
    """De 0 a 100 (o más): las horas que llevas en el turno, el sueño con la vida realista y la salud que te falta."""
    c = (t.minutos / 60.0 * AJ("cansancio_hora")) if t is not None else 0.0
    if p.vida_realista():
        c += float(getattr(p.j, "sueno", 0.0)) * AJ("cansancio_sueno") / 100.0
    c += max(0.0, 60.0 - float(p.j.salud)) * 0.5
    return c


# ====================================================================== tu caja de herramientas
def caja(p):
    return estado(p)["caja"]


def entrada_caja(ident):
    return next((x for x in CAJA if x["id"] == ident), None)


def clave_caja(x):
    return x["herramienta"] or "maq:" + x["maquina"]


def en_caja(p, hid):
    return hid in caja(p)


def herramientas_caja(p):
    return [h for h in _T().HERRAMIENTAS if h["id"] in caja(p)]


def maquinas_caja(p):
    return [k[4:] for k in caja(p) if k.startswith("maq:")]


def quitar_de_caja(p, hid):
    caja(p).pop(hid, None)


def precio_herramienta(hid):
    precios = [x["precio"] for x in CAJA if x["herramienta"] == hid]
    return min(precios) if precios else AJ.entero("precio_herramienta")


def comprar(p, x):
    """Compras una herramienta para tu caja: si ya tenías esa, la nueva la sustituye."""
    if not p.pagar(x["precio"]):
        return ""
    caja(p)[clave_caja(x)] = {"id": x["id"], "usos": float(x["aguante"])}
    p.son("herramienta_guardar", cat="interfaz", vol=0.7)
    return AJ.frase("frases_caja_comprar", herramienta=x["nombre"][:1].lower() + x["nombre"][1:], euros=euros(x["precio"]))


def caja_txt(p):
    c = caja(p)
    if not c:
        return tr("Tu caja de herramientas está vacía.")
    partes = []
    for k, v in c.items():
        x = entrada_caja(v.get("id"))
        if x is None:
            continue
        pct = int(round(100.0 * float(v.get("usos", 0)) / max(1, x["aguante"])))
        partes.append(tr("{n}, al {pct} por ciento").format(n=x["nombre"][:1].lower() + x["nombre"][1:], pct=pct) if not x["maquina"] else x["nombre"][:1].lower() + x["nombre"][1:])
    return tr("En tu caja: {lista}.").format(lista=lista_txt(partes)) if partes else tr("Tu caja de herramientas está vacía.")


def menu_caja(p):
    """Comprar herramientas para tu caja, en cualquier taller."""
    from .menus import Menu, Opcion
    app = p.app

    def compra(x):
        def f():
            t = comprar(p, x)
            if t:
                app.decir(t, True)
                m.refrescar(False)
        return f

    def ops():
        lista = [Opcion(lambda: caja_txt(p), ayuda=tr("Lo que llevas en tu caja y lo que le queda a cada herramienta antes de romperse."))]
        for x in CAJA:
            h = _T().herramienta(x["herramienta"]) if x["herramienta"] else None
            tiene = caja(p).get(clave_caja(x))
            ya = tiene is not None and tiene.get("id") == x["id"]
            para = (tr("para {para}").format(para=h["para"]) if h and h["para"] else "")
            texto = tr("{n}, gama {g}: {euros}").format(n=x["nombre"], g=x["gama"], euros=euros(x["precio"])) + (tr(". Ya la tienes") if ya else "")
            ayuda = " ".join(s for s in (_may(para) + "." if para else "",
                                          tr("Ahorra un {n} por ciento del tiempo de cada paso.").format(n=int(x["ahorro"])) if x["ahorro"] else tr("No ahorra tiempo."),
                                          tr("Aguanta unos {n} usos.").format(n=x["aguante"]) if not x["maquina"] else tr("Te deja usar la diagnosis fuera del taller."),
                                          tr("Si ya tienes otra de lo mismo, la sustituye.")) if s)
            lista.append(Opcion(texto, compra(x), callado=True, ayuda=ayuda))
        return lista
    m = Menu(app, tr("Tu caja de herramientas"), ops, intro=tr("Para trabajar a domicilio y en las chapuzas solo tienes lo que llevas en tu caja. Intro compra"))
    app.abrir(m)
    return m


def _may(t):
    t = str(t).lstrip()
    return t[:1].upper() + t[1:]


def _de_caja(t):
    """¿Las herramientas de este trabajo salen de tu caja (a domicilio, en una chapuza o en tu taller)?"""
    return getattr(t, "con_caja", False) or t.propio is not None


def factor_tiempo(t, hid):
    """Lo que tarda un paso con esa herramienta: una buena de tu caja ahorra tiempo."""
    if not _de_caja(t):
        return 1.0
    v = caja(t.p).get(hid)
    x = entrada_caja(v.get("id")) if v else None
    return 1.0 - (x["ahorro"] / 100.0 if x else 0.0)


def uso(t, hid):
    """Un paso hecho con una herramienta de tu caja la gasta. Devuelve el aviso, si lo hay."""
    if not _de_caja(t):
        return ""
    f = f_desgaste(t.p)
    v = caja(t.p).get(hid)
    x = entrada_caja(v.get("id")) if v else None
    if not f or x is None:
        return ""
    v["usos"] = float(v.get("usos", x["aguante"])) - f
    nombre = _T().herramienta(hid)["nombre"] if _T().herramienta(hid) else x["nombre"]
    if v["usos"] <= 0:
        quitar_de_caja(t.p, hid)
        t.p.son("error", cat="interfaz")
        if t.mano == hid:
            t.mano = None
        return AJ.frase("frases_herramienta_rota", herramienta=nombre)
    if v["usos"] <= x["aguante"] * AJ("desgaste_aviso") / 100.0 and not v.get("avisado"):
        v["avisado"] = True
        return AJ.frase("frases_herramienta_gastada", herramienta=nombre)
    return ""


# ====================================================================== dejar las herramientas
def banco_nombre(t):
    fuera = t.modo in ("domicilio", "chapuza")
    lista = AJ.lista("banco_fuera" if fuera else "banco_taller") or [tr("el banco de trabajo")]
    if not getattr(t, "_banco_nombre", ""):
        t._banco_nombre = t.rng.choice(lista)
    return t._banco_nombre


def _nombre(hid):
    h = _T().herramienta(hid)
    return h["nombre"].lower() if h else str(hid)


def etiqueta_estante(t, h):
    """Cómo se dice cada herramienta en la estantería (o en tu caja): la que está en el banco o en tu mano, se dice."""
    base = tr("{nombre}, para {para}").format(nombre=h["nombre"], para=h["para"]) if h["para"] else h["nombre"]
    base += TP.marca(t, h)                                   # la que pide el trabajo de ahora (issue 133)
    if h["id"] == t.mano:
        return base + tr(": la llevas en la mano")
    if h["id"] in t.banco:
        return base + tr(": está en {banco}").format(banco=banco_nombre(t))
    if _de_caja(t) and h["id"] in caja(t.p):
        v = caja(t.p)[h["id"]]
        x = entrada_caja(v.get("id"))
        if x:
            return base + tr(", al {n} por ciento").format(n=int(round(100.0 * float(v.get("usos", 0)) / max(1, x["aguante"]))))
    return base


def al_coger(t, hid):
    """Coges una herramienta: la que llevabas se queda en el banco (o en el suelo), y si la que coges estaba allí, sale de
    allí, más deprisa. Devuelve (frase de antes, si estaba en el banco)."""
    antes = ""
    if t.mano and t.mano != hid:
        if f_orden(t.p):
            t.banco.append(t.mano)
            t.p.son("herramienta_banco", cat="interfaz", vol=0.5)
            antes = AJ.frase("frases_banco_dejar", herramienta=_nombre(t.mano), banco=banco_nombre(t)) + " "
        t.mano = None
    del_banco = hid in t.banco
    if del_banco:
        t.banco.remove(hid)
    t.usadas += 1
    return antes, del_banco


def soltar(t):
    """Al entregar un coche o dejarlo, lo que llevas en la mano se queda en el banco (o en el suelo, a domicilio)."""
    if not t.mano:
        return ""
    hid = t.mano
    t.mano = None
    if not f_orden(t.p):
        return ""
    t.banco.append(hid)
    t.p.son("herramienta_banco", cat="interfaz", vol=0.4)
    return AJ.frase("frases_banco_dejar", herramienta=_nombre(hid), banco=banco_nombre(t))


def devolver(t, hid=None):
    """La G: devuelves a su sitio (o a tu caja) lo que llevas en la mano; con las manos vacías, lo último del banco."""
    p = t.p
    if hid is None:
        hid = t.mano or (t.banco[-1] if t.banco else None)
    if hid is None:
        p.app.son("menu_borde")
        return tr("No llevas nada en la mano y no hay nada fuera de su sitio.")
    if hid == t.mano:
        t.mano = None
    elif hid in t.banco:
        t.banco.remove(hid)
    else:
        return ""
    t.gastar(1)
    p.son("herramienta_guardar", cat="interfaz", vol=0.7)
    h = _T().herramienta(hid)
    if _de_caja(t) and t.propio is None:
        return AJ.frase("frases_devolver_caja", herramienta=_nombre(hid))
    return AJ.frase("frases_devolver", herramienta=_nombre(hid), sitio=(h or {}).get("sitio") or tr("su sitio"))


def dejar_banco(t):
    if not t.mano:
        t.p.app.son("menu_borde")
        return tr("No llevas nada en la mano.")
    hid = t.mano
    t.mano = None
    t.banco.append(hid)
    t.gastar(0.5)
    t.p.son("herramienta_banco", cat="interfaz", vol=0.6)
    return AJ.frase("frases_banco_dejar", herramienta=_nombre(hid), banco=banco_nombre(t))


def coger_banco(t, hid):
    if hid not in t.banco:
        return ""
    antes, _ = al_coger(t, hid)
    t.mano = hid
    t.gastar(1)
    h = _T().herramienta(hid)
    t.son((h or {}).get("sonido") or "", vol=0.5)
    return antes + AJ.frase("frases_banco_coger", herramienta=_nombre(hid), banco=banco_nombre(t))


def banco_txt(t):
    partes = []
    partes.append(tr("En la mano, {h}.").format(h=_nombre(t.mano)) if t.mano else tr("No llevas nada en la mano."))
    if t.banco:
        partes.append(tr("En {banco}: {lista}.").format(banco=banco_nombre(t), lista=lista_txt([_nombre(h) for h in t.banco])))
    return " ".join(partes)


def menu_banco(pant):
    """La B: dejar en el banco lo que llevas, o coger o devolver a su sitio lo que hay en él."""
    t = pant.turno
    ops = []
    if t.mano:
        ops.append(("dejar", tr("Dejar en {banco} lo que llevas: {h}").format(banco=banco_nombre(t), h=_nombre(t.mano)),
                    tr("Se queda a mano para el paso siguiente. Al acabar, lo que esté fuera de su sitio cuenta en contra.")))
    for hid in list(t.banco):
        ops.append(("coger:" + hid, tr("Coger {h}").format(h=_nombre(hid)), tr("Más deprisa que ir a la estantería.")))
        ops.append(("guardar:" + hid, tr("Devolver {h} a su sitio").format(h=_nombre(hid)), tr("Cada cosa en su sitio: así no se pierde.")))
    if not ops:
        pant.app.son("menu_borde")
        return pant.decir(tr("No llevas nada en la mano y en {banco} no hay nada.").format(banco=banco_nombre(t)))

    def hacer(clave):
        if clave == "dejar":
            return dejar_banco(t)
        que, _, hid = clave.partition(":")
        return coger_banco(t, hid) if que == "coger" else devolver(t, hid)
    return pant._elegir(_may(banco_nombre(t)) + ". " + banco_txt(t), ops, hacer)


# ---------------------------------------------------------------------- lo que se olvida dentro de un motor
def al_montar(t):
    """Al acabar de montar, con herramientas en el banco, alguna puede quedarse dentro del vano del motor."""
    c = t.coche
    f = f_orden(t.p)
    if not f or not c or c.get("red") or not t.banco or t.olvidada:
        return ""
    if t.rng.random() * 100 < AJ("olvido_pct") * f:
        hid = t.rng.choice(t.banco)
        t.banco.remove(hid)
        t.olvidada = hid
    return ""


def pista_probar(t):
    return " " + tr("Antes, con el 4 puedes repasar el vano del motor por si te dejas algo dentro.") if f_orden(t.p) else ""


def mirar_vano(t):
    t.gastar(_T().AJ("min_vista"))
    if t.olvidada:
        hid = t.olvidada
        t.olvidada = None
        t.banco.append(hid)
        t.p.son("herramienta_banco", cat="interfaz", vol=0.6)
        return AJ.frase("frases_mirar_vano_algo", herramienta=_nombre(hid))
    return AJ.frase("frases_mirar_vano_nada")


def al_probar(t):
    """Al probarlo para entregarlo, lo que te dejaste dentro traquetea: con mano lo pillas a tiempo (baja algo la nota);
    si no, se va con el coche (baja mucho, y la herramienta se pierde). Devuelve (antes, después)."""
    hid = t.olvidada
    if not hid:
        return "", ""
    t.olvidada = None
    c = t.coche
    f = f_orden(t.p) or 1.0
    t.p.son("herramienta_suelta", cat="interfaz", vol=0.8)
    if t.rng.random() * 100 < AJ("pillar_pct") + t.p.tal_mecanica() / 2.0:
        c["nota"] -= AJ("orden_pillada") * f
        t.banco.append(hid)
        return AJ.frase("frases_olvido_pillado", herramienta=_nombre(hid)), ""
    c["nota"] -= AJ("orden_olvidada") * f
    t.perdidas.append(hid)
    if _de_caja(t):
        quitar_de_caja(t.p, hid)
    return "", _may(AJ.frase("frases_olvido_perdido", herramienta=_nombre(hid)))


# ====================================================================== cada coche
def al_llegar(t, c):
    """Entra un coche: de noche puede ser urgente; tras el turno, es de horas extra; a domicilio, urgente si lo era el aviso."""
    if t.extra and t.atendidos >= t.n_base:
        c["extra"] = True
    of = getattr(t, "oferta", None)
    if (t.modo == "noche" and t.rng.random() * 100 < AJ("urgente_pct")) or (of and of.get("urgente")):
        c["urgente"] = True
        c["paciencia"] = min(float(c["paciencia"]), AJ("urgente_paciencia"))
        c["propina"] = 1.5
        return AJ.frase("frases_urgente", t.rng)
    return ""


def al_entregar(t, c, nota, contento):
    t.entregados += 1
    t.ultimo_contento = contento
    t.facturado += int(c.get("precio") or 0)
    partes = []
    if c.get("urgente") and nota >= _T().AJ("nota_buena") and t.modo == "noche":
        t.urgentes += 1
        partes.append(tr("Lo has sacado a tiempo: prima de urgencia."))
    if c.get("extra"):
        t.extra_hechos += 1
    if puede_extra(t) and t.quedan() == 0:
        partes.append(AJ.frase("frases_extra_hay", t.rng))
    return " ".join(partes)


def puede_extra(t):
    return t.modo in ("normal", "noche") and t.propio is None and not t.suelto and activo(t.p) and t.extra < AJ.entero("extra_coches")


def horas_extra(pant):
    """La O al acabar los coches del turno: te quedas a uno más, pagado aparte, si no estás demasiado cansado o cansada."""
    t = pant.turno
    p = t.p
    if not puede_extra(t):
        p.app.son("menu_borde")
        return pant.decir(tr("Aquí no hay horas extra.") if t.modo not in ("normal", "noche") or t.propio is not None
                          else tr("Hoy ya has hecho todas las horas extra que hay."))
    if t.coche is not None or t.tarea or t.quedan():
        p.app.son("menu_borde")
        return pant.decir(tr("Las horas extra se piden al acabar los coches del turno."))
    if cansancio(p, t) > AJ("cansancio_max"):
        p.app.son("error")
        return pant.decir(AJ.frase("frases_extra_cansado", t.rng))
    t.n += 1
    t.extra += 1
    p.son("menu_ok", cat="interfaz")
    return pant.decir(AJ.frase("frases_extra_si", t.rng, jefe=_may(t.jefe)) + " " + t.nuevo_coche())


def antes_de_irte(pant):
    """A domicilio, antes de irte: si te dejas herramientas en el suelo, se dice una vez."""
    t = pant.turno
    if t.modo not in ("domicilio", "chapuza") or getattr(t, "aviso_suelo", False):
        return False
    suelo = list(t.banco)
    if not suelo:
        return False
    t.aviso_suelo = True
    pant.app.son("error")
    pant.decir(AJ.frase("frases_herramientas_suelo", t.rng, lista=lista_txt([_nombre(h) for h in suelo])))
    return True


# ====================================================================== al acabar
def factor_sueldo(t):
    if t.modo == "medio":
        return AJ("medio_pct") / 100.0
    if t.modo == "noche":
        return AJ("noche_pct") / 100.0
    return 1.0


def revisar_orden(p, t):
    """El jefe revisa el banco al acabar: lo que está fuera baja la nota, lo perdido se descuenta y el orden da un plus."""
    r = {"nota": 0.0, "descuento": 0, "plus": 0, "texto": ""}
    f = f_orden(p)
    if not f or t.modo in ("domicilio", "chapuza"):
        return r
    fuera = list(t.banco) + ([t.mano] if t.mano else []) + ([t.olvidada] if t.olvidada else [])
    if t.propio is not None:
        if t.perdidas:
            r["texto"] = tr("Se te ha ido dentro de un coche: {lista}. Ya no está en tu caja.").format(lista=lista_txt([_nombre(h) for h in t.perdidas]))
        return r
    partes = []
    jefe = _may(t.jefe)
    if fuera:
        r["nota"] -= AJ("orden_fuera") * len(fuera) * f
        partes.append(AJ.frase("frases_orden_fuera", t.rng, jefe=jefe, lista=_may(lista_txt([_nombre(h) for h in fuera]))))
    if t.perdidas:
        r["descuento"] = int(sum(precio_herramienta(h) for h in t.perdidas) * min(1.0, f))
        partes.append(AJ.frase("frases_orden_perdida", t.rng, jefe=jefe, lista=lista_txt([_nombre(h) for h in t.perdidas]), euros=euros(r["descuento"])))
    if not fuera and not t.perdidas and t.usadas > 0 and AJ("orden_plus"):
        r["plus"] = AJ.entero("orden_plus")
        partes.append(AJ.frase("frases_orden_bien", t.rng, jefe=jefe, euros=euros(r["plus"])))
    r["texto"] = " ".join(partes)
    return r


def paga_extra(p, t):
    """Las horas extra se pagan aparte."""
    if not t.extra_hechos:
        return 0, ""
    n = int(AJ("extra_paga") * p.mult_trabajo("jornada") * t.extra_hechos)
    return n, tr("Horas extra: {n} más, {euros} aparte.").format(n=t.extra_hechos, euros=euros(n))


def plus_noche(p, t, contrato, parte):
    """De noche: la prima de cada urgencia sacada a tiempo y, con contrato, el plus de nocturnidad (sin contrato ya va en el sueldo)."""
    if t.modo != "noche":
        return 0, ""
    n = AJ.entero("urgente_prima") * t.urgentes
    if contrato:
        n += int(_T().AJ("sueldo_turno") * max(0.0, AJ("noche_pct") - 100.0) / 100.0 * p.mult_trabajo("jornada") * parte)
    return n, (tr("Plus de noche y urgencias: {euros}.").format(euros=euros(n)) if n else "")


def terminar_aparte(p, t):
    """Fin de un trabajo suelto, uno a domicilio o una chapuza: lo que se cobra y lo que se dice."""
    from . import talleres as T
    e = estado(p)
    j = p.j
    p.pasar_horas(max(0.25, t.minutos / 60.0))
    j.stats["coches_reparados"] = j.stats.get("coches_reparados", 0) + t.hechos
    hora = p.hora_txt()
    partes = []
    of = getattr(t, "oferta", None) or {}
    q = of.get("quien") or {"nombre": tr("El cliente"), "genero": "h"}
    nombre = q["nombre"]
    a_medias = t.coche is not None and (t.coche.get("desmontados", 0) > 0 or t.coche.get("montados", 0) > 0)
    if t.modo == "suelto_taller":
        orden = revisar_orden(p, t)
        if t.entregados:
            nota = max(0, min(100, t.nota() + orden["nota"]))
            base = max(AJ("suelto_min"), t.facturado * AJ("suelto_pct") / 100.0) * p.mult_trabajo("jornada")
            if nota < T.AJ("nota_mala"):
                base *= 0.5
            cobro = max(0, int(base) + t.propinas + orden["plus"] - orden["descuento"])
            if cobro:
                p.dar_dinero(cobro)
                p.sv_encargo("taller_suelto", cobro)
            p.servicio_hecho("jornada", "trabajador")
            j.stats["trabajos_sueltos"] = j.stats.get("trabajos_sueltos", 0) + 1
            partes.append(tr("Trabajo suelto en {taller}: cobras {euros}. Son las {hora}.").format(taller=t.l.nombre, euros=euros(cobro), hora=hora))
        else:
            partes.append(tr("Lo dejas sin acabar: {jefe} no te paga nada. Son las {hora}.").format(jefe=t.jefe, hora=hora))
        partes.append(orden["texto"])
        p.son("jornada", cat="interfaz")
    else:
        fuera = t.modo == "domicilio"
        perdidas = list(t.banco) + ([t.olvidada] if t.olvidada else [])
        t.banco, t.olvidada, t.mano = [], None, None
        for h in perdidas:
            quitar_de_caja(p, h)
        contento = bool(getattr(t, "ultimo_contento", False))
        mal = (t.entregados and not contento) or (not t.entregados and (t.enfadados or a_medias))
        cobro = 0
        if t.entregados:
            cobro = int(of.get("euros", 0) * (1.0 if contento else AJ("mal_pct") / 100.0)) + t.propinas
        if cobro:
            p.dar_dinero(cobro)
            p.sv_encargo("taller_domicilio" if fuera else "taller_chapuza", cobro)
        if fuera:
            if t.entregados:
                e["domicilios"] += 1
                j.stats["domicilios_mecanico"] = j.stats.get("domicilios_mecanico", 0) + 1
                partes.append(huecos(AJ.frase("frases_domicilio_fin" if contento else "frases_domicilio_mal", cliente=nombre, euros=euros(cobro), hora=hora), q))
                if contento:
                    p.cambiar_ciudadania(0.3)
            else:
                partes.append(huecos(AJ.frase("frases_domicilio_nada", hora=hora), q))
                if mal:
                    p.cambiar_ciudadania(-0.5)
        else:
            if t.entregados and contento:
                e["chapuzas"] += 1
                e["fama"] = min(100.0, float(e["fama"]) + AJ("fama_bien"))
                p.cambiar_ciudadania(AJ("prestigio_bien"))
                j.stats["chapuzas"] = j.stats.get("chapuzas", 0) + 1
                partes.append(huecos(AJ.frase("frases_chapuza_bien", vecino=nombre, euros=euros(cobro)), q))
            elif mal:
                e["fama"] = max(0.0, float(e["fama"]) - AJ("fama_mal"))
                p.cambiar_ciudadania(-AJ("prestigio_mal"))
                p.son("cliente_enfadado", cat="interfaz", vol=0.6)
                partes.append(huecos(AJ.frase("frases_chapuza_mal", vecino=nombre), q) + (" " + tr("Te da {euros}.").format(euros=euros(cobro)) if cobro else ""))
                partes.append(huecos(AJ.frase("frases_chapuza_se_sabe", vecino=nombre), q))
            else:
                partes.append(huecos(tr("Le dices a {vecino} que mejor lo lleve a un taller. Lo entiende."), q, vecino=nombre))
            partes.append(tr("Son las {hora}.").format(hora=hora))
        if perdidas:
            partes.append(AJ.frase("frases_perdidas_suelo", lista=lista_txt([_nombre(h) for h in perdidas])))
        e["actual"] = None
        p.son("jornada", cat="interfaz", vol=0.6)
    return " ".join(x for x in partes if x)


# ====================================================================== empezar: medio turno, noche y trabajo suelto
def preparar(t, modo):
    t.modo = modo
    if modo == "medio":
        t.n = max(1, AJ.entero("medio_coches"))
    elif modo == "noche":
        t.n = t.rng.randint(*sorted((max(1, AJ.entero("noche_coches_min")), max(1, AJ.entero("noche_coches_max")))))
    elif modo in APARTE:
        t.n = 1
        t.sin_tareas = True
    t.n_base = t.n
    return t


def taller_de_noche(l):
    inf = _T().info(l)
    return inf.get("id") in AJ.lista("talleres_noche")


def motivo_noche(p, l):
    if not taller_de_noche(l):
        return tr("Este taller no abre de noche.")
    if not es_noche(p):
        return tr("El turno de noche empieza a las {h}.").format(h=_T().AJ.entero("noche_desde"))
    return ""


def turno(p, l, modo):
    """Medio turno o turno de noche en un taller ajeno."""
    from . import menus_taller as MT
    motivo = p.tal_motivo_turno(l) or (motivo_noche(p, l) if modo == "noche" else "")
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return None
    t = preparar(MT.Turno(p, l), modo)
    jefe = _may(t.jefe)
    t.inicio_txt = AJ.frase("frases_medio_inicio" if modo == "medio" else "frases_noche_inicio", t.rng, taller=l.nombre, jefe=jefe)
    p.j.jornada_dia = p.dia
    pant = MT.PantallaTaller(p, t, lambda turno_: MT.terminar(p, turno_))
    p.app.abrir(pant)
    return pant


def sueltos_hoy(p):
    s = estado(p)["sueltos"]
    if s.get("dia") != p.dia:
        s.update(dia=p.dia, n=0, hay={})
    return s


def motivo_suelto(p, l):
    j = p.j
    if j.veh:
        return tr("Bájate antes del vehículo.")
    if j.estrellas:
        return tr("Con la policía buscándote no te dejan ni ponerte el mono.")
    if p.mision:
        return tr("Ahora estás con una misión.")
    if p.trabajo:
        return tr("Termina antes lo que tienes entre manos.")
    if sueltos_hoy(p)["n"] >= AJ.entero("sueltos_dia"):
        return tr("Hoy ya has hecho todos los trabajos sueltos que te dan. Vuelve mañana.")
    if cansancio(p) > AJ("cansancio_max"):
        return AJ.frase("frases_extra_cansado")
    return ""


def suelto(p, l):
    """Preguntar si hay algo: un coche, sin turno, cobrado por trabajo. Lo que te dicen vale todo el día en ese taller."""
    from . import menus_taller as MT
    motivo = motivo_suelto(p, l)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return None
    s = sueltos_hoy(p)
    jefe = _may(_T().info(l)["jefe"] or tr("El encargado"))
    if l.id not in s["hay"]:
        prob = AJ("suelto_noche_prob") if es_noche(p) else AJ("suelto_prob")
        s["hay"][l.id] = random.random() * 100 < prob
    if not s["hay"][l.id]:
        p.app.son("menu_borde")
        p.decir(AJ.frase("frases_suelto_no", jefe=jefe), True)
        return None
    s["n"] += 1
    s["hay"][l.id] = random.random() * 100 < AJ("suelto_prob") / 2.0      # luego, quizá otro
    t = preparar(MT.Turno(p, l), "suelto_taller")
    t.inicio_txt = AJ.frase("frases_suelto_si", t.rng, jefe=jefe)
    pant = MT.PantallaTaller(p, t, lambda turno_: terminar_aparte(p, turno_))
    p.app.abrir(pant)
    return pant


def opciones_taller(p, l, Opcion):
    """Lo que se añade al menú de un taller ajeno, a pie: medio turno, noche, un trabajo suelto y tu caja."""
    if not activo(p):
        return []
    ops = [Opcion(tr("Medio turno de mecánico: {n} coches y media paga").format(n=AJ.entero("medio_coches")), lambda: turno(p, l, "medio"), callado=True,
                  ayuda=tr("Como el turno de siempre, pero más corto y con la mitad del sueldo. Es tu jornada de hoy, pero no cuenta para el contrato fijo de los talleres."))]
    if noche_activa(p) and taller_de_noche(l):
        ops.append(Opcion(lambda: tr("Turno de noche: menos coches, mejor paga y averías urgentes") + ("" if es_noche(p) else tr(". Empieza a las {h}").format(h=_T().AJ.entero("noche_desde"))),
                          lambda: turno(p, l, "noche"), callado=True,
                          ayuda=tr("De noche entran pocos coches, pero se paga más, y algunos son urgentes: si los sacas bien y a tiempo, prima de urgencia. Es tu jornada del día y cuenta para el contrato, con su plus de noche.")))
    ops.append(Opcion(tr("Preguntar si hay algún trabajo suelto"), lambda: suelto(p, l), callado=True,
                      ayuda=tr("Sin turno: si hay algo, te dan un coche y cobras por ese trabajo. Para cuando tienes poco tiempo. Unos pocos al día, y no siempre hay.")))
    ops.append(Opcion(lambda: tr("Tu caja de herramientas: ") + (tr("{n} cosas").format(n=len(caja(p))) if caja(p) else tr("vacía")), lambda: menu_caja(p),
                      ayuda=tr("Comprar tus propias herramientas para trabajar a domicilio, hacer chapuzas a los vecinos y en tu taller. Se gastan y se pueden perder; las mejores ahorran tiempo.")))
    return ops


# ====================================================================== a domicilio y chapuzas
def furgonetas_txt(p):
    """Los vehículos que valen de furgoneta de trabajo, por su nombre: «Furgoneta Tal o Camioneta Cual»."""
    nombres = [p.modelos[x]["nombre"] for x in AJ.lista("modelos_furgoneta") if x in p.modelos]
    if len(nombres) < 2:
        return "".join(nombres) or tr("una furgoneta")
    return tr("{a} o {b}").format(a=", ".join(nombres[:-1]), b=nombres[-1])


def furgoneta_cerca(p):
    """¿Tienes cerca una furgoneta (la que conduces, o la tuya aparcada al lado)?"""
    modelos = set(AJ.lista("modelos_furgoneta"))
    v = p.j.veh
    if v is not None and v.modelo.get("id") in modelos:
        return True
    r = AJ("furgoneta_metros")
    cands = [p.tu_vehiculo(r)]
    try:
        cands.append(p.vehiculo_tuyo_cerca(r, r)[0])
    except Exception:                                          # noqa: BLE001
        pass
    return any(v is not None and v.modelo.get("id") in modelos and v.dist(*p.pos()) <= r for v in cands)


def _lugares(p, x):
    ls = [l for l in p.lugares.values() if l.mapa == p.mundo.id and (l.id in x["ids"] or l.tipo in x["donde"])
          and (not x["mapas"] or p.mundo.id in x["mapas"])]
    return ls


def _puede_domicilio(p):
    return (activo(p) and FRECUENCIA.get(_cfg(p, "taller_domicilio", "normal"), 1.0) > 0 and len(caja(p)) >= AJ.entero("caja_min")
            and p.tal_mecanica() >= AJ("mecanica_min"))


def _puede_chapuza(p):
    return activo(p) and FRECUENCIA.get(_cfg(p, "taller_chapuzas", "normal"), 1.0) > 0 and len(caja(p)) >= 1 and p.tal_mecanica() >= AJ("mecanica_min")


def _cada_hora(p, e, ya):
    from .golpes_comun import en_franja
    for of in list(e["ofertas"]):
        if ya > of.get("hasta", 0):
            e["ofertas"].remove(of)
    a = e.get("actual")
    if a and a.get("fase") == "ir" and ya > a.get("hasta", 0):
        e["actual"] = None
        p.cancelar_gps()
        p.decir(huecos(AJ.frase("frases_domicilio_caduca" if a["tipo"] == "domicilio" else "frases_chapuza_caduca", cliente=a["quien"]["nombre"],
                                vecino=a["quien"]["nombre"]), a["quien"]))
    if p.mision or getattr(p.j, "estrellas", 0):
        return
    de_dia = en_franja(p, AJ("domicilio_desde"), AJ("domicilio_hasta"))
    domi = [x for x in e["ofertas"] if x["tipo"] == "domicilio"]
    if _puede_domicilio(p) and len(domi) < AJ.entero("domicilio_max") and (de_dia or noche_activa(p)):
        prob = AJ("domicilio_prob") * FRECUENCIA.get(_cfg(p, "taller_domicilio", "normal"), 1.0)
        if random.random() * 100 < prob:
            cands = [x for x in LLAMADAS if (de_dia or x["noche"]) and _lugares(p, x)]
            if cands:
                _nueva(p, e, random.choice(cands), "domicilio", ya)
    chap = [x for x in e["ofertas"] if x["tipo"] == "chapuza"]
    if _puede_chapuza(p) and de_dia and len(chap) < AJ.entero("chapuza_max"):
        prob = AJ("chapuza_prob") * FRECUENCIA.get(_cfg(p, "taller_chapuzas", "normal"), 1.0) * (0.5 + float(e["fama"]) / 100.0)
        if random.random() * 100 < prob and CHAPUZAS:
            _nueva(p, e, random.choice(CHAPUZAS), "chapuza", ya)


def _nueva(p, e, x, tipo, ya):
    from . import talleres as T
    averias = [a for a in x["averias"] if T.averia(a)]
    if not averias:
        return
    if tipo == "chapuza":
        ls = [l for l in p.lugares.values() if l.mapa == p.mundo.id and l.tipo == "casa"] or _lugares(p, x)
    else:
        ls = _lugares(p, x)
    if not ls:
        return
    l = random.choice(ls)
    q = quien(random.choice(AJ.lista("vecinos") or ["Remedios|m"]))
    urgente = x["urgente"] and tipo == "domicilio"
    eur = random.randint(x["pago_min"], max(x["pago_min"], x["pago_max"]))
    if urgente:
        eur = int(eur * (1 + AJ("urgente_mas_pct") / 100.0))
    if tipo == "domicilio" and es_noche(p):
        eur = int(eur * mult_guardia(p))
    horas = AJ("domicilio_horas") if tipo == "domicilio" else AJ("chapuza_horas")
    of = {"tipo": tipo, "id": x["id"], "titulo": x["titulo"], "quien": q, "lugar": l.id, "averia": random.choice(averias), "euros": eur, "urgente": urgente,
          "vehiculo": x["vehiculo"], "hasta": ya + horas * 60, "pide": x["pide"]}
    e["ofertas"].append(of)
    pide = huecos(x["pide"], q, lugar=l.nombre).rstrip("»«")
    p.son("movil", cat="interfaz", vol=0.7)
    if tipo == "domicilio":
        texto = huecos(AJ.frase("frases_llamada", cliente=q["nombre"], pide=pide), q) + " " + tr("Paga {euros}. En el móvil, Mecánico a domicilio, para aceptarlo.").format(euros=euros(eur))
    else:
        texto = huecos(AJ.frase("frases_chapuza_aviso", vecino=q["nombre"], pide=pide), q) + " " + tr("En el móvil, Mecánico a domicilio, para aceptarlo.")
    p.decir(texto)


def aceptar(p, of):
    e = estado(p)
    if e.get("actual"):
        return tr("Acaba antes el que tienes en curso.")
    if of in e["ofertas"]:
        e["ofertas"].remove(of)
    a = dict(of, fase="ir", dicho="")
    e["actual"] = a
    l = p.lug(a["lugar"])
    if l is not None:
        p.gps_a_lugar(l, auto=True, callar=True)
    q = a["quien"]
    if a["tipo"] == "domicilio":
        return huecos(AJ.frase("frases_domicilio_aceptar", cliente=q["nombre"]), q) + " " + tr("El GPS te lleva a {l}. Ve con tu caja en una furgoneta: vale {vehiculos}.").format(l=l.nombre if l else "", vehiculos=furgonetas_txt(p))
    return huecos(AJ.frase("frases_chapuza_aceptar", vecino=q["nombre"]), q) + " " + tr("El GPS te lleva a {l}. Lleva tu caja de herramientas.").format(l=l.nombre if l else "")


def dejar(p):
    e = estado(p)
    a = e.get("actual")
    if not a:
        return ""
    e["actual"] = None
    p.cancelar_gps()
    if a["tipo"] == "chapuza":
        e["fama"] = max(0.0, float(e["fama"]) - AJ("fama_bien"))
    return huecos(tr("Le dices a {n} que al final no puedes. No le hace ninguna gracia."), a["quien"], n=a["quien"]["nombre"])


def _llegar(p, e):
    a = e.get("actual")
    if not a or a.get("fase") != "ir":
        return
    l = p.lug(a["lugar"])
    if l is None or l.mapa != p.mundo.id:
        return
    x, y = p.pos()
    d = math.hypot(l.x - x, l.y - y)
    if d > AJ("llegar_metros"):
        if d > AJ("llegar_metros") * 3:
            a["dicho"] = ""
        return
    if not p.app.pila or p.app.pila[-1] is not p or p.mision:
        return
    if p.j.veh:
        if a["dicho"] != "bajate":
            a["dicho"] = "bajate"
            p.decir(AJ.frase("frases_bajate"))
        return
    if a["tipo"] == "domicilio" and not furgoneta_cerca(p):
        if a["dicho"] != "furgo":
            a["dicho"] = "furgo"
            p.app.son("error")
            p.decir(AJ.frase("frases_sin_furgoneta", vehiculos=furgonetas_txt(p), metros=AJ.entero("furgoneta_metros")))
        return
    empezar_fuera(p, a, l)


def empezar_fuera(p, a, l):
    """Abres tu caja junto al coche: el turno de un solo coche, con la avería del aviso y solo tus herramientas."""
    from . import menus_taller as MT, talleres as T
    av = T.averia(a["averia"])
    if av is None:
        estado(p)["actual"] = None
        return None
    a["fase"] = "trabajando"
    p.cancelar_gps()
    t = preparar(MT.Turno(p, l), a["tipo"])
    t.fijas = [av["id"]]
    t.con_caja = True
    t.maquinas = maquinas_caja(p)
    t.vehiculo = "tractor" if a.get("vehiculo") == "tractor" else "coche"
    t.clases_diag = ("campo", "domicilio") if t.vehiculo == "tractor" else (("pequena", "domicilio") if a["tipo"] == "chapuza" else ("domicilio",))
    t.precio_fijo = int(a["euros"])
    t.oferta = a
    q = a["quien"]
    urgente = bool(a.get("urgente"))
    t.cliente_fijo = {"id": "fijo", "nombre": q["nombre"], "propio": True, "clase": "prisa" if urgente else "normal", "peso": 1.0,
                      "paciencia": AJ("urgente_paciencia") if urgente else 0, "entra": [], "extra": [],
                      "contento": AJ.lista("contento_domicilio"), "enfado": AJ.lista("enfado_domicilio")}
    t.inicio_txt = huecos(AJ.frase("frases_domicilio_llegas" if a["tipo"] == "domicilio" else "frases_chapuza_llegas", t.rng, cliente=q["nombre"],
                                   vecino=q["nombre"]), q)
    t.llega_txt = tr("Es un {coche}.")
    pant = MT.PantallaTaller(p, t, lambda turno_: terminar_aparte(p, turno_))
    p.app.abrir(pant)
    return pant


def actualizar(p, dt):
    """Cada fotograma (partida.actualizar): una vez por hora de juego, las llamadas y las chapuzas; y si vas a una, la llegada."""
    if not activo(p) or presente_pausa.pausado(p):            # en otra época no te llaman tus clientes de hoy (foro 965)
        return
    e = estado(p)
    ya = ahora(p)
    h = int(ya // 60)
    if e["t_hora"] != h:
        primera = e["t_hora"] < 0
        e["t_hora"] = h
        if not primera:
            _cada_hora(p, e, ya)
    _llegar(p, e)


# ---------------------------------------------------------------------- el móvil
def opciones_movil(p, Opcion):
    if not activo(p):
        return []
    e = estado(p)
    n = len(e["ofertas"])
    return [Opcion(lambda: tr("Mecánico a domicilio y chapuzas") + (tr(": {n} avisos").format(n=n) if n else "") + (tr(", uno en curso") if e.get("actual") else ""),
                   lambda: menu_movil(p),
                   ayuda=tr("Las llamadas de quien tiene el coche parado y las chapuzas que te piden los vecinos: aceptar, ir con el GPS o dejarlo. "
                            "Hace falta tu caja de herramientas, y a domicilio, una furgoneta: vale {vehiculos}; una grúa, no.").format(vehiculos=furgonetas_txt(p)))]


def menu_movil(p):
    from .menus import Menu, Opcion
    app = p.app
    e = estado(p)

    def tomar(of):
        def f():
            app.cerrar(m)
            p.decir(aceptar(p, of), True)
        return f

    def ops():
        lista = []
        a = e.get("actual")
        if a:
            l = p.lug(a["lugar"])
            lista.append(Opcion(tr("En curso: {t}, de {q}, en {l}").format(t=a["titulo"], q=a["quien"]["nombre"], l=l.nombre if l else ""),
                                lambda: l is not None and p.gps_a_lugar(l), ayuda=tr("Intro lo vuelve a marcar en el GPS.")))
            lista.append(Opcion(tr("Decir que al final no puedes"), lambda: (app.decir(dejar(p), True), m.refrescar(False)),
                                ayuda=tr("Lo dejas. A los vecinos no les gusta que les falles.")))
        for of in list(e["ofertas"]):
            l = p.lug(of["lugar"])
            quedan = max(0, int((of["hasta"] - ahora(p)) // 60))
            que = tr("A domicilio") if of["tipo"] == "domicilio" else tr("Chapuza")
            texto = tr("{que}: {t}. {q}, en {l}, {e}").format(que=que, t=of["titulo"], q=of["quien"]["nombre"], l=l.nombre if l else "", e=euros(of["euros"]))
            if of.get("urgente"):
                texto += tr(", urgente")
            lista.append(Opcion(texto, tomar(of) if not a else None,
                                ayuda=(huecos(of.get("pide", ""), of["quien"], lugar=l.nombre if l else "") + " " +
                                       tr("Quedan unas {h} horas.").format(h=quedan)).strip() if not a else tr("Acaba antes el que tienes en curso.")))
        lista.append(Opcion(lambda: caja_txt(p), ayuda=tr("Las herramientas se compran en cualquier taller.")))
        lista.append(Opcion(lambda: tr("Lo que dicen de ti como manitas: {f} de 100. A domicilio llevas {d}, y {c} chapuzas.").format(
            f=int(e["fama"]), d=e["domicilios"], c=e["chapuzas"]), ayuda=tr("Con buena fama te piden más chapuzas.")))
        return lista
    m = Menu(app, tr("Mecánico a domicilio y chapuzas"), ops)
    app.abrir(m)
    return m


# ====================================================================== la grúa de guardia, de noche
def grua_averia_pct(p):
    from . import talleres as T
    if noche_activa(p) and es_noche(p):
        return max(T.AJ("grua_averia_pct"), AJ("guardia_averia_pct"))
    return T.AJ("grua_averia_pct")


def mult_guardia(p):
    return AJ("guardia_pct") / 100.0 if noche_activa(p) and es_noche(p) else 1.0


# ====================================================================== en un servidor
def encargos_servidor():
    """Lo más que puede pagar cada forma de trabajar, para que el servidor la reconozca como encargo repetible."""
    T = _T()
    sueldo, primas = T.AJ("sueldo_turno"), T.AJ("prima_bien") + T.AJ("prima_contento") + T.AJ("propina_max")
    caro = max([a["precio"] for a in T.AVERIAS] or [500])
    pagos = [x["pago_max"] for x in LLAMADAS] or [150]
    chap = [x["pago_max"] for x in CHAPUZAS] or [60]
    out = {"taller_medio": sueldo * AJ("medio_pct") / 100.0 * 2 + primas * (AJ("medio_coches") + 2),
           "taller_noche": sueldo * AJ("noche_pct") / 100.0 * 2 + AJ("urgente_prima") * (AJ("noche_coches_max") + 2) + primas * (AJ("noche_coches_max") + 2),
           "taller_extra": (AJ("extra_paga") * 2 + primas) * max(1, AJ("extra_coches")),
           "taller_suelto": caro * AJ("suelto_pct") / 100.0 * 1.5 + AJ("suelto_min") + primas,
           "taller_domicilio": max(pagos) * (1 + AJ("urgente_mas_pct") / 100.0) * AJ("guardia_pct") / 100.0 * 1.5 + primas,
           "taller_chapuza": max(chap) * 1.5 + primas}
    return {k: int(v) for k, v in out.items() if v > 0}
