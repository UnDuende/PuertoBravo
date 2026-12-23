"""Las criptas del cementerio: bajar de oído a buscar piezas antiguas, con sus salas, sus trampas, sus derrumbes y el
vigilante, y lo que pasa después.

- Solo desde el cementerio (oficios_jugados.extras, con museos.cementerio): eliges una cripta de los datos, con quién bajas
  y bajas, una vez al día. La escena (criptas_escena.Bajada) va sala por sala: una trampa que se oye antes de saltar y se
  evita de oído, el nicho, y decidir si sigues adentro, sales por un atajo o subes. Subir se puede siempre. Si cede el
  techo, te hace daño y pierdes lo de hoy. Un atajo, una vez hallado, sirve también para entrar.
- Con quién: con tu perro, que huele por dónde se pasa cada trampa y encuentra algo más; o con uno de tu banda, que vigila
  la verja y, si cede el techo, te saca con lo que llevas.
- Sin permiso, lo hallado va a tu mochila como robado y al salir el vigilante puede verte: de día, con el cementerio
  abierto, más que de noche. Si te ve, te quita lo que llevas de las criptas y es un delito, expolio de tumbas, que sube la
  búsqueda y baja tu prestigio. Se vende en una casa de empeños como cualquier objeto robado, y el perista puede irse de la
  lengua: otra vez expolio.
- Con un permiso del museo, que caduca, no hay vigilante ni expolio, y lo hallado va al taller del museo. El permiso, el
  taller, la entrega y las colecciones, en criptas_museo.py.
- Si te detienen, la policía se queda con lo robado, también con esto (mochila.py).
- Opciones: «Las criptas del cementerio» (normal, suave o no), las salas, las trampas, restaurar, el permiso y la compañía.
  En un servidor, con los delitos por tu cuenta (contenido.py).

Los números, las frases, las criptas, sus salas y sus trampas, en museos.json (criptas, sitios_cripta, salas_cripta y
trampas_cripta); las piezas son objetos de la mochila (vida.json, objetos_valor). Todo en el editor de mods. Subsistema
p.sis.criptas; lo tuyo, en j.criptas.
"""
import random

from . import campo_lances, contenido, criptas_museo, museos
from .ajustes import Ajustes
from .criptas_escena import Bajada, con_y, mayuscula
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
    "piezas_max": 2, "sala_horas": 0.5, "salud_minima": 15, "atajo_vigilante": 0.5, "perro_hallazgo": 10, "banda_vigilante": 0.5, "banda_dano": 0.5,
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
    "frases_sin_salud": [tr("Con lo mal que estás no aguantarías ni un tropiezo ahí abajo. Cúrate antes.")],
    "frases_bajada_permiso": [tr("Llevas el permiso del museo en el bolsillo.")],
    "frases_con_perro": [tr("{nombre} baja delante, olfateando cada escalón.")],
    "frases_con_banda": [tr("{nombre} se queda en la reja, con un ojo en la verja y una cuerda en la mano.")],
    "frases_atajo": [tr("Descubres un atajo: {atajo}. Desde ahora puedes entrar y salir por ahí.")],
    "frases_lado": [tr("Suena por {lado}.")],
    "frases_lado_losas": [tr("La que suena firme es la de {lado}.")],
    "frases_perro_avisa": [tr("{nombre} gruñe y tira de ti hacia {lado}.")],
    "frases_sin_fuerzas": [tr("No te quedan fuerzas para seguir. Vuelves a la escalera apoyándote en la pared.")],
    "frases_derrumbe_banda": [tr("Un tramo del techo cede. {nombre} tira de la cuerda y te saca de entre las piedras: pierdes {dano} de salud, pero no lo que llevabas.")],
    "frases_hallazgo_permiso": [tr("Entre el polvo de un nicho encuentras {pieza}. Le pones su etiqueta, para el museo.")],
    "frases_bastante": [tr("No puedes cargar con nada más sin que se rompa. Toca subir.")],
    "frases_decidir": [tr("¿Qué haces?")],
    "frases_sigues": [tr("Te metes por el pasillo, más adentro.")],
    "frases_sales_atajo": [tr("Sales por {atajo}, lejos de la verja.")],
    "frases_fin_permiso": [tr("En la verja enseñas el permiso y te dan las buenas tardes. Para el taller del museo: {pieza}.")],
    "frases_fin": [tr("Vuelves a la luz con {pieza}.")],
    "frases_fin_nada": [tr("Vuelves a la luz con las manos vacías.")],
    "bucles": ["galeria_mina"], "sonidos": ["crujido_entibado", "pecio_cruje"],
}, cero=("noche_vigilante", "venta_pillado_pct", "prestigio_pillado", "donar_fama", "despacio_derrumbe",
         "sala_horas", "salud_minima", "atajo_vigilante", "perro_hallazgo", "banda_vigilante", "banda_dano"))


def _num(d, k, serie, minimo=0.0):
    try:
        return max(minimo, float(d.get(k, serie)))
    except (TypeError, ValueError):
        return float(serie)


def _textos(d, k):
    return [str(x) for x in d[k] if str(x).strip()] if isinstance(d.get(k), list) else []


def sitios(datos):
    """Las criptas de los datos de la partida (con los mods), con sus números comprobados y solo las piezas que existen."""
    out = []
    for s in datos.get("sitios_cripta") or []:
        if isinstance(s, dict) and s.get("id") and s.get("nombre"):
            out.append({"id": str(s["id"]), "nombre": str(s["nombre"]), "coste": int(_num(s, "coste", 20)), "horas": _num(s, "horas", 2, 0.25),
                        "derrumbe_pct": _num(s, "derrumbe_pct", 15), "hallazgo_pct": _num(s, "hallazgo_pct", 50), "vigilante_pct": _num(s, "vigilante_pct", 20),
                        "piezas": [str(x) for x in s.get("piezas") or [] if str(x) in CATALOGO]})
    return out


def salas(datos, sitio):
    """Las salas de una cripta, en el orden de los datos (la primera es la de la entrada). Lo que una sala no dice, vale lo
    de su cripta. Una cripta sin salas es un solo nicho."""
    out = []
    for d in datos.get("salas_cripta") or []:
        if isinstance(d, dict) and d.get("id") and str(d.get("cripta")) == sitio["id"]:
            out.append({"id": str(d["id"]), "nombre": str(d.get("nombre") or d["id"]), "texto": str(d.get("texto") or ""), "sonidos": _textos(d, "sonidos"),
                        "lleva": _textos(d, "lleva"), "atajo": str(d.get("atajo") or ""), "derrumbe_pct": _num(d, "derrumbe_pct", sitio["derrumbe_pct"]),
                        "hallazgo_pct": _num(d, "hallazgo_pct", sitio["hallazgo_pct"]), "trampa_pct": _num(d, "trampa_pct", 0), "trampas": _textos(d, "trampas"),
                        "piezas": [x for x in _textos(d, "piezas") if x in CATALOGO] or sitio["piezas"]})
    return out or [nicho(sitio)]


def nicho(sitio):
    """La cripta entera como un solo nicho, sin salas ni trampas."""
    return {"id": "", "nombre": "", "texto": "", "sonidos": [], "lleva": [], "atajo": "", "derrumbe_pct": sitio["derrumbe_pct"], "hallazgo_pct": sitio["hallazgo_pct"],
            "trampa_pct": 0.0, "trampas": [], "piezas": sitio["piezas"]}


def trampas(datos):
    """Las trampas de los datos, por su identificador. De dos tipos: lado (algo suena por un lado y se pasa por el otro) y
    losas (tres losas que se tantean: se pisa la que suena firme)."""
    return {str(d["id"]): {"id": str(d["id"]), "tipo": "losas" if d.get("tipo") == "losas" else "lado", "aviso": str(d.get("aviso") or ""),
                           "pregunta": str(d.get("pregunta") or tr("¿Por dónde pasas?")), "ayuda": str(d.get("ayuda") or "") or None, "bien": str(d.get("bien") or ""),
                           "mal": str(d.get("mal") or ""), "sonidos": _textos(d, "sonidos"), "sonidos_salta": _textos(d, "sonidos_salta"),
                           "dano_min": _num(d, "dano_min", 8), "dano_max": _num(d, "dano_max", 18)}
            for d in datos.get("trampas_cripta") or [] if isinstance(d, dict) and d.get("id")}


def modo(p):
    v = p.cfg["criptas"]
    return v if v in MODOS else "normal"


@registrar
class Criptas(Subsistema):
    nombre = "criptas"
    aj = AJ
    azar = AZAR

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", lambda dia: criptas_museo.al_dia(self, dia))

    def si(self):
        return modo(self.p) != "no" and contenido.permite(self.p, "criptas")

    def st(self):
        return self.j.criptas

    def contar(self, que, n=1):
        self.st().stats[que] = int(self.st().stats.get(que, 0)) + n

    def sitios(self):
        return sitios(self.p.datos)

    def salas(self, sitio):
        return salas(self.p.datos, sitio) if self.p.cfg["criptas_salas"] == "todas" else [nicho(sitio)]

    def riesgo(self):
        """Lo que se multiplican los derrumbes, las trampas y que te pillen: la mitad con la opción en suave."""
        return 0.5 if modo(self.p) == "suave" else 1.0

    def permiso(self):
        """¿Bajas legalmente? (criptas_museo.py)."""
        return criptas_museo.permiso_quedan(self) > 0

    def suena(self, e, sonidos, azar=None, **kw):
        """Uno de esos sonidos que exista en el juego: el primero, o con azar uno cualquiera."""
        hay = [s for s in sonidos if s in self.p.mez.sonidos]
        if hay:
            e.son(azar.choice(hay) if azar is not None else hay[0], **kw)

    # ------------------------------------------------------------------ las piezas
    def piezas(self):
        """Lo que llevas en la mochila sacado de las criptas sin permiso."""
        return [x for x in self.j.mochila if x.get("cripta")]

    def por_entregar(self):
        """Lo que se puede restaurar o entregar en el museo: lo que espera en su taller, a tu nombre, y lo de la mochila."""
        return self.st().taller + self.piezas()

    def nombre_pieza(self, x):
        return CATALOGO.get(x.get("id"), {"nombre": tr("una pieza antigua")})["nombre"]

    def guardar(self, ident, legal):
        """Lo que acabas de encontrar: con permiso, para el taller del museo; sin él, a la mochila, como robado. Devuelve la
        pieza guardada, o None si no cabe."""
        if legal:
            x = {"id": ident, "robado": False, "cripta": True, "permiso": True}
            self.st().taller.append(x)
            return x
        if not self.p.moc_meter(ident, robado=True, callar=True):
            return None
        self.j.mochila[-1]["cripta"] = True
        return self.j.mochila[-1]

    def perder(self, piezas):
        """Lo que se queda bajo las piedras."""
        ids = {id(x) for x in piezas}
        self.j.mochila = [x for x in self.j.mochila if id(x) not in ids]
        self.st().taller = [x for x in self.st().taller if id(x) not in ids]

    def _expolio(self):
        p = self.p
        p.delito(AJ("delito_puntos"), tr("expolio de tumbas"), siempre=True)
        p.cambiar_ciudadania(-AJ("prestigio_pillado"))
        self.st().pillado = int(p.dia)
        self.contar("pillado")

    # ------------------------------------------------------------------ con quién bajas
    def compania_posible(self):
        """[(clave, nombre)]: tu perro, si está contigo, y la gente de tu banda que hoy está bien."""
        p, j = self.p, self.j
        out = []
        if not p.cfg["criptas_compania"]:
            return out
        if j.perro and not j.perro_en_casa and not j.mascotas_mas.espera and not p.perro_asustado() and contenido.permite(p, "mascotas"):
            out.append(("perro", j.perro))
        if contenido.permite(p, "banda_propia"):
            out += [("banda:" + str(f.get("id")), str(f["n"])) for f in campo_lances.gente(p) if f.get("n")]
        return out

    def quien_baja(self):
        """("perro" o "banda", su nombre), o ("", "") si bajas por tu cuenta o quien elegiste hoy no puede."""
        elegida = self.st().compania
        nombre = dict(self.compania_posible()).get(elegida)
        return (elegida.partition(":")[0], nombre) if nombre else ("", "")

    def _otra_compania(self, d):
        claves = [""] + [k for k, _ in self.compania_posible()]
        ahora = self.st().compania if self.st().compania in claves else ""
        self.st().compania = claves[(claves.index(ahora) + d) % len(claves)]

    # ------------------------------------------------------------------ las trampas
    def trampa_en(self, sala, azar):
        """La trampa que hoy hay en esa sala, o None."""
        if self.p.cfg["criptas_trampas"] == "no" or not sala["trampas"]:
            return None
        if azar.random() * 100 >= sala["trampa_pct"]:
            return None
        todas = trampas(self.p.datos)
        hay = [todas[x] for x in sala["trampas"] if x in todas]
        return azar.choice(hay) if hay else None

    def dice_el_lado(self, compania):
        """¿Se dice con palabras por dónde se pasa? Con la opción en dicho, con tu perro, o si los dos oídos oyen lo mismo."""
        return self.p.cfg["criptas_trampas"] == "dicho" or compania == "perro" or bool(self.p.cfg["sonido_mono"])

    # ------------------------------------------------------------------ la bajada
    def bajar(self, l, ident, azar=AZAR, atajo=None):
        """Empieza la escena de bajar a esa cripta, desde la entrada o desde un atajo ya hallado (el identificador de su
        sala). Devuelve la escena, o None si hoy no se puede."""
        p, st = self.p, self.st()
        s = next((x for x in self.sitios() if x["id"] == ident), None)
        if not self.si() or s is None:
            return None
        no = "frases_hoy" if int(st.ultimo) == int(p.dia) else "frases_sin_salud" if p.j.salud <= AJ("salud_minima") else ""
        if no:
            p.app.son("error")
            p.app.decir(AJ.frase(no, rng=azar), True)
            return None
        if s["coste"] and not p.pagar(s["coste"]):
            return None
        st.ultimo = int(p.dia)
        self.contar("bajadas")
        abierto = museos.CEM("abre") <= p.reloj / 60.0 < museos.CEM("cierra")
        e = Bajada(self, s, abierto, azar, por_atajo=atajo if atajo in st.atajos else None)
        p.app.abrir(e)
        return e

    def al_subir(self, e):
        """Al acabar la escena o al salir antes: las horas, y el vigilante en la verja, que con permiso no te para."""
        p, azar = self.p, e.azar
        p.pasar_horas(e.sitio["horas"] + (AJ("despacio_horas") if e.despacio else 0.0) + AJ("sala_horas") * max(0, e.vistas - 1))
        if e.legal:
            e.final = AJ.frase("frases_fin_permiso", rng=azar, pieza=con_y(e.nombres())) if e.halladas else AJ.frase("frases_fin_nada", rng=azar)
            return
        llevas = self.piezas()
        vigilante = (e.sitio["vigilante_pct"] * self.riesgo() * (1.0 if e.abierto else AJ("noche_vigilante")) * (AJ("atajo_vigilante") if e.salida_atajo else 1.0)
                     * (AJ("banda_vigilante") if e.compania == "banda" else 1.0))
        if llevas and azar.random() * 100 < vigilante:
            self.perder(llevas)
            p.son("silbato", cat="interfaz")
            e.final = AJ.frase("frases_vigilante", rng=azar, piezas=con_y([self.nombre_pieza(x) for x in llevas]))
            self._expolio()
            return
        e.final = AJ.frase("frases_fin", rng=azar, pieza=con_y(e.nombres())) if e.halladas else AJ.frase("frases_fin_nada", rng=azar)

    # ------------------------------------------------------------------ después
    def vendida(self, x, azar=AZAR):
        """Una pieza de las criptas vendida en la casa de empeños (mochila.opciones_empenos): el perista puede hablar."""
        if not x.get("cripta") or not self.si():
            return
        self.contar("vendidas")
        if azar.random() * 100 < AJ("venta_pillado_pct") * self.riesgo():
            self.p.decir(AJ.frase("frases_perista", rng=azar))
            self._expolio()

    def vitrinas(self, sala):
        return criptas_museo.vitrinas(self, sala)

    # ------------------------------------------------------------------ menús
    def opciones_lugar(self, l):
        """En el cementerio, bajar; en un museo, el taller de las criptas (oficios_jugados.extras)."""
        if not self.si() or l is None:
            return []
        if museos.cementerio(l) is not None:
            return [Opcion(tr("Bajar a las criptas"), lambda: self.menu(l),
                           ayuda=tr("Buscar piezas antiguas en los nichos, una vez al día. Hay trampas que se oyen, puede ceder el techo, y el vigilante puede pillarte al salir: "
                                    "sacar cosas de las tumbas es expolio, un delito. Con un permiso, que se pide en cualquier museo, es legal."))]
        return [criptas_museo.opcion_museo(self, l)] if museos.museo(l) is not None else []

    def _compania_txt(self):
        _, nombre = self.quien_baja()
        return tr("Con quién bajas: con {nombre}").format(nombre=nombre) if nombre else tr("Con quién bajas: por tu cuenta")

    def menu(self, l):
        """A qué cripta, por dónde y con quién."""
        app = self.p.app

        def bajar(s, atajo=None):
            def f():
                app.cerrar(m)
                self.bajar(l, s["id"], atajo=atajo)
            return f

        def otra():
            self._otra_compania(1)
            m.refrescar(False)
            app.decir(self._compania_txt(), True)

        def ops():
            lista = []
            n = criptas_museo.permiso_quedan(self)
            if n:
                lista.append(Opcion(tr("Bajas con permiso: hoy es el último día") if n == 1 else tr("Bajas con permiso: quedan {n} días, contando hoy").format(n=n), None,
                                    ayuda=tr("Es legal: ni vigilante ni expolio. Lo que saques va al taller del museo, que te da una recompensa al entregarlo.")))
            if self.compania_posible():
                lista.append(Opcion(self._compania_txt, otra, ajuste=self._otra_compania,
                                    ayuda=tr("Cámbialo con las flechas izquierda y derecha, o con Intro. Tu perro huele por dónde se pasa cada trampa y encuentra algo más. "
                                             "Uno de tu banda vigila la verja, así que el vigilante te pilla la mitad de veces, y si cede el techo te saca con lo que llevas.")))
            for s in self.sitios():
                lista.append(Opcion(tr("{nombre}: los útiles cuestan {euros}, lleva unas {h} horas").format(nombre=mayuscula(s["nombre"]), euros=euros(s["coste"]), h=int(round(s["horas"]))),
                                    bajar(s), callado=True, ayuda=tr("Cuanto más honda, más vale lo que hay y más fácil es que ceda el techo.")))
                for x in self.salas(s):
                    if x["atajo"] and x["id"] in self.st().atajos:
                        lista.append(Opcion(tr("{nombre}, por el atajo: {atajo}").format(nombre=mayuscula(s["nombre"]), atajo=x["atajo"]), bajar(s, x["id"]), callado=True,
                                            ayuda=tr("Entras directamente en esta sala, sin pasar por las de antes: {sala}.").format(sala=x["nombre"])))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        m = Menu(app, tr("¿A qué cripta bajas?"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    con = D("vida_museos", "criptas", cuando=lambda c: bool(c["vida_museos"]) and c["criptas"] != "no")
    return [lista_p("criptas", tr("Las criptas del cementerio"),
                    {"normal": tr("normal"), "suave": tr("suave"), "no": tr("no")},
                    tr("Desde el cementerio puedes bajar a las criptas, una vez al día, a buscar piezas antiguas: se juega de oído, sala por sala, puede ceder el techo "
                       "y hacerte daño, y al salir el vigilante puede pillarte. Sacar cosas de las tumbas es expolio, un delito: si te pillan, o si el prestamista que "
                       "te las compra se va de la lengua, te busca la policía y baja tu prestigio. Entregarlas en un museo no da dinero, pero sube tu prestigio. Con "
                       "normal, que es lo de serie, todo el riesgo. Con suave, la mitad de derrumbes, de daño en las trampas y de que te pillen. Con no, no se baja a las criptas."),
                    depende=D("vida_museos")),
            lista_p("criptas_salas", tr("Las criptas: cuántas salas"),
                    {"todas": tr("todas, con sus atajos"), "corta": tr("una sola, la bajada corta")},
                    tr("Con todas, que es lo de serie, cada cripta tiene varias salas: en cada una decides si sigues más adentro, donde hay más y se arriesga más, o subes; y algunas tienen un "
                       "atajo que, una vez descubierto, sirve para entrar y salir. Con una sola, bajas, miras un nicho y subes, sin salas ni trampas."), depende=con),
            lista_p("criptas_trampas", tr("Las criptas: las trampas"),
                    {"oido": tr("de oído"), "dicho": tr("diciendo por dónde se pasa"), "no": tr("no")},
                    tr("Algunas salas tienen una trampa que suena antes de saltar: una viga que cruje por un lado, y se pasa por el otro, o tres losas que se tantean, y se pisa la que suena "
                       "firme y aguda. De oído, que es lo de serie, tienes que distinguirlo tú, y avanzando despacio puedes escucharlo otra vez. Diciendo por dónde se pasa, además se dice con palabras; "
                       "también se dice si bajas con tu perro o si tienes el sonido en mono. Con no, no hay trampas."),
                    depende=D("vida_museos", "criptas", "criptas_salas", cuando=lambda c: bool(c["vida_museos"]) and c["criptas"] != "no" and c["criptas_salas"] == "todas")),
            lista_p("criptas_restaurar", tr("Las criptas: restaurar las piezas"),
                    {"oido": tr("a mano, de oído"), "dicho": tr("a mano, diciendo si está limpia"), "encargo": tr("por encargo"), "no": tr("no")},
                    tr("En el taller de las criptas de un museo se restauran las piezas antes de entregarlas: valen más y son las que completan las colecciones. A mano, de oído, que es lo de serie, "
                       "eliges con qué limpiar cada una y frotas hasta que suena clara; si te pasas, se estropea. Diciendo si está limpia, tras cada pasada se dice con palabras. Por encargo, la hace la "
                       "restauradora, más caro y sin fallo. Con no, no se restauran, y las colecciones se completan con las piezas tal como salen."), depende=con),
            si_no("criptas_permiso", tr("Las criptas: el permiso de excavación"),
                  tr("En cualquier museo puedes pagar un permiso que vale unos días: con él, bajar a las criptas es legal, sin vigilante ni expolio, y lo que saques va al museo, que te da una recompensa. "
                     "Sin esta opción, siempre se baja por tu cuenta y riesgo."), depende=con),
            si_no("criptas_compania", tr("Las criptas: bajar con compañía"),
                  tr("Antes de bajar eliges con quién: con tu perro, que huele por dónde se pasa cada trampa y encuentra algo más, o con uno de tu banda, que vigila la verja y te saca si cede el techo. "
                     "Sin esta opción, bajas siempre por tu cuenta."), depende=con)]
