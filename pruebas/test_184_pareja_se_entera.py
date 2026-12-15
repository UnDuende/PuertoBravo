"""1.8.4, foro: tu pareja ya no se entera de todo al momento, como si tuviera una cámara. Con la opción realista, solo si hay
forma: si te ve (cerca, en su sitio), alguien que os conoce, la prensa del corazón, un detective que contrata cuando
desconfía, la persona con la que estuviste o las pistas; lo que no se descubre puede descubrirse días después, y pasados
unos días ya no cuenta. Con «al momento», como antes. Igual para cualquier protagonista y pareja."""
import pytest

from juego import config, encuentros, opciones_dep as dep, pareja_se_entera as PE


@pytest.fixture
def ajustes():
    antes = dict(PE.AJ.n)
    yield PE.AJ.n
    PE.AJ.n.clear()
    PE.AJ.n.update(antes)


@pytest.fixture
def sin_azar(monkeypatch):
    """El azar a favor: nada pasa por suerte salvo lo que se fuerza al 100 por ciento."""
    monkeypatch.setattr(PE.random, "random", lambda: 0.999)


def _partida(robot, genero_pareja="lucia", protagonista="hombre"):
    p = robot.nueva_partida()
    for k, v in dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", horarios="apagado", pareja_familiar=True,
                     fans_prensa=False, pareja_se_entera="realista").items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    pers = p.persona_social(genero_pareja)
    p.j.pareja = pers["id"]
    p.relacion(pers["id"])["afinidad"] = 80
    return p, pers


def _lejos(p, pers):
    """A otra localidad que la de tu pareja."""
    b = encuentros.base(p, pers)
    otro = next(l for l in p.lugares.values() if l.mapa != b.mapa and p.mapas.get(l.mapa) is not None and p.mapas[l.mapa].tipo != "recinto")
    if p.mundo.id != otro.mapa:
        p.cambiar_mapa(otro.mapa, otro.x, otro.y)
    p.j.x, p.j.y = otro.x, otro.y


def _junto_a(p, pers):
    b = encuentros.base(p, pers)
    if p.mundo.id != b.mapa:
        p.cambiar_mapa(b.mapa, b.x, b.y)
    p.j.x, p.j.y = b.x + 3, b.y


def test_lejos_no_se_entera_al_momento_y_queda_apuntado(robot, sin_azar):
    p, pers = _partida(robot)
    _lejos(p, pers)
    assert p.celos("andres", "gesto") is False
    r = p.relacion(pers["id"])
    assert p.j.pareja == pers["id"] and r["afinidad"] == 80
    assert len(r["secretos"]) == 1 and r["secretos"][0]["tipo"] == "gesto" and r["secretos"][0]["quien"] == "Andrés Robledo"


def test_si_te_ve_se_entera_en_el_acto(robot, sin_azar):
    p, pers = _partida(robot)
    _junto_a(p, pers)
    assert p.celos("andres", "cita") is True
    r = p.relacion(pers["id"])
    assert r["afinidad"] == 45 and not r.get("secretos")
    assert p.j.stats["pillado_pareja"] == 1


def test_al_momento_como_antes(robot, monkeypatch):
    p, pers = _partida(robot)
    p.cfg["pareja_se_entera"] = "al_momento"
    _lejos(p, pers)
    import random as azar
    monkeypatch.setattr(azar, "random", lambda: 0.0)          # el 35 por ciento de siempre, en el acto, esté donde esté
    assert p.celos("andres") is True
    assert p.relacion(pers["id"])["afinidad"] == 45


def test_dias_despues_por_lo_que_cuenta_quien_estuvo_contigo(robot, sin_azar, ajustes):
    p, pers = _partida(robot)
    _lejos(p, pers)
    p.celos("andres", "noche")
    ajustes["cuenta_pct"] = 100
    PE.dia(p)
    r = p.relacion(pers["id"])
    assert r["afinidad"] == 45 and r["secretos"] == []


def test_una_pista_que_no_basta_sube_la_sospecha(robot, sin_azar, ajustes):
    p, pers = _partida(robot)
    _lejos(p, pers)
    p.celos(tipo="club")
    ajustes["pistas_pct"] = 100
    ajustes["factor_alta"] = 1
    ajustes["pista_confirma_pct"] = 0
    PE.dia(p)
    r = p.relacion(pers["id"])
    assert r["afinidad"] == 80 and r["sospecha"] > 0 and len(r["secretos"]) == 1
    assert PE.confianza(p, r) < 80


def test_lo_que_no_se_descubre_se_olvida(robot, sin_azar):
    p, pers = _partida(robot)
    _lejos(p, pers)
    p.celos("andres")
    p.dia += PE.AJ.entero("olvido_dias") + 1
    PE.dia(p)
    assert p.relacion(pers["id"])["secretos"] == []


def test_con_poca_confianza_contrata_un_detective(robot, sin_azar, ajustes):
    p, pers = _partida(robot)
    _lejos(p, pers)
    r = p.relacion(pers["id"])
    r["afinidad"] = 35
    ajustes["detective_pct"] = 100
    PE.dia(p)
    assert r["detective_hasta"] >= p.dia
    ajustes["detective_pilla_pct"] = 100
    assert p.celos("andres", "cita") is True                    # te sigue: lo pilla aunque estés en otra localidad


def test_con_mucha_confianza_no_contrata_detective(robot, sin_azar, ajustes):
    p, pers = _partida(robot)
    ajustes["detective_pct"] = 100
    PE.dia(p)
    assert int(p.relacion(pers["id"]).get("detective_hasta", -1)) < p.dia


def test_dificil_vigila_menos_e_igual_para_cualquier_pareja(robot, sin_azar):
    p, pers = _partida(robot, "andres")
    r = p.relacion(pers["id"])
    v = PE.vigilancia(p, r)
    p.cfg["pareja_se_entera"] = "dificil"
    assert PE.vigilancia(p, r) < v
    p.cfg["pareja_se_entera"] = "realista"
    _lejos(p, pers)
    assert p.celos("lucia", "gesto") is False                  # una pareja hombre, con una mujer: lo mismo
    assert p.relacion(pers["id"])["secretos"][0]["quien"] == "Lucía Ferrer"


def test_con_tu_pareja_no_hay_celos(robot):
    p, pers = _partida(robot)
    assert p.celos(pers["id"]) is False
    assert not p.relacion(pers["id"]).get("secretos")


def test_opcion_y_datos():
    from juego import mundo as M
    M.cargar_datos()
    assert config.POR_DEFECTO["pareja_se_entera"] == "realista"
    assert config.OPCIONES["pareja_se_entera"] == ["realista", "al_momento", "dificil"]
    assert "pareja_se_entera" in dep.FOTO
    assert PE.AJ("olvido_dias") == 10 and len(PE.AJ.lista("frases_pista")) >= 3      # de vida_cotidiana.json
    from editor import esquema
    assert "ajuste_pareja_se_entera" in esquema.ESQUEMAS and any(s[0] == "pareja_se_entera" for s in esquema.SECCIONES)
