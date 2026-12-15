"""Las ventanillas del vehículo (1.8.5, foro 976).

Con Mayúsculas P, al volante, subes o bajas las ventanillas, con su sonido y su aviso. De serie van subidas. Solo en los
vehículos que las tienen: no en motos, bicicletas, barcos, el descapotable ni los aparatos que vuelan.

- Subidas, la calle se oye amortiguada: el tráfico, las voces, los disparos y la lluvia. Cuánto, en la opción
  «ventanillas_amortiguar»; con las ventanillas bajadas, la calle entra tal cual.
- Con las lunas tintadas (una mejora del taller) y las ventanillas subidas, no se te ve la cara: los pandilleros no te
  reconocen hasta tenerte casi encima, y un agente no ve que conduces sin carné.
- Bajadas y casi parado, la J habla con la persona que está junto al coche (en un vehículo sin trabajo): negociar, pedir
  un favor, preguntar... como a pie. Y parado con la ventanilla bajada oyes lo que hablan los de al lado: a veces, un
  rumor o una pista.
- Con «realista» (lo de serie), además:
  - En la calle de una banda, despacio y con las ventanillas subidas (de noche, o con las lunas tintadas), un
    pandillero te exige que las bajes para verte la cara. Si las bajas, te miran y, si no tienen nada contra ti, te
    dejan pasar. Si no, o si te vas sin hacerle caso, creen que eres de una banda rival y abren fuego contra el coche,
    a veces con armas pesadas.
  - De vez en cuando, un control policial: un agente da con los nudillos en el cristal y pide que pares y bajes la
    ventanilla para identificarte. Si lo haces, te identifica (sin carné, es delito). Si no, saltarte el control
    también lo es, y te buscan.
- Con «sencillo», solo subir y bajar, el sonido, la cara tapada, hablar y escuchar. Con «no», como antes.

Subsistema p.sis.ventanillas. El estado de cada vehículo va en el propio vehículo (v.ventanillas: True si van bajadas).
Escucha «tiempo». Los números y las frases están en los datos (vida_cotidiana.json, sección ventanillas) y en el editor.
"""
import math
import random

from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ventanillas", {
    "banda_ve_tintado": 7, "exige_metros": 16, "exige_kmh": 25, "exige_pct": 40, "exige_segundos": 8, "exige_espera": 120,
    "exige_radio_fuego": 45, "exige_pesada_pct": 35, "control_cada": 150, "control_pct": 6, "control_segundos": 15,
    "control_delito": 2, "hablar_kmh": 4, "escucha_cada": 45, "escucha_pct": 35, "escucha_metros": 9,
    "amortiguar_poco": 0.4, "amortiguar_normal": 0.7, "amortiguar_mucho": 1.0,
}, {
    "armas_pesadas": ["subfusil", "fusil", "escopeta_combate"],
    "frases_baja": [tr("Bajas las ventanillas.")],
    "frases_sube": [tr("Subes las ventanillas.")],
    "frases_sin": [tr("Este vehículo no tiene ventanillas que subir o bajar.")],
    "frases_disparo_cerrada": [tr("Bajas la ventanilla para poder disparar. Vuelve a pulsar para disparar.")],
    "frases_exige": [tr("Un pandillero de {banda} se te planta delante y golpea el capó: «¡Baja la ventanilla, que te veamos la cara!»"),
                     tr("Dos de {banda} te cortan el paso. Uno se agacha junto al cristal: «Esto es nuestro. Baja la ventanilla o lo lamentas.»")],
    "frases_exige_ok": [tr("Bajas la ventanilla. Te miran de arriba abajo, se miran entre ellos y se apartan: puedes pasar.")],
    "frases_exige_fuego": [tr("No bajas la ventanilla. «¡Son de los otros!», grita uno. ¡Abren fuego contra el coche!")],
    "frases_exige_pesada": [tr("Uno de ellos saca {arma}.")],
    "frases_control": [tr("Control policial. Un agente da con los nudillos en el cristal: «Detenga el vehículo y baje la ventanilla, por favor.»")],
    "frases_control_ok": [tr("El agente mira tu cara y tus papeles. «Todo en orden. Puede seguir.»")],
    "frases_control_sin_carne": [tr("El agente mira tus papeles: no tienes carné.")],
    "frases_control_huye": [tr("Te saltas el control policial. El agente da el aviso por radio.")],
    "frases_escucha": [tr("Por la ventanilla oyes a los de al lado: «{texto}»")],
    "frases_hablar_lejos": [tr("Junto al coche no hay nadie con quien hablar.")],
}, cero=("exige_pct", "exige_pesada_pct", "control_pct", "escucha_pct"))

MODOS = ("realista", "sencillo", "no")
AMORTIGUAR = ("no", "poco", "normal", "mucho")


def modo(p):
    v = p.cfg["ventanillas"]
    return v if v in MODOS else "realista"


def con_ventanillas(v):
    """¿Tiene ventanillas este vehículo? No las motos, las bicicletas, los barcos, el descapotable ni lo que vuela."""
    from .motos import dos_ruedas
    if v is None:
        return False
    m = v.modelo
    return not (dos_ruedas(m) or m.get("barco") or m.get("vuela") or m.get("id") == "descapotable")


def tiene(p):
    """¿Puedes subir o bajar ahora las ventanillas? (el menú de acciones del mando)"""
    return modo(p) != "no" and con_ventanillas(p.j.veh)


def bajadas(v):
    return bool(getattr(v, "ventanillas", False))


def a_dict(v, d):
    """Con el vehículo se guarda cómo llevas las ventanillas: siguen igual al aparcarlo, al cambiar de localidad o al cargar."""
    if bajadas(v):
        d["ventanillas"] = True
    return d


def de_dict(v, d):
    v.ventanillas = d.get("ventanillas") is True


def tintado(v):
    from . import sistemas
    return v is not None and sistemas.nivel_efecto(v, "tintados") > 0


def oculto(p):
    """¿Va tu cara tapada? En un vehículo con las lunas tintadas y las ventanillas subidas."""
    v = getattr(p.j, "veh", None)
    return modo(p) != "no" and con_ventanillas(v) and tintado(v) and not bajadas(v)


def ve_banda(p, d):
    """¿Te ve un pandillero a d metros? Con la cara tapada, solo casi encima."""
    return not oculto(p) or d <= AJ("banda_ve_tintado")


def _kmh(v):
    return abs(getattr(v, "vel", 0.0)) * 3.6


@registrar
class Ventanillas(Subsistema):
    nombre = "ventanillas"

    def __init__(self, p):
        super().__init__(p)
        self.exige = None            # {"q": pandillero, "t": segundos que quedan}
        self.control = None          # {"t": segundos que quedan}
        self.t_exige = 0.0
        self.t_control = AJ("control_cada")
        self.t_escucha = AJ("escucha_cada")

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    # ------------------------------------------------------------------ la tecla
    def tecla(self):
        """Mayúsculas P al volante. Devuelve True si la ha usado (vas en un vehículo y la mecánica está puesta)."""
        p = self.p
        v = p.j.veh
        if v is None or modo(p) == "no":
            return False
        if not con_ventanillas(v):
            p.son("error", cat="interfaz")
            p.decir(AJ.frase("frases_sin"), True)
            return True
        self.alternar(v)
        return True

    def alternar(self, v):
        p = self.p
        v.ventanillas = not bajadas(v)
        p.son("ventanilla_baja" if v.ventanillas else "ventanilla_sube", vol=0.7)
        p.decir(AJ.frase("frases_baja" if v.ventanillas else "frases_sube"), True)
        if v.ventanillas and self.exige is not None:
            self._exige_ok()

    def antes_de_disparar(self):
        """combate.atacar, desde un vehículo con ventanillas: no se dispara a través del cristal (1.8.6, foro 1073). Con realista,
        la primera pulsación baja la ventanilla y la siguiente dispara; con sencillo, la baja y dispara a la vez. True si puede disparar."""
        p = self.p
        v = p.j.veh
        if v is None or modo(p) == "no" or not con_ventanillas(v) or bajadas(v):
            return True
        if modo(p) == "sencillo":
            self.alternar(v)
            return True
        v.ventanillas = True
        p.son("ventanilla_baja", vol=0.7)
        p.decir(AJ.frase("frases_disparo_cerrada"), True)
        if self.exige is not None:
            self._exige_ok()
        return False

    # ------------------------------------------------------------------ hablar por la ventanilla
    def hablar(self):
        """La J al volante: con la ventanilla bajada y casi parado, hablar con quien está junto al coche. True si lo ha hecho."""
        p = self.p
        v = p.j.veh
        if (modo(p) == "no" or not con_ventanillas(v) or not bajadas(v) or v.modelo.get("trabajo") or p.trabajo
                or _kmh(v) > AJ("hablar_kmh") or p.de_servicio()):
            return False
        from .charla import AL_LADO_HABLAR
        cerca = [q for q in p.personas if q.tipo == "civil" and not q.muerto and not q.hostil and q.dist(v.x, v.y) < AL_LADO_HABLAR + 1.5]
        if not cerca:
            p.decir(AJ.frase("frases_hablar_lejos"), True)
            return True
        from . import menus_charla
        menus_charla.conversar(p, min(cerca, key=lambda q: q.dist(v.x, v.y)))
        return True

    # ------------------------------------------------------------------ cada vuelta
    def _al_tiempo(self, minutos, dt=0.0):
        p = self.p
        v = p.j.veh
        activo = modo(p) != "no" and con_ventanillas(v) and not getattr(p, "en_servidor", False)
        mez = getattr(p, "mez", None)
        if mez is not None:
            grado = p.cfg["ventanillas_amortiguar"]
            mez.cabina = AJ("amortiguar_" + grado) if activo and not bajadas(v) and grado in AMORTIGUAR[1:] else 0.0
        if not activo or dt <= 0:
            self.exige = self.control = None
            return
        self.t_exige = max(0.0, self.t_exige - dt)
        if bajadas(v):
            self._escuchar(v, dt)
        if modo(p) != "realista":
            return
        if self.exige is not None:
            self._exige_paso(v, dt)
        elif self.t_exige <= 0:
            self._exige_empieza(v)
        if self.control is not None:
            self._control_paso(v, dt)
        else:
            self.t_control -= dt
            if self.t_control <= 0:
                self.t_control = AJ("control_cada")
                self._control_empieza(v)

    def _escuchar(self, v, dt):
        p = self.p
        if _kmh(v) > 2:
            return
        self.t_escucha -= dt
        if self.t_escucha > 0:
            return
        self.t_escucha = AJ("escucha_cada")
        gente = [q for q in p.personas if q.tipo == "civil" and not q.muerto and q.dist(v.x, v.y) < AJ("escucha_metros")]
        if len(gente) < 1 or random.random() * 100 >= AJ("escucha_pct"):
            return
        try:
            texto = p.rumor()
        except Exception:
            texto = ""
        if texto:
            p.son("murmullo", xy=(gente[0].x, gente[0].y), vol=0.5)
            p.decir(AJ.frase("frases_escucha", texto=texto.rstrip(".")))

    # ------------------------------------------------------------------ la banda que exige bajar la ventanilla
    def _exige_empieza(self, v):
        p = self.p
        if bajadas(v) or _kmh(v) > AJ("exige_kmh") or p.mision or not (tintado(v) or p.es_noche()):
            return
        self.t_exige = 2.0                                       # se mira cada dos segundos
        cerca = [q for q in p.personas if q.tipo == "banda" and not q.muerto and not getattr(q, "avisado", False)
                 and q.dist(v.x, v.y) < AJ("exige_metros")]
        if not cerca:
            return
        q = min(cerca, key=lambda q: q.dist(v.x, v.y))
        banda = getattr(q, "banda", None) or tr("Los Calaveras")
        if p.rep_banda(banda) >= 30 or random.random() * 100 >= AJ("exige_pct"):
            self.t_exige = AJ("exige_espera")
            return
        self.exige = {"q": q, "t": AJ("exige_segundos"), "banda": banda}
        p.son("golpe_chapa", xy=(q.x, q.y), vol=0.6)
        p.decir(AJ.frase("frases_exige", banda=banda), True)

    def _exige_paso(self, v, dt):
        e = self.exige
        q = e["q"]
        e["t"] -= dt
        if q.muerto:
            self.exige = None
            return
        if e["t"] <= 0 or q.dist(v.x, v.y) > AJ("exige_metros") * 2.2:
            self._exige_fuego(q, v)

    def _exige_ok(self):
        p = self.p
        e, self.exige = self.exige, None
        v = p.j.veh
        for o in p.personas:                                     # te han visto la cara: te dejan pasar mientras no les toques
            if v is not None and o.tipo == "banda" and not o.muerto and o.dist(v.x, v.y) < AJ("exige_radio_fuego")                     and getattr(o, "banda", None) == e.get("banda") and o.estado != "ataca":
                o.avisado, o.hostil = True, False
        self.t_exige = AJ("exige_espera")
        p.decir(AJ.frase("frases_exige_ok"))

    def _exige_fuego(self, q, v):
        p = self.p
        self.exige = None
        self.t_exige = AJ("exige_espera")
        t = AJ.frase("frases_exige_fuego")
        pesadas = [a for a in AJ.lista("armas_pesadas") if a in p.armas_d]
        for o in p.personas:
            if o.tipo == "banda" and not o.muerto and o.dist(v.x, v.y) < AJ("exige_radio_fuego"):
                o.hostil, o.avisado, o.estado, o.activo = True, True, "ataca", True
        if pesadas and random.random() * 100 < AJ("exige_pesada_pct"):
            q.arma = random.choice(pesadas)
            t += " " + AJ.frase("frases_exige_pesada", arma=p.armas_d[q.arma]["nombre"].lower())
        p.son("grito", xy=(q.x, q.y), vol=0.6, tono=0.8)
        p.decir(t, True)

    # ------------------------------------------------------------------ el control policial
    def _control_empieza(self, v):
        p = self.p
        if (p.cfg["sin_policia"] or p.mision or p.trabajo or p.j.estrellas or _kmh(v) < 5 or p.mundo.tipo == "mar"
                or p.de_servicio() or random.random() * 100 >= AJ("control_pct")):
            return
        self.control = {"t": AJ("control_segundos")}
        p.son("ventanilla", vol=0.8)
        p.decir(AJ.frase("frases_control"), True)

    def _control_paso(self, v, dt):
        p = self.p
        c = self.control
        c["t"] -= dt
        if bajadas(v) and _kmh(v) < 2:
            self.control = None
            if getattr(p.j, "carne_puntos", 1) <= 0 and p.normas_activas():
                p.decir(AJ.frase("frases_control_sin_carne"), True)
                p.delito(2, tr("Un agente te reconoce: conduces sin carné."), siempre=True)
            else:
                p.son("menu_ok", cat="interfaz", vol=0.4)
                p.decir(AJ.frase("frases_control_ok"), True)
        elif c["t"] <= 0:
            self.control = None
            p.decir(AJ.frase("frases_control_huye"), True)
            p.delito(AJ("control_delito"), tr("saltarte un control policial"), siempre=True)


def opciones(lista_p, D):
    """Las opciones, en Movimiento y conducción (menus_opciones.py)."""
    return [
        lista_p("ventanillas", tr("Las ventanillas del vehículo"),
                {"realista": tr("realista"), "sencillo": tr("sencillo"), "no": tr("no, como antes")},
                tr("Con Mayúsculas P, al volante, subes o bajas las ventanillas, con su sonido. Van subidas de serie. Subidas, la calle se oye amortiguada; "
                   "con las lunas tintadas, una mejora del taller, además no se te ve la cara: las bandas no te reconocen hasta tenerte casi encima. Bajadas y casi parado, "
                   "la J habla con quien está junto al coche, y parado oyes lo que hablan los de al lado. Con realista, que es lo de serie, además, en la calle de una banda, "
                   "despacio y con las ventanillas subidas, de noche o con las lunas tintadas, te pueden exigir que las bajes: si no lo haces, disparan contra el coche. "
                   "Y de vez en cuando hay un control policial en el que tienes que parar y bajar la ventanilla: si te lo saltas, te buscan. Para disparar desde el "
                   "vehículo, la ventanilla tiene que ir bajada: si está subida, Control la baja primero y el siguiente Control dispara. Con sencillo, sin las exigencias de las bandas ni los controles, y la ventanilla baja sola al "
                   "disparar. Con no, como antes. Cámbialo con las flechas izquierda y derecha. Con el mando, en el menú de acciones.")),
        lista_p("ventanillas_amortiguar", tr("Con las ventanillas subidas, la calle se oye"),
                {"normal": tr("amortiguada"), "poco": tr("un poco amortiguada"), "mucho": tr("muy amortiguada"), "no": tr("igual, sin amortiguar")},
                tr("Dentro del vehículo con las ventanillas subidas, el tráfico, las voces, los disparos y la lluvia suenan apagados, como desde dentro. Amortiguada es lo de serie. "
                   "Con las ventanillas bajadas, la calle entra tal cual. Tu motor, la radio y los avisos del juego suenan siempre igual."),
                depende=D("ventanillas", cuando=lambda c: c["ventanillas"] != "no")),
    ]
