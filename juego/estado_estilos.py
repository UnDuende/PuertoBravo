"""Lo que estilos.py guarda del protagonista, en j.estilos: el estilo elegido en cada camino (tu banda, la vida honrada y
la policía), cuándo se eligió, y lo que lleva cada estilo por su cuenta (la paciencia de una banda con código, el hartazgo
de los comerciantes, la red del contrabando, el escondite, los méritos de agente, los barrios reforzados...).

Las claves llevan delante est_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las
lee como una partida nueva, sin estilos."""
from .subsistemas import Estado


class EstadoEstilos(Estado):
    CAMPOS = (("elegidos", "est_elegidos", {}),          # {camino: id del estilo}
              ("desde", "est_desde", {}),                # {camino: día en que se eligió}
              ("cambios", "est_cambios", 0),
              ("rival", "est_rival", -1),                # con código: el último trabajo grande contra otra banda
              ("roto", "est_roto", -1),                  # con código: hasta qué día dura el código roto
              ("rupturas", "est_rupturas", 0),
              ("roto_dia", "est_roto_dia", -1),          # el último día que se rompió (una vez al día como mucho)
              ("hartazgo", "est_hartazgo", {}),          # control territorial: {barrio: hartazgo de los comerciantes}
              ("red", "est_red", -1),                    # contrabando: hasta qué día está pagada la red
              ("escondite", "est_escondite", -1),        # golpe y fuga: hasta qué día está pagado el escondite
              ("amano", "est_amano", {}),                # empresario: {"c": concurso, "puntos"} si has pagado por amañarlo
              ("pendientes", "est_pendientes", []),      # lo que tienes que decidir: [{"tipo", ...}]
              ("sobornos", "est_sobornos", []),          # los sobornos aceptados que pueden salir a la luz: [{"tipo", "hasta", "texto"}]
              ("comunidad", "est_comunidad", 50.0),      # trabajo comunitario: la confianza de la comunidad, de 0 a 100
              ("ayuda", "est_ayuda", -1),                # el último día que echaste una mano
              ("fria", "est_fria", False),               # la comunidad te ha dado la espalda (para decirlo una vez)
              ("inhabilitado", "est_inhabilitado", -1),  # legal: hasta qué día no puedes trabajar en la sala
              ("meritos", "est_meritos", 0.0),           # policía: méritos de más (o de menos) para ascender
              ("revisado", "est_revisado", -1),          # investigación: el último día que revisaste informes y audios
              ("trabas", "est_trabas", -1),              # investigación: hasta qué día te ponen trabas desde dentro
              ("refuerzos", "est_refuerzos", []),        # jefe: los barrios reforzados
              ("delincuencia", "est_delincuencia", {}),  # jefe: {barrio: {"n": nombre, "d": delincuencia de 0 a 100}}
              ("presion", "est_presion", 0),             # jefe: días seguidos con los superiores encima
              ("barrio", "est_barrio", {}),              # policía comunitario: tu barrio {"mapa", "id", "nombre"}
              ("visita", "est_visita", -1),              # policía comunitario: el último día que pasaste por él
              ("fuente", "est_fuente", True),            # policía comunitario: el barrio te sigue contando cosas
              ("avisado", "est_avisado", False))         # ya se te ha dicho que tu banda puede elegir estilo
