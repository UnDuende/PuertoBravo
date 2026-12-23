"""La voz de Windows (SAPI 5) del juego: la de accessible_output2, pero sin que algunas voces lean en alto la marca del tono.

La biblioteca envuelve cada frase en una marca con el tono, también con el tono normal, y hay voces que no la entienden y
acaban la frase leyendo el cierre. Aquí, con el tono normal la frase va tal cual, sin marcas; con otro tono, la marca
va sola delante, sin nada que cerrar. También dice qué voces hay instaladas. La usan la voz del juego y sus canales
(voz.py) y el lector de respaldo (lector.py)."""
from xml.sax.saxutils import escape

from . import registro

ASINCRONA = 1            # las marcas de SAPI (SpeechVoiceSpeakFlags): hablar sin esperar, y si el texto lleva marcas o no
CON_XML = 8
SIN_XML = 16

_CLASE = []
_VOCES = []


def clase():
    """La clase de la voz de Windows del juego. Se hace la primera vez que se pide: la biblioteca solo se puede importar
    con la voz de Windows (el servidor y las pruebas sin sonido no la necesitan)."""
    if not _CLASE:
        from accessible_output2.outputs.sapi5 import SAPI5

        class VozWindows(SAPI5):
            def speak(self, text, interrupt=False):
                if interrupt:
                    self.silence()
                tono = round(self._pitch)
                if tono:
                    self.object.Speak('<pitch absmiddle="%d"/>%s' % (tono, escape(text)), ASINCRONA | CON_XML)
                else:
                    self.object.Speak(text, ASINCRONA | SIN_XML)
        _CLASE.append(VozWindows)
    return _CLASE[0]


def nueva():
    return clase()()


def voces():
    """Los nombres de las voces que Windows ofrece a los programas, en su orden. Lista vacía si no se puede saber."""
    if not _VOCES:
        try:
            _VOCES.extend(nueva().list_voices())
        except Exception:
            registro.excepcion("voz", "No se pudo leer la lista de las voces de Windows")
    return list(_VOCES)
