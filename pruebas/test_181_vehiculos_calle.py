"""Los vehículos en la calle (1.8.1): atropellos según la masa y la velocidad, con huesos rotos y heridas que sangran; a pie,
los vehículos parados no se atraviesan y avisan; los restos de un vehículo que revienta arden y acuden los bomberos; la
manguera del camión de bomberos; y la grúa que engancha, remolca y suelta un coche. Con los datos, el editor, las
opciones, el servidor, las partidas anteriores y los sonidos."""
import math
import os
import time

import pygame
import pytest

from juego import catalogo_sonidos, mundo as M, rutas, sintesis, vehiculos_calle as VC
from juego.entidades import Jugador, Persona
from juego.menus import Menu                                            # noqa: F401
from test_enlinea import banco                                          # noqa: F401  (el servidor de pruebas)
from ayudas.menus import cambiar_opciones

NUEVOS = ("atropello_pesado", "hueso_roto", "golpe_chapa", "aviso_coche", "sirena_bomberos", "manguera", "fuego_apagado", "restos_ardiendo",
          "cadenas_grua", "salpicon", "pie_arrastra")


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", movimiento="brujula"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    return p


def _oir(p):
    """Apunta los sonidos que suenan, sin dejar de sonarlos."""
    sonados = []
    original = p.son

    def son(nombre, *a, **kw):
        sonados.append(nombre)
        return original(nombre, *a, **kw)
    p.son = son
    return sonados


def _azar(monkeypatch, valor):
    monkeypatch.setattr(VC.random, "random", lambda: valor)


def _sitio_libre(p, largo=12.0):
    """Un punto de la calle con una recta libre de «largo» metros hacia el norte."""
    m = p.mundo
    x0, y0 = p.pos()
    for r in range(0, 400, 3):
        for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)):
            x, y = x0 + dx, y0 + dy
            if all(m.transitable(x, y + k * 0.5) for k in range(int(largo * 2))) and all(m.transitable(x + s, y + 4) for s in (-3, 3)):
                return x, y
    raise AssertionError("no hay sitio libre")


def _subir(robot, p, modelo, x=None, y=None):
    x, y = (x, y) if x is not None else p.pos()
    v = p.crear_vehiculo(modelo, x + 2, y, 0, "aparcado")
    p.j.x, p.j.y = x, y
    robot.tecla(pygame.K_f)
    robot.saltar_dialogos()
    assert p.j.veh is v, robot.dicho()
    return v


# ====================================================================== datos y editor
def test_los_datos_traen_todo_y_el_editor_lo_edita():
    d = M.cargar_datos(con_mods=False, traducir=False)
    for clave in M.SECCIONES_VEHICULOS_CALLE:
        assert d[clave], clave
    assert {c["id"] for c in VC.CLASES} == {"tren", "tranvia", "pesado", "furgoneta", "turismo", "moto", "bici"}
    assert {x["id"] for x in VC.LESIONES} == {"pierna", "brazo", "costillas", "herida"}
    modelos = {v["id"]: v for v in d["vehiculos"]}
    for ident, clase in (("camion", "pesado"), ("autobus", "pesado"), ("bomberos", "pesado"), ("sedan", "turismo"), ("deportivo", "turismo"),
                         ("furgoneta", "furgoneta"), ("moto", "moto"), ("scooter", "moto"), ("bici", "bici")):
        assert VC.clase_de(modelos[ident])["id"] == clase, ident
    assert VC.clase_de({"id": "nuevo", "motor": "motor_camion"})["id"] == "pesado"          # uno de un mod, por su motor
    assert VC.clase_de({"id": "raro"})["id"] == "turismo"
    from editor import esquema
    claves = [s[0] for s in esquema.SECCIONES]
    for clave, tipo in (("vehiculos_calle", "ajuste_vehiculos_calle"), ("masas_vehiculo", "masa_vehiculo"), ("lesiones", "lesion")):
        assert clave in claves and tipo in esquema.ESQUEMAS
    assert claves.index("vehiculos_calle") == claves.index("vehiculos") + 1
    serie = M._leer_json(os.path.join(rutas.DATOS, "vehiculos_calle.json"))
    campos = {c["k"] for c in esquema.ESQUEMAS["ajuste_vehiculos_calle"]["campos"]}
    assert set(serie["vehiculos_calle"][0]) <= campos                                 # cada dato del archivo tiene su campo
    assert set(VC.AJ._n) | set(VC.AJ._l) <= set(serie["vehiculos_calle"][0])          # y cada ajuste del código, su dato
    for sec, tipo in (("masas_vehiculo", "masa_vehiculo"), ("lesiones", "lesion")):
        campos = {c["k"] for c in esquema.ESQUEMAS[tipo]["campos"]}
        for x in serie[sec]:
            assert set(x) <= campos, (sec, x["id"])
    from editor.modelo import Catalogo
    cat = Catalogo(d)
    assert "camion" in dict(cat.opciones("modelo")) and "motor_camion" in dict(cat.opciones("sonido"))


def test_un_mod_cambia_una_clase_y_anade_una_lesion():
    d = M.cargar_datos(con_mods=False, traducir=False)
    d["masas_vehiculo"] = [dict(c, mortal_pct=10) if c["id"] == "pesado" else c for c in d["masas_vehiculo"]]
    d["lesiones"].append({"id": "tobillo", "nombre": "el tobillo torcido", "fractura": True, "velocidad": 0.8, "horas": 5, "precio": 50, "peso": 2})
    VC.configurar(d)
    try:
        assert VC.clase("pesado")["mortal_pct"] == 10 and VC.lesion("tobillo")["velocidad"] == 0.8 and VC.lesion("tobillo")["aviso"]
        VC.configurar({})                                                         # sin datos, las de serie
        assert len(VC.CLASES) == 7 and len(VC.LESIONES) == 4
    finally:
        M.cargar_datos()


# ====================================================================== 1. atropellos
def test_un_camion_lanzado_te_mata(robot, monkeypatch):
    p = _partida(robot)
    _azar(monkeypatch, 0.0)
    sonados = _oir(p)
    v = p.crear_vehiculo("camion", p.j.x, p.j.y, 0, "trafico")
    v.vel = 15.0
    muertes = p.j.stats["muertes"]
    p.vc_atropello(v)
    assert p.j.stats["muertes"] == muertes + 1 and p.transicion
    assert "atropello_pesado" in sonados and ("te arrolla a toda velocidad" in robot.dicho() or "te pasa por encima" in robot.dicho())


def test_una_moto_te_rompe_la_pierna_cojeas_y_no_corres(robot, monkeypatch):
    p = _partida(robot)
    _azar(monkeypatch, 0.0)
    monkeypatch.setattr(VC.random, "choices", lambda ops, weights=None: [next(o for o in ops if o["id"] == "pierna")])
    sonados = _oir(p)
    v = p.crear_vehiculo("moto", p.j.x, p.j.y, 0, "trafico")
    v.vel = 12.0
    salud = p.j.salud
    p.vc_atropello(v)
    assert not p.transicion and p.j.salud < salud and p.j.lesion["id"] == "pierna"
    assert "hueso_roto" in sonados and "pierna rota" in robot.dicho()
    assert p.vc_factor_pie() == 0.5 and not p.vc_puede_correr() and p.vc_cojea()
    robot.app.teclas.add(pygame.K_LSHIFT)
    assert not p.corriendo_ahora()
    robot.app.teclas.discard(pygame.K_LSHIFT)
    p.estado()
    assert "Tienes la pierna rota" in robot.dicho()
    # andando, un pie se arrastra
    x, y = _sitio_libre(p)
    p.j.x, p.j.y = x, y
    del sonados[:]
    robot.frames(60, mantener=(pygame.K_UP,))
    andado = p.j.y - y
    assert "pie_arrastra" in sonados and 0 < andado < 2.6 * 2 * 0.6
    # en el hospital te la curan, pagando y pasando unas horas
    from juego import menus_juego
    p.j.dinero = 5000
    menus_juego._hospital(p, next(l for l in p.mundo.lugares.values() if l.tipo == "hospital"))
    m = robot.app.pila[-1]
    m.i = next(k for k, o in enumerate(m.opciones) if (o.texto() if callable(o.texto) else o.texto).startswith("Que te atiendan la pierna rota"))
    reloj = p.reloj + p.dia * 1440
    robot.tecla(pygame.K_RETURN)
    assert p.j.lesion == {} and p.j.dinero == 5000 - VC.lesion("pierna")["precio"] and p.reloj + p.dia * 1440 > reloj
    assert "Te atienden en urgencias" in robot.dicho() or "Radiografía" in robot.dicho()


def test_una_bici_te_deja_una_herida_que_sangra_y_el_botiquin_la_tapona(robot, monkeypatch):
    p = _partida(robot)
    bici = VC.clase("bici")
    monkeypatch.setitem(bici, "fractura_pct", 0)                 # no rompe nada, pero deja herida
    monkeypatch.setitem(bici, "herida_pct", 100)
    v = p.crear_vehiculo("bici", p.j.x, p.j.y, 0, "trafico")
    v.vel = 8.0
    p.vc_atropello(v)
    assert p.j.lesion["id"] == "herida"
    salud = p.j.salud
    robot.frames(90)
    assert p.j.salud < salud and ("Sigues sangrando" in robot.dicho() or "no para de sangrar" in robot.dicho())
    p.j.objetos["botiquin"] = 1
    robot.tecla(pygame.K_z)
    assert p.j.lesion == {} and "La herida deja de sangrar" in robot.dicho()


def test_un_coche_a_poca_velocidad_no_rompe_nada(robot, monkeypatch):
    p = _partida(robot)
    _azar(monkeypatch, 0.99)
    v = p.crear_vehiculo("sedan", p.j.x, p.j.y, 0, "trafico")
    v.vel = 5.0
    p.vc_atropello(v)
    assert not p.j.lesion and p.j.salud < 100 and ("sin nada roto" in robot.dicho() or "golpe, pero puedes seguir" in robot.dicho())


def test_las_lesiones_se_curan_solas_y_al_morir(robot):
    p = _partida(robot)
    p.vc_lesionar("brazo")
    assert p.vc_punteria() < 0
    p.j.lesion["hasta"] = p.dia * 1440 + p.reloj - 1
    robot.frames(2)
    assert p.j.lesion == {} and ("se ha curado" in robot.dicho() or "ya no te da guerra" in robot.dicho())
    p.vc_lesionar("costillas")
    p.j.salud = 0
    p.morir()
    robot.saltar_dialogos()
    assert p.j.lesion == {}


def test_el_trafico_te_atropella_segun_la_opcion(robot, monkeypatch):
    _azar(monkeypatch, 0.99)
    p = _partida(robot)
    v = p.crear_vehiculo("sedan", p.j.x, p.j.y, 0, "trafico")
    v.vel = 11.0
    v.t_choque = 0
    robot.frames(1)
    assert "Te arrolla" in robot.dicho() or "se te lleva por delante" in robot.dicho() or "Te golpea" in robot.dicho()
    # con la opción apagada, lo de siempre: algo de salud y la frase de siempre, sin lesiones
    p.cfg["atropellos_realistas"] = False
    p.j.salud = 100.0
    p.j.lesion = {}
    v = p.crear_vehiculo("camion", p.j.x, p.j.y, 0, "trafico")
    v.vel = 15.0
    p.vc_atropello(v)
    assert p.j.salud == pytest.approx(100 - 15 * 2.2 * p.dificultad(), abs=1) and not p.j.lesion and not p.transicion
    assert "¡Te ha atropellado un vehículo!" in robot.dicho()


def test_el_tren_y_el_tranvia_matan_con_la_opcion(robot, monkeypatch):
    p = _partida(robot)
    _azar(monkeypatch, 0.0)
    assert p.vc_arrollado("tren", 17.0, p.pos(), 60, "") is True
    robot.saltar_dialogos()
    p.transicion = False
    p.cfg["atropellos_realistas"] = False
    assert p.vc_arrollado("tranvia", 8.5, p.pos(), 35, "Te ha arrollado el tranvía") is False and "Te ha arrollado el tranvía" in robot.dicho()


def test_una_partida_anterior_carga_sin_lesion(robot):
    viejo = Jugador().a_dict()
    viejo.pop("lesion")
    j = Jugador()
    j.de_dict(viejo)
    assert j.lesion == {}
    j.lesion = {"id": "pierna", "hasta": 1000}
    k = Jugador()
    k.de_dict(j.a_dict())
    assert k.lesion == {"id": "pierna", "hasta": 1000}


# ====================================================================== 2. coches parados
def test_a_pie_un_coche_parado_no_se_atraviesa_y_avisa(robot):
    p = _partida(robot)
    x, y = _sitio_libre(p)
    v = p.crear_vehiculo("sedan", x, y + 5, 1, "aparcado")           # atravesado, de este a oeste
    p.j.x, p.j.y = x, y
    sonados = _oir(p)
    robot.frames(80, mantener=(pygame.K_UP,))
    assert p.j.y < y + 5 - 1.2 and "aviso_coche" in sonados and "golpe_chapa" in sonados and "odéalo" in robot.dicho()
    assert "choque_pared" not in sonados
    # el escáner lo dice y suena desde él
    del sonados[:]
    p.mirar(0)
    assert "aviso_coche" in sonados and v.nombre in robot.dicho()
    # si estás encima (te acabas de bajar), puedes salir
    p.j.x, p.j.y = x, y + 5
    robot.frames(30, mantener=(pygame.K_DOWN,))
    assert p.j.y < y + 5 - 1.2
    # con la opción apagada, se pasa a través
    p.cfg["coches_obstaculo"] = False
    p.j.x, p.j.y = x, y
    robot.frames(80, mantener=(pygame.K_UP,))
    assert p.j.y > y + 5


def test_el_que_circula_no_es_obstaculo(robot):
    p = _partida(robot)
    x, y = _sitio_libre(p)
    v = p.crear_vehiculo("sedan", x, y + 5, 1, "aparcado")
    v.vel = 5.0
    assert p.vc_bloquea(x, y + 5, x, y) is None
    v.vel = 0.0
    assert p.vc_bloquea(x, y + 5, x, y) is v


# ====================================================================== 3. fuegos y bomberos
def test_los_restos_arden_y_vienen_los_bomberos_que_apagan_y_se_van(robot):
    p = _partida(robot)
    x, y = p.pos()
    v = p.crear_vehiculo("sedan", x + 40, y, 0, "aparcado")
    sonados = _oir(p)
    p.explotar(v)
    assert len(p.vc_fuegos) == 1 and "restos_ardiendo" in sonados and "siguen ardiendo" in robot.dicho() or "ardiendo en mitad" in robot.dicho()
    b = p.vc_bomberos
    assert b["estado"] == "espera"
    b["t"] = 0.0
    robot.frames(2)
    assert b["estado"] == "viene" and b["veh"].ia == "bomberos" and "sirena_bomberos" in sonados and "bomberos" in robot.dicho()
    camion = b["veh"]
    # no se le puede robar mientras trabaja
    p.j.x, p.j.y = camion.x + 1, camion.y
    robot.tecla(pygame.K_f)
    assert p.j.veh is None and "Los bomberos están trabajando" in robot.dicho()
    p.j.x, p.j.y = x, y
    camion.x, camion.y, camion.vel = x + 45, y, 0.0
    camion.destino = (x + 40, y)
    robot.frames(3)
    assert b["estado"] == "apaga" and "manguera" in sonados
    b["t"] = 0.0
    robot.frames(2)
    assert not p.vc_fuegos and b["estado"] == "se_va" and "fuego_apagado" in sonados
    b["limite"] = 0.0
    robot.frames(2)
    assert p.vc_bomberos is None and camion not in p.vehiculos


def test_el_fuego_quema_y_se_apaga_solo(robot):
    p = _partida(robot, bomberos_acuden=True)
    f = p.vc_incendio(p.j.x, p.j.y, "una casa", 2.0)
    p.vc_bomberos = None
    salud = p.j.salud
    robot.frames(20)
    assert p.j.salud < salud and "Te quemas" in robot.dicho() or "Quema" in robot.dicho()
    robot.frames(60)
    assert f not in p.vc_fuegos


def test_un_coche_aparcado_que_revienta_no_vuelve_a_su_plaza(robot):
    p = _partida(robot)
    x, y = p.pos()
    v = p.crear_vehiculo("sedan", x + 40, y, 0, "aparcado")
    v.plaza = "P:prueba"
    p.plazas_activas[v.plaza] = v
    p.explotar(v)
    assert v.plaza in p.plazas_usadas and v.plaza not in p.plazas_activas
    assert v not in p.vehiculos


def test_sin_la_opcion_o_en_un_servidor_no_arde_nada(robot):
    p = _partida(robot, bomberos_acuden=False)
    x, y = p.pos()
    v = p.crear_vehiculo("sedan", x + 40, y, 0, "aparcado")
    p.explotar(v)
    assert not p.vc_fuegos and p.vc_bomberos is None
    p.cfg["bomberos_acuden"] = True
    p.en_servidor = True
    try:
        assert p.vc_incendio(x, y, "algo") is None
    finally:
        p.en_servidor = False


# ====================================================================== la manguera
def test_la_manguera_apaga_salva_un_coche_y_moja_a_la_gente(robot):
    p = _partida(robot)
    x, y = p.pos()
    camion = _subir(robot, p, "bomberos")
    f = p.vc_incendio(x + 8, y, "unos restos", 100)
    p.vc_bomberos = None
    ardiendo = p.crear_vehiculo("utilitario", x - 6, y, 0, "aparcado")
    ardiendo.ardiendo = 30.0
    ardiendo.salud = 0
    vecino = Persona("civil", x + 4, y + 3, "Una vecina")
    p.personas.append(vecino)
    sonados = _oir(p)
    robot.tecla(pygame.K_x)
    assert p.vc_manguera and "Manguera abierta" in robot.dicho() or "Abres la manguera" in robot.dicho()
    robot.frames(30 * 6)
    assert f not in p.vc_fuegos and ardiendo.ardiendo < 0 and not ardiendo.muerto
    assert vecino.vc_mojado and "salpicon" in sonados and "Una vecina" in robot.dicho()
    assert camion.agua < VC.AJ("manguera_agua")
    robot.tecla(pygame.K_x)
    assert p.vc_manguera is None
    # sin agua no se abre; en el parque de bomberos se llena
    camion.agua = 0.0
    robot.tecla(pygame.K_x)
    assert p.vc_manguera is None and ("vacío" in robot.dicho() or "no queda agua" in robot.dicho())
    parque = next(l for l in p.mundo.lugares.values() if l.d.get("vehiculo") == "bomberos")
    camion.x, camion.y = parque.x, parque.y
    robot.frames(2)
    assert camion.agua == VC.AJ("manguera_agua")


def test_la_manguera_en_el_trabajo_de_bombero_va_mas_deprisa(robot):
    p = _partida(robot)
    _subir(robot, p, "bomberos")
    robot.tecla(pygame.K_j)
    robot.saltar_dialogos()
    t = p.trabajo
    assert t and t["tipo"] == "bomberos"
    l = t["lugar"]
    p.j.veh.x, p.j.veh.y = l.x + 25, l.y
    robot.tecla(pygame.K_x)
    robot.frames(30)
    assert t["apagando"] > 0.5


def test_la_x_en_otro_vehiculo_lo_explica(robot):
    p = _partida(robot)
    _subir(robot, p, "sedan")
    robot.tecla(pygame.K_x)
    assert "manguera de un camión de bomberos" in robot.dicho()


# ====================================================================== 4. la grúa
def test_la_grua_engancha_remolca_y_deja_el_coche_en_un_taller(robot):
    p = _partida(robot)
    taller = next(l for l in p.mundo.lugares.values() if l.tipo == "taller")
    x, y = p.pos()
    g = _subir(robot, p, "grua")
    g.dir, g.rumbo = 0, 0.0
    o = p.crear_vehiculo("utilitario", g.x, g.y - 6, 0, "aparcado")
    sonados = _oir(p)
    robot.tecla(pygame.K_x)
    assert getattr(g, "remolque", None) is o and o.remolcado_por is g and "grua_cabrestante" in sonados and "cadenas_grua" in sonados
    assert "Enganchas" in robot.dicho() or "enganchado" in robot.dicho()
    # va detrás de la grúa
    g.x, g.y = g.x + 30, g.y
    robot.frames(2)
    assert math.hypot(o.x - g.x, o.y - g.y) == pytest.approx(VC.AJ("grua_distancia"), abs=0.01)
    # no se puede subir a él
    p.j.veh = None
    p.j.x, p.j.y = o.x + 0.5, o.y
    robot.tecla(pygame.K_f)
    assert p.j.veh is not o
    p.j.veh = g
    # en el taller lo dejan y te pagan
    g.x, g.y, g.vel = taller.x, taller.y, 0.0
    dinero = p.j.dinero
    robot.tecla(pygame.K_x)
    assert getattr(g, "remolque", None) is None and o not in p.vehiculos and p.j.dinero == dinero + VC.AJ.entero("grua_taller")


def test_la_grua_vende_en_el_desguace_y_suelta_en_la_calle(robot):
    p = _partida(robot)
    des = next(l for l in p.mundo.lugares.values() if l.tipo == "desguace")
    g = _subir(robot, p, "grua")
    g.dir, g.rumbo = 0, 0.0
    o = p.crear_vehiculo("sedan", g.x, g.y + 5, 0, "aparcado")
    robot.tecla(pygame.K_x)
    assert getattr(g, "remolque", None) is o
    robot.tecla(pygame.K_x)                                      # en mitad de la calle, solo se suelta
    assert getattr(g, "remolque", None) is None and o in p.vehiculos and o.remolcado_por is None and "Sueltas" in robot.dicho() or "Bajas" in robot.dicho()
    robot.tecla(pygame.K_x)
    assert getattr(g, "remolque", None) is o
    g.x, g.y = des.x, des.y
    robot.frames(1)
    dinero = p.j.dinero
    robot.tecla(pygame.K_x)
    assert o not in p.vehiculos and p.j.dinero > dinero and "desguace" in robot.dicho().lower()


def test_la_grua_no_engancha_nada_si_no_hay_coche_ni_de_servicio_ni_en_un_servidor(robot):
    p = _partida(robot)
    g = _subir(robot, p, "grua")
    robot.tecla(pygame.K_x)
    assert getattr(g, "remolque", None) is None and ("Nada que enganchar" in robot.dicho() or "No hay ningún coche" in robot.dicho())
    p.trabajo = {"tipo": "grua", "fase": "recoger", "hechas": 0, "ganado": 0}
    robot.tecla(pygame.K_x)
    assert "De servicio" in robot.dicho()
    p.trabajo = None
    p.en_servidor = True
    try:
        robot.tecla(pygame.K_x)
        assert "En un servidor la grúa no engancha" in robot.dicho()
    finally:
        p.en_servidor = False


# ====================================================================== opciones, teclas, servidor y sonidos
def test_las_opciones_estan_en_opciones_con_su_ayuda(robot):
    from juego import ayuda, config, menus_juego
    for k in ("atropellos_realistas", "coches_obstaculo", "bomberos_acuden"):
        assert config.POR_DEFECTO[k] is True
    for r in cambiar_opciones(robot, ("atropellos_realistas", "coches_obstaculo", "bomberos_acuden")).values():
        assert r.antes is True and r.despues is False and r.ayuda, r
    assert any(e == "X" and "manguera" in q and "grúa" in q for e, q in ayuda.TECLAS["coche"])
    for idioma in ("es", "en", "pt", "ru", "vi", "pl", "zh", "de"):
        assert "manguera" in open(os.path.join(rutas.DOCS, f"teclas_{idioma}.html"), encoding="utf-8").read() or idioma != "es"


def test_el_servidor_pesa_lo_que_te_atropella(banco):
    from test_servidor import Cli, lejos_de_todo
    x, y = lejos_de_todo()
    a, c = Cli(banco, "Ana"), Cli(banco, "Ciro")
    for q in banco.srv.jugadores.values():
        q.protegido = 0
    a.estado(x=x, y=y, v="camion", s=10.0)
    c.estado(x=x + 1, y=y)
    time.sleep(0.3)
    a.enviar({"t": "atropello", "a": c.id})
    h = c.leer("herido")
    assert h["arma"] == "atropello" and h["clase"] == "pesado" and h["dano"] == 100.0
    c.estado(x=x + 1, y=y)
    a.estado(x=x, y=y, v="bici", s=6.0)
    time.sleep(1.2)
    a.enviar({"t": "atropello", "a": c.id})
    h = c.leer("herido")
    assert h["clase"] == "bici" and h["dano"] == 9.0


def test_en_un_servidor_el_atropello_de_otro_jugador_rompe_huesos(robot, monkeypatch):
    p = _partida(robot)
    _azar(monkeypatch, 0.0)
    p.vc_atropello_remoto("moto")
    assert p.j.lesion.get("id") in ("pierna", "brazo", "costillas")
    p.j.lesion = {}
    p.cfg["atropellos_realistas"] = False
    p.vc_atropello_remoto("pesado")
    assert p.j.lesion == {}


def test_los_sonidos_nuevos_estan_en_todos_los_packs_y_en_genny(robot):
    p = _partida(robot)
    S = sintesis.generar()
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    genny = os.path.join(raiz, "componentes_extra", "sonidos_genny", "pack")
    for n in NUEVOS:
        assert n in S and n in p.mez.sonidos and n in catalogo_sonidos.FICHAS and not catalogo_sonidos.es_orientacion(n)
        for pack in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
            assert os.path.exists(os.path.join(rutas.PACKS, pack, n + ".flac")), (pack, n)
        assert os.path.exists(os.path.join(genny, n + ".flac")), n
    for n in ("sirena_bomberos", "manguera", "restos_ardiendo"):
        assert sintesis.es_bucle(n)
    assert sintesis.VERSION_CACHE >= 40 and p.modelos["bomberos"]["sirena"] == "sirena_bomberos"
