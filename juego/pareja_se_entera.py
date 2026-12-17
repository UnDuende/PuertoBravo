"""Cómo se entera tu pareja de lo que haces a sus espaldas (1.8.4, foro).

Antes, cualquier cosa con otra persona (una cita, un beso, un baile, una noche, el club) la sabía tu pareja al momento con
una probabilidad fija, aunque estuviera en otra localidad, como si tuviera una cámara. Ahora, con la opción «Cómo se
entera tu pareja» en realista (lo de serie), solo se entera si hay forma de enterarse:

- Te ve: está en su sitio, a su hora, cerca de donde estás (en la misma localidad), o va contigo, o está en vuestra casa
  y estás a la puerta.
- Alguien que os conoce te ve: más fácil en la localidad donde vive tu pareja que en otra; una noche se ve menos que una
  cita o un beso en la calle.
- La prensa del corazón: con la opción de fans y prensa, y muchos seguidores en El Muelle (vida_sigue.py).
- Un detective privado: cuando tu pareja se fía poco de ti (poca afinidad o mucha sospecha), contrata a uno (el mismo
  oficio que el de grabaciones.py) que te sigue unos días; mientras tanto, casi todo lo que hagas lo pilla, y también
  puede sacar algo de los días de antes. A veces notas que te siguen; si tú también eres detective, sabes lo que es.
- La persona con la que estuviste lo cuenta, algún día.
- Las pistas: llegar tarde, otro perfume, los mensajes del móvil. Cada día, una pista puede bastar para que lo descubra,
  o solo dejarle con la mosca detrás de la oreja: la sospecha sube y vigila más.

Lo que no se descubre en unos días (olvido_dias) ya no cuenta. Cuanta más confianza (afinidad sin sospecha), menos
vigila; con poca, más. Con «difícil de pillar» todo es más difícil; con «al momento, como antes», lo de siempre. Cuando se
entera, pasa lo de siempre (adultos.celos_descubre): se aleja, desconfía unos días, y si vuelve a pasar, se acabó.
Todo vale igual para un protagonista hombre o mujer y para una pareja de cualquier sexo. Solo sin conexión: en un
servidor, como antes. Los números y las frases están en data/datos/vida_cotidiana.json (sección pareja_se_entera).
"""
import math
import random

from . import amistades
from .i18n import tr
from .ajustes import Ajustes, quien_es

AJ = Ajustes("pareja_se_entera", {
    "al_momento_pct": 35, "ver_metros": 120, "ver_pct": 100, "conocido_misma_pct": 12, "conocido_otra_pct": 3, "noche_vista": 0.5,
    "prensa_pct": 35, "cuenta_pct": 5, "pistas_pct": 8, "pistas_noche": 2, "pista_confirma_pct": 40, "sospecha_pista": 12, "sospecha_baja_dia": 3,
    "confianza_alta": 75, "confianza_baja": 40, "factor_alta": 0.4, "factor_baja": 1.8,
    "detective_confianza": 45, "detective_pct": 20, "detective_dias": 5, "detective_pilla_pct": 70, "detective_pasado_pct": 30, "detective_aviso_pct": 25,
    "olvido_dias": 10, "dificil": 0.4,
}, {
    "frases_en_casa": [tr("{n} entra en casa antes de lo que pensabas y os encuentra a {quien} y a ti. No hace falta decir nada."),
                       tr("Se abre la puerta de casa: es {n}. Te ve con {quien}, y en sus ojos ves que se acabó el secreto.")],
    "frases_te_ve": [tr("{n} estaba cerca y lo ha visto todo con sus propios ojos: tú y {quien}.")],
    "frases_conocido": [tr("Alguien que os conoce te ha visto con {quien} y se lo ha contado a {n}.")],
    "frases_prensa": [tr("La prensa del corazón publica una foto tuya con {quien}. {n} la ha visto.")],
    "frases_detective": [tr("{n} había contratado a un detective privado. Le ha llevado fotos tuyas con {quien}.")],
    "frases_cuenta": [tr("{quien} se lo ha contado a {n}. No ha sabido callarse.")],
    "frases_pistas": [tr("Las piezas encajan: las horas que no cuadran, el olor a otro perfume, los mensajes del móvil. {n} lo ha descubierto.")],
    "frases_pista": [tr("{n} te pregunta dónde estuviste anoche. Lo dice como quien no quiere la cosa, pero te mira fijamente.")],
    "frases_detective_aviso": [tr("Te parece que alguien te sigue desde hace un rato: unos pasos que se paran cuando te paras tú.")],
    "frases_detective_colega": [tr("Ese que te sigue sabe lo que hace: es un detective privado. Alguien quiere saber qué haces.")],
    "frases_muelle_foto": [tr("Brava Corazón: foto exclusiva de {tu} con {quien}, muy juntos. Y no, no es su pareja.")],
}, cero=("al_momento_pct", "ver_pct", "conocido_misma_pct", "conocido_otra_pct", "noche_vista", "prensa_pct", "cuenta_pct", "pistas_pct", "pistas_noche",
         "pista_confirma_pct", "sospecha_pista", "sospecha_baja_dia", "detective_pct", "detective_pilla_pct", "detective_pasado_pct", "detective_aviso_pct",
         "ver_metros", "dificil"))

MODOS = ("realista", "al_momento", "dificil")
TIPOS = ("cita", "gesto", "noche", "aventura", "club")          # lo que ha pasado: una cita, un beso o un baile, una noche...
_PRIVADOS = ("noche", "aventura")                                # pasan de puertas adentro: se ven menos, dejan más rastro


def modo(p):
    try:
        v = p.cfg["pareja_se_entera"]
    except (KeyError, TypeError):
        v = "realista"
    if getattr(p, "en_servidor", False):
        return "al_momento"                                      # en un servidor, como antes
    return v if v in MODOS else "realista"


def _grado(p):
    return AJ("dificil") if modo(p) == "dificil" else 1.0


def _azar(pct):
    return random.random() * 100.0 < max(0.0, pct)


def ahora(p):
    return p.dia * 1440 + p.reloj


# ====================================================================== la confianza
def confianza(p, r):
    """De 0 a 100: la afinidad, menos lo que sospecha. Mientras no se fía de ti tras pillarte, cuenta la mitad."""
    c = float(r.get("afinidad", 50)) - float(r.get("sospecha", 0) or 0)
    if int(r.get("desconfia_hasta", 0) or 0) > p.dia:
        c /= 2.0
    return max(0.0, min(100.0, c))


def vigilancia(p, r):
    """Cuánto se fija tu pareja: poco con mucha confianza, mucho con poca."""
    c = confianza(p, r)
    if c >= AJ("confianza_alta"):
        f = AJ("factor_alta")
    elif c <= AJ("confianza_baja"):
        f = AJ("factor_baja")
    else:
        f = 1.0
    return f * _grado(p)


def _detective_activo(p, r):
    return int(r.get("detective_hasta", -1) or -1) >= p.dia


# ====================================================================== cuando haces algo a sus espaldas
def _quien_txt(p, con_quien, nombre):
    if nombre:
        return nombre
    pers = p.persona_social(con_quien) if con_quien else None
    return pers["nombre"] if pers else tr("otra persona")


def _te_ve(p, pers):
    """¿Te ve tu pareja ahora mismo? Va contigo, o está en su sitio o en vuestra casa, cerca de donde estás."""
    from . import encuentros
    if p.acompanante and p.acompanante.get("pid") == pers["id"]:
        return True
    x, y = p.pos()
    sitios = []
    b = encuentros.base(p, pers)
    if b is not None and encuentros.presente(p, pers) and not encuentros.sin_otro_sitio(p, pers):
        sitios.append(b)
    j = p.j
    if j.convive == pers["id"] and p.pareja_en_casa():
        casa = p.lug(j.convive_casa)
        if casa is not None:
            sitios.append(casa)
    return any(l.mapa == p.mundo.id and math.hypot(l.x - x, l.y - y) <= AJ("ver_metros") for l in sitios)


def _misma_localidad(p, pers):
    from . import encuentros
    try:
        return encuentros.misma_localidad(p, pers)
    except Exception:
        return False


def _prensa(p):
    from . import vida_sigue
    try:
        return vida_sigue.fans_activo(p) and p.vs_seguidores() >= vida_sigue.AJF("seguidores_prensa")
    except Exception:
        return False


def indiscrecion(p, con_quien=None, tipo="cita", nombre=None):
    """Has hecho algo con otra persona. Se apunta y, si hay forma, tu pareja se entera ya. True si se ha enterado."""
    j = p.j
    pers = p.persona_social(j.pareja)
    if pers is None:
        return False
    r = p.relacion(j.pareja)
    tipo = tipo if tipo in TIPOS else "cita"
    asunto = {"dia": p.dia, "min": int(ahora(p)), "mapa": p.mundo.id, "pid": con_quien or "", "quien": _quien_txt(p, con_quien, nombre), "tipo": tipo}
    g = _grado(p)
    vista = AJ("noche_vista") if tipo in _PRIVADOS else 1.0
    como = None
    if _te_ve(p, pers) and _azar(AJ("ver_pct") * (1.0 if g >= 1 else g + (1 - g) / 2)):
        como = "te_ve"
    elif _azar((AJ("conocido_misma_pct") if _misma_localidad(p, pers) else AJ("conocido_otra_pct")) * vista * g):
        como = "conocido"
    elif tipo != "club" and _prensa(p) and _azar(AJ("prensa_pct") * g):
        como = "prensa"
    elif _detective_activo(p, r) and _azar(AJ("detective_pilla_pct") * g):
        como = "detective"
    if como:
        return descubrir(p, asunto, como)
    lista = r.setdefault("secretos", [])
    lista.append(asunto)
    del lista[:-12]
    return False


def descubrir(p, asunto, como):
    """Tu pareja se ha enterado: se dice cómo y pasa lo de siempre (adultos.celos_descubre)."""
    j = p.j
    pers = p.persona_social(j.pareja)
    if pers is None:
        return False
    r = p.relacion(j.pareja)
    r["secretos"] = []
    r["sospecha"] = 0
    r["detective_hasta"] = -1
    if como in ("prensa", "detective"):
        p.son("camara_foto", cat="interfaz", vol=0.6)
    if como == "prensa":
        al_muelle(p, asunto)
    elif como in ("cuenta", "pistas"):
        p.son("movil", cat="interfaz", vol=0.6)
    previo = quien_es(AJ.frase("frases_" + como, n=pers["nombre"], quien=asunto.get("quien") or tr("otra persona")))
    j.stats["pillado_pareja"] = j.stats.get("pillado_pareja", 0) + 1
    p.celos_descubre(previo)
    return True


def al_muelle(p, asunto):
    """Foro 976: la foto de la prensa del corazón sale también en El Muelle, con los titulares de tus citas (vida_sigue.py)."""
    try:
        c = p.mv()["cotilleos"]
    except Exception:
        return
    c.append({"dia": p.dia, "texto": AJ.frase("frases_muelle_foto", tu=p.j.nombre, quien=asunto.get("quien") or tr("otra persona"))})
    del c[:-6]


# ====================================================================== cada día
def dia(p):
    """A medianoche: lo que tu pareja puede descubrir de los días de antes, la sospecha que baja y el detective."""
    j = p.j
    if not j.pareja or modo(p) == "al_momento":
        return
    pers = p.persona_social(j.pareja)
    if pers is None:
        return
    r = p.relacion(j.pareja)
    if amistades.sin_celos(p):                                   # Celos de tu pareja en nunca: lo pendiente ya no cuenta (amistades.py)
        r["secretos"] = []
        return
    r["secretos"] = [a for a in r.get("secretos", []) if isinstance(a, dict) and p.dia - int(a.get("dia", 0)) <= AJ("olvido_dias")]
    r["sospecha"] = max(0.0, float(r.get("sospecha", 0) or 0) - AJ("sospecha_baja_dia"))
    g = _grado(p)
    v = vigilancia(p, r)
    # el detective: lo contrata cuando se fía poco de ti, y mira también lo de los días de antes
    if not _detective_activo(p, r) and confianza(p, r) < AJ("detective_confianza") and _azar(AJ("detective_pct") * g):
        r["detective_hasta"] = p.dia + AJ.entero("detective_dias")
        for a in list(r["secretos"]):
            if _azar(AJ("detective_pasado_pct") * g):
                descubrir(p, a, "detective")
                return
    for a in list(r["secretos"]):
        if a.get("pid") and a.get("tipo") != "club" and _azar(AJ("cuenta_pct") * g):
            descubrir(p, a, "cuenta")
            return
        if _azar(AJ("pistas_pct") * v * (AJ("pistas_noche") if a.get("tipo") in _PRIVADOS else 1.0)):
            if _azar(AJ("pista_confirma_pct")):
                descubrir(p, a, "pistas")
                return
            r["sospecha"] = min(100.0, float(r.get("sospecha", 0) or 0) + AJ("sospecha_pista"))
            p.son("animo_baja", cat="interfaz", vol=0.5)
            p.decir(quien_es(AJ.frase("frases_pista", n=pers["nombre"])))
            return                                               # una pista al día, como mucho


def actualizar(p, dt):
    """De vez en cuando, mientras te sigue el detective, lo notas (una vez por hora de juego, como mucho)."""
    j = p.j
    if not j.pareja or modo(p) == "al_momento" or p.mision:
        return
    r = j.relaciones.get(j.pareja)
    if not isinstance(r, dict) or not _detective_activo(p, r):
        return
    hora = int(ahora(p) // 60)
    if r.get("detective_hora") == hora:
        return
    r["detective_hora"] = hora
    if not _azar(AJ("detective_aviso_pct") / 6.0):
        return
    p.son("camara_foto", cat="interfaz", vol=0.35)
    t = AJ.frase("frases_detective_aviso")
    try:
        from . import grabaciones                                # si tú también eres detective, sabes lo que es
        if grabaciones.activo(p) and p.inv().get("licencia"):
            t += " " + AJ.frase("frases_detective_colega")
    except Exception:
        pass
    p.decir(quien_es(t))


def opciones(lista_p, D):
    """La opción, en la sección de la vida sentimental (menus_juego.py)."""
    return [lista_p("pareja_se_entera", tr("Cómo se entera tu pareja de lo que haces a sus espaldas"),
                    {"realista": tr("realista"), "al_momento": tr("al momento, como antes"), "dificil": tr("difícil de pillar")},
                    tr("Si tienes pareja y haces algo con otra persona: una cita, un beso, un baile, una noche o ir al club. Con realista, que es lo de serie, solo se entera "
                       "si hay forma de enterarse: si te ve, porque está cerca en su sitio, en vuestra casa o va contigo; si te ve alguien que os conoce, más fácil en la "
                       "localidad donde vive que en otra; si sale en la prensa del corazón, con muchos seguidores en El Muelle, donde la foto se queda unos días; si lo cuenta la persona con la que estuviste; "
                       "por pistas, como llegar tarde, otro perfume o los mensajes del móvil; o si contrata a un detective privado, que lo hace cuando se fía poco de ti y te "
                       "sigue unos días: a veces notas que te siguen. Cuanta más confianza os tenéis, menos vigila; con poca, o con la sospecha de alguna pista, más. "
                       "Lo que no descubre en unos diez días ya no cuenta, pero puede descubrirlo días después. Con al momento, como antes: a veces se entera en el acto, "
                       "esté donde esté. Con difícil de pillar, como realista pero mucho más difícil. Igual para cualquier protagonista y pareja. "
                       "Cámbialo con las flechas izquierda y derecha. En un servidor en línea, como antes."),
                    depende=D("adultos", "pareja_familiar", cuando=lambda c: c["adultos"] or c["pareja_familiar"], cadena=False))]
