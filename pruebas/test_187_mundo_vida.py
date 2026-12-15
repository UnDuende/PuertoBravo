"""Issues 144, 141 y 147 (1.8.6): viajes, granja, salidas, sociedad y catástrofes en cuatro fases."""
import random

from juego import config, mundo_vida as MV


def test_las_opciones():
    for k in ("viajes", "granja", "salidas", "sociedad", "catastrofes"):
        assert config.POR_DEFECTO[k] is True, k


def test_un_viaje(robot):
    p = robot.nueva_partida()
    mv = p.sis.mundo_vida
    p.j.dinero, p.j.estrellas = 5000, 0
    dia = p.dia
    MV.AJ.n["robo_casa_pct"] = 0
    try:
        assert "días" in mv.viajar("la Sierra Alta", 3, random.Random(1))
    finally:
        MV.AJ.n["robo_casa_pct"] = MV.AJ._n["robo_casa_pct"]
    assert p.dia >= dia + 2 and p.j.mundo_vida.viajes == 1


def test_la_granja_y_las_salidas(robot):
    p = robot.nueva_partida()
    mv = p.sis.mundo_vida
    p.j.dinero = 100000
    mv.comprar_granja()
    banco = p.j.banco
    mv.faena()
    assert p.j.banco > banco and "Hoy ya" in mv.faena()
    assert "tarde" in mv.salir("el zoo", "zoo")


def test_la_sociedad(robot):
    p = robot.nueva_partida()
    mv = p.sis.mundo_vida
    p.j.mundo_vida.manifestacion = "los alquileres"
    MV.AJ.n["carga_pct"] = 0
    try:
        assert "manifestación" in mv.unirte(random.Random(2))
    finally:
        MV.AJ.n["carga_pct"] = MV.AJ._n["carga_pct"]
    assert "Donas" in mv.donar_sangre() and "Hace poco" in mv.donar_sangre()
    p.j.mundo_vida.huelga = True
    assert mv.huelga_transporte()


def test_la_huelga_para_el_autobus_y_el_tren_y_cada_uno_lo_dice_bien(robot):
    from juego import menus_lugares
    p = robot.nueva_partida()
    p.j.mundo_vida.huelga = True
    bus = next(x for x in p.lugares.values() if x.tipo == "estacion")
    tren = next(x for x in p.lugares.values() if x.tipo == "tren")
    n = len(robot.app.voz.registro)
    menus_lugares.estacion(p, bus)
    dicho = " | ".join(robot.app.voz.registro[n:])
    assert "no sale ningún autobús" in dicho and "tren" not in dicho
    n = len(robot.app.voz.registro)
    menus_lugares.tren(p, tren)
    assert "no sale ningún tren" in " | ".join(robot.app.voz.registro[n:])


def test_una_catastrofe_en_cuatro_fases(robot):
    p = robot.nueva_partida()
    p.cfg["rescates_graves"] = "no"                  # el rescate de siempre; el que se juega de oído, en test_236_rescates_juicios.py
    mv = p.sis.mundo_vida
    MV.AJ.n["catastrofe_pct"] = 100
    try:
        mv._catastrofe_dia(random.Random(3))
    finally:
        MV.AJ.n["catastrofe_pct"] = MV.AJ._n["catastrofe_pct"]
    assert mv.fase() == "aviso"
    mv._catastrofe_dia(random.Random(4))
    assert mv.fase() == "golpe" and mv.factor_negocios() < 1
    mv._catastrofe_dia(random.Random(5))
    assert mv.fase() == "rescate" and "Ayudas" in mv.ayudar_rescate()
    mv._catastrofe_dia(random.Random(6))
    assert mv.fase() == "reconstruccion" and "pagan" in mv.trabajar_obra()
