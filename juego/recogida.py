"""Tu pareja, o alguien de tu vida social con confianza, pasa a buscarte en su coche cuando habéis quedado (lo propuso un
jugador en el foro tras la 1.8.0).

- Al quedar, el juego dice si puede pasar a buscarte. En Vida social, Tus quedadas, se le dice que sí o que no.
- Un rato antes de la hora te escribe que sale; llega por la calle como el chófer de la banda, toca el claxon y te
  subes de pasajero con la F. Te lleva solo al sitio de la cita, aparca y bajáis juntos: la cita sigue como siempre.
- Si no puede (estás en otra localidad, en una misión, con la policía detrás, en el mar o ya tienes chófer), te escribe
  que os veis allí. Si anulas la quedada o se pasa la hora, se da la vuelta.
- Viene en su propio coche, nunca en uno robado: es tu pareja, no tu banda.

Usa la maquinaria del chófer (misvehiculos.py): un ``p.chofer`` con «pareja», el sitio y sus propias frases. Todo lo
que dice y los números están en vida.json, sección recogida_pareja, y se cambian con el editor de mods. En un servidor
en línea no hay quedadas, así que tampoco esto.
"""
import random

from .ajustes import Ajustes
from .i18n import tr

AJ = Ajustes("recogida_pareja", {
    "afinidad": 35,          # afinidad que hace falta, si no es tu pareja
    "minutos_antes": 25,     # minutos del reloj del juego antes de la hora en que sale a buscarte
    "espera_min": 20,        # segundos que tarda en aparecer por la calle
    "espera_max": 45,
    "busqueda_max": 1,       # con más estrellas de búsqueda que estas, no viene
}, {
    "modelos": ["utilitario", "sedan", "todoterreno"],
    "frases_ofrece": [tr("{n} puede pasar a buscarte en su coche: díselo en Vida social, Tus quedadas.")],
    "frases_si": [tr("«Paso a buscarte, entonces», te dice {n}. Te escribirá cuando salga."), tr("«Hecho: voy a por ti», te dice {n}.")],
    "frases_no": [tr("«Vale, nos vemos allí», te dice {n}.")],
    "frases_sale": [tr("{n} te escribe: «Salgo ya a buscarte en mi coche. Tardo {cuanto}.»"), tr("Te llega un mensaje de {n}: «Voy para allá. En {cuanto} estoy contigo.»")],
    "frases_llega": [tr("{n} toca el claxon: «Ya estoy aquí. Sube.»"), tr("{n} para a tu lado y baja la ventanilla: «¿Nos vamos?»")],
    "frases_espera": [tr("{n} te espera en el coche, con el motor en marcha.")],
    "frases_marcha": [tr("{n} arranca: «Allá vamos.»"), tr("{n} pone música bajita y arranca.")],
    "frases_llegada": [tr("{n}: «Ya hemos llegado. Esperamos aquí a que sea la hora.»")],
    "frases_aparca": [tr("{n} aparca y bajáis juntos."), tr("{n} deja el coche aparcado y bajáis los dos.")],
    "frases_adios": [tr("{n} te escribe: «Vale, me doy la vuelta.»")],
    "frases_no_puede": [tr("{n} te escribe: «Ahora no puedo pasar a buscarte. Nos vemos allí.»")],
    "frases_ya_conduces": [tr("{n} te escribe: «Veo que ya vas en coche. Nos vemos allí.»")],
})


def puede(p, pid):
    """¿Puede pasar a buscarte esta persona? Tu pareja siempre; los demás, con confianza. Nunca en un servidor."""
    if getattr(p, "en_servidor", False) or not pid or pid.startswith("c:") or p.persona_social(pid) is None:
        return False
    r = p.j.relaciones.get(pid) or {}
    if p.sis.agresion_social.le_teme(pid):                     # le atacaste: no vuelve a pasar a buscarte (agresion_social.py)
        return False
    return p.j.pareja == pid or int(r.get("afinidad", 0)) >= AJ.entero("afinidad")


def ofrecer_txt(p, q):
    """La frase que se añade al quedar, si puede pasar a buscarte."""
    return AJ.frase("frases_si" if q.get("recoger") else "frases_ofrece", n=q["nombre"]) if puede(p, q["con"]) else ""


def opcion(p, q, m):
    """La opción de Tus quedadas para pedirle que pase a buscarte, o que no. None si no puede."""
    from .menus import Opcion
    if not puede(p, q["con"]):
        return None

    def cambiar():
        q["recoger"] = not q.get("recoger")
        p.app.decir(AJ.frase("frases_si" if q["recoger"] else "frases_no", n=q["nombre"]), True)
        (m() if callable(m) else m).refrescar(False)
    texto = tr("{n} pasa a buscarte en su coche: sí") if q.get("recoger") else tr("{n} pasa a buscarte en su coche: no")
    return Opcion(texto.format(n=q["nombre"]), cambiar,
                  ayuda=tr("Intro cambia entre sí y no. Con sí, un rato antes de la hora te escribe que sale, llega por la calle, toca el claxon y te subes con la F: "
                           "te lleva al sitio de la cita y aparca. Si en ese momento no puede, te lo dice y os veis allí."))


def _frases(n, lugar):
    """Las frases del chófer, con las de tu pareja: misvehiculos.py las dice en vez de las de la banda."""
    def lista(k):
        return [f.replace("{n}", n).replace("{lugar}", lugar) for f in AJ.l.get(k, [])]
    return {"chofer_frases_llega": lista("frases_llega"), "chofer_frases_espera": lista("frases_espera"),
            "chofer_frases_marcha": lista("frases_marcha"), "chofer_frases_llegada": lista("frases_llegada"),
            "chofer_frases_destino": lista("frases_llegada"), "chofer_frases_adios": lista("frases_adios")}


def _salir(p, q):
    """Sale a buscarte, o te dice que no puede. Una sola vez por quedada."""
    q["recogida_hecha"] = True
    pers = p.persona_social(q["con"])
    l = p.lug(q["lugar"])
    if pers is None or l is None:
        return
    n = q["nombre"]
    if p.j.veh is not None and not getattr(p.j.veh, "con_chofer", False):
        p.decir(AJ.frase("frases_ya_conduces", n=n))
        return
    if (getattr(p, "chofer", None) or p.mision or p.j.estrellas > AJ.entero("busqueda_max") or p.mundo.tipo in ("mar", "recinto")
            or l.mapa != p.mundo.id or getattr(p, "pasajero", None) is not None):
        p.son("movil", cat="interfaz", vol=0.5)
        p.decir(AJ.frase("frases_no_puede", n=n))
        return
    modelos = [m for m in AJ.l.get("modelos", []) if m in p.modelos and not p.modelos[m].get("barco") and not p.modelos[m].get("vuela")] or ["utilitario"]
    a, b = sorted((AJ("espera_min"), AJ("espera_max")))
    espera = random.uniform(a, b)
    p.chofer = {"estado": "espera", "t": espera, "garaje": None, "ficha": None, "modelo": random.choice(modelos), "veh": None, "propio": False,
                "nombre": n, "intentos": 0, "sin_destino": 0.0, "pareja": q["con"], "lugar": l.id, "dueno": n, "frases": _frases(n, l.nombre)}
    cuanto = tr("menos de un minuto") if espera < 45 else tr("cosa de un minuto")
    p.son("movil", cat="interfaz", vol=0.5)
    p.decir(AJ.frase("frases_sale", n=n, cuanto=cuanto))


def es_suyo(p):
    c = getattr(p, "chofer", None)
    return c if c and c.get("pareja") else None


def al_subir(p):
    """Te subes a su coche: el GPS apunta al sitio de la cita, y te lleva."""
    c = es_suyo(p)
    l = p.lug(c["lugar"]) if c else None
    if l is not None:
        p.gps_a_lugar(l, callar=True)


def al_llegar(p, q):
    """Empieza la cita: si te ha traído, aparca y bajáis juntos."""
    c = es_suyo(p)
    if not c or c["pareja"] != q["con"]:
        return
    v = c.get("veh")
    p.chofer = None
    if v is not None:
        if p.j.veh is v:
            p.salir_vehiculo(forzado=True)
        if v in p.vehiculos:
            if getattr(v, "sirena", None) is not None:
                v.sirena.parar()
                v.sirena = None
            p.quitar_vehiculo(v)
    p.decir(AJ.frase("frases_aparca", n=q["nombre"]))


def actualizar(p):
    """Cada segundo, desde encuentros.actualizar: sale a buscarte a su hora, y se da la vuelta si la quedada ya no está."""
    from . import encuentros
    t = encuentros.ahora(p)
    for q in encuentros.quedadas(p):
        if q.get("recoger") and not q.get("recogida_hecha") and q.get("estado") == "pendiente" and q["min"] - AJ.entero("minutos_antes") <= t < q["min"]:
            _salir(p, q)
    c = es_suyo(p)
    if c and not any(q["con"] == c["pareja"] for q in encuentros.quedadas(p)):
        p.despedir_chofer(callar=p.j.veh is not c.get("veh"))
