"""j.acuicultura (acuicultura.py): el lote de tu estanque de engorde y lo que llevas criado."""
from .subsistemas import Estado


class EstadoAcuicultura(Estado):
    CAMPOS = (
        ("especie", "ac_especie", ""),              # la especie del lote que hay ahora; vacío, sin lote
        ("cantidad", "ac_cantidad", 0),             # los peces que quedan vivos
        ("dia_inicio", "ac_inicio", -1),            # el día en que se sembró
        ("salud", "ac_salud", 100.0),               # de 0 a 100: baja sin pienso, con temporales y enfermos
        ("alimentado", "ac_alimento", -1),          # el último día que comieron
        ("enfermo", "ac_enfermo", ""),              # la enfermedad que tienen, o vacío
        ("tratado", "ac_tratado", -1),              # el último día que vino el veterinario
        ("avisado", "ac_avisado", False),           # si ya se ha dicho que están para cosechar
        ("cuidador", "ac_cuidador", False),         # si pagas a quien eche el pienso cada día
        ("stats", "ac_stats", {"lotes": 0, "cosechas": 0, "kg": 0, "euros": 0, "muertos": 0, "tratamientos": 0}),
    )
