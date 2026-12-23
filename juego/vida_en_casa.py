"""La vida en casa con los tuyos (foro): lo que pasa entre tu pareja, tus hijos y sus hermanos cuando estás y cuando no.

- Escenas: tu pareja, o una hermana o un hermano mayor, cuida de los pequeños (el baño, la comida, los deberes, un cuento); los
  hermanos juegan, se pelean y se ayudan. Se oyen si estás en casa; y en Tu familia, «Lo que ha pasado en casa» las cuenta
  siempre. Lo que hacen deja huella en su cuidado, en su cariño y en cómo crecen, con un tope al día.
- Cómo se llevan los hermanos (de 0 a 100): sube jugando y ayudándose, baja con las peleas que nadie arregla. Si hay una
  pelea, pones paz tú: escuchar a los dos, un castigo o dejar que lo arreglen.
- Pedir que cuiden hoy de los pequeños a tu pareja o al hermano mayor, si ya tiene edad.
- El embarazo, seas tú o tu pareja: antojos que se compran en la calle antes de medianoche y un cuidado al día. Cuantos más,
  más cariño tiene el bebé al nacer.
- Tu pareja, también si vivís juntos, te invita a salir: paga y pasa a buscarte en su coche (recogida.py).

Tres opciones: «La vida en casa», «Antojos y cuidados del embarazo» y «Tu pareja te invita a salir». Las escenas, los
antojos, los cuidados, los números y las frases, en data/datos/vida_comun.json; lo guardado, en j.vida_en_casa. Solo sin
conexión: en un servidor en línea no hay hijos ni convivencia.
"""
import random

from . import encuentros, espectaculos, estadio, familia_vida, fin_cita, prision_fuera, recogida      # noqa: F401  (fin_cita y prision_fuera: mundo.py los carga desde aquí, para que apunten sus ajustes)
from .ajustes import Ajustes
from .formato import euros
from .familia import activo as familia_activa, huecos
from .i18n import tr
from .justicia import lista_txt
from .menus import Dialogo, Menu, Opcion
from .subsistemas import Subsistema, registrar

VIDA = ("normal", "poca", "mucha", "no")
EMBARAZO = ("si", "sin_prisa", "no")
INVITA = ("a_veces", "a_menudo", "no")

AJ = Ajustes("vida_en_casa", {
    "hora_desde": 8, "hora_hasta": 22, "escena_pct": 18, "poca": 0.4, "mucha": 2.0, "max_dia": 4, "max_guardadas": 12, "tope_cuidado": 15, "tope_carino": 6,
    "hermanos_inicial": 60, "edad_cuidar": 10, "encargo_cuidado": 20, "encargo_carino": 2, "encargo_seguido": 2, "encargo_afinidad": 2, "encargo_hermano_carino": 40,
    "pelea_sin_paz": 6, "paz_escuchar": 6, "paz_castigo": 2, "paz_carino": 3, "paz_castigo_carino": 4, "paz_solos_pct": 50,
    "antojo_pct": 45, "antojo_afinidad": 5, "antojo_animo": 4, "antojo_olvido": 2, "antojo_trae_pct": 70, "cuidado_afinidad": 3, "mimo_carino": 2, "mimo_tope": 20,
    "invita_pct": 14, "invita_menudo": 2.2, "invita_cada_dias": 3, "invita_afinidad": 40,
}, {
    "frases_encargo_pareja": [tr("«Tranquil[o|a], hoy me ocupo yo», te dice {n}.")],
    "frases_encargo_seguido": [tr("{n} dice que sí, pero suspira: «Otra vez yo, ¿no?»")],
    "frases_encargo_hermano": [tr("{n} se encoge de hombros: «Vale, ya me quedo yo». En el fondo le gusta que confíes en {el}.")],
    "frases_encargo_no": [tr("{n} pone los ojos en blanco: «Hoy no, que tengo cosas».")],
    "frases_paz_escuchar": [tr("Te sientas entre {n} y {m} y los escuchas por turnos. Al final, uno de los dos se ríe y se acabó la pelea.")],
    "frases_paz_castigo": [tr("Un rato sin pantallas, y los dos por igual. {n} y {m} se callan, y no les hace ninguna gracia.")],
    "frases_paz_solos_bien": [tr("Los dejas a su aire. Al rato, {n} y {m} vuelven a jugar como si nada.")],
    "frases_paz_solos_mal": [tr("Los dejas a su aire, y {n} y {m} pasan el día sin hablarse.")],
    "frases_sin_paz": [tr("{n} y {m} se han acostado sin hacer las paces.")],
    "frases_antojo_pareja": [tr("A {n} se le ha antojado {que}. Se vende en {sitios}. Si puedes, llévaselo hoy.")],
    "frases_antojo_tu": [tr("Se te ha antojado {que}, y no puedes pensar en otra cosa. Se vende en {sitios}.")],
    "frases_antojo_dado": [tr("{n} abre la bolsa y se le ilumina la cara: «¡{que}! Te has acordado.»")],
    "frases_antojo_comido": [tr("Por fin: {que}. El primer bocado te sabe a gloria.")],
    "frases_antojo_trae": [tr("Al rato, {n} aparece con {que}: «Para ti. Y para quien viene de camino.»")],
    "frases_antojo_no_trae": [tr("{n} vuelve con las manos vacías: «No quedaba en ningún sitio. Mañana lo intento otra vez.»")],
    "frases_antojo_olvido": [tr("{n} se quedó sin su antojo. No dice nada, pero se le nota.")],
    "frases_invita": [tr("Invita {n}, y pasa a buscarte en su coche.")],
    "frases_invita_sin_coche": [tr("Invita {n}.")],
}, cero=("escena_pct", "tope_cuidado", "tope_carino", "encargo_cuidado", "encargo_carino", "encargo_seguido", "encargo_afinidad", "encargo_hermano_carino", "pelea_sin_paz",
         "paz_escuchar", "paz_castigo", "paz_carino", "paz_castigo_carino", "paz_solos_pct", "antojo_pct", "antojo_afinidad", "antojo_animo", "antojo_olvido",
         "antojo_trae_pct", "cuidado_afinidad", "mimo_carino", "mimo_tope", "invita_pct", "invita_afinidad", "hermanos_inicial"))

TIPOS = ("cuida", "juegan", "pelea", "ayuda")
# Lo de serie, por si faltan los datos: una de cada.
ESCENAS_SERIE = [
    {"id": "bano", "tipo": "cuida", "etapas": ["bebe", "nino"], "desde": 19, "hasta": 21, "cuidado": 6, "carino": 0, "sonido": "sonajero",
     "frases": [tr("{quien} baña a {n} entre salpicaduras.")]},
    {"id": "juego", "tipo": "juegan", "etapas": ["nino"], "desde": 17, "hasta": 20, "cuidado": 2, "carino": 1, "hermanos": 4, "sonido": "nino_risa",
     "frases": [tr("{n} y {m} montan una cabaña con las mantas del salón.")]},
    {"id": "mando", "tipo": "pelea", "etapas": ["nino", "adolescente"], "desde": 16, "hasta": 21, "cuidado": 0, "carino": 0, "hermanos": -6, "sonido": "casa_pareja_enfado",
     "frases": [tr("{n} y {m} se pelean a gritos por el mando de la tele.")]},
    {"id": "deberes", "tipo": "ayuda", "etapas": ["nino"], "desde": 17, "hasta": 20, "cuidado": 3, "carino": 0, "hermanos": 3, "estudios": 2, "sonido": "pasar_pagina",
     "frases": [tr("{m} le explica los deberes a {n}, con más paciencia de la que dice tener.")]},
]
ANTOJOS_SERIE = [{"id": "helado", "nombre": tr("helado de turrón"), "tipos": ["heladeria", "comida", "tienda"], "precio": 6}]
CUIDADOS_SERIE = [{"id": "masaje", "nombre": tr("Un masaje en los pies"), "minutos": 20, "animo": 3, "sonido": "calma_respiro",
                   "frases_pareja": [tr("Le das a {n} un masaje en los pies. Se le va cerrando la boca a mitad de una frase.")],
                   "frases_tu": [tr("{n} te da un masaje en los pies, y por fin dejan de quejarse.")]}]


def _cfg(p, clave, posibles):
    v = p.cfg[clave]
    return v if v in posibles else posibles[0]


def opciones(si_no, lista_p, D):
    hijos = D("tener_hijos")
    return [
        lista_p("vida_en_casa", tr("La vida en casa con tus hijos"),
                {"normal": tr("normal"), "poca": tr("poca"), "mucha": tr("mucha"), "no": tr("no")},
                tr("Tu pareja y los hermanos mayores cuidan de los pequeños, y los hermanos juegan, se pelean y se ayudan. Se oye si estás en casa, y en el móvil, "
                   "en Tu familia, Lo que ha pasado en casa lo cuenta siempre. También puedes pedir que cuiden hoy de los pequeños y poner paz en las peleas. "
                   "Con poca o mucha, pasa menos o más. Con no, como antes. En un servidor en línea no está."), depende=hijos),
        lista_p("embarazo_mimos", tr("Antojos y cuidados del embarazo"),
                {"si": tr("sí"), "sin_prisa": tr("sí, sin que siente mal olvidarlos"), "no": tr("no")},
                tr("Durante el embarazo, sea tuyo o de tu pareja, hay antojos, que se compran en la calle y se dan antes de medianoche, y un cuidado al día en Tu familia: un masaje, "
                   "una infusión, hablarle al bebé. Os acercan, y el bebé nace con más cariño. Con sí, que es lo de serie, a tu pareja le sienta algo mal quedarse "
                   "sin su antojo. En un servidor en línea no está."), depende=hijos),
        lista_p("pareja_invita", tr("Tu pareja te invita a salir"),
                {"a_veces": tr("a veces"), "a_menudo": tr("a menudo"), "no": tr("no")},
                tr("Tu pareja, también si vivís juntos, te propone un plan de los suyos: paga y, si puede, pasa a buscarte en su coche. Se contesta como cualquier "
                   "invitación, en el móvil. Con no, solo te invita como los demás, cuando hace días que no os veis. En un servidor en línea no está."),
                depende=D("adultos", "pareja_familiar", cuando=lambda c: c["adultos"] or c["pareja_familiar"], cadena=False))]


def _n(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _hijo_txt(h):
    return huecos("{n}", h)


@registrar
class VidaEnCasa(Subsistema):
    nombre = "vida_en_casa"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", lambda minutos=0, dt=0.0: self._horas())
        eventos.escuchar("pasar_horas", lambda horas=0, dormir=False: self._horas(callar=True))
        self.azar = random.Random()
        self._ultima = None                                      # la última hora mirada, en horas de juego desde el principio

    @property
    def st(self):
        return self.j.vida_en_casa

    def activa(self):
        p = self.p
        return not p.en_servidor and _cfg(p, "vida_en_casa", VIDA) != "no" and familia_activa(p)

    def embarazo(self):
        """El embarazo en curso, si la opción de los antojos y cuidados está puesta; si no, None."""
        p = self.p
        if p.en_servidor or _cfg(p, "embarazo_mimos", EMBARAZO) == "no" or not familia_activa(p):
            return None
        e = p.fam().get("embarazo")
        return e if isinstance(e, dict) else None

    def _datos(self, clave, serie):
        return [x for x in self.p.datos.get(clave) or [] if isinstance(x, dict) and x.get("id")] or serie

    def en_casa(self):
        """¿Estás en vuestra casa o en la puerta, para oír lo que pasa dentro?"""
        casa, aqui = self.p.fam_casa_propia(), self.p.lugar_cercano(16)
        return casa is not None and aqui is not None and aqui.id == casa.id

    def _en_casa_hijos(self):
        p = self.p
        return [h for h in p.fam_hijos() if p.fam_contigo(h) and p.fam_casa(h) is not None]

    def _son(self, nombre, vol=0.6):
        if nombre and nombre in self.p.mez.sonidos:
            self.p.son(nombre, cat="interfaz", vol=vol)

    # ------------------------------------------------------------------ cómo se llevan los hermanos
    def _clave(self, a, b):
        return "|".join(sorted((str(a.get("id")), str(b.get("id")))))

    def llevan(self, a, b, suma=0.0):
        k = self._clave(a, b)
        v = max(0.0, min(100.0, _n(self.st.hermanos.get(k), AJ("hermanos_inicial")) + suma))
        if suma:
            self.st.hermanos[k] = v
        return v

    def llevan_txt(self, a, b):
        v = self.llevan(a, b)
        return tr("inseparables") if v >= 80 else tr("se llevan bien") if v >= 50 else tr("discuten a menudo") if v >= 25 else tr("apenas se hablan")

    # ------------------------------------------------------------------ las escenas
    def _hoy(self):
        if self.st.hoy.get("dia") != self.p.dia:
            self.st.hoy = {"dia": self.p.dia, "escenas": 0, "cuidado": {}, "carino": {}, "hechas": []}
        return self.st.hoy

    def _horas(self, callar=False):
        """Cada hora del reloj que pasa, a lo mejor pasa algo en casa. Las horas dormidas o de viaje no se oyen."""
        p = self.p
        ahora = p.dia * 24 + int(p.reloj // 60)
        antes, self._ultima = self._ultima, ahora
        if antes is None or ahora <= antes or not self.activa():
            return
        hijos = self._en_casa_hijos()
        if not hijos:
            return
        factor = {"poca": AJ("poca"), "mucha": AJ("mucha")}.get(_cfg(p, "vida_en_casa", VIDA), 1.0)
        for h in range(max(antes + 1, ahora - 23), ahora + 1):
            hora = h % 24
            if AJ("hora_desde") <= hora < AJ("hora_hasta") and self._hoy()["escenas"] < AJ("max_dia") * max(1.0, factor) and self.azar.random() * 100 < AJ("escena_pct") * factor:
                self.escena(hora, callar)

    def _repartos(self, e, hijos):
        """Quiénes pueden vivir esta escena: [(el pequeño, el hermano o None, quién cuida, para decirlo)]."""
        p = self.p
        etapas = e.get("etapas") or ["bebe", "nino", "adolescente"]
        suyos = [h for h in hijos if p.fam_etapa(h)["id"] in etapas]
        out = []
        if e.get("tipo") == "cuida":
            pers = p.conviviente() if p.pareja_en_casa() else None
            for h in suyos:
                if pers:
                    out.append((h, None, pers["nombre"]))
                out += [(h, m, _hijo_txt(m)) for m in self._mayores(hijos) if m is not h and p.fam_anios(m) > p.fam_anios(h) and p.fam_etapa(h)["id"] != "adolescente"]
        else:
            for h in suyos:
                for m in hijos:
                    if m is h or p.fam_etapa(m)["id"] == "bebe" or (e.get("tipo") == "ayuda" and p.fam_anios(m) <= p.fam_anios(h)):
                        continue
                    out.append((h, m, _hijo_txt(m)))
        return out

    def _mayores(self, hijos):
        return [h for h in hijos if self.p.fam_anios(h) >= AJ("edad_cuidar")]

    def escena(self, hora, callar=False):
        """Pasa algo en casa a esta hora. Devuelve lo que se cuenta, o ""."""
        hoy, hijos = self._hoy(), self._en_casa_hijos()
        posibles = []
        for e in self._datos("escenas_casa", ESCENAS_SERIE):
            if e["id"] in hoy["hechas"] or not _n(e.get("desde"), 0) <= hora < _n(e.get("hasta"), 24) or (e.get("tipo") == "pelea" and self.st.pelea):
                continue
            for h, m, quien in self._repartos(e, hijos):
                peso = 1.0
                if m is not None and e.get("tipo") in ("juegan", "pelea", "ayuda"):      # quien se lleva mal se pelea más y se ayuda menos
                    bien = self.llevan(h, m) / 50.0
                    peso = max(0.1, 2.0 - bien if e["tipo"] == "pelea" else bien)
                posibles.append((peso, e, h, m, quien))
        if not posibles:
            return ""
        _p, e, h, m, quien = self.azar.choices(posibles, weights=[x[0] for x in posibles])[0]
        hoy["escenas"] += 1
        hoy["hechas"].append(e["id"])
        self._efecto(hoy, h, _n(e.get("cuidado")), _n(e.get("carino")))
        familia_vida.sumar(h, {k: _n(e.get(k)) for k in familia_vida.RASGOS if e.get(k)})
        if m is not None and e.get("hermanos"):
            self.llevan(h, m, _n(e["hermanos"]))
        frases = [str(x) for x in e.get("frases") or [] if str(x).strip()]
        t = huecos(self.azar.choice(frases), h, quien=quien, m=_hijo_txt(m) if m else quien) if frases else ""
        if e.get("tipo") == "pelea" and m is not None:
            self.st.pelea = {"a": h.get("id"), "b": m.get("id"), "dia": self.p.dia}
        self._apuntar(hora, t)
        if t and not callar and self.en_casa():
            self._son(e.get("sonido"))
            self.p.decir(t)
        return t

    def _efecto(self, hoy, h, cuidado, carino):
        """Lo que le deja a un hijo, sin pasar del tope del día."""
        for clave, n, tope in (("cuidado", cuidado, AJ("tope_cuidado")), ("carino", carino, AJ("tope_carino"))):
            k = str(h.get("id"))
            puede = max(0.0, tope - _n(hoy[clave].get(k)))
            n = min(n, puede)
            if n > 0:
                hoy[clave][k] = _n(hoy[clave].get(k)) + n
                h[clave] = min(100.0, _n(h.get(clave), 50) + n)

    def _apuntar(self, hora, texto):
        if texto:
            self.st.diario = (self.st.diario + [[self.p.dia, int(hora), texto]])[-AJ.entero("max_guardadas"):]

    # ------------------------------------------------------------------ cada medianoche
    def _al_dia(self, dia=None):
        if self.p.en_servidor:
            return
        self._pelea_sin_paz()
        self._antojo_dia()
        self._invita_dia()

    def _los_de_la_pelea(self):
        x = self.st.pelea
        if not x:
            return None
        por_id = {h.get("id"): h for h in self._en_casa_hijos()}
        a, b = por_id.get(x.get("a")), por_id.get(x.get("b"))
        return (a, b) if a and b else None

    def _pelea_sin_paz(self):
        dos = self._los_de_la_pelea()
        self.st.pelea = {}
        if dos and self.activa():
            self.llevan(dos[0], dos[1], -AJ("pelea_sin_paz"))
            self._apuntar(23, huecos(AJ.frase("frases_sin_paz"), dos[0], m=_hijo_txt(dos[1])))

    # ------------------------------------------------------------------ poner paz y pedir que cuiden
    def poner_paz(self, refrescar):
        p, dos = self.p, self._los_de_la_pelea()
        if dos is None:
            return
        a, b = dos

        def hacer(como):
            def f():
                p.app.cerrar(m)
                self.st.pelea = {}
                clave = "frases_paz_" + como
                if como == "escuchar":
                    self.llevan(a, b, AJ("paz_escuchar"))
                    for h in dos:
                        self._efecto(self._hoy(), h, 0, AJ("paz_carino"))
                        familia_vida.sumar(h, {"valores": 1, "confianza": 1})
                    p.pasar_horas(0.5)
                elif como == "castigo":
                    self.llevan(a, b, AJ("paz_castigo"))
                    for h in dos:
                        h["carino"] = max(0.0, _n(h.get("carino"), 50) - AJ("paz_castigo_carino"))
                        familia_vida.sumar(h, {"valores": 1})
                else:
                    bien = self.azar.random() * 100 < AJ("paz_solos_pct")
                    self.llevan(a, b, AJ("paz_castigo") if bien else -AJ("pelea_sin_paz"))
                    clave += "_bien" if bien else "_mal"
                p.son("nino_risa" if como == "escuchar" else "charla", cat="interfaz", vol=0.6)
                p.app.decir(huecos(AJ.frase(clave), a, m=_hijo_txt(b)), True)
                refrescar()
            return f
        m = Menu(p.app, tr("{a} y {b} se han peleado. ¿Qué haces?").format(a=_hijo_txt(a), b=_hijo_txt(b)), [
            Opcion(tr("Escuchar a los dos"), hacer("escuchar"), ayuda=tr("Media hora. Es lo que más les acerca, entre ellos y contigo.")),
            Opcion(tr("Un castigo para los dos"), hacer("castigo"), ayuda=tr("Se acaba la pelea, y a ti te lo guardan un poco.")),
            Opcion(tr("Que lo arreglen solos"), hacer("solos"), ayuda=tr("A veces sale bien y a veces se pasan el día sin hablarse."))])
        p.app.abrir(m)

    def _pequenos(self, quien=None):
        """Los que necesitan que alguien se ocupe: con un hermano mayor, los menores que él que aún son pequeños."""
        p = self.p
        return [h for h in self._en_casa_hijos() if h is not quien and p.fam_etapa(h)["id"] in ("bebe", "nino") and (quien is None or p.fam_anios(h) < p.fam_anios(quien))]

    def encargar(self, pers=None, hermano=None):
        """Que hoy se ocupe tu pareja o un hermano mayor. Una vez al día entre todos. Devuelve lo que se dice."""
        p, st = self.p, self.st
        hermano_no = hermano is not None and _n(hermano.get("carino"), 50) < AJ("encargo_hermano_carino")
        if hermano_no:
            return huecos(AJ.frase("frases_encargo_no"), hermano)
        seguido = st.encargo.get("seguido", 0) + 1 if st.encargo.get("dia") == p.dia - 1 and st.encargo.get("quien") == (hermano or pers).get("id") else 1
        st.encargo = {"dia": p.dia, "quien": (hermano or pers).get("id"), "seguido": seguido}
        for h in self._pequenos(hermano):
            h["cuidado"] = min(100.0, _n(h.get("cuidado"), 50) + AJ("encargo_cuidado"))
            if hermano is not None:
                self.llevan(h, hermano, AJ("encargo_carino"))
        if hermano is not None:
            familia_vida.sumar(hermano, {"valores": 1, "confianza": 1})
            return huecos(AJ.frase("frases_encargo_hermano"), hermano)
        if seguido > AJ("encargo_seguido"):                      # todos los días, cansa
            p.sumar_afinidad(pers["id"], -AJ.entero("encargo_afinidad"))
            return huecos(AJ.frase("frases_encargo_seguido"), pers)
        return huecos(AJ.frase("frases_encargo_pareja"), pers)

    # ------------------------------------------------------------------ el embarazo
    def _antojo_dia(self):
        p, st = self.p, self.st
        e = self.embarazo()
        a, st.antojo = st.antojo, {}
        if a and e and not a.get("dado") and e.get("quien") != "tu" and _cfg(p, "embarazo_mimos", EMBARAZO) == "si":
            pers = p.persona_social(e.get("pareja"))
            if pers:
                p.sumar_afinidad(pers["id"], -AJ.entero("antojo_olvido"))
                p.decir(huecos(AJ.frase("frases_antojo_olvido"), pers))
        if not e or e.get("rompe") is not None or self.azar.random() * 100 >= AJ("antojo_pct"):
            return
        lista = [x for x in self._datos("antojos_embarazo", ANTOJOS_SERIE) if self._sitios(x)]
        if not lista:
            return
        x = self.azar.choice(lista)
        st.antojo = {"id": x["id"], "dia": p.dia}
        p.son("notificacion", cat="interfaz")
        p.decir(self._antojo_txt(x, e))

    def _sitios(self, x):
        """Los sitios de esta localidad donde se vende, el más cercano primero."""
        px, py = self.p.pos()
        return sorted((l for l in self.p.mundo.lugares.values() if l.tipo in (x.get("tipos") or [])), key=lambda l: (l.x - px) ** 2 + (l.y - py) ** 2)

    def _antojo_txt(self, x, e):
        sitios = lista_txt([self.p.nombre_lugar(l) for l in self._sitios(x)[:3]]) or tr("otra localidad")
        pers = self.p.persona_social(e.get("pareja")) or {"nombre": tr("tu pareja")}
        return huecos(AJ.frase("frases_antojo_tu" if e.get("quien") == "tu" else "frases_antojo_pareja"), pers, que=x["nombre"], sitios=sitios)

    def antojo(self):
        """(el antojo pendiente de hoy, el embarazo), o (None, None)."""
        e, a = self.embarazo(), self.st.antojo
        if not e or not a or a.get("dado"):
            return None, None
        x = next((x for x in self._datos("antojos_embarazo", ANTOJOS_SERIE) if x["id"] == a.get("id")), None)
        return (x, e) if x else (None, None)

    def _mimo(self, e):
        e["mimos"] = int(_n(e.get("mimos"))) + 1

    def _cumplir_antojo(self, x, e, clave):
        p = self.p
        self.st.antojo["dado"] = True
        self._mimo(e)
        pers = p.persona_social(e.get("pareja")) or {"nombre": tr("tu pareja")}
        if e.get("quien") != "tu" and pers.get("id"):
            p.sumar_afinidad(pers["id"], AJ.entero("antojo_afinidad"))
        p.cambiar_animo(AJ("antojo_animo"))
        p.son("comer" if e.get("quien") == "tu" else "regalo", cat="interfaz")
        que = x["nombre"]
        p.app.decir(huecos(AJ.frase(clave), pers, que=que[:1].upper() + que[1:] if clave != "frases_antojo_trae" else que), True)

    def opciones_lugar(self, l):
        """En un sitio donde se vende el antojo de hoy: comprarlo (oficios_jugados.extras)."""
        x, e = self.antojo()
        if not x or self.st.antojo.get("comprado") or l.tipo not in (x.get("tipos") or []):
            return []
        precio = int(_n(x.get("precio"), 5))

        def comprar():
            if self.antojo()[0] is None or self.st.antojo.get("comprado") or not self.p.pagar(precio):
                return
            self.st.antojo["comprado"] = True
            if e.get("quien") == "tu":
                self._cumplir_antojo(x, e, "frases_antojo_comido")
            else:
                self.p.son("dinero", cat="interfaz")
                self.p.app.decir(tr("Te llevas {que}. Dáselo en persona, desde Tu familia, en el móvil o en casa.").format(que=x["nombre"]), True)
        return [Opcion(tr("El antojo: comprar {que}, {precio}").format(que=x["nombre"], precio=euros(precio)), comprar,
                       ayuda=tr("Es lo que pide hoy el embarazo. Vale hasta medianoche."))]

    def al_nacer(self, e):
        """El cariño de más con el que nace, por lo que le cuidasteis antes (familia.fam_nacer)."""
        return min(AJ("mimo_tope"), _n((e or {}).get("mimos")) * AJ("mimo_carino"))

    def _opciones_embarazo(self, refrescar):
        p, st = self.p, self.st
        e = self.embarazo()
        if not e:
            return []
        pers = p.persona_social(e.get("pareja"))
        tu = e.get("quien") == "tu"
        ops = []
        x, _e = self.antojo()
        junto = pers is not None and encuentros.juntos(p, pers)
        if x and st.antojo.get("comprado"):
            def dar():
                if not (pers and encuentros.juntos(p, pers)):
                    p.app.son("error")
                    return p.app.decir(encuentros.lejos_txt(p, pers) if pers else tr("Ahora no estáis juntos."), True)
                self._cumplir_antojo(x, e, "frases_antojo_dado")
                return refrescar()
            ops.append(Opcion(tr("Darle su antojo: {que}").format(que=x["nombre"]), dar, ayuda=tr("En persona, antes de medianoche.")))
        elif x:
            sitios = self._sitios(x)
            ops.append(Opcion(self._antojo_txt(x, e), lambda: p.gps_a_lugar(sitios[0]) if sitios else None, ayuda=tr("Intro marca en el GPS el sitio más cercano donde se vende.")))
            if tu and pers and st.antojo.get("pedido") != p.dia:
                def pedir():
                    st.antojo["pedido"] = p.dia
                    if self.azar.random() * 100 < AJ("antojo_trae_pct"):
                        self._cumplir_antojo(x, e, "frases_antojo_trae")
                    else:
                        p.app.decir(huecos(AJ.frase("frases_antojo_no_trae"), pers), True)
                    refrescar()
                ops.append(Opcion(tr("Pedirle a {n} que te lo traiga").format(n=pers["nombre"]), pedir, ayuda=tr("Una vez al día. No siempre lo encuentra.")))
        if st.cuidado_dia != p.dia:
            ops.append(Opcion(tr("Un cuidado para el embarazo"), lambda: self._menu_cuidados(e, pers, tu, junto, refrescar),
                              ayuda=tr("Una vez al día. Os acerca, y el bebé nacerá con más cariño.")))
        else:
            ops.append(Opcion(tr("El cuidado de hoy ya está hecho"), ayuda=tr("Mañana, otro.")))
        return ops

    def _menu_cuidados(self, e, pers, tu, junto, refrescar):
        p = self.p
        if not junto:
            p.app.son("error")
            return p.app.decir(encuentros.lejos_txt(p, pers) if pers else tr("Ahora no estáis juntos."), True)

        def hacer(x):
            def f():
                p.app.cerrar(m)
                self.st.cuidado_dia = p.dia
                self._mimo(e)
                p.pasar_horas(_n(x.get("minutos"), 20) / 60.0)
                p.sumar_afinidad(pers["id"], AJ.entero("cuidado_afinidad"))
                p.cambiar_animo(_n(x.get("animo"), 2))
                self._son(x.get("sonido"))
                frases = x.get("frases_tu" if tu else "frases_pareja") or []
                if frases:
                    p.app.decir(huecos(self.azar.choice(frases), pers), True)
                refrescar()
            return f
        m = Menu(p.app, tr("Un cuidado para el embarazo"),
                 [Opcion(str(x["nombre"]), hacer(x), ayuda=str(x.get("ayuda") or "") or None) for x in self._datos("cuidados_embarazo", CUIDADOS_SERIE)])
        return p.app.abrir(m)

    # ------------------------------------------------------------------ Tu familia
    def _contar(self):
        p = self.p
        dias = {p.dia: tr("Hoy"), p.dia - 1: tr("Ayer")}
        lineas = [(tr("En casa"), tr("{dia}, a las {hora}. {texto}").format(dia=dias.get(d) or tr("Hace {n} días").format(n=p.dia - d), hora=h, texto=t))
                  for d, h, t in reversed(self.st.diario)]
        p.app.abrir(Dialogo(p.app, lineas))

    def opciones_familia(self, refrescar):
        """Las líneas de Tu familia (menus_familia.menu_familia)."""
        p = self.p
        ops = self._opciones_embarazo(refrescar)
        if not self.activa():
            return ops
        dos = self._los_de_la_pelea()
        if dos:
            def paz():
                if not self.en_casa():
                    p.app.son("error")
                    return p.app.decir(tr("Desde aquí no hay manera: para poner paz hay que estar en casa."), True)
                return self.poner_paz(refrescar)
            ops.append(Opcion(tr("{a} y {b} se han peleado: poner paz").format(a=_hijo_txt(dos[0]), b=_hijo_txt(dos[1])), paz,
                              ayuda=tr("En casa, antes de que acabe el día. Si nadie lo arregla, se llevarán peor.")))
        ops += self._opciones_encargo(refrescar)
        hijos = self._en_casa_hijos()
        pares = [(a, b) for i, a in enumerate(hijos) for b in hijos[i + 1:] if "bebe" not in (p.fam_etapa(a)["id"], p.fam_etapa(b)["id"])]
        if pares:
            ops.append(Opcion(tr("Cómo se llevan: ") + "; ".join(tr("{a} y {b}, {como}").format(a=_hijo_txt(a), b=_hijo_txt(b), como=self.llevan_txt(a, b)) for a, b in pares),
                              ayuda=tr("Mejora cuando juegan, se ayudan y pones paz, y empeora con las peleas sin arreglar.")))
        if self.st.diario:
            ops.append(Opcion(tr("Lo que ha pasado en casa"), self._contar, ayuda=tr("Lo último que han hecho los tuyos en casa, estuvieras o no, de lo más reciente a lo más antiguo.")))
        return ops

    def _opciones_encargo(self, refrescar):
        p, ops = self.p, []
        if not self._pequenos() or self.st.encargo.get("dia") == p.dia:
            return ops

        def pedir(**kw):
            def f():
                p.app.decir(self.encargar(**kw), True)
                p.son("nino_risa", cat="interfaz", vol=0.5)
                refrescar()
            return f
        pers = p.conviviente()
        ayuda = tr("Una vez al día, por el móvil o en casa. Los pequeños quedan cuidados hoy, pero no es lo mismo que estar tú.")
        if pers:
            ops.append(Opcion(tr("Pedirle a {n} que hoy se ocupe de los pequeños").format(n=pers["nombre"]), pedir(pers=pers), ayuda=ayuda))
        for h in self._mayores(self._en_casa_hijos()):
            if self._pequenos(h):
                ops.append(Opcion(tr("Pedirle a {n} que cuide hoy de los pequeños").format(n=_hijo_txt(h)), pedir(hermano=h), ayuda=ayuda))
        return ops

    # ------------------------------------------------------------------ tu pareja te invita
    def _invita_dia(self):
        """A lo mejor, hoy tu pareja te propone un plan: paga y, si puede, pasa a buscarte. Como invitación, en el móvil."""
        p, j, st = self.p, self.j, self.st
        modo = _cfg(p, "pareja_invita", INVITA)
        pid = j.pareja
        if modo == "no" or not pid or not p.vida_sentimental() or p.jus_preso() or p.dia - int(_n(st.invita_dia, -99)) < AJ("invita_cada_dias"):
            return False
        r = p.relacion(pid)
        if (r.get("estado") != "pareja" or _n(r.get("afinidad")) < AJ("invita_afinidad") or encuentros.quedadas(p) or encuentros.invitacion_valida(p, r)
                or self.azar.random() * 100 >= AJ("invita_pct") * (AJ("invita_menudo") if modo == "a_menudo" else 1.0)):
            return False
        plan = encuentros.plan_para_invitar(p, pid, self.azar, vale=lambda a: not estadio.es_plan(a) and not espectaculos.es_plan(a))
        if plan is None:
            return False
        r["invitacion"] = dict(plan, invita=True)
        r["dia_invitacion"], r["ultimo_plan_propuesto"] = p.dia, plan["act"]
        st.invita_dia = p.dia
        return True

    def invita_txt(self, pers, plan):
        """Lo que se añade a la invitación si paga y viene a por ti."""
        if not plan.get("invita"):
            return ""
        return " " + huecos(AJ.frase("frases_invita" if recogida.puede(self.p, pers["id"]) else "frases_invita_sin_coche"), pers)

    def quedada_mas(self, pid, plan):
        """Lo que lleva la quedada si has dicho que sí a tu pareja: está pagada y pasa a buscarte (encuentros.quedar)."""
        return {"invita": True, "recoger": recogida.puede(self.p, pid)} if plan.get("invita") else {}
