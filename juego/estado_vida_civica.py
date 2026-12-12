"""Lo que guardan del protagonista los rescates graves (emergencias.py), los juicios orales (juicios_orales.py) y el
informante del periódico (informante.py): cada uno en su Estado, en j.<nombre> (juego/subsistemas.py).

Las claves llevan delante emg_, jor_ e inf_ y van sueltas dentro de «jugador», como las de los demás estados: una partida
de antes las lee como una partida nueva."""
from .subsistemas import Estado


class EstadoEmergencias(Estado):
    """j.emergencias: las guardias de emergencias, a quién has sacado y los barrios que te conocen por ello."""
    CAMPOS = (("dia", "emg_dia", -1),                 # el último día de guardia
              ("rescates", "emg_rescates", 0),        # emergencias en las que has entrado
              ("salvados", "emg_salvados", 0),
              ("perdidos", "emg_perdidos", 0),
              ("barrios", "emg_barrios", {}),         # {"mapa:barrio": {"nombre", "confianza", "saludo": día, "aviso": día}}
              ("recuerdos", "emg_recuerdos", []))     # a quién no pudiste sacar, los últimos: [texto]


class EstadoJuicios(Estado):
    """j.juicios: tu carrera en la sala, como defensa, fiscal o juez, y lo que te pesa de ella."""
    CAMPOS = (("dia", "jor_dia", -1),                 # el último día que trabajaste en una vista
              ("ganados", "jor_ganados", 0),
              ("perdidos", "jor_perdidos", 0),
              ("por_rol", "jor_por_rol", {}),         # {rol: {"ganados", "perdidos"}}
              ("vistos", "jor_vistos", []),           # los últimos casos que has llevado
              ("revisiones", "jor_revisiones", 0),    # presos inocentes que has sacado
              ("revisiones_perdidas", "jor_revisiones_perdidas", 0),
              ("peso", "jor_peso", 0),                # días que aún te pesa un juicio perdido
              ("pesa", "jor_pesa", ""),               # a quién no pudiste sacar o condenaste sin culpa
              ("agradece", "jor_agradece", []))       # los casos cuya gente te llamará para darte las gracias


class EstadoInformante(Estado):
    """j.informante: las pruebas que llevas, los expedientes de cada corrupto y lo que ya se ha publicado."""
    CAMPOS = (("conocido", "inf_conocido", False),    # ya conoces a tu contacto de la redacción
              ("pruebas", "inf_pruebas", []),         # las que llevas encima: [{"c": corrupto, "t": texto}]
              ("expedientes", "inf_expedientes", {}),  # {corrupto: {"rep", "usadas", "entregadas", "pub", "caido"}}
              ("pendientes", "inf_pendientes", []),   # lo que sale mañana: [{"c", "t"}]
              ("publicadas", "inf_publicadas", 0),
              ("buscar_dia", "inf_buscar_dia", -1),
              ("calle_dia", "inf_calle_dia", -1))     # el último día que te comentaron algo por la calle
