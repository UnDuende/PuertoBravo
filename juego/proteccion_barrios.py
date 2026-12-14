"""El precio de la protección en tus barrios (1.8.3, lo que pidieron en el foro). Opcional: Opciones, La calle, «Poner tú
el precio de la protección», con sus subopciones (lo que pesan las consecuencias y si hay revueltas vecinales).

Cada barrio tuyo te paga cada medianoche su tributo (extras3.ingresos_territorios) y, si alguno de los tuyos cobra allí
protección (banda_propia.py), deja más dinero en la caja. Desde el móvil, en Territorios, «El precio de la protección»,
pones tú lo que se cobra: para todos tus barrios a la vez o barrio por barrio, sin cobrar, contratos voluntarios, baja,
normal, alta o abusiva, o una cantidad exacta de euros por noche. Y cada precio trae lo suyo:

- Sin cobrar o con contratos voluntarios: el barrio te ayuda (te avisa de la policía, te esconde, te pasa información) y
  nadie habla con la prensa, pero a los tuyos les llega poco o nada y se desaniman (proteccion_vecinos.py).

- Barato: los vecinos te lo agradecen (la lealtad del barrio sube un poco cada día), pero a los tuyos les toca menos
  (cobran menos de comisión) y se van enfriando con la banda.
- Caro: los vecinos se quejan y su lealtad baja (reconquista.py: un barrio poco leal cae antes), algún comercio cierra
  (el barrio da menos hasta que reabre) o te denuncia (una multa, o detienen a quien cobra allí), otra banda puede
  aliarse con los vecinos para quitártelo, y con el precio abusivo y el barrio harto, los vecinos se organizan: si no lo
  bajas antes de la medianoche siguiente, hay revuelta y el barrio deja de ser tuyo. Y cuanto más cobras, más fácil es que
  un comerciante lo cuente en la prensa: pierdes fama y el barrio vende menos unos días (proteccion_vecinos.py).

Igual para protagonistas hombres y mujeres. Solo sin conexión: en un servidor los barrios los lleva el servidor. Los
números, las frases y los precios están en data/datos/foro_banda.json (secciones proteccion_barrios y
niveles_proteccion), que un mod puede cambiar.
"""
from .i18n import tr
import random

from .ajustes import Ajustes

AJ = Ajustes("proteccion_barrios", {
    "suaves_pct": 50, "duras_pct": 170, "queja_lealtad": 4, "cierre_pct": 12, "cierres_max": 4, "reabre_dias": 4,
    "denuncia_multa": 250, "revuelta_lealtad": 30, "revuelta_dias": 1, "alianza_lealtad": 50, "alianza_fuerza": 15,
    "alianza_lealtad_resta": 8, "rep_revuelta": 6, "cantidad_max": 5000, "banda_todos_pct": 50,
}, {
    "frases_queja": [tr("En {barrio} los vecinos se quejan de lo que les cobras: «Así no hay quien levante la persiana»."),
                     tr("Te llega que en {barrio} no se habla de otra cosa: lo que pagan por la protección es un abuso.")],
    "frases_cierre": [tr("Un comercio de {barrio} ha bajado la persiana para siempre: no le salían las cuentas con lo que le cobras. El barrio te dará menos."),
                      tr("En {barrio} cierra una tienda de toda la vida. Dicen que por lo que pagaba de protección.")],
    "frases_reabre": [tr("En {barrio} vuelve a abrir uno de los comercios que habían cerrado."), tr("Hay un local nuevo en {barrio}: con lo que cobras ahora, alguien se atreve a abrir.")],
    "frases_denuncia_multa": [tr("Un comerciante de {barrio} te ha denunciado por extorsión: {euros} euros de multa y queda en tu ficha."),
                              tr("En {barrio} alguien se ha hartado y ha ido a la policía. Te cae una multa de {euros} euros.")],
    "frases_denuncia_detenido": [tr("Un comerciante de {barrio} ha denunciado a {n}, que cobraba allí: se lo han llevado detenido."),
                                 tr("La policía se lleva a {n} en {barrio}: un comerciante lo ha denunciado por lo que le cobra.")],
    "frases_alianza": [tr("{banda} se ha aliado con los vecinos de {barrio}: les prometen cobrar menos si les ayudan a echarte."),
                       tr("Los vecinos de {barrio}, hartos de pagar, le han abierto la puerta a {banda}. Vigila ese barrio.")],
    "frases_revuelta_aviso": [tr("Los vecinos de {barrio} se están organizando contra ti. Si no bajas el precio de la protección antes de la próxima medianoche, habrá revuelta."),
                              tr("En {barrio} hay asamblea de vecinos, y no es para darte las gracias. Baja lo que cobras antes de medianoche o se levantarán.")],
    "frases_revuelta": [tr("Revuelta en {barrio}: los vecinos salen a la calle con cacerolas y echan a los tuyos. El barrio ya no es tuyo."),
                        tr("{barrio} se levanta contra ti. Nadie te paga ya nada allí: has perdido el barrio.")],
    "frases_revuelta_calma": [tr("En {barrio} se calman los ánimos: con lo que cobras ahora, los vecinos lo dejan estar."),
                              tr("Los vecinos de {barrio} desconvocan la protesta. Por esta vez.")],
    "frases_gracias": [tr("En {barrio} se habla bien de ti: con lo poco que cobras, los vecinos te tienen aprecio."),
                       tr("Los comerciantes de {barrio} te saludan al pasar: pagan poco y lo saben.")],
    "frases_banda_poco": [tr("Los tuyos protestan: con lo poco que se cobra en tus barrios, a ellos apenas les llega nada."),
                          tr("Hay malas caras en la banda: con la protección tan barata, la comisión de cada uno es una miseria.")],
}, cero=("queja_lealtad", "cierre_pct", "cierres_max", "denuncia_multa", "revuelta_lealtad", "alianza_lealtad", "alianza_fuerza",
         "alianza_lealtad_resta", "rep_revuelta", "banda_todos_pct"))

# Los precios, de más barato a más caro (los datos: niveles_proteccion). pct: lo que se cobra respecto al de siempre;
# barrio: lealtad del barrio por día; banda: lealtad por día de los tuyos; queja, cierre, denuncia, alianza, revuelta, periodico
# (un comerciante habla con la prensa) y ayuda (los vecinos te echan una mano, proteccion_vecinos.py): probabilidad por
# ciento cada medianoche, en cada barrio con ese precio.
_NIVELES_SERIE = [
    {"id": "nada", "nombre": tr("sin cobrar"), "pct": 0, "barrio": 2.0, "banda": -2.0, "queja": 0, "cierre": 0, "denuncia": 0, "alianza": 0, "revuelta": 0,
     "periodico": 0, "ayuda": 18,
     "desc": tr("No cobras nada: el barrio te quiere y te ayuda (te avisa de la policía, te esconde y te pasa información), pero a los tuyos no les llega nada y se desaniman.")},
    {"id": "voluntaria", "nombre": tr("contratos voluntarios"), "pct": 45, "barrio": 1.0, "banda": -1.0, "queja": 0, "cierre": 0, "denuncia": 0, "alianza": 0,
     "revuelta": 0, "periodico": 0, "ayuda": 8,
     "desc": tr("Solo pagan los comerciantes que quieren, menos y por gusto, a cambio de que cuidéis la calle: nadie se queja ni habla con la prensa, y el barrio te echa una mano de vez en cuando.")},
    {"id": "baja", "nombre": tr("baja"), "pct": 60, "barrio": 1.0, "banda": -1.0, "queja": 0, "cierre": 0, "denuncia": 0, "alianza": 0, "revuelta": 0,
     "periodico": 1, "ayuda": 3, "desc": tr("Cobras poco: los vecinos te aprecian y su lealtad sube, pero a los tuyos les toca menos y se enfrían.")},
    {"id": "normal", "nombre": tr("normal"), "pct": 100, "barrio": 0, "banda": 0, "queja": 0, "cierre": 0, "denuncia": 0, "alianza": 0, "revuelta": 0,
     "periodico": 3, "ayuda": 0, "desc": tr("Lo de siempre: nadie se queja y nadie da las gracias.")},
    {"id": "alta", "nombre": tr("alta"), "pct": 140, "barrio": -1.5, "banda": 0.5, "queja": 20, "cierre": 5, "denuncia": 4, "alianza": 3, "revuelta": 0,
     "periodico": 8, "ayuda": 0, "desc": tr("Cobras más: los vecinos se quejan y se enfrían, y algún comercio puede cerrar o denunciarte.")},
    {"id": "abusiva", "nombre": tr("abusiva"), "pct": 200, "barrio": -4.0, "banda": 1.0, "queja": 55, "cierre": 14, "denuncia": 10, "alianza": 10, "revuelta": 25,
     "periodico": 15, "ayuda": 0, "desc": tr("Un abuso: el barrio se harta deprisa, cierran comercios, llueven denuncias, otra banda puede aliarse con los vecinos y, si el barrio ya no te quiere, hay revuelta.")},
]
NIVELES = []
CONSECUENCIAS = ("normales", "suaves", "duras", "ninguna")


def configurar(datos):
    NIVELES.clear()
    for d in datos.get("niveles_proteccion") or []:
        if not isinstance(d, dict) or not d.get("id") or not d.get("nombre"):
            continue
        n = {"id": str(d["id"]), "nombre": str(d["nombre"]), "desc": str(d.get("desc") or "")}
        for k in ("pct", "barrio", "banda", "queja", "cierre", "denuncia", "alianza", "revuelta", "periodico", "ayuda"):
            try:
                n[k] = float(d.get(k, 0) or 0)
            except (TypeError, ValueError):
                n[k] = 0.0
        n["pct"] = max(0.0, n["pct"])                     # cero: no se cobra (los vecinos te ayudan, proteccion_vecinos.py)
        NIVELES.append(n)
    if not NIVELES:
        NIVELES.extend(dict(x) for x in _NIVELES_SERIE)
    NIVELES.sort(key=lambda n: n["pct"])


configurar({})


def nivel(ident):
    return next((n for n in NIVELES if n["id"] == ident), None)


def nivel_normal():
    return nivel("normal") or min(NIVELES, key=lambda n: abs(n["pct"] - 100))


def nivel_de_pct(pct):
    """El precio que más se parece a ese tanto por ciento: es el que dice lo que pasa con una cantidad a tu gusto."""
    return min(NIVELES, key=lambda n: abs(n["pct"] - pct))


def activo(p):
    return bool(p.cfg["precio_proteccion"]) and not getattr(p, "en_servidor", False)


def _barrio_nombre(p, bid):
    from .sistemas import _nombre_barrio
    return _nombre_barrio(p, bid)[0]


class ProteccionBarrios:
    """Mixin de Partida (por medio de foro_banda.ForoBanda)."""

    def prot(self):
        fb = self.foro_banda_estado()
        d = fb.setdefault("proteccion", {})
        d.setdefault("todos", "normal")        # el precio para los barrios que no tienen uno suyo
        d.setdefault("barrios", {})            # {barrio: {"nivel": id o «cantidad», "euros", "cerrados", "reabre", "revuelta"}}
        if not isinstance(d["barrios"], dict):
            d["barrios"] = {}
        return d

    def prot_barrio(self, bid):
        st = self.prot()["barrios"].setdefault(bid, {})
        st.setdefault("nivel", "")             # vacío: el de todos
        st.setdefault("euros", 0)
        st.setdefault("cerrados", 0)
        st.setdefault("reabre", 0)
        st.setdefault("revuelta", 0)
        return st

    def prot_lealtad(self, bid):
        """Dónde está la lealtad del barrio: la de la reconquista si ya está en marcha (para no crear su estado a quien tiene
        pocos barrios), y si no, una propia del barrio, que empieza igual."""
        if (self.j.reconquista or {}).get("v") == 1 or (hasattr(self, "rec_activa") and self.rec_activa()):
            return self.rec_barrio(bid)
        st = self.prot_barrio(bid)
        if "lealtad" not in st:
            from .reconquista import AJ as REC
            st["lealtad"] = float(REC("lealtad_inicial"))
        return st

    def prot_base(self):
        return self.precio("tributo_territorio", 300)

    def prot_pct(self, bid):
        """Lo que se cobra en ese barrio, en tanto por ciento del de siempre."""
        if not activo(self):
            return 100.0
        st = self.prot()["barrios"].get(bid) or {}
        ident = st.get("nivel") or self.prot()["todos"]
        if ident == "cantidad":
            return max(0.0, float(st.get("euros", 0) or 0)) * 100.0 / max(1, self.prot_base())
        n = nivel(ident) or nivel_normal()
        return n["pct"]

    def prot_nivel(self, bid):
        return nivel_de_pct(self.prot_pct(bid))

    def prot_factor(self, bid):
        """Por cuánto se multiplica lo que da el barrio: su precio, menos lo que no paga quien ha cerrado."""
        if not activo(self):
            return 1.0
        cerrados = int((self.prot()["barrios"].get(bid) or {}).get("cerrados", 0) or 0)
        return (self.prot_pct(bid) / 100.0 * max(0.0, 1.0 - cerrados * AJ("cierre_pct") / 100.0)
                * self.sis.proteccion_vecinos.factor(bid)       # con la prensa hablando de lo que cobras, se vende menos
                * self.sis.estilos.factor("proteccion_dinero")   # y lo que cambia el estilo de tu banda (estilos.py)
                * self.sis.asociacion.factor_proteccion())       # y un reparto de zonas de la asociación de bandas

    def prot_tributo(self, bid):
        """Lo que te paga ese barrio cada medianoche."""
        return int(round(self.prot_base() * self.prot_factor(bid)))

    def prot_nivel_txt(self, bid=None):
        d = self.prot()
        if bid is None:
            n = nivel(d["todos"]) or nivel_normal()
            return n["nombre"]
        st = d["barrios"].get(bid) or {}
        if st.get("nivel") == "cantidad":
            return tr("{euros} euros a tu gusto, como una {nivel}").format(euros=int(st.get("euros", 0)), nivel=self.prot_nivel(bid)["nombre"])
        if st.get("nivel"):
            return (nivel(st["nivel"]) or nivel_normal())["nombre"]
        return tr("{nivel}, el de todos").format(nivel=(nivel(d["todos"]) or nivel_normal())["nombre"])

    def prot_poner(self, bid, ident, euros=0):
        """Pone el precio de un barrio (o de todos, con bid None). ident: un nivel, «cantidad» o vacío (el de todos)."""
        d = self.prot()
        if bid is None:
            if nivel(ident):
                d["todos"] = ident
            return
        st = self.prot_barrio(bid)
        st["nivel"] = ident if (ident == "cantidad" or nivel(ident)) else ""
        st["euros"] = max(0, min(AJ.entero("cantidad_max"), int(euros or 0))) if ident == "cantidad" else 0

    def _prot_k(self):
        c = self.cfg["proteccion_consecuencias"]
        return 0.0 if c == "ninguna" else AJ("suaves_pct") / 100.0 if c == "suaves" else AJ("duras_pct") / 100.0 if c == "duras" else 1.0

    # ------------------------------------------------------------------ cada medianoche
    def dia_proteccion(self, azar=random):
        """Lo que pasa en cada barrio con el precio que le has puesto. Va antes de que te paguen (sortear_dia)."""
        j = self.j
        if not activo(self) or not j.territorios:
            return
        k = self._prot_k()
        avisos = []
        bandas = {}
        for bid in list(j.territorios):
            st = self.prot_barrio(bid)
            n = self.prot_nivel(bid)
            barrio = _barrio_nombre(self, bid)
            # los comercios que cerraron vuelven a abrir poco a poco si el precio es razonable
            if int(st["cerrados"]) > 0 and self.prot_pct(bid) <= nivel_normal()["pct"]:
                if self.dia >= int(st.get("reabre", 0) or 0):
                    st["cerrados"] = int(st["cerrados"]) - 1
                    st["reabre"] = self.dia + AJ.entero("reabre_dias")
                    avisos.append(AJ.frase("frases_reabre", azar, barrio=barrio))
            # la revuelta que se estaba preparando
            if int(st.get("revuelta", 0) or 0):
                if self.dia >= int(st["revuelta"]):
                    st["revuelta"] = 0
                    if n["revuelta"] > 0 and k > 0 and self.cfg["proteccion_revueltas"]:
                        self._prot_revuelta(bid, avisos)
                        continue
                    avisos.append(AJ.frase("frases_revuelta_calma", azar, barrio=barrio))
            if k <= 0:
                continue
            # la lealtad del barrio
            if n["barrio"]:
                rb = self.prot_lealtad(bid)
                rb["lealtad"] = max(0.0, min(100.0, float(rb["lealtad"]) + n["barrio"] * k))
                if n["barrio"] > 0 and azar.random() < 0.08:
                    avisos.append(AJ.frase("frases_gracias", azar, barrio=barrio))
            bandas[bid] = n["banda"] * k
            lealtad = float(self.prot_lealtad(bid)["lealtad"])
            # las quejas
            if azar.random() * 100 < n["queja"] * k:
                rb = self.prot_lealtad(bid)
                rb["lealtad"] = max(0.0, float(rb["lealtad"]) - AJ("queja_lealtad"))
                self.son("prot_queja", cat="interfaz", vol=0.6)
                avisos.append(AJ.frase("frases_queja", azar, barrio=barrio))
            # un comercio que cierra
            if azar.random() * 100 < n["cierre"] * k and int(st["cerrados"]) < AJ.entero("cierres_max"):
                st["cerrados"] = int(st["cerrados"]) + 1
                st["reabre"] = self.dia + AJ.entero("reabre_dias")
                self.son("prot_cierre", cat="interfaz", vol=0.6)
                avisos.append(AJ.frase("frases_cierre", azar, barrio=barrio))
            # una denuncia
            if azar.random() * 100 < n["denuncia"] * k:
                avisos.append(self._prot_denuncia(bid, barrio, azar))
            avisos += self.sis.proteccion_vecinos.al_dia_barrio(bid, barrio, n, k, azar)      # la prensa, o la ayuda de los vecinos
            avisos += self.sis.estilos.al_dia_barrio(bid, barrio, st, azar)                  # el código y los comerciantes hartos (estilos.py)
            # otra banda se alía con los vecinos
            if lealtad < AJ("alianza_lealtad") and azar.random() * 100 < n["alianza"] * k * self.sis.estilos.factor("alianza_barrio"):
                t = self._prot_alianza(bid, barrio, azar)
                if t:
                    avisos.append(t)
            # los vecinos se organizan
            if (n["revuelta"] > 0 and self.cfg["proteccion_revueltas"] and not st.get("revuelta") and lealtad < AJ("revuelta_lealtad")
                    and azar.random() * 100 < n["revuelta"] * k):
                st["revuelta"] = self.dia + AJ.entero("revuelta_dias")
                self.son("prot_revuelta", cat="interfaz", vol=0.5)
                avisos.append(AJ.frase("frases_revuelta_aviso", azar, barrio=barrio))
        self._prot_banda(bandas, avisos, azar)
        for t in avisos:
            if t:
                self.decir(t)

    def _prot_banda(self, bandas, avisos, azar):
        """Los tuyos: con la protección barata cobran menos y se enfrían; quien cobra en un barrio caro, algo más contento."""
        fichas = self.banda_fichas() if self.j.banda else []
        if not fichas or not bandas:
            return
        media = sum(bandas.values()) / len(bandas) * AJ("banda_todos_pct") / 100.0
        bajan = 0
        for f in fichas:
            d = media
            que, _, bid = str(f.get("tarea", "") or "").partition(":")
            if que in ("proteccion", "vigilar", "defender") and bid in bandas:
                d += bandas[bid]
            entero = int(d) + (1 if azar.random() < abs(d - int(d)) else 0) * (1 if d > 0 else -1)
            if entero:
                f["lealtad"] = max(0, min(100, int(f.get("lealtad", 50)) + entero))
                bajan += entero < 0
        if bajan and azar.random() < 0.35:
            avisos.append(AJ.frase("frases_banda_poco", azar))

    def _prot_denuncia(self, bid, barrio, azar):
        cobran = [f for f in self.banda_fichas() if str(f.get("tarea", "")) == "proteccion:" + bid and f.get("baja", 0) < self.dia] if self.j.banda else []
        if cobran:
            f = azar.choice(cobran)
            from .banda_propia import AJ as BP
            f["baja"] = self.dia + BP.entero("proteccion_baja_dias")
            f["detenido"] = True
            f["tarea"] = ""
            texto = AJ.frase("frases_denuncia_detenido", azar, barrio=barrio, n=f["n"])
            self.det_detener(f, "proteccion")
            return texto
        multa = min(self.j.dinero, AJ.entero("denuncia_multa"))
        self.j.dinero -= multa
        self.son("multa", cat="interfaz")
        if hasattr(self, "hon_antecedente"):
            self.hon_antecedente(1, tr("extorsión a comerciantes"))
        return AJ.frase("frases_denuncia_multa", azar, barrio=barrio, euros=multa)

    def _prot_alianza(self, bid, barrio, azar):
        from . import gente
        from . import epocas                                     # las de la época del barrio (1.8.4)
        bandas = [b for b in gente.nombres_bandas(epocas.epoca_barrio(self, bid), getattr(epocas.mapa_de_barrio(self, bid), "id", None))
                  if b != self.j.banda_nombre and b not in (self.j.tributos or {})]
        if not bandas:
            return ""
        banda = azar.choice(bandas)
        if hasattr(self, "rec_activa") and self.rec_activa():
            b = self.rec_banda(banda)
            b["fuerza"] = min(100.0, float(b["fuerza"]) + AJ("alianza_fuerza"))     # con los vecinos de su parte, vienen con más fuerza
            rb = self.rec_barrio(bid)
            rb["lealtad"] = max(0.0, float(rb["lealtad"]) - AJ("alianza_lealtad_resta"))
        elif not self.j.amenaza and self.cfg["sucesos"] and self.cfg["reconquista"] != "apagado":
            self.j.amenaza = {"territorio": bid, "banda": banda, "dia": self.dia + 1}    # se defiende como cualquier ataque (sistemas.py)
            return (AJ.frase("frases_alianza", azar, banda=banda, barrio=barrio) + " "
                    + tr("Van a por el barrio: tienes hasta la próxima medianoche para defenderlo, en el móvil, Territorios."))
        else:
            return ""
        self.son("amenaza_barrio", cat="interfaz", vol=0.6)
        return AJ.frase("frases_alianza", azar, banda=banda, barrio=barrio)

    def _prot_revuelta(self, bid, avisos):
        j = self.j
        barrio = _barrio_nombre(self, bid)
        if bid in j.territorios:
            j.territorios.remove(bid)
        j.barrios_banda.pop(bid, None)                           # nadie manda en él: los vecinos se lo quedan
        for f in self.banda_fichas() if j.banda else []:
            if str(f.get("tarea", "")).endswith(":" + bid):
                f["tarea"] = ""
        self.prot()["barrios"].pop(bid, None)
        self.cambiar_reputacion(-AJ("rep_revuelta"))
        j.stats["revueltas"] = j.stats.get("revueltas", 0) + 1
        self.son("prot_revuelta", cat="interfaz")
        avisos.append(AJ.frase("frases_revuelta", barrio=barrio))

    def prot_estado_txt(self, bid):
        st = self.prot()["barrios"].get(bid) or {}
        partes = [tr("Protección {nivel}: te da {euros} euros cada noche").format(nivel=self.prot_nivel_txt(bid), euros=self.prot_tributo(bid))]
        partes.append(tr("lealtad del barrio, {n} de 100").format(n=int(self.prot_lealtad(bid)["lealtad"])))
        if int(st.get("cerrados", 0) or 0):
            partes.append(tr("{n} comercios cerrados").format(n=int(st["cerrados"])))
        if self.sis.proteccion_vecinos.factor(bid) < 1.0:
            partes.append(tr("la prensa habla de lo que cobras y sus negocios venden menos"))
        if int(st.get("revuelta", 0) or 0):
            partes.append(tr("los vecinos preparan una revuelta para esta medianoche: baja el precio"))
        return ". ".join(partes)


# ====================================================================== el menú, en el móvil, Territorios
def opciones_territorios(p, Opcion):
    """La opción que se añade al menú de Territorios del móvil."""
    if getattr(p, "en_servidor", False) or not p.j.territorios:
        return []
    if not activo(p):
        return [Opcion(tr("El precio de la protección: lo de siempre, desactivado en Opciones"),
                       ayuda=tr("Se activa en Opciones, La calle: gente, policía y bandas, «Poner el precio de la protección en tus barrios».") )]
    return [Opcion(lambda: tr("El precio de la protección en tus barrios: {nivel} para todos").format(nivel=p.prot_nivel_txt()), lambda: menu_precios(p),
                   ayuda=tr("Lo que cobras a los negocios de tus barrios: para todos a la vez o barrio por barrio, baja, normal, alta, abusiva o una cantidad. "
                            "Barato, los vecinos te aprecian pero los tuyos se enfrían; caro, más dinero, pero quejas, cierres, denuncias, bandas que se alían con los "
                            "vecinos y hasta revueltas."))]


def menu_precios(p):
    from .menus import Menu, Opcion
    app, j = p.app, p.j

    def cambiar_todos(d):
        ids = [n["id"] for n in NIVELES]
        actual = p.prot()["todos"]
        i = ids.index(actual) if actual in ids else 0
        p.prot_poner(None, ids[(i + d) % len(ids)])
        p.son("menu_ajuste", cat="interfaz")

    def ops():
        lista = [Opcion(lambda: tr("Para todos tus barrios: {nivel}. Flechas para cambiarlo").format(nivel=p.prot_nivel_txt()), ajuste=cambiar_todos,
                        ayuda=" ".join(tr("{nombre}: {pct} por ciento de lo de siempre. {desc}").format(nombre=n["nombre"].capitalize(), pct=int(n["pct"]), desc=n["desc"]) for n in NIVELES)
                        + " " + tr("Vale para los barrios que no tienen un precio suyo."))]
        for bid in j.territorios:
            lista.append(Opcion(lambda bid=bid: tr("{barrio}. {estado}").format(barrio=_barrio_nombre(p, bid), estado=p.prot_estado_txt(bid)), lambda bid=bid: menu_barrio(p, bid, m),
                                ayuda=tr("Intro para ponerle a este barrio un precio suyo, o una cantidad exacta de euros por noche.")))
        lista.append(Opcion(tr("Cómo funciona el precio de la protección"), lambda: como_funciona(p),
                            ayuda=tr("Lo que pasa con cada precio, con las cifras de tu partida.")))
        return lista
    m = Menu(app, tr("El precio de la protección en tus barrios"), ops)
    app.abrir(m)


def menu_barrio(p, bid, padre=None):
    from .menus import Menu, Opcion, EntradaTexto
    app = p.app
    barrio = _barrio_nombre(p, bid)

    def poner(ident):
        def f():
            p.prot_poner(bid, ident)
            app.cerrar(mm)
            p.son("banda_caja", cat="interfaz", vol=0.5)
            app.decir(tr("En {barrio}, protección {nivel}: {euros} euros cada noche.").format(barrio=barrio, nivel=p.prot_nivel_txt(bid), euros=p.prot_tributo(bid)), True)
            if padre is not None:
                padre.refrescar(False)
        return f

    def cantidad():
        def hecho(t):
            try:
                n = int("".join(ch for ch in str(t) if ch.isdigit()) or "x")
            except ValueError:
                app.son("error")
                return app.decir(tr("Escribe solo la cantidad, en euros."), True)
            p.prot_poner(bid, "cantidad", n)
            if mm in app.pila:
                app.cerrar(mm)
            app.decir(tr("En {barrio} cobrarás {euros} euros cada noche: es como una protección {nivel}.").format(barrio=barrio, euros=p.prot_tributo(bid), nivel=p.prot_nivel(bid)["nombre"]), True)
            if padre is not None:
                padre.refrescar(False)
        app.abrir(EntradaTexto(app, tr("Euros por noche en {barrio}").format(barrio=barrio), hecho, inicial=str(p.prot_tributo(bid)), maximo=6,
                               ayuda=tr("Lo de siempre son {base} euros. Lo que pase depende de a qué precio se parezca más.").format(base=p.prot_base())))

    base = p.prot_base()
    ops = [Opcion(tr("Como el de todos tus barrios: {nivel}").format(nivel=(nivel(p.prot()["todos"]) or nivel_normal())["nombre"]), poner(""), callado=True,
                  ayuda=tr("Sin precio suyo: sigue el que pongas para todos."))]
    ops += [Opcion(tr("{nombre}: {euros} euros cada noche").format(nombre=n["nombre"].capitalize(), euros=int(round(base * n["pct"] / 100.0))), poner(n["id"]), callado=True, ayuda=n["desc"])
            for n in NIVELES]
    ops.append(Opcion(tr("Una cantidad a tu gusto"), cantidad, ayuda=tr("Escribes los euros que cobras cada noche en este barrio.")))
    mm = Menu(app, tr("El precio de la protección en {barrio}: ahora {nivel}").format(barrio=barrio, nivel=p.prot_nivel_txt(bid)), ops)
    app.abrir(mm)


def como_funciona(p):
    from .menus import Menu, Opcion
    app = p.app
    lineas = [tr("Cada barrio tuyo te paga cada medianoche; lo de siempre son {base} euros. Tú pones el precio: para todos a la vez o barrio por barrio.").format(base=p.prot_base())]
    lineas += [tr("{nombre}: el {pct} por ciento. {desc}").format(nombre=n["nombre"].capitalize(), pct=int(n["pct"]), desc=n["desc"]) for n in NIVELES]
    lineas += [tr("Lo que cobran los tuyos por protección en un barrio también sube o baja con su precio."),
               tr("Cada comercio que cierra quita un {pct} por ciento a lo que da el barrio; con un precio normal o barato, vuelven a abrir poco a poco.").format(pct=AJ.entero("cierre_pct")),
               tr("Con el precio abusivo y la lealtad del barrio por debajo de {n}, los vecinos se organizan: si no bajas el precio antes de la medianoche siguiente, pierdes el barrio.").format(n=AJ.entero("revuelta_lealtad")),
               *p.sis.proteccion_vecinos.explicacion(),
               tr("En Opciones, La calle, eliges lo que pesan las consecuencias, si hay revueltas, si los comerciantes hablan con la prensa y si los barrios que no pagan te ayudan.")]
    ops = [Opcion(t, ayuda=tr("Una parte de la explicación.")) for t in lineas]
    m = Menu(app, tr("Cómo funciona el precio de la protección"), ops)
    app.abrir(m)
