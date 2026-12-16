"""Que te lleve alguien que conoces (1.8.3, foro). Opcional: Opciones, Vida, reputación y consecuencias, «Quién te puede
llevar en coche», con la confianza que hace falta y la charla por el camino como subopciones.

En la ficha de tu pareja, de una amistad o de un conocido de tu vida social (Vida social, en el móvil) le pides que te
lleve a donde elijas de la lista de lugares, o al destino que ya tienes en el GPS:

- en su coche: si estáis juntos, su coche está aparcado ahí al lado; si no, viene a buscarte por la calle y toca el
  claxon, como el chófer de la banda (misvehiculos.py) o como tu pareja cuando pasa a buscarte para una cita
  (recogida.py), con la misma maquinaria;
- o en el tuyo: le das las llaves y conduce tu coche (tiene que estar cerca, a pie).

Tú vas de pasajero con la F; el coche lo lleva el piloto del GPS. Por el camino te da conversación (frases según
seáis pareja o no, la hora y el tiempo), y si se lo pides en el móvil para donde estés o te lleva a otro sitio. Al
bajarte, se despide y se va (en tu coche, te devuelve las llaves y se va andando). Puede decir que no: según vuestra
relación, la hora (de madrugada cuesta más) y si te busca la policía. A quien no conoces no se lo puedes pedir.

Los números y las frases están en data/datos/social_foro.json, sección llevar_conocido. En un servidor en línea no hay
vida social, así que tampoco esto; en una localidad de otra época, tampoco.
"""
import random

from . import contenido
from .ajustes import Ajustes
from .i18n import tr

AJ = Ajustes("llevar_conocido", {
    "afinidad_amigos": 35, "afinidad_conocidos": 20, "confianza_baja": 0.6, "confianza_alta": 1.5,
    "si_base": 55, "si_afinidad": 45, "si_pareja": 30, "noche_desde": 1, "noche_hasta": 7, "noche_resta": 45, "busqueda_max": 0,
    "espera_min": 20, "espera_max": 50, "metros_tu_coche": 30,
    "charla_poca_min": 70, "charla_poca_max": 110, "charla_normal_min": 35, "charla_normal_max": 60, "charla_mucha_min": 18, "charla_mucha_max": 32,
    "afinidad_viaje": 2, "despedida_segundos": 3, "metros_junto": 6,
}, {
    "frases_si": [tr("«Claro, te llevo», te dice {n}. «Voy a por el coche.»")],
    "frases_si_telefono": [tr("{n} te contesta enseguida: «Paso a por ti. Tardo {cuanto}.»")],
    "frases_si_tu_coche": [tr("«Dame las llaves, que conduzco yo», te dice {n}.")],
    "frases_si_tu_coche_telefono": [tr("«Voy para allá andando. En {cuanto} estoy junto a tu coche», te escribe {n}.")],
    "frases_no": [tr("«Hoy no puedo, de verdad. Otro día», te dice {n}.")],
    "frases_no_noche": [tr("«¿Ahora? Son las tantas. Mañana, si quieres», te dice {n}, medio dormid{o}.")],
    "frases_no_policia": [tr("«¿Con la policía buscándote? Ni loc{o}», te dice {n}.")],
    "frases_llega": [tr("{n} para a tu lado y baja la ventanilla: «Sube.»")],
    "frases_llega_a_pie": [tr("{n} llega andando y te pide las llaves: «Venga, sube por tu lado.»")],
    "frases_espera": [tr("{n} te espera en el coche.")],
    "frases_marcha": [tr("{n} arranca: «Allá vamos.»")],
    "frases_llegada": [tr("{n}: «Ya hemos llegado.»")],
    "frases_destino": [tr("{n}: «¿A dónde te llevo?»")],
    "frases_adios": [tr("{n} se despide con la mano: «Ya me dirás.»")],
    "frases_adios_tu_coche": [tr("{n} se baja y te devuelve las llaves: «Tu coche, sano y salvo.»")],
    "frases_parar": [tr("{n} pone el intermitente y para en cuanto puede: «¿Aquí? Vale.»")],
    "frases_no_llega": [tr("{n} te escribe: «No encuentro cómo llegar hasta ahí. Lo siento.»")],
    "frases_charla": [tr("{n} te cuenta cómo le ha ido el día mientras conduce.")],
    "frases_charla_pareja": [tr("{n} te pone la mano en la rodilla en un semáforo, sin decir nada.")],
    "frases_charla_noche": [tr("{n} conduce despacio por las calles vacías: «Me gusta la ciudad a estas horas.»")],
    "frases_charla_lluvia": [tr("{n} pone el limpiaparabrisas al máximo: «Menudo día.»")],
    "frases_coche_gesto": [tr("{n} se ríe sin soltar el volante: «¿Aquí, en el coche? Eso, cuando bajemos.»")],
    "frases_coche_cita": [tr("{n}: «Ya vamos juntos. Dime a dónde quieres ir y te llevo; el plan, allí.»")],
    "frases_coche_noche": [tr("{n}: «¿En el coche? Ni hablar. Dime a qué casa o a qué hotel vamos, y allí.»")],
    "frases_coche_otro": [tr("{n}: «Eso no se hace con el coche en marcha. Cuando bajemos.»")],
}, cero=("noche_resta", "busqueda_max", "si_pareja", "si_afinidad", "afinidad_conocidos", "afinidad_viaje", "despedida_segundos", "si_base"))


def _h(t, pers, **kw):
    from .familia import huecos
    return huecos(t, pers, **kw)


def frase(k, pers, **kw):
    return _h(AJ.frase(k), pers, **kw)


def activo(p):
    from .mudanza import en_otra_epoca
    return p.cfg["llevar_conocidos"] != "no" and contenido.permite(p, "llevar_conocido") and p.vida_sentimental() and not en_otra_epoca(p)


def umbral(p):
    """La relación que hace falta, sin ser tu pareja, según la opción y su subopción de confianza."""
    base = AJ("afinidad_amigos") if p.cfg["llevar_conocidos"] == "amigos" else AJ("afinidad_conocidos")
    return base * {"baja": AJ("confianza_baja"), "alta": AJ("confianza_alta")}.get(p.cfg["llevar_confianza"], 1.0)


def puede(p, pid):
    """(sí o no, por qué no). A quien no conoces, nunca."""
    if not activo(p):
        return False, tr("Pedirle a alguien que te lleve está desactivado en Opciones.")
    pers = p.persona_social(pid)
    r = p.j.relaciones.get(pid)
    if pers is None or r is None:
        return False, tr("Aún no os conocéis.")
    if p.hielo_ex(r):
        return False, p.frase_hielo("pedir", pers)
    miedo = p.sis.agresion_social.rechazo_txt(pid, pers)       # le atacaste: ni te recoge ni te lleva (agresion_social.py)
    if miedo:
        return False, miedo
    if p.j.pareja == pid:
        return True, ""
    if p.cfg["llevar_conocidos"] == "pareja":
        return False, tr("Con la opción de quién te puede llevar en solo tu pareja, solo se lo puedes pedir a tu pareja.")
    if int(r.get("afinidad", 0)) < umbral(p):
        return False, tr("Aún no hay tanta confianza con {n} como para pedirle que te lleve.").format(n=pers["nombre"])
    return True, ""


def es_suyo(p):
    c = getattr(p, "chofer", None)
    return c if c and c.get("conocido") else None


def de_noche(p):
    h = p.reloj / 60.0
    a, b = AJ("noche_desde"), AJ("noche_hasta")
    return (a <= h < b) if a <= b else (h >= a or h < b)


def prob_si(p, pid):
    r = p.relacion(pid)
    prob = AJ("si_base") + AJ("si_afinidad") * int(r.get("afinidad", 0)) / 100.0
    if p.j.pareja == pid:
        prob += AJ("si_pareja")
    if de_noche(p):
        prob -= AJ("noche_resta")
    return max(0.0, min(100.0, prob))


def _frases_chofer(pers, propio=False):
    """Las frases del chófer, con las suyas: misvehiculos.py las dice en vez de las de la banda."""
    def lista(k):
        return [_h(f, pers) for f in AJ.l.get(k, [])]
    return {"chofer_frases_llega": lista("frases_llega_a_pie" if propio else "frases_llega"), "chofer_frases_espera": lista("frases_espera"),
            "chofer_frases_marcha": lista("frases_marcha"), "chofer_frases_llegada": lista("frases_llegada"),
            "chofer_frases_destino": lista("frases_destino"), "chofer_frases_adios": lista("frases_adios_tu_coche" if propio else "frases_adios")}


def tu_coche_cerca(p):
    """Tu vehículo aparcado a mano (a pie), o None. Ni barcos ni lo que vuela."""
    if p.j.veh is not None:
        return None
    v, d = p.vehiculo_tuyo_cerca(radio=AJ("metros_tu_coche"), lejos=AJ("metros_tu_coche"))
    if v is None or d is None or d > AJ("metros_tu_coche") or v.modelo.get("barco") or v.modelo.get("vuela"):
        return None
    return v


def motivo_ahora(p):
    """Por qué ahora no puede llevarte nadie, o cadena vacía."""
    if getattr(p, "chofer", None):
        return tr("Ya tienes a alguien que te lleva o que viene a buscarte.")
    if p.mision:
        return tr("Estás en mitad de una misión: tienes que ir por tus medios.")
    if p.mundo.tipo in ("mar", "recinto"):
        return tr("Aquí no puede venir nadie a llevarte.")
    if getattr(p, "pasajero", None) is not None:
        return tr("Ya vas de pasajero con otro jugador.")
    if p.j.veh is not None:
        return tr("Bájate antes del vehículo.")
    return ""


def pedir(p, pers, lugar, en_tuyo=False):
    """Le pides que te lleve a `lugar` (un lugar, o None para el destino del GPS). Devuelve (hecho, frase)."""
    pid = pers["id"]
    ok, motivo = puede(p, pid)
    if not ok:
        return False, motivo
    motivo = motivo_ahora(p)
    if motivo:
        return False, motivo
    from . import encuentros
    cara = encuentros.cara_a_cara(p, pers)
    casa = encuentros.base(p, pers)                              # si vive contigo, su sitio es vuestra casa (foro 907)
    if not cara and casa is not None and casa.mapa != p.mundo.id:
        return False, tr("{n} está en otra localidad: no puede venir a buscarte.").format(n=pers["nombre"])
    v_tuyo = tu_coche_cerca(p) if en_tuyo else None
    if en_tuyo and v_tuyo is None:
        return False, tr("Tu coche tiene que estar aquí cerca, y tú a pie.")
    r = p.relacion(pid)
    if r.get("hoy", {}).get("llevar_no") == p.dia:
        return False, tr("{n} ya te ha dicho que hoy no puede.").format(n=pers["nombre"])
    if p.j.estrellas > AJ.entero("busqueda_max"):
        p.son("movil", cat="interfaz", vol=0.5)
        return False, frase("frases_no_policia", pers)
    if random.random() * 100 >= prob_si(p, pid):
        r.setdefault("hoy", {})["llevar_no"] = p.dia
        if not cara:
            p.son("movil", cat="interfaz", vol=0.5)
        return False, frase("frases_no_noche" if de_noche(p) else "frases_no", pers)
    a, b = sorted((AJ("espera_min"), AJ("espera_max")))
    espera = random.uniform(a, b)
    cuanto = tr("menos de un minuto") if espera < 45 else tr("cosa de un minuto")
    destino = lugar.id if lugar is not None else None
    c = {"estado": "espera", "t": espera, "garaje": None, "ficha": None, "modelo": modelo_de(p, pers), "veh": None, "propio": False,
         "nombre": pers["nombre"], "intentos": 0, "sin_destino": 0.0, "conocido": pid, "lugar": destino, "dueno": pers["nombre"],
         "frases": _frases_chofer(pers, propio=v_tuyo is not None), "charla_t": _charla_espera(p), "charlado": False}
    if v_tuyo is not None:                                       # conduce tu coche: llega andando, o ya está contigo
        c.update(veh=v_tuyo, propio=True, t=1e9, a_pie=0.0 if cara else espera)
        p.chofer = c
        v_tuyo.con_chofer = True
        if cara:
            _llega_a_pie(p)
            return True, frase("frases_si_tu_coche", pers)
        p.son("movil", cat="interfaz", vol=0.5)
        return True, frase("frases_si_tu_coche_telefono", pers, cuanto=cuanto)
    p.chofer = c
    if cara:                                                     # su coche está aparcado ahí al lado
        x, y, di = p.plaza_cercana()
        v = p.crear_vehiculo(c["modelo"], x, y, di, None, nombre_coche(p, pers), "pareja")
        v.propio = True
        v.con_chofer = True
        c.update(veh=v)
        p._chofer_llega(v)
        return True, frase("frases_si", pers)
    p.son("movil", cat="interfaz", vol=0.5)
    return True, frase("frases_si_telefono", pers, cuanto=cuanto)


def modelo_de(p, pers):
    """El coche de esta persona: el de sus datos («coche») o uno de los de los datos, siempre el mismo para ella."""
    from .coche_pareja import AJ as AJC
    if pers.get("coche") in p.modelos:
        return pers["coche"]
    modelos = [m for m in AJC.lista("modelos") if m in p.modelos and not p.modelos[m].get("barco") and not p.modelos[m].get("vuela")] or ["utilitario"]
    return random.Random("coche:" + str(pers.get("id"))).choice(sorted(modelos))


def nombre_coche(p, pers):
    m = p.modelos.get(modelo_de(p, pers), {})
    return tr("El {modelo} de {n}").format(modelo=str(m.get("nombre", tr("coche"))), n=pers["nombre"])


def _charla_espera(p):
    k = p.cfg["llevar_charla"]
    if k == "no":
        return 1e9
    a, b = sorted((AJ("charla_%s_min" % k), AJ("charla_%s_max" % k)))
    return random.uniform(a, b)


def _llega_a_pie(p):
    """Quien conduce tu coche ya está junto a él: subes con la F."""
    c = p.chofer
    v = c["veh"]
    c["estado"] = "aqui"
    c.pop("a_pie", None)
    v.ia, v.ocupado, v.vel = None, False, 0.0
    if v.sirena is None:
        v.sirena = p.son("loc_vehiculo", bucle=True, xy=(v.x, v.y), ref=5, maxd=70)
    p.son_puerta(v, xy=(v.x, v.y))
    p._chofer_dice("chofer_frases_llega", tr('{situar}. Sube con F.').format(situar=p.situar(v.x, v.y, v.nombre)))


def al_subir(p):
    """Te subes: el GPS apunta a donde le pediste (o se queda con el que ya tenías)."""
    c = es_suyo(p)
    l = p.lug(c.get("lugar")) if c else None
    if l is not None:
        p.gps_a_lugar(l, callar=True)


def texto_subir(p, v):
    c = p.chofer
    l = p.lug(c.get("lugar"))
    a = tr("te lleva a {lugar}").format(lugar=p.nombre_lugar(l)) if l is not None else tr("marca un destino con la L y te lleva")
    return tr("Subes de pasajero; conduce {n}: {a}. En el móvil, Vida social, le pides que pare o que te lleve a otro sitio. Con F te bajas.").format(n=c["nombre"], a=a)


def parar(p):
    c = es_suyo(p)
    if not c:
        return ""
    p.cancelar_gps()
    pers = p.persona_social(c["conocido"]) or {"nombre": c["nombre"]}
    return frase("frases_parar", pers)


def otro_destino(p, l):
    c = es_suyo(p)
    if not c:
        return
    c["lugar"] = l.id
    if c["estado"] == "contigo":
        p.gps_a_lugar(l, callar=True)


def actualizar(p, dt):
    """Cada fotograma: llega andando a tu coche, la charla por el camino y la despedida al bajarte."""
    c = es_suyo(p)
    if not c:
        return
    pers = p.persona_social(c["conocido"]) or {"nombre": c["nombre"], "genero": "h"}
    if c.get("a_pie") is not None and c["estado"] == "espera":
        v = c.get("veh")
        if v is None or v.muerto or v not in p.vehiculos:
            p.chofer = None
            return
        c["a_pie"] -= dt
        if c["a_pie"] <= 0:
            _llega_a_pie(p)
        return
    v = c.get("veh")
    if c["estado"] == "contigo":
        c["subido"] = True
        if v is not None and abs(getattr(v, "vel", 0.0)) > 2.0:
            c["charla_t"] = c.get("charla_t", 30.0) - dt
            if c["charla_t"] <= 0:
                c["charla_t"] = _charla_espera(p)
                p.decir(_charla(p, pers))
                if not c.get("charlado"):
                    c["charlado"] = True
                    if AJ("afinidad_viaje"):
                        p.sumar_afinidad(c["conocido"], AJ.entero("afinidad_viaje"))
        return
    if c["estado"] == "aqui" and c.get("subido"):                # te has bajado: se despide y se va
        c["adios"] = c.get("adios", AJ("despedida_segundos")) - dt
        if c["adios"] <= 0:
            p.despedir_chofer()


def _charla(p, pers):
    c = es_suyo(p)
    claves = ["frases_charla"]
    if p.j.pareja == c["conocido"]:
        claves += ["frases_charla_pareja"]
    if de_noche(p) or p.es_noche():
        claves += ["frases_charla_noche"]
    if getattr(p, "lluvia", False):
        claves += ["frases_charla_lluvia"]
    k = random.choice([x for x in claves if AJ.l.get(x)] or ["frases_charla"])
    return frase(k, pers)
