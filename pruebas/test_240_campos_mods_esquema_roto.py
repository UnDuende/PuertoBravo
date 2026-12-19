"""Un esquema del editor que no se puede leer no puede tirar de la carga de los mods.

campos_mods lee los esquemas del editor para avisar de los campos que el juego no usa (issue 176). Si el editor no está
(ImportError) ya se cargaba el mod igual; pero si el esquema fallaba con otra excepción (por ejemplo un KeyError al
importarlo), la excepción salía de mundo.cargar_datos y el mod no se cargaba. Ahora se registra el fallo en errores.log y
se sigue sin avisos.
"""
import os
import sys
import types

from juego import campos_mods, registro


def _modulo_roto():
    mod = types.ModuleType("editor.esquema")

    def _falla(nombre):
        if nombre.startswith("__"):
            raise AttributeError(nombre)
        raise KeyError("despojos_pct")
    mod.__getattr__ = _falla
    return mod


def test_un_esquema_roto_no_tira_de_la_carga_de_un_mod(monkeypatch, tmp_path):
    viejo = dict(campos_mods._ESQ)
    campos_mods._ESQ.pop("esq", None)
    campos_mods._ESQ.pop("sec", None)
    monkeypatch.setitem(sys.modules, "editor.esquema", _modulo_roto())
    registro.iniciar("juego", str(tmp_path), "0.0", graves=False)
    try:
        assert campos_mods.sin_uso("prueba", {"policia_equipo": [{"id": "general", "campo_raro": 1}]}) == []
        with open(os.path.join(registro.carpeta_sesion(), "errores.log"), encoding="utf-8") as f:
            assert "KeyError" in f.read()
    finally:
        registro.cerrar()
        campos_mods._ESQ.clear()
        campos_mods._ESQ.update(viejo)


def test_sin_editor_no_se_avisa_de_nada_y_no_se_registra_nada(monkeypatch, tmp_path):
    viejo = dict(campos_mods._ESQ)
    campos_mods._ESQ.pop("esq", None)
    campos_mods._ESQ.pop("sec", None)
    monkeypatch.setitem(sys.modules, "editor.esquema", None)       # como un juego sin editor: ImportError
    registro.iniciar("juego", str(tmp_path), "0.0", graves=False)
    try:
        assert campos_mods.sin_uso("prueba", {"policia_equipo": [{"id": "general", "campo_raro": 1}]}) == []
        assert not os.path.exists(os.path.join(registro.carpeta_sesion(), "errores.log"))
    finally:
        registro.cerrar()
        campos_mods._ESQ.clear()
        campos_mods._ESQ.update(viejo)