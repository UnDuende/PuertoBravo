"""Tus otros perros, que guardan tus sitios, y el olfato de tu perro para encontrar a personas (foro, mensaje 1327).

- Varios perros: el que va contigo es el de siempre (j.perro y lo suyo); los demás viven en j.mascotas_mas.perros, cada
  uno con su nombre, sexo, raza, adiestramiento, lealtad (la confianza en ti), salud, hambre y el sitio que guarda. Se
  adoptan en la protectora mientras no pases de los que deja la opción «Cuántos perros puedes tener», y en el móvil,
  «Tus animales», se cambian de sitio o te llevas uno contigo: el que iba contigo se queda en su lugar.
- Guardar: un perro guarda una casa, un negocio, la sede de tu banda o un barrio tuyo. Tu perro también guarda la casa
  donde lo dejas. Si alguien intenta entrar (los robos en casa de capo.py, la banda que va a por un negocio de locales.py
  o de la extorsión de honrado.py), ladra; según su raza, su fuerza y su adiestramiento lo espanta, le muerde y le hiere
  o, si es un guardián fuerte y bien adiestrado, acaba con él. En un asalto a tu sede o a tu barrio suma a la defensa y
  avisa. Te llega al móvil. Un perro enfermo, herido o con hambre no guarda; si sale herido, al veterinario de la
  protectora. Con la opción «Tus perros guardan tus sitios» se elige cómo de fieros son, o nada.
- Rastrear: en el menú de tu perro, «Rastrear a una persona por el olfato» busca a los tuyos heridos o que se han quedado
  atrás, a quien buscas en una misión (también de policía), al testigo y a la persona a la que sigues en un caso de
  detective (también de desaparecidos) y a la mascota perdida de El Muelle. Llega más lejos cuanto mejor olfato tiene su
  raza y más adiestrado está.

En un servidor en línea los perros no guardan: los robos y los asaltos de allí los arbitra el servidor. Números y frases
en mascotas_aj.py (evolucion.json, sección mascotas_mas); el olfato de cada raza, en razas_perro.
"""
import math
import random

from . import mascotas_hogar as H
from . import perros
from .i18n import tr
from .mascotas_aj import AJ

GRADOS = ("normal", "fiero", "ladra", "no")
RASTREO = ("normal", "fino", "no")
# Lo que el olfato sabe buscar entre lo que hay en el mapa: identificadores del código, no contenido.
RASTREO_OBJETOS = ("mascota",)                 # la mascota perdida de El Muelle (mascotas.py)
RASTREO_QUE = ("testigo", "seguido")           # el testigo y la persona a la que sigues de detective (grabaciones.py)
PREFIJO_SEDE = "sede_banda_"                   # el lugar de una sede de tu banda (sedes_banda.PREFIJO)


def modo(p):
    v = H._cfg(p, "perros_guardan", "normal")
    return v if v in GRADOS else "normal"


def activo(p):
    return H.activo(p) and modo(p) != "no" and not p.en_servidor


def max_perros(p):
    try:
        return max(1, int(H._cfg(p, "perros_max", 3)))
    except (TypeError, ValueError):
        return 3


def lista(p):
    st = p.j.mascotas_mas
    if not isinstance(st.perros, list):
        st.perros = []
    return st.perros


def total(p):
    return (1 if p.j.perro else 0) + len(lista(p))


def cabe_otro(p):
    return H.activo(p) and total(p) < max_perros(p)


def raza_de(f):
    return next((r for r in perros.RAZAS if r["id"] == f.get("raza")), perros.RAZAS[0])


def nuevo(nombre, raza, sexo, puesto=None):
    return {"nombre": nombre, "raza": raza, "sexo": sexo if sexo in ("h", "m") else "h", "hambre": 0.0, "confianza": AJ("guardian_confianza"),
            "adiestra": 0.0, "enfermo": False, "vacuna": -1, "salud": 100.0, "puesto": dict(puesto or {})}


# ====================================================================== los sitios que se guardan
def puestos(p):
    """Todo lo que puede guardar un perro: [(puesto, nombre)]."""
    j = p.j
    hay = []
    for lid in j.propiedades:
        l = p.lug(lid)
        if l is not None and not p.alquilada(lid) and not lid.startswith(PREFIJO_SEDE):
            hay.append(({"tipo": "lugar", "id": lid}, p.nombre_lugar(l)))
    for x in (p.sis.sedes.lista() if p.sis.sedes.activo() else []):
        hay.append(({"tipo": "sede", "id": str(x.get("uid"))}, tr("la sede de tu banda en {b}").format(b=p.sis.sedes.nombre_barrio(x))))
    for bid in j.territorios:
        hay.append(({"tipo": "barrio", "id": bid}, _barrio_txt(p, bid)))
    if j.mundo_vida.granja:
        hay.append(({"tipo": "granja", "id": "granja"}, tr("el ganado de tu granja")))      # el perro pastor (ganaderia.py)
    return hay


def _barrio_txt(p, bid):
    for m in (getattr(p, "mapas", None) or {}).values():
        b = next((b for b in getattr(m, "barrios", []) if b.get("id") == bid), None)
        if b is not None:
            return tr("el barrio {b}").format(b=b.get("nombre", bid))
    return tr("el barrio {b}").format(b=bid)


def puesto_valido(p, pu):
    t, ident = (pu or {}).get("tipo"), (pu or {}).get("id")
    if t == "lugar":
        return ident in p.j.propiedades and p.lug(ident) is not None and not p.alquilada(ident)
    if t == "sede":
        return any(str(x.get("uid")) == ident for x in p.sis.sedes.lista())
    if t == "barrio":
        return ident in p.j.territorios
    if t == "granja":
        return bool(p.j.mundo_vida.granja)
    return False


def puesto_txt(p, pu):
    t, ident = (pu or {}).get("tipo"), (pu or {}).get("id")
    if t == "lugar" and p.lug(ident) is not None:
        return p.nombre_lugar(p.lug(ident))
    if t == "sede":
        x = next((x for x in p.sis.sedes.lista() if str(x.get("uid")) == ident), None)
        return tr("la sede de tu banda en {b}").format(b=p.sis.sedes.nombre_barrio(x)) if x else tr("la sede de tu banda")
    if t == "barrio":
        return _barrio_txt(p, ident)
    if t == "granja":
        return tr("el ganado de tu granja")
    return tr("la protectora, a la espera de que le digas qué guardar")


def ficha_compa(p):
    """Tu perro, el que va contigo, como ficha de perro (para guardar la casa donde lo dejas o para cambiarlo por otro)."""
    j, st = p.j, p.j.mascotas_mas
    return {"nombre": j.perro, "raza": j.perro_raza or perros.RAZAS[0]["id"], "sexo": st.perro_sexo or "h", "hambre": float(j.perro_hambre),
            "confianza": float(j.perro_confianza), "adiestra": float(perros.nivel(p)), "enfermo": bool(st.enfermo), "vacuna": st.vacuna, "salud": 100.0,
            "puesto": {}, "_compa": True}


def guardianes(p, tipo, ident):
    """Los perros que guardan ese sitio: los de la lista y, en la casa donde lo dejaste, el tuyo."""
    ident = str(ident)
    hay = [f for f in lista(p) if (f.get("puesto") or {}).get("tipo") == tipo and str((f.get("puesto") or {}).get("id")) == ident]
    c = H.casa_perro(p)
    if tipo == "lugar" and c is not None and c.id == ident:
        hay.append(ficha_compa(p))
    return hay


def puede_guardar(f):
    return not f.get("enfermo") and float(f.get("hambre", 0)) < AJ("hambre_max") and float(f.get("salud", 100)) >= AJ("salud_guarda")


def _sexo(f):
    return f.get("sexo", "h")


def _avisar(p, sonido, texto):
    p.sis.movil.notificar(texto)
    p.sis.avisos.sonar_y_decir(sonido, texto)


def repele(p, tipo, ident, quien=""):
    """Alguien intenta entrar en un sitio tuyo. Si lo guarda un perro, ladra y quizá lo impide. Devuelve True si lo impide."""
    if not activo(p):
        return False
    fichas = [f for f in guardianes(p, tipo, ident) if puede_guardar(f)]
    if not fichas:
        return False
    sitio = puesto_txt(p, {"tipo": tipo, "id": str(ident)})
    mejor = max(fichas, key=lambda f: perros.car(raza_de(f), "proteccion") + perros.car(raza_de(f), "fuerza"))
    r, m = raza_de(mejor), modo(p)
    prob = (AJ("guarda_base") + perros.car(r, "proteccion") * AJ("guarda_por_proteccion") + float(mejor.get("adiestra", 0)) * AJ("guarda_por_adiestra")
            + (len(fichas) - 1) * AJ("guarda_por_perro")) * {"fiero": AJ("guarda_fiero"), "ladra": AJ("guarda_ladra")}.get(m, 1.0)
    nombre = H.nombres_y([f["nombre"] for f in fichas])
    sexo = _sexo(mejor) if len(fichas) == 1 else "h"
    if random.random() * 100 >= min(AJ("guarda_max"), prob):
        _avisar(p, "ladrido", H.frase("frases_guarda_falla", sexo, animal=nombre, sitio=sitio))
        return False
    fuerza, nivel = perros.car(r, "fuerza"), float(mejor.get("adiestra", 0))
    clave = "frases_guarda_ladra"
    if m != "ladra" and fuerza >= AJ("muerde_fuerza"):
        mata = AJ("mata_fiero_pct") if m == "fiero" else AJ("mata_pct")
        if perros.es_guardian(r) and nivel >= perros.AJ("nivel_atacar") and fuerza >= AJ("mata_fuerza") and random.random() * 100 < mata:
            clave = "frases_guarda_mata"
        elif random.random() * 100 < AJ("hiere_pct"):
            clave = "frases_guarda_muerde"
    p.j.stats["perro_guarda"] = p.j.stats.get("perro_guarda", 0) + 1
    texto = H.frase(clave, sexo, animal=nombre, sitio=sitio)
    if clave != "frases_guarda_ladra" and not mejor.get("_compa"):
        texto += " " + _herida(p, mejor, sitio)
    _avisar(p, "mordisco" if clave != "frases_guarda_ladra" else "ladrido", texto.strip())
    return True


def _herida(p, f, sitio):
    """Lo que se lleva el perro de la pelea. Devuelve la frase, si la hay."""
    a, b = sorted((AJ.entero("herida_min"), AJ.entero("herida_max")))
    f["salud"] = max(0.0, float(f.get("salud", 100)) - random.randint(a, b))
    if f["salud"] <= 0:
        if f in lista(p):
            lista(p).remove(f)
        return H.frase("frases_guarda_muere", _sexo(f), animal=f["nombre"], sitio=sitio)
    if f["salud"] < AJ("salud_guarda"):
        return H.frase("frases_guarda_herido", _sexo(f), animal=f["nombre"])
    return ""


def defensa(p, tipo, ident, por):
    """Lo que suman a la defensa de una sede o de un barrio los perros que lo guardan (por: puntos por cada punto de protección)."""
    if not activo(p):
        return 0.0
    f = {"fiero": AJ("guarda_fiero"), "ladra": AJ("guarda_ladra")}.get(modo(p), 1.0)
    return sum(perros.car(raza_de(x), "proteccion") * por * f for x in guardianes(p, tipo, ident) if puede_guardar(x))


def aviso(p, tipo, ident):
    """El ladrido que avisa de un asalto a un sitio que guarda un perro. Devuelve la frase, o vacío."""
    fichas = [f for f in guardianes(p, tipo, ident) if puede_guardar(f)] if activo(p) else []
    if not fichas:
        return ""
    p.son("ladrido", cat="interfaz", vol=0.8)
    return H.frase("frases_barrio_aviso", _sexo(fichas[0]) if len(fichas) == 1 else "h", animal=H.nombres_y([f["nombre"] for f in fichas]),
                   sitio=puesto_txt(p, {"tipo": tipo, "id": str(ident)}))


# ====================================================================== cambiar de perro y de sitio
def adoptar(p, nombre, raza, sexo):
    """Un perro más, que guarda tu casa (la de aquí o la primera) hasta que le digas otra cosa."""
    casa = H.preferida(p)
    lista(p).append(nuevo(nombre, raza, sexo, {"tipo": "lugar", "id": casa.id} if casa else None))
    return casa


def a_guardar(p, f, puesto):
    f["puesto"] = dict(puesto)
    return H.frase("frases_guarda", _sexo(f), animal=f["nombre"], sitio=puesto_txt(p, puesto))


def compa_a_guardar(p, puesto):
    """Tu perro deja de ir contigo y se queda guardando ese sitio. En una casa tuya, es dejarlo en casa."""
    j, st = p.j, p.j.mascotas_mas
    l = p.lug(puesto.get("id")) if puesto.get("tipo") == "lugar" else None
    if l is not None and H.es_vivienda(p, l.id):
        p.mandar_perro_a_casa(l, aqui=False)
        return ""
    f = ficha_compa(p)
    f.pop("_compa", None)
    d = p.perro()
    if d is not None and d in p.personas:
        p.personas.remove(d)
        if p.objetivo is d:
            p.objetivo = None
    lista(p).append(f)
    texto = a_guardar(p, f, puesto)
    _soltar_compa(p)
    return texto


def _soltar_compa(p):
    j, st = p.j, p.j.mascotas_mas
    j.perro, j.perro_en_casa = "", False
    j.perro_hambre, j.perro_confianza = 0.0, 100.0
    j.perro_raza, j.perro_adiestra = "", {}
    st.perro_casa, st.perro_sexo, st.espera, st.vigila, st.enfermo, st.vacuna = "", "", None, False, False, -1


def _cargar_compa(p, f):
    j, st = p.j, p.j.mascotas_mas
    j.perro, j.perro_raza = f["nombre"], f.get("raza", "")
    j.perro_adiestra = {"nivel": float(f.get("adiestra", 0))}
    j.perro_hambre, j.perro_confianza = float(f.get("hambre", 0)), float(f.get("confianza", 60))
    st.enfermo, st.vacuna, st.perro_sexo = bool(f.get("enfermo")), f.get("vacuna", -1), f.get("sexo", "h")
    st.perro_casa, st.espera, st.vigila = "", None, False
    j.perro_en_casa = False


def llevar_contigo(p, f):
    """Ese perro se viene contigo; el que iba contigo (si lo hay) se queda en su sitio. Devuelve la frase."""
    j = p.j
    if p.mundo.tipo == "mar":
        return tr("En mitad del mar, {n} no puede llegar hasta ti.").format(n=f["nombre"])
    puesto = dict(f.get("puesto") or {})
    lista(p).remove(f)
    texto = ""
    if j.perro:
        compa = ficha_compa(p)
        compa.pop("_compa", None)
        casa = H.casa_perro(p)
        compa["puesto"] = {"tipo": "lugar", "id": casa.id} if casa is not None else puesto
        d = p.perro()
        if d is not None and d in p.personas:
            p.personas.remove(d)
        lista(p).append(compa)
        texto = H.frase("frases_guarda", _sexo(compa), animal=compa["nombre"], sitio=puesto_txt(p, compa["puesto"])) + " "
    _cargar_compa(p, f)
    d = p.crear_perro()
    p.son("ladrido", xy=(d.x, d.y), ref=4, maxd=40)
    return texto + tr("{n} llega corriendo y se pone a tu lado.").format(n=f["nombre"])


def dejar(p, f):
    if f in lista(p):
        lista(p).remove(f)
    return tr("Dejas a {n} en la protectora. Aquí l{o} cuidarán bien.").replace("{o}", "a" if _sexo(f) == "m" else "o").format(n=f["nombre"])


def dar_de_comer(p, f):
    j = p.j
    if j.objetos.get("pienso", 0) <= 0:
        p.app.son("error")
        return tr("No te queda pienso. Lo venden en la protectora de animales y en las tiendas.")
    if float(f.get("hambre", 0)) < 15:
        return tr("{n} huele el pienso y no lo quiere: no tiene hambre.").format(n=f["nombre"])
    j.objetos["pienso"] -= 1
    f["hambre"] = max(0.0, float(f.get("hambre", 0)) - 60.0)
    f["confianza"] = min(100.0, float(f.get("confianza", 60)) + 10.0)
    p.son("perro_olfatea", cat="interfaz")
    return tr("{n} se come la ración con ganas. Te quedan {k} raciones de pienso.").format(n=f["nombre"], k=j.objetos["pienso"])


def cerca(p, f):
    """¿Estás en el sitio que guarda (para darle de comer en persona)?"""
    pu = f.get("puesto") or {}
    x, y = p.pos()
    if pu.get("tipo") == "barrio":
        return p.mundo.tipo == "ciudad" and p.mundo.barrio(x, y)["id"] == pu.get("id")
    lid = pu.get("id") if pu.get("tipo") == "lugar" else PREFIJO_SEDE + str(pu.get("id")) if pu.get("tipo") == "sede" else None
    l = p.lug(lid) if lid else None
    return l is not None and l.mapa == p.mundo.id and math.hypot(l.x - x, l.y - y) <= 40


def estado_txt(p, f):
    h = float(f.get("hambre", 0))
    hambre = tr("con el hambre saciada") if h < 35 else tr("con algo de hambre") if h < 70 else tr("con mucha hambre")
    salud = (tr("enferma") if _sexo(f) == "m" else tr("enfermo")) if f.get("enfermo") else tr("salud {s} de 100").format(s=int(float(f.get("salud", 100))))
    return tr("{n}, {sexo}, {raza}. Guarda {sitio}. {salud}, {hambre}; adiestramiento {a} de 100 y lealtad {c} de 100.").format(
        n=f["nombre"], sexo=H.sexo_txt(_sexo(f)), raza=raza_de(f).get("nombre", ""), sitio=puesto_txt(p, f.get("puesto")), salud=salud, hambre=hambre,
        a=int(float(f.get("adiestra", 0))), c=int(float(f.get("confianza", 0))))


def necesitan_veterinario(p):
    return [f for f in lista(p) if f.get("enfermo") or float(f.get("salud", 100)) < 100]


def curar(p):
    for f in necesitan_veterinario(p):
        f["enfermo"], f["salud"], f["vacuna"] = False, 100.0, p.dia + AJ.entero("vacuna_dias")


# ====================================================================== cada día y al cambiar tus propiedades
def al_dia(p, cuida_vecino):
    """Cada medianoche: hambre y enfermedad de los perros que guardan; el vecino, si lo hay, les da de comer."""
    for f in lista(p):
        if cuida_vecino:
            f["hambre"] = 0.0
        else:
            antes = float(f.get("hambre", 0))
            f["hambre"] = min(100.0, antes + AJ("guardian_hambre_dia"))
            if f["hambre"] >= 100:
                f["confianza"] = max(0.0, float(f.get("confianza", 60)) - 10)
            if antes < AJ("hambre_max") <= f["hambre"]:
                p.decir(H.frase("frases_guardian_hambre", _sexo(f), animal=f["nombre"], sitio=puesto_txt(p, f.get("puesto"))))
        if not f.get("enfermo"):
            prob = AJ("enferma_vacunado_pct") if int(f.get("vacuna", -1)) >= p.dia else AJ("enferma_pct")
            if random.random() * 100 < prob:
                f["enfermo"] = True
                if cuida_vecino:
                    p.decir(H.frase("frases_vecino_enfermo", _sexo(f), vecino=p.j.mascotas_mas.vecino.get("nombre", ""), animal=f["nombre"]))


def revisar(p):
    """Un perro cuyo sitio ya no es tuyo (vendido, alquilado, perdido) se va a una casa tuya, o a la protectora. Devuelve las frases."""
    textos = []
    for f in lista(p):
        pu = f.get("puesto") or {}
        if not pu or puesto_valido(p, pu):
            continue
        antes = puesto_txt(p, pu)
        casa = H.preferida(p)
        if casa is not None:
            f["puesto"] = {"tipo": "lugar", "id": casa.id}
            textos.append(H.frase("frases_traslado_solo", _sexo(f), animal=f["nombre"], antes=antes, casa=p.nombre_lugar(casa)))
        else:
            f["puesto"] = {}
            textos.append(H.frase("frases_sin_sitio", _sexo(f), animal=f["nombre"], antes=antes))
    return textos


def al_dejar_lugar(p, l, otra):
    """El lugar `l` deja de ser tuyo (venta_casa.vender): los perros que lo guardaban se van a `otra`."""
    if otra is None:
        return []
    return [a_guardar(p, f, {"tipo": "lugar", "id": otra.id}) for f in guardianes(p, "lugar", l.id) if not f.get("_compa")]


# ====================================================================== el olfato
def rastreo_modo(p):
    v = H._cfg(p, "perro_rastreo", "normal")
    return v if v in RASTREO else "normal"


def rastreo_radio(p):
    r = perros.raza(p)
    return AJ("rastreo_metros") * perros.car(r, "olfato") / 5.0 * (1 + perros.nivel(p) / 100.0) * (AJ("rastreo_fino") if rastreo_modo(p) == "fino" else 1.0)


def candidatos(p):
    """A quién puede encontrar tu perro por el olfato desde aquí: [(distancia, quién, x, y)], de más cerca a más lejos."""
    x, y = p.pos()
    radio = rastreo_radio(p)
    hay = []
    for e in p.personas:
        if e.muerto or e.tipo == "perro":
            continue
        d = e.dist(x, y)
        if e.tipo == "aliado":
            if p.sis.heridos.noqueado(e) or e.salud < AJ("rastreo_herido_salud"):
                hay.append((d, tr("{n}, de los tuyos: necesita ayuda").format(n=e.nombre), e.x, e.y))
            elif d > AJ("rastreo_perdido_metros"):
                hay.append((d, tr("{n}, de los tuyos, que se ha quedado atrás").format(n=e.nombre), e.x, e.y))
        elif e.tipo == "enemigo" and getattr(p, "mision", None):
            hay.append((d, tr("{n}, a quien buscas").format(n=e.nombre), e.x, e.y))
    for o in p.objetos:
        if o.tipo in RASTREO_OBJETOS or (isinstance(o.tag, dict) and o.tag.get("que") in RASTREO_QUE):
            hay.append((o.dist(x, y), o.nombre, o.x, o.y))
    return sorted([c for c in hay if c[0] <= radio], key=lambda c: c[0])


def rastreo_motivo(p):
    j = p.j
    if not H.activo(p) or rastreo_modo(p) == "no":
        return tr("Rastrear personas está desactivado. Se activa en Opciones, Vida: Tu perro rastrea a personas.")
    if p.perro() is None:
        return tr("{perro} no está a tu lado.").format(perro=j.perro) if j.perro else tr("No tienes perro.")
    if p.perro_asustado():
        return tr("{perro} te tiene miedo: primero haced las paces, con caricias o comida.").format(perro=j.perro)
    if j.mascotas_mas.enfermo:
        return tr("{perro} está enfermo y no tiene fuerzas para buscar. Llévalo al veterinario de la protectora.").format(perro=j.perro)
    if j.perro_hambre >= 100:
        return tr("{perro} no tiene fuerzas para buscar. Dale de comer, con Mayúsculas Y.").format(perro=j.perro)
    if j.veh is not None:
        return tr("Desde el vehículo, no: bájate primero.")
    return ""


def rastrear(p, c):
    """Sigue el rastro de `c` (de candidatos()): te lo marca en el GPS."""
    d = p.perro()
    dist, quien, x, y = c
    p.son("perro_olfatea", xy=(d.x, d.y), ref=4, maxd=40)
    p.son("ladrido", xy=(d.x, d.y), ref=4, maxd=40, tono=1.2)
    p.fijar_gps(x, y, quien, radio=3)
    p.decir(perros.huecos(p, AJ.frase("frases_rastreo"), quien=quien, donde=p.situar(x, y, quien)), True)
