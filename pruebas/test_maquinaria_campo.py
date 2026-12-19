"""La maquinaria agrícola (maquinaria_campo.py): compra, gasóleo, alquiler con ingreso auditado, desgaste, avería,
reparación, venta, opciones, datos y editor."""
import json
import os

from juego import config, contenido, maquinaria_campo as M, opciones_dep, rutas
from juego.formato import euros
from juego.menus import Opcion
from ayudas import partida


def _granja(robot, dinero=30000, **opciones):
    p = partida(robot, dinero=dinero, **opciones)
    p.j.mundo_vida.granja = True
    p.cfg["maquinaria_campo"] = "tranquila"
    return p


def test_la_opcion_los_datos_y_el_editor_estan_en_su_sitio():
    assert config.POR_DEFECTO["maquinaria_campo"] == "normal"
    assert config.OPCIONES["maquinaria_campo"] == ["normal", "tranquila", "no"]
    assert "maquinaria_campo" in opciones_dep.FOTO and contenido.SISTEMAS["maquinaria_campo"] == "vida"
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["maquinaria_campo"][0]) == set(M.AJ._n) | set(M.AJ._l) | {"id"}
    maquinas = {x["id"]: x for x in d["maquinas_campo"]}
    assert {"tractor", "cosechadora"} <= set(maquinas)
    for x in maquinas.values():
        assert x["precio"] > 0 and x["alquiler_dia"] > 0 and x["consumo_dia"] > 0 and x["capacidad_gasoil"] >= x["consumo_dia"]
        assert x["precio"] > x["precio_reventa"] > 0
    from editor import esquema
    assert {"ajuste_maquinaria_campo", "maquina_campo"} <= set(esquema.ESQUEMAS)


def test_comprar_repostar_alquilar_cobrar_y_vender(robot):
    p = _granja(robot)
    mq = p.sis.maquinaria_campo
    dinero = p.j.dinero
    assert mq.comprar("tractor") == 1
    assert p.j.dinero == dinero - 6000 and mq.tengo("tractor")["estado"] == 100.0
    assert mq.comprar("tractor") == 0 and "Ya tienes" in robot.dicho()
    coste = mq.coste_repostar("tractor")
    assert coste == int(round(120 * M.AJ("gasoil_precio")))
    dinero = p.j.dinero
    assert mq.repostar("tractor") == 1
    assert p.j.maquinaria_campo.maquinas["tractor"]["gasoil"] == 120.0
    assert p.j.dinero == dinero - coste
    assert mq.repostar("tractor") == 0 and "lleno" in robot.dicho()
    # alquiler de 3 días: descuenta gasóleo, gasta estado y paga al terminar al banco
    banco, gasoil = p.j.banco, p.j.maquinaria_campo.maquinas["tractor"]["gasoil"]
    assert mq.alquilar("tractor", 3) == 1
    assert p.j.maquinaria_campo.maquinas["tractor"]["gasoil"] == gasoil - 18.0 * 3
    assert mq.dias_alquiler("tractor") == 3
    assert mq.alquilar("tractor", 1) == 0 and "alquilada" in robot.dicho()
    for _ in range(3):
        mq._al_dia()
    assert p.j.banco == banco + 110 * 3
    assert mq.dias_alquiler("tractor") == 0
    assert p.j.maquinaria_campo.maquinas["tractor"]["estado"] == 100.0 - M.AJ("desgaste_dia") * 3
    assert p.j.maquinaria_campo.stats["euros"] == 110 * 3
    dinero = p.j.dinero
    valor = mq.valor_venta("tractor")
    assert mq.vender("tractor") == valor > 0 and p.j.dinero == dinero + valor
    assert not mq.tengo("tractor") and "Vendes" in robot.dicho()


def test_la_averia_bloquea_el_alquiler_y_la_reparacion_la_quita(robot):
    p = _granja(robot, dinero=50000)
    mq = p.sis.maquinaria_campo
    mq.comprar("cosechadora")
    mq.repostar("cosechadora")
    mq._al_dia()
    x = mq.tengo("tractor")
    assert not x
    p.j.maquinaria_campo.maquinas["tractor"] = {"estado": 50.0, "gasoil": 50.0, "averiada": True, "alquiler": {}}
    assert "averiada" in mq.puede_alquilar("tractor", 1)
    assert mq.alquilar("tractor", 1) == 0
    coste = mq.coste_reparar("tractor")
    assert coste == int(round(M.AJ("reparacion_base") + 50 * M.AJ("reparacion_punto")))
    dinero = p.j.dinero
    assert mq.reparar("tractor") == 1
    assert p.j.dinero == dinero - coste and mq.tengo("tractor")["estado"] == 100.0 and not mq.tengo("tractor")["averiada"]
    assert mq.reparar("tractor") == 0 and "no necesita" in robot.dicho()


def test_el_menu_de_la_granja_ofrece_la_maquinaria(robot):
    p = _granja(robot)
    mq = p.sis.maquinaria_campo
    ops = mq.opciones_granja(Opcion)
    assert len(ops) == 1 and "maquinaria" in ops[0].texto.lower()
    p.cfg["maquinaria_campo"] = "no"
    assert mq.opciones_granja(Opcion) == [] and not mq.si()