"""Los sucesos por fases: algo que empieza, empeora y acaba en varios días, y se nota mientras dura.

Van sobre las reglas del mundo (reglas.py): piden las mismas condiciones y hacen los mismos efectos. Un suceso empieza solo
(cada medianoche, si se cumple lo que pide y sale su probabilidad) o porque una regla lo empieza con el efecto «suceso». Cada
fase tiene sus días, su aviso con su sonido, lo que pasa al entrar («hacer»), lo que pasa cada día («cada_dia») y lo que
cambia mientras dura («mientras», de la lista cerrada de MIENTRAS): la clientela de tus negocios, los precios, la gente por la
calle, las patrullas, la pesca, el contagio de una enfermedad, que no llueva o la sequía del campo. Si se cumple «acaba_si»,
pasa ya a la última fase.

La sequía es una sola: mientras dura la de aquí, la del agua de riego (agua_campo.py) es la suya, y acaba con ella.

El suceso en marcha se oye con la hora y sale en la radio y en el periódico (azar.dia_txt). Avisa con los eventos públicos
suceso_empieza, suceso_fase y suceso_acaba (vigia.EVENTOS), y una condición «fase» dice por cuál va: así una regla, otra
historia o una acción de un sitio (acciones_lugar.py) reaccionan a él.

Los sucesos están en reglas_mundo.json (sección sucesos_fases) y en los mods. Opciones «Sucesos que duran varios días» y
«Cuánto se notan esos sucesos» (Opciones, Vida, reputación y consecuencias). Subsistema p.sis.fases; lo suyo, en
j.sucesos_fases.
"""
import random

from . import contenido, genero
from .ajustes import Ajustes
from .i18n import tr
from .subsistemas import Subsistema, registrar

# Los números de los sucesos por fases y de las acciones de los sitios
AJ = Ajustes("ajuste_reglas_mundo", {"sucesos_a_la_vez": 2, "sucesos_dias_entre": 3, "accion_tope": 200, "acciones_tope_dia": 300}, {
    "frases_hecha": [tr("Eso ya lo has hecho. Podrás otra vez dentro de {dias}.")],
    "frases_tope": [tr("Hoy ya te han dado bastante dinero por estos trabajos. Vuelve mañana.")],
}, cero=("sucesos_a_la_vez", "sucesos_dias_entre", "accion_tope", "acciones_tope_dia"))

# Lo que puede cambiar mientras dura una fase. Los de por ciento multiplican: 10 es un diez por ciento más; -10, uno menos.
MIENTRAS = {
    "negocios": tr("la clientela de tus negocios, por ciento de más o de menos"), "comida": tr("el precio de la comida, por ciento de más o de menos"),
    "precios": tr("todos los precios de las tiendas, por ciento de más o de menos"), "peatones": tr("la gente por la calle, por ciento de más o de menos"),
    "trafico": tr("el tráfico, por ciento de más o de menos"), "pesca": tr("lo que tardan en picar los peces, por ciento de más o de menos"),
    "patrullas": tr("patrullas de más o de menos por la calle"), "contagio": tr("la probabilidad de coger una enfermedad cada día, por ciento"),
    "seco": tr("que no llueva"), "sequia_campo": tr("la sequía del campo: menos agua de riego, más cara, y la tierra se seca antes"),
}
POR_CIENTO = ("negocios", "comida", "precios", "peatones", "trafico", "pesca")
FRECUENCIA = {"pocos": 0.5, "normales": 1.0, "muchos": 2.0, "no": 0.0}
INTENSIDAD = {"normal": 1.0, "suave": 0.5, "nada": 0.0}
_DATOS = {"sucesos": {}}


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def configurar(d):
    _DATOS["sucesos"] = {str(s["id"]): s for s in d.get("sucesos_fases") or []
                         if isinstance(s, dict) and s.get("id") and any(isinstance(f, dict) for f in s.get("fases") or [])}


def sucesos():
    return _DATOS["sucesos"]


def fases_de(s):
    return [f for f in s.get("fases") or [] if isinstance(f, dict)]


@registrar
class SucesosFases(Subsistema):
    nombre = "fases"

    def conectar(self, eventos):
        eventos.escuchar("evento", self._al_evento)

    def st(self):
        return self.j.sucesos_fases

    def activo(self):
        return FRECUENCIA.get(self.p.cfg["sucesos_fases"], 1.0) > 0 and contenido.permite(self.p, "sucesos_fases")

    def fuerza(self):
        return INTENSIDAD.get(self.p.cfg["sucesos_fases_efecto"], 1.0)

    # ------------------------------------------------------------------ lo que hay en marcha
    def en_marcha(self):
        """[(suceso, número de fase desde 0, fase)] de los sucesos en marcha que están en los datos de aquí. El de un mod que
        ya no está, o que es de otra localidad, se queda quieto."""
        out = []
        for sid, x in self.st().activos.items():
            s = sucesos().get(sid)
            if s is None:
                continue
            fases = fases_de(s)
            i = max(0, min(len(fases) - 1, int(_num(x.get("fase")))))
            out.append((s, i, fases[i]))
        return out

    def fase(self, sid):
        """El número de la fase por la que va un suceso, desde 1; cero si no está en marcha."""
        if not self.activo():
            return 0
        return next((i + 1 for s, i, _ in self.en_marcha() if str(s["id"]) == str(sid)), 0)

    def _mientras(self, que):
        if not self.st().activos or not self.activo():
            return []
        return [m for _, _, f in self.en_marcha() for m in f.get("mientras") or [] if isinstance(m, dict) and m.get("que") == que]

    def factor(self, que):
        """Lo que multiplican los sucesos en marcha: los negocios, los precios, la gente, el tráfico o la pesca."""
        f = 1.0
        for m in self._mientras(que):
            f *= 1.0 + _num(m.get("valor")) * self.fuerza() / 100.0
        return max(0.1, min(4.0, f))

    def patrullas(self):
        return int(round(sum(_num(m.get("valor")) for m in self._mientras("patrullas")) * self.fuerza()))

    def hay(self, que):
        """¿Pasa ahora algo de sí o no: que no llueva («seco») o la sequía del campo («sequia_campo»)?"""
        return bool(self.fuerza() and self._mientras(que))

    def seco(self):
        """¿Hay un suceso que no deja llover? En un servidor el tiempo es de todos, y no se toca."""
        return not self.p.en_servidor and self.hay("seco")

    def llover(self):
        """Empieza a llover: el final de la sequía. En un servidor, no: el tiempo es de todos."""
        p = self.p
        if p.en_servidor or p.lluvia:
            return
        if not (p.cl_activo() and p.cl_empezar("lluvia", anunciar=False)):
            p.lluvia = True
        p.son("trueno", cat="ambiente")

    def estado_txt(self):
        """Lo que está pasando estos días, corto, para la hora, la radio y el periódico."""
        if not self.activo():
            return ""
        return " ".join(tr("{suceso}: {fase}.").format(suceso=s.get("nombre", s["id"]), fase=f.get("nombre", "")) for s, _, f in self.en_marcha())

    # ------------------------------------------------------------------ el paso de los días
    def _azar(self, sid, que):
        """Las tiradas de un suceso salen de la semilla de la partida, el día y el suceso: no tocan el azar del resto."""
        return random.Random(f"{self.j.semilla}:{self.p.dia}:{sid}:{que}")

    def _al_evento(self, cual, datos=None):
        if cual not in ("dia", "hora", "llueve"):
            return
        if not self.activo():
            self._campo()                                        # al apagar los sucesos, la sequía que era suya se acaba
            return
        for sid in list(self.st().activos):                      # lo que lo acaba antes de tiempo, en cuanto se cumple
            s = sucesos().get(sid)
            if s is not None and s.get("acaba_si") and self._fase(sid) < len(fases_de(s)) - 1 and all(self.p.sis.reglas.cumple(c, datos) for c in s["acaba_si"]):
                self._entrar(sid, len(fases_de(s)) - 1)
        if cual == "dia":
            self._dia()

    def _fase(self, sid):
        return int(_num((self.st().activos.get(sid) or {}).get("fase")))

    def _dia(self):
        p, st = self.p, self.st()
        for sid in list(st.activos):
            if sid in sucesos() and p.dia >= int(_num(st.activos[sid].get("hasta"))):
                self._entrar(sid, self._fase(sid) + 1)
        for s, _, f in self.en_marcha():
            if int(_num(st.activos[str(s["id"])].get("desde"))) < p.dia:
                p.sis.reglas.hacer(f.get("cada_dia"))
        self._contagiar()
        for sid, s in sucesos().items():
            if self._toca(sid, s):
                self.empezar(sid)

    def _toca(self, sid, s):
        """¿Empieza hoy por su cuenta?"""
        p, st = self.p, self.st()
        prob = _num(s.get("probabilidad")) * FRECUENCIA.get(p.cfg["sucesos_fases"], 1.0)
        if prob <= 0 or (prob < 100 and not p.azar_activo()):      # en las pruebas automáticas, solo los que son seguros
            return False
        if st.ultimo and p.dia - max(int(x) for x in st.ultimo.values()) < AJ("sucesos_dias_entre"):
            return False
        return self.puede(sid) and self._azar(sid, "empieza").random() * 100 < prob and all(p.sis.reglas.cumple(c, {}) for c in s.get("si") or [])

    def puede(self, sid):
        """¿Puede empezar ahora? Ni en marcha, ni hace menos días de lo que pide, ni ya pasado si es de una vez."""
        st, s = self.st(), sucesos().get(sid)
        if s is None or not self.activo() or sid in st.activos or len(st.activos) >= AJ("sucesos_a_la_vez"):
            return False
        if s.get("una_vez") and st.veces.get(sid):
            return False
        return sid not in st.ultimo or self.p.dia - int(st.ultimo[sid]) >= max(1, _num(s.get("espera_dias"), 1))

    def empezar(self, sid):
        """Empieza un suceso, por su cuenta o por una regla. Devuelve si ha podido."""
        sid = str(sid)
        if not self.puede(sid):
            return False
        st = self.st()
        st.veces[sid] = int(st.veces.get(sid, 0)) + 1
        self._emitir("suceso_empieza", sid)
        return self._entrar(sid, 0)

    def acabar(self, sid):
        """Acaba un suceso sin pasar por las fases que le quedan."""
        return self._entrar(str(sid), None) if str(sid) in self.st().activos else False

    def _emitir(self, cual, sid, **mas):
        self.p.eventos.emitir("evento", cual=cual, datos=dict(mas, suceso=sid))

    def _entrar(self, sid, n):
        p, st, s = self.p, self.st(), sucesos().get(sid)
        fases = fases_de(s) if s is not None else []
        if n is None or n >= len(fases):
            st.activos.pop(sid, None)
            st.ultimo[sid] = p.dia
            self._campo()
            if s is not None and s.get("texto_fin"):
                self._avisar(s["texto_fin"], None)
            self._emitir("suceso_acaba", sid)
            return True
        f = fases[n]
        dias = max(1, int(_num(f.get("dias"), 2)))
        dias = self._azar(sid, n).randint(dias, max(dias, int(_num(f.get("dias_max"), 0))))
        st.activos[sid] = {"fase": n, "desde": p.dia, "hasta": p.dia + dias}
        self._campo()
        self._avisar(f.get("texto") or self.estado_txt(), f.get("sonido"))
        p.sis.reglas.hacer(f.get("hacer"))
        self._emitir("suceso_fase", sid, fase=n + 1)
        return True

    def _avisar(self, texto, sonido):
        p, texto = self.p, genero.resolver(str(texto))           # [o|a], con quien juega
        p.son(str(sonido or "evento"), cat="interfaz", vol=0.6)
        p.sis.movil.notificar(texto)
        p.decir(texto)

    def _campo(self):
        self.p.sis.agua_campo.sequia_del_suceso(self.hay("sequia_campo"))

    def _contagiar(self):
        p = self.p
        for m in self._mientras("contagio"):
            if m.get("salvo_marca") and self.p.sis.reglas.st().marcas.get(str(m["salvo_marca"])):
                continue                                         # te has protegido: vacunarte, por ejemplo
            f = 0.5 if p.sis.salud.modo() == "suaves" else 1.0
            if self._azar(m.get("dato"), "contagio").random() * 100 < _num(m.get("valor")) * self.fuerza() * f:
                p.sis.salud.enfermar(str(m.get("dato") or ""))


def opciones(si_no, lista_p, D):
    return [lista_p("sucesos_fases", tr("Sucesos que duran varios días"),
                    {"normales": tr("normales"), "pocos": tr("pocos"), "muchos": tr("muchos"), "no": tr("no")},
                    tr("De vez en cuando pasa algo en la comarca que empieza, empeora y acaba en varios días: una sequía, un brote de gripe, una ola de robos, la marea roja. "
                       "Cada fase se avisa y queda en las notificaciones del móvil, y lo que está pasando se oye al preguntar la hora. Mientras dura, cambia algo de verdad: los precios, la clientela de "
                       "tus negocios, la gente por la calle, las patrullas o la pesca, y en algunos sitios puedes echar una mano. Los mods pueden traer los suyos. Con "
                       "normales, que es lo de serie, salen lo que dicen los datos; con pocos, la mitad de veces; con muchos, el doble; con no, ninguno, y los que hubiera dejan de notarse.")),
            lista_p("sucesos_fases_efecto", tr("Cuánto se notan esos sucesos"), {"normal": tr("normal"), "suave": tr("suave, la mitad"), "nada": tr("nada, solo se cuentan")},
                    tr("Cuánto cambian los precios, la clientela, las patrullas, la pesca y el contagio mientras dura un suceso de varios días. Con normal, que es lo de serie, lo que "
                       "dicen los datos. Con suave, la mitad. Con nada, se avisa de cada fase, pero ni los precios ni lo demás cambian."),
                    depende=D("sucesos_fases", cuando=lambda c: c["sucesos_fases"] != "no"))]
