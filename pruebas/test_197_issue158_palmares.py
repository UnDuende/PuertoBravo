"""Issue 158: cada vehículo guarda las carreras que ha ganado, legales e ilegales, y eso sube lo que vale al venderlo.

- juego/palmares.py (p.sis.palmares): se apunta al ganar una carrera (trabajos.py) o un pique (carreras_ilegales.py), va
  con la ficha del vehículo (garaje, partida guardada, servidor), lo paga el desguace con su tope y lo dice al tasar, sale
  en la ficha de Mis vehículos, y un coche robado con piques es más reconocible para la policía.
- Las cifras y las frases, en vida.json, sección desguace. Las opciones, palmares_valor y palmares_policia."""
import random
import time

import pygame

from ayudas import partida, texto
from ayudas.menus import cambiar_opcion
from juego import config, desguace as D, menus_juego, misvehiculos, opciones_dep, palmares as PAL
from juego.menus import Menu


def _desguace(p):
    return next(x for x in p.mundo.lugares.values() if x.tipo == "desguace" and x.mapa == p.mundo.id)


def _coche(p, modelo="sedan", robado=False, x=None, y=None):
    if x is None:
        x, y, _ = p.plaza_cercana()
    v = p.crear_vehiculo(modelo, x, y, 0, "aparcado")
    v.cerrado = False
    p.j.x, p.j.y = x + 2, y
    p._subir(v, robado, callar=True)
    if not robado:
        v.propio, v.robado = True, False
    return v


def _carrera(p):
    return next(c for c in p.datos["carreras"] if c.get("mapa", "puerto_bravo") == p.mundo.id and c.get("tipo") != "aire")


def _ganar_carrera(p, c):
    """Corre la carrera `c` hasta la meta: el vehículo pasa por el último punto de control."""
    p.empezar_carrera(c)
    t = p.trabajo
    t["idx"] = len(t["puntos"]) - 1
    v = p.j.veh
    v.x, v.y = t["puntos"][-1]
    p.j.x, p.j.y = v.x, v.y
    p.actualizar_trabajo(0.01)
    assert p.trabajo is None


def _ganar_pique(p, l):
    """Una carrera ilegal que sale de `l` y que llegas el primero."""
    p.ci_empezar(l, [dict(next(iter(__import__("juego.carreras_ilegales", fromlist=["x"]).PILOTOS)))], 100)
    a = p.ci()["actual"]
    assert a is not None and a["lugar"] == l.id
    p._ci_meta(a, 1)


def _taller(p):
    return next(x for x in p.mundo.lugares.values() if x.tipo == "taller" and x.mapa == p.mundo.id)


# ====================================================================== las opciones
def test_las_opciones_de_serie_en_su_seccion_con_su_ayuda(robot):
    assert config.POR_DEFECTO["palmares_valor"] is True and config.POR_DEFECTO["palmares_policia"] is True
    assert {"palmares_valor", "palmares_policia"} <= set(opciones_dep.FOTO)       # viajan con la partida guardada
    for clave in ("palmares_valor", "palmares_policia"):
        c = cambiar_opcion(robot, clave)
        assert c.seccion.startswith("Movimiento y conducción"), c.seccion
        assert c.antes is True and c.despues is False and c.texto_antes.endswith(": sí") and c.texto_despues.endswith(": no")
        assert len(c.ayuda) > 150 and "Con no" in c.ayuda


# ====================================================================== ganar suma al vehículo
def test_ganar_una_carrera_legal_suma_al_vehiculo_y_se_dice(robot):
    p = partida(robot, dinero=0)
    v = _coche(p)
    c = _carrera(p)
    _ganar_carrera(p, c)
    assert v.palmares == {"legales": {c["id"]: 1}}
    assert "suma una victoria más a su palmarés: ya lleva una carrera" in robot.dicho(), robot.dicho()[-300:]
    _ganar_carrera(p, c)
    assert v.palmares == {"legales": {c["id"]: 2}} and "ya lleva 2 carreras" in robot.dicho()


def test_ganar_un_pique_suma_al_vehiculo_y_se_dice(robot):
    p = partida(robot, dinero=1000)
    v = _coche(p, robado=True)
    l = _taller(p)
    _ganar_pique(p, l)
    assert v.palmares == {"ilegales": {l.id: 1}}
    assert "suma un pique más a su palmarés: ya lleva un pique" in robot.dicho(), robot.dicho()[-300:]


def test_no_cuenta_con_un_vehiculo_alquilado_ni_de_una_mision(robot):
    p = partida(robot)
    v = _coche(p)
    v.alquilado = True
    assert p.sis.palmares.ganada("legales", "c1") == "" and not getattr(v, "palmares", None)
    v.alquilado, v.tag = False, "mision"
    assert p.sis.palmares.ganada("legales", "c1") == "" and not getattr(v, "palmares", None)


def test_tu_barco_lo_guarda_en_su_ficha(robot):
    p = partida(robot)
    x, y, _ = p.plaza_cercana()
    v = p.crear_vehiculo("lancha", x, y, 0, None)
    p.j.barco_actual = {"modelo": "lancha", "nombre": "Gaviota", "salud": v.salud}
    p.j.veh = v
    p.sis.palmares.ganada("legales", "c5")
    assert p.j.barco_actual["palmares"] == {"legales": {"c5": 1}}
    assert "Regata de las boyas" in p.ast_ficha(dict(p.j.barco_actual, en="x"))


# ====================================================================== se guarda y se carga
def test_se_guarda_con_el_vehiculo_y_se_carga(robot):
    p = partida(robot)
    v = _coche(p)
    v.palmares = {"legales": {"c1": 2}, "ilegales": {"taller_1": 3}}
    ficha = p._ficha_garaje(v)                                   # al garaje, al seguro, al hangar
    assert ficha["palmares"] == v.palmares
    assert p._veh_de_dict(ficha).palmares == v.palmares
    d = p.a_dict()                                               # la partida guardada: el que llevas
    assert d["veh"]["palmares"] == v.palmares
    p.salir_vehiculo()
    p.hacer_mio(v, callar=True)
    d = p.a_dict()                                               # y tus vehículos de la calle
    assert any(f.get("palmares") == v.palmares for f in d.get("mis_vehiculos", [])), d.get("mis_vehiculos")


def test_una_ficha_vieja_sin_palmares_carga_y_vale_lo_de_siempre(robot):
    p = partida(robot)
    l = _desguace(p)
    v = _coche(p, x=l.x + 4, y=l.y)
    ficha = p._ficha_garaje(v)
    assert "palmares" not in ficha                               # sin victorias no se escribe nada
    viejo = p._veh_de_dict({"modelo": "sedan", "salud": 100.0, "nombre": "Brisa", "mejoras": {}})
    assert viejo.palmares == {}
    assert p.sis.palmares.extra(viejo, 5000, l) == 0
    assert PAL.limpio({"legales": {"c1": "3", "x": -1, "": 2}, "ilegales": "basura"}) == {"legales": {"c1": 3}}
    assert PAL.limpio(None) == {} and PAL.limpio([1, 2]) == {}


# ====================================================================== el desguace paga más, con tope
def test_el_desguace_paga_mas_con_tope_y_repetir_rinde_menos(robot):
    p = partida(robot)
    l = _desguace(p)
    p.receptadores_hoy = lambda: []                              # que hoy ningún receptador busque ese modelo, que lo paga aparte
    v = _coche(p, x=l.x + 4, y=l.y)
    sin = D.precio(p, v, l)
    assert sin > 0
    v.palmares = {"legales": {"c1": 1}}
    una = D.precio(p, v, l)
    assert una == sin + int(sin * D.AJ("palmares_legal_pct") / 100)
    v.palmares = {"legales": {"c1": 2}}
    repetida = D.precio(p, v, l) - sin
    v.palmares = {"legales": {"c1": 1, "c2": 1}}
    distintas = D.precio(p, v, l) - sin
    assert una - sin < repetida < distintas                      # la misma otra vez cuenta, pero menos
    v.palmares = {"legales": {"c1": 1}, "ilegales": {"t": 1}}
    assert D.precio(p, v, l) - sin == int(sin * (D.AJ("palmares_legal_pct") + D.AJ("palmares_ilegal_pct")) / 100)
    v.palmares = {"legales": {f"c{i}": 50 for i in range(60)}, "ilegales": {f"t{i}": 50 for i in range(60)}}
    tope = min(int(sin * D.AJ("palmares_tope_pct") / 100), D.AJ.entero("palmares_tope_euros"))
    assert D.precio(p, v, l) - sin in (tope, tope + 1, tope - 1)  # nunca pasa del tope
    p.cfg["palmares_valor"] = False
    assert D.precio(p, v, l) == sin                              # con la opción apagada, como antes


def test_el_receptador_paga_mas_por_los_piques(robot):
    p = partida(robot)
    hoy = p.receptadores_hoy()
    if not hoy:                                                   # sin receptadores, se ponen a mano: lo que se prueba es la prima
        p.tac()["receptadores"] = True
        hoy = p.receptadores_hoy()
    l, mo, pr = hoy[0]
    v = _coche(p, mo["id"], robado=True, x=l.x + 4, y=l.y)
    v.palmares = {"ilegales": {"t": 1}}
    assert p.prima_receptador(v, l) > 0
    base = D.precio(p, v)                                         # sin decir el desguace: sin el receptador
    con = D.precio(p, v, l)
    assert con > base
    assert p.sis.palmares.frase_tasar(v, l).startswith("El receptador conoce este coche")


def test_al_tasar_y_al_vender_se_dice_lo_que_ha_ganado(robot):
    p = partida(robot, dinero=0)
    l = _desguace(p)
    p.receptadores_hoy = lambda: []                              # que hoy ningún receptador busque ese modelo, que lo paga aparte
    v = _coche(p, x=l.x + 4, y=l.y)
    v.palmares = {"legales": {"c1": 3, "c2": 1}, "ilegales": {"t": 7}}
    p.j.x, p.j.y = v.x, v.y
    menus_juego._desguace(p, l)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu)
    t = texto(m.opciones[0])
    assert t.startswith("Vender") and "4 carreras" in t and "7 piques" in t, t
    n = D.precio(p, v, l)
    robot.tecla(pygame.K_RETURN)
    assert p.j.dinero >= n and "4 carreras" in robot.dicho() and "7 piques" in robot.dicho()


def test_al_tasar_sin_la_opcion_no_se_dice(robot):
    p = partida(robot)
    v = _coche(p)
    v.palmares = {"legales": {"c1": 1}}
    assert "una carrera" in p.sis.palmares.frase_tasar(v)
    p.cfg["palmares_valor"] = False
    assert p.sis.palmares.frase_tasar(v) == ""
    assert p.sis.palmares.ganada("legales", "c1") == "" and v.palmares == {"legales": {"c1": 2}}      # se sigue apuntando


# ====================================================================== la ficha
def test_la_ficha_de_mis_vehiculos_dice_el_palmares(robot):
    p = partida(robot)
    v = _coche(p)
    c = _carrera(p)
    assert p.sis.palmares.ficha_txt(v) == "Palmarés: todavía no ha ganado ninguna carrera."
    l = _taller(p)
    v.palmares = {"legales": {c["id"]: 2}, "ilegales": {l.id: 1}}
    misvehiculos.menu_mis_vehiculos(p)
    lista = robot.app.pila[-1]
    lista.i = next(k for k, o in enumerate(lista.opciones) if v.nombre in texto(o))
    robot.tecla(pygame.K_RETURN)
    acciones = robot.app.pila[-1]
    t = next(texto(o) for o in acciones.opciones if texto(o).startswith("Palmarés"))
    assert "2 carreras y un pique" in t and f"{c['nombre']}, 2 veces" in t and l.nombre in t, t


# ====================================================================== la policía
def test_un_coche_robado_con_piques_es_mas_reconocible(robot):
    p = partida(robot, sin_policia=False)
    v = _coche(p, robado=True)
    pal = p.sis.palmares
    assert pal.factor_policia(v) == 1.0
    v.palmares = {"ilegales": {"t": 4}}
    assert pal.factor_policia(v) == 1 + 4 * D.AJ("palmares_policia_pct") / 100
    v.palmares = {"ilegales": {"t": 1000}}
    assert pal.factor_policia(v) == 1 + D.AJ("palmares_policia_tope") / 100
    assert pal.prob_reconocer(v) == D.AJ("palmares_reconocer_tope")
    # una patrulla al lado lo reconoce
    x, y = p.pos()
    patrulla = p.crear_vehiculo("patrulla", x + 10, y, 0, "policia")
    assert p._policia_mirando(D.AJ("palmares_reconocer_radio"))

    class Siempre(random.Random):
        def random(self):
            return 0.0
    assert pal.mirar_patrulla(Siempre()) and p.j.puntos_busqueda > 0
    assert "piques" in robot.dicho() or "carreras ilegales" in robot.dicho()
    assert not pal.mirar_patrulla(Siempre())                      # una vez al día por coche
    p.quitar_vehiculo(patrulla)
    # uno tuyo no; y con la opción apagada, tampoco
    v.robado = False
    assert pal.factor_policia(v) == 1.0 and pal.prob_reconocer(v) == 0
    v.robado = True
    p.cfg["palmares_policia"] = False
    assert pal.factor_policia(v) == 1.0 and pal.prob_reconocer(v) == 0


# ====================================================================== el servidor
def test_el_servidor_limpia_el_palmares():
    from servidor.nucleo import Servidor
    assert Servidor._palmares_de({"legales": {"c1": 2}, "ilegales": {}}) == {"legales": {"c1": 2}}
    assert Servidor._palmares_de({"legales": {"c1": "x"}}) is None
    assert Servidor._palmares_de("nada") is None
    assert Servidor._palmares_de({}) == {}


def test_en_un_servidor_el_palmares_viaja_con_el_vehiculo(robot, tmp_path):
    from test_enlinea import entrar, hasta
    from test_servidor import Banco, lejos_de_todo

    def pasar(n):
        for _ in range(0, n, 3):
            robot.frames(3)
            time.sleep(0.03)
    b = Banco(tmp_path)
    try:
        p = entrar(robot, b, "Ana")
        x, y = lejos_de_todo(p.mundo.id)
        p.teletransportar(x, y)
        pasar(15)
        v = p.crear_vehiculo("sedan", x + 3, y, 0, "aparcado")
        p._subir(v, True)
        assert hasta(lambda: getattr(v, "id_red", None) is not None and v.red_mio, robot, robot)
        p.sis.palmares.ganada("legales", "c1")                    # ganas una carrera con él
        cuenta = b.srv.jugadores[p.red.id].cuenta
        suyos = lambda: [o for o in b.srv.vehiculos.values() if o.get("dueno") == cuenta]      # noqa: E731
        assert hasta(lambda: suyos() and suyos()[0].get("palmares") == {"legales": {"c1": 1}}, robot, robot), suyos()
        p.salir_vehiculo()                                        # al bajarte, se queda en la calle del servidor con él
        assert hasta(lambda: suyos() and suyos()[0]["por"] is None, robot, robot)
        assert suyos()[0]["palmares"] == {"legales": {"c1": 1}}
        copia = p._sv_crear_copia(dict(suyos()[0]))               # lo que verá quien lo encuentre
        assert copia.palmares == {"legales": {"c1": 1}}
        p.quitar_vehiculo(copia)
        p.sv_salir()
    finally:
        b.parar()
