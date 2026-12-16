"""Con «El mundo se abre poco a poco», Isla Tortuga pide tener un barco (foro 1313 y 1317).

En la misión «Mercancía mojada» se zarpa de Cala Brava en una lancha de alquiler y se atraca en el Muelle de Isla
Tortuga: el juego decía «Aún no puedes ir a Isla Tortuga: hace falta tener un barco», bajaba al jugador del barco en
mitad del mar y la misión no se podía acabar. El barco que llevas cuenta como barco (tuyo, alquilado, robado o el de la
misión), la isla queda abierta al llegar, y adonde manda la misión en curso está siempre abierto.
"""
import pygame

import ayudas


def _mision(p, ident):
    return next(m for m in p.datos["misiones"] if m["id"] == ident)


def _al_mar_desde_cala_brava(robot, p):
    emb = p.lugares["cb_embarcadero"]
    if p.mundo.id != emb.mapa:
        p.cambiar_mapa(emb.mapa, emb.x, emb.y)
    p.j.x, p.j.y = emb.x, emb.y
    robot.frames(15)
    robot.tecla(pygame.K_RETURN)
    ayudas.elegir(robot, "Alquilar")
    assert p.mundo.id == "mar" and p.j.veh is not None and p.j.veh.modelo.get("barco"), robot.dicho()


def _atracar_en_la_isla(robot, p):
    mu = p.lugares["mar_isla"]
    p.j.veh.x, p.j.veh.y = mu.x, mu.y + 14
    p.j.veh.vel = 0
    robot.frames(15)
    robot.tecla(pygame.K_RETURN)


def test_mercancia_mojada_se_atraca_en_isla_tortuga_con_la_lancha_de_alquiler(robot):
    p = ayudas.partida(robot, dinero=5000, mundo_se_abre=True)
    ayudas.camino_corto(robot.app)
    p.j.barcos = []
    assert p.j.barco_actual is None
    assert "barco" in p.sis.mundo_abierto.cerrada("isla_tortuga")           # sin barco y sin misión, cerrada
    p.completadas.append("x01")
    p.iniciar_mision(_mision(p, "x02"))
    robot.saltar_dialogos()
    p.mision["paso"] = next(k for k, x in enumerate(p.mision["def"]["pasos"]) if x.get("lugar") == "it_cueva")
    _al_mar_desde_cala_brava(robot, p)
    _atracar_en_la_isla(robot, p)
    assert "hace falta tener un barco" not in robot.dicho()
    ayudas.elegir(robot, "Atracar")
    assert p.mundo.id == "isla_tortuga" and p.j.veh is None, robot.dicho()
    assert p.mision and p.mision["def"]["id"] == "x02"
    assert "hace falta tener un barco" not in robot.dicho()


def test_sin_mision_el_barco_que_llevas_cuenta_y_la_isla_queda_abierta(robot):
    p = ayudas.partida(robot, dinero=5000, mundo_se_abre=True)
    ayudas.camino_corto(robot.app)
    p.j.barcos = []
    _al_mar_desde_cala_brava(robot, p)
    assert p.sis.mundo_abierto.cerrada("isla_tortuga") == ""               # con la lancha de alquiler bajo los pies
    _atracar_en_la_isla(robot, p)
    ayudas.elegir(robot, "Atracar")
    assert p.mundo.id == "isla_tortuga" and p.j.veh is None, robot.dicho()
    assert "isla_tortuga" in p.j.mundo_abierto.abiertas                    # ya en tierra, sin barco, sigue abierta
    assert p.sis.mundo_abierto.cerrada("isla_tortuga") == ""


def test_una_localidad_cerrada_no_te_baja_del_barco_en_mitad_del_mar(robot, monkeypatch):
    p = ayudas.partida(robot, dinero=5000, mundo_se_abre=True)
    ayudas.camino_corto(robot.app)
    _al_mar_desde_cala_brava(robot, p)
    v = p.j.veh
    monkeypatch.setattr(p.sis.mundo_abierto, "cerrada", lambda mapa: "Aún no puedes ir a Isla Tortuga: hace falta algo." if mapa == "isla_tortuga" else "")
    _atracar_en_la_isla(robot, p)
    assert p.mundo.id == "mar" and p.j.veh is v                            # sigues a bordo
    assert robot.app.pila[-1] is p and "hace falta algo" in robot.dicho()


def test_adonde_manda_la_mision_en_curso_esta_abierto(robot):
    p = ayudas.partida(robot, mundo_se_abre=True)
    p.completadas = []
    destino = next(l for l in p.lugares.values() if l.mapa == "plataforma")
    assert p.sis.mundo_abierto.cerrada("plataforma")                       # pide haber completado misiones
    m = dict(_mision(p, "m01"), requiere=[], pasos=[{"tipo": "ir", "lugar": destino.id, "texto": "Ve allí."}])
    p.iniciar_mision(m)
    robot.saltar_dialogos()
    assert p.mision and p.sis.mundo_abierto.cerrada("plataforma") == ""
    assert p.sis.mundo_abierto.cerrada("san_lucero")                        # lo demás sigue como estaba
