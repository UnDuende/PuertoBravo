"""Tu familia en peligro (1.8.3, issue 83, juego/familia_peligro.py): el riesgo y lo que lo baja, la escalada de avisos,
el secuestro y cada final (pagar en mano, negociar, la policía, el rescate entero y el plazo que se acaba), proteger la casa,
mandar fuera a la familia, hablar, adelantarte y denunciar, la opción de los hijos, cada valor de la opción, la igualdad,
las partidas antiguas, el servidor, el mapa de otra época, el editor y los sonidos."""
import json
import os
import random

import pygame

from juego import familia as F
from juego import familia_peligro as FP
from juego import rutas
from pruebas.cuentas import SONIDOS
from ayudas.menus import cambiar_opciones

AJ = FP.AJ
NUEVOS = ("fp_llamada", "fp_llamada_muda", "fp_sobre", "fp_coche_sigue", "fp_rondando", "fp_aviso", "fp_secuestro", "fp_bolsa", "fp_reencuentro",
          "fp_rehen", "fp_liberar", "fp_proteger", "fp_fuera", "fp_soltado", "fp_voz", "fp_denuncia")


def _partida(robot, genero="h", **opciones):
    if robot.app.partida is not None:                              # una partida nueva en la misma prueba
        robot.app.volver_al_menu()
    p = robot.nueva_partida()
    base = dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", tener_hijos=True, familia_peligro="normal",
                secuestro_hijos=False)
    for k, v in dict(base, **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.j.dinero = 300000
    p.j.genero = genero
    return p


def _pareja(p, genero="m"):
    j = p.j
    pers = next(x for x in p.dato_adulto("personas") if x.get("genero") == genero)
    pid = pers["id"]
    r = p.relacion(pid)
    r.update(estado="pareja", afinidad=90, citas=10)
    j.pareja = pid
    j.convive, j.convive_casa, j.convive_desde = pid, "casa_abuela", p.dia
    return pers, pid, r


def _hijo(p, nombre="Lucas", sexo="h"):
    h = p.fam_nacer(nombre, sexo=sexo, via="parto", pareja=p.j.pareja)
    h["nacio"] -= p._fam_duracion(F.etapa("bebe")) + 2              # ya es un niño
    h["cumple"] = p.fam_anios(h)
    h["etapa"] = p.fam_etapa(h)["id"]
    assert p.fam_etapa(h)["id"] == "nino"
    return h


def _banda(p):
    from juego import gente as G
    return G.nombres_bandas()[0]


def _enemigos(p, rep=-70):
    b = _banda(p)
    p.j.rep_bandas[b] = rep
    p.fp()["ult_delito"] = p.dia                                  # sigue en la calle
    return b


def _amenaza(p, obj=None, sabido=True):
    b = _enemigos(p)
    riesgo, fuentes, _ = p.fp_riesgo()
    a = p.fp_empezar(fuentes[0], obj or p.fp_objetivos()[0])
    if sabido is not None:
        a["sabido"] = sabido
    return a, b


def _secuestro(p, obj=None):
    a, b = _amenaza(p, obj)
    assert p.fp_secuestrar() == "secuestro"
    return p.fp()["secuestro"], b


def _dicho(robot, n=0):
    return " | ".join(robot.app.voz.registro[n:])


def _hasta(robot, cond, segundos=10.0):
    for _ in range(int(segundos * 30)):
        if cond():
            return True
        robot.frames(1)
    return cond()


# ====================================================================== las opciones
def test_opciones_de_serie_y_valores(robot):
    from juego import config
    assert config.POR_DEFECTO["familia_peligro"] == "normal"
    assert config.POR_DEFECTO["secuestro_hijos"] is False
    assert set(config.OPCIONES["familia_peligro"]) == set(FP.NIVELES)
    hechos = cambiar_opciones(robot, ("familia_peligro", "secuestro_hijos"), con={"tener_hijos": True, "pareja_familiar": True})
    assert hechos["familia_peligro"].despues == config.OPCIONES["familia_peligro"][1] and hechos["secuestro_hijos"].despues is True


def test_cada_valor_de_la_opcion_cambia_la_probabilidad(robot, monkeypatch):
    for nivel, empieza in (("nunca", False), ("pocas", True), ("normal", True), ("a_menudo", True)):
        p = _partida(robot, familia_peligro=nivel)
        _pareja(p)
        _enemigos(p)
        riesgo, _f, _b = p.fp_riesgo()
        f = {"normal": 1.0, "pocas": AJ("pocas"), "a_menudo": AJ("a_menudo"), "nunca": 0.0}[nivel]
        prob = min(AJ("prob_max"), riesgo * AJ("escala") * f)
        monkeypatch.setattr(random, "random", lambda: max(0.0, prob / 100.0 - 0.001))
        p.dia_familia_peligro()
        assert (p.fp()["amenaza"] is not None) == empieza, nivel
        monkeypatch.undo()
        if nivel != "nunca":                                      # y justo por encima de la probabilidad, no empieza
            p.fp()["amenaza"] = None
            monkeypatch.setattr(random, "random", lambda: min(0.9999, prob / 100.0 + 0.001))
            p.dia_familia_peligro()
            assert p.fp()["amenaza"] is None, nivel
            monkeypatch.undo()
    assert AJ("pocas") < 1.0 < AJ("a_menudo")


# ====================================================================== el riesgo
def test_el_riesgo_sube_con_cada_fuente_y_baja(robot):
    p = _partida(robot)
    _pareja(p)
    p.fp()["ult_delito"] = p.dia
    assert p.fp_riesgo()[0] == 0
    b = _enemigos(p, -40)
    r1, fuentes, _ = p.fp_riesgo()
    assert r1 == AJ("pts_enemistad") and fuentes[0]["banda"] == b
    p.j.rep_bandas[b] = -70
    r2 = p.fp_riesgo()[0]
    assert r2 == AJ("pts_enemistad_fuerte") > r1
    p.j.estrellas = 2
    p.j.reputacion = 60
    r3 = p.fp_riesgo()[0]
    assert r3 == r2 + 2 * AJ("pts_estrella") + AJ("pts_temen")
    p.cm()["rivales"].append({"id": "rv_test", "nombre": "Rita", "apodo": "la Sombra", "estado": "activo", "genero": "m", "fama": 2, "banda": "", "donde": "el puerto"})
    r4, fuentes, _ = p.fp_riesgo()
    assert r4 == r3 + AJ("pts_rival") + 2 * AJ("pts_rival_fama")
    assert any(f["tipo"] == "rival" and "Rita" in f["nombre"] for f in fuentes)
    p.cm()["rivales"].pop()
    assert "porque" in p.fp_riesgo_txt()
    # lo que lo baja: dejar la calle, alguien protegiendo, la policía
    p.fp()["ult_delito"] = p.dia - AJ.entero("calle_dias")
    r5, _, bajan = p.fp_riesgo()
    assert abs(r5 - round(r3 * AJ("calle_pct") / 100.0, 1)) < 0.2 and bajan
    p.fp()["ult_delito"] = p.dia
    p.j.banda = 1
    f = p.banda_fichas()[0]
    p.fp_proteger(f)
    assert abs(p.fp_riesgo()[0] - round(r3 * AJ("proteger_pct") / 100.0, 1)) < 0.2
    p.fp_dejar_proteger()
    p.fp()["policia"] = p.dia + 1
    assert p.fp_riesgo()[0] == 0
    p.fp()["policia"] = 0
    # una banda en tregua o que te respeta no va a por los tuyos
    p.j.estrellas, p.j.reputacion = 0, 0
    p.j.reconquista = {"bandas": {b: {"tregua": p.dia + 5}}}
    assert p.fp_riesgo()[0] == 0
    p.j.reconquista = {}
    p.j.rep_bandas[b] = AJ("respeto_rep")
    assert p.fp_riesgo()[0] == 0


def test_sin_nadie_a_quien_hacer_dano_no_pasa_nada(robot, monkeypatch):
    p = _partida(robot)
    _enemigos(p)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    p.dia_familia_peligro()
    assert p.fp()["amenaza"] is None
    assert "nadie" in p.fp_riesgo_txt()


# ====================================================================== la escalada
def test_la_escalada_de_avisos_y_el_informante(robot, monkeypatch):
    p = _partida(robot)
    _pareja(p)
    p.j.reconquista = {"informantes": 3}
    n = len(robot.app.voz.registro)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    a, b = _amenaza(p, sabido=None)
    assert a["sabido"] and b in _dicho(robot, n)                     # con informantes, te enteras antes
    monkeypatch.undo()
    for nivel in range(1, AJ.entero("avisos") + 1):
        p.dia = int(a["siguiente"])
        p.dia_familia_peligro()
        assert a["nivel"] == nivel and a["hoy"]
        p.reloj = 0
        p.dia = int(a["hoy"]["abs"] // 1440)
        p.reloj = a["hoy"]["abs"] % 1440 + 1
        n = len(robot.app.voz.registro)
        p._fp_t = 0
        p.actualizar_familia_peligro(0.1)
        assert a["hoy"] is None and _dicho(robot, n), nivel
    p.dia = int(a["siguiente"])
    p.dia_familia_peligro()
    assert p.fp()["pendiente"] is not None                         # el siguiente paso es el secuestro


def test_cada_aviso_se_dice_con_su_frase(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    a, b = _amenaza(p)
    for av in FP.AVISOS:
        a["nivel"] = av["nivel"]
        a["obj"] = {"tipo": "pareja", "id": pid}
        n = len(robot.app.voz.registro)
        p._fp_aviso(a)
        texto = _dicho(robot, n)
        assert texto and "{" not in texto and "[o|a]" not in texto, av["id"]


def test_la_amenaza_se_acaba_si_dejan_de_tener_motivos(robot):
    p = _partida(robot)
    _pareja(p)
    a, b = _amenaza(p)
    p.j.rep_bandas[b] = 50
    p.dia_familia_peligro()
    assert p.fp()["amenaza"] is None and p.fp()["calma"] > p.dia


# ====================================================================== el secuestro y sus finales
def test_el_secuestro_te_llama_con_rescate_y_plazo(robot):
    p = _partida(robot)
    pers, pid, _ = _pareja(p)
    p.j.banco = 100000
    n = len(robot.app.voz.registro)
    s, b = _secuestro(p)
    assert s["obj"] == {"tipo": "pareja", "id": pid}
    esperado = max(AJ("rescate_min"), min(AJ("rescate_max"), (300000 + 100000) * AJ("rescate_pct") / 100))
    assert 0.85 * esperado <= s["euros"] <= 1.15 * esperado
    assert abs(p.fp_minutos() - AJ("plazo_horas") * 60) < 1
    texto = _dicho(robot, n)
    assert pers["nombre"] in texto and str(s["euros"]) in texto and "{" not in texto
    assert "Tienen a" in p.fp_estado_txt()


def test_pagar_en_mano_de_noche_a_pie_y_con_el_dinero(robot):
    p = _partida(robot)
    pers, pid, r = _pareja(p)
    s, b = _secuestro(p)
    p.fp_pagar()
    l = p.lug(s["entrega"]["lugar"])
    assert l is not None
    p.j.x, p.j.y = l.x, l.y
    if l.mapa != p.mundo.id:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.reloj = 12 * 60                                              # de día: te dicen que de noche
    p._fp_revisar_entrega(s)
    assert p.fp()["secuestro"] is s and s.get("dicho") == "dia"
    p.reloj = (AJ.entero("entrega_desde") % 24) * 60 + 5
    p.j.dinero = 0
    p._fp_revisar_entrega(s)
    assert s.get("dicho") == "dinero"
    p.j.dinero = s["euros"] + 10
    p.j.estrellas = 0
    p._fp_revisar_entrega(s)
    assert p.fp()["secuestro"] is None and p.j.dinero == 10
    assert p.fp()["historial"][-1]["como"] == "pago"
    assert p.fp()["peticion"] is not None                           # después, tu pareja te pide algo


def test_la_entrega_sale_mal_con_la_policia_detras(robot, monkeypatch):
    p = _partida(robot)
    _pareja(p)
    s, b = _secuestro(p)
    p.fp_pagar()
    antes = s["hasta"]
    p.j.estrellas = 2
    monkeypatch.setattr(random, "random", lambda: 0.0)
    assert p.fp_entregar() == "mal"
    assert s["hasta"] < antes and s["entrega"] is None and p.fp()["secuestro"] is s


def test_negociar_una_vez_rebaja_o_endurece(robot, monkeypatch):
    p = _partida(robot)
    _pareja(p)
    s, b = _secuestro(p)
    euros = s["euros"]
    monkeypatch.setattr(random, "random", lambda: 0.9999)            # no se enfadan: rebajan
    p.j.reputacion = 95
    t = p.fp_negociar()
    assert s["euros"] < euros and str(s["euros"]) in t
    assert p.fp_negociar() == ""                                    # una sola vez
    q = _partida(robot)
    _pareja(q)
    s2, _ = _secuestro(q)
    antes = s2["hasta"]
    monkeypatch.setattr(random, "random", lambda: 0.0)               # se enfadan: endurecen el plazo
    q.j.reputacion = 0
    q.fp_negociar()
    assert s2["hasta"] < antes


def test_la_policia_le_rescata_o_no_y_la_banda_lo_sabe(robot, monkeypatch):
    p = _partida(robot)
    _pareja(p)
    s, b = _secuestro(p)
    rep = p.rep_banda(b)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    p.fp_llamar_policia()
    assert p.fp()["secuestro"] is None and p.fp()["historial"][-1]["como"] == "policia"
    assert b in p.fp()["rencor"] and p.rep_banda(b) < rep
    q = _partida(robot)
    _pareja(q)
    s2, _ = _secuestro(q)
    antes = s2["hasta"]
    monkeypatch.setattr(random, "random", lambda: 0.9999)
    q.fp_llamar_policia()
    assert q.fp()["secuestro"] is s2 and s2["hasta"] < antes
    assert q.fp_llamar_policia() == ""                              # una sola vez
    assert 5 <= q.fp_prob_policia() <= 95


def test_se_acaba_el_plazo_le_sueltan_y_tu_pareja_puede_dejarte(robot):
    p = _partida(robot)
    pers, pid, r = _pareja(p)
    s, b = _secuestro(p)
    r["afinidad"] = AJ("ruptura_afinidad") - AJ("afinidad_vencido") - 5     # al bajar, queda por debajo
    fama = p.j.reputacion = 40
    p.dia = int(s["hasta"] // 1440) + 1
    p.reloj = 0
    p._fp_t = 0
    p.actualizar_familia_peligro(0.1)
    assert p.fp()["secuestro"] is None and p.fp()["historial"][-1]["como"] == "vencido"
    assert p.j.reputacion < fama
    assert p.j.pareja != pid                                          # te ha dejado


def test_vencido_con_un_hijo_avisa_a_los_servicios_sociales(robot):
    p = _partida(robot, secuestro_hijos=True)
    _pareja(p)
    h = _hijo(p, "Lucas")
    carino = h["carino"] = 60
    obj = {"tipo": "hijo", "id": h["id"]}
    s, b = _secuestro(p, obj)
    p.relacion(p.j.pareja)["afinidad"] = 100
    alarma = float(p.fam().get("alarma", 0.0))
    p._fp_vencido()
    assert float(p.fam()["alarma"]) >= alarma + AJ("alarma_hijo") + AJ("alarma_vencido")
    assert h["carino"] < carino


def test_el_rescate_entero_dos_oleadas_la_voz_intro_y_salir(robot):
    p = _partida(robot, secuestro_hijos=True)
    _pareja(p)
    h = _hijo(p, "Lucía", "m")
    s, b = _secuestro(p, {"tipo": "hijo", "id": h["id"]})
    l = next(l for l in p.lugares.values() if l.mapa == p.mundo.id and l.tipo in AJ.lista("tipos_escondite"))
    s["escondite"] = l.id
    n = len(robot.app.voz.registro)
    assert p.fp_rescatar()
    assert p.mision and p.mision["def"]["id"] == "rescatar_familia"
    assert "cuarto" in _dicho(robot, n)                               # un hijo, siempre en un cuarto aparte
    tipos = [x["tipo"] for x in p.mision["def"]["pasos"]]
    assert tipos[:3] == ["eliminar", "eliminar", "recoger"]
    for _ in range(2):                                              # las dos oleadas
        p.j.x, p.j.y = l.x, l.y
        assert _hasta(robot, lambda: p.mision.get("generado") and p.mision.get("enemigos"), 8), _dicho(robot, n)
        for e in list(p.mision["enemigos"]):
            e.salud = 0
            e.muerto = True
        paso = p.mision["paso"]
        assert _hasta(robot, lambda: p.mision["paso"] > paso, 8), _dicho(robot, n)
    o = p.mision["objeto"]
    assert o is not None and o.rehen and o.sonido == "fp_rehen"
    assert ((o.x - l.x) ** 2 + (o.y - l.y) ** 2) ** 0.5 > 1             # en otro cuarto, a unos metros
    p.j.x, p.j.y = o.x, o.y
    robot.tecla(pygame.K_RETURN)
    assert o.recogido and "Lucía" in _dicho(robot, n)
    assert _hasta(robot, lambda: p.mision is None or p.mision["def"]["pasos"][p.mision["paso"]]["tipo"] == "ir", 5)
    if p.mision is not None:
        dest = p.lug(p.mision["def"]["pasos"][p.mision["paso"]]["lugar"])
        p.j.x, p.j.y = dest.x, dest.y
        assert _hasta(robot, lambda: p.mision is None, 10), _dicho(robot, n)
    assert p.fp()["secuestro"] is None and p.fp()["historial"][-1]["como"] == "rescate"


def test_el_rescate_no_empieza_si_estas_en_otra_cosa_o_en_otra_localidad(robot):
    p = _partida(robot)
    _pareja(p)
    s, b = _secuestro(p)
    s["escondite"] = ""
    assert not p.fp_rescatar()
    otro = next(l for l in p.lugares.values() if l.mapa != p.mundo.id)
    s["escondite"] = otro.id
    assert "ve allí" in p.fp_motivo_rescate()


# ====================================================================== protegerles antes
def test_mandar_fuera_y_no_encuentran_a_nadie(robot):
    p = _partida(robot, secuestro_hijos=True)
    pers, pid, r = _pareja(p)
    h = _hijo(p)
    a, b = _amenaza(p)
    p.fp_mandar_fuera()
    assert p.fp_fuera() and not p.pareja_en_casa() and not p.fam_contigo(h)
    assert p.fp_hijos() == []
    assert p._fp_intento() == "fuera" and p.fp()["secuestro"] is None
    afi = r["afinidad"]
    p.dia_familia_peligro()
    assert r["afinidad"] <= afi                                      # lo notan
    p.fp_traer()
    assert not p.fp_fuera() and p.fam_contigo(h)


def test_alguien_de_tu_banda_para_el_golpe_o_te_vende(robot, monkeypatch):
    p = _partida(robot)
    _pareja(p)
    p.j.banda = 2
    f = p.banda_fichas()[0]
    f["lealtad"] = 90
    a, b = _amenaza(p)
    p.fp_proteger(f)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    assert p._fp_intento() == "frustrado" and p.fp()["amenaza"] is None
    q = _partida(robot)
    _pareja(q)
    q.j.banda = 2
    g = q.banda_fichas()[0]
    g["lealtad"] = 5
    _amenaza(q)
    q.fp_proteger(g)
    assert q._fp_intento() == "secuestro"                             # te ha vendido
    assert q.fp()["guardian"] is None and q.banda_ficha(g["id"]) is None


def test_el_guardian_cobra_cada_dia(robot):
    p = _partida(robot)
    _pareja(p)
    p.j.banda = 1
    p.fp_proteger(p.banda_fichas()[0])
    d = p.j.dinero
    p.dia_familia_peligro()
    assert p.j.dinero == d - AJ.entero("proteger_euros")
    p.j.dinero = p.j.banco = 0
    p.dia_familia_peligro()
    assert p.fp()["guardian"] is None


def test_hablar_denunciar_y_adelantarte(robot, monkeypatch):
    p = _partida(robot)
    _pareja(p)
    a, b = _amenaza(p)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    d = p.j.dinero
    assert p.fp_hablar()
    assert p.fp()["amenaza"] is None and p.j.dinero == d - p.fp_hablar_euros()
    q = _partida(robot)
    _pareja(q)
    _amenaza(q)
    assert q.fp_denunciar()
    assert q.fp()["amenaza"] is None and q.fp()["policia"] > q.dia and q.fp_riesgo()[0] == 0
    w = _partida(robot)
    _pareja(w)
    _amenaza(w)
    w.j.estrellas = 0
    assert w.fp_adelantar()
    assert w.mision and w.mision["def"]["id"] == "adelantar_familia"


# ====================================================================== los hijos, la igualdad
def test_los_hijos_solo_con_la_opcion(robot):
    p = _partida(robot, secuestro_hijos=False)
    _pareja(p)
    h = _hijo(p)
    assert all(o["tipo"] == "pareja" for o in p.fp_objetivos())
    p.cfg["secuestro_hijos"] = True
    assert {"tipo": "hijo", "id": h["id"]} in p.fp_objetivos()


def test_igualdad_parejas_e_hijos_de_los_dos_sexos(robot):
    for prota in ("h", "m"):
        for gp in ("h", "m"):
            p = _partida(robot, genero=prota, secuestro_hijos=True)
            pers, pid, _ = _pareja(p, gp)
            n = len(robot.app.voz.registro)
            s, b = _secuestro(p)
            t = _dicho(robot, n)
            assert pers["nombre"] in t and "{" not in t and "[o|a]" not in t
            assert s["g"] in "hm" and s["tono"] > 0
    p = _partida(robot, secuestro_hijos=True)
    _pareja(p)
    hija = _hijo(p, "Lucía", "m")
    assert p.fp_quien_es({"tipo": "hijo", "id": hija["id"]}) == ("Lucía", "m")
    t = FP.huecos(AJ.frase("frases_secuestro_hijo"), "m", "Lucía", n="Lucía", voz="Una voz", euros=1, horas=2, pa="o")
    assert "Lucía" in t and "{" not in t
    # las voces de quien llama: de los dos sexos
    voces = {p.fp_voz_txt({"g": g}) for g in "hm"}
    assert len(voces) == 2


# ====================================================================== cuándo no pasa nada
def test_ni_en_mision_ni_en_la_carcel_ni_en_otra_epoca(robot, monkeypatch):
    p = _partida(robot)
    _pareja(p)
    assert p.fp_aqui()
    monkeypatch.setattr(p.mundo, "epoca", 1929, raising=False)
    assert not p.fp_aqui()
    monkeypatch.setattr(random, "random", lambda: 0.0)
    _enemigos(p)
    p.dia_familia_peligro()
    assert p.fp()["amenaza"] is None
    monkeypatch.undo()
    monkeypatch.setattr(type(p), "jus_preso", lambda self: True)
    assert not p.fp_aqui()


def test_en_new_calder_no_pasa_nada(robot, monkeypatch):
    p = _partida(robot)
    _pareja(p)
    nc = p.mapas["new_calder"]
    monkeypatch.setattr(p, "mundo", nc)
    assert not p.fp_aqui()


def test_nunca_dos_a_la_vez(robot, monkeypatch):
    p = _partida(robot)
    _pareja(p)
    s, b = _secuestro(p)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    p.dia_familia_peligro()
    assert p.fp()["amenaza"] is None and p.fp()["secuestro"] is s
    p.fp_vuelve("pago")
    assert p.fp()["calma"] > p.dia
    p.dia_familia_peligro()
    assert p.fp()["amenaza"] is None                                 # días de calma


def test_en_el_servidor_no_hace_nada(robot):
    p = _partida(robot)
    _pareja(p)
    p.en_servidor = True
    try:
        assert not FP.activo(p)
        p.dia_familia_peligro()
        assert p.fp()["amenaza"] is None
    finally:
        p.en_servidor = False


def test_la_huella_del_servidor_no_cambia(robot):
    from juego import enlinea
    _partida(robot)
    assert enlinea.huella_datos(robot.app.datos) == "1d0b33876ae40ff3"


def test_partida_antigua_y_guardar(robot):
    p = _partida(robot)
    _pareja(p)
    s, b = _secuestro(p)
    d = p.a_dict()
    robot.app.empezar_partida(d)
    q = robot.app.partida
    assert q.fp()["secuestro"]["euros"] == s["euros"]
    d["jugador"].pop("familia_peligro", None)
    robot.app.empezar_partida(d)
    w = robot.app.partida
    assert w.fp()["secuestro"] is None and w.fp()["historial"] == []
    w.dia_familia_peligro()


# ====================================================================== el móvil
def test_el_menu_del_movil(robot):
    p = _partida(robot)
    _pareja(p)
    from juego.menus import Opcion
    assert FP.opcion_movil(p, Opcion) is not None
    _secuestro(p)
    FP.menu(p)
    m = robot.app.pila[-1]
    textos = [o.texto if isinstance(o.texto, str) else o.texto() for o in m.opciones]
    assert any("Pagar" in t for t in textos) and any("Rescatar" in t for t in textos) and any("policía" in t for t in textos)
    robot.app.pila.pop()
    p.cfg["familia_peligro"] = "nunca"
    assert FP.opcion_movil(p, Opcion) is None


# ====================================================================== datos, editor y sonidos
def test_datos_editor_y_sonidos(robot):
    robot.nueva_partida()
    datos = json.load(open(os.path.join(rutas.base(), "data", "datos", "familia_peligro.json"), encoding="utf-8"))
    assert set(datos) >= {"familia_peligro", "avisos_familia"}
    claves = set(datos["familia_peligro"][0])
    assert set(AJ._n) <= claves and set(AJ._l) <= claves
    assert len(FP.AVISOS) >= len(FP.AVISOS_SERIE) and {a["nivel"] for a in FP.AVISOS} == {1, 2, 3}
    from editor import esquema
    for k in ("ajuste_familia_peligro", "aviso_familia"):
        assert k in esquema.ESQUEMAS, k
    campos = {c["k"] for c in esquema.ESQUEMAS["ajuste_familia_peligro"]["campos"]}
    assert set(AJ._n) <= campos and set(AJ._l) <= campos
    assert {"familia_peligro", "avisos_familia"} <= {s[0] for s in esquema.SECCIONES}
    from juego import catalogo_sonidos, sintesis
    S = {}
    sintesis._sonidos_familia_peligro(S)
    assert set(S) == set(NUEVOS)
    for s in NUEVOS:
        assert s in catalogo_sonidos.FICHAS, s
        for pack in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
            assert os.path.exists(os.path.join(rutas.base(), "data", "sonidos", pack, s + ".flac")), (pack, s)
        assert os.path.exists(os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack", s + ".flac")), s
    for av in FP.AVISOS:
        assert not av["sonido"] or av["sonido"] in S or av["sonido"] in catalogo_sonidos.FICHAS, av["id"]
    assert SONIDOS >= 761
