"""Tu negocio en la bolsa de la Oficina de Empleo (opción «plantilla_oficina»: normal, suave, dura o no).

En la oficina de empleo das de alta tus negocios. Cada día te mandan unas personas que buscan trabajo, con lo que la
oficina cuenta de cada una: las contratas de plantilla (un empleado más del negocio, honrado.hon_empleado) o para cubrir
un turno ese día (un jornal, y si falta alguien de la plantilla, cubre su falta). Cada una tiene su rasgo, que al principio
no conoces: quien trabaja como nadie (y a quien otro negocio quiere llevarse), quien llega tarde, quien se lleva género
poco a poco, quien no tiene experiencia, o quien cumple sin más. Se nota en lo que da el negocio cada medianoche
(negocios_vida.factor). Cuando lo que pasa ya no deja dudas, te toca decidir: despedir, dar otra oportunidad, formar (un
curso y unas horas tuyas) o subir el sueldo. Con suave salen menos problemas; con dura, más y más a menudo.

Las personas viven en la plantilla con nombre de negocios_vida (j.negocios_vida.plantilla), con su rasgo apuntado; lo
demás, en j.plantilla_oficina (estado_vida_honrada.py). Los números, las frases y los rasgos, en data/datos/vida_honrada.json
(ajuste_plantilla_oficina y rasgos_empleado) y en el editor."""
import random

from . import gente, negocios_vida
from . import vida_honrada as VH
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_plantilla_oficina", {
    "candidatos": 3, "turno_sueldo_pct": 12, "refuerzo_pct": 15, "oportunidades_max": 2, "formar_horas": 3,
    "animo_oportunidad": 15, "animo_formar": 10, "suave_mult": 0.5, "dura_mult": 1.6, "historial_max": 12,
}, {
    "frases_alta": [tr("Das de alta {lugar} en la bolsa de la Oficina de Empleo. Cada día te mandan a alguien que busca trabajo: lo ves aquí, en la oficina.")],
    "frases_baja": [tr("Das de baja {lugar} en la bolsa de empleo. Ya no te mandan a nadie.")],
    "frases_contratas": [tr("{n} empieza en {lugar}. Lo que contaron en la oficina: {pista}")],
    "frases_refuerzo": [tr("{n} cubre hoy un turno en {lugar}. Le pagas {euros} de jornal.")],
    "frases_refuerzo_bien": [tr("El turno de {n} en {lugar} salió redondo: se notó en la caja.")],
    "frases_refuerzo_mal": [tr("El turno de {n} en {lugar} no fue bien: {frase}")],
    "frases_refuerzo_ya": [tr("Hoy ya tienes a alguien cubriendo un turno en {lugar}.")],
    "frases_sin_hueco": [tr("En {lugar} no cabe nadie más: mejora el negocio para tener más plantilla.")],
    "frases_sin_candidatos": [tr("Hoy la oficina no tiene a nadie más para {lugar}. Vuelve mañana.")],
    "frases_despides": [tr("Despides a {n}. Recoge sus cosas de {lugar} sin decir mucho.")],
    "frases_se_va": [tr("{n} se despide de {lugar}: se va al otro trabajo. Te da las gracias por todo.")],
    "frases_oportunidad_bien": [tr("Hablas con {n} y le das otra oportunidad. Se le nota en la cara: esta vez va en serio.")],
    "frases_oportunidad_igual": [tr("Le das otra oportunidad a {n}. Promete que cambiará; ya se verá.")],
    "frases_formar_bien": [tr("Echas {horas} horas enseñando a {n} cómo se hacen las cosas en {lugar}, y le pagas un curso. Ha aprendido.")],
    "frases_formar_igual": [tr("Echas {horas} horas con {n} y le pagas un curso, pero no parece que vaya a cambiar.")],
    "frases_retienes": [tr("Le subes el sueldo a {n} con {euros} de una vez. Se queda en {lugar}, y contento.")],
    "frases_asunto_aviso": [tr("Tienes que decidir qué haces con {n}: en {lugar}, o en el móvil, Vida honrada.")],
}, cero=("refuerzo_pct", "animo_oportunidad", "animo_formar", "oportunidades_max", "formar_horas"))

DECISIONES = ("despedir", "oportunidad", "formar", "retener")


def nivel(p):
    return VH.nivel(p, "plantilla_oficina")


def activo(p):
    return nivel(p) != "no" and negocios_vida.activo(p)


def rasgo(ident):
    return VH.ficha("rasgos", ident) or {}


def _mult(p):
    return {"suave": AJ("suave_mult"), "dura": AJ("dura_mult")}.get(nivel(p), 1.0)


@registrar
class PlantillaOficina(Subsistema):
    nombre = "plantilla_oficina"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.plantilla_oficina

    # ------------------------------------------------------------------ la gente
    def gente(self, l):
        """Las personas de la plantilla de un negocio que llegaron por la oficina (las que tienen rasgo)."""
        return [x for x in self.p.sis.negocios.plantilla(l) if x.get("rasgo")]

    def persona(self, l, uid):
        return next((x for x in self.gente(l) if x.get("uid") == uid), None)

    def asuntos(self):
        """Lo que tienes que decidir: [(lugar, persona)]. Quita los de quien ya no está."""
        out, vivos = [], []
        for a in self.st.asuntos:
            l = self.p.lugares.get(a.get("lid"))
            x = self.persona(l, a.get("uid")) if l is not None and l.id in self.j.propiedades else None
            if x is not None:
                out.append((l, x))
                vivos.append(a)
        self.st.asuntos = vivos
        return out

    def describir(self, x):
        r = rasgo(x["rasgo"])
        como = r.get("nombre", "") if x.get("conocido") else tr("aún no sabes cómo trabaja")
        return tr("{n}: {como}. Ánimo {a}").format(n=x["n"], como=como, a=int(x.get("animo", 70)))

    def _apuntar(self, texto):
        self.st.historial = (self.st.historial + [texto])[-AJ.entero("historial_max"):]

    # ------------------------------------------------------------------ la bolsa de empleo
    def registrado(self, l):
        return l.id in self.st.registrados

    def alta(self, l):
        p = self.p
        if self.registrado(l):
            self.st.registrados.remove(l.id)
            self.st.candidatos.pop(l.id, None)
            p.son("menu_borde", cat="interfaz")
            return p.app.decir(AJ.frase("frases_baja", lugar=l.nombre), True)
        self.st.registrados.append(l.id)
        p.son("sello_documentos", cat="interfaz")
        p.app.decir(AJ.frase("frases_alta", lugar=l.nombre), True)

    def _nuevo(self, rng):
        g = rng.choice("hm")
        ops = [r for r in VH.tabla("rasgos") if VH.num(r, {"suave": "peso_suave", "dura": "peso_dura"}.get(nivel(self.p), "peso")) > 0]
        if not ops:
            return None
        clave = {"suave": "peso_suave", "dura": "peso_dura"}.get(nivel(self.p), "peso")
        r = rng.choices(ops, weights=[VH.num(x, clave) for x in ops])[0]
        pistas = [str(t) for t in (r.get("pistas") or []) if str(t).strip()] or [tr("No cuenta gran cosa de sí.")]
        return {"n": rng.choice(gente.nombres(g) or ["Alex"]), "g": g, "rasgo": r["id"], "pista": rng.choice(pistas)}

    def candidatos(self, l, rng=random):
        """Los que manda hoy la oficina para este negocio. Se renuevan cada día."""
        st = self.st
        if st.dia_candidatos != self.p.dia:
            st.dia_candidatos = self.p.dia
            st.candidatos = {}
        if l.id not in st.candidatos:
            st.candidatos[l.id] = [c for c in (self._nuevo(rng) for _ in range(AJ.entero("candidatos"))) if c]
        return st.candidatos[l.id]

    def contratar(self, l, c):
        p = self.p
        e = p.hon_emp(l)
        if int(e["emp"]) >= p.hon_max_empleados(e):
            p.app.son("error")
            return p.app.decir(AJ.frase("frases_sin_hueco", lugar=l.nombre), True)
        p.hon_empleado(l, 1)
        lista = p.sis.negocios.plantilla(l)
        x = lista[-1]
        x.update(n=c["n"], g=c["g"], rasgo=c["rasgo"], uid=f"{p.dia}-{random.randrange(10 ** 9)}", inc=0, op=0, conocido=False, animo=70)
        self._quitar_candidato(l, c)
        p.son("mision_ok", cat="interfaz")
        texto = AJ.frase("frases_contratas", n=c["n"], lugar=l.nombre, pista=c.get("pista", ""))
        self._apuntar(texto)
        p.decir(texto)

    def _quitar_candidato(self, l, c):
        lista = self.st.candidatos.get(l.id) or []
        if c in lista:
            lista.remove(c)

    def jornal(self, l):
        return max(1, int(int(l.get("ingresos", 0) or 0) * AJ("turno_sueldo_pct") / 100.0))

    def refuerzo(self, l, c, rng=random):
        """Que cubra un turno hoy: un jornal; se nota en la caja de esta jornada y, si falta alguien, cubre su falta."""
        p, st = self.p, self.st
        if (st.refuerzos.get(l.id) or {}).get("dia") == p.dia:
            p.app.son("menu_borde")
            return p.app.decir(AJ.frase("frases_refuerzo_ya", lugar=l.nombre), True)
        jornal = self.jornal(l)
        if not p.pagar(jornal):
            return None
        r = rasgo(c["rasgo"])
        efecto = AJ("refuerzo_pct") + VH.num(r, "rinde_pct")
        frase = ""
        if VH.num(r, "incidencia_pct") > 0 and rng.random() * 100 < VH.num(r, "incidencia_pct") * _mult(p):
            efecto -= VH.num(r, "incidencia_resta")
            frase = VH.hueco(rng.choice(r.get("frases_incidencia") or [""]), n=c["n"], lugar=l.nombre)
        faltan = self.j.negocios_vida.faltan
        if faltan.get(l.id):
            faltan[l.id] -= 1
        st.hoy[l.id] = st.hoy.get(l.id, 1.0) * max(0.0, 1 + efecto / 100.0)
        st.refuerzos[l.id] = {"n": c["n"], "g": c["g"], "rasgo": c["rasgo"], "dia": p.dia, "bien": not frase, "frase": frase}
        self._quitar_candidato(l, c)
        p.son("jornada", cat="interfaz")
        p.decir(AJ.frase("frases_refuerzo", n=c["n"], lugar=l.nombre, euros=euros(jornal)))

    # ------------------------------------------------------------------ cada medianoche
    def factor(self, l):
        """Lo que multiplica la caja de un negocio esta medianoche por la gente de la oficina (negocios_vida.factor)."""
        if not activo(self.p):
            return 1.0
        return float(self.st.hoy.get(getattr(l, "id", ""), 1.0))

    def _al_dia(self, dia, rng=random):
        p, st = self.p, self.st
        for lid, r in list(st.refuerzos.items()):
            l = p.lugares.get(lid)
            if l is not None and r.get("dia") == dia - 1:
                p.decir(AJ.frase("frases_refuerzo_bien", n=r["n"], lugar=l.nombre) if r.get("bien") else AJ.frase("frases_refuerzo_mal", n=r["n"], lugar=l.nombre, frase=r.get("frase", "")))
            if r.get("dia", -1) < dia:
                del st.refuerzos[lid]
        st.hoy = {}
        if not activo(p):
            return
        m = _mult(p)
        for lid in list(self.j.propiedades):
            l = p.lugares.get(lid)
            if l is None or l.tipo != "negocio":
                continue
            f = 1.0
            for x in self.gente(l):
                r = rasgo(x["rasgo"])
                f *= max(0.0, 1 + VH.num(r, "rinde_pct") / 100.0)
                if VH.num(r, "incidencia_pct") <= 0 or rng.random() * 100 >= VH.num(r, "incidencia_pct") * m:
                    continue
                f *= max(0.0, 1 - VH.num(r, "incidencia_resta") / 100.0)
                x["inc"] = int(x.get("inc", 0)) + 1
                frases = r.get("frases_incidencia") or []
                if frases:
                    p.decir(VH.hueco(rng.choice(frases), n=x["n"], lugar=l.nombre))
                if x["inc"] >= VH.num(r, "descubre", 99) and not any(a.get("uid") == x.get("uid") for a in st.asuntos):
                    x["conocido"] = True
                    st.asuntos.append({"lid": lid, "uid": x["uid"]})
                    p.son("movil_vibra", cat="interfaz")
                    asunto = VH.hueco(rng.choice(r.get("frases_asunto") or [""]), n=x["n"], lugar=l.nombre, veces=x["inc"])
                    self._apuntar(asunto)
                    p.decir(asunto + " " + AJ.frase("frases_asunto_aviso", n=x["n"], lugar=l.nombre))
            st.hoy[lid] = f

    # ------------------------------------------------------------------ decidir
    def decisiones(self, x):
        r = rasgo(x["rasgo"])
        return [d for d in (r.get("decisiones") or ["despedir"]) if d in DECISIONES]

    def decidir(self, l, x, que, rng=random):
        p = self.p
        r = rasgo(x["rasgo"])
        n = x["n"]
        if que == "despedir":
            lista = p.sis.negocios.plantilla(l)
            lista.remove(x)
            lista.append(x)                                      # al final: honrado quita al último
            se_va = "retener" in self.decisiones(x)
            p.hon_empleado(l, -1)
            texto = AJ.frase("frases_se_va" if se_va else "frases_despides", n=n, lugar=l.nombre)
        elif que == "oportunidad":
            x["op"] = int(x.get("op", 0)) + 1
            x["inc"] = 0
            x["animo"] = min(100, int(x.get("animo", 70)) + AJ.entero("animo_oportunidad"))
            if r.get("corrige_a") and rng.random() * 100 < VH.num(r, "oportunidad_pct"):
                x["rasgo"] = r["corrige_a"]
                texto = AJ.frase("frases_oportunidad_bien", n=n, lugar=l.nombre)
            else:
                texto = AJ.frase("frases_oportunidad_igual", n=n, lugar=l.nombre)
        elif que == "formar":
            if not p.pagar(int(VH.num(r, "formar_precio"))):
                return None
            horas = AJ.entero("formar_horas")
            if horas:
                p.pasar_horas(horas)
            x["inc"] = 0
            x["animo"] = min(100, int(x.get("animo", 70)) + AJ.entero("animo_formar"))
            if r.get("corrige_a") and rng.random() * 100 < VH.num(r, "formar_pct"):
                x["rasgo"] = r["corrige_a"]
                texto = AJ.frase("frases_formar_bien", n=n, lugar=l.nombre, horas=horas)
            else:
                texto = AJ.frase("frases_formar_igual", n=n, lugar=l.nombre, horas=horas)
        else:
            precio = int(VH.num(r, "retener_precio"))
            if not p.pagar(precio):
                return None
            x["inc"] = 0
            x["animo"] = 100
            texto = AJ.frase("frases_retienes", n=n, lugar=l.nombre, euros=euros(precio))
        self.st.asuntos = [a for a in self.st.asuntos if a.get("uid") != x.get("uid")]
        self._apuntar(texto)
        p.son("mision_ok" if que != "despedir" else "puerta_salir", cat="interfaz")
        p.decir(texto)
        return texto

    def _texto_decision(self, x, que):
        r = rasgo(x["rasgo"])
        n = x["n"]
        if que == "despedir":
            return tr("Despedir a {n}").format(n=n) if "retener" not in self.decisiones(x) else tr("Dejar que {n} se vaya al otro trabajo").format(n=n)
        if que == "oportunidad":
            quedan = AJ.entero("oportunidades_max") - int(x.get("op", 0))
            return tr("Dar otra oportunidad a {n}: te quedan {q}").format(n=n, q=max(0, quedan))
        if que == "formar":
            return tr("Formar a {n}: {e} y {h} horas tuyas").format(n=n, e=euros(int(VH.num(r, "formar_precio"))), h=AJ.entero("formar_horas"))
        return tr("Subir el sueldo a {n} para que se quede: {e}").format(n=n, e=euros(int(VH.num(r, "retener_precio"))))

    _AYUDA = {"despedir": tr("Se va del negocio. Te ahorras su sueldo; si no tienes a nadie más, el horario ampliado vuelve a ser normal."),
              "oportunidad": tr("Habláis y sigue. Puede que cambie, o que vuelva a pasar; las oportunidades no son infinitas."),
              "formar": tr("Le pagas un curso y echas unas horas con esa persona. Si aprende, deja de pasar; con quien se lleva género, formar sirve de poco."),
              "retener": tr("Le pagas algo más de una vez y se queda: es de lo mejor que tienes.")}

    def menu_asunto(self, l, x, al_cerrar=None):
        p, app = self.p, self.p.app

        def hacer(que):
            def f():
                app.cerrar(m)
                self.decidir(l, x, que)
                if al_cerrar:
                    al_cerrar()
            return f
        ops = [Opcion(self.describir(x), ayuda=tr("Lo que sabes de esta persona: cómo trabaja y su ánimo."))]
        for d in self.decisiones(x):
            if d == "oportunidad" and int(x.get("op", 0)) >= AJ.entero("oportunidades_max"):
                ops.append(Opcion(tr("Ya le has dado todas las oportunidades a {n}").format(n=x["n"]), ayuda=self._AYUDA[d]))
                continue
            ops.append(Opcion(self._texto_decision(x, d), hacer(d), callado=True, ayuda=self._AYUDA[d]))
        ops.append(Opcion(tr("Pensarlo y decidir más tarde"), lambda: app.cerrar(m), ayuda=tr("El asunto sigue pendiente: lo tienes aquí y en el móvil.")))
        m = Menu(app, tr("{n}, en {l}").format(n=x["n"], l=l.nombre), ops)
        app.abrir(m)

    # ------------------------------------------------------------------ los menús
    def menu_candidato(self, l, c, al_cerrar):
        p, app = self.p, self.p.app

        def hacer(f):
            def g():
                app.cerrar(m)
                f(l, c)
                al_cerrar()
            return g
        e = p.hon_emp(l)
        ops = [Opcion(tr("Contratar a {n} de plantilla. Tienes {a} de {b}").format(n=c["n"], a=e["emp"], b=p.hon_max_empleados(e)), hacer(self.contratar), callado=True,
                      ayuda=tr("Entra en la plantilla del negocio como un empleado más: cobra cada día de la caja y el negocio da más. Cómo trabaja de verdad, lo verás.")),
               Opcion(tr("Que cubra un turno hoy: {e} de jornal").format(e=euros(self.jornal(l))), hacer(self.refuerzo), callado=True,
                      ayuda=tr("Solo hoy. Se nota en lo que da el negocio esta medianoche y, si falta alguien de tu plantilla, cubre su falta. Un turno al día por negocio.")),
               Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Sin contratar a nadie."))]
        m = Menu(app, tr("{n}. {pista}").format(n=c["n"], pista=c.get("pista", "")), ops)
        app.abrir(m)

    def menu_candidatos(self, l):
        app = self.p.app

        def ops():
            lista = self.candidatos(l)
            out = [Opcion(tr("{n}. {pista}").format(n=c["n"], pista=c.get("pista", "")), (lambda c=c: self.menu_candidato(l, c, lambda: m.refrescar(False))),
                          ayuda=tr("Lo que cuenta la oficina de esta persona. Intro: contratarla de plantilla o para un turno.")) for c in lista]
            if not out:
                out.append(Opcion(AJ.frase("frases_sin_candidatos", lugar=l.nombre), ayuda=tr("Cada día la oficina manda gente nueva.")))
            return out + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a la bolsa de empleo."))]
        m = Menu(app, tr("Quién te manda la oficina para {l}").format(l=l.nombre), ops)
        app.abrir(m)

    def menu_bolsa(self):
        p, app = self.p, self.p.app

        def ops():
            out = []
            for l in p.negocios_tuyos():
                out.append(Opcion(lambda l=l: tr("{l}: {s}").format(l=l.nombre, s=tr("en la bolsa de empleo") if self.registrado(l) else tr("no está en la bolsa")),
                                  (lambda l=l: (self.alta(l), m.refrescar(False))), callado=True,
                                  ayuda=tr("Intro lo da de alta o de baja. Dado de alta, la oficina te manda gente cada día.")))
                if self.registrado(l):
                    out.append(Opcion(tr("Ver quién te manda la oficina para {l}").format(l=l.nombre), (lambda l=l: self.menu_candidatos(l)),
                                      ayuda=tr("Las personas de hoy, con lo que la oficina cuenta de cada una.")))
            if not out:
                out.append(Opcion(tr("No tienes negocios. Cuando tengas alguno, lo das de alta aquí."), ayuda=tr("Los negocios se compran yendo a ellos.")))
            return out + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a la oficina de empleo."))]
        m = Menu(app, tr("La bolsa de empleo para tus negocios"), ops)
        app.abrir(m)

    def menu_gente(self, l=None):
        p, app = self.p, self.p.app

        def ops():
            out = []
            for lu, x in self.asuntos():
                if l is None or lu is l:
                    out.append(Opcion(tr("Por decidir: {d}, en {l}").format(d=self.describir(x), l=lu.nombre), (lambda lu=lu, x=x: self.menu_asunto(lu, x, lambda: m.refrescar(False))),
                                      ayuda=tr("Ha pasado algo con esta persona y te toca decidir.")))
            for lu in ([l] if l is not None else p.negocios_tuyos()):
                for x in self.gente(lu):
                    out.append(Opcion(tr("{d}, en {l}").format(d=self.describir(x), l=lu.nombre), ayuda=tr("Quien llegó por la Oficina de Empleo.")))
            if not out:
                out.append(Opcion(tr("Nadie de la Oficina de Empleo trabaja en tus negocios"), ayuda=tr("En la oficina de empleo das de alta tus negocios en la bolsa.")))
            out += [Opcion(t, ayuda=tr("Lo último que ha pasado con tu gente.")) for t in reversed(self.st.historial[-5:])]
            return out + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás."))]
        m = Menu(app, tr("Tu gente de la Oficina de Empleo"), ops)
        app.abrir(m)

    def opciones_lugar(self, l):
        p = self.p
        if not activo(p):
            return []
        if l.tipo == "empleo":
            return [Opcion(lambda: tr("La bolsa de empleo para tus negocios: {n} dados de alta").format(n=len([x for x in self.st.registrados if x in p.j.propiedades])), self.menu_bolsa,
                           ayuda=tr("Da de alta tus negocios y la oficina te manda gente cada día, para la plantilla o para cubrir un turno. No es gente perfecta: "
                                    "al tenerla trabajando verás cómo es, y decidirás."))]
        if l.tipo != "negocio" or l.id not in p.j.propiedades or not (self.gente(l) or self.registrado(l)):
            return []
        n = sum(1 for lu, _ in self.asuntos() if lu is l)
        return [Opcion(lambda: tr("Tu gente de la Oficina de Empleo: {n} por decidir").format(n=n) if n else tr("Tu gente de la Oficina de Empleo"), lambda: self.menu_gente(l),
                       ayuda=tr("Quién trabaja aquí, cómo es si ya lo sabes, y lo que tienes que decidir de alguien."))]

    def hay_movil(self):
        return activo(self.p) and bool(self.st.registrados or self.st.asuntos or self.st.historial)

    def opciones_movil(self):
        if not self.hay_movil():
            return []
        n = len(self.asuntos())
        return [Opcion(tr("Tu gente de la Oficina de Empleo: {n} por decidir").format(n=n) if n else tr("Tu gente de la Oficina de Empleo"), self.menu_gente,
                       ayuda=tr("Quién trabaja en tus negocios por la oficina, cómo es cada uno y lo que tienes que decidir."))]
