"""Golpes, oficios y encargos (1.8.3): preparar el golpe escuchando, disfraces y uniformes, duelos a navaja, la grabación por
capas y el detective privado, los sitios abandonados, el fraude al seguro, los recados de los vecinos, los rituales del
oficio, las asignaturas sueltas y las carreras ilegales. Cada una con su opción, en los datos y en el editor, igual para
protagonistas hombres y mujeres, y apagada en un servidor."""
import json
import os
import random

import pygame

from juego import config, golpes_comun as C, opciones_dep as dep
from juego import reconocimiento as REC, disfraces as DIS, duelos as DUE, grabaciones as GRA, sitios_abandonados as SIT
from juego import fraude_seguro as FS, recados as RCD, rituales as RIT, asignaturas as ASI, carreras_ilegales as CI, golpes_oficios as GO
from juego import mundo as M, genero, catalogo_sonidos as CAT
from ayudas.menus import cambiar_opciones


def _partida(robot, genero_="h", **opciones):
    p = robot.nueva_partida(genero=genero_)
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.objetos = []
    p.t_poblar = 1e9
    return p


def _cerrar(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.pila.pop()


class _Ev:
    def __init__(self, key):
        self.key = key


def _ir(p, x, y):
    p.j.x, p.j.y = float(x), float(y)


def _lugar(p, tipo):
    return next(l for l in p.lugares.values() if l.tipo == tipo and l.mapa == p.mundo.id)


# ====================================================================== las opciones
OPCIONES = (("golpe_reconocimiento", "no", ["no", "si"]), ("disfraces", "normal", ["normal", "suave", "atentos", "no"]),
            ("duelos_navaja", "normal", ["normal", "facil", "dificil", "no"]), ("fraude_seguro", "normal", ["normal", "suave", "realista", "no"]),
            ("recados_vecinos", "normal", ["normal", "a_menudo", "poco", "nunca"]), ("rituales_oficio", "normal", ["normal", "a_menudo", "poco", "nunca"]),
            ("carreras_ilegales", "normal", ["normal", "muchas", "pocas", "nunca"]), ("carreras_riesgo", "normal", ["normal", "mucha", "poca"]))
SI_NO = (("oficio_detective", True), ("sitios_abandonados", True), ("asignaturas_sueltas", True))


def test_las_opciones_nuevas(robot):
    for k, v, ops in OPCIONES:
        assert config.POR_DEFECTO[k] == v and config.OPCIONES[k] == ops and k in dep.FOTO, k
    for k, v in SI_NO:
        assert config.POR_DEFECTO[k] is v and k in dep.FOTO, k
    hechos = cambiar_opciones(robot, [k for k, _v, _o in OPCIONES] + [k for k, _v in SI_NO])
    for k, v, ops in OPCIONES:
        assert hechos[k].despues == ops[1] and hechos[k].seccion == "Golpes, oficios y encargos", k
    for k, v in SI_NO:
        assert hechos[k].despues is (not v) and hechos[k].seccion == "Golpes, oficios y encargos", k


def test_cada_opcion_con_su_ayuda_para_cada_valor():
    """La ayuda F1 dice cada valor, el de serie y qué pasa en un servidor."""
    hechas = {}

    def lista_p(clave, nombre, propios, ayuda_=None, muestra=None, depende=None):
        hechas[clave] = (propios, ayuda_)

    def si_no(clave, nombre, ayuda_=None, al_cambiar=None, depende=None):
        hechas[clave] = ({True: "sí", False: "no"}, ayuda_)
    GO.opciones(lista_p, si_no, dep.Depende)
    assert set(hechas) == {k for k, _v, _o in OPCIONES} | {k for k, _v in SI_NO} | {"joyeria", "joyeria_seguridad", "joyeria_investigacion", "furgon_blindado"}      # y las de la joyería (joyeria.py) y el furgón blindado (furgon_blindado.py)
    for k, (propios, ayuda) in hechas.items():
        assert "de serie" in ayuda and "servidor" in ayuda, k
        if k in config.OPCIONES:
            assert set(propios) == set(config.OPCIONES[k]), k


def test_en_un_servidor_no_hay_nada(robot):
    p = _partida(robot)
    p.en_servidor = True
    try:
        for m in (REC, DIS, DUE, GRA, SIT, FS, RCD, RIT, ASI, CI):
            if m is REC:
                p.cfg["golpe_reconocimiento"] = "si"
            assert not m.activo(p), m.__name__
        assert GO.opciones_lugar(p, _lugar(p, "taberna")) == []
        assert not p.asig_tiene("derecho") and p.asig_factor_multas() == 1.0
    finally:
        p.en_servidor = False


# ====================================================================== los datos y el editor
def test_los_datos_y_el_editor():
    from editor.esquema import ESQUEMAS, SECCIONES
    d = json.load(open(os.path.join("data", "datos", "golpes_oficios.json"), encoding="utf-8"))
    assert set(d) == set(M.SECCIONES_GOLPES_OFICIOS)
    claves = {x[0] for x in SECCIONES}
    for s in M.SECCIONES_GOLPES_OFICIOS:
        assert s in claves, s
    for k in ("ajuste_reconocimiento_golpe", "plan_golpe", "uniforme", "grabacion_capas", "evento_grabacion", "sitio_abandonado", "fase_sitio",
              "encargo_recado", "ritual_oficio", "asignatura_suelta", "piloto_ilegal"):
        for cp in ESQUEMAS[k]["campos"]:
            assert cp.get("e"), (k, cp["k"])
            if cp["t"] in ("entero", "decimal"):
                assert "minimo" in cp and "maximo" in cp, (k, cp["k"])
    datos = M.cargar_datos()
    GO.configurar(datos)
    assert len(REC.PLANES) >= 6 and any(x["id"] == "fuerza" for x in REC.PLANES)
    assert len(DIS.UNIFORMES) >= 5 and len(GRA.GRABACIONES) >= 4 and len(GRA.CASOS) >= 4
    assert len(SIT.SITIOS) >= 3 and len(RCD.RECADOS) >= 4 and len(RIT.RITUALES) >= 3 and len(ASI.ASIGNATURAS) >= 5 and len(CI.PILOTOS) >= 4
    assert {a["efecto"] for a in ASI.ASIGNATURAS} == set(ASI.EFECTOS)
    for s in SIT.SITIOS:
        assert s["lugar"] in datos_lugares(datos), s["id"]
        for f in s["fases"]:
            for k in C.pares(f["pide"]):
                assert SIT.material(k), (s["id"], k)
    for c in GRA.CASOS:
        assert GRA.grabacion(c["grabacion"]), c["id"]


def datos_lugares(datos):
    return {l["id"] for l in datos["ciudad"]["lugares"]}


def test_hombres_y_mujeres():
    """Rivales, pilotos, casos y vecinos de los dos sexos, y las frases con marca se dicen según tu protagonista."""
    datos = M.cargar_datos()
    GO.configurar(datos)
    for lista in (DUE.RIVALES, CI.PILOTOS, GRA.CASOS):
        assert {x.get("genero") for x in lista} >= {"h", "m"}
    assert {RCD.vecino_de(v)["genero"] for v in RCD.AJ.lista("vecinos")} == {"h", "m"}
    plan = next(x for x in REC.PLANES if x.get("uniforme"))
    assert genero.resolver(plan["nombre"], "m").startswith("Disfrazada") and genero.resolver(plan["nombre"], "h").startswith("Disfrazado")
    assert "primera" in genero.resolver(CI.PUESTOS[0], "m")


def test_los_sonidos_nuevos():
    nuevos = [s for s, _n, _d in CAT.SONIDOS["golpes_oficios"]]
    assert len(nuevos) == 26                                # con los tres del furgón blindado (furgon_blindado.py) y el público del ring clandestino (1.8.9)
    for s in nuevos:
        assert os.path.isfile(os.path.join("data", "sonidos", "por_defecto", s + ".flac")), s
        assert CAT.describir(s), s
    usados = set()
    for f in ("reconocimiento", "disfraces", "duelos", "grabaciones", "sitios_abandonados", "fraude_seguro", "recados", "rituales", "asignaturas", "carreras_ilegales"):
        usados |= set(__import__("re").findall(r'"(go_[a-z_]+)"', open(os.path.join("juego", f + ".py"), encoding="utf-8").read()))
    assert usados <= set(nuevos), usados - set(nuevos)


# ====================================================================== preparar el golpe escuchando
def test_reconocimiento_graba_y_abre_planes(robot):
    p = _partida(robot, golpe_reconocimiento="si")
    banco = _lugar(p, "banco")
    assert REC.objetivo_de(banco) is not None
    assert [x["id"] for x in p.rec_planes(banco)] == ["fuerza"]          # sin reconocimiento, solo por la fuerza
    _cerrar(robot)
    _ir(p, banco.x, banco.y)
    p.rec_empezar(banco)
    p.actualizar_reconocimiento(0.1)
    puntos = C.objetos(p, "punto_golpe")
    assert len(puntos) == len(REC.puntos_de(banco))
    for o in list(puntos):
        _ir(p, o.x, o.y)
        p.actualizar_reconocimiento(0.1)
    assert set(p.rec_grabado(banco)) == {x["id"] for x in REC.puntos_de(banco)}
    planes = {x["id"] for x in p.rec_planes(banco)}
    assert {"fuerza", "angulo_muerto", "puerta_servicio", "cambio_turno", "cortar_luz"} <= planes
    g = {"alarma_antes": 5.0, "heroe": 3.0}
    random.seed(1)
    p.rec_aplicar(g, {"entrada": "cortar_luz"})
    assert g["rec_seg"] == 15
    p.cfg["golpe_reconocimiento"] = "no"
    g = {"alarma_antes": 5.0, "heroe": 3.0}
    p.rec_aplicar(g, {"entrada": "cortar_luz"})
    assert g["rec_seg"] == 0 and g["alarma_antes"] == 5.0
    assert REC.opciones_preparar(p, banco, {}, None) == []


# ====================================================================== disfraces
def test_uniforme_puerta_de_servicio_y_sospecha(robot):
    p = _partida(robot)
    p.dis_dar("repartidor")
    p.dis_poner("repartidor")
    tienda = _lugar(p, "tienda")
    assert p.dis_vale_en(tienda) and not p.dis_vale_en(_lugar(p, "banco"))
    _cerrar(robot)
    _ir(p, tienda.x, tienda.y)
    p.actualizar_disfraces(0.1)
    assert C.objetos(p, "puerta_servicio")
    p._dis_vigilante = lambda l: p.pos()                               # te mira todo el rato
    for _ in range(200):
        p.actualizar_disfraces(0.1)
        if p.dis()["vetos"]:
            break
    assert tienda.id in p.dis()["vetos"] and p.j.puntos_busqueda > 0 and not p.dis_vale_en(tienda)


def test_suave_y_atentos(robot):
    p = _partida(robot)
    p.cfg["disfraces"] = "suave"
    suave = p._dis_factor()
    p.cfg["disfraces"] = "atentos"
    assert suave < 1.0 < p._dis_factor()
    p.cfg["disfraces"] = "no"
    p.dis_dar("repartidor")
    p.dis()["puesto"] = "repartidor"
    assert p.dis_puesto() is None


# ====================================================================== duelos a navaja
def test_duelo_parar_y_atacar(robot):
    p = _partida(robot)
    fin = []
    pant = DUE.PantallaDuelo(p, {"nombre": "Rufino", "genero": "h", "nivel": 0}, fin.append, rng=random.Random(3))
    robot.app.abrir(pant)
    for _ in range(40):
        if pant.acabado:
            break
        while pant.fase == "espera":
            pant.actualizar(0.2)
        lado = {"I": pygame.K_LEFT, "D": pygame.K_RIGHT, "A": pygame.K_UP}[pant.lado]
        pant.tecla(_Ev(lado))                                           # paras
        if pant.fase == "ataque":
            lado = {"I": pygame.K_LEFT, "D": pygame.K_RIGHT, "A": pygame.K_UP}[pant.lado]
            pant.tecla(_Ev(lado))                                       # y atacas por el hueco
    assert fin == [True]


def test_duelo_se_resuelve_solo_salvo_con_apuesta(robot):
    from juego import accesibilidad
    p = _partida(robot)
    accesibilidad._cfg(p)["reflejos_solos"] = True
    try:
        fin = []
        assert DUE.empezar(p, DUE.RIVALES[0], fin.append) is None and len(fin) == 1
        pant = DUE.empezar(p, DUE.RIVALES[0], fin.append, apuesta=True)
        assert pant is not None
    finally:
        accesibilidad._cfg(p)["reflejos_solos"] = False


def test_retos_en_los_bares(robot):
    p = _partida(robot)
    taberna = _lugar(p, "taberna")
    assert DUE.opciones_lugar(p, taberna)
    p.cfg["duelos_navaja"] = "no"
    assert DUE.opciones_lugar(p, taberna) == []


# ====================================================================== grabaciones y detective
def test_grabacion_por_capas_y_pistas(robot):
    p = _partida(robot)
    g = GRA.grabacion("quiosco")
    fin = []
    pant = GRA.PantallaGrabacion(p, g, fin.append)
    robot.app.abrir(pant)
    pant.tecla(_Ev(pygame.K_DOWN))                                      # aislar la primera capa: voces
    assert GRA.CAPAS[pant.capa - 1] == "voces"
    while pant.t < 9.5:
        pant.actualizar(0.25)
    pant.tecla(_Ev(pygame.K_RETURN))                                    # la matrícula, en voz baja, solo con las voces aisladas
    assert len(pant.pistas) == 1
    pant.tecla(_Ev(pygame.K_LEFT))
    assert pant.t < 9.5
    pant.tecla(_Ev(pygame.K_ESCAPE))
    assert fin == [pant.pistas]


def test_sin_aislar_no_se_entiende_lo_que_se_susurra(robot):
    p = _partida(robot)
    pant = GRA.PantallaGrabacion(p, GRA.grabacion("quiosco"), lambda x: None)
    robot.app.abrir(pant)
    while pant.t < 9.5:
        pant.actualizar(0.25)
    pant.tecla(_Ev(pygame.K_RETURN))
    assert pant.pistas == []


# ====================================================================== sitios abandonados
def test_recuperar_un_sitio(robot):
    p = _partida(robot)
    s = SIT.SITIOS[0]
    l = p.lug(s["lugar"])
    _cerrar(robot)
    _ir(p, l.x, l.y)
    p.sit(s["id"])["empezado"] = True
    p.actualizar_sitios(0.1)
    assert C.objetos(p, "sitio") and p.sit_etapa(s) == "limpiar"
    for _ in range(30):
        esc = C.objetos(p, "escombro", sitio=s["id"])
        if not esc:
            p.actualizar_sitios(0.1)
            esc = C.objetos(p, "escombro", sitio=s["id"])
            if not esc:
                break
        p.sit_escombro(esc[0])
    assert p.sit_etapa(s) == "fase"
    mats = C.estado(p, "sitios", materiales={}).setdefault("materiales", {})
    for f in s["fases"]:
        for k, n in C.pares(f["pide"]).items():
            mats[s["id"] + ":" + k] = int(n)
        p.sit_entregar(s)
    assert p.sit_etapa(s) == "abierto" and p.sit_sonido(s) == s["sonido_abierto"]
    p.dia_sitios()
    assert p.sit(s["id"])["caja"] > 0


# ====================================================================== fraude al seguro
class _Coche:
    def __init__(self, vel):
        self.vel, self.x, self.y, self.modelo, self.nombre, self.ia = vel, 0.0, 0.0, "turismo", "Un turismo", None


def test_fraude_al_seguro(robot):
    p = _partida(robot, fraude_seguro="suave")
    assert not p.fs_atropello(_Coche(8))                                # si no buscas tu caída, es un atropello de los de siempre
    p.fs_empezar()
    antes = p.j.dinero
    FS.AJ.n["pillado_pct"], FS.AJ.n["sospecha_pct"] = 0, 0
    try:
        assert p.fs_atropello(_Coche(8))
    finally:
        FS.AJ.n["pillado_pct"], FS.AJ.n["sospecha_pct"] = FS.AJ._n["pillado_pct"], FS.AJ._n["sospecha_pct"]
    assert p.j.dinero > antes and p.fs()["veces"] == 1 and not p.fs_buscando()
    assert p.fs_nota(FS.AJ("vel_min") - 1) == 0
    assert p.fs_nota(FS.AJ("vel_buena")) >= 9


def test_fraude_pillado(robot):
    p = _partida(robot)
    p.fs_empezar()
    FS.AJ.n["pillado_pct"] = 100
    try:
        antes = p.j.dinero
        assert p.fs_atropello(_Coche(8))
    finally:
        FS.AJ.n["pillado_pct"] = FS.AJ._n["pillado_pct"]
    assert p.j.dinero == antes and p.j.puntos_busqueda > 0


# ====================================================================== recados
def test_un_recado_de_cajas(robot):
    p = _partida(robot)
    RCD.AJ.n["prob"] = 100
    try:
        p.dia_recados()
    finally:
        RCD.AJ.n["prob"] = RCD.AJ._n["prob"]
    of = p.rcd()["ofertas"][0]
    of["id"] = "mudanza"
    _cerrar(robot)
    p.rcd_aceptar(of)
    a = p.rcd()["actual"]
    l = p.lug(a["lugar"])
    _ir(p, l.x, l.y)
    p.actualizar_recados(0.1)
    cajas = C.objetos(p, "recado")
    assert len(cajas) == 4
    antes = p.j.dinero
    for o in cajas:
        p.go_recoger(o)
    assert p.rcd()["actual"] is None and p.j.dinero > antes and p.rcd()["hechos"] == 1
    p.cfg["recados_vecinos"] = "nunca"
    p.rcd()["ofertas"] = []
    p.dia_recados()
    assert p.rcd()["ofertas"] == []


# ====================================================================== rituales y juegos de oído
def test_ritual_tras_un_turno(robot):
    p = _partida(robot, rituales_oficio="a_menudo")
    RIT.AJ.n["prob"] = 100
    try:
        p.rit_tras_turno("jornada:marinero")
    finally:
        RIT.AJ.n["prob"] = RIT.AJ._n["prob"]
    assert p.rit()["pendiente"]
    _cerrar(robot)
    p.actualizar_rituales()
    assert "móvil" in robot.dicho()
    from juego.menus import Opcion
    ops = RIT.opciones_movil(p, Opcion)
    assert len(ops) == 1
    p.cfg["rituales_oficio"] = "nunca"
    assert RIT.opciones_movil(p, Opcion) == []


def test_juego_de_oido_senal(robot):
    p = _partida(robot)
    fin = []
    pant = RIT.PantallaOido(p, "Prueba", "senal", lambda g, n: fin.append(g), rng=random.Random(2))
    robot.app.abrir(pant)
    for _ in range(400):
        if pant.acabado:
            break
        pant.actualizar(0.05)
        if pant.fase == "senal":
            pant.tecla(_Ev(pygame.K_RETURN))
    assert fin == [True]


def test_juego_de_oido_serie(robot):
    p = _partida(robot)
    fin = []
    pant = RIT.PantallaOido(p, "Prueba", "orden", lambda g, n: fin.append(g), objetivo=2, rng=random.Random(4))
    robot.app.abrir(pant)
    for _ in range(600):
        if pant.acabado:
            break
        pant.actualizar(0.1)
        if pant.fase == "repetir":
            pant.tecla(_Ev(RIT.PantallaOido.FLECHAS[pant.serie[pant.pos]]))
    assert fin == [True]


# ====================================================================== asignaturas sueltas
def test_asignaturas_que_abren_algo(robot):
    p = _partida(robot)
    assert p.asig_factor_multas() == 1.0
    der = next(a for a in ASI.ASIGNATURAS if a["efecto"] == "derecho")
    p.asig_nota(der, True)
    assert p.asig_tiene("derecho") and p.asig_factor_multas() < 1.0
    ret = next(a for a in ASI.ASIGNATURAS if a["efecto"] == "retorica")
    assert ASI.opcion_alegato(p, None, {}) is None
    p.asig_nota(ret, True)
    estado = {}
    texto, _ayuda, accion = ASI.opcion_alegato(p, type("E", (), {"decir": lambda self, t: None})(), estado)
    accion()
    assert estado["retorica"] and ASI.rebaja_sentencia(estado, "carcel", 10) == 7 and ASI.rebaja_sentencia(estado, "absuelto", 0) == 0
    mon = _lugar(p, "monumento")
    assert not ASI.opciones_lugar(p, mon)
    p.asig_nota(next(a for a in ASI.ASIGNATURAS if a["efecto"] == "idiomas"), True)
    assert ASI.opciones_lugar(p, mon)


def test_multas_mas_baratas_con_derecho(robot):
    p = _partida(robot)
    p.j.dinero = 10000
    p.multar("prueba", 100, 0)
    sin = 10000 - p.j.dinero
    p.asig_nota(next(a for a in ASI.ASIGNATURAS if a["efecto"] == "derecho"), True)
    p.j.dinero = 10000
    p.multar("prueba", 100, 0)
    assert 10000 - p.j.dinero < sin


# ====================================================================== carreras ilegales
def test_una_carrera_ilegal(robot):
    p = _partida(robot)
    salida = _lugar(p, "taller")
    rivales = [dict(CI.PILOTOS[0], velocidad=1.0)]                    # un rival lentísimo: ganas
    p.j.dinero = 1000
    _cerrar(robot)
    p.ci_empezar(salida, rivales, 100)
    a = p.ci()["actual"]
    assert a and a["pts"]
    p.j.veh = None
    for x, y, _n in list(a["pts"]):
        _ir(p, x, y)
        p.ci()["actual"]["sin_coche"] = 0.0
        p.actualizar_carreras_ilegales(0.1)
    assert p.ci()["actual"] is None and p.ci()["ganadas"] == 1 and p.j.dinero == 1200


def test_convocatoria_y_opcion(robot):
    p = _partida(robot)
    CI.AJ.n["prob"] = 100
    try:
        p.dia_carreras_ilegales()
        assert p.ci()["convocada"]
        p.cfg["carreras_ilegales"] = "nunca"
        p.dia_carreras_ilegales()
        assert p.ci()["convocada"] is None
    finally:
        CI.AJ.n["prob"] = CI.AJ._n["prob"]
    p.cfg["carreras_riesgo"] = "mucha"
    assert CI.riesgo(p) > 1
    p.cfg["carreras_riesgo"] = "poca"
    assert CI.riesgo(p) < 1


# ====================================================================== el móvil y los lugares
def test_movil_y_lugares(robot):
    p = _partida(robot)
    _cerrar(robot)
    GO.menu_movil(p)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any("Detective" in t for t in textos) and any("Recados" in t for t in textos)
    _cerrar(robot)
    taberna = _lugar(p, "taberna")
    base = [type("O", (), {"texto": "Volver"})()]
    todas = GO.con_lugar(p, taberna, base)()
    assert todas[-1] is base[0] and len(todas) > 1
