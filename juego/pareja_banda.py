"""Tu pareja en tu banda, y tu pareja ante tu oficio arriesgado (propuestas en el foro).

Tu banda. Si tienes tu propia banda y sitio en ella, en la ficha de tu pareja, cara a cara, le puedes proponer que entre.
Lo que contesta depende de cómo es ante la ley (su carácter, el mismo del lado malo: recto, prudente, atrevido o
canalla) y de lo que os queréis: quien es recto o prudente se niega, y le sienta mal que se lo propongas (baja la
relación, y alguno hasta te deja); quien es atrevido a veces acepta, y quien es canalla casi siempre. Si entra:

- es uno más de los tuyos, con su nombre, y su lealtad va con lo que os queréis;
- lo vuestro cambia: cuando la banda pierde a alguien o le hieren, lo pasa mal y os aleja; cuando ganáis un barrio, os
  une; y de vez en cuando compartís un momento de los de la banda, que a quien le va ese mundo le acerca y a quien no,
  le pesa;
- hay más ocasiones para todo, también para serte infiel (pareja_altibajos.py);
- si rompéis, se va de la banda; y le puedes pedir que la deje cuando quieras.

Tu oficio. Si eres policía o trabajas con contrato en algo legal pero arriesgado (de los datos: emergencias y
salvamento, la mina), tu pareja lo vive a su manera, según su carácter: a quien es recto le enorgullece pero le
preocupa; a quien es prudente le quita el sueño y te pide que tengas cuidado (si no le tranquilizas, pesa); a quien es
atrevido le gusta; y a quien es canalla, que seas policía no le hace ninguna gracia. Si acabas en el hospital, lo nota.

Opciones «Tu pareja en tu banda» (sí, sí pero sin enfados, o no) y «Tu pareja y tu oficio arriesgado» (normal, suave o
no). Solo sin conexión. Subsistema p.sis.pareja_banda; lo suyo, en j.pareja_viva. Los números, frases y oficios, en
data/datos/relaciones.json; lo de cada carácter, en caracteres_complice.
"""
import random

from . import gente, relaciones_comun as RC
from .ajustes import Ajustes
from .i18n import tr
from .menus import Opcion
from .pareja_complice import caracter_de
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_pareja_banda", {
    "afinidad_minima": 45, "afinidad_factor": 0.5, "lealtad_extra": 15, "baja_chispa": 4, "herida_chispa": 8, "barrio_chispa": 3,
    "momento_pct": 15, "momento_chispa": 3, "infiel_factor": 1.3, "dejar_afinidad": 3,
    "oficio_exige_dias": 3, "oficio_ignora_chispa": 3, "oficio_calma_chispa": 5, "oficio_cae_chispa": 8, "oficio_exige_pct": 40,
}, {
    "frases_sin_banda": [tr("Para eso tendrías que tener tu propia banda.")],
    "frases_sin_sitio": [tr("En tu banda no queda sitio para nadie más.")],
    "frases_poca": [tr("Lo vuestro todavía no está para pedirle algo así.")],
    "frases_ya_hoy": [tr("Hoy ya se lo has propuesto. No insistas.")],
    "frases_entra": [tr("{n} entra en tu banda. Desde hoy, lo vuestro también es eso.")],
    "frases_baja": [tr("Otro de los tuyos ha caído. {n} no dice nada, pero esa noche no duerme.")],
    "frases_herida": [tr("Han herido a {n} en un trabajo de la banda. Te mira como si fuera culpa tuya.")],
    "frases_barrio": [tr("Un barrio más es vuestro. {n} te abraza delante de todos.")],
    "frases_momento_bien": [tr("Esta noche, con la banda, {n} se ríe como hacía tiempo. Este mundo le va.")],
    "frases_momento_mal": [tr("{n} vuelve callad{o} de un encargo de la banda. Esto le pesa más de lo que dice.")],
    "frases_deja": [tr("Le pides a {n} que deje la banda. Lo hace.")],
    "frases_ruptura": [tr("Con lo vuestro roto, {n} deja también tu banda.")],
    "frases_oficio_exige": [tr("{n} te pide que le prometas que vas a tener cuidado en el trabajo. Habla con {el} desde su ficha.")],
    "frases_oficio_calma": [tr("Le cuentas a {n} cómo es de verdad tu trabajo y que tienes cuidado. Se queda más tranquil{o}.")],
    "frases_oficio_calma_hoy": [tr("Ya lo habéis hablado hoy.")],
}, cero=("afinidad_factor", "lealtad_extra", "baja_chispa", "herida_chispa", "barrio_chispa", "momento_pct", "momento_chispa", "dejar_afinidad",
         "oficio_ignora_chispa", "oficio_calma_chispa", "oficio_cae_chispa", "oficio_exige_pct", "afinidad_minima"))

BANDA = ("si", "sin_enfados", "no")
OFICIO = ("normal", "suave", "no")

# Lo de serie, por si faltan los datos: los oficios legales que dan miedo a una pareja.
OFICIOS_SERIE = [{"id": "policia", "como": "policia", "nombre": tr("policía")},
                 {"id": "emergencias", "como": "empleo", "empleo": "emergencias", "nombre": tr("emergencias y salvamento")}]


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


def _activo(p):
    return not getattr(p, "en_servidor", False) and p.vida_sentimental()


def banda_activa(p):
    return _activo(p) and _cfg(p, "pareja_banda", "si") in ("si", "sin_enfados") and p.bp_activa()


def oficio_activo(p):
    return _activo(p) and _cfg(p, "pareja_oficio", "normal") in ("normal", "suave")


def oficio_actual(p):
    """El oficio arriesgado y legal que tienes ahora, de los datos, o None."""
    for o in RC.datos(p, "oficios_riesgo_pareja") or OFICIOS_SERIE:
        if o.get("como") == "policia" and p.es_agente():
            return o
        if o.get("como") == "empleo" and o.get("empleo") and (p.j.contrato or {}).get("empleo") == o["empleo"]:
            return o
    return None


@registrar
class ParejaBanda(Subsistema):
    nombre = "pareja_banda"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("banda_mengua", lambda **_: self._en_banda("baja_chispa", "frases_baja", -1))
        eventos.escuchar("ganas_barrio", lambda **_: self._en_banda("barrio_chispa", "frases_barrio", 1))
        eventos.escuchar("ruptura", lambda **_: self._revisar())
        eventos.escuchar("caes", lambda **_: self._oficio_cae())
        self.azar = random.Random()

    @property
    def st(self):
        return self.j.pareja_viva

    def _pers(self):
        p, j = self.p, self.j
        if not j.pareja:
            return None
        return p.persona_social(j.pareja)

    # ------------------------------------------------------------------ tu banda
    def ficha(self, pid):
        """Su ficha en tu banda, si está en ella."""
        bid = self.st.banda.get(pid)
        return self.p.banda_ficha(bid) if bid is not None else None

    def en_banda(self, pid):
        return self.ficha(pid) is not None

    def factor_infiel(self, pid):
        return AJ("infiel_factor") if banda_activa(self.p) and self.en_banda(pid) else 1.0

    def proponer(self, pid, pers):
        """Le propones entrar en tu banda. Devuelve lo que se dice."""
        p, j = self.p, self.j
        if not j.territorios:
            return RC.frase(AJ.lista("frases_sin_banda"), pers)
        if j.banda >= p.bp_cupo():
            return RC.frase(AJ.lista("frases_sin_sitio"), pers)
        r = p.relacion(pid)
        if r.get("afinidad", 0) < AJ("afinidad_minima"):
            return RC.frase(AJ.lista("frases_poca"), pers)
        if p._hecho_hoy(r, "pa_banda"):
            return RC.frase(AJ.lista("frases_ya_hoy"), pers)
        c = caracter_de(p, pers) or {}
        prob = _n(c.get("banda_acepta"), 10) + (_n(r.get("afinidad"), 50) - 50) * AJ("afinidad_factor")
        prob = max(0.0, min(_n(c.get("banda_tope"), 100), prob))
        if self.azar.random() * 100 < prob:
            return self._entra(pid, pers, c)
        p.son("rechazo", cat="interfaz")
        texto = RC.frase(c.get("frases_banda_no") or [tr("{n} te dice que no.")], pers, rng=self.azar)
        if _cfg(p, "pareja_banda", "si") == "sin_enfados":
            return texto
        ofende = _n(c.get("banda_ofende"), 5)
        if ofende:
            p.sumar_afinidad(pid, -int(ofende))
            p.sis.pareja_altibajos.empujar(pid, -ofende)
        if self.azar.random() * 100 < _n(c.get("banda_deja")):
            RC.te_deja(p, pid, texto + " " + RC.frase(c.get("frases_deja") or [tr("Se acabó.")], pers, rng=self.azar))
            return ""
        return texto

    def _entra(self, pid, pers, c):
        p, j = self.p, self.j
        j.banda += 1
        if not j.banda_nombre:
            j.banda_nombre = self.azar.choice(gente.lista("bandas_propias"))
        lealtad = min(100, int(_n(p.relacion(pid).get("afinidad"), 50) + AJ("lealtad_extra")))
        f = p.banda_alta(pers.get("nombre"), "m" if pers.get("genero") == "m" else "h", lealtad=lealtad)
        if f is None:
            j.banda -= 1
            return RC.frase(AJ.lista("frases_sin_sitio"), pers)
        f["pareja_pid"] = pid
        self.st.banda[pid] = f["id"]
        p.bp_al_crecer()
        p.son("afinidad_sube", cat="interfaz")
        return RC.frase(c.get("frases_banda_si") or [tr("{n} acepta.")], pers, rng=self.azar) + " " + RC.frase(AJ.lista("frases_entra"), pers)

    def dejar(self, pid, pers, callar=False, texto=None):
        """Sale de tu banda: se lo pides tú, o lo vuestro se ha roto."""
        f = self.ficha(pid)
        self.st.banda.pop(pid, None)
        if f is None:
            return ""
        self.p.banda_echar(f["id"])
        if callar:
            return ""
        return RC.frase(texto or AJ.lista("frases_deja"), pers)

    def _revisar(self):
        """Quien ya no es tu pareja deja tu banda; quien ya no está en ella (cayó, se fue) se borra de aquí."""
        p, j = self.p, self.j
        for pid in list(self.st.banda):
            if self.ficha(pid) is None:
                self.st.banda.pop(pid, None)
            elif pid != j.pareja:
                pers = p.persona_social(pid) or {"nombre": tr("tu ex")}
                p.decir(self.dejar(pid, pers, texto=AJ.lista("frases_ruptura")))

    def _en_banda(self, clave, frases, signo):
        if not banda_activa(self.p):
            return
        self._revisar()
        pers = self._pers()
        if pers is None or not self.en_banda(pers["id"]):
            return
        self.p.sis.pareja_altibajos.empujar(pers["id"], signo * AJ(clave))
        self.p.decir(RC.frase(AJ.lista(frases), pers, rng=self.azar))

    def _banda_dia(self, pid, pers):
        p = self.p
        f = self.ficha(pid)
        if f is None:
            return
        r = p.relacion(pid)
        f["lealtad"] = max(int(f.get("lealtad", 50)), min(100, int(_n(r.get("afinidad"), 50) + AJ("lealtad_extra"))))
        if int(_n(f.get("baja"), 0)) >= p.dia and self.st.banda_herida.get(pid) != f.get("baja"):
            self.st.banda_herida[pid] = f.get("baja")            # herida nueva: una vez por herida
            p.sis.pareja_altibajos.empujar(pid, -AJ("herida_chispa"))
            p.decir(RC.frase(AJ.lista("frases_herida"), pers, rng=self.azar))
        elif self.azar.random() * 100 < AJ("momento_pct"):
            c = caracter_de(p, pers) or {}
            bien = _n(c.get("banda_acepta"), 10) >= 30           # a quien le va este mundo, le acerca
            p.sis.pareja_altibajos.empujar(pid, AJ("momento_chispa") * (1 if bien else -1))
            p.decir(RC.frase(AJ.lista("frases_momento_bien" if bien else "frases_momento_mal"), pers, rng=self.azar))

    # ------------------------------------------------------------------ tu oficio arriesgado
    def _grado_oficio(self):
        return 0.5 if _cfg(self.p, "pareja_oficio", "normal") == "suave" else 1.0

    def _oficio_dia(self, pid, pers):
        p = self.p
        o = oficio_actual(p)
        if o is None:
            self.st.oficio = {}
            return
        c = caracter_de(p, pers) or {}
        g = self._grado_oficio()
        poli = o.get("como") == "policia"
        p.sis.pareja_altibajos.empujar(pid, _n(c.get("policia_chispa") if poli and "policia_chispa" in c else c.get("oficio_chispa")) * g)
        ofi = self.st.oficio if isinstance(self.st.oficio, dict) else {}
        self.st.oficio = ofi
        exige = ofi.get("exige")
        if exige is not None and p.dia - int(_n(exige, p.dia)) > AJ("oficio_exige_dias"):
            p.sis.pareja_altibajos.empujar(pid, -AJ("oficio_ignora_chispa"))
        if self.azar.random() * 100 < _n(c.get("oficio_preocupa")) * g:
            t = RC.frase((poli and c.get("frases_policia")) or c.get("frases_oficio"), pers, rng=self.azar, oficio=o.get("nombre", ""))
            if exige is None and c.get("oficio_exige") and self.azar.random() * 100 < AJ("oficio_exige_pct"):
                ofi["exige"] = p.dia
                t = (t + " " if t else "") + RC.frase(AJ.lista("frases_oficio_exige"), pers)
            if t:
                p.son("movil", cat="interfaz", vol=0.5)
                p.decir(t)

    def _oficio_cae(self):
        p = self.p
        pers = self._pers()
        if pers is None or not oficio_activo(p) or oficio_actual(p) is None:
            return
        c = caracter_de(p, pers) or {}
        p.sis.pareja_altibajos.empujar(pers["id"], -AJ("oficio_cae_chispa") * self._grado_oficio())
        t = RC.frase(c.get("frases_oficio_cae"), pers, rng=self.azar)
        if t:
            p.decir(t)

    def calmar(self, pid, pers):
        p = self.p
        r = p.relacion(pid)
        if p._hecho_hoy(r, "pa_oficio"):
            return RC.frase(AJ.lista("frases_oficio_calma_hoy"), pers)
        self.st.oficio = {}
        p.sis.pareja_altibajos.empujar(pid, AJ("oficio_calma_chispa"))
        p.son("afinidad_sube", cat="interfaz")
        return RC.frase(AJ.lista("frases_oficio_calma"), pers, rng=self.azar)

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None):
        p, j = self.p, self.j
        if not _activo(p):
            return
        self._revisar()
        pers = self._pers()
        r = j.relaciones.get(j.pareja) if j.pareja else None
        if pers is None or not isinstance(r, dict) or r.get("estado") != "pareja":
            return
        if banda_activa(p):
            self._banda_dia(j.pareja, pers)
        if oficio_activo(p):
            self._oficio_dia(j.pareja, pers)

    # ------------------------------------------------------------------ en su ficha
    def opciones_ficha(self, pid, pers, cara, refrescar):
        p, j = self.p, self.j
        if not _activo(p) or j.pareja != pid:
            return []
        app = p.app

        def decir(f):
            def g():
                texto = f()
                if texto:
                    app.decir(texto, True)
                if j.pareja != pid:
                    app.cerrar()
                else:
                    refrescar()
            return g
        ops = []
        if banda_activa(p) and self.en_banda(pid):
            ops.append(Opcion(tr("Pedirle que deje tu banda"), decir(lambda: self.dejar(pid, pers)),
                              ayuda=tr("Sale de tu banda. Lo vuestro sigue igual.")))
        elif banda_activa(p) and cara and j.territorios:
            ops.append(Opcion(tr("Proponerle que entre en tu banda"), decir(lambda: self.proponer(pid, pers)),
                              ayuda=tr("Cara a cara. Según cómo es ante la ley y lo que os queréis, acepta o se niega; a quien es recto o prudente le sienta mal "
                                       "que se lo propongas, y alguno hasta te deja. Si entra, lo que le pase a la banda os afecta a los dos.")))
        if oficio_activo(p) and isinstance(self.st.oficio, dict) and self.st.oficio.get("exige") is not None:
            ops.append(Opcion(tr("Hablar con {n} de tu trabajo").format(n=pers["nombre"]), decir(lambda: self.calmar(pid, pers)),
                              ayuda=tr("Le preocupa tu oficio y te ha pedido que tengas cuidado. Hablarlo le tranquiliza; si lo dejas pasar unos días, os aleja.")))
        return ops

    def ia_txt(self, pid):
        return tr("También está en tu banda.") if self.en_banda(pid) else ""


def opciones(lista_p, depende):
    """Las opciones, en la vida sentimental (menus_opciones.py)."""
    return [lista_p("pareja_banda", tr("Tu pareja en tu banda"),
                    {"si": tr("sí"), "sin_enfados": tr("sí, pero sin enfados"), "no": tr("no")},
                    tr("Con sí, que es lo de serie, si tienes tu propia banda y sitio en ella, en la ficha de tu pareja, cara a cara, le puedes proponer que "
                       "entre. Según cómo es ante la ley y lo que os queréis acepta o se niega: a quien es recto o prudente le sienta mal que se lo propongas, "
                       "y alguno hasta te deja; quien es atrevido a veces acepta, y quien es canalla casi siempre. Si entra, es uno más de los tuyos, y lo "
                       "vuestro cambia: si la banda pierde a alguien o le hieren, os aleja; si ganáis un barrio, os une; y si rompéis, se va. Con sí, pero sin "
                       "enfados, se puede negar, pero no se lo toma mal. Con no, nada de esto. En un servidor en línea no está."),
                    depende=depende),
            lista_p("pareja_oficio", tr("Tu pareja y tu oficio arriesgado"),
                    {"normal": tr("normal"), "suave": tr("suave"), "no": tr("no")},
                    tr("Con normal, que es lo de serie, si eres policía o trabajas con contrato en algo legal pero arriesgado, como emergencias y salvamento o "
                       "la mina, tu pareja lo vive a su manera: a quien es recto le enorgullece pero le preocupa; a quien es prudente le quita el sueño y te pide "
                       "que tengas cuidado (si no lo habláis en su ficha, os aleja); a quien es atrevido le gusta; y a quien es canalla, que seas policía no le hace "
                       "gracia. Si acabas en el hospital, lo nota. Con suave, la mitad. Con no, nada de esto. En un servidor en línea no está."),
                    depende=depende)]
