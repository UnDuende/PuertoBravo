"""Lo que hacen los vecinos según lo que cobras de protección en sus barrios (proteccion_barrios.py pone el precio).

- Si cobras, un comerciante puede hablar con la prensa: tu fama y tu ciudadanía bajan y, con tanto miedo en la calle,
  los negocios del barrio venden menos unos días (el barrio te da menos). Cuanto más caro, más fácil; con los contratos
  voluntarios o sin cobrar, nunca. Opción «Los comerciantes hablan con la prensa».
- Si no cobras en un barrio, o solo con contratos voluntarios, a los tuyos les llega menos y se desaniman, pero el barrio
  te ayuda: te avisa de los operativos de la policía (tu pista se enfría y los tuyos que están de encargo van con
  cuidado ese día), te cuenta por dónde se mueve una banda rival (te avisan antes de un asalto), te pasa chivatazos para
  robarles (banda_encargos.py) y, si la policía te busca y vas a pie por allí, alguien te esconde en su portal. Opción
  «Los barrios que no pagan te ayudan».

Cuánto ayuda o cuánto habla con la prensa cada precio está en sus niveles (foro_banda.json, niveles_proteccion: «ayuda» y
«periodico»); los números y las frases, en la sección proteccion_vecinos. Solo sin conexión, como el precio de la
protección. Subsistema p.sis.proteccion_vecinos; lo que guarda, en j.proteccion_vecinos (estado_evolucion.py).
"""
import random

from . import gente
from .ajustes import Ajustes
from .i18n import tr
from .subsistemas import Subsistema, registrar

AJ = Ajustes("proteccion_vecinos", {
    "prensa_rep": 2, "prensa_ciudadania": 2, "prensa_dias": 3, "prensa_pct": 20,
    "aviso_puntos": 3, "info_dias": 4, "chivatazo_dias": 3, "esconde_pct": 35, "esconde_cada": 90, "esconde_lealtad": 40,
}, {
    "frases_prensa": [tr("Un comerciante de {barrio} ha contado en el periódico lo que le cobras. Con tanto miedo en la calle, los negocios del barrio venden menos unos días, y tu nombre queda feo."),
                      tr("Sale en la prensa: los tenderos de {barrio} denuncian que pagan protección. La gente compra menos allí estos días, y se habla mal de ti.")],
    "frases_aviso": [tr("Los vecinos de {barrio} te avisan: la policía prepara un operativo por la zona. Hoy los tuyos irán con más cuidado."),
                     tr("Una vecina de {barrio} te llama en voz baja: esta noche hay controles de la policía. Lo saben los tuyos.")],
    "frases_aviso_busqueda": [tr("Cambias tus rutas y tu pista se enfría.")],
    "frases_info": [tr("Una vecina de {barrio} te cuenta que los de {banda} rondan el barrio. Si preparan algo contra ti, lo sabrás antes."),
                    tr("En {barrio} te dicen por dónde se mueven los de {banda} estos días. Ya no te pillarán por sorpresa.")],
    "frases_chivatazo": [tr("Un tendero de {barrio} te pasa un chivatazo: los de {banda} guardan su recaudación en un sitio sin vigilancia. Si mandas a alguien a robarles estos días, lo tendrá más fácil.")],
    "frases_esconde": [tr("Un vecino de {barrio} te abre su portal sin decir nada: esperas dentro hasta que pasa la policía."),
                       tr("En {barrio} una vecina te mete en su tienda y baja la persiana. La policía pasa de largo.")],
}, cero=("prensa_rep", "prensa_ciudadania", "prensa_pct", "aviso_puntos", "info_dias", "chivatazo_dias", "esconde_pct", "esconde_lealtad"))


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _minuto(p):
    return int(p.dia) * 1440 + int(p.reloj % 1440)


@registrar
class ProteccionVecinos(Subsistema):
    nombre = "proteccion_vecinos"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        self.azar = random.Random()                              # sus tiradas no tocan el azar del resto del juego
        self._t = 0.0

    def _activo(self):
        p = self.p
        from .proteccion_barrios import activo
        return hasattr(p, "prot_nivel") and activo(p) and bool(p.j.territorios)

    def ayuda_activa(self):
        return self._activo() and _cfg(self.p, "proteccion_ayuda", True) is not False

    def prensa_activa(self):
        return self._activo() and _cfg(self.p, "proteccion_prensa", True) is not False

    # ------------------------------------------------------------------ lo que vende el barrio
    def factor(self, bid):
        """Lo que da el barrio mientras la prensa habla de lo que cobras (proteccion_barrios.prot_factor)."""
        if not self.prensa_activa():
            return 1.0
        hasta = int(self.j.proteccion_vecinos.prensa.get(str(bid), -1) or -1)
        return 1.0 - AJ("prensa_pct") / 100.0 if hasta >= self.p.dia else 1.0

    # ------------------------------------------------------------------ cada medianoche, barrio por barrio
    def al_dia_barrio(self, bid, barrio, n, k, azar=None):
        """Lo que pasa hoy en ese barrio por su precio: la prensa o la ayuda de los vecinos. Devuelve las frases."""
        azar = azar or self.azar
        p = self.p
        avisos = []
        st = self.j.proteccion_vecinos
        if self.prensa_activa() and azar.random() * 100 < float(n.get("periodico", 0) or 0) * k:
            st.prensa[str(bid)] = p.dia + AJ.entero("prensa_dias")
            p.cambiar_reputacion(-AJ("prensa_rep"))
            if hasattr(p, "cambiar_ciudadania"):
                p.cambiar_ciudadania(-AJ("prensa_ciudadania"))
            p.son("periodico_diario", cat="interfaz", vol=0.6)
            p.j.stats["prensa_proteccion"] = p.j.stats.get("prensa_proteccion", 0) + 1
            avisos.append(AJ.frase("frases_prensa", azar, barrio=barrio))
        ayuda = float(n.get("ayuda", 0) or 0)
        if self.ayuda_activa() and ayuda > 0:
            lealtad = float(p.prot_lealtad(bid)["lealtad"])
            if azar.random() * 100 < ayuda * (0.5 + lealtad / 100.0) * p.sis.estilos.factor("ayuda_barrio"):      # con código, el barrio te ayuda más (estilos.py)
                t = self._ayuda(barrio, azar)
                if t:
                    st.ayudas = int(st.ayudas or 0) + 1
                    avisos.append(t + p.sis.estilos.nota("ayuda_barrio"))
        return avisos

    def _ayuda(self, barrio, azar):
        p = self.p
        st = self.j.proteccion_vecinos
        bandas = [b for b in gente.nombres_bandas() if b != p.j.banda_nombre and b not in (p.j.tributos or {})]
        que = azar.choice(("aviso", "info", "chivatazo") if bandas else ("aviso",))
        p.son("susurro", cat="interfaz", vol=0.6)
        if que == "aviso":
            st.avisado = _minuto(p) + 1440                     # hasta mañana a esta hora (banda_encargos.py)
            t = AJ.frase("frases_aviso", azar, barrio=barrio)
            if float(p.j.puntos_busqueda or 0) > 0 and AJ("aviso_puntos"):
                p.j.puntos_busqueda = max(0.0, float(p.j.puntos_busqueda) - AJ("aviso_puntos"))
                t += " " + AJ.frase("frases_aviso_busqueda", azar)
                if p.j.puntos_busqueda < 1:
                    p.limpiar_busqueda(hablar=False)
            return t
        banda = azar.choice(bandas)
        if que == "info":
            p.j.banda_viva.vigilados[banda] = p.dia + AJ.entero("info_dias")      # te avisan antes de un asalto a tu sede (banda_tareas.aviso_asalto)
            return AJ.frase("frases_info", azar, barrio=barrio, banda=banda)
        st.chivatazo[banda] = p.dia + AJ.entero("chivatazo_dias")
        return AJ.frase("frases_chivatazo", azar, barrio=barrio, banda=banda)

    # ------------------------------------------------------------------ te esconden
    def _al_tiempo(self, minutos, dt=0.0):
        if not dt:
            return
        self._t -= dt
        if self._t > 0:
            return
        self._t = 2.0
        p = self.p
        if not p.j.estrellas or p.j.veh or not self.ayuda_activa() or p.mundo.tipo in ("mar", "recinto"):
            return
        st = self.j.proteccion_vecinos
        ahora = _minuto(p)
        if int(st.escondido or -1) >= 0 and ahora - int(st.escondido) < AJ("esconde_cada"):
            return
        x, y = p.pos()
        b = p.mundo.barrio(x, y) or {}
        bid = b.get("id")
        if bid not in p.j.territorios:
            return
        n = p.prot_nivel(bid)
        if float(n.get("ayuda", 0) or 0) <= 0 or float(p.prot_lealtad(bid)["lealtad"]) < AJ("esconde_lealtad"):
            return
        st.escondido = ahora                                     # una vez cada tanto, salga o no
        if self.azar.random() * 100 >= AJ("esconde_pct") * p.sis.estilos.factor("esconde_barrio"):
            return
        self.esconder(b.get("nombre") or bid)

    def esconder(self, barrio):
        """Un vecino te esconde: baja un nivel de búsqueda, o la policía te pierde si solo era uno."""
        p, j = self.p, self.j
        from .combate import UMBRAL
        p.son("puerta_entrar", cat="interfaz", vol=0.6)
        texto = AJ.frase("frases_esconde", self.azar, barrio=barrio) + p.sis.estilos.nota("esconde_barrio")
        j.proteccion_vecinos.ayudas = int(j.proteccion_vecinos.ayudas or 0) + 1
        if j.estrellas > 1:
            j.puntos_busqueda = float(UMBRAL[j.estrellas - 2])
            j.estrellas -= 1
            p.sv_busqueda(j.estrellas)
            p.son("estrella_baja", cat="interfaz")
            p.decir(texto + " " + tr("Nivel de búsqueda {n}.").format(n=j.estrellas))
        else:
            p.decir(texto)
            p.limpiar_busqueda()

    def explicacion(self):
        """Las líneas que añade a «Cómo funciona el precio de la protección»."""
        lineas = []
        if self.prensa_activa():
            lineas.append(tr("Si cobras, un comerciante puede contarlo en el periódico: pierdes fama y los negocios de ese barrio venden un {pct} por ciento menos unos días.").format(pct=AJ.entero("prensa_pct")))
        if self.ayuda_activa():
            lineas.append(tr("Sin cobrar, o con contratos voluntarios, el barrio te ayuda: te avisa de los operativos de la policía, te cuenta por dónde se mueven las bandas, te pasa chivatazos para robarles y, si te buscan y vas a pie por allí, te esconde."))
        return lineas


def opciones(si_no, D):
    """Las opciones, junto al precio de la protección."""
    return [si_no("proteccion_ayuda", tr("Los barrios que no pagan te ayudan"),
                  tr("Con sí, que es lo de serie, en los barrios donde no cobras protección, o solo con contratos voluntarios, los vecinos te ayudan: te avisan de los operativos "
                     "de la policía, te cuentan por dónde se mueven las bandas rivales, te pasan chivatazos para robarles y, si te buscan y vas a pie por allí, te esconden en un portal. "
                     "A cambio, a los tuyos les llega menos y se desaniman. Con no, los vecinos no hacen nada."), depende="precio_proteccion"),
            si_no("proteccion_prensa", tr("Los comerciantes hablan con la prensa"),
                  tr("Con sí, que es lo de serie, cuando cobras protección algún comerciante puede contarlo en el periódico, tanto más cuanto más caro cobras: pierdes fama y ciudadanía, "
                     "y los negocios de ese barrio venden menos unos días. Con contratos voluntarios o sin cobrar, nunca. Con no, nadie habla con la prensa."),
                  depende=D("proteccion_consecuencias", "precio_proteccion", cuando=lambda c: c["precio_proteccion"] and c["proteccion_consecuencias"] != "ninguna"))]
