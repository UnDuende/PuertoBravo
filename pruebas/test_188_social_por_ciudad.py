"""La vida social enseña a la gente por conocer de la localidad donde estás y deja elegir otra ciudad o barrio.
Los contactos que ya tienes siguen siempre en el móvil, también cuando estás fuera."""
import pygame

from juego import menus_adultos
from juego.menus import Menu


def _activar(robot):
    robot.app.cfg["adultos"] = True
    robot.app.aplicar_adultos()


def _elegir(robot, texto):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()
    for k, o in enumerate(m.opciones):
        if texto.lower() in o.texto.lower():
            m.i = k
            robot.tecla(pygame.K_RETURN)
            return
    raise AssertionError(f"no hay opción «{texto}» en {[o.texto for o in m.opciones]}")


def _textos(p):
    return [o.texto for o in p.app.pila[-1].opciones]


def _ir(p, lugar):
    l = p.lugares[lugar]
    p.cambiar_mapa(l.mapa, l.x, l.y)


def test_solo_ensena_gente_por_conocer_de_la_localidad(robot):
    p = robot.nueva_partida()
    _activar(robot)
    p.cfg["vida_en_persona"] = False
    _ir(p, "chiringuito")
    menus_adultos.vida_social(p)
    textos = _textos(p)
    assert any("Ciudad y barrio: Aquí, en Puerto Bravo" in t for t in textos)
    assert any("Presentarte a Lucía" in t for t in textos)
    assert any("Gimnasio El Yunque" in t for t in textos)
    assert not any("Bocatería Campus" in t for t in textos)          # San Lucero
    assert not any("Cofradía de pescadores" in t for t in textos)    # Cala Brava


def test_al_cambiar_de_localidad_cambia_la_gente(robot):
    p = robot.nueva_partida()
    _activar(robot)
    p.cfg["vida_en_persona"] = False
    _ir(p, "sl_bocateria")
    menus_adultos.vida_social(p)
    textos = _textos(p)
    assert any("Ciudad y barrio: Aquí, en San Lucero" in t for t in textos)
    assert any("Presentarte a Noa" in t for t in textos)
    assert not any("Chiringuito El Espeto" in t for t in textos)


def test_la_ciudad_y_el_barrio_se_eligen_desde_la_lista(robot):
    p = robot.nueva_partida()
    _activar(robot)
    p.cfg["vida_en_persona"] = False
    _ir(p, "sl_bocateria")
    menus_adultos.vida_social(p)
    _elegir(robot, "Ciudad y barrio")
    assert any("San Lucero" in t for t in _textos(p))
    _elegir(robot, "Puerto Bravo:")
    assert "Puerto Bravo: elige el barrio" in p.app.pila[-1].titulo
    _elegir(robot, "Playa Dorada")
    textos = _textos(p)
    assert any("Ciudad y barrio: Puerto Bravo, Playa Dorada" in t for t in textos)
    assert any("Chiringuito El Espeto" in t for t in textos)
    assert not any("Gimnasio El Yunque" in t for t in textos)        # otro barrio de Puerto Bravo
    _elegir(robot, "Ciudad y barrio")
    _elegir(robot, "Puerto Bravo:")
    _elegir(robot, "Toda la ciudad")
    textos = _textos(p)
    assert any("Ciudad y barrio: Puerto Bravo" in t for t in textos)
    assert any("Chiringuito El Espeto" in t for t in textos)
    assert any("Gimnasio El Yunque" in t for t in textos)


def test_los_contactos_siguen_en_el_movil_aunque_estes_fuera(robot):
    p = robot.nueva_partida()
    _activar(robot)
    p.cfg["vida_en_persona"] = False
    p.relacion("lucia")["afinidad"] = 20
    _ir(p, "sl_bocateria")
    menus_adultos.vida_social(p)
    assert any("Lucía" in t and "en Puerto Bravo" in t for t in _textos(p))

def test_con_la_opcion_todas_sale_toda_la_gente_como_antes(robot):
    p = robot.nueva_partida()
    _activar(robot)
    p.cfg["vida_en_persona"] = False
    p.cfg["social_por_ciudad"] = "todas"
    _ir(p, "chiringuito")
    menus_adultos.vida_social(p)
    textos = _textos(p)
    assert not any("Ciudad y barrio" in t for t in textos)
    assert any("Bocatería Campus" in t for t in textos)              # San Lucero
    assert any("Gimnasio El Yunque" in t for t in textos)            # Puerto Bravo
