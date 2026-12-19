"""Lo que guarda la acuicultura del jugador (PR 239): el lote del estanque y su historial."""


from .subsistemas import Estado


class EstadoAcuicultura(Estado):
    CAMPOS = (
        ("especie", "ac_especie", ""),
        ("cantidad", "ac_cantidad", 0),
        ("dia_inicio", "ac_inicio", -1),
        ("salud", "ac_salud", 100.0),
        ("alimentado", "ac_alimento", -1),
        ("enfermo", "ac_enfermo", ""),
        ("tratado", "ac_tratado", -1),
        ("avisado", "ac_avisado", False),
        ("stats", "ac_stats", {"lotes": 0, "cosechas": 0, "kg": 0, "euros": 0, "muertos": 0, "tratamientos": 0}),
    )