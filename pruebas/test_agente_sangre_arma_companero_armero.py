"""De agente y las armas de tu banda (foro, 1.8.8).

- La sangre de tu ropa ante la policía (vida_sigue.py): la de tus propias heridas, la de un aviso de servicio y la de
  quien te atacó primero se explica y no cuesta un apercibimiento ni un delito; la de otra gente, sí.
- El arma de servicio (policia_equipo.py): al entrar de servicio el armero te entrega el arma reglamentaria con su
  munición, y se devuelve al acabar el turno, también la reserva que te prestan para un arma tuya.
- Quien patrulla contigo te defiende y te ayuda a reducir a quien se resiste (patrulla_ordenes.py), sin hacer el trabajo
  por ti: deja rendido al sospechoso y le esposas tú.
- Los tuyos llevan las balas que les das y recargan del armero de la banda cuando se les acaban (arsenal_banda.py).

Se juega como una persona: el turno empieza en la comisaría, los golpes suenan, y el armero se usa desde sus menús.
"""
import random

import pytest

from juego import arsenal_banda as AR, config, opciones_dep as dep, policia_equipo as EQ, vida_sigue as VS
from juego.entidades import Persona

from pruebas.test_171_tanda5 import _hasta, _todo
from pruebas.test_190_policia_refuerzos_traslado import _turno, _robo, datos_de_serie  # noqa: F401
from ayudas.menus import cambiar_opcion


def _oidos(monkeypatch, p):
    oidos = []
    real_app, real_p = p.app.son, p.son
    monkeypatch.setattr(p.app, "son", lambda nombre, *a, **k: (oidos.append(nombre), real_app(nombre, *a, **k))[1])
    monkeypatch.setattr(p, "son", lambda nombre, *a, **k: (oidos.append(nombre), real_p(nombre, *a, **k))[1])
    return oidos


def _frase_dicha(robot, clave, aj, **huecos):
    """¿Se ha dicho alguna de las frases de `clave`? Se compara el trozo de antes del primer hueco que no se rellena."""
    todo = _todo(robot)
    for f in aj.lista(clave):
        for k, v in huecos.items():
            f = f.replace("{" + k + "}", str(v))
        if f.split("{")[0][:40] in todo:
            return True
    return False


# ---------------------------------------------------------------------- las opciones
def test_las_opciones_nuevas_con_su_ayuda(robot):
    esperadas = {"ropa_sangre": ("explica", ["explica", "siempre", "nunca"]), "policia_arma_servicio": ("reserva", ["reserva", "cargador", "no"]),
                 "policia_companero_ayuda": ("ayuda", ["ayuda", "defiende", "no"]), "arsenal_recarga": ("armero", ["armero", "callado", "no"])}
    for k, (serie, valores) in esperadas.items():
        assert config.POR_DEFECTO[k] == serie and config.OPCIONES[k] == valores and k in dep.FOTO, k
    c = cambiar_opcion(robot, "ropa_sangre", con={"ropa_olor": "realista"})
    assert c.antes == "explica" and "heridas" in c.ayuda and "apercibimiento" in c.ayuda and "servidor" in c.ayuda
    c = cambiar_opcion(robot, "policia_arma_servicio", con={"oficio_policia": True})
    assert c.antes == "reserva" and "armero" in c.ayuda and "se devuelve" in c.ayuda and "Solo jugando en solitario" in c.ayuda
    c = cambiar_opcion(robot, "policia_companero_ayuda", con={"oficio_policia": True, "policia_companero": "al_azar"})
    assert c.antes == "ayuda" and "dispara" in c.ayuda and "Intro" in c.ayuda and "Solo jugando en solitario" in c.ayuda
    c = cambiar_opcion(robot, "arsenal_recarga", con={"arsenal_banda": "municion"})
    assert c.antes == "armero" and "armero" in c.ayuda and "secundaria" in c.ayuda


# ---------------------------------------------------------------------- A. la sangre de tu ropa
def _te_pegan(p, monkeypatch, veces=4):
    """Te pegan: suena tu quejido (sin sitio, en ti) y te mancha la ropa de tu propia sangre."""
    monkeypatch.setattr(random, "random", lambda: 0.0)
    for _ in range(veces):
        p.son("dolor", vol=0.7)
    monkeypatch.undo()


def _te_ve_un_agente(p, monkeypatch):
    poli = Persona("policia", *p.mundo.punto_libre(p.j.x + 2, p.j.y))
    p.personas.append(poli)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    p._vs_t_poli = 0
    p.actualizar_vida_sigue(0.1)
    monkeypatch.undo()
    return poli


def test_de_agente_la_sangre_de_tus_heridas_se_explica_y_no_cuesta_un_apercibimiento(robot, datos_de_serie, monkeypatch):
    p = _turno(robot, ropa_olor="realista")
    _te_pegan(p, monkeypatch)
    assert p.vs_mancha_visible()["id"] == "sangre"
    ajena, origen = p.vs_sangre_explicable()
    assert ajena == 0 and origen == "propia"
    _te_ve_un_agente(p, monkeypatch)
    assert int(p.j.policia.get("apercibimientos", 0)) == 0 and p.de_servicio()
    assert _frase_dicha(robot, "frases_sangre_propia", VS.AJR)
    # con «cualquier mancha te delata», lo de antes: un apercibimiento
    p.cfg["ropa_sangre"] = "siempre"
    _te_ve_un_agente(p, monkeypatch)
    assert int(p.j.policia.get("apercibimientos", 0)) == 1


def test_de_servicio_la_sangre_de_una_detencion_se_explica(robot, datos_de_serie, monkeypatch):
    p = _turno(robot, ropa_olor="realista")
    x, y = p.pos()
    monkeypatch.setattr(random, "random", lambda: 0.0)
    for _ in range(3):
        p.son("muerte_npc", xy=(x + 1, y))                       # cae alguien a tu lado en un aviso
    monkeypatch.undo()
    assert p.vs_sangre_explicable() == (0, "servicio")
    _te_ve_un_agente(p, monkeypatch)
    assert int(p.j.policia.get("apercibimientos", 0)) == 0 and _frase_dicha(robot, "frases_sangre_servicio", VS.AJR)


def _civil_realista(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", ropa_olor="realista"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = p.t_poblar = 1e9
    p.personas = []
    return p


def test_sin_ser_agente_la_sangre_de_otro_delata_y_la_de_quien_te_ataco_no(robot, monkeypatch):
    p = _civil_realista(robot)
    x, y = p.pos()
    victima = Persona("civil", x + 1, y)
    p.personas.append(victima)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    for _ in range(3):
        p.son("muerte_npc", xy=(victima.x, victima.y))
    monkeypatch.undo()
    ajena, origen = p.vs_sangre_explicable()
    assert ajena >= VS.AJR("sangre_umbral") and origen is None
    _te_ve_un_agente(p, monkeypatch)
    assert p.j.puntos_busqueda > 0 or p.j.estrellas > 0
    # lavada la ropa, la sangre de quien te atacó primero se explica
    p.vs_lavar(False)
    p.j.puntos_busqueda, p.j.estrellas = 0, 0
    p.personas = []
    atacante = Persona("enemigo", x + 1, y)
    atacante.agresor = True
    p.personas.append(atacante)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    for _ in range(3):
        p.son("muerte_npc", xy=(atacante.x, atacante.y))
    monkeypatch.undo()
    assert p.vs_sangre_explicable() == (0, "defensa")
    _te_ve_un_agente(p, monkeypatch)
    assert p.j.puntos_busqueda == 0 and p.j.estrellas == 0 and _frase_dicha(robot, "frases_sangre_defensa", VS.AJR)


def test_con_no_te_delata_la_policia_no_se_fija(robot, monkeypatch):
    p = _civil_realista(robot, ropa_sangre="nunca")
    p.vs_manchar("sangre", 200)                                  # de otra persona: no se explica
    _te_ve_un_agente(p, monkeypatch)
    assert p.j.puntos_busqueda == 0 and p.j.estrellas == 0


# ---------------------------------------------------------------------- B. el arma de servicio
def test_al_entrar_de_servicio_te_dan_el_arma_reglamentaria_y_se_devuelve(robot, datos_de_serie):
    p = _turno(robot)
    pistola = p.j.armas.get("pistola")
    assert pistola is not None and pistola["reserva"] == EQ.AJ.entero("servicio_municion") and pistola["cargador"] == p.armas_d["pistola"]["cargador"]
    assert "pistola" in p.j.policia["dotacion"] and _frase_dicha(robot, "frases_arma_servicio", EQ.AJ)
    p.terminar_turno()
    assert "pistola" not in p.j.armas and not p.j.policia.get("dotacion")


def test_si_ya_tienes_la_tuya_te_prestan_la_reserva_y_la_devuelves(robot, datos_de_serie):
    from pruebas.test_171_tanda5 import _agente
    p = _agente(robot)
    p.j.armas["pistola"] = {"cargador": 3, "reserva": 10}
    assert p.ingresar_policia() and p.empezar_turno(p.lugares["comisaria"])
    n = EQ.AJ.entero("servicio_municion")
    assert p.j.armas["pistola"]["reserva"] == 10 + n and p.j.armas["pistola"]["cargador"] == p.armas_d["pistola"]["cargador"]
    assert _frase_dicha(robot, "frases_arma_servicio_tuya", EQ.AJ, arma="pistola nueve milímetros", balas=n)
    p.j.armas["pistola"]["reserva"] -= 5                         # gastas algo en el turno
    p.terminar_turno()
    assert "pistola" in p.j.armas and p.j.armas["pistola"]["reserva"] == 5 and not p.j.policia.get("municion_prestada")
    assert _frase_dicha(robot, "frases_municion_devuelta", EQ.AJ)


@pytest.mark.parametrize("modo,reserva", [("cargador", 0), ("no", None)])
def test_sin_reserva_o_sin_arma_de_servicio(robot, datos_de_serie, modo, reserva):
    p = _turno(robot, policia_arma_servicio=modo)
    if reserva is None:
        assert "pistola" not in p.j.armas
    else:
        assert p.j.armas["pistola"]["reserva"] == reserva and p.j.armas["pistola"]["cargador"] > 0


# ---------------------------------------------------------------------- C. quien patrulla contigo te ayuda
def _pelea(robot, p):
    """Un atracador que se te resiste, a unos pasos, y quien patrulla contigo a tu lado."""
    eq = p.sis.policia_equipo
    q = eq.companero()
    a = _robo(robot, p, n=1, plan="quieto")
    v = p.trabajo["patrulla"]
    v.x, v.y = p.mundo.punto_libre(p.j.x + 6, p.j.y + 6)          # la patrulla, aparcada al lado: no hace falta ir a por ella
    eq.dejar_de_traer()
    if q not in p.personas:
        p.personas.append(q)
    s = a["sospechosos"][0]
    s.x, s.y = p.mundo.punto_libre(p.j.x + 4, p.j.y)
    s.plan, s.estado, s.hostil = "pelea", "ataca", True
    q.x, q.y = p.mundo.punto_libre(p.j.x + 1, p.j.y)
    return q, a, s


def test_te_defiende_disparando_a_quien_te_ataca_sin_rematarle(robot, datos_de_serie, monkeypatch):
    p = _turno(robot, policia_companero="companera", policia_companero_ayuda="defiende")
    robot.frames(2)
    EQ.AJ.n.update(defiende_cada=0.2, defiende_acierto=100, defiende_dano=15)
    q, a, s = _pelea(robot, p)
    salud = s.salud
    oidos = _oidos(monkeypatch, p)
    assert _hasta(robot, lambda: getattr(s, "rendido", False), 12), (s.salud, _todo(robot)[-400:])
    assert "disparo_pistola" in oidos and s.salud < salud and not s.muerto
    assert _frase_dicha(robot, "frases_defiende", EQ.AJ, nombre=q.nombre, agresor=s.nombre)
    assert s in a["sospechosos"] and a["detenidos"] == 0                  # la detención es tuya


def test_te_ayuda_a_reducir_y_le_esposas_tu(robot, datos_de_serie):
    p = _turno(robot, policia_companero="companero")
    robot.frames(2)
    EQ.AJ.n.update(defiende_acierto=0, ayuda_forcejeo=0.3, ayuda_reduce_pct=100)
    q, a, s = _pelea(robot, p)
    assert _hasta(robot, lambda: getattr(s, "rendido", False), 8), _todo(robot)[-400:]
    assert _frase_dicha(robot, "frases_ayuda_va", EQ.AJ, nombre=q.nombre, sospechoso=s.nombre)
    assert _frase_dicha(robot, "frases_ayuda_reduce", EQ.AJ, nombre=q.nombre, sospechoso=s.nombre)
    assert s in a["sospechosos"] and a["detenidos"] == 0 and p.sis.patrulla_ordenes.t_ayuda > 0


def test_a_veces_se_le_suelta_y_espera_antes_de_volver(robot, datos_de_serie):
    p = _turno(robot, policia_companero="companera")
    robot.frames(2)
    EQ.AJ.n.update(defiende_acierto=0, ayuda_forcejeo=0.3, ayuda_reduce_pct=0, ayuda_espera=30)
    q, a, s = _pelea(robot, p)
    assert _hasta(robot, lambda: _frase_dicha(robot, "frases_ayuda_suelta", EQ.AJ, nombre=q.nombre, sospechoso=s.nombre), 8), _todo(robot)[-400:]
    assert not getattr(s, "rendido", False) and p.sis.patrulla_ordenes.t_ayuda > 20 and p.sis.patrulla_ordenes.ayuda is None


def test_con_no_solo_te_acompana(robot, datos_de_serie, monkeypatch):
    p = _turno(robot, policia_companero="companera", policia_companero_ayuda="no")
    robot.frames(2)
    EQ.AJ.n.update(defiende_cada=0.1, defiende_acierto=100, ayuda_forcejeo=0.1, ayuda_reduce_pct=100)
    q, a, s = _pelea(robot, p)
    suyos = []                                                    # solo los disparos de la compañera: el atracador también puede llevar pistola
    real = p.son
    monkeypatch.setattr(p, "son", lambda nombre, *ar, **k: (suyos.append(nombre) if nombre == "disparo_pistola" and k.get("xy") == (q.x, q.y) else None, real(nombre, *ar, **k))[1])
    robot.frames(90)
    assert not suyos and not getattr(s, "rendido", False)
    assert not _frase_dicha(robot, "frases_ayuda_va", EQ.AJ, nombre=q.nombre, sospechoso=s.nombre)


# ---------------------------------------------------------------------- D. las balas de los tuyos y el armero
def _miembro(p, arma="pistola", balas=100):
    p.j.banda, p.j.banda_nombre, p.j.territorios = 1, "Los Nuestros", ["puerto"]
    p.j.banda_gente = [{"id": 1, "n": "Marcos", "g": "h", "punteria": 5, "conduccion": 5, "nervios": 5, "lealtad": 60, "exp": 0, "rango": "soldado"}]
    f = p.banda_fichas()[0]
    p.sis.arsenal.meter(arma, 1, balas)
    texto = p.sis.arsenal.dar(f, arma, "pri")
    a = p.crear_aliado()
    a.bid, a.de_banda, a.arma, a.nombre = f["id"], True, arma, "Marcos, de Los Nuestros"
    e = p.crear_aliado()                                          # cualquiera vale de blanco
    e.x, e.y = a.x + 5, a.y
    return f, a, e, texto


def _disparos(p, a, e, tope=400):
    """Cuántos disparos hace hasta quedarse sin balas, y lo que suena entre medias."""
    n, sonidos = 0, []
    for _ in range(tope):
        dano, sonido, _ = p.sis.arsenal.ataque(a, e, 0.1)
        sonidos.append(sonido)
        if sonido == "sin_balas":
            break
        n += bool(dano)
    return n, sonidos


def test_se_llevan_sus_balas_recargan_del_armero_y_lo_dicen(robot):
    p = robot.nueva_partida()
    p.cfg["arsenal_banda"] = "municion"
    f, a, e, texto = _miembro(p, balas=100)
    lleva = p.armas_d["pistola"]["cargador"] * (1 + AR.AJ.entero("cargadores_lleva"))
    assert p.sis.arsenal.lleva(p.sis.arsenal.equipo(f["id"]), "pistola") == lleva and p.j.arsenal.municion["pistola"] == 100 - lleva
    assert str(lleva) in texto and "Lleva {b} balas".format(b=lleva) in p.sis.arsenal.equipo_txt(f)
    n, sonidos = _disparos(p, a, e)
    assert n == 100 and p.j.arsenal.municion["pistola"] == 0               # todas las balas que dejaste, no solo unas pocas
    assert "recarga" in sonidos and sonidos[-1] == "sin_balas"
    assert _frase_dicha(robot, "frases_recarga_armero", AR.AJ, n="Marcos")


def test_sin_recargar_del_armero_solo_usan_lo_que_llevan(robot):
    p = robot.nueva_partida()
    p.cfg["arsenal_banda"], p.cfg["arsenal_recarga"] = "municion", "no"
    f, a, e, _ = _miembro(p, balas=100)
    lleva = p.armas_d["pistola"]["cargador"] * (1 + AR.AJ.entero("cargadores_lleva"))
    n, _ = _disparos(p, a, e)
    assert n == lleva and p.j.arsenal.municion["pistola"] == 100 - lleva


def test_al_quitarle_el_arma_sus_balas_vuelven_al_armero(robot):
    p = robot.nueva_partida()
    p.cfg["arsenal_banda"] = "municion"
    f, a, e, _ = _miembro(p, balas=100)
    for _ in range(5):
        p.sis.arsenal.ataque(a, e, 0.1)
    assert p.sis.arsenal.quitar(f, "pri")
    assert p.j.arsenal.municion["pistola"] == 95 and p.j.arsenal.armas["pistola"] == 1


def test_una_partida_de_antes_sin_balas_apuntadas_recarga_del_armero(robot):
    p = robot.nueva_partida()
    p.cfg["arsenal_banda"] = "municion"
    f, a, e, _ = _miembro(p, balas=30)
    eq = p.sis.arsenal.equipo(f["id"])
    p.j.arsenal.municion["pistola"] += p.sis.arsenal.lleva(eq, "pistola")
    eq.pop("municion")                                            # como se guardaba antes: el equipo sin sus balas
    n, _ = _disparos(p, a, e)
    assert n == 30 and p.j.arsenal.municion["pistola"] == 0
