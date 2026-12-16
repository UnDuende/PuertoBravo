"""El servicio de agente de policía por dentro: refuerzos, el traslado de los detenidos y la taquilla de la comisaría.

Es un subsistema (p.sis.policia_servicio) que el oficio de policía (agente.py) llama en sus momentos:

- Refuerzos. Durante un aviso con sospechosos a pie, la emisora (Mayúsculas J, a pie o al volante) pide refuerzos:
  a los pocos segundos llega otra patrulla, se bajan sus agentes y van a por los que huyen o se resisten; al alcanzarlos
  los esposan y se los llevan. Mientras hay refuerzos, quien huye no se da por perdido tan pronto. Hay un tope de
  peticiones por aviso y cada una rebaja un poco la paga del aviso (opción «De servicio, pedir refuerzos»).
- Traslado. Con la opción «De agente, los detenidos: los llevas tú», el detenido esposado se queda a tu lado: Intro
  junto a tu coche patrulla (o subirte con él al lado) le mete atrás, el GPS te lleva a la comisaría más cercana y al
  parar junto a ella le entregas y cobras un extra. Si tardas demasiado, se escapa o se hace cargo otra unidad sin
  extra; si la patrulla queda destrozada, se pierde. Al acabar el turno, una unidad recoge a los que queden, sin extra.
- La taquilla. En la comisaría, «Tu taquilla»: ponerte el uniforme (el de policía de los uniformes, que te dan al
  ingresar) y recoger la dotación del turno en el armero (pistola aturdidora y espray), que se devuelve al acabar el
  turno sin tocar lo que es tuyo. De uniforme, la gente obedece algo más al alto y el aviso se paga un poco mejor.

Los números y las frases están con los demás del oficio, en vida.json, sección policia_oficio.
"""
import math
import random

from .i18n import tr
from . import accesibilidad, disfraces
from . import gente as G
from .agente import AJ
from .entidades import Persona
from .policia_equipo import AJ as EQ
from .subsistemas import Subsistema, registrar

# Lo que da el armero en cada turno: identificadores de armas.json (no se traducen).
DOTACION = ("pistola_aturdidora", "gas_pimienta")


def opciones(lista_p, si_no):
    """Las opciones de Opciones, en La calle: gente, policía y bandas, con las demás del oficio de policía."""
    return [
        si_no("policia_refuerzos", tr("De servicio, pedir refuerzos por la emisora"),
              tr("Con sí, que es lo de serie, durante un aviso con sospechosos a pie puedes pedir refuerzos por la emisora: Mayúsculas J, a pie o al volante, y «Emisora: pedir refuerzos». "
                 "A los {s} segundos llega otra patrulla y sus {n} agentes van a por los que huyen o se resisten, los esposan y se los llevan; mientras están, quien huye no se te pierde tan pronto. "
                 "Puedes pedirlos {m} veces por aviso, y cada vez el aviso se paga un {d} por ciento menos. Con no, la emisora no manda refuerzos y lo resuelves tú solo. "
                 "Las cifras se cambian en el editor de mods. Solo jugando en solitario.").format(
                  s=AJ.entero("refuerzos_llegada"), n=AJ.entero("refuerzos_agentes"), m=AJ.entero("refuerzos_max"), d=AJ.entero("refuerzos_descuento")),
              depende="oficio_policia"),
        lista_p("policia_traslado", tr("De agente, los detenidos"),
                {"unidad": tr("se los lleva una unidad"), "tu": tr("los llevas tú a comisaría")},
                tr("Qué pasa al esposar a alguien de servicio. Con «se los lleva una unidad», que es lo de serie, como siempre: una unidad se lo lleva a comisaría en el acto. "
                   "Con «los llevas tú», se queda esposado a tu lado y te sigue: Intro junto a tu coche patrulla le mete en el asiento de atrás, o súbete con él al lado. "
                   "Caben {plazas}. El GPS te lleva a la comisaría más cercana; al parar junto a ella, o al llegar a pie con él, le entregas y cobras {extra} euros más por cada uno, "
                   "con el extra de tu rango. Tienes {plazo} segundos: si tardas más, quien va a pie se te escapa y a quien va en el coche se lo lleva otra unidad sin extra; "
                   "si te destrozan la patrulla, se pierden. Mientras llevas detenidos no entran avisos nuevos. Al acabar el turno, una unidad recoge a los que queden, sin extra. "
                   "Solo jugando en solitario.").format(plazas=AJ.entero("traslado_plazas"), extra=AJ.entero("traslado_extra"), plazo=AJ.entero("traslado_plazo")),
                depende="oficio_policia"),
        si_no("policia_taquilla", tr("De agente, tu taquilla: uniforme y dotación"),
              tr("Con sí, que es lo de serie, al ingresar en la policía te dan el uniforme, y en cualquier comisaría tienes «Tu taquilla»: ponerte o quitarte el uniforme, y, "
                 "de servicio, recoger la dotación del turno en el armero: una pistola aturdidora y un espray de defensa, cargados y gratis. Lo que te dan se devuelve al acabar el turno; "
                 "si ya tenías uno tuyo, el armero te lo recarga y es tuyo. No hace falta llevar el uniforme, pero con él puesto, de servicio, la gente obedece un {alto} por ciento más "
                 "al darle el alto y cada aviso se paga un {paga} por ciento más. Con no, no hay taquilla ni dotación. Solo jugando en solitario.").format(
                  alto=AJ.entero("uniforme_alto"), paga=AJ.entero("uniforme_paga")),
              depende="oficio_policia"),
        si_no("policia_conductor_marcha", tr("De agente, el conductor se va tras la multa o el aviso"),
              tr("Con sí, que es lo de serie, cuando pones una multa a un conductor o le dejas en un aviso, arranca y se va con su coche: oyes el motor que se aleja "
                 "calle abajo. Si el coche ha quedado muy destrozado en la persecución, no puede: se queda donde está, como antes. Si le detienes, el coche se queda. "
                 "Con no, como antes: el coche se queda parado donde lo paraste. Solo jugando en solitario."),
              depende="oficio_policia"),
    ]


@registrar
class PoliciaServicio(Subsistema):
    nombre = "policia_servicio"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    def _al_tiempo(self, minutos, dt=0.0):
        """Una dotación que quedó prestada de un turno que no terminó como tal (se cargó la partida a mitad): se devuelve."""
        pol = self.j.policia or {}
        if (pol.get("dotacion") or pol.get("municion_prestada")) and not self.p.de_servicio():
            self.devolver_dotacion(pol.get("dotacion"))

    # ------------------------------------------------------------------ ayudantes
    def _t(self):
        p = self.p
        return p.trabajo if p.de_servicio() else None

    def _aviso(self):
        t = self._t()
        return t.get("aviso") if t else None

    def _patrulla(self):
        t = self._t() or {}
        v = t.get("patrulla")
        return v if v is not None and not v.muerto and v in self.p.vehiculos else None

    def patrulla(self):
        """Tu coche patrulla, si estás de servicio y sigue entero."""
        return self._patrulla()

    @staticmethod
    def activos(a):
        """Los sospechosos del aviso que aún hay que detener: ni caídos ni rendidos."""
        return [s for s in (a or {}).get("sospechosos", []) if not s.muerto and not getattr(s, "rendido", False)]

    def _comisarias(self):
        return [l for l in self.p.mundo.lugares.values() if l.tipo == "comisaria"]

    # ------------------------------------------------------------------ refuerzos
    def _ref(self, a):
        return a.setdefault("refuerzos", {"pedidos": 0, "pendientes": [], "agentes": [], "coches": [], "n": 0})

    def refuerzos_motivo(self):
        """Por qué no se pueden pedir refuerzos ahora, o cadena vacía."""
        p = self.p
        if not p.cfg["policia_refuerzos"]:
            return tr("Los refuerzos están desactivados en Opciones, La calle.")
        a = self._aviso()
        if not a:
            return tr("Central: no tiene ningún aviso en curso. Los refuerzos se piden durante un aviso.")
        if a.get("fase") != "actuar" or not self.activos(a):
            return tr("Central: los refuerzos salen cuando hay sospechosos a pie a los que detener.")
        if self._ref(a)["pedidos"] >= AJ.entero("refuerzos_max"):
            return AJ.frase("frases_refuerzos_no", n=AJ.entero("refuerzos_max"))
        return ""

    def refuerzos_activos(self, a):
        r = (a or {}).get("refuerzos")
        if not r:
            return False
        return bool(r["pendientes"]) or any(not ag.muerto and ag in self.p.personas for ag in r["agentes"])

    def pedir_refuerzos(self):
        p = self.p
        motivo = self.refuerzos_motivo()
        if motivo and self._esperan_unidad():                     # sin sospechosos a los que detener, pero con esposados lejos de la patrulla
            return self.pedir_recogida()
        if motivo:
            p.app.son("error")
            p.decir(motivo, True)
            return False
        a = self._aviso()
        r = self._ref(a)
        r["pedidos"] += 1
        r["pendientes"].append(p.t + AJ("refuerzos_llegada"))
        desc = AJ("refuerzos_descuento")
        a["paga_mult"] = float(a.get("paga_mult", 1.0)) * max(0.0, 1.0 - desc / 100.0)
        p.son("emisora", cat="interfaz")
        texto = AJ.frase("frases_refuerzos_pedidos", segundos=AJ.entero("refuerzos_llegada"))
        if desc:
            texto += " " + tr("La paga de este aviso baja un {d} por ciento.").format(d=AJ.entero("refuerzos_descuento"))
        quedan = AJ.entero("refuerzos_max") - r["pedidos"]
        texto += " " + (tr("Puedes pedirlos una vez más en este aviso.") if quedan == 1 else
                        tr("Ya no puedes pedir más en este aviso.") if quedan <= 0 else tr("Puedes pedirlos {n} veces más en este aviso.").format(n=quedan))
        p.decir(texto, True)
        return True

    def _llegan_refuerzos(self, a):
        p = self.p
        r = self._ref(a)
        x, y = p.pos()
        objetivos = self.activos(a)
        if not objetivos:
            p.decir(tr("Central: la patrulla de refuerzo se vuelve, ya no hace falta."), canal="policia")
            return
        o = min(objetivos, key=lambda s: s.dist(x, y))
        m = p.mundo
        cx, cy = o.x + random.uniform(-10, 10), o.y + random.uniform(-10, 10)
        if m.tipo != "mar" and m.NX >= 2 and m.NY >= 2 and "patrulla" in p.modelos:
            cy = m.carril("H", m._idx(o.y, m.NY), 1)
            v = p.crear_vehiculo("patrulla", cx, cy, 1, "aparcado", tr("La patrulla de refuerzo"), "refuerzo")
            v.ocupado = False
            r["coches"].append(v)
            p.son("sirena", xy=(cx, cy), ref=14, maxd=260, vol=0.6)
            p.son("puerta_coche", xy=(cx, cy))
        n = max(1, AJ.entero("refuerzos_agentes"))
        for _ in range(n):
            f = G.agentes_nivel(1)
            r["n"] += 1
            ag = G.vestir(Persona("policia", *m.punto_libre(cx + random.uniform(-3, 3), cy + random.uniform(-3, 3)),
                                  tr("Agente de refuerzo {n}").format(n=r["n"])), f)
            ag.nombre = tr("Agente de refuerzo {n}").format(n=r["n"])
            ag.hostil, ag.estado, ag.tag, ag.acecha, ag.refuerzo = False, "quieto", "refuerzo", True, True      # los mueve este módulo, no la calle
            p.personas.append(ag)
            r["agentes"].append(ag)
        p.decir(AJ.frase("frases_refuerzos_llegan", n=n, situar=p.situar(cx, cy, tr("Está"))), canal="policia")

    def _mover_refuerzos(self, a, dt):
        p = self.p
        r = a.get("refuerzos")
        if not r:
            return
        for t_llega in [t for t in r["pendientes"] if t <= p.t]:
            r["pendientes"].remove(t_llega)
            self._llegan_refuerzos(a)
        r["agentes"] = [ag for ag in r["agentes"] if not ag.muerto and ag in p.personas]
        vel = AJ("refuerzos_vel")
        alcance = AJ("refuerzos_alcance")
        for ag in r["agentes"]:
            # primero quien huye o se resiste; sin nadie así, se llevan también a quien se ha rendido y sigue esperando
            objetivos = self.activos(a) or [s for s in a.get("sospechosos", []) if not s.muerto]
            if not objetivos:
                return
            s = min(objetivos, key=lambda q: q.dist(ag.x, ag.y))
            if ag.dist(s.x, s.y) > alcance:
                p._andar_hacia(ag, s.x, s.y, vel, dt)
                ag.t_paso -= dt
                if ag.t_paso <= 0:
                    ag.t_paso = 0.3
                    p.son("paso_npc", xy=(ag.x, ag.y), ref=3, maxd=30, vol=0.8, tono=0.85)
                continue
            self._detiene_refuerzo(a, ag, s)

    def _detiene_refuerzo(self, a, ag, s):
        """Un agente de refuerzo alcanza a un sospechoso: le esposa y la patrulla de refuerzo se lo lleva. Cuenta para el aviso."""
        p = self.p
        a["sospechosos"].remove(s)
        if s in p.personas:
            p.personas.remove(s)
        if p.objetivo is s:
            p.objetivo = None
        a["detenidos"] += 1
        a["por_refuerzos"] = int(a.get("por_refuerzos", 0)) + 1
        p.son("esposas", xy=(s.x, s.y), ref=5, maxd=60)
        p.decir(AJ.frase("frases_refuerzos_detienen", agente=ag.nombre, nombre=s.nombre))

    def perdido(self, a, s, x, y):
        """¿Se ha perdido de vista quien huye? Lejos de ti y, si hay refuerzos, también de ellos, y con más margen."""
        r = a.get("refuerzos") or {}
        d = s.dist(x, y)
        tope = AJ("huida_perder_metros")
        if self.refuerzos_activos(a):
            tope *= AJ("refuerzos_perder_mult")
            d = min([d] + [ag.dist(s.x, s.y) for ag in r.get("agentes", []) if not ag.muerto])
        d = min(d, self.p.sis.patrulla_ordenes.distancia_a(s))      # quien patrulla contigo le persigue por orden tuya
        return d > tope

    def sostiene(self, a):
        """Con los refuerzos en el aviso, o con quien patrulla contigo detrás de un sospechoso, alejarte de él no es abandonarlo."""
        return self.refuerzos_activos(a) or self.p.sis.patrulla_ordenes.persigue()

    def conductor_se_va(self, v):
        """Tras la multa o el aviso, el conductor arranca y se va con su coche, que vuelve al tráfico y se aleja. Devuelve
        lo que se dice, o cadena vacía si se queda (sin la opción, o con el coche destrozado)."""
        p = self.p
        if not p.cfg["policia_conductor_marcha"] or v.muerto or v.ardiendo >= 0 or v not in p.vehiculos \
                or v.salud < v.salud_max * EQ("conductor_salud_min") / 100.0:
            return ""
        v.tag, v.hostil, v.no_embestir = None, False, False
        v.ia, v.ocupado, v.vel, v.t_parado = "trafico", True, 0.0, 0.0
        v.vel_obj = EQ.entre("conductor_vel_min", "conductor_vel_max")
        if p.objetivo is v:
            p.objetivo = None
        p.son("arranque", xy=(v.x, v.y), ref=6, maxd=90)
        return EQ.frase("frases_conductor_marcha")

    def limpiar_aviso(self, a):
        """Al cerrarse el aviso: los agentes de refuerzo se suben a su patrulla y se van."""
        p = self.p
        r = (a or {}).get("refuerzos")
        if not r:
            return
        for ag in r["agentes"]:
            if ag in p.personas:
                p.personas.remove(ag)
            if p.objetivo is ag:
                p.objetivo = None
        for v in r["coches"]:
            if v in p.vehiculos and v is not p.j.veh:
                p.quitar_vehiculo(v)
        r["agentes"], r["coches"], r["pendientes"] = [], [], []

    def opciones_emisora(self, Opcion, cerrar_y):
        """Lo que añade la emisora al menú de Mayúsculas J, de servicio: refuerzos, una unidad que recoja a los esposados y la cámara."""
        p = self.p
        if not p.de_servicio():
            return []
        a = self._aviso()
        pedidos = self._ref(a)["pedidos"] if a else 0
        ops = []

        def texto():
            motivo = self.refuerzos_motivo()
            if motivo and self._esperan_unidad():
                return tr("Emisora: pedir refuerzos. Vendrá una unidad a recoger a los esposados que esperan")
            return tr("Emisora: pedir refuerzos") + (". " + motivo if motivo else tr(". Quedan {n} peticiones en este aviso").format(n=AJ.entero("refuerzos_max") - pedidos))
        if p.cfg["policia_refuerzos"]:
            ops.append(Opcion(texto, cerrar_y(self.pedir_refuerzos),
                              ayuda=tr("Llamas a la central para que mande otra patrulla. Llega a los pocos segundos y sus agentes detienen a los que huyen o se resisten. "
                                       "Sale cuando hay sospechosos a pie; hay un tope por aviso y cada petición rebaja un poco la paga del aviso. Sin sospechosos a los que "
                                       "detener, si tienes a alguien esposado lejos de tu patrulla, viene una unidad a recogerle.")))
        if self._esperan_unidad():
            ops.append(Opcion(lambda: tr("Emisora: pedir una unidad que recoja a {nombres}").format(nombres=", ".join(e["nombre"] for e in self._esperan_unidad())),
                              cerrar_y(self.pedir_recogida),
                              ayuda=tr("Para los esposados que no caben en tu patrulla o que esperan lejos de ella: llega una unidad en unos {s} segundos y se los lleva a comisaría. "
                                       "Mientras, esperan donde están y no se escapan. El traslado se paga en parte.").format(s=EQ.entero("recogida_llegada"))))
        return ops + p.sis.policia_equipo.opciones_emisora(Opcion, cerrar_y)

    # ------------------------------------------------------------------ aturdir a un sospechoso
    def al_aturdir(self, s):
        """De servicio, rociar o aturdir a un sospechoso del aviso cuenta para que se rinda. Devuelve True si se rinde."""
        p = self.p
        a = self._aviso()
        if not a or s not in a.get("sospechosos", []) or s.muerto or getattr(s, "rendido", False):
            return False
        if random.random() * 100 >= AJ("aturdido_rinde"):
            return False
        p.rendir_persona(s, frase=False)
        p.decir(AJ.frase("frases_aturdido_rinde", nombre=s.nombre))
        return True

    def _vigilar_aturdidos(self, a):
        for s in list(a.get("sospechosos", [])):
            if getattr(s, "t_gas", 0) > 0:
                if not getattr(s, "aturdido_visto", False):
                    s.aturdido_visto = True
                    self.al_aturdir(s)
            else:
                s.aturdido_visto = False

    # ------------------------------------------------------------------ el traslado de los detenidos
    def custodia(self):
        t = self._t() or {}
        return t.setdefault("custodia", [])

    def lleva_tu(self):
        return self.p.cfg["policia_traslado"] == "tu" and self._patrulla() is not None

    def custodiar(self, s):
        """Al esposar a alguien: si los llevas tú, se queda esposado a tu lado. Devuelve la frase que se dice, o "" si se
        lo lleva una unidad, como siempre."""
        if not self.lleva_tu():
            return ""
        p = self.p
        s.rendido, s.hostil, s.sospechoso, s.agresor, s.arma = True, False, False, False, None
        s.acecha, s.tag, s.estado, s.esposado, s.inofensivo = True, "detenido", "quieto", True, True      # lo mueve este módulo; nadie le ataca
        if s not in p.personas:
            p.personas.append(s)
        if p.objetivo is s:
            p.objetivo = None
        self.custodia().append({"p": s, "nombre": s.nombre, "resta": AJ("traslado_plazo"), "bordo": False, "aviso30": False})
        (self._t() or {})["gps_traslado"] = None
        return AJ.frase("frases_esposado_tuyo")

    def custodiar_conductor(self, nombre, x, y):
        """El conductor de un aviso de tráfico que detienes: baja del coche esposado, si los llevas tú."""
        if not self.lleva_tu():
            return ""
        s = Persona("enemigo", *self.p.mundo.punto_libre(x + 2.0, y + 2.0), nombre)
        return self.custodiar(s)

    def intro(self):
        """Intro a pie junto a tu coche patrulla con detenidos esposados al lado: los metes atrás. Devuelve True si había algo."""
        p = self.p
        if not p.de_servicio() or p.j.veh:
            return False
        x, y = p.pos()
        cerca = [e for e in self.custodia() if not e["bordo"] and e["p"].dist(x, y) < AJ("custodia_metros")]
        if not cerca:
            return False
        v = self._patrulla()
        if v is None:
            return False
        if v.dist(x, y) > AJ("custodia_metros"):
            p.decir(tr("Para meter a {nombre} en el coche, ve con él hasta tu coche patrulla: {situar}.").format(
                nombre=cerca[0]["nombre"], situar=p.situar(v.x, v.y, v.nombre)), True)
            return True
        self._subir(cerca, v)
        return True

    def _subir(self, lista, v, solo=False):
        """Mete en la patrulla a los detenidos de la lista. Con «solo», es al subirte tú con ellos al lado: si no caben, se
        dice una vez por cada uno, sin el sonido de error, que en cada fotograma tapaba el motor."""
        p = self.p
        plazas = AJ.entero("traslado_plazas")
        for e in lista:
            dentro = sum(1 for x in self.custodia() if x["bordo"])
            if dentro >= plazas:
                fuera = [x for x in lista if not x["bordo"] and not (solo and x.get("lleno"))]
                for x in fuera:
                    x["lleno"] = True
                if fuera:
                    if not solo:
                        p.app.son("error")
                    p.decir(" ".join(EQ.frase("frases_lleno_queda", nombre=x["nombre"], plazas=plazas) for x in fuera), True)
                return
            s = e["p"]
            if s in p.personas:
                p.personas.remove(s)
            e["bordo"] = True
            p.son("puerta_coche", xy=(v.x, v.y))
            p.decir(AJ.frase("frases_subir_detenido", nombre=e["nombre"], n=dentro + 1, plazas=plazas))

    def _quitar(self, e):
        p = self.p
        s = e["p"]
        if s in p.personas:
            p.personas.remove(s)
        if e in self.custodia():
            self.custodia().remove(e)

    def entregar(self, lista, l):
        """Entregas a esos detenidos en la comisaría l: cobras el extra del traslado y suma al turno."""
        p = self.p
        t = self._t()
        if not lista or t is None:
            return 0
        n = len(lista)
        for e in list(lista):
            self._quitar(e)
        pol = p.j.policia
        pol["traslados"] = int(pol.get("traslados", 0)) + n
        p.j.stats["traslados_policia"] = int(p.j.stats.get("traslados_policia", 0)) + n
        extra = int(AJ("traslado_extra") * n * (1.0 + AJ("rango_extra") / 100.0 * p.rango_policia()))
        p.son("calabozo_puerta", cat="interfaz")
        p.decir(AJ.frase("frases_entrega", lugar=l.nombre, nombres=", ".join(e["nombre"] for e in lista)))
        if extra > 0:
            t["ganado"] += extra
            p.dar_dinero(extra, tr("Traslado de detenidos"))
        return n

    def _actualizar_custodia(self, dt):
        p = self.p
        t = self._t()
        c = self.custodia()
        if not c:
            if t.get("gps_traslado"):
                t["gps_traslado"] = None
                if p.gps and p.gps.get("auto"):
                    p.quitar_gps_auto()
                if not t.get("aviso"):
                    t["texto"] = tr("Estás de servicio: a la espera de un aviso de la emisora.")
            return
        j = p.j
        x, y = p.pos()
        v = self._patrulla()
        bordo = [e for e in c if e["bordo"]]
        if bordo and v is None:                                  # la patrulla destrozada: los de atrás se pierden
            for e in bordo:
                self._quitar(e)
                p.decir(AJ.frase("frases_patrulla_perdida", nombre=e["nombre"]))
            bordo = []
        paso = accesibilidad.reloj(p, dt)
        for e in list(c):
            e["resta"] -= paso
            if e["resta"] <= 30 and not e["aviso30"]:
                e["aviso30"] = True
                p.decir(tr("Central: le quedan treinta segundos para entregar a {nombre} en comisaría.").format(nombre=e["nombre"]), canal="policia")
            if e["resta"] > 0:
                continue
            self._quitar(e)
            if e["bordo"]:
                p.son("emisora", cat="interfaz", vol=0.7)
                p.decir(AJ.frase("frases_traslado_tarde", nombre=e["nombre"]))
            else:
                self._escapa(e)
        pie = [e for e in self.custodia() if not e["bordo"]]
        for e in pie:
            s = e["p"]
            d = s.dist(x, y)
            if s.muerto or s not in p.personas or (d > AJ("abandono_metros") and not e.get("unidad")):      # quien espera a la unidad, no
                self._quitar(e)
                self._escapa(e)
            elif not j.veh and d > 1.8 and not e.get("unidad"):
                p._andar_hacia(s, x, y, min(6.0, 2.0 + d), dt)    # esposado, te sigue
        self._recogida_paso()
        if v is not None and j.veh is v:                         # te subes con él al lado: lo metes atrás
            junto = [e for e in self.custodia() if not e["bordo"] and not e.get("unidad") and e["p"].dist(v.x, v.y) < AJ("custodia_metros")]
            if junto:
                self._subir(junto, v, solo=True)
        coms = self._comisarias()
        if not coms:
            return
        bordo = [e for e in self.custodia() if e["bordo"]]
        if bordo and v is not None and abs(v.vel) < 2.0:
            l = min(coms, key=lambda q: math.hypot(q.x - v.x, q.y - v.y))
            if math.hypot(l.x - v.x, l.y - v.y) < AJ("entrega_metros"):
                self.entregar(bordo, l)
        pie = [e for e in self.custodia() if not e["bordo"]]
        if pie and not j.veh:
            l = min(coms, key=lambda q: math.hypot(q.x - x, q.y - y))
            if math.hypot(l.x - x, l.y - y) < AJ("entrega_metros"):
                self.entregar(pie, l)
        if not self.custodia():
            return
        l = min(coms, key=lambda q: math.hypot(q.x - x, q.y - y))
        if not t.get("aviso"):
            resta = int(min(e["resta"] for e in self.custodia()))
            t["texto"] = tr("Detenidos a tu cargo: {nombres}. Entrégalos en {lugar}: {situar}. Te quedan {s} segundos.").format(
                nombres=", ".join(e["nombre"] for e in self.custodia()), lugar=l.nombre, situar=p.situar(l.x, l.y, tr("está")), s=max(0, resta))
            if not t.get("gps_traslado"):
                t["gps_traslado"] = l.id
                p.gps_a_lugar(l, auto=True, callar=True)
                p.decir(AJ.frase("frases_traslado_gps", lugar=l.nombre) + " " + p.situar(l.x, l.y, tr("Está")) + ".")

    # ------------------------------------------------------------------ una unidad recoge a los esposados que esperan
    def _esperan_unidad(self):
        """Los esposados a tu cargo que no van en la patrulla y aún no tienen una unidad en camino."""
        if not self.p.de_servicio():
            return []
        return [e for e in self.custodia() if not e["bordo"] and not e.get("unidad")]

    def pedir_recogida(self):
        """Por la emisora: una unidad viene a por los esposados que no caben o que esperan lejos de tu patrulla."""
        p = self.p
        esperan = self._esperan_unidad()
        if not esperan:
            p.app.son("error")
            p.decir(EQ.frase("frases_recogida_no"), True)
            return False
        llega = EQ("recogida_llegada")
        for e in esperan:
            e["unidad"] = p.t + llega
            e["resta"] = max(e["resta"], llega + 15.0)
        p.son("emisora", cat="interfaz")
        p.decir(EQ.frase("frases_recogida_pedida", nombres=", ".join(e["nombre"] for e in esperan), segundos=EQ.entero("recogida_llegada")), True)
        return True

    def _recogida_paso(self):
        p = self.p
        llegan = [e for e in self.custodia() if not e["bordo"] and e.get("unidad") and e["unidad"] <= p.t]
        if not llegan:
            return
        t = self._t()
        s = llegan[0]["p"]
        p.son("sirena", xy=(s.x, s.y), ref=14, maxd=260, vol=0.5)
        p.son("puerta_coche", xy=(s.x, s.y))
        for e in llegan:
            self._quitar(e)
        n = len(llegan)
        pol = p.j.policia
        pol["traslados"] = int(pol.get("traslados", 0)) + n
        p.j.stats["traslados_policia"] = int(p.j.stats.get("traslados_policia", 0)) + n
        extra = int(AJ("traslado_extra") * n * (1.0 + AJ("rango_extra") / 100.0 * p.rango_policia()) * EQ("recogida_paga") / 100.0)
        p.decir(EQ.frase("frases_recogida_llega", nombres=", ".join(e["nombre"] for e in llegan)), canal="policia")
        if extra > 0 and t is not None:
            t["ganado"] += extra
            p.dar_dinero(extra, tr("Traslado de detenidos"))

    def _escapa(self, e):
        p = self.p
        pol = p.j.policia
        pol["fugas"] = int(pol.get("fugas", 0)) + 1
        p.decir(AJ.frase("frases_custodia_escapa", nombre=e["nombre"]))

    def espera_avisos(self):
        """¿Pueden entrar avisos nuevos? Con detenidos a tu cargo, no: la central espera a que los entregues."""
        return not (self._t() or {}).get("custodia")

    # ------------------------------------------------------------------ cada fotograma, de servicio
    def actualizar(self, dt):
        a = self._aviso()
        if a:
            self._mover_refuerzos(a, dt)
            self._vigilar_aturdidos(a)
        self._actualizar_custodia(dt)
        if self.p.de_servicio():
            self.p.sis.policia_equipo.actualizar(dt)            # quien patrulla contigo, la cámara y las denuncias

    # ------------------------------------------------------------------ la taquilla: uniforme y dotación
    def _uniforme(self):
        """El uniforme de agente de los datos (el de policía que vale de verdad si eres agente), si los uniformes están activos."""
        p = self.p
        if not p.cfg["policia_taquilla"] or not hasattr(p, "dis") or not disfraces.activo(p) or p.cfg["disfraz_policia"] == "no":
            return None
        return next((u for u in disfraces.UNIFORMES if u.get("policia") and (u.get("legitimo_agente") or (u.get("legitimo") or {}).get("agente"))), None)

    def uniforme_puesto(self):
        u = self._uniforme()
        return bool(u and self.p.es_agente() and self.p.dis()["puesto"] == u["id"] and u["id"] in self.p.dis()["tienes"])

    def factor_paga(self):
        return 1.0 + AJ("uniforme_paga") / 100.0 if self.uniforme_puesto() else 1.0

    def extra_alto(self):
        return AJ("uniforme_alto") if self.uniforme_puesto() else 0

    def al_ingresar(self):
        """Al ingresar: te dan el uniforme si no lo tienes. Devuelve lo que se dice."""
        u = self._uniforme()
        if u is None:
            return ""
        p = self.p
        if u["id"] not in p.dis()["tienes"]:
            p.dis_dar(u["id"])
            p.j.policia["uniforme_cuerpo"] = True
        return tr(" En la taquilla de cualquier comisaría tienes tu uniforme, y al empezar cada turno el armero te da la dotación.")

    def vaciar_taquilla(self):
        """Al dejar la policía o perder la placa: el uniforme que te dio el cuerpo se queda en la comisaría."""
        p = self.p
        if not (p.j.policia or {}).get("uniforme_cuerpo") or not hasattr(p, "dis"):
            return
        u = next((u for u in disfraces.UNIFORMES if u.get("policia")), None)
        d = p.dis()
        if u is None:
            return
        if d["puesto"] == u["id"]:
            d["puesto"], d["sospecha"] = "", 0.0
        if u["id"] in d["tienes"]:
            d["tienes"].remove(u["id"])

    def _dotacion_ids(self):
        p = self.p
        return [i for i in DOTACION if i in p.armas_d and not (p.armas_d[i].get("opcion") and p.cfg.v.get(p.armas_d[i]["opcion"], True) in (False, "no"))]

    def recoger_dotacion(self):
        p = self.p
        t = self._t()
        if t is None:
            return False
        j = p.j
        dados, recargados = [], []
        for i in self._dotacion_ids():
            a = p.armas_d[i]
            if i in j.armas:
                j.armas[i]["cargador"] = max(int(j.armas[i].get("cargador", 0)), int(a.get("cargador", 0) or 0))
                recargados.append(a["nombre"])
            else:
                j.armas[i] = {"cargador": int(a.get("cargador", 0) or 0), "reserva": 0}
                n = p.orden_armas.index(i) + 1 if i in p.orden_armas else 0
                dados.append(a["nombre"] + (tr(", arma número {n}").format(n=n) if 0 < n <= 9 else ""))
                t.setdefault("dotacion", []).append(i)
        t["dotacion_recogida"] = True
        j.policia["dotacion"] = list(t.get("dotacion", []))
        p.son("recoger_municion", cat="interfaz")
        texto = AJ.frase("frases_taquilla_dotacion", lista="; ".join(dados)) if dados else ""
        if recargados:
            texto += (" " if texto else "") + tr("El armero te recarga lo tuyo: {lista}.").format(lista=", ".join(recargados))
        p.decir(texto or tr("El armero no tiene nada que darte."), True)
        return True

    def devolver_dotacion(self, ids=None):
        p = self.p
        j = p.j
        ids = list(ids if ids is not None else (j.policia or {}).get("dotacion", []))
        prestada = {}
        if isinstance(j.policia, dict):
            j.policia.pop("dotacion", None)
            prestada = j.policia.pop("municion_prestada", None) or {}
        nombres = []
        for i in ids:
            if i in j.armas:
                del j.armas[i]
                nombres.append(p.armas_d.get(i, {}).get("nombre", i))
                if j.arma == i:
                    j.arma = "punos"
        balas = []
        for i, n in prestada.items():                            # la reserva que te prestaron para un arma tuya: lo que quede de ella
            if i in j.armas and int(n) > 0:
                quita = min(int(n), int(j.armas[i].get("reserva", 0)))
                j.armas[i]["reserva"] = int(j.armas[i].get("reserva", 0)) - quita
                if quita:
                    balas.append(tr("{n} de {arma}").format(n=quita, arma=p.armas_d.get(i, {}).get("nombre", i).lower()))
        if nombres:
            p.decir(AJ.frase("frases_dotacion_devuelta", lista=", ".join(nombres)))
        if balas:
            p.decir(EQ.frase("frases_municion_devuelta", lista=", ".join(balas)))

    def fin_turno(self, t):
        """Al acabar el turno: los detenidos que llevabas se los lleva una unidad, sin extra, y se devuelve la dotación."""
        p = self.p
        p.sis.policia_equipo.fin_turno()
        c = t.get("custodia") or []
        if c:
            for e in list(c):
                if e["p"] in p.personas:
                    p.personas.remove(e["p"])
            c.clear()
            p.decir(AJ.frase("frases_fin_custodia"))
        pol = p.j.policia or {}
        if t.get("dotacion") or pol.get("dotacion") or pol.get("municion_prestada"):
            self.devolver_dotacion(t.get("dotacion") or pol.get("dotacion") or [])
            t["dotacion"] = []

    def placa_num(self):
        pol = self.j.policia
        if not pol.get("placa"):
            pol["placa"] = random.randint(1000, 9999)
        return int(pol["placa"])

    def opciones_comisaria(self, l, Menu, Opcion, refrescar=None):
        """Lo que añade a la comisaría, siendo agente: tu taquilla y, si traes detenidos en la patrulla, entregarlos."""
        p = self.p
        app = p.app
        ops = []
        bordo = [e for e in (self.custodia() if p.de_servicio() else []) if e["bordo"]]
        v = self._patrulla()
        if bordo and v is not None and math.hypot(v.x - l.x, v.y - l.y) < AJ("entrega_metros") * 3:
            ops.append(Opcion(tr("Entregar a los detenidos que llevas en el coche patrulla: {nombres}").format(nombres=", ".join(e["nombre"] for e in bordo)),
                              lambda: (self.entregar([e for e in self.custodia() if e["bordo"]], l), refrescar and refrescar()),
                              ayuda=tr("Los bajas del coche y los dejas en el calabozo. Cada uno se paga aparte del aviso.")))
        if not p.cfg["policia_taquilla"]:
            return ops

        def taquilla():
            def lista():
                out = [Opcion(lambda: tr("Tu placa: agente número {n}, {rango}.").format(n=self.placa_num(), rango=p.rango_policia_txt()),
                              ayuda=tr("La placa la llevas siempre encima mientras seas agente. Si dejas la policía o te la quitan, la entregas, y el uniforme del cuerpo se queda en la taquilla."))]
                u = self._uniforme()
                if u is not None:
                    if u["id"] not in p.dis()["tienes"]:
                        p.dis_dar(u["id"])
                        p.j.policia["uniforme_cuerpo"] = True
                    if self.uniforme_puesto():
                        out.append(Opcion(tr("Quitarte el uniforme"), lambda: (self._quitar_uniforme(), m.refrescar(False)),
                                          ayuda=tr("Lo cuelgas en la taquilla y te pones tu ropa. Se puede trabajar sin él.")))
                    else:
                        out.append(Opcion(tr("Ponerte el uniforme"), lambda: (self._poner_uniforme(u), m.refrescar(False)),
                                          ayuda=tr("El uniforme del cuerpo, con la placa en el pecho. No es obligatorio, pero de servicio la gente obedece algo más al alto y cada aviso se paga un poco mejor. "
                                                   "También se pone y se quita desde el móvil, en Disfraces.")))
                nombres = ", ".join(p.armas_d[i]["nombre"] for i in self._dotacion_ids())
                if not nombres:
                    pass
                elif not p.de_servicio():
                    out.append(Opcion(tr("Dotación del turno: {lista}. Se recoge con el turno empezado").format(lista=nombres),
                                      ayuda=tr("Empieza el turno en la comisaría y vuelve a la taquilla: el armero te la da gratis, y al acabar el turno se devuelve.")))
                elif (p.trabajo or {}).get("dotacion_recogida"):
                    out.append(Opcion(tr("Ya has recogido la dotación de este turno: {lista}").format(lista=nombres),
                                      ayuda=tr("Se devuelve en el armero al acabar el turno, sin tocar lo que sea tuyo.")))
                else:
                    out.append(Opcion(tr("Recoger la dotación del turno en el armero: {lista}").format(lista=nombres), lambda: (self.recoger_dotacion(), m.refrescar(False)),
                                      ayuda=tr("Gratis y cargada. Lo que no tenías te lo prestan para el turno y se devuelve al acabarlo; si ya tenías uno tuyo, te lo recargan y sigue siendo tuyo. "
                                               "Con la pistola aturdidora o el espray, a un sospechoso aturdido le cuesta poco rendirse.")))
                return out
            m = Menu(app, tr("Tu taquilla"), lista)
            p.son("puertas_abrir", cat="interfaz", vol=0.6)
            app.abrir(m)
        ops.append(Opcion(tr("Tu taquilla"), taquilla,
                          ayuda=tr("Tu placa, tu uniforme y, de servicio, la dotación del turno: una pistola aturdidora y un espray de defensa que te presta el armero.")))
        return ops

    def _poner_uniforme(self, u):
        p = self.p
        d = p.dis()
        d["puesto"], d["sospecha"] = u["id"], 0.0
        p.son("go_uniforme", cat="interfaz")
        p.decir(AJ.frase("frases_taquilla_uniforme"), True)

    def _quitar_uniforme(self):
        p = self.p
        d = p.dis()
        d["puesto"], d["sospecha"], d["zona"] = "", 0.0, ""
        p.son("go_uniforme", cat="interfaz", tono=0.85)
        p.decir(AJ.frase("frases_taquilla_quitar"), True)
