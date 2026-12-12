"""Lo que marli.py guarda del protagonista, en j.marli: cómo va tu trato con Marli, la curandera de Fuentefría, sus
protecciones, lo que llevas para ella y lo que has oído decir de ella, y cómo acabó «El secreto de los niños desaparecidos».

Las claves llevan delante mrl_ y van sueltas dentro de «jugador», como las de los demás estados: una partida de antes de
Marli las lee como una partida nueva (aún no la conoces)."""
from .subsistemas import Estado


class EstadoMarli(Estado):
    CAMPOS = (("conocida", "mrl_conocida", False),       # ya has estado en su cabaña
              ("amistad", "mrl_amistad", 0),             # de 0 a 100
              ("romance", "mrl_romance", 0),             # de 0 a 100: el coqueteo, si os atraéis
              ("visitas", "mrl_visitas", 0),
              ("ultima_visita", "mrl_ultima", -1),       # el último día que fuiste a verla
              ("charla_dia", "mrl_charla", -1),          # el último día que charlasteis: la amistad sube una vez al día
              ("consulta_dia", "mrl_consulta", -1),      # una consulta al día
              ("coqueteo_dia", "mrl_coqueteo", -1),
              ("activas", "mrl_activas", {}),            # {protección: minuto absoluto (día * 1440 + reloj) en que se acaba}
              ("esperas", "mrl_esperas", {}),            # {protección: día desde el que te la vuelve a dar}
              ("hierbas", "mrl_hierbas", {}),            # {hierba: cuántas llevas}
              ("sabe", "mrl_sabe", []),                  # lo que te ha enseñado: recetas y saberes
              ("preparados", "mrl_preparados", {}),      # {receta: cuántos llevas hechos}
              ("oidos", "mrl_oidos", []),                # los rumores sobre ella que has oído
              ("aclarados", "mrl_aclarados", []),        # los que ella te ha aclarado
              ("rumor_dia", "mrl_rumor_dia", -1),        # el último día que se oyó uno por la calle
              ("llamada_dia", "mrl_llamada_dia", -1),    # el último día que te llamó o la llamaste
              ("bodas", "mrl_bodas", 0),                 # las bodas tuyas que ya ha visto
              ("historia", "mrl_historia", {}))          # la historia: salvados, pistas, pruebas, saltada, aviso, fin...
