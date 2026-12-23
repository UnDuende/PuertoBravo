"""«Últimos movimientos de tu dinero» (dinero_movimientos.py): todo lo que entra y sale, en mano y en el banco, queda
apuntado con su motivo y su hora en el punto por donde pasa (cuentas.py), y un gasto que nadie ha dicho se dice."""
import glob
import os
import re

import pygame
import pytest

from juego import cuentas, dinero_movimientos as DM, menus_capo, menus_juego, mundo, rutas
from juego.entidades import Jugador
from ayudas.menus import cambiar_opcion


@pytest.fixture
def p(robot):
    p = robot.nueva_partida()
    robot.frames(200)                                        # que acabe lo del arranque
    p.sis.dinero.vigilar()
    p.j.movimientos.lista.clear()
    p.sis.dinero._abiertos.clear()
    return p


def _dicho(p, desde):
    return " ".join(p.voz.registro[desde:])


def test_se_guarda_como_siempre_y_sin_oyentes_no_pasa_nada():
    j = Jugador()
    j.dinero += 20
    j.banco = 7
    d = j.a_dict()
    assert (d["dinero"], d["banco"]) == (70, 7) and vars(j)["dinero"] == 70
    otro = Jugador()
    otro.de_dict(d)
    assert (otro.dinero, otro.banco) == (70, 7)


def test_cambiar_de_partida_no_deja_a_nadie_escuchando():
    import gc

    class Oyente:
        def __init__(self, j):
            self.j = j

        def oye(self, *a):
            pass
    j = Jugador()
    o = Oyente(j)
    cuentas.escuchar(j, o.oye)
    n = len(cuentas._OYENTES)
    del j, o
    gc.collect()
    assert len(cuentas._OYENTES) == n - 1


def test_un_gasto_con_motivo_dicho_y_con_su_hora(p):
    p.dar_dinero(-30, "Cuota del club")
    m = p.j.movimientos.lista[-1]
    assert (m["mano"], m["banco"], m["dia"]) == (-30, 0, p.dia) and m["hora"] == p.hora_txt()
    t = p.sis.dinero.linea(m)
    assert t.startswith("Menos 30 euros: Cuota del club. Hoy") and p.hora_txt() in t


def test_sacar_del_banco_no_es_un_gasto(p):
    p.j.banco = 500
    p.j.movimientos.lista.clear()
    menus_capo._sacar(p, 200)
    m, = p.j.movimientos.lista
    assert (m["mano"], m["banco"], m["veces"]) == (200, -200, 1)
    assert p.sis.dinero.linea(m).startswith("200 euros: lo sacas del banco")
    assert p.sis.dinero.resumen(p.dia) == (0, 0)


def test_una_multa_repartida_entre_la_mano_y_el_banco_es_un_solo_movimiento(p):
    p.j.dinero, p.j.banco = 100, 1000
    p.j.movimientos.lista.clear()
    p.imp_multa(400)
    m, = p.j.movimientos.lista
    assert (m["mano"], m["banco"]) == (-100, -300) and p.sis.dinero.motivo(m) == "Una multa"
    assert "entre lo que llevas y el banco" in p.sis.dinero.linea(m)


def test_un_gasto_que_nadie_dice_se_dice_con_su_motivo(robot, p):
    """La multa de imp_multa no dice nada por sí sola: quien la llama debía decirla, y si no lo hacía no se sabía."""
    p.j.dinero = 1000
    n = len(p.voz.registro)
    p.imp_multa(400)
    robot.frames(400)
    assert "Menos 400 euros: Una multa." in _dicho(p, n)


@pytest.mark.parametrize("antes", [True, False])
def test_si_ya_se_ha_dicho_no_se_repite(robot, p, antes):
    p.j.dinero = 5000
    n = len(p.voz.registro)
    if antes:
        p.decir("Te multan con 1.400 euros.")
        p.imp_multa(1400)
    else:
        p.imp_multa(1400)
        p.decir("Te multan con 1400 euros.")
    robot.frames(400)
    assert "Menos 1400" not in _dicho(p, n)
    assert "Te multan" in p.j.movimientos.lista[-1]["f"]


def test_la_opcion_y_la_voz_con_poco_detalle_callan(robot, p):
    p.j.dinero = 5000
    for clave, valor in (("dinero_sin_decir", "no"), ("detalle_voz", "poco")):
        antes, p.cfg[clave] = p.cfg[clave], valor
        n = len(p.voz.registro)
        p.imp_multa(300)
        robot.frames(400)
        assert "Menos 300" not in _dicho(p, n), clave
        p.cfg[clave] = antes
    assert len([m for m in p.j.movimientos.lista if m["mano"] == -300]) == 2      # apuntarse, se apuntan siempre


def test_los_ingresos_solo_si_se_piden(robot, p):
    n = len(p.voz.registro)
    p.dar_dinero(90)
    robot.frames(400)
    assert "Más 90" not in _dicho(p, n)
    p.cfg["dinero_sin_decir"] = "todos"
    p.dar_dinero(91)
    robot.frames(400)
    assert "Más 91 euros" in _dicho(p, n)


def test_leer_una_partida_no_apunta_nada(p):
    d = p.j.a_dict()
    d["dinero"] = 99999
    p.j.de_dict(d)
    assert p.j.dinero == 99999 and not p.j.movimientos.lista


@pytest.mark.parametrize("modo", ["lista", "categorias"])
def test_esta_en_el_movil_en_las_dos_formas(robot, p, modo):
    p.cfg["movil_categorias"] = modo
    p.dar_dinero(-12, "Cuota del club")
    menus_juego.movil(p)
    m = robot.app.pila[-1]
    if modo == "categorias":
        m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith("Tú:"))
        robot.tecla(pygame.K_RETURN)
        m = robot.app.pila[-1]
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto == "Últimos movimientos de tu dinero")
    robot.tecla(pygame.K_RETURN)
    m = robot.app.pila[-1]
    t = [o.texto for o in m.opciones]
    assert t[0].startswith("Hoy han entrado 0 euros y han salido 12 euros") and any("Cuota del club" in x for x in t)
    m.i = 1
    robot.tecla(pygame.K_RIGHT)
    robot.tecla(pygame.K_RIGHT)
    assert m.opciones[1].texto == "Se ve: solo lo que entra" and not any("Cuota del club" in o.texto for o in m.opciones)


def test_se_guardan_los_ultimos(p):
    for n in range(DM.AJ.entero("guardados") + 20):
        p.dar_dinero(-1, f"Cosa {n}")
        p.decir(f"Pagas 1 euro, {n}")
    lista = p.j.movimientos.lista
    assert len(lista) == DM.AJ.entero("guardados") and lista[-1]["m"].startswith("Cosa ")


def test_la_opcion_esta_en_su_seccion(robot):
    robot.nueva_partida()
    c = cambiar_opcion(robot, "dinero_sin_decir")
    assert (c.antes, c.despues) == ("no_dichos", "todos") and c.seccion == "Vida, reputación y consecuencias"


def test_cada_parte_del_juego_que_mueve_dinero_tiene_su_concepto():
    """Si un módulo nuevo cobra o paga, se apunta en «conceptos_dinero» (avisos_movil.json): si no, saldría sin motivo."""
    DM.configurar(mundo.cargar_datos(con_mods=False))
    toca = re.compile(r"\.(dinero|banco) ?[+-]?= |\.pagar\(|\.dar_dinero\(")
    carpeta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "juego")
    sin = []
    for ruta in glob.glob(os.path.join(carpeta, "*.py")):
        nombre = os.path.basename(ruta)[:-3]
        with open(ruta, encoding="utf-8") as f:
            if toca.search(f.read()) and nombre not in ("entidades", "partida") and not DM.concepto(nombre, "") and nombre not in DM._CONCEPTOS["modulo"]:
                sin.append(nombre)
    assert not sin
    assert os.path.exists(os.path.join(rutas.DATOS, "avisos_movil.json"))
