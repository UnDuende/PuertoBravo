"""Las peleas clandestinas (ring_calle.py): de noche en la trastienda de una taberna, a puñetazos con el combate de siempre;
la bolsa bien dicha y pagada, la redada, y la denuncia en la comisaría, que precinta el ring y no se cobra dos veces."""
import json
import os
import random

from juego import config, contenido, menus_lugar, opciones_dep, ring_calle as RC, rutas
from juego.formato import euros
from juego.menus import Menu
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


def _ganar(robot, p):
    """Gana a puñetazos los asaltos de la pelea que hay en marcha."""
    for _ in range(5):
        robot.frames(5)
        if not p.mision:
            break
        rivales = [e for e in p.mision["enemigos"] if not e.muerto]
        assert p.mision["def"].get("solo_punos") and len(rivales) <= 1
        for e in rivales:
            p.danar_persona(e, 5000)
        robot.frames(5)
    robot.saltar_dialogos()


def test_la_opcion_los_datos_y_el_editor(robot):
    assert config.POR_DEFECTO["ring_calle"] == "normal" and config.OPCIONES["ring_calle"] == ["normal", "suave", "no"]
    assert "ring_calle" in opciones_dep.FOTO and contenido.SISTEMAS["ring_calle"] == "delitos"
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["ring_calle"][0]) == set(RC.AJ._n) | set(RC.AJ._l) | {"id"}
    assert all(x["premio"] > x["entrada"] and x["rivales"] for x in d["luchas_ring"])
    from editor import esquema
    assert {"ajuste_ring_calle", "lucha_ring"} <= set(esquema.ESQUEMAS)
    robot.nueva_partida()
    seccion = next(t for t, claves in secciones_del_menu(robot) if "ring_calle" in claves)
    assert seccion.startswith("La calle") and "policía" in opciones_del_menu(robot)["ring_calle"].ayuda


def test_el_ring_esta_en_la_taberna_de_noche_y_la_pelea_es_a_punetazos(robot):
    p = partida(robot, dinero=1000)
    RC.AJ.n["redada_pct"] = 0
    l = _ir(robot, p, "mf_taberna", 12)
    assert not p.sis.ring_calle.opciones_lugar(l)                 # de día, nada
    p.reloj = 23 * 60.0
    menus_lugar.lugar(p, l)
    elegir(robot, "Bajar al ring clandestino")
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo.startswith("El ring clandestino de")
    assert texto(m.opciones[0]) == "Una pelea a puño limpio: pones 50 euros y la bolsa es de 250 euros"
    elegir(robot, "Una pelea a puño limpio")
    assert p.mision and p.j.dinero == 950 and p.mision["def"]["solo_punos"] and not p.mision["def"].get("arena")
    reputacion = p.j.reputacion
    _ganar(robot, p)
    assert p.j.stats.get("ring_callejera") == 1 and p.j.dinero == 950 + 250, robot.dicho()
    assert "Te llevas la bolsa: 250 euros." in robot.dicho() and p.j.reputacion > reputacion
    assert p.sis.ring_calle.pelear(l, "callejera") == "Esta noche ya has peleado. Vuelve otra noche."
    p.dia += 1
    assert RC.AJ.frase("frases_clausurado").split("{")[0] not in (p.sis.ring_calle.pelear(l, "jaula") or "")


def test_la_redada_deja_sin_bolsa_y_con_la_busqueda_encima(robot):
    p = partida(robot, dinero=1000)
    RC.AJ.n["redada_pct"] = 100
    l = _ir(robot, p, "mf_taberna", 23)
    p.sis.ring_calle.pelear(l, "callejera")
    _ganar(robot, p)
    assert p.j.dinero == 950 and p.j.puntos_busqueda > 0 and "¡La policía!" in robot.dicho()


def test_la_denuncia_precinta_el_ring_y_no_se_cobra_dos_veces(robot):
    p = partida(robot, dinero=0)
    RC.AJ.n["represalia_pct"] = 100
    rc = p.sis.ring_calle
    ring = p.lugares["mf_taberna"]
    comisaria = _ir(robot, p, "mf_comisaria", 12)
    assert not rc.opciones_lugar(comisaria)                       # no conoces ningún ring
    p.j.ring_calle.conocidos.append(ring.id)
    prestigio = p.j.ciudadania
    menus_lugar.lugar(p, comisaria)
    elegir(robot, "Denunciar el ring clandestino de " + ring.nombre)
    assert p.j.dinero == RC.AJ.entero("recompensa_denuncia") and p.j.ciudadania > prestigio
    assert "Esa misma noche lo precintan" in robot.dicho() and euros(RC.AJ.entero("recompensa_denuncia")) in robot.dicho()
    assert not rc.opciones_lugar(comisaria) and rc.denunciar(ring.id) == "Ese ring ya está precintado."
    assert p.j.dinero == RC.AJ.entero("recompensa_denuncia")
    p.reloj = 23 * 60.0
    assert rc.pelear(ring, "callejera").startswith("El ring está precintado por la policía")
    salud = p.j.salud = 100.0
    rc._al_dia(p.dia + 1, azar=random.Random(1))
    assert p.j.salud == salud - RC.AJ.entero("represalia_dano") and "se han enterado de quién los denunció" in robot.dicho()
    p.dia += RC.AJ.entero("cierre_dias")
    assert [texto(o) for o in rc.opciones_lugar(comisaria)] == ["Denunciar el ring clandestino de " + ring.nombre]


def test_con_no_no_hay_ring(robot):
    p = partida(robot)
    l = _ir(robot, p, "mf_taberna", 23)
    assert p.sis.ring_calle.opciones_lugar(l)
    p.cfg["ring_calle"] = "no"
    assert not p.sis.ring_calle.opciones_lugar(l)
