"""Propuestas del foro sobre el piloto del GPS y los trabajos: callar cruces, calles y barrios con el piloto puesto, pasar en
rojo con la policía detrás, el taxi alquilado con sus llaves, llevar tu coche al taller con la grúa y marcar en el GPS
dónde se limpia el agua."""
import pygame

from ayudas import partida, elegir, texto
from juego import limpieza as L
from juego import menus_lugar


def _al_coche(p, modelo="sedan"):
    x, y, d = p.plaza_cercana()
    v = p.crear_vehiculo(modelo, x, y, d, None)
    p._subir(v, False, callar=True)
    return v


# ------------------------------------------------------------------ el piloto calla los cruces, las calles y los barrios
def test_con_el_piloto_se_callan_los_barrios_si_lo_pides(robot):
    p = partida(robot, conduccion="asistida", piloto_gps=True)
    _al_coche(p)
    lejos = max(p.mundo.lugares.values(), key=lambda l: (l.x - p.pos()[0]) ** 2 + (l.y - p.pos()[1]) ** 2)
    p.gps_a_lugar(lejos, callar=True)
    assert p.piloto_completo()
    assert not p.piloto_calla("cruces") and not p.piloto_calla("barrios")      # lo de serie: todo, como siempre
    p.cfg["piloto_avisos"] = "barrios"
    assert p.piloto_calla("cruces") and not p.piloto_calla("barrios")
    p.cfg["piloto_avisos"] = "nada"
    assert p.piloto_calla("cruces") and p.piloto_calla("barrios")
    otro = next(b for b in p.mundo.barrios if b["id"] != p.mundo.barrio(*p.pos())["id"])
    p.barrio_act = otro["id"]                                    # como si acabaras de cruzar a otro barrio
    robot.app.voz.registro.clear()
    p._avisos(0.1)
    assert "Entras en" not in " ".join(robot.app.voz.registro)
    p.cfg["piloto_gps"] = False                                  # conduciendo tú, se dice como siempre
    assert not p.piloto_calla("barrios")
    p.barrio_act = otro["id"]
    p._avisos(0.1)
    assert "Entras en" in " ".join(robot.app.voz.registro)


# ------------------------------------------------------------------ con la policía detrás
def test_con_la_policia_detras_el_piloto_con_prisa_pasa_en_rojo(robot):
    p = partida(robot, conduccion="asistida", piloto_gps=True)
    _al_coche(p)
    p.cfg["piloto_estilo"] = "prisa"
    assert not p.piloto_ritmo()[1]                               # sin que te busquen, con prisa espera en rojo
    p.j.estrellas = 2
    assert p.piloto_ritmo()[1]                                   # lo de serie: con prisa, ya no
    p.cfg["piloto_estilo"] = "normal"
    assert not p.piloto_ritmo()[1]
    p.cfg["piloto_huida"] = "siempre"
    assert p.piloto_ritmo()[1] and p.piloto_ritmo()[0]
    p.cfg["piloto_huida"] = "no"
    p.cfg["piloto_estilo"] = "prisa"
    assert not p.piloto_ritmo()[1]
    p.cfg["piloto_estilo"] = "mucha_prisa"
    assert p.piloto_ritmo()[1]                                   # con mucha prisa, como siempre


# ------------------------------------------------------------------ el taxi con sus llaves
def test_el_taxi_alquilado_con_llaves_se_trabaja_y_se_devuelve(robot):
    p = partida(robot, dinero=1000)
    parada = next(l for l in p.mundo.lugares.values() if l.tipo == "taxi")
    p.j.x, p.j.y = parada.x, parada.y
    robados = p.j.stats["vehiculos_robados"]
    menus_lugar._taxi(p, parada)
    elegir(robot, "Alquilar un taxi con sus llaves")
    v = p.j.veh
    precio, fianza = p.precio("alquiler_taxi", 40), p.precio("fianza_taxi", 60)
    assert v is not None and v.modelo["id"] == "taxi" and v.fianza_taxi == fianza
    assert p.j.dinero == 1000 - precio - fianza and p.j.stats["vehiculos_robados"] == robados and not getattr(v, "robado", False)
    assert p.trabajo and p.trabajo["tipo"] == "taxi" and "llaves" in " ".join(robot.app.voz.registro)
    assert p.averias_a_dict(v, {})["fianza_taxi"] == fianza          # se guarda con la partida
    menus_lugar._taxi(p, parada)                                 # en la parada, montado en él: se devuelve
    assert any(texto(o).startswith("Devolver el taxi") for o in robot.app.pila[-1].opciones)
    elegir(robot, "Devolver el taxi")
    assert p.j.veh is None and v.muerto and p.trabajo is None and p.j.dinero == 1000 - precio
    # con la opción quitada, como antes: aparcado en la calle y sin fianza
    p.cfg["taxi_llaves"] = False
    menus_lugar._taxi(p, parada)
    elegir(robot, "Alquilar un taxi para trabajar")
    assert p.j.veh is None and p.j.dinero == 1000 - 2 * precio


# ------------------------------------------------------------------ la grúa lleva tu coche al taller
def test_la_grua_deja_tu_coche_en_el_taller_y_alli_se_repara(robot):
    p = partida(robot, dinero=5000)
    taller = next(l for l in p.mundo.lugares.values() if l.tipo == "taller")
    mio = _al_coche(p)
    assert p.hacer_mio(mio, callar=True)
    mio.salud = mio.salud_max * 0.3
    p.salir_vehiculo(forzado=True)
    g = _al_coche(p, "grua")
    g.dir, g.rumbo, g.vel = 0, 0.0, 0.0
    mio.x, mio.y = g.x, g.y - 6
    p.vc_enganchar(mio)
    assert g.remolque is mio
    g.x, g.y = taller.x, taller.y
    robot.frames(1)
    p.vc_soltar()
    assert mio in p.vehiculos and mio.dejado_en == taller.id and "entra a pie" in robot.dicho()
    p.salir_vehiculo(forzado=True)
    assert p.vc_dejado_en(taller) is mio
    p.j.x, p.j.y = taller.x, taller.y
    menus_lugar._taller(p, taller)
    assert mio.nombre in texto(robot.app.pila[-1].opciones[0])
    elegir(robot, mio.nombre, contiene=True)
    assert mio.salud == mio.salud_max


def test_la_grua_deja_un_coche_ajeno_en_tu_taller_para_tu_turno(robot):
    p = partida(robot)
    taller = next(l for l in p.mundo.lugares.values() if l.tipo == "taller")
    p.j.propiedades.append(taller.id)
    g = _al_coche(p, "grua")
    g.dir, g.rumbo, g.vel = 0, 0.0, 0.0
    o = p.crear_vehiculo("utilitario", g.x, g.y - 6, 0, "aparcado")
    p.vc_enganchar(o)
    g.x, g.y = taller.x, taller.y
    robot.frames(1)
    cola = len(p.tal_mio(taller)["cola"])
    p.vc_soltar()
    assert o not in p.vehiculos and len(p.tal_mio(taller)["cola"]) == cola + 1 and "tu taller" in robot.dicho()


# ------------------------------------------------------------------ el agua sucia, en el GPS
def test_intro_en_una_zona_del_agua_la_marca_en_el_gps(robot):
    p = partida(robot)
    menus_lugar.menu_agua(p)
    m = robot.app.pila[-1]
    zonas = [o for o in m.opciones if "Intro lo marca en el GPS" in texto(o)]
    assert zonas
    p.gps = None
    lago = next(z for z in L.ZONAS if z["id"] == "lago_negro")
    m.i = next(k for k, o in enumerate(m.opciones) if texto(o).lower().startswith(lago["nombre"].lower()))
    robot.tecla(pygame.K_RETURN)
    assert p.gps is not None and p.gps.get("final") == "pa_lago_pesca"     # en otra localidad: te lleva al camino
    p.gps = None
    bahia = next(z for z in L.ZONAS if z["id"] == "bahia_puerto")
    assert p.limpieza_gps_zona(bahia)
    destino = p.gps["dest"]
    lugar = min(p.mundo.lugares.values(), key=lambda l: (l.x - destino[0]) ** 2 + (l.y - destino[1]) ** 2)
    assert p.gps["mapa"] == p.mundo.id and lugar.tipo in ("pesca", "embarcadero")
