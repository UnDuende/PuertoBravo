"""La asociación de bandas: una mesa donde las bandas de la comarca se sientan a hablar en vez de a tiros (propuesta del
foro). De serie se llama La Mesa del Rompeolas y se reúne en la trastienda de la Taberna La Sirena, en el puerto de
Puerto Bravo; el nombre y el sitio están en los datos, y un mod puede ponerle otro.

- Inscribir a tu banda: hace falta tener banda y algún barrio. Se paga la inscripción y la cuota, mensual o anual (la
  anual sale más barata por día). La cuota se cobra sola al vencer, de la caja de la banda y, si no llega, de tu bolsillo
  y del banco; si no hay con qué, te la reclaman y, pasados unos días, te echan: las demás bandas te respetan menos y no
  te dejan volver en un tiempo. Inscribirte sube tu fama y el respeto de las demás bandas.
- Los congresos: cada pocos días, por la noche, en su sitio. Si vas, puedes proponer un acuerdo y se vota: una tregua
  con una banda (no te asalta), un pacto de no agresión (ninguna se alía contra ti ni asalta tus sedes, y la reconquista
  se calma) o un reparto de zonas (tus barrios pagan más por la protección). Sale adelante según el respeto que te
  tienen, cuántos barrios dominas (cuantos más, más miedo y menos ceden), el fondo y el estilo de tu banda. Si faltas a
  varios seguidos, acuerdan sin ti subirte la cuota.
- Los acuerdos obligan: con un pacto de no agresión o un reparto en vigor, ir a quitarle un barrio a otra banda lo rompe
  (y una tregua, ir a por esa banda). Romperlo cuesta una multa, el respeto de todas y fama; con una banda con código,
  además, el código se rompe.
- El fondo común para la policía: pones dinero y, mientras dura, la primera patrulla tarda más en salir, la policía
  registra menos tus sedes y tus propuestas salen mejor. Pero cada día puede salir a la luz: te buscan, te multan y
  pierdes prestigio.
- Los estilos de juego (estilos.py) lo cambian con sus efectos: asociacion_cuota (lo que pagas), asociacion_acuerdos (los
  puntos de tus propuestas) y asociacion_escandalo (lo fácil que sale a la luz el fondo).

Opciones «asociacion_bandas» y «asociacion_fondo» (Opciones, Tu banda, tu armero y tu taller). Los números y las frases,
en evolucion.json (sección asociacion_bandas) y en el editor. Subsistema p.sis.asociacion; lo que guarda, en j.asociacion
(estado_asociacion.py). Se engancha con una línea donde el juego decide: oficios_jugados.con_lugar (su sitio), el menú
Tu banda, guerra.empezar_guerra (romper un acuerdo), proteccion_barrios (el reparto), sedes_banda (los asaltos y los
registros) y coaliciones (la no agresión). Solo sin conexión.
"""
import random

from . import gente as G
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("asociacion_bandas", {
    "inscripcion": 4000, "cuota_mensual": 1200, "cuota_anual": 12000, "dias_mes": 30, "dias_anio": 360, "gracia_dias": 5,
    "minimo_barrios": 1, "fama_inscripcion": 3, "respeto_inscripcion": 8, "veto_dias": 30,
    "congreso_cada": 7, "congreso_hora": 21, "congreso_horas": 3, "congreso_dura": 2,
    "faltas_subida": 2, "subida_pct": 25, "cuota_max_pct": 200,
    "acuerdo_base": 45, "acuerdo_respeto": 0.4, "acuerdo_por_barrio": 1.5, "acuerdo_fondo": 10, "acuerdo_min": 5, "acuerdo_max": 95,
    "tregua_dias": 10, "no_agresion_dias": 14, "no_agresion_dificil": 15, "reparto_dias": 21, "reparto_dificil": 5, "reparto_proteccion_pct": 20,
    "romper_respeto": 20, "romper_multa": 4000, "romper_fama": 4,
    "fondo_dias_mil": 10, "fondo_retraso": 10, "fondo_registro_pct": 50, "escandalo_pct": 2, "escandalo_busqueda": 2, "escandalo_multa": 3000,
    "escandalo_prestigio": 6,
}, {
    "nombre": [tr("La Mesa del Rompeolas")],
    "lugares": ["taberna_puerto"],
    "aportes_fondo": ["1000", "3000", "8000"],
    "frases_entrada": [tr("Por una puerta del fondo de {lugar} se baja a la trastienda: una mesa larga, humo, una silla para cada banda y un libro de "
                          "actas. Aquí se reúne {asociacion}.")],
    "frases_inscripcion": [tr("Firmas en el libro de {asociacion} y pagas {euros}. Desde hoy, {banda} se sienta a la mesa con las demás. "
                              "La cuota está pagada hasta el {dia}.")],
    "frases_cuota": [tr("{asociacion} cobra la cuota: {euros}. Pagada hasta el {dia}.")],
    "frases_impago": [tr("{asociacion} te reclama la cuota, {euros}, y no hay con qué pagarla. Si no la pagas antes del {dia}, te echan.")],
    "frases_expulsion": [tr("{asociacion} te ha echado por no pagar. Las demás bandas te respetan menos, y no te dejarán volver hasta el {dia}.")],
    "frases_baja": [tr("Te das de baja de {asociacion}. Te despiden sin una palabra; los acuerdos que tenías se acaban.")],
    "frases_congreso_hoy": [tr("Hoy a las {hora} hay congreso de {asociacion} en {lugar}.")],
    "frases_congreso": [tr("Empieza el congreso. Los jefes de cada banda se sientan alrededor de la mesa y alguien cierra la puerta con llave. "
                           "Se lee el acta del último y se abre el turno de propuestas."),
                        tr("Golpe de mazo: empieza el congreso. Nadie lleva armas a la vista, pero todo el mundo sabe quién las lleva. Turno de propuestas.")],
    "frases_acuerdo_si": [tr("Votan a mano alzada y sale adelante: {acuerdo}, hasta el {dia}.")],
    "frases_acuerdo_no": [tr("Se miran entre ellos y lo rechazan: {acuerdo} no sale. Otra vez será.")],
    "frases_escuchar": [tr("Escuchas sin proponer nada. Se habla de precios, de un chivato y de quién debe qué a quién. Te ven en tu silla, y eso cuenta.")],
    "frases_sin_ti": [tr("{asociacion} se ha reunido sin ti otra vez y ha acordado subirte la cuota: no ir también se paga.")],
    "frases_rompes": [tr("Has roto el acuerdo de {asociacion}: {acuerdo}. Te multan con {euros}, y las demás bandas te miran de otra manera.")],
    "frases_fondo": [tr("Dejas {euros} en el fondo común de {asociacion}. Hasta el {dia}, la policía mira un poco para otro lado.")],
    "frases_fondo_ayuda": [tr("Alguien pagado por el fondo de la asociación retrasa la primera patrulla. Tienes unos segundos de más.")],
    "frases_escandalo": [tr("Sale a la luz el fondo de sobornos de {asociacion}: la policía va a por las bandas que pagaban. Te buscan, te multan con "
                            "{euros} y tu nombre sale en los periódicos.")],
}, cero=("inscripcion", "gracia_dias", "fama_inscripcion", "respeto_inscripcion", "veto_dias", "congreso_dura", "subida_pct", "acuerdo_respeto",
         "acuerdo_por_barrio", "acuerdo_fondo", "no_agresion_dificil", "reparto_dificil", "reparto_proteccion_pct", "romper_respeto", "romper_multa",
         "romper_fama", "fondo_retraso", "escandalo_pct", "escandalo_busqueda", "escandalo_multa", "escandalo_prestigio"),
    negativos=("acuerdo_base",))
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego
TIPOS = ("tregua", "no_agresion", "reparto")


def nombre():
    return (AJ.lista("nombre") or [tr("la asociación de bandas")])[0]


def _cantidades():
    out = []
    for x in AJ.lista("aportes_fondo"):
        try:
            out.append(max(1, int(float(x))))
        except (TypeError, ValueError):
            continue
    return out


@registrar
class Asociacion(Subsistema):
    nombre = "asociacion"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("sube_busqueda", self._al_subir_busqueda)
        eventos.escuchar("pierde_busqueda", self._al_perder_busqueda)
        self._ayudado = False                                    # en esta persecución ya ha ayudado el fondo

    # ------------------------------------------------------------------ lo que preguntan los demás
    @property
    def st(self):
        return self.j.asociacion

    def activo(self):
        p = self.p
        try:
            si = bool(p.cfg["asociacion_bandas"])
        except (KeyError, TypeError, AttributeError):
            si = False
        return si and not getattr(p, "en_servidor", False)

    def miembro(self):
        return self.activo() and bool(self.st.miembro)

    def _vigente(self, tipo, banda=None):
        dia = self.p.dia
        return next((a for a in self.st.acuerdos if a.get("tipo") == tipo and int(a.get("hasta", -1)) >= dia
                     and (banda is None or a.get("banda") == banda)), None)

    def no_agresion(self):
        """¿Hay un pacto de no agresión en vigor? Entonces no hay coaliciones contra ti ni asaltos a tus sedes (coaliciones.py)."""
        return self.miembro() and self._vigente("no_agresion") is not None

    def protegido_de(self, banda):
        """¿Esa banda no puede asaltarte ahora por un acuerdo? (sedes_banda: el asalto a una sede)."""
        return self.miembro() and (self._vigente("no_agresion") is not None or self._vigente("tregua", banda) is not None)

    def factor_proteccion(self):
        """proteccion_barrios.prot_factor: con un reparto de zonas, tus barrios pagan más."""
        return 1.0 + AJ("reparto_proteccion_pct") / 100.0 if self.miembro() and self._vigente("reparto") is not None else 1.0

    def fondo_activo(self):
        p = self.p
        try:
            si = bool(p.cfg["asociacion_fondo"])
        except (KeyError, TypeError, AttributeError):
            si = False
        return si and self.miembro() and int(self.st.fondo) >= p.dia

    def factor_registro(self):
        """sedes_banda._registro_policia: con el fondo al día, la policía registra menos tus sedes."""
        return AJ("fondo_registro_pct") / 100.0 if self.fondo_activo() else 1.0

    def congreso_hoy(self, dia=None):
        dia = self.p.dia if dia is None else dia
        return dia % max(1, AJ.entero("congreso_cada")) == 0

    def congreso_abierto(self):
        hora = (self.p.reloj // 60) % 24
        return self.congreso_hoy() and AJ("congreso_hora") <= hora < AJ("congreso_hora") + AJ("congreso_horas")

    def es_su_sitio(self, l):
        return l is not None and getattr(l, "id", None) in AJ.lista("lugares")

    def sitio(self):
        """El primer sitio donde se reúne que exista en el mundo, o None."""
        return next((l for l in (self.p.lug(i) for i in AJ.lista("lugares")) if l is not None), None)

    # ------------------------------------------------------------------ el dinero
    def cuota(self, modalidad=None):
        m = modalidad or self.st.modalidad
        base = AJ("cuota_anual") if m == "anual" else AJ("cuota_mensual")
        return int(round(base * float(self.st.cuota_pct) / 100.0 * self.p.sis.estilos.factor("asociacion_cuota")))

    def dias_de(self, modalidad=None):
        return AJ.entero("dias_anio") if (modalidad or self.st.modalidad) == "anual" else AJ.entero("dias_mes")

    def _cobrar(self, n):
        """De la caja de la banda, y lo que falte, del bolsillo y del banco. True si se ha podido."""
        p, j = self.p, self.j
        n = int(n)
        bp = p.bp() if hasattr(p, "bp") else {}
        caja = int(bp.get("caja", 0) or 0)
        if caja + j.dinero + j.banco < n:
            return False
        de_caja = min(caja, n)
        if de_caja:
            bp["caja"] = caja - de_caja
        resto = n - de_caja
        de_mano = min(j.dinero, resto)
        j.dinero -= de_mano
        j.banco -= resto - de_mano
        return True

    # ------------------------------------------------------------------ inscribirse y darse de baja
    def motivo_inscribir(self):
        p, j, st = self.p, self.j, self.st
        if not self.activo():
            return tr("La asociación de bandas está apagada en Opciones.")
        if st.miembro:
            return tr("Tu banda ya está inscrita.")
        if not j.banda_nombre:
            return tr("Hace falta tener banda propia.")
        if len(j.territorios) < AJ.entero("minimo_barrios"):
            return tr("Solo admiten bandas con barrios: hacen falta {n}.").format(n=AJ.entero("minimo_barrios"))
        if int(st.vetado) >= p.dia:
            return tr("Te echaron: no te dejan volver hasta el {dia}.").format(dia=p.fecha_txt(int(st.vetado)))
        return ""

    def inscribir(self, modalidad):
        p, j, st = self.p, self.j, self.st
        motivo = self.motivo_inscribir()
        if motivo:
            p.app.son("error")
            return motivo
        st.modalidad = modalidad if modalidad in ("mensual", "anual") else "mensual"
        total = AJ.entero("inscripcion") + self.cuota()
        if not self._cobrar(total):
            p.app.son("error")
            return tr("La inscripción y la primera cuota son {euros}, entre la caja de la banda, el bolsillo y el banco, y no llega.").format(euros=euros(total))
        st.miembro, st.desde, st.pagado, st.avisado, st.faltas, st.acuerdos = True, p.dia, p.dia + self.dias_de() - 1, -1, 0, []
        if AJ("fama_inscripcion"):
            p.cambiar_reputacion(AJ("fama_inscripcion"))
        for b in self._bandas():
            p.cambiar_rep_banda(b, AJ("respeto_inscripcion"), hablar=False)
        j.stats["asociacion_inscripciones"] = j.stats.get("asociacion_inscripciones", 0) + 1
        p.son("mazo_juez", cat="interfaz")
        return AJ.frase("frases_inscripcion", rng=_AZAR, asociacion=nombre(), euros=euros(total), banda=j.banda_nombre, dia=p.fecha_txt(int(st.pagado)))

    def baja(self):
        st = self.st
        st.miembro, st.acuerdos, st.fondo = False, [], -1
        self.p.son("sede_puerta", cat="interfaz")
        return AJ.frase("frases_baja", rng=_AZAR, asociacion=nombre())

    def _expulsar(self):
        p, st = self.p, self.st
        st.miembro, st.acuerdos, st.fondo = False, [], -1
        st.vetado = p.dia + AJ.entero("veto_dias")
        for b in self._bandas():
            p.cambiar_rep_banda(b, -AJ("romper_respeto"), hablar=False)
        self._avisar(AJ.frase("frases_expulsion", rng=_AZAR, asociacion=nombre(), dia=p.fecha_txt(int(st.vetado))), "go_descubierto")

    def pagar_cuota(self):
        """Pagar por adelantado otro periodo. Devuelve la frase."""
        p, st = self.p, self.st
        n = self.cuota()
        if not self._cobrar(n):
            p.app.son("error")
            return tr("La cuota son {euros}, y entre la caja, el bolsillo y el banco no llega.").format(euros=euros(n))
        st.pagado = max(int(st.pagado), p.dia - 1) + self.dias_de()
        p.son("banda_caja", cat="interfaz")
        return AJ.frase("frases_cuota", rng=_AZAR, asociacion=nombre(), euros=euros(n), dia=p.fecha_txt(int(st.pagado)))

    # ------------------------------------------------------------------ los acuerdos
    def _bandas(self):
        return [b for b in G.nombres_bandas(mapa=None) if b and b != self.j.banda_nombre]

    def nombre_acuerdo(self, tipo, banda=""):
        if tipo == "tregua":
            return tr("una tregua con {banda}").format(banda=banda)
        if tipo == "no_agresion":
            return tr("un pacto de no agresión entre todas las bandas")
        return tr("un reparto de zonas: cada banda en lo suyo, y tus barrios pagan más por la protección")

    def posibilidades(self, tipo, banda=""):
        """De 0 a 100: lo probable que es que salga adelante tu propuesta."""
        p, j = self.p, self.j
        if tipo == "tregua":
            respeto = p.rep_banda(banda)
        else:
            bandas = self._bandas()
            respeto = sum(p.rep_banda(b) for b in bandas) / len(bandas) if bandas else 0.0
        pts = AJ("acuerdo_base") + respeto * AJ("acuerdo_respeto") - len(j.territorios) * AJ("acuerdo_por_barrio")
        pts += AJ("acuerdo_fondo") if self.fondo_activo() else 0
        pts -= AJ("no_agresion_dificil") if tipo == "no_agresion" else AJ("reparto_dificil") if tipo == "reparto" else 0
        pts += p.sis.estilos.suma("asociacion_acuerdos")
        return max(AJ("acuerdo_min"), min(AJ("acuerdo_max"), pts))

    def proponer(self, tipo, banda="", azar=_AZAR):
        """Se vota tu propuesta en el congreso. Devuelve la frase."""
        p, st = self.p, self.st
        texto = self.nombre_acuerdo(tipo, banda)
        st.congreso, st.faltas = p.dia, 0
        p.son("urna", cat="interfaz")
        if azar.random() * 100 >= self.posibilidades(tipo, banda):
            self.j.stats["asociacion_rechazos"] = self.j.stats.get("asociacion_rechazos", 0) + 1
            return AJ.frase("frases_acuerdo_no", rng=azar, acuerdo=texto)
        dias = {"tregua": "tregua_dias", "no_agresion": "no_agresion_dias", "reparto": "reparto_dias"}[tipo]
        hasta = p.dia + AJ.entero(dias)
        st.acuerdos = [a for a in st.acuerdos if not (a.get("tipo") == tipo and a.get("banda", "") == banda)]
        st.acuerdos.append({"tipo": tipo, "banda": banda, "hasta": hasta})
        if hasattr(p, "rec_activa") and p.rec_activa():                # la reconquista lo respeta: esas bandas no preparan asaltos
            for b in ([banda] if tipo == "tregua" else self._bandas() if tipo == "no_agresion" else []):
                rb = p.rec_banda(b)
                rb["tregua"] = max(int(rb.get("tregua", 0) or 0), hasta)
        self.j.stats["asociacion_acuerdos"] = self.j.stats.get("asociacion_acuerdos", 0) + 1
        p.son("fama", cat="interfaz", vol=0.7)
        return AJ.frase("frases_acuerdo_si", rng=azar, acuerdo=texto, dia=p.fecha_txt(hasta))

    def al_conquistar(self, banda):
        """guerra.empezar_guerra: vas a quitarle un barrio a `banda`. Con un acuerdo que lo prohíbe, se rompe. Devuelve la frase o vacío."""
        if not self.miembro():
            return ""
        roto = self._vigente("no_agresion") or self._vigente("reparto") or self._vigente("tregua", banda)
        if roto is None:
            return ""
        p, st = self.p, self.st
        st.acuerdos = [a for a in st.acuerdos if a is not roto]
        multa = AJ.entero("romper_multa")
        if multa and not self._cobrar(multa):
            self.j.dinero = 0
        for b in self._bandas():
            p.cambiar_rep_banda(b, -AJ("romper_respeto"), hablar=False)
        if AJ("romper_fama"):
            p.cambiar_reputacion(-AJ("romper_fama"))
        texto = AJ.frase("frases_rompes", rng=_AZAR, asociacion=nombre(), acuerdo=self.nombre_acuerdo(roto.get("tipo"), roto.get("banda", "")), euros=euros(multa))
        p.son("go_descubierto", cat="interfaz", vol=0.8)
        p.decir(texto)
        p.sis.estilos.romper_codigo(tr("romper un acuerdo de la asociación de bandas"))      # una banda con código cumple su palabra
        return texto

    # ------------------------------------------------------------------ el fondo para la policía
    def aportar(self, n):
        p, st = self.p, self.st
        if not self._cobrar(n):
            p.app.son("error")
            return tr("Entre la caja, el bolsillo y el banco no llegas a {euros}.").format(euros=euros(n))
        dias = max(1, int(round(n / 1000.0 * AJ("fondo_dias_mil"))))
        st.fondo = max(int(st.fondo), p.dia - 1) + dias
        st.fondo_total = int(st.fondo_total) + int(n)
        p.son("susurro", cat="interfaz", vol=0.7)
        return AJ.frase("frases_fondo", rng=_AZAR, asociacion=nombre(), euros=euros(n), dia=p.fecha_txt(int(st.fondo)))

    def _al_subir_busqueda(self, estrellas=0):
        p = self.p
        if self._ayudado or not self.fondo_activo() or not AJ("fondo_retraso"):
            return
        self._ayudado = True
        p.t_policia = float(getattr(p, "t_policia", 0.0) or 0.0) + AJ("fondo_retraso")
        p.son("susurro", cat="interfaz", vol=0.5)
        p.decir(AJ.frase("frases_fondo_ayuda", rng=_AZAR))

    def _al_perder_busqueda(self):
        self._ayudado = False

    def _escandalo(self):
        p, st = self.p, self.st
        st.fondo = -1
        multa = AJ.entero("escandalo_multa")
        if multa and not self._cobrar(multa):
            self.j.dinero = 0
        if AJ.entero("escandalo_busqueda"):
            p.poner_busqueda(AJ.entero("escandalo_busqueda"))
        if AJ("escandalo_prestigio") and hasattr(p, "cambiar_ciudadania"):
            p.cambiar_ciudadania(-AJ("escandalo_prestigio"))
        self.j.stats["asociacion_escandalos"] = self.j.stats.get("asociacion_escandalos", 0) + 1
        self._avisar(AJ.frase("frases_escandalo", rng=_AZAR, asociacion=nombre(), euros=euros(multa)), "redada")

    # ------------------------------------------------------------------ cada día
    def _avisar(self, texto, son="notificacion"):
        p = self.p
        movil = getattr(getattr(p, "sis", None), "movil", None)
        if movil is not None:
            movil.notificar(texto)
        if son:
            p.son(son, cat="interfaz", vol=0.7)
        p.decir(texto)

    def _al_dia(self, dia=None, azar=_AZAR):
        p, st = self.p, self.st
        if not self.miembro():
            return
        dia = p.dia if dia is None else dia
        st.acuerdos = [a for a in st.acuerdos if int(a.get("hasta", -1)) >= dia]
        if dia > int(st.pagado):                                 # vence la cuota: se cobra sola si hay con qué
            n = self.cuota()
            if self._cobrar(n):
                st.pagado = int(st.pagado) + self.dias_de()
                p.son("banda_caja", cat="interfaz", vol=0.6)
                p.decir(AJ.frase("frases_cuota", rng=azar, asociacion=nombre(), euros=euros(n), dia=p.fecha_txt(int(st.pagado))))
            elif dia > int(st.pagado) + AJ.entero("gracia_dias"):
                return self._expulsar()
            elif int(st.avisado) != int(st.pagado):
                st.avisado = int(st.pagado)
                self._avisar(AJ.frase("frases_impago", rng=azar, asociacion=nombre(), euros=euros(n), dia=p.fecha_txt(int(st.pagado) + AJ.entero("gracia_dias"))),
                             "movil_vibra")
        ayer = dia - 1
        if self.congreso_hoy(ayer) and int(st.desde) < ayer and int(st.congreso) != ayer:      # no fuiste al de ayer
            st.faltas = int(st.faltas) + 1
            if st.faltas >= max(1, AJ.entero("faltas_subida")) and AJ("subida_pct"):
                st.faltas = 0
                st.cuota_pct = min(AJ("cuota_max_pct"), float(st.cuota_pct) + AJ("subida_pct"))
                self._avisar(AJ.frase("frases_sin_ti", rng=azar, asociacion=nombre()))
        if self.congreso_hoy(dia):
            l = self.sitio()
            self._avisar(AJ.frase("frases_congreso_hoy", rng=azar, asociacion=nombre(), hora=AJ.entero("congreso_hora"),
                                  lugar=l.nombre if l is not None else nombre()), "")
        if self.fondo_activo() and azar.random() * 100 < AJ("escandalo_pct") * p.sis.estilos.factor("asociacion_escandalo"):
            self._escandalo()

    # ------------------------------------------------------------------ los menús
    def estado_txt(self):
        p, st = self.p, self.st
        if not st.miembro:
            return tr("{asociacion}: tu banda no está inscrita.").format(asociacion=nombre())
        partes = [tr("{asociacion}: inscrita, con cuota {modalidad} de {euros}, pagada hasta el {dia}.").format(
            asociacion=nombre(), modalidad=tr("anual") if st.modalidad == "anual" else tr("mensual"), euros=euros(self.cuota()), dia=p.fecha_txt(int(st.pagado)))]
        vigentes = [a for a in st.acuerdos if int(a.get("hasta", -1)) >= p.dia]
        if vigentes:
            partes.append(tr("Acuerdos en vigor: {lista}.").format(lista="; ".join(
                tr("{acuerdo}, hasta el {dia}").format(acuerdo=self.nombre_acuerdo(a["tipo"], a.get("banda", "")), dia=p.fecha_txt(int(a["hasta"]))) for a in vigentes)))
        else:
            partes.append(tr("Ningún acuerdo en vigor."))
        if self.fondo_activo():
            partes.append(tr("Tu parte del fondo para la policía cubre hasta el {dia}.").format(dia=p.fecha_txt(int(st.fondo))))
        l = self.sitio()
        partes.append(tr("Próximo congreso: el {dia} a las {hora}, en {lugar}.").format(
            dia=p.fecha_txt(self._proximo()), hora=AJ.entero("congreso_hora"), lugar=l.nombre if l is not None else nombre()))
        return " ".join(partes)

    def _proximo(self):
        d = self.p.dia
        hora = (self.p.reloj // 60) % 24
        if self.congreso_hoy(d) and hora < AJ("congreso_hora") + AJ("congreso_horas"):
            return d
        cada = max(1, AJ.entero("congreso_cada"))
        return d + (cada - d % cada)

    def menu(self, l=None):
        """El menú de la asociación: en su sitio (l), con la inscripción y el congreso; desde el móvil, lo demás."""
        p = self.p
        app = p.app

        def hablar(t):
            app.decir(t, True)
            m.refrescar(False)

        def inscribir(mod):
            return lambda: hablar(self.inscribir(mod))

        def ops():
            st = self.st
            out = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está tu banda en la asociación: la cuota, los acuerdos, el fondo y el próximo congreso."))]
            if not st.miembro:
                motivo = self.motivo_inscribir()
                for mod, nom in (("mensual", tr("mensual")), ("anual", tr("anual"))):
                    precio = AJ.entero("inscripcion") + self.cuota(mod)
                    if l is None:
                        continue
                    out.append(Opcion(tr("Inscribir a tu banda, con cuota {modalidad}: {euros} ahora").format(modalidad=nom, euros=euros(precio)) + (". " + motivo if motivo else ""),
                                      inscribir(mod) if not motivo else (lambda motivo=motivo: hablar(motivo)), callado=True,
                                      ayuda=tr("La inscripción y la primera cuota. Después la cuota se cobra sola al vencer, de la caja de la banda o de tu bolsillo. "
                                               "La anual sale más barata por día. Inscribirte sube tu fama y el respeto de las demás bandas.")))
                if l is None:
                    out.append(Opcion(tr("Para inscribirte, ve a su sitio"), lambda: self._gps(), ayuda=tr("Te pone el GPS hacia donde se reúne la asociación.")))
            else:
                out.append(Opcion(tr("Pagar ya la próxima cuota: {euros}").format(euros=euros(self.cuota())), lambda: hablar(self.pagar_cuota()), callado=True,
                                  ayuda=tr("Adelantas el pago de otro periodo. Si no, se cobra solo al vencer, si hay con qué.")))
                if self.congreso_abierto() and l is not None and int(st.congreso) != p.dia:
                    out.append(Opcion(tr("Entrar al congreso"), lambda: self.menu_congreso(m), callado=True,
                                      ayuda=tr("Propones un acuerdo y se vota, o solo escuchas. Ir cuenta: si faltas a varios seguidos, te suben la cuota.")))
                elif l is None or not self.congreso_abierto():
                    out.append(Opcion(tr("El congreso: el {dia} a las {hora}").format(dia=p.fecha_txt(self._proximo()), hora=AJ.entero("congreso_hora")),
                                      lambda: self._gps(), ayuda=tr("Los congresos son en su sitio, por la noche, cada pocos días. Intro pone el GPS hacia allí.")))
                try:
                    fondo = bool(p.cfg["asociacion_fondo"])
                except (KeyError, TypeError):
                    fondo = False
                if fondo:
                    for n in _cantidades():
                        out.append(Opcion(tr("Poner {euros} en el fondo para la policía").format(euros=euros(n)), lambda n=n: hablar(self.aportar(n)), callado=True,
                                          ayuda=tr("Mientras dura lo que pones, la primera patrulla tarda más en salir, la policía registra menos tus sedes y tus "
                                                   "propuestas salen mejor. Pero cada día puede salir a la luz: te buscan, te multan y pierdes prestigio.")))
                out.append(Opcion(tr("Darte de baja"), lambda: hablar(self.baja()), callado=True,
                                  ayuda=tr("Dejas la asociación: se acaban tus acuerdos y lo que hayas puesto en el fondo. No se devuelve la cuota.")))
            out.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            return out
        intro = AJ.frase("frases_entrada", rng=_AZAR, lugar=l.nombre, asociacion=nombre()) if l is not None else None
        if l is not None:
            p.son("sede_puerta", cat="interfaz", vol=0.6)
        m = Menu(app, nombre(), ops, intro=intro)
        app.abrir(m)
        return m

    def _gps(self):
        l = self.sitio()
        if l is None:
            self.p.app.decir(tr("No se reúne en ningún sitio de este mundo."), True)
            return
        if l.mapa != self.p.mundo.id:
            self.p.app.decir(tr("Se reúne en {lugar}, en {ciudad}.").format(lugar=l.nombre, ciudad=self.p.mapas[l.mapa].nombre), True)
            return
        self.p.fijar_gps(l.x, l.y, l.nombre, radio=3)

    def menu_congreso(self, arriba):
        p = self.p
        app = p.app
        p.son("mazo_juez", cat="interfaz")

        def hecho(t):
            app.cerrar(c)
            if AJ("congreso_dura"):
                p.pasar_horas(AJ("congreso_dura"))
            app.decir(t, True)
            arriba.refrescar(False)

        def proponer(tipo, banda=""):
            return lambda: hecho(self.proponer(tipo, banda))

        def escuchar():
            st = self.st
            st.congreso, st.faltas = p.dia, 0
            hecho(AJ.frase("frases_escuchar", rng=_AZAR))
        ops = []
        for tipo in ("no_agresion", "reparto"):
            ops.append(Opcion(tr("Proponer {acuerdo}. Posibilidades: {pct} por ciento").format(acuerdo=self.nombre_acuerdo(tipo), pct=int(self.posibilidades(tipo))),
                              proponer(tipo), callado=True,
                              ayuda=(tr("Durante unos días ninguna banda se alía contra ti ni asalta tus sedes, y la reconquista se calma. A cambio, tú no puedes "
                                        "quitarle un barrio a nadie: si lo haces, rompes el acuerdo.") if tipo == "no_agresion" else
                                     tr("Durante unos días cada banda se queda en lo suyo y tus barrios pagan más por la protección. A cambio, tú no puedes "
                                        "quitarle un barrio a nadie: si lo haces, rompes el acuerdo."))))
        for b in self._bandas():
            if self._vigente("tregua", b) is None:
                ops.append(Opcion(tr("Proponer una tregua con {banda}. Posibilidades: {pct} por ciento").format(banda=b, pct=int(self.posibilidades("tregua", b))),
                                  proponer("tregua", b), callado=True,
                                  ayuda=tr("Durante unos días esa banda no te asalta. Sale mejor cuanto más te respeta. Ir a por un barrio suyo la rompe.")))
        ops.append(Opcion(tr("No proponer nada: solo escuchar"), escuchar, callado=True, ayuda=tr("Vas, te sientas y escuchas. Cuenta como que has ido.")))
        c = Menu(app, tr("El congreso de {asociacion}").format(asociacion=nombre()), ops, intro=AJ.frase("frases_congreso", rng=_AZAR))
        app.abrir(c)

    def opciones_lugar(self, l):
        """oficios_jugados.con_lugar: en su sitio, la puerta de la trastienda."""
        if not self.activo() or not self.es_su_sitio(l):
            return []
        return [Opcion(tr("La trastienda: {asociacion}").format(asociacion=nombre()), lambda: self.menu(l),
                       ayuda=tr("Aquí se reúne la asociación de bandas: inscribir a tu banda, pagar la cuota, los congresos donde se votan treguas y repartos, "
                                "y el fondo común para la policía."))]

    def opciones_banda(self, Opcion_):
        """El menú Tu banda (menus_banda.opciones_banda)."""
        if not self.activo():
            return []
        return [Opcion_(lambda: tr("La asociación de bandas: {estado}").format(estado=tr("inscrita") if self.st.miembro else tr("sin inscribir")), lambda: self.menu(None),
                        ayuda=tr("{asociacion}: la cuota, los acuerdos en vigor, el fondo para la policía y cuándo es el próximo congreso. Inscribirse y "
                                 "los congresos son en su sitio.").format(asociacion=nombre()))]


def opciones(lista_p, si_no, D):
    """Las opciones, en Tu banda, tu armero y tu taller (menus_opciones.py)."""
    return [
        si_no("asociacion_bandas", tr("La asociación de bandas"),
              tr("Con sí, que es lo de serie, en la trastienda de la Taberna La Sirena, en el puerto de Puerto Bravo, se reúne La Mesa del Rompeolas: "
                 "inscribes a tu banda pagando una cuota mensual o anual y, en sus congresos, cada pocos días por la noche, propones treguas, pactos de no "
                 "agresión o repartos de zonas, que se votan según el respeto que te tienen, cuántos barrios dominas y el estilo de tu banda. Los acuerdos "
                 "obligan: romperlos cuesta multa, respeto y fama. Si no pagas te echan, y si faltas a los congresos te suben la cuota. El nombre, el sitio "
                 "y las cifras, en los datos. Con no, no existe. Solo sin conexión.")),
        si_no("asociacion_fondo", tr("El fondo de la asociación para la policía"),
              tr("Con sí, que es lo de serie, la asociación tiene un fondo común para sobornar a la policía: mientras está al día lo que pones, la primera "
                 "patrulla tarda más en salir, la policía registra menos tus sedes y tus propuestas salen mejor; pero cada día puede salir a la luz, y "
                 "entonces te buscan, te multan y pierdes prestigio. Con no, no hay fondo."),
              depende=D("asociacion_bandas")),
    ]
