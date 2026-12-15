"""Marli, la curandera de Fuentefría, y sus protecciones (gracias a una propuesta en el foro).

Marli vive sola en una cabaña en lo alto del monte de Fuentefría (el lugar ff_marli, solo sin conexión). Unos la buscan a
escondidas y otros la llaman bruja; de ella se oyen rumores en las tabernas, por la calle y en El Muelle, y al principio no
se sabe cuáles son verdad. No es buena ni mala: tiene sus opiniones y sus secretos, y nunca queda claro del todo si lo suyo
funciona.

- En su cabaña (marli_menus.py), con su propio paisaje de sonido: charlar, las consultas (que te lea a ti, con lo que de
  verdad ha pasado en tu partida; que te interprete un sueño de tu diario; que te aconseje; que te aclare lo que se dice de
  ella), sus siete protecciones, darle lo que le interesa (minerales y piedras de la mina, plantas, objetos antiguos),
  buscar hierbas por el monte, aprender a preparar pociones y amuletos y, si os atraéis, coquetear.
- Sus siete protecciones, cada una con su amistad mínima, su precio, sus ingredientes, lo que dura y lo que tarda en
  volver a darla. Mientras dura, cada una cambia una cosa del juego con una línea en el sitio donde se decide:
  deteccion() (combate.py y el sigilo de misiones.py), esquiva() (combate.py), suerte() (joyeria.py y tragaperras.py),
  hogar() (capo.py, familia_peligro.py y familia_vida.py) y salvar_de_la_muerte() (policia_golpes.morir). La Premonición
  y la Visión Oculta escuchan el reloj («tiempo») y avisan con su sonido.
- Después de conocerla, te llama de noche alguna vez, te invita a café si hace mucho que no vas o te ve mal, va a tu boda
  y, tras la historia, te recuerda el aniversario.
- La historia «El secreto de los niños desaparecidos» (misiones_marli.json, capítulo 19) se juega con el motor de misiones;
  sus escenas propias (el aviso del contenido, el sueño, la turba, la grabación, el rescate, el soborno y el juicio) están
  en marli_historia.py y las llama un paso «dar» con la clave «marli».

Opciones (Vida, reputación y consecuencias): marli, marli_protecciones, marli_llamadas, marli_rumores, marli_coqueteo e
historias_delicadas, que es aparte y apaga la historia sin quitar a Marli. Solo sin conexión: en un servidor, la cabaña dice
por qué (contenido_en_linea.json, nunca_en_linea). Subsistema p.sis.marli; lo que guarda, en j.marli (estado_marli.py).
Los números, las frases, las protecciones, los ingredientes, las recetas, las lecturas, los rumores y las escenas están en
data/datos/marli.json y en el editor de mods.
"""
import random

from . import contenido, honrado, voces
from . import marli_historia, marli_menus      # se importan entre sí: lo suyo solo se usa dentro de las funciones
from .ajustes import Ajustes, quien_es
from .i18n import tr
from .menus import Dialogo, Opcion
from .subsistemas import Subsistema, registrar

LUGAR = "ff_marli"
PROTECCIONES = ("velo", "instinto", "premonicion", "ultima_hora", "caminos", "vision", "guardian")
FUERZAS = ("normal", "suaves", "no")
CLASES_INGREDIENTE = ("hierba", "metal", "piedra", "antiguo")
CLASES_RECETA = ("pocion", "amuleto", "saber")
EFECTOS_RECETA = ("animo", "salud", "identificar") + PROTECCIONES
VERDADES = ("cierto", "falso", "a_medias")
DONDE_RUMOR = ("todos", "taberna", "calle", "muelle")
FASES_RUMOR = ("siempre", "turba", "despues")
TIPOS_LECTURA = ("lectura", "consejo")
CUANDO = ("siempre", "pareja", "sin_pareja", "ex", "hijos", "secuestro", "banda", "policia", "buscado", "enemigos", "decision",
          "rico", "pobre", "animo_bajo", "fama_alta")

AJ = Ajustes("ajuste_marli", {
    "amistad_conocer": 10, "amistad_visita": 3, "amistad_charla": 2, "amistad_consulta": 4, "amistad_regalo_max": 8,
    "consulta_precio": 80, "interpretar_precio": 50, "consejo_precio": 30,
    "historia_amistad": 15, "coqueteo_amistad": 35, "coqueteo_romance": 6, "romance_noche": 80,
    "llamada_noche_pct": 10, "cafe_dias": 7, "cafe_animo": 30, "rumor_calle_pct": 25,
    "hierbas_minutos": 60, "hierbas_hallazgos": 3, "hierbas_raras_pct": 15, "aprender_minutos": 120, "preparar_minutos": 30,
    "suaves_pct": 50, "ultima_hora_salud": 8, "vision_metros": 70, "vision_cada": 6, "premonicion_metros": 60, "premonicion_cada": 20,
    "aniversario_dias": 30, "reconoce_pct": 20, "amistad_final": 25, "prestigio_final": 6, "muelle_dias": 3, "muelle_max": 12,
}, {
    "frases_primera": [tr("La puerta se abre antes de que llames. «Me llamo Marli. Siéntate, que el monte cansa.»")],
    "frases_saludo": [tr("Marli levanta la vista del caldero. «Pasa. El café está hecho.»")],
    "frases_saludo_tormenta": [tr("Antes de que digas nada, Marli abre la puerta con un candil en la mano. «Sabía que vendrías esta noche.»")],
    "frases_saludo_madrugada": [tr("Marli está despierta, sentada junto a la ventana. «A estas horas el monte suena raro. Escucha.»")],
    "frases_despedida": [tr("Marli te acompaña hasta la puerta. «Vuelve cuando el cuerpo te lo pida.»")],
    "frases_charla": [tr("«Tengo un secreto por cada frasco de esa estantería.»")],
    "frases_sin_dinero": [tr("«Eso cuesta {euros}, y no los llevas.»")],
    "frases_consulta_hecha": [tr("«Hoy ya te he mirado por dentro. Mañana, si quieres, más.»")],
    "frases_gratis": [tr("«A ti ya no te cobro.»")],
    "frases_lectura_nada": [tr("«Hoy no veo nada que no sepas ya.»")],
    "frases_sueno_sin": [tr("«No me traes ningún sueño.»")],
    "frases_sueno_intro": [tr("Le cuentas a Marli lo que soñaste: {sueno}.")],
    "frases_proteccion_dada": [tr("Marli te pasa el frasco. «{nombre}. Nada protege del todo.»")],
    "frases_proteccion_fin": [tr("Se te pasa {nombre}.")],
    "frases_espera": [tr("«{nombre} no se repite tan pronto. Vuelve dentro de {dias} días.»")],
    "frases_falta_amistad": [tr("«Eso no se lo doy a cualquiera.»")],
    "frases_faltan_ingredientes": [tr("«Para eso me hace falta {faltan}.»")],
    "frases_regalo_gusta": [tr("«Esto sirve. Gracias.»")],
    "frases_regalo_paga": [tr("«Toma {euros}, y no me lo discutas.»")],
    "frases_hierbas_nada": [tr("Vuelves del monte con las manos vacías.")],
    "frases_hierbas": [tr("Vuelves del monte con {lista}.")],
    "frases_aprender": [tr("Marli te enseña {nombre}.")],
    "frases_preparar": [tr("Preparas {nombre}.")],
    "frases_coqueteo_bien": [tr("Marli se ríe. «Tienes descaro. Me gusta.»")],
    "frases_coqueteo_pronto": [tr("«Vas muy deprisa para lo poco que nos conocemos.»")],
    "frases_noche": [tr("Esa noche no bajas al pueblo.")],
    "frases_llamada_noche": [tr("Te llama Marli: «No podía dormir y me he acordado de ti.»")],
    "frases_llamada_cafe": [tr("Te llama Marli: «Hace tiempo que no hablamos. Ven a visitarme. He preparado café para los dos.»")],
    "frases_llamada_tu": [tr("Marli contesta al tercer tono. «Sabía que eras tú.»")],
    "frases_premonicion": [tr("Un escalofrío te recorre la nuca. Algo viene hacia ti.")],
    "frases_vision": [tr("La Visión Oculta te deja oír a quien se esconde: {n} cerca.")],
    "frases_ultima_hora": [tr("Vuelves a respirar. Estás muy mal herid[o|a]: ve a un hospital cuanto antes.")],
    "frases_boda": [tr("En la última fila de tu boda está Marli.")],
    "frases_reconoce": [tr("Un niño se te queda mirando en la calle. «Es [él|ella], mamá.»")],
    "frases_aniversario": [tr("Te llama Marli: «Hoy hace un mes de aquella madrugada. Gracias.»")],
    "frases_rumor_calle": [tr("Al pasar oyes a dos vecinos: «{rumor}»")],
    "frases_rumor_taberna": [tr("Bajando la voz, te cuentan: «{rumor}»")],
    "frases_rumor_nada": [tr("Nadie te cuenta nada nuevo de la mujer del monte.")],
    "frases_aclara_cierto": [tr("«Eso es verdad.» {aclaracion}")],
    "frases_aclara_falso": [tr("«Mentira.» {aclaracion}")],
    "frases_aclara_medias": [tr("«Algo hay, pero no como lo cuentan.» {aclaracion}")],
    "frases_amanecer": [tr("Al otro lado de la ventana algo suena tres veces.")],
    "frases_alojada": [tr("Marli sigue en tu casa mientras abajo se calman las cosas.")],
    "frases_conocida_lejos": [tr("Hay una mujer en el monte de Fuentefría a la que unos buscan a escondidas y otros llaman bruja.")],
    "frases_muelle": [tr("Te vibra el móvil: algo nuevo en El Muelle. Lo lees en el móvil, en la red social.")],
    "frases_historia_sigue": [tr("Han pasado los días que hacían falta. Nueva misión disponible: {titulo}, en {lugar}.")],
}, cero=("amistad_visita", "amistad_charla", "amistad_consulta", "consulta_precio", "interpretar_precio", "consejo_precio", "historia_amistad",
         "coqueteo_amistad", "llamada_noche_pct", "rumor_calle_pct", "hierbas_raras_pct", "reconoce_pct", "amistad_final", "prestigio_final",
         "amistad_conocer", "suaves_pct"))


# ====================================================================== los datos
def lista(p, clave):
    v = (getattr(p, "datos", None) or {}).get(clave)
    return [x for x in v if isinstance(x, dict) and x.get("id")] if isinstance(v, list) else []


def ficha(p, clave, ident):
    return next((x for x in lista(p, clave) if x["id"] == ident), None)


def num(x, serie=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return serie


# ====================================================================== las opciones
def activo(p):
    """¿Está Marli en esta partida? Con su opción y sin conexión: en un servidor no existe."""
    return bool(p.cfg["marli"]) and not getattr(p, "en_servidor", False) and contenido.permite(p, "marli")


def historia_activa(p):
    """¿Se puede jugar «El secreto de los niños desaparecidos»? Con Marli y con su opción aparte."""
    return activo(p) and bool(p.cfg["historias_delicadas"]) and contenido.permite(p, "desaparecidos")


def _puede_historia(p, v):
    st = p.j.marli
    return historia_activa(p) and st.amistad >= AJ("historia_amistad") and not (st.historia or {}).get("saltada")


honrado.REQUISITOS_VIDA["marli_historia"] = (
    _puede_historia,
    lambda p, v: tr("conocer a Marli, la curandera de Fuentefría, tenerle algo de confianza y la opción «Historias con temas delicados» encendida"))


def ids_historia(p):
    """Las misiones de «El secreto de los niños desaparecidos»: las que piden poder jugar la historia de Marli."""
    return [m["id"] for m in (p.datos or {}).get("misiones", []) if isinstance(m.get("requiere_vida"), dict) and "marli_historia" in m["requiere_vida"]]


def dias_desde_la_ultima(p):
    """Los días desde que acabaste la última misión de la historia; None si aún no has hecho ninguna. Lo que se acaba de
    completar y aún no está apuntado (Marli._apuntar_hechas lo apunta en el siguiente rato) es de hoy."""
    ids = set(ids_historia(p))
    ultima = next((m for m in reversed(p.completadas) if m in ids), None)
    if ultima is None:
        return None
    hechas = (p.j.marli.historia or {}).get("hechas") or {}
    return p.dia - int(num(hechas.get(ultima), p.dia))


def _espera_cumplida(p, v):
    """«Durante días...», «unos días después»: la misión espera esos días desde la anterior, si la opción marli_reloj deja."""
    if p.cfg["marli_reloj"] == "no":
        return True
    n = dias_desde_la_ultima(p)
    return n is None or n >= int(v)


honrado.REQUISITOS_VIDA["marli_dias"] = (
    _espera_cumplida,
    lambda p, v: tr("que pasen {n} días desde lo último de la historia de Marli; faltan {faltan}").format(
        n=int(v), faltan=max(1, int(v) - int(dias_desde_la_ultima(p) or 0))))


def opciones(lista_p, si_no, D):
    """Las opciones de Marli y de su historia, en Vida, reputación y consecuencias (menus_opciones.py)."""
    dep = D("marli")
    return [
        si_no("marli", tr("Marli, la curandera de Fuentefría"),
              tr("Con sí, que es lo de serie, en lo alto del monte de Fuentefría vive Marli, una curandera a la que unos buscan a escondidas y otros llaman bruja. "
                 "En su cabaña te hace consultas (te lee a ti, te interpreta los sueños de tu diario, te aconseja), te vende protecciones, te compra minerales, "
                 "piedras, plantas y objetos antiguos y, con amistad, te enseña a preparar pociones y amuletos. Nunca queda claro si lo suyo funciona. "
                 "Solo jugando sin conexión. Con no, la cabaña está vacía y no se oye hablar de ella.")),
        lista_p("marli_protecciones", tr("Las protecciones de Marli"),
                {"normal": tr("normales"), "suaves": tr("suaves"), "no": tr("no")},
                tr("Sus siete protecciones: el velo que hace que te vean más tarde, el instinto que hace que te acierten menos, la premonición que avisa antes de "
                   "un ataque, la protección de última hora que te salva una vez de morir, los caminos abiertos con algo más de suerte, la visión oculta que te deja "
                   "oír a enemigos escondidos y el guardián del hogar con menos desgracias en casa. Cada una dura un rato, tarda días en volver y pide amistad e "
                   "ingredientes. Con normales, que es lo de serie, se notan; con suaves, la mitad; con no, Marli no las da y los amuletos no hacen nada."), depende=dep),
        si_no("marli_llamadas", tr("Marli te llama"),
              tr("Con sí, que es lo de serie, Marli te llama de vez en cuando: alguna noche, para invitarte a café si hace mucho que no vas o te ve mal, "
                 "y en el aniversario de su historia. Con no, solo hablas con ella si la llamas tú o vas a verla."), depende=dep),
        si_no("marli_rumores", tr("Rumores sobre Marli"),
              tr("Con sí, que es lo de serie, se oye hablar de ella en las tabernas, por la calle en Fuentefría y en El Muelle. Al principio no sabes si son verdad: "
                 "ella te los aclara en una consulta. Con no, nadie habla de ella."), depende=dep),
        si_no("marli_coqueteo", tr("Coquetear con Marli"),
              tr("Con sí, que es lo de serie, si te atraen las mujeres (Opciones, Contenido para adultos, Me atraen) y tienes la vida sentimental, puedes "
                 "coquetear con Marli cuando os conocéis lo bastante. Es adulta y decide ella: con prisas, te frena. Con el contenido para adultos, "
                 "con mucha confianza, alguna noche no bajas al pueblo, contado con un fundido. Con no, vuestra relación es de amistad."), depende=dep),
        lista_p("marli_reloj", tr("El reloj en la historia de Marli"),
                {"agenda": tr("sí, salvo si choca con tu agenda"), "siempre": tr("siempre"), "no": tr("no")},
                tr("Cuando «El secreto de los niños desaparecidos» cuenta que pasan unas horas, el reloj del juego también las pasa: esperas a que "
                   "anochezca, duermes de verdad para tener el sueño (con hambre, sed y cansancio, como al dormir), el rescate gasta los minutos que dura "
                   "y, cuando dice que pasan días, la misión siguiente espera esos días. Con sí, salvo si choca con tu agenda, que es lo de serie, el reloj no salta "
                   "por encima de una quedada, tu boda, tu juicio, un pedido o un recordatorio tuyo: te lo dice y sigue la historia sin adelantarlo. "
                   "Con siempre, salta aunque te pierdas algo. Con no, el reloj no se mueve por la historia y no hay que esperar entre misiones."), depende=dep),
        si_no("historias_delicadas", tr("Historias con temas delicados: desapariciones y trata"),
              tr("Con sí, que es lo de serie, se puede jugar la historia de Marli «El secreto de los niños desaparecidos»: siete misiones sobre la desaparición de "
                 "niños y la trata de personas en Fuentefría, contadas como una investigación y un rescate, sin violencia contra los niños en escena ni nada explícito. "
                 "Antes de empezar se dice de qué trata y se puede dejar para otro momento. Con no, la historia no aparece; Marli sigue estando."), depende=dep),
    ]


# ====================================================================== lo que se dice de tu vida
def _pareja(p):
    j = p.j
    pers = p.persona_social(j.pareja) if j.pareja else None
    return (pers or {}).get("nombre", "")


def _ex(p):
    rel = p.j.relaciones if isinstance(p.j.relaciones, dict) else {}
    for pid, r in sorted(rel.items()):
        if isinstance(r, dict) and r.get("estado") == "ex":
            pers = p.persona_social(pid)
            if pers and pers.get("nombre"):
                return pers["nombre"]
    return ""


def _hijo(p):
    f = p.j.familia if isinstance(getattr(p.j, "familia", None), dict) else {}
    hijos = [h for h in (f.get("hijos") or []) if isinstance(h, dict) and h.get("nombre")]
    return hijos[0]["nombre"] if hijos else ""


def _decision(p):
    dec = [d for d in (getattr(p, "decisiones", None) or {}).values() if isinstance(d, dict) and d.get("texto")]
    return dec[-1]["texto"] if dec else ""


def _secuestro(p):
    fp = getattr(p.j, "familia_peligro", None)
    return isinstance(fp, dict) and bool(fp.get("secuestro"))


def _enemigos(p):
    """Rivales que te la tienen jurada (rivales.py) o una banda que va a por ti."""
    return bool(p.rv_lista()) or any(num(v) <= -30 for v in (p.j.rep_bandas or {}).values())


def cumple(p, cuando):
    """¿Se cumple esto de tu vida ahora? Para las lecturas, los consejos y los comentarios de la historia."""
    j = p.j
    total = j.dinero + j.banco
    return {
        "siempre": lambda: True,
        "pareja": lambda: bool(_pareja(p)),
        "sin_pareja": lambda: not j.pareja,
        "ex": lambda: bool(_ex(p)),
        "hijos": lambda: bool(_hijo(p)),
        "secuestro": lambda: _secuestro(p),
        "banda": lambda: int(j.banda or 0) > 0,
        "policia": lambda: bool(p.es_agente()),
        "buscado": lambda: int(j.estrellas or 0) > 0,
        "enemigos": lambda: _enemigos(p),
        "decision": lambda: bool(_decision(p)),
        "rico": lambda: total >= 50000,
        "pobre": lambda: total < 300,
        "animo_bajo": lambda: j.animo < 35,
        "fama_alta": lambda: j.reputacion >= 50 or j.ciudadania >= 60,
    }.get(cuando, lambda: False)()


def huecos(p, texto):
    """Rellena los huecos de lo que dice Marli de tu vida, y el género del protagonista."""
    for k, f in (("{pareja}", _pareja), ("{ex}", _ex), ("{hijo}", _hijo), ("{decision}", _decision)):
        if k in texto:
            texto = texto.replace(k, f(p) or tr("alguien"))
    if "{nombre}" in texto:
        texto = texto.replace("{nombre}", p.j.nombre)
    return quien_es(texto)


def voz(p, clave, k, n, texto):
    """La grabación de una frase de Marli que no es de una misión (data/voces/marli_<idioma>), o None: la dice el lector.
    Se llama mrl_<clave>_<k>_<n>, como en voces.py, y @m si a una protagonista se le dice distinto."""
    if not p.cfg["voces_grabadas"] or "{" in texto:
        return None
    forma = "@m" if "[" in texto and p.j.genero == "m" else ""
    return voces.buscar("mrl_" + clave, k, n, forma) or (voces.buscar("mrl_" + clave, k, n) if forma else None)


def decir_marli(p, clave, k=None, rng=random, **kw):
    """Dice una frase de una lista de los ajustes, con su grabación si la hay. Devuelve el texto."""
    frases = AJ.lista(clave)
    if not frases:
        return ""
    k = rng.randrange(len(frases)) if k is None else min(k, len(frases) - 1)
    crudo = frases[k]
    texto = crudo
    for a, b in kw.items():
        texto = texto.replace("{" + a + "}", str(b))
    texto = huecos(p, texto)
    grab = voz(p, clave.removeprefix("frases_"), k, 0, crudo) if not kw else None
    if grab:
        p.app.abrir(Dialogo(p.app, [(tr("Narrador"), texto)], voces=[grab]))
    else:
        p.decir(texto, True)
    return texto


# ====================================================================== el subsistema
@registrar
class Marli(Subsistema):
    nombre = "marli"

    def __init__(self, p):
        super().__init__(p)
        self._t_vision = 0.0
        self._t_premonicion = 0.0
        self._avisados = set()
        self._contados = set()
        self._llamada_hoy = None              # (día, hora) de la llamada de esta noche, si toca
        self._minuto = 0.0
        self._n_hechas = None                 # cuántas misiones completadas había la última vez que se miró

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.marli

    def activo(self):
        return activo(self.p)

    def ahora(self):
        return int(self.p.dia) * 1440 + float(self.p.reloj)

    def es_suyo(self, l):
        return l is not None and getattr(l, "id", None) == LUGAR

    # ------------------------------------------------------------------ las protecciones
    def fuerza(self):
        return self.p.cfg["marli_protecciones"] if self.activo() else "no"

    def activa(self, ident):
        if self.fuerza() == "no":
            return False
        return num((self.st.activas or {}).get(ident), -1) > self.ahora()

    def efecto(self, ident):
        """El efecto de una protección (un factor), suavizado con la opción; 1 si no está puesta."""
        if not self.activa(ident):
            return 1.0
        f = num((ficha(self.p, "marli_protecciones", ident) or {}).get("efecto"), 1.0)
        if self.fuerza() == "suaves":
            f = 1.0 + (f - 1.0) * AJ("suaves_pct") / 100.0
        return f

    def deteccion(self):
        """Por cuánto se multiplica la distancia a la que te notan (El Velo de las Sombras)."""
        return self.efecto("velo")

    def esquiva(self):
        """Por cuánto se multiplica la probabilidad de que te acierten (El Instinto del Superviviente)."""
        return self.efecto("instinto")

    def suerte(self):
        """Por cuánto se multiplica la suerte, sin garantizar nada (Los Caminos Abiertos)."""
        return self.efecto("caminos")

    def hogar(self):
        """Por cuánto se multiplican las desgracias en casa y con los tuyos (El Guardián del Hogar)."""
        return self.efecto("guardian")

    def activar(self, ident, minutos, avisar=True):
        pr = ficha(self.p, "marli_protecciones", ident) or {}
        st = self.st
        st.activas = dict(st.activas or {})
        st.activas[ident] = max(num(st.activas.get(ident), 0), self.ahora() + max(1.0, num(minutos, 60)))
        if avisar and pr.get("sonido"):
            self.p.app.son(pr["sonido"])

    def quedan_minutos(self, ident):
        return max(0, int(num((self.st.activas or {}).get(ident), 0) - self.ahora()))

    def salvar_de_la_muerte(self):
        """La Protección de Última Hora: una vez, un golpe que mata te deja con muy poca salud. True si te ha salvado."""
        p = self.p
        if getattr(p, "transicion", False) or not self.activa("ultima_hora"):
            return False
        st = self.st
        st.activas = {k: v for k, v in (st.activas or {}).items() if k != "ultima_hora"}
        p.j.salud = max(1.0, min(p.j.salud_max, AJ("ultima_hora_salud")))
        p.app.son("sueno_sobresalto")
        texto = quien_es(AJ.frase("frases_ultima_hora"))
        h = p.fam_hospital_cercano()
        if h is not None:
            p.fijar_gps(h.x, h.y, h.nombre, callar=True)
            texto += " " + tr("El GPS te lleva a {lugar}.").format(lugar=h.nombre)
        p.decir(texto, True)
        return True

    # ------------------------------------------------------------------ el reloj
    def _al_tiempo(self, minutos, dt):
        if not self.activo():
            return
        self._apuntar_hechas()
        self._caducar()
        if self.activa("vision"):
            self._t_vision -= dt
            if self._t_vision <= 0:
                self._t_vision = AJ("vision_cada")
                self._vision()
        if self.activa("premonicion"):
            self._t_premonicion -= dt
            self._premonicion()
        self._minuto += minutos
        if self._minuto >= 10:                   # lo de cada rato: la llamada de la noche y el rumor de la calle
            self._minuto = 0.0
            self._cada_rato()

    def _apuntar_hechas(self):
        """El día en que acabas cada misión de la historia (j.marli.historia["hechas"]), para las esperas entre misiones. Las
        que ya estaban hechas al cargar una partida de antes no hacen esperar."""
        p = self.p
        n = len(p.completadas)
        if n == self._n_hechas:
            return
        primera = self._n_hechas is None
        self._n_hechas = n
        st = self.st
        h = st.historia if isinstance(st.historia, dict) else {}
        hechas = dict(h.get("hechas") or {})
        nuevas = [m for m in ids_historia(p) if m in p.completadas and m not in hechas]
        if not nuevas:
            return
        for m in nuevas:
            hechas[m] = -100000 if primera else p.dia
        h["hechas"] = hechas
        ya = [m["id"] for m in p.misiones_disponibles() if m["id"] in ids_historia(p)]      # las que ya se han anunciado al completar
        h["avisadas"] = list(dict.fromkeys(list(h.get("avisadas") or []) + ya))
        st.historia = h

    def _avisar_siguiente(self):
        """Cuando acaba la espera de una misión de la historia, se dice que ya está, como al completar la anterior."""
        p = self.p
        h = self.st.historia if isinstance(self.st.historia, dict) else {}
        avisadas = list(h.get("avisadas") or [])
        for m in p.misiones_disponibles():
            if m["id"] in avisadas or "marli_dias" not in (m.get("requiere_vida") or {}):
                continue
            h["avisadas"] = avisadas + [m["id"]]
            self.st.historia = h
            l = p.lugares.get(m["lugar"])
            p.son("notificacion", cat="interfaz")
            p.decir(AJ.frase("frases_historia_sigue", titulo=m.get("titulo", ""), lugar=p.nombre_lugar(l) if l is not None else ""))
            return

    def _caducar(self):
        st = self.st
        if not st.activas:
            return
        ahora = self.ahora()
        fin = [k for k, v in st.activas.items() if num(v, 0) <= ahora]
        if not fin:
            return
        st.activas = {k: v for k, v in st.activas.items() if k not in fin}
        for k in fin:
            pr = ficha(self.p, "marli_protecciones", k)
            if pr is not None and self.fuerza() != "no":
                self.p.decir(AJ.frase("frases_proteccion_fin", nombre=pr.get("nombre", k)))

    def _hostiles(self, metros):
        p = self.p
        x, y = p.pos()
        out = []
        for e in p.personas:
            if e.muerto or e.tipo in ("civil", "aliado", "perro", "policia"):
                continue
            if not (e.hostil or getattr(e, "acecha", False)):
                continue
            if e.dist(x, y) <= metros:
                out.append(e)
        return out

    def _vision(self):
        """Los enemigos escondidos cerca (los que acechan, los que aún no te han visto o no se han despertado) suenan donde están."""
        ocultos = [e for e in self._hostiles(AJ("vision_metros"))
                   if getattr(e, "acecha", False) or not e.activo or (e.tipo == "banda" and not e.avisado)]
        pr = ficha(self.p, "marli_protecciones", "vision") or {}
        for e in ocultos[:3]:
            self.p.son(pr.get("sonido") or "detector_radar", xy=(e.x, e.y), ref=6, maxd=AJ("vision_metros"), vol=0.8)
        nuevos = [e for e in ocultos if id(e) not in self._contados]
        if nuevos:
            self._contados |= {id(e) for e in nuevos}
            self.p.decir(AJ.frase("frases_vision", n=len(ocultos)))

    def _premonicion(self):
        """Un escalofrío cuando alguien que viene a por ti entra en la distancia de la premonición, antes de que ataque."""
        if self._t_premonicion > 0:
            return
        nuevos = [e for e in self._hostiles(AJ("premonicion_metros")) if id(e) not in self._avisados]
        if not nuevos:
            return
        self._avisados |= {id(e) for e in self._hostiles(AJ("premonicion_metros") * 2)}
        self._t_premonicion = AJ("premonicion_cada")
        pr = ficha(self.p, "marli_protecciones", "premonicion") or {}
        self.p.app.son(pr.get("sonido") or "sueno_giro")
        self.p.decir(AJ.frase("frases_premonicion"), True)

    def _cada_rato(self):
        p, st = self.p, self.st
        if not st.conocida or p.mision:
            return
        if historia_activa(p):
            self._avisar_siguiente()
        h = int(p.reloj // 60) % 24
        if self._llamada_hoy and self._llamada_hoy[0] == p.dia and h == self._llamada_hoy[1] and st.llamada_dia != p.dia:
            self._llamada_hoy = None
            self.llamar_ella("frases_llamada_noche")
        if (p.cfg["marli_rumores"] and p.mundo.id == "fuentefria" and st.rumor_dia != p.dia and 9 <= h <= 21
                and random.uniform(0, 100) < AJ("rumor_calle_pct") / 6.0):
            st.rumor_dia = p.dia
            r = self.rumor_nuevo("calle")
            if r is not None:
                p.son("murmullo", cat="ambiente", vol=0.5)
                p.decir(AJ.frase("frases_rumor_calle", rumor=r["texto"]))

    def _al_dia(self, dia):
        p, st = self.p, self.st
        if not self.activo() or not st.conocida or p.mision:      # en mitad de una misión no llama: ya lo hará otro día
            return
        bodas = int((p.j.stats or {}).get("bodas", 0))
        if bodas > int(st.bodas or 0):
            if st.amistad >= 40:
                p.decir(quien_es(AJ.frase("frases_boda")))
                st.amistad = min(100, st.amistad + 2)
            st.bodas = bodas
        h = st.historia if isinstance(st.historia, dict) else {}
        if not p.cfg["marli_llamadas"]:
            return
        if h.get("aniversario") == dia:
            self.llamar_ella("frases_aniversario")
            return
        lejos = dia - int(st.ultima_visita) >= AJ("cafe_dias")
        if st.amistad >= 30 and (lejos or p.j.animo < AJ("cafe_animo")) and st.llamada_dia < dia - 2:
            self.llamar_ella("frases_llamada_cafe")
            return
        if st.amistad >= 20 and random.uniform(0, 100) < AJ("llamada_noche_pct"):
            self._llamada_hoy = (dia, random.choice((22, 23, 0, 1)))
        if h.get("fin") is not None and not h.get("reconocida") and p.mundo.id == "fuentefria" and random.uniform(0, 100) < AJ("reconoce_pct"):
            h["reconocida"] = dia
            st.historia = h
            p.decir(quien_es(AJ.frase("frases_reconoce")))

    def llamar_ella(self, clave):
        """Marli te llama: suena el móvil y se oye lo que dice (y queda en las notificaciones del móvil)."""
        p = self.p
        if p.sis.movil.sin_bateria() or not p.sis.movil.cobertura():
            return False
        self.st.llamada_dia = p.dia
        p.son("movil", cat="interfaz", vol=0.7)
        decir_marli(p, clave)
        return True

    # ------------------------------------------------------------------ los rumores
    def fase(self):
        hechas = set(self.p.completadas)
        if "mrl5" in hechas:
            return "despues"
        if "mrl2" in hechas:
            return "turba"
        return "siempre"

    def rumores(self, donde):
        fase = self.fase()
        return [r for r in lista(self.p, "marli_rumores")
                if r.get("donde", "todos") in ("todos", donde) and r.get("fase", "siempre") in ("siempre", fase) and r.get("texto")]

    def rumor_nuevo(self, donde, rng=random):
        """Un rumor que aún no has oído (o uno cualquiera si ya los has oído todos), y queda como oído."""
        if not (self.activo() and self.p.cfg["marli_rumores"]):
            return None
        todos = self.rumores(donde)
        if not todos:
            return None
        nuevos = [r for r in todos if r["id"] not in (self.st.oidos or [])]
        r = rng.choice(nuevos or todos)
        if r["id"] not in (self.st.oidos or []):
            self.st.oidos = list(self.st.oidos or []) + [r["id"]]
        return r

    def muro(self, rng):
        """Lo que se dice de Marli en El Muelle hoy (vida_protagonista.vp_muro)."""
        if not (self.activo() and self.p.cfg["marli_rumores"]):
            return []
        r = self.rumor_nuevo("muelle", rng=rng)
        out = [r["texto"]] if r else []
        h = self.st.historia if isinstance(self.st.historia, dict) else {}
        if h.get("alojada") and "mrl5" not in self.p.completadas:
            out.append(AJ.frase("frases_alojada", rng=rng))
        return out

    def muro_historia(self):
        """Lo que la historia ha publicado en El Muelle y aún se lee estos días (vida_protagonista.vp_muro): arriba del todo."""
        if not self.activo():
            return []
        h = self.st.historia if isinstance(self.st.historia, dict) else {}
        d = self.p.dia
        pubs = [x for x in (h.get("muelle") or []) if isinstance(x, dict) and int(num(x.get("dia"), d + 1)) <= d <= int(num(x.get("hasta"), -1))]
        return [tr("{autor}: {texto}").format(autor=x.get("autor", ""), texto=x.get("texto", "")) for x in reversed(pubs)]

    def opciones_lugar(self, l):
        """En las tabernas y los bares, preguntar por la mujer del monte (golpes_oficios.con_lugar)."""
        if l is None or getattr(l, "tipo", "") not in ("taberna", "bar") or not (self.activo() and self.p.cfg["marli_rumores"]):
            return []
        return [Opcion(tr("Preguntar por la mujer del monte de Fuentefría"), self._rumor_taberna,
                       ayuda=tr("Te cuentan lo que se dice de Marli, la curandera. Puede ser verdad o no: ella te lo aclara en una consulta."))]

    def _rumor_taberna(self):
        p = self.p
        r = self.rumor_nuevo("taberna")
        p.son("murmullo", cat="interfaz", vol=0.5)
        p.app.decir(AJ.frase("frases_rumor_taberna", rumor=r["texto"]) if r else AJ.frase("frases_rumor_nada"), True)

    # ------------------------------------------------------------------ lo de fuera de la cabaña
    def opciones_movil(self, Opcion_=Opcion):
        if not (self.activo() and self.st.conocida):
            return []
        return [Opcion_(tr("Marli, la curandera"), lambda: marli_menus.menu_movil(self.p),
                       ayuda=tr("Llamarla, tus protecciones puestas, tus preparados y lo que has oído decir de ella."))]

    def menu_lugar(self, p, l):
        return marli_menus.menu_lugar(p, l)

    def paso(self, paso, ms, seguir):
        """Un paso «dar» de una misión con la clave «marli»: una escena de la historia (marli_historia.py). True si la
        escena se ha abierto y llamará a seguir() al acabar; False si la misión sigue sola."""
        return marli_historia.escena(self.p, str(paso.get("marli") or ""), ms, seguir)
