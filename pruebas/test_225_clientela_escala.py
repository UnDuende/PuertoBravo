"""Cuánta gente entra de verdad en tus negocios (afluencia.py, propuesta del foro): cada clase con su gente, el límite de lo
que puede atender la plantilla, el género que se acaba, los eventos, lo que da cada noche y la opción «como antes»."""
import random

from juego import afluencia as A, clientela as C, config, dependiente as D, locales as L, opciones_dep
from juego.entidades import Jugador
from pruebas.test_180_locales import _empezar


def _partida(robot, escala="realista"):
    p = _empezar(robot)
    for k, v in dict(llamadas_plantilla="no", clientela_repone="nadie", fiestas_calendario=False, ciudad_gente=False, clientela_escala=escala).items():
        p.cfg[k] = v
    p.lluvia = False
    return p


def _comprado(p, lid, nivel=4, emp=5, rep=90):
    l = p.lug(lid)
    if lid not in p.j.propiedades:
        p.j.propiedades.append(lid)
    p.hon_emp(l).update(nivel=nivel, emp=emp, rep=rep, visto=p.dia)
    return l


def _rellenar(p, l):
    e = L.estado(p, l) or L.estado_comprado(p, l)
    for k in list(e.get("genero", {})):
        e["genero"][k] = D.AJ.entero("genero_tope")
    return e


def _dia(p, l, dia, rellenar=True):
    """Un día entero del reloj (de 0 a 23) en el negocio: lo que ha entrado ese día."""
    p.dia = dia
    p.j.clientela.hoy = {}
    if rellenar:
        _rellenar(p, l)
    for h in range(24):
        p.sis.clientela._hora(h)
    return p.j.clientela.hoy.get(l.id, {"c": 0, "v": 0, "p": 0, "agot": [], "q": 0, "e": 0})


def _neto(p, l):
    return int(p.ingreso_negocio(l) * p.sis.apagones.factor_negocio(l) * p.sis.negocios.factor(l) * p.sis.desgaste.factor_negocio(l)
               * p.sis.clientela.factor(l) * p.sis.negocios_mas.factor(l))


# El domingo del reloj (día 7) trae la madrugada del sábado de una discoteca, su noche fuerte.
DOMINGO, MARTES = 7, 2


def test_las_opciones_con_sus_grados_y_en_la_partida_guardada():
    assert config.POR_DEFECTO["clientela_escala"] == "realista" and config.OPCIONES["clientela_escala"] == ["realista", "antes"]
    assert config.POR_DEFECTO["eventos_negocios"] is True
    assert "clientela_escala" in opciones_dep.FOTO and "eventos_negocios" in opciones_dep.FOTO


def test_cada_negocio_es_de_su_clase(robot):
    p = _partida(robot)
    assert A.tipo_de(p, p.lug("club_neon"))["id"] == "club"
    assert A.tipo_de(p, p.lug("bar_puerto"))["id"] == "bar"
    assert A.tipo_de(p, p.lug("taller_poligono"))["id"] == "taller"
    assert A.tipo_de(p, p.lug("tienda_paco"))["id"] == "tienda"


def test_una_discoteca_a_tope_un_sabado_trae_cientos(robot):
    p = _partida(robot)
    l = _comprado(p, "club_neon")
    random.seed(11)
    d = _dia(p, l, DOMINGO)
    assert d["c"] >= 200 and d["v"] >= 150 and not d.get("r")      # con cinco empleados, se atiende a todos
    assert not p.sis.clientela.abierto(l, 15) and p.sis.clientela.abierto(l, 23) and p.sis.clientela.abierto(l, 2)
    assert 0 < A.parte_abierta(p, l, 15) < 1 and A.parte_abierta(p, l, 0) == 0      # cerrarlo a media tarde: ya ha tenido la madrugada
    lunes = _dia(p, l, MARTES)                                      # la madrugada del lunes: mucha menos gente
    assert lunes["c"] < d["c"] / 2


def test_una_tienda_de_barrio_unas_decenas(robot):
    p = _partida(robot)
    l = p.lug("tienda_paco")
    L.tomar(p, l, "deuda", elegir=False)
    L.cambiar_modo(p, l, "propio")
    random.seed(12)
    d = _dia(p, l, 3)
    assert 15 <= d["c"] <= 100, d["c"]


def test_sin_gente_trabajando_se_van_clientes_y_se_quejan(robot):
    p = _partida(robot)
    l = _comprado(p, "club_neon", emp=0)
    random.seed(13)
    d = _dia(p, l, DOMINGO)
    assert d.get("r", 0) > 50 and d.get("qr", 0) > 0
    texto = A.parte(p, l, d)
    assert "se fueron sin que nadie los atendiera" in texto and str(d["r"]) in texto
    lleno = A.afluencia_dia(d)
    p.hon_emp(l)["emp"] = 5                                         # con plantilla, la misma noche se atiende a más
    random.seed(13)
    d2 = _dia(p, l, DOMINGO)
    assert not d2.get("r") and A.afluencia_dia(d2) > lleno and d2["c"] > d["c"]


def test_sin_genero_no_se_vende_y_da_menos(robot):
    p = _partida(robot)
    l = _comprado(p, "club_neon")
    random.seed(14)
    _dia(p, l, DOMINGO)
    con = p.sis.clientela.factor(l)
    e = _rellenar(p, l)
    p.j.clientela.hoy = {}
    for k in e["genero"]:
        e["genero"][k] = 0
    random.seed(14)
    d = _dia(p, l, DOMINGO, rellenar=False)
    assert d["v"] == 0 and d["p"] > 0 and d["agot"]
    assert p.sis.clientela.factor(l) < con


def test_el_genero_se_gasta_con_las_ventas(robot):
    p = _partida(robot)
    l = _comprado(p, "bar_puerto")
    e = _rellenar(p, l)
    antes = sum(e["genero"].values())
    random.seed(15)
    d = _dia(p, l, 6, rellenar=False)
    gastado = antes - sum(e["genero"].values())
    t = A.tipo_de(p, l)
    assert d["v"] > 100 and 0 < gastado <= d["v"] / t["ventas_por_unidad"] + len(e["genero"])


def test_un_evento_llena_la_noche_y_se_comenta(robot):
    p = _partida(robot)
    l = _comprado(p, "club_neon")
    p.j.dinero = 20000
    random.seed(16)
    normal = _dia(p, l, 3)["c"]
    p.dia = 3
    x = next(x for x in p.sis.afluencia.de_su_clase(l) if x["id"] == "concierto")
    texto = p.sis.afluencia.organizar(l, x)
    assert "concierto" in texto and p.j.dinero == 20000 - x["precio"]
    assert l.id in p.j.clientela.eventos and p.j.clientela.eventos[l.id]["dia"] == 3 + x["dias"]
    assert "Ya hay uno" in p.sis.afluencia.organizar(l, x)
    cotilleos = len(p.mv()["cotilleos"])
    nota = p.sis.negocios_vivos.nota(l)
    random.seed(16)
    ev_dia = 3 + x["dias"]
    _dia(p, l, ev_dia)                                               # la noche del concierto empieza a las diez
    d = _dia(p, l, ev_dia + 1)                                       # y sigue de madrugada
    ev = p.j.clientela.eventos[l.id]
    assert ev["c"] > 2 * normal and d["c"] > normal
    p.j.clientela.ultima = (ev_dia + 1) * 1440 + 23 * 60
    p.sis.afluencia._al_tiempo(0)
    assert l.id not in p.j.clientela.eventos and p.j.clientela.eventos_hechos[l.id]["id"] == "concierto"
    assert len(p.mv()["cotilleos"]) > cotilleos and "El Muelle" in str(robot.app.voz.historial)
    assert p.sis.negocios_vivos.nota(l) != nota
    assert "pronto para otro" in p.sis.afluencia.organizar(l, x)
    assert any(o.texto == "Organizar un evento" for o in p.sis.afluencia.opciones_lugar(l))


def test_con_eventos_apagados_no_se_ofrecen(robot):
    p = _partida(robot)
    l = _comprado(p, "club_neon")
    p.cfg["eventos_negocios"] = False
    assert p.sis.afluencia.opciones_lugar(l) == []


def _media(p, l, dias=28):
    random.seed(20)
    total = 0
    for dia in range(1, dias + 1):
        d = _dia(p, l, dia)
        total += _neto(p, l) - (A.gastos(p, l, d) if A.realista(p) else 0)
    return total / dias


def test_lo_que_da_cada_noche_sigue_en_su_horquilla(robot):
    p = _partida(robot, "antes")
    l = _comprado(p, "club_neon")
    antes = _media(p, l)
    p.cfg["clientela_escala"] = "realista"
    despues = _media(p, l)
    assert 0.85 * antes <= despues <= 1.3 * antes, (antes, despues)
    b = _comprado(p, "bar_puerto")
    p.j.propiedades[:] = [b.id]
    p.cfg["clientela_escala"] = "antes"
    antes = _media(p, b)
    p.cfg["clientela_escala"] = "realista"
    despues = _media(p, b)
    assert 0.85 * antes <= despues <= 1.3 * antes, (antes, despues)


def test_los_gastos_de_tanta_gente_se_pagan_a_medianoche(robot):
    p = _partida(robot)
    l = _comprado(p, "club_neon")
    random.seed(17)
    d = _dia(p, l, DOMINGO)
    n = A.gastos(p, l, d)
    assert n > 0 and "limpieza, seguridad y mantenimiento" in A.parte(p, l, d)
    banco = p.j.banco + int(p.j.cajas.get(l.id, 0) or 0)
    p.sis.clientela._al_dia(DOMINGO + 1)
    assert p.j.banco + int(p.j.cajas.get(l.id, 0) or 0) == banco - n
    assert "clientes" in p.j.clientela.parte[0]


def test_como_antes_es_lo_de_antes(robot):
    p = _partida(robot, "antes")
    l = _comprado(p, "club_neon")
    precios, horario, rep, _ = p.sis.clientela._empresa(l)
    for h in (9, 12, 15, 19, 22):
        m = (0.6 + rep / 125.0) * (1.5 if 12 <= h < 14 or 18 <= h < 20 else 1.0)
        cierra = C.AJ("cierra_ampliado") if horario == "ampliado" else C.AJ("cierra")
        esperado = C.AJ("clientes_dia") * m / max(1, cierra - C.AJ("abre")) if C.AJ("abre") <= h < cierra else None
        if esperado is not None:
            assert abs(p.sis.clientela._demanda(l, h) - esperado) < 1e-6
    random.seed(18)
    d = _dia(p, l, 3)
    assert "ref" not in d and "r" not in d and d["c"] < 60
    assert C.AJ("suelo_pct") / 100.0 <= p.sis.clientela.factor(l) <= 1.0      # lo vendido frente a lo pedido, sin más
    assert p.sis.afluencia.opciones_lugar(l) == []                   # sin eventos


def test_en_un_servidor_siempre_como_antes(robot):
    p = _partida(robot)
    p.en_servidor = True
    try:
        assert not A.realista(p) and not A.eventos_activos(p)
    finally:
        p.en_servidor = False


def test_una_partida_anterior_se_lee(robot):
    p = _partida(robot)
    l = _comprado(p, "club_neon")
    vieja = p.j.a_dict()
    for k in ("cl_eventos", "cl_eventos_hechos"):
        vieja.pop(k)
    vieja["cl_hoy"] = {l.id: {"c": 12, "v": 9, "p": 0, "agot": [], "q": 0, "e": 0}}      # un día empezado con la versión anterior
    j = Jugador()
    j.de_dict(vieja)
    assert j.clientela.eventos == {} and j.clientela.eventos_hechos == {}
    p.j.clientela = j.clientela
    assert A.afluencia_dia(p.j.clientela.hoy[l.id]) == 1.0 and p.sis.clientela.factor(l) > 0
    p.sis.clientela._al_dia(p.dia + 1)
    assert "12 clientes" in p.j.clientela.parte[0]
