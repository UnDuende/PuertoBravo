"""Issue 257: el juego se cerraba al confirmar el nombre de un hijo adoptado con el cuadro de texto de Windows.

Ese cuadro es bloqueante: acepta y cierra la entrada antes de que vuelva app.abrir. Las escenas (Ceremonia) que piden
un texto lo tienen que aguantar: el nombre del hijo, al nacer o al adoptarlo, y la cantidad de la colecta."""
import pygame
import pytest

from juego import cuadro_windows as CW
from juego import menus_familia
from juego.menus import EntradaTexto
from juego.menus_iglesia import Ceremonia


@pytest.fixture
def cuadro_bloqueante(monkeypatch):
    """El cuadro de Windows abierto siempre, que contesta lo que se le diga sin esperar a nadie (como al pulsar Aceptar)."""
    respuesta = {"texto": "Lucía"}
    monkeypatch.setattr(CW, "disponible", lambda: True)
    monkeypatch.setattr(CW, "ventana_del_juego", lambda: None)
    monkeypatch.setattr(CW, "pedir", lambda titulo, inicial="", maximo=120, secreto=False, ventana=None: respuesta["texto"])
    return respuesta


def _pasar_escena(robot, c, tope=600):
    for _ in range(tope):
        if c.acabado or c not in robot.app.pila:
            return
        robot.frames(1, dt=0.1)


def test_adoptar_con_el_cuadro_de_windows_pone_el_nombre(robot, cuadro_bloqueante):
    p = robot.nueva_partida()
    p.cfg["tener_hijos"] = True
    robot.app.cfg["cuadro_windows"] = "siempre"
    f = p.fam()
    f["adopcion"] = {"fase": "lista", "sexo": "m", "edad": "bebe", "pareja": p.j.pareja}
    n = len(p.fam_hijos())
    menus_familia.conocer(p)
    c = robot.app.pila[-1]
    assert isinstance(c, Ceremonia)
    _pasar_escena(robot, c)
    hijos = p.fam_hijos()
    assert len(hijos) == n + 1
    assert hijos[-1]["nombre"] == "Lucía"


def test_adoptar_con_el_cuadro_de_windows_cancelado_sigue_sin_cerrarse(robot, cuadro_bloqueante):
    """Cancelar en el cuadro de Windows vuelve al cuadro del juego; Escape ahí sigue la escena con el nombre de antes."""
    p = robot.nueva_partida()
    p.cfg["tener_hijos"] = True
    robot.app.cfg["cuadro_windows"] = "siempre"
    cuadro_bloqueante["texto"] = None
    p.fam()["adopcion"] = {"fase": "lista", "sexo": "h", "edad": "bebe", "pareja": p.j.pareja}
    antes = menus_familia.conocer(p)
    c = robot.app.pila[-1]
    for _ in range(300):
        if isinstance(robot.app.pila[-1], EntradaTexto):
            break
        robot.frames(1, dt=0.1)
    assert isinstance(robot.app.pila[-1], EntradaTexto)
    robot.tecla(pygame.K_ESCAPE)
    _pasar_escena(robot, c)
    assert p.fam_hijos()[-1]["nombre"] == antes


def _escena_con_colecta(robot):
    robot.nueva_partida()
    dado, nada = [], []
    c = Ceremonia(robot.p, "Prueba")
    c.paso(0.1, "la colecta", lambda: c.pedir_euros("¿Cuánto das?", dado.append, lambda: nada.append(1)))
    c.paso(5.0, "el final", lambda: None)
    robot.app.abrir(c)
    for _ in range(30):
        if isinstance(robot.app.pila[-1], EntradaTexto):
            break
        robot.frames(1, dt=0.1)
    return c, dado, nada


def test_la_colecta_escrita_da_lo_escrito_y_no_dice_tambien_que_no_das_nada(robot):
    c, dado, nada = _escena_con_colecta(robot)
    assert isinstance(robot.app.pila[-1], EntradaTexto)
    robot.tecla(pygame.K_7, unicode="7")
    robot.tecla(pygame.K_RETURN)
    assert dado == [7] and nada == []
    assert robot.app.pila[-1] is c and not c.esperando


def test_la_colecta_con_escape_no_da_nada(robot):
    c, dado, nada = _escena_con_colecta(robot)
    robot.tecla(pygame.K_ESCAPE)
    assert dado == [] and nada == [1]
    assert robot.app.pila[-1] is c and not c.esperando


def test_la_colecta_con_el_cuadro_de_windows(robot, cuadro_bloqueante):
    robot.app.cfg["cuadro_windows"] = "siempre"
    cuadro_bloqueante["texto"] = "12"
    c, dado, nada = _escena_con_colecta(robot)
    assert dado == [12] and nada == []
    assert robot.app.pila[-1] is c and not c.esperando
