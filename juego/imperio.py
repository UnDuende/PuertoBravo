"""Negocios del crimen más grandes (1.8.0): exportar coches, contrabando por mar y aire, un taller de armas, discotecas y el
sabotaje que mueve la bolsa.

- Exportar coches. En el puerto hay una nave que se compra. Cada pocos días llegan pedidos de clientes de fuera: un modelo
  concreto, y más dinero por los raros y por los que llegan en buen estado. Los coches se roban por encargo desde la nave
  o se traen conduciendo, y se embarcan juntos. Al embarcar puede haber inspección de aduanas: untar al inspector la hace
  menos probable. Si pillan la carga, se pierde, la policía te busca y la nave queda precintada unos días.
- Contrabando por mar y aire. Con un almacén tuyo, cada noche hay rutas: un pesquero o un carguero que esperan en el mar,
  o una avioneta que deja la carga en una pista escondida. Se recogen las cajas y se llevan al almacén. En el mar pueden
  verte los guardacostas, y hay que huir de su patrullera; volando alto te ve el radar; por carretera hay controles. Las
  cajas se venden después, a un precio que cambia cada día, y si guardas muchas, puede haber redada.
- Tráfico de armas. Un taller oculto que se compra y se abastece de material: fabrica armas cada noche. Las bandas hacen
  pedidos, que se entregan en persona (a veces es una trampa, a veces aparece la policía), y lo que sobra se vende suelto.
  Cuanto más vendes, más se habla, y más fácil es una redada.
- La discoteca. Las discotecas que se compran como negocio (las marcadas en los datos) se dirigen: DJ, seguridad, música,
  promociones y un sótano donde guardar cajas y armas. Cada noche dan más o menos según su fama, la música de moda y lo
  que haya pasado.
- Blanqueo. La nave, el almacén, el taller y la discoteca son formas nuevas de blanquear dinero negro, cada una con su
  tope al día, su comisión y su riesgo.
- Sabotaje. Las empresas de la bolsa tienen locales y camiones (bolsa.py): desde uno de sus locales se puede sabotear
  uno de sus camiones o destrozar el local, y sus acciones caen.

Todo lo ilegal tiene consecuencias: búsqueda de la policía, antecedentes, prestigio entre los vecinos y fama en la calle.
En un servidor en línea no hay nada de esto: el dinero lo arbitra el servidor. Los números, las frases, los pedidos, las
rutas, las bandas que piden armas y las opciones de la discoteca están en los datos (vida.json: exportacion,
encargos_exportacion, contrabando, rutas_contrabando, taller_armas, pedidos_armas, discoteca y discoteca_opciones).
"""
from .i18n import tr
import math
import random

from . import gente as G
from . import taller_modelos
from . import venta_lugares
from .ajustes import Ajustes

TIPOS = ("exportacion", "contrabando", "taller_armas")           # los locales del crimen que se compran
MEDIOS = ("mar", "aire")
TIPOS_DISCO = ("dj", "seguridad", "musica", "promocion")
_BLANQUEO = {"blanqueo_max": 4000, "blanqueo_comision": 15, "blanqueo_riesgo": 4}

AJ_EXP = Ajustes("exportacion", {
    "plazas": 6, "pedidos": 4, "pedido_dias_min": 3, "pedido_dias_max": 6, "pago_pct": 80, "rareza_pct": 40, "estado_min": 45,
    "inspeccion_base": 8, "inspeccion_coche": 3, "inspeccion_calor": 4, "calor_envio": 2, "calor_baja": 1, "soborno_pct": 10, "soborno_quita": 60,
    "decomiso_busqueda": 3, "precinto_dias": 3, "prestigio_pillado": 4, "fama_envio": 1, "envio_horas": 2, "mercado_min": 85, "mercado_max": 120,
    **_BLANQUEO,
}, {
    "frases_dejar": [tr("Metes el {modelo} en la nave. El del portón le echa un vistazo: «{estado}. Para el pedido, vale».")],
    "frases_no_pedido": [tr("Aquí solo entra lo que piden los clientes. Un {modelo} no lo ha pedido nadie esta semana.")],
    "frases_lleno": [tr("La nave está llena: embarca la carga antes de traer más.")],
    "frases_embarque": [tr("El contenedor sube al carguero entre el ruido de las grúas. Sale con {n} coches dentro.")],
    "frases_pago": [tr("Los compradores de fuera pagan: {euros} euros, en un maletín.")],
    "frases_inspeccion": [tr("¡Inspección de aduanas! Abren el contenedor y encuentran los coches robados. Lo pierdes todo y la policía ya va hacia la nave.")],
    "frases_soborno": [tr("Le pasas un sobre al inspector. Mira hacia otro lado mientras pasa el contenedor.")],
    "frases_precinto": [tr("La nave está precintada por la policía. Vuelve dentro de {dias}.")],
}, cero=("inspeccion_base", "inspeccion_coche", "inspeccion_calor", "calor_envio", "calor_baja", "soborno_quita", "decomiso_busqueda", "precinto_dias",
         "prestigio_pillado", "fama_envio", "envio_horas", "rareza_pct", "estado_min", "blanqueo_comision", "blanqueo_riesgo", "blanqueo_max"))

AJ_CON = Ajustes("contrabando", {
    "rutas_dia": 3, "vigia_cada": 8, "dia_pct": 200, "lluvia_pct": 50, "rapido_pct": 150, "rapido_vel": 9,
    "gc_dist": 160, "gc_vel": 9, "gc_atrapa": 25, "gc_escapa": 320, "gc_tope": 60, "radar_seg": 6, "radar_nivel": 3, "control_prob": 35, "control_nivel": 2,
    "decomiso_multa": 1500, "decomiso_busqueda": 2, "almacen_tope": 60, "mercado_min": 80, "mercado_max": 125, "venta_lote": 5,
    "redada_base": 2, "redada_caja": 0.15, "redada_calor": 3, "calor_viaje": 2, "calor_baja": 1, "redada_multa": 2000, "prestigio_redada": 5, "fama_viaje": 1,
    **dict(_BLANQUEO, blanqueo_max=5000, blanqueo_comision=20, blanqueo_riesgo=5),
}, {
    "frases_carga": [tr("Unas manos te pasan {n} cajas de {mercancia}. Nadie dice su nombre.")],
    "frases_guardacostas": [tr("¡Guardacostas! Un foco barre el agua y una patrullera viene hacia ti. Aléjate a toda máquina.")],
    "frases_gc_cerca": [tr("¡La patrullera está a {metros}!")],
    "frases_gc_pierde": [tr("La patrullera apaga el foco y da la vuelta. Les has perdido.")],
    "frases_gc_atrapa": [tr("La patrullera se te pega al costado. Te requisan las cajas y te ponen una multa de {multa} euros.")],
    "frases_radar": [tr("El radar te ha pillado volando alto con la carga. En tierra ya te están esperando.")],
    "frases_control": [tr("¡Control de carretera! La Guardia ha visto algo raro en tu carga. Te siguen.")],
    "frases_control_oculto": [tr("Te paran en un control de carretera. Registran el maletero y los asientos, pero el compartimento oculto aguanta: no encuentran la carga y te dejan seguir.")],
    "frases_descarga": [tr("Descargas {n} cajas en el almacén. Ya tienes {total}.")],
    "frases_venta": [tr("Vendes {n} cajas a un comprador de confianza: {euros} euros.")],
    "frases_redada": [tr("Redada en {lugar}: la policía se lleva {n} cajas y te pone una multa de {multa} euros.")],
}, cero=("dia_pct", "lluvia_pct", "rapido_pct", "control_prob", "decomiso_multa", "decomiso_busqueda", "redada_base", "redada_caja", "redada_calor", "calor_viaje",
         "calor_baja", "redada_multa", "prestigio_redada", "fama_viaje", "blanqueo_comision", "blanqueo_riesgo", "blanqueo_max"))

AJ_ARM = Ajustes("taller_armas", {
    "material_precio": 80, "material_por_arma": 2, "produccion_dia": 3, "material_tope": 60, "armas_tope": 30, "pedidos": 3, "pedido_dias": 3,
    "emboscada_prob": 15, "policia_prob": 15, "redada_base": 1, "redada_calor": 1.5, "calor_venta": 1, "calor_baja": 2, "redada_multa": 3000, "redada_busqueda": 3,
    "precinto_dias": 4, "prestigio_redada": 6, "rep_banda": 4, "fama_entrega": 1, "suelto_precio_pct": 60, "suelto_calor": 2, "suelto_lote": 2,
    **dict(_BLANQUEO, blanqueo_max=3000, blanqueo_comision=22, blanqueo_riesgo=6),
}, {
    "frases_produccion": [tr("En el taller, el torno no ha parado: {n} armas más, sin número de serie. Tienes {total}.")],
    "frases_sin_material": [tr("El taller está parado: no queda material. Compra más para que siga fabricando.")],
    "frases_entrega": [tr("{banda} cuenta las {n} armas y te paga {euros} euros. «Volveremos a llamar».")],
    "frases_emboscada": [tr("Era una trampa: los de {banda} quieren las armas sin pagar.")],
    "frases_policia": [tr("¡Policía! Alguien se ha ido de la lengua sobre la entrega.")],
    "frases_redada": [tr("Redada en {lugar}: la policía se lleva {n} armas y el material. Multa de {multa} euros y el taller precintado.")],
    "frases_suelto": [tr("Vendes {n} armas a compradores sueltos: {euros} euros. No preguntas para qué las quieren.")],
}, cero=("emboscada_prob", "policia_prob", "redada_base", "redada_calor", "calor_venta", "calor_baja", "redada_multa", "redada_busqueda", "precinto_dias",
         "prestigio_redada", "rep_banda", "fama_entrega", "suelto_calor", "blanqueo_comision", "blanqueo_riesgo", "blanqueo_max"))

AJ_DIS = Ajustes("discoteca", {
    "fama_inicial": 40, "fama_decae": 3, "ingreso_fama": 80, "moda_pct": 25, "moda_dias": 7, "incidente_prob": 25, "incidente_fama": 8,
    "redada_prob": 4, "redada_multa": 1500, "sotano_tope": 40, "prestigio_redada": 3,
    **dict(_BLANQUEO, blanqueo_max=6000, blanqueo_comision=12, blanqueo_riesgo=3),
}, {
    "frases_noche": [tr("Noche en {lugar}: {gente}. La caja suma {euros} euros.")],
    "frases_incidente": [tr("Pelea en la pista de {lugar}. Sin seguridad, acaba en la calle y en boca de todos.")],
    "frases_incidente_parado": [tr("Los de seguridad de {lugar} sacan a un borracho antes de que monte un lío.")],
    "frases_moda": [tr("Cambia la moda de la noche: esta semana, lo que más se baila en la ciudad es {musica}.")],
    "frases_moda_tuya": [tr("{lugar} sigue con {tuya}, la música que elegiste; esta semana se lleva {musica}. Tu música no cambia: solo te pierdes el público extra de la moda.")],
    "frases_moda_coincide": [tr("{lugar} ya pone {musica}, justo lo que se lleva esta semana: viene un {pct} por ciento más de gente.")],
    "frases_promo": [tr("Empieza la promoción de {lugar}: {promo}.")],
    "frases_redada": [tr("Redada antidroga en {lugar}: cierran la noche, multa de {multa} euros, y miran el sótano.")],
}, cero=("fama_decae", "ingreso_fama", "moda_pct", "incidente_prob", "incidente_fama", "redada_prob", "redada_multa", "prestigio_redada",
         "blanqueo_comision", "blanqueo_riesgo", "blanqueo_max"))

AJUSTES = {"exportacion": AJ_EXP, "contrabando": AJ_CON, "taller_armas": AJ_ARM, "discoteca": AJ_DIS}

# Una copia mínima de serie, por si los datos no traen las listas.
_SERIE_ENCARGOS = [{"id": "exp_sedan", "modelo": "sedan", "rareza": 0, "peso": 10, "desc": tr("Una flota de taxis de fuera busca sedanes.")},
                   {"id": "exp_deportivo", "modelo": "deportivo", "rareza": 2, "peso": 3, "desc": tr("Un coleccionista discreto.")}]
_SERIE_RUTAS = [{"id": "pesquero", "nombre": tr("El pesquero de la Punta Negra"), "medio": "mar", "recogida": "mar_cita_pesquero", "cajas_min": 4, "cajas_max": 8,
                 "valor_min": 250, "valor_max": 420, "riesgo": 15, "desde": 22, "hasta": 5, "mercancia": tr("tabaco sin precinto"), "desc": ""}]
_SERIE_PEDIDOS = [{"id": "pa_calaveras", "banda": tr("Los Calaveras"), "arma": "pistola", "n_min": 3, "n_max": 6, "precio": 450, "desc": ""}]
_SERIE_OPCIONES = [{"id": "pop", "tipo": "musica", "nombre": tr("pop de siempre"), "publico": 8, "desc": ""}]
ENCARGOS, RUTAS, PEDIDOS, OPCIONES = [], [], [], []


def _num(d, k, serie, minimo=None):
    try:
        n = float(d.get(k, serie))
    except (TypeError, ValueError):
        n = float(serie)
    return n if minimo is None else max(minimo, n)


def configurar(datos):
    """Las listas de los datos (y de los mods). Lo que venga mal se salta; sin nada válido, la copia de serie."""
    enc = []
    for x in datos.get("encargos_exportacion") or []:
        if isinstance(x, dict) and x.get("id") and x.get("modelo"):
            enc.append({"id": str(x["id"]), "modelo": str(x["modelo"]), "rareza": int(_num(x, "rareza", 0, 0)), "peso": _num(x, "peso", 1, 0), "desc": str(x.get("desc") or "")})
    ENCARGOS[:] = enc or [dict(x) for x in _SERIE_ENCARGOS]
    rut = []
    for x in datos.get("rutas_contrabando") or []:
        if isinstance(x, dict) and x.get("id") and x.get("recogida") and x.get("medio") in MEDIOS:
            rut.append({"id": str(x["id"]), "nombre": str(x.get("nombre") or x["id"]), "medio": x["medio"], "recogida": str(x["recogida"]),
                        "cajas_min": int(_num(x, "cajas_min", 3, 1)), "cajas_max": int(_num(x, "cajas_max", 6, 1)),
                        "valor_min": int(_num(x, "valor_min", 250, 0)), "valor_max": int(_num(x, "valor_max", 400, 0)), "riesgo": _num(x, "riesgo", 15, 0),
                        "desde": int(_num(x, "desde", 22, 0)) % 24, "hasta": int(_num(x, "hasta", 5, 0)) % 25,
                        "mercancia": str(x.get("mercancia") or tr("mercancía")), "desc": str(x.get("desc") or "")})
    RUTAS[:] = rut or [dict(x) for x in _SERIE_RUTAS]
    ped = []
    for x in datos.get("pedidos_armas") or []:
        if isinstance(x, dict) and x.get("id") and x.get("banda"):
            ped.append({"id": str(x["id"]), "banda": str(x["banda"]), "arma": str(x.get("arma") or "pistola"), "n_min": int(_num(x, "n_min", 2, 1)),
                        "n_max": int(_num(x, "n_max", 4, 1)), "precio": int(_num(x, "precio", 500, 0)), "desc": str(x.get("desc") or "")})
    PEDIDOS[:] = ped or [dict(x) for x in _SERIE_PEDIDOS]
    ops = []
    for x in datos.get("discoteca_opciones") or []:
        if isinstance(x, dict) and x.get("id") and x.get("tipo") in TIPOS_DISCO:
            ops.append({"id": str(x["id"]), "tipo": x["tipo"], "nombre": str(x.get("nombre") or x["id"]), "desc": str(x.get("desc") or ""),
                        "coste": int(_num(x, "coste", 0, 0)), "fama": _num(x, "fama", 0), "seguridad": _num(x, "seguridad", 0, 0), "dias": int(_num(x, "dias", 1, 1)),
                        "publico": _num(x, "publico", 0), "musicas": [str(m) for m in x.get("musicas") or []]})
    OPCIONES[:] = ops or [dict(x) for x in _SERIE_OPCIONES]


def opciones_disco(tipo):
    return [o for o in OPCIONES if o["tipo"] == tipo]


def opcion_disco(ident):
    return next((o for o in OPCIONES if o["id"] == ident), None)


def _dias(n):
    n = int(n)
    return tr("un día") if n == 1 else tr('{n} días').format(n=n)


def _lista_txt(cosas):
    cosas = [c for c in cosas if c]
    return cosas[0] if len(cosas) == 1 else ", ".join(cosas[:-1]) + tr(" y ") + cosas[-1] if cosas else ""


def _prob(pct):
    return random.random() * 100 < pct


def hora_en(h, desde, hasta):
    """Si la hora h cae entre desde y hasta, que puede pasar por medianoche (de 22 a 5)."""
    if desde == hasta:
        return True
    return desde <= h < hasta if desde < hasta else (h >= desde or h < hasta)


class Imperio:
    """Mixin de Partida."""

    # ------------------------------------------------------------------ estado
    def imp(self):
        d = self.j.imperio
        if not isinstance(d, dict):
            d = self.j.imperio = {}
        d.setdefault("locales", [])                              # los locales del crimen que son tuyos
        d.setdefault("precinto", {})                             # {local: día hasta el que está precintado}
        d.setdefault("blanqueo", {})                             # {local: [día, euros blanqueados ese día]}
        d.setdefault("export", {"pedidos": [], "dia": -1, "coches": [], "calor": 0.0, "n": 0})
        d.setdefault("contra", {"cajas": 0, "valor": 0.0, "calor": 0.0, "hoy": {}})
        d.setdefault("armas", {"material": 0, "armas": 0, "calor": 0.0, "pedidos": [], "dia": -1})
        d.setdefault("disco", {})                                # {lugar: {"dj", "seg", "musica", "promo", "promo_hasta", "fama", "cajas", "armas", "noche"}}
        d.setdefault("moda", {"musica": "", "hasta": -1})
        return d

    def imp_motivo(self):
        """Por qué no se puede: en un servidor el dinero lo arbitra el servidor. Cadena vacía si se puede."""
        if getattr(self, "en_servidor", False):
            return tr("En un servidor en línea no hay negocios del crimen: el dinero lo arbitra el servidor.")
        return ""

    def imp_tuyo(self, l):
        return l is not None and l.id in self.imp()["locales"]

    def imp_tuyos(self, tipo):
        return [l for l in (self.lugares.get(i) for i in self.imp()["locales"]) if l is not None and l.tipo == tipo]

    def imp_comprar(self, l):
        if self.imp_motivo():
            return False, self.imp_motivo()
        if self.imp_tuyo(l):
            return False, tr("Ya es tuyo.")
        if not venta_lugares.se_vende(l):                        # nunca por cero: sin precio, no está en venta (issue 178)
            return False, venta_lugares.no_en_venta_txt(l)
        precio = venta_lugares.precio_valido(l)
        if not self.pagar(precio):
            return False, ""
        self.imp()["locales"].append(l.id)
        self.j.stats["locales_crimen"] = self.j.stats.get("locales_crimen", 0) + 1
        self.son("mision_ok", cat="interfaz")
        return True, tr('{nombre} es tuyo. Te ha costado {precio} euros.').format(nombre=l.nombre, precio=precio)

    def imp_precintado(self, l):
        """Días que le quedan precintado por la policía, o 0."""
        return max(0, int(self.imp()["precinto"].get(l.id, 0)) - self.dia + 1)

    def imp_precintar(self, l, dias):
        if dias > 0:
            self.imp()["precinto"][l.id] = self.dia + int(dias)

    def imp_multa(self, euros):
        """Una multa que se paga sí o sí: de lo que llevas y, lo que falte, del banco."""
        j = self.j
        de_mano = min(j.dinero, int(euros))
        j.dinero -= de_mano
        j.banco -= int(euros) - de_mano
        self.son("multa", cat="interfaz")

    def imp_pillado(self, texto_antecedente, gravedad, prestigio):
        """Lo que trae que te pillen: antecedente, prestigio entre los vecinos y fama en la calle."""
        self.hon_antecedente(gravedad, texto_antecedente)
        if prestigio:
            self.cambiar_ciudadania(-prestigio)

    # ------------------------------------------------------------------ blanqueo
    def imp_blanqueo_tope(self, l, aj, factor=1.0):
        hoy = self.imp()["blanqueo"].get(l.id, [self.dia, 0])
        hecho = int(hoy[1]) if int(hoy[0]) == self.dia else 0
        return max(0, int(aj("blanqueo_max") * factor) - hecho)

    def imp_blanquear(self, l, aj, cant, factor=1.0, como=""):
        """Pasar dinero negro por la caja de un negocio tuyo del crimen: facturas de exportación, ventas del almacén, encargos
        del taller o la caja de la discoteca. Sale limpio, menos la comisión, hasta un tope al día, y alguna vez llama la
        atención de Hacienda. Devuelve (euros blanqueados, texto)."""
        if not self.blanqueo_activo():
            return 0, tr("Ahora no hace falta: el dinero negro solo pesa con el nivel de consecuencias y los impuestos activados, en Opciones.")
        j = self.j
        tope = self.imp_blanqueo_tope(l, aj, factor)
        cant = min(int(cant), int(self.negro()), tope, j.dinero)
        if cant <= 0:
            return 0, tr("Hoy no puedes pasar más por aquí, o no tienes dinero negro que blanquear, o no llevas efectivo.")
        perdida = int(cant * aj("blanqueo_comision") / 100.0)
        j.dinero -= perdida
        h = self.hon()
        h["negro"] = max(0.0, h.get("negro", 0.0) - cant)
        hoy = self.imp()["blanqueo"].get(l.id, [self.dia, 0])
        self.imp()["blanqueo"][l.id] = [self.dia, (int(hoy[1]) if int(hoy[0]) == self.dia else 0) + cant]
        j.stats["blanqueado"] = j.stats.get("blanqueado", 0) + cant
        self.pasar_horas(1)
        texto = tr('{como} {cant} euros sin justificar. Se pierde un {pct} por ciento por el camino, {perdida} euros, pero {limpio} ya tienen papeles.').format(
            como=como or tr("Pasas por la caja"), cant=cant, pct=aj.entero("blanqueo_comision"), perdida=perdida, limpio=cant - perdida)
        if _prob(aj("blanqueo_riesgo")):
            self.hon_sospechar(cant / 100.0)
            if self.negocios_tuyos():
                h["inspeccion"] = self.dia + 1
            texto += " " + tr("Pero las cuentas no cuadran del todo: alguien de Hacienda empieza a hacer preguntas.")
        return cant, texto

    # ------------------------------------------------------------------ exportar coches
    def exp(self):
        return self.imp()["export"]

    def exp_plazas(self, l):
        return max(1, int(l.get("plazas", 0) or AJ_EXP.entero("plazas")))

    def exp_mercado(self):
        """Cuánto pagan hoy los de fuera, por ciento: cambia cada día."""
        rng = random.Random(f"exp:{self.j.semilla}:{self.dia}")
        return rng.uniform(AJ_EXP("mercado_min"), max(AJ_EXP("mercado_min"), AJ_EXP("mercado_max")))

    def exp_pedidos(self):
        """Los pedidos abiertos. Cada día caducan los vencidos y llegan otros hasta completar los que diga el dato; los raros
        salen menos."""
        e = self.exp()
        e["pedidos"] = [x for x in e["pedidos"] if int(x.get("hasta", 0)) >= self.dia]
        if e.get("dia") != self.dia:
            e["dia"] = self.dia
            cand = [x for x in ENCARGOS if x["modelo"] in self.modelos and x["peso"] > 0]
            rng = random.Random(f"pedidos:{self.j.semilla}:{self.dia}")
            while cand and len(e["pedidos"]) < AJ_EXP.entero("pedidos"):
                x = rng.choices(cand, weights=[c["peso"] for c in cand])[0]
                e["n"] = int(e.get("n", 0)) + 1
                e["pedidos"].append({"id": e["n"], "encargo": x["id"], "modelo": x["modelo"], "rareza": x["rareza"], "desc": x["desc"],
                                     "hasta": self.dia + rng.randint(*sorted((AJ_EXP.entero("pedido_dias_min"), AJ_EXP.entero("pedido_dias_max")))), "lleno": False})
        return e["pedidos"]

    def exp_pago(self, pedido, estado):
        """Lo que pagan por un coche de ese pedido, con ese estado (por ciento), al precio de hoy."""
        mo = self.modelos.get(pedido["modelo"]) or {}
        base = int(mo.get("valor", 0) or 0) or int(mo.get("precio", 0) or 0) // 4
        return int(base * (AJ_EXP("pago_pct") + pedido["rareza"] * AJ_EXP("rareza_pct")) / 100.0 * self.exp_mercado() / 100.0 * max(0.0, estado) / 100.0)

    def exp_rareza_txt(self, r):
        return (tr("corriente"), tr("poco corriente"), tr("raro"), tr("muy raro"))[max(0, min(3, int(r)))]

    def exp_estado_txt(self, estado):
        return tr("Como nuevo") if estado >= 90 else tr("Bien") if estado >= 70 else tr("Con golpes") if estado >= 50 else tr("Muy tocado")

    def exp_pedido_de(self, modelo):
        return next((x for x in self.exp_pedidos() if x["modelo"] == modelo and not x["lleno"]), None)

    def exp_meter(self, l, modelo, estado, nombre=None):
        """Guarda un coche en la nave para su pedido. Devuelve (hecho, texto)."""
        e = self.exp()
        pedido = self.exp_pedido_de(modelo)
        mo = self.modelos.get(modelo) or {"nombre": modelo}
        if pedido is None:
            return False, AJ_EXP.frase("frases_no_pedido", modelo=mo["nombre"])
        if len(e["coches"]) >= self.exp_plazas(l):
            return False, AJ_EXP.frase("frases_lleno")
        estado = int(round(estado))
        if estado < AJ_EXP("estado_min"):
            return False, tr('Así no lo quiere nadie: está al {estado} por ciento. Tráelo al menos al {minimo}.').format(estado=estado, minimo=AJ_EXP.entero("estado_min"))
        pedido["lleno"] = True
        e["coches"].append({"modelo": modelo, "nombre": nombre or mo["nombre"], "estado": estado, "pedido": pedido["id"]})
        self.j.stats["coches_nave"] = self.j.stats.get("coches_nave", 0) + 1
        return True, AJ_EXP.frase("frases_dejar", modelo=mo["nombre"], estado=self.exp_estado_txt(estado)) + " " + tr('Pagarían unos {euros} euros. En la nave hay {n} de {plazas}.').format(
            euros=self.exp_pago(pedido, estado), n=len(e["coches"]), plazas=self.exp_plazas(l))

    def exp_meter_vehiculo(self, l, v):
        """Has llegado a la nave montado en un coche: si está pedido, se queda dentro."""
        from . import desguace
        if getattr(v, "alquilado", False) or desguace.oficial(v) or v.tag:
            return False, desguace.por_que_no(v) if not v.tag else self.motivo_ajeno(v)
        ok, texto = self.exp_meter(l, v.modelo["id"], 100.0 * max(0.0, v.salud) / v.salud_max, v.nombre)
        if ok:
            if self.chofer and self.chofer.get("veh") is v:
                self.despedir_chofer(callar=True)
            self.salir_vehiculo(forzado=True)
            self.quitar_vehiculo(v)
            self.j.x, self.j.y = l.x, l.y
            self.son("puerta_coche")
        return ok, texto

    def exp_buscar(self, l, pedido):
        """Un encargo para llenar el pedido: el coche aparece aparcado en algún sitio; se roba y se trae a la nave, entero."""
        if self.mision or self.trabajo:
            return False, tr("Termina antes lo que tienes entre manos.")
        mo = self.modelos.get(pedido["modelo"])
        if mo is None:
            return False, tr("Ese modelo ya no existe.")
        if len(self.exp()["coches"]) >= self.exp_plazas(l):
            return False, AJ_EXP.frase("frases_lleno")
        donde = self._destino_azar(200, 900, l)
        m = {"id": "exportacion", "imperio": "exportacion", "titulo": tr('Pedido de exportación: {nombre}').format(nombre=mo["nombre"]), "lugar": l.id, "contador": "exportaciones",
             "pasos": [{"tipo": "robar", "modelo": mo["id"], "lugar": donde.id, "nombre": tr('{nombre} del pedido').format(nombre=mo["nombre"]), "busqueda": 1,
                        "texto": tr('Un cliente de fuera quiere un {nombre}. Hay uno aparcado junto a {lugar}. Róbalo.').format(nombre=mo["nombre"], lugar=donde.nombre)},
                       {"tipo": "entregar", "lugar": l.id, "salud_min": AJ_EXP.entero("estado_min"),
                        "texto": tr('Llévalo a {lugar} sin destrozarlo: cuanto mejor llegue, más pagan.').format(lugar=l.nombre)}],
             "recompensa": {"dinero": 0}}

        def hecho():
            estado = float(m.get("_estado", 100.0))
            pedido_vivo = self.exp_pedido_de(mo["id"])
            if pedido_vivo is None:                              # caducó mientras: el coche se queda en la nave para el siguiente
                self.decir(tr("El pedido ha caducado mientras tanto. El coche se queda, pero hasta que alguien lo pida no se puede embarcar."))
                return
            ok, texto = self.exp_meter(l, mo["id"], estado)
            self.decir(texto)
        m["al_completar"] = hecho
        self._empezar_repetible(m)
        return True, ""

    def exp_riesgo(self, soborno=False):
        e = self.exp()
        n = len(e["coches"])
        pct = AJ_EXP("inspeccion_base") + n * AJ_EXP("inspeccion_coche") + float(e.get("calor", 0.0)) * AJ_EXP("inspeccion_calor")
        if soborno:
            pct *= 1.0 - AJ_EXP("soborno_quita") / 100.0
        return max(0.0, min(95.0, pct * self.sis.estilos.factor("inspeccion")))

    def exp_valor_carga(self):
        e = self.exp()
        pedidos = {x["id"]: x for x in e["pedidos"]}
        total = 0
        for c in e["coches"]:
            p = pedidos.get(c["pedido"]) or {"modelo": c["modelo"], "rareza": 0}
            total += self.exp_pago(p, c["estado"])
        return total

    def exp_soborno(self):
        return int(self.exp_valor_carga() * AJ_EXP("soborno_pct") / 100.0)

    def exp_embarcar(self, l, soborno=False):
        """Embarca los coches de la nave en el carguero. Devuelve (hecho, texto)."""
        e = self.exp()
        if self.imp_precintado(l):
            return False, AJ_EXP.frase("frases_precinto", dias=_dias(self.imp_precintado(l)))
        if not e["coches"]:
            return False, tr("No hay ningún coche en la nave para embarcar.")
        coste = self.exp_soborno() if soborno else 0
        if coste and not self.pagar(coste):
            return False, ""
        riesgo = self.exp_riesgo(soborno)
        total = self.exp_valor_carga()
        n = len(e["coches"])
        llenos = {c["pedido"] for c in e["coches"]}
        e["coches"] = []
        e["pedidos"] = [x for x in e["pedidos"] if x["id"] not in llenos]
        self.pasar_horas(AJ_EXP("envio_horas"))
        self.son("sirena_barco", cat="ambiente", vol=0.7)
        partes = [AJ_EXP.frase("frases_soborno")] if soborno else []
        partes.append(AJ_EXP.frase("frases_embarque", n=n))
        if _prob(riesgo):
            self.son("inspeccion", cat="interfaz")
            partes.append(AJ_EXP.frase("frases_inspeccion"))
            self.decir(" ".join(partes), True)
            self.poner_busqueda(AJ_EXP.entero("decomiso_busqueda"))
            self.imp_precintar(l, AJ_EXP.entero("precinto_dias"))
            self.imp_pillado(tr("Exportación de coches robados"), 2, AJ_EXP("prestigio_pillado"))
            e["calor"] = 0.0
            self.j.stats["exportaciones_perdidas"] = self.j.stats.get("exportaciones_perdidas", 0) + 1
            return True, ""
        e["calor"] = float(e.get("calor", 0.0)) + AJ_EXP("calor_envio")
        self.hon_negro(total)
        self.j.dinero += total
        self.j.stats["dinero_ganado"] += total
        self.j.stats["coches_exportados"] = self.j.stats.get("coches_exportados", 0) + n
        self.son("dinero", cat="interfaz")
        partes.append(AJ_EXP.frase("frases_pago", euros=total))
        if AJ_EXP("fama_envio"):
            self.cambiar_reputacion(AJ_EXP("fama_envio"))
        return True, " ".join(partes)

    # ------------------------------------------------------------------ contrabando
    def con(self):
        return self.imp()["contra"]

    def con_mercado(self):
        rng = random.Random(f"con:{self.j.semilla}:{self.dia}")
        return rng.uniform(AJ_CON("mercado_min"), max(AJ_CON("mercado_min"), AJ_CON("mercado_max")))

    def con_rutas_hoy(self):
        """Las rutas de hoy: unas pocas, con su carga y su precio sorteados, las mismas todo el día. La que haces, se va."""
        c = self.con()
        hoy = c.get("hoy") or {}
        if hoy.get("dia") != self.dia:
            rng = random.Random(f"rutas:{self.j.semilla}:{self.dia}")
            cand = [r for r in RUTAS if r["recogida"] in self.lugares]
            elegidas = rng.sample(cand, min(len(cand), max(1, AJ_CON.entero("rutas_dia"))))
            hoy = {"dia": self.dia, "rutas": [{"id": r["id"], "cajas": rng.randint(*sorted((r["cajas_min"], r["cajas_max"]))),
                                               "valor": rng.randint(*sorted((r["valor_min"], r["valor_max"])))} for r in elegidas]}
            c["hoy"] = hoy
        out = []
        for x in hoy.get("rutas", []):
            r = next((q for q in RUTAS if q["id"] == x["id"]), None)
            if r is not None:
                out.append(dict(r, cajas=int(x["cajas"]), valor=int(x["valor"])))
        return out

    def con_hora_ok(self, r):
        return hora_en(int(self.reloj // 60) % 24, r["desde"], r["hasta"])

    def con_empezar(self, l, r):
        """Sale a por la carga de una ruta. Devuelve (hecho, texto)."""
        c = self.con()
        if self.mision or self.trabajo:
            return False, tr("Termina antes lo que tienes entre manos.")
        if self.imp_precintado(l):
            return False, tr('El almacén está precintado por la policía. Vuelve dentro de {dias}.').format(dias=_dias(self.imp_precintado(l)))
        if not self.con_hora_ok(r):
            return False, tr('Esa carga solo se mueve de {desde} a {hasta}. Vuelve a esa hora.').format(desde=r["desde"], hasta=r["hasta"] % 24)
        if int(c["cajas"]) + r["cajas"] > self.sis.seguridad.tope("almacen", AJ_CON.entero("almacen_tope")):      # con sus ampliaciones (seguridad_privada.py)
            return False, tr('No te caben {n} cajas más en el almacén: vende antes, o baja algunas al sótano de una discoteca tuya.').format(n=r["cajas"])
        recogida = self.lugares[r["recogida"]]
        donde = self.nombre_lugar(recogida)
        if r["medio"] == "mar":
            riesgo = tr("Vuelve sin llamar la atención: a oscuras y despacio te ven menos los guardacostas. Si te ven, huye de su patrullera hasta que te pierdan.")
        else:
            from . import vuelo
            riesgo = tr('Vuela por debajo de {alt} metros, o el radar te verá. Por carretera hay controles.').format(alt=vuelo.AJ.entero("alt_alta"))
        carga = AJ_CON.frase("frases_carga", n=r["cajas"], mercancia=r["mercancia"])
        m = {"id": "contrabando", "imperio": "contrabando", "medio": r["medio"], "titulo": tr('Contrabando: {nombre}').format(nombre=r["nombre"]), "lugar": l.id,
             "contador": "contrabandos",
             "pasos": [{"tipo": "ir", "lugar": recogida.id, "texto": tr('{desc} Ve a {donde} a por {n} cajas de {mercancia}. Al llegar, detente junto a la cita.').format(desc=r["desc"], donde=donde, n=r["cajas"], mercancia=r["mercancia"]).strip()},
                       {"tipo": "ir", "lugar": l.id, "carga": True, "texto": carga + " " + tr('Ahora, llévalas a {lugar}.').format(lugar=l.nombre) + " " + riesgo}],
             "recompensa": {"dinero": 0}}

        def hecho():
            c["cajas"] = int(c["cajas"]) + r["cajas"]
            c["valor"] = ((float(c.get("valor", 0.0)) * (c["cajas"] - r["cajas"])) + r["valor"] * r["cajas"]) / max(1, c["cajas"])
            c["calor"] = float(c.get("calor", 0.0)) + AJ_CON("calor_viaje")
            c["hoy"]["rutas"] = [x for x in c["hoy"].get("rutas", []) if x["id"] != r["id"]]
            self.j.stats["cajas_contrabando"] = self.j.stats.get("cajas_contrabando", 0) + r["cajas"]
            self.son("carga_cajas", cat="interfaz")
            self.decir(AJ_CON.frase("frases_descarga", n=r["cajas"], total=c["cajas"]))
            if AJ_CON("fama_viaje"):
                self.cambiar_reputacion(AJ_CON("fama_viaje"))
        m["al_completar"] = hecho
        self._empezar_repetible(m)
        return True, ""

    def con_vender(self, l, n):
        c = self.con()
        k = min(int(n), int(c["cajas"]))
        if k <= 0:
            return 0, tr("No tienes cajas que vender.")
        euros = int(k * float(c.get("valor", 0.0)) * self.con_mercado() / 100.0 * self.sis.estilos.factor("contrabando_venta"))
        c["cajas"] = int(c["cajas"]) - k
        if c["cajas"] <= 0:
            c["valor"] = 0.0
        self.hon_negro(euros)
        self.j.dinero += euros
        self.j.stats["dinero_ganado"] += euros
        self.son("dinero", cat="interfaz")
        return euros, AJ_CON.frase("frases_venta", n=k, euros=euros) + " " + tr('Te quedan {n}.').format(n=c["cajas"]) + self.sis.estilos.nota("contrabando_venta")

    # el viaje de vuelta: guardacostas en el mar, radar en el aire, controles en la carretera
    def _con_paso_carga(self):
        ms = self.mision
        if not ms or ms["def"].get("imperio") != "contrabando":
            return None
        pasos = ms["def"]["pasos"]
        if not (0 <= ms["paso"] < len(pasos)) or not pasos[ms["paso"]].get("carga"):
            return None
        return ms

    def _con_detectado(self, ms, nivel, texto):
        """Te han visto con la carga: antes de llegar al almacén, hay que despistar a la policía."""
        pasos = ms["def"]["pasos"]
        k = ms["paso"]
        sigue = dict(pasos[k], texto=tr("Ya no te siguen: lleva la carga al almacén."))
        pasos[k:k + 1] = [{"tipo": "policia", "nivel": int(nivel), "texto": texto + " " + tr("Despista a la policía antes de ir al almacén, o lo descubrirán.")}, sigue]
        ms["paso"] = k - 1
        if self.gps:
            self.quitar_gps_auto()
        self._siguiente_paso()

    def _con_vigilar(self, dt):
        ms = self._con_paso_carga()
        g = getattr(self, "_gc", None)
        if ms is None:
            if g is not None:
                self._gc_fin()
            self._con_mapa = None
            return
        j = self.j
        if ms["def"].get("medio") == "mar":
            if self.mundo.tipo != "mar":
                if g is not None:
                    self._gc_fin(tr("Tocas tierra: los guardacostas ya no pueden seguirte."))
                return
            x, y = self.pos()
            if g is not None:
                self._gc_paso(dt, x, y)
                return
            self._t_vigia = getattr(self, "_t_vigia", AJ_CON("vigia_cada")) - dt
            if self._t_vigia > 0:
                return
            self._t_vigia = AJ_CON("vigia_cada")
            ruta = next((r for r in RUTAS if r["recogida"] == ms["def"]["pasos"][0].get("lugar")), {"riesgo": 15})
            pct = ruta["riesgo"]
            if not hora_en(int(self.reloj // 60) % 24, 21, 7):
                pct *= AJ_CON("dia_pct") / 100.0
            if self.lluvia:
                pct *= AJ_CON("lluvia_pct") / 100.0
            if j.veh is not None and abs(j.veh.vel) > AJ_CON("rapido_vel"):
                pct *= AJ_CON("rapido_pct") / 100.0
            if _prob(pct):
                self._gc_empieza(x, y)
            return
        # en el aire, o por tierra
        mapa = self.mundo.id
        antes = getattr(self, "_con_mapa", None)
        self._con_mapa = mapa
        v = j.veh
        if v is not None and v.modelo.get("vuela") and self.vuelo_alto():
            self._t_radar = getattr(self, "_t_radar", 0.0) + dt
            if self._t_radar >= AJ_CON("radar_seg"):
                self._t_radar = 0.0
                self.son("emisora", cat="interfaz", vol=0.6)
                self._con_detectado(ms, AJ_CON.entero("radar_nivel"), AJ_CON.frase("frases_radar"))
            return
        self._t_radar = 0.0
        if antes is not None and antes != mapa and not (v is not None and v.modelo.get("vuela")) and _prob(AJ_CON("control_prob")):
            if self.oculto_esconde():                            # la carga va en el compartimento oculto del taller (tuneo.py, issue 58)
                self.son("compartimento", cat="interfaz", vol=0.6)
                self.decir(AJ_CON.frase("frases_control_oculto"))
                return
            self.son("sirena", cat="interfaz", vol=0.6)
            self._con_detectado(ms, AJ_CON.entero("control_nivel"), AJ_CON.frase("frases_control"))

    def _gc_empieza(self, x, y):
        ang = random.uniform(0, 2 * math.pi)
        d = AJ_CON("gc_dist")
        gx, gy = x + math.cos(ang) * d, y + math.sin(ang) * d
        canal = self.mez.sonar("guardacostas", xy=(gx, gy), bucle=True, ref=30, maxd=500, vol=0.9)
        self._gc = {"x": gx, "y": gy, "t": 0.0, "canal": canal, "aviso": d}
        self.j.stats["guardacostas"] = self.j.stats.get("guardacostas", 0) + 1
        self.decir(AJ_CON.frase("frases_guardacostas"), True)

    def _gc_fin(self, texto=None):
        g = getattr(self, "_gc", None)
        self._gc = None
        if g is not None and g.get("canal") is not None:
            g["canal"].parar()
        if texto:
            self.decir(texto)

    def _gc_paso(self, dt, x, y):
        """La patrullera va hacia ti. Si se pega, te requisan la carga; si te alejas lo bastante, o aguantas, te pierde."""
        g = self._gc
        g["t"] += dt
        dx, dy = x - g["x"], y - g["y"]
        d = math.hypot(dx, dy)
        if d > 0.01:
            paso = min(d, AJ_CON("gc_vel") * dt)
            g["x"] += dx / d * paso
            g["y"] += dy / d * paso
            d -= paso
        if g.get("canal") is not None:
            g["canal"].mover(g["x"], g["y"])
        if d <= AJ_CON("gc_atrapa"):
            self._gc_fin()
            multa = AJ_CON.entero("decomiso_multa")
            self.imp_multa(multa)
            self.imp_pillado(tr("Contrabando por mar"), 1, 0)
            self.j.stats["decomisos"] = self.j.stats.get("decomisos", 0) + 1
            self.fallar_mision(AJ_CON.frase("frases_gc_atrapa", multa=multa))
            return
        if d >= AJ_CON("gc_escapa") or g["t"] >= AJ_CON("gc_tope"):
            self._gc_fin(AJ_CON.frase("frases_gc_pierde"))
            self.son("policia_perdida", cat="interfaz")
            return
        avisos = (120, 80, 50)
        for umbral in avisos:
            if d <= umbral < g["aviso"]:
                g["aviso"] = umbral
                from . import mundo as M
                self.decir(AJ_CON.frase("frases_gc_cerca", metros=M.metros(d)))
                break

    # ------------------------------------------------------------------ el taller de armas
    def arm(self):
        return self.imp()["armas"]

    def arm_material(self, n):
        a = self.arm()
        n = min(int(n), AJ_ARM.entero("material_tope") - int(a["material"]))
        if n <= 0:
            return False, tr("El taller ya tiene todo el material que cabe.")
        if not self.pagar(n * AJ_ARM.entero("material_precio")):
            return False, ""
        a["material"] = int(a["material"]) + n
        self.son("bolsa", cat="interfaz")
        return True, tr('Compras {n} lotes de material por {euros} euros. El taller tiene {total}: da para {armas} armas.').format(
            n=n, euros=n * AJ_ARM.entero("material_precio"), total=a["material"], armas=int(a["material"]) // max(1, AJ_ARM.entero("material_por_arma")))

    def arm_pedidos(self):
        """Los pedidos de las bandas: cambian cada día y caducan a los pocos."""
        a = self.arm()
        a["pedidos"] = [x for x in a["pedidos"] if int(x.get("hasta", 0)) >= self.dia]
        if a.get("dia") != self.dia:
            a["dia"] = self.dia
            rng = random.Random(f"armas:{self.j.semilla}:{self.dia}")
            ya = {x["pedido"] for x in a["pedidos"]}
            cand = [x for x in PEDIDOS if x["id"] not in ya]
            for x in rng.sample(cand, min(len(cand), max(0, AJ_ARM.entero("pedidos") - len(a["pedidos"])))):
                a["pedidos"].append({"pedido": x["id"], "banda": x["banda"], "arma": x["arma"], "n": rng.randint(*sorted((x["n_min"], x["n_max"]))),
                                     "precio": int(x["precio"] * rng.uniform(0.85, 1.2)), "desc": x["desc"], "hasta": self.dia + AJ_ARM.entero("pedido_dias")})
        return a["pedidos"]

    def arm_nombre(self, ident):
        a = self.armas_d.get(ident)
        return a["nombre"].lower() if a else tr("armas")

    def arm_entregar(self, l, pedido):
        """Lleva un pedido a la banda que lo pidió. A veces es una trampa; a veces, la policía estaba avisada."""
        a = self.arm()
        if self.mision or self.trabajo:
            return False, tr("Termina antes lo que tienes entre manos.")
        modelo = self.sis.taller_armas.reservar(pedido)          # por modelos: el que piden (taller_modelos.py, 1.8.5)
        if modelo is False:
            return False, self.sis.taller_armas.falta_txt(pedido)
        if modelo is None and int(a["armas"]) < pedido["n"]:
            return False, tr('Para este pedido hacen falta {n} armas y tienes {tienes}. Espera a que el taller fabrique más.').format(n=pedido["n"], tienes=a["armas"])
        a["armas"] = int(a["armas"]) - pedido["n"]
        dest = self._destino_azar(250, 900, l)
        pasos = [{"tipo": "ir", "lugar": dest.id, "texto": tr('Llévale a {banda} {n} {arma}. Te esperan junto a {lugar}.').format(banda=pedido["banda"], n=pedido["n"], arma=self.arm_nombre(pedido["arma"]), lugar=dest.nombre)}]
        sorpresa = random.random() * 100
        if sorpresa < AJ_ARM("emboscada_prob"):
            pasos.append({"tipo": "eliminar", "lugar": dest.id, "ya": True, "texto": AJ_ARM.frase("frases_emboscada", banda=pedido["banda"]),
                          "enemigos": [G.grupo("pandillero", 3, tipo=tr('De {banda}').format(banda=pedido["banda"]), arma="pistola", salud=70)]})
        elif sorpresa < AJ_ARM("emboscada_prob") + AJ_ARM("policia_prob"):
            pasos.append({"tipo": "policia", "nivel": 3, "texto": AJ_ARM.frase("frases_policia") + " " + tr("Despista a la policía para cobrar.")})
        euros = int(pedido["n"] * pedido["precio"] * self.sis.taller_armas.factor_precio(pedido))      # la calidad y los clientes fieles (taller_modelos.py)
        m = {"id": "entrega_armas", "imperio": "taller_armas", "titulo": tr('Entrega de armas a {banda}').format(banda=pedido["banda"]), "lugar": l.id, "contador": "entregas_armas",
             "pasos": pasos, "recompensa": {"dinero": 0}}

        def hecho():
            a["pedidos"] = [x for x in a["pedidos"] if x is not pedido and x.get("pedido") != pedido["pedido"]]
            a["calor"] = float(a.get("calor", 0.0)) + pedido["n"] * AJ_ARM("calor_venta")
            self.hon_negro(euros)
            self.dar_dinero(euros)
            self.cambiar_rep_banda(pedido["banda"], AJ_ARM.entero("rep_banda"))
            if AJ_ARM("fama_entrega"):
                self.cambiar_reputacion(AJ_ARM("fama_entrega"))
            self.j.stats["armas_vendidas"] = self.j.stats.get("armas_vendidas", 0) + pedido["n"]
            self.decir(AJ_ARM.frase("frases_entrega", banda=pedido["banda"], n=pedido["n"], euros=euros))
            self.sis.taller_armas.vendido(pedido)                # un cliente que repite y una banda más armada (taller_modelos.py)
        m["al_completar"] = hecho
        self._empezar_repetible(m)
        return True, ""

    def arm_precio_suelto(self):
        base = sum(x["precio"] for x in PEDIDOS) / max(1, len(PEDIDOS))
        return int(base * AJ_ARM("suelto_precio_pct") / 100.0)

    def arm_vender_suelto(self):
        """Vender unas pocas a compradores sueltos: menos dinero y más ruido. En un servidor, a otros jugadores se les da en mano."""
        if self.en_servidor:
            return 0, tr("En un servidor en línea las armas que vendas a otro jugador se le dan en mano, desde el menú de los jugadores que tienes cerca, y que te pague con dinero.")
        a = self.arm()
        k = min(AJ_ARM.entero("suelto_lote"), int(a["armas"]))
        if k <= 0:
            return 0, tr("No te quedan armas en el taller.")
        euros = int(k * self.arm_precio_suelto() * self.sis.mercado.factor("armas"))      # lo que has vendido estos días (mercado_vivo.py)
        self.sis.mercado.vendido("armas", k)
        self.sis.taller_armas.vender_suelto(k)                   # salen de los modelos de los que más hay (taller_modelos.py)
        a["armas"] = int(a["armas"]) - k
        a["calor"] = float(a.get("calor", 0.0)) + k * AJ_ARM("suelto_calor")
        self.hon_negro(euros)
        self.dar_dinero(euros)
        self.j.stats["armas_vendidas"] = self.j.stats.get("armas_vendidas", 0) + k
        return euros, AJ_ARM.frase("frases_suelto", n=k, euros=euros) + " " + tr('Quedan {n}.').format(n=a["armas"])

    def arm_riesgo(self):
        return max(0.0, min(90.0, AJ_ARM("redada_base") + float(self.arm().get("calor", 0.0)) * AJ_ARM("redada_calor")))

    # ------------------------------------------------------------------ la discoteca
    def es_discoteca(self, l):
        return l is not None and l.tipo == "negocio" and bool(l.get("discoteca"))

    def disco(self, l):
        d = self.imp()["disco"].setdefault(l.id, {})
        for k, v in (("dj", ""), ("seg", ""), ("musica", ""), ("promo", ""), ("promo_hasta", -1), ("fama", AJ_DIS("fama_inicial")), ("cajas", 0), ("armas", 0), ("noche", "")):
            d.setdefault(k, v)
        return d

    def discos_tuyas(self):
        return [l for l in self.negocios_tuyos() if self.es_discoteca(l)]

    def disco_moda(self):
        """La música que se lleva esta semana: cambia cada pocos días."""
        m = self.imp()["moda"]
        musicas = opciones_disco("musica")
        if int(m.get("hasta", -1)) < self.dia or not opcion_disco(m.get("musica")):
            m["musica"] = random.choice(musicas)["id"] if musicas else ""
            m["hasta"] = self.dia + max(1, AJ_DIS.entero("moda_dias")) - 1
            if self.discos_tuyas() and m["musica"]:
                self.decir(self.disco_moda_txt(m["musica"]))
        return m["musica"]

    def disco_moda_txt(self, moda):
        """El aviso de la moda nueva: qué se lleva entre la gente y, para cada discoteca tuya, que su música sigue siendo la
        que elegiste (antes parecía que el juego no hacía caso a la elegida) y si coincide o no con la moda."""
        nombre = opcion_disco(moda)["nombre"]
        partes = [AJ_DIS.frase("frases_moda", musica=nombre)]
        for l in self.discos_tuyas():
            tuya = opcion_disco(self.disco(l)["musica"])
            if tuya and tuya["id"] == moda:
                partes.append(AJ_DIS.frase("frases_moda_coincide", lugar=l.nombre, musica=nombre, pct=AJ_DIS.entero("moda_pct")))
            elif tuya:
                partes.append(AJ_DIS.frase("frases_moda_tuya", lugar=l.nombre, tuya=tuya["nombre"], musica=nombre))
        return " ".join(x for x in partes if x)

    def disco_poner(self, l, tipo, ident):
        """Contratar un DJ o una seguridad, o elegir la música. Con ident vacío, se quita (la música no se puede quitar)."""
        d = self.disco(l)
        campo = {"dj": "dj", "seguridad": "seg", "musica": "musica"}[tipo]
        o = opcion_disco(ident)
        d[campo] = o["id"] if o else ""
        self.son("radio_cambio" if tipo == "musica" else "trato", cat="interfaz")
        if not o:
            return tr("Sin nadie: te ahorras su sueldo.") if tipo != "musica" else ""
        if tipo == "musica":
            moda = self.disco_moda()
            if o["id"] == moda:
                return tr('Ahora suena {musica} en {lugar}.').format(musica=o["nombre"], lugar=l.nombre) + tr(" Justo lo que se lleva esta semana: viene un {pct} por ciento más de gente.").format(pct=AJ_DIS.entero("moda_pct"))
            return tr('Ahora suena {musica} en {lugar}, y así se queda.').format(musica=o["nombre"], lugar=l.nombre) + (
                tr(" La moda de esta semana entre la gente es {moda}: con esa vendría un {pct} por ciento más de público, pero en tu discoteca manda la música que eliges tú.").format(
                    moda=opcion_disco(moda)["nombre"], pct=AJ_DIS.entero("moda_pct")) if opcion_disco(moda) else "")
        return tr('Contratas a {nombre}: cobra {coste} euros cada noche.').format(nombre=o["nombre"], coste=o["coste"])

    def disco_promocionar(self, l, ident):
        d = self.disco(l)
        o = opcion_disco(ident)
        if not o or o["tipo"] != "promocion":
            return False, ""
        if int(d.get("promo_hasta", -1)) >= self.dia:
            return False, tr("Ya tienes una promoción en marcha. Espera a que acabe.")
        if not self.pagar(o["coste"]):
            return False, ""
        d["promo"], d["promo_hasta"] = o["id"], self.dia + o["dias"] - 1
        return True, AJ_DIS.frase("frases_promo", lugar=l.nombre, promo=o["nombre"]) + " " + tr('Dura {dias}.').format(dias=_dias(o["dias"]))

    def disco_gente(self, fama):
        return (tr("la pista medio vacía") if fama < 25 else tr("media entrada") if fama < 50 else tr("buen ambiente y la barra llena") if fama < 75
                else tr("cola en la puerta hasta la esquina"))

    def disco_sotano(self, l, que, n):
        """Bajar al sótano cajas del almacén o armas del taller (n positivo) o subirlas (n negativo). Devuelve el texto."""
        d = self.disco(l)
        fuente = self.con() if que == "cajas" else self.arm()
        campo_fuente = "cajas" if que == "cajas" else "armas"
        if n > 0:
            k = min(n, int(fuente[campo_fuente]), self.sis.seguridad.tope("sotano", AJ_DIS.entero("sotano_tope")) - int(d["cajas"]) - int(d["armas"]))
        else:
            k = -min(-n, int(d[que]))
        if k == 0:
            return tr("No hay nada que mover, o el sótano está lleno.")
        fuente[campo_fuente] = int(fuente[campo_fuente]) - k
        d[que] = int(d[que]) + k
        self.son("carga_cajas", cat="interfaz", vol=0.6)
        return tr('Tu gente mueve {n} {que}. En el sótano hay {cajas} cajas y {armas} armas.').format(
            n=abs(k), que=tr("cajas") if que == "cajas" else tr("armas"), cajas=d["cajas"], armas=d["armas"])

    def _disco_noche(self, l):
        """Una noche de la discoteca: fama, gente, incidentes y caja. Lo que da de más (o de menos) se suma a lo del negocio."""
        d = self.disco(l)
        dj, seg, mus = opcion_disco(d["dj"]), opcion_disco(d["seg"]), opcion_disco(d["musica"])
        promo = opcion_disco(d["promo"]) if int(d.get("promo_hasta", -1)) >= self.dia else None
        moda = self.disco_moda()
        fama = float(d["fama"]) - AJ_DIS("fama_decae")
        if dj:
            fama += dj["fama"] + (2 if mus and mus["id"] in dj["musicas"] else 0)
        if promo:
            fama += promo["fama"]
        avisos = []
        seguridad = seg["seguridad"] if seg else 0.0
        if _prob(AJ_DIS("incidente_prob") * (1 - seguridad / 100.0)):
            fama -= AJ_DIS("incidente_fama")
            avisos.append(AJ_DIS.frase("frases_incidente", lugar=l.nombre))
        elif seg and _prob(AJ_DIS("incidente_prob") / 2):
            avisos.append(AJ_DIS.frase("frases_incidente_parado", lugar=l.nombre))
        fama = max(0.0, min(100.0, fama))
        d["fama"] = round(fama, 1)
        base = int(l.get("ingresos", 0) or 0)
        extra = (fama - 50.0) / 50.0 * AJ_DIS("ingreso_fama") / 100.0
        if mus:
            extra += mus["publico"] / 100.0 + (AJ_DIS("moda_pct") / 100.0 if mus["id"] == moda else 0.0)
        extra *= random.uniform(0.85, 1.15)
        costes = (dj["coste"] if dj else 0) + (seg["coste"] if seg else 0)
        caja = max(0, int(base * (1 + extra)))
        euros = int(base * extra) - costes                       # lo de más (o de menos) sobre lo que da el negocio cada medianoche
        if _prob(AJ_DIS("redada_prob") * (1 - seguridad / 200.0)) and not self.sis.tratos_hampa.avisa_redada(l.nombre, avisos):      # tu infiltrado avisa (tratos_hampa.py)
            multa = AJ_DIS.entero("redada_multa")
            self.imp_multa(multa)
            euros, caja = -costes, 0
            texto = AJ_DIS.frase("frases_redada", lugar=l.nombre, multa=multa)
            if int(d["cajas"]) or int(d["armas"]):
                texto += " " + tr('Encuentran lo del sótano: {cajas} cajas y {armas} armas. Todo requisado.').format(cajas=d["cajas"], armas=d["armas"])
                d["cajas"] = d["armas"] = 0
                self.imp_pillado(tr("Género ilegal en una discoteca"), 2, AJ_DIS("prestigio_redada"))
            avisos.append(texto)
            self.son("redada", cat="interfaz")
        j = self.j
        if euros >= 0:
            j.dinero += euros
            j.stats["dinero_ganado"] += euros
        else:                                                    # una mala noche: los sueldos se pagan igual
            de_mano = min(j.dinero, -euros)
            j.dinero -= de_mano
            j.banco -= -euros - de_mano
        d["noche"] = AJ_DIS.frase("frases_noche", lugar=l.nombre, gente=self.disco_gente(fama), euros=caja)
        neto = (tr('Con el DJ, la seguridad y la fama, eso son {euros} euros más que un negocio cualquiera.').format(euros=euros) if euros >= 0
                else tr('Entre sueldos y una noche floja, pierdes {euros} euros sobre lo que da el negocio.').format(euros=-euros))
        return [d["noche"] + " " + neto] + avisos

    def disco_blanqueo_factor(self, l):
        return max(0.2, float(self.disco(l)["fama"]) / 100.0 * 1.5)

    # ------------------------------------------------------------------ cada medianoche
    def dia_imperio(self):
        if self.imp_motivo():
            return
        d = self.imp()
        avisos = []
        exp, con, arm = d["export"], d["contra"], d["armas"]
        exp["calor"] = max(0.0, float(exp.get("calor", 0.0)) - AJ_EXP("calor_baja"))
        con["calor"] = max(0.0, float(con.get("calor", 0.0)) - AJ_CON("calor_baja"))
        arm["calor"] = max(0.0, float(arm.get("calor", 0.0)) - AJ_ARM("calor_baja"))
        # el almacén de contrabando: si guardas mucho, redada
        for l in self.imp_tuyos("contrabando"):
            cajas = int(con["cajas"])
            if cajas and _prob(AJ_CON("redada_base") + cajas * AJ_CON("redada_caja") + float(con["calor"]) * AJ_CON("redada_calor")) and not self.sis.tratos_hampa.avisa_redada(l.nombre, avisos):
                multa = AJ_CON.entero("redada_multa")
                con["cajas"], con["valor"], con["calor"] = 0, 0.0, 0.0
                self.imp_multa(multa)
                self.son("redada", cat="interfaz")
                avisos.append(AJ_CON.frase("frases_redada", lugar=l.nombre, n=cajas, multa=multa))
                self.imp_pillado(tr("Contrabando en un almacén"), 2, AJ_CON("prestigio_redada"))
                self.j.stats["redadas"] = self.j.stats.get("redadas", 0) + 1
        # el taller: fabrica, y si se habla mucho de él, redada
        for l in self.imp_tuyos("taller_armas"):
            if self.imp_precintado(l):
                continue
            if (int(arm["armas"]) or int(arm["material"])) and _prob(self.arm_riesgo()) and not self.sis.tratos_hampa.avisa_redada(l.nombre, avisos):
                n = int(arm["armas"])
                multa = AJ_ARM.entero("redada_multa")
                arm["armas"], arm["material"], arm["calor"] = 0, 0, 0.0
                self.imp_multa(multa)
                self.imp_precintar(l, AJ_ARM.entero("precinto_dias"))
                self.son("redada", cat="interfaz")
                avisos.append(AJ_ARM.frase("frases_redada", lugar=l.nombre, n=n, multa=multa))
                self.imp_pillado(tr("Fabricación ilegal de armas"), 3, AJ_ARM("prestigio_redada"))
                self.j.stats["redadas"] = self.j.stats.get("redadas", 0) + 1
                continue
            if taller_modelos.activo(self):       # por modelos, con su cola y sus horas (taller_modelos.py, 1.8.5)
                avisos += self.sis.taller_armas.fabricar(l, AJ_ARM.entero("armas_tope"))
                continue
            hueco = AJ_ARM.entero("armas_tope") - int(arm["armas"])
            n = min(AJ_ARM.entero("produccion_dia"), int(arm["material"]) // max(1, AJ_ARM.entero("material_por_arma")), max(0, hueco))
            if n > 0:
                arm["armas"] = int(arm["armas"]) + n
                arm["material"] = int(arm["material"]) - n * AJ_ARM.entero("material_por_arma")
                self.j.stats["armas_fabricadas"] = self.j.stats.get("armas_fabricadas", 0) + n
                avisos.append(AJ_ARM.frase("frases_produccion", n=n, total=arm["armas"]))
            elif hueco > 0:
                avisos.append(AJ_ARM.frase("frases_sin_material"))
        # las discotecas
        for l in self.discos_tuyas():
            avisos += self._disco_noche(l)
        for t in avisos:
            if t:
                self.decir(t)

    def actualizar_imperio(self, dt):
        """Cada fotograma: lo que vigila el viaje del contrabando y el estado del coche de un pedido de exportación."""
        ms = self.mision
        if ms and ms["def"].get("imperio") == "exportacion" and ms.get("veh") is not None and not ms["veh"].muerto:
            v = ms["veh"]
            ms["def"]["_estado"] = 100.0 * max(0.0, v.salud) / v.salud_max
        if ms or getattr(self, "_gc", None) is not None:
            self._con_vigilar(dt)

    # ------------------------------------------------------------------ el sabotaje (lo que mueve la bolsa)
    def sabotear_camion(self, l, empresa):
        """Sabotear un camión de una empresa de la bolsa: o se le persigue y se le destroza en ruta, o se le cortan los frenos
        aparcado junto a uno de sus locales. Si sale bien, sus acciones caen, y alguien de la competencia te paga algo."""
        from . import bolsa as B
        if self.imp_motivo():
            return False, self.imp_motivo()
        if self.mision or self.trabajo or self.guerra:
            return False, tr("Termina antes lo que tienes entre manos.")
        if self.de_servicio():
            return False, tr("Estás de servicio. Esto no es para quien lleva placa.")
        e = B.EMPRESAS.get(empresa)
        if e is None or not e["camiones"]:
            return False, tr("Esa empresa no tiene camiones.")
        modelo = e["modelo_camion"] if e["modelo_camion"] in self.modelos else next(iter(self.modelos))
        nombre = tr('Camión de {empresa}').format(empresa=e["nombre"])
        busqueda = max(1, B.AJ.entero("sabotaje_busqueda"))
        depositos = [self.lugares[i] for i in e["camiones"] if i in self.lugares and self.lugares[i].mapa == self.mundo.id] or [l]
        if random.random() < 0.5:
            dep = random.choice(depositos)
            pasos = [{"tipo": "perseguir", "lugar": dep.id, "modelo": modelo, "nombre": nombre, "salud": 140, "limite": B.AJ("camion_limite"),
                      "texto": tr('Un camión de {empresa} sale de {lugar} cargado. Persíguelo y destrózalo antes de que llegue a su destino.').format(empresa=e["nombre"], lugar=dep.nombre)}]
        else:
            dep = random.choice(depositos)
            pasos = [{"tipo": "recoger", "lugar": dep.id, "objeto": nombre, "tarda": 8,
                      "texto": tr('Un camión de {empresa} pasa la noche aparcado junto a {lugar}. Ve, ponte a su lado, pulsa Intro y no te muevas hasta cortarle los frenos.').format(empresa=e["nombre"], lugar=dep.nombre)}]
        pasos.append({"tipo": "policia", "nivel": busqueda, "texto": tr("¡Te han visto! Despista a la policía.")})
        paga = random.randint(*sorted((B.AJ.entero("sabotaje_paga_min"), B.AJ.entero("sabotaje_paga_max"))))
        m = {"id": "sabotaje", "imperio": "sabotaje", "titulo": tr('Sabotaje a {empresa}').format(empresa=e["nombre"]), "lugar": l.id, "contador": "sabotajes",
             "pasos": pasos, "recompensa": {"dinero": paga}}

        def hecho():
            self.son("sabotaje", cat="interfaz")
            self.hon_negro(paga)
            self.bolsa_golpe(None, "sabotaje", empresa=e["id"], callar=True)
            self.decir(tr('Sabotaje hecho. Mañana las noticias dirán que {empresa} tiene problemas.').format(empresa=e["nombre"]) + " "
                       + (getattr(self.j, "bolsa_noticias", None) or [{"texto": ""}])[0]["texto"])
            if B.AJ("sabotaje_prestigio"):
                self.cambiar_ciudadania(-B.AJ("sabotaje_prestigio"))
            if B.AJ("sabotaje_fama"):
                self.cambiar_reputacion(B.AJ("sabotaje_fama"))
        m["al_completar"] = hecho
        self._empezar_repetible(m)
        return True, ""

    def destrozar_local(self, l):
        """Destrozar un local de una empresa de la bolsa: cristales rotos, la alarma, la policía, y sus acciones caen."""
        from . import bolsa as B
        if self.imp_motivo():
            return False, self.imp_motivo()
        if self.de_servicio():
            return False, tr("Estás de servicio. Esto no es para quien lleva placa.")
        if venta_lugares.es_tuyo(self, l):
            return False, tr("Este local es tuyo: romperlo solo te costaría dinero a ti.")
        if self.j.arma == "punos" or (self.armas_d.get(self.j.arma) or {}).get("tipo") == "defensa":
            return False, tr("Con las manos no: empuña algo con lo que romper cristales.")
        if self.atracadas.get("destrozo:" + l.id) == self.dia:
            return False, tr("Hoy ya no queda nada que romper aquí.")
        cuales = B.duenas_de(l.id)
        if not cuales:
            return False, ""
        self.atracadas["destrozo:" + l.id] = self.dia
        self.salir_interior(silencio=True)
        self.son("cristal", vol=0.9)
        self.son("alarma", xy=(l.x, l.y), ref=10, maxd=120, vol=0.5)
        self.recordar_atraco(l)
        self.poner_busqueda(max(1, B.AJ.entero("sabotaje_busqueda") - 1))
        self.bolsa_golpe(l.id, "negocio", callar=True)
        self.j.stats["destrozos"] = self.j.stats.get("destrozos", 0) + 1
        if B.AJ("sabotaje_prestigio"):
            self.cambiar_ciudadania(-B.AJ("sabotaje_prestigio"))
        if B.AJ("sabotaje_fama"):
            self.cambiar_reputacion(B.AJ("sabotaje_fama"))
        return True, tr('Destrozas {lugar}: escaparates, estanterías y la caja por el suelo. Salta la alarma.').format(lugar=l.nombre) + " " + (self.j.bolsa_noticias[0]["texto"] if self.j.bolsa_noticias else "")

    # ------------------------------------------------------------------ resumen para el móvil
    def imperio_resumen(self):
        """Una línea por negocio del crimen tuyo, para el móvil."""
        out = []
        if self.imp_motivo():
            return out
        e, c, a = self.exp(), self.con(), self.arm()
        for l in self.imp_tuyos("exportacion"):
            out.append(tr('{nombre}: {n} coches en la nave y {p} pedidos abiertos').format(nombre=self.nombre_lugar(l), n=len(e["coches"]), p=sum(1 for x in self.exp_pedidos() if not x["lleno"])))
        for l in self.imp_tuyos("contrabando"):
            out.append(tr('{nombre}: {n} cajas guardadas').format(nombre=self.nombre_lugar(l), n=c["cajas"]))
        for l in self.imp_tuyos("taller_armas"):
            out.append(tr('{nombre}: {n} armas hechas y material para {m}').format(nombre=self.nombre_lugar(l), n=a["armas"], m=int(a["material"]) // max(1, AJ_ARM.entero("material_por_arma")))
                       + (tr('. Precintado {dias}').format(dias=_dias(self.imp_precintado(l))) if self.imp_precintado(l) else ""))
        for l in self.discos_tuyas():
            d = self.disco(l)
            out.append(tr('{nombre}: discoteca con fama de {fama} sobre 100').format(nombre=self.nombre_lugar(l), fama=int(d["fama"])))
        return out


def como_funciona(p):
    """«Cómo funciona esto», con los números de los datos."""
    return " ".join([
        tr("Los negocios del crimen se compran como cualquier otro: la nave de exportación y el almacén del puerto, el taller oculto y las discotecas."),
        tr('La nave. Cada día llegan pedidos de coches de fuera, hasta {n} a la vez: los raros y los que llegan en buen estado se pagan mejor, y por debajo del {minimo} por ciento no los quiere nadie. Róbalos por encargo desde la nave o tráelos conduciendo, y embárcalos juntos. Al embarcar puede haber inspección: con más coches y más envíos seguidos, más fácil; untando al inspector, bastante menos. Si te pillan, pierdes la carga, te busca la policía y la nave queda precintada.').format(
            n=AJ_EXP.entero("pedidos"), minimo=AJ_EXP.entero("estado_min")),
        tr('El almacén. Cada día hay rutas de contrabando, por mar de noche o por aire. Recoge la carga y tráela: en el mar, si te ven los guardacostas, huye de su patrullera; volando por encima de los metros que marca el radar, te ven; y por carretera puede haber controles. Si te ven, despista a la policía antes de llegar. Las cajas se venden luego, a un precio que cambia cada día. Caben {tope}, y cuantas más guardes, más fácil es una redada.').format(tope=AJ_CON.entero("almacen_tope")),
        tr('El taller. Cómprale material: cada noche fabrica hasta {n} armas. Las bandas hacen pedidos que se llevan en persona, y a veces es una trampa o aparece la policía. Lo que sobra se vende suelto, más barato y con más ruido. Cuanto más vendes, más fácil es una redada, que se lo lleva todo y precinta el taller.').format(n=AJ_ARM.entero("produccion_dia")),
        tr("La discoteca. En las discotecas tuyas eliges DJ, seguridad y música, y pagas promociones. Cada noche dan más o menos según su fama, la música de moda y lo que pase: sin seguridad hay peleas, y alguna vez redada. En su sótano se guardan cajas y armas, más seguras que en el almacén o el taller."),
        tr("Y todos sirven para blanquear dinero negro, cada uno con su tope al día y su comisión."),
    ])
