"""Los paquetes con solo lo que cambia de una versión a otra (juego/actualizacion_cambios.py explica cómo los usa el juego).

    .venv\\Scripts\\python.exe herramientas\\paquete_cambios.py ruta\\anterior.zip ruta\\nuevo.zip salida.zip

No hace falta llamarlo a mano: herramientas\\publicar.py crea solo un paquete desde cada una de las últimas versiones cuyo ZIP
completo siga en la carpeta del servidor, los firma dentro de version.json y los copia. No borres de allí los ZIP de las
versiones recientes: sin el de una versión, quien la tenga descargará el juego entero.
"""
import hashlib
import json
import os
import re
import sys
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from juego import actualizacion_cambios as C, actualizador as A          # noqa: E402

PRIMERA = "1.8.9"                  # la primera versión que sabe actualizarse así: desde las de antes no tiene sentido
CUANTAS = 5                        # desde cuántas versiones anteriores se hace paquete
PARTE_MAXIMA = 0.6                 # si el paquete ocupa más de esta parte del completo, no se hace
PREFIJO = "Cambios_PuertoBravo"    # no empieza como el completo, para que nadie lo descargue a mano creyendo que es el juego


def nombre(desde, a):
    return f"{PREFIJO}_de_{desde}_a_{a}.zip"


def huellas(ruta_zip):
    """{ruta: (tamaño, sha256)} de los archivos de un ZIP de versión."""
    r = {}
    with zipfile.ZipFile(ruta_zip) as z:
        for m in z.infolist():
            if m.is_dir():
                continue
            h = hashlib.sha256()
            with z.open(m) as f:
                for b in iter(lambda: f.read(1 << 20), b""):
                    h.update(b)
            r[m.filename] = (m.file_size, h.hexdigest())
    return r


def crear(anterior, nuevo, salida, desde, a, huellas_nuevo=None):
    """Crea el paquete. Devuelve (archivos que lleva, bytes que ocupan ya extraídos)."""
    antes, ahora = huellas(anterior), huellas_nuevo or huellas(nuevo)
    trae = [r for r, h in ahora.items() if antes.get(r) != h or r == A.EJECUTABLE]
    lista = {"desde": desde, "a": a, "archivos": {r: list(h) for r, h in ahora.items()}, "trae": trae}
    # Las voces: el juego, al abrirse, quita de cada historia las que no vengan en el puente. Como aquí solo van las nuevas,
    # viajan la lista de todas (la misma que escribe juego/voces.py) y las carpetas, aunque vayan vacías.
    voces = {}
    for r in ahora:
        if r.startswith(C.PUENTE):
            carpeta, _, n = r[len(C.PUENTE):].rpartition("/")
            voces.setdefault(carpeta.replace("/", "\\").lower() or ".", []).append(n.lower())
    carpetas = sorted({r.rpartition("/")[0] + "/" for r in ahora if r.startswith(C.PUENTE)})
    parcial = salida + ".parcial"
    with zipfile.ZipFile(nuevo) as zn, zipfile.ZipFile(parcial, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zp:
        for r in trae:
            i = zn.getinfo(r)
            zp.writestr(i, zn.read(i), compress_type=i.compress_type)
        zp.writestr(C.LISTA, json.dumps(lista, ensure_ascii=False, separators=(",", ":")))
        if voces:
            zp.writestr(C.PUENTE + "_lista.json", json.dumps({k: sorted(v) for k, v in voces.items()}, ensure_ascii=False))
            for c in carpetas:
                zp.writestr(zipfile.ZipInfo(c), b"")
    os.replace(parcial, salida)
    return len(trae), sum(ahora[r][0] for r in trae)


def anteriores(carpetas, version, cuantas=CUANTAS):
    """[(versión, ZIP completo)] de las versiones anteriores que saben usar un paquete, de la más nueva a la más vieja."""
    r = {}
    for carpeta in carpetas:
        for n in sorted(os.listdir(carpeta)) if carpeta and os.path.isdir(carpeta) else ():
            m = re.fullmatch(A.NOMBRE_APP + r"_v([0-9]+(?:\.[0-9]+)+)\.zip", n)
            if m and A.clave_version(PRIMERA) <= A.clave_version(m.group(1)) < A.clave_version(version):
                r.setdefault(m.group(1), os.path.join(carpeta, n))
    return sorted(r.items(), key=lambda x: A.clave_version(x[0]), reverse=True)[:cuantas]


def crear_todos(ruta_zip, version, carpetas, salida, url_base, url_github=""):
    """Los paquetes desde las versiones anteriores. Devuelve lo que va en «parches» de version.json."""
    for n in os.listdir(salida):                              # los de otra publicación
        if n.startswith(PREFIJO):
            os.remove(os.path.join(salida, n))
    viejos = anteriores(carpetas, version)
    if not viejos:
        return []
    ahora, completo, parches = huellas(ruta_zip), os.path.getsize(ruta_zip), []
    for desde, viejo in viejos:
        n = nombre(desde, version)
        ruta = os.path.join(salida, n)
        lleva, extraido = crear(viejo, ruta_zip, ruta, desde, version, ahora)
        tam = os.path.getsize(ruta)
        if tam > completo * PARTE_MAXIMA:
            os.remove(ruta)
            print(f"Desde la {desde} cambia casi todo: sin paquete de cambios.")
            continue
        print(f"Paquete de cambios desde la {desde}: {lleva} de {len(ahora)} archivos, {tam / 2 ** 20:.0f} MB en lugar de {completo / 2 ** 20:.0f}.")
        parches.append({"desde": desde, "file": n, "sha256": A.sha256_de(ruta), "size": tam, "extraido": extraido,
                        "url": url_base + n, "espejos": {"github": url_github + n} if url_github else {}})
    return parches


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)
    v = [re.search(r"_v([0-9.]+)\.zip$", x).group(1) for x in sys.argv[1:3]]
    print(crear(*sys.argv[1:4], *v))
