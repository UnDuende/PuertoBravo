"""j.criptas (criptas.py y criptas_museo.py): tus bajadas a las criptas del cementerio, el permiso y lo del museo."""
from .subsistemas import Estado


class EstadoCriptas(Estado):
    CAMPOS = (("ultimo", "cr_ultimo", -1),               # el último día que bajaste
              ("stats", "cr_stats", {}),                 # bajadas, piezas, trampas, vendidas, donadas, restauradas y veces que te han pillado
              ("atajos", "cr_atajos", []),               # las salas cuyo atajo has descubierto
              ("compania", "cr_compania", ""),           # con quién bajas: "" (nadie), "perro" o "banda:<id>"
              ("pillado", "cr_pillado", -1),             # el último día en que te pillaron expoliando
              ("permiso_hasta", "cr_permiso_hasta", -1),  # el último día en que vale el permiso, o -1
              ("taller", "cr_taller", []),               # lo sacado con permiso, que espera en el taller del museo: objetos como los de la mochila
              ("vitrina", "cr_vitrina", {}),             # {objeto: ¿con permiso?}: lo entregado que cuenta para las colecciones
              ("colecciones", "cr_colecciones", []))     # las colecciones que has completado
