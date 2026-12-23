"""1.8.9: los encargos entre jugadores en un servidor (servidor/encargos.py y juego/encargos_red.py). El depósito, los plazos y
el pago una sola vez, con clientes de mentira (algunos tramposos o de una versión anterior), y el juego de verdad por el otro
lado. Todo en local."""
import ast
import json
import os
import time

import pytest

from juego import config, encargos_red as R, mundo as M, rutas
from juego.entidades import Jugador
from servidor import encargos as E, nucleo, opciones
from test_servidor import Banco, Cli

SABE = ["social", E.SABE_ENCARGOS]


def _cli(b, nombre, dinero=5000, sabe=SABE):
    c = Cli(b, nombre, sabe=sabe)
    assert c.ok, c.rechazo
    c.estado(di=dinero)
    time.sleep(0.15)
    return c


def _so(c, que, espera=6.0, **campos):
    return c.leer("social", espera, filtro=lambda m: m.get("que") == que and all(m.get(k) == v for k, v in campos.items()))


def _fase(c, fase):
    return _so(c, "encargo", fase=fase)["e"]


def _pide(c, accion, ident):
    c.enviar({"t": "social", "que": "encargo", "accion": accion, "id": ident})


def _crea(c, n=1000, **mas):
    c.enviar(dict({"t": "social", "que": "encargo_crear", "tipo": "paquete", "n": n}, **mas))


def _nada(c, que):
    try:
        _so(c, que, 0.5)
    except AssertionError:
        return True
    return False


def _guarda(c, dinero, cobrados):
    """Lo que hace el juego al cobrar: manda su personaje, con el dinero y los números de los pagos cobrados."""
    c.enviar({"t": "guardar", "p": {"jugador": {"dinero": dinero, "banco": 0, "encargos_cobrados": cobrados}}, "ya": True})
    c.leer("guardado")


def _saldo(b, nombre):
    return b.hacer(lambda: b.srv.alm.cuenta_por_nombre(nombre)["saldo"])


def _st(b, clave):
    return b.hacer(lambda: json.loads(json.dumps(b.srv.so_st[clave])))


def _pasan(b, horas):
    b.reloj.t += horas * 3600
    b.hacer(lambda: b.srv.encargos_caducar(b.srv.ahora()) and b.srv._so_guardar())


def _abrir(tmp_path, **cfg):
    return Banco(tmp_path, **dict({"economia": "si", "saldo_inicial": 5000, "ganancia_hora": 0}, **cfg))


@pytest.fixture
def banco(tmp_path):
    b = _abrir(tmp_path)
    yield b
    b.parar()


def _hasta_hecho(b, a, c, n=1000):
    _crea(a, n)
    ident = _fase(a, "puesto")["id"]
    _pide(c, "acepta", ident)
    _fase(a, "aceptado")
    b.reloj.t += 600
    _pide(c, "termina", ident)
    _fase(a, "hecho")
    return ident


# ====================================================================== datos y opciones
def test_datos_opciones_y_python_3_8():
    with open(os.path.join(rutas.base(), "servidor", "encargos.py"), encoding="utf-8") as f:
        ast.parse(f.read(), feature_version=(3, 8))
    assert E.SABE_ENCARGOS in nucleo.FUNCIONES
    from juego import enlinea
    assert E.SABE_ENCARGOS in enlinea.SABE and R.SABE == E.SABE_ENCARGOS
    M.cargar_datos(traducir=False)
    out = R.para_servidor()
    M.restaurar_configuracion()
    assert out["encargos"] == {k: v[0] for k, v in E.AJ_ENCARGOS.items()}                       # los mismos de serie en los dos sitios
    assert [t[1] for t in out["tipos_encargo"]][:5] == [t[1] for t in E.TIPOS_SERIE]           # los de la 1.8.6, en su orden
    assert opciones.POR_CLAVE["encargos_jugadores"].defecto == "si" and opciones.POR_CLAVE["encargos_sin_respuesta"].defecto == "paga"
    assert config.POR_DEFECTO["encargos_avisos"] == "mios" and config.OPCIONES["encargos_avisos"] == ["todos", "mios", "nunca"]


# ====================================================================== de principio a fin
def test_de_principio_a_fin_y_cada_euro_en_su_sitio(banco):
    a, c = _cli(banco, "Ana"), _cli(banco, "Blas")
    ident = _hasta_hecho(banco, a, c)
    assert a.leer("cobro")["n"] == 1000
    a.enviar({"t": "social", "que": "encargos"})
    e = _so(a, "encargos")["lista"][0]
    assert e["mio"] and e["sin"] == "paga"
    _pide(a, "paga", ident)
    pago = _so(c, "pago")
    assert pago["n"] == 1000 and not pago["devuelto"]
    assert _saldo(banco, "Blas") in (None, 5000)                       # hasta que su juego no guarda, no es suyo
    _guarda(c, 6000, [pago["id"]])
    assert (_saldo(banco, "Ana"), _saldo(banco, "Blas")) == (4000, 6000)
    assert _st(banco, "encargos") == [] and _st(banco, "pagos") == {} and _st(banco, "entregas") == {}
    c.estado(di=6000)
    assert c.nada("saldo", 0.6)                                        # y no se le retira


def test_repetir_cualquier_mensaje_no_paga_dos_veces(banco):
    a, c = _cli(banco, "Ana"), _cli(banco, "Blas")
    ident = _hasta_hecho(banco, a, c)
    for _ in range(5):
        _pide(a, "paga", ident)
    pago = _so(c, "pago")
    assert _nada(c, "pago")
    for _ in range(4):
        _guarda(c, 6000, [pago["id"], "inventado"])
    assert _saldo(banco, "Blas") == 6000
    for accion in ("paga", "rechaza", "retira", "termina", "acepta", "deja", "borra", None):
        _pide(c, accion, ident)
        _pide(a, accion, ident)
    assert _nada(a, "pago") and _nada(c, "pago")


def test_un_juego_trucado_no_cobra_lo_suyo_ni_lo_de_otro(banco):
    a, c, malo = _cli(banco, "Ana"), _cli(banco, "Blas"), _cli(banco, "Malo")
    _crea(a, 1000)
    ident = _fase(a, "puesto")["id"]
    _pide(a, "acepta", ident)                                          # el suyo no
    _so(a, "no")
    _pide(malo, "paga", ident)
    _so(malo, "no")
    _pide(malo, "retira", ident)
    _so(malo, "no")
    _pide(c, "acepta", ident)
    _fase(a, "aceptado")
    _pide(c, "paga", ident)                                            # quien lo hace no se paga a sí mismo
    _so(c, "no")
    _pide(c, "termina", ident)                                         # ni dice que está hecho nada más aceptarlo
    assert "Acabas de aceptarlo" in _so(c, "no")["motivo"]
    _pide(a, "retira", ident)                                          # y quien paga ya no lo puede retirar
    assert "no se puede retirar" in _so(a, "no")["motivo"]
    banco.reloj.t += 600
    _pide(c, "termina", ident)
    _pide(a, "paga", ident)
    pago = _so(c, "pago")
    _guarda(malo, 999999, [pago["id"]])                                # dice que ha cobrado lo de otro, y que lleva una fortuna
    assert _saldo(banco, "Malo") == 5000
    _guarda(c, 999999, [pago["id"]])                                   # su pago, sí; lo demás, no
    assert _saldo(banco, "Blas") == 6000
    for n in (-500, 0, 1, 99, 10 ** 9, "x", None, 1e400):
        malo.enviar({"t": "social", "que": "encargo_crear", "tipo": "paquete", "n": n if n != 1e400 else "inf"})
        _so(malo, "no")
    malo.enviar({"t": "social", "que": "encargo_crear", "tipo": "lo que yo escriba", "n": 500})
    _so(malo, "no")
    assert _st(banco, "encargos") == []


def test_topes_por_jugador(banco):
    a, c = _cli(banco, "Ana"), _cli(banco, "Blas")
    ids = []
    for k in range(3):
        banco.hacer(lambda: banco.srv.so_t.clear())
        _crea(a, 100)
        ids.append(_fase(a, "puesto")["id"])
    banco.hacer(lambda: banco.srv.so_t.clear())
    _crea(a, 100)
    assert "Ya tienes 3 encargos puestos" in _so(a, "no")["motivo"]
    for i in ids[:2]:
        _pide(c, "acepta", i)
        _fase(c, "aceptas")
    _pide(c, "acepta", ids[2])
    assert "Ya tienes 2 encargos aceptados" in _so(c, "no")["motivo"]


# ====================================================================== los plazos
def test_retirar_y_caducar_devuelven_el_deposito_entero(banco):
    a = _cli(banco, "Ana")
    _crea(a, 700)
    _pide(a, "retira", _fase(a, "puesto")["id"])
    p1 = _so(a, "pago")
    assert p1["n"] == 700 and p1["devuelto"]
    _guarda(a, 5000, [p1["id"]])
    banco.hacer(lambda: banco.srv.so_t.clear())
    _crea(a, 800)
    _fase(a, "puesto")
    _pasan(banco, 49)
    _fase(a, "caducado")
    p2 = _so(a, "pago")
    _guarda(a, 5000, [p1["id"], p2["id"]])
    assert p2["n"] == 800 and _saldo(banco, "Ana") == 5000 and _st(banco, "encargos") == []


def test_no_hacerlo_a_tiempo_y_rechazarlo_dos_veces(banco):
    a, c = _cli(banco, "Ana"), _cli(banco, "Blas")
    _crea(a, 700)
    _pide(c, "acepta", _fase(a, "puesto")["id"])
    _fase(a, "aceptado")
    _pasan(banco, 25)
    _fase(c, "vencido")
    assert _so(a, "pago")["n"] == 700
    banco.hacer(lambda: banco.srv.so_t.clear())
    ident = _hasta_hecho(banco, a, c, 900)
    _pide(a, "rechaza", ident)
    _pide(a, "rechaza", ident)                                         # repetido: no cuenta como la segunda vez
    assert _fase(c, "rechazado")["ultimo_no"]
    assert "todavía no está dado por hecho" in _so(a, "no")["motivo"]
    banco.reloj.t += 600
    _pide(c, "termina", ident)
    _fase(a, "hecho")
    _pide(a, "rechaza", ident)
    _fase(c, "cerrado")
    assert _so(a, "pago")["n"] == 900 and _nada(c, "pago")
    rep = _st(banco, "encargos_rep")
    assert sorted((r["negados"], r["fallados"]) for r in rep.values()) == [(0, 1), (1, 0)]


@pytest.mark.parametrize("modo,quien,de", [("paga", 1001, 0), ("devuelve", 0, 1001), ("mitad", 500, 501)])
def test_si_quien_paga_no_contesta(tmp_path, modo, quien, de):
    b = _abrir(tmp_path, encargos_sin_respuesta=modo)
    try:
        a, c = _cli(b, "Ana"), _cli(b, "Blas")
        _crea(a, 1001)
        ident = _fase(a, "puesto")["id"]
        _pide(c, "acepta", ident)
        assert _fase(c, "aceptas")["sin"] == modo and _fase(a, "aceptado")["sin"] == modo      # se dice a los dos
        b.hacer(lambda: b.srv.cfg.update(encargos_sin_respuesta="paga" if modo != "paga" else "devuelve"))       # cambiar la opción no cambia el trato
        b.reloj.t += 600
        _pide(c, "termina", ident)
        assert 71 * 3600 < _fase(a, "hecho")["queda_seg"] <= 72 * 3600
        _pasan(b, 71)
        assert _nada(c, "pago")
        _pasan(b, 2)
        for cli, n in ((c, quien), (a, de)):
            assert (_so(cli, "pago")["n"] == n) if n else _nada(cli, "pago")
        assert _st(b, "encargos") == []
    finally:
        b.parar()


# ====================================================================== cortes, reinicios y versiones anteriores
def test_un_corte_justo_al_pagar_no_lo_pierde_ni_lo_repite(tmp_path):
    b = _abrir(tmp_path)
    a, c = _cli(b, "Ana"), _cli(b, "Blas")
    ident = _hasta_hecho(b, a, c)
    _pide(a, "paga", ident)
    pago = _so(c, "pago")
    c.s.close()                                                        # se corta con el pago recibido y sin guardar
    time.sleep(0.3)
    b.parar()                                                          # y además el servidor se reinicia
    b = _abrir(tmp_path)
    try:
        c = _cli(b, "Blas", dinero=6000)                               # vuelve con lo que tenía en memoria, ya cobrado
        otra = _so(c, "pago")
        assert otra["id"] == pago["id"] and otra["n"] == 1000
        assert c.nada("saldo", 0.6)                                    # no se lo retira antes de que lo diga
        assert b.hacer(lambda: b.srv.jugadores[c.id].dinero) == 5000   # pero mientras tanto no lo puede gastar: no sale dos veces
        _guarda(c, 6000, [pago["id"]])
        assert _saldo(b, "Blas") == 6000 and _st(b, "pagos") == {}
        c.s.close()
        time.sleep(0.3)
        c = _cli(b, "Blas", dinero=6000)
        assert _nada(c, "pago")
    finally:
        b.parar()


def test_lo_que_pasa_estando_fuera_se_cuenta_y_se_cobra_al_volver(tmp_path):
    b = _abrir(tmp_path)
    a, c = _cli(b, "Ana"), _cli(b, "Blas")
    ident = _hasta_hecho(b, a, c)
    c.s.close()
    a.s.close()
    time.sleep(0.3)
    a = _cli(b, "Ana", dinero=4000)
    assert _so(a, "encargos_avisos")["lista"][0]["fase"] == "hecho"    # se le recuerda que espera su respuesta
    _pide(a, "paga", ident)
    _fase(a, "pagas")
    b.parar()
    b = _abrir(tmp_path)
    try:
        assert _so(_cli(b, "Blas"), "pago")["n"] == 1000
    finally:
        b.parar()


def test_lo_que_el_servidor_esta_parado_no_cuenta_para_los_plazos(tmp_path):
    b = _abrir(tmp_path)
    a = _cli(b, "Ana")
    _crea(a, 500)
    _fase(a, "puesto")
    t = b.reloj.t
    b.parar()
    b = _abrir(tmp_path)
    try:
        def tras_parada():
            st = b.srv.alm.meta("social")
            b.reloj.t = t + 100 * 3600
            b.srv.encargos_iniciar(st)
            return b.srv.so_st["encargos"][0]["fin"] - b.srv.ahora()
        assert 47 * 3600 < b.hacer(tras_parada) <= 48 * 3600 + 5
    finally:
        b.parar()


def test_un_juego_anterior_sigue_con_sus_contratos_y_no_oye_lo_nuevo(banco):
    a, viejo = _cli(banco, "Ana"), _cli(banco, "Viejo", sabe=["social"])
    _crea(a, 300)
    _fase(a, "puesto")
    assert _nada(viejo, "encargo")
    banco.hacer(lambda: banco.srv.so_t.clear())
    _crea(a, 1000, para="Viejo")
    assert _so(viejo, "cm_contrato")["n"] == 1000
    viejo.enviar({"t": "social", "que": "cm"})
    contratos = _so(viejo, "cm")["e"]["contratos"]
    assert [(x["estado"], x["para_n"]) for x in contratos] == [("ofrecido", "Viejo")]              # solo lo suyo
    viejo.enviar({"t": "social", "que": "cm_contrato", "accion": "aceptar", "id": contratos[0]["id"]})
    _fase(a, "aceptado")
    banco.reloj.t += 600
    viejo.enviar({"t": "social", "que": "cm_contrato", "accion": "hecho", "id": contratos[0]["id"]})       # su menú, en uno aceptado, manda «hecho»
    _fase(a, "hecho")
    _pide(a, "paga", contratos[0]["id"])
    assert viejo.leer("social_paga")["n"] == 1000                      # como siempre, y no el mensaje nuevo
    viejo.estado(di=6000)
    time.sleep(0.3)
    assert banco.hacer(lambda: banco.srv.jugadores[viejo.id].saldo) == 6000


def test_los_contratos_guardados_de_la_186_pasan_a_encargos(tmp_path):
    b = _abrir(tmp_path)
    a, c = _cli(b, "Ana"), _cli(b, "Blas")

    def antiguos():
        ca, cb = b.srv.jugadores[a.id].cuenta, b.srv.jugadores[c.id].cuenta
        base = {"de": ca, "de_n": "Ana", "para": cb, "para_n": "Blas", "n": 1000, "que": "vigilar un local"}
        b.srv._cm()["contratos"] = [dict(base, id=1, estado="ofrecido"), dict(base, id=2, estado="aceptado"), {"roto": 1}]
        b.srv.so_st["comunidad"]["fondo"] = 77
        b.srv._so_guardar()
    b.hacer(antiguos)
    b.parar()
    b = _abrir(tmp_path)
    try:
        assert [(e["estado"], e["n"], e["para_n"]) for e in _st(b, "encargos")] == [("abierto", 1000, "Blas"), ("aceptado", 1000, "Blas")]
        assert _st(b, "comunidad")["contratos"] == [] and _st(b, "comunidad")["fondo"] == 77
    finally:
        b.parar()


def test_con_la_opcion_quitada_no_hay_nuevos_y_los_que_hay_se_acaban(banco):
    a, c = _cli(banco, "Ana"), _cli(banco, "Blas")
    ident = _hasta_hecho(banco, a, c)
    banco.hacer(lambda: banco.srv.cfg.update(encargos_jugadores="no"))
    _crea(a, 500)
    assert "no hay encargos" in _so(a, "no")["motivo"]
    _pide(a, "paga", ident)
    assert _so(c, "pago")["n"] == 1000


# ====================================================================== el juego
class RedFalsa:
    conectado = True
    nombre = "Yo"
    cifrado = True

    def __init__(self):
        self.enviado = []

    def enviar(self, m):
        self.enviado.append(m)


def _en_servidor(p, funciones=("social", R.SABE)):
    p.red, p.en_servidor = RedFalsa(), True
    p.sv = {"funciones": list(funciones), "veh_pend": {}, "vehs": {}, "info": {}, "id": 1}
    p.so()["info"] = {"lonja": True, "articulos": [], "frases": []}
    return p


def _menu(robot):
    return robot.app.pila[-1]


def _pulsa(robot, texto):
    next(o for o in _menu(robot).opciones if texto in o.texto).accion()


E_BASE = {"id": 4, "que": "vigilar un local", "donde": "Puerto Bravo", "n": 1000, "estado": "abierto", "de": "Ana", "para": "", "quien": "", "mio": False, "lo_hago": False,
          "para_mi": False, "queda_seg": 7200, "sin": "mitad", "falta_seg": 0, "rechazos": 0, "ultimo_no": False, "rep_de": {"pagados": 3, "negados": 1}, "rep_quien": {}}


def test_el_juego_cobra_cada_pago_una_vez_y_lo_guarda(robot):
    p = _en_servidor(robot.nueva_partida())
    dinero = p.j.dinero
    m = {"t": "social", "que": "pago", "id": "abc", "n": 1000, "motivo": "el encargo de Ana, vigilar un local", "devuelto": 0}
    p.sv_mensaje(m)
    assert p.j.dinero == dinero + 1000 and "1000 euros: el encargo de Ana" in robot.dicho().replace(".000", "000")
    guardado = p.red.enviado[-1]
    assert guardado["t"] == "guardar" and guardado["p"]["jugador"]["encargos_cobrados"] == ["abc"] and guardado["p"]["jugador"]["dinero"] == dinero + 1000
    p.sv_mensaje(m)                                                    # el servidor lo repite tras un corte: no se cobra, pero se le vuelve a decir
    assert p.j.dinero == dinero + 1000 and p.red.enviado[-1]["t"] == "guardar" and len(p.red.enviado) == 2
    j = Jugador()
    j.de_dict(json.loads(json.dumps(p.j.a_dict(), default=str)))
    assert j.encargos_red.cobrados == ["abc"]


def test_los_menus_y_las_acciones(robot):
    p = _en_servidor(robot.nueva_partida())
    from juego import menus_social
    p.so()["lonja"] = []
    menus_social.lonja(p)
    _pulsa(robot, "Encargos con depósito")
    assert p.red.enviado[-1] == {"t": "social", "que": "encargos"} and "Esperando" in _menu(robot).opciones[0].texto
    lista = [E_BASE, dict(E_BASE, id=5, mio=True, estado="hecho", quien="Blas", rep_quien={"cumplidos": 2, "fallados": 0}), dict(E_BASE, id=6, lo_hago=True, estado="aceptado")]
    p.sv_mensaje({"t": "social", "que": "encargos", "si": True, "lista": lista, "tipos": [["paquete", "llevar un paquete"]], "aj": {"paga_min": 100, "paga_max": 5000, "hacer_horas": 24}, "sin": "paga"})
    textos = [o.texto for o in _menu(robot).opciones]
    assert any("Ana: vigilar un local, por 1000 euros. Quedan 2 horas" in t.replace(".000", "000") for t in textos) and any("espera tu respuesta" in t for t in textos)
    assert not any("{" in t or "euros euros" in t for t in textos)
    _pulsa(robot, "Ana: vigilar")
    assert "Ha pagado 3 de 4 encargos" in _menu(robot).titulo and "mitad" in _menu(robot).titulo
    _pulsa(robot, "Aceptarlo")
    assert p.red.enviado[-1] == {"t": "social", "que": "encargo", "accion": "acepta", "id": 4}
    _pulsa(robot, "espera tu respuesta")
    _pulsa(robot, "Está hecho")
    assert p.red.enviado[-1]["accion"] == "acepta"                     # antes de pagar, pregunta
    _pulsa(robot, "Sí, está hecho")
    assert p.red.enviado[-1]["accion"] == "paga"
    _pulsa(robot, "Dejar un encargo")
    _pulsa(robot, "Llevar un paquete")
    _pulsa(robot, "Para cualquiera")
    _menu(robot).al_aceptar("250")
    assert {"t": "social", "que": "encargo_crear", "tipo": "paquete", "n": 250, "para": ""} in p.red.enviado


def test_lo_que_se_oye_segun_la_opcion(robot):
    p = _en_servidor(robot.nueva_partida())
    for modo, nuevo, mio in (("todos", True, True), ("mios", False, True), ("nunca", False, False)):
        p.cfg["encargos_avisos"] = modo
        for fase, oye in (("nuevo", nuevo), ("hecho", mio), ("aceptas", True)):
            robot.app.voz.registro.clear()
            p.sv_mensaje({"t": "social", "que": "encargo", "fase": fase, "e": dict(E_BASE, quien="Blas")})
            assert ("vigilar un local" in robot.dicho()) == oye, (modo, fase)
    robot.app.voz.registro.clear()
    p.sv_mensaje({"t": "social", "que": "encargo", "fase": "una_del_futuro", "e": E_BASE})
    p.sv_mensaje({"t": "social", "que": "encargos_avisos", "lista": [{"fase": "hecho", "e": dict(E_BASE, quien="Blas")}, {}, 3]})
    assert "Blas dice que ha hecho" not in robot.dicho()               # con «nunca», tampoco al volver


def test_en_un_servidor_anterior_lo_dice_y_no_falla(robot):
    p = _en_servidor(robot.nueva_partida(), funciones=("social",))
    from juego import comunidad_red, menus_social
    p.so()["lonja"] = []
    menus_social.lonja(p)
    lonja = _menu(robot)
    _pulsa(robot, "Encargos con depósito")
    assert "no tiene encargos entre jugadores" in robot.dicho() and _menu(robot) is lonja and p.red.enviado == []
    p.so()["cm"] = {"si": True, "contratos": []}
    comunidad_red.menu(p)
    assert any(o.texto.startswith("Contratos: 0") for o in _menu(robot).opciones)                     # allí, los contratos de siempre
