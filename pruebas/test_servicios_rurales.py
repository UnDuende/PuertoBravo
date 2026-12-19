"""Pruebas de los servicios rurales y el voluntariado del pueblo (servicios_rurales.py): se llega desde la cooperativa,
cuestan horas y a veces dinero, suben el prestigio entre los vecinos y el de la cooperativa, respetan la espera entre
veces, se apagan en Opciones y van con la vida diaria también en línea."""
import pytest

from juego import menus_juego
from ayudas import elegir, partida


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.personas = []
    robot.frames(1)
    return l


def _granja(robot, **opciones):
    p = partida(robot, dinero=5000, **opciones)
    p.j.mundo_vida.granja = True
    p.dia = 20
    return p


def test_datos_y_opciones():
    from juego import config
    assert config.POR_DEFECTO["servicios_rurales"] is True


def test_servicios_en_la_cooperativa_y_prestigio(robot):
    p = _granja(robot)
    ss = p.sis.servicios_rurales
    assert ss.si()
    ids = {x["id"] for x in ss.servicios()}
    assert {"clinica_rural", "veterinario", "comedor_escolar", "banco_alimentos", "bomberos_voluntarios",
            "patrulla_forestal", "limpieza_rios", "replantar", "invasoras", "fauna", "escuela_agraria",
            "cooperativa_voto", "fiesta_cosecha", "biblioteca_movil"} <= ids
    l = _ir(robot, p, "vs_cooperativa")
    menus_juego.lugar(p, l)
    elegir(robot, "Servicios y voluntariado del pueblo")
    ciud = p.j.ciudadania
    dinero = p.j.dinero
    dia = p.dia
    elegir(robot, "Limpiar la ribera del río y la costa")
    assert p.j.ciudadania == pytest.approx(ciud + 2.0)
    assert p.j.campo_vida.coop == 2 and p.dia == dia
    assert p.j.dinero == dinero
    assert p.j.servicios_rurales.stats["labores"] == 1
    assert ss.puedo("limpieza_rios") == 4
    elegir(robot, "Volver")


def test_coste_espera_y_sin_dinero(robot):
    p = _granja(robot)
    ss = p.sis.servicios_rurales
    p.dia = 20
    dinero = p.j.dinero
    assert ss.prestar("comedor_escolar")
    assert p.j.dinero == dinero - 60
    assert ss.puedo("comedor_escolar") == 4
    assert not ss.prestar("comedor_escolar")
    p.dia += 4
    p.j.dinero = 0
    assert not ss.prestar("comedor_escolar")
    assert ss.puedo("comedor_escolar") == 0
    p.j.dinero = 100
    assert ss.prestar("comedor_escolar")
    assert p.j.dinero == 40


def test_sin_campo_vida_y_apagado_en_opciones(robot):
    p = _granja(robot, campo_vida=False)
    ss = p.sis.servicios_rurales
    assert ss.si()
    ciud = p.j.ciudadania
    assert ss.prestar("clinica_rural")
    assert p.j.ciudadania == pytest.approx(ciud + 1.5)
    assert not p.sis.campo_vida.si()
    assert p.j.servicios_rurales.ultimos["clinica_rural"] == p.dia
    p.cfg["servicios_rurales"] = False
    assert not ss.si() and not ss.prestar("banco_alimentos")


def test_en_linea_con_vida_diaria(robot):
    from juego import contenido
    p = _granja(robot)
    from servidor import contenido as SC
    m = SC.matriz_de({"perfil_contenido": "rol_completo"})
    p.en_servidor = True
    p.sv = {"info": {"contenido": {"v": 1, "perfil": "rol_completo", "nivel": SC.nivel_de(m), "sis": m, "limites": {}},
                     "economia": {"tope": 1}}, "funciones": ["contenido"]}
    assert contenido.permite(p, "servicios_rurales")
    assert p.sis.servicios_rurales.si()