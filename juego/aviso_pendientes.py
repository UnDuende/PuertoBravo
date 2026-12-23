"""De servicio, lo que falta por resolver en un aviso con varios sospechosos a pie (foro).

Con refuerzos y alguien que patrulla contigo a la vez, a cada sospechoso se lo puede llevar una unidad distinta. Cuando se
llevaban al que huía y quedaba otro que no huía (rendido, o que se te resiste), la tecla O seguía contando la huida del que
ya no estaba, el GPS se quedaba apuntando a otro sitio y, como nadie decía que faltaba uno, el aviso no acababa.

Este subsistema (p.sis.aviso_pendientes) mira cada fotograma quién falta: dice cuántos quedan cuando se llevan a uno, pone
al día lo que dice la O y adónde lleva el GPS (sin tocar un destino que hayas marcado tú) y, si pasa un buen rato sin
ningún avance, cierra el aviso él solo: a los rendidos se los lleva una unidad y a los demás se les da por escapados.

Los números y las frases, en calle_cielo.json, sección aviso_pendientes."""
from .ajustes import Ajustes
from .entidades import Persona
from .i18n import tr
from .subsistemas import Subsistema, registrar

GRADOS = ("largo", "normal", "corto")

AJ = Ajustes("aviso_pendientes", {
    "plazo_largo": 480, "plazo_normal": 240, "plazo_corto": 120, "plazo_aviso": 30, "paga_cierre": 60, "gps_metros": 14,
}, {
    "frases_cierre_aviso": [tr("Central: el aviso lleva un rato sin novedades. Si en {s} segundos no hay cambios, se cierra.")],
    "frases_cierre": [tr("Central: el aviso se cierra, que hacen falta patrullas en otro sitio.")],
    "frases_cierre_rendidos": [tr("Una unidad se lleva a {nombres}.")],
    "frases_cierre_escapan": [tr("Sin detener: {nombres}.")],
}, cero=("plazo_aviso", "paga_cierre"))


def opciones(si_no, lista_p, D):
    return [
        lista_p("policia_aviso_plazo", tr("De agente, cerrar solo un aviso que no avanza"),
                {"no": tr("no, espera lo que haga falta"), "largo": tr("sí, con mucha paciencia"), "normal": tr("sí"), "corto": tr("sí, enseguida")},
                tr("Un aviso con sospechosos a pie se puede quedar a medias: uno rendido al que no encuentras, u otro que se te resiste y al que no das con la manera de detener. "
                   "Con sí, que es lo de serie, si en {n} segundos no pasa nada nuevo, la central lo cierra: a los que se han rendido se los lleva una unidad y a los demás se les da por "
                   "escapados. Avisa {a} segundos antes, y se cobra el {p} por ciento de lo que tocara. Con mucha paciencia son {l} segundos, y enseguida, {c}. La cuenta empieza de nuevo "
                   "cada vez que hay un avance: detener a uno, que se rinda, herirle o pedir refuerzos. Con no, el aviso espera hasta que lo resuelvas o te marches. "
                   "Las cifras se cambian en el editor de mods.").format(
                    n=AJ.entero("plazo_normal"), l=AJ.entero("plazo_largo"), c=AJ.entero("plazo_corto"), a=AJ.entero("plazo_aviso"), p=AJ.entero("paga_cierre")),
                depende=D("oficio_policia")),
    ]


@registrar
class AvisoPendientes(Subsistema):
    nombre = "aviso_pendientes"

    @staticmethod
    def quedan(a):
        return [s for s in a.get("sospechosos", []) if not s.muerto]

    def actuar(self, a, dt):
        """Cada fotograma de un aviso con sospechosos a pie, en la fase de actuar (agente._aviso_a_pie)."""
        st = a.setdefault("pendientes", {"n": 0, "huella": None, "t": 0.0, "avisado": False})
        quedan = self.quedan(a)
        if not quedan:
            return
        huyen = self.p.huidos(a)
        if not huyen:
            self._gps(quedan, alguno_menos=len(quedan) < st["n"])
            self.p.trabajo["texto"] = self.texto(quedan)
        elif len(quedan) > 1:
            self.p.trabajo["texto"] += " " + self._cuantos(len(quedan))
        if len(quedan) < st["n"]:                                # se han llevado a uno, o ha caído o se ha perdido: cuántos faltan
            self.p.decir(self.texto(quedan))
        st["n"] = len(quedan)
        self._plazo(a, st, quedan, dt)

    # ------------------------------------------------------------------ lo que se dice y adónde lleva el GPS
    @staticmethod
    def _cuantos(n):
        return tr("Queda uno por detener.") if n == 1 else tr("Quedan {n} por detener.").format(n=n)

    def _cerca(self, quedan):
        x, y = self.p.pos()
        return min(quedan, key=lambda s: s.dist(x, y))

    def texto(self, quedan):
        """Cuántos quedan, dónde está el más cercano y qué hacer con él."""
        s = self._cerca(quedan)
        if getattr(s, "rendido", False):
            que = tr("Se ha rendido: acércate y pulsa Intro para esposarle.")
        elif s in self.p.huidos():
            que = tr("Huye a pie: alcánzale y pulsa Intro, o dale el alto con la H.")
        elif s.hostil:
            que = tr("Se te resiste: fíjale con la Q y redúcele.")
        else:
            que = tr("Dale el alto con la H; si no obedece, redúcele.")
        return f"{self._cuantos(len(quedan))} {self.p.situar(s.x, s.y, s.nombre)}. {que}"

    def _gps(self, quedan, alguno_menos):
        p = self.p
        g = p.gps
        s = self._cerca(quedan)
        lejos = s.dist(*p.pos()) > AJ("gps_metros")
        viejo = g is not None and g.get("auto") and isinstance(g.get("sigue"), Persona) and g["sigue"] not in quedan
        if viejo and not lejos:
            p.quitar_gps_auto()
        elif lejos and (viejo or (g is None and alguno_menos)):
            p.fijar_gps(s.x, s.y, s.nombre, sigue=s, auto=True, callar=True)

    # ------------------------------------------------------------------ el cierre cuando no avanza
    def plazo(self):
        g = self.p.cfg["policia_aviso_plazo"]
        return AJ("plazo_" + g) if g in GRADOS else 0.0

    def _plazo(self, a, st, quedan, dt):
        p = self.p
        plazo = self.plazo()
        huella = (len(quedan), sum(1 for s in quedan if getattr(s, "rendido", False)), int(sum(s.salud for s in quedan)),
                  int((a.get("refuerzos") or {}).get("pedidos", 0)))
        if huella != st["huella"] or not plazo:
            st.update(huella=huella, t=0.0, avisado=False)
            return
        st["t"] += dt
        aviso = AJ("plazo_aviso")
        if not st["avisado"] and aviso and st["t"] >= plazo - aviso:
            st["avisado"] = True
            p.son("emisora", cat="interfaz", vol=0.7)
            p.decir(AJ.frase("frases_cierre_aviso", s=int(round(aviso))) + " " + self.texto(quedan), canal="policia")
        if st["t"] >= plazo:
            self._cerrar(a, quedan)

    def _cerrar(self, a, quedan):
        """Sin avances: los rendidos se los lleva una unidad y los demás se escapan. El aviso lo cierra agente.py al ver que no queda nadie."""
        p = self.p
        rendidos = [s for s in quedan if getattr(s, "rendido", False)]
        otros = [s for s in quedan if s not in rendidos]
        a["detenidos"] += len(rendidos)
        a["escapados"] += len(otros)
        a["sospechosos"] = []
        a["paga_mult"] = float(a.get("paga_mult", 1.0)) * AJ("paga_cierre") / 100.0
        for s in quedan:
            if s in p.personas:
                p.personas.remove(s)
            if p.objetivo is s:
                p.objetivo = None
            s.perdido = s in otros                               # para quien patrulla contigo, si le perseguía (patrulla_ordenes.py)
        p.son("emisora", cat="interfaz", vol=0.7)
        textos = [AJ.frase("frases_cierre")]
        if rendidos:
            textos.append(AJ.frase("frases_cierre_rendidos", nombres=", ".join(s.nombre for s in rendidos)))
        if otros:
            textos.append(AJ.frase("frases_cierre_escapan", nombres=", ".join(s.nombre for s in otros)))
        p.decir(" ".join(textos), canal="policia")
