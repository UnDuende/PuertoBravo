"""Issue 141 (1.8.6): deportes que juegas tú: fútbol con la liga del barrio, surf y tu caballo."""
import pygame
import pytest

from ayudas.menus import elegir
from juego import config, deportes as DP


def _elegir_todo(robot, primero=True, tope=20):
    """Contesta los menús que se van abriendo, siempre con la primera opción."""
    from juego.menus import Menu
    for _ in range(tope):
        m = robot.app.pila[-1]
        if not isinstance(m, Menu) or m is robot.app.pila[0] or m.escapable:
            return
        m.opciones[0].accion()


def test_la_opcion_existe():
    assert config.POR_DEFECTO["deportes"] is True


def test_un_partido_de_futbol_y_la_liga(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    l = p.lugares["club_deportivo_pb"]
    assert any("fútbol" in o.texto for o in dp.opciones_lugar(l))
    antes = p.j.stats.get("partidos_futbol", 0)
    dp.partido()
    _elegir_todo(robot)
    assert p.j.stats["partidos_futbol"] == antes + 1 and "Final del partido" in robot.dicho()
    p.j.dinero = 1000
    assert "Te apuntas" in dp.apuntarse() and p.j.deportes.liga


@pytest.mark.parametrize(("personaje", "deportes", "vida", "visible"), [
    ("Dani", True, None, True),
    ("Nerea", True, None, True),
    ("Dani", False, None, False),
    ("Dani", True, "no", False),
    ("Dani", True, "privado", True),
])
def test_el_futbol_sale_al_entrar_en_la_alameda(robot, personaje, deportes, vida, visible):
    p = robot.nueva_partida(personaje=personaje, genero="m" if personaje == "Nerea" else "h")
    p.cfg["deportes"] = deportes
    l = p.lugares["club_deportivo_pb"]
    p.j.x, p.j.y = l.x, l.y
    p.en_servidor = vida is not None
    if p.en_servidor:
        p.sv = {"info": {"contenido": {"sis": {"vida": vida}}}}
    try:
        robot.tecla(pygame.K_RETURN)
        menu = robot.app.pila[-1]
        assert menu.titulo.startswith(l.nombre)
        textos = [o.texto for o in menu.opciones]
        assert "Jugar al tenis" in textos
        assert "Carreras deportivas: inscribirte" in textos
        amistoso = "Jugar un partido de fútbol con amigos"
        assert textos.count(amistoso) == int(visible)
        assert any(t.startswith("Apuntarte a la liga del barrio:") for t in textos) is visible
        if visible and not p.en_servidor:
            elegir(robot, amistoso, tecla=pygame.K_F1)
            assert "Jugada a jugada" in robot.dicho()
            elegir(robot, amistoso)
            assert "Chutar a puerta" in [o.texto for o in robot.app.pila[-1].opciones]
    finally:
        p.en_servidor = False
        p.sv = None


def test_surf_ola_a_ola(robot):
    p = robot.nueva_partida()
    p.j.dinero = 100
    p.sis.deportes.surf()
    _elegir_todo(robot)
    assert "olas cogidas" in robot.dicho()


def test_el_caballo_pide_clases_cuidados_y_se_monta(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    p.j.dinero = 100000
    assert "clases" in dp.comprar_caballo()
    for _ in range(3):
        dp.clase_caballo()
    assert "Ya tienes caballo" in dp.comprar_caballo("Lucero")
    assert any("Montar a Lucero" in o.texto for o in dp.opciones_lugar(p.lugares["vs_coto"]))
    assert "Lucero" in dp.montar()
    dinero = p.j.dinero + p.j.banco
    dp._al_dia(p.dia + 1)
    assert p.j.dinero + p.j.banco == dinero - DP.AJ.entero("cuadra_dia")
