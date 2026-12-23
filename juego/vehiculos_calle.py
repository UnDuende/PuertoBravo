"""Los vehículos en la calle (1.8.1): atropellos según la masa y la velocidad, coches parados que no se atraviesan a pie,
bomberos que acuden a los incendios, la manguera del camión de bomberos y la grúa que engancha y remolca coches.

- Atropellos realistas (opción «atropellos_realistas»): cada vehículo pertenece a una clase de masa (tren, tranvía,
  pesado, furgoneta, coche, moto, bicicleta). Un tren, un tranvía o un camión a velocidad matan casi siempre; un coche
  rápido puede matar; una moto o una bicicleta hieren y rompen huesos. Las lesiones (pierna, brazo, costillas, una herida
  que sangra) cambian cómo te mueves y apuntas hasta que se curan solas, en un hospital, o, la herida, con un botiquín.
  Con la opción apagada, el atropello hace lo de siempre.
- Coches que no se atraviesan (opción «coches_obstaculo»): a pie, un vehículo parado es como una pared de chapa: se
  oye el golpe, no se pasa, y antes de llegar suena un aviso desde el coche. El escáner (W, A, S, D) también lo avisa.
- Bomberos (opción «bomberos_acuden»): un vehículo que revienta deja sus restos ardiendo un rato, y un local que arde,
  también. Al rato llega un camión de bomberos con su sirena, apaga el fuego y se va. Solo jugando en solitario.
- La manguera: en un camión de bomberos, la X la abre y la cierra. Apaga los fuegos y los vehículos en llamas que
  tengas cerca, ayuda en el trabajo de bombero y moja a la gente. El depósito se llena en el parque de bomberos.
- La grúa: en una grúa, la X engancha un coche parado cerca (cabrestante y cadena), lo lleva detrás y lo suelta. En un
  taller te pagan el servicio; en el desguace, lo que dé por él. De servicio (el trabajo de la grúa y el oficio de
  mecánico de talleres.py) el coche se engancha solo.
- El margen de la X (1.8.5, issue 100; opciones «margen_x» y «guia_x»): con amplio o normal, la grúa engancha a unos
  metros en cualquier dirección coches aparcados, abandonados o parados en el tráfico (quien va dentro se baja y
  protesta), con una lista si hay varios; la camilla y la manguera llegan más lejos y valen sin parar del todo. Con
  estricto, como antes. Con la guía, si lo que buscas queda lejos, se dice a cuántos metros está y hacia dónde.

Los números, las frases, las clases de masa y las lesiones están en data/datos/vehiculos_calle.json, que un mod cambia.
"""
from .i18n import tr
from . import epocas, mochila
import math
import random

from .ajustes import Ajustes, quien_es
from .entidades import Vehiculo, Objeto

AJ = Ajustes("vehiculos_calle", {
    "vel_minima": 3, "dano_min": 8, "aviso_metros": 1.6, "aviso_cada": 1.2, "obstaculo_vel": 1.0, "holgura": 0.35, "sangra_aviso": 25,
    # el golpe del coche a un peatón: lo que vuela, lo que queda en el suelo y lo que se le cae del bolsillo
    "vuelo_min": 0.6, "vuelo_max": 6.0, "vuelo_por_vel": 0.22, "atropello_frena": 0.8,
    "suelo_min": 2.0, "suelo_max": 9.0, "suelo_por_dano": 0.12, "gemido_metros": 25, "gemido_cada": 2.5, "levanta_metros": 28,
    "botin_dinero_pct": 70, "botin_dinero_min": 5, "botin_dinero_max": 60, "botin_objeto_pct": 35, "botin_herido_pct": 50,
    "escena_metros": 220, "escena_seg": 180,
    "hospital_horas": 3, "restos_segundos": 150, "restos_radio": 3, "restos_dano": 6, "incendio_segundos": 240,
    "bomberos_espera_min": 8, "bomberos_espera_max": 20, "bomberos_limite": 75, "bomberos_apagan": 12,
    "manguera_agua": 90, "manguera_alcance": 22, "manguera_potencia": 22, "manguera_coche": 1.5, "manguera_vel": 5,
    "mojar_alcance": 14, "mojar_agente": 1, "apagar_ciudadania": 1.5, "apagar_paga": 60,
    "grua_alcance": 9, "grua_vel": 2, "grua_distancia": 7.5, "grua_vel_factor": 0.7, "grua_delito": 2, "grua_taller": 70,
    # las acciones con la X en un vehículo (1.8.5, issue 100): el margen de cada grado y la guía hasta lo que buscas
    "grua_lateral": 3.0, "grua_lista": 5, "camilla_radio": 18, "x_parado_vel": 2.5,
    "x_margen_amplio": 1.6, "x_margen_normal": 1.25, "x_vel_amplio": 2.0, "x_vel_normal": 1.4, "x_guia_metros": 250, "x_baliza_metros": 20,
    # la salida de los atascos (1.8.4, foro; atascos.py): segundos parado antes de salir de él, según la opción
    "atasco_normal": 20, "atasco_rapido": 10, "atasco_paciente": 45, "atasco_lejos": 60,
}, {
    "frases_atropello": [tr("¡Te arrolla {vehiculo}!")],
    "frases_atropello_muerto": [tr("El impacto lo lanza por los aires: cae tendido a {metros} del vehículo. {botin}"),
                                tr("Sale despedido y queda inmóvil a {metros} del vehículo. {botin}")],
    "frases_atropello_herido": [tr("Lo arrolla y lo lanza a {metros} del vehículo: se queda en el suelo, retorciéndose de dolor. {botin}"),
                                tr("Cae al asfalto a {metros} del vehículo y se queda allí, gimiendo sin fuerzas para levantarse. {botin}")],
    "frases_botin_suelo": [tr("Junto a él queda {lista}."), tr("Del golpe se le escapan de los bolsillos: {lista}.")],
    "frases_sin_botin": [tr("No lleva nada encima que valga la pena.")],
    "frases_herido_se_levanta": [tr("El herido se incorpora a duras penas."), tr("El atropellado se levanta como puede, tambaleándose.")],
    "frases_mortal": [tr("{Vehiculo} te arrolla a toda velocidad. El golpe es brutal y todo se apaga.")],
    "frases_leve": [tr("Te levantas dolorid[o|a], pero sin nada roto.")],
    "frases_curada": [tr("Ya estás bien: {lesion} se ha curado.")],
    "frases_sangras": [tr("Sigues sangrando. Usa un botiquín con la Z o ve a un hospital.")],
    "frases_hospital": [tr("Te atienden en urgencias: {lesion}. Pasan {horas} horas y sales curad[o|a].")],
    # la ambulancia que pides por el móvil (1.8.3, foro): antes solo subía la salud y no curaba la lesión
    "frases_ambulancia": [tr("Llega la ambulancia con la sirena puesta. Te estabilizan, te suben en camilla y te llevan a {hospital}. Allí te atienden {lesion}: {horas} horas y {euros} euros en total. Sales curad[o|a] a las {hora}.")],
    "frases_ambulancia_sitio": [tr("Llega la ambulancia. Los sanitarios te atienden en el sitio: salud al máximo. Pagas {euros} euros.")],
    "frases_ambulancia_mision": [tr("Los sanitarios te estabilizan aquí mismo, pero {lesion} hay que tratarlo en un hospital: ve cuando acabes lo que tienes entre manos.")],
    "frases_choque_coche": [tr("Te das contra {vehiculo}: rodéalo.")],
    "frases_restos": [tr("Los restos de {vehiculo} siguen ardiendo.")],
    "frases_quema": [tr("¡Te quemas! Apártate del fuego.")],
    "frases_bomberos_vienen": [tr("Se oye la sirena de los bomberos: vienen a apagar el fuego.")],
    "frases_bomberos_apagan": [tr("Los bomberos sacan la manguera y apagan el fuego. {situar}.")],
    "frases_bomberos_se_van": [tr("Los bomberos recogen la manguera y se van.")],
    "frases_apagado": [tr("El fuego se apaga.")],
    "frases_apagas": [tr("Apagas el fuego con la manguera.")],
    "frases_apagas_coche": [tr("Apagas a tiempo el fuego de {vehiculo}: ya no va a explotar.")],
    "frases_manguera_on": [tr("Manguera abierta. Te queda agua para {segundos} segundos.")],
    "frases_manguera_off": [tr("Cierras la manguera.")],
    "frases_sin_agua": [tr("El depósito de agua está vacío. Se llena en el parque de bomberos.")],
    "frases_rellenar": [tr("Llenan el depósito de agua del camión.")],
    "frases_mojar": [tr("Empapas a {nombre}.")],
    "frases_mojar_agente": [tr("¡Has empapado a un agente!")],
    "frases_enganchar": [tr("Enganchas {vehiculo} con el cabrestante y la cadena. La X lo suelta.")],
    "frases_soltar": [tr("Sueltas {vehiculo}.")],
    "frases_taller": [tr("El taller se queda {vehiculo} para arreglarlo y te paga el servicio de grúa: {euros} euros.")],
    "frases_taller_tuyo": [tr("Dejas tu {vehiculo} en la puerta del taller.")],
    "frases_desguace": [tr("El desguace se queda {vehiculo} para despiece: {euros} euros.")],
    "frases_sin_nada": [tr("No hay ningún coche que enganchar a tu lado. Párate justo delante o detrás de él.")],
    "frases_grua_servicio": [tr("De servicio, el coche se engancha solo al pararte a su lado y se suelta al llegar al destino.")],
    "frases_grua_ninguno": [tr("No hay ningún coche que enganchar a menos de {metros} metros de la grúa.")],
    "frases_grua_cerca": [tr("No llegas a ningún coche. El más cercano que puedes enganchar, {vehiculo}, está a {donde}.")],
    "frases_grua_lista": [tr("Hay {n} coches al alcance de la grúa. Elige cuál enganchas.")],
    "frases_grua_protesta": [tr("{Quien} se baja de {vehiculo} a toda prisa y te grita que le devuelvas el coche."),
                             tr("{Quien} sale de {vehiculo} protestando a voces: ¡que es suyo y lo estaba usando!")],
    "frases_guia_recoger": [tr("El coche que tienes que recoger está a {donde}.")],
    "frases_guia_destino": [tr("{lugar} está a {donde}.")],
    "frases_guia_herido": [tr("Aquí no hay ningún herido: está a {donde}. Acércate y para.")],
    "frases_guia_urgencias": [tr("Aún no estás en urgencias: {lugar} está a {donde}.")],
    "frases_guia_fuego": [tr("El fuego más cercano, {nombre}, está a {donde}. La manguera llega a {alcance} metros.")],
    "frases_atasco_aparta": [tr("{quien} pita y {vehiculo} se aparta. Seguís."), tr("{Vehiculo} se aparta por fin y {quien} sigue.")],
    "frases_atasco_rodea": [tr("{quien} rodea {vehiculo}, que no se mueve, y sigue.")],
}, cero=("restos_dano", "mojar_agente", "apagar_ciudadania", "apagar_paga", "grua_delito", "grua_taller", "sangra_aviso", "holgura"))

# Las clases de masa de serie, por si faltan los datos. Cada vehículo es de la clase que lo nombra, o la de su motor.
CLASES_SERIE = [
    {"id": "tren", "nombre": tr("un tren"), "masa": 120000, "largo": 0, "ancho": 0, "vel_mortal": 4, "mortal_pct": 97, "dano_ms": 20, "fractura_vel": 0, "fractura_pct": 100,
     "herida_pct": 100, "sonido": "atropello_pesado", "modelos": [], "motores": []},
    {"id": "tranvia", "nombre": tr("el tranvía"), "masa": 35000, "largo": 0, "ancho": 0, "vel_mortal": 6, "mortal_pct": 85, "dano_ms": 12, "fractura_vel": 0, "fractura_pct": 100,
     "herida_pct": 100, "sonido": "atropello_pesado", "modelos": [], "motores": []},
    {"id": "pesado", "nombre": tr("un vehículo pesado"), "masa": 12000, "largo": 9, "ancho": 2.5, "vel_mortal": 8, "mortal_pct": 90, "dano_ms": 9, "fractura_vel": 3,
     "fractura_pct": 85, "herida_pct": 100, "sonido": "atropello_pesado", "modelos": ["camion", "autobus", "bomberos", "grua", "blindado", "monster", "tractor", "autobus_electrico"],
     "motores": ["motor_camion", "motor_tractor"]},
    {"id": "furgoneta", "nombre": tr("una furgoneta"), "masa": 2600, "largo": 5.5, "ancho": 2.1, "vel_mortal": 14, "mortal_pct": 60, "dano_ms": 5, "fractura_vel": 6,
     "fractura_pct": 55, "herida_pct": 45, "sonido": "golpe", "modelos": ["furgoneta", "todoterreno", "pickup", "ambulancia", "furgon_asalto", "caravana", "heladero", "limusina"],
     "motores": ["motor_furgoneta"]},
    {"id": "turismo", "nombre": tr("un coche"), "masa": 1300, "largo": 4.6, "ancho": 1.9, "vel_mortal": 17, "mortal_pct": 50, "dano_ms": 4, "fractura_vel": 7, "fractura_pct": 45,
     "herida_pct": 40, "sonido": "golpe", "modelos": ["taxi_electrico", "coche_electrico"], "motores": ["motor_coche", "motor_deportivo"]},
    {"id": "moto", "nombre": tr("una moto"), "masa": 220, "largo": 2.2, "ancho": 0.9, "vel_mortal": 0, "mortal_pct": 0, "dano_ms": 2.2, "fractura_vel": 6, "fractura_pct": 55,
     "herida_pct": 50, "sonido": "golpe", "modelos": ["moto", "cross", "scooter", "quad", "buggy", "moto_rayo", "chopper", "trail", "ciclomotor",
     "moto_electrica"], "motores": ["motor_moto", "motor_chopper", "motor_electrico"]},
    {"id": "bici", "nombre": tr("una bicicleta"), "masa": 90, "largo": 1.8, "ancho": 0.7, "vel_mortal": 0, "mortal_pct": 0, "dano_ms": 1.6, "fractura_vel": 5, "fractura_pct": 30,
     "herida_pct": 45, "sonido": "golpe", "modelos": ["bici"], "motores": ["motor_bici"]},
]
LESIONES_SERIE = [
    {"id": "pierna", "nombre": tr("la pierna rota"), "fractura": True, "velocidad": 0.5, "correr": False, "punteria": 0.0, "sangra": 0.0, "horas": 72, "precio": 600, "peso": 5,
     "sonido": "hueso_roto", "aviso": tr("Tienes una pierna rota: vas cojeando, despacio y sin poder correr. En un hospital te la escayolan; si no, tarda días en soldar.")},
    {"id": "brazo", "nombre": tr("el brazo roto"), "fractura": True, "velocidad": 0.9, "correr": True, "punteria": -0.2, "sangra": 0.0, "horas": 60, "precio": 450, "peso": 3,
     "sonido": "hueso_roto", "aviso": tr("Tienes un brazo roto: apuntas mucho peor. En un hospital te lo escayolan.")},
    {"id": "costillas", "nombre": tr("las costillas rotas"), "fractura": True, "velocidad": 0.75, "correr": False, "punteria": -0.05, "sangra": 0.0, "horas": 48, "precio": 400,
     "peso": 3, "sonido": "hueso_roto", "aviso": tr("Tienes costillas rotas: cada paso duele, vas más despacio y no puedes correr.")},
    {"id": "herida", "nombre": tr("la herida"), "fractura": False, "velocidad": 0.95, "correr": True, "punteria": 0.0, "sangra": 3.0, "horas": 6, "precio": 120, "peso": 1,
     "sonido": "dolor", "aviso": tr("Tienes una herida abierta que sangra: pierdes salud poco a poco. Un botiquín, con la Z, la tapona; en un hospital te la cosen.")},
]
CLASES = [dict(c) for c in CLASES_SERIE]
LESIONES = [dict(x) for x in LESIONES_SERIE]
_NUM_CLASE = ("masa", "largo", "ancho", "vel_mortal", "mortal_pct", "dano_ms", "fractura_vel", "fractura_pct", "herida_pct")
_NUM_LESION = ("velocidad", "punteria", "sangra", "horas", "precio", "peso")


def _num(v, serie):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


def configurar(datos):
    """Las clases de masa y las lesiones de los datos; sin ellas, las de serie. Un mod las cambia o añade por id."""
    serie = {c["id"]: c for c in CLASES_SERIE}
    nuevas = []
    for c in datos.get("masas_vehiculo") or []:
        if not isinstance(c, dict) or not c.get("id"):
            continue
        base = serie.get(c["id"], serie["turismo"])
        d = {"id": str(c["id"]), "nombre": str(c.get("nombre") or base["nombre"]), "sonido": str(c.get("sonido") or base["sonido"]),
             "modelos": [str(x) for x in (c.get("modelos") or [])], "motores": [str(x) for x in (c.get("motores") or [])]}
        for k in _NUM_CLASE:
            d[k] = max(0.0, _num(c.get(k), base[k]))
        nuevas.append(d)
    CLASES[:] = nuevas or [dict(c) for c in CLASES_SERIE]
    if not any(c["id"] == "turismo" for c in CLASES):
        CLASES.append(dict(serie["turismo"]))
    serie_l = {x["id"]: x for x in LESIONES_SERIE}
    nuevas = []
    for x in datos.get("lesiones") or []:
        if not isinstance(x, dict) or not x.get("id"):
            continue
        base = serie_l.get(x["id"], serie_l["herida"])
        d = {"id": str(x["id"]), "nombre": str(x.get("nombre") or base["nombre"]), "aviso": str(x.get("aviso") or base["aviso"]),
             "sonido": str(x.get("sonido") or base["sonido"]), "fractura": bool(x.get("fractura", base["fractura"])), "correr": bool(x.get("correr", base["correr"]))}
        for k in _NUM_LESION:
            d[k] = _num(x.get(k), base[k])
        d["velocidad"] = max(0.1, min(1.0, d["velocidad"]))
        d["horas"] = max(0.1, d["horas"])
        d["peso"] = max(0.0, d["peso"])
        d["precio"] = max(0, int(d["precio"]))
        nuevas.append(d)
    LESIONES[:] = nuevas or [dict(x) for x in LESIONES_SERIE]


def clase(ident):
    return next((c for c in CLASES if c["id"] == ident), None) or next(c for c in CLASES if c["id"] == "turismo")


def clase_de(modelo):
    """La clase de masa de un modelo de vehículo: la que lo nombra, o la de su motor; si no, un coche."""
    ident = (modelo or {}).get("id")
    c = next((c for c in CLASES if ident in c["modelos"]), None)
    if c is None:
        motor = (modelo or {}).get("motor")
        c = next((c for c in CLASES if motor in c["motores"]), None)
    return c or clase("turismo")


def lesion(ident):
    return next((x for x in LESIONES if x["id"] == ident), None)


def _may(t):
    return t[:1].upper() + t[1:] if t else t


def frase(k, **kw):
    """Una frase al azar, con sus huecos (también en mayúscula: {Vehiculo}) y el género del protagonista."""
    extra = {}
    for clave, valor in kw.items():
        extra[clave[:1].upper() + clave[1:]] = _may(str(valor))
    return quien_es(AJ.frase(k, **kw, **extra))


def es_manguera(v):
    return v is not None and (v.modelo.get("id") == "bomberos" or bool(v.modelo.get("manguera")))


def es_grua(v):
    return v is not None and (v.modelo.get("id") == "grua" or bool(v.modelo.get("grua")))


# El margen de las acciones con la X en un vehículo (opción «margen_x», 1.8.5, issue 100): cuánto se agrandan las
# distancias y las velocidades de serie. Con estricto, las de siempre.
GRADOS_X = {"amplio": ("x_margen_amplio", "x_vel_amplio"), "normal": ("x_margen_normal", "x_vel_normal")}
GRUA_IA = ("aparcado", None, "trafico")          # los que la grúa engancha: aparcados, abandonados y parados en el tráfico


def grado_x(cfg):
    try:
        g = cfg["margen_x"]
    except (KeyError, TypeError):
        g = "amplio"
    return g if g in GRADOS_X or g == "estricto" else "amplio"


def margen_x(cfg):
    """(por cuánto se multiplican las distancias, y las velocidades) de las acciones con la X, según la opción."""
    claves = GRADOS_X.get(grado_x(cfg))
    if claves is None:
        return 1.0, 1.0
    return max(1.0, AJ(claves[0])), max(1.0, AJ(claves[1]))


def opciones(si_no):
    """La opción del atropello con escena, junto a los atropellos realistas (menus_opciones.py, PR 226)."""
    return [si_no("atropello_escena", tr("Cuando atropellas a alguien, queda la escena"),
                  tr("Con sí, que es lo de serie, el golpe depende del peso de tu vehículo y lanza a la persona unos metros. Si muere, su cuerpo se queda en la calle "
                     "un rato y sale en lo que hay alrededor como cadáver; si sobrevive, se queda en el suelo gimiendo, herido, hasta que se levanta y huye. Lo que llevaba "
                     "encima, como la cartera o algo de valor, cae al suelo junto a él. Con no, un atropello solo quita salud y la persona desaparece pronto, como antes."))]


class VehiculosCalle:
    """Mixin de Partida."""

    def vc_iniciar(self):
        self.vc_fuegos = []              # lo que arde: [{"x", "y", "nombre", "t", "fuerza", "canal", "t_quema"}]
        self.vc_bomberos = None          # el camión que viene, apaga o se va: {"estado", "t", "fuego", "veh", "limite", "canal"}
        self.vc_manguera = None          # la manguera abierta: {"canal"}
        self.t_vc_aviso = -9.0
        self.t_vc_sangra = 0.0
        self.t_vc_choque_voz = -9.0
        self.vc_ultimo_pie = None

    def despejar_escena(self):
        """Tras caer (horas en el hospital) o al volver a una misión: lo que dejó la pelea ya no está. Los restos de los
        vehículos que ardían están apagados, y lo que soltaron los caídos (dinero, munición, armas) y los objetos de una
        misión que ya no está en marcha, recogidos. Lo demás que hay en el suelo (objetos de valor, casquillos) sigue."""
        for f in [f for f in self.vc_fuegos if f.get("restos")]:
            self.vc_fuegos.remove(f)
            if f.get("canal") is not None:
                f["canal"].parar()
        actual = (self.mision or {}).get("objeto")
        for o in [o for o in self.objetos if o.tag == "botin" or (o.tipo == "mision" and o is not actual)]:
            if o.canal is not None:
                o.canal.parar()
                o.canal = None
            self.objetos.remove(o)

    def vc_cambio_mapa(self):
        """Al cambiar de localidad no queda nada de lo de la calle anterior, y el coche remolcado se suelta."""
        for f in getattr(self, "vc_fuegos", []):
            if f.get("canal") is not None:
                f["canal"].parar()
        self.vc_fuegos = []
        b = getattr(self, "vc_bomberos", None)
        if b and b.get("canal") is not None:
            b["canal"].parar()
        self.vc_bomberos = None
        self._vc_cerrar_manguera(callar=True)
        v = self.j.veh
        if v is not None and getattr(v, "remolque", None) is not None:
            v.remolque.remolcado_por = None
            v.remolque = None

    # ================================================================ 1. atropellos
    def vc_atropello(self, v, origen=None):
        """Un vehículo del mundo te arrolla a pie."""
        if self.fs_atropello(v):                                 # buscabas tu caída para el seguro: la valora el perito (fraude_seguro.py, 1.8.3)
            return
        vel = abs(getattr(v, "vel", 0.0))
        self.vc_arrollado(clase_de(v.modelo), vel, origen or (v.x, v.y), vel * 2.2, tr("¡Te ha atropellado un vehículo!"), nombre=v.nombre.lower())
        v.vel *= 0.3

    def vc_arrollado(self, c, vel, origen, dano_antes, texto_antes, nombre=None):
        """Te arrolla algo de la clase c (un dict o su id) a vel metros por segundo. Con la opción apagada, lo de antes:
        dano_antes de daño y texto_antes. Devuelve True si mata."""
        if isinstance(c, str):
            c = clase(c)
        if not self.cfg["atropellos_realistas"]:
            self.son("golpe")
            self.danar_jugador(dano_antes, origen)
            self.decir(texto_antes)
            return False
        quien = nombre or c["nombre"]
        self.son(c.get("sonido") or "golpe", xy=origen, vol=1.0)
        self.app.vibrar(1.0, 1.0, 500 if c["masa"] >= 5000 else 300)
        if self.transicion or self.cfg["invulnerable"]:
            self.decir(frase("frases_atropello", vehiculo=quien))
            return False
        self.j.stats["atropellado"] = self.j.stats.get("atropellado", 0) + 1
        if c["vel_mortal"] > 0 and vel >= c["vel_mortal"] and random.random() * 100 < c["mortal_pct"]:
            self.decir(frase("frases_mortal", vehiculo=quien), True)
            self.son("hueso_roto", vol=0.9)
            self.j.salud = 0.0
            self.morir()
            return True
        dano = max(AJ("dano_min"), vel * c["dano_ms"])
        self.decir(frase("frases_atropello", vehiculo=quien), True)
        self.danar_jugador(dano, origen)
        if self.transicion or self.j.salud <= 0:
            return True
        if c["fractura_pct"] > 0 and vel >= c["fractura_vel"] and random.random() * 100 < c["fractura_pct"]:
            ops = [x for x in LESIONES if x["fractura"] and x["peso"] > 0]
            if ops:
                self.vc_lesionar(random.choices(ops, weights=[x["peso"] for x in ops])[0]["id"])
                return False
        if random.random() * 100 < c["herida_pct"] and lesion("herida"):
            self.vc_lesionar("herida")
        else:
            self.decir(frase("frases_leve"))
        return False

    def vc_atropello_remoto(self, clase_id):
        """Otro jugador te ha atropellado en un servidor: el daño ya lo ha puesto el servidor; aquí, la lesión."""
        if not self.cfg["atropellos_realistas"] or self.transicion or self.j.salud <= 0:
            return
        c = clase(clase_id or "turismo")
        if c["fractura_pct"] > 0 and random.random() * 100 < c["fractura_pct"]:
            ops = [x for x in LESIONES if x["fractura"] and x["peso"] > 0]
            if ops:
                self.vc_lesionar(random.choices(ops, weights=[x["peso"] for x in ops])[0]["id"])
                return
        if random.random() * 100 < c["herida_pct"] and lesion("herida"):
            self.vc_lesionar("herida")

    # ------------------------------------------------------------- las lesiones
    def _vc_ahora(self):
        return self.dia * 1440 + self.reloj

    def vc_lesion(self):
        """La lesión que tienes ahora (su definición), o None."""
        le = getattr(self.j, "lesion", None) or {}
        return lesion(le.get("id")) if le else None

    def vc_lesionar(self, ident):
        x = lesion(ident)
        if x is None:
            return
        actual = self.vc_lesion()
        if actual is not None and actual["horas"] > x["horas"]:
            return                                                # ya tienes algo peor: se queda eso
        self.j.lesion = {"id": x["id"], "hasta": self._vc_ahora() + x["horas"] * 60}
        self.son(x.get("sonido") or "dolor", vol=0.9)
        self.decir(x["aviso"])

    def vc_curar_lesion(self, hablar=True):
        x = self.vc_lesion()
        self.j.lesion = {}
        if x is not None and hablar:
            self.son("curar", cat="interfaz")
            self.decir(frase("frases_curada", lesion=x["nombre"]))

    def vc_factor_pie(self):
        x = self.vc_lesion()
        return x["velocidad"] if x else 1.0

    def vc_puede_correr(self):
        x = self.vc_lesion()
        return x is None or x["correr"]

    def vc_cojea(self):
        x = self.vc_lesion()
        return x is not None and x["velocidad"] < 0.8

    def vc_punteria(self):
        x = self.vc_lesion()
        return x["punteria"] if x else 0.0

    def vc_estado_txt(self):
        """Para la V: la lesión que tienes y lo que falta para que se cure."""
        x = self.vc_lesion()
        if x is None:
            return ""
        horas = max(0, int(math.ceil((self.j.lesion.get("hasta", 0) - self._vc_ahora()) / 60.0)))
        return " " + tr("Tienes {lesion}: se cura sola en unas {horas} horas, o antes en un hospital.").format(lesion=x["nombre"], horas=horas)

    def vc_botiquin(self):
        """Un botiquín tapona la herida que sangra. Devuelve el texto que añadir, o cadena vacía."""
        x = self.vc_lesion()
        if x is None or x["sangra"] <= 0:
            return ""
        self.j.lesion = {}
        return " " + tr("La herida deja de sangrar.")

    def vc_ambulancia_movil(self):
        """Llamas a la ambulancia por el móvil (1.8.3, foro). Llega con su sirena y te estabiliza (salud al máximo). Si tienes
        una lesión (un hueso roto, una herida), te lleva al hospital más cercano de la localidad, donde te la tratan como en
        el propio hospital, con su coste y sus horas. Devuelve True si ha venido."""
        j = self.j
        x = self.vc_lesion()
        if j.salud >= j.salud_max and x is None:
            self.decir(tr("No tienes heridas ni ninguna lesión."), True)
            return False
        base = self.precio("ambulancia", 200)
        llevar = x is not None and not self.mision and not self.transicion
        total = base + (int(x["precio"]) if llevar else 0)
        if not self.pagar(total):
            return False
        self.son("sirena_ambulancia", cat="interfaz", vol=0.45)
        j.salud = j.salud_max
        if not llevar:
            self.son("curar", cat="interfaz")
            self.decir(frase("frases_ambulancia_sitio", euros=total) + (" " + frase("frases_ambulancia_mision", lesion=x["nombre"]) if x is not None else ""), True)
            return True
        if j.veh:
            self.salir_vehiculo(forzado=True)
        if self.trabajo:
            self.terminar_trabajo(None)
        h = self._reaparecer("hospital")                         # el hospital más cercano de esta localidad (o el de la más cercana)
        horas = AJ.entero("hospital_horas")
        self.pasar_horas(horas)
        j.lesion = {}
        self.son("curar", cat="interfaz")
        self.decir(frase("frases_ambulancia", hospital=h.nombre, lesion=x["nombre"], horas=horas, euros=total, hora=self.hora_txt()), True)
        return True

    def vc_opciones_hospital(self, Opcion):
        """En el hospital: que te atiendan la lesión."""
        x = self.vc_lesion()
        if x is None:
            return []
        horas = AJ.entero("hospital_horas")

        def atender():
            if self.vc_lesion() is None:
                return self.decir(tr("Ya no tienes nada que curar."), True)
            if self.pagar(x["precio"]):
                self.pasar_horas(horas)
                self.j.lesion = {}
                self.son("curar", cat="interfaz")
                muletas = self.sis.salud.al_escayolar() if x.get("id") == "pierna" else ""      # muletas unos días (salud.py)
                self.decir(frase("frases_hospital", lesion=x["nombre"], horas=horas) + (" " + muletas if muletas else ""), True)
        return [Opcion(lambda: tr("Que te atiendan {lesion}: {precio} euros y {horas} horas").format(lesion=x["nombre"], precio=x["precio"], horas=horas), atender,
                       ayuda=tr("Te curan del todo la lesión del atropello: escayola para un hueso roto, puntos para una herida. Pasan unas horas en el hospital."))]

    def _vc_lesion_paso(self, dt):
        x = self.vc_lesion()
        if x is None:
            return
        if self._vc_ahora() >= self.j.lesion.get("hasta", 0):
            self.vc_curar_lesion()
            return
        if x["sangra"] > 0 and not self.cfg["invulnerable"] and not self.transicion:
            self.j.salud -= x["sangra"] * dt / 60.0
            self.t_vc_sangra -= dt
            if self.t_vc_sangra <= 0:
                self.t_vc_sangra = max(5.0, AJ("sangra_aviso"))
                self.son("latido", vol=0.5)
                self.decir(frase("frases_sangras"))
            if self.j.salud <= 0:
                self.j.salud = 0.0
                self.morir()

    # ================================================================ 2. coches que no se atraviesan
    def _vc_caja(self, v):
        c = clase_de(v.modelo)
        largo, ancho = c["largo"] or 4.6, c["ancho"] or 1.9
        return largo / 2 + AJ("holgura"), ancho / 2 + AJ("holgura")

    def _vc_dentro(self, v, x, y):
        hl, hw = self._vc_caja(v)
        rad = math.radians(v.rumbo)
        sx, sy = math.sin(rad), math.cos(rad)
        a = (x - v.x) * sx + (y - v.y) * sy
        b = (x - v.x) * sy - (y - v.y) * sx
        return abs(a) < hl and abs(b) < hw

    def _vc_parados(self, x, y, radio=8.0):
        j = self.j
        for v in self.vehiculos:
            if v is j.veh or v.muerto or getattr(v, "volando", False) or v.modelo.get("barco") or v.modelo.get("vuela"):
                continue
            if abs(v.x - x) > radio or abs(v.y - y) > radio or abs(getattr(v, "vel", 0.0)) >= AJ("obstaculo_vel"):
                continue
            yield v

    def vc_bloquea(self, x, y, ox, oy):
        """¿Hay un vehículo parado en (x, y)? Si ya estabas dentro de su sitio (te acabas de bajar), te deja salir."""
        if not self.cfg["coches_obstaculo"] or self.mundo.tipo == "mar" or getattr(self, "paseo_auto", False):
            return None                                           # caminando solo (la U), el personaje rodea él solo los coches parados
        for v in self._vc_parados(x, y):
            if self._vc_dentro(v, x, y) and not self._vc_dentro(v, ox, oy):
                return v
        return None

    def vc_choque_coche(self, v):
        """Te has dado contra un vehículo parado: el golpe contra la chapa, y quién es."""
        if self.t - self.t_pared > 0.7:
            self.t_pared = self.t
            self.son("golpe_chapa", xy=(v.x, v.y), vol=0.8)
            self.app.vibrar(0.5, 0.0, 110)
            if self.t - self.t_vc_choque_voz > 3:
                self.t_vc_choque_voz = self.t
                self.decir(frase("frases_choque_coche", vehiculo=v.nombre.lower()))

    def _vc_aviso_pie(self):
        """Andando hacia un vehículo parado, un aviso corto desde él antes de chocar."""
        j = self.j
        if j.veh or not self.cfg["coches_obstaculo"] or self.mundo.tipo == "mar" or self.nadando:
            self.vc_ultimo_pie = None
            return
        antes, self.vc_ultimo_pie = self.vc_ultimo_pie, (j.x, j.y)
        if antes is None or math.hypot(j.x - antes[0], j.y - antes[1]) < 0.01 or self.t - self.t_vc_aviso < AJ("aviso_cada"):
            return
        rad = math.radians(j.rumbo)
        px, py = j.x + math.sin(rad) * AJ("aviso_metros"), j.y + math.cos(rad) * AJ("aviso_metros")
        for v in self._vc_parados(px, py):
            if self._vc_dentro(v, px, py) and not self._vc_dentro(v, j.x, j.y):
                self.t_vc_aviso = self.t
                self.son("aviso_coche", xy=(v.x, v.y), ref=4, maxd=30, cat="interfaz")
                return

    def vc_mirar(self, x, y, sx, sy, pared):
        """El escáner: si en esa dirección hay un vehículo parado antes que la pared, suena el aviso desde él."""
        if not self.cfg["coches_obstaculo"]:
            return
        mejor = None
        for v in self._vc_parados(x, y, 60):
            a = (v.x - x) * sx + (v.y - y) * sy
            lat = abs((v.x - x) * sy - (v.y - y) * sx)
            if 0.5 < a <= 60 and lat <= 2.5 and (pared is None or a < pared) and (mejor is None or a < mejor[0]):
                mejor = (a, v)
        if mejor is not None:
            self.son("aviso_coche", xy=(mejor[1].x, mejor[1].y), ref=6, maxd=60, cat="interfaz")

    # ================================================================ 3. fuegos y bomberos
    def vc_restos(self, v):
        """Un vehículo acaba de reventar: sus restos arden un rato, y llaman a los bomberos."""
        if not self.cfg["bomberos_acuden"] or self.en_servidor or self.mundo.tipo == "mar" or v.modelo.get("barco") or v.modelo.get("vuela"):
            return
        f = self.vc_incendio(v.x, v.y, tr("los restos de {vehiculo}").format(vehiculo=v.nombre.lower()), AJ("restos_segundos"))
        if f is not None:
            f["restos"] = True
        if f is not None and f["d"] < 120:
            self.decir(frase("frases_restos", vehiculo=v.nombre.lower()))

    def vc_incendio(self, x, y, nombre, segundos=None):
        """Algo arde en (x, y): suena, quema a quien se acerca y, en solitario, acuden los bomberos. Devuelve el fuego."""
        if not self.cfg["bomberos_acuden"] or self.en_servidor or self.mundo.tipo == "mar":
            return None
        f = {"x": x, "y": y, "nombre": nombre, "t": float(segundos or AJ("incendio_segundos")), "fuerza": 100.0, "t_quema": 0.0,
             "canal": self.son("restos_ardiendo", bucle=True, xy=(x, y), ref=8, maxd=120, vol=0.8)}
        f["d"] = math.hypot(x - self.pos()[0], y - self.pos()[1])
        self.vc_fuegos.append(f)
        self._vc_avisar_bomberos(f)
        return f

    def vc_apagar(self, f, por_ti=False):
        if f not in self.vc_fuegos:
            return
        self.vc_fuegos.remove(f)
        if f.get("canal") is not None:
            f["canal"].parar()
        self.son("fuego_apagado", xy=(f["x"], f["y"]), ref=8, maxd=120)
        if por_ti:
            self.j.stats["fuegos_apagados"] = self.j.stats.get("fuegos_apagados", 0) + 1
            self.decir(frase("frases_apagas"))
            if self.trabajo and self.trabajo.get("tipo") == "bomberos" and AJ("apagar_paga") > 0:
                self._cobrar(int(AJ("apagar_paga")), tr("Fuego apagado"))
            elif AJ("apagar_ciudadania"):
                self.cambiar_ciudadania(AJ("apagar_ciudadania"))
        elif math.hypot(f["x"] - self.pos()[0], f["y"] - self.pos()[1]) < 80:
            self.decir(frase("frases_apagado"))

    def _vc_fuegos_paso(self, dt):
        if not self.vc_fuegos:
            return
        x, y = self.pos()
        bombero = self.vc_bombero_tu()
        for f in list(self.vc_fuegos):
            if f.get("tuyo") and not bombero:                    # has dejado el camión: ahora sí vienen los de la calle
                f["tuyo"] = False
                self._vc_avisar_bomberos(f)
            if not f.get("tuyo"):                                # el fuego de tu aviso no se apaga solo: lo apagas tú (1.8.3)
                f["t"] -= dt
            if f["t"] <= 0:
                self.vc_apagar(f)
                continue
            if not self.j.veh and AJ("restos_dano") > 0 and math.hypot(f["x"] - x, f["y"] - y) < AJ("restos_radio"):
                f["t_quema"] -= dt
                if f["t_quema"] <= 0:
                    f["t_quema"] = 1.0
                    self.danar_jugador(AJ("restos_dano"), (f["x"], f["y"]))
                    self.decir(frase("frases_quema"))

    def vc_bombero_tu(self):
        """¿Eres tú el bombero? De servicio o al volante de un camión de bomberos, con la opción: el fuego es para ti."""
        return bool(self.cfg["bomberos_manguera"]) and not self.en_servidor and es_manguera(self.j.veh)

    def _vc_avisar_bomberos(self, f):
        if self.vc_bombero_tu() and self.cfg["bomberos_acuden"]:  # vas en el camión: el aviso es para ti y el de la calle no sale (1.8.3)
            if not f.get("tuyo"):
                f["tuyo"] = True
                from .foro_183c import AJ as F
                self.son("notificacion", cat="interfaz", vol=0.6)
                self.decir(F.frase("frases_bomberos_aviso", nombre=f["nombre"], situar=self.situar(f["x"], f["y"], tr("Está"))))
            return
        if not self.cfg["bomberos_acuden"] or self.en_servidor or self.vc_bomberos or "bomberos" not in self.modelos:
            return
        if self.mision and self.mision["def"].get("tutorial"):
            return
        self.vc_bomberos = {"estado": "espera", "t": random.uniform(AJ("bomberos_espera_min"), max(AJ("bomberos_espera_min"), AJ("bomberos_espera_max"))),
                            "fuego": f, "veh": None, "limite": 0.0, "canal": None}

    def _vc_bomberos_paso(self, dt):
        b = self.vc_bomberos
        if not b:
            return
        v = b["veh"]
        if v is not None and v.muerto:
            if b.get("canal") is not None:
                b["canal"].parar()
            self.vc_bomberos = None
            return
        f = b["fuego"]
        if b["estado"] == "espera":
            if f not in self.vc_fuegos or f.get("tuyo"):        # se ha apagado antes de que salieran (o es tuyo, que vas de bombero): ni vienen
                otro = next((g for g in self.vc_fuegos if not g.get("tuyo")), None)
                if otro is None:
                    self.vc_bomberos = None
                    return
                b["fuego"] = f = otro
            b["t"] -= dt
            if b["t"] > 0:
                return
            pos = self._punto_llegada(f["x"], f["y"])
            if pos is None:
                self.vc_bomberos = None
                return
            v = Vehiculo(self.modelos["bomberos"], pos[0], pos[1], pos[2], "bomberos")
            v.ocupado = True
            v.tag = "bomberos"
            v.vel = 10.0
            v.destino = (f["x"], f["y"])
            v.sirena = self.son("sirena_bomberos", bucle=True, xy=(v.x, v.y), ref=12, maxd=260, vol=0.6)
            self.vehiculos.append(v)
            b.update(estado="viene", veh=v, limite=AJ("bomberos_limite"))
            self.sis.avisos_voz.entorno(frase("frases_bomberos_vienen"), f["x"], f["y"], breve=tr("Vienen los bomberos."))
        elif b["estado"] == "apaga":
            b["t"] -= dt
            if b["t"] <= 0 or f not in self.vc_fuegos:
                if b.get("canal") is not None:
                    b["canal"].parar()
                    b["canal"] = None
                for g in [g for g in self.vc_fuegos if math.hypot(g["x"] - f["x"], g["y"] - f["y"]) < 30 and not g.get("tuyo")]:
                    self.vc_apagar(g)
                self.son("puerta_coche", xy=(v.x, v.y), tono=0.75)
                v.lat_obj = 0.0
                b.update(estado="se_va", limite=45.0)
                if v.dist(*self.pos()) < 90:
                    self.sis.avisos_voz.entorno(frase("frases_bomberos_se_van"), v.x, v.y, breve=tr("Los bomberos se van."))
        elif b["estado"] == "se_va":
            b["limite"] -= dt
            if b["limite"] <= 0 or v.dist(*self.pos()) > 220:
                self.quitar_vehiculo(v)
                self.vc_bomberos = None

    def _ia_bomberos(self, v, d, dt):
        """El camión de bomberos: va al fuego con la sirena, sin llevarse a nadie por delante; se arrima, apaga y se va."""
        b = self.vc_bomberos
        if not b or b.get("veh") is not v:
            return 0.0, self._decidir_trafico
        if b["estado"] == "viene":
            f = b["fuego"]
            if f not in self.vc_fuegos or f.get("tuyo"):        # ya lo has apagado tú, o es tuyo porque vas de bombero: se dan la vuelta
                if v.sirena:
                    v.sirena.parar()
                    v.sirena = None
                b.update(estado="se_va", limite=45.0)
                return 10.0, self._decidir_trafico
            tx, ty = v.destino
            dd = math.hypot(tx - v.x, ty - v.y)
            b["limite"] -= dt
            if dd < 40:
                v.lat_obj = 2.2
            lejos = dd >= 22 and self.no_se_acerca(v, dd, 70)
            if dd < 22 or lejos or b["limite"] <= 0:
                if v.vel < 1.0:
                    if v.sirena:
                        v.sirena.parar()
                        v.sirena = None
                    b.update(estado="apaga", t=AJ("bomberos_apagan"))
                    b["canal"] = self.son("manguera", bucle=True, xy=(f["x"], f["y"]), ref=8, maxd=120, vol=0.8)
                    self.son("puerta_coche", xy=(v.x, v.y), tono=0.75)
                    if d < 140:
                        self.sis.avisos_voz.entorno(frase("frases_bomberos_apagan", situar=self.situar(v.x, v.y, tr("Está"))), v.x, v.y, breve=tr("Llegan los bomberos."))
                return 0.0, self._decidir_destino
            if self._obstaculo(v, 11):
                return 0.0, self._decidir_destino
            from . import mundo as M
            dx, dy = M.DIRS[v.dir]
            if (tx - v.x) * dx + (ty - v.y) * dy < -15 and abs((tx - v.x) * dy - (ty - v.y) * dx) < 20 and self.t > v.t_giro:
                v.t_giro = self.t + 3
                v.dir = (v.dir + 2) % 4
            return (7.0 if dd < 40 else min(v.modelo["vel_max"] * 0.6, 16.0)), self._decidir_destino
        if b["estado"] == "apaga":
            return 0.0, self._decidir_trafico
        if self._obstaculo(v) or self._semaforo_rojo(v):
            return 0.0, self._decidir_trafico
        return 10.0, self._decidir_trafico

    # ------------------------------------------------------------- la manguera
    def _vc_agua(self, v):
        if getattr(v, "agua", None) is None:
            v.agua = float(AJ("manguera_agua"))
        return v.agua

    def vc_alternar_manguera(self):
        v = self.j.veh
        if self.vc_manguera:
            self._vc_cerrar_manguera()
            return
        if self._vc_agua(v) <= 0.5:
            self.app.son("error")
            return self.decir(frase("frases_sin_agua"), True)
        if abs(v.vel) > self._vc_manguera_vel():
            self.app.son("error")
            return self.decir(tr("Ve más despacio para abrir la manguera.") + self._vc_guia_fuego(), True)
        self.vc_manguera = {"canal": self.son("manguera", bucle=True, vol=0.6)}
        self.decir(frase("frases_manguera_on", segundos=int(v.agua)) + self._vc_guia_fuego(), True)

    def _vc_manguera_vel(self):
        return AJ("manguera_vel") * margen_x(self.cfg)[1]

    def _vc_manguera_alcance(self):
        return AJ("manguera_alcance") * margen_x(self.cfg)[0]

    def _vc_guia_fuego(self):
        """Si ningún fuego queda al alcance del chorro, dónde está el más cercano (con un espacio delante), o nada."""
        v = self.j.veh
        alcance = self._vc_manguera_alcance()
        fuegos = [(f["x"], f["y"], f["nombre"], alcance) for f in self.vc_fuegos]
        fuegos += [(o.x, o.y, o.nombre.lower(), alcance) for o in self.vehiculos if o is not v and not o.muerto and o.ardiendo >= 0]
        t = self.trabajo
        if t and t.get("tipo") == "bomberos" and t.get("lugar") is not None and t["lugar"].mapa == self.mundo.id:
            l = t["lugar"]
            fuegos.append((l.x, l.y, l.nombre, alcance + (30 if self.cfg["bomberos_manguera"] else 12)))
        if not fuegos:
            return ""
        x, y = self.pos()
        cerca = min(fuegos, key=lambda f: math.hypot(f[0] - x, f[1] - y))
        if math.hypot(cerca[0] - x, cerca[1] - y) < cerca[3]:
            return ""
        g = self.x_guia("frases_guia_fuego", cerca[0], cerca[1], nombre=cerca[2], alcance=int(round(alcance)))
        return " " + g if g else ""

    def _vc_cerrar_manguera(self, callar=False):
        m = getattr(self, "vc_manguera", None)
        if not m:
            return
        if m.get("canal") is not None:
            m["canal"].parar()
        self.vc_manguera = None
        if not callar:
            self.decir(frase("frases_manguera_off"), True)

    def _vc_manguera_paso(self, dt):
        v = self.j.veh
        if not es_manguera(v):
            self._vc_cerrar_manguera(callar=True)
            if v is None:
                return
        # el depósito se llena en el parque de bomberos, con el camión parado
        if es_manguera(v) and abs(v.vel) < 1 and self._vc_agua(v) < AJ("manguera_agua") - 0.5:
            if any(l.d.get("vehiculo") == "bomberos" and math.hypot(l.x - v.x, l.y - v.y) < 30 for l in self.mundo.lugares.values()):
                v.agua = float(AJ("manguera_agua"))
                self.son("salpicadura", vol=0.5)
                self.decir(frase("frases_rellenar"))
        if not self.vc_manguera:
            return
        if abs(v.vel) > self._vc_manguera_vel():
            self._vc_cerrar_manguera()
            return
        v.agua = max(0.0, self._vc_agua(v) - dt)
        if v.agua <= 0:
            self._vc_cerrar_manguera(callar=True)
            self.app.son("error")
            self.decir(frase("frases_sin_agua"), True)
            return
        alcance = self._vc_manguera_alcance()
        for f in list(self.vc_fuegos):                           # los fuegos de la calle
            if math.hypot(f["x"] - v.x, f["y"] - v.y) < alcance:
                f["fuerza"] -= AJ("manguera_potencia") * dt
                if f["fuerza"] <= 0:
                    self.vc_apagar(f, por_ti=True)
        for o in self.vehiculos:                                 # los vehículos en llamas, antes de que revienten
            if o is v or o.muerto or o.ardiendo < 0 or o.dist(v.x, v.y) >= alcance:
                continue
            o.vc_agua = getattr(o, "vc_agua", 0.0) + dt
            if o.vc_agua >= AJ("manguera_coche"):
                o.ardiendo = -1.0
                if o.fuego is not None:
                    o.fuego.parar()
                    o.fuego = None
                o.salud = max(o.salud, 1.0)
                self.son("fuego_apagado", xy=(o.x, o.y), ref=8, maxd=120)
                self.j.stats["fuegos_apagados"] = self.j.stats.get("fuegos_apagados", 0) + 1
                self.decir(frase("frases_apagas_coche", vehiculo=o.nombre.lower()))
        t = self.trabajo                                         # el incendio del trabajo de bombero: con la manguera, el doble de rápido
        if t and t.get("tipo") == "bomberos" and t.get("lugar") is not None and self._dist(t["lugar"]) < alcance + (30 if self.cfg["bomberos_manguera"] else 12):      # el edificio que arde puede estar al fondo de la manzana (1.8.3)
            t["apagando"] = t.get("apagando", 0.0) + dt
        for p in self.personas:                                  # y quien pase por delante, empapado
            if p.muerto or getattr(p, "vc_mojado", False) or p.tipo in ("aliado", "perro") or p.dist(v.x, v.y) >= AJ("mojar_alcance"):
                continue
            p.vc_mojado = True
            self.son("salpicon", xy=(p.x, p.y), ref=6, maxd=60)
            if p.tipo == "policia":
                self.decir(frase("frases_mojar_agente"))
                if AJ("mojar_agente") > 0:
                    self.delito(AJ("mojar_agente"), tr("empapar a un agente con la manguera"))
            elif p.tipo == "civil":
                self.asustar(p, 6.0, callar=True)
                self.decir(frase("frases_mojar", nombre=p.nombre))

    # ================================================================ 4. la grúa
    # ------------------------------------------------------------- el margen y la guía de la X (1.8.5, issue 100)
    def x_margen(self):
        return margen_x(self.cfg)

    def x_parado_en(self, l, radio, vel=None):
        """¿Parado junto al lugar l? Con el margen de la opción: radio y velocidad de serie, agrandados."""
        m, mv = self.x_margen()
        v = self.j.veh
        vel = AJ("x_parado_vel") if vel is None else vel
        return self._dist(l) <= radio * m and (v is None or abs(v.vel) < vel * mv)

    def x_donde(self, x, y):
        """A cuántos metros y hacia dónde queda (x, y), mirado desde el vehículo: delante, detrás, a la izquierda..."""
        from . import mundo as M
        px, py = self.pos()
        d = math.hypot(x - px, y - py)
        if d < 1.5:
            return tr("dos pasos")                         # «está a dos pasos», también en las frases de la guía
        v = self.j.veh
        rumbo = v.rumbo if v is not None else self.frente()
        return f"{M.metros(d)}, {M.texto_relativo(M.norm180(M.rumbo_a(x - px, y - py) - rumbo))}"

    def x_guia(self, clave, x, y, sonido="baliza_destino", **kw):
        """La frase que dice dónde está lo que buscas, con un toque que suena hacia allí; nada sin la opción de la guía."""
        if not self.cfg["guia_x"]:
            return ""
        px, py = self.pos()
        d = math.hypot(x - px, y - py)
        if d > 0.5:
            r = min(d, AJ("x_baliza_metros")) / d                # hacia allí, a una distancia a la que se oye
            self.son(sonido, xy=(px + (x - px) * r, py + (y - py) * r), ref=6, maxd=80, cat="interfaz", vol=0.8)
        return frase(clave, donde=self.x_donde(x, y), **kw)

    # ------------------------------------------------------------- la grúa
    def _vc_enganchable(self, g, o):
        """¿Puede la grúa g enganchar el vehículo o? Aparcado, abandonado o parado en el tráfico; no uno pesado, ni otra grúa,
        ni el de una misión o un servicio, ni uno de la policía, de los bomberos, de la ambulancia o de tu chófer."""
        if o is g or o is self.j.veh or o.muerto or o.ardiendo >= 0 or getattr(o, "volando", False) or o.modelo.get("barco") or o.modelo.get("vuela"):
            return False
        if o.ia not in GRUA_IA or o.tag or abs(o.vel) > 0.5 or es_grua(o) or getattr(o, "remolcado_por", None) is not None:
            return False
        return clase_de(o.modelo)["id"] not in ("pesado", "tren", "tranvia")

    def _vc_al_alcance(self, g, o):
        m = self.x_margen()[0]
        if grado_x(self.cfg) == "estricto":                      # como antes: en la línea de la grúa, delante o detrás
            rad = math.radians(g.rumbo)
            sx, sy = math.sin(rad), math.cos(rad)
            a = (o.x - g.x) * sx + (o.y - g.y) * sy
            lat = abs((o.x - g.x) * sy - (o.y - g.y) * sx)
            return abs(a) <= AJ("grua_alcance") and lat < AJ("grua_lateral")
        return math.hypot(o.x - g.x, o.y - g.y) <= AJ("grua_alcance") * m      # a unos metros, en cualquier dirección

    def _vc_grua_servicio(self):
        """La X de servicio con la grúa: el coche se engancha solo, y la guía dice dónde está el coche o el destino."""
        t = self.trabajo
        texto = frase("frases_grua_servicio")
        l = t.get("lugar")
        if l is None or l.mapa != self.mundo.id:
            return self.decir(texto, True)
        guia = ""
        if t.get("fase") in ("recoger", "averia"):
            if not self.x_parado_en(l, 16, vel=1e9):
                o = t.get("objetivo")
                x, y = (o.x, o.y) if o is not None and not o.muerto else (l.x, l.y)
                guia = self.x_guia("frases_guia_recoger", x, y, sonido="aviso_coche")
        elif not self.x_parado_en(l, 18, vel=1e9):
            guia = self.x_guia("frases_guia_destino", l.x, l.y, lugar=l.nombre)
        self.decir(texto + (" " + guia if guia else ""), True)

    def vc_grua(self):
        """La X en una grúa: engancha un coche parado cerca (si hay varios, eliges cuál), o suelta el que lleva."""
        g = self.j.veh
        if self.en_servidor:
            self.app.son("error")
            return self.decir(tr("En un servidor la grúa no engancha coches: los vehículos de la calle los lleva el servidor."), True)
        if self.trabajo and self.trabajo.get("tipo") == "grua":
            return self._vc_grua_servicio()
        if getattr(g, "remolque", None) is not None:
            return self.vc_soltar()
        if abs(g.vel) > AJ("grua_vel") * self.x_margen()[1]:
            self.app.son("error")
            return self.decir(tr("Para la grúa para enganchar un coche."), True)
        todos = [o for o in self.vehiculos if self._vc_enganchable(g, o)]
        cand = sorted((o for o in todos if self._vc_al_alcance(g, o)), key=lambda o: o.dist(g.x, g.y))
        if not cand:
            self.app.son("error")
            cerca = [o for o in todos if o.dist(g.x, g.y) <= AJ("x_guia_metros")]
            if cerca and self.cfg["guia_x"]:
                o = min(cerca, key=lambda o: o.dist(g.x, g.y))
                return self.decir(self.x_guia("frases_grua_cerca", o.x, o.y, sonido="aviso_coche", vehiculo=o.nombre.lower()), True)
            if grado_x(self.cfg) == "estricto":
                return self.decir(frase("frases_sin_nada"), True)
            return self.decir(frase("frases_grua_ninguno", metros=int(round(AJ("grua_alcance") * self.x_margen()[0]))), True)
        if len(cand) == 1 or grado_x(self.cfg) == "estricto":
            return self.vc_enganchar(cand[0])
        self._vc_grua_lista(g, cand[:max(2, AJ.entero("grua_lista"))])

    def _vc_grua_lista(self, g, cand):
        """Varios coches al alcance: una lista corta, del más cercano al más lejano, con la distancia y el lado."""
        from .menus import Menu, Opcion
        app = self.app

        def elegir(o):
            def f():
                app.cerrar(m)
                if self.j.veh is not g or getattr(g, "remolque", None) is not None or o not in self.vehiculos or not self._vc_enganchable(g, o):
                    self.app.son("error")
                    return self.decir(tr("Ese coche ya no se puede enganchar."), True)
                self.vc_enganchar(o)
            return f
        ops = [Opcion(tr("{vehiculo}, a {donde}").format(vehiculo=o.nombre, donde=self.x_donde(o.x, o.y)), elegir(o), callado=True,
                      ayuda=tr("Lo enganchas con el cabrestante y la cadena. Si no es tuyo, es un delito; si va alguien dentro, se baja.")) for o in cand]
        ops.append(Opcion(tr("No enganchar ninguno"), lambda: app.cerrar(m), ayuda=tr("Cierra la lista sin enganchar nada. También sirve Escape.")))
        m = Menu(app, frase("frases_grua_lista", n=len(cand)), ops)
        app.abrir(m)
        return m

    def vc_enganchar(self, o):
        """Engancha o a la grúa en la que vas. Si va alguien dentro, se baja y protesta."""
        g = self.j.veh
        antes = ""
        if getattr(o, "ocupado", False):
            from . import caos
            sexo = random.choice("hm")
            q = caos._persona(self, o.x + 2, o.y + 2, sexo)
            q.estado, q.t_estado, q.bloque = "quieto", 12, None
            o.ocupado = False
            self.son_puerta(o, xy=(o.x, o.y))
            self.voz_persona(q, "grito", vol=1.0)
            antes = frase("frases_grua_protesta", quien=tr("la conductora") if sexo == "m" else tr("el conductor"), vehiculo=o.nombre.lower()) + " "
        if o.plaza is not None:                                  # deja de ser un coche de esa plaza: no vuelve a salir otro encima
            self.plazas_usadas.add(o.plaza)
            self.plazas_activas.pop(o.plaza, None)
            o.plaza = None
        if o.alarma is not None:
            o.alarma.parar()
            o.alarma = None
        o.ia, o.vel = "aparcado", 0.0
        o.remolcado_por = g
        g.remolque = o
        self.son("grua_cabrestante", xy=(o.x, o.y), vol=0.8)
        self.son("cadenas_grua", xy=(o.x, o.y), vol=0.8)
        self.decir(antes + frase("frases_enganchar", vehiculo=o.nombre.lower()), True)
        if not self.es_mio(o):
            o.robado = True
            if AJ("grua_delito") > 0:
                self.delito(AJ("grua_delito"), tr("llevarte un coche ajeno con la grúa"))

    def vc_soltar(self, hablar=True):
        g = self.j.veh
        o = getattr(g, "remolque", None) if g is not None else None
        if o is None:
            return
        g.remolque = None
        o.remolcado_por = None
        self._vc_poner_detras(g, o)
        self.son("cadenas_grua", xy=(o.x, o.y), vol=0.8, tono=0.9)
        nombre = o.nombre.lower()
        l = self.lugar_cercano(25)
        if l is not None and l.tipo == "desguace" and not self.es_mio(o):
            from . import desguace
            n = desguace.precio(self, o)
            if n > 0 and not desguace.cupo_lleno(self, l):
                self.quitar_vehiculo(o)
                desguace.apuntar_venta(self, l, o)
                self.j.stats["vendidos"] += 1
                self.decir(frase("frases_desguace", vehiculo=nombre, euros=n), True)
                self.dar_dinero(n)
                return
            self.decir((desguace.frase_lleno() if n > 0 else desguace.por_que_no(o)), True)
            return
        from . import talleres
        if l is not None and (l.tipo == "taller" or talleres.es_taller(self, l)):
            if self.es_mio(o):                                   # el tuyo, averiado o no: se repara entrando a pie (menus_lugar._taller)
                o.dejado_en = l.id
                return self.decir(frase("frases_taller_tuyo", vehiculo=nombre) + " "
                                  + tr("Bájate de la grúa y entra a pie en el taller: lo tienen en la puerta para repararlo."), True)
            if talleres.activo(self) and talleres.es_mio(self, l):      # a tu taller: entra en la cola de tu próximo turno, como con el servicio de grúa
                self.quitar_vehiculo(o)
                self.tal_mio(l)["cola"].append(random.choice(talleres.AVERIAS)["id"])
                return self.decir(talleres.AJ.frase("frases_auxilio_tuyo", coche=nombre), True)
            if l.tipo != "taller":
                return self.decir(frase("frases_soltar", vehiculo=nombre), True) if hablar else None
            self.quitar_vehiculo(o)
            n = int(AJ("grua_taller"))
            self.decir(frase("frases_taller", vehiculo=nombre, euros=n), True)
            if n > 0:
                self.dar_dinero(n)
            return
        if hablar:
            self.decir(frase("frases_soltar", vehiculo=nombre), True)

    def vc_dejado_en(self, l, radio=30):
        """Tu vehículo que dejaste con la grúa en la puerta del taller l, si sigue allí."""
        return next((v for v in self.vehiculos if getattr(v, "dejado_en", None) == l.id and not v.muerto and v.ardiendo < 0
                     and v is not self.j.veh and getattr(v, "remolcado_por", None) is None and v.dist(l.x, l.y) < radio), None)

    def _vc_poner_detras(self, g, o):
        rad = math.radians(g.rumbo)
        dist = AJ("grua_distancia")
        o.x, o.y = g.x - math.sin(rad) * dist, g.y - math.cos(rad) * dist
        o.rumbo, o.dir, o.vel = g.rumbo, g.dir, 0.0

    def _vc_remolque_paso(self, dt):
        for g in self.vehiculos:
            o = getattr(g, "remolque", None)
            if o is None:
                continue
            if g.muerto or o.muerto or o not in self.vehiculos:
                g.remolque = None
                o.remolcado_por = None
                continue
            self._vc_poner_detras(g, o)
            tope = g.modelo["vel_max"] * AJ("grua_vel_factor")
            if g.vel > tope:
                g.vel = tope

    def vc_tecla_x(self):
        """La X al volante: la manguera en un camión de bomberos, el gancho en una grúa, la camilla en una ambulancia y la carga en tu obra."""
        v = self.j.veh
        if es_manguera(v):
            self.vc_alternar_manguera()
        elif es_grua(v):
            self.vc_grua()
        elif v is not None and (v.modelo.get("trabajo") == "ambulancia" or v.modelo.get("id") == "ambulancia"):
            self.camilla_x()                                     # la camilla de la ambulancia (trabajos.py, 1.8.3)
        elif not self.sis.descarga_obra.con_la_x(v):             # los materiales, en tu obra (descarga_obra.py, 1.8.9)
            self.decir(tr("Al volante, la X abre la manguera de un camión de bomberos, engancha o suelta un coche con una grúa, despliega y recoge la camilla de una ambulancia "
                          "y, con materiales cargados, los descarga junto a tu obra."), True)

    # ================================================================ el coche atropella a un peatón
    @staticmethod
    def _vc_metros_txt(recorrido):
        return tr("{n} metros").format(n=max(1, int(round(recorrido)))) if recorrido >= 0.5 else tr("pocos metros")

    @staticmethod
    def _vc_lista(nombres):
        if len(nombres) <= 1:
            return nombres[0] if nombres else ""
        return tr("{a} y {b}").format(a=", ".join(nombres[:-1]), b=nombres[-1])

    def _vc_botin_atropello_txt(self, nombres, muerto):
        if nombres:
            return AJ.frase("frases_botin_suelo", lista=self._vc_lista(nombres))
        return AJ.frase("frases_sin_botin") if muerto else ""

    def vc_atropellar(self, v, p):
        """El vehículo del jugador arrolla a un peatón: daño según su masa, lo lanza y deja en el sitio heridos, muertos y lo que llevaban."""
        vel = abs(v.vel)
        if p.muerto or vel <= AJ("vel_minima") or p.tipo in ("aliado", "perro") or self.t < getattr(p, "atrop_t", 0.0):
            return False
        cl = clase_de(v.modelo)
        dano = max(AJ("dano_min"), vel * cl["dano_ms"])
        if p.tipo == "perro_policia":
            self.son("golpe", xy=(p.x, p.y))
            self.danar_persona(p, dano, atropello=True)
            v.vel *= AJ("atropello_frena")
            return True
        p.atrop_t = self.t + 0.8
        ox, oy = p.x, p.y
        metros = max(AJ("vuelo_min"), min(AJ("vuelo_max"), AJ("vuelo_min") + vel * AJ("vuelo_por_vel")))
        rad = math.radians(v.rumbo)
        if getattr(p, "pe_id", None) is None and getattr(p, "po_id", None) is None:
            for k in (1.0, 0.5):
                nx, ny = ox + math.sin(rad) * metros * k, oy + math.cos(rad) * metros * k
                if self.mundo.transitable(nx, ny):
                    p.x, p.y = nx, ny
                    break
        recorrido = math.hypot(p.x - ox, p.y - oy)
        self.son("golpe", xy=(p.x, p.y), tono=0.82 if cl["masa"] >= 5000 else 1.0)
        self.danar_persona(p, dano, atropello=True)
        if getattr(p, "inofensivo", False) or getattr(p, "deportivo", False):
            v.vel *= AJ("atropello_frena")
            return True
        if p.muerto:
            p.queda = True
            botin = self._vc_botin_atropello_txt(getattr(p, "vc_botin", None) or [], muerto=True)
            self.decir(AJ.frase("frases_atropello_muerto", metros=self._vc_metros_txt(recorrido), botin=botin))
        elif not (getattr(p, "ko", 0) > 0 or getattr(p, "reducido", False)) and p.estado not in ("rendido", "rinde"):
            p.atrop_tras = p.estado
            p.estado = "atropellado"
            p.atrop_suelo = max(AJ("suelo_min"), min(AJ("suelo_max"), AJ("suelo_min") + dano * AJ("suelo_por_dano")))
            p.t_gemido = self.t + AJ("gemido_cada")
            if p.tipo == "civil":
                p.hostil = False
            self.aviso_ambulancia(p.x, p.y)
            self.vc_botin_atropello(p, AJ("botin_herido_pct") / 100.0)
            botin = self._vc_botin_atropello_txt(getattr(p, "vc_botin", None) or [], muerto=False)
            self.decir(AJ.frase("frases_atropello_herido", metros=self._vc_metros_txt(recorrido), botin=botin))
        v.vel *= AJ("atropello_frena")
        return True

    def vc_botin_atropello(self, p, factor=1.0):
        """Lo que llevaba encima al darle el coche: la cartera y algún objeto de valor saltan al suelo."""
        nombres = []
        if getattr(p, "inofensivo", False) or getattr(p, "deportivo", False):
            p.vc_botin = nombres
            return nombres
        x, y = p.x, p.y
        if random.random() * 100 < AJ("botin_dinero_pct") * factor:
            ox, oy = self.mundo.punto_libre(x + random.uniform(-1.2, 1.2), y + random.uniform(-1.2, 1.2))
            o = Objeto("dinero", tr("Dinero en el suelo"), ox, oy)
            o.valor = random.randint(AJ.entero("botin_dinero_min"), AJ.entero("botin_dinero_max"))
            o.tag = "botin"
            self.objetos.append(o)
            nombres.append(tr("una cartera con {n} euros").format(n=o.valor))
        if not getattr(self, "en_servidor", False) and p.tipo != "policia" and random.random() * 100 < AJ("botin_objeto_pct") * factor:
            cosa = mochila.de("caido", epocas.actual(self))
            if cosa is not None:
                ox, oy = self.mundo.punto_libre(x + random.uniform(-1.2, 1.2), y + random.uniform(-1.2, 1.2))
                if self.moc_soltar(ox, oy, cosa["id"], True) is not None:
                    nombres.append(cosa["nombre"])
        p.vc_botin = nombres
        return nombres

    def vc_atropellado_paso(self, p, dt):
        """Un atropellado que sigue vivo se queda en el suelo un rato; luego se levanta y huye o vuelve a atacar."""
        if p.muerto:
            p.atrop_suelo = 0.0
            return False
        t = getattr(p, "atrop_suelo", 0.0)
        if t <= 0.0:
            return False
        p.atrop_suelo = t - dt
        px, py = self.pos()
        if p.dist(px, py) <= AJ("gemido_metros") and self.t >= getattr(p, "t_gemido", 0.0):
            p.t_gemido = self.t + AJ("gemido_cada")
            self.voz_persona(p, "dolor", vol=0.7)
        if p.atrop_suelo > 0.0:
            return True
        p.atrop_suelo = 0.0
        p.estado = getattr(p, "atrop_tras", "huye")
        if p.tipo == "civil":
            p.estado = "huye"
            p.t_estado = max(6.0, float(getattr(p, "t_estado", 0.0)))
        if p.dist(px, py) <= AJ("levanta_metros"):
            self.decir(AJ.frase("frases_herido_se_levanta"))
        return False

    def vc_poblar_persona(self, p, d):
        """Al poblar: ¿toca retirar a esta persona? Los muertos de un atropello reciente se quedan más tiempo y de más lejos."""
        if p.muerto and getattr(p, "queda", False):
            return d > AJ("escena_metros") or self.t - p.t_estado > AJ("escena_seg")
        return d > 110 or (p.muerto and (d > 50 or self.t - p.t_estado > 25))

    # ================================================================ cada fotograma
    def actualizar_vehiculos_calle(self, dt):
        self._vc_lesion_paso(dt)
        if self.transicion:
            return
        self._vc_fuegos_paso(dt)
        self._vc_bomberos_paso(dt)
        self._vc_manguera_paso(dt)
        self._vc_remolque_paso(dt)
        self._vc_aviso_pie()
