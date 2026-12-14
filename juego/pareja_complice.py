"""Llevar a tu pareja al lado malo (propuesta en el foro).

Cuando alguien de tu vida social te tiene mucha confianza (tu pareja, con algo menos), en su ficha, cara a cara, le
puedes proponer algo al margen de la ley: llevaros algo de una tienda, un coche aparcado, la caja de un bar al cierre. Lo
que contesta depende de cómo es (su carácter ante la ley, en sus datos: recto, prudente, atrevido o canalla), de lo que
os queréis, de lo grave que sea y de las veces que ya ha ido contigo:

- acepta, y lo hacéis juntos: una escena por partes, con su botín en dinero negro, tu fama en la calle y lo que piensan
  tus vecinos; si sale mal, la policía os ha visto;
- se niega, y se molesta;
- te deja (o se aleja de ti, si no es tu pareja);
- o te denuncia: va a la policía y te empiezan a buscar. Después de eso, no vuelve a ir contigo a nada.

Quien ya ha ido contigo alguna vez te puede acompañar en tu próxima misión: va contigo, y si sale bien os une; si sale
mal, o te detienen delante de esa persona, os enfría.

El carácter de cada persona va en su ficha («complice», en adultos.json y en los perfiles de Brava Cita); a quien te dio
su número en la calle le toca uno, siempre el mismo. Los caracteres, los trabajos y los números, en
data/datos/relaciones.json (caracteres_complice, planes_complice y ajuste_complices), editables en el editor de mods.
Opción «Proponerle a tu pareja el lado malo» (sí, sin denuncias o no). Subsistema p.sis.complices; lo suyo, en
j.complices. Solo sin conexión y con la vida sentimental.
"""
import random
import zlib

from . import relaciones_comun as RC
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_complices", {
    "pareja_minima": 40, "confianza_minima": 65, "afinidad_factor": 0.6, "gravedad_resta": 15, "veces_suma": 10,
    "negativa_afinidad": 8, "deja_afinidad": 30, "denuncia_puntos": 45, "plan_afinidad": 5, "acompana_afinidad": 5,
    "acompana_fallo_afinidad": 4, "detenido_afinidad": 10, "acompana_dias": 2,
}, {
    "frases_ya_hoy": [tr("Hoy ya habéis hablado de eso. Mejor no tentar a la suerte dos veces el mismo día.")],
    "frases_poca_confianza": [tr("{n} todavía no se fía tanto de ti como para algo así. Hace falta mucha confianza.")],
    "frases_acompana_si": [tr("«Cuenta conmigo», te dice {n}. «Avísame cuando empecemos.» Va contigo en tu próxima misión.")],
    "frases_acompana_empieza": [tr("{n} va contigo en esto. Te guiña un ojo: «Tú dirás.»")],
    "frases_acompana_bien": [tr("{n} respira hondo cuando todo acaba: «Lo hemos hecho. Juntos.» Os mira la ciudad de otra manera.")],
    "frases_acompana_mal": [tr("Ha salido mal. {n} no dice nada en todo el camino, y eso dice mucho.")],
    "frases_detenido": [tr("A {n} le ha tocado ver cómo te detenían. No sabe si llamarte o no volver a hacerlo.")],
    "frases_denunciado": [tr("Desde que {n} fue a la policía, no queda nada de lo vuestro.")],
}, cero=("afinidad_factor", "gravedad_resta", "veces_suma", "negativa_afinidad", "deja_afinidad", "plan_afinidad", "acompana_afinidad",
         "acompana_fallo_afinidad", "detenido_afinidad", "pareja_minima", "confianza_minima"))

VALORES = ("si", "sin_denuncias", "no")


def activo(p):
    return p.cfg["pareja_complice"] != "no" and not getattr(p, "en_servidor", False) and p.vida_sentimental()


def caracter_de(p, pers):
    """Cómo es ante la ley: el de su ficha; a quien no lo trae, uno de los de los datos, siempre el mismo."""
    todos = RC.datos(p, "caracteres_complice")
    if not todos:
        return None
    pers = pers or {}
    ident = RC.rasgo(p, pers, "complice")
    c = next((x for x in todos if x["id"] == ident), None)
    if c is None and str(pers.get("id", "")).startswith("contacto") and not pers.get("perfil"):
        c = random.Random(zlib.crc32(str(pers["id"]).encode("utf-8"))).choice(todos)      # quien te dio su número en la calle
    return c or next((x for x in todos if x["id"] == "prudente"), todos[0])


def _n(v, defecto=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return defecto


@registrar
class Complices(Subsistema):
    nombre = "complices"

    def conectar(self, eventos):
        eventos.escuchar("mision_empieza", self._al_empezar)
        eventos.escuchar("mision_acaba", self._al_acabar)
        eventos.escuchar("detenido", self._al_detenido)
        self.azar = random.Random()

    @property
    def st(self):
        return self.j.complices

    def ficha(self, pid):
        f = self.st.fichas.get(pid)
        if not isinstance(f, dict):
            f = self.st.fichas[pid] = {"veces": 0, "negativas": 0, "denuncio": False}
        return f

    def confia(self, pid):
        r = self.p.j.relaciones.get(pid)
        if not isinstance(r, dict) or r.get("estado") == "ex":
            return False
        return r.get("afinidad", 0) >= (AJ("pareja_minima") if self.p.j.pareja == pid else AJ("confianza_minima"))

    def probabilidad(self, pid, pers, plan):
        """Por ciento de que acepte este trabajo."""
        c = caracter_de(self.p, pers) or {}
        r = self.p.relacion(pid)
        prob = (_n(c.get("acepta"), 20) + (r["afinidad"] - 50) * AJ("afinidad_factor") + self.ficha(pid)["veces"] * AJ("veces_suma")
                - max(0.0, _n(plan.get("gravedad"), 1) - 1) * AJ("gravedad_resta"))
        return max(0.0, min(_n(c.get("tope"), 100), prob))

    # ------------------------------------------------------------------ proponer
    def proponer(self, pid, pers, plan, al_acabar=None):
        """Le propones un trabajo. Devuelve lo que se dice ahora (si acepta, empieza la escena)."""
        p = self.p
        f = self.ficha(pid)
        r = p.relacion(pid)
        if f.get("denuncio"):
            return RC.frase(AJ.lista("frases_denunciado"), pers)
        if not self.confia(pid):
            return RC.frase(AJ.lista("frases_poca_confianza"), pers)
        if p._hecho_hoy(r, "complice"):
            return RC.frase(AJ.lista("frases_ya_hoy"), pers)
        c = caracter_de(p, pers) or {}
        if self.azar.random() * 100 < self.probabilidad(pid, pers, plan):
            self._escena(pid, pers, plan, c, al_acabar)
            return ""
        return self._negativa(pid, pers, plan, c)

    def _negativa(self, pid, pers, plan, c):
        p = self.p
        f = self.ficha(pid)
        f["negativas"] += 1
        p.son("rechazo", cat="interfaz")
        p.sumar_afinidad(pid, -AJ.entero("negativa_afinidad"))
        grave = max(1.0, _n(plan.get("gravedad"), 1))
        if self.azar.random() * 100 < _n(c.get("denuncia")) * grave / 2.0 and p.cfg["pareja_complice"] == "si":
            f["denuncio"] = True
            p.decir(RC.frase(c.get("frases_niega"), pers))
            p.son("fp_denuncia", cat="interfaz")
            p.decir(RC.frase(c.get("frases_denuncia"), pers))
            p.delito(AJ("denuncia_puntos"), tr("planear un delito"), siempre=True, denuncia=True)
            if p.j.pareja == pid:
                RC.te_deja(p, pid, "")
            else:
                p.sumar_afinidad(pid, -AJ.entero("deja_afinidad"))
            return ""
        if self.azar.random() * 100 < _n(c.get("deja")) * grave / 2.0:
            p.decir(RC.frase(c.get("frases_niega"), pers))
            if p.j.pareja == pid:
                RC.te_deja(p, pid, RC.frase(c.get("frases_deja"), pers))
            else:
                p.sumar_afinidad(pid, -AJ.entero("deja_afinidad"))
                p.decir(RC.frase(c.get("frases_deja"), pers))
            return ""
        return RC.frase(c.get("frases_niega"), pers)

    def _escena(self, pid, pers, plan, c, al_acabar):
        from .menus_iglesia import Ceremonia
        p = self.p
        e = Ceremonia(p, RC.frase([tr("{plan}, con {n}")], pers, plan=plan.get("nombre", "")), al_acabar=al_acabar)
        e.paso(0.3, tr("acepta"), lambda: (e.son("dialogo", vol=0.6), e.decir(RC.frase(c.get("frases_acepta"), pers))))
        sonidos = ("paso_acera0", "puerta_entrar", "caja")
        for k, linea in enumerate(plan.get("escena") or []):
            e.paso(1.0, tr("el trabajo"), lambda linea=linea, k=k: (e.son(sonidos[k % len(sonidos)], vol=0.6), e.decir(RC.frase([linea], pers))))
        e.paso(1.0, tr("el final"), lambda: self._final(pid, pers, plan, e))
        p.app.abrir(e)

    def _final(self, pid, pers, plan, e):
        p = self.p
        f = self.ficha(pid)
        horas = max(0.0, _n(plan.get("horas"), 1))
        if self.azar.random() * 100 < _n(plan.get("pillados"), 20) - min(10.0, f["veces"] * 2):
            e.son("alarma_robo", vol=0.7)
            e.decir(RC.frase(plan.get("fallo"), pers))
            p.sumar_afinidad(pid, -2)
            p.delito(_n(plan.get("busqueda"), 20), tr("un robo"), siempre=True)
        else:
            a, b = sorted((int(_n(plan.get("botin_min"), 50)), int(_n(plan.get("botin_max"), 100))))
            botin = self.azar.randint(a, b)
            p.j.dinero += botin
            p.hon_negro(botin)
            e.son("dinero", vol=0.7)
            e.decir(RC.frase(plan.get("exito"), pers, euros=euros(botin)))
            p.cambiar_reputacion(_n(plan.get("reputacion"), 1))
            p.cambiar_ciudadania(-_n(plan.get("ciudadania"), 2))
            p.sumar_afinidad(pid, AJ.entero("plan_afinidad"))
            f["veces"] += 1
            self.st.trabajos += 1
            p.j.stats["trabajos_pareja"] = p.j.stats.get("trabajos_pareja", 0) + 1
        if horas:
            p.pasar_horas(horas)

    # ------------------------------------------------------------------ que te acompañe en una misión
    def acompanar(self, pid, pers):
        p = self.p
        f = self.ficha(pid)
        if f.get("denuncio"):
            return RC.frase(AJ.lista("frases_denunciado"), pers)
        if not self.confia(pid):
            return RC.frase(AJ.lista("frases_poca_confianza"), pers)
        self.st.acompana = {"pid": pid, "dia": p.dia, "mision": None}
        p.son("afinidad_sube", cat="interfaz")
        return RC.frase(AJ.lista("frases_acompana_si"), pers)

    def _va(self):
        a = self.st.acompana
        if not isinstance(a, dict) or not a.get("pid"):
            return None
        if a.get("mision") is None and int(a.get("dia", 0)) + AJ.entero("acompana_dias") < self.p.dia:
            self.st.acompana = {}
            return None
        return a

    def _al_empezar(self, mision=None):
        a = self._va()
        if a is None or a.get("mision") is not None or not activo(self.p):
            return
        pers = self.p.persona_social(a["pid"])
        if pers is None:
            self.st.acompana = {}
            return
        a["mision"] = mision
        a["base"] = int(self.p.j.stats.get("misiones", 0))
        self.p.decir(RC.frase(AJ.lista("frases_acompana_empieza"), pers))

    def _al_acabar(self, mision=None):
        a = self._va()
        if a is None or a.get("mision") is None:
            return
        p = self.p
        self.st.acompana = {}
        pers = p.persona_social(a["pid"])
        if pers is None:
            return
        if int(p.j.stats.get("misiones", 0)) > int(a.get("base", 0)):
            p.sumar_afinidad(a["pid"], AJ.entero("acompana_afinidad"))
            self.ficha(a["pid"])["veces"] += 1
            p.decir(RC.frase(AJ.lista("frases_acompana_bien"), pers))
        else:
            p.sumar_afinidad(a["pid"], -AJ.entero("acompana_fallo_afinidad"))
            p.decir(RC.frase(AJ.lista("frases_acompana_mal"), pers))

    def _al_detenido(self, **_):
        a = self._va()
        if a is None or a.get("mision") is None:
            return
        self.st.acompana = {}
        pers = self.p.persona_social(a["pid"])
        if pers is not None:
            self.p.sumar_afinidad(a["pid"], -AJ.entero("detenido_afinidad"))
            self.p.decir(RC.frase(AJ.lista("frases_detenido"), pers))

    def acompana_txt(self):
        a = self._va()
        if a is None:
            return ""
        return RC.frase([tr("{n} va contigo en tu próxima misión")], self.p.persona_social(a["pid"]))

    # ------------------------------------------------------------------ en su ficha
    def opciones_ficha(self, pid, pers, cara, refrescar):
        p = self.p
        if not activo(p) or not cara or pid not in p.j.relaciones or p.j.relaciones[pid].get("estado") == "ex":
            return []
        app = p.app
        if not self.confia(pid):
            return []
        f = self.ficha(pid)

        def menu():
            def elegir(plan):
                def g():
                    app.cerrar(m)
                    texto = self.proponer(pid, pers, plan, al_acabar=refrescar)
                    if texto:
                        app.decir(texto, True)
                    refrescar()
                return g

            def acompana():
                app.cerrar(m)
                app.decir(self.acompanar(pid, pers), True)
                refrescar()
            ops = [Opcion(RC.frase([x.get("nombre", "")], pers), elegir(x),
                          ayuda=RC.frase([x.get("ayuda") or tr("Un trabajo al margen de la ley, juntos.")], pers)
                          + " " + tr("Si sale bien, os lleváis {a} a {b} en dinero negro; si sale mal, la policía os ha visto. Puede negarse, dejarte o denunciarte, según cómo sea.").format(
                              a=euros(int(_n(x.get("botin_min"), 0))), b=euros(int(_n(x.get("botin_max"), 0)))))
                   for x in RC.datos(p, "planes_complice")]
            if f["veces"]:
                ops.append(Opcion(tr("Pedirle que te acompañe en tu próxima misión"), acompana,
                                  ayuda=tr("Ya ha ido contigo alguna vez. Va contigo en la próxima misión que empieces en un par de días: si sale bien, os une; "
                                           "si sale mal o te detienen delante, os enfría.")))
            ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            m = Menu(app, RC.frase([tr("Lo que le propones a {n}")], pers), ops)
            app.abrir(m)

        texto = tr("Proponerle algo al margen de la ley") if not f.get("denuncio") else RC.frase([tr("{n} te denunció: no quiere saber nada de eso")], pers)
        return [Opcion(texto, menu if not f.get("denuncio") else None,
                       ayuda=tr("Cara a cara, cuando te tiene mucha confianza: un trabajo juntos al margen de la ley, o que te acompañe en una misión. "
                                "Según su carácter y lo que os queréis acepta, se niega, te deja o incluso te denuncia a la policía."))]


def opciones(lista_p, depende):
    """La opción, en Vida, reputación y consecuencias (menus_opciones.py)."""
    return [lista_p("pareja_complice", tr("Proponerle a tu pareja el lado malo"),
                    {"si": tr("sí"), "sin_denuncias": tr("sí, pero nadie te denuncia"), "no": tr("no")},
                    tr("Con sí, que es lo de serie, cuando alguien de tu vida social te tiene mucha confianza (tu pareja, algo menos), en su ficha, cara a "
                       "cara, le puedes proponer algo al margen de la ley: llevaros algo de una tienda, un coche o la caja de un bar. Según su carácter, lo "
                       "que os queréis y lo grave que sea, acepta y lo hacéis juntos, se niega, te deja o te denuncia a la policía. Quien ya ha ido contigo "
                       "te puede acompañar en tu próxima misión. Con sí, pero nadie te denuncia, puede negarse o dejarte, pero no va a la policía. Con no, "
                       "nada de esto. El carácter de cada persona y los trabajos se cambian en el editor de mods."),
                    depende=depende)]
