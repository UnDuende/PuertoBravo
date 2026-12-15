"""Llamar a tus encargados desde el móvil y mandarles cosas sin ir al local (llamar_encargado.py)."""
import random

import pygame

from juego import clientela as C, config, opciones_dep, dependiente as D, locales as L, llamar_encargado as LE, banda_negocios as BN, negocios_vivos as NV
from juego.menus import Menu, Opcion, EntradaTexto
from pruebas.ayudas import elegir, texto
from pruebas.ayudas.menus import opciones_del_menu, secciones_del_menu
from pruebas.test_180_locales import _empezar
from pruebas.test_185_sedes import _banda


def _tienda(robot, encargado=True, **opciones):
    """Un local tomado que llevas tú, con encargado, a media mañana y sin llamadas de la plantilla que estorben."""
    p = _empezar(robot)
    p.cfg["llamadas_plantilla"] = "no"
    for k, v in opciones.items():
        p.cfg[k] = v
    l = p.lug("tienda_paco")
    L.tomar(p, l, "deuda", elegir=False)
    L.cambiar_modo(p, l, "propio")
    if encargado:
        L.encargado(p, l)
    p.reloj = 11 * 60
    return p, l, L.estado(p, l)


def _sonidos(p):
    oidos = []
    antes = p.son

    def son(n, *a, **kw):
        oidos.append(n)
        return antes(n, *a, **kw)
    p.son = son
    return oidos


def _llamar_desde_el_movil(robot, p, l):
    """Abre el móvil, entra en Llamar a tus encargados y llama al de ese negocio, como el jugador."""
    from juego import menus_movil
    menus_movil.movil(p)
    elegir(robot, "Llamar a tus encargados")
    elegir(robot, l.nombre + ": llamar a")
    return robot.app.pila[-1]


def test_la_opcion_esta_en_vida_reputacion_y_consecuencias_con_su_ayuda(robot):
    assert config.POR_DEFECTO["llamar_encargados"] is True and "llamar_encargados" in opciones_dep.FOTO
    robot.nueva_partida()
    o = opciones_del_menu(robot)["llamar_encargados"]
    assert o.ayuda and "móvil" in o.ayuda
    seccion = next(t for t, claves in secciones_del_menu(robot) if "llamar_encargados" in claves)
    assert seccion.startswith("Vida, reputación y consecuencias")


def test_la_llamada_suena_contesta_y_abre_lo_que_se_le_manda(robot):
    p, l, e = _tienda(robot)
    oidos = _sonidos(p)
    m = _llamar_desde_el_movil(robot, p, l)
    enc = p.sis.llamar_encargado.encargado(l)
    assert isinstance(m, Menu) and m.titulo.startswith("Hablas con " + enc["n"]) and "movil" in oidos
    assert enc["n"] in robot.dicho() and l.nombre in robot.dicho()
    textos = [texto(o) for o in m.opciones]
    for t in ("Pedir género", "Precios: normales", "Horario: normal", "Cerrar hoy", "Preguntar cómo va", "Lo que hay que hacer en persona", "Colgar"):
        assert any(x.startswith(t) for x in textos), (t, textos)
    assert all(o.ayuda for o in m.opciones)                   # F1 en cada cosa
    elegir(robot, "Preguntar cómo va")
    assert "Género:" in robot.dicho() and "al día" in robot.dicho()
    elegir(robot, "Lo que hay que hacer en persona")
    assert "en persona" in robot.dicho()
    elegir(robot, "Colgar")
    assert m not in robot.app.pila
    # siempre contesta el mismo
    assert p.sis.llamar_encargado.encargado(l)["n"] == enc["n"]


def test_contestan_con_su_nombre_el_de_tu_banda_y_el_antiguo_dueno(robot):
    p, l, e = _tienda(robot)
    e["dueno_encargado"] = True
    enc = p.sis.llamar_encargado.encargado(l)
    assert enc["de"] == "dueno" and enc["n"] == e["dueno"]
    p.sis.llamar_encargado.llamar(l)
    assert e["dueno"] in robot.dicho()
    # un negocio comprado que lleva uno de tu banda
    _banda(p)
    p.cfg["banda_negocios"] = "cuenta"
    t = p.lug("pb_taxis")
    p.j.propiedades.append(t.id)
    f = p.banda_fichas()[0]
    f["tarea"] = BN.tarea(t.id, "dia")
    enc = p.sis.llamar_encargado.encargado(t)
    assert enc["de"] == "banda" and enc["n"] == f["n"] and enc["f"] is f
    robot.app.pila[:] = [p]
    p.sis.llamar_encargado.llamar(t)
    assert f["n"] in robot.dicho()


def test_pedir_una_cantidad_concreta_cobra_lo_justo_y_llega(robot):
    p, l, e = _tienda(robot)
    s, arts = L.secciones_genero(p, l, e)[0]
    e["genero"][s["id"]] = 2
    media = sum(a["precio"] for a in arts) / len(arts)
    esperado = int(round(5 * media * D.AJ("genero_coste") / 100.0))
    assert L.coste_unidades(p, l, s["id"], 5) == esperado > 0
    p.j.dinero = 10000
    llamada = _llamar_desde_el_movil(robot, p, l)
    elegir(robot, "Pedir género")
    if robot.app.pila[-1].titulo.startswith("¿De qué sección?"):
        elegir(robot, s["nombre"].capitalize())
    cuanto = robot.app.pila[-1]
    assert "caben 6 más" in cuanto.titulo
    assert any(texto(o).startswith("Un cuarto: 2 unidades") for o in cuanto.opciones)
    elegir(robot, "Otra cantidad, hasta 6")
    entrada = robot.app.pila[-1]
    assert isinstance(entrada, EntradaTexto)
    entrada.texto = "5"
    robot.tecla(pygame.K_RETURN)
    pago = robot.app.pila[-1]
    textos = [texto(o) for o in pago.opciones]
    assert any(t.startswith("Normal, lo pagas tú: {e}".format(e=f"{esperado} euros")) for t in textos), textos
    assert any(t.startswith("Urgente, lo pagas tú: {e}".format(e=f"{p.sis.clientela.precio_urgente(esperado)} euros")) for t in textos), textos
    elegir(robot, "Normal, lo pagas tú")
    assert p.j.dinero == 10000 - esperado and robot.app.pila[-1] is llamada
    assert e["genero"][s["id"]] == 2 and p.sis.clientela.en_camino_de(l, s["id"]) == 5       # aún no ha llegado
    p.sis.clientela._repartos(C._minuto(p) + 24 * 60)
    assert e["genero"][s["id"]] == 7 and not p.sis.clientela.en_camino(l)


def test_la_caja_del_local_paga_y_sin_repartidor_llega_al_momento(robot):
    p, l, e = _tienda(robot, reparto_negocios="al_momento")
    s, _ = L.secciones_genero(p, l, e)[0]
    e["genero"][s["id"]] = 0
    le = p.sis.llamar_encargado
    coste = L.coste_unidades(p, l, s["id"], 3)
    p.j.cajas[l.id] = coste + 10
    formas = le.formas_de_pago(l, coste)
    assert (None, True, coste) in formas and (None, False, coste) in formas and not any(u for u, _, _ in formas)
    dinero = p.j.dinero
    enc = le.encargado(l)
    assert le.pedir(l, enc, e, s, 3, urgente=None, de_caja=True) == 3
    assert p.j.dinero == dinero and p.j.cajas[l.id] == 10 and e["genero"][s["id"]] == 3


def test_no_se_pide_mas_de_lo_que_cabe(robot):
    p, l, e = _tienda(robot)
    s, _ = L.secciones_genero(p, l, e)[0]
    e["genero"][s["id"]] = D.AJ.entero("genero_tope")
    le = p.sis.llamar_encargado
    llamada = le.llamar(l)
    le.menu_cantidad(l, le.encargado(l), e, s, llamada)
    assert robot.app.pila[-1] is llamada and "llenas" in robot.dicho()


def test_uno_de_tu_banda_poco_leal_sisa_al_pedir_genero(robot):
    p, l, e = _tienda(robot)
    s, _ = L.secciones_genero(p, l, e)[0]
    e["genero"][s["id"]] = 0
    f = {"id": 99, "n": "Rafa", "g": "h", "lealtad": 5}
    enc = {"n": "Rafa", "g": "h", "de": "banda", "f": f}
    BN.AJ.n["sisa_prob"] = 100
    BN.AJ.n["pillar_prob"] = 0
    random.seed(4)
    llegan = p.sis.llamar_encargado.pedir(l, enc, e, s, 8)
    assert llegan is not None and llegan < 8
    assert sum(int((r.get("sumar") or {}).get(s["id"], 0)) for r in p.sis.clientela.en_camino(l)) == llegan


def test_cambiar_los_precios_y_el_horario(robot):
    p, l, e = _tienda(robot)
    llamada = _llamar_desde_el_movil(robot, p, l)
    elegir(robot, "Precios")
    elegir(robot, "Altos")
    assert e["precios"] == "altos" and robot.app.pila[-1] is llamada
    elegir(robot, "Horario")
    elegir(robot, "Ampliado")
    assert e["horario"] == "normal" and "al menos un empleado" in robot.dicho()       # sin empleados no se puede
    e["emp"] = 1
    elegir(robot, "Horario")
    elegir(robot, "Ampliado")
    assert e["horario"] == "ampliado"
    # en un negocio comprado, con las reglas de siempre
    t = p.lug("pb_taxis")
    p.j.propiedades.append(t.id)
    emp = p.hon_emp(t)
    emp["encargado"] = True
    le = p.sis.llamar_encargado
    assert le.poner_precios(t, "bajos") and emp["precios"] == "bajos"
    assert not le.poner_horario(t, "ampliado") and emp["horario"] == "normal"
    emp["emp"] = 1
    assert le.poner_horario(t, "ampliado") and emp["horario"] == "ampliado"


def test_cerrar_hoy_no_vende_y_al_dia_siguiente_vuelve_a_abrir(robot):
    p, l, e = _tienda(robot)
    p.reloj = 8 * 60                                         # antes de abrir
    _llamar_desde_el_movil(robot, p, l)
    elegir(robot, "Cerrar hoy")
    cl = p.sis.clientela
    assert cl.cerrado_hoy(l) and not cl.abierto(l, 12)
    antes = dict(e["genero"])
    random.seed(5)
    for h in range(9, 21):
        cl._hora(h)
    assert e["genero"] == antes and cl.j.clientela.hoy[l.id]["c"] == 0
    assert cl.factor(l) == 0.0
    dinero = p.j.dinero + p.j.banco
    L.dia(p, rng=random.Random(9))
    assert p.j.dinero + p.j.banco == dinero                   # cerrado todo el día: ese día no da nada
    cl._al_dia(p.dia + 1)
    assert any("cerró" in t and l.nombre in t for t in cl.j.clientela.parte)
    assert not cl.cerrado_hoy(l) and cl.abierto(l, 12)        # al día siguiente abre solo
    for h in range(9, 21):
        cl._hora(h)
    assert cl.j.clientela.hoy[l.id]["c"] > 0


def test_cerrar_a_media_tarde_da_la_parte_abierta_y_se_puede_volver_a_abrir(robot):
    p, l, e = _tienda(robot)
    cl = p.sis.clientela
    p.reloj = 15 * 60
    cl.cerrar_hoy(l)
    assert 0.0 < cl.factor_cierre(l) < 1.0
    llamada = p.sis.llamar_encargado.llamar(l)
    assert any(texto(o).startswith("Abrir hoy") for o in llamada.opciones)
    elegir(robot, "Abrir hoy")
    assert not cl.cerrado_hoy(l) and cl.factor_cierre(l) == 1.0


def test_de_madrugada_o_si_llamas_mucho_se_queja(robot):
    p, l, e = _tienda(robot)
    le = p.sis.llamar_encargado
    enc = le.encargado(l)
    madrugada = {x.replace("{n}", enc["n"]).replace("{local}", l.nombre).replace("{o}", "a" if enc["g"] == "m" else "o") for x in LE.AJ.lista("frases_madrugada")}
    pesado = {x.replace("{n}", enc["n"]).replace("{local}", l.nombre) for x in LE.AJ.lista("frases_pesado")}
    coge, frase = le.contestar(l, enc, hora=3)
    assert coge and frase in madrugada
    coge, frase = le.contestar(l, enc, hora=11)
    assert coge and frase not in madrugada and frase not in pesado
    # por la mañana, la llamada de verdad no se queja; a las tres de la madrugada, sí
    p.j.llamar_encargado.llamadas = {}
    p.reloj = 3 * 60
    le.llamar(l)
    assert any(f in robot.dicho() for f in madrugada)
    # uno de tu banda pierde lealtad cuando se queja
    f = {"id": 7, "n": "Rafa", "g": "h", "lealtad": 50}
    le.contestar(l, {"n": "Rafa", "g": "h", "de": "banda", "f": f}, hora=2)
    assert f["lealtad"] == 50 - LE.AJ.entero("queja_lealtad")
    # demasiadas llamadas: se queja y, pasado el tope, no lo coge
    p.j.llamar_encargado.llamadas = {}
    for k in range(LE.AJ.entero("llamadas_dia")):
        assert le.contestar(l, enc, hora=11)[1] not in pesado
    assert le.contestar(l, enc, hora=11)[1] in pesado
    while le.llamadas_hoy(l) < LE.AJ.entero("llamadas_tope"):
        le.contestar(l, enc, hora=11)
    robot.app.pila[:] = [p]
    assert le.llamar(l) is None and robot.app.pila[-1] is p
    assert "no coge el teléfono" in robot.dicho() or "buzón de voz" in robot.dicho()
    # al día siguiente vuelve a cogerlo
    p.dia += 1
    assert le.contestar(l, enc, hora=11)[0]


def test_un_local_sin_encargado_dice_que_no_hay_a_quien_llamar(robot):
    p, l, e = _tienda(robot, encargado=False)
    le = p.sis.llamar_encargado
    assert le.encargado(l) is None
    from juego import menus_movil
    menus_movil.movil(p)
    elegir(robot, "Llamar a tus encargados")
    m = robot.app.pila[-1]
    o = next(o for o in m.opciones if texto(o).startswith(l.nombre))
    assert "no hay encargado" in texto(o) and o.ayuda
    elegir(robot, l.nombre)
    assert robot.app.pila[-1] is m and "no hay encargado a quien llamar" in robot.dicho()
    assert le.llamar(l) is None


def test_con_la_opcion_apagada_no_sale_en_el_movil(robot):
    p, l, e = _tienda(robot)
    assert p.sis.llamar_encargado.opciones_movil(Opcion)
    p.cfg["llamar_encargados"] = False
    assert p.sis.llamar_encargado.opciones_movil(Opcion) == []
    from juego import menus_movil
    m = menus_movil.movil(p)
    assert not any(texto(o).startswith("Llamar a tus encargados") for o in m.opciones)


def test_en_linea_sin_la_capacidad_de_negocios_dice_por_que(robot, monkeypatch):
    p, l, e = _tienda(robot)
    monkeypatch.setattr(LE.contenido, "permite", lambda p_, s: s != "llamar_encargado")
    monkeypatch.setattr(LE.contenido, "motivo", lambda p_, s: "En este servidor no está tus negocios propios.")
    ops = p.sis.llamar_encargado.opciones_movil(Opcion)
    assert len(ops) == 1 and "no se puede" in texto(ops[0]) and ops[0].ayuda.startswith("En este servidor")
    ops[0].accion()
    assert "En este servidor" in robot.dicho()
    assert LE.contenido.cap_de(p, "llamar_encargado") == "negocios"


def test_en_linea_la_direccion_de_negocios_se_explica_en_el_movil(robot, monkeypatch):
    p, l, e = _tienda(robot)
    monkeypatch.setattr(LE.contenido, "permite", lambda p_, s: True)
    p.en_servidor = True
    ops = p.sis.llamar_encargado.opciones_movil(Opcion)
    assert len(ops) == 1 and "no se puede" in texto(ops[0])
    assert "servidor en línea" in ops[0].ayuda and "dirección de negocios" in ops[0].ayuda
    ops[0].accion()
    assert "dirección de negocios" in robot.dicho()


def test_sus_avisos_y_limpiar_desde_la_llamada(robot):
    p, l, e = _tienda(robot)
    p.cfg["llamadas_plantilla"] = "todas"
    cl = p.sis.clientela
    cl._llamada(l, "averia")
    assert cl.avisos_de(l)
    llamada = p.sis.llamar_encargado.llamar(l)
    elegir(robot, "Lo que tiene pendiente")
    avisos = robot.app.pila[-1]
    assert avisos.titulo == "Avisos de " + l.nombre
    elegir(robot, l.nombre)
    elegir(robot, "Que lo arreglen")
    assert not cl.avisos_de(l) and robot.app.pila[-1] is llamada
    # limpiar a fondo lo hace la plantilla: no pasan tus horas
    p.j.negocios_vivos.limpieza[l.id] = 10.0
    reloj, dinero = p.reloj, p.j.dinero
    llamada.refrescar(False)
    elegir(robot, "Que limpien a fondo")
    assert p.j.negocios_vivos.limpieza[l.id] == 100.0 and p.reloj == reloj and p.j.dinero == dinero - NV.AJ.entero("limpiar_precio")
