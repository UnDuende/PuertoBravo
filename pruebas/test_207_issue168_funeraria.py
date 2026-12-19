"""Issue 168: el trabajo en la funeraria. El coche fúnebre con la J (coche_funebre.py), el sepulturero en el cementerio
(sepulturero.py), el taller de ataúdes (carpinteria_ataudes.py) y tu propia funeraria (funeraria_propia.py), cada parte
con su opción; jugado como una persona, con teclas y menús."""
import json
import os

import pygame

from juego import config, opciones_dep, coche_funebre as CF, sepulturero as SP, carpinteria_ataudes as CA, funeraria_propia as FP, funeraria_comun as FC
from juego import menus_lugar, rutas
from juego.i18n import tr
from juego.menus import Menu
from juego.ciudad_viva import Escena
from juego.menus_taller import Estante
from ayudas import partida, elegir, texto, al_juego
from ayudas.menus import opciones_del_menu, secciones_del_menu, cambiar_opcion

OPCIONES = ("coche_funebre", "sepulturero", "sepulturero_noche", "carpinteria_ataudes", "funeraria_negocio", "funeraria_turbia")


def _sonidos(p):
    """Apunta cada sonido que suena, de la partida y de las escenas (que suenan por la aplicación)."""
    oidos = []
    for quien in (p, p.app):
        def envolver(antes):
            def son(n, *a, **kw):
                oidos.append(n)
                return antes(n, *a, **kw)
            return son
        quien.son = envolver(quien.son)
    return oidos


def _textos(m):
    return [texto(o) for o in m.opciones]


def _ir(p, l):
    """Deja el coche (o a ti) parado delante del sitio."""
    x, y, _ = p.mundo.plaza_junto_a(l)
    v = p.j.veh
    if v is not None:
        v.x, v.y, v.vel = x, y, 0.0
    p.j.x, p.j.y = x, y


def _sin_sucesos():
    for k in ("atasco_pct", "obra_pct", "casa_pct", "region_pct"):
        CF.AJ.n[k] = 0


# ====================================================================== las opciones
def test_cada_parte_tiene_su_opcion_con_su_ayuda_en_vida(robot):
    assert config.POR_DEFECTO["coche_funebre"] == "normal" and config.OPCIONES["coche_funebre"] == ["normal", "exigente", "tranquilo", "no"]
    assert config.POR_DEFECTO["sepulturero_noche"] == "normal" and config.OPCIONES["sepulturero_noche"] == ["normal", "tranquila", "no"]
    for k in ("sepulturero", "carpinteria_ataudes", "funeraria_negocio", "funeraria_turbia"):
        assert config.POR_DEFECTO[k] is True, k
    robot.nueva_partida()
    ops = opciones_del_menu(robot)
    secciones = secciones_del_menu(robot)
    for k in OPCIONES:
        assert k in opciones_dep.FOTO, k
        assert ops[k].ayuda and len(ops[k].ayuda) > 80, k
        seccion = next(t for t, claves in secciones if k in claves)
        assert seccion.startswith(tr("Vida, reputación y consecuencias")), (k, seccion)
    r = cambiar_opcion(robot, "coche_funebre", deshacer=False)
    assert r.antes == "normal" and r.despues == "exigente" and "fúnebre" in r.ayuda


def test_los_datos_traen_todos_los_numeros_y_las_frases_y_el_editor_sus_formularios():
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        d = json.load(f)
    for seccion, aj in (("coche_funebre", CF.AJ), ("sepulturero", SP.AJ), ("carpinteria", CA.AJ), ("funeraria_propia", FP.AJ)):
        assert set(d[seccion][0]) == set(aj._n) | set(aj._l) | {"id"}, seccion
    turnos = {t["turno"] for t in d["tareas_cementerio"]}
    assert turnos == set(SP.TURNOS)
    assert all(len(t["opciones"]) == 3 and {o["nota"] for o in t["opciones"]} == {"bien", "regular", "mal"} for t in d["tareas_cementerio"])
    assert {x["id"] for x in d["maderas_ataud"]} == {"pino", "roble", "nogal"}
    assert any(t["id"] == "funeraria" and t["blanqueo"] > 1 for t in d["tipos_negocio_mas"])
    from editor import esquema
    for clave in ("ajuste_coche_funebre", "ajuste_sepulturero", "tarea_cementerio", "ajuste_carpinteria", "madera_ataud", "paso_carpinteria",
                  "pieza_carpinteria", "ajuste_funeraria_propia"):
        assert clave in esquema.ESQUEMAS, clave
    secciones = [s[0] for s in esquema.SECCIONES]
    for s in ("coche_funebre", "sepulturero", "tareas_cementerio", "carpinteria", "maderas_ataud", "pasos_carpinteria", "piezas_carpinteria", "funeraria_propia"):
        assert s in secciones, s


# ====================================================================== el coche fúnebre
def _al_volante(robot, **opciones):
    """Coges el coche fúnebre en la funeraria, como el jugador: el menú del sitio y su opción. Empieza el turno."""
    p = partida(robot, **opciones)
    l = p.lug("pb_funeraria")
    assert l is not None and FC.es_funeraria(l)
    _ir(p, l)
    menus_lugar.lugar(p, l)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and any(t.startswith("Coger el coche fúnebre") for t in _textos(m)), _textos(m)
    assert any(t.startswith("El taller de ataúdes") for t in _textos(m))
    elegir(robot, "Coger el coche fúnebre")
    assert robot.app.pila[-1] is p
    assert p.j.veh is not None and p.j.veh.modelo["id"] == "funebre"
    assert p.trabajo and p.trabajo["tipo"] == "funebre"
    return p, l


def _servicio_hasta_el_final(robot, p):
    """Lleva el servicio de ahora: recoger, la iglesia (esperando el funeral) y el cementerio."""
    s = p.sis.coche_funebre.s
    _ir(p, s["lugar"])
    robot.frames(3)
    assert s["fase"] == "llevar" and s["lugar"].id in CF.AJ.lista("iglesias")
    _ir(p, s["lugar"])
    robot.frames(3)
    assert s["fase"] == "misa"
    robot.frames(int(CF.AJ("misa_seg") * 30) + 10)
    assert s["fase"] == "llevar" and s["lugar"].id == "cementerio"
    return s


def test_la_j_en_el_coche_funebre_lleva_un_entierro_de_la_recogida_al_cementerio(robot):
    CF.AJ.n["misa_seg"] = 1
    _sin_sucesos()
    p, _ = _al_volante(robot)
    oidos = _sonidos(p)
    s = p.sis.coche_funebre.s
    assert s["fase"] == "recoger" and s["difunto"] and tr("recoge el ataúd") in p.trabajo["texto"]
    assert p.gps is not None
    s = _servicio_hasta_el_final(robot, p)
    assert "coche_funebre" in oidos and "campanas_misa" in oidos
    antes = p.j.dinero
    _ir(p, s["lugar"])
    robot.frames(3)
    assert "toque_difuntos" in oidos
    assert p.j.dinero >= antes + CF.AJ("paga") and p.trabajo["hechas"] == 1
    assert p.j.funeraria.coche["servicios"] == 1 and p.j.funeraria.coche["impecables"] == 1
    assert p.servicios_de("funebre") == 1                         # cuenta para el oficio, como los demás trabajos con vehículo
    assert p.sis.coche_funebre.s is not None and p.sis.coche_funebre.s["fase"] == "recoger"     # y viene el siguiente
    robot.tecla(pygame.K_j)
    assert not p.trabajo


def test_los_frenazos_el_claxon_los_golpes_y_la_prisa_bajan_la_paga(robot):
    CF.AJ.n["misa_seg"] = 1
    _sin_sucesos()
    p, _ = _al_volante(robot)
    s = p.sis.coche_funebre.s
    _ir(p, s["lugar"])
    robot.frames(3)
    assert s["fase"] == "llevar" and s["calma"] == 100
    robot.tecla(pygame.K_h)                                         # el claxon, con el ataúd dentro
    robot.frames(1)
    assert s["faltas"].get("claxon") == 1 and s["calma"] == 100 - CF.AJ("claxon_resta")
    v = p.j.veh
    v.vel = 15.0
    robot.frames(2, mantener=(pygame.K_SPACE,))                    # un frenazo con la barra espaciadora
    v.vel = 0.0
    robot.frames(1)
    assert s["faltas"].get("frenazo") == 1
    p.j.veh.salud -= 20                                             # un golpe
    robot.frames(1)
    assert s["faltas"].get("golpe") == 1
    p.j.veh.salud -= 5                                              # el mismo choque, un instante después: no cuenta dos veces
    robot.frames(1)
    assert s["faltas"].get("golpe") == 1
    x, y = v.x, v.y
    for _ in range(45):                                             # un segundo y medio por encima de la velocidad tranquila
        v.x, v.y, v.vel = x, y, CF.AJ("vel_calma") + 3
        robot.frames(1)
    v.x, v.y, v.vel = x, y, 0.0
    assert s["faltas"].get("rapido", 0) >= 1
    paga, calma = p.sis.coche_funebre.paga()
    restas = CF.AJ("claxon_resta") + CF.AJ("frenazo_resta") + CF.AJ("golpe_resta") + CF.AJ("rapido_resta")
    assert calma <= 100 - restas and paga < CF.AJ("paga")
    assert p.sis.coche_funebre.calma_txt(calma) != CF.AJ.frase("calma_impecable")


def test_exigente_pesa_mas_y_llegar_tarde_descuenta(robot):
    _sin_sucesos()
    p, _ = _al_volante(robot, coche_funebre="exigente")
    s = p.sis.coche_funebre.s
    _ir(p, s["lugar"])
    robot.frames(3)
    p.sis.coche_funebre.falta("claxon")
    assert s["calma"] == 100 - CF.AJ("claxon_resta") * CF.AJ("exigente_pct") / 100.0
    s["calma"] = 100.0
    s["plazo"] = 0.05
    robot.frames(3)
    assert s["tarde"] and tr("Vas con retraso").split("{")[0] in robot.dicho()
    paga, _ = p.sis.coche_funebre.paga()
    assert paga == int(round(CF.AJ("paga") * (1 - CF.AJ("tarde_pct") / 100.0)))


def test_un_familiar_pide_pasar_por_la_casa_y_deja_propina(robot):
    CF.AJ.n["misa_seg"] = 1
    CF.AJ.n["casa_seg"] = 1
    _sin_sucesos()
    CF.AJ.n["casa_pct"] = 100
    p, _ = _al_volante(robot)
    s = p.sis.coche_funebre.s
    _ir(p, s["lugar"])
    robot.frames(3)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and "casa" in m.titulo
    elegir(robot, "Sí, pasamos por su casa")
    assert s["fase"] == "casa"
    _ir(p, s["lugar"])
    robot.frames(50)
    assert s["propina"] == CF.AJ.entero("propina_casa") and s["fase"] == "llevar"
    assert s["lugar"].id in CF.AJ.lista("iglesias")


def test_una_calle_cortada_lleva_por_un_desvio(robot):
    _sin_sucesos()
    CF.AJ.n["obra_pct"] = 100
    p, _ = _al_volante(robot)
    oidos = _sonidos(p)
    s = p.sis.coche_funebre.s
    _ir(p, s["lugar"])
    robot.frames(3)
    assert s["fase"] == "desvio" and "lugar_obra" in oidos
    destino = s["volver"]
    _ir(p, s["lugar"])
    robot.frames(3)
    assert s["fase"] == "llevar" and s["lugar"] is destino


def test_un_entierro_en_otro_pueblo_de_la_comarca(robot):
    _sin_sucesos()
    CF.AJ.n["region_pct"] = 100
    p, _ = _al_volante(robot)
    s = p.sis.coche_funebre.s
    assert s["region"] and s["ruta"][0].mapa != p.mundo.id
    _ir(p, s["lugar"])
    robot.frames(3)
    assert p.mapas[s["ruta"][0].mapa].nombre in p.trabajo["texto"]
    s["calma"] = 100.0
    assert p.sis.coche_funebre.paga()[0] == CF.AJ("paga_region")


def test_con_la_opcion_en_no_el_coche_funebre_no_trabaja(robot):
    p = partida(robot, coche_funebre="no")
    l = p.lug("pb_funeraria")
    _ir(p, l)
    menus_lugar.lugar(p, l)
    assert not any(t.startswith("Coger el coche fúnebre") for t in _textos(robot.app.pila[-1]))
    al_juego(robot)
    v = p.crear_vehiculo("funebre", p.j.x, p.j.y, 0, None)
    v.cerrado = False
    p._subir(v, False, callar=True)
    robot.tecla(pygame.K_j)
    assert not p.trabajo and tr("apagado en Opciones") in robot.dicho()


# ====================================================================== el sepulturero
def _cementerio(robot, hora, **opciones):
    p = partida(robot, **opciones)
    l = p.lug("cementerio")
    p.reloj = hora * 60
    _ir(p, l)
    return p, l


def _jugar_escena(robot):
    """Pasa la escena con Intro y, en cada tarea, elige la respuesta que está bien. Devuelve (escena, partes elegidas)."""
    e = robot.app.pila[-1]
    assert isinstance(e, Escena)
    partes = []
    for _ in range(500):
        if e.acabado:
            return e, partes
        cima = robot.app.pila[-1]
        if isinstance(cima, Menu):
            partes.append(e.parte)
            t = next(x for x in SP._DATOS["tareas"] if x["nombre"] == e.parte)
            buena = next(x["t"] for x in t["opciones"] if x["nota"] == "bien")
            cima.i = next(k for k, o in enumerate(cima.opciones) if texto(o) == buena)
            robot.tecla(pygame.K_RETURN)
        else:
            robot.tecla(pygame.K_RETURN)
            robot.frames(2)
    raise AssertionError("la escena no acaba")


def test_el_turno_de_dia_cava_baja_cubre_y_cierra_la_verja(robot, monkeypatch):
    SP.AJ.n["entierro_pct"] = 100
    p, l = _cementerio(robot, 10)
    oidos = _sonidos(p)
    menus_lugar.lugar(p, l)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu)
    elegir(robot, "Trabajar de sepulturero: un turno de día")
    antes = p.j.dinero
    e, nombres = _jugar_escena(robot)
    assert e.acabado
    assert nombres[:4] == ["cavar la fosa", "bajar el ataúd", "cubrir la fosa", "dejar las flores"] and nombres[-1] == "cerrar la verja"
    for s in ("palada_mineral", "cabo_amarre", "tierra_pala", "flores_tumba", "cancela_prision"):
        assert s in oidos, s
    bien = len(nombres)
    assert p.j.dinero == antes + int(round(bien * SP.AJ("paga_bien")))      # todo bien hecho: la paga entera de cada tarea
    assert p.j.funeraria.sepulturero["turnos"] == 1 and p.j.funeraria.sepulturero["bien"] == 1
    menus_lugar.lugar(p, l)
    elegir(robot, "Trabajar de sepulturero: un turno de día")
    assert tr("Hoy ya has hecho tu turno").split("{")[0] in robot.dicho()


def test_todos_los_santos_hay_mas_trabajo_y_se_paga_mas(robot, monkeypatch):
    p, l = _cementerio(robot, 10)
    monkeypatch.setattr(p.sis.fiestas_mas, "es_hoy", lambda ident, dia=None: ident == "todos_santos")
    lista, entierro = p.sis.sepulturero.lista_del_turno(False)
    assert entierro and any(t["turno"] == "santos" for t in lista)
    cuenta = {"bien": 2, "regular": 0, "mal": 0, "noche": False, "santos": False}
    normal = p.sis.sepulturero.paga(cuenta)
    cuenta["santos"] = True
    assert p.sis.sepulturero.paga(cuenta) > normal


def test_de_noche_la_ronda_con_sus_sucesos_o_tranquila(robot):
    p, l = _cementerio(robot, 23)
    menus_lugar.lugar(p, l)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and any(t.startswith("Trabajar de sepulturero: el turno de noche") for t in _textos(m))
    lista, _ = p.sis.sepulturero.lista_del_turno(True)
    assert lista and all(t["turno"] == "noche" for t in lista)
    p.cfg["sepulturero_noche"] = "tranquila"
    for _ in range(10):
        lista, _ = p.sis.sepulturero.lista_del_turno(True)
        assert not any(t.get("suceso") for t in lista)
    oidos = _sonidos(p)
    dia = p.dia
    elegir(robot, "Trabajar de sepulturero: el turno de noche")
    e, _ = _jugar_escena(robot)
    assert e.acabado and "cementerio" in oidos and p.j.funeraria.sepulturero["noche"] == dia
    al_juego(robot)
    p.cfg["sepulturero_noche"] = "no"
    menus_lugar.lugar(p, l)
    assert not isinstance(robot.app.pila[-1], Menu) or not any("turno de noche" in t for t in _textos(robot.app.pila[-1]))


def test_sepulturera_y_sin_la_opcion_no_sale(robot):
    p, l = _cementerio(robot, 10)
    p.j.genero = "m"
    assert any(texto(o).startswith("Trabajar de sepulturera") for o in p.sis.sepulturero.opciones_cementerio(l))
    p.cfg["sepulturero"] = False
    assert p.sis.sepulturero.opciones_cementerio(l) == []


# ====================================================================== el taller de ataúdes
def _taller(robot, **opciones):
    p = partida(robot, dinero=50000, **opciones)
    l = p.lug("pb_funeraria")
    _ir(p, l)
    menus_lugar.lugar(p, l)
    elegir(robot, "El taller de ataúdes")
    assert robot.app.pila[-1].titulo == tr("El taller de ataúdes")
    return p, l


def _coger(robot, nombre):
    est = robot.app.pila[-1]
    assert isinstance(est, Estante), est
    elegir(robot, nombre, contiene=True)


def _hacer_pieza(robot, p, equivocarse=False):
    """Con la pieza empezada y la madera elegida: cada paso con su herramienta, como el jugador."""
    c = p.sis.carpinteria
    o = c.obra
    for k, x in enumerate(o.pasos()):
        elegir(robot, "La estantería de las herramientas")
        _coger(robot, x["herramienta_nombre"])
        if equivocarse and k == 0:
            elegir(robot, "Hacer el siguiente paso")
            otro = next(t for t in _textos(robot.app.pila[-1]) if t != x["nombre"])
            elegir(robot, otro)
            assert o.nota == 100 - CA.AJ("nota_mal_paso") and o.k == 0
        elegir(robot, "Hacer el siguiente paso")
        elegir(robot, x["nombre"])
    assert c.obra is None


def test_un_encargo_de_la_funeraria_paso_a_paso_con_sus_herramientas(robot):
    p, l = _taller(robot)
    oidos = _sonidos(p)
    elegir(robot, "Los encargos de hoy de la funeraria")
    enc = p.sis.carpinteria.encargos()[0]
    pz = CA.pieza(enc["pieza"])
    elegir(robot, pz["nombre"])
    madera = CA.madera(pz["maderas"][0])
    _coger(robot, madera["nombre"])
    assert p.sis.carpinteria.obra.madera is madera
    antes = p.j.dinero
    st = p.j.funeraria.carpinteria
    quedan = len(st["encargos"])
    _hacer_pieza(robot, p)
    assert p.j.dinero == antes + enc["paga"]                      # bien hecho y a tiempo: la paga entera
    assert st["hechos"] == 1 and st["buenos"] == 1 and len(st["encargos"]) == quedan - 1
    for x in pz["pasos"]:
        assert CA.paso(x)["sonido"] in oidos


def test_la_herramienta_o_el_paso_equivocados_salen_peor(robot):
    p, l = _taller(robot)
    elegir(robot, "Los encargos de hoy de la funeraria")
    enc = p.sis.carpinteria.encargos()[0]
    pz = CA.pieza(enc["pieza"])
    elegir(robot, pz["nombre"])
    mala = next(x for x in CA.maderas() if x["id"] not in pz["maderas"])
    _coger(robot, mala["nombre"])                                   # la madera que no pide el encargo
    o = p.sis.carpinteria.obra
    assert o.nota == 100 - CA.AJ("nota_madera")
    o.nota = 100.0
    primero = o.pasos()[0]
    otra = next(h for h, _, _ in CA.herramientas() if h != primero["herramienta"])
    elegir(robot, "La estantería de las herramientas")
    _coger(robot, CA.herramienta_nombre(otra))
    elegir(robot, "Hacer el siguiente paso")
    elegir(robot, primero["nombre"])
    assert o.nota == 100 - CA.AJ("nota_herramienta") and o.k == 0
    o.nota = 100.0
    _hacer_pieza(robot, p, equivocarse=True)


def test_tu_propio_taller_vende_a_la_comarca_y_hace_muebles(robot):
    p, l = _taller(robot)
    st = p.sis.carpinteria.st()
    assert not any(t.startswith("Por tu cuenta") for t in _textos(robot.app.pila[-1]))
    st["buenos"] = CA.AJ.entero("taller_buenos")
    robot.app.pila[-1].refrescar(False)
    elegir(robot, "Montar tu propio taller")
    assert st["taller"]
    elegir(robot, "Por tu cuenta")
    elegir(robot, "Mesa de comedor")
    dinero = p.j.dinero
    _coger(robot, "Roble")
    assert p.j.dinero == dinero - CA.madera("roble")["coste"]
    dinero = p.j.dinero
    _hacer_pieza(robot, p)
    mesa = CA.pieza("mesa")
    assert p.j.dinero == dinero + int(round(mesa["venta"] * CA.AJ("comarca_pct") / 100.0 * 1.25))
    assert st["vendidos"] == 1


def test_por_tu_cuenta_usas_tus_tablones_del_bosque(robot):
    """Con tablones de roble de tu parcela forestal (bosque.py), el montón lo dice y no pagas la madera."""
    p, l = _taller(robot)
    st = p.sis.carpinteria.st()
    st["buenos"], st["taller"] = CA.AJ.entero("taller_buenos"), True
    kg = CA.madera("roble")["kg"]
    p.j.bosque.tablones = {"roble": kg + 10.0}
    robot.app.pila[-1].refrescar(False)
    elegir(robot, "Por tu cuenta")
    elegir(robot, "Mesa de comedor")
    assert any("tus tablones" in x for x in _textos(robot.app.pila[-1]))
    dinero = p.j.dinero
    _coger(robot, "Roble")
    assert p.j.dinero == dinero and p.j.bosque.tablones == {"roble": 10.0} and "tus tablones de roble" in robot.dicho()
    assert p.sis.carpinteria.obra.madera["id"] == "roble"


# ====================================================================== tu propia funeraria
def _mia(robot, **opciones):
    p = partida(robot, dinero=200000, **opciones)
    l = p.lug("pb_funeraria")
    _ir(p, l)
    menus_lugar.lugar(p, l)
    elegir(robot, "Comprar el negocio")
    assert l.id in p.j.propiedades
    al_juego(robot)
    return p, l


def _menu_dueno(robot, p, l):
    menus_lugar.lugar(p, l)
    return robot.app.pila[-1]


def test_comprar_la_funeraria_llenar_el_almacen_y_las_familias_de_cada_dia(robot):
    p, l = _mia(robot)
    assert p.sis.negocios_mas.blanqueo(l) == 2.5                    # lava más cuando hace de tapadera (honrado.py)
    m = _menu_dueno(robot, p, l)
    textos = _textos(m)
    assert any(t.startswith("El almacén") for t in textos) and "Atender tú a una familia" in textos
    assert any(t.startswith("Lo que no sale en los libros") for t in textos)
    assert any(t.startswith("Comprar un coche fúnebre") for t in textos)
    elegir(robot, "El almacén")
    elegir(robot, "Comprar al proveedor ataúd sencillo")
    elegir(robot, "Comprar al proveedor ataúd sencillo")
    elegir(robot, "Comprar diez ramos")
    e = p.sis.funeraria_propia.estado(l)
    assert e["ataudes"]["sencillo"] == 2 and e["flores"] == 10
    FP.AJ.n["familias_min"] = FP.AJ.n["familias_max"] = 2
    banco = p.j.banco
    p.sis.funeraria_propia._al_dia(p.dia)
    assert e["ataudes"].get("sencillo", 0) == 0 and e["familias"] == 2
    assert p.j.banco > banco
    FP.AJ.n["familias_min"] = FP.AJ.n["familias_max"] = 1
    p.sis.funeraria_propia._al_dia(p.dia)                           # sin ataúdes, la familia se va a otra
    assert e["perdidas"] == 1


def test_atender_tu_a_una_familia(robot):
    p, l = _mia(robot)
    p.sis.funeraria_propia.almacenar(l, "sencillo", 2)
    p.sis.funeraria_propia.almacenar(l, "lujo", 1)
    _menu_dueno(robot, p, l)
    prestigio = p.j.ciudadania
    dinero = p.j.dinero
    elegir(robot, "Atender tú a una familia")
    assert isinstance(robot.app.pila[-1], Menu) and tr("Entra").split("{")[0] in robot.app.pila[-1].titulo
    elegir(robot, "Escucharles y aconsejar")
    assert p.j.dinero == dinero + CA.pieza("sencillo")["servicio"] and p.j.ciudadania > prestigio
    dinero = p.j.dinero
    elegir(robot, "Atender tú a una familia")
    elegir(robot, "Ofrecerles lo más caro")
    assert p.j.dinero == dinero + int(round(CA.pieza("lujo")["servicio"] * FP.AJ("caro_pct") / 100.0))
    elegir(robot, "Atender tú a una familia")
    assert tr("Hoy ya has atendido").split("{")[0] in robot.dicho()


def test_el_lado_turbio_paga_en_negro_y_la_policia_investiga(robot):
    p, l = _mia(robot)
    p.sis.funeraria_propia.almacenar(l, "lujo", 1)
    FP.AJ.n["turbio_pct"] = 100
    _menu_dueno(robot, p, l)
    elegir(robot, "Lo que no sale en los libros")
    elegir(robot, "Esperar a ver si llega")
    dinero, negro = p.j.dinero, p.hon()["negro"]
    elegir(robot, "Aceptar el encargo")
    assert p.j.dinero == dinero + FP.AJ.entero("turbio_paga") and p.hon()["negro"] >= negro + FP.AJ.entero("turbio_paga")
    assert p.j.funeraria.investigacion == FP.AJ("turbio_sube")
    assert p.sis.funeraria_propia.estado(l)["ataudes"]["lujo"] == 0
    FP.AJ.n["investigacion_pct"] = 100
    p.j.funeraria.investigacion = 100.0
    antecedentes = len(p.j.antecedentes)
    p.sis.funeraria_propia._al_dia(p.dia)
    assert p.sis.funeraria_propia.precintada(l) and p.j.puntos_busqueda > 0
    assert len(p.j.antecedentes) == antecedentes + 1 and p.j.funeraria.investigacion == 0
    p.j.funeraria.investigacion = 50.0
    dinero = p.j.dinero
    p.sis.funeraria_propia.callar()
    assert p.j.funeraria.investigacion == 50 - FP.AJ("callar_baja") and p.j.dinero == dinero - FP.AJ.entero("callar_precio")


def test_sin_las_opciones_es_un_negocio_como_los_demas(robot):
    p, l = _mia(robot, funeraria_turbia=False)
    textos = _textos(_menu_dueno(robot, p, l))
    assert any(t.startswith("El almacén") for t in textos) and not any(t.startswith("Lo que no sale") for t in textos)
    al_juego(robot)
    p.cfg["funeraria_negocio"] = False
    p.cfg["carpinteria_ataudes"] = False
    textos = _textos(_menu_dueno(robot, p, l))
    assert not any(t.startswith("El almacén") for t in textos) and not any(t.startswith("El taller de ataúdes") for t in textos)
