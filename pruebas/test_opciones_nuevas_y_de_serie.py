"""Las opciones nuevas de cada versión y las de serie (foro, 1.8.8).

Un jugador pidió poder ver qué opciones están de serie y cuáles no ha cambiado nunca, para encontrar las nuevas de cada
actualización. Se prueba como lo haría una persona: el archivo de opciones de la versión anterior, el menú de Opciones con
las flechas, F1, la entrada «Opciones nuevas de esta versión» y los menús propios que cuelgan de Opciones."""
import json

import pygame

from juego import VERSION, opciones_serie
from juego.config import POR_DEFECTO, Config
from juego.i18n import tr
from ayudas.menus import abrir_opciones, elegir, entrar_en_opciones, cambiar_opcion, _cerrar_hasta


# ====================================================================== qué opciones son nuevas
def _archivo(tmp_path, datos):
    ruta = tmp_path / "config.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    return str(ruta)


def test_la_primera_vez_no_hay_ninguna_nueva(tmp_path):
    cfg = Config(str(tmp_path / "config.json"))
    assert cfg["opciones_nuevas"] == []
    assert cfg["opciones_version"] == VERSION


def test_las_que_no_estaban_en_el_archivo_de_la_version_anterior_son_nuevas(tmp_path):
    viejas = {k: v for k, v in POR_DEFECTO.items() if k not in ("vida_iglesias", "act_auto", "opciones_marcas", "opciones_nuevas", "opciones_version")}
    cfg = Config(_archivo(tmp_path, viejas))
    assert set(cfg["opciones_nuevas"]) == {"vida_iglesias", "act_auto", "opciones_marcas"}
    assert cfg["opciones_version"] == VERSION
    cfg.guardar()                                          # el archivo ya las tiene todas: en la misma versión siguen siendo nuevas
    otra = Config(cfg.archivo)
    assert set(otra["opciones_nuevas"]) == {"vida_iglesias", "act_auto", "opciones_marcas"}


def test_con_otra_version_se_apuntan_las_suyas(tmp_path):
    datos = dict(POR_DEFECTO, opciones_version="0.0.1", opciones_nuevas=["vida_iglesias"])
    datos.pop("act_auto")
    cfg = Config(_archivo(tmp_path, datos))
    assert cfg["opciones_nuevas"] == ["act_auto"]          # las de la versión anterior ya no son nuevas


def test_restablecer_no_olvida_las_nuevas(tmp_path):
    datos = dict(POR_DEFECTO)
    datos.pop("act_auto")
    cfg = Config(_archivo(tmp_path, datos))
    cfg.restablecer()
    assert cfg["opciones_nuevas"] == ["act_auto"]


# ====================================================================== en el menú
def _seccion_de(app, clave):
    from juego import menus_juego
    for o, titulo in menus_juego.opciones(app, abrir=False).registro.todas():
        if getattr(o, "clave", None) == clave:
            return titulo
    raise AssertionError(clave)


def test_cada_opcion_dice_si_es_de_serie_o_cambiada(robot):
    app = robot.app
    app.cfg["opciones_marcas"] = "todas"
    c = cambiar_opcion(robot, "vida_iglesias")
    assert c.texto_antes.endswith(tr(" (de serie)")), c.texto_antes
    assert c.texto_despues.endswith(tr(" (cambiada)")), c.texto_despues
    app.cfg["opciones_marcas"] = "cambiadas"
    c = cambiar_opcion(robot, "vida_iglesias")
    assert not c.texto_antes.endswith(")"), c.texto_antes      # de serie no se dice
    assert c.texto_despues.endswith(tr(" (cambiada)")), c.texto_despues
    app.cfg["opciones_marcas"] = "no"
    c = cambiar_opcion(robot, "vida_iglesias")
    assert not c.texto_despues.endswith(tr(" (cambiada)")), c.texto_despues


def test_f1_dice_la_de_serie(robot):
    app = robot.app
    app.cfg["opciones_marcas"] = "no"
    app.cfg["vida_iglesias"] = not POR_DEFECTO["vida_iglesias"]
    altura = len(app.pila)
    try:
        abrir_opciones(robot)
        elegir(robot, _seccion_de(app, "vida_iglesias"))
        o = next(o for o in app.pila[-1].opciones if getattr(o, "clave", None) == "vida_iglesias")
        nombre = o.texto.split(":")[0]
        elegir(robot, nombre, pygame.K_F1)
        serie = tr("sí") if POR_DEFECTO["vida_iglesias"] else tr("no")
        assert tr("La tienes cambiada; de serie es: {serie}.").format(serie=serie) in robot.dicho(), robot.dicho()
        robot.tecla(pygame.K_RIGHT)                            # de vuelta a la de serie
        robot.tecla(pygame.K_F1)
        assert app.cfg["vida_iglesias"] == POR_DEFECTO["vida_iglesias"]
        assert tr("Ahora la tienes como viene de serie.") in robot.dicho().split(" | ")[-1], robot.dicho()
    finally:
        _cerrar_hasta(robot, altura)


def test_las_nuevas_se_encuentran_y_se_cambian_alli_mismo(robot):
    app = robot.app
    app.cfg["opciones_nuevas"] = ["vida_iglesias", "act_auto"]
    altura = len(app.pila)
    try:
        raiz = abrir_opciones(robot)
        seccion = _seccion_de(app, "vida_iglesias")
        linea = next(o.texto for o in raiz.opciones if o.texto.startswith(seccion))
        assert linea == tr("{t} (una opción nueva)").format(t=seccion), linea       # la sección dice cuántas nuevas tiene
        entrada = elegir(robot, tr("Opciones nuevas de esta versión"))
        assert entrada.texto == tr("Opciones nuevas de esta versión: {n}").format(n=2), entrada.texto
        m = app.pila[-1]
        textos = [o.texto for o in m.opciones]
        assert textos[0].endswith(tr(" (nueva)") + tr(". En {s}").format(s=seccion)), textos
        assert textos[1].startswith(tr("Buscar una versión nueva al arrancar")) and textos[1].endswith(tr("Actualizaciones")), textos
        antes = app.cfg["vida_iglesias"]
        robot.tecla(pygame.K_RIGHT)                           # se cambia allí mismo
        assert app.cfg["vida_iglesias"] != antes
        robot.tecla(pygame.K_LEFT)
        assert app.cfg["vida_iglesias"] == antes
        elegir(robot, tr("Buscar una versión nueva al arrancar"))       # la de un menú propio abre ese menú
        act = app.pila[-1]
        assert act.titulo == tr("Actualizaciones"), act.titulo
        o = next(o for o in act.opciones if getattr(o, "clave", None) == "act_auto")
        assert o.texto.endswith(tr(" (nueva)")), o.texto
    finally:
        _cerrar_hasta(robot, altura)


def test_dejar_de_marcarlas(robot):
    app = robot.app
    app.cfg["opciones_nuevas"] = ["vida_iglesias"]
    altura = len(app.pila)
    try:
        abrir_opciones(robot)
        elegir(robot, tr("Opciones nuevas de esta versión"))
        elegir(robot, tr("Dejar de marcarlas como nuevas"))
        elegir(robot, tr("Sí, dejar de marcarlas"))
        assert app.cfg["opciones_nuevas"] == []
        assert tr("Opciones nuevas de esta versión: ninguna") in [o.texto for o in app.pila[-1].opciones]
    finally:
        _cerrar_hasta(robot, altura)


def test_las_de_los_menus_propios_dicen_si_son_nuevas(robot):
    app = robot.app
    app.cfg["opciones_nuevas"] = ["mando_vibracion", "en_linea_pesca"]
    app.cfg["opciones_marcas"] = "nuevas"
    altura = len(app.pila)
    try:
        m = entrar_en_opciones(robot, tr("Lo que juegas en línea, a tu medida"))
        o = next(o for o in m.opciones if getattr(o, "clave", None) == "en_linea_pesca")
        assert o.texto.endswith(tr(" (nueva)")), o.texto
        assert tr("Es nueva en esta versión del juego.") in o.ayuda
        otras = [x.texto for x in m.opciones if getattr(x, "clave", None) not in (None, "en_linea_pesca")]
        assert otras and not any(t.endswith(tr(" (nueva)")) for t in otras), otras
    finally:
        _cerrar_hasta(robot, altura)


def test_todas_las_opciones_se_pueden_encontrar(robot):
    """Cada opción de la configuración está en una sección de Opciones o en un menú propio que cuelga de ella: así, si es
    nueva, sale en «Opciones nuevas de esta versión». Solo «abrir el puerto del router» vive fuera, en Jugar con amigos."""
    from juego import asistente, menus_juego
    reg = menus_juego.opciones(robot.app, abrir=False).registro
    vistas = set()
    for o, _ in reg.todas():
        if getattr(o, "clave", None):
            vistas.add(o.clave)
        vistas.update(getattr(o, "contiene", ()))
    faltan = sorted(k for k in POR_DEFECTO if opciones_serie.cuenta(k) and k not in vistas)
    assert faltan == ["red_upnp"], faltan
    sueltas = {k for o, _ in reg.todas() for k in getattr(o, "contiene", ())}
    sin_nombre = sorted(k for k in sueltas if k not in asistente.NOMBRES_SUELTOS)
    assert not sin_nombre, sin_nombre
