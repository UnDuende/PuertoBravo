"""j.silvicultura (silvicultura.py): los aprovechamientos del bosque (corcho, leña, setas, resina...) y lo que sale de ellos.

Las claves del guardado llevan el prefijo sv_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoSilvicultura(Estado):
    """Lo que se guarda de los aprovechamientos del bosque."""
    CAMPOS = (("recogidos", "sv_ultimo", {}),         # {producto: día en que se recogió por última vez}
              ("brutos", "sv_brutos", {}),             # {producto: kilos en el almacén}
              ("productos", "sv_productos", {}),       # {receta: unidades listas para vender}
              ("stats", "sv_stats", {}),               # lo recogido, elaborado y vendido
              ("gestion", "sv_gestion", {}),           # {cortafuegos, plaga, mejora, certificado: día en que se hizo}
              ("ultimo", "sv_ultimo_dia", -1))         # último día revisado (plagas)