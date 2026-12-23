"""Los trabajos de los que el mundo ya habla (issue 68, 1.8.1): la mina La Esperanza de Monteferro con sus turnos, sus
galerías de oído, la pega, el grisú, los accidentes, la paga (la mejor del juego) y la cooperativa de la historia; el campo
de Villaseca con las faenas de cada estación, el tractor, la recolección, los sacos y la parcela; y el ferry a Isla
Tortuga de pasajero, de marinero y de patrón. Y el contrato fijo de cada sitio, la opción apagada, el servidor, las
partidas antiguas, los datos con el editor y los sonidos."""
import os

import pygame
import pytest

from juego import catalogo_sonidos, faenas as F, menus_juego, menus_trabajos_mundo as MT, mundo as M, rutas, sintesis, trabajos_mundo as TM
from juego.entidades import Jugador
from juego.menus import Menu
from ayudas.menus import cambiar_opcion

NUEVOS = ("jaula_mina", "galeria_mina", "perforadora", "pico_roca", "vagoneta", "crujido_entibado", "alarma_grisu", "derrumbe", "palada_mineral",
          "surco_tierra", "linde_aviso", "varear", "aceitunas_manta", "tijera_vendimia", "saco_cargar", "hojas_rama", "riego",
          "ferry_bocina", "ferry_motor", "megafonia_ferry", "olas_casco", "cabo_amarre", "rampa_ferry")


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    p.lluvia = False
    return p


def _ir(robot, p, ident, hora=None):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    if hora is not None:
        p.reloj = float(hora)
    p.lluvia = False
    p.personas = []
    robot.frames(1)
    return l


def _entrar(robot, p, l):
    menus_juego.lugar(p, l)
    return robot.app.pila[-1]


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


def _textos(robot):
    return [o.texto for o in robot.app.pila[-1].opciones]


def _mina():
    return next(m for m in TM.MINAS if m["id"] == "esperanza")


def _campo():
    return next(c for c in TM.CAMPOS if c["id"] == "villaseca")


def _faena(ident):
    return next(f for f in TM.FAENAS if f["id"] == ident)


def _linea():
    return next(x for x in TM.FERRIS if x["id"] == "tortuga")


def _sin_peligros(t):
    t.t_crujido = t.t_grisu = 1e9


def _galerias(robot, t):
    """Recorre las galerías eligiendo bien en cada cruce."""
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    assert t.fase == "galeria"
    for bueno in list(t.cruces):
        for _ in range(t.pasos):
            robot.tecla(pygame.K_UP)
        assert t.en_cruce
        robot.tecla({-1: pygame.K_LEFT, 0: pygame.K_UP, 1: pygame.K_RIGHT}[bueno])
        assert not t.en_cruce
    for _ in range(t.pasos):
        robot.tecla(pygame.K_UP)
    assert t.fase == "barrenos"


def _tajo(robot, t):
    for _ in range(TM.AJ.entero("mina_barrenos") * TM.AJ.entero("mina_golpes_barreno")):
        robot.tecla(pygame.K_SPACE)
    assert t.fase == "pega"
    robot.tecla(pygame.K_DOWN)
    robot.frames(int(TM.AJ("mina_refugio_s") * 30) + 5)
    assert t.fase == "sanear"
    for _ in range(TM.AJ.entero("mina_golpes_sanear")):
        robot.tecla(pygame.K_SPACE)
    for _ in range(TM.AJ.entero("mina_vagonetas")):
        assert t.fase == "cargar"
        for _ in range(TM.AJ.entero("mina_paladas")):
            robot.tecla(pygame.K_RETURN)
        assert t.fase == "empujar"
        for _ in range(TM.AJ.entero("mina_empujes")):
            robot.tecla(pygame.K_UP)
    assert t.fase == "sube"
    robot.frames(int(TM.AJ("mina_jaula_s") * 15) + 10)


def _bajar(robot, p, turno=0, hora=6 * 60):
    l = _ir(robot, p, "mf_mina", hora)
    m = _entrar(robot, p, l)
    assert isinstance(m, Menu) and m.titulo.startswith("Mina La Esperanza")
    _elegir(robot, "Bajar en el turno " + TM.TURNOS[turno][1])
    t = robot.app.pila[-1]
    assert isinstance(t, F.TurnoMina), t
    _sin_peligros(t)
    return t


# ====================================================================== la mina
def test_la_mina_abre_su_bocamina_con_los_tres_turnos(robot):
    p = _partida(robot)
    l = _ir(robot, p, "mf_mina", 6 * 60)
    m = _entrar(robot, p, l)
    textos = _textos(robot)
    assert m.titulo.startswith("Mina La Esperanza. Es de la Compañía Minera de Belmonte")
    assert [x for x in textos if x.startswith("Bajar en el turno")] == ["Bajar en el turno de mañana, que entra a las 6:00", "Bajar en el turno de tarde, que entra a las 14:00",
                                                                         "Bajar en el turno de noche, que entra a las 22:00"]
    assert any(x.startswith("Firmar el contrato fijo con Compañía Minera de Monteferro") for x in textos)
    assert p.es_trabajo_mundo(l)


def test_un_turno_entero_en_la_mina_se_cobra_con_su_plus(robot):
    p = _partida(robot)
    dinero = p.j.dinero
    t = _bajar(robot, p)
    assert "jaula" in robot.dicho()
    _galerias(robot, t)
    _tajo(robot, t)
    assert robot.app.pila[-1] is p and t.hecho
    esperado, detalle = p.mina_paga(_mina(), TM.TURNOS[0], TM.AJ.entero("mina_vagonetas"))
    assert p.j.dinero - dinero >= esperado - 1 and "plus de peligrosidad" in robot.dicho()
    assert p.j.stats["mina_turnos"] == 1 and p.j.stats["mina_vagonetas"] == TM.AJ.entero("mina_vagonetas") and p.tm_hoy("mina")
    _ir(robot, p, "mf_mina")
    _entrar(robot, p, p.lugares["mf_mina"])
    _elegir(robot, "Bajar en el turno de tarde")
    assert "Hoy ya has bajado a la mina" in robot.dicho()


def test_perderse_en_las_galerias_resta_y_el_cruce_suena_por_donde_hay_que_ir(robot):
    p = _partida(robot)
    t = _bajar(robot, p)
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    for _ in range(t.pasos):
        robot.tecla(pygame.K_UP)
    assert t.en_cruce and t.canales.get("guia") is not None
    bueno = t.cruces[0]
    malo = {-1: pygame.K_RIGHT, 0: pygame.K_LEFT, 1: pygame.K_LEFT}[bueno]
    robot.tecla(malo)
    assert t.errores == 1 and t.en_cruce and ("cerrada" in robot.dicho() or "hundimiento" in robot.dicho())
    euros_bien = p.mina_paga(_mina(), TM.TURNOS[0], 3)[0]
    euros_mal = p.mina_paga(_mina(), TM.TURNOS[0], 3, errores=1)[0]
    assert euros_mal < euros_bien


def test_el_entibado_que_cruje_se_esquiva_con_flecha_abajo_o_hiere(robot):
    p = _partida(robot)
    t = _bajar(robot, p)
    _galerias(robot, t)
    t.t_crujido = 0.0
    robot.frames(2)
    assert t.peligro and t.peligro["tipo"] == "crujido" and "Cruje el entibado" in robot.dicho()
    robot.tecla(pygame.K_DOWN)
    assert t.peligro is None and "Te apartas a tiempo" in robot.dicho()
    salud = p.j.salud = 100.0
    t.t_crujido = 0.0
    robot.frames(int(t.reaccion() * 30) + 10)
    assert p.j.salud < salud and p.j.stats["mina_accidentes"] == 1 and robot.app.pila[-1] is t


def test_chispas_con_grisu_es_un_accidente_grave(robot):
    p = _partida(robot)
    dinero = p.j.dinero
    t = _bajar(robot, p)
    _galerias(robot, t)
    t.t_grisu = 0.0
    robot.frames(2)
    assert t.peligro["tipo"] == "grisu" and "grisú" in robot.dicho()
    robot.tecla(pygame.K_SPACE)
    assert t.hecho and t.grave and robot.app.pila[-1] is p
    assert "Accidente grave" in robot.dicho() and p.j.dinero >= dinero
    h = p.lugares["mf_hospital"]
    assert abs(p.j.x - h.x) < 1 and abs(p.j.y - h.y) < 1


def test_retirarse_del_grisu_y_la_pega_sin_refugio(robot):
    p = _partida(robot)
    t = _bajar(robot, p)
    _galerias(robot, t)
    t.t_grisu = 0.0
    robot.frames(2)
    robot.tecla(pygame.K_DOWN)
    assert t.peligro["retirado"]
    robot.frames(int(TM.AJ("mina_grisu_s") * 30) + 10)
    assert t.peligro is None and "El grisú se ha ido" in robot.dicho()
    for _ in range(TM.AJ.entero("mina_barrenos") * TM.AJ.entero("mina_golpes_barreno")):
        robot.tecla(pygame.K_SPACE)
    assert t.fase == "pega"
    robot.frames(int(TM.AJ("mina_refugio_s") * 30) + 5)
    assert t.hecho and t.grave and "La pega te alcanza" in robot.dicho()


def test_dejar_el_turno_cobra_solo_las_vagonetas_y_el_cansancio_se_descansa(robot):
    p = _partida(robot)
    dinero = p.j.dinero
    t = _bajar(robot, p)
    _galerias(robot, t)
    t.cansancio = 90.0
    robot.tecla(pygame.K_r)
    assert t.cansancio == 90.0 - TM.AJ("mina_descanso") and "recuperas el aliento" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    _elegir(robot, "Dejar el turno")
    assert robot.app.pila[-1] is p and p.j.dinero == dinero and "Dejas el turno a medias" in robot.dicho()


def test_la_mina_es_el_trabajo_mejor_pagado(robot):
    p = _partida(robot)
    dia = p.mina_paga(_mina(), TM.TURNOS[0], TM.AJ.entero("mina_vagonetas"))[0]
    noche = p.mina_paga(_mina(), TM.TURNOS[2], TM.AJ.entero("mina_vagonetas"))[0]
    assert noche > dia > 600
    otros = [int(TM._num(x, "paga_patron")) for x in TM.FERRIS] + [600]           # el camión, lo más que pagaba un servicio
    assert dia > max(otros)
    sueldos = [int(TM._num(pu, "sueldo")) for c in p.hon_empleos() for pu in c["puestos"]]
    mina = p.hon_empleo("mineria")
    assert max(int(TM._num(pu, "sueldo")) for pu in mina["puestos"]) == max(sueldos)


def test_la_huelga_piquete_o_esquirol(robot):
    p = _partida(robot)
    p.completadas.append("t01")
    l = _ir(robot, p, "mf_mina", 6 * 60)
    m = _entrar(robot, p, l)
    textos = _textos(robot)
    assert "Los mineros están en huelga" in m.titulo and not any(x.startswith("Bajar") for x in textos)
    prestigio = p.j.ciudadania
    _elegir(robot, "Unirte al piquete")
    assert p.j.ciudadania > prestigio and p.tm()["huelga"] == "piquete" and "piquete" in robot.dicho()
    _elegir(robot, "Cruzar el piquete")
    _elegir(robot, "Sí, cruzar")
    assert p.tm()["huelga"] == "esquirol" and any(x.startswith("Bajar en el turno") for x in _textos(robot))
    assert p.mina_paga(_mina(), TM.TURNOS[0], 3)[0] > 0 and "esquiroles" in p.mina_paga(_mina(), TM.TURNOS[0], 3)[1]


def test_con_la_cooperativa_mejoran_la_paga_la_nomina_y_la_seguridad(robot):
    p = _partida(robot)
    antes = p.mina_paga(_mina(), TM.TURNOS[0], 3)[0]
    c = p.hon_empleo("mineria")
    nomina = p.hon_sueldo_puesto(c, c["puestos"][0])
    p.completadas += ["t01", "t06"]
    assert p.mina_estado(_mina()) == "cooperativa" and p.mina_empresa(_mina()) == "la Cooperativa Minera La Esperanza"
    assert p.mina_paga(_mina(), TM.TURNOS[0], 3)[0] > antes and p.hon_sueldo_puesto(c, c["puestos"][0]) > nomina
    assert p.mina_riesgo(_mina()) < 1.0
    l = _ir(robot, p, "mf_mina", 6 * 60)
    _entrar(robot, p, l)
    assert any("la mina es de quien la trabaja" in x for x in _textos(robot))
    t = _bajar(robot, p)
    assert t.estado_mina == "cooperativa" and t.reaccion() > TM.AJ("mina_reaccion_s")


def test_el_contrato_de_la_mina_cuenta_cada_turno(robot):
    p = _partida(robot)
    l = _ir(robot, p, "mf_mina", 6 * 60)
    _entrar(robot, p, l)
    _elegir(robot, "Firmar el contrato fijo")
    assert p.j.contrato and p.j.contrato["empleo"] == "mineria"
    robot.app.cerrar(robot.app.pila[-1])
    t = _bajar(robot, p)
    _galerias(robot, t)
    _tajo(robot, t)
    assert p.j.contrato["turnos"] == 1
    from juego import menus_honrado as MH
    c = p.hon_empleo("mineria")
    assert "turnos en la mina" in MH.cuenta_txt(p, c)
    ops = MH.opciones_ir_a_trabajar(p, c)
    assert ops and ops[0].texto == "Ir a hacer un turno: turnos en la mina, en Mina La Esperanza"


def test_el_turno_que_no_llega_y_la_espera(robot):
    p = _partida(robot)
    p.reloj = 12 * 60.0                                   # a mediodía, el turno de las seis ni se espera ni se alcanza
    assert p.mina_espera(TM.TURNOS[0]) is None
    p.reloj = 3 * 60.0
    assert p.mina_espera(TM.TURNOS[0]) == 180
    p.reloj = 6 * 60 + 30.0
    assert p.mina_espera(TM.TURNOS[0]) == 0
    p.reloj = 10 * 60.0
    assert p.mina_espera(TM.TURNOS[0]) is None and p.mina_turno_motivo(_mina(), TM.TURNOS[0])
    p.reloj = 4 * 60.0
    t = _bajar(robot, p, hora=4 * 60)
    assert int(p.reloj) == 6 * 60 and "Esperas en la bocamina" in robot.dicho()


# ====================================================================== el campo
def _a_la_cooperativa(robot, p, dia, confia=True):
    if confia and "v01" not in p.completadas:
        p.completadas.append("v01")
    p.dia = dia
    return _ir(robot, p, "vs_cooperativa", 9 * 60)


def test_las_faenas_cambian_con_la_estacion_y_la_lluvia(robot):
    p = _partida(robot)
    _a_la_cooperativa(robot, p, 1)                                # otoño
    assert TM.estacion(p) == "otoño"
    ids = [f["id"] for f, _ in p.faenas_hoy(_campo())]
    assert ids == ["arar", "vendimia", "sacos"]
    p.dia = 8                                                    # invierno
    assert [f["id"] for f, _ in p.faenas_hoy(_campo())] == ["aceituna", "sacos"]
    p.dia = 22                                                   # verano
    assert [f["id"] for f, _ in p.faenas_hoy(_campo())] == ["cosechar", "sacos"]
    p.lluvia = True
    motivos = dict((f["id"], m) for f, m in p.faenas_hoy(_campo()))
    assert "barro" in motivos["cosechar"] and not motivos["sacos"]


def test_anselmo_no_se_fia_hasta_su_mision(robot):
    p = _partida(robot)
    l = _a_la_cooperativa(robot, p, 1, confia=False)
    m = _entrar(robot, p, l)
    assert m.titulo.startswith("Cooperativa agrícola. Es otoño y no llueve")
    textos = _textos(robot)
    assert "no se fía" in textos[0] and any(x.startswith("Arar con el tractor. Hoy no") for x in textos)
    euros_forastero = p.campo_paga(_campo(), _faena("sacos"), 8)[0]
    p.completadas.append("v01")
    assert p.campo_paga(_campo(), _faena("sacos"), 8)[0] > euros_forastero


def test_arar_siguiendo_el_surco_de_oido(robot):
    p = _partida(robot)
    l = _a_la_cooperativa(robot, p, 1)
    dinero = p.j.dinero
    _entrar(robot, p, l)
    _elegir(robot, "Arar con el tractor")
    t = robot.app.pila[-1]
    assert isinstance(t, F.FaenaTractor) and "surcos" in robot.dicho()
    for _ in range(t.surcos):
        while t.largo - t.s > TM.AJ("campo_cabecera") - 1:
            robot.frames(3)
            if t.x > 0.15:
                robot.tecla(pygame.K_LEFT)
            elif t.x < -0.15:
                robot.tecla(pygame.K_RIGHT)
        robot.tecla(pygame.K_RETURN)
    assert t.hecho and robot.app.pila[-1] is p and p.j.dinero > dinero
    assert t.calidad() > 0.7 and p.j.stats["jornales_campo"] == 1 and p.tm_hoy("campo")


def test_el_tractor_avisa_de_la_linde_y_del_ribazo(robot):
    p = _partida(robot)
    t = F.FaenaTractor(p, _campo(), _faena("arar"), semilla=1)
    robot.app.abrir(t)
    t.x = TM.AJ("campo_margen") + 0.2
    robot.frames(30)
    assert t.mal > 0
    robot.tecla(pygame.K_RETURN)
    assert "Todavía no" in robot.dicho()
    t.s = t.largo + 5
    robot.frames(1)
    assert t.ribazos == 1 and t.n == 1 and "ribazo" in robot.dicho()


def test_varear_la_aceituna_rama_a_rama(robot):
    p = _partida(robot)
    l = _a_la_cooperativa(robot, p, 8)
    _entrar(robot, p, l)
    _elegir(robot, "Varear la aceituna")
    t = robot.app.pila[-1]
    assert isinstance(t, F.FaenaRecoleccion)
    while not t.hecho:
        if t.manta:
            robot.tecla(pygame.K_RETURN)
            continue
        r = t.ramas[0]
        while t.pos != r:
            robot.tecla(pygame.K_LEFT if r < t.pos else pygame.K_RIGHT)
        robot.tecla(pygame.K_SPACE)
    assert t.kg > 0 and t.fallos == 0 and p.j.stats["kilos_recogidos"] > 0 and robot.app.pila[-1] is p


def test_vendimiar_con_el_cubo_y_fallar_una_rama(robot):
    p = _partida(robot)
    t = F.FaenaRecoleccion(p, _campo(), _faena("vendimia"), semilla=3)
    robot.app.abrir(t)
    r = t.ramas[0]
    t.pos = 1 if r != 1 else -1
    robot.tecla(pygame.K_SPACE)
    assert t.fallos == 1 and "Ahí no hay fruto" in robot.dicho()
    t.en_cubo = TM.AJ("campo_cubo_kg")
    robot.tecla(pygame.K_SPACE)
    assert "El cubo va lleno" in robot.dicho()
    robot.tecla(pygame.K_RETURN)
    assert t.en_cubo == 0


def test_cargar_sacos_y_el_tiron_de_espalda(robot):
    p = _partida(robot)
    t = F.FaenaSacos(p, _campo(), _faena("sacos"))
    robot.app.abrir(t)
    dinero = p.j.dinero
    t.cansancio = TM.AJ("campo_espalda")
    salud = p.j.salud
    robot.tecla(pygame.K_SPACE)
    assert p.j.salud < salud and "espalda" in robot.dicho()
    for k in range(t.total):
        if t.estado == "suelo":
            robot.tecla(pygame.K_SPACE)
        for _ in range(TM.AJ.entero("campo_pasos_remolque")):
            robot.tecla(pygame.K_UP)
        robot.tecla(pygame.K_RETURN)
    assert t.hecho and t.hechos == t.total and p.j.dinero > dinero


# ====================================================================== la parcela
def test_la_parcela_de_la_siembra_a_la_venta(robot):
    p = _partida(robot)
    l = _a_la_cooperativa(robot, p, 15)                           # primavera
    p.j.dinero = 1000
    p.cfg["sanidad_cultivos"] = "no"                              # sin plagas al azar: el suelo y las plagas, en test_campo_cultivos.py
    p.cfg["desastres_campo"] = "no"                               # ni heladas ni granizo, que se llevan parte de la cosecha
    _entrar(robot, p, l)
    _elegir(robot, "Tu parcela")
    _elegir(robot, "Alquilar una parcela")
    assert p.parcela_tiene() and p.j.dinero == 1000 - _campo()["parcela_precio"]
    _elegir(robot, "Sembrar")
    _elegir(robot, "tomates")
    c = p.parcela_cultivo()
    assert c and c["id"] == "tomate" and "Siembras tomates" in robot.dicho()
    for _ in range(int(c["dias"])):
        p.dia += 1
        p.lluvia = False
        p._parcela_dia()
        p.parcela_regar()
        p.parcela_escardar()
    assert p.parcela_lista() and "para cosechar" in robot.dicho()
    p.parcela_cosechar()
    kg = p.parcela()["kg"]
    assert kg >= c["kg"] * 0.9 and p.parcela_cultivo() is None
    dinero = p.j.dinero
    assert p.parcela_vender_todo(_campo()) > 0 and p.j.dinero > dinero and p.parcela()["kg"] == 0


def test_la_parcela_se_seca_sin_riego_y_la_lluvia_riega(robot):
    p = _partida(robot)
    p.dia = 15
    p.j.dinero = 1000
    p.parcela_alquilar(_campo())
    p.parcela_sembrar(next(c for c in TM.CULTIVOS if c["id"] == "tomate"))
    pa = p.parcela()
    pa["agua"] = 10.0
    p.dia += 1
    p._parcela_dia()
    assert pa["salud"] < 100 and "seca" in robot.dicho()
    p.lluvia = True
    p.dia += 1
    p._parcela_dia()
    assert pa["agua"] > 10


def test_sin_renovar_se_pierde_la_parcela(robot):
    p = _partida(robot)
    p.dia = 15
    p.j.dinero = 1000
    p.parcela_alquilar(_campo())
    hasta = p.parcela()["hasta"]
    p.dia = hasta
    p._parcela_dia()
    assert "Mañana se acaba el alquiler" in robot.dicho()
    p.dia = hasta + 1
    p._parcela_dia()
    assert not p.parcela_tiene() and "se la da a otro" in robot.dicho()


def test_fuera_de_su_estacion_el_cultivo_sufre(robot):
    p = _partida(robot)
    p.dia = 15
    p.j.dinero = 1000
    p.parcela_alquilar(_campo())
    p.parcela_sembrar(next(c for c in TM.CULTIVOS if c["id"] == "tomate"))
    p.dia = 8                                                    # invierno
    pa = p.parcela()
    pa.update(agua=100.0, hierba=0.0, salud=100.0)
    p._parcela_dia()
    assert pa["salud"] < 100


# ====================================================================== el ferry
def test_la_terminal_tiene_su_horario_y_el_ultimo_sale_a_medianoche(robot):
    p = _partida(robot)
    l = _ir(robot, p, "ferry", 23 * 60 + 30)
    m = _entrar(robot, p, l)
    textos = _textos(robot)
    assert m.titulo.startswith("Terminal del ferry")
    assert textos[0] == "Billete del Ciudad de Poniente a las 0:00 hacia Muelle de Isla Tortuga, dentro de 30 minutos: 18 euros"
    assert any(x.startswith("Horario de la línea de Isla Tortuga: salidas a las 0:00, 8:00, 12:00, 16:00, 20:00") for x in textos)
    assert any(x.startswith("Trabajar de marinero") for x in textos) and any(x.startswith("Llevar el ferry de patrón") and "Te falta la licencia" in x for x in textos)


def test_de_pasajero_a_isla_tortuga_y_vuelta(robot):
    p = _partida(robot)
    p.cfg["viajes_trayecto"] = False             # llegar al momento: la travesía por partes se juega en la prueba de abajo
    l = _ir(robot, p, "ferry", 11 * 60 + 50)
    p.j.dinero = 100
    _entrar(robot, p, l)
    _elegir(robot, "Billete del Ciudad de Poniente a las 12:00")
    assert p.mundo.id == "isla_tortuga" and p.j.dinero == 82 and robot.app.pila[-1] is p
    assert "Muelle de Isla Tortuga" in robot.dicho() and p.j.stats["ferris"] == 1
    m = _entrar(robot, p, p.lugares["it_muelle"])
    assert any(x.startswith("Billete del Ciudad de Poniente") and "hacia Terminal del ferry" in x for x in _textos(robot))
    _elegir(robot, "Billete del Ciudad de Poniente")
    assert p.mundo.id == "puerto_bravo"


def test_la_travesia_de_pasajero_se_vive_por_partes(robot):
    p = _partida(robot)
    _ir(robot, p, "ferry", 7 * 60 + 55)
    p.j.dinero = 100
    MT.travesia(p, _linea(), "ida")
    c = robot.app.pila[-1]
    assert isinstance(c, MT.Travesia)
    for _ in range(60):
        cima = robot.app.pila[-1]
        if isinstance(cima, Menu):
            _elegir(robot, "Tomar un café")
            continue
        if cima is p:
            break
        robot.tecla(pygame.K_RETURN)
        robot.frames(1)
    assert p.mundo.id == "isla_tortuga" and p.j.dinero == 100 - TM.AJ.entero("ferry_cafe")
    dicho = robot.dicho()
    assert "bienvenida a bordo del Ciudad de Poniente" in dicho and "cafetería" in dicho and "en breves momentos llegaremos" in dicho


def test_de_marinero_las_voces_del_contramaestre(robot):
    p = _partida(robot)
    _ir(robot, p, "ferry", 7 * 60 + 55)
    dinero = p.j.dinero
    t = F.TurnoMarinero(p, _linea(), "ida", semilla=5)
    robot.app.abrir(t)
    for _ in range(3000):
        if t.hecho:
            break
        if t.orden is not None:
            robot.tecla(t.orden[1])
        elif t.suceso is not None:
            s = t.suceso
            robot.tecla(pygame.K_RETURN if s["tipo"] == "mareado" else (pygame.K_LEFT if s["lado"] < 0 else pygame.K_RIGHT) if s["tipo"] == "hombre_agua" else pygame.K_SPACE)
        elif t.fase == "amarrar":
            import math
            if abs(math.sin(t.fase_bolardo)) < 0.2:
                robot.tecla(pygame.K_SPACE)
        robot.frames(1)
    assert t.hecho and t.mal == 0 and t.bien >= TM.AJ.entero("marinero_ordenes")
    assert p.mundo.id == "isla_tortuga" and p.j.dinero - dinero >= int(_linea()["paga_marinero"])
    assert p.j.stats["travesias_marinero"] == 1


def test_de_patron_hace_falta_la_licencia_y_se_atraca_despacio(robot):
    p = _partida(robot)
    l = _ir(robot, p, "ferry", 7 * 60 + 55)
    _entrar(robot, p, l)
    _elegir(robot, "Llevar el ferry de patrón")
    assert "licencia de patrón de pasaje" in robot.dicho() and robot.app.pila[-1] is not p
    robot.app.cerrar(robot.app.pila[-1])
    p.j.titulos["patron"] = {"s": 5, "ok": 1}
    dinero = p.j.dinero
    t = F.PuenteFerry(p, _linea(), "ida", semilla=2)
    robot.app.abrir(t)
    t.t_velero = 1e9
    anunciado = False
    for _ in range(30 * 400):
        if t.hecho:
            break
        t.y = 0.0
        t.rumbo = 0.0
        canal = TM.AJ("patron_canal")
        objetivo = 2 if (t.L - t.d < canal or t.d < canal + 900) else 4
        if t.d < 250:
            objetivo = 1
        if t.mando < objetivo:
            robot.tecla(pygame.K_UP)
        elif t.mando > objetivo:
            robot.tecla(pygame.K_DOWN)
        if not anunciado and t.d < TM.AJ("patron_megafonia"):
            robot.tecla(pygame.K_a)
            anunciado = True
        robot.frames(1)
    assert t.hecho and p.mundo.id == "isla_tortuga" and t.multas == 0, (t.faltas, t.d, t.v)
    assert p.j.dinero > dinero and p.j.stats["travesias_patron"] == 1


def test_el_puente_multa_el_canal_y_el_golpe_al_muelle(robot):
    p = _partida(robot)
    _ir(robot, p, "ferry", 7 * 60 + 55)
    p.j.titulos["patron"] = {"s": 5, "ok": 1}
    t = F.PuenteFerry(p, _linea(), "ida", semilla=2)
    robot.app.abrir(t)
    t.y = TM.AJ("patron_ancho") + 10
    robot.frames(2)
    assert t.multas == TM.AJ.entero("patron_multa_canal") and "canal" in robot.dicho()
    t.d, t.v, t.mando = 1.0, 10.0, t.N
    robot.frames(3)
    assert t.hecho and "golpe" in ",".join(t.faltas)


# ====================================================================== opción, servidor, partidas, datos y sonidos
def test_en_un_servidor_no_se_trabaja_pero_se_viaja(robot):
    p = _partida(robot)
    l = _ir(robot, p, "mf_mina", 6 * 60)
    p.en_servidor = True
    try:
        assert "servidor" in p.tm_motivo()
        _entrar(robot, p, l)
        _elegir(robot, "Bajar en el turno de mañana")
        assert "servidor en línea" in robot.dicho() and not isinstance(robot.app.pila[-1], F.TurnoMina)
        terminal = p.lugares["ferry"]
        ops = MT.opciones_ferry(p, terminal)
        billete = next(o for o in ops if o.texto.startswith("Billete del Ciudad de Poniente"))
        marinero = next(o for o in ops if o.texto.startswith("Trabajar de marinero"))
        marinero.accion()
        assert "servidor en línea" in robot.dicho()
        llamadas = []
        MT.travesia, antes = (lambda *a: llamadas.append(a)), MT.travesia
        try:
            p.j.dinero = 100
            billete.accion()
        finally:
            MT.travesia = antes
        assert llamadas and p.j.dinero == 82                        # el billete sí: como el del autobús
        p.parcela_alquilar(_campo())
        assert not p.parcela_tiene() and "servidor" in robot.dicho()
    finally:
        p.en_servidor = False


def test_con_la_opcion_apagada_son_lo_que_eran(robot):
    p = _partida(robot, trabajos_mundo=False)
    l = _ir(robot, p, "mf_mina", 6 * 60)
    _entrar(robot, p, l)
    assert robot.app.pila[-1] is p and not p.es_trabajo_mundo(l)
    l = _ir(robot, p, "ferry", 12 * 60)
    _entrar(robot, p, l)
    assert robot.app.pila[-1] is p and "El último barco sale a medianoche" in robot.dicho()
    from juego import config
    assert config.POR_DEFECTO["trabajos_mundo"] is True
    r = cambiar_opcion(robot, "trabajos_mundo")
    assert r.texto_antes.startswith("Trabajos de la mina, el campo y el ferry") and r.antes is False and r.despues is True


def test_la_partida_guarda_los_oficios_y_una_anterior_carga_sin_nada(robot):
    p = _partida(robot)
    p.dia = 15
    p.j.dinero = 1000
    p.parcela_alquilar(_campo())
    j = Jugador()
    j.de_dict(p.j.a_dict())
    assert j.oficios["parcela"]["hasta"] == p.parcela()["hasta"]
    viejo = Jugador().a_dict()
    viejo.pop("oficios")
    j = Jugador()
    j.de_dict(viejo)
    assert j.oficios == {}
    p.j.oficios = {}
    assert p.tm()["hoy"] == {} and not p.parcela_tiene()
    p.dia_trabajos_mundo()


def test_los_datos_traen_todo_y_el_editor_lo_edita():
    d = M.cargar_datos(con_mods=False, traducir=False)
    for clave in M.SECCIONES_TRABAJOS_MUNDO:
        assert d[clave], clave
    lugares = {l["id"] for m in d["mapas"] for l in m.get("lugares", [])} | {l["id"] for l in d.get("lugares", []) if isinstance(l, dict)}
    for x in d["minas"] + d["campos"]:
        assert x["lugar"] in lugares
    for x in d["lineas_ferry"]:
        assert x["origen"] in lugares and x["destino"] in lugares
    assert {"mineria", "campo", "naviera"} <= {c["id"] for c in d["empleos_fijos"]} and "patron" in {t["id"] for t in d["titulos"]}
    from editor import esquema
    claves = [s[0] for s in esquema.SECCIONES]
    tipos = (("trabajos_mundo", "ajuste_trabajos_mundo"), ("minas", "mina"), ("campos", "campo_coop"), ("faenas_campo", "faena_campo"),
             ("cultivos", "cultivo"), ("lineas_ferry", "linea_ferry"))
    for clave, tipo in tipos:
        assert clave in claves and tipo in esquema.ESQUEMAS, clave
    campos = {cp["k"] for cp in esquema.ESQUEMAS["ajuste_trabajos_mundo"]["campos"]}
    serie = M._leer_json(os.path.join(rutas.DATOS, "trabajos_mundo.json"))["trabajos_mundo"][0]
    assert set(serie) <= campos and set(TM.AJ._n) | set(TM.AJ._l) <= set(serie)
    for clave, tipo in tipos[1:]:
        ks = {cp["k"] for cp in esquema.ESQUEMAS[tipo]["campos"]}
        for x in d[clave]:
            assert set(x) <= ks, (tipo, set(x) - ks)
    ks = {cp["k"] for cp in esquema.ESQUEMAS["empleo_fijo"]["campos"]}
    assert {"mejora_mision", "mejora_pct"} <= ks
    from editor.modelo import Catalogo
    assert Catalogo.opciones.__code__.co_consts                           # las referencias nuevas: estaciones y contratos


def test_un_mod_cambia_una_linea_del_ferry_por_id(robot):
    d = M.cargar_datos(con_mods=False, traducir=False)
    d["lineas_ferry"] = [dict(x, precio=5) if x["id"] == "tortuga" else x for x in d["lineas_ferry"]]
    TM.configurar(d)
    try:
        assert _linea()["precio"] == 5
    finally:
        M.cargar_datos()


def test_los_sonidos_nuevos_estan_en_todos_los_packs_y_en_genny(robot):
    p = _partida(robot)
    S = sintesis.generar()
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    genny = os.path.join(raiz, "componentes_extra", "sonidos_genny", "pack")
    for n in NUEVOS:
        assert n in S and n in p.mez.sonidos and n in catalogo_sonidos.FICHAS and not catalogo_sonidos.es_orientacion(n), n
        for pack in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
            assert os.path.exists(os.path.join(rutas.PACKS, pack, n + ".flac")), (pack, n)
        assert os.path.exists(os.path.join(genny, n + ".flac")), n
    for n in ("galeria_mina", "perforadora", "alarma_grisu", "surco_tierra", "ferry_motor", "olas_casco"):
        assert sintesis.es_bucle(n), n
    assert sintesis.VERSION_CACHE >= 35


def test_las_teclas_de_las_faenas_estan_en_la_ayuda(robot):
    from juego import ayuda
    teclas = [t for t, _ in ayuda.TECLAS_FAENA]
    assert {"N", "R", "F1", "H", "A", "W"} <= set(teclas)
    p = _partida(robot)
    t = F.TurnoMina(p, _mina(), TM.TURNOS[0])
    robot.app.abrir(t)
    robot.tecla(pygame.K_F1)
    assert "grisú" in robot.dicho() and "Tabulador" in robot.dicho()
    robot.tecla(pygame.K_TAB)
    assert "jaula" in robot.dicho()
