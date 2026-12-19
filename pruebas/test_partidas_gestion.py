"""La gestión de las partidas guardadas (foro): cada ranura con lo que hay en ella, y sobre cada una cargar, guardar encima
con confirmación, ponerle una nota, copiarla a una ranura libre, exportarla y borrarla; guardar con todas las ranuras
ocupadas; importar un archivo exportado, y que un archivo dañado, de una versión más nueva o malicioso se rechace.
Jugado como una persona: Intro en los menús, la primera respuesta de cada confirmación es no."""
import json
import os
import shutil

import pygame
import pytest

from juego import cifrado, config, menus_juego as MJ, menus_partidas as MP, partidas_exportar as PE, rutas
from juego.menus import EntradaTexto, Menu
from juego.partida import FORMATO
from ayudas import elegir, texto
from ayudas.menus import cambiar_opcion


@pytest.fixture(autouse=True)
def _limpio():
    shutil.rmtree(rutas.data(MP.CARPETA), ignore_errors=True)
    shutil.rmtree(rutas.data(PE.CARPETA_JUEGO), ignore_errors=True)
    yield
    MP.NUMERADAS[:] = [str(n) for n in range(1, 11)]
    MP.RANURAS[:] = ["auto", "rapido"] + MP.NUMERADAS


def _cima(robot):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), (m, robot.dicho()[-300:])
    return m


def _textos(robot):
    return [texto(o) for o in _cima(robot).opciones]


def _guardada(robot, ranura, dinero, nombre="Lola"):
    """Una partida de otro personaje en una ranura: su propia identidad."""
    p = _nueva(robot)
    p.j.dinero, p.j.nombre = dinero, nombre
    p.id_partida = None
    assert MP.escribir_ranura(p, ranura)
    return MP.leer_ranura(ranura)["id_partida"]


def _llenar(robot):
    """Todas las ranuras con partidas de otros personajes, cada una con su identidad y su dinero."""
    _guardada(robot, "1", 101)
    base = MP.leer_ranura("1")
    for r in MP.NUMERADAS[1:]:
        d = json.loads(json.dumps(base))
        d["id_partida"], d["ranura"] = "%016x" % (1000 + int(r)), r
        d["jugador"]["dinero"] = 100 + int(r)
        cifrado.escribir_json(MP._archivo(r), d)
    return {r: MP.leer_ranura(r)["id_partida"] for r in MP.NUMERADAS}


def _al_menu(app):
    app.volver_al_menu()


def _nueva(robot):
    if robot.app.partida is not None:
        robot.app.volver_al_menu()
    return robot.nueva_partida()


def _exportado(robot, dinero=4321):
    robot.app.cfg["exportar_donde"] = "juego"
    _guardada(robot, "1", dinero)
    ruta = PE.exportar(MP.leer_ranura("1"), PE.carpeta(robot.app.cfg))
    assert os.path.dirname(ruta) == rutas.data(PE.CARPETA_JUEGO) and ruta.endswith(".pbpartida")
    return ruta


# ====================================================================== lo que dice cada ranura
def test_la_ranura_dice_quien_donde_dia_dinero_misiones_tiempo_y_fecha(robot):
    p = _nueva(robot)
    p.j.nombre, p.j.apellido, p.j.dinero, p.j.banco = "Lola", "Brava", 3400, 500
    p.completadas = ["m01", "m02"]
    p.j.stats["tiempo"] = 2 * 3600 + 10 * 60 + 5
    assert MP.escribir_ranura(p, "2")
    t = MP.texto_ranura("2")
    for trozo in ("Ranura 2: Lola Brava", "día ", "3400 euros encima y 500 euros en el banco", "2 misiones hechas",
                  p.mundo.nombre, "Jugadas 2 horas y 10 minutos", "Guardada el "):
        assert trozo in t, (trozo, t)
    assert MP.jugado_txt(59) == "Jugada menos de un minuto" and MP.jugado_txt(3600 + 60) == "Jugada 1 hora y 1 minuto"


# ====================================================================== guardar con todas las ranuras ocupadas
def test_con_todas_las_ranuras_llenas_se_dice_y_se_guarda_encima_tras_confirmar(robot):
    app = robot.app
    ids = _llenar(robot)
    p = _nueva(robot)
    p.j.dinero = 999
    MJ.menu_guardar(p)
    assert "Todas las ranuras están ocupadas" in robot.dicho()
    assert _textos(robot)[-2] == "Borrar una partida guardada"
    lista = elegir(robot, "Ranura 3")
    sub = _cima(robot)
    assert sub is not lista and sub.titulo.startswith("Ranura 3: Lola")
    assert _textos(robot)[:5] == ["Guardar aquí tu partida", "Ponerle un nombre o una nota", "Copiar a una ranura libre",
                                  "Exportar a un archivo", "Borrar esta partida"]
    elegir(robot, "Guardar aquí tu partida")
    conf = _cima(robot)
    assert conf.i == 0 and texto(conf.opciones[0]).startswith("No") and "copia anterior" in conf.titulo
    robot.tecla(pygame.K_RETURN)                                     # Intro sin moverse: no se guarda
    assert _cima(robot) is sub and MP.leer_ranura("3")["id_partida"] == ids["3"]
    elegir(robot, "Guardar aquí tu partida")
    elegir(robot, "Sí, guardar encima")
    assert app.pila[-1] is p and "Partida guardada en la ranura 3" in robot.dicho()
    d = MP.leer_ranura("3")
    assert d["jugador"]["dinero"] == 999 and d["id_partida"] == p.id_partida and p.ranura == "3"
    assert MP.leer_ranura("3", anterior=True)["id_partida"] == ids["3"]          # la de antes, como copia anterior
    # en la suya ya no pregunta (con la opción de serie); con «siempre», sí
    p.j.dinero = 1000
    MJ.menu_guardar(p)
    elegir(robot, "Ranura 3, la de esta partida")
    elegir(robot, "Guardar aquí tu partida")
    assert app.pila[-1] is p and MP.leer_ranura("3")["jugador"]["dinero"] == 1000
    app.cfg["guardar_confirmar"] = "siempre"
    MJ.menu_guardar(p)
    elegir(robot, "Ranura 3")
    elegir(robot, "Guardar aquí tu partida")
    assert _cima(robot).titulo.startswith("¿Guardar encima de")
    app.cfg["guardar_confirmar"] = "otra"


def test_una_ranura_libre_guarda_al_momento(robot):
    p = _nueva(robot)
    MJ.menu_guardar(p)
    assert "Todas las ranuras" not in robot.dicho()
    elegir(robot, "Ranura 1: vacía")
    assert robot.app.pila[-1] is p and MP.leer_ranura("1") is not None


# ====================================================================== cargar, nota, copiar y borrar desde cada ranura
def test_desde_cargar_cada_partida_se_carga_se_nombra_se_copia_y_se_borra(robot):
    app = robot.app
    ida = _guardada(robot, "1", 777)
    ruta = MP._ruta_buena("1")
    os.utime(ruta, (1_700_000_000, 1_700_000_000))
    _al_menu(app)
    MJ.menu_cargar(app)
    cargar = _cima(robot)
    assert cargar.titulo == "Cargar partida" and "1 de 10 ranuras ocupadas" in robot.dicho()
    assert "Importar una partida desde un archivo" in _textos(robot)
    elegir(robot, "Ranura 1")
    assert _textos(robot)[:5] == ["Cargar esta partida", "Ponerle un nombre o una nota", "Copiar a una ranura libre",
                                  "Exportar a un archivo", "Borrar esta partida"]
    # la nota: se escribe, se guarda en la partida y la ranura la dice primero, sin cambiar la fecha del archivo
    elegir(robot, "Ponerle un nombre")
    e = app.pila[-1]
    assert isinstance(e, EntradaTexto)
    e.texto_tecleado("La buena")
    robot.tecla(pygame.K_RETURN)
    assert "Nota puesta: La buena" in robot.dicho()
    assert MP.leer_ranura("1")["jugador"]["pg_nota"] == "La buena" and os.path.getmtime(ruta) == 1_700_000_000
    assert MP.texto_ranura("1").startswith("Ranura 1: «La buena». Lola")
    # copiar: otra partida, en la primera libre, con la misma nota y su propia identidad
    elegir(robot, "Copiar a una ranura libre")
    copia = MP.leer_ranura("2")
    assert "Copiada en la ranura 2" in robot.dicho()
    assert copia["jugador"]["dinero"] == 777 and copia["jugador"]["pg_nota"] == "La buena" and copia["id_partida"] != ida and copia["ranura"] == "2"
    # borrar: No primero
    elegir(robot, "Borrar esta partida")
    conf = _cima(robot)
    assert conf.i == 0 and texto(conf.opciones[0]).startswith("No") and "No se puede deshacer" in conf.titulo
    robot.tecla(pygame.K_RETURN)
    assert MP.leer_ranura("1") is not None
    elegir(robot, "Borrar esta partida")
    elegir(robot, "Sí, borrarla")
    assert MP.archivos_de("1") == [] and _cima(robot) is cargar and "Partida borrada" in robot.dicho()
    # cargar la copia
    elegir(robot, "Ranura 2")
    elegir(robot, "Cargar esta partida")
    assert app.partida is not None and app.partida.j.dinero == 777 and app.partida.ranura == "2"
    assert app.partida.j.ficha_partida.nota == "La buena"


def test_la_copia_anterior_se_ve_como_tal_y_se_borra_sin_tocar_la_ranura(robot):
    app = robot.app
    p = _nueva(robot)
    p.j.dinero = 10
    assert MP.escribir_ranura(p, "4")
    p.j.dinero = 20
    assert MP.escribir_ranura(p, "4")
    MJ.menu_cargar(app)
    elegir(robot, "Copia anterior de la ranura 4")
    assert "Cargar esta partida" in _textos(robot) and "Borrar solo esta copia anterior" in _textos(robot)
    assert "Borrar esta partida" not in _textos(robot)
    elegir(robot, "Borrar solo esta copia anterior")
    assert "La partida de la ranura no se toca" in _cima(robot).titulo
    elegir(robot, "Sí, borrarla")
    assert MP.leer_ranura("4", anterior=True) is None and MP.leer_ranura("4")["jugador"]["dinero"] == 20
    assert "Copia anterior borrada" in robot.dicho()


# ====================================================================== exportar e importar
def test_exportar_e_importar_una_partida_por_los_menus(robot):
    app = robot.app
    app.cfg["exportar_donde"] = "juego"
    ida = _guardada(robot, "1", 4321)
    _al_menu(app)
    MJ.menu_cargar(app)
    elegir(robot, "Ranura 1")
    elegir(robot, "Exportar a un archivo")
    assert "Partida exportada a la carpeta data del juego" in robot.dicho()
    archivos = PE.archivos(app.cfg)
    assert len(archivos) == 1 and "Lola" in os.path.basename(archivos[0])
    with open(archivos[0], encoding="utf-8") as f:
        sobre = json.load(f)
    assert sobre["formato"] == PE.FORMATO_ID and sobre["version_juego"] and "opciones_juego" in sobre["partida"]
    # se borra la ranura y se importa el archivo
    MP.borrar_ranura("1")
    _al_menu(app)
    MJ.menu_cargar(app)
    elegir(robot, "Importar una partida")
    elegir(robot, "Puerto Bravo - Lola")
    assert _cima(robot).titulo.startswith("Importar Lola") and "Exportada con la versión" in _cima(robot).titulo
    elegir(robot, "Importar a la ranura 1, la primera libre")
    d = MP.leer_ranura("1")
    assert d["jugador"]["dinero"] == 4321 and d["id_partida"] != ida and d["ranura"] == "1"
    assert "Partida importada en la ranura 1" in robot.dicho() and _cima(robot).titulo == "Cargar partida"
    assert MP.cargar(app, "1") and app.partida.j.dinero == 4321


def test_importar_en_lugar_de_otra_partida_pide_confirmacion(robot):
    app = robot.app
    ruta = _exportado(robot, 555)
    _llenar(robot)
    _guardada(robot, "5", 1, nombre="Otra")
    _al_menu(app)
    MP.menu_importar(app)
    elegir(robot, os.path.basename(ruta)[:-len(PE.EXT)])
    assert "No queda ninguna ranura libre" in robot.dicho()
    elegir(robot, "Importar en lugar de otra partida")
    elegir(robot, "Ranura 5")
    conf = _cima(robot)
    assert conf.i == 0 and texto(conf.opciones[0]).startswith("No")
    robot.tecla(pygame.K_RETURN)
    assert MP.leer_ranura("5")["jugador"]["dinero"] == 1
    elegir(robot, "Ranura 5")
    elegir(robot, "Sí, poner la importada")
    assert MP.leer_ranura("5")["jugador"]["dinero"] == 555 and MP.leer_ranura("5", anterior=True)["jugador"]["dinero"] == 1


def _reescribir(ruta, cambiar):
    with open(ruta, encoding="utf-8") as f:
        sobre = json.load(f)
    cambiar(sobre)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(sobre, f)


@pytest.mark.parametrize("caso, motivo", [
    ("suma", "dañado"),
    ("dinero_texto", "no son lo que deben"),
    ("formato_nuevo", "versión más nueva"),
    ("partida_nueva", "versión más nueva"),
    ("otro_formato", "no es una partida exportada"),
    ("lista", "no es una partida exportada"),
    ("codigo", "dañado o no es una partida"),
    ("binario", "dañado o no es una partida"),
])
def test_un_archivo_danado_nuevo_o_malicioso_se_rechaza(robot, caso, motivo):
    ruta = _exportado(robot)
    if caso == "suma":
        _reescribir(ruta, lambda s: s["partida"]["jugador"].__setitem__("dinero", 99999999))     # retocado a mano: la suma no cuadra
    elif caso == "dinero_texto":
        def f(s):
            s["partida"]["jugador"]["dinero"] = "mucho"
            s["suma"] = PE.suma(s["partida"])
        _reescribir(ruta, f)
    elif caso == "formato_nuevo":
        _reescribir(ruta, lambda s: s.__setitem__("version_formato", PE.VERSION_FORMATO + 1))
    elif caso == "partida_nueva":
        def f(s):
            s["partida"]["version"] = FORMATO + 1
            s["suma"] = PE.suma(s["partida"])
        _reescribir(ruta, f)
    elif caso == "otro_formato":
        _reescribir(ruta, lambda s: s.__setitem__("formato", "otra-cosa"))
    elif caso == "lista":
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump([1, 2, 3], f)
    elif caso == "codigo":
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("__import__('os').remove(r'%s')" % MP._ruta_buena("1"))      # si se evaluara, borraría la ranura 1
    else:
        with open(ruta, "wb") as f:
            f.write(b"\x80\x04\x95" + os.urandom(200))                           # parece un pickle: no se deserializa
    with pytest.raises(PE.Rechazo, match=motivo):
        PE.leer(ruta)
    # por el menú: se dice, suena el error y no se escribe nada
    antes = sorted(os.listdir(rutas.data(MP.CARPETA)))
    _al_menu(robot.app)
    MP.menu_importar(robot.app)
    elegir(robot, os.path.basename(ruta)[:-len(PE.EXT)])
    assert "No se puede importar" in robot.dicho() and motivo in robot.dicho()
    assert sorted(os.listdir(rutas.data(MP.CARPETA))) == antes and MP.leer_ranura("1") is not None


def test_tamano_maximo_descomprimido_y_lo_que_no_se_lista(robot, monkeypatch):
    ruta = _exportado(robot)
    with open(ruta, "r+b") as f:                                     # más grande que el tope: ni se lee
        f.truncate(PE.TAMANO_MAX + 10)
    with pytest.raises(PE.Rechazo, match="demasiado grande"):
        PE.leer(ruta)
    os.remove(ruta)
    # protegido, pero que descomprimido pasa del tope (una bomba de compresión)
    d = MP.leer_ranura("1")
    monkeypatch.setattr(cifrado, "COMPILADO", True)
    ruta = PE.exportar(d, PE.carpeta(robot.app.cfg))
    assert cifrado.esta_cifrado(ruta)                                # en el juego compilado, el archivo va protegido
    assert PE.leer(ruta)[0]["jugador"]["dinero"] == 4321
    monkeypatch.setattr(PE, "DESCOMPRIMIDO_MAX", 1000)
    with pytest.raises(PE.Rechazo, match="demasiado grande o está dañado"):
        PE.leer(ruta)
    monkeypatch.setattr(PE, "DESCOMPRIMIDO_MAX", 64 * 1024 * 1024)
    # en el juego compilado, un archivo legible (sin proteger) no se importa
    legible = os.path.join(os.path.dirname(ruta), "legible.pbpartida")
    cifrado.escribir_json(legible, {"formato": PE.FORMATO_ID}, cifrado=False)
    with pytest.raises(PE.Rechazo, match="no está protegido"):
        PE.leer(legible)
    # ni subcarpetas ni otras extensiones
    os.makedirs(os.path.join(os.path.dirname(ruta), "sub.pbpartida"))
    with open(os.path.join(os.path.dirname(ruta), "nota.txt"), "w") as f:
        f.write("x")
    assert sorted(os.path.basename(x) for x in PE.archivos(robot.app.cfg)) == sorted(["legible.pbpartida", os.path.basename(ruta)])


def test_el_nombre_del_archivo_exportado_lo_hace_el_juego(robot):
    d = {"jugador": {"nombre": "..\\..\\Windows", "apellido": "a/b:c*?"}, "version": FORMATO}
    nombre = PE.nombre_archivo(d)
    assert os.path.basename(nombre) == nombre and not any(c in nombre for c in '\\/:*?"<>|') and nombre.endswith(PE.EXT)


# ====================================================================== las opciones
def test_las_opciones_de_las_ranuras(robot):
    app = robot.app
    assert config.POR_DEFECTO["ranuras_partidas"] == "10" and config.OPCIONES["ranuras_partidas"] == ["10", "20", "30", "50"]
    assert config.POR_DEFECTO["guardar_confirmar"] == "otra" and config.POR_DEFECTO["exportar_donde"] == "documentos"
    _nueva(robot)
    for clave, trozo in (("ranuras_partidas", "nunca se pierde nada"), ("guardar_confirmar", "primera respuesta"),
                         ("exportar_donde", "Documentos")):
        c = cambiar_opcion(robot, clave)
        assert c.seccion == "Partidas guardadas" and trozo in c.ayuda, (clave, c.seccion)
    # con 20 ranuras salen 20; al volver a 10 con una partida en la 15, llega hasta la 15
    app.cfg["ranuras_partidas"] = "20"
    p = app.partida
    MJ.menu_guardar(p)
    assert sum(1 for t in _textos(robot) if t.startswith("Ranura ")) == 20
    app.cerrar(app.pila[-1])
    _guardada(robot, "15", 15)
    app.cfg["ranuras_partidas"] = "10"
    MJ.menu_cargar(app)
    assert sum(1 for t in _textos(robot) if t.startswith("Ranura ")) == 15 and "1 de 15 ranuras ocupadas" in robot.dicho()
