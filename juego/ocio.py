"""El tiempo libre (versión 1.8.0): billar, dardos, bolos, golf, tenis, pulsos, póquer, apuestas de caballos, caza y
carreras deportivas.

Todo está en los datos (data/datos/ocio.json): los números y las frases en «ocio»; qué se juega y dónde en «juegos_ocio»;
los rivales con su carácter, las zonas de la diana, los palos y los hoyos del golf, las mesas de póquer, los caballos, las
presas, las licencias y las pruebas deportivas, cada uno en su sección. Aquí están los menús y lo que pasa al acabar:
el dinero, la amistad o la afinidad, los récords y los retos con los amigos conectados. Los minijuegos que se juegan de
oído están en ocio_juegos.py, y el póquer en ocio_poquer.py.

Lo que se guarda en la partida va en j.ocio: {"licencias": {id: día hasta el que vale}, "capturas": [pieza], "records":
{clave: marca}, "circuito": {prueba: marca}, "jugadas": {juego: partidas}, "ganadas": {juego: n}}. Cada pieza cazada es
{"presa", "nombre", "carne" y "piel" (lo que pagan, en euros), "kg" (kilos de carne), "calidad" (estrellas por lo limpio
del tiro), "aderezada" (despiezada en la caseta) y "furtiva" (sin precinto: cazada fuera de la ley y sin que te viera el
guarda)}. Las de partidas anteriores, sin esos campos, cuentan como calidad 1, enteras, legales y con los kilos de su presa.

Lo demás de la caza vive en sus subsistemas: los encargos y la patrulla contra furtivos (encargos_caza.py), el rastreo y
el perro (rastreo_caza.py), los animales jefe, las batidas, las embestidas, los trofeos y los guisos (caza_mayor.py) y la
caza furtiva con su mercado negro (caza_furtiva.py). La caseta del coto (menu_coto) junta lo de todos.
"""
from .i18n import tr
from .formato import euros
import random

from . import azar_comun
from . import contenido
from .ajustes import Ajustes
from .menus import Menu, Opcion, SALIDAS

AJ = Ajustes("ocio", {
    "punteria_paso": 0.08, "punteria_tolerancia": 0.07, "punteria_ping": 0.32, "barrido_velocidad": 0.75, "barrido_tolerancia": 0.07,
    "amistad_minima": 0, "amistad_gana": 3, "afinidad_gana": 2, "horas_partida": 1,
    "billar_bolas": 7, "dardos_rondas": 5, "dardos_por_ronda": 3, "bolos_tiradas": 5, "bolos_pleno_extra": 10, "bolos_semipleno_extra": 5,
    "golf_green": 18, "golf_hoyo": 1.2, "golf_calle": 22, "golf_desvio": 60, "golf_viento_max": 30, "golf_viento_efecto": 0.35, "golf_agua_prob": 45,
    "golf_golpes_tope": 4, "tenis_juegos": 4, "tenis_ventana": 0.45, "tenis_viaje": 1.1,
    "pulso_ritmo": 0.55, "pulso_ventana": 0.16, "pulso_empuje": 0.075, "pulso_rival": 0.09, "pulso_gimnasio": 60,
    "poquer_rivales": 4, "poquer_simulaciones": 50,
    "caballos_corredores": 6, "caballos_carreras_dia": 4, "caballos_margen": 15, "caballos_duracion": 36, "caballos_colocado": 35,
    "caza_segundos": 150, "caza_horas": 3, "caza_dias_estacion": 7, "caza_alquiler": 40, "caza_cartuchos": 8, "caza_guarda_prob": 55,
    "caza_multa_licencia": 600, "caza_multa_veda": 900, "caza_multa_protegida": 2500, "caza_cada": 7, "caza_acercarse": 12, "caza_giro": 15,
    "caza_reclamo_espera": 20, "caza_calidad_max": 5, "caza_calidad_venta": 10, "caza_despiece_horas": 0.5, "caza_despiece_kg_hora": 30,
    "caza_despiece_mejora": 25,
    "prueba_escala": 40, "prueba_sprint_seg": 3, "prueba_sprint_aguante": 18, "prueba_respirar_cada": 4, "prueba_aviso_cada": 18,
    "ritmo_correr": 0.34, "ritmo_bici": 0.28, "ritmo_nadar": 0.5, "vel_correr": 4.2, "vel_bici": 10.5, "vel_nadar": 1.5,
}, {
    "frases_amigo_viene": [tr("{n} llega en un rato: «A ver qué sabes hacer».")],
    "frases_amigo_no": [tr("{n} no puede venir ahora: está liado.")],
    "frases_pareja_gana": [tr("{n} se ríe: «Te he ganado, y lo sabes».")],
    "frases_pareja_pierde": [tr("{n} te mira de reojo: «Has tenido suerte».")],
    "frases_rival_gana": [tr("{n} recoge el dinero: «Otro día será».")],
    "frases_rival_pierde": [tr("{n} te da la mano: «Bien jugado».")],
    "frases_record": [tr("¡Nuevo récord personal!")],
    "frases_record_circuito": [tr("¡Récord de la prueba! Mejoras la marca que tenía {quien}.")],
    "frases_caballos_salida": [tr("¡Salen! {a} se coloca en cabeza.")],
    "frases_caballos_medio": [tr("A mitad de carrera, {a} manda, seguido de {b}. {c} va tercero.")],
    "frases_caballos_final": [tr("¡Recta final! {a} y {b} se lo juegan, y cuidado con {c}.")],
    "frases_caballos_meta": [tr("¡Gana {a}! Por detrás, {b} y {c}.")],
    "frases_caza_licencia": [tr("Un guarda del coto te para: no tienes la licencia en regla.")],
    "frases_caza_veda": [tr("El guarda te alcanza: «Eso está en veda»."),],
    "frases_caza_protegida": [tr("El guarda se pone serio: «Esa especie está protegida»."),],
    "frases_caza_sin_guarda": [tr("Nadie te ha visto. Esta vez.")],
    "frases_triatlon_transicion": [tr("Transición: del {de} al {a}. Pulsa Intro para cambiar rápido.")],
    "estaciones": ["otoño", "invierno", "primavera", "verano"],
    "tipos_venta_caza": ["taberna", "empenos"],
    "troneras": [tr("la tronera de la esquina derecha del fondo"), tr("la tronera de la esquina izquierda del fondo"), tr("la tronera del centro, a la derecha"),
                 tr("la tronera del centro, a la izquierda"), tr("la tronera de la esquina derecha, cerca de ti"), tr("la tronera de la esquina izquierda, cerca de ti")],
}, cero=("amistad_minima", "amistad_gana", "afinidad_gana", "caza_guarda_prob", "golf_agua_prob", "bolos_pleno_extra", "bolos_semipleno_extra", "caza_alquiler"))

# Los minijuegos que se juegan contra alguien (o solos) en una pantalla de oído. El póquer, los caballos, la caza y las
# pruebas tienen su propio menú.
DE_PANTALLA = ("billar", "dardos", "bolos", "golf", "tenis", "pulsos")
# Qué palabra describe a cada carácter de los rivales de los datos. Uno que no esté aquí se dice tal cual.
CARACTERES = {"prudente": tr("prudente"), "agresiva": tr("agresiva"), "agresivo": tr("agresivo"), "farolero": tr("farolero"), "farolera": tr("farolera"),
              "experta": tr("experta"), "experto": tr("experto"), "bruto": tr("bruto"), "bruta": tr("bruta"), "novato": tr("novato"), "novata": tr("novata"),
              "calculadora": tr("calculadora"), "calculador": tr("calculador"), "fanfarrón": tr("fanfarrón"), "competitiva": tr("competitiva"), "competitivo": tr("competitivo"),
              "constante": tr("constante"), "veterano": tr("veterano"), "veterana": tr("veterana"), "amistoso": tr("amistoso")}


# ===================================================================== datos
def lista(p, clave):
    return [x for x in p.datos.get(clave, []) if isinstance(x, dict) and x.get("id")]


def de(p, clave, ident):
    return next((x for x in lista(p, clave) if x["id"] == ident), None)


def estado(p):
    """Lo del tiempo libre que se guarda en la partida. Una partida de antes de la 1.8.0 empieza sin nada."""
    o = p.j.__dict__.setdefault("ocio", {})
    if not isinstance(o, dict):
        o = p.j.ocio = {}
    for k in ("licencias", "records", "circuito", "jugadas", "ganadas"):
        if not isinstance(o.get(k), dict):
            o[k] = {}
    if not isinstance(o.get("capturas"), list):
        o["capturas"] = []
    return o


def juegos_en(p, l):
    """Los juegos de los datos que hay en ese lugar: por su tipo, por su identificador o por su campo «ocio»."""
    propios = l.get("ocio") or []
    return [g for g in lista(p, "juegos_ocio") if (l.tipo in (g.get("tipos") or []) or l.id in (g.get("lugares") or []) or g["id"] in propios)
            and not (g["id"] == "caballos" and l.tipo == "casino" and not p.cfg["casino_caballos"])]       # la sala de apuestas del casino, con su opción


def caracter_txt(r):
    c = str(r.get("caracter", "") or "")
    return CARACTERES.get(c, tr(c)) if c else ""


def calidad(err, tol):
    """De 0 a 1: lo bien que has apuntado. Dentro de la tolerancia, 1; muy lejos, 0."""
    e = abs(err)
    return 1.0 if e <= tol else max(0.0, 1.0 - (e - tol) / max(0.001, tol * 5))


def calidad_rival(r, rng=random):
    """Cómo le sale una jugada al rival, de 0 a 1, según su habilidad, con su poco de suerte."""
    return max(0.0, min(1.0, rng.gauss(float(r.get("habilidad", 50)) / 100.0, 0.17)))


def fuerza_gimnasio(p):
    """De 0 a 1: lo que has entrenado en el gimnasio. La salud máxima va de 100 a 150."""
    return max(0.0, min(1.0, (float(p.j.salud_max) - 100.0) / 50.0))


def tiempo_txt(seg):
    seg = int(round(seg))
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    if h:
        return tr("{h} h {m} min {s} s").format(h=h, m=m, s=s)
    return tr("{m} minutos y {s} segundos").format(m=m, s=s) if m else tr("{s} segundos").format(s=s)


# ===================================================================== estaciones y licencias
def estacion(p, dia=None):
    """(nombre de la estación, día dentro de ella, días que tiene). El año de caza son las estaciones de los datos, cada una
    de los días que digan (caza_dias_estacion), una tras otra desde el primer día de la partida."""
    est = AJ.lista("estaciones") or ["otoño"]
    from .clima import dias_estacion                     # la ciudad sigue el mismo calendario; los datos del clima pueden cambiar cuánto dura (1.8.3)
    n = max(1, dias_estacion() or AJ.entero("caza_dias_estacion"))
    d = (p.dia if dia is None else dia) - 1
    return est[(d // n) % len(est)], d % n + 1, n


def en_temporada(p, presa):
    e = presa.get("estaciones") or []
    return bool(e) and estacion(p)[0] in e and not presa.get("protegida")


def temporada_txt(p):
    nombre, dia, n = estacion(p)
    abiertas = [x["nombre"] for x in lista(p, "presas_caza") if en_temporada(p, x)]
    vedadas = [x["nombre"] for x in lista(p, "presas_caza") if not en_temporada(p, x) and not x.get("protegida")]
    protegidas = [x["nombre"] for x in lista(p, "presas_caza") if x.get("protegida")]
    t = tr("Es {e}, día {d} de {n}.").format(e=tr(nombre), d=dia, n=n)
    t += " " + (tr("En temporada: {v}.").format(v=", ".join(abiertas)) if abiertas else tr("Ahora no hay nada en temporada: toda la caza está en veda."))
    if vedadas:
        t += " " + tr("En veda: {v}.").format(v=", ".join(vedadas))
    if protegidas:
        t += " " + tr("Protegidas siempre: {v}.").format(v=", ".join(protegidas))
    return t


def licencia_vale(p, ident):
    return int(estado(p)["licencias"].get(ident, 0) or 0) >= p.dia


def licencia_txt(p, lic):
    hasta = int(estado(p)["licencias"].get(lic["id"], 0) or 0)
    if hasta >= p.dia:
        return tr("{nombre}: en regla hasta el día {d}").format(nombre=lic["nombre"], d=hasta)
    return tr("{nombre}: no la tienes").format(nombre=lic["nombre"]) if not hasta else tr("{nombre}: caducada el día {d}").format(nombre=lic["nombre"], d=hasta)


def licencias_aqui(p, l):
    return [x for x in lista(p, "licencias_ocio") if l.tipo in (x.get("tipos") or []) or l.id in (x.get("lugares") or [])]


def precio_licencia(p, lic):
    """Lo que cuesta, con lo que haya decidido el ayuntamiento (politica.py)."""
    f = p.po_factor("licencias") if hasattr(p, "po_factor") else 1.0
    return int(round(int(lic.get("precio", 0)) * f))


def sacar_licencia(p, lic):
    req = lic.get("requiere")
    if req and not licencia_vale(p, req):
        otra = de(p, "licencias_ocio", req)
        p.app.son("error")
        p.decir(tr("Antes necesitas {v}.").format(v=(otra or {}).get("nombre", req)), True)
        return False
    if not p.pagar(precio_licencia(p, lic)):
        return False
    o = estado(p)
    o["licencias"][lic["id"]] = max(int(o["licencias"].get(lic["id"], 0) or 0), p.dia) + int(lic.get("dias", 28))
    p.son("diploma", cat="interfaz")
    p.decir(tr("Te dan {nombre}. Vale hasta el día {d}.").format(nombre=lic["nombre"], d=o["licencias"][lic["id"]]), True)
    return True


def licencia_para(p, presa):
    """La licencia que falta para cazar esa presa, o None si está todo en regla."""
    for lic in lista(p, "licencias_ocio"):
        presas = lic.get("presas") or []                       # sin lista de presas, es la licencia de toda la caza
        if (not presas or presa["id"] in presas) and not licencia_vale(p, lic["id"]):
            return lic
    return None


# ===================================================================== rivales
def rivales_para(p, juego):
    return [r for r in lista(p, "rivales_ocio") if not r.get("juegos") or juego in r["juegos"]]


def rival_de_datos(r):
    d = dict(r)
    d["tipo"] = "rival"
    return d


def amigos(p):
    """La gente que te ha dado su número y te aprecia lo bastante para echar una partida."""
    return [c for c in p.j.conocidos if isinstance(c, dict) and c.get("nombre") and int(c.get("amistad", 0) or 0) >= AJ.entero("amistad_minima")]


def rival_de_amigo(c):
    rng = random.Random(str(c.get("nombre")) + str(c.get("oficio", "")))     # cada amigo juega siempre más o menos igual
    return {"id": "amigo", "nombre": c["nombre"], "genero": c.get("genero", "h"), "caracter": c.get("caracter", "amistoso"), "habilidad": rng.randint(30, 75),
            "farol": rng.randint(5, 40), "agresividad": rng.randint(20, 70), "fuerza": rng.randint(30, 80), "tipo": "amigo"}


def rival_acompanante(p):
    a = p.acompanante
    if not a:
        return None
    rng = random.Random(str(a.get("pid")))
    return {"id": "acompanante", "nombre": a["nombre"], "pid": a.get("pid"), "caracter": "amistoso", "habilidad": rng.randint(30, 70), "farol": 20,
            "agresividad": 40, "fuerza": rng.randint(30, 70), "tipo": "acompanante"}


def rival_pareja(p, pers):
    rng = random.Random(str(pers.get("id")))
    return {"id": "pareja", "nombre": pers["nombre"], "pid": pers["id"], "caracter": "amistoso", "habilidad": rng.randint(30, 70), "farol": 20,
            "agresividad": 40, "fuerza": rng.randint(30, 70), "tipo": "cita"}


def rival_txt(r):
    if r is None or r.get("tipo") == "solo":
        return tr("solo")
    c = caracter_txt(r)
    return r["nombre"] + (", " + c if c else "")


# ===================================================================== al acabar
def terminar(p, ctx, resultado, puntos=0.0, texto=""):
    """Lo que pasa al acabar un minijuego. resultado: gana, pierde, empate, abandona o solo (jugando sin rival)."""
    app = p.app
    o = estado(p)
    g = ctx["juego"]
    r = ctx.get("rival") or {"tipo": "solo"}
    apuesta = int(ctx.get("apuesta", 0) or 0)
    o["jugadas"][g] = int(o["jugadas"].get(g, 0)) + 1
    partes = [texto] if texto else []
    if resultado == "gana":
        o["ganadas"][g] = int(o["ganadas"].get(g, 0)) + 1
        if apuesta:
            p.dar_dinero(apuesta * 2)
            partes.append(tr("Te llevas {v}.").format(v=euros(apuesta * 2)))
    elif resultado == "empate" and apuesta:
        p.dar_dinero(apuesta)
        partes.append(tr("Empate: recuperas tu apuesta."))
    elif resultado in ("pierde", "abandona") and apuesta:
        partes.append(tr("Pierdes {v}.").format(v=euros(apuesta)))
    if resultado != "abandona" and r.get("tipo") not in (None, "solo"):
        n = r["nombre"]
        if r["tipo"] in ("acompanante", "cita"):
            frase = AJ.frase("frases_pareja_gana" if resultado == "pierde" else "frases_pareja_pierde", n=n)
            partes.append(_genero(frase))
            if r["tipo"] == "acompanante" and p.acompanante:
                p.acompanante["puntos"] = int(p.acompanante.get("puntos", 0)) + AJ.entero("afinidad_gana")
            elif r.get("pid"):
                p.sumar_afinidad(r["pid"], AJ.entero("afinidad_gana"))
        elif r["tipo"] == "amigo":
            c = next((x for x in p.j.conocidos if x.get("nombre") == n), None)
            if c is not None:
                c["amistad"] = min(100, int(c.get("amistad", 0) or 0) + AJ.entero("amistad_gana"))
                c["ultimo"] = p.dia
            partes.append(_genero(AJ.frase("frases_rival_gana" if resultado == "pierde" else "frases_rival_pierde", n=n)))
        else:
            partes.append(_genero(AJ.frase("frases_rival_gana" if resultado == "pierde" else "frases_rival_pierde", n=n)))
    if resultado == "gana":
        p.cambiar_animo(3)
    if ctx.get("horas"):
        p.pasar_horas(float(ctx["horas"]))
    if ctx.get("record"):
        t = apuntar_record(p, ctx["record"], puntos, menor=ctx.get("record_menor", False))
        if t:
            partes.append(t)
    partes.append(tr("Tienes {v}.").format(v=euros(p.j.dinero)))
    app.son("mision_ok" if resultado in ("gana", "solo") else "mision_fallo" if resultado in ("pierde", "abandona") else "menu_ok", vol=0.6)
    p.decir(" ".join(x for x in partes if x), True)
    if ctx.get("desafio"):
        p.desafio_puntos(float(puntos))
    fin = ctx.get("al_terminar")
    if fin:
        fin(resultado, puntos)


def _genero(texto):
    from .ajustes import quien_es
    return quien_es(texto)


def apuntar_record(p, clave, marca, menor=False):
    """Guarda tu mejor marca. Con menor, es mejor la más baja (un tiempo o unos golpes). Devuelve la frase, o ""."""
    rec = estado(p)["records"]
    antes = rec.get(clave)
    if antes is None or (marca < antes if menor else marca > antes):
        rec[clave] = marca
        return AJ.frase("frases_record") if antes is not None else ""
    return ""


# ===================================================================== en los lugares
def con_ocio(p, l, menu):
    """Añade al menú de un local lo que se juega allí, las licencias que se sacan allí y la venta de la caza."""
    if not opciones(p, l):
        return
    fuente = menu._fuente

    def ops():
        base = list(fuente() if callable(fuente) else fuente)
        nuevas = opciones(p, l)                                  # se rehacen cada vez: la venta de la caza sale solo si llevas algo
        donde = len(base) - 1 if base and base[-1].texto.startswith(SALIDAS) else len(base)
        base[donde:donde] = nuevas
        return base
    menu._fuente = ops
    menu.refrescar(False)


def opciones(p, l):
    ops = []
    for g in juegos_en(p, l):
        ops.append(Opcion(_titulo_juego(p, l, g), _entrar(p, l, g), ayuda=g.get("ayuda", "")))
    for lic in licencias_aqui(p, l):
        ops.append(Opcion((lambda lic=lic: licencia_txt(p, lic) + ". " + tr("Sacarla: {v}").format(v=euros(precio_licencia(p, lic)))), (lambda lic=lic: sacar_licencia(p, lic)),
                          ayuda=lic.get("desc", "")))
    if l.tipo in AJ.lista("tipos_venta_caza") and legales(p):
        ops.append(Opcion(lambda: venta_caza_txt(p), lambda: vender_caza(p), ayuda=tr("Te compran la carne y las pieles de lo que has cazado con precinto.")))
    if l.tipo != "coto":                                         # lo del coto va en su caseta (menu_coto)
        ops += p.sis.caza_mayor.opciones_local(l) + p.sis.caza_furtiva.opciones_local(l)      # los guisos en la taberna; el mercado negro
    return ops


def _titulo_juego(p, l, g):
    if g["id"] == "poquer" and l.tipo == "taberna":
        return tr("Póquer en la trastienda")
    if g["id"] == "pruebas":
        return tr("Carreras deportivas: inscribirte")
    if g["id"] == "caza":
        return tr("Salir de caza")
    if g["id"] == "caballos":
        return tr("Apostar a las carreras de caballos")
    return tr("Jugar al {v}").format(v=g["nombre"].lower()) if g["id"] in ("billar", "golf", "tenis", "poquer") else tr("Jugar a los {v}").format(v=g["nombre"].lower()) \
        if g["id"] in ("dardos", "bolos", "pulsos") else g["nombre"]


def _entrar(p, l, g, intro=None):
    def f():
        if p.mision or p.trabajo:
            p.app.son("error")
            p.decir(tr("Termina antes lo que tienes entre manos."), True)
            return
        if g["id"] == "poquer":
            from . import ocio_poquer
            ocio_poquer.menu_mesas(p, l, g)
        elif g["id"] == "caballos":
            menu_caballos(p, l, g, intro)
        elif g["id"] == "caza":
            menu_coto(p, l, g, intro)
        elif g["id"] == "pruebas":
            menu_pruebas(p, l, g, intro)
        else:
            menu_partida(p, l, g)
    return f


def menu_lugar(p, l, mas=False):
    """Un lugar que no tiene menú propio pero sí juegos (la bolera, el club deportivo, el hipódromo, el coto o el campo de
    golf): su descripción y lo que se hace allí. Devuelve False si allí no hay nada. Con mas, el sitio tiene además otras
    cosas (las clases de equitación del hipódromo, montar a caballo en el coto: oficios_jugados.extras, que menus_lugar
    pone después en el menú)."""
    ops = opciones(p, l)
    if not ops:
        return False
    juegos = juegos_en(p, l)
    if len(ops) == 1 and len(juegos) == 1 and juegos[0]["id"] in ("caza", "caballos", "pruebas"):     # un sitio para una sola cosa
        if not mas:
            _entrar(p, l, juegos[0], intro=l.desc)()             # su menú, directamente
            return True
        p.app.abrir(Menu(p.app, lambda: tr("{nombre}. Tienes {v}").format(nombre=l.nombre, v=euros(p.j.dinero)), ops, intro=l.desc or None))
        return True                                              # y si hay más, lo suyo lo primero: Intro lleva a las apuestas o a la caza
    if l.desc:
        ops.insert(0, Opcion(l.desc, ayuda=tr("Cómo es este sitio. Intro lo vuelve a leer.")))
    p.app.abrir(Menu(p.app, lambda: tr("{nombre}. Tienes {v}").format(nombre=l.nombre, v=euros(p.j.dinero)), ops))
    return True


# ===================================================================== partida contra alguien
def menu_partida(p, l, g, rival=None, al_terminar=None, sin_apuesta=False):
    """Antes de una partida: contra quién, cuánto os jugáis y, en el golf, cuántos hoyos."""
    app = p.app
    ident = g["id"]
    apuestas = [int(x) for x in (g.get("apuestas") or [0])] or [0]
    sel = {"apuesta": 0 if sin_apuesta else min(1, len(apuestas) - 1), "rival": rival, "hoyos": 3}
    rng = random.Random(f"{p.dia}:{l.id}:{ident}")             # la gente del local cambia cada día
    del_local = [rival_de_datos(r) for r in rng.sample(rivales_para(p, ident), min(3, len(rivales_para(p, ident))))]

    def cambiar_apuesta(d):
        sel["apuesta"] = (sel["apuesta"] + d) % len(apuestas)

    def elegir(r):
        def f():
            sel["rival"] = r
            app.son("menu_ok")
            if r and r.get("saludo"):
                p.decir(_genero(r["saludo"]), True)
            m.refrescar(False)
            m.i = len(m.opciones) - 2
            m.leer()
        return f

    def llamar_amigo(c):
        def f():
            if rng.random() < 0.2:
                app.son("rechazo")
                p.decir(AJ.frase("frases_amigo_no", n=c["nombre"]), True)
                return
            p.pasar_horas(0.25)
            p.decir(AJ.frase("frases_amigo_viene", n=c["nombre"]), True)
            elegir(rival_de_amigo(c))()
        return f

    def empezar():
        r = sel["rival"] or {"tipo": "solo", "nombre": tr("nadie")}
        apuesta = 0 if r.get("tipo") == "solo" or sin_apuesta else apuestas[sel["apuesta"]]
        if r.get("tipo") == "solo" and ident in ("billar", "pulsos", "tenis"):
            app.son("error")
            p.decir(tr("A esto no se juega solo: elige contra quién."), True)
            return
        precio = int(g.get("precio", 0) or 0)
        if not p.pagar(precio + apuesta):
            return
        app.cerrar(m)
        ctx = {"juego": ident, "rival": r, "apuesta": apuesta, "lugar": l.id, "al_terminar": al_terminar,
               "horas": AJ("horas_partida") if ident not in ("golf",) else 0.5 * sel["hoyos"], "hoyos": sel["hoyos"]}
        if ident in ("golf", "bolos", "dardos") and r.get("tipo") == "solo":
            ctx["record"] = f"{ident}_{sel['hoyos']}" if ident == "golf" else ident
            ctx["record_menor"] = ident == "golf"
        lanzar(p, ctx)

    def ops():
        lista_ops = []
        r = sel["rival"]
        lista_ops.append(Opcion(lambda: tr("Contra: {v}").format(v=rival_txt(r) if r else tr("sin elegir")),
                                ayuda=tr("Con quién juegas. Elige abajo a alguien del local, a un amigo que te haya dado su número o a quien va contigo.")))
        for x in del_local:
            lista_ops.append(Opcion(tr("Retar a {v}").format(v=rival_txt(x)), elegir(x),
                                    ayuda=tr("Alguien del local. Su carácter dice cómo juega: los expertos fallan poco y los novatos mucho.")))
        a = rival_acompanante(p)
        if a and not al_terminar:
            lista_ops.append(Opcion(tr("Jugar con {n}, que va contigo").format(n=a["nombre"]), elegir(a),
                                    ayuda=tr("Una partida juntos. Os acerca, ganes o pierdas.")))
        for c in amigos(p)[:6] if not al_terminar else []:
            lista_ops.append(Opcion(tr("Llamar a {n} para echar una partida").format(n=c["nombre"]), llamar_amigo(c),
                                    ayuda=tr("Un amigo que te dio su número. Si puede, viene en un rato; jugar juntos os hace más amigos.")))
        if ident in ("golf", "bolos", "dardos") and not al_terminar:
            lista_ops.append(Opcion(tr("Jugar solo, contra tu récord"), elegir({"tipo": "solo", "nombre": tr("nadie")}),
                                    ayuda=tr("Sin rival ni apuesta. Se apunta tu mejor marca.")))
        if ident == "golf":
            n = max(1, len(lista(p, "hoyos_golf")))
            vueltas = sorted({min(3, n), n})
            lista_ops.append(Opcion(lambda: tr("Hoyos de la vuelta: {n}").format(n=sel["hoyos"]), None,
                                    ajuste=lambda d: sel.update(hoyos=vueltas[((vueltas.index(sel["hoyos"]) if sel["hoyos"] in vueltas else 0) + d) % len(vueltas)]),
                                    ayuda=tr("Con izquierda y derecha: una vuelta corta o la vuelta entera.")))
        if not sin_apuesta and len(apuestas) > 1 and (r is None or r.get("tipo") != "solo"):
            lista_ops.append(Opcion(lambda: tr("Apuesta: {v}").format(v=euros(apuestas[sel["apuesta"]]) if apuestas[sel["apuesta"]] else tr("sin apuesta")), None,
                                    ajuste=cambiar_apuesta, ayuda=tr("Con izquierda y derecha. Pones tu parte al empezar y quien gana se lleva las dos.")))
        if g.get("desafio") and not al_terminar:
            if p.en_servidor:
                lista_ops.append(Opcion(tr("Retar a otros jugadores: no se puede en un servidor"),
                                        ayuda=tr("En un servidor en línea los retos de ocio entre jugadores no están. Juega contra la gente del local o solo.")))
            elif p.online_activo() and p.remotos:
                lista_ops.append(Opcion(tr("Retar a tus amigos conectados"), lambda: retar_amigos(p, ident, apuestas[sel["apuesta"]], sel["hoyos"], m),
                                        ayuda=tr("Cada uno juega su partida y quien saque mejor marca se lleva las apuestas. Se acepta desde el móvil, en Jugar con amigos.")))
        precio = int(g.get("precio", 0) or 0)
        lista_ops.append(Opcion(tr("Empezar") + (": " + euros(precio) if precio else ""), empezar,
                                ayuda=g.get("ayuda", "") + " " + tr("En la partida, F1 dice las teclas.")))
        lista_ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista_ops
    m = Menu(app, lambda: g["nombre"] + ". " + tr("Tienes {v}").format(v=euros(p.j.dinero)), ops, intro=tr("Elige contra quién y cuánto os jugáis"))
    app.abrir(m)
    return m


def lanzar(p, ctx):
    """Abre el minijuego de la partida que se ha preparado."""
    from . import ocio_juegos as oj
    clase = {"billar": oj.Billar, "dardos": oj.Dardos, "bolos": oj.Bolos, "golf": oj.Golf, "tenis": oj.Tenis, "pulsos": oj.Pulsos}[ctx["juego"]]
    pantalla = clase(p.app, p, ctx)
    p.app.abrir(pantalla)
    return pantalla


# ===================================================================== retos con los amigos conectados
def retar_amigos(p, juego, apuesta, extra, menu=None):
    ok, txt = p.proponer_desafio(juego, apuesta, extra)
    p.app.son("menu_ok" if ok else "error")
    p.decir(txt, True)
    if ok and menu is not None:
        p.app.cerrar(menu)


def jugar_desafio(p, juego, extra):
    """Empieza la parte de un reto entre amigos que le toca a este jugador: su partida, sin rival y sin apuesta (las
    apuestas del reto ya están puestas)."""
    if juego == "pruebas":
        pr = de(p, "pruebas_deportivas", extra) or (lista(p, "pruebas_deportivas") or [None])[0]
        if pr is None:
            return
        from . import ocio_juegos as oj
        p.app.abrir(oj.Prueba(p.app, p, {"juego": "pruebas", "prueba": pr, "rival": {"tipo": "solo"}, "apuesta": 0, "desafio": True}))
        return
    ctx = {"juego": juego, "rival": {"tipo": "solo", "nombre": tr("nadie")}, "apuesta": 0, "desafio": True, "hoyos": int(extra or 3), "lugar": None}
    lanzar(p, ctx)


# ===================================================================== caza
def segun_genero(presa, masc, fem):
    """La frase entera que toca según el género del nombre de la presa: «un conejo», «una perdiz» («genero»: «m»)."""
    return fem if str(presa.get("genero", "h") or "h") == "m" else masc


def presa_de(p, ident):
    """La presa de los datos por su identificador, o {} si ya no está (un mod que la quitó)."""
    return de(p, "presas_caza", ident) or {}


def cuantas(presa, n):
    """«un conejo», «una perdiz», «3 conejos»: una cantidad de una presa, entera."""
    if int(n) == 1:
        return segun_genero(presa, tr("un {nombre}"), tr("una {nombre}")).format(nombre=presa.get("nombre", ""))
    return tr("{n} {plural}").format(n=int(n), plural=presa.get("plural") or presa.get("nombre", ""))


def presas_normales(p, aqui=None):
    """Las presas que salen en una jornada normal en esta localidad: los animales jefe solo salen en su rececho."""
    aqui = p.mundo.id if aqui is None else aqui
    return [x for x in lista(p, "presas_caza") if not x.get("jefe") and (not x.get("mapas") or aqui in x["mapas"])]


def calidad_activa(p):
    return bool(p.cfg["caza_calidad"])


def estrellas(punteria):
    """Las estrellas de una pieza, de 1 al máximo, por lo limpio del tiro (de 0 a 1: lo centrado y lo cerca)."""
    maxc = max(1, AJ.entero("caza_calidad_max"))
    return max(1, min(maxc, 1 + int(round(max(0.0, min(1.0, float(punteria))) * (maxc - 1)))))


def nueva_pieza(p, presa, punteria=0.5, rng=random, furtiva=False):
    """Una pieza recién cobrada: lo que pagan por su carne y su piel, sus kilos de carne y su calidad."""
    f = rng.uniform(0.8, 1.2)                                    # cada animal pesa lo suyo: la carne y los kilos van a la par
    return {"presa": presa["id"], "nombre": presa["nombre"], "carne": int(round(float(presa.get("carne", 0) or 0) * f)),
            "piel": int(round(float(presa.get("piel", 0) or 0) * rng.uniform(0.8, 1.2))), "kg": round(float(presa.get("kg", 0) or 0) * f, 1),
            "calidad": estrellas(punteria) if calidad_activa(p) else 1, "aderezada": False, "furtiva": bool(furtiva)}


def calidad_pieza(x):
    try:
        return max(1, int(x.get("calidad", 1) or 1))
    except (TypeError, ValueError):
        return 1


def kg_pieza(p, x):
    """Los kilos de carne de una pieza; una de una partida de antes, los de su presa."""
    try:
        return max(0.0, float(x["kg"]))
    except (KeyError, TypeError, ValueError):
        return max(0.0, float(presa_de(p, x.get("presa")).get("kg", 0) or 0))


def valor_pieza(p, x):
    """Lo que pagan por una pieza: la carne y la piel, más lo que suben su calidad y el despiece."""
    base = int(x.get("carne", 0) or 0) + int(x.get("piel", 0) or 0)
    if base <= 0:
        return 0
    extra = 0.0
    if calidad_activa(p):
        extra = (calidad_pieza(x) - 1) * AJ("caza_calidad_venta") + (AJ("caza_despiece_mejora") if x.get("aderezada") else 0)
    return int(round(base * (1.0 + extra / 100.0)))


def legales(p):
    """Las piezas con su precinto: las que se cazaron en regla, o fuera de ella sin la caza furtiva encendida."""
    return [x for x in estado(p)["capturas"] if not x.get("furtiva")]


def furtivas(p):
    return [x for x in estado(p)["capturas"] if x.get("furtiva")]


def valor_capturas(p, piezas=None):
    return sum(valor_pieza(p, x) for x in (legales(p) if piezas is None else piezas))


def _grupo_txt(p, presa, n, cal, aderezada):
    """Una línea de lo que llevas, entera: «2 piezas de conejo de calidad 3 de 5, despiezadas»."""
    maxc = AJ.entero("caza_calidad_max")
    nombre = presa.get("nombre", "")
    if not calidad_activa(p):
        return tr("una pieza de {nombre}").format(nombre=nombre) if n == 1 else tr("{n} piezas de {nombre}").format(n=n, nombre=nombre)
    if n == 1:
        t = tr("una pieza de {nombre} de calidad {c} de {max}, despiezada") if aderezada else tr("una pieza de {nombre} de calidad {c} de {max}")
    else:
        t = tr("{n} piezas de {nombre} de calidad {c} de {max}, despiezadas") if aderezada else tr("{n} piezas de {nombre} de calidad {c} de {max}")
    return t.format(n=n, nombre=nombre, c=cal, max=maxc)


def _lista_piezas(p, piezas):
    cuenta = {}
    for x in piezas:
        clave = (x.get("presa"), x.get("nombre", ""), calidad_pieza(x) if calidad_activa(p) else 1, bool(x.get("aderezada")) and calidad_activa(p))
        cuenta[clave] = cuenta.get(clave, 0) + 1
    return ", ".join(_grupo_txt(p, presa_de(p, k[0]) or {"nombre": k[1]}, n, k[2], k[3]) for k, n in cuenta.items())


def capturas_txt(p):
    if not estado(p)["capturas"]:
        return tr("No llevas nada cazado.")
    t = tr("Llevas: {v}.").format(v=_lista_piezas(p, legales(p))) if legales(p) else ""
    if furtivas(p):
        t = (t + " " if t else "") + tr("Sin precinto, porque las cazaste fuera de la ley: {v}.").format(v=_lista_piezas(p, furtivas(p)))
    return t


def venta_caza_txt(p):
    n = len(legales(p))
    if n == 1:
        return tr("Vender la carne y la piel: una pieza por {v}").format(v=euros(valor_capturas(p)))
    return tr("Vender la carne y las pieles: {n} piezas por {v}").format(n=n, v=euros(valor_capturas(p)))


def vender_caza(p):
    o = estado(p)
    venta = legales(p)
    if not venta:
        p.app.son("error")
        p.decir(tr("No llevas piezas con precinto. Las que cazaste fuera de la ley no te las compra nadie que trabaje en regla.") if o["capturas"]
                else tr("No llevas nada que vender. Se caza en los cotos."), True)
        return
    total = valor_capturas(p, venta)
    o["capturas"] = [x for x in o["capturas"] if x.get("furtiva")]
    contenido.ingreso(p, "vida", total)                         # en un servidor que lleva la cuenta, el dinero se justifica
    p.dar_dinero(total)
    p.son("dinero", cat="interfaz", vol=0.6)
    p.decir((tr("Vendes una pieza por {v}.") if len(venta) == 1 else tr("Vendes {n} piezas por {v}.")).format(n=len(venta), v=euros(total)), True)


def por_despiezar(p):
    """Las piezas con precinto que aún están enteras: las sin precinto no pasan por la sala del coto."""
    return [x for x in legales(p) if not x.get("aderezada") and (int(x.get("carne", 0) or 0) or kg_pieza(p, x))]


def horas_despiece(p, piezas=None):
    kg = sum(kg_pieza(p, x) for x in (por_despiezar(p) if piezas is None else piezas))
    return round(max(AJ("caza_despiece_horas"), kg / max(1.0, AJ("caza_despiece_kg_hora"))) * 4) / 4      # en cuartos de hora


def horas_txt(h):
    """«media hora», «una hora», «2,5 horas»: lo que se tarda, dicho entero."""
    if h == 0.5:
        return tr("media hora")
    if h == 1:
        return tr("una hora")
    if h < 1:
        return tr("{m} minutos").format(m=int(round(h * 60)))
    return tr("{h} horas").format(h=(str(int(h)) if float(h).is_integer() else str(h).replace(".", ",")))


def despiezar(p):
    """Despieza y prepara en la sala de la caseta las piezas enteras con precinto: valen más al venderlas. Tarda según los
    kilos: un conejo, un rato; un ciervo, un par de horas."""
    piezas = por_despiezar(p)
    if not calidad_activa(p) or not piezas:
        p.app.son("error")
        p.decir(tr("No llevas piezas con precinto por despiezar."), True)
        return False
    h = horas_despiece(p, piezas)
    for x in piezas:
        x["aderezada"] = True
    p.pasar_horas(h)
    p.son("cocina_cortar", vol=0.7)
    p.decir((tr("Despiezas la pieza en la sala de la caseta en {h}: ahora vale un {pct} por ciento más.") if len(piezas) == 1 else
             tr("Despiezas {n} piezas en la sala de la caseta en {h}: ahora valen un {pct} por ciento más.")).format(
        n=len(piezas), h=horas_txt(h), pct=int(AJ("caza_despiece_mejora"))), True)
    return True


ARMAS_CAZA_SERIE = ("escopeta", "escopeta_corredera", "escopeta_combate", "rifle", "rifle_palanca", "carabina", "ballesta", "fusil_semi")


def arma_de_caza(p):
    """El arma tuya con la que se puede cazar y le quedan disparos: escopetas, rifles, carabinas y la ballesta. Las de cada
    coto, en su campo «armas»; si no lo tiene, estas."""
    for ident in ARMAS_CAZA_SERIE:
        a = p.j.armas.get(ident)
        if a and int(a.get("cargador", 0)) + int(a.get("reserva", 0)) > 0:
            return ident
    return None


def salir_a_cazar(p, l, extra=None):
    """Abre la jornada de caza: con tu arma, o alquilando la escopeta del coto. extra: lo que añaden el rastreo (la pieza
    localizada) o el rececho de un animal jefe."""
    from . import ocio_juegos as oj
    arma = arma_de_caza(p)
    cartuchos = 0
    if arma is None:
        if not p.pagar(AJ.entero("caza_alquiler")):
            return False
        cartuchos = AJ.entero("caza_cartuchos")
        arma = "escopeta"
        p.decir(tr("Alquilas una escopeta con {n} cartuchos.").format(n=cartuchos), True)
    ctx = {"juego": "caza", "lugar": l.id, "arma": arma, "cartuchos": cartuchos, "alquilada": cartuchos > 0, "rival": {"tipo": "solo"}, "apuesta": 0}
    ctx.update(extra or {})
    p.app.abrir(oj.Caza(p.app, p, ctx))
    return True


class Arriba:
    """El menú de la caseta, para que lo refresquen los subsistemas: se les piden sus opciones mientras se crea."""

    def __init__(self, dar):
        self.dar = dar

    def refrescar(self, hablar=False):
        self.dar().refrescar(hablar)


def menu_coto(p, l, g, intro=None):
    """La caseta del coto: la temporada, las licencias, salir a cazar, y lo de cada parte de la caza (el rastreo, los
    animales jefe y las batidas, los encargos y la patrulla, el despiece, la venta y los trofeos)."""
    app = p.app

    def hacer(f):
        def g_():
            f()
            m.refrescar(False)
        return g_

    def salir():
        salir_a_cazar(p, l, p.sis.rastreo_caza.contexto_caza())

    arriba = Arriba(lambda: m)

    def ops():
        o = [Opcion(lambda: temporada_txt(p), ayuda=tr("Qué se puede cazar ahora. Fuera de temporada, o una especie protegida, es una multa si te ve el guarda."))]
        for lic in lista(p, "licencias_ocio"):
            o.append(Opcion((lambda lic=lic: licencia_txt(p, lic)), ayuda=lic.get("desc", "") + " " + tr("Se saca en: {v}.").format(v=", ".join(_tipo_txt(t) for t in lic.get("tipos", [])))))
        arma = arma_de_caza(p)
        o.append(Opcion(tr("Salir a cazar") + ("" if arma else ": " + tr("alquilar escopeta y cartuchos, {v}").format(v=euros(AJ.entero("caza_alquiler")))), salir,
                        ayuda=tr("Una jornada de caza de oído. Flechas izquierda y derecha para girarte, flecha arriba para acercarte despacio, flecha abajo para agacharte, "
                                 "D para usar el reclamo e Intro para disparar. F1 lo repite allí.")))
        o += p.sis.rastreo_caza.opciones_coto(arriba)
        o += p.sis.caza_mayor.opciones_coto(l, arriba)
        o.append(Opcion(lambda: capturas_txt(p), ayuda=tr("Lo que has cazado y aún no has vendido.")))
        if por_despiezar(p) and calidad_activa(p):
            o.append(Opcion(lambda: tr("Despiezar las piezas en la sala de la caseta: {h}").format(h=horas_txt(horas_despiece(p))), hacer(lambda: despiezar(p)),
                            ayuda=tr("Despiezas y preparas las piezas con precinto. Tarda según los kilos de carne, y luego cada pieza vale un {pct} por ciento más.").format(
                                pct=int(AJ("caza_despiece_mejora")))))
        if legales(p):
            o.append(Opcion(lambda: venta_caza_txt(p), hacer(lambda: vender_caza(p)), ayuda=tr("El coto te compra la carne y las pieles de las piezas con precinto.")))
        o += p.sis.caza_mayor.opciones_trofeos(arriba)
        o += p.sis.caza_furtiva.opciones_coto(arriba)
        o += p.sis.encargos_caza.opciones_coto(arriba)
        o.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return o
    m = Menu(app, lambda: l.nombre + ". " + tr("Tienes {v}").format(v=euros(p.j.dinero)), ops, intro=intro)
    app.abrir(m)
    return m


def _tipo_txt(t):
    return {"comisaria": tr("el cuartel o la comisaría"), "armeria": tr("una armería"), "coto": tr("un coto")}.get(t, tr(t))


def cobrar_multa(p, importe):
    """Cobra una multa de lo que llevas y, si no llega, del banco. Devuelve lo que se ha podido cobrar."""
    j = p.j
    pagado = min(max(0, j.dinero), importe)
    j.dinero -= pagado
    resto = importe - pagado
    if resto and j.banco > 0:
        b = min(j.banco, resto)
        j.banco -= b
        pagado += b
    p.son("multa", cat="interfaz")
    return pagado


def multa_txt(p, importe, pagado):
    """La multa dicha con lo que de verdad se ha cobrado. Si no llega, se dice lo que pagas y lo mal que queda."""
    if pagado >= importe:
        return tr("Multa de {v}.").format(v=euros(importe))
    p.cambiar_ciudadania(-1.0)
    return tr("Te ponen una multa de {v}, pero solo te llega para pagar {pagado}: los vecinos se enteran y no te miran bien.").format(
        v=euros(importe), pagado=euros(pagado))


def multa_caza(p, presa, motivo):
    """El guarda te ha pillado: la multa y te quitan la pieza. motivo: licencia, veda o protegida."""
    importe = AJ.entero({"licencia": "caza_multa_licencia", "veda": "caza_multa_veda", "protegida": "caza_multa_protegida"}[motivo])
    pagado = cobrar_multa(p, importe)
    p.j.stats["multas_caza"] = p.j.stats.get("multas_caza", 0) + 1
    p.hon_antecedente(2 if motivo == "protegida" else 1, tr("Caza furtiva"))
    quitan = segun_genero(presa, tr("Te quitan el {nombre}."), tr("Te quitan la {nombre}.")).format(nombre=presa["nombre"])
    return AJ.frase("frases_caza_" + motivo) + " " + multa_txt(p, importe, pagado) + " " + quitan


# ===================================================================== caballos
PASOS_CABALLOS = 60                                              # los pasos de cada carrera: los mismos en el juego y en el servidor


def semilla_caballos(p):
    """En un servidor que repite las carreras (contenido.repite): (sid, semilla) de su casa de apuestas, o "espera" si
    todavía no ha llegado (ya se ha pedido). Sin conexión, o con un servidor que no las repite, None."""
    sis = getattr(getattr(p, "sis", None), "contenido", None)
    return sis.caballos_semilla() if sis is not None else None


def carreras_del_dia(p, l):
    """Las carreras de hoy en este sitio, siempre las mismas en el mismo día: hora, caballos y cuotas. En un servidor que
    las repite, salen de la semilla de su casa de apuestas (cada carrera lleva entonces "sv": [sid, número]); si aún no
    ha llegado, no hay ninguna."""
    sv = semilla_caballos(p)
    if sv == "espera":
        return []
    rng = random.Random(f"caballos:{p.dia}:{l.id}:{p.j.semilla}")
    todos = lista(p, "caballos")
    nombres = {c["id"]: c.get("nombre", c["id"]) for c in todos}
    n = max(2, min(len(todos), AJ.entero("caballos_corredores")))
    out = []
    for k in range(max(1, AJ.entero("caballos_carreras_dia"))):
        idx = ((int(p.dia) % 100000) * 4096 + sum(ord(ch) for ch in str(l.id)) % 256 * 16 + k) % 2 ** 31
        lista_c = azar_comun.caballos_campo(azar_comun.Generador(sv[1], idx) if sv else rng, todos, n, AJ("caballos_margen"))
        for c in lista_c:
            c["nombre"] = nombres.get(c["id"], c["id"])
        carrera = {"n": k + 1, "hora": 16 * 60 + k * 45, "corredores": lista_c, "id": f"{p.dia}:{l.id}:{k}"}
        if sv:
            carrera["sv"] = [sv[0], idx]
        out.append(carrera)
    return out


def cuota_txt(c):
    v = c["cuota"]
    return (str(int(v)) if float(v).is_integer() else str(v).replace(".", ",")) + tr(" a 1")


def menu_caballos(p, l, g, intro=None):
    app = p.app
    hipodromo = bool(l.get("directo"))                           # en el hipódromo se ven en directo; en una casa de apuestas, por la radio
    pantallas = l.tipo == "casino"                               # y en el casino, en las pantallas de su sala de apuestas
    apuestas = [int(x) for x in (g.get("apuestas") or [20])]
    hechas = estado(p).setdefault("carreras_vistas", [])

    def abrir_carrera(c):
        def f():
            sel = {"caballo": 0, "tipo": "ganador", "apuesta": min(1, len(apuestas) - 1)}

            def apostar():
                cab = c["corredores"][sel["caballo"]]
                a = apuestas[sel["apuesta"]]
                if c.get("sv"):                                  # en un servidor que repite las carreras: se paga cuando la acepta
                    if p.j.dinero < a:
                        return p.pagar(a)
                    p.sis.contenido.caballo_apostar(c["sv"], cab["id"], sel["tipo"], a)
                elif not p.pagar(a):
                    return
                app.cerrar(mc)
                app.cerrar(m)
                if c["id"] not in hechas:
                    hechas.append(c["id"])
                    del hechas[:-30]
                from . import ocio_juegos as oj
                app.abrir(oj.CarreraCaballos(app, p, {"juego": "caballos", "carrera": c, "caballo": cab["id"], "tipo": sel["tipo"], "apuesta": a,
                                                      "directo": bool(hipodromo), "pantallas": pantallas, "lugar": l.id, "rival": {"tipo": "solo"}}))

            def ops2():
                def caballo_txt():
                    cab = c["corredores"][sel["caballo"]]
                    cuota = azar_comun.caballos_cuota(cab, sel["tipo"], AJ("caballos_colocado"))
                    return tr("Caballo: {n}, se paga {c}").format(n=cab["nombre"], c=cuota_txt({"cuota": cuota}))
                return [Opcion(caballo_txt, None,
                               ajuste=lambda d: sel.update(caballo=(sel["caballo"] + d) % len(c["corredores"])),
                               ayuda=tr("Con izquierda y derecha pasas por los caballos. La cuota dice cuánto te pagan por cada euro: cuanto más alta, menos favorito.")),
                        Opcion(lambda: tr("Apuesta a ganador") if sel["tipo"] == "ganador" else tr("Apuesta a colocado, entre los dos primeros"), None,
                               ajuste=lambda d: sel.update(tipo="colocado" if sel["tipo"] == "ganador" else "ganador"),
                               ayuda=tr("A ganador cobras si llega primero. A colocado cobras si llega primero o segundo, pero se paga menos.")),
                        Opcion(lambda: tr("Cantidad: {v}").format(v=euros(apuestas[sel["apuesta"]])), None,
                               ajuste=lambda d: sel.update(apuesta=(sel["apuesta"] + d) % len(apuestas)), ayuda=tr("Con izquierda y derecha.")),
                        Opcion(lambda: tr("Apostar {v} y {w}").format(v=euros(apuestas[sel["apuesta"]]), w=tr("verla en directo") if hipodromo else tr("verla en las pantallas") if pantallas else tr("oírla por la radio")), apostar,
                               ayuda=tr("La carrera sale enseguida. Si ganas, te pagan la apuesta por la cuota. Si dejas de oírla con Escape, te dicen al momento cómo ha acabado.")),
                        Opcion(tr("Volver"), lambda: app.cerrar(mc))]
            mc = Menu(app, tr("Carrera {n}, a las {h}").format(n=c["n"], h=_hora(c["hora"])), ops2)
            app.abrir(mc)
        return f

    def ops():
        o = []
        if semilla_caballos(p) == "espera":
            o.append(Opcion(tr("Las carreras de este servidor están llegando. Intro para volver a mirarlas"), lambda: m.refrescar(False),
                            ayuda=tr("En este servidor las carreras las sortea el servidor, para que nadie sepa quién gana antes de apostar.")))
        for c in carreras_del_dia(p, l):
            fav = max(c["corredores"], key=lambda x: x["prob"])
            vista = c["id"] in hechas
            o.append(Opcion(tr("Carrera {n}, a las {h}: {k} caballos. Favorito: {f}, {c}").format(n=c["n"], h=_hora(c["hora"]), k=len(c["corredores"]), f=fav["nombre"], c=cuota_txt(fav))
                            + (tr(". Ya corrida") if vista else ""), (lambda: (app.son("error"), p.decir(tr("Esa carrera ya se ha corrido. Elige otra."), True))) if vista else abrir_carrera(c),
                            ayuda=", ".join(f"{x['nombre']}, {cuota_txt(x)}" for x in c["corredores"])))
        from . import menus_estadio                              # el Atlético Bravo: apostar y, si juega fuera, la radio (1.8.1)
        o += menus_estadio.opciones_casa_apuestas(p, l, lambda: app.cerrar(m))
        o.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return o
    m = Menu(app, lambda: l.nombre + ". " + tr("Tienes {v}").format(v=euros(p.j.dinero)), ops,
             intro=((intro + " ") if intro else "") + tr("Las carreras de hoy. F1 dice los caballos de cada una con su cuota"))
    app.abrir(m)
    return m


def _hora(minutos):
    return f"{int(minutos) // 60:02d}:{int(minutos) % 60:02d}"


def simular_caballos(c, rng=random, pasos=PASOS_CABALLOS):
    """La carrera, paso a paso: lista de (orden de ids de cabeza a cola) en cada paso, y el orden de llegada."""
    return azar_comun.caballos_correr(c["corredores"], rng, pasos)


def cobrar_caballos(p, ctx, llegada):
    """Lo que te pagan por la apuesta, según cómo han llegado: (premio, puesto)."""
    return azar_comun.caballos_premio(ctx["carrera"]["corredores"], ctx["caballo"], ctx["tipo"], ctx["apuesta"], llegada, AJ("caballos_colocado"))


# ===================================================================== pruebas deportivas
def pruebas_en(p, l):
    return [x for x in lista(p, "pruebas_deportivas") if l.tipo in (x.get("tipos") or []) or l.id in (x.get("lugares") or [])]


def modo_txt(m):
    return {"correr": tr("carrera a pie"), "bici": tr("bici"), "nadar": tr("natación")}.get(m, tr(m))


def prueba_txt(p, pr):
    o = estado(p)
    metros = sum(int(t.get("metros", 0)) for t in pr.get("tramos", []))
    t = tr("{nombre}: {km} kilómetros, inscripción de {v}").format(nombre=pr["nombre"], km=str(round(metros / 1000.0, 1)).replace(".0", "").replace(".", ","),
                                                                    v=euros(pr.get("inscripcion", 0)))
    mejor = o["records"].get("prueba_" + pr["id"])
    if mejor:
        t += tr(". Tu mejor marca: {v}").format(v=tiempo_txt(mejor))
    return t


def record_circuito(p, pr):
    """(marca, de quién) del récord de la prueba: el tuyo si lo has batido, o el de los datos."""
    o = estado(p)["circuito"]
    if pr["id"] in o:
        return float(o[pr["id"]]), tr("ti")
    return float(pr.get("record", 0) or 0), pr.get("record_de", "")


def menu_pruebas(p, l, g, intro=None):
    app = p.app

    def inscribirse(pr):
        def f():
            if not p.pagar(int(pr.get("inscripcion", 0))):
                return
            app.cerrar(m)
            from . import ocio_juegos as oj
            app.abrir(oj.Prueba(app, p, {"juego": "pruebas", "prueba": pr, "lugar": l.id, "rival": {"tipo": "solo"}, "apuesta": 0}))
        return f

    def ops():
        o = []
        for pr in pruebas_en(p, l):
            marca, quien = record_circuito(p, pr)
            tramos = ", ".join(tr("{m} metros de {modo}").format(m=t.get("metros", 0), modo=modo_txt(t.get("modo"))) for t in pr.get("tramos", []))
            o.append(Opcion((lambda pr=pr: prueba_txt(p, pr)), inscribirse(pr),
                            ayuda=tramos + ". " + tr("Premios: {v}.").format(v=", ".join(euros(x) for x in pr.get("premios", []))) +
                            (" " + tr("El récord de la prueba es de {t}, de {q}.").format(t=tiempo_txt(marca), q=quien) if marca else "")))
        if g.get("desafio"):
            if p.en_servidor:
                o.append(Opcion(tr("Retar a otros jugadores: no se puede en un servidor"),
                                ayuda=tr("En un servidor en línea los retos de ocio entre jugadores no están.")))
            elif p.online_activo() and p.remotos and pruebas_en(p, l):
                pr0 = pruebas_en(p, l)[0]
                o.append(Opcion(tr("Retar a tus amigos conectados: {v}").format(v=pr0["nombre"]), lambda: retar_amigos(p, "pruebas", 50, pr0["id"], m),
                                ayuda=tr("Cada uno corre la suya, con 50 euros de apuesta, y quien haga mejor tiempo se lleva el bote.")))
        o.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return o
    m = Menu(app, lambda: l.nombre + ". " + tr("Tienes {v}").format(v=euros(p.j.dinero)), ops,
             intro=((intro + " ") if intro else "") + tr("Elige en qué prueba te inscribes. F1 dice los tramos, los premios y el récord"))
    app.abrir(m)
    return m


# ===================================================================== citas
def cita_con_juego(p, pers, act, lugar, al_acabar):
    """Una cita cuyo plan es un juego (los bolos): jugáis una partida y luego la cita sigue como siempre. Devuelve False
    si ese juego no está en los datos, y entonces la cita es la de siempre."""
    g = de(p, "juegos_ocio", act.get("ocio"))
    if g is None or g["id"] not in DE_PANTALLA:
        return False
    rival = rival_pareja(p, pers)

    def fin(resultado, puntos):
        al_acabar()
    ctx = {"juego": g["id"], "rival": rival, "apuesta": 0, "lugar": lugar.id if lugar is not None else None, "al_terminar": fin, "hoyos": 3}
    p.decir(tr("{n} y tú os ponéis los zapatos de la bolera.").format(n=pers["nombre"]) if g["id"] == "bolos" else tr("{n} y tú os preparáis.").format(n=pers["nombre"]))
    lanzar(p, ctx)
    return True



def opciones_caza(si_no):
    """Las opciones de la caza de aquí, para la sección El campo, la caza y la pesca (opciones_campo.py)."""
    return [si_no("caza_calidad", tr("Calidad de las piezas de caza y despiece"),
                  tr("Con sí, que es lo de serie, cada pieza que abates tiene de una a cinco estrellas según lo limpio del tiro: centrado y de cerca. "
                     "Cada estrella de más sube lo que pagan por ella, y en la sala de la caseta del coto puedes despiezar las piezas, que tarda según los kilos "
                     "y las hace valer más. Con no, todas las piezas valen lo mismo y no se despiezan."))]
