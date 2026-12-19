"""j.estanque_cuidados: contaminación, huevas, abono y veda del estanque (estanque_cuidados.py)."""
from .subsistemas import Estado


class EstadoEstanqueCuidados(Estado):
    CAMPOS = (("contaminacion", "ec_contaminacion", 0.0),
              ("huevas", "ec_huevas", 0),
              ("fertilizante", "ec_fertilizante", 0),
              ("ultimo_dia", "ec_ultimo_dia", -1),
              ("ultima_limpieza", "ec_ultima_limpieza", -1),
              ("stats", "ed_stats", {}))

