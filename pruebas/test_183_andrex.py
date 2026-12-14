"""A pie y en moto (1.8.3): cansarse al correr, caerse de la moto con el casco, las motos nuevas y las puertas de los
pasajeros. Con sus opciones, los datos, el editor, los sonidos, el servidor y las partidas anteriores."""
import os

import pygame

from juego import catalogo_sonidos, mundo as M, rutas, sintesis
from juego import aliento as AL, motos as MT, pasajeros as PA
from juego.config import OPCIONES, POR_DEFECTO
from juego.entidades import Persona
from pruebas.cuentas import SONIDOS

NUEVOS = ("respiracion_agitada", "caida_moto", "casco_moto", "motor_chopper", "motor_electrico")
MOTOS = ("moto_rayo", "chopper", "trail", "ciclomotor", "moto_electrica")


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
    sonados = []
    original = p.son

    def son(nombre, *a, **kw):
        sonados.append((nombre, kw.get("xy")))
        return original(nombre, *a, **kw)
    p.son = son
    return sonados


def _nombres(sonados):
    return [n for n, _ in sonados]


def _sitio_libre(p, largo=40.0):
    m = p.mundo
    x0, y0 = p.pos()
    for r in range(0, 400, 3):
        for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)):
            x, y = x0 + dx, y0 + dy
            if all(m.transitable(x, y + k * 0.5) for k in range(int(largo * 2))):
                return x, y
    raise AssertionError("no hay sitio libre")


def _subir(robot, p, modelo):
    for o in [o for o in p.vehiculos if o is not p.j.veh]:     # sin los de antes: la F prefiere el tuyo
        p.quitar_vehiculo(o)
    p.ultimo_veh = None
    x, y = p.pos()
    v = p.crear_vehiculo(modelo, x + 2, y, 0, "aparcado")
    v.propio = True
    robot.tecla(pygame.K_f)
    robot.saltar_dialogos()
    assert p.j.veh is v, robot.dicho()
    return v


# ====================================================================== 1. cansarse al correr
def test_las_opciones_y_sus_valores():
    assert POR_DEFECTO["aguante_correr"] == "normal" and OPCIONES["aguante_correr"] == ["normal", "poco", "mucho", "sin"]
    assert OPCIONES["respiracion_volumen"] == ["normal", "baja", "alta", "apagada"] and OPCIONES["respiracion_frecuencia"] == ["normal", "lenta", "rapida"]
    assert POR_DEFECTO["caidas_moto"] == "normal" and OPCIONES["caidas_moto"] == ["normal", "leve", "realista", "sin"]
    assert POR_DEFECTO["puertas_pasajeros"] is True and POR_DEFECTO["motos_calle"] is True


def test_correr_gasta_el_aliento_y_al_agotarse_andas(robot):
    p = _partida(robot)
    x, y = _sitio_libre(p)
    p.j.x, p.j.y = x, y
    sonados = _oir(p)
    AL.AJ.n["gasto_correr"] = 40.0                               # para no esperar un minuto
    try:
        robot.frames(30, mantener=(pygame.K_UP, pygame.K_LSHIFT))
        assert p.al_valor() < 100
        robot.frames(60, mantener=(pygame.K_UP, pygame.K_LSHIFT))
    finally:
        AL.AJ.n["gasto_correr"] = 1.6
    assert p.al_sin_aliento() and ("Te quedas sin aliento" in robot.dicho() or "No puedes más" in robot.dicho())
    assert "respiracion_agitada" in _nombres(sonados)
    xy = next(c for n, c in sonados if n == "respiracion_agitada")
    assert xy is not None                                        # suena desde el personaje
    robot.app.teclas.add(pygame.K_LSHIFT)
    assert not p.corriendo_ahora()                               # sin aliento no se corre aunque mantengas Mayúsculas
    robot.app.teclas.discard(pygame.K_LSHIFT)
    p.estado()
    assert "Sin aliento" in robot.dicho()
    # parado se recupera, y lo dice
    robot.frames(30 * 8)
    assert not p.al_sin_aliento() and ("Recuperas el aliento" in robot.dicho() or "respiras mejor" in robot.dicho())
    robot.app.teclas.add(pygame.K_LSHIFT)
    assert p.corriendo_ahora()
    robot.app.teclas.discard(pygame.K_LSHIFT)


def test_la_resistencia_el_cuerpo_la_lesion_y_la_policia_cuentan(robot):
    p = _partida(robot)
    base = p._al_factores()
    p.j.hab["resistencia"] = 60.0 * 100                          # nivel 10
    mejor = p._al_factores()
    assert mejor[0] < base[0] and mejor[1] > base[1]
    p.j.hab["resistencia"] = 0.0
    p.j.lesion = {"id": "herida", "hasta": 1e12}
    assert p._al_factores()[0] > base[0]
    p.j.lesion = {}
    p.j.estrellas = 2
    assert p._al_factores()[0] < base[0]                         # la adrenalina, huyendo
    p.j.estrellas = 0
    p.vp_factor_aguante = lambda: 1.4                            # con kilos de más
    assert p._al_factores()[0] > base[0]


def test_poco_mucho_y_sin_cansancio(robot):
    p = _partida(robot)
    normal = p._al_factores()[0]
    p.cfg["aguante_correr"] = "poco"
    assert p._al_factores()[0] > normal
    p.cfg["aguante_correr"] = "mucho"
    assert p._al_factores()[0] < normal
    p.cfg["aguante_correr"] = "sin"
    p.aliento, p.al_agotado = 0.0, True
    robot.frames(2)
    assert p.al_valor() == 100 and not p.al_sin_aliento()
    robot.app.teclas.add(pygame.K_LSHIFT)
    assert p.corriendo_ahora()
    robot.app.teclas.discard(pygame.K_LSHIFT)


def test_la_respiracion_se_ajusta_y_se_apaga(robot):
    p = _partida(robot, respiracion_volumen="apagada")
    sonados = _oir(p)
    p.aliento, p.al_agotado = 0.0, True
    robot.frames(60)
    assert "respiracion_agitada" not in _nombres(sonados)
    p.cfg["respiracion_volumen"], p.cfg["respiracion_frecuencia"] = "alta", "rapida"
    p.aliento, p.al_agotado, p.al_t_resp = 0.0, True, 0.0
    del sonados[:]
    robot.frames(30)
    rapida = _nombres(sonados).count("respiracion_agitada")
    p.cfg["respiracion_frecuencia"] = "lenta"
    p.aliento, p.al_agotado, p.al_t_resp = 0.0, True, 0.0
    del sonados[:]
    robot.frames(30)
    assert rapida > _nombres(sonados).count("respiracion_agitada") >= 1


def test_caminar_solo_sigue_aunque_te_canses(robot):
    p = _partida(robot, correr_alternar=True)
    p.correr_fijo = True
    p.aliento, p.al_agotado = 0.0, True
    assert not p.corriendo_ahora() and p.correr_fijo           # andas, y al recuperarte vuelves a correr
    p.aliento = 50.0
    robot.frames(2)
    assert not p.al_sin_aliento() and p.corriendo_ahora()


# ====================================================================== 2. caerse de la moto
def _choque(robot, p, modelo="moto", vel=20.0, casco=False):
    x, y = _sitio_libre(p)
    p.j.x, p.j.y = x, y
    v = _subir(robot, p, modelo)
    if casco:
        p.mt_casco_puesto = True
    o = p.crear_vehiculo("sedan", v.x, v.y + 2.5, 0, "aparcado")
    v.rumbo, v.vel = 0.0, vel
    v.t_choque = 0.0
    p._choques_jugador(v)
    return v, o


def test_al_chocar_rapido_en_moto_sales_despedido(robot):
    p = _partida(robot, atropellos_realistas=False)
    p.j.salud = 100
    sonados = _oir(p)
    v, o = _choque(robot, p)
    assert p.j.veh is None and v.tumbada and v.vel == 0
    assert "caida_moto" in _nombres(sonados) and ("Te caes" in robot.dicho() or "manillar" in robot.dicho())
    assert p.j.salud < 100 and p.j.stats["caidas_moto"] == 1
    # se levanta con la F
    p.j.x, p.j.y = v.x + 1.5, v.y
    robot.tecla(pygame.K_f)
    robot.saltar_dialogos()
    assert p.j.veh is v and not v.tumbada and "Levantas" in robot.dicho()


def test_el_casco_se_compra_se_pone_y_quita_dano(robot, monkeypatch):
    p = _partida(robot, atropellos_realistas=False)
    l = p.lug("motos_pb")
    assert MT.vende_cascos(p, l)
    from juego.menus import Opcion
    op = MT.opcion_casco(p, l, Opcion)
    p.j.dinero = 1000
    op.accion()
    assert p.j.objetos.get("casco_moto") == 1 and p.j.dinero == 880
    assert not MT.vende_cascos(p, p.lug("concesionario"))      # Autos Platino no vende motos
    sonados = _oir(p)
    p.j.salud = 100
    x, y = _sitio_libre(p)
    p.j.x, p.j.y = x, y
    _subir(robot, p, "moto")
    assert "casco_moto" in _nombres(sonados) and "Te pones el casco" in robot.dicho()
    p.salir_vehiculo()
    p.j.salud = 100
    _choque(robot, p)
    con = 100 - p.j.salud
    p.j.objetos["casco_moto"] = 0
    p.j.salud = 100
    _choque(robot, p)
    sin = 100 - p.j.salud
    assert 0 < con < sin


def test_niveles_de_caida_y_sin_caida(robot):
    p = _partida(robot, atropellos_realistas=False, caidas_moto="sin")
    p.j.salud = 100
    v, o = _choque(robot, p)
    assert p.j.veh is v and not getattr(v, "tumbada", False)     # como en un coche
    p.salir_vehiculo()
    p.cfg["caidas_moto"] = "leve"
    p.j.salud = 100
    v, o = _choque(robot, p, vel=10.0)                           # leve: hace falta más velocidad
    assert p.j.veh is v
    p.salir_vehiculo()
    p.cfg["caidas_moto"] = "realista"
    p.j.salud = 100
    v, o = _choque(robot, p, vel=10.0)
    assert p.j.veh is None and v.tumbada


def test_la_caida_lesiona_con_los_atropellos_realistas(robot, monkeypatch):
    p = _partida(robot, atropellos_realistas=True)
    monkeypatch.setattr(MT.random, "random", lambda: 0.0)
    p.j.salud = 100
    _choque(robot, p, vel=22.0)
    assert p.vc_lesion() is not None


def test_en_coche_no_te_caes_y_con_el_piloto_si(robot):
    p = _partida(robot, atropellos_realistas=False)
    v, o = _choque(robot, p, modelo="sedan")
    assert p.j.veh is v
    p.salir_vehiculo()
    assert MT.puede_caer({"id": "quad", "motor": "motor_moto"}) and not MT.puede_caer({"id": "buggy", "motor": "motor_moto"})
    assert all(MT.puede_caer(p.modelos[m]) for m in MOTOS)


# ====================================================================== 3. las motos nuevas
def test_las_motos_nuevas_se_venden_y_salen_por_la_calle(robot):
    p = _partida(robot)
    for m in MOTOS:
        mo = p.modelos[m]
        assert mo["precio"] and mo["vel_max"] and mo["acel"] and mo["freno"] and mo["salud"] and mo["deposito"] and mo["desc"]
        assert m in p.lug("motos_pb").get("modelos")
    assert p.modelos["chopper"]["motor"] == "motor_chopper" and p.modelos["moto_electrica"]["motor"] == "motor_electrico"
    assert p.modelos["trail"].get("campo") and "trail" in p.mapas["monteferro"].lugares["mf_concesionario"].get("modelos")
    assert all(p.mt_en_calle(m) for m in MOTOS)
    p.cfg["motos_calle"] = False
    assert not any(p.mt_en_calle(m) for m in MOTOS) and p.mt_en_calle("moto")
    d = M.cargar_datos(con_mods=False, traducir=False)
    barrios = {v for b in next(c for c in d["mapas"] if c["id"] == "puerto_bravo")["barrios"] for v in b["vehiculos"]}
    assert set(MOTOS) <= barrios
    # la clase de masa de los atropellos y la del servidor
    from juego import vehiculos_calle as VC
    assert all(VC.clase_de(p.modelos[m])["id"] == "moto" for m in MOTOS)
    from servidor import nucleo
    assert all(nucleo.CLASE_ATROPELLO[m] == "moto" for m in MOTOS)


def test_sin_puerta_ni_cinturon_en_las_motos_nuevas(robot):
    p = _partida(robot)
    from juego import sistemas
    for m in MOTOS:
        assert MT.dos_ruedas(p.modelos[m]) and not sistemas._con_cinturon(type("V", (), {"modelo": p.modelos[m]})())


# ====================================================================== 4. las puertas de los pasajeros
def test_los_tuyos_suben_y_bajan_por_su_puerta(robot):
    p = _partida(robot)
    x, y = _sitio_libre(p)
    p.j.x, p.j.y = x, y
    for k in range(2):
        a = Persona("aliado", x + 1, y + k, "Guardaespaldas")
        p.personas.append(a)
    p.crear_perro()
    robot.frames(2)
    sonados = _oir(p)
    v = _subir(robot, p, "sedan")
    robot.frames(int(30 * 3))
    puertas = [c for n, c in sonados if n == "puerta_coche" and c is not None]
    assert len(puertas) >= 3 and len(set(puertas)) >= 2         # cada uno por su lado
    assert any(n == "paso_hierba0" for n, _ in sonados)          # el perro salta
    del sonados[:]
    p.salir_vehiculo()
    robot.frames(int(30 * 3))
    assert sum(1 for n, c in sonados if n == "puerta_coche" and c is not None) >= 3
    # sin la opción, solo la tuya
    p.cfg["puertas_pasajeros"] = False
    del sonados[:]
    _subir(robot, p, "sedan")
    robot.frames(int(30 * 3))
    assert _nombres(sonados).count("puerta_coche") == 1


def test_en_moto_solo_uno_y_sin_puerta(robot):
    p = _partida(robot)
    x, y = _sitio_libre(p)
    p.j.x, p.j.y = x, y
    for k in range(3):
        p.personas.append(Persona("aliado", x + 1, y + k, "Guardaespaldas"))
    robot.frames(2)
    sonados = _oir(p)
    _subir(robot, p, "moto")
    robot.frames(int(30 * 3))
    assert "puerta_coche" not in _nombres(sonados) and _nombres(sonados).count("levantarse") == 2      # tú y uno detrás


def test_taxi_autobus_y_amigos(robot):
    p = _partida(robot, puerta_autobus=False)                    # con la puerta del autobús: test_vehiculos_electricos.py
    x, y = _sitio_libre(p)
    p.j.x, p.j.y = x, y
    v = _subir(robot, p, "autobus")
    sonados = _oir(p)
    p.pas_trabajo(v, "autobus")
    robot.frames(int(30 * 4))
    assert _nombres(sonados).count("puerta_coche") == PA.AJ.entero("pasajeros_autobus") and "paso_npc" in _nombres(sonados)
    del sonados[:]
    p.pas_trabajo(v, "taxi")
    robot.frames(30)
    assert "puerta_coche" in _nombres(sonados)
    # un amigo sube a tu vehículo: su puerta, desde su lado
    del sonados[:]
    r = type("R", (), {"x": v.x + 3, "y": v.y, "veh": None})()
    p.remotos = {"amigo": r}
    p.pas_remoto("amigo", True)
    robot.frames(30)
    assert any(n == "puerta_coche" and c is not None for n, c in sonados)


# ====================================================================== partidas antiguas, servidor, datos, editor y sonidos
def test_una_partida_antigua_carga_sin_nada_de_esto(robot):
    p = _partida(robot)
    for k in ("aliento", "al_agotado", "pas_veh", "pas_cola", "mt_casco_puesto"):
        p.__dict__.pop(k, None)
    robot.frames(5)
    assert p.al_valor() == 100 and p.al_estado_txt() == ""


def test_en_un_servidor_igual(robot):
    p = _partida(robot)
    p.en_servidor = True
    try:
        assert p.vp_factor_aguante() == 1.0
        p.aliento, p.al_agotado = 0.0, True
        assert p.al_sin_aliento()
    finally:
        p.en_servidor = False


def test_los_datos_y_el_editor():
    d = M.cargar_datos(traducir=False)
    for k in M.SECCIONES_ALIENTO_MOTOS:
        assert d[k], k
    assert any(o["id"] == "casco_moto" for o in d["objetos"])
    from editor import esquema as E
    for t in ("ajuste_aliento", "ajuste_caidas_moto", "ajuste_puertas_pasajeros"):
        assert t in E.ESQUEMAS, t
    assert all(s in [x[0] for x in E.SECCIONES] for s in M.SECCIONES_ALIENTO_MOTOS)
    assert {"dos_ruedas", "campo"} <= {x["k"] for x in E.ESQUEMAS["vehiculo"]["campos"]}
    # la huella del servidor cambia por las motos nuevas: servidor/mundo.json está al día
    from juego import enlinea
    import json
    with open(os.path.join(rutas.base(), "servidor", "mundo.json"), encoding="utf-8") as f:
        assert json.load(f)["huella"] == enlinea.huella_datos(d) == "1d0b33876ae40ff3"


def test_los_sonidos_nuevos_en_todos_los_packs():
    S = sintesis.generar()
    assert set(NUEVOS) <= set(S) and sintesis.VERSION_CACHE >= 45 and len(S) == SONIDOS
    for n in NUEVOS:
        assert n in catalogo_sonidos.FICHAS, n
    for carpeta in ("por_defecto", "alternativo", "envolvente", "realista", "retro"):
        archivos = set(sintesis.archivos_de(os.path.join(rutas.DATA, "sonidos", carpeta)))
        assert set(NUEVOS) <= archivos and len(archivos) == SONIDOS, carpeta
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack")
    assert set(NUEVOS) <= set(sintesis.archivos_de(genny))
