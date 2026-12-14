"""Propiedad y cancelación de la comprobación de voces, sin cargar el motor nativo."""
import subprocess
import threading
import time
import types

import pytest

from juego import vozgen as V


def esperar(condicion, segundos=2):
    fin = time.monotonic() + segundos
    while not condicion():
        assert time.monotonic() < fin, "No llegó el punto de sincronización"
        time.sleep(.005)


@pytest.fixture
def motor(monkeypatch, tmp_path):
    carpeta = tmp_path / "motor"
    carpeta.mkdir()
    for nombre in V.ARCHIVOS_MOTOR:
        (carpeta / nombre).write_bytes(b"{}")
    monkeypatch.setattr(V, "_estado", {"ok": None, "motivo": ""})
    monkeypatch.setattr(V, "_prueba", {"hilo": None, "proc": None, "al_saber": []})
    monkeypatch.setattr(V, "carpeta_motor", lambda: str(carpeta))
    monkeypatch.setattr(V, "capacidades", lambda: dict.fromkeys(V.NECESARIAS, True))
    monkeypatch.setattr(V, "idioma", lambda: "es")
    monkeypatch.setattr(V, "leer_recuerdo", lambda: None)
    recuerdos = []
    monkeypatch.setattr(V, "guardar_recuerdo", lambda *a, **k: recuerdos.append((a, k)))
    yield recuerdos
    V.parar_prueba()


class Proceso:
    def __init__(self):
        self.fin = threading.Event()
        self.matado = False
        self.esperado = False
        self.returncode = None

    def poll(self):
        return self.returncode

    def kill(self):
        self.matado = True
        self.returncode = -1
        self.fin.set()

    def wait(self, timeout=None):
        self.esperado = True
        if not self.fin.wait(timeout):
            raise subprocess.TimeoutExpired("proceso simulado", timeout)
        return self.returncode


def test_dos_consultas_simultaneas_solo_lanzan_una_prueba(motor, monkeypatch):
    entrada = threading.Barrier(2)
    soltar = threading.Event()
    hilos = []
    original = V.hilo_con_pila

    def recuerdo():
        entrada.wait(3)
        return None

    def iniciar(*a, **k):
        h = original(*a, **k)
        hilos.append(h)
        return h

    monkeypatch.setattr(V, "leer_recuerdo", recuerdo)
    monkeypatch.setattr(V, "hilo_con_pila", iniciar)
    ejecuta = lambda o, t: (soltar.wait(5), 0)[1]
    consultas = [threading.Thread(target=lambda: V.disponible(ejecutar=ejecuta)) for _ in range(2)]
    try:
        for h in consultas:
            h.start()
        for h in consultas:
            h.join(4)
        assert not any(h.is_alive() for h in consultas)
    finally:
        soltar.set()
        for h in hilos:
            h.join(3)
    assert len(hilos) == 1
    assert len(motor) == 1 and V.disponible()


def test_cerrar_mientras_se_crea_el_proceso_no_lo_deja_huerfano(motor, monkeypatch):
    creando, soltar, parando = threading.Event(), threading.Event(), threading.Event()
    proceso = Proceso()

    def crear(*a, **k):
        creando.set()
        assert soltar.wait(4)
        return proceso

    monkeypatch.setattr(V.subprocess, "Popen", crear)
    hilo = threading.Thread(target=lambda: V._ejecutar_prueba(["simulado"], 5))
    cierre = threading.Thread(target=lambda: (parando.set(), V.parar_prueba()))
    hilo.start()
    assert creando.wait(2)
    cierre.start()
    assert parando.wait(2)
    # La versión anterior termina aquí sin conocer el proceso que está naciendo.
    cierre.join(.1)
    soltar.set()
    cierre.join(3)
    try:
        assert not cierre.is_alive()
        assert proceso.matado and proceso.esperado
    finally:
        proceso.kill()
        hilo.join(3)
    assert not hilo.is_alive()


def test_cancelar_no_guarda_fallo_ni_llama_a_los_callbacks(motor):
    dentro, soltar = threading.Event(), threading.Event()
    avisos = []

    def ejecutar(o, t):
        dentro.set()
        assert soltar.wait(4)
        return 0

    V.disponible(ejecutar=ejecutar)
    assert dentro.wait(2)
    hilo = V._prueba["hilo"]
    V.cuando_se_sepa(avisos.append)
    cierre = threading.Thread(target=V.parar_prueba)
    cierre.start()
    cierre.join(.1)
    soltar.set()
    cierre.join(3)
    hilo.join(3)
    assert not cierre.is_alive() and not hilo.is_alive()
    assert motor == [] and avisos == [] and V._estado["ok"] is None


def test_cerrar_impide_nuevos_intentos_hasta_reanudar(motor):
    assert V.parar_prueba()
    llamados = []
    assert not V.disponible(ejecutar=lambda o, t: llamados.append(1) or 0)
    assert llamados == []
    assert V.reanudar_prueba()
    assert V.disponible(esperar=True, ejecutar=lambda o, t: llamados.append(1) or 0)
    assert llamados == [1] and len(motor) == 1


def test_el_cierre_espera_fuera_del_cerrojo_y_es_repetible(motor, monkeypatch):
    proceso = Proceso()
    monkeypatch.setattr(V.subprocess, "Popen", lambda *a, **k: proceso)
    V.disponible()
    esperar(lambda: V._prueba["proc"] is proceso)
    hilo = V._prueba["hilo"]
    assert V.parar_prueba()
    assert proceso.matado and proceso.esperado and not hilo.is_alive()
    assert V.parar_prueba() and not V.probando()
    assert V._prueba["proc"] is None and not V._prueba.get("procesos")


def test_todos_los_procesos_propios_se_recogen(motor, monkeypatch):
    procesos = [Proceso(), Proceso()]
    cola = iter(procesos)
    monkeypatch.setattr(V.subprocess, "Popen", lambda *a, **k: next(cola))
    hilos = [threading.Thread(target=lambda: V._ejecutar_prueba(["simulado"], 5)) for _ in procesos]
    for h in hilos:
        h.start()
    esperar(lambda: len(V._prueba.get("procesos", ())) == 2)
    assert V.parar_prueba()
    for h in hilos:
        h.join(2)
    assert all(p.matado and p.esperado for p in procesos)
    assert not any(h.is_alive() for h in hilos)


def test_un_finalizador_anterior_no_borra_otro_proceso(motor, monkeypatch):
    primero, segundo = Proceso(), Proceso()
    cola = iter((primero, segundo))
    monkeypatch.setattr(V.subprocess, "Popen", lambda *a, **k: next(cola))
    a = threading.Thread(target=lambda: V._ejecutar_prueba(["a"], 5))
    b = threading.Thread(target=lambda: V._ejecutar_prueba(["b"], 5))
    a.start()
    esperar(lambda: V._prueba["proc"] is primero)
    b.start()
    esperar(lambda: V._prueba["proc"] is segundo)
    primero.returncode = 0
    primero.fin.set()
    a.join(2)
    try:
        assert V._prueba["proc"] is segundo
        assert V.parar_prueba()
    finally:
        segundo.kill()
        b.join(2)


def test_un_callback_puede_parar_sin_unirse_a_si_mismo(motor):
    dentro, soltar = threading.Event(), threading.Event()
    hechos = []
    V.disponible(ejecutar=lambda o, t: (dentro.set(), soltar.wait(4), 0)[2])
    assert dentro.wait(2)
    hilo = V._prueba["hilo"]
    V.cuando_se_sepa(lambda ok: hechos.append((ok, V.disponible(esperar=True), V.parar_prueba())))
    soltar.set()
    hilo.join(3)
    assert not hilo.is_alive() and hechos == [(True, True, True)]


def test_cancelacion_tardia_no_reactiva_callbacks_de_otra_generacion(motor):
    dentro, soltar = threading.Event(), threading.Event()
    avisos = []
    V.disponible(ejecutar=lambda o, t: (dentro.set(), soltar.wait(4), 0)[2])
    assert dentro.wait(2)
    hilo = V._prueba["hilo"]
    cierre = threading.Thread(target=V.parar_prueba)
    cierre.start()
    esperar(lambda: V._prueba.get("cerrada", False))
    V.cuando_se_sepa(avisos.append)
    assert not V.reanudar_prueba()
    soltar.set()
    cierre.join(3)
    hilo.join(3)
    assert motor == [] and avisos == []
    assert V.reanudar_prueba()
    assert V.disponible(esperar=True, ejecutar=lambda o, t: 0)
    assert len(motor) == 1


def test_un_proceso_que_no_se_puede_parar_no_se_da_por_recogido(motor, monkeypatch):
    class Resistente(Proceso):
        def kill(self):
            raise OSError("No se pudo parar todavía")

    proceso = Resistente()
    monkeypatch.setattr(V.subprocess, "Popen", lambda *a, **k: proceso)
    monkeypatch.setattr(V, "TIEMPO_CIERRE_PRUEBA", .05)
    V.disponible()
    esperar(lambda: V._prueba["proc"] is proceso)
    hilo = V._prueba["hilo"]
    t0 = time.monotonic()
    try:
        assert not V.parar_prueba()
        assert time.monotonic() - t0 < 1
        assert proceso in V._prueba["procesos"]
        assert V._prueba["proc"] is proceso and not V.reanudar_prueba()
    finally:
        proceso.returncode = -1
        proceso.fin.set()
        hilo.join(2)
    assert V.parar_prueba() and V.reanudar_prueba()
    assert motor == []


def test_una_app_nueva_reanuda_la_prueba_cancelada(motor, monkeypatch, tmp_path):
    from juego import app as A, audio_al, enlinea, menus_actualizar, musica, voces
    from juego.config import Config

    assert V.parar_prueba()
    monkeypatch.setattr(enlinea, "perfil", lambda: "")
    monkeypatch.setattr(A, "Config", lambda *a: Config(str(tmp_path / "config.json")))
    monkeypatch.setattr(A, "Voz", lambda *a, **k: types.SimpleNamespace())
    monkeypatch.setattr(voces, "usar_config", lambda cfg: None)
    monkeypatch.setattr(audio_al, "crear", lambda *a: types.SimpleNamespace(error="", sonidos={}))
    monkeypatch.setattr(A.App, "aplicar_volumenes", lambda self: None)
    monkeypatch.setattr(A.App, "aplicar_adultos", lambda self: None)
    monkeypatch.setattr(A.pygame, "init", lambda: None)
    monkeypatch.setattr(A.pygame.mixer, "quit", lambda: None)
    monkeypatch.setattr(A.packs, "cargar", lambda *a: None)
    monkeypatch.setattr(musica, "poner_igualar", lambda *a: None)
    monkeypatch.setattr(A, "Radio", lambda *a: None)
    monkeypatch.setattr(A, "MusicaAmbiente", lambda *a: None)
    monkeypatch.setattr(A.mundo, "cargar_datos", lambda: {"errores_mods": []})
    monkeypatch.setattr(A.mundo, "crear_mapas", lambda *a: {"puerto_bravo": object()})
    monkeypatch.setattr(A, "Mando", lambda *a: None)
    monkeypatch.setattr(A.registro, "activo", lambda: False)
    monkeypatch.setattr(A.menus_juego, "principal", lambda *a: None)
    monkeypatch.setattr(menus_actualizar, "al_arrancar", lambda *a: None)
    app = A.App(pruebas=True)
    assert app.activo and not V._prueba["cerrada"]
    assert V.disponible(esperar=True, ejecutar=lambda o, t: 0)


@pytest.mark.parametrize("falla", [False, True])
def test_instalador_reanuda_solo_si_no_pudo_arrancar(motor, monkeypatch, tmp_path, falla):
    from juego import menus_actualizar as U

    app = types.SimpleNamespace(pruebas=False, partida=None, activo=True,
        act_servidores=lambda: [], act_comprobar=lambda nueva: [],
        son=lambda *a, **k: None, decir=lambda *a, **k: None)
    app.salir = lambda: setattr(app, "activo", False)
    error = OSError("No se pudo iniciar el instalador simulado")
    estados = []

    def lanzar(bat, al_frente=True):
        estados.append(V._prueba["cerrada"])
        if falla:
            raise error

    monkeypatch.setattr(U.pygame.time, "wait", lambda *a: None)
    monkeypatch.setattr(U.A, "lanzar_instalador", lanzar)
    if falla:
        with pytest.raises(OSError) as capturada:
            U._instalar(app, str(tmp_path / "instalar.bat"))
        assert capturada.value is error and app.activo
        assert V.disponible(esperar=True, ejecutar=lambda o, t: 0)
    else:
        U._instalar(app, str(tmp_path / "instalar.bat"))
        assert not app.activo and not V.disponible(ejecutar=lambda o, t: 0)
    assert estados == [True] and V._prueba["cerrada"] is not falla
