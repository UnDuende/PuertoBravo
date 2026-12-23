"""Más cosas que pasan al conducir el tren y el tranvía (ferrocarril.py): la niebla, las obras en la vía, alguien en un
paso a nivel y una pelea a bordo. Los animales, el mareo, la señal averiada y el retraso siguen en la cabina.

Cada una se avisa con tiempo, dice qué hacer y se juega de oído, con las mismas teclas de siempre:

- Niebla: un trozo de vía con un límite más bajo, donde lo que viene se avisa más tarde. Se toca la bocina al entrar.
- Obras: un trozo con un límite muy bajo; antes hay que tocar la bocina para que los obreros se aparten.
- Alguien en un paso a nivel: con la bocina suele apartarse; si no puede, hay que parar y darle un momento. Si no frenas,
  se aparta en el último segundo y es una falta grave. Nunca muere nadie.
- Pelea a bordo: pides calma por megafonía con la A, que a veces basta, o avisas con Inicio y la policía espera en la
  parada siguiente. Si no haces nada, alguien tira del freno de alarma.

El horario ya cuenta con los límites de la niebla y de las obras. Cuántas cosas pasan lo dice la opción tren_sucesos, y
tren_sucesos_graves quita la gente en la vía y las peleas. Los números y las frases comunes, en ajuste_sucesos_tren
(data/datos/ferrocarril.json); cada suceso, en sucesos_tren. No importa la cabina: la recibe.
"""
import pygame

from .ajustes import Ajustes
from .i18n import tr

AJS = Ajustes("ajuste_sucesos_tren", {
    "pocos_max": 1, "pocos_prob": 30, "muchos_max": 5, "muchos_prob": 85, "separacion_m": 300, "parada_lejos_m": 700, "parada_lejos_tranvia_m": 45,
    "niebla_limite": 60, "niebla_limite_tranvia": 25, "niebla_largo": 1200, "niebla_largo_tranvia": 150, "niebla_aviso": 0.6, "niebla_resta": 5,
    "obras_limite": 35, "obras_limite_tranvia": 15, "obras_largo": 250, "obras_largo_tranvia": 40, "obras_multa": 80,
    "persona_aparta_pct": 65, "persona_espera_s": 6, "persona_oye_m": 900, "persona_vel": 10, "persona_multa": 200,
    "pelea_s": 45, "pelea_calma_pct": 50,
    "vol_niebla": 0.5, "vol_obras": 0.6, "vol_pelea": 0.45,
}, {
    "frases_niebla_sin": [tr("Has entrado en la niebla sin tocar la bocina: en la vía no te oía nadie.")],
    "frases_niebla_fin": [tr("Sales de la niebla.")],
    "frases_obras_aparta": [tr("Los obreros se apartan de la vía y te hacen señas de que pases despacio.")],
    "frases_obras_sin": [tr("Los obreros saltan a un lado: nadie les ha avisado con la bocina.")],
    "frases_obras_fin": [tr("Dejas atrás las obras.")],
    "frases_mando_pelea": [tr("Recibido. La policía sube en {estacion}; sigue hasta allí.")],
}, cero=("pocos_max", "pocos_prob", "muchos_max", "muchos_prob", "separacion_m", "parada_lejos_m", "parada_lejos_tranvia_m", "niebla_resta", "obras_multa", "persona_aparta_pct",
         "persona_multa", "pelea_calma_pct", "vol_niebla", "vol_obras", "vol_pelea"))

TIPOS = ("niebla", "obras", "persona_paso", "pelea")
GRAVES = ("persona_paso", "pelea")
CON_SITIO = ("niebla", "obras", "persona_paso")          # los que ocupan un trozo de vía
CUANTOS = ("normal", "pocos", "muchos", "no")
INTENTOS = 12


# ====================================================================== el sorteo
def cuantos(cfg, maximo, prob):
    """(cuántos como mucho, en qué tanto por ciento cada uno) según la opción."""
    v = cfg["tren_sucesos"]
    if v == "no":
        return 0, 0
    if v in ("pocos", "muchos"):
        return AJS.entero(v + "_max"), AJS(v + "_prob")
    return maximo, prob


def vale(x, cfg, con_viajeros):
    """¿Puede salir este suceso con las opciones puestas y en este servicio?"""
    if x["tipo"] in GRAVES and not cfg["tren_sucesos_graves"]:
        return False
    return x["tipo"] != "pelea" or con_viajeros


def _sitio(e):
    """El trozo de vía de un suceso ya sorteado, de donde se avisa a donde acaba."""
    return e["s"], e.get("fin", e.get("s_obs", e["s"]))


def preparar(e, R, out, rng):
    """Le busca sitio en la vía a uno de estos sucesos, con varios intentos. False si no cabe: ese no sale."""
    for _ in range(INTENTOS):
        if _colocar(e, R, out, rng):
            return True
        e["s"] = rng.uniform(0.1, 0.85) * R["largo"]
    return False


def _colocar(e, R, out, rng):
    x, tipo, tranvia = e["def"], e["tipo"], R["tranvia"]
    if tipo == "pelea":
        return any(st["para"] and st["s"] > e["s"] for st in R["paradas"][1:])
    if tipo == "persona_paso":
        pn = next((pn for pn in R["pasos"] if pn["s"] > e["s"]), None)
        if pn is None:                                           # sin ninguno por delante, uno más en la vía
            pn = {"s": e["s"], "nombre": str(x.get("paso") or tr("el camino viejo")), "bocina": False, "avisos": set(), "pasado": False}
        a = b = pn["s"]
    else:
        clave = tipo + "_largo" + ("_tranvia" if tranvia else "")
        a = e["s"]
        b = a + AJS(clave)
    lejos, sep = AJS("parada_lejos_tranvia_m" if tranvia else "parada_lejos_m"), AJS("separacion_m") * (0.2 if tranvia else 1.0)
    if a < lejos or b > R["largo"] - lejos or any(a - lejos < st["s"] < b + lejos for st in R["paradas"]):
        return False
    if any(a - sep < fin and b + sep > ini for ini, fin in (_sitio(o) for o in out if o["tipo"] in CON_SITIO + ("animal",))):
        return False
    e.update(s=a, fin=b)
    if tipo == "persona_paso":
        e["paso"] = pn
        e["quien"] = rng.choice([str(q) for q in x.get("quienes") or [] if str(q).strip()] or [tr("alguien")])
        if pn not in R["pasos"]:
            R["pasos"] = sorted(R["pasos"] + [pn], key=lambda q: q["s"])
    else:
        R["zonas"].append((a, b, AJS(tipo + "_limite" + ("_tranvia" if tranvia else "")), tipo))
        e["bocina"] = False
    return True


# ====================================================================== en marcha
class Vivos:
    """Los sucesos de este módulo durante el trayecto. La cabina (c) lo llama en cada momento y en cada tecla."""

    def __init__(self, c):
        self.c = c
        self.bucles = {}                 # {id del suceso: canal}

    def mios(self, *tipos):
        return [e for e in self.c.sucesos if e["tipo"] in (tipos or TIPOS) and e["estado"] != "ido"]

    def _frase(self, e, clave, serie, **huecos):
        lista = [str(f) for f in e["def"].get(clave) or [] if str(f).strip()]
        texto = self.c.rng.choice(lista) if lista else serie
        for k, v in huecos.items():
            texto = texto.replace("{" + k + "}", str(v))
        return texto

    def _suena(self, e, vol, serie):
        """El sonido seguido de un suceso: se pone, se le da volumen y, sin él, se quita."""
        canal = self.bucles.get(id(e))
        if vol <= 0:
            if canal is not None:
                canal.parar()
                del self.bucles[id(e)]
            return
        if canal is None:
            canal = self.bucles[id(e)] = self.c.app.son(str(e["def"].get("sonido") or serie), bucle=True, vol=0.0)
        canal.volumen(vol)

    def callar(self):
        for canal in self.bucles.values():
            canal.parar()
        self.bucles = {}

    # ------------------------------------------------------------- lo que pregunta la cabina
    def factor_aviso(self, s):
        """Lo que baja la distancia de aviso de algo que está en ese punto: en la niebla se ve más tarde."""
        return AJS("niebla_aviso") if any(e["s"] <= s <= e["fin"] for e in self.mios("niebla")) else 1.0

    def delante(self):
        """[(metros, qué es)] de lo que ya se ha avisado y sigue por delante."""
        out = []
        for e in self.mios(*CON_SITIO):
            d = e["s"] - self.c.s
            if e["estado"] != "espera" and d > 0:
                out.append((d, tr("niebla") if e["tipo"] == "niebla" else tr("obras en la vía") if e["tipo"] == "obras" else
                            tr("{quien} en el paso a nivel").format(quien=e["quien"])))
        return out

    def _distancia_aviso(self):
        """A cuántos metros se avisa: lo de siempre o, si vas deprisa con algo pesado, lo que hace falta para parar."""
        c = self.c
        return max(c.aviso * 1.15, c.v * c.v / (2.0 * c.mod["freno"] * 0.8) + c.v * 5.0)

    # ------------------------------------------------------------- cada momento
    def actualizar(self, dt):
        for e in self.mios():
            if e["tipo"] == "persona_paso":
                self._persona(e, dt)
            elif e["tipo"] == "pelea":
                self._pelea(e, dt)
            else:
                self._zona(e)

    def _zona(self, e):
        c, niebla = self.c, e["tipo"] == "niebla"
        d = e["s"] - c.s
        if e["estado"] == "espera" and d <= self._distancia_aviso():
            e["estado"] = "dicho"
            serie = tr("Niebla en la vía a {distancia}: límite {limite}.") if niebla else tr("Obras en la vía a {distancia}: límite {limite}.")
            limite = AJS.entero(e["tipo"] + "_limite" + ("_tranvia" if c.tranvia else ""))
            c.aviso_importante(self._frase(e, "frases", serie, distancia=c.metros_txt(max(0.0, d)), limite=limite))
        if e["estado"] == "espera":
            return
        if d <= 0 and e["estado"] == "dicho":
            e["estado"] = "dentro"
            if not niebla:
                self._entra_en_obras(e)
        fuera = max(d, c.s - e["fin"], 0.0)
        alcance = c.aviso * 0.6
        self._suena(e, AJS("vol_" + e["tipo"]) * max(0.0, 1.0 - fuera / alcance), "tiempo_niebla" if niebla else "go_obras")
        if e["estado"] == "dentro" and c.s >= e["fin"]:
            e["estado"] = "fuera"
            c.decir(AJS.frase("frases_niebla_fin" if niebla else "frases_obras_fin"))
            if niebla and not e["bocina"] and c.modo != "robo":
                c._resta(AJS("niebla_resta"))
                c.decir(AJS.frase("frases_niebla_sin"))
        if e["estado"] == "fuera" and fuera >= alcance:
            e["estado"] = "ido"

    def _entra_en_obras(self, e):
        c = self.c
        if e["bocina"]:
            c.decir(AJS.frase("frases_obras_aparta"))
        elif c.modo != "robo":
            c._multa(AJS("obras_multa"), tr("unas obras sin bocina"))
            c.aviso_importante(AJS.frase("frases_obras_sin"))

    def _persona(self, e, dt):
        c = self.c
        d = e["s"] - c.s
        if e["estado"] == "espera" and d <= self._distancia_aviso():
            e.update(estado="en_via", t=0.0)
            e["paso"]["avisos"].add(c.aviso)                     # el aviso de lejos del paso a nivel va en este
            c.app.son(str(e["def"].get("sonido") or "alarma_cabina"), vol=0.6)
            c.aviso_importante(self._frase(e, "frases", tr("¡Hay {quien} en el paso a nivel, a {distancia}! Toca la bocina y frena."), quien=e["quien"],
                                           nombre=e["paso"]["nombre"], distancia=c.metros_txt(max(0.0, d))))
        if e["estado"] != "en_via":
            return
        if c.v < 0.05 and 0 < d < 250:                           # parado delante: le da tiempo a salir
            e["t"] += dt
            if e["t"] >= AJS("persona_espera_s"):
                e["estado"] = "ido"
                c.decir(self._frase(e, "frases_ido", tr("{quien} sale de la vía: puedes seguir."), quien=e["quien"]))
                c.p.cambiar_ciudadania(0.5)
        elif d <= 0:
            e["estado"] = "ido"
            if c.v_kmh() <= AJS("persona_vel"):
                return c.decir(self._frase(e, "frases_ido", tr("{quien} sale de la vía: puedes seguir."), quien=e["quien"]))
            c.app.son("grito_mujer" if c.rng.random() < 0.5 else "grito_hombre", vol=0.7)
            c._resta(c.suavidad * 0.25)
            c._queja(None, callar=True)
            c._multa(AJS("persona_multa"), tr("no frenar con gente en un paso a nivel"))
            c.aviso_importante(self._frase(e, "frases_susto", tr("¡Por un segundo no arrollas a {quien}! Es una falta grave."), quien=e["quien"]))

    def _pelea(self, e, dt):
        c = self.c
        if e["estado"] == "espera" and c.s >= e["s"] and not c.en_anden:
            st = c.proxima_para()
            if st is None:
                e["estado"] = "ido"
                return
            e.update(estado="activo", t=AJS("pelea_s"), avisado=False, pedida=False)
            c.aviso_importante(self._frase(e, "frases", tr("Dos viajeros se pelean en el vagón {vagon}."), vagon=c.rng.randint(1, 4), estacion=st["nombre"]) + " "
                               + tr("Pide calma por megafonía con {a}, o avisa al puesto de mando con {ini}.").format(a=c._k(pygame.K_a, tr("la A")), ini=c._k(pygame.K_HOME, tr("Inicio"))))
        if e["estado"] != "activo":
            return
        self._suena(e, AJS("vol_pelea") * (0.5 if e["avisado"] else 1.0), "estadio_altercado")
        if e["avisado"] or c.en_anden:
            return
        e["t"] -= dt
        if e["t"] <= 0:
            self._fin(e)
            c._queja(None, callar=True)
            if c.v > 0.05:
                c.emergencia, c.mando = True, 0
                c.app.son("frenazo", vol=0.6)
            c.aviso_importante(self._frase(e, "frases_alarma", tr("Alguien tira del freno de alarma. Al parar, quítalo y sigue.")))

    def _fin(self, e):
        self._suena(e, 0.0, "")
        e["estado"] = "ido"

    # ------------------------------------------------------------- las teclas
    def bocina(self):
        """La bocina: avisa a los obreros y en la niebla, y puede apartar a quien esté en el paso a nivel."""
        c = self.c
        for e in self.mios(*CON_SITIO):
            d = e["s"] - c.s
            if e["estado"] == "espera":
                continue
            if e["tipo"] != "persona_paso":
                if c.s <= e["fin"] and (d > 0 or e["tipo"] == "niebla"):
                    e["bocina"] = True
            elif e["estado"] == "en_via" and 0 < d <= max(AJS("persona_oye_m"), self._distancia_aviso()) and not e.get("oida"):
                e["oida"] = True                                 # se aparta a la primera o ya no puede: no vale insistir
                if c.rng.random() * 100 < AJS("persona_aparta_pct"):
                    e["estado"] = "ido"
                    c.decir(self._frase(e, "frases_ido", tr("{quien} sale de la vía: puedes seguir."), quien=e["quien"]))
                else:
                    c.aviso_importante(self._frase(e, "frases_quieto", tr("{quien} no puede apartarse: para antes de llegar."), quien=e["quien"]))

    def pedir_calma(self):
        """La A con una pelea a bordo. True si era para eso."""
        e = next((e for e in self.mios("pelea") if e["estado"] == "activo" and not e["avisado"] and not e["pedida"]), None)
        if e is None:
            return False
        c = self.c
        e["pedida"] = True
        c.app.son("megafonia_tren", vol=0.6)
        if c.rng.random() * 100 < AJS("pelea_calma_pct"):
            self._fin(e)
            c.decir(self._frase(e, "frases_calma", tr("Pides calma por megafonía y se separan.")), True)
        else:
            c.decir(self._frase(e, "frases_sin_calma", tr("Pides calma por megafonía, pero siguen: avisa al puesto de mando.")), True)
        return True

    def avisar_mando(self):
        """Inicio con una pelea a bordo: la policía espera en la parada siguiente. True si era para eso."""
        e = next((e for e in self.mios("pelea") if e["estado"] == "activo" and not e["avisado"]), None)
        st = self.c.proxima_para()
        if e is None or st is None:
            return False
        e["avisado"] = True
        self.c.aviso_importante(AJS.frase("frases_mando_pelea", estacion=st["nombre"]))
        return True

    def al_abrir(self, st):
        """Al abrir las puertas en un andén: lo que pasa con la pelea que siga."""
        e = next((e for e in self.mios("pelea") if e["estado"] == "activo"), None)
        if e is None:
            return ""
        self._fin(e)
        if e["avisado"]:
            self.c.p.cambiar_ciudadania(0.5)
            return " " + self._frase(e, "frases_policia", tr("La policía sube y se lleva a los que se peleaban."), estacion=st["nombre"])
        self.c._queja(None, callar=True)
        return " " + self._frase(e, "frases_sin_aviso", tr("Los que se peleaban bajan a empujones, y los demás protestan porque nadie hizo nada."), estacion=st["nombre"])


# ====================================================================== las opciones
def opciones(si_no, lista_p, D):
    """Las opciones, en Movimiento y conducción (opciones_mas.py)."""
    return [lista_p("tren_sucesos", tr("Sucesos al conducir el tren y el tranvía"),
                    {"normal": tr("los normales"), "pocos": tr("pocos"), "muchos": tr("muchos"), "no": tr("ninguno")},
                    tr("Lo que puede pasar mientras conduces un tren o un tranvía: animales en la vía, un viajero que se marea, una señal averiada, retrasos en el "
                       "andén, niebla, obras, alguien en un paso a nivel o una pelea a bordo. Cada cosa se avisa con tiempo y dice qué hacer. Con los normales, "
                       "que es lo de serie, salen dos como mucho por trayecto; con muchos, hasta cinco. Cámbialo con las flechas izquierda y derecha.")),
            si_no("tren_sucesos_graves", tr("Gente en la vía y peleas a bordo del tren"),
                  tr("Con sí, que es lo de serie, entre los sucesos del tren puede haber alguien en un paso a nivel, al que hay que avisar con la bocina o esperar "
                     "parado, y peleas entre viajeros. Nunca muere nadie: si no frenas, se aparta en el último segundo y te ponen una sanción. Con no, "
                     "ninguna de las dos cosas sale."), depende=D("tren_sucesos", cuando=lambda c: c["tren_sucesos"] != "no"))]
