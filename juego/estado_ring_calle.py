"""j.ring_calle (ring_calle.py): los rings clandestinos que conoces, los que has denunciado y tus peleas."""
from .subsistemas import Estado


class EstadoRingCalle(Estado):
    CAMPOS = (("ultimo", "ri_ultimo", -1),           # la última noche que peleaste
              ("conocidos", "ri_conocidos", []),     # los lugares con ring a los que has bajado
              ("cerrados", "ri_cerrados", {}),       # {lugar: día en que vuelve a abrir}, por tu denuncia
              ("represalia", "ri_represalia", ""),   # el ring cuyos dueños vienen a por ti mañana
              ("stats", "ri_stats", {}))             # peleas, ganadas, redadas y denuncias
