"""Tierra Mansa (issue 203): la comarca rural de serie (data/mods/tierra_mansa.json), la naturaleza (naturaleza.py: pasear,
observar animales para el cuaderno de campo, sentarse a escuchar y los sonidos sueltos de cada zona) y las casas por
encargo, llave en mano (casa_encargo.py, sobre el modo constructor). Se carga entera, pasa el revisor del editor, va de
serie, se llega desde Puerto Bravo por carretera, en tren y en autobús, solo se juega sin conexión sin cambiar la huella del
servidor, se monta a caballo, se trabaja en la cooperativa, y una parcela de campo se compra y acaba en una casa tuya con
una partida real, que se guarda y se carga."""
import json
import os
import sys

import pygame

from juego import config, constructor as C, casa_encargo as CE, enlinea, mundo as M, naturaleza as N, opciones_dep
from ayudas.menus import cambiar_opcion

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.join(RAIZ, "data", "mods", "tierra_mansa.json")


class _Azar:
    """Un azar fijo: con 0.0 siempre sale lo que se tira; con 0.99, casi nunca."""
    def __init__(self, v=0.0):
        self.v = v

    def random(self):
        return self.v

    def uniform(self, a, b):
        return (a + b) / 2.0

    def choice(self, xs):
        return xs[0]

    def choices(self, xs, weights=None):
        return [xs[0]]


def _mod():
    return json.load(open(MOD, encoding="utf-8"))


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    p.j.dinero = 1000000
    p.reloj = 10 * 60                                            # de día: las oficinas abiertas
    return p


def _ir(robot, p, lid):
    l = p.lugares[lid]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    robot.frames(3)
    return l


def _cerrar(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.pila.pop()


# ====================================================================== la comarca
def test_tierra_mansa_se_carga_con_sus_zonas_y_sus_sitios(robot):
    p = robot.nueva_partida()
    assert not [e for e in p.datos["errores_mods"] if "tierra_mansa" in e.lower() or "tierra mansa" in e.lower()]
    tm = p.mapas["tierra_mansa"]
    assert tm.nombre == "Tierra Mansa" and tm.tipo == "pueblo" and len(tm.barrios) == 6
    tipos = {l.tipo for l in tm.lugares.values()}
    for t in ("tienda", "taberna", "comida", "farmacia", "hospital", "comisaria", "taller", "hotel", "casa", "negocio", "armeria", "pesca", "coto",
              "tesoro", "carrera", "salida", "estacion", "tren"):
        assert t in tipos, t
    assert sum(1 for l in tm.lugares.values() if l.get("surtidor")) == 2                   # una gasolinera en Sauce Manso y otra en Pozo Seco
    entornos = {b["id"]: b.get("naturaleza") for b in tm.barrios}
    assert entornos == {"tm_sauce": None, "tm_llanos": "pradera", "tm_ribera": "ribera", "tm_espesura": "espesura", "tm_dunas": "desierto", "tm_pozo_seco": "desierto"}
    con_entorno = {l.get("naturaleza") for l in tm.lugares.values() if l.get("naturaleza")}
    assert con_entorno == {"pradera", "granja", "ribera", "espesura", "desierto"} and con_entorno <= set(N.ENTORNOS)
    assert all(l.get("agua") == "rio" for l in tm.lugares.values() if l.tipo == "pesca")
    assert any(pz["nombre"] == "un bagre de la Espesura" for pz in p.datos["peces"])
    assert {"liebre", "codorniz"} <= {x["id"] for x in p.datos["presas_caza"] if "tierra_mansa" in (x.get("mapas") or [])}
    tm_suc = next(m.get("sucesos") for m in p.datos["mapas"] if m["id"] == "tierra_mansa")      # un sitio tranquilo: solo los sucesos del campo
    clases = {s["id"]: s.get("clase") for s in p.datos["sucesos"]}
    assert tm_suc and all(clases.get(i) in ("animal", "auxilio") for i in tm_suc)


def test_el_mod_pasa_el_revisor_del_editor():
    from editor import modelo
    errores, _ = modelo.comprobar(modelo.Mod.desde_crudo(_mod()), modelo.Catalogo())
    errores = [e for e in errores if "otro mod" not in e and "ya existe" not in e and "duplic" not in e.lower()]
    assert not errores, errores


def test_va_de_serie():
    sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
    import comprobar_limpio
    assert "tierra_mansa.pbm" in comprobar_limpio.MODS_DE_SERIE
    assert 'copy /y "data\\mods\\tierra_mansa.json"' in open(os.path.join(RAIZ, "compilar.bat"), encoding="utf-8", errors="replace").read()
    assert "!data/mods/tierra_mansa.json" in open(os.path.join(RAIZ, ".gitignore"), encoding="utf-8").read()
    info = _mod()["info"]
    assert info["sin_conexion"] is True and info["formato"] == 2


# ====================================================================== cómo se llega
def test_se_llega_desde_puerto_bravo_por_carretera_tren_y_autobus(robot):
    p = robot.nueva_partida()
    ida = p.lugares["pb_salida_tierra_mansa"]
    assert ida.mapa == "puerto_bravo" and ida.get("a_mapa") == "tierra_mansa" and ida.get("a_lugar") == "tm_salida"
    vuelta = p.lugares["tm_salida"]
    assert vuelta.get("a_mapa") == "puerto_bravo" and vuelta.get("a_lugar") == "pb_salida_tierra_mansa"
    assert p.saltos_por_tierra("puerto_bravo", "tierra_mansa") == 1
    assert p.km_por_tierra("puerto_bravo")["tierra_mansa"] == 40
    assert p.conexion_hacia("tierra_mansa") is not None
    assert any(any(pa.get("mapa") == "tierra_mansa" for pa in lt.get("paradas", [])) for lt in p.datos["lineas_tren"])
    assert any(c.get("a") == "tierra_mansa" and c.get("de") == "puerto_bravo" for c in p.datos["carreteras"])
    _ir(robot, p, "tm_salida")
    assert p.mundo.id == "tierra_mansa" and p.j.mapa == "tierra_mansa"
    robot.frames(30)
    assert p.conexion_hacia("puerto_bravo") is not None


def test_solo_sin_conexion_y_la_huella_del_servidor_no_cambia(robot):
    d = M.cargar_datos(traducir=False)
    assert "tierra_mansa" in M.solo_sin_conexion(d, "mapas") and "pb_salida_tierra_mansa" in M.solo_sin_conexion(d, "lugares")
    huella = json.load(open(os.path.join(RAIZ, "servidor", "mundo.json"), encoding="utf-8"))["huella"]
    assert enlinea.huella_datos(d) == huella
    assert not [m for m in d["misiones"] if m["id"].startswith("tm0") and m["id"] not in M.solo_sin_conexion(d, "misiones")]
    p = robot.nueva_partida()
    p.en_servidor = True
    try:
        assert not p.mapa_jugable("tierra_mansa")
    finally:
        p.en_servidor = False
    assert p.mapa_jugable("tierra_mansa")


# ====================================================================== la naturaleza
def test_las_opciones_de_la_naturaleza_y_del_encargo(robot):
    for k, serie, valores in (("naturaleza_sonidos", "normales", ["normales", "pocos", "muchos", "no"]),
                              ("naturaleza_avistamientos", "normales", ["normales", "faciles", "dificiles"])):
        assert config.POR_DEFECTO[k] == serie and config.OPCIONES[k] == valores and k in opciones_dep.FOTO
    for k in ("naturaleza", "casas_encargo"):
        assert config.POR_DEFECTO[k] is True and k in opciones_dep.FOTO
    assert cambiar_opcion(robot, "naturaleza_sonidos").seccion == "Vida, reputación y consecuencias"
    assert cambiar_opcion(robot, "casas_encargo").seccion == "Modo constructor: construir lo tuyo"


def test_pasear_observar_y_escuchar_en_un_sitio_de_naturaleza(robot):
    p = _partida(robot)
    l = _ir(robot, p, "tm_soto")
    from juego import menus_juego
    menus_juego.lugar(p, l)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any(t.startswith("Pasear un rato por la ribera") for t in textos) and "Observar animales" in textos and "Sentarte a escuchar" in textos
    assert any(t.startswith("Tu cuaderno de campo") for t in textos)
    _cerrar(robot)
    nat = p.sis.naturaleza
    hora = p.reloj
    t = nat.pasear(l)
    assert t and p.reloj != hora and nat.st().paseos == 1
    p.reloj = 10 * 60
    assert N.de_noche(p) is False
    t = nat.observar(l, azar=_Azar(0.0))                         # con suerte: el primero de los que se ven aquí de día
    visto = nat.posibles("ribera")[0]
    assert visto["nombre"] in t and nat.st().vistos == {visto["id"]: 1} and "cuaderno de campo" in t
    assert nat.vistos() == 1 and "1 de" in nat.cuaderno_txt()
    t = nat.observar(l, azar=_Azar(0.0))
    assert nat.st().vistos[visto["id"]] == 2 and "2 veces" in t
    assert nat.observar(l, azar=_Azar(0.999)) and nat.st().vistos[visto["id"]] == 2      # sin suerte: no se ve nada
    assert nat.escuchar(l)
    # de noche salen otros: la lechuza en la ribera, y no la garza
    p.reloj = 23 * 60
    noche = {a["id"] for a in nat.posibles("ribera")}
    assert "lechuza" in noche and "garza" not in noche
    # con la opción apagada no sale nada de esto
    p.cfg["naturaleza"] = False
    assert nat.opciones_lugar(l) == [] and not nat.es_sitio(l)


def test_el_cuaderno_de_campo_se_completa_y_se_guarda(robot):
    p = _partida(robot)
    nat = p.sis.naturaleza
    for a in N.ANIMALES:
        nat.apuntar(a)
    assert nat.vistos() == len(N.ANIMALES) and nat.st().completo
    d = json.loads(json.dumps(p.a_dict(), default=str))
    assert d["jugador"]["nat_vistos"] and d["jugador"]["nat_completo"] is True
    d["jugador"].pop("nat_vistos")                               # una partida de antes, sin el cuaderno
    d["jugador"].pop("nat_primero")
    d["jugador"].pop("nat_completo")
    d["jugador"].pop("nat_paseos")
    p.j.naturaleza.vistos = {}
    p.j.naturaleza.completo = False
    p.cargar_dict(d)
    assert p.j.naturaleza.vistos == {} and nat.vistos() == 0


def test_los_sonidos_sueltos_de_cada_zona(robot):
    p = _partida(robot)
    _ir(robot, p, "tm_sendero")
    nat = p.sis.naturaleza
    assert nat.entorno_aqui()["id"] == "espesura"
    oidos = []
    real = p.son

    def son(nombre, xy=None, **kw):
        oidos.append((nombre, xy, kw.get("cat")))
        return real(nombre, xy, **kw)
    p.son = son
    try:
        nat._al_tiempo(minutos=1, dt=10000.0)
        assert oidos and oidos[-1][0] in N.entorno("espesura")["sonidos"] + N.entorno("espesura")["sonidos_noche"] and oidos[-1][1] is not None
        oidos.clear()
        p.cfg["naturaleza_sonidos"] = "no"
        nat._al_tiempo(minutos=1, dt=10000.0)
        assert not oidos
        p.cfg["naturaleza_sonidos"] = "normales"
        _ir(robot, p, "tm_colmado")                              # en el pueblo no hay entorno: solo el ambiente de siempre
        assert nat.entorno_aqui() is None
        oidos.clear()                                            # lo que suena al llegar (el ambiente del pueblo) no cuenta
        nat._al_tiempo(minutos=1, dt=10000.0)
        assert not oidos
    finally:
        p.son = real


def test_montar_a_caballo_en_la_cuadra_y_por_los_caminos(robot):
    p = _partida(robot)
    from juego import menus_juego
    l = _ir(robot, p, "tm_cuadra")
    menus_juego.lugar(p, l)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any(t.startswith("Una clase de equitación") for t in textos) and any(t.startswith("Comprar un caballo") for t in textos)
    _cerrar(robot)
    p.j.deportes.equitacion = 3
    assert "Ya tienes caballo" in p.sis.deportes.comprar_caballo("Brisa")
    camino = _ir(robot, p, "tm_camino_herradura")
    textos = [o.texto for o in p.sis.deportes.opciones_lugar(camino)]
    assert any(t.startswith("Montar a Brisa") for t in textos)


def test_trabajar_en_la_cooperativa_de_tierra_mansa(robot):
    p = _partida(robot)
    from juego import trabajos_mundo
    campo = trabajos_mundo.campo_de(p.lugares["tm_cooperativa"])
    assert campo is not None and campo["id"] == "tierra_mansa"
    faenas = [f["id"] for f, _ in p.faenas_hoy(campo)]
    assert "tm_heno" in faenas
    otro = trabajos_mundo.campo_de(p.lugares["vs_cooperativa"])
    assert "tm_heno" not in [f["id"] for f, _ in p.faenas_hoy(otro)]           # sus faenas son solo de esta cooperativa


# ====================================================================== parcelas y casa por encargo
def test_las_oficinas_y_las_parcelas_estan_en_tierra_mansa(robot):
    p = _partida(robot)
    C.colocar(p, forzar=True)
    for lid in ("cons_urbanismo_tm", "cons_inmo_tm", "cons_par_tm_llano", "cons_par_tm_claro", "cons_par_tm_pozo"):
        assert p.lugares[lid].mapa == "tierra_mansa" and lid in p.mapas["tierra_mansa"].lugares, lid
    inmo = p.lugares["cons_inmo_tm"]
    assert {x["id"] for x in C.parcelas_de_oficina(p, inmo)} == {"par_tm_llano", "par_tm_loma", "par_tm_remanso"}
    casas = {k["id"] for k, _ in CE.casas_para(p, C.parcela("par_tm_llano"))}
    assert {"casa_campo", "cortijo", "casa_sencilla"} <= casas
    assert "cortijo" not in {k["id"] for k, _ in CE.casas_para(p, C.parcela("par_tm_pozo"))}      # no cabe ni es su zona


def test_la_oficina_ofrece_la_casa_llave_en_mano(robot):
    p = _partida(robot)
    C.colocar(p, forzar=True)
    from juego import menus_constructor as MC
    l = _ir(robot, p, "cons_inmo_tm")
    MC.menu_oficina(p, l)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert "Encargar una casa llave en mano" in textos
    _cerrar(robot)
    p.cfg["casas_encargo"] = False
    MC.menu_oficina(p, l)
    assert "Encargar una casa llave en mano" not in [o.texto for o in robot.app.pila[-1].opciones]
    _cerrar(robot)


def test_comprar_una_parcela_de_campo_y_encargar_la_casa_hasta_vivir_en_ella(robot):
    p = _partida(robot)
    C.colocar(p, forzar=True)
    _ir(robot, p, "cons_inmo_tm")
    par = C.parcela("par_tm_llano")
    k = CE.encargo("casa_campo")
    plano = dict((x["id"], pl) for x, pl in CE.casas_para(p, par))["casa_campo"]
    coste = CE.presupuesto(p, par, k, plano)
    assert coste["parcela"] == C.precio_parcela(p, par) and coste["total"] == coste["parcela"] + coste["permiso"] + coste["obra"] + coste["gestion"]
    # sin dinero bastante encima no se firma nada ni se cobra nada
    p.j.dinero = 10
    assert not CE.encargar(p, "par_tm_llano", "casa_campo")
    assert C.proyecto(p, "par_tm_llano") is None and p.j.dinero == 10
    p.j.dinero = coste["total"] + 500
    assert CE.encargar(p, "par_tm_llano", "casa_campo")
    assert p.j.dinero == 500
    pr = C.proyecto(p, "par_tm_llano")
    assert pr["modo"] == "compra" and pr["encargo"] == "casa_campo" and C.licencia_valida(pr) and pr["obra"]["constructora"] == "media"
    assert pr["obra"]["dias"] == coste["dias"]
    # la constructora avisa de cómo va, y a los días están las llaves
    dichos = []
    for _ in range(80):
        if not C.proyecto(p, "par_tm_llano").get("obra"):
            break
        p.dia += 1
        robot.dicho()
        p.sis.casa_encargo._al_dia(p.dia)
        dichos.append(robot.dicho())
        C.dia(p, _Azar(0.99))
    pr = C.proyecto(p, "par_tm_llano")
    assert pr["hecho"] and pr["hecho"]["legal"] and not pr["obra"]
    assert any("constructora" in t and "por ciento" in t for t in dichos), dichos[:5]
    lid = C.lid_de("par_tm_llano")
    casa = p.lugares[lid]
    assert casa.tipo == "casa" and casa.mapa == "tierra_mansa" and lid in p.j.propiedades and lid in p.mapas["tierra_mansa"].lugares
    # es tuya como cualquier casa: en su menú se guarda la partida
    _ir(robot, p, lid)
    from juego import menus_juego
    menus_juego.lugar(p, casa)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert "Guardar la partida" in textos, textos
    _cerrar(robot)
    # y sigue ahí al guardar y cargar
    d = json.loads(json.dumps(p.a_dict(), default=str))
    C.limpiar_mapas(p.mapas)
    p.lugares.pop(lid, None)
    p.cargar_dict(d)
    assert lid in p.lugares and p.lugares[lid].tipo == "casa" and lid in p.j.propiedades


def test_encargar_en_una_parcela_tuya_vacia_y_no_en_una_con_obra(robot):
    p = _partida(robot)
    C.colocar(p, forzar=True)
    assert C.comprar_parcela(p, "par_tm_remanso")
    par = C.parcela("par_tm_remanso")
    k = CE.encargo("casa_campo")
    plano = dict((x["id"], pl) for x, pl in CE.casas_para(p, par))["casa_campo"]
    assert CE.presupuesto(p, par, k, plano)["parcela"] == 0             # ya es tuya: no se vuelve a pagar
    assert CE.encargar(p, "par_tm_remanso", "casa_campo")
    assert not CE.libre_para_encargo(p, par)
    robot.dicho()
    assert not CE.encargar(p, "par_tm_remanso", "casa_sencilla")
    assert "ya hay algo construido o en obras" in robot.dicho()
