"""Lo que hay y lo que pasa alrededor al conducir la carretera (carretera_viaje.py), para que se oiga por dónde vas.

- Los puentes, con el agua debajo; los túneles, que callan la lluvia y la noche y hacen retumbar el motor.
- Los pasos a nivel: a veces viene un tren. Suena la campana, bajan las barreras y hay que parar antes; el tren cruza de un
  lado a otro y las barreras suben. Los cruces con otra carretera: hay que parar en la línea, oír pasar los coches y
  salir cuando hay hueco. El piloto automático hace las dos cosas solo.
- La lluvia, los truenos, el limpiaparabrisas, la noche y el tiempo que haga, según lleves las ventanillas.
- El tráfico que viene de frente, que se oye llegar y pasar por la izquierda.

El aviso llega siempre con tiempo: cuanto más corres, más pesas o más mojado está, antes se dice (aviso_km). Un pitido grave
que se acelera dice lo que queda hasta la barrera o la línea.

Dónde está cada cosa va en cada carretera de data/datos/carreteras.json («elementos»), y los números y las frases en
ajuste_carretera_vida, también en el editor. Opciones: carretera_vida, carretera_esperas, carretera_tiempo y
carretera_frente. Un Entorno por viaje, en viaje.entorno; no se guarda nada. Solo sin conexión, como la carretera.
"""
import math
import random

from . import carretera_consultas as CON, mundo as M, sistemas, tiempo_real, ventanillas as VE
from . import carretera as C
from .ajustes import Ajustes
from .i18n import tr

AJE = Ajustes("ajuste_carretera_vida", {
    "aviso_km": 1.2, "aviso_frenada": 1.8, "reaccion_s": 6, "suceso_reaccion_s": 3, "linea_km": 0.2, "parado_vel": 4, "separacion_km": 1.0, "mucha_cada_km": 10,
    "paso_tren_pct": 65, "tren_llega_min": 8, "tren_llega_max": 25, "tren_pasa_s": 9,
    "cruce_coches_min": 3, "cruce_coches_max": 5, "cruce_cada_s": 2.2, "cruce_hueco_s": 10, "cruce_oir_s": 2.0, "cruce_peligro_s": 0.8,
    "multa_barrera": 300, "puntos_barrera": 3, "multa_stop": 150, "puntos_stop": 2,
    "dano_barrera": 12, "dano_tren": 70, "dano_cruce": 45,
    "cambia_tiempo_pct": 8, "trueno_min_s": 20, "trueno_max_s": 60,
    "frente_poco": 0.4, "frente_mucho": 2.5, "frente_autovia_s": 0.12, "autobus_pct": 12, "moto_pct": 12,
    "vol_agua": 0.5, "vol_tunel": 0.45, "vol_lluvia": 0.55, "vol_lluvia_cabina": 0.4, "vol_limpia": 0.25, "vol_noche": 0.3, "vol_tiempo": 0.8,
    "vol_campana": 0.6, "vol_tren": 0.8, "vol_cruce": 0.6, "vol_frente": 0.45, "vol_frente_autovia": 0.15,
}, {
    "frases_puente": [tr("Cruzas {nombre}. Abajo corre el agua.")],
    "frases_tunel": [tr("Entras en {nombre}: {km}. Enciendes las luces.")],
    "frases_tunel_sale": [tr("Sales del túnel.")],
    "frases_paso_libre": [tr("{nombre} a {km}: las barreras están levantadas y no viene ningún tren.")],
    "frases_paso_cerrado": [tr("{nombre} a {km}: suena la campana y bajan las barreras. Frena y para antes de llegar.")],
    "frases_paso_piloto": [tr("{nombre} a {km}: bajan las barreras. El piloto para y espera a que pase el tren.")],
    "frases_paso_espera": [tr("Paras ante la barrera. El tren está al llegar.")],
    "frases_paso_tren": [tr("Ahí viene el tren.")],
    "frases_paso_sube": [tr("Pasa el último vagón y suben las barreras: puedes seguir.")],
    "frases_paso_barrera": [tr("¡Te llevas la barrera por delante!")],
    "frases_paso_choque": [tr("¡El tren golpea tu vehículo de refilón y te saca al arcén!")],
    "frases_cruce": [tr("{nombre} a {km}: tienes que parar en la línea. Pasan coches a toda marcha.")],
    "frases_cruce_piloto": [tr("{nombre} a {km}. El piloto para en la línea y espera un hueco.")],
    "frases_cruce_linea": [tr("Paras en la línea. Escucha los coches y espera un hueco.")],
    "frases_cruce_hueco": [tr("Hay hueco: puedes pasar.")],
    "frases_cruce_cierra": [tr("Vienen más coches: espera.")],
    "frases_cruce_choque": [tr("¡Un coche que cruzaba te embiste de lado!")],
    "frases_para_solo": [tr("Frenas en seco justo a tiempo.")],
    "frases_lejos": [tr("Has parado lejos: quedan {metros}. Acércate despacio.")],
    "frases_sin_arcen": [tr("Aquí no hay arcén donde apartarse. Espera a pasar {nombre}.")],
    "frases_llueve": [tr("Empieza a llover: el asfalto mojado alarga la frenada.")],
    "frases_escampa": [tr("Deja de llover.")],
    "frases_anochece": [tr("Se hace de noche. Enciendes las luces.")],
    "frases_amanece": [tr("Amanece sobre la carretera.")],
    "nombres_puente": [tr("el puente del río")],
    "nombres_tunel": [tr("el túnel de la carretera")],
    "nombres_paso_nivel": [tr("el paso a nivel")],
    "nombres_cruce": [tr("el cruce con otra carretera")],
    "nombres_autobus": [tr("un autobús")],
    "nombres_moto": [tr("una moto")],
}, cero=("mucha_cada_km", "paso_tren_pct", "multa_barrera", "puntos_barrera", "multa_stop", "puntos_stop", "dano_barrera", "dano_tren", "dano_cruce", "cambia_tiempo_pct",
         "frente_autovia_s", "autobus_pct", "moto_pct", "vol_agua", "vol_tunel", "vol_lluvia", "vol_lluvia_cabina", "vol_limpia", "vol_noche", "vol_tiempo", "vol_campana",
         "vol_tren", "vol_cruce", "vol_frente", "vol_frente_autovia"))

VIDAS = ("normal", "poca", "mucha", "no")
ESPERAS = ("realista", "suave", "no")
TIEMPO = ("completo", "oir", "no")
FRENTE = ("normal", "poco", "mucho", "no")
DE_ESPERAR = ("paso_nivel", "cruce")
# Cada sonido, con el que suena mientras el pack no tenga el suyo ("" es ninguno).
SONIDOS = {"puente": ("puente_agua", "lugar_rio"), "junta": ("puente_junta", "suspension"), "tunel": ("tunel_dentro", "rodadura"), "boca": ("tunel_boca", "puente_eco"),
           "barrera_baja": ("barrera_baja", "puertas_cerrar"), "barrera_sube": ("barrera_sube", "puertas_abrir"), "barrera_rota": ("barrera_rota", "choque_leve"),
           "tren": ("tren_cruza", "tren"), "pasa": ("coche_pasa", ""), "limpia": ("limpiaparabrisas", "")}


def sonido(app, clave):
    """El sonido de esa clave que tiene el pack: el suyo o, si falta, el que se le parece. "" si no hay ninguno."""
    mez = app.mez
    return next((n for n in SONIDOS[clave] if n and (n in mez.sonidos or n in mez.diferidos)), "")


def factor_frente(p):
    return {"poco": AJE("frente_poco"), "mucho": AJE("frente_mucho"), "no": 0.0}.get(C._cfg(p, "carretera_frente", "normal"), 1.0)


def _cabe(e, lista, ruta):
    """¿Vale ese sitio? Dentro de la carretera, sin pisar otro elemento, y los que obligan a parar, en un tramo de un carril
    y lejos de las paradas."""
    sep = AJE("separacion_km")
    if e["ini"] < sep or e["fin"] > ruta["km"] - 0.6:
        return False
    if any(e["ini"] - sep < o["fin"] and e["fin"] + sep > o["ini"] for o in lista):
        return False
    if e["tipo"] in DE_ESPERAR:
        t = next((t for t in ruta["tramos"] if t["ini"] <= e["ini"] < t["fin"]), None)
        if t is None or t["carriles"] > 1 or t["fin"] - e["ini"] < 0.1:
            return False
        if any(abs(q["km"] - e["ini"]) < sep for q in ruta["paradas"]):
            return False
    return True


def elementos(ruta, vida="normal"):
    """Los elementos de una ruta (carretera.ruta) para esa opción, en orden y donde caben. Con «poca», uno de cada dos; con
    «mucha», los de la carretera y otros por el camino, siempre los mismos en la misma carretera."""
    if vida == "no":
        return []
    lista = []
    for x in ruta["elementos"][::2 if vida == "poca" else 1]:
        largo = min(x["largo"], ruta["km"] * 0.12)
        for mover in (0.0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2):
            e = dict(x, ini=x["km"] + mover, fin=x["km"] + mover + largo, estado="lejos")
            if _cabe(e, lista, ruta):
                lista.append(e)
                break
    cada = AJE("mucha_cada_km")
    if vida == "mucha" and cada > 0:
        rng = random.Random(f"vida:{ruta['id']}:{ruta['km']:.0f}")
        for _ in range(int(ruta["km"] // cada) * 3):
            tipo = rng.choice(C.TIPOS_ELEMENTO)
            ini = rng.uniform(1.0, max(1.1, ruta["km"] - 2.0))
            e = {"tipo": tipo, "nombre": rng.choice(AJE.lista("nombres_" + tipo)), "ini": ini, "fin": ini + C.LARGO_ELEMENTO[tipo], "estado": "lejos"}
            if len(lista) < len(ruta["elementos"]) + ruta["km"] // cada and _cabe(e, lista, ruta):
                lista.append(e)
    return sorted(lista, key=lambda e: e["ini"])


class Entorno:
    """Lo de alrededor de un viaje. Lleva su propio azar: no cambia el del tráfico ni el de los sucesos."""

    def __init__(self, vj, azar=None):
        self.vj, self.p, self.app = vj, vj.p, vj.app
        self.rng = azar or random.Random()
        self.lista = elementos(vj.ruta, self._op("carretera_vida", VIDAS))
        self.bucles = {}                 # {clave: (canal, sonido)}: los que se oyen seguidos
        self.pasos = []                  # lo que pasa de largo: {"canal", "t", "dur", "vol", "pan0", "pan1", "tono"}
        self.coche = None                # el que viene de frente, con su canal: {"f", "canal", "vol"}
        self.t_pitido = 0.0
        self.t_trueno = AJE.entre("trueno_min_s", "trueno_max_s", self.rng)
        self.tramo = None
        self.noche = CON.es_noche(vj)

    def _op(self, clave, validas):
        v = C._cfg(self.p, clave, validas[0])
        return v if v in validas else validas[0]

    def esperas(self):
        return self._op("carretera_esperas", ESPERAS)

    # ------------------------------------------------------------------ frenar a tiempo
    def compresion(self):
        return tiempo_real.compresion(self.app.cfg, C.AJ("compresion"))

    def factor_mojado(self):
        """Lo que frena respecto a en seco: menos si llueve, como en la ciudad, salvo dentro de un túnel."""
        if self._op("carretera_tiempo", TIEMPO) != "completo" or not self.p.lluvia or self.dentro("tunel"):
            return 1.0
        return sistemas.factor_lluvia(self.vj.v)

    def _freno(self):
        """Kilómetros por hora que se pierden cada segundo con el pedal a fondo, con lo que pesa, lo mojado y la cuesta."""
        vj = self.vj
        a = C.AJ("freno_base") * float(vj.v.modelo["freno"]) * 3.6 * self.p.sis.carretera.factor_peso(vj.v) * self.factor_mojado()
        a += C.AJ("pendiente_fuerza") * vj.tramo()["pendiente"] * (1.0 + vj.carga() / max(1.0, C.AJ("ton_ref")))
        return max(1.0, a * (C.AJ("calor_fatiga") if vj.calor >= 100 else 1.0))

    def frenada_km(self, vel, hasta=0.0):
        """Los kilómetros de carretera que se recorren al frenar de una velocidad a otra."""
        return max(0.0, vel * vel - hasta * hasta) / (2.0 * self._freno()) / 3600.0 * self.compresion()

    def aviso_km(self, reaccion=None, hasta=0.0, holgura=None):
        """A cuántos kilómetros hay que avisar de algo para que dé tiempo a oírlo y a frenar."""
        vel = self.vj.vel
        reaccion = AJE("reaccion_s") if reaccion is None else reaccion
        holgura = AJE("aviso_frenada") if holgura is None else holgura
        return self.frenada_km(vel, hasta) * holgura + reaccion * vel / 3600.0 * self.compresion()

    # ------------------------------------------------------------------ lo que se pregunta
    def dentro(self, tipo=None):
        km = self.vj.km
        return next((e for e in self.lista if e["ini"] <= km < e["fin"] and e["tipo"] not in DE_ESPERAR and tipo in (None, e["tipo"])), None)

    def cerrado(self, e):
        """¿Hay que parar aún ante ese paso a nivel o ese cruce?"""
        return e["tipo"] in DE_ESPERAR and e["estado"] == "cerrado"

    def delante(self):
        """El paso a nivel o el cruce que obliga a parar ahora, o None."""
        return next((e for e in self.lista if self.cerrado(e) and e["ini"] > self.vj.km), None)

    def pide_ritmo(self):
        """¿Hay algo cerca que pide ir a su ritmo, sin acelerar el viaje?"""
        km = self.vj.km
        if self.dentro() is not None:
            return True
        cerca = max(AJE("aviso_km"), self.aviso_km()) + 0.3
        return self.esperas() != "no" and any(e["tipo"] in DE_ESPERAR and e["estado"] not in ("hecho", "libre") and 0 < e["ini"] - km < cerca for e in self.lista)

    def sin_arcen(self):
        """El puente o el túnel en el que estás, o al que llegas ya, donde no hay arcén; None si lo hay."""
        km = self.vj.km
        return next((e for e in self.lista if e["tipo"] not in DE_ESPERAR and e["ini"] - 0.3 <= km < e["fin"]), None)

    def objetivo(self, objetivo):
        """La velocidad a la que tiene que ir el piloto por lo que hay delante: baja hasta parar antes de la línea."""
        e = self.delante()
        if e is None:
            return objetivo
        gap = e["ini"] - self.vj.km
        if gap <= AJE("linea_km") * 0.6:
            return 0.0
        return min(objetivo, max(6.0, math.sqrt(2.0 * self._freno() * 0.5 * 3600.0 / self.compresion() * max(0.0, gap - 0.05))))

    def estado_txt(self):
        """Lo que añade Intro: lo que hay delante a menos de cinco kilómetros, la noche y la lluvia."""
        km = self.vj.km
        partes = []
        aqui = self.dentro()
        if aqui is not None:
            partes.append((tr("Vas por {nombre}.") if aqui["tipo"] == "puente" else tr("Vas dentro de {nombre}.")).format(nombre=aqui["nombre"]))
        e = next((e for e in self.lista if 0 < e["ini"] - km <= 5 and (e["tipo"] not in DE_ESPERAR or self.esperas() != "no")), None)
        if e is not None:
            t = tr("Delante, {nombre}, a {km}.").format(nombre=e["nombre"], km=C.km_frase(e["ini"] - km))
            if self.cerrado(e):
                t += " " + (tr("Las barreras están bajadas.") if e["tipo"] == "paso_nivel" else tr("Hay que parar en la línea."))
            partes.append(t)
        if self._op("carretera_tiempo", TIEMPO) != "no":
            if self.p.lluvia:
                partes.append(tr("Llueve."))
            if self.noche:
                partes.append(tr("Es de noche."))
        return " ".join(partes)

    # ------------------------------------------------------------------ cada momento
    def actualizar(self, dt, t):
        """Cada momento del viaje, con el vehículo ya movido y sus sonidos puestos."""
        self._elementos(dt)
        self._tiempo(dt, t)
        self._frente(dt, t)
        self._que_pasan(dt)

    def _elementos(self, dt):
        for e in self.lista:
            if e["estado"] == "hecho":
                continue
            if e["tipo"] == "paso_nivel":
                self._paso_nivel(e, dt)
            elif e["tipo"] == "cruce":
                self._cruce(e, dt)
            else:
                self._sitio(e)

    def _sitio(self, e):
        """Un puente o un túnel: se oye al entrar, mientras se pasa y al salir."""
        km, tunel = self.vj.km, e["tipo"] == "tunel"
        if e["estado"] == "lejos" and km >= e["ini"]:
            e["estado"] = "dentro"
            self._golpe("boca" if tunel else "junta", 0.6)
            self.vj.decir(AJE.frase("frases_tunel" if tunel else "frases_puente", nombre=e["nombre"], km=C.km_frase(round(e["fin"] - e["ini"], 1))))
        if e["estado"] == "dentro":
            if km >= e["fin"]:
                e["estado"] = "hecho"
                self._bucle(e["tipo"], "", 0.0)
                self._golpe("boca" if tunel else "junta", 0.5)
                if tunel:
                    self.vj.decir(AJE.frase("frases_tunel_sale"))
                return
            rel = min(1.0, self.vj.vel / 90.0)
            if tunel:
                self._bucle("tunel", sonido(self.app, "tunel"), AJE("vol_tunel") * (0.3 + 0.7 * rel), tono=0.75)
            else:
                self._bucle("puente", sonido(self.app, "puente"), AJE("vol_agua") * (1.0 if self.fuera() else 0.5))

    def fuera(self):
        """¿Se oye lo de fuera? Con las ventanillas bajadas o en un vehículo que no las tiene."""
        return self.vj.abiertas() or not VE.con_ventanillas(self.vj.v)

    def _golpe(self, clave, vol, pan=0.0):
        n = sonido(self.app, clave)
        if n:
            self.app.son(n, vol=vol, pan=pan)

    def _pitar(self, gap, dt):
        """El pitido grave que se acelera al acercarse a la barrera o a la línea."""
        self.t_pitido -= dt
        if gap < 0.6 and self.vj.vel > AJE("parado_vel") and self.t_pitido <= 0:
            self.t_pitido = 0.12 + 1.0 * gap / 0.6
            self.app.son("sonar", vol=0.5, tono=0.8)

    def _parado(self, e, gap, frase):
        """La primera vez que paras ante la línea: si te has quedado lejos, se dice cuánto falta."""
        if self.vj.vel > AJE("parado_vel"):
            e["lejos_dicho"] = False
            return False
        if gap <= AJE("linea_km") + 0.05:
            if not e.get("parado"):
                e["parado"] = True
                self.vj.decir(AJE.frase(frase))
            return True
        if not e.get("lejos_dicho") and not self.vj.auto and self.vj.vel < 1:
            e["lejos_dicho"] = True
            self.vj.decir(AJE.frase("frases_lejos", metros=M.metros(round(gap * 100) * 10)))
        return False

    def _para_solo(self, e):
        """Con las esperas suaves: el vehículo frena solo delante de la línea, sin golpe ni multa."""
        vj = self.vj
        vj.km, vj.vel = e["ini"] - 0.02, 0.0
        self.app.son("frenazo", vol=0.6)
        vj.decir(AJE.frase("frases_para_solo"), True)

    # ------------------------------------------------------------------ el paso a nivel
    def _paso_nivel(self, e, dt):
        vj, gap = self.vj, e["ini"] - self.vj.km
        if e["estado"] == "lejos":
            if gap > max(AJE("aviso_km"), self.aviso_km()):
                return
            if gap <= 0 or self.esperas() == "no":
                e["estado"] = "libre"
                return
            viene = self.rng.random() * 100 < AJE("paso_tren_pct")
            e["estado"] = "cerrado" if viene else "libre"
            clave = "frases_paso_libre" if not viene else "frases_paso_piloto" if vj.auto else "frases_paso_cerrado"
            if viene:
                eta = gap / max(1e-6, vj.vel / 3600.0 * self.compresion())
                e.update(t=0.0, llega=max(AJE("tren_llega_min"), min(AJE("tren_llega_max"), eta)), dicho_tren=False)
                self._golpe("barrera_baja", 0.5)
            vj.decir(AJE.frase(clave, nombre=C.mayus(e["nombre"]), km=C.km_frase(gap)), viene)
        if e["estado"] == "cerrado":
            e["t"] += dt
            self._bucle("campana", "paso_nivel", AJE("vol_campana") * max(0.15, 1.0 - max(0.0, gap) / 1.5))
            self._pitar(gap, dt)
            if not e["dicho_tren"] and e["t"] >= e["llega"] - 3:
                e["dicho_tren"] = True
                self.app.son("tren_silbato", vol=0.6, pan=-0.7)
                self._pasa(sonido(self.app, "tren"), AJE("tren_pasa_s") + 3, AJE("vol_tren"), -0.9, 0.9)
                if e.get("parado"):
                    vj.decir(AJE.frase("frases_paso_tren"))
            if e["t"] >= e["llega"] + AJE("tren_pasa_s"):
                e["estado"] = "libre"
                self._bucle("campana", "", 0.0)
                self._golpe("barrera_sube", 0.6)
                vj.decir(AJE.frase("frases_paso_sube"), True)
            elif gap > 0:
                self._parado(e, gap, "frases_paso_espera")
        if gap <= 0:
            self._cruzar_vias(e)

    def _cruzar_vias(self, e):
        vj = self.vj
        if e["estado"] == "cerrado":
            if self.esperas() == "suave":
                return self._para_solo(e)
            self._bucle("campana", "", 0.0)
            self._golpe("barrera_rota", 0.9)
            if e["t"] >= e["llega"] - 0.5:
                self.app.son("choque", vol=1.0)
                vj.decir(AJE.frase("frases_paso_choque"), True)
                vj._dano(AJE("dano_tren"))
                vj.vel = 0.0
            else:
                vj.decir(AJE.frase("frases_paso_barrera"), True)
                vj._dano(AJE("dano_barrera"))
                vj.vel *= 0.6
            self.p.multar(tr("saltarte la barrera de un paso a nivel"), AJE.entero("multa_barrera"), AJE.entero("puntos_barrera"))
        e["estado"] = "hecho"
        if vj.vel > 5:
            self._golpe("junta", 0.5)

    # ------------------------------------------------------------------ el cruce con otra carretera
    def _tanda(self, e):
        """Cuántos coches pasan antes del hueco: con mucho tráfico, más."""
        lo, hi = sorted((AJE.entero("cruce_coches_min"), AJE.entero("cruce_coches_max")))
        return max(1, int(round(self.rng.randint(lo, max(lo, hi)) * min(1.5, max(0.5, C.factor_trafico(self.p))))))

    def _cruce(self, e, dt):
        vj, gap = self.vj, e["ini"] - self.vj.km
        if e["estado"] == "lejos":
            if gap > max(AJE("aviso_km"), self.aviso_km()):
                return
            if gap <= 0 or self.esperas() == "no" or C.factor_trafico(self.p) <= 0:        # sin tráfico, nadie cruza
                e["estado"] = "hecho"
                return
            e.update(estado="cerrado", coches=self._tanda(e), t_sig=0.0, activos=[], t_hueco=0.0)
            vj.decir(AJE.frase("frases_cruce_piloto" if vj.auto else "frases_cruce", nombre=C.mayus(e["nombre"]), km=C.km_frase(gap)), True)
        e["activos"] = [x for x in e["activos"] if x["t"] < x["dur"]]
        if e["estado"] == "cerrado":
            self._pitar(gap, dt)
            parado = gap > 0 and self._parado(e, gap, "frases_cruce_linea") or e.get("parado")
            if gap < 0.8:
                e["t_sig"] -= dt
            if gap < 0.8 and e["t_sig"] <= 0 and e["coches"] > 0:
                e["t_sig"] = AJE("cruce_cada_s") * self.rng.uniform(0.7, 1.3)
                e["coches"] -= 1 if parado else 0                # mientras no pares, no dejan de pasar
                izquierda = self.rng.random() < 0.5
                e["activos"].append(self._pasa(self.rng.choice(("motor_coche", "motor_coche", "motor_camion")), AJE("cruce_oir_s") * 2, AJE("vol_cruce"),
                                               -0.95 if izquierda else 0.95, 0.95 if izquierda else -0.95, pasa=True))
            if parado and e["coches"] <= 0 and all(x["t"] > x["dur"] / 2 + AJE("cruce_peligro_s") for x in e["activos"]):
                e.update(estado="hueco", t_hueco=AJE("cruce_hueco_s"))
                self.app.son("tono_libre", vol=0.5)
                vj.decir(AJE.frase("frases_cruce_hueco"), True)
        elif e["estado"] == "hueco":
            e["t_hueco"] -= dt
            if e["t_hueco"] <= 0 and vj.vel <= 1:                # si ya has salido, el hueco te espera
                e.update(estado="cerrado", coches=self._tanda(e), t_sig=0.0)
                vj.decir(AJE.frase("frases_cruce_cierra"), True)
        if gap <= 0:
            self._pasar_cruce(e)

    def _pasar_cruce(self, e):
        vj = self.vj
        if e["estado"] == "cerrado":
            if self.esperas() == "suave":
                return self._para_solo(e)
            if any(abs(x["t"] - x["dur"] / 2) < AJE("cruce_peligro_s") for x in e["activos"]):
                self.app.son("choque", vol=1.0)
                vj.decir(AJE.frase("frases_cruce_choque"), True)
                vj._dano(AJE("dano_cruce"))
                vj.vel = 0.0
            if not e.get("parado"):
                self.p.multar(tr("no parar en un cruce"), AJE.entero("multa_stop"), AJE.entero("puntos_stop"))
        e["estado"] = "hecho"

    # ------------------------------------------------------------------ el tiempo y la noche
    def _tiempo(self, dt, t):
        vj, p = self.vj, self.p
        modo = self._op("carretera_tiempo", TIEMPO)
        if self.tramo is not t:                                  # en cada tramo puede cambiar el cielo
            if self.tramo is not None and modo != "no" and p.cl_tiempo() is None and self.rng.random() * 100 < AJE("cambia_tiempo_pct"):
                p.lluvia = not p.lluvia
                vj.decir(AJE.frase("frases_llueve" if p.lluvia else "frases_escampa"))
            self.tramo = t
        noche = CON.es_noche(vj)
        if noche != self.noche:
            self.noche = noche
            if modo != "no":
                vj.decir(AJE.frase("frases_anochece" if noche else "frases_amanece"))
        tunel = self.dentro("tunel") is not None
        fuera = self.fuera()
        if tunel and vj.ambiente is not None:
            vj.ambiente.volumen(0.0)
        cielo = modo != "no" and not tunel
        lluvia = cielo and p.lluvia
        self._bucle("lluvia", "lluvia" if lluvia and fuera else "lluvia_cabina" if lluvia else "", AJE("vol_lluvia" if fuera else "vol_lluvia_cabina"))
        self._bucle("limpia", sonido(self.app, "limpia") if lluvia and VE.con_ventanillas(vj.v) else "", AJE("vol_limpia"))
        self._bucle("noche", "amb_noche" if cielo and noche else "", AJE("vol_noche") * (1.0 if fuera else 0.25))
        especial = p.cl_tiempo() if cielo else None
        suena = especial is not None and especial["sonido"] and not especial.get("costa")      # el temporal de la costa es del mar
        self._bucle("tiempo", especial["sonido"] if suena else "", (especial["vol"] if suena else 0.0) * AJE("vol_tiempo") * (1.0 if fuera else 0.4))
        if lluvia:
            self.t_trueno -= dt * (3.0 if p.cl_valor("temporal", False) else 1.0)
            if self.t_trueno <= 0:
                self.t_trueno = AJE.entre("trueno_min_s", "trueno_max_s", self.rng)
                self.app.son("trueno", vol=self.rng.uniform(0.25, 0.6), pan=self.rng.uniform(-0.8, 0.8))

    # ------------------------------------------------------------------ los que vienen de frente
    def quien_viene(self, camion):
        """(cómo se dice, su motor, su tono) del que viene de frente: coches y camiones, y también autobuses y motos."""
        n = self.rng.random() * 100
        if not camion and n < AJE("autobus_pct"):
            return self.rng.choice(AJE.lista("nombres_autobus")), "motor_camion", 1.15
        if not camion and n < AJE("autobus_pct") + AJE("moto_pct"):
            return self.rng.choice(AJE.lista("nombres_moto")), "motor_moto", 1.0
        return self.rng.choice(C.AJ.lista("nombres_trafico_camion" if camion else "nombres_trafico_coche")), "motor_camion" if camion else "motor_coche", 1.0

    def _frente(self, dt, t):
        f = self.vj.frente
        if self.coche is not None and self.coche["f"] is not f:  # ha pasado: se aleja por detrás
            c = self.coche
            self.coche = None
            self.pasos.append({"canal": c["canal"], "t": 0.8, "dur": 1.6, "vol": c["vol"], "pan0": -0.5, "pan1": -1.0, "tono": c["tono"]})
            self._golpe("pasa", 0.4, -0.8)
        if f is not None:
            if self.coche is None:
                motor, tono = f.get("motor", "motor_coche"), f.get("tono", 1.0)
                self.coche = {"f": f, "canal": self.app.son(motor, bucle=True, vol=0.0, tono=tono * 1.08), "vol": AJE("vol_frente"), "tono": tono}
            abiertas = C.AJ("vent_trafico") if self.vj.abiertas() else 1.0
            self.coche["vol"] = min(1.0, AJE("vol_frente") * abiertas)
            self.coche["canal"].volumen(self.coche["vol"] * max(0.0, 1.0 - max(0.0, f["km"] - self.vj.km) / 0.5) ** 1.5)
            self.coche["canal"].pan = -0.5
        elif t["carriles"] > 1 and self.dentro("tunel") is None:     # en una autovía, los del otro sentido, tras la mediana
            tasa = AJE("frente_autovia_s") * t["trafico"] * C.factor_trafico(self.p) * factor_frente(self.p)
            if self.rng.random() < tasa * dt:
                camion = self.rng.random() * 100 < t["camiones"]
                self._pasa("motor_camion" if camion else "motor_coche", 1.8, AJE("vol_frente_autovia") * (2.0 if self.fuera() else 1.0), -0.6, -1.0)

    # ------------------------------------------------------------------ los sonidos
    def _pasa(self, nombre, dur, vol, pan0, pan1, pasa=False):
        """Algo que pasa de un lado a otro: sube, llega a su sitio a la mitad y se aleja con el tono más grave."""
        x = {"canal": self.app.son(nombre, bucle=True, vol=0.0, pan=pan0) if nombre else None, "t": 0.0, "dur": dur, "vol": vol, "pan0": pan0, "pan1": pan1, "tono": 1.0,
             "pasa": pasa}
        self.pasos.append(x)
        return x

    def _que_pasan(self, dt):
        for x in self.pasos:
            x["t"] += dt
            f = min(1.0, x["t"] / x["dur"])
            if x.get("pasa") and f >= 0.5:
                x["pasa"] = False
                self._golpe("pasa", x["vol"])
            if x["canal"] is not None:
                x["canal"].volumen(x["vol"] * math.sin(math.pi * f) if f < 1.0 else 0.0)
                x["canal"].pan = x["pan0"] + (x["pan1"] - x["pan0"]) * f
                x["canal"].tono(x["tono"] * (1.08 if f < 0.5 else 0.92))
                if f >= 1.0:
                    x["canal"].parar()
        self.pasos = [x for x in self.pasos if x["t"] < x["dur"]]

    def _bucle(self, clave, nombre, vol, tono=1.0):
        """Pone, cambia o quita (sin nombre) un sonido seguido, y le da su volumen."""
        canal, antes = self.bucles.get(clave, (None, ""))
        if nombre != antes:
            if nombre and not self.app.mez.pedir(nombre):        # los ambientes largos se cargan al hacer falta
                return
            if canal is not None:
                canal.parar()
            canal = self.app.son(nombre, bucle=True, vol=0.0, tono=tono) if nombre else None
            self.bucles[clave] = (canal, nombre)
        if canal is not None:
            canal.volumen(vol)

    def callar(self):
        """Lo calla todo: al llegar, y al bajarte en el arcén."""
        canales = [c for c, _ in self.bucles.values()] + [x["canal"] for x in self.pasos] + ([self.coche["canal"]] if self.coche else [])
        for c in canales:
            if c is not None:
                c.parar()
        self.bucles, self.pasos, self.coche = {}, [], None


# ====================================================================== las opciones
def opciones(si_no, lista_p, D):
    """Las opciones, en Movimiento y conducción (opciones_mas.py)."""
    conducir = D("carretera_conducir", cuando=lambda c: c["carretera_conducir"] != "nunca")
    return [lista_p("carretera_vida", tr("Puentes, túneles, pasos a nivel y cruces en la carretera"),
                    {"normal": tr("los de cada carretera"), "poca": tr("pocos"), "mucha": tr("muchos"), "no": tr("ninguno")},
                    tr("Lo que te encuentras por el camino al conducir una carretera, y se oye: puentes con el agua debajo, túneles que retumban y callan la "
                       "lluvia, pasos a nivel con su campana, sus barreras y su tren, y cruces con otra carretera. Con los de cada carretera, que es lo de "
                       "serie, cada una tiene los suyos, siempre en el mismo sitio. Cámbialo con las flechas izquierda y derecha."), depende=conducir),
            lista_p("carretera_esperas", tr("Parar en los pasos a nivel y en los cruces"),
                    {"realista": tr("realista"), "suave": tr("suave, sin golpes ni multas"), "no": tr("nunca hay que parar")},
                    tr("Con realista, que es lo de serie, si bajan las barreras hay que parar hasta que pase el tren, y en los cruces, parar en la línea y "
                       "salir cuando hay hueco; si te lo saltas, hay multa, y golpe si viene alguien. Se avisa con tiempo para frenar, y el piloto automático "
                       "para solo. Con suave, si no frenas, el vehículo se detiene solo justo antes. Con nunca, no viene ningún tren ni cruza nadie. "
                       "Cámbialo con las flechas izquierda y derecha."), depende=D("carretera_vida", cuando=lambda c: c["carretera_vida"] != "no")),
            lista_p("carretera_tiempo", tr("La lluvia y la noche en la carretera"),
                    {"completo": tr("se oyen, y con lluvia se frena peor"), "oir": tr("solo se oyen"), "no": tr("no se notan")},
                    tr("Con la primera, que es la de serie, al conducir una carretera se oyen la lluvia, los truenos, el limpiaparabrisas y la noche, más con las "
                       "ventanillas bajadas; el tiempo puede cambiar por el camino, se dice cuando anochece y cuando amanece, y con el asfalto mojado la "
                       "frenada es más larga, como en la ciudad. Con solo se oyen, se frena igual. Cámbialo con las flechas izquierda y derecha."), depende=conducir),
            lista_p("carretera_frente", tr("Tráfico de frente en la carretera"),
                    {"normal": tr("normal"), "poco": tr("poco"), "mucho": tr("mucho"), "no": tr("no viene nadie")},
                    tr("Los coches, camiones, autobuses y motos que vienen por el otro carril: se oyen llegar por la izquierda y pasar. Si adelantas por el "
                       "carril contrario, hay que volver al tuyo antes de que lleguen. En las autovías se oyen de fondo, al otro lado de la mediana. Con no "
                       "viene nadie, el carril contrario está siempre libre. Cámbialo con las flechas izquierda y derecha."),
                    depende=D("carretera_trafico", cuando=lambda c: c["carretera_trafico"] != "sin"))]
