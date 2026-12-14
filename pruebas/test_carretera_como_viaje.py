"""La carretera entre localidades como un viaje (propuesta del foro, juego/carretera_trayecto.py): el vehículo va solo,
como el autobús o el taxi, se dicen los kilómetros y el tiempo, pasan el tiempo y el combustible del trayecto, e Intro
llega ya con lo que cueste. Lo que obliga a parar (una báscula abierta con el tráiler cargado, un retén) para antes, y con
la policía buscándote no hay atajo."""
import random

import pygame

from juego import carretera as C, carretera_trayecto as T, carretera_viaje as CV, config, menus_lugares
from juego.menus import Menu
from ayudas import al_juego, elegir, partida, texto


def _textos(robot):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()[-300:]
    return [texto(o) for o in m.opciones]


def _al_volante(p, modelo="sedan", lugar=None):
    x, y = (lugar.x, lugar.y) if lugar is not None else p.pos()
    v = p.crear_vehiculo(modelo, x, y, 0, None)
    p.j.x, p.j.y = x, y
    p._subir(v, False, callar=True)
    return v


def _viaje(robot, p, v, salida="salida_norte", km=None):
    """Un viaje sin conducir por la carretera de `salida`, sin tráfico ni sucesos, con el azar fijo."""
    C.AJ.n["suceso_cada_km"] = 0
    p.cfg["carretera_trafico"] = "sin"
    l = p.lug(salida)
    dest = p.lug(l.get("a_lugar"))
    vj = CV.Viaje(p, v, l, dest, p.mapas[dest.mapa], km or float(l.get("km", 20)), azar=random.Random(7), trayecto=True)
    robot.app.abrir(vj)
    return vj


def _encargo(p, ton=20, sobrepeso=False):
    p.j.carretera.encargo = {"carga": "prueba", "nombre": "cajas de prueba", "tipo": "normal", "ton": ton, "destino": "vs_salida_sur", "mapa": "villaseca",
                             "km": 30, "paga": 1000, "sobrepeso": sobrepeso, "estado": 100.0, "desde": 0, "plazo": None, "empresa": False,
                             "saltadas": 0, "pesado": False}


def test_la_opcion_tiene_el_valor_como_un_viaje_y_la_salida_lo_ofrece(robot):
    assert config.OPCIONES["carretera_conducir"] == ["preguntar", "siempre", "viaje", "nunca"]
    p = partida(robot)
    l = p.lug("salida_norte")
    _al_volante(p, lugar=l)
    menus_lugares.salida(p, l)
    ops = _textos(robot)
    assert ops[0].startswith("Tomar la carretera") and any(o.startswith("Conducir la carretera") for o in ops), ops
    assert any(o.startswith("Hacer el viaje hasta Villaseca sin conducir: 36 kilómetros") for o in ops), ops
    assert all(o.ayuda for o in robot.app.pila[-1].opciones)
    al_juego(robot)
    p.cfg["carretera_conducir"] = "viaje"
    menus_lugares.salida(p, l)
    assert [o for o in _textos(robot) if not o.startswith("Volver")][0].startswith("Hacer el viaje")
    assert not any(o.startswith(("Conducir", "Tomar la carretera")) for o in _textos(robot))
    al_juego(robot)
    p.cfg["carretera_conducir"] = "siempre"
    menus_lugares.salida(p, l)
    assert not any(o.startswith("Hacer el viaje") for o in _textos(robot))
    al_juego(robot)
    p.cfg["carretera_conducir"] = "nunca"
    menus_lugares.salida(p, l)
    assert not any(o.startswith(("Hacer el viaje", "Conducir")) for o in _textos(robot))
    al_juego(robot)


def test_el_viaje_va_solo_dice_los_kilometros_e_intro_llega_ya_con_el_tiempo_y_el_combustible(robot):
    p = partida(robot, combustible=True)
    l = p.lug("salida_norte")
    v = _al_volante(p, lugar=l)
    v.litros = 40.0
    p.cfg["carretera_largo"] = "normal"
    C.AJ.n["suceso_cada_km"] = 0
    C.AJ.n["compresion"] = 60
    C.AJ.n["trayecto_aviso_km"] = 2
    menus_lugares.salida(p, l)
    elegir(robot, "Hacer el viaje")
    vj = robot.app.pila[-1]
    assert isinstance(vj, CV.Viaje) and vj.trayecto and vj.auto
    assert "dejas que el vehículo vaya solo" in robot.dicho() and "Pulsa Intro si quieres llegar ya" in robot.dicho()
    robot.app.teclas.add(pygame.K_DOWN)                          # los pedales no hacen nada: el piloto no se quita
    robot.frames(150)
    robot.app.teclas.discard(pygame.K_DOWN)
    assert vj.auto and vj.km > 2.1 and vj.vel > 30
    assert "Kilómetro 2: quedan" in robot.dicho()
    robot.tecla(pygame.K_LEFT)                                   # otra tecla dice cómo vas; no cambia de carril
    assert vj.carril == 0 and "quedan" in robot.dicho() and "Depósito al" in robot.dicho()
    km, litros = vj.km, v.litros
    esperado = T.minutos_hasta(vj) + vj.t_mundo / 60.0
    reloj, dia = p.reloj, p.dia
    robot.tecla(pygame.K_RETURN)
    assert vj.hecho and p.mundo.id == "villaseca" and p.j.veh is v
    assert "llegas a Villaseca" in robot.dicho()
    pasado = (p.dia - dia) * 1440 + p.reloj - reloj
    assert abs(pasado - esperado) < 3 and pasado > 10, (pasado, esperado)
    assert v.litros < litros - 0.5 and p.j.carretera.km >= 17 > km


def test_con_la_policia_buscandote_intro_no_llega_ya(robot):
    p = partida(robot)
    v = _al_volante(p)
    vj = _viaje(robot, p, v)
    p.j.estrellas = 2
    robot.tecla(pygame.K_RETURN)
    assert not vj.hecho and robot.app.pila[-1] is vj and "policía buscándote" in robot.dicho()
    p.j.estrellas = 0
    robot.tecla(pygame.K_RETURN)
    assert vj.hecho and p.mundo.id == "villaseca"


def test_la_bascula_abierta_con_el_trailer_cargado_para_el_viaje(robot):
    p = partida(robot, dinero=5000)
    v = _al_volante(p, "trailer")
    _encargo(p, ton=30, sobrepeso=True)
    vj = _viaje(robot, p, v, salida="salida_este")
    q = next(q for q in vj.ruta["paradas"] if q["tipo"] == "bascula")
    q["abierta"] = True
    robot.tecla(pygame.K_RETURN)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and not vj.hecho and vj.km == q["km"] and vj.en_parada is not None
    assert "hay que pasar por ella" in robot.dicho()
    elegir(robot, "Pasar por la báscula")
    assert p.j.dinero == 5000 - C.AJT.entero("multa_sobrepeso")
    elegir(robot, "Seguir el viaje")
    assert robot.app.pila[-1] is vj and vj.en_parada is None
    robot.tecla(pygame.K_RETURN)
    assert vj.hecho and p.j.carretera.encargo["saltadas"] == 0


def test_viajando_el_piloto_para_solo_en_la_bascula_abierta(robot):
    p = partida(robot, dinero=5000)
    v = _al_volante(p, "trailer")
    _encargo(p, ton=20)
    vj = _viaje(robot, p, v, salida="salida_este")
    q = next(q for q in vj.ruta["paradas"] if q["tipo"] == "bascula")
    q["abierta"] = True
    vj.parada_sig = vj.ruta["paradas"].index(q)
    vj.km = q["km"] - 1.0
    robot.frames(1)
    assert vj.parar_en == vj.ruta["paradas"].index(q) and "el piloto parará" in robot.dicho()


def test_con_algo_escondido_el_reten_para_antes_de_llegar(robot):
    p = partida(robot, dinero=5000)
    v = _al_volante(p, "trailer")
    _encargo(p)
    p.j.contrabando.alijo = {"id": "tabaco", "nombre": "cajas de tabaco sin precinto", "banda": "Los Tiburones", "valor": 6000, "paga": 1800, "sospecha": 10}
    p.datos["retenes"] = [{"id": "prueba", "tipo": "barato", "soborno": 200, "peso": 1, "sonido": "sirena", "texto": "Una agente de prueba en el arcén."}]
    vj = _viaje(robot, p, v)
    for q in vj.ruta["paradas"]:
        q["abierta"] = False                                     # que no pare antes en una báscula abierta
    vj.km_reten = vj.total / 2
    robot.tecla(pygame.K_RETURN)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "Retén en la carretera" and not vj.hecho
    assert abs(vj.km - vj.total / 2) < 0.01 and vj.en_parada == -1


def test_el_tabulador_da_el_volante_y_el_menu_lo_suelta(robot):
    p = partida(robot)
    v = _al_volante(p)
    vj = _viaje(robot, p, v)
    robot.tecla(pygame.K_F1)
    assert "como un viaje en autobús o en taxi" in robot.dicho()
    robot.tecla(pygame.K_TAB)
    assert not vj.trayecto and vj.auto and "Tomas el volante" in robot.dicho()
    robot.tecla(pygame.K_RETURN)                                 # conduciendo, Intro vuelve a decir cómo vas
    assert not vj.hecho and "Kilómetro 0 de" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    elegir(robot, "Soltar el volante")
    assert vj.trayecto and vj.auto and "Sueltas el volante" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    assert any(t.startswith("Llegar ya a Villaseca") for t in _textos(robot))
    elegir(robot, "Llegar ya")
    assert vj.hecho and p.mundo.id == "villaseca"
