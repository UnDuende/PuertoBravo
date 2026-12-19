"""j.litoral (litoral.py): lo recogido en el litoral (marisco, algas, agua de mar...), lo elaborado y las ventas.

Las claves del guardado llevan el prefijo lt_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoLitoral(Estado):
    """Lo que se guarda de los aprovechamientos del litoral."""
    CAMPOS = (("recogidos", "lt_ultimo", {}),         # {producto: día en que se recogió por última vez}
              ("brutos", "lt_brutos", {}),             # {producto: kilos en el almacén}
              ("productos", "lt_productos", {}),       # {receta: unidades listas para vender}
              ("stats", "lt_stats", {}))               # lo recogido, elaborado y vendido