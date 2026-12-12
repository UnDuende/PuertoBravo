"""Lo que carretera.py y parque_rampas.py guardan del protagonista, en j.carretera: el encargo de carga en curso, las
cuentas del camionero y el récord del parque de rampas."""
from .subsistemas import Estado


class EstadoCarretera(Estado):
    CAMPOS = (("encargo", "cr_encargo", {}),         # {"carga", "nombre", "tipo", "ton", "destino", "mapa", "paga", "estado", "desde", "plazo", "empresa", "sobrepeso", "saltadas", "pesado"}
              ("entregas", "cr_entregas", 0),        # encargos entregados desde siempre
              ("ganado", "cr_ganado", 0),            # lo cobrado por ellos
              ("km", "cr_km", 0.0),                  # kilómetros conducidos por carretera
              ("record_rampas", "cr_record_rampas", 0))   # el récord de saltos limpios en una tanda del parque de rampas


class EstadoContrabando(Estado):
    """Lo que contrabando_pesado.py guarda, en j.contrabando: la mercancía escondida en el tráiler, lo que debes a cada banda,
    tus cuentas y las trastiendas ocultas de tus negocios."""
    CAMPOS = (("alijo", "cp_alijo", {}),              # {"id", "nombre", "banda", "valor", "paga", "sospecha"}: lo escondido en el tráiler
              ("deudas", "cp_deudas", {}),            # {banda: euros}: lo que reclama cada banda por un cargamento perdido
              ("entregas", "cp_entregas", 0),         # cargamentos escondidos entregados
              ("perdidos", "cp_perdidos", 0),         # cargamentos perdidos
              ("vuelos", "cp_vuelos", 0),             # cargamentos por avión que han llegado
              ("sobornos", "cp_sobornos", 0),         # lo pagado en los retenes
              ("trastiendas", "cp_trastiendas", {}),  # {lugar: cajas}: las trastiendas ocultas de tus negocios
              ("hoy", "cp_hoy", {}))                  # {"dia", "hechos"}: la mercancía de hoy que ya has movido
