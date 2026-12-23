"""Actualizar descargando solo lo que cambia (1.8.9): el paquete que crea herramientas/paquete_cambios.py y lo que hace el
juego con él (juego/actualizacion_cambios.py). La vara de medir es siempre la misma: tras el instalador de verdad, la carpeta
del juego tiene que quedar igual, archivo a archivo, que si se hubiera descargado la versión completa. Nunca sale a internet."""
import base64
import hashlib
import io
import json
import os
import re
import shutil
import urllib.error
import zipfile

import pytest

from herramientas import paquete_cambios as PC, publicar
from juego import actualizacion_cambios as C, actualizador as A, config, ed25519, rutas, voces
from juego.menus import Menu
from pruebas.test_171_actualizar_servidor import _arbol, _correr_instalador, _leer, _sin_programas_del_juego, _todo
from pruebas.test_actualizador import PUBLICA, SEMILLA, _elegir

V1, V2 = "98.0.0", "99.0.0"
BASE = "https://servidor.example/PuertoBravo/"
P = "data/datos/voces_puente/"


def _azar(semilla, n):
    """Datos que no se comprimen, siempre los mismos: así los tamaños de los ZIP se parecen a los de verdad."""
    return b"".join(hashlib.sha256(f"{semilla}-{k}".encode()).digest() for k in range(n // 32 + 1))[:n]


def _version_1():
    return {
        "PuertoBravo.exe": b"MZ juego 1", "EditorMods.exe": b"MZ editor", "PuertoBravoServidor.exe": b"MZ servidor", "LEEME.txt": "Versión 98.0.0".encode(),
        "python315.dll": _azar("dll", 3000), "lib/juego/app.pyc": b"app 1", "lib/juego/viejo.pyc": b"modulo que se quita", "lib/numpy/nucleo.pyd": _azar("numpy", 9000),
        "lib_antiguo/numpy/nucleo.pyd": _azar("antigua", 5000), "servidor/LEEME.txt": b"leeme", "servidor/otros_sistemas/arrancar.sh": b"sh 1",
        "data/datos/ciudad.pbd": b"ciudad 1", "data/datos/quitado.pbd": b"dato que se quita", "data/datos/igual.pbd": _azar("datos", 4000),
        P + "loba_es/loba_1.ogg": b"voz 1", P + "loba_es/loba_2.ogg": b"voz 2", P + "loba_es/loba_3.ogg": b"voz que se quita", P + "faro_en/faro_1.ogg": b"voice 1",
        "data/sonidos/por_defecto/paso.flac": b"paso 1", "data/sonidos/por_defecto/grande.flac": _azar("grande", 200000), "data/musica/menu/tema.ogg": b"tema 1",
        "data/musica/menu/fijo.ogg": _azar("fijo", 60000), "data/radio/bravo.mp3": _azar("radio", 60000), "data/phonon/model.q8.gguf": _azar("phonon", 300000),
        "data/idiomas/en.json": b"{en 1}", "data/idiomas/pl.json": b"{pl}", "data/docs/manual_es.html": b"manual 1",
        "data/mods/igual.pbm": b"mod igual", "data/mods/cambia.pbm": b"mod 1", "data/vacio.txt": b""}


def _version_2():
    v = _version_1()
    for quitado in ("lib/juego/viejo.pyc", "data/datos/quitado.pbd", P + "loba_es/loba_3.ogg"):
        del v[quitado]
    v.update({
        "PuertoBravo.exe": b"MZ juego 2", "LEEME.txt": "Versión 99.0.0".encode(), "lib/juego/app.pyc": b"app 2", "lib/juego/nuevo ñ.pyc": b"modulo nuevo",
        "data/datos/ciudad.pbd": b"ciudad 2", P + "loba_es/loba_2.ogg": b"voz 2 regrabada", P + "loba_es/loba_4.ogg": b"voz nueva", P + "isla_es/isla_1.ogg": b"historia nueva",
        "data/sonidos/por_defecto/paso.flac": b"paso 2", "data/sonidos/por_defecto/estreno.flac": b"sonido nuevo", "data/musica/menu/tema.ogg": b"tema 2",
        "data/idiomas/en.json": b"{en 2}", "data/docs/manual_es.html": b"manual 2", "data/mods/cambia.pbm": b"mod 2", "data/mods/nuevo.pbm": b"mod nuevo"})
    return v


def _hacer_zip(ruta, archivos):
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in archivos.items():
            z.writestr(n, d)


class _Respuesta(io.BytesIO):
    status = 200


class Red:
    """Un servidor de mentira que da trozos (Range), como el de verdad, y al que se le pueden provocar averías."""

    def __init__(self, archivos):
        self.archivos, self.pedidas, self.averia, self.sin_trozos = dict(archivos), [], None, False

    def __call__(self, url, tiempo=0, desde=0, hasta=None):
        A.comprobar_url(url)
        nombre = url.rsplit("/", 1)[1]
        self.pedidas.append((nombre, desde, hasta))
        if self.averia:
            r = self.averia(nombre, desde, hasta)
            if r is not None:
                if isinstance(r, Exception):
                    raise r
                return r
        if nombre not in self.archivos:
            raise urllib.error.HTTPError(url, 404, "no está", None, None)
        datos = self.archivos[nombre]
        if (desde or hasta is not None) and not self.sin_trozos:
            r = _Respuesta(datos[desde:None if hasta is None else hasta + 1])
            r.status = 206
            r.headers = {"Content-Range": f"bytes {desde}-{(len(datos) if hasta is None else min(hasta + 1, len(datos))) - 1}/{len(datos)}"}
            return r
        r = _Respuesta(datos)
        r.headers = {}
        return r

    def bajado(self, nombre):
        """Las peticiones del archivo entero (no de un trozo suelto)."""
        return [p for p in self.pedidas if p[0] == nombre and p[2] is None]


class Mundo:
    pass


@pytest.fixture
def mundo(tmp_path, monkeypatch):
    m = Mundo()
    m.tmp, m.v1, m.v2 = tmp_path, _version_1(), _version_2()
    m.servidor = tmp_path / "servidor"
    m.servidor.mkdir()
    m.zip1, m.zip2 = (str(m.servidor / f"PuertoBravo_v{v}.zip") for v in (V1, V2))
    _hacer_zip(m.zip1, m.v1)
    _hacer_zip(m.zip2, m.v2)
    monkeypatch.setattr(PC, "PRIMERA", "90.0.0")
    monkeypatch.setattr(C, "TROZO", 4096)
    m.monkeypatch = monkeypatch
    m.publicar = lambda: _publicar(m)
    _publicar(m)
    return m


def _publicar(m, **cambios):
    m.parches = PC.crear_todos(m.zip2, V2, [str(m.servidor)], str(m.servidor), BASE, "https://github.com/x/y/releases/download/v99.0.0/")
    man = {"version": V2, "file": f"PuertoBravo_v{V2}.zip", "sha256": A.sha256_de(m.zip2), "size": os.path.getsize(m.zip2), "url": BASE + f"PuertoBravo_v{V2}.zip",
           "espejos": {}, "parches": m.parches, "novedades": "Cosas."}
    man.update(cambios)
    man[A.CAMPO_FIRMA] = base64.b64encode(ed25519.firmar(SEMILLA, A.serializar_canonico(man))).decode()
    m.manifiesto = man
    m.red = Red({n: (m.servidor / n).read_bytes() for n in os.listdir(m.servidor)})
    m.red.archivos["version.json"] = json.dumps(man).encode()
    m.completo, m.cambios = man["file"], PC.nombre(V1, V2)
    m.info = A.comprobar("personalizada", BASE + "version.json", abrir=m.red, claves=(PUBLICA,), version_actual=V1)
    return m.info


MIO = {"data/partidas/mia.pbs": b"mi partida", "data/config/config.json": b"{}", "data/radio/mi_musica/cancion.mp3": b"mi cancion", "data/voces/propias/yo.ogg": b"mi voz",
       "data/mods/mio.pbm": b"mi mod", "data/musica/menu/la_mia.ogg": b"mi musica", "servidor/servidor.conf": b"puerto = 1", "servidor/datos_servidor/puertobravo.db": b"base"}


def _instalado(m, nombre, cambios=None):
    """La versión 1 ya instalada y usada: con las voces colocadas, el registro de los mods y lo del jugador."""
    programa = m.tmp / nombre / "Puerto Bravo ñ"
    v = {("data/voces/" + r[len(P):]) if r.startswith(P) else r: d for r, d in m.v1.items()}
    _arbol(programa, {**v, **MIO})
    huellas = {n: A._huella(str(programa / "data" / "mods" / n)) for n in ("igual.pbm", "cambia.pbm")}
    (programa / "data" / A.REGISTRO_MODS).write_text(json.dumps(huellas), encoding="utf-8")
    for r, d in (cambios or {}).items():
        ruta = programa.joinpath(*r.split("/"))
        if d is None:
            ruta.unlink()
        elif isinstance(d, str):
            ruta.rename(str(ruta) + d)
        else:
            _arbol(programa, {r: d})
    return programa


def _instalar(m, programa, nueva, conservar=False):
    """El instalador de verdad y, después, lo que hace el juego al abrirse: colocar las voces."""
    bat = A.escribir_instalador(str(nueva), str(programa), pid=999999, version=V2, conservar_musica=conservar)
    _correr_instalador(bat)
    r = A.leer_registro_instalador(A.ruta_registro_instalador(str(programa)))
    assert r["bien"] is True and not r["error"], r
    with m.monkeypatch.context() as mp:
        mp.setattr(rutas, "DATA", str(programa / "data"))
        mp.setattr(voces, "carpeta", lambda: str(programa / "data" / "voces"))
        voces.recoger_puente()
    voces.refrescar()
    shutil.rmtree(programa / "data" / "actualizacion", ignore_errors=True)


def _foto(programa):
    """Todo lo que hay en la carpeta del juego, con su contenido, menos el registro del instalador (lleva horas)."""
    return {r: _leer(programa, r) for r in _todo(programa) if not r.startswith("data/logs/")}


def _por_entero(m, programa, conservar=False):
    trabajo = programa / "data" / "actualizacion"
    ruta = A.descargar(m.info, str(trabajo), abrir=m.red)
    nueva = A.extraer(ruta, str(trabajo / "nueva"))
    os.remove(ruta)
    _instalar(m, programa, nueva, conservar)


def _por_partes(m, programa, conservar=False):
    nueva = C.preparar(m.info, str(programa / "data" / "actualizacion"), programa=str(programa), abrir=m.red)
    _instalar(m, programa, nueva, conservar)


# ------------------------------------------------------------------ el paquete
def test_el_paquete_lleva_lo_nuevo_y_lo_distinto_y_la_lista_de_todo(mundo):
    m = mundo
    with zipfile.ZipFile(m.servidor / m.cambios) as z:
        nombres = {n for n in z.namelist() if not n.endswith("/")}
        lista = json.loads(z.read(C.LISTA))
        voces_ = json.loads(z.read(P + "_lista.json"))
        carpetas = {n for n in z.namelist() if n.endswith("/")}
    distintos = {r for r in m.v2 if m.v1.get(r) != m.v2[r]}
    assert nombres == distintos | {C.LISTA, P + "_lista.json"}
    assert set(lista["archivos"]) == set(m.v2) and set(lista["trae"]) == distintos and (lista["desde"], lista["a"]) == (V1, V2)
    assert all(lista["archivos"][r] == [len(d), hashlib.sha256(d).hexdigest()] for r, d in m.v2.items())
    assert voces_ == {"loba_es": ["loba_1.ogg", "loba_2.ogg", "loba_4.ogg"], "faro_en": ["faro_1.ogg"], "isla_es": ["isla_1.ogg"]}
    assert carpetas == {P + "loba_es/", P + "faro_en/", P + "isla_es/"}
    p = m.info.parche
    assert (p.desde, p.version, p.archivo) == (V1, V2, m.cambios) and p.tamano < m.info.tamano / 10 and p.extraido == sum(len(m.v2[r]) for r in distintos)
    assert p.urls[0] == BASE + m.cambios and p.urls[-1] == "https://github.com/x/y/releases/download/v99.0.0/" + m.cambios


def test_hay_un_paquete_por_cada_version_reciente_y_ninguno_para_las_que_no_saben_usarlo(mundo):
    m = mundo
    for v in ("89.9.9", "91.0.0", "92.0.0", "93.0.0", "94.0.0", "95.0.0", "99.0.1"):
        shutil.copy(m.zip1, m.servidor / f"PuertoBravo_v{v}.zip")
    (m.servidor / "PuertoBravo_v97.0.0_viejo.zip").write_bytes(b"x")
    (m.servidor / (PC.PREFIJO + "_de_80.0.0_a_81.0.0.zip")).write_bytes(b"de otra publicacion")
    m.publicar()
    assert [p["desde"] for p in m.parches] == [V1, "95.0.0", "94.0.0", "93.0.0", "92.0.0"]                      # las cinco últimas, y nunca la misma ni una posterior
    assert sorted(n for n in os.listdir(m.servidor) if n.startswith(PC.PREFIJO)) == sorted(p["file"] for p in m.parches)
    assert PC.anteriores([str(m.servidor)], "91.0.0") == []
    m.monkeypatch.setattr(PC, "PRIMERA", "1.8.9")
    assert not [1 for v, _ in PC.anteriores([str(m.servidor)], V2, 99) if A.clave_version(v) < A.clave_version("1.8.9")]


def test_si_cambia_casi_todo_no_se_hace_paquete(mundo):
    m = mundo
    m.monkeypatch.setattr(PC, "PARTE_MAXIMA", 0.0001)
    m.publicar()
    assert m.parches == [] and m.info.parche is None and not [n for n in os.listdir(m.servidor) if n.startswith(PC.PREFIJO)]


def test_solo_vale_el_paquete_de_tu_version_y_bien_escrito(mundo):
    m = mundo
    def parche(actual=V1, **cambios):
        m.manifiesto["parches"] = [dict(m.parches[0], **cambios)]
        return A._info(m.manifiesto, BASE + "version.json", "personalizada", False, actual).parche
    assert parche() is not None and parche("97.0.0") is None and parche("1.8.8") is None
    for malo in ({"file": "../fuera.zip"}, {"file": "a\\b.zip"}, {"file": "x.exe"}, {"file": ""}, {"sha256": "z" * 64}, {"sha256": "ab"}, {"size": 0}, {"size": True}, {"size": "9"},
                 {"size": A.MAX_DESCARGA + 1}, {"extraido": None}, {"extraido": -4}, {"desde": None}, {"desde": "98.0.0; rm"}):
        assert parche(**malo) is None, malo
    for basura in (None, 5, "x", {}, [None], [[]], ["a"]):
        m.manifiesto["parches"] = basura
        info = A._info(m.manifiesto, BASE + "version.json", "personalizada", False, V1)
        assert info.parche is None and info.version == V2                                                       # la versión completa sigue ahí


def test_la_firma_cubre_los_paquetes_y_un_juego_anterior_no_se_entera(mundo):
    m = mundo
    A.verificar_firma(m.manifiesto, (PUBLICA,))
    otro = json.loads(json.dumps(m.manifiesto))
    otro["parches"][0]["sha256"] = "0" * 64
    with pytest.raises(A.ErrorFirma):
        A.verificar_firma(otro, (PUBLICA,))
    assert len(json.dumps(m.manifiesto)) < A.MAX_MANIFIESTO / 8


# ------------------------------------------------------------------ el resultado, igual que con la versión completa
CASOS = {
    "tal_cual": {},
    "falta_un_sonido": {"data/sonidos/por_defecto/grande.flac": None},
    "faltan_del_programa": {"lib/numpy/nucleo.pyd": None, "python315.dll": None, "data/datos/igual.pbd": None},
    "programa_danado": {"lib/numpy/nucleo.pyd": b"roto", "EditorMods.exe": b"MZ editoR", "data/datos/igual.pbd": b"", "servidor/LEEME.txt": b"tocado"},
    "faltan_voces": {"data/voces/loba_es/loba_1.ogg": None, "data/voces/faro_en/faro_1.ogg": None},
    "sonido_vacio": {"data/musica/menu/fijo.ogg": b""},
    "mod_desactivado": {"data/mods/igual.pbm": ".desactivado", "data/mods/cambia.pbm": ".desactivado"},
    "mods_cambiados_por_mi": {"data/mods/igual.pbm": b"a mi gusto", "data/mods/cambia.pbm": b"tambien a mi gusto"},
    "mod_borrado": {"data/mods/igual.pbm": None, "data/mods/cambia.pbm": None},
    "restos_en_lib_y_datos": {"lib/juego/resto.pyc": b"x", "data/datos/resto.pbd": b"x"},
    "sin_registro_de_mods": {"data/mods_de_serie.json": None},
}


@pytest.mark.parametrize("caso", CASOS)
def test_queda_igual_que_con_la_version_completa(mundo, caso):
    _sin_programas_del_juego()
    m = mundo
    uno, otro = _instalado(m, "a", CASOS[caso]), _instalado(m, "b", CASOS[caso])
    _por_entero(m, uno)
    antes = len(m.red.pedidas)
    _por_partes(m, otro)
    a, b = _foto(uno), _foto(otro)
    assert sorted(a) == sorted(b)
    assert [r for r in a if a[r] != b[r]] == []
    assert not [p for p in m.red.pedidas[antes:] if p[0] == m.completo and p[2] is None]                         # nunca el ZIP completo entero
    assert b["PuertoBravo.exe"] == b"MZ juego 2" and "lib/juego/viejo.pyc" not in b and "data/datos/quitado.pbd" not in b and "data/voces/loba_es/loba_3.ogg" not in b
    assert b["data/voces/loba_es/loba_1.ogg"] == b"voz 1" and b["data/voces/loba_es/loba_2.ogg"] == b"voz 2 regrabada" and b["data/voces/isla_es/isla_1.ogg"] == b"historia nueva"
    assert all(b[r] == d for r, d in MIO.items())
    assert not [r for r in b if C.LISTA in r or r.startswith("data/actualizacion") or "voces_puente" in r]


def test_lo_que_has_cambiado_tu_y_no_cambia_en_la_version_se_queda(mundo):
    """Aquí el resultado es mejor que con la completa: un sonido de serie que cambiaste, o que puso un componente más nuevo,
    no se pisa si la versión nueva trae el mismo de antes. Lo que sí cambia en la versión llega siempre."""
    _sin_programas_del_juego()
    m = mundo
    mio = {"data/sonidos/por_defecto/grande.flac": b"mi sonido", "data/idiomas/pl.json": b"{pl de un componente}", "data/voces/loba_es/loba_1.ogg": b"voz de componente",
           "data/sonidos/por_defecto/paso.flac": b"mi paso"}
    programa = _instalado(m, "a", mio)
    _por_partes(m, programa)
    f = _foto(programa)
    assert all(f[r] == d for r, d in mio.items() if "paso" not in r) and f["data/sonidos/por_defecto/paso.flac"] == b"paso 2"


@pytest.mark.parametrize("conservar", [False, True])
def test_con_la_opcion_de_mi_musica(mundo, conservar):
    _sin_programas_del_juego()
    m = mundo
    uno, otro = (_instalado(m, x, {"data/musica/menu/tema.ogg": b"mi version del tema"}) for x in "ab")
    _por_entero(m, uno, conservar)
    _por_partes(m, otro, conservar)
    assert _foto(uno) == _foto(otro) and _leer(otro, "data/musica/menu/tema.ogg") == (b"mi version del tema" if conservar else b"tema 2")


def test_dos_actualizaciones_seguidas_por_partes(mundo):
    """De la 98 a la 99 y de la 99 a la 100: el registro de los mods y las voces siguen bien a la segunda."""
    _sin_programas_del_juego()
    m = mundo
    uno, otro = _instalado(m, "a"), _instalado(m, "b")
    _por_entero(m, uno)
    _por_partes(m, otro)
    v3 = dict(m.v2)
    v3.update({"PuertoBravo.exe": b"MZ juego 3", "data/mods/igual.pbm": b"mod igual, ahora distinto", P + "loba_es/loba_1.ogg": b"voz 1 regrabada"})
    del v3[P + "loba_es/loba_4.ogg"]
    zip3 = str(m.servidor / "PuertoBravo_v100.0.0.zip")
    _hacer_zip(zip3, v3)
    parches = PC.crear_todos(zip3, "100.0.0", [str(m.servidor)], str(m.servidor), BASE)
    assert [p["desde"] for p in parches] == [V2, V1]
    man = {"version": "100.0.0", "file": "PuertoBravo_v100.0.0.zip", "sha256": A.sha256_de(zip3), "size": os.path.getsize(zip3), "parches": parches}
    m.info = A._info(man, BASE + "version.json", "personalizada", False, V2)
    m.red = Red({n: (m.servidor / n).read_bytes() for n in os.listdir(m.servidor)})
    _por_entero(m, uno)
    _por_partes(m, otro)
    f = _foto(otro)
    assert _foto(uno) == f and f["data/mods/igual.pbm"] == b"mod igual, ahora distinto" and "data/voces/loba_es/loba_4.ogg" not in f
    # y saltándose una: de la 98 a la 100 con su propio paquete
    m.info = A._info(man, BASE + "version.json", "personalizada", False, V1)
    salta = _instalado(m, "c")
    _por_partes(m, salta)
    assert _foto(salta) == f


# ------------------------------------------------------------------ averías: o sale bien, o se descarga entera; nunca a medias
@pytest.fixture
def menu(mundo, robot):
    """El juego entero, desde el menú: instalación de la 98 y la 99 publicada."""
    from juego import menus_actualizar
    m = mundo
    m.app, m.robot, m.programa = robot.app, robot, _instalado(m, "juego")
    m.trabajo = m.programa / "data" / "actualizacion"
    mp = m.monkeypatch
    mp.setattr(A, "carpeta_trabajo", lambda: str(m.trabajo))
    mp.setattr(A, "puede_instalar", lambda: True)
    mp.setattr(A, "carpeta_programa", lambda: str(m.programa))
    mp.setattr(A, "lanzar_instalador", lambda *a, **k: pytest.fail("en las pruebas no se lanza nada"))
    m.app.act_claves = (PUBLICA,)
    m.antes = _foto(m.programa)

    def descargar():
        m.app.act_abrir = m.red
        menus_actualizar.descargar(m.app, m.info)
        robot.frames(3)
        return robot.dicho()
    m.descargar = descargar
    return m


def _lista_para_instalar(m, entera):
    """Lo preparado se instala con el instalador de verdad y queda como la versión completa."""
    assert m.app.activo is False and (m.trabajo / "instalar_actualizacion.bat").is_file()
    assert bool(m.red.bajado(m.completo)) is entera
    assert not [n for n in os.listdir(m.trabajo) if n.endswith((".zip", ".parcial"))]
    _sin_programas_del_juego()
    _instalar(m, m.programa, m.trabajo / "nueva")
    otro = _instalado(m, "patron")
    m.red.averia, m.red.archivos[m.completo] = None, open(m.zip2, "rb").read()
    _por_entero(m, otro)
    assert _foto(m.programa) == _foto(otro)


def test_desde_el_menu_se_dicen_los_megas_del_paquete_y_se_instala(menu):
    from juego import menus_actualizar
    m = menu
    m.info.tamano, m.info.parche.tamano, real = 900 * 2 ** 20, 41 * 2 ** 20, (m.info.tamano, m.info.parche.tamano)
    menus_actualizar.ofrecer(m.app, m.info)
    oferta = m.app.pila[-1]
    o = next(o for o in oferta.opciones if o.texto.startswith("Descargar e instalar"))
    assert "41 megas" in o.texto and "900 megas" in o.ayuda and "Solo se descarga lo que cambia" in o.ayuda
    m.app.cfg["act_descarga"] = "completa"
    menus_actualizar.ofrecer(m.app, m.info)
    o = next(o for o in m.app.pila[-1].opciones if o.texto.startswith("Descargar e instalar"))
    assert "900 megas" in o.texto and "lo que cambia" not in o.ayuda
    m.app.cfg["act_descarga"] = "cambios"
    m.info.tamano, m.info.parche.tamano = real
    dicho = m.descargar()
    assert "Descarga comprobada" in dicho and "versión completa" not in dicho
    _lista_para_instalar(m, entera=False)


def test_con_la_opcion_en_completa_se_descarga_entera(menu):
    m = menu
    m.app.cfg["act_descarga"] = "completa"
    m.descargar()
    assert not m.red.bajado(m.cambios)
    _lista_para_instalar(m, entera=True)


def _zip_cambiado(m, quitar=(), poner=None):
    """El paquete de los cambios, vuelto a hacer con algo mal y con su huella buena: como si se hubiera creado mal."""
    b = io.BytesIO()
    with zipfile.ZipFile(m.servidor / m.cambios) as z, zipfile.ZipFile(b, "w") as s:
        for i in z.infolist():
            if i.filename not in quitar and i.filename not in (poner or {}):
                s.writestr(i.filename, z.read(i))
        for n, d in (poner or {}).items():
            s.writestr(n, d(z) if callable(d) else d)
    datos = b.getvalue()
    m.red.archivos[m.cambios] = datos
    m.info.parche.tamano, m.info.parche.sha256 = len(datos), hashlib.sha256(datos).hexdigest()


def _lista_mala(**cambios):
    def f(z):
        d = json.loads(z.read(C.LISTA))
        for k, v in cambios.items():
            d[k] = v(d[k]) if callable(v) else v
        return json.dumps(d)
    return f


AVERIAS = {
    "no_esta": lambda m: m.red.archivos.pop(m.cambios),
    "sin_conexion_para_el": lambda m: setattr(m.red, "averia", lambda n, d, h: OSError("cortado") if n == m.cambios else None),
    "manipulado": lambda m: m.red.archivos.__setitem__(m.cambios, m.red.archivos[m.cambios][:-1] + b"X"),
    "cortado": lambda m: m.red.archivos.__setitem__(m.cambios, m.red.archivos[m.cambios][:-50]),
    "mas_largo": lambda m: m.red.archivos.__setitem__(m.cambios, m.red.archivos[m.cambios] + b"de mas"),
    "pagina_de_error": lambda m: m.red.archivos.__setitem__(m.cambios, b"<html>vuelve luego</html>"),
    "no_es_un_zip": lambda m: (m.red.archivos.__setitem__(m.cambios, b"no soy un zip"), setattr(m.info.parche, "tamano", 13),
                               setattr(m.info.parche, "sha256", hashlib.sha256(b"no soy un zip").hexdigest())),
    "sin_lista": lambda m: _zip_cambiado(m, quitar=(C.LISTA,)),
    "lista_rota": lambda m: _zip_cambiado(m, poner={C.LISTA: b"{"}),
    "lista_de_otra_version": lambda m: _zip_cambiado(m, poner={C.LISTA: _lista_mala(a="77.0.0")}),
    "lista_desde_otra": lambda m: _zip_cambiado(m, poner={C.LISTA: _lista_mala(desde="77.0.0")}),
    "lista_con_ruta_peligrosa": lambda m: _zip_cambiado(m, poner={C.LISTA: _lista_mala(archivos=lambda x: {**x, "../fuera.txt": [1, "0" * 64]})}),
    "lista_sin_el_juego": lambda m: _zip_cambiado(m, poner={C.LISTA: _lista_mala(trae=[])}),
    "trae_un_archivo_distinto": lambda m: _zip_cambiado(m, poner={"lib/juego/app.pyc": b"app 9"}),
}


@pytest.mark.parametrize("averia", AVERIAS)
def test_si_el_paquete_falla_se_descarga_la_version_completa(menu, averia):
    m = menu
    AVERIAS[averia](m)
    dicho = m.descargar()
    assert "No ha podido ser solo con lo que cambia. Descargo la versión completa" in dicho
    _lista_para_instalar(m, entera=True)


def test_un_corte_a_medias_se_retoma_y_no_hace_falta_la_completa(menu):
    m = menu
    cortes = []

    def averia(nombre, desde, hasta):
        if nombre == m.cambios and len(cortes) < 3:
            cortes.append(desde)
            r = _Respuesta(m.red.archivos[nombre][desde:desde + 400])
            r.status, r.headers = (206 if desde else 200), {"Content-Range": f"bytes {desde}-{desde + 399}/{len(m.red.archivos[nombre])}"} if desde else {}
            return r
    m.red.averia = averia
    assert "versión completa" not in m.descargar() and cortes == [0, 400, 800]
    _lista_para_instalar(m, entera=False)


def _romper_lib(m):
    (m.programa / "lib" / "numpy" / "nucleo.pyd").write_bytes(b"roto")


@pytest.mark.parametrize("averia", ["sin_trozos", "trozo_cortado", "error_al_pedir_trozos", "falta_demasiado", "demasiados_archivos", "trozo_cambiado"])
def test_si_no_se_puede_reparar_lo_danado_se_descarga_la_completa(menu, averia):
    m = menu
    _romper_lib(m)
    if averia == "sin_trozos":
        m.red.sin_trozos = True
    elif averia == "trozo_cortado":
        m.red.averia = lambda n, d, h: _corto(m, d) if n == m.completo and h is not None else None
    elif averia == "error_al_pedir_trozos":
        m.red.averia = lambda n, d, h: OSError("reiniciada") if n == m.completo and h is not None else None
    elif averia == "falta_demasiado":
        (m.programa / "data" / "phonon" / "model.q8.gguf").unlink()
    elif averia == "demasiados_archivos":
        m.monkeypatch.setattr(C, "MAX_SUELTOS", 0)
    else:
        m.red.averia = lambda n, d, h: _otro(m, d, h) if n == m.completo and h is not None else None
    assert "Descargo la versión completa" in m.descargar()
    _lista_para_instalar(m, entera=True)


def _corto(m, d):
    r = _Respuesta(m.red.archivos[m.completo][d:d + 10])
    r.status = 206
    return r


def _otro(m, d, h):
    """Un trozo con un byte cambiado justo dentro del archivo que se pide."""
    datos = bytearray(m.red.archivos[m.completo])
    with zipfile.ZipFile(m.zip2) as z:
        i = z.getinfo("lib/numpy/nucleo.pyd")
        datos[i.header_offset + 30 + len(i.filename) + i.compress_size // 2] ^= 1
    r = _Respuesta(bytes(datos[d:h + 1]))
    r.status = 206
    return r


def test_un_trozo_que_falla_una_vez_se_vuelve_a_pedir(menu):
    m = menu
    _romper_lib(m)
    fallos = []
    m.red.averia = lambda n, d, h: fallos.append(1) or OSError("un corte") if n == m.completo and h is not None and not fallos else None
    assert "versión completa" not in m.descargar() and fallos
    _lista_para_instalar(m, entera=False)


def test_un_fallo_que_nadie_esperaba_tampoco_deja_sin_actualizar(menu):
    m = menu
    m.monkeypatch.setattr(C, "leer_lista", lambda *a: 1 / 0)
    assert "Descargo la versión completa" in m.descargar()
    _lista_para_instalar(m, entera=True)


@pytest.mark.parametrize("cuando", ["descargando", "comprobando", "reparando"])
def test_cancelar_no_descarga_la_completa_ni_deja_restos(menu, cuando):
    m = menu
    real = C.componer if cuando == "comprobando" else None
    if cuando == "comprobando":
        def componer(nueva, info, programa, abrir, cancelado=None, estado=None):
            m.app.act_tarea.cancelada = True
            return real(nueva, info, programa, abrir, cancelado, estado)
        m.monkeypatch.setattr(C, "componer", componer)
    else:
        if cuando == "reparando":
            _romper_lib(m)
            m.antes = _foto(m.programa)

        def averia(nombre, desde, hasta):
            if nombre == (m.cambios if cuando == "descargando" else m.completo):
                m.app.act_tarea.cancelada = True
        m.red.averia = averia
    m.descargar()
    assert m.app.activo is True and not m.red.bajado(m.completo)
    assert not m.trabajo.exists() and _foto(m.programa) == m.antes


def test_sin_sitio_en_el_disco_se_dice_antes_de_empezar(menu):
    m = menu
    libre = C.espacio(m.info, str(m.programa))
    assert libre < A.espacio_para_descargar(m.info, str(m.programa))                                            # con lo que cambia hace falta menos
    assert A.problema_para_descargar(m.info, str(m.programa), libre=libre + 1, escribible=True, necesario=libre) == ""
    assert A.problema_para_descargar(m.info, str(m.programa), libre=libre - 1, escribible=True, necesario=libre)
    # cabe el paquete, pero no la completa: si el paquete falla, se dice, y no se llena el disco
    m.app.act_libre, m.app.act_escribible = libre + 1, True
    m.red.archivos.pop(m.cambios)
    dicho = m.descargar()
    assert m.app.activo is True and not m.red.bajado(m.completo) and "Descargo la versión completa" not in dicho
    assert _foto(m.programa) == m.antes


def test_si_el_antivirus_quita_un_archivo_se_dice_y_no_se_instala(menu):
    m = menu
    real = A.extraer

    def extraer(ruta, carpeta):
        raiz = real(ruta, carpeta)
        os.remove(os.path.join(raiz, "lib", "juego", "app.pyc"))
        return raiz
    m.monkeypatch.setattr(A, "extraer", extraer)
    assert "antivirus" in m.descargar() and m.app.activo is True and _foto(m.programa) == m.antes


# ------------------------------------------------------------------ publicar, la opción y los papeles
def test_publicar_crea_firma_copia_y_limpia_los_paquetes(tmp_path, monkeypatch):
    from juego import VERSION
    dist, salida, destino = tmp_path / "dist", tmp_path / "salida", tmp_path / "web"
    for c in (dist, salida, destino):
        c.mkdir()
    _arbol(dist, _version_2())
    _hacer_zip(destino / "PuertoBravo_v1.8.8.zip", _version_1())
    _hacer_zip(destino / "PuertoBravo_v0.9.9.zip", _version_1())
    (destino / (PC.PREFIJO + "_de_0.1.0_a_0.2.0.zip")).write_bytes(b"viejo")
    monkeypatch.setattr(PC, "PRIMERA", "1.0.0")
    monkeypatch.setattr(publicar, "SALIDA", str(salida))
    from herramientas import comprobar_limpio
    monkeypatch.setattr(comprobar_limpio, "comprobar", lambda _d: [])
    monkeypatch.setattr(publicar, "leer_privada", lambda: SEMILLA)
    monkeypatch.setattr(A, "CLAVES_PUBLICAS", (PUBLICA,))
    _, ruta_json = publicar.publicar(str(destino), dist=str(dist))
    m = json.loads(open(ruta_json, encoding="utf-8").read())
    n = PC.nombre("1.8.8", VERSION)
    assert [p["desde"] for p in m["parches"]] == ["1.8.8"] and m["parches"][0]["file"] == n
    assert sorted(x for x in os.listdir(destino) if x.startswith(PC.PREFIJO)) == [n]
    assert A.sha256_de(str(destino / n)) == m["parches"][0]["sha256"]
    assert m["parches"][0]["url"].endswith("/" + n) and m["parches"][0]["espejos"]["github"].endswith(f"/v{VERSION}/{n}")
    (salida / n).write_bytes(b"estropeado")
    assert any(n in p for p in publicar.verificar(ruta_json))


def test_la_opcion_esta_en_actualizaciones_y_en_opciones_nuevas(robot):
    from juego import opciones_serie
    assert config.POR_DEFECTO["act_descarga"] == "cambios" and config.OPCIONES["act_descarga"] == ["cambios", "completa"]
    assert "act_descarga" in opciones_serie.EN_ACTUALIZACIONES
    _elegir(robot, "Opciones")
    _elegir(robot, "Actualizaciones")
    m = robot.app.pila[-1]
    assert isinstance(m, Menu)
    o = next(o for o in m.opciones if o.texto.startswith("Al actualizar, descargar"))
    assert "solo lo que cambia" in o.texto and "completa" in o.ayuda
    o.ajuste(1)
    assert robot.app.cfg["act_descarga"] == "completa"
    assert "la versión completa siempre" in next(o for o in m.opciones if o.texto.startswith("Al actualizar, descargar")).texto
    o.ajuste(-1)
    assert robot.app.cfg["act_descarga"] == "cambios"


def test_la_direccion_de_red_pide_trozos(monkeypatch):
    pedidas = []
    monkeypatch.setattr(A.urllib.request.OpenerDirector, "open", lambda self, pet, timeout=0: pedidas.append(pet.get_header("Range")))
    for k in ({}, {"desde": 5}, {"desde": 0, "hasta": 9}, {"desde": 3, "hasta": 7}):
        A.abrir_red(BASE + "x.zip", **k)
    assert pedidas == [None, "bytes=5-", "bytes=0-9", "bytes=3-7"]
