"""Tratos sucios (tratos_hampa.py, propuesta del foro): tu infiltrado en la comisaría, que avisa de las persecuciones y las
redadas y se quema si lo usas demasiado; el abogado de la banda, que te saca antes y cobra cada vez más; el dueño del
casino, que lava y presta y luego cobra el favor y puede venderte; y los golpes contra el almacén de pruebas y el furgón.
Jugado como una persona, por el móvil, el casino, la comisaría y el juez de guardia; con sus opciones apagadas, nada de
eso. Solo sin conexión (contenido_en_linea.json, nunca_en_linea: tratos_hampa)."""
import random

import pygame

from juego import config, contenido, imperio, menus_juego, menus_movil, opciones_dep, tratos_hampa as T
from juego.combate import UMBRAL
from juego.entidades import Jugador
from juego.menus import Dialogo, Menu
from ayudas import partida, elegir, texto, al_juego
from ayudas.menus import cambiar_opcion
from pruebas.test_181_justicia_carcel import _hasta_elegir

OPCIONES = ("infiltrado_comisaria", "abogado_banda", "tratos_casino", "golpes_policia")


def _p(robot, dinero=20000, banda=0, **opciones):
    p = partida(robot, dinero=dinero, **opciones)
    p.j.banco = 0
    p.j.banda = banda
    p.banda_fichas()
    return p


def _tratos(robot):
    """Abre el móvil y entra en Tratos sucios, como quien juega. Devuelve ese menú."""
    al_juego(robot)
    menus_movil.movil(robot.p)
    elegir(robot, "Tratos sucios")
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "Tratos sucios", robot.dicho()[-300:]
    return m


def _desde(robot, n):
    """Lo que ha dicho la voz desde la frase n: lo que pasa al pasar las horas de un golpe no tapa lo que se dijo."""
    return " | ".join(robot.app.voz.registro[n:])


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def _abogado(robot, p):
    """El abogado de la banda, contratado desde el móvil."""
    _tratos(robot)
    elegir(robot, "Contratar a un abogado para la banda")
    assert p.j.tratos_hampa.abogado.get("contratado"), robot.dicho()[-300:]
    al_juego(robot)
    return p.j.tratos_hampa.abogado


# ====================================================================== las opciones y lo que se guarda
def test_las_opciones_con_sus_grados_su_ayuda_y_en_la_partida_guardada(robot):
    assert config.POR_DEFECTO["infiltrado_comisaria"] == "normal" and config.OPCIONES["infiltrado_comisaria"] == ["normal", "desconfiada", "confiada", "no"]
    assert config.OPCIONES["abogado_banda"] == ["normal", "exigente", "no"] and config.OPCIONES["tratos_casino"] == ["normal", "traicionero", "no"]
    assert config.POR_DEFECTO["golpes_policia"] is True
    assert all(k in opciones_dep.FOTO for k in OPCIONES)
    _p(robot)
    for k in OPCIONES:
        c = cambiar_opcion(robot, k)
        assert "calle" in c.seccion and len(c.ayuda) > 150 and "Con no" in c.ayuda, (k, c.seccion, c.ayuda)


def test_lo_que_guarda_y_una_partida_antigua_sin_ello():
    j = Jugador()
    j.tratos_hampa.topo = {"n": "Inés Robles", "g": "m", "sospecha": 30.0}
    j.tratos_hampa.casino = {"n": "Octavio Belmonte", "deuda": 6500}
    j.tratos_hampa.golpe = 4
    d = j.a_dict()
    assert d["th_topo"]["n"] == "Inés Robles" and d["th_casino"]["deuda"] == 6500 and d["th_golpe"] == 4
    otro = Jugador()
    otro.de_dict(d)
    assert otro.tratos_hampa.topo["sospecha"] == 30.0 and otro.tratos_hampa.casino["n"] == "Octavio Belmonte"
    antiguo = Jugador()
    antiguo.de_dict({k: v for k, v in d.items() if not k.startswith("th_")})
    st = antiguo.tratos_hampa
    assert st.topo == {} and st.abogado == {} and st.casino == {} and st.golpe == -999 and st.topo_fin == -999


# ====================================================================== el infiltrado en la comisaría
def test_el_infiltrado_avisa_de_la_persecucion_y_de_la_redada_y_dice_quien_es_el_chivato(robot):
    p = _p(robot, dinero=10000, banda=3)
    _tratos(robot)
    elegir(robot, "Comprar a alguien de la comisaría")
    t = p.j.tratos_hampa.topo
    assert t.get("n") and p.j.dinero == 10000 - T.AJ.entero("topo_precio")
    assert t["n"] in robot.dicho()[-500:]
    assert any(x.startswith("Tu infiltrado en la comisaría: " + t["n"]) for x in _textos(robot)), _textos(robot)
    # empieza una persecución: avisa y la primera patrulla sale tarde
    al_juego(robot)
    p.poner_busqueda(1)
    robot.frames(30)
    assert p.j.estrellas >= 1 and t["sospecha"] == T.AJ("sospecha_persecucion")
    assert t["n"] in robot.dicho()[-400:] and p.t_policia > T.AJ("topo_retraso") - 2
    p.limpiar_busqueda(hablar=False)
    robot.frames(30)
    # quién es el infiltrado de la policía en tu banda
    f = p.banda_fichas()[1]
    p.j.bajos_fondos.infiltrado = {"id": f["id"], "desde": p.dia - 30}
    _tratos(robot)
    elegir(robot, "Tu infiltrado en la comisaría")
    elegir(robot, "Preguntarle si hay un infiltrado en tu banda")
    assert f["n"] in robot.dicho()[-300:]
    # la redada que traía el infiltrado de la banda: tu contacto avisa a tiempo y no hay búsqueda
    al_juego(robot)
    T.AJ.n["topo_aviso_pct"] = 100
    antes = t["sospecha"]
    p.sis.bajos_fondos._infiltrado_dia(random.Random(1))
    assert p.j.estrellas == 0 and p.j.puntos_busqueda == 0 and p.j.banda == 2
    assert t["sospecha"] > antes and "redada" in robot.dicho()[-400:]


def test_las_redadas_de_tus_negocios_se_quedan_en_nada(robot, monkeypatch):
    p = _p(robot, dinero=300000)
    l = p.lugares["almacen_contrabando"]
    p.imp_comprar(l)
    p.con()["cajas"], p.con()["valor"] = 5, 300.0
    monkeypatch.setattr(imperio, "_prob", lambda pct: True)              # esta noche toca redada
    T.AJ.n["topo_aviso_pct"] = 100
    p.j.tratos_hampa.topo = {"n": "Inés Robles", "g": "m", "sospecha": 0.0, "usos": 0, "turno": -1, "investiga": -1}
    n = len(robot.app.voz.registro)
    p.dia_imperio()
    dicho = " | ".join(robot.app.voz.registro[n:])
    assert p.con()["cajas"] == 5 and "Inés Robles" in dicho and l.nombre in dicho
    assert p.j.tratos_hampa.topo["usos"] == 1 and p.j.tratos_hampa.topo["sospecha"] == T.AJ("sospecha_redada")
    p.j.tratos_hampa.topo = {}                                          # sin nadie dentro, la redada se lo lleva todo
    p.dia_imperio()
    assert p.con()["cajas"] == 0


def test_si_se_le_nota_lo_cambian_de_turno_lo_investigan_y_hay_que_retirarlo(robot):
    p = _p(robot, dinero=10000)
    th = p.sis.tratos_hampa
    _tratos(robot)
    elegir(robot, "Comprar a alguien de la comisaría")
    t = p.j.tratos_hampa.topo
    t["sospecha"] = T.AJ("sospecha_turno") + 5
    th._topo_dia(random.Random(3))
    assert t["turno"] > p.dia and not th.topo_util()
    al_juego(robot)
    p.poner_busqueda(1)
    robot.frames(30)
    assert t["usos"] == 0, "cambiado de turno no puede avisar"
    p.limpiar_busqueda(hablar=False)
    robot.frames(30)
    t["turno"], t["sospecha"] = -1, T.AJ("sospecha_investiga") + 5
    T.AJ.n["descubierto_pct"] = 0
    th._topo_dia(random.Random(3))
    assert t["investiga"] == p.dia and "Asuntos internos" in robot.dicho()[-500:]
    assert any(n["accion"]["sis"] == "tratos_hampa" for n in p.sis.movil.pendientes())
    _tratos(robot)
    elegir(robot, "Tu infiltrado en la comisaría")
    assert any(x.startswith("Retirarlo a tiempo") for x in _textos(robot))
    dinero = p.j.dinero
    elegir(robot, "Retirarlo a tiempo")
    assert p.j.tratos_hampa.topo == {} and p.j.dinero == dinero - T.AJ.entero("retirar_precio")
    assert p.j.tratos_hampa.topo_fin == p.dia and p.j.puntos_busqueda == 0
    al_juego(robot)
    _tratos(robot)
    elegir(robot, "Comprar a alguien de la comisaría")
    assert p.j.tratos_hampa.topo == {} and "Vuelve a intentarlo" in robot.dicho()[-300:]


def test_si_lo_descubren_te_delata_para_salvarse(robot):
    p = _p(robot)
    p.j.tratos_hampa.topo = {"n": "Inés Robles", "g": "m", "sospecha": 90.0, "usos": 9, "turno": -1, "investiga": p.dia - 1}
    T.AJ.n["descubierto_pct"] = 100
    p.sis.tratos_hampa._topo_dia(random.Random(1))
    assert p.j.tratos_hampa.topo == {} and p.j.puntos_busqueda >= UMBRAL[T.AJ.entero("delata_busqueda") - 1]
    assert "Han descubierto a Inés Robles" in robot.dicho()[-400:]


# ====================================================================== el abogado de la banda
def test_el_abogado_te_saca_antes_cobra_cada_vez_mas_y_si_no_le_pagas_no_viene(robot):
    p = _p(robot, dinero=4000)
    _tratos(robot)
    elegir(robot, "Contratar a un abogado para la banda")
    assert "primero necesitas tener gente" in robot.dicho()[-300:] and not p.j.tratos_hampa.abogado
    p.j.banda = 3
    p.banda_fichas()
    a = _abogado(robot, p)
    minuta = p.sis.tratos_hampa.abogado_minuta()
    assert minuta == T.AJ.entero("abogado_precio")
    p.j.estrellas, p.j.puntos_busqueda = 3, UMBRAL[2]
    p.detener(sin_trato=True)
    cima = robot.app.pila[-1]
    assert isinstance(cima, Dialogo) and "Al poco llega" in cima.lineas[0][1] and "Sales en 2 horas" in cima.lineas[0][1], cima.lineas
    assert a["debe"] == minuta and a["usos"] == 1 and p.sis.tratos_hampa.abogado_minuta() == minuta + T.AJ.entero("abogado_subida")
    robot.saltar_dialogos()
    al_juego(robot)
    # no le pagas a tiempo: no viene
    p.dia = int(a["hasta"]) + 1
    assert p.sis.tratos_hampa.abogado_moroso() and not p.sis.tratos_hampa.abogado_puede()
    p.j.estrellas, p.j.puntos_busqueda = 3, UMBRAL[2]
    p.detener(sin_trato=True)
    cima = robot.app.pila[-1]
    assert isinstance(cima, Dialogo) and "Al poco llega" not in cima.lineas[0][1] and a["usos"] == 1
    robot.saltar_dialogos()
    p.j.dinero = 5000
    _tratos(robot)
    elegir(robot, "Pagar la minuta del abogado de la banda")
    assert a["debe"] == 0 and p.j.dinero == 5000 - minuta and p.sis.tratos_hampa.abogado_puede()


def test_ante_el_juez_de_guardia_te_saca_sin_fianza_y_te_defiende(robot):
    p = _p(robot, banda=3, justicia_carcel=True)
    _abogado(robot, p)
    T.AJ.n["abogado_libre_pct"] = 100
    p.jus_apuntar("atropellar a un peatón", 3.0)
    p.j.estrellas, p.j.puntos_busqueda = 3, 20.0
    p.detener(sin_trato=True)
    cima = _hasta_elegir(robot)
    assert cima.titulo.startswith("¿Quién te va a defender")
    assert any(x.startswith("Llamar al abogado de la banda, a pagar después") for x in _textos(robot)), _textos(robot)
    elegir(robot, "Llamar al abogado de la banda")
    _hasta_elegir(robot)
    c = p.jus_causa()
    assert c["abogado"] == "banda" and c["situacion"] == "libertad" and c["fianza"] == 0
    assert "sin fianza" in robot.dicho()[-500:] and p.j.tratos_hampa.abogado["debe"] > 0
    assert p.jus_defensa(c) == (T.AJ("abogado_rebaja"), T.AJ("abogado_absolucion"))
    assert p.jus_abogado_nombre(c).endswith("de la banda, " + p.j.tratos_hampa.abogado["n"])


# ====================================================================== el dueño del casino
def _al_casino(robot, p):
    al_juego(robot)
    l = p.lugares["casino"]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj = 22 * 60.0
    robot.frames(1)
    menus_juego.lugar(p, l)
    elegir(robot, "Pedir una cita con quien manda en el casino")
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo.startswith("El despacho de"), robot.dicho()[-300:]
    return m


def test_el_casino_presta_cobra_el_favor_y_entregas_a_uno_de_los_tuyos(robot):
    p = _p(robot, dinero=1000, banda=3)
    m = _al_casino(robot, p)
    assert "Octavio Belmonte" in m.titulo and "Octavio Belmonte" in robot.dicho()[-500:]
    elegir(robot, "Pedirle prestados 15000 euros")
    c = p.j.tratos_hampa.casino
    assert p.j.dinero == 16000 and c["deuda"] == 15000 + 15000 * T.AJ.entero("prestamo_interes") // 100 and c["favores"] == 1
    assert not any(x.startswith("Pedirle prestados") for x in _textos(robot)), "hasta devolverlo no presta más"
    al_juego(robot)
    # pasan los días: te llama para cobrar el favor
    T.AJ.n["traicion_pct"] = 0
    p.dia = int(c["favor_dia"])
    p.sis.tratos_hampa._casino_dia(random.Random(2))
    assert c["favor"]["trabajo"] in robot.dicho()[-500:] and p.sis.movil.pendientes()
    nombres = [f["n"] for f in p.banda_fichas()]
    lealtad = p.banda_fichas()[1]["lealtad"]
    _tratos(robot)
    elegir(robot, "Lo que te pide")
    elegir(robot, "Entregarle a alguien de tu banda")
    elegir(robot, nombres[0])
    assert p.j.banda == 2 and nombres[0] not in [f["n"] for f in p.banda_fichas()]
    assert p.banda_fichas()[0]["lealtad"] == max(0, lealtad - T.AJ.entero("entregar_lealtad"))
    assert c["favor"] == {} and c["favores"] == 0 and nombres[0] in robot.dicho()[-400:]
    # se devuelve el préstamo desde el móvil
    p.j.dinero = 30000
    _tratos(robot)
    elegir(robot, "Devolver el préstamo del casino")
    assert c["deuda"] == 0 and p.j.dinero == 30000 - 15000 - 15000 * T.AJ.entero("prestamo_interes") // 100


def test_lava_a_lo_grande_y_aunque_cumplas_te_puede_vender(robot):
    p = _p(robot, dinero=20000)
    assert p.blanqueo_activo()
    p.hon_negro(20000)
    _al_casino(robot, p)
    elegir(robot, "Lavar 15000 euros")
    assert p.negro() == 5000 and p.j.dinero == 20000 - 15000 * T.AJ.entero("lavar_comision") // 100
    c = p.j.tratos_hampa.casino
    assert c["favores"] == 1 and c["favor_dia"] > p.dia
    al_juego(robot)
    T.AJ.n["traicion_pct"] = 100
    p.dia = int(c["favor_dia"])
    p.sis.tratos_hampa._casino_dia(random.Random(2))
    _tratos(robot)
    elegir(robot, "Lo que te pide")
    n = len(robot.app.voz.registro)
    elegir(robot, "Hacerlo")
    assert c["favor"] == {} and "Te la ha jugado" in _desde(robot, n)
    assert p.j.puntos_busqueda >= UMBRAL[T.AJ.entero("traicion_busqueda") - 1]


def test_si_te_niegas_se_venga_y_no_te_recibe(robot):
    p = _p(robot, dinero=1000)
    _al_casino(robot, p)
    elegir(robot, "Pedirle prestados 5000 euros")
    c = p.j.tratos_hampa.casino
    al_juego(robot)
    p.dia = int(c["favor_dia"])
    p.sis.tratos_hampa._casino_dia(random.Random(2))
    _tratos(robot)
    elegir(robot, "Lo que te pide")
    salud, deuda = p.j.salud, c["deuda"]
    elegir(robot, "Negarte")
    assert c["favor"] == {} and c["veto"] > p.dia and "se cobra la negativa" in robot.dicho()[-500:]
    assert p.j.puntos_busqueda > 0 or p.j.salud < salud or c["deuda"] > deuda
    al_juego(robot)
    l = p.lugares["casino"]
    menus_juego.lugar(p, l)
    elegir(robot, "Pedir una cita con quien manda en el casino")
    assert "No quiere verte" in robot.dicho()[-300:] and not robot.app.pila[-1].titulo.startswith("El despacho")
    # la deuda vencida: vienen a cobrarla
    al_juego(robot)
    p.j.dinero, salud = 50000, p.j.salud
    p.dia = int(c["deuda_hasta"]) + 1
    p.sis.tratos_hampa._casino_dia(random.Random(2))
    assert c["deuda"] == 0 and p.j.salud < salud and "costillas" in robot.dicho()[-400:]


# ====================================================================== los golpes contra la policía
def test_el_asalto_al_almacen_de_pruebas_borra_lo_que_tienen_de_ti(robot):
    p = _p(robot, banda=4, justicia_carcel=True, pruebas_crimen="todo")
    _tratos(robot)
    elegir(robot, "Asaltar el almacén de pruebas")
    assert "no hay nada tuyo" in robot.dicho()[-300:]
    cm = p.cm()
    cm["pruebas"].append({"id": 1, "tipo": "huellas", "donde": "la joyería", "dia": p.dia, "hallada": True})
    p.jus_apuntar("disparos en la vía pública", 3.0)
    T.AJ.n["golpe_sigilo_pct"] = 100
    elegir(robot, "Asaltar el almacén de pruebas")
    m = robot.app.pila[-1]
    assert m.titulo.startswith("El almacén de pruebas") and texto(m.opciones[0]).startswith("De noche y sin ruido: 95 de cada 100")
    n = len(robot.app.voz.registro)
    elegir(robot, "De noche y sin ruido")
    assert cm["pruebas"][0].get("limpia") and p.jus()["sumario"] == [] and p.j.puntos_busqueda == 0
    assert p.j.tratos_hampa.golpe == p.dia and "Entráis de madrugada" in _desde(robot, n)
    al_juego(robot)
    cm["pruebas"].append({"id": 2, "tipo": "camara", "donde": "el banco", "dia": p.dia, "hallada": True})
    _tratos(robot)
    elegir(robot, "Asaltar el almacén de pruebas")
    assert "Espera al" in robot.dicho()[-300:] and not cm["pruebas"][1].get("limpia")


def test_si_sale_mal_te_buscan_y_se_suma_un_cargo_y_el_furgon_de_tu_causa(robot):
    p = _p(robot, justicia_carcel=True)
    p.cm()["pruebas"].append({"id": 1, "tipo": "huellas", "donde": "la joyería", "dia": p.dia, "hallada": True})
    T.AJ.n["golpe_sigilo_pct"], T.AJ.n["golpe_por_miembro"] = 0, 0
    _tratos(robot)
    elegir(robot, "Asaltar el almacén de pruebas")
    elegir(robot, "De noche y sin ruido")
    assert p.j.puntos_busqueda >= UMBRAL[T.AJ.entero("golpe_fallo_busqueda") - 1]
    assert any(x["t"] == "asalto a dependencias policiales" for x in p.jus()["sumario"])
    al_juego(robot)
    p.limpiar_busqueda(hablar=False)
    # una causa con pruebas, esperando juicio en libertad: el furgón
    p.jus()["causa"] = {"id": 1, "dia": p.dia, "nivel": 3, "cargos": [], "pruebas": ["Tus huellas en la joyería."], "testigos": [], "fianza": 0,
                        "situacion": "libertad", "juicio": p.dia + 3, "abogado": "oficio", "juez": "", "juzgado": "", "fiscal": "", "pagada": 0}
    T.AJ.n["furgon_pct"] = 100
    _tratos(robot)
    elegir(robot, "Emboscar el furgón que lleva tus pruebas al juzgado")
    assert p.jus_causa()["pruebas"] == [] and p.j.puntos_busqueda >= UMBRAL[T.AJ.entero("furgon_busqueda") - 1]
    assert not any(x.startswith("Emboscar el furgón") for x in _textos(robot))


# ====================================================================== apagado y en línea
def test_con_las_opciones_apagadas_nada_de_esto(robot):
    p = _p(robot, banda=3, infiltrado_comisaria="no", abogado_banda="no", tratos_casino="no", golpes_policia=False)
    menus_movil.movil(p)
    assert not any("Tratos sucios" in x for x in _textos(robot))
    al_juego(robot)
    p.j.tratos_hampa.abogado = {"n": "Rosa Prieto", "g": "m", "contratado": True, "usos": 0, "debe": 0, "hasta": 0}
    assert not p.sis.tratos_hampa.abogado_puede()
    assert p.sis.tratos_hampa.opciones_lugar(p.lugares["casino"]) == []
    p.cfg["tratos_casino"] = "normal"
    assert p.sis.tratos_hampa.opciones_lugar(p.lugares["casino"])


def test_en_un_servidor_no_se_juega_y_dice_por_que(robot):
    p = _p(robot)
    e = contenido.entrada(p, "tratos_hampa")
    assert e and e["prueba"].endswith("test_232_infiltrado_abogado_casino.py") and e.get("motivo")
    p.en_servidor = True
    try:
        assert not p.sis.tratos_hampa.activo("topo") and p.sis.tratos_hampa.opciones_lugar(p.lugares["casino"]) == []
        ops = p.sis.tratos_hampa.opciones_movil(lambda t, f, ayuda=None: (t, ayuda))
        assert ops and "no se juega en este servidor" in ops[0][0] and "sin conexión" in ops[0][1]
    finally:
        p.en_servidor = False
