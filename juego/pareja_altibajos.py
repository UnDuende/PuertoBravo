"""Los altibajos de tu pareja y que también te pueda ser infiel (propuesta en el foro).

Una relación no se queda siempre igual. Cada pareja tiene su «chispa», de 0 a 100, que cambia un poco cada día:

- tira hacia lo que os queréis (la afinidad de su ficha), pero con su propio vaivén, más o menos fuerte según su
  temperamento en pareja (estable, apasionado, inquieto, fiel, independiente: en su ficha, «temperamento»);
- la suben los detalles (lo que ganáis de afinidad de un día a otro: citas, regalos, charlas) y la bajan la rutina
  (días y días sin nada nuevo, más a quien se aburre pronto), el descuido (días sin veros), y lo que pasa en tu vida (te
  detienen, acabas en el hospital, la policía te busca; un buen ingreso alegra);
- y a veces pasa algo pequeño, bueno o malo (una sorpresa, una discusión por una tontería, un día de morros).

Según la chispa, estáis en un clima (de los datos: una racha muy buena, bien, la rutina, tensión, crisis), que se dice
al cambiar, se oye en la ficha, mueve un poco la afinidad cada día y hace más o menos probable lo que viene después.
En la ficha, cara a cara, «Hablar de lo vuestro» ayuda cuando las cosas no van bien, aunque a veces acaba en discusión.

Tu pareja también te puede ser infiel, y no solo cuando va mal: cada día hay una probabilidad pequeña que depende de su
temperamento, del clima, de cómo la tratas y de la ocasión, que cambia mucho de un día a otro. Si pasa, puede ser algo
de una vez o algo que sigue. Te puedes enterar o no: por pistas (llega tarde, el móvil boca abajo), porque alguien te lo
cuenta, porque se lo preguntas (cara a cara, y si no hay nada se ofende igual que si mintiera), porque contratas a un
detective, o porque lo confiesa por su cuenta, más cuando las cosas van bien. Lo que no sale a la luz en unos días se
queda en secreto para siempre. Si te enteras, decides en su ficha: perdonarle, pedirle tiempo o dejarlo; y si lo
vuestro está en crisis y lo otro sigue, a lo mejor te deja por esa persona.

Opciones «Altibajos en la pareja» (normales, suaves o no) y «Tu pareja puede serte infiel» (rara vez, a veces o no), en
la vida sentimental. Igual para cualquier protagonista y pareja. Solo sin conexión. Subsistema p.sis.pareja_altibajos;
lo suyo, en j.pareja_viva. Los números, los climas, los temperamentos y los sucesos, en data/datos/relaciones.json.
"""
import random
import zlib

from . import relaciones_comun as RC
from .ajustes import Ajustes
from .formato import euros
from .gente import nombres
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_pareja_altibajos", {
    "objetivo_base": 20, "objetivo_afinidad": 0.6, "retorno_pct": 15, "ruido": 6, "suaves_factor": 0.5, "suelo_suaves": 40,
    "detalle_chispa": 0.6, "detalle_tope": 8, "rutina_dias": 6, "rutina_desde": 50, "rutina_chispa": 3, "trato_dias": 3, "descuido_chispa": 4,
    "detenido_chispa": 10, "hospital_chispa": 6, "busqueda_chispa": 1, "ingreso_chispa": 2, "suceso_pct": 25,
    "hablar_min": 2, "hablar_max": 9, "hablar_mal_pct": 20, "hablar_mal_chispa": 5,
    "rara_vez_factor": 0.35, "descuido_infiel": 0.15, "revancha_infiel": 1.6, "arrepentido_infiel": 0.3, "arrepentido_dias": 30,
    "sigue_pct": 35, "repite_pct": 40, "aventura_dias": 12, "pista_pct": 18, "convive_pistas": 1.5, "cuenta_pct": 4,
    "preguntar_pista": 15, "preguntar_ofende": 5, "detective_precio": 600, "detective_dias": 3, "se_va_pct": 6,
    "descubrir_animo": 15, "descubrir_chispa": 25, "perdon_afinidad": 20, "tiempo_afinidad": 10, "dejar_animo": 10,
    "decidir_chispa": 2,
}, {
    "frases_clima_mejor": [tr("Con {n} las cosas mejoran: {clima}.")],
    "frases_clima_peor": [tr("Con {n} las cosas se tuercen: {clima}.")],
    "frases_hablar_bien": [tr("Os sentáis a hablar de lo vuestro sin prisas. {n} te escucha, y algo se arregla.")],
    "frases_hablar_mal": [tr("Queríais hablar de lo vuestro y ha acabado en discusión. {n} se va a dar una vuelta.")],
    "frases_hablar_hoy": [tr("Hoy ya habéis hablado de lo vuestro. Dale tiempo.")],
    "frases_pista": [tr("{n} llega tarde y no dice de dónde viene.")],
    "frases_cuenta": [tr("Alguien que os conoce te cuenta que vio a {n} con {otro}, y no parecían amigos.")],
    "frases_confiesa": [tr("{n} no puede más y te lo cuenta: ha estado viéndose con {otro}.")],
    "frases_confiesa_sola": [tr("{n} te pide que os sentéis. Con la voz rota, te confiesa que ha estado con {otro}.")],
    "frases_detective": [tr("El detective te entrega su informe: {n} se ha estado viendo con {otro}.")],
    "frases_detective_nada": [tr("El detective te entrega su informe: {n} hace su vida de siempre. No hay nadie más.")],
    "frases_detective_sigue": [tr("Has contratado a un detective para que siga a {n} unos días.")],
    "frases_niega": [tr("«¿Cómo puedes pensar eso?», te dice {n}, dolid{o}. «No hay nadie más.»")],
    "frases_preguntar_hoy": [tr("Hoy ya se lo has preguntado. Insistir solo lo empeoraría.")],
    "frases_decidir": [tr("Lo que hagas, lo decides en su ficha de Vida social: perdonarle, pedirle tiempo o dejarlo.")],
    "frases_perdonas": [tr("Le perdonas. {n} llora y te promete que no volverá a pasar. Lo vuestro tardará en curarse.")],
    "frases_tiempo": [tr("Le pides tiempo. {n} asiente sin decir nada. Seguís juntos, pero algo se ha roto.")],
    "frases_dejas": [tr("Lo dejas con {n}. No hay vuelta atrás.")],
    "frases_se_va": [tr("{n} te dice que lo vuestro se acabó: se va con {otro}.")],
}, cero=("retorno_pct", "ruido", "detalle_chispa", "detalle_tope", "rutina_chispa", "descuido_chispa", "detenido_chispa", "hospital_chispa",
         "busqueda_chispa", "ingreso_chispa", "suceso_pct", "hablar_min", "hablar_mal_pct", "hablar_mal_chispa", "descuido_infiel", "arrepentido_infiel",
         "sigue_pct", "repite_pct", "pista_pct", "cuenta_pct", "preguntar_pista", "preguntar_ofende", "detective_precio", "se_va_pct",
         "descubrir_animo", "perdon_afinidad", "tiempo_afinidad", "dejar_animo", "decidir_chispa", "objetivo_base", "suelo_suaves", "descubrir_chispa"))

ALTIBAJOS = ("normales", "suaves", "no")
INFIEL = ("rara_vez", "a_veces", "no")

# Lo de serie, por si faltan los datos: los climas de mejor a peor y un temperamento.
CLIMAS_SERIE = [
    {"id": "racha", "nombre": tr("pasáis una racha muy buena"), "desde": 78, "afinidad": 1, "animo": 1, "infiel": 0.4},
    {"id": "bien", "nombre": tr("os va bien"), "desde": 55, "afinidad": 0, "animo": 0, "infiel": 1.0},
    {"id": "rutina", "nombre": tr("estáis en la rutina, con algo de aburrimiento"), "desde": 40, "afinidad": 0, "animo": 0, "infiel": 1.8},
    {"id": "tension", "nombre": tr("hay tensión entre vosotros"), "desde": 22, "afinidad": -1, "animo": -1, "infiel": 2.5},
    {"id": "crisis", "nombre": tr("estáis en crisis"), "desde": 0, "afinidad": -2, "animo": -2, "infiel": 3.5},
]
TEMPERAMENTO_SERIE = {"id": "estable", "volatil": 0.6, "aburre": 0.7, "infiel": 0.15, "confiesa": 50, "confiesa_sola": 2, "discreto": 1.0}
_MALOS = ("tension", "crisis")


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError):
        return serie


def _n(v, defecto=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return defecto


def activo(p):
    return not getattr(p, "en_servidor", False) and p.vida_sentimental()


def altibajos(p):
    return activo(p) and _cfg(p, "pareja_altibajos", "normales") in ("normales", "suaves")


def infiel_activo(p):
    return activo(p) and _cfg(p, "pareja_infiel", "rara_vez") in ("rara_vez", "a_veces")


def grado(p):
    return AJ("suaves_factor") if _cfg(p, "pareja_altibajos", "normales") == "suaves" else 1.0


def climas(p):
    lista = RC.datos(p, "climas_pareja") or CLIMAS_SERIE
    return sorted(lista, key=lambda c: -_n(c.get("desde")))


def clima_de(p, chispa):
    return next((c for c in climas(p) if chispa >= _n(c.get("desde"))), climas(p)[-1])


def temperamento_de(p, pers):
    """Cómo es en pareja: el de su ficha; a quien no lo trae, uno de los de los datos, siempre el mismo."""
    todos = RC.datos(p, "temperamentos_pareja")
    if not todos:
        return TEMPERAMENTO_SERIE
    pers = pers or {}
    ident = RC.rasgo(p, pers, "temperamento")
    t = next((x for x in todos if x["id"] == ident), None)
    if t is None and pers.get("id"):
        t = random.Random(zlib.crc32(("temperamento:" + str(pers["id"])).encode("utf-8"))).choice(todos)
    return t or todos[0]


def objetivo(r):
    """Hacia dónde tira la chispa: lo que os queréis."""
    return max(0.0, min(100.0, AJ("objetivo_base") + _n(r.get("afinidad"), 50) * AJ("objetivo_afinidad")))


@registrar
class ParejaAltibajos(Subsistema):
    nombre = "pareja_altibajos"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("detenido", lambda **_: self._vida(-AJ("detenido_chispa")))
        eventos.escuchar("caes", lambda **_: self._vida(-AJ("hospital_chispa")))
        eventos.escuchar("gran_ingreso", lambda **_: self._vida(AJ("ingreso_chispa")))
        self.azar = random.Random()

    @property
    def st(self):
        return self.j.pareja_viva

    def _pareja(self):
        """(pid, persona, relación) de tu pareja de ahora, o None."""
        p, j = self.p, self.j
        if not activo(p) or not j.pareja:
            return None
        pers = p.persona_social(j.pareja)
        r = j.relaciones.get(j.pareja)
        if pers is None or not isinstance(r, dict) or r.get("estado") != "pareja":
            return None
        return j.pareja, pers, r

    # ------------------------------------------------------------------ la chispa y el clima
    def estado(self, pid, r=None):
        e = self.st.climas.get(pid)
        if not isinstance(e, dict):
            r = r if r is not None else self.p.relacion(pid)
            e = self.st.climas[pid] = {"chispa": round(objetivo(r), 1), "clima": "", "rutina": 0, "afin": int(_n(r.get("afinidad"), 50))}
        return e

    def chispa(self, pid):
        r = self.j.relaciones.get(pid) or {}
        return _n(self.estado(pid, r).get("chispa"), 50) if altibajos(self.p) else objetivo(r)

    def clima(self, pid):
        return clima_de(self.p, self.chispa(pid))

    def clima_txt(self, pid):
        """Cómo estáis ahora, para la ficha y la conversación: vacío si no hay altibajos o no es tu pareja."""
        if not altibajos(self.p) or self.j.pareja != pid:
            return ""
        return str(self.clima(pid).get("nombre", ""))

    def empujar(self, pid, n):
        """Algo que acerca o aleja a tu pareja (lo que pasa en tu vida, tu banda, tu oficio). Sin altibajos, toca un poco la afinidad."""
        if not n:
            return
        if altibajos(self.p):
            e = self.estado(pid)
            e["chispa"] = max(0.0, min(100.0, _n(e.get("chispa"), 50) + n * grado(self.p)))
        else:
            r = self.p.relacion(pid)
            r["afinidad"] = max(0, min(100, int(round(_n(r.get("afinidad"), 50) + n / 3.0))))

    def _vida(self, n):
        x = self._pareja()
        if x is not None:
            self.empujar(x[0], n)

    def _al_dia(self, dia=None):
        x = self._pareja()
        for pid in [k for k in self.st.aventuras if not x or k != x[0]]:
            del self.st.aventuras[pid]                           # lo de una pareja que ya no lo es se queda en el pasado
        if x is None:
            return
        self._detective_dia()
        pid, pers, r = x
        avisos = []
        if altibajos(self.p):
            self._clima_dia(pid, pers, r, avisos)
        if infiel_activo(self.p):
            self._infiel_dia(pid, pers, r, avisos)
        for t in avisos:
            if t:
                self.p.decir(t)

    def _clima_dia(self, pid, pers, r, avisos):
        p, j = self.p, self.j
        e = self.estado(pid, r)
        t = temperamento_de(p, pers)
        g = grado(p)
        chispa = _n(e.get("chispa"), 50)
        af = int(_n(r.get("afinidad"), 50))
        delta = (objetivo(r) - chispa) * AJ("retorno_pct") / 100.0
        delta += self.azar.gauss(0.0, AJ("ruido") * _n(t.get("volatil"), 1)) * g
        gana = af - int(_n(e.get("afin"), af))
        if gana > 0:
            delta += min(AJ("detalle_tope"), gana * AJ("detalle_chispa"))
            e["rutina"] = 0
        else:
            e["rutina"] = int(_n(e.get("rutina"), 0)) + 1
        if e["rutina"] >= AJ("rutina_dias") and chispa >= AJ("rutina_desde"):
            delta -= AJ("rutina_chispa") * _n(t.get("aburre"), 1) * g
        if p.dia - int(_n(r.get("ultimo"), p.dia)) >= AJ("trato_dias"):
            delta -= AJ("descuido_chispa") * g
        if j.estrellas:
            delta -= min(3, int(j.estrellas)) * AJ("busqueda_chispa") * g
        if self.azar.random() * 100 < AJ("suceso_pct") * g:
            s = self._suceso(chispa)
            if s is not None:
                delta += _n(s.get("chispa")) * g
                avisos.append(RC.frase(s.get("frases"), pers, rng=self.azar))
                p.son("afinidad_sube" if _n(s.get("chispa")) >= 0 else "afinidad_baja", cat="interfaz", vol=0.5)
        e["chispa"] = round(max(0.0, min(100.0, chispa + delta)), 1)
        cl = clima_de(p, e["chispa"])
        n = int(round(_n(cl.get("afinidad"))))
        if n < 0 and g < 1:
            n = -1 if af > AJ("suelo_suaves") else 0                # con suaves, el clima solo no os lleva a romper
        if n:
            r["afinidad"] = max(0, min(100, af + n))
        e["afin"] = int(r["afinidad"])
        if cl.get("animo"):
            p.cambiar_animo(_n(cl.get("animo")) * g)
        antes = e.get("clima") or ""
        if cl["id"] != antes:
            e["clima"] = cl["id"]
            e["desde"] = p.dia
            if antes:
                ids = [c["id"] for c in climas(p)]
                mejor = antes in ids and ids.index(cl["id"]) < ids.index(antes)
                p.son("afinidad_sube" if mejor else "afinidad_baja", cat="interfaz", vol=0.6)
                lista = cl.get("frases") or AJ.lista("frases_clima_mejor" if mejor else "frases_clima_peor")
                avisos.append(RC.frase(lista, pers, rng=self.azar, clima=cl.get("nombre", "")))

    def _suceso(self, chispa):
        lista = [s for s in RC.datos(self.p, "sucesos_pareja")
                 if _n(s.get("desde"), 0) <= chispa <= _n(s.get("hasta"), 100) and s.get("frases")]
        return self.azar.choice(lista) if lista else None

    # ------------------------------------------------------------------ que te sea infiel
    def aventura(self, pid):
        a = self.st.aventuras.get(pid)
        return a if isinstance(a, dict) else None

    def _otro(self, pers):
        """Con quién: alguien de un sexo que le atrae (si su perfil lo dice; si no, el tuyo)."""
        gusta = str(pers.get("le_gustan") or "")
        g = self.azar.choice("hm") if gusta == "todos" else gusta if gusta in ("h", "m") else (self.j.genero if self.j.genero in ("h", "m") else "h")
        return self.azar.choice(list(nombres(g)) or [tr("otra persona")])

    def _infiel_dia(self, pid, pers, r, avisos):
        p = self.p
        a = self.aventura(pid)
        t = temperamento_de(p, pers)
        cl = self.clima(pid)
        if a is not None and a.get("decidir"):
            self.empujar(pid, -AJ("decidir_chispa"))             # mientras no decides, pesa
            return
        if a is None:
            prob = _n(t.get("infiel")) * _n(cl.get("infiel"), 1) * (AJ("rara_vez_factor") if _cfg(p, "pareja_infiel", "rara_vez") == "rara_vez" else 1.0)
            prob *= self.azar.expovariate(1.0)                   # la ocasión: casi nunca, y de pronto sí
            prob *= 1.0 + max(0, p.dia - int(_n(r.get("ultimo"), p.dia)) - 2) * AJ("descuido_infiel")
            if int(_n(r.get("desconfia_hasta"), 0)) > p.dia:
                prob *= AJ("revancha_infiel")                    # le fuiste infiel tú, hace poco
            if int(_n(self.estado(pid, r).get("arrepentido"), -1)) >= p.dia:
                prob *= AJ("arrepentido_infiel")
            prob *= p.sis.pareja_banda.factor_infiel(pid)        # en tu banda hay más ocasiones (pareja_banda.py)
            if self.azar.random() * 100 < prob:
                self.st.aventuras[pid] = {"dia": p.dia, "ultimo": p.dia, "otro": self._otro(pers), "veces": 1, "pistas": 0,
                                          "sigue": self.azar.random() * 100 < AJ("sigue_pct"), "sabida": False}
            return
        if p.dia - int(_n(a.get("ultimo"), p.dia)) > AJ("aventura_dias"):
            del self.st.aventuras[pid]                           # no se ha sabido: se queda en secreto para siempre
            p.j.stats["pareja_secretos"] = p.j.stats.get("pareja_secretos", 0) + 1
            return
        if a.get("sigue") and self.azar.random() * 100 < AJ("repite_pct"):
            a["veces"] = int(_n(a.get("veces"), 1)) + 1
            a["ultimo"] = p.dia
        discreto = max(0.1, _n(t.get("discreto"), 1))
        remordimiento = 2.0 if cl["id"] not in _MALOS else 1.0      # cuando os va bien, le pesa más
        convive = AJ("convive_pistas") if self.j.convive == pid else 1.0
        if self.azar.random() * 100 < _n(t.get("confiesa_sola"), 2) * remordimiento:
            avisos.append(self.descubrir(pid, pers, "confiesa_sola"))
        elif self.azar.random() * 100 < AJ("cuenta_pct") / discreto:
            avisos.append(self.descubrir(pid, pers, "cuenta"))
        elif self.azar.random() * 100 < AJ("pista_pct") * convive / discreto:
            a["pistas"] = int(_n(a.get("pistas"), 0)) + 1
            p.son("animo_baja", cat="interfaz", vol=0.5)
            avisos.append(RC.frase(AJ.lista("frases_pista"), pers, rng=self.azar))
        elif a.get("sigue") and cl["id"] in _MALOS and self.azar.random() * 100 < AJ("se_va_pct"):
            del self.st.aventuras[pid]
            RC.te_deja(p, pid, RC.frase(AJ.lista("frases_se_va"), pers, rng=self.azar, otro=a.get("otro", "")))

    def descubrir(self, pid, pers, como):
        """Te enteras. Devuelve lo que se dice: cómo, y que lo decides en su ficha."""
        p = self.p
        a = self.aventura(pid)
        if a is None:
            return ""
        a.update(sabida=True, decidir=True, como=como)
        e = self.estado(pid)
        e["chispa"] = min(_n(e.get("chispa"), 50), AJ("descubrir_chispa"))
        p.son("animo_baja", cat="interfaz")
        p.cambiar_animo(-AJ("descubrir_animo"))
        p.j.stats["pareja_infiel"] = p.j.stats.get("pareja_infiel", 0) + 1
        clave = {"confiesa_sola": "frases_confiesa_sola", "cuenta": "frases_cuenta", "detective": "frases_detective"}.get(como, "frases_confiesa")
        return RC.frase(AJ.lista(clave), pers, rng=self.azar, otro=a.get("otro", "")) + " " + RC.frase(AJ.lista("frases_decidir"), pers)

    def preguntar(self, pid, pers):
        """Cara a cara, una vez al día: si hay alguien más. Si no lo confiesa, se ofende igual que si no hubiera nada."""
        p = self.p
        r = p.relacion(pid)
        if p._hecho_hoy(r, "pa_preguntar"):
            return RC.frase(AJ.lista("frases_preguntar_hoy"), pers)
        a = self.aventura(pid)
        t = temperamento_de(p, pers)
        if a is not None and not a.get("sabida"):
            if self.azar.random() * 100 < _n(t.get("confiesa"), 50) + int(_n(a.get("pistas"), 0)) * AJ("preguntar_pista"):
                return self.descubrir(pid, pers, "preguntas")
        p.sumar_afinidad(pid, -AJ.entero("preguntar_ofende"))
        self.empujar(pid, -AJ("preguntar_ofende"))
        return RC.frase(AJ.lista("frases_niega"), pers, rng=self.azar)

    def contratar_detective(self, pid, pers):
        p = self.p
        if not p.pagar(AJ.entero("detective_precio")):
            return ""
        self.st.detective = {"pid": pid, "hasta": p.dia + AJ.entero("detective_dias")}
        p.son("camara_foto", cat="interfaz", vol=0.6)
        return RC.frase(AJ.lista("frases_detective_sigue"), pers)

    def _detective_dia(self):
        d = self.st.detective
        if not isinstance(d, dict) or not d.get("pid") or int(_n(d.get("hasta"), 0)) > self.p.dia:
            return
        self.st.detective = {}
        pid = d["pid"]
        pers = self.p.persona_social(pid)
        if pers is None or self.j.pareja != pid:
            return
        a = self.aventura(pid)
        if a is not None and not a.get("sabida"):
            self.p.decir(self.descubrir(pid, pers, "detective"))
        else:
            self.p.decir(RC.frase(AJ.lista("frases_detective_nada"), pers))

    def decidir(self, pid, pers, que):
        """Perdonarle, pedirle tiempo o dejarlo."""
        p, j = self.p, self.j
        self.st.aventuras.pop(pid, None)
        r = p.relacion(pid)
        e = self.estado(pid, r)
        af = int(_n(r.get("afinidad"), 50))
        if que == "dejar":
            p.decir(RC.frase(AJ.lista("frases_dejas"), pers))
            p.cambiar_animo(-AJ("dejar_animo"))
            if p.sep_separar(pid, "tu"):                         # casados y con la opción: os separáis (divorcio.py)
                return
            p.marcar_ruptura(r)
            r["afinidad"] = max(0, af - 40)
            r.pop("compromiso", None)
            j.pareja = ""
            if j.convive == pid:
                p.fin_convivencia("sola", callar=True)
            p.son("ruptura", cat="interfaz")
            return
        perder = AJ.entero("perdon_afinidad" if que == "perdonar" else "tiempo_afinidad")
        r["afinidad"] = max(min(af, 35), af - perder)            # lo decides tú: no rompe por su cuenta esa misma noche
        e["chispa"] = min(_n(e.get("chispa"), 50), 30.0 if que == "perdonar" else 15.0)
        e["arrepentido"] = p.dia + AJ.entero("arrepentido_dias")
        p.son("afinidad_baja", cat="interfaz")
        p.decir(RC.frase(AJ.lista("frases_perdonas" if que == "perdonar" else "frases_tiempo"), pers))

    def hablar(self, pid, pers):
        """Hablar de lo vuestro, cara a cara, una vez al día: suele ayudar; a veces acaba en discusión."""
        p = self.p
        r = p.relacion(pid)
        if p._hecho_hoy(r, "pa_hablar"):
            return RC.frase(AJ.lista("frases_hablar_hoy"), pers)
        mal = AJ("hablar_mal_pct") * (1.5 if self.clima(pid)["id"] == "crisis" else 1.0)
        if self.azar.random() * 100 < mal:
            self.empujar(pid, -AJ("hablar_mal_chispa"))
            p.son("afinidad_baja", cat="interfaz")
            return RC.frase(AJ.lista("frases_hablar_mal"), pers, rng=self.azar)
        self.empujar(pid, self.azar.uniform(AJ("hablar_min"), AJ("hablar_max")))
        p.son("afinidad_sube", cat="interfaz")
        return RC.frase(AJ.lista("frases_hablar_bien"), pers, rng=self.azar)

    # ------------------------------------------------------------------ en su ficha
    def estado_txt(self, pid):
        """Para la línea de cómo va vuestra relación: «. Ahora, hay tensión entre vosotros»."""
        t = self.clima_txt(pid)
        a = self.aventura(pid) if self.j.pareja == pid else None
        if a is not None and a.get("decidir"):
            t = (t + ". " if t else "") + RC.frase([tr("Sabes que ha estado con {otro}, y aún no has decidido qué hacer")], self.p.persona_social(pid), otro=a.get("otro", ""))
            return ". " + t
        return (". " + tr("Ahora, {clima}").format(clima=t)) if t else ""

    def opciones_ficha(self, pid, pers, cara, refrescar):
        p = self.p
        if self._pareja() is None or self.j.pareja != pid:
            return []
        app = p.app
        ops = []

        def decir(texto):
            if texto:
                app.decir(texto, True)
            refrescar()
        a = self.aventura(pid)
        if a is not None and a.get("decidir"):
            def menu():
                def elige(que):
                    def g():
                        app.cerrar(m)
                        self.decidir(pid, pers, que)
                        if self.j.pareja != pid:
                            app.cerrar()
                        else:
                            refrescar()
                    return g
                m = Menu(app, RC.frase([tr("Qué haces con lo de {n}")], pers), [
                    Opcion(tr("Perdonarle"), elige("perdonar"), ayuda=tr("Seguís juntos. La relación baja y la chispa tarda en volver, pero durante un tiempo es difícil que vuelva a pasar.")),
                    Opcion(tr("Pedirle tiempo"), elige("tiempo"), ayuda=tr("Seguís juntos, pero distanciados: baja la relación y estáis en crisis hasta que lo arregléis.")),
                    Opcion(tr("Dejarlo"), elige("dejar"), ayuda=tr("Lo dejas. Si estáis casados y tienes la separación realista, os separáis.")),
                    Opcion(tr("Pensarlo más"), lambda: app.cerrar(m), ayuda=tr("Mientras no decides, pesa cada día un poco más."))])
                app.abrir(m)
            ops.append(Opcion(RC.frase([tr("Decidir qué haces: {n} ha estado con {otro}")], pers, otro=a.get("otro", "")), menu,
                              ayuda=tr("Te has enterado de que tu pareja ha estado con otra persona. Puedes perdonarle, pedirle tiempo o dejarlo. Se puede hacer también por teléfono.")))
        if cara and altibajos(p) and self.clima(pid)["id"] in ("rutina",) + _MALOS:
            ops.append(Opcion(tr("Hablar de lo vuestro"), lambda: decir(self.hablar(pid, pers)),
                              ayuda=tr("Cara a cara, una vez al día, cuando las cosas no van bien: suele ayudar a salir de la rutina o de la tensión, pero a veces acaba en discusión.")))
        if infiel_activo(p) and (a is None or not a.get("decidir")):
            if cara:
                ops.append(Opcion(tr("Preguntarle si hay alguien más"), lambda: decir(self.preguntar(pid, pers)),
                                  ayuda=tr("Cara a cara, una vez al día. Si hay algo, puede confesarlo, más fácil si has notado pistas; si lo niega, no sabrás si miente. "
                                           "Si no hay nada, se ofende: baja la relación.")))
            d = self.st.detective
            if isinstance(d, dict) and d.get("pid") == pid:
                ops.append(Opcion(tr("Un detective le está siguiendo"), ayuda=tr("En unos días te trae su informe.")))
            else:
                ops.append(Opcion(tr("Contratar a un detective para que le siga: {e}").format(e=euros(AJ.entero("detective_precio"))),
                                  lambda: decir(self.contratar_detective(pid, pers)),
                                  ayuda=tr("Le sigue unos días y te dice si se está viendo con alguien. Tu pareja no se entera.")))
        return ops

    def ia_txt(self, pid):
        """Para la conversación con la IA: cómo estáis últimamente."""
        t = self.clima_txt(pid)
        return tr("Últimamente {clima}.").format(clima=t) if t else ""


def opciones(lista_p, depende):
    """Las opciones, en la vida sentimental (menus_opciones.py)."""
    return [lista_p("pareja_altibajos", tr("Altibajos en la pareja"),
                    {"normales": tr("normales"), "suaves": tr("suaves"), "no": tr("no")},
                    tr("Con normales, que es lo de serie, lo vuestro no se queda siempre igual: hay rachas muy buenas, días normales, rutina y aburrimiento, "
                       "tensión y crisis, que cambian cada día según cómo es tu pareja, lo que os queréis, cómo la tratas (los detalles y las citas la suben; "
                       "la rutina y no veros, la bajan) y lo que pasa en tu vida (si te detienen, si acabas en el hospital o te busca la policía). "
                       "Cada cambio se dice, y se oye en su ficha. Cara a cara, Hablar de lo vuestro ayuda cuando no va bien. En las malas rachas la relación baja "
                       "poco a poco, y si no haces nada puede acabar en ruptura. Con suaves, los vaivenes son la mitad y el clima solo nunca os lleva a romper. "
                       "Con no, como antes: solo cuenta la relación. En un servidor en línea no está."),
                    depende=depende),
            lista_p("pareja_infiel", tr("Tu pareja puede serte infiel"),
                    {"rara_vez": tr("rara vez"), "a_veces": tr("a veces"), "no": tr("no")},
                    tr("Con rara vez, que es lo de serie, tu pareja también te puede ser infiel, aunque es raro. No solo cuando va mal: depende de cómo es "
                       "(su temperamento en pareja), de cómo os va, de cómo la tratas y de la ocasión. Te puedes enterar por pistas, porque alguien te lo cuenta, "
                       "porque lo confiesa, porque se lo preguntas cara a cara o porque contratas a un detective; o no enterarte nunca. Si te enteras, en su "
                       "ficha decides: perdonarle, pedirle tiempo o dejarlo; y si estáis en crisis, a lo mejor te deja por esa persona. Con a veces, pasa más. "
                       "Con no, nunca. Igual para cualquier protagonista y pareja. En un servidor en línea no está."),
                    depende=depende)]
