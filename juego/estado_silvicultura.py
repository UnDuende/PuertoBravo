"""j.silvicultura (silvicultura.py): lo que has recogido de tu bosque, lo que has elaborado y cómo tienes cuidado el monte."""
from .subsistemas import Estado


class EstadoSilvicultura(Estado):
    """Lo que se guarda de los aprovechamientos del bosque."""
    CAMPOS = (("cosecha", "sv_cosecha", {}),          # {producto: [primer día de la temporada, kilos recogidos en ella, último día que se recogió]}
              ("brutos", "sv_brutos", {}),            # {producto: kilos en el almacén}
              ("productos", "sv_productos", {}),      # {receta: unidades elaboradas}
              ("gestion", "sv_gestion", {}),          # {tratamiento, mejora o certificado: día en que se hizo}
              ("ultimo", "sv_ultimo", -1),            # el último día que ha pasado por el bosque (las plagas)
              ("stats", "sv_stats", {}))              # kilos recogidos, elaborados, plagas y euros
