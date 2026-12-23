"""Opciones que dependen de otra (1.8.3, foro): no se ven cuando su opción madre las deja sin efecto, aparecen al momento al
cambiarla (el menú lo dice y suena), no pierden su valor, y con «Mostrar también las opciones que ahora no tienen efecto»
se ven todas. La ayuda F1 de cada madre dice qué depende de ella. Además, el buscador de opciones y las opciones de juego
que viajan con cada partida guardada (opciones_dep.py)."""
import pygame

from juego import menus_juego, opciones_dep as dep
from juego.config import POR_DEFECTO, OPCIONES
from juego.menus import Menu, EntradaTexto


def _t(o):
    return o.texto


def _opciones(robot):
    menus_juego.opciones(robot.app)
    return robot.app.pila[-1]


def _seccion(robot, empieza):
    raiz = robot.app.pila[-1]
    raiz.i = next(k for k, o in enumerate(raiz.opciones) if _t(o).startswith(empieza))
    robot.tecla(pygame.K_RETURN)
    m = robot.app.pila[-1]
    assert m is not raiz and isinstance(m, Menu)
    return m


def _ir(m, empieza):
    m.i = next(k for k, o in enumerate(m.opciones) if _t(o).startswith(empieza))
    return m.opciones[m.i]


def _hay(m, empieza):
    return any(_t(o).startswith(empieza) for o in m.opciones)


def test_las_opciones_nuevas_y_sus_valores_de_serie():
    assert POR_DEFECTO["opciones_todas"] is False
    assert POR_DEFECTO["opciones_partida"] == "avisar" and OPCIONES["opciones_partida"] == ["avisar", "recuperar", "no"]


def test_la_respiracion_se_oculta_sin_cansancio_y_aparece_al_volver(robot):
    app = robot.app
    cfg = app.cfg
    cfg["respiracion_volumen"] = "alta"                     # su valor guardado no se pierde
    _opciones(robot)
    m = _seccion(robot, "Movimiento y conducción")
    assert _hay(m, "Volumen de la respiración") and _hay(m, "Frecuencia de la respiración")
    n = len(m.opciones)
    _ir(m, "Aguante al correr")
    while cfg["aguante_correr"] != "sin":
        robot.tecla(pygame.K_RIGHT)
    assert not _hay(m, "Volumen de la respiración") and not _hay(m, "Frecuencia de la respiración")
    assert len(m.opciones) == n - 2 and _t(m.opciones[m.i]).startswith("Aguante al correr")       # sigues en la misma opción
    assert "Se ocultan 2 opciones que ya no tienen efecto" in app.voz.registro[-1]
    assert cfg["respiracion_volumen"] == "alta"
    robot.tecla(pygame.K_RIGHT)                            # de sin cansancio a normal: vuelven
    assert cfg["aguante_correr"] == "normal" and len(m.opciones) == n
    assert "Aparecen 2 opciones más en esta sección" in app.voz.registro[-1]
    assert _t(m.opciones[m.i]).startswith("Aguante al correr")
    # la frecuencia depende además del volumen: apagada, se oculta solo ella
    _ir(m, "Volumen de la respiración")
    while cfg["respiracion_volumen"] != "apagada":
        robot.tecla(pygame.K_RIGHT)
    assert not _hay(m, "Frecuencia de la respiración") and "Se oculta 1 opción" in app.voz.registro[-1]


# Desde la 1.8.3 (foro) dependen del oficio de policía, además de la guía, el tope de apercibimientos, los días de
# suspensión (solo si el tope no es la expulsión), la caducidad de los apercibimientos y los avisos que suben.
HIJAS_POLICIA = ("De servicio, guía para parar a un conductor", "De agente, al llegar al tope de apercibimientos", "Días de suspensión",
                 "De agente, los apercibimientos caducan", "De agente, el rigor de asuntos internos", "De agente, los avisos suben de dificultad y de paga",
                 "De servicio, pedir refuerzos por la emisora", "De agente, los detenidos", "De agente, tu taquilla: uniforme y dotación",
                 "De agente, patrullar con compañero", "De agente, el rango, los detenidos vivos y el informe", "De agente, la cámara corporal y las denuncias",
                 "De agente, operaciones contra las bandas", "De agente, sobornos y compañeros corruptos", "De agente, represalias contra ti y los tuyos",
                 "De agente, cómo se entra en la policía", "De agente, el conductor se va tras la multa o el aviso",
                 "De agente, el arma de servicio",      # 1.8.8, foro
                 "De agente, lo que sueltan los caídos", "De agente, un coche patrulla para las operaciones",      # 1.8.8, foro 1328
                 "De agente, cerrar solo un aviso que no avanza")      # 1.8.9, foro


def test_el_policia_y_su_guia(robot):
    cfg = robot.app.cfg
    assert cfg["policia_tope"] != "expulsion"                                 # de serie, la suspensión: se ven los días
    _opciones(robot)
    m = _seccion(robot, "La calle")
    for nombre in HIJAS_POLICIA:                                              # sin el oficio de policía no se ve ninguna
        assert not _hay(m, nombre), nombre
    o = _ir(m, "Modo: poder trabajar de policía")
    assert "De esta opción dependen" in o.ayuda
    for nombre in HIJAS_POLICIA:
        if nombre != "Días de suspensión":                                    # esta depende también del tope: la dice su madre
            assert f"«{nombre}»" in o.ayuda, nombre
    robot.tecla(pygame.K_RIGHT)
    assert cfg["oficio_policia"]
    for nombre in HIJAS_POLICIA:
        assert _hay(m, nombre), nombre
    assert f"Aparecen {len(HIJAS_POLICIA)} opciones más en esta sección" in robot.app.voz.registro[-1]
    hija = next(x for x in m.opciones if _t(x).startswith("De servicio, guía"))
    assert "Depende de «Modo: poder trabajar de policía»" in hija.ayuda
    # los días de suspensión dependen además del tope: con la expulsión se ocultan, y vuelven al quitarla
    _ir(m, "De agente, al llegar al tope de apercibimientos")
    while cfg["policia_tope"] != "expulsion":
        robot.tecla(pygame.K_RIGHT)
    assert not _hay(m, "Días de suspensión") and "Se oculta 1 opción" in robot.app.voz.registro[-1]
    robot.tecla(pygame.K_RIGHT)
    assert cfg["policia_tope"] != "expulsion" and _hay(m, "Días de suspensión")


def test_sin_policia_oculta_lo_de_la_policia_en_otras_secciones(robot):
    cfg = robot.app.cfg
    _opciones(robot)
    m = _seccion(robot, "Combate y dificultad")
    o = _ir(m, "Asistencia: sin policía")
    assert "dependen" in o.ayuda and "Perros policía" in o.ayuda and "en La calle" in o.ayuda and "Modificador: policía más severa" in o.ayuda
    robot.tecla(pygame.K_RIGHT)
    assert cfg["sin_policia"] and not _hay(m, "Modificador: policía más severa")
    robot.app.cerrar(m)
    calle = _seccion(robot, "La calle")
    for nombre in ("Perros policía", "Patrullas de policía", "Multa o soborno", "Controles de carretera", "Radio de la policía", "Helicóptero de la policía"):
        assert not _hay(calle, nombre), nombre
    assert _hay(calle, "Modo: poder trabajar de policía")
    robot.app.cerrar(calle)
    mov = _seccion(robot, "Movimiento y conducción")
    assert not _hay(mov, "Normas de tráfico")
    robot.app.cerrar(mov)
    cfg["sin_policia"] = False
    calle = _seccion(robot, "La calle")
    assert _hay(calle, "Perros policía") and _hay(calle, "Radio de la policía")


def test_el_contenido_para_adultos_y_la_vida_sentimental(robot):
    app = robot.app
    cfg = app.cfg
    _opciones(robot)
    m = _seccion(robot, "Contenido para adultos")
    assert not _hay(m, "La noche con alguien") and not _hay(m, "El laboratorio") and not _hay(m, "Escenas privadas") and not _hay(m, "Vida en pareja")
    assert _hay(m, "Me atraen") and _hay(m, "Soy")               # con la vida sentimental apta para todos, que es lo de serie
    # al activarlo se pregunta en otro menú; al volver, la sección dice lo que aparece
    _ir(m, "Contenido para mayores de 18 años")
    robot.tecla(pygame.K_RIGHT)
    conf = app.pila[-1]
    assert conf is not m
    conf.i = next(k for k, o in enumerate(conf.opciones) if _t(o).startswith("Sí, soy mayor"))
    robot.tecla(pygame.K_RETURN)
    assert cfg["adultos"] and app.pila[-1] is m
    assert _hay(m, "La noche con alguien") and _hay(m, "El laboratorio") and _hay(m, "Vida en pareja")
    assert _hay(m, "Sueños eróticos") and _hay(m, "Sueños húmedos") and _hay(m, "Sustancias que te quitan la voluntad")      # los sueños y la voluntad
    assert "Aparecen 8 opciones más en esta sección" in " | ".join(app.voz.registro[-3:])
    robot.app.cerrar(m)
    vida = _seccion(robot, "Vida, reputación")
    assert not _hay(vida, "Vida sentimental apta para todos")         # con el contenido para adultos ya hay relaciones
    assert _hay(vida, "Citas interactivas")
    robot.app.cerrar(vida)
    cfg["adultos"] = False
    cfg["pareja_familiar"] = False
    vida = _seccion(robot, "Vida, reputación")
    assert _hay(vida, "Vida sentimental apta para todos") and not _hay(vida, "Citas interactivas") and not _hay(vida, "La vida social se vive en persona")
    robot.app.cerrar(vida)
    adultos = _seccion(robot, "Contenido para adultos")
    assert not _hay(adultos, "Me atraen") and _hay(adultos, "Contenido para mayores de 18 años")


def test_mostrar_todas_y_la_marca_sin_efecto(robot):
    cfg = robot.app.cfg
    raiz = _opciones(robot)
    textos = [_t(o) for o in raiz.opciones]
    assert textos[1] == "Buscar una opción" and textos[2] == "Mostrar también las opciones que ahora no tienen efecto: no"
    o = _ir(raiz, "Mostrar también")
    assert "La ayuda F1" in o.ayuda
    robot.tecla(pygame.K_RIGHT)
    assert cfg["opciones_todas"]
    m = _seccion(robot, "La calle")
    guia = next(x for x in m.opciones if _t(x).startswith("De servicio, guía"))
    assert _t(guia).endswith("(ahora sin efecto)")
    cfg["oficio_policia"] = True
    assert not _t(guia).endswith("(ahora sin efecto)")


def test_las_dependencias_de_las_demas_secciones(robot):
    cfg = robot.app.cfg
    raiz = _opciones(robot)
    reg = raiz.registro
    casos = [("voces_idioma", "voces_grabadas", False), ("voces_propias", "voces_grabadas", False),
             ("vol_ambiente_musical", "musica_ambiente", False), ("describir_zonas", "anunciar_barrios", False),
             ("vuelo_asistido", "vuelo_real", False), ("vuelo_combustible", "vuelo_real", False),
             ("piloto_trabajos", "piloto_gps", False), ("reconectar_minutos", "reconectar", False),
             ("preguntar_cambio_protagonista", "varios_protagonistas", False), ("contaminadores", "limpieza_agua", False),
             ("contaminadores", "sucesos", False), ("pareja_convive", "adultos", False)]
    for hija, madre, _ in casos:
        o = reg.por_clave[hija]
        antes = cfg[madre]
        cfg[madre] = True
        if hija == "piloto_trabajos":
            cfg["conduccion"] = "asistida"
        assert reg.visible(o), hija
        cfg[madre] = False
        assert not reg.visible(o), hija
        cfg[madre] = antes
    # la cadena: sin conducción asistida no hay piloto, ni lo que depende de él
    cfg["piloto_gps"] = True
    cfg["conduccion"] = "libre"
    assert not reg.visible(reg.por_clave["piloto_gps"]) and not reg.visible(reg.por_clave["piloto_trabajos"]) and not reg.visible(reg.por_clave["frenada_auto"])
    cfg["conduccion"] = "asistida"
    assert reg.visible(reg.por_clave["piloto_trabajos"])
    # el motor de sonido: el eco solo con el envolvente; el holgado y la segunda salida, con el clásico
    assert not reg.visible(reg.por_clave["eco_lugares"]) and reg.visible(reg.por_clave["sonido_holgado"]) and reg.visible(reg.por_clave["salida_extra"])
    cfg["motor_sonido"] = "envolvente"
    assert reg.visible(reg.por_clave["eco_lugares"]) and not reg.visible(reg.por_clave["sonido_holgado"])
    cfg["sonido_mono"] = True                                 # con sonido mono se usa siempre el clásico
    assert not reg.visible(reg.por_clave["eco_lugares"]) and reg.visible(reg.por_clave["salida_extra"])
    # la voz de Windows: sus ajustes solo cuando habla ella
    robot.app.voz.sapi = False
    cfg["voz_sapi"] = False
    assert not reg.visible(reg.por_clave["voz_velocidad"])
    cfg["voz_sapi"] = True
    assert reg.visible(reg.por_clave["voz_tono"])
    cfg["voz_sapi"] = False
    robot.app.voz.sapi = True                                  # sin lector de pantalla, habla la voz de Windows
    assert reg.visible(reg.por_clave["voz_volumen"])


def test_cada_madre_dice_en_f1_sus_hijas(robot):
    raiz = _opciones(robot)
    reg = raiz.registro
    madres = set()
    for o, _ in reg.todas():
        d = getattr(o, "depende", None)
        if d is not None and d.madres:
            madres.update(k for k in d.madres if k in reg.por_clave)
            assert "Depende de" in o.ayuda, _t(o)
    assert {"aguante_correr", "oficio_policia", "sin_policia", "adultos", "vuelo_real", "voces_grabadas", "reconectar"} <= madres
    for k in madres:
        assert "De esta opción depende" in reg.por_clave[k].ayuda, k
    # y F1 lo dice en el menú
    m = _seccion(robot, "Jugar en línea")
    _ir(m, "En un servidor, esperar y volver a entrar")
    robot.tecla(pygame.K_F1)
    assert "Minutos que se espera como mucho" in robot.app.voz.registro[-1]


def test_otro_modulo_puede_usar_depende(robot):
    """El mecanismo es general: una sección que añada otro módulo usa depende= igual."""
    from juego.menus import Opcion
    cfg = robot.app.cfg
    reg = dep.Registro(cfg)
    madre = dep.marcar(Opcion("Madre"), "combustible", "Madre")
    hija = dep.marcar(Opcion("Hija"), None, "Hija", depende="combustible")
    reg.seccion("Prueba", [madre, hija])
    reg.preparar([])
    cfg["combustible"] = False
    m = dep.MenuSeccion(robot.app, "Prueba", [madre, hija], reg)
    assert [_t(o) for o in m.opciones] == ["Madre", "Volver"]
    cfg["combustible"] = True
    m.leer()
    assert [_t(o) for o in m.opciones] == ["Madre", "Hija", "Volver"] and "Aparece 1 opción más" in robot.app.voz.registro[-1]


# ====================================================================== el buscador
def test_buscar_una_opcion_encuentra_el_hambre_en_combate(robot):
    app = robot.app
    raiz = _opciones(robot)
    _ir(raiz, "Buscar una opción")
    robot.tecla(pygame.K_RETURN)
    assert isinstance(app.pila[-1], EntradaTexto)
    for c in "hambre":
        robot.tecla(getattr(pygame, "K_" + c), unicode=c)
    robot.tecla(pygame.K_RETURN)
    m = app.pila[-1]
    assert isinstance(m, Menu) and m.titulo.startswith("Opciones con hambre")
    o = m.opciones[0]
    assert _t(o).startswith("Vida realista: hambre, sed, sueño e higiene: no") and "En Combate y dificultad" in _t(o)
    m.i = 0
    robot.tecla(pygame.K_RIGHT)                              # se cambia allí mismo
    assert app.cfg["vida_realista"]
    # sin tildes, y encuentra también las que ahora no se ven
    hallados = dep.buscar(app, raiz.registro, "guia policia")
    assert any(_t(o).startswith("De servicio, guía para parar a un conductor") and "(ahora sin efecto)" in _t(o) for o, _ in hallados)
    assert dep.buscar(app, raiz.registro, "zzzqqq") == []


# ====================================================================== las opciones de juego de cada partida
def test_la_partida_guarda_sus_opciones_y_avisa_al_cargarla(robot):
    app = robot.app
    p = robot.nueva_partida()
    app.cfg["vida_realista"] = True
    app.cfg["dificultad"] = "dificil"
    menus_juego.escribir_ranura(p, "1")
    d = menus_juego.leer_ranura("1")
    assert d["opciones_juego"]["vida_realista"] is True and d["opciones_juego"]["dificultad"] == "dificil"
    assert "vol_maestro" not in d["opciones_juego"] and "voz_sapi" not in d["opciones_juego"]
    app.cfg["vida_realista"] = False
    app.cfg["dificultad"] = "normal"
    assert menus_juego.cargar(app, "1")
    dicho = robot.dicho()
    assert "Esta partida se guardó con 2 opciones de juego distintas de las de ahora" in dicho
    assert "Vida realista: hambre, sed, sueño e higiene: sí; ahora, no" in dicho and "Dificultad: difícil; ahora, normal" in dicho
    assert not app.cfg["vida_realista"]                       # con avisar no se cambia nada
    # en Partidas guardadas aparece la opción de ponerlas
    app.pila.append(app.pila[-1])
    _opciones(robot)
    m = _seccion(robot, "Partidas guardadas")
    o = _ir(m, "Usar las opciones de juego de esta partida: 2 distintas")
    robot.tecla(pygame.K_RETURN)
    assert app.cfg["vida_realista"] and app.cfg["dificultad"] == "dificil"
    assert "Hecho:" in app.voz.registro[-1] and "en lugar de no" in app.voz.registro[-1]
    m.leer()
    assert not _hay(m, "Usar las opciones de juego de esta partida")


def test_con_ponerlas_se_ponen_solas_y_con_no_no_se_dice_nada(robot):
    app = robot.app
    p = robot.nueva_partida()
    app.cfg["combustible"] = True
    menus_juego.escribir_ranura(p, "2")
    app.cfg["combustible"] = False
    app.cfg["opciones_partida"] = "recuperar"
    assert menus_juego.cargar(app, "2")
    assert app.cfg["combustible"] and "Se ponen las opciones de juego que tenía esta partida" in robot.dicho()
    app.cfg["combustible"] = False
    app.cfg["opciones_partida"] = "no"
    app.voz.registro.clear()
    assert menus_juego.cargar(app, "2")
    assert not app.cfg["combustible"] and "opciones de juego" not in robot.dicho()


def test_una_partida_antigua_sin_opciones_carga_sin_aviso(robot):
    app = robot.app
    p = robot.nueva_partida()
    menus_juego.escribir_ranura(p, "3")
    from juego import cifrado
    d = menus_juego.leer_ranura("3")
    d.pop("opciones_juego")
    cifrado.escribir_json(menus_juego._archivo("3"), d)
    app.cfg["vida_realista"] = not app.cfg["vida_realista"]
    app.voz.registro.clear()
    assert menus_juego.cargar(app, "3")
    assert "opciones de juego" not in robot.dicho() and app.partida.opciones_guardadas is None
    assert dep.diferencias(app.cfg, {"dificultad": "imposible", "vida_realista": "si", "nada": 1}) == []      # valores raros: no cuentan


def test_la_foto_cubre_las_opciones_de_juego_de_las_secciones(robot):
    """Cada opción de sí o no de Combate y dificultad, La calle y Vida, reputación viaja con la partida."""
    raiz = _opciones(robot)
    reg = raiz.registro
    for titulo, ops in reg.secciones:
        if titulo.startswith(("Combate y dificultad", "La calle", "Vida, reputación")):
            for o in ops:
                k = getattr(o, "clave", None)
                if k and isinstance(POR_DEFECTO.get(k), bool) and k not in ("preguntar_cambio_protagonista", "taller_avisos", "aviso_acierto",
                                                                              "frases_reacciones", "policia_guia", "acierto_segun_vida", "disparo_alterno"):
                    assert k in dep.FOTO, k
    assert all(k in POR_DEFECTO for k in dep.FOTO)


def test_el_servidor_no_guarda_foto(robot):
    """En un servidor el personaje lo guarda el servidor: escribir_ranura no llega a la foto, y no falla."""
    p = robot.nueva_partida()
    p.en_servidor = True
    p.sv_guardar = lambda ya=False: True
    assert menus_juego.escribir_ranura(p, "1") is True
