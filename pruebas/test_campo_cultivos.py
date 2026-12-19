"""La parcela y lo que se hace con la cosecha: el silo de grano y su calidad (agronomia.py), el suelo y las plagas
(sanidad_cultivos.py), el huerto y los frutales de la granja (huerto.py) y el obrador (agroindustria.py), con su menú de la
granja (menus_granja.py), sus opciones en El campo, la caza y la pesca, lo que sale en el móvil y lo que lee el editor.

Cubre: agronomia, sanidad_cultivos, huerto, agroindustria, menus_granja, cultivo, trabajos_mundo (la parcela)."""
import random

import pygame

from ayudas import elegir, partida, texto
from ayudas.menus import cambiar_opcion
from juego import agroindustria, agronomia, agua_campo, certificacion_campo, contenido, registro_productos, cultivo, huerto, menus_campo, menus_trabajos_mundo as MT, mundo as M, sanidad_cultivos, trabajos_mundo as TM
from juego.entidades import Jugador
from juego.menus import Menu


def _campo():
    return next(c for c in TM.CAMPOS if c["id"] == "villaseca")


def _cultivo(ident):
    return next(c for c in TM.CULTIVOS if c["id"] == ident)


def _partida(robot, dia=15, **opciones):
    p = partida(robot, dinero=100000, **opciones)
    p.dia = dia                                                     # el 15, primavera
    p.lluvia = False
    p.j.veh = None
    if "v01" not in p.completadas:                                  # la confianza del jefe de la cooperativa
        p.completadas.append("v01")
    p.sis.sanidad_cultivos._azar = random.Random(7)
    return p


def _ciclo(p, ident, labrada=False, cuidar=True):
    """Alquila (si hace falta), siembra y lleva un cultivo hasta cosecharlo, regando y escardando cada día. Devuelve los kilos."""
    if not p.parcela_tiene():
        assert p.parcela_alquilar(_campo())
    p.parcela()["hasta"] = p.dia + 100                              # que no se acabe el alquiler a mitad
    p.parcela()["labrada"] = labrada
    c = _cultivo(ident)
    p.parcela_sembrar(c)
    assert p.parcela_cultivo() is c
    for _ in range(cultivo.dias(c)):
        p.dia += 1
        p.lluvia = False
        p._parcela_dia()
        if cuidar:
            p.parcela_regar()
            p.parcela_escardar()
    antes = int(p.parcela().get("kg", 0) or 0)
    p.parcela_cosechar()
    return int(p.parcela()["kg"]) - antes


def _cooperativa(p):
    return MT.menu_campo(p, p.lugares["vs_cooperativa"], _campo())


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


# ====================================================================== el silo de grano
def test_el_silo_clasifica_guarda_y_vende_con_su_dinero(robot):
    p = _partida(robot, sanidad_cultivos="no")
    s = p.sis.agronomia
    kg = _ciclo(p, "tomate", labrada=True)
    assert kg > 0 and p.parcela()["kg_salud"] > 100              # labrada: la salud pasa de 100
    frase = s.guardar_cosecha()
    assert "de calidad excelente" in frase and "tomates" in frase
    assert s.lotes() == [("tomate", "excelente", kg)] and p.parcela()["kg"] == 0
    dinero = p.j.dinero
    frase = s.vender_lote("tomate", "excelente")
    cobrado = p.j.dinero - dinero
    assert cobrado > kg * _cultivo("tomate")["precio_kg"]          # la calidad excelente paga más que el precio de base
    assert agronomia.euros(cobrado) in frase and s.total_silo() == 0


def test_sin_labrar_no_se_llega_a_excelente(robot):
    p = _partida(robot, sanidad_cultivos="no")
    _ciclo(p, "tomate", labrada=False)
    assert p.parcela()["kg_salud"] <= 100
    assert "de calidad excelente" not in p.sis.agronomia.guardar_cosecha()
    assert p.sis.agronomia.lotes()[0][1] == "buena"


def test_el_silo_tiene_tope_y_guarda_lo_que_cabe(robot):
    p = _partida(robot)
    s = p.sis.agronomia
    cap = agronomia.AJ.entero("capacidad_silo")
    p.parcela_alquilar(_campo())
    p.parcela().update(kg=cap + 50, kg_nombre="trigo", kg_id="trigo", kg_salud=90.0)
    assert "solo caben {n} kilos".format(n=cap) in s.guardar_cosecha()
    assert p.parcela()["kg"] == 50 and s.total_silo() == cap
    assert "lleno" in s.guardar_cosecha()


def test_los_pedidos_mayoristas_pagan_con_prima_y_caducan(robot):
    p = _partida(robot)
    s = p.sis.agronomia
    pedidos = s.pedidos_hoy()
    assert len(pedidos) == agronomia.AJ.entero("pedidos_dia")
    it = pedidos[0]
    dinero = p.j.dinero
    assert "No tienes en el silo" in s.entregar_pedido(it["id"]) and p.j.dinero == dinero
    s.silo()[it["cultivo"]] = {it["calidad"]: it["kg"] + 10}
    frase = s.entregar_pedido(it["id"])
    assert p.j.dinero == dinero + it["total"] and agronomia.euros(it["total"]) in frase
    assert it["total"] > int(it["kg"] * s.precio_kg(it["cultivo"], it["calidad"]) * 1.1)      # con la prima
    assert s.silo()[it["cultivo"]][it["calidad"]] == 10 and it not in s.pedidos_hoy()
    p.dia += 1
    assert s.pedidos_hoy() is not pedidos


def test_la_venta_del_silo_se_justifica_en_un_servidor(robot, monkeypatch):
    p = _partida(robot)
    vistos = []
    monkeypatch.setattr(contenido, "ingreso", lambda jug, fuente, n, **kw: vistos.append((fuente, n)))
    p.sis.agronomia.silo()["trigo"] = {"normal": 100}
    dinero = p.j.dinero
    p.sis.agronomia.vender_lote("trigo", "normal")
    assert vistos == [("vida", p.j.dinero - dinero)]
    assert contenido.SISTEMAS["agronomia"] == "vida"


def test_el_silo_desde_el_menu_de_la_parcela(robot):
    p = _partida(robot)
    p.parcela_alquilar(_campo())
    p.parcela().update(kg=80, kg_nombre="trigo", kg_id="trigo", kg_salud=90.0)
    _cooperativa(p)
    elegir(robot, "Tu parcela")
    elegir(robot, "Silo de grano")
    assert robot.app.pila[-1].titulo == "El silo de grano"
    elegir(robot, "Guardar en el silo")
    assert p.sis.agronomia.lotes() == [("trigo", "buena", 80)]
    p.cfg["agronomia"] = False
    assert p.sis.agronomia.opciones_parcela() == []


# ====================================================================== el suelo y las plagas
def test_la_fertilidad_cambia_los_kilos(robot):
    p = _partida(robot)
    sanidad_cultivos.AJ.n["plaga_pct"] = 0                           # sin plagas: solo cuenta el suelo
    kilos = {}
    for fert in (90.0, 15.0):
        p.dia = 15
        p.j.sanidad_cultivos.fertilidad = fert
        p.j.sanidad_cultivos.ultimo_cultivo = ""
        kilos[fert] = _ciclo(p, "tomate")
    assert kilos[90.0] > kilos[15.0] * 1.15


def test_la_cosecha_se_lleva_el_suelo_y_las_legumbres_lo_devuelven(robot):
    p = _partida(robot, dia=1)                                      # otoño: trigo y habas
    sc = p.j.sanidad_cultivos
    sanidad_cultivos.AJ.n["plaga_pct"] = 0
    f0 = sc.fertilidad
    _ciclo(p, "trigo")
    assert sc.fertilidad < f0
    p.dia = 1 + 28                                                  # el otoño siguiente
    f1 = sc.fertilidad
    _ciclo(p, "trigo")                                              # repetir: agota más
    assert sc.repetido == 1 and f1 - sc.fertilidad > abs(_cultivo("trigo")["suelo"])
    p.dia = 1 + 56
    f2 = sc.fertilidad
    _ciclo(p, "habas")
    assert sc.fertilidad > f2 and sc.repetido == 0


def test_la_plaga_come_kilos_y_calidad_y_se_ve_al_inspeccionar(robot):
    p = _partida(robot)
    p.parcela_alquilar(_campo())
    p.parcela_sembrar(_cultivo("tomate"))
    sc = p.j.sanidad_cultivos
    sc.plaga, sc.plaga_vista = 15.0, False
    s = p.sis.sanidad_cultivos
    assert all("Tratar la plaga" not in texto(o) for o in s.opciones_parcela(lambda: None))      # no se ha visto
    s.inspeccionar()
    assert sc.plaga_vista and "plaga" in robot.dicho()
    for _ in range(4):
        p.dia += 1
        p._parcela_dia()
        p.parcela_regar()
        p.parcela_escardar()
    assert sc.plaga >= sanidad_cultivos.AJ("plaga_visible")
    factor, tope = s.al_cosechar(_cultivo("tomate"))
    assert factor < 0.9 and tope == "normal"


def test_el_quimico_quita_suelo_obliga_a_esperar_y_limita_la_calidad(robot):
    p = _partida(robot, sanidad_cultivos="normal")
    s, sc = p.sis.sanidad_cultivos, p.j.sanidad_cultivos
    p.parcela_alquilar(_campo())
    p.parcela()["labrada"] = True
    p.parcela_sembrar(_cultivo("tomate"))
    sc.plaga, sc.plaga_vista = 20.0, True
    sanidad_cultivos.AJ.n["quimico_pct"] = 100
    sanidad_cultivos.AJ.n["plaga_pct"] = 0
    fert, dinero = sc.fertilidad, p.j.dinero
    s.tratar(True)
    assert sc.plaga == 0 and sc.fertilidad < fert and p.j.dinero == dinero - sanidad_cultivos.AJ.entero("quimico_precio")
    p.parcela()["siembra"] = p.dia - 20                            # ya estaría para cosechar
    p.parcela_cosechar()
    assert p.parcela_cultivo() is not None and "plazo de seguridad" in robot.dicho()
    p.dia += sanidad_cultivos.AJ.entero("plazo_seguridad")
    p.parcela()["salud"] = 115.0
    p.parcela_cosechar()
    assert p.parcela_cultivo() is None and p.parcela()["kg_tope"] == "buena"
    assert "de buena calidad" in p.sis.agronomia.guardar_cosecha()


def test_el_ecologico_no_quita_suelo(robot):
    p = _partida(robot)
    s, sc = p.sis.sanidad_cultivos, p.j.sanidad_cultivos
    p.parcela_alquilar(_campo())
    p.parcela_sembrar(_cultivo("tomate"))
    sc.plaga, sc.plaga_vista = 20.0, True
    sanidad_cultivos.AJ.n["eco_pct"] = 100
    fert = sc.fertilidad
    s.tratar(False)
    assert sc.plaga == 0 and sc.fertilidad == fert and not sc.quimico_ciclo


def test_abonar_sube_el_suelo_con_tope_y_dice_los_kilos_usados(robot):
    p = _partida(robot)
    s, sc = p.sis.sanidad_cultivos, p.j.sanidad_cultivos
    assert s.abonar(500, "estiercol") == 0                         # sin parcela no se abona
    p.parcela_alquilar(_campo())
    fert = sc.fertilidad
    usados = s.abonar(500, "estiercol")
    assert usados == 500 and sc.fertilidad == fert + 500 / sanidad_cultivos.AJ("abono_kg_punto")
    assert "estiércol de tu ganado" in robot.dicho()
    usados = s.abonar(100000, "estiercol")                         # de más: solo lo que admite hasta la próxima cosecha
    assert 0 < usados < 100000 and s.cabe_abono() == 0
    assert s.abonar(100, "compra") == 0 and "quemaría" in robot.dicho()


def test_el_abono_verde_no_deja_sembrar_y_luego_sube_el_suelo(robot):
    p = _partida(robot)
    s, sc = p.sis.sanidad_cultivos, p.j.sanidad_cultivos
    p.parcela_alquilar(_campo())
    s.abono_verde()
    fert = sc.fertilidad
    p.parcela_sembrar(_cultivo("tomate"))
    assert p.parcela_cultivo() is None and "abono verde" in robot.dicho()
    for _ in range(sanidad_cultivos.AJ.entero("verde_dias")):
        p.dia += 1
        p._parcela_dia()
    assert sc.fertilidad == fert + sanidad_cultivos.AJ("verde_suelo")
    p.parcela_sembrar(_cultivo("tomate"))
    assert p.parcela_cultivo() is not None


def test_el_analisis_dice_el_cultivo_por_su_nombre(robot):
    p = _partida(robot)
    _ciclo(p, "tomate")
    p.sis.sanidad_cultivos.analizar()
    dicho = robot.dicho()
    assert "Último cultivo: tomates" in dicho and "fertilidad" in dicho


def test_la_ayuda_de_buenas_practicas_pide_condiciones(robot):
    p = _partida(robot)
    s, sc = p.sis.sanidad_cultivos, p.j.sanidad_cultivos
    p.parcela_alquilar(_campo())
    dinero = p.j.dinero
    s.cobrar_ayuda()
    assert p.j.dinero == dinero and "sembrada" in robot.dicho()      # sin sembrar, nada
    p.parcela_sembrar(_cultivo("tomate"))
    sc.fertilidad = 80.0
    dinero = p.j.dinero
    s.cobrar_ayuda()
    assert p.j.dinero == dinero and "análisis" in robot.dicho()      # sin análisis reciente, nada
    s.analizar()
    dinero = p.j.dinero
    s.cobrar_ayuda()
    n = sanidad_cultivos.AJ.entero("ayuda_euros")
    assert p.j.dinero == dinero + n and sanidad_cultivos.euros(n) in robot.dicho()
    dinero = p.j.dinero
    s.cobrar_ayuda()                                                # una vez por semana
    assert p.j.dinero == dinero
    assert n < TM.AJ.entero("parcela_precio")                       # es menos que el alquiler: no es dinero gratis


def test_sin_sanidad_todo_es_como_antes(robot):
    p = _partida(robot, sanidad_cultivos="no")
    s = p.sis.sanidad_cultivos
    p.parcela_alquilar(_campo())
    assert s.opciones_parcela(lambda: None) == [] and s.abonar(100) == 0
    assert s.al_cosechar(_cultivo("trigo")) == (1.0, None)


# ====================================================================== el huerto y los frutales
def _granja(p):
    p.j.mundo_vida.granja = True


def test_el_huerto_desde_la_granja_de_la_siembra_a_la_venta(robot):
    p = _partida(robot)
    _cooperativa(p)
    assert not any(t.startswith("Tu granja") for t in _textos(robot))      # sin granja, no hay entrada
    robot.app.cerrar(robot.app.pila[-1])
    _granja(p)
    _cooperativa(p)
    elegir(robot, "Tu granja")
    elegir(robot, "El huerto")
    assert robot.app.pila[-1].titulo == "El huerto de tu granja"
    elegir(robot, "Bancal 1")
    elegir(robot, "lechugas")
    b = p.j.huerto.bancales[0]
    assert b["cultivo"] == "lechugas" and "Siembras lechugas en el bancal 1" in robot.dicho()
    h = huerto.hortaliza("lechugas")
    for _ in range(cultivo.dias(h)):
        p.dia += 1
        p.lluvia = False
        p.sis.huerto._al_dia(p.dia)
        p.sis.huerto.cuidar()
    assert "lechugas para coger" in robot.dicho()
    elegir(robot, "Bancal 1", refrescar=True)
    assert p.j.huerto.cosecha.get("lechugas", 0) >= h["kg"] * 0.9 and p.j.huerto.bancales[0]["cultivo"] is None
    robot.app.cerrar(robot.app.pila[-1])
    dinero = p.j.dinero
    elegir(robot, "Vender a la cooperativa lo cosechado", refrescar=True)
    assert p.j.dinero > dinero and not p.j.huerto.cosecha and "Te pagan" in robot.dicho()


def test_el_invernadero_deja_sembrar_fuera_de_temporada(robot):
    p = _partida(robot, dia=8)                                      # invierno: las judías no se siembran al aire libre
    _granja(p)
    hu = p.sis.huerto
    judias = huerto.hortaliza("judias")
    hu.sembrar(0, judias)
    assert hu.bancales()[0]["cultivo"] is None and "invernadero" in robot.dicho()
    hu.comprar_invernadero()
    assert hu.bancales()[0]["invernadero"]
    hu.sembrar(0, judias)
    assert hu.bancales()[0]["cultivo"] == "judias"
    p.lluvia = True
    agua = hu.bancales()[0]["agua"]
    p.dia += 1
    hu._al_dia(p.dia)
    assert hu.bancales()[0]["agua"] < agua                          # bajo plástico la lluvia no riega
    assert "fuera" not in cultivo.crecer(dict(hu.bancales()[0]), judias, "invierno", False, p.dia, hu._numeros(True), invernadero=True)


def test_el_jornalero_cobra_y_se_va_si_no_hay_dinero(robot):
    p = _partida(robot)
    _granja(p)
    hu = p.sis.huerto
    hu.sembrar(0, huerto.hortaliza("lechugas"))
    hu.jornalero()
    p.j.dinero, p.j.banco = 100, 0
    hu.bancales()[0]["agua"] = 10.0
    p.dia += 1
    hu._al_dia(p.dia)
    assert p.j.dinero == 100 - huerto.AJ.entero("jornal_dia") and hu.bancales()[0]["agua"] > 50
    p.j.dinero = 0
    p.dia += 1
    hu._al_dia(p.dia)
    assert not p.j.huerto.jornalero and "se va" in robot.dicho()


def test_los_frutales_dan_una_cosecha_al_ano_en_su_estacion(robot):
    p = _partida(robot, dia=1)                                      # otoño
    _granja(p)
    hu = p.sis.huerto
    olivo = huerto.frutal("olivo")
    hu.plantar(olivo)
    x = p.j.huerto.frutales["olivo"]
    assert x["n"] == huerto.AJ.entero("fila") and "olivos" in robot.dicho()
    assert not hu.listos(olivo, x)                                  # recién plantados no dan
    p.dia = 1 + 28                                                  # el otoño siguiente
    hu._al_dia(p.dia)
    assert hu.listos(olivo, x) and "olivos de la granja tienen la cosecha lista" in robot.dicho()
    hu.coger_frutales(olivo)
    kilos = p.j.huerto.cosecha["aceituna"]
    assert kilos >= x["n"] * olivo["kg"] * 0.8 and not hu.listos(olivo, x)
    p.dia += 3
    assert not hu.listos(olivo, x)                                  # una vez al año
    p.dia = 1 + 28 + 7                                              # el invierno: se podan
    hu.podar(olivo)
    p.dia = 1 + 56                                                  # el otoño del año siguiente, podados: dan más
    p.j.huerto.cosecha = {}
    hu.coger_frutales(olivo)
    assert p.j.huerto.cosecha["aceituna"] > kilos and p.j.huerto.cosecha["aceituna"] >= x["n"] * olivo["kg"] * 1.1


# ====================================================================== el obrador
def test_el_obrador_hace_aceite_con_tu_aceituna_y_lo_vende_en_tu_puesto(robot):
    p = _partida(robot)
    _granja(p)
    ai = p.sis.agroindustria
    aceite = agroindustria.receta("aceite")
    ai.elaborar(aceite)
    assert "obrador de nivel" in robot.dicho() and not p.j.agroindustria.producto
    ai.montar()
    ai.elaborar(aceite)
    assert "Hacen falta 25 kilos de aceituna" in robot.dicho()
    p.j.huerto.cosecha["aceituna"] = 30
    ai.elaborar(aceite)
    assert p.j.huerto.cosecha["aceituna"] == 5 and p.j.agroindustria.producto["aceite"] == aceite["sale"]
    assert "5 botellas de aceite de un litro" in robot.dicho()
    p.j.puesto_mercado.puesto, p.j.puesto_mercado.pagado_hasta = "mercado_pb", p.dia + 7
    l = p.lugares["mercado_pb"]
    ops = [o for o in p.sis.puesto_mercado.opciones_lugar(l) if texto(o).startswith("Vender lo de tu granja")]
    assert len(ops) == 1
    dinero = p.j.dinero
    ops[0].accion()
    cobrado = p.j.dinero - dinero
    assert cobrado >= int(aceite["sale"] * aceite["precio"] * 0.85) and agroindustria.euros(cobrado) in robot.dicho()
    assert not p.j.agroindustria.producto


def test_el_trigo_del_silo_se_hace_harina_y_el_puesto_tiene_un_tope_al_dia(robot):
    p = _partida(robot)
    _granja(p)
    ai = p.sis.agroindustria
    ai.montar()
    p.sis.agronomia.silo()["trigo"] = {"normal": 100}
    harina = agroindustria.receta("harina")
    for _ in range(4):
        ai.elaborar(harina)
    assert p.sis.agronomia.existencias("trigo") == 60 and p.j.agroindustria.producto["harina"] == 4 * harina["sale"]
    ai.vender(True)
    assert p.j.agroindustria.producto["harina"] == 4 * harina["sale"] - agroindustria.AJ.entero("demanda_dia")
    dinero = p.j.dinero
    ai.vender(True)
    assert p.j.dinero == dinero and "Vuelve mañana" in robot.dicho()
    ai.vender(False)                                                # a la cooperativa, todo, más barato
    assert p.j.dinero > dinero and not p.j.agroindustria.producto


def test_el_vino_pide_nivel_y_fermenta_unos_dias(robot):
    p = _partida(robot)
    _granja(p)
    ai = p.sis.agroindustria
    ai.montar()
    vino = agroindustria.receta("vino")
    p.j.huerto.cosecha["uva"] = 50
    ai.elaborar(vino)
    assert "nivel 2" in robot.dicho() and p.j.huerto.cosecha["uva"] == 50
    ai.montar()
    ai.elaborar(vino)
    assert p.j.agroindustria.proceso and not p.j.agroindustria.producto
    for _ in range(vino["dias"]):
        p.dia += 1
        ai._al_dia(p.dia)
    assert p.j.agroindustria.producto["vino"] == ai.salen(vino) and "botellas de vino" in robot.dicho()


def test_la_leche_sale_del_ganado_si_lo_hay_y_si_no_se_compra(robot):
    p = _partida(robot)
    _granja(p)
    ai = p.sis.agroindustria
    ai.montar()
    manteq = agroindustria.receta("mantequilla")
    assert ai.tienes("leche") == 0
    ai.comprar(manteq)
    assert ai.tienes("leche") == manteq["kg"]
    ai.elaborar(manteq)
    assert ai.tienes("leche") == 0 and p.j.agroindustria.producto["mantequilla"] == manteq["sale"]



def test_el_queso_y_la_mantequilla_salen_de_la_leche_de_tus_vacas_y_tus_cabras(robot):
    """El obrador gasta la leche del almacén de tu ganado (ganaderia.py), la de vaca primero y luego la de cabra."""
    p = _partida(robot)
    _granja(p)
    ai, g = p.sis.agroindustria, p.sis.ganaderia
    ai.montar()
    manteq, queso = agroindustria.receta("mantequilla"), agroindustria.receta("queso")
    p.j.ganaderia.productos = {"vaca": 30.0, "cabra": 40.0}
    assert ai.tienes("leche") == 70 and g.existencias("leche_cabra") == 40
    dinero = p.j.dinero
    ai.elaborar(manteq)
    assert p.j.agroindustria.producto["mantequilla"] == manteq["sale"] and p.j.dinero <= dinero
    assert p.j.ganaderia.productos == {"vaca": 30.0 - manteq["kg"], "cabra": 40.0}
    ai.montar()
    ai.elaborar(queso)
    assert p.j.ganaderia.productos["vaca"] == 0 and p.j.ganaderia.productos["cabra"] == 70.0 - manteq["kg"] - queso["kg"]
    assert p.j.agroindustria.proceso and not p.j.agroindustria.crudo.get("leche")
    p.cfg["ganaderia"] = False                                     # sin ganadería, su leche no cuenta
    assert ai.tienes("leche") == 0


# ====================================================================== el móvil, las opciones, el editor y el guardado
def test_en_el_movil_el_campo_dice_como_esta_todo(robot):
    p = _partida(robot)
    _granja(p)
    assert not any("Tu parcela" in texto(o) for o in menus_campo.opciones(p))
    p.parcela_alquilar(_campo())
    p.sis.agronomia.silo()["trigo"] = {"buena": 40}
    p.sis.huerto.sembrar(0, huerto.hortaliza("lechugas"))
    textos = [texto(o) for o in menus_campo.opciones(p)]
    assert any(t.startswith("Tu parcela") and "Suelo con fertilidad" in t for t in textos)
    assert any("40 kilos de trigo de buena calidad" in t for t in textos)
    assert any(t.startswith("Huerto: 4 bancales, sembrados 1") for t in textos)


def test_las_opciones_estan_en_el_campo_con_sus_grados(robot):
    _partida(robot)
    c = cambiar_opcion(robot, "sanidad_cultivos")
    assert c.seccion == "El campo, la caza y la pesca" and c.antes == "normal" and c.despues == "exigente" and "abono" in c.ayuda
    for clave in ("agronomia", "huerto", "frutales", "agroindustria", "ayuda_cultivos"):
        c = cambiar_opcion(robot, clave)
        assert c.seccion == "El campo, la caza y la pesca" and c.antes is True and c.despues is False and c.ayuda
    assert "excelente" in cambiar_opcion(robot, "agronomia").ayuda and "labrada" in cambiar_opcion(robot, "agronomia").ayuda


def test_lo_que_se_guarda_vuelve_al_cargar():
    j = Jugador()
    j.agronomia.silo = {"trigo": {"buena": 40}}
    j.sanidad_cultivos.fertilidad = 72.0
    j.huerto.frutales = {"olivo": {"n": 10, "plantado": 3, "cosechado": -1, "podado": -1}}
    j.agroindustria.producto = {"aceite": 5}
    k = Jugador()
    k.de_dict(j.a_dict())
    assert (k.agronomia.silo, k.sanidad_cultivos.fertilidad, k.huerto.frutales, k.agroindustria.producto) == (
        j.agronomia.silo, 72.0, j.huerto.frutales, {"aceite": 5})


def test_los_datos_y_el_editor_lo_tienen_todo():
    from editor import esquema
    d = M.cargar_datos(con_mods=False, traducir=False)
    secciones = {s[0]: s[2] for s in esquema.SECCIONES}
    for sec, mod in (("agronomia", agronomia), ("sanidad_cultivos", sanidad_cultivos), ("huerto", huerto), ("agroindustria", agroindustria),
                     ("registro_productos", registro_productos), ("certificacion_campo", certificacion_campo), ("agua_campo", agua_campo)):
        assert sec in M.SECCIONES_TRABAJOS_MUNDO and d[sec]
        assert set(mod.AJ._n) | set(mod.AJ._l) <= set(d[sec][0])
        campos = {c["k"] for c in esquema.ESQUEMAS[secciones[sec]]["campos"]}
        assert set(mod.AJ._n) | set(mod.AJ._l) <= campos
        assert contenido.SISTEMAS[sec] == "vida"
    for sec, tipo in (("hortalizas", "hortaliza"), ("frutales", "frutal"), ("recetas_obrador", "receta_obrador")):
        assert d[sec] and secciones[sec] == tipo
        campos = {c["k"] for c in esquema.ESQUEMAS[tipo]["campos"]}
        assert all(set(x) <= campos for x in d[sec]), sec
    assert all("suelo" in c for c in d["cultivos"]) and "suelo" in {c["k"] for c in esquema.ESQUEMAS["cultivo"]["campos"]}
    assert all("helada" in c for c in d["cultivos"]) and "helada" in {c["k"] for c in esquema.ESQUEMAS["cultivo"]["campos"]}
    crudos = {r["crudo"] for r in d["recetas_obrador"]}
    hay = {c["id"] for c in d["cultivos"]} | {f["fruto"] for f in d["frutales"]} | {h["id"] for h in d["hortalizas"]} | \
        {x.get("grupo") for x in d["frutales"] + d["hortalizas"]} | {"leche", "leche_cabra"} | {r["id"] for r in d["recetas_obrador"]}
    especies = d["especies_ganaderia"]                     # lo que sale del ganado (ganaderia.py y ganado_aprovecha.py) y de las colmenas
    hay |= {sp["producto"] for sp in especies if sp.get("producto")} | {"carne_" + sp["id"] for sp in especies} | \
        {sp[k] for sp in especies for k in ("piel", "pieza") if sp.get(k)} | {"sebo", "plumas", "miel", "cera"}
    assert crudos <= hay, crudos - hay


def test_las_cuentas_son_verosimiles():
    """Un vistazo a lo de serie: lo que se tarda, lo que da y lo que cuesta, con un año de 28 días (una estación, 7)."""
    d = M.cargar_datos(con_mods=False, traducir=False)
    for h in d["hortalizas"]:
        assert 2 <= h["dias"] <= 9, h                               # ciclo corto: de uno a cuatro meses
    for f in d["frutales"]:
        assert f["dias"] >= 21 and len(f["cosecha"]) <= 2, f      # tardan en dar y dan una vez al año
    aceite = next(r for r in d["recetas_obrador"] if r["id"] == "aceite")
    assert 0.15 <= aceite["sale"] / aceite["kg"] <= 0.25            # de cuatro a seis kilos de aceituna por litro
    queso = next(r for r in d["recetas_obrador"] if r["id"] == "queso")
    assert 8 <= queso["kg"] / queso["sale"] <= 12                   # unos diez litros de leche por kilo de queso
    ayuda = d["sanidad_cultivos"][0]["ayuda_euros"]
    assert ayuda < d["campos"][0]["parcela_precio"]

def test_el_pan_y_la_cerveza_encadenan_lo_elaborado_en_el_obrador(robot):
    """Harina -> pan: lo que ya salió del obrador vuelve a entrar como crudo; la cebada nueva hace cerveza fermentada."""
    p = _partida(robot)
    _granja(p)
    ai = p.sis.agroindustria
    ai.montar()
    p.sis.agronomia.silo()["trigo"] = {"normal": 40}
    ai.elaborar(agroindustria.receta("harina"))
    antes = p.j.agroindustria.producto["harina"]
    assert antes >= 2
    pan = agroindustria.receta("pan")
    ai.elaborar(pan)
    assert p.j.agroindustria.producto["pan"] == pan["sale"]
    assert p.j.agroindustria.producto["harina"] == antes - pan["kg"]
    p.sis.agronomia.silo()["cebada"] = {"normal": 20}
    ai.montar()                                                       # nivel 2: la cerveza fermenta
    cerveza = agroindustria.receta("cerveza")
    ai.elaborar(cerveza)
    assert p.j.agroindustria.proceso and "cerveza" not in p.j.agroindustria.producto
    for _ in range(cerveza["dias"]):
        p.dia += 1
        ai._al_dia(p.dia)
    assert p.j.agroindustria.producto["cerveza"] == ai.salen(cerveza)


def test_cada_cultivo_en_su_estacion_y_con_cuentas_de_un_oficio():
    """Lo que se siembra en otoño (el trigo, la cebada, la avena, el centeno, la colza) se siega al empezar el verano; lo de
    primavera (el maíz, el arroz, la sandía) crece con el calor. Y ningún cultivo da mucho más al día que los de siempre."""
    d = M.cargar_datos(con_mods=False, traducir=False)
    cultivos = {c["id"]: c for c in d["cultivos"]}
    for c in d["cultivos"]:
        assert set(c["siembra"]) <= set(c["crece"]), c["id"]            # no se siembra donde luego sufre
        neto_dia = (c["kg"] * c["precio_kg"] - c["semilla"]) / c["dias"]
        assert 5 <= neto_dia <= 25, (c["id"], neto_dia)                 # el trigo da unos 13 euros al día; los tomates, unos 19
    for ident in ("trigo", "cebada", "avena", "centeno", "colza"):
        c = cultivos[ident]
        assert c["siembra"] == ["otoño"] and "verano" in c["crece"] and c["dias"] >= 13, ident
    for ident in ("maiz", "arroz", "sandia", "patata"):
        assert cultivos[ident]["siembra"] == ["primavera"] and "verano" in cultivos[ident]["crece"], ident
    assert cultivos["remolacha_azucarera"]["kg"] > 4 * cultivos["trigo"]["kg"]                 # muchos kilos...
    assert cultivos["remolacha_azucarera"]["precio_kg"] < cultivos["trigo"]["precio_kg"] / 4     # ...y muy baratos
    assert cultivos["azafran"]["kg"] <= 3 and cultivos["azafran"]["precio_kg"] >= 100   # poco y muy caro
    for h in d["hortalizas"]:
        assert set(h["siembra"]) <= set(h["crece"]), h["id"]
        assert (h["kg"] * h["precio_kg"] - h["semilla"]) / h["dias"] <= 12, h["id"]     # un bancal es poca cosa
    recetas = {r["id"]: r for r in d["recetas_obrador"]}
    assert 6 <= recetas["queso_cabra"]["kg"] / recetas["queso_cabra"]["sale"] <= 8      # unos siete litros de leche de cabra por kilo
    assert 0.1 <= recetas["azucar_remolacha"]["sale"] / recetas["azucar_remolacha"]["kg"] <= 0.2   # de cada cien kilos de remolacha, unos quince de azúcar
    assert not {"mermelada_ciruela", "mermelada_albaricoque", "pimientos_asados", "biogas"} & set(recetas)   # la mermelada ya vale para toda la fruta
    for f in d["frutales"]:
        assert f["fruto"] and f["arboles"] and 0 <= f["helada"] <= 100
    assert huerto.producto("ciruelas")["grupo"] == "fruta"               # las ciruelas hacen la mermelada de siempre


def test_el_pan_y_la_cerveza_encadenan_lo_elaborado_en_el_obrador_y_la_mermelada_usa_la_fruta_nueva(robot):
    """Centeno -> harina de centeno -> pan de centeno: lo que ya salió del obrador vuelve a entrar; y la mermelada de siempre
    se hace con las ciruelas, que son fruta."""
    p = _partida(robot)
    _granja(p)
    ai = p.sis.agroindustria
    ai.montar()
    p.sis.agronomia.silo()["centeno"] = {"normal": 20}
    ai.elaborar(agroindustria.receta("harina_centeno"))
    harina = p.j.agroindustria.producto["harina_centeno"]
    assert harina == ai.salen(agroindustria.receta("harina_centeno")) and "kilos de centeno" in robot.dicho()
    pan = agroindustria.receta("pan_centeno")
    ai.elaborar(pan)
    assert "Hace falta un obrador de nivel 2" in robot.dicho() and "pan_centeno" not in p.j.agroindustria.producto
    ai.montar()
    ai.elaborar(pan)
    assert p.j.agroindustria.producto["pan_centeno"] == ai.salen(pan) and p.j.agroindustria.producto["harina_centeno"] == harina - pan["kg"]
    p.j.huerto.cosecha = {"ciruelas": 4}
    ai.elaborar(agroindustria.receta("mermelada"))
    assert "ciruelas" not in p.j.huerto.cosecha and p.j.agroindustria.producto["mermelada"] > 0
    cerveza = agroindustria.receta("cerveza")
    p.sis.agronomia.silo()["cebada"] = {"normal": 20}
    ai.elaborar(cerveza)
    assert p.j.agroindustria.proceso and "cerveza" not in p.j.agroindustria.producto
    for _ in range(cerveza["dias"]):
        p.dia += 1
        ai._al_dia(p.dia)
    assert p.j.agroindustria.producto["cerveza"] == ai.salen(cerveza)
