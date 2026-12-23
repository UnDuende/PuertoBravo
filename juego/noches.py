"""Las noches con alguien, contenido para adultos (issue 53): más variedad, sin ser explícito.

- Los tipos de noche (romántica, apasionada, juguetona, tranquila) y sus frases, y la tienda íntima, están en los datos
  (data/datos/noches.json, secciones tipos_noche y articulos_intimos); `configurar` los pone en intimidad.ENCUENTROS,
  intimidad.ARTICULOS e intimidad.MEJORA. Las frases de cada tipo salen en rueda: no se repiten hasta haber salido todas.
- Fantasías que la pareja puede probar (sección fantasias): cada una con sus frases, el tipo de noche en que se apoya y,
  si lo pide, el objeto de la tienda íntima que hace falta.
- Ambientes según el sitio donde estáis de verdad (casa, hotel, barco, playa), la hora y el tiempo (ambientes_noche).
- Gustos por persona: en adultos.json cada persona tiene lo que le encanta, lo que le da curiosidad y lo que no quiere; a
  la gente de la calle con la que te das el número se le sortea al darte el número; a quien no lo tenga, se le sortea para
  cada partida. Se descubre preguntándole qué le gustaría probar o probando, y la partida lo recuerda (en la relación,
  r["intima"]). Preguntar antes y respetar un no o un «para» os acerca; lo que le encanta acerca mucho y lo que no era lo
  suyo aleja un poco. A veces es la pareja quien propone la noche.

Todas las personas son adultas, todo es consentido, cualquiera de los dos puede decir que no o pedir parar, y no hay
ninguna opción para insistir. Nada de esto funciona sin el contenido para adultos ni en un servidor en línea.
Los números y las frases están en la sección ajustes_noches; lo de aquí es solo la copia de serie por si faltan.
"""
import random

from . import contenido
from .ajustes import Ajustes, hueco
from .i18n import tr
from . import encuentros, guardar_escaso, pareja_se_entera as PSE, sistemas

AJ = Ajustes("ajustes_noches", {
    "afinidad_noche": 5, "afinidad_preferida": 9, "articulo_animo": 6, "articulo_afinidad": 4,
    "afinidad_encanta": 8, "animo_encanta": 8, "afinidad_curiosidad": 4, "animo_curiosidad": 4, "curiosidad_gusta_pct": 60,
    "afinidad_no_gusto": 3, "afinidad_respeto": 2, "afinidad_parar_preguntando": 2, "afinidad_deseo": 1, "afinidad_deseo_cumplido": 4,
    "preguntar_afinidad": 45, "propone_pct": 25, "propone_afinidad": 55, "ambiente_pct": 85,
    "peso_encanta": 25, "peso_curiosidad": 45, "peso_no": 30, "contacto_encanta": 2, "contacto_curiosidad": 3, "contacto_no": 2,
    "minutos_ir_juntos": 240, "hora_manana": 8, "hora_tarde": 16,
}, {
    "tipos_hotel": ["hotel"], "ambientes_playa": ["amb_playa"],
    "frases_ir_juntos": [tr("Para pasar la noche, id juntos a {donde}: te lo marco en el GPS. {n} va contigo; al llegar, desde su ficha, empieza la noche.")],
    "frases_manana": [tr("Por la mañana, cada uno vuelve a lo suyo.")],
    "frases_llegais_noche": [tr("Llegáis juntos a {donde}. {n} se queda contigo: en su ficha, Pasar la noche juntos.")],
    "frases_pregunta": [tr("Le preguntas a {n}, bajito, si le apetecería {f}.")],
    "frases_si_encanta": [tr("{n} se muerde el labio y asiente. «Sí. Muchísimo que sí.»")],
    "frases_si_curiosidad": [tr("«Me da curiosidad», reconoce {n}. «Probamos, y si no me gusta, paramos. ¿Trato?»")],
    "frases_no": [tr("{n} niega con la cabeza, sin dramas. «Eso no es lo mío. Pero me gusta que lo hablemos.»")],
    "frases_no_respetado": [tr("Lo dejas estar. {n} te da un beso: preguntar antes cuenta, y respetar un no, más.")],
    "frases_no_directo": [tr("«Para, para», dice {n}, medio en broma. «Eso no me apetece.» Lo dejas estar y no pasa nada más.")],
    "frases_encanta_despues": [tr("Por cómo te mira {n} al despertar, ha sido exactamente lo que quería.")],
    "frases_gusta_despues": [tr("«Habrá que repetirlo», murmura {n} contra tu hombro.")],
    "frases_para": [tr("A mitad, {n} te pone una mano en el pecho. «Para. Esto no es lo mío.»")],
    "frases_parar_preguntando": [tr("Paras en seco y le preguntas si está bien. {n} respira, te sonríe y te da las gracias. Acabáis la noche abrazados, sin más.")],
    "frases_parar_callando": [tr("Paras. {n} se da la vuelta y tarda un rato en volver a buscarte. Al final os dormís cerca, pero no tanto.")],
    "frases_deseo_limite": [tr("{n} te lo dice claro: «Y ya que hablamos de esto: {f}, eso no. Prefiero decírtelo.»")],
    "frases_deseo_nada": [tr("«Ya sabes todo lo que me gusta», dice {n}. «Y lo que no, también.»")],
    "frases_propone_pareja": [tr("{n} se te acerca al oído: «¿Y si esta noche probamos {f}?»")],
    "frases_propone_no": [tr("«Hoy no», le dices. {n} sonríe. «Vale. Me lo guardo para otro día.»")],
    "frases_falta_articulo": [tr("Para eso hace falta {a}. Se vende en la tienda discreta del club.")],
}, cero=("afinidad_noche", "afinidad_preferida", "articulo_animo", "articulo_afinidad", "afinidad_encanta", "animo_encanta", "afinidad_curiosidad",
         "animo_curiosidad", "curiosidad_gusta_pct", "afinidad_no_gusto", "afinidad_respeto", "afinidad_parar_preguntando", "afinidad_deseo",
         "afinidad_deseo_cumplido", "preguntar_afinidad", "propone_pct", "propone_afinidad", "ambiente_pct", "peso_encanta", "peso_curiosidad",
         "peso_no", "contacto_encanta", "contacto_curiosidad", "contacto_no"))

GUSTOS = ("encanta", "curiosidad", "no")                # lo que le encanta, lo que le da curiosidad y lo que no quiere
_CAMPO = {"encanta": "encanta", "curiosidad": "curiosidad", "no": "no_quiere"}      # el campo de cada uno en la ficha de la persona


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


# ===================================================================== los datos
def configurar(d):
    """Pone en intimidad los tipos de noche y la tienda íntima de los datos. Sin ellos, valen los de serie."""
    from . import intimidad as I
    tipos = [t for t in d.get("tipos_noche", []) if isinstance(t, dict) and t.get("id") and t.get("nombre")]
    I.ENCUENTROS.clear()
    I.TIPOS.clear()
    I.MEJORA.clear()
    for t in tipos or I.TIPOS_SERIE:
        serie = next((s for s in I.TIPOS_SERIE if s["id"] == t["id"]), I.TIPOS_SERIE[0])
        frases = _textos(t.get("frases")) or list(serie["frases"])
        try:
            animo, horas = int(t.get("animo", serie["animo"])), float(t.get("horas", serie["horas"]))
        except (TypeError, ValueError):
            animo, horas = serie["animo"], serie["horas"]
        I.ENCUENTROS[str(t["id"])] = (str(t["nombre"]), frases, animo, horas if horas > 0 else serie["horas"])
        I.TIPOS[str(t["id"])] = t
        if t.get("articulo"):
            I.MEJORA[str(t["id"])] = str(t["articulo"])
    arts = []
    for a in d.get("articulos_intimos", []):
        if isinstance(a, dict) and a.get("id") and a.get("nombre"):
            try:
                arts.append(dict(a, precio=max(0, int(a.get("precio", 0)))))
            except (TypeError, ValueError):
                continue
    I.ARTICULOS[:] = arts or [dict(a) for a in I.ARTICULOS_SERIE]


def articulo(ident):
    from .intimidad import ARTICULOS
    return next((a for a in ARTICULOS if a["id"] == ident), None)


def fantasias(p):
    return [f for f in p.datos.get("fantasias", []) if isinstance(f, dict) and f.get("id") and f.get("nombre")]


def fantasia(p, fid):
    return next((f for f in fantasias(p) if f["id"] == fid), None)


def ambientes(p):
    return [a for a in p.datos.get("ambientes_noche", []) if isinstance(a, dict) and a.get("id") and _textos(a.get("frases"))]


def activo(p):
    """Las fantasías, los ambientes y los gustos: solo con el contenido para adultos y nunca en un servidor en línea."""
    return p.modo_adulto() and contenido.permite(p, "noches")


def aviso_servidor(p):
    p.app.son("error")
    p.decir(tr("En un servidor en línea no se pueden proponer fantasías ni preguntar por los gustos de nadie."), True)


def _turno(p, clave, n):
    from .escenas_privadas import _turno as turno
    return turno(p, clave, n)[0]


def frase_de(p, clave, frases, nombre):
    """La siguiente frase de una rueda: no se repite hasta haber salido todas (la rueda se guarda con la partida)."""
    frases = _textos(frases)
    if not frases:
        return ""
    return hueco(frases[_turno(p, clave, len(frases))], n=nombre)


def nombre_de(f):
    n = str(f.get("nombre", f.get("id", "")))
    return n[:1].lower() + n[1:]


# ===================================================================== el sitio y el ambiente
def _de_tu_pareja(p, l, pid):
    """¿Es la casa que compartes con tu pareja, y la noche es con otra persona? (foro 1075)"""
    j = p.j
    return bool(l is not None and pid and j.convive and pid != j.convive and l.id == j.convive_casa)


def casa_pareja_vale(p):
    """Con otra persona, ¿se puede ir a la casa que compartes con tu pareja? Opción «noche_casa_pareja»: nunca (lo de serie)
    o arriesgarse (si está en casa, os encuentra)."""
    try:
        return p.cfg["noche_casa_pareja"] == "riesgo"
    except (KeyError, TypeError):
        return False


def sitio_noche_detalle(p, pid=None):
    """Dónde pasáis la noche, de verdad: {"sitio", "donde", "coste", "lugar", "aqui"}. «aqui» dice si estáis ya en la puerta (o en
    tu barco, o en la playa); si no, «lugar» es adonde tenéis que ir juntos: el juego no os lleva de un salto (1.8.6, foro 1075).
    Con otra persona que no es quien vive contigo, la casa que compartís no vale, salvo con la opción de arriesgarse."""
    j = p.j
    hotel = p.precio("hotel_cita", 70)
    v = j.veh
    vale = (lambda l: not _de_tu_pareja(p, l, pid) or casa_pareja_vale(p))
    if activo(p) and v is not None and v.modelo.get("barco") and getattr(p, "es_mio", lambda v: False)(v):
        return {"sitio": "barco", "donde": tr("tu barco"), "coste": 0, "lugar": None, "aqui": True}
    l = p.lugar_cercano(16)
    if activo(p) and l is not None and l.tipo in AJ.lista("tipos_hotel"):
        return {"sitio": "hotel", "donde": l.nombre, "coste": hotel, "lugar": l, "aqui": True}
    from .mudanza import es_hogar
    if l is not None and es_hogar(p, l) and vale(l):             # una casa tuya, o la de tu pareja si vives allí (mudanza.py)
        return {"sitio": "casa", "donde": l.nombre, "coste": 0, "lugar": l, "aqui": True}
    if activo(p) and v is None and p.es_noche():
        x, y = p.pos()
        if p.mundo.barrio(x, y).get("ambiente") in AJ.lista("ambientes_playa"):
            return {"sitio": "playa", "donde": tr("la playa"), "coste": 0, "lugar": None, "aqui": True}
    casa = casa_para_la_noche(p, pid)
    if casa is not None:
        return {"sitio": "casa", "donde": casa.nombre, "coste": 0, "lugar": casa, "aqui": False}
    x, y = p.pos()
    hoteles = [h for h in p.mundo.lugares.values() if h.tipo in AJ.lista("tipos_hotel")]
    h = min(hoteles, key=lambda h: (h.x - x) ** 2 + (h.y - y) ** 2) if hoteles else None
    return {"sitio": "hotel", "donde": h.nombre if h is not None else tr("un hotel"), "coste": hotel, "lugar": h, "aqui": False}


def sitio_noche(p, pid=None):
    """(sitio, cómo se dice, lo que cuesta): lo de sitio_noche_detalle, como antes."""
    d = sitio_noche_detalle(p, pid)
    return d["sitio"], d["donde"], d["coste"]


def casa_para_la_noche(p, pid=None):
    """La casa a la que os vais si no estáis a la puerta de ninguna: la que compartes con tu pareja, si está en esta
    localidad y la noche es con ella; si no, la última casa tuya de esta localidad que compraste y no tienes alquilada. Antes
    era la primera del mapa, y con una casa nueva seguía saliendo el piso de la abuela (1.8.4, foro)."""
    j = p.j
    lugares = p.mundo.lugares
    from .mudanza import es_hogar
    comun = lugares.get(j.convive_casa) if j.convive else None
    if comun is not None and es_hogar(p, comun) and (not _de_tu_pareja(p, comun, pid) or casa_pareja_vale(p)):
        return comun
    alquilada = getattr(p, "alquilada", None) or (lambda i: False)
    casas = [lugares[i] for i in j.propiedades if i in lugares and lugares[i].tipo == "casa" and (not _de_tu_pareja(p, lugares[i], pid) or casa_pareja_vale(p))]
    libres = [c for c in casas if not alquilada(c.id)] or casas
    return libres[-1] if libres else None


def ir_juntos(p, pers, det):
    """No estáis en la puerta del sitio de la noche: os lo marca el GPS y vais juntos, a pie o en el vehículo; la noche empieza
    al llegar, desde su ficha: nada de aparecer de golpe en otra parte."""
    cumplida = encuentros.ya_juntos(p, pers["id"], decir=False)  # la quedada que teníais para más tarde ya está hecha
    if not (p.acompanante and p.acompanante.get("pid") == pers["id"]) and not sistemas.empezar_paseo(p, pers, noche=True):
        return False                                             # ya vas con otra persona: lo dice empezar_paseo
    a = p.acompanante
    a["noche"] = det["lugar"].id if det.get("lugar") is not None else None      # al llegar allí no se despide: os quedáis
    a["hasta"] = max(a["hasta"], p.dia * 1440 + p.reloj + AJ.entero("minutos_ir_juntos"))
    if det.get("lugar") is not None:
        p.gps_a_lugar(det["lugar"])
    p.decir(AJ.frase("frases_ir_juntos", n=pers["nombre"], donde=det["donde"]) + (" " + cumplida if cumplida else ""), True)
    return False


def horas_hasta_la_manana(p, horas):
    """(las horas que pasan de verdad, si amanecéis juntos): una noche que empieza por la tarde o de madrugada dura al menos
    hasta la mañana (hora_manana); de día, solo las horas de su tipo. Antes, empezando a las seis de la tarde, la mañana
    eran las dos de la madrugada. En un servidor el reloj es de todos y no se mueve."""
    reloj = p.reloj % 1440
    manana, tarde = AJ("hora_manana") * 60, AJ("hora_tarde") * 60
    if p.en_servidor or manana <= reloj < tarde:
        return horas, p.en_servidor
    return max(float(horas), ((manana - reloj) % 1440) / 60.0), True


def despues_de_la_noche(p, pid, det):
    """Por la mañana, cada uno a lo suyo: quien iba contigo se despide y vuelve a su vida. Y si era la casa que compartes con tu
    pareja y estaba en casa, os encuentra (con la opción de arriesgarse). Si el sitio cuenta para guardar, se guarda y se dice."""
    if det.get("sitio") == "casa" and _de_tu_pareja(p, det.get("lugar"), pid) and p.pareja_en_casa():
        pers = p.persona_social(pid) or {}
        asunto = {"dia": p.dia, "min": int(PSE.ahora(p)), "mapa": p.mundo.id, "pid": pid, "quien": pers.get("nombre", ""), "tipo": "noche"}
        PSE.descubrir(p, asunto, "en_casa")
    if p.acompanante and p.acompanante.get("pid") == pid:
        sistemas.terminar_paseo(p, AJ.frase("frases_manana"))
    guardado = guardar_escaso.al_dormir(p, det.get("lugar"))     # con el modo exigente, dormir aquí guarda, como en la cama
    if guardado:
        p.decir(guardado.strip())


def _en_hora(a, h):
    if a.get("desde") is None or a.get("hasta") is None:
        return True
    try:
        desde, hasta = int(a["desde"]) % 24, int(a["hasta"]) % 24
    except (TypeError, ValueError):
        return True
    if desde == hasta:
        return True
    return desde <= h < hasta if desde < hasta else (h >= desde or h < hasta)


def ambientes_posibles(p, sitio):
    """Los ambientes que encajan con el sitio, la hora, el tiempo, lo que llevas y si trabajas."""
    if not activo(p) or not sitio:
        return []
    h = int(p.reloj // 60) % 24
    out = []
    for a in ambientes(p):
        sitios = _textos(a.get("sitios"))
        if sitios and sitio not in sitios:
            continue
        if not _en_hora(a, h):
            continue
        tiempo = a.get("tiempo")
        if (tiempo == "lluvia" and not p.lluvia) or (tiempo == "despejado" and p.lluvia):
            continue
        if a.get("articulo") and p.j.intimos.get(a["articulo"], 0) <= 0:
            continue
        if a.get("trabajo") and not (getattr(p, "hon_empleo", None) and p.hon_empleo()):
            continue
        out.append(a)
    return out


def elegir_ambiente(p, sitio, azar=random):
    cands = ambientes_posibles(p, sitio)
    if not cands or azar.random() * 100 >= AJ("ambiente_pct"):
        return None
    pesos = [max(0.0, float(a.get("peso", 1) or 0)) for a in cands]
    if sum(pesos) <= 0:
        return None
    return azar.choices(cands, weights=pesos)[0]


# ===================================================================== los gustos de cada persona
def intima(r):
    """Lo que la partida recuerda de la vida íntima con esa persona: lo que sabes de sus gustos, lo que ya habéis probado
    y lo que te ha contado que le gustaría. Unas partidas antiguas no lo tienen: empieza vacío."""
    it = r.setdefault("intima", {})
    if not isinstance(it, dict):
        it = r["intima"] = {}
    for k, v in (("sabe", {}), ("probadas", {}), ("deseos", [])):
        if not isinstance(it.get(k), type(v)):
            it[k] = v
    return it


def gusto_base(p, pers, fid):
    """Lo que le parece una fantasía a esa persona según su ficha; si no lo dice, se sortea para cada partida."""
    for g in GUSTOS:
        if fid in (pers.get(_CAMPO[g]) or ()):
            return g
    pesos = [AJ("peso_encanta"), AJ("peso_curiosidad"), AJ("peso_no")]
    if sum(pesos) <= 0:
        return "curiosidad"
    return random.Random(f"{p.j.semilla}-gusto-{pers.get('id', pers.get('nombre', ''))}-{fid}").choices(GUSTOS, weights=pesos)[0]


def gusto(p, pid, pers, fid):
    """Lo que le parece ahora: lo que ya habéis probado manda sobre lo de su ficha."""
    return intima(p.relacion(pid))["probadas"].get(fid) or gusto_base(p, pers, fid)


def tiene_articulo(p, f):
    return not f.get("articulo") or p.j.intimos.get(f["articulo"], 0) > 0


def gustos_contacto(p, azar=random):
    """Los gustos de alguien de la calle con quien te das el número: unos le encantan, otros le dan curiosidad y otros no."""
    ids = [f["id"] for f in fantasias(p)]
    azar.shuffle(ids)
    out = {}
    for g in GUSTOS:
        n = max(0, AJ.entero("contacto_" + g))
        out[_CAMPO[g]], ids = ids[:n], ids[n:]
    return out


def saber(r, fid, g):
    intima(r)["sabe"][fid] = g


def gustos_txt(p, pid, pers):
    """Lo que sabes de sus gustos, dicho."""
    sabe = intima(p.relacion(pid))["sabe"]
    nombres = {f["id"]: nombre_de(f) for f in fantasias(p)}
    grupos = {g: [nombres[f] for f, x in sabe.items() if x == g and f in nombres] for g in GUSTOS}
    partes = []
    if grupos["encanta"]:
        partes.append(tr("le encanta: {v}").format(v=", ".join(grupos["encanta"])))
    if grupos["curiosidad"]:
        partes.append(tr("le da curiosidad: {v}").format(v=", ".join(grupos["curiosidad"])))
    if grupos["no"]:
        partes.append(tr("no quiere: {v}").format(v=", ".join(grupos["no"])))
    if not partes:
        return tr("Aún no sabes qué le gusta en la intimidad. Pregúntale qué le gustaría probar, o probad algo nuevo una noche.")
    return tr("Lo que sabes de sus gustos en la intimidad. ") + ". ".join(x[:1].upper() + x[1:] for x in partes) + "."


# ===================================================================== preguntarle qué le gustaría probar
def contar_deseo(p, pid, pers):
    """«¿Qué te gustaría probar?»: te cuenta una fantasía (lo que le encanta antes que lo que le da curiosidad), que luego le
    puedes proponer una noche; cuando ya te lo ha contado todo, un límite. Una vez al día, en persona o por teléfono."""
    if not activo(p):
        return aviso_servidor(p) if p.en_servidor else None
    r = p.relacion(pid)
    n = pers["nombre"]
    if pers.get("edad", 18) < 18:
        return
    if p.hielo_ex(r):
        return p.decir(p.frase_hielo("charla", pers), True)
    if r["afinidad"] < AJ("preguntar_afinidad") and p.j.pareja != pid:
        return p.decir(tr("{n} se ríe: «Eso me lo preguntas cuando nos conozcamos un poco más.»").format(n=n), True)
    if p._hecho_hoy(r, "deseo"):
        return p.decir(tr("Hoy ya habéis hablado de esto. {n} te dice que otro día te cuenta más.").format(n=n), True)
    it = intima(r)
    orden = fantasias(p)
    random.Random(f"{p.j.semilla}-{pid}-deseos").shuffle(orden)
    for g in ("encanta", "curiosidad"):
        for f in orden:
            if f["id"] not in it["sabe"] and gusto(p, pid, pers, f["id"]) == g:
                saber(r, f["id"], g)
                if f["id"] not in it["deseos"]:
                    it["deseos"].append(f["id"])
                p.son("susurro", cat="interfaz", vol=0.7)
                p.sumar_afinidad(pid, AJ.entero("afinidad_deseo"))
                cuenta = hueco(str(f.get("cuenta") or tr("«Me gustaría probar {f} contigo.»")), n=n, f=str(f.get("propuesta", nombre_de(f))))
                return p.decir(tr("{n} te lo cuenta en voz baja: {c}").format(n=n, c=cuenta)
                               + tr(" Ya se lo puedes proponer una noche: {f}.").format(f=nombre_de(f)), True)
    for f in orden:
        if f["id"] not in it["sabe"]:
            saber(r, f["id"], "no")
            p.son("susurro", cat="interfaz", vol=0.6)
            return p.decir(AJ.frase("frases_deseo_limite", n=n, f=str(f.get("propuesta", nombre_de(f)))), True)
    return p.decir(AJ.frase("frases_deseo_nada", n=n), True)


# ===================================================================== proponer una fantasía
def propuesta_de_hoy(p, pid, pers):
    """A veces es la pareja quien propone la noche: una fantasía que le encanta, o una que le da curiosidad y ya te contó.
    Sale (o no) igual todo el día, y si le dices que hoy no, no insiste."""
    if not activo(p) or pers.get("edad", 18) < 18:
        return None
    r = p.relacion(pid)
    it = intima(r)
    if it.get("no_hoy") == p.dia or (r["afinidad"] < AJ("propone_afinidad") and p.j.pareja != pid):
        return None
    rng = random.Random(f"{p.j.semilla}-{p.dia}-{pid}-propone")
    if rng.random() * 100 >= AJ("propone_pct"):
        return None
    cands = [f for f in fantasias(p) if tiene_articulo(p, f)
             and (gusto(p, pid, pers, f["id"]) == "encanta" or (gusto(p, pid, pers, f["id"]) == "curiosidad" and f["id"] in it["deseos"]))]
    return rng.choice(cands)["id"] if cands else None


def opcion_propuesta(p, pid, pers, fid, empezar):
    """La opción del menú de la noche cuando es la pareja quien propone."""
    from .menus import Opcion, Menu
    f = fantasia(p, fid)
    n = pers["nombre"]
    app = p.app

    def abrir():
        p.son("susurro", cat="interfaz", vol=0.7)
        r = p.relacion(pid)

        def si():
            app.cerrar(m)
            saber(r, fid, gusto(p, pid, pers, fid))
            empezar(fid, True)

        def no():
            app.cerrar(m)
            intima(r)["no_hoy"] = p.dia                          # no insiste hoy, y no pasa nada
            p.decir(AJ.frase("frases_propone_no", n=n), True)
            if app.pila and hasattr(app.pila[-1], "refrescar"):
                app.pila[-1].refrescar(False)
        titulo = AJ.frase("frases_propone_pareja", n=n, f=str(f.get("propuesta", nombre_de(f))))
        m = Menu(app, titulo, [Opcion(tr("Decir que sí"), si, ayuda=str(f.get("desc", ""))),
                               Opcion(tr("Hoy no te apetece"), no, ayuda=tr("Un no también vale para ti: se lo dices y no pasa nada. Podéis elegir otra cosa para esta noche."))])
        app.abrir(m)
    return Opcion(tr("{n} te propone algo para esta noche: {f}").format(n=n, f=f["nombre"]), abrir,
                  ayuda=tr("Es su idea. Puedes decirle que sí o que hoy no; un no se respeta y no pasa nada."))


def menu_fantasias(p, pid, pers, empezar):
    """Elegir qué fantasía proponerle. empezar(fid, preguntado) empieza la noche."""
    from .menus import Menu, Opcion
    if not activo(p):
        return aviso_servidor(p) if p.en_servidor else None
    app = p.app
    n = pers["nombre"]
    MARCA = {"encanta": tr(", le encanta"), "curiosidad": tr(", le da curiosidad"), "no": tr(", no quiere")}

    def texto(f):
        it = intima(p.relacion(pid))
        t = f["nombre"] + MARCA.get(it["sabe"].get(f["id"]), "")
        if f["id"] in it["deseos"]:
            t += tr(", te lo pidió")
        a = articulo(f.get("articulo")) if f.get("articulo") else None
        if a and not tiene_articulo(p, f):
            t += tr(", hace falta {a}").format(a=a["nombre"].lower())
        return t

    def elegir(f):
        def hacer():
            if not tiene_articulo(p, f):
                a = articulo(f["articulo"])
                app.son("error")
                return p.decir(AJ.frase("frases_falta_articulo", a=(a["nombre"].lower() if a else f["articulo"])), True)
            proponer(p, pid, pers, f, empezar, mf)
        return hacer
    ops = [Opcion((lambda f=f: texto(f)), elegir(f), ayuda=str(f.get("desc", "")) + tr(" Lo que ya sabes de sus gustos se dice detrás del nombre."))
           for f in fantasias(p)]
    ops.append(Opcion(tr("Volver"), lambda: app.cerrar(mf)))
    mf = Menu(app, tr("Qué le propones a {n}").format(n=n), ops,
              intro=tr("Cada persona tiene lo que le encanta, lo que le da curiosidad y lo que no quiere. Preguntar antes cuenta"))
    app.abrir(mf)


def proponer(p, pid, pers, f, empezar, menu_fantasias_abierto=None):
    """Proponerle una fantasía: preguntándole antes, o sin preguntar. Si no quiere, es que no, y la noche sigue libre."""
    from .menus import Dialogo, Menu, Opcion
    app = p.app
    n = pers["nombre"]
    r = p.relacion(pid)
    fid = f["id"]
    que = str(f.get("propuesta", nombre_de(f)))

    def responder(preguntado):
        app.cerrar(m)
        g = gusto(p, pid, pers, fid)
        p.son("susurro", cat="interfaz", vol=0.6)
        if g == "no":
            saber(r, fid, "no")
            if menu_fantasias_abierto is not None:
                app.cerrar(menu_fantasias_abierto)
            if preguntado:
                p.sumar_afinidad(pid, AJ.entero("afinidad_respeto"))
                return p.decir(AJ.frase("frases_pregunta", n=n, f=que) + " " + AJ.frase("frases_no", n=n) + " " + AJ.frase("frases_no_respetado", n=n), True)
            return p.decir(AJ.frase("frases_no_directo", n=n), True)
        saber(r, fid, g)
        si = AJ.frase("frases_si_encanta" if g == "encanta" else "frases_si_curiosidad", n=n)
        lineas = ([AJ.frase("frases_pregunta", n=n, f=que)] if preguntado else []) + [si]
        app.abrir(Dialogo(app, [(tr("Narrador"), x) for x in lineas], lambda: empezar(fid, preguntado)))
    m = Menu(app, tr("Le vas a proponer a {n}: {f}. ¿Cómo se lo dices?").format(n=n, f=que), [
        Opcion(tr("Preguntarle primero si le apetece"), lambda: responder(True),
               ayuda=tr("Preguntar antes cuenta: si te dice que no, lo respetas y os acerca igual.")),
        Opcion(tr("Proponérselo sin preguntar"), lambda: responder(False),
               ayuda=tr("Si no le apetece, te dirá que no igualmente, y no habrá sumado nada.")),
        Opcion(tr("Mejor no"), lambda: app.cerrar(m), ayuda=tr("Vuelves a la lista de fantasías."))])
    app.abrir(m)


# ===================================================================== cómo sale
def resultado(p, pid, pers, f):
    """Cómo sale una fantasía: si le encanta, encanta; si le daba curiosidad, a veces le gusta y otras pide parar. Sale lo
    mismo todo el día, para que volver a cargar la partida no lo cambie."""
    g = gusto(p, pid, pers, f["id"])
    if g == "encanta":
        return "encanta"
    if g == "no":                                              # no debería llegar aquí: un no ya se ha respetado antes
        return "para"
    rng = random.Random(f"{p.j.semilla}-{p.dia}-{pid}-{f['id']}-prueba")
    return "gusta" if rng.random() * 100 < AJ("curiosidad_gusta_pct") else "para"


def aplicar_resultado(p, pid, pers, f, res, preguntando=False):
    """Las consecuencias: lo que le encanta acerca mucho, lo que le ha gustado probar acerca, y lo que no era lo suyo aleja un
    poco (menos si al parar le preguntas cómo está). Devuelve (ánimo de más, la frase de después)."""
    r = p.relacion(pid)
    it = intima(r)
    fid = f["id"]
    n = pers["nombre"]
    if res == "encanta":
        saber(r, fid, "encanta")
        extra = AJ.entero("afinidad_deseo_cumplido") if fid in it["deseos"] else 0
        p.sumar_afinidad(pid, AJ.entero("afinidad_encanta") + extra)
        return AJ.entero("animo_encanta"), AJ.frase("frases_encanta_despues", n=n)
    if res == "gusta":
        it["probadas"][fid] = "encanta"
        saber(r, fid, "encanta")
        p.sumar_afinidad(pid, AJ.entero("afinidad_curiosidad"))
        return AJ.entero("animo_curiosidad"), AJ.frase("frases_gusta_despues", n=n)
    it["probadas"][fid] = "no"
    saber(r, fid, "no")
    if fid in it["deseos"]:
        it["deseos"].remove(fid)
    cambio = -AJ.entero("afinidad_no_gusto") + (AJ.entero("afinidad_parar_preguntando") if preguntando else 0)
    if cambio:
        p.sumar_afinidad(pid, cambio)
    return 0, AJ.frase("frases_parar_preguntando" if preguntando else "frases_parar_callando", n=n)
