"""El mundo cuenta lo que pasa, y el tiempo y el calendario (1.8.3): lo común de las seis mecánicas de este bloque.

- narrador.py: el narrador de los sucesos y la calma después del peligro.
- periodico.py: el registro de lo que pasa, el «Diario de Puerto Bravo» de cada mañana con sus efectos, la redacción
  (tapar, airear, comprar el periódico) y la tertulia nocturna de la radio.
- cronica.py: la crónica de Puerto Bravo, año a año, y el título de tu vida.
- clima.py: el tiempo variado (niebla, levante, calor, temporal y gota fría) y las estaciones del año en toda la ciudad.
- fiestas.py: las fiestas con fecha de cada localidad.
Las pantallas están en menus_mundo_cuenta.py; las opciones, en Opciones, El tiempo, las noticias y las fiestas.

Lo del mundo (el tiempo, el registro, el periódico de hoy, los efectos de las noticias y la crónica) se guarda con la
partida (Partida.mundo_cuenta), y sigue aunque cambies de protagonista; lo tuyo (los periódicos que compraste, si el
periódico es tuyo, tu llamada a la radio, el parte del seguro, tu puesto en la feria) va con el protagonista
(Jugador.mundo_cuenta). Todo el contenido está en data/datos/mundo_cuenta.json, que un mod puede cambiar con el editor.
"""
from . import narrador, clima, fiestas, periodico, cronica
from .narrador import Narrador
from .clima import Clima
from .fiestas import Fiestas
from .periodico import Periodico
from .cronica import Cronica


def configurar(datos):
    """Los catálogos de los datos: narradores, tiempos, estaciones, fiestas, titulares, blancos, llamadas, hitos y títulos."""
    for m in (narrador, clima, fiestas, periodico, cronica):
        m.configurar(datos)


class MundoCuenta(Narrador, Clima, Fiestas, Periodico, Cronica):
    """Mixin de Partida: el estado y los ganchos de cada fotograma y de medianoche."""

    def mc(self):
        """Lo del mundo, que se guarda con la partida."""
        d = getattr(self, "mundo_cuenta", None)
        if not isinstance(d, dict):
            d = self.mundo_cuenta = {}
        d.setdefault("tiempo", None)         # clima.py: {"id", "desde", "hasta"} el tiempo especial de ahora
        d.setdefault("prevision", {})        # clima.py: {día: tiempo que se espera}
        d.setdefault("estacion", None)       # clima.py: la estación anunciada
        d.setdefault("registro", [])         # periodico.py: lo que ha pasado hoy y ayer
        d.setdefault("efectos", [])          # periodico.py: las patrullas y la gente de más por las noticias
        d.setdefault("diario", None)         # periodico.py: el periódico de hoy
        d.setdefault("cronica", [])          # cronica.py
        d.setdefault("calma_hasta", 0)       # narrador.py: hasta qué minuto no salen sucesos
        return d

    def mcj(self):
        """Lo tuyo, que va con el protagonista."""
        d = getattr(self.j, "mundo_cuenta", None)
        if not isinstance(d, dict):
            d = self.j.mundo_cuenta = {}
        d.setdefault("comprados", [])        # periodico.py: los periódicos que has comprado
        return d

    def mc_factor(self, que):
        """Lo que multiplica el tiempo, la estación, las fiestas y las noticias: la gente, el tráfico o los precios."""
        return self.cl_factor(que) * self.fi_factor(que) * self.pe_factor(que)

    def mc_patrullas(self):
        """Patrullas de más ahora y aquí: el verano, las fiestas y las noticias de «la policía vigilará»."""
        n = self.sis.fases.patrullas()                           # una ola de robos, y lo demás que dura días (sucesos_fases.py)
        if not self.azar_activo() and not getattr(self, "mc_forzado", False):
            return max(0, n)
        return max(0, n + self.cl_patrullas() + self.fi_patrullas() + self.pe_patrullas())

    def actualizar_mundo_cuenta(self, dt):
        self.nar_paso(dt)
        if self.en_servidor:
            return
        self.cl_paso(dt)
        self.fi_paso(dt)

    def dia_mundo_cuenta(self):
        if self.en_servidor:
            return
        self.cr_dia()
        self.pe_dia()
        self.cl_dia()
