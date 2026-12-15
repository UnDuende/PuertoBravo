"""Lo que policia_equipo.py guarda del protagonista, en j.policia_equipo: quién patrulla contigo (con patrulla fija, siempre
la misma persona), si llevas encendida la cámara corporal, los informes de las bajas, las investigaciones de asuntos
internos por lo que grabó la cámara, cómo acabaron las denuncias y tu paso por la academia de policía (academia_policia.py).

Las claves llevan delante peq_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las
lee como una partida nueva."""
from .subsistemas import Estado


class EstadoPoliciaEquipo(Estado):
    CAMPOS = (("companero", "peq_companero", {}),        # {"nombre", "sexo": companero | companera}
              ("camara", "peq_camara", False),           # la cámara corporal, encendida o apagada
              ("informes", "peq_informes", []),          # [{"dia", "hora", "nombre", "motivo", "grabado"}], los últimos treinta
              ("investigaciones", "peq_investigaciones", 0),
              ("denuncias", "peq_denuncias", {}),        # {"desestimadas", "archivadas", "prosperan"}
              ("academia", "peq_academia", {}))          # {"dias", "hechas", "ultimo", "pruebas": {...}, "repetir", "graduado"}
