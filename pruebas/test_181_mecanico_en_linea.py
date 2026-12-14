"""El oficio de mecánico en un servidor en línea, con otros jugadores (issue 72, segundo comentario; versión 1.8.1):
reparar el coche de otro jugador en tu turno, los avisos de avería desde el móvil y trabajar juntos en una reparación
grande. El dinero y el estado del coche los lleva el servidor (servidor/talleres.py); el juego, juego/taller_red.py.

Primero el servidor solo, con clientes de mentira (también tramposos). Después el juego de verdad conectado a un
servidor local, a uno sin la función y sin conexión, que debe seguir como antes. Nada sale a la red.
"""
import json
import time

import pygame

from conftest import Robot                                               # noqa: F401
from juego import taller_red, talleres as T, menus_taller
from servidor import nucleo, opciones
from servidor import talleres as ST
from test_enlinea import banco, dos, entrar, hasta                      # noqa: F401  (banco y dos son fixtures)
from test_servidor import Banco, Cli, mundo
from pruebas.cuentas import SONIDOS

SABE = ["rol", "radio", "pasajeros", "mis_vehiculos", "topes", "encargos", "reconexion", "ciudad", "talleres"]
TALLER = "taller_chispas"


def _lugar(ident=TALLER):
    return next(dict(l, m=mid) for mid, m in mundo()["mapas"].items() for l in m["lugares"] if l["id"] == ident)


def _j(b, c):
    return b.srv.jugadores[c.id]


def _rapido(b, segundos=0):
    """Los pasos sin espera mínima, para que las pruebas no tarden."""
    b.hacer(lambda: b.srv._tl_def["aj"].update(segundos_paso=segundos))


def _cli(b, nombre, en=TALLER, dx=0.0, **mas):
    c = Cli(b, nombre, sabe=SABE)
    l = _lugar(en)
    c.estado(mapa=l["m"], x=l["x"] + dx, y=l["y"], **mas)
    c.pos = (l["m"], l["x"] + dx, l["y"])
    return c


def _coche(b, c, salud, modelo="utilitario"):
    """Un coche de este cliente, que conduce: el servidor lo apunta a su nombre."""
    c.enviar({"t": "veh_tomar", "modelo": modelo, "salud": salud, "ref": 1})
    vid = c.leer("veh_tuyo")["id"]
    m, x, y = c.pos
    c.estado(mapa=m, x=x, y=y, v=modelo)
    return vid


def _de_turno(b, mec, lugar=TALLER):
    mec.enviar({"t": "taller", "que": "guardia", "modo": "taller", "lugar": lugar})
    assert hasta_srv(b, lambda: b.srv._tl_de_turno(_j(b, mec), lugar))


def hasta_srv(b, cond, segundos=4.0):
    fin = time.time() + segundos
    while time.time() < fin:
        if b.hacer(cond):
            return True
        time.sleep(0.02)
    return False


def _taller(c, **filtro):
    que = filtro.pop("que")
    return c.leer("taller", filtro=lambda m: m.get("que") == que and all(m.get(k) == v for k, v in filtro.items()))


# ====================================================================== el mundo y las opciones
def test_el_mundo_lleva_los_talleres_sin_cambiar_la_huella():
    m = mundo()
    assert m["huella"] == "1d0b33876ae40ff3"
    d = ST.talleres_validos(m)
    assert d is not None and TALLER in d["lugares"] and "taller_poligono" in d["lugares"]
    assert d["lugares"][TALLER]["m"] == "puerto_bravo"
    assert all(d["averias"][c] for c in ST.CLASES)
    assert d["aj"]["tarifa_punto"] == taller_red.AJ("tarifa_punto") and d["aj"]["espera_aviso"] == taller_red.AJ("espera_aviso")
    pasos = {a["id"]: len(a["desmontar"]) + len(a["montar"]) for a in T.AVERIAS}
    assert all(pasos[i] == n for c in ST.CLASES for i, n in d["averias"][c])
    # un mundo anterior, sin talleres: no hay mecánicos entre jugadores; cifras raras se quedan en sus límites
    assert ST.talleres_validos({k: v for k, v in m.items() if k != "talleres"}) is None
    raro = json.loads(json.dumps(m))
    raro["talleres"]["ajustes"].update(metros_taller=10 ** 6, tarifa_punto="x", juntos_max=1)
    d = ST.talleres_validos(raro)
    assert d["aj"]["metros_taller"] == 200 and d["aj"]["tarifa_punto"] == 6 and d["aj"]["juntos_max"] == 2
    claves = [o.clave for o in opciones.de_seccion("vida")]
    assert claves[-4:] == ["mecanicos_jugadores", "taller_precio_pct", "taller_precio_max", "aviso_espera"]
    assert "talleres" in nucleo.FUNCIONES and "talleres" in __import__("juego.enlinea", fromlist=["x"]).SABE


def test_el_precio_sale_de_la_tarifa_y_de_la_opcion_del_servidor(tmp_path):
    b = Banco(tmp_path, taller_precio_pct=200, taller_precio_max=500)
    try:
        aj = b.srv._tl_def["aj"]
        assert b.srv.tl_precio(10, False) == int(round((aj["tarifa_base"] + aj["tarifa_punto"] * 10) * 2))
        assert b.srv.tl_precio(90, True) == 500                      # el tope de quien lleva el servidor
        assert b.srv.tl_paga_auxilio(40, remolque=True) > b.srv.tl_paga_auxilio(40)
    finally:
        b.parar()


# ====================================================================== 1. reparar el coche de otro jugador
def test_reparar_el_coche_de_otro_jugador_cobra_al_cliente_y_paga_al_mecanico(tmp_path):
    b = Banco(tmp_path)
    try:
        _rapido(b)
        mec = _cli(b, "Mecánica")
        cli = _cli(b, "Cliente", dx=4)
        mec.leer("taller", filtro=lambda m: m.get("que") == "mecanicos")
        _de_turno(b, mec)
        assert cli.leer("taller", filtro=lambda m: m.get("que") == "mecanicos" and m["lugares"].get(TALLER))["lugares"][TALLER] == ["Mecánica"]
        vid = _coche(b, cli, 40)
        cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 40, "max": 100})
        cola = _taller(cli, que="en_cola")
        assert cola["dano"] == 60 and cola["precio"] == b.srv.tl_precio(60, True) and cola["mecanicos"] == ["Mecánica"]
        coche = _taller(mec, que="coche")
        assert coche["cliente"] == "Cliente" and coche["grande"] and coche["pasos"] >= 4
        # mientras nadie lo coge, el cliente se lo lleva sin pagar
        cli.enviar({"t": "taller", "que": "cancelar", "trabajo": cola["trabajo"]})
        assert "No pagas nada" in _taller(cli, que="cancelado")["motivo"] and cli.nada("cobro", 0.3)
        assert _taller(mec, que="cancelado", trabajo=cola["trabajo"])
        # otra vez, y ahora lo coge
        cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 40, "max": 100})
        cola = _taller(cli, que="en_cola")
        tid = _taller(mec, que="coche")["trabajo"]
        mec.enviar({"t": "taller", "que": "coger", "trabajo": tid})
        assert cli.leer("cobro")["n"] == cola["precio"]
        assert _taller(cli, que="cogido")["mecanico"] == "Mecánica"
        partes = _taller(mec, que="partes")
        t = b.hacer(lambda: dict(b.srv.tl_trabajos[tid]))
        assert partes["partes"][str(mec.id)] == list(range(t["pasos"])) and not partes["diag"]
        cli.enviar({"t": "taller", "que": "cancelar", "trabajo": tid})          # ya está dentro: no se cancela
        assert "espera a que acaben" in _taller(cli, que="no")["motivo"]
        # sin encontrar la avería no hay pasos; con la equivocada, tampoco
        mec.enviar({"t": "taller", "que": "paso", "trabajo": tid, "n": 0})
        assert _taller(mec, que="no", para="paso")
        otra = next(a["id"] for a in T.AVERIAS if a["id"] != t["averia"])
        mec.enviar({"t": "taller", "que": "diagnostico", "trabajo": tid, "averia": otra})
        assert _taller(mec, que="no", para="diagnostico")
        mec.enviar({"t": "taller", "que": "diagnostico", "trabajo": tid, "averia": t["averia"]})
        assert _taller(cli, que="diagnostico")["averia"] == t["averia"]
        # fuera de orden, no; y no se puede dar por terminada antes de tiempo
        mec.enviar({"t": "taller", "que": "paso", "trabajo": tid, "n": 1})
        assert _taller(mec, que="no", para="paso")
        mec.enviar({"t": "taller", "que": "listo", "trabajo": tid})
        assert "faltan pasos" in _taller(mec, que="no", para="listo")["motivo"]
        for n in range(t["pasos"]):
            mec.enviar({"t": "taller", "que": "paso", "trabajo": tid, "n": n})
            assert _taller(cli, que="paso", n=n)["hechos"] == n + 1
            _taller(mec, que="paso", n=n)
        mec.enviar({"t": "taller", "que": "listo", "trabajo": tid})
        paga = mec.leer("taller_paga")
        assert paga["n"] == cola["precio"] and paga["trabajo"] == tid
        listo = _taller(cli, que="listo")
        assert listo["id"] == vid and listo["salud"] == 100
        assert b.hacer(lambda: tid not in b.srv.tl_trabajos)
        assert b.hacer(lambda: _j(b, mec).credito) >= cola["precio"]           # es dinero que da el servidor: justificado
    finally:
        b.parar()


def test_nadie_hace_trampa_en_el_taller(tmp_path):
    b = Banco(tmp_path)
    try:
        _rapido(b, 30)
        mec = _cli(b, "Mecánica")
        cli = _cli(b, "Cliente", dx=4)
        lejos = _cli(b, "Lejos", en="taller_playa")
        _de_turno(b, mec)
        # no se puede estar de turno lejos del taller
        lejos.enviar({"t": "taller", "que": "guardia", "modo": "taller", "lugar": TALLER})
        assert _taller(lejos, que="no", para="guardia")
        vid = _coche(b, cli, 70)
        # el coche de otro, no
        lejos.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 10, "max": 100})
        assert _taller(lejos, que="no", para="pedir")
        # un coche sano, no
        cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 100, "max": 100})
        assert "nada que arreglar" in _taller(cli, que="no", para="pedir")["motivo"]
        # decir más salud de la que tiene un coche aparcado no lo arregla; decir una salud máxima disparatada, tampoco
        cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 70, "max": 99999})
        cola = _taller(cli, que="en_cola")
        assert cola["dano"] < 100
        tid = _taller(mec, que="coche")["trabajo"]
        # quien no está de turno allí no lo coge
        lejos.enviar({"t": "taller", "que": "coger", "trabajo": tid})
        assert _taller(lejos, que="no", para="coger")
        mec.enviar({"t": "taller", "que": "coger", "trabajo": tid})
        _taller(mec, que="partes")
        averia = b.hacer(lambda: b.srv.tl_trabajos[tid]["averia"])
        mec.enviar({"t": "taller", "que": "diagnostico", "trabajo": tid, "averia": averia})
        _taller(cli, que="diagnostico")
        b.hacer(lambda: b.srv.tl_trabajos[tid].update(t_paso=b.srv._tl_ahora() - 60))
        mec.enviar({"t": "taller", "que": "paso", "trabajo": tid, "n": 0})
        _taller(mec, que="paso", n=0)
        mec.enviar({"t": "taller", "que": "paso", "trabajo": tid, "n": 1})          # nada más acabar el anterior: demasiado deprisa
        assert "despacio" in _taller(mec, que="no", para="paso")["motivo"]
        # un tercero no puede mandar pasos de un coche que no es suyo
        lejos.cola.clear()                                  # los avisos de antes no cuentan: solo lo que conteste a este paso
        lejos.enviar({"t": "taller", "que": "paso", "trabajo": tid, "n": 1})
        assert lejos.nada("taller", 0.5)
        assert b.hacer(lambda: b.srv.tl_trabajos[tid]["hechos"]) == 1
    finally:
        b.parar()


def test_si_el_mecanico_se_va_el_cliente_recupera_su_dinero(tmp_path):
    b = Banco(tmp_path)
    try:
        _rapido(b)
        mec = _cli(b, "Mecánica")
        cli = _cli(b, "Cliente", dx=4)
        _de_turno(b, mec)
        vid = _coche(b, cli, 50)
        cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 50, "max": 100})
        cola = _taller(cli, que="en_cola")
        tid = _taller(mec, que="coche")["trabajo"]
        mec.enviar({"t": "taller", "que": "coger", "trabajo": tid})
        assert cli.leer("cobro")["n"] == cola["precio"]
        mec.enviar({"t": "taller", "que": "guardia", "modo": None})              # deja el turno con el coche dentro
        assert "a medias" in _taller(cli, que="espera")["motivo"]
        b.hacer(lambda: b.srv.talleres_paso())                                   # y no queda nadie de turno
        assert "como siempre" in _taller(cli, que="cancelado")["motivo"]
        devuelto = cli.leer("taller_paga")
        assert devuelto["n"] == cola["precio"] and devuelto["devuelto"]
    finally:
        b.parar()


def test_sin_mecanicos_jugadores_el_taller_repara_como_siempre(tmp_path):
    b = Banco(tmp_path)
    try:
        cli = _cli(b, "Cliente")
        vid = _coche(b, cli, 40)
        cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 40, "max": 100})
        assert "como siempre, sin esperas" in _taller(cli, que="no", para="pedir")["motivo"]
        assert cli.ok["servidor"]["talleres"] is True
    finally:
        b.parar()
    b = Banco(tmp_path / "otro", mecanicos_jugadores="no")                   # el dueño lo ha quitado
    try:
        cli = _cli(b, "Cliente")
        assert cli.ok["servidor"]["talleres"] is False
        cli.enviar({"t": "taller", "que": "guardia", "modo": "taller", "lugar": TALLER})
        assert "reparan como siempre" in _taller(cli, que="no")["motivo"]
    finally:
        b.parar()


def test_un_juego_anterior_no_recibe_nada_del_taller(tmp_path):
    b = Banco(tmp_path)
    try:
        mec = _cli(b, "Mecánica")
        _de_turno(b, mec)
        viejo = Cli(b, "Viejo", sabe=SABE[:-1])
        viejo.estado(mapa="puerto_bravo", x=135.0, y=532.5)
        assert viejo.nada("taller", 0.5)
        viejo.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": 1})
        assert viejo.nada("taller", 0.3)
    finally:
        b.parar()


def test_el_cliente_que_se_va_del_taller_anula_la_espera(tmp_path):
    b = Banco(tmp_path)
    try:
        mec = _cli(b, "Mecánica")
        cli = _cli(b, "Cliente", dx=4)
        _de_turno(b, mec)
        vid = _coche(b, cli, 40)
        cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 40, "max": 100})
        _taller(cli, que="en_cola")
        cli.estado(mapa="puerto_bravo", x=600.0, y=100.0, v="utilitario")         # se va con el coche
        assert hasta_srv(b, lambda: b.srv.vehiculos[vid]["x"] == 600.0)
        b.hacer(lambda: b.srv.talleres_paso())
        assert "se ha llevado su coche" in _taller(mec, que="cancelado")["motivo"]
        assert cli.nada("cobro", 0.3)
    finally:
        b.parar()


# ====================================================================== 3. trabajar juntos
def test_dos_mecanicos_se_reparten_una_reparacion_grande_y_su_paga(tmp_path):
    b = Banco(tmp_path)
    try:
        _rapido(b)
        m1 = _cli(b, "Ana")
        m2 = _cli(b, "Berto", dx=2)
        cli = _cli(b, "Cliente", dx=4)
        _de_turno(b, m1)
        _de_turno(b, m2)
        vid = _coche(b, cli, 20)                                              # 80 por ciento de daño: grande
        cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 20, "max": 100})
        precio = _taller(cli, que="en_cola")["precio"]
        tid = _taller(m1, que="coche")["trabajo"]
        _taller(m2, que="coche")
        m1.enviar({"t": "taller", "que": "coger", "trabajo": tid})
        _taller(m1, que="partes")
        fuera = _taller(m2, que="fuera")
        assert fuera["por"] == "Ana"
        t = b.hacer(lambda: dict(b.srv.tl_trabajos[tid]))
        assert t["grande"]
        m1.enviar({"t": "taller", "que": "diagnostico", "trabajo": tid, "averia": t["averia"]})
        _taller(cli, que="diagnostico")
        m1.enviar({"t": "taller", "que": "paso", "trabajo": tid, "n": 0})
        _taller(m1, que="paso", n=0)
        m2.enviar({"t": "taller", "que": "unirse", "trabajo": tid})
        p2 = _taller(m2, que="partes")
        p1 = _taller(m1, que="partes")
        assert p1["partes"] == p2["partes"] and p2["diag"] and p2["hechos"] == 1
        mios1, mios2 = p1["partes"][str(m1.id)], p1["partes"][str(m2.id)]
        assert sorted(mios1 + mios2) == list(range(1, t["pasos"])) and mios2[0] == 2 and mios1[0] == 1
        assert _taller(cli, que="ayuda")["mecanico"] == "Berto"
        m1.enviar({"t": "taller", "que": "paso", "trabajo": tid, "n": 2})          # ese no es suyo
        assert _taller(m1, que="no", para="paso")
        for n in range(1, t["pasos"]):
            quien = m1 if n in mios1 else m2
            quien.enviar({"t": "taller", "que": "paso", "trabajo": tid, "n": n})
            for c in (m1, m2, cli):
                _taller(c, que="paso", n=n)
        m2.enviar({"t": "taller", "que": "listo", "trabajo": tid})
        pa, pb = m1.leer("taller_paga"), m2.leer("taller_paga")
        assert pa["n"] + pb["n"] == precio
        diag = b.hacer(lambda: b.srv._tl_aj("parte_diagnostico"))
        u1, u2 = 1 + len(mios1) + diag, len(mios2)
        assert pa["parte"] == u1 and pb["parte"] == u2 and pa["de"] == u1 + u2
        assert abs(pa["n"] - precio * u1 / (u1 + u2)) <= 1
        assert _taller(cli, que="listo")["salud"] == 100
    finally:
        b.parar()


def test_a_un_trabajo_pequeno_no_se_une_nadie(tmp_path):
    b = Banco(tmp_path)
    try:
        m1 = _cli(b, "Ana")
        m2 = _cli(b, "Berto", dx=2)
        cli = _cli(b, "Cliente", dx=4)
        _de_turno(b, m1)
        _de_turno(b, m2)
        vid = _coche(b, cli, 85)
        cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 85, "max": 100})
        tid = _taller(m1, que="coche")["trabajo"]
        m1.enviar({"t": "taller", "que": "coger", "trabajo": tid})
        _taller(m1, que="partes")
        m2.enviar({"t": "taller", "que": "unirse", "trabajo": tid})
        assert "pequeño" in _taller(m2, que="no", para="unirse")["motivo"]
    finally:
        b.parar()


# ====================================================================== 2. avisos de avería
def test_un_aviso_de_averia_lo_acepta_un_mecanico_y_lo_arregla_en_la_carretera(tmp_path):
    b = Banco(tmp_path)
    try:
        g = Cli(b, "Grúa", sabe=SABE)
        g.estado(mapa="puerto_bravo", x=300.0, y=300.0)
        g.enviar({"t": "taller", "que": "guardia", "modo": "grua"})
        r = Cli(b, "Rota", sabe=SABE)
        r.estado(mapa="puerto_bravo", x=500.0, y=300.0)
        r.pos = ("puerto_bravo", 500.0, 300.0)
        assert _taller(r, que="mecanicos", grua=1)
        vid = _coche(b, r, 60)                                              # 40 por ciento: se arregla allí
        r.enviar({"t": "taller", "que": "auxilio", "id": vid, "salud": 60, "max": 100})
        enviado = _taller(r, que="aviso_enviado")
        assert enviado["mecanicos"] == 1 and enviado["paga"] == b.srv.tl_paga_auxilio(40)
        aviso = _taller(g, que="aviso")
        assert aviso["nombre"] == "Rota" and aviso["x"] == 500.0
        g.enviar({"t": "taller", "que": "aceptar", "aviso": aviso["aviso"]})
        assert r.leer("cobro")["n"] == enviado["paga"]
        assert _taller(r, que="aceptado")["mecanico"] == "Grúa"
        tuyo = _taller(g, que="tuyo")
        # desde lejos no se arregla
        g.enviar({"t": "taller", "que": "arreglado", "aviso": tuyo["aviso"], "averia": tuyo["averia"]})
        assert "al lado" in _taller(g, que="no", para="arreglado")["motivo"]
        g.estado(mapa="puerto_bravo", x=505.0, y=300.0)
        assert hasta_srv(b, lambda: _j(b, g).x == 505.0)
        b.hacer(lambda: b.srv.tl_avisos[tuyo["aviso"]].update(t0=b.srv._tl_ahora() - 60))
        g.enviar({"t": "taller", "que": "arreglado", "aviso": tuyo["aviso"], "averia": tuyo["averia"]})
        assert g.leer("taller_paga")["n"] == enviado["paga"]
        fin = _taller(r, que="auxilio_fin")
        assert fin["como"] == "arreglado" and fin["salud"] == 100
    finally:
        b.parar()


def test_una_averia_grande_se_remolca_a_un_taller(tmp_path):
    b = Banco(tmp_path)
    try:
        g = Cli(b, "Grúa", sabe=SABE)
        g.estado(mapa="puerto_bravo", x=500.0, y=305.0)
        g.enviar({"t": "taller", "que": "guardia", "modo": "grua"})
        r = Cli(b, "Rota", sabe=SABE)
        r.estado(mapa="puerto_bravo", x=500.0, y=300.0)
        r.pos = ("puerto_bravo", 500.0, 300.0)
        vid = _coche(b, r, 20)                                              # 80 por ciento: grande
        r.enviar({"t": "taller", "que": "auxilio", "id": vid, "salud": 20, "max": 100})
        enviado = _taller(r, que="aviso_enviado")
        aviso = _taller(g, que="aviso")
        g.enviar({"t": "taller", "que": "aceptar", "aviso": aviso["aviso"]})
        tuyo = _taller(g, que="tuyo")
        assert r.leer("cobro")["n"] == enviado["paga"]
        b.hacer(lambda: b.srv.tl_avisos[tuyo["aviso"]].update(t0=b.srv._tl_ahora() - 60))
        g.enviar({"t": "taller", "que": "arreglado", "aviso": tuyo["aviso"], "averia": tuyo["averia"]})
        assert "remolcarlo" in _taller(g, que="no", para="arreglado")["motivo"]
        g.enviar({"t": "taller", "que": "remolcar", "aviso": tuyo["aviso"]})        # su dueño va dentro
        assert "Bájate" in _taller(r, que="bajate")["motivo"]
        _taller(g, que="no", para="remolcar")
        r.enviar({"t": "veh_dejar", "id": vid, "x": 500.0, "y": 300.0, "salud": 20})
        r.estado(mapa="puerto_bravo", x=502.0, y=300.0)
        assert hasta_srv(b, lambda: b.srv.vehiculos[vid]["por"] is None)        # los dos juegos van por conexiones distintas
        g.enviar({"t": "taller", "que": "remolcar", "aviso": tuyo["aviso"]})        # a pie no se remolca
        assert "grúa" in _taller(g, que="no", para="remolcar")["motivo"]
        g.estado(mapa="puerto_bravo", x=500.0, y=305.0, v="grua")
        assert hasta_srv(b, lambda: _j(b, g).veh == "grua")
        g.enviar({"t": "taller", "que": "remolcar", "aviso": tuyo["aviso"]})
        assert _taller(g, que="enganchado")
        assert r.leer("cobro")["n"] == enviado["remolque"] - enviado["paga"]
        assert _taller(r, que="remolcado")
        assert b.hacer(lambda: vid not in b.srv.vehiculos)
        g.enviar({"t": "taller", "que": "entregar", "aviso": tuyo["aviso"], "lugar": TALLER})      # aún no ha llegado
        assert _taller(g, que="no", para="entregar")
        l = _lugar()
        g.estado(mapa=l["m"], x=l["x"], y=l["y"], v="grua")
        assert hasta_srv(b, lambda: _j(b, g).x == l["x"])
        g.enviar({"t": "taller", "que": "entregar", "aviso": tuyo["aviso"], "lugar": TALLER})
        assert g.leer("taller_paga")["n"] == enviado["remolque"]
        fin = _taller(r, que="auxilio_fin")
        assert fin["como"] == "remolcado" and fin["lugar"] == TALLER
        v = b.hacer(lambda: dict(b.srv.vehiculos[vid]))
        assert v["salud"] == 100 and v["x"] == l["x"] and v["por"] is None
    finally:
        b.parar()


def test_si_nadie_acepta_el_aviso_sigue_la_grua_de_siempre(tmp_path):
    b = Banco(tmp_path, aviso_espera=5)
    try:
        r = Cli(b, "Rota", sabe=SABE)
        r.estado(mapa="puerto_bravo", x=500.0, y=300.0)
        r.pos = ("puerto_bravo", 500.0, 300.0)
        vid = _coche(b, r, 30)
        r.enviar({"t": "taller", "que": "auxilio", "id": vid, "salud": 30, "max": 100})
        assert "ningún jugador de mecánico" in _taller(r, que="nadie")["motivo"]
        g = Cli(b, "Grúa", sabe=SABE)
        g.estado(mapa="puerto_bravo", x=300.0, y=300.0)
        g.enviar({"t": "taller", "que": "guardia", "modo": "grua"})
        assert hasta_srv(b, lambda: _j(b, g).id in b.srv.tl_guardia)
        r.enviar({"t": "taller", "que": "auxilio", "id": vid, "salud": 30, "max": 100})
        assert _taller(r, que="aviso_enviado")["espera"] == 5              # la opción del servidor manda
        aviso = _taller(g, que="aviso")
        b.hacer(lambda: b.srv.tl_avisos[aviso["aviso"]].update(t0=b.srv._tl_ahora() - 10))
        b.hacer(lambda: b.srv.talleres_paso())
        assert "grúa de siempre" in _taller(r, que="nadie")["motivo"]
        assert _taller(g, que="aviso_fuera")
        assert r.nada("cobro", 0.3)
        # un coche sano no pide asistencia
        r.enviar({"t": "taller", "que": "auxilio", "id": vid, "salud": 95, "max": 100})
        assert _taller(r, que="no", para="auxilio")
    finally:
        b.parar()


def test_quien_no_quiere_avisos_no_los_recibe(tmp_path):
    b = Banco(tmp_path)
    try:
        mec = _cli(b, "Mecánica")
        mec.enviar({"t": "taller", "que": "guardia", "modo": "taller", "lugar": TALLER, "avisos": False})
        assert hasta_srv(b, lambda: b.srv._tl_de_turno(_j(b, mec), TALLER))
        r = _cli(b, "Rota", dx=6)
        vid = _coche(b, r, 30)
        r.enviar({"t": "taller", "que": "auxilio", "id": vid, "salud": 30, "max": 100})
        assert _taller(r, que="nadie")
    finally:
        b.parar()


# ====================================================================== el juego de verdad, conectado
def _limpia(p):
    for k, v in dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada").items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.j.dinero = 5000
    p.personas = []
    p.t_poblar = 1e9


def _en_taller(p, dx=0.0, lugar=TALLER):
    l = p.lugares[lugar]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.teletransportar(l.x + dx, l.y)
    return l


def _visto(bc, p, a, b):
    """Espera a que el servidor sepa dónde está este jugador."""
    x, y = p.pos()
    assert hasta(lambda: any(o.nombre == p.red.nombre and o.mapa == p.mundo.id and abs(o.x - x) < 2 and abs(o.y - y) < 2
                             for o in bc.srv.jugadores.values()), a, b)


def _coche_danado(p, a, b, salud=40.0, modelo="sedan"):
    x, y = p.pos()
    v = p.crear_vehiculo(modelo, x, y, 0, "aparcado")
    v.cerrado = False
    p._subir(v, True, callar=True)
    assert hasta(lambda: getattr(v, "id_red", None) is not None, a, b)
    v.salud = v.salud_max * salud / 100.0
    return v


def _turno(p, l):
    pant = menus_taller.turno_empleado(p, l)
    t = pant.turno
    t.coche, t.tarea = None, None                                # el coche del barrio, fuera: que entre el del otro jugador
    return pant, t


def _paso_red(t, c):
    """Un paso de un coche de otro jugador: la pieza si toca, el elevador si hace falta, y el paso."""
    av = c["averia"]
    if t.mano != av["herramienta"]:
        t.coger_herramienta(av["herramienta"])
    if av["requiere"] == "elevador" and t.tiene("elevador") and not t.elevado:
        t.elevar()
    if c["fase"] == "montar" and c["montados"] == 0 and t.pieza_mano != av["pieza"]:
        t.coger_pieza(av["pieza"])
    return t.hacer_paso(str(c["desmontados"] if c["fase"] == "desmontar" else c["montados"]))


def test_en_el_juego_un_mecanico_arregla_el_coche_de_otro_jugador(dos, banco):
    a, b = dos
    pa, pb = entrar(a, banco, "Ana"), entrar(b, banco, "Blas")
    _rapido(banco)
    for p in (pa, pb):
        _limpia(p)
    l = _en_taller(pa)
    _visto(banco, pa, a, b)
    _en_taller(pb, dx=5)
    _visto(banco, pb, a, b)
    v = _coche_danado(pb, a, b, 40)
    # sin nadie de turno: el menú del taller lo dice, y se repara como siempre
    assert hasta(lambda: pb.tlr_activo(), a, b)
    textos = [o.texto for o in pb.tlr_opciones_taller(l, v)]
    assert textos and textos[0].startswith("Ningún jugador trabaja ahora aquí de mecánico")
    pant, t = _turno(pa, l)
    assert hasta(lambda: pb.tlr_mecanicos_en(l) == ["Ana"], a, b)
    textos = [o.texto for o in pb.tlr_opciones_taller(l, v)]
    assert textos[0].startswith("Que te lo arregle Ana, de turno aquí: 60 por ciento de daño")
    pb.tlr_pedir(l, v)
    assert hasta(lambda: pb.tlr()["cliente"] is not None and pa.tlr()["coches"], a, b)
    precio = pb.tlr()["cliente"]["precio"]
    assert "lo cogerá en cuanto pueda" in b.dicho() and "Llega Blas, otro jugador" in a.dicho()
    dinero_b = pb.j.dinero
    a.tecla(pygame.K_RETURN)                                     # Intro: va a por el coche
    assert hasta(lambda: t.coche is not None and t.coche.get("red"), a, b), (a.dicho()[-400:], a.app.pila[-1], pa.tlr())
    assert hasta(lambda: pb.j.dinero == dinero_b - precio and pb.tlr()["cliente"]["estado"] == "taller", a, b)
    assert "coge tu" in b.dicho() or "se sube a tu" in b.dicho()
    # el diagnóstico de oído, como siempre; acertar se lo dice al cliente y no hay presupuesto que discutir
    c = t.coche
    assert "Blas, otro jugador" in t.sintoma_txt()
    texto = t.diagnosticar(c["averia"]["id"])
    assert "El precio lo ha puesto el servidor" in texto and c["fase"] == "desmontar"
    assert hasta(lambda: pb.tlr()["cliente"]["averia"] == c["averia"]["id"], a, b)
    dinero_a = pa.j.dinero
    while c["fase"] in ("desmontar", "montar"):
        g = t._global(c)
        _paso_red(t, c)
        assert hasta(lambda: t._global(c) > g, a, b), (g, a.dicho()[-200:])
    if t.elevado:
        t.elevar()
    assert "Van " in b.dicho()
    t.probar_y_entregar()
    assert t.coche is None and t.contentos >= 1
    assert hasta(lambda: v.salud == v.salud_max and pa.j.dinero == dinero_a + precio, a, b)
    assert "como nuevo" in b.dicho() and "El servidor te paga" in a.dicho()
    pant.terminar()
    assert hasta(lambda: not banco.srv.tl_guardia, a, b)           # fuera del turno, ya no está de mecánico


def test_en_el_juego_dos_mecanicos_trabajan_juntos(dos, banco):
    a, b = dos
    pa, pb = entrar(a, banco, "Ana"), entrar(b, banco, "Blas")
    _rapido(banco)
    for p in (pa, pb):
        _limpia(p)
    l = _en_taller(pa)
    _visto(banco, pa, a, b)
    _en_taller(pb, dx=3)
    _visto(banco, pb, a, b)
    pant_a, ta = _turno(pa, l)
    pant_b, tb = _turno(pb, l)
    cli = Cli(banco, "Clara", sabe=SABE)
    lg = _lugar()
    cli.estado(mapa=lg["m"], x=lg["x"] + 6, y=lg["y"])
    cli.pos = (lg["m"], lg["x"] + 6, lg["y"])
    vid = _coche(banco, cli, 15)
    assert hasta(lambda: len(banco.srv.tl_guardia) == 2, a, b)
    cli.enviar({"t": "taller", "que": "pedir", "lugar": TALLER, "id": vid, "salud": 15, "max": 100})
    precio = _taller(cli, que="en_cola")["precio"]
    assert hasta(lambda: pa.tlr()["coches"] and pb.tlr()["coches"], a, b)
    a.tecla(pygame.K_RETURN)
    assert hasta(lambda: ta.coche is not None and pb.tlr()["en_marcha"], a, b)
    ta.diagnosticar(ta.coche["averia"]["id"])
    b.tecla(pygame.K_j)                                          # J: ayudar a Ana
    m = b.app.pila[-1]
    assert m.opciones[0].texto.startswith("Ayudar a Ana con el")
    b.tecla(pygame.K_RETURN)
    assert hasta(lambda: tb.coche is not None and tb.coche["fase"] == "desmontar" and tb.coche["red"]["mios"]
                 and len(ta.coche["red"]["dueno"]) == len(tb.coche["red"]["dueno"])
                 and ta.coche["red"]["mios"].isdisjoint(tb.coche["red"]["mios"]), a, b)      # el reparto llega a los dos en paquetes distintos
    assert "Te unes a Ana" in b.dicho()
    dinero_a, dinero_b = pa.j.dinero, pb.j.dinero
    while ta.coche is not None and ta.coche["fase"] in ("desmontar", "montar"):
        g = ta._global(ta.coche)
        t, otro = (ta, tb) if g in ta.coche["red"]["mios"] else (tb, ta)
        assert "le toca a" in _paso_red(otro, otro.coche)          # el paso del compañero no es tuyo
        _paso_red(t, t.coche)
        assert hasta(lambda: ta._global(ta.coche) > g and tb._global(tb.coche) > g, a, b), (g, b.dicho()[-300:])
    for t in (ta, tb):
        if t.elevado:
            t.elevar()
    ta.probar_y_entregar()
    assert hasta(lambda: tb.coche is None and pa.j.dinero > dinero_a and pb.j.dinero > dinero_b, a, b)
    assert pa.j.dinero - dinero_a + pb.j.dinero - dinero_b == precio
    assert "Tu parte del trabajo" in b.dicho()
    assert _taller(cli, que="listo")["salud"] == 100
    pant_a.terminar()
    pant_b.terminar()


def test_en_el_juego_un_aviso_de_averia_desde_el_movil(dos, banco):
    a, b = dos
    pa, pb = entrar(a, banco, "Ana"), entrar(b, banco, "Blas")
    _rapido(banco)
    for p in (pa, pb):
        _limpia(p)
    l = _en_taller(pa)
    _visto(banco, pa, a, b)
    pant, t = _turno(pa, l)
    assert hasta(lambda: banco.srv.tl_guardia, a, b)
    pb.teletransportar(l.x + 150, l.y)
    _visto(banco, pb, a, b)
    v = _coche_danado(pb, a, b, 60)
    textos = [o.texto for o in pb.tlr_opciones_movil()]
    assert any(x.startswith("Pedir un mecánico") for x in textos)
    dinero_b = pb.j.dinero
    pb.tlr_pedir_asistencia()
    assert hasta(lambda: pa.tlr()["avisos"], a, b)
    assert "Aviso de avería: Blas" in a.dicho() and "la A en el taller" in a.dicho()
    a.tecla(pygame.K_a)                                          # A: los avisos
    a.tecla(pygame.K_RETURN)
    assert hasta(lambda: pa.tlr()["auxilio"] is not None and pant not in a.app.pila, a, b)
    assert pa.gps is not None and "va de camino" in b.dicho()
    assert hasta(lambda: pb.j.dinero < dinero_b, a, b), (b.dicho()[-700:], dinero_b, pb.j.dinero)
    x, y = pb.pos()
    pa.teletransportar(x + 4, y)
    assert hasta(lambda: a.app.pila[-1] is not pa and "Llegas junto al" in a.dicho(), a, b)
    # el servidor comprueba que estás al lado: que sepa ya dónde está Ana (quien juega llega conduciendo, sin saltos)
    assert hasta(lambda: any(s.nombre == "Ana" and abs(s.x - pa.pos()[0]) < 1 and abs(s.y - pa.pos()[1]) < 1 for s in banco.srv.jugadores.values()), a, b)
    m = a.app.pila[-1]
    av = T.averia(pa.tlr()["auxilio"]["averia"])
    dinero_a = pa.j.dinero
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto == "Arreglarlo aquí: " + av["nombre"].lower())
    a.tecla(pygame.K_RETURN)
    assert hasta(lambda: v.salud == v.salud_max and pa.j.dinero > dinero_a, a, b), (a.dicho()[-300:], b.dicho()[-300:])
    assert pa.tlr()["auxilio"] is None and pb.tlr()["aviso_mio"] is None
    assert "te ha arreglado el coche" in b.dicho()


def test_en_el_juego_si_nadie_acepta_viene_la_grua_de_siempre(dos, banco):
    from juego.menus import Menu
    a, b = dos
    pa, pb = entrar(a, banco, "Ana"), entrar(b, banco, "Blas")
    for p in (pa, pb):
        _limpia(p)
    _visto(banco, pb, a, b)
    v = _coche_danado(pb, a, b, 50)
    pb.tlr_pedir_asistencia()
    assert hasta(lambda: isinstance(b.app.pila[-1], Menu), a, b)
    assert "Ahora no hay ningún jugador de mecánico" in b.dicho()
    m = b.app.pila[-1]
    assert m.opciones[0].texto.startswith("Que venga la grúa de siempre")
    dinero = pb.j.dinero
    coste = pb.tlr_coste_grua(v)
    b.tecla(pygame.K_RETURN)
    assert v.salud == v.salud_max and pb.j.dinero == dinero - coste


def test_en_un_servidor_anterior_no_aparece_nada(robot, tmp_path, monkeypatch):
    monkeypatch.setattr(nucleo, "FUNCIONES", tuple(f for f in nucleo.FUNCIONES if f != "talleres"))
    b = Banco(tmp_path)
    p = None
    try:
        p = entrar(robot, b, "Ana")
        robot.frames(10)
        assert not p.tlr_activo()
        l = p.lugares[TALLER]
        v = p.crear_vehiculo("sedan", l.x, l.y, 0, "aparcado")
        v.salud = 10
        assert p.tlr_opciones_taller(l, v) == [] and p.tlr_opciones_movil() == []
        _en_taller(p)
        pant, t = _turno(p, l)
        robot.frames(5)
        assert not b.srv.tl_guardia
        robot.tecla(pygame.K_a)
        assert "servidores en línea" in robot.dicho()
        pant.terminar()
    finally:
        if p is not None:
            p.sv_salir()
        b.parar()


def test_sin_conexion_todo_sigue_como_antes(robot):
    p = robot.nueva_partida()
    assert not p.tlr_activo() and p.tlr_opciones_movil() == []
    l = p.lugares[TALLER]
    v = p.crear_vehiculo("sedan", l.x, l.y, 0, "aparcado")
    v.salud = 10
    assert p.tlr_opciones_taller(l, v) == []
    t = menus_taller.Turno(p, l)
    assert t.nuevo_coche() and not t.coche.get("red")            # entra un coche del barrio, como siempre
    assert p.cfg["taller_avisos"] is True


def test_una_partida_antigua_carga_sin_nada_de_esto(robot):
    from juego.partida import Partida
    p = robot.nueva_partida()
    d = p.a_dict()
    d.pop("talleres", None)
    q = Partida(robot.app, guardado=d)
    assert q.tlr()["cliente"] is None and not q.tlr_activo()


def test_el_editor_tiene_la_seccion_de_mecanicos_entre_jugadores():
    from editor import esquema
    from juego import mundo as M
    assert any(s[0] == "talleres_en_linea" for s in esquema.SECCIONES)
    campos = {c["k"] for c in esquema.ESQUEMAS["ajuste_taller_red"]["campos"]}
    assert {"tarifa_base", "espera_aviso", "juntos_max", "frases_aviso", "frases_grua_siempre"} <= campos
    datos = M.cargar_datos()
    assert datos["talleres_en_linea"][0]["tarifa_punto"] == 6


def test_los_sonidos_nuevos_estan_en_todos_los_packs():
    import os
    from juego import catalogo_sonidos, rutas, sintesis
    nuevos = ("taller_aviso", "taller_aceptado", "taller_cliente", "taller_listo")
    S = sintesis.generar()
    assert set(nuevos) <= set(S) and sintesis.VERSION_CACHE >= 40 and len(S) == SONIDOS
    nombres = {n for lista in catalogo_sonidos.SONIDOS.values() for n, _, _ in lista}
    assert set(nuevos) <= nombres
    for carpeta in ("por_defecto", "alternativo", "envolvente", "realista", "retro"):
        archivos = set(sintesis.archivos_de(os.path.join(rutas.DATA, "sonidos", carpeta)))
        assert set(nuevos) <= archivos and len(archivos) == SONIDOS, carpeta
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack")
    assert set(nuevos) <= {os.path.splitext(f)[0] for f in os.listdir(genny)}
