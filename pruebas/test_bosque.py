"""El bosque y la madera (bosque.py): la parcela forestal se compra y se trabaja en la cooperativa del campo, los árboles
crecen por días, se talan, se asierran y se venden; los incendios y el desbroce; y en el móvil solo se ve cómo está."""
import json
import os
import random

from juego import bosque as B, config, contenido, menus_lugar, opciones_dep, rutas
from juego.formato import euros
from juego.menus import Menu
from ayudas import partida, elegir, texto, al_juego
from ayudas.menus import opciones_del_menu, secciones_del_menu, cambiar_opcion


def _cooperativa(robot, p, dia=1):
    """Te deja delante de la cooperativa del campo, el día que se diga (el 1 es otoño, tiempo de plantar)."""
    l = p.lugares["vs_cooperativa"]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj = 9 * 60.0
    p.dia = dia
    p.lluvia = False
    robot.frames(1)
    return l


def _menu_bosque(robot, p, l):
    menus_lugar.lugar(p, l)
    elegir(robot, "Comprar una parcela forestal" if not p.j.bosque.parcela else "Tu parcela forestal")
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "Tu parcela forestal", m
    return m


def test_la_opcion_con_sus_grados_en_el_campo(robot):
    assert config.POR_DEFECTO["bosque"] == "normal" and config.OPCIONES["bosque"] == ["normal", "sin_incendios", "no"]
    assert "bosque" in opciones_dep.FOTO and contenido.SISTEMAS["bosque"] == "vida"
    robot.nueva_partida()
    ops = opciones_del_menu(robot)
    assert len(ops["bosque"].ayuda) > 200 and "cooperativa" in ops["bosque"].ayuda
    seccion = next(t for t, claves in secciones_del_menu(robot) if "bosque" in claves)
    assert seccion.startswith("El campo, la caza y la pesca"), seccion
    r = cambiar_opcion(robot, "bosque", deshacer=False)
    assert r.antes == "normal" and r.despues == "sin_incendios"


def test_los_datos_traen_las_especies_con_su_madera_y_el_editor_sus_formularios():
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["bosque"][0]) == set(B.AJ._n) | set(B.AJ._l) | {"id"}
    esp = {e["id"]: e for e in d["especies_bosque"]}
    assert set(esp) == {"pino", "roble", "eucalipto", "chopo", "alcornoque", "nogal", "castano", "avellano"}
    assert esp["chopo"]["dias"] < esp["eucalipto"]["dias"] < esp["pino"]["dias"] < esp["roble"]["dias"]      # en el orden de la vida real
    assert esp["avellano"]["dias"] < esp["pino"]["dias"] < esp["castano"]["dias"] <= esp["alcornoque"]["dias"] < esp["nogal"]["dias"]
    assert esp["nogal"]["tablon_precio"] > esp["roble"]["tablon_precio"] > esp["castano"]["tablon_precio"] > esp["alcornoque"]["tablon_precio"]
    assert esp["castano"]["madera"] == "castaño" and esp["alcornoque"]["madera"] == "alcornoque"      # el corcho es de la corteza, no de la madera
    for e in esp.values():                                       # ninguna madera rinde mucho más por sitio y día que el pino
        rinde = e["madera_kg"] * 0.35 * e["tablon_precio"] / e["plazas"] / e["dias"]
        assert rinde <= 1.2 * esp["pino"]["madera_kg"] * 0.35 * esp["pino"]["tablon_precio"] / esp["pino"]["dias"], e
    assert esp["roble"]["tablon_precio"] > esp["pino"]["tablon_precio"] and esp["roble"]["plazas"] > 1
    for e in esp.values():
        assert e["uno"].startswith("un ") and not e["nombre"].startswith("el ") and e["tablon_precio"] > 5 * e["troncos_precio"]
        assert 100 <= e["madera_kg"] <= 1500, e
    from editor import esquema
    assert {"ajuste_bosque", "especie_bosque"} <= set(esquema.ESQUEMAS)
    claves = {c["k"] for c in esquema.ESQUEMAS["especie_bosque"]["campos"]}
    assert {"uno", "madera", "plazas", "troncos_precio", "tablon_precio"} <= claves


def test_se_compra_en_la_cooperativa_se_planta_crece_se_tala_se_asierra_y_se_vende(robot):
    p = partida(robot, dinero=20000)
    l = _cooperativa(robot, p, dia=1)
    m = _menu_bosque(robot, p, l)
    elegir(robot, "Comprar la parcela forestal")
    assert p.j.bosque.parcela and p.j.dinero == 20000 - B.AJ.entero("precio_parcela")
    pino = p.sis.bosque.especie("pino")
    elegir(robot, "Plantar árboles")
    elegir(robot, "Plantar 10 pinos")
    assert "Plantas 10 pinos. Estarán para cortar dentro de 84 días." in robot.dicho()
    elegir(robot, "Plantar árboles")
    elegir(robot, "Plantar uno: un pino")
    assert "Plantas un pino. Estará para cortar dentro de 84 días." in robot.dicho()
    assert p.sis.bosque.ocupadas() == 11 and p.j.dinero == 20000 - B.AJ.entero("precio_parcela") - 11 * pino["precio_planton"]
    p.cfg["bosque"] = "sin_incendios"
    for d in range(2, 2 + pino["dias"]):                         # crecen un día cada día
        p.sis.bosque._al_dia(d, azar=random.Random(0))
    assert p.sis.bosque.rodal("pino")["adultos"] == 11
    assert "11 pinos: 11 para cortar y 0 creciendo" in p.sis.bosque.estado_txt()
    al_juego(robot)
    m = _menu_bosque(robot, p, l)
    elegir(robot, "Talar árboles")
    elegir(robot, "Talar un pino")
    assert "Talas un pino y apilas 450 kilos de troncos" in robot.dicho() and "el pino" not in robot.dicho()
    elegir(robot, "Talar árboles")
    elegir(robot, "Talar hoy todo lo que puedas: pinos")
    assert "Talas 10 pinos y apilas 4500 kilos de troncos" in robot.dicho()
    assert p.j.bosque.troncos["pino"] == 4950
    m.refrescar(False)
    precio_troncos = p.sis.bosque.valor_troncos()
    assert 0.8 * 4950 * 0.05 <= precio_troncos <= 1.2 * 4950 * 0.05
    dinero = p.j.dinero
    elegir(robot, "Llevar los troncos a la serrería")
    assert p.j.dinero == dinero - int(round(4950 * B.AJ("aserrado_kg")))
    sale = round(4950 * (1 - B.AJ("aserrado_merma") / 100.0), 1)          # serrín, costeros y el agua que suelta al secarse
    assert p.j.bosque.troncos == {} and p.j.bosque.tablones["pino"] == sale and 0.3 <= sale / 4950 <= 0.4
    assert "{kg} kilos de tablones".format(kg=int(round(sale))) in robot.dicho()
    valor = p.sis.bosque.valor_tablones()
    assert valor > 3 * precio_troncos
    dinero = p.j.dinero
    elegir(robot, "Vender los tablones")
    assert p.j.dinero == dinero + valor and p.j.bosque.tablones == {}
    assert "kilos de tablones por " + euros(valor) in robot.dicho()


def test_solo_se_planta_en_otono_e_invierno_y_no_caben_mas_de_los_sitios(robot):
    p = partida(robot, dinero=50000)
    b = p.sis.bosque
    p.j.bosque.parcela = True
    p.dia = 22                                                   # verano
    assert "no es tiempo de plantar" in b.plantar("pino", 1)
    p.dia = 8                                                    # invierno
    assert "Plantas 50 robles" in b.plantar("roble", 50) and b.ocupadas() == 150
    assert "queda sitio para 0" in b.plantar("chopo", 1)


def test_el_incendio_de_verano_quema_arboles_y_desbrozar_lo_hace_menos_probable(robot):
    p = partida(robot, dinero=50000)
    b = p.sis.bosque
    p.j.bosque.parcela = True
    p.dia = 1
    b.plantar("pino", 100)
    p.dia = 22                                                   # verano
    B.AJ.n["incendio_verano_pct"] = 100
    b._al_dia(22, azar=random.Random(3))
    quedan = b.ocupadas()
    assert quedan == 70 and p.j.bosque.stats["quemados"] == 30
    assert "se han quemado 30 árboles" in robot.dicho()
    B.AJ.n["incendio_verano_pct"] = 50
    assert "desbrozando" in b.desbrozar()
    quemas = 0
    for d in range(23, 23 + 20):                                  # con el desbroce, la probabilidad baja a 15
        antes = b.ocupadas()
        b._al_dia(d, azar=random.Random(d))
        quemas += b.ocupadas() < antes
    assert quemas < 8
    p.cfg["bosque"] = "sin_incendios"
    B.AJ.n["incendio_verano_pct"] = 100
    antes = b.ocupadas()
    b._al_dia(60, azar=random.Random(1))
    assert b.ocupadas() == antes


def test_en_el_movil_solo_se_ve_y_con_no_desaparece(robot):
    from juego import menus_campo
    p = partida(robot)
    assert not [o for o in menus_campo.opciones(p) if "parcela forestal" in texto(o)]
    p.j.bosque.parcela = True
    ops = [o for o in menus_campo.opciones(p) if texto(o).startswith("Tu parcela forestal")]
    assert len(ops) == 1 and ops[0].accion is None
    l = _cooperativa(robot, p)
    p.cfg["bosque"] = "no"
    assert not p.sis.bosque.opciones_lugar(l) and not p.sis.bosque.opciones_campo(lambda *a, **k: a)
