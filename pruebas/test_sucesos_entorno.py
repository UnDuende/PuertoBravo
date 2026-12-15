"""Los sucesos según el entorno (sucesos_entorno.py, foro 1293): cada suceso callejero sale solo donde tiene sentido (no un
atraco en mitad de una granja ni un niño perdido junto a un semáforo en pleno campo), los animales extraviados del campo
se cogen a pie y se devuelven a su dueño o a las autoridades, y en el mar hay llamadas de socorro, pescadores
desaparecidos, barcos a la deriva y piratas. Todo en los datos, con su editor, sus opciones y sus sonidos."""
import math
import random

import pygame

from juego import config, opciones_dep, sucesos_entorno as SE
from juego.menus import Menu
from ayudas import elegir, partida
from ayudas.menus import cambiar_opcion

CALLE = {"maletin", "atraco", "banda", "te_siguen"}
CAMPO = {"vaca_suelta", "oveja_perdida", "gallinas_sueltas", "caballo_suelto", "cerdo_escapado", "tractor_atascado", "fuego_rastrojo"}
MAR = {"llamada_socorro", "pescador_desaparecido", "barco_deriva", "abordaje_piratas"}


def _p(robot):
    p = partida(robot, dinero=5000)
    p.cfg["sucesos"] = True
    p.reloj = 12 * 60                                            # de día: el que te sigue de noche no cuenta
    return p


def _a(robot, p, mapa, x, y):
    if p.mundo.id != mapa:
        p.cambiar_mapa(mapa, x, y)
    p.j.x, p.j.y = x, y
    robot.frames(2)


def _lejos_de_todo(mundo, radio):
    """Un punto de una localidad donde se puede andar y no hay ningún sitio cerca."""
    for i in range(0, int(mundo.ancho), 7):
        for j in range(0, int(mundo.alto), 7):
            if mundo.superficie(i, j) in ("acera", "calzada") and all(math.hypot(l.x - i, l.y - j) > radio + 5 for l in mundo.lugares.values()):
                return i, j
    raise AssertionError("No hay un punto lejos de todo en " + mundo.id)


def _ids(p):
    return {s["id"] for s in p.sucesos_posibles()}


def _suceso(p, ident):
    return next(s for s in p.datos["sucesos"] if s["id"] == ident)


# ====================================================================== las opciones
def test_las_opciones_estan_junto_a_los_sucesos_callejeros(robot):
    assert config.POR_DEFECTO["sucesos_entorno"] is True and "sucesos_entorno" in opciones_dep.FOTO
    for k in ("sucesos_campo", "sucesos_mar"):
        assert config.POR_DEFECTO[k] == "normales" and config.OPCIONES[k] == ["normales", "pocos", "muchos", "nunca"] and k in opciones_dep.FOTO
    for k in ("sucesos_entorno", "sucesos_campo", "sucesos_mar"):
        c = cambiar_opcion(robot, k)
        assert c.seccion == "La calle: gente, policía y bandas" and c.ayuda
    assert "servidor" in cambiar_opcion(robot, "sucesos_mar").ayuda


def test_que_sucesos_salen_dice_donde_sale_cada_uno(robot):
    p = _p(robot)
    from juego.menus_ajustes import menu_sucesos
    menu_sucesos(robot.app)
    m = robot.app.pila[-1]
    ayudas = {o.texto() if callable(o.texto) else o.texto: o.ayuda for o in m.opciones}
    vaca = next(a for t, a in ayudas.items() if t.startswith("Una vaca extraviada"))
    assert "Sale en:" in vaca and "las granjas" in vaca and "servidor" in vaca
    atraco = next(a for t, a in ayudas.items() if t.startswith("Atraco a un vecino"))
    assert "la ciudad" in atraco and "las granjas" not in atraco and "servidor" not in atraco
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is p


# ====================================================================== dónde estás
def test_el_entorno_sale_de_la_localidad_del_barrio_y_de_los_sitios_cercanos(robot):
    p = _p(robot)
    M = p.mapas
    banco = next(l for l in M["puerto_bravo"].lugares.values() if l.tipo == "banco")
    assert SE.entorno_en(M["puerto_bravo"], banco.x, banco.y) == "ciudad"
    assert SE.entorno_en(M["mar"], 1000, 1000) == "mar"
    assert SE.entorno_en(M["isla_tortuga"], *_lejos_de_todo(M["isla_tortuga"], SE.AJ("radio_lugar"))) == "isla"
    assert SE.entorno_en(M["cala_brava"], *_lejos_de_todo(M["cala_brava"], SE.AJ("radio_lugar"))) == "pueblo"      # un pueblo de la costa
    vs = M["villaseca"]
    assert SE.entorno_en(vs, *_lejos_de_todo(vs, SE.AJ("radio_lugar"))) == "rural"                                   # un pueblo del campo
    g = vs.lugares["vs_granja"]
    assert SE.entorno_en(vs, g.x + 3, g.y) == "granja"
    tm = M["tierra_mansa"]
    soto, granja = tm.lugares["tm_soto"], tm.lugares["tm_granja"]
    assert SE.entorno_en(tm, soto.x, soto.y) == "campo" and SE.entorno_en(tm, granja.x, granja.y) == "granja"


def test_cada_suceso_sale_solo_en_su_entorno(robot):
    p = _p(robot)
    banco = next(l for l in p.mundo.lugares.values() if l.tipo == "banco")
    _a(robot, p, "puerto_bravo", banco.x, banco.y)
    assert {"maletin", "atraco", "banda"} <= _ids(p) and not _ids(p) & (CAMPO | MAR)
    g = p.lugares["vs_granja"]
    _a(robot, p, "villaseca", g.x + 3, g.y)
    aqui = _ids(p)
    assert CAMPO <= aqui and not aqui & (CALLE | MAR), aqui          # en la granja: ni atracos ni pandilleros
    assert not {b["id"] for b in p.hon_buenas()} & {"herido", "perdido", "sin_techo", "delito"}      # ni un niño junto a un semáforo
    p.cfg["sucesos_entorno"] = False                             # sin la opción, los de la calle salen en cualquier sitio de tierra, como antes
    assert {"maletin", "atraco"} <= _ids(p) and {"sin_techo", "perdido"} <= {b["id"] for b in p.hon_buenas()}
    p.cfg["sucesos_entorno"] = True
    _a(robot, p, "mar", 1000, 1000)
    assert _ids(p) == MAR                                        # en alta mar, nada de peatones
    p.cfg["sucesos_mar"] = "nunca"
    assert not _ids(p)
    p.cfg["sucesos_mar"] = "normales"
    p.en_servidor = True                                         # en un servidor no salen: el dinero lo arbitra él
    try:
        assert not _ids(p)
    finally:
        p.en_servidor = False


def test_las_entradas_de_los_datos_son_completas(robot):
    p = _p(robot)
    ents = {e["id"] for e in SE.ENTORNOS}
    assert {"ciudad", "pueblo", "rural", "campo", "granja", "isla", "mar"} <= ents
    for s in p.datos["sucesos"]:
        assert set(SE.entornos_de(s)) <= ents, s["id"]
        if s["id"] in CAMPO | MAR:
            assert s.get("sonido_animal") or s.get("sonido_lugar"), s["id"]
            assert s.get("opciones") or s.get("a_puerto"), s["id"]
    for b in p.datos["buenas_acciones"]:
        assert b.get("entornos") and set(b["entornos"]) <= ents, b["id"]


# ====================================================================== un animal extraviado
def test_un_animal_se_encuentra_de_oido_se_coge_y_se_devuelve_a_su_dueno(robot):
    p = _p(robot)
    g = p.lugares["vs_granja"]
    _a(robot, p, "villaseca", g.x + 3, g.y)
    random.seed(4)
    sonados = []
    son = p.son
    p.son = lambda nombre, *a, **k: (sonados.append(nombre), son(nombre, *a, **k))[1]
    assert p.sis.sucesos_entorno.empezar(_suceso(p, "vaca_suelta"))
    ev = p.evento
    assert ev["clase"] == "animal" and ev["fase"] == "buscar" and "vaca" in robot.dicho().lower()
    ev["t_son"] = 0
    robot.frames(2)
    assert "vaca" in sonados                                     # muge donde está, para encontrarla de oído
    p.j.x, p.j.y = ev["xy"]
    robot.frames(2)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and ev["fase"] == "elegir" and "cuerda" in robot.dicho().lower()
    assert any((o.texto() if callable(o.texto) else o.texto).startswith("Seguir tu camino") for o in m.opciones)
    dinero, prestigio = p.j.dinero, p.j.ciudadania
    elegir(robot, "Buscar a su dueño")
    assert ev["fase"] == "llevar" and ev["destino"] is not None and ev["dueno"] and p.gps is ev["gps"]
    assert ev["dueno"] in robot.dicho()
    l = ev["destino"]
    p.j.x, p.j.y = l.x, l.y
    robot.frames(3)
    assert p.evento is None and p.j.dinero > dinero and p.j.ciudadania > prestigio
    assert p.j.stats.get("sucesos_entorno") == 1 and "Te llevas" in robot.dicho() and ev["dueno"] in robot.dicho()


def test_un_animal_se_puede_entregar_a_las_autoridades_o_dejar_ir(robot):
    p = _p(robot)
    g = p.lugares["vs_granja"]
    _a(robot, p, "villaseca", g.x + 3, g.y)
    assert p.sis.sucesos_entorno.empezar(_suceso(p, "oveja_perdida"))
    ev = p.evento
    p.j.x, p.j.y = ev["xy"]
    robot.frames(2)
    elegir(robot, "Entregarlo a las autoridades")
    assert ev["destino"].tipo == "comisaria"                     # el cuartel de Villaseca
    p.j.x, p.j.y = ev["destino"].x, ev["destino"].y
    robot.frames(3)
    assert p.evento is None
    assert p.sis.sucesos_entorno.empezar(_suceso(p, "gallinas_sueltas"))
    ev = p.evento
    p.j.x, p.j.y = ev["xy"]
    robot.frames(2)
    robot.tecla(pygame.K_ESCAPE)                                 # Escape: sigues tu camino
    assert p.evento is None and robot.app.pila[-1] is p


def test_si_se_acaba_el_tiempo_el_animal_se_escapa(robot):
    p = _p(robot)
    g = p.lugares["vs_granja"]
    _a(robot, p, "villaseca", g.x + 3, g.y)
    assert p.sis.sucesos_entorno.empezar(_suceso(p, "cerdo_escapado"))
    p.evento["t"] = 0.01
    robot.frames(3)
    assert p.evento is None and "antes que tú con el cerdo" in robot.dicho()[-120:]


# ====================================================================== el mar
def test_un_barco_a_la_deriva_se_remolca_a_puerto(robot):
    p = _p(robot)
    _a(robot, p, "mar", 1000, 900)
    random.seed(7)
    assert p.sis.sucesos_entorno.empezar(_suceso(p, "barco_deriva"))
    ev = p.evento
    assert ev["clase"] == "auxilio" and p.gps is ev["gps"] and p.mundo.superficie(*ev["xy"]) == "agua"
    p.j.x, p.j.y = ev["xy"]
    robot.frames(2)
    assert isinstance(robot.app.pila[-1], Menu) and p.gps is None
    dinero = p.j.dinero
    elegir(robot, "Remolcarlo hasta el puerto")
    assert ev["destino"].tipo == "muelle"
    p.j.x, p.j.y = ev["destino"].x + 15, ev["destino"].y           # a la entrada del muelle, antes de atracar
    robot.frames(3)
    assert p.evento is None and p.j.dinero > dinero


def test_el_pescador_desaparecido_se_busca_por_su_silbato_y_se_lleva_a_puerto(robot):
    p = _p(robot)
    _a(robot, p, "mar", 1000, 900)
    random.seed(3)
    assert p.sis.sucesos_entorno.empezar(_suceso(p, "pescador_desaparecido"))
    ev = p.evento
    gx, gy = ev["gps"]["dest"]
    assert math.hypot(gx - ev["xy"][0], gy - ev["xy"][1]) <= _suceso(p, "pescador_desaparecido")["zona"] + 0.1      # el GPS lleva a la zona, no al sitio
    p.j.x, p.j.y = ev["xy"]
    robot.frames(2)
    assert ev["fase"] == "llevar" and ev["destino"].tipo == "muelle"      # sin opciones: se le sube a bordo y a puerto
    dinero = p.j.dinero
    p.j.x, p.j.y = ev["destino"].x + 15, ev["destino"].y           # a la entrada del muelle, antes de atracar
    robot.frames(3)
    assert p.evento is None and p.j.dinero > dinero


def test_a_los_piratas_solo_se_les_hace_frente_con_un_arma_de_fuego(robot):
    p = _p(robot)
    _a(robot, p, "mar", 1000, 900)
    p.j.armas = {"punos": {"cargador": 0, "reserva": 0}}
    assert p.sis.sucesos_entorno.empezar(_suceso(p, "abordaje_piratas"))
    ev = p.evento
    p.j.x, p.j.y = ev["xy"]
    robot.frames(2)
    elegir(robot, "Hacerles frente")
    assert "arma de fuego" in robot.dicho() and isinstance(robot.app.pila[-1], Menu) and p.evento is ev      # vuelve a preguntar
    salud = p.j.salud
    elegir(robot, "Pedir ayuda por la radio")
    assert p.evento is None and p.j.salud == salud


def test_los_sucesos_del_campo_y_del_mar_salen_solos_en_su_sitio(robot, monkeypatch):
    p = _p(robot)
    _a(robot, p, "mar", 1000, 900)
    monkeypatch.setattr(type(p), "nar_bloquea", lambda self: False)
    p.t_evento = 0
    random.seed(11)
    robot.frames(2)
    assert p.evento is not None and p.evento["tipo"] in MAR
