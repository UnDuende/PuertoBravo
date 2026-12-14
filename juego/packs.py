"""Packs de sonidos e igualado de volumen.

Todos los sonidos viven en data/sonidos, cada juego de sonidos en su subcarpeta:

    data/sonidos/por_defecto   los de serie; el juego los genera y repone el que falte o se borre
    data/sonidos/realista      un pack
    data/sonidos/mi_pack       otro pack

Un pack es una carpeta con archivos de audio que se llaman igual que los sonidos del juego
(claxon.wav, paso_acera0.ogg...). No hace falta que los traiga todos: los que falten suenan con
el sonido por defecto. Puede llevar un archivo pack.json opcional:

    {"nombre": "Realista", "autor": "...", "licencia": "CC0", "descripcion": "...",
     "igualar": true, "volumenes": {"claxon": 0.8}}

Igualado de volumen: las grabaciones vienen cada una a un volumen distinto. El juego sabe lo fuerte
que suena cada sonido original (data/sonidos/por_defecto/_niveles.json) y, al cargar un sonido cambiado, sea de
un pack o un archivo sustituido a mano en por_defecto, lo lleva a ese mismo nivel. Así un pack no
puede dejar los pasos más fuertes que los disparos ni una baliza inaudible.
Encima de eso, el jugador puede subir o bajar cada sonido desde Opciones (cfg["vol_sonidos"]).

Packs normales y extendidos (1.8.3). Un pack normal trae sonidos del juego con su mismo nombre. Un pack extendido trae
además sonidos que el juego usa solo si el pack los tiene, y el juego lo detecta al elegirlo:

    <sonido>_lejos.flac      el mismo sonido oído de lejos (disparo_pistola_lejos, explosion_lejos...): suena en vez
                             del normal a partir de la distancia que se elija en Opciones
    <sonido>_interior.flac   el mismo sonido oído desde dentro de un local, a través del muro y la ventana
    pitido_oidos_N.flac      pitidos de oídos (N = 1, 2...): uno al azar tras un estallido muy cercano
    tomas/<sonido>/*.flac    variaciones de un sonido: el juego alterna entre ellas (esto vale también en un pack normal)

<sonido> tiene que ser un sonido del juego; cualquier sonido que tenga su versión lejana o interior en el pack la usa.
"""
import re
import json
import os

import numpy as np

from . import cifrado, registro, rutas, sintesis
from .i18n import tr

SR = sintesis.SR
VENTANA = int(0.3 * SR)
AJUSTE_MIN, AJUSTE_MAX = 0.3, 2.0


def nivel(d):
    """Lo fuerte que suena: la media cuadrática del tramo de 0,3 segundos más intenso.

    Medir solo el tramo más fuerte hace que un disparo con mucha cola o una grabación con silencio
    alrededor no salgan perjudicados frente a un sonido compacto.
    """
    d = np.asarray(d, dtype=np.float64)
    if d.ndim > 1:
        d = d.mean(axis=1)
    n = len(d)
    if n == 0:
        return 0.0
    if n <= VENTANA:
        return float(np.sqrt(np.mean(d * d)))
    c = np.concatenate(([0.0], np.cumsum(d * d)))
    salto = VENTANA // 4
    sumas = c[VENTANA::salto] - c[:-VENTANA:salto]
    return float(np.sqrt(max(0.0, sumas.max()) / VENTANA))


def pico(d):
    return float(np.max(np.abs(d))) if len(d) else 0.0


def igualar(d, ref):
    """Devuelve el sonido llevado al nivel de referencia, sin dejar que sature."""
    nv = nivel(d)
    if nv < 1e-6 or not ref or ref[0] < 1e-6:
        return d
    g = ref[0] / nv
    p = pico(d) * g
    if p > 0.98:
        g *= 0.98 / p
    return (d * g).astype(np.float32)


def referencias(carpeta, originales=None):
    """Nivel y pico de cada sonido original. Se calcula una vez y se guarda en _niveles.json."""
    datos = _leer(carpeta, "_niveles")
    if datos and datos.get("version") == sintesis.VERSION_CACHE and datos.get("niveles"):
        return datos["niveles"]
    originales = originales or sintesis.generar()
    niveles = {k: [round(nivel(v), 6), round(pico(v), 6)] for k, v in originales.items()}
    try:
        cifrado.escribir_json(os.path.join(carpeta, "_niveles" + (rutas.EXT_DATOS if cifrado.COMPILADO else ".json")), {"version": sintesis.VERSION_CACHE, "niveles": niveles})
    except OSError:
        pass
    return niveles


def carpeta_packs():
    rutas.carpeta_sonidos()
    return rutas.PACKS


def carpeta_defecto():
    return rutas.carpeta_sonidos()


def _leer(carpeta, base):
    """Lee carpeta/base.json o carpeta/base.pbd (la forma protegida del juego compilado). None si no hay o no vale."""
    for ext in (".json", rutas.EXT_DATOS):
        ruta = os.path.join(carpeta, base + ext)
        if os.path.exists(ruta):
            try:
                d = cifrado.leer_json(ruta)
                return d if isinstance(d, dict) else None
            except (OSError, ValueError):
                continue
    return None


def _meta(ruta):
    return _leer(ruta, "pack") or {}


def _archivos(ruta):
    return sintesis.archivos_de(ruta)


def listar():
    """Packs instalados: lista de dicts con id, nombre, descripcion y número de sonidos."""
    out = []
    base = carpeta_packs()
    for d in sorted(os.listdir(base)):
        ruta = os.path.join(base, d)
        if not os.path.isdir(ruta) or d == rutas.POR_DEFECTO:
            continue
        n = len(_archivos(ruta))
        if n:
            m = _meta(ruta)
            c = clase(ruta)
            _CLASES[d] = c["tipo"] == "extendido"
            out.append({"id": d, "nombre": tr(str(m.get("nombre") or d.replace("_", " "))), "descripcion": tr(str(m.get("descripcion") or "")),
                        "n": n - c["lejos"] - c["interior"] - c["pitidos"], "clase": c})
    return out


SUFIJOS_EXTENDIDOS = ("_lejos", "_interior")
_PITIDO = re.compile(r"pitido_oidos_\d+$")


def sonidos_del_juego():
    """Los nombres de los sonidos del juego (los de serie), para saber qué es extendido en un pack."""
    return set(referencias(carpeta_defecto()))


def extra(nombre, juego):
    """Qué clase de sonido extendido es ese nombre: "lejos", "interior", "pitido" o None si no lo es."""
    if _PITIDO.match(nombre):
        return "pitido"
    for suf in SUFIJOS_EXTENDIDOS:
        if nombre.endswith(suf) and nombre[:-len(suf)] in juego:
            return suf[1:]
    return None


def clase(ruta, juego=None):
    """Qué clase de pack es la carpeta: {"tipo": "normal" o "extendido", "lejos", "interior", "pitidos", "tomas"},
    contando lo que trae. Es extendido si trae algún sonido extendido (lejano, interior o pitido de oídos)."""
    juego = sonidos_del_juego() if juego is None else juego
    out = {"lejos": 0, "interior": 0, "pitido": 0, "tomas": 0}
    if ruta and os.path.isdir(ruta):
        for nombre in _archivos(ruta):
            k = extra(nombre, juego) if nombre not in juego else None
            if k:
                out[k] += 1
        t = os.path.join(ruta, "tomas")
        if os.path.isdir(t):
            out["tomas"] = sum(1 for d in os.listdir(t) if os.path.isdir(os.path.join(t, d)))
    out["pitidos"] = out.pop("pitido")
    out["tipo"] = "extendido" if out["lejos"] or out["interior"] or out["pitidos"] else "normal"
    return out


_CLASES = {}


def es_extendido(pack):
    """¿El pack elegido (su id) es extendido? Para mostrar sus opciones solo con él (opciones_dep)."""
    if not pack or pack == rutas.POR_DEFECTO:
        return False
    if pack not in _CLASES:
        _CLASES[pack] = clase(os.path.join(carpeta_packs(), pack))["tipo"] == "extendido"
    return _CLASES[pack]


def clase_txt(c):
    """La clase del pack dicha en una frase: «pack extendido: 26 sonidos lejanos, 13 desde dentro...»."""
    if c["tipo"] != "extendido":
        return tr("pack normal") + (tr(", con variaciones de {n} sonidos").format(n=c["tomas"]) if c["tomas"] else "")
    partes = []
    if c["lejos"]:
        partes.append(tr("{n} sonidos oídos de lejos").format(n=c["lejos"]))
    if c["interior"]:
        partes.append(tr("{n} oídos desde dentro de un local").format(n=c["interior"]))
    if c["pitidos"]:
        partes.append(tr("{n} pitidos de oídos").format(n=c["pitidos"]))
    if c["tomas"]:
        partes.append(tr("variaciones de {n} sonidos").format(n=c["tomas"]))
    return tr("pack extendido: {lista}").format(lista=", ".join(partes))


def muestra(pack, nombre, cfg):
    """Un sonido tal como suena en otro pack, sin cambiar el que usas: para Aprender los sonidos (1.8.4, foro 861).
    Devuelve (datos, del_pack): el del pack, al nivel del de serie si el pack se iguala y con tu ajuste de volumen de ese
    sonido; o (None, False) si el pack no lo trae, y entonces suena el de serie. Vale también para sus sonidos extendidos."""
    if not pack or pack == rutas.POR_DEFECTO:
        return None, False
    ruta = os.path.join(carpeta_packs(), pack)
    archivo = _archivos(ruta).get(nombre) if os.path.isdir(ruta) else None
    if not archivo:
        return None, False
    fondo = sintesis.es_fondo(nombre)
    try:
        d = sintesis.leer_audio(archivo, mono=not fondo, maximo=sintesis.MAX_FONDO if fondo else sintesis.MAX_EFECTO)
    except Exception:
        return None, False
    if len(d) <= 8:
        return None, False
    m = _meta(ruta)
    k = extra(nombre, sonidos_del_juego())
    base = nombre[:-len(k) - 1] if k in ("lejos", "interior") else nombre
    if cfg["igualar_volumen"] and m.get("igualar", True) and k != "pitido":
        ref = referencias(carpeta_defecto()).get(base)
        if ref:
            d = igualar(d, ref)
    vol = m.get("volumenes") if isinstance(m.get("volumenes"), dict) else {}
    try:
        d = d * float(vol.get(nombre, 1.0))
    except (TypeError, ValueError):
        pass
    f = cfg["vol_sonidos"].get(nombre)
    if isinstance(f, (int, float)):
        d = d * max(AJUSTE_MIN, min(AJUSTE_MAX, float(f)))
    return d.astype(np.float32), True


def muestra_de_serie(nombre, cfg):
    """Un sonido tal como es de serie, con tu ajuste de volumen: el que suena en Aprender los sonidos con «los de serie»
    elegidos, o cuando el pack que escuchas no lo trae. None si no está."""
    archivo = _archivos(carpeta_defecto()).get(nombre)
    if not archivo:
        return None
    fondo = sintesis.es_fondo(nombre)
    try:
        d = sintesis.leer_audio(archivo, mono=not fondo, maximo=sintesis.MAX_FONDO if fondo else sintesis.MAX_EFECTO)
    except Exception:
        return None
    if len(d) <= 8:
        return None
    f = cfg["vol_sonidos"].get(nombre)
    if isinstance(f, (int, float)):
        d = d * max(AJUSTE_MIN, min(AJUSTE_MAX, float(f)))
    return d.astype(np.float32)


def instalado(pack):
    """¿Está instalado ese pack (su carpeta, con algún sonido)? Los de serie ("") no cuentan como pack."""
    if not pack or pack == rutas.POR_DEFECTO:
        return False
    ruta = os.path.join(carpeta_packs(), pack)
    return os.path.isdir(ruta) and bool(_archivos(ruta))


def extendidos_de(pack):
    """Los sonidos extendidos que trae un pack: [(nombre, clase, sonido base o None)], los lejanos, los de dentro y los
    pitidos, en ese orden y cada clase por orden alfabético. Vacía con un pack normal o con los de serie."""
    if not pack or pack == rutas.POR_DEFECTO:
        return []
    ruta = os.path.join(carpeta_packs(), pack)
    if not os.path.isdir(ruta):
        return []
    juego = sonidos_del_juego()
    r = []
    for nombre in _archivos(ruta):
        k = extra(nombre, juego) if nombre not in juego else None
        if k:
            r.append((nombre, k, nombre[:-len(k) - 1] if k != "pitido" else None))
    orden = {"lejos": 0, "interior": 1, "pitido": 2}
    return sorted(r, key=lambda x: (orden[x[1]], x[0]))


def _lector(archivo, ref, vol_pack, vol_jugador):
    """La función que lee un ambiente largo cuando hace falta, con los mismos ajustes que si se cargara al arrancar."""
    def leer():
        d = sintesis.leer_audio(archivo, mono=False, maximo=sintesis.MAX_FONDO)
        if ref is not None:
            d = igualar(d, ref)
        try:
            d = d * float(vol_pack)
        except (TypeError, ValueError):
            pass
        if isinstance(vol_jugador, (int, float)):
            d = d * max(AJUSTE_MIN, min(AJUSTE_MAX, float(vol_jugador)))
        return d
    return leer


def _diferible(nombre, archivo):
    """¿Es un ambiente largo, de los que se cargan cuando suenan?"""
    try:
        return sintesis.es_fondo(nombre) and os.path.getsize(archivo) > 200000
    except OSError:
        return False


ESTEREO = "@estereo"           # la copia en estéreo de un sonido de los menús o de un aviso: nombre + ESTEREO (issue 207)


def _cargar_estereo(mez, cfg, S, archivos_pack, de_serie):
    """Los sonidos de los menús y de los avisos no se colocan en el mundo: si su archivo es estéreo, se guarda también así,
    al mismo nivel que la copia en mono, y suena en estéreo cuando se pide sin sitio (audio.sonar). Los que se colocan
    siguen en mono, que es lo que necesita el juego para ponerlos a la izquierda o a la derecha. Devuelve cuántos."""
    from .catalogo_sonidos import es_de_interfaz
    for k in [k for k in mez.sonidos if isinstance(k, str) and k.endswith(ESTEREO)]:
        mez.sonidos.pop(k, None)
    if not cfg["sonido_interfaz_estereo"]:
        return 0
    n = 0
    for nombre, mono in S.items():
        archivo = archivos_pack.get(nombre) or de_serie.get(nombre)
        if not archivo or not es_de_interfaz(nombre):
            continue
        try:
            d = sintesis.leer_audio(archivo, mono=False, maximo=sintesis.MAX_EFECTO)
        except Exception as e:
            registro.aviso("sonido", "No se pudo leer en estéreo " + nombre + ": " + str(e))
            continue
        if d.ndim != 2 or len(d) <= 8:
            continue
        a, b = nivel(mono), nivel(d)
        if b > 1e-6:
            d = d * (a / b)                                  # al nivel de la copia en mono, con el pack y tus ajustes
        mez.registrar(nombre + ESTEREO, d.astype(np.float32))
        n += 1
    return n


def cargar(mez, cfg):
    """Carga los sonidos del juego, el pack elegido encima y los ajustes del jugador.

    Devuelve un dict con lo que ha hecho: {"pack": id o "", "del_pack": n, "igualados": n}.
    """
    carpeta = carpeta_defecto()
    pack = cfg["pack_sonidos"]
    ruta = os.path.join(carpeta_packs(), pack) if pack else ""
    con_pack = bool(pack and pack != rutas.POR_DEFECTO and os.path.isdir(ruta))
    archivos_pack = _archivos(ruta) if con_pack else {}
    de_serie = sintesis.archivos_de(carpeta)
    # Lo que el pack sustituye no se lee de serie para tirarlo al momento (salvo los ambientes largos, que se cargan
    # cuando suenan y mientras tanto suena el de serie). Y lo que se va a volver a cargar se suelta antes: así no
    # están en memoria a la vez los sonidos de dos packs (1.8.4, foro: equipos modestos).
    saltar = {n for n, a in archivos_pack.items() if n in de_serie and not _diferible(n, a)}
    for n in set(de_serie) | set(archivos_pack):
        if n not in mez.diferidos:
            mez.sonidos.pop(n, None)
    mez._var.clear()
    S = sintesis.cargar(mez, carpeta, saltar=saltar)
    hacer = bool(cfg["igualar_volumen"])
    refs = referencias(carpeta) if hacer else {}
    info = {"pack": "", "del_pack": 0, "igualados": 0, "clase": {"tipo": "normal", "lejos": 0, "interior": 0, "pitidos": 0, "tomas": 0}}
    diferidos = {}
    extendido = {"lejos": set(), "interior": set(), "pitidos": []}          # lo que el pack trae de más (1.8.3)
    mez.extendido = extendido
    if hacer:
        for nombre, d in list(S.items()):
            ref = refs.get(nombre)
            if ref and ref[0] > 1e-6:
                r = nivel(d) / ref[0]
                if r < 0.8 or r > 1.25:               # más de dos decibelios de diferencia: es un sonido cambiado
                    S[nombre] = igualar(d, ref)
                    info["igualados"] += 1
    if con_pack:
        sintesis.limpiar_formato_anterior(ruta)               # los WAV de una versión anterior que ya están en FLAC
        m = _meta(ruta)
        vol = m.get("volumenes") if isinstance(m.get("volumenes"), dict) else {}
        archivos_pack = _archivos(ruta)
        juego = set(S) | saltar
        for nombre, archivo in list(archivos_pack.items()):
            k = extra(nombre, juego) if nombre not in juego else None
            if not k:
                continue                                    # un sonido del juego, o uno nuevo para un mod: como siempre
            archivos_pack.pop(nombre)
            try:
                d = sintesis.leer_audio(archivo, mono=True, maximo=sintesis.MAX_EFECTO)
            except Exception:
                continue
            if len(d) <= 8:
                continue
            base = nombre[:-len(k) - 1] if k != "pitido" else None
            if base and hacer and m.get("igualar", True) and base in refs:
                d = igualar(d, refs[base])                  # al nivel del normal: la distancia y el muro ya los pone el juego
            try:
                d = d * float(vol.get(nombre, 1.0))
            except (TypeError, ValueError):
                pass
            mez.registrar(nombre, d)
            if k == "pitido":
                extendido["pitidos"].append(nombre)
            else:
                extendido[k].add(base)
        c = info["clase"]
        c["lejos"], c["interior"], c["pitidos"] = len(extendido["lejos"]), len(extendido["interior"]), len(extendido["pitidos"])
        c["tipo"] = "extendido" if c["lejos"] or c["interior"] or c["pitidos"] else "normal"
        if os.path.isdir(os.path.join(ruta, "tomas")):
            c["tomas"] = sum(1 for x in os.listdir(os.path.join(ruta, "tomas")) if os.path.isdir(os.path.join(ruta, "tomas", x)))
        _CLASES[pack] = c["tipo"] == "extendido"
        for nombre, archivo in archivos_pack.items():
            fondo = sintesis.es_fondo(nombre)
            if _diferible(nombre, archivo) and nombre in S:
                # Un ambiente largo: no se carga hasta que suene. Once a la vez son unos doscientos megas de memoria.
                diferidos[nombre] = _lector(archivo, refs.get(nombre) if hacer and m.get("igualar", True) else None,
                                            vol.get(nombre, 1.0), cfg["vol_sonidos"].get(nombre))
                info["del_pack"] += 1
                continue
            try:
                d = sintesis.leer_audio(archivo, mono=not fondo, maximo=sintesis.MAX_FONDO if fondo else sintesis.MAX_EFECTO)
            except Exception:
                continue
            if len(d) <= 8:
                continue
            if hacer and m.get("igualar", True) and nombre in refs:
                d = igualar(d, refs[nombre])
                info["igualados"] += 1
            try:
                d = d * float(vol.get(nombre, 1.0))
            except (TypeError, ValueError):
                pass
            S[nombre] = d
            info["del_pack"] += 1
        info["pack"] = pack
    info["de_mods"] = 0
    if os.path.isdir(rutas.SONIDOS_MODS):                        # los sonidos propios de los mods: nombres nuevos, nunca los del juego
        for nombre, archivo in _archivos(rutas.SONIDOS_MODS).items():
            if nombre in S:
                continue
            try:
                d = sintesis.leer_audio(archivo, mono=True, maximo=sintesis.MAX_EFECTO)
            except Exception:
                continue
            if len(d) > 8:
                S[nombre] = d
                info["de_mods"] += 1
    for nombre, f in cfg["vol_sonidos"].items():
        if nombre in S and isinstance(f, (int, float)):
            S[nombre] = S[nombre] * max(AJUSTE_MIN, min(AJUSTE_MAX, float(f)))
    for k, v in S.items():
        mez.registrar(k, v)
    info["estereo"] = _cargar_estereo(mez, cfg, S, archivos_pack if con_pack else {}, de_serie)
    for key in [key for key in mez._var if key[0] in mez.datos_tomas]:
        mez._var.pop(key)
    mez.datos_tomas.clear()
    mez.tomas.clear()
    mez.ultima_toma.clear()
    from .acustica import protegido
    for nombre in S:
        if protegido(nombre):                           # una señal de orientación suena siempre igual: sin tomas alternas
            continue
        origen = ruta if nombre in archivos_pack else carpeta
        directorio = os.path.join(origen, "tomas", nombre)
        if not os.path.isdir(directorio):
            continue
        opciones = [nombre]
        for toma, archivo in sorted(_archivos(directorio).items()):
            try:
                d = sintesis.leer_audio(archivo, mono=True, maximo=sintesis.MAX_EFECTO)
            except Exception:
                continue
            if len(d) > 8:
                clave = (nombre, toma)
                mez.registrar(clave, igualar(d, [nivel(S[nombre])]))
                opciones.append(clave)
        if len(opciones) > 1:
            mez.tomas[nombre] = opciones
    mez.diferidos.clear()
    mez._dif_estado.clear()
    for k, leer in diferidos.items():
        mez.diferir(k, leer)
    info["bajo_demanda"] = len(diferidos)
    return info


def ajustar(mez, cfg, nombre, delta):
    """Sube o baja un sonido concreto un diez por ciento. Devuelve el ajuste nuevo."""
    viejo = factor(cfg, nombre)
    nuevo = round(max(AJUSTE_MIN, min(AJUSTE_MAX, viejo + 0.1 * delta)), 1)
    if nuevo != viejo and nombre in mez.sonidos:
        mez.registrar(nombre, mez.sonidos[nombre] * (nuevo / viejo))
        if nombre + ESTEREO in mez.sonidos:                  # su copia en estéreo, igual (issue 207)
            mez.registrar(nombre + ESTEREO, mez.sonidos[nombre + ESTEREO] * (nuevo / viejo))
        for clave in mez.tomas.get(nombre, [])[1:]:
            mez.registrar(clave, mez.datos_tomas[clave] * (nuevo / viejo))
        if abs(nuevo - 1.0) < 0.01:
            cfg["vol_sonidos"].pop(nombre, None)
        else:
            cfg["vol_sonidos"][nombre] = nuevo
    return nuevo


def factor(cfg, nombre):
    """El ajuste del jugador que de verdad se aplica a un sonido: 1.0 si no lo ha tocado o si lo guardado no es un número."""
    f = cfg["vol_sonidos"].get(nombre, 1.0)
    if isinstance(f, bool) or not isinstance(f, (int, float)):
        return 1.0
    return max(AJUSTE_MIN, min(AJUSTE_MAX, float(f)))


def cambiado(cfg, nombre):
    return abs(factor(cfg, nombre) - 1.0) >= 0.01


def restablecer(mez, cfg, nombres):
    """Devuelve a su volumen de serie los sonidos dados. Devuelve (cuántos estaban cambiados, si hay que recargar los sonidos):
    un ambiente largo que todavía no se ha cargado lleva el ajuste dentro, y solo se le quita volviendo a cargar."""
    n, recargar = 0, False
    for nombre in list(nombres):
        f = factor(cfg, nombre)
        if cfg["vol_sonidos"].pop(nombre, None) is None or abs(f - 1.0) < 0.01:
            continue
        n += 1
        if nombre in mez.diferidos or nombre not in mez.sonidos:
            recargar = True
        else:
            mez.registrar(nombre, mez.sonidos[nombre] / f)
            if nombre + ESTEREO in mez.sonidos:
                mez.registrar(nombre + ESTEREO, mez.sonidos[nombre + ESTEREO] / f)
            for clave in mez.tomas.get(nombre, [])[1:]:
                mez.registrar(clave, mez.datos_tomas[clave] / f)
    return n, recargar
