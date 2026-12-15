"""Encargos para tu banda y el cobro de protección con consecuencias (lo que propuso un jugador en el foro).

Se juega por los menús del móvil, como una persona: Territorios, Tu banda, Encargos; y Territorios, El precio de la
protección. Las tiradas se fijan con un azar propio del subsistema."""
import random

from ayudas import al_juego, elegir, partida, texto
from ayudas.menus import cambiar_opcion
from juego import banda_encargos as BE, proteccion_barrios as PB, proteccion_vecinos as PV
from juego.combate import UMBRAL
from juego.entidades import Jugador


class Siempre(random.Random):
    """Un azar cuyas tiradas de random() dan siempre lo mismo: 0.0 hace que pase todo lo que puede pasar; 0.999, nada."""

    def __init__(self, valor):
        super().__init__(7)
        self.valor = valor

    def random(self):
        return self.valor


def _banda(p):
    p.j.territorios = [b["id"] for b in p.mundo.barrios[:2]]
    p.j.banda, p.j.banda_nombre = 4, "Los Nuestros"
    p.j.reputacion = 50
    p.j.dinero = 100000
    p.j.banda_gente = [{"id": k + 1, "n": n, "g": g, "punteria": 60, "conduccion": 60, "nervios": 60, "lealtad": 60, "exp": 0, "rango": "soldado"}
                       for k, (n, g) in enumerate([("Marta", "m"), ("Rafa", "h"), ("Lucía", "m"), ("Tomás", "h")])]
    return p


def _a_tu_banda(robot):
    from juego import menus_extra
    menus_extra.territorios(robot.p)
    elegir(robot, "Tu banda")


def _al_encargo(robot, encargo, quien):
    """Tu banda, Encargos, Mandar a alguien, el encargo y la persona, con Intro."""
    _a_tu_banda(robot)
    elegir(robot, "Encargos")
    assert robot.app.pila[-1].titulo == "Encargos de tu banda"
    elegir(robot, "Mandar a alguien a un encargo")
    elegir(robot, encargo)
    m = robot.app.pila[-1]
    assert all(o.ayuda for o in m.opciones), "cada opción tiene su ayuda con F1"
    elegir(robot, quien)


def _pasa(robot, horas):
    p = robot.p
    p.reloj = min(1430.0, p.reloj + horas * 60)                  # sin pasar la medianoche
    robot.frames(3)


def test_las_opciones_estan_en_el_menu_con_su_ayuda(robot):
    partida(robot)
    for clave in ("banda_encargos", "encargos_riesgo", "encargos_celos"):
        r = cambiar_opcion(robot, clave, con={"banda_encargos": True})
        assert r.ayuda and "Tu banda" in r.seccion
    for clave in ("proteccion_ayuda", "proteccion_prensa"):
        r = cambiar_opcion(robot, clave, con={"precio_proteccion": True, "proteccion_consecuencias": "normales"})
        assert r.ayuda


def test_mandar_a_un_encargo_por_los_menus_y_volver_con_el_dinero(robot):
    p = _banda(partida(robot))
    p.reloj = 8 * 60
    marta = p.banda_ficha(1)
    marta["tarea"] = "vigilar:" + p.j.territorios[0]
    _al_encargo(robot, "Un trabajo de fachada", "Marta")
    assert "Marta" in robot.dicho() and "a un trabajo de fachada. " in robot.dicho()
    assert robot.app.pila[-1].titulo == "Encargos de tu banda"           # vuelve al menú de encargos, con Marta fuera
    assert any(texto(o).startswith(marta["n"] + ": un trabajo de fachada. Vuelve hacia las 14:00") for o in robot.app.pila[-1].opciones)
    assert p.tarea_txt(marta).startswith("Fuera, de encargo")
    al_juego(robot)
    caja, negro = p.bp()["caja"], p.negro() if hasattr(p, "negro") else None
    p.sis.banda_encargos.azar = Siempre(0.0)                     # sale bien
    _pasa(robot, 3)
    assert p.sis.banda_encargos.fuera(), "aún no ha vuelto"
    _pasa(robot, 4)
    assert not p.sis.banda_encargos.fuera()
    assert marta["n"] + " vuelve de un trabajo de fachada con" in robot.dicho()
    assert p.bp()["caja"] > caja and p.sis.banda_encargos.exp(marta) == 1
    assert marta["tarea"] == "vigilar:" + p.j.territorios[0], "al volver sigue con lo que hacía"
    if negro is not None:
        assert p.negro() == negro, "el dinero de un trabajo de fachada es limpio"


def test_un_novato_en_un_trabajo_dificil_cae_y_te_delata(robot):
    p = _banda(partida(robot))
    p.reloj = 6 * 60
    rafa = p.banda_ficha(2)
    rafa["lealtad"] = 10
    veterana = p.banda_ficha(1)
    p.j.banda_encargos.exp["1"] = 30
    e = BE.encargo("furgon")
    assert p.sis.banda_encargos.probabilidad(rafa, e) < p.sis.banda_encargos.probabilidad(veterana, e)
    _al_encargo(robot, "Asaltar un furgón de recaudación", "Rafa")
    assert "Rafa" in robot.dicho() and "a asaltar un furgón de recaudación. " in robot.dicho()
    al_juego(robot)
    p.sis.banda_encargos.azar = Siempre(0.0)
    p.sis.banda_encargos.azar.random = iter([0.99, 0.0, 0.0] + [0.5] * 20).__next__     # falla, le detienen y canta
    antes = len(p.j.antecedentes)
    _pasa(robot, 13)
    dicho = robot.dicho()
    assert "Rafa" in dicho and ("ha dado tu nombre" in dicho or "ha cantado" in dicho)
    assert p.j.puntos_busqueda >= UMBRAL[2]
    assert len(p.j.antecedentes) == antes + 1 or not p.cfg["antecedentes"]
    assert rafa.get("detenido") and p.sis.banda_encargos.exp(rafa) == BE.AJ.entero("exp_fallo")


def test_robar_a_una_banda_rival_con_el_chivatazo_de_los_vecinos(robot):
    p = _banda(partida(robot))
    p.reloj = 6 * 60
    from juego import gente
    rival = next(b for b in gente.nombres_bandas() if b != p.j.banda_nombre)
    lucia = p.banda_ficha(3)
    e = BE.encargo("rival")
    sin = p.sis.banda_encargos.probabilidad(lucia, e, rival)
    p.j.proteccion_vecinos.chivatazo[rival] = p.dia + 2
    con = p.sis.banda_encargos.probabilidad(lucia, e, rival)
    assert con == min(BE.AJ("prob_max"), sin + BE.AJ.entero("chivatazo_pct"))
    _a_tu_banda(robot)
    elegir(robot, "Encargos")
    elegir(robot, "Mandar a alguien a un encargo")
    elegir(robot, "Robar a una banda rival")
    assert robot.app.pila[-1].titulo == "¿A qué banda?"
    elegir(robot, rival + ": tienes un chivatazo")
    elegir(robot, "Lucía")
    assert "Lucía" in robot.dicho() and "a robar a los de " + rival in robot.dicho()
    al_juego(robot)
    p.sis.banda_encargos.azar = Siempre(0.0)
    rep = int(p.j.rep_bandas.get(rival, 0))
    _pasa(robot, 9)
    assert "Lucía" in robot.dicho() and rival in robot.dicho()
    assert int(p.j.rep_bandas[rival]) == rep - BE.AJ.entero("rival_rep")


def test_si_mandas_siempre_a_los_mismos_los_demas_se_sienten_desplazados(robot):
    p = _banda(partida(robot))
    be = p.sis.banda_encargos
    be.azar = Siempre(0.999)                                     # nada de quejas en voz alta: solo cuenta la lealtad
    marta, rafa, lucia, tomas = (p.banda_ficha(k) for k in (1, 2, 3, 4))
    e = BE.encargo("recado")
    antes = be.probabilidad(marta, e)
    for _ in range(4):
        ok, _t = be.mandar(marta, e)
        assert ok
        be.volver(be.fuera()[0], azar=Siempre(0.0))
        be.j.banda_encargos.fuera.clear()
    assert be.probabilidad(marta, e) < antes + BE.AJ("exp_bono") * 4, "quien sale siempre se cansa"
    lealtades = [f["lealtad"] for f in (rafa, lucia, tomas)]
    p.dia += 1
    be._al_dia(p.dia)
    assert [f["lealtad"] for f in (rafa, lucia, tomas)] == [x - BE.AJ.entero("desplazado_lealtad") for x in lealtades]
    assert be.desplazado(rafa) and not be.desplazado(marta)
    assert "Se sienten desplazados" in be.reparto_txt()
    # con la opción apagada, a nadie le importa
    p.cfg["encargos_celos"] = False
    be._al_dia(p.dia)
    assert not be.desplazado(rafa)


def test_una_partida_antigua_sin_encargos_carga_y_se_arregla(robot):
    j = Jugador()
    d = j.a_dict()
    for k in j.banda_encargos.claves() + j.proteccion_vecinos.claves():
        d.pop(k)
    otro = Jugador()
    otro.de_dict(d)
    assert otro.banda_encargos.fuera == [] and otro.proteccion_vecinos.chivatazo == {}
    p = _banda(partida(robot))
    p.banda_ficha(4)["tarea"] = "encargo:furgon"                # alguien fuera sin su encargo apuntado
    p.sis.banda_encargos._al_dia(p.dia)
    assert p.banda_ficha(4)["tarea"] == ""


def test_sin_cobrar_en_un_barrio_te_ayuda_y_la_banda_se_desanima(robot):
    p = _banda(partida(robot, precio_proteccion=True, proteccion_consecuencias="normales"))
    bid = p.mundo.barrio(*p.pos())["id"]                         # el barrio donde estás
    p.j.territorios = [bid]
    rafa = p.banda_ficha(2)
    rafa["tarea"] = "proteccion:" + bid
    from juego import menus_extra
    menus_extra.territorios(p)
    elegir(robot, "El precio de la protección")
    elegir(robot, p.mundo.barrio(*p.pos())["nombre"])
    elegir(robot, "Sin cobrar")
    assert p.prot_tributo(bid) == 0 and p.prot_nivel(bid)["id"] == "nada"
    al_juego(robot)
    # a medianoche, quien cobraba allí pasa a vigilarlo
    avisos = []
    p._bp_tareas_del_dia(avisos)
    assert rafa["tarea"] == "vigilar:" + bid and any("ya no paga protección" in t for t in avisos)
    lealtades = [f["lealtad"] for f in p.banda_fichas()]
    p.dia_proteccion(azar=Siempre(0.0))                          # todo lo que puede pasar, pasa
    assert all(f["lealtad"] < l for f, l in zip(p.banda_fichas(), lealtades)), "a los tuyos no les llega nada"
    st = p.j.proteccion_vecinos
    assert st.ayudas == 1 and (st.avisado > 0 or st.chivatazo or p.j.banda_viva.vigilados)
    assert not st.prensa, "sin cobrar, nadie habla con la prensa"
    # te buscan y vas a pie por el barrio: un vecino te esconde
    PV.AJ.n["esconde_pct"] = 100
    p.j.puntos_busqueda, p.j.estrellas = float(UMBRAL[1]), 2
    p.sis.proteccion_vecinos.azar = Siempre(0.0)
    robot.frames(5)
    assert p.j.estrellas == 1 and any(w in robot.dicho() for w in ("portal", "persiana"))


def test_cobrar_caro_sale_en_la_prensa_y_el_barrio_vende_menos(robot):
    p = _banda(partida(robot, precio_proteccion=True, proteccion_consecuencias="normales"))
    bid = p.j.territorios[0]
    pv = p.sis.proteccion_vecinos
    p.prot_poner(bid, "abusiva")
    antes, fama = p.prot_tributo(bid), p.j.reputacion
    t = pv.al_dia_barrio(bid, "El barrio", PB.nivel("abusiva"), 1.0, Siempre(0.0))
    assert any("periódico" in x or "prensa" in x for x in t)
    assert p.j.reputacion == fama - PV.AJ("prensa_rep")
    assert p.prot_tributo(bid) < antes and "la prensa habla" in p.prot_estado_txt(bid)
    # con contratos voluntarios, nadie habla con la prensa
    p.j.proteccion_vecinos.prensa.clear()
    pv.al_dia_barrio(bid, "El barrio", PB.nivel("voluntaria"), 1.0, Siempre(0.0))
    assert not p.j.proteccion_vecinos.prensa
    # y con la opción apagada, tampoco cobrando caro
    p.cfg["proteccion_prensa"] = False
    assert not [x for x in pv.al_dia_barrio(bid, "El barrio", PB.nivel("abusiva"), 1.0, Siempre(0.0)) if "prensa" in x or "periódico" in x]


def test_los_encargos_apagados_no_salen_y_quien_estaba_fuera_vuelve(robot):
    p = _banda(partida(robot))
    be = p.sis.banda_encargos
    ok, _t = be.mandar(p.banda_ficha(1), BE.encargo("recado"))
    assert ok and p.banda_ficha(1)["tarea"] == "encargo:recado"
    p.cfg["banda_encargos"] = False
    _a_tu_banda(robot)
    assert not any(texto(o).startswith("Encargos") for o in robot.app.pila[-1].opciones)
    al_juego(robot)
    robot.frames(2)
    assert not be.fuera() and p.banda_ficha(1)["tarea"] == ""
