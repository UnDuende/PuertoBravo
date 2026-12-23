"""Tu pareja, tu banda y tus barrios mientras estás en la cárcel (foro: al salir, la banda se había disuelto y la pareja le había
dejado sin decir por qué). Condenas cortas y largas, los tres grados de la opción y el resumen al salir."""
import random

import pytest

from ayudas import al_juego, partida
from juego import prision_fuera as PF
from juego.menus import Dialogo

PID = "lucia"


def _preso(robot, dias, afinidad=75, **cfg):
    """Ocho en la banda, dos barrios y pareja, y dentro. Con los sucesos y los altibajos de serie."""
    p = partida(robot, dinero=60000, tranquila=False, justicia_carcel=True, suenos_noche="no", **cfg)
    j = p.j
    for _ in range(8):
        j.banda += 1
        p.banda_alta(lealtad=60)
    j.territorios.extend([b["id"] for b in p.mundo.barrios][:2])
    j.pareja = PID
    p.relacion(PID).update(estado="pareja", afinidad=afinidad, ultimo=p.dia)
    p.jus_ingresar(dias)
    al_juego_dentro(robot, p)
    return p


def al_juego_dentro(robot, p):
    while robot.app.pila[-1] is not p:
        robot.app.pila.pop()


def _dias(robot, p, n):
    for _ in range(n):
        p.dia_nuevo(p.dia + 1)
        al_juego_dentro(robot, p)


@pytest.mark.parametrize("dias,semilla", [(3, 1), (7, 1), (20, 1), (20, 2), (45, 1)])
def test_al_salir_sigues_con_tu_banda_y_tu_pareja(robot, dias, semilla):
    random.seed(semilla)
    p = _preso(robot, dias)
    p.sis.prision_fuera.azar.seed(semilla)
    _dias(robot, p, dias)
    assert p.j.pareja == PID and p.relacion(PID)["afinidad"] >= 30
    assert p.j.banda >= 6, p.j.banda
    p.jus_liberar(silencio=True)
    p.j.estrellas = 0
    robot.frames(3)
    assert isinstance(robot.app.pila[-1], Dialogo) and "lo que ha pasado fuera" in robot.dicho()
    todo = " ".join(l[1] for l in robot.app.pila[-1].lineas)
    assert p.persona_social(PID)["nombre"] in todo and ("barrios" in todo or "perdido" in todo)
    al_juego(robot)
    _dias(robot, p, 2)                                           # y no se deshace a los dos días de salir
    assert p.j.banda >= 6 and p.j.pareja == PID


def test_sin_barrios_te_esperan_y_luego_hay_que_tomar_uno(robot):
    p = _preso(robot, 5)
    p.j.territorios.clear()
    _dias(robot, p, 2)
    assert p.j.banda == 8 and "te esperan hasta que salgas" in robot.dicho()
    p.jus_liberar(silencio=True)
    assert any("toma uno antes" in x for x in p.j.prision_fuera.resumen)
    _dias(robot, p, PF.AJ.entero("gracia_dias"))
    assert p.j.banda == 8
    _dias(robot, p, 1)
    assert p.j.banda == 0 and "tu banda se ha disuelto" in robot.dicho()


def test_congelada_no_baja_nada_y_dura_como_antes(robot):
    p = _preso(robot, 30, carcel_fuera="congelada")
    _dias(robot, p, 20)
    assert p.relacion(PID)["afinidad"] >= 75 and len(p.j.territorios) == 2 and p.j.banda == 8
    p.cfg["carcel_fuera"] = "dura"
    _dias(robot, p, 25)
    assert p.j.pareja == "" and "sin saber de ti" in " ".join(robot.app.voz.historial)      # y se dice por qué


@pytest.mark.parametrize("grado,quedan", [("congelada", 8), ("dura", 7)])
def test_congelada_nadie_cae_defendiendo_un_barrio(robot, grado, quedan):
    from juego.reconquista import AJ
    p = _preso(robot, 30, carcel_fuera=grado)
    p.rec()["asalto"] = {"barrio": p.j.territorios[0], "nombre": "el barrio", "bandas": ["Los de enfrente"], "fuerza": 5000}

    class SinSuerte(random.Random):
        def random(self):
            return 0.0
    assert AJ("baja_prob") > 0
    p.sis.prision_fuera.aguanta_barrio = lambda barrio, banda: True       # aquí solo se mira quién cae
    p._rec_calculo("gente", SinSuerte())
    assert p.j.banda == quedan


def test_congelada_el_infiltrado_espera_a_que_salgas(robot):
    p = _preso(robot, 40, carcel_fuera="congelada")
    st = p.sis.bajos_fondos.st()
    st.infiltrado = {"id": p.banda_fichas()[0]["id"], "desde": p.dia}
    _dias(robot, p, 25)
    assert p.j.banda == 8 and p.dia - st.infiltrado["desde"] == 0


def test_avisa_antes_de_dejarte_y_se_guarda(robot):
    p = partida(robot)
    p.j.pareja = PID
    p.relacion(PID).update(estado="pareja", afinidad=41, ultimo=p.dia - 5)
    p.dia_nuevo(p.dia + 1)
    assert p.j.pareja == PID and "Así no podemos seguir" in robot.dicho()
    p.jus_ingresar(4)
    d = p.a_dict()
    p.cargar_dict(d)
    assert p.j.prision_fuera.foto["pareja"] == PID


def test_los_que_no_caben_se_dicen(robot):
    p = partida(robot, dinero=60000)
    for _ in range(8):
        p.j.banda += 1
        p.banda_alta(lealtad=60)
    p.j.territorios.append(p.mundo.barrios[0]["id"])
    from juego import sistemas
    ultimo = p.banda_fichas()[-1]["n"]
    sistemas.paga(p)
    assert p.j.banda < 8 and ultimo in robot.dicho()
