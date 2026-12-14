"""La ciudad de la 1.8.1 en un servidor en línea: la liga del Atlético Bravo, la misma para todos, con sus apuestas que
cobra y paga el servidor; la universidad, la biblioteca con sus préstamos y el oficio de conservador de museo; y quedar
a salvo mientras dura una escena por partes.

Primero el servidor solo, con clientes de mentira (también alguno tramposo). Después el juego de verdad conectado a un
servidor local, a uno de la 1.8.1 y a uno anterior, que debe seguir como antes. Nada sale a la red.
"""
import json
import time

from conftest import Robot                                               # noqa: F401
from juego import biblioteca, estadio, menus_estadio, menus_museo, museos, universidad
from juego.ciudad_viva import Escena
from servidor import ciudad, nucleo, opciones
from test_enlinea import banco, dos, entrar, hasta                      # noqa: F401  (banco y dos son fixtures)
from test_servidor import Banco, Cli, lejos_de_todo, mundo

SABE = ["rol", "radio", "pasajeros", "mis_vehiculos", "topes", "encargos", "reconexion", "ciudad"]


def _j(b, c):
    return b.srv.jugadores[c.id]


def _liga(b):
    return b.hacer(lambda: b.srv._liga())


def _a_la_hora(b, dia, minuto):
    """Pone el reloj del servidor en ese día y minuto y le deja mirar la liga."""
    def f():
        b.srv.dia, b.srv.reloj = int(dia), float(minuto)
        b.srv.liga_paso()
    b.hacer(f)


def _proximo(b):
    return b.hacer(lambda: b.srv._liga_proximo(b.srv._liga()))


def _ganadora(b, k, a, bb):
    """La selección que va a salir en ese partido (el servidor lo sabe; nadie más)."""
    st = _liga(b)
    ga, gb = b.hacer(lambda: b.srv._liga_resultado(st["temporada"], st["liga"], k, a, bb, st["fuerza"]))
    return "1" if ga > gb else "X" if ga == gb else "2"


# ====================================================================== el mundo y las opciones
def test_el_mundo_lleva_la_liga_y_los_museos_sin_cambiar_la_huella():
    m = mundo()
    assert m["huella"] == "1d0b33876ae40ff3"
    d = ciudad.liga_valida(m)
    assert d is not None and d["nombre"] == "Atlético Bravo" and len(d["ligas"]) == 4 and d["aj"]["hora"] == 18
    assert [x["id"] for x in d["ligas"]] == [x["id"] for x in estadio.LIGAS]
    assert m["empleos"]["puestos"]["museos"] == [[3, 240], [4, 450], [4, 690], [3, 990]]
    assert m["encargos"]["museo_venta"] == max(h["compra"] for h in museos.HALLAZGOS) and m["encargos"]["museo_expo"] > 0
    # un mundo anterior, sin la ciudad: no hay liga; uno con cifras raras se queda en los límites
    assert ciudad.liga_valida({k: v for k, v in m.items() if k != "ciudad"}) is None
    raro = json.loads(json.dumps(m))
    raro["ciudad"]["liga"]["ajustes"].update(hora=99, simulaciones=10 ** 9, goles_media="x")
    d = ciudad.liga_valida(raro)
    assert d["aj"]["hora"] == 23 and d["aj"]["simulaciones"] == 2000 and d["aj"]["goles_media"] == 1.3
    # las opciones nuevas, en su sección
    claves = {o.clave for o in opciones.de_seccion("ciudad")}
    assert claves == {"liga_futbol", "apuesta_max", "apuestas_a_la_vez", "escenas_a_salvo"}
    assert "ciudad" in nucleo.FUNCIONES


def test_el_calculo_de_la_liga_del_servidor_es_el_del_juego():
    """Las mismas cuentas en los dos lados: con la misma semilla salen el mismo calendario y los mismos goles."""
    import random
    for n in (5, 9, 10):
        assert ciudad.calendario(n, random.Random("x")) == estadio.calendario(n, random.Random("x"))
    aj = ciudad.liga_valida(mundo())["aj"]
    assert ciudad.lambdas(aj, 60, 50) == estadio._lambdas(60, 50)
    assert [ciudad.poisson(1.4, random.Random(s)) for s in range(30)] == [estadio._poisson(1.4, random.Random(s)) for s in range(30)]


# ====================================================================== el servidor solo
def test_la_liga_es_la_misma_para_todos_y_los_resultados_no_se_saben_antes(tmp_path):
    b = Banco(tmp_path)
    try:
        a, c, viejo = Cli(b, "Ana", sabe=SABE), Cli(b, "Ciro", sabe=SABE), Cli(b, "Viejo")
        info = a.ok["servidor"]
        assert info["liga"] is True and info["escenas"] is True and info["apuesta_max"] == 500 and "ciudad" in a.ok["funciones"]
        la, lc = a.leer("liga")["e"], c.leer("liga")["e"]
        assert la["cal"] == lc["cal"] and la["temporada"] == 1 and la["liga"] == 0 and la["cuotas"] and la["proximo"]
        assert viejo.nada("liga")                                # a un juego anterior no se le manda nada nuevo
        k, x, y = la["proximo"]
        dia = la["inicio"] + la["primer_partido"] + k * la["cada_dias"]
        # antes de que empiece, nadie sabe cómo acabará
        _a_la_hora(b, dia, 18 * 60 - 1)
        assert not any(r[0] == k for r in b.hacer(lambda: b.srv.liga_publica(_j(b, a)))["res"])
        # al empezar, el servidor lo cuenta a todos los que saben de la liga, igual para todos
        _a_la_hora(b, dia, 18 * 60 + 1)
        ra = a.leer("liga", filtro=lambda m: any(r[0] == k for r in m["e"]["res"]))["e"]
        rc = c.leer("liga", filtro=lambda m: any(r[0] == k for r in m["e"]["res"]))["e"]
        assert ra["res"] == rc["res"] and viejo.nada("liga")
        # la temporada se cierra sola, con su historial, y empieza otra
        _a_la_hora(b, dia + 200, 600)
        st = _liga(b)
        assert st["temporada"] > 1 and st["historial"] and b.hacer(lambda: b.srv.alm.meta("liga"))["temporada"] == st["temporada"]
        # el secreto de los resultados no sale nunca
        assert str(b.srv.liga_secreto) not in json.dumps(ra) and "liga_secreto" not in json.dumps(a.ok)
    finally:
        b.parar()


def test_las_apuestas_las_cobra_las_apunta_y_las_paga_el_servidor(tmp_path):
    b = Banco(tmp_path, economia="si", ganancia_hora=0, saldo_inicial=5000, apuesta_max=200, apuestas_a_la_vez=3)
    try:
        a = Cli(b, "Ana", sabe=SABE)
        a.leer("liga")
        a.estado(di=1000, ba=0)
        time.sleep(0.2)
        k, x, y = _proximo(b)
        buena = _ganadora(b, k, x, y)
        mala = next(s for s in "1X2" if s != buena)
        # los límites: la cantidad, la selección, el partido y lo que llevas
        for m, texto in (({"k": k, "sel": buena, "n": 201}, "de 1 a 200"), ({"k": k, "sel": "Z", "n": 10}, "no se entiende"),
                         ({"k": k + 1, "sel": buena, "n": 10}, "ya ha empezado"), ({"k": "x", "sel": buena, "n": 10}, "no se entiende")):
            a.enviar(dict(m, t="apuesta"))
            r = a.leer("apuesta")
            assert r["que"] == "no" and texto in r["motivo"], (m, r)
        # una buena y una mala: las cobra al momento, de tu bolsillo
        a.enviar({"t": "apuesta", "k": k, "sel": buena, "n": 100})
        r = a.leer("apuesta")
        assert r["que"] == "hecha" and r["n"] == 100 and r["ap"]["sel"] == buena and len(r["apuestas"]) == 1
        cuota = r["ap"]["cuota"]
        assert _j(b, a).dinero == 900
        a.estado(di=900, ba=0)                                   # su juego ya la ha restado
        a.enviar({"t": "apuesta", "k": k, "sel": mala, "n": 50})
        assert a.leer("apuesta")["que"] == "hecha"
        a.estado(di=150, ba=0)                                   # se gasta el resto en otras cosas
        time.sleep(0.2)
        a.enviar({"t": "apuesta", "k": k, "sel": mala, "n": 200})
        assert "No te llega" in a.leer("apuesta")["motivo"]
        a.enviar({"t": "apuesta", "k": k, "sel": mala, "n": 10})
        assert a.leer("apuesta")["que"] == "hecha"
        a.estado(di=140, ba=0)
        a.enviar({"t": "apuesta", "k": k, "sel": mala, "n": 10})
        assert "3 apuestas sin resolver" in a.leer("apuesta")["motivo"]
        guardadas = json.loads(b.hacer(lambda: b.srv.alm.cuenta(_j(b, a).cuenta)["apuestas"]))
        assert len(guardadas) == 3                               # van con la cuenta del jugador
        # el partido acaba: paga la buena por su cuota, y es dinero justificado (con el tope por hora a cero)
        st = _liga(b)
        dia = st["inicio"] + 1 + k * 3
        _a_la_hora(b, dia, 18 * 60 + 200)
        r = a.leer("apuesta_cobro")
        assert r["n"] == int(100 * cuota) and len(r["lista"]) == 3 and sum(1 for x in r["lista"] if x["cobro"]) == 1
        time.sleep(0.2)
        a.estado(di=140 + r["n"], ba=0)
        time.sleep(0.4)
        assert a.nada("saldo") and _j(b, a).saldo == 140 + r["n"]        # no le quitan nada: lo pagó el servidor
        assert json.loads(b.hacer(lambda: b.srv.alm.cuenta(_j(b, a).cuenta)["apuestas"])) == []
        # un tramposo que se inventa el premio no cobra nada
        a.estado(di=140 + r["n"] + 5000, ba=0)
        assert a.leer("saldo")["quita"] == 5000
    finally:
        b.parar()


def test_quien_no_esta_cuando_acaba_el_partido_cobra_al_volver(tmp_path):
    b = Banco(tmp_path)
    try:
        a = Cli(b, "Ana", sabe=SABE)
        a.leer("liga")
        a.estado(di=500)
        time.sleep(0.2)
        k, x, y = _proximo(b)
        buena = _ganadora(b, k, x, y)
        a.enviar({"t": "apuesta", "k": k, "sel": buena, "n": 40})
        cuota = a.leer("apuesta")["ap"]["cuota"]
        a.cerrar()
        time.sleep(0.5)
        st = _liga(b)
        _a_la_hora(b, st["inicio"] + 1 + k * 3 + 1, 600)
        a = Cli(b, "Ana", sabe=SABE)
        assert a.leer("apuesta_cobro")["n"] == int(40 * cuota)
        assert a.leer("liga")["e"]["apuestas"] == []
    finally:
        b.parar()


def test_la_grada_de_todos_cuenta_y_el_dueno_puede_quitar_la_liga(tmp_path):
    b = Banco(tmp_path)
    try:
        a, c = Cli(b, "Ana", sabe=SABE), Cli(b, "Ciro", sabe=SABE)
        st = _liga(b)
        k = b.hacer(lambda: next(k for k in range(30) if b.srv._liga_propio(st["temporada"], st["liga"], k) and b.srv._liga_propio(st["temporada"], st["liga"], k)[0] == 0))
        a.enviar({"t": "liga", "que": "visto", "k": k})          # antes de que empiece no vale
        time.sleep(0.3)
        assert _liga(b)["apoyo"] == 0
        _a_la_hora(b, st["inicio"] + 1 + k * 3, 18 * 60 + 5)
        for cli in (a, a, c):                                    # cada uno, una vez
            cli.enviar({"t": "liga", "que": "visto", "k": k})
        time.sleep(0.4)
        assert _liga(b)["apoyo"] == 2.0
        # sin la liga: el servidor lo dice, no se apuesta y a quien la pide le dice que no hay
        b.hacer(lambda: b.srv.cfg.update(liga_futbol="no"))
        a.enviar({"t": "liga"})
        assert a.leer("liga", filtro=lambda m: m["e"] is None)["e"] is None
        a.enviar({"t": "apuesta", "k": 0, "sel": "1", "n": 5})
        assert "no se apuesta" in a.leer("apuesta")["motivo"]
    finally:
        b.parar()


def test_un_servidor_con_un_mundo_anterior_no_lleva_la_liga(tmp_path):
    b = Banco(tmp_path)
    try:
        b.hacer(lambda: b.srv._poner_mundo({k: v for k, v in mundo().items() if k != "ciudad"}, guardar=False))
        a = Cli(b, "Ana", sabe=SABE)
        assert a.ok["servidor"]["liga"] is False and a.leer("liga")["e"] is None
    finally:
        b.parar()


def test_en_mitad_de_una_escena_se_esta_a_salvo_pero_no_para_huir_de_una_pelea(tmp_path):
    b = Banco(tmp_path)
    try:
        x, y = lejos_de_todo()
        a, c = Cli(b, "Ana", sabe=SABE), Cli(b, "Ciro", sabe=SABE)
        a.estado(x=x, y=y)
        c.estado(x=x + 8, y=y, ec=1)
        time.sleep(0.3)
        assert _j(b, c).escena and b.srv.segura(_j(b, c))
        time.sleep(3)
        a.enviar({"t": "ataque", "a": c.id, "arma": "pistola"})
        assert "escena" in a.leer("fallo")["motivo"] and c.nada("herido", 0.3)
        # sale de la escena: ya no está a salvo
        c.estado(x=x + 8, y=y)
        time.sleep(0.3)
        assert not _j(b, c).escena
        # quien viene de una pelea no se libra metiéndose en una escena
        b.hacer(lambda: _j(b, c).golpeado.__setitem__(a.id, time.monotonic()))
        c.estado(x=x + 8, y=y, ec=1)
        assert "Vienes de una pelea" in c.leer("aviso")["texto"] and not _j(b, c).escena
        # el dueño puede quitarlo
        b.hacer(lambda: (_j(b, c).golpeado.clear(), b.srv.cfg.update(escenas_a_salvo="no")))
        c.estado(x=x + 8, y=y, ec=1)
        time.sleep(0.3)
        assert _j(b, c).escena and not b.srv.a_salvo(_j(b, c))
    finally:
        b.parar()


def test_el_contrato_de_los_museos_lo_paga_el_servidor(tmp_path):
    b = Banco(tmp_path)
    try:
        a = Cli(b, "Ana", sabe=SABE)
        a.enviar({"t": "contrato", "que": "firmar", "empleo": "museos", "puesto": 0})
        r = a.leer("contrato")
        assert r["que"] == "firmado" and r["c"]["empleo"] == "museos" and r["c"]["puesto"] == 0
        for _ in range(3):
            a.enviar({"t": "contrato", "que": "turno"})
            a.leer("contrato")
        b.hacer(lambda: setattr(b.srv, "dia", b.srv.dia + 7))
        a.enviar({"t": "contrato", "que": "cobrar", "buena": True})
        assert a.leer("nomina")["n"] == 240 + 24                 # la del ayudante de museo y su prima, con las cifras del mundo
    finally:
        b.parar()


# ====================================================================== el juego conectado
def test_el_juego_en_un_servidor_de_la_1_8_1_apuesta_estudia_presta_y_trabaja_en_el_museo(robot, banco):
    p = entrar(robot, banco, "Ana")
    assert p.sv_ciudad() and p.sv_a_salvo()
    assert hasta(lambda: p.est_sv() is not None, robot, robot)
    sv = p.est_sv()
    assert p.est_motivo() == "" and not p.est_gratis() and p.est()["temporada"] == 1 and p.est_liga()["id"] == "preferente"
    assert p.est_calendario() == sv["cal"] and p.est_resumen()
    # las taquillas, a la hora del partido; la entrada se paga
    assert p.est_abre() == p.est_minuto()
    # una apuesta: la pide el juego, la cobra el servidor
    p.j.dinero = 1000
    p.sv_estado()
    assert hasta(lambda: banco.srv.jugadores[p.red.id].dinero == 1000, robot, robot)
    k, x, y = sv["proximo"]
    assert p.est_cuotas(k, x, y) == {s: float(sv["cuotas"][s]) for s in "1X2"}
    assert p.est_apostar(k, x, y, "1", 50)
    assert p.j.dinero == 1000                                    # aún no: lo cobra el servidor
    assert hasta(lambda: p.j.dinero == 950 and len(p.est()["apuestas"]) == 1, robot, robot)
    assert "Apuesta hecha" in robot.dicho() and "servidor" in robot.dicho()
    assert not p.est_apostar(k, x, y, "1", 501) and "hasta 500" in robot.dicho()
    # la universidad, la biblioteca y el museo, como sin conexión
    assert p.uni_motivo() == "" and p.bib_motivo() == "" and p.mus_motivo() == ""
    c = universidad.CARRERAS[0]
    p.j.ciudadania = 100
    assert p.uni_matricular(c)
    p.j.dinero = 5000
    assert p.uni_pagar(c) and p.uni_prog(c["id"])["pagada"] == 0
    assert p.bib_sacar_carne() and p.bib()["carne"]
    lib = biblioteca.LIBROS[0]
    assert p.bib_prestar(lib) and p.bib_prestado(lib["id"])
    museo = p.hon_empleo(museos.EMPLEO)
    assert "servidor" not in p.hon_firma_motivo(museo)
    assert p.mus_golpe_motivo() and "golpe" in p.mus_golpe_motivo()
    # en una escena, a salvo: se dice y se le cuenta al servidor
    e = Escena(p, "Prueba")
    e.paso(30, "algo", lambda: None)
    robot.app.abrir(e)
    assert "estás a salvo" in robot.dicho()
    assert p.sv_estado().get("ec") == 1
    assert hasta(lambda: banco.srv.jugadores[p.red.id].escena, robot, robot)
    e.salir()
    assert "ec" not in p.sv_estado()


def test_el_juego_en_un_servidor_anterior_sigue_como_antes(robot, tmp_path, monkeypatch):
    monkeypatch.setattr(nucleo, "FUNCIONES", tuple(f for f in nucleo.FUNCIONES if f != "ciudad"))
    monkeypatch.setattr(nucleo.Servidor, "ciudad_entra", lambda self, j: None)
    monkeypatch.setattr(nucleo.Servidor, "liga_paso", lambda self: None)
    b = Banco(tmp_path)
    try:
        p = entrar(robot, b, "Ana")
        robot.frames(10)
        assert not p.sv_ciudad() and p.est_sv() is None and p.est_gratis()
        assert "no se apuesta" in p.est_motivo()
        assert "no hay matrícula ni clases" in p.uni_motivo()
        assert "no hay carné ni préstamos" in p.bib_motivo()
        assert "no se puede en un servidor" in p.mus_motivo()
        assert "sin conexión" in p.hon_firma_motivo(p.hon_empleo(museos.EMPLEO))
        assert "ec" not in p.sv_estado()
        e = Escena(p, "Prueba")
        e.paso(30, "algo", lambda: None)
        robot.app.abrir(e)
        assert "estás a salvo" not in robot.dicho() and "ec" not in p.sv_estado()
        e.salir()
    finally:
        p.sv_salir()
        b.parar()


def test_sin_conexion_nada_cambia(robot):
    p = robot.nueva_partida()
    assert p.est_sv() is None and not p.est_gratis() and p.est_motivo() == "" and p.uni_motivo() == "" and p.bib_motivo() == ""
    assert p.mus_motivo() == "" and p.mus_golpe_motivo() == "" and p.est_abre() == p.est_minuto() - estadio.AJ("abre_antes")
    assert p.est()["temporada"] >= 1 and p.est_jornadas() > 0             # la temporada propia, como siempre


def _textos(ops):
    return [o.texto() if callable(o.texto) else o.texto for o in ops]


def test_el_partido_en_un_servidor_es_el_del_servidor_y_la_taquilla_abre_a_su_hora(robot, banco):
    p = entrar(robot, banco, "Ana")
    assert hasta(lambda: p.est_sv() is not None, robot, robot)
    st = _liga(banco)

    def de_casa():
        for k in range(40):
            par = banco.srv._liga_propio(st["temporada"], st["liga"], k)
            if par and par[0] == 0:
                return (k,) + par
    k, a, b = banco.hacer(de_casa)
    dia = st["inicio"] + 1 + k * 3
    # antes de la hora: la taquilla no abre, y el juego lo explica
    _a_la_hora(banco, dia, 17 * 60)
    p.dia, p.reloj = dia, 17 * 60.0
    robot.frames(5)
    assert p.est_en_casa_ahora() is None
    estadio_l = p.lug("estadio")
    m = menus_estadio.menu_lugar(p, estadio_l)
    assert any("La taquilla abre a las 18:00" in t for t in _textos(m.opciones)) and "la misma para todos" in (m.titulo() if callable(m.titulo) else m.titulo)
    robot.app.cerrar()
    # a la hora del partido el servidor lo da, y el partido que se vive es el suyo
    _a_la_hora(banco, dia, 18 * 60 + 2)
    p.reloj = 18 * 60 + 2.0
    assert hasta(lambda: k in p.est_sv()["sabidas"], robot, robot)
    assert p.est_en_casa_ahora() == (k, a, b)
    ga, gb = banco.hacer(lambda: banco.srv._liga_resultado(st["temporada"], st["liga"], k, a, b, st["fuerza"]))
    assert p.est_resultado(k, a, b) == (ga, gb)
    cron, _ = menus_estadio._cronologia(p, k, a, b)
    assert sum(1 for e in cron if e[1] == "gol") == ga + gb
    m = menus_estadio.menu_lugar(p, estadio_l)
    assert any(t.startswith("Comprar entrada y ver el partido") for t in _textos(m.opciones))      # la entrada se paga
    robot.app.cerrar()
    # el juego cuenta al servidor que lo ha visto: la grada de todos
    p.est_sv_visto(k)
    assert hasta(lambda: _liga(banco)["apoyo"] == 1.0, robot, robot)
    # lo que paga el servidor por una apuesta llega al bolsillo, con su frase
    dinero = p.j.dinero
    p._svm_apuesta_cobro({"t": "apuesta_cobro", "n": 120, "lista": [{"liga": 0, "a": a, "b": b, "ga": 2, "gb": 0, "sel": "1", "euros": 40, "cobro": 120}]})
    assert p.j.dinero == dinero + 120 and "cobras 120 euros" in robot.dicho()
    p._svm_apuesta({"t": "apuesta", "que": "no", "motivo": "Esa apuesta no se entiende."})
    assert "Esa apuesta no se entiende." in robot.dicho()


def test_el_trabajo_del_museo_en_un_servidor_de_dia_y_de_noche(robot, banco):
    p = entrar(robot, banco, "Ana")
    l = next(x for x in p.lugares.values() if museos.museo(x))
    m = museos.museo(l)
    p.j.contrato = {"empleo": museos.EMPLEO, "puesto": 1, "jefe": "Marta Gil", "caracter": "justo", "desde": p.dia, "fin": p.dia + 7,
                    "turnos": 0, "calidad": [], "avisos": 0, "meritos": 0, "periodos": 0}

    def textos():
        return _textos(menus_museo._ops_trabajo(p, m, l, p.mus_abierto(m), lambda: None))
    p.reloj = 12 * 60.0
    t = textos()
    assert "Hacer una visita guiada" in t and "Tasar lo que traen a vender" in t and "Hacer la guardia de noche" not in t
    p.reloj = 23 * 60.0
    t = textos()
    assert "Hacer la guardia de noche" in t and "Hacer una visita guiada" not in t
    # el golpe: en un servidor no, y se dice
    p.j.reputacion = 999
    p.reloj = 12 * 60.0
    assert not menus_museo.golpe_posible(p, m)
    assert menus_museo.golpe_cumple(p, m)
    assert any(x.startswith("El Tasador: en un servidor en línea no hay golpe") for x in textos())
    # vender al museo: un encargo que el servidor reconoce
    enviados = []
    original = p.red.enviar
    p.red.enviar = lambda d: (enviados.append(d), original(d))[1]
    p.sv_encargo("museo_venta", 300)
    assert {"t": "mision_ok", "id": "museo_venta", "encargo": 1, "n": 300} in enviados
    p.red.enviar = original
    # el contrato de los museos, apuntado en el servidor
    p._hon_sv_contrato("firmar", empleo=museos.EMPLEO, puesto=1)
    assert hasta(lambda: banco.srv.jugadores[p.red.id].contrato.get("e") == museos.EMPLEO, robot, robot)


def test_una_partida_antigua_entra_en_un_servidor_con_la_ciudad(robot, banco):
    """Un personaje sin nada de lo de la 1.8.1 (sin estadio, universidad, biblioteca ni museo guardados) entra y todo va."""
    p = entrar(robot, banco, "Ana")
    p.j.estadio, p.j.universidad, p.j.biblioteca, p.j.museo = None, None, None, None
    assert hasta(lambda: p.est_sv() is not None, robot, robot)
    assert p.est_resumen() and p.uni_resumen() and p.bib_resumen() and p.mus_fama_txt(museos.MUSEOS[0]["id"])
    assert p.est_una_vez("prueba") and not p.est_una_vez("prueba")
    p.sv_guardar()
