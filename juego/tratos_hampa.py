"""Tratos sucios con quien manda de verdad: tu infiltrado en la comisaría, el abogado de la banda, el dueño del casino y
los golpes contra la policía (propuesta del foro).

- Tu infiltrado en la comisaría: compras a alguien de dentro y le pagas cada día. Cuando empieza una persecución, avisa
  y la primera patrulla sale tarde; antes de una redada contra tus negocios o tu banda, avisa y la policía no encuentra
  nada; te dice si hay un infiltrado en tu banda y te pasa el plano del almacén de pruebas. Cada favor se nota: la
  sospecha sube, lo cambian de turno unos días (no puede ayudarte) y, si sigues, asuntos internos lo investiga. Entonces
  decides: retirarlo a tiempo, pagando para que desaparezca, o arriesgarte a que lo descubran y te delate para salvarse.
- El abogado de la banda: lo contratas desde el móvil y, si te detienen, se presenta en comisaría: sales antes y con
  menos multa; con el juicio y la cárcel, lo llamas ante el juez de guardia y te saca sin fianza y te defiende mejor que
  ningún bufete. Cada vez cobra más, y si no le pagas la minuta a tiempo, la próxima vez no te coge el teléfono.
- El dueño del casino (o la dueña): en su despacho lava tu dinero negro a lo grande, sin tope y con poca comisión, o te
  presta para un golpe. Cada trato es un favor que te cobra días después con algo que no quieres hacer: un trabajo sucio
  o entregarle a alguien de tu banda. Si te niegas, se venga; y aunque cumplas, puede venderte a la policía.
- Golpes contra la policía: asaltar el almacén de pruebas (de noche y sin ruido, o por la fuerza con tu banda) para que
  desaparezcan las pruebas y lo que la policía tiene apuntado de ti, o emboscar el furgón que lleva al juzgado las
  pruebas de tu causa. Si sale mal, te buscan y se suma un cargo.

Los números y las frases están en los datos (evolucion.json, sección tratos_hampa) y en el editor. Cada parte tiene su
opción (Opciones, La calle: gente, policía y bandas), tres de ellas con grados. Solo sin conexión. Subsistema
p.sis.tratos_hampa; lo que guarda, en j.tratos_hampa (estado_evolucion.py). Se engancha con una línea donde el juego
decide: combate.detener (el abogado en comisaría), justicia (el abogado ante el juez), imperio y bajos_fondos (las
redadas), oficios_jugados.con_lugar (el despacho del casino) y el móvil.
"""
import random

from . import contenido, gente as G, justicia
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("tratos_hampa", {
    # el infiltrado en la comisaría
    "topo_precio": 3000, "topo_sueldo": 120, "topo_retraso": 12, "topo_aviso_pct": 85, "topo_espera_dias": 10,
    "sospecha_persecucion": 6, "sospecha_redada": 14, "sospecha_pregunta": 18, "sospecha_golpe": 25, "sospecha_baja": 3,
    "sospecha_turno": 45, "turno_dias": 4, "sospecha_investiga": 70, "investiga_dias": 6, "descubierto_pct": 20,
    "delata_busqueda": 3, "delata_puntos": 4, "retirar_precio": 2500, "desconfiada_pct": 160, "confiada_pct": 60,
    # el abogado de la banda
    "abogado_precio": 800, "abogado_subida": 600, "abogado_plazo": 7, "abogado_horas": 2, "abogado_multa_pct": 50,
    "abogado_libre_pct": 75, "abogado_fianza_pct": 60, "abogado_rebaja": 45, "abogado_absolucion": 20,
    "exigente_precio_pct": 150, "exigente_plazo": 4,
    # el dueño del casino
    "lavar_comision": 8, "lavar_minimo": 5000, "prestamo_interes": 30, "prestamo_plazo": 10, "favor_min": 3, "favor_max": 7,
    "favor_plazo": 3, "favor_horas": 4, "favor_busqueda": 2, "favor_busqueda_pct": 50, "favor_animo": 8, "favor_fama": 2,
    "entregar_lealtad": 15, "traicion_pct": 12, "traicionero_pct": 35, "traicion_busqueda": 3, "traicion_puntos": 3,
    "venganza_salud": 30, "venganza_euros": 3000, "cobro_salud": 20, "veto_dias": 15,
    # los golpes contra la policía
    "golpe_espera": 7, "golpe_horas": 2, "golpe_sigilo_pct": 40, "golpe_fuerza_pct": 55, "golpe_por_miembro": 6, "golpe_miembros_max": 5,
    "golpe_topo_pct": 25, "golpe_fuerza_busqueda": 3, "golpe_fallo_busqueda": 4, "golpe_puntos": 6, "furgon_pct": 45, "furgon_busqueda": 4,
}, {
    "duenos_casino": ["casino=Octavio Belmonte|h"],
    "lavar_cantidades": ["5000", "15000", "40000"], "prestamo_cantidades": ["5000", "15000", "40000"],
    "frases_topo_captar": [tr("Un café en un bar lejos del centro. {n}, con años de servicio y más deudas que sueldo, coge el sobre: «Te aviso de lo que oiga. "
                              "Pero no me quemes»."),
                           tr("{n} lleva doce años en la comisaría y ninguno ascendiendo. Cuenta los billetes debajo de la mesa: «Desde hoy tienes un amigo dentro»."
                              )],
    "frases_topo_espera": [tr("Después de lo de tu último contacto, nadie de dentro quiere ni oír tu nombre. Vuelve a intentarlo el {dia}.")],
    "frases_topo_persecucion": [tr("Te vibra el móvil. {n}: «Retraso la salida de la patrulla. Tienes unos segundos, aprovéchalos»."),
                                tr("Un mensaje de {n}: «He mandado a los de la zona al otro lado. Corre»."),
                                tr("{n} te escribe desde dentro: «Les he dado mal la dirección. No te quedes ahí»."),],
    "frases_topo_redada": [tr("Tu contacto en comisaría, {n}, te avisa la noche antes: redada en {lugar}. Cuando llega la policía, no encuentra nada."),
                           tr("«Mañana entran en {lugar}», te dice {n} por teléfono. Vacías todo a tiempo y la redada se queda en nada.")],
    "frases_topo_infiltrado": [tr("{n} baja la voz: «En tu gente hay uno que habla con nosotros: {nombre}». Lo que hagas con eso, es cosa tuya.")],
    "frases_topo_sin_infiltrado": [tr("{n} lo ha mirado: «Nadie de los tuyos habla con nosotros. De momento»."),],
    "frases_topo_turno": [tr("{n} te escribe: «Me han cambiado de turno. Hacen preguntas. Unos días no puedo hacer nada»."),],
    "frases_topo_investiga": [tr("{n} te llama con la voz rota: «Asuntos internos me investiga. Si me cogen, no sé lo que voy a decir». Decide en el móvil, "
                                 "en Tratos sucios: retirarlo ya o arriesgarte."),],
    "frases_topo_cerrada": [tr("{n} respira por fin: asuntos internos cierra la investigación sin encontrar nada. Pero ahora lo miran de lado.")],
    "frases_topo_delata": [tr("Han descubierto a {n}. Para salvarse, cuenta a asuntos internos todo lo que sabe de ti. La policía te busca."),],
    "frases_topo_retirar": [tr("{n} recoge sus cosas, pide la baja y se va de la ciudad con lo que le has dado. Nadie le preguntará nada."),],
    "frases_topo_dejar": [tr("Le dices a {n} que se acabó. Se queda callado un momento y cuelga. Mejor así.")],
    "frases_topo_sin_sueldo": [tr("Esta vez no hay sobre para {n}. Deja de contestar a tus mensajes: has perdido a tu contacto en la comisaría.")],
    "frases_abogado_contratar": [tr("{abogado} acepta llevar los asuntos de la banda: «Llámame si te detienen. Y paga a tiempo»."),],
    "frases_abogado_comisaria": [tr("Al poco llega {abogado} a la comisaría, con su maletín y prisa. Sales en {horas} horas y la multa se queda en {multa} euros. "
                                    "Su minuta, {minuta}: págala antes del {dia}, en el móvil, en Tratos sucios.")],
    "frases_abogado_guardia_libre": [tr("{abogado} habla un momento a solas con el juez. Sales en libertad esa misma mañana, sin fianza. El juicio: el {dia} a las {hora}, "
                                        "en {juzgado}. Su minuta, {minuta}: págala antes del {plazo}.")],
    "frases_abogado_guardia_fianza": [tr("{abogado} discute la fianza y la deja en {fianza}. Su minuta, {minuta}: págala antes del {plazo}.")],
    "frases_abogado_moroso": [tr("{abogado} no te coge el teléfono. Le debes {euros} desde el {dia}, y hasta que no se los pagues no mueve un dedo por ti.")],
    "frases_abogado_pagar": [tr("Transfieres {euros} a {abogado}. «Así me gusta. Ya sabes dónde estoy»."),],
    "frases_abogado_despedir": [tr("Le dices a {abogado} que la banda ya no necesita sus servicios. Se encoge de hombros: «Volverás»."),],
    "frases_casino_entrada": [tr("Un guardia te lleva por una puerta sin cartel hasta el despacho de arriba. Moqueta gruesa, el ruido de la sala amortiguado y "
                                 "{quien}, que no se levanta: «Siéntate. Aquí todo tiene un precio, y lo cobro yo»."),],
    "frases_casino_veto": [tr("El guardia ni te deja pasar: «No quiere verte hasta el {dia}»."),],
    "frases_casino_lavar": [tr("{quien} manda que te cambien {euros} en fichas y te los devuelvan como premio, con su papel. Se queda {comision}. «Esto es un "
                               "favor, y los favores se devuelven»."),],
    "frases_casino_prestamo": [tr("{quien} desliza un maletín por la mesa: {euros}. «Me devuelves {deuda} antes del {dia}. Y me deberás un favor»."),],
    "frases_casino_devolver": [tr("Dejas {euros} sobre la mesa de {quien}. Los cuenta despacio. «Estamos en paz. Con el dinero»."),],
    "frases_casino_cobradores": [tr("Dos hombres de {quien} te esperan en el portal. Te vacían la cartera y la cuenta, {euros}, y te dejan un recuerdo en las costillas.")],
    "frases_casino_favor": [tr("Te llama {quien}: «Ha llegado la hora de devolverme el favor. Necesito que {trabajo}. Tienes hasta el {dia}». Decide en el móvil, "
                               "en Tratos sucios."),],
    "trabajos_favor": [tr("le des un susto al dueño de un bar que no quiere pagar"), tr("quemes el coche de un periodista que hace demasiadas preguntas"),
                       tr("saques del puerto un contenedor que no existe"), tr("hagas desaparecer los libros de cuentas de un socio"),
                       tr("convenzas a una testigo de que no vio nada")],
    "frases_casino_trabajo": [tr("Haces lo que te pide. No es algo de lo que vayas a hablar nunca. A {quien} le basta: el favor está pagado."),],
    "frases_casino_entregar": [tr("Le das a {quien} el nombre de {nombre}. Esa noche no vuelve a casa. Los demás de la banda se miran y no dicen nada."),],
    "frases_casino_negarte": [tr("Le dices a {quien} que no. Al otro lado del teléfono hay un silencio largo: «Muy bien. Tú sabrás»."),],
    "frases_venganza_chivatazo": [tr("{quien} se cobra la negativa: una llamada anónima a la policía con tu nombre y lo que has hecho.")],
    "frases_venganza_matones": [tr("{quien} se cobra la negativa: te esperan a la salida y te dan una paliza que no olvidarás.")],
    "frases_venganza_deuda": [tr("{quien} se cobra la negativa: ahora le debes {euros} más, y sus hombres saben dónde vives.")],
    "frases_casino_traicion": [tr("Te la ha jugado: {quien} ha vendido tu nombre a la policía para quedar bien con ella. Te buscan.")],
    "frases_golpe_sigilo_ok": [tr("Entráis de madrugada por la puerta de los garajes. En el almacén, cajas con números; las tuyas acaban en una bolsa y luego en el "
                                  "fuego. Nadie se entera hasta el cambio de turno.")],
    "frases_golpe_fuerza_ok": [tr("Entráis a cara tapada, con gritos y armas. Mientras los tuyos cubren el pasillo, vacías los estantes de tus pruebas. Al salir, "
                                  "las sirenas ya suenan.")],
    "frases_golpe_mal": [tr("Salta una alarma antes de llegar al almacén. Salís corriendo con las manos vacías y toda la comisaría detrás.")],
    "frases_furgon_ok": [tr("Cortáis el paso al furgón en una calle estrecha. Abrís las puertas de atrás y os lleváis las cajas de tu causa. Hay disparos y "
                            "sirenas por todas partes.")],
    "frases_furgon_mal": [tr("El furgón da marcha atrás y pide refuerzos antes de que lleguéis. Las pruebas siguen camino del juzgado, y ahora hay una más.")],
}, cero=("topo_precio", "abogado_precio", "abogado_horas", "lavar_minimo", "favor_min", "favor_max", "favor_horas", "topo_sueldo", "topo_retraso", "topo_aviso_pct", "topo_espera_dias", "sospecha_persecucion", "sospecha_redada", "sospecha_pregunta",
         "sospecha_golpe", "sospecha_baja", "descubierto_pct", "delata_busqueda", "delata_puntos", "retirar_precio", "abogado_subida",
         "abogado_multa_pct", "abogado_libre_pct", "abogado_fianza_pct", "abogado_rebaja", "abogado_absolucion", "lavar_comision",
         "prestamo_interes", "favor_busqueda", "favor_busqueda_pct", "favor_animo", "favor_fama", "entregar_lealtad", "traicion_pct",
         "traicionero_pct", "traicion_busqueda", "traicion_puntos", "venganza_salud", "venganza_euros", "cobro_salud", "veto_dias", "golpe_espera",
         "golpe_horas", "golpe_por_miembro", "golpe_topo_pct", "golpe_fuerza_busqueda", "golpe_fallo_busqueda", "golpe_puntos", "furgon_busqueda"))
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego
OPCIONES = {"topo": "infiltrado_comisaria", "abogado": "abogado_banda", "casino": "tratos_casino", "golpes": "golpes_policia"}


def _may(t):
    return t[:1].upper() + t[1:] if t else t


def _cantidades(k):
    out = []
    for x in AJ.lista(k):
        try:
            out.append(max(1, int(float(x))))
        except (TypeError, ValueError):
            continue
    return out


@registrar
class TratosHampa(Subsistema):
    nombre = "tratos_hampa"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("sube_busqueda", self._al_subir_busqueda)
        eventos.escuchar("pierde_busqueda", self._al_perder_busqueda)
        self._avisado = False                                    # en esta persecución ya ha avisado el infiltrado

    # ------------------------------------------------------------------ comunes
    def st(self):
        return self.j.tratos_hampa

    def grado(self, parte):
        """El valor de la opción de esa parte: False o "no" la apagan."""
        p = self.p
        try:
            v = p.cfg[OPCIONES[parte]]
        except (KeyError, TypeError, AttributeError):
            return "no"
        return v if v not in (False, None) else "no"

    def activo(self, parte):
        p = self.p
        return self.grado(parte) != "no" and not getattr(p, "en_servidor", False) and contenido.permite(p, "tratos_hampa")

    def _avisar(self, texto, son="movil_vibra"):
        p = self.p
        p.sis.movil.notificar(texto)
        if son:
            p.son(son, cat="interfaz", vol=0.6)
        p.decir(texto)

    def _cobrar(self, n):
        """Del bolsillo y, si no llega, del banco. True si se ha podido."""
        j = self.j
        n = int(n)
        if j.dinero + j.banco < n:
            return False
        de_mano = min(j.dinero, n)
        j.dinero -= de_mano
        j.banco -= n - de_mano
        return True

    def _stat(self, k):
        self.j.stats[k] = self.j.stats.get(k, 0) + 1

    def _persona(self, azar):
        g = azar.choice("hm")
        return {"n": f"{azar.choice(G.nombres(g))} {azar.choice(G.lista('apellidos'))}", "g": g}

    def _al_dia(self, dia=None, azar=_AZAR):
        self._topo_dia(azar)
        self._abogado_dia()
        self._casino_dia(azar)

    # ================================================================== el infiltrado en la comisaría
    def topo(self):
        t = self.st().topo
        return t if isinstance(t, dict) and t.get("n") else None

    def topo_util(self):
        """¿Puede ayudarte hoy? Con la opción, y si no lo han cambiado de turno."""
        t = self.topo()
        return bool(t and self.activo("topo") and int(t.get("turno", -1)) < self.p.dia)

    def _sospecha(self, k):
        t = self.topo()
        if not t:
            return
        g = self.grado("topo")
        f = AJ("desconfiada_pct") / 100.0 if g == "desconfiada" else AJ("confiada_pct") / 100.0 if g == "confiada" else 1.0
        t["sospecha"] = round(min(100.0, float(t.get("sospecha", 0)) + AJ(k) * f * self.p.sis.estilos.factor("topo_sospecha")), 1)      # de anticorrupción, tu unidad mira más (estilos.py)
        t["usos"] = int(t.get("usos", 0)) + 1

    def captar_topo(self, azar=_AZAR):
        p, st = self.p, self.st()
        if not self.activo("topo") or self.topo():
            return tr("Ahora no puedes.")
        espera = int(st.topo_fin) + AJ.entero("topo_espera_dias")
        if p.dia < espera:
            return AJ.frase("frases_topo_espera", rng=azar, dia=p.fecha_txt(espera))
        precio = AJ.entero("topo_precio")
        if not self._cobrar(precio):
            return tr("Para comprar a alguien de dentro hacen falta {euros}, entre el bolsillo y el banco.").format(euros=euros(precio))
        st.topo = dict(self._persona(azar), desde=p.dia, usos=0, sospecha=0.0, turno=-1, investiga=-1)
        self._stat("topos")
        p.son("social_trato", cat="interfaz", vol=0.6)
        return AJ.frase("frases_topo_captar", rng=azar, n=st.topo["n"])

    def _al_subir_busqueda(self, estrellas=0, azar=_AZAR):
        p = self.p
        if self._avisado or not self.topo_util() or not AJ("topo_retraso"):
            return
        self._avisado = True
        p.t_policia = float(getattr(p, "t_policia", 0.0) or 0.0) + AJ("topo_retraso")      # la primera patrulla sale más tarde
        self._sospecha("sospecha_persecucion")
        p.son("movil_vibra", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_topo_persecucion", rng=azar, n=self.topo()["n"]))

    def _al_perder_busqueda(self):
        self._avisado = False

    def avisa_redada(self, lugar, avisos=None, azar=_AZAR):
        """Una redada contra lo tuyo está a punto de pasar (imperio.py, bajos_fondos.py). Si tu infiltrado avisa a tiempo,
        devuelve True: quien llama no la hace. El aviso va a «avisos» (el parte de la noche) o se dice."""
        if not self.topo_util() or azar.random() * 100 >= AJ("topo_aviso_pct"):
            return False
        self._sospecha("sospecha_redada")
        self._stat("redadas_avisadas")
        texto = AJ.frase("frases_topo_redada", rng=azar, n=self.topo()["n"], lugar=lugar)
        self.p.son("susurro", cat="interfaz", vol=0.6)
        if avisos is not None:
            avisos.append(texto)
        else:
            self._avisar(texto, son="")
        return True

    def preguntar_infiltrado(self, azar=_AZAR):
        p = self.p
        t = self.topo()
        if not self.topo_util():
            return tr("Tu contacto no puede ayudarte ahora.")
        self._sospecha("sospecha_pregunta")
        inf = p.j.bajos_fondos.infiltrado if hasattr(p.j, "bajos_fondos") else {}
        f = p.banda_ficha(inf.get("id")) if inf and hasattr(p, "banda_ficha") else None
        p.son("susurro", cat="interfaz", vol=0.6)
        if f is None:
            return AJ.frase("frases_topo_sin_infiltrado", rng=azar, n=t["n"])
        return AJ.frase("frases_topo_infiltrado", rng=azar, n=t["n"], nombre=f.get("n", ""))

    def retirar_topo(self, azar=_AZAR):
        p, st = self.p, self.st()
        t = self.topo()
        if not t:
            return ""
        if int(t.get("investiga", -1)) >= 0:
            precio = AJ.entero("retirar_precio")
            if not self._cobrar(precio):
                return tr("Para que desaparezca sin hablar hacen falta {euros}, entre el bolsillo y el banco.").format(euros=euros(precio))
            texto = AJ.frase("frases_topo_retirar", rng=azar, n=t["n"])
        else:
            texto = AJ.frase("frases_topo_dejar", rng=azar, n=t["n"])
        st.topo, st.topo_fin = {}, p.dia
        p.sis.movil.resuelta(self.nombre, "topo", tr("retirado"))
        p.son("puerta_salir", cat="interfaz", vol=0.5)
        return texto

    def _topo_dia(self, azar):
        p, st = self.p, self.st()
        t = self.topo()
        if not t:
            return
        if not self.activo("topo"):
            return
        if not self._cobrar(AJ.entero("topo_sueldo")):
            st.topo, st.topo_fin = {}, p.dia
            self._avisar(AJ.frase("frases_topo_sin_sueldo", rng=azar, n=t["n"]), son="rechazo")
            return
        if int(t.get("investiga", -1)) >= 0:
            extra = max(0.0, float(t.get("sospecha", 0)) - AJ("sospecha_investiga")) / 2.0
            if azar.random() * 100 < AJ("descubierto_pct") + extra:
                return self._delata(t, azar)
            if p.dia - int(t["investiga"]) >= AJ.entero("investiga_dias"):
                t["investiga"] = -1
                t["sospecha"] = min(float(t.get("sospecha", 0)), AJ("sospecha_turno"))
                p.sis.movil.resuelta(self.nombre, "topo", tr("investigación cerrada"))
                self._avisar(AJ.frase("frases_topo_cerrada", rng=azar, n=t["n"]), son="estres_alivio")
            return
        t["sospecha"] = round(max(0.0, float(t.get("sospecha", 0)) - AJ("sospecha_baja")), 1)
        if t["sospecha"] >= AJ("sospecha_investiga"):
            t["investiga"] = p.dia
            texto = AJ.frase("frases_topo_investiga", rng=azar, n=t["n"])
            p.sis.movil.peticion(texto, self.nombre, "topo")
            p.son("go_sospecha", cat="interfaz", vol=0.7)
            p.decir(texto)
        elif t["sospecha"] >= AJ("sospecha_turno") and int(t.get("turno", -1)) < p.dia:
            t["turno"] = p.dia + AJ.entero("turno_dias")
            self._avisar(AJ.frase("frases_topo_turno", rng=azar, n=t["n"]), son="go_sospecha")

    def _delata(self, t, azar):
        p, st = self.p, self.st()
        st.topo, st.topo_fin = {}, p.dia
        self._stat("topos_descubiertos")
        if AJ.entero("delata_busqueda"):
            p.poner_busqueda(AJ.entero("delata_busqueda"))
        if justicia.activo(p):
            p.jus_apuntar(tr("lo que contó a asuntos internos tu contacto en la comisaría"), AJ("delata_puntos"))
        p.sis.movil.resuelta(self.nombre, "topo", tr("descubierto"))
        self._avisar(AJ.frase("frases_topo_delata", rng=azar, n=t["n"]), son="go_descubierto")

    # ================================================================== el abogado de la banda
    def abogado(self):
        a = self.st().abogado
        return a if isinstance(a, dict) and a.get("n") else None

    def abogado_nombre(self):
        a = self.abogado() or {}
        return (tr("la abogada de la banda, {n}") if a.get("g") == "m" else tr("el abogado de la banda, {n}")).format(n=a.get("n", ""))

    def abogado_minuta(self):
        """Lo que cobra la próxima vez: sube con cada vez que te ha sacado."""
        a = self.abogado() or {}
        precio = AJ("abogado_precio") + AJ("abogado_subida") * int(a.get("usos", 0))
        if self.grado("abogado") == "exigente":
            precio *= AJ("exigente_precio_pct") / 100.0
        return int(round(precio / 10.0) * 10)

    def abogado_moroso(self):
        a = self.abogado()
        return bool(a and int(a.get("debe", 0)) > 0 and self.p.dia > int(a.get("hasta", 0)))

    def abogado_puede(self):
        """¿Viene si te detienen? Contratado, con banda, con la opción, y sin minutas atrasadas."""
        a = self.abogado()
        return bool(a and a.get("contratado") and self.activo("abogado") and int(self.j.banda or 0) > 0 and not self.abogado_moroso())

    def contratar_abogado(self, azar=_AZAR):
        st = self.st()
        if not self.activo("abogado"):
            return tr("Ahora no puedes.")
        if int(self.j.banda or 0) <= 0:
            return tr("El abogado de la banda trabaja para una banda: primero necesitas tener gente.")
        if not self.abogado():
            st.abogado = dict(self._persona(azar), usos=0, debe=0, hasta=0)
        st.abogado["contratado"] = True
        self.p.son("firma_divorcio", cat="interfaz", vol=0.5)
        return _may(AJ.frase("frases_abogado_contratar", rng=azar, abogado=self.abogado_nombre()))

    def despedir_abogado(self, azar=_AZAR):
        a = self.abogado()
        if not a:
            return ""
        a["contratado"] = False
        return AJ.frase("frases_abogado_despedir", rng=azar, abogado=self.abogado_nombre())

    def _minuta(self):
        a = self.abogado()
        n = self.abogado_minuta()
        plazo = AJ.entero("exigente_plazo") if self.grado("abogado") == "exigente" else AJ.entero("abogado_plazo")
        a["usos"] = int(a.get("usos", 0)) + 1
        if int(a.get("debe", 0)) <= 0:
            a["hasta"] = self.p.dia + plazo
        a["debe"] = int(a.get("debe", 0)) + n
        self._stat("abogado_banda")
        return n

    def pagar_abogado(self, azar=_AZAR):
        a = self.abogado()
        if not a or int(a.get("debe", 0)) <= 0:
            return tr("No le debes nada.")
        n = int(a["debe"])
        if not self._cobrar(n):
            return tr("Le debes {euros} y entre el bolsillo y el banco no te llega.").format(euros=euros(n))
        a["debe"], a["hasta"] = 0, 0
        self.p.son("dinero", cat="interfaz", vol=0.5)
        return AJ.frase("frases_abogado_pagar", rng=azar, euros=euros(n), abogado=self.abogado_nombre())

    def abogado_detencion(self, horas, multa, juez):
        """combate.detener: una detención sin juez. Si viene el abogado, sales antes y con menos multa (lo que te rebaja vuelve
        a tu bolsillo). Devuelve (horas, multa, texto para lo que se dice)."""
        if juez or not self.abogado_puede():
            return horas, multa, ""
        horas = min(horas, AJ.entero("abogado_horas"))
        rebaja = int(multa * AJ("abogado_multa_pct") / 100.0)
        self.j.dinero += rebaja
        multa -= rebaja
        minuta = self._minuta()
        self.p.son("calabozo_puerta", cat="interfaz", vol=0.5)
        return horas, multa, " " + AJ.frase("frases_abogado_comisaria", abogado=_may(self.abogado_nombre()), horas=horas, multa=multa, minuta=euros(minuta),
                                      dia=self.p.fecha_txt(int(self.abogado()["hasta"])))

    def opcion_guardia(self, p, c, al_elegir):
        """El abogado de la banda entre los abogados del juez de guardia (menus_justicia._ops_abogado): (texto, ayuda, función)
        o None."""
        a = self.abogado()
        if not (a and a.get("contratado") and self.activo("abogado") and int(self.j.banda or 0) > 0):
            return None
        if self.abogado_moroso():
            def no_viene():
                p.app.son("error")
                p.decir(AJ.frase("frases_abogado_moroso", abogado=_may(self.abogado_nombre()), euros=euros(int(a["debe"])), dia=p.fecha_txt(int(a["hasta"]))), True)
                p.jus_contratar(next((x["id"] for x in justicia.ABOGADOS if not x["precio"]), "oficio"))
                al_elegir()
            return (tr("Llamar al abogado de la banda, que no te coge el teléfono: le debes {euros}").format(euros=euros(int(a["debe"]))),
                    tr("Hasta que no le pagues la minuta atrasada no viene. Te queda la de oficio."), no_viene)
        return (tr("Llamar al abogado de la banda, a pagar después: {euros}").format(euros=euros(self.abogado_minuta())),
                tr("Casi siempre te saca sin fianza esa misma mañana y te defiende mejor que nadie: rebaja la pena un {r} por ciento. Cobra cada vez "
                   "más, y la minuta se paga en el móvil antes de unos días: si no, la próxima vez no viene.").format(r=int(AJ("abogado_rebaja"))),
                lambda: (p.jus_contratar("banda"), al_elegir()))

    def abogado_en_causa(self, c, azar=_AZAR):
        """justicia.jus_contratar("banda"): te defiende él. Casi siempre sales sin fianza; si no, te la rebaja. True si viene."""
        p = self.p
        if not self.abogado_puede():
            return False
        c["abogado"] = "banda"
        minuta = self._minuta()
        plazo = p.fecha_txt(int(self.abogado()["hasta"]))
        p.son("mazo_juez", cat="interfaz", vol=0.5)
        if c.get("situacion") != "guardia":                      # ya fuera o en la cárcel: solo te defiende en el juicio
            p.decir(_may(justicia.AJ.frase("frases_abogado", abogado=self.abogado_nombre())) + " " + tr("Su minuta, {minuta}: págala antes del {plazo}.").format(
                minuta=euros(minuta), plazo=plazo), True)
        elif azar.random() * 100 < AJ("abogado_libre_pct"):
            c["fianza"], c["pagada"], c["situacion"] = 0, 0, "libertad"
            f, h, z = p.jus_juicio_cuando(c)
            p.decir(AJ.frase("frases_abogado_guardia_libre", rng=azar, abogado=_may(self.abogado_nombre()), dia=f, hora=h, juzgado=z,
                             minuta=euros(minuta), plazo=plazo), True)
        else:
            c["fianza"] = int(round(int(c.get("fianza", 0)) * (100 - AJ("abogado_fianza_pct")) / 1000.0) * 10)
            p.decir(AJ.frase("frases_abogado_guardia_fianza", rng=azar, abogado=_may(self.abogado_nombre()), fianza=euros(c["fianza"]),
                             minuta=euros(minuta), plazo=plazo), True)
        return True

    def defensa(self):
        """Lo que rebaja la pena y suma a la absolución (justicia.jus_defensa)."""
        return AJ("abogado_rebaja"), AJ("abogado_absolucion")

    def _abogado_dia(self):
        a = self.abogado()
        if a and int(a.get("debe", 0)) > 0 and self.p.dia == int(a.get("hasta", 0)) + 1:
            self._avisar(AJ.frase("frases_abogado_moroso", abogado=_may(self.abogado_nombre()), euros=euros(int(a["debe"])), dia=self.p.fecha_txt(int(a["hasta"]))),
                         son="factura")

    # ================================================================== el dueño del casino
    def casino(self):
        st = self.st()
        if not isinstance(st.casino, dict):
            st.casino = {}
        return st.casino

    def _dueno(self, l, azar=_AZAR):
        """Quien manda en ese casino: el de los datos (duenos_casino: «lugar=Nombre|h» o «|m»), o alguien de la calle."""
        for x in AJ.lista("duenos_casino"):
            lugar, _, resto = str(x).partition("=")
            nombre, _, g = resto.partition("|")
            if lugar.strip() == getattr(l, "id", None) and nombre.strip():
                return {"n": nombre.strip(), "g": "m" if g.strip() == "m" else "h"}
        return self._persona(azar)

    def _pendiente(self):
        c = self.casino()
        return bool(c.get("favor") or int(c.get("favores", 0)) > 0 or int(c.get("deuda", 0)) > 0)

    def quien(self):
        c = self.casino()
        if not c.get("n"):
            c.update(self._persona(_AZAR))
        return (tr("la dueña del casino, {n}") if c.get("g") == "m" else tr("el dueño del casino, {n}")).format(n=c["n"])

    def _sumar_favor(self, azar=_AZAR):
        c = self.casino()
        c["favores"] = int(c.get("favores", 0)) + 1
        if not c.get("favor") and c.get("favor_dia") is None:
            c["favor_dia"] = self.p.dia + azar.randint(AJ.entero("favor_min"), max(AJ.entero("favor_min"), AJ.entero("favor_max")))

    def lavar(self, cant, azar=_AZAR):
        p, j = self.p, self.j
        cant = min(int(cant), int(p.negro()), int(j.dinero))
        if cant < AJ.entero("lavar_minimo"):
            return tr("Por menos de {euros} de dinero negro en efectivo no te recibe para esto.").format(euros=euros(AJ.entero("lavar_minimo")))
        comision = int(cant * AJ("lavar_comision") / 100.0)
        j.dinero -= comision
        h = p.hon()
        h["negro"] = max(0.0, float(h.get("negro", 0.0)) - cant)
        j.stats["blanqueado"] = j.stats.get("blanqueado", 0) + cant
        self._sumar_favor(azar)
        p.pasar_horas(1)
        p.son("fichas", cat="interfaz", vol=0.6)
        return _may(AJ.frase("frases_casino_lavar", rng=azar, quien=self.quien(), euros=euros(cant), comision=euros(comision)))

    def prestamo(self, cant, azar=_AZAR):
        p, c = self.p, self.casino()
        if int(c.get("deuda", 0)) > 0:
            return tr("Primero devuélvele lo que ya le debes.")
        deuda = int(cant * (100 + AJ("prestamo_interes")) / 100.0)
        c["deuda"], c["deuda_hasta"] = deuda, p.dia + AJ.entero("prestamo_plazo")
        self.j.dinero += int(cant)
        self._sumar_favor(azar)
        self._stat("prestamos_casino")
        p.son("prestamo_sale", cat="interfaz", vol=0.6)
        return _may(AJ.frase("frases_casino_prestamo", rng=azar, quien=self.quien(), euros=euros(cant), deuda=euros(deuda), dia=p.fecha_txt(c["deuda_hasta"])))

    def devolver(self, azar=_AZAR):
        c = self.casino()
        n = int(c.get("deuda", 0))
        if n <= 0:
            return tr("No le debes nada.")
        if not self._cobrar(n):
            return tr("Le debes {euros} y entre el bolsillo y el banco no te llega.").format(euros=euros(n))
        c["deuda"] = 0
        self.p.son("prestamo_vuelve", cat="interfaz", vol=0.6)
        return AJ.frase("frases_casino_devolver", rng=azar, quien=self.quien(), euros=euros(n))

    def _casino_dia(self, azar):
        p, c = self.p, self.casino()
        if not self.activo("casino") or not c:
            return
        if c.get("favor") and p.dia > int(c["favor"].get("hasta", 0)):
            self._avisar(self.negarte(azar), son="")
        if not c.get("favor") and c.get("favor_dia") is not None and p.dia >= int(c["favor_dia"]) and int(c.get("favores", 0)) > 0:
            trabajo = azar.choice(AJ.lista("trabajos_favor"))
            c["favor"], c["favor_dia"] = {"trabajo": trabajo, "hasta": p.dia + AJ.entero("favor_plazo")}, None
            texto = _may(AJ.frase("frases_casino_favor", rng=azar, quien=self.quien(), trabajo=trabajo, dia=p.fecha_txt(c["favor"]["hasta"])))
            p.sis.movil.peticion(texto, self.nombre, "favor")
            p.son("movil", cat="interfaz", vol=0.7)
            p.decir(texto)
        if int(c.get("deuda", 0)) > 0 and p.dia > int(c.get("deuda_hasta", 0)):
            j = self.j
            quita = min(int(c["deuda"]), max(0, j.dinero) + max(0, j.banco))
            de_mano = min(max(0, j.dinero), quita)
            j.dinero -= de_mano
            j.banco -= quita - de_mano
            c["deuda"] = int(c["deuda"]) - quita
            j.salud = max(1.0, float(j.salud) - AJ("cobro_salud"))
            self._avisar(AJ.frase("frases_casino_cobradores", rng=azar, quien=_may(self.quien()), euros=euros(quita)), son="golpe")

    def _saldar(self, estado):
        c = self.casino()
        c["favor"] = {}
        c["favores"] = max(0, int(c.get("favores", 0)) - 1)
        if c["favores"] > 0:
            c["favor_dia"] = self.p.dia + AJ.entero("favor_min")
        self._stat("favores_casino")
        self.p.sis.movil.resuelta(self.nombre, "favor", estado)

    def _traicion(self, azar):
        """Aunque cumplas, puede venderte: devuelve la frase, o vacía."""
        p = self.p
        pct = AJ("traicionero_pct") if self.grado("casino") == "traicionero" else AJ("traicion_pct")
        if azar.random() * 100 >= pct:
            return ""
        self._stat("traiciones_casino")
        if AJ.entero("traicion_busqueda"):
            p.poner_busqueda(AJ.entero("traicion_busqueda"))
        if justicia.activo(p):
            p.jus_apuntar(tr("el chivatazo del dueño del casino"), AJ("traicion_puntos"))
        p.son("sirena_lejana", cat="interfaz", vol=0.6)
        return " " + _may(AJ.frase("frases_casino_traicion", rng=azar, quien=self.quien()))

    def hacer_trabajo(self, azar=_AZAR):
        p, c = self.p, self.casino()
        if not c.get("favor"):
            return ""
        p.pasar_horas(AJ("favor_horas"))
        if AJ.entero("favor_busqueda") and azar.random() * 100 < AJ("favor_busqueda_pct"):
            p.poner_busqueda(AJ.entero("favor_busqueda"))
        p.cambiar_animo(-AJ("favor_animo"))
        p.cambiar_reputacion(AJ("favor_fama"))
        p.son("sabotaje", cat="interfaz", vol=0.6)
        texto = _may(AJ.frase("frases_casino_trabajo", rng=azar, quien=self.quien()))
        self._saldar(tr("trabajo hecho"))
        return texto + self._traicion(azar)

    def entregar(self, f, azar=_AZAR):
        p, c = self.p, self.casino()
        if not c.get("favor") or f is None:
            return ""
        nombre = f.get("n", "")
        p.banda_echar(f.get("id"), callar=True)
        for x in p.banda_fichas():
            x["lealtad"] = max(0, int(x.get("lealtad", 50)) - AJ.entero("entregar_lealtad"))
        p.son("puertas_cerrar", cat="interfaz", vol=0.6)
        self._stat("entregados_casino")
        texto = _may(AJ.frase("frases_casino_entregar", rng=azar, quien=self.quien(), nombre=nombre))
        self._saldar(tr("entregaste a alguien"))
        return texto + self._traicion(azar)

    def negarte(self, azar=_AZAR):
        p, c, j = self.p, self.casino(), self.j
        if not c.get("favor"):
            return ""
        partes = [_may(AJ.frase("frases_casino_negarte", rng=azar, quien=self.quien()))]
        como = azar.choice(("chivatazo", "matones", "deuda"))
        if como == "chivatazo":
            if AJ.entero("traicion_busqueda"):
                p.poner_busqueda(AJ.entero("traicion_busqueda"))
            if justicia.activo(p):
                p.jus_apuntar(tr("el chivatazo del dueño del casino"), AJ("traicion_puntos"))
            p.son("sirena_lejana", cat="interfaz", vol=0.6)
        elif como == "matones":
            j.salud = max(1.0, float(j.salud) - AJ("venganza_salud"))
            p.son("golpe", cat="interfaz", vol=0.7)
        else:
            c["deuda"] = int(c.get("deuda", 0)) + AJ.entero("venganza_euros")
            if int(c.get("deuda_hasta", 0)) <= p.dia:
                c["deuda_hasta"] = p.dia + AJ.entero("prestamo_plazo")
            p.son("factura", cat="interfaz", vol=0.6)
        partes.append(_may(AJ.frase("frases_venganza_" + como, rng=azar, quien=self.quien(), euros=euros(AJ.entero("venganza_euros")))))
        c["veto"] = p.dia + AJ.entero("veto_dias")
        c["favores"], c["favor_dia"] = 0, None                 # con una negativa se acaban los favores: no vuelve a pedir
        self._saldar(tr("te negaste"))
        self._stat("negativas_casino")
        return " ".join(partes)

    def abrir_peticion(self, ref, al_resolver=None):
        """Intro en una notificación que pide respuesta (movil_vivo.py)."""
        if ref == "favor" and self.casino().get("favor"):
            return self.menu_favor()
        if ref == "topo" and self.topo():
            return self.menu_topo()
        self.p.decir(tr("Eso ya no espera respuesta."), True)

    # ================================================================== golpes contra la policía
    def golpe_motivo(self):
        """Por qué no se puede asaltar el almacén ahora, o cadena vacía."""
        p, st = self.p, self.st()
        if not self.activo("golpes"):
            return tr("Los golpes contra la policía están apagados en Opciones.")
        if p.mision or getattr(p, "trabajo", None):
            return tr("Termina antes lo que tienes entre manos.")
        espera = int(st.golpe) + AJ.entero("golpe_espera")
        if p.dia < espera:
            return tr("Después del último golpe vigilan cada puerta. Espera al {dia}.").format(dia=p.fecha_txt(espera))
        if not self._hay_pruebas():
            return tr("En el almacén de pruebas no hay nada tuyo: no tienen pruebas ni nada apuntado de ti.")
        return ""

    def _causa(self):
        p = self.p
        c = p.jus_causa() if justicia.activo(p) else None
        return c if c and c.get("situacion") in ("libertad", "rebelde") else None

    def _hay_pruebas(self):
        p = self.p
        halladas = [x for x in p.pc_lista() if x.get("hallada")]
        c = self._causa()
        sumario = p.jus()["sumario"] if justicia.activo(p) else []
        return bool(halladas or (c and c.get("pruebas")) or sumario)

    def _borrar_pruebas(self):
        p = self.p
        n = 0
        for x in p.pc_lista():
            if x.get("hallada"):
                x["limpia"] = True
                n += 1
        c = self._causa()
        if c:
            n += len(c.get("pruebas") or [])
            c["pruebas"] = []
        if justicia.activo(p):
            n += len(p.jus()["sumario"])
            p.jus()["sumario"] = []
        return n

    def _miembros(self):
        return min(int(self.j.banda or 0), AJ.entero("golpe_miembros_max"))

    def golpe_pct(self, modo):
        pct = AJ("golpe_fuerza_pct" if modo == "fuerza" else "golpe_sigilo_pct") + AJ("golpe_por_miembro") * self._miembros()
        if self.topo_util():
            pct += AJ("golpe_topo_pct")
        return max(0.0, min(95.0, pct + self.p.sis.estilos.suma("golpe_policia")))      # golpe y fuga (estilos.py)

    def asaltar(self, modo, azar=_AZAR):
        p, st = self.p, self.st()
        motivo = self.golpe_motivo()
        if motivo:
            return motivo
        pct = self.golpe_pct(modo)
        if self.topo_util():
            self._sospecha("sospecha_golpe")
        st.golpe = p.dia
        p.pasar_horas(AJ("golpe_horas"))
        self._stat("golpes_almacen")
        if azar.random() * 100 < pct:
            self._borrar_pruebas()
            self._stat("golpes_almacen_bien")
            p.son("sabotaje", cat="interfaz", vol=0.7)
            if modo == "fuerza" and AJ.entero("golpe_fuerza_busqueda"):
                p.poner_busqueda(AJ.entero("golpe_fuerza_busqueda"))
            return AJ.frase("frases_golpe_fuerza_ok" if modo == "fuerza" else "frases_golpe_sigilo_ok", rng=azar)
        p.son("alarma", cat="interfaz", vol=0.7)
        if AJ.entero("golpe_fallo_busqueda"):
            p.poner_busqueda(AJ.entero("golpe_fallo_busqueda"))
        if justicia.activo(p):
            p.jus_apuntar(tr("asalto a dependencias policiales"), AJ("golpe_puntos"))
        return AJ.frase("frases_golpe_mal", rng=azar)

    def furgon_motivo(self):
        if not self.activo("golpes"):
            return tr("Los golpes contra la policía están apagados en Opciones.")
        c = self._causa()
        if not c or not c.get("pruebas"):
            return tr("No hay ningún furgón con pruebas tuyas camino del juzgado.")
        if self.p.mision or getattr(self.p, "trabajo", None):
            return tr("Termina antes lo que tienes entre manos.")
        return ""

    def furgon(self, azar=_AZAR):
        p = self.p
        motivo = self.furgon_motivo()
        if motivo:
            return motivo
        c = self._causa()
        pct = max(0.0, min(95.0, AJ("furgon_pct") + AJ("golpe_por_miembro") * self._miembros() + p.sis.estilos.suma("golpe_policia")))
        p.pasar_horas(AJ("golpe_horas"))
        p.son("furgon_traslado", cat="interfaz", vol=0.6)
        self._stat("furgones")
        if AJ.entero("furgon_busqueda"):
            p.poner_busqueda(AJ.entero("furgon_busqueda"))
        if azar.random() * 100 < pct:
            c["pruebas"] = []
            p.son("disparo_rafaga", cat="interfaz", vol=0.5)
            return AJ.frase("frases_furgon_ok", rng=azar)
        c["pruebas"] = list(c.get("pruebas") or []) + [tr("El intento de asaltar el furgón que traía las pruebas al juzgado.")]
        p.jus_apuntar(tr("ataque a un furgón policial"), AJ("golpe_puntos"))
        return AJ.frase("frases_furgon_mal", rng=azar)

    # ================================================================== menús
    def _hecho(self, m, fn):
        """Una opción que hace algo y dice lo que ha pasado; el menú se queda y se pone al día."""
        p = self.p

        def f():
            t = fn()
            if t:
                p.app.decir(t, True)
            if m[0] in p.app.pila:
                m[0].refrescar(False)
        return f

    def opciones_movil(self, Opcion_):
        p = self.p
        if getattr(p, "en_servidor", False):
            return contenido.opciones_fuera(p, "tratos_hampa", Opcion_, tr("Tratos sucios"))
        if not any(self.activo(k) for k in OPCIONES):
            return []
        return [Opcion_(tr("Tratos sucios: tu infiltrado en la comisaría, el abogado de la banda, el casino y los golpes a la policía"), self.menu,
                        ayuda=tr("Comprar a alguien de dentro de la comisaría, el abogado que saca a los tuyos, lo que le debes al dueño del casino y los "
                                 "golpes contra el almacén de pruebas o el furgón que las lleva al juzgado."))]

    def menu(self):
        p, m = self.p, [None]

        def ops():
            out = []
            if self.activo("topo"):
                t = self.topo()
                if t:
                    estado = tr("investigado por asuntos internos") if int(t.get("investiga", -1)) >= 0 else \
                        tr("cambiado de turno hasta el {dia}").format(dia=p.fecha_txt(int(t["turno"]))) if int(t.get("turno", -1)) >= p.dia else tr("de servicio")
                    out.append(Opcion(tr("Tu infiltrado en la comisaría: {n}, {estado}").format(n=t["n"], estado=estado), self.menu_topo,
                                      ayuda=tr("Lo que puede hacer por ti, cuánto se le nota y retirarlo.")))
                else:
                    out.append(Opcion(tr("Comprar a alguien de la comisaría: {euros}, y {sueldo} al día").format(euros=euros(AJ.entero("topo_precio")),
                                                                                                                 sueldo=euros(AJ.entero("topo_sueldo"))),
                                      self._hecho(m, self.captar_topo),
                                      ayuda=tr("Te avisa antes de las redadas y cuando empieza una persecución, para que la patrulla salga tarde. Cuanto más lo usas, "
                                               "más se le nota: lo cambian de turno y luego lo investigan, y si lo descubren te delata.")))
            if self.activo("abogado"):
                out += self._ops_abogado(m)
            if self.activo("casino") and self.casino().get("n"):
                c = self.casino()
                if c.get("favor"):
                    out.append(Opcion(tr("Lo que te pide {quien}").format(quien=self.quien()), self.menu_favor,
                                      ayuda=tr("Hacer el trabajo, entregarle a alguien de tu banda o negarte. Tienes hasta el {dia}.").format(dia=p.fecha_txt(int(c["favor"]["hasta"])))))
                if int(c.get("deuda", 0)) > 0:
                    out.append(Opcion(tr("Devolver el préstamo del casino: {euros}, antes del {dia}").format(euros=euros(int(c["deuda"])), dia=p.fecha_txt(int(c["deuda_hasta"]))),
                                      self._hecho(m, self.devolver), ayuda=tr("Del bolsillo y, si no llega, del banco. Si se pasa el día, vienen a cobrarlo sus hombres.")))
            if self.activo("golpes"):
                out.append(Opcion(tr("Asaltar el almacén de pruebas de la comisaría"), self.menu_golpe,
                                  ayuda=tr("Para que desaparezcan las pruebas que tienen de ti y lo que han apuntado. De noche y sin ruido, o por la fuerza con tu "
                                           "banda. Si sale mal, te buscan y se suma un cargo.")))
                if not self.furgon_motivo():
                    out.append(Opcion(tr("Emboscar el furgón que lleva tus pruebas al juzgado"), self._hecho(m, self.furgon),
                                      ayuda=tr("Las pruebas de tu causa van camino del juzgado. Si sale bien, se pierden; salga como salga, toda la policía te busca. "
                                               "Más o menos {pct} de cada 100 veces sale bien, y más con tu banda.").format(pct=AJ.entero("furgon_pct"))))
            out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m[0])))
            return out
        m[0] = Menu(p.app, tr("Tratos sucios"), ops)
        p.app.abrir(m[0])

    def _ops_abogado(self, m):
        a = self.abogado()
        out = []
        if a and int(a.get("debe", 0)) > 0:
            out.append(Opcion(tr("Pagar la minuta del abogado de la banda: {euros}, antes del {dia}").format(euros=euros(int(a["debe"])), dia=self.p.fecha_txt(int(a["hasta"]))),
                              self._hecho(m, self.pagar_abogado),
                              ayuda=tr("Del bolsillo y, si no llega, del banco. Si no la pagas a tiempo, la próxima vez que te detengan no vendrá.")))
        if a and a.get("contratado"):
            out.append(Opcion(tr("Despedir al abogado de la banda"), self._hecho(m, self.despedir_abogado),
                              ayuda=tr("Deja de venir cuando te detienen. Lo que le debes, se lo sigues debiendo.")))
        else:
            out.append(Opcion(tr("Contratar a un abogado para la banda"), self._hecho(m, self.contratar_abogado),
                              ayuda=tr("No cobra por estar: cobra cada vez que te saca, y cada vez más (la próxima, {euros}). Si te detienen, viene a la "
                                       "comisaría y sales antes y con menos multa; con el juicio y la cárcel, lo llamas ante el juez de guardia.").format(euros=euros(self.abogado_minuta()))))
        return out

    def menu_topo(self):
        p, m = self.p, [None]

        def ops():
            t = self.topo()
            if not t:
                return [Opcion(tr("Volver"), lambda: p.app.cerrar(m[0]))]
            out = [Opcion(tr("Cuánto se le nota: {n} de 100").format(n=int(float(t.get("sospecha", 0)))), lambda: None,
                          ayuda=tr("Sube cada vez que te ayuda y baja un poco cada día. Con {turno} lo cambian de turno unos días; con {inv}, asuntos internos "
                                   "lo investiga.").format(turno=AJ.entero("sospecha_turno"), inv=AJ.entero("sospecha_investiga")))]
            if self.topo_util() and p.j.banda:
                out.append(Opcion(tr("Preguntarle si hay un infiltrado en tu banda"), self._hecho(m, self.preguntar_infiltrado),
                                  ayuda=tr("Lo mira en los archivos. Se le nota mucho.")))
            if int(t.get("investiga", -1)) >= 0:
                out.append(Opcion(tr("Retirarlo a tiempo: {euros} para que se vaya sin hablar").format(euros=euros(AJ.entero("retirar_precio"))),
                                  self._hecho(m, self.retirar_topo),
                                  ayuda=tr("Se va de la ciudad y no dice nada. Si no lo retiras, cada día pueden descubrirlo, y entonces te delata para salvarse.")))
            else:
                out.append(Opcion(tr("Dejar de usarlo"), self._hecho(m, self.retirar_topo), ayuda=tr("Se acaba el trato y dejas de pagarle. Sin riesgo.")))
            out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m[0])))
            return out
        m[0] = Menu(p.app, lambda: tr("Tu infiltrado en la comisaría") + (": " + self.topo()["n"] if self.topo() else ""), ops)
        p.app.abrir(m[0])

    def menu_favor(self):
        p, m = self.p, [None]
        c = self.casino()

        def cerrar_y(fn):
            def f():
                t = fn()
                p.app.cerrar(m[0])
                if t:
                    p.app.decir(t, True)
            return f

        def entregar():
            def ops_e():
                lista = [Opcion(f.get("n", "?"), (lambda f=f: (p.app.cerrar(me), cerrar_y(lambda: self.entregar(f))())),
                                ayuda=tr("No vuelve. Los demás bajan su lealtad.")) for f in p.banda_fichas()]
                return lista + [Opcion(tr("Volver"), lambda: p.app.cerrar(me))]
            me = Menu(p.app, tr("¿A quién le entregas?"), ops_e)
            p.app.abrir(me)

        def ops():
            if not c.get("favor"):
                return [Opcion(tr("Volver"), lambda: p.app.cerrar(m[0]))]
            out = [Opcion(tr("Hacerlo: {trabajo}").format(trabajo=c["favor"]["trabajo"]), cerrar_y(self.hacer_trabajo),
                          ayuda=tr("Pasan unas horas. Puede que te busque la policía y te pesará en el ánimo, pero la calle te respetará más."))]
            if p.j.banda and p.banda_fichas():
                out.append(Opcion(tr("Entregarle a alguien de tu banda en su lugar"), entregar,
                                  ayuda=tr("Eliges a quién. Esa persona no vuelve, y los demás de tu banda te lo tendrán en cuenta.")))
            out.append(Opcion(tr("Negarte"), cerrar_y(self.negarte),
                              ayuda=tr("Se venga: avisa a la policía, te manda a sus hombres o te sube la deuda. Y en unos días no te recibe.")))
            return out
        m[0] = Menu(p.app, lambda: tr("Lo que te pide {quien}").format(quien=self.quien()), ops)
        p.app.abrir(m[0])

    def menu_golpe(self):
        p, m = self.p, [None]
        motivo = self.golpe_motivo()
        if motivo:
            p.app.son("error")
            return p.app.decir(motivo, True)

        def hacer(modo):
            def f():
                p.app.cerrar(m[0])
                p.app.decir(self.asaltar(modo), True)
            return f
        topo = tr(" Tu infiltrado te pasa el plano: más fácil, pero se le nota.") if self.topo_util() else ""
        m[0] = Menu(p.app, tr("El almacén de pruebas: cómo entráis"), [
            Opcion(tr("De noche y sin ruido: {pct} de cada 100").format(pct=int(self.golpe_pct("sigilo"))), hacer("sigilo"),
                   ayuda=tr("Si sale bien, nadie se entera. Si sale mal, toda la comisaría detrás de ti.") + topo),
            Opcion(tr("Por la fuerza, con tu banda: {pct} de cada 100").format(pct=int(self.golpe_pct("fuerza"))), hacer("fuerza"),
                   ayuda=tr("Sale bien más a menudo, cuanta más gente llevas, pero te buscan igual.") + topo),
            Opcion(tr("Volver"), lambda: p.app.cerrar(m[0]))])
        p.app.son("go_sospecha")
        p.app.abrir(m[0])

    def opciones_lugar(self, l):
        """En el casino: el despacho del dueño (oficios_jugados.con_lugar)."""
        if l is None or getattr(l, "tipo", "") != "casino" or not self.activo("casino"):
            return []
        return [Opcion(tr("Pedir una cita con quien manda en el casino"), lambda: self.menu_casino(l),
                       ayuda=tr("Lava tu dinero negro a lo grande o te presta para un golpe. Cada trato es un favor que te cobrará con algo que no quieres hacer, "
                                "y no es de fiar."))]

    def menu_casino(self, l, azar=_AZAR):
        p, c, m = self.p, self.casino(), [None]
        if int(c.get("veto", -1)) > p.dia:
            p.app.son("error")
            return p.app.decir(AJ.frase("frases_casino_veto", rng=azar, dia=p.fecha_txt(int(c["veto"]))), True)
        if self._pendiente() and c.get("lugar") not in (None, l.id):
            p.app.son("error")
            return p.app.decir(tr("Aquí no te recibe nadie: tus tratos son con {quien}, y hasta que no acabes con eso, nadie más se arriesga.").format(
                quien=self.quien()), True)
        if not self._pendiente() and c.get("lugar") != l.id:
            c.update(self._dueno(l, azar), lugar=l.id)

        def ops():
            out = []
            if c.get("favor"):
                out.append(Opcion(tr("Lo que te pide"), self.menu_favor, ayuda=tr("Hasta que no le devuelvas el favor, no hay más tratos.")))
            else:
                if p.blanqueo_activo():
                    for n in _cantidades("lavar_cantidades"):
                        out.append(Opcion(tr("Lavar {euros} de dinero negro").format(euros=euros(n)), self._hecho(m, lambda n=n: self.lavar(n)),
                                          ayuda=tr("Sin tope al día y se queda solo un {c} por ciento. Tienes {negro} sin justificar y llevas {dinero}. Te deberá un "
                                                   "favor.").format(c=AJ.entero("lavar_comision"), negro=euros(int(p.negro())), dinero=euros(p.j.dinero))))
                if int(c.get("deuda", 0)) <= 0:
                    for n in _cantidades("prestamo_cantidades"):
                        out.append(Opcion(tr("Pedirle prestados {euros} para un golpe").format(euros=euros(n)), self._hecho(m, lambda n=n: self.prestamo(n)),
                                          ayuda=tr("Devuelves un {i} por ciento más antes de {d} días; si no, vienen sus hombres. Y te deberá un favor.").format(
                                              i=AJ.entero("prestamo_interes"), d=AJ.entero("prestamo_plazo"))))
            if int(c.get("deuda", 0)) > 0:
                out.append(Opcion(tr("Devolverle el préstamo: {euros}").format(euros=euros(int(c["deuda"]))), self._hecho(m, self.devolver),
                                  ayuda=tr("Del bolsillo y, si no llega, del banco.")))
            out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m[0])))
            return out
        m[0] = Menu(p.app, lambda: _may(tr("El despacho de {quien}").format(quien=self.quien())), ops)
        p.son("ruleta", cat="interfaz", vol=0.4)
        p.app.abrir(m[0])
        p.app.decir(_may(AJ.frase("frases_casino_entrada", rng=azar, quien=self.quien())))


def opciones(lista_p, si_no):
    """Las cuatro opciones, para Opciones, La calle: gente, policía y bandas."""
    return [
        lista_p("infiltrado_comisaria", tr("Tu infiltrado en la comisaría"),
                {"normal": tr("normal"), "desconfiada": tr("con una policía desconfiada"), "confiada": tr("con una policía confiada"), "no": tr("no")},
                tr("Con normal, que es lo de serie, en el móvil, en Tratos sucios, puedes comprar a alguien de la comisaría y pagarle cada día: te avisa "
                   "antes de las redadas contra tus negocios y tu banda, retrasa la primera patrulla cuando empieza una persecución, te dice si hay un "
                   "infiltrado en tu banda y te pasa el plano del almacén de pruebas. Cada favor se le nota: lo cambian de turno unos días y luego "
                   "asuntos internos lo investiga. Entonces decides: retirarlo pagando o arriesgarte a que lo descubran y te delate. Con una policía "
                   "desconfiada se le nota antes; con una confiada, más tarde. Con no, no hay nadie dentro.")),
        lista_p("abogado_banda", tr("El abogado de la banda"), {"normal": tr("normal"), "exigente": tr("exigente, más caro y con menos plazo"), "no": tr("no")},
                tr("Con normal, que es lo de serie, si tienes banda puedes contratar en el móvil, en Tratos sucios, un abogado que viene cuando te "
                   "detienen: sales antes y con menos multa, y con el juicio y la cárcel te saca sin fianza y te defiende mejor que nadie. Cobra cada vez "
                   "más, y si no le pagas la minuta a tiempo, la próxima vez no viene. Con exigente, cobra la mitad más y da menos días para pagar. "
                   "Con no, no hay abogado de la banda.")),
        lista_p("tratos_casino", tr("Tratos con el dueño del casino"),
                {"normal": tr("normal"), "traicionero": tr("traicionero, te vende más a menudo"), "no": tr("no")},
                tr("Con normal, que es lo de serie, en el casino puedes pedir una cita con quien lo manda: lava tu dinero negro sin tope y con poca "
                   "comisión, o te presta para un golpe. Cada trato es un favor que te cobra días después: un trabajo sucio o que le entregues a "
                   "alguien de tu banda. Si te niegas, se venga; y aunque cumplas, a veces te vende a la policía. Con traicionero, te vende mucho "
                   "más a menudo. Con no, no te recibe.")),
        si_no("golpes_policia", tr("Golpes contra la policía: el almacén de pruebas y el furgón"),
              tr("Con sí, que es lo de serie, en el móvil, en Tratos sucios, puedes asaltar el almacén de pruebas de la comisaría para que desaparezcan "
                 "las pruebas y lo que tienen apuntado de ti, de noche y sin ruido o por la fuerza con tu banda; y, con el juicio y la cárcel, emboscar "
                 "el furgón que lleva al juzgado las pruebas de tu causa. Si sale mal, te buscan y se suma un cargo. Con no, nada de eso.")),
    ]
