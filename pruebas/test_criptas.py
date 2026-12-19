"""Las criptas del cementerio (criptas.py): se baja solo desde el cementerio, se juega de oído, con derrumbes y el vigilante;
lo hallado es robado: venderlo al prestamista puede acabar en delito de expolio, y entregarlo en un museo sube el prestigio."""
import copy
import json
import os

import pygame

from juego import config, contenido, criptas as CR, menus_lugar, menus_movil, opciones_dep, rutas
from juego.ciudad_viva import Escena
from juego.menus import Menu
from juego.mochila import CATALOGO, opciones_empenos
from ayudas import partida, elegir, texto, al_juego
from ayudas.menus import opciones_del_menu, secciones_del_menu


def _ir(robot, p, ident, hora):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj = hora * 60.0
    robot.frames(1)
    return l


def _sitios(monkeypatch, p, **cambios):
    """Las criptas de la partida con los números cambiados (se deshace al acabar la prueba)."""
    sitios = copy.deepcopy(p.datos["sitios_cripta"])
    for s in sitios:
        s.update(cambios)
    monkeypatch.setitem(p.datos, "sitios_cripta", sitios)


def _bajar(robot, p, l, como="Despacio"):
    """Baja a la primera cripta desde el menú del cementerio y juega la escena con Intro, eligiendo cómo avanzar."""
    menus_lugar.lugar(p, l)
    elegir(robot, "Bajar a las criptas")
    elegir(robot, "La cripta de la capilla vieja")
    e = robot.app.pila[-1]
    assert isinstance(e, Escena)
    for _ in range(200):
        if e.acabado:
            return e
        cima = robot.app.pila[-1]
        if isinstance(cima, Menu):
            elegir(robot, como)
        else:
            robot.tecla(pygame.K_RETURN)
            robot.frames(2)
    raise AssertionError("la escena no acaba")


def test_la_opcion_los_datos_y_el_editor(robot):
    assert config.POR_DEFECTO["criptas"] == "normal" and config.OPCIONES["criptas"] == ["normal", "suave", "no"]
    assert "criptas" in opciones_dep.FOTO and contenido.SISTEMAS["criptas"] == "delitos"
    with open(os.path.join(rutas.DATOS, "museos.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["criptas"][0]) == set(CR.AJ._n) | set(CR.AJ._l) | {"id"}
    piezas = {x for s in d["sitios_cripta"] for x in s["piezas"]}
    assert len(d["sitios_cripta"]) == 3 and piezas <= set(CATALOGO)          # cada pieza es un objeto de la mochila
    from editor import esquema
    assert {"ajuste_criptas", "sitio_cripta"} <= set(esquema.ESQUEMAS)
    robot.nueva_partida()
    seccion = next(t for t, claves in secciones_del_menu(robot) if "criptas" in claves)
    assert seccion.startswith("La calle") and "expolio" in opciones_del_menu(robot)["criptas"].ayuda


def test_solo_se_baja_desde_el_cementerio_y_no_desde_el_movil(robot):
    p = partida(robot)
    menus_movil.movil(p)
    assert not [texto(o) for o in robot.app.pila[-1].opciones if "cripta" in texto(o).lower()]
    al_juego(robot)
    l = _ir(robot, p, "cementerio", 10)
    assert [texto(o) for o in p.sis.criptas.opciones_lugar(l)] == ["Bajar a las criptas"]
    assert not p.sis.criptas.opciones_lugar(p.lugares["lonja"])


def test_se_juega_de_oido_y_la_pieza_va_a_la_mochila_como_robada(robot, monkeypatch):
    p = partida(robot, dinero=500)
    _sitios(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, vigilante_pct=0)
    l = _ir(robot, p, "cementerio", 10)
    reloj = p.reloj
    e = _bajar(robot, p, l)
    assert e.acabado and p.j.dinero == 500 - 15
    pieza = p.sis.criptas.piezas()
    assert len(pieza) == 1 and pieza[0]["robado"] and pieza[0]["id"] in p.datos["sitios_cripta"][0]["piezas"]
    nombre = CATALOGO[pieza[0]["id"]]["nombre"]
    assert "Entre el polvo de un nicho encuentras " + nombre in robot.dicho()
    assert "Avanzas despacio" in robot.dicho() and p.reloj - reloj >= (2 + CR.AJ("despacio_horas")) * 60 - 1
    menus_lugar.lugar(p, l)
    elegir(robot, "Bajar a las criptas")
    elegir(robot, "La cripta de la capilla vieja")
    assert "Hoy ya has bajado a las criptas" in robot.dicho() and not isinstance(robot.app.pila[-1], Escena)


def test_el_derrumbe_hace_dano_y_sales_sin_nada(robot, monkeypatch):
    p = partida(robot, dinero=500)
    _sitios(monkeypatch, p, derrumbe_pct=100, hallazgo_pct=100, vigilante_pct=0)
    p.j.salud = 100.0
    _bajar(robot, p, _ir(robot, p, "cementerio", 10), como="Deprisa")
    assert p.j.salud <= 100 - CR.AJ("dano_min") and not p.sis.criptas.piezas()
    assert "Un tramo del techo cede" in robot.dicho()


def test_el_vigilante_te_pilla_es_expolio(robot, monkeypatch):
    p = partida(robot, dinero=500)
    _sitios(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, vigilante_pct=100)
    prestigio = p.j.ciudadania = 50.0
    _bajar(robot, p, _ir(robot, p, "cementerio", 10))
    assert not p.sis.criptas.piezas() and p.j.puntos_busqueda > 0 and p.j.ciudadania < prestigio
    assert "expolio de tumbas" in robot.dicho() and p.j.criptas.stats["pillado"] == 1


def test_vender_al_prestamista_puede_salir_caro_y_entregar_al_museo_sube_el_prestigio(robot):
    p = partida(robot, dinero=0)
    p.moc_meter("lucerna_bronce", robado=True)
    p.j.mochila[-1]["cripta"] = True
    CR.AJ.n["venta_pillado_pct"] = 100
    empenos = next(l for l in p.lugares.values() if l.tipo == "empenos")
    ops = opciones_empenos(p, empenos, lambda: None)
    next(o for o in ops if texto(o).startswith("Vender una lucerna de bronce, robado")).accion()
    assert p.j.dinero > 0 and p.j.puntos_busqueda > 0 and "se va de la lengua" in robot.dicho()
    p.moc_meter("relicario_plata", robado=True)
    p.j.mochila[-1]["cripta"] = True
    museo = p.lugares["museo"]
    prestigio, dinero = p.j.ciudadania, p.j.dinero
    ops = p.sis.criptas.opciones_lugar(museo)
    assert [texto(o) for o in ops] == ["Entregar al museo lo hallado en las criptas: un relicario de plata"]
    ops[0].accion()
    assert p.j.ciudadania > prestigio and p.j.dinero == dinero and not p.sis.criptas.piezas()
    assert "Entregas al museo lo que sacaste de las criptas: un relicario de plata." in robot.dicho()


def test_con_suave_la_mitad_de_riesgo_y_con_no_desaparece(robot):
    p = partida(robot)
    assert p.sis.criptas.riesgo() == 1.0
    p.cfg["criptas"] = "suave"
    assert p.sis.criptas.riesgo() == 0.5
    p.cfg["criptas"] = "no"
    assert not p.sis.criptas.opciones_lugar(p.lugares["cementerio"])
