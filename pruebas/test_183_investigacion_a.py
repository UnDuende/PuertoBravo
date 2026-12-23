"""La 1.8.3, accesibilidad (del estudio de mejoras): el asistente del primer arranque con la prueba de auriculares y los
perfiles de ayudas, el modo para aprender las teclas, «Lo que has cambiado» y exportar e importar las opciones, la
velocidad del juego con el tiempo de más y los reflejos resueltos solos, y el informe de fallo en un paso."""
import json
import os
import urllib.parse
import zipfile

import pygame
import pytest

from juego import accesibilidad as A, asistente, config, informe_fallo as IF, menus_juego, rutas, sintesis
from juego.menus import Menu
from pruebas.cuentas import SONIDOS


def _cima(robot):
    return robot.app.pila[-1]


def _elegir(robot, empieza):
    m = _cima(robot)
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


# ====================================================================== opciones y datos
def test_opciones_nuevas_y_lo_que_no_se_restablece():
    d = config.POR_DEFECTO
    assert d["asistente_visto"] is False and d["velocidad_juego"] == 100 and d["tiempo_extra"] == 100
    assert d["reflejos_solos"] is False and d["informe_tras_fallo"] is True and d["fallo_avisado"] == ""
    assert "asistente_visto" in config.Config.CONSERVAR and "fallo_avisado" in config.Config.CONSERVAR


def test_los_perfiles_salen_de_los_datos_y_equilibrado_es_lo_de_serie(app):
    ids = [p["id"] for p in A.PERFILES]
    assert ids == ["todas", "equilibrado", "sin_red"]
    for pf in A.PERFILES:
        vals = A.valores_perfil(pf)
        assert set(vals) == set(A.CLAVES_PERFIL), pf["id"]          # cada perfil de serie pone todas sus opciones, y todas valen
        assert pf["nombre"] and pf["descripcion"]
    eq = next(p for p in A.PERFILES if p["id"] == "equilibrado")
    assert all(config.POR_DEFECTO[k] == v for k, v in A.valores_perfil(eq).items())
    assert A.perfil_actual(app.cfg)["id"] == "equilibrado"


def test_aplicar_un_perfil_y_lo_que_viene_mal_no_entra(app):
    cfg = app.cfg
    todas = next(p for p in A.PERFILES if p["id"] == "todas")
    n = A.aplicar_perfil(cfg, todas)
    assert n > 5 and cfg["dificultad"] == "facil" and cfg["reflejos_solos"] and cfg["tiempo_extra"] == 150 and cfg["detalle_voz"] == "mucho"
    assert A.perfil_actual(cfg)["id"] == "todas"
    malo = {"id": "x", "nombre": "x", "dificultad": "imposible", "piloto_gps": "si", "velocidad_juego": 400, "invulnerable": True}
    assert A.valores_perfil(malo) == {"velocidad_juego": 100}         # la velocidad nunca sube; las asistencias de trampa no se tocan


def test_los_datos_cargan_y_un_mod_suma_un_perfil(app, tmp_path, monkeypatch):
    from juego import mundo
    d = mundo.cargar_datos(con_mods=False)
    assert d["accesibilidad"] and len(d["perfiles_ayudas"]) == 3
    assert A.velocidades() == [100, 90, 80, 70, 60] and A.tiempos_extra() == [100, 125, 150, 200, 300]
    assert set(A.AJ.lista("minijuegos_solos")) == {"marinero", "laboratorio", "pulsos"}
    # sin el archivo, las ayudas valen lo de serie: solo el perfil equilibrado
    A.configurar({})
    assert [p["id"] for p in A.PERFILES] == ["equilibrado"] and A.perfil_actual(app.cfg)
    A.configurar(d)
    otro = dict(d)
    otro["perfiles_ayudas"] = d["perfiles_ayudas"] + [{"id": "mio", "nombre": "El mío", "descripcion": "Prueba", "tiempo_extra": 200}]
    A.configurar(otro)
    assert [p["id"] for p in A.PERFILES][-1] == "mio"
    A.configurar(d)


def test_el_editor_tiene_sus_dos_secciones():
    from editor import esquema
    claves = [s[0] for s in esquema.SECCIONES]
    assert "accesibilidad" in claves and "perfiles_ayudas" in claves
    campos = {c["k"] for c in esquema.ESQUEMAS["perfil_ayudas"]["campos"]}
    assert {"id", "nombre", "descripcion", "dificultad", "reflejos_solos", "velocidad_juego", "tiempo_extra"} <= campos
    aj = {c["k"] for c in esquema.ESQUEMAS["ajuste_accesibilidad"]["campos"]}
    assert {"velocidades", "tiempos_extra", "minijuegos_solos", "reflejos_medio_pct", "frases_resuelto"} <= aj


def test_el_editor_abre_los_datos():
    from editor import modelo
    m = modelo.Mod()
    from juego import mundo
    base = mundo.cargar_datos(con_mods=False, traducir=False)
    assert base["perfiles_ayudas"][0]["id"] == "todas"
    assert "perfiles_ayudas" in m.secciones


# ====================================================================== el asistente
def test_el_asistente_entero_con_la_prueba_de_auriculares(robot):
    app = robot.app
    asistente.abrir(app, primera=True)
    assert app.cfg["asistente_visto"] is True
    assert "paso 1 de 6" in _cima(robot).titulo and "Unos pocos pasos" in robot.dicho()
    _elegir(robot, "Empezar")
    assert "paso 2 de 6" in _cima(robot).titulo
    _elegir(robot, "Cuánto explica")
    assert app.cfg["detalle_voz"] == "mucho"
    _elegir(robot, "Siguiente paso")
    m = _cima(robot)
    assert isinstance(m, asistente.MenuAuriculares) and "auriculares" in m.titulo
    antes = len(app.mez.canales)
    _elegir(robot, "Sonar por la izquierda")
    c = app.mez.canales[-1]
    assert len(app.mez.canales) == antes + 1 and c.nombre == "tono_auriculares" and c.xy[0] < 0 and c.cat == "interfaz"
    assert c.gl_obj > c.gr_obj                                          # se oye más por el oído izquierdo
    _elegir(robot, "Sonar detrás")
    assert app.mez.canales[-1].xy[1] < 0
    _elegir(robot, "Los cuatro seguidos")
    robot.frames(int(30 * 6))
    tonos = [x for x in app.mez.canales if x.nombre == "tono_auriculares"]
    assert {"Izquierda", "Derecha", "Delante", "Detrás"} <= set(robot.dicho().split(" | "))
    assert len(tonos) >= 2 or "Detrás" in robot.dicho()
    _elegir(robot, "Solo lo oigo por un oído")
    assert app.cfg["sonido_mono"] is True and app.mez.mono is True and "mono" in robot.dicho()
    _elegir(robot, "Delante y detrás")
    assert "envolvente" in robot.dicho()
    _elegir(robot, "Lo oigo todo bien")
    assert "paso 4 de 6" in _cima(robot).titulo
    m = _cima(robot)
    m.i = 0
    robot.tecla(pygame.K_LEFT)
    assert app.cfg["vol_maestro"] == pytest.approx(0.7)
    _elegir(robot, "Siguiente paso")
    assert "paso 5 de 6" in _cima(robot).titulo
    _elegir(robot, "A mi gusto")
    assert "paso 6 de 6" in _cima(robot).titulo and app.cfg["perfil_juego"] == "gusto"
    _elegir(robot, "Todas las ayudas")
    assert app.cfg["dificultad"] == "facil" and app.cfg["tiempo_extra"] == 150 and "Perfil Todas las ayudas puesto" in robot.dicho()
    assert "Control F1" in robot.dicho()
    assert len(app.pila) == 1 and isinstance(app.pila[0], Menu)        # de vuelta en el menú principal
    assert app.mez.oyente == (0.0, 0.0, 0.0)


def test_escape_sale_del_asistente_en_cualquier_paso(robot):
    app = robot.app
    asistente.abrir(app, primera=True)
    _elegir(robot, "Empezar")
    robot.tecla(pygame.K_ESCAPE)
    assert len(app.pila) == 1 and "Asistente cerrado" in robot.dicho()
    asistente.abrir(app)
    _elegir(robot, "Salir del asistente")
    assert len(app.pila) == 1


def test_solo_sale_la_primera_vez_y_nunca_a_quien_ya_jugaba(app, tmp_path, monkeypatch):
    assert asistente.debe_mostrarse(app) is False                      # en las pruebas, nunca solo
    monkeypatch.setattr(app, "pruebas", False)
    monkeypatch.setattr(app.cfg, "archivo", str(tmp_path / "config.json"))
    assert asistente.debe_mostrarse(app) is True
    abiertos = []
    monkeypatch.setattr(asistente, "abrir", lambda a, primera=False: abiertos.append(primera))
    app._primer_menu_hecho = False
    asistente.al_empezar(app)
    assert abiertos == [True]
    asistente.al_empezar(app)                                          # una vez por sesión
    assert abiertos == [True]
    app.cfg["asistente_visto"] = False
    (tmp_path / "config.json").write_text("{}", encoding="utf-8")     # ya había opciones: quien jugaba no lo ve
    assert asistente.debe_mostrarse(app) is False and app.cfg["asistente_visto"] is True


def test_en_opciones_al_principio(robot):
    app = robot.app
    menus_juego.opciones(app)
    textos = [o.texto for o in _cima(robot).opciones]
    assert textos[3].startswith("Decir en cada opción si es nueva o está cambiada")
    assert textos[4:9] == ["Opciones nuevas de esta versión: ninguna", "Asistente de configuración", "Aplicar un perfil de ayudas", "Lo que has cambiado",
                           "Exportar e importar tus opciones"]
    _elegir(robot, "Aplicar un perfil")
    _elegir(robot, "Sin red")
    _elegir(robot, "Sí, ponerlo")
    assert app.cfg["punteria"] == "manual" and app.cfg["conduccion"] == "libre" and "Perfil Sin red puesto" in robot.dicho()
    _elegir(robot, "Aplicar un perfil")
    assert any(o.texto == "Sin red, el que tienes ahora" for o in _cima(robot).opciones)


# ====================================================================== lo que has cambiado
def test_lo_que_has_cambiado_y_volver_a_la_de_serie(robot):
    app = robot.app
    app.cfg["confirmar_robo"] = "preguntar"                           # el conftest la quita para que la F no pregunte
    app.cfg["contrato_boda"] = "azar"                                 # y este, para que las bodas de las pruebas no lleven contrato al azar
    assert asistente.cambiadas(app) == []
    app.cfg["dificultad"] = "dificil"
    app.cfg["sonar"] = False
    app.cfg["velocidad_juego"] = 70
    app.cfg["teclas"] = {str(pygame.K_c): pygame.K_p}
    app.cfg["red_nombre"] = "Alguien"                                 # lo tuyo no es una preferencia: no sale
    lista = {k: (mio, serie) for k, mio, serie, _ in asistente.cambiadas(app)}
    assert set(lista) == {"dificultad", "sonar", "velocidad_juego", "teclas"}
    assert lista["dificultad"] == ("Dificultad: difícil", "Dificultad: normal")
    assert lista["velocidad_juego"][1].endswith("100 por ciento, la normal")
    assert app.cfg["dificultad"] == "dificil"                          # leer el de serie no lo cambia
    menus_juego.opciones(app)
    _elegir(robot, "Lo que has cambiado")
    assert "4 opciones" in _cima(robot).titulo
    _elegir(robot, "Dificultad")
    _elegir(robot, "Sí, la de serie")
    assert app.cfg["dificultad"] == "normal" and "3 opciones" in _cima(robot).titulo


def test_todas_las_opciones_de_la_lista_tienen_nombre(app):
    """Cada opción que se cambia en Opciones o tiene nombre en «Lo que has cambiado»: si no, no se podría devolver."""
    con_clave = {o.clave for _, o in asistente.recorrer(app)}
    assert {"dificultad", "voz_sapi", "vol_maestro", "sonido_mono", "velocidad_juego", "tiempo_extra", "reflejos_solos", "guardado_por_ranura"} <= con_clave
    assert len(con_clave) > 100
    from juego import config as C
    sin_nombre = [k for k in C.POR_DEFECTO if k not in con_clave and k not in asistente.NOMBRES_SUELTOS and k not in asistente.PRIVADAS]
    assert sin_nombre == []


# ====================================================================== exportar e importar
def test_exportar_e_importar_las_opciones(robot, tmp_path, monkeypatch):
    app = robot.app
    monkeypatch.setattr(asistente, "carpeta", lambda: str(tmp_path))
    app.cfg["dificultad"] = "facil"
    app.cfg["vol_maestro"] = 0.5
    app.cfg["servidores"] = [{"nombre": "x"}]
    app.cfg["red_nombre"] = "Alguien"
    ruta = asistente.exportar(app, "mias.json")
    d = json.loads(open(ruta, encoding="utf-8").read())
    assert d["opciones"]["dificultad"] == "facil" and d["opciones"]["vol_maestro"] == 0.5
    for privada in ("servidores", "red_nombre", "idioma", "red_ultima", "asistente_visto"):
        assert privada not in d["opciones"]
    app.cfg["dificultad"] = "dificil"
    app.cfg["vol_maestro"] = 0.8
    puestas, descartadas = asistente.importar(app.cfg, asistente.leer_archivo(ruta))
    assert app.cfg["dificultad"] == "facil" and app.cfg["vol_maestro"] == 0.5 and puestas == 2 and descartadas == 0
    puestas, descartadas = asistente.importar(app.cfg, {"dificultad": "imposible", "sonar": "sí", "no_existe": 1, "red_nombre": "otro", "punteria": "manual"})
    assert puestas == 1 and descartadas == 4 and app.cfg["red_nombre"] == "Alguien" and app.cfg["dificultad"] == "facil"
    # desde el menú: importar el archivo, después de preguntar
    app.cfg["dificultad"] = "normal"
    menus_juego.opciones(app)
    _elegir(robot, "Exportar e importar")
    _elegir(robot, "Importar opciones")
    _elegir(robot, "mias.json")
    _elegir(robot, "Sí, ponerlas")
    assert app.cfg["dificultad"] == "facil" and "Opciones importadas" in robot.dicho()
    _elegir(robot, "Exportar tus opciones")
    assert "mis_opciones" in robot.dicho() and len(os.listdir(tmp_path)) == 2
    (tmp_path / "roto.json").write_text("no es json", encoding="utf-8")
    assert asistente.leer_archivo(str(tmp_path / "roto.json")) is None


# ====================================================================== aprender las teclas
def test_aprender_las_teclas_a_pie_y_al_volante(robot):
    from juego.aprender_teclas import AprenderTeclas
    p = robot.nueva_partida()
    robot.tecla(pygame.K_F1, pygame.KMOD_CTRL)
    m = _cima(robot)
    assert isinstance(m, AprenderTeclas) and "a pie" in robot.dicho()
    x, y = p.j.x, p.j.y
    robot.tecla(pygame.K_c)
    assert "C: dónde estoy" in robot.dicho()
    robot.tecla(pygame.K_UP)
    robot.frames(10, mantener=(pygame.K_UP,))
    assert (p.j.x, p.j.y) == (x, y)                                     # no hace nada: ni camina
    assert "caminar" in robot.dicho()
    robot.tecla(pygame.K_t, pygame.KMOD_SHIFT)
    assert "Mayúsculas T: información táctica" in robot.dicho()
    robot.tecla(pygame.K_F12)
    assert "F12: pone una marca" in robot.dicho()
    robot.tecla(pygame.K_F11)
    assert "aquí no hace nada" in robot.dicho()
    robot.tecla(pygame.K_LSHIFT, pygame.KMOD_LSHIFT)
    assert "correr" in robot.dicho()
    t0 = p.t
    robot.frames(30)
    assert p.t == t0                                                   # el mundo espera
    robot.tecla(pygame.K_ESCAPE)
    assert _cima(robot) is p and "Fin del modo" in robot.dicho()
    # al volante
    v = next(iter(p.vehiculos)) if getattr(p, "vehiculos", None) else None
    if v is not None:
        p.j.veh = v
        robot.tecla(pygame.K_F1, pygame.KMOD_CTRL)
        assert "al volante" in robot.dicho()
        robot.tecla(pygame.K_SPACE)
        assert "Espacio:" in robot.dicho() and "freno" in robot.dicho().split(" | ")[-1]
        robot.tecla(pygame.K_F1, pygame.KMOD_CTRL)
        assert _cima(robot) is p
        p.j.veh = None


def test_aprender_las_teclas_con_las_teclas_cambiadas_y_desde_la_pausa(robot):
    from juego import teclado
    from juego.aprender_teclas import AprenderTeclas
    p = robot.nueva_partida()
    teclado.cambiar(robot.app.cfg, pygame.K_c, pygame.K_p)           # «dónde estoy» en la P
    robot.tecla(pygame.K_ESCAPE)
    _elegir(robot, "Aprender las teclas")
    assert isinstance(_cima(robot), AprenderTeclas) and robot.app.pila[-2] is p
    robot.tecla(pygame.K_p)
    ultimo = robot.dicho().split(" | ")[-1]
    assert ultimo.startswith("P (la has puesto en lugar de C): dónde estoy")
    robot.tecla(pygame.K_ESCAPE)
    robot.app.cfg["teclas"] = {}


# ====================================================================== la velocidad y el tiempo
def test_la_velocidad_del_juego_baja_el_ritmo_sin_trucos(robot):
    p = robot.nueva_partida()
    cfg = robot.app.cfg
    assert p.truco_tiempo(1.0) == 1.0
    cfg["velocidad_juego"] = 70
    assert p.truco_tiempo(1.0) == pytest.approx(0.7)
    t0 = p.j.stats["tiempo"]
    robot.frames(30)
    assert p.j.stats["tiempo"] - t0 == pytest.approx(0.7, abs=0.05)    # el tiempo del mundo va al 70 por ciento
    assert not (getattr(p.j, "trucos", None) or {}).get("activos")     # no es un truco: no marca la partida
    cfg["velocidad_juego"] = 250
    assert p.truco_tiempo(1.0) == 1.0                                  # nunca sube
    cfg["velocidad_juego"] = 70
    p.en_servidor = True
    assert p.truco_tiempo(1.0) == 1.0 and "servidor" in robot.dicho()
    p.en_servidor = False
    p._ritmo_avisado = None
    cfg["velocidad_juego"] = 100


def test_el_tiempo_de_mas_en_los_relojes(robot):
    p = robot.nueva_partida()
    cfg = robot.app.cfg
    assert A.reloj(p, 1.0) == 1.0
    cfg["tiempo_extra"] = 200
    assert A.reloj(p, 1.0) == pytest.approx(0.5)
    lejos = max(p.mundo.lugares.values(), key=lambda l: (l.x - p.j.x) ** 2 + (l.y - p.j.y) ** 2)
    p.trabajo = {"tipo": "pizza", "quedan": 1, "ganado": 0, "limite": 60.0, "lugar": lejos, "texto": ""}
    p.actualizar_trabajo(1.0)
    assert p.trabajo["limite"] == pytest.approx(59.5)                   # un segundo de juego gasta medio segundo del reloj
    p.trabajo = None
    p.en_servidor = True
    assert A.reloj(p, 1.0) == 1.0                                       # en un servidor, el reloj es el de todos
    p.en_servidor = False
    cfg["tiempo_extra"] = 100


def test_el_reloj_de_una_mision_con_tiempo_de_mas(robot):
    p = robot.nueva_partida()
    robot.app.cfg["tiempo_extra"] = 150
    m = next(m for m in p.datos["misiones"] if any(x.get("tipo") == "ir" for x in m.get("pasos", [])))
    p.iniciar_mision(m)
    robot.saltar_dialogos()
    ms = p.mision
    ms["paso"] = next(k for k, x in enumerate(m["pasos"]) if x.get("tipo") == "ir")
    ms["limite"] = 60.0
    p.actualizar_mision(1.5)
    assert ms["limite"] == pytest.approx(59.0)
    robot.app.cfg["tiempo_extra"] = 100


def test_las_opciones_de_combate_y_dificultad(robot):
    app = robot.app
    menus_juego.opciones(app)
    _elegir(robot, "Combate y dificultad")
    textos = [o.texto for o in _cima(robot).opciones]
    assert "Velocidad del juego: 100 por ciento, la normal" in textos
    i = textos.index("Velocidad del juego: 100 por ciento, la normal")
    assert textos[i + 1].startswith("Más tiempo en las pruebas") and textos[i + 2].startswith("Los minijuegos de reflejos se resuelven solos: no")
    m = _cima(robot)
    m.i = i
    robot.tecla(pygame.K_RIGHT)
    assert app.cfg["velocidad_juego"] == 90
    robot.tecla(pygame.K_LEFT)
    robot.tecla(pygame.K_LEFT)
    assert app.cfg["velocidad_juego"] == 60
    m.i = i + 1
    robot.tecla(pygame.K_RIGHT)
    assert app.cfg["tiempo_extra"] == 125
    m.i = i + 2
    robot.tecla(pygame.K_RETURN)
    assert app.cfg["reflejos_solos"] is True
    robot.tecla(pygame.K_F1)
    assert "Nunca cuando hay una apuesta" in robot.dicho()


# ====================================================================== los reflejos que se resuelven solos
def test_el_marinero_se_resuelve_solo(robot):
    from juego import faenas as F, trabajos_mundo as TM
    p = robot.nueva_partida()
    robot.app.cfg["reflejos_solos"] = True
    linea = next(x for x in TM.FERRIS if x["id"] == "tortuga")
    dinero = p.j.dinero
    t = F.TurnoMarinero(p, linea, "ida", semilla=5)
    robot.app.abrir(t)
    assert t.hecho and t.bien > 0 and t.mal > 0 and any(f in robot.dicho() for f in A.AJ.lista("frases_resuelto"))
    assert p.j.dinero > dinero and t not in robot.app.pila
    robot.app.cfg["reflejos_solos"] = False


def test_el_marinero_con_tiempo_de_mas(robot):
    from juego import faenas as F, trabajos_mundo as TM
    p = robot.nueva_partida()
    robot.app.cfg["tiempo_extra"] = 200
    t = F.TurnoMarinero(p, next(x for x in TM.FERRIS if x["id"] == "tortuga"), "ida", semilla=5)
    robot.app.abrir(t)
    for _ in range(200):
        robot.frames(1)
        if t.orden is not None:
            break
    assert t.orden is not None and t.orden_t == pytest.approx(TM.AJ("marinero_orden_s") * 2, abs=0.1)
    t.terminar("dejar")
    robot.app.cfg["tiempo_extra"] = 100


def test_el_pulso_sin_apuesta_se_resuelve_solo_y_con_apuesta_no(robot):
    from juego import ocio, ocio_juegos as oj
    p = robot.nueva_partida()
    robot.app.cfg["reflejos_solos"] = True
    rival = {"tipo": "persona", "nombre": "Rival", "habilidad": 50, "fuerza": 50}
    t = ocio.lanzar(p, {"juego": "pulsos", "rival": rival, "apuesta": 0})
    assert isinstance(t, oj.Pulsos) and t.acabado and t not in robot.app.pila and any(f in robot.dicho() for f in A.AJ.lista("frases_resuelto"))
    p.j.dinero = 1000
    t = ocio.lanzar(p, {"juego": "pulsos", "rival": rival, "apuesta": 50})
    assert isinstance(t, oj.Pulsos) and not t.acabado and robot.app.pila[-1] is t      # con apuesta, se juega
    t.abandonar()
    robot.app.cfg["reflejos_solos"] = False


def test_la_tanda_del_laboratorio_se_resuelve_sola(robot):
    from juego import laboratorio as L
    p = robot.nueva_partida()
    app, j = robot.app, p.j
    casa = next(l for l in p.mundo.lugares.values() if l.tipo == "casa" and l.id != "casa_abuela")
    j.propiedades.append(casa.id)
    j.laboratorios.append(casa.id)
    app.cfg["adultos"] = True
    app.aplicar_adultos()
    try:
        app.cfg["reflejos_solos"] = True
        j.material = 1
        ops = L.opciones_casa(p, casa, Menu, menus_juego.Opcion)
        ops[0].accion()
        fabricar = next(o for o in app.pila[-1].opciones if o.texto.startswith("Fabricar"))
        fabricar.accion()
        assert j.material == 0 and not isinstance(app.pila[-1], L.Coccion)
    finally:
        app.cfg["reflejos_solos"] = False
        app.cfg["adultos"] = False
        app.aplicar_adultos()


# ====================================================================== el informe de fallo
def _logs(tmp_path, monkeypatch):
    raiz = tmp_path / "logs"
    for n, fallo in (("2026-12-01_10-00-00_juego", False), ("2026-12-01_11-00-00_juego", True), ("2026-12-01_11-30-00_editor", False)):
        c = raiz / n
        c.mkdir(parents=True)
        (c / "sesion.log").write_text("[sesion] Empieza\n", encoding="utf-8")
        (c / "LEEME.txt").write_text("léeme\n", encoding="utf-8")
        if fallo:
            (c / "errores.log").write_text("10:00  a los 3.0 s  [juego] El juego se ha cerrado por un error inesperado\n", encoding="utf-8")
    monkeypatch.setattr(IF.registro, "carpeta_logs", lambda: str(raiz))
    monkeypatch.setattr(IF, "carpeta", lambda: str(tmp_path / "informes"))
    return raiz


def _contar(robot):
    """Desde la 1.8.9, lo primero es contar qué pasó."""
    _cima(robot).texto = "Entré en el garaje y se cerró"
    robot.tecla(pygame.K_RETURN)


def test_el_informe_comprime_la_sesion_y_no_envia_nada(robot, tmp_path, monkeypatch):
    raiz = _logs(tmp_path, monkeypatch)
    abiertas = []
    monkeypatch.setattr(IF.webbrowser, "open", lambda url: abiertas.append(url))
    assert IF.ultimo_fallo() == ("2026-12-01_11-00-00_juego", str(raiz / "2026-12-01_11-00-00_juego"))
    ruta = IF.preparar_y_decir(robot.app, str(raiz / "2026-12-01_11-00-00_juego"))
    assert os.path.isfile(ruta) and os.path.dirname(ruta) == str(tmp_path / "informes")
    with zipfile.ZipFile(ruta) as z:
        assert set(z.namelist()) == {"2026-12-01_11-00-00_juego/sesion.log", "2026-12-01_11-00-00_juego/LEEME.txt", "2026-12-01_11-00-00_juego/errores.log"}
    assert "informes_fallo" in robot.dicho() and "no se ha enviado nada" in robot.dicho()
    assert abiertas == []                                              # en las pruebas no abre el navegador
    url = IF.direccion_incidencia()
    assert url.startswith(IF.DONDE_ENVIAR + "/new?") and "title=" in url
    cuerpo = urllib.parse.parse_qs(urllib.parse.urlparse(IF.direccion_incidencia("informe.zip")).query)["body"][0]
    assert "informe.zip" in cuerpo and "adjuntar aquí" in cuerpo                 # dice qué archivo adjuntar y cómo (issue 152)


def test_tras_un_cierre_inesperado_lo_ofrece_una_vez(robot, tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch)
    app = robot.app
    IF.ofrecer_tras_fallo(app)
    m = _cima(robot)
    assert "se cerró por un error" in m.titulo and app.cfg["fallo_avisado"] == "2026-12-01_11-00-00_juego"
    _elegir(robot, "Sí, preparar")
    _contar(robot)
    assert os.listdir(tmp_path / "informes")
    _elegir(robot, "Terminar")
    assert len(app.pila) == 1
    IF.ofrecer_tras_fallo(app)
    assert len(app.pila) == 1                                          # por el mismo fallo, no vuelve a preguntar
    app.cfg["fallo_avisado"] = ""
    app.cfg["informe_tras_fallo"] = False
    IF.ofrecer_tras_fallo(app)
    assert len(app.pila) == 1                                          # con la opción apagada, nunca
    app.cfg["informe_tras_fallo"] = True


def test_sin_fallo_no_pregunta(robot, tmp_path, monkeypatch):
    raiz = _logs(tmp_path, monkeypatch)
    (raiz / "2026-12-01_12-00-00_juego").mkdir()                       # la última sesión acabó bien
    assert IF.ultimo_fallo() is None
    IF.ofrecer_tras_fallo(robot.app)
    assert len(robot.app.pila) == 1


def test_el_menu_del_registro_prepara_el_informe(robot, tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch)
    from juego import menus_registro
    menus_registro.opciones(robot.app)
    textos = [o.texto for o in _cima(robot).opciones]
    assert textos[0] == "Preparar un informe de fallo" and textos[1].startswith("Tras un cierre inesperado, ofrecer preparar el informe: sí")
    _elegir(robot, "Preparar un informe")
    opciones = [o.texto for o in _cima(robot).opciones]
    assert any("se cerró por un fallo" in t for t in opciones) and any("del editor de mods" in t for t in opciones)
    _elegir(robot, "Sesión del 2026-12-01 a las 11:00:00, se cerró")
    _contar(robot)
    assert os.listdir(tmp_path / "informes")


# ====================================================================== sonidos, partidas antiguas y servidor
def test_los_sonidos_nuevos_en_todos_los_packs():
    from juego import catalogo_sonidos as cat
    nuevos = {"tono_auriculares", "aprender_teclas", "informe_fallo"}
    S = sintesis.generar()
    assert nuevos <= set(S) and sintesis.VERSION_CACHE >= 47 and len(S) == SONIDOS
    for s in nuevos:
        assert cat.nombre(s) != s and cat.describir(s)
    assert cat.es_orientacion("tono_auriculares")
    for pack in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
        archivos = set(sintesis.archivos_de(os.path.join(rutas.PACKS, pack)))
        assert nuevos <= archivos and len(archivos) == SONIDOS, pack
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack")
    assert nuevos <= set(sintesis.archivos_de(genny)) and len(sintesis.archivos_de(genny)) == SONIDOS


def test_una_configuracion_antigua_sin_las_opciones_nuevas(tmp_path):
    ruta = tmp_path / "config.json"
    ruta.write_text(json.dumps({"dificultad": "facil", "velocidad_juego": "rapido"}), encoding="utf-8")
    c = config.Config(str(ruta))
    assert c["dificultad"] == "facil" and c["velocidad_juego"] == 100 and c["asistente_visto"] is False


def test_una_partida_guardada_carga_igual(robot):
    p = robot.nueva_partida()
    menus_juego.escribir_ranura(p, 1)
    robot.app.volver_al_menu()
    menus_juego.cargar(robot.app, 1)
    assert robot.app.partida is not None and robot.app.partida.truco_tiempo(1.0) == 1.0


def test_la_huella_del_servidor_no_cambia():
    with open(os.path.join(rutas.base(), "servidor", "mundo.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert "1d0b33876ae40ff3" in json.dumps(d)[:2000] or d.get("huella", "1d0b33876ae40ff3") == "1d0b33876ae40ff3"
