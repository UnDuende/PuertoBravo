"""La maquinaria agrícola de la granja (maquinaria_campo.py): se llega desde la cooperativa, se compra y se paga de verdad,
el gasóleo cuesta lo suyo, solo se alquila en su temporada, el alquiler se cobra al devolverla y se justifica, el desgaste
y la avería mandan al taller, los gastos fijos salen cada día, la cosechadora acorta la cosecha de tu parcela y las
opciones lo apagan."""
from juego import contenido, maquinaria_campo as M, menus_juego, ocio
from juego.formato import euros
from ayudas import elegir, partida, texto


class Azar:
    def __init__(self, v):
        self.v = v

    def random(self):
        return self.v

    def choice(self, seq):
        return list(seq)[0]


def _granja(robot, dinero=100000, **opciones):
    p = partida(robot, dinero=dinero, **opciones)
    p.j.mundo_vida.granja = True
    p.cfg["maquinaria_campo"] = "normal"
    p.j.banco = 5000
    return p


def _en(p, estacion):
    p.dia = next(d for d in range(1, 60) if ocio.estacion(p, d)[0] == estacion)


def test_la_opcion_los_datos_y_el_editor():
    from juego import config
    from editor import esquema
    assert config.POR_DEFECTO["maquinaria_campo"] == "normal" and config.OPCIONES["maquinaria_campo"] == ["normal", "tranquila", "no"]
    assert contenido.SISTEMAS["maquinaria_campo"] == "vida"
    assert {"tractor", "cosechadora"} <= {m["id"] for m in M.MAQUINAS}
    for m in M.MAQUINAS:
        assert m["precio"] > 50 * m["alquiler_dia"], "una máquina no se paga en unos pocos días de alquiler"
        assert m["deposito"] >= m["consumo_dia"] and m.get("temporada")
    assert {"ajuste_maquinaria_campo", "maquina_campo"} <= set(esquema.ESQUEMAS)


def test_desde_la_cooperativa_se_compra_se_reposta_y_se_paga(robot):
    p = _granja(robot)
    l = p.lugares["vs_cooperativa"]
    p.cambiar_mapa(l.mapa, l.x, l.y)
    menus_juego.lugar(p, l)
    elegir(robot, "Tu granja")
    elegir(robot, "La maquinaria agrícola")
    assert robot.app.pila[-1].titulo == "La maquinaria agrícola"
    tractor = M.modelo("tractor")
    elegir(robot, "Comprar el tractor")
    assert p.j.dinero == 100000 - tractor["precio"] and p.sis.maquinaria_campo.maquina("tractor")["gasoil"] == 0
    assert euros(tractor["precio"]) in robot.dicho()
    coste = int(round(tractor["deposito"] * M.AJ("gasoil_centimos") / 100.0))
    elegir(robot, "Llenar el depósito del tractor")
    assert p.j.dinero == 100000 - tractor["precio"] - coste
    assert p.sis.maquinaria_campo.maquina("tractor")["gasoil"] == tractor["deposito"]


def test_solo_se_alquila_en_temporada_y_se_cobra_al_devolverla(robot, monkeypatch):
    p = _granja(robot)
    mq = p.sis.maquinaria_campo
    tractor = M.modelo("tractor")
    ingresos = []
    monkeypatch.setattr(contenido, "ingreso", lambda p_, cap, n: ingresos.append((cap, n)))
    mq.comprar("tractor")
    mq.repostar("tractor")
    _en(p, "verano")
    assert "temporada" in mq.alquilar("tractor", 3) and not mq.maquina("tractor")["alquiler"]
    _en(p, "primavera")
    mq.alquilar("tractor", 3)
    assert mq.dias_que_quedan("tractor") == 3
    assert mq.maquina("tractor")["gasoil"] == tractor["deposito"] - 3 * tractor["consumo_dia"]
    banco = p.j.banco
    for _ in range(3):
        mq._al_dia(azar=Azar(0.99))
    assert p.j.banco == banco + 3 * tractor["alquiler_dia"] - 3 * tractor["gasto_dia"]
    assert ingresos == [("vida", 3 * tractor["alquiler_dia"])]
    assert mq.maquina("tractor")["estado"] == 100 - 3 * M.AJ("desgaste_dia") and not mq.maquina("tractor")["alquiler"]


def test_la_averia_corta_el_alquiler_y_el_taller_la_arregla(robot):
    p = _granja(robot)
    mq = p.sis.maquinaria_campo
    tractor = M.modelo("tractor")
    mq.comprar("tractor")
    mq.repostar("tractor")
    _en(p, "otoño")
    mq.alquilar("tractor", 3)
    banco = p.j.banco
    mq._al_dia(azar=Azar(0.99))
    mq._al_dia(azar=Azar(0.0))                        # se rompe el segundo día: solo se cobra el primero
    x = mq.maquina("tractor")
    assert x["averiada"] and not x["alquiler"]
    assert p.j.banco == banco + tractor["alquiler_dia"] - 2 * tractor["gasto_dia"]
    assert "averiada" in mq.motivo_alquiler("tractor", 1)
    coste = mq.coste_reparar("tractor")
    assert coste == int(round(M.AJ("reparacion_base") + 2 * M.AJ("desgaste_dia") * M.AJ("reparacion_punto")))
    dinero = p.j.dinero
    mq.reparar("tractor")
    assert p.j.dinero == dinero - coste and x["estado"] == 100 and not x["averiada"]
    p.cfg["maquinaria_campo"] = "tranquila"
    mq.alquilar("tractor", 1)
    mq._al_dia(azar=Azar(0.0))                        # sin averías ni robos: el azar no rompe nada
    assert not x["averiada"]


def test_la_cosechadora_acorta_la_cosecha_de_tu_parcela(robot):
    p = _granja(robot)
    mq = p.sis.maquinaria_campo
    assert mq.horas_cosechar(3) == 3
    mq.comprar("cosechadora")
    assert mq.horas_cosechar(3) == 3                  # sin gasóleo, se cosecha a mano
    mq.repostar("cosechadora")
    antes = mq.maquina("cosechadora")["gasoil"]
    assert abs(mq.horas_cosechar(3) - 3 * M.AJ("cosecha_horas_pct") / 100.0) < 1e-6
    assert mq.maquina("cosechadora")["gasoil"] == antes - M.modelo("cosechadora")["consumo_dia"] / 2


def test_el_movil_y_la_opcion(robot):
    p = _granja(robot)
    mq = p.sis.maquinaria_campo
    from juego.menus import Opcion
    assert mq.opciones_campo(Opcion) == []
    mq.comprar("tractor")
    assert "El tractor: estado 100 de 100" in texto(mq.opciones_campo(Opcion)[0])
    p.cfg["maquinaria_campo"] = "no"
    assert mq.opciones_granja(Opcion) == [] and mq.opciones_campo(Opcion) == []
