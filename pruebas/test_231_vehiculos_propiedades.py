"""El furgón blindado que recuerda sus sacas (issue 305 y foro 1491), jugado como una persona: robarlo, abrirlo, guardarlo,
cargar la partida, irse a otra localidad y reventarlo."""
import pygame
import pytest

from juego import furgon_blindado as FB
from juego.entidades import Vehiculo
from ayudas import partida, al_juego, elegir, texto


@pytest.fixture
def p(robot):
    p = partida(robot, dinero=1000)
    al_juego(robot)
    p.j.salud = p.j.salud_max
    return p


def _robar(p):
    v = Vehiculo(p.modelos["blindado"], p.j.x + 2, p.j.y, 0)
    p.vehiculos.append(v)
    p._subir(v, True, callar=True)
    v.vel = 0.0
    p.sis.furgon._al_tiempo(1, 0.1)
    p.limpiar_busqueda(hablar=False)
    return v


def _abierto(p):
    v = _robar(p)
    v.fb_baliza = False
    assert p.sis.furgon.garaje() is not None and p.sis.furgon.abrir()
    for _ in range(int(FB.AJ("garaje_segundos") / 0.5) + 2):
        p.sis.furgon._al_tiempo(0.1, 0.5)
    assert v.fb_sacas == 0
    return v


def _sacas_en_el_suelo(p, v):
    antes = len(p.objetos)
    if p.j.veh is v:
        p.salir_vehiculo(forzado=True)
    p.j.x += 60                                                  # la explosión, de lejos
    p.explotar(v)
    return [o for o in p.objetos[antes:] if o.tipo == "dinero"]


def _cargar(robot, p):
    """Guarda y carga la partida, como desde el menú: otra Partida, hecha con lo guardado."""
    from juego.partida import Partida
    d = __import__("json").loads(__import__("json").dumps(p.a_dict()))
    app = robot.app
    while app.pila and app.pila[-1] is not p:
        app.cerrar(app.pila[-1])
    app.pila.remove(p)
    q = Partida(app, d)
    app.pila.append(q)
    for k in ("sucesos", "patrullas_calle", "ambulancias"):
        q.cfg[k] = False
    return q


def _el_furgon(p):
    return next(v for v in p.vehiculos if v.modelo["id"] == "blindado")


def test_abierto_y_reventado_en_la_misma_calle_no_da_mas(p):
    assert _sacas_en_el_suelo(p, _abierto(p)) == []


def test_tras_guardar_y_cargar_dentro_del_furgon(robot, p):
    _abierto(p)
    q = _cargar(robot, p)
    v = _el_furgon(q)
    assert q.j.veh is v and v.robado
    q.sis.furgon._al_tiempo(1, 0.1)
    assert v.fb_sacas == 0
    assert _sacas_en_el_suelo(q, v) == []


def test_tras_guardar_y_cargar_habiendote_bajado(robot, p):
    v = _abierto(p)
    p.salir_vehiculo(forzado=True)
    p.ultimo_veh = v
    q = _cargar(robot, p)
    assert _sacas_en_el_suelo(q, _el_furgon(q)) == []


def test_tras_irte_a_otra_localidad_y_volver(p):
    v = _abierto(p)
    p.salir_vehiculo(forzado=True)
    p.ultimo_veh = v
    casa, x, y = p.mundo.id, p.j.x, p.j.y
    otra = next(m for m in p.mapas.values() if m.id != casa and m.tipo not in ("mar", "recinto"))
    p.cambiar_mapa(otra.id, *next((l.x, l.y) for l in otra.lugares.values()))
    p.cambiar_mapa(casa, x, y)
    assert _sacas_en_el_suelo(p, _el_furgon(p)) == []


def test_tras_pasar_por_el_garaje(p):
    v = _abierto(p)
    casa = p.sis.furgon.garaje()
    ficha = p._ficha_garaje(v)
    p.salir_vehiculo(forzado=True)
    p.quitar_vehiculo(v)
    v2 = p.ficha_a_la_calle(ficha, casa)
    p._subir(v2, False, callar=True)
    p.sis.furgon._al_tiempo(1, 0.1)
    assert v2.fb_sacas == 0
    assert _sacas_en_el_suelo(p, v2) == []


def test_mandado_al_garaje_desde_lejos_conserva_las_sacas_y_que_es_robado(p):
    v = _robar(p)
    n = v.fb_sacas
    p.hacer_mio(v)
    ficha = dict(p._veh_fuera_dict(v), n=1)
    p.salir_vehiculo(forzado=True)
    p.quitar_vehiculo(v)
    p.mis_lejos.append(ficha)
    casa = p.sis.furgon.garaje()
    p.j.dinero = 5000
    assert p.mandar_al_garaje(ficha, casa)
    f = p.j.garajes[casa.id][-1]
    v2 = p.ficha_a_la_calle(f, casa)
    assert v2.robado and v2.fb_sacas == n and v2.fb_baliza


def test_un_furgon_guardado_sin_el_dato_esta_vacio(p):
    casa = p.sis.furgon.garaje()
    v = p.ficha_a_la_calle({"modelo": "blindado", "salud": 200, "nombre": "", "robado": True}, casa)
    p._subir(v, False, callar=True)
    p.sis.furgon._al_tiempo(1, 0.1)
    assert v.fb_sacas == 0 and _sacas_en_el_suelo(p, v) == []


def test_el_seguro_no_devuelve_las_sacas(p):
    v = _robar(p)
    p.hacer_mio(v)
    p.j.seguro_desde = p.dia
    assert _sacas_en_el_suelo(p, v)
    f = p.j.seguro_pend[-1]["ficha"]
    assert f["modelo"] == "blindado" and f["fb_sacas"] == 0


def test_con_la_opcion_en_no_uno_ya_abierto_no_da_nada(p):
    v = _abierto(p)
    p.cfg["furgon_blindado"] = "no"
    assert _sacas_en_el_suelo(p, v) == []


def test_intro_junto_a_la_parte_de_atras_abre_su_menu(robot, p):
    v = _robar(p)
    p.salir_vehiculo(forzado=True)
    p.j.x, p.j.y = v.x, v.y - 5                                  # mira al norte: la parte de atrás, al sur
    robot.tecla(pygame.K_RETURN)
    m = robot.app.pila[-1]
    assert m is not p and texto(m.opciones[0]).startswith("Furgón blindado: ") and "Abrir la caja fuerte" in [texto(o) for o in m.opciones]


def test_se_abre_dentro_del_garaje(robot, p):
    from juego import menus_lugar
    v = _robar(p)
    n = v.fb_sacas
    casa = p.sis.furgon.garaje()
    p.salir_vehiculo(forzado=True)
    p.j.garajes.setdefault(casa.id, []).append(p._ficha_garaje(v))
    p.quitar_vehiculo(v)
    p.j.x, p.j.y = casa.x, casa.y
    menus_lugar.lugar(p, casa)
    elegir(robot, f"Abrir el furgón blindado del garaje: {n} sacas")
    elegir(robot, "Arrancar la baliza")
    assert robot.app.pila[-1] is p and p.sis.furgon.tarea            # se hace en el mundo, con su sonido
    ficha = p.j.garajes[casa.id][-1]
    for _ in range(int(FB.AJ("baliza_segundos") / 0.5) + 2):
        p.sis.furgon._al_tiempo(0.1, 0.5)
    assert ficha["fb_baliza"] is False
    menus_lugar.lugar(p, casa)
    elegir(robot, "Abrir el furgón blindado del garaje")
    dinero = p.j.dinero
    elegir(robot, "Abrir la caja fuerte")
    for _ in range(int(FB.AJ("garaje_segundos") / 0.5) + 2):
        p.sis.furgon._al_tiempo(0.1, 0.5)
    assert p.j.dinero > dinero and ficha["fb_sacas"] == 0 and p.sis.furgon.opciones_garaje(casa) == []


# ====================================================================== restaurar un coche, el GPS en la parada y la furgoneta
def test_restaurar_un_coche_da_un_tercio_de_lo_que_cuesta(p):
    from juego import taller_restaurar as TR
    for ident in ("limusina", "utilitario", "trailer"):
        mo = p.modelos[ident]
        gastado = TR.precio_chatarra(mo) + 4 * TR.precio_piezas(mo)
        assert 1.30 <= TR.precio_restaurado(mo) / gastado <= 1.38, ident
    lim = p.modelos["limusina"]
    assert TR.precio_restaurado(lim) == int(lim["precio"] * 1.15) and TR.precio_chatarra(lim) == int(lim["precio"] * 0.38)


def _balizas(p, monkeypatch, segundos=4.0):
    sonados = []
    son = p.son
    monkeypatch.setattr(p, "son", lambda n, *a, **k: (sonados.append(n), son(n, *a, **k))[1])
    for _ in range(int(segundos / 0.05)):
        p._gps(0.05)
    monkeypatch.setattr(p, "son", son)
    return [n for n in sonados if str(n).startswith("gps") or "baliza" in str(n)]


def test_en_la_parada_se_calla_la_baliza_y_la_g_lo_repite(robot, p, monkeypatch):
    m = p.mundo
    l = next(x for x in m.lugares.values() if x.tipo == "estacion")
    final = next(x for q in p.mapas.values() if q.id != m.id and q.tipo not in ("mar", "recinto") for x in q.lugares.values()
                 if x.tipo == "casa" and p.conexion_hacia(q.id) is not None)
    p.cfg["baliza"] = True
    p.teletransportar(l.x + 60, l.y)
    p.gps_a_lugar(final, callar=True)
    parada = p._lugar_del_gps()
    assert parada.tipo == "estacion" and p.gps["final"] == final.id
    assert _balizas(p, monkeypatch)                                  # de camino, pita
    p.teletransportar(parada.x, parada.y)
    _balizas(p, monkeypatch, 1.0)
    assert "Has llegado a " + parada.nombre in robot.dicho()
    assert _balizas(p, monkeypatch, 6.0) == []                       # ya allí, callada
    p.repetir_gps()
    assert robot.app.voz.registro[-1].startswith("Estás en " + parada.nombre)
    p.teletransportar(parada.x + 60, parada.y)
    assert _balizas(p, monkeypatch)                                  # si te alejas sin cogerlo, vuelve a guiar


def test_el_aviso_de_la_furgoneta_dice_las_que_valen(p):
    from juego import mecanico_mas as MM
    t = MM.furgonetas_txt(p)
    assert p.modelos["furgoneta"]["nombre"] in t and p.modelos["pickup"]["nombre"] in t and p.modelos["grua"]["nombre"] not in t
    aviso = MM.AJ.frase("frases_sin_furgoneta", vehiculos=t, metros=MM.AJ.entero("furgoneta_metros"))
    assert t in aviso and "grúa" in aviso and "{" not in aviso


# ====================================================================== el coche de tu pareja
@pytest.fixture
def pareja(robot):
    from test_183_foro856_social import _partida, _persona
    p = _partida(robot)
    pers, r = _persona(p, pareja=True, afinidad=90)
    for g in p.j.garajes.values():
        g.clear()
    return p, pers, r


def _aparcado(p, modelo="sedan"):
    v = p.crear_vehiculo(modelo, p.j.x + 12, p.j.y, 0, "aparcado", None, None)
    p.hacer_mio(v, callar=True)
    return v


def _fijar(monkeypatch, valor):
    monkeypatch.setattr("juego.coche_pareja.random.random", lambda: valor)


def test_te_pide_un_coche_de_la_calle_y_vuelve_a_su_sitio(robot, pareja, monkeypatch):
    p, pers, _r = pareja
    v = _aparcado(p)
    x, y = v.x, v.y
    _fijar(monkeypatch, 0.0)
    p.cfg["prestar_coche_cuales"] = "garaje"
    p.cp_dia()
    assert p.cp_peticion() is None                                   # con solo los del garaje, no
    p.cfg["prestar_coche_cuales"] = "todos"
    p.cp_dia()
    assert p.cp_peticion() is not None
    p.cp_responder(pers, True)
    assert v not in p.vehiculos and p.mis_en_calle() == 0
    _fijar(monkeypatch, 0.999)
    p.dia = p.cp()["suyo"]["vuelve"]
    p.cp_dia()
    [w] = p.mis_vivos()
    assert w.modelo["id"] == "sedan" and w.dist(x, y) < 1 and p.cp_reclamo(pers["id"]) is None
    assert "donde lo tenías" in robot.dicho()
    from juego import combustible
    assert w.litros == pytest.approx(combustible.capacidad(w), abs=0.2)


def test_te_pide_uno_aparcado_en_otra_localidad_y_alli_vuelve(pareja, monkeypatch):
    p, pers, _r = pareja
    _aparcado(p)
    aqui = p.mundo.id
    otra = next(m for m in p.mapas.values() if m.id != aqui and m.tipo not in ("mar", "recinto"))
    l = next(iter(otra.lugares.values()))
    p.cambiar_mapa(otra.id, l.x, l.y)
    assert len(p.mis_lejos) == 1
    _fijar(monkeypatch, 0.0)
    p.cp_dia()
    p.cp_responder(pers, True)
    assert p.mis_lejos == []
    p.dia = p.cp()["suyo"]["vuelve"]
    p.cp_dia()
    assert [f["mapa"] for f in p.mis_lejos] == [aqui]


def test_no_te_pide_el_que_conduces_ni_uno_averiado_ni_un_furgon(pareja, monkeypatch):
    p, _pers, _r = pareja
    v = _aparcado(p)
    p._subir(v, False, callar=True)
    a = _aparcado(p)
    a.motor_roto = True
    _aparcado(p, "blindado")
    assert p.cp_tus_coches() == []


def _vuelve_mal(p, pers, monkeypatch):
    v = _aparcado(p)
    v.salud, v.litros = v.salud_max - 10, 30.0
    _fijar(monkeypatch, 0.0)
    p.cp_dia()
    p.cp_responder(pers, True)
    p.dia = p.cp()["suyo"]["vuelve"]
    p.cp_dia()
    p.cp()["peticion"] = None
    [w] = p.mis_vivos()
    assert w.salud < w.salud_max - 10 and w.litros < 10
    return w


def test_si_vuelve_mal_que_pague_el_arreglo(robot, pareja, monkeypatch):
    from juego import social_foro
    p, pers, r = pareja
    w = _vuelve_mal(p, pers, monkeypatch)
    assert "reclamar" in robot.dicho()
    ops = {texto(o): o for o in social_foro.opciones_ficha(p, pers["id"], pers, lambda: None)}
    dinero = p.j.dinero
    next(o for t, o in ops.items() if t.startswith("Pedirle que pague el arreglo")).accion()
    assert w.salud == w.salud_max - 10 and w.litros == pytest.approx(30.0, abs=0.2)       # como se lo diste, ni mejor
    assert p.j.dinero == dinero and p.cp_reclamo(pers["id"]) is None


def test_si_vuelve_mal_reclamar_o_dejarlo_pasar(pareja, monkeypatch):
    p, pers, r = pareja
    _vuelve_mal(p, pers, monkeypatch)
    antes, reclamo = r["afinidad"], dict(p.cp()["reclamo"])
    p.cp_reclamar(pers, "reclamar")
    assert r["afinidad"] < antes and p.cp()["cuidado"][pers["id"]]
    p.cp()["reclamo"] = reclamo
    antes = r["afinidad"]
    p.cp_reclamar(pers, "pasar")
    assert r["afinidad"] > antes
    p.cp()["reclamo"] = dict(reclamo)
    p.dia = reclamo["hasta"] + 1
    assert p.cp_reclamo(pers["id"]) is None                          # pasados unos días, ya no


def test_sin_reclamar_en_opciones_no_se_habla_de_ello(pareja, monkeypatch):
    p, pers, _r = pareja
    p.cfg["prestar_coche_reclamar"] = False
    _vuelve_mal(p, pers, monkeypatch)
    assert p.cp_reclamo(pers["id"]) is None


# ====================================================================== los locales que controlas
def _tomado(p):
    from juego import locales
    l = next(x for x in p.lugares.values() if x.tipo in ("bar", "taberna") and locales.clase_de(p, x) is not None and x.id not in p.j.propiedades)
    locales.tomar(p, l, "amenaza", elegir=False)
    return l


def test_el_local_que_controlas_sale_en_la_l_y_se_dice(robot, p):
    from juego import categorias_lugar
    l = _tomado(p)
    assert categorias_lugar._pasa(p, "propio", l, {})
    otro = next(x for x in p.lugares.values() if x.tipo == l.tipo and x.id != l.id and x.id not in p.j.locales)
    assert not categorias_lugar._pasa(p, "propio", otro, {})
    robot.tecla(pygame.K_l)
    elegir(robot, "Mis casas y negocios")
    assert any(l.nombre in texto(o) and "lo controlas, sin ser tuyo" in texto(o) for o in robot.app.pila[-1].opciones)


@pytest.mark.parametrize("dueno", [True, False])
def test_desde_propiedades_se_pone_el_gps(robot, p, dueno):
    l = _tomado(p)
    p.cfg["antiguo_dueno"] = "normal" if dueno else "nada"
    casa = next(p.lug(x) for x in p.j.propiedades)
    p.teletransportar(l.x + 80, l.y)
    for sitio in (l, casa):
        p.gps = None
        robot.tecla(pygame.K_m)
        elegir(robot, "Propiedades")
        elegir(robot, sitio.nombre if sitio is casa else next(texto(o) for o in robot.app.pila[-1].opciones if l.nombre in texto(o)))
        if robot.app.pila[-1] is not p:
            elegir(robot, "Marcar ")
        assert robot.app.pila[-1] is p and p.gps, sitio.nombre


# ====================================================================== recuperar lo que regalaste
def _regalado(p, pers, como="comprado"):
    p.sn_actual(pers)
    p.sn(pers["id"])["actual"] = "bar_propio"
    if como == "tomado":
        l = _tomado(p)
    else:
        l = p.lug("bar_puerto")
        p.j.propiedades.append(l.id)
    assert p.sn_dar_negocio(pers, l)[0]
    p.j.x, p.j.y = l.x, l.y
    return l


@pytest.fixture
def ex(robot, monkeypatch):
    from test_183_foro856_social import _partida, _persona
    p = _partida(robot)
    p.j.dinero = 5_000_000
    pers, r = _persona(p, pareja=True, afinidad=90)
    monkeypatch.setattr("juego.suenos.random.random", lambda: 0.999)
    return p, pers, r


@pytest.mark.parametrize("como", ["comprado", "tomado"])
def test_se_lo_compras_a_tu_ex_desde_el_local(robot, ex, como):
    from juego import locales, menus_lugar, recuperar_regalo as RR
    p, pers, r = ex
    l = _regalado(p, pers, como)
    como_pareja = RR.precio(p, l)
    p.j.pareja, r["estado"], r["afinidad"] = "", "", 5
    precio = RR.precio(p, l)
    assert precio > como_pareja
    assert ", en " + l.nombre in p.sn_txt(pers)
    menus_lugar.lugar(p, l)
    elegir(robot, f"Hablar con {pers['nombre']} para recuperarlo")
    dinero = p.j.dinero
    elegir(robot, "Comprárselo")
    assert robot.app.pila[-1] is p and p.j.dinero == dinero - precio
    assert l.id not in p.ced()["cedidos"] and l.nombre not in p.sn_txt(pers)
    if como == "comprado":
        assert p.j.propiedades.count(l.id) == 1
    else:
        assert locales.es_tomado(p, l) and l.id not in p.j.propiedades and p.j.locales[l.id]["rencor"] == 0
    assert "vuelve a ser tuyo" in robot.dicho()


def test_regatear_y_pedirlo_gratis(ex):
    from juego import recuperar_regalo as RR

    class Azar:
        def __init__(self, v):
            self.v = v

        def random(self):
            return self.v
    p, pers, r = ex
    l = _regalado(p, pers)
    antes = r["afinidad"]
    ok, t = RR.negociar(p, l, "gratis", Azar(0.99))
    assert not ok and r["afinidad"] < antes and RR.espera(p, l) == RR.AJ.entero("espera_dias")
    assert not RR.negociar(p, l, "regateo", Azar(0.0))[0]            # hay que esperar
    p.dia += RR.AJ.entero("espera_dias")
    dinero, n = p.j.dinero, RR.precio_regateo(p, l)
    assert n < RR.precio(p, l)
    ok, t = RR.negociar(p, l, "regateo", Azar(0.0))
    assert ok and p.j.dinero == dinero - n and l.id in p.j.propiedades


def test_sin_dinero_o_con_la_opcion_en_no_sigue_siendo_suyo(ex):
    from juego import recuperar_regalo as RR
    p, pers, _r = ex
    l = _regalado(p, pers)
    p.j.dinero = p.j.banco = 0
    assert not RR.comprar(p, l, RR.precio(p, l))[0] and l.id in p.ced()["cedidos"]
    assert not RR.negociar(p, l, "regateo")[0]
    assert RR.opciones_local(p, l)
    p.cfg["regalo_recuperar"] = "no"
    assert RR.opciones_local(p, l) == []


def test_antes_de_regalar_avisa_de_que_no_se_deshace(robot, ex):
    from juego import social_foro
    p, pers, _r = ex
    p.sn_actual(pers)
    p.sn(pers["id"])["actual"] = "bar_propio"
    l = p.lug("bar_puerto")
    p.j.propiedades.append(l.id)
    p.cfg["vida_en_persona"] = False
    op = next(o for o in social_foro.opciones_ficha(p, pers["id"], pers, lambda: None) if texto(o).startswith("Regalarle tu negocio"))
    op.accion()
    assert "No se puede deshacer" in robot.dicho() and l.id in p.j.propiedades
    elegir(robot, "No, me lo quedo")
    assert l.id in p.j.propiedades
    op.accion()
    elegir(robot, "Sí, regalárselo")
    assert l.id not in p.j.propiedades and l.id in p.ced()["cedidos"]


def test_las_opciones_nuevas(robot):
    from juego import config, opciones_dep as dep
    from ayudas.menus import cambiar_opciones
    nuevas = {"prestar_coche_cuales": "garaje", "prestar_coche_reclamar": False, "regalo_recuperar": "facil"}
    hechos = cambiar_opciones(robot, list(nuevas))
    for k, v in nuevas.items():
        assert hechos[k].despues == v and k in dep.FOTO and k in config.POR_DEFECTO, k
