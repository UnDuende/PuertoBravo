"""De agente, un coche patrulla para las operaciones contra las bandas (foro). Opción en Opciones, La calle, con las del
oficio de policía: «De agente, un coche patrulla para las operaciones» (sí, de serie).

Al empezar en la comisaría una redada o la detención de un cabecilla (policia_bandas.py), si vas a pie, la unidad te
deja un coche patrulla aparcado en la puerta, con su sirena, para ir y volver: no tienes que usar tu coche. Al acabar la
operación (salga bien o mal), la central te pide que lo dejes en cualquier comisaría: al bajarte de él junto a una, se
queda allí. Si no lo devuelves, a medianoche se lo lleva una grúa de la unidad. Para infiltrarte en una banda no te dan
ninguno: vas de paisano.

Las cifras y las frases, con las demás de la policía, en vida.json, sección policia_equipo. Solo jugando en solitario.
"""
import math

from .i18n import tr
from .policia_equipo import AJ
from .subsistemas import Subsistema, registrar

OPERACIONES = ("redada", "cabecilla")


@registrar
class PatrullaOperacion(Subsistema):
    nombre = "patrulla_operacion"

    def __init__(self, p):
        super().__init__(p)
        self.v = None                 # el coche patrulla prestado, mientras no se devuelva
        self.en_curso = False         # la operación para la que te lo han dado sigue en marcha

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activo(self):
        p = self.p
        return bool(p.cfg["policia_patrulla_operacion"]) and not getattr(p, "en_servidor", False) and p.policia_activa()

    def _comisaria(self, x, y, metros):
        """La comisaría de esta localidad más cercana a (x, y), a menos de `metros`; o None."""
        cerca = [(math.hypot(l.x - x, l.y - y), l) for l in self.p.mundo.lugares.values() if l.tipo == "comisaria"]
        cerca = [c for c in cerca if c[0] <= metros]
        return min(cerca, key=lambda c: c[0])[1] if cerca else None

    def al_empezar(self, que):
        """policia_bandas._pb_empezar: la operación empieza; si estás a pie en la comisaría, te dejan el coche patrulla."""
        p = self.p
        if que not in OPERACIONES or not self.activo() or p.j.veh is not None or "patrulla" not in p.modelos:
            return None
        if self.v is not None and not self.v.muerto and self.v in p.vehiculos:
            self.en_curso = True                                 # el de la operación de antes, que aún no has devuelto
            return self.v
        x, y = p.pos()
        l = self._comisaria(x, y, 25)
        if l is None:
            return None
        px, py, d = p.mundo.plaza_junto_a(l)
        p._despejar_plaza(px, py)
        v = p.crear_vehiculo("patrulla", px, py, d, "aparcado", tr("El coche patrulla de la unidad"), "servicio")
        v.sirena = p.son("loc_vehiculo", bucle=True, xy=(px, py), ref=5, maxd=70)
        v.propio = True                                          # te lo han dado: subirte no es robarlo
        v.de_trabajo = True                                      # Mayúsculas L lo encuentra
        self.v, self.en_curso = v, True
        p.decir(AJ.frase("frases_patrulla_operacion", situar=p.situar(px, py, tr("está"))))
        return v

    def _quitar(self, frase):
        p, v = self.p, self.v
        self.v, self.en_curso = None, False
        if v is None or v.muerto or v not in p.vehiculos:
            return
        if getattr(v, "sirena", None) is not None:
            v.sirena.parar()
            v.sirena = None
        if p.ultimo_veh is v:
            p.ultimo_veh = None
        p.quitar_vehiculo(v)
        p.decir(AJ.frase(frase))

    def _al_tiempo(self, minutos, dt=0.0):
        p, v = self.p, self.v
        if v is None:
            return
        if v.muerto or v not in p.vehiculos:
            self.v, self.en_curso = None, False
            return
        if self.en_curso:
            if not (p.mision and p.mision["def"].get("operacion_policial")):
                self.en_curso = False
                p.decir(AJ.frase("frases_patrulla_volver"))
            return
        if p.j.veh is not v and self._comisaria(v.x, v.y, AJ("operacion_devolver_metros")) is not None:
            self._quitar("frases_patrulla_devuelta")

    def _al_dia(self, dia=None):
        if self.v is not None and not self.en_curso and self.p.j.veh is not self.v:
            self._quitar("frases_patrulla_recogida")


def opciones(si_no):
    """La opción, en La calle, con las demás del oficio de policía (menus_opciones.py)."""
    return [si_no("policia_patrulla_operacion", tr("De agente, un coche patrulla para las operaciones"),
                  tr("Con sí, que es lo de serie, al empezar en la comisaría una redada o la detención de un cabecilla, si vas a pie, la unidad te deja un coche "
                     "patrulla aparcado en la puerta, con su sirena, para ir y volver sin usar tu coche. Al acabar la operación, déjalo en cualquier comisaría: "
                     "al bajarte junto a una, se queda allí; si no, a medianoche se lo lleva una grúa. Para infiltrarte vas de paisano, sin coche. Con no, vas "
                     "por tus medios, como antes. Solo jugando en solitario."),
                  depende="oficio_policia")]
