import os
import shutil
import sys
import threading

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
os.environ.setdefault("PUERTOBRAVO_IDIOMA", "es")          # las pruebas, en el idioma de origen: el inglés tiene las suyas
# En serie (pytest a secas), el proceso también monta su propia data (pruebas/datos_por_proceso.py), como con
# herramientas/probar_rapido.py: así las pruebas no crean ni borran nada en la data de verdad y no ven los mods personales.
os.environ.setdefault("PUERTOBRAVO_PRUEBAS_ID", "serie")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
# Las pruebas que leen «juego/x.py» o «data/datos/y.json» con rutas relativas valen se lance pytest desde donde se lance.
os.chdir(RAIZ)

import pygame
import pytest

os.startfile = lambda *a, **k: None      # las pruebas no abren el navegador ni carpetas

from juego import rutas
import datos_por_proceso

# Cada proceso de pruebas con su propia data (también en serie, ver arriba): tiene que ir antes de importar el resto del
# juego, que guarda algunas rutas al cargarse.
DATA_PROPIA = datos_por_proceso.montar(rutas.DATA)
if DATA_PROPIA:
    datos_por_proceso.usar(rutas, DATA_PROPIA)

from juego import menus_juego, menus_partidas, packs, sintesis
from juego.i18n import tr


def _recordar_sonidos():
    """Cada prueba crea su App, y cada App lee del disco los seiscientos sonidos del juego y mide lo fuerte que suena cada
    uno (packs.nivel): siempre los mismos archivos y las mismas cuentas, más de un segundo por prueba. En las pruebas:

    - un sonido de data/sonidos (o de los mods) ya leído se recuerda mientras el archivo no cambie (misma ruta, tamaño y
      fecha de modificación) y se entrega una copia: quien la modifique no toca la guardada. Un archivo nuevo, cambiado o
      borrado se lee (o falla) como siempre. La música y la radio, que pesan mucho, se leen siempre del disco;
    - el nivel de una de esas copias se recuerda solo si sigue siendo igual, muestra a muestra, a lo leído del disco.

    El juego recibe exactamente las mismas muestras y los mismos niveles que sin esto."""
    import functools
    import weakref

    import numpy as np
    leer_original, nivel_original = sintesis.leer_audio, packs.nivel
    guardados, niveles, entregados = {}, {}, {}

    def _de_sonidos(ruta):
        r = os.path.normcase(os.path.abspath(ruta))
        return any(r.startswith(os.path.normcase(os.path.abspath(c)) + os.sep) for c in (rutas.PACKS, rutas.SONIDOS_MODS))

    @functools.wraps(leer_original)
    def leer_audio(ruta, mono=True, maximo=None, desde=0.0):
        try:
            ruta_txt = os.fspath(ruta)
            if not _de_sonidos(ruta_txt):
                return leer_original(ruta, mono, maximo, desde)
            st = os.stat(ruta_txt)
            clave = (os.path.normcase(os.path.abspath(ruta_txt)), st.st_size, st.st_mtime_ns, bool(mono), maximo, desde)
        except (OSError, TypeError, ValueError):
            return leer_original(ruta, mono, maximo, desde)
        d = guardados.get(clave)
        if d is None:
            d = guardados[clave] = leer_original(ruta, mono, maximo, desde)
        copia = d.copy()
        ident = id(copia)
        entregados[ident] = (weakref.ref(copia, lambda _r, i=ident: entregados.pop(i, None)), clave)
        return copia

    @functools.wraps(nivel_original)
    def nivel(d):
        e = entregados.get(id(d))
        if e is not None and e[0]() is d:
            orig = guardados[e[1]]
            if d.shape == orig.shape and d.dtype == orig.dtype and np.array_equal(d, orig):
                if e[1] not in niveles:
                    niveles[e[1]] = nivel_original(orig)
                return niveles[e[1]]
        return nivel_original(d)

    leer_audio.original, nivel.original = leer_original, nivel_original
    sintesis.leer_audio, packs.nivel = leer_audio, nivel


_recordar_sonidos()

# Con herramientas/probar_rapido.py van varios procesos de pytest a la vez: cada uno trae su número en PUERTOBRAVO_PRUEBAS_ID
# y guarda sus partidas en su propia carpeta, para no borrar las del vecino. En serie, el número es «serie».
ID_PRUEBAS = os.environ.get("PUERTOBRAVO_PRUEBAS_ID", "")
CARPETA_PARTIDAS = "partidas_pruebas" + ("_" + ID_PRUEBAS if ID_PRUEBAS else "")


# ------------------------------------------------------------------ cada prueba deja el proceso como lo encontró
# Lo que una prueba cambia de lo compartido por todo el proceso vuelve a estar como antes al acabar, pase o falle: el
# generador global de random, sys.path y los números y frases de todos los Ajustes del juego (juego/ajustes.py). Así el
# resultado de una prueba no depende de las que se hayan ejecutado antes en el mismo proceso. Cómo se guarda y se
# restaura cada cosa está en pruebas/ayudas/aislar.py, con sus pruebas en pruebas/test_aislamiento.py.
@pytest.fixture(autouse=True)
def _proceso_como_estaba():
    from ayudas import aislar
    with aislar.azar(), aislar.sys_path(), aislar.ajustes():
        yield


# ------------------------------------------------------------------ marcas (pyproject.toml las declara)
# unit: no abre el juego (no usa app ni robot): segundos, y es lo primero que se pasa (también en GitHub Actions).
# red: abre conexiones (servidor dedicado, jugar con amigos), por el nombre del archivo.
# slow: tarda más de medio minuto (pruebas/lentas.txt).
# Así, «pytest -m unit», «pytest -m "not slow"» o «pytest -m "not red"» eligen sin tener que saberse los archivos.
_ABRE_EL_JUEGO = {"app", "robot", "partida_tranquila", "mas_juegos"}
_DE_RED = ("servidor", "enlinea", "online", "_red", "red_", "versiones", "agente_versiones")


def _lentas():
    try:
        with open(os.path.join(RAIZ, "pruebas", "lentas.txt"), encoding="utf-8") as f:
            return {l.strip() for l in f if l.strip() and not l.startswith("#")}
    except OSError:
        return set()


@pytest.hookimpl(tryfirst=True)                 # antes de que -m elija por las marcas
def pytest_collection_modifyitems(config, items):
    lentas = _lentas()
    for item in items:
        archivo = item.nodeid.split("::", 1)[0]
        if not _ABRE_EL_JUEGO & set(getattr(item, "fixturenames", ())):
            item.add_marker(pytest.mark.unit)
        if any(t in os.path.basename(archivo) for t in _DE_RED):
            item.add_marker(pytest.mark.red)
        if item.nodeid in lentas or archivo in lentas:
            item.add_marker(pytest.mark.slow)


@pytest.fixture(scope="session", autouse=True)
def _datos_cargados():
    """Los datos del juego cargados una vez al empezar, como al abrir el juego: las tablas de cada módulo y los Ajustes
    quedan configurados también para las pruebas que no abren el juego (las «unit»). Sin esto, esas pruebas dependían de
    que otra del mismo proceso hubiera abierto antes el juego."""
    from juego import mundo
    if mundo._ULTIMOS_DEL_JUEGO is None:
        mundo.cargar_datos()


# Los fixtures comunes de pruebas/ayudas, para todas las pruebas: datos_de_serie, partida_tranquila, azar_fijo y mas_juegos.
from ayudas import azar_fijo, datos_de_serie, mas_juegos, partida_tranquila  # noqa: E402,F401


@pytest.fixture
def app():
    menus_partidas.CARPETA = CARPETA_PARTIDAS                   # la carpeta de partidas vive en menus_partidas (issue 102)
    shutil.rmtree(rutas.data(CARPETA_PARTIDAS), ignore_errors=True)
    from juego.app import App
    a = App(pruebas=True)

    def sin_red(url):                    # en las pruebas no se descarga nada: la ronda en inglés entraba en «instalar el modelo local» y bajaba gigas
        raise OSError("sin red en las pruebas")
    a.ia_abrir = sin_red
    a.cfg["confirmar_robo"] = "no"       # la F roba sin preguntar, como antes de la 1.8.5: la pregunta la prueba test_185_novatos
    a.cfg["contrato_boda"] = "no"        # las bodas de las pruebas, sin el contrato prematrimonial al azar (1.8.6): lo prueba test_187_contrato_boda
    yield a
    a.radio.cancelar()         # los hilos que cargan la música deben parar antes de cerrar: si no, el intérprete puede caerse al salir
    a.ambiente.cancelar()
    a.mez.cerrar()
    shutil.rmtree(rutas.data(CARPETA_PARTIDAS), ignore_errors=True)


class Robot:
    """Maneja el juego como lo haría una persona: teclas y fotogramas."""

    def __init__(self, app):
        self.app = app

    @property
    def p(self):
        return self.app.partida

    def tecla(self, k, mod=0, unicode=""):
        self.app.inyectar(k, mod, unicode)

    def frames(self, n=1, mantener=(), dt=1 / 30):
        for _ in range(n):
            for k in mantener:
                self.app.teclas.add(k)
            self.app.paso(dt)
            self.app.mez.render(256)
        for k in mantener:
            self.app.teclas.discard(k)

    def saltar_dialogos(self, tope=40):
        from juego.menus import Dialogo, Menu
        for _ in range(tope):
            cima = self.app.pila[-1]
            if isinstance(cima, Dialogo):
                self.tecla(pygame.K_ESCAPE)
            elif isinstance(cima, Menu) and not cima.escapable and cima is not self.app.pila[0]:
                cima.i = len(cima.opciones) - 1
                self.tecla(pygame.K_RETURN)
            else:
                return

    def nueva_partida(self, personaje="Dani", genero="h"):
        from juego.menus import Menu
        m = self.app.pila[-1]
        assert isinstance(m, Menu)
        m.i = next(k for k, o in enumerate(m.opciones) if o.texto in ("Nueva partida", tr("Nueva partida")))
        self.tecla(pygame.K_RETURN)
        cima = self.app.pila[-1]
        if isinstance(cima, Menu) and cima.titulo in ("Elige tu personaje", tr("Elige tu personaje")):
            cima.i = next((k for k, o in enumerate(cima.opciones) if o.texto.startswith(personaje)), 0)
            self.tecla(pygame.K_RETURN)
            cima = self.app.pila[-1]
            if isinstance(cima, Menu) and cima.titulo.startswith(tr("¿Cómo quieres que te hablen{v}?").split("{")[0]):          # los personajes sin género fijo lo preguntan
                cima.i = 1 if genero == "m" else 0
                self.tecla(pygame.K_RETURN)
        self.saltar_dialogos()
        assert self.app.pila[-1] is self.p
        return self.p

    def dicho(self):
        return " | ".join(self.app.voz.registro[-40:])

    def textos_arbol(self, hondo=4):
        """Los textos del menú abierto y los de todos sus submenús, abriéndolos y cerrándolos (la ayuda de teclas va por
        categorías desde la 1.8.5: lo que antes estaba en una lista, ahora está en una de ellas)."""
        from juego.menus import Menu
        m = self.app.pila[-1]
        out = []
        for o in list(m.opciones):
            out.append(o.texto)
            if hondo <= 0 or not o.accion or str(o.texto).startswith(("Volver", "Todas las teclas")):
                continue
            n = len(self.app.pila)
            o.accion()
            if len(self.app.pila) > n and isinstance(self.app.pila[-1], Menu):
                out += self.textos_arbol(hondo - 1)
            while len(self.app.pila) > n:
                self.app.cerrar(self.app.pila[-1])
        return out


@pytest.fixture
def robot(app):
    return Robot(app)


def pytest_unconfigure(config):
    """Antes de cerrar Python, espera a los hilos que aún trabajan (la radio que decodifica música, las voces...).
    Si se cierra con uno dentro de una biblioteca nativa, el proceso acaba con un error de acceso a memoria
    (código 3221225477) aunque todas las pruebas hayan pasado: le pasaba a test_187_radio_recuerda en la CI."""
    for hilo in threading.enumerate():
        if hilo is not threading.main_thread() and hilo.is_alive():
            hilo.join(timeout=10)
