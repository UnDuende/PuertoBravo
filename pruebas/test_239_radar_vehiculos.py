"""Feedback de jugadores: con dos vehículos en el mismo sitio, la F respeta el que has elegido en el radar (Tabulador)."""
import pytest

from juego import mundo as M


@pytest.fixture
def datos_de_serie():
    yield
    M.cargar_datos()


def _partida(robot):
    p = robot.nueva_partida()
    for k, v in dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada").items():
        p.cfg[k] = v
    p.cfg["radar_filtro"] = "vehiculos"
    p.t_evento = 1e9
    p.personas[:] = []
    for v in list(p.vehiculos):
        p.quitar_vehiculo(v)
    return p


def _elegir_vehiculo_en_radar(p, alcanzado):
    p.radar_lista = p._radar_construir()
    p.radar_idx = next(k for k, fila in enumerate(p.radar_lista) if fila[3] is alcanzado)
    assert p.radar_lista[p.radar_idx][3] is alcanzado


def test_dos_vehiculos_en_el_mismo_sitio_la_f_suben_al_elegido_en_el_radar(robot):
    p = _partida(robot)
    px, py, d = p.mundo.plaza_en(*p.pos())
    primero = p.crear_vehiculo("utilitario", px, py, d, None)
    segundo = p.crear_vehiculo("sedan", px, py, d, None)
    p.j.x, p.j.y = p.mundo.punto_libre(px + 1.0, py)
    assert primero.dist(p.j.x, p.j.y) <= 5.5 and segundo.dist(p.j.x, p.j.y) <= 5.5

    _elegir_vehiculo_en_radar(p, segundo)
    p._entrar_salir()
    assert p.j.veh is segundo

    p.salir_vehiculo(forzado=True)
    assert p.j.veh is None
    _elegir_vehiculo_en_radar(p, primero)
    p._entrar_salir()
    assert p.j.veh is primero


def test_una_eleccion_del_radar_no_gana_al_vehiculo_de_la_mision(robot):
    p = _partida(robot)
    px, py, d = p.mundo.plaza_en(*p.pos())
    otro = p.crear_vehiculo("utilitario", px, py, d, None)
    de_mision = p.crear_vehiculo("sedan", px, py, d, None)
    de_mision.tag = "mision"
    p.j.x, p.j.y = p.mundo.punto_libre(px + 1.0, py)
    _elegir_vehiculo_en_radar(p, otro)                          # elegido antes con el Tabulador
    p._entrar_salir()
    assert p.j.veh is de_mision
