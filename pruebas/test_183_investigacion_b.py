"""1.8.3: la agenda del móvil, los marcadores completos, la velocidad fija y la ráfaga con una pulsación, cómo va el
enemigo fijado y la ventana para baja visión. Se juega como lo haría alguien con lector de pantalla: con el móvil, las
teclas y los fotogramas; y se mira también la opción apagada, las partidas antiguas, el servidor y el editor."""

import types

import pygame

from juego import agenda as AG, ayudas_juego as AY, baja_vision as BV, config, mundo as M, sintesis
from juego.catalogo_sonidos import FICHAS
from juego.entidades import Jugador, Persona
from juego.menus import EntradaTexto

from pruebas.test_171_tanda5 import _empezar, _todo, _texto, _elegir
from pruebas.cuentas import SONIDOS

NUEVOS = ("agenda_aviso", "marcador_radar", "marcador_enviar", "crucero_fijar", "crucero_soltar")


def _ahora(p):
    return int(p.dia * 1440 + p.reloj)


def _avisos(robot, n=100):
    antes = len(robot.app.voz.registro)
    robot.frames(n)
    return " | ".join(robot.app.voz.registro[antes:])


def _escribir(robot, texto):
    cima = robot.app.pila[-1]
    assert isinstance(cima, EntradaTexto), cima
    cima.texto = texto
    robot.tecla(pygame.K_RETURN)


def _movil(robot, opcion):
    robot.tecla(pygame.K_m)
    _elegir(robot, opcion)


def _al_volante(robot, modelo="utilitario"):
    p = robot.p
    x, y, d = p.plaza_cercana()
    v = p.crear_vehiculo(modelo, x, y, d, None)
    p.j.x, p.j.y = x + 2, y
    p._subir(v, False, callar=True)
    p.cfg["conduccion"] = "asistida"
    p.preparar_conduccion()
    return v


# ====================================================================== la agenda
def test_un_recordatorio_tuyo_desde_el_movil_avisa_antes_y_a_su_hora(robot):
    p = _empezar(robot)
    _movil(robot, "Agenda")
    assert "Agenda" in _todo(robot)
    _elegir(robot, "Añadir un recordatorio")
    _elegir(robot, "Texto")
    _escribir(robot, "Recoger el coche del taller")
    m = robot.app.pila[-1]
    assert _texto(m.opciones[0]) == "Texto: Recoger el coche del taller"
    _elegir(robot, "Guardar el recordatorio")
    assert "Apuntado" in _todo(robot)
    r = p.agenda_mia()[0]
    assert r["texto"] == "Recoger el coche del taller" and r["min"] > _ahora(p)
    # se ve en la agenda, por orden
    m = robot.app.pila[-1]
    m.refrescar(False)
    assert any("Recoger el coche del taller" in _texto(o) for o in m.opciones)
    robot.tecla(pygame.K_ESCAPE)
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is p
    # media hora antes y a la hora, con su sonido
    p.reloj = (r["min"] - 20) % 1440
    p.dia = (r["min"] - 20) // 1440
    dicho = _avisos(robot)
    assert "Dentro de 20 minutos: Recoger el coche del taller" in dicho, dicho
    p.reloj, p.dia = r["min"] % 1440 + 1, r["min"] // 1440
    dicho = _avisos(robot)
    assert "Agenda, es la hora: Recoger el coche del taller" in dicho
    assert "Agenda, es la hora" not in _avisos(robot)                # una sola vez


def test_con_los_avisos_apagados_no_avisa_y_la_repeticion_diaria_salta_al_dia_siguiente(robot):
    p = _empezar(robot)
    p.cfg["agenda_avisos"] = "nada"
    r = p.agenda_poner("Regar las plantas", _ahora(p) + 5, "diaria")
    p.reloj += 6
    assert "Regar" not in _avisos(robot)
    p.cfg["agenda_avisos"] = "solo_tuyos"
    p.agenda_vistos().clear()
    r["min"] = _ahora(p) + 2
    p.reloj += 3
    assert "Agenda, es la hora: Regar las plantas" in _avisos(robot)
    assert r["min"] > _ahora(p) + 1400 and r in p.agenda_mia()   # mañana a la misma hora


def test_la_agenda_junta_lo_que_ya_tiene_fecha_sin_guardarlo_aparte(robot):
    p = _empezar(robot)
    j = p.j
    from juego import biblioteca, loteria
    p.bib()["prestados"].append({"libro": biblioteca.LIBROS[0]["id"], "hasta": p.dia + 2})
    j.loteria.boletos = [{"n": 12345, "sorteo": p.dia, "donde": None}]
    bar = next(l for l in p.mundo.lugares.values() if l.tipo in ("bar", "taberna"))
    j.quedadas = [{"con": "c:Lucía", "nombre": "Lucía", "lugar": bar.id, "min": _ahora(p) + 120, "act": "copa", "estado": "pendiente"}]
    textos = [e["texto"] for e in p.agenda_entradas()]
    assert any(t.startswith("Has quedado con Lucía") for t in textos)
    assert "Sorteo de la lotería, con tus boletos" in textos
    assert any(t.startswith("Devolver") for t in textos)
    assert not getattr(j, "agenda")                               # nada de eso se copia en tu agenda
    # Intro sobre la quedada lleva el GPS al bar
    _movil(robot, "Agenda")
    _elegir(robot, "hoy a las")
    assert robot.app.pila[-1] is p and p.gps and p.gps["nombre"] == bar.nombre
    # lo pendiente al cargar
    t = p.agenda_al_cargar_txt()
    assert t.startswith(" Hoy tienes") and "Lucía" in t
    p.cfg["agenda_al_cargar"] = False
    assert p.agenda_al_cargar_txt() == ""


def test_lo_pendiente_se_dice_al_cargar_la_partida(robot):
    p = _empezar(robot)
    p.agenda_poner("Llamar a mamá", _ahora(p) + 60)
    guardado = p.a_dict()
    robot.app.empezar_partida(guardado)
    dicho = robot.app.voz.registro[-1]
    assert dicho.startswith("Partida cargada") and "Hoy tienes" in dicho and "en la agenda" in dicho and "Llamar a mamá" in dicho
    assert robot.app.partida.agenda_mia()[0]["texto"] == "Llamar a mamá"


def test_ideas_para_ahora_encajan_con_la_hora_y_el_dinero(robot):
    p = _empezar(robot)
    p.reloj = 18 * 60
    p.j.dinero = 5000
    ideas = p.ideas_ahora()
    assert 1 <= len(ideas) <= AG.AJ.entero("ideas_max")
    assert all(l.mapa == p.mundo.id for _, l, _ in ideas)
    p.j.dinero = 0
    assert all(int(i.get("dinero_min", 0)) == 0 for i, _, _ in p.ideas_ahora())
    p.j.dinero = 5000
    _movil(robot, "Agenda")
    _elegir(robot, "Ideas para ahora")
    m = robot.app.pila[-1]
    primera = _texto(m.opciones[0])
    robot.tecla(pygame.K_RETURN)
    assert robot.app.pila[-1] is p and p.gps is not None and p.gps["nombre"] in primera


def test_las_ideas_salen_de_los_datos_y_un_mod_las_cambia(datos_de_serie):
    d = M.cargar_datos()
    assert {i["id"] for i in d["ideas_ahora"]} >= {"comer", "mision", "cine"}
    AG.configurar({"ideas_ahora": [{"id": "x", "texto": "Algo", "tipos": ["cine"]}, {"id": "y", "texto": "Nada", "tipos": ["cine"], "disponible": False}]})
    assert [i["id"] for i in AG.IDEAS] == ["x"]
    AG.configurar({})
    assert len(AG.IDEAS) == len(AG._IDEAS_SERIE)


# ====================================================================== los marcadores
def test_guardar_con_nombre_y_nota_verlos_ir_y_borrar_cualquiera(robot):
    p = _empezar(robot)
    _movil(robot, "Marcadores personales")
    _elegir(robot, "Guardar un marcador")
    _escribir(robot, "La fuente")
    _escribir(robot, "Aquí quedé con Lucía")
    mk = p.marc_lista()[0]
    assert mk["nombre"] == "La fuente" and mk["nota"] == "Aquí quedé con Lucía" and "Guardado: La fuente" in _todo(robot)
    p.j.x += 40
    _elegir(robot, "Guardar un marcador")
    _escribir(robot, "")                                     # sin nombre: el que se propone
    _escribir(robot, "")
    assert len(p.marc_lista()) == 2 and p.marc_lista()[1]["nombre"]
    m = robot.app.pila[-1]
    m.refrescar(False)
    assert _texto(m.opciones[1]).startswith(p.marc_lista()[1]["nombre"])          # el más cercano, primero
    # borrar el primero, no el último
    _elegir(robot, "La fuente")
    _elegir(robot, "Borrar este marcador")
    assert [x["nombre"] for x in p.marc_lista()] != ["La fuente"] and len(p.marc_lista()) == 1
    # ir con el GPS
    _elegir(robot, p.marc_lista()[0]["nombre"])
    _elegir(robot, "Ir con el GPS")
    assert robot.app.pila[-1] is p and p.gps["nombre"] == p.marc_lista()[0]["nombre"]


def test_el_gps_lleva_a_un_marcador_de_otra_localidad(robot):
    p = _empezar(robot)
    otra = p.mapas["villaseca"]
    l = next(iter(otra.lugares.values()))
    p.marc_lista().append({"nombre": "El huerto", "nota": "", "mapa": "villaseca", "x": l.x + 5, "y": l.y})
    p.gps_a_marcador(p.marc_lista()[0])
    assert p.gps is not None and p.gps.get("final_marca", {}).get("nombre") == "El huerto"
    p.cambiar_mapa("villaseca", l.x, l.y, None, "")
    assert p.gps and p.gps["nombre"] == "El huerto" and p.gps["dest"] == (l.x + 5, l.y)
    assert "el GPS sigue hasta tu marcador El huerto" in _todo(robot)


def test_salen_en_el_radar_con_su_sonido_y_su_filtro_y_en_el_explorador(robot):
    p = _empezar(robot)
    p.marc_guardar("Mi esquina")
    p.j.x += 20
    sonados = []
    viejo = p.son
    p.son = lambda n, *a, **k: (sonados.append(n), viejo(n, *a, **k))[1]
    p.cfg["radar_filtro"] = "todo"
    for _ in range(40):
        robot.tecla(pygame.K_TAB)
        if "tu marcador Mi esquina" in robot.app.voz.registro[-1]:
            break
    assert "tu marcador Mi esquina" in robot.app.voz.registro[-1] and "marcador_radar" in sonados
    while p.cfg["radar_filtro"] != "marcadores":
        robot.tecla(pygame.K_F6)
    assert "solo tus marcadores" in robot.app.voz.registro[-1]
    robot.tecla(pygame.K_TAB)
    assert "tu marcador Mi esquina" in robot.app.voz.registro[-1] and "1 de 1" in robot.app.voz.registro[-1]
    robot.tecla(pygame.K_F9)
    ex = robot.app.pila[-1]
    assert any(getattr(x, "tipo", "") == "marcador" for x in ex.cerca)
    robot.tecla(pygame.K_ESCAPE)


def test_pasar_un_marcador_a_un_amigo_que_decide_si_lo_acepta(robot):
    p = _empezar(robot)
    enviados = []
    p.red = types.SimpleNamespace(id=5, conectado=True, enviar=enviados.append)
    amigo = types.SimpleNamespace(id=7, nombre="Ana")
    p.remotos = {7: amigo}
    mk = p.marc_guardar("El mirador", "buenas vistas")
    assert p.marc_compartir(mk, amigo)
    d = enviados[-1]["d"]
    assert enviados[-1]["t"] == "act" and d["que"] == "marcador" and d["a"] == 7 and d["nombre"] == "El mirador"
    # lo que llega: no se guarda solo
    d2 = dict(d, a=5, nombre="La cueva")
    p._coop_mensaje(7, "Ana", d2)
    assert "Ana te pasa un marcador: La cueva" in _todo(robot) and len(p.marc_lista()) == 1
    p._coop_mensaje(7, "Ana", dict(d2, a=99))                    # a otro jugador: nada
    assert len(p.marc_ofertas()) == 1
    _movil(robot, "Marcadores personales")
    _elegir(robot, "Marcadores que te pasan")
    _elegir(robot, "Aceptar")
    assert [x["nombre"] for x in p.marc_lista()] == ["El mirador", "La cueva"] and not p.marc_ofertas()


def test_partidas_antiguas_sin_agenda_y_con_marcadores_viejos(robot):
    p = _empezar(robot)
    j = Jugador()
    d = j.a_dict()
    del d["agenda"], d["agenda_vistos"]
    d["marcadores"] = [{"nombre": "Marcador 1: algo", "mapa": "puerto_bravo", "x": 10.0, "y": 10.0}]
    j2 = Jugador()
    j2.de_dict(d)
    p.j.__dict__.update({k: v for k, v in j2.__dict__.items() if k != "veh"})
    assert p.agenda_mia() == [] and p.marc_lista()[0]["nota"] == ""
    assert isinstance(p.agenda_entradas(), list)
    p.j.marcadores.append({"roto": True})
    assert len(p.marc_lista()) == 1


# ====================================================================== la velocidad fija
def test_fin_fija_la_velocidad_la_cambia_de_diez_en_diez_y_frenar_la_suelta(robot):
    p = _empezar(robot, frenada_auto=False)
    v = _al_volante(robot)
    robot.frames(30, mantener=(pygame.K_UP,))
    assert v.vel * 3.6 > AY.AJ("crucero_min_kmh")
    robot.tecla(pygame.K_END)
    fija = p._crucero
    assert fija is not None and "Velocidad fija" in robot.app.voz.registro[-1]
    robot.frames(60)                                             # sin tocar nada, sigue a esa velocidad
    assert abs(v.vel - fija) < 0.6
    robot.tecla(pygame.K_UP, pygame.KMOD_SHIFT)
    assert abs(p._crucero - (fija + 10 / 3.6)) < 0.01
    robot.tecla(pygame.K_DOWN, pygame.KMOD_SHIFT)
    assert abs(p._crucero - fija) < 0.01
    robot.frames(3, mantener=(pygame.K_DOWN,))
    assert p._crucero is None and "Velocidad libre" in _todo(robot)
    robot.tecla(pygame.K_END, pygame.KMOD_SHIFT)                 # al límite de la ciudad
    assert abs(p._crucero * 3.6 - 50) < 0.5
    robot.tecla(pygame.K_END)
    assert p._crucero is None


def test_velocidad_fija_apagada_y_en_conduccion_libre_no_hace_nada(robot):
    p = _empezar(robot)
    _al_volante(robot)
    p.cfg["crucero"] = False
    robot.tecla(pygame.K_END)
    assert p._crucero is None and "apagado" in robot.app.voz.registro[-1]
    p.cfg["crucero"] = True
    p.cfg["conduccion"] = "libre"
    robot.tecla(pygame.K_END)
    assert p._crucero is None and "conducción asistida" in robot.app.voz.registro[-1]


# ====================================================================== la ráfaga con una pulsación
def test_disparo_automatico_con_una_pulsacion(robot):
    p = _empezar(robot)
    j = p.j
    j.armas["subfusil"] = {"cargador": 30, "reserva": 0}
    j.arma = "subfusil"
    p.cfg["disparo_alterno"] = True
    robot.tecla(pygame.K_SPACE)
    assert p._rafaga is not None
    robot.frames(30)                                             # sin mantener: sigue disparando
    assert j.armas["subfusil"]["cargador"] < 25
    robot.tecla(pygame.K_SPACE)
    assert p._rafaga is None
    queda = j.armas["subfusil"]["cargador"]
    robot.frames(30)
    assert j.armas["subfusil"]["cargador"] == queda
    # apagada: una pulsación, un disparo
    p.cfg["disparo_alterno"] = False
    robot.tecla(pygame.K_SPACE)
    robot.frames(30)
    assert p._rafaga is None and j.armas["subfusil"]["cargador"] == queda - 1


# ====================================================================== el enemigo fijado
def test_como_va_el_enemigo_fijado_al_fijarlo_con_inicio_y_cuando_cambia(robot):
    p = _empezar(robot)
    x, y = p.pos()
    e = Persona("enemigo", x + 8, y, "Matón")
    e.salud, e.hostil, e.activo, e.estado = 100.0, True, True, "quieto"
    p.personas.append(e)
    robot.tecla(pygame.K_q)
    assert "Está entero" in robot.app.voz.registro[-1]
    robot.tecla(pygame.K_HOME)
    assert robot.app.voz.registro[-1].startswith("Matón: entero") and "metros" in robot.app.voz.registro[-1]
    e.salud = 40.0
    assert "malherido" in _avisos(robot, 3)
    e.estado = "huye"
    assert "huyendo" in _avisos(robot, 3)
    p.cfg["fijado_estado"] = "nada"
    e.salud = 10.0
    assert "a punto de caer" not in _avisos(robot, 3)
    robot.tecla(pygame.K_HOME)
    assert "a punto de caer" in robot.app.voz.registro[-1]
    p.objetivo = None
    robot.tecla(pygame.K_HOME)
    assert "No tienes a nadie fijado" in robot.app.voz.registro[-1]


def test_el_acierto_suena_mas_agudo_cuanto_menos_le_queda(robot):
    p = _empezar(robot)
    e = Persona("enemigo", 0, 0, "Matón")
    e.salud = 100.0
    assert p.tono_acierto(e, 10) == 2.0
    p.cfg["acierto_segun_vida"] = True
    lleno = p.tono_acierto(e, 0)
    e.salud = 30.0
    assert p.tono_acierto(e, 25) > lleno and abs(lleno - AY.AJ("tono_lleno")) < 0.01


# ====================================================================== la ventana para baja visión
def test_la_ventana_de_siempre_si_no_se_toca_nada(robot):
    cfg = robot.app.cfg
    assert not BV.en_uso(cfg)
    cfg["vista_letra"] = "enorme"
    assert BV.en_uso(cfg)
    cfg["vista_letra"] = "normal"


def test_letra_colores_y_linea_de_estado(robot, datos_de_serie):
    p = _empezar(robot)
    app = robot.app
    pygame.font.init()
    app.pantalla = pygame.Surface((900, 420))
    app.cfg["vista_colores"] = "amarillo_negro"
    app.cfg["vista_letra"] = "grande"
    app.cfg["vista_estado"] = True
    try:
        BV._fuentes(app)
        BV.dibujar(app, "Un texto largo " * 30, "Puerto Bravo")
        assert app.pantalla.get_at((5, 5))[:3] == (0, 0, 0)
        est = BV.estado_txt(app)
        assert "Salud" in est and "euros" in est and p.hora_txt() in est
        assert app.fuente.get_height() > 30
        BV.configurar({"temas_pantalla": [{"id": "amarillo_negro", "fondo": "#102030"}]})
        BV.dibujar(app, "Hola", "Puerto Bravo")
        assert app.pantalla.get_at((5, 5))[:3] == (16, 32, 48)
    finally:
        app.pantalla = None
        for k in ("vista_colores", "vista_letra", "vista_estado"):
            app.cfg[k] = config.POR_DEFECTO[k]
        BV.configurar({})


# ====================================================================== opciones, teclas, sonidos, editor y servidor
def test_opciones_con_su_ayuda_en_su_seccion(robot):
    for k in ("agenda_avisos", "agenda_al_cargar", "crucero", "disparo_alterno", "fijado_estado", "acierto_segun_vida", "vista_letra", "vista_colores", "vista_ventana", "vista_estado"):
        assert k in config.POR_DEFECTO
    assert config.POR_DEFECTO["crucero"] and not config.POR_DEFECTO["disparo_alterno"] and config.POR_DEFECTO["fijado_estado"] == "normal"
    from juego import menus_juego
    menus_juego.opciones(robot.app)
    raiz = robot.app.pila[-1]
    titulos = [_texto(o) for o in raiz.opciones]
    assert titulos.index("Pantalla para baja visión") == titulos.index("Voz") + 1
    for sec, nombre in (("Movimiento y conducción", "Mantener la velocidad con una tecla"), ("Orientación y avisos", "Recordatorios de la agenda"),
                        ("Combate y dificultad", "Disparo automático con una pulsación"), ("Combate y dificultad", "Decir cómo va el enemigo fijado"),
                        ("Pantalla para baja visión", "Tamaño de la letra")):
        _elegir(robot, sec)
        m = robot.app.pila[-1]
        o = next(o for o in m.opciones if _texto(o).startswith(nombre))
        assert o.ayuda and len(o.ayuda) > 40
        robot.tecla(pygame.K_ESCAPE)


def test_teclas_en_la_ayuda_reasignables_y_en_el_mando(robot):
    from juego import ayuda, mando, teclado
    general = dict(ayuda.TECLAS["general"])
    assert "Inicio" in general and "Fin" in dict(ayuda.TECLAS["coche"])
    codigos = [k for k, _, _ in teclado.funciones()]
    assert pygame.K_HOME in codigos and pygame.K_END in codigos
    assert mando.ACCIONES["crucero"][1] == pygame.K_END and mando.ACCIONES["estado_fijado"][1] == pygame.K_HOME


def test_cinco_sonidos_nuevos_en_todos_los_packs():
    import os
    from juego import rutas
    S = sintesis.generar()
    assert set(NUEVOS) <= set(S) and sintesis.VERSION_CACHE >= 47 and len(S) == SONIDOS
    assert set(NUEVOS) <= set(FICHAS)
    for pack in ("por_defecto", "alternativo", "envolvente", "realista", "retro"):
        archivos = set(sintesis.archivos_de(rutas.data("sonidos", pack)))
        assert set(NUEVOS) <= archivos and len(archivos) == SONIDOS, pack
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack")
    assert set(NUEVOS) <= set(sintesis.archivos_de(genny)) and len(sintesis.archivos_de(genny)) == SONIDOS


def test_el_editor_tiene_sus_secciones_y_los_datos_cargan(datos_de_serie):
    from editor.esquema import ESQUEMAS, SECCIONES
    ids = [s[0] for s in SECCIONES]
    for sec in ("agenda", "ideas_ahora", "marcadores_personales", "ayudas_juego", "temas_pantalla"):
        assert sec in ids
    for esq in ("ajuste_agenda", "idea_ahora", "ajuste_marcadores", "ajuste_ayudas_juego", "tema_pantalla"):
        assert ESQUEMAS[esq]["campos"]
    d = M.cargar_datos()
    assert d["agenda"] and d["ayudas_juego"] and len(d["temas_pantalla"]) == 5
    AY.AJ.configurar({"ayudas_juego": [{"id": "general", "crucero_paso_kmh": 5}]})
    assert AY.AJ("crucero_paso_kmh") == 5


def test_en_un_servidor_la_agenda_y_los_marcadores_van_con_lo_tuyo(robot):
    p = _empezar(robot)
    p.en_servidor = True
    p.agenda_poner("Ver a la banda", _ahora(p) + 3)
    p.reloj += 4
    assert "Ver a la banda" in _avisos(robot)
    p.marc_guardar("Base")
    assert p.marc_aqui()
    from servidor import nucleo
    assert "marcadores" not in nucleo.FUNCIONES                 # el servidor no tiene que saber nada: pasa la acción a quien va


def test_la_huella_del_mundo_del_servidor_no_cambia(datos_de_serie):
    import json
    import os
    from juego import enlinea, rutas
    d = M.cargar_datos(traducir=False)
    guardado = json.load(open(os.path.join(rutas.base(), "servidor", "mundo.json"), encoding="utf-8"))
    assert enlinea.huella_datos(d) == guardado["huella"] == "1d0b33876ae40ff3"
