"""Lo que se completó de las PR 209, 210 y 211 y las issues 207 y 208 (1.8.8).

- PR 209: la fuerza de la última defensa de un barrio va en los datos de la banda (defender_ultima_pct).
- PR 210: entrenar a muchos sin dinero da un solo aviso.
- Issue 207: los sonidos de los menús y de los avisos suenan en estéreo si su archivo lo es; los que se colocan, en mono.
- Issue 208: tras actualizar, el juego puede reabrirse sin quitar el foco."""
import json
import os
import sys
import types

import numpy as np

from juego import actualizador, app as APP, catalogo_sonidos as CS, packs, sintesis
from juego.audio import Mezclador
from juego.config import OPCIONES, POR_DEFECTO

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ------------------------------------------------------------------ PR 209
def test_la_ultima_defensa_esta_en_los_datos_y_en_el_editor():
    from juego.banda_propia import AJ
    from editor import esquema_banda_propia as E
    with open(os.path.join(RAIZ, "data", "datos", "banda_propia.json"), encoding="utf-8") as f:
        datos = json.load(f)
    assert datos["banda_propia"][0]["defender_ultima_pct"] == 150 and AJ("defender_ultima_pct") == 150
    with open(E.__file__, encoding="utf-8") as f:
        assert '"defender_ultima_pct"' in f.read()


# ------------------------------------------------------------------ PR 210
def test_sin_dinero_para_entrenar_a_muchos_un_solo_aviso(monkeypatch):
    from juego import banda_tareas as BT
    dichos = []
    fichas = [{"id": i, "n": "N%d" % i, "tarea": "entrenar:tiro"} for i in range(5)]
    p = types.SimpleNamespace(dia=3, banda_fichas=lambda: fichas, decir=dichos.append, sis=types.SimpleNamespace(),
                              bp_merito=lambda f, n: None)
    s = BT.BandaTareas.__new__(BT.BandaTareas)
    s.p = p
    monkeypatch.setattr(s, "activo", lambda: True, raising=False)
    monkeypatch.setattr(BT, "_cobrar", lambda p, n: False)
    s._al_dia(3)
    assert len(dichos) == 1 and "5" in dichos[0]
    dichos.clear()
    fichas[1:] = []
    s._al_dia(4)
    assert dichos == ["No te llega para pagar el entrenamiento de N0."]


# ------------------------------------------------------------------ issue 207
def _mezclador():
    m = Mezclador.__new__(Mezclador)
    m.sonidos, m.datos_tomas, m._var, m.tomas, m.ultima_toma = {}, {}, {}, {}, {}
    return m


def test_los_avisos_se_guardan_tambien_en_estereo(tmp_path):
    aviso = next(s for s in CS.FICHAS if CS.es_de_interfaz(s))
    lugar = next(s for s in CS.FICHAS if not CS.es_de_interfaz(s))
    t = np.linspace(0, 1, 4410, dtype=np.float32)
    estereo = np.stack([np.sin(t * 400) * .5, np.sin(t * 600) * .2], axis=1).astype(np.float32)
    for n in (aviso, lugar):
        sintesis.escribir_audio(str(tmp_path / n), estereo)
    archivos = sintesis.archivos_de(str(tmp_path))
    S = {n: sintesis.leer_audio(archivos[n]) for n in (aviso, lugar)}
    m = _mezclador()
    assert packs._cargar_estereo(m, dict(POR_DEFECTO, sonido_interfaz_estereo=True), S, {}, archivos) == 1
    copia = m.sonidos[aviso + packs.ESTEREO]
    assert copia.ndim == 2 and lugar + packs.ESTEREO not in m.sonidos
    assert abs(packs.nivel(copia) - packs.nivel(S[aviso])) < 1e-3          # al mismo nivel que la de mono
    assert not CS.es_del_juego(aviso + packs.ESTEREO)                       # no sale en Aprender los sonidos
    assert packs._cargar_estereo(m, dict(POR_DEFECTO, sonido_interfaz_estereo=False), S, {}, archivos) == 0
    assert aviso + packs.ESTEREO not in m.sonidos


def test_la_opcion_de_estereo_viene_encendida():
    assert POR_DEFECTO["sonido_interfaz_estereo"] is True


# ------------------------------------------------------------------ issue 208
def test_tras_actualizar_se_puede_reabrir_sin_quitar_el_foco(monkeypatch):
    assert POR_DEFECTO["act_al_reabrir"] == "delante" and OPCIONES["act_al_reabrir"] == ["delante", "avisar"]
    llamadas = []

    class U32:
        def FlashWindowEx(self, x):
            llamadas.append("parpadeo")

        def SetForegroundWindow(self, h):
            llamadas.append("delante")
            return 1

    ctypes = types.SimpleNamespace(windll=types.SimpleNamespace(user32=U32(), kernel32=None),
                                   Structure=__import__("ctypes").Structure, c_uint=__import__("ctypes").c_uint,
                                   c_void_p=__import__("ctypes").c_void_p, c_ulong=__import__("ctypes").c_ulong,
                                   sizeof=__import__("ctypes").sizeof, byref=lambda x: x)
    monkeypatch.setitem(sys.modules, "ctypes", ctypes)
    monkeypatch.setattr(APP.os, "name", "nt")
    monkeypatch.setattr(APP.pygame.display, "get_wm_info", lambda: {"window": 1234})
    APP.al_frente("avisar")
    assert llamadas == ["parpadeo"]
    llamadas.clear()
    APP.al_frente("delante")
    assert llamadas == ["delante"]


def test_el_instalador_solo_da_permiso_para_ponerse_delante_si_se_quiere(monkeypatch):
    permisos, lanzados = [], []
    ctypes = types.SimpleNamespace(windll=types.SimpleNamespace(user32=types.SimpleNamespace(AllowSetForegroundWindow=permisos.append)))
    monkeypatch.setitem(sys.modules, "ctypes", ctypes)

    class Info:
        dwFlags = 0
        wShowWindow = 1
    monkeypatch.setattr(actualizador.subprocess, "STARTUPINFO", Info, raising=False)
    monkeypatch.setattr(actualizador.subprocess, "STARTF_USESHOWWINDOW", 1, raising=False)
    monkeypatch.setattr(actualizador.subprocess, "Popen", lambda *a, **k: lanzados.append(a))
    actualizador.lanzar_instalador(os.path.join(RAIZ, "x.bat"), al_frente=False)
    assert permisos == [] and len(lanzados) == 1
    actualizador.lanzar_instalador(os.path.join(RAIZ, "x.bat"))
    assert permisos == [-1]
