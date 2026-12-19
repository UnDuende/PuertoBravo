"""Exportar una partida guardada a un archivo e importarla desde uno.

El archivo exportado (extensión .pbpartida) lleva dentro la partida entera, con sus opciones de juego propias y sus mods,
la versión del juego que la exportó y una suma de comprobación. En el juego compilado va protegido como las partidas
(cifrado.py): no se puede retocar con un editor de texto, y el juego compilado solo importa archivos protegidos, igual que
solo carga partidas protegidas.

Un archivo para importar viene de fuera, así que se lee con desconfianza: solo de las carpetas de partidas exportadas, sin
seguir accesos directos ni enlaces, con un tamaño máximo (también descomprimido), solo JSON (nada de pickle ni eval) y
comprobando su forma, su versión, que no esté dañado y los tipos de lo que el juego lee primero. Nada de lo que lleva
dentro decide una ruta: la ranura de destino la elige el jugador y el nombre del archivo exportado lo hace el juego.
"""
from .i18n import tr
import ctypes
import datetime
import hashlib
import json
import os
import zlib

from . import VERSION, cifrado, rutas

FORMATO_ID = "puerto-bravo-partida"        # protocolo del archivo: no se traduce
VERSION_FORMATO = 1                        # la forma del archivo exportado; la de la partida va dentro («version»)
EXT = ".pbpartida"
TAMANO_MAX = 16 * 1024 * 1024              # bytes del archivo: una partida muy jugada no llega a 2 MB
DESCOMPRIMIDO_MAX = 64 * 1024 * 1024       # bytes que puede ocupar su contenido descomprimido
ARCHIVOS_MAX = 200                         # archivos que se listan como mucho al importar
NOMBRE_MAX = 60                            # letras del nombre del personaje en el nombre del archivo
CARPETA_JUEGO = "partidas_exportadas"      # dentro de data, con «exportar_donde» en juego
CARPETA_DOCUMENTOS = ("Puerto Bravo", "Partidas exportadas")      # dentro de Documentos, de serie


class Rechazo(ValueError):
    """El archivo no se puede importar; el texto dice por qué, en una frase para el jugador."""


def documentos():
    """La carpeta Documentos de Windows (aunque esté movida a otro disco o a la nube); fuera de Windows, la carpeta personal."""
    try:
        buf = ctypes.create_unicode_buffer(32768)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:       # 5: CSIDL_PERSONAL
            return buf.value
    except (AttributeError, OSError):
        pass
    casa = os.path.expanduser("~")
    docs = os.path.join(casa, "Documents")
    return docs if os.path.isdir(docs) else casa


def carpeta(cfg):
    """Dónde se exporta, según la opción «exportar_donde». No la crea: eso lo hace exportar."""
    if cfg["exportar_donde"] == "juego":
        return rutas.data(CARPETA_JUEGO)
    return os.path.join(documentos(), *CARPETA_DOCUMENTOS)


def donde_txt(cfg):
    """La carpeta de exportar dicha para el jugador, sin su ruta personal."""
    if cfg["exportar_donde"] == "juego":
        return tr("la carpeta data del juego, en partidas_exportadas")
    return tr("Documentos, en Puerto Bravo, Partidas exportadas")


def carpetas_importar(cfg):
    """Las carpetas donde se buscan archivos para importar: la de exportar elegida y la otra, si existen."""
    otra = {"documentos": "juego", "juego": "documentos"}[cfg["exportar_donde"]]
    out = []
    for c in (carpeta(cfg), carpeta({"exportar_donde": otra})):
        if c not in out and os.path.isdir(c):
            out.append(c)
    return out


def archivos(cfg):
    """Los archivos .pbpartida de las carpetas de importar, del más nuevo al más viejo: solo archivos normales de esa carpeta,
    sin entrar en subcarpetas ni seguir enlaces."""
    vistos = []
    for c in carpetas_importar(cfg):
        try:
            with os.scandir(c) as it:
                for e in it:
                    if e.name.lower().endswith(EXT) and e.is_file(follow_symlinks=False):
                        vistos.append((e.stat(follow_symlinks=False).st_mtime, e.path))
        except OSError:
            continue
    return [r for _, r in sorted(vistos, reverse=True)[:ARCHIVOS_MAX]]


def suma(partida):
    crudo = json.dumps(partida, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(crudo.encode("utf-8")).hexdigest()


def _limpio(texto):
    """Un trozo de nombre de archivo que vale en Windows: letras, números, espacios y guiones."""
    t = "".join(c if (c.isalnum() or c in " -_") else " " for c in str(texto))
    return " ".join(t.split())[:NOMBRE_MAX]


def nombre_archivo(partida, ahora=None):
    j = partida.get("jugador") if isinstance(partida.get("jugador"), dict) else {}
    quien = _limpio(" ".join(str(j.get(k) or "") for k in ("nombre", "apellido"))) or "Partida"
    ahora = ahora or datetime.datetime.now()
    return "Puerto Bravo - {q} - {f}{e}".format(q=quien, f=ahora.strftime("%Y-%m-%d %H-%M-%S"), e=EXT)


def exportar(partida, destino):
    """Escribe la partida en un archivo nuevo de la carpeta `destino` y devuelve su ruta. Nunca pisa un archivo que ya esté."""
    os.makedirs(destino, exist_ok=True)
    sobre = {"formato": FORMATO_ID, "version_formato": VERSION_FORMATO, "version_juego": VERSION,
             "exportada": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"), "suma": suma(partida), "partida": partida}
    base = nombre_archivo(partida)
    ruta, n = os.path.join(destino, base), 2
    while os.path.exists(ruta):
        ruta = os.path.join(destino, base[:-len(EXT)] + f" ({n}){EXT}")
        n += 1
    cifrado.escribir_json(ruta, sobre)                       # en el juego compilado, protegido como las partidas
    return ruta


def _numero(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _comprobar_partida(d):
    """Los tipos de lo que el juego lee primero al cargar y al describir la ranura."""
    if not isinstance(d, dict) or not isinstance(d.get("jugador"), dict):
        raise Rechazo(tr("El archivo no lleva una partida del juego."))
    j = d["jugador"]
    malos = [k for k in ("dinero", "banco", "x", "y", "salud") if k in j and not _numero(j[k])]
    malos += [k for k in ("nombre", "apellido", "mapa", "personaje") if k in j and j[k] is not None and not isinstance(j[k], str)]
    malos += [k for k in ("dia", "reloj") if k in d and not _numero(d[k])]
    malos += [k for k in ("completadas", "saltadas") if k in d and not isinstance(d[k], list)]
    malos += [k for k in ("fallos", "decisiones", "opciones_juego") if k in d and not isinstance(d[k], dict)]
    malos += [k for k in ("lugar", "fecha", "id_partida") if k in d and d[k] is not None and not isinstance(d[k], str)]
    if malos:
        raise Rechazo(tr("La partida del archivo tiene datos que no son lo que deben: está dañada o retocada a mano."))


def leer(ruta):
    """(partida, sobre) de un archivo exportado. Si no se puede importar, lanza Rechazo con el motivo."""
    from .partida import FORMATO
    try:
        if os.path.islink(ruta) or not os.path.isfile(ruta):
            raise Rechazo(tr("No es un archivo normal."))
        if os.path.getsize(ruta) > TAMANO_MAX:
            raise Rechazo(tr("El archivo es demasiado grande para ser una partida."))
        with open(ruta, "rb") as f:
            datos = f.read(TAMANO_MAX + 1)
    except OSError:
        raise Rechazo(tr("No se ha podido leer el archivo."))
    if len(datos) > TAMANO_MAX:
        raise Rechazo(tr("El archivo es demasiado grande para ser una partida."))
    try:
        if datos.startswith(cifrado.MARCA):
            sobre = cifrado.descifrar(datos, maximo=DESCOMPRIMIDO_MAX)
        elif cifrado.COMPILADO:
            raise Rechazo(tr("El archivo no está protegido: el juego solo importa partidas exportadas por el propio juego."))
        else:
            sobre = json.loads(datos.decode("utf-8-sig"))
    except Rechazo:
        raise
    except (json.JSONDecodeError, UnicodeDecodeError, zlib.error, RecursionError):
        raise Rechazo(tr("El archivo está dañado o no es una partida exportada del juego."))
    except ValueError as e:                                  # lo que dice cifrado.py: manipulado, o demasiado grande descomprimido
        raise Rechazo(str(e))
    if not isinstance(sobre, dict) or sobre.get("formato") != FORMATO_ID:
        raise Rechazo(tr("El archivo no es una partida exportada del juego."))
    vf = sobre.get("version_formato")
    vj = sobre.get("version_juego") if isinstance(sobre.get("version_juego"), str) else "?"
    if not isinstance(vf, int) or isinstance(vf, bool):
        raise Rechazo(tr("El archivo está dañado o no es una partida exportada del juego."))
    if vf > VERSION_FORMATO:
        raise Rechazo(tr("Esta partida se exportó con una versión más nueva del juego, la {v}. Actualiza el juego para importarla.").format(v=vj[:20]))
    partida = sobre.get("partida")
    if not isinstance(partida, dict) or sobre.get("suma") != suma(partida):
        raise Rechazo(tr("El archivo está dañado: lo que lleva dentro no cuadra con su suma de comprobación."))
    v = partida.get("version", 2)
    if not isinstance(v, int) or isinstance(v, bool):
        raise Rechazo(tr("La partida del archivo tiene datos que no son lo que deben: está dañada o retocada a mano."))
    if v > FORMATO:
        raise Rechazo(tr("Esta partida se exportó con una versión más nueva del juego, la {v}. Actualiza el juego para importarla.").format(v=vj[:20]))
    _comprobar_partida(partida)
    return partida, sobre
