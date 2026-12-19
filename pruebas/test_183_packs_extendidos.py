"""Packs de sonidos normales y extendidos (1.8.3). Un pack extendido trae, además de los sonidos del juego, sus versiones
oídas de lejos (<sonido>_lejos) y desde dentro de un local (<sonido>_interior), y pitidos de oídos (pitido_oidos_N). El
juego lo detecta al elegirlo en Opciones, lo dice, enseña debajo sus opciones y usa cada cosa según ellas; con un pack
normal o con los de serie, nada de eso se ve ni cambia (packs.py, partida.son)."""
import os
import shutil

import numpy as np
import pygame
import pytest

from juego import menus_juego, packs, rutas, sintesis
from juego.config import OPCIONES, POR_DEFECTO

SR = sintesis.SR
EXT = "_prueba_extendido"


def _tono(f, dur=0.6, amp=0.3):
    t = np.arange(int(SR * dur)) / SR
    d = (amp * np.sin(2 * np.pi * f * t) * np.hanning(len(t))).astype(np.float32)
    return d


@pytest.fixture
def pack_ext():
    """Un pack extendido pequeño en data/sonidos (los que empiezan por _ no los revisa test_packs)."""
    ruta = os.path.join(packs.carpeta_packs(), EXT)
    shutil.rmtree(ruta, ignore_errors=True)
    os.makedirs(ruta)
    sintesis.escribir_audio(os.path.join(ruta, "disparo_pistola"), _tono(900))
    sintesis.escribir_audio(os.path.join(ruta, "disparo_pistola_lejos"), _tono(300))
    sintesis.escribir_audio(os.path.join(ruta, "disparo_pistola_interior"), _tono(200))
    sintesis.escribir_audio(os.path.join(ruta, "explosion_lejos"), _tono(120))
    sintesis.escribir_audio(os.path.join(ruta, "pitido_oidos_1"), _tono(5000, 2.0, 0.1))
    sintesis.escribir_audio(os.path.join(ruta, "pitido_oidos_2"), _tono(6500, 2.0, 0.1))
    sintesis.escribir_audio(os.path.join(ruta, "no_existe_lejos"), _tono(400))           # la base no es del juego: un sonido más, como para un mod
    packs._CLASES.clear()
    yield EXT
    packs._CLASES.clear()
    shutil.rmtree(ruta, ignore_errors=True)


def test_las_opciones_y_sus_valores_de_serie():
    assert POR_DEFECTO["pack_extendido"] is True and POR_DEFECTO["pack_ext_lejos"] is True and POR_DEFECTO["pack_ext_interior"] is True
    assert POR_DEFECTO["pack_ext_lejos_m"] == 120 and POR_DEFECTO["pack_ext_pitido"] == "normal"
    assert OPCIONES["pack_ext_pitido"] == ["normal", "solo_muy_cerca", "a_menudo", "no"]


def test_el_juego_sabe_que_clase_de_pack_es(pack_ext):
    juego = packs.sonidos_del_juego()
    assert packs.extra("disparo_pistola_lejos", juego) == "lejos" and packs.extra("explosion_interior", juego) == "interior"
    assert packs.extra("pitido_oidos_3", juego) == "pitido" and packs.extra("no_existe_lejos", juego) is None
    assert packs.extra("disparo_pistola", juego) is None
    c = packs.clase(os.path.join(packs.carpeta_packs(), pack_ext))
    assert c == {"tipo": "extendido", "lejos": 2, "interior": 1, "pitidos": 2, "tomas": 0}
    assert packs.es_extendido(pack_ext) and not packs.es_extendido("") and not packs.es_extendido(rutas.POR_DEFECTO)
    txt = packs.clase_txt(c)
    assert txt.startswith("pack extendido") and "2 sonidos oídos de lejos" in txt and "2 pitidos de oídos" in txt
    pk = next(p for p in packs.listar() if p["id"] == pack_ext)
    assert pk["n"] == 2 and pk["clase"]["tipo"] == "extendido"                 # disparo_pistola y el que no es del juego
    for normal in ("realista", "retro", "alternativo"):
        if os.path.isdir(os.path.join(packs.carpeta_packs(), normal)):
            assert not packs.es_extendido(normal) and packs.clase_txt(packs.clase(os.path.join(packs.carpeta_packs(), normal))).startswith("pack normal")


def test_al_cargarlo_registra_lo_extendido_y_con_uno_normal_nada(app, pack_ext):
    app.cfg["pack_sonidos"] = pack_ext
    info = app.recargar_sonidos()
    assert info["clase"]["tipo"] == "extendido" and info["del_pack"] == 2
    ext = app.mez.extendido
    assert ext["lejos"] == {"disparo_pistola", "explosion"} and ext["interior"] == {"disparo_pistola"}
    assert sorted(ext["pitidos"]) == ["pitido_oidos_1", "pitido_oidos_2"]
    assert "disparo_pistola_lejos" in app.mez.sonidos and "no_existe_lejos" in app.mez.sonidos      # este, como un sonido nuevo de mod
    app.cfg["pack_sonidos"] = ""
    info = app.recargar_sonidos()
    assert info["clase"]["tipo"] == "normal"
    assert app.mez.extendido == {"lejos": set(), "interior": set(), "pitidos": []}


def test_lejos_desde_dentro_y_cerca_segun_las_opciones(robot, pack_ext):
    app = robot.app
    app.cfg["pack_sonidos"] = pack_ext
    app.recargar_sonidos()
    p = robot.nueva_partida()
    x, y = p.pos()
    lejos, cerca = (x + 200, y), (x + 10, y)
    assert p.variante_pack("disparo_pistola", cerca) == "disparo_pistola"
    assert p.variante_pack("disparo_pistola", lejos) == "disparo_pistola_lejos"
    assert p.variante_pack("explosion", lejos) == "explosion_lejos" and p.variante_pack("explosion", cerca) == "explosion"
    assert p.variante_pack("disparo_escopeta", lejos) == "disparo_escopeta"           # el pack no trae su versión lejana
    assert p.variante_pack("disparo_pistola", None) == "disparo_pistola"              # sin posición, el de siempre
    app.cfg["pack_ext_lejos_m"] = 250
    assert p.variante_pack("disparo_pistola", lejos) == "disparo_pistola"
    app.cfg["pack_ext_lejos_m"] = 120
    p.interior = object()                                                             # dentro de un local
    assert p.variante_pack("disparo_pistola", cerca) == "disparo_pistola_interior"
    assert p.variante_pack("explosion", lejos) == "explosion_lejos"                   # sin versión interior: la lejana
    app.cfg["pack_ext_interior"] = False
    assert p.variante_pack("disparo_pistola", cerca) == "disparo_pistola"
    p.interior = None
    app.cfg["pack_ext_lejos"] = False
    assert p.variante_pack("disparo_pistola", lejos) == "disparo_pistola"
    app.cfg["pack_ext_lejos"] = True
    app.cfg["pack_extendido"] = False
    assert p.variante_pack("disparo_pistola", lejos) == "disparo_pistola"
    app.cfg["pack_extendido"] = True
    c = p.son("disparo_pistola", xy=lejos)
    assert c.muestra == "disparo_pistola_lejos" and c.nombre == "disparo_pistola_lejos"
    app.cfg["pack_sonidos"] = ""
    app.recargar_sonidos()
    assert p.variante_pack("disparo_pistola", lejos) == "disparo_pistola"             # con los de serie, nada cambia


def test_el_pitido_de_oidos_tras_un_estallido_cercano(robot, pack_ext):
    app = robot.app
    app.cfg["pack_sonidos"] = pack_ext
    app.recargar_sonidos()
    p = robot.nueva_partida()
    p._pitido = None
    p.pitido_oidos(0.3)
    assert p._pitido is None                                            # con normal, hace falta un estallido cercano
    p.pitido_oidos(0.9)
    primero = p._pitido
    assert primero is not None and not primero.fin and primero.nombre.startswith("pitido_oidos_")
    p.pitido_oidos(0.95)
    assert p._pitido is primero                                         # uno a la vez
    primero.fin = True
    app.cfg["pack_ext_pitido"] = "a_menudo"
    p.pitido_oidos(0.35)
    assert p._pitido is not primero and not p._pitido.fin
    p._pitido.fin = True
    app.cfg["pack_ext_pitido"] = "solo_muy_cerca"
    viejo = p._pitido
    p.pitido_oidos(0.6)
    assert p._pitido is viejo
    app.cfg["pack_ext_pitido"] = "no"
    p.pitido_oidos(1.0)
    assert p._pitido is viejo
    app.cfg["pack_ext_pitido"] = "normal"
    app.cfg["pack_sonidos"] = ""
    app.recargar_sonidos()
    p.pitido_oidos(1.0)
    assert p._pitido is viejo                                           # con los de serie no hay pitidos


def _seccion_sonido(robot):
    menus_juego.opciones(robot.app)
    raiz = robot.app.pila[-1]
    raiz.i = next(k for k, o in enumerate(raiz.opciones) if o.texto.startswith("Sonido y música"))
    robot.tecla(pygame.K_RETURN)
    return robot.app.pila[-1]


def _hay(m, empieza):
    return any(o.texto.startswith(empieza) for o in m.opciones)


def test_las_opciones_solo_se_ven_con_un_pack_extendido_y_el_juego_dice_la_clase(robot, pack_ext):
    app = robot.app
    app.cfg["pack_sonidos"] = ""
    app.recargar_sonidos()
    m = _seccion_sonido(robot)
    assert not _hay(m, "Usar los sonidos extendidos del pack") and not _hay(m, "Pitido de oídos")
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith("Pack de sonidos"))
    for _ in range(12):                                                 # hasta el pack extendido
        robot.tecla(pygame.K_RIGHT)
        if app.cfg["pack_sonidos"] == pack_ext:
            break
    assert app.cfg["pack_sonidos"] == pack_ext
    dicho = " | ".join(app.voz.registro[-4:])
    assert "pack extendido" in dicho and "Sus opciones están justo debajo" in dicho
    assert "Aparecen 5 opciones más en esta sección" in dicho
    assert "pack extendido" in m.opciones[m.i].texto
    for t in ("Usar los sonidos extendidos del pack", "Disparos y explosiones oídos de lejos", "Metros a partir de los que suena de lejos",
              "Disparos y explosiones oídos desde dentro de un local", "Pitido de oídos tras un estallido cercano"):
        assert _hay(m, t), t
        o = next(o for o in m.opciones if o.texto.startswith(t))
        assert o.ayuda and len(o.ayuda) > 80
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith("Usar los sonidos extendidos del pack"))
    robot.tecla(pygame.K_RIGHT)                                         # no: se van las cuatro de debajo
    assert app.cfg["pack_extendido"] is False
    assert not _hay(m, "Pitido de oídos") and _hay(m, "Usar los sonidos extendidos del pack")
    robot.tecla(pygame.K_RIGHT)
    assert app.cfg["pack_extendido"] is True and _hay(m, "Pitido de oídos")
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith("Disparos y explosiones oídos de lejos"))
    robot.tecla(pygame.K_RIGHT)
    assert app.cfg["pack_ext_lejos"] is False and not _hay(m, "Metros a partir de los que suena de lejos")
    robot.tecla(pygame.K_RIGHT)
    app.cfg["pack_sonidos"] = ""
    app.recargar_sonidos()


def test_el_pack_modelado_fisico_es_extendido_y_esta_completo():
    """El pack «Modelado físico» (componente sonidos-modelado-fisico) trae todos los sonidos del juego, sus tomas y sus
    sonidos extendidos; el publicador lo empaqueta con la subcarpeta de tomas. Si el juego estrena sonidos, hay que
    rehacerlo con adjuntos/pack_sintetico_realista/generador/generar.py --faltan."""
    import json
    from herramientas import publicar_componentes as PC
    base = os.path.join(rutas.base(), "componentes_extra", "sonidos_modelado_fisico")
    pack = os.path.join(base, "pack")
    c = packs.clase(pack)
    assert c["tipo"] == "extendido" and c["lejos"] > 0 and c["interior"] > 0 and c["pitidos"] > 0 and c["tomas"] > 0
    faltan = packs.sonidos_del_juego() - set(sintesis.archivos_de(pack))
    assert not faltan, sorted(faltan)
    meta = json.load(open(os.path.join(pack, "pack.json"), encoding="utf-8"))
    assert meta["nombre"] == "Modelado físico" and meta["tipo"] == "extendido"
    spec = json.load(open(os.path.join(base, "componente.json"), encoding="utf-8"))
    assert spec["id"] == "sonidos-modelado-fisico" and set(spec["descripciones"]) >= {"en", "pt", "ru", "vi", "pl"}
    comp = next(x for x in PC.definir_extra() if x[0] == "sonidos-modelado-fisico")
    assert any(a.startswith("data/sonidos/modelado_fisico/tomas/") for a in comp[3])
    assert all(os.path.isfile(PC.ORIGEN[a]) for a in comp[3])


def test_el_pack_alquimia_es_extendido_y_trae_todo_lo_de_modelado_fisico():
    """El pack «Alquimia» (componente sonidos-alquimia, 1.8.6) trae todos los sonidos del juego, también las señales de
    orientación, y todo lo que trae Modelado físico: sus tomas y sus sonidos extendidos, y alguno más. Si el juego estrena
    sonidos, se rehace con adjuntos/pack_generador_extendido/generar.py (Generador de Sonidos Extendidos)."""
    import json
    from herramientas import publicar_componentes as PC
    base = os.path.join(rutas.base(), "componentes_extra", "sonidos_alquimia")
    pack = os.path.join(base, "pack")
    c = packs.clase(pack)
    assert c["tipo"] == "extendido" and c["lejos"] >= 26 and c["interior"] >= 26 and c["pitidos"] == 6 and c["tomas"] > 0
    faltan = packs.sonidos_del_juego() - set(sintesis.archivos_de(pack))
    assert not faltan, sorted(faltan)
    fisico = os.path.join(rutas.base(), "componentes_extra", "sonidos_modelado_fisico", "pack")

    def todo(p):
        out = set()
        for raiz, _d, archivos in os.walk(p):
            out |= {os.path.relpath(os.path.join(raiz, a), p) for a in archivos if a.endswith(".flac")}
        return out
    assert not todo(fisico) - todo(pack), sorted(todo(fisico) - todo(pack))[:10]
    meta = json.load(open(os.path.join(pack, "pack.json"), encoding="utf-8"))
    assert meta["nombre"] == "Alquimia" and meta["tipo"] == "extendido" and meta["sonidos"] == len(packs.sonidos_del_juego())
    spec = json.load(open(os.path.join(base, "componente.json"), encoding="utf-8"))
    assert spec["id"] == "sonidos-alquimia" and set(spec["descripciones"]) >= {"en", "pt", "ru", "vi", "pl", "zh", "de"} and set(spec["nombres"]) >= {"en", "zh"}
    comp = next(x for x in PC.definir_extra() if x[0] == "sonidos-alquimia")
    assert any(a.startswith("data/sonidos/alquimia/tomas/") for a in comp[3])
    assert all(os.path.isfile(PC.ORIGEN[a]) for a in comp[3])
