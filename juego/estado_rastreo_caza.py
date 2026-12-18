"""j.rastreo_caza (rastreo_caza.py): la ventaja de rastreo y sus estadísticas."""
from .subsistemas import Estado


class EstadoRastreo(Estado):
    """Lo que se guarda: la pieza localizada hoy (si la hay) y el recuento de rastreos."""
    CAMPOS = (
        ("ventaja", "rc_ventaja", {}),    # {"presa": id, "dia": día, "perro": bool} o {}
        ("sangre", "rc_sangre", {}),      # {presa: día} de la última vez que la dejaste herida
        ("stats", "rc_stats", {"intentos": 0, "aciertos": 0, "con_perro": 0}),
    )