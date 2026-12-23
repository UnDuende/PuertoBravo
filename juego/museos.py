"""Los museos y el cementerio (versión 1.8.1): el Museo del Mar y el Museo de la Ciencia, que ya estaban en el mapa, se
visitan; se trabaja en ellos de conservador; y en el Cementerio de la Alameda está la tumba del padre de Dani.

- Visitar con la audioguía: sala por sala, con su sonido, eliges qué pieza escuchar (piezas_museo, en los datos). En la
  sala del pirata Tuerto, tres piezas guardan pistas del tesoro de Isla Tortuga: con las tres, al buscar con el detector
  en la Cala del Tuerto sale el sextante del pirata, que el museo quiere. No toca la historia del mar: el cofre de la
  cueva es de la misión del tesoro, y si lo donaste, está en su vitrina con tu nombre.
- El planetario del Museo de la Ciencia, a sus horas. Y la visita con tu pareja o con quien vaya contigo, como una cita
  (encuentros.py): al acabar cuenta como una cita de verdad.
- El oficio de conservador es un contrato fijo más (empleos_fijos, «museos»; honrado.py): ayudante, conservador,
  conservador jefe y director, con su nómina, sus evaluaciones y sus ascensos. Los turnos son visitas guiadas a grupos,
  turnos de conservación y guardias de noche; desde conservador, las exposiciones temporales y la tasación de lo que
  traen a vender. Lo que encuentras buceando se dona o se vende al museo. Y el lado oscuro: un golpe con ayuda de dentro.
- El cementerio: la tumba del padre, las flores, hablarle y sus recuerdos (recuerdos_padre), que se desbloquean según
  avanza la historia principal. Se leen por el lector; cada uno puede llevar su voz grabada (campo «voz»), y sin ella va igual.

Todo se apaga con la opción «Los museos y el cementerio»; entonces son monumentos, como antes. En un servidor en línea
se visitan los museos y el cementerio sin pagar, y abren a cualquier hora. En uno que lleva la ciudad (1.8.1 o
posterior) se trabaja de conservador como sin conexión: el contrato lo apunta el servidor, que cuenta los turnos y paga
la nómina; lo que se vende al museo y la prima de una exposición son encargos que el servidor reconoce con su tope, y
las propinas cuentan como lo que ganas por tu cuenta. De noche, la guardia. Lo que no hay en ningún servidor es el golpe
con ayuda de dentro: su botín no se puede justificar. En un servidor anterior no hay trabajo, ni compras, ni golpe.
Los datos están en museos.json; las pantallas, en menus_museo.py.
"""
from .i18n import tr
import random

from .ajustes import Ajustes

EMPLEO = "museos"                  # el contrato fijo de los museos, en empleos_fijos (vida.json)

AJ = Ajustes("vida_museos", {
    # horario y visita
    "entrada": 6, "abre": 10, "cierra": 20, "seg_corto": 3, "seg_medio": 6, "seg_largo": 9,
    "visita_horas": 1.5, "visita_animo": 5, "planetario_precio": 4, "planetario_horas": 0.75, "planetario_animo": 6, "cita_afinidad": 4,
    # el trabajo
    "turno_horas": 3, "propina_max": 4, "fama_inicial": 50, "fama_visita": 1, "fama_expo": 6,
    "humedad_min": 45, "humedad_max": 60, "temp_min": 18, "temp_max": 22,
    "expo_dias_min": 2, "expo_dias_max": 7, "expo_publico": 60, "expo_prima": 150,
    "tasar_falso_pct": 40, "tasar_engano_pct": 20, "donar_prestigio": 3,
    "ladron_pct": 40, "guardia_dano": 20, "guardia_desde": 22, "guardia_hasta": 6,
    # el golpe desde dentro
    "golpe_fama": 25, "golpe_parte": 40, "golpe_pillado_pct": 35, "golpe_puntos": 4,
}, {
    "frases_entrar": [tr("Cruzas la puerta de {museo}. Dentro, el aire fresco de las salas, pasos que suenan lejos y alguien que habla bajito.")],
    "frases_cerrado": [tr("{museo} está cerrado a estas horas. Abre a las {abre}.")],
    "frases_descanso": [tr("Hoy, {dia}, {museo} cierra por descanso.")],
    "frases_audioguia": [tr("Te dan una audioguía y unos auriculares. Una voz amable te da la bienvenida a {museo}.")],
    "frases_fin_visita": [tr("Devuelves la audioguía en la entrada. Sales con la cabeza llena de historias.")],
    "frases_pista": [tr("Apuntas en el móvil lo que acabas de oír: puede ser una pista del tesoro del Tuerto.")],
    "frases_pistas_todas": [tr("Con las pistas del Tuerto juntas, todo apunta a la Cala del Tuerto, en Isla Tortuga. Allí, con el detector de metales.")],
    "frases_tesoro": [tr("Dos palmos bajo la arena, junto a un pozo seco, el detector se vuelve loco: ¡el sextante del pirata Tuerto! Al museo le encantaría tenerlo.")],
    "frases_planetario": [tr("Se apagan las luces de la cúpula. Te recuestas en la butaca y la voz del planetario empieza a hablar.")],
    "frases_planetario_fin": [tr("Se encienden las luces poco a poco. La gente aplaude sin saber muy bien a quién.")],
    "frases_cita": [tr("{n} se para delante de {pieza} y te dice al oído: «Esto me lo imaginaba más grande»."),
                    tr("{n} se ríe bajito y te coge la mano en la sala más oscura."),
                    tr("{n} lee la cartela de {pieza} en voz alta, con voz de locutor, y os entra la risa.")],
    "frases_grupo_fin": [tr("El grupo se despide en la puerta. Nota de la visita: {nota} de cien.")],
    "frases_propinas": [tr("Algunos te dejan propina al salir: {euros} euros.")],
    "frases_respuesta_bien": [tr("Respondes con seguridad y el grupo asiente.")],
    "frases_respuesta_mal": [tr("Alguien del grupo frunce el ceño: eso no era así.")],
    "frases_respuesta_consulta": [tr("«Buena pregunta: lo consulto y os lo digo a la salida». Queda bien, aunque no tanto como saberlo.")],
    "frases_pieza_llega": [tr("Llega una caja del almacén con {pieza}. Hay que ver cómo viene y darle su sitio.")],
    "frases_clima": [tr("El higrómetro de {sala} marca {humedad} por ciento de humedad y {temp} grados.")],
    "frases_dano": [tr("La vitrina de {sala} tiene una grieta en una esquina."), tr("Una pieza de {sala} tiene una mancha de óxido que ayer no estaba."),
                    tr("Hay una gotera encima de una vitrina de {sala}.")],
    "frases_turno_fin": [tr("Terminas el turno. Tu jefe lo revisará: {nota} de cien.")],
    "frases_guardia": [tr("Cierras la puerta por dentro. El museo a oscuras es otro: cada crujido parece un paso.")],
    "frases_ruido": [tr("Un ruido en {sala}: algo de metal, y un cristal que vibra.")],
    "frases_guardia_tranquila": [tr("La noche pasa sin más ruido que el de tus pasos y el zumbido de las vitrinas.")],
    "frases_policia": [tr("Llegan dos patrullas en tres minutos. Sacan a un hombre de {sala} con las manos a la espalda.")],
    "frases_ladron_huye": [tr("Enciendes la linterna y gritas. Una sombra sale corriendo por la ventana del patio y se deja la bolsa.")],
    "frases_ladron_golpea": [tr("La sombra se te echa encima, te empuja contra una vitrina y huye con {pieza}.")],
    "frases_ladron_roba": [tr("Por la mañana falta {pieza}. La ventana del patio está forzada.")],
    "frases_expo_fijada": [tr("La exposición «{titulo}» se inaugura el {dia}. Las piezas ya van camino de sus vitrinas.")],
    "frases_expo_inaugura": [tr("{director} corta la cinta. Han venido {gente} personas a la inauguración de «{titulo}».")],
    "frases_expo_buena": [tr("«{titulo}» es un éxito: sale en el periódico y el museo gana fama. Tu prima: {euros} euros.")],
    "frases_expo_mala": [tr("«{titulo}» pasa sin pena ni gloria: pocas visitas y alguna crítica.")],
    "vendedores": [tr("Un pescador jubilado"), tr("Una chica con una mochila de buceo"), tr("Un anticuario de San Lucero"), tr("Un señor de gafas oscuras que no dice su nombre")],
    "frases_vendedor": [tr("{vendedor} deja sobre la mesa {objeto} y pide {euros} euros por él.")],
    "pistas_autentico": [tr("Pesa lo que tiene que pesar: el metal es macizo."), tr("La pátina es irregular, de muchos años de mar."),
                         tr("Las marcas del taller son de la época, gastadas por el uso.")],
    "pistas_falso": [tr("Pesa poco para lo que dice ser: por dentro está hueco."), tr("La pátina es igual por todas partes, como si la hubieran pintado."),
                     tr("Las marcas están demasiado nítidas, sin ningún desgaste.")],
    "frases_tasar_bien": [tr("El laboratorio te da la razón. Tu jefe toma nota.")],
    "frases_tasar_mal": [tr("El laboratorio dice lo contrario. Tu jefe no está nada contento.")],
    "frases_donas": [tr("Entregas {objeto} al museo. Irá a {sala}, con una cartela que lleva tu nombre.")],
    "frases_vendes": [tr("El museo te compra {objeto} por {euros} euros. Irá a {sala}.")],
    "frases_tasador": [tr("En el patio te espera el Tasador, un hombre de voz suave que compra lo que no se puede vender: «Usted conoce las alarmas. Yo conozco a los compradores»."
                          )],
    "frases_golpe_noche": [tr("Las tres de la madrugada. El museo está a oscuras y el coche del Tasador espera con el motor apagado.")],
    "frases_golpe_bien": [tr("{pieza} sale por la puerta del patio envuelta en una manta. Tu parte: {euros} euros, en billetes que no puedes justificar.")],
    "frases_golpe_alarma": [tr("¡Salta la alarma! Alguien no ha hecho bien su parte. El Tasador arranca sin esperar a nadie.")],
    "frases_golpe_pillado": [tr("La policía repasa quién tenía las llaves y los códigos. Las preguntas acaban en ti.")],
    "frases_golpe_limpio": [tr("La policía habla de profesionales. Nadie mira hacia ti, de momento.")],
}, cero=("entrada", "visita_animo", "planetario_precio", "planetario_animo", "cita_afinidad", "propina_max", "fama_visita", "fama_expo", "expo_prima",
         "tasar_falso_pct", "tasar_engano_pct", "donar_prestigio", "ladron_pct", "guardia_dano", "guardia_hasta", "golpe_fama", "golpe_pillado_pct", "abre"))

CEM = Ajustes("cementerio", {
    "abre": 8, "cierra": 20, "flores_precio": 8, "flores_animo": 6, "tumba_animo": 4, "tumba_horas": 0.5, "banco_animo": 3,
}, {
    "padre": [tr("Ramón {apellido}")],
    "frases_entrar": [tr("Cruzas la verja del Cementerio de la Alameda. Cipreses, grava bajo los pies y un silencio que se oye.")],
    "frases_cerrado": [tr("El Cementerio de la Alameda está cerrado. Abre a las {abre}.")],
    "frases_tumba": [tr("Llegas a la tumba de tu padre. En la lápida: {padre}, taxista. «Treinta años llevando a esta ciudad a casa»."
                        )],
    "frases_flores": [tr("Compras unas flores en el puesto de la puerta y se las dejas en el jarrón de la lápida.")],
    "frases_limpiar": [tr("Quitas las hojas secas y pasas un trapo por la lápida hasta que se lee bien su nombre.")],
    "frases_hablar": [tr("Le cuentas cómo te va. El viento mueve los cipreses, y es casi una respuesta."),
                      tr("Le hablas bajito, como cuando ibas delante en el taxi. Nadie te mete prisa.")],
    "frases_hablar_final": [tr("Le cuentas que Belmonte ya no manda en Puerto Bravo y que la ciudad vuelve a ser de su gente. Te parece oírle reír.")],
    "frases_recuerdo_nuevo": [tr("Hoy, delante de su tumba, te viene a la cabeza algo de tu padre que tenías olvidado.")],
    "frases_sin_recuerdo": [tr("Hoy no te viene ningún recuerdo nuevo. Ya vendrán, cuando la vida te los traiga.")],
    "frases_banco": [tr("Te sientas en el banco de piedra junto a los cipreses. Pasa un rato y te sientes más tranquil[o|a].")],
}, cero=("flores_precio", "flores_animo", "tumba_animo", "banco_animo", "abre"))

MUSEOS = []
SALAS = []
PIEZAS = []
GRUPOS = []
EXPOSICIONES = []
HALLAZGOS = []
RECUERDOS = []
_POR_LUGAR = {}
CEMENTERIOS = []
_CEM_POR_LUGAR = {}
DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
PUBLICOS = ("escolares", "turistas", "vecinos")


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def _ids(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def configurar(datos):
    from .iglesias import minutos
    MUSEOS.clear()
    _POR_LUGAR.clear()
    for d in datos.get("museos") or []:
        if not isinstance(d, dict) or not d.get("id") or not d.get("lugar"):
            continue
        m = {"id": str(d["id"]), "lugar": str(d["lugar"]), "nombre": str(d.get("nombre") or d["id"]), "director": str(d.get("director") or tr("el director")),
             "abre": int(_num(d.get("abre"), AJ("abre"))) % 24, "cierra": max(1, min(24, int(_num(d.get("cierra"), AJ("cierra"))))),
             "descanso": str(d.get("descanso") or "") if str(d.get("descanso") or "") in DIAS else "",
             "entrada": max(0, int(_num(d.get("entrada"), AJ("entrada")))), "bienvenida": str(d.get("bienvenida") or ""),
             "planetario": sorted({x for x in (minutos(h) for h in _ids(d.get("planetario"))) if x is not None}),
             "planetario_partes": _textos(d.get("planetario_partes")), "golpe_pieza": str(d.get("golpe_pieza") or ""),
             "golpe_valor": max(0, int(_num(d.get("golpe_valor"), 20000)))}
        MUSEOS.append(m)
        _POR_LUGAR[m["lugar"]] = m
    museos = {m["id"] for m in MUSEOS}
    SALAS.clear()
    for d in datos.get("salas_museo") or []:
        if isinstance(d, dict) and d.get("id") and str(d.get("museo")) in museos:
            SALAS.append({"id": str(d["id"]), "museo": str(d["museo"]), "nombre": str(d.get("nombre") or d["id"]), "intro": str(d.get("intro") or ""),
                          "sonido": str(d.get("sonido") or "")})
    salas = {s["id"] for s in SALAS}
    PIEZAS.clear()
    for d in datos.get("piezas_museo") or []:
        if isinstance(d, dict) and d.get("id") and str(d.get("sala")) in salas and d.get("texto"):
            PIEZAS.append({"id": str(d["id"]), "sala": str(d["sala"]), "nombre": str(d.get("nombre") or d["id"]), "texto": str(d["texto"]),
                           "pregunta": str(d.get("pregunta") or ""), "respuesta": str(d.get("respuesta") or ""), "pista": str(d.get("pista") or ""),
                           "sonido": str(d.get("sonido") or ""), "decision": str(d.get("decision") or ""), "delicada": bool(d.get("delicada"))})
    GRUPOS.clear()
    for d in datos.get("grupos_museo") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            GRUPOS.append({"id": str(d["id"]), "nombre": str(d["nombre"]), "llega": str(d.get("llega") or ""), "publico": d.get("publico") if d.get("publico") in PUBLICOS else "vecinos",
                           "propina": max(0.0, _num(d.get("propina"), 0)), "exigencia": max(0.0, min(100.0, _num(d.get("exigencia"), 50))),
                           "corrige": str(d.get("corrige") or ""), "n_min": max(1, int(_num(d.get("n_min"), 8))), "n_max": max(1, int(_num(d.get("n_max"), 20)))})
    EXPOSICIONES.clear()
    for d in datos.get("exposiciones_museo") or []:
        if isinstance(d, dict) and d.get("id") and d.get("titulo") and str(d.get("museo")) in museos:
            EXPOSICIONES.append({"id": str(d["id"]), "museo": str(d["museo"]), "titulo": str(d["titulo"]), "desc": str(d.get("desc") or ""),
                                 "piezas": _ids(d.get("piezas")), "publico": d.get("publico") if d.get("publico") in PUBLICOS else "vecinos",
                                 "fondo": bool(d.get("fondo"))})
    HALLAZGOS.clear()
    for d in datos.get("hallazgos_museo") or []:
        if isinstance(d, dict) and d.get("id") and d.get("objeto") and str(d.get("sala")) in salas:
            HALLAZGOS.append({"id": str(d["id"]), "objeto": str(d["objeto"]), "sala": str(d["sala"]), "compra": max(0, int(_num(d.get("compra"), 0))),
                              "prestigio": max(0.0, _num(d.get("prestigio"), AJ("donar_prestigio"))), "cartela": str(d.get("cartela") or "")})
    RECUERDOS.clear()
    for d in datos.get("recuerdos_padre") or []:
        if not isinstance(d, dict) or not d.get("id"):
            continue
        lineas = []
        for x in d.get("lineas") or []:
            if isinstance(x, (list, tuple)) and len(x) >= 2 and str(x[1]).strip():
                lineas.append((str(x[0]), str(x[1])))
            elif isinstance(x, dict) and str(x.get("texto", "")).strip():
                lineas.append((str(x.get("quien") or tr("Narrador")), str(x["texto"])))
        if lineas:
            RECUERDOS.append({"id": str(d["id"]), "titulo": str(d.get("titulo") or d["id"]), "requiere": _ids(d.get("requiere")), "lineas": lineas,
                              "voz": str(d.get("voz") or "").strip()})
    CEMENTERIOS.clear()
    _CEM_POR_LUGAR.clear()
    for d in datos.get("cementerios") or []:
        if isinstance(d, dict) and d.get("id") and d.get("lugar"):
            c = {"id": str(d["id"]), "lugar": str(d["lugar"])}
            CEMENTERIOS.append(c)
            _CEM_POR_LUGAR[c["lugar"]] = c


# ====================================================================== consultas
def activo(p):
    return bool(p.cfg["vida_museos"])


def museo(lugar):
    return _POR_LUGAR.get(getattr(lugar, "id", lugar))


def cementerio(lugar):
    return _CEM_POR_LUGAR.get(getattr(lugar, "id", lugar))


def es_museo(p, l):
    return l is not None and activo(p) and museo(l) is not None


def es_suyo(p, l):
    """¿Abre este lugar su menú de museo o de cementerio?"""
    return l is not None and activo(p) and (museo(l) is not None or cementerio(l) is not None)


def museo_id(mid):
    return next((m for m in MUSEOS if m["id"] == mid), None)


def sala(sid):
    return next((s for s in SALAS if s["id"] == sid), None)


def pieza(pid):
    return next((x for x in PIEZAS if x["id"] == pid), None)


def salas_de(mid):
    return [s for s in SALAS if s["museo"] == mid]


def hueco(texto, **kw):
    from .ajustes import quien_es
    for k, v in kw.items():
        texto = texto.replace("{" + k + "}", str(v))
    return quien_es(texto)


def pistas():
    """Las piezas que guardan una pista del tesoro del Tuerto."""
    return [x for x in PIEZAS if x["pista"]]


def voz_de(recuerdo, n):
    """La grabación de la frase n (desde cero) de un recuerdo, si la hay: el campo «voz» del recuerdo más el número de
    frase, como cem_r01_1.ogg, en cualquier carpeta de data/voces del idioma del juego. None si no hay."""
    if not recuerdo.get("voz"):
        return None
    from . import voces
    return voces._archivos().get(f"{recuerdo['voz']}_{n + 1}".lower())


class Museos:
    """Mixin de Partida."""

    def museos_iniciar(self):
        pass

    def es_museo_activo(self, l):
        """¿Abre este lugar su menú de museo o de cementerio? Para el aviso de «Pulsa Intro para entrar»."""
        return es_suyo(self, l)

    def mus(self):
        d = self.j.museo
        if not isinstance(d, dict):
            d = self.j.museo = {}
        d.setdefault("oidas", [])           # las piezas que has escuchado con la audioguía
        d.setdefault("pistas", [])          # las pistas del tesoro del Tuerto que has oído
        d.setdefault("donadas", {})         # {objeto: {"modo": "donado" o "vendido", "dia"}}
        d.setdefault("fama", {})            # {museo: 0 a 100}
        if not isinstance(d.get("robadas"), dict):
            d["robadas"] = {}               # {pieza: día en que la policía la devuelve, o 0 si no vuelve}
        d.setdefault("hoy", {})             # {que: día}: lo que alivia el ánimo, una vez al día
        return d

    def cem(self):
        d = self.j.cementerio
        if not isinstance(d, dict):
            d = self.j.cementerio = {}
        d.setdefault("oidos", [])           # los recuerdos del padre que ya has oído
        d.setdefault("hoy", {})
        d.setdefault("visitas", 0)
        return d

    def mus_una_vez(self, que, d=None):
        hoy = (d or self.mus())["hoy"]
        if hoy.get(que) == self.dia:
            return False
        hoy[que] = self.dia
        return True

    def mus_motivo(self):
        """Lo que no se puede en un servidor en línea anterior a la 1.8.1: cadena vacía si se puede."""
        return tr("no se puede en un servidor, donde el dinero lo arbitra él") if self.en_servidor and not self.sv_ciudad() else ""

    def mus_golpe_motivo(self):
        """El golpe con ayuda de dentro no se da en ningún servidor."""
        return tr("en un servidor en línea no hay golpe: su botín no se puede justificar y la investigación es solo de tu partida") if self.en_servidor else ""

    # ------------------------------------------------------------------ horario
    def mus_abierto(self, m):
        if self.en_servidor:
            return True
        from .encuentros import dia_semana
        if m["descanso"] and DIAS[dia_semana(self)] == m["descanso"]:
            return False
        return m["abre"] <= self.reloj / 60.0 < m["cierra"]

    def mus_de_noche(self):
        h = self.reloj / 60.0
        return h >= AJ("guardia_desde") or h < AJ("guardia_hasta")

    def mus_proximo_planetario(self, m):
        for x in m["planetario"]:
            if x - 15 <= self.reloj <= x + 10:
                return x, True
        prox = [x for x in m["planetario"] if x > self.reloj]
        return (prox[0], False) if prox else (None, False)

    # ------------------------------------------------------------------ fama del museo
    def mus_fama(self, mid):
        return float(self.mus()["fama"].get(mid, AJ("fama_inicial")))

    def mus_cambiar_fama(self, mid, n):
        f = max(0.0, min(100.0, self.mus_fama(mid) + n))
        self.mus()["fama"][mid] = f
        return f

    def mus_fama_txt(self, mid):
        f = self.mus_fama(mid)
        return tr("muy conocido") if f >= 80 else tr("con buena fama") if f >= 60 else tr("normal") if f >= 40 else tr("de capa caída")

    # ------------------------------------------------------------------ las piezas
    def mus_pieza_visible(self, x):
        vuelve = self.mus()["robadas"].get(x["id"])
        if vuelve is not None and (int(vuelve) == 0 or int(vuelve) > self.dia):
            return False
        if x["decision"]:
            clave, _, op = x["decision"].partition("=")
            dec = self.decisiones.get(clave.strip()) if isinstance(getattr(self, "decisiones", None), dict) else None
            if not isinstance(dec, dict) or str(dec.get("opcion")) != op.strip():
                return False
        return True

    def mus_piezas(self, sid):
        """Las piezas que hay ahora en una sala: las de los datos que se ven y lo que has donado o vendido al museo."""
        out = [x for x in PIEZAS if x["sala"] == sid and self.mus_pieza_visible(x)]
        donadas = self.mus()["donadas"]
        from .mochila import CATALOGO
        for h in HALLAZGOS:
            if h["sala"] == sid and h["objeto"] in donadas:
                o = CATALOGO.get(h["objeto"], {"nombre": h["objeto"]})
                quien = f"{self.j.nombre} {self.j.apellido}".strip()
                modo = tr("Donación de {quien}.") if donadas[h["objeto"]].get("modo") == "donado" else tr("Comprado a {quien}.")
                out.append({"id": "h:" + h["id"], "sala": sid, "nombre": o["nombre"][:1].upper() + o["nombre"][1:], "texto": (h["cartela"] + " " + modo.format(quien=quien)).strip(),
                            "pregunta": "", "respuesta": "", "pista": "", "sonido": "", "decision": "", "delicada": False})
        return out + self.sis.criptas.vitrinas(sid)               # las colecciones de las criptas que has completado (criptas_museo.py)

    def mus_oir(self, x):
        """Escuchas una pieza: queda oída y, si guarda una pista del Tuerto, apuntada. Devuelve lo que hay que añadir al texto."""
        d = self.mus()
        if x["id"] not in d["oidas"]:
            d["oidas"].append(x["id"])
            self.j.stats["piezas_oidas"] = len(d["oidas"])
        if not x.get("pista") or x["id"] in d["pistas"]:
            return ""
        d["pistas"].append(x["id"])
        extra = AJ.frase("frases_pista")
        if self.mus_pistas_completas():
            extra += " " + AJ.frase("frases_pistas_todas")
        return extra

    def mus_pistas_completas(self):
        todas = {x["id"] for x in pistas()}
        return bool(todas) and todas <= set(self.mus()["pistas"])

    def mus_tesoro_tuerto(self, l):
        """Al acertar con el detector en la Cala del Tuerto con todas las pistas: el sextante del pirata, una sola vez.
        Devuelve el texto que se dice, o cadena vacía."""
        d = self.mus()
        if not activo(self) or getattr(l, "id", "") != "it_cala" or d.get("tesoro") or not self.mus_pistas_completas():
            return ""
        from .mochila import CATALOGO
        if "sextante_tuerto" not in CATALOGO or not self.moc_meter("sextante_tuerto"):
            return ""
        d["tesoro"] = True
        self.j.stats["tesoro_tuerto"] = 1
        return AJ.frase("frases_tesoro")

    # ------------------------------------------------------------------ el contrato de los museos
    def mus_puesto(self):
        """El puesto en los museos (0 ayudante, 1 conservador, 2 jefe, 3 director), o -1 si no trabajas en ellos."""
        ct = self.j.contrato
        if not ct or ct.get("empleo") != EMPLEO:
            return -1
        return int(ct.get("puesto", 0))

    def mus_calidad(self, nota):
        """Lo bien que lo has hecho cuenta en tu evaluación: se mezcla con la calidad del turno que acaba de apuntarse."""
        ct = self.j.contrato
        if ct and ct.get("empleo") == EMPLEO and ct.get("calidad"):
            ct["calidad"][-1] = max(0.0, min(100.0, 0.4 * ct["calidad"][-1] + 0.6 * float(nota)))

    # ------------------------------------------------------------------ cada día
    def dia_museos(self):
        """Cada medianoche: la exposición que se inauguró sin ti, la investigación del golpe y la fama que vuelve poco a poco."""
        if self.mus_motivo() or not activo(self):
            return
        d = self.mus()
        for mid, f in list(d["fama"].items()):
            base = AJ("fama_inicial")
            d["fama"][mid] = f + (0.5 if f < base else -0.25 if f > base else 0.0)
        e = d.get("expo")
        if isinstance(e, dict) and not e.get("hecha") and int(e.get("dia", 0)) < self.dia:
            from . import menus_museo
            self.decir(menus_museo.resultado_expo(self, e, presente=False))
        g = d.get("golpe")
        if isinstance(g, dict) and g.get("hecho") and not g.get("investigado"):
            from . import menus_museo
            menus_museo.investigacion(self, g)

    # ------------------------------------------------------------------ el cementerio
    def cem_recuerdos(self):
        """Los recuerdos del padre que ya puedes tener: los que no piden nada y los de las misiones que has completado."""
        hechas = set(getattr(self, "completadas", []) or [])
        return [r for r in RECUERDOS if all(m in hechas for m in r["requiere"])]

    def cem_nuevos(self):
        oidos = set(self.cem()["oidos"])
        return [r for r in self.cem_recuerdos() if r["id"] not in oidos]

    def cem_padre(self):
        return hueco(CEM.frase("padre"), apellido=self.j.apellido or "")
