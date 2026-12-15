"""Ayudas comunes de las pruebas: lo que antes se copiaba en cada archivo (_partida, _elegir, el fixture datos_de_serie...).

    from ayudas import partida, elegir, al_juego

- partida(robot, ...): una partida nueva y tranquila, sin sucesos, patrullas, ambulancias ni charla de peatones, sin
  gente ni coches alrededor, para que la prueba mida solo lo suyo. Las opciones que se pasen se ponen en p.cfg.
- elegir(robot, texto): elige en el menú de arriba la opción que empieza por ese texto (o lo contiene, con
  contiene=True) y pulsa Intro, como lo haría una persona.
- texto(o): el texto de una opción de menú, aunque sea de las que se calculan al leerse.
- al_juego(robot): cierra lo que haya abierto encima de la partida (menús y diálogos) hasta volver a ella.
- camino_corto(app): para las pruebas que no miden los trayectos, el vuelo real ni la pregunta de las misiones: los
  apaga con las opciones del jugador (las mismas que puede apagar quien juega), para ir más deprisa. El resto de
  pruebas va con las opciones de serie, como el jugador.
Fixtures (pruebas/conftest.py los da a todas las pruebas):
- datos_de_serie: al acabar la prueba, vuelve a cargar los datos del juego, por si la prueba los ha cambiado.
- partida_tranquila: una partida hecha con partida(robot).
- azar_fijo: el random global sembrado con un número fijo (conftest lo deja como estaba al acabar).
- mas_juegos: abre más juegos, cada uno con su Robot, y los cierra al acabar.

Lo que se añada aquí tiene que servir a más de un archivo y decir en su docstring qué deja preparado.
"""
import pygame
import pytest

# Las opciones que apagan lo que mete ruido o azar en una prueba: sucesos, patrullas, ambulancias, la charla de la gente y
# los altibajos y la infidelidad de tu pareja (que cambian la relación cada día).
TRANQUILA = {"sucesos": False, "patrullas_calle": False, "ambulancias": False, "charla_peatones": "nada", "pareja_altibajos": "no", "pareja_infiel": "no"}


def texto(o):
    return o.texto() if callable(o.texto) else o.texto


def partida(robot, dinero=None, tranquila=True, vacia=True, **opciones):
    """Una partida nueva, lista para probar. tranquila: con las opciones de TRANQUILA y sin sucesos del mundo
    (t_evento); vacia: sin gente ni vehículos alrededor (salvo el tuyo) y sin que el mundo vuelva a poblarse."""
    p = robot.nueva_partida()
    for k, v in dict(TRANQUILA if tranquila else {}, **opciones).items():
        p.cfg[k] = v
    if tranquila:
        p.t_evento = 1e9
    if vacia:
        for v in [v for v in p.vehiculos if v is not p.j.veh]:
            p.quitar_vehiculo(v)
        p.personas = []
        p.t_poblar = 1e9
    if dinero is not None:
        p.j.dinero = dinero
    return p


def elegir(robot, trozo, contiene=False, refrescar=False):
    """Elige la opción del menú de arriba que empieza por trozo (o lo contiene) y pulsa Intro. Devuelve el menú."""
    from juego.menus import Menu
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), (m, robot.dicho()[-300:])
    if refrescar:
        m.refrescar(False)
    m.i = next(k for k, o in enumerate(m.opciones) if (trozo in texto(o) if contiene else texto(o).startswith(trozo)))
    robot.tecla(pygame.K_RETURN)
    return m


def pila_txt(app):
    """La pila de pantallas, de abajo arriba, con el título y las primeras opciones de cada una: para los mensajes."""
    def una(m):
        ops = [texto(o) if hasattr(o, "texto") else str(o[0] if isinstance(o, tuple) else o)
               for o in list(getattr(m, "opciones", None) or [])[:6]]
        return f"{type(m).__name__}«{getattr(m, 'titulo', '') or ''}» {ops}"
    return " > ".join(una(m) for m in app.pila)


def al_juego(robot, tope=30):
    """Cierra con Escape lo que haya encima de la partida hasta volver a ella. Lo que no se cierra con Escape se cierra a
    mano (app.cerrar, que avisa a la pantalla): una pregunta sin salida, o una pantalla en la que Escape abre su pausa y
    el Escape siguiente la cierra (el sueño que se cuenta, suenos_noche_escena), que dejaba la prueba dando vueltas para
    siempre. Con tope vueltas sin volver a la partida, falla diciendo qué pantallas quedan abiertas."""
    app, p = robot.app, robot.p
    for _ in range(tope):
        if app.pila and app.pila[-1] is p:
            return
        if p not in app.pila:
            break
        cima, antes = app.pila[-1], len(app.pila)
        robot.tecla(pygame.K_ESCAPE)
        if cima in app.pila and len(app.pila) >= antes:          # Escape no la ha cerrado: se cierra a mano, con lo de encima
            for _ in range(tope):
                if cima not in app.pila:
                    break
                app.cerrar(app.pila[-1])
    if not (app.pila and app.pila[-1] is p):
        raise AssertionError(f"no se vuelve a la partida tras {tope} intentos; la pila: {pila_txt(app)} | {robot.dicho()}")


def camino_corto(app):
    """Apaga los trayectos de taxi, tren y ferry, el vuelo real y la pregunta al entrar en un sitio con misión, como
    podría hacerlo el jugador en Opciones. Solo para pruebas que no miden eso y que irían mucho más lentas."""
    app.cfg["viajes_trayecto"] = False
    app.cfg["vuelo_real"] = False
    app.cfg["mision_al_entrar"] = "directa"


@pytest.fixture
def partida_tranquila(robot):
    """Una partida nueva y tranquila (ayudas.partida con lo de serie)."""
    return partida(robot)


@pytest.fixture
def azar_fijo():
    """El random global sembrado con un número fijo, para que la prueba salga siempre igual. pruebas/conftest.py deja el
    generador como estaba al acabar. Para lo que se pueda, mejor un random.Random(n) propio pasado a la función."""
    import random
    random.seed(1234)
    return random


@pytest.fixture
def mas_juegos():
    """Para pruebas que necesitan varios juegos a la vez (o seguidos, cada uno limpio): mas_juegos() abre otro juego
    como el del fixture app y devuelve su Robot. Todos se cierran al acabar la prueba."""
    from conftest import CARPETA_PARTIDAS, Robot
    from juego import menus_partidas
    from juego.app import App
    abiertos = []

    def abrir():
        menus_partidas.CARPETA = CARPETA_PARTIDAS
        a = App(pruebas=True)
        a.ia_abrir = _sin_red
        abiertos.append(a)
        return Robot(a)
    yield abrir
    for a in abiertos:
        a.radio.cancelar()
        a.ambiente.cancelar()
        a.mez.cerrar()


def _sin_red(url):
    raise OSError("sin red en las pruebas")


@pytest.fixture
def datos_de_serie():
    """Al acabar la prueba, vuelve a cargar los datos del juego como vienen, por si la prueba los ha cambiado con un mod
    o tocando sus tablas. (Los números y las frases de los Ajustes ya los deja como estaban pruebas/conftest.py.)"""
    yield
    from juego import mundo
    mundo.cargar_datos()
