"""Cómo quieres jugar: solo acción, vida completa o a tu gusto (perfil_juego.py). Se puede deshacer y no borra nada."""
import json

import pytest

from ayudas import elegir, partida, texto
from ayudas.menus import cambiar_opcion
from juego import asistente, config, menus_juego, menus_vida, mundo, opciones_dep, perfil_juego as PJ

CAMPO = "El campo: granja"


@pytest.fixture(autouse=True)
def _perfiles(datos_de_serie):
    PJ.configurar(mundo.cargar_datos(con_mods=False))


def _foto(cfg):
    return {k: v for k, v in cfg.v.items() if k not in ("perfil_juego", "perfil_previo")}


def test_los_datos_solo_ponen_opciones_que_existen():
    for ident in ("accion", "completa"):
        for k, v in PJ.PERFILES[ident]["valores"].items():
            assert PJ._valida(k, v), (ident, k, v)
    assert PJ.PERFILES["accion"]["valores"] == PJ._APAGAR


def test_solo_accion_apaga_y_a_mi_gusto_lo_devuelve(app):
    cfg = app.cfg
    cfg["vida_realista"], cfg["caza_furtiva"], cfg["sucesos_campo"] = True, "piezas", "muchos"
    antes = json.dumps(_foto(cfg), sort_keys=True)
    cfg["perfil_juego"] = "accion"
    assert not cfg["pareja_familiar"] and not cfg["granja"] and not cfg["vida_realista"] and cfg["sucesos_campo"] == "nunca" and not cfg["familia_prota"]
    assert cfg["sucesos"] and cfg["patrullas_calle"]
    cfg["perfil_juego"] = "gusto"
    assert json.dumps(_foto(cfg), sort_keys=True) == antes and not cfg["perfil_previo"]


def test_lo_que_se_cambia_a_mano_con_el_perfil_puesto_se_respeta(app):
    cfg = app.cfg
    cfg["sucesos_campo"] = "muchos"
    cfg["perfil_juego"] = "accion"
    cfg["sucesos_campo"] = "pocos"
    cfg["perfil_juego"] = "gusto"
    assert cfg["sucesos_campo"] == "pocos" and cfg["granja"]


def test_vida_completa_enciende_sin_pisar_tus_grados(app):
    cfg = app.cfg
    cfg["granja"], cfg["sucesos_campo"] = False, "muchos"
    cfg["perfil_juego"] = "completa"
    assert cfg["granja"] and cfg["vida_realista"] and cfg["tener_hijos"] and cfg["sucesos_campo"] == "muchos"
    cfg["perfil_juego"] = "accion"
    assert not cfg["granja"] and not cfg["tener_hijos"]
    cfg["perfil_juego"] = "gusto"
    assert not cfg["granja"] and not cfg["vida_realista"] and cfg["sucesos_campo"] == "muchos"


def test_se_guarda_y_se_puede_deshacer_otro_dia(app, tmp_path):
    cfg = app.cfg
    cfg["perfil_juego"] = "accion"
    otro = str(tmp_path / "config.json")
    with open(otro, "w", encoding="utf-8") as f:
        json.dump(cfg.v, f)
    otra = config.Config(otro)
    assert otra["perfil_juego"] == "accion" and not otra["granja"]
    otra["perfil_juego"] = "gusto"
    assert otra["granja"]


def _temas(p):
    menus_juego.movil(p)
    m = p.app.pila[-1]
    t = [texto(o) for o in m.opciones]
    p.app.cerrar(m)
    return t


@pytest.mark.parametrize("modo", ["lista", "categorias"])
def test_el_movil_esconde_lo_apagado(robot, modo):
    p = partida(robot, movil_categorias=modo)
    assert any(t.startswith(("Tus conocidos", "Tu gente:")) for t in _temas(p))
    p.cfg["perfil_juego"] = "accion"
    t = _temas(p)
    assert not any(x.startswith(("Tus conocidos", "Tu gente:", "Vida sentimental", "Vida social", CAMPO)) for x in t)
    assert any(x.startswith(("Mis vehículos", "Moverte")) for x in t)
    p.cfg["perfil_esconde"] = False
    assert any(x.startswith(("Tus conocidos", "Tu gente:")) for x in _temas(p))


def test_no_se_borra_nada_de_la_partida(robot):
    p = partida(robot)
    p.relacion("lucia").update(estado="pareja", afinidad=70)
    p.j.pareja = "lucia"
    p.j.conocidos.append({"nombre": "Ramona", "oficio": "panadera", "genero": "m", "amistad": 40})
    p.cfg["perfil_juego"] = "accion"
    p.dia_nuevo(p.dia + 1)
    robot.frames(60)
    assert p.j.pareja == "lucia" and len(p.j.conocidos) == 1 and not p.vida_sentimental() and not p.sis.por_contestar.pendientes()
    _empieza_una_fiesta(p)
    assert "Tu pareja" not in robot.dicho()
    p.cfg["perfil_juego"] = "gusto"
    assert p.vida_sentimental()
    _empieza_una_fiesta(p)
    assert "Tu pareja: «¿Vamos a la fiesta?" in robot.dicho()


def _empieza_una_fiesta(p):
    """La regla del mundo de tu pareja y las fiestas, sin azar que la pare."""
    p.sis.reglas._al_evento("empieza_fiesta", {}, azar=type("A", (), {"random": lambda s: 0.0})())


def test_con_el_contenido_para_adultos_solo_accion_tambien_apaga_la_vida_social(robot):
    p = partida(robot, adultos=True)
    assert p.vida_sentimental()
    p.cfg["perfil_juego"] = "accion"
    assert not p.vida_sentimental() and p.modo_adulto()
    p.cfg["pareja_familiar"] = True                          # la enciendes a mano: vuelve, y su sitio en el móvil también
    assert p.vida_sentimental()


def test_al_empezar_partida_se_elige_con_las_flechas(robot):
    import pygame
    menus_vida.elegir_personaje(robot.app)
    m = robot.app.pila[-1]
    m.i = next(k for k, o in enumerate(m.opciones) if texto(o).startswith("Cómo quieres jugar"))
    assert texto(m.opciones[m.i]).endswith("a mi gusto") and "solo acción" in m.opciones[m.i].ayuda.lower()
    robot.tecla(pygame.K_RIGHT)
    assert "solo acción" in robot.dicho() and not robot.app.cfg["granja"]


def test_en_el_asistente(robot):
    a = asistente.Asistente(robot.app)
    a.paso_juego()
    assert "paso 5 de 6" in robot.app.pila[-1].titulo
    elegir(robot, "Solo acción")
    assert robot.app.cfg["perfil_juego"] == "accion" and "paso 6 de 6" in robot.app.pila[-1].titulo


def test_en_opciones(robot):
    robot.nueva_partida()
    c = cambiar_opcion(robot, "perfil_juego", deshacer=False)
    assert (c.antes, c.despues, c.seccion) == ("gusto", "accion", "Vida, reputación y consecuencias")
    assert not robot.app.cfg["granja"]
    assert cambiar_opcion(robot, "perfil_esconde").despues is False


def test_cargar_las_opciones_de_una_partida_no_vuelve_a_aplicar_el_perfil(app):
    cfg = app.cfg
    cfg["granja"] = False                                    # apagada a mano, sin perfil
    foto = json.loads(json.dumps(opciones_dep.foto(cfg)))
    cfg["granja"] = True
    cfg["perfil_juego"] = "accion"
    opciones_dep.poner(app, foto)
    assert cfg["perfil_juego"] == "gusto" and not cfg["granja"] and cfg["huerto"] and not cfg["perfil_previo"]
