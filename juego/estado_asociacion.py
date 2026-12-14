"""Lo que asociacion_bandas.py guarda del protagonista, en j.asociacion: si tu banda está inscrita en la asociación de
bandas, hasta cuándo tiene pagada la cuota, los acuerdos en vigor, el fondo para la policía y los congresos.

Las claves llevan delante ab_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las
lee como una partida nueva, sin asociación."""
from .subsistemas import Estado


class EstadoAsociacion(Estado):
    CAMPOS = (("miembro", "ab_miembro", False),
              ("modalidad", "ab_modalidad", "mensual"),     # mensual | anual
              ("pagado", "ab_pagado", -1),                  # el último día que cubre la cuota pagada
              ("avisado", "ab_avisado", -1),                # el día de la cuota por la que ya se te reclamó
              ("cuota_pct", "ab_cuota_pct", 100),           # lo que pagas de la cuota, por ciento: sube si faltas a los congresos
              ("desde", "ab_desde", -1),                    # el día en que te inscribiste
              ("acuerdos", "ab_acuerdos", []),              # [{"tipo": tregua | no_agresion | reparto, "banda", "hasta"}]
              ("congreso", "ab_congreso", -1),              # el último congreso al que fuiste
              ("faltas", "ab_faltas", 0),                   # congresos seguidos sin ir
              ("fondo", "ab_fondo", -1),                    # hasta qué día cubre lo que has puesto en el fondo para la policía
              ("fondo_total", "ab_fondo_total", 0),         # lo que llevas puesto en el fondo
              ("vetado", "ab_vetado", -1))                  # hasta qué día no te dejan volver tras echarte
