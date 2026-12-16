"""De agente, las bandas desde el otro lado (1.8.4, foro). Con el oficio de policía, en Opciones, La calle:
- «De agente, operaciones contra las bandas» (sí, de serie): en cualquier comisaría, «Unidad contra las bandas». Con
  rango, infiltrarte en una banda (te ganas su confianza y sacas información; pueden descubrirte), una redada en uno de
  sus puntos (presión sobre la banda, se debilita en su territorio y la policía de calle la tiene vigilada) y, con
  bastante información y rango, detener a su cabecilla: la banda queda desarticulada unos días. Mientras lo está, sus
  barrios están más tranquilos (se roban menos coches) y no asalta tus barrios ni va a por los tuyos. Cada operación se
  paga y cuenta para ascender, una al día.
- «De agente, sobornos y compañeros corruptos» (normal, pocos, muchos o nunca): una banda te ofrece dinero por mirar
  hacia otro lado (lo aceptas, con el riesgo de que asuntos internos se entere, o lo denuncias), y con rango puedes
  descubrir a un compañero corrupto que les avisa antes de tus redadas: denunciarle, reunir antes pruebas siguiéndole o
  callarte y cobrar tu parte.
- «De agente, represalias contra ti y los tuyos» (normal, pocas, muchas o nunca): al subir de rango o al golpear a una
  banda, puede devolvértela: una emboscada en la calle, llevarse tu coche (robo_vehiculos.py), ir a por tu familia (la
  amenaza de familia_peligro.py, con todo lo que tiene: proteger la casa, mandarles fuera, pedir protección) o, si el
  compañero corrupto se ha enterado de que le vigilas, una denuncia falsa.

Solo jugando en solitario. Los números, las frases y los compañeros están en data/datos/foro_banda.json (policia_bandas).
El estado, en Jugador.foro_banda["policia_bandas"].
"""
from .i18n import tr
import math
import random
import re

from . import gente as G
from . import registro
from .ajustes import Ajustes
from .menus import Menu, Opcion

NIVELES = ("normal", "pocos", "muchos", "nunca")
NIVELES_REP = ("normal", "pocas", "muchas", "nunca")

AJ = Ajustes("policia_bandas", {
    # las operaciones: el rango que piden (0 es agente en prácticas), lo que dan y lo que cuestan
    "rango_infiltrar": 1, "rango_redada": 2, "rango_cabecilla": 3,
    "infiltrar_intel": 35, "descubierto_pct": 30, "descubierto_n": 2, "redada_n": 3, "redada_presion": 30, "redada_rep": 12, "redada_fuerza": 25,
    "cabecilla_intel": 60, "cabecilla_n": 4, "cabecilla_rep": 30, "desarticula_min": 10, "desarticula_max": 15,
    "paga_infiltrar": 250, "paga_redada": 400, "paga_cabecilla": 1200, "servicios_operacion": 1, "presion_baja": 3, "intel_baja": 2,
    # los sobornos
    "soborno_rango": 1, "soborno_pct": 6, "soborno_base": 300, "soborno_por_rango": 250, "soborno_pillado": 20, "soborno_denuncia_paga": 150,
    "soborno_presion": 15, "soborno_dias": 3,
    # el compañero corrupto
    "corrupto_rango": 2, "corrupto_pct": 3, "corrupto_denuncia_ok": 50, "corrupto_pruebas_ok": 90, "corrupto_paga": 300, "corrupto_parte": 150,
    "corrupto_aviso_pct": 50, "corrupto_aviso_n": 2, "corrupto_pillado": 10,
    # las represalias
    "represalia_ascenso": 40, "represalia_golpe": 25, "represalia_cabecilla": 60, "represalia_denuncia": 30, "represalia_dias": 10, "emboscada_n": 3,
    "emboscada_metros": 45, "emboscada_min": 60, "emboscada_max": 360, "calma_dias": 4,
    "pocos_pct": 40, "muchos_pct": 180,
}, {
    "companeros": [tr("el agente Ruiz"), tr("la agente Ferrer"), tr("el oficial Marín"), tr("la oficial Campos"), tr("el agente Soler"), tr("la agente Navarro")],
    "frases_infiltrar": [tr("Ve de paisano a {lugar}, donde se mueve gente de {banda}, y gánate su confianza. Que no se note que eres policía."),
                         tr("Operación encubierta: en {lugar} hay gente de {banda}. Ve sin uniforme, escucha y gánate su confianza.")],
    "frases_descubierto": [tr("¡Te han reconocido! Uno de {banda} grita «¡es poli!» y sacan las armas."), tr("Alguien te ha visto en la comisaría: los de {banda} van a por ti.")],
    "frases_infiltrar_ok": [tr("Sales de allí con nombres, horarios y escondites de {banda}. Información: {intel} de 100."),
                            tr("Te has ganado su confianza: ya sabes cómo se mueve {banda}. Información: {intel} de 100.")],
    "frases_redada": [tr("Redada contra un punto de {banda} en {lugar}. Entra con tu unidad y reduce a los que se resistan."),
                      tr("Orden de entrada en {lugar}, donde {banda} guarda la mercancía. Entra y que no quede nadie armado.")],
    "frases_redada_ok": [tr("Redada cumplida: {banda} pierde un punto, mercancía y gente. Presión sobre ellos: {presion} de 100."),
                         tr("El punto de {banda} en {lugar} queda cerrado. Presión sobre la banda: {presion} de 100.")],
    "frases_cabecilla": [tr("Con lo que sabes, la orden es clara: detener a {jefe}, cabecilla de {banda}, en {lugar}. Va con escolta."),
                         tr("{jefe}, cabecilla de {banda}, se esconde en {lugar}. Ve a por {jefe}, con cuidado: no está solo.")],
    "frases_cabecilla_ok": [tr("Cae {jefe}, y con su cabecilla, {banda} se desarticula. Sus calles estarán tranquilas hasta el día {dia}."),
                            tr("Sin {jefe}, {banda} se viene abajo. Hasta el día {dia} no se reorganizan.")],
    "frases_avisados": [tr("Alguien les ha avisado: te esperan más de los que debería haber."), tr("Cuando llegas, ya lo saben. Alguien de dentro les ha dado el soplo.")],
    "frases_soborno": [tr("Te para un desconocido a la salida: «De parte de {banda}. {euros} euros por mirar hacia otro lado». Lo decides en el móvil, arriba del todo, antes de mañana."),
                       tr("Un sobre sin remite en tu taquilla: {euros} euros y una nota de {banda}: «Para que no nos molestes». Lo decides en el móvil, arriba del todo.")],
    "frases_soborno_si": [tr("Te guardas los {euros} euros de {banda}. Unos días no irás a por ellos."), tr("Aceptas el dinero de {banda}: {euros} euros. Mejor que nadie se entere.")],
    "frases_soborno_pillado": [tr("Asuntos internos te ha visto con el sobre de {banda}.")],
    "frases_soborno_no": [tr("Llevas el sobre de {banda} a asuntos internos. Te dan una gratificación de {euros} euros, y la banda se entera de que no te vendes."),
                          tr("Denuncias el soborno de {banda}. El comisario te felicita: {euros} euros de gratificación. A la banda no le ha gustado.")],
    "frases_corrupto": [tr("Algo no cuadra: cada vez que se prepara algo contra {banda}, {companero} hace una llamada. Le están pagando. En la comisaría, en la unidad contra las bandas, decides qué hacer."),
                        tr("Ves a {companero} guardarse un sobre de {banda} en el aparcamiento de la comisaría. Ahora lo sabes. Decide en la comisaría qué hacer.")],
    "frases_corrupto_seguir": [tr("Sigue a {companero} sin que te vea hasta {lugar}, donde se reúne con los de {banda}. Con eso tendrás pruebas.")],
    "frases_corrupto_pruebas": [tr("Lo tienes: {companero} recibe el dinero de {banda} delante de ti. Con estas pruebas, la denuncia no tiene vuelta atrás.")],
    "frases_corrupto_cae": [tr("Asuntos internos detiene a {companero}. Te dan {euros} euros de gratificación; {banda} se queda sin su chivato."),
                            tr("Asuntos internos se lleva a {companero} de la comisaría. Te dan {euros} euros de gratificación.")],
    "frases_corrupto_falla": [tr("Asuntos internos no ve pruebas contra {companero}, y {companero} ya sabe que le vigilas. Ten cuidado.")],
    "frases_corrupto_parte": [tr("{companero} te pasa tu parte: {euros} euros. Mejor no preguntar de dónde salen.")],
    "frases_corrupto_calla": [tr("Decides no decir nada. {companero} te guiña un ojo: «Te tocará una parte cada semana»."), tr("Callas. Desde ahora, {companero} te pasará algo cada semana.")],
    "frases_represalia_aviso": [tr("Un compañero te avisa: {banda} anda preguntando por ti. Ten cuidado estos días."),
                                tr("Mensaje de la comisaría: se oye que {banda} quiere devolvértela.")],
    "frases_emboscada": [tr("¡Un coche frena de golpe a tu lado y se bajan los de {banda}! Es una emboscada: defiéndete."),
                         tr("¡Te estaban esperando! Gente de {banda} sale de un portal, armada. Es una represalia.")],
    "frases_emboscada_ok": [tr("Se acabó la emboscada. {banda} se lo pensará antes de volver a intentarlo.")],
    "frases_familia": [tr("Tus compañeros te avisan: {banda} sabe dónde vive tu familia. Van a ir a por los tuyos. Lo tienes en el móvil, en La calle y la policía, Los tuyos en peligro.")],
    "frases_coche": [tr("Ha sido cosa de {banda}: van a por ti por ser policía.")],
    "frases_denuncia_falsa": [tr("{companero} te ha denunciado ante asuntos internos con pruebas falsas: te abren expediente.")],
}, cero=("rango_infiltrar", "rango_redada", "rango_cabecilla", "descubierto_pct", "descubierto_n", "redada_rep", "redada_fuerza", "cabecilla_rep", "servicios_operacion",
         "presion_baja", "intel_baja", "soborno_rango", "soborno_pct", "soborno_pillado", "soborno_denuncia_paga", "soborno_presion", "soborno_dias",
         "corrupto_rango", "corrupto_pct", "corrupto_parte", "corrupto_aviso_pct", "corrupto_aviso_n", "corrupto_pillado", "represalia_ascenso", "represalia_golpe",
         "represalia_cabecilla", "represalia_denuncia", "calma_dias", "paga_infiltrar", "paga_redada", "paga_cabecilla", "pocos_pct"))


def _frase(k, rng=random, **kw):
    """Una frase de los datos, con mayúscula al empezar cada oración: el compañero se nombra con su artículo («el agente
    Ruiz»), y a veces va al principio."""
    t = AJ.frase(k, rng, **kw)
    t = re.sub(r"([.!?»] +)([a-záéíóúñ])", lambda m: m.group(1) + m.group(2).upper(), t)
    return t[:1].upper() + t[1:]


def activo(p):
    """Las operaciones: con el oficio de policía, de agente y sin conexión."""
    return bool(p.cfg["policia_bandas"]) and p.es_agente()


def nivel_sobornos(p):
    n = p.cfg["policia_sobornos"]
    return n if n in NIVELES else "normal"


def nivel_represalias(p):
    n = p.cfg["policia_represalias"]
    return n if n in NIVELES_REP else "normal"


def _factor(n):
    return 0.0 if n == "nunca" else AJ("pocos_pct") / 100.0 if n in ("pocos", "pocas") else AJ("muchos_pct") / 100.0 if n in ("muchos", "muchas") else 1.0


class PoliciaBandas:
    """Mixin de Partida (por medio de foro_banda.ForoBanda)."""

    def pb(self):
        fb = self.foro_banda_estado()
        d = fb.setdefault("policia_bandas", {})
        d.setdefault("bandas", {})           # banda -> {"presion", "intel", "fuera", "jefe", "comprada"}
        d.setdefault("soborno", None)        # la oferta de ahora: {"banda", "euros", "hasta"}
        d.setdefault("corrupto", None)       # {"nombre", "banda", "estado": sospecha | pruebas | callado | sabe, "parte": día}
        d.setdefault("rango", -1)            # el rango que tenías la última medianoche
        d.setdefault("emboscada", None)      # {"banda", "cuando": minuto absoluto}
        d.setdefault("calma", 0)             # hasta qué día no hay otra represalia
        d.setdefault("hoy", -1)              # el día de la última operación
        return d

    def pb_banda(self, n):
        b = self.pb()["bandas"].setdefault(n, {})
        b.setdefault("presion", 0.0)
        b.setdefault("intel", 0.0)
        b.setdefault("fuera", 0)
        b.setdefault("comprada", 0)
        if not b.get("jefe"):
            rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-cabecilla-{n}")
            g = rng.choice(("h", "m"))
            nombres = G.nombres(g) or [tr("Paco")]
            apodos = G.lista("apodos") or [tr("el Viejo")]
            b["jefe"] = f"{rng.choice(nombres)}, {rng.choice(apodos)}"
        return b

    def pb_ahora(self):
        return self.dia * 1440 + self.reloj

    def pb_bandas(self):
        """Las bandas contra las que puede ir la unidad: las de la comarca, menos la tuya."""
        mia = getattr(self.j, "banda_nombre", "")
        return [n for n in G.nombres_bandas() if n and n != mia]

    def pb_desarticulada(self, n):
        b = self.pb()["bandas"].get(n)
        return bool(b and int(b.get("fuera", 0) or 0) >= self.dia)

    def pb_enemigas(self):
        """Las bandas a las que aprietas como policía: van a por ti (robo_vehiculos.py)."""
        if not self.es_agente() or nivel_represalias(self) == "nunca":
            return []
        return [n for n, b in self.pb()["bandas"].items() if float(b.get("presion", 0)) >= 30 and not self.pb_desarticulada(n)]

    def pb_barrios(self, n):
        """Los barrios de una banda, en todas las localidades: [(mapa, barrio)]."""
        out = []
        for m in self.mapas.values():
            for b in getattr(m, "barrios", []) or []:
                if b["id"] in self.j.territorios:
                    continue
                try:
                    if self.banda_de_barrio(b) == n:
                        out.append((m, b))
                except Exception:
                    if b.get("banda") == n:
                        out.append((m, b))
        return out

    def pb_lugar(self, n, rng=random, tipos=None):
        """Un sitio de la banda: en sus barrios si los tiene y, si no, en la ciudad."""
        from .robo_vehiculos import AJ as RB
        tipos = set(tipos or RB.lista("tipos_escondite"))
        mias = set(self.j.propiedades)
        malos = ("salida", "muelle", "embarcadero", "comisaria")
        cands = []
        for m, b in self.pb_barrios(n):
            cands += [l for l in m.lugares.values() if l.tipo in tipos and "xy" not in l.d and l.id not in mias and l.tipo not in malos and m.barrio(l.x, l.y)["id"] == b["id"]]
        if not cands:
            ciudad = next((m for m in self.mapas.values() if m.tipo == "ciudad"), self.mundo)
            cands = [l for l in ciudad.lugares.values() if l.tipo in tipos and "xy" not in l.d and l.id not in mias and l.tipo not in malos]
        if not cands:
            cands = [l for l in self.mundo.lugares.values() if "xy" not in l.d and l.tipo not in malos]
        return rng.choice(cands) if cands else None

    # ------------------------------------------------------------------ las operaciones
    def pb_motivo(self, n=None, que=None):
        """Por qué no puedes hacer una operación ahora, o vacío."""
        if not activo(self):
            return tr("Para esto hay que ser agente de policía.")
        if self.suspension_motivo():
            return self.suspension_motivo()
        if self.mision or self.trabajo:
            return tr("Primero acaba lo que tienes entre manos.")
        if self.pb()["hoy"] == self.dia:
            return tr("Hoy ya has hecho una operación. Mañana, otra.")
        if n is not None:
            b = self.pb_banda(n)
            if self.pb_desarticulada(n):
                return tr("{banda} está desarticulada hasta el día {dia}.").format(banda=n, dia=int(b["fuera"]))
            if int(b.get("comprada", 0) or 0) >= self.dia:
                return tr("Les has cogido el dinero: hasta el día {dia} no vas a por ellos.").format(dia=int(b["comprada"]) + 1)
        if que:
            r = AJ.entero("rango_" + que)
            if self.rango_policia() < r:
                from .agente import AJ as AG
                rangos = AG.lista("rangos")
                from . import genero
                return tr("Hace falta ser al menos {rango}.").format(rango=genero.resolver(rangos[min(len(rangos) - 1, r)]))
            if que == "cabecilla" and float(self.pb_banda(n)["intel"]) < AJ("cabecilla_intel"):
                return tr("Aún no sabes bastante de ellos: hace falta información {n} de 100. Infíltrate antes.").format(n=AJ.entero("cabecilla_intel"))
        return ""

    def _pb_enemigos(self, n, cuantos, jefe=None, rng=random):
        tipos, _ref = G.tipos_de_banda(n)
        base, duro = (tipos[0], tipos[-1]) if tipos else ("pandillero", "pandillero_duro")
        nombre = tr("Uno de {banda}").format(banda=n)
        out = [{"n": max(1, cuantos), "clase": base, "tipo": nombre, "arma": rng.choice(["pistola", "pistola", "subfusil"]), "salud": 75}]
        if jefe:
            out.append({"n": 1, "clase": duro, "tipo": tr("{jefe}, cabecilla de {banda}").format(jefe=jefe, banda=n), "arma": "subfusil", "salud": 140})
        return out

    def _pb_avisados(self, n, rng=random):
        """El compañero corrupto les avisa antes de la operación."""
        c = self.pb()["corrupto"]
        if c and c.get("banda") == n and c.get("estado") in ("sospecha", "callado", "sabe") and rng.random() * 100 < AJ("corrupto_aviso_pct"):
            return True
        return False

    def _pb_empezar(self, n, que, titulo, pasos, hecho):
        self.pb()["hoy"] = self.dia
        st = self.j.stats
        st["operaciones_bandas"] = st.get("operaciones_bandas", 0) + 1
        self._empezar_repetible({"id": "operacion_" + que, "titulo": titulo, "lugar": pasos[-1]["lugar"], "contador": "operaciones_bandas_" + que,
                                 "banda": n, "operacion_policial": True, "pasos": pasos, "recompensa": {}, "al_completar": hecho})
        self.sis.policia_equipo.escuadron_operacion(que)        # con rango, el escuadrón te acompaña (policia_equipo.py)
        self.sis.patrulla_operacion.al_empezar(que)             # y, si vas a pie, un coche patrulla (patrulla_operacion.py)

    def _pb_paga(self, que, n):
        paga = AJ.entero("paga_" + que)
        st = self.j.stats
        st["serv_policia"] = st.get("serv_policia", 0) + AJ.entero("servicios_operacion")      # cuenta para ascender, como un aviso
        if paga:
            self.dar_dinero(paga, tr("Paga de la operación"))
        registro.info("policia_bandas", "Operación cumplida", que=que)

    def pb_infiltrar(self, n, rng=random):
        motivo = self.pb_motivo(n, "infiltrar")
        if motivo:
            self.app.son("error")
            self.decir(motivo, True)
            return False
        l = self.pb_lugar(n, rng, ("bar", "taberna", "club", "apuestas", "comida"))
        if l is None:
            return False
        pasos = [{"tipo": "ir", "lugar": l.id, "texto": _frase("frases_infiltrar", rng, lugar=l.nombre, banda=n)}]
        if rng.random() * 100 < AJ("descubierto_pct") * self.sis.estilos.factor("descubierto") and AJ.entero("descubierto_n") > 0:
            pasos.append({"tipo": "eliminar", "lugar": l.id, "ya": True, "texto": _frase("frases_descubierto", rng, banda=n),
                          "enemigos": self._pb_enemigos(n, AJ.entero("descubierto_n"), rng=rng)})

        def hecho():
            b = self.pb_banda(n)
            b["intel"] = min(100.0, float(b["intel"]) + AJ("infiltrar_intel") * self.sis.estilos.factor("intel"))      # tu especialidad (estilos.py)
            self.decir(_frase("frases_infiltrar_ok", banda=n, intel=int(b["intel"])))
            self._pb_paga("infiltrar", n)
        self._pb_empezar(n, "infiltrar", tr("Infiltrarte en {banda}").format(banda=n), pasos, hecho)
        return True

    def pb_redada(self, n, rng=random):
        motivo = self.pb_motivo(n, "redada")
        if motivo:
            self.app.son("error")
            self.decir(motivo, True)
            return False
        l = self.pb_lugar(n, rng)
        if l is None:
            return False
        cuantos = AJ.entero("redada_n") + int(float(self.pb_banda(n)["presion"]) // 35)
        texto = _frase("frases_redada", rng, banda=n, lugar=l.nombre)
        if self._pb_avisados(n, rng):
            cuantos += AJ.entero("corrupto_aviso_n")
            texto += " " + _frase("frases_avisados", rng)
        pasos = [{"tipo": "eliminar", "lugar": l.id, "texto": texto, "enemigos": self._pb_enemigos(n, cuantos, rng=rng)}]

        def hecho():
            b = self.pb_banda(n)
            b["presion"] = min(100.0, float(b["presion"]) + AJ("redada_presion") * self.sis.estilos.factor("redada_presion"))
            self.cambiar_rep_banda(n, -AJ("redada_rep"), hablar=False)
            self._pb_debilitar(n, AJ("redada_fuerza"))
            self.decir(_frase("frases_redada_ok", banda=n, lugar=l.nombre, presion=int(b["presion"])))
            self._pb_paga("redada", n)
            self.pb_represalia("golpe", n)
        self._pb_empezar(n, "redada", tr("Redada contra {banda}").format(banda=n), pasos, hecho)
        return True

    def pb_cabecilla(self, n, rng=random):
        motivo = self.pb_motivo(n, "cabecilla")
        if motivo:
            self.app.son("error")
            self.decir(motivo, True)
            return False
        l = self.pb_lugar(n, rng)
        if l is None:
            return False
        jefe = self.pb_banda(n)["jefe"]
        cuantos = AJ.entero("cabecilla_n")
        texto = _frase("frases_cabecilla", rng, banda=n, lugar=l.nombre, jefe=jefe)
        if self._pb_avisados(n, rng):
            cuantos += AJ.entero("corrupto_aviso_n")
            texto += " " + _frase("frases_avisados", rng)
        pasos = [{"tipo": "eliminar", "lugar": l.id, "texto": texto, "enemigos": self._pb_enemigos(n, cuantos, jefe=jefe, rng=rng)}]

        def hecho():
            self.pb_desarticular(n)
            self._pb_paga("cabecilla", n)
            self.pb_represalia("cabecilla", n)
        self._pb_empezar(n, "cabecilla", tr("Detener al cabecilla de {banda}").format(banda=n), pasos, hecho)
        return True

    def pb_desarticular(self, n, rng=random):
        b = self.pb_banda(n)
        dias = rng.randint(*sorted((AJ.entero("desarticula_min"), AJ.entero("desarticula_max"))))
        b["fuera"] = self.dia + dias
        b["presion"], b["intel"] = 0.0, 0.0
        jefe = b.get("jefe", "")
        b["jefe"] = ""                                           # el día que vuelvan, con otro cabecilla
        self.cambiar_rep_banda(n, -AJ("cabecilla_rep"), hablar=False)
        r = self.j.reconquista if isinstance(self.j.reconquista, dict) else {}
        rb = (r.get("bandas") or {}).get(n)
        if isinstance(rb, dict):                                 # la reconquista: no te asalta mientras esté desarticulada
            rb.update(fuerza=0.0, moral=0.0, fuera=self.dia + dias, tregua=0)
        self.j.stats["bandas_desarticuladas"] = self.j.stats.get("bandas_desarticuladas", 0) + 1
        self.son("mision_ok", cat="interfaz")
        self.decir(_frase("frases_cabecilla_ok", banda=n, jefe=jefe, dia=self.dia + dias))
        return dias

    def _pb_debilitar(self, n, cuanto):
        r = self.j.reconquista if isinstance(self.j.reconquista, dict) else {}
        rb = (r.get("bandas") or {}).get(n)
        if isinstance(rb, dict):
            rb["fuerza"] = max(0.0, float(rb.get("fuerza", 0)) - cuanto)

    # ------------------------------------------------------------------ sobornos
    def pb_soborno_euros(self):
        return AJ.entero("soborno_base") + AJ.entero("soborno_por_rango") * self.rango_policia()

    def pb_aceptar_soborno(self, rng=random):
        d = self.pb()
        s = d["soborno"]
        if not s:
            return ""
        d["soborno"] = None
        n, euros = s["banda"], int(s["euros"])
        self.j.dinero += euros
        try:
            self.hon_negro(euros)
        except Exception:
            pass
        b = self.pb_banda(n)
        b["comprada"] = self.dia + AJ.entero("soborno_dias")
        b["presion"] = max(0.0, float(b["presion"]) - AJ("soborno_presion"))
        self.cambiar_rep_banda(n, 10, hablar=False)
        st = self.j.stats
        st["sobornos_aceptados"] = st.get("sobornos_aceptados", 0) + 1
        self.son("dinero", cat="interfaz")
        texto = _frase("frases_soborno_si", rng, banda=n, euros=euros)
        if rng.random() * 100 < AJ("soborno_pillado"):
            self.decir(texto)
            motivo = _frase("frases_soborno_pillado", rng, banda=n)
            if self.cfg["policia_rigor"] == "estricto":
                self.expulsar_policia(motivo)
            else:
                self.apercibir(motivo)
            return ""
        return texto

    def pb_denunciar_soborno(self, rng=random):
        d = self.pb()
        s = d["soborno"]
        if not s:
            return ""
        d["soborno"] = None
        n = s["banda"]
        b = self.pb_banda(n)
        b["presion"] = min(100.0, float(b["presion"]) + AJ("soborno_presion"))
        self.cambiar_rep_banda(n, -10, hablar=False)
        st = self.j.stats
        st["sobornos_denunciados"] = st.get("sobornos_denunciados", 0) + 1
        paga = AJ.entero("soborno_denuncia_paga")
        if paga:
            self.j.dinero += paga
        self.cambiar_ciudadania(2.0)
        self.son("fama", cat="interfaz")
        texto = _frase("frases_soborno_no", rng, banda=n, euros=paga)
        self.pb_represalia("denuncia", n)
        return texto

    # ------------------------------------------------------------------ el compañero corrupto
    def pb_corrupto_txt(self):
        c = self.pb()["corrupto"]
        if not c:
            return ""
        est = c.get("estado")
        cosa = {"sospecha": tr("cobra de {banda} y les avisa antes de tus operaciones"), "pruebas": tr("tienes pruebas de que cobra de {banda}"),
                "callado": tr("cobra de {banda}, y tú te llevas una parte por callar"), "sabe": tr("cobra de {banda} y sabe que le vigilas")}.get(est, "")
        return tr("{companero}: ").format(companero=c["nombre"][:1].upper() + c["nombre"][1:]) + cosa.format(banda=c.get("banda", ""))

    def pb_corrupto_denunciar(self, rng=random):
        d = self.pb()
        c = d["corrupto"]
        if not c:
            return ""
        prob = (AJ("corrupto_pruebas_ok") if c.get("estado") == "pruebas" else AJ("corrupto_denuncia_ok")) + self.sis.estilos.suma("corrupto_denuncia")
        if rng.random() * 100 < prob:
            d["corrupto"] = None
            paga = AJ.entero("corrupto_paga")
            self.j.dinero += paga
            b = self.pb_banda(c["banda"])
            b["intel"] = min(100.0, float(b["intel"]) + 20)
            self.j.stats["corruptos_denunciados"] = self.j.stats.get("corruptos_denunciados", 0) + 1
            self.son("mision_ok", cat="interfaz")
            self.cambiar_ciudadania(3.0)
            texto = _frase("frases_corrupto_cae", rng, companero=c["nombre"], banda=c["banda"], euros=paga)
            self.pb_represalia("denuncia", c["banda"])
            return texto
        c["estado"] = "sabe"
        self.son("rechazo", cat="interfaz")
        return _frase("frases_corrupto_falla", rng, companero=c["nombre"])

    def pb_corrupto_seguir(self, rng=random):
        c = self.pb()["corrupto"]
        if not c:
            return False
        if self.mision or self.trabajo:
            self.app.son("error")
            self.decir(tr("Primero acaba lo que tienes entre manos."), True)
            return False
        l = self.pb_lugar(c["banda"], rng, ("bar", "taberna", "club", "apuestas", "comida", "aparcamiento", "pesca"))
        if l is None:
            return False

        def hecho():
            cc = self.pb()["corrupto"]
            if cc:
                cc["estado"] = "pruebas"
                self.decir(_frase("frases_corrupto_pruebas", companero=cc["nombre"], banda=cc["banda"]))
        pasos = [{"tipo": "ir", "lugar": l.id, "texto": _frase("frases_corrupto_seguir", rng, companero=c["nombre"], lugar=l.nombre, banda=c["banda"])}]
        self._empezar_repetible({"id": "seguir_corrupto", "titulo": tr("Seguir a {companero}").format(companero=c["nombre"]), "lugar": l.id,
                                 "contador": "corruptos_seguidos", "pasos": pasos, "recompensa": {}, "al_completar": hecho})
        return True

    def pb_corrupto_callar(self, rng=random):
        c = self.pb()["corrupto"]
        if not c:
            return ""
        c["estado"] = "callado"
        c["parte"] = self.dia + 7
        return _frase("frases_corrupto_calla", rng, companero=c["nombre"])

    # ------------------------------------------------------------------ las represalias
    def pb_represalia(self, motivo, n, rng=random):
        """Al subir de rango o al golpear a una banda, puede devolvértela. Devuelve el tipo de represalia, o vacío."""
        nivel = nivel_represalias(self)
        d = self.pb()
        if nivel == "nunca" or not n or self.dia < int(d["calma"]) or self.pb_desarticulada(n) and motivo != "cabecilla":
            return ""
        base = {"ascenso": AJ("represalia_ascenso"), "golpe": AJ("represalia_golpe"), "cabecilla": AJ("represalia_cabecilla"),
                "denuncia": AJ("represalia_denuncia")}.get(motivo, 0.0)
        if rng.random() * 100 >= min(95.0, base * _factor(nivel)):
            return ""
        return self.pb_hacer_represalia(n, rng)

    def pb_hacer_represalia(self, n, rng=random):
        d = self.pb()
        opciones = ["emboscada"]
        try:
            from . import familia_peligro
            fp = self.fp()
            if familia_peligro.activo(self) and self.fp_objetivos() and not fp.get("amenaza") and not fp.get("secuestro"):
                opciones.append("familia")
        except Exception:
            pass
        try:
            from . import robo_vehiculos
            if robo_vehiculos.activo(self) and self.rb_candidatos():
                opciones.append("coche")
        except Exception:
            pass
        c = d["corrupto"]
        if c and c.get("estado") == "sabe":
            opciones.append("denuncia_falsa")
        que = rng.choice(opciones)
        d["calma"] = self.dia + AJ.entero("calma_dias")
        self.j.stats["represalias_policia"] = self.j.stats.get("represalias_policia", 0) + 1
        registro.info("policia_bandas", "Represalia", que=que)
        if que == "familia":
            fp = self.fp()
            fp.setdefault("rencor", {})[n] = self.dia + AJ.entero("represalia_dias")
            obj = rng.choice(self.fp_objetivos())
            self.fp_empezar({"tipo": "banda", "nombre": n, "banda": n, "rid": None, "g": "", "motivo": tr("eres policía y les has golpeado")}, obj)
            self.son("fp_aviso", cat="interfaz", vol=0.7)
            self.decir(_frase("frases_familia", rng, banda=n))
        elif que == "coche":
            r = self.rb_forzar_robo(n)
            if r is not None and r.get("sabido"):
                self.decir(_frase("frases_coche", rng, banda=n))
            elif r is None:                                      # el inmovilizador o la alarma lo han parado: queda el aviso
                self.decir(_frase("frases_represalia_aviso", rng, banda=n))
        elif que == "denuncia_falsa":
            self.son("multa", cat="interfaz")
            motivo = _frase("frases_denuncia_falsa", rng, companero=c["nombre"])
            self.decir(motivo)
            self.apercibir(tr("una denuncia falsa"))
        else:
            d["emboscada"] = {"banda": n, "cuando": self.pb_ahora() + rng.uniform(*sorted((AJ("emboscada_min"), AJ("emboscada_max"))))}
            self.son("amenaza_barrio", cat="interfaz", vol=0.6)
            self.decir(_frase("frases_represalia_aviso", rng, banda=n))
        return que

    def _pb_emboscada(self, d):
        e = d["emboscada"]
        if not e or self.pb_ahora() < float(e["cuando"]) or self.mision or self.trabajo or self.mundo.tipo != "ciudad" or getattr(self, "interior", None):
            return
        x, y = self.pos()
        ls = [l for l in self.mundo.lugares.values() if "xy" not in l.d and l.tipo not in ("salida", "muelle", "embarcadero", "comisaria")
              and l.id not in set(self.j.propiedades)]
        if not ls:
            return
        l = min(ls, key=lambda l: math.hypot(l.x - x, l.y - y))
        if math.hypot(l.x - x, l.y - y) > AJ("emboscada_metros"):
            return                                               # te esperan donde haya un portal cerca
        d["emboscada"] = None
        n = e["banda"]

        def hecho():
            self.decir(_frase("frases_emboscada_ok", banda=n))
        self.son("frenazo", xy=(l.x, l.y), ref=8, maxd=120)
        self._empezar_repetible({"id": "emboscada_policia", "titulo": tr("Emboscada de {banda}").format(banda=n), "lugar": l.id, "contador": "emboscadas_policia",
                                 "banda": n, "operacion_policial": True, "recompensa": {}, "al_completar": hecho,
                                 "pasos": [{"tipo": "eliminar", "lugar": l.id, "ya": True, "texto": _frase("frases_emboscada", banda=n),
                                            "enemigos": self._pb_enemigos(n, AJ.entero("emboscada_n"))}]})

    # ------------------------------------------------------------------ cada fotograma y cada medianoche
    def actualizar_policia_bandas(self, dt):
        if not self.policia_activa():
            return
        d = self.pb()
        if d["emboscada"]:
            self._pb_emboscada(d)

    def dia_policia_bandas(self, rng=random):
        if not self.policia_activa():
            return
        d = self.pb()
        for n, b in d["bandas"].items():
            b["presion"] = max(0.0, float(b.get("presion", 0)) - AJ("presion_baja"))
            b["intel"] = max(0.0, float(b.get("intel", 0)) - AJ("intel_baja"))
        if d["soborno"] and self.dia > int(d["soborno"].get("hasta", 0)):
            d["soborno"] = None
        if not self.es_agente():
            d["rango"] = -1
            return
        r = self.rango_policia()
        if d["rango"] >= 0 and r > d["rango"]:
            bandas = sorted(d["bandas"].items(), key=lambda kv: -float(kv[1].get("presion", 0)))
            n = bandas[0][0] if bandas and float(bandas[0][1].get("presion", 0)) > 0 else (rng.choice(self.pb_bandas()) if self.pb_bandas() else "")
            self.pb_represalia("ascenso", n, rng)
        d["rango"] = r
        f = _factor(nivel_sobornos(self))
        if f > 0 and not d["soborno"] and r >= AJ.entero("soborno_rango") and self.pb_bandas() and rng.random() * 100 < AJ("soborno_pct") * f * self.sis.estilos.factor("sobornos_policia"):
            cands = [n for n in self.pb_bandas() if not self.pb_desarticulada(n)]
            if cands:
                n = max(cands, key=lambda x: (float(self.pb_banda(x)["presion"]), rng.random()))
                euros = self.pb_soborno_euros()
                d["soborno"] = {"banda": n, "euros": euros, "hasta": self.dia + 1}
                self.son("movil", cat="interfaz", vol=0.6)
                self.decir(_frase("frases_soborno", rng, banda=n, euros=euros))
        c = d["corrupto"]
        if f > 0 and not c and r >= AJ.entero("corrupto_rango") and rng.random() * 100 < AJ("corrupto_pct") * f * self.sis.estilos.factor("corrupto_policia"):
            cands = [n for n in self.pb_bandas() if not self.pb_desarticulada(n)]
            if cands:
                d["corrupto"] = {"nombre": rng.choice(AJ.lista("companeros") or [tr("un compañero")]), "banda": rng.choice(cands), "estado": "sospecha"}
                self.son("fp_aviso", cat="interfaz", vol=0.5)
                self.decir(_frase("frases_corrupto", rng, companero=d["corrupto"]["nombre"], banda=d["corrupto"]["banda"]))
        elif c and c.get("estado") == "callado" and self.dia >= int(c.get("parte", 0)):
            c["parte"] = self.dia + 7
            euros = AJ.entero("corrupto_parte")
            if euros:
                self.j.dinero += euros
                try:
                    self.hon_negro(euros)
                except Exception:
                    pass
                self.decir(_frase("frases_corrupto_parte", rng, companero=c["nombre"], euros=euros))
            if rng.random() * 100 < AJ("corrupto_pillado"):
                motivo = tr("callar lo que sabías de {companero}").format(companero=c["nombre"])
                d["corrupto"] = None
                if self.cfg["policia_rigor"] == "estricto":
                    self.expulsar_policia(motivo)
                else:
                    self.apercibir(motivo)

    # ------------------------------------------------------------------ textos
    def pb_banda_txt(self, n):
        b = self.pb_banda(n)
        partes = [n]
        if self.pb_desarticulada(n):
            partes.append(tr("desarticulada hasta el día {dia}: sus calles están tranquilas").format(dia=int(b["fuera"])))
        else:
            partes.append(tr("presión {p} de 100, información {i} de 100").format(p=int(b["presion"]), i=int(b["intel"])))
        barrios = self.pb_barrios(n)
        if barrios:
            partes.append(tr("manda en {barrios}").format(barrios=", ".join(b.get("nombre", "") for _m, b in barrios[:4])))
        if int(b.get("comprada", 0) or 0) >= self.dia:
            partes.append(tr("te pagan para que no vayas a por ellos"))
        return ". ".join(x[:1].upper() + x[1:] for x in partes) + "."


# ====================================================================== los menús
def menu_unidad(p, padre=None):
    """En la comisaría: la unidad contra las bandas."""
    app = p.app

    def abrir(n):
        return lambda: menu_banda(p, n, mm)

    def ops():
        lista = []
        d = p.pb()
        c = d["corrupto"]
        if c:
            lista.append(Opcion(p.pb_corrupto_txt, lambda: menu_corrupto(p, mm),
                                ayuda=tr("Un compañero que cobra de una banda. Intro para decidir qué haces: denunciarle, reunir pruebas siguiéndole o callarte.")))
        for n in p.pb_bandas():
            lista.append(Opcion(lambda n=n: p.pb_banda_txt(n), abrir(n),
                                ayuda=tr("Intro para las operaciones contra esta banda: infiltrarte, una redada o detener a su cabecilla.")))
        if not lista:
            lista.append(Opcion(tr("No hay bandas contra las que ir"), ayuda=tr("Todas las bandas son tuyas o se han ido.")))
        return lista
    mm = Menu(app, lambda: tr("Unidad contra las bandas. Eres {rango}").format(rango=p.rango_policia_txt()), ops,
              intro=tr("Una operación al día. Cada una se paga y cuenta para ascender."))
    app.abrir(mm)
    return mm


def menu_banda(p, n, padre=None):
    from .agente import AJ as AG
    from . import genero
    app = p.app
    rangos = AG.lista("rangos")

    def rango(que):
        return genero.resolver(rangos[min(len(rangos) - 1, AJ.entero("rango_" + que))])

    def hacer(f):
        def g():
            f(n)
        return g

    def ops():
        lista = [Opcion(lambda: p.pb_banda_txt(n), ayuda=tr("Cuánto la aprietas, lo que sabes de ella y dónde manda. La presión y la información bajan un poco cada día."))]
        lista.append(Opcion(tr("Infiltrarte en la banda"), hacer(p.pb_infiltrar), callado=True,
                            ayuda=tr("Desde {rango}. Vas de paisano a uno de sus sitios y te ganas su confianza: sube la información que tienes de ellos. "
                                     "Más o menos {d} de cada 100 veces te descubren y hay pelea.").format(rango=rango("infiltrar"), d=AJ.entero("descubierto_pct"))))
        lista.append(Opcion(tr("Redada en uno de sus puntos"), hacer(p.pb_redada), callado=True,
                            ayuda=tr("Desde {rango}. Entras en un sitio de la banda y reduces a los que se resistan. Sube la presión sobre la banda y se debilita en su territorio. "
                                     "Puede devolvértela.").format(rango=rango("redada"))))
        lista.append(Opcion(lambda: tr("Detener a su cabecilla, {jefe}").format(jefe=p.pb_banda(n)["jefe"]), hacer(p.pb_cabecilla), callado=True,
                            ayuda=tr("Desde {rango} y con información {i} de 100. Si cae, la banda queda desarticulada unos días: sus barrios, más tranquilos, y no va a por ti "
                                     "ni a por los tuyos. La represalia es más probable.").format(rango=rango("cabecilla"), i=AJ.entero("cabecilla_intel"))))
        return lista
    mm = Menu(app, n, ops)
    app.abrir(mm)
    return mm


def menu_corrupto(p, padre=None):
    app = p.app

    def h(f):
        def g():
            t = f()
            if t:
                app.decir(t, True)
            app.cerrar(mm)
            if padre is not None and padre in app.pila:
                padre.refrescar(False)
        return g

    def ops():
        c = p.pb()["corrupto"]
        if not c:
            return [Opcion(tr("Ya no hay nada que hacer"), ayuda=tr("El asunto está cerrado."))]
        lista = [Opcion(p.pb_corrupto_txt, ayuda=tr("Lo que sabes de tu compañero."))]
        pr = AJ.entero("corrupto_pruebas_ok") if c.get("estado") == "pruebas" else AJ.entero("corrupto_denuncia_ok")
        lista.append(Opcion(tr("Denunciarle a asuntos internos"), h(p.pb_corrupto_denunciar), callado=True,
                            ayuda=tr("Más o menos {n} de cada 100 veces le detienen y te gratifican; si no, se entera de que le vigilas y puede devolvértela.").format(n=pr)))
        if c.get("estado") != "pruebas":
            lista.append(Opcion(tr("Seguirle para reunir pruebas"), lambda: (app.cerrar(mm), p.pb_corrupto_seguir()), callado=True,
                                ayuda=tr("Una misión: le sigues hasta donde se reúne con la banda. Con pruebas, la denuncia casi siempre sale bien.")))
        if c.get("estado") != "callado":
            lista.append(Opcion(tr("Callarte y cobrar tu parte"), h(p.pb_corrupto_callar), callado=True,
                                ayuda=tr("Cada semana te pasa algo de lo que cobra. Es corrupción: asuntos internos puede enterarse.")))
        return lista
    mm = Menu(app, tr("Tu compañero corrupto"), ops)
    app.abrir(mm)
    return mm


def opciones_comisaria(p, Opcion_):
    if not activo(p):
        return []
    return [Opcion_(tr("Unidad contra las bandas"), lambda: menu_unidad(p),
                    ayuda=tr("Las operaciones contra las bandas: infiltrarte, redadas y detener a sus cabecillas. Y si tienes un compañero corrupto, lo que haces con él."))]


def opciones_movil(p, Opcion_, refrescar=None):
    """Arriba del móvil: el soborno que te han ofrecido."""
    if not p.policia_activa() or not p.es_agente():
        return []
    s = p.pb()["soborno"]
    if not s:
        return []

    def decidir():
        app = p.app

        def h(f):
            def g():
                t = f()
                app.cerrar(mm)
                if t:
                    app.decir(t, True)
                if refrescar:
                    refrescar()
            return g
        mm = Menu(app, tr("{banda} te ofrece {euros} euros").format(banda=s["banda"], euros=s["euros"]), [
            Opcion(tr("Aceptarlo"), h(p.pb_aceptar_soborno), callado=True,
                   ayuda=tr("Te quedas el dinero y unos días no vas a por ellos. Más o menos {n} de cada 100 veces asuntos internos se entera.").format(n=AJ.entero("soborno_pillado"))),
            Opcion(tr("Denunciarlo a asuntos internos"), h(p.pb_denunciar_soborno), callado=True,
                   ayuda=tr("Te gratifican, sube la presión sobre la banda y te ganas fama de honrad[o|a]. A la banda no le gusta.")),
            Opcion(tr("Pensarlo"), lambda: app.cerrar(mm), ayuda=tr("La oferta sigue hasta mañana."))])
        app.abrir(mm)
    return [Opcion_(tr("Soborno de {banda}: {euros} euros").format(banda=s["banda"], euros=s["euros"]), decidir,
                    ayuda=tr("Una banda quiere que mires hacia otro lado. Intro para aceptarlo o denunciarlo. Caduca mañana."))]
