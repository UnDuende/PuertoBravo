"""La salud de cada día (1.8.6, issue 141): enfermedades comunes, el médico de cabecera, las recetas, la farmacia, el
dentista, el seguro médico, la rehabilitación y las cicatrices; y tu familia también se pone mala.

- Las enfermedades, cada una con lo suyo (en los datos, sección «enfermedades» de evolucion.json, y en el editor):
  el resfriado y la gripe, sobre todo en otoño e invierno; la intoxicación, por comer en un puesto de la calle o algo de
  tu despensa que estaba a punto de caducar; la resaca, tras pasarte con el alcohol (con el contenido para adultos); la
  quemadura del sol, tras mucho rato en la arena en verano sin crema; la alergia, en primavera, si eres alérgico; y el
  dolor de muelas. Mientras dura, se nota: tos o estornudos, menos ánimo, peor puntería o ir más despacio.
- Se cura sola con los días, o antes con lo que toca: lo que se compra en la farmacia sin receta (antigripal, sales,
  analgésico, crema, antihistamínico) o, si hace falta, lo que receta el médico de cabecera (en el hospital o en el
  consultorio). El dolor de muelas lo arregla el dentista.
- El seguro médico: una cuota cada semana, y a cambio no pagas el médico, el dentista te cuesta la mitad y en el
  hospital te curan por menos.
- Una pierna escayolada en el hospital pide muletas unos días: vas más despacio. Las sesiones de rehabilitación lo
  acortan. Y de las heridas graves a veces queda una cicatriz, que se ve.
- Tus hijos y tu pareja también enferman: un hijo con fiebre hay que llevarlo al médico; a tu pareja, cuidarla.

Opción «Enfermedades comunes» (Opciones, Vida, reputación y consecuencias): normales, suaves (menos a menudo y más
cortas) o no. Solo sin conexión. Subsistema p.sis.salud; el estado en j.salud_vida (estado_evolucion.py).
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Opcion
from .formato import euros
from . import ocio, cruces, enfermedades_cronicas
from .opciones_dep import Depende

AJ = Ajustes("salud_vida", {
    "consulta": 40, "seguro_semana": 60, "seguro_hospital_pct": 50, "seguro_dentista_pct": 50, "dentista": 180,
    "suaves_pct": 40, "sintoma_cada": 90, "muletas_dias": 6, "rehab_precio": 60, "rehab_dias": 2, "cicatriz_pct": 25,
    "playa_minutos": 120, "hijo_pct": 2, "pareja_pct": 1, "cuidar_afinidad": 4, "contagio_pct": 25, "alergico_pct": 30,
}, {
    "frases_empieza": [tr("No te encuentras bien: {sintoma}")],
    "frases_cura": [tr("Ya estás bien: se te ha pasado {nombre}.")],
    "frases_receta": [tr("El médico te mira y lo tiene claro: {nombre}. Te receta {remedio}; lo tienes en la farmacia.")],
    "frases_sano": [tr("El médico te mira de arriba abajo: estás como un roble.")],
    "frases_remedio": [tr("Te tomas {remedio}. En nada estarás mejor.")],
    "frases_dentista": [tr("El dentista te arregla la muela. Duele, pero se acabó el dolor.")],
    "frases_seguro": [tr("Te das de alta en el seguro médico: {euros} cada semana.")],
    "frases_seguro_baja": [tr("Te das de baja del seguro médico.")],
    "frases_seguro_impago": [tr("No te llegaba para la cuota: el seguro médico te da de baja.")],
    "frases_muletas": [tr("Sales con la pierna escayolada y unas muletas. Unos días irás despacio.")],
    "frases_sin_muletas": [tr("Ya puedes dejar las muletas.")],
    "frases_rehab": [tr("Una sesión de rehabilitación: la pierna responde mejor.")],
    "frases_cicatriz": [tr("Te queda una cicatriz {donde}. Se ve.")],
    "frases_hijo": [tr("{n} se ha puesto malo: tiene fiebre. Habría que llevarle al médico."), tr("{n} se ha puesto mala: tiene fiebre. Habría que llevarla al médico.")],
    "frases_hijo_cura": [tr("{n} ya está bien.")],
    "frases_pareja": [tr("{n} está en la cama con gripe. Le vendría bien que le cuidaras.")],
    "frases_cuidar": [tr("Le llevas una sopa caliente a {n} y le haces compañía. Te lo agradece de verdad.")],
    "frases_contagio": [tr("{n} se ha contagiado de lo tuyo.")],
    "cicatrices": [tr("en la ceja"), tr("en la mejilla"), tr("en la barbilla"), tr("en el brazo"), tr("en la mano")],
}, cero=("consulta", "seguro_semana", "seguro_hospital_pct", "seguro_dentista_pct", "dentista", "rehab_precio", "cicatriz_pct", "hijo_pct",
         "pareja_pct", "contagio_pct", "alergico_pct"))


_AZAR = random.Random()                                         # lo de cada rato no toca el azar del resto del juego


def _e(**kw):
    return kw


# Las enfermedades de serie. prob: por ciento cada día en la estación que toca (estaciones); dias: lo que dura sola;
# remedio: lo que la cura antes y dónde (farmacia sin receta, o receta del médico); efectos mientras dura.
ENFERMEDADES_SERIE = [
    _e(id="resfriado", nombre=tr("el resfriado"), estaciones=["otono", "invierno"], prob=3.0, dias=4, remedio=tr("un antigripal"), receta=False,
       precio=12, animo=-4, punteria=0.0, velocidad=1.0, sonido="tos", sintoma=tr("estornudos, mocos y la garganta rasposa. Un resfriado.")),
    _e(id="gripe", nombre=tr("la gripe"), estaciones=["invierno"], prob=1.5, dias=7, remedio=tr("un antiviral"), receta=True,
       precio=25, animo=-10, punteria=-0.08, velocidad=0.85, sonido="tos", sintoma=tr("fiebre, escalofríos y te duele todo. Es gripe; mejor ver al médico.")),
    _e(id="intoxicacion", nombre=tr("la intoxicación"), estaciones=[], prob=0.0, dias=2, remedio=tr("unas sales de rehidratación"), receta=False,
       precio=8, animo=-8, punteria=-0.04, velocidad=0.9, sonido="dolor", sintoma=tr("el estómago revuelto y retortijones. Algo te ha sentado mal.")),
    _e(id="resaca", nombre=tr("la resaca"), estaciones=[], prob=0.0, dias=1, remedio=tr("un analgésico"), receta=False,
       precio=6, animo=-6, punteria=-0.06, velocidad=0.95, sonido="prot_queja", sintoma=tr("la cabeza te va a estallar y la luz molesta. Resaca.")),
    _e(id="quemadura", nombre=tr("la quemadura del sol"), estaciones=[], prob=0.0, dias=3, remedio=tr("una crema para después del sol"), receta=False,
       precio=10, animo=-4, punteria=0.0, velocidad=0.95, sonido="prot_queja", sintoma=tr("la piel roja y ardiendo. Te has quemado al sol.")),
    _e(id="alergia", nombre=tr("la alergia"), estaciones=["primavera"], prob=4.0, dias=3, remedio=tr("un antihistamínico"), receta=False,
       precio=9, animo=-3, punteria=-0.03, velocidad=1.0, sonido="tos", sintoma=tr("los ojos llorosos y no paras de estornudar. La alergia de la primavera."),
       alergicos=True),
    _e(id="muelas", nombre=tr("el dolor de muelas"), estaciones=[], prob=0.4, dias=10, remedio="", receta=False, dentista=True,
       precio=0, animo=-8, punteria=-0.03, velocidad=1.0, sonido="prot_queja", sintoma=tr("una muela te late. Esto es cosa del dentista.")),
    # las del trabajo en el campo: no llegan solas, las trae una faena (riesgos_campo.py)
    _e(id="golpe_calor", nombre=tr("el golpe de calor"), estaciones=[], prob=0.0, dias=1, remedio=tr("un suero oral"), receta=False,
       precio=6, animo=-8, punteria=-0.05, velocidad=0.85, sonido="prot_queja", sintoma=tr("la cabeza te da vueltas, sudas frío y tienes náuseas: un golpe de calor por trabajar al sol.")),
    _e(id="fiebre_garrapata", nombre=tr("la fiebre de la garrapata"), estaciones=[], prob=0.0, dias=6, remedio=tr("un antibiótico"), receta=True,
       precio=15, animo=-8, punteria=-0.04, velocidad=0.9, sonido="tos", sintoma=tr("fiebre, dolor de cabeza y una mancha roja alrededor de una picadura: una garrapata del monte. Mejor ver al médico.")),
    _e(id="brucelosis", nombre=tr("la brucelosis"), estaciones=[], prob=0.0, dias=14, remedio=tr("un tratamiento antibiótico largo"), receta=True,
       precio=40, animo=-12, punteria=-0.05, velocidad=0.85, sonido="tos", sintoma=tr("fiebre que va y viene, sudores de noche y dolor en las articulaciones: una brucelosis, que se pega del ganado. Hay que ir al médico.")),
    _e(id="intoxicacion_fitosanitario", nombre=tr("la intoxicación por fitosanitarios"), estaciones=[], prob=0.0, dias=3, remedio=tr("un tratamiento para la intoxicación"), receta=True,
       precio=30, animo=-10, punteria=-0.06, velocidad=0.85, sonido="tos", sintoma=tr("te escuecen los ojos, te cuesta respirar y te duele la cabeza: te ha intoxicado el producto de la plaga. Mejor ver al médico.")),
    _e(id="tetanos", nombre=tr("el tétanos"), estaciones=[], prob=0.0, dias=12, remedio=tr("una antitoxina tetánica"), receta=True,
       precio=60, animo=-15, punteria=-0.12, velocidad=0.7, sonido="prot_queja", sintoma=tr("la mandíbula agarrotada y espasmos en los músculos: la herida se ha infectado de tétanos. Ve al médico cuanto antes.")),
]
_DATOS = {"enfermedades": [dict(e) for e in ENFERMEDADES_SERIE]}


def configurar(d):
    v = [x for x in d.get("enfermedades", []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    _DATOS["enfermedades"] = v or [dict(e) for e in ENFERMEDADES_SERIE]


def enfermedades():
    return _DATOS["enfermedades"]


def enfermedad(ident):
    return next((e for e in enfermedades() if e["id"] == ident), None)


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _estacion(p):
    try:
        e = ocio.estacion(p, p.dia)[0]
    except (AttributeError, TypeError, ValueError, KeyError, IndexError):
        return ""
    return {"otoño": "otono"}.get(str(e), str(e))


@registrar
class Salud(Subsistema):
    nombre = "salud"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._al_tiempo)
        self._t_sintoma = 0.0

    def modo(self):
        v = _cfg(self.p, "enfermedades", "normales")
        return v if v in ("normales", "suaves", "no") else "normales"

    def activo(self):
        return self.modo() != "no" and contenido.permite(self.p, "salud")

    def st(self):
        return self.j.salud_vida

    def actual(self):
        """La enfermedad que tienes ahora (su definición), o None."""
        x = self.st().enferma
        return enfermedad(x.get("id")) if x and self.activo() else None

    def alergico(self):
        st = self.st()
        if st.alergico is None:
            st.alergico = _AZAR.random() * 100 < AJ("alergico_pct")
        return st.alergico

    # ------------------------------------------------------------------ enfermar y curarse
    def enfermar(self, ident, hablar=True):
        e = enfermedad(ident)
        if e is None or not self.activo() or self.st().enferma:
            return False
        dias = int(e.get("dias", 3))
        if self.modo() == "suaves":
            dias = max(1, dias // 2)
        self.st().enferma = {"id": e["id"], "hasta": self.p.dia + dias, "desde": self.p.dia}
        self.j.stats["enfermedades"] = self.j.stats.get("enfermedades", 0) + 1
        if hablar:
            self.p.son(e.get("sonido") or "tos", cat="interfaz", vol=0.6)
            self.p.decir(AJ.frase("frases_empieza", sintoma=e.get("sintoma", "")))
        return True

    def curar(self, hablar=True):
        e = self.actual()
        self.st().enferma = {}
        if e is not None and hablar:
            self.p.decir(AJ.frase("frases_cura", nombre=e["nombre"]))

    def _al_dia(self, dia, azar=_AZAR):
        p, st = self.p, self.st()
        if not self.activo():
            return
        if st.enferma and int(st.enferma.get("hasta", 0)) <= dia:
            self.curar()
        if st.muletas and int(st.muletas) <= dia:
            st.muletas = 0
            p.decir(AJ.frase("frases_sin_muletas"))
        if st.seguro:
            st.seguro_dias = int(st.seguro_dias) + 1
            if st.seguro_dias >= 7:
                st.seguro_dias = 0
                if not self._cobrar(AJ.entero("seguro_semana")):
                    st.seguro = False
                    p.decir(AJ.frase("frases_seguro_impago"))
        self.al_despertar()                                     # la resaca de anoche
        e = self.actual()
        if e is not None:
            p.cambiar_animo(e.get("animo", 0))
            self._contagiar(e, azar)
        else:
            self._quizas_enfermar(azar)
        self._familia(azar)

    def _quizas_enfermar(self, azar):
        est = _estacion(self.p)
        f = AJ("suaves_pct") / 100.0 if self.modo() == "suaves" else 1.0
        for e in enfermedades():
            prob = float(e.get("prob", 0) or 0) * f * cruces.factor_enfermar(self.p)      # el aire y la salud (cruces.py)
            if prob <= 0 or (e.get("estaciones") and est not in e["estaciones"]):
                continue
            if e.get("alergicos") and not self.alergico():
                continue
            if azar.random() * 100 < prob:
                self.enfermar(e["id"])
                return

    def _al_tiempo(self, minutos, dt=0.0):
        """Los síntomas se oyen de vez en cuando, y el sol de la playa en verano quema si pasas mucho rato."""
        if not self.activo():
            return
        p, st = self.p, self.st()
        if minutos and _estacion(p) == "verano" and 11 * 60 <= p.reloj % 1440 < 17 * 60 and p.j.veh is None and not st.enferma:
            try:
                arena = p.mundo.superficie(*p.pos()) == "arena"
            except (AttributeError, TypeError, ValueError):
                arena = False
            if arena and int(st.crema) < p.dia:
                st.sol = float(st.sol) + minutos
                if st.sol >= AJ("playa_minutos"):
                    st.sol = 0.0
                    self.enfermar("quemadura")
            elif not arena:
                st.sol = max(0.0, float(st.sol) - minutos / 2.0)
        if not dt:
            return
        e = self.actual()
        if e is None:
            return
        self._t_sintoma -= dt
        if self._t_sintoma <= 0:
            self._t_sintoma = _AZAR.uniform(0.7, 1.3) * AJ("sintoma_cada")
            p.son(e.get("sonido") or "tos", cat="interfaz", vol=0.4)

    # ------------------------------------------------------------------ lo que se nota
    def factor_velocidad(self):
        if not self.activo():
            return 1.0
        f = 0.7 if int(self.st().muletas or 0) > self.p.dia else 1.0
        e = self.actual()
        return f * (float(e.get("velocidad", 1.0)) if e else 1.0) * self.p.sis.farmacia_clinica.factor_velocidad()      # el sueño de un remedio

    def mod_punteria(self):
        e = self.actual()
        return float(e.get("punteria", 0.0)) if e else 0.0

    def estado_txt(self):
        """Para la ficha de salud: lo que tienes ahora."""
        partes = []
        e = self.actual()
        if e is not None:
            partes.append(tr("Tienes {n}; se te pasará en {d} días.").format(n=e["nombre"], d=max(1, int(self.st().enferma["hasta"]) - self.p.dia)))
        if int(self.st().muletas or 0) > self.p.dia:
            partes.append(tr("Vas con muletas."))
        if self.st().cicatrices:
            partes.append(tr("Cicatrices: {l}.").format(l=", ".join(self.st().cicatrices)))
        if self.st().seguro:
            partes.append(tr("Tienes seguro médico."))
        return " ".join(partes)

    def aspecto_txt(self):
        """Lo que se ve de ti: las cicatrices (vida_protagonista.vp_aspecto_corto)."""
        c = self.st().cicatrices
        return tr("con una cicatriz {donde}").format(donde=c[-1]) if c and self.activo() else ""

    # ------------------------------------------------------------------ lo que la provoca
    def al_comer(self, c, lugar=None, justo=False, azar=_AZAR):
        """Comer en un puesto de la calle, o algo de tu despensa a punto de caducar, puede sentar mal."""
        if not self.activo():
            return
        riesgo = 6.0 if justo else 2.5 if lugar is not None and getattr(lugar, "tipo", "") in ("quiosco", "comida") and lugar.get("puesto") else 0.0
        if riesgo and azar.random() * 100 < riesgo * (AJ("suaves_pct") / 100.0 if self.modo() == "suaves" else 1.0):
            self.enfermar("intoxicacion")

    def al_beber(self):
        """Cada copa del contenido para adultos: a partir de la cuarta en un día, mañana hay resaca."""
        st = self.st()
        if st.copas_dia != self.p.dia:
            st.copas_dia, st.copas = self.p.dia, 0
        st.copas = int(st.copas) + 1
        if st.copas >= 4:
            st.resaca = True
        if st.copas == 4:
            enfermedades_cronicas.al_exceso(self.p)              # las noches de excesos pesan en lo crónico

    def al_escayolar(self):
        """En el hospital te escayolan una pierna: muletas unos días."""
        if not self.activo():
            return ""
        self.st().muletas = self.p.dia + AJ.entero("muletas_dias")
        return AJ.frase("frases_muletas")

    def al_caer(self, azar=_AZAR):
        """Despiertas en urgencias: de una herida grave a veces queda una cicatriz."""
        enfermedades_cronicas.al_herida(self.p)                 # las heridas graves pesan en lo crónico
        if not self.activo() or azar.random() * 100 >= AJ("cicatriz_pct"):
            return ""
        sitios = [x for x in AJ.lista("cicatrices") if x not in self.st().cicatrices]
        if not sitios:
            return ""
        donde = azar.choice(sitios)
        self.st().cicatrices.append(donde)
        return AJ.frase("frases_cicatriz", donde=donde)

    # ------------------------------------------------------------------ el médico, la farmacia y el seguro
    def _cobrar(self, n):
        j = self.j
        if j.dinero + j.banco < n:
            return False
        quita = min(j.dinero, n)
        j.dinero -= quita
        j.banco -= n - quita
        return True

    def factor_hospital(self):
        return 1.0 - AJ("seguro_hospital_pct") / 100.0 if self.st().seguro and self.activo() else 1.0

    def precio_consulta(self):
        return 0 if self.st().seguro else AJ.entero("consulta")

    def precio_dentista(self):
        return int(AJ.entero("dentista") * (1.0 - AJ("seguro_dentista_pct") / 100.0)) if self.st().seguro else AJ.entero("dentista")

    def consulta(self):
        p, st = self.p, self.st()
        if not p.pagar(self.precio_consulta()):
            return ""
        p.pasar_horas(1)
        e = self.actual()
        cronica = self._cronica()                                # lo crónico lo mira igual que el chequeo (enfermedades_cronicas.py)
        if e is None:
            return cronica or AJ.frase("frases_sano")
        if e.get("dentista"):
            return " ".join(x for x in (tr("El médico te mira la boca: eso es una muela. Te manda al dentista."), cronica) if x)
        st.receta = e["id"]
        return " ".join(x for x in (AJ.frase("frases_receta", nombre=e["nombre"], remedio=e.get("remedio", "")), cronica) if x)

    def _cronica(self):
        if self.p.en_servidor or not self.p.sis.vida_mas.si("cronicas"):
            return ""
        return enfermedades_cronicas.consulta(self.p)

    def dentista(self):
        p = self.p
        e = self.actual()
        if e is None or not e.get("dentista"):
            return tr("El dentista te hace una limpieza y te dice que tienes la boca bien.") if p.pagar(self.precio_dentista() // 3) else ""
        if not p.pagar(self.precio_dentista()):
            return ""
        p.pasar_horas(1)
        p.son("curar", cat="interfaz")
        self.curar(hablar=False)
        return AJ.frase("frases_dentista")

    def remedio(self, e):
        def f():
            p, st = self.p, self.st()
            if e.get("receta") and st.receta != e["id"]:
                p.app.son("error")
                return p.app.decir(tr("Para {r} hace falta receta. La da el médico de cabecera.").format(r=e.get("remedio", "")), True)
            if not p.pagar(int(e.get("precio", 0))):
                return
            p.son("tomar_pastillas", cat="interfaz")
            if e["id"] == "quemadura" and self.actual() is None:
                st.crema = p.dia                                 # la crema protege hoy del sol
                return p.app.decir(tr("Te das crema. Hoy el sol no te quemará."), True)
            extra = ""
            if self.actual() is not None and self.actual()["id"] == e["id"]:
                st.enferma["hasta"] = min(int(st.enferma["hasta"]), p.dia + 1)      # se te pasa mañana
                st.receta = ""
                extra = p.sis.farmacia_clinica.al_tomar(e)            # el sueño y las mezclas (farmacia_clinica.py)
            p.app.decir(" ".join(x for x in (AJ.frase("frases_remedio", remedio=e.get("remedio", "")), extra) if x), True)
        return f

    def opciones_farmacia(self):
        if not self.activo():
            return []
        ops = []
        for e in enfermedades():
            if not e.get("remedio"):
                continue
            texto = tr("{r}: {p}{rec}").format(r=str(e["remedio"]).capitalize(), p=euros(int(e.get("precio", 0))), rec=tr(", con receta") if e.get("receta") else "")
            ops.append(Opcion(texto, self.remedio(e), ayuda=tr("Para {n}: se te pasa antes.").format(n=e["nombre"]) + (tr(" La quemadura del sol, además, se previene con crema.") if e["id"] == "quemadura" else "")))
        return ops

    def opciones_hospital(self):
        if not self.activo():
            return []
        p, st = self.p, self.st()

        def seguro():
            if st.seguro:
                st.seguro = False
                return p.app.decir(AJ.frase("frases_seguro_baja"), True)
            if not p.pagar(AJ.entero("seguro_semana")):
                return
            st.seguro, st.seguro_dias = True, 0
            p.app.decir(AJ.frase("frases_seguro", euros=euros(AJ.entero("seguro_semana"))), True)

        def rehab():
            if int(st.muletas or 0) <= p.dia:
                return p.app.decir(tr("No te hace falta rehabilitación."), True)
            if not p.pagar(AJ.entero("rehab_precio")):
                return
            p.pasar_horas(1)
            st.muletas = max(p.dia, int(st.muletas) - AJ.entero("rehab_dias"))
            p.app.decir(AJ.frase("frases_rehab"), True)
        ops = [Opcion(lambda: tr("El médico de cabecera: {e}").format(e=euros(self.precio_consulta()) if self.precio_consulta() else tr("gratis con tu seguro")),
                      lambda: p.app.decir(self.consulta(), True), ayuda=tr("Te mira y, si hace falta, te receta lo que necesitas, que se compra en la farmacia.")),
               Opcion(lambda: tr("El dentista: {e}").format(e=euros(self.precio_dentista())), lambda: p.app.decir(self.dentista(), True),
                      ayuda=tr("Arregla el dolor de muelas. Si no te duele nada, te hace una limpieza por menos.")),
               Opcion(lambda: tr("Seguro médico: sí, {e} a la semana").format(e=euros(AJ.entero("seguro_semana"))) if st.seguro
                      else tr("Seguro médico: no. Darte de alta cuesta {e} a la semana").format(e=euros(AJ.entero("seguro_semana"))), seguro, callado=True,
                      ayuda=tr("Con seguro, el médico de cabecera es gratis, el dentista cuesta la mitad y aquí te curan por menos. Intro para darte de alta o de baja."))]
        if int(st.muletas or 0) > p.dia:
            ops.append(Opcion(tr("Rehabilitación: {e}").format(e=euros(AJ.entero("rehab_precio"))), rehab, ayuda=tr("Una sesión: dejas antes las muletas.")))
        return ops

    # ------------------------------------------------------------------ tu familia
    def _familia(self, azar):
        p, st = self.p, self.st()
        fam = p.j.familia if isinstance(getattr(p.j, "familia", None), dict) else {}
        hijos = [h for h in (fam.get("hijos") or []) if isinstance(h, dict)]
        for h in hijos:
            if int(h.get("enfermo", 0) or 0) and int(h["enfermo"]) <= p.dia:
                h.pop("enfermo", None)
                p.decir(AJ.frase("frases_hijo_cura", n=h.get("nombre", "")))
        if _estacion(p) in ("otono", "invierno") and hijos and azar.random() * 100 < AJ("hijo_pct"):
            h = azar.choice(hijos)
            if not h.get("enfermo"):
                h["enfermo"] = p.dia + 4
                lista = AJ.lista("frases_hijo")
                p.decir((lista[1] if h.get("genero") == "m" and len(lista) > 1 else lista[0]).format(n=h.get("nombre", "")) if lista else "")
        if p.j.pareja and not st.pareja_mala and _estacion(p) == "invierno" and azar.random() * 100 < AJ("pareja_pct"):
            st.pareja_mala = p.dia + 3
            p.decir(AJ.frase("frases_pareja", n=p.nombre_social(p.j.pareja, tr("tu pareja"))))
        if st.pareja_mala and int(st.pareja_mala) <= p.dia:
            st.pareja_mala = 0

    def al_medico_hijo(self, h):
        """familia.py, al llevarle al médico: se cura antes."""
        if h.get("enfermo"):
            h["enfermo"] = self.p.dia + 1

    def opciones_pareja(self, pid):
        """En la ficha de tu pareja, mientras está mala: cuidarla."""
        p, st = self.p, self.st()
        if not st.pareja_mala or pid != p.j.pareja or int(st.cuidada) == p.dia:
            return []
        n = p.nombre_social(pid, tr("tu pareja"))

        def cuidar():
            st.cuidada = p.dia
            p.sumar_afinidad(pid, AJ.entero("cuidar_afinidad"))
            p.pasar_horas(1)
            p.app.decir(AJ.frase("frases_cuidar", n=n), True)
        return [Opcion(tr("Cuidar de {n}, que está mala").format(n=n), cuidar, ayuda=tr("Le haces compañía un rato. Os acerca."))]

    def _contagiar(self, e, azar):
        p = self.p
        if e["id"] not in ("resfriado", "gripe") or not p.j.pareja or self.st().pareja_mala or azar.random() * 100 >= AJ("contagio_pct"):
            return
        self.st().pareja_mala = p.dia + 3
        p.decir(AJ.frase("frases_contagio", n=p.nombre_social(p.j.pareja, tr("tu pareja"))))

    def al_despertar(self):
        """La mañana después de pasarte con el alcohol: resaca."""
        st = self.st()
        if st.resaca:
            st.resaca = False
            self.enfermar("resaca")


def opciones(lista_p, si_no):
    """Las enfermedades comunes y, encima de ellas, el botiquín y las medicinas (farmacia_clinica.py)."""
    return [lista_p("enfermedades", tr("Enfermedades comunes"), {"normales": tr("normales"), "suaves": tr("suaves"), "no": tr("no")},
                    tr("Con normales, que es lo de serie, a veces te pones malo: un resfriado o la gripe en invierno, una intoxicación por algo que te sentó mal, "
                       "resaca, una quemadura del sol, alergia en primavera o dolor de muelas, y lo que traen las faenas del campo, como un golpe de calor o la brucelosis. Se nota mientras dura y se cura sola, o antes con la farmacia, el "
                       "médico de cabecera o el dentista; con seguro médico, más barato. Tu familia también enferma. Con suaves, menos a menudo y más cortas. Con no, nada de esto.")),
            si_no("farmacia_clinica", tr("El botiquín y las medicinas"),
                  tr("Con sí, que es lo de serie, en la farmacia también compras para el botiquín de casa (lo que pide receta, solo con la del médico) y lo "
                     "tomas desde el inventario del móvil cuando estás malo. Cada caja caduca; se toma una dosis al día y solo si tienes lo que cura; algunos "
                     "remedios dan sueño ese día, y dos medicinas con lo mismo no se juntan. Son reglas del juego, no consejos médicos. Con no, el remedio se "
                     "compra y se toma en la farmacia, como siempre. Solo sin conexión, como las enfermedades."),
                  depende=Depende("enfermedades", cuando=lambda c: c["enfermedades"] != "no"))]
