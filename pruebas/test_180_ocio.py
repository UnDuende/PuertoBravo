"""El tiempo libre (issue 57, versión 1.8.0): billar, dardos, bolos, golf, tenis, pulsos, póquer, apuestas de caballos,
caza y carreras deportivas, con la puntería por tono común, los datos y el editor, las citas, los amigos y los retos en línea."""
import os
import random

import pygame

from ayudas import elegir
from juego import mundo as M
from juego import ocio, rutas
from juego.ocio import AJ


# ------------------------------------------------------------------ ayudas
def _textos(robot):
    return [o.texto for o in robot.app.pila[-1].opciones]


def _centrar(robot, t):
    """Lleva la mira al toque doble con las flechas, como haría quien la oye, y la fija."""
    m = t.mira
    for _ in range(200):
        err = m["x"] - m["obj"]
        if abs(err) <= m["tol"]:
            break
        robot.tecla(pygame.K_LEFT if err > 0 else pygame.K_RIGHT)
    assert abs(m["x"] - m["obj"]) <= m["tol"]
    robot.tecla(pygame.K_RETURN)


def _fuerza(robot, t):
    """Espera a que el barrido de la fuerza pase por el punto justo y pulsa Intro."""
    for _ in range(400):
        b = t.barrido
        if abs(b["v"] - b["obj"]) <= b["tol"] * 0.5:
            robot.tecla(pygame.K_RETURN)
            return
        robot.frames(1)
    raise AssertionError("el barrido no pasa por el punto justo")


def _jugar(robot, t, otra=None, tope=30000):
    """Juega bien hasta que la pantalla se cierra. otra(robot, t) se encarga de lo propio de cada juego."""
    for _ in range(tope):
        if t not in robot.app.pila:
            return
        if robot.app.pila[-1] is not t:
            robot.saltar_dialogos()
            if t not in robot.app.pila:
                return
        if t.mira is not None and not t.cola:
            _centrar(robot, t)
        elif t.barrido is not None and not t.cola:
            _fuerza(robot, t)
        elif otra is not None:
            otra(robot, t)
        robot.frames(1)
    raise AssertionError("la partida no acaba")


def _intro_si_libre(robot, t):
    if not t.cola and t.mira is None and t.barrido is None and not t.acabado:
        robot.tecla(pygame.K_RETURN)


def _rival(hab=0, **kw):
    d = {"id": "prueba", "nombre": "Paco", "caracter": "novato", "habilidad": hab, "farol": 0, "agresividad": 30, "tipo": "rival"}
    d.update(kw)
    return d


# ------------------------------------------------------------------ datos, lugares y editor
def test_los_datos_se_cargan_y_un_mod_los_cambia(tmp_path, monkeypatch):
    d = M.cargar_datos(con_mods=False)
    for clave in M.SECCIONES_OCIO:
        assert d[clave], clave
    ids = {g["id"] for g in d["juegos_ocio"]}
    assert ids == {"billar", "dardos", "pulsos", "poquer", "bolos", "golf", "tenis", "caballos", "caza", "pruebas"}
    assert any(r.get("caracter") == "farolero" for r in d["rivales_ocio"])
    assert any(x.get("protegida") for x in d["presas_caza"]) and len(d["pruebas_deportivas"][-1]["tramos"]) == 3
    # un mod añade un rival y cambia lo que cuesta el golf
    import json
    carpeta = tmp_path / "mods"
    carpeta.mkdir()
    (carpeta / "ocio.json").write_text(json.dumps({"rivales_ocio": [{"id": "nuevo", "nombre": "Rita la del Mod", "habilidad": 90}],
                                                    "juegos_ocio": [{"id": "golf", "nombre": "Golf", "lugares": ["golf"], "precio": 5}]}), encoding="utf-8")
    monkeypatch.setattr(rutas, "MODS", str(carpeta))
    d2 = M.cargar_datos(con_mods=True)
    assert any(r["id"] == "nuevo" for r in d2["rivales_ocio"])
    assert next(g for g in d2["juegos_ocio"] if g["id"] == "golf")["precio"] == 5
    M.cargar_datos()


def test_lugares_nuevos_y_lo_que_se_juega_en_cada_sitio(robot):
    p = robot.nueva_partida()
    esperado = {"bar_gaviota": {"billar", "dardos"}, "taberna_puerto": {"billar", "dardos", "pulsos", "poquer"}, "casino": {"poquer", "caballos"}, "golf": {"golf"},
                "bolera_pb": {"bolos"}, "club_deportivo_pb": {"tenis", "pruebas"}, "pistas_playa": {"tenis", "pruebas"}, "hipodromo": {"caballos"},
                "sl_apuestas": {"caballos"}, "sl_bolera": {"bolos"}, "vs_coto": {"caza"}, "ff_coto": {"caza"}}
    for lid, juegos in esperado.items():
        l = p.lug(lid)
        assert l is not None, lid
        assert {g["id"] for g in ocio.juegos_en(p, l)} == juegos, lid
    # el bar de Encarna: además de lo de siempre, billar y dardos
    from juego import menus_juego
    p.j.dinero = 500
    menus_juego.lugar(p, p.lug("bar_gaviota"))
    textos = _textos(robot)
    assert "Jugar al billar" in textos and "Jugar a los dardos" in textos and "Jugar al dominó" in textos
    robot.app.cerrar(robot.app.pila[-1])
    # el campo de golf, que era solo un sitio, ahora tiene su menú
    menus_juego.lugar(p, p.lug("golf"))
    assert "Jugar al golf" in _textos(robot)
    robot.app.cerrar(robot.app.pila[-1])
    # en la comisaría y en la armería se sacan las licencias
    menus_juego.lugar(p, p.lug("comisaria") or next(l for l in p.lugares.values() if l.tipo == "comisaria"))
    assert any(t.startswith("Licencia de caza: no la tienes") for t in _textos(robot))
    robot.app.cerrar(robot.app.pila[-1])


def test_el_editor_edita_todo_lo_nuevo():
    from editor.esquema import ESQUEMAS, SECCIONES, TIPOS_LUGAR
    from editor import modelo
    claves = {s[0] for s in SECCIONES}
    assert set(M.SECCIONES_OCIO) <= claves
    assert {"bolera", "club_deportivo", "apuestas", "coto"} <= {t for t, _ in TIPOS_LUGAR}
    assert {"ocio", "directo"} <= {cp["k"] for cp in ESQUEMAS["lugar"]["campos"]}
    assert "ocio" in {cp["k"] for cp in ESQUEMAS["actividad"]["campos"]}
    cat = modelo.Catalogo()
    assert dict(cat.opciones("juego_ocio"))["bolos"] == "Bolos" and dict(cat.opciones("presa_caza")) and dict(cat.opciones("licencia_ocio"))
    for clave, _, esq in SECCIONES:
        if clave in M.SECCIONES_OCIO:
            for x in cat.elementos_base(clave):
                assert modelo.empaquetar(esq, modelo.desempaquetar(esq, x)) == {k: v for k, v in x.items() if v not in modelo.VACIOS and v is not False}, (clave, x.get("id"))
    # un mod hecho con el editor con una mesa de póquer y una prueba se comprueba sin errores
    m = modelo.Mod()
    m.secciones["mesas_poquer"].append({"id": "mia", "nombre": "Mi mesa", "tipos": ["bar"], "ciega": 2, "entrada": 50})
    m.secciones["pruebas_deportivas"].append({"id": "mia", "nombre": "Mi carrera", "tipos": ["club_deportivo"], "tramos": [{"modo": "correr", "metros": 3000}]})
    errores, _ = modelo.comprobar(m, cat)
    assert not errores, errores


def test_partida_antigua_sin_tiempo_libre(robot):
    from juego.entidades import Jugador
    p = robot.nueva_partida()
    d = p.j.a_dict()
    d.pop("ocio")
    j = Jugador()
    j.de_dict(d)
    assert j.ocio == {}
    p.j = j
    o = ocio.estado(p)
    assert o["licencias"] == {} and o["capturas"] == []


# ------------------------------------------------------------------ la puntería por tono
def test_la_punteria_por_tono_suena_del_lado_y_da_el_toque_doble(robot, monkeypatch):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    oidos = []
    real = robot.app.son
    monkeypatch.setattr(robot.app, "son", lambda nombre, **kw: (oidos.append((nombre, kw)), real(nombre, **kw))[1])
    t = oj.Dardos(robot.app, p, {"juego": "dardos", "rival": {"tipo": "solo"}, "apuesta": 0})
    robot.app.abrir(t)
    robot.tecla(pygame.K_RETURN)
    m = t.mira
    assert m is not None and "toque doble" in robot.dicho()
    oidos.clear()
    robot.frames(15)
    tono = [kw for n, kw in oidos if n == "punteria_tono"]
    assert tono and all((kw["pan"] > 0) == (m["obj"] > m["x"]) for kw in tono)       # suena del lado hacia el que hay que ir
    _centrar_sin_fijar = lambda: None    # noqa: E731
    del _centrar_sin_fijar
    for _ in range(200):
        err = m["x"] - m["obj"]
        if abs(err) <= m["tol"]:
            break
        robot.tecla(pygame.K_LEFT if err > 0 else pygame.K_RIGHT)
    oidos.clear()
    robot.frames(15)
    assert any(n == "punteria_centro" for n, _ in oidos)                                 # bien apuntado: el toque doble
    robot.tecla(pygame.K_RETURN)
    assert t.barrido is not None
    oidos.clear()
    robot.frames(90)
    assert any(n == "punteria_centro" for n, _ in oidos) and any(n == "punteria_tono" for n, _ in oidos)
    robot.tecla(pygame.K_F1)
    assert "Flecha izquierda y flecha derecha" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is p and "Lo dejas a medias" in robot.dicho()


# ------------------------------------------------------------------ billar, dardos y bolos
def test_billar_contra_un_rival_con_apuesta(robot):
    p = robot.nueva_partida()
    p.j.dinero = 1000
    from juego import menus_juego
    menus_juego.lugar(p, p.lug("bar_gaviota"))
    elegir(robot, "Jugar al billar")
    m = robot.app.pila[-1]
    assert any(t.startswith("Retar a") for t in _textos(robot)) and any(t.startswith("Apuesta: ") for t in _textos(robot))
    elegir(robot, "Retar a")
    from juego import ocio_juegos as oj
    elegir(robot, "Empezar")
    t = robot.app.pila[-1]
    assert isinstance(t, oj.Billar) and t.ctx["apuesta"] == 50 and p.j.dinero == 1000 - 52
    t.rival["habilidad"] = 0                                     # un rival que no mete casi nada
    assert "bola ocho" in robot.dicho()
    _jugar(robot, t, _intro_si_libre)
    assert "Ganas la partida" in robot.dicho() or "gana la partida" in robot.dicho()
    assert ocio.estado(p)["jugadas"]["billar"] == 1
    del m


def test_dardos_solo_apunta_el_record(robot):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    t = ocio.lanzar(p, {"juego": "dardos", "rival": {"tipo": "solo", "nombre": "nadie"}, "apuesta": 0, "record": "dardos"})
    assert isinstance(t, oj.Dardos)
    robot.tecla(pygame.K_DOWN)                                   # otra zona de la diana
    assert "Tiras a" in robot.dicho()
    _jugar(robot, t, _intro_si_libre)
    assert "Fin de la partida" in robot.dicho()
    assert ocio.estado(p)["records"]["dardos"] >= 5 * 3 * 20     # bien apuntado, cada dardo cae en su zona


def test_bolos_contra_alguien_del_local(robot):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    p.j.dinero = 100
    t = ocio.lanzar(p, {"juego": "bolos", "rival": _rival(0), "apuesta": 10})
    assert isinstance(t, oj.Bolos)
    _jugar(robot, t, _intro_si_libre)
    assert "Fin de la partida: tú" in robot.dicho()
    assert t.total >= 5 * 9                                       # bien apuntado, casi todo plenos


def test_derribo_de_los_bolos():
    from juego import ocio_juegos as oj
    b = oj.Bolos.__new__(oj.Bolos)
    b.rng = random.Random(3)
    assert all(b.derribo(1.0, 4) == 4 for _ in range(20))
    assert all(0 <= b.derribo(0.3, 10) <= 9 for _ in range(50))
    assert max(b.derribo(0.0, 10) for _ in range(50)) <= 2


# ------------------------------------------------------------------ golf
def test_golf_en_el_club_de_la_colina(robot):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    p.j.dinero = 500
    from juego import menus_juego
    menus_juego.lugar(p, p.lug("golf"))
    elegir(robot, "Jugar al golf")
    elegir(robot, "Jugar solo")
    elegir(robot, "Empezar")
    t = robot.app.pila[-1]
    assert isinstance(t, oj.Golf) and len(t.hoyos) == 3 and p.j.dinero == 440
    assert "Viento" in robot.dicho() or "viento" in robot.dicho()
    robot.tecla(pygame.K_n)
    assert "Faltan" in robot.dicho()
    robot.tecla(pygame.K_DOWN)
    assert "hasta" in robot.dicho()
    robot.tecla(pygame.K_UP)
    _jugar(robot, t, _intro_si_libre)
    assert "Fin de la vuelta" in robot.dicho()
    golpes = ocio.estado(p)["records"]["golf_3"]
    assert 3 <= golpes <= sum(int(h["par"]) + AJ.entero("golf_golpes_tope") for h in t.hoyos)


def test_golf_el_viento_cuenta(robot):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    t = oj.Golf(robot.app, p, {"juego": "golf", "rival": {"tipo": "solo"}, "apuesta": 0, "hoyos": 1})
    t.viento = (25.0, 25.0, 0.0)                                  # viento fuerte de la izquierda: hay que apuntar a la izquierda
    assert t._ideal() < 0 and "izquierda" in t.viento_txt() and "toques" in t.viento_txt()
    t.viento = (1.0, 0.5, 0.0)
    assert "Casi no hay viento" in t.viento_txt()


# ------------------------------------------------------------------ tenis y pulsos
def test_tenis_la_pelota_se_oye_venir(robot):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    t = ocio.lanzar(p, {"juego": "tenis", "rival": _rival(0), "apuesta": 0})
    assert isinstance(t, oj.Tenis)

    def golpear(robot, t):
        if t.fase == "saque" and t.saca == "yo" and not t.cola:
            robot.tecla(pygame.K_RETURN)
        elif t.fase == "viene" and t.reloj >= t.t_bote + 0.08:
            robot.tecla({-1: pygame.K_LEFT, 0: pygame.K_UP, 1: pygame.K_RIGHT}[t.lado])
    _jugar(robot, t, golpear, tope=60000)
    assert "Ganas el partido" in robot.dicho()
    assert t.mis_j == AJ.entero("tenis_juegos") and t.sus_j == 0


def test_tenis_golpear_antes_del_bote_es_perder_el_punto(robot):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    t = oj.Tenis(robot.app, p, {"juego": "tenis", "rival": _rival(50), "apuesta": 0})
    robot.app.abrir(t)
    t.cola = []
    t._bola()
    robot.tecla({-1: pygame.K_LEFT, 0: pygame.K_UP, 1: pygame.K_RIGHT}[t.lado])
    assert t.sus == 1 and "antes del bote" in robot.dicho()


def test_pulsos_con_la_fuerza_del_gimnasio(robot):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    p.j.salud_max = 150.0
    assert ocio.fuerza_gimnasio(p) == 1.0
    t = ocio.lanzar(p, {"juego": "pulsos", "rival": _rival(50, fuerza=50), "apuesta": 0})
    assert isinstance(t, oj.Pulsos) and "gimnasio" in robot.dicho()

    def a_ritmo(robot, t):
        if t.empezado and 0 < t.reloj - t.ultimo_golpe < 0.04:
            robot.tecla(pygame.K_RETURN)
    _jugar(robot, t, a_ritmo, tope=4000)
    assert "Le tumbas el brazo" in robot.dicho()


def test_pulsos_a_destiempo_pierdes(robot):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    t = ocio.lanzar(p, {"juego": "pulsos", "rival": _rival(80, fuerza=90), "apuesta": 0})

    def a_destiempo(robot, t):
        if t.empezado and abs(t.reloj - t.ultimo_golpe - AJ("pulso_ritmo") / 2) < 0.02:
            robot.tecla(pygame.K_RETURN)
    _jugar(robot, t, a_destiempo, tope=6000)
    assert "te tumba el brazo" in robot.dicho()
    assert isinstance(t, oj.Pulsos)


# ------------------------------------------------------------------ póquer
def test_poquer_las_jugadas_se_comparan_bien():
    from juego.ocio_poquer import valor, jugada_txt, repartir_bote
    c = lambda s: [(int({"A": 14, "K": 13, "Q": 12, "J": 11, "T": 10}.get(x[0], x[0])), "pcdt".index(x[1])) for x in s.split()]   # noqa: E731
    real = valor(c("Ap Kp Qp Jp Tp 2c 3d"))
    poker = valor(c("9p 9c 9d 9t Kp 2c 3d"))
    full = valor(c("9p 9c 9d Kt Kp 2c 3d"))
    color = valor(c("2p 7p 9p Jp Kp 3c 4d"))
    escalera = valor(c("Ac 2p 3d 4t 5p 9c Kd"))
    doble = valor(c("Ac Ap 3d 3t 5p 9c Kd"))
    assert real > poker > full > color > escalera > doble
    assert jugada_txt(real) == "escalera real" and escalera == (4, 5)
    assert jugada_txt(full) == "full de 9 y reyes"
    # botes aparte: quien va con todo solo gana lo que pudo igualar
    j = [{"total": 100, "fuera": False}, {"total": 300, "fuera": False}, {"total": 300, "fuera": False}]
    gana = repartir_bote(j, {0: (9,), 1: (5,), 2: (1,)})
    assert gana == {0: 300, 1: 400}
    j = [{"total": 50, "fuera": True}, {"total": 200, "fuera": False}]
    assert repartir_bote(j, {1: (0,)}) == {1: 250}


def test_poquer_en_la_trastienda(robot):
    p = robot.nueva_partida()
    p.j.dinero = 1000
    from juego import menus_juego
    menus_juego.lugar(p, p.lug("taberna_puerto"))
    elegir(robot, "Póquer en la trastienda")
    elegir(robot, "La partida de la trastienda")
    m = robot.app.pila[-1]
    assert p.j.dinero == 700 and "fichas" in m.titulo and "Te sientas con 300 fichas" in robot.dicho()
    for _ in range(6):
        if not any(x.startswith("Repartir") for x in _textos(robot)):
            break
        elegir(robot, "Repartir")
        assert "Tus cartas" in robot.dicho() or "No te quedan fichas" in robot.dicho()
        for _ in range(60):
            textos = _textos(robot)
            if any(x.startswith(("Repartir", "Levantarte")) for x in textos):
                break
            assert any(x.startswith("Tus cartas:") for x in textos) and any(x.startswith("El bote:") for x in textos)
            elegir(robot, next(x for x in textos if x.startswith(("Pasar", "Igualar", "Ir con todo"))))
        assert robot.app.pila[-1] is m
    elegir(robot, "Levantarte")
    assert m not in robot.app.pila and "Te levantas con" in robot.dicho()
    assert ocio.estado(p)["jugadas"]["poquer"] == 1


def test_poquer_los_rivales_van_de_farol_y_se_conservan_las_fichas(robot):
    from juego import ocio_poquer as op
    p = robot.nueva_partida()
    rivales = [{"nombre": "Rocco", "habilidad": 55, "farol": 100, "agresividad": 90}, {"nombre": "Paco", "habilidad": 45, "farol": 0, "agresividad": 10}]
    mesa = op.Mesa(p, {"ciega": 5, "entrada": 200}, rivales, random.Random(5))
    total = sum(j["fichas"] for j in mesa.jugadores)
    subidas = 0
    for _ in range(12):
        if len(mesa.jugadores) < 2 or mesa.yo()["fichas"] <= 0:
            break
        mesa.nueva_mano()
        while mesa.avanzar():
            mesa.accion(0, "igualar" if mesa.coste(0) > 0 else "pasar")
            mesa.turno = mesa.siguiente(0)
        txt = mesa.contar()
        subidas += txt.count("sube a") + txt.count("va con todo")
        assert sum(j["fichas"] for j in mesa.jugadores) == total           # las fichas ni se crean ni se pierden
    assert subidas > 0


# ------------------------------------------------------------------ caballos
def test_caballos_cuotas_y_carrera_en_directo(robot, monkeypatch):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    p.j.dinero = 500
    l = p.lug("hipodromo")
    carreras = ocio.carreras_del_dia(p, l)
    assert len(carreras) == AJ.entero("caballos_carreras_dia") and carreras == ocio.carreras_del_dia(p, l)    # el mismo día, las mismas
    c = carreras[0]
    fav = max(c["corredores"], key=lambda x: x["prob"])
    assert fav["cuota"] == min(x["cuota"] for x in c["corredores"]) and all(x["cuota"] >= 1.1 for x in c["corredores"])
    monkeypatch.setitem(AJ.n, "caballos_duracion", 4)
    from juego import menus_juego
    menus_juego.lugar(p, l)
    assert "Cuatro carreras cada tarde" in robot.dicho()            # el hipódromo abre su menú, con su descripción
    assert robot.app.pila[-1].opciones[0].texto == "Apostar a las carreras de caballos"
    elegir(robot, "Apostar a las carreras de caballos")             # lo primero: Intro lleva a las carreras
    elegir(robot, "Carrera 1")
    assert any("se paga" in t for t in _textos(robot))
    elegir(robot, "Apostar")
    t = robot.app.pila[-1]
    assert isinstance(t, oj.CarreraCaballos) and t.ctx["directo"] and p.j.dinero == 480
    t.llegada = [t.ctx["caballo"]] + [x for x in t.llegada if x != t.ctx["caballo"]]      # que gane el nuestro
    for _ in range(600):
        if t not in robot.app.pila:
            break
        robot.frames(1)
    assert t not in robot.app.pila and "Cobras" in robot.dicho()
    cab = next(x for x in c["corredores"] if x["id"] == t.ctx["caballo"])
    assert p.j.dinero == 480 + int(round(20 * cab["cuota"]))
    # la casa de apuestas de San Lucero: por la radio, y la misma carrera no se puede volver a apostar
    menus_juego.lugar(p, l)
    elegir(robot, "Apostar a las carreras de caballos")
    assert any("Ya corrida" in x for x in _textos(robot))
    for _ in range(4):                                              # las carreras y el menú del hipódromo, que desde la 1.8.7 se abre antes
        if robot.app.pila[-1] is p:
            break
        robot.app.cerrar(robot.app.pila[-1])
    assert robot.app.pila[-1] is p
    assert not p.lug("sl_apuestas").get("directo")


# ------------------------------------------------------------------ caza
def _caza(robot, p, monkeypatch, presa_id):
    from juego import ocio_juegos as oj
    t = oj.Caza(robot.app, p, {"juego": "caza", "lugar": "vs_coto", "arma": "escopeta", "cartuchos": 5, "alquilada": True, "rival": {"tipo": "solo"}, "apuesta": 0})
    robot.app.abrir(t)
    pr = ocio.de(p, "presas_caza", presa_id)
    a = {"presa": pr, "ang": t.rumbo + 30, "dist": 20.0, "t_son": 0.05, "vida": 99.0}
    t.animales = [a]
    robot.frames(3)
    assert t.ultimo is a
    robot.tecla(pygame.K_RIGHT)
    robot.tecla(pygame.K_RIGHT)
    robot.tecla(pygame.K_n)
    assert "delante" in robot.dicho()
    monkeypatch.setattr(t.rng, "random", lambda: 0.0)
    robot.tecla(pygame.K_RETURN)
    return t


def test_caza_sin_licencia_multa(robot, monkeypatch):
    p = robot.nueva_partida()
    p.cambiar_mapa("villaseca", *p.pos())
    p.j.dinero = 2000
    assert ocio.estacion(p)[0] == "otoño" and ocio.en_temporada(p, ocio.de(p, "presas_caza", "conejo"))
    monkeypatch.setitem(AJ.n, "caza_guarda_prob", 100)
    t = _caza(robot, p, monkeypatch, "conejo")
    assert "Multa de 600 euros" in robot.dicho() and p.j.dinero == 1400 and not ocio.estado(p)["capturas"]
    robot.tecla(pygame.K_ESCAPE)
    assert t not in robot.app.pila


def test_caza_con_licencia_y_en_temporada(robot, monkeypatch):
    p = robot.nueva_partida()
    p.cambiar_mapa("villaseca", *p.pos())
    p.j.dinero = 2000
    assert ocio.sacar_licencia(p, ocio.de(p, "licencias_ocio", "caza"))
    assert p.j.dinero == 1820 and ocio.licencia_vale(p, "caza")
    assert not ocio.sacar_licencia(p, ocio.de(p, "licencias_ocio", "caza_mayor")) is None
    _caza(robot, p, monkeypatch, "conejo")
    assert "Abates un conejo" in robot.dicho() and len(ocio.estado(p)["capturas"]) == 1
    # el jabalí es caza mayor: sin ese permiso, otra multa
    monkeypatch.setitem(AJ.n, "caza_guarda_prob", 100)
    p.j.ocio["licencias"].pop("caza_mayor", None)
    robot.app.cerrar(robot.app.pila[-1])
    _caza(robot, p, monkeypatch, "jabali")
    assert "Multa" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    # vender en el coto
    from juego import menus_juego
    dinero = p.j.dinero
    menus_juego.lugar(p, p.lug("vs_coto"))
    elegir(robot, "Vender la carne")
    assert p.j.dinero > dinero and not ocio.estado(p)["capturas"]


def test_caza_la_veda_y_las_estaciones(robot):
    p = robot.nueva_partida()
    n = AJ.entero("caza_dias_estacion")
    p.dia = 1 + 2 * n                                             # primavera
    assert ocio.estacion(p)[0] == "primavera"
    assert not ocio.en_temporada(p, ocio.de(p, "presas_caza", "conejo")) and ocio.en_temporada(p, ocio.de(p, "presas_caza", "jabali"))
    assert not ocio.en_temporada(p, ocio.de(p, "presas_caza", "lince"))
    assert "En veda" in ocio.temporada_txt(p) and "Protegidas siempre: lince" in ocio.temporada_txt(p)


def test_la_jornada_de_caza_se_oye(robot, monkeypatch):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    p.cambiar_mapa("fuentefria", *p.pos())
    monkeypatch.setitem(AJ.n, "caza_segundos", 12)
    oidos = []
    real = robot.app.son
    monkeypatch.setattr(robot.app, "son", lambda nombre, **kw: (oidos.append(nombre), real(nombre, **kw))[1])
    from juego import menus_juego
    menus_juego.lugar(p, p.lug("ff_coto"))
    p.j.dinero = 100
    elegir(robot, "Salir a cazar")
    t = robot.app.pila[-1]
    assert isinstance(t, oj.Caza) and t.ctx["alquilada"] and p.j.dinero == 60
    robot.tecla(pygame.K_d)
    robot.tecla(pygame.K_DOWN)
    assert "Te agachas" in robot.dicho()
    for _ in range(int(13 * 30)):
        if t not in robot.app.pila:
            break
        robot.frames(1)
    assert t not in robot.app.pila and "se acaba la jornada" in robot.dicho()
    assert "caza_reclamo" in oidos and any(x in oidos for x in ("caza_crujido", "caza_pasos"))


# ------------------------------------------------------------------ carreras deportivas
def _correr(robot, t, tope=20000):
    k = [pygame.K_LEFT]

    def ritmo(robot, t):
        if t.estado == "transicion":
            robot.tecla(pygame.K_RETURN)
        elif t.estado == "marcha" and t.reloj - t.t_ultima >= AJ("ritmo_" + t._modo()):
            robot.tecla(k[0])
            k[0] = pygame.K_RIGHT if k[0] == pygame.K_LEFT else pygame.K_LEFT
            if t._modo() == "nadar" and t.sin_aire >= AJ.entero("prueba_respirar_cada"):
                robot.tecla(pygame.K_UP)
    _jugar(robot, t, ritmo, tope)


def test_carrera_popular_con_premio_y_records(robot, monkeypatch):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    p.j.dinero = 100
    monkeypatch.setitem(AJ.n, "prueba_escala", 400)
    from juego import menus_juego
    menus_juego.lugar(p, p.lug("club_deportivo_pb"))
    elegir(robot, "Carreras deportivas")
    elegir(robot, "Carrera popular")
    t = robot.app.pila[-1]
    assert isinstance(t, oj.Prueba) and p.j.dinero == 85 and len(t.rivales) == 5
    robot.tecla(pygame.K_TAB)
    _correr(robot, t)
    assert "¡Meta!" in robot.dicho() and "Llegas primero" in robot.dicho()
    assert p.j.dinero == 85 + 300
    assert ocio.estado(p)["records"]["prueba_carrera_10k"] > 0


def test_triatlon_con_sus_tres_tramos(robot, monkeypatch):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    monkeypatch.setitem(AJ.n, "prueba_escala", 400)
    pr = ocio.de(p, "pruebas_deportivas", "triatlon")
    t = oj.Prueba(robot.app, p, {"juego": "pruebas", "prueba": pr, "rival": {"tipo": "solo"}, "apuesta": 0})
    robot.app.abrir(t)
    modos = set()
    _orig = t._empezar_tramo

    def apuntar():
        modos.add(t._modo())
        _orig()
    t._empezar_tramo = apuntar
    _correr(robot, t)
    assert modos == {"nadar", "bici", "correr"} and "¡Meta!" in robot.dicho()


def test_un_rival_va_por_delante_si_no_llevas_el_ritmo(robot, monkeypatch):
    from juego import ocio_juegos as oj
    p = robot.nueva_partida()
    pr = ocio.de(p, "pruebas_deportivas", "carrera_10k")
    t = oj.Prueba(robot.app, p, {"juego": "pruebas", "prueba": pr, "rival": {"tipo": "solo"}, "apuesta": 0})
    t.estado = "marcha"
    t.t = 600
    t.m = 100
    assert t._puesto() == len(t.rivales) + 1 and "de 6" in t.marcador()


# ------------------------------------------------------------------ citas, amigos y quien va contigo
def test_bolos_como_plan_de_cita(robot, monkeypatch):
    from juego import encuentros, ocio_juegos as oj
    from juego.menus import Dialogo
    p = robot.nueva_partida()
    p.cfg["adultos"] = True
    monkeypatch.setitem(AJ.n, "bolos_tiradas", 1)
    pers = p.persona_social("lucia")
    p.j.pareja = "lucia"
    p.j.dinero = 200
    act = next(a for a in p.dato_adulto("actividades") if a["id"] == "bolos")
    assert act["ocio"] == "bolos" and encuentros.sitio_para(p, act, p.lug(pers["lugar"])).tipo == "bolera"
    encuentros.iniciar_cita(p, pers, act, p.lug("bolera_pb"))
    t = robot.app.pila[-1]
    assert isinstance(t, oj.Bolos) and t.rival["nombre"] == "Lucía Ferrer" and t.rival["tipo"] == "cita"
    for _ in range(3000):
        if robot.app.pila[-1] is not t:
            break
        if t.mira is not None and not t.cola:
            _centrar(robot, t)
        elif t.barrido is not None and not t.cola:
            _fuerza(robot, t)
        else:
            _intro_si_libre(robot, t)
        robot.frames(1)
    assert isinstance(robot.app.pila[-1], Dialogo)
    assert p.relacion("lucia")["citas"] == 1 and p.j.dinero == 180


def test_jugar_con_un_amigo_y_con_quien_va_contigo(robot):
    p = robot.nueva_partida()
    p.j.dinero = 500
    p.j.conocidos.append({"nombre": "Rosa", "genero": "m", "edad": 30, "oficio": "panadera", "caracter": "alegre", "mapa": "puerto_bravo", "dia": 1, "ultimo": 0})
    g = ocio.de(p, "juegos_ocio", "dardos")
    m = ocio.menu_partida(p, p.lug("bar_gaviota"), g)
    assert "Llamar a Rosa para echar una partida" in _textos(robot)
    m.rng_amigo = None
    import random as _r
    viejo = _r.Random.random
    try:
        _r.Random.random = lambda self: 0.9
        elegir(robot, "Llamar a Rosa")
    finally:
        _r.Random.random = viejo
    assert "Contra: Rosa" in _textos(robot)[0]
    elegir(robot, "Empezar")
    t = robot.app.pila[-1]
    t.acabar("gana", 10, "")
    assert p.j.conocidos[-1]["amistad"] == AJ.entero("amistad_gana")
    # con alguien que va contigo de paseo
    p.acompanante = {"pid": "lucia", "nombre": "Lucía", "lugar": "chiringuito", "puntos": 0}
    ocio.menu_partida(p, p.lug("bar_gaviota"), g)
    assert "Jugar con Lucía, que va contigo" in _textos(robot)
    elegir(robot, "Jugar con Lucía")
    elegir(robot, "Empezar")
    robot.app.pila[-1].acabar("pierde", 0, "")
    assert p.acompanante["puntos"] == AJ.entero("afinidad_gana")


# ------------------------------------------------------------------ en línea
class _Red:
    id = 1
    conectado = True

    def __init__(self):
        self.enviado = []

    def enviar(self, d):
        self.enviado.append(d)


def test_retos_con_los_amigos_conectados(robot):
    from juego.online import Remoto
    p = robot.nueva_partida()
    p.j.dinero = 500
    p.red = _Red()
    p.remotos = {2: Remoto(2, "Ana")}
    ok, txt = p.proponer_desafio("golf", 50, 3)
    assert ok and p.coop["tipo"] == "desafio" and "golf a 3 hoyos" in p.coop_txt()
    p._coop_mensaje(2, "Ana", {"que": "acepto"})
    ok, _ = p.empezar_coop()
    assert ok and p.j.dinero == 450
    from juego import ocio_juegos as oj
    t = robot.app.pila[-1]
    assert isinstance(t, oj.Golf) and t.ctx["desafio"] and t.solo()
    p._coop_mensaje(2, "Ana", {"que": "puntos", "n": 15})
    t.golpes_total = 12
    t.acabar("solo", 12, "")
    assert p.coop is None and p.j.dinero == 550 and "Ganas el reto" in robot.dicho()      # en el golf gana quien da menos golpes
    assert any(d["d"].get("que") == "puntos" for d in p.red.enviado)
    # un amigo te reta a los dardos y gana él
    p._coop_mensaje(2, "Ana", {"que": "propuesta", "tipo": "desafio", "juego": "dardos", "apuesta": 20})
    assert p.coop and "te reta" in robot.dicho()
    p.aceptar_coop()
    p._coop_mensaje(2, "Ana", {"que": "salida", "participantes": [1, 2]})
    t = robot.app.pila[-1]
    assert isinstance(t, oj.Dardos)
    t.acabar("solo", 40, "")
    p._coop_mensaje(2, "Ana", {"que": "puntos", "n": 90})
    assert p.coop is None and "Has perdido el reto" in robot.dicho() and "Gana Ana" in robot.dicho()
    p.red = None
    p.remotos = {}


def test_en_un_servidor_no_hay_retos_y_se_dice(robot):
    p = robot.nueva_partida()
    p.en_servidor = True
    try:
        ok, txt = p.proponer_desafio("bolos", 0)
        assert not ok and "servidor" in txt
        ocio.menu_partida(p, p.lug("bolera_pb"), ocio.de(p, "juegos_ocio", "bolos"))
        assert "Retar a otros jugadores: no se puede en un servidor" in _textos(robot)
    finally:
        p.en_servidor = False


# ------------------------------------------------------------------ teclas, mando, ayuda y sonidos
def test_las_teclas_de_los_juegos_tienen_mando_y_estan_en_la_ayuda():
    from juego import ayuda, mando
    from test_171_mando import _teclas_de
    for juego, lista in ayuda.TECLAS_OCIO.items():
        assert juego in ayuda.TITULOS_OCIO
        for etiqueta, que in lista:
            teclas = _teclas_de(etiqueta)
            assert teclas is not None, etiqueta
            for k, mod in teclas:
                assert mod == 0 and k in mando.PANTALLA.values(), (juego, etiqueta)
    assert set(ayuda.TECLAS_OCIO) - {"comunes"} == {"billar", "dardos", "bolos", "golf", "tenis", "pulsos", "caballos", "caza", "pruebas",
                                                          "ajedrez", "karaoke", "pesca", "duelo", "grabacion", "oido", "bingo"}      # los de la 1.8.3 (test_183_ocio_mesa.py y test_183_golpes_oficios.py)
    from herramientas import generar_datos
    html = generar_datos.html_teclas()
    assert "Tiempo libre: caza" in html and "el reclamo" in html


def test_la_ayuda_del_juego_dice_las_teclas(robot):
    from juego import menus_juego
    robot.nueva_partida()
    menus_juego.ayuda_teclas(robot.app, "todo")
    textos = robot.textos_arbol()                                # por categorías: en otras pantallas, los juegos del tiempo libre
    assert any(t.startswith("D: el reclamo") or t.startswith("Caza. D: el reclamo") for t in textos) and any(t.startswith("Pulsos") for t in textos)


NUEVOS = ("punteria_tono", "punteria_centro", "billar_tacada", "billar_tronera", "dardo", "bolos_rodar", "bolos_pleno", "golf_golpe", "golf_hoyo", "tenis_golpe",
          "tenis_bote", "pulso_ritmo", "pulso_mesa", "cartas", "fichas", "caballos_galope", "hipodromo_salida", "caza_crujido", "caza_pasos", "caza_reclamo",
          "caza_huye", "silbato")


def test_los_sonidos_nuevos_estan_en_todas_partes():
    from juego import catalogo_sonidos, sintesis
    S = sintesis._ocio()
    assert set(NUEVOS) <= set(S)                       # en _ocio() van también los de los vehículos y del mostrador, que se unieron después
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for s in NUEVOS:
        assert s in catalogo_sonidos.FICHAS, s
        assert os.path.exists(os.path.join(base, "data", "sonidos", "por_defecto", s + ".flac")), s
        assert os.path.exists(os.path.join(base, "componentes_extra", "sonidos_genny", "pack", s + ".flac")), s
        assert not catalogo_sonidos.es_orientacion(s)
    assert sintesis.es_bucle("caballos_galope")
    # cada uno con su semilla: los demás sonidos no cambian
    from juego.sintesis import generar
    todos = generar()
    for s in NUEVOS:
        assert (todos[s] == S[s]).all()
