"""Jugar como policía (1.7.1): un oficio más, y un modo opcional que viene apagado.

Con el modo encendido, en cualquier comisaría puedes ingresar en la policía (un curso, y hace falta que los vecinos te
aprecien algo). Ya de agente, empiezas el turno en una comisaría: te dan un coche patrulla y la emisora te va pasando
avisos: un robo en un local, una pelea, un conductor temerario, una persecución. Acudes, y los resuelves como es
debido: dando el alto, reduciendo a quien se resiste, deteniendo, multando o dejándolo en un aviso. Cada aviso resuelto
se paga, y con los avisos llegan los ascensos.

Mientras estás de servicio, usar la fuerza contra los sospechosos de un aviso no es delito. Lo demás, sí: una falta
pequeña es un apercibimiento, y con tres, o con un delito serio, te quitan la placa y la policía va a por ti como a
cualquiera. Abatir a quien podías detener se paga peor y también cuenta.

Todo es original de este juego. Los avisos están en los datos (vida.json, avisos_policia) y los números, los rangos y
las frases, en la sección policia_oficio. Solo en solitario.
"""
from .i18n import tr
import math
import random

from . import gente as G
from . import mundo as M
from .ajustes import Ajustes
from .entidades import Persona

AJ = Ajustes("policia_oficio", {
    "ciudadania_minima": 30, "curso_horas": 8, "ascenso_cada": 6, "rango_extra": 15, "espera_min": 12, "espera_max": 35,
    "llegada_base": 70, "llegada_por_metro": 0.25, "rendicion_salud": 45, "alto_prob": 45, "alto_arma": 20, "pelea_alto_prob": 60,
    "temerario_obedece": 70, "temerario_segundos": 3, "persecucion_salud": 55, "multa_importe": 120, "multa_comision": 25,
    "apercibimientos": 3, "expulsion_dias": 7, "bono_rapidez": 40, "radio_fuerza": 120, "radio_fuerza_vehiculo": 300, "abandono_metros": 170,
    "temerario_metros": 35, "alto_pie_metros": 18, "alto_pie_vel": 6, "guia_segundos": 8,
    # 1.8.3, foro: seguir a quien huye a pie y alcanzarle; la suspensión en vez de la expulsión, y los apercibimientos que caducan
    "huida_perder_metros": 160, "alcance_metros": 3, "curso_reciclaje_horas": 4,
    "caduca_servicios_lento": 10, "caduca_servicios_normal": 5, "caduca_servicios_rapido": 3,
    "caduca_dias_lento": 14, "caduca_dias_normal": 7, "caduca_dias_rapido": 3,
    # 1.8.4, foro: defenderte de quien te ataca no es falta; un lance cuenta una vez; lo que te expulsa sin más, según el rigor
    "expulsion_puntos": 4, "falta_cada": 30, "peligro_metros": 60,
    # refuerzos, traslado de los detenidos y la taquilla (agente_servicio.py)
    "refuerzos_max": 2, "refuerzos_llegada": 10, "refuerzos_agentes": 2, "refuerzos_vel": 6.2, "refuerzos_alcance": 1.8, "refuerzos_descuento": 10,
    "refuerzos_perder_mult": 2.5, "traslado_plazas": 3, "traslado_plazo": 300, "traslado_extra": 50, "entrega_metros": 30, "custodia_metros": 8,
    "uniforme_paga": 5, "uniforme_alto": 10, "aturdido_rinde": 90,
}, {
    "rangos": [tr("agente en prácticas"), tr("agente de policía"), tr("oficial de policía"), tr("subinspector[|a]"), tr("inspector[|a]"), tr("comisari[o|a]")],
    "frases_ingreso": [tr("Firmas, juras y te dan una placa que pesa más de lo que parece. Ya eres agente en prácticas."),
                       tr("Ocho horas de teoría, tiro y normas. Al salir llevas placa y un número de agente.")],
    "frases_turno": [tr("Central a todas las unidades: {nombre} entra de servicio. Buen turno."), tr("Fichas, coges las llaves y la emisora cruje: estás de servicio."),
                     tr("El sargento te tira las llaves: «El de la puerta es el tuyo. Y devuélvelo entero».")],
    "frases_fin": [tr("Central: recibido. Fin del turno."), tr("Dejas las llaves en el mostrador de guardia. Turno terminado.")],
    "frases_tarde": [tr("Central: otra unidad se ha hecho cargo. Vuelva a la ronda."), tr("Central: ya no hace falta que vaya. Ha llegado tarde.")],
    "frases_abandono": [tr("Central: ha abandonado el aviso. Otra unidad se hace cargo."), tr("Central: le hemos perdido en el aviso. Mandamos a otra unidad.")],
    "frases_alto": [tr("¡Alto, policía!"), tr("¡Policía! ¡Quieto ahí!"), tr("¡Alto! ¡Las manos donde yo las vea!")],
    "frases_se_rinde": [tr("{nombre} levanta las manos: ¡Vale, vale! ¡No dispares!"), tr("{nombre} tira lo que lleva y se queda inmóvil: se rinde."),
                        tr("{nombre} se deja caer de rodillas con las manos en la nuca.")],
    "frases_no_obedece": [tr("{nombre} no obedece."), tr("{nombre} hace como que no te ha oído."), tr("{nombre} te mira y echa a correr más deprisa.")],
    "frases_detenido": [tr("Le pones las esposas. Una unidad se lo lleva a comisaría."), tr("Esposado y leído. Llega un furgón y se hace cargo."), tr("Detenido. La central manda a alguien a recogerlo.")],
    "frases_abatido": [tr("Central: sospechoso abatido. Tendrá que hacer el informe."), tr("Lo comunicas por la emisora: ha caído. No era lo que se esperaba de usted.")],
    "frases_excesivo": [tr("Asuntos internos abre expediente: has usado más fuerza de la debida."), tr("Te llaman al despacho: eso no era necesario, y queda apuntado.")],
    "frases_escapa": [tr("Central: el sospechoso se ha perdido. Vuelva a la ronda."), tr("Se te ha escapado. La central anota la descripción y sigue.")],
    "frases_pelea_calma": [tr("Se separan refunfuñando y cada uno se va por su lado."), tr("Uno pide perdón, el otro se sacude la ropa. Aquí no ha pasado nada."),
                           tr("Bajan los puños. Les tomas el nombre y los mandas a casa.")],
    "frases_pelea_bronca": [tr("Uno de ellos se revuelve contra ti: «¡Tú no te metas!»."), tr("El más grande decide que ahora la pelea es contigo.")],
    "frases_para": [tr("El conductor ve las luces, pone el intermitente y se arrima a la acera. Acércate y pulsa Intro."),
                    tr("Frena y para a la derecha. Te espera con las manos en el volante: acércate y pulsa Intro.")],
    "frases_no_para": [tr("¡No para! Acelera y se salta el cruce: ahora es una persecución. Embístele hasta que se detenga."),
                       tr("Mira por el retrovisor y pisa a fondo. Persecución: hay que pararle a golpes.")],
    "frases_vehiculo_rinde": [tr("El vehículo echa humo y se queda cruzado en la calzada. Acércate y pulsa Intro."), tr("Se acabó: se le cala y no arranca. Acércate y pulsa Intro.")],
    "frases_conductor_corre": [tr("El conductor se baja y huye a pie hacia el {direccion}. Síguele: el GPS y el pitido del rastro le marcan, y la Q le fija. Dale el alto con la H o alcánzale y pulsa Intro."),
                               tr("¡Salta del coche y echa a correr hacia el {direccion}! A por él: el GPS le sigue. Alcánzale y pulsa Intro, o dale el alto con la H.")],
    "frases_alcanzado": [tr("Le has alcanzado: pulsa Intro para reducirle y detenerle."), tr("Lo tienes al alcance de la mano. ¡Intro, y al suelo!")],
    "frases_reducido": [tr("Le agarras del brazo y le tiras al suelo: {nombre} ya no corre."), tr("Te lanzas sobre {nombre} y le inmovilizas contra el suelo.")],
    "frases_multa": [tr("Firma la multa de mala gana: {euros} euros."), tr("Le entregas el boletín: {euros} euros y puntos. Protesta, pero firma.")],
    "frases_aviso": [tr("Le dejas ir con un aviso. Te da las gracias tres veces."), tr("Por esta vez, un aviso. Arranca despacio, como si llevara huevos.")],
    "frases_apercibimiento": [tr("Apercibimiento: {motivo}, estando de servicio. Llevas {n} de {tope}."), tr("La central toma nota: {motivo}. Apercibimiento {n} de {tope}.")],
    "frases_expulsion": [tr("Asuntos internos te quita la placa: {motivo}. Estás fuera del cuerpo."), tr("Se acabó: {motivo}. Entregas la placa y vacías la taquilla.")],
    # 1.8.4, foro: al quitarte la placa o al acabar el turno porque te buscan, siempre el motivo y cuándo puedes volver
    "frases_expulsion_vuelta": [tr("Podrás volver a presentarte a la policía a partir del día {dia}; hoy es el día {hoy}.")],
    "frases_buscado_servicio": [tr("Central: con la policía buscándote no puedes seguir de servicio. Motivo: {motivo}. Se acaba el turno."),
                                tr("Fin del turno: te busca la policía por {motivo}. Así no puedes llevar la placa en la calle.")],
    "frases_volver_sin_busqueda": [tr("Sigues siendo agente: cuando dejen de buscarte, empieza el turno en cualquier comisaría.")],
    "frases_suspension": [tr("Asuntos internos te suspende de empleo y sueldo: {motivo}. {dias} días sin servicio; vuelves el día {dia}, con tu rango y tu historial."),
                          tr("Se acabó por unos días: {motivo}. Suspensión de {dias} días sin sueldo. Conservas la placa y el rango: el día {dia} puedes volver.")],
    "frases_curso_pendiente": [tr("Antes de volver al servicio tendrás que hacer un curso de reciclaje en cualquier comisaría."),
                               tr("Para volver, además, te toca un curso de reciclaje en una comisaría.")],
    "frases_suspendido": [tr("Estás suspendid[o|a] de empleo y sueldo: puedes volver al servicio el día {dia}.")],
    "frases_falta_curso": [tr("Antes de volver al servicio tienes que hacer el curso de reciclaje en una comisaría.")],
    "frases_curso_hecho": [tr("Terminas el curso de reciclaje: {horas} horas de normas, protocolo y uso de la fuerza. Sin apercibimientos y con tu rango: ya puedes volver al servicio."),
                           tr("Firmas el último examen del curso de reciclaje. Expediente limpio: vuelves al servicio con tu rango.")],
    # 1.8.4, foro: por qué ha sido un exceso, dicho detrás de la frase de asuntos internos
    "frases_exceso_rendido": [tr("Abatiste a alguien que ya se había rendido o que no se resistía.")],
    "frases_exceso_golpes": [tr("Paraste a golpes a un conductor que solo conducía mal: tocaba ponerse detrás con la sirena hasta que parase.")],
    "frases_exceso_detener": [tr("Detuviste a un conductor que solo conducía mal y que paró cuando se lo pediste: tocaba multa o aviso.")],
    "frases_exceso_destrozado": [tr("El coche de un conductor que no huía quedó destrozado con él dentro.")],
    "frases_exceso_perdonado": [tr("Central: esta vez queda en un aviso verbal, sin expediente."), tr("El sargento te lo dice a la cara, pero no lo apunta. Que no se repita.")],
    "frases_caduca": [tr("Asuntos internos archiva un apercibimiento antiguo: te quedan {n}."), tr("Buen trabajo, agente: se borra un apercibimiento de tu expediente. Quedan {n}.")],
    "frases_ascenso": [tr("¡Ascenso! Desde hoy eres {rango}: cobras un {extra} por ciento más por aviso."), tr("El comisario te llama al despacho: te ascienden a {rango}.")],
    # 1.8.3: lo que se dice mientras sigues al conductor temerario, para que se sepa en todo momento cómo va
    "frases_detras": [tr("Estás pegad[o|a] a él con la sirena. Aguanta así unos {segundos} segundos, sin embestirle."),
                      tr("Le llevas detrás con la sirena. No te separes de él: unos {segundos} segundos.")],
    "frases_retrovisor": [tr("El conductor te ha visto por el retrovisor y empieza a frenar."), tr("Se le encienden las luces de freno: se está dando cuenta.")],
    "frases_se_aleja": [tr("Se te aleja: va a {metros} metros. Acércate a menos de {radio} con la sirena."), tr("Te has quedado atrás: {metros} metros. Pégate a él, a menos de {radio}.")],
    "frases_alto_pie_para": [tr("Le haces señas con la mano: el conductor frena y se arrima a la acera. Acércate y pulsa Intro."),
                             tr("El conductor te ve con la placa en alto y para el motor. Acércate y pulsa Intro.")],
    "frases_demasiado_deprisa": [tr("Va demasiado deprisa para oírte. Síguele en el coche con la sirena, o espera a que pare en un semáforo."),
                                 tr("A esa velocidad no te oye. Súbete al coche patrulla y ponte detrás de él con la sirena.")],
    "frases_no_dispares": [tr("Central: no dispare ni embista a un conductor que solo conduce mal. Póngase detrás con la sirena hasta que pare; solo si huye, puede usar la fuerza."),
                           tr("Central: ese conductor no ha huido. Nada de golpes ni de tiros: sirena y detrás de él. Si le para a la fuerza, se lo apuntarán.")],
    "frases_ya_parado": [tr("Ha parado: {situar}. Para tú también a su lado y pulsa Intro, en el coche o a pie."),
                         tr("El conductor te espera parado: {situar}. Arrímate y pulsa Intro.")],
    "frases_a_su_lado": [tr("Estás a su lado. Pulsa Intro para ponerle la multa, dejarlo en un aviso o detenerle."),
                         tr("Ya puedes hablar con el conductor: pulsa Intro.")],
    "frases_refuerzos_pedidos": [tr("Central: recibido. Mandamos una patrulla de refuerzo a su posición; llega en unos {segundos} segundos."),
                                 tr("Central: refuerzos en camino. Aguante unos {segundos} segundos.")],
    "frases_refuerzos_no": [tr("Central: no hay más unidades libres para este aviso. Ya ha pedido refuerzos {n} veces.")],
    "frases_refuerzos_llegan": [tr("Se oye la sirena: llega la patrulla de refuerzo y se bajan {n} agentes. {situar}. Van a por los que huyen."),
                                tr("Llegan los refuerzos con la sirena puesta: {n} agentes salen a la carrera. {situar}.")],
    "frases_refuerzos_detienen": [tr("{agente} alcanza a {nombre}, le reduce y le esposa. La patrulla de refuerzo se lo lleva."),
                                  tr("{agente}, por la emisora: tenemos a {nombre}, esposado. Nos lo llevamos.")],
    "frases_aturdido_rinde": [tr("{nombre} se queda en el suelo sin fuerzas para seguir: se rinde. Acércate y pulsa Intro para detenerle."),
                              tr("Aturdido, {nombre} levanta las manos como puede: se rinde. Intro a su lado para esposarle.")],
    "frases_esposado_tuyo": [tr("Le pones las esposas y se queda a tu lado: te sigue. Llévale a tu coche patrulla y pulsa Intro junto a él para meterle detrás, o súbete con él al lado."),
                             tr("Esposado. Lo llevas tú a comisaría: ve con él a tu coche patrulla y pulsa Intro para sentarle detrás.")],
    "frases_subir_detenido": [tr("Abres la puerta de atrás y {nombre} se sienta en el asiento trasero. Llevas {n} de {plazas}."),
                              tr("Le proteges la cabeza con la mano y {nombre} entra en la patrulla. Van {n} de {plazas}.")],
    "frases_lleno": [tr("Atrás no cabe nadie más: {plazas} como mucho. Lleva antes a los que tienes a comisaría.")],
    "frases_traslado_gps": [tr("Central: lleve a los detenidos a {lugar}; al parar junto a la puerta, los entrega. El GPS le guía."),
                            tr("Central: le esperan en el calabozo de {lugar}. El GPS le lleva.")],
    "frases_entrega": [tr("Entregas en el calabozo de {lugar} a {nombres}. El sargento de guardia firma el parte."),
                       tr("En {lugar} se hacen cargo de {nombres}: firmas la entrega y el traslado queda apuntado.")],
    "frases_traslado_tarde": [tr("Central: lleva demasiado tiempo con {nombre} en el coche. Una unidad se hace cargo; el traslado no se paga.")],
    "frases_custodia_escapa": [tr("{nombre} aprovecha que nadie le vigila y se escapa con las esposas puestas."),
                               tr("Te descuidas y {nombre} echa a correr esposado. Se te ha escapado.")],
    "frases_patrulla_perdida": [tr("Con la patrulla destrozada, {nombre} se pierde en la confusión.")],
    "frases_fin_custodia": [tr("Una unidad recoge a los detenidos que llevabas a tu cargo. El traslado no se paga.")],
    "frases_taquilla_uniforme": [tr("Abres tu taquilla y te pones el uniforme del cuerpo: la camisa azul, la placa en el pecho y la gorra."),
                                 tr("Te cambias en el vestuario y sales de uniforme, con la placa bien a la vista.")],
    "frases_taquilla_quitar": [tr("Cuelgas el uniforme en la taquilla y te pones tu ropa.")],
    "frases_taquilla_dotacion": [tr("El armero te entrega la dotación del turno: {lista}. Al acabar el turno se devuelve."),
                                 tr("Firmas el libro del armero y te llevas la dotación: {lista}. Se devuelve con el turno.")],
    "frases_dotacion_devuelta": [tr("Devuelves en el armero la dotación del turno: {lista}.")],
}, cero=("bono_rapidez", "alto_arma", "multa_comision", "rango_extra", "llegada_por_metro", "refuerzos_descuento", "traslado_extra", "uniforme_paga", "uniforme_alto",
         "aturdido_rinde"))

AVISOS = [
    {"id": "robo_local", "tipo": "robo", "nombre": tr("Robo en un local"), "peso": 3, "paga": 160, "sospechoso": "atracador", "n_min": 1, "n_max": 2,
     "frases": [tr("Central a patrulla: alarma de robo en {lugar}. Acuda."), tr("Central: nos avisan de un atraco en curso en {lugar}. Unidad más cercana, acuda.")]},
    {"id": "pelea_calle", "tipo": "pelea", "nombre": tr("Pelea en la calle"), "peso": 3, "paga": 110, "sospechoso": "maton",
     "frases": [tr("Central a patrulla: pelea en la vía pública junto a {lugar}."), tr("Central: dos individuos a golpes delante de {lugar}. Vaya a poner orden.")]},
    {"id": "temerario", "tipo": "temerario", "nombre": tr("Conductor temerario"), "peso": 3, "paga": 130, "modelos": ["sedan", "utilitario", "deportivo", "furgoneta", "pickup"],
     "frases": [tr("Central a patrulla: un {modelo} circulando de forma temeraria cerca de {lugar}. Dele el alto: póngase detrás con la sirena."),
                tr("Central: varios avisos de un {modelo} saltándose semáforos por {lugar}. Párelo.")]},
    {"id": "persecucion", "tipo": "persecucion", "nombre": tr("Persecución"), "peso": 2, "paga": 240, "sospechoso": "atracador", "modelos": ["deportivo", "sedan", "todoterreno"],
     "frases": [tr("Central a todas las unidades: {modelo} a la fuga tras un atraco, visto junto a {lugar}. Intercéptelo."),
                tr("Central: vehículo robado, un {modelo}, huyendo desde {lugar}. No lo pierda.")]},
]
TIPOS = ("robo", "pelea", "temerario", "persecucion")


def avisos(p):
    lista = [a for a in p.datos.get("avisos_policia", []) if isinstance(a, dict) and a.get("tipo") in TIPOS]
    return lista or AVISOS


class Agente:
    """Mixin de Partida."""

    def agente_iniciar(self):
        self.t_alto = -99.0

    # ------------------------------------------------------------------ el modo y el puesto
    def policia_activa(self):
        """¿Se puede jugar de policía? Con el modo encendido y fuera de un servidor."""
        return bool(self.cfg["oficio_policia"]) and not self.en_servidor

    def es_agente(self):
        return self.policia_activa() and bool(self.j.policia.get("alta"))

    def de_servicio(self):
        t = self.trabajo
        return bool(t and t.get("tipo") == "policia")

    def rango_policia(self):
        return min(len(AJ.lista("rangos")) - 1, self.sis.estilos.rango_de(int(self.j.stats.get("serv_policia", 0)), AJ.entero("ascenso_cada")))      # con los méritos de tu especialidad (estilos.py)

    def rango_policia_txt(self):
        return AJ.lista("rangos")[self.rango_policia()]

    def ingreso_motivo(self):
        j = self.j
        pol = j.policia
        if not self.policia_activa():
            return tr("El oficio de policía está desactivado. Se activa en Opciones, La calle.")
        if pol.get("alta"):
            return tr("Ya eres agente.")
        if int(pol.get("expulsado", 0)) >= self.dia:
            v = int(pol["expulsado"]) + 1                        # 1.8.4, foro: con el día de hoy y lo que falta, que el día suelto confundía
            n = v - self.dia
            return (tr("Te quitaron la placa. Podrás volver a presentarte a partir del día {v}: hoy es el día {hoy}, así que falta 1 día.") if n == 1 else
                    tr("Te quitaron la placa. Podrás volver a presentarte a partir del día {v}: hoy es el día {hoy}, así que faltan {n} días.")).format(v=v, hoy=self.dia, n=n)
        if j.estrellas:
            return tr("Con la policía buscándote, lo de ingresar en el cuerpo va a ser que no.")
        if j.ciudadania < AJ("ciudadania_minima"):
            return tr("No te admiten: los vecinos no hablan lo bastante bien de ti. Sube tu prestigio con trabajo honrado, cursos, donativos o ayudando en los sucesos.")
        if self.hon_antecedentes():
            return tr("No te admiten: tienes antecedentes penales en vigor. Espera a que caduquen, o atenúalos con servicios a la comunidad o con un abogado; lo tienes en el móvil, en Vida, reputación y consecuencias.")
        return ""

    def ingresar_policia(self, jura=None):
        """Te haces agente. Directamente, pagando el curso de unas horas; o, al acabar la academia (academia_policia.py),
        con lo que se dice en la jura y sin pagar más."""
        motivo = self.ingreso_motivo()
        if motivo:
            self.app.son("error")
            self.decir(motivo, True)
            return False
        if jura is None and not self.pagar(self.precio("academia_policia", 400)):
            return False
        j = self.j
        j.policia = {"alta": self.dia, "apercibimientos": 0, "detenciones": 0, "multas": 0, "bajas": 0, "avisos": 0}
        if jura is None:
            self.pasar_horas(AJ("curso_horas"))
        self.son("diploma" if jura is None else "titulo", cat="interfaz")
        self.cambiar_ciudadania(3.0)
        self.decir((AJ.frase("frases_ingreso") if jura is None else jura) + tr(' Son las {hora_txt}. Para trabajar, empieza el turno en una comisaría.').format(hora_txt=(self.hora_txt()))
                   + self.sis.policia_servicio.al_ingresar(), True)
        return True

    def dejar_policia(self):
        """Cuelgas la placa por tu cuenta: sin castigo, y puedes volver a ingresar pagando el curso."""
        if self.de_servicio():
            self.terminar_trabajo(None)
        self.sis.policia_servicio.vaciar_taquilla()
        self.j.policia = {}
        self.decir(tr("Entregas la placa. Ya no eres agente. Si cambias de idea, puedes volver a presentarte."), True)

    # ------------------------------------------------------------------ el turno
    def turno_motivo(self):
        j = self.j
        if not self.es_agente():
            return tr("No eres agente de policía.")
        suspension = self.suspension_motivo()
        if suspension:
            return suspension
        if self.mision or self.guerra:
            return tr("Termina antes lo que tienes entre manos.")
        if j.estrellas:
            return tr("Con la policía buscándote no puedes entrar de servicio.")
        if self.mundo.tipo in ("mar", "isla") or not self.mundo.policia:
            return tr("Aquí no hay servicio de patrulla.")
        return ""

    def empezar_turno(self, comisaria=None, veh=None):
        """Entras de servicio. En una comisaría te dan un coche patrulla; si ya vas en uno, con ese."""
        motivo = self.turno_motivo()
        if motivo:
            self.app.son("error")
            self.decir(motivo, True)
            return False
        self.caducar_apercibimientos()                           # los días sin faltas se cuentan al volver al servicio
        self._motivo_busqueda = None                             # lo de antes del turno no se dice al acabarlo
        if self.trabajo:
            self.terminar_trabajo(None)
        while len(self.app.pila) > 1 and self.app.pila[-1] is not self:
            self.app.pila.pop()
        self.app.teclas.clear()
        self.salir_interior(silencio=True)
        j = self.j
        patrulla = veh
        if patrulla is None and comisaria is not None and "patrulla" in self.modelos and not j.veh:
            x, y, d = self.mundo.plaza_junto_a(comisaria)
            self._despejar_plaza(x, y)
            patrulla = self.crear_vehiculo("patrulla", x, y, d, "aparcado", tr("Tu coche patrulla"), "servicio")
            patrulla.sirena = self.son("loc_vehiculo", bucle=True, xy=(x, y), ref=5, maxd=70)
            patrulla.propio = True                               # te lo han dado: subirte no es robarlo
        if patrulla is not None:
            patrulla.de_trabajo = True                           # Mayúsculas L lo encuentra, y dice que es el del trabajo (1.8.4)
        self.trabajo = {"tipo": "policia", "patrulla": patrulla, "prestada": veh is None and patrulla is not None, "hechas": 0, "ganado": 0, "limite": None,
                        "aviso": None, "espera": AJ.entre("espera_min", "espera_max") * 0.5, "texto": tr("Estás de servicio: a la espera de un aviso de la emisora.")}
        self.son("emisora", cat="interfaz")
        donde = tr(' Tu coche patrulla está aparcado ahí mismo: {situar}. Sube con F.').format(situar=(self.situar(patrulla.x, patrulla.y, 'está'))) if patrulla is not None and veh is None else ""
        self.decir(AJ.frase("frases_turno", nombre=j.nombre) + donde + tr(" La emisora te pasará los avisos. La P enciende la sirena; la H, a pie, da el alto. "
                   "Para terminar el turno, pulsa J en el coche patrulla o vuelve a una comisaría.")
                   + (tr(" Para pedir refuerzos en un aviso, Mayúsculas J y la emisora.") if self.cfg["policia_refuerzos"] else "")
                   + (tr(" En la comisaría, Tu taquilla tiene el uniforme y la dotación del turno.") if self.cfg["policia_taquilla"] and comisaria is not None else ""))
        extra = self.sis.policia_equipo.al_empezar_turno(patrulla, comisaria)      # el rango, quien patrulla contigo y la cámara
        if extra:
            self.decir(extra)
        return True

    def fin_turno_limpieza(self, t):
        """Al acabar el turno, por lo que sea: los detenidos a tu cargo se los lleva una unidad, se devuelve la dotación,
        se retira lo del aviso en curso y se devuelve el coche patrulla prestado."""
        self.sis.policia_servicio.fin_turno(t)
        self._aviso_limpiar(t.get("aviso"))
        t["aviso"] = None
        v = t.get("patrulla")
        if v is not None and t.get("prestada") and not v.muerto and v in self.vehiculos:
            if self.j.veh is v:
                self.salir_vehiculo(forzado=True)
            self.quitar_vehiculo(v)

    def terminar_turno(self):
        if not self.de_servicio():
            return
        self.son("emisora", cat="interfaz", vol=0.6)
        self.terminar_trabajo(AJ.frase("frases_fin"))

    # ------------------------------------------------------------------ faltas y delitos estando de servicio
    def _sospechoso_cerca(self, radio=None):
        t = self.trabajo or {}
        a = t.get("aviso")
        if not a:
            return False
        x, y = self.pos()
        radio = AJ("radio_fuerza") if radio is None else radio
        if any(not s.muerto and s.dist(x, y) < radio for s in a.get("sospechosos", [])):
            return True
        v = a.get("veh")
        if v is not None and a.get("fase") == "seguir" and (a.get("tipo") == "persecucion" or a.get("huyo")):
            radio = max(radio, AJ("radio_fuerza_vehiculo"))      # huye en coche: se aleja deprisa, y pararlo a tiros o a golpes es lo que toca
        return v is not None and not v.muerto and v.dist(x, y) < radio

    def _te_atacan(self):
        """¿Hay cerca alguien que te ataca o que te ha atacado primero? (1.8.4, foro: defenderte de un atracador, de un rival
        o de quien sea, estando de servicio, no es una falta, aunque no sea del aviso)."""
        x, y = self.pos()
        r = AJ("peligro_metros")
        return any(not p.muerto and p.tipo not in ("civil", "policia", "aliado", "perro", "perro_policia")
                   and (getattr(p, "hostil", False) or getattr(p, "agresor", False)) and p.dist(x, y) < r for p in self.personas)

    def fuerza_justificada(self, texto):
        """De servicio: disparar, golpear o abatir a quien hay que parar no es falta. Vale contra los sospechosos del aviso
        y contra quien te ataca."""
        if not self.de_servicio() or texto not in (None, tr("disparos en la vía pública"), tr("matar a quien no te atacaba")):
            return False
        return self._sospechoso_cerca() or self._te_atacan()

    def delito_de_servicio(self, puntos, texto, bruto=None):
        """Has hecho algo que sería delito, estando de servicio. Devuelve True si no cuenta como tal: la fuerza justificada
        no cuenta, y una falta se queda en un apercibimiento. Con un delito grave, según «De agente, el rigor de asuntos
        internos», te quitan la placa y entonces sí cuenta. 1.8.4, foro: antes cada ráfaga o cada golpe contaba aparte y en
        unos segundos se llegaba al tope; ahora un mismo lance cuenta una vez, salvo con el rigor estricto."""
        if not self.de_servicio():
            return False
        if self.fuerza_justificada(texto):
            return True
        motivo = texto or tr("uso indebido de la fuerza")
        rigor = self.cfg["policia_rigor"]
        bruto = puntos if bruto is None else bruto
        if (rigor == "estricto" and puntos >= 2) or (rigor == "normal" and bruto >= AJ("expulsion_puntos")):
            self.expulsar_policia(motivo)
            return False
        if rigor != "estricto" and self.t - getattr(self, "_t_falta_servicio", -999.0) < AJ("falta_cada"):
            return True                                          # el mismo lance: ya está apuntado
        self._t_falta_servicio = self.t
        grabada = self.sis.policia_equipo.falta_grabada()        # con la cámara corporal encendida, queda grabada
        if grabada:
            self.decir(grabada)
        if self.apercibir(motivo):
            return bool(self.j.policia.get("alta"))              # suspendid[o|a]: sigues siendo agente y no cuenta como delito; expulsad[o|a]: sí
        return True

    def apercibir(self, motivo):
        """Un apercibimiento. Devuelve True si con este se acaba el servicio: al llegar al tope, según la opción
        «Al llegar al tope de apercibimientos», te expulsan (como antes) o te suspenden unos días, con curso o sin él."""
        pol = self.j.policia
        self.caducar_apercibimientos()
        pol["apercibimientos"] = int(pol.get("apercibimientos", 0)) + 1
        pol["ultima_falta"] = self.dia
        pol["limpios"] = 0
        tope = AJ.entero("apercibimientos")
        if pol["apercibimientos"] >= tope:
            modo = self.cfg["policia_tope"]
            if modo == "expulsion":
                self.expulsar_policia(motivo)
            else:
                self.suspender_policia(motivo, curso=modo == "curso")
            return True
        self.son("multa", cat="interfaz")
        self.decir(AJ.frase("frases_apercibimiento", motivo=motivo, n=pol["apercibimientos"], tope=tope))
        return False

    def suspender_policia(self, motivo, curso=False):
        """Suspensión de empleo y sueldo (1.8.3, foro): unos días sin servicio, y con «curso», la mitad de días y un curso de
        reciclaje en una comisaría para volver. Conservas la placa, el rango y el historial; los apercibimientos vuelven a cero."""
        j = self.j
        pol = j.policia
        if not pol.get("alta"):
            return
        dias = max(1, int(self.cfg["policia_suspension_dias"]))
        if curso:
            dias = max(1, (dias + 1) // 2)
        pol["suspendido_hasta"] = self.dia + dias
        pol["curso_pendiente"] = bool(curso)
        pol["apercibimientos"] = 0
        pol["suspensiones"] = int(pol.get("suspensiones", 0)) + 1
        j.stats["suspensiones_policia"] = j.stats.get("suspensiones_policia", 0) + 1
        if self.de_servicio():
            self.terminar_trabajo(None)
        self.son("mision_fallo", cat="interfaz")
        self.cambiar_ciudadania(-2.0)
        self.decir(AJ.frase("frases_suspension", motivo=motivo, dias=dias, dia=self.dia + dias + 1)
                   + (" " + AJ.frase("frases_curso_pendiente") if curso else ""))

    def suspension_motivo(self):
        """Por qué no puedes entrar de servicio estando suspendid[o|a], o cadena vacía."""
        pol = self.j.policia
        if int(pol.get("suspendido_hasta", -1)) >= self.dia:
            return AJ.frase("frases_suspendido", dia=int(pol["suspendido_hasta"]) + 1) + " " + tr("Hoy es el día {hoy}.").format(hoy=self.dia)
        if pol.get("curso_pendiente"):
            return AJ.frase("frases_falta_curso")
        return ""

    def hacer_curso_reciclaje(self):
        pol = self.j.policia
        if not pol.get("curso_pendiente"):
            return False
        horas = AJ("curso_reciclaje_horas")
        self.pasar_horas(horas)
        pol["curso_pendiente"] = False
        pol["apercibimientos"] = 0
        pol["ultima_falta"] = self.dia
        self.son("diploma", cat="interfaz")
        self.decir(AJ.frase("frases_curso_hecho", horas=AJ.entero("curso_reciclaje_horas")), True)
        return True

    def caducar_apercibimientos(self, servicio_limpio=False):
        """Los apercibimientos caducan (1.8.3, foro), según la opción «Los apercibimientos caducan»: se borra uno cada tantos
        avisos resueltos sin faltas, o cada tantos días sin ninguna falta. Con «nunca», se quedan como antes."""
        pol = self.j.policia
        modo = self.cfg["policia_caducan"]
        if modo == "nunca" or not pol.get("alta"):
            return
        if servicio_limpio:
            pol["limpios"] = int(pol.get("limpios", 0)) + 1
        n = int(pol.get("apercibimientos", 0))
        if n <= 0:
            pol["limpios"], pol["ultima_falta"] = 0, self.dia
            return
        cada_serv = max(1, AJ.entero("caduca_servicios_" + modo))
        cada_dia = max(1, AJ.entero("caduca_dias_" + modo))
        quitar = 0
        if int(pol.get("limpios", 0)) >= cada_serv:
            quitar += int(pol["limpios"]) // cada_serv
            pol["limpios"] = int(pol["limpios"]) % cada_serv
        desde = int(pol.get("ultima_falta", pol.get("alta", self.dia)))
        if self.dia - desde >= cada_dia:
            k = (self.dia - desde) // cada_dia
            quitar += k
            pol["ultima_falta"] = desde + k * cada_dia
        if quitar:
            pol["apercibimientos"] = max(0, n - quitar)
            self.son("notificacion", cat="interfaz")
            self.decir(AJ.frase("frases_caduca", n=pol["apercibimientos"]))

    def expulsar_policia(self, motivo):
        j = self.j
        if not j.policia.get("alta"):
            return
        self.sis.policia_servicio.vaciar_taquilla()              # el uniforme del cuerpo se queda en la comisaría
        j.policia = {"expulsado": self.dia + AJ.entero("expulsion_dias"), "motivo": motivo}      # el motivo, para repetirlo en la comisaría (1.8.4, foro)
        j.stats["expulsiones_policia"] = j.stats.get("expulsiones_policia", 0) + 1
        if self.de_servicio():
            self.terminar_trabajo(None)
        self.son("mision_fallo", cat="interfaz")
        self.cambiar_ciudadania(-6.0)
        self.decir(AJ.frase("frases_expulsion", motivo=motivo) + " " + AJ.frase("frases_expulsion_vuelta", dia=int(j.policia["expulsado"]) + 1, hoy=self.dia))

    def buscado_de_servicio(self):
        """De servicio y con la policía buscándote (1.8.4, foro): antes te quitaban la placa en el acto, sin decir por qué
        ni contar como falta. Ahora se acaba el turno con el motivo dicho y cuenta como un apercibimiento; al llegar al tope,
        suspensión o expulsión según Opciones. Con el rigor estricto de asuntos internos, la placa, como antes."""
        motivo = getattr(self, "_motivo_busqueda", None) or tr("te busca la policía")
        self._motivo_busqueda = None
        if self.cfg["policia_rigor"] == "estricto":
            self.expulsar_policia(motivo)
            return
        self.son("emisora", cat="interfaz")
        self.terminar_trabajo(None)
        self.decir(AJ.frase("frases_buscado_servicio", motivo=motivo), True)
        if self.apercibir(motivo):
            return                                               # suspensión o expulsión: lo dicen ellas, con el día de volver
        self.decir(AJ.frase("frases_volver_sin_busqueda"))

    # ------------------------------------------------------------------ rendirse: sospechosos y morosos
    def se_rinde_con(self, p, dano):
        """Un golpe a alguien a quien hay que detener o solo asustar: si con él queda bastante tocado, se rinde en vez de
        caer. Devuelve True si se ha rendido (y entonces el golpe no le hace más)."""
        if getattr(p, "rendido", False) or not (getattr(p, "sospechoso", False) or getattr(p, "intimidar", False)):
            return False
        entera = float(getattr(p, "salud_entera", p.salud) or p.salud)
        if p.salud - dano > entera * AJ("rendicion_salud") / 100.0 or dano >= entera * 2.5:      # o aguanta, o era una barbaridad: eso no hay quien lo sobreviva
            return False
        p.salud = max(1.0, min(p.salud, entera * 0.25))
        self.rendir_persona(p)
        return True

    def rendir_persona(self, p, frase=True):
        p.rendido = True
        p.hostil, p.estado, p.t_estado, p.arma = False, "quieto", 0.0, None
        p.ha_resistido = bool(getattr(p, "ha_resistido", False) or getattr(p, "agresor_real", False))
        if self.objetivo is p:
            self.objetivo = None
        self.voz_persona(p, "dolor")
        if frase:
            if getattr(p, "intimidar", False):
                self.decir(tr('{nombre} suelta lo que lleva y se encoge: ').format(nombre=(p.nombre)) + random.choice([tr("¡Ya, ya! ¡Mañana tiene su dinero!"), tr("¡Basta! ¡Pago, pago!"), tr("¡Vale! ¡Lo he entendido!")]) + tr(" Ya está: no le toques más."))
            elif getattr(p, "caza", False):                      # quien buscas por una recompensa: con su frase (recompensas.py)
                from . import recompensas
                self.decir(recompensas.AJ.frase("frases_rinde", alias=getattr(p, "caza_alias", p.nombre)))
            else:
                self.decir(AJ.frase("frases_se_rinde", nombre=p.nombre) + tr(" Acércate y pulsa Intro para detenerle."))

    def agente_al_aturdir(self, p):
        """Has rociado o aturdido a alguien (defensa.py, al darle): de servicio, si es un sospechoso del aviso, se rinde
        casi siempre. Devuelve True si se ha rendido. Aunque no lo llamen, agente_servicio.py lo mira en cada fotograma."""
        if not self.de_servicio():
            return False
        p.aturdido_visto = True
        return self.sis.policia_servicio.al_aturdir(p)

    # ------------------------------------------------------------------ dar el alto
    def dar_alto(self):
        """La H, a pie y de servicio: das el alto. A veces basta."""
        t = self.trabajo or {}
        a = t.get("aviso")
        if not self.de_servicio() or not a:
            return False
        j = self.j
        if self._alto_a_pie_vehiculo(a):
            return True
        cerca = [s for s in a.get("sospechosos", []) if not s.muerto and not getattr(s, "rendido", False) and s.dist(j.x, j.y) < 18]
        if not cerca and not (a["tipo"] == "pelea" and a.get("fase") == "pelea" and a["lugar_xy"] and math.hypot(a["lugar_xy"][0] - j.x, a["lugar_xy"][1] - j.y) < 20):
            return False
        self.decir(AJ.frase("frases_alto"), True)
        if self.t - self.t_alto < 4.0:
            return True                                          # no por gritar más seguido obedecen antes
        self.t_alto = self.t
        if a["tipo"] == "pelea" and a.get("fase") == "pelea":
            self._pelea_alto(a)
            return True
        armado = self.arma()["tipo"] == "fuego"
        for s in cerca:
            if getattr(s, "alto_dado", 0) >= 2:
                continue
            s.alto_dado = getattr(s, "alto_dado", 0) + 1
            prob = AJ("alto_prob") + (AJ("alto_arma") if armado else 0) + (20 if s.estado == "huye" and not s.hostil else 0) - 25 * (s.alto_dado - 1)
            prob += self.sis.policia_servicio.extra_alto()      # de uniforme, te obedecen algo más
            if random.random() * 100 < prob:
                self.rendir_persona(s)
            else:
                self.decir(AJ.frase("frases_no_obedece", nombre=s.nombre))
        return True

    def _alto_a_pie_vehiculo(self, a):
        """La H a pie junto al coche del conductor temerario (1.8.3): si va despacio o está parado, en un semáforo o en
        un atasco, te ve y para, como con la sirena; si no, sigue y se convierte en una persecución. Si va deprisa, no te
        oye, y se dice qué hacer. Devuelve True si el alto era para él."""
        v = a.get("veh")
        j = self.j
        if j.veh or a["tipo"] != "temerario" or a.get("fase") != "seguir" or a.get("huyo") or v is None or v.muerto:
            return False
        d = v.dist(j.x, j.y)
        if d > AJ("alto_pie_metros") * 2.5:
            return False
        if d > AJ("alto_pie_metros") or abs(v.vel) > AJ("alto_pie_vel"):
            self.decir(AJ.frase("frases_demasiado_deprisa"), True)
            return True
        self.decir(AJ.frase("frases_alto"), True)
        if self.t - self.t_alto < 4.0:
            return True
        self.t_alto = self.t
        if random.random() * 100 < AJ("temerario_obedece") and v.salud > v.salud_max * 0.5:
            self._parar_vehiculo(a, AJ.frase("frases_alto_pie_para"))
        else:
            self._temerario_huye(a, v)
        return True

    def _temerario_huye(self, a, v):
        """El conductor temerario no para: ahora es una persecución, y pararle a golpes es lo que toca."""
        a["huyo"] = True
        v.hostil = True
        v.no_embestir = False
        v.vel_obj = min(v.modelo["vel_max"] * 0.62, 21.0)
        a["limite"] = max(a["limite"], 160.0)
        self.decir(AJ.frase("frases_no_para"))
        self.agente_como_parar()

    # ------------------------------------------------------------------ los avisos
    def _sospechoso(self, clase, x, y, nombre):
        f = G.enemigo(G.grupo(clase, tipo=nombre, arma="navaja", salud=70))
        e = G.vestir(Persona("enemigo", *self.mundo.punto_libre(x + random.uniform(-4, 4), y + random.uniform(-4, 4)), nombre or f["nombre"]), f)
        e.nombre = nombre or f["nombre"]
        e.salud_entera = e.salud
        e.sospechoso, e.tag, e.agresor, e.activo = True, "aviso", True, True
        e.hostil, e.estado = False, "quieto"
        e.t_disparo = random.uniform(1.5, 2.5)
        self.personas.append(e)
        return e

    def _aviso_nuevo(self):
        t = self.trabajo
        x, y = self.pos()
        m = self.mundo
        con_calles = m.tipo != "mar" and m.NX >= 2 and m.NY >= 2
        ops = [a for a in avisos(self) if a["tipo"] in ("robo", "pelea") or (con_calles and any(mo in self.modelos for mo in (a.get("modelos") or ["sedan"])))]
        if not ops:
            return
        d = random.choices(ops, weights=[max(0.01, float(a.get("peso", 1) or 1)) for a in ops])[0]
        lugares = [l for l in m.lugares.values() if l.tipo not in ("salida", "muelle", "embarcadero", "comisaria") and "xy" not in l.d]
        if d["tipo"] == "robo":
            con_caja = [l for l in lugares if G.caja_local(l.tipo) is not None]
            lugares = con_caja or lugares
        lejos = 380 if d["tipo"] in ("temerario", "persecucion") else 650      # a un vehículo que huye hay que poder alcanzarlo
        cerca = [l for l in lugares if 120 <= math.hypot(l.x - x, l.y - y) <= lejos] or sorted(lugares, key=lambda l: math.hypot(l.x - x, l.y - y))[:3]
        if not cerca:
            return
        l = random.choice(cerca)
        dist = math.hypot(l.x - x, l.y - y)
        modelos = [mo for mo in (d.get("modelos") or ["sedan"]) if mo in self.modelos] or ["sedan"]
        modelo = random.choice(modelos)
        a = {"def": d, "tipo": d["tipo"], "lugar": l, "lugar_xy": (l.x, l.y), "fase": "ir", "sospechosos": [], "veh": None, "modelo": modelo,
             "limite": AJ("llegada_base") + dist * AJ("llegada_por_metro"), "plazo": AJ("llegada_base") + dist * AJ("llegada_por_metro"), "t0": self.t, "detenidos": 0, "abatidos": 0, "escapados": 0, "excesos": 0, "extra": 0, "pacifico": False}
        t["aviso"] = a
        self.pol_progreso(a)                                    # los avisos suben de dificultad y de paga (reserva_policia.py, 1.8.3)
        frases = [str(f) for f in (d.get("frases") or []) if str(f).strip()] or [tr("Central a patrulla: aviso en {lugar}.")]
        texto = random.choice(frases).replace("{lugar}", l.nombre).replace("{modelo}", self.modelos[modelo]["nombre"])
        t["texto"] = f"{d.get('nombre', tr('Aviso'))}: {l.nombre}."
        self.son("emisora", cat="interfaz")
        if d["tipo"] in ("temerario", "persecucion"):
            self._aviso_vehiculo(a)
        else:
            self.gps_a_lugar(l, auto=True, callar=True)
        self.decir(texto + tr(' {situar}. Tienes {int} segundos para llegar.').format(situar=(self.situar(l.x, l.y, tr('Está'))), int=(int(a['limite']))), canal="policia")
        if d["tipo"] == "temerario":
            self.agente_como_temerario()
        if self.gps:
            self.repetir_gps_suave()

    def _aviso_vehiculo(self, a):
        l, m = a["lugar"], self.mundo
        x, y, d = m.plaza_junto_a(l)
        x, y = (x, m.carril("H", m._idx(y, m.NY), d)) if d in (1, 3) else (m.carril("V", m._idx(x, m.NX), d), y)
        mo = self.modelos[a["modelo"]]
        v = self.crear_vehiculo(mo["id"], x, y, d, "huida", f"{mo['nombre']} {tr('a la fuga') if a['tipo'] == 'persecucion' else tr('del conductor temerario')}", "objetivo")
        v.ocupado = True
        v.hostil = a["tipo"] == "persecucion"
        v.no_embestir = a["tipo"] != "persecucion"               # solo conduce mal: el piloto y la frenada automática no se le echan encima (1.8.3)
        v.vel_obj = min(mo["vel_max"] * (0.6 if a["tipo"] == "persecucion" else 0.45), 20.0 if a["tipo"] == "persecucion" else 15.0)
        a["veh"], a["fase"], a["t_detras"] = v, "seguir", 0.0
        a["salud_ref"], a["t_guia"] = v.salud, 0.0
        a["limite"] = a["plazo"] = max(a["limite"], 150.0)
        self.objetivo = v
        self.fijar_gps(v.x, v.y, v.nombre, sigue=v, auto=True, callar=True)
        if a["tipo"] == "persecucion":
            self.agente_como_parar()

    def _aviso_limpiar(self, a):
        if not a:
            return
        self.sis.policia_servicio.limpiar_aviso(a)              # los refuerzos se van
        for s in a.get("sospechosos", []):
            if s in self.personas and not s.muerto:
                self.personas.remove(s)
        v = a.get("veh")
        if v is not None and not v.muerto and v in self.vehiculos and v is not self.j.veh:
            self.quitar_vehiculo(v)
        if self.gps:
            self.quitar_gps_auto()
        if self.objetivo is v or self.objetivo in a.get("sospechosos", []):
            self.objetivo = None

    def _aviso_fin(self, texto, pagar=True):
        """Se cierra el aviso en curso: se paga según cómo haya acabado y la emisora queda a la espera del siguiente."""
        t = self.trabajo
        a = t.get("aviso")
        if not a:
            return
        j, pol = self.j, self.j.policia
        d = a["def"]
        total = max(1, a["detenidos"] + a["abatidos"] + a["escapados"]) if a["tipo"] != "pelea" or not a["pacifico"] else 1
        bien = a["detenidos"] + (1 if a["pacifico"] else 0)
        parte = min(1.0, (bien + 0.5 * a["abatidos"]) / total) if pagar else 0.0
        self._aviso_limpiar(a)
        t["aviso"] = None
        t["espera"] = AJ.entre("espera_min", "espera_max")
        t["texto"] = tr("Estás de servicio: a la espera de un aviso de la emisora.")
        if texto:
            self.decir(texto)
        eq = self.sis.policia_equipo
        for linea in a.get("informe", []):                       # el motivo de cada baja (policia_equipo.py)
            self.decir(linea)
        grabado = eq.grabado(a)                                  # el aviso entero, grabado por la cámara corporal
        if grabado and a.get("motivos") and not a["excesos"]:
            a["excesos"] = 1                                     # lo que está grabado no se perdona
        eq.tras_aviso(a, grabado)                                # a veces, al rato, alguien te denuncia
        motivos = " ".join(AJ.frase("frases_exceso_" + k) for k in dict.fromkeys(a.get("motivos", [])))
        if a["excesos"]:
            self.son("multa", cat="interfaz")
            self.decir(AJ.frase("frases_excesivo") + (" " + motivos if motivos else ""))
            if grabado:
                self.decir(eq.investigar())
                parte = 0.0                                      # la paga queda retenida mientras te investigan
            if self.apercibir(tr("uso excesivo de la fuerza")):
                return
        elif motivos:                                            # con el rigor tolerante: se dice, pero no se apunta
            self.son("emisora", cat="interfaz", vol=0.6)
            self.decir(motivos + " " + AJ.frase("frases_exceso_perdonado"))
        if parte <= 0:
            return
        if not a["excesos"]:
            self.caducar_apercibimientos(servicio_limpio=True)  # un aviso bien resuelto acerca el borrado de un apercibimiento
        antes = self.rango_policia()
        rapido = AJ("bono_rapidez") if (self.t - a["t0"]) < a["plazo"] * 0.6 else 0          # resuelto en poco más de la mitad del plazo que se dio para llegar
        vivos = eq.extra_vivos(a)                                # los detenidos que traes vivos valen más
        self.sis.estilos.al_aviso(a)                             # de patrulla, cuentan para ascender (estilos.py)
        paga = int((float(d.get("paga", 120)) * parte + rapido + a["extra"] + vivos) * (1.0 + AJ("rango_extra") / 100.0 * antes) * (1.1 if j.ciudadania >= 40 else 1.0) * float(a.get("paga_mult", 1.0)))
        paga = int(paga * self.sis.policia_servicio.factor_paga())      # de uniforme, algo más
        t["hechas"] += 1
        t["ganado"] += paga
        pol["avisos"] = int(pol.get("avisos", 0)) + 1
        j.stats["serv_policia"] = int(j.stats.get("serv_policia", 0)) + 1
        j.stats["servicios"] = j.stats.get("servicios", 0) + 1
        self.dar_dinero(paga, tr("Aviso resuelto"))
        if vivos:
            self.decir(eq.frase_vivos(vivos))
        self.cambiar_ciudadania(0.8 * self.sis.estilos.factor("ciudadania_aviso"))
        if self.rango_policia() > antes:
            self.son("ascenso", cat="interfaz")
            self.decir(AJ.frase("frases_ascenso", rango=self.rango_policia_txt(), extra=AJ.entero("rango_extra") * self.rango_policia()))

    def _exceso(self, a, clave):
        """Un exceso en el aviso, con su motivo, que se dice al cerrarlo (1.8.4, foro: antes no se sabía por qué). Con el
        rigor tolerante, solo cuenta abatir a quien se había rendido o no se resistía; lo demás se dice y no se apunta."""
        a.setdefault("motivos", []).append(clave)
        if self.cfg["policia_rigor"] != "tolerante" or clave == "rendido":
            a["excesos"] += 1

    def _apuntar_baja(self, a, s):
        """Un sospechoso ha caído. Si no te había atacado, es un exceso."""
        a["abatidos"] += 1
        self.j.policia["bajas"] = int(self.j.policia.get("bajas", 0)) + 1
        exceso = not getattr(s, "ha_resistido", False) or getattr(s, "rendido", False)
        if exceso:
            self._exceso(a, "rendido")
        self.sis.policia_equipo.informe_baja(a, s, exceso)      # el motivo queda en el informe

    def detener_sospechoso(self, s, antes=""):
        """Intro junto a un sospechoso rendido: esposas. `antes` se dice delante (cómo le has reducido)."""
        t = self.trabajo or {}
        a = t.get("aviso")
        if not a or s not in a.get("sospechosos", []):
            return False
        a["sospechosos"].remove(s)
        custodia = self.sis.policia_servicio.custodiar(s)       # con «los llevas tú», se queda esposado a tu lado
        if not custodia and s in self.personas:
            self.personas.remove(s)
        a["detenidos"] += 1
        a["vivos"] = int(a.get("vivos", 0)) + 1
        self.j.policia["detenciones"] = int(self.j.policia.get("detenciones", 0)) + 1
        self.j.stats["detenidos"] = self.j.stats.get("detenidos", 0) + 1
        self.son("esposas", cat="interfaz")
        self.decir(antes + f"{s.nombre}: " + (custodia or AJ.frase("frases_detenido")), True)
        return True

    def agente_intro(self):
        """Intro estando de servicio: detener a quien se ha rendido o tratar con el conductor que ha parado. Devuelve True si había algo."""
        t = self.trabajo or {}
        a = t.get("aviso") if self.de_servicio() else None
        if not a:
            return self.de_servicio() and self.sis.policia_servicio.intro()      # meter en la patrulla a los detenidos que llevas
        j = self.j
        x, y = self.pos()
        if not j.veh:
            rendidos = [s for s in a["sospechosos"] if not s.muerto and getattr(s, "rendido", False) and s.dist(x, y) < 6.0]
            if rendidos:
                self.detener_sospechoso(min(rendidos, key=lambda s: s.dist(x, y)))
                return True
            alcanzados = [s for s in self.huidos(a) if s.dist(x, y) <= self.alcance_intro()]
            if alcanzados:                                       # le has dado alcance corriendo: Intro le reduce y le esposas (1.8.3)
                s = min(alcanzados, key=lambda q: q.dist(x, y))
                self.rendir_persona(s, frase=False)
                self.son("golpe", xy=(s.x, s.y), ref=5, maxd=40, vol=0.6)
                self.detener_sospechoso(s, antes=AJ.frase("frases_reducido", nombre=s.nombre) + " ")
                return True
        v = a.get("veh")
        if v is not None and a.get("fase") == "parado" and not v.muerto and v.dist(x, y) < (14 if j.veh else 8) and (not j.veh or abs(j.veh.vel) < 3):
            self._menu_conductor(a)
            return True
        return self.sis.policia_servicio.intro()

    def _menu_conductor(self, a):
        from .menus import Menu, Opcion
        app = self.app
        huyo = a["tipo"] == "persecucion" or a.get("huyo")
        euros = AJ.entero("multa_importe") * (2 if huyo else 1)

        def cerrar(texto, marcha=False, **cambios):
            app.cerrar(m)
            for k, n in cambios.items():
                a[k] = a.get(k, 0) + n
            v = a.get("veh")
            if v is not None:
                a["veh"] = None
                se_va = self.sis.policia_servicio.conductor_se_va(v) if marcha else ""      # multado o avisado, arranca y se va
                if se_va:
                    texto += " " + se_va
                else:                                            # el coche se queda ahí, como uno más: no desaparece delante de ti
                    v.tag, v.ocupado, v.hostil = None, False, False
            self._aviso_fin(texto)

        def multar():
            self.j.policia["multas"] = int(self.j.policia.get("multas", 0)) + 1
            self.son("multa", cat="interfaz")
            cerrar(AJ.frase("frases_multa", euros=euros), marcha=True, detenidos=1, extra=int(euros * AJ("multa_comision") / 100.0))

        def avisar():
            self.cambiar_ciudadania(1.0)
            cerrar(AJ.frase("frases_aviso"), marcha=True, detenidos=1)

        def detener():
            self.son("esposas", cat="interfaz")
            self.j.policia["detenciones"] = int(self.j.policia.get("detenciones", 0)) + 1
            self.j.stats["detenidos"] = self.j.stats.get("detenidos", 0) + 1
            if not huyo:
                self._exceso(a, "detener")
            v = a.get("veh")
            custodia = self.sis.policia_servicio.custodiar_conductor(tr("El conductor"), v.x, v.y) if v is not None else ""
            a["vivos"] = int(a.get("vivos", 0)) + 1
            cerrar(tr("El conductor: ") + (custodia or AJ.frase("frases_detenido")), detenidos=1, extra=40 if huyo else 0)
        ops = [Opcion(tr('Ponerle una multa de {euros} euros').format(euros=(euros)), multar, ayuda=tr("Lo que toca por conducir así. Te llevas una parte como gratificación.")),
               Opcion(tr("Dejarlo en un aviso"), avisar, ayuda=tr("Sin multa. A los vecinos les gusta un agente con mano izquierda: sube tu prestigio."))]
        ops.insert(0, Opcion(tr("Detener al conductor"), detener, ayuda=tr("Ha huido de la policía: procede la detención.") if huyo
                             else tr("Solo conducía mal y ha parado cuando se lo has pedido: detenerle es pasarse, y te lo apuntarán.")))
        if not huyo:
            ops.append(ops.pop(0))
        m = Menu(app, tr("El conductor baja la ventanilla") + (tr(": «Vale, me ha pillado»") if huyo else tr(": «¿He hecho algo, agente?»")), ops, escapable=False)
        app.abrir(m)

    # ------------------------------------------------------------------ cada fotograma
    def actualizar_agente(self, dt):
        if not self.de_servicio():
            return
        t = self.trabajo
        j = self.j
        if j.estrellas or self.mundo.tipo in ("mar", "isla") or not self.mundo.policia:
            if j.estrellas and j.policia.get("alta"):
                self.buscado_de_servicio()
            else:
                self.terminar_trabajo(tr("Aquí no hay servicio de patrulla. Fin del turno."))
            return
        self.sis.policia_servicio.actualizar(dt)                 # refuerzos, detenidos a tu cargo y sospechosos aturdidos
        if not self.de_servicio():
            return
        a = t.get("aviso")
        if a is None:
            if not self.sis.policia_servicio.espera_avisos():   # con detenidos a tu cargo, la central espera a que los entregues
                return
            t["espera"] -= dt
            if t["espera"] <= 0:
                t["espera"] = 6.0
                self._aviso_nuevo()
            return
        if a["lugar"].mapa != self.mundo.id:                     # te has ido a otra localidad con un aviso pendiente
            a["sospechosos"], a["veh"] = [], None
            self._aviso_fin(AJ.frase("frases_tarde"), pagar=False)
            return
        x, y = self.pos()
        tipo = a["tipo"]
        if a["fase"] in ("ir", "seguir"):
            antes = a["limite"]
            a["limite"] -= __import__("juego.accesibilidad", fromlist=["x"]).reloj(self, dt)       # con el tiempo de más de Opciones (1.8.3)
            if antes > 30 >= a["limite"]:
                self.decir(tr("Central: le quedan treinta segundos."), canal="policia")
            if a["limite"] <= 0:
                self._aviso_fin(AJ.frase("frases_tarde" if a["fase"] == "ir" else "frases_escapa"), pagar=False)
                return
        else:                                                    # ya estabas en ello: si te marchas, el aviso se da por perdido
            foco = [(s.x, s.y) for s in a["sospechosos"] if not s.muerto] or ([(a["veh"].x, a["veh"].y)] if a.get("veh") is not None else [])
            if foco and min(math.hypot(fx - x, fy - y) for fx, fy in foco) > AJ("abandono_metros") and not self.sis.policia_servicio.sostiene(a):
                self._aviso_fin(AJ.frase("frases_abandono"), pagar=False)
                return
        if tipo in ("robo", "pelea"):
            self._aviso_a_pie(a, x, y, dt)
        else:
            self._aviso_rodado(a, x, y, dt)

    def _aviso_a_pie(self, a, x, y, dt):
        l = a["lugar"]
        d = a["def"]
        if a["fase"] == "ir":
            if math.hypot(l.x - x, l.y - y) > 42:
                return
            if self.gps:
                self.quitar_gps_auto()
            clase = d.get("sospechoso") or "atracador"
            if a["tipo"] == "pelea":
                a["sospechosos"] = [self._sospechoso(clase, l.x, l.y, n) for n in random.sample([tr("El de la camisa rota"), tr("El grandullón"), tr("El del chándal"), tr("El de la gorra"), tr("El borracho")], 2)]
                for s in a["sospechosos"]:
                    s.arma = None
                a["fase"], a["t_golpe"] = "pelea", 0.0
                self.decir(tr('Ahí están: dos tipos pegándose delante de {nombre}. Bájate, acércate y da el alto con la H, o sepáralos como puedas.').format(nombre=(l.nombre)))
                return
            n = random.randint(*sorted((int(d.get("n_min", 1) or 1), int(d.get("n_max", 1) or 1)))) + int(a.get("n_mas", 0))      # más atracadores en los avisos difíciles (1.8.3)
            for k in range(n):
                s = self._sospechoso(clase, l.x, l.y, tr("Atracador") if n == 1 else tr('Atracador {v}').format(v=(k + 1)))
                r = random.random()
                if r < 0.25:
                    s.plan = "entrega"
                elif r < 0.55:
                    s.plan, s.estado, s.t_estado = "huye", "huye", 60.0
                else:
                    s.plan, s.hostil, s.estado, s.ha_resistido = "pelea", True, "ataca", True
                a["sospechosos"].append(s)
            a["fase"] = "actuar"
            self.son("alarma", xy=(l.x, l.y), ref=10, maxd=120, vol=0.5)
            self.decir((tr("Sale un tipo") if n == 1 else tr('Salen {n} tipos').format(n=(n))) + tr(' de {nombre} con la caja. Bájate del coche: da el alto con la H, y si no obedecen, redúcelos. Q para fijar.').format(nombre=(l.nombre)))
            return
        if a["tipo"] == "pelea" and a["fase"] == "pelea":
            a["t_golpe"] -= dt
            if a["t_golpe"] <= 0:
                a["t_golpe"] = random.uniform(0.7, 1.4)
                s = random.choice(a["sospechosos"])
                self.son("golpe", xy=(s.x, s.y), ref=5, maxd=60, vol=0.8)
                if random.random() < 0.3:
                    self.voz_persona(s, "dolor")
            if any(s.salud < s.salud_entera or s.muerto or getattr(s, "rendido", False) for s in a["sospechosos"]):      # te has metido a golpes: ahora van a por ti
                for s in a["sospechosos"]:
                    if not s.muerto and not getattr(s, "rendido", False):
                        s.hostil, s.estado, s.arma = True, "ataca", None
                        s.ha_resistido = True                    # 1.8.4, foro: van a por ti, así que pararles no es un exceso
                a["fase"] = "actuar"
            return
        # fase «actuar»: hasta que no quede nadie por resolver
        for s in list(a["sospechosos"]):
            if s.muerto:
                a["sospechosos"].remove(s)
                self._apuntar_baja(a, s)
            elif getattr(s, "plan", "") == "entrega" and not getattr(s, "rendido", False) and s.dist(x, y) < 14:
                self.rendir_persona(s)
            elif not getattr(s, "rendido", False) and self.sis.policia_servicio.perdido(a, s, x, y):      # con refuerzos, más margen
                a["sospechosos"].remove(s)
                if s in self.personas:
                    self.personas.remove(s)
                a["escapados"] += 1
                s.perdido = True                                 # para quien patrulla contigo, si le perseguía (patrulla_ordenes.py)
                self.decir(tr('{nombre} se ha perdido de vista.').format(nombre=(s.nombre)))
        self._seguir_huidos(a, x, y, dt)
        self.sis.aviso_pendientes.actuar(a, dt)                  # quién falta, lo que dice la O, el GPS y el cierre si no avanza (aviso_pendientes.py)
        if not a["sospechosos"]:
            if a["abatidos"] and not a["detenidos"]:
                self._aviso_fin(AJ.frase("frases_abatido"))
            elif a["escapados"] and not a["detenidos"] and not a["abatidos"]:
                self._aviso_fin(AJ.frase("frases_escapa"), pagar=False)
            else:
                self._aviso_fin(tr("Central: recibido. Aviso resuelto."))

    def huidos(self, a=None):
        """Los sospechosos del aviso en curso que huyen a pie sin pelear: el conductor que se ha bajado, el atracador que corre."""
        if a is None:
            a = (self.trabajo or {}).get("aviso") if self.de_servicio() else None
        if not a:
            return []
        # 1.8.4, foro: quien huía y se ha parado sin aliento (se le acaba el «huye» si le pierdes un rato) sigue siendo un
        # huido: antes dejaba de contar, Intro ya no le detenía y el aviso no se cerraba nunca.
        return [s for s in a.get("sospechosos", []) if not s.muerto and not getattr(s, "rendido", False) and not s.hostil
                and (s.estado == "huye" or getattr(s, "plan", "") == "huye")]

    def alcance_intro(self):
        """Hasta dónde llega Intro para reducir a quien huye: lo mismo que el aviso de «le has alcanzado» (1.8.4, foro:
        el aviso salía a metro y medio más que lo que Intro alcanzaba, y quien corre se alejaba entre una cosa y otra)."""
        return AJ("alcance_metros") * 1.6

    def _seguir_huidos(self, a, x, y, dt):
        """Mientras alguien del aviso huye a pie (1.8.3, foro): el GPS le sigue, el pitido del rastro sale de él (con la
        guía de Opciones), la O dice dónde va, y al alcanzarle se dice que Intro le reduce."""
        huyen = self.huidos(a)
        if not huyen:
            return
        s = min(huyen, key=lambda q: q.dist(x, y))
        d = s.dist(x, y)
        if self.gps is None or (self.gps.get("auto") and self.gps.get("sigue") not in huyen):
            self.fijar_gps(s.x, s.y, s.nombre, sigue=s, auto=True, callar=True)
        if self.policia_guia():
            self.rastro_en(s.x, s.y, dt, alcance=AJ("huida_perder_metros"))
        self.trabajo["texto"] = tr('{nombre} huye a pie: {situar}. El GPS le sigue; alcánzale y pulsa Intro, o dale el alto con la H.').format(
            nombre=s.nombre, situar=self.situar(s.x, s.y, tr("va")))
        if not self.sis.policia_servicio.refuerzos_motivo():
            self.trabajo["texto"] += tr(" Si no le alcanzas, pide refuerzos con Mayúsculas J.")
        if s.estado != "huye" and not getattr(s, "dicho_parado", False):
            s.dicho_parado = True                                # se ha quedado sin aliento: ahí sigue, para alcanzarle
            self.decir(tr('{nombre} se ha parado sin aliento: {situar}. Alcánzale y pulsa Intro.').format(nombre=s.nombre, situar=self.situar(s.x, s.y, tr("está"))))
        if not self.j.veh and d <= AJ("alcance_metros") * 1.5 and not getattr(s, "dicho_alcance", False):
            s.dicho_alcance = True
            self.decir(AJ.frase("frases_alcanzado"), True)
        elif d > AJ("alcance_metros") * 4:
            s.dicho_alcance = False

    def _pelea_alto(self, a):
        if random.random() * 100 < AJ("pelea_alto_prob"):
            for s in a["sospechosos"]:
                s.estado, s.t_estado, s.tag = "huye", 10.0, None
                s.sospechoso = False
            a["sospechosos"] = []
            a["pacifico"] = True
            self._aviso_fin(AJ.frase("frases_pelea_calma"))
            return
        bronca, otro = random.sample(a["sospechosos"], 2)
        otro.estado, otro.t_estado, otro.tag, otro.sospechoso = "huye", 10.0, None, False
        a["sospechosos"] = [bronca]
        bronca.hostil, bronca.estado, bronca.ha_resistido, bronca.arma = True, "ataca", True, None
        a["fase"] = "actuar"
        self.decir(AJ.frase("frases_pelea_bronca") + tr(" Redúcele: Q para fijarle. Cuando se rinda, Intro."))

    def _aviso_rodado(self, a, x, y, dt):
        v = a.get("veh")
        j = self.j
        if a["fase"] in ("seguir", "parado"):
            if v is None or v.muerto or v not in self.vehiculos:
                a["veh"] = None
                a["abatidos"] += 1
                j.policia["bajas"] = int(j.policia.get("bajas", 0)) + 1
                if a["fase"] == "parado" or (a["tipo"] != "persecucion" and not a.get("huyo")):
                    self._exceso(a, "destrozado")                # ya había parado, o solo conducía mal: no era para tanto
                self._aviso_fin(tr("El vehículo ha quedado destrozado, con el conductor dentro. ") + AJ.frase("frases_abatido"))
                return
            if v.ardiendo >= 0:                                  # está ardiendo: ya no hay nada que hacer hasta que reviente
                return
            if a["tipo"] == "temerario" and not a.get("huyo") and v.salud < a.get("salud_ref", v.salud) - 0.5:
                a["salud_ref"] = v.salud                         # le has dado sin que huyera: se dice, una vez, que así no (1.8.3)
                if not a.get("dicho_fuerza"):
                    a["dicho_fuerza"] = True
                    self.son("emisora", cat="interfaz", vol=0.7)
                    self.decir(AJ.frase("frases_no_dispares"))
        if a["fase"] == "parado":
            self._parado_guia(a, v, x, y, dt)
            return
        if a["fase"] == "seguir":
            d = v.dist(x, y)
            if d > 520:
                self._aviso_fin(AJ.frase("frases_escapa"), pagar=False)
                return
            if j.veh and self.gps is None:
                self.fijar_gps(v.x, v.y, v.nombre, sigue=v, auto=True, callar=True)
            if a["tipo"] == "temerario" and not a.get("huyo"):
                radio = AJ("temerario_metros")
                detras = d < radio and j.veh is not None and self.sirena_propia is not None
                antes = a["t_detras"]
                a["t_detras"] = a["t_detras"] + dt if detras else max(0.0, a["t_detras"] - dt)
                if d < radio and j.veh is not None and self.sirena_propia is None and not a.get("dicho_sirena"):
                    a["dicho_sirena"] = True
                    self.decir(tr("Lo tienes delante. Enciende la sirena con la P y mantente detrás."))
                self._temerario_guia(a, v, d, dt, detras, antes)
                if a["t_detras"] >= AJ("temerario_segundos"):
                    if random.random() * 100 < AJ("temerario_obedece") and v.salud > v.salud_max * 0.5:
                        self._parar_vehiculo(a, AJ.frase("frases_para"))
                    else:
                        self._temerario_huye(a, v)
                    return
            if v.salud <= v.salud_max * AJ("persecucion_salud") / 100.0 and (a["tipo"] == "persecucion" or a.get("huyo") or v.salud <= v.salud_max * 0.5):
                if a["tipo"] == "temerario" and not a.get("huyo"):
                    self._exceso(a, "golpes")                    # no le has dado el alto: le has parado a golpes
                if random.random() < 0.5:
                    self._parar_vehiculo(a, AJ.frase("frases_vehiculo_rinde"))
                else:
                    v.ia, v.vel, v.ocupado, v.hostil, v.tag = "aparcado", 0.0, False, False, None
                    if v.canal:
                        v.canal.parar()
                        v.canal = None
                    s = self._sospechoso(a["def"].get("sospechoso") or "atracador", v.x, v.y, tr("Conductor fugado"))
                    s.estado, s.t_estado, s.arma, s.ha_resistido, s.plan = "huye", 60.0, None, True, "huye"
                    a["sospechosos"], a["veh"], a["fase"] = [s], None, "actuar"
                    if self.gps:
                        self.quitar_gps_auto()
                    # 1.8.3, foro: antes huía sin que se supiera adónde, y sin GPS ni Q. Ahora se dice hacia dónde (huye de ti),
                    # el GPS le sigue y la Q le fija; _seguir_huidos le va marcando con el pitido del rastro.
                    dx, dy = (s.x - x, s.y - y) if math.hypot(s.x - x, s.y - y) > 1.0 else (random.uniform(-1, 1), random.uniform(-1, 1))
                    self.fijar_gps(s.x, s.y, s.nombre, sigue=s, auto=True, callar=True)
                    self.son("puerta_coche", xy=(v.x, v.y))
                    self.decir(AJ.frase("frases_conductor_corre", direccion=M.cardinal(M.rumbo_a(dx, dy))))
            return
        if a["fase"] == "actuar":
            self._aviso_a_pie(a, x, y, dt)

    # ------------------------------------------------------------------ la guía al parar a un conductor (1.8.3)
    def policia_guia(self):
        return bool(self.cfg["policia_guia"])

    def rastro_en(self, x, y, dt, alcance=140.0):
        """El pitido del rastro: suena desde lo que buscas (el coche que sigues de servicio, o el sitio donde se esconde
        quien buscas por una recompensa), más deprisa y más agudo cuanto más cerca. Lo usa también recompensas.py."""
        d = math.hypot(x - self.pos()[0], y - self.pos()[1])
        a = getattr(self, "_t_rastro", 0.0) - dt
        self._t_rastro = a
        if a > 0 or d > alcance:
            return
        self._t_rastro = max(0.3, 1.5 * d / alcance)
        self.son("rastro_objetivo", xy=(x, y), ref=12, maxd=alcance + 40, vol=0.55, tono=1.0 + 0.35 * (1.0 - d / alcance), cat="interfaz")

    def _temerario_guia(self, a, v, d, dt, detras, antes):
        """Lo que se dice y se oye mientras sigues al conductor temerario: a cuántos metros va, si ya le llevas detrás
        con la sirena, que se está dando cuenta y, si te separas, que se te aleja. La O lo repite cuando quieras."""
        t = self.trabajo
        radio = AJ.entero("temerario_metros")
        segundos = AJ.entero("temerario_segundos")
        sirena = self.sirena_propia is not None
        situ = self.situar(v.x, v.y, v.nombre)
        if detras:
            t["texto"] = tr('Conductor temerario: {situar}. Le llevas detrás con la sirena: aguanta así, sin embestirle.').format(situar=situ)
        else:
            falta = [tr("acércate a menos de {radio} metros").format(radio=radio)] if d >= radio else []
            if not self.j.veh:
                falta.insert(0, tr("súbete al coche patrulla"))
            if not sirena:
                falta.append(tr("enciende la sirena con la P"))
            t["texto"] = tr('Conductor temerario: {situar}. Para que pare: {pasos}, y aguanta detrás de él unos {segundos} segundos. El GPS lo sigue.').format(
                situar=situ, pasos=", ".join(falta) or tr("mantente detrás"), segundos=segundos)
        if not self.policia_guia():
            return
        if self.j.veh:
            self.rastro_en(v.x, v.y, dt)
        if detras and antes <= 0 and self.t - a.get("t_dicho_detras", -99.0) > 6:
            a["t_dicho_detras"] = self.t
            self.decir(AJ.frase("frases_detras", segundos=segundos))
        elif detras and antes < segundos * 0.5 <= a["t_detras"]:
            self.decir(AJ.frase("frases_retrovisor"))
        if a.get("era_detras") and not detras and d >= radio and self.t - a.get("t_dicho_aleja", -99.0) > 5:
            a["t_dicho_aleja"] = self.t
            self.decir(AJ.frase("frases_se_aleja", metros=int(d), radio=radio))
        a["era_detras"] = detras
        a["t_guia"] = a.get("t_guia", 0.0) - dt
        if not detras and self.j.veh and a["t_guia"] <= 0:
            a["t_guia"] = AJ("guia_segundos")
            if d < radio * 4:                                    # lejos ya habla el GPS; cerca, lo que falta
                self.decir(tr('El temerario va a {metros} metros.').format(metros=int(d)) + ("" if sirena else tr(" Enciende la sirena con la P.")))

    def _parado_guia(self, a, v, x, y, dt):
        """El conductor ha parado: dónde está, y cuándo estás ya a su lado para pulsar Intro."""
        j = self.j
        t = self.trabajo
        d = v.dist(x, y)
        cerca = d < (14 if j.veh else 8) and (not j.veh or abs(j.veh.vel) < 3)
        t["texto"] = (tr("El conductor ha parado y estás a su lado: pulsa Intro.") if cerca
                      else tr('El conductor ha parado: {situar}. Para a su lado y pulsa Intro, en el coche o a pie.').format(situar=self.situar(v.x, v.y, v.nombre)))
        if j.veh and self.gps is None and d > 14:
            self.fijar_gps(v.x, v.y, v.nombre, auto=True, callar=True, radio=10)
        if not self.policia_guia():
            return
        if cerca:
            if not a.get("dicho_lado"):
                a["dicho_lado"] = True
                self.son("notificacion", cat="interfaz", vol=0.6)
                self.decir(AJ.frase("frases_a_su_lado"))
            return
        if j.veh:
            self.rastro_en(v.x, v.y, dt)
        a["t_guia"] = a.get("t_guia", 0.0) - dt
        if a["t_guia"] <= 0:
            a["t_guia"] = AJ("guia_segundos") * 1.5
            if a.get("t_parado_dicho"):
                self.decir(AJ.frase("frases_ya_parado", situar=self.situar(v.x, v.y, v.nombre)))
            a["t_parado_dicho"] = True

    def agente_como_temerario(self):
        """El primer conductor temerario: cómo se le para, paso a paso (1.8.3). Luego, la O lo repite cuando quieras."""
        if "agente_temerario" in self.j.recordado:
            return
        self.j.recordado.append("agente_temerario")
        self.decir(tr('Cómo parar a un conductor temerario: el GPS ya lo sigue, y con el piloto, la Y, el coche patrulla va tras él y guarda la distancia. '
                      'Enciende la sirena con la P y ponte detrás, a menos de {metros} metros, unos {segundos} segundos; un pitido sale de su coche, más rápido cuanto más cerca. '
                      'Casi siempre para: entonces arrímate y pulsa Intro para multarle. No le dispares ni le embistas, que solo conduce mal y te lo apuntarían. '
                      'Si va despacio o está parado, también puedes bajarte y darle el alto con la H. Si no para, es una persecución, y entonces sí. La O te dice cómo vas.').format(
            metros=AJ.entero("temerario_metros"), segundos=AJ.entero("temerario_segundos")))

    def agente_como_parar(self):
        """La primera persecución en coche de servicio: cómo se para a quien huye sin que el delito sea tuyo."""
        if "agente_persecucion" in self.j.recordado:
            return
        self.j.recordado.append("agente_persecucion")
        self.decir(tr('Cómo parar a quien huye en coche: síguele con el GPS, que ya lo lleva marcado, y embístele, o dispárale al vehículo con la Q para fijarlo. Mientras huye, y a menos de {entero} metros, no es delito. Cuando el vehículo está muy tocado, se para o el conductor sale corriendo. Lo que sí cuenta es darle a la gente o a otros coches: cada falta es un apercibimiento, y al tercero te quitan la placa.').format(entero=(AJ.entero('radio_fuerza_vehiculo'))))

    def _parar_vehiculo(self, a, frase):
        v = a["veh"]
        v.ia, v.vel, v.hostil = "aparcado", 0.0, False
        v.no_embestir = True                                     # ya ha parado: el piloto se queda detrás, no le embiste hasta reventarlo (1.8.3)
        a["t_guia"], a["dicho_lado"] = 0.0, False
        if v.canal:
            v.canal.parar()
            v.canal = None
        a["fase"] = "parado"
        if self.objetivo is v:
            self.objetivo = None
        self.son("frenazo", xy=(v.x, v.y), ref=12, maxd=120, vol=0.5)
        self.decir(frase)


def opciones_comisaria(p, l, Menu, Opcion, refrescar=None):
    """Lo que añade el oficio de policía al menú de una comisaría, con el modo encendido."""
    if not p.policia_activa():
        return []
    app = p.app
    j = p.j
    pol = j.policia
    if not pol.get("alta"):
        academia = p.sis.academia_policia.opciones_comisaria(Opcion, refrescar)      # la academia antes de la placa (academia_policia.py)
        if academia is not None:
            return academia

        def ingreso_txt():
            txt = tr('Ingresar en la policía: curso de {precio} euros y {entero} horas').format(precio=(p.precio('academia_policia', 400)), entero=(AJ.entero('curso_horas')))
            if int(pol.get("expulsado", 0)) >= p.dia:            # 1.8.4, foro: por qué te quitaron la placa y cuándo puedes volver, sin tener que probar
                txt += ". " + p.ingreso_motivo() + (" " + tr("Motivo: {motivo}.").format(motivo=pol["motivo"]) if pol.get("motivo") else "")
            return txt
        return [Opcion(ingreso_txt, lambda: (p.ingresar_policia(), refrescar and refrescar()),
                       ayuda=tr("Te haces agente. Hace falta que los vecinos te aprecien algo y que no te busque nadie. Después, en cualquier comisaría empiezas el turno: "
                             "te dan un coche patrulla y la emisora te pasa avisos. Cada aviso resuelto se paga, y con ellos asciendes. Si delinques, te quitan la placa."))]

    p.caducar_apercibimientos()

    def estado():
        return (tr('Eres {rango_policia_txt}: {get} avisos resueltos, {get2} detenciones, {get3} multas. Apercibimientos: {get4} de {entero}').format(rango_policia_txt=(p.rango_policia_txt()), get=(j.stats.get('serv_policia', 0)), get2=(pol.get('detenciones', 0)), get3=(pol.get('multas', 0)), get4=(pol.get('apercibimientos', 0)), entero=(AJ.entero('apercibimientos')))
                + (". " + p.suspension_motivo() if p.suspension_motivo() else ""))

    def dejar():
        mm = Menu(app, tr("¿Entregas la placa? Podrás volver a ingresar pagando el curso"),
                  [Opcion(tr("No"), lambda: app.cerrar(mm)), Opcion(tr("Sí, dejar la policía"), lambda: (app.cerrar(mm), p.dejar_policia(), refrescar and refrescar()),
                                                     ayuda=tr("Entregas la placa sin castigo y dejas de recibir avisos. Si estás de servicio, el turno se acaba."))])
        app.abrir(mm)
    ops = [Opcion(estado, ayuda=tr('Cada {entero} avisos resueltos asciendes y cobras un {entero2} por ciento más. Los apercibimientos llegan por faltas pequeñas estando de servicio o por usar más fuerza de la debida; al llegar al tope, según lo que elijas en Opciones, te suspenden unos días o pierdes la placa. Con lo de serie, caducan: se borra uno cada pocos avisos bien resueltos o cada semana sin faltas.').format(entero=(AJ.entero('ascenso_cada')), entero2=(AJ.entero('rango_extra'))))]
    if pol.get("curso_pendiente"):
        ops.append(Opcion(lambda: tr('Hacer el curso de reciclaje: {horas} horas').format(horas=AJ.entero("curso_reciclaje_horas")),
                          lambda: (p.hacer_curso_reciclaje(), refrescar and refrescar()),
                          ayuda=tr("Te lo pidieron al suspenderte. Se puede hacer ya, durante la suspensión, o después; hasta hacerlo no puedes volver al servicio. "
                                   "Al terminarlo, tu expediente queda sin apercibimientos y conservas tu rango.")))
    if p.de_servicio():
        ops.append(Opcion(tr("Terminar el turno"), lambda: ([app.cerrar(x) for x in list(app.pila) if x is not p], p.terminar_turno()),
                          ayuda=tr("Devuelves el coche patrulla y dejas el aviso que tuvieras a medias. Sigues siendo agente: el próximo turno lo empiezas en cualquier comisaría.")))
    else:
        ops.append(Opcion(lambda: tr("Empezar el turno") + (". " + p.turno_motivo() if p.turno_motivo() else ""), lambda: p.empezar_turno(l),      # si no se puede, por qué (1.8.4, foro)
                          ayuda=tr("Te dan un coche patrulla, que te espera en la puerta. La emisora te pasa avisos: acude antes de que se acabe el tiempo. A pie, la H da el alto; "
                                "a quien se resista, redúcele sin matarle, y cuando se rinda, Intro para detenerle. Al conductor temerario se le para poniéndose detrás con la sirena, que es la P, "
                                "unos segundos y sin embestirle; cuando para, Intro a su lado para multarle. La O dice en todo momento cómo vas.")))
    ops += p.sis.policia_servicio.opciones_comisaria(l, Menu, Opcion, refrescar)      # tu taquilla y entregar a los detenidos
    ops += p.sis.policia_equipo.opciones_comisaria()             # tus informes de bajas y la cámara corporal
    ops += p.sis.policia_pruebas.opciones_comisaria(Opcion, refrescar)      # entregar lo que soltaron los caídos (policia_pruebas.py)
    ops += p.sis.estilos.opciones_comisaria(Opcion)              # tu especialidad: patrulla, investigación, jefe o comunitario (estilos.py)
    ops.append(Opcion(tr("Dejar la policía"), dejar, ayuda=tr("Cuelgas la placa por tu cuenta, sin castigo. Antes te pide que lo confirmes. Para volver, hay que pagar otra vez el curso.")))
    return ops
