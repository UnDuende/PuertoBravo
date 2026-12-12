"""Tu familia en peligro (1.8.3, issue 83). Opciones, La calle: gente, policía y bandas: «Tu familia en peligro» (nunca,
pocas veces, normal o a menudo) y «Pueden secuestrar a tus hijos» (no, de serie, o sí).

Tu vida delictiva pone en peligro a los tuyos: a tu pareja (viva contigo o no) y, con la segunda opción, a tus hijos que
viven contigo (niños o adolescentes; nunca a un bebé). El riesgo sale de lo que ya existe: tu fama en la calle, las
bandas a las que has quitado barrios o con las que estás enfrentado (reconquista.py, guerra.py), las conspiraciones en
marcha (conspiraciones.py), los rivales vivos que te la tienen jurada (rivales.py), las venganzas y los chantajes de los
poderosos (poder.py) y tu nivel de búsqueda. Lo bajan una tregua o un tributo (pactos.py), haber dejado la calle (días
sin delitos), vivir en otra localidad, tener a alguien de tu gente protegiendo la casa (capo.py: uno poco leal puede
venderte), mandar a la familia fuera unos días o la protección de la policía después de denunciar.

1. La escalada: alguien empieza a ir a por los tuyos. Si tienes informantes, te avisan enseguida. Luego, con los días,
   avisos cada vez más claros (una llamada en silencio, un coche que sigue a tu pareja, un sobre bajo la puerta, alguien
   a la salida del colegio, alguien rondando la casa). En el móvil, La calle y la policía, «Los tuyos en peligro»: quién
   os amenaza y por qué, y qué puedes hacer (proteger la casa, mandar a la familia fuera, hablar con ellos o pedir una
   tregua, adelantarte asaltando su escondite o denunciar).
2. Si no lo paras, el secuestro: te llaman (suena su voz, de hombre o de mujer, por la línea) y piden un rescate según
   lo que tienes, con un plazo en horas del juego. Pagar en mano (de noche, en un sitio del mapa, con el dinero encima:
   si llegas con la policía detrás o con escolta a la vista, puede salir mal), negociar una vez, rescatar (una misión
   de oído: oleadas de los suyos, encontrar a tu familiar por su voz y liberarle con Intro, y salir; un hijo está
   siempre en otro cuarto, lejos de los tiros) o llamar a la policía. Si se acaba el plazo, le sueltan asustado pero sin
   daño; tu pareja puede dejarte, los servicios sociales se preocupan por tus hijos y tu fama cae.
3. Después, tu pareja te pide que dejes la calle o que os vayáis lejos, y tus hijos preguntan.
Nunca nada violento ni morboso, y menos con un niño. Nunca en un servidor en línea, en un mapa de otra época (New
Calder, 1929), durante una misión o en la cárcel; nunca dos a la vez y con días de calma entre uno y otro.

Todo el contenido (números, frases, motivos, avisos, sitios de entrega y escondites) está en
data/datos/familia_peligro.json (secciones familia_peligro y avisos_familia), que un mod puede cambiar con el editor.
"""
from . import contenido
from .i18n import tr
import math
import random

from . import gente as G
from .ajustes import Ajustes

NIVELES = ("normal", "a_menudo", "pocas", "nunca")
COMOS = ("pago", "rescate", "policia", "vencido")

AJ = Ajustes("familia_peligro", {
    # el riesgo: lo que suma cada cosa
    "pts_barrio": 6, "pts_barrios_max": 30, "pts_enemistad": 8, "pts_enemistad_fuerte": 15, "pts_guerra": 10, "pts_conspira": 10,
    "pts_rival": 6, "pts_rival_fama": 3, "pts_temen": 5, "pts_leyenda": 10, "pts_estrella": 2, "pts_venganza": 5, "pts_chantaje": 2,
    "pts_chantaje_max": 10, "pts_chivato": 12, "respeto_rep": 30,
    # lo que lo baja (por ciento de lo que queda)
    "calle_dias": 7, "calle_pct": 40, "lejos_pct": 50, "proteger_pct": 60,
    # cuándo empieza
    "escala": 0.5, "prob_max": 35, "pocas": 0.4, "a_menudo": 1.8, "calma_min": 6, "calma_max": 10,
    "informante_base": 30, "informante_por": 25,
    # la escalada
    "avisos": 3, "escala_min": 1, "escala_max": 2, "aviso_hora_min": 9, "aviso_hora_max": 21, "secuestro_hora_min": 10, "secuestro_hora_max": 20,
    # proteger la casa, mandarles fuera y la policía
    "proteger_euros": 120, "proteger_frustra": 55, "proteger_lealtad": 0.4, "vende_lealtad": 25, "vende_prob": 50,
    "fuera_dias": 3, "fuera_afinidad": 2, "fuera_carino": 3, "fuera_animo": 2,
    "hablar_euros": 1500, "hablar_ok": 60, "hablar_rep": 5, "denuncia_dias": 5, "denuncia_vigilancia": 15,
    "adelantar_enemigos": 4, "adelantar_paga": 300, "adelantar_rep": 10, "jefe_pct": 35,
    # el rescate
    "rescate_pct": 35, "rescate_min": 2000, "rescate_max": 60000, "negocio_valor": 15000, "plazo_horas": 24,
    "negocia_rebaja": 15, "negocia_temen": 10, "negocia_leyenda": 10, "negocia_endurece": 35, "endurece_horas": 6,
    "entrega_desde": 22, "entrega_hasta": 5, "entrega_metros": 8, "entrega_mal": 75,
    "rescate_oleada1": 3, "rescate_oleada2": 3, "rescate_aparte": 24,
    "policia_base": 60, "policia_estrella": 15, "policia_prestigio": 5, "policia_vigilancia": 20, "policia_inspeccion": 50,
    "policia_rep_banda": 15, "chivato_dias": 10,
    # las consecuencias
    "afinidad_pago": 3, "afinidad_rescate": 10, "afinidad_policia": 4, "afinidad_vencido": -30, "ruptura_afinidad": 30,
    "animo_pago": -6, "animo_rescate": 10, "animo_policia": -3, "animo_vencido": -20,
    "fama_rescate": 4, "fama_vencido": 10, "alarma_hijo": 25, "alarma_vencido": 40, "carino_vencido": -10,
    "peticion_dias": 7, "peticion_si": 3, "peticion_cumple": 8, "peticion_falla": 15, "peticion_no": 8,
}, {
    "motivo_barrios": [tr("les quitaste {n} barrios")],
    "motivo_enemistad": [tr("estáis enfrentados")],
    "motivo_guerra": [tr("estáis en guerra por tus barrios")],
    "motivo_conspira": [tr("ya tramaban algo contra lo tuyo")],
    "motivo_rival": [tr("te la tiene jurada desde {donde}")],
    "motivo_fama": [tr("tu fama ha llegado demasiado lejos")],
    "motivo_chivato": [tr("saben que hablaste con la policía")],
    "sitios_fuera": [tr("a casa de sus padres, en el pueblo"), tr("con los abuelos, unos días"), tr("con su hermana, a la costa")],
    "tipos_entrega": ["monumento", "muelle", "estacion", "pesca", "desguace"],
    "tipos_escondite": ["escondite", "desguace", "proveedor", "contrabando", "exportacion", "muelle"],
    "frases_informante": [tr("Tus informantes te avisan: {quien} pregunta por {n}. Dicen que {motivo}.")],
    "frases_amenaza_cede": [tr("Parece que {quien} se ha olvidado de los tuyos. Por ahora."),
                            tr("Ya nadie ronda tu casa: {quien} tiene otras cosas en la cabeza.")],
    "frases_pista_movil": [tr(" Lo que puedes hacer, en el móvil: La calle y la policía, Los tuyos en peligro.")],
    "frases_voz_h": [tr("Una voz de hombre, distorsionada")],
    "frases_voz_m": [tr("Una voz de mujer, distorsionada")],
    "frases_secuestro_pareja": [tr("Te llama {n}, pero no es su voz la que habla. {voz}: «Tenemos a {n}. Está bien, y seguirá así si haces lo que te decimos. "
                                   "{euros} euros en efectivo. Tienes {horas} horas. Ni policía ni gente tuya.» Cuelgan.")],
    "frases_secuestro_hijo": [tr("Llaman del colegio: a la salida nadie ha visto a {n}. Al momento suena tu móvil. {voz}: «{n} está con nosotros, tranquil{o} y "
                                 "sin un rasguño. Nadie le va a tocar. {euros} euros en efectivo y en {horas} horas le tienes en casa. Ni policía ni gente tuya.»")],
    "frases_frustrado": [tr("{guardian} ve un coche parado demasiado rato delante de tu casa y sale a preguntar. Arrancan a toda prisa: era la gente de {quien}. No volverán."),
                         tr("{guardian} pilla a dos de {quien} forzando tu portal. Salen corriendo: tus vecinos ya saben quién protege esa casa.")],
    "frases_vendido": [tr("{guardian}, que tenía que proteger tu casa, se ha vendido a {quien} y ha desaparecido.")],
    "frases_fuera_nadie": [tr("Alguien ha forzado tu puerta, pero en casa no había nadie: tu familia sigue fuera.")],
    "frases_policia_protege": [tr("Una patrulla de paisano detiene a dos de {quien} que esperaban delante de tu casa. La denuncia ha servido.")],
    "frases_pagar_elegir": [tr("Te escriben un sitio y una hora: {lugar}, de noche, entre las {desde} y las {hasta}. Lleva {euros} euros en efectivo, encima, y ve sol{pa}. El GPS te lleva.")],
    "frases_entrega_dia": [tr("Aún es de día. La entrega es de noche, entre las {desde} y las {hasta}.")],
    "frases_entrega_sin_dinero": [tr("No llevas el dinero encima: hacen falta {euros} euros en efectivo. Sácalo en un banco o en un cajero.")],
    "frases_entrega_vehiculo": [tr("Bájate del vehículo: la bolsa se deja a pie.")],
    "frases_entrega_ok": [tr("Dejas la bolsa junto a {lugar} y te apartas. Unos pasos, un motor que arranca y, al rato, un coche frena al otro lado de la calle: es {n}.")],
    "frases_entrega_mal": [tr("Nadie viene a por la bolsa. Te suena el móvil. {voz}: «Te dijimos sol{pa}. Has venido con {con}. Ahora tienes menos tiempo.» Recoges la bolsa: el dinero sigue siendo tuyo.")],
    "frases_negocia_ok": [tr("{voz}: «Está bien. {euros} euros. Ni uno menos.»")],
    "frases_negocia_mal": [tr("{voz}: «¿Regatear? Ahora tienes {horas} horas menos. Y la cifra es la misma.»")],
    "frases_policia_ok": [tr("La policía localiza el escondite y entra al amanecer. {n} sale con una manta por los hombros, sin un rasguño.")],
    "frases_policia_mal": [tr("La policía no da con ellos, y ellos sí se enteran de que hablaste. {voz}: «Muy mal. Ahora tienes menos tiempo.»")],
    "frases_policia_investiga": [tr("Y de paso, la policía mira tu vida con lupa: de dónde sale tu dinero, quién entra en tu casa.")],
    "frases_rescatado": [tr("Desatas a {n}, que te abraza sin decir nada. Salís de allí juntos.")],
    "frases_rescatado_hijo": [tr("Abres la puerta del cuarto del fondo: {n} está sentad{o} en una silla, con una manta. Te ve y corre a abrazarte. No ha oído casi nada.")],
    "frases_vuelve_casa": [tr("Al llegar a casa, {n} cierra la puerta con las dos vueltas de llave y se queda un rato apoyad{o} en ella."),
                           tr("En casa, {n} se da una ducha larga y se queda dormid{o} en el sofá. No quiere hablar todavía.")],
    "frases_vencido": [tr("Se ha acabado el plazo. Al rato, una patrulla encuentra a {n} en un banco de {sitio}, asustad{o} pero sin un rasguño. Le soltaron sin más.")],
    "frases_vencido_fama": [tr("En la calle se dice que no protegiste a los tuyos.")],
    "frases_retenido": [tr("{n} sigue en manos de {quien}. Quedan {horas} de plazo. Para traerle de vuelta, en el móvil: La calle y la policía, "
                           "Los tuyos en peligro: pagar el rescate, negociar, asaltar su escondite o llamar a la policía.")],
    "frases_casa_vacia": [tr("Nadie sale a recibirte: la casa está vacía y en silencio."), tr("La casa está en silencio. Nadie te espera dentro.")],
    "frases_no_contesta": [tr("Llamas a {n}, pero el móvil suena apagado."), tr("El móvil de {n} da apagado, una y otra vez.")],
    "frases_te_deja": [tr("{n} no puede más: «No sé quién eres ni en qué andas metid[o|a], pero yo no vuelvo a pasar por esto.» Se ha terminado.")],
    "frases_peticion_calle": [tr("{n} te coge de las manos: «Deja la calle. Por mí, por nosotros. Prométemelo.»")],
    "frases_peticion_lejos": [tr("{n}: «No puedo seguir viviendo aquí. Vámonos lejos, a otra ciudad, donde nadie sepa quién eres.»")],
    "frases_peticion_si": [tr("Se lo prometes. {n} asiente, sin terminar de creérselo.")],
    "frases_peticion_no": [tr("Le dices que no. {n} no contesta; se va a la otra habitación.")],
    "frases_peticion_cumple": [tr("Lo has cumplido. {n} se da cuenta, y se le nota en cómo te mira.")],
    "frases_peticion_falla": [tr("{n} se ha enterado: has vuelto a las andadas. «Me lo prometiste.»"), tr("No has cumplido lo que le prometiste a {n}, y lo sabe.")],
    "frases_hijo_pregunta": [tr("{n} te pregunta por qué alguien querría hacerle daño a vuestra familia. No sabes qué decirle."),
                             tr("{n} no quiere dormir con la luz apagada. Te pregunta si esos hombres van a volver.")],
    "frases_proteger": [tr("{guardian} se queda vigilando tu casa, día y noche. Te costará {euros} euros cada día.")],
    "frases_proteger_fin": [tr("{guardian} deja de vigilar tu casa.")],
    "frases_proteger_impago": [tr("No te llega para pagar a {guardian}, y deja de vigilar tu casa.")],
    "frases_fuera": [tr("Tu familia se va {sitio}, unos días. La casa se queda muy callada.")],
    "frases_fuera_vuelve": [tr("Tu familia vuelve a casa. Se oyen otra vez las voces en el pasillo.")],
    "frases_fuera_nota": [tr("{n} te llama: echa de menos su casa. ¿Cuándo podrán volver?")],
    "frases_hablar_ok": [tr("{quien} coge el dinero. Por ahora, dejarán en paz a los tuyos.")],
    "frases_hablar_no": [tr("{quien} no quiere tu dinero: «No es cuestión de dinero.» Y ahora tienen más prisa.")],
    "frases_adelanta_ok": [tr("Has golpeado primero: el escondite de {quien} ya no existe, y nadie volverá a acercarse a los tuyos por ahora.")],
    "frases_denuncia": [tr("Denuncias las amenazas en comisaría. Una patrulla vigilará tu casa unos días. Pero te hacen muchas preguntas sobre tu vida.")],
}, cero=("pts_barrio", "pts_barrios_max", "pts_enemistad", "pts_enemistad_fuerte", "pts_guerra", "pts_conspira", "pts_rival", "pts_rival_fama",
         "pts_temen", "pts_leyenda", "pts_estrella", "pts_venganza", "pts_chantaje", "pts_chantaje_max", "pts_chivato", "calle_pct", "lejos_pct",
         "proteger_pct", "informante_base", "informante_por", "proteger_euros", "proteger_lealtad", "vende_lealtad", "vende_prob",
         "fuera_afinidad", "fuera_carino", "fuera_animo", "hablar_rep", "denuncia_vigilancia", "adelantar_paga", "adelantar_rep", "jefe_pct",
         "negocio_valor", "negocia_rebaja", "negocia_temen", "negocia_leyenda", "negocia_endurece", "entrega_mal", "rescate_oleada2",
         "rescate_aparte", "policia_estrella", "policia_prestigio", "policia_vigilancia", "policia_inspeccion", "policia_rep_banda",
         "afinidad_pago", "afinidad_rescate", "afinidad_policia", "ruptura_afinidad", "animo_policia", "animo_pago", "fama_rescate", "fama_vencido",
         "alarma_hijo", "alarma_vencido", "peticion_si", "peticion_cumple", "peticion_falla", "peticion_no", "calma_min", "escala_min",
         "aviso_hora_min", "secuestro_hora_min", "entrega_hasta"),
   negativos=("afinidad_vencido", "animo_vencido", "carino_vencido", "animo_pago", "animo_policia"))

# Los avisos de la escalada: {"id", "nombre", "nivel" (1, el primero y más vago, a 3, el más claro), "para" (pareja, hijo o
# casa: a quién le pasa), "sonido" (el que suena; si es «fp_rondando» y estás cerca de casa, suena allí), "frases" (huecos:
# {n} la persona amenazada, {quien} quien amenaza, {casa} tu casa, {o} y {el} si es hombre o mujer, niño o niña)}
AVISOS_SERIE = [
    {"id": "llamada_muda", "nombre": tr("Una llamada en silencio"), "nivel": 1, "para": "casa", "sonido": "fp_llamada_muda",
     "frases": [tr("Suena el teléfono de casa. Al otro lado no habla nadie: solo una respiración, y cuelgan."),
                tr("Una llamada de un número oculto. Contestas y nadie dice nada. Al rato, otra vez.")]},
    {"id": "coche_sigue", "nombre": tr("Un coche que sigue a tu pareja"), "nivel": 1, "para": "pareja", "sonido": "fp_coche_sigue",
     "frases": [tr("{n} te cuenta que un coche oscuro l{lo} ha seguido desde el trabajo hasta casa, despacio, sin adelantar."),
                tr("{n} está nervios{o}: dice que un coche con dos personas dentro lleva dos días aparcado frente a su portal.")]},
    {"id": "colegio", "nombre": tr("Alguien a la salida del colegio"), "nivel": 1, "para": "hijo", "sonido": "colegio_timbre",
     "frases": [tr("{n} te cuenta que un señor le preguntó en la puerta del colegio cómo se llamaba su padre o su madre. No le contestó."),
                tr("La maestra te avisa: alguien que nadie conoce estuvo mirando a {n} a la salida del colegio.")]},
    {"id": "sobre", "nombre": tr("Un sobre bajo la puerta"), "nivel": 2, "para": "casa", "sonido": "fp_sobre",
     "frases": [tr("Alguien ha metido un sobre por debajo de la puerta de {casa}. Dentro, una foto de {n} saliendo de casa. Nada más."),
                tr("Un sobre sin remite en el buzón de {casa}: una foto de {n}, de hace unos días, tomada desde lejos.")]},
    {"id": "pareja_cuenta", "nombre": tr("Lo que cuenta tu pareja"), "nivel": 2, "para": "pareja", "sonido": "fp_llamada_muda",
     "frases": [tr("{n} te llama asustad{o}: alguien l{lo} ha parado por la calle y le ha dicho tu nombre. Solo eso, tu nombre, y se ha ido.")]},
    {"id": "colegio_claro", "nombre": tr("Preguntan por tu hijo"), "nivel": 2, "para": "hijo", "sonido": "colegio_timbre",
     "frases": [tr("Del colegio te llaman: alguien ha intentado recoger a {n} diciendo que iba de tu parte. No se lo han dado.")]},
    {"id": "rondando", "nombre": tr("Alguien rondando la casa"), "nivel": 3, "para": "casa", "sonido": "fp_rondando",
     "frases": [tr("De noche se oyen pasos en el portal de {casa}, alguien que se para delante de tu puerta y se va. Esto va en serio."),
                tr("Un vecino te avisa: un hombre y una mujer llevan horas mirando las ventanas de {casa}.")]},
    {"id": "mensaje", "nombre": tr("El mensaje claro"), "nivel": 3, "para": "pareja", "sonido": "fp_sobre",
     "frases": [tr("En el parabrisas del coche de {n}, una nota: «Dile a tu pareja que lo sentimos por lo que va a pasar». {n} está temblando.")]},
]
AVISOS = [dict(a) for a in AVISOS_SERIE]
PARA = ("pareja", "hijo", "casa")


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def configurar(datos):
    """Los avisos de la escalada, de los datos."""
    lista = []
    for a in datos.get("avisos_familia") or []:
        if not isinstance(a, dict) or not a.get("id") or not _textos(a.get("frases")):
            continue
        try:
            nv = max(1, min(3, int(a.get("nivel", 1))))
        except (TypeError, ValueError):
            nv = 1
        lista.append({"id": str(a["id"]), "nombre": str(a.get("nombre") or a["id"]), "nivel": nv,
                      "para": a.get("para") if a.get("para") in PARA else "casa", "sonido": str(a.get("sonido") or ""), "frases": _textos(a.get("frases"))})
    AVISOS[:] = lista or [dict(a) for a in AVISOS_SERIE]


def nivel(p):
    n = p.cfg["familia_peligro"]
    return "nunca" if not contenido.permite(p, "familia_peligro") or n not in NIVELES else n


def activo(p):
    """La opción, sin conexión y con relaciones (sin vida sentimental no hay pareja ni hijos)."""
    return nivel(p) != "nunca" and p.vida_sentimental()


def huecos(texto, g="h", nombre="", **kw):
    """Rellena una frase: {n} y lo que cambia si la persona es hombre o mujer, niño o niña ({o}, {lo}, {el}); {pa}, si
    eres protagonista hombre o mujer; las marcas del protagonista ([o|a]) se resuelven también."""
    from .familia import huecos as _huecos
    return _huecos(str(texto), {"genero": g, "nombre": nombre}, **kw)


def _cuantas_horas(minutos):
    h = max(0, int(math.ceil(minutos / 60.0)))
    return tr("menos de una hora") if h <= 1 else tr("{n} horas").format(n=h)


class FamiliaPeligro:
    """Mixin de Partida."""

    # ------------------------------------------------------------------ el estado
    def fp(self):
        d = getattr(self.j, "familia_peligro", None)
        if not isinstance(d, dict):
            d = self.j.familia_peligro = {}
        d.setdefault("amenaza", None)        # {"quien", "obj", "nivel", "inicio", "siguiente", "sabido", "hoy"}
        d.setdefault("secuestro", None)      # {"quien", "obj", "euros", "hasta", "inicio", "escondite", "negociado", "policia", "entrega", "tono", "g"}
        d.setdefault("pendiente", None)      # el minuto (del día por mil cuatrocientos cuarenta) en que llega el secuestro
        d.setdefault("calma", 0)             # día hasta el que no empieza otra amenaza
        d.setdefault("guardian", None)       # el identificador de quien de tu gente protege la casa
        d.setdefault("fuera", 0)             # día hasta el que tu familia está fuera
        d.setdefault("fuera_sitio", "")
        d.setdefault("policia", 0)           # día hasta el que la policía vigila tu casa, tras denunciar
        d.setdefault("rencor", {})           # {banda: día}: saben que hablaste con la policía
        d.setdefault("ult_delito", -999)     # el último día con delitos (para «dejar la calle»)
        d.setdefault("peticion", None)       # lo que te pide tu pareja después: {"tipo", "pid", "dia", "hasta", "mapa", "prometido"}
        d.setdefault("historial", [])        # [{"dia", "como", "quien", "n"}]
        return d

    def fp_ahora(self):
        return self.dia * 1440 + self.reloj

    def fp_activo(self):
        return activo(self)

    def fp_aqui(self):
        """¿Puede pasar algo ahora? Ni en un mapa de otra época, ni en una misión, ni en la cárcel."""
        if getattr(self.mundo, "epoca", None) or self.mision:
            return False
        return not self.jus_preso()          # sin red: un fallo aquí no puede contar como «no estás en la cárcel» (issue 123)

    # ------------------------------------------------------------------ a quién pueden ir a buscar
    def fp_pareja(self):
        j = self.j
        return self.persona_social(j.pareja) if j.pareja and self.vida_sentimental() else None

    def fp_hijos(self):
        """Tus hijos que viven contigo, niños o adolescentes: solo con la opción «Pueden secuestrar a tus hijos»."""
        if not self.cfg["secuestro_hijos"] or not self.fam_activa():
            return []
        out = []
        for h in self.fam_hijos():
            try:
                if self.fam_etapa(h)["id"] in ("nino", "adolescente") and self.fam_contigo(h):
                    out.append(h)
            except Exception:
                continue
        return out

    def fp_objetivos(self):
        out = []
        pers = self.fp_pareja()
        if pers:
            out.append({"tipo": "pareja", "id": pers["id"]})
        for h in self.fp_hijos():
            out.append({"tipo": "hijo", "id": h.get("id")})
        return out

    def fp_quien_es(self, obj):
        """(nombre, género) de la persona amenazada o secuestrada; None si ya no está (lo habéis dejado, ha crecido...)."""
        if not obj:
            return None
        if obj["tipo"] == "pareja":
            pers = self.persona_social(obj["id"])
            if pers is None or (self.j.pareja != obj["id"] and not (self.fp()["secuestro"] or {}).get("obj") == obj):
                return None
            return pers["nombre"], "m" if pers.get("genero") == "m" else "h"
        h = next((x for x in self.fam_hijos() if x.get("id") == obj["id"]), None) if self.fam_activa() else None
        if h is None:
            return None
        return h.get("nombre") or (tr("tu hija") if h.get("genero") == "m" else tr("tu hijo")), "m" if h.get("genero") == "m" else "h"

    def fp_casa(self):
        """Donde vive tu familia: la casa que compartís (convivencia.py) o la tuya (familia.py)."""
        for f in ("casa_familia", "casa_comun"):                 # casa_familia: si la convivencia la ofrece (la casa de tu pareja)
            fn = getattr(self, f, None)
            if fn is not None:
                try:
                    c = fn()
                except Exception:
                    c = None
                if c is not None:
                    return c
        try:
            return self.fam_casa_propia()
        except Exception:
            return None

    def _fp_pa(self):
        return "a" if getattr(self.j, "genero", "h") == "m" else "o"

    def _fp_frase(self, k, obj=None, **kw):
        q = self.fp_quien_es(obj) if obj else None
        n, g = q if q else (kw.pop("n", ""), kw.pop("g", "h"))
        kw.setdefault("pa", self._fp_pa())
        return huecos(AJ.frase(k), g, n, n=n, **kw)

    # ------------------------------------------------------------------ el riesgo
    def _fp_bandas_ok(self):
        """Las bandas que no van a por los tuyos: la tuya, las que te respetan, en tregua, desmanteladas o que te pagan."""
        r = self.j.reconquista if isinstance(self.j.reconquista, dict) else {}
        out = set()
        for n, b in (r.get("bandas") or {}).items():
            if isinstance(b, dict) and ((b.get("tregua") and self.dia <= b["tregua"]) or (b.get("fuera") and self.dia <= b["fuera"])):
                out.add(n)
        out |= set(self.j.tributos or {})
        if getattr(self.j, "banda_nombre", ""):
            out.add(self.j.banda_nombre)
        return out

    def fp_riesgo(self):
        """(riesgo de 0 en adelante, [fuentes], [lo que lo baja]). Cada fuente: {"tipo": banda o rival, "nombre", "banda",
        "rid", "g", "pts", "motivo"}."""
        j, d = self.j, self.fp()
        fuentes = {}
        ok = self._fp_bandas_ok()

        def banda(n, pts, motivo):
            if not n or n in ok or self.rep_banda(n) >= AJ("respeto_rep") or pts <= 0:
                return
            f = fuentes.setdefault("b:" + n, {"tipo": "banda", "nombre": n, "banda": n, "rid": None, "g": "", "pts": 0.0, "motivos": []})
            f["pts"] += pts
            f["motivos"].append(motivo)
        r = j.reconquista if isinstance(j.reconquista, dict) else {}
        quitados = {}
        mios = set(j.territorios)
        for m in self.mapas.values():
            for b in getattr(m, "barrios", []) or []:
                if b["id"] in mios:
                    de = ((r.get("barrios") or {}).get(b["id"]) or {}).get("de") or b.get("banda")
                    if de:
                        quitados[de] = quitados.get(de, 0) + 1
        for n, k in quitados.items():
            banda(n, min(AJ("pts_barrios_max"), AJ("pts_barrio") * k), AJ.frase("motivo_barrios", n=k))
        for n, rep in (j.rep_bandas or {}).items():
            if rep <= -60:
                banda(n, AJ("pts_enemistad_fuerte"), AJ.frase("motivo_enemistad"))
            elif rep <= -30:
                banda(n, AJ("pts_enemistad"), AJ.frase("motivo_enemistad"))
        a = r.get("asalto") if isinstance(r.get("asalto"), dict) else None
        guerras = set(a.get("bandas") or []) if a else set()
        if isinstance(getattr(self, "guerra", None), dict) and self.guerra.get("banda"):
            guerras.add(self.guerra["banda"])
        for n in guerras:
            banda(n, AJ("pts_guerra"), AJ.frase("motivo_guerra"))
        try:
            c = self.cs()
        except Exception:
            c = None
        if c:
            banda(c.get("banda"), AJ("pts_conspira"), AJ.frase("motivo_conspira"))
        for n, hasta in list((d.get("rencor") or {}).items()):
            if self.dia <= int(hasta):
                banda(n, AJ("pts_chivato"), AJ.frase("motivo_chivato"))
        try:
            rivales = self.rv_lista()
        except Exception:
            rivales = []
        for rv in rivales:
            if rv.get("banda") and rv["banda"] in ok:
                continue
            fuentes["r:" + str(rv.get("id"))] = {"tipo": "rival", "nombre": f"{rv['nombre']}, {rv['apodo']}", "banda": rv.get("banda") or "", "rid": rv.get("id"),
                                                 "g": rv.get("genero", "h"), "pts": AJ("pts_rival") + AJ("pts_rival_fama") * int(rv.get("fama", 0)),
                                                 "motivos": [AJ.frase("motivo_rival", donde=rv.get("donde", ""))]}
        glob, motivos_glob = 0.0, []
        if j.reputacion >= 90:
            glob += AJ("pts_leyenda")
        elif j.reputacion >= 50:
            glob += AJ("pts_temen")
        if glob:
            motivos_glob.append(AJ.frase("motivo_fama"))
        glob += AJ("pts_estrella") * int(j.estrellas or 0)
        po = getattr(j, "poder", None) if isinstance(getattr(j, "poder", None), dict) else {}
        glob += AJ("pts_venganza") * len([v for v in po.get("venganzas", []) or [] if isinstance(v, dict)])
        chant = sum(1 for s in (po.get("saber") or {}).values() if isinstance(s, dict) for e in s.values() if e == "chantajeado")
        glob += min(AJ("pts_chantaje_max"), AJ("pts_chantaje") * chant)
        lista = sorted(fuentes.values(), key=lambda f: -f["pts"])
        if glob and not lista:                                   # sin enemigos con nombre, tu fama atrae a cualquiera que no te respete
            cand = [n for n in G.nombres_bandas(None) if n not in ok and self.rep_banda(n) < AJ("respeto_rep")]      # tu familia vive hoy: las bandas de hoy (1.8.4)
            if cand:
                n = min(cand, key=lambda x: (self.rep_banda(x), x))
                lista = [{"tipo": "banda", "nombre": n, "banda": n, "rid": None, "g": "", "pts": 0.0, "motivos": motivos_glob or [AJ.frase("motivo_fama")]}]
        total = sum(f["pts"] for f in lista) + (glob if lista else 0.0)
        bajan = []
        if self.dia - int(d.get("ult_delito", -999)) >= AJ("calle_dias"):
            total *= AJ("calle_pct") / 100.0
            bajan.append(tr("hace días que no pisas la calle"))
        casa = self.fp_casa()
        if casa is not None and lista:
            mapa = self.mapas.get(casa.mapa)
            mis_barrios = any(b["id"] in mios for b in getattr(mapa, "barrios", []) or []) if mapa else False
            suyos = any((b.get("banda") == lista[0].get("banda")) for b in getattr(mapa, "barrios", []) or []) if mapa else False
            if not mis_barrios and not suyos and getattr(mapa, "tipo", "") != "ciudad":
                total *= AJ("lejos_pct") / 100.0
                bajan.append(tr("tu familia vive lejos de donde te mueves"))
        if self.fp_guardian() is not None:
            total *= AJ("proteger_pct") / 100.0
            bajan.append(tr("{n} protege tu casa").format(n=self.fp_guardian()["n"]))
        if self.dia <= int(d.get("policia", 0)):
            total = 0.0
            bajan.append(tr("la policía vigila tu casa"))
        for f in lista:
            f["motivo"] = ", ".join(f.pop("motivos", []) or [])
        return round(total, 1), lista, bajan

    def fp_riesgo_txt(self):
        riesgo, fuentes, bajan = self.fp_riesgo()
        if not self.fp_objetivos():
            return tr("No tienes a nadie a quien puedan hacer daño.")
        if riesgo <= 0 or not fuentes:
            t = tr("Ahora mismo nadie tiene motivos para ir a por los tuyos.")
        else:
            nivel_txt = tr("bajo") if riesgo < 10 else tr("medio") if riesgo < 25 else tr("alto")
            t = tr("Riesgo para los tuyos: {nivel}.").format(nivel=nivel_txt) + " " + "; ".join(
                tr("{quien}, porque {motivo}").format(quien=f["nombre"], motivo=f["motivo"]) for f in fuentes[:3]) + "."
        if bajan:
            t += " " + tr("Lo baja que {cosas}.").format(cosas=", ".join(bajan))
        return t

    # ------------------------------------------------------------------ cada medianoche
    def dia_familia_peligro(self):
        if not activo(self):
            return
        d = self.fp()
        self._fp_apuntar_delitos()
        self._fp_peticion_dia()
        self._fp_guardian_dia()
        self._fp_fuera_dia()
        for n, hasta in list(d["rencor"].items()):
            if self.dia > int(hasta):
                d["rencor"].pop(n, None)
        if not self.fp_aqui():
            return
        s = d["secuestro"]
        if s:
            if self.fp_ahora() >= float(s["hasta"]):
                self._fp_vencido()
            return
        if d["pendiente"] is not None:
            return
        a = d["amenaza"]
        if a:
            self._fp_escalar(a)
            return
        if self.dia < int(d["calma"]) or self.dia <= int(d["policia"]):
            return
        objs = self.fp_objetivos()
        riesgo, fuentes, _b = self.fp_riesgo()
        if not objs or not fuentes or riesgo <= 0:
            return
        f = {"normal": 1.0, "pocas": AJ("pocas"), "a_menudo": AJ("a_menudo")}[nivel(self)]
        prob = min(AJ("prob_max"), riesgo * AJ("escala") * f) * self.sis.marli.hogar()      # El Guardián del Hogar de Marli
        if random.random() * 100 >= prob:
            return
        self.fp_empezar(random.choice(fuentes[:2]), random.choice(objs))

    def fp_empezar(self, fuente, obj):
        """Alguien empieza a ir a por los tuyos. Con informantes, te enteras al momento."""
        d = self.fp()
        a = {"quien": {k: fuente.get(k) for k in ("tipo", "nombre", "banda", "rid", "g", "motivo")}, "obj": dict(obj), "nivel": 0, "inicio": self.dia,
             "siguiente": self.dia + random.randint(*sorted((AJ.entero("escala_min"), AJ.entero("escala_max")))), "sabido": False, "hoy": None}
        d["amenaza"] = a
        r = self.j.reconquista if isinstance(self.j.reconquista, dict) else {}
        inf = int(r.get("informantes", 0) or 0)
        if random.random() * 100 < AJ("informante_base") + AJ("informante_por") * inf:
            a["sabido"] = True
            self.son("fp_aviso", cat="interfaz", vol=0.7)
            self.decir(self._fp_frase("frases_informante", obj, quien=a["quien"]["nombre"], motivo=a["quien"].get("motivo", "")) + AJ.frase("frases_pista_movil"))
        return a

    def _fp_escalar(self, a):
        if self.fp_quien_es(a["obj"]) is None:                   # ya no está (lo habéis dejado, ha crecido, se ha ido): se olvidan
            self.fp()["amenaza"] = None
            return
        riesgo, fuentes, _b = self.fp_riesgo()
        sigue = any(f["nombre"] == a["quien"]["nombre"] for f in fuentes) and riesgo > 0
        if not sigue:
            self._fp_fin_amenaza(AJ.frase("frases_amenaza_cede", quien=a["quien"]["nombre"]))
            return
        if self.dia < int(a["siguiente"]):
            return
        if int(a["nivel"]) < AJ.entero("avisos"):
            a["nivel"] = int(a["nivel"]) + 1
            a["siguiente"] = self.dia + random.randint(*sorted((AJ.entero("escala_min"), AJ.entero("escala_max"))))
            h = random.uniform(*sorted((AJ("aviso_hora_min"), AJ("aviso_hora_max"))))
            a["hoy"] = {"abs": self.dia * 1440 + h * 60}
            return
        h = random.uniform(*sorted((AJ("secuestro_hora_min"), AJ("secuestro_hora_max"))))
        self.fp()["pendiente"] = self.dia * 1440 + h * 60

    def _fp_fin_amenaza(self, frase=""):
        d = self.fp()
        d["amenaza"] = None
        d["pendiente"] = None
        d["calma"] = self.dia + random.randint(*sorted((AJ.entero("calma_min"), AJ.entero("calma_max"))))
        if frase:
            self.decir(frase)

    def _fp_aviso(self, a):
        """Un aviso de la escalada, del nivel al que ha llegado."""
        a["hoy"] = None
        a["sabido"] = True
        nv = int(a["nivel"])
        para = a["obj"]["tipo"]
        cand = [x for x in AVISOS if x["nivel"] == nv and x["para"] in (para, "casa")] or [x for x in AVISOS if x["para"] in (para, "casa")] or AVISOS
        if not cand:
            return
        av = random.choice(cand)
        casa = self.fp_casa()
        n_q = self.fp_quien_es(a["obj"])
        if n_q is None:
            return
        texto = huecos(random.choice(av["frases"]), n_q[1], n_q[0], n=n_q[0], quien=a["quien"]["nombre"], casa=casa.nombre if casa else tr("tu casa"), pa=self._fp_pa())
        son = av.get("sonido") or "fp_aviso"
        if son not in self.mez.sonidos:
            son = "fp_aviso"
        if casa is not None and casa.mapa == self.mundo.id and son == "fp_rondando" and math.hypot(casa.x - self.pos()[0], casa.y - self.pos()[1]) < 80:
            self.son(son, xy=(casa.x, casa.y), ref=8, maxd=90, vol=0.9)
        else:
            self.son(son, cat="interfaz", vol=0.7)
        self.decir(texto + AJ.frase("frases_pista_movil"))
        return av

    # ------------------------------------------------------------------ cada fotograma
    def actualizar_familia_peligro(self, dt):
        if not activo(self):
            return
        self._fp_t = getattr(self, "_fp_t", 0.0) - dt
        if self._fp_t > 0:
            return
        self._fp_t = 1.0
        if not self.fp_aqui():
            return
        d = self.fp()
        ahora = self.fp_ahora()
        a = d["amenaza"]
        if a and a.get("hoy") and ahora >= float(a["hoy"]["abs"]):
            self._fp_aviso(a)
        if d["pendiente"] is not None and ahora >= float(d["pendiente"]) and not d["secuestro"]:
            d["pendiente"] = None
            self._fp_intento()
        s = d["secuestro"]
        if s:
            if ahora >= float(s["hasta"]):
                self._fp_vencido()
                return
            if s.get("entrega"):
                self._fp_revisar_entrega(s)

    # ------------------------------------------------------------------ el secuestro
    def _fp_intento(self):
        d = self.fp()
        a = d["amenaza"]
        if not a:
            return None
        q = self.fp_quien_es(a["obj"])
        if q is None:
            d["amenaza"] = None
            return None
        quien = a["quien"]["nombre"]
        if self.dia <= int(d["fuera"]):
            self.son("fp_rondando", cat="interfaz", vol=0.7)
            self.decir(AJ.frase("frases_fuera_nadie"))
            a["siguiente"] = int(d["fuera"]) + 1
            return "fuera"
        if self.dia <= int(d["policia"]):
            self.son("fp_denuncia", cat="interfaz", vol=0.6)
            self._fp_fin_amenaza(AJ.frase("frases_policia_protege", quien=quien))
            return "policia"
        f = self.fp_guardian()
        if f is not None:
            leal = int(f.get("lealtad", 50))
            if leal < AJ("vende_lealtad") and random.random() * 100 < AJ("vende_prob"):
                d["guardian"] = None
                self.banda_echar(f["id"])
                self.decir(AJ.frase("frases_vendido", guardian=f["n"], quien=quien))
            elif random.random() * 100 < min(95.0, AJ("proteger_frustra") + AJ("proteger_lealtad") * leal):
                self.son("barrio_defendido", cat="interfaz")
                if a["quien"].get("banda"):
                    self.cambiar_rep_banda(a["quien"]["banda"], -AJ("adelantar_rep"), hablar=False)
                self._fp_fin_amenaza(AJ.frase("frases_frustrado", guardian=f["n"], quien=quien))
                return "frustrado"
        return self.fp_secuestrar()

    def fp_rescate_euros(self):
        j = self.j
        negocios = len([pid for pid in j.propiedades if self.lug(pid) is not None and self.lug(pid).tipo == "negocio"])
        base = max(0, j.dinero) + max(0, j.banco) + negocios * AJ("negocio_valor")
        e = max(AJ("rescate_min"), min(AJ("rescate_max"), base * AJ("rescate_pct") / 100.0))
        return int(round(e * random.uniform(0.9, 1.1) / 100.0)) * 100

    def _fp_lugar(self, tipos, mapa=None):
        """Un lugar de esos tipos en la localidad de tu familia (o en la tuya), que no sea tuyo ni tu barrio."""
        casa = self.fp_casa()
        m = mapa or (casa.mapa if casa is not None else __import__("juego.epocas", fromlist=["x"]).mapa_presente(self).id)      # nunca en 1929 (1.8.4)
        mios = set(self.j.propiedades)
        todos = [l for l in self.lugares.values() if l.mapa == m and l.tipo not in ("salida", "embarcadero", "casa") and l.id not in mios]
        ok = [l for l in todos if l.tipo in tipos]
        hoy = __import__("juego.epocas", fromlist=["x"]).mapa_presente(self).id      # tu familia vive hoy: nunca en 1929 (1.8.4)
        lista = ok or todos or [l for l in self.lugares.values() if l.mapa == hoy and l.tipo not in ("salida", "embarcadero")]
        return random.choice(lista) if lista else None

    def fp_secuestrar(self):
        """Se llevan a tu pareja o a tu hijo. Te llaman: el rescate y el plazo."""
        d = self.fp()
        a = d["amenaza"]
        q = self.fp_quien_es(a["obj"])
        g = a["quien"].get("g") or random.choice("hm")
        tono = round(random.uniform(1.15, 1.3) if g == "m" else random.uniform(0.8, 0.92), 3)
        esc = self._fp_lugar(AJ.lista("tipos_escondite"))
        s = {"quien": dict(a["quien"]), "obj": dict(a["obj"]), "euros": self.fp_rescate_euros(), "inicio": self.fp_ahora(),
             "hasta": self.fp_ahora() + AJ("plazo_horas") * 60, "escondite": esc.id if esc else "", "negociado": False, "policia": False,
             "entrega": None, "tono": tono, "g": g}
        d["secuestro"] = s
        d["amenaza"] = None
        d["pendiente"] = None
        self.j.stats["secuestros_familia"] = self.j.stats.get("secuestros_familia", 0) + 1
        self.son("fp_secuestro", cat="interfaz", vol=0.8)
        self.son("fp_llamada", cat="interfaz", vol=0.8)
        self.fp_voz(s)
        k = "frases_secuestro_hijo" if s["obj"]["tipo"] == "hijo" else "frases_secuestro_pareja"
        self.decir(huecos(AJ.frase(k), q[1], q[0], n=q[0], voz=self.fp_voz_txt(s), euros=s["euros"], horas=AJ.entero("plazo_horas"), pa=self._fp_pa())
                   + AJ.frase("frases_pista_movil"), True)
        return "secuestro"

    def fp_voz(self, s):
        """La voz de quien llama, por la línea: de hombre o de mujer, con su tono. Lo que dice lo lee el lector."""
        self.son("fp_voz", cat="interfaz", vol=0.75, tono=float(s.get("tono", 1.0)))

    def fp_voz_txt(self, s):
        return AJ.frase("frases_voz_m" if s.get("g") == "m" else "frases_voz_h")

    def fp_minutos(self):
        s = self.fp()["secuestro"]
        return max(0.0, float(s["hasta"]) - self.fp_ahora()) if s else 0.0

    def _fp_endurecer(self, s):
        s["hasta"] = max(self.fp_ahora() + 120, float(s["hasta"]) - AJ("endurece_horas") * 60)

    # ------------------------------------------------------------------ pagar en mano
    def _fp_noche(self):
        h = int(self.reloj // 60) % 24
        desde, hasta = AJ.entero("entrega_desde"), AJ.entero("entrega_hasta")
        return h >= desde or h < hasta if desde > hasta else desde <= h < hasta

    def fp_pagar(self):
        """Eliges pagar: te dicen dónde y cuándo, y el GPS te lleva."""
        d = self.fp()
        s = d["secuestro"]
        if not s:
            return ""
        l = self.lug((s.get("entrega") or {}).get("lugar")) if s.get("entrega") else None
        if l is None:
            l = self._fp_lugar(AJ.lista("tipos_entrega"))
            if l is None:
                return ""
            s["entrega"] = {"lugar": l.id, "mapa": l.mapa}
        self.gps_a_lugar(l, auto=True, callar=True)
        self.fp_voz(s)
        return huecos(AJ.frase("frases_pagar_elegir"), "h", "", lugar=l.nombre, desde=AJ.entero("entrega_desde"), hasta=AJ.entero("entrega_hasta"),
                      euros=s["euros"], pa=self._fp_pa())

    def _fp_revisar_entrega(self, s):
        e = s["entrega"]
        l = self.lug(e.get("lugar"))
        if l is None or l.mapa != self.mundo.id:
            return
        x, y = self.pos()
        if math.hypot(l.x - x, l.y - y) > AJ("entrega_metros"):
            s.pop("dicho", None)
            return
        que = "dia" if not self._fp_noche() else "vehiculo" if self.j.veh else "dinero" if self.j.dinero < int(s["euros"]) else ""
        if que:
            if s.get("dicho") != que:
                s["dicho"] = que
                self.decir({"dia": AJ.frase("frases_entrega_dia", desde=AJ.entero("entrega_desde"), hasta=AJ.entero("entrega_hasta")),
                            "vehiculo": AJ.frase("frases_entrega_vehiculo"), "dinero": AJ.frase("frases_entrega_sin_dinero", euros=s["euros"])}[que], True)
            return
        self.fp_entregar()

    def fp_entregar(self):
        """Dejas la bolsa. Si llegas con la policía detrás o con escolta a la vista, puede salir mal."""
        d = self.fp()
        s = d["secuestro"]
        if not s:
            return None
        l = self.lug((s.get("entrega") or {}).get("lugar"))
        self.son("fp_bolsa", xy=self.pos(), ref=4, vol=0.9)
        con = []
        if self.j.estrellas:
            con.append(tr("la policía detrás"))
        if self.escolta_presente():
            con.append(tr("tu gente"))
        if con and random.random() * 100 < AJ("entrega_mal"):
            self._fp_endurecer(s)
            s["entrega"] = None
            s.pop("dicho", None)
            self.cancelar_gps()
            self.fp_voz(s)
            self.decir(huecos(AJ.frase("frases_entrega_mal"), "h", "", voz=self.fp_voz_txt(s), con=tr(" y ").join(con), pa=self._fp_pa()), True)
            return "mal"
        euros = int(s["euros"])
        self.j.dinero -= euros
        self.j.stats["rescates_pagados"] = self.j.stats.get("rescates_pagados", 0) + euros
        self.cancelar_gps()
        q = self.fp_quien_es(s["obj"]) or ("", "h")
        self.decir(huecos(AJ.frase("frases_entrega_ok"), q[1], q[0], n=q[0], lugar=l.nombre if l else ""), True)
        self.fp_vuelve("pago")
        return "pago"

    # ------------------------------------------------------------------ negociar y la policía
    def fp_negociar(self):
        s = self.fp()["secuestro"]
        if not s or s.get("negociado"):
            return ""
        s["negociado"] = True
        self.fp_voz(s)
        rep = self.j.reputacion
        rebaja = AJ("negocia_rebaja") + (AJ("negocia_temen") if rep >= 50 else 0) + (AJ("negocia_leyenda") if rep >= 90 else 0)
        if random.random() * 100 < AJ("negocia_endurece") * (0.5 if rep >= 50 else 1.0):
            self._fp_endurecer(s)
            self.son("rechazo", cat="interfaz")
            return AJ.frase("frases_negocia_mal", voz=self.fp_voz_txt(s), horas=AJ.entero("endurece_horas"))
        s["euros"] = max(100, int(round(int(s["euros"]) * (1.0 - min(90.0, rebaja) / 100.0) / 100.0)) * 100)
        self.son("trato", cat="interfaz", vol=0.6)
        return AJ.frase("frases_negocia_ok", voz=self.fp_voz_txt(s), euros=s["euros"])

    def fp_prob_policia(self):
        j = self.j
        p = AJ("policia_base") - AJ("policia_estrella") * int(j.estrellas or 0) + AJ("policia_prestigio") * self.hon_tramo()
        try:
            p -= self.vg_valor() / 5.0
        except Exception:
            pass
        return max(5.0, min(95.0, p))

    def _fp_investigan(self):
        """La policía mira tu vida: la vigilancia de fondo sube y, si tienes negocios, adelantan una inspección."""
        try:
            self.vg_subir(AJ("policia_vigilancia"))
        except Exception:
            pass
        try:
            if self.negocios_tuyos() and self.hon_nivel() and random.random() * 100 < AJ("policia_inspeccion"):
                self.hon()["inspeccion"] = self.dia + 1
        except Exception:
            pass

    def fp_llamar_policia(self):
        d = self.fp()
        s = d["secuestro"]
        if not s or s.get("policia"):
            return ""
        s["policia"] = True
        self.son("fp_denuncia", cat="interfaz", vol=0.6)
        banda = s["quien"].get("banda")
        if banda:
            d["rencor"][banda] = self.dia + AJ.entero("chivato_dias")
            self.cambiar_rep_banda(banda, -AJ("policia_rep_banda"), hablar=False)
        self._fp_investiga_txt = AJ.frase("frases_policia_investiga")
        self._fp_investigan()
        q = self.fp_quien_es(s["obj"]) or ("", "h")
        if random.random() * 100 < self.fp_prob_policia():
            t = huecos(AJ.frase("frases_policia_ok"), q[1], q[0], n=q[0])
            self.fp_vuelve("policia", previo=t + " " + self._fp_investiga_txt)
            return t
        self._fp_endurecer(s)
        self.fp_voz(s)
        return AJ.frase("frases_policia_mal", voz=self.fp_voz_txt(s)) + " " + self._fp_investiga_txt

    # ------------------------------------------------------------------ rescatar: una misión
    def fp_motivo_rescate(self):
        s = self.fp()["secuestro"]
        if not s:
            return tr("ya no hace falta")
        l = self.lug(s.get("escondite"))
        if l is None:
            return tr("nadie sabe dónde le tienen")
        if self.mision or self.trabajo or getattr(self, "guerra", None):
            return tr("termina antes lo que tienes entre manos")
        if l.mapa != self.mundo.id:
            m = self.mapas.get(l.mapa)
            return tr("le tienen en {sitio}: ve allí").format(sitio=m.nombre if m else l.mapa)
        return ""

    def _fp_enemigos(self, banda, n, jefe=None):
        tipos, _ref = G.tipos_de_banda(banda) if banda else ([], None)
        base, duro = (tipos[0], tipos[-1]) if tipos else ("pandillero", "pandillero_duro")
        nombre = tr("Uno de {banda}").format(banda=banda) if banda else tr("Secuestrador")
        out = [G.grupo(base, max(1, n - 1), tipo=nombre, arma="pistola", salud=70)]
        out.append(G.grupo(duro, 1, tipo=jefe or nombre, arma=random.choice(["escopeta", "subfusil"]), salud=95))
        return out

    def fp_rescatar(self):
        """Una misión de verdad, de oído: llegar a su escondite, aguantar dos oleadas, encontrar a tu familiar por su voz,
        liberarle con Intro y salir de allí. Un hijo está siempre en otro cuarto, lejos de los tiros."""
        motivo = self.fp_motivo_rescate()
        if motivo:
            self.app.son("error")
            self.decir(motivo[:1].upper() + motivo[1:] + ".", True)
            return False
        s = self.fp()["secuestro"]
        l = self.lug(s["escondite"])
        q = self.fp_quien_es(s["obj"]) or (tr("tu familiar"), "h")
        banda = s["quien"].get("banda") or ""
        hijo = s["obj"]["tipo"] == "hijo"
        casa = self.fp_casa()
        salida = casa if casa is not None and casa.mapa == l.mapa else self._destino_azar(150, 450, l)
        quien = s["quien"]["nombre"]
        t1 = tr("Tienen a {n} en {lugar}. Los de {quien} vigilan fuera: acaba con ellos.").format(n=q[0], lugar=l.nombre, quien=quien)
        if hijo:
            t1 += " " + huecos(tr("{n} está en un cuarto del fondo, cerrado, lejos de la pelea: aquí no le llega nada."), q[1], q[0], n=q[0])
        t2 = tr("Al oír los tiros salen más de dentro. ¡Aguanta!")
        voz = huecos(tr("su voz, que te llama") if not hijo else tr("su voz, que pregunta si hay alguien"), q[1], q[0])
        t3 = huecos(tr("Ya no queda nadie. Busca a {n} por {voz}: está en un cuarto aparte. A su lado, pulsa Intro para liberarl{lo}."), q[1], q[0], n=q[0], voz=voz)
        t4 = huecos(tr("Sal de aquí con {n}: lléval{lo} a {sitio}."), q[1], q[0], n=q[0], sitio=salida.nombre if salida else tr("un sitio seguro"))
        jefe = tr("{quien}").format(quien=quien) if s["quien"].get("tipo") == "rival" else None
        pasos = [{"tipo": "eliminar", "lugar": l.id, "texto": t1, "enemigos": self._fp_enemigos(banda, max(1, AJ.entero("rescate_oleada1")))}]
        if AJ.entero("rescate_oleada2") > 0:
            pasos.append({"tipo": "eliminar", "lugar": l.id, "ya": True, "texto": t2, "enemigos": self._fp_enemigos(banda, AJ.entero("rescate_oleada2"), jefe)})
        pasos.append({"tipo": "recoger", "lugar": l.id, "objeto": huecos(tr("{n}, atad{o} en un cuarto"), q[1], q[0], n=q[0]), "texto": t3,
                      "sonido": "fp_rehen", "rehen": True, "aparte": AJ("rescate_aparte")})
        if salida is not None:
            pasos.append({"tipo": "ir", "lugar": salida.id, "texto": t4})

        def hecho():
            if self.fp()["secuestro"]:
                if s["quien"].get("tipo") == "rival" and s["quien"].get("rid") is not None:
                    self.rv_vencido(s["quien"]["rid"])           # sin red: un fallo no deja al rival sin vencer en silencio (issue 123)
                elif banda:
                    self.cambiar_rep_banda(banda, -AJ("adelantar_rep"), hablar=False)
                self.fp_vuelve("rescate")
        self._empezar_repetible({"id": "rescatar_familia", "titulo": tr("Rescatar a {n}").format(n=q[0]), "lugar": l.id, "contador": "rescates_familia",
                                 "banda": banda, "pasos": pasos, "recompensa": {}, "al_completar": hecho})
        return True

    def fp_liberar(self, o):
        """Intro junto a tu familiar, en la misión del rescate: le desatas."""
        if o in self.objetos:
            self.objetos.remove(o)
        if getattr(o, "canal", None):
            o.canal.parar()
            o.canal = None
        o.recogido = True
        self.son("fp_liberar", cat="interfaz")
        s = self.fp()["secuestro"]
        if s:
            q = self.fp_quien_es(s["obj"]) or ("", "h")
            k = "frases_rescatado_hijo" if s["obj"]["tipo"] == "hijo" else "frases_rescatado"
            self.decir(huecos(AJ.frase(k), q[1], q[0], n=q[0]), True)
        if self.mision and self.mision.get("objeto") is o:
            self.mision["objeto"] = None
            self.mision["recogido"] = True

    # ------------------------------------------------------------------ vuelve, o le sueltan
    def _fp_vencido(self):
        s = self.fp()["secuestro"]
        if not s:
            return
        q = self.fp_quien_es(s["obj"]) or ("", "h")
        casa = self.fp_casa()
        sitio = (self.mapas.get(casa.mapa).nombre if casa is not None and self.mapas.get(casa.mapa) else self.mundo.nombre)
        self.son("fp_soltado", cat="interfaz")
        self.decir(huecos(AJ.frase("frases_vencido"), q[1], q[0], n=q[0], sitio=sitio), True)
        self.fp_vuelve("vencido")

    def fp_vuelve(self, como, previo=""):
        """Ha vuelto (pagando, rescatado, por la policía o soltado al acabar el plazo): las consecuencias en la familia."""
        d = self.fp()
        s = d["secuestro"]
        if not s:
            return
        obj = s["obj"]
        q = self.fp_quien_es(obj) or ("", "h")
        d["secuestro"] = None
        d["amenaza"] = None
        d["pendiente"] = None
        d["calma"] = self.dia + random.randint(*sorted((AJ.entero("calma_min"), AJ.entero("calma_max"))))
        d["historial"].append({"dia": self.dia, "como": como, "quien": s["quien"]["nombre"], "n": q[0]})
        del d["historial"][:-20]
        self.j.stats["familia_" + como] = self.j.stats.get("familia_" + como, 0) + 1
        if previo:
            self.decir(previo, True)
        self.son("fp_reencuentro", cat="interfaz")
        self.decir(huecos(AJ.frase("frases_vuelve_casa"), q[1], q[0], n=q[0]))
        pers = self.fp_pareja()
        if pers is not None:
            n = AJ("afinidad_" + como)
            if obj["tipo"] == "hijo" and n > 0:
                n = n / 2.0
            if n:
                self.sumar_afinidad(pers["id"], int(round(n)))
        if AJ("animo_" + como):
            self.cambiar_animo(AJ("animo_" + como))
        if como == "rescate" and AJ("fama_rescate"):
            self.cambiar_reputacion(AJ("fama_rescate"))
        hijos = [h for h in self.fam_hijos() if self.fam_contigo(h)] if self.fam_activa() else []
        if hijos and (obj["tipo"] == "hijo" or como == "vencido"):
            f = self.fam()
            f["alarma"] = float(f.get("alarma", 0.0)) + AJ("alarma_hijo") + (AJ("alarma_vencido") if como == "vencido" else 0)
        if como == "vencido":
            if AJ("fama_vencido"):
                self.j.reputacion = max(0.0, self.j.reputacion - AJ("fama_vencido"))
                self.son("fama", cat="interfaz")
                self.decir(AJ.frase("frases_vencido_fama") + " " + tr('Tu fama en la calle cambia: {reputacion_txt}.').format(reputacion_txt=self.reputacion_txt()))
            if obj["tipo"] == "hijo":
                h = next((x for x in self.fam_hijos() if x.get("id") == obj["id"]), None)
                if h is not None:
                    h["carino"] = max(0.0, min(100.0, float(h.get("carino", 50)) + AJ("carino_vencido")))
            if pers is not None and self._fp_te_deja(pers):
                return
        for h in hijos:
            try:
                if self.fam_etapa(h)["id"] in ("nino", "adolescente"):
                    self.decir(huecos(AJ.frase("frases_hijo_pregunta"), "m" if h.get("genero") == "m" else "h", h.get("nombre", ""), n=h.get("nombre", "")))
                    break
            except Exception:
                continue
        if pers is not None:
            self._fp_pedir(pers)

    def _fp_te_deja(self, pers):
        pid = pers["id"]
        r = self.relacion(pid)
        if int(r.get("afinidad", 0)) >= AJ("ruptura_afinidad"):
            return False
        self.decir(huecos(AJ.frase("frases_te_deja"), "m" if pers.get("genero") == "m" else "h", pers["nombre"], n=pers["nombre"]))
        try:
            if self.sep_separar(pid, "desgaste"):
                return True
        except Exception:
            pass
        self.son("ruptura", cat="interfaz")
        self.marcar_ruptura(r)
        self.j.pareja = ""
        if self.j.convive == pid:
            self.fin_convivencia("sola", callar=True)
        return True

    # ------------------------------------------------------------------ después: lo que te pide tu pareja
    def _fp_pedir(self, pers):
        casa = self.fp_casa()
        tipo = random.choice(["calle", "lejos"]) if casa is not None else "calle"
        d = self.fp()
        d["peticion"] = {"tipo": tipo, "pid": pers["id"], "dia": self.dia, "hasta": self.dia + AJ.entero("peticion_dias"),
                         "mapa": casa.mapa if casa is not None else "", "prometido": None}
        self.decir(huecos(AJ.frase("frases_peticion_" + tipo), "m" if pers.get("genero") == "m" else "h", pers["nombre"], n=pers["nombre"])
                   + " " + tr("Contéstale en el móvil: La calle y la policía, Los tuyos en peligro."))

    def fp_peticion_txt(self):
        pe = self.fp()["peticion"]
        if not pe:
            return ""
        pers = self.persona_social(pe["pid"])
        n = pers["nombre"] if pers else tr("tu pareja")
        que = tr("que dejes la calle") if pe["tipo"] == "calle" else tr("que os vayáis a vivir a otra localidad")
        if pe.get("prometido") is None:
            return tr("{n} te pide {que}").format(n=n, que=que)
        return tr("Le prometiste a {n} {que}: tienes hasta el día {dia}").format(n=n, que=que, dia=pe["hasta"])

    def fp_responder(self, si):
        d = self.fp()
        pe = d["peticion"]
        if not pe or pe.get("prometido") is not None:
            return ""
        pers = self.persona_social(pe["pid"])
        if pers is None:
            d["peticion"] = None
            return ""
        g = "m" if pers.get("genero") == "m" else "h"
        if si:
            pe["prometido"] = True
            pe["dia"] = self.dia
            if AJ("peticion_si"):
                self.sumar_afinidad(pers["id"], AJ.entero("peticion_si"))
            return huecos(AJ.frase("frases_peticion_si"), g, pers["nombre"], n=pers["nombre"])
        d["peticion"] = None
        if AJ("peticion_no"):
            self.sumar_afinidad(pers["id"], -AJ.entero("peticion_no"))
        return huecos(AJ.frase("frases_peticion_no"), g, pers["nombre"], n=pers["nombre"])

    def _fp_apuntar_delitos(self):
        d = self.fp()
        try:
            dd = self.cm()["delitos_dia"]
        except Exception:
            return
        for k, v in dd.items():
            if str(k).lstrip("-").isdigit() and int(v or 0) > 0:
                d["ult_delito"] = max(int(d.get("ult_delito", -999)), int(k))

    def _fp_peticion_dia(self):
        d = self.fp()
        pe = d["peticion"]
        if not pe:
            return
        pers = self.persona_social(pe["pid"])
        if pers is None or self.j.pareja != pe["pid"]:
            d["peticion"] = None
            return
        g = "m" if pers.get("genero") == "m" else "h"
        if pe.get("prometido") is None:
            if self.dia > int(pe["hasta"]):
                d["peticion"] = None                             # no le contestaste: se lo queda dentro
            return
        falla = False
        if pe["tipo"] == "calle" and int(d.get("ult_delito", -999)) >= int(pe["dia"]):
            falla = True
        cumple = False
        if pe["tipo"] == "lejos":
            casa = self.fp_casa()
            cumple = casa is not None and casa.mapa != pe.get("mapa")
        elif self.dia > int(pe["hasta"]) and not falla:
            cumple = True
        if falla or (pe["tipo"] == "lejos" and self.dia > int(pe["hasta"]) and not cumple):
            d["peticion"] = None
            if AJ("peticion_falla"):
                self.sumar_afinidad(pers["id"], -AJ.entero("peticion_falla"))
            self.decir(huecos(AJ.frase("frases_peticion_falla"), g, pers["nombre"], n=pers["nombre"]))
        elif cumple:
            d["peticion"] = None
            if AJ("peticion_cumple"):
                self.sumar_afinidad(pers["id"], AJ.entero("peticion_cumple"))
            self.cambiar_animo(4)
            self.decir(huecos(AJ.frase("frases_peticion_cumple"), g, pers["nombre"], n=pers["nombre"]))

    # ------------------------------------------------------------------ proteger la casa y mandarles fuera
    def fp_guardian(self):
        bid = self.fp()["guardian"]
        if bid is None:
            return None
        f = self.banda_ficha(bid)
        if f is None:
            self.fp()["guardian"] = None
        return f

    def fp_proteger(self, f):
        d = self.fp()
        d["guardian"] = f["id"]
        self.son("fp_proteger", cat="interfaz")
        return AJ.frase("frases_proteger", guardian=f["n"], euros=AJ.entero("proteger_euros"))

    def fp_dejar_proteger(self):
        f = self.fp_guardian()
        self.fp()["guardian"] = None
        return AJ.frase("frases_proteger_fin", guardian=f["n"]) if f else ""

    def _fp_guardian_dia(self):
        f = self.fp_guardian()
        if f is None:
            return
        e = AJ.entero("proteger_euros")
        if e <= 0:
            return
        if self.j.dinero >= e:
            self.j.dinero -= e
        elif self.j.banco >= e:
            self.j.banco -= e
        else:
            self.fp()["guardian"] = None
            self.decir(AJ.frase("frases_proteger_impago", guardian=f["n"]))

    def fp_fuera(self, h=None):
        """¿Está tu familia fuera unos días?"""
        return activo(self) and self.dia <= int(self.fp()["fuera"])

    def fp_retenido(self, tipo, ident=None):
        """El secuestro si la persona de ese tipo («pareja» o «hijo») y con ese identificador (o cualquiera, sin él) está
        en manos de quien se la llevó; None si no. Mientras tanto no está en casa, ni contigo, ni coge el móvil."""
        s = self.fp()["secuestro"]
        if not s or (s.get("obj") or {}).get("tipo") != tipo:
            return None
        return s if ident is None or s["obj"].get("id") == ident else None

    def fp_retenido_txt(self, s=None):
        """Lo que se dice de quien sigue secuestrado: con quién, el plazo que queda y dónde se decide cómo traerle."""
        s = s or self.fp()["secuestro"]
        if not s:
            return ""
        q = self.fp_quien_es(s["obj"]) or (tr("tu familiar"), "h")
        return AJ.frase("frases_retenido", n=q[0], quien=s["quien"]["nombre"], horas=_cuantas_horas(self.fp_minutos()))

    def fp_casa_vacia_txt(self, s=None):
        """Al entrar en casa con tu pareja secuestrada: nadie te recibe."""
        s = s or self.fp()["secuestro"]
        if not s:
            return ""
        q = self.fp_quien_es(s["obj"]) or (tr("tu familiar"), "h")
        return AJ.frase("frases_casa_vacia", n=q[0]) + " " + self.fp_retenido_txt(s)

    def fp_no_contesta_txt(self, s=None):
        """Por el móvil: no lo coge."""
        s = s or self.fp()["secuestro"]
        if not s:
            return ""
        q = self.fp_quien_es(s["obj"]) or (tr("tu familiar"), "h")
        return AJ.frase("frases_no_contesta", n=q[0]) + " " + self.fp_retenido_txt(s)

    def fp_mandar_fuera(self):
        d = self.fp()
        d["fuera"] = self.dia + AJ.entero("fuera_dias")
        d["fuera_sitio"] = AJ.frase("sitios_fuera")
        self.son("fp_fuera", cat="interfaz")
        return AJ.frase("frases_fuera", sitio=d["fuera_sitio"])

    def fp_traer(self):
        d = self.fp()
        if self.dia > int(d["fuera"]):
            return ""
        d["fuera"] = self.dia - 1
        self.son("fp_reencuentro", cat="interfaz")
        return AJ.frase("frases_fuera_vuelve")

    def _fp_fuera_dia(self):
        d = self.fp()
        fuera = int(d["fuera"])
        if fuera <= 0:
            return
        if self.dia == fuera + 1:
            d["fuera"] = 0
            self.son("fp_reencuentro", cat="interfaz")
            self.decir(AJ.frase("frases_fuera_vuelve"))
            return
        if self.dia > fuera:
            d["fuera"] = 0
            return
        pers = self.fp_pareja()                                  # lo notan: echan de menos su casa
        if pers is not None and AJ("fuera_afinidad"):
            self.sumar_afinidad(pers["id"], -AJ.entero("fuera_afinidad"))
        if self.fam_activa():
            for h in self.fam_hijos():
                if not self.fam_es_adulto(h):
                    h["carino"] = max(0.0, float(h.get("carino", 50)) - AJ("fuera_carino"))
        if AJ("fuera_animo"):
            self.cambiar_animo(-AJ.entero("fuera_animo"))
        if pers is not None and random.random() < 0.5:
            self.decir(huecos(AJ.frase("frases_fuera_nota"), "m" if pers.get("genero") == "m" else "h", pers["nombre"], n=pers["nombre"]))

    # ------------------------------------------------------------------ hablar con ellos, adelantarte o denunciar
    def fp_hablar_euros(self):
        return int(round(AJ("hablar_euros") * (1.0 + self.j.reputacion / 200.0) / 100.0)) * 100

    def fp_hablar(self):
        d = self.fp()
        a = d["amenaza"]
        if not a or not a.get("sabido"):
            return ""
        e = self.fp_hablar_euros()
        if not self.pagar(e):
            return ""
        quien = a["quien"]["nombre"]
        banda = a["quien"].get("banda")
        prob = AJ("hablar_ok") + (self.rep_banda(banda) / 4.0 if banda else 0.0)
        if random.random() * 100 < prob:
            if banda and AJ("hablar_rep"):
                self.cambiar_rep_banda(banda, AJ("hablar_rep"), hablar=False)
            self.son("trato", cat="interfaz", vol=0.6)
            self._fp_fin_amenaza()
            return AJ.frase("frases_hablar_ok", quien=quien)
        self.j.dinero += e                                       # no cogen tu dinero
        a["siguiente"] = self.dia
        self.son("rechazo", cat="interfaz")
        return AJ.frase("frases_hablar_no", quien=quien)

    def fp_motivo_adelantar(self):
        a = self.fp()["amenaza"]
        if not a or not a.get("sabido"):
            return tr("nadie os amenaza")
        if self.mundo.tipo not in ("ciudad", "pueblo"):
            return tr("los escondites están en las ciudades y los pueblos: ve a uno")
        if self.mision or self.trabajo or getattr(self, "guerra", None):
            return tr("termina antes lo que tienes entre manos")
        if self.j.estrellas:
            return tr("con la policía detrás no es momento")
        return ""

    def fp_adelantar(self):
        """Golpeas primero: el escondite de quien os amenaza. Reutiliza la misión de las conspiraciones."""
        motivo = self.fp_motivo_adelantar()
        if motivo:
            self.app.son("error")
            self.decir(motivo[:1].upper() + motivo[1:] + ".", True)
            return False
        a = self.fp()["amenaza"]
        quien = a["quien"]
        l = self._fp_lugar(AJ.lista("tipos_escondite"), self.mundo.id)
        if l is None:
            return False
        banda = quien.get("banda") or ""
        jefe = quien["nombre"] if quien.get("tipo") == "rival" else (tr("El jefe de {banda}").format(banda=banda) if banda and random.random() * 100 < AJ("jefe_pct") else None)
        texto = tr("Los de {quien} se esconden en {lugar}. Ve allí y acaba con ellos antes de que vayan a por los tuyos.").format(quien=quien["nombre"], lugar=l.nombre)

        def hecho():
            aa = self.fp()["amenaza"]
            if aa is not None and aa["quien"]["nombre"] == quien["nombre"]:
                self._fp_fin_amenaza(AJ.frase("frases_adelanta_ok", quien=quien["nombre"]))
            if quien.get("tipo") == "rival" and quien.get("rid") is not None:
                self.rv_vencido(quien["rid"])                    # sin red (issue 123)
            elif banda:
                self.cambiar_rep_banda(banda, -AJ("adelantar_rep"), hablar=False)
                if jefe:
                    self.cs_jefe_caido(banda)
        self._empezar_repetible({"id": "adelantar_familia", "titulo": tr("Proteger a los tuyos: golpear primero a {quien}").format(quien=quien["nombre"]),
                                 "lugar": l.id, "contador": "golpes_adelantados", "banda": banda,
                                 "pasos": [{"tipo": "eliminar", "lugar": l.id, "texto": texto,
                                            "enemigos": self._fp_enemigos(banda, max(2, AJ.entero("adelantar_enemigos")), jefe)}],
                                 "recompensa": {"dinero": AJ.entero("adelantar_paga")}, "al_completar": hecho})
        return True

    def fp_denunciar(self):
        d = self.fp()
        a = d["amenaza"]
        if not a or not a.get("sabido"):
            return ""
        d["amenaza"] = None
        d["pendiente"] = None
        d["policia"] = self.dia + AJ.entero("denuncia_dias")
        d["calma"] = d["policia"]
        self.son("fp_denuncia", cat="interfaz", vol=0.5)
        try:
            self.vg_subir(AJ("denuncia_vigilancia"))
        except Exception:
            pass
        return AJ.frase("frases_denuncia")

    # ------------------------------------------------------------------ lo que se dice en el móvil
    def fp_estado_txt(self):
        d = self.fp()
        s = d["secuestro"]
        if s:
            q = self.fp_quien_es(s["obj"]) or (tr("tu familiar"), "h")
            t = tr("Tienen a {n}: {quien}. Piden {euros} euros. Quedan {horas}.").format(n=q[0], quien=s["quien"]["nombre"], euros=s["euros"],
                                                                                       horas=_cuantas_horas(self.fp_minutos()))
            if s.get("entrega"):
                l = self.lug(s["entrega"]["lugar"])
                t += " " + tr("La entrega, de noche, en {lugar}.").format(lugar=l.nombre if l else "")
            return t
        a = d["amenaza"]
        if a and a.get("sabido"):
            q = self.fp_quien_es(a["obj"])
            if q:
                claro = (tr("solo preguntan"), tr("empiezan a dejarse ver"), tr("ya no se esconden"), tr("van en serio"))[max(0, min(3, int(a["nivel"])))]
                return tr("{quien} va a por {n}, porque {motivo}: {claro}.").format(quien=a["quien"]["nombre"], n=q[0], motivo=a["quien"].get("motivo", ""), claro=claro)
        if self.fp_fuera():
            return tr("Tu familia está fuera, {sitio}, hasta el día {dia}.").format(sitio=d.get("fuera_sitio", ""), dia=d["fuera"])
        return tr("Nadie os amenaza.")


# ====================================================================== el móvil
def opcion_movil(p, Opcion_):
    """La entrada en La calle y la policía (menus_crimen.py)."""
    if not activo(p):
        return None
    return Opcion_(lambda: tr("Los tuyos en peligro: ") + p.fp_estado_txt(), lambda: menu(p),
                   ayuda=tr("Quién os amenaza a tu familia y a ti y por qué, el riesgo que corren los tuyos y lo que puedes hacer: protegerles, mandarles fuera, "
                            "hablar con quien os amenaza, adelantarte o denunciar. Si se llevan a alguien, aquí decides cómo traerle de vuelta."))


def menu(p):
    from .menus import Menu, Opcion
    app = p.app

    def hecho(f):
        def g():
            t = f()
            if t:
                app.decir(t, True)
            if app.pila and app.pila[-1] is m:
                m.refrescar(False)
        return g

    def al_juego(f):
        def g():
            while len(app.pila) > 1 and app.pila[-1] is not p:
                app.pila.pop()
            f()
        return g

    def ops():
        d = p.fp()
        lista = [Opcion(lambda: p.fp_estado_txt(), ayuda=tr("Lo que sabes ahora mismo. Con informantes (Territorios, Defensa de tus barrios) te enteras antes."))]
        lista.append(Opcion(lambda: p.fp_riesgo_txt(), ayuda=tr("Por qué corren peligro los tuyos: las bandas a las que quitaste barrios o con las que estás enfrentad[o|a], "
                                                                 "los rivales, tu fama y tu búsqueda. Lo baja una tregua, dejar la calle, vivir lejos o proteger la casa.")))
        s = d["secuestro"]
        if s:
            q = p.fp_quien_es(s["obj"]) or (tr("tu familiar"), "h")
            lista.append(Opcion(tr("Pagar el rescate: {euros} euros, en mano").format(euros=s["euros"]), hecho(p.fp_pagar),
                                ayuda=tr("Te dicen un sitio y el GPS te lleva. La entrega es de noche y a pie, con el dinero encima: sácalo antes del banco. "
                                         "Si llegas con la policía detrás o con tu gente a la vista, puede salir mal.")))
            if not s.get("negociado"):
                lista.append(Opcion(tr("Negociar el rescate"), hecho(p.fp_negociar),
                                    ayuda=tr("Una sola vez. Rebajan más cuanto más te temen en la calle, pero pueden endurecer el plazo.")))
            lista.append(Opcion(huecos(tr("Rescatar a {n}: asaltar su escondite"), q[1], q[0], n=q[0]), al_juego(p.fp_rescatar),
                                ayuda=tr("Una misión: llegar, aguantar dos oleadas de los suyos, encontrar a tu familiar por su voz y liberarle con Intro, y salir. "
                                         "Un hijo está siempre en un cuarto aparte, lejos de los tiros.")))
            if not s.get("policia"):
                lista.append(Opcion(tr("Llamar a la policía"), hecho(p.fp_llamar_policia),
                                    ayuda=tr("Pueden rescatarle, más fácil si no te buscan y si los vecinos te aprecian. Pero investigan tu vida, y la banda sabrá que hablaste.")))
        else:
            a = d["amenaza"]
            if a and a.get("sabido"):
                quien = a["quien"]["nombre"]
                lista.append(Opcion(tr("Hablar con {quien}: {euros} euros para que os dejen en paz").format(quien=quien, euros=p.fp_hablar_euros()), hecho(p.fp_hablar),
                                    ayuda=tr("Si aceptan, dejan en paz a los tuyos. Si no, se quedan sin tu dinero, pero tienen más prisa.")))
                banda = a["quien"].get("banda")
                if banda and a["quien"].get("tipo") == "banda" and p.rec_nivel():
                    from . import pactos
                    lista.append(Opcion(tr("Pedir una tregua a {banda}").format(banda=banda), lambda: pactos.menu_tregua(p, banda, al_volver=lambda: m.refrescar(False)),
                                        ayuda=tr("La tregua de siempre (Territorios): mientras dura, esa banda no va a por los tuyos.")))
                lista.append(Opcion(tr("Adelantarte: asaltar su escondite"), al_juego(p.fp_adelantar),
                                    ayuda=tr("Una misión contra su escondite. Si la cumples, se acabó la amenaza.")))
                lista.append(Opcion(tr("Denunciar a la policía"), hecho(p.fp_denunciar),
                                    ayuda=tr("Una patrulla vigila tu casa unos días y la amenaza se acaba, pero la policía se fija más en ti.")))
            f = p.fp_guardian()
            if f is None:
                lista.append(Opcion(tr("Poner a alguien de los tuyos a proteger la casa: {euros} euros al día").format(euros=AJ.entero("proteger_euros")),
                                    lambda: menu_proteger(p, m),
                                    ayuda=tr("Alguien de tu banda vigila tu casa día y noche: baja el riesgo y puede parar un secuestro. Cuanto más leal, mejor; "
                                             "uno poco leal puede venderte.")))
            else:
                lista.append(Opcion(tr("{n} protege tu casa: dejar de hacerlo").format(n=f["n"]), hecho(p.fp_dejar_proteger),
                                    ayuda=tr("Deja de vigilar tu casa y de cobrar por ello.")))
            if p.fp_fuera():
                lista.append(Opcion(tr("Que vuelva tu familia ya"), hecho(p.fp_traer), ayuda=tr("Vuelven hoy mismo a casa.")))
            elif p.fp_objetivos():
                lista.append(Opcion(tr("Mandar a tu familia fuera unos días"), hecho(p.fp_mandar_fuera),
                                    ayuda=tr("Se van {n} días a casa de familiares: si vienen a por ellos, no encuentran a nadie. Pero lo notan: echan de menos su casa.").format(
                                        n=AJ.entero("fuera_dias"))))
        pe = d["peticion"]
        if pe:
            if pe.get("prometido") is None:
                lista.append(Opcion(lambda: p.fp_peticion_txt() + ": " + tr("prometérselo"), hecho(lambda: p.fp_responder(True)),
                                    ayuda=tr("Si lo cumples, os acerca; si no, lo sabrá.")))
                lista.append(Opcion(tr("Decirle que no"), hecho(lambda: p.fp_responder(False)), ayuda=tr("Le duele, pero es sincero.")))
            else:
                lista.append(Opcion(lambda: p.fp_peticion_txt(), ayuda=tr("Lo que le prometiste.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Los tuyos en peligro"), ops)
    app.abrir(m)
    return m


def menu_proteger(p, padre=None):
    from .menus import Menu, Opcion
    app = p.app

    def elegir(f):
        def g():
            app.cerrar(mm)
            app.decir(p.fp_proteger(f), True)
            if padre is not None and app.pila and app.pila[-1] is padre:
                padre.refrescar(False)
        return g
    fichas = [f for f in p.banda_fichas() if int(f.get("baja", 0) or 0) < p.dia]
    if not fichas:
        app.son("error")
        app.decir(tr("No tienes a nadie en tu banda. Recluta gente antes."), True)
        return None
    ops = [Opcion(tr("{n}: {animo}").format(n=f["n"], animo=p.estado_animo_banda(f)), elegir(f),
                  ayuda=tr("Su lealtad, {l} de 100. Cuanto más leal, más fácil que pare un golpe; uno muy quemado puede venderte.").format(l=int(f.get("lealtad", 50))))
           for f in fichas]
    ops.append(Opcion(tr("Volver"), lambda: app.cerrar(mm)))
    mm = Menu(app, tr("Quién protege tu casa"), ops)
    app.abrir(mm)
    return mm


configurar({})
