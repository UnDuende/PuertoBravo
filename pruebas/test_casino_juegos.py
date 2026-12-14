"""Los juegos nuevos del casino y de los bares (propuesta del foro): el truco, el chinchón, la escoba del quince y la guerra
con la baraja española, el bingo, las tragaperras con historia y las apuestas a los caballos en el casino. Las reglas de
cada juego con sus cuentas, partidas enteras entre rivales del juego que siempre terminan, los menús jugados como una
persona, las opciones, los datos y el editor."""
import random

import pygame

from juego import bingo as B
from juego import config, mesa_chinchon as C, mesa_escoba as E, mesa_guerra as G, mesa_truco as T, ocio, ocio_mesa as OM
from juego import opciones_dep as dep, tragaperras, tragaperras_historia as TH
from juego.menus import Menu
from ayudas.menus import cambiar_opciones

OROS, COPAS, ESPADAS, BASTOS = 0, 1, 2, 3


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = [q for q in p.personas if q.tipo == "perro"]
    p.t_poblar = 1e9
    return p


def _casino(p):
    return next(l for l in p.lugares.values() if l.tipo == "casino")


def _jugar_menu(robot, p, prefijos, tope=4000):
    """Elige siempre la primera opción que empieza por alguno de los prefijos, hasta volver a la partida."""
    for _ in range(tope):
        cima = robot.app.pila[-1]
        if cima is p:
            return
        assert isinstance(cima, Menu), cima
        o = next((o for o in cima.opciones if o.texto.startswith(prefijos) and o.accion), None)
        assert o is not None, [x.texto for x in cima.opciones]
        o.accion()
    raise AssertionError("la partida no termina")


# ====================================================================== opciones
OPCIONES = {"mesa_truco": True, "mesa_chinchon": True, "mesa_escoba": True, "mesa_guerra": True, "bingo": "marca_solo",
            "tragaperras_historia": True, "casino_caballos": True}


def test_las_opciones_nuevas(robot):
    for k, v in OPCIONES.items():
        assert config.POR_DEFECTO[k] == v and k in dep.FOTO, k
    assert config.OPCIONES["bingo"] == ["marca_solo", "a_mano", "todo_solo", "no"]
    cambios = cambiar_opciones(robot, list(OPCIONES))
    assert cambios["bingo"].antes == "marca_solo" and cambios["bingo"].despues == "a_mano"


# ====================================================================== truco
def test_truco_tantos_y_orden_de_las_cartas():
    assert T.tantos([(7, OROS), (6, OROS), (1, ESPADAS)]) == 33
    assert T.tantos([(12, OROS), (11, OROS), (1, COPAS)]) == 20                # las figuras no suman
    assert T.tantos([(7, OROS), (5, COPAS), (12, ESPADAS)]) == 7               # tres palos: la más alta
    assert T.tantos([(7, OROS), (6, OROS), (5, OROS)]) == 33                   # tres del mismo palo: las dos mejores
    assert T.ganador_baza((1, ESPADAS), (1, BASTOS)) == 0
    assert T.ganador_baza((7, COPAS), (7, OROS)) == 1                          # el siete de oros es de los buenos
    assert T.ganador_baza((3, COPAS), (2, ESPADAS)) == 0
    assert T.ganador_baza((1, COPAS), (1, OROS)) is None                       # los ases falsos empatan: parda
    assert T.ganador_baza((4, ESPADAS), (12, COPAS)) == 1


def test_truco_quien_gana_la_mano_con_pardas():
    assert T.ganador_mano([0, 0], 1) == 0
    assert T.ganador_mano([0, 1], 1) is None
    assert T.ganador_mano([None, 1], 0) == 1                                   # primera parda: la segunda decide
    assert T.ganador_mano([1, None], 0) == 1                                   # parda tras ganar una: gana la primera
    assert T.ganador_mano([0, 1, None], 1) == 0                                # tercera parda: el que ganó la primera
    assert T.ganador_mano([None, None, None], 1) == 1                          # todas pardas: el que es mano
    assert T.ganador_mano([0, 1, 1], 0) == 1


def _truco(mano=0):
    t = T.Truco(rng=random.Random(5), sims=5)
    t.mano = mano
    t.nueva_mano(primera=True)
    t.cartas = [[(7, OROS), (6, OROS), (4, BASTOS)], [(1, ESPADAS), (12, COPAS), (5, COPAS)]]
    t.iniciales = [list(t.cartas[0]), list(t.cartas[1])]
    return t


def test_truco_envido_querido_no_querido_y_falta():
    t = _truco()
    t.accion(0, "envido")
    t.accion(1, "quiero")
    assert t.puntos == [2, 0] and t.envido_hecho                              # 33 contra 5
    t = _truco()
    t.accion(0, "envido")
    t.accion(1, "envido")
    t.accion(0, "real_envido")
    t.accion(1, "no_quiero")
    assert t.puntos == [4, 0]                                                  # lo ya querido: envido y envido
    t = _truco()
    t.accion(0, "real_envido")
    t.accion(1, "no_quiero")
    assert t.puntos == [1, 0]
    t = _truco()
    t.puntos = [12, 20]
    t.accion(0, "falta_envido")
    t.accion(1, "quiero")
    assert t.puntos == [22, 20]                                                # lo que le falta al que va ganando: 30 - 20
    t = _truco(mano=1)                                                         # con los mismos tantos gana el que es mano
    t.cartas = [[(7, OROS), (6, OROS), (4, BASTOS)], [(7, COPAS), (6, COPAS), (4, ESPADAS)]]
    t.iniciales = [list(t.cartas[0]), list(t.cartas[1])]
    t.turno = 1
    t.accion(1, "envido")
    t.accion(0, "quiero")
    assert t.puntos == [0, 2]


def test_truco_cantos_mazo_y_el_envido_esta_primero():
    t = _truco()
    t.accion(0, "truco")
    t.accion(1, "no_quiero")
    assert t.puntos == [1, 0]                                                  # truco no querido: uno
    t = _truco()
    t.accion(0, "truco")
    t.accion(1, "retruco")                                                     # quiere y sube
    assert t.valor == 2
    assert ("vale_cuatro", None) in t.acciones(0)
    t.accion(0, "no_quiero")
    assert t.puntos == [0, 2]                                                  # retruco no querido: dos
    t = _truco()
    t.accion(0, "truco")
    assert ("envido", None) in t.acciones(1)                                   # el envido está primero
    t.accion(1, "envido")
    t.accion(0, "quiero")
    assert t.puntos == [2, 0] and t.pendiente["tipo"] == "truco" and t.pendiente["a"] == 1
    t.accion(1, "quiero")
    assert t.valor == 2 and ("retruco", None) not in t.acciones(0) and t.puede_subir == 1
    t = _truco()
    t.accion(0, "mazo")
    assert t.puntos == [0, 2]                                                  # uno de la mano y uno del envido que aún se podía cantar
    t = _truco()
    t.accion(0, "carta", (4, BASTOS))
    t.accion(1, "carta", (1, ESPADAS))
    t.accion(1, "mazo")
    assert t.puntos == [1, 0]


def test_truco_partidas_enteras_terminan():
    for s in range(12):
        t = T.Truco(rng=random.Random(s), niveles={0: "facil", 1: "dificil"}, objetivo=15, sims=8)
        for _ in range(4000):
            if t.fin:
                break
            i = 0 if t.acciones(0) else 1
            a = t.decidir(i)
            assert t.accion(i, *a) is not None
        assert t.fin and max(t.puntos) >= 15 and t.ganador in (0, 1)


# ====================================================================== chinchón
def test_chinchon_ligar_cerrar_menos_diez_y_chinchon():
    mano = [(1, OROS), (2, OROS), (3, OROS), (5, COPAS), (5, ESPADAS), (5, BASTOS), (4, COPAS)]
    jugadas, sueltas = C.mejor_reparto(mano)
    assert sueltas == [(4, COPAS)] and len(jugadas) == 2
    assert C.mejor_reparto([(6, OROS), (7, OROS), (10, OROS)])[1] == []        # tras el siete va la sota
    assert C.valor((12, OROS)) == 10 and C.valor((7, COPAS)) == 7
    c = C.Chinchon(2, rng=random.Random(1))
    c.turno, c.robada = 0, True
    c.manos[0] = mano + [(12, BASTOS)]
    c.manos[1] = [(12, COPAS), (11, COPAS), (10, ESPADAS), (7, BASTOS), (1, COPAS), (2, ESPADAS), (3, BASTOS)]
    assert not c.puede_cerrar(0, (4, COPAS))                                   # quedaría el rey suelto: diez
    assert c.puede_cerrar(0, (12, BASTOS))                                     # queda el cuatro: cuatro
    assert c.tirar(0, (12, BASTOS), cerrar=True)
    cuentas = c.ultimo["cuentas"]
    assert cuentas[0][0] == 4 and cuentas[1][0] == 10 + 10 + 10 + 7 + 1 + 2 + 3
    c = C.Chinchon(2, rng=random.Random(2))
    c.turno, c.robada = 0, True
    c.manos[0] = [(1, OROS), (2, OROS), (3, OROS), (5, COPAS), (5, ESPADAS), (5, BASTOS), (7, ESPADAS), (12, BASTOS)]
    c.manos[1] = [(7, OROS), (6, COPAS), (10, ESPADAS), (7, BASTOS), (1, COPAS), (2, ESPADAS), (3, BASTOS)]
    assert not c.tirar(0, (7, ESPADAS), cerrar=True) and c.ultimo is None and c.turno == 1      # con el rey suelto, diez, no se cierra: solo se tira
    c = C.Chinchon(2, rng=random.Random(3))
    c.turno, c.robada = 0, True
    c.manos[0] = [(1, OROS), (2, OROS), (3, OROS), (4, OROS), (5, OROS), (6, OROS), (7, OROS), (12, BASTOS)]
    c.manos[1] = [(7, COPAS)] * 7
    c.tirar(0, (12, BASTOS), cerrar=True)
    assert c.fin and c.ganador == 0 and c.ultimo["chinchon"]                   # siete seguidas: chinchón, la partida


def test_chinchon_menos_diez_colocar_y_eliminado():
    c = C.Chinchon(2, rng=random.Random(4))
    c.turno, c.robada = 0, True
    c.manos[0] = [(1, OROS), (2, OROS), (3, OROS), (5, COPAS), (5, ESPADAS), (5, BASTOS), (5, OROS), (12, BASTOS)]
    c.manos[1] = [(4, OROS), (6, ESPADAS), (10, ESPADAS), (11, BASTOS), (1, COPAS), (2, ESPADAS), (3, BASTOS)]
    c.puntos = [0, 90]
    c.tirar(0, (12, BASTOS), cerrar=True)
    cuentas = c.ultimo["cuentas"]
    assert cuentas[0][0] == -10                                                # todo ligado: menos diez
    assert (4, OROS) in cuentas[1][2]                                          # el cuatro de oros va en la escalera de oros
    assert c.puntos[0] == -10 and c.fin and c.ganador == 0 and 1 in c.ultimo["fuera"]


def test_chinchon_no_se_tira_la_que_coges_del_descarte_y_partidas_enteras():
    c = C.Chinchon(2, rng=random.Random(5))
    arriba = c.descarte[-1]
    c.robar(c.turno, del_descarte=True)
    assert not c.tirar(c.turno, arriba)
    for n in (2, 3, 4):
        for s in range(6):
            c = C.Chinchon(n, rng=random.Random(s), niveles={i: "normal" for i in range(n)})
            for _ in range(20000):
                if c.fin:
                    break
                c.turno_ia(c.turno)
            assert c.fin and c.ganador is not None


# ====================================================================== escoba
def test_escoba_valores_capturas_y_obligacion():
    assert [E.valor((n, OROS)) for n in (1, 7, 10, 11, 12)] == [1, 7, 8, 9, 10]
    mesa = [(5, COPAS), (3, OROS), (2, BASTOS), (12, ESPADAS)]
    caps = E.capturas((10, OROS), mesa)                                        # la sota vale ocho: faltan siete
    assert sorted(sorted(x) for x in caps) == sorted([sorted([(5, COPAS), (2, BASTOS)])])
    e = E.Escoba(2, rng=random.Random(1))
    e.turno, e.mesa = 0, [(7, COPAS), (1, BASTOS)]
    e.manos[0] = [(7, OROS), (4, ESPADAS), (2, COPAS)]
    assert e.jugar(0, (7, OROS), None) is None                                 # puede llevarse algo: no se puede dejar
    assert ((4, ESPADAS), None) in e.jugadas(0)
    escoba, _ = e.jugar(0, (7, OROS), ((7, COPAS), (1, BASTOS)))
    assert escoba and e.escobas[0] == 1 and e.mesa == []


def test_escoba_puntos_de_la_mano():
    e = E.Escoba(2, rng=random.Random(2))
    e.puntos = [0, 0]
    e.cogidas = [[(7, OROS), (7, COPAS), (7, ESPADAS), (1, OROS), (2, OROS), (3, OROS), (4, OROS), (5, OROS), (6, OROS)] + [(1, COPAS)] * 13,
                 [(7, BASTOS), (10, OROS), (11, OROS), (12, OROS)] + [(2, COPAS)] * 14]
    e.escobas = [1, 2]
    e.mesa = [(4, COPAS)]
    e.ultimo_en_coger = 1
    e._contar()
    assert e.puntos == [1 + 1 + 1 + 1 + 1, 2]                                  # escoba, cartas (22 a 19), oros, guindis y sietes
    lineas = e.ultima_cuenta["lineas"]
    assert ("cartas", 0, 22) in lineas and ("guindis", 0, 1) in lineas


def test_escoba_mesa_inicial_y_partidas_enteras():
    for s in range(60):
        e = E.Escoba(2, rng=random.Random(s))
        if e.escoba_inicial:
            assert e.escobas[e.repartidor] == e.escoba_inicial and not e.mesa
            break
    else:
        raise AssertionError("ninguna mesa inicial suma quince en sesenta repartos")
    for n in (2, 3, 4):
        for s in range(5):
            e = E.Escoba(n, rng=random.Random(s), niveles={i: "dificil" for i in range(n)})
            for _ in range(20000):
                if e.fin:
                    break
                assert e.jugar(e.turno, *e.elegir(e.turno)) is not None
            assert e.fin and e.puntos[e.ganador] >= 21


# ====================================================================== guerra
def test_guerra_se_reparte_el_mazo_entero_y_hay_guerra():
    for n in (2, 3, 4):
        g = G.Guerra(n, rng=random.Random(n))
        tam = [len(m) for m in g.montones]
        assert sum(tam) == 40 and max(tam) - min(tam) <= 1
        assert len({c for m in g.montones for c in m}) == 40                   # sin comodines ni repetidas
    g = G.Guerra(2, rng=random.Random(1), boca_abajo=1)
    g.montones = [[(5, OROS), (7, COPAS), (1, OROS)], [(5, COPAS), (4, BASTOS), (2, OROS)]]
    suc = g.mano()
    assert ("guerra", [0, 1]) in suc and ("boca_abajo", 0, 1) in suc
    assert ("gana", 0, 6) in suc and g.fin and g.ganador == 0                  # el as gana al dos, y se lo lleva todo
    g = G.Guerra(2, rng=random.Random(1), as_alto=False)
    g.montones = [[(1, OROS)], [(12, COPAS)]]
    g.mano()
    assert g.ganador == 1


def test_guerra_partidas_enteras_terminan():
    for n in (2, 3, 4):
        for s in range(10):
            g = G.Guerra(n, rng=random.Random(s), max_manos=300)
            while not g.fin:
                g.mano()
                assert g.total() == 40
            assert g.manos <= 300


# ====================================================================== bingo
def test_bingo_carton_linea_y_bingo():
    for s in range(200):
        c = B.carton(random.Random(s))
        nums = [x for f in c for x in f]
        assert len(nums) == 15 == len(set(nums)) and all(len(f) == 5 for f in c)
        for f in c:
            assert len({B.columna(x) for x in f}) == 5                         # cinco columnas distintas en cada fila
        assert all(1 <= x <= 90 for x in nums)
        assert all(sum(1 for x in nums if B.columna(x) == k) <= 3 for k in range(9))
    b = B.Partida(1, 0, random.Random(3), "marca_solo")
    fila = b.mios[0][1]
    b.bombo = [x for x in b.bombo if x not in fila] + list(fila)
    for _ in range(5):
        b.sacar()
    assert b.tengo() == 1
    b.fase = "bingo"
    assert b.tengo() == 0
    b = B.Partida(1, 0, random.Random(3), "a_mano")
    b.bombo = [x for x in b.bombo if x not in fila] + list(fila)
    for _ in range(5):
        b.sacar()
    assert b.tengo() == 0 and "te faltan" in b.faltan_txt(0)                   # a mano: sin marcar no hay línea


def test_bingo_en_el_casino_con_las_teclas(robot):
    p = _partida(robot)
    l = _casino(p)
    assert any(o.texto == "Jugar al bingo" for o in B.opciones_lugar(p, l))
    p.cfg["bingo"] = "no"
    assert not B.opciones_lugar(p, l)
    p.cfg["bingo"] = "marca_solo"
    p.j.dinero = 100
    B.menu(p, l, rng=random.Random(7))
    m = robot.app.pila[-1]
    next(o for o in m.opciones if o.texto.startswith("Comprar y jugar")).accion()
    sala = robot.app.pila[-1]
    assert isinstance(sala, B.Sala) and p.j.dinero == 99
    robot.tecla(pygame.K_F1)
    assert "cantar lo que se juega" in robot.dicho()
    robot.tecla(pygame.K_RETURN)
    assert "no lo tienes" in robot.dicho().lower() or "no es bueno" in robot.dicho() or "Falsa alarma" in robot.dicho()
    # la línea: los números de tu primera fila salen los primeros, y cantas en cuanto suena el aviso
    fila = sala.b.mios[0][0]
    sala.b.bombo = [x for x in sala.b.bombo if x not in fila] + list(fila)
    sala.b.rivales, sala.b.faltan_rival, sala.b.donde_rival = [], [], {}        # que no cante nadie de la sala antes que tú
    robot.frames(int(30 * (B.AJ("pausa_inicio") + 5 * B.AJ("segundos_bola") + 1)))
    assert "Tienes línea" in robot.dicho()
    robot.tecla(pygame.K_RETURN)
    assert "Te llevas" in robot.dicho() and sala.ganado == sala.premio_linea and sala.b.fase == "bingo"
    robot.tecla(pygame.K_d)
    assert "Cartón 1" in robot.dicho()
    robot.tecla(pygame.K_LEFT)
    assert "Las últimas" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is not sala and "dejas la partida" in robot.dicho()


def test_bingo_la_sala_canta_si_no_cantas_a_tiempo(robot):
    p = _partida(robot)
    l = _casino(p)
    B.AJ.n.update(segundos_bola=0.5, reaccion=0.5, pausa_inicio=0)
    b = B.Partida(1, 40, random.Random(11), "marca_solo")
    sala = B.Sala(p, l, b, 3)
    robot.app.abrir(sala)
    robot.frames(30 * 95)
    assert robot.app.pila[-1] is not sala and b.fase == "fin"
    d = " ".join(robot.app.voz.registro).lower()
    assert "línea" in d and "bingo" in d and "se acaba la partida" in d


# ====================================================================== tragaperras con historia
class _Fija(random.Random):
    """Siempre el mismo símbolo, para que la prueba no dependa del azar."""

    def __init__(self, ident):
        super().__init__(1)
        self.ident = ident

    def choices(self, sims, weights=None, k=1):
        return [next(s for s in sims if s["id"] == self.ident)]


def test_tragaperras_con_historia_capitulos_premio_y_partida_guardada(robot):
    p = _partida(robot)
    l = _casino(p)
    ms = tragaperras.en_sitio(p, l)
    m = next(x for x in ms if x["modo"] == "historia")
    p.cfg["tragaperras_historia"] = False
    assert all(x["modo"] != "historia" for x in tragaperras.en_sitio(p, l))
    p.cfg["tragaperras_historia"] = True
    p.j.dinero = 10000
    j = tragaperras.menu_maquina(p, m, rng=_Fija(next(s["id"] for s in m["simbolos"] if s.get("avanza"))))
    menu = robot.app.pila[-1]
    assert "La historia: capítulo 1" in robot.dicho()
    pasos = TH.pasos(m)
    tiradas = (pasos + 2) // 3                                                 # salen tres de la historia en cada tirada
    for _ in range(tiradas):
        t = j.tirar()
    caps = TH.capitulos(m)
    assert "Capítulo 1" in t and caps[0]["texto"] in t
    assert TH.progreso(p, m)["cap"] == 1
    if caps[0].get("bonus", "cofres") == "cofres":
        assert j.cofres and "Antes elige" in j.tirar()
        antes = p.j.dinero
        menu.refrescar(False)
        o = next(o for o in menu.opciones if o.texto.startswith("Elegir"))
        o.accion()
        assert p.j.dinero > antes and "En los otros había" in robot.dicho() and not j.cofres
    d = p.a_dict()
    robot.app.empezar_partida(d)
    assert robot.app.partida.j.negocios_mas.historias[m["id"]]["cap"] == 1     # la máquina recuerda por dónde ibas


def test_tragaperras_con_historia_llega_al_final_y_vuelve_a_empezar(robot):
    p = _partida(robot)
    m = next(x for x in tragaperras.maquinas() if x["modo"] == "historia")
    p.j.dinero = 100000
    j = tragaperras.Jugada(p, m, _Fija(next(s["id"] for s in m["simbolos"] if s.get("avanza"))))
    textos = []
    for _ in range(200):
        if j.cofres:
            textos.append(TH.elegir(j, 0))
        textos.append(j.tirar())
        if any("final de la historia" in t for t in textos):
            break
    assert any("final de la historia" in t for t in textos)
    assert TH.progreso(p, m)["cap"] == 0


def test_tragaperras_con_historia_no_van_al_servidor():
    from juego import contenido_techos
    datos, _ = contenido_techos._tragaperras({})
    assert all(m["modo"] != "historia" for m in datos["maquinas"].values())


# ====================================================================== cartas en los sitios, con los menús
def test_cartas_nuevas_en_el_bar_y_el_casino(robot):
    p = _partida(robot)
    bar, casino = p.lugares["bar_gaviota"], _casino(p)
    for l in (bar, casino):
        textos = [o.texto for o in OM.opciones_lugar(p, l)]
        for t in ("Jugar al truco", "Jugar al chinchón", "Jugar a la escoba", "Jugar a la guerra"):
            assert t in textos, (l.id, t)
    p.cfg["mesa_truco"] = False
    assert "Jugar al truco" not in [o.texto for o in OM.opciones_lugar(p, bar)]
    p.cfg["mesa_truco"] = True
    p.en_servidor = True
    try:
        assert "Jugar al truco" not in [o.texto for o in OM.opciones_lugar(p, bar)]
        assert not B.opciones_lugar(p, casino)
    finally:
        p.en_servidor = False
    for ident in ("truco", "chinchon", "escoba", "guerra"):
        assert OM.rivales_para(p, ident), ident


def test_la_guerra_con_apuesta_hasta_el_final(robot):
    random.seed(187)
    p = _partida(robot)
    l = p.lugares["bar_gaviota"]
    p.j.dinero = 500
    OM.menu_preparar(p, l, OM.juego_def(p, "guerra"))
    m = robot.app.pila[-1]
    next(o for o in m.opciones if o.texto.startswith("Jugar con")).accion()
    jug = next(o for o in robot.app.pila[-1].opciones if o.texto.startswith("Jugadores"))
    jug.ajuste(1)
    assert "3" in jug.texto
    next(o for o in robot.app.pila[-1].opciones if o.texto.startswith("Explicar las reglas")).accion()
    assert "boca abajo" in robot.dicho()
    next(o for o in robot.app.pila[-1].opciones if o.texto == "Empezar").accion()
    assert p.j.dinero == 495
    robot.app.pila[-1].opciones[0].accion()                                    # destapar una
    assert "Destapas" in robot.dicho()
    _jugar_menu(robot, p, ("Jugar hasta el final", "Volver"))
    assert p.j.dinero in (495, 500, 510, 515) and "mesa_guerra" in ocio.estado(p)["jugadas"]


def test_truco_chinchon_y_escoba_se_juegan_hasta_el_final(robot):
    random.seed(1870)
    p = _partida(robot, mesa_apuestas=False)
    l = p.lugares["bar_gaviota"]
    for ident, prefijos in (("truco", ("Quiero", "Jugar el")), ("chinchon", ("Cerrar", "Robar", "Tirar")), ("escoba", ("Jugar el", "Dejar el"))):
        OM.AJ.n["truco_tantos"] = 6
        OM.AJ.n["chinchon_limite"] = 30
        OM.AJ.n["escoba_tantos"] = 6
        r = OM.rival_de_datos(OM.rivales_para(p, ident)[0])
        ctx = {"juego": ident, "rival": r, "rivales": [r], "companero": None, "apuesta": 0, "lugar": l.id, "en_casa": False, "al_terminar": None, "horas": 0}
        OM.lanzar(p, ctx)
        _jugar_menu(robot, p, prefijos)
        d = robot.dicho()
        assert "Gana" in d or "Ganas" in d or "gana" in d, (ident, d[-300:])
    o = ocio.estado(p)["jugadas"]
    assert {"mesa_truco", "mesa_chinchon", "mesa_escoba"} <= set(o)


def test_los_caballos_en_el_casino(robot):
    p = _partida(robot)
    l = _casino(p)
    assert any(g["id"] == "caballos" for g in ocio.juegos_en(p, l))
    p.cfg["casino_caballos"] = False
    assert not any(g["id"] == "caballos" for g in ocio.juegos_en(p, l))
    p.cfg["casino_caballos"] = True
    p.j.dinero = 1000
    ocio.menu_caballos(p, l, next(g for g in ocio.juegos_en(p, l) if g["id"] == "caballos"))
    m = robot.app.pila[-1]
    m.opciones[0].accion()
    mc = robot.app.pila[-1]
    assert any("pantallas" in o.texto for o in mc.opciones)


# ====================================================================== datos y editor
def test_datos_y_editor(robot):
    p = _partida(robot)
    assert {g["id"] for g in OM._lista(p, "juegos_mesa")} == set(OM.JUEGOS)
    for ident in OM.FUERA_DE_SERVIDOR:
        g = OM.juego_def(p, ident)
        assert len(g["reglas"]) > 300 and OM.AJ(f"horas_{ident}") > 0
    rivales = OM._lista(p, "rivales_mesa")
    nuevos = [r for r in rivales if set(r.get("juegos") or []) & set(OM.FUERA_DE_SERVIDOR)]
    assert {r["genero"] for r in nuevos} == {"h", "m"}
    historias = [m for m in tragaperras.maquinas() if m["modo"] == "historia"]
    assert len(historias) >= 3 and all(TH.capitulos(m) and m.get("final") and any(s.get("avanza") for s in m["simbolos"]) for m in historias)
    from editor import esquema
    for e in ("ajuste_bingo", "capitulo_tragaperras", "maquina_tragaperras"):
        assert e in esquema.ESQUEMAS, e
    assert ("historia", "con historia por capítulos") in next(c for c in esquema.ESQUEMAS["maquina_tragaperras"]["campos"] if c["k"] == "modo")["ops"]
    from juego import ayuda
    assert ayuda.TECLAS_OCIO["bingo"] and ayuda.TITULOS_OCIO["bingo"] == "Bingo"
