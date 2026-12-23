"""1.8.9: las actualizaciones se buscan de serie en el servidor del juego y, si no contesta, también en GitHub. Quien ya
jugaba pasa una sola vez; quien eligió GitHub, una dirección suya o, después, solo el servidor, conserva lo suyo."""
import json

from juego import VERSION, actualizador as A, asistente, componentes as C, config

from pruebas.test_actualizador import PUBLICA, _manifiesto, _red


def _config(tmp_path, **v):
    ruta = tmp_path / "config.json"
    ruta.write_text(json.dumps(v), encoding="utf-8")
    return config.Config(str(ruta))


def test_de_serie_el_servidor_y_github(tmp_path):
    assert config.Config(str(tmp_path / "no_hay.json"))["act_fuente"] == "ambas"
    fuente = config.POR_DEFECTO["act_fuente"]
    # el servidor no contesta: la versión nueva se encuentra en GitHub, con su firma comprobada
    info = A.comprobar(fuente, abrir=_red({A.URL_GITHUB: json.dumps(_manifiesto("99.0.0")).encode()}), claves=(PUBLICA,))
    assert info.version == "99.0.0" and info.fuente == "github"
    # y con los componentes, igual
    assert [n for n, _ in C.fuentes(fuente)] == ["servidor", "github"]


def test_en_github_tampoco_vale_nada_sin_la_firma_del_juego():
    falsa = json.dumps(_manifiesto("99.0.0", semilla=b"\x07" * 32)).encode()
    try:
        A.comprobar("ambas", abrir=_red({A.URL_GITHUB: falsa}), claves=(PUBLICA,))
    except A.ErrorFirma:
        return
    raise AssertionError("se ha aceptado una versión sin la firma del juego")


def test_quien_ya_jugaba_pasa_una_sola_vez(tmp_path):
    c = _config(tmp_path, act_fuente="servidor", opciones_version="1.8.8", dificultad="facil")
    assert c["act_fuente"] == "ambas" and c["dificultad"] == "facil"
    c["act_fuente"] = "servidor"                       # ahora sí lo elige a mano
    c.guardar()
    assert config.Config(c.archivo)["act_fuente"] == "servidor"
    assert "act_fuente_revisada" not in c["opciones_nuevas"]


def test_lo_elegido_a_mano_no_se_toca(tmp_path):
    assert _config(tmp_path, act_fuente="github", opciones_version="1.8.8")["act_fuente"] == "github"
    c = _config(tmp_path, act_fuente="personalizada", act_url="https://mi.example/version.json", opciones_version="1.8.8")
    assert c["act_fuente"] == "personalizada" and c["act_url"] == "https://mi.example/version.json"


def test_las_opciones_exportadas_antes_no_quitan_github(tmp_path):
    def archivo(version, fuente):
        ruta = tmp_path / "ops.json"
        ruta.write_text(json.dumps({"puerto_bravo_opciones": 1, "version": version, "opciones": {"act_fuente": fuente, "dificultad": "facil"}}), encoding="utf-8")
        return asistente.leer_archivo(str(ruta))
    assert archivo("1.8.8", "servidor") == {"dificultad": "facil"}
    assert archivo("1.8.8", "github")["act_fuente"] == "github"
    assert archivo("1.8.9", "servidor")["act_fuente"] == "servidor"
    assert "act_fuente_revisada" not in asistente.exportables(config.Config(str(tmp_path / "x.json"))) and VERSION
