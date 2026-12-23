"""1.8.9: el informe de un fallo no sale vacío. Antes de abrir GitHub el juego pregunta qué pasó, lo escribe en el aviso y
dentro del archivo, y avisa de que falta adjuntarlo (llegaban avisos con la plantilla sin rellenar y sin el archivo)."""
import os
import urllib.parse
import zipfile

import pygame
import pytest

from juego import informe_fallo as IF
from juego.menus import EntradaTexto

QUE = "Iba en el coche, entré en el garaje y el juego se cerró"


@pytest.fixture
def sesion(tmp_path, monkeypatch):
    raiz = tmp_path / "logs"
    c = raiz / "2026-12-20_10-00-00_juego"
    c.mkdir(parents=True)
    (c / "sesion.log").write_text("[sesion] Empieza\n", encoding="utf-8")
    (c / "errores.log").write_text(IF.MARCA_FALLO, encoding="utf-8")
    monkeypatch.setattr(IF.registro, "carpeta_logs", lambda: str(raiz))
    monkeypatch.setattr(IF, "carpeta", lambda: str(tmp_path / "informes"))
    return str(c)


def _elegir(robot, texto):
    m = robot.app.pila[-1]
    m.i = next(i for i, o in enumerate(m.opciones) if o.texto.startswith(texto))
    robot.tecla(pygame.K_RETURN)


def _escribir(robot, texto):
    assert isinstance(robot.app.pila[-1], EntradaTexto)
    robot.app.pila[-1].texto = texto
    robot.tecla(pygame.K_RETURN)


def _cuerpo(url):
    return urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["body"][0]


def test_sin_contar_nada_no_se_prepara(robot, sesion, tmp_path):
    IF.ofrecer_tras_fallo(robot.app)
    _elegir(robot, "Sí, preparar")
    for poco in ("", "   ", "no va", "aaaaaaaaaaaaaaaaaaaaaaaa"):
        _escribir(robot, poco)
        assert "cuenta qué estabas haciendo" in robot.dicho() and robot.app.pila[-1].texto == poco      # se sigue desde lo escrito
        assert not os.path.exists(tmp_path / "informes")
    robot.tecla(pygame.K_ESCAPE)
    assert len(robot.app.pila) == 1 and not os.path.exists(tmp_path / "informes")
    assert IF.basta("进入车库时游戏关闭了") and IF.basta(QUE)


def test_lo_contado_va_en_el_aviso_y_en_el_archivo_y_se_avisa_de_adjuntar(robot, sesion, tmp_path, monkeypatch):
    IF.contar(robot.app, sesion)
    _escribir(robot, QUE + ". Mi correo es alguien@example.com")
    m = robot.app.pila[-1]
    assert "Falta adjuntar el archivo" in m.titulo and "no se ha enviado nada" in m.titulo
    ruta = os.path.join(tmp_path, "informes", os.listdir(tmp_path / "informes")[0])
    with zipfile.ZipFile(ruta) as z:
        dentro = z.read("2026-12-20_10-00-00_juego/" + IF.QUE_PASO).decode("utf-8")
    assert QUE in dentro and "example.com" not in dentro           # sin datos personales
    abiertas = []
    monkeypatch.setattr(IF.webbrowser, "open", lambda url: abiertas.append(url) or True)
    monkeypatch.setattr(IF, "copiar_ruta", lambda r: True)
    robot.app.pruebas = False
    try:
        IF._abrir_github(robot.app, ruta, dentro.strip())
    finally:
        robot.app.pruebas = True
    cuerpo = _cuerpo(abiertas[0])
    assert QUE in cuerpo and "example.com" not in cuerpo and os.path.basename(ruta) in cuerpo and "Falta adjuntar" in cuerpo
    assert "adjunta el archivo" in robot.dicho()


def test_un_texto_muy_largo_cabe_en_la_direccion():
    largo = "漢字と車庫" * 400
    url = IF.direccion_incidencia("informe.zip", largo[:IF.QUE_MAXIMO])
    assert len(url) <= IF.DIRECCION_MAXIMA and "sigue en que_paso.txt" in _cuerpo(url) and "informe.zip" in _cuerpo(url)


def test_solo_el_archivo_no_abre_github(robot, sesion, tmp_path):
    IF.menu(robot.app)
    _elegir(robot, "Solo preparar el archivo")
    assert os.listdir(tmp_path / "informes") and not any("GitHub" in o.texto for o in robot.app.pila[-1].opciones)
