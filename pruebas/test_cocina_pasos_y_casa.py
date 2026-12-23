"""Cocinar por pasos (cocina_pasos.py), limpiar la casa (casa_limpia.py) y los sitios que no te dejan entrar con mala pinta
(puerta_sucio.py): las tres, apagadas de serie."""
import random

import pygame
import pytest

from juego import casa_limpia, cocina_pasos as CP, compra as C, config, menus_cocina as MC, menus_juego
from juego.menus import Menu
from pruebas.ayudas import al_juego, elegir, partida, texto
from pruebas.ayudas.menus import cambiar_opcion


def _cocina(robot, modo, fuego="freir"):
    p = partida(robot, cocina_pasos=modo)
    casa = p.lugares["casa_abuela"]
    if casa.id not in p.j.propiedades:
        p.j.propiedades.append(casa.id)
    r = next(x for x in C.recetas(p) if x.get("fuego", "hervir") == fuego)
    _llenar(p, casa, r)
    return p, casa, r


def _llenar(p, casa, r):
    p.despensa(casa)[:] = [{"id": i, "n": 3, "cad": p.dia + 9} for i in set(r["ingredientes"])]


def _hacer(robot, pantalla, sal=None, fuego=None, espera=0.0):
    """Los pasos con las teclas de verdad. sal y fuego: lo que se pone (None, lo que pide); espera: cuánto tarda en sacarlo."""
    for _ in range(CP.AJ.entero("cortes")):
        robot.tecla(pygame.K_RETURN)
    if pantalla.paso() == "fuego":
        for _ in range((fuego or pantalla.pide_fuego) - 1):
            robot.tecla(pygame.K_RIGHT)
        robot.tecla(pygame.K_RETURN)
    for _ in range(pantalla.pide_sal if sal is None else sal):
        robot.tecla(pygame.K_SPACE)
    robot.tecla(pygame.K_RETURN)
    if pantalla.paso() == "punto":
        pantalla.actualizar(pantalla.listo_en - pantalla.t + 0.01)
        if espera:
            pantalla.actualizar(espera)
        if not pantalla.hecho:
            robot.tecla(pygame.K_RETURN)


def _abrir(robot, p, casa, r):
    MC.menu_recetas(p, casa)
    elegir(robot, r["nombre"])
    return robot.app.pila[-1]


def test_de_serie_se_cocina_como_siempre(robot):
    assert config.POR_DEFECTO["cocina_pasos"] == "no" and config.POR_DEFECTO["limpiar_casa"] == "no" and config.POR_DEFECTO["puerta_sucio"] == "no"
    p, casa, r = _cocina(robot, "no")
    assert isinstance(_abrir(robot, p, casa, r), MC.Cocinando)


@pytest.mark.parametrize("fuego", ["freir", "hervir", "no"])
def test_completo_bien_hecho_sale_de_categoria(robot, fuego):
    p, casa, r = _cocina(robot, "completo", fuego)
    s = _abrir(robot, p, casa, r)
    assert isinstance(s, CP.CocinaPasos)
    _hacer(robot, s)
    assert s.hecho and s.mano() == 1 and p.j.stats["platos_cocinados"] == 1 and p.j.stats.get("platos_especiales") == 1
    assert f"Pasos bien hechos: {len(s.pasos)} de {len(s.pasos)}" in robot.dicho()
    assert all(x["n"] == 3 - r["ingredientes"].count(x["id"]) for x in p.despensa(casa) if "id" in x)


def test_completo_con_un_fallo_sale_normal_y_si_te_despistas_quemado(robot):
    p, casa, r = _cocina(robot, "completo")
    s = _abrir(robot, p, casa, r)
    _hacer(robot, s, sal=0)
    assert s.mano() == 0 and "Soso" in robot.dicho() and not p.j.stats.get("platos_especiales")
    al_juego(robot)
    _llenar(p, casa, r)
    s = _abrir(robot, p, casa, r)
    _hacer(robot, s, espera=60)
    assert s.mano() == -1 and "algo quemado" in "".join(x.get("nombre", "") for x in p.despensa(casa)) and "Huele a quemado" in robot.dicho()


def test_completo_tiene_tiempo_y_el_de_accesibilidad_lo_estira(robot):
    p, casa, r = _cocina(robot, "completo")
    s = _abrir(robot, p, casa, r)
    s.actualizar(CP.AJ("segundos_cortar") + 0.1)
    assert s.fallos == 1 and s.paso() == "fuego"
    al_juego(robot)
    p.cfg["tiempo_extra"] = 200
    s = _abrir(robot, p, casa, r)
    s.actualizar(CP.AJ("segundos_cortar") + 0.1)
    assert s.fallos == 0 and s.paso() == "cortar"


def test_sencillo_no_tiene_prisa_ni_quema(robot):
    p, casa, r = _cocina(robot, "sencillo")
    s = _abrir(robot, p, casa, r)
    s.actualizar(300)
    assert s.paso() == "cortar" and not s.fallos
    _hacer(robot, s, espera=300)
    assert s.hecho and s.mano() is None and p.j.stats["platos_cocinados"] == 1 and "Pasos bien hechos" not in robot.dicho()


def test_sencillo_sacarlo_antes_solo_avisa_y_completo_cuenta(robot):
    p, casa, r = _cocina(robot, "sencillo")
    s = CP.CocinaPasos(p, casa, r, random.Random(1))
    robot.app.abrir(s)
    s.k, s.listo_en, s.t = s.pasos.index("punto"), 5.0, 1.0
    robot.tecla(pygame.K_RETURN)
    assert not s.hecho and "Todavía le falta" in robot.dicho()
    s.con_tiempo = True
    robot.tecla(pygame.K_RETURN)
    assert s.hecho and s.fallos == 1


def test_escape_lo_deja_sin_gastar_nada_y_f1_repite_el_paso(robot):
    p, casa, r = _cocina(robot, "completo")
    antes = [dict(x) for x in p.despensa(casa)]
    s = _abrir(robot, p, casa, r)
    for _ in range(CP.AJ.entero("cortes")):
        robot.tecla(pygame.K_RETURN)
    assert "La receta pide" not in robot.dicho()
    robot.tecla(pygame.K_F1)
    assert "La receta pide fuego fuerte" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    assert s not in robot.app.pila and p.despensa(casa) == antes and "No has gastado nada" in robot.dicho()


# ====================================================================== limpiar la casa
def _mia(p, ident="casa_abuela"):
    if ident not in p.j.propiedades:
        p.j.propiedades.append(ident)
    return p.lugares[ident]


def _dias(p, n):
    for _ in range(n):
        p.dia += 1
        p.eventos.emitir("dia_nuevo", dia=p.dia)


def test_sin_la_opcion_la_casa_no_se_ensucia(robot):
    p = partida(robot)
    casa = _mia(p)
    _dias(p, 10)
    assert p.sis.casa_limpia.media(casa.id) == 0 and p.sis.casa_limpia.opciones_casa(casa) == []


@pytest.mark.parametrize("genero", ["h", "m"])
def test_se_ensucia_se_limpia_por_tareas_y_toda(robot, genero):
    p = partida(robot, limpiar_casa="realista", dinero=1000)
    p.j.genero = genero
    casa = _mia(p)
    cl = p.sis.casa_limpia
    p.j.x, p.j.y = casa.x, casa.y
    for _ in range(9):
        cl.al_llegar(casa)
        _dias(p, 1)
    p.j.animo = 50
    menus_juego.lugar(p, casa)
    assert any(f.split(".")[0] in robot.dicho() for f in casa_limpia.AJ.lista("frases_sucia")) and p.j.animo == 49
    elegir(robot, "Limpiar la casa: hecho un desastre")
    hora, dia = p.reloj, p.dia
    elegir(robot, "Barrer el suelo")
    assert cl.suciedad(casa.id, cl.tareas()[0]) == 0 and cl.media(casa.id) > 0
    assert (p.dia - dia) * 1440 + p.reloj - hora == pytest.approx(20, abs=1)
    m = robot.app.pila[-1]
    assert texto(m.opciones[0]).startswith("Barrer el suelo: reluciente, 0 por ciento")
    antes = p.j.animo
    elegir(robot, "Limpiarlo todo")
    assert cl.media(casa.id) == 0 and p.j.animo == antes + 2
    ahora = p.j.animo
    p.j.tiendas_casa.casas[casa.id] = {"barrer": 100.0}
    cl.limpiar(casa, cl.tareas())
    assert p.j.animo == ahora                                    # el ánimo, una vez al día: no se repite ensuciando y limpiando
    assert "[" not in robot.dicho()[-800:]
    al_juego(robot)


def test_la_casa_cerrada_solo_coge_polvo_y_suave_es_la_mitad(robot):
    p = partida(robot, limpiar_casa="realista")
    casa = _mia(p)
    _dias(p, 3)
    assert set(p.j.tiendas_casa.casas[casa.id]) == {"polvo"}
    realista = p.j.tiendas_casa.casas[casa.id]["polvo"]
    p.j.tiendas_casa.casas.clear()
    p.cfg["limpiar_casa"] = "suave"
    _dias(p, 3)
    assert p.j.tiendas_casa.casas[casa.id]["polvo"] == pytest.approx(realista / 2)


def test_la_empresa_de_limpieza_cobra_y_no_sube_el_animo(robot):
    p = partida(robot, limpiar_casa="suave", dinero=0)
    casa = _mia(p)
    cl = p.sis.casa_limpia
    p.j.tiendas_casa.casas[casa.id] = {t["id"]: 80.0 for t in cl.tareas()}
    precio = cl.precio_servicio(casa.id)
    assert precio > 25 and cl.servicio(casa) == "" and cl.media(casa.id) == 80
    p.j.dinero, animo = precio, p.j.animo
    assert cl.servicio(casa) and p.j.dinero == 0 and cl.media(casa.id) == 0 and p.j.animo == animo


def test_la_pareja_se_queja_solo_con_realista(robot):
    p = partida(robot, limpiar_casa="suave")
    casa = _mia(p)
    cl = p.sis.casa_limpia
    pers = p.datos["social"][0] if p.datos.get("social") else None
    p.j.convive, p.j.convive_casa = "x", casa.id
    p.conviviente = lambda: pers or {"nombre": "Rosa"}
    puntos = []
    p.sumar_afinidad = lambda pid, n: puntos.append(n)
    p.j.tiendas_casa.casas[casa.id] = {t["id"]: 90.0 for t in cl.tareas()}
    cl._al_dia()
    assert puntos == []
    p.cfg["limpiar_casa"] = "realista"
    cl._al_dia()
    assert puntos == [-1] and "se queja" in robot.dicho()


# ====================================================================== con mala pinta no entras
def _sucio(p):
    p.mv()["ropa"][p.j.ropa] = {"m": {"barro": 90.0}, "g": 0.0}


@pytest.mark.parametrize("genero", ["h", "m"])
def test_con_una_mancha_no_entras_en_el_restaurante_caro_y_cambiandote_si(robot, genero):
    p = partida(robot, puerta_sucio="suave")
    p.j.genero = genero
    caro = p.lugares["restaurante"]
    _sucio(p)
    menus_juego.lugar(p, caro)
    assert robot.app.pila[-1] is p and "manchada de" in robot.dicho() and "Lávala" in robot.dicho()
    p.mv()["ropa"][p.j.ropa]["m"] = {}
    menus_juego.lugar(p, caro)
    assert isinstance(robot.app.pila[-1], Menu)


def test_de_serie_y_donde_te_aseas_se_entra_siempre(robot):
    p = partida(robot)
    _sucio(p)
    assert p.portero_no_deja(p.lugares["restaurante"]) == ""     # apagada de serie
    p.cfg["puerta_sucio"] = "realista"
    assert p.portero_no_deja(p.lugares["restaurante"])
    for l in p.lugares.values():
        if l.tipo in ("ropa", "hotel", "gimnasio", "hospital", "casa", "tienda") or l.id == "lavanderia":
            assert p.portero_no_deja(l) == "", l.id
    p.mision = {"def": {}}
    assert p.portero_no_deja(p.lugares["restaurante"]) == ""     # en una misión no estorba
    p.mision = None
    p.trabajo = {"tipo": "taxi"}
    assert p.portero_no_deja(p.lugares["restaurante"]) == ""
    p.trabajo = None


def test_realista_mira_en_mas_sitios_y_la_ropa_gastada(robot):
    p = partida(robot, puerta_sucio="suave")
    con = p.lugares["concesionario"]
    p.mv()["ropa"][p.j.ropa] = {"m": {}, "g": 90.0}
    assert p.portero_no_deja(con) == "" and p.portero_no_deja(p.lugares["restaurante"]) == ""
    p.cfg["puerta_sucio"] = "realista"
    assert "gastada" in p.portero_no_deja(con) and p.portero_no_deja(p.lugares["restaurante"])
    p.cfg["ropa_olor"] = "no"                                    # sin ropa que se gaste, nadie mira
    assert p.portero_no_deja(con) == ""


def test_las_opciones_se_cambian_y_dicen_que_vienen_apagadas(robot):
    for clave in ("cocina_pasos", "limpiar_casa", "puerta_sucio"):
        c = cambiar_opcion(robot, clave)
        assert c.antes == "no" and "que es lo de serie" in c.ayuda, clave
