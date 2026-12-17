"""Buscar un hijo en la noche con tu pareja (1.8.3, mensaje 802 del foro): con el contenido para adultos y la opción,
antes de la noche elegís si lo intentáis o con protección; si no lo habíais hablado, se puede proponer allí mismo y tu
pareja puede decir que no. El embarazo solo llega tras una noche en la que lo intentasteis. Con la opción en «aparte»,
como antes. Igual para protagonistas hombres y mujeres."""
import random

from juego import config, menus_adultos
from juego import opciones_dep as dep
from juego.menus import Dialogo

from test_183_hijos import _cerrar, _pareja, _partida, _textos


def _p(robot, genero="h", **opciones):
    """Sin el embarazo sin buscarlo (test_tope_embarazo_amistades.py lo prueba): aquí, solo lo que se busca."""
    opciones.setdefault("embarazo_imprevisto", "no")
    p = _partida(robot, genero=genero, adultos=True, noche_por_pasos=False, escenas_directas=False, vida_en_persona=False, **opciones)
    p.mision = None
    p.j.estrellas = 0
    return p


def _a_la_noche(robot, p, pid):
    """Abre la ficha de la pareja, Pasar la noche juntos y Una noche romántica."""
    menus_adultos.vida_social(p, directo=pid)
    m = robot.app.pila[-1]
    next(o for o in m.opciones if o.texto.startswith("Pasar la noche juntos")).accion()
    m = robot.app.pila[-1]
    assert m.titulo.startswith("La noche con"), (m.titulo, robot.dicho())
    next(o for o in m.opciones if o.texto.startswith("Una noche romántica")).accion()
    return robot.app.pila[-1]


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    next(o for o in m.opciones if o.texto.startswith(empieza)).accion()


def test_la_opcion_y_sus_datos():
    assert config.POR_DEFECTO["hijos_noches"] == "noches" and config.OPCIONES["hijos_noches"] == ["noches", "aparte"]
    assert "hijos_noches" in dep.FOTO
    from juego import familia as F
    assert F.AJ("concebir_noche_prob") == 30


def test_intentarlo_y_la_noticia_a_medianoche(robot, monkeypatch):
    p = _p(robot)
    pers, pid, r = _pareja(p)
    assert "Cuando paséis la noche juntos" in p.fam_empezar(pers, "natural", "pareja")
    p.j.intimos["preservativos"] = 3
    m = _a_la_noche(robot, p, pid)
    assert m.titulo.startswith("Antes de empezar") and _textos(m)[:2] == ["Intentar tener un hijo", "Con protección"]
    _elegir(robot, "Intentar tener un hijo")
    assert p.fam().get("intento") is not None and p.j.intimos["preservativos"] == 3
    _cerrar(robot)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    p.dia_familia()
    monkeypatch.undo()
    assert p.fam().get("embarazo") and "intento" not in p.fam()


def test_con_proteccion_no_hay_embarazo(robot, monkeypatch):
    p = _p(robot)
    pers, pid, r = _pareja(p)
    p.fam_empezar(pers, "natural", "pareja")
    p.j.intimos["preservativos"] = 2
    _a_la_noche(robot, p, pid)
    _elegir(robot, "Con protección")
    assert p.j.intimos["preservativos"] == 1 and "intento" not in p.fam()
    _cerrar(robot)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    p.dia_familia()
    monkeypatch.undo()
    assert not p.fam().get("embarazo") and p.fam()["plan"]["via"] == "natural"


def test_sin_preservativos_se_puede_no_buscarlo(robot):
    p = _p(robot)
    pers, pid, r = _pareja(p)
    p.fam_empezar(pers, "natural", "pareja")
    m = _a_la_noche(robot, p, pid)
    assert _textos(m)[:2] == ["Intentar tener un hijo", "Esta noche no buscar un hijo"]
    _elegir(robot, "Esta noche no buscar un hijo")
    assert "intento" not in p.fam()


def test_proponerlo_en_la_noche_siendo_protagonista_mujer(robot):
    p = _p(robot, genero="m")
    pers, pid, r = _pareja(p, genero="h")
    pers["hijos"] = "si"
    m = _a_la_noche(robot, p, pid)
    assert _textos(m)[0] == "Proponerle intentar tener un hijo"
    _elegir(robot, "Proponerle intentar tener un hijo")
    assert p.fam()["plan"] == dict(p.fam()["plan"], via="natural", quien="tu") and p.fam().get("intento") is not None


def test_si_no_quiere_se_respeta(robot):
    p = _p(robot)
    pers, pid, r = _pareja(p)
    pers["hijos"] = "no"
    m = _a_la_noche(robot, p, pid)
    _elegir(robot, "Proponerle intentar tener un hijo")
    assert robot.app.pila[-1] is m and "plan" not in p.fam() and "no buscáis un hijo" in robot.dicho()


def test_con_la_opcion_aparte_como_antes(robot, monkeypatch):
    p = _p(robot, hijos_noches="aparte")
    pers, pid, r = _pareja(p)
    p.fam_empezar(pers, "natural", "pareja")
    m = _a_la_noche(robot, p, pid)
    assert isinstance(m, Dialogo)                                  # la noche empieza sin el menú de «Antes de empezar»
    _cerrar(robot)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    p.dia_familia()
    monkeypatch.undo()
    assert p.fam().get("embarazo")


def test_dos_mujeres_no_se_pregunta(robot):
    p = _p(robot, genero="m")
    pers, pid, r = _pareja(p, genero="m")
    m = _a_la_noche(robot, p, pid)
    assert not getattr(m, "titulo", "").startswith("Antes de empezar")


def test_lo_elegido_no_vale_para_otra_persona(robot):
    p = _p(robot)
    pers, pid, r = _pareja(p)
    p._noche_hijo = (pid, "intentar")
    p.j.intimos["preservativos"] = 1
    p.encuentro("Alguien", "romantico", "el hotel", desconocido=True, pid=None)
    assert "intento" not in p.fam() and p.j.intimos["preservativos"] == 0 and p._noche_hijo is None
