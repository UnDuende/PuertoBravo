"""Un negocio que tomas por la fuerza y luego compras con dinero deja de estar tomado: no sale dos veces en tus
propiedades, no paga dos veces ni sigue con rencor y represalias del dueño de antes (aviso del foro)."""
import pygame

from ayudas import al_juego, elegir, partida, texto
from juego import locales, menus_juego
from juego.menus import Menu


def _negocio_tomable(p):
    return next(x for x in p.lugares.values() if x.tipo == "negocio" and locales.clase_de(p, x) is not None
                and x.id not in p.j.propiedades and x.mapa == p.mundo.id and not x.get("solo_sin_conexion"))


def test_comprar_un_negocio_tomado_lo_deja_solo_como_comprado(robot):
    p = partida(robot, dinero=10_000_000)
    l = _negocio_tomable(p)
    locales.tomar(p, l, "amenaza", elegir=False)
    assert locales.es_tomado(p, l) and len(locales.propiedades_txt(p)) == 1
    p.teletransportar(l.x, l.y)
    menus_juego.lugar(p, l)
    elegir(robot, "Comprar el negocio")
    for _ in range(3):                                      # la confirmación del precio, si el mercado la pide
        if l.id in p.j.propiedades:
            break
        m = robot.app.pila[-1]
        if isinstance(m, Menu) and any(texto(o).startswith("Sí") for o in m.opciones):
            elegir(robot, "Sí")
        else:
            robot.tecla(pygame.K_RETURN)
    assert l.id in p.j.propiedades, robot.dicho()[-300:]
    assert "con papeles y todo" in robot.dicho() or "legalmente" in robot.dicho()
    assert not locales.es_tomado(p, l)
    assert locales.tomados(p) == [] and locales.propiedades_txt(p) == []
    e = locales.estado(p, l)
    assert e["modo"] == "comprado" and "rencor" not in e and "dueno" not in e
    al_juego(robot)


def test_una_partida_que_ya_lo_tenia_doble_se_arregla_sola(robot):
    p = partida(robot)
    l = _negocio_tomable(p)
    locales.tomar(p, l, "conquista", elegir=False)
    p.j.propiedades.append(l.id)                            # así quedaba con la 1.8.6: comprado y tomado a la vez
    dinero = p.j.dinero
    locales.dia(p)
    assert p.j.dinero == dinero                              # el tributo del tomado ya no se cobra además del negocio
    assert locales.tomados(p) == [] and locales.estado(p, l)["modo"] == "comprado"
