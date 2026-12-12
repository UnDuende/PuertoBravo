"""La policía en los golpes (1.8.4, issue 90): en un atraco, lo primero de la policía es cogerte con vida; disparar a matar
queda para cuando la cosa se pone fea de verdad. Opción «La policía en los golpes» (Opciones, La calle: gente, policía y
bandas): intentan detenerte, que es lo de serie, o como antes (disparan hasta que caes). Y sus grados: la dureza de las
condenas y lo a menudo que llama el negociador.

Un golpe es un atraco a un banco, a un local con caja o a un proveedor, preparado con tu banda o no: desde que empieza
hasta que despistas a la policía o te cogen. Mientras dura:

- Detener primero. Si te quedas en el sitio, la policía lo rodea: un cerco de agentes a cubierto que no disparan, el
  megáfono que pide que salgas con las manos en alto y, a veces, el negociador, que te llama al móvil: salir con las
  manos en alto, soltar a los rehenes a cambio de menos condena, amenazarlos o negarte. Si te niegas hasta el final, o
  rompes el cerco, van a por ti: espray de pimienta de cerca, táser a pocos metros, pelotas de goma más lejos, el
  perro policía si vas a pie y las bandas de pinchos si huyes en un vehículo. En el suelo, te esposan.
- Caído, no muerto. Con la salud a cero no mueres: caes con heridas, te esposan, pasas por el hospital vigilado y
  acabas en comisaría.
- Un castigo más duro: te quitan el botín que llevas encima, todas las armas y el chaleco, el vehículo (el tuyo va al
  depósito de la policía, que se recupera pagando en cualquier comisaría), una multa grande y horas de calabozo; con
  «El juicio y la cárcel», un juicio por robo a mano armada. Los de tu banda que cogen contigo van detenidos y los de
  poca lealtad dan tu nombre (en el juicio, declaran contra ti).
- Disparar a matar sigue en otras situaciones: si disparas a los agentes, hieres o matas a uno, amenazas a los rehenes,
  usas explosivos o fuego, atacas con las manos arriba, atropellas a un agente o la búsqueda llega al nivel de la
  unidad especial. Desde ese momento, el golpe es como antes, y caer puede ser morir.
- Con la muerte permanente, un golpe que se tuerce acaba muchas veces en el hospital vigilado en lugar del testamento.

Rendirse (Mayúsculas H) vale también en un servidor con policía común: lo decide el servidor (servidor/policia.py), que
manda a sus agentes a esposarte y rompe la rendición si te mueves o atacas. Todo lo demás de este módulo es solo jugando
en solitario. Los números y las frases están en data/datos/policia_golpes.json y en el editor de mods
(editor/esquema_policia_golpes.py). Las penas son las del propio juego, no las de ningún país.
"""
import math
import random

from .i18n import tr
from .ajustes import Ajustes, quien_es
from . import golpes_comun as C

AJ = Ajustes("policia_golpes", {
    # el cerco y el negociador
    "asedio_radio": 35, "asedio_salir": 60, "asedio_llegada": 80, "perimetro_m": 22, "megafono_cada": 16,
    "negociador_min": 6, "negociador_max": 14, "negociador_vuelve": 25, "negociador_veces": 3,
    "negociador_siempre": 100, "negociador_a_veces": 60, "negociador_pocas": 25,
    "rehenes_min": 1, "rehenes_max": 4,
    # los medios para detenerte
    "espray_alcance": 3, "espray_cada": 4, "espray_punteria": 75, "espray_dano": 3, "espray_seg": 6, "espray_frena": 50, "espray_fallo": 50,
    "taser_alcance": 7, "taser_cada": 4, "taser_punteria": 65, "taser_dano": 6, "taser_seg": 4,
    "pelotas_alcance": 30, "pelotas_cada": 1.6, "pelotas_punteria": 42, "pelotas_dano": 9, "pelotas_frena": 60, "pelotas_frena_seg": 1.5,
    "esposar_seg": 1.2, "perro_cada": 35, "pinchos_cada": 25,
    # cuándo disparan a matar
    "nivel_letal": 5,
    # caer y el castigo
    "custodia_salud": 35, "hospital_horas": 18, "permanente_salvar": 60,
    "multa_base": 1500, "multa_nivel": 600, "multa_pct": 25, "calabozo_horas": 24, "calabozo_nivel": 12,
    "robo_dias": 12, "banda_dias": 6, "rehenes_dias": 8, "agente_dias": 8, "fianza_pct": 200,
    "atenuante_entrega": 25, "atenuante_rehenes": 20,
    "dureza_blandas": 60, "dureza_duras": 150,
    "deposito_dias": 3, "deposito_precio": 400, "banda_radio": 40,
}, {
    "misiones_golpe": ["atraco_local", "atraco_banco", "asalto_proveedor"],
    "misiones_sin_rehenes": ["asalto_proveedor"],
    "misiones_sin_caida": ["asalto_proveedor"],
    "delitos_letales": [tr("uso de explosivos"), tr("tus aliados disparan a la policía"), tr("incendio en un laboratorio")],
    # el cerco
    "frases_cerco": [tr("Sirenas que se paran, portazos y botas que corren: la policía rodea {lugar}. Agentes a cubierto detrás de las patrullas, a unos metros. No disparan: quieren que salgas."),
                     tr("La policía cierra la calle delante de {lugar}: patrullas cruzadas y agentes con chaleco a cubierto. Nadie dispara. Te tienen rodead[o|a].")],
    "frases_rehenes": [tr("Dentro siguen {rehenes}, en el suelo."), tr("Contigo quedan {rehenes}, con las manos en la cabeza.")],
    "frases_megafono": [tr("Aquí la policía. El edificio está rodeado. Salga con las manos en alto y nadie saldrá herido."),
                        tr("No tiene salida. Deje el arma en el suelo y salga despacio, con las manos donde podamos verlas."),
                        tr("Piense en la gente que tiene ahí dentro. Salga con las manos en alto."),
                        tr("Le habla la policía. Todavía puede acabar bien: salga con las manos en alto.")],
    "frases_rompes_cerco": [tr("Rompes el cerco. Por la radio se oye: «¡Se escapa! ¡A por ese objetivo, sin fuego real!». Vienen a por ti con todo lo que no mata."),
                            tr("Te sales del cerco. Los agentes dejan sus coberturas y van a por ti: te quieren coger con vida.")],
    "frases_asalto": [tr("Se acabó la paciencia. Por la radio: «Adelante, entramos». Los agentes avanzan con escudos, táseres y pelotas de goma."),
                      tr("El negociador ya no llama. Los agentes rompen el cerco y vienen a por ti, sin fuego real.")],
    # el negociador
    "frases_negociador": [tr("Suena tu móvil. Una voz tranquila: «Soy {negociador}, de la policía. Nadie tiene que salir herido hoy. Hablemos»."),
                          tr("Te llama un número oculto. «Me llamo {negociador} y estoy aquí fuera para ayudarte a salir de esta. ¿Me escuchas?»")],
    "frases_negociador_vuelve": [tr("El móvil otra vez. {negociador}: «Sigo aquí. Esto todavía puede acabar bien»."),
                                 tr("Vuelve a llamar {negociador}: «Se nos acaba el tiempo. Ayúdame a ayudarte»."),
                                 tr("{negociador}, otra vez: «Aquí fuera hay gente que quiere entrar. Prefiero que salgas tú»."),],
    "frases_negociador_tuya": [tr("Llamas al número que ha dejado la policía. Contesta {negociador}: «Me alegro de que llames. Te escucho»."),
                               tr("Marcas el número de la policía. {negociador} contesta al primer tono: «Hablemos»."),],
    "frases_rehenes_sueltos": [tr("Abres la puerta y dejas salir a {rehenes}. Salen corriendo hacia las patrullas. {negociador}: «Has hecho bien. El juez lo sabrá. Ahora te toca a ti»."),
                               tr("Sueltas a {rehenes}. Se oyen sus pasos hacia el cordón policial. {negociador}: «Gracias. Eso cuenta, te doy mi palabra. Ahora sal tú»."),],
    "frases_amenaza": [tr("Gritas al teléfono que si alguien entra, los rehenes lo pagan. Se hace un silencio. Por la radio: «Cambio de situación: autorizado el fuego real»."),
                       tr("Amenazas a los rehenes. {negociador} cuelga sin decir nada. Fuera, alguien da la orden: ahora sí disparan a matar.")],
    "frases_negarte": [tr("Cuelgas. Por el megáfono: «Le volveremos a llamar»."), tr("Le dices que no. {negociador}: «Piénsalo. Vuelvo a llamarte en un rato»."),],
    "frases_sales": [tr("Dejas el arma en el suelo y sales despacio, con las manos en alto. Te tiran al suelo, te esposan y te sacan entre dos agentes. Nadie dispara."),
                     tr("Sales con las manos en alto. «¡Al suelo! ¡Despacio!». Una rodilla en la espalda, las esposas y, por fin, se acabó.")],
    # los medios para detenerte
    "frases_espray": [tr("¡Espray de pimienta en la cara! Te arden los ojos: casi no ves y vas más despacio."), tr("Un chorro de pimienta te da de lleno. Lloras, toses y apenas ves dónde apuntas.")],
    "frases_taser": [tr("¡Táser! Las descargas te tiran al suelo: no puedes moverte."), tr("Los dardos del táser se te clavan y caes temblando, sin poder moverte.")],
    "frases_taser_falla": [tr("El chasquido de un táser a tu lado: ha fallado."), tr("Un táser restalla junto a ti. Por poco.")],
    "frases_pelotas": [tr("¡Una pelota de goma te da en el cuerpo! Duele y te frena."), tr("Te alcanza una pelota de goma. Te falta el aire un momento.")],
    "frases_cegado": [tr("Te lloran los ojos: no ves a quién apuntas."), tr("Con la pimienta en los ojos, no aciertas a apuntar.")],
    "frases_aturdido": [tr("Las descargas no te dejan mover los brazos."), tr("Todavía tiemblas por el táser: no puedes atacar.")],
    # cuándo disparan a matar
    "frases_letal": [tr("{motivo} La policía cambia de actitud: ahora disparan a matar."), tr("{motivo} Por la radio: «Autorizado el fuego real». Ya no te quieren coger con vida.")],
    "motivo_disparas": [tr("Has abierto fuego contra los agentes.")],
    "motivo_herido": [tr("Has herido a un agente.")],
    "motivo_muerto": [tr("Has matado a un agente.")],
    "motivo_rehenes": [tr("Has amenazado a los rehenes.")],
    "motivo_explosivos": [tr("Has usado explosivos o fuego.")],
    "motivo_rendicion": [tr("Has atacado con las manos arriba.")],
    "motivo_atropello": [tr("Has atropellado a un agente.")],
    "motivo_especial": [tr("Ha llegado la unidad especial.")],
    "motivo_delito": [tr("Lo que has hecho ({delito}) no tiene vuelta atrás.")],
    # caer, la detención y el castigo
    "frases_caido": [tr("Caes al suelo, herid[o|a]. Un agente te pisa la mano del arma, otro te esposa: «Tranquil[o|a], ya está. Una ambulancia, ¡rápido!»."),
                     tr("Las piernas no te sostienen y caes. Antes de perder el sentido notas las esposas y una voz: «Respira. Te vas a poner bien»."),],
    "frases_caido_grave": [tr("Una bala te tumba. Cuando todo se vuelve negro, alguien grita: «¡Está viv[o|a]! ¡Un sanitario!». No era tu día de morir."),],
    "frases_hospital": [tr("Despiertas en {hospital} con una vía en el brazo y una mano esposada a la cama. Un agente hace guardia en la puerta. A las {horas} horas te dan el alta y te llevan directamente a comisaría."),],
    "frases_detenido": [tr("Te llevan a {comisaria} por el golpe de {lugar}."), tr("Acabas en {comisaria}, acusad[o|a] por lo de {lugar}.")],
    "frases_banda_presa": [tr("Contigo cogen a {nombres}: van detenidos."), tr("A {nombres} también les cae: los esposan contigo.")],
    "frases_delata": [tr("{nombres} no aguanta el interrogatorio y da tu nombre: declarará contra ti."), tr("{nombres} canta para salvarse. La policía lo sabe todo de ti.")],
    "frases_no_delata": [tr("{nombres} no dice ni una palabra en el interrogatorio."), tr("{nombres} se come el marrón sin dar tu nombre.")],
    "frases_deposito": [tr("{vehiculo} se queda en el depósito de la policía. Se recupera en cualquier comisaría desde el día {dia}, pagando {precio}."),],
    "frases_veh_requisado": [tr("El vehículo que usabas, {vehiculo}, se lo queda la policía."),],
    "frases_sin_juicio": [tr("Sales {horas} horas después, con una multa de {multa}, sin el botín, sin armas y con un robo a mano armada en tus antecedentes."),],
    "frases_con_juicio": [tr("Esta vez no hay multa en comisaría: es un robo a mano armada y lo verá el juez."),],
    "cargo_robo": [tr("robo a mano armada en {lugar}")],
    "cargo_banda": [tr("formar parte de una banda organizada, con {n} cómplices detenidos")],
    "cargo_rehenes": [tr("amenazar a rehenes")],
    "cargo_agente": [tr("agresión a agentes de la policía")],
    "prueba_robo": [tr("Las grabaciones de las cámaras de {lugar} y el atestado de los agentes que te detuvieron.")],
    "prueba_delator": [tr("La declaración de {n}, detenido contigo, que te señala como quien dirigía el golpe.")],
    "atenuante_entrega": [tr(", con la atenuante de haberte entregado")],
    "atenuante_rehenes": [tr(", con la atenuante de haber soltado a los rehenes")],
})

# los grados de las opciones: el valor de cada uno, sacado de los datos
NEGOCIADOR = {"siempre": "negociador_siempre", "a_veces": "negociador_a_veces", "pocas": "negociador_pocas"}
DUREZA = {"blandas": "dureza_blandas", "duras": "dureza_duras"}


def _cfg(p, k):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        from . import config
        return config.POR_DEFECTO.get(k)


def activo(p):
    """¿La policía intenta detenerte en los golpes? Con la opción, con policía y solo jugando en solitario."""
    return _cfg(p, "policia_golpes") == "detener" and not _cfg(p, "sin_policia") and not getattr(p, "en_servidor", False)


def dureza(p):
    """Lo que pesa el castigo: 1 con condenas normales; menos con blandas y más con duras."""
    k = DUREZA.get(_cfg(p, "golpes_condenas"))
    return AJ(k) / 100.0 if k else 1.0


def prob_negociador(p):
    k = NEGOCIADOR.get(_cfg(p, "golpes_negociador"))
    return AJ(k) if k else 0.0


def euros(n):
    return C.euros(n)


def rehenes_txt(n):
    return tr("una persona") if n == 1 else tr("{n} personas").format(n=n)


def nombres_txt(fichas):
    return C.lista_txt([f["n"] for f in fichas])


def estado(p):
    """Lo que se guarda con la partida: los vehículos en el depósito de la policía."""
    return C.estado(p, "policia_golpes", deposito=list)


class PoliciaGolpes:
    """Mixin de Partida. Va el primero de la lista: lo suyo se mira antes que lo de siempre y, si no toca, sigue lo de siempre."""

    # ------------------------------------------------------------------ el golpe en marcha
    def _pd_mision_golpe(self):
        ms = getattr(self, "mision", None)
        return bool(ms) and ms["def"].get("id") in AJ.lista("misiones_golpe")

    def pd_estado(self):
        """El golpe en marcha, o None. Dura mientras sigue la misión del atraco o te busca la policía por él."""
        pd = getattr(self, "_pd", None)
        if pd is None and self._pd_mision_golpe():
            pd = self._pd_empezar(self.lug(self.mision["def"].get("lugar")))
        if pd is not None and not self._pd_mision_golpe() and self.j.puntos_busqueda <= 0 and self.j.estrellas == 0:
            self._pd = pd = None
        return pd

    def pd_olvidar(self):
        """Vuelves a una misión fallida: el golpe de antes (el cerco, si ya disparaban a matar) no sigue. Si la misión es
        un golpe, empieza otro desde cero al jugarla."""
        self._pd = None

    def pd_en_golpe(self):
        return self.pd_estado() is not None

    def pd_activo(self):
        """En un golpe, con la opción, y sin que nada haya hecho a la policía disparar a matar."""
        if not activo(self):
            return False
        pd = self.pd_estado()
        return pd is not None and not pd["letal"]

    def _pd_empezar(self, l, botin_mano=0):
        mid = self.mision["def"].get("id") if getattr(self, "mision", None) else ""
        n = 0 if mid in AJ.lista("misiones_sin_rehenes") else random.randint(*sorted((AJ.entero("rehenes_min"), AJ.entero("rehenes_max"))))
        g = random.choice("hm")
        from . import gente as G
        self._pd = {"lugar": l, "mision": mid, "botin_mano": int(botin_mano), "letal": None, "rehenes": max(0, n), "rehenes_libres": False,
                    "amenazados": False, "agente": False, "atenuantes": [], "asedio": None, "t0": self.t, "t_perro": self.t + AJ("perro_cada") * 0.5,
                    "t_pinchos": self.t + AJ("pinchos_cada") * 0.5, "dicho_letal": False,
                    "negociador": f"{random.choice(G.nombres(g))} {random.choice(G.lista('apellidos'))}"}
        return self._pd

    def atracar_local(self, l, golpe=None):
        antes = self.j.dinero
        ok = super().atracar_local(l, golpe)
        if ok:
            self._pd_empezar(l, botin_mano=max(0, self.j.dinero - antes))      # sin guardia, el botín ya va en tu bolsillo
        return ok

    def empezar_atraco_banco(self, l, golpe=None):
        r = super().empezar_atraco_banco(l, golpe)
        if self._pd_mision_golpe():
            self._pd_empezar(l)
        return r

    def asaltar_proveedor(self, l, golpe=None):
        ok = super().asaltar_proveedor(l, golpe)
        if ok:
            self._pd_empezar(l)
        return ok

    # ------------------------------------------------------------------ cuándo disparan a matar
    def pd_escalar(self, motivo, **huecos):
        """Algo ha hecho que la policía dispare a matar: desde ahora, el golpe es como antes."""
        pd = self.pd_estado()
        if pd is None or pd["letal"]:
            return False
        pd["letal"] = motivo
        a = pd.get("asedio")
        if a:
            a["asalto"] = True
        if activo(self):
            self.son("estrella_sube", cat="interfaz")
            self.decir(quien_es(AJ.frase("frases_letal", motivo=AJ.frase("motivo_" + motivo, **huecos))))
        self.j.stats["golpes_letales"] = self.j.stats.get("golpes_letales", 0) + 1
        return True

    def danar_persona(self, p, dano, atropello=False):
        agente = p.tipo == "policia" and not p.muerto and dano > 0
        super().danar_persona(p, dano, atropello)
        if agente and self.pd_en_golpe():
            self.pd_estado()["agente"] = True
            self.pd_escalar("atropello" if atropello else "muerto" if p.muerto else "herido")

    def _estallar(self, e):
        if self.pd_en_golpe() and (self.j.estrellas > 0 or self._agentes_cerca(120)):
            self.pd_escalar("explosivos")
        return super()._estallar(e)

    def delito(self, puntos, texto=None, siempre=False, tope=None, denuncia=False):
        if texto and self.pd_en_golpe() and texto in [tr(x) for x in AJ.lista("delitos_letales")] and (self.j.estrellas > 0 or self._agentes_cerca(120)):
            self.pd_escalar("delito", delito=texto)
        return super().delito(puntos, texto, siempre, tope, denuncia)

    def atacar(self):
        if self.pd_en_golpe() and activo(self) and not self.transicion:
            if self.t < getattr(self, "pd_t_aturdido", -99.0):
                self.j.t_ataque = 0.5
                self.decir(AJ.frase("frases_aturdido"), True)
                return
            if self.t < getattr(self, "pd_t_cegado", -99.0) and random.random() * 100 < AJ("espray_fallo"):
                self.j.t_ataque = 0.5
                self.decir(AJ.frase("frases_cegado"), True)
                return
            if self.rendido:
                self.pd_escalar("rendicion")
        antes = self.j.t_ataque
        super().atacar()
        o = self.objetivo
        if (o is not None and getattr(o, "tipo", "") == "policia" and self.j.t_ataque != antes and self.arma()["tipo"] in ("fuego", "explosivo")
                and self.pd_en_golpe()):
            self.pd_escalar("disparas")
        if getattr(self, "pd_sv_rendido", False):              # en un servidor: atacar con las manos arriba la rompe
            self.pd_sv_rendido = False
            self.red.enviar({"t": "po_manos_abajo", "ataque": True})

    # ------------------------------------------------------------------ cada fotograma
    def actualizar_calle(self, dt):
        super().actualizar_calle(dt)
        self.pd_actualizar(dt)

    def pd_actualizar(self, dt):
        pd = self.pd_estado()
        if pd is None or not activo(self) or self.transicion:
            return
        j = self.j
        if not pd["letal"] and self.cfg["unidades_especiales"] and j.estrellas >= AJ("nivel_letal"):
            self.pd_escalar("especial")
        if pd["letal"]:
            return
        self._pd_asedio(pd, dt)
        if j.estrellas <= 0 or not self.pol_local():
            return
        a = pd.get("asedio")
        if a and not a["asalto"]:
            return
        # el perro y los pinchos salen antes que en una persecución cualquiera
        if self.cfg["perros_policia"] and not j.veh and self.pol_perro is None and self._pol_ciudad("perros") and not self.nadando and AJ("perro_cada") > 0 \
                and self.t >= pd["t_perro"]:
            pd["t_perro"] = self.t + AJ("perro_cada")
            self.pol_soltar_perro()
        if self.cfg["controles_pinchos"] and self.pol_pinchos is None and self._pol_ciudad("controles") and self._pol_coche() and abs(j.veh.vel) > 5 \
                and AJ("pinchos_cada") > 0 and self.t >= pd["t_pinchos"]:
            pd["t_pinchos"] = self.t + AJ("pinchos_cada")
            self.pol_tirar_pinchos()

    def _pd_asedio(self, pd, dt):
        """El cerco: si sigues en el sitio cuando llega la policía, lo rodean y no disparan; el megáfono y el negociador."""
        l = pd["lugar"]
        j = self.j
        if l is None or getattr(l, "mapa", None) != self.mundo.id:
            return
        x, y = self.pos()
        d = math.hypot(l.x - x, l.y - y)
        a = pd.get("asedio")
        if a is None:
            if j.veh is None and j.estrellas > 0 and d < AJ("asedio_radio") and self._agentes_cerca(AJ("asedio_llegada")):
                self.pd_empezar_asedio(pd)
            return
        if a["asalto"]:
            return
        if d > AJ("asedio_salir") or j.veh is not None:
            a["asalto"] = True
            self.son("emisora", cat="interfaz", vol=0.6)
            self.decir(quien_es(AJ.frase("frases_rompes_cerco")))
            return
        a["t_meg"] -= dt
        if a["t_meg"] <= 0:
            a["t_meg"] = AJ("megafono_cada") * random.uniform(0.8, 1.25)
            ag = min((p for p in self.personas if p.tipo == "policia" and not p.muerto), key=lambda p: p.dist(x, y), default=None)
            self.son("megafono", xy=(ag.x, ag.y) if ag else (l.x, l.y), ref=12, maxd=200)
            self.decir(tr("Por el megáfono: ") + AJ.frase("frases_megafono"))
        if a["neg"] is not None and self.t >= a["neg"] and self.app.pila[-1] is self:
            a["neg"] = None
            if a["veces"] >= AJ.entero("negociador_veces"):
                self._pd_asalto(pd)
            else:
                self.pd_negociador()

    def pd_empezar_asedio(self, pd):
        a = pd["asedio"] = {"t_meg": 3.0, "neg": None, "veces": 0, "asalto": False}
        if random.random() * 100 < prob_negociador(self):
            a["neg"] = self.t + random.uniform(*sorted((AJ("negociador_min"), AJ("negociador_max"))))
        self.son("pd_cerco", cat="interfaz")
        texto = AJ.frase("frases_cerco", lugar=self.nombre_lugar(pd["lugar"]))
        if pd["rehenes"] and not pd["rehenes_libres"]:
            texto += " " + AJ.frase("frases_rehenes", rehenes=rehenes_txt(pd["rehenes"]))
        texto += " " + tr("Mayúsculas H para rendirte.") + (tr(" Desde el móvil puedes llamar al negociador.") if a["neg"] is not None else "")
        self.decir(quien_es(texto), True)
        self.j.stats["golpes_cercos"] = self.j.stats.get("golpes_cercos", 0) + 1
        return a

    def _pd_asalto(self, pd):
        a = pd.get("asedio")
        if a is None or a["asalto"]:
            return
        a["asalto"] = True
        self.son("pd_cerco", cat="interfaz", vol=0.7)
        self.decir(AJ.frase("frases_asalto", negociador=pd["negociador"]))

    # ------------------------------------------------------------------ el negociador
    def pd_puede_negociar(self):
        pd = self.pd_estado() if activo(self) else None
        a = pd.get("asedio") if pd else None
        return bool(a) and not a["asalto"] and not pd["letal"]

    def pd_negociador(self, tuya=False):
        """Te llama el negociador (o le llamas tú): salir, soltar a los rehenes, amenazarlos o negarte."""
        from .menus import Menu, Opcion
        if not self.pd_puede_negociar():
            if tuya:
                self.app.son("error")
                self.decir(tr("Ahora no hay nadie de la policía con quien negociar."), True)
            return None
        pd = self.pd_estado()
        a = pd["asedio"]
        a["veces"] += 1
        a["neg"] = self.t + AJ("negociador_vuelve")                # si cuelgas sin decir nada, vuelve a llamar
        self.j.stats["golpes_negociaciones"] = self.j.stats.get("golpes_negociaciones", 0) + 1
        self.son("movil", cat="interfaz")
        clave = "frases_negociador_tuya" if tuya else "frases_negociador" if a["veces"] == 1 else "frases_negociador_vuelve"
        titulo = quien_es(AJ.frase(clave, negociador=pd["negociador"]))
        m = None
        ops = []

        def cerrar():
            if m in self.app.pila:
                self.app.cerrar(m)

        def salir():
            cerrar()
            self.pd_entregarse()

        def soltar():
            cerrar()
            pd["rehenes_libres"] = True
            if "rehenes" not in pd["atenuantes"]:
                pd["atenuantes"].append("rehenes")
            a["neg"] = self.t + 3.0
            self.son("puerta_salir", cat="interfaz", vol=0.6)
            self.decir(AJ.frase("frases_rehenes_sueltos", rehenes=rehenes_txt(pd["rehenes"]), negociador=pd["negociador"]), True)

        def amenazar():
            cerrar()
            pd["amenazados"] = True
            self.son("grito", vol=0.8)
            self.decir(AJ.frase("frases_amenaza", negociador=pd["negociador"]), True)
            self.pd_escalar("rehenes")

        def negarte():
            cerrar()
            if a["veces"] >= AJ.entero("negociador_veces"):
                a["neg"] = None
                self.decir(AJ.frase("frases_negarte", negociador=pd["negociador"]), True)
                self._pd_asalto(pd)
                return
            self.decir(AJ.frase("frases_negarte", negociador=pd["negociador"]), True)

        ops.append(Opcion(tr("Salir con las manos en alto"), salir,
                          ayuda=tr("Te entregas: dejas el arma y sales. Nadie dispara. Te detienen, pero el juez tendrá en cuenta que te has entregado.")))
        if pd["rehenes"] and not pd["rehenes_libres"]:
            ops.append(Opcion(tr("Negociar: soltar a los rehenes a cambio de menos condena"), soltar,
                              ayuda=tr("Dejas salir a {rehenes}. No te detienen todavía, pero la condena será más corta. Luego el negociador vuelve a llamar.").format(rehenes=rehenes_txt(pd["rehenes"]))))
            ops.append(Opcion(tr("Amenazar a los rehenes"), amenazar,
                              ayuda=tr("La policía deja de intentar cogerte con vida: desde ese momento disparan a matar, y en el juicio pesará.")))
        quedan = AJ.entero("negociador_veces") - a["veces"]
        ops.append(Opcion(tr("Negarte y colgar"), negarte,
                          ayuda=(tr("El negociador volverá a llamar.") if quedan > 0 else tr("Era su última llamada: después, entran a por ti, con táseres y pelotas de goma."))
                          + tr(" Escape también cuelga.")))
        m = Menu(self.app, titulo, ops, intro=tr("Flechas para elegir qué le dices, Intro para decirlo. F1 explica cada respuesta."))
        self.app.abrir(m)
        return m

    def pd_entregarse(self):
        pd = self.pd_estado()
        if pd is None:
            return
        if "entrega" not in pd["atenuantes"]:
            pd["atenuantes"].append("entrega")
        self.son("levantarse")
        self.pd_detener_golpe("entrega", previo=quien_es(AJ.frase("frases_sales")))

    # ------------------------------------------------------------------ los agentes: cogerte con vida
    def pd_agente(self, p, d, dt):
        """Lo que hace un agente a pie de los tuyos en un golpe. None: lo de siempre (disparar). True: ya se ha movido.
        «fin»: te ha detenido."""
        if not self.pd_activo() or getattr(p, "po_id", None) is not None:
            return None
        pd = self.pd_estado()
        j = self.j
        px, py = self.pos()
        a = pd.get("asedio")
        if a and not a["asalto"]:                                # el cerco: se quedan a cubierto, a unos metros, y no disparan
            m = AJ("perimetro_m")
            if d > m:
                self._pd_andar(p, px, py, d, dt)
            elif d < m - 1 and d > 0.01:                         # demasiado cerca: retroceden a cubierto, hasta el cordón
                k = m / d
                self._andar_hacia(p, px + (p.x - px) * k, py + (p.y - py) * k, 3.0, dt)
            return True
        if d > 1.8:
            self._pd_andar(p, px, py, d, dt)
        if j.veh is not None:                                    # en un vehículo: los pinchos; parado, te sacan y te esposan
            if d < 3.0 and abs(j.veh.vel) < 1.5:
                p.t_arresto += dt
                if p.t_arresto > 1.6:
                    self.pd_detener_golpe("detenido")
                    return "fin"
            else:
                p.t_arresto = 0.0
            return True
        en_suelo = self.t < getattr(self, "pd_t_aturdido", -99.0) or self.t < self.pol_t_derribado
        if d < 3.0 and en_suelo:
            p.t_arresto += dt
            if p.t_arresto > AJ("esposar_seg"):
                self.pd_detener_golpe("reducido")
                return "fin"
            return True
        if d >= 3.0:
            p.t_arresto = 0.0
        p.t_disparo -= dt
        if p.t_disparo > 0:
            return True
        cubre = 0.45 if j.agachado else 1.0
        if getattr(self, "cubierto", None):
            cubre *= 0.5
        if d <= AJ("espray_alcance") and self.t >= getattr(self, "pd_t_cegado", -99.0):
            p.t_disparo = AJ("espray_cada") + random.uniform(0, 0.5)
            self.son("espray", xy=(p.x, p.y), ref=4, vol=0.8)
            if random.random() * 100 < AJ("espray_punteria") * cubre:
                self.pd_t_cegado = self.pd_t_frenado = self.t + AJ("espray_seg")
                self.pd_frena = AJ("espray_frena")
                self.decir(AJ.frase("frases_espray"))
                self.danar_jugador(AJ("espray_dano"), (p.x, p.y))
        elif d <= AJ("taser_alcance") and not en_suelo:
            p.t_disparo = AJ("taser_cada") + random.uniform(0, 0.5)
            self.son("pd_taser", xy=(p.x, p.y), ref=5, maxd=40)
            if random.random() * 100 < AJ("taser_punteria") * cubre:
                self.pd_t_aturdido = self.t + AJ("taser_seg")
                self.j.stats["golpes_taser"] = self.j.stats.get("golpes_taser", 0) + 1
                self.decir(AJ.frase("frases_taser"))
                self.danar_jugador(AJ("taser_dano"), (p.x, p.y))
            else:
                self.decir(AJ.frase("frases_taser_falla"))
        elif d <= AJ("pelotas_alcance"):
            p.t_disparo = AJ("pelotas_cada") + random.uniform(0, 0.6)
            self.son("pd_pelota_goma", xy=(p.x, p.y), ref=10, maxd=160)
            prob = AJ("pelotas_punteria") / 100.0 * (1.0 - 0.5 * d / max(1.0, AJ("pelotas_alcance"))) * cubre
            if random.random() < prob:
                self.pd_t_frenado = self.t + AJ("pelotas_frena_seg")
                self.pd_frena = AJ("pelotas_frena")
                if self.t - getattr(self, "_pd_t_dicho_pelota", -99.0) > 6:
                    self._pd_t_dicho_pelota = self.t
                    self.decir(AJ.frase("frases_pelotas"))
                self.danar_jugador(AJ("pelotas_dano"), (p.x, p.y))
            else:
                self.son("bala_silbido", pan=random.uniform(-0.9, 0.9), vol=0.35, tono=0.7)
        else:
            p.t_disparo = 0.6
        return "fin" if self.transicion else True

    def _pd_andar(self, p, px, py, d, dt):
        self._andar_hacia(p, px, py, 3.7, dt)
        p.t_paso -= dt
        if p.t_paso <= 0 and d < 30:
            p.t_paso = 0.33
            self.son("paso_npc", xy=(p.x, p.y), ref=3, maxd=30, vol=0.9, tono=0.85)

    def pol_factor_pie(self):
        f = super().pol_factor_pie()
        if self.t < getattr(self, "pd_t_aturdido", -99.0):
            return 0.0
        if self.t < getattr(self, "pd_t_frenado", -99.0):
            f = min(f, max(0.05, getattr(self, "pd_frena", 60) / 100.0))
        return f

    # ------------------------------------------------------------------ caído, no muerto
    def morir(self):
        if self.sis.suenos_noche.interceptar("muerte"):         # soñando en el mundo: te despiertas (suenos_noche.py)
            return None
        if self.sis.marli.salvar_de_la_muerte():                 # La Protección de Última Hora de Marli: una vez, muy mal herido (marli.py)
            return None
        if not self.transicion:
            pd = self.pd_estado()
            if pd is not None and activo(self):
                sin_caida = pd["mision"] in AJ.lista("misiones_sin_caida") and self.j.estrellas == 0
                if not pd["letal"] and not sin_caida:
                    return self.pd_caer()
                from . import vida_sigue
                if vida_sigue.muerte_permanente(self) and random.random() * 100 < AJ("permanente_salvar"):
                    return self.pd_caer(grave=True)              # con la muerte permanente, muchas veces no era tu día
        return super().morir()

    def pd_caer(self, grave=False):
        j = self.j
        self.son("dolor", vol=0.9)
        j.salud = max(1.0, j.salud_max * AJ("custodia_salud") / 100.0)
        j.lesion = {}
        j.efectos = []
        j.stats["golpes_caido"] = j.stats.get("golpes_caido", 0) + 1
        texto = AJ.frase("frases_caido_grave" if grave else "frases_caido")
        return self.pd_detener_golpe("caido", previo=quien_es(texto))

    # ------------------------------------------------------------------ la detención
    def detener(self, sin_trato=False, rendicion=False):
        if self.sis.suenos_noche.interceptar("detencion"):      # soñando, las esposas te despiertan
            return None
        if not self.transicion and self.pd_en_golpe() and activo(self) and not self.truco_no_detienen():
            pd = self.pd_estado()
            if rendicion and "entrega" not in pd["atenuantes"]:
                pd["atenuantes"].append("entrega")
            return self.pd_detener_golpe("rendicion" if rendicion else "detenido")
        return super().detener(sin_trato, rendicion)

    def _pd_banda_presa(self):
        """Los de tu banda que están a tu lado cuando te cogen: van detenidos, y los de poca lealtad dan tu nombre."""
        from . import golpes as GO
        x, y = self.pos()
        presos, delatores = [], []
        g = getattr(self, "golpe", None)
        for e, f in self.banda_ligar():
            if e.muerto or e.dist(x, y) > AJ("banda_radio"):
                continue
            if g:
                for r in g["papeles"].values():
                    if r["ficha"]["id"] == f["id"]:
                        r["fuera"] = True
                if f["n"] not in g["detenidos"]:
                    g["detenidos"].append(f["n"])
            if e in self.personas:
                self.personas.remove(e)
            self.j.stats["banda_detenidos"] = self.j.stats.get("banda_detenidos", 0) + 1
            if f.get("lealtad", 50) < GO.AJ("delata_lealtad"):
                delatores.append(dict(f))
                self.j.stats["banda_delaciones"] = self.j.stats.get("banda_delaciones", 0) + 1
                self.banda_echar(f["id"], callar=True)
            else:
                presos.append(dict(f))
                if not self.det_detener(f, "golpe"):             # sin la opción de los detenidos de la banda, lo pierdes
                    self.banda_echar(f["id"], callar=True)
        return presos, delatores

    def _pd_requisar_vehiculo(self, v):
        """El vehículo del golpe: el tuyo va al depósito; uno robado o de la banda, se lo quedan."""
        if v is None or v.muerto or v not in self.vehiculos:
            return ""
        nombre = v.nombre
        if getattr(self, "ultimo_veh", None) is v:
            self.ultimo_veh = None
        if self.es_mio(v):
            ficha = self._ficha_garaje(v)
            precio = int(round(AJ("deposito_precio") * dureza(self) / 10.0) * 10)
            dia = self.dia + AJ.entero("deposito_dias")
            estado(self)["deposito"].append({"ficha": ficha, "nombre": nombre, "dia": dia, "precio": precio})
            self.quitar_vehiculo(v)
            return AJ.frase("frases_deposito", vehiculo=nombre, dia=dia, precio=euros(precio))
        self.quitar_vehiculo(v)
        return AJ.frase("frases_veh_requisado", vehiculo=nombre)

    def pd_detener_golpe(self, motivo, previo=""):
        """Te cogen en un golpe: el castigo duro. motivo: detenido, reducido, rendicion, entrega o caido."""
        if self.transicion:
            return
        if hasattr(self, "sup_al_detener"):                      # la placa robada y el disfraz de policía se quedan en comisaría (1.8.4)
            t_sup = self.sup_al_detener().strip()
            if t_sup:
                previo = (previo + " " + t_sup).strip()
        from .menus import Dialogo
        j = self.j
        pd = self.pd_estado() or {}
        self.transicion = True
        self.rendido = None
        from .combate import UMBRAL
        nivel = max(1, j.estrellas, sum(1 for u in UMBRAL if j.puntos_busqueda >= u))
        lugar = self.nombre_lugar(pd["lugar"]) if pd.get("lugar") is not None else tr("el golpe")
        factor = dureza(self)
        self.guerra_retirada(tr("Te detienen en mitad de la pelea."))
        j.stats["detenciones"] += 1
        j.stats["golpes_detenido"] = j.stats.get("golpes_detenido", 0) + 1
        if motivo in ("rendicion", "entrega"):
            j.stats["rendiciones_golpe"] = j.stats.get("rendiciones_golpe", 0) + 1
        self.son("esposas", cat="interfaz")
        v = j.veh
        if v is None and getattr(self, "golpe", None) and self.golpe.get("veh") is not None and self.golpe["veh"].dist(*self.pos()) < AJ("banda_radio"):
            v = self.golpe["veh"]
        if j.veh:
            self.salir_vehiculo(forzado=True)
        presos, delatores = self._pd_banda_presa()
        self._cuentas_saldadas(cogido=True)
        if self.trabajo:
            self.terminar_trabajo(None)
        conserva = self.truco_conserva()                          # con el truco, no te quitan nada (trucos.py)
        botin = 0 if conserva else min(j.dinero, int(pd.get("botin_mano", 0)))
        j.dinero -= botin
        quitadas = [] if conserva else [a for a in j.armas if a in self.armas_d and a != "punos" and self.armas_d[a]["tipo"] != "defensa"]
        for ident in quitadas:
            del j.armas[ident]
        if not conserva:
            j.blindaje = 0.0
        j.arma = "punos"
        veh_txt = "" if conserva else self._pd_requisar_vehiculo(v)
        a_salvo = conserva or self.oculto_esconde()
        requisado = 0 if a_salvo else self.perder_mercancia()
        robados = 0 if a_salvo else self.moc_requisar()
        juez = self.jus_aplica(99)                                # con El juicio y la cárcel, un robo a mano armada va siempre al juez
        cargos_heli = int(getattr(j, "cargos_helicoptero", 0) or 0)
        multa = 0
        if not juez:
            multa = min(j.dinero, int((AJ("multa_base") + AJ("multa_nivel") * nivel + j.dinero * AJ("multa_pct") / 100.0) * factor))
            j.dinero -= multa
            if cargos_heli:
                from . import calle
                extra = min(j.dinero, int(cargos_heli * calle.aj("helicoptero_multa")))
                j.dinero -= extra
                multa += extra
                j.cargos_helicoptero = 0
        else:
            j.cargos_helicoptero = 0
        j.animo = max(0.0, j.animo - 25)
        j.reputacion = max(0.0, j.reputacion - 5)
        j.ciudadania = max(0.0, j.ciudadania - 10)
        j.efectos = []
        j.agachado = False
        self.pd_t_aturdido = self.pd_t_cegado = self.pd_t_frenado = -99.0
        horas = AJ("hospital_horas") if motivo == "caido" else 0.0
        if not juez:
            horas += (AJ("calabozo_horas") + AJ("calabozo_nivel") * nivel) * factor
        partes = [previo] if previo else []
        if motivo == "caido":
            h = self._reaparecer("hospital")
            partes.append(AJ.frase("frases_hospital", hospital=h.nombre if h else tr("el hospital"), horas=int(AJ("hospital_horas"))))
        c = self._reaparecer("comisaria")
        self.pasar_horas(horas)
        self.cancelar_gps()
        partes.append(quien_es(AJ.frase("frases_detenido", comisaria=c.nombre, lugar=lugar)))
        if presos:
            partes.append(AJ.frase("frases_banda_presa", nombres=nombres_txt(presos)))
        if delatores:
            partes.append(AJ.frase("frases_delata", nombres=nombres_txt(delatores)))
        elif presos:
            partes.append(AJ.frase("frases_no_delata", nombres=nombres_txt(presos)))
        if veh_txt:
            partes.append(veh_txt)
        if botin:
            partes.append(tr("Te quitan los {botin} del botín que llevabas encima.").format(botin=euros(botin)))
        if robados or requisado:
            partes.append(tr("También se quedan con lo robado y la mercancía que llevabas."))
        self.hon_antecedente(3, AJ.frase("cargo_robo", lugar=lugar))
        if delatores:
            self.hon_antecedente(2, tr("señalado por un cómplice tras el golpe de {lugar}").format(lugar=lugar))
        self._pd = None
        info = {"lugar": lugar, "presos": presos, "delatores": delatores, "atenuantes": list(pd.get("atenuantes", [])),
                "amenazados": bool(pd.get("amenazados")), "agente": bool(pd.get("agente"))}

        def fin():
            self.transicion = False
            if self.mision and not self.mision_en_escena():
                self.fallar_mision(tr("Te han detenido."))
        self.son("celda", cat="interfaz")
        if juez:
            partes.append(AJ.frase("frases_con_juicio"))

            def al_juez():
                self.jus_tras_detencion(c, nivel, quitadas, requisado, robados, cargos_heli, fin)
                self.pd_causa(info)
            self.app.abrir(Dialogo(self.app, [(tr("Narrador"), " ".join(partes))], al_juez))
            return True
        partes.append(quien_es(AJ.frase("frases_sin_juicio", horas=int(round(horas)), multa=euros(multa))))
        self.app.abrir(Dialogo(self.app, [(tr("Narrador"), " ".join(partes))], fin))
        return True

    def pd_causa(self, info):
        """Lo del golpe entra en la causa del juez: el robo a mano armada (con sus atenuantes), la banda, los rehenes, los
        agentes heridos, y los cómplices que te han delatado declaran como testigos. La fianza sube."""
        d = self.jus()
        c = d.get("causa")
        if not c or c.get("golpe"):
            return False
        f = dureza(self)
        rebaja = 0.0
        texto = AJ.frase("cargo_robo", lugar=info["lugar"])
        for at in info["atenuantes"]:
            rebaja += AJ("atenuante_" + at)
            texto += AJ.frase("atenuante_" + at)
        dias = AJ("robo_dias") * f * max(0.0, 1.0 - rebaja / 100.0)
        nuevos = [{"id": "robo_armado", "t": texto, "d": round(dias, 2)}]
        detenidos = len(info["presos"]) + len(info["delatores"])
        if detenidos:
            nuevos.append({"id": "banda_organizada", "t": AJ.frase("cargo_banda", n=detenidos), "d": round(AJ("banda_dias") * f, 2)})
        if info["amenazados"]:
            nuevos.append({"id": "rehenes", "t": AJ.frase("cargo_rehenes"), "d": round(AJ("rehenes_dias") * f, 2)})
        if info["agente"]:
            nuevos.append({"id": "agentes", "t": AJ.frase("cargo_agente"), "d": round(AJ("agente_dias") * f, 2)})
        c["cargos"][0:0] = nuevos
        c["pruebas"].append(AJ.frase("prueba_robo", lugar=info["lugar"]))
        for x in info["delatores"]:
            c["pruebas"].append(AJ.frase("prueba_delator", n=x["n"]))
            c["testigos"].append({"n": x["n"], "g": x.get("g") if x.get("g") in ("h", "m") else "h", "caracter": "miedoso",
                                  "que": tr("dirigías el golpe de {lugar}").format(lugar=info["lugar"]), "estado": "firme"})
        c["fianza"] = int(round(c.get("fianza", 0) * AJ("fianza_pct") / 100.0 / 10.0) * 10)
        c["nivel"] = max(int(c.get("nivel", 0)), 3)
        c["golpe"] = True
        return True

    # ------------------------------------------------------------------ el depósito de la policía
    def pd_deposito(self):
        return [x for x in estado(self)["deposito"] if isinstance(x, dict) and isinstance(x.get("ficha"), dict)]

    def pd_recoger(self, x, l):
        if x not in estado(self)["deposito"]:
            return False
        if self.dia < int(x.get("dia", 0)):
            self.app.son("error")
            self.decir(tr("Todavía no: {v} sale del depósito el día {d}.").format(v=x["nombre"], d=x["dia"]), True)
            return False
        if not self.pagar(int(x.get("precio", 0))):
            return False
        estado(self)["deposito"].remove(x)
        v = self.ficha_a_la_calle(x["ficha"], casa=l)
        self.son("cadenas_grua", cat="interfaz")
        if v is not None:
            self.ultimo_veh = v
            self.decir(tr("Pagas y te devuelven {v}: está aparcado delante de la comisaría. {situar}.").format(v=x["nombre"], situar=self.situar(v.x, v.y, tr("Está"))), True)
        else:
            self.decir(tr("Pagas y te devuelven {v}: te espera delante de esa comisaría.").format(v=x["nombre"]), True)
        return True

    # ------------------------------------------------------------------ rendirse en un servidor
    def rendirse(self):
        if self.sv_policia_comun() and not self.transicion and self.sv_sabe("rendicion"):
            return self.pd_sv_rendirse()
        return super().rendirse()

    def pd_sv_rendirse(self):
        """En un servidor con policía común: se lo pides al servidor, y él decide."""
        j = self.j
        if getattr(self, "pd_sv_rendido", False):
            self.pd_sv_rendido = False
            self.red.enviar({"t": "po_manos_abajo"})
            self.decir(tr("Bajas las manos."), True)
            return False
        if j.estrellas == 0:
            self.decir(tr("Nadie te busca: no hay ante quién rendirse."), True)
            return False
        if j.veh and abs(j.veh.vel) > 2:
            self.decir(tr("Detén el vehículo antes de rendirte."), True)
            return False
        self.red.enviar({"t": "po_rendirse"})
        return True

    def _svm_po_rendicion(self, m):
        if m.get("ok"):
            self.pd_sv_rendido = True
            self.son("levantarse")
            self.sv_ruido("grito")
            self.decir(tr("Levantas las manos y gritas que te rindes. Los agentes dejan de disparar y vienen a esposarte: no te muevas ni ataques. "
                          "Con Mayúsculas H otra vez, bajas las manos."), True)
            return
        self.pd_sv_rendido = False
        self.app.son("error")
        self.decir(SV_MOTIVOS.get(m.get("motivo"), tr("Ahora no te puedes rendir.")), True)

    def _svm_po_rendicion_rota(self, m):
        self.pd_sv_rendido = False
        self.decir(SV_ROTA.get(m.get("motivo"), tr("Se acabó la rendición.")) + tr(" Los agentes vuelven a disparar."), True)

    def _svm_detenido(self, m):
        if m.get("rendido"):
            self.pd_sv_rendido = False
            if self.j.estrellas == 0:
                self.j.estrellas = 1
            return self.detener(rendicion=True)
        return super()._svm_detenido(m)


SV_MOTIVOS = {"nadie": tr("No hay ningún agente cerca ante quien rendirte. Espera a que lleguen."),
              "rota": tr("Acabas de romper una rendición: los agentes no se fían. Espera un poco."),
              "vehiculo": tr("Detén el vehículo antes de rendirte."),
              "busqueda": tr("Nadie te busca: no hay ante quién rendirse."),
              "sin_policia": tr("En este servidor no hay policía.")}
SV_ROTA = {"movido": tr("Te has movido: se acabó la rendición."), "ataque": tr("Atacas con las manos arriba: se acabó la rendición."),
           "nadie": tr("Nadie viene a detenerte. Bajas las manos.")}


# ====================================================================== menús
def opciones_comisaria(p, l, Opcion, refrescar=None):
    """Tus vehículos en el depósito de la policía: recogerlos pagando."""
    out = []
    for x in p.pd_deposito():
        def recoger(x=x):
            if p.pd_recoger(x, l) and refrescar:
                refrescar()
        if p.dia >= int(x.get("dia", 0)):
            texto = tr("Recoger {v} del depósito: {precio}").format(v=x["nombre"], precio=euros(x["precio"]))
        else:
            texto = tr("{v}, en el depósito hasta el día {d}: {precio}").format(v=x["nombre"], d=x["dia"], precio=euros(x["precio"]))
        out.append(Opcion(texto, recoger, ayuda=tr("La policía se quedó tu vehículo tras un golpe. Desde el día que se dice, pagando, te lo devuelven delante de esta comisaría.")))
    return out


def opciones_movil(p, Opcion, refrescar=None):
    """Arriba del móvil, en un cerco: llamar tú al negociador."""
    if not p.pd_puede_negociar():
        return []
    return [Opcion(tr("Llamar al negociador de la policía"), lambda: p.pd_negociador(tuya=True),
                   ayuda=tr("Estás rodead[o|a]. Llamas al número que ha dejado la policía para hablar: salir con las manos en alto, soltar a los rehenes a cambio de menos condena, amenazarlos o negarte."))]


def opciones(lista_p, si_no, D, depende=None):
    """Las opciones de Opciones, en La calle: gente, policía y bandas."""
    CON = D("policia_golpes", "sin_policia", cuando=lambda c: c["policia_golpes"] == "detener" and not c["sin_policia"])
    return [
        lista_p("policia_golpes", tr("La policía en los golpes"),
                {"detener": tr("intentan detenerte"), "como_antes": tr("como antes, disparan hasta que caes")},
                tr("Cámbialo con las flechas. En un atraco a un banco, a un local o a un proveedor, con tu banda o sin ella. Con «intentan detenerte», que es lo de serie, "
                   "lo primero de la policía es cogerte con vida: si te quedas en el sitio lo rodean sin disparar, el megáfono te pide que salgas y a veces te llama el negociador; "
                   "si huyes o te niegas, van a por ti con espray de pimienta, táser, pelotas de goma, el perro y los pinchos. Con la salud a cero no mueres: caes herido o herida, "
                   "te esposan y pasas por el hospital vigilado antes de la comisaría. El castigo es más duro: te quitan el botín, las armas y el vehículo, una multa grande o, "
                   "con El juicio y la cárcel, un juicio por robo a mano armada; los de tu banda que cogen contigo van detenidos y los de poca lealtad te delatan. "
                   "Disparan a matar si disparas a los agentes, hieres o matas a uno, amenazas a los rehenes, usas explosivos o fuego, atacas con las manos arriba, "
                   "atropellas a un agente o llega la unidad especial. Con «como antes», disparan hasta que caes y caer es morir. Solo jugando en solitario; "
                   "rendirte con Mayúsculas H vale también en los servidores."), depende=depende),
        lista_p("golpes_condenas", tr("Dureza del castigo por un golpe"),
                {"normales": tr("normal"), "blandas": tr("más blando"), "duras": tr("más duro")},
                tr("Cuánto pesa lo que te cae si te cogen en un golpe: la multa, las horas de calabozo, el depósito del vehículo y los días de condena del robo a mano armada. "
                   "Normal es lo de serie; más blando, algo más de la mitad; más duro, la mitad más. Las cifras se cambian en el editor de mods."), depende=CON),
        lista_p("golpes_negociador", tr("El negociador de la policía en un cerco"),
                {"a_veces": tr("a veces"), "siempre": tr("siempre"), "pocas": tr("pocas veces"), "nunca": tr("nunca")},
                tr("Cuando la policía te rodea en el sitio del golpe, si te llama un negociador al móvil para que salgas con las manos en alto, sueltes a los rehenes "
                   "a cambio de menos condena, los amenaces o te niegues. Con a veces, que es lo de serie, en más de la mitad de los cercos; siempre; pocas veces; "
                   "o nunca, y entonces solo está el megáfono y rendirte con Mayúsculas H."), depende=CON),
    ]
