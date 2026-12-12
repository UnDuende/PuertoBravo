"""El arte de crear caos (1.8.4, issue 92): golpear y destrozar vehículos y atacar a la gente de la calle, con
consecuencias. Opciones en Combate y dificultad: «Puedes atacar a la gente de la calle» (sí o no), «Puedes golpear y
destrozar vehículos» (sí o no), «Cómo reacciona la gente a la que atacas» (variado, huyen o valientes) y «Dureza de las
consecuencias del caos» (normal, suave o dura).

Sobre lo que ya había (combate.py, calle.py, testigos.py, crimen_memoria.py...), sin duplicarlo:
- Vehículos. A pie, con los puños o un arma cuerpo a cuerpo, el ataque de siempre (Espacio) da al vehículo que tengas
  pegado si no hay nadie a tu alcance; a tiros, se fija con Mayúsculas Q (fijar a cualquiera, que ahora recorre también
  los aparcados cercanos) o en el menú de acciones del mando. Cada golpe suena a chapa o a bala; a veces revienta un
  cristal; en un aparcado puede saltar la alarma; con poca vida echa humo (sonido «humo_motor»), y al acabarse arde y
  explota como siempre. Los puños hacen poco y a veces te duele la mano.
  Quien va dentro reacciona: huye en el coche, se baja y huye a pie, se baja a pegarte (a veces con un bate) o se encierra
  y llama a la policía. Del aparcado puede salir el dueño o la dueña: te encara, llama a la policía o te graba. Si el
  coche explota con alguien dentro, es un homicidio.
- Peatones. Al atacar a alguien de la calle (el golpe y la búsqueda de siempre), cada cual reacciona a su manera: huye,
  se defiende a puñetazos (y si no puede más, huye), o grita pidiendo auxilio. Quien queda malherido se queda en el suelo
  pidiendo una ambulancia, que acude. A veces otro peatón se mete por medio para defenderle, o alguien graba la escena.
  Con un arma de fuego en la mano casi nadie te planta cara; la gente mayor no se pelea.
- Consecuencias, según la dureza: la búsqueda (solo si alguien lo ve, como cualquier delito; daños leves, graves por
  encima de cierto valor, el incendio y el coche patrulla, que se ve siempre), la denuncia de quien llama o de la víctima
  que nadie vio, el seguro (si te han reconocido, la aseguradora te reclama la reparación y se cobra al detenerte), la
  fama en la calle (sube), el prestigio con los vecinos y la doble vida (bajan y se sospecha), el estrés y la voz de la
  conciencia, los rumores y las pruebas (sucesos «vandalismo» y «coche_quemado» en crimen_memoria.json), el periódico de
  mañana (titulares de coches destrozados y quemados en mundo_cuenta.json), el sumario del juicio (cada delito con su
  nombre) y las enemistades: quien te reconoció puede cruzarse contigo días después en su barrio, y encararte o
  denunciarte.

En un servidor en línea los peatones y la policía los lleva el servidor: allí atacar a la gente es lo de siempre, y las
reacciones nuevas de la gente, el seguro y las enemistades solo se juegan sin conexión. Destrozar los coches del tráfico
común se juega si el servidor tiene las heridas encendidas y sabe arbitrarlo (contenido.py): él valida cada golpe y, con
las heridas en común, su dado decide cómo reacciona quien conduce y los demás lo oyen (contenido_arbitro.py). Si no, el
juego dice por qué. Todo vale igual para hombres y
mujeres: conductores, dueños, víctimas y quienes intervienen son de los dos sexos. Los números y las frases están en
data/datos/caos.json, editables con el editor de mods.
"""
import random

from . import contenido
from .ajustes import Ajustes
from .i18n import tr

AJ = Ajustes("caos", {
    "factor_punos": 0.35, "factor_cuerpo": 0.8, "factor_bala": 0.55, "margen_coche": 2, "fijar_aparcados_metros": 40,
    "mano_prob": 30, "mano_dano": 3, "cristal_prob_punos": 12, "cristal_prob": 35, "cristal_prob_bala": 25, "cristales": 4,
    "alarma_prob": 35, "alarma_segundos": 20, "humo_pct": 30, "danos_pct_valor": 60, "precio_serie": 6000,
    "leve_euros": 400, "puntos_leve": 0.8, "puntos_grave": 2, "puntos_incendio": 3.5, "puntos_patrulla": 3, "puntos_ocupante": 4, "puntos_denuncia": 1.5,
    "conductor_huye": 40, "conductor_baja": 25, "conductor_ataca": 20, "conductor_llama": 15, "conductor_bate_prob": 25, "con_arma_valor": 20, "huye_vel": 16,
    "dueno_prob": 40, "dueno_alarma_prob": 30, "dueno_min": 5, "dueno_max": 14, "dueno_radio": 70, "dueno_encara": 35, "dueno_llama": 45, "dueno_graba": 20,
    "llamada_segundos": 25,
    "peaton_huye": 50, "peaton_defiende": 20, "peaton_auxilio": 30, "valiente_caracter": 60, "mayor_edad": 68,
    "rendirse_pct": 35, "herido_pct": 50, "herido_prob": 45, "intervenir_prob": 25, "intervenir_radio": 22, "graban_prob": 30,
    "denuncia_victima_prob": 65, "reconocer_prob": 40, "seguro_pct": 100,
    "fama_vehiculo": 0.5, "fama_peaton": 1, "fama_quemado": 2, "prestigio_vehiculo": 1, "prestigio_peaton": 2,
    "sospecha_vehiculo": 3, "sospecha_peaton": 5, "estres_vehiculo": 2, "estres_peaton": 4, "conciencia_prob": 50, "conciencia_cada": 90,
    "rencor_prob": 35, "rencor_dias": 10, "rencor_max": 8, "rencor_cada": 25, "rencor_encuentro_prob": 12, "rencor_encara": 50,
    "suave": 0.5, "dura": 1.6, "valientes_factor": 2, "aviso_cada": 6,
}, {
    "frases_abollado": [tr("{coche}: la chapa, abollada.")],
    "frases_destrozado": [tr("{coche}: sin lunas y con la chapa destrozada.")],
    "frases_humo": [tr("{coche} echa humo por el capó: un poco más y arde.")],
    "frases_alarma": [tr("¡Salta la alarma de {coche}!")],
    "frases_mano": [tr("Te duelen los nudillos: la chapa es más dura que tu mano.")],
    "frases_conductor_huye": [tr("{h:El conductor|La conductora} pisa a fondo y se larga de allí.")],
    "frases_conductor_baja": [tr("{h:El conductor|La conductora} abre la puerta, salta del coche y echa a correr.")],
    "frases_conductor_ataca": [tr("{h:El conductor|La conductora} se baja hech{o} una furia: «¡Te vas a enterar!».")],
    "frases_conductor_llama": [tr("{h:El conductor|La conductora} echa el seguro y llama a la policía sin quitarte ojo.")],
    "frases_dueno_sale": [tr("{Quien} sale corriendo de un portal: es {h:el dueño|la dueña} de {coche}.")],
    "frases_dueno_encara": [tr("«¡Mi coche!». {h:El dueño|La dueña} se te echa encima.")],
    "frases_dueno_llama": [tr("{h:El dueño|La dueña} se queda a distancia y llama a la policía. Te ha visto bien la cara.")],
    "frases_dueno_graba": [tr("{h:El dueño|La dueña} te graba con el móvil desde la acera.")],
    "frases_denuncia": [tr("La llamada ha llegado a la policía: te han denunciado.")],
    "frases_peaton_defiende": [tr("{Quien} no se deja: te planta cara a puñetazos.")],
    "frases_peaton_auxilio": [tr("{Quien} grita: «¡Socorro! ¡Que alguien llame a la policía!».")],
    "frases_peaton_rinde": [tr("{Quien} no puede más y sale corriendo.")],
    "frases_herido": [tr("{Quien} se queda en el suelo, malherid{o}, y pide a gritos una ambulancia.")],
    "frases_interviene": [tr("{Quien} se mete por medio: «¡Déjal{lo} en paz!».")],
    "frases_graban": [tr("Alguien lo graba todo con el móvil desde la otra acera.")],
    "frases_ocupante": [tr("{h:El conductor|La conductora} seguía dentro de {coche}. No ha salido.")],
    "frases_conciencia": [tr("¿Y eso para qué? No te había hecho nada.")],
    "frases_seguro": [tr("Una carta de la aseguradora de {quien}: han pagado los destrozos y te reclaman {euros} euros. Si te detienen, se cobrará con la multa.")],
    "frases_indemnizacion": [tr(" Además, pagas {euros} euros por los destrozos que reclamaba la aseguradora.")],
    "frases_rencor_aparece": [tr("{Quien} te reconoce en la calle: «¡Tú! ¡Tú eres quien me {que}!».")],
    "frases_rencor_encara": [tr("Y no se queda en palabras: viene a por ti.")],
    "frases_rencor_denuncia": [tr("Saca el móvil y llama a la policía delante de ti.")],
    "que_peaton": [tr("pegó el otro día")],
    "que_coche": [tr("destrozó el coche")],
    "frases_solo_sin_conexion": [tr("Destrozar vehículos y las reacciones nuevas de la gente al atacarla solo se juegan sin conexión: aquí lo arbitra el servidor.")],
    "frases_reconocido": [tr("Te han reconocido: ya saben quién eres.")],
}, cero=("mano_prob", "mano_dano", "cristal_prob_punos", "cristal_prob", "cristal_prob_bala", "cristales", "alarma_prob", "humo_pct", "puntos_leve", "puntos_grave",
         "puntos_incendio", "puntos_patrulla", "puntos_ocupante", "puntos_denuncia", "conductor_huye", "conductor_baja", "conductor_ataca", "conductor_llama",
         "conductor_bate_prob", "con_arma_valor", "dueno_prob", "dueno_alarma_prob", "dueno_encara", "dueno_llama", "dueno_graba", "peaton_huye", "peaton_defiende",
         "peaton_auxilio", "herido_prob", "intervenir_prob", "graban_prob", "denuncia_victima_prob", "reconocer_prob", "seguro_pct", "fama_vehiculo", "fama_peaton",
         "fama_quemado", "prestigio_vehiculo", "prestigio_peaton", "sospecha_vehiculo", "sospecha_peaton", "estres_vehiculo", "estres_peaton", "conciencia_prob",
         "rencor_prob", "rencor_encuentro_prob", "rencor_encara", "margen_coche", "fijar_aparcados_metros", "suave"))


# ====================================================================== opciones y estado
def _op(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError):
        return serie


def peatones_ok(p):
    return bool(_op(p, "caos_peatones", True))


def en_red(p):
    return bool(getattr(p, "en_servidor", False))


def vehiculos_ok(p):
    return bool(_op(p, "caos_vehiculos", True)) and contenido.juega(p, "destrozos", "destrozos")


def factor(p):
    """La dureza de las consecuencias: suave, normal o dura."""
    d = _op(p, "caos_consecuencias", "normal")
    return AJ("suave") if d == "suave" else AJ("dura") if d == "dura" else 1.0


def estado(p):
    """Lo que se guarda con la partida: {"deuda", "aseguradoras", "rencores", "dia_rencor"}."""
    c = getattr(p.j, "caos", None)
    if not isinstance(c, dict):
        c = p.j.caos = {}
    c.setdefault("deuda", 0)
    c.setdefault("reclamado", [])
    c.setdefault("rencores", [])
    return c


def _rt(p):
    """Lo que dura solo esta sesión: las llamadas pendientes, los dueños que vienen y los humos."""
    r = getattr(p, "_caos_rt", None)
    if r is None:
        r = p._caos_rt = {"pendientes": [], "humos": [], "t_aviso": -99.0, "t_conciencia": -999.0, "t_rencor": 0.0, "aviso_red": False, "t_mano": -99.0}
    return r


def _huecos(texto, g, **kw):
    from .crimen_memoria import huecos
    return huecos(texto, g, **kw)


def _frase(k, g="h", **kw):
    return _huecos(AJ.frase(k), g, **kw)


def _decir(p, texto, cada=True):
    """Lo que pasa, sin saturar al lector."""
    rt = _rt(p)
    if cada and p.t - rt["t_aviso"] < AJ("aviso_cada") * 0.5:
        return
    rt["t_aviso"] = p.t
    p.decir(" ".join(str(texto).split()))


def _quien(q):
    from . import calle
    return calle.quien(q, minuscula=True)


def _g(q):
    from . import calle
    return calle.genero_de(q)


def _elegir(pesos, tirada=None):
    """Una de las claves, según su peso. tirada: el dado, de 0 a 1, si no lo tira el juego (el del servidor)."""
    pesos = [(k, max(0.0, float(w))) for k, w in pesos if w and w > 0]
    total = sum(w for _k, w in pesos)
    if total <= 0:
        return None
    r = (random.random() if tirada is None else float(tirada)) * total
    for k, w in pesos:
        r -= w
        if r <= 0:
            return k
    return pesos[-1][0]


def _reacciones(p):
    return _op(p, "caos_reacciones", "variadas")


def _testigos(p, x, y, sin=None):
    vista = p.cl_vista() if hasattr(p, "cl_vista") else 1.0
    return any(q is not sin and not q.muerto and ((q.tipo == "civil" and q.dist(x, y) < 35 * vista) or (q.tipo == "policia" and q.dist(x, y) < 80 * vista))
               for q in p.personas)


def _barrio_id(p, x, y):
    b = p.cm_barrio(x, y) if hasattr(p, "cm_barrio") else None
    return b["id"] if b else ""


def _arma(p, ident):
    return ident if ident in getattr(p, "armas_d", {}) else None


def _persona(p, x, y, g=None, nombre=None):
    """Una persona de la calle nueva, de hombre o de mujer, con su ficha y su voz."""
    from .charla import ficha
    from .entidades import Persona
    q = Persona("civil", *p.mundo.punto_libre(x, y))
    g = g or random.choice("hm")
    q.tono = random.uniform(1.22, 1.42) if g == "m" else random.uniform(0.80, 0.98)
    f = ficha(q)
    f["genero"] = g
    if nombre:
        f["nombre"] = nombre
    else:
        from . import gente as G
        f["nombre"] = random.choice(G.nombres(g))
    q.activo = True
    p.personas.append(q)
    return q


def _atacar_tu(q, arma=None):
    """Alguien de la calle va a por ti: con los puños (o lo que lleve). Sigue siendo de la calle: tumbarle es un homicidio."""
    q.hostil, q.estado, q.activo, q.arma = True, "ataca", True, arma
    q.provocado = True
    q.bloque = None
    q.caos = "defiende"


def _huir(p, q, segundos=12, grito=True):
    q.hostil = False
    q.estado, q.t_estado = "huye", segundos
    q.bloque = None
    if grito:
        p.voz_persona(q, "grito", vol=0.9)


# ====================================================================== consecuencias comunes
def _conciencia(p):
    """La voz de la conciencia, a veces y sin repetirse."""
    rt = _rt(p)
    if random.random() * 100 >= AJ("conciencia_prob") or p.t - rt["t_conciencia"] < AJ("conciencia_cada"):
        return
    try:
        from . import mente
        if not mente.voces_activas(p):
            return
        v = next((x for x in mente.VOCES if x.get("id") == "conciencia"), None)
    except Exception:
        return
    if v is None:
        return
    rt["t_conciencia"] = p.t
    p.mv_susurro(v, AJ.frase("frases_conciencia"))


def _consecuencias(p, que):
    """Fama, prestigio, doble vida y estrés de un destrozo o una agresión. que: vehiculo, peaton o quemado."""
    f = factor(p)
    fama = AJ("fama_" + que)
    if fama:
        p.cambiar_reputacion(fama * f)
    pre = AJ("prestigio_" + ("peaton" if que == "peaton" else "vehiculo"))
    if pre and hasattr(p, "cambiar_ciudadania"):
        p.cambiar_ciudadania(-pre * f)
    sos = AJ("sospecha_" + ("peaton" if que == "peaton" else "vehiculo"))
    if sos and hasattr(p, "hon_sospechar"):
        p.hon_sospechar(sos * f)
    es = AJ("estres_" + ("peaton" if que == "peaton" else "vehiculo"))
    if es and hasattr(p, "mv_estres"):
        try:
            p.mv_estres(es * f, callar=True)
        except Exception:
            pass
    _conciencia(p)


def _rencor(p, nombre, g, que, x, y):
    """Quien te ha reconocido no lo olvida: puede cruzarse contigo en su barrio estos días."""
    if random.random() * 100 >= AJ("rencor_prob"):
        return
    c = estado(p)
    c["rencores"].append({"n": str(nombre), "g": g, "que": que, "barrio": _barrio_id(p, x, y), "mapa": p.mundo.id, "dia": p.dia})
    del c["rencores"][:-max(1, AJ.entero("rencor_max"))]


def _reclamar(p, v, euros, quien):
    """La aseguradora sabe quién has sido: lo que vale el destrozo pasa a ser tuyo."""
    if p.res_cubierto():
        return                                                   # en un encargo especial, lo paga la comisaría (reserva_policia.py)
    n = int(round(max(0.0, euros) * AJ("seguro_pct") / 100.0 * factor(p)))
    if n <= 0:
        return
    c = estado(p)
    c["deuda"] = int(c.get("deuda", 0)) + n
    c["reclamado"].append({"dia": p.dia, "euros": n, "quien": str(quien)})
    del c["reclamado"][:-20]


def _identificado(p, v, nombre, g, x, y):
    """Te ha visto la cara quien sabe a quién reclamar: el seguro y la enemistad."""
    if getattr(v, "caos_id", False):
        return
    v.caos_id = True
    v.caos_quien = nombre
    _reclamar(p, v, getattr(v, "caos_euros", 0.0), nombre)
    v.caos_reclamado = getattr(v, "caos_euros", 0.0)
    _rencor(p, nombre, g, "coche", x, y)


def _denuncia_luego(p, puntos, texto, quien=None):
    """Una llamada a la policía que llega al rato, si quien llama sigue vivo."""
    if texto in (tr("daños a un vehículo"),) and p.res_cubierto():
        return                                                   # en un encargo especial, la comisaría responde (reserva_policia.py)
    _rt(p)["pendientes"].append({"tipo": "denuncia", "t": p.t + AJ("llamada_segundos"), "puntos": puntos, "texto": texto, "q": quien})


# ====================================================================== a quién se puede fijar o golpear
def excluir_peaton(p, q):
    """Con la opción en no, la gente de la calle que no te ha hecho nada no se fija ni se golpea."""
    return (not peatones_ok(p)) and q.tipo == "civil" and not q.hostil and not getattr(q, "sospechoso", False)


def es_patrulla(p, v):
    return p.es_patrulla(v) or v.modelo.get("trabajo") == "vigilante"


def _de_la_calle(p, v):
    """Un vehículo de la calle que no es tuyo ni de una misión: el que se puede destrozar."""
    return (v is not p.j.veh and not v.muerto and v.tag is None and not v.hostil and not p.es_mio(v) and not getattr(v, "volando", False)
            and not getattr(v, "propio", False) and not getattr(v, "red_dueno", False))


def fijable(p, v, x, y):
    """Mayúsculas Q (fijar a cualquiera) recorre también los vehículos aparcados cercanos."""
    return vehiculos_ok(p) and v.ia == "aparcado" and _de_la_calle(p, v) and v.dist(x, y) < AJ("fijar_aparcados_metros")


def _aviso_red(p):
    rt = _rt(p)
    if not rt["aviso_red"]:
        rt["aviso_red"] = True
        p.decir(contenido.fuera(p, "destrozos", "destrozos") or AJ.frase("frases_solo_sin_conexion"))


def golpe_a_mano(p, a, x, y):
    """Con un arma cuerpo a cuerpo (o los puños) y nadie a tu alcance: el vehículo que tienes pegado. True si le das."""
    if p.j.veh:
        return False
    cand = [v for v in p.vehiculos if _de_la_calle(p, v) and v.ardiendo < 0 and v.dist(x, y) <= float(a.get("alcance", 2.5)) + AJ("margen_coche")]
    if not cand:
        return False
    if not contenido.juega(p, "destrozos", "destrozos"):
        _aviso_red(p)
        return False
    if not vehiculos_ok(p):
        return False
    v = min(cand, key=lambda o: o.dist(x, y))
    golpear(p, v, a, False)
    return True


def vehiculo_herido(p, v, a, fuego):
    """El ataque de siempre ha dado en un vehículo (combate.atacar). Si es uno de la calle, lo lleva este módulo."""
    if not _de_la_calle(p, v) or not vehiculos_ok(p):
        return False
    golpear(p, v, a, fuego)
    return True


# ====================================================================== destrozar un vehículo
def golpear(p, v, a, fuego):
    j = p.j
    if fuego:
        p.son("bala_impacto", xy=(v.x, v.y), ref=10, maxd=150)
        dano = float(a["dano"]) * AJ("factor_bala")
    else:
        punos = a.get("id") == "punos"
        fuerza = p.vp_fuerza() if hasattr(p, "vp_fuerza") else 1.0
        dano = float(a["dano"]) * (AJ("factor_punos") if punos else AJ("factor_cuerpo")) * fuerza
        p.son("golpe_chapa", xy=(v.x, v.y), ref=6, maxd=60, vol=0.9 if not punos else 0.6, tono=random.uniform(0.85, 1.15))
        if a.get("sonido") and not punos:
            p.son(a["sonido"], xy=(v.x, v.y), ref=6, vol=0.5)
        if punos and random.random() * 100 < AJ("mano_prob"):
            rt = _rt(p)
            if p.t - rt["t_mano"] > 8:
                rt["t_mano"] = p.t
                p.danar_jugador(AJ("mano_dano"), None)
                _decir(p, AJ.frase("frases_mano"), cada=False)
    antes = v.salud / max(1.0, v.salud_max)
    p.danar_vehiculo(v, dano)
    if del_servidor(v):                                          # el daño lo lleva el servidor: aquí, lo que se espera hasta que lo diga
        v.salud = max(0.0, v.salud - dano)
    tras_golpe(p, v, dano, antes, fuego, a.get("id") == "punos")


def _precio(v):
    for k in ("precio", "valor"):
        try:
            n = float(v.modelo.get(k) or 0)
        except (TypeError, ValueError):
            n = 0
        if n > 0:
            return n
    return AJ("precio_serie")


def tras_golpe(p, v, dano, antes, fuego=False, punos=False):
    """Lo que pasa después de cada golpe a un vehículo de la calle: cristales, alarma, estado, quien va dentro y la ley."""
    j = p.j
    j.stats["caos_golpes_vehiculo"] = j.stats.get("caos_golpes_vehiculo", 0) + 1
    v.caos_t = p.t
    primero = not getattr(v, "caos", False)
    v.caos = True
    nombre = v.nombre
    # cristales
    prob = AJ("cristal_prob_bala") if fuego else AJ("cristal_prob_punos") if punos else AJ("cristal_prob")
    if getattr(v, "caos_cristales", 0) < AJ.entero("cristales") and random.random() * 100 < prob:
        v.caos_cristales = getattr(v, "caos_cristales", 0) + 1
        p.son("cristal", xy=(v.x, v.y), ref=12, maxd=120, vol=0.8)
    # la alarma de un aparcado
    if v.ia == "aparcado" and v.alarma is None and not getattr(v, "caos_alarma", False) and not v.muerto:
        v.caos_alarma = True
        if v.con_alarma or random.random() * 100 < AJ("alarma_prob"):
            v.alarma = p.son("alarma", bucle=True, xy=(v.x, v.y), ref=8, maxd=110, vol=0.8)
            v.t_alarma = AJ("alarma_segundos")
            _decir(p, AJ.frase("frases_alarma", coche=nombre), cada=False)
    # el valor del destrozo
    euros = float(dano) / max(1.0, v.salud_max) * _precio(v) * AJ("danos_pct_valor") / 100.0
    v.caos_euros = min(_precio(v), getattr(v, "caos_euros", 0.0) + euros)
    if getattr(v, "caos_id", False):                              # ya saben quién eres: lo que rompes de más, también te lo reclaman
        extra = v.caos_euros - getattr(v, "caos_reclamado", 0.0)
        if extra >= 1:
            _reclamar(p, v, extra, getattr(v, "caos_quien", ""))
            v.caos_reclamado = v.caos_euros
    # cómo queda
    ahora = max(0.0, v.salud) / max(1.0, v.salud_max)
    if not v.muerto and v.ardiendo < 0:
        if antes > AJ("humo_pct") / 100.0 >= ahora > 0:
            _humo(p, v)
            _decir(p, AJ.frase("frases_humo", coche=nombre), cada=False)
        elif antes > 0.5 >= ahora:
            _decir(p, AJ.frase("frases_destrozado", coche=nombre))
        elif antes > 0.75 >= ahora:
            _decir(p, AJ.frase("frases_abollado", coche=nombre))
    # la ley
    f = factor(p)
    if es_patrulla(p, v):
        if primero:
            p.delito(AJ("puntos_patrulla") * f, tr("daños a un coche patrulla"), siempre=True)
    else:
        nivel = getattr(v, "caos_nivel", 0)
        if nivel < 1:
            v.caos_nivel = 1
            p.delito(AJ("puntos_leve") * f, tr("daños a un vehículo"))
            p.cm_suceso("vandalismo", v.x, v.y)
        if getattr(v, "caos_nivel", 0) < 2 and v.caos_euros >= AJ("leve_euros"):
            v.caos_nivel = 2
            p.delito(AJ("puntos_grave") * f, tr("destrozos graves en un vehículo"))
    if primero:
        j.stats["coches_destrozados"] = j.stats.get("coches_destrozados", 0) + 1
        _consecuencias(p, "vehiculo")
        if (v.ia == "trafico" or del_servidor(v) and not contenido.comun(p, "destrozos")) and getattr(v, "ocupado", False):
            _conductor(p, v, fuego)                              # en común, el dado lo tira el servidor (destrozo_servidor)
        elif v.ia == "aparcado" and not es_patrulla(p, v):
            prob = AJ("dueno_prob") + (AJ("dueno_alarma_prob") if v.alarma is not None else 0)
            if random.random() * 100 < prob:
                _rt(p)["pendientes"].append({"tipo": "dueno", "t": p.t + random.uniform(*sorted((AJ("dueno_min"), AJ("dueno_max")))), "v": v,
                                             "x": v.x, "y": v.y, "nombre": nombre, "mapa": p.mundo.id})


def _humo(p, v):
    if getattr(v, "caos_humo", None) is not None:
        return
    v.caos_humo = p.son("humo_motor", bucle=True, xy=(v.x, v.y), ref=6, maxd=60, vol=0.7)
    _rt(p)["humos"].append(v)


def _pesos_conductor(p, fuego, lista):
    r = _reacciones(p)
    pesos = []
    for k in lista:
        w = AJ(k)
        if r == "huyen":
            w = w if k.endswith(("huye", "baja")) else 0
        elif r == "valientes" and k.endswith(("ataca", "encara", "llama", "graba")):
            w *= AJ("valientes_factor")
        if fuego and k.endswith(("ataca", "encara")):
            w *= AJ("con_arma_valor") / 100.0
        pesos.append((k, w))
    return pesos


def del_servidor(v):
    """¿Es un coche del tráfico común de un servidor? Lo mueve el servidor, no este juego."""
    return getattr(v, "tr_id", None) is not None and getattr(v, "ia", None) == "servidor"


def destrozo_servidor(p, m, mio):
    """El servidor cuenta cómo va un coche del tráfico común que alguien golpea (contenido_arbitro.py): su estado para todos;
    a quien golpea, la primera vez, el dado de cómo reacciona quien conduce; a los demás que están cerca, el golpe."""
    v = ((getattr(p, "sv", None) or {}).get("trafico") or {}).get(m.get("tr"))
    if v is not None and not v.muerto:
        try:
            v.salud = min(v.salud, max(0.0, v.salud_max * float(m.get("pct", 100)) / 100.0))
        except (TypeError, ValueError):
            pass
    if not mio:
        try:
            x, y = float(m.get("x", 0)), float(m.get("y", 0))
        except (TypeError, ValueError):
            return
        p.son("golpe_chapa", xy=(x, y), ref=6, maxd=80, vol=0.8, tono=random.uniform(0.85, 1.15))
        return
    if v is not None and m.get("r") is not None and not v.muerto and vehiculos_ok(p):
        _conductor(p, v, False, tirada=m.get("r"))


def _conductor(p, v, fuego, tirada=None):
    """Quien va al volante del coche que golpeas reacciona. tirada: el dado del servidor, en un coche del tráfico común, que
    sigue moviéndolo él (huye para todos si el dado lo dice, y si no, sigue su camino: aquí se oye cómo reacciona)."""
    g = random.choice("hm")
    v.caos_g = g
    que = _elegir(_pesos_conductor(p, fuego, ("conductor_huye", "conductor_baja", "conductor_ataca", "conductor_llama")), tirada) or "conductor_huye"
    x, y = v.x, v.y
    if que == "conductor_huye":
        p.son("frenazo", xy=(x, y), ref=8, maxd=90, vol=0.7)
        p.son(v.modelo.get("claxon", "claxon"), xy=(x, y))
        if not del_servidor(v):
            v.vel = max(abs(v.vel), AJ("huye_vel"))
        _decir(p, _frase("frases_conductor_huye", g), cada=False)
        return
    if not del_servidor(v):
        v.vel = 0.0
        v.ia = None                                              # se queda parado en mitad de la calle
    if que == "conductor_llama":
        _decir(p, _frase("frases_conductor_llama", g), cada=False)
        _denuncia_luego(p, AJ("puntos_denuncia") * factor(p), tr("daños a un vehículo"))
        _identificado(p, v, _nombre_de(g), g, x, y)
        return
    if not del_servidor(v):
        v.ocupado = False
        v.en_marcha = True
    p.son_puerta(v, xy=(x, y))
    q = _persona(p, x + 2, y + 2, g)
    if que == "conductor_baja":
        _huir(p, q)
        _decir(p, _frase("frases_conductor_baja", g), cada=False)
    else:
        arma = _arma(p, "bate") if random.random() * 100 < AJ("conductor_bate_prob") else None
        _atacar_tu(q, arma)
        p.voz_persona(q, "grito", vol=1.0)
        _decir(p, _frase("frases_conductor_ataca", g), cada=False)
        _identificado(p, v, q.ficha["nombre"], g, x, y)


def _nombre_de(g):
    from . import gente as G
    return f"{random.choice(G.nombres(g))} {random.choice(G.lista('apellidos'))}"


def _llega_dueno(p, ev):
    v = ev["v"]
    px, py = p.pos()
    if ev.get("mapa") != p.mundo.id or abs(ev["x"] - px) + abs(ev["y"] - py) > AJ("dueno_radio") * 1.5 or p.mision or p.j.veh is v:
        return
    q = _persona(p, ev["x"] + 3, ev["y"] + 3)
    g = _g(q)
    p.voz_persona(q, "grito", vol=1.0)
    _decir(p, _frase("frases_dueno_sale", g, quien=_quien(q), coche=ev["nombre"]), cada=False)
    que = _elegir(_pesos_conductor(p, False, ("dueno_encara", "dueno_llama", "dueno_graba"))) or "dueno_llama"
    if _reacciones(p) == "huyen":
        que = "dueno_llama"
    if que == "dueno_encara":
        _atacar_tu(q)
        p.decir(_frase("frases_dueno_encara", g))
    else:
        q.estado, q.t_estado, q.bloque = "quieto", 60, None
        p.decir(_frase("frases_" + que, g))
        _denuncia_luego(p, AJ("puntos_denuncia") * factor(p), tr("daños a un vehículo"), q)
    _identificado(p, v, q.ficha["nombre"], g, ev["x"], ev["y"])


def al_explotar(p, v):
    """Un vehículo de la calle que has destrozado revienta (combate.explotar): el incendio y quien seguía dentro."""
    if not vehiculos_ok(p) or not _de_la_calle(p, v):
        return
    reciente = getattr(v, "caos", False) or p.t - getattr(p, "_t_ultimo_ataque", -999.0) < 10
    if not reciente:
        return
    j = p.j
    f = factor(p)
    _parar_humo(v)
    j.stats["coches_quemados"] = j.stats.get("coches_quemados", 0) + 1
    if es_patrulla(p, v):
        p.delito(AJ("puntos_patrulla") * f, tr("incendio de un coche patrulla"), siempre=True)
    else:
        p.delito(AJ("puntos_incendio") * f, tr("incendio de un vehículo"))
    p.cm_suceso("coche_quemado", v.x, v.y)
    _consecuencias(p, "quemado")
    if getattr(v, "caos_id", False):
        _reclamar(p, v, _precio(v) - getattr(v, "caos_reclamado", 0.0), getattr(v, "caos_quien", ""))
        v.caos_reclamado = _precio(v)
    if v.ia == "trafico" and getattr(v, "ocupado", False) or getattr(v, "ia", "x") is None and getattr(v, "ocupado", False):
        g = getattr(v, "caos_g", None) or random.choice("hm")
        v.ocupado = False
        j.stats["caos_ocupantes"] = j.stats.get("caos_ocupantes", 0) + 1
        p.delito(AJ("puntos_ocupante") * f, tr("homicidio"))
        from .entidades import Persona
        victima = Persona("civil", v.x, v.y)
        victima.tono = 1.3 if g == "m" else 0.9
        p.cm_suceso("homicidio", v.x, v.y, victima=victima)
        p.aviso_ambulancia(v.x, v.y)
        p.decir(_frase("frases_ocupante", g, coche=v.nombre))


def _parar_humo(v):
    c = getattr(v, "caos_humo", None)
    if c is not None:
        c.parar()
    v.caos_humo = None


# ====================================================================== atacar a la gente
def _ficha(q):
    from .charla import ficha
    return ficha(q)


def _valiente(q):
    from . import gente as G
    try:
        return float(G.caracter(_ficha(q)["caracter"]).get("valor", 0.5)) * 100 >= AJ("valiente_caracter")
    except Exception:
        return False


def peaton_herido(p, q, dano, atropello=False):
    """Has herido a alguien de la calle que sigue vivo (combate.danar_persona). True si este módulo ya ha decidido qué
    hace (y no hay que asustarle sin más)."""
    if atropello or en_red(p) or getattr(q, "pe_id", None) is not None or q.tag is not None or q.tipo != "civil":
        return False
    if getattr(q, "agresor", False) and not getattr(q, "provocado", False):
        return False                                             # te atacó primero: es defensa propia, lo de siempre
    j = p.j
    x, y = q.x, q.y
    g = _g(q)
    ratio = max(0.0, q.salud) / 50.0
    if getattr(q, "caos", None) is None:                        # el primer golpe: cada cual reacciona a su manera
        j.stats["caos_peatones"] = j.stats.get("caos_peatones", 0) + 1
        con_fuego = p.armas_d.get(j.arma or "punos", {}).get("tipo") == "fuego"
        r = _reacciones(p)
        f = _ficha(q)
        pesos = {"huye": AJ("peaton_huye"), "defiende": AJ("peaton_defiende"), "auxilio": AJ("peaton_auxilio")}
        if r == "huyen":
            pesos = {"huye": 1, "defiende": 0, "auxilio": 0}
        elif r == "valientes":
            pesos["defiende"] *= AJ("valientes_factor")
            pesos["auxilio"] *= AJ("valientes_factor")
        if _valiente(q):
            pesos["defiende"] *= 2
        if con_fuego:
            pesos["defiende"] *= AJ("con_arma_valor") / 100.0
        if int(f.get("edad", 30)) >= AJ("mayor_edad"):
            pesos["defiende"] = 0
        que = _elegir(list(pesos.items())) or "huye"
        q.caos = que
        _consecuencias(p, "peaton")
        if not _testigos(p, x, y, sin=q) and random.random() * 100 < AJ("denuncia_victima_prob"):
            _denuncia_luego(p, AJ("puntos_denuncia") * factor(p), tr("agresión"), q)       # nadie lo vio, pero quien lo sufrió denuncia
        _rencor(p, f["nombre"], g, "peaton", x, y)
        if r != "huyen":
            _intervenir(p, q, con_fuego)
        if que == "defiende":
            _atacar_tu(q)
            p.voz_persona(q, "grito", vol=0.9)
            _decir(p, _frase("frases_peaton_defiende", g, quien=_quien(q)), cada=False)
            return True
        if que == "auxilio":
            p.asustar(q, 14, grito=1.0, callar=True)
            _decir(p, _frase("frases_peaton_auxilio", g, quien=_quien(q)), cada=False)
            if hasattr(p, "pedir_auxilio"):
                p.pedir_auxilio()
            return True
        return False
    if q.caos == "defiende" and q.hostil and ratio * 100 < AJ("rendirse_pct"):
        _huir(p, q)
        q.caos = "rinde"
        _decir(p, _frase("frases_peaton_rinde", g, quien=_quien(q)))
        return True
    if q.caos in ("huye", "auxilio", "rinde") and not getattr(q, "caos_suelo", False) and ratio * 100 < AJ("herido_pct") and random.random() * 100 < AJ("herido_prob"):
        q.caos_suelo = True
        q.hostil = False
        q.estado, q.t_estado, q.bloque = "quieto", 1e9, None
        _decir(p, _frase("frases_herido", g, quien=_quien(q)), cada=False)
        p.aviso_ambulancia(x, y)
        return True
    return q.caos == "defiende" and q.hostil


def _intervenir(p, victima, con_fuego):
    """A veces otro peatón se mete por medio, o alguien lo graba."""
    x, y = victima.x, victima.y
    prob = AJ("intervenir_prob") * (AJ("valientes_factor") if _reacciones(p) == "valientes" else 1.0) * (AJ("con_arma_valor") / 100.0 if con_fuego else 1.0)
    cand = [q for q in p.personas if q is not victima and q.tipo == "civil" and not q.muerto and not q.hostil and q.tag is None
            and getattr(q, "caos", None) is None and getattr(q, "pe_id", None) is None and q.dist(x, y) < AJ("intervenir_radio")]
    if cand and random.random() * 100 < prob:
        q = min(cand, key=lambda o: o.dist(x, y))
        _atacar_tu(q)
        p.voz_persona(q, "grito", vol=0.9)
        lo = "a" if _g(victima) == "m" else "o"
        p.decir(_frase("frases_interviene", _g(q), quien=_quien(q), lo=lo))
        return
    if cand and random.random() * 100 < AJ("graban_prob"):
        p.decir(AJ.frase("frases_graban"))
        if random.random() * 100 < AJ("reconocer_prob") * 2:
            p.decir(AJ.frase("frases_reconocido"))
            _denuncia_luego(p, AJ("puntos_denuncia") * factor(p), tr("agresión"))


def peaton_muere(p, q, atropello=False):
    """Alguien de la calle ha muerto por tu mano (el homicidio ya lo cuenta combate): la conciencia y la fama."""
    if atropello or en_red(p) or q.tag is not None:
        return
    if getattr(q, "caos", None) is None:
        _consecuencias(p, "peaton")


# ====================================================================== cada fotograma, a medianoche y al detenerte
def actualizar(p, dt):
    rt = _rt(p)
    for v in list(rt["humos"]):
        c = getattr(v, "caos_humo", None)
        if v.muerto or v not in p.vehiculos or c is None or v.ardiendo >= 0:
            _parar_humo(v)
            rt["humos"].remove(v)
        else:
            c.mover(v.x, v.y)
    for ev in list(rt["pendientes"]):
        if p.t < ev["t"]:
            continue
        rt["pendientes"].remove(ev)
        if ev["tipo"] == "dueno":
            _llega_dueno(p, ev)
        elif ev["tipo"] == "denuncia":
            q = ev.get("q")
            if q is not None and q.muerto:
                continue
            p.delito(ev["puntos"], ev["texto"], denuncia=True)
            if not p.cfg["sin_policia"]:
                p.decir(AJ.frase("frases_denuncia"))
    rt["t_rencor"] -= dt
    if rt["t_rencor"] <= 0:
        rt["t_rencor"] = AJ("rencor_cada")
        _rencor_paso(p)


def _rencor_paso(p):
    """Quien te la tiene jurada se cruza contigo en su barrio."""
    if en_red(p) or p.mision or p.j.veh or p.mundo.tipo in ("mar", "recinto") or getattr(p, "transicion", False):
        return
    c = estado(p)
    c["rencores"] = [r for r in c["rencores"] if isinstance(r, dict) and p.dia - int(r.get("dia", 0)) <= AJ("rencor_dias")]
    x, y = p.pos()
    b = _barrio_id(p, x, y)
    aqui = [r for r in c["rencores"] if r.get("mapa") == p.mundo.id and r.get("barrio") == b and int(r.get("dia", 0)) < p.dia]
    if not aqui or random.random() * 100 >= AJ("rencor_encuentro_prob"):
        return
    r = random.choice(aqui)
    c["rencores"].remove(r)
    g = "m" if r.get("g") == "m" else "h"
    q = _persona(p, x + random.uniform(-8, 8), y + random.uniform(-8, 8), g, nombre=str(r.get("n", "")).split(" ")[0] or None)
    q.ficha["presentado"] = True
    que = AJ.frase("que_coche" if r.get("que") == "coche" else "que_peaton")
    p.voz_persona(q, "grito", vol=0.9)
    texto = _frase("frases_rencor_aparece", g, quien=_quien(q), que=que)
    if _reacciones(p) != "huyen" and random.random() * 100 < AJ("rencor_encara"):
        _atacar_tu(q)
        texto += " " + AJ.frase("frases_rencor_encara")
    else:
        q.estado, q.t_estado, q.bloque = "quieto", 30, None
        texto += " " + AJ.frase("frases_rencor_denuncia")
        _denuncia_luego(p, AJ("puntos_denuncia") * factor(p), tr("daños y agresiones denunciados"), q)
    p.decir(texto)


def dia(p):
    """A medianoche: la carta de la aseguradora por lo que te han reclamado hoy."""
    if en_red(p):
        return
    c = estado(p)
    hoy = [r for r in c["reclamado"] if isinstance(r, dict) and int(r.get("dia", -1)) == p.dia - 1]
    if hoy and c.get("avisado") != p.dia:
        n = sum(int(r.get("euros", 0)) for r in hoy)
        quien = hoy[-1].get("quien") or tr("quien sufrió los destrozos")
        c["avisado"] = p.dia
        p.decir(AJ.frase("frases_seguro", quien=quien, euros=n))


def olvidar_llamadas(p):
    """Las llamadas a la policía que aún no habían llegado se pierden: te han detenido, has caído o vuelves a empezar
    una misión. Lo que iban a denunciar ya no te pone en búsqueda cuando has salido de comisaría o del hospital."""
    rt = _rt(p)
    rt["pendientes"] = [ev for ev in rt["pendientes"] if ev.get("tipo") != "denuncia"]


def al_detener(p):
    """Te detienen: lo que reclamaba la aseguradora se cobra con la multa. Devuelve (euros, frase)."""
    c = estado(p)
    deuda = int(c.get("deuda", 0))
    if deuda <= 0 or en_red(p):
        return 0, ""
    n = min(int(p.j.dinero), deuda)
    p.j.dinero -= n
    c["deuda"] = deuda - n
    return n, (AJ.frase("frases_indemnizacion", euros=n) if n > 0 else "")


# ====================================================================== las opciones
def opciones(lista_p, si_no, D):
    """Las del caos, al final de Combate y dificultad (menus_juego.py)."""
    CON_ALGO = D("caos_peatones", "caos_vehiculos", cuando=lambda c: c["caos_peatones"] or c["caos_vehiculos"], cadena=False)
    return [
        si_no("caos_peatones", tr("Puedes atacar a la gente de la calle"),
              tr("Con sí, que es lo de serie, puedes pegar, herir y matar a cualquier peatón: con el ataque de siempre a quien tengas al lado, o fijándolo con Mayúsculas Q, que recorre a todos, "
                 "y en el mando con Fijar a cualquiera del menú de acciones. Cada cual reacciona a su manera, y tiene sus consecuencias. "
                 "Con no, tus golpes y tus disparos no van contra la gente que no te ha hecho nada, ni se la puede fijar; los atropellos y las explosiones siguen haciendo daño.")),
        si_no("caos_vehiculos", tr("Puedes golpear y destrozar vehículos"),
              tr("Con sí, que es lo de serie, a pie, con los puños o un arma cuerpo a cuerpo, el ataque da al vehículo que tienes pegado si no hay nadie a tu alcance; "
                 "a tiros, fija con Mayúsculas Q los aparcados cercanos o los que pasan. Se oye la chapa, los cristales, la alarma de los aparcados y, con poca vida, el humo del motor; al final arde y explota. "
                 "Quien va dentro puede huir, bajarse a pegarte o llamar a la policía, y del aparcado puede salir el dueño o la dueña. Con los puños se hace poco y a veces duele la mano. "
                 "Con no, solo se dañan los vehículos de las misiones y los enemigos, como antes. Solo sin conexión.")),
        lista_p("caos_reacciones", tr("Cómo reacciona la gente a la que atacas"),
                {"variadas": tr("cada cual a su manera"), "huyen": tr("todos huyen"), "valientes": tr("más gente planta cara")},
                tr("Cuando atacas a alguien o a su coche. Cada cual a su manera, que es lo de serie: unos huyen, otros se defienden a puñetazos o piden auxilio a gritos, "
                   "a veces otro peatón se mete por medio o alguien graba la escena, quien queda malherido pide una ambulancia, y los conductores huyen, se bajan a por ti o llaman a la policía. "
                   "Con un arma de fuego en la mano casi nadie te planta cara, y la gente mayor no se pelea. Con todos huyen, nadie se enfrenta a ti. "
                   "Con más gente planta cara, se defienden e intervienen el doble. Cámbialo con las flechas izquierda y derecha."), depende=CON_ALGO),
        lista_p("caos_consecuencias", tr("Dureza de las consecuencias del caos"),
                {"normal": tr("normal"), "suave": tr("suave"), "dura": tr("dura")},
                tr("Lo que te cuesta destrozar vehículos y atacar a la gente: la búsqueda si alguien lo ve, las denuncias de quien llama o de la víctima, lo que te reclama la aseguradora "
                   "si te han reconocido (se cobra con la multa al detenerte), la fama en la calle que sube, el aprecio de los vecinos que baja, las sospechas sobre tu doble vida, el estrés, "
                   "la voz de la conciencia, los rumores, el periódico, el juicio y quien te la tiene jurada y se cruza contigo días después. "
                   "Suave, la mitad; dura, algo más de la mitad más. Cámbialo con las flechas izquierda y derecha."), depende=CON_ALGO),
    ]
