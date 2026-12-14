"""Las clasificaciones y el Salón de la Fama (issue 165).

La local reúne las partidas guardadas de este ordenador y aparta las que tienen trucos; la de un servidor la calcula él con
lo que guarda y comprueba, solo con quien lo autoriza, y aparta lo descalificado, lo que tiene trucos y lo modificado. Desde
el menú principal se pregunta a todos los servidores de la lista sin entrar: el que no contesta, el antiguo y el que las
tiene apagadas lo dicen con una frase. El Salón de la Fama es una acción de un sitio de plaza que ya existe, y la huella del
mundo no cambia. No se toca ningún servidor real: todo corre en este equipo.
"""
import json
import socket
import threading
import time

import pygame
import pytest

from juego import cifrado, clasificaciones as C, clasificaciones_red as R, enlinea, menus_clasificaciones as MC, menus_juego, menus_partidas
from juego import mundo as M
from juego.menus import Menu
from servidor import clasificaciones as SC, nucleo, opciones
from test_enlinea import entrar
from test_servidor import Banco, Cli, mundo


# ====================================================================== ayudas
@pytest.fixture
def banco(tmp_path):
    b = Banco(tmp_path, clasificaciones="si", economia="si")
    yield b
    b.parar()


def _consulta(puerto, filtro=None, pub=""):
    """Lo que contesta un servidor a {"t": "clasif"} sin entrar."""
    return R.consultar({"dir": f"puertobravo://127.0.0.1:{puerto}"}, filtro, timeout=3.0, pub=pub)


def _ver(c, filtro=None):
    c.enviar({"t": "clasif", "que": "ver", "filtro": filtro or {}, "ref": 1})
    return c.leer("clasif", filtro=lambda m: m.get("que") == "tablas")


def _filas(r, tabla, que="filas"):
    return r["datos"][tabla][que]


def _con_misiones(banco, c, ids):
    """Las misiones que el servidor ha pagado a esa cuenta (lo que apunta economia._m_mision_ok)."""
    banco.hacer(lambda: banco.srv.alm.poner(c.ok["cuenta"], misiones=json.dumps(ids)))
    banco.hacer(lambda: setattr(banco.srv, "_cl_cache", None))


def _historia(n):
    mis = [k for k, m in mundo()["misiones"].items() if not m.get("repetible")]
    return mis[:n]


# ====================================================================== los datos y el servidor, de acuerdo
def test_los_datos_y_el_servidor_dicen_las_mismas_tablas_y_salones():
    d = M.cargar_datos(traducir=False)
    del_servidor = [t["id"] for t in C.tablas(d, "servidor")]
    assert del_servidor == [t for t in SC.TABLAS]
    assert [t["id"] for t in C.tablas(d, "servidor") if t.get("por_ciudad")] == list(SC.POR_CIUDAD)
    assert {s["mapa"] for s in C.salones(d)} == set(SC.SALONES)
    lugares = {(m["id"], l["id"]) for m in d["mapas"] for l in m.get("lugares", [])}
    for s in C.salones(d):
        assert (s["mapa"], s["lugar"]) in lugares, s                # un sitio que ya existe: no se crean lugares
    for t in C.tablas(d):
        assert t["nombre"] and t["mide"] and t["descripcion"] and t["desempate"], t["id"]
    assert all(t["id"] in C.MEDIDAS_LOCALES for t in C.tablas(d, "local"))
    assert not any(t["id"] in ("tiempo", "dias_seguidos") for t in C.tablas(d))


def test_la_huella_del_mundo_y_el_protocolo_no_cambian():
    assert mundo()["huella"] == "1d0b33876ae40ff3"
    assert enlinea.huella_datos(M.cargar_datos(traducir=False)) == "1d0b33876ae40ff3"
    assert enlinea.VERSION_RED == nucleo.VERSION_RED == 2
    assert "clasificaciones" in nucleo.FUNCIONES


def test_las_opciones_del_servidor_estan_descritas_y_apagadas_de_serie():
    assert opciones.POR_CLAVE["clasificaciones"].defecto == "no"
    assert opciones.POR_CLAVE["clasif_temporadas"].defecto == "no" and opciones.POR_CLAVE["clasif_temporada_dias"].defecto == 30
    for t in SC.TABLAS:
        o = opciones.POR_CLAVE["clasif_" + t]
        assert o.defecto == "si" and o.seccion == "clasificaciones_tablas" and o.ayuda and not o.reinicio
    for s in SC.SALONES:
        assert opciones.POR_CLAVE["clasif_salon_" + s].defecto == "si"
    assert "<code>clasif_historia</code>" in opciones.html_opciones() and "clasificaciones = no" in opciones.texto_conf()


# ====================================================================== el servidor
def test_apagadas_de_serie_y_un_servidor_antiguo_ni_se_entera(tmp_path):
    b = Banco(tmp_path)
    try:
        estado, r = _consulta(b.puerto)
        assert estado == R.APAGADAS and r["activa"] is False
        a = Cli(b, "Ana")
        assert a.ok["servidor"]["clasif"] == {"activa": False}
        a.enviar({"t": "clasif", "que": "permiso", "v": "nombre"})
        assert _ver(a)["activa"] is False
    finally:
        b.parar()


def test_solo_aparece_quien_lo_autoriza_y_como_quiere(banco):
    a, b = Cli(banco, "Ana"), Cli(banco, "Bea")
    assert a.ok["servidor"]["clasif"]["activa"] and a.ok["servidor"]["clasif"]["permiso"] == ""
    _con_misiones(banco, a, _historia(3))
    _con_misiones(banco, b, _historia(5))
    r = _ver(a)
    assert _filas(r, "historia") == [] and r["permiso"] == ""             # nadie ha contestado: no aparece nadie
    a.enviar({"t": "clasif", "que": "permiso", "v": "nombre"})
    assert a.leer("clasif", filtro=lambda m: m.get("que") == "permiso")["v"] == "nombre"
    r = _ver(a)
    assert [(x["n"], x["v"], x["p"]) for x in _filas(r, "historia")] == [("Ana", 3, 1)]
    assert r["datos"]["historia"]["yo"]["p"] == 1 and r["datos"]["historia"]["alrededor"]
    b.enviar({"t": "clasif", "que": "permiso", "v": "anonimo"})
    b.leer("clasif", filtro=lambda m: m.get("que") == "permiso")
    banco.hacer(lambda: setattr(banco.srv, "_cl_cache", None))
    filas = _filas(_ver(a), "historia")
    assert [(x["n"], x["a"], x["v"]) for x in filas] == [("", 1, 5), ("Ana", 0, 3)]
    assert all("c" not in x and "cuenta" not in x for x in filas)        # nada de la cuenta sale del servidor
    b.enviar({"t": "clasif", "que": "permiso", "v": "no"})
    b.leer("clasif", filtro=lambda m: m.get("que") == "permiso")
    assert [x["n"] for x in _filas(_ver(a), "historia")] == ["Ana"]
    # sin entrar, igual; y con su identidad, dónde está
    estado, r = _consulta(banco.puerto, pub=a.pub)
    assert estado == R.BIEN and [x["n"] for x in _filas(r, "historia")] == ["Ana"] and r["datos"]["historia"]["yo"]["n"] == "Ana"


def test_el_servidor_no_se_cree_los_totales_del_juego(banco):
    a = Cli(banco, "Ana")
    a.enviar({"t": "clasif", "que": "permiso", "v": "nombre"})
    a.leer("clasif", filtro=lambda m: m.get("que") == "permiso")
    barrios = [b["id"] for b in mundo()["mapas"]["puerto_bravo"]["barrios"]][:2]
    a.enviar({"t": "guardar", "p": {"jugador": {"barrios_vistos": barrios + ["barrio_inventado", "otro_mas"], "stats": {"misiones": 999},
                                                "completadas": ["m01", "m02"]}, "completadas": ["m01", "m02", "m03"]}, "ya": True})
    a.leer("guardado")
    a.enviar({"t": "clasif", "que": "ver", "datos": {"historia": {"filas": [{"n": "Ana", "v": 10 ** 6}]}}, "ref": 1})
    r = a.leer("clasif", filtro=lambda m: m.get("que") == "tablas")
    assert _filas(r, "historia") == []                                  # las misiones solo cuentan si las pagó el servidor
    assert [x["v"] for x in _filas(r, "exploracion")] == [2]           # solo los barrios que existen en su mundo
    r = _ver(a, {"ciudad": "puerto_bravo"})
    assert r["filtro"]["ciudad"] == "puerto_bravo" and _filas(r, "exploracion")[0]["v"] == 2
    r = _ver(a, {"ciudad": "monteferro"})
    assert _filas(r, "exploracion") == []


def test_trucos_juego_modificado_y_descalificados_van_aparte(banco):
    a, b, c = Cli(banco, "Ana"), Cli(banco, "Bea"), Cli(banco, "Ciro", huella="otra")
    for x, n in ((a, 4), (b, 3), (c, 2)):
        _con_misiones(banco, x, _historia(n))
        x.enviar({"t": "clasif", "que": "permiso", "v": "nombre"})
        x.leer("clasif", filtro=lambda m: m.get("que") == "permiso")
    b.enviar({"t": "guardar", "p": {"jugador": {"trucos": {"marcada": True}}}, "ya": True})
    b.leer("guardado")
    banco.hacer(lambda: setattr(banco.srv, "_cl_cache", None))
    r = _ver(a)
    assert [x["n"] for x in _filas(r, "historia")] == ["Ana"]
    assert sorted((x["n"], x["m"]) for x in _filas(r, "historia", "aparte")) == [("Bea", "trucos"), ("Ciro", "modificado")]
    # quien administra descalifica, oculta y rehabilita; cada orden queda en el registro de administración
    assert "descalificado" in banco.hacer(banco.srv.orden, "clasificacion descalificar Ana historia")
    r = _ver(a)
    assert _filas(r, "historia") == [] and ("Ana", "descalificada") in [(x["n"], x["m"]) for x in _filas(r, "historia", "aparte")]
    assert [x["n"] for x in _filas(r, "exploracion") + _filas(r, "historia", "aparte") if x["n"] == "Ana"]
    assert "oculto" in banco.hacer(banco.srv.orden, "leaderboard hide Ana")
    r = _ver(a)
    assert "Ana" not in [x["n"] for x in _filas(r, "historia") + _filas(r, "historia", "aparte")]
    assert "vuelve a puntuar" in banco.hacer(banco.srv.orden, "clasificacion rehabilitar Ana")
    assert [x["n"] for x in _filas(_ver(a), "historia")] == ["Ana"]
    registro = [o for _, _, o in banco.srv._cm()["admin"]]
    assert "clasificacion descalificar Ana historia" in registro and "leaderboard hide Ana" in registro
    assert "Ana" in banco.hacer(banco.srv.orden, "clasificacion ver historia")


def test_borrar_una_tabla_pide_confirmacion_y_apagarla_no_borra_nada(banco):
    a = Cli(banco, "Ana")
    _con_misiones(banco, a, _historia(3))
    a.enviar({"t": "clasif", "que": "permiso", "v": "anonimo"})
    a.leer("clasif", filtro=lambda m: m.get("que") == "permiso")
    assert _filas(_ver(a), "historia")[0]["v"] == 3
    banco.hacer(banco.srv.aplicar_config, {"clasif_historia": "no"})
    r = _ver(a)
    assert "historia" not in r["tablas"] and "historia" not in r["datos"]  # el servidor dice cuáles hay: el juego no puede forzarla
    banco.hacer(banco.srv.aplicar_config, {"clasif_historia": "si"})
    assert _filas(_ver(a), "historia")[0]["v"] == 3                     # vuelve con lo que tenía
    assert "confirmar" in banco.hacer(banco.srv.orden, "clasificacion borrar historia")
    assert _filas(_ver(a), "historia")[0]["v"] == 3                     # sin confirmar, nada
    assert "a cero" in banco.hacer(banco.srv.orden, "clasificacion borrar historia confirmar")
    assert _filas(_ver(a), "historia") == []
    _con_misiones(banco, a, _historia(5))
    assert _filas(_ver(a), "historia")[0]["v"] == 2                     # cuenta lo de después


def test_las_temporadas_guardan_su_foto_y_el_jugador_puede_borrar_su_historial(banco):
    banco.hacer(banco.srv.aplicar_config, {"clasif_temporadas": "si"})
    a = Cli(banco, "Ana")
    a.enviar({"t": "clasif", "que": "permiso", "v": "nombre"})
    a.leer("clasif", filtro=lambda m: m.get("que") == "permiso")
    _ver(a, {"temporada": "actual"})                                     # empieza la temporada 1
    _con_misiones(banco, a, _historia(4))
    r = _ver(a, {"temporada": "actual"})
    assert r["temporadas"]["si"] and r["temporadas"]["actual"] == 1 and _filas(r, "historia")[0]["v"] == 4
    assert "cerrada" in banco.hacer(banco.srv.orden, "clasificacion temporada cerrar")
    assert a.leer("clasif", filtro=lambda m: m.get("que") == "temporada")["n"] == 2
    r = _ver(a, {"temporada": "actual"})
    assert r["temporadas"]["actual"] == 2 and _filas(r, "historia") == []
    r = _ver(a, {"temporada": 1})
    assert r["filtro"]["temporada"] == 1 and [(x["n"], x["v"]) for x in _filas(r, "historia")] == [("Ana", 4)]
    assert {"temporada": 1, "tabla": "historia", "n": "Ana", "a": 0} in r["campeones"]
    assert _filas(_ver(a), "historia")[0]["v"] == 4                     # la de siempre sigue
    a.enviar({"t": "clasif", "que": "borrar"})
    a.leer("clasif", filtro=lambda m: m.get("que") == "borrado")
    assert _filas(_ver(a), "historia") == [] and _filas(_ver(a, {"temporada": 1}), "historia") == []
    # la temporada también se cierra sola al cumplir sus días
    banco.reloj.t += 31 * 86400
    banco.hacer(banco.srv.clasif_paso)
    assert _ver(a, {"temporada": "actual"})["temporadas"]["actual"] == 3


def test_las_misiones_en_grupo_las_cuenta_el_servidor(banco):
    a = Cli(banco, "Ana")
    banco.hacer(banco.srv.clasif_evento, banco.srv.jugadores[a.id], "grupo")
    a.enviar({"t": "clasif", "que": "permiso", "v": "nombre"})
    a.leer("clasif", filtro=lambda m: m.get("que") == "permiso")
    assert [x["v"] for x in _filas(_ver(a), "grupo")] == [1]


# ====================================================================== sin entrar: el que no contesta y el antiguo
class _Falso:
    """Un servidor de mentira: uno antiguo lee la primera línea y corta; uno callado acepta y no dice nada."""

    def __init__(self, callado):
        self.s = socket.socket()
        self.s.bind(("127.0.0.1", 0))
        self.s.listen(8)
        self.puerto = self.s.getsockname()[1]
        self.callado, self.abiertas = callado, []
        threading.Thread(target=self._atender, daemon=True).start()

    def _atender(self):
        while True:
            try:
                c, _ = self.s.accept()
            except OSError:
                return
            self.abiertas.append(c)
            if not self.callado:
                try:
                    c.settimeout(2)
                    c.recv(4096)
                except OSError:
                    pass
                c.close()

    def cerrar(self):
        self.s.close()
        for c in self.abiertas:
            c.close()


def _puerto_cerrado():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def test_sin_entrar_se_sabe_si_no_contesta_o_es_antiguo():
    antiguo, callado = _Falso(False), _Falso(True)
    try:
        assert _consulta(antiguo.puerto)[0] == R.ANTIGUO
        assert _consulta(_puerto_cerrado())[0] == R.NO_CONTESTA
        t0 = time.time()
        assert R.consultar({"dir": f"puertobravo://127.0.0.1:{callado.puerto}"}, timeout=0.5)[0] == R.NO_CONTESTA
        assert time.time() - t0 < 6                                        # tiempo corto, sin esperas largas
    finally:
        antiguo.cerrar()
        callado.cerrar()


def test_desde_el_menu_principal_una_frase_por_servidor(robot, banco):
    app = robot.app
    antiguo = _Falso(False)
    try:
        app.cfg["servidores"] = [{"nombre": "Bueno", "dir": f"puertobravo://127.0.0.1:{banco.puerto}", "cert": ""},
                                 {"nombre": "Viejo", "dir": f"puertobravo://127.0.0.1:{antiguo.puerto}", "cert": ""},
                                 {"nombre": "Apagado", "dir": f"puertobravo://127.0.0.1:{_puerto_cerrado()}", "cert": ""}]
        m = app.pila[-1]
        m.i = next(k for k, o in enumerate(m.opciones) if o.texto == "Clasificaciones")
        robot.tecla(pygame.K_RETURN)
        cl = app.pila[-1]
        assert cl.titulo == "Clasificaciones"
        cl.i = next(k for k, o in enumerate(cl.opciones) if o.texto == "De los servidores")
        robot.tecla(pygame.K_RETURN)
        lista = app.pila[-1]
        textos = [o.texto for o in lista.opciones]
        assert textos[0].startswith("Bueno: ") and "tablas" in textos[0]
        assert textos[1] == "Viejo: es de una versión anterior, sin clasificaciones."
        assert textos[2] == "Apagado: no contesta."
        lista.i = 0
        robot.tecla(pygame.K_RETURN)
        tablas = app.pila[-1]
        assert tablas.titulo.startswith("Clasificaciones de ") and any("todavía no aparece nadie" in o.texto for o in tablas.opciones)
    finally:
        antiguo.cerrar()


def test_la_espera_suena_dice_como_va_y_se_cancela(robot):
    app = robot.app
    callado = _Falso(True)
    try:
        app.conectar_en_hilo = True
        sonados = []
        original = app.mez.sonar
        app.mez.sonar = lambda nombre, *a, **kw: (sonados.append(nombre), original(nombre, *a, **kw))[1]
        app.cfg["servidores"] = [{"nombre": "Callado", "dir": f"puertobravo://127.0.0.1:{callado.puerto}", "cert": ""}]
        MC.de_servidores(app)
        assert isinstance(app.pila[-1], MC.Espera)
        robot.frames(75)
        assert "espera_servidor" in sonados
        robot.tecla(pygame.K_a)
        assert "Han contestado 0 de 1" in robot.dicho()
        robot.tecla(pygame.K_ESCAPE)
        assert not isinstance(app.pila[-1], MC.Espera) and "Cancelado" in robot.dicho()
    finally:
        app.conectar_en_hilo = False
        callado.cerrar()


# ====================================================================== la local
def _guardar(p, ranura):
    assert menus_juego.escribir_ranura(p, ranura)


def test_la_local_reune_las_partidas_y_aparta_las_de_trucos(robot):
    app = robot.app
    p = robot.nueva_partida()
    p.j.nombre = "Lola"
    p.completadas = [m["id"] for m in p.datos["misiones"][:3]]
    p.j.stats["servicios"] = 7
    _guardar(p, "1")
    p.id_partida = None                                   # otra partida distinta
    p.ranura = None
    p.j.nombre = "Tito"
    p.completadas = [m["id"] for m in p.datos["misiones"][:5]]
    p.j.stats["servicios"] = 2
    _guardar(p, "2")
    p.id_partida = None
    p.ranura = None
    p.j.nombre = "Trampas"
    p.completadas = [m["id"] for m in p.datos["misiones"][:9]]
    p.j.trucos = {"marcada": True}
    _guardar(p, "3")
    r = C.local(app.datos)
    assert r["nombre"] == "Local, sin verificar" and r["local"]
    hist = r["datos"]["historia"]
    assert [(x["n"], x["v"], x["p"]) for x in hist["filas"]] == [("Tito, partida 2", 5, 1), ("Lola, partida 1", 3, 2)]
    assert [(x["n"], x["m"]) for x in hist["aparte"]] == [("Trampas, partida 3", "trucos")]
    assert [x["v"] for x in r["datos"]["trabajos"]["filas"]] == [7, 2]
    assert "grupo" not in r["tablas"] and "duelos" not in r["tablas"]   # las del servidor no salen en la local
    # el récord de la semana va rotando entre las tablas que tienen a alguien
    con = [t for t in r["tablas"] if r["datos"][t]["filas"]]
    assert len({C.record_semana(r, s)[0] for s in range(len(con))}) == len(con)
    # la ficha: sus puestos, su título por ir primero y sus insignias
    ficha = " ".join(C.ficha(app.datos, r, hist["filas"][0]))
    assert "Historia: puesto 1" in ficha and "Cronista de la ciudad" in ficha
    # nada se escribe fuera de las partidas: la local no sube nada ni guarda nada aparte
    assert menus_partidas.leer_ranura("1")["jugador"]["nombre"] == "Lola"


def test_la_local_desde_el_menu_con_a_mi_alrededor_y_la_ficha(robot):
    app = robot.app
    p = robot.nueva_partida()
    p.completadas = [m["id"] for m in p.datos["misiones"][:2]]
    _guardar(p, "1")
    while len(app.pila) > 1:
        app.cerrar(app.pila[-1])
    app.partida = None
    MC.principal(app)
    cl = app.pila[-1]
    cl.i = 0
    robot.tecla(pygame.K_RETURN)
    tablas = app.pila[-1]
    assert tablas.titulo == "Clasificación local, sin verificar"
    tablas.i = next(k for k, o in enumerate(tablas.opciones) if o.texto.startswith("Historia: "))
    robot.tecla(pygame.K_RETURN)
    t = app.pila[-1]
    assert t.opciones[0].texto.startswith("1. ") and ", 2 misiones, el " in t.opciones[0].texto and t.opciones[0].texto.endswith("Eres tú")
    t.i = next(k for k, o in enumerate(t.opciones) if o.texto.startswith("A mi alrededor"))
    robot.tecla(pygame.K_RETURN)
    assert app.pila[-1].titulo == "Historia, a tu alrededor"
    app.pila[-1].i = 0
    robot.tecla(pygame.K_RETURN)
    assert app.pila[-1].titulo.startswith("Ficha de ")
    # con la opción apagada, no hay local
    app.cfg["clasificaciones"] = False
    MC.abrir_local(app)
    assert "está apagada" in robot.dicho()


def test_el_salon_de_la_fama_esta_en_la_plaza_sin_crear_lugares(robot):
    app = robot.app
    p = robot.nueva_partida()
    sonados = []
    original = app.mez.sonar
    app.mez.sonar = lambda nombre, *a, **kw: (sonados.append(nombre), original(nombre, *a, **kw))[1]
    plaza = p.lug("plaza_mayor")
    assert plaza is not None and plaza.mapa == "puerto_bravo"
    ops = p.sis.clasif.opciones_lugar(plaza)
    assert [o.texto for o in ops] == ["Salón de la Fama de la Plaza Mayor"]
    assert p.sis.clasif.opciones_lugar(p.lug("bar_gaviota")) == []
    ops[0].accion()
    salon = app.pila[-1]
    assert isinstance(salon, Menu) and salon.titulo == "Salón de la Fama de la Plaza Mayor" and "fama" in sonados
    textos = [o.texto for o in salon.opciones]
    assert any(x.startswith("Historia: ") for x in textos) and any("semana" in x for x in textos)
    assert any(x == "Qué mide Historia" for x in textos)
    app.cfg["clasificaciones"] = False
    assert p.sis.clasif.opciones_lugar(plaza) == []


def test_las_opciones_del_juego_con_su_ayuda_y_en_la_foto(robot):
    from juego import config, opciones_dep
    assert config.POR_DEFECTO["clasificaciones"] is True and config.POR_DEFECTO["clasif_permiso"] == "preguntar"
    assert config.OPCIONES["clasif_permiso"] == ["preguntar", "nombre", "anonimo", "no"]
    assert "clasificaciones" in opciones_dep.FOTO
    raiz = menus_juego.opciones(robot.app, abrir=False)
    claves = {getattr(o, "clave", None): o for _, ops in raiz.registro.secciones for o in ops}
    for k in ("clasificaciones", "clasif_permiso"):
        assert k in claves and len(claves[k].ayuda) > 80, k


# ====================================================================== en un servidor, con el juego de verdad
def test_en_un_servidor_se_pregunta_una_vez_y_se_ven_sus_tablas(robot, banco):
    app = robot.app
    p = entrar(robot, banco, "Marta")
    assert p.sis.clasif.info()["activa"] and p.sis.clasif.info()["permiso"] == ""
    while app.pila[-1] is not p:
        app.cerrar(app.pila[-1])
    robot.frames(40)
    pregunta = app.pila[-1]
    assert isinstance(pregunta, Menu) and "clasificaciones" in pregunta.titulo
    pregunta.i = next(k for k, o in enumerate(pregunta.opciones) if o.texto == "Sí, como anónimo")
    robot.tecla(pygame.K_RETURN)
    fin = time.time() + 5
    while time.time() < fin and p.sis.clasif.info()["permiso"] != "anonimo":
        robot.frames(2)
    assert p.sis.clasif.info()["permiso"] == "anonimo"
    cuenta = banco.srv.jugadores[next(iter(k for k, j in banco.srv.jugadores.items() if j.nombre == "Marta"))].cuenta
    assert banco.hacer(banco.srv._cl_permiso, cuenta) == "anonimo"
    robot.frames(40)
    assert not (isinstance(app.pila[-1], Menu) and "clasificaciones" in app.pila[-1].titulo)       # una sola vez
    MC.en_partida(p)
    fin = time.time() + 6
    while time.time() < fin and isinstance(app.pila[-1], MC.Espera):
        robot.frames(2)
    tablas = app.pila[-1]
    assert tablas.titulo.startswith("Clasificaciones de ")
    textos = [o.texto for o in tablas.opciones]
    assert any(x.startswith("Tu sitio: como anónimo") for x in textos) and any(x.startswith("Historia: ") for x in textos)
