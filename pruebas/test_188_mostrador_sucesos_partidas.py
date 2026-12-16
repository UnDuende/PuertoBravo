"""Del foro (mensajes 1306 y 1319): la paciencia de los clientes cuando atiendes tú detrás del mostrador, el vehículo que
se para cuando pasa algo cerca y borrar una partida guardada desde Cargar partida. Jugado como una persona: flechas por
las secciones de la tienda, Intro en los menús; y con las opciones puestas en «no», el juego de siempre."""
import json
import os
import random

import pygame

from juego import config, dependiente as D, menus_juego as MJ, menus_partidas, opciones_dep, rutas, sucesos_volante as SV
from juego.menus import Menu
from ayudas import partida, elegir, texto
from ayudas.menus import cambiar_opcion

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ====================================================================== las opciones
def test_las_opciones_estan_en_su_sitio_con_su_ayuda(robot):
    assert config.POR_DEFECTO["paciencia_clientes"] == "normal"
    assert config.OPCIONES["paciencia_clientes"] == ["normal", "poca", "mucha", "sin_prisa"]
    assert config.POR_DEFECTO["sucesos_volante"] == "despacio"
    assert config.OPCIONES["sucesos_volante"] == ["despacio", "piloto", "no"]
    assert "paciencia_clientes" in opciones_dep.FOTO                 # cambia las reglas: viaja con la partida
    robot.nueva_partida()
    c = cambiar_opcion(robot, "paciencia_clientes")
    assert "Vida, reputación" in c.seccion and "caña" in c.ayuda and "sin prisa" in c.ayuda
    c = cambiar_opcion(robot, "sucesos_volante", con={"sucesos": True})
    assert "Movimiento" in c.seccion and "piloto" in c.ayuda and "radar" in c.ayuda


def test_los_datos_y_el_editor_traen_lo_nuevo():
    with open(os.path.join(rutas.DATOS, "vida.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["ajuste_sucesos_volante"][0]) == set(SV.AJ._n) | set(SV.AJ._l) | {"id"}
    dep = d["dependiente"][0]
    for k in ("paciencia_por_articulo", "paciencia_recorrido_pct", "paciencia_poca_pct", "paciencia_mucha_pct", "frases_ultimo_aviso"):
        assert k in dep, k
    from editor import esquema
    assert any(s[0] == "ajuste_sucesos_volante" for s in esquema.SECCIONES)
    campos = {cp["k"] for cp in esquema.ESQUEMAS["ajuste_dependiente"]["campos"]}
    assert {"paciencia_por_articulo", "paciencia_recorrido_pct", "paciencia_poca_pct", "paciencia_mucha_pct", "frases_ultimo_aviso"} <= campos
    carpetas = [os.path.join(RAIZ, "data", "sonidos", x) for x in ("por_defecto", "realista", "alternativo", "retro", "envolvente")]
    carpetas += [os.path.join(RAIZ, "componentes_extra", x, "pack") for x in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia")]
    for c in carpetas:
        assert os.path.exists(os.path.join(c, "cliente_impaciente.flac")), c


# ====================================================================== la paciencia de los clientes
def _turno(robot, **opciones):
    p = partida(robot, dinero=1000, **opciones)
    l = p.lug("tienda_centro")
    return p, D.Turno(p, l, D.mostrador_de(p, l, empleo=True), rng=random.Random(4))


def _cliente(t, clase, pide):
    """Un cliente de esa clase que pide eso: {posición de la sección: cuántos}."""
    tipo = next(c for c in D.clientes(t.p) if c.get("clase", "normal") == clase)
    arts = {k: arts[0]["id"] for k, (s, arts) in enumerate(t.secciones)}
    pedido = {arts[k]: n for k, n in pide.items()}
    t.cliente = {"tipo": tipo, "clase": clase, "pide": pedido, "paciencia": t.paciencia_de(tipo, clase, pedido), "pasos": 0, "fase": "pide",
                 "errores": 0, "charla": None, "trato": None, "descuento": None, "ayudado": False, "sospecha": False, "robado": None,
                 "aviso": False, "ultimo_aviso": False}
    return t.cliente


def test_quien_pide_mas_y_mas_lejos_espera_mas(robot):
    p, t = _turno(robot)
    assert len(t.secciones) >= 3
    uno = _cliente(t, "normal", {0: 1})["paciencia"]
    tres = _cliente(t, "normal", {0: 1, 1: 1, 2: 1})["paciencia"]
    lejos = len(t.secciones) - 1
    assert tres > uno
    assert tres >= 2 * 3                                             # le da tiempo a ir a la tercera sección y volver
    largo = _cliente(t, "normal", {lejos: 1})["paciencia"]
    assert largo >= 2 * (lejos + 1) and largo > uno                  # aunque esté al fondo de la tienda, da tiempo de ir y volver
    prisa = _cliente(t, "prisa", {0: 1, 1: 1, 2: 1})["paciencia"]
    assert uno < prisa < tres                                        # con prisa espera menos, pero el camino cuenta
    for modo, comparar in (("poca", lambda x: x < tres), ("mucha", lambda x: x > tres)):
        p.cfg["paciencia_clientes"] = modo
        assert comparar(_cliente(t, "normal", {0: 1, 1: 1, 2: 1})["paciencia"]), modo
    p.cfg["paciencia_clientes"] = "sin_prisa"
    c = _cliente(t, "prisa", {lejos: 3})
    for _ in range(300):
        assert "se va" not in t.paso().lower()
    assert t.cliente is c and not c["aviso"]


def test_avisa_dos_veces_con_su_sonido_antes_de_irse(robot):
    p, t = _turno(robot)
    sonidos = []
    original = p.son
    p.son = lambda nombre, *a, **kw: (sonidos.append(nombre), original(nombre, *a, **kw))[1]
    c = _cliente(t, "normal", {0: 1, 1: 1, 2: 1})
    n = c["paciencia"]
    dichos = [t.paso() for _ in range(n)]
    assert t.cliente is c                                           # aún no se ha ido
    assert sonidos.count("cliente_impaciente") == 2
    assert any(f in dichos[n // 2] for f in D.AJ.lista("frases_impaciente"))
    assert any(f in dichos[-1] for f in D.AJ.lista("frases_ultimo_aviso"))
    ultimo = t.paso()                                               # un paso más y se va
    assert t.cliente is not c and t.enfadados == 1 and any(f in ultimo for f in D.AJ.lista("frases_se_va"))


def test_en_la_tienda_se_oye_el_aviso_al_ir_de_una_seccion_a_otra(robot):
    p = partida(robot, dinero=1000)
    l = p.lug("tienda_centro")
    pant = D.jornada_jugada(p, l)
    assert pant is not None and robot.app.pila[-1] is pant
    t = pant.turno
    c = t.cliente
    assert c is not None
    c["paciencia"] = 6                                              # para no depender de lo que pida
    for k in range(4):
        robot.tecla(pygame.K_RIGHT if k % 2 == 0 else pygame.K_LEFT)
    assert c["aviso"] and any(f in robot.dicho() for f in D.AJ.lista("frases_impaciente"))
    robot.tecla(pygame.K_RIGHT)
    robot.tecla(pygame.K_LEFT)
    assert c["ultimo_aviso"] and any(f in robot.dicho() for f in D.AJ.lista("frases_ultimo_aviso"))
    robot.tecla(pygame.K_RIGHT)
    assert t.cliente is not c


# ====================================================================== al volante, pararse ante un suceso
def _al_volante(robot, vel_kmh, **opciones):
    p = partida(robot, dinero=1000, **opciones)
    m = next(m for m in p.datos["vehiculos"] if not m.get("barco") and not m.get("vuela"))
    v = p.crear_vehiculo(m["id"], *p.pos(), 0, None)
    p.j.veh = v
    v.vel = vel_kmh / 3.6
    p.cfg["sucesos_apagados"] = [s["id"] for s in p.datos["sucesos"] if s["id"] != "maletin"]
    return p, v


def _suceso(robot, p):
    p.cfg["sucesos"] = True
    p.evento = None
    for _ in range(40):
        p.t_evento = 0.0
        p.actualizar_extras(1 / 30)
        if p.evento:
            return p.evento
    return None


def _frenar(p, segundos):
    for _ in range(int(segundos * 30)):
        p.eventos.emitir("tiempo", minutos=0.0, dt=1 / 30)


def test_conduciendo_despacio_el_coche_frena_solo(robot):
    p, v = _al_volante(robot, 30)
    ev = _suceso(robot, p)
    assert ev and ev["clase"] == "objeto"
    assert any(f in robot.dicho() for f in SV.AJ.lista("frases_frenas")) and "bájate" in robot.dicho()
    _frenar(p, 2.0)
    assert v.vel == 0.0
    o = ev["objeto"]                                                # lo que se ha perdido sale en el radar, también de lejos
    o.x, o.y = v.x + 150, v.y
    assert any(e[3] is o for e in p._radar_construir())
    otro = type(o)(o.tipo, "otra cosa", v.x + 150, v.y + 1)
    p.objetos.append(otro)
    assert not any(e[3] is otro for e in p._radar_construir())     # lo demás, al alcance de siempre


def test_rapido_o_con_la_opcion_en_no_sigue_como_antes(robot):
    for vel, modo in ((90, "despacio"), (30, "no"), (30, "piloto")):
        p, v = _al_volante(robot, vel, sucesos_volante=modo)
        assert _suceso(robot, p)
        assert p.sis.sucesos_volante.frenando is None, (vel, modo)
        antes = v.vel
        _frenar(p, 1.0)
        assert v.vel == antes, (vel, modo)
        robot.app.volver_al_menu()


def test_acelerar_quita_la_frenada(robot):
    p, v = _al_volante(robot, 30)
    assert _suceso(robot, p)
    assert p.sis.sucesos_volante.frenando is v
    robot.app.teclas.add(pygame.K_UP)
    try:
        _frenar(p, 0.2)
    finally:
        robot.app.teclas.discard(pygame.K_UP)
    assert p.sis.sucesos_volante.frenando is None and v.vel > 0


def test_con_el_piloto_el_piloto_se_para(robot):
    for modo in ("despacio", "piloto"):
        p, v = _al_volante(robot, 80, sucesos_volante=modo, piloto_gps=True, conduccion="asistida")
        p.gps = {"dest": (v.x + 3000, v.y), "ruta": [], "sigue": None, "nombre": "lejos", "clave": None, "auto": True}
        assert p.piloto_completo()
        assert _suceso(robot, p)
        assert getattr(p, "piloto_en_pausa", False) and not p.piloto_completo(), modo
        assert any(f in robot.dicho() for f in SV.AJ.lista("frases_piloto"))
        robot.app.volver_al_menu()


# ====================================================================== borrar una partida guardada
def _limpio():
    import shutil
    shutil.rmtree(rutas.data(menus_partidas.CARPETA), ignore_errors=True)


def _cargar(robot):
    MJ.menu_cargar(robot.app)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "Cargar partida"
    return m


def test_borrar_una_partida_pide_confirmacion_y_borra_sus_copias(robot):
    _limpio()
    app = robot.app
    p = robot.nueva_partida()
    p.j.dinero = 111
    assert MJ.escribir_ranura(p, "1")
    p.j.dinero = 112
    assert MJ.escribir_ranura(p, "1")                               # y la de antes queda como copia anterior
    assert MJ.escribir_ranura(p, "2")
    assert MJ.leer_ranura("1", anterior=True) is not None and len(menus_partidas.archivos_de("1")) == 2
    _cargar(robot)
    elegir(robot, "Borrar una partida guardada")
    lista = app.pila[-1]
    assert [texto(o) for o in lista.opciones][:2] == [MJ.texto_ranura("1"), MJ.texto_ranura("2")]
    elegir(robot, "Ranura 1")
    conf = app.pila[-1]
    assert texto(conf.opciones[0]).startswith("No") and conf.i == 0 and "No se puede deshacer" in conf.titulo
    robot.tecla(pygame.K_RETURN)                                    # Intro sin moverse: no se borra nada
    assert app.pila[-1] is lista and len(menus_partidas.archivos_de("1")) == 2
    elegir(robot, "Ranura 1")
    elegir(robot, "Sí, borrarla")
    assert menus_partidas.archivos_de("1") == [] and MJ.leer_ranura("2") is not None
    assert "Partida borrada, con su copia anterior" in robot.dicho()
    assert app.pila[-1] is lista and not any(texto(o).startswith("Ranura 1") for o in lista.opciones)


def test_sin_partidas_no_se_ofrece_borrar(robot):
    _limpio()
    robot.nueva_partida()
    m = _cargar(robot)
    assert not any(texto(o).startswith("Borrar") for o in m.opciones)
