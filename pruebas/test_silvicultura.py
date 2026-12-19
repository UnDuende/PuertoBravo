"""Los aprovechamientos del bosque (silvicultura.py): cada producto sale de sus árboles y en su estación, una vez por
temporada y con el tope de una jornada; lo que se elabora; cuidar el monte (plagas, poda, certificación); el mantillo,
que abona la parcela; la venta justificada; y el menú, dentro de tu parcela forestal en la cooperativa."""
import json
import os
import random

from juego import bosque as B, config, contenido, menus_lugar, opciones_dep, rutas, silvicultura as S
from juego.formato import euros
from juego.menus import Menu
from ayudas import partida, elegir, texto
from ayudas.menus import opciones_del_menu, secciones_del_menu

OTONO, INVIERNO, PRIMAVERA, VERANO = 1, 8, 15, 22          # el primer día de cada estación en una partida nueva


def _bosque(robot, arboles, dinero=50000):
    """Una partida con la parcela forestal y esos árboles ya hechos: {"nogal": 10}."""
    p = partida(robot, dinero=dinero)
    p.lluvia = False
    p.j.bosque.parcela = True
    for ident, n in arboles.items():
        p.j.bosque.rodales[ident] = {"adultos": n, "jovenes": []}
    return p


def test_la_opcion_con_sus_grados_y_los_datos_con_sentido(robot):
    assert config.POR_DEFECTO["silvicultura"] == "normal" and config.OPCIONES["silvicultura"] == ["normal", "sin_plagas", "no"]
    assert "silvicultura" in opciones_dep.FOTO and contenido.SISTEMAS["silvicultura"] == "vida"
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["silvicultura"][0]) == set(S.AJ._n) | set(S.AJ._l) | {"id"}
    especies = {e["id"] for e in d["especies_bosque"]}
    prod = {x["id"]: x for x in d["productos_silvicultura"]}
    for x in prod.values():                                   # cada producto, de árboles que existen
        assert set(x["especies"]) <= especies, x
    assert prod["corcho"]["especies"] == ["alcornoque"] and prod["corcho"]["temporada"] == ["verano"]
    assert prod["castanas"]["especies"] == ["castano"] and prod["nueces"]["especies"] == ["nogal"]
    assert prod["trufa"]["coste"] > 0 and prod["trufa"]["temporada"] == ["invierno"]
    assert prod["mantillo"].get("abono") is True
    for r in d["recetas_silvicultura"]:
        assert r["entrada"] in prod or r["entrada"].startswith("tablones:"), r
        assert r["una"].startswith(("un ", "una ")), r
    from editor import esquema
    assert {"ajuste_silvicultura", "producto_silvicultura", "receta_silvicultura"} <= set(esquema.ESQUEMAS)
    assert {"especies", "kg_arbol", "kg_dia", "abono"} <= {c["k"] for c in esquema.ESQUEMAS["producto_silvicultura"]["campos"]}
    robot.nueva_partida()
    ops = opciones_del_menu(robot)
    assert len(ops["silvicultura"].ayuda) > 300 and "alcornoques" in ops["silvicultura"].ayuda
    seccion = next(t for t, claves in secciones_del_menu(robot) if "silvicultura" in claves)
    assert seccion.startswith("El campo, la caza y la pesca"), seccion


def test_los_frutos_salen_de_sus_arboles_en_su_estacion_una_vez_por_temporada(robot):
    p = _bosque(robot, {"nogal": 10, "pino": 5})
    s = p.sis.silvicultura
    p.dia = VERANO
    assert s.recoger("nueces") == "Ahora no es temporada de nueces: se recoge en otoño."
    assert s.recoger("corcho") == "En tu parcela no hay árboles hechos que den corcho."
    p.dia = OTONO
    nueces = S.producto("nueces")
    assert s.total_temporada(nueces) == 10 * nueces["kg_arbol"]          # 80 kilos de 10 nogales
    assert s.recoger("nueces") == "Recoges 70 kilos de nueces en tu bosque. Esta temporada quedan unos 10 kilos por recoger."
    assert s.recoger("nueces") == "Por hoy ya has recogido nueces. Mañana puedes seguir."
    p.dia = OTONO + 1
    assert s.recoger("nueces") == "Recoges 10 kilos de nueces en tu bosque. Con eso ya no queda más esta temporada."
    p.dia = OTONO + 2
    assert s.recoger("nueces") == "Ya has recogido todo lo que tus árboles dan de nueces esta temporada."
    assert p.j.silvicultura.brutos["nueces"] == 80
    p.dia = OTONO + 28                                         # el otoño siguiente, otra vez
    assert s.recoger("nueces").startswith("Recoges 70 kilos de nueces")
    p.j.bosque.rodales["nogal"]["adultos"] = 0                  # talados, ya no dan nada
    assert s.quedan(nueces) == 0
    p.dia = OTONO                                              # las setas salen al pie de los pinos
    assert s.recoger("setas").startswith("Recoges 1,5 kilos de setas")


def test_la_trufa_cuesta_el_perro_y_el_corcho_suena_al_descorche(robot, monkeypatch):
    p = _bosque(robot, {"roble": 20, "alcornoque": 10})
    s = p.sis.silvicultura
    oidos = []
    monkeypatch.setattr(p, "son", lambda n, *a, **k: oidos.append(n))
    p.dia = INVIERNO
    dinero = p.j.dinero
    assert s.recoger("trufa") == "Recoges 0,6 kilos de trufa en tu bosque. Esta temporada quedan unos 0,4 kilos por recoger."
    assert p.j.dinero == dinero - S.producto("trufa")["coste"] and oidos[-1] == "perro_olfatea"
    p.dia = VERANO
    assert s.recoger("corcho").startswith("Recoges 60 kilos de corcho") and oidos[-1] == "corcho_descorche"


def test_se_elabora_con_lo_recogido_y_con_los_tablones_de_la_serreria(robot):
    p = _bosque(robot, {"pino": 30})
    s, st = p.sis.silvicultura, p.j.silvicultura
    st.brutos["pinas"] = 30
    assert s.elaborar("pinones") == "Elaboras una bolsa de un kilo de piñones: gastas 25 kilos de piñas."
    assert st.brutos["pinas"] == 5 and st.productos["pinones"] == 1
    assert s.elaborar("pinones") == "Para eso hacen falta 25 kilos de piñas, y tienes 5."
    st.brutos["nueces"] = 4
    assert s.elaborar("nueces_peladas") == "Elaboras 3 bolsas de medio kilo de nueces peladas: gastas 4 kilos de nueces."
    assert "nueces" not in st.brutos
    assert s.elaborar("barrica") == "Para eso hacen falta 50 kilos de tablones de roble, y tienes 0."
    p.j.bosque.tablones["roble"] = 60.0
    dinero = p.j.dinero
    assert s.elaborar("barrica") == "Elaboras una barrica de roble: gastas 50 kilos de tablones de roble."
    assert p.j.bosque.tablones["roble"] == 10.0 and p.j.dinero == dinero - S.receta("barrica")["coste"]


def test_se_vende_en_la_cooperativa_y_se_justifica_y_la_certificacion_paga_algo_mas(robot, monkeypatch):
    p = _bosque(robot, {"castano": 10})
    s, st = p.sis.silvicultura, p.j.silvicultura
    st.brutos["castanas"] = 100
    st.productos["castanas_pilongas"] = 2
    justificado = []
    monkeypatch.setattr(contenido, "ingreso", lambda p_, fuente, n, **kw: justificado.append((fuente, n)))
    valor = s.valor()
    assert 0.9 * (100 * 1.3 + 2 * 5) <= valor <= 1.1 * (100 * 1.3 + 2 * 5)
    dinero = p.j.dinero
    t = s.vender()
    assert t == "La cooperativa te compra lo del bosque: 100 kilos de castañas, 2 bolsas de un kilo de castañas pilongas. Te paga {e}.".format(e=euros(valor))
    assert p.j.dinero == dinero + valor and justificado == [("vida", valor)] and not st.brutos and not st.productos
    assert s.vender() == "No tienes nada del bosque para vender."
    st.brutos["castanas"] = 100
    sin = s.valor()
    madera = p.sis.bosque.precio_hoy(1.0, "x")
    assert s.certificar().startswith("El técnico certifica")
    assert s.valor() > sin and abs(p.sis.bosque.precio_hoy(1.0, "x") - madera * 1.08) < 1e-6        # también la madera
    assert s.certificar() == "No hace falta todavía: aún le quedan 112 días."


def test_la_plaga_seca_arboles_y_tratar_o_la_opcion_la_evitan(robot):
    p = _bosque(robot, {"pino": 50})
    s = p.sis.silvicultura
    S.AJ.n["plaga_pct"] = 100
    p.dia = OTONO
    s._al_dia(OTONO, azar=random.Random(1))
    assert p.sis.bosque.arboles_total() == 50                  # en otoño no hay plaga
    p.dia = PRIMAVERA
    s._al_dia(PRIMAVERA, azar=random.Random(1))
    assert p.sis.bosque.arboles_total() == 45 and "se han secado 5 árboles" in robot.dicho()
    assert s.tratar().startswith("Tratas el arbolado")
    p.dia = PRIMAVERA + 1
    s._al_dia(PRIMAVERA + 1, azar=random.Random(1))
    assert p.sis.bosque.arboles_total() == 45
    p.j.silvicultura.gestion = {}
    p.cfg["silvicultura"] = "sin_plagas"
    p.dia = PRIMAVERA + 2
    s._al_dia(PRIMAVERA + 2, azar=random.Random(1))
    assert p.sis.bosque.arboles_total() == 45


def test_podar_da_mas_y_el_mantillo_abona_la_parcela(robot, monkeypatch):
    p = _bosque(robot, {"castano": 10})
    s, st = p.sis.silvicultura, p.j.silvicultura
    p.dia = OTONO
    castanas = S.producto("castanas")
    antes = s.total_temporada(castanas)
    assert s.podar().startswith("Podas y abonas los árboles")
    assert abs(s.total_temporada(castanas) - antes * 1.2) < 1e-6
    st.brutos["mantillo"] = 500
    monkeypatch.setattr(p, "parcela_tiene", lambda: True)
    llamadas = []
    monkeypatch.setattr(p.sis.sanidad_cultivos, "abonar", lambda kilos, origen="estiercol": llamadas.append((kilos, origen)) or 300)
    assert s.puede_abonar()
    assert s.mantillo() == "Te llevas 300 kilos de mantillo del bosque a tu parcela de cultivo."
    assert llamadas == [(500, "mantillo")] and st.brutos["mantillo"] == 200


def test_se_llega_desde_la_parcela_forestal_de_la_cooperativa_y_con_no_desaparece(robot):
    from juego import menus_campo
    p = _bosque(robot, {"nogal": 10})
    l = p.lugares["vs_cooperativa"]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj, p.dia = 9 * 60.0, OTONO
    robot.frames(1)
    menus_lugar.lugar(p, l)
    elegir(robot, "Tu parcela forestal")
    elegir(robot, "Aprovechamientos del bosque")
    assert isinstance(robot.app.pila[-1], Menu) and robot.app.pila[-1].titulo == "Aprovechamientos del bosque"
    elegir(robot, "Recoger lo del bosque")
    elegir(robot, "Recoger nueces")
    assert "Recoges 70 kilos de nueces" in robot.dicho() and p.j.silvicultura.brutos["nueces"] == 70
    ops = [texto(o) for o in menus_campo.opciones(p) if texto(o).startswith("Lo de tu bosque")]
    assert len(ops) == 1 and "70 kilos de nueces" in ops[0]
    p.cfg["silvicultura"] = "no"
    assert not p.sis.silvicultura.opciones_bosque() and not p.sis.silvicultura.opciones_campo(lambda *a, **k: a)
