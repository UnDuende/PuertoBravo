"""Cocinar y comer con el juego en otro idioma (issue 204): en chino el juego se cerraba al cocinar, porque se partía por
«. » una frase traducida, y en chino el punto es «。». Ahora ninguna frase traducida se parte para quedarse con un trozo."""
import pytest

from juego import contenido, i18n
from test_171_cocina import _Azar, _dar, _empezar, _receta, _sin_azar, datos_de_serie      # noqa: F401  (datos_de_serie es una fixture)


@pytest.fixture
def idioma(monkeypatch):
    def poner(cod):
        monkeypatch.setenv("PUERTOBRAVO_IDIOMA", cod)
        i18n.cargar(cod)
        return cod
    yield poner
    monkeypatch.setenv("PUERTOBRAVO_IDIOMA", "es")
    i18n.cargar("es")


@pytest.mark.parametrize("cod", ["zh", "en"])
def test_cocinar_y_comer_en_otro_idioma_no_cierra_el_juego(robot, datos_de_serie, idioma, cod):      # noqa: F811
    p = _empezar(robot, vida_realista=True)
    _sin_azar()
    j = p.j
    casa = p.lugares["casa_abuela"]
    tortilla = _receta(p, "tortilla")
    _dar(p, casa, "huevos", "patatas", "cebollas")
    idioma(cod)
    sirves = i18n.tr("Te sirves un plato. Salud {int}.{necesidades_txt}")
    assert i18n._estado["idioma"] == cod
    j.hambre, j.sed, j.salud, j.animo = 90.0, 20.0, 40.0, 50.0
    texto = p.cocinar(casa, tortilla, _Azar())
    # te sirves tu ración (y te la comes: baja el hambre) y lo demás va a la nevera
    assert texto and j.hambre < 90.0 - 60.0 and j.salud == 70.0
    assert sirves.split("{int}")[0] in texto
    platos = [x for x in p.despensa(casa) if x.get("plato")]
    assert len(platos) == 1 and platos[0]["n"] == 3
    # y se come otra de la nevera
    j.hambre, j.salud = 80.0, 30.0
    assert p.comer_lote(p.despensa(casa), platos[0]) and j.hambre == 10.0 and platos[0]["n"] == 2


def test_el_resumen_del_perfil_de_un_servidor_en_chino(idioma):
    idioma("zh")
    perfil = {"nivel": "mixto", "sis": {"vida": "privado", "delitos": "comun", "ciudad": "comun"}}
    t = contenido.resumen(perfil)
    for cap in ("vida", "delitos", "ciudad"):
        corto = contenido.nombre_cap_corto(cap)
        assert corto in t and contenido.nombre_cap(cap) not in t
