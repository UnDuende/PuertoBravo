"""Cada opción de Opciones dice su nombre al moverse sobre ella, en todas las secciones y en todos los idiomas (foro 1305).

Con «Detalle de la voz: poco», la voz quita las frases que parecen instrucciones («Pulsa...», «Puedes...», «Para...»), y
«Puedes atacar a la gente de la calle: sí» y «Puedes golpear y destrozar vehículos: sí» se quedaban en «24 de 30»: solo
F1 decía qué eran. El nombre de la opción se dice ahora siempre entero (voz.resumir con `entero`).

La ronda entra en cada sección de Opciones, se pone en cada opción y mira lo que dice la voz, con cada grado de detalle,
cada forma de decir si es nueva o cambiada, con la vida realista y sin ella, diciendo «3 de 9» y sin decirlo, y con todas las opciones a la vista. En
español va en este proceso; en cada otro idioma, en un proceso aparte (el idioma se fija al arrancar).
"""
import os
import re
import subprocess
import sys

import pygame
import pytest

from juego import config, i18n, menus_juego, voz as VOZ
from juego.menus import Menu

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_LETRA = re.compile(r"[^\W\d_]")


def test_resumir_deja_entero_el_nombre_de_la_opcion():
    nombre = "Puedes atacar a la gente de la calle: sí"
    assert VOZ.resumir(nombre + ". 24 de 30") == "24 de 30"                 # sin decirle cuál es el nombre, se pierde
    assert VOZ.resumir(nombre + ". 24 de 30", entero=nombre) == nombre + ". 24 de 30"
    ayuda = "Puedes pegar a cualquiera. Pulsa F1 para más."
    assert VOZ.resumir(ayuda, entero=ayuda) == ayuda                      # lo que se pide con F1, entero
    assert VOZ.resumir("Combate. Cambia cada opción con las flechas. Para salir, Escape. " + nombre + ". 3 de 9", entero=nombre) \
        == "Combate. Cambia cada opción con las flechas. " + nombre + ". 3 de 9"


def _nombre(o):
    """El nombre que dice la opción: lo que va antes de su valor («Vida realista» de «Vida realista: sí»), o todo."""
    t = o.texto
    return t.split(": ")[0] if ": " in t else t


def _ronda(robot):
    """Devuelve [(sección, opción, lo dicho, ajustes)] de las opciones que no dicen su nombre."""
    app = robot.app
    robot.nueva_partida()
    cfg = app.cfg
    malas = []
    vistas = 0
    claves = [k for k in config.POR_DEFECTO]
    for vida, posicion in ((False, True), (True, True), (False, False)):
        for nuevas in ((), claves):
            for marcas in config.OPCIONES["opciones_marcas"]:
                for detalle in ("poco", "normal", "mucho"):
                    cfg["vida_realista"], cfg["menu_posicion"] = vida, posicion
                    cfg["opciones_marcas"], cfg["detalle_voz"] = marcas, detalle
                    cfg["opciones_nuevas"] = list(nuevas)
                    cfg["opciones_todas"] = True
                    menus_juego.opciones(app)
                    principal = app.pila[-1]
                    assert isinstance(principal, Menu)
                    for s, sec in enumerate(list(principal.opciones)):
                        if not getattr(sec, "hijas", None):
                            continue
                        principal.i = s
                        robot.tecla(pygame.K_RETURN)
                        m = app.pila[-1]
                        assert m is not principal, sec.texto
                        for i, o in enumerate(m.opciones):
                            nombre = _nombre(o)
                            m.i = i
                            m.leer()
                            dicho = app.voz.registro[-1]
                            vistas += 1
                            if not (nombre and _LETRA.search(nombre) and (getattr(o, "nombre", None) or nombre).strip()) or VOZ._pulir(nombre) not in dicho:
                                malas.append((sec.texto, nombre, dicho, (vida, posicion, bool(nuevas), marcas, detalle)))
                        robot.tecla(pygame.K_ESCAPE)
                        assert app.pila[-1] is principal
                    app.cerrar(principal)
    assert vistas > 1000 * 2                                             # se han recorrido de verdad
    return malas


def test_ronda_cada_opcion_dice_su_nombre(robot):
    assert i18n.actual() == os.environ.get("PUERTOBRAVO_IDIOMA", "es")
    malas = _ronda(robot)
    assert not malas, f"{len(malas)} opciones no dicen su nombre: {malas[:8]}"


@pytest.mark.parametrize("cod", sorted(c for c in i18n.disponibles() if c != i18n.ORIGEN))
def test_en_cada_idioma_cada_opcion_dice_su_nombre(cod):
    env = dict(os.environ, PUERTOBRAVO_IDIOMA=cod, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-m", "pytest", os.path.join("pruebas", os.path.basename(__file__)), "-q", "-p", "no:cacheprovider",
                        "-k", "test_ronda_cada_opcion_dice_su_nombre"],
                       cwd=RAIZ, env=env, capture_output=True, text=True, encoding="utf-8", timeout=1500)
    assert r.returncode == 0, r.stdout[-4000:]
    assert "1 passed" in r.stdout, r.stdout[-4000:]
