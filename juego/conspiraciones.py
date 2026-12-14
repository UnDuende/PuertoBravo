"""Las bandas rivales conspiran, y la guerra de sucesión (1.8.3). Opción «Conspiraciones de las bandas» (Opciones, La
calle: gente, policía y bandas): nunca, pocas, normal o muchas.

- Si tienes barrios, locales tomados o negocios, una banda puede pasar varios días preparando un golpe contra uno de
  ellos, sin decir nada. Si tienes informantes (los de Territorios, Defensa de tus barrios) o el barrio te es leal, te
  llegan pistas, cada vez más claras («dicen que los de tal banda preguntan por tu horario»). En el móvil, en La calle y
  la policía, Lo que traman las bandas: adelantarte (asaltar su escondite, una misión), sobornar a uno de ellos o poner
  una trampa (más guardias para ese día). Si no haces nada, el golpe llega con lo que ya existe: el ataque a tu barrio
  (Territorios), la banda que viene a por tu local tomado, o el destrozo en tu negocio, que ese día no da nada.
- Si eliminas al jefe de una banda (en el asalto a su escondite al adelantarte o, a veces, en el golpe al escondite de
  la reconquista), su barrio entra en guerra de sucesión unos días: tres lugartenientes se pelean (se oyen tiroteos a
  lo lejos), los receptadores de allí pagan menos, y al final gana uno, que te recuerda: puede ser un nuevo rival.
- Nunca a la vez que un asalto de la reconquista o que otro ataque a tus barrios, y con días de descanso entre uno y otro;
  con la reconquista en marcha, el golpe es contra tus locales o tus negocios. Va con los sucesos callejeros (la opción
  «sucesos»): sin ellos, no hay conspiraciones.
En un servidor en línea no hay conspiraciones: los barrios son de las bandas de los jugadores.

Los números y las frases están en data/datos/crimen_memoria.json (sección conspiraciones).
"""
from .i18n import tr
import random

from . import gente as G
from .ajustes import Ajustes
from .crimen_memoria import huecos, may, activo_aqui

AJ = Ajustes("conspiraciones", {
    "pocas_prob": 6, "normal_prob": 12, "muchas_prob": 22, "prepara_min": 3, "prepara_max": 6, "descanso_dias": 4,
    "pista_base": 20, "pista_informante": 25, "pista_lealtad": 15, "soborno_euros": 500, "soborno_ok": 65, "soborno_rep": 5,
    "trampa_euros": 400, "trampa_fama": 3, "adelantar_enemigos": 4, "adelantar_paga": 500, "jefe_pct": 50, "jefe_golpe_pct": 35,
    "negocio_pierde_pct": 60, "sucesion_min": 3, "sucesion_max": 5, "sucesion_precio": 80, "sucesion_tiros_cada": 45, "sucesion_tiros_prob": 50,
    "rep_golpe": 10, "respeto_rep": 30,
}, {
    "frases_pista_1": [tr("Dicen que los de {banda} preguntan por tu horario.")],
    "frases_pista_2": [tr("Alguien ha visto a gente de {banda} rondando {objetivo}, mirando quién entra y quién sale.")],
    "frases_pista_3": [tr("Un chivato te lo confirma: {banda} va a por {objetivo} {cuando}.")],
    "frases_soborno_ok": [tr("Uno de {banda} coge tu dinero y les convence de dejarlo. No habrá golpe contra {objetivo}.")],
    "frases_soborno_no": [tr("El de {banda} se ríe en tu cara y se lo cuenta a los suyos: ahora van a adelantar el golpe.")],
    "frases_trampa": [tr("Pones gente de confianza vigilando {objetivo} día y noche. Si vienen, les estarán esperando.")],
    "frases_trampa_funciona": [tr("Los de {banda} llegan a {objetivo} y se encuentran a tu gente esperándoles. Salen corriendo, y en la calle se ríen de ellos.")],
    "frases_golpe_negocio": [tr("{banda} ha reventado {objetivo}: cristales rotos y la caja vacía. Hoy pierdes {euros} euros.")],
    "frases_golpe_barrio": [tr("Lo que tramaban era esto: {banda} ataca {objetivo}.")],
    "frases_golpe_local": [tr("Lo que tramaban era esto: {banda} va a por {objetivo}. Defiéndelo desde su menú.")],
    "frases_adelanta_ok": [tr("Has golpeado primero: el escondite de {banda} ya no existe y el golpe contra {objetivo} se queda en nada.")],
    "frases_jefe": [tr("Entre los caídos está el jefe de {banda}.")],
    "frases_sucesion_empieza": [tr("Sin jefe, {banda} se rompe: {a}, {b} y {c} se pelean por mandar en {barrio}. Habrá tiros unos días.")],
    "frases_sucesion_tiros": [tr("Se oyen tiros a lo lejos: la guerra de sucesión de {banda} sigue.")],
    "frases_sucesion_fin": [tr("La guerra de sucesión de {banda} ha terminado: ahora manda {ganador}. Y no olvida quién mató a su jefe.")],
}, cero=("pista_base", "pista_informante", "pista_lealtad", "soborno_rep", "trampa_fama", "jefe_pct", "jefe_golpe_pct", "sucesion_tiros_prob", "rep_golpe",
         "pocas_prob", "normal_prob", "muchas_prob"))


def nivel(p):
    n = p.cfg["conspiraciones"]
    return "nunca" if not activo_aqui(p) or not p.cfg["sucesos"] or n not in ("pocas", "normal", "muchas") else n


def _cuando(faltan):
    return tr("hoy mismo") if faltan <= 0 else tr("mañana") if faltan == 1 else tr("dentro de {n} días").format(n=faltan)


class Conspiraciones:
    """Mixin de Partida."""

    def cs(self):
        c = self.cm()["conspira"]
        return c if isinstance(c, dict) else None

    def cs_objetivos(self):
        """Lo tuyo que se puede atacar: barrios, locales tomados y negocios. [{"tipo", "id", "nombre", "mapa"}]"""
        out = []
        reconquista = self.rec_activa()                          # con la reconquista en marcha, los asaltos a tus barrios los lleva ella
        from . import epocas
        for m in epocas.mapas_de(self, epocas.actual(self)):     # lo de tu época: en 1929 no se trama contra tus barrios de hoy (1.8.4)
            for b in getattr(m, "barrios", []) or []:
                if b["id"] in self.j.territorios and not reconquista:
                    out.append({"tipo": "barrio", "id": b["id"], "nombre": b["nombre"], "mapa": m.id})
        from . import locales
        try:
            for l, _e in locales.tomados(self):
                out.append({"tipo": "local", "id": l.id, "nombre": l.nombre, "mapa": l.mapa})
        except Exception:
            pass
        for pid in self.j.propiedades:
            l = self.lugares.get(pid)
            if l is not None and l.tipo == "negocio" and not any(o["id"] == l.id for o in out):
                out.append({"tipo": "negocio", "id": l.id, "nombre": l.nombre, "mapa": l.mapa})
        return out

    def _cs_bandas(self):
        """Las bandas que pueden tramar algo: ni la tuya, ni las que te respetan, ni las que están en tregua o te pagan."""
        out = []
        for n in G.nombres_bandas():
            if n == self.j.banda_nombre or self.rep_banda(n) >= AJ("respeto_rep") or n in self.j.tributos:
                continue
            b = ((self.j.reconquista.get("bandas") if isinstance(self.j.reconquista, dict) else None) or {}).get(n) or {}
            if b.get("tregua") and self.dia <= b["tregua"]:        # en tregua (reconquista.py), sin crear su estado
                continue
            out.append(n)
        return out

    # ------------------------------------------------------------------ cada medianoche
    def dia_conspiraciones(self):
        nv = nivel(self)
        d = self.cm()
        s = d["sucesion"]
        if isinstance(s, dict) and self.dia >= int(s.get("hasta", 0)):
            self._cs_fin_sucesion(s)
        if nv == "nunca":
            return
        c = self.cs()
        if c is not None:
            if self.dia >= int(c["dia"]):
                self._cs_golpe(c)
            else:
                self._cs_pista(c)
            return
        if self.dia < int(d.get("cons_descanso", 0)) or self.j.amenaza or (self.j.reconquista.get("asalto") if isinstance(self.j.reconquista, dict) else None):
            return
        objetivos = self.cs_objetivos()
        bandas = self._cs_bandas()
        if not objetivos or not bandas or random.random() * 100 >= AJ(nv + "_prob"):
            return
        o = random.choice(objetivos)
        c = {"banda": random.choice(bandas), "obj": o, "inicio": self.dia, "pistas": 0, "trampa": False,
             "dia": self.dia + random.randint(*sorted((AJ.entero("prepara_min"), AJ.entero("prepara_max"))))}
        d["conspira"] = c
        self._cs_pista(c)

    def cs_calidad(self, c):
        """Lo bien informado que estás: tus informantes y la lealtad del barrio (reconquista.py)."""
        r = self.j.reconquista if isinstance(self.j.reconquista, dict) else {}
        inf = int(r.get("informantes", 0) or 0)
        leal = 0.0
        if c["obj"]["tipo"] == "barrio":
            leal = float(((r.get("barrios") or {}).get(c["obj"]["id"]) or {}).get("lealtad", 0) or 0)
        return inf, leal

    def _cs_pista(self, c):
        inf, leal = self.cs_calidad(c)
        prob = AJ("pista_base") + AJ("pista_informante") * inf + AJ("pista_lealtad") * (leal / 100.0)
        if random.random() * 100 >= prob:
            return False
        c["pistas"] = min(3, int(c.get("pistas", 0)) + 1)
        faltan = int(c["dia"]) - self.dia
        texto = AJ.frase("frases_pista_" + str(c["pistas"]), banda=c["banda"], objetivo=c["obj"]["nombre"], cuando=_cuando(faltan))
        self.son("conspiracion_pista", cat="interfaz", vol=0.6)
        self.decir(texto + tr(" Lo que puedes hacer, en el móvil: La calle y la policía, Lo que traman las bandas."))
        return True

    def _cs_golpe(self, c):
        self.cm()["conspira"] = None
        self.cm()["cons_descanso"] = self.dia + AJ.entero("descanso_dias")
        o, banda = c["obj"], c["banda"]
        if c.get("trampa"):
            self.son("barrio_defendido", cat="interfaz")
            self.decir(AJ.frase("frases_trampa_funciona", banda=banda, objetivo=o["nombre"]))
            self.cambiar_rep_banda(banda, -AJ("rep_golpe"), hablar=False)
            if AJ("trampa_fama"):
                self.cambiar_reputacion(AJ("trampa_fama"))
            return "trampa"
        asalto = self.j.reconquista.get("asalto") if isinstance(self.j.reconquista, dict) else None
        if o["tipo"] == "barrio" and o["id"] in self.j.territorios and not self.j.amenaza and not asalto and not self.rec_activa():
            self.j.amenaza = {"territorio": o["id"], "banda": banda, "dia": self.dia}
            self.son("amenaza_barrio", cat="interfaz")
            self.decir(AJ.frase("frases_golpe_barrio", banda=banda, objetivo=o["nombre"]) + " " +
                       tr("Tienes hasta la próxima medianoche para defenderlo, desde el móvil, en Territorios. Si no vas, lo intentan salvar los que tengas defendiendo el barrio."))
            return "barrio"
        if o["tipo"] == "local":
            from . import locales
            l = self.lugares.get(o["id"])
            e = locales.estado(self, l) if l is not None else None
            if e is not None and not e.get("amenaza"):
                e["amenaza"] = {"banda": banda, "dia": self.dia + locales.AJ.entero("banda_dias")}
                self.son("amenaza_barrio", cat="interfaz")
                self.decir(AJ.frase("frases_golpe_local", banda=banda, objetivo=o["nombre"]))
                return "local"
        l = self.lugares.get(o["id"])
        euros = 0
        if l is not None and l.tipo == "negocio":
            euros = int(self.ingreso_negocio(l) * AJ("negocio_pierde_pct") / 100.0)
        else:
            euros = int(self.precio("tributo_territorio", 300) * AJ("negocio_pierde_pct") / 100.0)
        euros = min(euros, self.j.dinero)
        self.j.dinero -= euros
        self.son("mision_fallo", cat="interfaz")
        self.decir(AJ.frase("frases_golpe_negocio", banda=banda, objetivo=o["nombre"], euros=euros))
        return "negocio"

    # ------------------------------------------------------------------ lo que puedes hacer
    def cs_sobornar(self):
        c = self.cs()
        if c is None:
            return False
        if not self.pagar(AJ.entero("soborno_euros")):
            return False
        if random.random() * 100 < AJ("soborno_ok"):
            self.cm()["conspira"] = None
            self.cm()["cons_descanso"] = self.dia + AJ.entero("descanso_dias")
            self.cambiar_rep_banda(c["banda"], AJ("soborno_rep"), hablar=False)
            self.son("trato", cat="interfaz", vol=0.6)
            self.decir(AJ.frase("frases_soborno_ok", banda=c["banda"], objetivo=c["obj"]["nombre"]), True)
            return True
        c["dia"] = max(self.dia, int(c["dia"]) - 1)
        self.decir(AJ.frase("frases_soborno_no", banda=c["banda"], objetivo=c["obj"]["nombre"]), True)
        return False

    def cs_trampa(self):
        c = self.cs()
        if c is None or c.get("trampa"):
            return False
        if not self.pagar(AJ.entero("trampa_euros")):
            return False
        c["trampa"] = True
        self.son("territorio", cat="interfaz")
        self.decir(AJ.frase("frases_trampa", objetivo=c["obj"]["nombre"]), True)
        return True

    def cs_motivo_adelantar(self):
        if self.cs() is None:
            return tr("ya no traman nada")
        if self.mundo.tipo != "ciudad":
            return tr("los escondites están en las ciudades: ve a una")
        if self.mision or self.trabajo or getattr(self, "guerra", None):
            return tr("termina antes lo que tienes entre manos")
        if self.j.estrellas:
            return tr("con la policía detrás no es momento")
        return ""

    def cs_adelantar(self):
        """Golpeas primero: una misión contra su escondite. Si cae el jefe, guerra de sucesión."""
        motivo = self.cs_motivo_adelantar()
        if motivo:
            self.app.son("error")
            self.decir(may(motivo) + ".", True)
            return False
        c = self.cs()
        banda = c["banda"]
        ls = [l for l in self.mundo.lugares.values() if l.tipo not in ("salida", "embarcadero") and self.mundo.barrio(l.x, l.y)["id"] not in self.j.territorios]
        ls = ls or [l for l in self.mundo.lugares.values() if l.tipo not in ("salida", "embarcadero")]
        if not ls:
            return False
        l = random.choice(ls)
        tipos, _ref = G.tipos_de_banda(banda)
        base, duro = (tipos[0], tipos[-1]) if tipos else ("pandillero", "pandillero_duro")
        n = max(2, AJ.entero("adelantar_enemigos"))
        jefe = random.random() * 100 < AJ("jefe_pct")
        enemigos = [G.grupo(base, n - 1, tipo=tr("Pandillero de {banda}").format(banda=banda), arma="pistola", salud=70)]
        if jefe:
            enemigos.append(dict(G.grupo(duro, 1, arma="subfusil", salud=110), tipo=tr("El jefe de {banda}").format(banda=banda), salud=130))
        else:
            enemigos.append(G.grupo(duro, 1, tipo=tr("Matón de {banda}").format(banda=banda), arma="escopeta", salud=95))
        texto = tr("Los de {banda} se esconden junto a {lugar}, preparando el golpe contra {objetivo}.").format(banda=banda, lugar=l.nombre, objetivo=c["obj"]["nombre"])
        if jefe:
            texto += " " + tr("Dicen que hoy está allí su jefe.")

        def hecho():
            cc = self.cs()
            if cc is not None and cc.get("banda") == banda:
                self.cm()["conspira"] = None
                self.cm()["cons_descanso"] = self.dia + AJ.entero("descanso_dias")
            self.cambiar_rep_banda(banda, -AJ("rep_golpe"), hablar=False)
            self.decir(AJ.frase("frases_adelanta_ok", banda=banda, objetivo=c["obj"]["nombre"]))
            if jefe:
                self.cs_jefe_caido(banda)
        self._empezar_repetible({"id": "adelantar_golpe", "titulo": tr("Golpear primero a {banda}").format(banda=banda), "lugar": l.id, "contador": "golpes_adelantados",
                                 "banda": banda, "pasos": [{"tipo": "eliminar", "lugar": l.id, "texto": texto, "enemigos": enemigos}],
                                 "recompensa": {"dinero": AJ.entero("adelantar_paga")}, "al_completar": hecho})
        return True

    # ------------------------------------------------------------------ el jefe cae: guerra de sucesión
    def cs_jefe_caido(self, banda, pct=100.0):
        """Ha caído el jefe de una banda (con esa probabilidad, por ciento): su barrio entra en guerra de sucesión."""
        if nivel(self) == "nunca" or not banda or random.random() * 100 >= pct:
            return None
        d = self.cm()
        if isinstance(d["sucesion"], dict):
            return None
        barrios = []
        for m in self.mapas.values():
            if (getattr(m, "epoca", None) or None) != G.epoca_banda(banda):      # la sucesión es en un barrio de su época (1.8.4)
                continue
            for b in getattr(m, "barrios", []) or []:
                if b["id"] not in self.j.territorios and (self.j.barrios_banda.get(b["id"]) or b.get("banda")) == banda:
                    barrios.append((m, b))
        if not barrios:
            libres = [(self.mundo, b) for b in getattr(self.mundo, "barrios", []) or [] if b["id"] not in self.j.territorios]
            barrios = [random.choice(libres)] if libres else []
        if not barrios:
            return None
        noms = set()
        while len(noms) < 3:
            g = random.choice("hm")
            noms.add(f"{random.choice(G.nombres(g))}|{g}")
        lug = [{"nombre": x.split("|")[0], "genero": x.split("|")[1]} for x in noms]
        s = {"banda": banda, "barrios": [b["id"] for _m, b in barrios], "nombres": [b["nombre"] for _m, b in barrios], "mapas": [m.id for m, _b in barrios],
             "hasta": self.dia + random.randint(*sorted((AJ.entero("sucesion_min"), AJ.entero("sucesion_max")))), "lugartenientes": lug}
        d["sucesion"] = s
        self.decir(AJ.frase("frases_jefe", banda=banda) + " " + AJ.frase("frases_sucesion_empieza", banda=banda, a=lug[0]["nombre"], b=lug[1]["nombre"],
                                                                             c=lug[2]["nombre"], barrio=s["nombres"][0]))
        return s

    def cs_en_sucesion(self, barrio_id):
        s = self.cm()["sucesion"]
        return isinstance(s, dict) and barrio_id in s.get("barrios", [])

    def cs_factor_precio(self, barrio_id):
        """Mientras dura la guerra de sucesión, los receptadores de allí pagan menos."""
        return AJ("sucesion_precio") / 100.0 if self.cs_en_sucesion(barrio_id) else 1.0

    def cs_revisar(self):
        """La guerra de sucesión se oye: tiros a lo lejos cuando estás cerca de ese barrio."""
        s = self.cm()["sucesion"]
        if not isinstance(s, dict) or self.mundo.id not in s.get("mapas", []):
            return
        if self.t - getattr(self, "_cs_t_tiros", -999.0) < AJ("sucesion_tiros_cada"):
            return
        self._cs_t_tiros = self.t
        if random.random() * 100 >= AJ("sucesion_tiros_prob"):
            return
        x, y = self.pos()
        ang = random.uniform(0, 6.283)
        import math
        self.son("tiros_lejanos", xy=(x + math.sin(ang) * 140, y + math.cos(ang) * 140), ref=60, maxd=400, vol=0.7)
        b = self.cm_barrio()
        if b and b["id"] in s["barrios"] and self.t - getattr(self, "_cs_t_frase", -999.0) > 300:
            self._cs_t_frase = self.t
            self.decir(AJ.frase("frases_sucesion_tiros", banda=s["banda"]))

    def _cs_fin_sucesion(self, s):
        self.cm()["sucesion"] = None
        g = random.choice(s.get("lugartenientes") or [{"nombre": random.choice(G.nombres("h")), "genero": "h"}])
        self.decir(AJ.frase("frases_sucesion_fin", banda=s["banda"], ganador=g["nombre"]))
        from . import rivales
        if rivales.nivel(self) != "nunca":
            self.rv_crear("banda", g["genero"], "sucesion", s["nombres"][0] if s.get("nombres") else "", banda=s["banda"],
                          tono=1.3 if g["genero"] == "m" else 0.9, nombre=g["nombre"] + " " + random.choice(G.lista("apellidos")), hablar=False)

    def cs_txt(self):
        """Lo que sabes de lo que traman, en una frase."""
        c = self.cs()
        partes = []
        if c is not None and c.get("pistas"):
            faltan = int(c["dia"]) - self.dia
            if c["pistas"] >= 3:
                partes.append(tr("{banda} va a por {objetivo} {cuando}").format(banda=c["banda"], objetivo=c["obj"]["nombre"], cuando=_cuando(faltan)))
            elif c["pistas"] == 2:
                partes.append(tr("{banda} ronda {objetivo}").format(banda=c["banda"], objetivo=c["obj"]["nombre"]))
            else:
                partes.append(tr("{banda} pregunta por ti").format(banda=c["banda"]))
            if c.get("trampa"):
                partes.append(tr("tu gente vigila {objetivo}").format(objetivo=c["obj"]["nombre"]))
        s = self.cm()["sucesion"]
        if isinstance(s, dict):
            partes.append(tr("guerra de sucesión de {banda} en {barrio}").format(banda=s["banda"], barrio=", ".join(s.get("nombres", []))))
        return ". ".join(may(p) for p in partes) if partes else tr("No sabes de nada")
