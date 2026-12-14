"""Issue 141 (1.8.6): alquilar un coche, una bici, un scooter o una moto de agua."""
import pygame
import pytest

from ayudas import partida, al_juego
from ayudas.menus import elegir
from juego import alquileres as AL, config


def test_la_opcion_existe():
    assert config.POR_DEFECTO["alquileres"] is True


def test_alquilar_un_coche_en_el_aeropuerto_y_lo_recogen_a_medianoche(robot):
    p = robot.nueva_partida()
    al = p.sis.alquileres
    l = p.lugares["puerto_bravo_aeropuerto"]
    assert any("coche de alquiler" in o.texto for o in al.opciones_lugar(l))
    p.j.dinero = 1000
    al.alquilar("coche")
    v = al._v
    assert v in p.vehiculos and p.j.alquiler.que == "coche" and p.j.dinero == 1000 - AL.AJ.entero("coche") - AL.AJ.entero("fianza")
    banco = p.j.banco
    al._al_dia(p.dia + 1)
    assert v not in p.vehiculos and not p.j.alquiler.que and p.j.banco == banco + AL.AJ.entero("fianza")


def test_bici_y_scooter_en_la_plaza(robot):
    p = robot.nueva_partida()
    textos = [o.texto for o in p.sis.alquileres.opciones_lugar(p.lugares["plaza_mayor"])]
    assert any("bici" in t for t in textos) and any("scooter" in t for t in textos)
    p.cfg["alquileres"] = False
    assert p.sis.alquileres.opciones_lugar(p.lugares["plaza_mayor"]) == []


@pytest.mark.parametrize("lugar", ["puerto_bravo_tren", "puerto_bravo_aeropuerto"])
@pytest.mark.parametrize(("activo", "vida", "visible"), [
    (True, None, True), (False, None, False), (True, "no", False), (True, "privado", True),
])
def test_alquilar_un_coche_desde_la_puerta(robot, lugar, activo, vida, visible):
    p = robot.nueva_partida()
    p.cfg["alquileres"] = activo
    l = p.lugares[lugar]
    p.j.x, p.j.y = l.x, l.y
    p.en_servidor = vida is not None
    if p.en_servidor:
        p.sv = {"info": {"contenido": {"sis": {"vida": vida}}}, "territorios": {"barrios": []}}
    try:
        robot.tecla(pygame.K_RETURN)
        menu = robot.app.pila[-1]
        assert menu.titulo.startswith(l.nombre)
        textos = [o.texto for o in menu.opciones]
        if l.tipo == "tren":
            assert any(t.startswith("Tren a ") for t in textos)
            assert "Trabajar de maquinista: próximas salidas" in textos
        else:
            assert any(t.startswith("Vuelo a ") for t in textos)
            assert any(t.startswith("Alquilar una avioneta:") for t in textos)
            assert any(t.startswith("Alquilar un helicóptero:") for t in textos)
        opcion = "Alquilar un coche de alquiler:"
        assert sum(t.startswith(opcion) for t in textos) == int(visible)
        if visible and not p.en_servidor:
            p.j.dinero = 1000
            elegir(robot, opcion, tecla=pygame.K_F1)
            assert "te devuelven la fianza" in robot.dicho()
            elegir(robot, opcion)
            assert p.j.alquiler.que == "coche" and p.sis.alquileres._v in p.vehiculos
            assert p.j.dinero == 1000 - AL.AJ.entero("coche") - AL.AJ.entero("fianza")
    finally:
        p.en_servidor = False
        p.sv = None


def _a_la_puerta(robot, p, l):
    """Va al sitio l (cambiando de mapa si hace falta) y pulsa Intro en la puerta, como el jugador."""
    v = p.j.veh
    if v is not None:                                           # en el mar, con el barco: se lleva el barco, parado
        v.x, v.y, v.vel = l.x, l.y, 0
        p.j.x, p.j.y = l.x, l.y
        p.lugar_act = p.lugar_cercano(7)
    else:
        if p.mundo.id != l.mapa:
            p.cambiar_mapa(l.mapa, l.x, l.y)
        p.teletransportar(l.x, l.y)
    robot.tecla(pygame.K_RETURN)
    return robot.app.pila[-1]


def _atracar(robot, p):
    """En el mar, ir al muelle del que se ha salido y atracar. Devuelve el embarcadero de tierra al que se llega."""
    muelle = next(m for m in p.lugares.values() if m.mapa == p.mundo.id and m.tipo == "muelle" and p.lug(m.get("a_lugar")))
    _a_la_puerta(robot, p, muelle)
    elegir(robot, "Atracar y desembarcar")
    return p.lug(muelle.get("a_lugar"))


def test_la_moto_de_agua_se_paga_con_fianza_queda_amarrada_y_la_recogen_a_medianoche(robot):
    """Issue 200: como los demás alquileres, el día y la fianza; al atracar queda amarrada en el muelle, se vuelve a zarpar
    con ella sin pagar y a medianoche la recogen y te devuelven la fianza."""
    p = partida(robot, dinero=1000)
    st = p.j.alquiler
    emb = p.lugares["emb_puerto"]
    _a_la_puerta(robot, p, emb)
    elegir(robot, "Alquilar una moto de agua", tecla=pygame.K_F1)
    assert "te devuelven la fianza" in robot.dicho()
    elegir(robot, "Alquilar una moto de agua: 45 euros el día, más 200 euros de fianza")
    v = p.j.veh
    assert p.mundo.tipo == "mar" and v is not None and v.modelo["id"] == "moto_agua"
    assert p.j.dinero == 1000 - AL.AJ.entero("moto_agua") - AL.AJ.entero("fianza")
    assert st.que == "moto_agua" and "medianoche" in robot.dicho()

    destino = _atracar(robot, p)
    assert p.j.veh is None and v not in p.vehiculos and p.mundo.id == destino.mapa
    assert st.que == "moto_agua" and st.en == destino.id and "queda amarrada" in robot.dicho()

    textos = [o.texto for o in _a_la_puerta(robot, p, destino).opciones]
    assert "Zarpar con la moto de agua de alquiler" in textos and not any(t.startswith("Alquilar una moto de agua") for t in textos)
    dinero = p.j.dinero
    elegir(robot, "Zarpar con la moto de agua de alquiler")
    assert p.mundo.tipo == "mar" and p.j.veh is not None and p.j.dinero == dinero and st.en == ""

    banco = p.j.banco
    p.dia += 1                                                  # la medianoche te pilla en el mar: la recogen al atracar
    p.sis.alquileres._al_dia(p.dia)
    assert st.que == "moto_agua" and p.j.banco == banco
    _atracar(robot, p)
    assert not st.que and not st.en and p.j.banco == banco + AL.AJ.entero("fianza")


def test_amarrada_la_recogen_a_medianoche_y_en_otro_muelle_se_dice_donde_esta(robot):
    p = partida(robot, dinero=1000)
    st = p.j.alquiler
    _a_la_puerta(robot, p, p.lugares["emb_puerto"])
    elegir(robot, "Alquilar una moto de agua")
    destino = _atracar(robot, p)
    otro = next(e for e in p.lugares.values() if e.tipo == "embarcadero" and e.id != destino.id and e.mapa == destino.mapa and p.lug(e.get("a_lugar")))
    textos = [o.texto for o in _a_la_puerta(robot, p, otro).opciones]
    assert any(t.startswith("La moto de agua de alquiler está amarrada en") for t in textos), textos
    assert not any(t.startswith(("Alquilar una moto de agua", "Zarpar con la moto")) for t in textos)
    al_juego(robot)
    _a_la_puerta(robot, p, p.lugares["puerto_bravo_tren"])
    elegir(robot, "Alquilar un coche de alquiler")
    assert "Ya tienes algo alquilado" in robot.dicho() and st.que == "moto_agua"
    banco = p.j.banco
    p.sis.alquileres._al_dia(p.dia + 1)
    assert not st.que and not st.en and p.j.banco == banco + AL.AJ.entero("fianza")
    assert "Te devuelven la fianza" in robot.dicho()


def test_una_partida_de_antes_lee_el_alquiler_sin_amarre():
    from juego.estado_evolucion import EstadoAlquiler
    e = EstadoAlquiler()
    e.de_dict({"al_que": "bici", "al_nombre": "una bici de alquiler", "al_dia": 3})
    assert (e.que, e.dia, e.en) == ("bici", 3, "")
