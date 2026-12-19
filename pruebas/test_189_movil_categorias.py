"""Issue 254: el móvil por categorías (opción «El móvil, por categorías», en El móvil y el portátil).

Una sola lista, de serie, como siempre; por categorías, cada tema es un submenú; y por categorías con lo de ahora arriba.
Escape vuelve a las categorías, lo que cierra el móvil cierra también la categoría, y vale igual en el portátil."""
import pygame

from juego import menus_juego, portatil as P
from juego.menus import Menu
from ayudas.menus import cambiar_opcion


def _partida(robot, modo):
    p = robot.nueva_partida()
    p.mision = None
    robot.app.cfg["movil_categorias"] = modo
    return p


def _textos(m):
    return [str(o.texto) for o in m.opciones]


def _cerrar(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.cerrar(robot.app.pila[-1])


def test_la_opcion_esta_en_su_seccion(robot):
    robot.nueva_partida()
    c = cambiar_opcion(robot, "movil_categorias")
    assert c.antes == "lista" and c.despues == "categorias"
    assert c.seccion == "El móvil y el portátil"
    assert "Escape vuelve a las categorías" in c.ayuda


def test_de_serie_una_sola_lista(robot):
    p = robot.nueva_partida()
    assert robot.app.cfg["movil_categorias"] == "lista"
    menus_juego.movil(p)
    t = _textos(robot.app.pila[-1])
    assert "Objetivo actual" in t and "Inventario" in t and "Estadísticas" in t
    assert not any(x.startswith("Lo de ahora:") for x in t)


def test_por_categorias_cada_tema_un_submenu(robot):
    p = _partida(robot, "categorias")
    menus_juego.movil(p)
    m = robot.app.pila[-1]
    t = _textos(m)
    assert "Inventario" not in t and "Objetivo actual" not in t
    cats = [x for x in t if x.split(":")[0] in ("Lo de ahora", "Moverte", "Tú", "Tu gente", "Trabajo y calle", "La ciudad")]
    assert len(cats) >= 6, t
    assert any(x.startswith("Jugar con amigos, estadísticas y trucos.") for x in t)
    assert t[-2].startswith("Aplicaciones de tus aparatos") and t[-1] == "Volver"
    # abrir «Tú»: está el inventario; Escape vuelve a las categorías
    m.i = next(k for k, x in enumerate(t) if x.startswith("Tú:"))
    robot.tecla(pygame.K_RETURN)
    sub = robot.app.pila[-1]
    assert isinstance(sub, Menu) and sub is not m
    assert sub.titulo.startswith("Tú:")
    ts = _textos(sub)
    assert "Inventario" in ts and "Propiedades" in ts and ts[-1] == "Volver"
    n = int(t[m.i].split(". ")[-1].split()[0])
    assert n == len(ts) - 1                                      # dice cuántas aplicaciones tiene
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is m


def test_lo_que_cierra_el_movil_cierra_tambien_la_categoria(robot):
    p = _partida(robot, "categorias")
    menus_juego.movil(p)
    m = robot.app.pila[-1]
    m.i = next(k for k, x in enumerate(_textos(m)) if x.startswith("Moverte:"))
    robot.tecla(pygame.K_RETURN)
    sub = robot.app.pila[-1]
    sub.i = next(k for k, x in enumerate(_textos(sub)) if x == "Dónde está mi vehículo")
    robot.tecla(pygame.K_RETURN)
    assert m not in robot.app.pila and sub not in robot.app.pila
    assert robot.app.pila[-1] is p


def test_con_lo_de_ahora_arriba(robot):
    p = _partida(robot, "categorias_ahora")
    menus_juego.movil(p)
    t = _textos(robot.app.pila[-1])
    for x in ("Objetivo actual", "Llamar al 112, emergencias", "Misiones disponibles"):
        assert x in t
    assert any(x.startswith("Agenda:") for x in t)
    assert not any(x.startswith("Lo de ahora:") for x in t)
    assert t.index("Objetivo actual") < next(k for k, x in enumerate(t) if x.startswith("Moverte:"))
    assert "Inventario" not in t


def test_tambien_en_el_portatil(robot):
    p = _partida(robot, "categorias")
    P.estado(p).update(modelo="teclea_14", bateria=100.0, donde="")
    menus_juego.movil(p, aparato="portatil")
    m = robot.app.pila[-1]
    t = _textos(m)
    assert m.titulo.startswith("Portátil")
    assert any(x.startswith("Moverte:") for x in t) and "Inventario" not in t
    m.i = next(k for k, x in enumerate(t) if x.startswith("Tú:"))
    robot.tecla(pygame.K_RETURN)
    assert "Inventario" in _textos(robot.app.pila[-1])
    _cerrar(robot)
