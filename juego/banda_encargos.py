"""Encargos para tu banda: mandas a uno de los tuyos a un trabajo por su cuenta y vuelve con el resultado al cabo de unas
horas del juego, mientras tú haces otra cosa.

Desde el móvil, Territorios, Tu banda, «Encargos». Eliges el trabajo (de un trabajo de fachada, limpio y con factura, a
asaltar un furgón de recaudación; o robar a una banda rival en vez de apretar a los vecinos) y a quién mandas: el menú
dice su experiencia, cuántas veces ha salido esta semana y sus posibilidades, en palabras y en tanto por ciento.

- Cuentan su aptitud para ese trabajo (puntería, conducción o nervios), su experiencia en encargos y su ánimo. Quien no
  tiene experiencia bastante para un trabajo difícil falla más, y si falla le detienen más.
- Si sale mal puede volver con las manos vacías, herido, no volver, o caer detenido; y quien cae con poca lealtad puede
  delatarte: sube tu nivel de búsqueda y queda en tus antecedentes.
- Cada encargo da experiencia, salga bien o mal (más si sale bien), y méritos para ascender.
- Si mandas siempre a los mismos, se cansan y fallan más; y los demás se sienten desplazados: pierden lealtad cada día, y
  con el ánimo bajo fallan más (y uno poco leal acaba sisando o traicionando, capo.py).

Opciones (Tu banda, tu armero y tu taller de armas): «Encargos para tu banda», «Riesgo de los encargos» y «Los que no
mandas se sienten desplazados». Solo sin conexión, como el resto de tu banda de personajes. Subsistema
p.sis.banda_encargos; lo que guarda, en j.banda_encargos (estado_evolucion.py). Los números, las frases y los encargos
están en data/datos/foro_banda.json (secciones banda_encargos y encargos_banda), en el editor de mods.
"""
import random

from . import contenido, gente
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("banda_encargos", {
    "exp_por_dificultad": 3, "falta_pct": 7, "exp_bono": 2, "exp_bono_max": 20, "atributo_peso": 40, "exp_fallo": 1,
    "exp_oficio": 5, "exp_veterano": 12, "merito": 2, "lealtad_exito": 2,
    "desanimo_lealtad": 35, "desanimo_pct": 15, "cansancio_veces": 3, "cansancio_pct": 8,
    "ventana_dias": 7, "desplazado_min": 4, "desplazado_lealtad": 2, "desplazado_aviso_pct": 35,
    "delata_lealtad": 40, "delata_pct": 50, "delata_novato_pct": 25, "baja_dias": 3,
    "riesgo_bajo_pct": 50, "riesgo_alto_pct": 160, "rival_rep": 10, "avisado_pct": 50, "chivatazo_pct": 20,
    "fuera_max": 6, "prob_min": 5, "prob_max": 95,
}, {
    "frases_sale": [tr("{n} sale a {encargo}. Volverá en unas {horas} horas."),
                    tr("{n} coge la chaqueta y se va a {encargo}. En unas {horas} horas sabrás cómo ha ido.")],
    "frases_exito": [tr("{n} vuelve de {encargo}: ha salido bien. {euros} a la caja de la banda."),
                     tr("Buen trabajo de {n}: {encargo} ha salido redondo, y deja {euros} en la caja.")],
    "frases_exito_fachada": [tr("{n} vuelve de {encargo} con {euros}, limpios y con su factura. Nadie hace preguntas.")],
    "frases_exito_rival": [tr("{n} ha dado el golpe a los de {banda}: {euros} a la caja. No les va a hacer ninguna gracia."),
                           tr("Los de {banda} se han quedado sin su recaudación: {n} vuelve con {euros} para la caja.")],
    "frases_fallo": [tr("{n} vuelve de {encargo} con las manos vacías: no ha salido."),
                     tr("{encargo} se ha torcido: {n} vuelve sin nada, pero entero.")],
    "frases_herido": [tr("{n} vuelve herid{o} de {encargo}: unos días de baja."),
                      tr("A {n} le han dado en {encargo}. Vuelve como puede; estará unos días de baja.")],
    "frases_muere": [tr("{n} no vuelve de {encargo}. Te lo cuentan los demás, en voz baja."),
                     tr("{encargo} ha salido fatal: {n} no ha vuelto.")],
    "frases_detenido": [tr("Han detenido a {n} en {encargo}."), tr("{n} ha caído en {encargo}: se l{o} han llevado detenid{o}.")],
    "frases_delata": [tr("{n} no ha aguantado el interrogatorio: ha dado tu nombre. La policía te busca."),
                      tr("{n} ha cantado para salvarse: la policía ya sabe quién manda en tu banda.")],
    "frases_calla": [tr("{n} no ha abierto la boca en comisaría. De esa gente queda poca.")],
    "frases_desplazado": [tr("{n} se siente desplazad{o}: «Siempre mandas a los mismos. ¿Yo para qué estoy?»"),
                          tr("Te llega que {n} anda quejándose: los encargos son siempre para los mismos, y se le van las ganas.")],
}, cero=("falta_pct", "exp_bono", "exp_bono_max", "atributo_peso", "exp_fallo", "merito", "lealtad_exito", "desanimo_pct", "cansancio_pct",
         "desplazado_lealtad", "desplazado_aviso_pct", "delata_pct", "delata_novato_pct", "rival_rep", "avisado_pct", "chivatazo_pct", "prob_min"))

# Los encargos de serie (los datos: encargos_banda). dificultad, de 1 a 5; horas del juego hasta que vuelve; exito, por ciento
# con experiencia y aptitud normales; detencion, herido y muere, por ciento si sale mal; busqueda, el nivel si te delata;
# antecedente, su gravedad (0, ninguno); fama, la que ganas si sale bien; exp, la experiencia que da si sale bien.
_ENCARGOS_SERIE = [
    {"id": "fachada", "nombre": tr("un trabajo de fachada"), "dificultad": 1, "horas": 6, "euros_min": 120, "euros_max": 260, "atributo": "nervios",
     "exito": 95, "detencion": 0, "herido": 2, "muere": 0, "busqueda": 0, "antecedente": 0, "fama": 0, "exp": 1, "rival": False, "fachada": True,
     "desc": tr("Descargar en el mercado, de portero en un local o una mudanza: poco dinero, limpio y con factura. Nadie hace preguntas, y es buena escuela para los nuevos.")},
    {"id": "recado", "nombre": tr("llevar un paquete al otro lado de la ciudad"), "dificultad": 1, "horas": 3, "euros_min": 150, "euros_max": 400,
     "atributo": "conduccion", "exito": 85, "detencion": 5, "herido": 3, "muere": 0, "busqueda": 1, "antecedente": 1, "fama": 0, "exp": 1,
     "rival": False, "fachada": False, "desc": tr("Sin preguntar qué lleva. Poco riesgo, si no le para la policía por el camino.")},
    {"id": "deuda", "nombre": tr("cobrar una deuda grande"), "dificultad": 2, "horas": 4, "euros_min": 400, "euros_max": 1000, "atributo": "nervios",
     "exito": 70, "detencion": 8, "herido": 12, "muere": 0, "busqueda": 1, "antecedente": 1, "fama": 0.5, "exp": 2, "rival": False, "fachada": False,
     "desc": tr("Un prestamista que se resiste a pagar. Hay que saber apretar sin que se líe.")},
    {"id": "rival", "nombre": tr("robar a una banda rival"), "dificultad": 3, "horas": 8, "euros_min": 700, "euros_max": 2600, "atributo": "punteria",
     "exito": 55, "detencion": 6, "herido": 25, "muere": 6, "busqueda": 1, "antecedente": 1, "fama": 1.5, "exp": 3, "rival": True, "fachada": False,
     "desc": tr("Su alijo, su recaudación o su furgoneta, en vez de apretar a los vecinos. Si sale bien, esa banda te odia un poco más; si sale mal, vuelve herido o no vuelve.")},
    {"id": "almacen", "nombre": tr("vaciar un almacén del puerto de noche"), "dificultad": 3, "horas": 10, "euros_min": 900, "euros_max": 3200,
     "atributo": "conduccion", "exito": 50, "detencion": 16, "herido": 8, "muere": 2, "busqueda": 2, "antecedente": 2, "fama": 1, "exp": 3,
     "rival": False, "fachada": False, "desc": tr("Cargar una furgoneta y salir antes de que pase el vigilante. Hay que conducir bien.")},
    {"id": "furgon", "nombre": tr("asaltar un furgón de recaudación"), "dificultad": 5, "horas": 12, "euros_min": 4000, "euros_max": 10000,
     "atributo": "punteria", "exito": 30, "detencion": 25, "herido": 25, "muere": 8, "busqueda": 3, "antecedente": 3, "fama": 3, "exp": 5,
     "rival": False, "fachada": False, "desc": tr("Mucho dinero y mucho peligro. Solo para quien ya ha hecho muchos encargos: un novato aquí cae seguro.")},
]
ENCARGOS = []
ATRIBUTOS = {"punteria": tr("puntería"), "conduccion": tr("conducción"), "nervios": tr("nervios")}
RIESGOS = ("normal", "bajo", "alto")
_NUMEROS = ("dificultad", "horas", "euros_min", "euros_max", "exito", "detencion", "herido", "muere", "busqueda", "antecedente", "fama", "exp")


def configurar(datos):
    ENCARGOS.clear()
    for d in datos.get("encargos_banda") or []:
        if not isinstance(d, dict) or not d.get("id") or not d.get("nombre"):
            continue
        serie = next((x for x in _ENCARGOS_SERIE if x["id"] == d["id"]), _ENCARGOS_SERIE[0])
        e = {"id": str(d["id"]), "nombre": str(d["nombre"]), "desc": str(d.get("desc") or ""),
             "atributo": str(d.get("atributo") or "") if d.get("atributo") in ATRIBUTOS else serie["atributo"],
             "rival": bool(d.get("rival", False)), "fachada": bool(d.get("fachada", False))}
        for k in _NUMEROS:
            try:
                e[k] = max(0.0, float(d.get(k, serie[k])))
            except (TypeError, ValueError):
                e[k] = float(serie[k])
        e["dificultad"] = max(1, min(5, int(e["dificultad"])))
        e["horas"] = max(1, int(e["horas"]))
        ENCARGOS.append(e)
    if not ENCARGOS:
        ENCARGOS.extend(dict(x) for x in _ENCARGOS_SERIE)
    ENCARGOS.sort(key=lambda e: (e["dificultad"], e["horas"]))


configurar({})


def encargo(ident):
    return next((e for e in ENCARGOS if e["id"] == ident), None)


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _minuto(p):
    return int(p.dia) * 1440 + int(p.reloj % 1440)


def _hora(minuto):
    m = int(minuto) % 1440
    return "%d:%02d" % (m // 60, m % 60)


def _o(f):
    return "a" if f.get("g") == "m" else "o"


def dificultad_txt(n):
    return {1: tr("fácil"), 2: tr("normal"), 3: tr("difícil"), 4: tr("muy difícil")}.get(int(n), tr("de expertos"))


def posibilidades_txt(pct):
    return (tr("muy buenas") if pct >= 75 else tr("buenas") if pct >= 55 else tr("regulares") if pct >= 35 else tr("malas") if pct >= 20
            else tr("muy malas"))


@registrar
class BandaEncargos(Subsistema):
    nombre = "banda_encargos"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dia_nuevo", self._al_dia)
        self.azar = random.Random()                              # sus tiradas no tocan el azar del resto del juego

    def activo(self):
        p = self.p
        return (_cfg(p, "banda_encargos", True) is not False and contenido.permite(p, "banda_tareas") and hasattr(p, "bp_activa")
                and p.bp_activa() and bool(p.j.banda))

    def riesgo(self):
        r = _cfg(self.p, "encargos_riesgo", "normal")
        return AJ("riesgo_bajo_pct") / 100.0 if r == "bajo" else AJ("riesgo_alto_pct") / 100.0 if r == "alto" else 1.0

    # ------------------------------------------------------------------ cada uno
    def exp(self, f):
        try:
            return max(0, int(self.j.banda_encargos.exp.get(str(f["id"]), 0)))
        except (TypeError, ValueError):
            return 0

    def exp_txt(self, f):
        x = self.exp(f)
        if x <= 0:
            return tr("nunca ha hecho un encargo")
        if x < AJ("exp_oficio"):
            return tr("novata en encargos") if f.get("g") == "m" else tr("novato en encargos")
        if x < AJ("exp_veterano"):
            return tr("con oficio en encargos")
        return tr("veterana en encargos") if f.get("g") == "m" else tr("veterano en encargos")

    def veces(self, f):
        """Cuántas veces ha salido de encargo en los últimos días."""
        return sum(1 for h in self.j.banda_encargos.historial if isinstance(h, dict) and str(h.get("id")) == str(f["id"]))

    def desplazado(self, f):
        return int(self.j.banda_encargos.desplazados.get(str(f["id"]), 0) or 0) > 0

    def fuera(self):
        return [x for x in self.j.banda_encargos.fuera if isinstance(x, dict)]

    def de_fuera(self, f):
        return next((x for x in self.fuera() if str(x.get("id")) == str(f["id"])), None)

    def libres(self):
        """Los que se pueden mandar: ni de baja, ni detenidos, ni ya fuera, ni de viaje con un vehículo tuyo."""
        p = self.p
        return [f for f in p.banda_fichas() if int(f.get("baja", 0) or 0) < p.dia and not f.get("detenido") and self.de_fuera(f) is None
                and not str(f.get("tarea", "") or "").startswith("prestamo:")]

    def probabilidad(self, f, e, arg=""):
        """Las posibilidades de que salga bien, por ciento."""
        x = self.exp(f)
        falta = max(0.0, (e["dificultad"] - 1) * AJ("exp_por_dificultad") - x)
        pct = e["exito"] + (float(f.get(e["atributo"], 50)) - 50) * AJ("atributo_peso") / 100.0
        pct += min(AJ("exp_bono_max"), x * AJ("exp_bono")) - falta * AJ("falta_pct")
        if int(f.get("lealtad", 50)) < AJ("desanimo_lealtad") or self.desplazado(f):
            pct -= AJ("desanimo_pct")
        pct -= max(0, self.veces(f) - AJ.entero("cansancio_veces") + 1) * AJ("cansancio_pct")
        if e["rival"] and arg and int(self.j.proteccion_vecinos.chivatazo.get(arg, -1)) >= self.p.dia:
            pct += AJ("chivatazo_pct")                           # los vecinos te pasaron un chivatazo de esa banda (proteccion_vecinos.py)
        return int(round(max(AJ("prob_min"), min(AJ("prob_max"), pct))))

    # ------------------------------------------------------------------ mandarle
    def mandar(self, f, e, arg=""):
        """Le manda a ese encargo. Devuelve (hecho, frase)."""
        p = self.p
        if not self.activo():
            return False, tr("Los encargos están apagados en Opciones, o no tienes banda.")
        if len(self.fuera()) >= AJ.entero("fuera_max"):
            return False, tr("Ya tienes a {n} de los tuyos fuera de encargo: espera a que vuelva alguien.").format(n=len(self.fuera()))
        if f not in self.libres():
            return False, tr("{n} no puede salir ahora.").format(n=f["n"])
        ahora = _minuto(p)
        st = self.j.banda_encargos
        st.fuera.append({"id": f["id"], "enc": e["id"], "arg": str(arg or ""), "sale": ahora, "vuelve": ahora + int(e["horas"]) * 60,
                         "antes": str(f.get("tarea", "") or ""), "prob": self.probabilidad(f, e, arg)})
        st.historial.append({"id": f["id"], "dia": p.dia})
        st.desplazados.pop(str(f["id"]), None)
        f["tarea"] = "encargo:" + e["id"]
        for x in [x for x in p.personas if getattr(x, "de_banda", False) and getattr(x, "bid", None) == f["id"]]:
            p.personas.remove(x)                                 # se va: deja de ir contigo
        p.j.stats["encargos_banda"] = p.j.stats.get("encargos_banda", 0) + 1
        p.son("movil", cat="interfaz", vol=0.6)
        return True, AJ.frase("frases_sale", self.azar, n=f["n"], encargo=self.nombre_encargo(e, arg), horas=int(e["horas"]), o=_o(f))

    def nombre_encargo(self, e, arg=""):
        return tr("robar a los de {banda}").format(banda=arg) if e["rival"] and arg else e["nombre"]

    def tarea_txt(self, ident):
        e = encargo(ident)
        x = next((x for x in self.fuera() if x.get("enc") == ident), None)
        if e is None:
            return tr("Fuera, de encargo")
        if x is None:
            return tr("Fuera, de encargo: {encargo}").format(encargo=e["nombre"])
        return tr("Fuera, de encargo: {encargo}; vuelve hacia las {hora}").format(encargo=self.nombre_encargo(e, x.get("arg", "")), hora=_hora(x["vuelve"]))

    # ------------------------------------------------------------------ la vuelta
    def _al_tiempo(self, minutos, dt=0.0):
        st = self.j.banda_encargos
        if not st.fuera:
            return
        ahora = _minuto(self.p)
        listos = [x for x in self.fuera() if ahora >= int(x.get("vuelve", 0) or 0) or not self.activo()]
        for x in listos:
            st.fuera.remove(x)
            t = self.volver(x) if self.activo() else self._soltar(x)
            if t:
                self.p.decir(t)

    def _soltar(self, x):
        """Con los encargos apagados, quien estaba fuera vuelve a lo suyo sin más."""
        f = self.p.banda_ficha(x.get("id"))
        if f is not None and str(f.get("tarea", "")) == "encargo:" + str(x.get("enc")):
            f["tarea"] = x.get("antes", "")
        return ""

    def volver(self, x, azar=None):
        """Vuelve uno: se tira el dado y se dice cómo ha ido. Devuelve la frase."""
        p = self.p
        azar = azar or self.azar
        f = p.banda_ficha(x.get("id"))
        e = encargo(x.get("enc"))
        if f is None or e is None:
            return ""
        self._soltar(x)
        arg = str(x.get("arg", "") or "")
        kw = {"n": f["n"], "o": _o(f), "encargo": self.nombre_encargo(e, arg), "banda": arg}
        sid = str(f["id"])
        falta = max(0.0, (e["dificultad"] - 1) * AJ("exp_por_dificultad") - self.exp(f))
        st = self.j.banda_encargos
        if azar.random() * 100 < self.probabilidad(f, e, arg):
            st.exp[sid] = self.exp(f) + int(e["exp"])
            st.hechos = int(st.hechos or 0) + 1
            n = azar.randint(*sorted((int(e["euros_min"]), int(e["euros_max"]))))
            n = int(round(n * p.sis.estilos.factor("encargo_" + e["id"])))      # lo que cambia el estilo de tu banda (estilos.py)
            p.bp()["caja"] += n
            if not e["fachada"] and hasattr(p, "hon_negro"):
                p.hon_negro(n)                                   # dinero negro, salvo el de un trabajo de fachada
            if e["fama"]:
                p.cambiar_reputacion(e["fama"])
            if e["rival"] and arg:
                rep = p.j.rep_bandas if isinstance(p.j.rep_bandas, dict) else {}
                rep[arg] = max(-100, int(rep.get(arg, 0) or 0) - AJ.entero("rival_rep"))
                p.j.rep_bandas = rep
            f["lealtad"] = min(100, int(f.get("lealtad", 50)) + AJ.entero("lealtad_exito"))
            p.bp_merito(f, AJ.entero("merito"))
            p.son("banda_caja", cat="interfaz", vol=0.6)
            clave = "frases_exito_rival" if e["rival"] and arg else "frases_exito_fachada" if e["fachada"] else "frases_exito"
            return AJ.frase(clave, azar, euros=euros(n), **kw) + p.sis.estilos.nota("encargo_" + e["id"]) + p.sis.estilos.al_encargo(e, True)
        st.exp[sid] = self.exp(f) + AJ.entero("exp_fallo")      # también se aprende de lo que sale mal
        k = self.riesgo() * (1.0 + falta / max(1.0, (e["dificultad"] - 1) * AJ("exp_por_dificultad")))
        if int(self.j.proteccion_vecinos.avisado or -1) >= _minuto(p):
            k *= AJ("avisado_pct") / 100.0                       # los vecinos avisaron del operativo: van con cuidado (proteccion_vecinos.py)
        tirada = azar.random() * 100
        if tirada < e["detencion"] * k:
            return self._detenido(f, e, falta, kw, azar)
        tirada -= e["detencion"] * k
        if tirada < e["muere"] * self.riesgo():
            if hasattr(p, "fun_caido"):
                p.fun_caido(f, avisar=False)                     # para poder despedirle en el cementerio (funeraria.py)
            p.banda_echar(f["id"], callar=True)
            p.j.stats["bajas_banda"] = p.j.stats.get("bajas_banda", 0) + 1
            p.son("error", cat="interfaz")
            return AJ.frase("frases_muere", azar, **kw)
        if tirada < (e["muere"] + e["herido"]) * self.riesgo():
            f["baja"] = p.dia + AJ.entero("baja_dias")
            p.son("error", cat="interfaz")
            return AJ.frase("frases_herido", azar, **kw)
        p.son("error", cat="interfaz", vol=0.6)
        return AJ.frase("frases_fallo", azar, **kw)

    def _detenido(self, f, e, falta, kw, azar):
        p = self.p
        texto = AJ.frase("frases_detenido", azar, **kw)
        p.son("calabozo_puerta", cat="interfaz", vol=0.7)
        prob = AJ("delata_pct") + (AJ("delata_novato_pct") if falta > 0 else 0)
        if int(f.get("lealtad", 50)) < AJ("delata_lealtad") and azar.random() * 100 < prob:
            texto += " " + AJ.frase("frases_delata", azar, **kw)
            if e["busqueda"] >= 1:
                p.poner_busqueda(min(5, int(e["busqueda"])))
            if e["antecedente"] >= 1 and hasattr(p, "hon_antecedente"):
                p.hon_antecedente(int(e["antecedente"]), tr("lo que hizo uno de los tuyos: {encargo}").format(encargo=kw["encargo"]))
            p.j.stats["delaciones_banda"] = p.j.stats.get("delaciones_banda", 0) + 1
        elif e["antecedente"] >= 1:
            texto += " " + AJ.frase("frases_calla", azar, **kw)
        if not (hasattr(p, "det_detener") and p.det_detener(f, "encargo")):
            f["baja"] = p.dia + AJ.entero("baja_dias")           # sin la opción de sacarle, unos días fuera y vuelve solo
            f["detenido"] = True
        return texto

    # ------------------------------------------------------------------ cada medianoche: el reparto
    def _al_dia(self, dia):
        st = self.j.banda_encargos
        if not self.activo():
            return
        p = self.p
        fichas = p.banda_fichas()
        ids = {str(f["id"]) for f in fichas}
        desde = p.dia - AJ.entero("ventana_dias")
        st.historial = [h for h in st.historial if isinstance(h, dict) and int(h.get("dia", 0) or 0) > desde and str(h.get("id")) in ids]
        st.exp = {k: v for k, v in st.exp.items() if k in ids}
        fuera = {str(x.get("id")) for x in self.fuera()}
        for f in fichas:                                         # un encargo de una partida anterior que ya no está: vuelve a lo suyo
            if str(f.get("tarea", "") or "").startswith("encargo:") and str(f["id"]) not in fuera:
                f["tarea"] = ""
        if _cfg(p, "encargos_celos", True) is False:
            st.desplazados = {}
            return
        cuenta = {}
        for h in st.historial:
            cuenta[str(h["id"])] = cuenta.get(str(h["id"]), 0) + 1
        avisos = []
        if len(st.historial) >= AJ("desplazado_min") and max(cuenta.values() or [0]) >= 2:
            for f in fichas:
                sid = str(f["id"])
                if cuenta.get(sid) or int(f.get("baja", 0) or 0) >= p.dia or f.get("detenido") or sid in fuera:
                    st.desplazados.pop(sid, None)
                    continue
                st.desplazados[sid] = int(st.desplazados.get(sid, 0) or 0) + 1
                f["lealtad"] = max(0, int(f.get("lealtad", 50)) - AJ.entero("desplazado_lealtad"))
                if self.azar.random() * 100 < AJ("desplazado_aviso_pct"):
                    avisos.append(AJ.frase("frases_desplazado", self.azar, n=f["n"], o=_o(f)))
        else:
            st.desplazados = {}
        for t in avisos[:2]:
            p.decir(t)

    # ------------------------------------------------------------------ los menús
    def opciones_banda(self, Opcion_=Opcion):
        """La entrada en Tu banda (menus_banda.opciones_banda)."""
        if not self.activo():
            return []
        return [Opcion_(lambda: tr("Encargos: mandar a los tuyos a trabajar por su cuenta. Fuera ahora: {n}").format(n=len(self.fuera())), self.menu,
                        ayuda=tr("Mandas a uno de los tuyos a un trabajo y vuelve con el resultado al cabo de unas horas, mientras tú haces otra cosa. "
                                 "Cuentan su aptitud, su experiencia y su ánimo; si mandas siempre a los mismos, se cansan y los demás se sienten desplazados."))]

    def menu(self):
        app = self.p.app

        def ops():
            lista = []
            for x in self.fuera():
                f = self.p.banda_ficha(x.get("id"))
                e = encargo(x.get("enc"))
                if f is None or e is None:
                    continue
                lista.append(Opcion(tr("{n}: {encargo}. Vuelve hacia las {hora}").format(n=f["n"], encargo=self.nombre_encargo(e, x.get("arg", "")), hora=_hora(x["vuelve"])),
                                    ayuda=tr("Salió con unas posibilidades de {pct} por ciento. Te avisará al volver.").format(pct=x.get("prob", 0))))
            lista.append(Opcion(tr("Mandar a alguien a un encargo"), self.menu_encargos,
                                ayuda=tr("Eliges el trabajo y luego a quién mandas. Antes de mandarle, te dice sus posibilidades.")))
            lista.append(Opcion(self.reparto_txt, ayuda=tr("Cuántas veces ha salido cada uno estos días y quién se siente desplazado.")))
            lista.append(Opcion(tr("Cómo funcionan los encargos"), self.como_funciona, ayuda=tr("Una explicación corta, con las cifras de tu partida.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            return lista
        m = Menu(app, tr("Encargos de tu banda"), ops)
        m._encargos_raiz = True
        app.abrir(m)

    def reparto_txt(self):
        fichas = self.p.banda_fichas()
        salen = [(tr("{n}, una vez") if self.veces(f) == 1 else tr("{n}, {k} veces")).format(n=f["n"], k=self.veces(f)) for f in fichas if self.veces(f)]
        if not salen:
            return tr("El reparto de estos días: nadie ha salido de encargo todavía")
        t = tr("El reparto de estos días: {lista}").format(lista=", ".join(salen))
        quejas = [f["n"] for f in fichas if self.desplazado(f)]
        if quejas:
            t += ". " + tr("Se sienten desplazados: {lista}").format(lista=", ".join(quejas))
        return t

    def menu_encargos(self):
        app = self.p.app
        ops = []
        for e in ENCARGOS:
            ops.append(Opcion(tr("{nombre}: {dif}, unas {h} horas, de {a} a {b}").format(nombre=e["nombre"].capitalize(), dif=dificultad_txt(e["dificultad"]),
                                                                                        h=int(e["horas"]), a=euros(int(e["euros_min"])), b=euros(int(e["euros_max"]))),
                              (lambda e=e: self.menu_bandas(e)) if e["rival"] else (lambda e=e: self.menu_quien(e)),
                              ayuda=self.ayuda_encargo(e)))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
        m = Menu(app, tr("¿Qué encargo?"), ops)
        m._encargos = True
        app.abrir(m)

    def ayuda_encargo(self, e):
        t = e["desc"] + " " + tr("Cuenta su {atributo}. Si sale mal, puede volver herido o caer detenido.").format(atributo=ATRIBUTOS.get(e["atributo"], e["atributo"]))
        if e["busqueda"] >= 1:
            t += " " + tr("Si le detienen y no te es leal, puede delatarte.")
        if e["fachada"]:
            t += " " + tr("Es dinero limpio.")
        return t

    def menu_bandas(self, e):
        p = self.p
        app = p.app
        bandas = [b for b in gente.nombres_bandas() if b != p.j.banda_nombre and b not in (p.j.tributos or {})]
        ops = []
        for b in bandas:
            pista = int(self.j.proteccion_vecinos.chivatazo.get(b, -1)) >= p.dia
            ops.append(Opcion(tr("{b}: tienes un chivatazo de los vecinos").format(b=b) if pista else b, lambda b=b: self.menu_quien(e, b),
                              ayuda=tr("Con un chivatazo de un barrio que te aprecia, lo tendrá más fácil.") if pista else tr("Les robas a ellos en vez de apretar a los vecinos.")))
        if not ops:
            ops.append(Opcion(tr("No hay ninguna banda a la que robar"), ayuda=tr("Todas pagan tributo o no queda ninguna en la ciudad.")))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
        m = Menu(app, tr("¿A qué banda?"), ops)
        m._encargos = True
        app.abrir(m)

    def menu_quien(self, e, arg=""):
        p = self.p
        app = p.app
        from .banda_propia import rango_txt

        def mandar(f):
            def g():
                ok, texto = self.mandar(f, e, arg)
                if not ok:
                    app.son("error")
                    app.decir(texto, True)
                    return
                while app.pila and isinstance(app.pila[-1], Menu) and getattr(app.pila[-1], "_encargos", False):
                    app.cerrar(app.pila[-1])
                if app.pila and isinstance(app.pila[-1], Menu) and getattr(app.pila[-1], "_encargos_raiz", False):
                    app.pila[-1].refrescar(False)
                app.decir(texto, True)
            return g
        libres = sorted(self.libres(), key=lambda f: -self.probabilidad(f, e, arg))
        ops = []
        for f in libres:
            pct = self.probabilidad(f, e, arg)
            extra = (tr(", se siente desplazada") if f.get("g") == "m" else tr(", se siente desplazado")) if self.desplazado(f) else ""
            k = self.veces(f)
            veces = tr("ningún encargo estos días") if not k else tr("un encargo estos días") if k == 1 else tr("{k} encargos estos días").format(k=k)
            ops.append(Opcion(tr("{n}, {rango}: {exp}, {veces}{extra}. Posibilidades {pal}, {pct} por ciento").format(
                n=f["n"], rango=rango_txt(f), exp=self.exp_txt(f), veces=veces, extra=extra, pal=posibilidades_txt(pct), pct=pct),
                mandar(f), callado=True,
                ayuda=tr("Su {atributo}: {v} de 100; lealtad {l}. Ahora: {tarea}. Al volver sigue con lo que hacía.").format(
                    atributo=ATRIBUTOS.get(e["atributo"], e["atributo"]), v=f.get(e["atributo"], 50), l=f.get("lealtad", 50), tarea=p.tarea_txt(f))))
        if not ops:
            ops.append(Opcion(tr("No hay nadie libre: están de baja, detenidos o ya fuera"), ayuda=tr("Espera a que vuelva alguien o a que se curen.")))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
        m = Menu(app, tr("¿A quién mandas a {encargo}?").format(encargo=self.nombre_encargo(e, arg)), ops)
        m._encargos = True
        app.abrir(m)

    def como_funciona(self):
        app = self.p.app
        lineas = [tr("Mandas a uno de los tuyos a un trabajo y vuelve al cabo de unas horas del juego con el resultado. Mientras está fuera no viene cuando llamas; al volver sigue con su tarea."),
                  tr("Cuentan su aptitud para ese trabajo, su experiencia en encargos y su ánimo. Para un trabajo difícil hacen falta {n} puntos de experiencia por cada grado de dificultad; a quien le faltan, falla más y le detienen más.").format(n=AJ.entero("exp_por_dificultad")),
                  tr("Cada encargo da experiencia y méritos; si sale bien, más. El dinero va a la caja de la banda; el de un trabajo de fachada, limpio."),
                  tr("Si le detienen y su lealtad no llega a {n}, puede delatarte: sube tu nivel de búsqueda y queda en tus antecedentes.").format(n=AJ.entero("delata_lealtad")),
                  tr("Quien sale más de {n} veces en {d} días se cansa y falla más. Si mandas siempre a los mismos, los demás se sienten desplazados: pierden lealtad cada día y fallan más.").format(n=AJ.entero("cansancio_veces") - 1, d=AJ.entero("ventana_dias")),
                  tr("Robar a una banda rival es la forma de sacar dinero sin apretar a los vecinos; los barrios que te aprecian te pasan chivatazos y te avisan de los operativos de la policía."),
                  tr("En Opciones, Tu banda, se apagan los encargos, se cambia su riesgo y si los demás se sienten desplazados.")]
        ops = [Opcion(t, ayuda=tr("Una parte de la explicación.")) for t in lineas] + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))]
        m = Menu(app, tr("Cómo funcionan los encargos"), ops)
        app.abrir(m)


def opciones(lista_p, si_no):
    """Las opciones, en Opciones, Tu banda, tu armero y tu taller de armas."""
    return [si_no("banda_encargos", tr("Encargos para tu banda"),
                  tr("Con sí, que es lo de serie, en el móvil, Territorios, Tu banda, Encargos, mandas a uno de los tuyos a un trabajo por su cuenta: un trabajo de fachada, "
                     "un recado, cobrar una deuda, robar a una banda rival, vaciar un almacén o asaltar un furgón. Vuelve al cabo de unas horas con el resultado. Cuentan su "
                     "aptitud, su experiencia y su ánimo; si sale mal puede volver herido, no volver, caer detenido o delatarte. Con no, no hay encargos.")),
            lista_p("encargos_riesgo", tr("Riesgo de los encargos"), {"normal": tr("normal"), "bajo": tr("bajo, menos detenciones y heridos"), "alto": tr("alto, más detenciones y heridos")},
                    tr("Cuánto riesgo hay cuando un encargo sale mal: detenciones, heridos y muertos. Con normal, que es lo de serie, lo que dicen los datos; con bajo, la mitad; "
                       "con alto, bastante más. Lo que se gana no cambia."), depende="banda_encargos"),
            si_no("encargos_celos", tr("Los que no mandas se sienten desplazados"),
                  tr("Con sí, que es lo de serie, si mandas siempre a los mismos a los encargos, los que se quedan sin salir pierden lealtad cada día y, con el ánimo bajo, "
                     "fallan más. Con no, a nadie le importa a quién mandas. Quien sale mucho se cansa igual."), depende="banda_encargos")]
