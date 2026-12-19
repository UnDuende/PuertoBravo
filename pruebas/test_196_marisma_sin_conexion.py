"""Marisma Negra solo se juega sin conexión (info.sin_conexion), como Rocaviva: su mapa no está en el servidor, y sus
armas y vehículos no van en lo que el juego le cuenta al servidor. Antes iban, y el servidor avisaba al jugador de que
su juego traía cosas que no conocía. Con el mod instalado tal como lo deja el componente (el .pbm protegido), la huella
del mundo no cambia."""
import json
import os
import shutil

from juego import mundo as M

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(RAIZ, "componentes_extra", "mod_marisma_negra")
HUELLA = "1d0b33876ae40ff3"
ARMAS = {"mn_escopeta", "mn_fisga"}
VEHICULOS = {"mn_barca", "mn_ranchera"}


def test_el_mod_y_su_ficha_dicen_que_solo_se_juega_sin_conexion():
    info = json.load(open(os.path.join(BASE, "marisma_negra.json"), encoding="utf-8"))["info"]
    assert info["sin_conexion"] is True and info["descripcion"].endswith("Solo se juega sin conexión.")
    spec = json.load(open(os.path.join(BASE, "componente.json"), encoding="utf-8"))
    assert spec["descripcion"].endswith("Solo se juega sin conexión.")
    assert set(spec["descripciones"]) == {"en", "vi", "pt", "ru", "pl", "zh", "de"}


def test_con_el_mod_instalado_no_va_al_servidor(tmp_path, monkeypatch):
    from juego import enlinea, rutas
    for nombre in os.listdir(rutas.MODS):                       # los mods de serie, y encima el del componente
        if os.path.isfile(os.path.join(rutas.MODS, nombre)):
            shutil.copy(os.path.join(rutas.MODS, nombre), tmp_path / nombre)
    shutil.copy(os.path.join(BASE, "_paquete", "marisma_negra.pbm"), tmp_path / "marisma_negra.pbm")
    monkeypatch.setattr(rutas, "MODS", str(tmp_path))
    try:
        d = M.cargar_datos(traducir=False)
        assert not d["errores_mods"]
        assert ARMAS <= {a["id"] for a in d["armas"]} and VEHICULOS <= {v["id"] for v in d["vehiculos"]}
        assert ARMAS <= M.solo_sin_conexion(d, "armas") and VEHICULOS <= M.solo_sin_conexion(d, "vehiculos")
        assert "marisma_negra" in M.solo_sin_conexion(d, "mapas")
        assert enlinea.huella_datos(d) == HUELLA
        out = enlinea.mundo_servidor()
        assert out["huella"] == HUELLA and "marisma_negra" not in out["mapas"]
        assert not ARMAS & set(out["armas"]) and not VEHICULOS & set(out["modelos"])
    finally:
        monkeypatch.undo()
        M.cargar_datos()
