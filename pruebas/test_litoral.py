"""El litoral (litoral.py): el marisqueo a pie con permiso, veda y cupo diario; el golpe de mar en los percebes; las algas
sin permiso; las eras de la salina, que la lluvia retrasa; la venta justificada en la lonja; y el menú, en la lonja."""
import json
import os
import random

from juego import config, contenido, litoral as LI, menus_lugar, opciones_dep, rutas
from juego.formato import euros
from juego.menus import Menu
from ayudas import partida, elegir, texto
from ayudas.menus import opciones_del_menu, secciones_del_menu

OTONO, INVIERNO, PRIMAVERA, VERANO = 1, 8, 15, 22


def test_la_opcion_y_los_datos(robot):
    assert config.POR_DEFECTO["litoral"] == "normal" and config.OPCIONES["litoral"] == ["normal", "sin_riesgos", "no"]
    assert "litoral" in opciones_dep.FOTO and contenido.SISTEMAS["litoral"] == "pesca"
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["litoral"][0]) == set(LI.AJ._n) | set(LI.AJ._l) | {"id"}
    prod = {x["id"]: x for x in d["productos_litoral"]}
    assert {"almejas", "mejillones", "ostras", "percebes", "algas"} == set(prod)
    assert all(prod[k]["permiso"] for k in ("almejas", "mejillones", "ostras", "percebes")) and not prod["algas"]["permiso"]
    assert all(x["kg"] <= 15 for x in prod.values())                    # cupos de una persona, no de un barco
    assert prod["percebes"]["riesgo_pct"] > 0 and "verano" not in prod["percebes"]["temporada"]
    assert 0.02 <= LI.AJ("sal_kg") / 1000.0 <= 0.04                     # una era de una tonelada de agua de mar
    from editor import esquema
    assert {"ajuste_litoral", "producto_litoral", "receta_litoral"} <= set(esquema.ESQUEMAS)
    robot.nueva_partida()
    ops = opciones_del_menu(robot)
    assert len(ops["litoral"].ayuda) > 300 and "permiso de marisqueo" in ops["litoral"].ayuda
    seccion = next(t for t, claves in secciones_del_menu(robot) if "litoral" in claves)
    assert seccion.startswith("El campo, la caza y la pesca"), seccion


def test_sin_permiso_no_hay_marisco_y_con_el_hay_veda_y_cupo(robot):
    p = partida(robot, dinero=1000)
    li = p.sis.litoral
    p.dia = OTONO
    assert li.sacar("almejas") == "Para sacar almejas hace falta el permiso de marisqueo. Se saca aquí, en la lonja."
    assert li.sacar("algas") == "Sacas 15 kilos de algas, el cupo de un día."           # las algas, sin permiso
    dinero = p.j.dinero
    assert li.sacar_permiso() == "Sacas el permiso de marisqueo en la lonja: 60 euros. Vale para 28 días."
    assert p.j.dinero == dinero - 60 and li.permiso() and li.sacar_permiso() == ""
    assert li.sacar("almejas") == "Sacas 3 kilos de almejas, el cupo de un día."
    assert li.sacar("almejas") == "Ya has sacado hoy tu cupo de almejas. Mañana puedes volver."
    p.dia = VERANO
    assert li.sacar("almejas") == "Ahora almejas está en veda: se saca en otoño, en invierno y en primavera."
    p.dia = OTONO + 28
    assert not li.permiso() and "hace falta el permiso" in li.sacar("ostras")


def test_el_golpe_de_mar_en_los_percebes(robot):
    p = partida(robot, dinero=1000)
    li, st = p.sis.litoral, p.j.litoral
    p.dia = INVIERNO
    st.permiso = p.dia
    p.j.salud = 100.0
    assert li.sacar("percebes", azar=random.Random(0)).startswith("Sacas 2 kilos de percebes")      # random() da 0,84: sin golpe
    p.dia += 1

    class Siempre:
        def random(self):
            return 0.0

        def choice(self, xs):
            return xs[0]
    t = li.sacar("percebes", azar=Siempre())
    assert t.startswith("Un golpe de mar te tira de la roca") and p.j.salud == 85.0 and st.brutos["percebes"] == 2
    p.dia += 1
    p.cfg["litoral"] = "sin_riesgos"
    assert li.sacar("percebes", azar=Siempre()).startswith("Sacas 2 kilos de percebes") and p.j.salud == 85.0


def test_la_salina_da_sal_en_primavera_y_verano_y_la_lluvia_la_retrasa(robot):
    p = partida(robot, dinero=1000)
    li, st = p.sis.litoral, p.j.litoral
    p.dia = OTONO
    assert li.llenar_era() == "Ahora no es tiempo de salina: el agua solo se evapora bien en primavera y en verano."
    p.dia = PRIMAVERA
    p.lluvia = False
    for _ in range(4):
        assert li.llenar_era().startswith("Alquilas una era de la salina por 6 euros")
    assert li.llenar_era() == "Ya tienes todas las eras que se pueden alquilar: 4."
    assert p.j.dinero == 1000 - 24 and not li.eras_listas()
    p.lluvia = True
    li._al_dia(PRIMAVERA + 1)
    p.dia = PRIMAVERA + 3
    assert not li.eras_listas()                                  # un día más por la lluvia
    p.dia = PRIMAVERA + 4
    assert li.rastrillar() == "Rastrillas 4 eras: 120 kilos de sal y 4 de flor de sal."
    assert st.eras == [] and st.sal == 120 and st.flor == 4


def test_se_vende_en_la_lonja_y_se_justifica(robot, monkeypatch):
    p = partida(robot, dinero=1000)
    li, st = p.sis.litoral, p.j.litoral
    st.brutos["almejas"] = 3
    st.brutos["algas"] = 25
    assert li.elaborar("alga_seca") == "Elaboras una bolsa de un kilo de algas secas: gastas 10 kilos de algas."
    st.sal, st.flor = 30.0, 1.0
    justificado = []
    monkeypatch.setattr(contenido, "ingreso", lambda p_, fuente, n, **kw: justificado.append((fuente, n)))
    valor = li.valor()
    assert 0.85 * (27 + 6 + 6 + 15 + 9) <= valor <= 1.15 * (27 + 6 + 6 + 15 + 9)
    dinero = p.j.dinero
    t = li.vender()
    assert t == ("En la lonja te compran lo del litoral: 3 kilos de almejas, 15 kilos de algas, una bolsa de un kilo de algas secas, 30 kilos de sal, "
                 "un kilo de flor de sal. Te pagan {e}.").format(e=euros(valor))
    assert p.j.dinero == dinero + valor and justificado == [("pesca", valor)]
    assert not st.brutos and not st.productos and st.sal == 0 and st.flor == 0


def test_se_llega_desde_la_lonja_y_sale_en_el_movil(robot):
    from juego import menus_campo
    p = partida(robot, dinero=1000)
    l = p.lugares["lonja"]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj, p.dia = 9 * 60.0, OTONO
    robot.frames(1)
    assert not [o for o in menus_campo.opciones(p) if texto(o).startswith("El litoral")]
    menus_lugar.lugar(p, l)
    elegir(robot, "El litoral: marisqueo, algas y salina")
    assert isinstance(robot.app.pila[-1], Menu) and robot.app.pila[-1].titulo == "El litoral"
    elegir(robot, "Sacar el permiso de marisqueo")
    assert p.j.litoral.permiso == OTONO
    elegir(robot, "Sacar ostras")
    assert "Sacas 3 kilos de ostras" in robot.dicho()
    ops = [texto(o) for o in menus_campo.opciones(p) if texto(o).startswith("El litoral")]
    assert len(ops) == 1 and "3 kilos de ostras" in ops[0]
    p.cfg["litoral"] = "no"
    assert not p.sis.litoral.opciones_lonja() and not p.sis.litoral.opciones_campo(lambda *a, **k: a)
