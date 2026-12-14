"""Issue 206: el prestigio que pasa de 100 y se olvida (prestigio_vivo.py) y el chequeo que solo encuentra lo que hay
(enfermedades_cronicas.py), con partidas de verdad."""
import random

from juego import config, enfermedades_cronicas as EC, prestigio_vivo as PV, vida_mas as VM
from juego.entidades import Jugador
from pruebas.ayudas import partida
from pruebas.ayudas.menus import cambiar_opcion


def test_las_opciones_de_serie():
    assert config.POR_DEFECTO["prestigio_tope"] == "sin_tope"
    assert config.POR_DEFECTO["prestigio_olvido"] == "lento"
    assert config.POR_DEFECTO["cronicas_origen"] == "causas"


# ---------------------------------------------------------------------- el prestigio
def test_el_prestigio_pasa_de_100_y_cada_punto_cuesta_mas(robot):
    p = partida(robot)
    p.j.ciudadania = 100.0
    p.cambiar_ciudadania(10)
    primero = p.j.prestigio.sobre
    assert p.j.ciudadania == 100.0 and 5 < primero < 10           # por encima de 100, una buena obra cuenta menos
    p.cambiar_ciudadania(10)
    assert p.j.prestigio.sobre - primero < primero                # y la siguiente, menos todavía
    assert "Has pasado de 100" in robot.dicho()
    v = int(PV.valor(p))
    assert v > 100
    assert f"{v}, {v - 100} por encima de 100" in p.hon_ciudad_txt()              # la ficha
    assert any(f"{v}, {v - 100} por encima de 100" in t for t in p.sis.negocios.como_te_ven())   # el móvil, cómo te ven


def test_un_referente_por_encima_de_150(robot):
    p = partida(robot)
    p.j.ciudadania, p.j.prestigio.sobre = 100.0, 60.0
    assert "referente" in p.ciudadania_txt()


def test_con_la_opcion_de_siempre_se_queda_en_100(robot):
    p = partida(robot, prestigio_tope="cien")
    p.j.ciudadania = 100.0
    p.cambiar_ciudadania(10)
    assert p.j.ciudadania == 100.0 and p.j.prestigio.sobre == 0
    assert "Prestigio, 100 de 100" in p.hon_ciudad_txt()


def test_lo_que_te_quitan_sale_antes_de_lo_de_encima(robot):
    p = partida(robot)
    p.j.ciudadania, p.j.prestigio.sobre = 100.0, 30.0
    p.cambiar_ciudadania(-10)
    assert p.j.ciudadania == 100.0 and abs(p.j.prestigio.sobre - 20) < 1e-6
    p.j.ciudadania -= 5                                            # lo que baja j.ciudadania sin pasar por cambiar_ciudadania
    assert abs(PV.valor(p) - 115) < 1e-6 and p.j.ciudadania == 100.0
    p.cambiar_ciudadania(-40)
    assert abs(p.j.ciudadania - 75) < 1e-6 and p.j.prestigio.sobre == 0


def test_los_vecinos_olvidan_si_no_haces_nada_bueno(robot):
    p = partida(robot, impuestos_facturas=False)                  # sin facturas, que también quitan prestigio si no se pagan
    p.j.ciudadania = 80.0
    p.dia_nuevo(p.dia + 1)                                         # el primer día se empieza a contar
    for _ in range(PV.AJ.entero("gracia_dias")):
        p.dia_nuevo(p.dia + 1)
    assert p.j.ciudadania == 80.0                                  # los días de gracia, nada
    p.dia_nuevo(p.dia + 1)
    assert p.j.ciudadania < 80.0
    assert "se van olvidando" in robot.dicho()
    p.cambiar_ciudadania(1)                                        # una buena obra lo para
    antes = p.j.ciudadania
    p.dia_nuevo(p.dia + 1)
    assert p.j.ciudadania == antes


def test_el_olvido_no_baja_del_suelo_ni_con_la_opcion_apagada(robot):
    p = partida(robot, impuestos_facturas=False)
    p.j.ciudadania = PV.AJ("suelo") + 0.2
    p.j.prestigio.ultimo_bueno = p.dia
    for _ in range(20):
        p.dia_nuevo(p.dia + 1)
    assert abs(p.j.ciudadania - PV.AJ("suelo")) < 1e-6
    p.cfg["prestigio_olvido"] = "no"
    p.j.ciudadania = 90.0
    for _ in range(20):
        p.dia_nuevo(p.dia + 1)
    assert p.j.ciudadania == 90.0


def test_una_partida_de_antes_carga_sin_nada_por_encima():
    viejo = Jugador().a_dict()
    for k in ("pv_sobre", "pv_ultimo_bueno", "pv_olvido_avisado", "pv_sobre_avisado", "vm_cronica_id", "vm_cronica_dia", "vm_excesos", "vm_heridas"):
        viejo.pop(k)
    viejo["ciudadania"], viejo["vm_cronica"] = 100.0, "asma"
    j = Jugador()
    j.de_dict(viejo)
    assert j.ciudadania == 100.0 and j.prestigio.sobre == 0 and j.prestigio.ultimo_bueno == -1
    assert j.vida_mas.cronica == "asma" and j.vida_mas.cronica_id == ""      # la de un chequeo al azar de antes
    otra = Jugador()
    j.prestigio.sobre = 12.5
    otra.de_dict(j.a_dict())
    assert otra.prestigio.sobre == 12.5


def test_las_opciones_en_el_menu(robot):
    robot.nueva_partida()
    cambiar_opcion(robot, "prestigio_tope")
    cambiar_opcion(robot, "prestigio_olvido")
    cambiar_opcion(robot, "cronicas_origen", con={"cronicas": True})


# ---------------------------------------------------------------------- las crónicas
def _sano(p):
    p.j.dinero = 100000
    p.mv()["edad"] = 30
    p.vp()["peso"], p.vp()["forma"] = 50.0, 50.0
    p.mv()["estres"] = 0.0


def test_un_personaje_sano_no_enferma_de_nada_cronico(robot):
    p = partida(robot)
    _sano(p)
    assert max(EC.niveles(p).values()) == 0
    azar = random.Random(7)
    for _ in range(400):
        EC.al_dia(p, azar)
    assert not p.j.vida_mas.cronica
    assert p.sis.vida_mas.chequeo(random.Random(1)) in VM.AJ.lista("frases_chequeo_bien")
    assert "roble" in p.sis.salud.consulta()                       # el médico de cabecera dice lo mismo


def test_las_causas_y_el_chequeo_la_encuentra_antes(robot, monkeypatch):
    p = partida(robot, cuerpo_cambia=True)
    _sano(p)
    p.mv()["edad"], p.vp()["peso"] = 80, 95.0
    tension = EC.cronica("tension")
    assert EC.riesgo(p, tension) > EC.riesgo(p, EC.cronica("asma"))
    monkeypatch.setitem(EC.AJ.n, "riesgo_dia", 100.0)
    EC.al_dia(p, random.Random(1))
    st = p.j.vida_mas
    assert st.cronica and st.cronica_id in ("tension", "azucar") and not st.diagnosticada
    assert st.cronica_causa in ("edad", "peso")
    salud = p.j.salud = 80.0
    p.sis.vida_mas._al_dia(azar=random.Random(2))
    assert p.j.salud == salud                                       # los primeros días no se nota
    assert "chequeo" in p.sis.salud.consulta()                      # el de cabecera sospecha y te manda al chequeo
    assert not st.diagnosticada
    texto = p.sis.vida_mas.chequeo(random.Random(3))
    assert st.diagnosticada and st.cronica in texto                 # el chequeo la encuentra
    assert st.cronica in p.sis.salud.consulta()                     # y el de cabecera dice lo mismo


def test_sin_chequeo_da_sintomas_y_la_ve_el_de_cabecera(robot, monkeypatch):
    p = partida(robot, cuerpo_cambia=True)
    _sano(p)
    EC.empezar(p, EC.cronica("asma"), "aire")
    p.dia += EC.AJ.entero("latencia_dias")
    monkeypatch.setitem(EC.AJ.n, "riesgo_dia", 0.0)
    salud = p.j.salud = 80.0
    p.sis.vida_mas._al_dia(azar=random.Random(2))
    assert p.j.salud < salud and "médico" in robot.dicho()          # ya se nota, y se dice
    texto = p.sis.salud.consulta()
    assert "asma" in texto and p.j.vida_mas.diagnosticada


def test_la_cronica_de_un_chequeo_al_azar_de_antes_era_un_error(robot):
    p = partida(robot)
    _sano(p)
    st = p.j.vida_mas
    st.cronica, st.diagnosticada, st.medicada = "asma", True, p.dia + 7     # como la dejaba el chequeo de antes
    texto = p.sis.vida_mas.chequeo(random.Random(1))
    assert "error" in texto and not st.cronica and not st.diagnosticada
    st.cronica, st.diagnosticada = "asma", True
    assert "error" in p.sis.salud.consulta() and not st.cronica      # también el de cabecera
    st.cronica, st.diagnosticada, st.medicada = "asma", True, -1
    salud = p.j.salud = 80.0
    p.sis.vida_mas._al_dia(azar=random.Random(1))                   # y si no vas, a medianoche te llaman del hospital
    assert not st.cronica and p.j.salud == salud and "Te llaman del hospital" in robot.dicho()


def test_el_medico_y_el_chequeo_avisan_de_lo_mismo(robot):
    p = partida(robot)
    _sano(p)
    p.j.vida_mas.excesos = EC.AJ("excesos_tope")                   # muchas noches pasándote con el alcohol
    consejo = EC.AJ.lista("consejo_alcohol")[0]
    assert consejo in p.sis.vida_mas.chequeo(random.Random(1))
    assert consejo in p.sis.salud.consulta()
    assert not p.j.vida_mas.cronica


def test_las_copas_y_las_heridas_cuentan(robot):
    p = partida(robot)
    for _ in range(4):
        p.sis.salud.al_beber()
    assert p.j.vida_mas.excesos == 1
    p.sis.salud.al_caer(random.Random(1))
    assert p.j.vida_mas.heridas == 1
    p.sis.vida_mas._al_dia(azar=random.Random(1))
    assert p.j.vida_mas.excesos < 1                                # se va olvidando
