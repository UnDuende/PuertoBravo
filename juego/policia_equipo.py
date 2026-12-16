"""La policía, por los dos lados: rendirte con la búsqueda alta y, de agente, el compañero de patrulla, lo que da el
rango y la cámara corporal.

Es un subsistema (p.sis.policia_equipo) al que llaman la calle (calle.py, con las manos arriba), la persecución
(combate.py, al subir la búsqueda), el oficio de policía (agente.py y agente_servicio.py) y la unidad contra las bandas
(policia_bandas.py):

- Rendirse. Con la búsqueda que sea, Mayúsculas H levanta las manos y la policía deja de disparar. Si el agente que viene
  a por ti no llega (una esquina, un coche en medio), al cabo de unos segundos otro te esposa: nadie se queda con las
  manos arriba para siempre. Al llegar al nivel tres, cuando ya disparan, el juego dice cómo rendirse.
- El compañero o la compañera de patrulla (opción «De agente, patrullar con compañero»). Va contigo en el coche y a pie
  te sigue. Si corres detrás de alguien y dejas lejos la patrulla, va a por ella y te la trae para subir al detenido.
  Con patrulla fija, por el rango, es siempre la misma persona. Por la emisora le das órdenes (patrulla_ordenes.py).
- Lo que da el rango (opción «De agente, el rango, los detenidos vivos y el informe»). Con rango, patrulla fija (un coche
  reforzado y el mismo compañero), mejor equipo al empezar el turno (lo que diga equipo_armas y un chaleco) y, más
  arriba, un escuadrón que te acompaña en las redadas y contra los cabecillas de las bandas. Cada detenido vivo se paga
  aparte, y cada baja queda en un informe con su motivo, que se lee en la comisaría.
- La cámara corporal (opción «De agente, la cámara corporal y las denuncias»). La enciendes y la apagas tú (Mayúsculas J,
  en la emisora, o en la comisaría). Tras un aviso, a veces alguien te denuncia o te quiere chantajear por hacer tu
  trabajo: si el aviso quedó grabado, la grabación lo desmiente. Pero lo que hagas mal con ella encendida también queda
  grabado: asuntos internos lo investiga, no te lo perdona y la paga de ese aviso queda retenida.

Los números y las frases, en vida.json, sección policia_equipo. Lo que se guarda, en j.policia_equipo
(estado_policia_equipo.py). Solo jugando en solitario, como el oficio.
"""
import random

from .i18n import tr
from . import gente as G
from .agente import AJ as AG
from .ajustes import Ajustes
from .entidades import Persona
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

COMPANERO = ("no", "al_azar", "companero", "companera")
DENUNCIAS = ("pocas", "normal", "muchas")
OPERACIONES_ESCUADRON = ("redada", "cabecilla")

AJ = Ajustes("policia_equipo", {
    # rendirse con las manos arriba
    "rendicion_espera": 20, "rendicion_metros": 10,
    # el compañero o la compañera de patrulla
    "companero_metros": 35, "companero_trae_min": 6, "companero_trae_max": 40, "companero_trae_vel": 9, "companero_vel": 5.6,
    # una unidad que recoge a los detenidos que no caben o que esperan lejos de tu patrulla
    "recogida_llegada": 25, "recogida_paga": 50,
    # lo que da el rango (0 es agente en prácticas)
    "rango_patrulla_fija": 3, "patrulla_fija_blindaje": 160, "rango_equipo": 2, "equipo_chaleco": 50, "equipo_municion": 36,
    "rango_escuadron": 4, "escuadron_n": 3, "escuadron_salud": 140, "vivo_extra": 25,
    # la cámara corporal y las denuncias
    "denuncia_pct": 20, "denuncia_pocas": 50, "denuncia_muchas": 200, "denuncia_min": 15, "denuncia_max": 40,
    "chantaje_pct": 50, "chantaje_euros": 300, "denuncia_prospera": 40,
    # las órdenes al compañero o la compañera por la emisora (patrulla_ordenes.py)
    "orden_persigue_vel": 6.4, "orden_alcance": 1.8, "orden_forcejeo": 2.5, "orden_reduce_pct": 70, "orden_informe_cada": 10,
    "orden_patrulla_metros": 18, "orden_patrulla_vel": 12,
    # el conductor que se va tras la multa o el aviso (agente_servicio.py)
    "conductor_vel_min": 8, "conductor_vel_max": 12, "conductor_salud_min": 20,
    # el arma de servicio que da el armero al entrar de servicio, con su munición de reserva
    "servicio_municion": 24,
    # quien patrulla contigo te defiende y te ayuda a reducir a quien se resiste (patrulla_ordenes.py)
    "defiende_metros": 18, "defiende_cada": 1.6, "defiende_acierto": 45, "defiende_dano": 12, "defiende_aviso_cada": 15,
    "ayuda_metros": 8, "ayuda_forcejeo": 3.0, "ayuda_reduce_pct": 45, "ayuda_espera": 10,
    # lo que sueltan los caídos y lo que quitas al desarmar, como pruebas para la comisaría (policia_pruebas.py)
    "pruebas_max": 40, "pruebas_paga_arma": 40, "pruebas_paga_objeto": 15, "pruebas_dinero_pct": 10, "pruebas_por_servicio": 5,
    # el coche patrulla de las operaciones contra las bandas (patrulla_operacion.py)
    "operacion_devolver_metros": 45,
}, {
    "companeros": [tr("Julián Ortega"), tr("Marcos Ibarra"), tr("Tomás Llorente"), tr("Rafael Montes")],
    "companeras": [tr("Lucía Benavides"), tr("Marta Quiroga"), tr("Elena Soto"), tr("Carmen Rius")],
    "trato_companero": [tr("tu compañero")],
    "trato_companera": [tr("tu compañera")],
    "agentes_escuadron": [tr("el agente Robles"), tr("la agente Lozano"), tr("el agente Cid"), tr("la agente Prieto"), tr("el agente Medina"), tr("la agente Varela")],
    "denunciantes": [tr("El detenido"), tr("Una vecina que lo vio desde el portal"), tr("Un vecino que pasaba"), tr("La hermana del detenido")],
    "equipo_armas": ["pistola"],
    "nombre_chaleco": [tr("un chaleco antibalas")],
    "nombre_patrulla_fija": [tr("Tu patrulla fija")],
    "frases_rendirse_pista": [tr("Con este nivel ya no vienen a esposarte: disparan. Si quieres que te detengan, para, quédate quiet[o|a] y pulsa Mayúsculas H "
                                 "con un agente cerca: dejan de disparar y vienen a ponerte las esposas.")],
    "frases_rendicion_llega": [tr("Un agente da la vuelta a lo que le cortaba el paso, llega hasta ti con las manos arriba y te pone las esposas."),
                               tr("Por detrás llega otro agente, te baja los brazos a la espalda y te esposa.")],
    "frases_turno_companero": [tr("Hoy patrullas con {nombre}, {quien}: va contigo en el coche y a pie te sigue. Si corres detrás de alguien y dejas lejos la patrulla, "
                                  "va a por ella y te la trae para subir al detenido.")],
    "frases_trae": [tr("{nombre}: «Quédate con él, voy a por la patrulla». Sale corriendo hacia el coche."),
                    tr("{nombre}, por la emisora: «Te llevo el coche, no te muevas de ahí».")],
    "frases_trae_llega": [tr("{nombre} llega con la patrulla y para a tu lado: {situar}. Sube a los detenidos con Intro."),
                          tr("Frenazo a tu lado: {nombre} te trae la patrulla. {situar}. Intro junto a ella para meter detrás a los detenidos.")],
    "frases_companero_caido": [tr("{nombre} ha caído. La central manda una ambulancia; terminas el turno sin compañía.")],
    "frases_lleno_queda": [tr("{nombre} no cabe: la patrulla está llena, con {plazas} detrás como mucho. Pide por la emisora, con Mayúsculas J, una unidad que venga a "
                              "recogerle, y él la espera esposado donde está; o vuelve a por él en otro viaje. Si te vas sin más, se escapará.")],
    "frases_recogida_pedida": [tr("Central: recibido. Mandamos una unidad a recoger a {nombres}; llega en unos {segundos} segundos. Esperan esposados donde están."),
                               tr("Central: una unidad va para allá a por {nombres}. Unos {segundos} segundos.")],
    "frases_recogida_llega": [tr("Llega la unidad con la sirena y se lleva a {nombres} a comisaría. El traslado se paga en parte."),
                              tr("La unidad de recogida se hace cargo de {nombres}. Firmas el parte; te pagan una parte del traslado.")],
    "frases_recogida_no": [tr("Central: no tiene a nadie esposado esperando fuera del coche. La unidad se pide con detenidos a tu cargo que no van en la patrulla.")],
    "frases_patrulla_fija": [tr("Con tu rango tienes patrulla fija: un coche patrulla reforzado, siempre el mismo, y la misma persona de compañera de patrulla si la llevas.")],
    "frases_equipo": [tr("El armero te da el equipo de tu rango: {lista}. Las armas se devuelven al acabar el turno.")],
    "frases_escuadron": [tr("Te acompaña el escuadrón de la unidad contra las bandas: {nombres}. Te siguen y disparan a los de la banda; se retiran al acabar la operación.")],
    "frases_escuadron_fin": [tr("El escuadrón vuelve a comisaría.")],
    "frases_vivos": [tr("Por traerlos vivos, {euros} euros más."), tr("La central valora que vengan vivos: {euros} euros más.")],
    "frases_informe": [tr("Informe de la baja: {nombre}. Motivo: {motivo}.")],
    "motivo_resistia": [tr("se resistía y te atacó; la fuerza estaba justificada")],
    "motivo_rendido": [tr("se había rendido o no se resistía; asuntos internos lo revisa")],
    "frases_camara_estado": [tr("Tu cámara corporal está {estado}: se enciende y se apaga en la emisora, con Mayúsculas J, o en la comisaría.")],
    "frases_camara_on": [tr("Enciendes la cámara corporal: un pitido y una luz roja en el pecho. Desde ahora graba todo lo que pasa a tu alrededor.")],
    "frases_camara_off": [tr("Apagas la cámara corporal. Lo que pase desde ahora no queda grabado, ni para bien ni para mal.")],
    "frases_camara_investiga": [tr("Tu cámara corporal lo ha grabado todo: asuntos internos abre una investigación y retiene la paga de este aviso.")],
    "frases_camara_falta": [tr("Tu cámara corporal lo ha grabado: asuntos internos abre una investigación.")],
    "frases_chantaje": [tr("{nombre} te para por la calle: dice que te pasaste en el último aviso y que, si no le das {euros} euros, te denuncia.")],
    "frases_chantaje_grabado": [tr("{nombre} te para por la calle para pedirte dinero a cambio de no denunciarte. Le dices que tu cámara corporal lo grabó todo y se va sin decir nada.")],
    "frases_pagas": [tr("Le das {euros} euros. Se los guarda y se va. Asuntos internos no se ha enterado... de momento.")],
    "frases_denuncia": [tr("{nombre} ha puesto una denuncia contra ti por abuso en el último aviso.")],
    "frases_denuncia_grabada": [tr("La grabación de tu cámara corporal lo desmiente: asuntos internos archiva la denuncia.")],
    "frases_denuncia_archivada": [tr("Sin grabación es tu palabra contra la suya. Esta vez asuntos internos la archiva por falta de pruebas.")],
    "motivo_denuncia": [tr("una denuncia por abuso que no pudiste rebatir sin grabación")],
    "motivo_investigacion": [tr("lo que grabó tu cámara corporal")],
    "frases_orden_conmigo": [tr("{nombre}: «Voy contigo». Se pone a tu lado y te sigue a pie.")],
    "frases_orden_patrulla": [tr("{nombre}: «Cojo el coche y voy detrás de ti». Se sube a la patrulla y arranca."),
                              tr("{nombre}: «Te sigo con la patrulla, tú a lo tuyo». Arranca el coche.")],
    "frases_orden_espera": [tr("{nombre}: «Aquí te espero». Se queda donde está.")],
    "frases_orden_detener": [tr("{nombre}: «Voy a por {sospechoso}». Sale corriendo detrás."), tr("{nombre}: «{sospechoso} es mío. Tú a por los demás»."),
                             tr("{nombre}, por la emisora: «Recibido, me encargo de {sospechoso}».")],
    "frases_persigue_informe": [tr("{nombre}, por la emisora: «Sigo a {sospechoso}, a {metros} metros»."),
                                tr("{nombre}, por la emisora: «Voy detrás de {sospechoso}; me saca {metros} metros»."),
                                tr("{nombre}, jadeando por la emisora: «No le pierdo: {metros} metros».")],
    "frases_forcejeo": [tr("{nombre}: «¡Quieto, policía!». Se le echa encima a {sospechoso} y forcejean."),
                        tr("{nombre} alcanza a {sospechoso} y lo agarra del brazo: forcejean en el suelo.")],
    "frases_se_suelta": [tr("{nombre}, por la emisora: «¡Se me ha soltado! Sigo detrás de {sospechoso}»."),
                         tr("{sospechoso} se zafa de {nombre} y vuelve a correr.")],
    "frases_companero_detiene": [tr("{nombre}, por la emisora: «Tengo a {sospechoso}, esposado. Una unidad se lo lleva»."),
                                 tr("{nombre}, por la emisora: «{sospechoso} detenido. Lo entrego a la unidad y voy contigo».")],
    "frases_companero_pierde": [tr("{nombre}, por la emisora: «Le he perdido. {sospechoso} se me ha escapado»."),
                                tr("{nombre}, por la emisora: «Nada, {sospechoso} se ha esfumado. Vuelvo contigo».")],
    "frases_objetivo_fuera": [tr("{nombre}, por la emisora: «Con {sospechoso} ya no hace falta. Vuelvo contigo».")],
    "frases_estado_conmigo": [tr("{nombre}: «Aquí, a tu lado. Tú dirás».")],
    "frases_estado_coche": [tr("{nombre}: «Aquí, en el coche contigo».")],
    "frases_estado_patrulla": [tr("{nombre}, por la emisora: «Voy en la patrulla detrás de ti, a {metros} metros».")],
    "frases_estado_espera": [tr("{nombre}, por la emisora: «Sigo donde me dejaste, a {metros} metros de ti».")],
    "frases_estado_persigue": [tr("{nombre}, por la emisora: «Detrás de {sospechoso}, a {metros} metros. Le voy cogiendo».")],
    "frases_estado_trae": [tr("{nombre}, por la emisora: «Voy con el coche, llego enseguida».")],
    "frases_conductor_marcha": [tr("El conductor sube la ventanilla, pone el intermitente y se incorpora despacio a la calzada."),
                                tr("Arranca, levanta una mano a modo de despedida y se aleja calle abajo, esta vez sin prisas.")],
    "servicio_armas": ["pistola"],
    "frases_arma_servicio": [tr("El armero te entrega el arma de servicio: {lista}. Firmas el libro; se devuelve al acabar el turno."),
                             tr("Recoges el arma reglamentaria del turno: {lista}. Al acabar, vuelve al armero.")],
    "frases_arma_servicio_tuya": [tr("Llevas tu {arma}: el armero te llena el cargador y te presta {balas} balas de reserva para el turno.")],
    "frases_municion_devuelta": [tr("Devuelves en el armero las balas de reserva que te prestaron: {lista}.")],
    "frases_defiende": [tr("{nombre}: «¡Policía, quieto!». Dispara a {agresor}, que iba a por ti."),
                        tr("{nombre} desenfunda y abre fuego contra {agresor} para cubrirte."),
                        tr("{nombre}: «¡Te cubro!». Dispara a {agresor}.")],
    "frases_ayuda_va": [tr("{nombre}: «¡Te echo una mano!». Se lanza a por {sospechoso}."),
                        tr("{nombre} se echa encima de {sospechoso} para sujetarle.")],
    "frases_ayuda_reduce": [tr("{nombre} reduce a {sospechoso} contra el suelo: «¡Ya está! Espósale tú». Acércate y pulsa Intro."),
                            tr("{nombre} le retuerce el brazo a {sospechoso} y le deja de rodillas: «Tuyo». Acércate y pulsa Intro para esposarle.")],
    "frases_ayuda_suelta": [tr("{sospechoso} se zafa de {nombre}: «¡Se me ha soltado!»."),
                            tr("{nombre} no puede con {sospechoso}, que se suelta de un tirón.")],
    "frases_prueba_arma": [tr("Guardas {arma} en una bolsa de pruebas, con su etiqueta. Llevas {n} para entregar en la comisaría."),
                           tr("Recoges {arma} con guantes y la precintas como prueba. Llevas {n} para la comisaría.")],
    "frases_prueba_objeto": [tr("Metes {objeto} en una bolsa de pruebas. Llevas {n} para entregar en la comisaría.")],
    "frases_prueba_dinero": [tr("Cuentas {euros} y los precintas en un sobre de pruebas. Llevas {n} para entregar en la comisaría.")],
    "frases_prueba_desarme": [tr("Pero estás de servicio: no es para ti, va a una bolsa de pruebas para entregarla en la comisaría.")],
    "frases_pruebas_llena": [tr("No te caben más pruebas encima: entrega las que llevas en la comisaría.")],
    "frases_pruebas_entrega": [tr("Entregas {n} en el depósito de pruebas de la comisaría. Te lo agradecen con {euros} de gratificación."),
                               tr("El agente del depósito firma el recibo de {n}. Tienes {euros} de gratificación por la buena labor.")],
    "frases_pruebas_merito": [tr("Queda en tu expediente: cuenta para ascender.")],
    "frases_patrulla_operacion": [tr("La unidad te deja un coche patrulla para la operación: {situar}. Sube con F; la P enciende la sirena.")],
    "frases_patrulla_volver": [tr("Central: operación cerrada. Deja el coche patrulla en cualquier comisaría cuando vuelvas.")],
    "frases_patrulla_devuelta": [tr("Dejas el coche patrulla de la unidad en la comisaría. Un agente se queda con las llaves.")],
    "frases_patrulla_recogida": [tr("Central: una grúa de la unidad ha recogido el coche patrulla que te prestaron.")],
}, cero=("rango_patrulla_fija", "rango_equipo", "rango_escuadron", "vivo_extra", "denuncia_pct", "chantaje_pct", "denuncia_prospera", "recogida_paga",
         "escuadron_n", "equipo_chaleco", "equipo_municion", "denuncia_min", "orden_reduce_pct", "conductor_salud_min", "servicio_municion",
         "defiende_acierto", "defiende_dano", "ayuda_reduce_pct", "pruebas_paga_arma", "pruebas_paga_objeto", "pruebas_dinero_pct", "pruebas_por_servicio"))


def opciones(lista_p, si_no):
    """Las opciones de Opciones, en La calle, con las demás del oficio de policía."""
    return [
        lista_p("policia_companero", tr("De agente, patrullar con compañero"),
                {"no": tr("no, sin compañía"), "al_azar": tr("sí, con un compañero o una compañera"), "companero": tr("sí, con un compañero"),
                 "companera": tr("sí, con una compañera")},
                tr("Con sí, al empezar el turno te toca alguien de compañero o de compañera de patrulla: va contigo en el coche y a pie te sigue. Si corres detrás de "
                   "alguien que huye, o tienes a alguien esposado, y la patrulla se queda a más de {m} metros, va a por ella y te la trae para subir al detenido. "
                   "Puedes elegir que sea un hombre, una mujer o lo que toque; con patrulla fija, por el rango, es siempre la misma persona. Con no, que es lo de serie, "
                   "patrullas sin compañía. Las cifras y los nombres se cambian en el editor de mods. Solo jugando en solitario.").format(m=AJ.entero("companero_metros")),
                depende="oficio_policia"),
        si_no("policia_rango", tr("De agente, el rango, los detenidos vivos y el informe"),
              tr("Con sí, que es lo de serie, el rango se nota: desde {r1} el armero te da al empezar el turno mejor equipo, con un chaleco; desde {r2}, patrulla fija, "
                 "un coche reforzado y siempre el mismo, y el mismo compañero o compañera; y desde {r3}, en las redadas y contra los cabecillas de las bandas, te acompaña un escuadrón "
                 "de {n} agentes. Cada detenido que traes vivo se paga {e} euros más, y cada sospechoso abatido queda en un informe con su motivo, que la emisora "
                 "dice al cerrar el aviso y que se lee en la comisaría, en Tus informes. Con no, el rango solo sube la paga, como antes. Solo jugando en solitario.").format(
                  r1=_rango(AJ.entero("rango_equipo")), r2=_rango(AJ.entero("rango_patrulla_fija")), r3=_rango(AJ.entero("rango_escuadron")),
                  n=AJ.entero("escuadron_n"), e=AJ.entero("vivo_extra")),
              depende="oficio_policia"),
        lista_p("policia_arma_servicio", tr("De agente, el arma de servicio"),
                {"reserva": tr("con su munición de reserva"), "cargador": tr("con el cargador lleno, sin reserva"), "no": tr("no, solo la que compres")},
                tr("Con su munición de reserva, que es lo de serie, al entrar de servicio, en la comisaría o desde tu coche patrulla, el armero te entrega el arma "
                   "reglamentaria, como la llevan los demás agentes (de serie, una pistola), con el cargador lleno y {balas} balas de reserva, y se devuelve al "
                   "acabar el turno. Si ya tienes una tuya, te llena el cargador y te presta la reserva, que también se devuelve. Con el cargador lleno, sin reserva, "
                   "solo lo que cabe en el cargador. Con no, como antes: solo llevas la que compres, y el rango da más equipo. El arma y las balas se cambian en el "
                   "editor de mods. Solo jugando en solitario.").format(balas=AJ.entero("servicio_municion")),
                depende="oficio_policia"),
        si_no("policia_camara", tr("De agente, la cámara corporal y las denuncias"),
              tr("Con sí, llevas una cámara corporal que graba lo que pasa a tu alrededor; la enciendes y la apagas tú, en la emisora (Mayúsculas J) o en la comisaría. "
                 "Tras un aviso, a veces alguien te denuncia o te pide dinero por no denunciarte por hacer tu trabajo: si llevaste la cámara encendida todo el aviso, la grabación "
                 "lo desmiente; si no, es tu palabra contra la suya y a veces te cuesta un apercibimiento. Pero lo que hagas mal con la cámara encendida queda grabado: asuntos "
                 "internos no te lo perdona, abre una investigación y retiene la paga de ese aviso. Con no, que es lo de serie, no hay cámara ni denuncias. Solo jugando en solitario."),
              depende="oficio_policia"),
        lista_p("policia_denuncias", tr("De agente, cada cuánto te denuncian"),
                {"pocas": tr("pocas veces"), "normal": tr("de vez en cuando"), "muchas": tr("a menudo")},
                tr("Con la cámara corporal, cada cuánto alguien te denuncia o te quiere chantajear tras un aviso en el que detuviste o abatiste a alguien. Con de vez en cuando, "
                   "que es lo de serie, más o menos uno de cada {pct} avisos así; con pocas veces, la mitad; con a menudo, el doble. Si en el aviso te pasaste, más.").format(
                    pct=max(1, int(round(100 / max(1.0, AJ("denuncia_pct")))))),
                depende=("oficio_policia", "policia_camara")),
    ]


def _rango(n):
    rangos = AG.lista("rangos")
    return rangos[max(0, min(len(rangos) - 1, n))]


@registrar
class PoliciaEquipo(Subsistema):
    nombre = "policia_equipo"

    def __init__(self, p):
        super().__init__(p)
        self.comp = None                         # la persona que patrulla contigo, mientras estás de servicio
        self.trae = None                         # va a por la patrulla: {"t": segundos que le quedan, "v": la patrulla}
        self.escuadron = []                      # los agentes del escuadrón que te acompañan en una operación
        self.mision_escuadron = None

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    def _al_tiempo(self, minutos, dt=0.0):
        if self.escuadron and (self.p.mision is None or self.p.mision is not self.mision_escuadron):
            self._retirar_escuadron()
        if self.comp is not None and not self.p.de_servicio():
            self._quitar_companero()

    # ------------------------------------------------------------------ rendirse
    def pista_rendirse(self, antes, ahora):
        """Al subir la búsqueda al nivel en que ya disparan: cómo rendirse, una frase que va detrás del aviso del nivel."""
        p = self.p
        if not (antes < 3 <= ahora) or p.sv_policia_comun():
            return ""
        return " " + AJ.frase("frases_rendirse_pista")

    def rendicion(self, r):
        """Con las manos arriba: si el agente que viene a por ti no llega, al rato otro te esposa. Devuelve True si te detienen."""
        p = self.p
        espera = AJ("rendicion_espera")
        if r["t"] < espera or p.transicion:
            return False
        x, y = p.pos()
        cerca = any(q.tipo == "policia" and not q.muerto and getattr(q, "po_id", None) is None and q.dist(x, y) < AJ("rendicion_metros")
                    for q in p.personas)
        if not cerca and not (r["t"] >= espera * 2 and p._agentes_cerca(AJ("rendicion_metros") * 4)):
            return False
        p.son("esposas", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_rendicion_llega"))
        p.detener(rendicion=True)
        return True

    # ------------------------------------------------------------------ el turno
    def rango_mas(self):
        return bool(self.p.cfg["policia_rango"])

    def _fija(self):
        return self.rango_mas() and self.p.rango_policia() >= AJ.entero("rango_patrulla_fija")

    def al_empezar_turno(self, patrulla, comisaria):
        """Lo que pone el rango, el compañero y la cámara al empezar el turno. Devuelve lo que se dice, o cadena vacía."""
        p = self.p
        t = p.trabajo
        textos = []
        rango = p.rango_policia()
        if self._fija() and patrulla is not None and t.get("prestada"):
            patrulla.salud = patrulla.salud_max = float(patrulla.salud_max) * max(0.1, AJ("patrulla_fija_blindaje") / 100.0)
            patrulla.nombre = AJ.frase("nombre_patrulla_fija")
            textos.append(AJ.frase("frases_patrulla_fija"))
        textos.append(self._arma_servicio())
        if self.rango_mas() and rango >= AJ.entero("rango_equipo") and comisaria is not None:
            textos.append(self._equipo())
        if p.cfg["policia_companero"] != "no":
            c = self._elegir_companero()
            textos.append(AJ.frase("frases_turno_companero", nombre=c["nombre"], quien=self._trato(c)))
        if p.cfg["policia_camara"]:
            textos.append(AJ.frase("frases_camara_estado", estado=tr("encendida") if self.j.policia_equipo.camara else tr("apagada")))
        return " ".join(x for x in textos if x)

    def _arma_servicio(self):
        """Al entrar de servicio, el arma reglamentaria con su munición (opción «De agente, el arma de servicio»). La prestada
        se apunta en la dotación del turno y la reserva que se presta para un arma tuya, en municion_prestada: las dos se
        devuelven al acabarlo (agente_servicio.devolver_dotacion). Devuelve lo que se dice."""
        p, j = self.p, self.j
        modo = p.cfg["policia_arma_servicio"]
        if modo == "no":
            return ""
        t = p.trabajo
        reserva = AJ.entero("servicio_municion") if modo == "reserva" else 0
        prestada = dict(j.policia.get("municion_prestada") or {})
        dados, textos = [], []
        for i in AJ.lista("servicio_armas"):
            a = p.armas_d.get(i)
            if a is None:
                continue
            cap = int(a.get("cargador", 0) or 0)
            if i in j.armas:                                     # la tuya: cargador lleno y la reserva prestada
                j.armas[i]["cargador"] = max(int(j.armas[i].get("cargador", 0)), cap)
                if reserva:
                    j.armas[i]["reserva"] = int(j.armas[i].get("reserva", 0)) + reserva
                    prestada[i] = int(prestada.get(i, 0)) + reserva
                textos.append(AJ.frase("frases_arma_servicio_tuya", arma=a["nombre"].lower(), balas=reserva))
                continue
            j.armas[i] = {"cargador": cap, "reserva": reserva}
            t.setdefault("dotacion", []).append(i)
            n = p.orden_armas.index(i) + 1 if i in p.orden_armas else 0
            dados.append(a["nombre"] + (tr(", arma número {n}").format(n=n) if 0 < n <= 9 else "")
                         + (tr(", con {b} balas de reserva").format(b=reserva) if reserva else ""))
        if not dados and not textos:
            return ""
        j.policia["dotacion"] = list(t.get("dotacion", []))
        if prestada:
            j.policia["municion_prestada"] = prestada
        p.son("recoger_municion", cat="interfaz")
        if dados:
            textos.insert(0, AJ.frase("frases_arma_servicio", lista="; ".join(dados)))
        return " ".join(textos)

    def _equipo(self):
        p, j = self.p, self.j
        t = p.trabajo
        dados = []
        for i in AJ.lista("equipo_armas"):
            a = p.armas_d.get(i)
            if a is None:
                continue
            if i in j.armas:
                j.armas[i]["reserva"] = max(int(j.armas[i].get("reserva", 0)), AJ.entero("equipo_municion"))
            else:
                j.armas[i] = {"cargador": int(a.get("cargador", 0) or 0), "reserva": AJ.entero("equipo_municion")}
                t.setdefault("dotacion", []).append(i)
            dados.append(a["nombre"])
        if AJ("equipo_chaleco") > float(j.blindaje or 0):
            j.blindaje = float(AJ("equipo_chaleco"))
            dados.append(AJ.frase("nombre_chaleco"))
        j.policia["dotacion"] = list(t.get("dotacion", []))
        if not dados:
            return ""
        p.son("recoger_municion", cat="interfaz")
        return AJ.frase("frases_equipo", lista=", ".join(dados))

    def fin_turno(self):
        self._quitar_companero()
        (self.p.trabajo or {}).pop("denuncia", None)

    # ------------------------------------------------------------------ el compañero o la compañera
    def _trato(self, c):
        return AJ.frase("trato_companera" if c.get("sexo") == "companera" else "trato_companero")

    def _elegir_companero(self):
        p = self.p
        st = self.j.policia_equipo
        modo = p.cfg["policia_companero"]
        c = st.companero or {}
        if self._fija() and c.get("nombre") and modo in ("al_azar", c.get("sexo")):
            return c                                             # patrulla fija: siempre la misma persona
        sexo = random.choice(["companero", "companera"]) if modo == "al_azar" else modo
        nombres = AJ.lista("companeras" if sexo == "companera" else "companeros") or [tr("Agente")]
        st.companero = {"nombre": random.choice(nombres), "sexo": sexo}
        return st.companero

    def companero(self):
        return self.comp

    def _crear_companero(self):
        p = self.p
        c = self._elegir_companero() if not (self.j.policia_equipo.companero or {}).get("nombre") else self.j.policia_equipo.companero
        x, y = p.pos()
        q = G.vestir(Persona("policia", *p.mundo.punto_libre(x + 1.5, y + 1.0), c["nombre"]), G.agentes_nivel(1))
        q.nombre = c["nombre"]
        q.hostil, q.estado, q.tag, q.acecha, q.inofensivo, q.companero = False, "quieto", "companero", True, True, True      # lo mueve este módulo
        return q

    def _quitar_companero(self):
        q = self.comp
        if q is not None and q in self.p.personas:
            self.p.personas.remove(q)
        self.comp, self.trae = None, None
        self.p.sis.patrulla_ordenes.reiniciar()                  # las órdenes que le dieras valen para este turno

    def traer_patrulla(self):
        """Que vaya a por la patrulla y te la traiga a donde estás. Devuelve False si no hay a quién ni qué traer."""
        p = self.p
        q, v = self.comp, p.sis.policia_servicio.patrulla()
        if q is None or v is None or self.trae is not None or p.j.veh is v:
            return False
        self._ir_a_por_patrulla(q, v)
        return True

    def trayendo(self):
        return self.trae is not None

    def dejar_de_traer(self):
        """Iba a por la patrulla y le das otra orden: el coche se queda donde estaba."""
        self.trae = None

    def _hace_falta_patrulla(self):
        """¿Hay alguien a quien subir a la patrulla o detrás de quien corres a pie?"""
        p = self.p
        sv = p.sis.policia_servicio
        if any(not e["bordo"] and not e.get("unidad") for e in sv.custodia()):
            return True
        a = (p.trabajo or {}).get("aviso")
        return bool(a and (p.huidos(a) or any(getattr(s, "rendido", False) and not s.muerto for s in a.get("sospechosos", []))))

    def actualizar(self, dt):
        """De servicio, cada fotograma: la cámara en el aviso, la denuncia que llega y quien patrulla contigo."""
        p = self.p
        self._camara_aviso()
        self._denuncia_paso()
        if p.cfg["policia_companero"] == "no":
            self._quitar_companero()
            return
        t = p.trabajo
        if t.get("companero_caido"):
            return
        if self.comp is None:
            self.comp = self._crear_companero()
        q = self.comp
        if q.muerto:
            t["companero_caido"] = True
            p.decir(AJ.frase("frases_companero_caido", nombre=q.nombre))
            self._quitar_companero()
            return
        if self.trae is not None:
            self._traer(dt)
            return
        if p.sis.patrulla_ordenes.actualizar(q, dt):             # la orden que le has dado por la emisora (patrulla_ordenes.py)
            return
        j = p.j
        if j.veh is not None:                                    # va contigo en el coche
            if q in p.personas:
                p.personas.remove(q)
            q.x, q.y = j.veh.x, j.veh.y
            return
        if q not in p.personas:
            q.x, q.y = p.mundo.punto_libre(j.x + 1.2, j.y + 1.2)
            p.personas.append(q)
        v = p.sis.policia_servicio.patrulla()
        if v is not None and v.dist(j.x, j.y) > AJ("companero_metros") and self._hace_falta_patrulla() and not p.sis.patrulla_ordenes.ocupado(q):
            self._ir_a_por_patrulla(q, v)
            return
        d = q.dist(j.x, j.y)
        if d > 60:
            q.x, q.y = p.mundo.punto_libre(j.x - 1.5, j.y - 1.5)
        elif d > 2.5:
            p._andar_hacia(q, j.x, j.y, AJ("companero_vel") if d > 8 else 3.0, dt)
            q.t_paso -= dt
            if q.t_paso <= 0:
                q.t_paso = 0.35
                p.son("paso_npc", xy=(q.x, q.y), ref=3, maxd=25, vol=0.6, tono=0.9)

    def _ir_a_por_patrulla(self, q, v):
        p = self.p
        seg = max(AJ("companero_trae_min"), min(AJ("companero_trae_max"), v.dist(q.x, q.y) / max(0.5, AJ("companero_trae_vel"))))
        self.trae = {"t": seg, "v": v}
        if q in p.personas:
            p.personas.remove(q)
        p.son("emisora", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_trae", nombre=q.nombre))

    def _traer(self, dt):
        p = self.p
        r = self.trae
        v = r["v"]
        if v.muerto or v not in p.vehiculos or p.j.veh is v:
            self.trae = None
            return
        r["t"] -= dt
        if r["t"] > 0:
            return
        self.trae = None
        x, y = p.pos()
        px, py, d = p.mundo.plaza_en(x, y)
        p._despejar_plaza(px, py)
        v.x, v.y, v.dir, v.rumbo, v.vel = px, py, d, d * 90.0, 0.0
        for c in (v.canal, v.sirena):
            if c is not None:
                c.mover(px, py)
        q = self.comp
        q.x, q.y = p.mundo.punto_libre(px + 1.5, py + 1.5)
        p.personas.append(q)
        p.son("frenazo", xy=(px, py), ref=10, maxd=120, vol=0.6)
        p.son("puerta_coche", xy=(px, py))
        p.decir(AJ.frase("frases_trae_llega", nombre=q.nombre, situar=p.situar(px, py, tr("Está"))))

    # ------------------------------------------------------------------ el escuadrón contra las bandas
    def escuadron_operacion(self, que):
        """Al empezar una operación contra una banda: con rango, el escuadrón te acompaña. Devuelve cuántos son."""
        p = self.p
        n = AJ.entero("escuadron_n")
        if que not in OPERACIONES_ESCUADRON or not p.cfg["oficio_policia"] or not self.rango_mas() or n <= 0 \
                or p.rango_policia() < AJ.entero("rango_escuadron") or p.mision is None:
            return 0
        self._retirar_escuadron(callar=True)
        nombres = AJ.lista("agentes_escuadron") or [tr("Agente")]
        arma = "subfusil" if "subfusil" in p.armas_d else "pistola"
        for k in range(n):
            a = p.crear_aliado()
            a.nombre = nombres[k % len(nombres)]
            a.salud = float(AJ("escuadron_salud"))
            a.arma, a.tag, a.escuadron = arma, "escuadron", True
            self.escuadron.append(a)
        self.mision_escuadron = p.mision
        p.son("emisora", cat="interfaz")
        p.decir(AJ.frase("frases_escuadron", nombres=", ".join(a.nombre for a in self.escuadron)))
        return n

    def _retirar_escuadron(self, callar=False):
        p = self.p
        habia = any(not a.muerto and a in p.personas for a in self.escuadron)
        for a in self.escuadron:
            if a in p.personas:
                p.personas.remove(a)
            if p.objetivo is a:
                p.objetivo = None
        self.escuadron, self.mision_escuadron = [], None
        if habia and not callar:
            p.decir(AJ.frase("frases_escuadron_fin"))

    # ------------------------------------------------------------------ los detenidos vivos y el informe
    def extra_vivos(self, a):
        """Lo que se paga de más por los detenidos que traes vivos en un aviso (0 sin la opción)."""
        n = int(a.get("vivos", 0))
        if not self.rango_mas() or n <= 0:
            return 0
        return int(AJ("vivo_extra") * n * self.p.sis.estilos.factor("vivos_paga"))      # de patrulla y respuesta, más (estilos.py)

    def frase_vivos(self, euros):
        return AJ.frase("frases_vivos", euros=euros) + self.p.sis.estilos.nota("vivos_paga")

    def informe_baja(self, a, s, exceso):
        """Un sospechoso abatido: el motivo queda en el informe, que se dice al cerrar el aviso y se guarda."""
        if not self.rango_mas():
            return
        p = self.p
        motivo = AJ.frase("motivo_rendido" if exceso else "motivo_resistia")
        a.setdefault("informe", []).append(AJ.frase("frases_informe", nombre=s.nombre, motivo=motivo))
        st = self.j.policia_equipo
        st.informes = (list(st.informes) + [{"dia": p.dia, "hora": p.hora_txt(), "nombre": s.nombre, "motivo": motivo, "grabado": self.camara_encendida()}])[-30:]

    def opciones_comisaria(self):
        """En la comisaría, siendo agente: tus informes y la cámara corporal."""
        p = self.p
        app = p.app
        ops = []
        st = self.j.policia_equipo
        if self.rango_mas() and st.informes:
            def informes():
                lista = [Opcion(tr("Día {dia}, {hora}: {nombre}. {motivo}.").format(**i) + (" " + tr("Grabado por tu cámara.") if i.get("grabado") else ""),
                                ayuda=tr("El motivo de la baja, tal como consta en tu informe."))
                         for i in reversed(st.informes)]
                app.abrir(Menu(app, tr("Tus informes de bajas"), lista))
            ops.append(Opcion(tr("Tus informes de bajas: {n}").format(n=len(st.informes)), informes,
                              ayuda=tr("Cada sospechoso abatido de servicio, con el día y el motivo. Los más recientes, primero.")))
        if p.cfg["policia_camara"]:
            ops.append(Opcion(lambda: self._camara_txt(), self.cambiar_camara,
                              ayuda=tr("Enciéndela o apágala. Encendida, un aviso entero grabado te protege de denuncias falsas, pero lo que hagas mal también queda grabado.")))
        return ops

    # ------------------------------------------------------------------ la cámara corporal
    def camara_encendida(self):
        return bool(self.p.cfg["policia_camara"] and self.j.policia_equipo.camara)

    def _camara_txt(self):
        return tr("Cámara corporal: encendida. Intro la apaga") if self.camara_encendida() else tr("Cámara corporal: apagada. Intro la enciende")

    def cambiar_camara(self):
        st = self.j.policia_equipo
        st.camara = not st.camara
        self.p.son("go_grabar" if st.camara else "go_grabado", cat="interfaz")
        self.p.decir(AJ.frase("frases_camara_on" if st.camara else "frases_camara_off"), True)
        return st.camara

    def opciones_emisora(self, Opcion_, cerrar_y):
        ordenes = self.p.sis.patrulla_ordenes.opciones_emisora(Opcion_, cerrar_y)      # las órdenes a quien patrulla contigo
        if not self.p.cfg["policia_camara"]:
            return ordenes
        return ordenes + [Opcion_(lambda: self._camara_txt(), cerrar_y(self.cambiar_camara),
                        ayuda=tr("Encendida, graba todo el aviso: una denuncia falsa se desestima, pero lo que hagas mal también queda grabado y asuntos internos lo investiga."))]

    def trato(self):
        """«tu compañero» o «tu compañera», según quién patrulla contigo hoy."""
        return self._trato(self.j.policia_equipo.companero or {})

    def _camara_aviso(self):
        a = (self.p.trabajo or {}).get("aviso")
        if a is not None and not self.camara_encendida():
            a["sin_camara"] = True                               # una parte del aviso sin grabar: la grabación ya no lo cubre entero

    def grabado(self, a):
        """¿Quedó grabado el aviso entero con la cámara corporal?"""
        return self.camara_encendida() and not a.get("sin_camara")

    def investigar(self, aviso=True):
        """Lo que has hecho mal ha quedado grabado: asuntos internos lo investiga. Devuelve lo que se dice."""
        st = self.j.policia_equipo
        st.investigaciones = int(st.investigaciones) + 1
        self.p.j.stats["investigaciones_policia"] = int(self.p.j.stats.get("investigaciones_policia", 0)) + 1
        return AJ.frase("frases_camara_investiga" if aviso else "frases_camara_falta")

    def falta_grabada(self):
        """De servicio, una falta fuera de un aviso con la cámara encendida: queda grabada. Devuelve lo que se dice, o cadena vacía."""
        if not self.camara_encendida():
            return ""
        return self.investigar(aviso=False)

    # ------------------------------------------------------------------ las denuncias y los chantajes
    def tras_aviso(self, a, grabado):
        """Al cerrar un aviso en el que detuviste o abatiste a alguien: a veces, al rato, alguien te denuncia o te quiere chantajear."""
        p = self.p
        if not p.cfg["policia_camara"] or (int(a.get("vivos", 0)) + int(a.get("abatidos", 0))) <= 0:
            return False
        pct = AJ("denuncia_pct") * {"pocas": AJ("denuncia_pocas"), "muchas": AJ("denuncia_muchas")}.get(p.cfg["policia_denuncias"], 100.0) / 100.0
        exceso = bool(a.get("excesos") or a.get("motivos"))
        pct *= p.sis.estilos.factor("denuncias")                 # de patrulla, más a la vista (estilos.py)
        if exceso:
            pct *= 2
        if random.random() * 100 >= pct:
            return False
        p.trabajo["denuncia"] = {"t": p.t + AJ.entre("denuncia_min", "denuncia_max"), "grabado": bool(grabado), "exceso": exceso,
                                 "nombre": random.choice(AJ.lista("denunciantes") or [tr("Alguien")]),
                                 "chantaje": random.random() * 100 < AJ("chantaje_pct")}
        return True

    def _denuncia_paso(self):
        p = self.p
        d = (p.trabajo or {}).get("denuncia")
        if not d or p.t < d["t"] or len(p.app.pila) > 1 and p.app.pila[-1] is not p:
            return
        p.trabajo.pop("denuncia", None)
        self.resolver_denuncia(d)

    def resolver_denuncia(self, d):
        p = self.p
        st = self.j.policia_equipo
        p.son("notificacion", cat="interfaz")
        if d["chantaje"]:
            if d["grabado"]:
                st.denuncias = dict(st.denuncias, desestimadas=int(st.denuncias.get("desestimadas", 0)) + 1)
                p.decir(AJ.frase("frases_chantaje_grabado", nombre=d["nombre"]), True)
                return
            self._menu_chantaje(d)
            return
        self._denuncia(d)

    def _menu_chantaje(self, d):
        p = self.p
        app = p.app
        euros = AJ.entero("chantaje_euros")

        def pagar():
            app.cerrar(m)
            if not p.pagar(euros):
                self._denuncia(d)
                return
            p.decir(AJ.frase("frases_pagas", euros=euros), True)

        def negarte():
            app.cerrar(m)
            self._denuncia(d)
        m = Menu(app, AJ.frase("frases_chantaje", nombre=d["nombre"], euros=euros),
                 [Opcion(tr("Negarte: que denuncie si quiere"), negarte,
                         ayuda=tr("Sin grabación del aviso, la denuncia sigue adelante: asuntos internos la mira y a veces te cuesta un apercibimiento.")),
                  Opcion(tr("Pagarle {euros} euros").format(euros=euros), pagar, ayuda=tr("Se calla y se va. Pagar a quien te chantajea tampoco es lo que se espera de un agente."))],
                 escapable=False)
        app.abrir(m)

    def _denuncia(self, d):
        p = self.p
        st = self.j.policia_equipo
        texto = AJ.frase("frases_denuncia", nombre=d["nombre"]) + " "
        if d["grabado"]:
            st.denuncias = dict(st.denuncias, desestimadas=int(st.denuncias.get("desestimadas", 0)) + 1)
            p.decir(texto + AJ.frase("frases_denuncia_grabada"), True)
            return
        if d["exceso"] or random.random() * 100 < AJ("denuncia_prospera"):
            st.denuncias = dict(st.denuncias, prosperan=int(st.denuncias.get("prosperan", 0)) + 1)
            p.decir(texto, True)
            p.sis.estilos.al_denuncia(True)                      # de patrulla, te frena el ascenso (estilos.py)
            if p.j.policia.get("alta"):
                p.apercibir(AJ.frase("motivo_denuncia"))
            return
        st.denuncias = dict(st.denuncias, archivadas=int(st.denuncias.get("archivadas", 0)) + 1)
        p.decir(texto + AJ.frase("frases_denuncia_archivada"), True)
