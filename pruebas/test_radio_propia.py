"""Propuestas del foro sobre la radio y el radar: Mi música como una emisora más (una parada en la R, Alt y el punto o la
coma para pasar de canción, Alt R para volver a la emisora anterior), Mayúsculas F6 hacia atrás y las noticias a pie."""
import os

import numpy as np
import pygame
import soundfile as sf

from ayudas import partida


def _tecla(robot, k, mod=0):
    robot.app.pila[-1].tecla(pygame.event.Event(pygame.KEYDOWN, key=k, mod=mod, unicode=""))


def _canciones(radio, nombres):
    """Unas canciones cortas en la carpeta de Mi música de esta prueba. Devuelve las rutas, para borrarlas al acabar."""
    rutas = []
    for n in nombres:
        ruta = os.path.join(radio.usuario, n + ".wav")
        sf.write(ruta, (0.1 * np.sin(np.linspace(0, 400, 22050))).astype(np.float32), 22050)
        rutas.append(ruta)
    return rutas


def _al_coche(p):
    x, y, d = p.plaza_cercana()
    v = p.crear_vehiculo("sedan", x, y, d, None)
    p._subir(v, False, callar=True)
    return v


def _indice(radio, ident):
    return next(k for k, e in enumerate(radio.emisoras) if e["id"] == ident)


def test_mi_musica_es_una_parada_y_alt_pasa_de_cancion(robot):
    p = partida(robot)
    radio = robot.app.radio
    rutas = _canciones(radio, ["pb_prueba_a", "pb_prueba_b", "pb_prueba_c"])
    try:
        _al_coche(p)
        radio.pista_idx = 0
        p.cfg["emisora"] = _indice(radio, "usuario") - 1
        _tecla(robot, pygame.K_r)
        assert radio.id_actual() == "usuario" and "pb prueba a" in robot.dicho()
        _tecla(robot, pygame.K_PERIOD, pygame.KMOD_LALT)        # Alt punto: la canción siguiente, sin cambiar de emisora
        assert radio.id_actual() == "usuario" and "pb prueba b" in robot.dicho()
        _tecla(robot, pygame.K_COMMA, pygame.KMOD_LALT)         # Alt coma: la anterior, y no cambia de arma
        assert "pb prueba a" in robot.dicho() and radio.id_actual() == "usuario"
        _tecla(robot, pygame.K_r)                                # una sola parada: la R sale de Mi música aunque queden canciones
        assert radio.id_actual() != "usuario"
        _tecla(robot, pygame.K_r, pygame.KMOD_LALT)             # Alt R: la emisora anterior, otra vez Mi música
        assert radio.id_actual() == "usuario"
        _tecla(robot, pygame.K_r, pygame.KMOD_LALT)
        assert p.cfg["emisora"] == _indice(radio, "usuario") - 1
        # con la opción quitada, como antes: dentro de Mi música la R pasa de canción
        p.cfg["radio_una_parada"] = False
        p.cfg["emisora"] = _indice(radio, "usuario")
        radio.sintonizar(p.cfg["emisora"])
        radio.pista_idx = 0
        _tecla(robot, pygame.K_r)
        assert radio.id_actual() == "usuario" and "pb prueba b" in robot.dicho()
    finally:
        radio.esperar()                                          # que ningún hilo siga leyendo una canción
        radio.apagar()
        for r in rutas:
            os.remove(r)


def test_alt_sin_mi_musica_lo_explica_y_no_cambia_el_arma(robot):
    p = partida(robot)
    _al_coche(p)
    radio = robot.app.radio
    p.cfg["emisora"] = _indice(radio, "noticias")
    radio.sintonizar(p.cfg["emisora"])
    arma = p.j.arma
    _tecla(robot, pygame.K_PERIOD, pygame.KMOD_LALT)
    assert "cuando suena Mi música" in robot.dicho() and p.j.arma == arma
    p.salir_vehiculo(forzado=True)
    _tecla(robot, pygame.K_r, pygame.KMOD_LALT)                 # a pie y sin auriculares, Alt R no recarga: lo explica
    assert "Alt R vuelve a la emisora anterior" in robot.dicho()


def test_mayusculas_f6_va_al_filtro_anterior(robot):
    p = partida(robot)
    p.cfg["radar_filtro"] = "todo"
    _tecla(robot, pygame.K_F6)
    assert p.cfg["radar_filtro"] == "lugares"
    _tecla(robot, pygame.K_F6, pygame.KMOD_LSHIFT)
    assert p.cfg["radar_filtro"] == "todo" and "todo" in robot.dicho()
    _tecla(robot, pygame.K_F6, pygame.KMOD_LSHIFT)
    assert p.cfg["radar_filtro"] == "marcadores" and "marcadores" in robot.dicho()


def test_las_noticias_a_pie_llegan_al_movil_o_por_los_auriculares(robot):
    p = partida(robot)
    radio = robot.app.radio
    _al_coche(p)
    p.cfg["emisora"] = _indice(radio, "noticias")
    radio.sintonizar(p.cfg["emisora"])
    p.salir_vehiculo(forzado=True)
    assert p.sis.radio_propia.noticias_por() == "movil"
    robot.app.voz.registro.clear()
    p.t_noticia = 0.0
    p._noticias(0.1)
    assert "En el móvil, El Faro Noticias" in robot.dicho() and p.t_noticia >= 20
    p.cfg["noticias_a_pie"] = "auriculares"                     # sin el móvil: a pie, nada sin los auriculares
    assert p.sis.radio_propia.noticias_por() is None
    p.j.objetos["walkman"] = 1                                   # con los auriculares puestos en El Faro Noticias, como en el coche
    p.j.walkman = True
    radio.sintonizar(p.cfg["emisora"])
    assert p.sis.radio_propia.noticias_por() == "radio"
    p.pe_tertulia_ahora = lambda: False                          # de noche hablaría la tertulia: aquí, el boletín
    robot.app.voz.registro.clear()
    p.t_noticia = 0.0
    p._noticias(0.1)
    assert "El Faro Noticias. " in robot.dicho() and "En el móvil" not in robot.dicho()
    radio.apagar()
