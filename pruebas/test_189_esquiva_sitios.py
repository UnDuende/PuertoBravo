"""Issue 240: la persona que no se deja conquistar solo sale en sitios donde te puedes acercar a ella.

Recorre los ocho sitios de serie: entrando a su hora, el menú del sitio tiene la opción de acercarte. Y si un mod le
pone un sitio sin menú, ese día no sale allí."""
import pytest

from juego import esquiva, menus_lugar
from juego.esquiva import AJ
from juego.menus import Menu

SITIOS = [esquiva._sitio(s) for s in AJ.lista("sitios")]


def _partida(robot):
    p = robot.nueva_partida()
    p.cfg["atraccion"] = "mujeres"
    p.cfg["pareja_familiar"] = True
    p.cfg["persona_esquiva"] = "dificil"
    return p


def test_los_ocho_sitios_de_serie():
    assert [s[0] for s in SITIOS] == ["mirador", "casino", "joyeria_pb", "museo", "hotel", "faro", "golf", "galeria_tiro_puesto"]


@pytest.mark.parametrize("lugar,desde,hasta", SITIOS, ids=[s[0] for s in SITIOS])
def test_en_cada_sitio_te_puedes_acercar(robot, lugar, desde, hasta):
    p = _partida(robot)
    l = p.lug(lugar)
    assert l is not None
    st = p.j.esquiva
    while not p.sis.esquiva._abre(l, p.dia, desde, hasta):        # el museo, su día de descanso, cierra
        p.dia += 1
    st.sitio, st.dia_sitio = f"{lugar}@{desde}-{hasta}", p.dia
    p.reloj = desde * 60 + 30
    p.j.x, p.j.y = l.x, l.y
    p.j.veh = None
    menus_lugar.lugar(p, l)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), f"{lugar}: no se abre ningún menú"
    aparece = p.sis.esquiva.frase("frases_aparece")
    textos = [str(o.texto) for o in m.opciones]
    assert aparece in textos, f"{lugar}: {textos}"
    o = m.opciones[textos.index(aparece)]
    o.accion()
    assert st.fase == 1                                          # te has acercado: empieza el primer encuentro


def test_no_va_al_museo_el_dia_que_cierra(robot):
    p = _partida(robot)
    st = p.j.esquiva
    museo = p.lug("museo")
    from juego import museos
    m = museos.museo(museo)
    assert m["descanso"]
    dias = range(10, 400)
    vistos = set()
    for dia in dias:
        p.dia = dia
        st.visto, st.fuera_hasta = -5, 0
        p.sis.esquiva._al_dia(dia)
        if st.sitio.startswith("museo@"):
            vistos.add(museos.DIAS[(dia - 1) % 7])
    assert vistos and m["descanso"] not in vistos
