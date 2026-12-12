"""El informante del periódico: pruebas contra los corruptos, poco a poco, a tu contacto de la redacción (propuesta de un
jugador para la vida honrada). Amplía la redacción del periódico (periodico.py), donde ya se podía pagar por airear algo.

Tienes un contacto en la redacción de El Faro. Las pruebas contra cada corrupto (un concejal, un empresario, una comisaria,
la directora de una mutua...) se consiguen de varias formas, cada una con lo suyo: los vecinos que confían en ti tras un
rescate te pasan algo (emergencias.py); en un juicio oral, una contradicción que destapa al que está detrás
(juicios_orales.py); una jornada bien hecha de periodista, fotógrafo o abogado (oficios_jugados.py); o buscando tú, unas
horas en el archivo del Ayuntamiento o en la hemeroteca de la redacción. Las pruebas se llevan encima hasta la redacción, y
allí se le dan a tu contacto: cuando un expediente tiene las que hacen falta, sale al día siguiente en portada del Diario.

Cada publicación baja la reputación del corrupto, y cuando llega a cero cae (dimite, lo detienen, lo echan); a ti te sube
el prestigio, la calle lo cuenta (crimen_memoria.py, «verdad_publicada») y la gente te para para decirte que eres quien
saca la verdad. Con represalias, después de una portada el corrupto a veces se venga: una llamada, una amenaza, el ánimo
que se resiente.

Opciones (Vida, reputación y consecuencias): «Informante del periódico» (sí, con represalias o no) y «La calle comenta lo
que publicas». Solo sin conexión. Subsistema p.sis.informante; lo que guarda, en j.informante (estado_vida_civica.py). Los
números y las frases (ajuste_informante) y los corruptos con sus pruebas, titulares y represalias (corruptos_prensa) están
en data/datos/vida_civica.json y en el editor de mods.
"""
import random

from . import genero
from .ajustes import Ajustes
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

GRADOS = ("si", "represalias", "no")
FUENTES = ("cualquiera", "vecinos", "juicio", "oficio", "buscar")

AJ = Ajustes("ajuste_informante", {
    "prestigio_publicar": 3, "prestigio_cae": 8, "buscar_pct": 45, "buscar_horas": 3, "oficio_pct": 35,
    "represalia_pct": 30, "represalia_animo": 8, "calle_pct": 20, "max_pruebas": 12,
}, {
    "contacto": [tr("Inés Robles")],
    "lugares": ["periodico"],
    "lugares_buscar": ["periodico", "ayuntamiento"],
    "oficios": ["periodista", "fotografo", "abogado", "cartero"],
    "frases_conocer": [tr("En la redacción te presentan a {contacto}, de la sección de investigación: «Si alguna vez tienes algo contra alguien que se lo merezca, "
                          "tráemelo. Una prueba sola no sirve; varias, sí.»")],
    "frases_prueba": [tr("Consigues algo contra {nombre}: {texto} Llévaselo a {contacto}, a la redacción.")],
    "frases_entregar": [tr("Le das a {contacto} lo que llevas. Lo lee despacio y lo guarda en una carpeta: «{nombre}: con esto, {n} de {total}.»")],
    "frases_publicar": [tr("{contacto} cierra la carpeta: «Esto ya se sostiene. Mañana, en portada.»")],
    "frases_sin_pruebas": [tr("{contacto} levanta la vista: «¿Me traes algo? No llevas nada encima.»")],
    "frases_publicado": [tr("El Diario abre hoy con tu exclusiva: {titular}")],
    "frases_reputacion": [tr("La reputación de {nombre} se hunde: le queda {rep} de 100.")],
    "frases_represalia": [tr("Esta noche alguien deja un mensaje en tu móvil: «Sabemos quién habla con la prensa.»")],
    "frases_calle": [tr("Al pasar, alguien te señala: «Esa persona es la que saca la verdad en el periódico.»"),
                     tr("Un vendedor de la esquina te guiña un ojo: «Lo de {nombre} lo destapaste tú, ¿eh? Ya era hora de que alguien hablara.»")],
    "frases_buscar_nada": [tr("Pasas horas entre papeles y no encuentras nada que sirva.")],
    "frases_buscar_hoy": [tr("Hoy ya has buscado. Los archivos cierran.")],
    "frases_sin_corruptos": [tr("Ahora mismo no hay nadie a quien investigar.")],
    "frases_llevas_muchas": [tr("No puedes con más papeles: lleva lo que tienes a la redacción.")],
    "frases_llamar": [tr("{contacto} contesta en voz baja: «{estado}»")],
}, cero=("prestigio_publicar", "prestigio_cae", "buscar_pct", "oficio_pct", "represalia_pct", "represalia_animo", "calle_pct", "buscar_horas"))


def lista(p, clave):
    v = (getattr(p, "datos", None) or {}).get(clave)
    return [x for x in v if isinstance(x, dict) and x.get("id")] if isinstance(v, list) else []


def num(x, serie=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return serie


def grado(p):
    v = p.cfg["informante_prensa"]
    return v if v in GRADOS else "si"


def activo(p):
    return grado(p) != "no" and not getattr(p, "en_servidor", False)


def _may(t):
    t = genero.resolver(str(t)).strip()
    return t[:1].upper() + t[1:]


def _rellenar(t, **kw):
    t = str(t)
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return _may(t)


@registrar
class Informante(Subsistema):
    nombre = "informante"

    def __init__(self, p):
        super().__init__(p)
        self._min = 0.0

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._al_tiempo)

    @property
    def st(self):
        return self.j.informante

    def activo(self):
        return activo(self.p)

    def contacto(self):
        return AJ.frase("contacto")

    def corruptos(self):
        return [c for c in lista(self.p, "corruptos_prensa") if [x for x in c.get("pruebas") or [] if isinstance(x, dict) and x.get("texto")]]

    def corrupto(self, cid):
        return next((c for c in self.corruptos() if c["id"] == cid), None)

    def exp(self, c):
        return self.st.expedientes.setdefault(c["id"], {"rep": num(c.get("reputacion"), 100), "usadas": [], "entregadas": 0, "pub": 0, "caido": False})

    def vivos(self):
        return [c for c in self.corruptos() if not self.exp(c).get("caido")]

    def nombre_de(self, c):
        return str(c.get("nombre") or c["id"])

    # ------------------------------------------------------------------ conseguir pruebas
    def puede_recibir(self):
        return self.activo() and bool(self.vivos()) and len(self.st.pruebas) < AJ.entero("max_pruebas")

    def _pruebas_de(self, c):
        return [x for x in c.get("pruebas") or [] if isinstance(x, dict) and x.get("texto")]

    def dar_prueba(self, fuente, cid=None, decir=True, azar=random):
        """Consigues una prueba de esta fuente (vecinos, juicio, oficio o buscar). Devuelve lo que se dice, o vacío."""
        if not self.puede_recibir():
            return ""
        cands = []
        for c in self.vivos():
            if cid and c["id"] != cid:
                continue
            e = self.exp(c)
            pr = self._pruebas_de(c)
            vale = [k for k, x in enumerate(pr) if cid or x.get("fuente", "cualquiera") in ("cualquiera", fuente)]
            libres = [k for k in vale if k not in (e.get("usadas") or [])]
            if vale and not libres:                     # ya salieron todas las de esta fuente: vuelven a salir, con otro papel
                e["usadas"] = [k for k in (e.get("usadas") or []) if k not in vale]
                libres = vale
            if libres:
                cands.append((c, libres[0], pr[libres[0]]))
        if not cands:
            return ""
        c, k, x = azar.choice(cands)
        e = self.exp(c)
        e["usadas"] = list(e.get("usadas") or []) + [k]
        self.st.pruebas.append({"c": c["id"], "t": str(x["texto"])})
        self.p.j.stats["pruebas_prensa"] = self.p.j.stats.get("pruebas_prensa", 0) + 1
        t = _rellenar(AJ.frase("frases_prueba"), nombre=self.nombre_de(c), texto=_may(x["texto"]), contacto=self.contacto())
        if decir:
            self.p.son("fp_sobre", cat="interfaz", vol=0.6)
            self.p.decir(t)
        return t

    def al_oficio(self, o, buena, azar=random):
        """Una jornada bien hecha de periodista, fotógrafo, abogado o cartero puede traer algo (oficios_jugados.py)."""
        if buena and self.activo() and o.get("id") in AJ.lista("oficios") and azar.uniform(0, 100) < AJ("oficio_pct") + self.p.sis.estilos.suma("oficio_pruebas"):
            return self.dar_prueba("oficio", decir=False)
        return ""

    def buscar(self, azar=random):
        p = self.p
        if self.st.buscar_dia == p.dia:
            return p.app.decir(AJ.frase("frases_buscar_hoy"), True)
        if not self.vivos():
            return p.app.decir(AJ.frase("frases_sin_corruptos"), True)
        if len(self.st.pruebas) >= AJ.entero("max_pruebas"):
            return p.app.decir(AJ.frase("frases_llevas_muchas"), True)
        self.st.buscar_dia = p.dia
        p.son("sello_documentos", cat="interfaz", vol=0.5)
        p.pasar_horas(AJ("buscar_horas"))
        if azar.uniform(0, 100) < AJ("buscar_pct") + p.sis.estilos.suma("buscar_pruebas"):      # investigación y periodismo (estilos.py)
            t = self.dar_prueba("buscar", decir=False)
            if t:
                p.son("fp_sobre", cat="interfaz", vol=0.6)
                return p.app.decir(t, True)
        return p.app.decir(AJ.frase("frases_buscar_nada"), True)

    # ------------------------------------------------------------------ llevarlas a la redacción
    def entregar(self):
        p, st = self.p, self.st
        contacto = self.contacto()
        dichos = []
        if not st.conocido:
            st.conocido = True
            dichos.append(_rellenar(AJ.frase("frases_conocer"), contacto=contacto))
        if not st.pruebas:
            dichos.append(_rellenar(AJ.frase("frases_sin_pruebas"), contacto=contacto))
            return p.app.decir(" ".join(dichos), True)
        p.son("fp_sobre", cat="interfaz", vol=0.6)
        for pr in list(st.pruebas):
            c = self.corrupto(pr.get("c"))
            if c is None or self.exp(c).get("caido"):
                continue
            e = self.exp(c)
            e["entregadas"] = int(e["entregadas"]) + 1
            total = max(1, int(num(c.get("pruebas_publicar"), 2)))
            dichos.append(_rellenar(AJ.frase("frases_entregar"), contacto=contacto, nombre=self.nombre_de(c), n=min(e["entregadas"], total), total=total))
            if e["entregadas"] >= total and not any(x.get("c") == c["id"] for x in st.pendientes):
                e["entregadas"] -= total
                titulares = [str(x) for x in c.get("titulares") or [] if str(x).strip()] or [tr("{nombre}, investigad[o|a] por corrupción.")]
                titular = _rellenar(titulares[int(e["pub"]) % len(titulares)], nombre=self.nombre_de(c))
                st.pendientes.append({"c": c["id"], "t": titular})
                p.pe_apuntar("exclusiva_prensa", que=titular)        # mañana, en el Diario de Puerto Bravo (periodico.py)
                dichos.append(_rellenar(AJ.frase("frases_publicar"), contacto=contacto))
        st.pruebas = []
        p.app.decir(" ".join(dichos), True)

    def _al_dia(self, dia):
        p, st = self.p, self.st
        if not self.activo() or not st.pendientes:
            return
        for x in list(st.pendientes):
            c = self.corrupto(x.get("c"))
            if c is None:
                continue
            e = self.exp(c)
            e["pub"] = int(e["pub"]) + 1
            e["rep"] = max(0.0, num(e["rep"], 100) - num(c.get("baja"), 35))
            st.publicadas += 1
            p.son("notificacion", cat="interfaz", vol=0.6)
            texto = [_rellenar(AJ.frase("frases_publicado"), titular=x.get("t", ""))]
            if e["rep"] <= 0:
                e["caido"] = True
                texto.append(_rellenar(c.get("cae") or tr("{nombre} cae."), nombre=self.nombre_de(c)))
                p.cambiar_ciudadania(AJ("prestigio_cae"))
            else:
                texto.append(_rellenar(AJ.frase("frases_reputacion"), nombre=self.nombre_de(c), rep=int(e["rep"])))
            texto.append(p.sis.estilos.nota("prestigio_publicar").strip())
            p.sis.movil.notificar(" ".join(x for x in texto if x))
            p.decir(" ".join(x for x in texto if x))
            p.cambiar_ciudadania(AJ("prestigio_publicar") * p.sis.estilos.factor("prestigio_publicar"))
            if not e["caido"]:
                p.sis.estilos.al_publicar(c)                         # el corrupto te amenaza o te quiere comprar (estilos.py)
            p.cm_suceso("verdad_publicada")                          # la calle lo cuenta (crimen_memoria.py)
            if grado(p) == "represalias" and not e["caido"] and random.uniform(0, 100) < AJ("represalia_pct"):
                frases = [str(r) for r in c.get("represalias") or [] if str(r).strip()]
                t = _rellenar(random.choice(frases) if frases else AJ.frase("frases_represalia"), nombre=self.nombre_de(c))
                p.son("movil", cat="interfaz", vol=0.6)
                p.decir(t)
                p.cambiar_animo(-AJ("represalia_animo"))
        st.pendientes = []

    # ------------------------------------------------------------------ la calle
    def _al_tiempo(self, minutos, dt):
        p, st = self.p, self.st
        if not self.activo() or not st.publicadas or not p.cfg["informante_calle"]:
            return
        self._min += minutos
        if self._min < 25:
            return
        self._min = 0.0
        if st.calle_dia == p.dia or p.j.veh is not None or p.mision or not (p.app.pila and p.app.pila[-1] is p) or p.mundo.tipo in ("mar", "recinto"):
            return
        if random.uniform(0, 100) >= AJ("calle_pct"):
            return
        st.calle_dia = p.dia
        caidos = [c for c in self.corruptos() if self.exp(c)["pub"]]
        nombre = self.nombre_de(random.choice(caidos)) if caidos else ""
        p.son("murmullo", cat="ambiente", vol=0.5)
        p.decir(_rellenar(AJ.frase("frases_calle"), nombre=nombre))

    # ------------------------------------------------------------------ los menús
    def opciones_lugar(self, l):
        if not self.activo() or l is None:
            return []
        out = []
        if l.id in AJ.lista("lugares"):
            n = len(self.st.pruebas)
            texto = tr("Llevarle las pruebas a {contacto}").format(contacto=self.contacto()) if self.st.conocido else tr("Preguntar por la sección de investigación")
            if n:
                texto += ". " + tr("Llevas {n}").format(n=n)
            out.append(Opcion(texto, self.entregar,
                              ayuda=tr("Tu contacto en la redacción. Cuando un expediente tiene las pruebas que hacen falta, sale al día siguiente en portada: "
                                       "baja la reputación del corrupto y sube la tuya.")))
        if l.id in AJ.lista("lugares_buscar"):
            out.append(Opcion(tr("Buscar pruebas en el archivo: unas {h} horas").format(h=int(AJ("buscar_horas"))), self.buscar,
                              ayuda=tr("Entre papeles viejos, actas y facturas a veces aparece algo contra alguien. Una vez al día.")))
        return out

    def estado_txt(self):
        partes = []
        for c in self.corruptos():
            e = self.exp(c)
            if e["caido"]:
                partes.append(tr("{nombre}, {cargo}: ha caído.").format(nombre=self.nombre_de(c), cargo=c.get("cargo", "")))
            elif e["pub"] or e["entregadas"] or e.get("usadas"):
                total = max(1, int(num(c.get("pruebas_publicar"), 2)))
                partes.append(tr("{nombre}, {cargo}: reputación {rep} de 100; {n} de {total} pruebas para la próxima portada.").format(
                    nombre=self.nombre_de(c), cargo=c.get("cargo", ""), rep=int(e["rep"]), n=e["entregadas"], total=total))
        return " ".join(partes) or tr("Aún no tienes nada contra nadie.")

    def menu_movil(self):
        p, app = self.p, self.p.app

        def ops():
            out = [Opcion(tr("Los expedientes: {t}").format(t=self.estado_txt()), ayuda=tr("Cómo va cada corrupto. Intro lo vuelve a leer."))]
            if self.st.pruebas:
                for x in self.st.pruebas:
                    c = self.corrupto(x.get("c"))
                    out.append(Opcion(tr("Llevas, contra {nombre}: {t}").format(nombre=self.nombre_de(c) if c else "?", t=x.get("t", "")),
                                      ayuda=tr("Se le da a tu contacto en la redacción.")))
            else:
                out.append(Opcion(tr("No llevas ninguna prueba"), ayuda=tr("Las dan los vecinos que confían en ti, los juicios, los oficios y los archivos.")))
            out.append(Opcion(tr("Llamar a {contacto}").format(contacto=self.contacto()),
                              lambda: (p.son("movil", cat="interfaz", vol=0.5), app.decir(_rellenar(AJ.frase("frases_llamar"), contacto=self.contacto(), estado=self.estado_txt()), True)),
                              ayuda=tr("Te dice cómo van los expedientes.")))
            out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return out
        m = Menu(app, tr("Tu contacto en la redacción"), ops)
        app.abrir(m)

    def resumen(self):
        caidos = sum(1 for c in self.corruptos() if self.exp(c)["caido"])
        return tr("La verdad: {n} portadas tuyas, {c} corruptos caídos, {l} pruebas encima.").format(n=self.st.publicadas, c=caidos, l=len(self.st.pruebas))


def opciones(lista_p, si_no, D):
    return [
        lista_p("informante_prensa", tr("Informante del periódico"),
                {"si": tr("sí"), "represalias": tr("sí, con represalias"), "no": tr("no")},
                tr("Con sí, que es lo de serie, tienes un contacto en la redacción de El Faro al que llevas pruebas contra los corruptos, poco a poco: te las "
                   "pasan los vecinos que confían en ti, salen en los juicios, en una buena jornada de periodista, fotógrafo, abogado o cartero, o las buscas "
                   "en los archivos. Con las que hacen falta, sale en portada: baja la reputación del corrupto, hasta que cae, y sube tu prestigio. "
                   "Con represalias, además, a veces el corrupto se venga: una amenaza que te baja el ánimo. Con no, nada de esto. Solo sin conexión.")),
        si_no("informante_calle", tr("La calle comenta lo que publicas"),
              tr("Con sí, que es lo de serie, después de una portada tuya la gente te para por la calle para decirte que eres quien saca la verdad. "
                 "Con no, no te dicen nada."), depende=D("informante_prensa", cuando=lambda c: c["informante_prensa"] != "no")),
    ]
