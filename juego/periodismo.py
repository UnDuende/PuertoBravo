"""Trabajar de periodista (propuesta de un jugador en el foro): con el Grado en Periodismo de la universidad, la redacción de
El Faro te da una mesa, y Radio Puerto y El Muelle te compran crónicas a distancia.

El trabajo, de principio a fin:

1. Los temas del día salen de lo que pasa de verdad en tu partida: los delitos que alguien vio (los tuyos también), los
   rescates, los juicios, las fiestas, la catástrofe que haya, lo que se cuenta de la política y de quien manda en el
   Ayuntamiento, el fútbol del Atlético; y, si no llega, temas de la ciudad y alguna investigación turbia (una banda, un
   político, un empresario), de los datos. Se piden en la redacción o se miran en el móvil.
2. Al elegir uno, el GPS te lleva al sitio. Allí (en el móvil, «Tu trabajo de periodista», o en el menú del sitio) te
   fijas en lo que ves y entrevistas a la gente: un testigo, una vecina, un agente, un portavoz... Cada uno, con tacto,
   directo o prometiéndole el anonimato: más directo saca más, pero se cierra más gente. Cada respuesta suma datos.
3. La crónica se escribe en la redacción de El Faro, o desde el móvil para la radio o El Muelle: eliges el enfoque
   (riguroso, humano, sensacionalista o de denuncia). La calidad sale de los datos, de si el enfoque le va al tema y de
   tu experiencia; con ella cobras, subes de categoría y, al día siguiente, sale en el Diario de Puerto Bravo. Se puede
   compartir en la red social.
4. Los riesgos, con la opción en «sí»: una crónica floja o exagerada trae demandas; investigar algo turbio trae
   presiones (una llamada que te amenaza o te ofrece un sobre) y, si publicas la denuncia, represalias. La denuncia bien
   atada contra quien manda le deja tocado unos días (poder.py) y sale en las noticias de la política.

Opción «Trabajar de periodista» (Opciones, Vida, reputación y consecuencias): sí, sin riesgos o no. Solo sin conexión.
Subsistema p.sis.periodismo; lo que guarda, en j.periodismo (estado_vida_civica.py). Los números y las frases
(ajuste_periodismo), los temas de la ciudad (temas_prensa), la gente a la que se entrevista (fuentes_prensa), los
enfoques (enfoques_prensa) y los medios (medios_prensa) están en data/datos/vida_civica.json y en el editor de mods.
Los menús, en periodismo_menus.py. Igual para periodistas mujeres y hombres.
"""
import math
import random

from . import genero, gente as G
from .alcaldia import JUG
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .subsistemas import Subsistema, registrar

GRADOS = ("si", "sin_riesgos", "no")
CLASES = ("sucesos", "politica", "deportes", "sociedad", "catastrofe", "investigacion")
MANERAS = ("tacto", "directo", "anonimato")
QUIENES = ("banda", "politico", "empresario")

AJ = Ajustes("ajuste_periodismo", {
    "temas_dia": 4, "cronicas_dia": 2, "radio_llegada": 30, "entrevista_minutos": 20, "observar_minutos": 15, "escribir_minutos": 60,
    "obs_datos": 1, "tacto_datos": 0.8, "tacto_negarse": 0.5, "directo_datos": 1.4, "directo_negarse": 1.6, "anonimato_datos": 1.0, "anonimato_negarse": 0.3,
    "calidad_por_dato": 9, "calidad_clase": 12, "calidad_categoria": 5, "calidad_azar": 10, "nota_excelente": 80, "nota_buena": 60, "nota_floja": 35,
    "paga_min_pct": 30, "categoria_pct": 15, "categoria_cronicas": 4, "prestigio_buena": 1,
    "demanda_datos": 6, "demanda_euros": 900, "demanda_gana": 60, "demanda_dias": 2,
    "presion_pct": 40, "represalia_pct": 50, "represalia_salud": 25, "represalia_animo": 10, "sobre_euros": 1500, "sobre_prestigio": 3,
    "debil_dias": 3, "reconoce_pct": 15, "compartir_seguidores": 5,
}, {
    "jefa": [tr("Clara Montes")],
    "lugares": ["periodico"],
    "grados": ["grado_periodismo"],
    "categorias": [tr("becari[o|a]"), tr("redactor[|a]"), tr("redactor[|a] con firma"), tr("jef[e|a] de sección")],
    "frases_sin_titulo": [tr("{jefa} hojea tu currículum y niega con la cabeza: «Aquí firmamos con el {grado}. Mientras lo sacas en la universidad, "
                             "puedes echar jornadas de becari[o|a] en esta misma redacción.»")],
    "frases_contratar": [tr("{jefa}, la jefa de sección, te enseña una mesa junto a la ventana: «Es tuya. Aquí no se inventa nada: se va al sitio, "
                            "se pregunta y se cuenta. Pídeme tema cuando quieras.» Radio Puerto y El Muelle también compran crónicas.")],
    "frases_entrar": [tr("Teléfonos, teclados y alguien que grita un titular desde el fondo. {jefa} te saluda con la cabeza.")],
    "frases_temas": [tr("{jefa} repasa la pizarra: «Hoy hay esto. Elige uno y vete al sitio.»")],
    "frases_sin_temas": [tr("Hoy no se mueve nada en la ciudad. Vuelve mañana o date una vuelta: las noticias salen de la calle.")],
    "frases_elegir": [tr("Te quedas con el tema: {tema} Tienes el sitio en el GPS: {donde}.")],
    "frases_llegar": [tr("Llegas a {donde}, el sitio de tu tema. Abre el móvil, Tu trabajo de periodista, para fijarte en todo y entrevistar a la gente.")],
    "frases_lejos": [tr("Tienes que estar en el sitio del tema: {donde}. Está en tu GPS.")],
    "frases_observar": [tr("Te fijas en todo y lo apuntas: {lo}")],
    "frases_negarse": [tr("{quien} no quiere hablar: «Déjeme en paz, que no quiero líos.»"), tr("{quien} te da la espalda: «Sin comentarios.»")],
    "frases_entrevista": [tr("Pones la grabadora. {quien}: «{dice}»")],
    "frases_ya_hablaste": [tr("Con esa persona ya has hablado.")],
    "frases_reconoce": [tr("{quien} te mira de arriba abajo: «Oiga, usted se parece mucho a quien lo hizo...» y se va a buscar a un agente.")],
    "frases_sin_datos": [tr("No tienes nada que contar todavía: ve al sitio y pregunta.")],
    "frases_escribir": [tr("Te sientas a escribir. El teclado no para durante una hora.")],
    "frases_cronica": [tr("Tu crónica para {medio}: «{titular}». Calidad: {nota}. Cobras {euros}.")],
    "frases_publicada": [tr("Sale hoy en el Diario tu crónica: {titular}")],
    "frases_sube": [tr("{jefa} te para en el pasillo: «Lo estás haciendo bien.» Ahora eres {categoria}: cobrarás más.")],
    "frases_hoy_basta": [tr("Hoy ya has entregado bastantes crónicas. Mañana más.")],
    "frases_dejar": [tr("Dejas el tema. {jefa} se encoge de hombros: «Otro día será.»")],
    "frases_demanda": [tr("Te llega una demanda de {quien} por tu crónica «{titular}».")],
    "frases_demanda_gana": [tr("El juez archiva la demanda de {quien}: tu crónica estaba bien atada.")],
    "frases_demanda_pierde": [tr("Pierdes la demanda de {quien}: pagas {euros} de costas y una rectificación.")],
    "frases_presion_banda": [tr("Una llamada sin número: «Deja de preguntar por {tema}, o te vamos a tener que explicar las cosas en persona.»")],
    "frases_presion_politico": [tr("Te llama alguien del Ayuntamiento, muy amable: «Hay temas que no le convienen a nadie. Piénsalo. Y si te hace falta algo, aquí estamos.»")],
    "frases_presion_empresario": [tr("Un abogado te llama de parte de su cliente: «Si eso sale, lo demandaremos. Aunque quizá podamos llegar a un acuerdo.»")],
    "frases_sobre": [tr("Aceptas el sobre. Pesa: {euros}. El tema se queda en un cajón, y tú lo sabes.")],
    "frases_seguir": [tr("Cuelgas sin contestar. El tema sigue en tu libreta.")],
    "frases_represalia_banda": [tr("Al salir del portal te esperan dos tipos. No dicen nada: no hace falta. Te dejan dolorid[o|a] en el suelo.")],
    "frases_represalia_otro": [tr("Tu crónica molesta: {quien} te lleva a los tribunales.")],
    "frases_tocado": [tr("Tu denuncia contra {nombre} hace daño: unos días le costará mandar.")],
    "frases_compartir": [tr("Mi crónica de hoy, en {medio}: {titular}")],
    "frases_fuera_servidor": [tr("En un servidor en línea no se trabaja de periodista: lo que se publica allí lo arbitra el servidor.")],
    "tema_delito": [tr("{delito} en {barrio}: los testigos hablan de {desc}.")],
    "tema_rescate": [tr("El rescate de {que}, en {barrio}: quién se salvó y quién no.")],
    "tema_juicio": [tr("El juicio que sacó de la cárcel a {que}.")],
    "tema_fiesta": [tr("Las fiestas en {barrio}: cómo las vive la gente.")],
    "tema_catastrofe": [tr("{cat}: cómo está {barrio} y qué necesitan los vecinos.")],
    "tema_politica": [tr("Lo que se dice en el Ayuntamiento: {que}")],
    "tema_alcalde": [tr("La gestión de {alcalde}, vista por los vecinos.")],
    "tema_deportes": [tr("El Atlético Bravo: {que}")],
    "observar": [tr("cómo está el sitio, quién mira desde las ventanas, qué se ha quedado por el suelo."),
                 tr("los detalles: la hora, la luz, lo que se oye, quién va y viene.")],
}, cero=("presion_pct", "represalia_pct", "represalia_salud", "represalia_animo", "reconoce_pct", "demanda_euros", "sobre_euros", "sobre_prestigio",
         "calidad_azar", "prestigio_buena", "categoria_pct", "compartir_seguidores", "obs_datos", "debil_dias", "entrevista_minutos", "observar_minutos",
         "escribir_minutos"))

_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def lista(p, clave):
    v = (getattr(p, "datos", None) or {}).get(clave)
    return [x for x in v if isinstance(x, dict) and x.get("id")] if isinstance(v, list) else []


def num(x, serie=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return serie


def grado(p):
    v = p.cfg["periodismo"]
    return v if v in GRADOS else "si"


def activo(p):
    return grado(p) != "no" and not getattr(p, "en_servidor", False)


def riesgos(p):
    return grado(p) == "si"


def _may(t):
    t = genero.resolver(str(t)).strip()
    return t[:1].upper() + t[1:]


def rellenar(t, **kw):
    t = str(t)
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return _may(t)


def frase(k, rng=random, **kw):
    return rellenar(AJ.frase(k, rng=rng), jefa=AJ.frase("jefa"), **kw)


@registrar
class Periodismo(Subsistema):
    nombre = "periodismo"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._al_tiempo)

    @property
    def st(self):
        return self.j.periodismo

    def activo(self):
        return activo(self.p)

    # ------------------------------------------------------------------ el título y el contrato
    def titulado(self):
        tengo = set(self.p.hon_titulos())
        return bool(tengo & set(AJ.lista("grados")))

    def nombre_grado(self):
        g = AJ.lista("grados")
        return self.p.hon_titulo_nombre(g[0]) if g else tr("título de periodismo")

    def contratar(self):
        """Pedir trabajo en la redacción. Devuelve lo que se dice."""
        p = self.p
        if not self.titulado():
            return frase("frases_sin_titulo", grado=self.nombre_grado())
        self.st.contratado = True
        p.son("pr_redaccion", cat="interfaz", vol=0.7)
        return frase("frases_contratar")

    def categoria(self):
        return 1 + min(len(AJ.lista("categorias")) - 1, self.st.buenas // max(1, AJ.entero("categoria_cronicas")))

    def categoria_txt(self, n=None):
        cats = AJ.lista("categorias")
        return _may(cats[max(0, min(len(cats), n or self.categoria()) - 1)]).lower() if cats else ""

    # ------------------------------------------------------------------ los medios
    def medios(self):
        return lista(self.p, "medios_prensa")

    def medio(self, mid):
        return next((m for m in self.medios() if m["id"] == mid), None)

    def es_redaccion(self, l):
        return l is not None and (getattr(l, "id", "") in AJ.lista("lugares") or any(getattr(l, "id", "") in (m.get("lugares") or [])
                                  or getattr(l, "tipo", "") in (m.get("tipos") or []) for m in self.medios() if not m.get("a_distancia")))

    def medios_aqui(self, l=None):
        """Los medios a los que puedes entregar ahora: los de esta redacción, si estás en ella, y los que compran a distancia."""
        out = []
        for m in self.medios():
            if m.get("a_distancia"):
                out.append(m)
            elif l is not None and (getattr(l, "id", "") in (m.get("lugares") or []) or getattr(l, "tipo", "") in (m.get("tipos") or [])):
                out.append(m)
        return out

    # ------------------------------------------------------------------ los temas del día
    def temas(self, azar=None):
        st, p = self.st, self.p
        if st.temas_dia != p.dia:
            st.temas_dia = p.dia
            st.temas = self.hacer_temas(azar or random.Random(f"{getattr(p.j, 'semilla', 0)}-prensa-{p.dia}"))
        return st.temas

    def _mapa(self):
        m = self.p.mundo
        if m.tipo in ("mar", "recinto") or getattr(m, "epoca", None):
            return None
        return m

    def _lugares_mapa(self, m):
        return [l for l in (getattr(m, "lugares", None) or {}).values() if getattr(l, "mapa", m.id) == m.id]

    def _sitio(self, m, rng, ids=(), barrio=None):
        """Un lugar de la localidad para el tema: uno de esos, uno del barrio o, si no, cualquiera."""
        todos = self._lugares_mapa(m)
        if not todos:
            return None
        de = [l for l in todos if l.id in ids]
        if de:
            return rng.choice(de)
        if barrio:
            enb = [l for l in todos if self._barrio_de(m, l) == barrio and l.tipo not in ("casa", "tranvia", "salida")]
            if enb:
                return rng.choice(enb)
        return rng.choice([l for l in todos if l.tipo not in ("casa", "tranvia", "salida")] or todos)

    @staticmethod
    def _barrio_de(m, l):
        try:
            return m.barrio(l.x, l.y)["id"]
        except (AttributeError, KeyError, IndexError, TypeError):
            return ""

    def _tema(self, ident, clase, titulo, l, m, turbio=False, quien="", pid="", tuyo=False):
        return {"id": ident, "clase": clase, "titulo": _may(titulo), "lugar": l.id, "mapa": m.id, "x": l.x, "y": l.y, "donde": l.nombre,
                "turbio": bool(turbio), "quien": quien, "pid": pid, "tuyo": bool(tuyo)}

    def hacer_temas(self, rng):
        """Los temas de hoy, de lo que ha pasado de verdad en la partida y, si no llega, de los datos."""
        p = self.p
        m = self._mapa()
        if m is None:
            return []
        out = []
        for dia in (p.dia, p.dia - 1):
            for r in p.pe_registro(dia):
                if r.get("mapa") not in ("", m.id):
                    continue
                tipo, barrio = r.get("tipo"), r.get("donde") or m.nombre
                clave = {"delito_visto": "tema_delito", "rescate_grave": "tema_rescate", "juicio_revision": "tema_juicio", "fiesta": "tema_fiesta"}.get(tipo)
                if not clave or any(t["id"] == f"{tipo}:{r.get('barrio', '')}" for t in out):
                    continue
                l = self._sitio(m, rng, barrio=r.get("barrio"))
                if l is None:
                    continue
                titulo = AJ.frase(clave, rng=rng, delito=r.get("texto") or tr("un delito"), barrio=barrio, desc=r.get("desc") or tr("alguien sin cara"),
                                  que=r.get("que") or "")
                clase = {"delito_visto": "sucesos", "rescate_grave": "sucesos"}.get(tipo, "sociedad")
                out.append(self._tema(f"{tipo}:{r.get('barrio', '')}", clase, titulo, l, m, tuyo=tipo == "delito_visto"))
        c = p.sis.mundo_vida.st().catastrofe
        if c and p.sis.mundo_vida.fase() in ("golpe", "rescate", "reconstruccion"):
            l = self._sitio(m, rng)
            if l is not None:
                out.append(self._tema("catastrofe", "catastrofe", AJ.frase("tema_catastrofe", rng=rng, cat=c.get("cat", ""), barrio=self._nombre_barrio(m, l)), l, m))
        pol = [n for n in p.poc()["noticias"] if int(n.get("dia", -99)) >= p.dia - 1]
        sede = self._sitio(m, rng, ids=("ayuntamiento",))
        if pol and sede is not None:
            out.append(self._tema("politica", "politica", AJ.frase("tema_politica", rng=rng, que=rng.choice(pol)["texto"]), sede, m))
        a = p.po_alcalde() if m.id == "puerto_bravo" and p.poc().get("alcalde") != JUG else None
        if a and sede is not None:
            out.append(self._tema("alcalde", "politica", AJ.frase("tema_alcalde", rng=rng, alcalde=a["nombre"]), sede, m, quien="politico", pid=a["id"]))
        futbol = [x for x in p.est_noticias() if x]
        campo = self._sitio(m, rng, ids=("estadio",)) if futbol else None
        if campo is not None and campo.id == "estadio":
            out.append(self._tema("deportes", "deportes", AJ.frase("tema_deportes", rng=rng, que=futbol[0]), campo, m))
        rng.shuffle(out)
        out = out[:max(1, AJ.entero("temas_dia")) - 1]
        datos = lista(p, "temas_prensa")
        turbios = [t for t in datos if t.get("turbio")]
        if turbios:
            out.append(self._de_datos(rng.choice(turbios), m, rng))
        resto = [t for t in datos if not t.get("turbio")]
        rng.shuffle(resto)
        for t in resto:
            if len(out) >= max(1, AJ.entero("temas_dia")):
                break
            out.append(self._de_datos(t, m, rng))
        return [t for t in out if t]

    @staticmethod
    def _nombre_barrio(m, l):
        try:
            return m.barrio(l.x, l.y)["nombre"]
        except (AttributeError, KeyError, IndexError, TypeError):
            return m.nombre

    def _de_datos(self, d, m, rng):
        l = self._sitio(m, rng, ids=tuple(d.get("lugares") or ()))
        if l is None:
            return None
        bandas = [x for x in G.nombres_bandas(None) if x != getattr(self.j, "banda_nombre", "")] or [tr("una banda")]
        a = self.p.po_alcalde() if m.id == "puerto_bravo" else None
        titulo = rellenar(str(d.get("titulo") or d["id"]), barrio=self._nombre_barrio(m, l), banda=rng.choice(bandas),
                          alcalde=a["nombre"] if a else tr("quien manda"), ciudad=m.nombre)
        quien = d.get("quien") if d.get("quien") in QUIENES else ""
        return self._tema("datos:" + d["id"], d.get("clase") if d.get("clase") in CLASES else "sociedad", titulo, l, m, turbio=bool(d.get("turbio")), quien=quien)

    # ------------------------------------------------------------------ elegir y llegar
    def elegir(self, t):
        p, st = self.p, self.st
        st.actual = {"tema": dict(t), "datos": 0.0, "hechas": [], "obs": False, "llegado": False, "anonimas": 0, "presion": "", "fuentes": [], "dia": p.dia}
        p.fijar_gps(t["x"], t["y"], t["donde"], radio=max(3, AJ.entero("radio_llegada") // 3))
        p.son("fp_sobre", cat="interfaz", vol=0.5)
        return frase("frases_elegir", tema=t["titulo"], donde=t["donde"])

    def dejar(self):
        self.st.actual = None
        return frase("frases_dejar")

    def en_sitio(self):
        a = self.st.actual
        if not a:
            return False
        t = a["tema"]
        if self.p.mundo.id != t.get("mapa"):
            return False
        x, y = self.p.pos()
        return math.hypot(x - float(t["x"]), y - float(t["y"])) <= AJ("radio_llegada")

    def _al_tiempo(self, minutos, dt=0.0):
        a = self.st.actual
        if not a or a.get("llegado") or not self.activo() or not self.en_sitio():
            return
        a["llegado"] = True
        self.p.son("notificacion", cat="interfaz", vol=0.6)
        self.p.decir(frase("frases_llegar", donde=a["tema"]["donde"]))

    # ------------------------------------------------------------------ en el sitio
    def fuentes(self, azar=None):
        """La gente a la que se puede entrevistar para el tema de ahora: [(fuente, quien)]. Siempre las mismas para el mismo tema."""
        a = self.st.actual
        if not a:
            return []
        rng = azar or random.Random(f"{getattr(self.j, 'semilla', 0)}-fuentes-{a['tema']['id']}-{a.get('dia', 0)}")
        clase = a["tema"]["clase"]
        vale = [f for f in lista(self.p, "fuentes_prensa") if not f.get("clases") or clase in f.get("clases")]
        rng.shuffle(vale)
        out = []
        for f in vale[:4]:
            mujer = bool(f.get("quien_f")) and rng.random() < 0.5
            out.append((f, str(f.get("quien_f") if mujer else f.get("quien") or f["id"])))
        return out

    def observar(self, azar=_AZAR):
        p, a = self.p, self.st.actual
        if not a or not self.en_sitio():
            return frase("frases_lejos", donde=a["tema"]["donde"] if a else "")
        if a["obs"]:
            return tr("Ya te has fijado en todo lo que hay aquí.")
        a["obs"] = True
        a["datos"] += AJ("obs_datos")
        p.pasar_horas(AJ("observar_minutos") / 60.0)
        return frase("frases_observar", rng=azar, lo=AJ.frase("observar", rng=azar))

    def entrevistar(self, f, quien, manera="tacto", azar=_AZAR):
        """Una entrevista: según la manera, más o menos datos y más o menos gente que se cierra. Devuelve lo que se dice."""
        p, a = self.p, self.st.actual
        if not a or not self.en_sitio():
            return frase("frases_lejos", donde=a["tema"]["donde"] if a else "")
        if f["id"] in a["hechas"]:
            return frase("frases_ya_hablaste")
        manera = manera if manera in MANERAS else "tacto"
        a["hechas"].append(f["id"])
        p.pasar_horas(AJ("entrevista_minutos") / 60.0)
        p.son("pr_entrevista", cat="interfaz", vol=0.7)
        if azar.uniform(0, 100) < num(f.get("negarse"), 20) * AJ(manera + "_negarse"):
            return frase("frases_negarse", rng=azar, quien=quien)
        dichos = [str(x) for x in f.get("frases") or [] if str(x).strip()] or [tr("No sé nada más de lo que sabe todo el mundo.")]
        t = a["tema"]
        dice = rellenar(azar.choice(dichos), barrio=self._nombre_barrio(p.mundo, p.lugares.get(t["lugar"])) if p.lugares.get(t["lugar"]) else t["donde"],
                        tema=t["titulo"].rstrip("."), donde=t["donde"])
        a["datos"] += max(0.0, num(f.get("datos"), 2)) * AJ(manera + "_datos")
        if manera == "anonimato":
            a["anonimas"] += 1
        partes = [frase("frases_entrevista", quien=quien, dice=dice.rstrip(".") + ".")]
        if t.get("tuyo") and riesgos(p) and not f.get("oficial") and azar.uniform(0, 100) < AJ("reconoce_pct"):
            partes.append(frase("frases_reconoce", quien=quien))         # el testigo de tu propio delito te reconoce
            p.delito(2, tr("lo que vio un testigo"), denuncia=True)
        if t.get("turbio") and riesgos(p) and not a["presion"] and azar.uniform(0, 100) < AJ("presion_pct"):
            a["presion"] = "llamada"                                     # la presión llega en cuanto empiezas a preguntar
        return " ".join(partes)

    # ------------------------------------------------------------------ la presión
    def presion_txt(self):
        a = self.st.actual
        quien = a["tema"].get("quien") or "banda"
        return frase("frases_presion_" + quien, tema=a["tema"]["titulo"].rstrip("."))

    def responder_presion(self, que):
        """«seguir», «dejar» o «sobre». Devuelve lo que se dice."""
        p, a = self.p, self.st.actual
        if not a or a.get("presion") != "llamada":
            return ""
        if que == "sobre":
            n = AJ.entero("sobre_euros")
            self.st.sobres += 1
            self.st.actual = None
            p.dar_dinero(n)
            p.hon_negro(n)
            p.cambiar_ciudadania(-AJ("sobre_prestigio"))
            return frase("frases_sobre", euros=euros(n))
        if que == "dejar":
            return self.dejar()
        a["presion"] = "aguantada"
        return frase("frases_seguir")

    # ------------------------------------------------------------------ la crónica
    def puede_escribir(self):
        """Por qué no puedes escribir ahora, o vacío."""
        a = self.st.actual
        if not a or a["datos"] <= 0:
            return frase("frases_sin_datos")
        if a.get("presion") == "llamada":
            return self.presion_txt()
        hoy = self.st.hoy if isinstance(self.st.hoy, dict) else {}
        if hoy.get("dia") == self.p.dia and int(hoy.get("n", 0)) >= AJ.entero("cronicas_dia"):
            return frase("frases_hoy_basta")
        return ""

    def enfoques(self):
        return lista(self.p, "enfoques_prensa")

    def calidad(self, enf, azar=_AZAR):
        a = self.st.actual
        c = a["datos"] * AJ("calidad_por_dato") + (self.categoria() - 1) * AJ("calidad_categoria")
        if a["tema"]["clase"] in (enf.get("clases") or []):
            c += AJ("calidad_clase")
        if a["datos"] < num(enf.get("minimo_datos"), 0):
            c *= 0.5                                                   # una denuncia sin datos se cae sola
        c = c * num(enf.get("calidad"), 1.0) + azar.uniform(-AJ("calidad_azar"), AJ("calidad_azar"))
        return max(0, min(100, int(round(c))))

    @staticmethod
    def nota(c):
        if c >= AJ("nota_excelente"):
            return tr("excelente")
        if c >= AJ("nota_buena"):
            return tr("buena")
        if c >= AJ("nota_floja"):
            return tr("floja")
        return tr("mala")

    def escribir(self, medio, enf, azar=_AZAR):
        """Escribe y entrega la crónica. Devuelve lo que se dice."""
        p, st = self.p, self.st
        mot = self.puede_escribir()
        if mot:
            return mot
        a = st.actual
        t = a["tema"]
        p.son("pr_teclear", cat="interfaz", vol=0.7)
        p.pasar_horas(AJ("escribir_minutos") / 60.0)
        c = self.calidad(enf, azar)
        bien = medio.get("id") in (enf.get("medios_bien") or [])
        paga = num(medio.get("paga"), 100) * (AJ("paga_min_pct") / 100.0 + c / 100.0) * num(enf.get("paga"), 1.0) * (1.1 if bien else 1.0)
        paga = int(round(paga * (1 + (self.categoria() - 1) * AJ("categoria_pct") / 100.0)))
        titulares = [str(x) for x in enf.get("titulares") or [] if str(x).strip()] or ["{tema}"]
        titular = rellenar(azar.choice(titulares), tema=t["titulo"].rstrip("."))
        antes = self.categoria()
        st.cronicas += 1
        if c >= AJ("nota_buena"):
            st.buenas += 1
            p.cambiar_ciudadania(AJ("prestigio_buena"))
        st.ganado += paga
        hoy = st.hoy if isinstance(st.hoy, dict) and st.hoy.get("dia") == p.dia else {"dia": p.dia, "n": 0}
        hoy["n"] = int(hoy.get("n", 0)) + 1
        st.hoy = hoy
        p.j.stats["cronicas"] = p.j.stats.get("cronicas", 0) + 1
        p.dar_dinero(paga)
        if num(enf.get("prestigio"), 0):
            p.cambiar_ciudadania(num(enf.get("prestigio"), 0) * c / 100.0)
        if num(enf.get("fama"), 0):
            p.cambiar_reputacion(num(enf.get("fama"), 0))
        partes = [frase("frases_escribir"), frase("frases_cronica", medio=medio.get("nombre", ""), titular=titular, nota=self.nota(c), euros=euros(paga))]
        if self.categoria() > antes:
            partes.append(frase("frases_sube", categoria=self.categoria_txt()))
        st.ultima = {"titular": titular, "medio": medio.get("nombre", ""), "calidad": c, "dia": p.dia, "compartida": False}
        p.pe_apuntar("cronica_propia", que=titular)                   # mañana, en el Diario de Puerto Bravo (periodico.py)
        partes += self._consecuencias(t, enf, c, titular, azar)
        st.actual = None
        return " ".join(x for x in partes if x)

    def _consecuencias(self, t, enf, c, titular, azar):
        """Lo que trae publicar: tocar a quien manda, demandas y represalias."""
        p, st = self.p, self.st
        a_datos = st.actual["datos"]
        partes = []
        denuncia = bool(enf.get("denuncia"))
        if denuncia and t.get("pid") and c >= AJ("nota_buena") and AJ("debil_dias"):
            e = p.po_estado(t["pid"])
            e["debil_hasta"] = max(int(e.get("debil_hasta", -1)), p.dia + AJ.entero("debil_dias"))
            q = p.po_persona(t["pid"])
            if q:
                partes.append(frase("frases_tocado", nombre=q["nombre"]))
            p.po_noticia(titular, portada=c >= AJ("nota_excelente"))
        if not riesgos(p):
            return partes
        quien = self._quien(t)
        riesgo = num(enf.get("demanda"), 0) * max(0.0, 1.0 - a_datos / max(1.0, AJ("demanda_datos"))) * (0.5 if st.actual["anonimas"] else 1.0)
        if denuncia and t.get("turbio") and t.get("quien") in ("politico", "empresario"):
            riesgo = max(riesgo, AJ("represalia_pct") * 0.5)
        if azar.uniform(0, 100) < riesgo:
            st.demandas.append({"dia": p.dia + max(1, AJ.entero("demanda_dias")), "quien": quien, "titular": titular, "calidad": c})
            partes.append(frase("frases_demanda", quien=quien, titular=titular))
        if denuncia and t.get("turbio") and t.get("quien") == "banda" and azar.uniform(0, 100) < AJ("represalia_pct"):
            st.represalias.append({"dia": p.dia + 1, "quien": quien})
        return partes

    @staticmethod
    def _quien(t):
        return {"banda": tr("una banda"), "politico": tr("un cargo del Ayuntamiento"), "empresario": tr("un empresario")}.get(t.get("quien"), tr("un vecino que sale en ella"))

    def compartir(self):
        p, u = self.p, self.st.ultima
        if not isinstance(u, dict) or u.get("compartida") or not p.cfg["red_social_movil"]:
            return ""
        u["compartida"] = True
        ok, texto = p.vp_publicar(texto=frase("frases_compartir", medio=u.get("medio", ""), titular=u.get("titular", "")))
        if ok:
            p.vp()["red"]["seguidores"] = int(p.vp()["red"]["seguidores"]) + AJ.entero("compartir_seguidores")
        return texto

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia):
        p, st = self.p, self.st
        if not self.activo():
            return
        u = st.ultima
        if isinstance(u, dict) and int(u.get("dia", -9)) == dia - 1:
            p.sis.movil.notificar(frase("frases_publicada", titular=u.get("titular", "")))
        for d in [x for x in st.demandas if int(x.get("dia", 0)) <= dia]:
            st.demandas.remove(d)
            if num(d.get("calidad"), 0) >= AJ("demanda_gana"):
                t = frase("frases_demanda_gana", quien=d.get("quien", ""))
            else:
                n = AJ.entero("demanda_euros")
                quitar = min(n, max(0, int(p.j.banco)))
                p.j.banco -= quitar
                p.j.dinero -= min(n - quitar, max(0, int(p.j.dinero)))
                p.cambiar_ciudadania(-1)
                t = frase("frases_demanda_pierde", quien=d.get("quien", ""), euros=euros(n))
            p.sis.movil.notificar(t)
            p.decir(t)
        for r in [x for x in st.represalias if int(x.get("dia", 0)) <= dia]:
            st.represalias.remove(r)
            p.j.salud = max(1.0, float(p.j.salud) - AJ("represalia_salud"))
            p.cambiar_animo(-AJ("represalia_animo"))
            t = frase("frases_represalia_banda")
            p.son("golpe", vol=0.7)
            p.decir(t)

    def resumen(self):
        st = self.st
        if not st.contratado:
            return tr("Periodismo: aún no trabajas en ninguna redacción.")
        return tr("Periodismo: {cat}, {n} crónicas, {b} buenas, {e} ganados.").format(cat=self.categoria_txt(), n=st.cronicas, b=st.buenas, e=euros(st.ganado))


def opciones(lista_p):
    return [lista_p("periodismo", tr("Trabajar de periodista"),
                    {"si": tr("sí, con demandas y presiones"), "sin_riesgos": tr("sí, sin riesgos"), "no": tr("no")},
                    tr("Con sí, que es lo de serie, con el Grado en Periodismo de la universidad la redacción de El Faro te da una mesa, y Radio Puerto y "
                       "El Muelle te compran crónicas desde el móvil. Los temas salen de lo que pasa de verdad en tu partida: delitos, rescates, juicios, "
                       "fiestas, catástrofes, la política, quien manda en el Ayuntamiento y el fútbol. Vas al sitio con el GPS, te fijas en todo, "
                       "entrevistas a la gente con tacto, directo o prometiendo el anonimato, y escribes la crónica eligiendo el enfoque: cobras según "
                       "la calidad, subes de categoría y sale al día siguiente en el periódico. Una crónica floja o exagerada trae demandas, e investigar "
                       "algo turbio, presiones de una banda, un político o un empresario, con un sobre o una amenaza. Con sí, sin riesgos, todo igual "
                       "pero sin demandas, presiones ni represalias. Con no, nada de esto; las jornadas de becario siguen en Oficios que se juegan. "
                       "Solo sin conexión."))]
