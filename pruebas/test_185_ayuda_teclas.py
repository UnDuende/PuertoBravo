"""1.8.5: Teclas y mando. F1 en el juego abre las teclas (o, desde el mando, los botones) por subcategorías, con la
opción de mirar el otro aparato; el menú principal, la pausa y Opciones tienen «Teclas y mando» con el teclado y el
mando, cada uno por subcategorías; y en Opciones los botones del mando se cambian también por funciones
(juego/ayuda_teclas.py y juego/mando_funciones.py)."""
import pygame

from juego import ayuda, ayuda_teclas, mando, mando_funciones, teclado
from juego.menus import Menu


def _textos(m):
    return [o.texto if isinstance(o.texto, str) else o.texto() for o in m.opciones]


def _entrar(robot, empieza):
    m = robot.app.pila[-1]
    m.i = next(k for k, t in enumerate(_textos(m)) if t.startswith(empieza))
    robot.tecla(pygame.K_RETURN)
    return robot.app.pila[-1]


def test_f1_con_el_teclado_abre_las_teclas_y_deja_ver_el_mando(robot):
    p = robot.nueva_partida()
    robot.tecla(pygame.K_F1)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "Ayuda de teclas"
    textos = _textos(m)
    assert any(t.startswith("Moverse a pie: ") for t in textos) and "En otras pantallas" in textos and "El mando" in textos and textos[-1] == "Volver al juego"
    assert len(textos) < 25                                      # unas pocas categorías, no cientos de líneas
    lista = _entrar(robot, "Moverse a pie: ")
    assert lista is not m and lista.titulo == "Moverse a pie" and any("lecha" in t for t in _textos(lista)) and _textos(lista)[-1] == "Volver"
    robot.tecla(pygame.K_ESCAPE)                                 # a las categorías
    assert robot.app.pila[-1] is m
    md = _entrar(robot, "El mando")
    assert md.titulo == "El mando" and any(t.startswith("Armas y combate: ") for t in _textos(md)) and any(t.startswith("Las palancas: ") for t in _textos(md))
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is m
    _entrar(robot, "En otras pantallas")
    otras = robot.app.pila[-1]
    otras.i = len(otras.opciones) - 1                            # Volver
    robot.tecla(pygame.K_RETURN)
    assert robot.app.pila[-1] is m
    robot.tecla(pygame.K_ESCAPE)                                 # y al juego
    assert robot.app.pila[-1] is p


def test_f1_desde_el_mando_abre_los_botones_y_deja_ver_el_teclado(robot):
    p = robot.nueva_partida()
    ayuda_teclas.abrir(robot.app, "pie", con_mando=True)
    m = robot.app.pila[-1]
    textos = _textos(m)
    assert m.titulo == "Ayuda del mando" and "El teclado" in textos and textos[-1] == "Volver al juego"
    assert any(t.startswith("El menú de acciones") for t in textos)
    tec = _entrar(robot, "El teclado")
    assert any(t.startswith("Conducir y vehículos: ") for t in _textos(tec))
    robot.tecla(pygame.K_ESCAPE)
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is p


def test_ninguna_tecla_se_pierde_ni_queda_sin_categoria(robot):
    robot.nueva_partida()
    cfg = robot.app.cfg
    for ctx, grupos in ayuda_teclas.GRUPOS.items():
        bloques = ayuda_teclas.por_categorias(cfg, grupos)
        assert sum(len(t) for _titulo, _que, t in bloques) == sum(len(ayuda.TECLAS[g]) for g in grupos), ctx
        assert "Otras teclas" not in [t for t, _q, _l in bloques], ctx            # cada tecla en su subcategoría
    pantallas = ayuda_teclas.otras_pantallas()
    assert len(pantallas) == 11 and all(dentro for _t, _e, dentro in pantallas)


def test_las_teclas_cambiadas_se_dicen_con_la_tuya(robot):
    robot.nueva_partida()
    cfg = robot.app.cfg
    teclado.cambiar(cfg, pygame.K_c, pygame.K_F11)
    textos = [t for _t, _q, lista in ayuda_teclas.por_categorias(cfg, ("general",)) for t in lista]
    assert any(t.startswith("En cualquier momento. F11: dónde estoy") for t in textos)
    teclado.restablecer(cfg)


def test_ningun_boton_ni_accion_del_mando_se_pierde(robot):
    robot.nueva_partida()
    md = robot.app.mando
    bloques = ayuda_teclas.mando_por_categorias(md)
    lineas = " | ".join(t for _t, _q, lista in bloques for t in lista)
    for a, (que, *_r) in mando.ACCIONES.items():
        if a != "nada":
            assert (que[:1].upper() + que[1:]) in lineas, a
    for ctx in ("pie", "coche", "pie_combo", "coche_combo"):
        for b, a in md.mapa[ctx].items():
            if a != "nada" and not (ctx.endswith("_combo") and b == mando.COMBINAR):
                assert (ctx, b) in ayuda_teclas.donde_accion(md, a) or any(c == ctx and bb in ("touchpad", "misc") for c, bb in ayuda_teclas.donde_accion(md, a)), (ctx, b, a)
    assert len([t for _t, _q, lista in bloques if _t == "El menú de acciones: lo que no tiene botón propio" for t in lista]) == len(mando.MENU_ACCIONES)


def test_cambiar_un_boton_por_funciones_no_pierde_ninguna_accion(robot):
    robot.nueva_partida()
    md = robot.app.mando
    try:
        desplazada, libre = mando_funciones.asignar(md, "pie", "a", "atacar")       # A interactuaba; atacar estaba en el gatillo derecho
        assert md.mapa["pie"]["a"] == "atacar" and desplazada == "interactuar" and md.mapa["pie"][libre] == "interactuar" and libre == "rt"
        assert ayuda_teclas.botones_cambiados(md)
    finally:
        md.restablecer()
    assert not ayuda_teclas.botones_cambiados(md)


def test_teclas_y_mando_en_el_menu_principal_y_en_opciones(robot):
    app = robot.app
    m = app.pila[-1]
    assert "Teclas y mando" in _textos(m)
    tm = _entrar(robot, "Teclas y mando")
    assert _textos(tm)[:2] == ["El teclado", "El mando"]
    robot.tecla(pygame.K_ESCAPE)
    from juego.menus_ajustes import teclas_y_mando
    teclas_y_mando(app, lambda: None)
    assert _textos(app.pila[-1])[:3] == ["Teclado: cambiar las teclas", "Mando: botones, nombres y vibración", "Consultar las teclas y los botones"]
