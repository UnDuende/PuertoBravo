"""Actualizar descargando solo lo que cambia de una versión a otra (1.8.9).

El juego entero son cerca de mil megas, y entre dos versiones cambian unas decenas. Al publicar, además del ZIP completo se
crea un paquete por cada una de las versiones anteriores (herramientas/paquete_cambios.py) con los archivos nuevos o
distintos y una lista, LISTA, con la huella de TODOS los archivos de la versión nueva. version.json, firmado, dice en
«parches» desde qué versión sirve cada paquete, cuánto ocupa y su SHA-256; una versión anterior a la 1.8.9 no mira ese campo.

Lo que se instala tiene que ser igual que con el ZIP completo, y por eso no se copia sin más encima de lo que hay:

1. Se descarga el paquete y se comprueba, como el completo.
2. Lo que no viaja en él ya está en la carpeta del juego: se comprueba. El programa (lo de fuera de data, lib y data/datos)
   tiene que coincidir con su huella. Los sonidos, la música, las voces y demás solo tienen que estar: si no son los de
   serie es porque los has cambiado tú o un componente más nuevo, y no se tocan.
3. Lo que falte, o la parte del programa que no coincida (un archivo dañado), se saca del ZIP completo pidiendo solo ese
   trozo, y se comprueba su huella.
4. lib y data/datos se instalan reflejados (el instalador quita lo que la versión nueva no trae), así que se dejan enteros
   en la carpeta de la versión nueva. Desde ahí todo sigue como siempre: el mismo instalador, con su copia de seguridad.

Si algo de esto no sale, se descarga la versión completa: nunca se instala nada a medias.
"""
import hashlib
import io
import json
import os
import shutil
import time
import urllib.error
import zipfile

from . import actualizador as A
from . import registro
from .i18n import tr

LISTA = "_cambios.json"
PUENTE = "data/datos/voces_puente/"
MAX_LISTA = 16 * 1024 ** 2
MAX_SUELTOS = 2000                # más archivos sueltos que estos, o más de esta parte del ZIP completo, no compensa: se baja entero
PARTE_SUELTOS = 0.35
TROZO = 1024 * 1024


class NoSirve(A.ErrorActualizacion):
    """El paquete de los cambios no vale para esta instalación: se descarga la versión completa."""


class Parche:
    """Los datos firmados de un paquete de cambios. Se descarga con A.descargar, igual que una versión."""

    def __init__(self, version, desde, archivo, sha256, tamano, extraido, urls):
        self.version, self.desde, self.archivo, self.sha256 = version, desde, archivo, sha256
        self.tamano, self.extraido, self.urls = tamano, extraido, urls


def _entero(v, tope):
    return isinstance(v, int) and not isinstance(v, bool) and 0 < v <= tope


def de_manifiesto(m, version, actual, urls_de):
    """El paquete de cambios que sirve para la versión instalada, o None. Uno mal escrito no cuenta: está el ZIP completo."""
    lista = m.get("parches")
    for p in lista if isinstance(lista, list) else ():
        try:
            if not isinstance(p, dict) or A.clave_version(p.get("desde")) != A.clave_version(actual):
                continue
            archivo, sha = str(p.get("file", "")), str(p.get("sha256", "")).lower()
            if not archivo or os.path.basename(archivo) != archivo or "\\" in archivo or not archivo.lower().endswith(".zip"):
                continue
            if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
                continue
            if not _entero(p.get("size"), A.MAX_DESCARGA) or not _entero(p.get("extraido"), A.MAX_EXPANDIDO):
                continue
            urls = urls_de(p, archivo)
            if urls:
                return Parche(version, str(p["desde"]), archivo, sha, p["size"], p["extraido"], urls)
        except (ValueError, TypeError, AttributeError):
            continue
    return None


def se_usa(info, cfg):
    """¿Se va a descargar solo lo que cambia? Si hay paquete para tu versión y no has pedido la completa en Opciones."""
    return getattr(info, "parche", None) is not None and cfg["act_descarga"] != "completa"


# ------------------------------------------------------------------ de qué clase es cada archivo
def zona(rel):
    """«voz», «mod», «reflejada» (se copia entera a la versión nueva), «programa» o «suelta», según dónde esté."""
    bajo = rel.lower()
    if bajo.startswith(PUENTE):
        return "voz"
    if bajo.startswith("data/mods/"):
        return "mod"
    if bajo.startswith(("lib/", "data/datos/")):
        return "reflejada"
    return "suelta" if bajo.startswith("data/") else "programa"


def ruta_instalada(rel, programa):
    """Dónde está ya en la carpeta del juego. Las voces viajan en el puente y el juego, al abrirse, las coloca en data/voces."""
    if zona(rel) == "voz":
        rel = "data/voces/" + rel[len(PUENTE):]
    return os.path.join(programa, *rel.split("/"))


def _ruta_segura(rel):
    partes = rel.split("/") if isinstance(rel, str) else []
    return bool(partes) and all(p and p not in (".", "..") and not any(c in p for c in ':\\*?"<>|') for p in partes)


def leer_lista(ruta, parche):
    """{ruta: (tamaño, huella)} de todos los archivos de la versión nueva, y el conjunto de los que viajan en el paquete."""
    try:
        if os.path.getsize(ruta) > MAX_LISTA:
            raise ValueError("demasiado grande")
        with open(ruta, encoding="utf-8") as f:
            d = json.load(f)
        if str(d["a"]) != parche.version or A.clave_version(d["desde"]) != A.clave_version(parche.desde):
            raise ValueError("de otra versión")
        archivos = {}
        for rel, (tam, sha) in d["archivos"].items():
            if not _ruta_segura(rel) or not isinstance(tam, int) or tam < 0 or len(sha) != 64:
                raise ValueError("entrada no válida")
            archivos[rel] = (tam, sha.lower())
        trae = set(d["trae"])
        if A.EJECUTABLE not in trae or not trae <= set(archivos):
            raise ValueError("lista incompleta")
        return archivos, trae
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise NoSirve(f"La lista del paquete de cambios no vale: {e}") from e


# ------------------------------------------------------------------ archivos sueltos del ZIP completo
class _Remoto(io.RawIOBase):
    """El ZIP completo, en el servidor, leído a trozos: solo se descarga la parte que se pide."""

    def __init__(self, info, abrir, cancelado=None):
        self.info, self.abrir, self.cancelado = info, abrir, cancelado
        self.pos = self.bajado = 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, n, desde=0):
        self.pos = max(0, n + (0 if desde == 0 else self.pos if desde == 1 else self.info.tamano))
        return self.pos

    def readinto(self, b):
        n = min(len(b), self.info.tamano - self.pos)
        if n <= 0:
            return 0
        datos = self._trozo(self.pos, n)
        b[:n] = datos
        self.pos += n
        self.bajado += n
        return n

    def _trozo(self, ini, n):
        ultimo = None
        for intento in range(3):
            for url in self.info.urls:
                if self.cancelado and self.cancelado():
                    raise A.Cancelado(tr("Descarga cancelada."))
                try:
                    with self.abrir(url, desde=ini, hasta=ini + n - 1) as r:
                        if getattr(r, "status", None) != 206:
                            raise NoSirve("El servidor no da trozos del ZIP completo")
                        partes, quedan = [], n
                        while quedan > 0:
                            p = r.read(min(quedan, 256 * 1024))
                            if not p:
                                raise OSError("trozo cortado")
                            partes.append(p)
                            quedan -= len(p)
                        return b"".join(partes)
                except (OSError, ValueError, TypeError, NoSirve) as e:
                    ultimo = e
            if self.abrir is A.abrir_red:
                time.sleep(0.5 * (intento + 1))
        raise NoSirve(f"No se pudo leer un trozo del ZIP completo: {type(ultimo).__name__}")


def traer_sueltos(faltan, archivos, nueva, info, abrir, cancelado=None):
    """Saca del ZIP completo, sin descargarlo entero, los archivos que faltan. Cada uno se comprueba con su huella firmada."""
    remoto = _Remoto(info, abrir, cancelado)
    try:
        with zipfile.ZipFile(io.BufferedReader(remoto, TROZO)) as z:
            dentro = {m.filename: m for m in z.infolist()}
            if any(rel not in dentro or dentro[rel].file_size != archivos[rel][0] for rel in faltan):
                raise NoSirve("El ZIP completo no trae lo que falta")
            if sum(dentro[rel].compress_size for rel in faltan) > info.tamano * PARTE_SUELTOS:
                raise NoSirve("Falta demasiado")
            for rel in sorted(faltan, key=lambda r: dentro[r].header_offset):
                destino = os.path.join(nueva, *rel.split("/"))
                try:
                    os.makedirs(os.path.dirname(destino), exist_ok=True)
                    f = open(destino, "wb")
                except OSError as e:
                    raise A.error_de_disco(e, tr("preparar la versión nueva")) from e
                h = hashlib.sha256()
                with f, z.open(dentro[rel]) as origen:
                    for bloque in iter(lambda: origen.read(256 * 1024), b""):
                        h.update(bloque)
                        try:
                            f.write(bloque)
                        except OSError as e:
                            raise A.error_de_disco(e, tr("preparar la versión nueva")) from e
                if h.hexdigest() != archivos[rel][1]:
                    raise NoSirve("Un archivo del ZIP completo no coincide con su huella")
    except (zipfile.BadZipFile, NotImplementedError, EOFError, RuntimeError, ValueError) as e:
        raise NoSirve(f"El ZIP completo no se deja leer a trozos: {type(e).__name__}") from e
    return remoto.bajado


# ------------------------------------------------------------------ componer la versión nueva
def _coincide(ruta, tam, sha):
    """¿Es exactamente ese archivo? Si no se deja leer, no: se traerá uno bueno."""
    try:
        return os.path.getsize(ruta) == tam and A.sha256_de(ruta) == sha
    except OSError:
        return False


def _copiar(origen, destino):
    try:
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        shutil.copy2(origen, destino)
    except OSError as e:
        raise A.error_de_disco(e, tr("preparar la versión nueva")) from e


def componer(nueva, info, programa, abrir, cancelado=None, estado=None):
    """Con el paquete ya extraído en `nueva`, deja ahí lo que el instalador necesita. Devuelve cuentas para el registro."""
    from . import gestor_mods
    ruta_lista = os.path.join(nueva, LISTA)
    archivos, trae = leer_lista(ruta_lista, info.parche)
    os.remove(ruta_lista)
    cuentas = {"cambian": len(trae), "copiados": 0, "sueltos": 0, "respetados": 0}
    faltan = []
    for k, (rel, (tam, sha)) in enumerate(archivos.items()):
        if k % 50 == 0:
            if cancelado and cancelado():
                raise A.Cancelado(tr("Cancelado."))
            if estado:
                estado(k, len(archivos))
        destino = os.path.join(nueva, *rel.split("/"))
        if rel in trae:
            if not os.path.isfile(destino):
                raise A.ErrorDisco(tr("Un archivo de la versión nueva ha desaparecido nada más sacarlo: casi siempre es el antivirus, que lo ha puesto en cuarentena. "
                                      "Añade la carpeta del juego a las excepciones del antivirus y vuelve a intentarlo. ") + A.A_MANO)
            if not _coincide(destino, tam, sha):
                raise NoSirve("El paquete de cambios no coincide con su lista")
            continue
        mio, clase = ruta_instalada(rel, programa), zona(rel)
        if clase in ("voz", "suelta"):
            try:
                bien = os.path.getsize(mio) > 0 or tam == 0
            except OSError:
                bien = False
        elif clase == "mod" and (os.path.exists(mio + gestor_mods.DESACTIVADO) or (os.path.isfile(mio) and not _coincide(mio, tam, sha))):
            cuentas["respetados"] += 1                       # desactivado, o cambiado por ti: el instalador tampoco lo tocaría
            continue
        else:
            bien = _coincide(mio, tam, sha)
        if not bien:
            faltan.append(rel)
        elif clase in ("mod", "reflejada"):
            _copiar(mio, destino)
            if not _coincide(destino, tam, sha):
                raise A.ErrorDisco(tr("Un archivo de la versión nueva no se ha guardado bien en el disco. Vuelve a intentarlo; si se repite, revisa el disco."))
            cuentas["copiados"] += 1
    if faltan:
        if len(faltan) > MAX_SUELTOS:
            raise NoSirve(f"Faltan {len(faltan)} archivos")
        cuentas["sueltos"] = len(faltan)
        cuentas["sueltos_megas"] = round(traer_sueltos(faltan, archivos, nueva, info, abrir, cancelado) / 2 ** 20, 1)
    return cuentas


def espacio(info, programa=None):
    """Los bytes libres que hacen falta: el paquete y lo que trae, lib y data/datos enteros, y la copia de seguridad."""
    programa = programa or A.carpeta_programa()
    p = info.parche
    enteras = A.tamano(os.path.join(programa, "lib")) + A.tamano(os.path.join(programa, "data", "datos"))
    return p.tamano + 2 * p.extraido + enteras + A.tamano_copia(programa) + A.MARGEN_DISCO


def preparar(info, trabajo, programa=None, abrir=None, progreso=None, cancelado=None, estado=None):
    """Descarga el paquete de los cambios y deja la versión nueva lista para el instalador. Devuelve su carpeta.
    Si no se puede, NoSirve (u otro ErrorActualizacion): quien llama descarga la versión completa."""
    programa = programa or A.carpeta_programa()
    abrir = abrir or A.abrir_red
    ruta = A.descargar(info.parche, carpeta=trabajo, progreso=progreso, cancelado=cancelado, abrir=abrir)
    nueva = A.extraer(ruta, os.path.join(trabajo, "nueva"))
    A._quitar(ruta)
    try:
        cuentas = componer(nueva, info, programa, abrir, cancelado, estado)
    except (A.ErrorActualizacion, urllib.error.URLError):
        raise
    except OSError as e:
        raise A.error_de_disco(e, tr("preparar la versión nueva")) from e
    registro.info("actualizar", "Preparada solo con lo que cambia", version=info.version, desde=info.parche.desde,
                  megas=round(info.parche.tamano / 2 ** 20, 1), completa=info.tamano // 2 ** 20, **cuentas)
    return nueva
