"""1.8.9, foro 1378: «todo se actualiza menos una parte». Un componente que no se dejaba actualizar nunca: un archivo suyo
de solo lectura dejaba un resto que Windows no borraba, y desde entonces cada intento decía «está en uso». Y al instalar
varios, el primero que fallaba paraba a los demás sin decir cuál era."""
import os
import stat
import sys
import time

import pytest

from juego import actualizador as A, componentes as C, menus_componentes as MC, rutas_audio

from pruebas.test_185_componente_en_uso import _instalar, _paquete
from pruebas.test_componentes_automaticos import aislar


@pytest.fixture
def limpio(tmp_path):
    yield
    for carpeta, _, fs in os.walk(tmp_path):                       # que pytest pueda borrar lo de solo lectura
        for n in fs:
            os.chmod(os.path.join(carpeta, n), stat.S_IREAD | stat.S_IWRITE)


def _restos(raiz):
    return [n for _, _, fs in os.walk(raiz) for n in fs if ".nuevo" in n or ".anterior" in n]


@pytest.mark.skipif(sys.platform != "win32", reason="lo de solo lectura solo estorba así en Windows")
def test_un_archivo_de_solo_lectura_no_deja_el_componente_sin_actualizar_para_siempre(monkeypatch, tmp_path, limpio):
    aislar(monkeypatch, tmp_path)
    _instalar(3, "v3")
    archivo = tmp_path / "data/mods/reparacion.json"
    os.chmod(archivo, stat.S_IREAD)
    _instalar(4, "v4")
    assert not _restos(tmp_path / "data")                          # antes quedaba reparacion.json.anterior
    _instalar(5, "v5")                                             # y este ya fallaba siempre
    assert "v5" in archivo.read_text(encoding="utf-8") and C.instalados()["mod-reparacion"] == 5


@pytest.mark.skipif(sys.platform != "win32", reason="lo de solo lectura solo estorba así en Windows")
def test_se_recupera_quien_ya_tenia_los_restos(monkeypatch, tmp_path, limpio):
    aislar(monkeypatch, tmp_path)
    _instalar(3, "v3")
    for resto in (".anterior", ".nuevo"):
        ruta = tmp_path / ("data/mods/reparacion.json" + resto)
        ruta.write_text("resto", encoding="utf-8")
        os.chmod(ruta, stat.S_IREAD)
    _instalar(4, "v4")
    assert C.instalados()["mod-reparacion"] == 4 and not _restos(tmp_path / "data")


@pytest.mark.skipif(sys.platform != "win32", reason="el bloqueo de archivos en uso es de Windows")
def test_un_resto_que_otro_programa_tiene_cogido_no_estorba(monkeypatch, tmp_path):
    aislar(monkeypatch, tmp_path)
    _instalar(3, "v3")
    resto = tmp_path / "data/mods/reparacion.json.anterior"
    resto.write_text("resto", encoding="utf-8")
    with open(resto, "rb"):
        _instalar(4, "v4")
    assert C.instalados()["mod-reparacion"] == 4
    _instalar(5, "v5")
    assert not _restos(tmp_path / "data")                          # y en cuanto se puede, se limpia


def test_los_archivos_se_tocan_con_la_ruta_larga_de_windows(monkeypatch, tmp_path):
    """En un Windows sin las rutas largas activadas, una carpeta muy honda no dejaba instalar (y lo instalado no se veía)."""
    aislar(monkeypatch, tmp_path)
    abiertas, miradas, abrir, es_archivo = [], [], open, os.path.isfile
    monkeypatch.setattr(C, "open", lambda r, *a, **k: abiertas.append(str(r)) or abrir(r, *a, **k), raising=False)
    monkeypatch.setattr(C.os.path, "isfile", lambda r: miradas.append(str(r)) or es_archivo(r))
    _instalar(3, "v3")
    nuevos = [r for r in abiertas if r.endswith(".nuevo")]
    assert len(nuevos) == 2 and all(r == rutas_audio.sistema(r) for r in nuevos)
    miradas.clear()
    assert C._archivos_presentes(["data/mods/reparacion.json"])
    assert miradas and all(r == rutas_audio.sistema(r) for r in miradas)


def _componente(nombre):
    m, _ = _paquete(3, "v3")
    return C.Componente(dict(m["componentes"][0], id="mod-" + nombre, nombre=nombre), C.URL_GITHUB, "github")


def _correr(robot):
    fin = time.time() + 10
    while any(isinstance(x, MC.Tarea) for x in robot.app.pila) and time.time() < fin:
        robot.app.pila[-1].actualizar(0.05)
        time.sleep(0.01)


def test_si_uno_falla_se_ponen_los_demas_y_se_dice_cual_y_por_que(robot, monkeypatch):
    def instalar(c, **_):
        if c.nombre == "Dos":
            raise A.ErrorActualizacion("El disco no quiere.")
        if c.nombre == "Tres":
            raise RuntimeError("otra cosa")
        return c.nombre + " instalado."
    monkeypatch.setattr(C, "instalar", instalar)
    dichos = []
    monkeypatch.setattr(robot.app, "decir", lambda t, *a, **k: dichos.append(t))
    MC.instalar(robot.app, [_componente(n) for n in ("Uno", "Dos", "Tres", "Cuatro")])
    _correr(robot)
    texto = dichos[-1]
    assert "Uno instalado." in texto and "Cuatro instalado." in texto
    assert "Dos" in texto and "El disco no quiere." in texto and "Tres" in texto
