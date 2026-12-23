"""Los datos de serie y los mods de serie, pasados por el comprobador del editor de mods (issue 127, E7).

El esquema de cada dato vive en editor/esquema*.py, como los formularios del editor. El juego convierte cada valor por su
cuenta y, si falta o viene mal, usa el de serie sin decir nada: una clave mal escrita en data/datos o en un mod no se nota.
Estas pruebas pasan cada archivo por editor.modelo.comprobar y miran que el editor conozca todas sus claves.

Los datos de serie se comprueban todos juntos, como los ve el juego (una referencia de un archivo apunta a lo de otro).
Hoy dan errores que no son de ningún mod: referencias a lugares de los mods de serie, sueños o tatuajes que el editor no
ofrece, valores que el esquema no admite... Están en esquemas_errores_conocidos.json: no puede salir ninguno más, y la
prueba que exige cero sigue marcada como fallo conocido hasta que se arreglen."""
import glob
import json
import os

import pytest

from editor import modelo
from editor.esquema import SECCIONES
from juego import cifrado, mundo

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONOCIDOS = os.path.join(RAIZ, "pruebas", "esquemas_errores_conocidos.json")
MODS_DE_SERIE = ["costa_dorada", "oficios_y_recados", "valdeolmos", "motor_y_asfalto", "penas_altas", "isla_de_los_vientos",
                 "noches_de_neon", "bahia_del_ocaso", "el_diablo", "rocaviva", "new_calder", "tierra_mansa",
                 "san_damian", "nadie_salio_del_muelle"]
CLAVES_EDITOR = {c for c, _, _ in SECCIONES}
GRUPOS = sorted(n for n in dir(mundo) if n.startswith("SECCIONES_"))
# Secciones del juego sin formulario en el editor, ya sabidas (test_la_vida_cotidiana_tiene_esquema_entera)
SIN_ESQUEMA_CONOCIDAS = {("SECCIONES_VIDA_COTIDIANA", "votar"), ("SECCIONES_VIDA_COTIDIANA", "bano")}


@pytest.fixture(scope="module")
def catalogo():
    return modelo.Catalogo()


def _claves_desconocidas(d, donde, out):
    """Las claves que el editor no conoce (las guarda en «_extra» al abrir el archivo), con su sitio: sección.clave."""
    if isinstance(d, dict):
        out.extend(f"{donde}.{k}" for k in d.get("_extra", {}))
        for k, v in d.items():
            if k != "_extra":
                _claves_desconocidas(v, f"{donde}.{k}", out)
    elif isinstance(d, list):
        for x in d:
            _claves_desconocidas(x, donde, out)
    return out


def _datos_de_serie_juntos():
    """Todos los archivos de data/datos en uno, como si fueran un solo mod: las listas de cada sección, seguidas, y los
    mapas de data/datos/mapas (con la ciudad) en la sección de localidades."""
    junto = {}
    for ruta in sorted(glob.glob(os.path.join(RAIZ, "data", "datos", "*.json"))):
        crudo = cifrado.leer_json(ruta)
        if os.path.basename(ruta) == "ciudad.json":
            crudo = {"mapas": [crudo]}
        for k, v in crudo.items():
            if k in CLAVES_EDITOR and isinstance(v, list):
                junto.setdefault(k, []).extend(v)
            elif k in CLAVES_EDITOR and isinstance(v, dict):
                junto.setdefault(k, {}).update(v)
    for ruta in sorted(glob.glob(os.path.join(RAIZ, "data", "datos", "mapas", "*.json"))):
        junto.setdefault("mapas", []).append(cifrado.leer_json(ruta))
    return modelo.Mod.desde_crudo(junto)


@pytest.mark.parametrize("grupo", GRUPOS)
def test_cada_seccion_de_los_datos_tiene_esquema(grupo):
    sin = [k for k in getattr(mundo, grupo) if k not in CLAVES_EDITOR and (grupo, k) not in SIN_ESQUEMA_CONOCIDAS]
    assert not sin, f"mundo.{grupo}: {sin} no tienen esquema en editor/esquema*.py; el editor no puede abrirlas ni comprobarlas"


def test_la_vida_cotidiana_tiene_esquema_entera():
    sin = [k for k in mundo.SECCIONES_VIDA_COTIDIANA if k not in CLAVES_EDITOR]
    assert not sin, sin


@pytest.mark.parametrize("nombre", MODS_DE_SERIE)
def test_los_mods_de_serie_pasan_el_comprobador(nombre, catalogo):
    mod = modelo.Mod.cargar(os.path.join(RAIZ, "data", "mods", nombre + ".json"))
    errores, _ = modelo.comprobar(mod, catalogo)
    assert not errores, errores
    desconocidas = [x for k, v in mod.secciones.items() for x in _claves_desconocidas(v, k, [])]
    assert not desconocidas, f"Claves que el editor no conoce (y que el juego quizá tampoco): {desconocidas}"


def test_los_datos_de_serie_no_tienen_errores_nuevos(catalogo):
    errores, _ = modelo.comprobar(_datos_de_serie_juntos(), catalogo)
    with open(CONOCIDOS, encoding="utf-8") as f:
        conocidos = json.load(f)["errores"]
    nuevos = [e for e in errores if e not in conocidos]
    assert not nuevos, ("Errores nuevos en data/datos según el editor de mods: " + "\n".join(nuevos))
    arreglados = [e for e in conocidos if e not in errores]
    assert not arreglados, f"Ya no salen: quítalos de {os.path.basename(CONOCIDOS)}: {arreglados}"


@pytest.mark.xfail(strict=True, reason="los datos de serie dan errores en el comprobador del editor: esquemas_errores_conocidos.json")
def test_los_datos_de_serie_pasan_el_comprobador(catalogo):
    errores, _ = modelo.comprobar(_datos_de_serie_juntos(), catalogo)
    assert not errores


def test_el_editor_conoce_todas_las_claves_de_los_datos_de_serie():
    mod = _datos_de_serie_juntos()
    desconocidas = sorted({x for k, v in mod.secciones.items() for x in _claves_desconocidas(v, k, [])})
    assert desconocidas == [], (
        f"Claves de data/datos que el editor no conoce: {desconocidas}. Si es una clave nueva del juego, ponle su campo en "
        "editor/esquema*.py; si está mal escrita, el juego tampoco la lee.")


def test_el_editor_conoce_el_ritmo_del_cuerpo():
    mod = _datos_de_serie_juntos()
    assert not [x for k, v in mod.secciones.items() for x in _claves_desconocidas(v, k, [])]


def test_el_buscador_de_claves_desconocidas_las_ve():
    d = modelo.Mod.desde_crudo({"necesidades": [{"id": "general", "sucio_umbral": 60, "sucio_umbarl": 50}]})
    assert _claves_desconocidas(d.secciones["necesidades"], "necesidades", []) == ["necesidades.sucio_umbarl"]
