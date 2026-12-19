"""j.campo_vida (campo_vida.py): tu casa rural, tu prestigio en la cooperativa y lo que has hecho por el pueblo."""
from .subsistemas import Estado


class EstadoCampoVida(Estado):
    """Lo que se guarda de la vida rural. Las claves llevan el prefijo cv_."""
    CAMPOS = (("casa", "cv_casa", ""),               # el lugar de la casa tuya abierta como casa rural
              ("coop", "cv_coop", 0),                # el prestigio en la cooperativa, de 0 a 100
              ("coop_dia", "cv_coop_dia", 0),        # el último día que se movió (para que se olvide poco a poco)
              ("donado", "cv_donado", 0),            # la catástrofe (su día) en la que ya ayudaste
              ("ultima", "cv_ultima", {}),           # {actividad: día} de la última vez
              ("stats", "cv_stats", {}))             # noches de huéspedes, concursos, rescates...
