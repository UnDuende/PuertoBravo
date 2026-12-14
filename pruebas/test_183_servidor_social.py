"""La calle entre jugadores en un servidor (1.8.3; servidor/social.py, juego/social_red.py y juego/menus_social.py): las
notas y los ecos, la lonja de encargos con su depósito, el boletín económico del mercado negro y los sucesos de temporada
que lanza quien lleva el servidor. Con clientes de mentira, algunos tramposos o de una versión anterior, y con el juego
de verdad."""
import ast
import json
import os
import time

import pytest

from juego import config, mundo as M, rutas
from juego import social_red as SR
from servidor import opciones, social as SS
from test_servidor import Banco, Cli, mundo
from ayudas.menus import cambiar_opciones

SONIDOS_NUEVOS = ("social_nota", "social_eco", "social_trato", "boletin_radio", "radio_pirata", "temporada_fin")


def _cli(b, nombre, x=300.0, y=300.0, dinero=5000, social=True):
    c = Cli(b, nombre, sabe=["social"] if social else [])
    assert c.ok, c.rechazo
    c.estado(x=x, y=y, di=dinero)
    time.sleep(0.15)
    return c


def _social(c, que, espera=6.0, filtro=None):
    return c.leer("social", espera, filtro=lambda m: m.get("que") == que and (filtro is None or filtro(m)))


def _sin(c, que, espera=0.5):
    try:
        _social(c, que, espera)
    except AssertionError:
        return True
    return False


@pytest.fixture
def banco(tmp_path):
    b = Banco(tmp_path)
    yield b
    b.parar()


# ====================================================================== datos, editor y mundo
def test_los_datos_el_editor_y_el_mundo_del_servidor():
    with open(os.path.join(rutas.DATOS, "servidor_social.json"), encoding="utf-8") as f:
        crudo = json.load(f)
    assert set(M.SECCIONES_SERVIDOR_SOCIAL) == set(crudo)
    d = M.cargar_datos()
    for k in M.SECCIONES_SERVIDOR_SOCIAL:
        assert d[k], k
    from editor import esquema as E
    assert all(s in [x[0] for x in E.SECCIONES] for s in M.SECCIONES_SERVIDOR_SOCIAL)
    # cada clave de los datos se puede editar
    por_seccion = {s: e for s, _, e in E.SECCIONES}
    for s in M.SECCIONES_SERVIDOR_SOCIAL:
        claves = {c["k"] for c in E.ESQUEMAS[por_seccion[s]]["campos"]}
        for x in crudo[s]:
            assert set(x) <= claves, (s, set(x) - claves)
    # lo que se le pasa al servidor, y que el servidor lo da por bueno
    out = SR.para_servidor(M.cargar_datos(traducir=False))
    M.restaurar_configuracion()
    assert {x[0] for x in out["frases"]} >= {"policia", "escondite"} and out["notas"]["frases_max"] == 2
    v = SS.social_valido({"social": out})
    assert set(v["sucesos"]) >= {"cerco_puerto", "cargamento", "fiesta_repartos"} and v["articulos"]["botiquin"]["precio_max"] == 200
    # servidor/mundo.json lo lleva, y la huella no cambia (no entra en ella)
    with open(os.path.join(rutas.base(), "servidor", "mundo.json"), encoding="utf-8") as f:
        mj = json.load(f)
    assert mj["huella"] == "1d0b33876ae40ff3" and mj["social"]["frases"] == out["frases"]
    # un mundo sin «social» (de un juego anterior) vale lo de serie; uno con disparates se queda en sus límites
    serie = SS.social_valido({})
    assert serie["frases"]["policia"] and "fiesta_repartos" in serie["sucesos"] and serie["notas"]["por_jugador"] == 5
    raro = SS.social_valido({"social": {"notas": {"por_jugador": 10 ** 9, "metros_oir": "x"}, "frases": [["a", ""], 5, ["b", "Hola"]],
                                        "articulos": [{"id": "x", "clase": "bomba", "objeto": "x"}], "sucesos": [{"id": "s", "efecto": "magia"}]}})
    assert raro["notas"]["por_jugador"] == 50 and raro["notas"]["metros_oir"] == 12 and raro["frases"] == {"b": "Hola"}
    assert raro["articulos"] == {} and raro["sucesos"] == {}


def test_el_codigo_del_servidor_vale_para_python_3_8():
    with open(os.path.join(rutas.base(), "servidor", "social.py"), encoding="utf-8") as f:
        ast.parse(f.read(), feature_version=(3, 8))


def test_las_opciones_del_servidor_y_del_juego(robot):
    for k, defecto in (("notas_jugadores", "si"), ("ecos_caidas", "si"), ("lonja", "si"), ("lonja_tope_hora", 20000), ("boletin_economico", "si"),
                       ("sucesos_temporada", "si")):
        o = opciones.POR_CLAVE[k]
        assert o.seccion == "social" and o.defecto == defecto and o.ayuda.endswith("."), k
    assert "social" in [s[0] for s in opciones.SECCIONES]
    assert config.POR_DEFECTO["notas_jugadores"] == "todas" and config.OPCIONES["notas_jugadores"] == ["todas", "valoradas", "nunca"]
    assert config.POR_DEFECTO["radio_pirata"] == "completa" and config.OPCIONES["radio_pirata"] == ["completa", "corta", "nunca"]
    assert config.POR_DEFECTO["ecos_caidas"] is True
    hechos = cambiar_opciones(robot, ("notas_jugadores", "ecos_caidas", "radio_pirata"))
    assert (hechos["notas_jugadores"].despues, hechos["ecos_caidas"].despues, hechos["radio_pirata"].despues) == ("valoradas", False, "corta")


def test_los_sonidos_nuevos():
    from juego import catalogo_sonidos, sintesis
    S = {}
    sintesis._sonidos_servidor_social(S)
    assert set(S) == set(SONIDOS_NUEVOS)
    for n in SONIDOS_NUEVOS:
        assert n in catalogo_sonidos.FICHAS, n
        for carpeta in ("por_defecto", "alternativo", "envolvente", "realista", "retro"):
            assert any(os.path.exists(os.path.join(rutas.base(), "data", "sonidos", carpeta, n + ext)) for ext in (".flac", ".ogg", ".wav")), (carpeta, n)
        assert os.path.exists(os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack", n + ".flac")), n
    # distintos entre sí
    firmas = {n: (len(S[n]), round(float(abs(S[n]).sum()), 1)) for n in S}
    assert len(set(firmas.values())) == len(firmas)


# ====================================================================== notas y ecos
def test_notas_valorarlas_y_los_ecos(banco):
    a = _cli(banco, "Ana")
    viejo = _cli(banco, "Viejo", x=800, y=800, social=False)
    info = _social(a, "info")["e"]
    assert info["notas"] and info["lonja"] and any(f[0] == "policia" for f in info["frases"])
    assert viejo.nada("social", 0.4)
    # sin texto libre: solo frases de la lista, y como mucho las que diga el mundo
    a.enviar({"t": "social", "que": "nota", "f": ["Os vais a enterar"]})
    assert "frases de la lista" in _social(a, "no")["motivo"]
    a.enviar({"t": "social", "que": "nota", "f": ["policia", "escondite", "peligro"]})
    _social(a, "no")
    a.enviar({"t": "social", "que": "nota", "f": ["policia", "escondite"]})
    n = _social(a, "nota_dejada")["n"]
    assert n["f"] == ["Cuidado: policía", "Buen escondite"] and n["mia"]
    a.enviar({"t": "social", "que": "nota", "f": ["peligro"]})
    assert "Espera" in _social(a, "no")["motivo"]                   # no se puede llenar la calle de notas
    # quien pasa cerca la oye, una sola vez; el juego viejo no
    b = _cli(banco, "Blas", x=305, y=300)
    oida = _social(b, "nota", espera=5)["n"]
    assert oida["nombre"] == "Ana" and oida["valor"] == 0 and not oida["mia"]
    assert _sin(b, "nota", 2.5)
    viejo.estado(x=301, y=300)
    assert viejo.nada("social", 2.5)
    # valorarla: la propia no, dos veces no
    a.enviar({"t": "social", "que": "valorar", "id": n["id"], "util": True})
    assert "propias" in _social(a, "no")["motivo"]
    b.enviar({"t": "social", "que": "valorar", "id": n["id"], "util": True})
    assert _social(b, "valorada")["valor"] == 1
    b.enviar({"t": "social", "que": "valorar", "id": n["id"], "util": False})
    assert "ya la has" in _social(b, "no")["motivo"]
    # tres votos en contra y dos más que a favor: desaparece
    votos = []
    for nombre in ("Ciro", "Dani", "Eva"):
        c = _cli(banco, nombre, x=900, y=900)
        c.enviar({"t": "social", "que": "valorar", "id": n["id"], "util": False})
        votos.append(_social(c, "valorada"))
    assert [v["borrada"] for v in votos] == [False, False, True]
    assert banco.hacer(lambda: banco.srv.so_st["notas"]) == []
    # lo de alrededor, para el móvil
    b.enviar({"t": "social", "que": "nota", "f": ["atajo"]})
    _social(b, "nota_dejada")
    a.enviar({"t": "social", "que": "cerca"})
    cerca = _social(a, "cerca")
    assert [x["nombre"] for x in cerca["notas"]] == ["Blas"] and "Hay un atajo" in cerca["notas"][0]["f"]
    # los ecos: lo cuenta su juego de una lista cerrada; que le ha tumbado otro jugador solo lo sabe el servidor
    b.enviar({"t": "social", "que": "caida", "causa": "jugador"})
    b.enviar({"t": "social", "que": "caida", "causa": "un rayo"})
    time.sleep(0.3)
    assert banco.hacer(lambda: list(banco.srv.so_ecos)) == []
    b.enviar({"t": "social", "que": "caida", "causa": "agua"})
    time.sleep(0.3)
    ecos = banco.hacer(lambda: list(banco.srv.so_ecos))
    assert len(ecos) == 1 and ecos[0]["causa"] == "agua" and ecos[0]["nombre"] == "Blas"
    eco = _social(a, "eco", espera=5)["e"]
    assert eco["nombre"] == "Blas" and eco["causa"] == "se lo tragó el agua"
    b.enviar({"t": "social", "que": "caida", "causa": "calle"})             # dos ecos seguidos del mismo, no
    time.sleep(0.3)
    assert len(banco.hacer(lambda: list(banco.srv.so_ecos))) == 1
    # el eco caduca a los minutos que diga el mundo
    banco.reloj.t += 11 * 60
    time.sleep(1.5)
    assert banco.hacer(lambda: list(banco.srv.so_ecos)) == []
    # y las notas, a las horas
    banco.reloj.t += 49 * 3600
    assert banco.hacer(lambda: banco.srv._so_caducar(banco.srv.ahora())) is True and banco.hacer(lambda: banco.srv.so_st["notas"]) == []


def test_un_eco_donde_cae_ante_otro_jugador_y_las_opciones_quitadas(tmp_path):
    b = Banco(tmp_path, notas_jugadores="no", lonja="no", sucesos_temporada="no", boletin_economico="no")
    try:
        a = _cli(b, "Ana")
        info = _social(a, "info")["e"]
        assert not info["notas"] and not info["lonja"] and not info["temporada"] and not info["boletin"] and info["ecos"]
        a.enviar({"t": "social", "que": "nota", "f": ["policia"]})
        assert "no se dejan notas" in _social(a, "no")["motivo"]
        a.enviar({"t": "social", "que": "lonja"})
        assert _social(a, "lonja")["lista"] is None
        a.enviar({"t": "social", "que": "lonja_crear", "art": "botiquin", "n": 1, "precio": 50})
        _social(a, "no")
        assert "quitados" in b.hacer(lambda: b.srv.orden("temporada lanzar fiesta_repartos"))
        # cae ante otro jugador: el eco lo pone el servidor
        c = _cli(b, "Ciro", x=320, y=300)
        b.hacer(lambda: b.srv._caida(b.srv.jugadores[c.id], b.srv.jugadores[a.id]))
        ecos = b.hacer(lambda: list(b.srv.so_ecos))
        assert len(ecos) == 1 and ecos[0]["causa"] == "jugador" and ecos[0]["nombre"] == "Ciro"
        b.hacer(lambda: b.srv.cfg.update(ecos_caidas="no"))
        a.enviar({"t": "social", "que": "caida", "causa": "agua"})
        time.sleep(0.3)
        assert len(b.hacer(lambda: list(b.srv.so_ecos))) == 1
    finally:
        b.parar()


# ====================================================================== la lonja
def test_la_lonja_deposito_cumplir_y_anular(banco):
    a = _cli(banco, "Ana", dinero=1000)
    b = _cli(banco, "Blas", x=700, y=700, dinero=0)
    # lo que no vale
    for malo, texto in (({"art": "bomba", "n": 1, "precio": 50}, "no se puede pedir"), ({"art": "botiquin", "n": 99, "precio": 50}, "de 1 a 20"),
                        ({"art": "botiquin", "n": 2, "precio": 1}, "de 20 a 200"), ({"art": "botiquin", "n": "x", "precio": 50}, "no se entiende"),
                        ({"art": "botiquin", "n": 10, "precio": 200}, "No te llega")):
        a.enviar(dict({"t": "social", "que": "lonja_crear"}, **malo))
        assert texto in _social(a, "no")["motivo"], malo
    # el encargo: el servidor cobra el total al momento
    a.enviar({"t": "social", "que": "lonja_crear", "art": "botiquin", "n": 3, "precio": 50})
    cobro = a.leer("cobro")
    assert cobro["n"] == 150
    e = _social(a, "lonja_hecho")["e"]
    assert e["quedan"] == 3 and e["mio"]
    assert banco.hacer(lambda: banco.srv.jugadores[a.id].dinero) == 850
    # Blas lo ve en la lista y entrega dos: cobra al momento, y a Ana le llegan
    b.enviar({"t": "social", "que": "lonja"})
    lista = _social(b, "lonja")["lista"]
    assert [(x["nombre"], x["quedan"], x["mio"]) for x in lista] == [("Ana", 3, False)]
    b.enviar({"t": "social", "que": "lonja_cumplir", "id": e["id"], "n": 2})
    assert _social(b, "lonja_vendido")["euros"] == 100
    paga = b.leer("social_paga")
    assert paga["n"] == 100 and not paga["devuelto"]
    assert banco.hacer(lambda: banco.srv.jugadores[b.id].credito) >= 100          # dinero que da el servidor: justificado
    recibe = _social(a, "recibe")
    assert (recibe["clase"], recibe["objeto"], recibe["n"], recibe["de"]) == ("objeto", "botiquin", 2, "Blas")
    # más de los que faltan: no vale, y se le devuelven los suyos
    b.enviar({"t": "social", "que": "lonja_cumplir", "id": e["id"], "n": 5})
    assert _social(b, "devuelve")["n"] == 5 and "solo le faltan 1" in _social(b, "no")["motivo"]
    # el propio, no; y uno que no existe, se devuelve
    a.enviar({"t": "social", "que": "lonja_cumplir", "id": e["id"], "n": 1})
    _social(a, "devuelve")
    assert "es tuyo" in _social(a, "no")["motivo"]
    b.enviar({"t": "social", "que": "lonja_cumplir", "id": 999, "n": 1})
    assert "ya no está" in _social(b, "no")["motivo"]
    # anular: el de otro no; el suyo, y vuelve lo que queda en depósito
    b.enviar({"t": "social", "que": "lonja_cancelar", "id": e["id"]})
    _social(b, "no")
    a.enviar({"t": "social", "que": "lonja_cancelar", "id": e["id"]})
    _social(a, "lonja_anulado")
    vuelve = a.leer("social_paga")
    assert vuelve["n"] == 50 and vuelve["devuelto"] == 1
    assert banco.hacer(lambda: banco.srv.so_st["lonja"]) == []
    # el tope de encargos por jugador
    for _ in range(3):
        banco.hacer(lambda: banco.srv.so_t.clear())             # sin esperar los segundos entre encargos
        a.enviar({"t": "social", "que": "lonja_crear", "art": "guantes", "n": 1, "precio": 5})
        _social(a, "lonja_hecho")
    banco.hacer(lambda: banco.srv.so_t.clear())
    a.enviar({"t": "social", "que": "lonja_crear", "art": "guantes", "n": 1, "precio": 5})
    assert "lo más que admite" in _social(a, "no")["motivo"]


def test_la_lonja_sin_estar_a_la_vez_el_tope_por_hora_y_la_caducidad(tmp_path):
    b = Banco(tmp_path, lonja_tope_hora=60)
    try:
        a = _cli(b, "Ana", dinero=1000)
        a.enviar({"t": "social", "que": "lonja_crear", "art": "ganzua", "n": 2, "precio": 60})
        e = _social(a, "lonja_hecho")["e"]
        a.cerrar()                                               # Ana se va
        time.sleep(0.5)
        c = _cli(b, "Ciro", x=600, y=600, dinero=0)
        c.enviar({"t": "social", "que": "lonja_cumplir", "id": e["id"], "n": 2})
        _social(c, "lonja_vendido")
        primera = c.leer("social_paga")
        assert primera["n"] == 60 and primera["espera"]              # el tope por hora: lo demás espera, sin perderse
        assert c.nada("social_paga", 0.5)
        assert b.hacer(lambda: b.srv.so_st["entregas"][str(b.srv.jugadores[c.id].cuenta)]) == [
            {"que": "dinero", "n": 60, "motivo": "lo que te pagan en la lonja por 2 juegos de ganzúas"}]
        # pasada la hora, al volver a entrar, cobra lo que quedaba
        c.cerrar()
        time.sleep(0.5)
        b.reloj.t += 3601
        c = _cli(b, "Ciro", x=600, y=600, dinero=60)
        assert c.leer("social_paga")["n"] == 60
        # Ana vuelve y le llegan las ganzúas que pidió
        a = _cli(b, "Ana", dinero=880)
        r = _social(a, "recibe")
        assert r["objeto"] == "ganzua" and r["n"] == 2
        # un encargo que nadie cumple caduca y el depósito vuelve, aunque se pase del tope (es suyo)
        b.hacer(lambda: b.srv.so_t.clear())
        a.enviar({"t": "social", "que": "lonja_crear", "art": "chaleco", "n": 1, "precio": 500})
        _social(a, "lonja_hecho")
        b.reloj.t += 73 * 3600
        assert b.hacer(lambda: b.srv._so_caducar(b.srv.ahora())) is True
        b.hacer(lambda: b.srv._so_entregar(b.srv.jugadores[a.id]))
        vuelve = a.leer("social_paga")
        assert vuelve["n"] == 500 and vuelve["devuelto"] == 1
        # y todo eso sobrevive a un reinicio del servidor
        a.enviar({"t": "social", "que": "nota", "f": ["barato"]})
        _social(a, "nota_dejada")
        b.hacer(lambda: b.srv.so_t.clear())
        a.enviar({"t": "social", "que": "lonja_crear", "art": "guantes", "n": 2, "precio": 10})
        _social(a, "lonja_hecho")
    finally:
        b.parar()
    b2 = Banco(tmp_path)
    try:
        st = b2.hacer(lambda: b2.srv.so_st)
        assert len(st["notas"]) == 1 and [x["art"] for x in st["lonja"]] == ["guantes"]
    finally:
        b2.parar()


# ====================================================================== el boletín
def test_el_boletin_economico(banco):
    a = _cli(banco, "Ana")
    viejo = _cli(banco, "Viejo", x=800, y=800, social=False)
    precios = _social(a, "info")["e"]["precios"]
    assert precios == {"desguace_robado": 100.0, "empenos_robado": 100.0}
    for _ in range(4):                                           # tres de cinco y tope de seis ventas por hora
        a.enviar({"t": "social", "que": "venta", "p": "desguace_robado", "n": 3})
    a.enviar({"t": "social", "que": "venta", "p": "trucos", "n": 3})
    time.sleep(0.4)
    assert banco.hacer(lambda: banco.srv.so_st["mercado"]["ventas"]) == {"coches_robados": 6}
    # el lunes a la hora del boletín: una vez
    def lunes():
        banco.srv.dia, banco.srv.reloj = 8, 9 * 60 + 5
        return banco.srv._so_boletin_paso(), banco.srv._so_boletin_paso()
    assert banco.hacer(lunes) == (True, False)
    bol = _social(a, "boletin")
    partes = {x["p"]: x for x in bol["partes"]}
    assert partes["coches_robados"]["como"] == "sube" and partes["coches_robados"]["pct"] == 4        # se vendió la mitad de lo normal
    assert partes["objetos_robados"]["pct"] == 8 and bol["precios"]["empenos_robado"] == 108.0
    assert "Boletín económico" in viejo.leer("aviso")["texto"]     # el juego viejo lo oye como un aviso de siempre
    # quien administra fija un precio, entre los límites
    assert banco.hacer(lambda: banco.srv.orden("mercado coches_robados 10")) == "Precio cambiado."
    assert _social(a, "precios")["precios"]["desguace_robado"] == 60.0
    assert "No hay" in banco.hacer(lambda: banco.srv.orden("market nada 90"))
    assert "coches robados" in banco.hacer(lambda: banco.srv.orden("mercado"))
    # mucha venta: baja, sin pasar del cambio máximo
    banco.hacer(lambda: banco.srv.so_st["mercado"].update(ventas={"objetos_robados": 500}))
    partes = {x["p"]: x for x in banco.hacer(lambda: banco.srv.social_boletin())}
    assert partes["objetos_robados"]["como"] == "baja" and partes["objetos_robados"]["pct"] == 15


# ====================================================================== la temporada
def test_los_sucesos_de_temporada(banco):
    a = _cli(banco, "Ana", dinero=0)
    viejo = _cli(banco, "Viejo", x=800, y=800, social=False)
    assert "cerco_puerto" in banco.hacer(lambda: banco.srv.orden("temporada"))
    assert "No hay ningún suceso con ese" in banco.hacer(lambda: banco.srv.orden("temporada lanzar fiesta_de_nadie"))
    # la fiesta de los repartos: prima en los trabajos de la lista, con sus topes
    assert "en marcha" in banco.hacer(lambda: banco.srv.orden("season launch fiesta_repartos 30"))
    s = _social(a, "suceso")
    assert s["fase"] == "empieza" and s["s"]["efecto"] == "prima" and s["s"]["queda_seg"] > 29 * 60
    assert viejo.leer("aviso")["texto"].startswith("Radio pirata:")
    assert "Ya hay un suceso" in banco.hacer(lambda: banco.srv.orden("temporada lanzar cargamento"))
    a.enviar({"t": "social", "que": "aporte", "trabajo": "taxi", "n": 100})          # el taxi no está en la fiesta
    assert a.nada("social_paga", 0.5)
    a.enviar({"t": "social", "que": "aporte", "trabajo": "pizza", "n": 9999})        # lo más que cuenta de una vez
    assert a.leer("social_paga")["n"] == 400
    a.enviar({"t": "social", "que": "aporte", "trabajo": "pizza", "n": 100})         # y no tan seguido
    assert a.nada("social_paga", 0.5)
    assert banco.hacer(lambda: banco.srv.so_st["temporada"]["activo"]["progreso"]) == 1
    # se acaba: sale mal (un reparto de veinte), y se dice a todos
    assert "terminado" in banco.hacer(lambda: banco.srv.orden("temporada parar"))
    fin = _social(a, "suceso", filtro=lambda m: m["fase"] == "acaba")
    assert not fin["bien"] and fin["datos"]["n"] == 1 and "{n}" in fin["texto"]
    assert "solo 1" in viejo.leer("aviso")["texto"]
    # el cargamento: el primero que llega a su sitio se lo queda
    banco.hacer(lambda: banco.srv.orden("temporada lanzar cargamento"))
    s = _social(a, "suceso", filtro=lambda m: m["fase"] == "empieza")["s"]
    l = s["lugar"]
    assert l and s["efecto"] == "botin"
    a.enviar({"t": "social", "que": "interceptar"})
    assert "no está aquí" in _social(a, "no")["motivo"]
    a.estado(mapa=l["m"], x=l["x"] + 3, y=l["y"], di=0)
    time.sleep(0.3)
    a.enviar({"t": "social", "que": "interceptar"})
    assert a.leer("social_paga")["n"] == 4000
    fin = _social(a, "suceso", filtro=lambda m: m["fase"] == "acaba")
    assert fin["bien"] and fin["datos"]["jugador"] == "Ana"
    # el cerco: los delitos cuentan más para la búsqueda mientras dura
    banco.hacer(lambda: banco.srv.orden("temporada lanzar cerco_puerto"))
    j = banco.hacer(lambda: banco.srv.jugadores[a.id])
    a.estado(mapa="puerto_bravo", x=300, y=300, di=0)
    time.sleep(0.3)
    assert banco.hacer(lambda: banco.srv.social_delito(j, 10)) == 16.0
    banco.hacer(lambda: banco.srv.orden("temporada parar"))
    assert banco.hacer(lambda: banco.srv.social_delito(j, 10)) == 10
    # programado a una hora: empieza solo cuando llega
    r = banco.hacer(lambda: banco.srv.orden("temporada programar fiesta_repartos 21:30 15"))
    assert "programado" in r
    cuando = banco.hacer(lambda: banco.srv.so_st["temporada"]["programados"][0]["cuando"])
    assert time.localtime(cuando).tm_hour == 21 and time.localtime(cuando).tm_min == 30
    banco.reloj.t = cuando + 1
    time.sleep(1.5)
    act = banco.hacer(lambda: banco.srv.so_st["temporada"]["activo"])
    assert act and act["id"] == "fiesta_repartos" and abs(act["fin"] - act["inicio"] - 15 * 60) < 1
    # se acaba solo al pasar su tiempo, y queda en el historial y en el panel
    banco.reloj.t += 16 * 60
    time.sleep(1.5)
    assert banco.hacer(lambda: banco.srv.so_st["temporada"]["activo"]) is None
    panel = banco.hacer(lambda: banco.srv.social_panel())
    assert {x["id"] for x in panel["sucesos"]} >= {"cerco_puerto", "cargamento"} and "Acabó" in panel["estado"]
    assert "La hora se escribe" in banco.hacer(lambda: banco.srv.orden("temporada programar cargamento 25:99"))


def test_las_ordenes_y_el_panel(banco):
    a = _cli(banco, "Ana")
    a.enviar({"t": "social", "que": "nota", "f": ["peligro"]})
    n = _social(a, "nota_dejada")["n"]
    assert "Peligro" in banco.hacer(lambda: banco.srv.orden("notes"))
    panel = banco.hacer(lambda: banco.srv.social_panel())
    assert panel["notas"][0]["texto"] == "Peligro" and panel["notas"][0]["nombre"] == "Ana"
    assert banco.hacer(lambda: banco.srv.orden("notas borrar %d" % n["id"])) == "Notas borradas: 1."
    for o in ("notas", "mercado", "temporada"):
        assert any(x[0] == o for x in banco.srv.AYUDA_ORDENES)
        assert "No conozco" not in banco.hacer(lambda: banco.srv.orden(o))


# ====================================================================== el juego
class RedFalsa:
    conectado = True

    def __init__(self):
        self.enviado = []

    def enviar(self, m):
        self.enviado.append(m)


def _en_servidor(p, **info):
    p.en_servidor = True
    p.sv["funciones"] = list(p.sv.get("funciones") or []) + ["social"]
    p.red = RedFalsa()
    p.sv_guardar = lambda ya=False: True
    base = {"notas": True, "ecos": True, "lonja": True, "boletin": True, "temporada": True, "precios": {}, "aj": {"frases_max": 2},
            "frases": [["policia", "Cuidado: policía"], ["atajo", "Hay un atajo"]], "articulos": [], "productos": []}
    base.update(info)
    p._so = None
    p.so()["info"] = base
    return p


def test_el_juego_sin_conexion_no_cambia_nada(robot):
    p = robot.nueva_partida()
    assert not p.social_activo() and SR.factor_mercado(p, "desguace_robado") == 1.0 and p.social_opciones_movil() == []
    SR.venta_mercado(p, "desguace_robado")                       # no hace nada, ni falla


def test_el_juego_en_un_servidor(robot):
    p = _en_servidor(robot.nueva_partida(), precios={"desguace_robado": 80.0, "empenos_robado": 120.0})
    assert p.social_activo()
    assert SR.factor_mercado(p, "desguace_robado") == 0.8 and SR.factor_mercado(p, "otro") == 1.0
    SR.venta_mercado(p, "empenos_robado", 2)
    assert p.red.enviado[-1] == {"t": "social", "que": "venta", "p": "empenos_robado", "n": 2}
    # la mochila: lo robado se paga según el boletín
    from juego import mochila
    if mochila.CATALOGO:
        ident = next(iter(mochila.CATALOGO))
        x = {"id": ident, "robado": True}
        con = p.moc_precio(x)
        p.so()["info"]["precios"] = {}
        sin = p.moc_precio(x)
        assert con >= sin
    # una nota que se oye, según la opción
    robot.app.voz.registro.clear()
    nota = {"t": "social", "que": "nota", "n": {"id": 1, "nombre": "Blas", "f": ["Cuidado: policía"], "x": p.j.x, "y": p.j.y, "valor": 0}}
    p.cfg["notas_jugadores"] = "todas"
    p.sv_mensaje(nota)
    assert "Cuidado: policía" in robot.dicho() and "Blas" in robot.dicho()
    robot.app.voz.registro.clear()
    p.cfg["notas_jugadores"] = "valoradas"
    p.sv_mensaje(nota)
    assert "Cuidado: policía" not in robot.dicho()
    p.cfg["notas_jugadores"] = "nunca"
    p.sv_mensaje(dict(nota, n=dict(nota["n"], valor=3)))
    assert "Cuidado: policía" not in robot.dicho() and len(p.so()["oidas"]) == 1
    # los ecos, con su opción
    eco = {"t": "social", "que": "eco", "e": {"id": 2, "nombre": "Ciro", "causa": "se lo tragó el agua", "x": p.j.x, "y": p.j.y, "hace": 120}}
    p.cfg["ecos_caidas"] = False
    p.sv_mensaje(eco)
    assert "Ciro" not in robot.dicho()
    p.cfg["ecos_caidas"] = True
    p.sv_mensaje(eco)
    assert "Ciro" in robot.dicho() and "hace 2 minutos" in robot.dicho()
    # lo que llega de la lonja, y lo que se entrega
    antes = p.j.objetos.get("botiquin", 0)
    p.sv_mensaje({"t": "social", "que": "recibe", "clase": "objeto", "objeto": "botiquin", "n": 2, "art_nombre": "botiquines", "de": "Blas"})
    assert p.j.objetos["botiquin"] == antes + 2 and "botiquines" in robot.dicho()
    p.sv_mensaje({"t": "social", "que": "recibe", "clase": "objeto", "objeto": "no_existe", "n": 2})
    assert "no existe en tu versión" in robot.dicho()
    e = {"id": 7, "clase": "objeto", "objeto": "botiquin", "quedan": 5}
    assert not p.so_lonja_cumplir(e, antes + 10)                   # no tiene tantos
    assert p.so_lonja_cumplir(e, 2) and p.j.objetos["botiquin"] == antes
    assert p.red.enviado[-1] == {"t": "social", "que": "lonja_cumplir", "id": 7, "n": 2}
    p.sv_mensaje({"t": "social", "que": "devuelve", "clase": "objeto", "objeto": "botiquin", "n": 2, "art_nombre": "botiquines"})
    assert p.j.objetos["botiquin"] == antes + 2
    dinero = p.j.dinero
    p.sv_mensaje({"t": "social_paga", "n": 300, "motivo": "lo que te pagan en la lonja", "devuelto": 0})
    assert p.j.dinero == dinero + 300 and "300" in robot.dicho()
    # el boletín y la radio pirata, según la opción
    partes = [{"p": "coches_robados", "nombre": "los coches robados", "pct": 4, "como": "sube"}]
    for modo, oye in (("completa", True), ("corta", True), ("nunca", False)):
        robot.app.voz.registro.clear()
        p.cfg["radio_pirata"] = modo
        p.sv_mensaje({"t": "social", "que": "boletin", "partes": partes, "precios": {"desguace_robado": 104.0}})
        assert ("4 por ciento" in robot.dicho()) == oye, modo
    assert p.so_info("precios") == {"desguace_robado": 104.0}
    p.cfg["radio_pirata"] = "completa"
    p.sv_mensaje({"t": "social", "que": "suceso", "fase": "empieza", "s": {"id": "cargamento", "nombre": "Llega un cargamento grande", "efecto": "botin",
                  "queda_seg": 600, "lugar": {"id": "x", "nombre": "el muelle", "m": "otro", "x": 0, "y": 0}}, "texto": "Llega un cargamento a {lugar}.", "lugar": "el muelle"})
    assert "Llega un cargamento a el muelle." in robot.dicho() and p.so_info("suceso")["efecto"] == "botin"
    assert "El cargamento está en el muelle" in p.so_suceso_txt()
    p.sv_mensaje({"t": "social", "que": "suceso", "fase": "acaba", "texto": "{jugador} lo ha interceptado.", "datos": {"jugador": "Blas", "n": 1}, "bien": True})
    assert "Blas lo ha interceptado." in robot.dicho() and p.so_info("suceso") is None
    # cómo has caído, para el eco
    p.nadando = True
    p.social_caida()
    assert p.red.enviado[-1] == {"t": "social", "que": "caida", "causa": "agua"}
    p.nadando = False
    p.j.puntos_busqueda = 40
    p.social_caida()
    assert p.red.enviado[-1]["causa"] == "policia"


def test_la_prima_de_los_trabajos_se_cuenta_sola(robot):
    p = _en_servidor(robot.nueva_partida(), suceso={"id": "fiesta", "efecto": "prima", "trabajos": ["pizza"]})
    p.trabajo = {"tipo": "pizza", "ganado": 0}
    p.social_paso(0.1)
    p.trabajo["ganado"] = 30
    p.social_paso(0.1)
    assert p.red.enviado[-1] == {"t": "social", "que": "aporte", "trabajo": "pizza", "n": 30}
    p.trabajo["ganado"] = 50                                      # lo siguiente se junta hasta que pasa la espera
    p.social_paso(0.1)
    assert p.red.enviado[-1]["n"] == 30
    p.social_paso(30)
    assert p.red.enviado[-1]["n"] == 20
    n = len(p.red.enviado)
    p.trabajo = {"tipo": "taxi", "ganado": 0}
    p.social_paso(30)
    p.trabajo["ganado"] = 40
    p.social_paso(30)
    assert len(p.red.enviado) == n


@pytest.mark.parametrize("genero", ["h", "m"])
def test_los_menus_de_la_calle_igual_para_todos(robot, genero):
    from juego import menus_social
    p = _en_servidor(robot.nueva_partida(), suceso=None)
    p.j.genero = genero
    p.so()["info"]["articulos"] = [{"id": "botiquin", "clase": "objeto", "objeto": "botiquin", "nombre": "botiquines", "precio_min": 20, "precio_max": 200, "cantidad_max": 20}]
    p.so()["info"]["productos"] = [{"id": "coches_robados", "nombre": "los coches robados", "gancho": "desguace_robado"}]
    menus_social.menu(p)
    m = robot.app.pila[-1]
    textos = [o.texto for o in m.opciones]
    assert any("Dejar una nota" in t for t in textos) and any("Lonja" in t for t in textos) and any("Mercado negro" in t for t in textos)
    assert all("[o|a]" not in t and "{o}" not in t for t in textos)
    # dejar una nota de dos frases
    menus_social.dejar_nota(p)
    nota = robot.app.pila[-1]
    nota.opciones[0].accion()
    robot.app.pila[-1].opciones[-2].accion()                      # la segunda frase: la nota se deja sola al llegar al tope
    assert p.red.enviado[-1] == {"t": "social", "que": "nota", "f": ["policia", "atajo"]}
    # la lonja que llega del servidor se abre en su menú
    p.so()["esperando"] = "lonja"
    p.sv_mensaje({"t": "social", "que": "lonja", "lista": [{"id": 3, "nombre": "Blas", "art": "botiquin", "art_nombre": "botiquines", "clase": "objeto",
                                                            "objeto": "botiquin", "n": 2, "quedan": 2, "precio": 50, "queda_seg": 7200, "mio": False}]})
    lonja = robot.app.pila[-1]
    assert getattr(lonja, "es_lonja", False) and any("Blas: 2 de 2 botiquines a 50 euros" in o.texto for o in lonja.opciones)
    menus_social.mercado(p)
    assert "Los coches robados" in robot.app.pila[-1].opciones[0].texto
    menus_social.temporada(p)
    assert "No hay ningún suceso" in robot.app.pila[-1].opciones[0].texto
    assert p.social_opciones_movil() and "Lonja" in p.social_opciones_movil()[0].texto
