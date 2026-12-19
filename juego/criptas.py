"""Las criptas del cementerio: bajar a buscar piezas antiguas, con sus derrumbes, el vigilante y lo que pasa después.

- Solo desde el cementerio (oficios_jugados.extras, con museos.cementerio): eliges una cripta de los datos y bajas, una vez
  al día. Se juega de oído, como una escena (ciudad_viva.Escena): la bajada, la oscuridad, cómo avanzas (despacio y con
  cuidado, o deprisa) y el nicho. Puede ceder el techo (te hace daño y sales sin nada), puede no haber nada o puede salir
  una pieza, que va a tu mochila como robada. Lleva sus horas.
- Al salir, el vigilante puede verte: de día, con el cementerio abierto, más que de noche. Si te ve, te quita lo que
  llevas de las criptas y es un delito, expolio de tumbas, que sube la búsqueda y baja tu prestigio.
- Lo hallado se vende en una casa de empeños como cualquier objeto robado (dinero negro, a precio de perista), y el
  perista puede irse de la lengua: otra vez el delito de expolio. O se entrega en un museo: sin dinero, pero sube tu
  prestigio y la fama del museo.
- Si te detienen, la policía se queda con lo robado, también con esto (mochila.py).
- Opción «Las criptas del cementerio»: normal, suave (la mitad de derrumbes y de que te pillen) o no. En un servidor, con
  los delitos por tu cuenta (contenido.py).

Los números, las frases y las criptas, en museos.json (secciones criptas y sitios_cripta); las piezas son objetos de la
mochila (vida.json, objetos_valor). Todo en el editor de mods. Subsistema p.sis.criptas; lo tuyo, en j.criptas.
"""
import random

from . import contenido, museos
from .ajustes import Ajustes
from .ciudad_viva import Escena
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .mochila import CATALOGO
from .subsistemas import Subsistema, registrar

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
MODOS = ("normal", "suave", "no")

AJ = Ajustes("criptas", {
    "dano_min": 12, "dano_max": 30, "despacio_horas": 1.5, "despacio_derrumbe": 0.5, "noche_vigilante": 0.4,
    "delito_puntos": 3, "prestigio_pillado": 4, "venta_pillado_pct": 15, "donar_prestigio": 2, "donar_fama": 1, "seg_paso": 4,
}, {
    "frases_hoy": [tr("Hoy ya has bajado a las criptas. Vuelve mañana.")],
    "frases_bajada": [tr("Empujas la reja oxidada y bajas los escalones de piedra con la linterna. Huele a humedad y a cera vieja.")],
    "frases_oscuridad": [tr("Abajo no se oye nada más que el agua que gotea. Los nichos se abren a los dos lados del pasillo.")],
    "frases_como": [tr("El techo cruje. ¿Cómo avanzas?")],
    "frases_despacio": [tr("Avanzas despacio, tanteando cada viga antes de pasar.")],
    "frases_deprisa": [tr("Vas deprisa, sin mirar mucho dónde pisas.")],
    "frases_hallazgo": [tr("Entre el polvo de un nicho encuentras {pieza}. Lo guardas en la mochila.")],
    "frases_mochila_llena": [tr("Encuentras {pieza}, pero en la mochila no te cabe y lo dejas donde estaba.")],
    "frases_vacio": [tr("Recorres pasillos y nichos vacíos. Esta vez no encuentras nada de valor.")],
    "frases_derrumbe": [tr("Un tramo del techo cede con un crujido. Las piedras te alcanzan: pierdes {dano} de salud y sales a rastras, sin nada.")],
    "frases_salida": [tr("Subes los escalones y vuelves a cerrar la reja.")],
    "frases_vigilante": [tr("En la verja te para el vigilante del cementerio. Te registra, se queda con {piezas} y llama a la policía: expolio de tumbas.")],
    "frases_perista": [tr("El prestamista se va de la lengua: la policía ya sabe que vendes piezas sacadas de las tumbas.")],
    "frases_donar": [tr("Entregas al museo lo que sacaste de las criptas: {piezas}. Te dan las gracias en público y lo estudiarán.")],
    "frases_fin": [tr("Vuelves a la luz con {pieza}.")],
    "frases_fin_nada": [tr("Vuelves a la luz con las manos vacías.")],
    "bucles": ["galeria_mina"], "sonidos": ["crujido_entibado", "pecio_cruje"],
}, cero=("noche_vigilante", "venta_pillado_pct", "prestigio_pillado", "donar_fama", "despacio_derrumbe"))


def _num(d, k, serie, minimo=0.0):
    try:
        return max(minimo, float(d.get(k, serie)))
    except (TypeError, ValueError):
        return float(serie)


def sitios(datos):
    """Las criptas de los datos de la partida (con los mods), con sus números comprobados y solo las piezas que existen."""
    out = []
    for s in datos.get("sitios_cripta") or []:
        if isinstance(s, dict) and s.get("id") and s.get("nombre"):
            out.append({"id": str(s["id"]), "nombre": str(s["nombre"]), "coste": int(_num(s, "coste", 20)), "horas": _num(s, "horas", 2, 0.25),
                        "derrumbe_pct": _num(s, "derrumbe_pct", 15), "hallazgo_pct": _num(s, "hallazgo_pct", 50), "vigilante_pct": _num(s, "vigilante_pct", 20),
                        "piezas": [str(x) for x in s.get("piezas") or [] if str(x) in CATALOGO]})
    return out


def modo(p):
    v = p.cfg["criptas"]
    return v if v in MODOS else "normal"


@registrar
class Criptas(Subsistema):
    nombre = "criptas"

    def si(self):
        return modo(self.p) != "no" and contenido.permite(self.p, "criptas")

    def st(self):
        return self.j.criptas

    def sitios(self):
        return sitios(self.p.datos)

    def riesgo(self):
        """Lo que se multiplican los derrumbes y que te pillen: la mitad con la opción en suave."""
        return 0.5 if modo(self.p) == "suave" else 1.0

    def piezas(self):
        """Lo que llevas en la mochila sacado de las criptas."""
        return [x for x in self.j.mochila if x.get("cripta")]

    def nombre_pieza(self, x):
        return CATALOGO.get(x.get("id"), {"nombre": tr("una pieza antigua")})["nombre"]

    def _expolio(self):
        p = self.p
        p.delito(AJ("delito_puntos"), tr("expolio de tumbas"), siempre=True)
        p.cambiar_ciudadania(-AJ("prestigio_pillado"))
        self.st().stats["pillado"] = int(self.st().stats.get("pillado", 0)) + 1

    # ------------------------------------------------------------------ la bajada
    def bajar(self, l, ident, azar=AZAR):
        """Empieza la escena de bajar a esa cripta. Devuelve la escena, o None si hoy no se puede."""
        p, st = self.p, self.st()
        s = next((x for x in self.sitios() if x["id"] == ident), None)
        if not self.si() or s is None:
            return None
        if int(st.ultimo) == int(p.dia):
            p.app.son("error")
            p.app.decir(AJ.frase("frases_hoy", rng=azar), True)
            return None
        if s["coste"] and not p.pagar(s["coste"]):
            return None
        st.ultimo = int(p.dia)
        st.stats["bajadas"] = int(st.stats.get("bajadas", 0)) + 1
        abierto = museos.CEM("abre") <= p.reloj / 60.0 < museos.CEM("cierra")
        r = {"despacio": False, "pieza": None, "derrumbe": False}
        e = Escena(p, s["nombre"][:1].upper() + s["nombre"][1:], al_acabar=lambda: self._salir(e, s, r, abierto, azar))
        e.al_salir = lambda: self._salir(e, s, r, abierto, azar)
        seg = AJ("seg_paso")

        def bajada():
            for b in AJ.lista("bucles"):
                e.bucle(b, vol=0.3)
            e.son("pasos_nave", vol=0.6)
            e.decir(AJ.frase("frases_bajada", rng=azar))

        def oscuridad():
            if AJ.lista("sonidos"):
                e.son(azar.choice(AJ.lista("sonidos")), vol=0.6)
            e.decir(AJ.frase("frases_oscuridad", rng=azar))

        def como():
            def despacio():
                r["despacio"] = True
                e.decir(AJ.frase("frases_despacio", rng=azar))

            def deprisa():
                e.decir(AJ.frase("frases_deprisa", rng=azar))
            e.elegir(AJ.frase("frases_como", rng=azar), [
                (tr("Despacio, tanteando el techo"), tr("Tardas más, pero el techo cede la mitad de veces."), despacio),
                (tr("Deprisa"), tr("Acabas antes, con todo el riesgo de derrumbe. También con Escape."), deprisa)])

        def nicho():
            derrumbe = s["derrumbe_pct"] * self.riesgo() * (AJ("despacio_derrumbe") if r["despacio"] else 1.0)
            if azar.random() * 100 < derrumbe:
                r["derrumbe"] = True
                dano = int(round(azar.uniform(AJ("dano_min"), AJ("dano_max"))))
                p.j.salud = max(1.0, float(p.j.salud) - dano)
                e.son("derrumbe", vol=0.8)
                e.son("dolor_mujer" if p.j.genero == "m" else "dolor", vol=0.6)
                e.decir(AJ.frase("frases_derrumbe", rng=azar, dano=dano))
                return
            e.son("pico_roca", vol=0.5)
            if s["piezas"] and azar.random() * 100 < s["hallazgo_pct"]:
                ident_pieza = azar.choice(s["piezas"])
                nombre = CATALOGO[ident_pieza]["nombre"]
                if p.moc_meter(ident_pieza, robado=True, callar=True):
                    p.j.mochila[-1]["cripta"] = True
                    r["pieza"] = nombre
                    st.stats["piezas"] = int(st.stats.get("piezas", 0)) + 1
                    e.son("recoger", vol=0.6)
                    e.decir(AJ.frase("frases_hallazgo", rng=azar, pieza=nombre))
                else:
                    e.decir(AJ.frase("frases_mochila_llena", rng=azar, pieza=nombre))
                return
            e.decir(AJ.frase("frases_vacio", rng=azar))
        e.paso(0.5, tr("la bajada"), bajada)
        e.paso(seg, tr("a oscuras"), oscuridad)
        e.paso(seg, tr("el techo"), como)
        e.paso(seg, tr("el nicho"), nicho)
        e.paso(seg, tr("la salida"), lambda: (e.son("puerta_iglesia", vol=0.5), e.decir(AJ.frase("frases_salida", rng=azar))))
        p.app.abrir(e)
        return e

    def _salir(self, e, s, r, abierto, azar):
        """Al acabar o al salir antes: las horas, y el vigilante en la verja."""
        if r.get("cerrado"):
            return
        r["cerrado"] = True
        p = self.p
        p.pasar_horas(s["horas"] + (AJ("despacio_horas") if r["despacio"] else 0.0))
        llevas = self.piezas()
        vigilante = s["vigilante_pct"] * self.riesgo() * (1.0 if abierto else AJ("noche_vigilante"))
        if llevas and azar.random() * 100 < vigilante:
            nombres = ", ".join(self.nombre_pieza(x) for x in llevas)
            self.j.mochila = [x for x in self.j.mochila if not x.get("cripta")]
            p.son("silbato", cat="interfaz")
            e.final = AJ.frase("frases_vigilante", rng=azar, piezas=nombres)
            self._expolio()
            return
        e.final = AJ.frase("frases_fin", rng=azar, pieza=r["pieza"]) if r["pieza"] else AJ.frase("frases_fin_nada", rng=azar)

    # ------------------------------------------------------------------ después
    def vendida(self, x, azar=AZAR):
        """Una pieza de las criptas vendida en la casa de empeños (mochila.opciones_empenos): el perista puede hablar."""
        if not x.get("cripta") or not self.si():
            return
        self.st().stats["vendidas"] = int(self.st().stats.get("vendidas", 0)) + 1
        if azar.random() * 100 < AJ("venta_pillado_pct") * self.riesgo():
            self.p.decir(AJ.frase("frases_perista", rng=azar))
            self._expolio()

    def donar(self, l):
        """Entrega en el museo todo lo de las criptas que llevas."""
        p, st = self.p, self.st()
        llevas = self.piezas()
        m = museos.museo(l)
        if not llevas or m is None:
            return ""
        self.j.mochila = [x for x in self.j.mochila if not x.get("cripta")]
        n = len(llevas)
        st.stats["donadas"] = int(st.stats.get("donadas", 0)) + n
        p.cambiar_ciudadania(AJ("donar_prestigio") * n)
        p.mus_cambiar_fama(m["id"], AJ("donar_fama") * n)
        p.son("vitrina", cat="interfaz", vol=0.7)
        return AJ.frase("frases_donar", rng=AZAR, piezas=", ".join(self.nombre_pieza(x) for x in llevas))

    # ------------------------------------------------------------------ menús
    def opciones_lugar(self, l):
        """En el cementerio, bajar; en un museo, entregar lo hallado (oficios_jugados.extras)."""
        if not self.si() or l is None:
            return []
        if museos.cementerio(l) is not None:
            return [Opcion(tr("Bajar a las criptas"), lambda: self.menu(l),
                           ayuda=tr("Buscar piezas antiguas en los nichos, una vez al día. Puede ceder el techo, y el vigilante puede pillarte al salir: "
                                    "sacar cosas de las tumbas es expolio, un delito."))]
        if museos.museo(l) is not None and self.piezas():
            return [Opcion(lambda: tr("Entregar al museo lo hallado en las criptas: {piezas}").format(piezas=", ".join(self.nombre_pieza(x) for x in self.piezas())),
                           lambda: self._donar_menu(l),
                           ayuda=tr("Sin dinero, pero sube tu prestigio y la fama del museo."))]
        return []

    def _donar_menu(self, l):
        t = self.donar(l)
        if t:
            self.p.app.decir(t, True)

    def menu(self, l):
        app = self.p.app

        def bajar(s):
            def f():
                app.cerrar(m)
                self.bajar(l, s["id"])
            return f

        ops = [Opcion(tr("{nombre}: los útiles cuestan {euros}, lleva unas {h} horas").format(nombre=s["nombre"][:1].upper() + s["nombre"][1:], euros=euros(s["coste"]),
                                                                                           h=int(round(s["horas"]))), bajar(s), callado=True,
                      ayuda=tr("Cuanto más honda, más vale lo que hay y más fácil es que ceda el techo.")) for s in self.sitios()]
        m = Menu(app, tr("¿A qué cripta bajas?"), ops + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [lista_p("criptas", tr("Las criptas del cementerio"),
                    {"normal": tr("normal"), "suave": tr("suave"), "no": tr("no")},
                    tr("Desde el cementerio puedes bajar a las criptas, una vez al día, a buscar piezas antiguas en los nichos: se juega de oído, puede ceder el techo "
                       "y hacerte daño, y al salir el vigilante puede pillarte. Sacar cosas de las tumbas es expolio, un delito: si te pillan, o si el prestamista que "
                       "te las compra se va de la lengua, te busca la policía y baja tu prestigio. Entregarlas en un museo no da dinero, pero sube tu prestigio. Con "
                       "normal, que es lo de serie, todo el riesgo. Con suave, la mitad de derrumbes y de que te pillen. Con no, no se baja a las criptas."),
                    depende=D("vida_museos"))]
