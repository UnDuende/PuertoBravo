"""1.8.4: el ordenador portátil y las aplicaciones de tus aparatos (portatil.py). Mayúsculas M abre el portátil; se compra
en las tiendas de portatil.json; gasta batería y se carga en casa, en un sitio con enchufe o con una batería externa; se
puede perder. Cada cosa del móvil es una aplicación que se pone en el móvil, en el portátil o en los dos, también las que
añade cualquier módulo, sin registrarlas a mano."""
import json
import os

import pygame

from juego import config, i18n, mando, ayuda, opciones_dep, rutas, portatil as P, menus_juego
from juego.menus import Menu, Opcion
from juego.entidades import Jugador


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    p.mision = None
    return p


def _cerrar(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.cerrar(robot.app.pila[-1])


def _ids(menu):
    return [aid for aid, _ in P.ids_de([o for o in menu.opciones if not o.texto.startswith(("Volver", "Aplicaciones de tus aparatos", "Portátil:"))])]


def _dar(p, modelo="teclea_14"):
    P.estado(p).update(modelo=modelo, bateria=100.0, donde="")


# ====================================================================== opciones y datos
def test_las_opciones_existen_y_viajan_con_la_partida():
    for k, serie, valores in (("aparatos_reparto", "los_dos", ["los_dos", "recomendado"]), ("portatil_bateria", "normal", ["normal", "larga", "corta", "no"]),
                              ("portatil_perdida", "normal", ["normal", "a_menudo", "no"])):
        assert config.POR_DEFECTO[k] == serie
        assert config.OPCIONES[k] == valores
        assert k in opciones_dep.FOTO
    vistas = []

    def lista_p(clave, nombre, valores, ayuda, depende=None):
        vistas.append((clave, valores, ayuda))
        return clave
    P.opciones(lista_p, None, opciones_dep.Depende)
    assert {c for c, _, _ in vistas} == {"aparatos_reparto", "portatil_bateria", "portatil_perdida", "movil_categorias"}      # y el móvil por categorías (issue 254)
    for c, v, a in vistas:
        assert set(v) == set(config.OPCIONES[c]) and len(a) > 120


def test_la_seccion_esta_en_opciones(robot):
    robot.nueva_partida()
    m = menus_juego.opciones(robot.app, abrir=False)
    textos = [o.texto for o in m.opciones]
    assert any(t.startswith("El móvil y el portátil") for t in textos)


def test_los_datos_estan_en_el_json_y_las_tiendas_existen(robot):
    with open(os.path.join(rutas.DATOS, "portatil.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d) == set(P.SECCIONES)
    p = _partida(robot)
    assert len(P.modelos(p)) >= 4 and len({m["precio"] for m in P.modelos(p)}) >= 4
    for t in P.tiendas(p):
        assert t["id"] in p.lugares, t["id"]
        for mid in t["modelos"]:
            assert P.modelo_def(p, mid) is not None
    assert "servicios" in P.AJ.lista("solo_movil") and "llamar_al_112_emergencias" in P.AJ.lista("solo_movil")


def test_el_editor_lo_puede_editar():
    from editor.esquema import ESQUEMAS, SECCIONES
    claves = {s[0] for s in SECCIONES}
    assert set(P.SECCIONES) <= claves
    campos = {cp["k"] for cp in ESQUEMAS["ajuste_portatil"]["campos"]}
    assert set(P.AJ._n) <= campos and set(P.AJ._l) <= campos


# ====================================================================== sin portátil, y comprarlo
def test_sin_portatil_mayusculas_m_dice_donde_se_compra_y_todo_esta_en_el_movil(robot):
    p = _partida(robot)
    robot.tecla(pygame.K_m, pygame.KMOD_SHIFT)
    assert robot.app.pila[-1] is p
    dicho = robot.dicho()
    assert "No tienes ordenador portátil" in dicho and "Bazar Oriental" in dicho
    m = menus_juego.movil(p)
    assert m.opciones[-2].texto.startswith("Aplicaciones de tus aparatos: aún no tienes portátil")
    P.estado(p)["apps"]["estadisticas"] = "portatil"                # sin portátil, aunque esté puesta allí, sale en el móvil
    m.refrescar(False)
    assert "estadisticas" in _ids(m)


def test_comprar_en_el_bazar_y_abrir_con_mayusculas_m(robot):
    p = _partida(robot)
    p.j.dinero = 5000
    ops = P.opciones_tienda(p, p.lugares["bazar"])
    assert len(ops) == 6 and ops[-1].texto.startswith("Batería externa")
    teclea = next(o for o in ops if "Teclea 14" in o.texto)
    precio = P.precio(p, P.modelo_def(p, "teclea_14"), p.lugares["bazar"])
    teclea.accion()
    assert P.estado(p)["modelo"] == "teclea_14" and p.j.dinero == 5000 - precio
    assert "Mayúsculas M lo abre" in robot.dicho()
    ops[-1].accion()
    assert P.estado(p)["externa"] == P.AJ.entero("externa_cargas")
    assert P.opciones_tienda(p, p.lugares["armeria_puerto"]) == []        # no todas las tiendas venden portátiles
    robot.tecla(pygame.K_m, pygame.KMOD_SHIFT)
    cima = robot.app.pila[-1]
    assert isinstance(cima, Menu) and cima.titulo.startswith("Portátil")
    assert cima.opciones[0].texto.startswith("Portátil: un Teclea 14")
    assert "estadisticas" in _ids(cima) and "llamar_al_112_emergencias" not in _ids(cima)     # las llamadas, solo en el móvil
    _cerrar(robot)
    # comprar otro descuenta algo por el viejo
    dinero = p.j.dinero
    brisa = next(o for o in P.opciones_tienda(p, p.lugares["bazar"]) if "Brisa" in o.texto)
    brisa.accion()
    viejo = int(P.precio(p, P.modelo_def(p, "teclea_14"), p.lugares["bazar"]) * P.AJ("recompra_pct") / 100)
    assert P.estado(p)["modelo"] == "brisa_13" and dinero - p.j.dinero == P.precio(p, P.modelo_def(p, "brisa_13"), p.lugares["bazar"]) - viejo


def test_la_tienda_lo_ofrece_en_su_menu(robot):
    p = _partida(robot)
    menus_juego._tienda(p, p.lugares["bazar"])
    assert any("Ordenador portátil" in o.texto for o in robot.app.pila[-1].opciones)


# ====================================================================== mover las aplicaciones
def test_mover_aplicaciones_entre_los_aparatos(robot):
    p = _partida(robot)
    _dar(p)
    movil = menus_juego.movil(p)
    assert "estadisticas" in _ids(movil)
    movil.opciones[-2].accion()                                      # Aplicaciones de tus aparatos
    apps = robot.app.pila[-1]
    assert apps.titulo == "Aplicaciones de tus aparatos"
    k = next(i for i, o in enumerate(apps.opciones) if o.texto.startswith("Estadísticas"))
    assert apps.opciones[k].texto == "Estadísticas: en los dos"
    apps.i = k
    robot.tecla(pygame.K_RETURN)
    assert apps.opciones[k].texto == "Estadísticas: solo en el móvil"
    robot.tecla(pygame.K_RETURN)
    assert apps.opciones[k].texto == "Estadísticas: solo en el portátil" and P.estado(p)["apps"]["estadisticas"] == "portatil"
    _cerrar(robot)
    movil = menus_juego.movil(p)
    assert "estadisticas" not in _ids(movil) and movil.opciones[-2].texto == "Aplicaciones de tus aparatos: 1 en el otro aparato"
    _cerrar(robot)
    port = P.abrir(p)
    assert "estadisticas" in _ids(port) and "inventario" in _ids(port)
    _cerrar(robot)
    # el 112 no se mueve
    menus_juego.movil(p).opciones[-2].accion()
    apps = robot.app.pila[-1]
    k = next(i for i, o in enumerate(apps.opciones) if o.texto.startswith("Llamar al 112"))
    assert "siempre en el móvil" in apps.opciones[k].texto
    apps.i = k
    robot.tecla(pygame.K_RETURN)
    assert "se queda en el móvil" in robot.dicho() and "llamar_al_112_emergencias" not in P.estado(p)["apps"]


def test_el_reparto_recomendado_y_volver_a_todo_en_los_dos(robot):
    p = _partida(robot, aparatos_reparto="recomendado")
    _dar(p)
    movil = menus_juego.movil(p)
    ids = _ids(movil)
    assert "estadisticas" not in ids and "politica_municipal" not in ids and "agenda" in ids and "inventario" in ids
    _cerrar(robot)
    port = P.abrir(p)
    ids = _ids(port)
    assert "estadisticas" in ids and "agenda" not in ids and "lugares_y_gps" not in ids and "inventario" in ids
    port.opciones[-2].accion()
    apps = robot.app.pila[-1]
    next(o for o in apps.opciones if o.texto == "Volver a ponerlo todo en los dos aparatos").accion()
    assert p.cfg["aparatos_reparto"] == "los_dos"
    assert all(o.texto.endswith(("en los dos", "es una llamada")) for o in apps.opciones if ": " in o.texto)


def test_una_entrada_que_anade_cualquier_modulo_aparece_y_se_mueve(robot, monkeypatch):
    p = _partida(robot)
    _dar(p)
    from juego import menus_trucos
    original = menus_trucos.opciones_movil
    cuenta = {"n": 3}

    def con_la_mia(p_, Opcion_):
        return original(p_, Opcion_) + [Opcion_(lambda: "Mi aplicación de prueba: {n} cosas".format(n=cuenta["n"]), lambda: None)]
    monkeypatch.setattr(menus_trucos, "opciones_movil", con_la_mia)
    movil = menus_juego.movil(p)
    assert "mi_aplicacion_de_prueba" in _ids(movil)
    movil.opciones[-2].accion()
    apps = robot.app.pila[-1]
    k = next(i for i, o in enumerate(apps.opciones) if o.texto.startswith("Mi aplicación de prueba"))
    apps.i = k
    robot.tecla(pygame.K_RETURN)
    robot.tecla(pygame.K_RETURN)
    assert P.estado(p)["apps"]["mi_aplicacion_de_prueba"] == "portatil"
    _cerrar(robot)
    cuenta["n"] = 9                                                  # el texto cambia con el estado: el identificador no
    assert "mi_aplicacion_de_prueba" not in _ids(menus_juego.movil(p))
    _cerrar(robot)
    assert "mi_aplicacion_de_prueba" in _ids(P.abrir(p))


def test_un_texto_que_cambia_del_todo_se_reconoce_por_lo_que_hace(robot):
    p = _partida(robot)
    _dar(p)

    def abrir_cosa():
        pass
    a = Opcion(lambda: "Hoy hace sol", abrir_cosa)
    [(aid, _)] = P.ids_de([a])
    P.estado(p)["apps"][a._akey] = "portatil"
    b = Opcion(lambda: "Hoy llueve", abrir_cosa)
    [(aid2, _)] = P.ids_de([b])
    assert aid2 != aid and P.donde_app(p, aid2, b._akey) == "portatil"


def test_el_identificador_sale_del_espanol_aunque_el_juego_vaya_en_otro_idioma(monkeypatch):
    monkeypatch.setitem(i18n._estado, "textos", {"Agenda: {r}": "Diary: {r}"})
    o = Opcion(lambda: i18n.tr("Agenda: {r}").format(r=2), lambda: None)
    assert o.texto == "Diary: 2" and P.id_app(o) == "agenda"
    assert i18n._estado["textos"] == {"Agenda: {r}": "Diary: {r}"}
    o2 = Opcion(lambda: "x", lambda: None)
    o2.app_aparatos = "propia"
    assert P.id_app(o2) == "propia"


# ====================================================================== usarlo: dónde sí y dónde no
def test_al_volante_en_marcha_o_corriendo_no_y_andando_te_paras(robot):
    p = _partida(robot)
    _dar(p)
    p.casa_aqui = lambda radio=None: None
    robot.app.teclas.update({pygame.K_UP, pygame.K_LSHIFT})
    assert "Corriendo" in P.motivo_no(p)
    robot.app.teclas.discard(pygame.K_LSHIFT)
    assert P.motivo_no(p) == ""
    m = P.abrir(p)
    assert m is not None and pygame.K_UP not in robot.app.teclas
    _cerrar(robot)

    class V:
        vel = 10.0
    p.j.veh = V()
    try:
        assert "Al volante" in P.motivo_no(p)
        V.vel = 0.0
        assert P.motivo_no(p) == ""
    finally:
        p.j.veh = None


def test_dejarlo_en_casa_y_cargar_alli(robot):
    p = _partida(robot)
    _dar(p)
    casa = next(l for l in p.lugares.values() if l.tipo == "casa")
    p.casa_aqui = lambda radio=None: casa
    m = P.abrir(p)
    dejar = next(o for o in m.opciones if o.texto == "Dejarlo aquí, enchufado")
    P.estado(p)["bateria"] = 10.0
    dejar.accion()
    assert P.estado(p)["donde"] == casa.id
    p.casa_aqui = lambda radio=None: None
    assert "está en" in P.motivo_no(p)
    p.reloj += 60
    p.casa_aqui = lambda radio=None: casa
    m = P.abrir(p)
    assert P.estado(p)["bateria"] > 10.0 + 30
    next(o for o in m.opciones if o.texto == "Llevártelo encima").accion()
    assert P.estado(p)["donde"] == ""


# ====================================================================== la batería
def test_la_bateria_se_gasta_avisa_y_se_apaga(robot):
    p = _partida(robot)
    _dar(p)
    st = P.estado(p)
    por_minuto = P._gasto_por_minuto(p) * P.AJ("uso_minutos")
    P.gastar(p, 60)
    assert abs(st["bateria"] - (100 - por_minuto)) < 0.01
    st["bateria"] = 21.0
    P.gastar(p, 60 * 2.0 / por_minuto)
    assert "batería al 19 por ciento" in robot.dicho()
    P.gastar(p, 60, enchufado=True)
    assert st["bateria"] > 19.0
    p.casa_aqui = lambda radio=None: None
    p.mundo.lugares = {k: v for k, v in p.mundo.lugares.items() if v.tipo not in P.AJ.lista("tipos_enchufe")}
    m = P.abrir(p)
    st["bateria"] = 0.0
    m.t -= 5
    m.al_entrar()
    assert m not in robot.app.pila and "sin batería" in robot.dicho()
    robot.tecla(pygame.K_m, pygame.KMOD_SHIFT)
    assert robot.app.pila[-1] is p
    st["externa"] = 1                                               # con la batería externa, se conecta sola
    m = P.abrir(p)
    assert m is not None and st["externa"] == 0 and st["bateria"] > 50


def test_sin_bateria_en_opciones_no_se_gasta(robot):
    p = _partida(robot, portatil_bateria="no")
    _dar(p)
    P.gastar(p, 6000)
    assert P.estado(p)["bateria"] == 100.0 and P.bateria_txt(p) == ""
    p.cfg["portatil_bateria"] = "corta"
    P.gastar(p, 60)
    p2 = 100 - P.estado(p)["bateria"]
    P.estado(p)["bateria"] = 100.0
    p.cfg["portatil_bateria"] = "normal"
    P.gastar(p, 60)
    assert abs(p2 - 2 * (100 - P.estado(p)["bateria"])) < 0.01


# ====================================================================== perderlo
def test_te_lo_pueden_robar_en_la_calle_y_en_casa(robot, monkeypatch):
    p = _partida(robot)
    _dar(p)
    monkeypatch.setattr(P.random, "random", lambda: 0.0)
    frase = P.al_robo_calle(p)
    assert "portátil" in frase and P.estado(p)["modelo"] == "" and not P.tiene(p)
    _dar(p)
    P.estado(p)["donde"] = "casa_x"
    assert P.al_robo_calle(p) == ""                                 # en casa no te lo roban en la calle
    assert "portátil" in P.al_robo_casa(p, "casa_x") and not P.tiene(p)
    _dar(p)
    p.cfg["portatil_perdida"] = "no"
    assert P.al_robo_calle(p) == "" and P.tiene(p)


# ====================================================================== servidor, partida vieja y mando
def test_en_un_servidor_va_siempre_y_no_se_vende(robot):
    p = _partida(robot)
    p.en_servidor = True
    try:
        assert P.tiene(p) and P.motivo_no(p) == ""
        m = P.abrir(p)
        assert m is not None and not m.opciones[0].texto.startswith("Portátil:")
        _cerrar(robot)
        p.j.dinero = 5000
        P.opciones_tienda(p, p.lugares["bazar"])[0].accion()
        assert P.estado(p)["modelo"] == "" and p.j.dinero == 5000 and "servidor" in robot.dicho()
    finally:
        p.en_servidor = False


def test_una_partida_vieja_carga_sin_portatil_y_se_guarda_con_el():
    viejo = Jugador().a_dict()
    viejo.pop("portatil")
    j = Jugador()
    j.de_dict(viejo)
    assert j.portatil == {}
    j.portatil = {"modelo": "brisa_13", "apps": {"estadisticas": "portatil"}}
    j2 = Jugador()
    j2.de_dict(json.loads(json.dumps(j.a_dict())))
    assert j2.portatil["apps"]["estadisticas"] == "portatil"


def test_mando_y_ayuda():
    assert mando.ACCIONES["portatil"][1] == pygame.K_m and mando.ACCIONES["portatil"][2] == pygame.KMOD_SHIFT
    assert any(e[1] == pygame.K_m and e[2] == pygame.KMOD_SHIFT and e[3] == "ambos" for e in mando.MENU_ACCIONES)
    assert any(et == "Mayúsculas M" for et, _ in ayuda.TECLAS["general"])
