"""1.8.4, issue 91: el modo constructor (constructor.py, menus_constructor.py). Comprar o alquilar una parcela, dibujar el
plano de oído en una cuadrícula, el permiso de obra (y el sobre, y el alcalde que se lo firma), construir sin permiso y el
inspector (multa, precinto, derribo), la obra con constructora, con obreros o con tus manos, los materiales, el edificio que
aparece en el mapa y en el GPS, recorrerlo por dentro, alquilar sus pisos, el negocio, el mantenimiento, venderlo, la opción
apagada, el servidor, guardar y cargar, y una partida vieja."""
import json
import os
import sys
import types

import pygame
import pytest

from juego import config, constructor as C, menus_constructor as MC, opciones_dep, rutas
from ayudas.menus import cambiar_opcion


class _Azar:
    """Un azar fijo: con 0.99 no pasa nada malo; con 0.0, pasa todo."""
    def __init__(self, v=0.99):
        self.v = v

    def random(self):
        return self.v

    def uniform(self, a, b):
        return (a + b) / 2.0

    def randint(self, a, b):
        return (a + b) // 2

    def choice(self, xs):
        return xs[0]


NADA = _Azar(0.99)
TODO = _Azar(0.0)


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    p.j.dinero = 1000000
    p.reloj = 10 * 60                                            # de día: la ventanilla abierta
    C.colocar(p, forzar=True)
    return p


def _cerrar(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.pila.pop()


def _pasar_dia(p, rng=NADA, n=1):
    for _ in range(n):
        p.dia += 1
        C.dia(p, rng)


def _plano(filas_por_planta, puertas=((0, 0, 0),), ventanas=()):
    w, h = len(filas_por_planta[0][0]), len(filas_por_planta[0])
    return {"ancho": w, "fondo": h, "plantas": [list(f) for f in filas_por_planta], "puertas": [list(x) for x in puertas], "ventanas": [list(x) for x in ventanas]}


CASA = _plano([["SSCC", "PPPB", "DDDG"]], puertas=((1, 0, 0),), ventanas=((0, 0, 0), (0, 2, 0)))


def _con_casa(p, pid="par_pb_puerto", plano=CASA, edificio="casa"):
    assert C.comprar_parcela(p, pid)
    pr = C.proyecto(p, pid)
    pr["edificio"] = edificio
    pr["plano"] = json.loads(json.dumps(plano))
    return pr


def _terminar_con_empresa(p, pid, cid="media"):
    assert C.empezar_obra(p, pid, cid, rng=NADA)
    for _ in range(80):
        if not C.proyecto(p, pid).get("obra"):
            break
        _pasar_dia(p)
    pr = C.proyecto(p, pid)
    assert pr["hecho"] and not pr["obra"]
    return pr


# ====================================================================== opciones y datos
def test_las_opciones_existen_con_su_valor_de_serie_y_viajan_con_la_partida():
    for k, serie, valores in (("constructor", "normal", ["normal", "sencillo", "exigente", "no"]),
                              ("constructor_inspecciones", "normal", ["normal", "pocas", "muchas", "nunca"]),
                              ("constructor_tiempo", "normal", ["normal", "rapido", "lento"]),
                              ("constructor_precios", "normales", ["normales", "baratos", "caros"])):
        assert config.POR_DEFECTO[k] == serie
        assert config.OPCIONES[k] == valores
        assert k in opciones_dep.FOTO


def test_las_opciones_tienen_su_ayuda_y_su_seccion(robot):
    vistas = []

    def lista_p(clave, nombre, valores, ayuda, depende=None):
        vistas.append((clave, valores, ayuda, depende))
        return clave
    C.opciones(lista_p, None, opciones_dep.Depende)
    claves = {c: (v, a, d) for c, v, a, d in vistas}
    for k in ("constructor", "constructor_inspecciones", "constructor_tiempo", "constructor_precios"):
        assert k in claves and len(claves[k][1]) > 80
        assert set(claves[k][0]) == set(config.OPCIONES[k])
    assert claves["constructor"][2] is None and claves["constructor_tiempo"][2] is not None
    assert cambiar_opcion(robot, "constructor").seccion == "Modo constructor: construir lo tuyo"


def test_los_datos_estan_en_el_json_y_se_cargan():
    from juego import mundo as M
    with open(os.path.join(rutas.DATOS, "constructor.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d) == set(M.SECCIONES_CONSTRUCTOR)
    datos = M.cargar_datos(con_mods=False, traducir=False)
    ids = {str(l.get("id")) for m in datos["mapas"] for l in m.get("lugares", [])}
    for par in C.PARCELAS:
        assert par["junto"] in ids, par["id"]
    for l in C.LUGARES:
        assert l["junto"] in ids and l["id"].startswith(C.PREFIJO), l["id"]
    assert {"puerto_bravo", "monteferro", "san_lucero", "villaseca", "cala_brava", "fuentefria"} <= {p["mapa"] for p in C.PARCELAS}
    assert {"ciudad", "campo", "costa", "montaña"} <= {p["zona"] for p in C.PARCELAS}
    assert {"casa", "chale", "bloque", "tienda", "bar", "taller", "nave", "gimnasio", "granja", "gasolinera", "hotel", "escondite"} <= {e["id"] for e in C.EDIFICIOS}
    letras = [e["letra"] for e in C.ESTANCIAS]
    assert len(letras) == len(set(letras)) and "." not in letras
    for pl in C.PLANOS:                                          # cada plano hecho se puede levantar y cumple con su edificio en una parcela grande
        grande = {"ancho": 12, "fondo": 12, "plantas_max": 9, "usos": list(C.USOS)}
        plano = C.plano_de_datos(pl, grande)
        assert plano is not None and not C.errores_fisicos(plano), pl["id"]
        assert not C.errores_normas(plano, C.edificio(pl["edificio"]), grande), (pl["id"], C.errores_normas(plano, C.edificio(pl["edificio"]), grande))


def test_el_modo_constructor_no_cambia_la_huella_del_servidor():
    from juego import enlinea, mundo as M
    assert enlinea.huella_datos(M.cargar_datos(traducir=False)) == "1d0b33876ae40ff3"


def test_el_editor_tiene_el_modo_constructor():
    from editor import esquema
    secs = {s[0] for s in esquema.SECCIONES}
    from juego import mundo as M
    assert set(M.SECCIONES_CONSTRUCTOR) <= secs


def test_los_sonidos_nuevos_estan_sintetizados_y_en_el_catalogo():
    from juego import catalogo_sonidos, sintesis
    S = {}
    sintesis._sonidos_constructor(S)
    nombres = {"lugar_obra", "ladrillo_paleta", "hormigonera", "camion_descarga"}
    assert nombres <= set(S)
    assert nombres <= set(catalogo_sonidos.FICHAS)


# ====================================================================== los lugares
def test_las_oficinas_y_los_solares_estan_en_el_mapa_y_en_la_lista_de_lugares(robot):
    p = _partida(robot)
    for lid in ("cons_urbanismo_pb", "cons_inmo_pb", "cons_materiales_pb", "cons_obra_pb", "cons_par_pb_puerto"):
        l = p.lugares[lid]
        assert l.mapa == "puerto_bravo" and lid in p.mapas["puerto_bravo"].lugares
    assert p.lugares["cons_par_pb_puerto"].tipo == "solar"
    assert "cons_urbanismo_mf" in p.mapas["monteferro"].lugares
    from juego import categorias_lugar as CL
    grupos = CL.para(p.datos, p.mapas["puerto_bravo"])          # los grupos de la lista de lugares, la L, en los datos
    for lid in ("cons_urbanismo_pb", "cons_par_pb_puerto"):
        assert any(CL.en(p, c, p.lugares[lid], grupos) for c in grupos if not CL.filtro(c)), lid
    C.colocar(p)                                                 # otra vez: no cambia nada ni se mueve
    xy = (p.lugares["cons_par_pb_puerto"].x, p.lugares["cons_par_pb_puerto"].y)
    C.colocar(p, forzar=True)
    assert (p.lugares["cons_par_pb_puerto"].x, p.lugares["cons_par_pb_puerto"].y) == xy


def test_comprar_una_parcela_y_alquilar_otra(robot):
    p = _partida(robot)
    antes = p.j.dinero
    par = C.parcela("par_pb_puerto")
    assert C.comprar_parcela(p, "par_pb_puerto")
    assert p.j.dinero == antes - C.precio_parcela(p, par)
    assert not C.comprar_parcela(p, "par_pb_puerto")             # ya es tuya
    assert C.alquilar_parcela(p, "par_pb_colina")
    pr = C.proyecto(p, "par_pb_colina")
    assert pr["modo"] == "alquiler" and C.precio_venta(p, pr) == 0
    assert "Tuya" in p.lugares["cons_par_pb_puerto"].desc


def test_el_alquiler_de_la_parcela_se_paga_y_sin_pagar_se_pierde(robot):
    p = _partida(robot)
    C.alquilar_parcela(p, "par_pb_colina")
    renta = C.proyecto(p, "par_pb_colina")["renta"]
    antes = p.j.dinero
    _pasar_dia(p, n=7)
    assert p.j.dinero == antes - renta
    p.j.dinero = 0
    p.j.banco = 0
    for _ in range(C.AJ.entero("alquiler_parcela_impagos")):
        _pasar_dia(p, n=7)
    assert C.proyecto(p, "par_pb_colina") is None
    assert "cons_par_pb_colina" in p.lugares and p.lugares["cons_par_pb_colina"].tipo == "solar"     # vuelve a estar en alquiler


def test_los_menus_de_la_oficina_y_de_la_parcela(robot):
    p = _partida(robot)
    from juego import menus_juego
    menus_juego.lugar(p, p.lugares["cons_inmo_pb"])
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any(t.startswith("Parcelas en venta") for t in textos)
    _cerrar(robot)
    MC.menu_parcelas(p, p.lugares["cons_inmo_pb"])
    m = robot.app.pila[-1]
    m.i = 0
    robot.tecla(pygame.K_RETURN)
    sub = robot.app.pila[-1]
    sub.i = next(k for k, o in enumerate(sub.opciones) if o.texto.startswith("Comprarla"))
    robot.tecla(pygame.K_RETURN)
    assert C.proyecto(p, "par_pb_puerto") is not None
    _cerrar(robot)
    menus_juego.lugar(p, p.lugares["cons_par_pb_puerto"])
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any("Qué construir" in t for t in textos)


# ====================================================================== el plano
def test_dibujar_el_plano_de_oido_en_la_cuadricula(robot):
    p = _partida(robot)
    C.comprar_parcela(p, "par_pb_puerto")
    pr = C.proyecto(p, "par_pb_puerto")
    pr["edificio"] = "casa"
    plano = MC.Plano(p, "par_pb_puerto")
    robot.app.abrir(plano)
    assert "Plano de una casa" in robot.dicho()
    robot.tecla(pygame.K_RETURN)                                 # el menú de la casilla: la cocina va primero (la pide la casa)
    m = robot.app.pila[-1]
    k = next(i for i, o in enumerate(m.opciones) if o.texto.startswith("Poner aquí la cocina"))
    m.i = k
    robot.tecla(pygame.K_RETURN)
    assert robot.app.pila[-1] is plano and C.letra(pr["plano"], 0, 0, 0) == "C"
    robot.tecla(pygame.K_RIGHT)
    assert "Vacío. Columna 2" in robot.dicho()
    robot.tecla(pygame.K_p)                                      # la P repite la última
    assert C.letra(pr["plano"], 1, 0, 0) == "C"
    assert "La cocina, de 2 casillas" in robot.dicho()
    robot.tecla(pygame.K_LEFT)
    robot.tecla(pygame.K_LEFT)
    assert "Límite de la parcela" in robot.dicho()
    robot.tecla(pygame.K_DELETE)
    assert C.letra(pr["plano"], 0, 0, 0) == "."
    robot.tecla(pygame.K_PAGEUP)
    assert "planta 1" in robot.dicho() and plano.z == 1
    robot.tecla(pygame.K_PAGEDOWN)
    robot.tecla(pygame.K_TAB)
    assert "le falta el baño" in robot.dicho()
    robot.tecla(pygame.K_F1)
    assert "Re Pág sube de planta" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    assert plano not in robot.app.pila


def test_el_plano_dice_lo_que_falta_y_lo_que_no_se_sostiene():
    par = C.parcela("par_pb_puerto")
    casa = C.edificio("casa")
    assert not C.errores_fisicos(CASA) and not C.errores_normas(CASA, casa, par)
    sin_puerta = dict(CASA, puertas=[])
    assert any("puerta" in e for e in C.errores_fisicos(sin_puerta))
    en_el_aire = _plano([["SSC.", "PPPB", "DDDG"], ["...D", "....", "...."]], puertas=((1, 0, 0),))
    err = C.errores_fisicos(en_el_aire)
    assert any("aire" in e for e in err) and any("escalera" in e for e in err)
    sin_ventana = dict(CASA, ventanas=[])
    assert any("ventana" in e for e in C.errores_normas(sin_ventana, casa, par))
    nave = C.edificio("nave")
    assert any("no se permite" in e for e in C.errores_normas(CASA, nave, par))     # una nave en el puerto, no
    habs = C.habitaciones(CASA)
    assert {h["est"]["id"] for h in habs} >= {"salon", "cocina", "bano", "dormitorio", "garaje"}
    assert "Plano de 4 casillas de ancho" in C.leer_plano({"parcela": "par_pb_puerto", "edificio": "casa", "plano": CASA})


def test_elegir_un_plano_hecho_que_cabe(robot):
    p = _partida(robot)
    C.comprar_parcela(p, "par_pb_puerto")
    pr = C.proyecto(p, "par_pb_puerto")
    pl = next(x for x in C.PLANOS if x["id"] == "casa_pequena")
    pr["edificio"] = "casa"
    pr["plano"] = C.plano_de_datos(pl, C.parcela("par_pb_puerto"))
    assert not C.errores_fisicos(pr["plano"]) and not C.errores_normas(pr["plano"], C.edificio("casa"), C.parcela("par_pb_puerto"))
    assert C.plano_de_datos(next(x for x in C.PLANOS if x["id"] == "nave_grande"), C.parcela("par_pb_puerto")) is None     # no cabe


# ====================================================================== el permiso
def test_pedir_el_permiso_tarda_dias_y_lo_conceden(robot):
    p = _partida(robot)
    pr = _con_casa(p)
    antes = p.j.dinero
    assert C.pedir_licencia(p, "par_pb_puerto")
    assert pr["licencia"] == "pedida" and p.j.dinero == antes - C.tasa_licencia(p, pr)
    for _ in range(C.dias_licencia(p)):
        _pasar_dia(p)
    assert pr["licencia"] == "si" and C.licencia_valida(pr)
    pr["plano"]["plantas"][0][2] = "DDDD"                        # cambias el plano: el permiso era para el otro
    assert not C.licencia_valida(pr)


def test_el_permiso_se_deniega_si_no_cumple(robot):
    p = _partida(robot)
    pr = _con_casa(p, plano=dict(CASA, ventanas=[]))
    C.pedir_licencia(p, "par_pb_puerto")
    _pasar_dia(p, n=C.dias_licencia(p))
    assert pr["licencia"] == "denegada"


def test_el_sobre_al_funcionario_sale_bien_o_te_pillan(robot):
    p = _partida(robot)
    pr = _con_casa(p, plano=dict(CASA, ventanas=[]))
    assert C.sobornar_funcionario(p, "par_pb_puerto", rng=NADA)
    _pasar_dia(p)
    assert pr["licencia"] == "si" and pr["licencia_firma"] == "soborno"       # sin mirar las normas
    pr2 = _con_casa(p, "par_pb_colina")
    puntos = p.j.puntos_busqueda
    assert not C.sobornar_funcionario(p, "par_pb_colina", rng=TODO)
    assert pr2["licencia"] == "denegada" and C.noticias(p)
    assert p.j.puntos_busqueda >= puntos


def test_el_alcalde_firma_su_permiso_y_la_prensa_lo_cuenta(robot, monkeypatch):
    p = _partida(robot)
    pr = _con_casa(p)
    assert not C.firmar_alcalde(p, "par_pb_puerto")              # sin alcaldía (o sin ser alcalde), no
    falso = types.ModuleType("juego.alcaldia")
    falso.eres_alcalde = lambda partida, mapa=None: mapa == "puerto_bravo"
    import juego
    monkeypatch.setitem(sys.modules, "juego.alcaldia", falso)
    monkeypatch.setattr(juego, "alcaldia", falso, raising=False)
    ciudadania = p.j.ciudadania
    assert C.firmar_alcalde(p, "par_pb_puerto", rng=NADA)
    assert C.licencia_valida(pr) and pr["licencia_firma"] == "alcalde"
    assert any("permiso de obra" in t for t in C.noticias(p))
    assert p.j.ciudadania <= ciudadania
    roto = types.ModuleType("juego.alcaldia")

    def falla(partida, mapa=None):
        raise RuntimeError("sin hacer")
    roto.eres_alcalde = falla
    monkeypatch.setitem(sys.modules, "juego.alcaldia", roto)
    monkeypatch.setattr(juego, "alcaldia", roto, raising=False)
    with pytest.raises(RuntimeError):                         # si la alcaldía falla, se nota: no cuenta como «no eres alcalde» (issue 123)
        C.eres_alcalde(p, "puerto_bravo")


# ====================================================================== sin permiso: el inspector
def test_sin_permiso_el_inspector_multa_precinta_y_manda_derribar(robot):
    p = _partida(robot)
    pr = _con_casa(p)
    assert C.empezar_obra(p, "par_pb_puerto", "media", rng=NADA)
    antes = p.j.dinero
    _pasar_dia(p, TODO)                                          # el inspector viene seguro
    assert pr["precinto"] and pr["plazo"] and p.j.dinero < antes
    avance = pr["obra"]["avance"]
    _pasar_dia(p, NADA)
    assert pr["obra"]["avance"] == avance                        # precintada no avanza
    p.dia = pr["plazo"]
    C.dia(p, NADA)
    assert pr["derribo"]
    p.dia = pr["derribo"]
    C.dia(p, NADA)
    assert pr["obra"] is None and pr["hecho"] is None and not pr["derribo"]
    assert any("derriban" in t for t in C.noticias(p))


def test_legalizar_o_untar_al_inspector(robot):
    p = _partida(robot)
    pr = _con_casa(p)
    C.empezar_obra(p, "par_pb_puerto", "media", rng=NADA)
    _pasar_dia(p, TODO)
    assert pr["precinto"]
    assert C.legalizar(p, "par_pb_puerto")
    assert not pr["precinto"] and C.licencia_valida(pr)
    pr2 = _con_casa(p, "par_pb_colina")
    C.empezar_obra(p, "par_pb_colina", "media", rng=NADA)
    _pasar_dia(p, TODO)
    assert pr2["precinto"]
    assert C.sobornar_inspector(p, "par_pb_colina", rng=NADA)
    assert not pr2["precinto"] and not C.licencia_valida(pr2)   # sin precinto, pero sigue sin permiso


def test_con_las_inspecciones_en_nunca_no_viene_nadie(robot):
    p = _partida(robot, constructor_inspecciones="nunca")
    pr = _con_casa(p)
    C.empezar_obra(p, "par_pb_puerto", "media", rng=NADA)
    _pasar_dia(p, TODO)
    assert not pr["precinto"]


# ====================================================================== la obra
def test_la_obra_con_constructora_termina_y_aparece_en_el_mapa_y_el_gps(robot):
    p = _partida(robot)
    _con_casa(p)
    C.pedir_licencia(p, "par_pb_puerto")
    _pasar_dia(p, n=C.dias_licencia(p))
    pr = _terminar_con_empresa(p, "par_pb_puerto")
    lid = C.lid_de("par_pb_puerto")
    l = p.lugares[lid]
    assert l.tipo == "casa" and lid in p.j.propiedades and lid in p.mapas["puerto_bravo"].lugares
    assert pr["hecho"]["legal"] and pr["hecho"]["uso_ok"]
    assert int(l.get("garaje")) >= 0 and int(l.get("precio")) > 0
    assert l.nombre.startswith("Casa")
    p.gps_a_lugar(l)
    assert p.gps
    assert any("abre sus puertas" in t or l.nombre in t for t in C.noticias(p))


def test_la_obra_con_tus_manos_pide_material_y_avanza_con_jornadas(robot):
    p = _partida(robot, constructor_inspecciones="nunca")       # las jornadas pasan la medianoche: que no venga el inspector
    pr = _con_casa(p)
    assert C.empezar_obra(p, "par_pb_puerto", "tu")
    assert C.motivo_jornada(p, pr) == ""                         # la primera fase no pide material
    C.jornada(p, "par_pb_puerto", 1.0, rng=NADA)
    assert pr["obra"]["avance"] > 0 and C.estado(p)["habilidad"] > 0
    assert "por ciento. Son las" in robot.dicho()
    for _ in range(10):                                          # sin material, se para al llegar a los cimientos
        C.estado(p)["jornada_dia"] = -1
        C.jornada(p, "par_pb_puerto", 1.0, rng=NADA)
    assert C.falta_fase(pr) and C.fase_actual(pr) >= 1
    falta = C.falta_total(pr)
    antes = p.j.dinero
    assert C.comprar_material(p, "par_pb_puerto", falta, "camion")
    assert p.j.dinero < antes - C.coste_materiales(p, falta) + 1
    _pasar_dia(p)                                                # el camión llega a medianoche
    assert not C.falta_fase(pr)
    C.estado(p)["jornada_dia"] = -1
    assert C.motivo_jornada(p, pr) == ""


def test_los_obreros_cobran_y_avanzan_y_se_van_sin_paga(robot):
    p = _partida(robot)
    pr = _con_casa(p)
    C.empezar_obra(p, "par_pb_puerto", "obreros", obreros=3)
    pr["obra"]["material"] = dict(C.falta_total(pr))
    antes = p.j.dinero
    _pasar_dia(p)
    assert pr["obra"]["avance"] > 0 and p.j.dinero == antes - 3 * C.AJ.entero("obrero_jornal")
    p.j.dinero = 0
    p.j.banco = 0
    _pasar_dia(p)
    assert pr["obra"]["obreros"] == 0


def test_cargar_material_en_la_furgoneta_y_descargarlo_en_la_obra(robot, monkeypatch):
    p = _partida(robot)
    pr = _con_casa(p)
    C.empezar_obra(p, "par_pb_puerto", "tu")

    class Furgo:
        nombre = "la furgoneta"
        modelo = {"id": "furgoneta"}
    monkeypatch.setattr(C, "vehiculo_carga", lambda partida: (Furgo(), 40))
    assert C.comprar_material(p, None, {"cemento": 10}, "cargar")
    assert C.estado(p)["carga"]["cemento"] == 10
    C.estado(p)["carga"]["ladrillos"] = 30
    assert not C.comprar_material(p, None, {"ladrillos": 35}, "cargar")      # no cabe ni una más
    assert C.descargar(p, "par_pb_puerto")
    assert pr["obra"]["material"]["cemento"] == 10 and C.carga_total(p) == 0


def test_robar_material_de_noche_y_el_inspector_lo_encuentra(robot, monkeypatch):
    p = _partida(robot)
    pr = _con_casa(p)
    C.pedir_licencia(p, "par_pb_puerto")
    _pasar_dia(p, n=C.dias_licencia(p))
    C.empezar_obra(p, "par_pb_puerto", "tu")

    class Furgo:
        nombre = "la furgoneta"
        modelo = {"id": "furgoneta"}
    monkeypatch.setattr(C, "vehiculo_carga", lambda partida: (Furgo(), 40))
    p.reloj = 23 * 60
    assert C.es_de_noche(p)
    assert C.robar_material(p, rng=NADA)
    assert C.estado(p)["robado_carga"] > 0
    C.descargar(p, "par_pb_puerto")
    assert pr["obra"]["robado"] > 0
    antes = p.j.dinero
    _pasar_dia(p, TODO)                                          # con permiso, el inspector solo busca lo robado
    assert pr["obra"]["robado"] == 0 and p.j.dinero < antes and not pr["precinto"]
    puntos = p.j.puntos_busqueda
    assert not C.robar_material(p, rng=TODO)                     # el vigilante te ve
    assert p.j.puntos_busqueda >= puntos


def test_la_jornada_de_peon_paga_y_sube_la_mano(robot):
    p = _partida(robot)
    antes = p.j.dinero
    C.jornada_peon(p, 1.0)
    assert p.j.dinero > antes and C.estado(p)["habilidad"] > 0


# ====================================================================== usar lo construido
def test_entrar_en_la_casa_y_moverse_por_sus_estancias(robot):
    p = _partida(robot)
    plano = _plano([["JJSS", "LPCB", "GGDD"]], puertas=((2, 0, 0),), ventanas=((2, 0, 0), (2, 2, 0)))
    _con_casa(p, plano=plano, edificio="chale")
    _terminar_con_empresa(p, "par_pb_puerto")
    l = p.lugares[C.lid_de("par_pb_puerto")]
    from juego import sistemas
    interior = sistemas.Interior(p, l, {"descansar": lambda: None, "garaje": lambda: None})
    nombres = [h[0] for h in interior.habitaciones]
    assert nombres[0] == "la entrada" and "el jardín" in nombres and "la piscina" in nombres and "el salón" in nombres
    robot.app.abrir(interior)
    robot.tecla(pygame.K_RIGHT)
    assert "El jardín" in robot.dicho()
    robot.tecla(pygame.K_RETURN)
    assert "jardín" in robot.dicho()
    interior.i = [h[2] for h in interior.habitaciones].index("piscina")
    robot.tecla(pygame.K_RETURN)
    assert "piscina" in robot.dicho()
    _cerrar(robot)
    from juego import menus_juego
    menus_juego.lugar(p, l)                                      # el menú de la casa, con lo del constructor
    menu = robot.app.pila[-1]
    textos = [o.texto for o in menu.opciones]
    assert any(t.startswith("Tu obra:") for t in textos) and any(t.startswith("Recorrer la casa") for t in textos)
    assert "Poner la lavadora" in textos                         # el refresco del constructor no se lleva las opciones de la casa
    menu.refrescar(False)
    textos = [o.texto for o in menu.opciones]
    assert any(t.startswith("Tu obra:") for t in textos) and "Poner la lavadora" in textos


def test_el_bloque_alquila_sus_pisos(robot):
    p = _partida(robot)
    plano = _plano([["ZZEA", "IIPP", "IIII"], ["IIEI", "IIPI", "IIII"]], puertas=((0, 0, 0),),
                   ventanas=((0, 2, 0), (3, 2, 0), (0, 0, 1), (3, 0, 1)))
    pr = _con_casa(p, "par_pb_ensanche", plano=dict(plano, ancho=4, fondo=3), edificio="bloque")
    assert not C.errores_normas(pr["plano"], C.edificio("bloque"), C.parcela("par_pb_ensanche"))
    _terminar_con_empresa(p, "par_pb_ensanche")
    assert len(C.pisos(pr)) >= 2
    antes = p.j.dinero
    _pasar_dia(p, n=8)
    assert p.j.dinero > antes
    assert "pisos alquilados" in robot.dicho()


def test_el_negocio_construido_da_dinero_y_se_recorre(robot):
    p = _partida(robot)
    plano = _plano([["TTTT", "TTTW", "AAOO"]], puertas=((1, 0, 0),), ventanas=((0, 0, 0),))
    pr = _con_casa(p, plano=plano, edificio="tienda")
    C.pedir_licencia(p, "par_pb_puerto")
    _pasar_dia(p, n=C.dias_licencia(p))
    _terminar_con_empresa(p, "par_pb_puerto")
    l = p.lugares[C.lid_de("par_pb_puerto")]
    assert l.tipo == "negocio" and int(l.get("ingresos")) > 0
    assert p.ingreso_negocio(l) > 0
    from juego import sistemas
    salas = sistemas.salas_de(l)
    assert salas[0][2] == "salir" and any(s[2] == "mostrador" for s in salas)
    local = sistemas.Local(p, l)
    assert any("tienda" in h[0] for h in local.habitaciones)
    pr["hecho"]["uso_ok"] = False                                # sin permiso de uso rinde menos
    C.colocar(p, forzar=True)
    assert int(l.get("ingresos")) < C.ingresos(p, dict(pr, hecho=dict(pr["hecho"], uso_ok=True)))


def test_el_escondite_tiene_cuarto_secreto_y_hace_sitio_a_la_banda(robot):
    p = _partida(robot)
    plano = _plano([["GGSS", "GGCB", "KKDD"]], puertas=((2, 0, 0),), ventanas=((3, 0, 0), (3, 2, 0)))
    _con_casa(p, plano=plano, edificio="escondite")
    _terminar_con_empresa(p, "par_pb_puerto")
    l = p.lugares[C.lid_de("par_pb_puerto")]
    assert C.plazas_banda(p.j) > 0 and int(l.get("garaje")) >= 2
    p.j.estrellas = 3
    assert C.puede_esconderse(p, l)
    C.esconderse(p, l)
    assert "cuarto secreto" in robot.dicho()


def test_el_mantenimiento_averias_seguro_e_incendio(robot):
    p = _partida(robot)
    _con_casa(p)
    pr = _terminar_con_empresa(p, "par_pb_puerto", "barata")
    pr["hecho"]["calidad"] = 0
    _pasar_dia(p, TODO)                                          # con calidad cero y el azar en contra: avería e incendio
    h = pr["hecho"]
    assert h["averias"]
    k = len(h["averias"])
    assert C.arreglar(p, "par_pb_puerto", 0)
    assert len(h["averias"]) == k - 1
    assert C.alternar_seguro(p, "par_pb_puerto") and h["seguro"]
    antes = p.j.dinero
    _pasar_dia(p, TODO)
    assert p.j.dinero < antes                                   # la cuota, y con incendio, la franquicia


def test_reformar_ampliar_y_cambiar_el_uso(robot):
    p = _partida(robot)
    pr = _con_casa(p)
    _terminar_con_empresa(p, "par_pb_puerto")
    assert C.motivo_obra(p, pr)                                  # el mismo plano: nada que reformar
    pr["plano"]["plantas"][0][1] = "PPBB"
    assert C.casillas_obra(pr) == 1
    assert C.empezar_obra(p, "par_pb_puerto", "media", rng=NADA)
    assert p.lugares[C.lid_de("par_pb_puerto")].tipo == "casa"   # mientras dura la reforma, se sigue usando
    for _ in range(20):
        if not pr["obra"]:
            break
        _pasar_dia(p)
    assert pr["hecho"]["plano"]["plantas"][0][1] == "PPBB"


def test_vender_lo_construido(robot):
    p = _partida(robot)
    _con_casa(p)
    pr = _terminar_con_empresa(p, "par_pb_puerto")
    n = C.precio_venta(p, pr)
    assert n > 0
    antes = p.j.dinero
    assert C.vender(p, "par_pb_puerto")
    assert p.j.dinero == antes + n
    lid = C.lid_de("par_pb_puerto")
    assert lid not in p.j.propiedades and p.lugares[lid].tipo == "edificio_ajeno"
    assert not C.disponible(p, C.parcela("par_pb_puerto"))


# ====================================================================== opción, servidor, móvil
def test_con_la_opcion_apagada_no_hay_oficinas_pero_lo_construido_sigue(robot):
    p = _partida(robot, constructor="no")
    assert MC.opciones_movil(p) == []
    assert "cons_urbanismo_pb" not in p.lugares
    p.cfg["constructor"] = "normal"
    C.colocar(p)
    _con_casa(p)
    _terminar_con_empresa(p, "par_pb_puerto")
    C.comprar_parcela(p, "par_pb_colina")
    p.cfg["constructor"] = "no"
    C.colocar(p)
    assert "cons_urbanismo_pb" not in p.lugares and "cons_par_pb_colina" not in p.lugares and "cons_par_pb_ensanche" not in p.lugares
    assert C.lid_de("par_pb_puerto") in p.lugares
    dinero = p.j.dinero
    _pasar_dia(p, TODO)
    assert p.j.dinero == dinero                                  # sin el modo, no pasa nada de él
    assert MC.opciones_movil(p) != []                            # tus cosas se siguen viendo


def test_en_un_servidor_no_hay_modo_constructor(robot):
    p = _partida(robot)
    p.en_servidor = True
    try:
        C.colocar(p)
        assert not any(k.startswith(C.PREFIJO) for k in p.lugares)
        ops = MC.opciones_movil(p)
        assert len(ops) == 1 and "sin conexión" in ops[0].texto
        MC.menu_lugar(p, type("L", (), {"tipo": "solar", "nombre": "x", "desc": ""})())
        assert "solo se juega sin conexión" in robot.dicho()
    finally:
        p.en_servidor = False


def test_el_movil_tiene_tus_obras(robot):
    p = _partida(robot)
    C.comprar_parcela(p, "par_pb_puerto")
    ops = MC.opciones_movil(p)
    assert len(ops) == 1 and "Tus obras y parcelas: 1" in ops[0].texto
    MC.menu_obras(p)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any(t.startswith("El Solar del Puerto") for t in textos)


# ====================================================================== guardar y cargar
def test_guardar_y_cargar_la_partida_con_el_edificio(robot):
    p = _partida(robot)
    _con_casa(p)
    _terminar_con_empresa(p, "par_pb_puerto")
    lid = C.lid_de("par_pb_puerto")
    xy = (p.lugares[lid].x, p.lugares[lid].y)
    d = json.loads(json.dumps(p.a_dict(), default=str))
    C.limpiar_mapas(p.mapas)                                     # como al empezar otra partida
    p.lugares.pop(lid, None)
    p.cargar_dict(d)
    assert lid in p.lugares and p.lugares[lid].tipo == "casa" and lid in p.j.propiedades
    assert (p.lugares[lid].x, p.lugares[lid].y) == xy
    assert C.proyecto(p, "par_pb_puerto")["hecho"]


def test_una_partida_vieja_sin_el_modo_carga(robot):
    p = _partida(robot)
    d = json.loads(json.dumps(p.a_dict(), default=str))
    d["jugador"].pop("constructor", None)
    p.cargar_dict(d)
    st = C.estado(p)
    assert st["proyectos"] == {} and st["habilidad"] == 0.0
    assert "cons_urbanismo_pb" in p.lugares
    _pasar_dia(p)


def test_un_pedido_mayor_que_el_camion_se_carga_hasta_donde_cabe(robot, monkeypatch):
    """Foro (1.8.9): con el camión vacío y un pedido de más de 120 unidades, decía que no cabía y a la vez que cabían 120."""
    p = _partida(robot)
    pr = _con_casa(p)
    C.empezar_obra(p, "par_pb_puerto", "tu")

    class Camion:
        nombre = "el camión"
        modelo = {"id": "camion"}
    monkeypatch.setattr(C, "vehiculo_carga", lambda partida: (Camion(), 120))
    pedido = {"cemento": 100, "ladrillos": 90}
    antes = p.j.dinero
    assert C.comprar_material(p, "par_pb_puerto", pedido, "cargar")
    carga = dict(C.estado(p)["carga"])
    assert C.carga_total(p) == 120 and all(carga[m] <= pedido[m] for m in carga)
    assert p.j.dinero == antes - C.coste_materiales(p, carga)    # solo se paga lo que se carga
    assert "para otro viaje quedan 70 " in robot.dicho()
    antes = p.j.dinero
    assert not C.comprar_material(p, "par_pb_puerto", pedido, "cargar") and p.j.dinero == antes      # lleno de verdad
    assert C.descargar(p, "par_pb_puerto") and C.carga_total(p) == 0      # al entregar se vacía y vuelve a caber todo
    assert C.comprar_material(p, "par_pb_puerto", {m: n - carga.get(m, 0) for m, n in pedido.items()}, "cargar")
    assert C.carga_total(p) == 70 and pr["obra"]["material"] == carga


def test_la_parte_que_cabe_empieza_por_la_fase_de_ahora(robot):
    p = _partida(robot)
    pr = _con_casa(p)
    C.empezar_obra(p, "par_pb_puerto", "tu")
    pr["obra"]["avance"] = pr["obra"]["total"] * (C._fases_tramos()[1][0] + 1e-6)
    ya, todo = C.falta_fase(pr), C.falta_total(pr)
    n = sum(ya.values())
    assert n and C.parte_que_cabe(ya, todo, n) == ya
    assert C.parte_que_cabe(ya, todo, 10 ** 6) == todo and C.parte_que_cabe({}, todo, 0) == {}


# ====================================================================== descargar con la X, desde la cabina (1.8.9, foro): descarga_obra
def _al_volante_con_carga(robot, modelo="camion", carga=None, **opciones):
    """En tu obra, al volante de un vehículo de carga parado y con material dentro."""
    from juego.entidades import Vehiculo
    p = _partida(robot, **opciones)
    pr = _con_casa(p)
    assert C.empezar_obra(p, "par_pb_puerto", "tu")
    C.colocar(p, forzar=True)
    l = p.lugares[C.lid_de("par_pb_puerto")]
    v = Vehiculo(p.modelos[modelo], l.x + 3, l.y)
    p.vehiculos.append(v)
    p.j.veh, p.j.x, p.j.y, v.vel = v, v.x, v.y, 0.0
    C.estado(p)["carga"] = dict({"cemento": 60, "ladrillos": 40} if carga is None else carga)
    robot.app.voz.registro.clear()
    return p, pr, v, l


def _x(robot):
    robot.app.voz.registro.clear()
    robot.p.vc_tecla_x()
    return robot.dicho()


def test_la_x_descarga_en_tu_obra_sin_menu_y_pasan_unos_minutos(robot):
    p, pr, v, _ = _al_volante_con_carga(robot)
    antes = p.reloj
    robot.tecla(pygame.K_x)
    dicho = robot.dicho()
    assert C.carga_total(p) == 0 and pr["obra"]["material"] == {"cemento": 60, "ladrillos": 40}
    assert "60 sacos de cemento" in dicho and "Han pasado 20 minutos." in dicho
    assert 20 <= p.reloj - antes < 21 and p.j.veh is v
    assert "Al volante, la X" in _x(robot)                       # ya vacío, la X explica para qué vale


def test_con_obreros_descargan_ellos_y_antes_pero_de_noche_no_estan(robot):
    p, pr, v, _ = _al_volante_con_carga(robot)
    pr["obra"]["obreros"] = 4
    antes = p.reloj
    dicho = _x(robot)
    assert "Han pasado 5 minutos." in dicho and 5 <= p.reloj - antes < 6
    assert "cuadrilla" in dicho or "obreros" in dicho
    C.estado(p)["carga"] = {"cemento": 10}
    p.reloj = 23 * 60
    dicho = _x(robot)
    assert "vuelves a" in dicho or "vuelves al" in dicho
    assert "Han pasado 2 minutos." in dicho and C.carga_total(p) == 0


def test_la_x_pide_parar_y_acercarse_y_no_pierde_la_carga(robot):
    p, pr, v, l = _al_volante_con_carga(robot)
    v.vel = 8.0
    assert "Para el vehículo para descargar." in _x(robot) and C.carga_total(p) == 100
    v.vel, v.x = 0.0, l.x + 200
    dicho = _x(robot)
    assert "para junto a tu obra" in dicho and "La más cercana" in dicho and C.carga_total(p) == 100
    del C.proyectos(p)["par_pb_puerto"]                          # sin obra, lo dice igual
    dicho = _x(robot)
    assert "para junto a tu obra" in dicho and "La más cercana" not in dicho and C.carga_total(p) == 100


@pytest.mark.parametrize("modelo", [d["id"] for d in C.CARGA])
def test_la_x_descarga_de_cualquier_vehiculo_de_carga(robot, modelo):
    p, pr, v, _ = _al_volante_con_carga(robot, modelo, {"cemento": 4})
    _x(robot)
    assert C.carga_total(p) == 0 and pr["obra"]["material"] == {"cemento": 4}


def test_la_opcion_de_la_descarga_con_la_x(robot):
    p, pr, v, _ = _al_volante_con_carga(robot, constructor_descarga="momento")
    antes = p.reloj
    dicho = _x(robot)
    assert C.carga_total(p) == 0 and "minuto" not in dicho and p.reloj - antes < 1
    C.estado(p)["carga"] = {"cemento": 10}
    p.cfg["constructor_descarga"] = "no"
    assert "Al volante, la X" in _x(robot) and C.carga_total(p) == 10
    p.cfg["constructor_descarga"], p.cfg["constructor"] = "normal", "no"
    assert "Al volante, la X" in _x(robot) and C.carga_total(p) == 10
    assert config.POR_DEFECTO["constructor_descarga"] == "normal" and "constructor_descarga" in opciones_dep.FOTO
    p.cfg["constructor"] = "normal"
    assert cambiar_opcion(robot, "constructor_descarga").seccion == "Modo constructor: construir lo tuyo"


def test_lo_robado_sigue_siendo_robado_al_descargar_con_la_x(robot):
    p, pr, v, _ = _al_volante_con_carga(robot, carga={"cemento": 10})
    C.estado(p)["robado_carga"] = 10
    _x(robot)
    assert pr["obra"]["robado"] == 10 and C.estado(p)["robado_carga"] == 0
