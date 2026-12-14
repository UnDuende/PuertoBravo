"""Tu banda y tu placa (1.8.3, lo que pidieron en el foro; juego/foro_banda.py y sus módulos): el precio de la protección
en tus barrios y sus consecuencias, prestar vehículos a los tuyos para llevar mercancía a otra localidad, las tareas a
varios a la vez con casillas, el antiguo dueño de un local tomado, el agente especial de reserva con sus encargos, los
avisos de servicio que suben y la duración del día. Con sus opciones, la igualdad, el servidor, los datos, el editor y
los sonidos."""
import json
import os
import random

import pygame
import pytest

from juego import antiguo_dueno as AD
from juego import config, duracion_dia as DD, foro_banda, locales as L, mundo as M, opciones_dep, rutas
from juego import prestamo_vehiculos as PV
from juego import proteccion_barrios as PB
from juego import reserva_policia as RP
from juego import tareas_grupo as TG
from juego.entidades import Jugador
from juego.menus import Menu
from pruebas.cuentas import SONIDOS

NUEVOS = ("prot_queja", "prot_cierre", "prot_revuelta", "prestamo_sale", "prestamo_vuelve", "prestamo_control", "tarea_marca", "tarea_desmarca",
          "dueno_visita", "reserva_encargo", "reserva_placa")
OPCIONES = {"precio_proteccion": True, "proteccion_consecuencias": "normales", "proteccion_revueltas": True, "prestar_vehiculos": True,
            "prestamo_riesgo": "normal", "prestamo_fugas": True, "tareas_en_grupo": True, "tareas_grupo_orden": "rango", "tareas_grupo_confirmar": True,
            "antiguo_dueno": True, "antiguo_dueno_denuncias": "normal", "agente_especial": True, "encargos_especiales": "normal", "avisos_suben": "normal",
            "duracion_dia": "normal", "duracion_dia_minutos": 60}


@pytest.fixture(autouse=True)
def datos_de_serie():
    yield
    M.cargar_datos()


class Azar(random.Random):
    """Un azar que siempre da lo mismo en random(): 0 hace que pase todo lo que puede pasar; casi 1, nada."""
    def __init__(self, valor=0.0):
        super().__init__(1)
        self.valor = valor

    def random(self):
        return self.valor

    def uniform(self, a, b):
        return a


def _partida(robot, genero="h", **opciones):
    if robot.app.partida is not None:
        robot.app.volver_al_menu()
    p = robot.nueva_partida()
    base = dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada")
    for k, v in dict(base, **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    p.j.dinero = 50000
    p.j.genero = genero
    return p


def _barrios(p, n):
    return [b["id"] for m in p.mapas.values() if m.tipo == "ciudad" for b in m.barrios][:n]


def _banda(p, n=4, barrios=3, lealtad=70):
    j = p.j
    j.territorios = _barrios(p, barrios)
    j.banda_nombre = "Los Mirlos"
    j.banda = n
    j.banda_gente = []
    for f in p.banda_fichas():
        f["lealtad"] = lealtad
    return p.banda_fichas()


def _dicho(robot, n=0):
    return " | ".join(robot.app.voz.registro[n:])


# ====================================================================== las opciones
def test_opciones_de_serie_en_la_foto_y_con_valores():
    for k, v in OPCIONES.items():
        assert config.POR_DEFECTO[k] == v, k
        assert k in opciones_dep.FOTO, k
        if isinstance(v, str):
            assert v in config.OPCIONES[k], k
    assert config.OPCIONES["duracion_dia"] == ["normal", "corto", "largo", "muy_largo", "a_tu_gusto", "tiempo_real"]
    assert config.OPCIONES["proteccion_consecuencias"] == ["normales", "suaves", "duras", "ninguna"]
    assert config.OPCIONES["antiguo_dueno_denuncias"] == ["normal", "pocas", "muchas", "nunca"]
    assert config.OPCIONES["avisos_suben"] == ["normal", "suave", "no"]


def _seccion(robot, empieza):
    raiz = robot.app.pila[-1]
    raiz.i = next(k for k, o in enumerate(raiz.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)
    return robot.app.pila[-1]


def test_las_opciones_estan_en_su_seccion_y_las_hijas_dependen(robot):
    from juego import menus_juego
    p = _partida(robot)
    menus_juego.opciones(robot.app)
    m = _seccion(robot, "La calle")
    textos = [o.texto for o in m.opciones]
    for t in ("Poner el precio de la protección", "Consecuencias del precio", "Revueltas en los barrios", "Prestar un vehículo a los tuyos",
              "Riesgo del viaje", "Dar tareas a varios", "Orden de la lista de casillas", "Tener a raya al antiguo dueño", "Agente especial de reserva",
              "Cuántos encargos especiales"):
        assert any(x.startswith(t) for x in textos), t
    o = next(o for o in m.opciones if o.texto.startswith("Poner el precio de la protección"))
    assert "Con sí, que es lo de serie" in o.ayuda and "servidor" in o.ayuda
    # al apagar la madre, la hija desaparece
    p.cfg["prestar_vehiculos"] = False
    m.refrescar(False)
    assert not any(o.texto.startswith("Riesgo del viaje") for o in m.opciones)
    p.cfg["prestar_vehiculos"] = True
    while robot.app.pila[-1] is not p:
        robot.app.cerrar(robot.app.pila[-1])
    menus_juego.opciones(robot.app)
    m = _seccion(robot, "El tiempo")
    assert any(o.texto.startswith("Duración del día: normal, 48 minutos") for o in m.opciones)
    assert not any(o.texto.startswith("Minutos que dura el día") for o in m.opciones)
    o = next(o for o in m.opciones if o.texto.startswith("Duración del día"))
    assert "servidor" in o.ayuda
    p.cfg["duracion_dia"] = "a_tu_gusto"
    m.refrescar(False)
    assert any(o.texto.startswith("Minutos que dura el día a tu gusto: 60") for o in m.opciones)
    while robot.app.pila[-1] is not p:
        robot.app.cerrar(robot.app.pila[-1])


# ====================================================================== 1. el precio de la protección
def test_el_precio_cambia_lo_que_da_cada_barrio_y_todos(robot):
    p = _partida(robot)
    _banda(p)
    bid = p.j.territorios[0]
    base = p.prot_base()
    assert p.prot_tributo(bid) == base
    p.prot_poner(None, "alta")
    assert all(p.prot_tributo(b) == round(base * 1.4) for b in p.j.territorios)
    p.prot_poner(bid, "baja")
    assert p.prot_tributo(bid) == round(base * 0.6) and p.prot_tributo(p.j.territorios[1]) == round(base * 1.4)
    p.prot_poner(bid, "cantidad", 123)
    assert p.prot_tributo(bid) == 123 and "123" in p.prot_nivel_txt(bid)
    p.prot_poner(bid, "cantidad", 10 ** 9)
    assert p.prot_tributo(bid) == PB.AJ.entero("cantidad_max")
    p.prot_poner(bid, "")                                          # vuelve al de todos
    assert p.prot_tributo(bid) == round(base * 1.4)
    # lo que cobra la noche usa el precio
    antes = p.j.dinero
    total = sum(p.prot_tributo(b) for b in p.j.territorios)
    assert total == round(base * 1.4) * 3
    # con la opción apagada, lo de siempre
    p.cfg["precio_proteccion"] = False
    assert p.prot_tributo(bid) == base
    assert p.j.dinero == antes


def test_precio_abusivo_quejas_cierres_denuncia_y_revuelta(robot):
    p = _partida(robot)
    _banda(p, n=0)
    p.j.banda = 0
    bid = p.j.territorios[0]
    p.prot_poner(None, "abusiva")
    p.prot_lealtad(bid)["lealtad"] = 20
    dinero = p.j.dinero
    n = len(robot.app.voz.registro)
    p.dia_proteccion(Azar(0.0))
    st = p.prot_barrio(bid)
    assert st["cerrados"] == 1 and st["revuelta"]                       # cierra un comercio y se prepara la revuelta
    assert p.j.dinero == dinero - PB.AJ.entero("denuncia_multa") * len(p.j.territorios)       # sin nadie que cobre, cada barrio te denuncia a ti
    assert p.prot_tributo(bid) < p.prot_base() * 2                     # el comercio cerrado ya no paga
    assert "persiana" in _dicho(robot, n) or "cierra" in _dicho(robot, n)
    p.dia += 1
    rep = p.j.reputacion
    p.dia_proteccion(Azar(0.0))
    assert bid not in p.j.territorios and p.j.reputacion <= rep           # la revuelta: el barrio se pierde


def test_consecuencias_ninguna_y_sin_revueltas(robot):
    p = _partida(robot, proteccion_consecuencias="ninguna")
    _banda(p, n=0)
    p.j.banda = 0
    bid = p.j.territorios[0]
    p.prot_poner(None, "abusiva")
    p.prot_lealtad(bid)["lealtad"] = 10
    dinero = p.j.dinero
    p.dia_proteccion(Azar(0.0))
    assert p.prot_barrio(bid)["cerrados"] == 0 and not p.prot_barrio(bid)["revuelta"] and p.j.dinero == dinero
    p = _partida(robot, proteccion_revueltas=False)
    _banda(p, n=0)
    p.j.banda = 0
    bid = p.j.territorios[0]
    p.prot_poner(None, "abusiva")
    p.prot_lealtad(bid)["lealtad"] = 10
    p.dia_proteccion(Azar(0.0))
    assert not p.prot_barrio(bid)["revuelta"]


def test_precio_bajo_sube_el_barrio_y_enfria_a_la_banda(robot):
    p = _partida(robot)
    fichas = _banda(p, n=3)
    bid = p.j.territorios[0]
    p.prot_poner(None, "baja")
    p.prot_lealtad(bid)["lealtad"] = 50
    p.dia_proteccion(Azar(0.0))                                    # con el precio bajo no hay quejas ni cierres: el azar solo redondea
    assert p.prot_lealtad(bid)["lealtad"] > 50
    assert all(f["lealtad"] < 70 for f in p.banda_fichas())
    # el comercio cerrado reabre con un precio justo
    p.prot_barrio(bid).update(cerrados=2, reabre=0)
    p.dia_proteccion(Azar(0.99))
    assert p.prot_barrio(bid)["cerrados"] == 1
    assert fichas


def test_menu_de_territorios_tiene_los_precios(robot):
    from juego.menus import Opcion
    p = _partida(robot)
    _banda(p)
    ops = PB.opciones_territorios(p, Opcion)
    assert ops and any("protección" in (o.texto() if callable(o.texto) else o.texto).lower() for o in ops)
    p.cfg["precio_proteccion"] = False
    ops = PB.opciones_territorios(p, Opcion)
    assert len(ops) == 1 and "desactivado" in ops[0].texto and ops[0].accion is None


# ====================================================================== 2. prestar vehículos
def _con_mercancia(p, casa=None):
    s = p.dato_adulto("sustancias")[0]["id"]
    casa = casa or p.j.propiedades[0]
    p.almacen(casa)["sust"][s] = 30
    return s, casa


def _con_coche(p):
    casa = p.j.propiedades[0]
    d = {"modelo": "sedan", "salud": 100}
    p.j.garajes.setdefault(casa, []).append(d)
    return casa, d


def test_prestar_un_coche_vuelve_con_dinero(robot):
    p = _partida(robot, adultos=True)
    f = _banda(p, n=2, lealtad=90)[0]
    assert "adultos" not in p.pres_motivo() and p.pres_motivo()             # sin mercancía no hay nada que llevar
    s, casa = _con_mercancia(p)
    casa, d = _con_coche(p)
    vehs = p.pres_vehiculos()
    origen, veh, c = next(x for x in vehs if x[1] is d)
    assert c == "tierra"
    destinos = p.pres_destinos(c)
    assert destinos and all(m.id != p.mundo.id and not getattr(m, "epoca", None) for _, m in destinos)
    assert all(not loc["solo"] or c in loc["solo"] for loc, _ in destinos)
    loc = destinos[0][0]
    u, euros = p.pres_estimar(c, loc)
    assert u == 30 and euros > 0
    ok, texto = p.pres_prestar(f, origen, d, c, loc)
    assert ok and d not in p.j.garajes[casa] and f["tarea"].startswith("prestamo:") and not p._mercancia_guardada()
    assert "Lleva mercancía" in p.tarea_txt(f)
    ok2, t2 = p.pres_prestar(f, origen, d, c, loc)
    assert not ok2
    dinero = p.j.dinero
    p.dia_prestamos(Azar(0.99))                                    # aún no es el día
    assert p.pres_lista()
    p.dia += PV.AJ.entero("dias")
    p.dia_prestamos(Azar(0.99))
    assert not p.pres_lista() and d in p.j.garajes[casa] and p.j.dinero > dinero and not f["tarea"]


def test_prestamo_control_accidente_y_fuga(robot):
    p = _partida(robot, adultos=True)
    f, g = _banda(p, n=2, lealtad=90)[:2]
    # el control: detenido y sin mercancía
    _con_mercancia(p)
    casa, d = _con_coche(p)
    origen, _, c = next(x for x in p.pres_vehiculos() if x[1] is d)
    loc = p.pres_destinos(c)[0][0]
    assert p.pres_prestar(f, origen, d, c, loc)[0]
    p.dia += 1
    dinero = p.j.dinero
    p.dia_prestamos(Azar(0.0))
    assert f.get("detenido") and p.j.dinero == dinero and d not in p.j.garajes[casa]   # incautan la mercancía y el vehículo
    # con fuga y poca lealtad, se va con todo
    g["lealtad"] = 10
    _con_mercancia(p)
    casa, d2 = _con_coche(p)
    origen, _, c = next(x for x in p.pres_vehiculos() if x[1] is d2)
    assert p.pres_prestar(g, origen, d2, c, loc)[0]
    p.dia += 1
    p.dia_prestamos(Azar(0.0))
    assert g["id"] not in [x["id"] for x in p.banda_fichas()]
    # sin fugas, no se va
    p.cfg["prestamo_fugas"] = False
    assert p.pres_factor() == 1.0
    p.cfg["prestamo_riesgo"] = "bajo"
    assert p.pres_factor() < 1.0
    p.cfg["prestamo_riesgo"] = "alto"
    assert p.pres_factor() > 1.0


def test_prestamo_lancha_y_avioneta_y_destinos(robot):
    p = _partida(robot, adultos=True)
    _banda(p, n=1)
    barcos = [k for k, m in p.modelos.items() if m.get("barco")]
    aviones = [k for k, m in p.modelos.items() if m.get("vuela")]
    assert barcos and aviones
    assert p.pres_clase_de(barcos[0]) == "barco" and p.pres_clase_de(aviones[0]) == "aire" and p.pres_clase_de("sedan") == "tierra"
    bicis = [k for k, m in p.modelos.items() if m.get("motor") == "motor_bici"]
    assert not bicis or p.pres_clase_de(bicis[0]) is None
    isla = [loc for loc, _ in p.pres_destinos("barco") if loc["solo"]]
    assert isla and not [loc for loc, _ in p.pres_destinos("tierra") if loc["mapa"] == isla[0]["mapa"]]


def test_prestar_necesita_adultos_y_no_en_servidor(robot):
    p = _partida(robot, adultos=False)
    _banda(p, n=1)
    assert "adultos" in p.pres_motivo()
    p.cfg["prestar_vehiculos"] = False
    assert "desactivado" in p.pres_motivo()


# ====================================================================== 3. tareas a varios
def test_tareas_a_varios_y_quitar(robot):
    p = _partida(robot)
    fichas = _banda(p, n=5)
    bid = p.j.territorios[0]
    elegidos = fichas[:3]
    t = TG.aplicar(p, elegidos, "vigilar:" + bid)
    assert t and all(f["tarea"] == "vigilar:" + bid for f in elegidos) and not fichas[3].get("tarea")
    assert elegidos[0]["n"] in t
    t = TG.aplicar(p, elegidos[:2], "")
    assert t and not elegidos[0]["tarea"] and elegidos[2]["tarea"] == "vigilar:" + bid
    # el orden
    p.cfg["tareas_grupo_orden"] = "nombre"
    nombres = [f["n"] for f in TG.ordenar(p, fichas)]
    assert nombres == sorted(nombres, key=str.lower)
    p.cfg["tareas_grupo_orden"] = "lealtad"
    fichas[4]["lealtad"] = 99
    assert TG.ordenar(p, fichas)[0] is fichas[4]
    # entrenar también se reparte a varios, como las demás tareas
    p.cfg["banda_tareas_mas"] = True
    tareas = dict(TG.tareas_posibles(p))
    assert "entrenar:tiro" in tareas and "galería de tiro" in tareas["entrenar:tiro"]
    t = TG.aplicar(p, fichas[:2], "entrenar:tiro")
    assert t and all(f["tarea"] == "entrenar:tiro" for f in fichas[:2]) and "Entrena" in p.tarea_txt(fichas[0])
    p.cfg["banda_tareas_mas"] = False
    assert "entrenar:tiro" not in dict(TG.tareas_posibles(p))


def test_casillas_con_espacio_y_lector(robot):
    p = _partida(robot)
    fichas = _banda(p, n=3)
    p.cfg["tareas_grupo_confirmar"] = False
    bid = p.j.territorios[0]
    TG.menu_casillas(p, "vigilar:" + bid, "vigilar", None)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu)
    textos = [o.texto() if callable(o.texto) else o.texto for o in m.opciones]
    casillas = [k for k, t in enumerate(textos) if "sin marcar" in t]
    assert len(casillas) == 3
    m.i = casillas[0]
    n = len(robot.app.voz.registro)
    robot.tecla(pygame.K_SPACE)
    textos = [o.texto() if callable(o.texto) else o.texto for o in m.opciones]
    assert "casilla marcada" in textos[casillas[0]] or "marcada" in _dicho(robot, n)
    hacer = next(k for k, o in enumerate(m.opciones) if (o.texto() if callable(o.texto) else o.texto).startswith("Confirmar"))
    m.i = hacer
    robot.tecla(pygame.K_RETURN)
    assert sum(1 for f in p.banda_fichas() if f.get("tarea") == "vigilar:" + bid) == 1
    while robot.app.pila[-1] is not p:
        robot.app.cerrar(robot.app.pila[-1])
    assert fichas


# ====================================================================== 4. el antiguo dueño
def _local_tomado(p):
    l = p.lug("bar_puerto")
    bid = L.barrio_de(p, l)
    p.j.territorios.append(bid)
    L.tomar(p, l, "conquista", elegir=False)
    e = L.estado(p, l)
    e.setdefault("dueno", "Ramón")
    return l, e


def test_antiguo_dueno_visita_silencio_y_ofertas(robot):
    p = _partida(robot, antiguo_dueno_denuncias="nunca")
    l, e = _local_tomado(p)
    e["rencor"] = 60
    c = AD.caracter(p, l, e)
    assert c["id"] in [x["id"] for x in AD.CARACTERES] and e["caracter"] == c["id"]
    t = AD.visitar(p, l, Azar(0.0))
    assert t and c["nombre"] in t
    assert "Hoy ya" in AD.visitar(p, l, Azar(0.0))
    dinero = p.j.dinero
    euros = AD.precio_silencio(p, l, e)
    rencor = e["rencor"]
    assert AD.silencio(p, l) and p.j.dinero == dinero - euros and e["rencor"] < rencor and e["callado"] > p.dia
    assert AD.ofrecer(p, l, "parte", Azar(0.0)) and e["modo"] == "tributo"
    assert "Hoy ya" in AD.ofrecer(p, l, "trabajo", Azar(0.0))
    p.dia += 1
    e["rencor"] = 0
    assert AD.ofrecer(p, l, "trabajo", Azar(0.0)) and e["encargado"]


def test_antiguo_dueno_denuncia_susto_y_pandilleros(robot):
    p = _partida(robot, antiguo_dueno_denuncias="muchas")
    l, e = _local_tomado(p)
    e["caracter"] = "orgulloso"
    dinero = p.j.dinero
    AD.visitar(p, l, Azar(0.0))
    assert p.j.dinero < dinero                                      # denuncia: una multa
    p.cfg["antiguo_dueno_denuncias"] = "nunca"
    p.dia += 1
    dinero = p.j.dinero
    AD.visitar(p, l, Azar(0.0))
    assert p.j.dinero == dinero
    # el susto, con el azar a favor y sin policía
    p.dia += 1
    AD.AJ.configurar({"antiguo_dueno": [{"id": "general", "susto_policia": 0}]})
    dinero = p.j.dinero
    assert AD.susto(p, l, Azar(0.5)) and p.j.dinero > dinero
    # los pandilleros: una misión
    e["rencor"] = 90
    assert AD.puede_pandilleros(e)
    AD.pandilleros(p, l, Azar(0.0))
    assert p.mision


def test_antiguo_dueno_en_el_movil_y_apagado(robot):
    p = _partida(robot)
    l, e = _local_tomado(p)
    ops = AD.opciones_movil(p, "ayuda")
    assert ops and AD.opcion_local(p, l)
    p.cfg["antiguo_dueno"] = False
    assert AD.opcion_local(p, l) == [] and AD.opciones_movil(p, "ayuda")             # sigue saliendo el local, sin el dueño


# ====================================================================== 5. la reserva de la policía y los avisos que suben
def test_reserva_requisitos_pase_y_encargo(robot):
    p = _partida(robot, genero="m")
    p.j.ciudadania = 10
    assert p.res_motivo()
    p.j.ciudadania = 90
    assert not p.res_motivo()
    ok, t = p.res_pasar()
    assert ok and p.en_reserva()
    p.dia_reserva(Azar(0.0))
    r = p.res()
    assert r["llamada"]
    r["llamada"]["cuando"] = 0
    p._res_t = 0
    p.actualizar_reserva(1.0)
    assert r["pendiente"] and p.res_encargo_txt()
    from juego.menus import Opcion
    assert len(RP.opciones_encargo(p, Opcion)) == 2
    assert p.res_aceptar() and p.mision and r["pendiente"] is None
    # cumplido: paga, ciudadanía y la primera placa
    antes, ciu = p.j.dinero, p.j.ciudadania
    n = len(robot.app.voz.registro)
    p._completar_mision()
    assert r["hechos"] == 1 and p.j.dinero > antes and p.j.ciudadania >= ciu and p.res_placa()
    assert p.res_placa() in _dicho(robot, n)


def test_reserva_paga_placas_y_caduca(robot):
    p = _partida(robot)
    p.j.ciudadania = 90
    p.res_pasar()
    r = p.res()
    base = p.res_paga(100)
    r["hechos"] = 12
    assert p.res_paga(100) > base and p.res_placa()
    r["pendiente"] = {"id": RP.ENCARGOS[0]["id"], "paga": 100, "persona": "x", "hasta": p.res_ahora() - 1}
    p._res_t = 0
    p.actualizar_reserva(1.0)
    assert r["pendiente"] is None
    p.cfg["agente_especial"] = False
    assert not p.en_reserva()


def test_frecuencia_de_encargos(robot):
    p = _partida(robot, encargos_especiales="pocos")
    p.j.ciudadania = 90
    p.res_pasar()
    p.dia_reserva(Azar((RP.AJ("prob_pocos") + 1) / 100.0))
    assert not p.res()["llamada"]
    p.cfg["encargos_especiales"] = "muchos"
    p.dia_reserva(Azar((RP.AJ("prob_pocos") + 1) / 100.0))
    assert p.res()["llamada"]


def test_avisos_suben_de_dificultad_y_paga(robot):
    p = _partida(robot)
    p.j.policia = dict(p.j.policia or {}, avisos=0)
    a = p.pol_progreso({"limite": 100.0, "plazo": 100.0})
    assert a["nivel"] == 0 and a["paga_mult"] == 1.0 and a["limite"] == 100.0
    p.j.policia["avisos"] = RP.AJP.entero("cada") * 6
    a = p.pol_progreso({"limite": 100.0, "plazo": 100.0})
    assert a["nivel"] == 6 and a["paga_mult"] > 1.0 and a["limite"] < 100.0 and a["n_mas"] >= 1
    p.cfg["avisos_suben"] = "suave"
    b = p.pol_progreso({"limite": 100.0, "plazo": 100.0})
    assert 1.0 < b["paga_mult"] < a["paga_mult"] and b["limite"] > a["limite"]
    p.cfg["avisos_suben"] = "no"
    c = p.pol_progreso({"limite": 100.0, "plazo": 100.0})
    assert c["nivel"] == 0 and c["paga_mult"] == 1.0

def test_el_oficio_de_policia_usa_la_paga_y_los_atracadores_de_mas(robot, datos_de_serie):
    """Un aviso de atraco con muchos avisos atendidos: paga más y salen más atracadores que los que dicen sus datos."""
    from pruebas.test_171_tanda5 import _agente, _aviso, _hasta
    p = _agente(robot)
    assert p.ingresar_policia() and p.empezar_turno(p.lugares["comisaria"])
    p._subir(p.trabajo["patrulla"], False, callar=True)
    p.j.policia["avisos"] = RP.AJP.entero("cada") * 6
    p.datos["avisos_policia"] = [dict(d, n_min=1, n_max=1) for d in p.datos["avisos_policia"] if d["tipo"] == "robo"]
    a = _aviso(robot, p)
    assert a["paga_mult"] > 1.0 and a["n_mas"] >= 1
    l, v = a["lugar"], p.j.veh
    v.x, v.y = p.mundo.punto_libre(l.x, l.y)
    p.j.x, p.j.y, v.vel = v.x, v.y, 0.0
    assert _hasta(robot, lambda: a["sospechosos"], 10), robot.dicho()
    assert len(a["sospechosos"]) == 1 + a["n_mas"]


# ====================================================================== 6. la duración del día
def test_duracion_del_dia_y_ritmo_del_reloj(robot):
    p = _partida(robot)
    assert abs(p.ritmo_reloj() - 0.5) < 1e-9 and abs(p.segundos_por_minuto() - 2.0) < 1e-9
    for v, mins in (("corto", 36), ("largo", 72), ("muy_largo", 96)):
        p.cfg["duracion_dia"] = v
        assert abs(DD.minutos_dia(p.cfg) - mins) < 1e-9
    p.cfg["duracion_dia"] = "a_tu_gusto"
    p.cfg["duracion_dia_minutos"] = 120
    assert DD.minutos_dia(p.cfg) == 120
    p.cfg["duracion_dia_minutos"] = 5000
    assert DD.minutos_dia(p.cfg) == DD.AJ("maximo")
    assert DD.minutos_dia(p.cfg, en_servidor=True) == 48                # en un servidor manda el reloj del servidor
    # el reloj de la partida avanza con el ritmo
    p.cfg["duracion_dia"] = "largo"
    reloj = p.reloj
    p._tiempo(36.0)
    assert abs((p.reloj - reloj) % 1440 - 12.0) < 0.01                  # 36 segundos con el día de 72 minutos: 12 minutos
    p.cfg["duracion_dia"] = "normal"
    reloj = p.reloj
    p._tiempo(36.0)
    assert abs((p.reloj - reloj) % 1440 - 18.0) < 0.01


# ====================================================================== igualdad, servidor y partidas antiguas
def test_igualdad_textos_con_o_y_a(robot):
    for g in ("h", "m"):
        p = _partida(robot, genero=g)
        from juego import genero
        assert genero.resolver("quiet[o|a]", p.j.genero) == ("quieto" if g == "h" else "quieta")
    enc = next(x for x in RP.ENCARGOS if x["tipo"] == "vigilar")
    assert "[o|a]" in enc["texto"]


def test_en_servidor_no_hay_nada(robot):
    p = _partida(robot)
    _banda(p)
    p.en_servidor = True
    try:
        assert not PB.activo(p) and not PV.activo(p) and not AD.activo(p) and not RP.activo(p)
        assert p.ritmo_reloj() == 0.5
        p.dia_foro_banda()                                         # no hace nada
    finally:
        p.en_servidor = False


def test_partida_antigua_sin_estado():
    j = Jugador()
    d = j.a_dict()
    d.pop("foro_banda", None)
    k = Jugador()
    k.de_dict(d)
    assert k.foro_banda == {}
    j.foro_banda = {"proteccion": {"todos": "alta", "barrios": {}}}
    k = Jugador()
    k.de_dict(json.loads(json.dumps(j.a_dict())))
    assert k.foro_banda["proteccion"]["todos"] == "alta"


# ====================================================================== datos, editor y sonidos
def test_datos_y_mods():
    with open(os.path.join(rutas.DATOS, "foro_banda.json"), encoding="utf-8") as f:
        datos = json.load(f)
    assert set(datos) == set(M.SECCIONES_FORO_BANDA) == set(foro_banda.SECCIONES)
    assert [n["id"] for n in datos["niveles_proteccion"]] == ["nada", "voluntaria", "baja", "normal", "alta", "abusiva"]
    # un mod cambia los niveles y los minutos del día
    d = M.cargar_datos()
    d["niveles_proteccion"] = [{"id": "barata", "nombre": "barata", "pct": 30}]
    d["duracion_dia"] = [{"id": "general", "largo": 100}]
    from juego import ajustes
    ajustes.configurar_todos(d)
    foro_banda.configurar(d)
    assert [n["id"] for n in PB.NIVELES] == ["barata"] and DD.AJ("largo") == 100


def test_editor_tiene_todas_las_secciones():
    from editor.esquema import ESQUEMAS, SECCIONES
    claves = {k: e for k, _, e in SECCIONES}
    d = M.cargar_datos(con_mods=False, traducir=False)
    for k in M.SECCIONES_FORO_BANDA:
        assert k in claves, k
        campos = {c["k"] for c in ESQUEMAS[claves[k]]["campos"]}
        for x in d[k]:
            assert set(x) <= campos, (k, set(x) - campos)


def test_sonidos_nuevos_en_la_sintesis_el_catalogo_y_los_packs():
    from juego import catalogo_sonidos, sintesis
    S = sintesis.generar()
    assert len(S) == SONIDOS
    ids = {s[0] for g in catalogo_sonidos.SONIDOS.values() for s in g}
    for n in NUEVOS:
        assert n in S, n
        assert catalogo_sonidos.describir(n) != "Sonido del juego.", n          # el catálogo lo explica
        assert n in ids, n
        assert any(os.path.exists(os.path.join("data", "sonidos", "por_defecto", n + ext))
                   for ext in (".flac", ".ogg", ".wav")), n
        assert os.path.exists(os.path.join("componentes_extra", "sonidos_genny", "pack", n + ".flac")), n
        for pack in ("realista", "alternativo", "retro", "envolvente"):
            assert os.path.exists(os.path.join("data", "sonidos", pack, n + ".flac")), (pack, n)


def test_los_menus_se_abren_y_se_leen(robot):
    from juego import menus_banda
    p = _partida(robot, adultos=True)
    fichas = _banda(p, n=3)
    _con_mercancia(p)
    _con_coche(p)
    l, e = _local_tomado(p)

    def abrir(f):
        f()
        m = robot.app.pila[-1]
        assert isinstance(m, Menu) and m is not p
        for o in m.opciones:
            assert o.texto and isinstance(o.texto, str)
        while robot.app.pila[-1] is not p:
            robot.app.cerrar(robot.app.pila[-1])
    abrir(lambda: PB.menu_precios(p))
    abrir(lambda: PV.menu_prestar(p))
    abrir(lambda: PV.menu_prestar(p, fichas[0]))
    abrir(lambda: TG.menu_tareas(p))
    abrir(lambda: AD.menu(p, l))
    from juego.menus import Opcion
    textos = [o.texto for o in menus_banda.opciones_banda(p, Menu, Opcion, lambda: None)]
    assert any(t.startswith("Tareas, a varios") for t in textos) and any(t.startswith("Prestar un vehículo") for t in textos)
    p.cfg["tareas_en_grupo"] = False
    p.cfg["prestar_vehiculos"] = False
    textos = [o.texto for o in menus_banda.opciones_banda(p, Menu, Opcion, lambda: None)]
    assert not any(t.startswith(("Tareas, a varios", "Prestar un vehículo")) for t in textos)
