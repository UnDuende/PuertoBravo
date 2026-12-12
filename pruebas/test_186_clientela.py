"""Issue 134 (1.8.6): la clientela de tus negocios, el género que se gasta, los repartidores y las llamadas de tu plantilla."""
import random

from juego import config, clientela as C, dependiente as D, locales as L
from pruebas.test_180_locales import _empezar


def _tienda(robot, **opciones):
    p = _empezar(robot)
    for k, v in opciones.items():
        p.cfg[k] = v
    l = p.lug("tienda_paco")
    L.tomar(p, l, "deuda", elegir=False)
    L.cambiar_modo(p, l, "propio")
    L.encargado(p, l)
    return p, l, L.estado(p, l)


def test_las_opciones_existen_con_sus_grados():
    for k, serie, valores in (("clientela_negocios", "viva", ["viva", "sencilla", "no"]), ("reparto_negocios", "repartidor", ["repartidor", "al_momento"]),
                              ("llamadas_plantilla", "todas", ["todas", "urgentes", "no"]), ("clientela_repone", "pregunta", ["pregunta", "solo", "nadie"])):
        assert config.POR_DEFECTO[k] == serie and config.OPCIONES[k] == valores


def test_los_clientes_gastan_genero_aunque_atienda_el_encargado(robot):
    p, l, e = _tienda(robot, llamadas_plantilla="no", clientela_escala="antes")      # una unidad por venta (con la realista, test_225)
    antes = sum(e["genero"].values())
    random.seed(1)
    for h in range(9, 21):
        p.sis.clientela._hora(h)
    d = p.j.clientela.hoy[l.id]
    assert d["c"] > 0 and d["v"] > 0 and sum(e["genero"].values()) == antes - d["v"]
    assert p.sis.clientela.factor(l) == 1.0                  # con género para todos, da lo de siempre


def test_lo_que_no_hay_no_se_vende_y_ese_dia_da_menos(robot):
    p, l, e = _tienda(robot, llamadas_plantilla="no", clientela_escala="antes")      # justo el suelo (con la realista, test_225)
    for k in e["genero"]:
        e["genero"][k] = 0
    random.seed(2)
    for h in range(9, 21):
        p.sis.clientela._hora(h)
    d = p.j.clientela.hoy[l.id]
    assert d["v"] == 0 and d["p"] > 0 and d["agot"]
    assert abs(p.sis.clientela.factor(l) - C.AJ("suelo_pct") / 100.0) < 1e-6
    base = L.ingreso(p, l, e)
    dinero = p.j.dinero + p.j.banco
    L.dia(p, rng=random.Random(9))
    assert p.j.dinero + p.j.banco - dinero <= int(base * C.AJ("suelo_pct") / 100.0) + 1


def test_con_la_opcion_en_no_es_como_antes(robot):
    p, l, e = _tienda(robot, clientela_negocios="no")
    antes = dict(e["genero"])
    p.sis.clientela._al_tiempo(600)
    assert e["genero"] == antes and p.sis.clientela.factor(l) == 1.0


def test_el_repartidor_trae_el_genero_horas_despues(robot):
    p, l, e = _tienda(robot)
    for k in e["genero"]:
        e["genero"][k] = 1
    L.encargar_genero(p, l)
    m = robot.app.pila[-1]
    assert "Encargar género" in m.titulo
    dinero = p.j.dinero
    m.opciones[0].accion()                                   # pedido normal
    assert p.j.dinero < dinero and p.sis.clientela.en_camino(l)
    assert all(v == 1 for v in e["genero"].values())         # aún no ha llegado
    p.j.clientela.ultima = C._minuto(p)
    p.reloj += C.AJ("reparto_max") + 1
    p.sis.clientela._repartos(C._minuto(p))
    assert all(v == D.AJ.entero("genero_tope") for v in e["genero"].values()) and not p.sis.clientela.en_camino(l)


def test_cuando_se_acaba_te_llaman_y_decides_en_el_movil(robot):
    p, l, e = _tienda(robot)
    st = p.j.clientela
    s = {"id": next(iter(e["genero"])), "nombre": "Fruta"}
    e["genero"][s["id"]] = 0                                     # se llama cuando la sección se queda a cero
    p.sis.clientela._agotado(l, e, s)
    assert st.avisos and st.avisos[0]["tipo"] == "genero"
    assert "Avisos de tus negocios" in robot.dicho() or "Avisos de tus negocios" in str(robot.app.voz.historial)
    textos = [t for t, _, _ in p.sis.clientela.opciones_aviso(st.avisos[0])]
    assert any(t.startswith("Sí, pide más") for t in textos) and "Voy yo" in textos
    _, _, pedir = p.sis.clientela.opciones_aviso(st.avisos[0])[0]
    pedir()
    assert not st.avisos and p.sis.clientela.en_camino(l)


def test_el_encargado_repone_solo_si_se_lo_dices(robot):
    p, l, e = _tienda(robot, clientela_repone="solo")
    sid = next(iter(e["genero"]))
    e["genero"][sid] = 0
    dinero = p.j.dinero
    p.sis.clientela._agotado(l, e, {"id": sid, "nombre": "Fruta"})
    assert not p.j.clientela.avisos and p.j.dinero < dinero and p.sis.clientela.en_camino(l)


def test_sin_llamadas_no_llama_nadie(robot):
    p, l, e = _tienda(robot, llamadas_plantilla="no")
    p.sis.clientela._agotado(l, e, {"id": next(iter(e["genero"])), "nombre": "Fruta"})
    assert not p.j.clientela.avisos


def test_la_banda_que_viene_a_por_el_local_se_decide_por_telefono(robot):
    p, l, e = _tienda(robot)
    e["amenaza"] = {"banda": "Los Rojos", "dia": p.dia + 1}
    assert p.sis.clientela.llamada_banda(l, "Los Rojos")
    a = p.j.clientela.avisos[-1]
    ops = {t: f for t, _, f in p.sis.clientela.opciones_aviso(a)}
    pagar = next(f for t, f in ops.items() if t.startswith("Pagarles"))
    p.j.dinero = 100000
    assert "dejan en paz" in pagar()
    assert e["amenaza"] is None and not p.j.clientela.avisos


def test_lo_que_no_decides_a_tiempo_pasa_solo(robot):
    p, l, e = _tienda(robot)
    p.sis.clientela._llamada(l, "averia")
    assert p.j.clientela.avisos
    p.sis.clientela._caducar(C._minuto(p) + 24 * 60)
    assert not p.j.clientela.avisos and l.id in p.j.clientela.averias
    assert p.sis.clientela.factor(l) < 1.0


def test_el_parte_del_dia_y_el_movil(robot):
    p, l, e = _tienda(robot, llamadas_plantilla="no")
    random.seed(3)
    for h in range(9, 21):
        p.sis.clientela._hora(h)
    p.sis.clientela._al_dia(p.dia + 1)
    assert p.j.clientela.parte and l.nombre in p.j.clientela.parte[0] and not p.j.clientela.hoy
    from juego.menus import Opcion
    textos = [o.texto() if callable(o.texto) else o.texto for o in p.sis.clientela.opciones_movil(Opcion)]
    assert any("Cómo fue ayer" in t for t in textos)


def test_dentro_del_negocio_abierto_se_oye_la_clientela(robot):
    p, l, e = _tienda(robot)
    sonidos = []
    p.son = lambda n, **kw: sonidos.append(n)
    p._local = l
    p.reloj = 12 * 60
    for _ in range(40):
        p.sis.clientela._sonar(1.0)
    assert set(sonidos) & {"campanilla_tienda", "escaner_caja", "murmullo", "caja", "cliente_contento"}
    p.cfg["clientela_negocios"] = "sencilla"
    sonidos.clear()
    p.sis.clientela._al_tiempo(0.0, dt=60.0)
    assert not sonidos
