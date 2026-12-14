"""Los museos y el cementerio (1.8.1): la visita con la audioguía por salas, las pistas del Tuerto que llevan al sextante de
la Cala del Tuerto, el cofre donado en la historia, el planetario, la cita en el museo, el oficio de conservador (contrato,
visita guiada, conservación, guardia de noche, tasación, exposición, donaciones y ascensos), el golpe desde dentro, la
tumba del padre con sus flores y sus recuerdos según la historia (con voz grabada opcional), el servidor, la opción
apagada, las partidas antiguas, los datos con el editor y los sonidos."""
import os
import random

import pygame
import pytest

from juego import catalogo_sonidos, menus_juego, menus_museo as MM, museos as MU, mundo as M, oficios_jugados, rutas, sintesis
from juego.entidades import Jugador
from juego.menus import Dialogo, Menu
from juego.menus_iglesia import Ceremonia
from ayudas.menus import cambiar_opcion

NUEVOS = ("museo_sala", "audioguia", "planetario", "pendulo", "ballena_canto", "grupo_visita", "alarma_museo", "vitrina", "higrometro",
          "inauguracion", "cementerio", "flores_tumba", "grava_pasos")


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    p.dia = 2                                                   # martes: los lunes los museos descansan
    return p


def _ir(robot, p, lugar, hora=11 * 60, dia=None):
    l = p.lugares[lugar]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    if dia is not None:
        p.dia = dia
    p.reloj = float(hora)
    robot.frames(1)
    return l


def _entrar(robot, p, l):
    menus_juego.lugar(p, l)
    return robot.app.pila[-1]


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


def _textos(robot):
    return [o.texto for o in robot.app.pila[-1].opciones]


def _hasta_elegir(robot, tope=80):
    for _ in range(tope):
        cima = robot.app.pila[-1]
        if not isinstance(cima, Ceremonia):
            return cima
        robot.tecla(pygame.K_RETURN)
        robot.frames(1)
    return robot.app.pila[-1]


def _ceremonia(robot, elegir=None, tope=60):
    """Deja pasar una ceremonia: en cada momento de elegir, `elegir(menu)` devuelve el comienzo de la opción, o None para la última."""
    for _ in range(tope):
        cima = _hasta_elegir(robot)
        if not isinstance(cima, Menu) or len(robot.app.pila) < 2 or not isinstance(robot.app.pila[-2], Ceremonia):
            return cima
        que = elegir(cima) if elegir else None
        if que is None:
            cima.i = len(cima.opciones) - 1
            robot.tecla(pygame.K_RETURN)
        else:
            _elegir(robot, que)
    return robot.app.pila[-1]


def _contrato(p, puesto=0):
    c = p.hon_empleo(MU.EMPLEO)
    p.j.contrato = {"empleo": c["id"], "puesto": puesto, "jefe": "Marisa Prieto", "caracter": "justa", "desde": p.dia, "fin": p.dia + 7,
                    "turnos": 0, "calidad": [], "avisos": 0, "meritos": 0, "periodos": 0}
    return c


# ====================================================================== la visita
def test_entrar_en_el_museo_del_mar(robot):
    p = _partida(robot)
    l = _ir(robot, p, "museo")
    m = _entrar(robot, p, l)
    assert isinstance(m, Menu) and m.titulo.startswith("Museo del Mar. Abierto hasta las 8 de la tarde")
    assert p.interior is not None and p.interior.nombre.startswith("museo_sala")
    assert "Cruzas la puerta de el Museo del Mar" in robot.dicho()
    textos = _textos(robot)
    assert "Visitar con la audioguía: 6 euros" in textos and any(t.startswith("Pedir trabajo en el museo: ayudante de museo") for t in textos)
    assert all(o.ayuda for o in m.opciones), "cada opción con su ayuda F1"
    assert not any("Tasador" in t for t in textos)
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is p and p.interior is None


def test_de_noche_y_los_lunes_esta_cerrado(robot):
    p = _partida(robot)
    l = _ir(robot, p, "museo", hora=22 * 60)
    _entrar(robot, p, l)
    assert robot.app.pila[-1] is p and "está cerrado a estas horas" in robot.dicho()
    l = _ir(robot, p, "museo", hora=11 * 60, dia=1)
    _entrar(robot, p, l)
    assert robot.app.pila[-1] is p and "cierra por descanso" in robot.dicho()


def test_la_visita_con_la_audioguia_y_las_pistas_del_tuerto(robot):
    p = _partida(robot)
    l = _ir(robot, p, "museo")
    p.j.dinero, p.j.animo = 100, 50.0
    _entrar(robot, p, l)
    _elegir(robot, "Visitar con la audioguía")
    c = robot.app.pila[-1]
    assert isinstance(c, Ceremonia) and c.titulo == "Visita a el Museo del Mar" and p.j.dinero == 94

    def elegir(menu):
        if menu.titulo.startswith("La sala del pirata Tuerto") and len(menu.opciones) > 1:
            return menu.opciones[0].texto
        return None
    _ceremonia(robot, elegir)
    assert set(p.mus()["pistas"]) == {"bitacora_tuerto", "carta_tuerto", "copla_tuerto"} and p.mus_pistas_completas()
    dicho = robot.dicho()
    assert "puede ser una pista del tesoro del Tuerto" in dicho and "todo apunta a la Cala del Tuerto" in dicho
    assert "La sala de la ballena. Una sala alta como una iglesia" in dicho
    assert "cofre_tuerto" not in p.mus()["oidas"]                  # en la historia no se donó: no está
    assert p.j.animo > 50 and p.j.stats["visitas_museo"] == 1


def test_el_cofre_esta_si_lo_donaste_en_la_historia(robot):
    p = _partida(robot)
    assert "cofre_tuerto" not in [x["id"] for x in p.mus_piezas("mar_tuerto")]
    p.decisiones["tesoro"] = {"opcion": 2, "texto": "Donarla al Museo del Mar", "mision": "x03"}
    x = next(x for x in p.mus_piezas("mar_tuerto") if x["id"] == "cofre_tuerto")
    assert "Dani Roca" in x["texto"]


def test_el_sextante_de_la_cala_y_donarlo_al_museo(robot):
    from juego.pantallas import BuscaTesoro
    p = _partida(robot)
    cala = p.lugares["it_cala"]
    bt = BuscaTesoro(robot.app, p, False)
    bt.lugar = cala
    robot.app.abrir(bt)
    bt._fin(True, "")
    assert not any(x["id"] == "sextante_tuerto" for x in p.j.mochila)     # sin las pistas, un tesoro de los de siempre
    p.mus()["pistas"] = [x["id"] for x in MU.pistas()]
    bt = BuscaTesoro(robot.app, p, False)
    bt.lugar = cala
    robot.app.abrir(bt)
    bt._fin(True, "")
    assert any(x["id"] == "sextante_tuerto" for x in p.j.mochila) and "el sextante del pirata Tuerto" in robot.dicho()
    bt = BuscaTesoro(robot.app, p, False)
    bt.lugar = cala
    robot.app.abrir(bt)
    bt._fin(True, "")
    assert sum(1 for x in p.j.mochila if x["id"] == "sextante_tuerto") == 1          # una sola vez
    # al museo: se dona y aparece en la sala del Tuerto con tu nombre
    l = _ir(robot, p, "museo")
    prestigio = p.j.ciudadania
    _entrar(robot, p, l)
    _elegir(robot, "Donar o vender lo que has encontrado")
    _elegir(robot, "Donar el sextante del pirata Tuerto")
    assert not any(x["id"] == "sextante_tuerto" for x in p.j.mochila) and p.j.ciudadania > prestigio
    x = next(x for x in p.mus_piezas("mar_tuerto") if x["id"] == "h:sextante")
    assert "Donación de Dani Roca" in x["texto"]


def test_vender_al_museo_lo_del_buceo_y_lo_robado_no(robot):
    p = _partida(robot)
    p.j.mochila = [{"id": "campana_bronce", "robado": False}, {"id": "doblon", "robado": True}]
    l = _ir(robot, p, "museo")
    dinero = p.j.dinero
    _entrar(robot, p, l)
    _elegir(robot, "Donar o vender lo que has encontrado")
    _elegir(robot, "Vender una campana de bronce de barco al museo por 700 euros")
    assert p.j.dinero == dinero + 700 and "campana_bronce" in p.mus()["donadas"]
    _elegir(robot, "Donar o vender lo que has encontrado")
    _elegir(robot, "Donar un doblón de oro")
    assert "es robado" in robot.dicho() and p.j.mochila


def test_el_planetario_a_su_hora(robot):
    p = _partida(robot)
    l = _ir(robot, p, "sl_museo", hora=11 * 60)
    _entrar(robot, p, l)
    assert any(t.startswith("Planetario: sesiones a las 12 del mediodía") or t.startswith("Planetario: sesiones a las 12") for t in _textos(robot))
    robot.tecla(pygame.K_ESCAPE)
    l = _ir(robot, p, "sl_museo", hora=11 * 60 + 50)
    p.j.dinero = 50
    _entrar(robot, p, l)
    _elegir(robot, "Entrar en el planetario")
    _ceremonia(robot)
    assert "Osa Mayor" in robot.dicho() and p.j.stats["planetario"] == 1 and p.j.dinero == 46


def test_la_visita_con_tu_pareja_es_una_cita(robot):
    p = _partida(robot)
    pers = p.dato_adulto("personas")[0]
    r = p.relacion(pers["id"])
    r["afinidad"] = 40
    from juego import sistemas
    l = _ir(robot, p, "museo")
    assert sistemas.empezar_paseo(p, pers)
    p.j.dinero = 100
    _entrar(robot, p, l)
    _elegir(robot, "Hacer la visita con " + pers["nombre"])
    assert p.j.dinero == 88
    _ceremonia(robot, lambda m: "Cogerle de la mano" if m.titulo.startswith("¿Qué haces con") else None)
    while isinstance(robot.app.pila[-1], Dialogo):
        robot.tecla(pygame.K_RETURN)
    assert r["afinidad"] > 40 and r.get("citas", 0) == 1
    assert "te coge la mano" in robot.dicho() or "Le coges la mano" in robot.dicho()


def test_quedar_para_ir_al_museo(robot):
    from juego import encuentros
    p = _partida(robot)
    act = next(a for a in p.dato_adulto("actividades") if a["id"] == "museo")
    assert encuentros.sirve(p.lugares["museo"], act) and not encuentros.sirve(p.lugares["cine"] if "cine" in p.lugares else p.lugares["parque"], act)
    sitio = encuentros.sitio_para(p, act, p.lugares["bar_gaviota"])
    assert sitio.id in ("museo", "sl_museo")


# ====================================================================== el oficio de conservador
def test_pedir_trabajo_en_el_museo(robot):
    p = _partida(robot)
    p.j.ciudadania = 40
    l = _ir(robot, p, "museo")
    _entrar(robot, p, l)
    _elegir(robot, "Pedir trabajo en el museo")
    assert p.j.contrato["empleo"] == "museos" and p.mus_puesto() == 0
    textos = _textos(robot)
    assert "Hacer una visita guiada" in textos and "Hacer un turno de conservación" in textos
    assert "Tasar lo que traen a vender" not in textos and "Organizar una exposición temporal" not in textos
    puestos = [x["nombre"] for x in p.hon_empleo("museos")["puestos"]]
    assert puestos == ["ayudante de museo", "conservador[|a]", "conservador[|a] jef[e|a]", "director[|a] del museo"]


def test_la_visita_guiada_cuenta_como_turno(robot):
    p = _partida(robot)
    _contrato(p)
    random.seed(4)
    l = _ir(robot, p, "museo")
    _entrar(robot, p, l)
    _elegir(robot, "Hacer una visita guiada")
    c = robot.app.pila[-1]
    assert isinstance(c, Ceremonia) and c.titulo.startswith("Visita guiada: ")

    def elegir(menu):
        if "pregunta" in menu.titulo:
            buenas = {x["pregunta"]: x["respuesta"] for x in MU.PIEZAS}
            q = menu.titulo.split("«")[1].rstrip("»")
            return buenas[q]
        if "¿qué pieza les explicas?" in menu.titulo:
            return menu.opciones[0].texto
        return None
    _ceremonia(robot, elegir)
    assert p.j.contrato["turnos"] == 1 and p.j.contrato["calidad"] and p.j.stats["visitas_guiadas"] == 1
    assert "Nota de la visita" in robot.dicho()


def test_el_turno_de_conservacion(robot):
    p = _partida(robot)
    _contrato(p)
    l = _ir(robot, p, "museo")
    _entrar(robot, p, l)
    _elegir(robot, "Hacer un turno de conservación")
    _ceremonia(robot, lambda m: m.opciones[0].texto)
    assert p.j.contrato["turnos"] == 1 and p.j.stats["turnos_conservacion"] == 1
    dicho = robot.dicho()
    assert "Llega una caja del almacén" in dicho and "El higrómetro de" in dicho and "Terminas el turno" in dicho


def test_la_guardia_de_noche_con_un_ladron(robot, monkeypatch):
    p = _partida(robot)
    _contrato(p)
    l = _ir(robot, p, "museo", hora=23 * 60)
    _entrar(robot, p, l)
    assert _textos(robot)[-2].startswith("Hacer la guardia de noche") or "Hacer la guardia de noche" in _textos(robot)
    monkeypatch.setattr(MU.AJ, "n", dict(MU.AJ.n, ladron_pct=100))
    _elegir(robot, "Hacer la guardia de noche")
    _ceremonia(robot, lambda m: "Llamar a la policía" if "ruido" in m.titulo.lower() else None)
    assert "Llegan dos patrullas" in robot.dicho() and p.j.contrato["turnos"] == 1 and p.j.contrato["calidad"][-1] > 60


def test_la_tasacion_y_la_exposicion_desde_conservador(robot):
    p = _partida(robot)
    _contrato(p, puesto=1)
    l = _ir(robot, p, "museo")
    _entrar(robot, p, l)
    textos = _textos(robot)
    assert "Tasar lo que traen a vender" in textos and "Organizar una exposición temporal" in textos
    _elegir(robot, "Tasar lo que traen a vender")
    _ceremonia(robot, lambda m: m.opciones[0].texto)
    assert p.j.stats["tasaciones"] == 1 and p.j.contrato["turnos"] == 1
    # la exposición: tema, tres piezas, público y día
    _elegir(robot, "Organizar una exposición temporal")
    _elegir(robot, "El Tuerto: leyenda y verdad")
    for nombre in ("El cuaderno de bitácora del Tuerto", "La carta náutica del Tuerto", "La copla del Tuerto"):
        m = robot.app.pila[-1]
        assert m.titulo.startswith("Elige una pieza para «El Tuerto: leyenda y verdad»")
        if not any(o.texto == nombre for o in m.opciones):
            pytest.skip("la pieza no salió entre las candidatas")
        _elegir(robot, nombre)
    _elegir(robot, "Los turistas")
    _elegir(robot, "El ")
    e = p.mus()["expo"]
    assert e["id"] == "expo_tuerto" and e["publico"] == "turistas" and len(e["piezas"]) == 3 and "se inaugura el" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    p.dia = e["dia"]
    fama, banco = p.mus_fama("mar"), p.j.banco
    _entrar(robot, p, _ir(robot, p, "museo"))
    _elegir(robot, "Inaugurar «El Tuerto: leyenda y verdad»")
    _ceremonia(robot)
    assert e["hecha"] and p.mus_fama("mar") > fama and p.j.banco > banco and "es un éxito" in robot.dicho()


def test_la_exposicion_sin_ti_se_inaugura_a_medianoche(robot):
    p = _partida(robot)
    _contrato(p, puesto=1)
    p.mus()["expo"] = {"id": "expo_cielo", "museo": "ciencia", "titulo": "Mirar el cielo", "dia": p.dia, "piezas": ["arpon", "gaviota", "tubos"], "publico": "turistas", "hecha": False}
    fama = p.mus_fama("ciencia")
    p.dia += 1
    p.dia_museos()
    assert p.mus()["expo"]["hecha"] and p.mus_fama("ciencia") < fama and "sin pena ni gloria" in robot.dicho()


def test_se_asciende_con_buenas_evaluaciones(robot):
    p = _partida(robot)
    c = _contrato(p)
    p.j.ciudadania = 80
    p.j.contrato["meritos"] = 3
    p._hon_ascenso(c, p.j.contrato)
    assert p.mus_puesto() == 1 and "conservador" in robot.dicho()


def test_el_golpe_desde_dentro(robot, monkeypatch):
    p = _partida(robot)
    _contrato(p, puesto=1)
    p.j.reputacion = 50
    l = _ir(robot, p, "museo")
    _entrar(robot, p, l)
    assert "Escuchar al Tasador" in _textos(robot)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    dinero = p.j.dinero
    _elegir(robot, "Escuchar al Tasador")
    _ceremonia(robot, lambda m: m.opciones[0].texto)
    assert p.j.dinero == dinero + 12000 and p.negro() >= 12000 and "astrolabio" not in [x["id"] for x in p.mus_piezas("mar_fondo")]
    assert p.mus()["golpe"]["hecho"]
    p.dia_museos()                                               # con random a cero, la policía llega a ti
    assert p.j.contrato == {} and p.j.stats.get("golpes_museo_pillado") == 1


def test_un_ladron_se_lleva_algo_y_vuelve(robot):
    p = _partida(robot)
    p.mus()["robadas"]["anforas"] = p.dia + 5
    assert "anforas" not in [x["id"] for x in p.mus_piezas("mar_fondo")]
    p.dia += 6
    assert "anforas" in [x["id"] for x in p.mus_piezas("mar_fondo")]


# ====================================================================== el cementerio
def test_la_tumba_del_padre_las_flores_y_los_recuerdos(robot):
    p = _partida(robot)
    l = _ir(robot, p, "cementerio")
    p.j.dinero, p.j.animo = 50, 40.0
    _entrar(robot, p, l)
    assert p.interior is not None and p.interior.nombre.startswith("cementerio")
    _elegir(robot, "Ir a la tumba de tu padre")
    m = robot.app.pila[-1]
    assert m.titulo == "La tumba de Ramón Roca" and "taxista" in robot.dicho()
    _elegir(robot, "Dejarle flores")
    assert p.j.dinero == 42 and p.j.animo > 40 and "flores" in robot.dicho()
    _elegir(robot, "Dejarle flores")
    assert p.j.dinero == 42 and "Ya le has dejado flores hoy" in robot.dicho()
    assert any(t.startswith("Recordarle: 1 recuerdos, 1 nuevos") for t in _textos(robot))
    _elegir(robot, "Recordarle")
    _elegir(robot, "El taxi de tu padre")
    d = robot.app.pila[-1]
    assert isinstance(d, Dialogo) and (d.voces is None or d.voces[0] is None)      # con voz grabada si la copia trae las voces
    while isinstance(robot.app.pila[-1], Dialogo):
        robot.tecla(pygame.K_RETURN)
    assert "taxímetro" in robot.dicho() and p.cem()["oidos"] == ["cem_taxi"]


def test_los_recuerdos_llegan_con_la_historia(robot):
    p = _partida(robot)
    assert [r["id"] for r in p.cem_recuerdos()] == ["cem_taxi"]
    p.completadas += ["m01", "m02", "m03", "m07", "m11"]
    assert [r["id"] for r in p.cem_recuerdos()] == ["cem_taxi", "cem_calles", "cem_cartera", "cem_pasajero"]
    p.completadas += ["x02", "m16", "m20"]
    assert len(p.cem_recuerdos()) == len(MU.RECUERDOS) == 7
    hechas = {m["id"] for m in p.datos["misiones"]}
    assert all(x in hechas for r in MU.RECUERDOS for x in r["requiere"])


def test_un_recuerdo_con_voz_grabada(robot, tmp_path, monkeypatch):
    from juego import voces
    p = _partida(robot)
    r = dict(MU.RECUERDOS[0], voz="cem_prueba")
    ruta = tmp_path / "cem_prueba_1.ogg"
    ruta.write_bytes(b"")
    monkeypatch.setattr(voces, "_archivos", lambda: {"cem_prueba_1": str(ruta)})
    assert MU.voz_de(r, 0) == str(ruta) and MU.voz_de(r, 1) is None and MU.voz_de(MU.RECUERDOS[0], 0) is None
    MM.escuchar_recuerdo(p, r)
    d = robot.app.pila[-1]
    assert isinstance(d, Dialogo) and d.voces[1] == str(ruta) and d.voces[0] is None


def test_el_cementerio_de_noche_esta_cerrado(robot):
    p = _partida(robot)
    p.cfg["sepulturero_noche"] = "no"                           # sin el turno de noche del sepulturero (sepulturero.py), no se entra
    _entrar(robot, p, _ir(robot, p, "cementerio", hora=22 * 60))
    assert robot.app.pila[-1] is p and "Cementerio de la Alameda está cerrado" in robot.dicho()


def test_de_noche_cerrado_solo_se_entra_a_hacer_el_turno_de_noche(robot):
    p = _partida(robot)
    _entrar(robot, p, _ir(robot, p, "cementerio", hora=22 * 60))
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and "Cementerio de la Alameda está cerrado" in m.titulo
    assert [o.texto for o in m.opciones][0].startswith("Trabajar de sepulturero: el turno de noche")


# ====================================================================== servidor, opción, partidas, datos y sonidos
def test_en_un_servidor(robot):
    p = _partida(robot)
    p.en_servidor = True
    try:
        p.j.mochila = [{"id": "campana_bronce", "robado": False}]
        dinero = p.j.dinero
        _entrar(robot, p, _ir(robot, p, "museo"))
        textos = _textos(robot)
        assert "Visitar con la audioguía" in textos and "Donar o vender lo que has encontrado: no se puede en un servidor, donde el dinero lo arbitra él" in textos
        assert any("Ahora no puedes: En un servidor en línea no hay este empleo" in t for t in textos)
        _elegir(robot, "Visitar con la audioguía")
        assert p.j.dinero == dinero
    finally:
        p.en_servidor = False
    from juego import enlinea
    empleos = enlinea.empleos_para_servidor(p.datos)
    # Desde que un servidor lleva la ciudad (test_181_servidor_ciudad.py), el mundo trae también el contrato de los museos,
    # para que él pague su nómina; un juego solo se lo pide a un servidor que lo lleva. La huella no cambia.
    assert "museos" in empleos["puestos"] and "hosteleria" in empleos["puestos"]
    assert enlinea.huella_datos(p.datos) == "1d0b33876ae40ff3"


def test_con_la_opcion_apagada_son_monumentos(robot):
    p = _partida(robot, vida_museos=False)
    for ident in ("museo", "cementerio"):
        l = _ir(robot, p, ident)
        m = _entrar(robot, p, l)
        if m is not p:                                         # un monumento con algo que hacer (un oficio, un funeral...) tiene menú, pero sin lo del museo
            otras = {o.texto for o in oficios_jugados.extras(p, l)} | {l.desc, "Volver"}
            assert isinstance(m, Menu) and all(o.texto in otras for o in m.opciones), [o.texto for o in m.opciones]
            robot.app.cerrar(m)
        assert ident != "museo" or "esqueleto de ballena" in robot.dicho()
    from juego import config
    assert config.POR_DEFECTO["vida_museos"] is True
    assert cambiar_opcion(robot, "vida_museos").texto_antes.startswith("Los museos y el cementerio")


def test_la_partida_guarda_y_una_anterior_carga_sin_nada(robot):
    p = _partida(robot)
    p.mus()["pistas"].append("bitacora_tuerto")
    p.cem()["oidos"].append("cem_taxi")
    j = Jugador()
    j.de_dict(p.j.a_dict())
    assert j.museo["pistas"] == ["bitacora_tuerto"] and j.cementerio["oidos"] == ["cem_taxi"]
    viejo = Jugador().a_dict()
    viejo.pop("museo")
    viejo.pop("cementerio")
    j = Jugador()
    j.de_dict(viejo)
    assert j.museo == {} and j.cementerio == {}


def test_los_datos_traen_todo_y_el_editor_lo_edita():
    d = M.cargar_datos(con_mods=False, traducir=False)
    for clave in M.SECCIONES_MUSEOS:
        assert d[clave], clave
    lugares = {l["id"] for m in d["mapas"] for l in m.get("lugares", [])}
    assert {"museo", "sl_museo"} == {x["lugar"] for x in d["museos"]} and {"cementerio"} == {x["lugar"] for x in d["cementerios"]}
    assert all(x["lugar"] in lugares for x in d["museos"] + d["cementerios"])
    objetos = {o["id"] for o in d["objetos_valor"]}
    assert all(h["objeto"] in objetos for h in d["hallazgos_museo"]) and "sextante_tuerto" in objetos
    assert len(MU.pistas()) == 3 and all(MU.pieza(m["golpe_pieza"]) for m in MU.MUSEOS)
    from editor import esquema
    claves = [s[0] for s in esquema.SECCIONES]
    for clave, tipo in (("vida_museos", "ajuste_museo"), ("cementerio", "ajuste_cementerio"), ("museos", "museo"), ("salas_museo", "sala_museo"),
                        ("piezas_museo", "pieza_museo"), ("grupos_museo", "grupo_museo"), ("exposiciones_museo", "exposicion_museo"),
                        ("hallazgos_museo", "hallazgo_museo"), ("recuerdos_padre", "recuerdo_padre"), ("cementerios", "cementerio")):
        assert clave in claves and tipo in esquema.ESQUEMAS, clave
        ks = {cp["k"] for cp in esquema.ESQUEMAS[tipo]["campos"]}
        for x in d[clave]:
            assert set(x) <= ks, (tipo, set(x) - ks)
    for aj, tipo, sec in ((MU.AJ, "ajuste_museo", "vida_museos"), (MU.CEM, "ajuste_cementerio", "cementerio")):
        serie = M._leer_json(os.path.join(rutas.DATOS, "museos.json"))[sec][0]
        assert set(aj._n) | set(aj._l) <= set(serie)
    assert "sin_servidor" in {cp["k"] for cp in esquema.ESQUEMAS["empleo_fijo"]["campos"]}
    from editor import modelo
    cat = modelo.Catalogo(d)
    assert dict(cat.opciones("pieza_museo"))["astrolabio"] == "El astrolabio de oro" and dict(cat.opciones("museo"))["mar"] == "el Museo del Mar"


def test_un_mod_cambia_una_pieza_por_id(robot):
    d = M.cargar_datos(con_mods=False, traducir=False)
    d["piezas_museo"] = [dict(x, nombre="La ballena de prueba") if x["id"] == "esqueleto_ballena" else x for x in d["piezas_museo"]]
    MU.configurar(d)
    try:
        assert MU.pieza("esqueleto_ballena")["nombre"] == "La ballena de prueba"
    finally:
        M.cargar_datos()


def test_los_sonidos_nuevos_estan_en_todos_los_packs_y_en_genny(robot):
    p = _partida(robot)
    S = sintesis.generar()
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    genny = os.path.join(raiz, "componentes_extra", "sonidos_genny", "pack")
    for n in NUEVOS:
        assert n in S and n in p.mez.sonidos and n in catalogo_sonidos.FICHAS and not catalogo_sonidos.es_orientacion(n), n
        for pack in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
            assert os.path.exists(os.path.join(rutas.PACKS, pack, n + ".flac")), (pack, n)
        assert os.path.exists(os.path.join(genny, n + ".flac")), n
    for n in ("museo_sala", "planetario", "grupo_visita", "cementerio"):
        assert sintesis.es_bucle(n), n
    assert sintesis.VERSION_CACHE >= 35


def test_el_logro_de_los_museos(robot):
    from juego.extras2 import LOGROS
    p = _partida(robot)
    logro = next(x for x in LOGROS if x[0] == "museos")
    assert not logro[3](p)
    p.mus()["oidas"] = [x["id"] for x in MU.PIEZAS]
    p.j.stats["flores_tumba"] = 1
    assert logro[3](p)
