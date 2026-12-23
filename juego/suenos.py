"""Los sueños de la gente (1.8.3, foro). Opcional: Opciones, Vida, reputación y consecuencias, «Los sueños de la gente»,
con lo orgullosa que es la gente y cada cuánto tiene un sueño nuevo como subopciones.

Cada persona de tu vida social (las de los datos, los perfiles de Brava Cita y la gente de la calle que te dio su
número) tiene uno o varios sueños: tener su propio bar, una moto para ir a trabajar, estudiar en la universidad, un
viaje, quitarse las deudas... Cuando hay algo de confianza te lo cuenta: sale en su ficha, con lo que ya tiene ahorrado.
Ahorra un poco cada día y, con los años, lo consigue sola; pero la puedes ayudar desde su ficha:

- dándole dinero (una parte o todo lo que falta; para los estudios o un viaje, pagándoselo);
- regalándole un negocio tuyo del tipo que pide (lo mismo que cederlo, issue 74: ceder.py; hace falta su opción);
- regalándole un vehículo de tus garajes, si su sueño es un vehículo.

Decide ella: según su orgullo, lo que os queréis y lo mucho que le das, puede decir que no. Al cumplirse, os acerca
mucho, te sube el ánimo y el prestigio, y se nota en el mundo: su ficha lo cuenta y, si le diste un negocio, es suyo:
al entrar te saluda y te invita. Unos días después tiene otro sueño.

Los números, las frases y los sueños están en data/datos/social_foro.json (secciones suenos_gente y suenos); qué sueños
tiene cada persona, en sus datos (campo «suenos» de las personas de adultos.json y de los perfiles de Brava Cita). En
un servidor en línea no hay vida social, así que tampoco esto.
"""
import random

from . import contenido
from .ajustes import Ajustes
from .i18n import tr

AJ = Ajustes("suenos_gente", {
    "afinidad_minima": 25, "orgullo_base": 30, "orgullo_afinidad": 50, "orgullo_pareja": 25, "orgullo_facil": 0.4, "orgullo_dificil": 1.6,
    "ahorro_dia_pct": 1.0, "afinidad_cumplir": 20, "afinidad_ayuda": 8, "animo_cumplir": 10, "prestigio_cumplir": 2, "rechazo_dias": 1,
    "nuevo_lento": 30, "nuevo_normal": 12, "nuevo_rapido": 4, "invita_animo": 4,
    "plazo_min": 2, "plazo_max": 4, "plazo_semana": 7,
}, {
    "frases_sueno": [tr("{n} te cuenta que su sueño es {sueno}. Ya tiene ahorrado {ahorro} de {total} euros.")],
    "frases_acepta_dinero": [tr("{n} mira el dinero y luego a ti. Se le humedecen los ojos: «No sé qué decir. Gracias.»")],
    "frases_rechaza": [tr("{n} te aparta la mano con suavidad: «No. Esto lo quiero conseguir yo, ¿entiendes?»")],
    "frases_cumplido": [tr("¡{n} lo ha conseguido! Su sueño, {sueno}, ya es de verdad. Te abraza fuerte: «Esto es gracias a ti.»")],
    "frases_cumplido_solo": [tr("Te llega un mensaje de {n}: «¡Lo he conseguido! {Sueno}. Al final, con mucho esfuerzo.»")],
    "frases_negocio": [tr("Le das a {n} las llaves de {local}. Tarda en entenderlo. Luego no deja de reír y de llorar a la vez.")],
    "frases_vehiculo": [tr("Le regalas a {n} tu {coche}. Da tres vueltas a su alrededor antes de atreverse a tocarlo.")],
    "frases_invita": [tr("{n} te escribe: «Pásate por {local} cuando quieras. Tú no pagas aquí nunca.»")],
    "frases_local": [tr("{n} te ve entrar en {local} y viene a abrazarte: «¡Mira quién está aquí! Esta corre de mi cuenta.»")],
    "frases_nuevo": [tr("{n} te cuenta, con brillo en los ojos, que ya tiene otro sueño: {sueno}.")],
    "frases_ya_hoy": [tr("Ya habéis hablado hoy de su sueño. Dale tiempo.")],
    # desde lejos, por el móvil, y cuando el sueño pagado tarda unos días en cumplirse (1.8.4, issue 85)
    "frases_acepta_lejos": [tr("Le haces una transferencia a {n}. Al rato te llama, con la voz rota: «No sé qué decir. Gracias.»")],
    "frases_rechaza_lejos": [tr("{n} te devuelve la transferencia con un mensaje: «No. Esto lo quiero conseguir yo, ¿entiendes?»")],
    "frases_en_camino": [tr("Con esto, {n} ya tiene todo lo que necesita para {sueno}. Le quedan unos días de papeleo y preparativos; cuando esté, te lo cuenta.")],
    "frases_cumplido_lejos": [tr("Te llega un mensaje de {n}: su sueño, {sueno}, ya es de verdad. «Sin ti no lo habría conseguido. La próxima vez que nos veamos, te debo un abrazo.»")],
}, cero=("orgullo_base", "orgullo_afinidad", "orgullo_pareja", "ahorro_dia_pct", "afinidad_cumplir", "afinidad_ayuda", "animo_cumplir", "prestigio_cumplir",
         "rechazo_dias", "invita_animo", "afinidad_minima", "plazo_min", "plazo_max", "plazo_semana"))

TIPOS = ("dinero", "negocio", "vehiculo", "estudios", "viaje")

SUENOS_SERIE = [
    {"id": "bar_propio", "nombre": tr("tener su propio bar"), "tipo": "negocio", "dinero": 12000, "negocios": ["bar_puerto"], "tipos_local": ["bar", "taberna"],
     "cumplido": tr("Tiene su propio bar"), "oficio": tr("Dueñ{o} de su propio bar"), "cualquiera": True},
    {"id": "coche_propio", "nombre": tr("tener un coche propio, aunque sea viejo"), "tipo": "vehiculo", "dinero": 3000, "cumplido": tr("Ya tiene coche propio"), "cualquiera": True},
    {"id": "universidad", "nombre": tr("estudiar en la universidad"), "tipo": "estudios", "dinero": 4500, "cumplido": tr("Estudia en la universidad"), "cualquiera": True},
    {"id": "viaje_japon", "nombre": tr("hacer un viaje a Japón"), "tipo": "viaje", "dinero": 3500, "cumplido": tr("Ha hecho el viaje a Japón de su vida"), "cualquiera": True},
    {"id": "deudas", "nombre": tr("quitarse de encima las deudas"), "tipo": "dinero", "dinero": 2500, "cumplido": tr("Ya no debe nada a nadie"), "cualquiera": True},
]
SUENOS = {}


def _lista_txt(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def configurar(datos):
    SUENOS.clear()
    for x in datos.get("suenos") or []:
        if not isinstance(x, dict) or not x.get("id") or not x.get("nombre"):
            continue
        try:
            dinero = max(1, int(float(x.get("dinero", 1000))))
        except (TypeError, ValueError):
            dinero = 1000
        SUENOS[str(x["id"])] = {"id": str(x["id"]), "nombre": str(x["nombre"]), "tipo": x.get("tipo") if x.get("tipo") in TIPOS else "dinero",
                                "dinero": dinero, "negocios": _lista_txt(x.get("negocios")), "tipos_local": _lista_txt(x.get("tipos_local")),
                                "modelos": _lista_txt(x.get("modelos")), "cumplido": str(x.get("cumplido") or x["nombre"]), "oficio": str(x.get("oficio") or ""),
                                "plazo": "corto" if x.get("plazo") == "corto" else "largo", "cualquiera": bool(x.get("cualquiera"))}
    if not SUENOS:
        for x in SUENOS_SERIE:
            SUENOS[x["id"]] = dict({"oficio": "", "negocios": [], "tipos_local": [], "modelos": [], "plazo": "largo"}, **x)


def activo(p):
    from .mudanza import en_otra_epoca
    return bool(p.cfg["suenos_gente"]) and contenido.permite(p, "suenos") and p.vida_sentimental() and not en_otra_epoca(p)


def regalado_a(p, l):
    """El nombre de quien tiene este negocio porque se lo regalaste para su sueño, o cadena vacía (foro 1047, 1.8.5).
    Desde ese día es suyo: no está en venta, no se le puede presionar para quitárselo y lo que da es suyo, no tuyo."""
    if l is None or p.en_servidor or not hasattr(p, "ced"):
        return ""
    x = p.ced()["cedidos"].get(l.id)
    if not isinstance(x, dict) or x.get("tipo") != "sueno":
        return ""
    limpiar_regalados(p)
    if l.id in p.j.propiedades or l.id in p.j.locales:           # ha vuelto a ser tuyo: ya no es suyo
        return ""
    pers = p.persona_social(x.get("pid")) if x.get("pid") and hasattr(p, "persona_social") else None
    return str((pers or {}).get("nombre") or x.get("a") or "")


def negocio_propio(p, pers):
    """El negocio que le regalaste a esta persona para su sueño y que sigue siendo suyo, o None: desde ese día trabaja allí,
    no en su sitio de antes (1.8.6, foro 1075)."""
    if pers is None or p.en_servidor or not hasattr(p, "ced"):
        return None
    for lid, x in p.ced()["cedidos"].items():
        if isinstance(x, dict) and x.get("tipo") == "sueno" and x.get("pid") == pers.get("id"):
            l = p.lug(lid)
            if l is not None and lid not in p.j.propiedades and lid not in p.j.locales:
                return l
    return None


def oficio_de(p, pers):
    """A qué se dedica desde que cumplió su sueño, si ese sueño le cambió el oficio (campo «oficio» del sueño); si no, "".
    Con varios, el último. Antes la ficha seguía diciendo su empleo de siempre (foro 1381)."""
    if not pers or p.en_servidor:
        return ""
    fichas = p.sf().get("suenos")
    e = fichas.get(pers.get("id")) if isinstance(fichas, dict) else None
    for c in reversed(e.get("cumplidos") or [] if isinstance(e, dict) else []):
        oficio = (SUENOS.get(c.get("id")) or {}).get("oficio")
        if oficio:
            return _h(oficio, pers)
    return ""


def desc_de(p, pers):
    """Quién es, como lo dice su ficha: la primera frase es a qué se dedica, y con el sueño cumplido, su oficio de ahora."""
    desc = str(pers.get("desc") or "")
    oficio = oficio_de(p, pers)
    if not oficio:
        return desc
    resto = desc.partition(". ")[2].strip()
    return f"{oficio}. {resto}".strip()


def limpiar_regalados(p):
    """Un local tomado que regalaste para un sueño y que seguía apuntado como tuyo, con su antiguo dueño y su tributo (partidas
    de antes del arreglo, foro 1073): si lo tomaste antes de regalarlo, deja de ser tuyo. Si lo has vuelto a tomar después,
    es tuyo otra vez."""
    if p.en_servidor or not hasattr(p, "ced"):
        return
    for lid, x in list(p.ced()["cedidos"].items()):
        if not isinstance(x, dict) or x.get("tipo") != "sueno":
            continue
        e = p.j.locales.get(lid)
        if isinstance(e, dict) and int(e.get("dia", 0) or 0) <= int(x.get("dia", 0) or 0):
            p.j.locales.pop(lid, None)


def _h(t, pers, **kw):
    from .familia import huecos
    return huecos(t, pers, **kw)


def frase(k, pers, **kw):
    return _h(AJ.frase(k), pers, **kw)


def suenos_de(pers):
    """Los sueños de esta persona: los de sus datos, los de su perfil de Brava Cita o, si no tiene, uno o dos de los
    que sirven a cualquiera, siempre los mismos para ella."""
    ids = [s for s in _lista_txt(pers.get("suenos")) if s in SUENOS]
    if not ids and pers.get("perfil"):
        from .vida_protagonista import PERFILES
        pf = next((x for x in PERFILES if x.get("id") == pers["perfil"]), None)
        ids = [s for s in _lista_txt((pf or {}).get("suenos")) if s in SUENOS]
    if not ids:
        generales = sorted(k for k, s in SUENOS.items() if s["cualquiera"])
        if generales:
            rng = random.Random("suenos:" + str(pers.get("id")))
            ids = rng.sample(generales, min(len(generales), rng.choice((1, 2))))
    return ids


class Suenos:
    """Mixin de Partida."""

    def sn(self, pid):
        d = self.sf().setdefault("suenos", {})
        e = d.get(pid)
        if not isinstance(e, dict):
            e = d[pid] = {}
        e.setdefault("actual", None)         # el id del sueño de ahora (None: entre uno y otro)
        e.setdefault("ahorro", 0.0)
        e.setdefault("cumplidos", [])        # [{"id", "dia", "local", "coche", "tu"}]
        e.setdefault("nuevo_dia", None)      # el día en que tendrá otro sueño
        e.setdefault("rechazo", -999)
        e.setdefault("empezado", False)
        e.setdefault("cumple_dia", None)     # pagado del todo: el día en que se cumple (1.8.4)
        return e

    def sn_actual(self, pers):
        """El sueño de ahora de esta persona ({ficha} del catálogo), o None."""
        e = self.sn(pers["id"])
        if not e["empezado"]:
            e["empezado"] = True
            ids = suenos_de(pers)
            e["actual"] = ids[0] if ids else None
            if e["actual"]:
                e["ahorro"] = float(random.Random("ahorro:" + str(pers["id"])).randint(5, 35)) * SUENOS[e["actual"]]["dinero"] / 100.0
        return SUENOS.get(e["actual"]) if e["actual"] else None

    def sn_conoce(self, pid):
        """¿Te lo ha contado ya? Con algo de confianza."""
        r = self.j.relaciones.get(pid) or {}
        return int(r.get("afinidad", 0)) >= AJ("afinidad_minima") or self.j.pareja == pid

    def sn_falta(self, pers):
        s = self.sn_actual(pers)
        if s is None:
            return 0
        return max(0, int(round(s["dinero"] - self.sn(pers["id"])["ahorro"])))

    def sn_txt(self, pers):
        """Lo que dice la ficha de su sueño."""
        e = self.sn(pers["id"])
        s = self.sn_actual(pers)
        partes = []
        for c in e["cumplidos"][-2:]:
            ficha = SUENOS.get(c["id"])
            if ficha and not c.get("recuperado"):                # el negocio que volvió a ser tuyo ya no es suyo (recuperar_regalo.py)
                t = ficha["cumplido"]
                l = self.lug(c.get("local")) if c.get("local") else None
                if l is not None:
                    t += tr(", en {local}").format(local=l.nombre)
                if c.get("coche"):
                    t += tr(", {coche}").format(coche=c["coche"])
                partes.append(t + ".")
        if s is None:
            return " ".join(partes) or tr("Ahora mismo no te ha contado ningún sueño.")
        if not self.sn_conoce(pers["id"]):
            return " ".join(partes + [tr("Aún no hay tanta confianza como para que te cuente sus sueños.")])
        if e.get("cumple_dia") is not None:
            partes.append(tr("Su sueño: {sueno}. Ya tiene todo el dinero y lo está preparando: se cumple en {d}.").format(
                sueno=s["nombre"], d=tr("1 día") if int(e["cumple_dia"]) - self.dia <= 1 else tr("{n} días").format(n=int(e["cumple_dia"]) - self.dia)))
            return " ".join(partes)
        partes.append(tr("Su sueño: {sueno}. Lleva ahorrado {ahorro} de {total} euros.").format(sueno=s["nombre"], ahorro=int(e["ahorro"]), total=s["dinero"]))
        return " ".join(partes)

    def sn_orgullo(self, pers, fraccion):
        """Probabilidad, en tanto por ciento, de que diga que no a tu ayuda."""
        r = self.relacion(pers["id"])
        try:
            base = float(pers.get("orgullo", AJ("orgullo_base")))
        except (TypeError, ValueError):
            base = AJ("orgullo_base")
        o = base - AJ("orgullo_afinidad") * int(r.get("afinidad", 0)) / 100.0 - (AJ("orgullo_pareja") if self.j.pareja == pers["id"] else 0)
        o = max(0.0, o) * {"facil": AJ("orgullo_facil"), "dificil": AJ("orgullo_dificil")}.get(self.cfg["suenos_orgullo"], 1.0)
        return max(0.0, min(95.0, o * (0.5 + max(0.0, min(1.0, fraccion)))))

    def _sn_decide(self, pers, fraccion, lejos=False):
        """¿Acepta? Si no, lo dice y no se puede insistir hasta otro día."""
        e = self.sn(pers["id"])
        if self.dia - int(e["rechazo"]) < AJ.entero("rechazo_dias") and AJ.entero("rechazo_dias"):
            return False, frase("frases_ya_hoy", pers)
        if random.random() * 100 < self.sn_orgullo(pers, fraccion):
            e["rechazo"] = self.dia
            return False, frase("frases_rechaza_lejos" if lejos else "frases_rechaza", pers)
        return True, ""

    def sn_juntos(self, pers):
        """¿Estáis juntos de verdad? Si no, lo que se narra es por el móvil (1.8.4, issue 85)."""
        from . import encuentros
        try:
            return encuentros.juntos(self, pers)
        except Exception:
            return False

    def sn_plazo(self):
        """Los días que tarda en cumplirse un sueño pagado del todo: 0, al momento (Opciones, 1.8.4)."""
        v = self.cfg["suenos_plazo"]
        if v == "al_momento":
            return 0
        if v == "una_semana":
            return max(1, AJ.entero("plazo_semana"))
        lo, hi = AJ.entero("plazo_min"), AJ.entero("plazo_max")
        return max(1, random.randint(min(lo, hi), max(lo, hi)))

    def sn_dar_dinero(self, pers, euros):
        """Le das dinero para su sueño. Devuelve (hecho, frase)."""
        s = self.sn_actual(pers)
        if s is None:
            return False, tr("Ahora no tiene ningún sueño para el que haga falta dinero.")
        falta = self.sn_falta(pers)
        euros = max(1, min(int(euros), falta))
        if self.j.dinero < euros:
            self.app.son("error")
            return False, tr("No llevas tanto dinero encima: hacen falta {e} euros.").format(e=euros)
        lejos = not self.sn_juntos(pers)
        ok, t = self._sn_decide(pers, euros / float(s["dinero"]), lejos)
        if not ok:
            return False, t
        self.j.dinero -= euros
        e = self.sn(pers["id"])
        e["ahorro"] = float(e["ahorro"]) + euros
        e["ayudado"] = True
        self.son("sueno_ayuda", cat="interfaz")
        if AJ("afinidad_ayuda"):
            self.sumar_afinidad(pers["id"], max(1, int(round(AJ("afinidad_ayuda") * euros / float(s["dinero"])))))
        t = frase("frases_acepta_lejos" if lejos else "frases_acepta_dinero", pers)
        if e["ahorro"] >= s["dinero"]:
            dias = self.sn_plazo()
            if dias:                                  # pagado del todo: lo prepara unos días y te lo cuenta (1.8.4, issue 85)
                e["cumple_dia"] = self.dia + dias
                t += " " + frase("frases_en_camino", pers, sueno=s["nombre"])
            else:
                t += " " + self._sn_cumplir(pers, s, tu=True, lejos=lejos)
        return True, t

    def sn_negocios_tuyos(self, s):
        """Tus negocios que le sirven: [(lugar, tipo de cesión)]."""
        out = []
        for l in self.mundo.lugares.values():
            tipo = self.ced_tipo(l) if hasattr(self, "ced_tipo") else None
            if tipo == "comprado" and l.id in s["negocios"]:
                out.append((l, tipo))
            elif tipo == "tomado" and l.tipo in s["tipos_local"]:
                out.append((l, tipo))
        return out

    def sn_dar_negocio(self, pers, l):
        """Le regalas un negocio tuyo: lo cedes a ella (ceder.py). Devuelve (hecho, frase)."""
        s = self.sn_actual(pers)
        if s is None or s["tipo"] != "negocio":
            return False, tr("Su sueño no es un negocio.")
        tipo = self.ced_tipo(l)
        if (l, tipo) not in self.sn_negocios_tuyos(s):
            return False, tr("Ese negocio no le sirve para su sueño.")
        motivo = self.ced_motivo(l, tipo)
        if motivo:
            return False, motivo
        ok, t = self._sn_decide(pers, 1.0)
        if not ok:
            return False, t
        tareas = self.ced_tareas(l, tipo)
        for _, cancelar in tareas:
            if cancelar is not None:
                cancelar()
        textos = []
        if tipo == "comprado":
            textos.append(self._ced_comprado(l))
        else:
            self.j.locales.pop(l.id, None)
            if hasattr(self, "tal"):
                self.tal()["mios"].pop(l.id, None)
        self.ced()["cedidos"][l.id] = {"dia": self.dia, "marca": 0.0, "a": pers["nombre"], "tipo": "sueno", "pid": pers["id"], "era": tipo}
        self.ced()["adquirido"].pop(l.id, None)
        self.j.stats["negocios_cedidos"] = self.j.stats.get("negocios_cedidos", 0) + 1
        self.son("ceder_llaves", cat="interfaz")
        textos.append(frase("frases_negocio", pers, local=l.nombre))
        textos.append(self._sn_cumplir(pers, s, tu=True, local=l.id))
        return True, " ".join(t for t in textos if t)

    def sn_vehiculos_tuyos(self, s):
        """Los vehículos de tus garajes que le sirven: [(garaje, ficha)]."""
        out = []
        for g, fichas in self.j.garajes.items():
            for f in fichas:
                m = self.modelos.get(f.get("modelo"))
                if not m or m.get("barco") or m.get("vuela"):
                    continue
                if s["modelos"] and f["modelo"] not in s["modelos"]:
                    continue
                out.append((g, f))
        return out

    def sn_dar_vehiculo(self, pers, garaje, f):
        s = self.sn_actual(pers)
        if s is None or s["tipo"] != "vehiculo":
            return False, tr("Su sueño no es un vehículo.")
        if f not in self.j.garajes.get(garaje, []):
            return False, tr("Ese vehículo ya no está en el garaje.")
        ok, t = self._sn_decide(pers, 1.0)
        if not ok:
            return False, t
        self.j.garajes[garaje].remove(f)
        from .misvehiculos import nombre_completo
        coche = nombre_completo(self, f.get("nombre"), f["modelo"])
        self.son("coche_prestado", cat="interfaz")
        return True, frase("frases_vehiculo", pers, coche=coche) + " " + self._sn_cumplir(pers, s, tu=True, coche=coche)

    def _sn_cumplir(self, pers, s, tu=False, local=None, coche=None, lejos=False):
        """Se cumple su sueño. Devuelve la frase: con lejos, la de su mensaje al móvil."""
        e = self.sn(pers["id"])
        e["cumple_dia"] = None
        e["cumplidos"].append({"id": s["id"], "dia": self.dia, "local": local, "coche": coche, "tu": bool(tu or e.get("ayudado"))})
        e["actual"], e["ahorro"], e["ayudado"] = None, 0.0, False
        dias = {"lento": AJ("nuevo_lento"), "rapido": AJ("nuevo_rapido")}.get(self.cfg["suenos_nuevos"], AJ("nuevo_normal"))
        e["nuevo_dia"] = None if self.cfg["suenos_nuevos"] == "nunca" else self.dia + max(1, int(dias))
        if local:
            e["invitar"] = local
        self.j.stats["suenos_cumplidos"] = self.j.stats.get("suenos_cumplidos", 0) + 1
        self.son("sueno_cumplido", cat="interfaz")
        if tu:
            if AJ("afinidad_cumplir"):
                self.sumar_afinidad(pers["id"], AJ.entero("afinidad_cumplir"))
            if AJ("animo_cumplir"):
                self.cambiar_animo(AJ.entero("animo_cumplir"))
            if AJ("prestigio_cumplir") and hasattr(self, "cambiar_ciudadania"):
                self.cambiar_ciudadania(AJ("prestigio_cumplir"))
            if lejos:
                return frase("frases_cumplido_lejos", pers, Sueno=s["cumplido"], sueno=s["nombre"])
            return frase("frases_cumplido", pers, sueno=s["nombre"])
        return frase("frases_cumplido_solo", pers, Sueno=s["cumplido"], sueno=s["nombre"])

    def sn_dia(self):
        """A medianoche: cada cual ahorra un poco, alguno lo consigue solo, y quien cumplió el suyo tiene otro."""
        if not activo(self):
            return
        for pid in list(self.j.relaciones):
            pers = self.persona_social(pid)
            if pers is None:
                continue
            e = self.sn(pid)
            if e.get("invitar"):
                l = self.lug(e.pop("invitar"))
                if l is not None and self.sn_conoce(pid):
                    self.son("movil", cat="interfaz", vol=0.5)
                    self.decir(frase("frases_invita", pers, local=l.nombre))
            if e["empezado"] and e["actual"] is None:
                if e["nuevo_dia"] is not None and self.dia >= int(e["nuevo_dia"]):
                    hechos = {c["id"] for c in e["cumplidos"]}
                    ids = [s for s in suenos_de(pers) if s not in hechos] or sorted(k for k, s in SUENOS.items() if s["cualquiera"] and k not in hechos)
                    e["nuevo_dia"] = None
                    if ids:
                        e["actual"] = random.choice(ids)
                        e["ahorro"] = 0.0
                continue
            s = self.sn_actual(pers)
            if s is None:
                continue
            if e.get("cumple_dia") is not None:            # lo pagaste tú: llega el día y te escribe (1.8.4)
                if self.dia >= int(e["cumple_dia"]):
                    t = self._sn_cumplir(pers, s, tu=True, lejos=True)
                    self.son("movil", cat="interfaz", vol=0.5)
                    self.decir(t)
                continue
            e["ahorro"] = float(e["ahorro"]) + s["dinero"] * AJ("ahorro_dia_pct") / 100.0 * random.uniform(0.5, 1.5)
            if e["ahorro"] >= s["dinero"]:
                t = self._sn_cumplir(pers, s)
                if self.sn_conoce(pid):
                    self.son("movil", cat="interfaz", vol=0.5)
                    self.decir(t)

    def sn_saludo(self, l, x):
        """Entras en el negocio que le regalaste: te saluda y te invita, una vez al día."""
        pers = self.persona_social(x.get("pid")) or {"nombre": x.get("a", ""), "genero": "m"}
        self.son("sueno_cumplido", cat="interfaz", vol=0.6)
        if AJ("invita_animo"):
            self.j.animo = max(0.0, min(100.0, self.j.animo + AJ("invita_animo")))
        return frase("frases_local", pers, local=l.nombre)
