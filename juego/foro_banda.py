"""Las sugerencias del foro de la 1.8.3 sobre la banda, el territorio, la policía y el reloj: el mixin que las junta en
Partida, su estado guardado y sus ganchos de cada medianoche y de cada fotograma.

- El precio de la protección en tus barrios (proteccion_barrios.py).
- Prestar vehículos a tu banda para llevar mercancía a otra localidad (prestamo_vehiculos.py).
- Las tareas de la banda a varios a la vez (tareas_grupo.py, solo menús).
- El antiguo dueño de los locales tomados (antiguo_dueno.py, solo menús).
- La reserva de la policía y los avisos que suben (reserva_policia.py).
- La duración del día (duracion_dia.py).
- Lo que hacen los vecinos según lo que cobras (proteccion_vecinos.py) y los encargos para tu banda (banda_encargos.py).
- 1.8.4, foro: que te roben el vehículo aparcado en la calle, su seguridad y recuperarlo (robo_vehiculos.py), y de agente,
  las bandas desde el otro lado: operaciones, sobornos, el compañero corrupto y las represalias (policia_bandas.py).

Cada una con su opción y sus subopciones. Los datos de todas, en data/datos/foro_banda.json; en el editor, «La banda, el
territorio, la policía y el reloj». El estado se guarda en Jugador.foro_banda.
"""
from . import banda_encargos, contenido, proteccion_vecinos      # noqa: F401  (proteccion_vecinos apunta sus ajustes al cargarse)
from .duracion_dia import DuracionDia
from .policia_bandas import PoliciaBandas
from .prestamo_vehiculos import PrestamoVehiculos
from .proteccion_barrios import ProteccionBarrios
from .reserva_policia import ReservaPolicia
from .robo_vehiculos import RoboVehiculos

# Las secciones de foro_banda.json (mundo.py las carga y los mods las mezclan)
SECCIONES = ("proteccion_barrios", "niveles_proteccion", "prestamo_vehiculos", "clases_prestamo", "localidades_prestamo", "tareas_grupo",
             "antiguo_dueno", "caracteres_dueno", "reserva_policia", "encargos_especiales", "avisos_progreso", "duracion_dia",
             "robo_vehiculos", "barrios_robo", "aparcamientos_vigilados", "policia_bandas", "proteccion_vecinos", "banda_encargos", "encargos_banda")


def configurar(datos):
    from . import antiguo_dueno, prestamo_vehiculos, proteccion_barrios, reserva_policia
    proteccion_barrios.configurar(datos)
    prestamo_vehiculos.configurar(datos)
    antiguo_dueno.configurar(datos)
    reserva_policia.configurar(datos)
    from . import robo_vehiculos
    robo_vehiculos.configurar(datos)                          # el riesgo de cada barrio y los aparcamientos vigilados (1.8.4)
    banda_encargos.configurar(datos)                          # los encargos que se mandan a los tuyos


class ForoBanda(ProteccionBarrios, PrestamoVehiculos, ReservaPolicia, DuracionDia, RoboVehiculos, PoliciaBandas):
    """Mixin de Partida."""

    def foro_banda_estado(self):
        d = getattr(self.j, "foro_banda", None)
        if not isinstance(d, dict):
            d = self.j.foro_banda = {}
        return d

    def dia_foro_banda(self):
        """A medianoche, antes de que te paguen tus barrios: lo que pasa con el precio de la protección, los que vuelven
        de un viaje con tu vehículo y las llamadas de la reserva."""
        if not contenido.permite(self, "foro_banda"):
            return
        self.dia_proteccion()
        self.dia_prestamos()
        self.dia_reserva()
        self.dia_robos()                                         # los robos de tus vehículos: la denuncia, el plazo y los aparcamientos vigilados (1.8.4)
        self.dia_policia_bandas()                                # de agente: sobornos, el compañero corrupto y las represalias (1.8.4)

    def actualizar_foro_banda(self, dt):
        if not contenido.permite(self, "foro_banda"):
            return
        self.actualizar_reserva(dt)
        self.actualizar_robos(dt)                                # te pueden robar el vehículo aparcado en la calle (1.8.4)
        self.actualizar_policia_bandas(dt)                       # la emboscada de una banda a la que has golpeado de agente (1.8.4)


def opciones_movil(p, Opcion_, refrescar=None):
    """Arriba del móvil (1.8.4): los robos de tus vehículos sin denunciar y el soborno que te ofrece una banda, de agente."""
    from . import policia_bandas, robo_vehiculos
    return robo_vehiculos.opciones_movil(p, Opcion_, refrescar) + policia_bandas.opciones_movil(p, Opcion_, refrescar)


def opciones_comisaria(p, Opcion_):
    """En la comisaría (1.8.4): denunciar o buscar tus vehículos robados y, de agente, la unidad contra las bandas."""
    from . import policia_bandas, robo_vehiculos
    return robo_vehiculos.opciones_lista(p) + policia_bandas.opciones_comisaria(p, Opcion_)
