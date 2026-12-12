"""El contrabando pesado: mercancía de las bandas escondida en los tráileres, los retenes de la carretera, los cargamentos
por avión con agentes corruptos en la pista y las trastiendas ocultas de tus negocios.

- Esconder mercancía en el tráiler. Con un encargo de carga ya cargado, en la central de cargas una banda te ofrece meter
  su mercancía entre los palés. Se cobra al descargar en el destino, en negro. La mercancía es de la banda: si se pierde,
  la banda pierde su dinero y la confianza en ti, y te reclama una parte.
- Los retenes. Al conducir la carretera con algo escondido, puede haber un retén. Unos se arreglan con un soborno pequeño;
  en otros el agente nota algo raro y pide más; y otros no aceptan dinero: dejar que abran la caja, dar la vuelta, saltarse
  el retén o abandonar el tráiler y huir a pie. Las básculas con control también pueden destaparlo.
- Los cargamentos por avión. Con la confianza de una banda y unos cuantos tráileres entregados, desde tu almacén de
  contrabando se mueven cargamentos grandes por avión, sobornando a los agentes de la pista.
- Las trastiendas ocultas. En tus negocios se levanta una pared falsa para guardar cajas del almacén, donde las redadas
  llegan menos.

Los números, las frases, la mercancía de cada banda y los retenes están en data/datos/carreteras.json (secciones
ajuste_contrabando_trailer, alijos y retenes) y en el editor. Subsistema p.sis.contrabando; lo que se guarda va en
j.contrabando (estado_carretera.py). Solo sin conexión, como los tráileres y los negocios del crimen.
"""
import random

from . import carretera as C
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_contrabando_trailer", {
    "ofertas": 3, "esconder_minutos": 20,
    "reten_pct": 55, "blandos_reten_pct": 60, "duros_reten_pct": 140, "blandos_duro_pct": 30, "duros_duro_pct": 250, "sospecha_factor": 1.0,
    "sospecha_pide_pct": 250, "regateo_pct": 40, "registro_pct": 35, "registro_sospecha_pct": 70, "registro_control_pct": 30,
    "saltar_pct": 45, "saltar_busqueda": 3, "saltar_dano": 20, "pillado_multa": 3000, "pillado_gravedad": 2, "pillado_prestigio": 3,
    "abandonar_horas": 3, "abandonar_busqueda": 1,
    "rep_entrega": 5, "rep_minima": -30, "rep_perdida": 8, "rep_perdida_mil": 2, "deuda_pct": 50, "rep_saldar": 6,
    "avion_rep": 30, "avion_entregas": 3, "avion_ofertas": 2, "avion_soborno": 1500, "avion_generoso": 3500, "avion_riesgo_sin": 60,
    "avion_riesgo": 20, "avion_riesgo_generoso": 6, "avion_nuevo_pct": 25, "avion_nuevo_pide": 2000, "avion_horas": 3, "avion_parte_pct": 60,
    "avion_multa": 6000, "avion_busqueda": 3, "rep_vuelo": 8, "rep_aborta": 2,
    "trastienda_precio": 6000, "trastienda_tope": 25, "trastienda_lote": 5, "trastienda_redada_base": 0.5, "trastienda_redada_caja": 0.04,
    "trastienda_multa": 2000,
}, {
    "frases_esconder": [tr("Dos de {banda} meten {nombre} entre los palés, detrás de la carga buena. En la central nadie ha visto nada.")],
    "frases_entrega": [tr("Mientras descargan en {destino}, alguien de {banda} se lleva lo escondido sin que nadie lo note. Te pasan {euros} en un sobre.")],
    "frases_anula": [tr("Sin encargo no hay viaje: los de {banda} sacan su mercancía del tráiler y se la llevan.")],
    "frases_reten": [tr("Luces de un retén en la calzada, un poco más adelante. Un agente te hace señas para que pares en el arcén.")],
    "frases_soborno_ok": [tr("El agente dobla los billetes dentro de los papeles y te hace un gesto: sigue.")],
    "frases_regateo_no": [tr("El agente aparta el dinero: «¿Me tomas por tonto?». Ahora quiere abrir la caja.")],
    "frases_registro_bien": [tr("Abren las puertas, alumbran los palés y los cuentan por encima. No ven nada: te dejan seguir.")],
    "frases_registro_mal": [tr("Apartan dos palés y aparece lo escondido. Te requisan la mercancía y te multan con {multa}.")],
    "frases_saltar_ok": [tr("Metes la marcha y aceleras contra la barrera. Saltan los conos y la sirena suena detrás de ti: has pasado, pero ahora te buscan.")],
    "frases_saltar_mal": [tr("Aceleras, pero un coche patrulla se te cruza y te cierra el paso. Te bajan de la cabina, abren la caja y encuentran lo escondido.")],
    "frases_abandonar": [tr("Echas el freno, sales por la puerta del otro lado y te pierdes campo a través. El tráiler se queda en el retén, con todo dentro. Tras {horas} horas andando llegas a {lugar}.")],
    "frases_vuelta": [tr("Das media vuelta antes de llegar al retén. El agente te ve maniobrar y apunta algo en su libreta.")],
    "frases_control": [tr("El agente del control quiere ver también la caja. Debajo de la carga aparece lo escondido: te lo requisan.")],
    "frases_perdida": [tr("{banda} ha perdido {valor} con este cargamento, y era su dinero. Te reclaman {deuda} y ya no se fían de ti.")],
    "frases_saldar": [tr("Pagas a {banda} los {euros} que les debías. Vuelven a hablar contigo.")],
    "frases_no_se_fian": [tr("{banda} no te da nada: no se fían de ti.")],
    "frases_avion_despega": [tr("El avión de carga despega de noche con las bodegas llenas. Ahora todo depende de quién esté de guardia en la pista.")],
    "frases_avion_nuevo": [tr("Por la radio te avisan: en la pista hay un agente que no conoces. Ha visto la carga y pide {euros} para callarse.")],
    "frases_avion_ok": [tr("El avión aterriza de madrugada y los agentes de la pista miran hacia otro lado. Tu gente lleva {n} cajas al almacén; el resto es de {banda}.")],
    "frases_avion_mal": [tr("En la pista esperan coches patrulla: alguien ha hablado. Requisan el avión entero y te multan con {multa}.")],
    "frases_avion_aborta": [tr("Das orden de que el avión vuelva por donde vino. No se pierde la mercancía, pero {banda} se queda con las ganas.")],
    "frases_trastienda": [tr("Un carpintero de confianza levanta una pared falsa en {lugar}: detrás queda una trastienda que no sale en ningún plano.")],
    "frases_trastienda_redada": [tr("Una inspección en {lugar} da con la pared falsa de la trastienda: se llevan {n} cajas y te multan con {multa}.")],
    "frases_trastienda_vendida": [tr("{lugar} ya no es tuyo: tu gente saca las {n} cajas de la trastienda y las lleva al almacén.")],
    "frases_explica": [tr("Con un encargo cargado en el tráiler, las bandas te ofrecen esconder su mercancía entre la carga. Si llega al destino, cobras al descargar. Por el camino puede haber retenes: unos se arreglan con poco dinero, en otros el agente pide más, y otros no aceptan nada. Si la mercancía se pierde, la banda pierde su dinero y la confianza en ti, y te reclama una parte.")],
}, cero=("esconder_minutos", "reten_pct", "blandos_reten_pct", "blandos_duro_pct", "sospecha_factor", "regateo_pct", "registro_pct",
         "registro_sospecha_pct", "registro_control_pct", "saltar_pct", "saltar_busqueda", "saltar_dano", "pillado_multa", "pillado_gravedad",
         "pillado_prestigio", "abandonar_horas", "abandonar_busqueda", "rep_entrega", "rep_perdida", "rep_perdida_mil", "deuda_pct", "rep_saldar",
         "avion_rep", "avion_entregas", "avion_soborno", "avion_riesgo_sin", "avion_riesgo", "avion_riesgo_generoso", "avion_nuevo_pct",
         "avion_horas", "avion_multa", "avion_busqueda", "rep_vuelo", "rep_aborta", "trastienda_precio", "trastienda_redada_base",
         "trastienda_redada_caja", "trastienda_multa"), negativos=("rep_minima",))

MEDIOS = ("trailer", "avion")
TIPOS_RETEN = ("barato", "sospecha", "honrado")
RETENES = ("normal", "blandos", "duros", "sin")
PAGOS_PISTA = ("nada", "normal", "generoso")
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _num(x, serie):
    try:
        n = float(x)
    except (TypeError, ValueError):
        return float(serie)
    return n if n == n else float(serie)


def alijos(datos, medio="trailer"):
    """La mercancía que las bandas mandan esconder, por tráiler o por avión. Lo que venga mal se salta."""
    out = []
    for x in datos.get("alijos", []):
        if not isinstance(x, dict) or not x.get("id") or not x.get("banda") or (x.get("medio") or "trailer") != medio:
            continue
        out.append({"id": str(x["id"]), "nombre": str(x.get("nombre") or x["id"]), "banda": str(x["banda"]), "medio": medio,
                    "valor": max(0, int(_num(x.get("valor"), 5000))), "paga": max(0, int(_num(x.get("paga"), 1500))),
                    "sospecha": max(0.0, min(100.0, _num(x.get("sospecha"), 10))), "cajas": max(1, int(_num(x.get("cajas"), 20))),
                    "peso": max(0.0, _num(x.get("peso"), 1)), "desc": str(x.get("desc") or "")})
    return out


def retenes(datos):
    return [r for r in datos.get("retenes", []) if isinstance(r, dict) and r.get("id") and r.get("tipo") in TIPOS_RETEN]


def nombre_tipo_reten(tipo):
    return {"barato": tr("un agente que se arregla con poco"), "sospecha": tr("un agente que nota algo raro"),
            "honrado": tr("un agente que no acepta dinero")}.get(tipo, "")


@registrar
class ContrabandoPesado(Subsistema):
    nombre = "contrabando"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.contrabando

    def en_linea(self):
        return bool(getattr(self.p, "en_servidor", False))

    def activo(self, clave):
        """La opción de esta parte, sin conexión; las de los tráileres, también con los tráileres puestos."""
        if self.en_linea() or _cfg(self.p, clave, True) is not True:
            return False
        return clave not in ("contrabando_trailer",) or self.p.sis.carretera.trailers()

    def rigor(self):
        r = _cfg(self.p, "retenes", "normal")
        return r if r in RETENES else "normal"

    # ------------------------------------------------------------------ la banda
    def deuda(self, banda):
        return int(_num((self.st.deudas or {}).get(banda), 0))

    def deudas(self):
        return {b: int(_num(n, 0)) for b, n in (self.st.deudas or {}).items() if int(_num(n, 0)) > 0}

    def motivo_banda(self, banda):
        """Por qué esta banda no te da mercancía, o cadena vacía."""
        if self.deuda(banda):
            return tr("{banda} no te da nada hasta que les pagues los {euros} que les debes.").format(banda=banda, euros=euros(self.deuda(banda)))
        if self.p.rep_banda(banda) < AJ("rep_minima"):
            return AJ.frase("frases_no_se_fian", banda=banda)
        return ""

    def perder(self, banda, valor):
        """Un cargamento perdido: era también el dinero de la banda. Pierde la confianza en ti y te reclama una parte."""
        st = self.st
        st.perdidos = int(st.perdidos) + 1
        tuyos = self.p.sis.estilos.al_cargamento_perdido()      # con el contrabando como estilo, los tuyos pierden confianza (estilos.py)
        if _cfg(self.p, "banda_confianza", True) is not True:
            return tuyos.strip()
        menos = AJ("rep_perdida") + AJ("rep_perdida_mil") * valor / 1000.0
        self.p.cambiar_rep_banda(banda, -menos)
        deuda = int(round(valor * AJ("deuda_pct") / 100.0))
        if deuda > 0:
            st.deudas = dict(st.deudas or {})
            st.deudas[banda] = self.deuda(banda) + deuda
        self.p.son("mision_fallo", cat="interfaz")
        return AJ.frase("frases_perdida", banda=banda, valor=euros(valor), deuda=euros(deuda)) + tuyos

    def saldar(self, banda):
        n = self.deuda(banda)
        if not n:
            return tr("No le debes nada a {banda}.").format(banda=banda)
        if not self.p.pagar(n):
            return ""
        self.st.deudas = {b: x for b, x in (self.st.deudas or {}).items() if b != banda}
        self.p.cambiar_rep_banda(banda, AJ("rep_saldar"))
        self.p.son("banda_caja", cat="interfaz")
        return AJ.frase("frases_saldar", banda=banda, euros=euros(n))

    def _hechos_hoy(self):
        hoy = self.st.hoy if isinstance(self.st.hoy, dict) else {}
        if hoy.get("dia") != self.p.dia:
            hoy = {"dia": self.p.dia, "hechos": []}
            self.st.hoy = hoy
        return hoy["hechos"]

    def _ofertas(self, medio, clave, n):
        p = self.p
        lista = alijos(p.datos, medio)
        hechos = self._hechos_hoy()
        rng = random.Random(f"alijos:{medio}:{p.j.semilla}:{p.dia}:{clave}")
        out, cand = [], list(lista)
        while cand and len(out) < max(1, int(n)):
            o = rng.choices(cand, weights=[x["peso"] or 0.01 for x in cand])[0]
            cand.remove(o)
            if o["id"] not in hechos:
                out.append(o)
        return out

    # ------------------------------------------------------------------ esconder mercancía en el tráiler
    def alijo(self):
        return self.st.alijo or {}

    def ofertas(self, l):
        """La mercancía que las bandas quieren mover hoy desde esta central."""
        return self._ofertas("trailer", l.id, AJ.entero("ofertas"))

    def motivo_esconder(self, o):
        car = self.p.sis.carretera
        if not self.activo("contrabando_trailer"):
            return tr("Con la mercancía de las bandas quitada en Opciones, aquí nadie te ofrece nada.")
        if self.alijo():
            return tr("Ya llevas mercancía escondida. Entrégala antes.")
        if not car.encargo():
            return tr("Primero carga un encargo: la mercancía va escondida entre la carga buena.")
        if not C.es_trailer(self.j.veh):
            return tr("Tienes que estar al volante del tráiler cargado.")
        return self.motivo_banda(o["banda"])

    def esconder(self, o):
        """Mete la mercancía de la banda entre la carga del tráiler. Devuelve lo que se dice."""
        motivo = self.motivo_esconder(o)
        if motivo:
            self.p.app.son("error")
            return motivo
        p = self.p
        p.son("carga_cajas", vol=0.6)
        p.pasar_horas(AJ("esconder_minutos") / 60.0)
        self.st.alijo = {"id": o["id"], "nombre": o["nombre"], "banda": o["banda"], "valor": o["valor"], "paga": o["paga"], "sospecha": o["sospecha"]}
        self._hechos_hoy().append(o["id"])
        return AJ.frase("frases_esconder", banda=o["banda"], nombre=o["nombre"])

    def alijo_txt(self):
        a = self.alijo()
        if not a:
            return tr("No llevas nada escondido.")
        return tr("Llevas escondido {nombre}, de {banda}: vale {valor} y te pagan {paga} al entregarlo.").format(
            nombre=a["nombre"], banda=a["banda"], valor=euros(int(a["valor"])), paga=euros(int(a["paga"])))

    def al_entregar(self, l):
        """carretera.entregar: el encargo ha llegado, y con él lo escondido."""
        a = self.alijo()
        if not a:
            return
        p, st = self.p, self.st
        st.alijo = {}
        st.entregas = int(st.entregas) + 1
        paga = int(round(int(a["paga"]) * p.sis.estilos.factor("contrabando_paga")))      # con el contrabando como estilo, más (estilos.py)
        p.hon_negro(paga)
        p.j.dinero += paga
        p.j.stats["dinero_ganado"] = p.j.stats.get("dinero_ganado", 0) + paga
        p.son("dinero", cat="interfaz")
        p.cambiar_rep_banda(a["banda"], AJ("rep_entrega"))
        p.decir(AJ.frase("frases_entrega", destino=l.nombre, banda=a["banda"], euros=euros(paga)) + p.sis.estilos.nota("contrabando_paga"))

    def al_anular(self):
        """carretera.cancelar: sin encargo, la banda se lleva lo suyo, sin pérdidas."""
        a = self.alijo()
        if a:
            self.st.alijo = {}
            self.p.decir(AJ.frase("frases_anula", banda=a["banda"]))

    def perder_alijo(self):
        """Lo escondido se ha perdido (requisado, derramado o abandonado). Devuelve lo que dice la banda."""
        a = self.alijo()
        if not a:
            return ""
        self.st.alijo = {}
        return self.perder(a["banda"], int(a["valor"]))

    def _pillado(self, texto):
        """Te han encontrado la mercancía: requisada, multa y antecedente."""
        p = self.p
        multa = AJ.entero("pillado_multa")
        p.son("esposas", cat="interfaz")
        p.imp_multa(multa)
        p.imp_pillado(tr("Contrabando escondido en un tráiler"), AJ.entero("pillado_gravedad"), AJ("pillado_prestigio"))
        p.j.stats["decomisos"] = p.j.stats.get("decomisos", 0) + 1
        return " ".join(x for x in (texto.replace("{multa}", euros(multa)), self.perder_alijo()) if x)

    def al_control(self, azar=_AZAR):
        """carretera.control_al_llegar: el control de la báscula también puede mirar la caja."""
        if not self.alijo() or azar.random() * 100 >= AJ("registro_control_pct"):
            return False
        self.p.decir(self._pillado(AJ.frase("frases_control") + " " + tr("Multa de {multa}.")))
        return True

    # ------------------------------------------------------------------ los retenes
    def km_reten(self, total, azar=_AZAR):
        """Dónde hay un retén en este viaje, en kilómetros, o None. Solo con algo escondido."""
        if not self.alijo() or not C.es_trailer(self.j.veh) or not self.activo("contrabando_trailer") or self.rigor() == "sin" or not retenes(self.p.datos):
            return None
        pct = AJ("reten_pct") * {"blandos": AJ("blandos_reten_pct"), "duros": AJ("duros_reten_pct")}.get(self.rigor(), 100.0) / 100.0
        pct *= self.p.sis.estilos.factor_reten()                 # el contrabando como estilo, y la red pagada (estilos.py)
        if azar.random() * 100 >= pct:
            return None
        return total * azar.uniform(0.25, 0.8)

    def elegir_reten(self, azar=_AZAR):
        """Qué retén te toca: cuanto más sospechosa la mercancía, y más duros los retenes en Opciones, más fácil uno difícil."""
        lista = retenes(self.p.datos)
        if not lista:
            return None
        duro = {"blandos": AJ("blandos_duro_pct"), "duros": AJ("duros_duro_pct")}.get(self.rigor(), 100.0) / 100.0
        sospecha = 1.0 + float(self.alijo().get("sospecha", 0)) * AJ("sospecha_factor") / 100.0
        pesos = [max(0.0, _num(r.get("peso"), 1)) * (1.0 if r["tipo"] == "barato" else duro * sospecha) for r in lista]
        if sum(pesos) <= 0:
            pesos = [1.0] * len(lista)
        r = azar.choices(lista, weights=pesos)[0]
        return {"id": str(r["id"]), "tipo": r["tipo"], "texto": str(r.get("texto") or ""), "soborno": max(0, int(_num(r.get("soborno"), 200))),
                "sonido": str(r.get("sonido") or "sirena")}

    def pide(self, r):
        """Lo que pide el agente: lo suyo, o más si nota algo raro."""
        return int(round(r["soborno"] * (AJ("sospecha_pide_pct") / 100.0 if r["tipo"] == "sospecha" else 1.0)))

    def sobornar(self, n):
        """Pagar al agente y seguir. Devuelve (hecho, texto)."""
        if not self.p.pagar(n):
            return False, ""
        self.p.son("dinero", cat="interfaz", vol=0.5)
        self.st.sobornos = int(self.st.sobornos) + n
        return True, AJ.frase("frases_soborno_ok")

    def regatear(self, r, azar=_AZAR):
        """Ofrecer lo de siempre al que pide más: a veces lo coge. Devuelve (hecho, texto); sin hecho, quiere abrir la caja."""
        if azar.random() * 100 < AJ("regateo_pct"):
            return self.sobornar(r["soborno"])
        self.p.son("error")
        return False, AJ.frase("frases_regateo_no")

    def registro(self, pct, azar=_AZAR):
        """Que abran la caja: con suerte no lo ven. Devuelve (pasa, texto)."""
        self.p.son("puertas_abrir", cat="interfaz", vol=0.6)
        if azar.random() * 100 >= pct:
            return True, AJ.frase("frases_registro_bien")
        return False, self._pillado(AJ.frase("frases_registro_mal"))

    def saltar(self, azar=_AZAR):
        """Saltarse el retén acelerando. Devuelve (pasa, texto)."""
        p, v = self.p, self.j.veh
        p.son("sirena", cat="interfaz", vol=0.7)
        if v is not None and AJ("saltar_dano"):
            v.salud = max(1.0, float(v.salud) - AJ("saltar_dano"))
        if azar.random() * 100 < AJ("saltar_pct"):
            if AJ.entero("saltar_busqueda"):
                p.poner_busqueda(AJ.entero("saltar_busqueda"))
            return True, AJ.frase("frases_saltar_ok")
        return False, self._pillado(AJ.frase("frases_saltar_mal") + " " + tr("Multa de {multa}."))

    def abandonar(self, lugar):
        """Dejar el tráiler con todo dentro y huir a pie: pierdes el tráiler, el encargo y lo escondido."""
        p, j = self.p, self.j
        v = j.veh
        if v is not None:
            p.salir_vehiculo(forzado=True)
            p.quitar_vehiculo(v)
        j.carretera.encargo = {}
        horas = AJ("abandonar_horas")
        if horas:
            p.pasar_horas(horas)
        if AJ.entero("abandonar_busqueda"):
            p.poner_busqueda(AJ.entero("abandonar_busqueda"))
        p.son("puerta_coche", cat="interfaz")
        texto = AJ.frase("frases_abandonar", horas=C.km_txt(horas), lugar=lugar)
        return " ".join(x for x in (texto, self.perder_alijo()) if x)

    # ------------------------------------------------------------------ los cargamentos por avión
    def motivo_avion(self):
        if not self.activo("contrabando_avion"):
            return tr("Con los cargamentos por avión quitados en Opciones, no hay vuelos.")
        if int(self.st.entregas) < AJ.entero("avion_entregas"):
            return tr("Aún no te confían un avión: entrega antes {n} cargamentos escondidos en un tráiler. Llevas {k}.").format(
                n=AJ.entero("avion_entregas"), k=int(self.st.entregas))
        return ""

    def vuelos(self, l):
        """Los cargamentos por avión de hoy, para el almacén `l`."""
        return self._ofertas("avion", l.id, AJ.entero("avion_ofertas"))

    def parte(self, o):
        return max(1, int(round(o["cajas"] * AJ("avion_parte_pct") / 100.0)))

    def motivo_vuelo(self, o):
        p = self.p
        m = self.motivo_avion() or self.motivo_banda(o["banda"])
        if m:
            return m
        if p.rep_banda(o["banda"]) < AJ("avion_rep"):
            return tr("{banda} aún no se fía tanto de ti como para un avión: os falta confianza.").format(banda=o["banda"])
        if p.mision or p.trabajo:
            return tr("Termina antes lo que tienes entre manos.")
        from . import imperio as I
        if int(p.con()["cajas"]) + self.parte(o) > p.sis.seguridad.tope("almacen", I.AJ_CON.entero("almacen_tope")):
            return tr("No te caben {n} cajas más en el almacén: vende antes, o llévalas a una trastienda.").format(n=self.parte(o))
        return ""

    def precio_pista(self, pago):
        return {"normal": AJ.entero("avion_soborno"), "generoso": AJ.entero("avion_generoso")}.get(pago, 0)

    def riesgo_pista(self, pago):
        return {"normal": AJ("avion_riesgo"), "generoso": AJ("avion_riesgo_generoso")}.get(pago, AJ("avion_riesgo_sin")) * self.p.sis.estilos.factor("riesgo_avion")

    def despegar(self, o, pago, azar=_AZAR):
        """Paga a los agentes de la pista y despega. Devuelve (estado, texto): «nuevo» si hay un agente que no conoces y
        hay que decidir, «hecho» si ya se ha resuelto, o «no» si no se ha podido."""
        motivo = self.motivo_vuelo(o)
        if motivo:
            self.p.app.son("error")
            return "no", motivo
        if not self.p.pagar(self.precio_pista(pago)):
            return "no", ""
        p = self.p
        self._hechos_hoy().append(o["id"])
        p.son("avion_despegue", cat="interfaz", vol=0.7)
        texto = AJ.frase("frases_avion_despega")
        if pago != "generoso" and azar.random() * 100 < AJ("avion_nuevo_pct"):
            p.son("emisora", cat="interfaz", vol=0.5)
            return "nuevo", texto + " " + AJ.frase("frases_avion_nuevo", euros=euros(AJ.entero("avion_nuevo_pide")))
        return "hecho", texto + " " + self.aterrizar(o, self.riesgo_pista(pago), azar)

    def agente_nuevo(self, o, pago, que, azar=_AZAR):
        """El agente que no conoces: «pagar», «no» (el riesgo sube) o «volver» (el avión da la vuelta). Devuelve el texto."""
        p = self.p
        if que == "volver":
            p.cambiar_rep_banda(o["banda"], -AJ("rep_aborta"))
            return AJ.frase("frases_avion_aborta", banda=o["banda"])
        riesgo = self.riesgo_pista(pago)
        if que == "pagar":
            if not p.pagar(AJ.entero("avion_nuevo_pide")):
                return self.agente_nuevo(o, pago, "no", azar)
        else:
            riesgo = AJ("avion_riesgo_sin")
        return self.aterrizar(o, riesgo, azar)

    def aterrizar(self, o, riesgo, azar=_AZAR):
        p, st = self.p, self.st
        p.pasar_horas(AJ("avion_horas"))
        if azar.random() * 100 < riesgo:
            multa = AJ.entero("avion_multa")
            p.son("sirena", cat="interfaz", vol=0.7)
            p.imp_multa(multa)
            p.imp_pillado(tr("Contrabando por avión"), AJ.entero("pillado_gravedad") + 1, AJ("pillado_prestigio"))
            if AJ.entero("avion_busqueda"):
                p.poner_busqueda(AJ.entero("avion_busqueda"))
            p.j.stats["decomisos"] = p.j.stats.get("decomisos", 0) + 1
            return " ".join(x for x in (AJ.frase("frases_avion_mal", multa=euros(multa)), self.perder(o["banda"], o["valor"])) if x)
        n = self.parte(o)
        c = p.con()
        valor = o["valor"] / max(1, o["cajas"])
        c["valor"] = (float(c.get("valor", 0.0)) * int(c["cajas"]) + valor * n) / max(1, int(c["cajas"]) + n)
        c["cajas"] = int(c["cajas"]) + n
        st.vuelos = int(st.vuelos) + 1
        p.j.stats["cajas_contrabando"] = p.j.stats.get("cajas_contrabando", 0) + n
        p.son("aterrizaje", cat="interfaz", vol=0.6)
        p.son("carga_cajas", cat="interfaz", vol=0.6)
        p.cambiar_rep_banda(o["banda"], AJ("rep_vuelo"))
        return AJ.frase("frases_avion_ok", n=n, banda=o["banda"])

    # ------------------------------------------------------------------ las trastiendas ocultas
    def puede_trastienda(self, l):
        """¿Se puede tener una trastienda en este negocio? Tuyo, que no sea una discoteca (tiene su sótano) y con un almacén."""
        p = self.p
        return (self.activo("trastiendas") and l is not None and l.id in p.j.propiedades and not p.es_discoteca(l)
                and not p.imp_motivo() and bool(p.imp_tuyos("contrabando")))

    def trastienda(self, l):
        """Las cajas de la trastienda de este negocio, o None si no tiene."""
        n = (self.st.trastiendas or {}).get(l.id)
        return None if n is None else int(_num(n, 0))

    def construir(self, l):
        if self.trastienda(l) is not None:
            return tr("Ya tiene su trastienda.")
        if not self.p.pagar(AJ.entero("trastienda_precio")):
            return ""
        self.st.trastiendas = dict(self.st.trastiendas or {}, **{l.id: 0})
        self.p.son("martillo", cat="interfaz")
        return AJ.frase("frases_trastienda", lugar=l.nombre)

    def mover(self, l, n):
        """Bajar cajas del almacén a la trastienda (n positivo) o subirlas al almacén (n negativo). Devuelve el texto."""
        p = self.p
        hay = self.trastienda(l)
        if hay is None:
            return tr("Este negocio no tiene trastienda.")
        c = p.con()
        k = min(n, int(c["cajas"]), AJ.entero("trastienda_tope") - hay) if n > 0 else -min(-n, hay)
        if k == 0:
            p.app.son("error")
            return tr("No hay nada que mover, o la trastienda está llena.")
        c["cajas"] = int(c["cajas"]) - k
        self.st.trastiendas = dict(self.st.trastiendas, **{l.id: hay + k})
        p.son("carga_cajas", cat="interfaz", vol=0.6)
        return tr("Tu gente mueve {n} cajas. En la trastienda hay {t} y en el almacén {a}.").format(n=abs(k), t=hay + k, a=c["cajas"])

    def _al_dia(self, dia):
        """Cada medianoche: las trastiendas de negocios que ya no son tuyos se vacían al almacén, y alguna inspección."""
        p = self.p
        if self.en_linea() or not self.st.trastiendas:
            return
        quedan = {}
        for lid, n in dict(self.st.trastiendas).items():
            n = int(_num(n, 0))
            l = p.lugares.get(lid)
            if l is None or lid not in p.j.propiedades:
                if n:
                    p.con()["cajas"] = int(p.con()["cajas"]) + n
                    p.decir(AJ.frase("frases_trastienda_vendida", lugar=l.nombre if l else lid, n=n))
                continue
            if n and _AZAR.random() * 100 < AJ("trastienda_redada_base") + n * AJ("trastienda_redada_caja"):
                multa = AJ.entero("trastienda_multa")
                p.imp_multa(multa)
                p.son("redada", cat="interfaz")
                p.imp_pillado(tr("Contrabando escondido en un negocio"), 1, AJ("pillado_prestigio"))
                p.decir(AJ.frase("frases_trastienda_redada", lugar=l.nombre, n=n, multa=euros(multa)))
                n = 0
            quedan[lid] = n
        self.st.trastiendas = quedan


def opciones(si_no, lista_p, D):
    """Las opciones, en La calle: gente, policía y bandas (menus_opciones.py)."""
    return [si_no("contrabando_trailer", tr("Mercancía de las bandas escondida en los tráileres"),
                  tr("Con sí, que es lo de serie, con un encargo cargado en el tráiler, en la central de cargas las bandas te ofrecen esconder su "
                     "mercancía entre la carga: tabaco sin precinto, piezas robadas, armas desmontadas... Si llega al destino, cobras al descargar, en "
                     "negro. Al conducir la carretera con algo escondido puede haber retenes. Con no, nadie te lo ofrece. Hacen falta los tráileres.")),
            lista_p("retenes", tr("Los retenes de la carretera"),
                    {"normal": tr("normales"), "blandos": tr("blandos"), "duros": tr("duros"), "sin": tr("sin retenes")},
                    tr("Al conducir con mercancía escondida puede haber un retén: unos agentes se arreglan con un soborno pequeño, otros notan algo raro "
                       "y piden más, y otros no aceptan dinero, y entonces decides: dejar que abran la caja, dar la vuelta, saltarte el retén o abandonar "
                       "el tráiler y huir a pie. Con normales, que es lo de serie, hay de todo. Con blandos, hay menos y casi todos se arreglan con poco "
                       "dinero. Con duros, hay más y muchos no aceptan nada. Con sin retenes, nunca te paran. Cámbialo con las flechas izquierda y derecha."),
                    depende=D("contrabando_trailer")),
            si_no("contrabando_avion", tr("Cargamentos de contrabando por avión"),
                  tr("Con sí, que es lo de serie, cuando una banda se fía de ti y has entregado unos cuantos cargamentos en tráiler, desde tu almacén "
                     "de contrabando se mueven cargamentos grandes por avión: pagas a los agentes de la pista, poco, lo normal o generoso, y cuanto "
                     "menos pagas, más riesgo. A veces hay de guardia un agente que no conoces y hay que decidir. Las cajas van a tu almacén. "
                     "Con no, no hay vuelos.")),
            si_no("trastiendas", tr("Trastiendas ocultas en tus negocios"),
                  tr("Con sí, que es lo de serie, si tienes un almacén de contrabando, en tus negocios puedes levantar una trastienda oculta, detrás "
                     "de una pared falsa, y guardar allí cajas del almacén. Las redadas del almacén no las encuentran, aunque alguna inspección puede "
                     "dar con ella. Con no, no hay trastiendas.")),
            si_no("banda_confianza", tr("Las bandas pierden la confianza si pierdes su mercancía"),
                  tr("Con sí, que es lo de serie, la mercancía escondida y los cargamentos por avión son también dinero de una banda: si te la "
                     "requisan, la abandonas o se derrama, la banda se fía menos de ti y te reclama una parte. Hasta que no la pagas, no te da más. "
                     "Con no, solo pierdes tú."))]
