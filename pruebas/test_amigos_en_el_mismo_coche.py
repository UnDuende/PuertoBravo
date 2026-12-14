"""Jugando con un amigo y yendo juntos en un coche, cada uno sabe que el otro va en el vehículo: quien conduce ve a su
pasajero «de pasajero en tu vehículo», no a pie, y quien va de pasajero ve a quien conduce «al volante, llevándote»; al
bajarse, vuelve a ir a pie (aviso del foro)."""
import time

import pytest

from conftest import Robot


@pytest.fixture
def dos(app):
    from juego.app import App
    otro = App(pruebas=True)
    yield Robot(app), Robot(otro)
    for a in (app, otro):
        if a.partida is not None:
            a.partida.desconectar_online()
    otro.radio.cancelar()
    otro.ambiente.cancelar()
    otro.mez.cerrar()


def _hasta(cond, a, b, segundos=6.0):
    fin = time.time() + segundos
    while time.time() < fin:
        for _ in range(2):
            a.frames(1)
            b.frames(1)
        if cond():
            return True
        time.sleep(0.01)
    return False


def test_en_el_mismo_coche_ninguno_va_a_pie(dos):
    ra, rb = dos
    a = ra.nueva_partida("Dani")
    b = rb.nueva_partida("Álex")
    ok, texto = a.abrir_a_amigos(0, "")
    assert ok, texto
    ok, texto = b.unirse_a_amigo(f"puertobravo://127.0.0.1:{a.servidor.puerto}", "")
    assert ok, texto
    assert _hasta(lambda: len(a.remotos) == 1 and len(b.remotos) == 1, ra, rb)
    de_b = next(iter(a.remotos.values()))
    de_a = next(iter(b.remotos.values()))
    x, y, d = a.mundo.plaza_junto_a(a.lugares["parada_taxi"])
    v = a.crear_vehiculo("taxi", x, y, d, None)
    a.j.x, a.j.y = a.mundo.punto_libre(x + 2, y + 2)
    a._subir(v, False, callar=True)
    b.j.x, b.j.y = b.mundo.punto_libre(x + 2, y + 2)
    assert _hasta(lambda: de_a.veh == "taxi" and de_a.dist(b.j.x, b.j.y) < 8 and de_b.visto, ra, rb)
    assert "a pie" in a.donde_esta(de_b)                    # antes de subir, sí va a pie
    assert b.subir_con_amigo()
    assert _hasta(lambda: "sube a tu vehículo" in ra.dicho(), ra, rb)
    assert "de pasajero en tu vehículo" in a.donde_esta(de_b) and "a pie" not in a.donde_esta(de_b)
    assert "llevándote" in b.donde_esta(de_a)
    a.cfg["radar_filtro"] = "todo"
    assert any(e[3] is de_b and "de pasajero en tu vehículo" in e[0] for e in a._radar_construir())      # el radar lo dice igual
    b.bajar_de_amigo()
    assert _hasta(lambda: "se baja de tu vehículo" in ra.dicho(), ra, rb)
    assert "a pie" in a.donde_esta(de_b)
