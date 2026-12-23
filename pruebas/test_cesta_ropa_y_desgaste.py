"""La cesta de las tiendas de ropa (cesta_ropa.py) y el tanto por ciento de desgaste de la ropa y el calzado (ropa_usada.py),
jugados con el teclado, con protagonista mujer y hombre."""
import pygame
import pytest

from juego import entidades, menus_juego, ropa_usada, vestuario, vida_sigue as VS
from pruebas.ayudas import al_juego, elegir, partida, texto
from pruebas.ayudas.menus import cambiar_opcion


def _en_tienda(robot, dinero=5000, **opciones):
    p = partida(robot, dinero=dinero, **opciones)
    l = p.lugares["ropa_pb"]
    p.j.x, p.j.y = l.x, l.y
    menus_juego.lugar(p, l)
    return p


def _titulos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def _nueva(robot, k=0):
    """Pone el cursor en la cosa k de la lista que no es tuya. Devuelve (nombre, precio)."""
    m = robot.app.pila[-1]
    ks = [i for i, o in enumerate(m.opciones) if " euros" in texto(o) and o.ajuste and "tuyo" not in texto(o) and "puesto" not in texto(o) and "En la cesta" not in texto(o)]
    m.i = ks[k]
    nombre, resto = texto(m.opciones[m.i]).split(": ", 1)
    return nombre, int(resto.split(" euros")[0])


@pytest.mark.parametrize("genero", ["h", "m"])
def test_varias_cosas_a_la_cesta_y_se_paga_una_vez(robot, genero):
    p = _en_tienda(robot)
    p.j.genero = genero
    elegir(robot, "Ropa de calle")
    a, pa = _nueva(robot)
    robot.tecla(pygame.K_RIGHT)
    assert "a la cesta" in robot.dicho()[-200:] and p.j.dinero == 5000
    b, pb = _nueva(robot)
    robot.tecla(pygame.K_RIGHT)
    robot.tecla(pygame.K_RIGHT)                                  # la misma otra vez: solo cabe una
    assert len(p.sis.cesta_ropa.cosas) == 2 and "Ya la llevas" in robot.dicho()[-200:]
    robot.tecla(pygame.K_ESCAPE)
    elegir(robot, "Calzado")
    c, pc = _nueva(robot)
    robot.tecla(pygame.K_RIGHT)
    total = pa + pb + pc
    robot.tecla(pygame.K_ESCAPE)
    m = elegir(robot, "Tu cesta: 3 cosas")
    assert f"{total} euros" in texto(m.opciones[m.i])
    elegir(robot, a)                                             # Intro sobre una la quita
    assert len(p.sis.cesta_ropa.cosas) == 2
    elegir(robot, "Pagar todo y ponértelo")
    assert p.j.dinero == 5000 - pb - pc
    assert vestuario.es_tuyo(p, "prenda", b) and vestuario.es_tuyo(p, "calzado", c) and not vestuario.es_tuyo(p, "prenda", a)
    assert p.j.ropa == b.lower() and p.j.calzado == c.lower() and not p.sis.cesta_ropa.cosas
    assert "[" not in robot.dicho()[-600:]
    al_juego(robot)


def test_sin_dinero_no_se_paga_y_vaciar_no_cobra(robot):
    p = _en_tienda(robot, dinero=1)
    antes = p.j.ropa
    elegir(robot, "Ropa de calle")
    nombre, _ = _nueva(robot)
    robot.tecla(pygame.K_RIGHT)
    elegir(robot, "Tu cesta: 1 cosa")
    elegir(robot, "Pagar todo y guardarlo")
    assert p.j.dinero == 1 and len(p.sis.cesta_ropa.cosas) == 1 and not vestuario.es_tuyo(p, "prenda", nombre) and p.j.ropa == antes
    elegir(robot, "Vaciar la cesta")
    assert not p.sis.cesta_ropa.cosas and p.j.dinero == 1


def test_guardarlo_no_te_cambia_de_ropa(robot):
    p = _en_tienda(robot)
    antes = p.j.ropa
    elegir(robot, "Ropa de calle")
    nombre, precio = _nueva(robot)
    robot.tecla(pygame.K_RIGHT)
    elegir(robot, "Tu cesta: 1 cosa")
    elegir(robot, "Pagar todo y guardarlo")
    assert p.j.ropa == antes and vestuario.es_tuyo(p, "prenda", nombre) and p.j.dinero == 5000 - precio


def test_al_salir_con_la_cesta_llena_pregunta(robot):
    p = _en_tienda(robot)
    tienda = robot.app.pila[-1]
    elegir(robot, "Ropa de calle")
    _nueva(robot)
    robot.tecla(pygame.K_RIGHT)
    robot.tecla(pygame.K_ESCAPE)
    robot.tecla(pygame.K_ESCAPE)
    assert tienda in robot.app.pila and "Vas a salir con cosas en la cesta" in robot.app.pila[-1].titulo
    elegir(robot, "Seguir comprando")
    assert robot.app.pila[-1] is tienda and len(p.sis.cesta_ropa.cosas) == 1
    elegir(robot, "Volver")                                      # la opción de volver pregunta igual que Escape
    elegir(robot, "Dejar la cesta y salir")
    assert robot.app.pila[-1] is p and p.j.dinero == 5000 and not p.sis.cesta_ropa.cosas


def test_intro_compra_al_momento_o_echa_a_la_cesta_segun_la_opcion(robot):
    p = _en_tienda(robot)
    elegir(robot, "Ropa de calle")
    nombre, precio = _nueva(robot)
    robot.tecla(pygame.K_RETURN)
    assert p.j.dinero == 5000 - precio and p.j.ropa == nombre.lower() and not p.sis.cesta_ropa.cosas
    al_juego(robot)
    p.cfg["cesta_ropa"] = "siempre"
    menus_juego.lugar(p, p.lugares["ropa_pb"])
    elegir(robot, "Ropa de calle")
    _nueva(robot)
    robot.tecla(pygame.K_RETURN)
    assert p.j.dinero == 5000 - precio and len(p.sis.cesta_ropa.cosas) == 1
    p.sis.cesta_ropa.cosas = []
    al_juego(robot)
    p.cfg["cesta_ropa"] = "no"
    menus_juego.lugar(p, p.lugares["ropa_pb"])
    assert not any(t.startswith("Tu cesta") for t in _titulos(robot))
    elegir(robot, "Ropa de calle")
    assert not any(o.ajuste for o in robot.app.pila[-1].opciones)


def test_lo_tactico_tambien_va_a_la_cesta_con_su_blindaje(robot):
    p = _en_tienda(robot)
    pr = next(x for x in p.datos["prendas"] if x.get("estilo") == "tactica" and x.get("blindaje"))
    ces = p.sis.cesta_ropa
    p.j.blindaje = 0
    ces.echar("prenda", pr)
    bota = next(x for x in p.datos["calzado"] if x.get("estilo") == "tactica")
    ces.echar("calzado", bota)
    txt = ces.pagar(poner=True)
    assert p.j.blindaje == pr["blindaje"] and "blindaje" in txt and p.j.calzado == bota["nombre"].lower()


# ====================================================================== el tanto por ciento y el calzado
def _con_calzado(p, g):
    ca = next(x for x in p.datos["calzado"] if x["id"] == "zap_correr")
    vestuario.poner_calzado(p, ca)
    p.j.tiendas_casa.calzado[ca["nombre"].lower()] = g
    return ca, ca["nombre"].lower()


def test_se_dice_el_tanto_por_ciento_de_la_ropa_y_del_calzado(robot):
    p = partida(robot)
    ru = p.sis.ropa_usada
    _, par = _con_calzado(p, 16.4)
    p.mv()["ropa"][p.j.ropa] = {"m": {}, "g": 85.0}
    vestuario.menu_vestirte(p, p.lugares["casa_abuela"])
    ts = _titulos(robot)
    assert any("con mucho desgaste, 85 por ciento" in t for t in ts)
    assert any(t.startswith("Calzarte zapatillas de correr, desgaste del 16 por ciento") for t in ts)
    assert "ropa, 85 por ciento" in ru.resumen_txt() and "calzado, 16 por ciento" in ru.resumen_txt()
    p.cfg["ropa_olor"] = "no"                                    # sin la opción no se gasta nada ni se dice
    assert ru.resumen_txt() == "" and ru.estado_txt(par, "calzado") == ""


def _andar(p, metros):
    for _ in range(int(metros * 10) + 1):                        # a pasos de verdad: unos centímetros en cada fotograma
        p.sis.ropa_usada._al_tiempo(0.1)
        p.j.x += 0.1


def test_andar_gasta_el_calzado_y_conducir_no(robot):
    p = partida(robot, ropa_olor="realista")
    _, par = _con_calzado(p, 0)
    p.lluvia = False
    _andar(p, 1000)
    seco = p.j.tiendas_casa.calzado[par]
    assert seco == pytest.approx(ropa_usada.AJC("por_km"), rel=0.05)
    p.lluvia = True
    _andar(p, 1000)
    assert p.j.tiendas_casa.calzado[par] - seco > seco * 1.2     # con lluvia, más
    p.lluvia = False
    antes = p.j.tiendas_casa.calzado[par]
    p.j.x += 5000                                                # aparecer en otro sitio no es andar
    p.sis.ropa_usada._al_tiempo(0.1)
    assert p.j.tiendas_casa.calzado[par] == antes
    p.j.tiendas_casa.calzado[par] = 0.0
    p.cfg["ropa_olor"] = "suave"
    p.sis.ropa_usada._pos = None
    _andar(p, 1000)
    assert p.j.tiendas_casa.calzado[par] == pytest.approx(seco / 2, rel=0.05)


def test_el_calzado_avisa_una_vez_y_lleva_suelas_nuevas_en_la_costura(robot):
    p = partida(robot, dinero=1000)
    _, par = _con_calzado(p, 79.9)
    p.eventos.emitir("dia_nuevo", dia=p.dia + 1)
    p.eventos.emitir("dia_nuevo", dia=p.dia + 2)
    assert robot.dicho().count("suelas de tu calzado ya están muy gastadas") == 1
    p.sis.ropa_usada.menu_arreglos(p.lugares["ropa_pb"])
    elegir(robot, "Zapatillas de correr")
    assert p.j.dinero < 1000 and 15 <= p.j.tiendas_casa.calzado[par] < 25 and "Suelas nuevas" in robot.dicho()


@pytest.mark.parametrize("genero", ["h", "m"])
def test_inservible_solo_con_realista(robot, genero):
    p = partida(robot, dinero=1000, ropa_olor="suave")
    p.j.genero = genero
    ru = p.sis.ropa_usada
    ca, par = _con_calzado(p, 100)
    ru._al_tiempo(0.1)
    assert not ru.inservible("calzado", par) and ru.factor_andar() == 1.0 and "inservible" not in robot.dicho()
    p.cfg["ropa_olor"] = "realista"
    ru._al_tiempo(0.1)
    ru._al_tiempo(0.1)
    assert robot.dicho().count("suela abierta, inservible") == 1 and p.mod_necesidades() == pytest.approx(0.9)
    assert p.j.calzado == par                                    # no te quedas sin calzado: lo llevas hasta que te cambies
    otro = next(x for x in p.datos["calzado"] if x["id"] == "botas_agua")
    vestuario.poner_calzado(p, otro)
    vestuario.menu_vestirte(p, p.lugares["casa_abuela"])
    elegir(robot, "Calzarte zapatillas de correr, inservible")
    assert p.j.calzado == "botas de agua" and p.mod_necesidades() == 1.0
    assert ru.arreglar(par, "calzado")[0] is False and p.j.dinero == 1000
    al_juego(robot)
    ok, _ = ru.renovar(ca, "calzado")                            # comprado otra vez, vale como el primer día
    assert ok and p.j.calzado == par and not ru.inservible("calzado", par) and p.j.dinero == 1000 - ca["precio"]


def test_una_prenda_inservible_no_se_zurce_ni_se_pone(robot):
    p = partida(robot, ropa_olor="realista")
    ru = p.sis.ropa_usada
    pr = next(x for x in p.datos["prendas"] if x.get("precio") and x["nombre"].lower() != p.j.ropa)
    vestuario.guardar(p, "prenda", pr)
    p.mv()["ropa"][pr["nombre"].lower()] = {"m": {}, "g": 100.0}
    assert "inservible" in ru.no_se_pone("prendas", pr["nombre"]) and "inservible" in ru.zurcir(pr["nombre"].lower())
    assert p.mv()["ropa"][pr["nombre"].lower()]["g"] == 100.0


def test_el_calzado_gastado_se_renueva_por_la_cesta(robot):
    p = partida(robot, dinero=1000)
    ca, par = _con_calzado(p, 10)
    ces = p.sis.cesta_ropa
    ces.echar("calzado", ca)
    assert not ces.cosas                                         # como nuevo: ya es tuyo
    p.j.tiendas_casa.calzado[par] = 70
    ces.echar("calzado", ca)
    assert ces.pagar() and p.sis.ropa_usada.desgaste(par, "calzado") == 0 and p.j.dinero == 1000 - ca["precio"]


def test_el_desgaste_del_calzado_se_guarda(robot):
    p = partida(robot)
    _, par = _con_calzado(p, 33)
    j = entidades.Jugador()
    j.de_dict(p.j.a_dict())
    assert j.tiendas_casa.calzado[par] == 33
    d = p.j.a_dict()
    del d["calzado_gasto"]                                       # una partida de antes
    j = entidades.Jugador()
    j.de_dict(d)
    assert j.tiendas_casa.calzado == {}


def test_las_opciones_se_cambian_y_explican(robot):
    c = cambiar_opcion(robot, "cesta_ropa")
    assert c.antes == "flechas" and "flecha derecha" in c.ayuda
    c = cambiar_opcion(robot, "ropa_arreglos")
    assert "tanto por ciento" in c.ayuda and "inservible" in c.ayuda
    assert VS.AJR("gastada") == 80
