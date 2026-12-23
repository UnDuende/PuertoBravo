"""El gas pimienta (versión 1.8.1): un espray de defensa que se compra de forma legal y un suceso de noche en el que
alguien te sigue.

- El espray es un arma de tipo «defensa» (armas.json): se vende en las farmacias y en algunas tiendas (sus campos
  «donde» y «tambien_en»), trae unas pocas pulverizaciones («cargador») y se repone comprando otro. Se empuña como
  cualquier arma (la I, la coma o el inventario) y se usa con el ataque de siempre.
- Llega a unos tres metros («alcance»). Quien lo recibe tose, no ve y se lleva las manos a la cara: durante unos
  segundos («aturde») no ataca ni persigue, a veces suelta lo que lleva y, al pasársele, a menudo huye. No quita vida.
  Quien va muy borracho o muy colocado aguanta algo más. A quemarropa o con el viento en contra, te llega a ti un poco.
- La ley: llevarlo es legal. Usarlo para defenderte (te atacan, te atracan, te acosan) no es delito. Usarlo contra quien
  no te ha hecho nada es una agresión leve, que no pasa de una estrella; contra un agente, algo más.
- El suceso «De noche, alguien te sigue» (sucesos de vida.json, clase «acoso»): alguien te sigue a pie y acaba
  cortándote el paso. Puedes alejarte, ir a un sitio con luz y gente, gritar pidiendo ayuda, llamar al 112 desde el
  móvil o usar el espray. Se quita en Opciones, La calle, como los demás sucesos.
- En un servidor en línea, el espray funciona con la gente que lleva tu juego, pero no con los otros jugadores ni con la
  gente que lleva el servidor: el juego lo dice al intentarlo.

Los números y las frases están en los datos (sección «defensa» de vida.json).
"""
from .i18n import tr
import math
import random

from . import gente as G
from . import mundo as M
from . import noqueo
from .ajustes import Ajustes
from .entidades import Persona

AJ = Ajustes("defensa", {
    # el espray
    "rebote_cerca": 1.2, "rebote_cerca_pct": 50, "viento_pct": 12, "tos_propia": 6, "tos_cada": 1.4, "tos_npc_cada": 1.6,
    "factor_ebrio": 0.55, "ebrio_noche_pct": 12, "deterioro_aguanta": 40, "suelta_pct": 50, "huye_pct": 45,
    "delito_civil": 1.5, "delito_tope": 3.9, "delito_agente": 3,
    # el suceso de noche
    "sigue_dist": 9, "sigue_segundos": 18, "vel_sigue": 1.7, "vel_acerca": 3.2, "encara_dist": 2.2, "escapa_dist": 45,
    "refugio_dist": 10, "grito_base_pct": 45, "grito_testigo_pct": 15, "grito_radio": 40, "llamada_segundos": 25,
    "dar_pct": 60, "correr_pct": 50, "acosador_ebrio_pct": 35, "acosador_huye_pct": 85, "paso_cada": 0.55,
    "gracias_prestigio": 1, "llamada_prestigio": 0.5,
    # de noche, armas pesadas (1.8.5, foro 976): por ciento de las veces, con «a veces» y con «a menudo»; más de madrugada
    "pesada_a_veces_pct": 20, "pesada_a_menudo_pct": 45, "pesada_madrugada": 1.5,
}, {
    "armas_noche": ["escopeta", "subfusil", "fusil", "escopeta_corredera"],
    "frases_pesada": [tr("Y no es una navaja: lleva {arma}. Esto es otra cosa."),
                      tr("Bajo la chaqueta asoma {arma}. Plantarle cara puede salir muy caro.")],
    "refugios": ["comisaria", "hospital", "hotel", "bar", "taberna", "farmacia", "discoteca"],
    "frases_rocia": [tr("Le rocías la cara con el gas pimienta. {nombre} tose, se lleva las manos a los ojos y no ve: durante unos segundos no puede hacerte nada. Aléjate.")],
    "frases_falla": [tr("El chorro no le da en la cara: {nombre} se aparta a tiempo.")],
    "frases_lejos": [tr("Demasiado lejos para el espray: {nombre} está a {metros}, y solo llega a {alcance}. No gastas nada.")],
    "frases_nadie": [tr("No hay nadie a tu alcance: el espray solo llega a {alcance}. No gastas nada.")],
    "frases_vacio": [tr("El espray está vacío. En una farmacia o en una tienda venden otro, con {n} pulverizaciones.")],
    "frases_quedan": [tr("Te quedan {n} pulverizaciones.")],
    "frases_ultima": [tr("Era la última pulverización: el espray está vacío.")],
    "frases_rebote_cerca": [tr("Tan de cerca, el gas te llega también a ti: toses y te lloran los ojos unos segundos.")],
    "frases_rebote_viento": [tr("Una racha de viento en contra te devuelve parte de la nube: toses y te lloran los ojos unos segundos.")],
    "frases_suelta": [tr("Se le cae al suelo lo que llevaba en la mano: {arma}.")],
    "frases_ebrio": [tr("Va muy borracho o muy colocado: le afecta menos y se recupera antes.")],
    "frases_recupera": [tr("{nombre} se recupera del gas.")],
    "frases_huye": [tr("{nombre} se recupera del gas y se va corriendo.")],
    "frases_defensa": [tr("Te defendías: usar el espray así no es delito. Usarlo contra quien no te ha hecho nada, sí.")],
    "frases_servidor_jugador": [tr("En un servidor, el espray no afecta a los otros jugadores: a ellos no les hace nada. Sirve contra quien te ataca y lleva tu propio juego.")],
    "frases_servidor_comun": [tr("A la gente que lleva el servidor, la que ven todos los jugadores, el espray no le afecta. Sirve contra quien te ataca y lleva tu propio juego.")],
    "frases_vehiculo": [tr("Desde el vehículo no puedes usar el espray: bájate antes.")],
    "frases_acerca": [tr("Quien te seguía aprieta el paso: viene directo hacia ti. {situar}.")],
    "frases_encara": [tr("Se te pone delante, demasiado cerca: «Dame la cartera y el móvil. Sin hacer ruido.»"),
                      tr("Te corta el paso: «¿Adónde vas tan deprisa? Suelta lo que lleves.»")],
    "frases_escapas": [tr("Has puesto tierra de por medio: ya no te sigue nadie.")],
    "frases_refugio": [tr("Llegas a {lugar}, con luz y gente: quien te seguía se da la vuelta y se va.")],
    "frases_grito_ok": [tr("Gritas pidiendo ayuda. Se enciende una luz, alguien se asoma y otro viene corriendo: quien te acosaba se va a toda prisa.")],
    "frases_grito_mal": [tr("Gritas pidiendo ayuda, pero no hay nadie que te oiga. Se pone más agresivo y se te echa encima. Defenderte no es delito.")],
    "frases_das": [tr("Le das {euros} euros y se va. Lo del banco y lo de casa sigue a salvo.")],
    "frases_corres_ok": [tr("Echas a correr hacia una calle con luz y le dejas atrás.")],
    "frases_corres_mal": [tr("Te alcanza, te quita {euros} euros y se va corriendo.")],
    "frases_plantas": [tr("Le plantas cara y se te echa encima. Defenderte no es delito.")],
    "frases_tras_gas": [tr("Tienes unos segundos: aléjate, o llama al 112 desde el móvil.")],
    "frases_112": [tr("Llamas al 112. «Emergencias, dígame.» Cuentas que alguien te sigue y dónde estás. «Una patrulla va para allá. Vaya hacia un sitio con luz y gente.»")],
    "frases_112_llega": [tr("Llega una patrulla. Quien te seguía se esfuma en cuanto ve las luces. Los agentes te acompañan un trecho y toman nota.")],
    "frases_112_detienen": [tr("Llega una patrulla y se lleva a {nombre}, que todavía no ve bien. Toman nota de lo ocurrido.")],
    "frases_112_nada": [tr("Llamas al 112. «Emergencias, dígame.» Como no pasa nada urgente, te dicen que vuelvas a llamar si lo necesitas. Una ambulancia se pide en el móvil, en Servicios.")],
    "frases_112_auxilio": [tr("Llamas al 112 y cuentas que te están atacando. Avisan a la patrulla más cercana.")],
    "frases_112_denuncia": [tr("Llamas al 112 y cuentas lo que te ha pasado. Toman nota y patrullarán la zona.")],
    "frases_112_ya": [tr("Ya has llamado al 112: la patrulla está de camino.")],
    "frases_fin_huye": [tr("Se ha ido. Si quieres, llama al 112 desde el móvil y cuéntalo.")],
}, cero=("rebote_cerca_pct", "viento_pct", "ebrio_noche_pct", "suelta_pct", "huye_pct", "acosador_ebrio_pct", "acosador_huye_pct",
         "gracias_prestigio", "llamada_prestigio", "grito_testigo_pct", "deterioro_aguanta", "pesada_a_veces_pct", "pesada_a_menudo_pct"))


def arma_atracador(p, armas):
    """El arma de quien te atraca de noche (1.8.5, foro 976): con la opción «atracos_noche», a veces un arma pesada, más de
    madrugada. Devuelve (arma, pesada)."""
    modo = p.cfg["atracos_noche"]
    pesadas = [a for a in AJ.lista("armas_noche") if a in p.armas_d]
    if modo in ("a_veces", "a_menudo") and pesadas and p.es_noche() and not getattr(p, "en_servidor", False):
        pct = AJ("pesada_" + modo + "_pct")
        try:
            if 0 <= (p.reloj % 1440) / 60.0 < 5:                 # de madrugada, peor
                pct *= AJ("pesada_madrugada")
        except Exception:
            pass
        if random.random() * 100 < pct:
            return random.choice(pesadas), True
    return random.choice(armas), False


def frase_pesada(p, arma):
    return AJ.frase("frases_pesada", arma=p.armas_d[arma]["nombre"].lower())


def opciones(lista_p, D):
    """La opción, en La calle (menus_opciones.py)."""
    return [lista_p("atracos_noche", tr("De noche, los atracadores van mejor armados"),
                    {"a_veces": tr("a veces"), "a_menudo": tr("a menudo"), "no": tr("no, como de día")},
                    tr("Quien te atraca de noche por la calle puede llevar un arma pesada, una escopeta o un fusil, y no la navaja de siempre: lo notas cuando te corta el paso, "
                       "y ahí el gas pimienta o darle lo que pide valen más que plantarle cara. De madrugada, más a menudo. A veces es lo de serie; a menudo, el doble; "
                       "con no, como los atracos de día. Cámbialo con las flechas izquierda y derecha."),
                    depende=D("sucesos"))]


def frase(a, k, **kw):
    """La frase de esa arma de defensa si la trae en sus datos (la pistola aturdidora, 1.8.6), o la del espray."""
    propia = (a or {}).get(k)
    if isinstance(propia, str) and propia.strip():
        for clave, valor in kw.items():
            propia = propia.replace("{" + clave + "}", str(valor))
        return propia
    return AJ.frase(k, **kw)


def es_defensa(a):
    return (a or {}).get("tipo") == "defensa"


def cargas(a):
    """Las pulverizaciones que trae un espray nuevo."""
    try:
        return max(1, int((a or {}).get("cargador", 5)))
    except (TypeError, ValueError):
        return 5


def aturde(a):
    """Los segundos que deja sin poder atacar a quien lo recibe."""
    try:
        return max(1.0, float((a or {}).get("aturde", 12)))
    except (TypeError, ValueError):
        return 12.0


def carga_txt(n):
    return tr("una pulverización") if n == 1 else tr("{n} pulverizaciones").format(n=n)


class Defensa:
    """Mixin de Partida."""

    # ------------------------------------------------------------------ el espray
    def espray(self):
        """El espray de defensa que llevas encima, o None: el que tienes en la mano o, si no, el primero."""
        j = self.j
        if j.arma in j.armas and es_defensa(self.armas_d.get(j.arma)):
            return j.arma
        return next((i for i in self.orden_armas if i in j.armas and es_defensa(self.armas_d.get(i))), None)

    def cargas_espray(self, ident=None):
        ident = ident or self.espray()
        return int((self.j.armas.get(ident) or {}).get("cargador", 0)) if ident else 0

    def rociar(self, a):
        """El ataque con el espray en la mano: a quien tengas fijado o al más cercano, a menos de su alcance."""
        j = self.j
        if j.veh:
            self.app.son("error")
            self.decir(AJ.frase("frases_vehiculo"), True)
            j.t_ataque = 0.5
            return
        x, y = self.pos()
        alcance = float(a.get("alcance", 3.0))
        o = self.objetivo if self.objetivo is not None and not getattr(self.objetivo, "muerto", False) and isinstance(self.objetivo, Persona) else None
        if o is not None and o.dist(x, y) > alcance:
            cerca = self._a_rociar(x, y, alcance)
            if not cerca:
                self.decir(AJ.frase("frases_lejos", nombre=o.nombre, metros=M.metros(o.dist(x, y)), alcance=M.metros(alcance)), True)
                j.t_ataque = 0.4
                return
            o = cerca[0]
        if o is None:
            cerca = self._a_rociar(x, y, alcance)
            remoto = self._jugador_a_rociar(x, y, alcance)
            if not cerca and remoto is None:
                self.decir(AJ.frase("frases_nadie", alcance=M.metros(alcance)), True)
                j.t_ataque = 0.4
                return
            o = cerca[0] if cerca else remoto
        self.rociar_a(o, a)

    def _a_rociar(self, x, y, alcance):
        """Quien está al alcance del espray, del más cercano al más lejano. Con la puntería manual, solo quien tienes delante."""
        cand = [p for p in self.personas if not p.muerto and p.tipo not in ("aliado", "perro") and p.dist(x, y) <= alcance]
        if self.cfg["punteria"] != "completa":
            frente = self.j.rumbo
            cand = [p for p in cand if abs(M.norm180(M.rumbo_a(p.x - x, p.y - y) - frente)) < 40] or [p for p in cand if p.dist(x, y) < 1.5]
        return sorted(cand, key=lambda p: p.dist(x, y))

    def _jugador_a_rociar(self, x, y, alcance):
        if not getattr(self, "en_servidor", False):
            return None
        cerca = [r for r in getattr(self, "remotos", {}).values() if getattr(r, "mapa", None) == self.mundo.id and getattr(r, "visto", True) and r.dist(x, y) <= alcance]
        return min(cerca, key=lambda r: r.dist(x, y)) if cerca else None

    def rociar_a(self, p, a=None):
        """Una pulverización a esa persona. Devuelve True si le ha dado."""
        j = self.j
        if a is None or not es_defensa(a):
            ident = self.espray()
            a = self.armas_d.get(ident)
        else:
            ident = a["id"]
        if not ident or ident not in j.armas:
            return False
        m = j.armas[ident]
        j.t_ataque = float(a.get("cadencia", 1.2))
        if getattr(p, "tipo", "") == "jugador":                  # otro jugador en un servidor: no le pasa nada
            self.decir(AJ.frase("frases_servidor_jugador"), True)
            return False
        if getattr(p, "po_id", None) is not None or getattr(p, "pe_id", None) is not None:      # la gente que lleva el servidor
            self.decir(AJ.frase("frases_servidor_comun"), True)
            return False
        if m.get("cargador", 0) <= 0:
            self.son("espray_vacio", vol=0.7)
            self.decir(frase(a, "frases_vacio", n=cargas(a)), True)
            return False
        m["cargador"] -= 1
        x, y = self.pos()
        self.son(a.get("sonido") or "espray", vol=0.8, tono=random.uniform(0.96, 1.04))
        d = p.dist(x, y)
        dio = random.random() <= float(a.get("precision", 0.9))
        legitimo = self.gas_legitimo(p)
        if dio:
            self.gasear(p, a)
            self.agente_al_aturdir(p)                        # de servicio, el sospechoso rociado o aturdido se rinde (agente.py)
        else:
            self.decir(frase(a, "frases_falla", nombre=p.nombre))
        self._gas_ley(p, legitimo)
        rebote = None
        if a.get("sin_rebote"):                                  # la aturdidora no tiene nube que te vuelva
            pass
        elif d < AJ("rebote_cerca") and random.random() * 100 < AJ("rebote_cerca_pct"):
            rebote = "frases_rebote_cerca"
        elif random.random() * 100 < AJ("viento_pct"):
            rebote = "frases_rebote_viento"
        if rebote:
            self.toser_tu(rebote)
        quedan = m["cargador"]
        if quedan <= 0:
            self.decir(frase(a, "frases_ultima"))
        elif quedan <= 2:
            self.decir(frase(a, "frases_quedan", n=quedan))
        j.stats["gas_pimienta"] = j.stats.get("gas_pimienta", 0) + 1
        return dio

    def gas_legitimo(self, p):
        """¿Te estabas defendiendo? De quien te ataca, te atraca o te acosa, y de quien viene a por ti. No de un vecino ni de un agente."""
        if getattr(p, "acoso", False):
            return True
        if p.tipo == "civil":                                    # un vecino, solo si es él quien se te ha echado encima
            return bool(getattr(p, "agresor", False) and p.hostil and not getattr(p, "provocado", False))
        if p.tipo == "policia":
            return False
        return self.es_agresor(p) or getattr(p, "agresor", False) or p.tag == "evento" or bool(p.hostil)

    def _gas_ley(self, p, legitimo):
        if legitimo:
            if "defensa_gas" not in self.j.recordado:
                self.j.recordado.append("defensa_gas")
                self.decir(AJ.frase("frases_defensa"))
            return
        if not getattr(p, "agresor", False):
            p.provocado = True                                   # le has atacado tú primero: ya no vale decir que fue defensa propia
        from .combate import UMBRAL
        if p.tipo == "policia":
            self.delito(AJ("delito_agente"), tr("agredir a un agente con gas pimienta"), siempre=True)
        else:
            self.delito(AJ("delito_civil"), tr("usar el gas pimienta sin motivo"), tope=min(AJ("delito_tope"), UMBRAL[1] - 0.01))

    def gasear(self, p, a):
        """Le da el gas: tose, no ve y queda sin poder hacer nada unos segundos. No le quita vida."""
        dur = aturde(a)
        ebrio = getattr(p, "ebrio", None)
        if ebrio is None:                                        # de noche, alguno va muy borracho o muy colocado
            ebrio = p.tipo != "policia" and self.es_noche() and random.random() * 100 < AJ("ebrio_noche_pct")
            p.ebrio = ebrio
        if ebrio:
            dur *= AJ("factor_ebrio")
        ya = getattr(p, "t_gas", 0) > 0
        p.t_gas = max(getattr(p, "t_gas", 0), dur)
        p.t_tos = 0.0
        p.sin_tos = bool(a.get("sin_rebote"))                   # la aturdidora no hace toser
        p.t_arresto = 0.0
        p.t_disparo = max(p.t_disparo, 1.0)
        p.amartillado = False
        if p.tipo == "civil" and p.estado in ("pasea", "huye"):
            p.estado = "quieto"
        self.son(a.get("sonido_da") or "escozor", xy=(p.x, p.y), ref=5, maxd=40, vol=0.8, tono=p.tono)
        if ya:
            return
        texto = frase(a, "frases_rocia", nombre=p.nombre)
        if ebrio:
            texto += " " + AJ.frase("frases_ebrio")
        arma = p.arma if p.arma and p.arma != "punos" and p.arma in self.armas_d else None
        if arma and p.tipo != "policia" and random.random() * 100 < AJ("suelta_pct"):
            p.arma = "punos"
            texto += " " + AJ.frase("frases_suelta", arma=self.armas_d[arma]["nombre"])
        self.decir(texto, True)

    def toser_tu(self, frase):
        """El gas te llega a ti: toses unos segundos y tardas en volver a atacar. Con mucho encima, lo notas menos."""
        dur = AJ("tos_propia")
        try:
            if AJ("deterioro_aguanta") > 0 and self.deterioro() >= AJ("deterioro_aguanta"):
                dur *= AJ("factor_ebrio")
        except Exception:
            pass
        self._tos_propia = max(getattr(self, "_tos_propia", 0.0), dur)
        self._t_tos_propia = 0.0
        self.j.t_ataque = max(self.j.t_ataque, min(2.0, dur / 3))
        self.decir(AJ.frase(frase))

    def gaseado(self, p):
        return getattr(p, "t_gas", 0) > 0 and not p.muerto

    def actualizar_defensa(self, dt):
        """Quien ha recibido el gas tose hasta que se le pasa; tú también, si te ha llegado. Y el suceso de noche."""
        if getattr(self, "_tos_propia", 0) > 0:
            self._tos_propia -= dt
            self._t_tos_propia = getattr(self, "_t_tos_propia", 0.0) - dt
            if self._t_tos_propia <= 0 and self._tos_propia > 0:
                self._t_tos_propia = AJ("tos_cada") * random.uniform(0.8, 1.2)
                self.son("tos", vol=0.6, tono=random.uniform(0.95, 1.05))
        x, y = self.pos()
        for p in self.personas:
            if p.muerto or getattr(p, "t_gas", 0) <= 0:
                continue
            p.t_gas -= dt
            p.t_tos = getattr(p, "t_tos", 0.0) - dt
            if p.t_gas > 0:
                if p.t_tos <= 0 and not getattr(p, "sin_tos", False):
                    p.t_tos = AJ("tos_npc_cada") * random.uniform(0.7, 1.3)
                    self.son("tos", xy=(p.x, p.y), ref=4, maxd=35, vol=0.7, tono=p.tono)
                continue
            p.t_gas = 0
            self._se_le_pasa(p, x, y)
        if getattr(self, "_t_112", 0) > 0:
            self._t_112 -= dt
            if self._t_112 <= 0:
                self._llega_patrulla()
        self.sis.noqueo.paso(dt)                                 # quien está KO vuelve en sí; a quien tienes reducido no le sueltas

    def _se_le_pasa(self, p, x, y):
        cerca = p.dist(x, y) < 40
        if getattr(p, "acoso", False):                           # el que te seguía: lo lleva el suceso
            return
        if p.tipo == "civil":
            self.asustar(p, 15, callar=True)
            if cerca:
                self.decir(AJ.frase("frases_recupera", nombre=p.nombre))
            return
        huye = AJ("acosador_huye_pct") if getattr(p, "huye_gas", False) else AJ("huye_pct")      # quien te atracaba por la calle casi siempre se va
        if p.tipo not in ("policia",) and p.hostil and random.random() * 100 < huye:
            p.hostil, p.estado, p.t_estado, p.bloque = False, "huye", 20.0, None
            if cerca:
                self.decir(AJ.frase("frases_huye", nombre=p.nombre))
            return
        if cerca:
            self.decir(AJ.frase("frases_recupera", nombre=p.nombre))

    # ------------------------------------------------------------------ el 112
    def llamar_112(self):
        """La llamada a emergencias, desde el móvil: con alguien que te sigue, viene una patrulla; si te atacan o tienes a
        alguien reducido, va la más cercana o sale una, y se dice cuánto tardará o por qué no viene nadie (noqueo.py); si ya
        ha pasado, lo cuentas."""
        self.son("notificacion", cat="interfaz")
        ev = self.evento if getattr(self, "evento", None) and self.evento.get("clase") == "acoso" else None
        if ev is not None:
            if getattr(self, "_t_112", 0) > 0:
                self.decir(AJ.frase("frases_112_ya"), True)
                return
            self._t_112 = AJ("llamada_segundos")
            ev["llamado"] = True
            self.cambiar_ciudadania(AJ("llamada_prestigio"))
            self.decir(AJ.frase("frases_112"), True)
            return
        x, y = self.pos()
        if any(not p.muerto and p.hostil and p.tipo not in ("policia", "aliado", "perro") and p.dist(x, y) < 60 for p in self.personas) \
                or self.sis.noqueo.hay_que_llevar(x, y):
            self.decir(self.sis.noqueo.llamar(), True)
            return
        if self.t - getattr(self, "_t_acoso_fin", -1e9) < 600:
            self._t_acoso_fin = -1e9
            self.cambiar_ciudadania(AJ("llamada_prestigio"))
            self.decir(AJ.frase("frases_112_denuncia"), True)
            return
        self.decir(AJ.frase("frases_112_nada"), True)

    def _llega_patrulla(self):
        ev = self.evento if getattr(self, "evento", None) and self.evento.get("clase") == "acoso" else None
        if ev is None:
            return
        q = (ev.get("personas") or [None])[0]
        x, y = self.pos()
        self.son("sirena", xy=self.mundo.punto_libre(x + 25, y), ref=10, maxd=200, vol=0.6)
        if q is not None and self.gaseado(q):
            self._fin_acoso(AJ.frase("frases_112_detienen", nombre=q.nombre), quitar=True)
        else:
            self._fin_acoso(AJ.frase("frases_112_llega"), quitar=True)

    # ------------------------------------------------------------------ el suceso: de noche, alguien te sigue
    def acoso_posible(self):
        j = self.j
        return self.es_noche() and not j.veh and not getattr(self, "nadando", False) and self.mundo.tipo not in ("mar", "isla")

    def empezar_acoso(self, s):
        """Alguien empieza a seguirte, unos pasos por detrás."""
        j = self.j
        x, y = self.pos()
        ang = math.radians((j.rumbo + 180) % 360)
        dist = AJ("sigue_dist")
        armas = [a for a in (s.get("armas") or ["punos", "navaja"]) if a in self.armas_d] or ["punos"]
        clase = str(s.get("enemigo") or "atracador")
        f = G.enemigo(G.grupo(clase, tipo=str(s.get("nombre_enemigo") or tr("Quien te sigue")), arma=random.choice(armas), salud=int(s.get("salud", 55))))
        q = G.vestir(Persona("enemigo", *self.mundo.punto_libre(x + math.sin(ang) * dist, y + math.cos(ang) * dist), f["nombre"]), f)
        q.nombre = str(s.get("nombre_enemigo") or tr("Quien te sigue"))
        q.arma, q.pesada = arma_atracador(self, armas)          # de noche, a veces un arma pesada (foro 976)
        q.hostil, q.estado, q.activo, q.tag = False, "acecha", True, "evento"
        q.agresor = True                                         # te sigue de forma amenazante: defenderte no es delito
        q.acoso = True
        q.acecha = True
        q.ebrio = random.random() * 100 < AJ("acosador_ebrio_pct")
        q.t_paso = 0.0
        self.personas.append(q)
        self.evento = {"tipo": s.get("id", "acoso"), "clase": "acoso", "t": float(s.get("duracion", 120)), "personas": [q], "premio": 0,
                       "suceso": s, "fase": "sigue", "t_fase": AJ("sigue_segundos")}
        self._t_112 = 0.0
        self.son(s.get("sonido") or "acecho", cat="interfaz")
        aviso = str(s.get("aviso") or s.get("nombre") or "")
        self.decir(aviso.replace("{situar}", self.situar(q.x, q.y, str(s.get("situar") or tr("Está")))))

    def acoso_paso(self, ev, dt):
        """Un paso del suceso: sigue, se acerca, te corta el paso; y si te alejas, te refugias, te defiendes o se va."""
        q = (ev.get("personas") or [None])[0]
        s = ev.get("suceso") or {}
        if q is None or q not in self.personas:
            self._fin_acoso(None)
            return
        x, y = self.pos()
        d = q.dist(x, y)
        fase = ev.get("fase")
        if q.muerto or noqueo.fuera_de_combate(q):              # abatido, KO o reducido: se acabó (KO o reducido, se queda ahí)
            self._fin_acoso(str(s.get("gracias") or ""), premio=True)
            return
        if self.gaseado(q):                                      # le has rociado: no ve, tose, no puede seguirte
            ev["fase"] = "cegado"
            q.hostil, q.acecha = False, True
            return
        if fase == "pelea":
            if d > AJ("escapa_dist"):
                self._fin_acoso(AJ.frase("frases_escapas"), quitar=True)
            elif ev["t"] <= 0:
                self._fin_acoso(str(s.get("pierdes") or ""), quitar=True)
            return
        if fase == "cegado":                                     # se le ha pasado el gas: casi siempre se va
            if random.random() * 100 < AJ("acosador_huye_pct"):
                ev["fase"] = "huye"
                self.decir(AJ.frase("frases_huye", nombre=q.nombre))
            else:
                self._pelea_acoso(None)
            return
        if fase == "huye":
            self._huir(q, x, y, d, dt, vel=4.6)
            if d > AJ("escapa_dist"):
                self._fin_acoso(AJ.frase("frases_fin_huye"), quitar=True)
            return
        # sigue o se acerca: ¿te has alejado o has llegado a un sitio con gente?
        if d > AJ("escapa_dist"):
            self._fin_acoso(AJ.frase("frases_escapas"), quitar=True)
            return
        refugio = self._refugio_cerca(x, y)
        if refugio is not None:
            self._fin_acoso(AJ.frase("frases_refugio", lugar=refugio.nombre), quitar=True)
            return
        if ev["t"] <= 0:
            self._fin_acoso(str(s.get("pierdes") or ""), quitar=True)
            return
        q.t_paso = getattr(q, "t_paso", 0.0) - dt
        if fase == "sigue":
            ev["t_fase"] = ev.get("t_fase", 0) - dt
            if d > AJ("sigue_dist"):
                self._andar_hacia(q, x, y, AJ("vel_sigue") * (1.6 if d > AJ("sigue_dist") * 2 else 1.0), dt)
            if q.t_paso <= 0 and d < 30:
                q.t_paso = AJ("paso_cada")
                self.son("paso_npc", xy=(q.x, q.y), ref=3, maxd=30, vol=0.8, tono=0.86)
            if ev["t_fase"] <= 0:
                ev["fase"] = "acerca"
                self.son("acecho", xy=(q.x, q.y), ref=5, maxd=60, vol=0.6)
                self.decir(AJ.frase("frases_acerca", situar=self.situar(q.x, q.y, tr("Está"))), prioridad="urgente")
            return
        if fase == "acerca":
            self._andar_hacia(q, x, y, AJ("vel_acerca"), dt)
            if q.t_paso <= 0 and d < 30:
                q.t_paso = AJ("paso_cada") * 0.6
                self.son("paso_npc", xy=(q.x, q.y), ref=3, maxd=30, vol=0.9, tono=0.86)
            if d <= AJ("encara_dist") and self.app.pila and self.app.pila[-1] is self:
                ev["fase"] = "encara"
                self.encara_acoso(q)

    def _refugio_cerca(self, x, y):
        tipos = set(AJ.lista("refugios"))
        cerca = [l for l in self.mundo.lugares.values() if l.tipo in tipos and math.hypot(l.x - x, l.y - y) <= AJ("refugio_dist")]
        return min(cerca, key=lambda l: math.hypot(l.x - x, l.y - y)) if cerca else None

    def encara_acoso(self, q):
        """Te corta el paso: qué haces. Con el espray, se puede usar desde aquí."""
        from .menus import Menu, Opcion
        app, j = self.app, self.j
        quita = int(j.dinero * AJ("dar_pct") / 100.0)
        self.son("acecho", xy=(q.x, q.y), ref=4, maxd=40, vol=0.8)

        def hecho():
            app.cerrar(m)

        def rociar():
            hecho()
            if self.rociar_a(q, self.armas_d.get(self.espray())):
                self.decir(AJ.frase("frases_tras_gas"))
            else:
                self._pelea_acoso(None)

        def gritar():
            hecho()
            self.son("grito", vol=0.8)
            testigos = sum(1 for p in self.personas if p.tipo == "civil" and not p.muerto and p.dist(q.x, q.y) < AJ("grito_radio"))
            if random.random() * 100 < min(95.0, AJ("grito_base_pct") + AJ("grito_testigo_pct") * testigos):
                for p in self.personas:
                    if p.tipo == "civil" and not p.muerto and p.dist(q.x, q.y) < AJ("grito_radio"):
                        self.voz_persona(p, "grito", vol=0.4)
                        break
                self.evento["fase"] = "huye"
                self.decir(AJ.frase("frases_grito_ok"), True)
            else:
                self._pelea_acoso("frases_grito_mal")

        def dar():
            hecho()
            j.dinero -= quita
            j.stats["atracado"] = j.stats.get("atracado", 0) + quita
            self.cambiar_animo(-5)
            self.evento["fase"] = "huye"
            self.decir(AJ.frase("frases_das", euros=quita), True)

        def correr():
            hecho()
            if random.random() * 100 < AJ("correr_pct"):
                self._fin_acoso(AJ.frase("frases_corres_ok"), quitar=True)
            else:
                j.dinero -= quita
                self.evento["fase"] = "huye"
                self.decir(AJ.frase("frases_corres_mal", euros=quita), True)

        def plantar():
            hecho()
            self._pelea_acoso("frases_plantas")
        ops = []
        esp = self.espray()
        if esp and self.cargas_espray(esp) > 0:
            ops.append(Opcion(tr("Rociarle con el gas pimienta: te quedan {n}").format(n=carga_txt(self.cargas_espray(esp))), rociar,
                              ayuda=tr("Le das en la cara: tose, no ve y durante unos segundos no puede hacerte nada. Casi siempre se va. Defenderte así no es delito.")))
        ops += [Opcion(tr("Gritar pidiendo ayuda"), gritar, ayuda=tr("Cuanta más gente haya cerca, más fácil es que se vaya. Si no te oye nadie, se pone más agresivo.")),
                Opcion(tr("Darle lo que llevas: pierdes {quita} euros").format(quita=quita), dar,
                       ayuda=tr("Se va sin hacerte daño. Solo pierdes una parte de lo que llevas encima. Lo del banco y lo de casa no lo toca.")),
                Opcion(tr("Echar a correr"), correr, ayuda=tr("La mitad de las veces le dejas atrás; si te alcanza, te quita lo mismo que si se lo hubieras dado.")),
                Opcion(tr("Plantarle cara"), plantar, ayuda=tr("Se te echa encima y hay que pelear. Defenderte no es delito."))]
        m = Menu(app, AJ.frase("frases_encara") + (" " + frase_pesada(self, q.arma) if getattr(q, "pesada", False) else ""), ops, escapable=False)
        app.abrir(m)

    def _pelea_acoso(self, frase):
        ev = self.evento
        q = (ev.get("personas") or [None])[0] if ev else None
        if q is None:
            return
        ev["fase"] = "pelea"
        q.acecha = False
        q.hostil, q.estado, q.activo = True, "ataca", True
        if frase:
            self.decir(AJ.frase(frase), True)

    def _fin_acoso(self, texto, quitar=False, premio=False):
        ev = self.evento
        if ev and premio:
            self.j.stats["eventos"] = self.j.stats.get("eventos", 0) + 1
            self.cambiar_ciudadania(AJ("gracias_prestigio"))
        for q in (ev or {}).get("personas") or []:
            q.acecha = False
            if quitar and q in self.personas and not q.muerto:
                self.personas.remove(q)
        self._t_112 = 0.0
        self._t_acoso_fin = self.t
        self._fin_evento(texto or None)
