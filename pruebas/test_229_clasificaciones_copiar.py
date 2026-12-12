"""Copiar las clasificaciones al portapapeles para compartirlas en un foro, un chat o una red social (1.8.7).

En cada tabla, «Copiar esta tabla al portapapeles» y, si sales en ella, «Copiar tu puesto al portapapeles»; en la lista de
tablas, «Copiar el resumen al portapapeles», con los tres primeros de cada una. Se juega como una persona: Intro en la
opción, y lo que se copia es texto plano, una fila por línea, con de dónde es y la versión del juego.
"""
import pygame

from juego import VERSION, menus_juego, portapapeles
from juego import menus_clasificaciones as MC


def _copiado(monkeypatch, sale=True):
    lo = []

    def copiar(texto):
        lo.append(texto)
        return sale
    monkeypatch.setattr(portapapeles, "copiar", copiar)
    return lo


def _a_la_local(robot):
    app = robot.app
    p = robot.nueva_partida()
    p.j.nombre = "Lola"
    p.completadas = [m["id"] for m in p.datos["misiones"][:2]]
    assert menus_juego.escribir_ranura(p, "1")
    while len(app.pila) > 1:
        app.cerrar(app.pila[-1])
    app.partida = None
    MC.abrir_local(app)
    return app


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


def test_el_resumen_la_tabla_y_tu_puesto_se_copian_en_texto(robot, monkeypatch):
    lo = _copiado(monkeypatch)
    app = _a_la_local(robot)
    _elegir(robot, "Copiar el resumen al portapapeles")
    resumen = lo[-1]
    assert resumen.startswith("Clasificaciones (clasificación local, sin verificar)") and "Historia" in resumen
    assert resumen.endswith("Puerto Bravo " + VERSION) and "copiado al portapapeles" in robot.dicho()
    _elegir(robot, "Historia: ")
    _elegir(robot, "Copiar esta tabla al portapapeles")
    tabla = lo[-1].split("\n")
    assert tabla[0] == "Historia (clasificación local, sin verificar)" and tabla[1].startswith("1. ") and "2 misiones" in tabla[1]
    assert tabla[-1] == "Puerto Bravo " + VERSION
    _elegir(robot, "Copiar tu puesto al portapapeles")
    puesto = lo[-1]
    assert puesto.startswith("1. ") and "en Historia (clasificación local, sin verificar)" in puesto and puesto.endswith(VERSION)
    assert app.pila[-1].titulo == "Historia"                     # copiar no cierra la tabla


def test_si_windows_no_deja_copiar_se_dice(robot, monkeypatch):
    _copiado(monkeypatch, sale=False)
    _a_la_local(robot)
    _elegir(robot, "Copiar el resumen al portapapeles")
    assert "No se ha podido copiar al portapapeles" in robot.dicho()
