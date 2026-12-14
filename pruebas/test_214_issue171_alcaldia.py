"""La alcaldía en línea, delegada en el servidor (issue 171, apartado 3.5).

Apagada de serie: cada puerta de la alcaldía en un servidor (el ayuntamiento, el móvil, lo que se juega en línea) dice la
misma explicación. Encendida por quien administra: unas elecciones dan un alcalde con su mandato; un gasto se descuenta una
sola vez, queda en el libro y no pasa de su tope; un proyecto acaba bien (su efecto, para todos) o mal (devuelve una parte);
quien administra veta, suspende y reinicia sin tocar a ningún personaje; todo sigue tras reiniciar el servidor. El juego
enseña las reglas del servidor antes de comprometerse a nada. La huella del mundo y el protocolo no cambian.
"""
import time

import pygame
import pytest

from juego import alcaldia_red, enlinea, menus_alcaldia, menus_alcaldia_red as MAR, menus_contenido, menus_poder
from juego.menus import Menu, Opcion
from servidor import alcaldia as SA, nucleo, opciones
from test_enlinea import entrar
from test_servidor import Banco, Cli, mundo

ENCENDIDA = {"alcaldia": "si", "alcaldia_eleccion_horas": 1, "alcaldia_gasto_max": 50000, "alcaldia_gasto_dia": 60000, "alcaldia_ingreso_dia": 0}


@pytest.fixture
def banco(tmp_path):
    b = Banco(tmp_path, **ENCENDIDA)
    yield b
    b.parar()


@pytest.fixture
def apagada(tmp_path):
    b = Banco(tmp_path)
    yield b
    b.parar()


def _pedir(c, que, **mas):
    """Pide algo a la alcaldía y devuelve lo que contesta el servidor («hecho» o «estado»)."""
    c.enviar(dict(mas, t="alcaldia", que=que))
    return c.leer("alcaldia", filtro=lambda m: m.get("que") in ("hecho", "estado"))


def _estado(banco, c=None):
    j = next((j for j in banco.srv.jugadores.values() if c is not None and j.id == c.id), None)
    return banco.hacer(banco.srv.alc_publico, j)


def _paso(banco, segundos=0):
    banco.reloj.t += segundos
    banco.hacer(banco.srv.alcaldia_paso)


def _azar(banco, valor):
    """El dado del servidor para cómo acaban las obras: 0 sale bien, 0,999 sale mal."""
    banco.srv.rng.random = lambda: valor


def _libro(banco, que=None):
    return [f for f in banco.hacer(banco.srv.alc_libro, 200) if que is None or f["que"] == que]


def _elegir(banco, nombres, votos):
    """Unas elecciones: se presentan unos, votan otros y se cierran. Devuelve los clientes por nombre."""
    _paso(banco)
    cli = {n: Cli(banco, n) for n in sorted(set(nombres) | set(votos))}
    for n in nombres:
        assert _pedir(cli[n], "presentarse")["ok"], n
    cand = {c["nombre"]: c["k"] for c in _estado(banco)["eleccion"]["candidatos"]}
    for quien, a in votos.items():
        assert _pedir(cli[quien], "votar", k=cand[a])["ok"], quien
    _paso(banco, 3601)
    return cli


# ====================================================================== lo que no cambia
def test_apagada_de_serie_con_sus_opciones_y_sin_tocar_la_huella():
    assert opciones.POR_CLAVE["alcaldia"].defecto == "no" and nucleo.CONFIG["alcaldia"] == "no"
    secciones = {o.seccion for o in opciones.OPCIONES if o.clave.startswith("alcaldia")}
    assert secciones == {"alcaldia", "alcaldia_dinero"}
    assert "<code>alcaldia_metodo</code>" in opciones.html_opciones() and "alcaldia = no" in opciones.texto_conf()
    assert "alcaldia" in nucleo.FUNCIONES and "alcaldia" in enlinea.SABE
    assert mundo()["huella"] == "1d0b33876ae40ff3" and enlinea.VERSION_RED == nucleo.VERSION_RED == 2
    assert all(SA.proyecto_valido(p) for p in SA.PROYECTOS_DE_SERIE)
    assert SA.proyecto_valido({"id": "x", "nombre": "x", "coste": 5, "efecto": {}}) is None           # sin efecto no es un proyecto
    assert SA.proyecto_valido({"id": "x", "nombre": "x", "efecto": {"tarifas": {"autobus": 0.01}}})["efecto"]["tarifas"]["autobus"] == 0.5


def test_apagada_el_servidor_no_deja_hacer_nada_y_lo_dice(apagada):
    c = Cli(apagada, "Ana")
    assert c.ok["servidor"]["alcaldia"] == {"activa": False}
    for que in ("presentarse", "votar", "proyecto", "impuesto"):
        r = _pedir(c, que)
        assert r["que"] == "estado" and r["e"] == {"activa": False}, que
    assert "apagada" in apagada.hacer(apagada.srv.orden, "alcaldia nombrar Ana")
    assert apagada.hacer(apagada.srv.alc_publico, None) == {"activa": False}


# ====================================================================== elecciones y nombramiento
def test_unas_elecciones_dan_un_solo_alcalde_con_su_mandato(banco):
    cli = _elegir(banco, ["Ana", "Bea"], {"Ana": "Bea", "Bea": "Bea", "Carla": "Ana", "Dani": "Bea"})
    e = _estado(banco, cli["Bea"])
    assert e["alcalde"]["nombre"] == "Bea" and e["alcalde"]["tu"] and e["alcalde"]["como"] == "eleccion"
    assert 13 * 86400 < e["alcalde"]["quedan"] <= 14 * 86400 and e["eleccion"] is None
    assert not _estado(banco, cli["Ana"])["alcalde"]["tu"]
    assert [f["detalle"] for f in _libro(banco, "recuento")] == ["Bea 3/4"]
    # un voto por cuenta: votar dos veces no vale
    banco.hacer(banco.srv.orden, "alcaldia elecciones")
    assert _pedir(cli["Ana"], "presentarse")["ok"]
    k = _estado(banco)["eleccion"]["candidatos"][0]["k"]
    assert _pedir(cli["Carla"], "votar", k=k)["ok"]
    r = _pedir(cli["Carla"], "votar", k=k)
    assert not r["ok"] and "Ya has votado" in r["texto"]
    assert _pedir(cli["Dani"], "votar", k=999)["ok"] is False
    _paso(banco, 3601)
    e = _estado(banco)
    assert e["alcalde"]["nombre"] == "Ana" and e["eleccion"] is None           # sigue habiendo uno solo


def test_el_mandato_acaba_y_sin_candidatos_no_hay_alcalde(banco):
    _elegir(banco, ["Ana"], {"Ana": "Ana"})
    assert _estado(banco)["alcalde"]["nombre"] == "Ana"
    _paso(banco, 14 * 86400 + 1)
    e = _estado(banco)
    assert e["alcalde"] is None and e["eleccion"] is not None          # se acaba y se convocan otras solas
    _paso(banco, 3601)
    assert _estado(banco)["alcalde"] is None and [f for f in _libro(banco, "recuento") if f["detalle"] == "sin candidatos"]


def test_por_nombramiento_y_con_antiguedad(tmp_path):
    b = Banco(tmp_path, alcaldia="si", alcaldia_metodo="nombramiento", alcaldia_antiguedad_dias=2)
    try:
        c = Cli(b, "Ana")
        b.hacer(b.srv.alcaldia_paso)
        assert _estado(b)["eleccion"] is None                     # nadie convoca elecciones solas
        r = _pedir(c, "presentarse")
        assert not r["ok"]
        assert "Ana" in b.hacer(b.srv.orden, "mayor appoint Ana")           # también en inglés
        e = _estado(b, c)
        assert e["alcalde"]["tu"] and e["alcalde"]["como"] == "nombramiento"
        b.hacer(b.srv.orden, "alcaldia elecciones")
        r = _pedir(c, "presentarse")
        assert not r["ok"] and "2 días" in r["texto"]               # su cuenta es de hoy
    finally:
        b.parar()


# ====================================================================== el dinero
def test_un_gasto_se_descuenta_una_vez_queda_en_el_libro_y_tiene_tope(banco):
    cli = _elegir(banco, ["Ana"], {"Ana": "Ana", "Bea": "Ana"})
    ana, bea = cli["Ana"], cli["Bea"]
    assert _estado(banco)["presupuesto"] == 50000
    r = _pedir(ana, "proyecto", id="consultorio", ref="uno")
    assert r["ok"] and _estado(banco)["presupuesto"] == 42000
    r = _pedir(ana, "proyecto", id="consultorio", ref="uno")            # la misma petición otra vez
    assert not r["ok"] and _estado(banco)["presupuesto"] == 42000
    gastos = _libro(banco, "proyecto")
    assert len(gastos) == 1 and gastos[0]["euros"] == -8000 and gastos[0]["saldo"] == 42000 and gastos[0]["quien"] == "Ana"
    # el tope de cada gasto, el de las arcas, el de cada día y quien no gobierna
    banco.srv.cfg["alcaldia_gasto_max"] = 30000
    r = _pedir(ana, "proyecto", id="ala_hospital", ref="dos")
    assert not r["ok"] and "30000" in r["texto"]
    banco.srv.cfg["alcaldia_gasto_max"] = 100000
    r = _pedir(ana, "proyecto", id="ala_hospital", ref="tres")
    assert not r["ok"] and "42000" in r["texto"]                       # cuesta más de lo que hay
    r = _pedir(ana, "proyecto", id="fomento_empleo", ref="cuatro")
    assert r["ok"] and _estado(banco)["presupuesto"] == 12000
    banco.hacer(banco.srv.orden, "alcaldia ajustar 100000")
    r = _pedir(ana, "proyecto", id="polideportivo", ref="cinco")
    assert not r["ok"]                                                  # dos en obras, y el tope del día (60000) ya no llega
    assert not _pedir(bea, "proyecto", id="consultorio", ref="seis")["ok"]
    assert not _pedir(ana, "proyecto", id="inventado", ref="siete")["ok"]
    assert _estado(banco)["presupuesto"] == 112000 and len(_libro(banco, "proyecto")) == 2
    # el impuesto, entre sus límites y no a cada rato
    assert not _pedir(ana, "impuesto", v=40)["ok"]
    assert _pedir(ana, "impuesto", v=10)["ok"] and _estado(banco)["impuesto"] == 10
    assert not _pedir(ana, "impuesto", v=12)["ok"]


def test_el_impuesto_y_el_plan_de_empleo_en_las_nominas(banco):
    j = type("J", (), {"nombre": "Ana"})()
    st = banco.hacer(banco.srv._alc)
    banco.hacer(lambda: st.update(impuesto=10, presupuesto=1000))
    assert banco.hacer(banco.srv.alcaldia_nomina, j, 1000) == 900
    assert _estado(banco)["presupuesto"] == 1100 and _libro(banco, "impuesto")[0]["euros"] == 100
    banco.hacer(lambda: st["bonos"].append({"n": 1, "id": "x", "nombre": "x", "mapa": "", "tarifas": {}, "nominas_pct": 10, "hasta": banco.reloj.t + 99}))
    assert banco.hacer(banco.srv.alcaldia_nomina, j, 1000) == 990            # 1100 menos el 10 por ciento
    banco.srv.cfg["alcaldia"] = "no"
    assert banco.hacer(banco.srv.alcaldia_nomina, j, 1000) == 1000


# ====================================================================== los proyectos
def test_un_proyecto_acaba_bien_o_mal_con_un_resultado_definido(banco):
    cli = _elegir(banco, ["Ana"], {"Ana": "Ana"})
    ana = cli["Ana"]
    assert _pedir(ana, "proyecto", id="linea_autobus", ref="a")["ok"]
    assert _pedir(ana, "proyecto", id="consultorio", ref="b")["ok"]
    assert _estado(banco)["presupuesto"] == 2000
    _azar(banco, 0.0)
    _paso(banco, 12 * 3600 + 1)                                          # el consultorio tarda 12 horas; la línea, 24
    e = _estado(banco)
    assert [b["id"] for b in e["bonos"]] == ["consultorio"] and e["bonos"][0]["tarifas"] == {"cura_punto": 0.85}
    r = _pedir(ana, "proyecto", id="consultorio", ref="b")              # la misma petición, ya acabada la obra: no se paga otra vez
    assert not r["ok"] and "ya está pagado" in r["texto"] and _estado(banco)["presupuesto"] == 2000
    _azar(banco, 0.999)
    _paso(banco, 12 * 3600)
    e = _estado(banco)
    obra = next(o for o in e["obras"] if o["id"] == "linea_autobus")
    assert obra["estado"] == "fallido" and obra["res"] == "mal"
    assert e["presupuesto"] == 2000 + 12000                              # vuelve el 30 por ciento de 40000
    assert [f["euros"] for f in _libro(banco, "acaba_mal")] == [12000]
    _paso(banco, 5 * 86400)
    assert _estado(banco)["bonos"] == []                                 # el efecto dura sus días


# ====================================================================== quien administra
def test_quien_administra_veta_suspende_reinicia_y_todo_sigue_tras_reiniciar(tmp_path):
    b = Banco(tmp_path, **ENCENDIDA)
    try:
        cli = _elegir(b, ["Ana"], {"Ana": "Ana"})
        ana = cli["Ana"]
        assert _pedir(ana, "proyecto", id="polideportivo", ref="a")["ok"]
        n = _estado(b)["obras"][-1]["n"]
        assert "35000" in b.hacer(b.srv.orden, "alcaldia vetar %d" % n)       # en obras: vuelve lo gastado
        assert _estado(b)["presupuesto"] == 50000 and _libro(b, "veto")[0]["euros"] == 35000
        assert _pedir(ana, "proyecto", id="consultorio", ref="b")["ok"]
        _azar(b, 0.0)
        _paso(b, 12 * 3600 + 1)
        n = next(o["n"] for o in _estado(b)["obras"] if o["id"] == "consultorio")
        assert _estado(b)["bonos"]
        b.hacer(b.srv.orden, "alcaldia vetar %d" % n)                       # acabado: se le quita el efecto
        assert _estado(b)["bonos"] == []
        b.hacer(b.srv.orden, "alcaldia suspender")
        r = _pedir(ana, "proyecto", id="consultorio", ref="c")
        assert not r["ok"] and "suspendida" in r["texto"]
        b.hacer(b.srv.orden, "alcaldia reanudar")
        assert "confirmar" in b.hacer(b.srv.orden, "alcaldia reiniciar")    # sin confirmar no hace nada
        assert _estado(b)["alcalde"]["nombre"] == "Ana"
        assert _pedir(ana, "impuesto", v=5)["ok"]
    finally:
        b.parar()
    # el servidor se para y vuelve: la alcaldía sigue como estaba, y el libro también
    b = Banco(tmp_path, **ENCENDIDA)
    try:
        e = _estado(b)
        assert e["alcalde"]["nombre"] == "Ana" and e["impuesto"] == 5 and e["presupuesto"] == 42000
        assert len(_libro(b, "veto")) == 1 and len(_libro(b, "anulado")) == 1
        assert "reiniciada" in b.hacer(b.srv.orden, "mayor reset confirm")
        e = _estado(b)
        assert e["alcalde"] is None and e["presupuesto"] == 50000 and e["obras"] == [] and e["bonos"] == []
        assert len(_libro(b, "veto")) == 1 and _libro(b, "reinicio")          # el libro se queda
        assert b.hacer(b.srv.alm.cuenta_por_nombre, "Ana") is not None      # y el personaje, también
        texto = b.hacer(b.srv.orden, "alcaldia registro 3")
        assert "reinicio" in texto
    finally:
        b.parar()


def test_la_lista_de_proyectos_es_de_quien_administra(tmp_path):
    import json
    import os
    with open(os.path.join(tmp_path, "alcaldia.json"), "w", encoding="utf-8") as f:
        json.dump({"proyectos": [{"id": "fuente", "nombre": "Una fuente", "coste": 100, "horas": 2, "efecto": {"tarifas": {"autobus": 0.9}}},
                                 {"id": "malo", "nombre": "Sin efecto", "coste": 1}]}, f)
    b = Banco(tmp_path, alcaldia="si")
    try:
        assert [p["id"] for p in b.hacer(b.srv.alc_proyectos)] == ["fuente"]
        with open(os.path.join(tmp_path, "alcaldia.json"), "w", encoding="utf-8") as f:
            f.write("{roto")
        assert "Una fuente" in b.hacer(b.srv.orden, "alcaldia proyectos")
        assert "linea_autobus" in b.hacer(b.srv.orden, "alcaldia recargar")      # roto: los de serie, y se dice en el registro
        assert any("alcaldia.json" in x for x in b.lineas)
    finally:
        b.parar()


# ====================================================================== en el juego
def _opciones_lugar(p):
    l = p.alc_despacho("puerto_bravo")
    assert l is not None and p.alc_es_despacho(l)
    m = menus_alcaldia.menu_lugar(p, l)
    p.app.cerrar(m)
    return m.opciones


def test_en_el_juego_apagada_todas_las_puertas_dicen_lo_mismo(robot, apagada):
    p = entrar(robot, apagada, "Marta")
    s = p.sis.alcaldia_red
    assert not s.activa()
    texto = s.explicacion()
    assert texto.startswith("En este servidor la alcaldía solo se juega sin conexión")
    lugar = [o for o in _opciones_lugar(p) if o.texto == MAR.titulo_apagada()]
    movil = [o for o in menus_poder.opciones_movil(p, Opcion) if o.texto == MAR.titulo_apagada()]
    info = [o for o in menus_contenido.opciones_info(p) if o.texto == MAR.titulo_apagada()]
    assert len(lugar) == len(movil) == len(info) == 1
    assert lugar[0].ayuda == movil[0].ayuda == info[0].ayuda == texto
    movil[0].accion()
    assert texto in robot.dicho()
    assert s.tarifas() == {}


def test_en_el_juego_encendida_se_leen_las_reglas_antes_y_los_proyectos_abaratan(robot, banco):
    app = robot.app
    p = entrar(robot, banco, "Marta")
    s = p.sis.alcaldia_red
    assert s.activa() and "La alcaldía del servidor" in _opciones_lugar(p)[1].texto
    _paso(banco)                                                          # se convocan elecciones y le llega al juego
    fin = time.time() + 6
    while time.time() < fin and not (s.info() or {}).get("eleccion"):
        robot.frames(2)
    assert s.info()["eleccion"]["candidatos"] == []
    MAR.menu_elecciones(p)
    m = app.pila[-1]
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto == "Presentarte a la alcaldía")
    robot.tecla(pygame.K_RETURN)
    conf = app.pila[-1]
    assert isinstance(conf, Menu) and conf.titulo == "Presentarte a la alcaldía"
    assert conf.opciones[0].ayuda == s.reglas_txt() and "se vota durante 1 hora" in s.reglas_txt()
    assert _estado(banco)["eleccion"]["candidatos"] == []                  # nada hasta decir que sí
    conf.i = next(k for k, o in enumerate(conf.opciones) if o.texto == "Sí, presentarme")
    robot.tecla(pygame.K_RETURN)
    fin = time.time() + 6
    while time.time() < fin and not _estado(banco)["eleccion"]["candidatos"]:
        robot.frames(2)
    assert [c["nombre"] for c in _estado(banco)["eleccion"]["candidatos"]] == ["Marta"]
    # gana, propone la línea de autobús y sale bien: el autobús le sale más barato en Puerto Bravo
    k = _estado(banco)["eleccion"]["candidatos"][0]["k"]
    s.enviar("votar", k=k)
    robot.frames(10)
    _paso(banco, 3601)
    fin = time.time() + 6
    while time.time() < fin and not s.eres_alcalde():
        robot.frames(2)
    assert s.eres_alcalde()
    assert s.proyecto("linea_autobus")
    fin = time.time() + 6
    while time.time() < fin and not _estado(banco)["obras"]:
        robot.frames(2)
    _azar(banco, 0.0)
    _paso(banco, 24 * 3600 + 1)
    fin = time.time() + 6
    while time.time() < fin and not s.info().get("bonos"):
        robot.frames(2)
    p.mundo = p.mapas["puerto_bravo"]
    assert s.tarifas() == {"autobus": 0.8, "tranvia": 0.85}
    p.alc_actualizar_mundo()
    p._alc_tarifas = {}
    base = p.precio("autobus", 10)
    p.alc_actualizar_mundo()
    assert p.precio("autobus", 10) == (int(round(base * 0.8)) if isinstance(base, int) else pytest.approx(base * 0.8))
    p.mundo = next(m for k, m in p.mapas.items() if k != "puerto_bravo")
    assert s.tarifas() == {}                                              # en otra localidad, no


def test_la_opcion_de_las_noticias_y_su_ayuda(robot):
    from juego import config, menus_juego
    assert config.POR_DEFECTO["alcaldia_red_noticias"] == "todas" and config.OPCIONES["alcaldia_red_noticias"] == list(alcaldia_red.NOTICIAS)
    raiz = menus_juego.opciones(robot.app, abrir=False)
    claves = {getattr(o, "clave", None): o for _, ops in raiz.registro.secciones for o in ops}
    assert len(claves["alcaldia_red_noticias"].ayuda) > 80
