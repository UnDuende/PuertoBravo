"""Recuperar un sitio abandonado: dónde se consigue lo que pide cada fase (foro 1304).

El cine Ideal pide tablones y rollos de tela; la cala de los pescadores, redes. Se venden en las tiendas, las de ropa,
los muelles y la náutica, pero el juego solo lo decía con F1 y con el tipo de sitio sin traducir («ropa, tienda»). Ahora,
cada vez que pide algo, dice dónde: los sitios que lo venden, los más cercanos primero. La prueba entra en cada sitio
que nombra el juego, para cada fase de cada sitio abandonado, y mira que allí se puede conseguir de verdad.
"""
import pygame

import ayudas
from juego import golpes_comun as C, sitios_abandonados as SA
from juego.menus import Menu


def _empezar(p, s, fase=0):
    e = p.sit(s["id"])
    e["empezado"], e["quitados"], e["fase"], e["entregado"] = True, 99, fase, {}
    return e


def _menu_del_sitio(robot, l):
    p = robot.p
    ayudas.al_juego(robot)
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.veh = None
    p.j.x, p.j.y = l.x, l.y
    robot.frames(3)
    robot.tecla(pygame.K_RETURN)
    m = robot.app.pila[-1]
    textos = [ayudas.texto(o) for o in m.opciones] if isinstance(m, Menu) else []
    ayudas.al_juego(robot)
    return textos


def test_cada_cosa_se_consigue_donde_dice_el_juego(robot):
    p = ayudas.partida(robot, dinero=100000)
    ayudas.camino_corto(robot.app)
    comprobados = 0
    for s in SA.SITIOS:
        for k, f in enumerate(SA.fases(s)):
            for otro in SA.SITIOS:                              # solo este sitio pide algo, para que cada menú sea el suyo
                p.sit(otro["id"])["empezado"] = otro is s
            _empezar(p, s, k)
            for cosa, n in SA.pide(f).items():
                mt = SA.material(cosa)
                texto = SA.donde_txt(p, s, {cosa: n})
                lugares = SA.donde_lugares(p, s, cosa)
                assert lugares and texto.startswith(mt["nombre"] + ", en "), (s["id"], cosa, texto)
                assert lugares[0].mapa == p.lug(s["lugar"]).mapa                # el más cercano, en la localidad del sitio
                for l in lugares:
                    assert p.nombre_lugar(l) in texto
                    ops = _menu_del_sitio(robot, l)
                    assert any(o.startswith("Conseguir " + mt["nombre"]) for o in ops), (s["id"], cosa, l.id, ops)
                    comprobados += 1
    assert comprobados >= 20


def test_al_pedir_las_cosas_dice_donde_se_consiguen(robot):
    p = ayudas.partida(robot, dinero=100000)
    ayudas.camino_corto(robot.app)
    cine = next(s for s in SA.SITIOS if s["id"] == "cine_ideal")
    e = _empezar(p, cine)
    e["quitados"] = 0
    l = p.lug(cine["lugar"])
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    for _ in range(300):                                          # los escombros salen al acercarte
        if C.objetos(p, "escombro", sitio="cine_ideal"):
            break
        robot.frames(1)
    for _ in range(int(cine.get("escombros", 6))):              # se quitan los escombros con Intro: el último anuncia la primera fase
        o = next(iter(C.objetos(p, "escombro", sitio="cine_ideal")))
        p.j.x, p.j.y = o.x, o.y
        robot.frames(2)
        robot.tecla(pygame.K_RETURN)
        ayudas.al_juego(robot)
        robot.frames(2)
    assert p.sit_etapa(cine) == "fase", robot.dicho()[-400:]
    dicho = robot.dicho()
    assert "Se consigue en: " in dicho and "rollos de tela, en " in dicho and "tablones de madera, en " in dicho, dicho[-600:]
    assert "Ferretería Hierro" in dicho and "Bazar Oriental" in dicho      # en Puerto Bravo, donde está el cine: primero los que tienen sentido
    p.sit_entregar(cine)                                           # sin nada encima: dice qué falta y dónde
    assert "No llevas nada" in robot.dicho() and "Se consigue en: " in robot.dicho().split("No llevas nada")[-1]


def test_con_cero_no_se_dice_donde(robot, monkeypatch):
    p = ayudas.partida(robot)
    cine = next(s for s in SA.SITIOS if s["id"] == "cine_ideal")
    monkeypatch.setitem(SA.AJ.n, "donde_max", 0)
    assert SA.donde_frase(p, cine, {"tela": 3}) == ""
