"""Los sucesos nuevos del tren y el tranvía (juego/ferrocarril_sucesos.py): la niebla, las obras, alguien en un paso a nivel
y la pelea a bordo, jugados con las teclas de la cabina; el sorteo, el horario, las opciones y los datos."""
import random

import pygame
import pytest

from juego import config, ferrocarril as F, ferrocarril_sucesos as S, opciones_dep as dep
from ayudas.menus import cambiar_opciones
from test_180_tren import _partida, _tren_en_marcha, datos_de_serie     # noqa: F401


def _def(tipo):
    return next(x for x in F.SUCESOS if x["tipo"] == tipo)


def _con(robot, tipo, s, **mas):
    """Un tren en marcha por una vía de 9 kilómetros, sin curvas, señales ni pasos, con ese suceso en el metro s."""
    p = _partida(robot)
    c = _tren_en_marcha(robot, p)
    c.R["curvas"], c.R["pasos"], c.R["senales"] = [], [], []
    c.en_anden = False
    c.R["paradas"][1]["s"] = c.R["largo"] = 9000.0               # la estación, bien lejos de lo que se prueba
    c.R["zonas"] = [(0.0, 9500.0, 120.0, "tramo")]
    e = dict({"def": _def(tipo), "tipo": tipo, "s": float(s), "fin": float(s), "estado": "espera"}, **mas)
    if tipo in ("niebla", "obras"):
        e["fin"] = s + S.AJS(tipo + "_largo")
        e["bocina"] = False
        c.R["zonas"].append((e["s"], e["fin"], S.AJS(tipo + "_limite"), tipo))
    c.sucesos = [e]
    return p, c, e


def _hasta(robot, cond, segundos=60):
    for _ in range(segundos * 30):
        if cond():
            return
        robot.frames(1)
    raise AssertionError(robot.dicho()[-900:])


@pytest.fixture
def azar():
    antes = dict(S.AJS.n)
    yield S.AJS.n
    S.AJS.n.clear()
    S.AJS.n.update(antes)


# ====================================================================== las opciones y el sorteo
def test_las_opciones_estan_en_su_seccion_con_su_ayuda(robot):
    claves = ("tren_sucesos", "tren_sucesos_graves")
    assert config.POR_DEFECTO["tren_sucesos"] == "normal" and config.POR_DEFECTO["tren_sucesos_graves"] is True
    assert all(k in dep.FOTO for k in claves)
    _partida(robot)
    for k, c in cambiar_opciones(robot, claves).items():
        assert c.ayuda and len(c.ayuda) > 60 and c.seccion.startswith("Movimiento y conducción"), k


def _sorteo(p, cfg, veces=80):
    linea = next(x for x in F.LINEAS if x["id"] == "regional_costa")
    out = []
    for n in range(veces):
        rng = random.Random(n)
        R = F.recorrido_tren(p, linea, F.sentidos(p, linea, "puerto_bravo")[0][:2], "trabajo", rng)
        out.append((R, F.plan_sucesos(R, "pasajeros", "trabajo", rng, dict(config.POR_DEFECTO, **cfg))))
    return out


def test_cuantos_salen_lo_dice_la_opcion_y_todos_tienen_su_sitio(robot, datos_de_serie):     # noqa: F811
    p = _partida(robot)
    cuenta = {v: sum(len(e) for _, e in _sorteo(p, {"tren_sucesos": v})) for v in config.OPCIONES["tren_sucesos"]}
    assert cuenta["no"] == 0 < cuenta["pocos"] < cuenta["normal"] < cuenta["muchos"], cuenta
    vistos = set()
    for R, sucesos in _sorteo(p, {"tren_sucesos": "muchos"}):
        mios = [e for e in sucesos if e["tipo"] in S.CON_SITIO]
        vistos |= {e["tipo"] for e in sucesos}
        for e in mios:
            assert all(st["s"] < e["s"] - S.AJS("parada_lejos_m") + 1 or st["s"] > e["fin"] + S.AJS("parada_lejos_m") - 1 for st in R["paradas"])
            assert all(o is e or o["fin"] < e["s"] or o["s"] > e["fin"] for o in mios)
    assert set(S.TIPOS) <= vistos
    sin = {e["tipo"] for _, ss in _sorteo(p, {"tren_sucesos": "muchos", "tren_sucesos_graves": False}) for e in ss}
    assert not sin & set(S.GRAVES) and "niebla" in sin


def test_el_horario_cuenta_con_la_niebla(robot, datos_de_serie):     # noqa: F811
    p = _partida(robot)
    linea = next(x for x in F.LINEAS if x["id"] == "regional_costa")
    R = F.recorrido_tren(p, linea, F.sentidos(p, linea, "puerto_bravo")[0][:2], "trabajo", random.Random(7))
    F.horario(R, R["modelo"])
    antes = R["paradas"][1]["prevista"]
    assert S.preparar({"def": _def("niebla"), "tipo": "niebla", "s": R["largo"] / 2, "estado": "espera"}, R, [], random.Random(1))
    F.horario(R, R["modelo"])
    assert R["paradas"][1]["prevista"] > antes + 5


# ====================================================================== la niebla y las obras
@pytest.mark.parametrize("con_bocina", (True, False))
def test_la_niebla_se_avisa_baja_el_limite_y_pide_bocina(robot, datos_de_serie, con_bocina):     # noqa: F811
    p, c, e = _con(robot, "niebla", 3000)
    c.s, c.v = 2000.0, 15.0
    robot.frames(5)
    assert e["estado"] == "dicho" and "niebla" in robot.dicho().lower() and "60" in robot.dicho()
    robot.tecla(pygame.K_TAB)
    assert "niebla" in robot.app.voz.registro[-1]
    c.s = 2995.0
    if con_bocina:
        robot.tecla(pygame.K_h)
    robot.frames(30)
    assert c.limite() == 60 and c.vivos.bucles and c.vivos.factor_aviso(c.s + 100) < 1 == c.vivos.factor_aviso(e["fin"] + 500)
    suavidad = c.suavidad
    c.s = e["fin"] - 1
    robot.frames(10)
    dicho = " ".join(robot.app.voz.registro)
    assert "Sales de la niebla" in dicho and ("sin tocar la bocina" in dicho) is not con_bocina and (c.suavidad < suavidad) is not con_bocina
    c.s = e["fin"] + 1500
    robot.frames(2)
    assert e["estado"] == "ido" and not c.vivos.bucles


@pytest.mark.parametrize("con_bocina", (True, False))
def test_en_las_obras_hay_que_avisar_a_los_obreros(robot, datos_de_serie, con_bocina):     # noqa: F811
    p, c, e = _con(robot, "obras", 3000)
    c.s, c.v = 2500.0, 9.0
    robot.frames(2)
    assert "bocina" in robot.dicho()
    if con_bocina:
        robot.tecla(pygame.K_h)
    c.s = 2998.0
    robot.frames(15)
    assert c.limite() == S.AJS("obras_limite")
    assert c.multas == (0 if con_bocina else S.AJS("obras_multa"))
    assert ("se apartan" if con_bocina else "nadie les ha avisado") in robot.dicho()


# ====================================================================== alguien en el paso a nivel
def _persona(robot, s=3000):
    pn = {"s": float(s), "nombre": "el molino", "bocina": False, "avisos": set(), "pasado": False}
    p, c, e = _con(robot, "persona_paso", s, quien="una ciclista", paso=pn)
    c.R["pasos"] = [pn]
    return p, c, e


@pytest.mark.parametrize("mercancias", (False, True))
def test_el_aviso_da_tiempo_a_parar_y_parado_se_aparta(robot, datos_de_serie, mercancias):     # noqa: F811
    p, c, e = _persona(robot)
    if mercancias:
        c.mod = dict(F.modelo_de_tipo("mercancias"))
    c.s, c.v = 1500.0, 80 / 3.6
    _hasta(robot, lambda: e["estado"] == "en_via")
    assert "ciclista" in robot.dicho()
    robot.frames(90)                                             # tres segundos en reaccionar
    for _ in range(c.N):
        robot.tecla(pygame.K_DOWN)
    _hasta(robot, lambda: c.v < 0.05, 120)
    assert c.s < 3000 and c.multas == 0
    c.s = 2850.0
    _hasta(robot, lambda: e["estado"] == "ido", 20)
    assert c.multas == 0


def test_la_bocina_lo_aparta_o_dice_que_hay_que_parar_y_no_vale_insistir(robot, datos_de_serie, azar):     # noqa: F811
    azar["persona_aparta_pct"] = 100
    p, c, e = _persona(robot)
    c.s, c.v = 2400.0, 10.0
    robot.frames(2)
    robot.tecla(pygame.K_h)
    assert e["estado"] == "ido"
    azar["persona_aparta_pct"] = 0
    e["estado"], e["oida"] = "en_via", False
    robot.tecla(pygame.K_h)
    assert e["estado"] == "en_via" and ("para antes de" in robot.app.voz.registro[-1] or "Hay que parar" in robot.app.voz.registro[-1])
    azar["persona_aparta_pct"] = 100
    robot.tecla(pygame.K_h)
    assert e["estado"] == "en_via"


def test_si_no_frenas_salta_en_el_ultimo_segundo_y_es_falta_grave(robot, datos_de_serie):     # noqa: F811
    p, c, e = _persona(robot)
    c.R["pasos"][0]["bocina"] = True
    c.s, c.v = 2990.0, 15.0
    quejas = c.quejas
    robot.frames(60)
    assert e["estado"] == "ido" and c.multas == S.AJS("persona_multa") and c.quejas == quejas + 1
    assert "falta grave" in robot.dicho()


# ====================================================================== la pelea
def _pelea(robot):
    p, c, e = _con(robot, "pelea", 1500)
    c.s, c.v = 1501.0, 8.0
    robot.frames(2)
    assert e["estado"] == "activo" and "puesto de mando" in robot.dicho() and c.vivos.bucles
    return p, c, e


def test_la_pelea_se_calma_por_megafonia_o_no(robot, datos_de_serie, azar):     # noqa: F811
    azar["pelea_calma_pct"] = 100
    p, c, e = _pelea(robot)
    robot.tecla(pygame.K_a)
    assert e["estado"] == "ido" and not c.vivos.bucles and not c.anunciada
    robot.tecla(pygame.K_a)
    assert c.anunciada                                           # la A vuelve a ser la de anunciar la parada
    azar["pelea_calma_pct"] = 0
    e.update(estado="activo", avisado=False, pedida=False)
    robot.tecla(pygame.K_a)
    assert e["estado"] == "activo" and "puesto de mando" in robot.dicho()


def test_avisar_al_puesto_de_mando_y_la_policia_espera_en_la_parada(robot, datos_de_serie):     # noqa: F811
    p, c, e = _pelea(robot)
    robot.tecla(pygame.K_HOME)
    assert e["avisado"] and "policía" in robot.dicho()
    robot.frames(30 * 5)
    assert not c.emergencia
    quejas = c.quejas
    c.s, c.v, c.anunciada = c.R["paradas"][1]["s"] - 1, 0.0, True
    robot.frames(2)
    robot.tecla(pygame.K_p)
    assert e["estado"] == "ido" and "policía" in robot.app.voz.registro[-1] and c.quejas == quejas


def test_sin_hacer_nada_tiran_del_freno_de_alarma(robot, datos_de_serie, azar):     # noqa: F811
    azar["pelea_s"] = 5
    p, c, e = _pelea(robot)
    _hasta(robot, lambda: e["estado"] == "ido", 10)
    assert c.emergencia and c.quejas == 1 and "freno de alarma" in robot.dicho()
    _hasta(robot, lambda: c.v < 0.05, 30)
    robot.tecla(pygame.K_SPACE)
    assert not c.emergencia
