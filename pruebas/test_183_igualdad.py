"""La 1.8.3, igualdad y arreglos: ceder un negocio aunque haya algo suyo en marcha (issue 76), el GPS que sigue tras un
salto con rampa, la estética para todos (depilación, uñas y maquillaje con el mismo peso que la barba) y la vida social y el
contenido para adultos que valen igual con un protagonista y con una protagonista."""
import json
import math
import os
import types

import pygame
import pytest

from juego import acrobacias, catalogo_sonidos, ceder as C, menus_adultos, menus_juego, menus_vida_prot as MV, mundo as M, rutas, sintesis, sistemas
from juego import vida_protagonista as V
from juego.ciudad_viva import Escena
from juego.menus import Menu
from pruebas.cuentas import SONIDOS
from ayudas.menus import cambiar_opcion

NUEVOS = ("tarea_cancelada", "gps_recalcula", "depilacion_cera", "lima_unas", "maquillaje_brocha")


def _partida(robot, genero="h", **opciones):
    p = robot.nueva_partida()
    p.j.genero = genero
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.j.dinero = 300000
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    return p


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    robot.frames(1)
    return l


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


def _textos(robot):
    return [o.texto for o in robot.app.pila[-1].opciones]


def _cerrar(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.pila.pop()


def _vivir(robot, tope=80):
    for _ in range(tope):
        if isinstance(robot.app.pila[-1], Escena):
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
        else:
            return


def _dicho(robot, desde=0):
    return " | ".join(robot.app.voz.registro[desde:])


def _oir(p, monkeypatch):
    oidos = []
    real, real_app = p.son, p.app.son
    monkeypatch.setattr(p, "son", lambda nombre, *a, **k: (oidos.append(nombre), real(nombre, *a, **k))[1])
    monkeypatch.setattr(p.app, "son", lambda nombre, *a, **k: (oidos.append(nombre), real_app(nombre, *a, **k))[1])
    return oidos


def _comprado(p, ident="lavanderia", dias=60):
    l = p.lugares[ident]
    p.j.propiedades.append(l.id)
    p.hon_emp(l)
    p.ced()["adquirido"][l.id] = p.dia - dias
    return l


# ====================================================================== 1. ceder con lo que hay en marcha (issue 76)
def test_ceder_la_nave_con_su_pedido_en_curso_lo_cancela_limpio(robot, monkeypatch):
    p = _partida(robot, consecuencias="normal")
    nave = p.lugares["nave_exportacion"]
    assert p.imp_comprar(nave)[0]
    ok, _ = p.exp_buscar(nave, p.exp_pedidos()[0])
    assert ok and p.mision and p.ced_mision_ligada(nave)
    assert p.gps is not None
    assert C.AJ.frase("frases_tareas", local="X", lista="Y")                   # la frase de los datos
    assert p.ced_motivo(nave) == ""                                           # antes: «Ahora estás con una misión»
    resumen = p.ced_resumen(nave)
    assert "se cancela al momento" in resumen and "Pedido de exportación" in resumen
    oidos = _oir(p, monkeypatch)
    fallos = dict(p.fallos)
    ok, _ = p.ced_ceder(nave)
    assert ok and p.mision is None and not p.imp_tuyo(nave)
    assert p.gps is None or not p.gps.get("auto")                             # sin GPS de la misión colgado
    assert p.fallos == fallos and robot.app.pila[-1] is p                     # no cuenta como fallo ni abre el menú de misión fallida
    assert "tarea_cancelada" in oidos and "ceder_llaves" in oidos
    assert "se cancela lo que tenías en marcha" in robot.dicho()


def test_ceder_desde_su_menu_con_el_encargo_en_marcha(robot):
    p = _partida(robot, consecuencias="normal")
    nave = p.lugares["nave_exportacion"]
    p.imp_comprar(nave)
    p.exp_buscar(nave, p.exp_pedidos()[0])
    _cerrar(robot)
    menus_juego.lugar(p, nave)
    _elegir(robot, "Ceder el negocio a Los Tiburones")
    conf = robot.app.pila[-1]
    assert "se cancela al momento" in conf.titulo and "Pedido de exportación" in conf.titulo
    _elegir(robot, "Sí, cederlo")
    assert p.mision is None and not p.imp_tuyo(nave) and robot.app.pila[-1] is p


def test_una_mision_que_no_es_del_negocio_sigue_impidiendolo_y_lo_explica(robot):
    p = _partida(robot)
    l = _comprado(p)
    m = p.misiones_disponibles()[0]
    p.iniciar_mision(m)
    robot.saltar_dialogos()
    assert p.mision and not p.ced_mision_ligada(l)
    motivo = p.ced_motivo(l)
    assert "no es de este negocio" in motivo and m["titulo"] in motivo and "volvería a ser tuyo" in motivo
    ok, _ = p.ced_ceder(l)
    assert not ok and l.id in p.j.propiedades and p.mision


def test_la_extorsion_se_cancela_y_la_inspeccion_sigue(robot):
    p = _partida(robot)
    l = _comprado(p)
    h = p.hon()
    h["asuntos"].append({"tipo": "extorsion", "lugar": l.id, "banda": "Los Calaveras", "dia": p.dia, "plazo": p.dia + 3, "euros": 200})
    h["asuntos"].append({"tipo": "inspeccion", "lugar": l.id, "dia": p.dia, "plazo": p.dia + 3, "euros": 900})
    h["extorsion"] = {"banda": "Los Calaveras", "pago": 200, "quedan": 3, "prox": p.dia}
    resumen = p.ced_resumen(l)
    assert "Los Calaveras" in resumen and "era tu último negocio" in resumen and "La inspección pendiente no se cancela" in resumen
    ok, _ = p.ced_ceder(l)
    assert ok
    assert not any(a["tipo"] == "extorsion" for a in h["asuntos"]) and any(a["tipo"] == "inspeccion" for a in h["asuntos"])
    assert "extorsion" not in h


def test_tu_taller_cedido_con_coches_en_restauracion_y_en_cola(robot):
    p = _partida(robot)
    l = _ir(robot, p, "taller_poligono")
    _comprado(p, "taller_poligono")
    e = p.tal_mio(l)
    modelos = [m for m in p.modelos if not p.modelos[m].get("vuela") and not p.modelos[m].get("barco")][:2]
    e["restauraciones"] = [{"modelo": modelos[0], "fases": [], "dia": p.dia}, {"modelo": modelos[1], "fases": ["chapa"], "dia": p.dia}]
    e["cola"] = ["bateria"]
    c = p.ced_calculo(l)
    assert c["existencias"] > 0 and "a medio restaurar" in c["existencias_txt"]
    resumen = p.ced_resumen(l)
    assert "te lo quedas, aparcado en la puerta" in resumen and "coche remolcado que espera" in resumen
    mios = len([v for v in p.vehiculos if p.es_mio(v)])
    ok, _ = p.ced_ceder(l)
    assert ok and l.id not in p.tal()["mios"]
    assert len([v for v in p.vehiculos if p.es_mio(v)]) == mios + 1          # el restaurado, tuyo en la puerta
    # precintado no se puede
    otro = _comprado(p, "taller_poligono")
    p.tal_mio(otro)["precinto"] = p.dia + 5
    assert "precintado" in p.ced_motivo(otro)


def test_un_local_tomado_con_la_defensa_en_marcha(robot):
    from juego import locales
    p = _partida(robot)
    l = next(x for x in p.lugares.values() if locales.clase_de(p, x) is not None and x.id not in p.j.propiedades and x.mapa == p.mundo.id)
    e = locales.tomar(p, l, "amenaza", elegir=False)
    e["modo"] = "propio"
    e["amenaza"] = {"banda": "Los Tiburones", "dia": p.dia}
    e["oferta"] = {"euros": 3000, "hasta": p.dia + 2}
    locales.defender(p, l)
    _cerrar(robot)
    assert p.mision and p.ced_mision_ligada(l)
    resumen = p.ced_resumen(l)
    assert "la defensa del local contra Los Tiburones" in resumen and "para recuperarlo" in resumen
    ok, _ = p.ced_ceder(l)
    assert ok and p.mision is None and not locales.es_tomado(p, l)


def test_en_un_servidor_tambien_y_se_retira_la_oferta(robot):
    p = _partida(robot)
    l = p.lugares["lavanderia"]
    p._empezar_repetible({"id": "encargo_prueba", "titulo": "Encargo del negocio", "lugar": l.id, "contador": "encargos_prueba",
                          "pasos": [{"tipo": "ir", "lugar": l.id, "texto": "Ve."}], "recompensa": {"dinero": 0}})
    _cerrar(robot)
    enviados = []
    p.j.propiedades.append(l.id)
    viejo = (p.en_servidor, p.sv, getattr(p, "red", None))
    try:
        p.en_servidor = True
        p.sv = dict(p.sv or {}, info={"ceder": True}, props={l.id: {"cuenta": "yo", "nombre": "yo", "oferta": 5000}}, grupo=None)
        p.red = types.SimpleNamespace(enviar=enviados.append)
        p.sv_lidero = lambda: False
        assert p.ced_tipo(l) == "servidor" and p.ced_motivo(l) == ""
        assert "oferta de venta" in p.ced_resumen(l) and "Encargo del negocio" in p.ced_resumen(l)
        ok, texto = p.ced_ceder(l)
        assert ok and p.mision is None and {"t": "prop_ceder", "lugar": l.id} in enviados and "Se lo dices al servidor" in texto
    finally:
        p.en_servidor, p.sv = viejo[0], viejo[1]
        del p.sv_lidero
        if viejo[2] is not None:
            p.red = viejo[2]


def test_sin_nada_en_marcha_el_resumen_es_el_de_siempre(robot):
    p = _partida(robot)
    l = _comprado(p)
    assert p.ced_tareas(l) == [] and "se cancela" not in p.ced_resumen(l)


# ====================================================================== 2. el GPS tras un salto con rampa
def _ante_rampa(robot, p, ident, kmh):
    r = next(x for x in acrobacias.RAMPAS if x["id"] == ident)
    if p.mundo.id != r["mapa"]:
        p.cambiar_mapa(r["mapa"], r["x"], r["y"])
    dx, dy = M.DIRS[r["dir"]]
    if p.j.veh:
        p.salir_vehiculo(forzado=True)
    v = p.crear_vehiculo("sedan", r["x"] - dx * 50, r["y"] - dy * 50, r["dir"], None)
    v.cerrado = False
    p.j.x, p.j.y = v.x, v.y
    p._subir(v, False, callar=True)
    v.rumbo = r["rumbo"]
    v.vel = kmh / 3.6
    return r, v


def _saltar(robot, p, tope=200):
    salto = False
    for _ in range(tope):
        robot.frames(1, mantener=(pygame.K_UP,))
        salto = salto or p._salto is not None
        if salto and p._salto is None:
            return True
    return salto


@pytest.mark.parametrize("modo", ["asistida", "libre"])
@pytest.mark.parametrize("ident", ["rampa_constitucion", "rampa_contenedores", "rampa_herreros"])
def test_tras_el_salto_el_gps_sigue_con_la_ruta_y_lo_dice(robot, monkeypatch, modo, ident):
    p = _partida(robot, conduccion=modo, frenada_auto=False, piloto_gps=False)
    r, v = _ante_rampa(robot, p, ident, 110)
    dx, dy = M.DIRS[r["dir"]]
    destino = min((x for x in p.lugares.values() if x.mapa == p.mundo.id), key=lambda x: math.hypot(x.x - r["x"] - dx * 250, x.y - r["y"] - dy * 250))
    p.gps_a_lugar(destino, callar=True)
    oidos = _oir(p, monkeypatch)
    n = len(robot.app.voz.registro)
    assert _saltar(robot, p)
    dicho = _dicho(robot, n)
    assert p.gps is not None and p.gps["ruta"] and p.gps["nombre"] == destino.nombre
    assert "El GPS sigue con tu ruta a " + destino.nombre in dicho or "sigues hacia " + destino.nombre in dicho, dicho
    # la instrucción entera se dice después de lo del salto, no se queda cortada por el «¡Al aire!»
    clave, instruccion = p._instruccion()
    assert dicho.rfind(destino.nombre) > max(dicho.find("Al aire"), dicho.find("Despegas")), dicho
    assert "gps_recalcula" in oidos and p.gps["clave"] == clave


def test_con_el_piloto_puesto_y_el_acelerador_pisado_saltas_y_el_piloto_sigue(robot):
    p = _partida(robot, conduccion="asistida", frenada_auto=False, piloto_gps=True)
    r, v = _ante_rampa(robot, p, "rampa_constitucion", 110)
    dx, dy = M.DIRS[r["dir"]]
    destino = min((x for x in p.lugares.values() if x.mapa == p.mundo.id), key=lambda x: math.hypot(x.x - r["x"] - dx * 150, x.y - r["y"] - dy * 150))
    p.gps_a_lugar(destino, callar=True)
    p._pilotando = True                                          # el piloto llevaba el coche, y pisas tú el acelerador
    n = len(robot.app.voz.registro)
    assert _saltar(robot, p) and r["id"] in p.j.saltos
    assert p.gps is not None and "El piloto sigue con la ruta a " + destino.nombre in _dicho(robot, n)
    llegado = False
    for _ in range(900):                                         # sueltas el acelerador: el piloto sigue hasta el destino
        robot.frames(1)
        if p.gps is None:
            llegado = True
            break
    assert llegado, robot.dicho()


def test_sin_gps_el_salto_es_el_de_siempre(robot):
    p = _partida(robot, conduccion="libre", frenada_auto=False)
    r, v = _ante_rampa(robot, p, "rampa_constitucion", 110)
    p.gps = None
    n = len(robot.app.voz.registro)
    assert _saltar(robot, p)
    assert p.gps is None and "GPS" not in _dicho(robot, n)


# ====================================================================== 3. la estética, para todos
def test_una_protagonista_no_tiene_barba_y_su_vello_vuelve_como_la_barba(robot):
    p = _partida(robot, genero="m")
    assert not p.vp_puede_barba() and p.vp_vello_natural()
    d = p.vp()
    assert set(d["cuidados"]) == set(V.TIPOS_CUIDADO)
    d["cuidados"]["depilacion"]["dia"] = p.dia - 30
    assert p.vp_cuidado_fase("depilacion") == 2 and p.vp_cuidado_descuidado("depilacion")
    assert "el vello sin arreglar" in p.vp_aspecto_txt() and "barba" not in p.vp_aspecto_txt()
    v, que = p.vp_impresion("entrevista")
    assert v == -1 and que == "el vello sin arreglar"                         # lo mismo que la barba descuidada
    assert p.vp_impresion("calle")[0] == 0
    rechazado, _ = p.vp_entrevista({})
    assert not rechazado                                                      # el descuido no cierra la puerta, como con la barba
    p.dia_vida_prot()
    assert "Te ha vuelto a salir el vello" in robot.dicho() or "El vello ha vuelto" in robot.dicho()
    # en casa, gratis
    cuchilla = V.de_lista(V.CUIDADOS, "cuchilla")
    p.vp_cuidado_en_casa(cuchilla)
    assert p.vp_cuidado_fase("depilacion") == 0 and not p.vp_cuidado_descuidado("depilacion") and p.vp_impresion("entrevista")[0] == 0
    p.dia += 5
    assert p.vp_cuidado_fase("depilacion") == 1
    p.dia += 4
    assert p.vp_cuidado_descuidado("depilacion")                              # la cuchilla dura poco


def test_un_protagonista_tambien_se_depila_se_hace_las_unas_y_se_maquilla(robot):
    p = _partida(robot, genero="h")
    assert p.vp_puede_barba() and not p.vp_vello_natural()
    p.vp_afeitarse()
    assert p.vp_cuidado_fase("depilacion") == 0 and not p.vp_cuidado_descuidado("depilacion")
    p.dia += 60
    p.vp_afeitarse()
    assert not p.vp_cuidado_descuidado("depilacion")                          # sin depilarse, a él no le cuenta
    antes = p.vp_impresion("entrevista")[0]
    p.vp_hacer_cuidado(V.de_lista(V.CUIDADOS, "cera"))
    assert p.vp_impresion("entrevista")[0] == antes + 1                       # la cera suma uno, como el afeitado
    p.vp_hacer_cuidado(V.de_lista(V.CUIDADOS, "manicura"))
    p.vp_hacer_cuidado(V.de_lista(V.CUIDADOS, "maquillaje_noche"))
    txt = p.vp_aspecto_txt()
    assert "manicura con esmalte" in txt and "maquillaje de noche" in txt and "depilación con cera" in txt
    assert "maquillaje de noche" in p.vp_aspecto_corto()
    p.dia += 1
    assert "maquillaje de noche" not in p.vp_aspecto_txt() and not p.vp_cuidado_descuidado("maquillaje")      # dura el día
    p.dia += 18
    assert p.vp_cuidado_descuidado("unas") and "las uñas estropeadas" in p.vp_aspecto_txt()
    assert not p.vp_cuidado_descuidado("depilacion")                          # la cera vuelve sin que se note en él
    p.dia_vida_prot()
    assert "Las uñas ya no son lo que eran" in robot.dicho()


def test_el_centro_de_estetica_del_salon_de_belleza(robot, monkeypatch):
    p = _partida(robot, genero="m")
    p.j.dinero = 500
    l = _ir(robot, p, "boutique")
    menus_juego.lugar(p, l)
    textos = _textos(robot)
    assert any(t.startswith("El salón de belleza de Las Torres: estética, depilación, uñas y maquillaje") for t in textos)
    assert any(t.startswith("El salón de belleza de Las Torres: cortarte el pelo") and "barba" not in t for t in textos)
    _elegir(robot, "El salón de belleza de Las Torres: estética")
    assert _textos(robot)[:3] == ["Depilarte", "Hacerte las uñas", "Maquillarte"]
    _elegir(robot, "Depilarte")
    cera = V.de_lista(V.CUIDADOS, "cera")
    precio = V.precio_de(cera, V.de_lista(V.ESTUDIOS, "salon_torres"))
    assert any(t == "Depilación con cera: {e} euros".format(e=precio) for t in _textos(robot))
    oidos = _oir(p, monkeypatch)
    _elegir(robot, "Depilación con cera")
    assert isinstance(robot.app.pila[-1], Escena)
    _vivir(robot)
    assert p.vp_cuidado("depilacion")["id"] == "cera" and p.j.dinero == 500 - precio and "depilacion_cera" in oidos
    assert p.vp_novedad("calle")["dicho"] == "la depilación a la cera" and "Listo: depilación con cera" in robot.dicho()
    # la clínica solo hace depilación
    _cerrar(robot)
    clinica = _ir(robot, p, "clinica")
    menus_juego.lugar(p, clinica)
    assert any(t.endswith("estética, depilación") for t in _textos(robot))


def test_el_bano_de_casa_tiene_la_estetica_para_todos(robot):
    for genero in ("h", "m"):
        p = robot.p if robot.p is not None and robot.app.pila[-1] is robot.p else _partida(robot, genero=genero)
        p.j.genero = genero
        casa = p.lugares["casa_abuela"]
        interior = sistemas.Interior(p, casa, {"descansar": lambda: None, "garaje": lambda: None})
        robot.app.abrir(interior)
        interior.i = next(k for k, h in enumerate(interior.habitaciones) if h[2] == "bano")
        robot.tecla(pygame.K_RETURN)
        textos = _textos(robot)
        assert ("Afeitarte" in textos) == (genero == "h")
        _elegir(robot, "Depilarte, arreglarte las uñas o maquillarte")
        assert any(t.startswith("Maquillaje natural: gratis") for t in _textos(robot))
        _elegir(robot, "Maquillaje natural")
        assert p.vp_cuidado("maquillaje")["id"] == "maquillaje_natural" and p.vp_impresion("entrevista")[0] >= 1
        _cerrar(robot)


def test_tu_pareja_y_la_gente_comentan_la_estetica(robot, monkeypatch):
    p = _partida(robot, genero="m")
    p.vp_hacer_cuidado(V.de_lista(V.CUIDADOS, "unas_gel"))
    nv = p.vp_novedad("pareja")
    assert nv and nv["que"] == "cuidado"
    pers = {"id": "lucia", "estilo_imagen": "moderno"}
    texto = p.vp_comentario("pareja", "Lucía", pers)
    assert "esas uñas de gel" in texto
    assert "esas uñas de gel" in p.vp_comentario("calle", "Alguien")


def test_partida_antigua_sin_estetica(robot):
    p = _partida(robot, genero="m")
    d = p.vp()
    del d["cuidados"]
    assert set(p.vp()["cuidados"]) == set(V.TIPOS_CUIDADO) and p.vp_cuidado_fase("depilacion") == 0
    d["cuidados"] = {"depilacion": "roto"}
    assert isinstance(p.vp()["cuidados"]["depilacion"], dict)


def test_con_el_aspecto_apagado_no_hay_estetica(robot):
    p = _partida(robot, genero="m", aspecto_personal=False)
    p.vp()["cuidados"]["depilacion"]["dia"] = p.dia - 60
    assert not p.vp_cuidado_descuidado("depilacion") and p.vp_impresion("entrevista") == (0, "")
    l = _ir(robot, p, "boutique")
    menus_juego.lugar(p, l)
    assert not any("estética" in t for t in _textos(robot))


# ====================================================================== 4. la vida social y el contenido para adultos, iguales para los dos
def _vida_social(p):
    return [x for x in p.dato_adulto("personas") if menus_adultos.te_atrae(p, x)]


def test_hay_tantos_hombres_como_mujeres_para_ligar_en_cada_combinacion(robot):
    p = _partida(robot, adultos=True)
    personas = p.dato_adulto("personas")
    hombres = [x for x in personas if x.get("genero") == "h"]
    mujeres = [x for x in personas if x.get("genero") == "m"]
    assert len(hombres) == len(mujeres) >= 4
    relatos = {r["id"]: r["relatos"] for r in p.datos["relatos_privados"]}
    base = json.load(open(os.path.join(rutas.DATOS, "adultos.json"), encoding="utf-8"))["personas"]
    assert len([x for x in base if x["genero"] == "h"]) == len([x for x in base if x["genero"] == "m"])
    assert all(x.get("genero") in ("h", "m") for x in personas)              # también las de los mods que vienen con el juego
    for x in base:                                                            # con la misma calidad: lugar, desc, despedida y cuatro relatos
        assert p.lug(x["lugar"]) is not None and x.get("desc") and x.get("despedida") and len(relatos.get(x["id"], [])) == 4, x["id"]
        assert all(len(r) == 2 and all(len(t) > 80 for t in r) for r in relatos[x["id"]]), x["id"]
    cuentas = {}
    for prota in ("h", "m"):
        p.j.genero = prota
        for atrae in ("hombres", "mujeres", "todos"):
            p.cfg["atraccion"] = atrae
            for soy in ("x", prota):
                p.cfg["mi_genero"] = soy
                p.vp()["citas"].update(dia=-1, vistos=[], pasados=[], matches={})
                V.AJ.n["perfiles_dia"] = 99
                try:
                    perfiles = p.vp_perfiles()
                finally:
                    V.AJ.n.pop("perfiles_dia", None)
                cuentas[(prota, atrae, soy)] = (len([x for x in _vida_social(p) if x["genero"] == "h"]), len([x for x in _vida_social(p) if x["genero"] == "m"]),
                                                len([x for x in perfiles if x["genero"] == "h"]), len([x for x in perfiles if x["genero"] == "m"]))
    # una protagonista a la que le atraen los hombres ve tantos hombres como un protagonista al que le atraen las mujeres ve mujeres
    for soy in ("x", "mismo"):
        a = cuentas[("m", "hombres", "x" if soy == "x" else "m")]
        b = cuentas[("h", "mujeres", "x" if soy == "x" else "h")]
        assert a[0] == b[1] >= 4 and a[1] == b[0] == 0, (a, b)
        assert a[2] == b[3] > 0 and a[3] == b[2] == 0, (a, b)
        c = cuentas[("m", "mujeres", "x" if soy == "x" else "m")]
        d = cuentas[("h", "hombres", "x" if soy == "x" else "h")]
        assert c[1] == d[0] and c[3] == d[2] > 0, (c, d)
    t = cuentas[("m", "todos", "x")]
    assert t[0] == t[1] and t[2] == cuentas[("h", "todos", "x")][3]


def test_en_la_pista_del_club_te_mira_quien_te_atrae(robot, monkeypatch):
    from juego.charla import ficha
    p = _partida(robot, genero="m", adultos=True)
    monkeypatch.setattr(menus_adultos.random, "random", lambda: 0.0)
    l = types.SimpleNamespace(id="club_paraiso", nombre="Club Paraíso")
    for atrae, genero in (("hombres", "h"), ("mujeres", "m")):
        p.cfg["atraccion"] = atrae
        for _ in range(6):
            p.personas = []
            menus_adultos.club(p, l)
            _elegir(robot, "Bailar en la pista")
            q = p.personas[-1]
            assert ficha(q)["genero"] == genero
            _cerrar(robot)


def test_me_atraen_y_soy_lo_explican_en_su_ayuda(robot):
    p = _partida(robot)
    textos = [cambiar_opcion(robot, k).ayuda for k in ("atraccion", "mi_genero")]
    assert "no depende de si juegas con un hombre o con una mujer" in textos[0] and "Brava Cita" in textos[0]
    assert "No cambia quién te atrae a ti" in textos[1]


def test_la_ropa_y_las_frases_valen_para_los_dos(robot):
    p = _partida(robot)
    d = M.cargar_datos()
    nombres = {x["nombre"] for x in d["prendas"] + d["calzado"] + d["complementos"]}
    assert {"Falda lápiz y blusa", "Bikini y pareo", "Bailarinas", "Zapatos de salón", "Pendientes de aro", "Collar de perlas", "Gemelos de plata"} <= nombres
    assert any("Jef[e|a], con {que}" in f for f in V.AJ.lista("frases_banda_bien"))
    texto = json.dumps(d, ensure_ascii=False)
    assert "estés list[o|a] para contar" in texto and "«sí, jef[e|a]»" in texto and "un[o|a] de la capital" in texto


# ====================================================================== 5. datos, editor y sonidos
def test_datos_editor_y_sonidos(app):
    from editor import esquema
    d = M.cargar_datos()
    assert len(d["cuidados"]) >= 9 and {x["tipo"] for x in d["cuidados"]} == set(V.TIPOS_CUIDADO)
    assert all(V.cuidados_de(t, "casa") and V.cuidados_de(t, "salon") for t in V.TIPOS_CUIDADO)
    assert "cuidados" in M.SECCIONES_VIDA_PROT and "cuidados" in {s[0] for s in esquema.SECCIONES}
    campos = {c["k"] for c in esquema.ESQUEMAS["cuidado"]["campos"]}
    for x in d["cuidados"]:
        assert set(x) <= campos, x["id"]
    campos = {c["k"] for c in esquema.ESQUEMAS["ajuste_vida_prot"]["campos"]}
    assert set(d["vida_protagonista"][0]) <= campos
    assert {"vello_generos", "vello_natural_dias", "descuidos", "frases_vello_crece"} <= campos
    assert set(d["ceder_negocio"][0]) <= {c["k"] for c in esquema.ESQUEMAS["ajuste_ceder"]["campos"]}
    assert set(d["saltos"][0]) <= {c["k"] for c in esquema.ESQUEMAS["ajuste_saltos"]["campos"]}
    assert any(e["id"] == "salon_torres" and "estetica" in e["servicios"] for e in d["estudios_imagen"])
    assert ("estetica", ) <= tuple(x[0] for x in __import__("editor.esquema_vida_protagonista", fromlist=["x"]).SERVICIOS)[-1:]
    S = sintesis.generar()
    for n in NUEVOS:
        assert n in S and n in catalogo_sonidos.FICHAS, n
    assert sintesis.VERSION_CACHE >= 43 and len(S) == SONIDOS
    for pack in ("por_defecto", "alternativo", "envolvente", "realista", "retro"):
        carpeta = os.path.join(rutas.DATA, "sonidos", pack)
        assert all(os.path.exists(os.path.join(carpeta, n + ".flac")) for n in NUEVOS), pack
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny")
    assert all(os.path.exists(os.path.join(genny, "pack", n + ".flac")) for n in NUEVOS)
    assert str(len(S)) in open(os.path.join(genny, "componente.json"), encoding="utf-8").read()


def test_los_mods_mezclan_la_estetica_y_las_personas_por_id(app):
    ruta = os.path.join(rutas.data("mods"), "prueba_igualdad_183.json")
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump({"cuidados": [{"id": "cera", "tipo": "depilacion", "nombre": "Cera de prueba", "precio": 1},
                                    {"id": "pestanas", "tipo": "maquillaje", "nombre": "Pestañas postizas", "precio": 20, "dura": 0.5}]}, f)
        d = M.cargar_datos()
        nombres = {x["id"]: x["nombre"] for x in d["cuidados"]}
        assert nombres["cera"] == "Cera de prueba" and nombres["pestanas"] == "Pestañas postizas" and "manicura" in nombres
        assert V.de_lista(V.CUIDADOS, "pestanas") is not None
    finally:
        os.remove(ruta)
        M.cargar_datos()


def test_la_huella_del_mundo_del_servidor_no_cambia(robot):
    from juego import enlinea
    p = _partida(robot)
    assert enlinea.huella_datos(p.datos) == "1d0b33876ae40ff3"


def test_las_opciones_y_su_ayuda_siguen(robot):
    from juego import config
    assert config.POR_DEFECTO["ceder_negocios"] is True and config.POR_DEFECTO["aspecto_personal"] is True
