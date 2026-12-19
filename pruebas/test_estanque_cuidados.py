"""Estanque: veda, contaminación, limpieza, huevas y abono de pescado (estanque_cuidados.py)."""
from juego import estanque_cuidados as E, acuicultura as A
from ayudas import partida


def _p(robot):
    p = partida(robot, dinero=5000)
    p.lluvia = False
    p.dia = 10
    return p


def test_datos_y_editor():
    from editor import esquema
    assert any(x[0] == "estanque_cuidados" for x in esquema.SECCIONES)
    assert "ajuste_estanque_cuidados" in esquema.ESQUEMAS


def test_veda_bloquea_sembrar(robot):
    p = _p(robot)
    e = p.sis.estanque_cuidados
    p.dia = E.AJ.entero("veda_inicio") + 1
    assert e.veda() and e.dias_veda() >= 1 and not e.puede_sembrar()
    dinero = p.j.dinero
    aviso = p.sis.acuicultura.comprar("dorada")
    assert "veda" in aviso.lower() and p.j.dinero == dinero
    p.dia = 10
    assert not e.veda() and e.puede_sembrar()


def test_contaminacion_dano_y_limpieza(robot):
    p = _p(robot)
    a, e, ec = p.j.acuicultura, p.sis.estanque_cuidados, p.sis.estanque_cuidados.st()
    a.especie, a.cantidad, a.dia_inicio, a.alimentado = "dorada", 100, 0, 99
    a.salud = 100.0
    for d in range(1, 25):
        e.al_dia(a, d)
    assert ec.contaminacion >= E.AJ("contaminacion_max") and a.salud < 100.0
    dinero = p.j.dinero
    antes = ec.contaminacion
    assert "Limpias" in e.limpiar() and p.j.dinero == dinero - E.AJ.entero("limpiar_precio")
    assert ec.contaminacion == max(0.0, antes - E.AJ("limpiar_baja"))


def test_cosecha_da_huevas_y_abono_y_se_venden(robot):
    p = _p(robot)
    a, e = p.j.acuicultura, p.sis.estanque_cuidados
    a.especie, a.cantidad, a.dia_inicio, a.alimentado = "dorada", 1000, -40, 10
    a.salud = 100.0
    e.st().huevas, e.st().fertilizante = 0, 0
    dinero = p.j.dinero
    assert "kilos" in p.sis.acuicultura.cosechar(llevar=False)
    ec = e.st()
    assert ec.huevas >= 1 and ec.fertilizante >= 1
    importe = int(round(e.valor()))
    dinero2 = p.j.dinero
    assert "Vendes" in e.vender() and p.j.dinero == dinero2 + importe
    assert ec.huevas == 0 and ec.fertilizante == 0
    p.cfg["estanque_cuidados"] = False
    assert not e.si() and e.opciones_estanque() is None
