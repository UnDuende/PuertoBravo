"""j.farmacia_clinica (farmacia_clinica.py): el botiquín de casa, lo que has tomado hoy y el sueño de un remedio.

Las claves del guardado llevan el prefijo fc_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoFarmaciaClinica(Estado):
    """Lo que se guarda del botiquín."""
    CAMPOS = (("botiquin", "fc_botiquin", {}),     # {enfermedad: [día en que caduca cada caja]}
              ("tomas", "fc_tomas", {}),           # {enfermedad: día en que tomaste su remedio}, solo las de hoy
              ("sueno", "fc_sueno", -1))           # el día en que un remedio te ha dado sueño
