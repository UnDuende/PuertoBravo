"""Issue 119: un archivo del jugador dañado no se trata como si no existiera. No se escribe encima en silencio, no se
destruye su copia buena, se registra y el jugador recibe un aviso."""
import os
import shutil

from juego import menus_partidas as MJ, menus_partidas, rutas


def _limpio():
    shutil.rmtree(rutas.data(menus_partidas.CARPETA), ignore_errors=True)


def _danar(ruta):
    with open(ruta, "wb") as f:
        f.write(b"{esto no es una partida")


def test_una_ranura_danada_no_cuenta_como_libre_ni_destruye_su_copia_anterior(robot):
    _limpio()
    app = robot.app
    app.cfg["guardado_por_ranura"] = True
    a = robot.nueva_partida()
    a.j.dinero = 111
    assert MJ.escribir_ranura(a, "1")
    a.j.dinero = 112
    assert MJ.escribir_ranura(a, "1")                    # la 111 queda como copia anterior
    ruta = MJ._archivo("1")
    _danar(ruta)
    danado = open(ruta, "rb").read()
    assert MJ.estado_ranura("1")[0] == MJ.DANADA and not MJ.ranura_libre("1")
    # otra partida guarda sola: no elige la ranura dañada, y la copia anterior buena sigue ahí
    app.volver_al_menu()
    b = robot.nueva_partida()
    b.j.dinero = 222
    MJ.autoguardar(b)
    assert b.ranura == "2"
    assert open(ruta, "rb").read() == danado
    assert MJ.leer_ranura("1", anterior=True)["jugador"]["dinero"] == 111
    # en el menú se ve dañada, y al intentar cargarla se dice que su copia anterior sí se puede cargar
    assert "dañada" in MJ.texto_ranura("1")
    assert not MJ.cargar(app, "1")
    assert "dañada" in robot.dicho() and "copia anterior" in robot.dicho()
    assert MJ.cargar(app, "1", anterior=True) and app.partida.j.dinero == 111


def test_guardar_a_mano_encima_de_una_ranura_danada_guarda_el_archivo_aparte(robot):
    _limpio()
    a = robot.nueva_partida()
    a.j.dinero = 300
    assert MJ.escribir_ranura(a, "4")
    a.j.dinero = 301
    assert MJ.escribir_ranura(a, "4")
    ruta = MJ._archivo("4")
    _danar(ruta)
    a.j.dinero = 302
    assert MJ.escribir_ranura(a, "4")
    assert os.path.exists(ruta + ".danada")                               # el dañado no se pierde
    assert MJ.leer_ranura("4", anterior=True)["jugador"]["dinero"] == 300   # la copia buena no se cambia por el dañado
    assert MJ.leer_ranura("4")["jugador"]["dinero"] == 302


def test_un_archivo_de_opciones_danado_se_aparta_y_se_avisa(tmp_path):
    from juego.config import Config
    ruta = tmp_path / "config.json"
    ruta.write_bytes(b'{"vol_maestro": 0.3, ')                           # cortado a medias
    cfg = Config(str(ruta))
    assert cfg.aviso and "dañado" in cfg.aviso and "config.bad" in cfg.aviso
    assert (tmp_path / "config.bad").read_bytes() == b'{"vol_maestro": 0.3, '
    assert cfg.guardar()                                                  # al salir se guarda, pero lo dañado sigue aparte
    assert (tmp_path / "config.bad").read_bytes() == b'{"vol_maestro": 0.3, '
    # sin archivo, o con uno bueno, no hay aviso
    assert Config(str(tmp_path / "otro.json")).aviso is None
    assert Config(str(ruta)).aviso is None and not (tmp_path / "otro.bad").exists()


# ---------------------------------------------------------------- el instalador (B7a, B7b, B7c), ejecutado de verdad
def _bloquear(ruta):
    import ctypes
    k = ctypes.windll.kernel32
    k.CreateFileW.restype = ctypes.c_void_p
    k.CloseHandle.argtypes = [ctypes.c_void_p]
    asa = k.CreateFileW(str(ruta), 0x80000000, 0, None, 3, 0, None)        # abierto sin compartir: nadie más lo puede leer
    assert asa not in (None, ctypes.c_void_p(-1).value)
    return lambda: k.CloseHandle(asa)


def test_si_la_copia_de_seguridad_falla_el_instalador_no_sigue(tmp_path):
    from juego import actualizador as A
    from pruebas.test_171_actualizar_servidor import _correr_instalador, _juego_con_servidor, _leer, _sin_programas_del_juego
    _sin_programas_del_juego()
    programa, nueva = _juego_con_servidor(tmp_path)
    soltar = _bloquear(programa / "EditorMods.exe")
    try:
        _correr_instalador(A.escribir_instalador(str(nueva), str(programa), pid=999999, version="99.0.0"))
    finally:
        soltar()
    r = A.leer_registro_instalador(A.ruta_registro_instalador(str(programa)))
    texto = open(A.ruta_registro_instalador(str(programa)), encoding="utf-8", errors="replace").read()
    assert r["bien"] is False and r["paso"] == "copia_seguridad" and r["motivo"] == "copia_seguridad", texto
    assert "PASO copiar_nueva" not in texto and "RESULTADO restaurar" not in texto
    for ruta, contenido in {"PuertoBravo.exe": b"viejo", "lib/juego/app.pyc": b"v1", "data/datos/ciudad.pbd": b"datos v1"}.items():
        assert _leer(programa, ruta) == contenido, ruta                    # no se ha cambiado nada
    assert "No se ha cambiado nada" in A.motivo_del_fallo(A.ruta_registro_instalador(str(programa)))


def test_si_la_instalacion_falla_no_queda_en_lib_nada_de_la_version_nueva(tmp_path):
    from juego import actualizador as A
    from pruebas.test_171_actualizar_servidor import _arbol, _correr_instalador, _juego_con_servidor, _leer, _sin_programas_del_juego
    _sin_programas_del_juego()
    programa, nueva = _juego_con_servidor(tmp_path)
    _arbol(nueva, {"lib/juego/solo_nueva.pyc": b"nuevo", "data/datos/solo_nueva.pbd": b"nuevo"})
    soltar = _bloquear(nueva / "EditorMods.exe")                           # la copia de la versión nueva falla a medias
    try:
        _correr_instalador(A.escribir_instalador(str(nueva), str(programa), pid=999999, version="99.0.0"))
    finally:
        soltar()
    r = A.leer_registro_instalador(A.ruta_registro_instalador(str(programa)))
    assert r["bien"] is False and r["paso"] == "copiar_nueva"
    assert _leer(programa, "lib/juego/app.pyc") == b"v1" and _leer(programa, "PuertoBravo.exe") == b"viejo"
    assert not (programa / "lib" / "juego" / "solo_nueva.pyc").exists()
    assert not (programa / "data" / "datos" / "solo_nueva.pbd").exists()


def test_el_instalador_no_pisa_los_mods_de_serie_que_has_cambiado_o_desactivado(tmp_path):
    from juego import actualizador as A
    from pruebas.test_171_actualizar_servidor import _arbol, _correr_instalador, _juego_con_servidor, _leer, _sin_programas_del_juego
    _sin_programas_del_juego()
    programa, nueva = _juego_con_servidor(tmp_path)
    # lo que trajo la versión instalada, tal cual
    _arbol(programa, {"data/mods/tal_cual.json": b"serie v1", "data/mods/cambiado.json": b"serie v1", "data/mods/apagado.json.desactivado": b"serie v1"})
    assert A.anotar_mods_de_serie(str(programa)) and not A.anotar_mods_de_serie(str(programa))      # solo la primera vez
    _arbol(programa, {"data/mods/cambiado.json": b"mi version"})            # el jugador cambia uno
    _arbol(nueva, {"data/mods/tal_cual.json": b"serie v2", "data/mods/cambiado.json": b"serie v2", "data/mods/apagado.json": b"serie v2",
                   "data/mods/estreno.json": b"serie v2"})
    _correr_instalador(A.escribir_instalador(str(nueva), str(programa), pid=999999, version="99.0.0"))
    r = A.leer_registro_instalador(A.ruta_registro_instalador(str(programa)))
    assert r["bien"] is True, open(A.ruta_registro_instalador(str(programa)), encoding="utf-8", errors="replace").read()
    assert _leer(programa, "data/mods/tal_cual.json") == b"serie v2"         # el de serie sin tocar se pone al día
    assert _leer(programa, "data/mods/estreno.json") == b"serie v2"          # el nuevo llega
    assert _leer(programa, "data/mods/cambiado.json") == b"mi version"       # el cambiado no se pisa
    assert not (programa / "data" / "mods" / "apagado.json").exists()        # el desactivado no vuelve a activarse
    assert _leer(programa, "data/mods/apagado.json.desactivado") == b"serie v1"
    assert _leer(programa, "data/mods/mio.pbm") == b"mi mod"
    import json
    huellas = json.loads(_leer(programa, "data/" + A.REGISTRO_MODS))
    assert huellas["tal_cual.json"] == A._huella(str(programa / "data" / "mods" / "tal_cual.json"))
    assert huellas.get("cambiado.json") != A._huella(str(programa / "data" / "mods" / "cambiado.json"))
    assert not os.path.exists(os.path.join(os.path.dirname(str(nueva)), A.REGISTRO_MODS))   # y no se queda en la carpeta de trabajo
