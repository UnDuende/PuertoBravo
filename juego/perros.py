"""Tu perro: razas, adiestramiento y la orden de atacar a quien te agrede (1.8.4, foro).

- Cada perro es de una raza, con sus características de 1 a 10: fuerza (lo que muerde), velocidad (lo que corre),
  inteligencia (lo que aprende en cada sesión), lealtad (lo poco que necesita fiarse de ti para obedecer en una pelea) y
  protección (de cuánto vale como guardián). En la protectora cada perro que se da en adopción dice su raza y cómo es;
  el que ya tenías, de una partida de antes, es mestizo.
- El adiestramiento, de 0 a 100: en el menú de tu perro (Mayúsculas Y), Adiestrar, una sesión de una hora, unas pocas
  al día; en la protectora, una clase con el adiestrador, que se paga y enseña más. Cada orden pide su nivel.
- La orden «Ataca a quien me está agrediendo», en el mismo menú: se lanza contra quien te ataca, le muerde y le
  entorpece. A alguien de la calle solo lo derriba y lo espanta; a los enemigos los puede abatir. Nunca va contra la
  policía. Con «Quieto, ven aquí» vuelve a tu lado.
- Opciones, Vida: «Tu perro te defiende» (solo los guardianes, todos los perros o ninguno) y «Adiestrar a tu perro»
  (normal, deprisa, despacio o sin adiestrar: ya sabe todas las órdenes). Igual para protagonistas hombres y mujeres.

Los números, las frases y las razas están en data/datos/vida_protagonista.json (secciones perro_adiestrado y
razas_perro), que un mod puede cambiar; lo de aquí es solo la copia de serie por si faltan.
"""
import random

from .ajustes import Ajustes
from .i18n import tr

AJ = Ajustes("perro_adiestrado", {
    "nivel_atacar": 30,          # adiestramiento que pide la orden de atacar
    "sesion_puntos": 6,          # lo que enseña una sesión tuya con un perro de inteligencia 5
    "sesion_horas": 1,           # horas que pasan con cada sesión
    "sesiones_dia": 2,           # sesiones tuyas al día, como mucho
    "sesion_confianza": 4,       # confianza que gana tu perro con cada sesión
    "clase_precio": 40,          # lo que cuesta una clase con el adiestrador de la protectora
    "clase_factor": 2.5,         # veces lo que enseña una clase frente a una sesión tuya
    "factor_rapido": 2, "factor_lento": 0.5,
    "proteccion_guardian": 7,    # protección desde la que una raza es guardiana
    "confianza_atacar": 60,      # confianza que hace falta para que se lance, con lealtad 5
    "lealtad_rebaja": 4,         # confianza de menos que pide por cada punto de lealtad por encima de 5 (y de más por debajo)
    "radio": 25,                 # metros alrededor de ti en los que busca a quien te agrede
    "mordisco_dano": 9,          # lo que hace un mordisco con fuerza 5; se multiplica por la fuerza entre cinco
    "mordisco_cada": 1.3,        # segundos entre mordiscos
    "aturde": 1.2,               # segundos que pierde quien recibe el mordisco antes de volver a atacarte
    "carrera": 7,                # metros por segundo que corre al atacar, con velocidad 5
    "persigue_segundos": 25,     # segundos que insiste antes de volver a tu lado
    "derribar_salud": 15,        # a alguien de la calle lo deja con esta salud, como poco: lo derriba, no lo mata
    "hambre_max": 85,            # con más hambre que esto, no tiene fuerzas para pelear
}, {
    "frases_ataca": [tr("{perro} sale disparad{o} hacia {n}, gruñendo."), tr("{perro} se lanza a por {n} con un gruñido sordo.")],
    "frases_muerde": [tr("{perro} muerde a {n}."), tr("{perro} hace presa en {n}, que grita y se revuelve.")],
    "frases_derriba": [tr("{perro} tira al suelo a {n}, que sale corriendo en cuanto l{o} suelta.")],
    "frases_abatido": [tr("{n} ya no se levanta. {perro} vuelve a tu lado, jadeando.")],
    "frases_vuelve": [tr("{perro} vuelve a tu lado."), tr("{perro} deja la presa y vuelve contigo.")],
    "frases_quieto": [tr("¡Quiet{o}! {perro} se para y vuelve a tu lado.")],
    "frases_sesion": [tr("Repasáis las órdenes con paciencia y premios. {perro} pone todo de su parte."),
                      tr("Un rato de sentarse, quedarse quiet{o} y venir a la llamada. {perro} aprende deprisa cuando le premias.")],
    "frases_clase": [tr("El adiestrador trabaja contigo y con {perro}: obediencia, calma y, si es guardián, la defensa."),
                     tr("Una hora en la pista de la protectora. El adiestrador te enseña a darle las órdenes con la voz justa.")],
    "frases_aprende": [tr("{perro} ya sabe atacar a quien te agrede cuando se lo ordenes: está en su menú, con Mayúsculas Y.")],
})

# Las razas: {"id", "nombre", "desc", "fuerza", "velocidad", "inteligencia", "lealtad", "proteccion", "olfato" (de 1 a 10; el olfato,
# lo lejos que rastrea a una persona, perros_guardia.py),
# "peso" (lo que sale en la protectora; 0, nunca), "genero" no: el sexo lo dice el perro}. La primera es la de serie.
RAZAS_SERIE = [
    {"id": "mestizo", "nombre": tr("mestizo"), "desc": tr("Un poco de todo y muy buen carácter. Listo y fiel, aunque no es perro de pelea."),
     "fuerza": 5, "velocidad": 6, "inteligencia": 6, "lealtad": 7, "proteccion": 5, "olfato": 6, "peso": 4},
    {"id": "pastor_aleman", "nombre": tr("pastor alemán"), "desc": tr("El perro de trabajo por excelencia: aprende rápido, obedece y protege."),
     "fuerza": 7, "velocidad": 7, "inteligencia": 9, "lealtad": 9, "proteccion": 9, "olfato": 9, "peso": 3},
    {"id": "rottweiler", "nombre": tr("rottweiler"), "desc": tr("Fuerte y tranquilo; con los suyos, un guardián que no retrocede."),
     "fuerza": 9, "velocidad": 5, "inteligencia": 7, "lealtad": 8, "proteccion": 9, "olfato": 6, "peso": 2},
    {"id": "doberman", "nombre": tr("dóberman"), "desc": tr("Rápido, atento y muy leal. Un guardián elegante."),
     "fuerza": 7, "velocidad": 9, "inteligencia": 8, "lealtad": 8, "proteccion": 8, "olfato": 7, "peso": 2},
    {"id": "pitbull", "nombre": tr("pitbull"), "desc": tr("Muy fuerte y cariñoso con los suyos; si lo adiestras, defiende con todo."),
     "fuerza": 9, "velocidad": 7, "inteligencia": 6, "lealtad": 8, "proteccion": 7, "olfato": 5, "peso": 2},
    {"id": "mastin", "nombre": tr("mastín español"), "desc": tr("Enorme y sereno, guardián de fincas de toda la vida. Lento, pero impone."),
     "fuerza": 10, "velocidad": 3, "inteligencia": 5, "lealtad": 8, "proteccion": 9, "olfato": 5, "peso": 1},
    {"id": "labrador", "nombre": tr("labrador"), "desc": tr("Bueno con todo el mundo y con un olfato estupendo. De guardián, poco."),
     "fuerza": 6, "velocidad": 6, "inteligencia": 8, "lealtad": 9, "proteccion": 3, "olfato": 9, "peso": 3},
    {"id": "golden", "nombre": tr("golden retriever"), "desc": tr("Dulce y obediente; aprende lo que le enseñes, menos a pelear."),
     "fuerza": 5, "velocidad": 6, "inteligencia": 8, "lealtad": 9, "proteccion": 2, "olfato": 8, "peso": 2},
    {"id": "border_collie", "nombre": tr("border collie"), "desc": tr("El más listo de todos: aprende las órdenes enseguida."),
     "fuerza": 4, "velocidad": 8, "inteligencia": 10, "lealtad": 8, "proteccion": 4, "olfato": 7, "peso": 2},
    {"id": "galgo", "nombre": tr("galgo"), "desc": tr("Corre como nadie y es muy tranquilo en casa. Tímido con los extraños."),
     "fuerza": 4, "velocidad": 10, "inteligencia": 5, "lealtad": 6, "proteccion": 2, "olfato": 5, "peso": 2},
    {"id": "podenco", "nombre": tr("podenco"), "desc": tr("Cazador incansable, de olfato fino y muy independiente."),
     "fuerza": 5, "velocidad": 8, "inteligencia": 6, "lealtad": 5, "proteccion": 3, "olfato": 9, "peso": 2},
    {"id": "beagle", "nombre": tr("beagle"), "desc": tr("Alegre y curioso; su nariz lo encuentra todo, aunque a veces no escucha."),
     "fuerza": 3, "velocidad": 6, "inteligencia": 6, "lealtad": 6, "proteccion": 2, "olfato": 10, "peso": 2},
    {"id": "bulldog_frances", "nombre": tr("bulldog francés"), "desc": tr("Pequeño, cariñoso y cabezota. Avisa de todo, pero no muerde."),
     "fuerza": 3, "velocidad": 3, "inteligencia": 5, "lealtad": 8, "proteccion": 3, "olfato": 4, "peso": 2},
    {"id": "chihuahua", "nombre": tr("chihuahua"), "desc": tr("Diminuto y valiente: ladra a quien haga falta, aunque poco más."),
     "fuerza": 1, "velocidad": 5, "inteligencia": 6, "lealtad": 8, "proteccion": 4, "olfato": 5, "peso": 1},
]
RAZAS = [dict(r) for r in RAZAS_SERIE]
CARACTERISTICAS = ("fuerza", "velocidad", "inteligencia", "lealtad", "proteccion", "olfato")


def _n(v, serie=5.0):
    try:
        return max(1.0, min(10.0, float(v)))
    except (TypeError, ValueError):
        return serie


def configurar(datos):
    AJ.configurar(datos)
    v = datos.get("razas_perro")
    lista = [dict(r) for r in v if isinstance(r, dict) and r.get("id") and r.get("nombre")] if isinstance(v, list) else []
    RAZAS[:] = lista or [dict(r) for r in RAZAS_SERIE]


# ====================================================================== la raza y el adiestramiento
def raza(p):
    """La raza de tu perro. Uno de una partida de antes, o de una raza que un mod ha quitado, es de la primera (mestizo)."""
    rid = getattr(p.j, "perro_raza", "") or ""
    return next((r for r in RAZAS if r["id"] == rid), RAZAS[0])


def car(r, k):
    return _n(r.get(k))


def es_guardian(r):
    return car(r, "proteccion") >= AJ("proteccion_guardian")


def raza_txt(r):
    """«pastor alemán: fuerza 7, velocidad 7...», y si es guardián."""
    nombres = {"fuerza": tr("fuerza"), "velocidad": tr("velocidad"), "inteligencia": tr("inteligencia"), "lealtad": tr("lealtad"), "proteccion": tr("protección"),
               "olfato": tr("olfato")}
    cars = ", ".join(tr("{k} {v}").format(k=nombres[k], v=int(car(r, k))) for k in CARACTERISTICAS)
    return tr("{raza}, {guardian}. {cars}, de diez.").format(raza=r.get("nombre", ""), guardian=tr("guardián") if es_guardian(r) else tr("de compañía"), cars=cars)


def _adiestra(p):
    j = p.j
    if not isinstance(getattr(j, "perro_adiestra", None), dict):
        j.perro_adiestra = {}
    return j.perro_adiestra


def nivel(p):
    if p.cfg["perro_adiestramiento"] == "sin":
        return 100.0
    return float(_adiestra(p).get("nivel", 0.0))


def nivel_txt(p):
    n = nivel(p)
    return (tr("sin adiestrar") if n < 10 else tr("con lo básico") if n < AJ("nivel_atacar") else tr("bien adiestrado") if n < 70
            else tr("muy bien adiestrado") if n < 100 else tr("adiestrado del todo"))


def _factor(p):
    return {"rapido": AJ("factor_rapido"), "lento": AJ("factor_lento")}.get(p.cfg["perro_adiestramiento"], 1.0)


def defensa_activa(p):
    return p.cfg["perro_defensa"] != "no"


def huecos(p, texto, **kw):
    """{perro} su nombre, {o} su terminación (o si es macho, a si es hembra) y lo demás que se pase."""
    from .genero import resolver
    texto = resolver(texto)
    kw.setdefault("perro", p.j.perro)
    kw.setdefault("o", "a" if getattr(getattr(p.j, "mascotas_mas", None), "perro_sexo", "") == "m" else "o")
    for k, v in kw.items():
        texto = texto.replace("{" + k + "}", str(v))
    return texto


def frase(p, clave, **kw):
    return huecos(p, AJ.frase(clave), **kw)


def aprender(p, puntos):
    """Suma adiestramiento. Devuelve la frase de lo aprendido, si con esto sabe una orden nueva."""
    a = _adiestra(p)
    antes = float(a.get("nivel", 0.0))
    a["nivel"] = min(100.0, antes + puntos)
    if antes < AJ("nivel_atacar") <= a["nivel"] and defensa_activa(p) and puede_por_raza(p):
        return frase(p, "frases_aprende")
    return ""


def sesion_motivo(p):
    """Por qué no se puede adiestrar ahora, o cadena vacía."""
    j = p.j
    if not j.perro:
        return tr("No tienes perro.")
    if p.cfg["perro_adiestramiento"] == "sin":
        return tr("Con la opción de no adiestrar, {perro} ya sabe todas las órdenes.").format(perro=j.perro)
    if p.perro() is None:
        return tr("{perro} no está a tu lado.").format(perro=j.perro)
    if p.perro_asustado():
        return tr("{perro} te tiene miedo: primero haced las paces, con caricias o comida.").format(perro=j.perro)
    if nivel(p) >= 100:
        return tr("{perro} ya está adiestrado del todo.").format(perro=j.perro)
    a = _adiestra(p)
    if a.get("dia") == p.dia and int(a.get("hoy", 0)) >= AJ.entero("sesiones_dia"):
        return tr("Por hoy ya habéis adiestrado bastante. Mañana, más.")
    if getattr(p, "mision", None):
        return tr("Estás en mitad de una misión. Mejor cuando acabes.")
    return ""


def adiestrar(p, clase=False):
    """Una sesión tuya, o una clase con el adiestrador de la protectora. Devuelve True si se hace."""
    motivo = sesion_motivo(p)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return False
    if clase and not p.pagar(AJ.entero("clase_precio")):
        return False
    j = p.j
    a = _adiestra(p)
    if a.get("dia") != p.dia:
        a["dia"], a["hoy"] = p.dia, 0
    a["hoy"] = int(a.get("hoy", 0)) + 1
    r = raza(p)
    puntos = AJ("sesion_puntos") * car(r, "inteligencia") / 5.0 * _factor(p) * (AJ("clase_factor") if clase else 1.0)
    p.pasar_horas(AJ("sesion_horas"))
    j.perro_confianza = min(100.0, j.perro_confianza + AJ("sesion_confianza"))
    d = p.perro()
    if d is not None:
        p.son("ladrido", xy=(d.x, d.y), ref=4, maxd=40, vol=0.5, tono=1.3)
    nuevo = aprender(p, puntos)
    texto = frase(p, "frases_clase" if clase else "frases_sesion") + " " + tr("Ahora está {nivel}: {n} de 100.").format(nivel=nivel_txt(p), n=int(nivel(p)))
    p.decir(texto + (" " + nuevo if nuevo else ""), True)
    return True


# ====================================================================== atacar a quien te agrede
def puede_por_raza(p):
    return p.cfg["perro_defensa"] == "todos" or es_guardian(raza(p))


def agresores(p):
    """Quien te está agrediendo ahora, cerca de ti: los hostiles que van a por ti. Sin la policía."""
    x, y = p.pos()
    radio = AJ("radio")
    return [e for e in p.personas if e.hostil and not e.muerto and e.tipo not in ("policia", "perro_policia", "aliado", "perro")
            and not getattr(e, "deportivo", False) and not getattr(e, "inofensivo", False) and e.dist(x, y) <= radio
            and (e.activo or e.estado == "ataca")]


def motivo_atacar(p):
    """Por qué tu perro no puede atacar ahora, o cadena vacía."""
    j = p.j
    n = j.perro
    if not defensa_activa(p):
        return tr("Que tu perro te defienda está desactivado. Se activa en Opciones, Vida: Tu perro te defiende.")
    if not puede_por_raza(p):
        return tr("{perro} es {raza}, un perro de compañía: no es de pelea. Con la opción Tu perro te defiende en todos los perros, también lo haría.").format(perro=n, raza=raza(p).get("nombre", ""))
    if nivel(p) < AJ("nivel_atacar"):
        return tr("{perro} todavía no sabe esa orden: hace falta un adiestramiento de {n} y tiene {a}. Adiéstralo en su menú o en la protectora.").format(
            perro=n, n=AJ.entero("nivel_atacar"), a=int(nivel(p)))
    d = p.perro()
    if d is None:
        return tr("{perro} no está a tu lado.").format(perro=n)
    if j.veh is not None:
        return tr("Desde el vehículo, no: bájate primero.")
    lealtad = car(raza(p), "lealtad")
    hace_falta = max(0.0, AJ("confianza_atacar") - (lealtad - 5) * AJ("lealtad_rebaja"))
    if p.perro_asustado() or j.perro_confianza < hace_falta:
        return tr("{perro} no se fía de ti lo bastante para lanzarse por ti. Con caricias, comida y adiestramiento, se fiará más.").format(perro=n)
    if j.perro_hambre >= AJ("hambre_max"):
        return tr("{perro} tiene demasiada hambre para pelear. Dale de comer.").format(perro=n)
    return ""


def ordenar_ataque(p):
    """La orden: ataca a quien me está agrediendo. Devuelve True si se lanza."""
    motivo = motivo_atacar(p)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return False
    lista = agresores(p)
    if not lista:
        x, y = p.pos()
        hay_policia = any(e.hostil and not e.muerto and e.tipo in ("policia", "perro_policia") and e.dist(x, y) <= AJ("radio") for e in p.personas)
        p.decir(tr("{perro} no se lanza contra la policía: eso acabaría muy mal.").format(perro=p.j.perro) if hay_policia
                else tr("{perro} mira a su alrededor: no hay nadie agrediéndote cerca.").format(perro=p.j.perro), True)
        return False
    x, y = p.pos()
    fijado = getattr(p, "objetivo", None)
    e = fijado if fijado in lista else min(lista, key=lambda e: e.dist(x, y))
    d = p.perro()
    d.ataca = e
    d.t_ataque = AJ("persigue_segundos")
    d.t_mordisco = 0.0
    p.son("ladrido", xy=(d.x, d.y), ref=4, maxd=50, vol=0.9, tono=0.7)
    p.decir(frase(p, "frases_ataca", n=e.nombre), True)
    return True


def quieto(p):
    """Que deje de atacar y vuelva."""
    d = p.perro()
    if d is None or getattr(d, "ataca", None) is None:
        return False
    d.ataca = None
    p.son("ladrido", xy=(d.x, d.y), ref=4, maxd=40, vol=0.5, tono=1.4)
    p.decir(frase(p, "frases_quieto"), True)
    return True


def atacando(p):
    d = p.perro()
    return d is not None and getattr(d, "ataca", None) is not None


def actualizar(p, d, dt):
    """Mientras ataca: corre hacia quien te agrede y le muerde. Devuelve True si lleva él el movimiento del perro."""
    e = getattr(d, "ataca", None)
    if e is None:
        return False
    d.t_ataque = getattr(d, "t_ataque", 0.0) - dt
    if e.muerto or e not in p.personas or not e.hostil or d.t_ataque <= 0 or p.j.veh is not None or not defensa_activa(p):
        d.ataca = None
        if not e.muerto:
            p.decir(frase(p, "frases_vuelve"))
        return False
    r = raza(p)
    dist = d.dist(e.x, e.y)
    if dist > 1.2:
        p._andar_hacia(d, e.x, e.y, AJ("carrera") * car(r, "velocidad") / 5.0, dt)
        d.t_paso = getattr(d, "t_paso", 0.0) - dt
        if d.t_paso <= 0:
            d.t_paso = 0.18
            p.son("paso_hierba0", xy=(d.x, d.y), ref=2, maxd=22, vol=0.6, tono=1.4)
        return True
    d.t_mordisco = getattr(d, "t_mordisco", 0.0) - dt
    if d.t_mordisco > 0:
        return True
    d.t_mordisco = AJ("mordisco_cada")
    morder(p, d, e, r)
    return True


def morder(p, d, e, r=None):
    """Un mordisco: hace daño según la fuerza y entorpece al que te agrede. A alguien de la calle lo derriba y lo espanta."""
    r = r or raza(p)
    dano = AJ("mordisco_dano") * car(r, "fuerza") / 5.0 * (1.0 + nivel(p) / 200.0)
    p.son("mordisco", xy=(e.x, e.y), ref=3, maxd=40)
    e.t_disparo = max(getattr(e, "t_disparo", 0.0), 0.0) + AJ("aturde")
    if e.tipo == "civil":                                        # a alguien de la calle no lo mata: lo tira y sale corriendo
        if e.salud - dano <= AJ("derribar_salud"):
            e.salud = max(1.0, min(e.salud, AJ("derribar_salud")))
            e.hostil = False
            e.estado = "huye"
            d.ataca = None
            p.decir(frase(p, "frases_derriba", n=e.nombre))
            return
        e.salud -= dano
        p.decir(frase(p, "frases_muerde", n=e.nombre))
        return
    p.danar_persona(e, dano)
    if e.muerto:
        d.ataca = None
        p.decir(frase(p, "frases_abatido", n=e.nombre))
    elif random.random() < 0.5:
        p.decir(frase(p, "frases_muerde", n=e.nombre))


# ====================================================================== la protectora
def razas_en_adopcion():
    """Las razas que pueden salir en la protectora, con su peso."""
    cands = [r for r in RAZAS if float(r.get("peso", 1) or 0) > 0]
    return cands or list(RAZAS)


def sortear_raza(azar=random):
    cands = razas_en_adopcion()
    return azar.choices(cands, weights=[float(r.get("peso", 1) or 1) for r in cands])[0]


def al_adoptar(p, rid, sexo="h"):
    """Un perro nuevo: su raza, su sexo (h macho, m hembra) y el adiestramiento a cero."""
    p.j.perro_raza = rid
    p.j.perro_adiestra = {}
    p.j.mascotas_mas.perro_sexo = sexo if sexo in ("h", "m") else "h"
    d = p.perro()
    if d is not None:
        d.ataca = None

