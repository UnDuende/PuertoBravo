"""Más vida en casa (foro): tu pareja y los hermanos mayores cuidan de los pequeños; los hermanos juegan, se pelean y se
ayudan; antojos y cuidados del embarazo, seas tú o tu pareja; y tu pareja te invita y te lleva en su coche."""
import pytest

from ayudas import elegir, partida, texto
from juego import encuentros, menus_familia, recogida
from juego.menus import Dialogo


def _casa(robot, pid="lucia", **cfg):
    p = partida(robot, dinero=5000, pareja_familiar=True, tener_hijos=True, **cfg)
    casa = p.lugares["casa_abuela"]
    if casa.id not in p.j.propiedades:
        p.j.propiedades.append(casa.id)
    p.teletransportar(casa.x, casa.y)
    p.j.pareja = p.j.convive = pid
    p.j.convive_casa = casa.id
    p.relacion(pid).update(estado="pareja", afinidad=70, ultimo=p.dia)
    p.reloj = 21 * 60.0
    v = p.sis.vida_en_casa
    v.azar.seed(5)
    return p, v


def _hijos(p):
    """Un bebé, una niña de siete años y un hermano de catorce."""
    r = p.fam_ritmo()
    bebe = p.fam_nacer("Leo", "h", via="adopcion", edad=1)
    nina = p.fam_nacer("Alba", "m", via="adopcion", edad=9)
    mayor = p.fam_nacer("Hugo", "h", via="adopcion", edad=16)
    assert r and [p.fam_etapa(h)["id"] for h in (bebe, nina, mayor)] == ["bebe", "nino", "adolescente"]
    return bebe, nina, mayor


def _opcion(robot, trozo):
    return [texto(o) for o in robot.app.pila[-1].opciones if trozo in texto(o)]


def test_las_escenas_se_oyen_en_casa_se_cuentan_en_tu_familia_y_tienen_tope(robot):
    p, v = _casa(robot)
    bebe, nina, mayor = _hijos(p)
    for h in (bebe, nina, mayor):
        h["cuidado"] = h["carino"] = 50
    dichas = [v.escena(hora) for hora in (9, 10, 11, 13, 14, 16, 17, 18, 19, 20, 21, 21, 20, 19)]
    assert len({x for x in dichas if x}) >= 8 and all("{" not in x for x in dichas)
    assert dichas[0] in robot.dicho()
    for h in (bebe, nina, mayor):                                # ayudan, pero no te sustituyen: hay tope al día
        assert h["cuidado"] <= 65 and h["carino"] <= 56
    assert v.escena(4) == ""                                     # de madrugada no pasa nada
    menus_familia.menu_familia(p)
    assert "Alba y Hugo" in _opcion(robot, "Cómo se llevan")[0]
    elegir(robot, "Lo que ha pasado en casa")
    assert isinstance(robot.app.pila[-1], Dialogo) and "Hoy, a las" in robot.dicho()


def test_pasan_solas_con_las_horas_y_la_opcion_manda(robot):
    p, v = _casa(robot, vida_en_casa="mucha")
    _hijos(p)
    p.reloj = 8 * 60.0
    v._horas()
    p.pasar_horas(12)
    cuantas = len(v.st.diario)
    assert 1 <= cuantas <= 8
    p.cfg["vida_en_casa"] = "no"
    p.pasar_horas(20)
    assert len(v.st.diario) == cuantas
    menus_familia.menu_familia(p)
    assert not _opcion(robot, "ocupe de los pequeños")


def test_poner_paz_y_la_pelea_sin_arreglar(robot):
    p, v = _casa(robot)
    _b, nina, mayor = _hijos(p)
    antes = v.llevan(nina, mayor)
    v.st.pelea = {"a": nina["id"], "b": mayor["id"], "dia": p.dia}
    menus_familia.menu_familia(p)
    elegir(robot, "Alba y Hugo se han")
    elegir(robot, "Escuchar a los dos")
    assert v.llevan(nina, mayor) == antes + 6 and not v.st.pelea and not _opcion(robot, "poner paz")
    v.st.pelea = {"a": nina["id"], "b": mayor["id"], "dia": p.dia}
    v._al_dia()
    assert v.llevan(nina, mayor) == antes and not v.st.pelea and "sin hacer las paces" in v.st.diario[-1][2]


def test_pedir_que_cuiden_hoy(robot):
    p, v = _casa(robot)
    bebe, nina, mayor = _hijos(p)
    for h in (bebe, nina, mayor):
        h["cuidado"], h["carino"] = 50, 50
    menus_familia.menu_familia(p)
    elegir(robot, "Pedirle a Hugo")
    assert (bebe["cuidado"], nina["cuidado"], mayor["cuidado"]) == (70, 70, 50) and not _opcion(robot, "Pedirle a")      # una vez al día
    pers = p.conviviente()
    r = p.relacion(pers["id"])
    for _ in range(3):                                           # tres días seguidos tu pareja: el tercero ya cansa
        v.st.encargo["dia"] = p.dia - 1
        antes = r["afinidad"]
        v.encargar(pers=pers)
    assert r["afinidad"] == antes - 2


@pytest.mark.parametrize("quien", ["pareja", "tu"])
def test_antojos_y_cuidados_del_embarazo(robot, quien):
    p, v = _casa(robot)
    p.fam()["embarazo"] = {"pareja": "lucia", "quien": quien, "inicio": p.dia, "parto": p.dia + 8, "visitas": [], "sexo": "m", "sabe": False}
    v.azar.random = lambda: 0.0
    v._antojo_dia()
    x, e = v.antojo()
    assert x["nombre"] in robot.dicho()
    sitio = v._sitios(x)[0]
    antes, dinero = p.relacion("lucia")["afinidad"], p.j.dinero
    op = v.opciones_lugar(sitio)[0]
    op.accion()
    assert p.j.dinero == dinero - x["precio"] and not v.opciones_lugar(sitio)
    p.reloj = 21 * 60.0
    menus_familia.menu_familia(p)
    if quien == "pareja":
        elegir(robot, "Darle su antojo")
        assert p.relacion("lucia")["afinidad"] == antes + 5
    assert e["mimos"] == 1 and v.antojo() == (None, None)
    elegir(robot, "Un cuidado para el embarazo")
    elegir(robot, "Un masaje")
    assert e["mimos"] == 2 and _opcion(robot, "El cuidado de hoy ya está hecho") and "Lucía" in robot.dicho()
    assert p.fam_nacer("Vega")["carino"] == 64


def test_el_antojo_olvidado_y_sin_prisa(robot):
    p, v = _casa(robot)
    p.fam()["embarazo"] = {"pareja": "lucia", "quien": "pareja", "inicio": p.dia, "parto": p.dia + 8, "visitas": [], "sexo": "m", "sabe": False}
    v.azar.random = lambda: 0.0
    v._antojo_dia()
    v._antojo_dia()
    assert p.relacion("lucia")["afinidad"] == 68
    p.cfg["embarazo_mimos"] = "sin_prisa"
    v._antojo_dia()
    assert p.relacion("lucia")["afinidad"] == 68
    p.cfg["embarazo_mimos"] = "no"
    v._antojo_dia()
    assert v.antojo() == (None, None) and not v._opciones_embarazo(lambda: None)


@pytest.mark.parametrize("pid", ["lucia", "andres"])
def test_tu_pareja_te_invita_paga_y_viene_a_buscarte(robot, pid):
    p, v = _casa(robot, pid)
    v.azar.random = lambda: 0.0
    assert v._invita_dia()
    r, pers = p.relacion(pid), p.persona_social(pid)
    encuentros.atender_invitacion(p, pers)
    assert "Invita" in robot.app.pila[-1].titulo and "pasa a buscarte en su coche" in robot.app.pila[-1].titulo
    elegir(robot, "Aceptar")
    q = encuentros.quedadas(p)[0]
    assert q["invita"] and q["recoger"] and "invitacion" not in r and not v._invita_dia()
    recogida._salir(p, q)
    assert p.chofer and p.chofer["pareja"] == pid
    p.cfg["pareja_invita"] = "no"
    encuentros.quedadas(p).clear()
    v.st.invita_dia = -99
    assert not v._invita_dia()
