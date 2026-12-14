"""Issue 55 (1.8.0): trabajar de dependiente jugándolo, quedarte con un local que tomas y llevarlo en persona."""
import os
import random

import pygame
import pytest

from juego import dependiente as D, locales as L, menus_juego, mundo as M, rutas
from juego.entidades import Jugador
from juego.menus import Menu


@pytest.fixture(autouse=True)
def datos_de_serie():
    yield
    M.cargar_datos()


class Siempre(random.Random):
    """Un azar que siempre sale bien (random() da cero) o siempre mal (da casi uno)."""

    def __init__(self, valor=0.0, semilla=1):
        super().__init__(semilla)
        self.valor = valor

    def random(self):
        return self.valor


def _empezar(robot):
    p = robot.nueva_partida()
    for k, v in dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada").items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    p.j.dinero = 5000
    return p


def _texto(o):
    return o.texto


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    m.i = next(k for k, o in enumerate(m.opciones) if _texto(o).startswith(empieza))
    robot.tecla(pygame.K_RETURN)
    return m


def _cerrar(robot):
    p = robot.p
    while robot.app.pila[-1] is not p:
        robot.app.cerrar(robot.app.pila[-1])


def _atender_bien(t):
    """Atiende al cliente que hay como lo haría alguien que no se equivoca."""
    c = t.cliente
    if c["clase"] == "charlatan":
        t.charla("escuchar")
    elif c["clase"] == "maleducado":
        t.trato("calma")
    elif c["clase"] == "mayor":
        t.ayudar_mayor()
    if c["clase"] == "ladron":
        c["sospecha"] = True
        return t.ladron("policia")
    if not c["ayudado"]:
        for aid, k in c["pide"].items():
            for _ in range(k):
                t.coger(aid)
    t.servir()
    if c["fase"] == "descuento":
        t.descuento(False)
    total = t.total()
    t.decir_precio(total)
    return t.dar_cambio(c["billete"] - c["cobras"])


# ============================================================================ los datos
def test_datos_mostradores_y_clases(robot):
    p = _empezar(robot)
    for clave in ("dependiente", "clientes_tienda", "mostradores", "locales_propios", "tomar_locales", "concesionario_propio", "compradores_coches"):
        assert clave in M.SECCIONES_VIDA and p.datos[clave], clave
    assert {c["clase"] for c in D.clientes(p)} == set(D.CLASES)                     # todos los tipos de cliente de la issue
    assert D.mostrador_de(p, p.lug("tienda_centro"), empleo=True)["id"] == "supermercado"
    assert D.mostrador_de(p, p.lug("tienda_paco"), empleo=True)["id"] == "barrio"
    assert D.mostrador_de(p, p.lug("horno_santelmo"), empleo=True)["id"] == "panaderia"
    assert D.mostrador_de(p, p.lug("ropa_pb"), empleo=True)["id"] == "ropa"
    assert D.mostrador_de(p, p.lug("ferreteria"), empleo=True) is None                 # no vende comida ni ropa
    assert p.tipo_tienda(p.lug("horno_santelmo"))["id"] == "panaderia" and len(p.surtido(p.lug("horno_santelmo"))[0][1]) >= 4
    assert L.clase_de(p, p.lug("bar_puerto"))["id"] == "bar" and L.clase_de(p, p.lug("concesionario"))["id"] == "concesionario"
    assert L.clase_de(p, p.lug("bar_gaviota")) is None and L.clase_de(p, p.lug("lavanderia")) is None
    assert L.clase_de(p, p.lug("sl_bingo"))["id"] == "casino"
    assert "jornada:dependiente" in next(c for c in p.hon_empleos() if c["id"] == "comercio")["cuenta"]
    assert any(x["id"] == "dependiente" for x in p.datos["jornadas"])                  # la jornada rápida, en la oficina de empleo


def test_un_mod_cambia_los_numeros_y_los_clientes(robot):
    p = _empezar(robot)
    D.AJ.configurar({"dependiente": [{"id": "general", "clientes_min": 2, "clientes_max": 2, "extra_contento": 50}]})
    assert D.AJ.entero("clientes_min") == 2 and D.AJ.entero("extra_contento") == 50
    p.datos["clientes_tienda"] = [dict(next(c for c in p.datos["clientes_tienda"] if c["clase"] == "prisa"), id="mod_prisa", peso=100)]
    t = D.Turno(p, p.lug("tienda_centro"), D.mostrador_de(p, p.lug("tienda_centro")), rng=random.Random(3))
    assert t.n == 2
    t.nuevo_cliente()
    assert t.cliente["tipo"]["id"] == "mod_prisa" and t.cliente["clase"] == "prisa"


# ============================================================================ la jornada de dependiente
def test_jornada_jugada_entera_sin_errores(robot):
    p = _empezar(robot)
    l = p.lug("tienda_centro")
    mo = D.mostrador_de(p, l, empleo=True)
    dinero, servicios, dia = p.j.dinero, p.servicios_de("jornada"), p.dia
    t = D.Turno(p, l, mo, rng=random.Random(7))
    vistos = set()
    while True:
        t.nuevo_cliente()
        if not t.cliente:
            break
        vistos.add(t.cliente["clase"])
        _atender_bien(t)
    assert t.atendidos == t.n and t.falta == 0 and t.errores == 0
    texto = D.terminar(p, t)
    assert "Tu nota de hoy" in texto and t.nota() >= D.AJ("nota_buena")
    sueldo = int(mo["sueldo"] * p.mult_trabajo("jornada"))
    assert p.j.dinero - dinero >= sueldo + D.AJ.entero("extra_caja")                # sueldo, caja cuadrada y clientes contentos
    assert p.servicios_de("jornada") >= servicios + 1 + D.AJ.entero("servicio_extra")  # una jornada buena cuenta más para ascender
    assert p.dia > dia or p.reloj > 0


def test_cobrar_de_menos_sale_del_sueldo(robot):
    p = _empezar(robot)
    l = p.lug("tienda_paco")
    p.datos["clientes_tienda"] = [c for c in p.datos["clientes_tienda"] if c["clase"] == "normal"]
    D.AJ.configurar({"dependiente": [{"id": "general", "clientes_min": 1, "clientes_max": 1, "prob_tarea": 0, "propina_max": 0}]})
    t = D.Turno(p, l, D.mostrador_de(p, l), rng=random.Random(2))
    t.nuevo_cliente()
    for aid, k in t.cliente["pide"].items():
        for _ in range(k):
            t.coger(aid)
    t.servir()
    total = t.total()
    assert total in t.opciones_precio()
    texto = t.decir_precio(max(0, total - 1))
    assert "faltan" in texto.lower() or "menos" in texto.lower()
    c = t.cliente
    t.dar_cambio(c["billete"] - c["cobras"])
    assert t.falta == min(1, total)                                                   # cobrar de menos no lo nota el cliente, pero falta en la caja
    dinero = p.j.dinero
    D.terminar(p, t)
    sueldo = int(D.mostrador_de(p, l)["sueldo"] * p.mult_trabajo("jornada"))
    assert p.j.dinero - dinero == sueldo + D.AJ.entero("extra_contento") * t.contentos - t.falta      # sin extra de caja y con lo que falta descontado


def test_dar_cambio_de_menos_el_cliente_lo_reclama(robot):
    p = _empezar(robot)
    l = p.lug("tienda_centro")
    p.datos["clientes_tienda"] = [c for c in p.datos["clientes_tienda"] if c["clase"] == "normal"]
    t = D.Turno(p, l, D.mostrador_de(p, l), rng=random.Random(5))
    t.nuevo_cliente()
    pide = dict(t.cliente["pide"])
    otra = next(a for a in t.arts if a not in pide)
    t.coger(otra)
    assert "no es lo que" in t.servir().lower() or "no, no" in t.servir().lower() or t.errores >= 1        # lo que no pide, lo devuelve
    for aid, k in pide.items():
        for _ in range(k):
            t.coger(aid)
    t.servir()
    t.decir_precio(t.total())
    c = t.cliente
    texto = t.dar_cambio(c["billete"] - c["cobras"] - 1 if c["billete"] > c["cobras"] else 0)
    if c["billete"] > c["cobras"]:
        assert "falta" in texto.lower() or "menos" in texto.lower()
    assert t.falta == 0                                                                # te lo reclama: la caja no pierde


def test_clientes_especiales(robot):
    p = _empezar(robot)
    l = p.lug("tienda_centro")
    mo = D.mostrador_de(p, l)

    def con(clase, semilla=1):
        p.datos["clientes_tienda"] = [c for c in M.cargar_datos()["clientes_tienda"] if c["clase"] == clase]
        t = D.Turno(p, l, mo, rng=random.Random(semilla))
        t.nuevo_cliente()
        return t
    # la persona mayor: acompañarla lo encuentra todo y sube el prestigio
    t = con("mayor")
    antes = p.j.ciudadania
    assert "mostrador" in t.ayudar_mayor()
    assert t.llevas == t.cliente["pide"]
    _atender_bien(t)
    assert t.contentos == 1 and p.j.ciudadania > antes
    # el que pide descuento: dárselo trabajando para otro descuadra la caja
    t = con("descuento")
    for aid, k in t.cliente["pide"].items():
        for _ in range(k):
            t.coger(aid)
    assert t.cliente["clase"] == "descuento"
    t.servir()
    assert t.cliente["fase"] == "descuento"
    t.descuento(True)
    lista = t.total_lista()
    t.decir_precio(t.total())
    c = t.cliente
    t.dar_cambio(c["billete"] - c["cobras"])
    assert t.falta > 0 or lista <= 1
    # el ladrón: llamar a la policía o pararle; dejarle ir se lleva algo
    t = con("ladron", 4)
    t.cliente["sospecha"] = True
    t.rng = Siempre(0.0)
    assert t.ladron_visible() and "policía" in t.ladron("policia").lower()
    assert t.ladrones_parados == 1 and t.merma == 0
    t = con("ladron", 4)
    t.cliente["sospecha"] = True
    t.ladron("dejar")
    assert t.merma > 0 and t.errores == 1
    # el ladrón al que no ves: se va con lo suyo
    t = con("ladron", 6)
    t.rng = Siempre(0.99)
    for _ in range(3):
        t.paso()
    assert not t.cliente["sospecha"]
    # el maleducado y el charlatán
    t = con("maleducado")
    t.trato("echar")
    assert t.cliente is None and t.enfadados == 1
    t = con("charlatan")
    t.charla("escuchar")
    assert t.cliente["charla"] == "escuchar"
    # con prisa: si das demasiados pasos, se va
    t = con("prisa")
    for _ in range(t.cliente["paciencia"] + 1):
        t.paso()
    assert t.cliente is None and t.enfadados == 1


def test_tareas_entre_clientes(robot):
    p = _empezar(robot)
    l = p.lug("tienda_centro")
    t = D.Turno(p, l, D.mostrador_de(p, l), rng=random.Random(9))
    for _ in range(20):
        t._nueva_tarea()
    assert {x["tipo"] for x in t.tareas} == {"reponer", "pedido", "caduca"}
    r = t.tarea("reponer")
    assert "repones" in t.reponer(r["seccion"]).lower() or t.tareas_hechas == 1
    pe = t.tarea("pedido")
    cajas = list(pe["cajas"])
    for aid in cajas:
        t.colocar(0, t.arts[aid][0]["id"])
    assert t.tarea("pedido") is None and t.tareas_mal == 0
    ca = t.tarea("caduca")
    malos = [k for k, x in enumerate(ca["lotes"]) if x["dias"] <= 0]
    while t.tarea("caduca"):
        k = next(k for k, x in enumerate(t.tarea("caduca")["lotes"]) if x["dias"] <= 0)
        t.retirar(ca["seccion"], k)
    assert t.tareas_mal == 0 and t.tareas_hechas >= 2 + len(malos) and not t.tareas


class _NadaCaducado(random.Random):
    """Un azar que nunca pone fechas pasadas: así el juego tiene que elegir él qué lote caduca hoy."""
    def choice(self, seq):
        return 7 if tuple(seq) == (-1, 0, 2, 4, 7) else super().choice(seq)


def test_lo_que_caduca_no_sale_siempre_lo_primero_del_estante(robot):
    p = _empezar(robot)
    l = p.lug("tienda_centro")
    t = D.Turno(p, l, D.mostrador_de(p, l), rng=_NadaCaducado(4))
    t.tareas_ok = ["caduca"]
    puestos = set()
    for _ in range(40):
        t._nueva_tarea()
        lotes = t.tarea("caduca")["lotes"]
        caducan = [k for k, x in enumerate(lotes) if x["dias"] <= 0]
        if len(lotes) > 1:
            assert len(caducan) == 1
            puestos.add(caducan[0])
        t.tareas = []
    assert len(puestos) > 1


def test_la_pantalla_con_teclas_y_la_jornada_rapida(robot):
    p = _empezar(robot)
    l = p.lug("tienda_centro")
    p.j.x, p.j.y = l.x, l.y
    menus_juego.lugar(p, l)
    _elegir(robot, "Trabajar aquí de dependiente")
    pant = robot.app.pila[-1]
    assert isinstance(pant, D.PantallaTurno)
    assert pant.turno.cliente is not None and "pide" in robot.dicho().lower() or "quería" in robot.dicho().lower()
    robot.tecla(pygame.K_TAB)
    assert "pide" in robot.dicho()
    robot.tecla(pygame.K_RIGHT)                                  # a la primera sección
    robot.tecla(pygame.K_RETURN)
    assert robot.app.pila[-1] is not pant                        # sus artículos
    _cerrar(robot)
    assert p.j.jornada_dia == p.dia
    # hoy ya no se puede trabajar otra vez, ni rápida
    dinero = p.j.dinero
    menus_juego.lugar(p, l)
    _elegir(robot, "Jornada rápida de")
    assert p.j.dinero == dinero and "Hoy ya has trabajado" in robot.dicho()
    _cerrar(robot)
    p.j.jornada_dia = 0
    menus_juego.lugar(p, l)
    _elegir(robot, "Jornada rápida de")
    assert p.j.dinero > dinero                                   # la jornada de siempre sigue estando


def test_cuenta_como_turno_del_contrato(robot):
    p = _empezar(robot)
    p.j.ciudadania = 60
    assert p.hon_firmar(next(c for c in p.hon_empleos() if c["id"] == "comercio"))
    l = p.lug("tienda_centro")
    t = D.Turno(p, l, D.mostrador_de(p, l), rng=random.Random(7))
    while True:
        t.nuevo_cliente()
        if not t.cliente:
            break
        _atender_bien(t)
    turnos = p.j.contrato["turnos"]
    D.terminar(p, t)
    assert p.j.contrato["turnos"] == turnos + 1 and p.j.contrato["calidad"][-1] > 50


# ============================================================================ tomar un local
def test_tomar_por_conquista_tributo_y_perderlo(robot):
    p = _empezar(robot)
    l = p.lug("bar_puerto")
    bid = L.barrio_de(p, l)
    p.j.territorios.append(bid)
    antes = p.j.ciudadania
    L.tomar(p, l, "conquista", elegir=False)
    assert L.es_tomado(p, l) and p.j.ciudadania < antes and L.estado(p, l)["barrio_tuyo"]
    L.AJ.configurar({"tomar_locales": [{"id": "general", "represalia_prob": 0}]})
    dinero = p.j.dinero
    L.dia(p, random.Random(1))
    assert p.j.dinero - dinero == L.ingreso(p, l) > 0 and L.ingreso(p, l) == int(L.base(p, l) * L.AJ("tributo_pct") / 100)
    p.j.territorios.remove(bid)                                  # una banda rival reconquista el barrio
    L.dia(p, random.Random(1))
    assert not L.es_tomado(p, l) and "vuelve" in robot.dicho()


def test_tomar_desde_el_menu_y_elegir_llevarlo(robot):
    p = _empezar(robot)
    l = p.lug("tienda_paco")
    p.j.territorios.append(L.barrio_de(p, l))
    p.j.x, p.j.y = l.x, l.y
    menus_juego.lugar(p, l)
    _elegir(robot, "El barrio es de tu banda")
    _elegir(robot, "Quedártelo y llevarlo")
    assert L.estado(p, l)["modo"] == "propio" and robot.app.pila[-1] is p
    menus_juego.lugar(p, l)
    _elegir(robot, "Tu local")
    assert "Es tuyo" in robot.dicho() or isinstance(robot.app.pila[-1], Menu)
    _elegir(robot, "Encargado: no")
    assert L.estado(p, l)["encargado"]
    _cerrar(robot)


def test_presionar_al_dueno(robot):
    p = _empezar(robot)
    l = p.lug("tienda_centro")
    # amenazar: si sale mal, llama a la policía y no te deja entrar
    assert L.amenazar(p, l, Siempre(0.99)) is None and not L.es_tomado(p, l)
    assert p.j.locales_vetados.get(l.id) and p.j.puntos_busqueda > 0
    p.limpiar_busqueda(hablar=False)
    assert L.amenazar(p, l, Siempre(0.0)) is not None
    _cerrar(robot)
    assert L.estado(p, l)["como"] == "amenaza" and L.estado(p, l)["rencor"] == L.AJ("rencor_fuerza")
    # comprar sus deudas
    l2 = p.lug("ropa_pb")
    p.j.dinero = dinero = 50000
    assert L.comprar_deuda(p, l2) is not None
    _cerrar(robot)
    assert dinero - p.j.dinero == L.coste_deuda(p, l2) and L.estado(p, l2)["como"] == "deuda"
    # chantaje: primero hay que averiguar algo
    l3 = p.lug("bar_puerto")
    assert L.chantajear(p, l3, Siempre(0.0)) is None
    assert L.investigar(p, l3, Siempre(0.0))
    assert L.chantajear(p, l3, Siempre(0.0)) is not None
    _cerrar(robot)
    assert L.estado(p, l3)["como"] == "chantaje"


def test_el_bingo_del_caiman_se_queda_sin_dueno(robot):
    p = _empezar(robot)
    l = p.lug("sl_bingo")
    assert not L.sin_dueno(p, l)
    p.completadas.append("s06")                                  # El Caimán, detenido
    assert L.sin_dueno(p, l)
    L.tomar(p, l, "sin_dueno", elegir=False)
    assert L.estado(p, l)["rencor"] == 0


def test_llevarlo_tu_encargado_abandono_y_mejoras(robot):
    p = _empezar(robot)
    l = p.lug("bar_puerto")
    L.tomar(p, l, "deuda", elegir=False)
    L.cambiar_modo(p, l, "propio")
    e = L.estado(p, l)
    normal = L.ingreso(p, l)
    assert normal > L.ingreso(p, l, dict(e, modo="tributo"))           # llevarlo da más que el tributo
    p.dia += L.AJ.entero("abandono_dias") + 2
    abandonado = L.ingreso(p, l)
    assert abandonado < normal
    L.encargado(p, l)
    con_encargado = L.ingreso(p, l)
    assert abandonado < con_encargado < normal                         # el encargado cobra, pero no se descuida
    L.precios(p, l)
    assert e["precios"] == "altos"
    L.mejorar(p, l)
    assert e["nivel"] == 2
    L.empleado(p, l, 1)
    L.horario(p, l)
    assert e["horario"] == "ampliado"


def test_en_persona_se_gana_mas_que_con_encargado(robot):
    p = _empezar(robot)
    l = p.lug("tienda_paco")
    L.tomar(p, l, "deuda", elegir=False)
    L.cambiar_modo(p, l, "propio")
    L.encargado(p, l)
    e = L.estado(p, l)
    con_encargado = L.ingreso(p, l)
    _cerrar(robot)
    pant = L.en_persona(p, l)
    t = pant.turno
    assert t.propio is e
    t.rng, t.n = random.Random(5), 5          # el día, siempre el mismo: con un azar cualquiera, un cliente de descuento enfadado o unas tareas
    genero = dict(e["genero"])                # sin hacer pueden dejar la nota tan baja que no pasa de lo del encargado, aun atendiendo bien
    while True:
        t.nuevo_cliente()
        if not t.cliente:
            break
        _atender_bien(t)
    dinero = p.j.dinero
    D.terminar(p, t)
    assert p.j.dinero - dinero > con_encargado
    assert sum(e["genero"].values()) < sum(genero.values())           # lo vendido sale de tu género
    assert L.coste_genero(p, l, e) > 0
    p.cfg["reparto_negocios"] = "al_momento"                         # como antes: llega al momento (con repartidor, en test_186_clientela)
    L.encargar_genero(p, l)
    assert e["genero"] == {k: D.AJ.entero("genero_tope") for k in e["genero"]}
    assert "Hoy ya lo has llevado" in (L.en_persona(p, l) or robot.dicho())


def test_sin_genero_no_hay_que_vender(robot):
    p = _empezar(robot)
    l = p.lug("bar_puerto")
    L.tomar(p, l, "deuda", elegir=False)
    L.cambiar_modo(p, l, "propio")
    e = L.estado(p, l)
    e["genero"] = {k: 0 for k in e["genero"]}
    mo = L.mostrador_local(p, l)
    assert mo["id"] == "bar"
    t = D.Turno(p, l, mo, propio=e, rng=random.Random(1))
    t.nuevo_cliente()
    aid = next(iter(t.cliente["pide"]))
    assert "no queda" in t.coger(aid).lower()
    assert t.no_hay() and t.cliente is None


def test_negocio_comprado_en_persona(robot):
    p = _empezar(robot)
    l = p.lug("bar_puerto")
    p.j.propiedades.append(l.id)
    p.hon_emp(l)
    ops = L.opciones_negocio(p, l, lambda: None)
    assert ops and ops[0].texto.startswith("Llevarlo hoy en persona")
    pant = L.en_persona(p, l)
    assert pant is not None and L.estado(p, l)["modo"] == "comprado"
    assert not L.tomados(p)                                      # un comprado no cobra dos veces a medianoche


def test_represalias_del_dueno(robot):
    p = _empezar(robot)
    l = p.lug("bar_puerto")
    L.tomar(p, l, "amenaza", elegir=False)
    e = L.estado(p, l)
    # pide ayuda a otra banda: si no lo defiendes a tiempo, lo pierdes
    L._represalia(p, l, e, random.Random(3)) if False else None
    L.AJ.configurar({"tomar_locales": [{"id": "general", "peso_policia": 0, "peso_recuperar": 0, "represalia_prob": 100}]})
    e["rencor"] = 100.0
    L.dia(p, random.Random(1))
    assert e.get("amenaza")
    p.dia = e["amenaza"]["dia"] + 1
    L.AJ.configurar({"tomar_locales": [{"id": "general", "represalia_prob": 0}]})
    L.dia(p, random.Random(1))
    assert not L.es_tomado(p, l)
    # quiere recuperarlo: te ofrece dinero
    L.tomar(p, l, "amenaza", elegir=False)
    e = L.estado(p, l)
    L.AJ.configurar({"tomar_locales": [{"id": "general", "peso_policia": 0, "peso_banda": 0, "represalia_prob": 100}]})
    e["rencor"] = 100.0
    L.dia(p, random.Random(1))
    assert e.get("oferta")
    dinero = p.j.dinero
    L.vender_al_dueno(p, l)
    assert p.j.dinero - dinero == e["oferta"]["euros"] and not L.es_tomado(p, l)
    # va a la policía: multa y, a veces, lo pierdes
    L.tomar(p, l, "amenaza", elegir=False)
    e = L.estado(p, l)
    e["alijo"] = {"marihuana": 5}
    L.AJ.configurar({"tomar_locales": [{"id": "general", "peso_banda": 0, "peso_recuperar": 0, "represalia_prob": 100, "pierde_denuncia": 100, "redada_alijo": 100}]})
    e["rencor"] = 100.0
    dinero = p.j.dinero
    L.dia(p, random.Random(1))
    assert p.j.dinero < dinero + L.ingreso(p, l, e) and not L.es_tomado(p, l) and "multa" in robot.dicho()


def test_defender_el_local(robot):
    p = _empezar(robot)
    l = p.lug("bar_puerto")
    L.tomar(p, l, "amenaza", elegir=False)
    e = L.estado(p, l)
    e["amenaza"] = {"banda": "Los Calaveras", "dia": p.dia + 1}
    L.defender(p, l)
    assert p.mision and p.mision["def"]["id"] == "defensa_local"
    p.mision["def"]["al_completar"]()
    assert "amenaza" not in e and e["rencor"] == 0


def test_tapadera_alijo_y_escondite(robot):
    p = _empezar(robot)
    l = p.lug("bar_puerto")
    L.tomar(p, l, "deuda", elegir=False)
    L.cambiar_modo(p, l, "propio")
    e = L.estado(p, l)
    # guardar mercancía
    p.j.sustancias["marihuana"] = 10
    assert L.guardar_alijo(p, l) == 10 and e["alijo"]["marihuana"] == 10 and p.j.sustancias["marihuana"] == 0
    assert L.sacar_alijo(p, l) == 10 and not e["alijo"]
    # esconderte de la policía
    p.poner_busqueda(2)
    p.j.estrellas = 2
    assert L.esconderse(p, l, Siempre(0.0)) and p.j.estrellas == 0
    # blanquear
    if p.hon_nivel():
        L.tapadera(p, l)
        p.hon()["negro"] = 1000.0
        L.AJ.configurar({"tomar_locales": [{"id": "general", "represalia_prob": 0, "tapadera_riesgo": 0}]})
        L.dia(p, random.Random(1))
        assert p.hon()["negro"] < 1000.0


def test_concesionario_propio(robot):
    p = _empezar(robot)
    p.j.dinero = 200000
    l = p.lug("concesionario")
    L.tomar(p, l, "amenaza", elegir=False)
    L.cambiar_modo(p, l, "propio")
    e = L.estado(p, l)
    mo = min(L.modelos_de(p, l), key=lambda m: m["precio"])
    assert L.comprar_coche(p, l, mo)
    assert e["coches"][0]["coste"] == int(mo["precio"] * L.AJC("compra_pct") / 100)
    # traer uno robado
    v = p.crear_vehiculo(mo["id"], l.x + 3, l.y, 0, None)
    p.ultimo_veh = v
    assert L.traer_robado(p, l) and e["coches"][-1]["robado"] and v not in p.vehiculos
    # un cliente con dinero de sobra, que acepta
    p.datos["compradores_coches"] = [{"id": "rico", "nombre": "Un rico", "peso": 1, "presupuesto_min": 10 ** 7, "presupuesto_max": 10 ** 7, "regatea": 0, "prueba": 100, "entra": ["Entra un rico."]}]
    t = L.TurnoCoches(p, l, e, rng=random.Random(1))
    assert "Busca algo" in t.nuevo()
    assert "probarlo" in t.ensenar(0)
    t.prueba(True)
    assert t.cliente["oferta"]
    t.aceptar()
    assert t.ventas == 1 and t.euros > 0 and len(e["coches"]) == 1
    # el robado: al venderlo, lo pueden descubrir
    L.AJC.configurar({"concesionario_propio": [{"id": "general", "robado_riesgo": 100}]})
    t.nuevo()
    t.ensenar(0)
    if t.cliente.get("quiere_prueba"):
        t.prueba(False)
    t.aceptar()
    assert t.ventas == 1 and p.j.puntos_busqueda > 0 and not e["coches"]


def test_en_un_servidor_no_se_puede_y_se_dice(robot):
    p = _empezar(robot)
    p.en_servidor = True
    l = p.lug("bar_puerto")
    assert "servidor" in L.motivo_no(p, l)
    m = Menu(robot.app, "Bar", [])
    L.opciones_lugar(p, l, m)
    assert any(o.texto.startswith("Quedarte con el local: no se puede en un servidor") for o in m.opciones)
    assert not any(o.texto.startswith("Presionar") for o in m.opciones)
    L.dia(p)                                                     # a medianoche no hace nada


def test_partida_vieja_carga_sin_locales():
    j = Jugador()
    d = j.a_dict()
    d.pop("locales")
    j2 = Jugador()
    j2.de_dict(d)
    assert j2.locales == {}


def test_el_editor_lo_edita_todo():
    from editor import modelo
    from editor.esquema import ESQUEMAS, SECCIONES
    claves = {s[0]: s[2] for s in SECCIONES}
    cat = modelo.Catalogo()
    for clave in ("dependiente", "clientes_tienda", "mostradores", "locales_propios", "tomar_locales", "concesionario_propio", "compradores_coches"):
        assert clave in claves, clave
        campos = {c["k"] for c in ESQUEMAS[claves[clave]]["campos"]}
        for x in cat.elementos_base(clave):
            assert set(x) <= campos, (clave, set(x) - campos)
            for c in ESQUEMAS[claves[clave]]["campos"]:
                if c["t"] == "lista" and isinstance(x.get(c["k"]), list):
                    sub = {s["k"] for s in ESQUEMAS[c["sub"]]["campos"]}
                    for y in x[c["k"]]:
                        assert set(y) <= sub, (clave, c["k"], set(y) - sub)


def test_sonidos_nuevos():
    from juego import catalogo_sonidos, sintesis
    nuevos = ("campanilla_tienda", "escaner_caja", "cliente_contento", "cliente_enfadado", "reponer", "llaves_local")
    s = sintesis.generar()
    claves = {x[0] for g in catalogo_sonidos.SONIDOS.values() for x in g} if isinstance(catalogo_sonidos.SONIDOS, dict) else {x[0] for x in catalogo_sonidos.SONIDOS}
    for n in nuevos:
        assert n in s and len(s[n]) > 1000, n
        assert n in claves, n
        assert os.path.exists(os.path.join(rutas.data("sonidos", "por_defecto"), n + ".flac")), n
        assert os.path.exists(os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack", n + ".flac")), n


def test_escape_dos_veces_termina_la_jornada(robot):
    p = _empezar(robot)
    l = p.lug("ropa_pb")
    pant = D.jornada_jugada(p, l)
    assert pant is not None and pant.turno.mo["id"] == "ropa"
    robot.tecla(pygame.K_ESCAPE)
    assert pant in robot.app.pila and "otra vez" in robot.dicho()
    robot.tecla(pygame.K_RIGHT)                                  # otra tecla: sigues
    robot.tecla(pygame.K_ESCAPE)
    assert pant in robot.app.pila
    dinero = p.j.dinero
    robot.tecla(pygame.K_ESCAPE)
    assert pant not in robot.app.pila and "nota" in robot.dicho().lower() and p.j.dinero >= dinero
