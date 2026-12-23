"""Abre la salida de voz (NVDA, JAWS, SAPI...) sin quedarse mudo por una caché de COM estropeada.

JAWS se maneja por COM, y win32com guarda en una caché (gen_py) el código que genera para cada componente. Esa caché
es común a todos los programas de Python del equipo y vivía en la carpeta temporal de Windows: si otro programa la deja
a medias, abrir JAWS falla con «has no attribute 'CLSIDToClassMap'», accessible_output2 intenta borrarla, falla otra vez
si ya no existe, y el juego se quedaba sin voz. Aquí:

- el juego usa su propia caché, dentro de data/config (o, si no se puede escribir allí, en una carpeta temporal propia);
- si una salida falla por algo que no sea «no está», se borra la caché con cuidado (sin fallar si ya no existe) y se
  vuelve a intentar una vez;
- si aun así JAWS por COM no va, se prueban las demás salidas (NVDA, SAPI...) en lugar de quedarse sin voz, y cada fallo
  queda en el registro.
Lo usan el juego (juego/voz.py) y el editor de mods (editor/accesibilidad/voz.py).
"""
import os
import shutil
import sys
import tempfile

from . import sapi

_ruta = None


def _escribible(ruta):
    try:
        os.makedirs(ruta, exist_ok=True)
        prueba = os.path.join(ruta, ".prueba")
        with open(prueba, "w") as f:
            f.write("ok")
        os.remove(prueba)
        return True
    except OSError:
        return False


def ruta_cache_com():
    """La carpeta propia de la caché de COM: data/config/cache_com o, si no se puede escribir, una temporal propia."""
    try:
        from . import rutas
        propia = os.path.join(rutas.CONFIG, "cache_com")
    except Exception:
        propia = None
    if propia and _escribible(propia):
        return propia
    temporal = os.path.join(tempfile.gettempdir(), "PuertoBravo", "cache_com")
    _escribible(temporal)
    return temporal


def preparar_cache_com(ruta=None):
    """Hace que win32com genere y lea su caché en la carpeta del juego. Se llama antes de abrir accessible_output2.
    Devuelve la carpeta, o None si win32com no está (fuera de Windows)."""
    global _ruta
    try:
        import win32com
    except Exception:
        return None
    ruta = ruta or ruta_cache_com()
    os.makedirs(ruta, exist_ok=True)
    win32com.__gen_path__ = ruta
    gen_py = sys.modules.get("win32com.gen_py")
    if gen_py is not None:
        gen_py.__path__ = [ruta]
    try:
        from win32com.client import gencache
        gencache.is_readonly = False            # el juego compilado la creía de solo lectura
        try:
            gencache._LoadDicts()
        except Exception:
            gencache.clsidToTypelib.clear()     # sin índice todavía o estropeado: se rehace solo al usarla
            gencache.versionRedirectMap.clear()
    except Exception:
        pass
    _ruta = ruta
    return ruta


def borrar_cache_com(ruta=None):
    """Borra la caché de COM del juego sin fallar si ya no existe, olvida lo que se hubiera cargado de ella y la deja
    preparada de nuevo, vacía."""
    ruta = ruta or _ruta or ruta_cache_com()
    for nombre in [n for n in sys.modules if n.startswith("win32com.gen_py.")]:
        sys.modules.pop(nombre, None)
    shutil.rmtree(ruta, ignore_errors=True)
    try:
        os.makedirs(ruta, exist_ok=True)
    except OSError:
        pass
    try:
        from win32com.client import gencache
        gencache.clsidToTypelib.clear()
        gencache.versionRedirectMap.clear()
    except Exception:
        pass
    return preparar_cache_com(ruta)


def com_seguro(nombre):
    """gencache.EnsureDispatch que, si la caché está estropeada, la borra y lo intenta otra vez."""
    from win32com.client import gencache
    try:
        return gencache.EnsureDispatch(nombre)
    except Exception as e:
        if type(e).__name__ == "com_error":
            raise                                # el componente no está: no es cosa de la caché
        borrar_cache_com()
        return gencache.EnsureDispatch(nombre)


def _clases():
    import accessible_output2
    from accessible_output2.outputs.sapi5 import SAPI5
    # la voz de Windows, la del juego: con la de la biblioteca, algunas voces leen en alto la marca del tono (sapi.py)
    return [sapi.clase() if c is SAPI5 else c for c in accessible_output2.get_output_classes()]


def crear_salida(avisar=None, clases=None):
    """Como accessible_output2 Auto, pero sin quedarse mudo si una salida falla al abrirse.

    avisar(nombre, mensaje, excepcion) recibe cada fallo para el registro. Devuelve la salida (con .outputs, la lista de
    las que se han abierto, y .fallidas, las que no)."""
    preparar_cache_com()
    from accessible_output2.outputs.auto import Auto
    from accessible_output2.outputs.base import OutputError

    class SalidaSegura(Auto):
        def __init__(self):
            self.outputs = []
            self.fallidas = []
            self._avisadas = set()
            for clase in (clases if clases is not None else _clases()):
                nombre = getattr(clase, "name", clase.__name__)
                for intento in (1, 2):
                    try:
                        self.outputs.append(clase())
                        break
                    except OutputError:
                        break                    # ese lector no está instalado o no está abierto: lo normal
                    except Exception as e:
                        if intento == 1:
                            if avisar:
                                avisar(nombre, "falló al abrirse; se borra la caché de COM y se vuelve a intentar", e)
                            borrar_cache_com()
                            continue
                        self.fallidas.append(nombre)
                        if avisar:
                            avisar(nombre, "no se pudo abrir; se usan las demás salidas", e)

        def _usar(self, metodo, *args, **kwargs):
            """Habla por la primera salida activa; si esa falla al hablar, se vuelve a abrir una vez (un lector que se ha
            reiniciado deja su objeto COM sin valer) y, si sigue fallando, prueba la siguiente (1.8.3)."""
            for i, salida in enumerate(list(self.outputs)):
                try:
                    if not salida.is_active():
                        continue
                    if metodo == "silence" and not callable(getattr(salida, "silence", None)):
                        salida.speak("", interrupt=True)     # la que no sabe callarse de otra forma
                    else:
                        getattr(salida, metodo)(*args, **kwargs)
                    return True
                except Exception as e:
                    nombre = getattr(type(salida), "name", type(salida).__name__)
                    if avisar and nombre not in self._avisadas:
                        self._avisadas.add(nombre)
                        avisar(nombre, "falló al hablar; se vuelve a abrir", e)
                    try:
                        nueva = type(salida)()
                        if nueva.is_active():
                            if metodo == "silence" and not callable(getattr(nueva, "silence", None)):
                                nueva.speak("", interrupt=True)
                            else:
                                getattr(nueva, metodo)(*args, **kwargs)
                            self.outputs[self.outputs.index(salida)] = nueva
                            return True
                    except Exception:
                        pass
                    continue
            return False

        def speak(self, *args, **kwargs):
            self._usar("speak", *args, **kwargs)

        def output(self, *args, **kwargs):
            self._usar("speak", *args, **kwargs)

        def braille(self, *args, **kwargs):
            self._usar("braille", *args, **kwargs)

        def callar(self):
            """Corta lo que esté diciendo el lector con su orden de silencio. Con una frase vacía, NVDA dice «en blanco»
            (issue 136); solo la salida que no tiene esa orden recibe la frase vacía."""
            self._usar("silence")

    return SalidaSegura()
