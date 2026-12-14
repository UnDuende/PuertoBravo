"""Issue 135 (1.8.6): los negocios nuevos, cada uno con lo suyo, y las tragaperras distintas en cada sitio."""
import random

from juego import config, mundo as M, negocios_mas as NM, tragaperras as TG
from juego.enlinea import huella_datos
from pruebas.test_180_locales import _empezar

NUEVOS = ("pb_lavado", "pb_taxis", "pb_gruas", "pb_cine", "pb_golf", "pb_restaurante", "pb_recreativo", "pb_marina", "pb_helados", "pb_emisora",
          "pb_seguridad", "pb_gran_casino", "pb_imprenta", "pb_gestoria", "pb_chatarreria", "cb_hangar")


def _mio(robot, lid, dinero=500000):
    p = _empezar(robot)
    p.j.dinero = dinero
    l = p.lug(lid)
    p.j.propiedades.append(l.id)
    return p, l


def test_los_dieciseis_negocios_estan_en_el_mapa_con_su_clase():
    d = M.cargar_datos(traducir=False)
    ids = {l["id"]: l for c in d["mapas"] for l in c.get("lugares", [])}
    for lid in NUEVOS:
        assert lid in ids and ids[lid]["tipo"] == "negocio" and ids[lid]["solo_sin_conexion"]
        assert any(t["id"] == ids[lid]["especial"] for t in NM.tipos())
    assert {t["id"] for t in NM.tipos()} >= {"lavado", "taxis", "gruas", "cine", "golf", "restaurante", "recreativo", "puerto_deportivo", "hangar", "heladeria",
                                              "emisora", "seguridad", "casino", "imprenta", "falsificador", "desguace_robados"}


def test_no_cambian_la_huella_del_mundo_del_servidor():
    d = M.cargar_datos(traducir=False)
    assert huella_datos(d) == "1d0b33876ae40ff3"                       # los servidores de la 1.8.5 siguen valiendo
    assert set(NUEVOS) <= M.solo_sin_conexion(d, "lugares")


def test_las_opciones_existen():
    assert config.POR_DEFECTO["negocios_mas"] is True and config.POR_DEFECTO["tragaperras"] == "variadas"


def test_la_flota_suma_a_lo_que_da_cada_dia(robot):
    p, l = _mio(robot, "pb_taxis")
    assert p.sis.negocios_mas.factor(l) == 1.0
    ops = {o.texto() if callable(o.texto) else o.texto: o for o in p.sis.negocios_mas.opciones_negocio(l, lambda: None)}
    comprar = next(o for t, o in ops.items() if t.startswith("Comprar un taxi"))
    dinero = p.j.dinero
    comprar.accion()
    comprar.accion()
    assert p.sis.negocios_mas.estado(l)["flota"] == 2 and p.j.dinero == dinero - 2 * 9000
    assert abs(p.sis.negocios_mas.factor(l) - (1 + 2 * 110 / 400.0)) < 1e-6


def test_la_forma_de_llevarlo_cambia_lo_que_da(robot):
    p, l = _mio(robot, "pb_cine")
    texto = lambda o: o.texto() if callable(o.texto) else o.texto
    ops = [o for o in p.sis.negocios_mas.opciones_negocio(l, lambda: None) if texto(o).startswith("Cómo se lleva")]
    assert ops and "estrenos" in texto(ops[0])
    assert abs(p.sis.negocios_mas.factor(l) - 1.2) < 1e-6
    ops[0].accion()
    assert "clásicos" in texto(p.sis.negocios_mas.opciones_negocio(l, lambda: None)[1]) + texto(ops[0]) and abs(p.sis.negocios_mas.factor(l) - 0.9) < 1e-6


def test_la_produccion_ilegal_da_dinero_negro_o_una_redada(robot):
    p, l = _mio(robot, "pb_imprenta")
    e = p.sis.negocios_mas.estado(l)
    e["produce"] = True
    random.seed(1)
    antes = p.j.dinero
    tipos = NM.tipo_de(l)
    tipos["produccion_riesgo_pct"] = 0
    p.sis.negocios_mas._al_dia(p.dia + 1)
    assert p.j.dinero == antes + 2500 and p.hon()["negro"] >= 2500
    tipos["produccion_riesgo_pct"] = 100
    banco = p.j.banco
    p.sis.negocios_mas._al_dia(p.dia + 2)
    assert not e["produce"] and p.j.banco < banco
    tipos["produccion_riesgo_pct"] = 7


def test_como_cliente_se_puede_ver_una_pelicula_y_como_dueno_es_gratis(robot):
    p = _empezar(robot)
    l = p.lug("pb_cine")
    ops = p.sis.negocios_mas.opciones_cliente(l)
    peli = next(o for o in ops if o.texto.startswith("Ver una película"))
    dinero, reloj = p.j.dinero, p.reloj + p.dia * 1440
    peli.accion()
    assert p.j.dinero == dinero - 8 and p.reloj + p.dia * 1440 > reloj


def test_la_gestoria_quita_la_busqueda(robot):
    p = _empezar(robot)
    p.j.dinero = 10000
    p.poner_busqueda(2)
    p.j.estrellas = 2
    l = p.lug("pb_gestoria")
    papeles = next(o for o in p.sis.negocios_mas.opciones_cliente(l) if o.texto.startswith("Papeles nuevos"))
    papeles.accion()
    assert p.j.estrellas == 0


def test_el_lavado_de_coches_lava_mas_como_tapadera(robot):
    p, l = _mio(robot, "pb_lavado")
    assert p.sis.negocios_mas.blanqueo(l) == 3
    assert p.sis.negocios_mas.blanqueo(p.lug("pb_cine")) == 1.0


def test_con_la_opcion_quitada_dan_lo_de_cualquier_negocio(robot):
    p, l = _mio(robot, "pb_cine")
    p.cfg["negocios_mas"] = False
    assert p.sis.negocios_mas.factor(l) == 1.0 and p.sis.negocios_mas.opciones_negocio(l, lambda: None) == []


def test_cada_sitio_tiene_sus_tragaperras(robot):
    p = _empezar(robot)
    casino = TG.en_sitio(p, p.lug("pb_gran_casino"))
    recreativo = TG.en_sitio(p, p.lug("pb_recreativo"))
    bar = TG.en_sitio(p, p.lug("bar_puerto")) if p.lug("bar_puerto").tipo != "negocio" else TG.en_sitio(p, next(l for l in p.lugares.values() if l.tipo == "bar"))
    assert {m["modo"] for m in casino} >= {"clasica", "lineas", "rueda", "bote"}
    assert {m["modo"] for m in recreativo} >= {"escalera", "rueda", "lineas"}
    assert [m["id"] for m in bar][0] == "frutas_bar"
    p.cfg["tragaperras"] = "clasica"
    assert [m["id"] for m in TG.en_sitio(p, p.lug("pb_gran_casino"))] == ["clasica"]


def test_retener_rodillos_y_volver_a_tirar(robot):
    p = _empezar(robot)
    j = TG.Jugada(p, TG.maquina("frutas_bar"), random.Random(4))
    for _ in range(30):
        j.tirar()
        if j.puede_retener:
            break
    assert j.puede_retener
    primero = j.ultima[0]["id"]
    assert "Retienes" in j.retener(0)
    j.volver_a_tirar()
    assert j.ultima[0]["id"] == primero and not j.puede_retener


def test_la_escalera_dobla_o_lo_pierde(robot):
    p = _empezar(robot)
    j = TG.Jugada(p, TG.maquina("escalera"), random.Random(2))
    for _ in range(200):
        j.tirar()
        if j.premio:
            break
    assert j.premio
    premio = j.premio
    texto = j.doblar(j.carta < 8)
    assert j.premio in (0, premio * 2) and ("aciertas" in texto or "fallas" in texto)


def test_el_bote_crece_con_cada_apuesta_y_tres_coronas_se_lo_llevan(robot):
    p = _empezar(robot)
    p.j.dinero = 100000
    m = TG.maquina("bote")
    j = TG.Jugada(p, m, random.Random(1))
    inicio = p.j.negocios_mas.botes.get("bote", TG.AJ.entero("bote_inicial"))
    for _ in range(4):
        j.tirar()
    assert p.j.negocios_mas.botes["bote"] > inicio
    corona = next(s for s in m["simbolos"] if s.get("bote"))
    j.rng = type("R", (), {"choices": staticmethod(lambda sims, weights=None: [corona])})()
    dinero, bote = p.j.dinero, j.bote()
    texto = j.tirar()
    assert "GRAN BOTE" in texto and p.j.dinero == dinero - j.apuesta + bote and j.bote() == TG.AJ.entero("bote_inicial")


def test_cinco_rodillos_por_lineas_y_giros_gratis(robot):
    p = _empezar(robot)
    p.j.dinero = 100000
    m = TG.maquina("cinco_rodillos")
    j = TG.Jugada(p, m, random.Random(3))
    j.lineas = 10
    dinero = p.j.dinero
    j.tirar()
    assert p.j.dinero <= dinero - 10 + 10 * 40 * 3                      # diez líneas de un euro, y lo que paguen
    estrella = next(s for s in m["simbolos"] if s.get("dispersa"))
    j.rng = type("R", (), {"choices": staticmethod(lambda sims, weights=None: [estrella])})()
    assert "giros gratis" in j.tirar() and j.gratis == TG.AJ.entero("giros_gratis")


def test_la_rueda_de_la_fortuna(robot):
    p = _empezar(robot)
    j = TG.Jugada(p, TG.maquina("rueda"), random.Random(5))
    assert "La rueda frena" in j.tirar()


def test_las_mesas_de_poquer_del_gran_casino_se_abren(robot):
    """Issue 212: desde el casino de un negocio, «Mesas de póquer» cerraba el juego (la ficha del juego llegaba vacía)."""
    p = _empezar(robot)
    l = p.lug("pb_gran_casino")
    op = p.sis.negocios_mas._juego(l, "poquer")
    m = op.accion()
    assert m is not None and m is robot.app.pila[-1]
    assert any("ciegas" in (o.texto if isinstance(o.texto, str) else o.texto()) for o in m.opciones)
    robot.app.cerrar(m)
