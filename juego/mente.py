"""La mente del protagonista (1.8.3): voces interiores y pensamientos, el estrés y cómo lo llevas, y tu diario personal.

- Voces interiores (Opciones, Vida, reputación y consecuencias, «Voces interiores»: no, momentos clave o siempre). Cada
  voz (la de la calle, la del miedo, la del corazón...) va ligada a una habilidad o a un rasgo (la fama, el prestigio,
  la familia, el estrés) y se anuncia con su sonido de entrada suave y su nombre antes de la frase. Al hablar con
  alguien de la calle, a veces esa persona esconde algo (miente, lleva algo en el bolsillo, está triste, en un apuro o
  nerviosa): la voz que lo nota lo susurra y, si es lo bastante fuerte, aparece en la conversación una respuesta más con
  efecto de verdad. También habla en momentos clave: la policía, un tiroteo, una cita, los hijos, una crisis.
- Pensamientos: ideas que surgen de lo vivido; en el móvil, «Pensamientos», eliges hacer tuya una (huecos limitados).
  Tarda unos días en madurar y deja una ventaja y un lastre para siempre; quitarla cuesta ánimo y estrés.
- El estrés (opción «Estrés»: no, suave o fuerte): sube con lo duro (tiros, persecuciones, detenciones, la cárcel, una
  ruptura, un funeral, las facturas...) y baja con el descanso, la familia y los desahogos (una copa, el gimnasio, la
  iglesia, una cita...). Se oye en un latido y una respiración sutiles y en frases. Al pasar de cierto punto llega una
  crisis y eliges cómo afrontarla; lo que eliges a menudo se queda como hábito con ventaja y lastre. Una crisis puede
  dejar manos que tiemblan, insomnio o, a veces, sangre fría. Con mucho estrés, el ánimo de cada día baja algo.
- El diario (opción «Diario personal»): cada medianoche se escribe solo una entrada con frases que cambian según el
  estrés, la fama, la pareja, los hijos y lo que pasó ese día. Se lee en el móvil, por días.

Igual para protagonistas hombres y mujeres. En un servidor en línea no hay voces, estrés ni diario. Todo el contenido
está en data/datos/mente_vida.json (secciones mente, voces_interiores, pensamientos, estres, afrontar_estres y diario).
"""
from . import contenido
from .i18n import tr
import random
import time

from .ajustes import Ajustes, quien_es

AJ = Ajustes("mente", {
    "secreto_prob": 45, "voz_prob_siempre": 70, "momento_cada": 240, "huecos": 3, "quitar_animo": 10, "quitar_estres": 12,
    "pelea_propia_seg": 20,      # issue 96: los segundos tras tu último ataque en que un tiroteo es «tuyo»; si no, solo huyes
}, {
    "frases_surge": [tr("Una idea te ronda la cabeza: «{nombre}». Si quieres hacerla tuya, en el móvil, en Pensamientos.")],
    "frases_empieza": [tr("Le das vueltas a «{nombre}». En unos {dias} días será tuya.")],
    "frases_madura": [tr("La idea de «{nombre}» ya es tuya. {ventaja} Pero {lastre}")],
    "frases_quitar": [tr("Te cuesta, pero dejas atrás «{nombre}». Te quedas con un vacío raro.")],
}, cero=("secreto_prob", "quitar_animo", "quitar_estres"))

AJE = Ajustes("estres", {
    "crisis": 85, "aviso": 60, "baja_hora": 1.2, "suave": 0.6, "fuerte": 1.4, "cada_seg": 20, "crisis_dias": 1, "habito_veces": 3,
    "tras_crisis": 45, "temblor_prob": 35, "temblor_dias": 2, "temblor_punteria": 0.08, "insomnio_prob": 25, "insomnio_dias": 2,
    "insomnio_sueno": 20, "sangre_fria_prob": 15, "sangre_fria_dias": 3, "sangre_fria_punteria": 0.05, "latido_cada": 9,
    "animo_dia_alto": 3, "terapia_precio": 80, "terapia_alivio": 40, "terapia_horas": 1, "dejar_habito_estres": 15,
}, {
    "sucesos": ["disparo_=2", "explosion=4", "estrella_sube=3", "esposas=10", "hospital_despertar=15", "ruptura=12", "tomar_copa=-6", "cita=-8"],
    "lugares_terapia": ["clinica"],
    "frases_aviso": [tr("Te notas el pulso en las sienes. Llevas demasiado encima.")],
    "frases_calma": [tr("Respiras hondo. Por fin, algo de calma.")],
    "frases_crisis": [tr("No puedes más: las manos te tiemblan y el pecho te aprieta. ¿Cómo lo afrontas?")],
    "frases_temblor": [tr("Las manos no te dejan de temblar. Unos días vas a apuntar peor.")],
    "frases_insomnio": [tr("Esta noche no vas a pegar ojo, y la siguiente tampoco.")],
    "frases_sangre_fria": [tr("Algo se rompe y algo se templa: de pronto todo está muy claro. Sangre fría.")],
    "frases_habito": [tr("Lo de {nombre} ya es costumbre. {ventaja} Pero {lastre} Si quieres dejarlo, en el móvil, en Dejar un hábito.")],
    "frases_dejar_habito": [tr("Te propones dejar lo de {nombre}. Los primeros días cuestan: te notas más tens[o|a], pero ya no es costumbre.")],
    "frases_terapia": [tr("Una hora hablando con la terapeuta. Sales más liger[o|a], como si hubieras dejado una maleta en la consulta.")],
}, cero=("temblor_prob", "insomnio_prob", "sangre_fria_prob", "temblor_punteria", "sangre_fria_punteria", "insomnio_sueno",
         "animo_dia_alto", "terapia_precio", "crisis_dias", "baja_hora", "cada_seg", "dejar_habito_estres"))

AJD = Ajustes("diario", {"max_entradas": 120}, {
    "frases_calma": [tr("Hoy ha sido un día tranquilo. Hacía falta.")],
    "frases_tension": [tr("Llevo el cuerpo tenso desde que me he levantado.")],
    "frases_rota": [tr("No puedo más. Escribo esto con las manos temblando.")],
    "frases_fama_alta": [tr("En el barrio ya me miran distinto. No sé si me gusta.")],
    "frases_fama_baja": [tr("Nadie sabe quién soy. A veces es mejor así.")],
    "frases_pareja": [tr("Pienso en {pareja} más de lo que debería.")],
    "frases_sin_pareja": [tr("La casa está demasiado callada por las noches.")],
    "frases_hijos": [tr("Hoy he vuelto a pensar en {hijo}. No sé si sabe todo lo que lo quiero.")],
    "frases_tiros": [tr("Hoy han caído {n} delante de mí. Intento no pensar en sus caras.")],
    "frases_detenido": [tr("Una noche más en el calabozo. El olor a lejía no se va.")],
    "frases_dinero": [tr("Hoy he ganado {euros} euros. No sé bien a qué precio.")],
    "frases_misiones": [tr("He hecho lo que tocaba. Una cosa menos.")],
    "frases_crisis": [tr("Hoy se me ha venido todo encima. He tenido que parar.")],
    "frases_cita": [tr("Hoy he quedado con {quien}. Me he reído de verdad.")],
    "frases_duelo": [tr("Echo de menos a {difunto}. Todo me recuerda a {difunto}.")],
    "frases_relevo": [tr("Hoy empiezo a escribir yo. {difunto} ya no está, y me toca seguir.")],
})

# ---------------------------------------------------------------------- los catálogos, de los datos
FUENTES = ("reputacion", "ciudadania", "animo", "estres", "calma", "familia", "conduccion", "punteria", "resistencia", "pesca")
SECRETOS = ("miente", "arma", "triste", "apuro", "nervios")
MOMENTOS = ("policia", "pelea", "huida", "cita", "hijos", "crisis")
MEDIDAS = ("reputacion", "ciudadania", "hijos", "enemigos", "detenciones", "crisis", "dias", "citas", "muertes", "misiones")
EFECTOS = ("punteria", "trato", "estres", "animo_dia", "gasto_semana")

VOCES_SERIE = [
    {"id": "calle", "nombre": tr("La voz de la calle"), "sonido": "voz_calle", "fuente": "reputacion", "umbral": 4, "secreto": "miente",
     "respuesta": tr("Decirle a la cara que sabes que miente"), "confianza": 6, "rumor": True,
     "resultado": [tr("{n} baja la mirada y acaba contándote la verdad.")], "frases_charla": [tr("Le tiembla la voz: miente.")],
     "frases_policia": [tr("Te han visto. Calles estrechas, nada de avenidas.")]},
    {"id": "corazon", "nombre": tr("La voz del corazón"), "sonido": "voz_corazon", "fuente": "familia", "umbral": 4, "secreto": "triste",
     "respuesta": tr("Preguntarle qué le pasa de verdad"), "confianza": 20, "animo": 3, "estres": -4,
     "resultado": [tr("{n} te lo cuenta, y al final hasta sonríe.")], "frases_charla": [tr("Sonríe por fuera, pero está triste.")],
     "frases_crisis": [tr("Piensa en quien te espera en casa.")], "frases_hijos": [tr("Esto es lo que importa.")]},
]
PENSAMIENTOS_SERIE = [
    {"id": "ciudad_mia", "nombre": tr("La ciudad es mía"), "desc": tr("Empiezas a creerte que estas calles te pertenecen."), "origen": "reputacion",
     "umbral": 40, "dias": 3, "ventaja": tr("La voz del miedo te ayuda más a intimidar."), "lastre": tr("la gente honrada te coge menos confianza."),
     "voz": "miedo", "voz_nivel": 2, "trato": -3},
    {"id": "manos_manchadas", "nombre": tr("Las manos manchadas"), "desc": tr("Ya has perdido la cuenta de cuántos han caído delante de ti."),
     "origen": "enemigos", "umbral": 25, "dias": 3, "ventaja": tr("Apuntas mejor."), "lastre": tr("cada día te levantas con el ánimo algo más bajo."),
     "punteria": 0.04, "animo_dia": -1},
]
AFRONTAR_SERIE = [
    {"id": "copa", "nombre": tr("Una copa, o dos"), "desc": tr("Te tomas algo en el primer bar que encuentras."), "alivio": 35, "precio": 6, "horas": 1,
     "sonido": "tomar_copa", "habito": tr("Beber para olvidar"), "ventaja": tr("El estrés te pesa menos."), "lastre": tr("el pulso ya no es el que era."),
     "estres": 0.85, "punteria": -0.03},
    {"id": "terapia", "nombre": tr("Pedir hora en terapia"), "desc": tr("Te marca la consulta en el GPS: allí te atienden."), "alivio": 10, "terapia": True,
     "habito": tr("Hablarlo todo"), "ventaja": tr("El estrés te pesa mucho menos."), "lastre": tr("cuesta dinero cada semana."), "estres": 0.75, "gasto_semana": 40},
]
VOCES, PENSAMIENTOS, AFRONTAR = [], [], []


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def configurar(datos):
    """Las voces, los pensamientos y las formas de afrontar el estrés de los datos (o los de serie)."""
    def leer(clave, serie, ok):
        v = datos.get(clave)
        lista = [dict(x) for x in v if isinstance(x, dict) and x.get("id") and x.get("nombre") and ok(x)] if isinstance(v, list) else []
        return lista or [dict(x) for x in serie]
    VOCES[:] = leer("voces_interiores", VOCES_SERIE, lambda x: x.get("fuente") in FUENTES)
    PENSAMIENTOS[:] = leer("pensamientos", PENSAMIENTOS_SERIE, lambda x: x.get("origen") in MEDIDAS)
    AFRONTAR[:] = leer("afrontar_estres", AFRONTAR_SERIE, lambda x: True)


configurar({})


def voz(ident):
    return next((v for v in VOCES if v["id"] == ident), None)


def pensamiento(ident):
    return next((x for x in PENSAMIENTOS if x["id"] == ident), None)


def afrontar(ident):
    return next((x for x in AFRONTAR if x["id"] == ident), None)


def voces_activas(p):
    return p.cfg["voces_interiores"] != "no" and contenido.permite(p, "mente")


def estres_activo(p):
    return p.cfg["estres"] != "no" and contenido.permite(p, "mente")


def diario_activo(p):
    return bool(p.cfg["diario_personal"]) and contenido.permite(p, "mente")


def _persona(f):
    return {"nombre": f.get("nombre", ""), "genero": f.get("genero", "h")}


def huecos(texto, quien=None, **kw):
    """Las marcas de una frase: {n}, {o}, {el} de la otra persona (si la hay) y [o|a] del protagonista."""
    from .familia import huecos as _h
    if quien is not None:
        return _h(texto, quien, **kw)
    for k, v in kw.items():
        texto = texto.replace("{" + k + "}", str(v))
    return quien_es(texto)


def _sucesos():
    """{prefijo de sonido: estrés que suma (negativo, que resta)} de la lista «sonido=cantidad» de los datos."""
    r = {}
    for linea in AJE.lista("sucesos"):
        k, _, n = str(linea).partition("=")
        if k.strip():
            r[k.strip()] = _num(n, 0)
    return r


class Mente:
    """Mixin de Partida."""

    # ------------------------------------------------------------------ el estado
    def mv(self):
        d = self.j.mente if isinstance(getattr(self.j, "mente", None), dict) else {}
        self.j.mente = d
        d.setdefault("estres", 0.0)
        for k in ("pens", "habitos", "afronta", "secuelas", "gustos", "ropa", "snap"):
            if not isinstance(d.get(k), dict):
                d[k] = {}
        for k in ("ofrecidos", "diario", "cotilleos", "hoy_citas"):
            if not isinstance(d.get(k), list):
                d[k] = []
        d.setdefault("crisis_n", 0)
        d.setdefault("crisis_dia", -99)
        return d

    # ------------------------------------------------------------------ los efectos de pensamientos, hábitos y secuelas
    def _mv_fuentes_efecto(self):
        d = self.mv()
        for ident, e in d["pens"].items():
            x = pensamiento(ident)
            if x is not None and e.get("ok"):
                yield x
        for ident in d["habitos"]:
            x = afrontar(ident)
            if x is not None:
                yield x

    def mv_efecto(self, clave):
        """La suma (o el producto, para el estrés) de un efecto de tus pensamientos y tus hábitos."""
        if clave == "estres":
            n = 1.0
            for x in self._mv_fuentes_efecto():
                n *= _num(x.get("estres"), 1.0) or 1.0
            return n
        return sum(_num(x.get(clave), 0) for x in self._mv_fuentes_efecto())

    def mv_secuela(self, ident):
        return int(self.mv()["secuelas"].get(ident, -1)) >= self.dia

    def mv_mod_punteria(self):
        """Lo que suman o restan a la puntería tus pensamientos, tus hábitos y las secuelas de una crisis."""
        if self.en_servidor:
            return 0.0
        m = 0.0
        if voces_activas(self):
            m += sum(_num(x.get("punteria"), 0) for x in self._mv_fuentes_efecto() if x in PENSAMIENTOS)
        if estres_activo(self):
            m += sum(_num(x.get("punteria"), 0) for x in self._mv_fuentes_efecto() if x in AFRONTAR)
            if self.mv_secuela("temblor"):
                m -= AJE("temblor_punteria")
            if self.mv_secuela("sangre_fria"):
                m += AJE("sangre_fria_punteria")
        return m

    def mv_trato(self, n):
        """Lo que cambia la confianza que te coge la gente al hablar: pensamientos, hábitos, la ropa y el perfume."""
        if n <= 0 or self.en_servidor:
            return n
        extra = 0.0
        if voces_activas(self):
            extra += sum(_num(x.get("trato"), 0) for x in self._mv_fuentes_efecto() if x in PENSAMIENTOS)
        if estres_activo(self):
            extra += sum(_num(x.get("trato"), 0) for x in self._mv_fuentes_efecto() if x in AFRONTAR)
        extra += self.vs_trato_ropa(n) if hasattr(self, "vs_trato_ropa") else 0
        return max(0, int(round(n + extra)))

    # ------------------------------------------------------------------ las voces
    def mv_nivel(self, v):
        """Lo fuerte que es una voz, de 0 a 10: su habilidad o su rasgo, y lo que le sumen tus pensamientos."""
        j = self.j
        f = v.get("fuente")
        if f in ("conduccion", "punteria", "resistencia", "pesca"):
            n = self.nivel(f)
        elif f == "reputacion":
            n = j.reputacion / 10.0
        elif f == "ciudadania":
            n = j.ciudadania / 10.0
        elif f == "animo":
            n = j.animo / 10.0
        elif f == "estres":
            n = self.mv()["estres"] / 10.0
        elif f == "calma":
            n = 10 - self.mv()["estres"] / 10.0
        else:                                                    # la familia: los hijos y la pareja
            hijos = len(self.fam_hijos()) if hasattr(self, "fam_hijos") else 0
            n = 3 * hijos + (4 if j.pareja else 0) + 1
        for x in self._mv_fuentes_efecto():
            if x.get("voz") == v["id"]:
                n += _num(x.get("voz_nivel"), 0)
        return max(0.0, min(10.0, n))

    def mv_susurro(self, v, frase, quien=None, interrumpir=False):
        """Una voz interior: su sonido de entrada suave, y su nombre con la frase."""
        self.son(v.get("sonido") if v.get("sonido") in self.mez.sonidos else "voz_calle", cat="interfaz", vol=0.45)
        texto = tr("{voz}, por dentro: {frase}").format(voz=v["nombre"], frase=huecos(frase, quien))
        self.decir(texto, interrumpir)
        return texto

    def mv_voz_charla(self, q):
        """Al empezar a hablar con alguien de la calle: lo que esconde y la voz que lo nota. Devuelve la frase o ""."""
        if not voces_activas(self):
            return ""
        f = q.ficha
        if "mv_secreto" not in f:
            f["mv_secreto"] = random.choice(SECRETOS) if random.random() * 100 < AJ("secreto_prob") else ""
        sec = f["mv_secreto"]
        cand = [v for v in VOCES if v.get("secreto") == sec and _textos(v.get("frases_charla"))] if sec else []
        if not cand:                                             # sin nada que esconder, ninguna voz inventa
            return ""
        v = max(cand, key=self.mv_nivel)
        # siempre: casi siempre; en los momentos clave, cuando la voz es fuerte (y si no, a veces)
        prob = AJ("voz_prob_siempre") if self.cfg["voces_interiores"] == "siempre" else 50
        if self.mv_nivel(v) >= _num(v.get("umbral"), 5) or random.random() * 100 < prob:
            self.son(v.get("sonido") if v.get("sonido") in self.mez.sonidos else "voz_calle", cat="interfaz", vol=0.45)
            return tr("{voz}, por dentro: {frase}").format(voz=v["nombre"], frase=huecos(random.choice(_textos(v["frases_charla"])), _persona(f)))
        return ""

    def mv_respuestas_charla(self, q):
        """Las respuestas de más que abren las voces fuertes: [(voz, texto)]."""
        if not voces_activas(self):
            return []
        f = q.ficha
        sec = f.get("mv_secreto")
        if not sec or f.get("mv_usada"):
            return []
        return [(v, str(v.get("respuesta") or v["nombre"])) for v in VOCES
                if v.get("secreto") == sec and self.mv_nivel(v) >= _num(v.get("umbral"), 5)]

    def mv_responder(self, q, v):
        """Usar la respuesta que abre una voz: su efecto de verdad. Devuelve la frase."""
        f = q.ficha
        f["mv_usada"] = True
        quien = _persona(f)
        partes = [huecos(random.choice(_textos(v.get("resultado")) or [tr("{n} te escucha.")]), quien)]
        if _num(v.get("confianza")):
            self._trato(f, int(_num(v.get("confianza"))))
        if _num(v.get("animo")):
            self.cambiar_animo(_num(v.get("animo")))
        if _num(v.get("prestigio")):
            self.cambiar_ciudadania(_num(v.get("prestigio")))
        if _num(v.get("fama")):
            self.cambiar_reputacion(_num(v.get("fama")))
        euros = int(_num(v.get("dinero")))
        if euros < 0:
            if self.j.dinero >= -euros:
                self.j.dinero += euros
                self.son("dinero", cat="interfaz", vol=0.5)
            else:
                partes.append(tr("No llevas bastante dinero: le das lo que puedes, que es nada."))
        elif euros > 0:
            self.dar_dinero(euros)
        if _num(v.get("estres")):
            self.mv_estres(_num(v.get("estres")), callar=True)
        if v.get("rumor"):
            partes.append(f"{f['nombre']}: " + self.rumor())
        if v.get("huye"):
            q.estado, q.t_estado = "huye", 8
        return " ".join(x for x in partes if x)

    def mv_momento(self, momento, quien=None):
        """Un momento clave (la policía, un tiroteo, una cita, los hijos, una crisis): a veces habla una voz."""
        if not voces_activas(self) or momento not in MOMENTOS:
            return ""
        ahora = time.monotonic()
        if ahora - getattr(self, "_mv_t_voz", -1e9) < (AJ("momento_cada") if self.cfg["voces_interiores"] == "clave" else AJ("momento_cada") / 3):
            return ""
        cand = [v for v in VOCES if _textos(v.get("frases_" + momento))]
        if not cand:
            return ""
        v = max(cand, key=lambda x: self.mv_nivel(x) + random.random() * 3)
        self._mv_t_voz = ahora
        return self.mv_susurro(v, random.choice(_textos(v["frases_" + momento])), quien)

    # ------------------------------------------------------------------ los pensamientos
    def mv_medida(self, m):
        j, s = self.j, self.j.stats
        if m == "reputacion":
            return j.reputacion
        if m == "ciudadania":
            return j.ciudadania
        if m == "hijos":
            return len(self.fam_hijos()) if hasattr(self, "fam_hijos") else 0
        if m == "crisis":
            return self.mv()["crisis_n"]
        if m == "dias":
            return self.dia
        if m == "citas":
            return sum(int(_num(r.get("citas"), 0)) for r in j.relaciones.values() if isinstance(r, dict))
        return _num(s.get(m, 0), 0)

    def mv_pens_ofrecer(self):
        """A medianoche: las ideas que surgen de lo vivido."""
        d = self.mv()
        nuevas = []
        for x in PENSAMIENTOS:
            if x["id"] in d["pens"] or x["id"] in d["ofrecidos"]:
                continue
            if self.mv_medida(x["origen"]) >= _num(x.get("umbral"), 1):
                d["ofrecidos"].append(x["id"])
                nuevas.append(x)
        for x in nuevas[:1]:
            self.decir(huecos(AJ.frase("frases_surge"), nombre=x["nombre"]))

    def mv_huecos_libres(self):
        return AJ.entero("huecos") - len(self.mv()["pens"])

    def mv_pens_elegir(self, ident):
        """Empiezas a hacer tuya una idea. Devuelve (hecho, frase)."""
        d = self.mv()
        x = pensamiento(ident)
        if x is None or ident not in d["ofrecidos"]:
            return False, tr("Esa idea ya no te ronda.")
        if self.mv_huecos_libres() <= 0:
            return False, tr("No te caben más ideas en la cabeza: quita una antes.")
        d["ofrecidos"].remove(ident)
        dias = max(0, int(_num(x.get("dias"), 3)))
        d["pens"][ident] = {"desde": self.dia, "listo": self.dia + dias, "ok": dias == 0}
        return True, huecos(AJ.frase("frases_empieza"), nombre=x["nombre"], dias=dias)

    def mv_pens_quitar(self, ident):
        d = self.mv()
        x = pensamiento(ident)
        if ident not in d["pens"]:
            return ""
        del d["pens"][ident]
        if AJ("quitar_animo"):
            self.cambiar_animo(-AJ("quitar_animo"))
        self.mv_estres(AJ("quitar_estres"), callar=True)
        return huecos(AJ.frase("frases_quitar"), nombre=(x or {}).get("nombre", ident))

    def mv_pens_madurar(self):
        d = self.mv()
        for ident, e in d["pens"].items():
            x = pensamiento(ident)
            if x is not None and not e.get("ok") and self.dia >= int(e.get("listo", 0)):
                e["ok"] = True
                self.son("pensamiento_madura", cat="interfaz", vol=0.6)
                self.decir(huecos(AJ.frase("frases_madura"), nombre=x["nombre"], ventaja=x.get("ventaja", ""), lastre=x.get("lastre", "")))

    # ------------------------------------------------------------------ el estrés
    def mv_factor_estres(self):
        f = AJE("fuerte") if self.cfg["estres"] == "fuerte" else AJE("suave")
        return f

    def mv_estres(self, n, callar=False):
        """Suma (o resta) estrés. Lo que sube se multiplica por la opción y por tus hábitos y pensamientos."""
        if not estres_activo(self) or not n:
            return
        d = self.mv()
        antes = d["estres"]
        if n > 0:
            n *= self.mv_factor_estres() * self.mv_efecto("estres")
            if self.mv_secuela("sangre_fria"):
                n *= 0.5
        d["estres"] = max(0.0, min(100.0, antes + n))
        if callar:
            return
        if antes < AJE("aviso") <= d["estres"]:
            self.decir(quien_es(AJE.frase("frases_aviso")))
        elif d["estres"] < AJE("aviso") - 15 <= antes:
            self.son("estres_alivio", cat="interfaz", vol=0.4)
            self.decir(quien_es(AJE.frase("frases_calma")))

    def mv_al_sonar(self, nombre, xy=None, kw=None):
        """Lo que pasa se oye: los sonidos del juego dicen qué te estresa y qué te calma, qué te mancha la ropa, y cuándo
        habla una voz en un momento clave. Lo llama Partida.son."""
        if getattr(self, "sis", None) is not None and getattr(self, "j", None) is not None:
            suena = self.sis.avisador.al_sonar(nombre, kw if kw is not None else {})      # tu tono y tu modo, el sonido de lo urgente, y lo que llega queda apuntado (avisar.py)
            if nombre == "movil" or suena:
                return suena
        if not nombre or getattr(self, "j", None) is None or self.en_servidor:
            return
        self.sis.sonido_mas.al_sonar(nombre, xy, kw)             # la enciclopedia, los subtítulos y el oído (sonido_mas.py, 1.8.6)
        if estres_activo(self):
            suc = getattr(self, "_mv_sucesos", None)
            if suc is None or getattr(self, "_mv_sucesos_de", None) is not AJE.l.get("sucesos"):
                suc = self._mv_sucesos = _sucesos()
                self._mv_sucesos_de = AJE.l.get("sucesos")
            for pref, n in suc.items():
                if nombre.startswith(pref):
                    t = getattr(self, "_mv_t_suc", {})
                    self._mv_t_suc = t
                    ahora = time.monotonic()
                    if ahora - t.get(pref, -1e9) >= AJE("cada_seg"):
                        t[pref] = ahora
                        self.mv_estres(n)
                    break
        momento = "policia" if nombre == "estrella_sube" else self.mv_tiroteo(xy) if nombre.startswith("disparo_") else "cita" if nombre == "cita" \
            else "hijos" if nombre in ("recien_nacido", "nino_risa") else None
        if momento:
            self.mv_momento(momento)
        if nombre == "cita":
            self.vs_cotilleo_cita() if hasattr(self, "vs_cotilleo_cita") else None
        if hasattr(self, "vs_manchar_por_sonido"):
            self.vs_manchar_por_sonido(nombre, xy)

    def mv_tiroteo(self, xy=None):
        """Un disparo que se oye: ¿es tu pelea o solo pasas por ella? (issue 96). Es tuya si disparas tú (tu disparo suena
        sin sitio, en tu mano) o si has atacado hace poco; si no, aunque os disparen a ti o a quien va contigo, huyes, y
        las voces hablan de salir de ahí, no de lo que has hecho."""
        if xy is None:
            return "pelea"
        ultimo = getattr(self, "_t_ultimo_ataque", None)
        if ultimo is not None and 0 <= getattr(self, "t", 0.0) - ultimo <= AJ("pelea_propia_seg"):
            return "pelea"
        return "huida"

    def actualizar_mente(self, dt):
        """El estrés baja con el tiempo, el latido y la respiración cuando aprieta, y la crisis cuando no puedes más."""
        if not estres_activo(self):
            return
        d = self.mv()
        minuto = self.dia * 1440 + self.reloj
        antes = getattr(self, "_mv_minuto", None)
        self._mv_minuto = minuto
        if antes is not None and 0 < minuto - antes < 24 * 60:
            self.mv_estres(-(minuto - antes) / 60.0 * AJE("baja_hora"), callar=True)
        e = d["estres"]
        if e >= AJE("aviso"):
            self._mv_t_latido = getattr(self, "_mv_t_latido", 0.0) - dt
            if self._mv_t_latido <= 0:
                fuerza = min(1.0, (e - AJE("aviso")) / max(1.0, 100 - AJE("aviso")))
                self._mv_t_latido = AJE("latido_cada") * (1.5 if self.cfg["estres"] == "suave" else 1.0) * (1.2 - 0.5 * fuerza)
                self.son("estres_latido" if random.random() < 0.6 else "estres_respira", cat="interfaz", vol=0.12 + 0.18 * fuerza)
        if e >= AJE("crisis") and self.dia - int(d["crisis_dia"]) >= AJE("crisis_dias") and self.app.pila and self.app.pila[-1] is self \
                and not self.j.estrellas and not self.mision and not getattr(self, "transicion", False):
            d["crisis_dia"] = self.dia
            self.mv_crisis()

    def mv_crisis(self):
        """Llega una crisis: eliges cómo afrontarla (menus_mente_vida.py)."""
        d = self.mv()
        d["crisis_n"] = int(d["crisis_n"]) + 1
        d["crisis_hoy"] = self.dia
        self.son("estres_crisis", cat="interfaz", vol=0.6)
        voz = self.mv_momento("crisis")
        from . import menus_mente_vida
        menus_mente_vida.menu_crisis(self, quien_es(AJE.frase("frases_crisis")), voz)

    def mv_puede_afrontar(self, a):
        """Lo que hace falta para una forma de afrontarla: «" si se puede, o el motivo."""
        req = a.get("requiere", "")
        if req == "alguien" and not (self.j.pareja or self.j.conocidos):
            return tr("no tienes a quién llamar")
        if req == "pareja" and not self.j.pareja:
            return tr("no tienes pareja")
        if req == "hijos" and not (hasattr(self, "fam_hijos") and self.fam_hijos()):
            return tr("no tienes hijos")
        precio = int(_num(a.get("precio"), 0))
        if precio and self.j.dinero < precio:
            return tr("no llevas {n} euros").format(n=precio)
        return ""

    def mv_afrontar(self, ident):
        """Afrontas la crisis así: alivio, el tiempo que pasa, el hábito si lo repites y lo que te deja. Devuelve la frase."""
        a = afrontar(ident)
        d = self.mv()
        if a is None:
            return ""
        partes = [huecos(a.get("desc", ""))]
        precio = int(_num(a.get("precio"), 0))
        if precio:
            self.j.dinero -= min(self.j.dinero, precio)
        if a.get("sonido") in self.mez.sonidos:
            self.mez.sonar(a["sonido"], cat="interfaz", vol=0.6)
        if _num(a.get("horas")):
            self.pasar_horas(_num(a.get("horas")))
        if a.get("terapia"):
            l = self.mv_lugar_terapia()
            if l is not None:
                self.gps_a_lugar(l, callar=True)
                partes.append(tr("Tienes hora en {l}: el GPS te lleva.").format(l=l.nombre))
        d["estres"] = max(0.0, min(d["estres"], AJE("tras_crisis")) - _num(a.get("alivio"), 0))
        self.son("estres_alivio", cat="interfaz", vol=0.5)
        d["afronta"][ident] = int(d["afronta"].get(ident, 0)) + 1
        if d["afronta"][ident] >= AJE.entero("habito_veces") and ident not in d["habitos"] and a.get("habito"):
            d["habitos"][ident] = self.dia
            partes.append(huecos(AJE.frase("frases_habito"), nombre=a["habito"], ventaja=a.get("ventaja", ""), lastre=a.get("lastre", "")))
        r = random.random() * 100
        if r < AJE("sangre_fria_prob"):
            d["secuelas"]["sangre_fria"] = self.dia + AJE.entero("sangre_fria_dias")
            partes.append(quien_es(AJE.frase("frases_sangre_fria")))
        elif r < AJE("sangre_fria_prob") + AJE("temblor_prob"):
            d["secuelas"]["temblor"] = self.dia + AJE.entero("temblor_dias")
            partes.append(quien_es(AJE.frase("frases_temblor")))
        elif r < AJE("sangre_fria_prob") + AJE("temblor_prob") + AJE("insomnio_prob"):
            d["secuelas"]["insomnio"] = self.dia + AJE.entero("insomnio_dias")
            partes.append(quien_es(AJE.frase("frases_insomnio")))
        return " ".join(x for x in partes if x)

    def mv_habito_dejar(self, ident):
        """Dejas un hábito de afrontar el estrés: deja de dar su ventaja, su lastre y su gasto, y cuesta algo de estrés. Para
        que vuelva, tendrías que elegirlo otra vez varias veces. Devuelve la frase."""
        d = self.mv()
        a = afrontar(ident) or {}
        d["habitos"].pop(ident, None)
        d["afronta"][ident] = 0
        d["estres"] = min(100.0, d["estres"] + AJE("dejar_habito_estres"))
        self.son("animo_baja", cat="interfaz", vol=0.5)
        return quien_es(huecos(AJE.frase("frases_dejar_habito"), nombre=a.get("habito", ident)))

    def mv_lugar_terapia(self):
        cand = [self.lug(i) for i in AJE.lista("lugares_terapia") if self.lug(i) is not None]
        return next((l for l in cand if l.mapa == self.mundo.id), cand[0] if cand else None)

    def mv_es_terapia(self, l):
        return estres_activo(self) and l is not None and l.id in AJE.lista("lugares_terapia")

    def mv_terapia(self):
        """Una sesión de terapia en la consulta. Devuelve (hecho, frase)."""
        if not self.pagar(AJE.entero("terapia_precio")):
            return False, ""
        self.pasar_horas(AJE("terapia_horas"))
        d = self.mv()
        d["estres"] = max(0.0, d["estres"] - AJE("terapia_alivio"))
        d["afronta"]["terapia"] = int(d["afronta"].get("terapia", 0)) + 1
        d["secuelas"].pop("temblor", None)
        d["secuelas"].pop("insomnio", None)
        self.son("estres_alivio", cat="interfaz", vol=0.6)
        self.cambiar_animo(3)
        extra = ""
        a = afrontar("terapia")
        if a is not None and d["afronta"]["terapia"] >= AJE.entero("habito_veces") and "terapia" not in d["habitos"]:
            d["habitos"]["terapia"] = self.dia
            extra = " " + huecos(AJE.frase("frases_habito"), nombre=a.get("habito", ""), ventaja=a.get("ventaja", ""), lastre=a.get("lastre", ""))
        return True, quien_es(AJE.frase("frases_terapia")) + extra

    def mv_estres_txt(self):
        """Cómo estás, sin números."""
        if not estres_activo(self):
            return ""
        e = self.mv()["estres"]
        t = tr("tranquil[o|a]") if e < 25 else tr("con algo de tensión") if e < AJE("aviso") else tr("con mucho estrés") if e < AJE("crisis") else tr("al límite")
        return quien_es(tr("Por dentro estás {t}.").format(t=t))

    # ------------------------------------------------------------------ medianoche
    def dia_mente(self):
        """Los pensamientos que surgen y maduran, los efectos de cada día, las secuelas y la entrada del diario."""
        if self.en_servidor:
            return
        d = self.mv()
        if voces_activas(self):
            self.mv_pens_madurar()
            self.mv_pens_ofrecer()
            n = sum(_num(x.get("animo_dia"), 0) for x in self._mv_fuentes_efecto() if x in PENSAMIENTOS)
            if n:
                self.cambiar_animo(n)
        if estres_activo(self):
            hab = [x for x in self._mv_fuentes_efecto() if x in AFRONTAR]
            n = sum(_num(x.get("animo_dia"), 0) for x in hab)
            if n:
                self.cambiar_animo(n)
            gasto = sum(int(_num(x.get("gasto_semana"), 0)) for x in hab)
            if gasto and self.dia % 7 == 0:
                self.j.dinero -= min(self.j.dinero, gasto)
            if d["estres"] >= AJE("aviso") and AJE("animo_dia_alto"):
                self.cambiar_animo(-AJE("animo_dia_alto"))
            if self.mv_secuela("insomnio") and self.vida_realista():
                self.j.sueno = min(100.0, self.j.sueno + AJE("insomnio_sueno"))
            for k in [k for k, v in d["secuelas"].items() if int(v) < self.dia]:
                del d["secuelas"][k]
        if diario_activo(self):
            self.mv_escribir_diario()
        self._mv_foto()

    def _mv_foto(self):
        """Lo que llevas hecho, para saber mañana qué pasó hoy."""
        s = self.j.stats
        self.mv()["snap"] = {"enemigos": _num(s.get("enemigos")), "detenciones": _num(s.get("detenciones")), "misiones": _num(s.get("misiones")),
                             "dinero": _num(s.get("dinero_ganado")), "crisis": self.mv()["crisis_n"]}

    # ------------------------------------------------------------------ el diario
    def mv_escribir_diario(self, dia=None):
        """La entrada del día que acaba, con frases de los datos según cómo estás y lo que ha pasado."""
        d = self.mv()
        j, s = self.j, self.j.stats
        dia = self.dia - 1 if dia is None else dia
        snap = d.get("snap") or {}
        rng = random
        frases = []
        e = d["estres"]
        frases.append(AJD.frase("frases_rota" if e >= AJE("crisis") else "frases_tension" if e >= AJE("aviso") else "frases_calma", rng))
        n = int(_num(s.get("enemigos")) - _num(snap.get("enemigos"), _num(s.get("enemigos"))))
        if n > 0:
            frases.append(AJD.frase("frases_tiros", rng, n=n))
        if _num(s.get("detenciones")) > _num(snap.get("detenciones"), _num(s.get("detenciones"))):
            frases.append(AJD.frase("frases_detenido", rng))
        if int(d["crisis_n"]) > int(snap.get("crisis", d["crisis_n"])):
            frases.append(AJD.frase("frases_crisis", rng))
        if _num(s.get("misiones")) > _num(snap.get("misiones"), _num(s.get("misiones"))):
            frases.append(AJD.frase("frases_misiones", rng))
        euros = int(_num(s.get("dinero_ganado")) - _num(snap.get("dinero"), _num(s.get("dinero_ganado"))))
        if euros >= 200:
            frases.append(AJD.frase("frases_dinero", rng, euros=euros))
        if d["hoy_citas"]:
            frases.append(AJD.frase("frases_cita", rng, quien=d["hoy_citas"][-1]))
            d["hoy_citas"] = []
        duelo = d.get("duelo") or {}
        if duelo and int(duelo.get("hasta", 0)) >= dia:
            frases.append(AJD.frase("frases_duelo", rng, difunto=duelo.get("difunto", "")))
        if j.reputacion >= 50 and rng.random() < 0.5:
            frases.append(AJD.frase("frases_fama_alta", rng))
        elif j.reputacion < 5 and rng.random() < 0.2:
            frases.append(AJD.frase("frases_fama_baja", rng))
        pers = self.persona_social(j.pareja) if j.pareja else None
        if pers and rng.random() < 0.6:
            frases.append(AJD.frase("frases_pareja", rng, pareja=pers["nombre"]))
        elif not pers and rng.random() < 0.15:
            frases.append(AJD.frase("frases_sin_pareja", rng))
        hijos = self.fam_hijos() if hasattr(self, "fam_hijos") else []
        if hijos and rng.random() < 0.6:
            h = rng.choice(hijos)
            frases.append(AJD.frase("frases_hijos", rng, hijo=h.get("nombre") or tr("mi hijo")))
        self.mv_apuntar_diario(" ".join(quien_es(f) for f in frases if f), dia)

    def mv_apuntar_diario(self, texto, dia=None):
        d = self.mv()
        if not texto:
            return
        d["diario"].append({"dia": self.dia if dia is None else dia, "texto": texto})
        del d["diario"][:-max(1, AJD.entero("max_entradas"))]
