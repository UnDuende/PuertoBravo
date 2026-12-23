"""Lo que hay y lo que pasa alrededor al conducir la carretera (juego/carretera_entorno.py) y lo que se consulta sin parar
(juego/carretera_consultas.py): la hora, la salud y la radio; los puentes, los túneles, los pasos a nivel con su tren y los
cruces, que se juegan de oído y con aviso a tiempo; la lluvia, la noche y el tráfico de frente; y todo con el mando."""
import random

import pygame
import pytest

from juego import carretera as C, carretera_entorno as E, carretera_viaje as CV, config, mundo as M, opciones_dep as dep
from ayudas import partida, texto
from ayudas.menus import cambiar_opciones

OPCIONES = ("carretera_vida", "carretera_esperas", "carretera_tiempo", "carretera_frente")


def _viaje(robot, p, modelo="sedan", elementos=None, auto=False, trayecto=False, **cfg):
    """Un viaje sin sucesos y con el azar fijo. `elementos`: [(tipo, km)], en una nacional llana de 20 km de un carril."""
    C.AJ.n["suceso_cada_km"] = 0
    p.cfg["carretera_trafico"] = "poco"
    p.cfg["carretera_frente"] = "no"
    for k, x in cfg.items():
        p.cfg[k] = x
    x, y = p.pos()
    v = p.crear_vehiculo(modelo, x, y, 0, None)
    p._subir(v, False, callar=True)
    l = p.lug("salida_norte")
    dest = p.lug(l.get("a_lugar"))
    vj = CV.Viaje(p, v, l, dest, p.mapas[dest.mapa], 20.0, azar=random.Random(7), trayecto=trayecto)
    if elementos is not None:
        t = dict(vj.ruta["tramos"][0], ini=0.0, fin=20.0, tipo="nacional", carriles=1, limite=90, pendiente=0, trafico=0.0, contrario=1.0, firme="asfalto")
        vj.ruta["tramos"] = [t]
        vj.ruta["paradas"] = []
        vj.total = vj.ruta["km"] = 20.0
        vj.ruta["elementos"] = [{"tipo": q, "km": km, "largo": C.LARGO_ELEMENTO[q], "nombre": C.nombre_elemento(q)} for q, km in elementos]
        vj.tramo_i = 0
    vj.entorno = E.Entorno(vj, random.Random(3))
    robot.app.abrir(vj)
    if vj.auto != auto and not trayecto:
        vj.alternar_auto(auto)
    return vj


@pytest.fixture
def ajustes():
    """Los números del entorno y de la carretera se quedan como estaban."""
    a, b = dict(E.AJE.n), dict(C.AJ.n)
    yield E.AJE.n
    E.AJE.n.clear()
    E.AJE.n.update(a)
    C.AJ.n.clear()
    C.AJ.n.update(b)


def _hasta(robot, cond, segundos=90, mantener=()):
    for _ in range(segundos * 30):
        if cond():
            return
        robot.frames(1, mantener=mantener() if callable(mantener) else mantener)
    raise AssertionError(robot.dicho()[-900:])


# ====================================================================== las opciones y los datos
def test_las_opciones_estan_en_su_seccion_con_su_ayuda(robot):
    for k in OPCIONES:
        assert config.POR_DEFECTO[k] == config.OPCIONES[k][0] and k in dep.FOTO, k
    partida(robot)
    for k, c in cambiar_opciones(robot, OPCIONES).items():
        assert c.ayuda and len(c.ayuda) > 60 and c.seccion.startswith("Movimiento y conducción"), k


def test_los_elementos_de_las_carreteras_caben_todos_y_a_la_vuelta_estan_en_su_sitio(robot):
    datos = M.cargar_datos()
    for c in datos["carreteras"]:
        ida, vuelta = C.ruta(datos, c["de"], c["a"], 30.0, 1), C.ruta(datos, c["a"], c["de"], 30.0, 1)
        assert len(c["elementos"]) >= 2
        for r in (ida, vuelta):
            puestos = E.elementos(r)
            assert [x["nombre"] for x in puestos] == [x["nombre"] for x in r["elementos"]], c["id"]
            for e in puestos:
                if e["tipo"] in E.DE_ESPERAR:
                    t = next(t for t in r["tramos"] if t["ini"] <= e["ini"] < t["fin"])
                    assert t["carriles"] == 1 and all(abs(q["km"] - e["ini"]) >= E.AJE("separacion_km") for q in r["paradas"])
        a, b = ida["elementos"][0], vuelta["elementos"][-1]
        assert a["nombre"] == b["nombre"] and abs(a["km"] + a["largo"] + b["km"] - 30.0) < 0.01
        assert len(E.elementos(ida, "poca")) < len(E.elementos(ida)) < len(E.elementos(ida, "mucha")) and not E.elementos(ida, "no")
        assert E.elementos(ida, "mucha") == E.elementos(ida, "mucha")


# ====================================================================== consultar sin parar
@pytest.mark.parametrize("trayecto", (False, True))
def test_la_hora_la_salud_y_la_radio_se_consultan_en_marcha(robot, trayecto, monkeypatch):
    p = partida(robot)
    p.reloj, p.dia = 23 * 60 + 30, 4
    vj = _viaje(robot, p, elementos=[], trayecto=trayecto)
    vj.t_mundo = 45 * 60                                         # tres cuartos de hora de viaje: ya es mañana
    manana = p.fecha_txt(5)
    robot.tecla(pygame.K_t)
    assert "Son las 12 y 15 de la madrugada" in robot.dicho() and manana in robot.dicho(), robot.dicho()[-300:]
    assert p.reloj == 23 * 60 + 30 and p.dia == 4                # mirar la hora no la cambia
    robot.tecla(pygame.K_v)
    assert "alud" in robot.app.voz.registro[-1] or "vida" in robot.app.voz.registro[-1], robot.app.voz.registro[-1]
    hechas = []
    monkeypatch.setattr(p.sis.radio_propia, "tecla_r", lambda mayus: hechas.append(mayus))
    monkeypatch.setattr(p.sis.radio_propia, "tecla_alt", lambda k: hechas.append(k) or True)
    robot.tecla(pygame.K_r)
    robot.tecla(pygame.K_r, pygame.KMOD_LSHIFT)
    robot.tecla(pygame.K_r, pygame.KMOD_LALT)
    assert hechas == [False, True, pygame.K_r] and robot.app.pila[-1] is vj


def test_el_menu_del_viaje_tiene_lo_mismo(robot):
    p = partida(robot)
    vj = _viaje(robot, p, elementos=[])
    robot.tecla(pygame.K_ESCAPE)
    ops = {texto(o): o for o in robot.app.pila[-1].opciones}
    for trozo in ("La hora, el día y el cielo", "Cómo estás", "Hambre, sed y sueño", "Radio: ", "Más cosas"):
        assert any(o.startswith(trozo) and ops[o].ayuda for o in ops), (trozo, list(ops))
    next(o for t, o in ops.items() if t.startswith("Más cosas")).accion()
    antes = vj.freno_motor
    next(o for o in robot.app.pila[-1].opciones if "freno motor" in texto(o)).accion()
    assert vj.freno_motor != antes and robot.app.pila[-1] is vj


def test_con_el_mando_se_acelera_y_se_frena_manteniendo_los_gatillos(robot):
    """Antes solo daba un toque de tecla: con el mando no se podía conducir la carretera sin el piloto."""
    p = partida(robot)
    vj = _viaje(robot, p, elementos=[])
    md = robot.app.mando
    md.simulado = True
    vj.vel = 0.0
    md.eje("rt", 1.0)
    robot.frames(60)
    assert vj.vel > 15, vj.vel
    md.eje("rt", 0.0)
    antes = vj.vel
    md.eje("lt", 1.0)
    robot.frames(15)
    assert vj.vel < antes - 5
    md.eje("lt", 0.0)
    robot.frames(2)
    assert not {pygame.K_UP, pygame.K_DOWN} & robot.app.teclas
    md.boton("r3", True)
    md.boton("r3", False)
    assert "Son las" in robot.dicho()


# ====================================================================== puentes y túneles
def test_el_puente_y_el_tunel_se_oyen_y_el_tunel_calla_la_lluvia(robot):
    p = partida(robot)
    p.lluvia = True
    vj = _viaje(robot, p, elementos=[("puente", 3.0), ("tunel", 6.0)])
    vj.km, vj.vel = 2.98, 80.0
    robot.frames(10)
    en = vj.entorno
    assert en.dentro("puente") and "el puente" in robot.dicho() and en.bucles["puente"][0].vol > 0
    assert en.bucles["lluvia"][1] and en.factor_mojado() < 1.0
    antes = robot.app.pila[-1]
    vj.vel = 10.0
    robot.tecla(pygame.K_f)
    assert "no hay arcén" in robot.dicho() and robot.app.pila[-1] is antes
    vj.km, vj.vel = 5.99, 80.0
    robot.frames(10)
    assert en.dentro("tunel") and "Entras en el túnel" in robot.dicho() or "Se cierra el eco" in robot.dicho()
    assert not en.bucles["lluvia"][1] and en.factor_mojado() == 1.0 and not en.bucles["puente"][1]
    vj.km = 7.3
    robot.frames(3)
    assert en.dentro() is None and not en.bucles["tunel"][1] and en.bucles["lluvia"][1]


# ====================================================================== el paso a nivel
@pytest.mark.parametrize("modelo,lluvia", (("sedan", False), ("sedan", True), ("trailer", True)))
def test_el_aviso_del_paso_a_nivel_da_tiempo_a_parar(robot, ajustes, modelo, lluvia):
    """Se oye el aviso, se tarda tres segundos en reaccionar y se frena a fondo: tiene que dar tiempo."""
    ajustes["paso_tren_pct"] = 100
    p = partida(robot)
    p.lluvia = lluvia
    vj = _viaje(robot, p, modelo=modelo, elementos=[("paso_nivel", 10.0)])
    vj.km, vj.vel = 6.0, 100.0 if modelo == "sedan" else 60.0
    e = vj.entorno.lista[0]
    _hasta(robot, lambda: e["estado"] == "cerrado", mantener=(pygame.K_UP,))
    assert "bajan las barreras" in robot.dicho()
    robot.frames(90, mantener=(pygame.K_UP,))
    _hasta(robot, lambda: vj.vel < 1, mantener=(pygame.K_DOWN,))
    assert vj.km < 10.0 and p.j.stats.get("multas_trafico", 0) == 0


def test_parar_ante_la_barrera_esperar_al_tren_y_seguir(robot, ajustes):
    ajustes["paso_tren_pct"] = 100
    p = partida(robot)
    vj = _viaje(robot, p, elementos=[("paso_nivel", 10.0)])
    vj.km, vj.vel = 8.85, 60.0
    en, e = vj.entorno, vj.entorno.lista[0]
    robot.frames(2)
    assert e["estado"] == "cerrado" and en.bucles["campana"][1] == "paso_nivel"
    # se frena para quedar cerca de la barrera
    _hasta(robot, lambda: vj.vel < 1 and 10.0 - vj.km < 0.25 or e["estado"] != "cerrado",
           mantener=lambda: (pygame.K_DOWN,) if en.frenada_km(vj.vel) * 1.2 > 9.9 - vj.km else (pygame.K_UP,))
    assert vj.km < 10.0
    _hasta(robot, lambda: e["estado"] == "libre", mantener=(pygame.K_DOWN,))
    assert "suben las barreras" in robot.dicho() and "Paras ante la barrera" in robot.dicho()
    _hasta(robot, lambda: vj.km > 10.1, mantener=(pygame.K_UP,))
    assert e["estado"] == "hecho" and p.j.stats.get("multas_trafico", 0) == 0 and not en.bucles["campana"][1]


@pytest.mark.parametrize("modo", ("realista", "suave", "no"))
def test_no_parar_en_el_paso_a_nivel_segun_la_opcion(robot, ajustes, modo):
    ajustes["paso_tren_pct"] = 100
    p = partida(robot)
    vj = _viaje(robot, p, elementos=[("paso_nivel", 10.0)], carretera_esperas=modo)
    vj.km, vj.vel = 8.7, 90.0
    e, salud = vj.entorno.lista[0], vj.v.salud
    if modo == "suave":
        _hasta(robot, lambda: vj.vel == 0.0, mantener=(pygame.K_UP,))
        assert vj.km < 10.0 and vj.v.salud == salud and p.j.stats.get("multas_trafico", 0) == 0
        return
    _hasta(robot, lambda: e["estado"] in ("hecho", "libre") and vj.km > 10.0, mantener=(pygame.K_UP,))
    multas = p.j.stats.get("multas_trafico", 0)
    assert (multas == 1 and vj.v.salud < salud) if modo == "realista" else (multas == 0 and vj.v.salud == salud)


# ====================================================================== el cruce
def test_en_el_cruce_se_para_se_espera_el_hueco_y_se_pasa(robot, ajustes):
    p = partida(robot)
    vj = _viaje(robot, p, elementos=[("cruce", 10.0)])
    vj.km, vj.vel = 8.7, 60.0
    en, e = vj.entorno, vj.entorno.lista[0]
    _hasta(robot, lambda: e.get("parado"), mantener=lambda: (pygame.K_DOWN,) if en.frenada_km(vj.vel) * 1.2 > 9.9 - vj.km else (pygame.K_UP,))
    assert e["estado"] == "cerrado" and "Paras en la línea" in robot.dicho()
    _hasta(robot, lambda: e["estado"] == "hueco", mantener=(pygame.K_DOWN,))
    assert "Hay hueco" in robot.dicho()
    salud = vj.v.salud
    _hasta(robot, lambda: vj.km > 10.0, mantener=(pygame.K_UP,))
    assert e["estado"] == "hecho" and vj.v.salud == salud and p.j.stats.get("multas_trafico", 0) == 0


def test_saltarse_el_cruce_es_multa_y_el_hueco_no_dura_siempre(robot, ajustes):
    p = partida(robot)
    vj = _viaje(robot, p, elementos=[("cruce", 10.0)])
    vj.km, vj.vel = 8.7, 90.0
    e = vj.entorno.lista[0]
    _hasta(robot, lambda: vj.km > 10.0, mantener=(pygame.K_UP,))
    assert e["estado"] == "hecho" and p.j.stats.get("multas_trafico", 0) == 1
    vj.entorno.lista = [e2 := dict(e, ini=12.0, fin=12.0, estado="lejos", parado=False)]
    vj.km, vj.vel = 11.9, 0.0
    _hasta(robot, lambda: e2["estado"] == "hueco", mantener=(pygame.K_DOWN,))
    _hasta(robot, lambda: e2["estado"] == "cerrado", mantener=(pygame.K_DOWN,))
    assert "Vienen más coches" in robot.dicho()


@pytest.mark.parametrize("trayecto", (False, True))
@pytest.mark.parametrize("modelo", ("sedan", "trailer"))
def test_el_piloto_y_el_viaje_sin_conducir_paran_solos_y_siguen(robot, ajustes, modelo, trayecto):
    ajustes["paso_tren_pct"] = 100
    p = partida(robot)
    p.lluvia = True
    vj = _viaje(robot, p, modelo=modelo, elementos=[("paso_nivel", 3.0), ("cruce", 6.0)], auto=True, trayecto=trayecto)
    vj.vel, salud = 60.0, vj.v.salud
    _hasta(robot, lambda: vj.km > 6.2, 240)
    assert p.j.stats.get("multas_trafico", 0) == 0 and vj.v.salud == salud, robot.dicho()[-900:]
    assert "Paras ante la barrera" in " ".join(robot.app.voz.registro) and "Hay hueco" in " ".join(robot.app.voz.registro)


# ====================================================================== el tiempo, la noche y los de frente
def test_la_lluvia_alarga_la_frenada_solo_con_su_opcion(robot):
    p = partida(robot)
    vj = _viaje(robot, p, elementos=[])
    seco = vj.entorno.frenada_km(90)
    p.lluvia = True
    assert vj.entorno.frenada_km(90) > seco * 1.3
    p.cfg["carretera_tiempo"] = "oir"
    assert vj.entorno.frenada_km(90) == seco
    robot.frames(2)
    assert vj.entorno.bucles["lluvia"][1]
    p.cfg["carretera_tiempo"] = "no"
    robot.frames(2)
    assert not vj.entorno.bucles["lluvia"][1] and "Llueve" not in vj.entorno.estado_txt()


def test_anochece_por_el_camino(robot):
    p = partida(robot)
    p.reloj = 20 * 60 + 59
    vj = _viaje(robot, p, elementos=[])
    assert not vj.entorno.noche
    vj.t_mundo = 120.0
    robot.frames(2)
    assert vj.entorno.noche and "noche" in robot.dicho() and vj.entorno.bucles["noche"][1] == "amb_noche"
    robot.tecla(pygame.K_RETURN)
    assert "Es de noche" in robot.dicho()


def test_el_que_viene_de_frente_se_oye_llegar_y_pasar_por_la_izquierda(robot):
    p = partida(robot)
    vj = _viaje(robot, p, elementos=[], carretera_frente="normal")
    vj.km, vj.vel = 5.0, 60.0
    vj.frente = {"km": 5.45, "dicho": False, "vel": 80, "que": "un coche", "motor": "motor_coche", "tono": 1.0}
    en = vj.entorno
    robot.frames(2)
    canal, v0 = en.coche["canal"], en.coche["canal"].vol
    robot.frames(6)
    assert canal.pan < 0 and canal.vol > v0
    _hasta(robot, lambda: en.coche is None or en.coche["canal"] is not canal, 20)
    _hasta(robot, lambda: canal.fin or not any(x["canal"] is canal for x in en.pasos), 20)
    p.cfg["carretera_frente"] = "no"
    robot.frames(60)
    assert vj.frente is None


def test_al_llegar_y_al_bajarse_no_queda_nada_sonando(robot):
    p = partida(robot)
    p.lluvia = True
    vj = _viaje(robot, p, elementos=[("puente", 3.0)])
    vj.km, vj.vel = 3.1, 60.0
    robot.frames(5)
    canales = [c for c, _ in vj.entorno.bucles.values() if c is not None]
    assert canales
    vj.callar_fuera()
    robot.frames(10)
    assert all(c.fin for c in canales)
    assert vj.entorno.pasos == [] and vj.entorno.coche is None
