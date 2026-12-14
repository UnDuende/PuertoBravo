"""1.8.4, issue 90: en los golpes la policía intenta detenerte antes que matarte. El cerco y el negociador, los medios para
cogerte con vida, caer sin morir, el castigo duro (botín, armas, vehículo, multa y el juicio por robo a mano armada), los
de la banda que van presos y los que te delatan, cuándo pasan a disparar a matar, la opción «como antes», la muerte
permanente y rendirse con Mayúsculas H en un servidor con policía común, que lo decide el servidor."""
import json
import math
import time

import pygame
import pytest

from juego import config, gente as G, golpes as GO, mundo as M, opciones_dep as dep, policia_golpes as PG
from juego.entidades import Persona
from juego.menus import Menu, Opcion
from test_171_mando import _empezar
from test_171_golpes import _banda


@pytest.fixture
def datos_de_serie():
    yield
    M.cargar_datos()


def _local_sin_guardia(p):
    return next(l for l in p.mundo.lugares.values() if p.local_atracable(l) and not (G.caja_local(l.tipo) or {}).get("guardias"))


def _armado(p):
    p.dar_arma("pistola", 200)
    p.dar_arma("granada", 3)
    p.j.arma = "pistola"


def _agente(p, dx=6.0, dy=0.0):
    x, y = p.pos()
    a = Persona("policia", x + dx, y + dy, "Agente de policía")
    a.hostil, a.estado, a.activo, a.arma, a.salud = True, "ataca", True, "pistola", 80
    p.personas.append(a)
    return a


def _lejos(p, l, minimo=120):
    """Un sitio de calle despejado lejos del local, con sitio para que un agente llegue andando."""
    for r in range(int(minimo), int(minimo) + 400, 7):
        for ang in range(0, 360, 15):
            x = l.x + r * math.cos(math.radians(ang))
            y = l.y + r * math.sin(math.radians(ang))
            if all(p.mundo.transitable(x + k * 0.5, y) for k in range(0, 14)):
                return x, y
    raise AssertionError("no hay calle despejada")


def _golpe(robot, **opciones):
    """Atraca un local sin guardia, con la policía ya buscándote y un agente al lado."""
    p = _empezar(robot, **opciones)
    p.cfg["sin_policia"] = False
    p.j.dinero = 500
    _armado(p)
    l = _local_sin_guardia(p)
    p.j.x, p.j.y = l.x, l.y
    assert p.atracar_local(l)
    robot.saltar_dialogos()
    p.j.estrellas = max(1, p.j.estrellas)
    return p, l


def test_opciones_y_datos():
    assert config.POR_DEFECTO["policia_golpes"] == "detener" and config.OPCIONES["policia_golpes"] == ["detener", "como_antes"]
    assert config.POR_DEFECTO["golpes_condenas"] == "normales" and config.OPCIONES["golpes_condenas"] == ["normales", "blandas", "duras"]
    assert config.POR_DEFECTO["golpes_negociador"] == "a_veces" and config.OPCIONES["golpes_negociador"] == ["a_veces", "siempre", "pocas", "nunca"]
    for k in ("policia_golpes", "golpes_condenas", "golpes_negociador"):
        assert k in dep.FOTO
    d = json.load(open(M.os.path.join(M.rutas.DATOS, "policia_golpes.json"), encoding="utf-8"))["policia_golpes"][0]
    assert set(PG.AJ._n) <= set(d) and set(PG.AJ._l) <= set(d)     # todo lo de serie está en los datos
    from editor import esquema
    assert "ajuste_policia_golpes" in esquema.ESQUEMAS and any(s[0] == "policia_golpes" for s in esquema.SECCIONES)
    campos = {c["k"] for c in esquema.ESQUEMAS["ajuste_policia_golpes"]["campos"]}
    assert set(PG.AJ._n) <= campos and set(PG.AJ._l) <= campos


def test_la_huella_del_mundo_no_cambia():
    from juego.enlinea import huella_datos
    assert huella_datos(M.cargar_datos(traducir=False)) == "1d0b33876ae40ff3"
    M.cargar_datos()


def test_el_cerco_no_dispara_y_el_megafono_pide_que_salgas(robot, datos_de_serie):
    p, l = _golpe(robot, golpes_negociador="nunca")
    assert p.pd_en_golpe() and p.pd_activo()
    _agente(p, dx=10)
    salud = p.j.salud
    robot.frames(30)
    pd = p.pd_estado()
    assert pd["asedio"] and not pd["asedio"]["asalto"]
    assert "rodea" in robot.dicho() or "rodead" in robot.dicho()
    robot.frames(int(30 * PG.AJ("megafono_cada")) + 60)
    assert p.j.salud == salud                                  # en el cerco nadie dispara
    assert "Por el megáfono" in robot.dicho()
    assert all(q.dist(*p.pos()) >= PG.AJ("perimetro_m") - 2 for q in p.personas if q.tipo == "policia")
    # alejarse rompe el cerco: entonces van a por ti, sin fuego real
    p.j.x, p.j.y = _lejos(p, l, PG.AJ("asedio_salir") + 5)
    robot.frames(3)
    assert pd["asedio"]["asalto"] and not pd["letal"]


def test_cogerte_con_vida_taser_espray_y_pelotas(robot, datos_de_serie, monkeypatch):
    p, l = _golpe(robot, golpes_negociador="nunca")
    p.j.x, p.j.y = _lejos(p, l)                                # lejos del sitio: no hay cerco
    monkeypatch.setattr(PG.random, "random", lambda: 0.0)       # todo acierta
    a = _agente(p, dx=5)
    a.t_disparo = 0
    robot.frames(2)
    assert p.t < p.pd_t_aturdido and "táser" in robot.dicho().lower()
    assert p.pol_factor_pie() == 0.0                           # en el suelo no te mueves
    muertes = p.j.stats["muertes"]
    assert robot.app.pila[-1] is p
    for _ in range(200):                                        # el agente llega y te esposa
        robot.frames(1)
        if p.transicion or robot.app.pila[-1] is not p:
            break
    robot.saltar_dialogos()
    assert p.j.stats["golpes_detenido"] == 1 and p.j.stats["muertes"] == muertes
    assert "pistola" not in p.j.armas and "granada" not in p.j.armas and p.pd_estado() is None


def test_caido_no_muerto_y_el_castigo_duro(robot, datos_de_serie):
    p, l = _golpe(robot)
    j = j0 = p.j
    botin = p._pd["botin_mano"]
    assert botin > 0
    v = p.ultimo_veh = None
    from juego.entidades import Vehiculo
    v = Vehiculo(p.modelos["sedan"], j.x + 3, j.y, 0)
    p.vehiculos.append(v)
    p.hacer_mio(v, callar=True)
    p._subir(v, False, callar=True)
    v.vel = 0
    muertes, dinero = j.stats["muertes"], j.dinero
    p.danar_jugador(99999, (j.x + 5, j.y))
    assert p.transicion and j.stats["muertes"] == muertes and j.stats["golpes_caido"] == 1
    robot.saltar_dialogos()
    assert j0.salud > 0 and "pistola" not in j.armas and j.blindaje == 0
    assert j.dinero <= dinero - botin                          # el botín y la multa
    texto = robot.dicho()
    assert "hospital" in texto.lower() and "depósito" in texto
    assert v not in p.vehiculos and len(p.pd_deposito()) == 1
    # el depósito: en una comisaría, desde el día que toca, pagando
    c = next(x for x in p.mundo.lugares.values() if x.tipo == "comisaria")
    ops = PG.opciones_comisaria(p, c, Opcion)
    assert len(ops) == 1 and "depósito" in ops[0].texto
    x = p.pd_deposito()[0]
    assert not p.pd_recoger(x, c)                              # todavía no
    p.dia = x["dia"]
    j.dinero = 10000
    assert p.pd_recoger(x, c) and not p.pd_deposito() and j.dinero == 10000 - x["precio"]
    assert any(p.es_mio(w) and w.modelo["id"] == "sedan" for w in p.vehiculos)


def test_banda_presa_y_delacion_y_el_juicio(robot, datos_de_serie):
    p = _empezar(robot, justicia_carcel=True, detenidos_banda=True)
    p.cfg["sin_policia"] = False
    fichas = _banda(p, n=2)
    fichas[0]["lealtad"], fichas[1]["lealtad"] = 95, 5
    _armado(p)
    l = _local_sin_guardia(p)
    p.j.x, p.j.y = l.x, l.y
    for e, f in p.banda_ligar():
        e.x, e.y = l.x + 2, l.y
    assert p.atracar_local(l)
    robot.saltar_dialogos()
    p.j.estrellas = 3
    p.pd_estado()["atenuantes"].append("entrega")
    p.detener(rendicion=True)
    robot.saltar_dialogos()
    assert p.j.stats["banda_detenidos"] >= 2 and p.j.stats["banda_delaciones"] == 1
    assert p.banda_ficha(fichas[1]["id"]) is None              # quien te delata se va
    f0 = p.banda_ficha(fichas[0]["id"])
    assert f0 is None or f0.get("detenido")                    # el leal, detenido (con la opción, se le puede sacar)
    c = p.jus().get("causa")
    assert c and c.get("golpe")
    assert c["cargos"][0]["id"] == "robo_armado" and "entregado" in c["cargos"][0]["t"]
    assert c["cargos"][0]["d"] < PG.AJ("robo_dias")             # la atenuante rebaja
    assert any(x["id"] == "banda_organizada" for x in c["cargos"])
    assert any(t["n"] == fichas[1]["n"] for t in c["testigos"])  # el que te delata declara contra ti


def test_escalada_a_disparar_a_matar(robot, datos_de_serie):
    p, l = _golpe(robot)
    a = _agente(p, dx=4)
    p.danar_persona(a, 10)                                     # herir a un agente
    assert p.pd_estado()["letal"] == "herido" and not p.pd_activo()
    assert "disparan a matar" in robot.dicho() or "fuego real" in robot.dicho()
    assert p.pd_agente(a, 4.0, 0.1) is None                    # ya disparan como siempre
    muertes = p.j.stats["muertes"]
    p.danar_jugador(99999, (a.x, a.y))
    robot.saltar_dialogos()
    assert p.j.stats["muertes"] == muertes + 1                  # caer puede ser morir


@pytest.mark.parametrize("motivo", ["explosivos", "rendicion", "especial", "rehenes"])
def test_otras_escaladas(robot, datos_de_serie, motivo):
    p, l = _golpe(robot, golpes_negociador="siempre")
    _agente(p, dx=10)
    if motivo == "explosivos":
        p.j.arma = "granada"
        p.atacar()
        robot.frames(40)
    elif motivo == "rendicion":
        assert p.rendirse()
        p.j.arma = "pistola"
        p.j.t_ataque = 0
        p.atacar()
    elif motivo == "especial":
        p.j.puntos_busqueda = 99
        robot.frames(3)
    else:
        robot.frames(10)
        assert p.pd_estado()["asedio"]
        m = p.pd_negociador()
        i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith("Amenazar"))
        m.i = i
        robot.tecla(pygame.K_RETURN)
    assert p.pd_estado() is not None and p.pd_estado()["letal"] == motivo, robot.dicho()


def test_el_negociador_soltar_rehenes_y_salir(robot, datos_de_serie):
    p, l = _golpe(robot, golpes_negociador="siempre", justicia_carcel=True)
    _agente(p, dx=10)
    pd = p.pd_estado()
    pd["rehenes"] = 2
    robot.frames(10)
    a = pd["asedio"]
    assert a and a["neg"] is not None
    # desde el móvil también se le llama
    assert [o.texto for o in PG.opciones_movil(p, Opcion)] == ["Llamar al negociador de la policía"]
    m = p.pd_negociador(tuya=True)
    assert isinstance(m, Menu) and robot.app.pila[-1] is m and pd["negociador"] in m.titulo
    textos = [o.texto for o in m.opciones]
    assert textos[0] == "Salir con las manos en alto" and any(t.startswith("Negociar") for t in textos) and "Negarte y colgar" in textos
    m.i = next(k for k, t in enumerate(textos) if t.startswith("Negociar"))
    robot.tecla(pygame.K_RETURN)
    assert pd["rehenes_libres"] and "rehenes" in pd["atenuantes"]
    m = p.pd_negociador()
    assert not any(o.texto.startswith("Negociar") for o in m.opciones)
    m.i = 0
    robot.tecla(pygame.K_RETURN)
    robot.saltar_dialogos()
    c = p.jus().get("causa")
    assert p.j.stats["rendiciones_golpe"] == 1 and c and c.get("golpe")
    t = c["cargos"][0]["t"]
    assert "entregado" in t and "rehenes" in t
    assert c["cargos"][0]["d"] == pytest.approx(PG.AJ("robo_dias") * (1 - (PG.AJ("atenuante_entrega") + PG.AJ("atenuante_rehenes")) / 100.0), abs=0.01)


def test_negarse_hasta_el_final_trae_el_asalto(robot, datos_de_serie):
    p, l = _golpe(robot, golpes_negociador="siempre")
    _agente(p, dx=10)
    robot.frames(10)
    pd = p.pd_estado()
    for _ in range(PG.AJ.entero("negociador_veces")):
        m = p.pd_negociador()
        m.i = next(k for k, o in enumerate(m.opciones) if o.texto == "Negarte y colgar")
        robot.tecla(pygame.K_RETURN)
    assert pd["asedio"]["asalto"] and not pd["letal"]


def test_como_antes_disparan_hasta_que_caes(robot, datos_de_serie):
    p, l = _golpe(robot, policia_golpes="como_antes")
    assert p.pd_en_golpe() and not p.pd_activo()
    a = _agente(p, dx=4)
    assert p.pd_agente(a, 4.0, 0.1) is None
    muertes = p.j.stats["muertes"]
    p.danar_jugador(99999, (a.x, a.y))
    robot.saltar_dialogos()
    assert p.j.stats["muertes"] == muertes + 1 and not p.j.stats.get("golpes_caido")


def test_con_la_muerte_permanente_un_golpe_mata_menos(robot, datos_de_serie, monkeypatch):
    p, l = _golpe(robot, muerte_permanente=True)
    p.pd_escalar("muerto")
    monkeypatch.setitem(PG.AJ.n, "permanente_salvar", 100)
    muertes = p.j.stats["muertes"]
    p.danar_jugador(99999, (p.j.x + 3, p.j.y))
    robot.saltar_dialogos()
    assert p.j.stats["muertes"] == muertes and p.j.stats["golpes_caido"] == 1 and robot.app.partida is p


def test_fuera_de_un_golpe_nada_cambia(robot, datos_de_serie):
    p = _empezar(robot)
    p.cfg["sin_policia"] = False
    assert not p.pd_en_golpe()
    p.j.puntos_busqueda, p.j.estrellas = 20, 3
    a = _agente(p, dx=4)
    assert p.pd_agente(a, 4.0, 0.1) is None
    muertes = p.j.stats["muertes"]
    p.danar_jugador(99999, (a.x, a.y))
    robot.saltar_dialogos()
    assert p.j.stats["muertes"] == muertes + 1


def test_una_partida_vieja_carga(robot, datos_de_serie):
    p = _empezar(robot)
    d = json.loads(json.dumps(p.a_dict()))
    d["jugador"].get("golpes_oficios", {}).pop("policia_golpes", None)
    from juego.partida import Partida
    q = Partida(robot.app, d)
    assert q.pd_deposito() == [] and q.pd_estado() is None


# ====================================================================== rendirse en un servidor
def test_rendirse_en_un_servidor_lo_decide_el_servidor(tmp_path):
    from servidor import nucleo
    from test_servidor import Banco, Cli
    from test_servidor_policia import acercar_patrulla, en_calle
    assert "rendicion" in nucleo.FUNCIONES
    b = Banco(tmp_path, policia="si")
    try:
        b.hacer(lambda: setattr(b.srv, "rng", __import__("random").Random(11)))
        a = Cli(b, "Ana")
        x, y = en_calle()
        a.estado(x=x, y=y)
        time.sleep(0.2)
        ja = b.srv.jugadores[a.id]
        # sin nadie que te busque, no hay rendición
        a.enviar({"t": "po_rendirse"})
        assert a.leer("po_rendicion")["motivo"] == "busqueda"
        a.enviar({"t": "delito", "n": 10})
        assert a.leer("nivel_busqueda")["es"] >= 3
        a.enviar({"t": "po_rendirse"})
        assert a.leer("po_rendicion")["motivo"] == "nadie"           # aún no ha llegado ningún agente
        b.hacer(lambda: [b.srv.policia_pensar() for _ in range(6)])
        assert acercar_patrulla(b, a.id)
        ag = next(q for q in b.srv.agentes.values() if q["obj"] == a.id)
        b.hacer(lambda: ag.update(x=x + 12, y=y))
        a.enviar({"t": "po_rendirse"})
        assert a.leer("po_rendicion")["ok"] and ja.rendido is not None
        # moverse la rompe, y durante un rato no se fían
        a.estado(x=x + 6, y=y)
        time.sleep(0.2)
        b.hacer(b.srv.policia_pensar)
        assert a.leer("po_rendicion_rota")["motivo"] == "movido" and ja.rendido is None
        a.enviar({"t": "po_rendirse"})
        assert a.leer("po_rendicion")["motivo"] == "rota"
        b.hacer(lambda: setattr(ja, "t_rendicion_rota", 0.0))
        a.enviar({"t": "po_rendirse"})
        assert a.leer("po_rendicion")["ok"]
        # nadie le dispara: los agentes van a esposarle
        a.cola.clear()

        def pasos():
            for _ in range(40):
                b.srv.policia_mover(0.1)
        for _ in range(30):
            b.hacer(pasos)
            if ja.detenido:
                break
        assert ja.detenido and ja.rendido is None
        assert a.leer("detenido").get("rendido") is True
        assert a.nada("po_disparo", 0.2)
    finally:
        b.parar()
