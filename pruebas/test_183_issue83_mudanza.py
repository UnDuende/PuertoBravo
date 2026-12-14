"""Mudarte a casa de tu pareja (1.8.3, issue 83): su casa, que te lo pida o se lo pidas tú, contestar, vivir allí
(entrar, dormir, guardar), los gastos, las normas, irte o que te eche, los hijos al separaros, las opciones, la
igualdad, las partidas antiguas, el servidor, la otra época, el editor, los sonidos y que la huella no cambie."""
import random

import pytest

from juego import menus_juego
from juego import mudanza as MU
from juego.menus import Menu
from pruebas.cuentas import SONIDOS

NUEVOS = ("mudanza_cajas", "llaves_pareja", "casa_pareja_enfado", "gastos_casa", "mudanza_irse")


def _cerrar(robot):
    p = robot.p
    while robot.app.pila[-1] is not p:
        robot.app.pila.pop()


def _textos(menu):
    return [o.texto if isinstance(o.texto, str) else o.texto() for o in menu.opciones]


def _partida(robot, genero="h", **opciones):
    p = robot.nueva_partida()
    base = dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", tener_hijos=True,
                mudanza_pareja="ambos", mudanza_normas="normales", mudanza_gastos="mitad")
    for k, v in dict(base, **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.j.dinero = 300000
    p.j.genero = genero
    return p


def _pareja(p, genero="m", ofrece=True, afinidad=95, citas=10):
    """Una pareja prometida (sin vivir juntos) del sexo que se pida, que tenga casa propia o no."""
    j = p.j
    pers = next(x for x in p.dato_adulto("personas") if x.get("genero") == genero and MU.vivienda_de(x)["ofrece"] == ofrece)
    pid = pers["id"]
    r = p.relacion(pid)
    r.update(estado="pareja", afinidad=afinidad, citas=citas, compromiso="prometidos", compromiso_dia=p.dia - 30, pareja_dia=p.dia - 60)
    j.pareja = pid
    return pers, pid, r


def _vivir_alli(p, pers):
    p.mud()["hablado"].pop(pers["id"], None)
    ok, texto = p.mud_pedir(pers)
    assert ok, texto
    assert p.mud_vive_en_su_casa()
    return p.casa_comun()


# ====================================================================== su casa
def test_cada_cual_tiene_su_casa_estable(robot):
    _partida(robot)
    personas = robot.p.dato_adulto("personas")
    for pers in personas:
        v = MU.vivienda_de(pers)
        assert v == MU.vivienda_de(pers) and v["nombre"]          # siempre la misma
    assert any(MU.vivienda_de(x)["ofrece"] for x in personas) and any(not MU.vivienda_de(x)["ofrece"] for x in personas)
    sin = dict(id="inventada_x", nombre="Inventada", genero="m", lugar="bar_puerto")        # sin datos, se deduce sola
    assert MU.vivienda_de(sin) == MU.vivienda_de(dict(sin))


def test_su_casa_solo_se_ve_cuando_la_conoces(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    p.mud_colocar()
    assert p.mud_casa_de(pid) is None                              # no sabes dónde vive
    p.mud()["conocidas"].append(pid)
    p.mud_colocar()
    l = p.mud_casa_de(pid)
    assert l is not None and l.tipo == MU.TIPO and l.get("de_pareja") == pid
    assert l.id in p.mapas[l.mapa].lugares and l.id in p.lugares
    assert not MU.es_hogar(p, l)                                    # no vives allí: es una visita
    p.j.pareja = ""
    p.dia_mudanza()
    assert p.mud_casa_de(pid) is None and pid not in p.mud()["conocidas"]


def test_la_huella_del_servidor_no_cambia(robot):
    from juego import enlinea
    p = _partida(robot)
    antes = enlinea.huella_datos(robot.app.datos)
    pers, pid, _ = _pareja(p)
    _vivir_alli(p, pers)
    assert enlinea.huella_datos(robot.app.datos) == antes == "1d0b33876ae40ff3"
    assert not any(MU.es_suya(l.get("id")) for m in robot.app.datos["mapas"] for l in m.get("lugares", []))


def test_las_casas_no_pasan_de_una_partida_a_otra(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    _vivir_alli(p, pers)
    mapas = p.mapas
    MU.limpiar_mapas(mapas)
    assert not any(MU.es_suya(k) for m in mapas.values() for k in m.lugares_todos)
    p.mud_colocar()
    assert p.mud_casa_de(pid) is not None                           # la partida la vuelve a poner


# ====================================================================== tú se lo pides
@pytest.mark.parametrize("prota,suya", [("h", "m"), ("m", "h"), ("m", "m"), ("h", "h")])
def test_le_pides_mudarte_igual_para_todos(robot, prota, suya):
    p = _partida(robot, genero=prota)
    personas = [x for x in p.dato_adulto("personas") if x.get("genero") == suya and MU.vivienda_de(x)["ofrece"]]
    if not personas:
        pytest.skip("no hay nadie de ese sexo con casa propia en los datos")
    pers, pid, r = _pareja(p, genero=suya)
    casa = _vivir_alli(p, pers)
    assert casa.tipo == MU.TIPO and p.j.convive == pid and MU.es_hogar(p, casa)
    assert p.j.stats["mudanzas_pareja"] == 1 and "{" not in p.mud_gastos_txt()


def test_si_es_pronto_dice_que_no_y_hay_que_esperar(robot):
    p = _partida(robot)
    pers, pid, r = _pareja(p, afinidad=30, citas=1)
    ok, texto = p.mud_pedir(pers)
    assert not ok and texto and "{" not in texto and not p.mud_vive_en_su_casa()
    ok, texto = p.mud_pedir(pers)
    assert not ok and str(MU.AJ.entero("espera_dias")) in texto
    assert pid in p.mud()["conocidas"]                              # ya sabes dónde vive


def test_quien_no_tiene_casa_no_la_ofrece(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p, ofrece=False)
    ok, texto = p.mud_pedir(pers)
    assert not ok and texto and "{" not in texto
    ops = MU.opciones_ficha(p, pers, lambda: None)
    assert len(ops) == 1 and ops[0].accion is None


def test_si_ya_vivis_juntos_en_tu_casa_os_vais_a_la_suya(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    p.j.propiedades.append("casa_abuela")
    p.j.convive, p.j.convive_casa, p.j.convive_desde = pid, "casa_abuela", p.dia
    casa = _vivir_alli(p, pers)
    assert p.j.convive_casa == casa.id and "casa_abuela" in p.j.propiedades and p.mud()["antes"] == "casa_abuela"
    texto = p.mud_irte()
    assert texto and not p.mud_vive_en_su_casa() and p.j.convive == ""


# ====================================================================== te lo pide
def test_te_lo_pide_y_contestas(robot):
    p = _partida(robot)
    pers, pid, r = _pareja(p)
    texto = p.mud_propone(pers)
    assert texto and "{" not in texto and p.mud_casa_de(pid) is not None
    ops = MU.opciones_ficha(p, pers, lambda: None)
    assert len(ops) == 1 and "contestar" in ops[0].texto
    ops[0].accion()
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and [t for t in _textos(m)][:3] == ["Sí, me mudo", "Pedirle unos días para pensarlo", "No, por ahora no"]
    hasta = p.mud()["propuesta"]["hasta"]
    m.opciones[1].accion()                                          # tiempo
    assert p.mud()["propuesta"]["tiempo"] and p.mud()["propuesta"]["hasta"] > hasta
    assert "Ya le pediste tiempo" in p.mud_responder(pers, "tiempo")
    _cerrar(robot)
    MU.opciones_ficha(p, pers, lambda: None)[0].accion()
    robot.app.pila[-1].opciones[0].accion()                         # sí
    assert p.mud_vive_en_su_casa() and p.mud()["propuesta"] is None
    _cerrar(robot)


def test_le_dices_que_no_o_se_te_pasa(robot):
    p = _partida(robot)
    pers, pid, r = _pareja(p)
    p.mud_propone(pers)
    af = r["afinidad"]
    assert p.mud_responder(pers, "no") and r["afinidad"] < af and not p.mud_vive_en_su_casa()
    p.mud()["hablado"].pop(pid)
    p.mud_propone(pers)
    af = r["afinidad"]
    p.dia = p.mud()["propuesta"]["hasta"] + 1
    p.dia_mudanza()
    assert p.mud()["propuesta"] is None and r["afinidad"] < af


def test_se_lo_propone_ella_sola_con_los_dias(robot, monkeypatch):
    p = _partida(robot)
    pers, pid, r = _pareja(p)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    p.dia_mudanza()
    assert p.mud()["propuesta"] and p.mud()["propuesta"]["pid"] == pid
    p.mud()["propuesta"] = None
    p.mud()["hablado"].clear()
    p.cfg["mudanza_pareja"] = "tu"
    p.dia_mudanza()
    assert p.mud()["propuesta"] is None                             # con «solo si lo pides tú», no te lo pide
    assert p.mud_pedir(pers)[0]


# ====================================================================== vivir allí
def test_entrar_dormir_y_guardar_en_su_casa(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    casa = _vivir_alli(p, pers)
    p.j.arma = ""
    p.j.estrellas = 0
    menus_juego.lugar(p, casa)
    m = robot.app.pila[-1]
    textos = _textos(m)
    assert any(t.startswith("Guardar la partida") for t in textos)
    assert any(t.startswith("Descansar") for t in textos)
    assert any(t.startswith("Regalarle un mueble") for t in textos)
    assert any(t.startswith("Irte de su casa") for t in textos)
    assert not any(t.startswith("Esconderte") or t.startswith("Armario") or t.startswith("Amueblar") or t.startswith("Vender") for t in textos)
    _cerrar(robot)
    d = p.a_dict()
    robot.app.empezar_partida(d)
    q = robot.app.partida
    assert q.mud_vive_en_su_casa() and q.casa_comun() is not None and q.casa_comun().tipo == MU.TIPO


def test_no_es_tuya_pero_le_regalas_un_mueble(robot):
    from juego import sistemas
    p = _partida(robot)
    pers, pid, r = _pareja(p)
    casa = _vivir_alli(p, pers)
    assert casa.id not in p.j.propiedades
    mu = next(m for m in sistemas.MUEBLES if m[1] != "garaje")
    dinero, af = p.j.dinero, r["afinidad"]
    texto = p.mud_regalar_mueble(casa, mu)
    assert texto and "{" not in texto and p.j.dinero == dinero - mu[3] and mu[0] in p.j.muebles[casa.id]
    assert p.mud_regalar_mueble(casa, mu) == "Eso ya lo tiene puesto."


@pytest.mark.parametrize("valor,parte", [("mitad", True), ("poco", True), ("nada", False)])
def test_gastos_de_la_semana(robot, valor, parte):
    p = _partida(robot, mudanza_gastos=valor)
    pers, pid, r = _pareja(p)
    _vivir_alli(p, pers)
    cuanto = p.mud_parte_gastos(pers)
    assert (cuanto > 0) == parte
    dinero = p.j.dinero + p.j.banco
    p.dia = p.mud()["gasto_prox"]
    p._mud_dia_casa()
    assert p.j.dinero + p.j.banco == dinero - cuanto
    if parte:
        p.j.dinero, p.j.banco = 0, 0
        af = r["afinidad"]
        p.dia = p.mud()["gasto_prox"]
        p._mud_dia_casa()
        assert r["afinidad"] < af                                   # no pagas tu parte: le sienta mal


def test_las_normas_enfadan_y_al_final_te_echa(robot):
    p = _partida(robot, mudanza_normas="estrictas")
    pers, pid, r = _pareja(p)
    casa = _vivir_alli(p, pers)
    normas = MU.normas_de(p, pers)
    assert normas
    n = normas[0]
    limite = MU.AJ.entero("faltas_estrictas")
    for _ in range(limite - 1):
        p.mud_falta(n, pers, hablar=False)
    assert p.mud_vive_en_su_casa() and p.mud()["aviso"]
    p.mud_falta(n, pers, hablar=False)
    assert not p.mud_vive_en_su_casa() and p.j.pareja == pid        # te echa, pero seguís siendo pareja
    assert p.mud_casa_de(pid) is not None                           # sigues sabiendo dónde vive


def test_entrar_con_un_arma_es_una_falta_al_dia(robot):
    p = _partida(robot, mudanza_normas="estrictas")
    pers, pid, r = _pareja(p)
    casa = _vivir_alli(p, pers)
    if not any(n["id"] == "armas" for n in MU.normas_de(p, pers)):
        pytest.skip("su carácter no tiene la norma de las armas")
    p.j.arma = "pistola"
    assert p.mud_al_entrar(casa)
    assert p.mud()["faltas"] == 1
    p.mud_al_entrar(casa)
    assert p.mud()["faltas"] == 1                                   # una al día


def test_sin_normas_no_hay_faltas(robot):
    p = _partida(robot, mudanza_normas="ninguna")
    pers, pid, r = _pareja(p)
    casa = _vivir_alli(p, pers)
    assert MU.normas_de(p, pers) == []
    p.j.arma, p.j.estrellas = "pistola", 3
    assert p.mud_al_entrar(casa) == "" and p.mud()["faltas"] == 0


def test_los_grados_de_normas_van_de_menos_a_mas(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    cuantas = {}
    for g in ("suaves", "normales", "estrictas"):
        p.cfg["mudanza_normas"] = g
        cuantas[g] = len(MU.normas_de(p, pers))
    assert cuantas["suaves"] <= cuantas["normales"] <= cuantas["estrictas"]


def test_al_separaros_te_vas_tu_y_los_hijos_se_quedan(robot):
    p = _partida(robot)
    pers, pid, r = _pareja(p)
    _vivir_alli(p, pers)
    hijo = {"id": "hijo_x", "nombre": "Leo", "genero": "h", "nacido": p.dia - 400, "custodia": "comun", "padre": pid}
    p.fam_hijos = lambda _pid: [hijo]
    p.fam_es_adulto = lambda h: False
    p.fam_activa = lambda: True
    texto = p.mud_te_vas("ruptura", callar=True)
    assert "Leo" in texto and hijo["custodia"] == "pareja" and not p.mud_vive_en_su_casa()


def test_la_casa_de_tu_ex_desaparece(robot):
    p = _partida(robot)
    pers, pid, r = _pareja(p)
    casa = _vivir_alli(p, pers)
    p.fin_convivencia("ruptura", callar=True)
    p.j.pareja = ""
    p.dia_mudanza()
    assert not p.mud_vive_en_su_casa() and p.mud_casa_de(pid) is None


def test_hogar_y_domicilio(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    casa = _vivir_alli(p, pers)
    assert MU.es_hogar(p, casa)
    assert casa.id not in p.j.propiedades


# ====================================================================== opciones, servidor, otra época, antiguas
def test_desactivado_no_hace_nada(robot, monkeypatch):
    p = _partida(robot, mudanza_pareja="no")
    pers, pid, _ = _pareja(p)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    p.dia_mudanza()
    assert p.mud()["propuesta"] is None
    ok, texto = p.mud_pedir(pers)
    assert not ok and "Opciones" in texto
    assert MU.opciones_ficha(p, pers, lambda: None) == []


def test_en_el_servidor_no_hace_nada(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    p.mud()["conocidas"].append(pid)
    p.en_servidor = True
    try:
        assert not MU.activo(p)
        p.mud_colocar()
        assert p.mud_casa_de(pid) is None
        assert MU.opciones_ficha(p, pers, lambda: None) == []
    finally:
        p.en_servidor = False


def test_en_otra_epoca_no_hace_nada(robot, monkeypatch):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    monkeypatch.setattr(MU, "en_otra_epoca", lambda _p: True)
    assert not MU.activo(p)
    assert MU.opciones_ficha(p, pers, lambda: None) == []


def test_partida_antigua_sin_mudanza(robot):
    p = _partida(robot)
    d = p.a_dict()
    d["jugador"].pop("mudanza", None)
    robot.app.empezar_partida(d)
    q = robot.app.partida
    assert q.mud()["propuesta"] is None and q.mud()["conocidas"] == []
    q.dia_mudanza()


def test_las_opciones_estan_en_vida(robot):
    from juego import config
    for k, v in (("mudanza_pareja", "ambos"), ("mudanza_normas", "normales"), ("mudanza_gastos", "mitad")):
        assert config.POR_DEFECTO[k] == v


# ====================================================================== datos, editor y sonidos
def test_datos_editor_y_sonidos(robot):
    robot.nueva_partida()
    assert MU.VIVIENDAS and MU.NORMAS
    from editor import esquema
    for k in ("ajuste_mudanza", "vivienda_pareja", "norma_casa"):
        assert k in esquema.ESQUEMAS, k
    campos = {c["k"] for c in esquema.ESQUEMAS["persona"]["campos"]}
    assert {"vivienda", "casa_junto", "normas"} <= campos
    from juego import catalogo_sonidos
    for s in NUEVOS:
        assert s in catalogo_sonidos.FICHAS, s
    assert SONIDOS >= 745


def test_de_visita_en_su_casa_se_lo_puedes_pedir(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    p.mud()["conocidas"].append(pid)
    p.mud_colocar()
    casa = p.mud_casa_de(pid)
    menus_juego.lugar(p, casa)
    m = robot.app.pila[-1]
    textos = _textos(m)
    assert any(t.startswith("Pedirle mudarte aquí") for t in textos)
    assert not any(t.startswith("Guardar la partida") for t in textos)  # no vives allí
    next(o for o in m.opciones if (o.texto if isinstance(o.texto, str) else o.texto()).startswith("Pedirle mudarte aquí")).accion()
    assert p.mud_vive_en_su_casa()
    _cerrar(robot)
