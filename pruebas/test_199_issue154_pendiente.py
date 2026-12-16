"""Issue 154, lo que quedó para la 1.8.7: las heridas entre jugadores, los destrozos de vehículos y las peleas con las bandas
de la calle, que arbitra el servidor; las carreras de caballos que el servidor repite con su semilla antes de pagar; el
botín de los bajos fondos (el sótano) en una escena privada que valora el servidor; y la frase que dice por qué algo no se
juega en un servidor, en lugar de que desaparezca sin más.

Lo de protocolo, con un servidor de verdad (Banco) y clientes de protocolo (Cli), como test_195_contenido_servidor.py; lo
del juego, con el juego abierto (robot) y, al final, el juego entero conectado a un servidor (entrar)."""
import random
import time

import pytest

from juego import azar_comun, bajos_fondos, caos, contenido, contenido_arbitro, ocio, ocio_juegos
from juego.menus import Menu
from servidor import contenido as SC
from test_195_contenido_en_linea import P, _perfil
from test_servidor import Banco, Cli, mundo

TECHO = {"v": 1, "caps": list(contenido.CAPACIDADES), "techo": {c: "comun" for c in contenido.CAPACIDADES}, "repite": list(contenido.REPITE)}
ECO = {"economia": "si", "ganancia_hora": 0, "saldo_inicial": 1000}


def nuevo(banco, nombre, techo=TECHO):
    """Un cliente de la 1.8.7: sabe de contenido, dice su techo y qué azar juega con la semilla del servidor."""
    return Cli(banco, nombre, sabe=["contenido", "social"], cn=techo)


def jug(banco, c):
    return banco.srv.jugadores[c.id]


def saldo_tras(banco, c, di, **mas):
    c.estado(di=di, **mas)
    time.sleep(0.25)
    return banco.hacer(lambda: jug(banco, c).saldo)


def cn(c, que, espera=4):
    return c.leer("cn", filtro=lambda x: x.get("que") == que, espera=espera)


# ------------------------------------------------------------------ el azar de los caballos, el mismo que sin conexión
def _campo_de_antes(rng, todos, n, margen_pct):
    """Cómo salían los caballos de cada carrera antes de pasar al azar compartido (ocio.carreras_del_dia de la 1.8.6)."""
    corredores = rng.sample(todos, n) if len(todos) >= n else list(todos)
    fuerzas = [max(1.0, float(c.get("velocidad", 70)) * rng.uniform(0.85, 1.15)) for c in corredores]
    pesos = [f ** 4 for f in fuerzas]
    margen = 1 - margen_pct / 100.0
    return [{"id": c["id"], "fuerza": f, "regularidad": float(c.get("regularidad", 60)), "prob": w / sum(pesos),
             "cuota": max(1.1, round((1 / (w / sum(pesos))) * margen * 2) / 2)} for c, f, w in zip(corredores, fuerzas, pesos)]


def _carrera_de_antes(corredores, rng, pasos=60):
    pos = {x["id"]: 0.0 for x in corredores}
    hist = []
    for k in range(pasos):
        for x in corredores:
            ruido = (100 - x["regularidad"]) / 100.0
            pos[x["id"]] += x["fuerza"] * (1 + rng.gauss(0, 0.06 + 0.12 * ruido)) * (1.04 if k > pasos * 0.75 and x["regularidad"] > 70 else 1.0)
        hist.append(sorted(pos, key=lambda i: -pos[i]))
    return hist, hist[-1]


def test_sin_conexion_las_carreras_salen_igual_que_antes_y_con_la_semilla_siempre_iguales():
    todos = mundo()["techos"]["caballos"]["caballos"]
    for s in range(20):
        assert azar_comun.caballos_campo(random.Random(s), todos, 6, 15) == _campo_de_antes(random.Random(s), todos, 6, 15)
        campo = _campo_de_antes(random.Random(s), todos, 6, 15)
        assert azar_comun.caballos_correr(campo, random.Random(s)) == _carrera_de_antes(campo, random.Random(s))
    a = azar_comun.caballos_campo(azar_comun.Generador("s", 3), todos, 6, 15)
    assert a == azar_comun.caballos_campo(azar_comun.Generador("s", 3), todos, 6, 15) != azar_comun.caballos_campo(azar_comun.Generador("s", 4), todos, 6, 15)
    assert len({x["id"] for x in a}) == 6                                          # sin repetir caballo
    g = azar_comun.Generador("s", 1)
    xs = [g.gauss(0, 1) for _ in range(2000)]
    assert abs(sum(xs) / len(xs)) < 0.1 and 0.8 < (sum(x * x for x in xs) / len(xs)) ** 0.5 < 1.2
    _h, llegada = azar_comun.caballos_correr(a, azar_comun.Generador("c", 0))
    gana = llegada[0]
    premio, puesto = azar_comun.caballos_premio(a, gana, "ganador", 20, llegada, 35)
    assert puesto == 1 and premio == int(round(20 * next(x["cuota"] for x in a if x["id"] == gana)))
    assert azar_comun.caballos_premio(a, llegada[-1], "colocado", 20, llegada, 35) == (0, len(llegada))


# ------------------------------------------------------------------ por qué no se juega aquí
class PD(P):
    """La partida de mentira de test_195, que además habla."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.dicho = []

    def decir(self, texto, interrumpir=False):
        self.dicho.append(texto)


def test_cada_cosa_que_no_se_juega_en_un_servidor_dice_cual_y_por_que():
    sin = PD(en_servidor=False)
    assert contenido.fuera(sin, "bajos_fondos") == "" and contenido.puerta(sin, "constructor") and contenido.opciones_fuera(sin, "robo_casas", list, "x") == []
    basico = PD(en_servidor=True, perfil=_perfil("basico"))
    texto = contenido.fuera(basico, "bajos_fondos")
    assert "apagado" in texto and "delitos" in texto
    op = contenido.opciones_fuera(basico, "bajos_fondos", lambda t, a, ayuda: (t, a, ayuda), "Bajos fondos")
    assert len(op) == 1 and op[0][0] == "Bajos fondos: no se juega en este servidor" and op[0][2] == texto
    assert op[0][1]() is False and basico.dicho == [texto]                         # al entrar, lo dice entero
    nunca = contenido.fuera(basico, "constructor")
    assert nunca.startswith("El modo constructor no se juega en línea") and "mapa" in nunca
    # amigos, con las heridas en común, pero un servidor de la 1.8.6, que no arbitra las peleas: lo dice
    amigos = PD(en_servidor=True, perfil=_perfil("amigos"))
    assert contenido.permite(amigos, "guerra_calle") and not contenido.juega(amigos, "guerra_calle", "guerra")
    assert "versión anterior" in contenido.fuera(amigos, "guerra_calle", "guerra")
    amigos.sv["info"]["contenido"] = dict(_perfil("amigos"), arbitra=["heridas", "guerra"])
    assert contenido.juega(amigos, "guerra_calle", "guerra") and contenido.fuera(amigos, "guerra_calle", "guerra") == ""
    assert not contenido.juega(amigos, "destrozos", "destrozos")
    # rol completo: las heridas siguen aparte, y se dice
    assert "heridas" in contenido.fuera(PD(en_servidor=True, perfil=_perfil("rol_completo")), "destrozos", "destrozos")


def test_la_lista_tiene_los_destrozos_y_las_peleas_y_el_juego_lo_dice_en_su_saludo():
    lista = {e["id"]: e for e in P().datos["contenido_en_linea"]}
    assert lista["destrozos"]["sistemas"] == ["caos"] and lista["guerra_calle"]["sistemas"] == ["guerra"]
    assert contenido.SISTEMAS["caos"] == contenido.SISTEMAS["guerra"] == "heridas"
    assert contenido.techo_saludo({})["repite"] == ["tragaperras", "caballos"]
    t = mundo()["techos"]
    assert set(t["botines"]["bajos_fondos"]["precios"]) == set(bajos_fondos.MERCANCIAS)
    assert t["heridas"]["zona_pct"] > 0 and "premio_pelea" in t["guerra"] and t["caballos"]["n"] >= 2
    for perfil, heridas in (("basico", "no"), ("rol_completo", "no"), ("pve_realista", "privado"), ("amigos", "comun")):
        assert SC.matriz_de({"perfil_contenido": perfil})["heridas"] == heridas       # apagado de serie, salvo realismo y amigos


# ------------------------------------------------------------------ el servidor dice lo que arbitra
def test_el_perfil_dice_lo_que_arbitra_y_lo_que_repite_y_un_juego_anterior_no_recibe_nada(tmp_path):
    b = Banco(tmp_path, perfil_contenido="amigos")
    try:
        n, v = nuevo(b, "Nueva"), Cli(b, "Viejo")
        c = n.ok["servidor"]["contenido"]
        assert set(c["arbitra"]) == {"heridas", "destrozos", "guerra", "bajos_fondos"} and c["repite"] == ["tragaperras", "caballos"]
        assert "contenido" not in v.ok["servidor"]
        assert b.hacer(lambda: jug(b, n).cn.repite) == ("tragaperras", "caballos")
        b.hacer(b.srv.cfg.update, {"destrozos_en_linea": "no", "guerras_en_linea": "no"})
        assert b.hacer(b.srv.cn_arbitra) == ["heridas", "bajos_fondos"]
    finally:
        b.parar()


# ------------------------------------------------------------------ las heridas entre jugadores
def test_con_las_heridas_en_comun_el_servidor_decide_donde_cae_cada_golpe(tmp_path):
    b = Banco(tmp_path, perfil_contenido="amigos", pvp="si")
    try:
        a, o = nuevo(b, "Ana"), nuevo(b, "Otro")
        ja, jo = jug(b, a), jug(b, o)
        b.hacer(setattr, b.srv, "rng", random.Random(7))
        zonas = [b.hacer(b.srv.cn_golpe, ja, jo, {"t": "herido", "dano": 20.0}) for _ in range(200)]
        assert all("zona" in m and 0 <= m["rs"] <= 100 for m in zonas)
        assert {m["zona"] for m in zonas} == {"", "cabeza", "pecho", "brazo", "pierna"}
        dadas = [m for m in zonas if m["zona"]]
        assert a.leer("cn", filtro=lambda x: x.get("que") == "herida")["zona"] in ("cabeza", "pecho", "brazo", "pierna")
        assert b.hacer(b.srv.contenido_resumen)["golpes"] == 200 and len(dadas) < 200
        assert "zona" not in b.hacer(b.srv.cn_golpe, ja, jo, {"t": "herido", "dano": 2.0})       # un roce no deja herida
        # un golpe de verdad: el herido de siempre lleva dónde cae
        o.estado(x=300.0, y=300.0)
        a.estado(x=302.0, y=300.0)
        time.sleep(0.3)
        herido = None
        for _ in range(25):
            a.enviar({"t": "ataque", "a": o.id, "arma": "pistola"})
            r = o.leer(("herido", "silbido"), espera=2)
            if r["t"] == "herido":
                herido = r
                break
            time.sleep(0.8)
        assert herido is not None and "zona" in herido and "rs" in herido
    finally:
        b.parar()


def test_sin_heridas_en_comun_el_golpe_va_como_siempre(tmp_path):
    b = Banco(tmp_path, perfil_contenido="rol_completo", pvp="si")
    try:
        a, o, v = nuevo(b, "Ana"), nuevo(b, "Otro"), Cli(b, "Viejo")
        msg = {"t": "herido", "dano": 30.0}
        assert b.hacer(b.srv.cn_golpe, jug(b, a), jug(b, o), dict(msg)) == msg
        b.hacer(b.srv.cfg.update, {"perfil_contenido": "amigos"})
        assert b.hacer(b.srv.cn_golpe, jug(b, a), jug(b, v), dict(msg)) == msg          # un juego anterior no sabe de esto
    finally:
        b.parar()


# ------------------------------------------------------------------ los destrozos
def _coche_cerca(b, *clientes):
    c = None
    for _ in range(20):
        c = b.hacer(b.srv._tr_nuevo, "puerto_bravo")
        if c is not None:
            break
    assert c is not None
    x, y, _ = b.hacer(b.srv.tr_pos, c)
    for k, cli in enumerate(clientes):
        cli.estado(x=x + 3 + 2 * k, y=y)
    time.sleep(0.3)
    return c



def _hasta(cond, tope=15.0):
    """Espera a que el servidor haya hecho lo suyo, sin un tiempo fijo que en una máquina cargada se queda corto."""
    fin = time.time() + tope
    while time.time() < fin:
        try:
            if cond():
                return True
        except (KeyError, IndexError):
            pass
        time.sleep(0.05)
    return False

def test_los_destrozos_se_validan_y_en_comun_se_oyen_y_reacciona_quien_conduce(tmp_path):
    b = Banco(tmp_path, perfil_contenido="amigos", trafico="si", destrozos_dano_max=30)
    try:
        lejos = nuevo(b, "Lejos")
        lejos.estado(x=5000.0, y=5000.0)
        a, w = nuevo(b, "Ana"), nuevo(b, "Testigo")
        c = _coche_cerca(b, a, w)
        salud = c["salud"]
        a.enviar({"t": "tr_dano", "id": c["id"], "n": 10})
        mio = cn(a, "destrozo")
        assert mio["tr"] == c["id"] and 0 <= mio["r"] < 1 and mio["pct"] < 100
        oido = cn(w, "destrozo")
        assert oido["tr"] == c["id"] and "r" not in oido                           # quien está cerca lo oye; el dado, solo quien golpea
        assert lejos.nada("cn")
        a.enviar({"t": "tr_dano", "id": c["id"], "n": 500})                        # pasa del tope de diez segundos: cuenta hasta él
        _hasta(lambda: b.hacer(lambda: b.srv.trafico[c["id"]]["salud"]) == pytest.approx(salud - 30))
        assert b.hacer(lambda: b.srv.trafico[c["id"]]["salud"]) == pytest.approx(salud - 30)
        lejos.enviar({"t": "tr_dano", "id": c["id"], "n": 10})                     # desde la otra punta: no vale
        _hasta(lambda: b.hacer(b.srv.contenido_resumen)["destrozos_mal"] >= 1)     # que el servidor lo haya visto antes de mirar
        assert b.hacer(lambda: b.srv.trafico[c["id"]]["salud"]) == pytest.approx(salud - 30)
        tel = b.hacer(b.srv.contenido_resumen)
        assert tel["destrozos"] == 2 and tel["destrozos_mal"] == 1
    finally:
        b.parar()


def test_con_el_perfil_basico_los_golpes_a_un_coche_van_como_siempre(tmp_path):
    b = Banco(tmp_path, trafico="si", destrozos_dano_max=10)
    try:
        a = nuevo(b, "Ana")
        c = _coche_cerca(b, a)
        salud = c["salud"]
        a.enviar({"t": "tr_dano", "id": c["id"], "n": 25})
        _hasta(lambda: b.hacer(lambda: b.srv.trafico[c["id"]]["salud"]) == pytest.approx(salud - 25))
        assert b.hacer(lambda: b.srv.trafico[c["id"]]["salud"]) == pytest.approx(salud - 25)
        assert a.nada("cn")
    finally:
        b.parar()


# ------------------------------------------------------------------ las peleas con las bandas
def test_el_servidor_apunta_la_pelea_y_da_por_buena_la_victoria(tmp_path):
    b = Banco(tmp_path, perfil_contenido="amigos", guerra_calle_espera=5, guerra_calle_segundos=8, guerra_calle_premio=300, **ECO)
    try:
        a, w = nuevo(b, "Ana"), nuevo(b, "Vecina")
        saldo_tras(b, a, 1000, x=400.0, y=400.0)
        w.estado(x=420.0, y=400.0)
        time.sleep(0.2)
        a.enviar({"t": "cn", "que": "guerra", "op": "empieza", "tandas": 2, "banda": "Los Calaveras", "barrio": "El Puerto"})
        assert cn(a, "guerra_ok")["tandas"] == 2
        assert "El Puerto" in w.leer("aviso", filtro=lambda x: "pelear" in x["texto"])["texto"]      # en común, la calle lo oye
        a.enviar({"t": "cn", "que": "guerra", "op": "fin", "res": "gana"})          # demasiado deprisa: no vale
        assert cn(a, "guerra_fin") == {"t": "cn", "que": "guerra_fin", "res": "no_vale", "premio": 0}
        a.enviar({"t": "cn", "que": "guerra", "op": "empieza", "tandas": 1})
        assert "minutos" in cn(a, "guerra_no")["motivo"]                         # la espera entre peleas
        # sin espera y con premio en los datos: se paga, con el tope del servidor
        b.hacer(b.srv.cfg.update, {"guerra_calle_espera": 0, "guerra_calle_segundos": 0})
        b.hacer(b.srv.cn_guerras.clear)                                         # la espera de la anterior ya ha pasado
        b.hacer(lambda: b.srv.mundo["techos"].__setitem__("guerra", {"premio_pelea": 500}))
        a.enviar({"t": "cn", "que": "guerra", "op": "empieza", "tandas": 1})
        cn(a, "guerra_ok")
        a.enviar({"t": "cn", "que": "guerra", "op": "fin", "res": "gana"})
        assert cn(a, "guerra_fin")["premio"] == 300
        assert saldo_tras(b, a, 1300, x=400.0, y=400.0) == 1300                     # el premio está justificado
        tel = b.hacer(b.srv.contenido_resumen)
        assert tel["guerras"] == 2 and tel["guerras_mal"] == 1
        b.hacer(b.srv.cfg.update, {"guerras_en_linea": "no"})
        a.enviar({"t": "cn", "que": "guerra", "op": "empieza", "tandas": 1})
        assert cn(a, "guerra_no")
    finally:
        b.parar()


# ------------------------------------------------------------------ el botín del sótano, valorado por el servidor
def test_el_botin_de_los_bajos_fondos_lo_valora_el_servidor(tmp_path):
    b = Banco(tmp_path, perfil_contenido="rol_completo", **ECO)
    try:
        a = nuevo(b, "Ana")
        saldo_tras(b, a, 1000)
        a.enviar({"t": "cn", "que": "ins", "op": "crear", "tipo": "bajos_fondos", "lugar": "sotano"})
        ins = cn(a, "ins_ok")
        a.enviar({"t": "cn", "que": "ins", "op": "fin", "id": ins["id"], "valor": 99999, "botin": [["tarjetas", 10], ["inventado", 50]]})
        precios = mundo()["techos"]["botines"]["bajos_fondos"]
        esperado = int(10 * precios["precios"]["tarjetas"] * precios["parte_pct"] / 100.0)
        assert cn(a, "ins_fin")["reparto"] == esperado == bajos_fondos.valor_carga({"tarjetas": 10})
        assert saldo_tras(b, a, 1000 + esperado) == 1000 + esperado
        a.enviar({"t": "cn", "que": "ins", "op": "crear", "tipo": "bajos_fondos"})   # un juego que no dice qué lleva: el techo, como siempre
        ins = cn(a, "ins_ok")
        a.enviar({"t": "cn", "que": "ins", "op": "fin", "id": ins["id"], "valor": 99999, "botin": []})
        assert cn(a, "ins_fin")["reparto"] == ins["techo"]
        assert b.hacer(b.srv.contenido_resumen)["botin_valorado"] == 1
    finally:
        b.parar()


# ------------------------------------------------------------------ los caballos que repite el servidor
def test_el_servidor_repite_la_carrera_antes_de_pagar_el_premio(tmp_path):
    b = Banco(tmp_path, perfil_contenido="rol_completo", **ECO)
    try:
        c = nuevo(b, "Suertuda")
        dinero = 100000
        b.hacer(lambda: setattr(jug(b, c), "saldo", dinero))
        saldo_tras(b, c, dinero)
        c.enviar({"t": "cn", "que": "azar", "m": "caballos"})
        s = cn(c, "azar")
        cab = mundo()["techos"]["caballos"]
        idx = 12345
        campo = azar_comun.caballos_campo(azar_comun.Generador(s["semilla"], idx), cab["caballos"], cab["n"], cab["margen"])
        c.enviar({"t": "cn", "que": "caballo", "sid": s["sid"], "idx": idx, "c": "no_existe", "tipo": "ganador", "a": cab["apuestas"][0]})
        assert "no corre" in cn(c, "caballo_no")["motivo"]
        c.enviar({"t": "cn", "que": "caballo", "sid": 999, "idx": idx, "c": campo[0]["id"], "tipo": "ganador", "a": cab["apuestas"][0]})
        assert cn(c, "caballo_no")["por"] == "sid"
        apuesta = cab["apuestas"][0]
        premio, bid = 0, None
        for _ in range(40):                                                    # apuesta al favorito hasta que gana
            fav = max(campo, key=lambda x: x["prob"])["id"]
            c.enviar({"t": "cn", "que": "caballo", "sid": s["sid"], "idx": idx, "c": fav, "tipo": "ganador", "a": apuesta})
            ok = cn(c, "caballo_ok")
            _h, llegada = azar_comun.caballos_correr(campo, azar_comun.Generador(ok["semilla"], 0), cab["pasos"])
            premio, _ = azar_comun.caballos_premio(campo, fav, "ganador", apuesta, llegada, cab["colocado"])
            if premio:
                bid = ok["bid"]
                break
            dinero -= apuesta
            saldo_tras(b, c, dinero)
        assert premio > 0
        c.enviar({"t": "cn", "que": "ing", "f": "caballos", "n": premio, "ap": bid})       # aún no ha pagado esa apuesta: nada
        assert saldo_tras(b, c, dinero + premio) == dinero
        dinero -= apuesta
        saldo_tras(b, c, dinero)                                                     # ahora sí la ha pagado
        c.enviar({"t": "cn", "que": "ing", "f": "caballos", "n": premio * 10, "ap": bid})  # pide diez veces lo que pagó la carrera
        assert saldo_tras(b, c, dinero + premio * 10) == dinero + premio
        dinero += premio
        c.enviar({"t": "cn", "que": "ing", "f": "caballos", "n": premio, "ap": bid})       # la misma apuesta dos veces: nada
        c.enviar({"t": "cn", "que": "ing", "f": "caballos", "n": 50})                      # sin apuesta, un juego que las juega con semilla: nada
        assert saldo_tras(b, c, dinero + premio + 50) == dinero
        # un juego de la 1.8.6, que no apuesta con la semilla del servidor: lo de siempre, con sus topes
        viejo = nuevo(b, "DeAntes", techo={k: v for k, v in TECHO.items() if k != "repite"})
        saldo_tras(b, viejo, 1000)
        viejo.enviar({"t": "cn", "que": "ing", "f": "caballos", "n": 300})
        assert saldo_tras(b, viejo, 1300) == 1300
    finally:
        b.parar()


# ------------------------------------------------------------------ con el juego abierto
def test_las_carreras_de_un_hipodromo_sin_conexion_son_las_de_siempre(robot):
    p = robot.nueva_partida()

    class L:
        id = "hipodromo"
    carreras = ocio.carreras_del_dia(p, L)
    rng = random.Random(f"caballos:{p.dia}:hipodromo:{p.j.semilla}")
    todos = ocio.lista(p, "caballos")
    n = max(2, min(len(todos), ocio.AJ.entero("caballos_corredores")))
    for c in carreras:
        antes = _campo_de_antes(rng, todos, n, ocio.AJ("caballos_margen"))
        assert [{k: v for k, v in x.items() if k != "nombre"} for x in c["corredores"]] == antes and "sv" not in c
        assert all(x["nombre"] for x in c["corredores"])


def test_el_sotano_carga_paga_espera_y_la_redada_se_lo_lleva_todo(robot):
    p = robot.nueva_partida()
    bf = p.sis.bajos_fondos
    bajos_fondos.AJ.n["sotano_redada_pct"] = 0
    bajos_fondos.AJ.n["sotano_redada_prisa_pct"] = 0
    azar = random.Random(5)
    dinero = p.j.dinero
    assert bf.sotano(azar) == ""
    assert isinstance(p.app.pila[-1], Menu) and "sótano" in p.app.pila[-1].titulo.lower()
    bf._cargar("tarjetas", True, azar)
    bf._cargar("tabaco", False, azar)
    carga = dict(bf.carga)
    assert carga["tarjetas"] > carga["tabaco"] >= 1
    bf._sotano_salir(azar)
    assert p.j.dinero == dinero + bajos_fondos.valor_carga(carga) > dinero
    assert "No hay nada" not in bf.sotano(azar) and "hasta las" in bf.sotano(azar)   # hasta pasadas sus horas, no se repite
    bf.st().sotano = -99999
    bajos_fondos.AJ.n["sotano_redada_prisa_pct"] = 100
    p.j.estrellas = 0
    assert bf.sotano(azar) == ""
    bf._cargar("relojes", True, azar)
    assert bf.carga == {} and p.j.estrellas >= bajos_fondos.AJ.entero("sotano_busqueda")
    p.cfg["sotano_mercancia"] = False
    bf.st().sotano = -99999
    assert "apagado" in bf.sotano(azar)
    assert "Mover mercancía en el sótano" not in [o.texto if isinstance(o.texto, str) else o.texto() for o in bf.opciones_movil(_OpcionTexto)]


class _OpcionTexto:
    def __init__(self, texto, accion=None, ayuda=""):
        self.texto, self.accion, self.ayuda = texto, accion, ayuda


def test_las_heridas_de_un_golpe_de_otro_jugador_las_decide_el_servidor(robot):
    p = robot.nueva_partida()
    h = p.sis.heridas
    sv_antes = p.sv
    try:
        p.en_servidor = True
        p.sv = {"info": {"contenido": dict(_perfil("amigos"), arbitra=list(contenido.ARBITRA))}, "funciones": ["contenido"],
                "t_agresor": p.t, "golpe": {"t": "herido", "zona": "pierna", "rs": 1.0}}
        h.st().sangra = 0
        h.al_herido(20, (0, 0))
        assert "pierna" in h.st().zonas and h.st().sangra > 0
        h.curar(True)
        p.sv["golpe"] = {"t": "herido", "zona": "", "rs": 99.0}                    # no cae en ninguna zona ni sangra
        h.al_herido(20, (0, 0))
        assert not h.st().zonas and h.st().sangra <= 0
        p.sv["info"]["contenido"] = _perfil("rol_completo")                         # sin las heridas en común, nada
        p.sv["golpe"] = {"t": "herido", "zona": "cabeza", "rs": 0.0}
        assert h.al_herido(20, (0, 0)) == 0.0 and not h.st().zonas
        p.sv["info"]["contenido"] = _perfil("amigos")
        h.dada({"zona": "brazo", "nombre": "Ana"})
        assert "Le das a Ana en un brazo" in robot.dicho()
    finally:
        p.en_servidor = False
        p.sv = sv_antes


# ------------------------------------------------------------------ el juego entero en un servidor
def test_en_un_servidor_el_juego_apuesta_con_la_semilla_y_busca_pelea_arbitrada(robot, tmp_path):
    from test_enlinea import Banco as BancoJuego, entrar
    b = BancoJuego(tmp_path, perfil_contenido="amigos", guerra_calle_segundos=0, **dict(ECO, saldo_inicial=100000))
    try:
        p = entrar(robot, b, "Ana")
        sis = p.sis.contenido

        class L:
            id = "hipodromo"
        assert ocio.carreras_del_dia(p, L) == [] and sis.caballos_semilla() == "espera"
        fin = time.time() + 8
        while sis.caballos_semilla() == "espera" and time.time() < fin:
            robot.frames(2)
            time.sleep(0.01)
        carreras = ocio.carreras_del_dia(p, L)
        assert carreras and all(c.get("sv") for c in carreras)
        c = carreras[0]
        ocio.AJ.n["caballos_duracion"] = 1
        apuesta = 20
        p.j.dinero = max(p.j.dinero, 1000)
        dinero = p.j.dinero
        cab = c["corredores"][0]
        sis.caballo_apostar(c["sv"], cab["id"], "ganador", apuesta)
        juego = ocio_juegos.CarreraCaballos(p.app, p, {"juego": "caballos", "carrera": c, "caballo": cab["id"], "tipo": "ganador", "apuesta": apuesta,
                                                       "directo": True, "lugar": "hipodromo", "rival": {"tipo": "solo"}})
        p.app.abrir(juego)
        fin = time.time() + 30
        while not juego.acabado and time.time() < fin:
            robot.frames(5)
            time.sleep(0.005)
        assert juego.acabado and juego.llegada is not None
        semilla = sis.caballo_estado()["semilla"]
        _h, llegada = azar_comun.caballos_correr(c["corredores"], azar_comun.Generador(semilla, 0), ocio.PASOS_CABALLOS)
        assert list(juego.llegada) == list(llegada)                                 # la misma carrera que repite el servidor
        premio, _ = azar_comun.caballos_premio(c["corredores"], cab["id"], "ganador", apuesta, llegada, ocio.AJ("caballos_colocado"))
        assert p.j.dinero == dinero - apuesta + premio
        # una pelea buscada: la apunta el servidor y, al retirarse, se le dice
        p.j.estrellas = 0
        assert p.pelea_motivo() == ""
        assert p.buscar_pelea(p.bandas_para_pelea()[0])
        fin = time.time() + 5
        while b.hacer(lambda: next(j.cn.guerra for j in b.srv.jugadores.values() if j.id == p.sv["id"])) is None and time.time() < fin:
            robot.frames(2)
        assert b.hacer(lambda: next(j.cn.guerra for j in b.srv.jugadores.values() if j.id == p.sv["id"]))["tandas"] >= 1
        p.guerra_retirada(callar=True)
        fin = time.time() + 5
        while b.hacer(lambda: next(j.cn.guerra for j in b.srv.jugadores.values() if j.id == p.sv["id"])) is not None and time.time() < fin:
            robot.frames(2)
        assert b.hacer(lambda: next(j.cn.guerra for j in b.srv.jugadores.values() if j.id == p.sv["id"])) is None
        assert contenido_arbitro.pelea_fin(p, {"sv": False}, "gana") is False
        assert caos.vehiculos_ok(p)                                                  # con las heridas en común, los destrozos se juegan
        p.sv_salir()
        p.desconectar_online()
    finally:
        b.parar()
