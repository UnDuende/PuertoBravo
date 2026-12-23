"""Foro 1047 (1.8.5): el negocio que le regalas a tu pareja para su sueño es suyo de verdad, y los tuyos también reciben
en los tiroteos (banda_heridos.py)."""
import random

import pytest

from juego import locales, menus_lugar, suenos as SN
from juego.entidades import Persona
from test_183_foro856_social import _partida, _persona, azar  # noqa: F401


def _textos(p):
    m = p.app.pila[-1]
    return [o.texto if isinstance(o.texto, str) else o.texto() for o in m.opciones]


@pytest.mark.parametrize("como", ["tomado", "comprado"])
def test_el_negocio_regalado_es_suyo(robot, azar, como):
    p = _partida(robot)
    pers, _ = _persona(p, afinidad=80, pareja=True)
    p.sn_actual(pers)
    p.sn(pers["id"])["actual"] = "bar_propio"
    if como == "tomado":
        l = next(x for x in p.mundo.lugares.values() if x.tipo in ("bar", "taberna") and locales.clase_de(p, x))
        locales.tomar(p, l, "amenaza", elegir=False)               # te paga tributo cada noche
    else:
        l = p.lug("bar_puerto")
        p.j.propiedades.append(l.id)
    azar(0.999)
    ok, _ = p.sn_dar_negocio(pers, l)
    assert ok and SN.regalado_a(p, l) == pers["nombre"]
    assert l.id not in p.j.locales and l.id not in p.j.propiedades and p.ced_tipo(l) is None
    assert locales.dueno_de(p, l) == pers["nombre"]                 # el dueño que se nombra es ella, no el de antes
    dinero = p.j.dinero
    locales.dia(p)
    assert p.j.dinero == dinero                                     # ni tributo ni ingresos: lo que da es suyo
    p.j.x, p.j.y = l.x, l.y
    menus_lugar.lugar(p, l)
    textos = " | ".join(_textos(p))
    assert pers["nombre"] in textos and "se lo regalaste" in textos
    assert "Presionar al dueño" not in textos and "Comprar el negocio" not in textos and "quedarte con el local" not in textos


def _tiroteo(robot, modo):
    p = robot.nueva_partida()
    p.cfg["banda_heridos"] = modo
    a = p.crear_aliado()
    e = Persona("enemigo", a.x + 3, a.y)
    e.punteria = 1.0
    return p, a, e


def test_los_tuyos_reciben_y_caen_noqueados(robot, monkeypatch):
    p, a, e = _tiroteo(robot, "noqueados")
    monkeypatch.setattr(random, "random", lambda: 0.0)
    assert p.sis.heridos.disparo_a_los_tuyos(e, {"dano": 60}, 50.0, 30.0)
    assert 0 < a.salud < 140
    while not p.sis.heridos.noqueado(a):
        p.sis.heridos.herir(a, 60)
    assert a.salud == 0 and not a.muerto and "fuera de combate" in robot.dicho()
    assert p.sis.heridos.paso(a, 1.0)                               # en el suelo: ni anda ni dispara
    p.sis.heridos.herir(a, 60)
    assert not a.muerto                                             # con noqueados nunca muere por esto
    for _ in range(200):
        if not p.sis.heridos.paso(a, 1.0):
            break
    assert not p.sis.heridos.noqueado(a) and a.salud > 0 and "se levanta" in robot.dicho()


def test_el_botiquin_le_levanta_y_en_realista_puede_morir(robot, monkeypatch):
    p, a, e = _tiroteo(robot, "realista")
    p.sis.heridos.herir(a, 1000)
    assert p.sis.heridos.noqueado(a)
    a.salud = 90.0                                                  # le curas con un botiquín
    assert not p.sis.heridos.paso(a, 0.1) and "botiquín" in robot.dicho()
    p.sis.heridos.herir(a, 1000)
    p.sis.heridos.herir(a, 10)                                      # le rematan en el suelo
    assert a.muerto and "baja" in robot.dicho()


def test_con_no_solo_te_disparan_a_ti(robot, monkeypatch):
    p, a, e = _tiroteo(robot, "no")
    monkeypatch.setattr(random, "random", lambda: 0.0)
    assert not p.sis.heridos.disparo_a_los_tuyos(e, {"dano": 60}, 50.0, 30.0)
    assert a.salud == 140


# ====================================================================== quien trabaja en el negocio que le regalaste está allí (1.8.9, foro)
def test_con_su_negocio_se_habla_con_ella_alli_y_no_en_su_trabajo_de_antes(robot, azar):
    from juego import encuentros, menus_juego, sistemas
    p = _partida(robot)
    pers, _ = _persona(p, afinidad=80)
    monto = p.lug(pers["lugar"])
    nuevo = next(x for x in p.mundo.lugares.values() if x.tipo in ("bar", "taberna") and x.id != monto.id and locales.clase_de(p, x))
    p.cfg["horarios"] = "apagado"
    assert encuentros.presente(p, pers) and pers in sistemas.personas_aqui(p, monto) and pers not in sistemas.personas_aqui(p, nuevo)
    locales.tomar(p, nuevo, "amenaza", elegir=False)
    p.sn_actual(pers)
    p.sn(pers["id"])["actual"] = "bar_propio"
    azar(0.999)
    assert p.sn_dar_negocio(pers, nuevo)[0]
    assert pers in sistemas.personas_aqui(p, nuevo) and pers not in sistemas.personas_aqui(p, monto)
    aqui = "{} está aquí".format(pers["nombre"])
    for l, esta in ((nuevo, True), (monto, False)):
        p.teletransportar(l.x, l.y)
        menus_juego.lugar(p, l)
        assert any(t.startswith(aqui) for t in _textos(p)) is esta, l.id
        while p.app.pila[-1] is not p:
            p.app.cerrar(p.app.pila[-1])
        assert encuentros.juntos(p, pers) is esta
    # y al salir contigo desde allí, «donde estaba» es su negocio
    p.teletransportar(nuevo.x, nuevo.y)
    assert sistemas.empezar_paseo(p, pers) and p.acompanante["lugar"] == nuevo.id
