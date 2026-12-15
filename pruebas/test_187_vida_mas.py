"""Issues 144, 141 y 147 (1.8.6): más vida: sueño, crédito, seguros, directo, crónicas, tu casa y aficiones."""
import random

from juego import config, vida_mas as VM


def test_las_opciones():
    for k in ("sueno_calidad", "credito", "seguros", "directo", "cronicas", "tu_casa", "aficiones"):
        assert config.POR_DEFECTO[k] is True, k


def test_dormir_en_el_coche_es_peor(robot):
    p = robot.nueva_partida()
    vm = p.sis.vida_mas
    p.j.veh = object.__new__(type("V", (), {}))
    try:
        vm.al_dormir(480)
    finally:
        p.j.veh = None
    assert p.j.vida_mas.sueno < 0.8


def test_el_credito_y_la_mora(robot):
    p = robot.nueva_partida()
    vm = p.sis.vida_mas
    p.j.banco = 0
    vm.pedir_credito(5000)
    st = p.j.vida_mas
    assert p.j.banco == 5000 and st.deuda > 5000
    p.j.banco = 0
    for _ in range(VM.AJ.entero("mora_cuotas")):
        vm._cobrar_semana()
    assert st.moroso and "morosos" in vm.pedir_credito(1000)


def test_los_seguros(robot):
    p = robot.nueva_partida()
    vm = p.sis.vida_mas
    p.j.vida_mas.seguros = ["coche", "vida"]
    banco = p.j.banco
    vm.al_robo_coche()
    assert p.j.banco > banco and vm.cubre_hospital()


def test_el_directo(robot):
    p = robot.nueva_partida()
    vm = p.sis.vida_mas
    vm.alternar_directo()
    vm._al_evento("mision_acaba")
    assert p.j.vida_mas.seguidores > 0
    assert "seguidores" in vm.alternar_directo()


def test_cronica_y_aficiones(robot):
    p = robot.nueva_partida()
    vm = p.sis.vida_mas
    p.j.dinero = 1000
    p.cfg["cronicas_origen"] = "azar"                     # como antes: el chequeo encuentra algo al azar (las causas, en test_prestigio_y_cronicas.py)
    VM.AJ.n["cronica_pct"] = 100
    try:
        vm.chequeo(random.Random(1))
    finally:
        VM.AJ.n["cronica_pct"] = VM.AJ._n["cronica_pct"]
    st = p.j.vida_mas
    assert st.cronica and st.diagnosticada
    salud = p.j.salud = 80
    st.medicada = -1
    vm._al_dia(azar=random.Random(2))
    assert p.j.salud < salud
    vm.medicacion()
    assert st.medicada >= p.dia + 6
    p.cfg["aficiones_material"] = False                           # aquí se prueba vender la obra, no comprar las pinturas (issue 224)
    for _ in range(5):
        vm.practicar("pintura")
    dinero = p.j.dinero
    vm.vender_obra("pintura")
    assert p.j.dinero > dinero
