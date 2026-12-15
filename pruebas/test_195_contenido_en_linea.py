"""Issues 154 y 155: lo que se juega en línea de lo que hay sin conexión, por perfiles. Lo que no necesita un servidor ni
el juego abierto: lo que dice permite() sin conexión y en cada servidor, el techo del jugador, los motivos, la lista de
los 48 sistemas y la medida del 80 por ciento, los techos de cada fuente, que el azar del juego y el del servidor sean el
mismo, y que lo privado del personaje sobreviva a un juego anterior.

Lo que habla con un servidor está en test_195_contenido_servidor.py; la partida con varios jugadores y robots, en
test_195_ronda_contenido_enlinea.py; el rendimiento, en test_195_contenido_rendimiento_servidor.py."""
import filecmp
import json
import os

import pytest

from juego import azar_comun, config, contenido, contenido_red, contenido_techos, enlinea, rutas, tragaperras as TG
from juego import mundo as M
from juego.estado_contenido import EstadoContenido, suma
from servidor import compat, contenido as SC, liquidacion as SL, opciones

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class P:
    """Una partida de mentira: lo justo para preguntar a contenido.py."""

    def __init__(self, en_servidor=False, perfil=None, funciones=("contenido",), cfg=None, datos=None):
        self.en_servidor = en_servidor
        self.cfg = dict(config.POR_DEFECTO, **(cfg or {}))
        self.sv = {"info": {"contenido": perfil, "economia": {"tope": 1}} if perfil is not None else {}, "funciones": list(funciones)}
        self.datos = datos if datos is not None else _datos()


_DATOS = {}


def _datos():
    if not _DATOS:
        with open(os.path.join(rutas.DATOS, "contenido_en_linea.json"), encoding="utf-8") as f:
            _DATOS.update(json.load(f))
        _DATOS["requiere_capacidades"] = {"hc1": ["historias"], "nc_mapa": ["epocas", "delitos"]}
    return _DATOS


def _perfil(nombre):
    m = SC.matriz_de({"perfil_contenido": nombre})
    return {"v": 1, "perfil": nombre, "nivel": SC.nivel_de(m), "sis": m, "limites": {}}


# ------------------------------------------------------------------ el contrato es el mismo en los dos lados
def test_capacidades_fuentes_azar_y_firma_son_las_mismas_en_el_juego_y_en_el_servidor():
    assert contenido.CAPACIDADES == SC.CAPACIDADES and contenido.OLEADAS == SC.OLEADAS and set(contenido.CON_COMUN) == set(SC.CON_COMUN)
    assert contenido.FUENTES == SL.FUENTES and set(contenido_techos.SERIE) == set(SL.TECHOS_DE_SERIE) == set(contenido.FUENTES)
    assert filecmp.cmp(os.path.join(RAIZ, "juego", "azar_comun.py"), os.path.join(RAIZ, "servidor", "azar.py"), shallow=False)
    liq = {"t": "liq", "id": "ab:1", "f": {"negocios": [100, 0, 1]}, "fin": 0}
    assert contenido_red.firma_liq("reto", liq) == SL.firma_liq("reto", liq) != SL.firma_liq("otro", liq)
    assert set(contenido.SISTEMAS.values()) <= set(contenido.CAPACIDADES)
    assert set(contenido_red.TIPOS_INSTANCIA.values()) <= set(contenido.FUENTES)
    from servidor import instancias
    assert set(instancias.TIPOS) == set(contenido_red.TIPOS_INSTANCIA)


def test_los_preajustes_y_el_nivel():
    assert SC.nivel_de(SC.matriz_de({"perfil_contenido": "basico"})) == "basico"
    rol = SC.matriz_de({"perfil_contenido": "rol_completo"})
    assert rol["heridas"] == "no" and rol["reglas"] == rol["fiestas"] == rol["pesca"] == "comun" and rol["negocios"] == "privado"
    assert SC.nivel_de(rol) == "ampliado"
    assert SC.matriz_de({"perfil_contenido": "pve_realista"})["heridas"] == "privado"
    assert SC.matriz_de({"perfil_contenido": "amigos"})["heridas"] == "comun"
    medida = SC.matriz_de({"perfil_contenido": "a_medida", "cn_vida": "privado", "cn_banda": "comun"})
    assert medida["vida"] == "privado" and medida["banda"] == "privado" and medida["negocios"] == "no"      # común no vale en la banda
    assert SC.nivel_de(medida) == "mixto"
    assert SC.matriz_de({"perfil_contenido": "full"}) == rol                                               # los nombres en inglés


def test_las_opciones_del_servidor_aceptan_el_ingles_y_avisan_de_lo_arriesgado():
    limpio, problemas = opciones.validar({"perfil_contenido": "friends", "cn_vida": "Private", "cn_pesca": "shared", "cn_oficios": "comun"})
    assert limpio["perfil_contenido"] == "amigos" and limpio["cn_vida"] == "privado" and limpio["cn_pesca"] == "comun"
    assert limpio["cn_oficios"] == "privado" and any("Oficios" in x for x in problemas)
    _, problemas = opciones.validar({"perfil_contenido": "a_medida", "cn_heridas": "comun", "pvp": "si", "policia": "si"})
    assert any("arriesgado" in x for x in problemas)
    for clave in ("perfil_contenido", "techo_pct", "privado_euros_hora", "auditoria_dias", "anomalias_marca", "anomalias_retener", "instancias_max",
                  "instancia_minutos", "instancia_grupo_max") + tuple("cn_" + c for c in SC.CAPACIDADES):
        o = opciones.POR_CLAVE[clave]
        assert o.ayuda and not o.reinicio and o.seccion in ("contenido", "contenido_mas", "liquidacion"), clave
    assert opciones.valores_de_serie()["perfil_contenido"] == "basico"                                    # de serie, lo de siempre
    assert "perfil_contenido = basico" in opciones.texto_conf() and "<code>cn_heridas</code>" in opciones.html_opciones()


# ------------------------------------------------------------------ permite, el techo del jugador y los motivos
def test_sin_conexion_todo_se_permite_siempre():
    p = P(en_servidor=False, cfg={"contenido_en_linea": "basico"})
    for sistema in list(contenido.SISTEMAS) + list(contenido.CAPACIDADES) + [e["id"] for e in _datos()["contenido_en_linea"]]:
        assert contenido.permite(p, sistema), sistema
    assert not contenido.comun(p, "reglas") and contenido.ingreso(p, "negocios", 100) is False


def test_con_un_servidor_anterior_o_en_basico_no_se_enciende_nada():
    viejo = P(en_servidor=True, perfil=None, funciones=("vehiculos", "social"))
    basico = P(en_servidor=True, perfil=_perfil("basico"))
    for sistema in contenido.SISTEMAS:
        assert not contenido.permite(viejo, sistema) and not contenido.permite(basico, sistema), sistema
    assert "versión anterior" in contenido.motivo(viejo, "clientela")
    assert "apagado" in contenido.motivo(basico, "clientela")
    assert contenido.ingreso(viejo, "negocios", 500) is False and contenido.ingreso(basico, "negocios", 500) is False
    assert contenido.resumen(None).startswith("Básico") and contenido.bienvenida(basico) == ""


def test_el_techo_del_jugador_manda_por_debajo_del_servidor():
    rol = _perfil("rol_completo")
    todo = P(en_servidor=True, perfil=rol)
    assert contenido.permite(todo, "clientela") and contenido.permite(todo, "robo_casas") and not contenido.permite(todo, "heridas")
    assert contenido.comun(todo, "reglas") and not contenido.comun(todo, "clientela")
    nada = P(en_servidor=True, perfil=rol, cfg={"contenido_en_linea": "basico"})
    assert not any(contenido.permite(nada, s) for s in contenido.SISTEMAS)
    medida = P(en_servidor=True, perfil=rol, cfg={"contenido_en_linea": "a_medida", "en_linea_delitos": False, "en_linea_reglas": False})
    assert contenido.permite(medida, "clientela") and not contenido.permite(medida, "robo_casas") and not contenido.comun(medida, "reglas")
    assert "Has apagado" in contenido.motivo(medida, "robo_casas") and "Opciones" in contenido.motivo(medida, "robo_casas")
    saludo = contenido.techo_saludo(medida.cfg)
    assert saludo["techo"]["delitos"] == "no" and saludo["techo"]["vida"] == "comun" and saludo["caps"] == list(contenido.CAPACIDADES)
    assert contenido.resumen(rol).startswith("Ampliado") and "negocios" in contenido.resumen(rol)


def test_las_historias_y_los_mods_con_capacidades():
    rol = P(en_servidor=True, perfil=_perfil("rol_completo"))
    assert contenido.permite_ids(rol, "hc1") and contenido.permite_ids(rol, "nc_mapa")
    sin_epocas = P(en_servidor=True, perfil=_perfil("rol_completo"), cfg={"contenido_en_linea": "a_medida", "en_linea_epocas": False})
    assert not contenido.permite_ids(sin_epocas, "nc_mapa") and contenido.permite_ids(sin_epocas, "hc1")
    assert not contenido.permite_ids(rol, "rocaviva_mapa")              # lo que solo dice «sin conexión», nunca


def test_las_historias_de_serie_y_new_calder_dicen_sus_capacidades():
    try:
        d = M.cargar_datos(traducir=False)
    finally:
        M.restaurar_configuracion()
    req = d["requiere_capacidades"]
    assert req.get("hc1") == ["historias"] and req.get("ur1") == ["historias"]
    assert any(c == ["epocas"] for c in req.values())                    # New Calder, 1929: una escena narrativa privada
    assert {"hc1", "ur1"} <= set(M.solo_sin_conexion(d, "misiones"))      # siguen fuera de la huella
    assert enlinea.huella_datos(d) == "1d0b33876ae40ff3"


# ------------------------------------------------------------------ la lista de la issue 155 y el 80 por ciento
def test_la_lista_tiene_los_48_sistemas_con_su_clase_oleada_y_capacidad():
    lista = _datos()["contenido_en_linea"]
    assert [e["n"] for e in lista] == list(range(1, len(lista) + 1)) and len(lista) >= 48      # los 48 de la issue 155 y los de después (171)
    assert len({e["id"] for e in lista}) == len(lista)
    for e in lista:
        assert e["clase"] in "ABCDEF" and e["capacidad"] in contenido.CAPACIDADES and e["contrato"], e["id"]
        assert (e["oleada"] == 0) == (e["clase"] == "F"), e["id"]
        assert e["clase"] != "F" or e.get("motivo"), e["id"]
        for s in e["sistemas"]:
            assert s in contenido.SISTEMAS, (e["id"], s)
    assert {e["id"] for e in lista if e["clase"] == "F"} == {"alcaldia", "partidas_extremas"}
    assert next(e for e in lista if e["id"] == "epocas")["clase"] == "D"      # 1929 no queda fuera: escena narrativa privada
    assert all(x.get("motivo") for x in _datos()["nunca_en_linea"])


def jugables(p):
    """Los sistemas de la lista que se pueden jugar en línea con ese perfil, y los que no, con su motivo."""
    si, no = [], []
    for e in _datos()["contenido_en_linea"]:
        if e["clase"] == "F":
            continue
        vale = e.get("ya") or (contenido.permite(p, e["id"]) and all(contenido.permite(p, s) for s in e["sistemas"]))
        (si if vale else no).append(e)
    return si, no


def test_con_rol_completo_se_juega_en_linea_el_80_por_ciento_o_mas():
    si, no = jugables(P(en_servidor=True, perfil=_perfil("rol_completo")))
    pct = 100.0 * len(si) / (len(si) + len(no))
    assert pct >= 80.0, (pct, [e["id"] for e in no])
    assert {e["id"] for e in no} <= {"heridas", "destrozos", "guerra_calle"}       # solo lo de combate, que va aparte
    assert all(contenido.motivo(P(en_servidor=True, perfil=_perfil("rol_completo")), e["id"]) for e in no)
    si_b, _ = jugables(P(en_servidor=True, perfil=_perfil("basico")))
    assert {e["id"] for e in si_b} == {e["id"] for e in _datos()["contenido_en_linea"] if e.get("ya")}


def test_cada_oleada_se_enciende_sin_las_siguientes():
    """R5 de la 155: la oleada 1 sin la 2, la 2 sin la 3... Cada oleada enciende sus capacidades y nada de las siguientes."""
    antes = set()
    for n in range(1, 6):
        m = {c: ("privado" if contenido.OLEADAS[c] <= n else "no") for c in contenido.CAPACIDADES}
        si, _ = jugables(P(en_servidor=True, perfil={"v": 1, "nivel": "mixto", "sis": m}))
        ids = {e["id"] for e in si}
        esperado = {e["id"] for e in _datos()["contenido_en_linea"] if e["clase"] != "F" and (e.get("ya") or all(
            contenido.OLEADAS[c] <= n for c in [e["capacidad"]] + [contenido.SISTEMAS[x] for x in e["sistemas"]]))}
        assert ids == esperado and antes <= ids, n
        antes = ids
    assert len(antes) > len(jugables(P(en_servidor=True, perfil={"v": 1, "sis": {"vida": "privado", "oficios": "privado"}}))[0]) > 2


# ------------------------------------------------------------------ los techos que van al servidor
def test_cada_fuente_tiene_su_techo_y_el_mundo_del_servidor_no_cambia_de_huella():
    m = enlinea.mundo_servidor()
    t = m["techos"]
    assert m["huella"] == "1d0b33876ae40ff3"
    assert set(t["fuentes"]) == set(contenido.FUENTES) and all(int(v) > 0 for v in t["fuentes"].values())
    assert set(t["instancias"]) == set(contenido_red.TIPOS_INSTANCIA)
    assert set(t["tragaperras"]["maquinas"]) == {x["id"] for x in TG.maquinas() if x.get("modo") != "historia"}      # las de historia no se juegan en un servidor
    assert t["fiestas"]["ano"] > 0 and t["fiestas"]["dias"]
    try:
        reglas = M.cargar_datos(traducir=False)["reglas"]
    finally:
        M.restaurar_configuracion()
    assert {r["id"] for r in t["reglas"]} <= contenido_techos.anunciables(reglas)
    with open(os.path.join(RAIZ, "servidor", "mundo.json"), encoding="utf-8") as f:
        assert json.load(f)["techos"] == t, "servidor/mundo.json no está al día: herramientas/exportar_mundo_servidor.py"


# ------------------------------------------------------------------ el azar con semilla
class _Mesa:
    """Lo que necesita una jugada de tragaperras para contar lo que paga."""

    def __init__(self):
        self.cobrado = 0
        self.cfg = dict(config.POR_DEFECTO)
        self.en_servidor = False

        class J:
            dinero = 0

            class negocios_mas:
                botes = {}
        self.j = J

    def dar_dinero(self, n, motivo=None):
        self.cobrado += n

    def son(self, *a, **k):
        pass


@pytest.mark.parametrize("mid", ["clasica", "frutas_bar", "cinco_rodillos", "rueda", "escalera"])
def test_el_servidor_repite_las_tiradas_igual_que_el_juego(mid):
    maq = TG.maquina(mid)
    tp = enlinea.mundo_servidor()["techos"]["tragaperras"]
    cuantas = 0
    for idx in range(300):
        mesa = _Mesa()
        jug = TG.Jugada(mesa, maq)
        jug.lineas = max(maq.get("lineas") or [1])
        jug.rng = azar_comun.Generador("semilla-de-prueba", idx)
        getattr(jug, "_t_" + maq["modo"])()
        dec = None
        if maq["modo"] == "retener" and jug.puede_retener:
            dec = [0, 2]
            jug.retenidos = set(dec)
            jug.volver_a_tirar()
        elif maq["modo"] == "escalera" and jug.premio:
            dec = [jug.carta < 8, True]
            for alto in dec:
                if jug.premio:
                    jug.doblar(alto)
            jug.cobrar()
        r = azar_comun.tirada("semilla-de-prueba", idx, tp["maquinas"][mid], jug.apuesta, jug.lineas, dec, tp["giros_gratis"], tp["doblar_max"])
        assert r["paga"] == mesa.cobrado, (mid, idx, dec)
        cuantas += bool(mesa.cobrado)
    assert cuantas > 3                                       # alguna paga: la prueba mira algo


def test_el_generador_da_lo_mismo_con_la_misma_semilla_y_otra_cosa_con_otra():
    a = [azar_comun.Generador("s", 7).random() for _ in range(3)]
    b = [azar_comun.Generador("s", 7).random() for _ in range(3)]
    c = [azar_comun.Generador("s", 8).random() for _ in range(3)]
    assert a == b != c and all(0 <= x < 1 for x in a)
    g = azar_comun.Generador("s", 1)
    assert all(1 <= g.randint(1, 6) <= 6 for _ in range(200))


# ------------------------------------------------------------------ lo privado del personaje
def test_lo_privado_del_personaje_sobrevive_a_un_juego_anterior_y_su_suma_cuadra():
    e = EstadoContenido()
    e.seq, e.pend, e.ins, e.activos = 5, [{"id": "a:5"}], {"id": 3, "tipo": "robo_casa"}, ["pb_cine"]
    d = e.a_dict()
    assert d["cn_suma"] == suma(d) == SC.suma_estado(d)
    nueva = {"jugador": {"dinero": 10, "banco": 5}}                     # lo que guarda un juego de la 1.8.5, que no sabe de esto
    vieja = {"jugador": dict(d, dinero=3)}
    fundida = compat.fundir_partida(nueva, vieja, None)
    otra = EstadoContenido()
    otra.de_dict(fundida["jugador"])
    assert otra.seq == 5 and otra.activos == ["pb_cine"] and fundida["jugador"]["dinero"] == 10


@pytest.mark.parametrize("lider, op", [(True, "fin"), (False, "salir")])
def test_una_escena_privada_sin_interfaz_se_cierra_al_volver(lider, op):
    """El cliente no puede reconstruir la escena local: no debe dejar al jugador marcado como «a salvo» sin salida."""
    from types import SimpleNamespace
    c = object.__new__(contenido_red.ContenidoRed)
    dichos, enviados = [], []
    j = SimpleNamespace(contenido=SimpleNamespace(ins=None))
    c.p = SimpleNamespace(j=j, decir=lambda texto, *a, **k: dichos.append(texto))
    c.enviar = lambda que, **mas: enviados.append((que, mas))
    c.mensaje({"que": "recuperar", "id": 7, "tipo": "turbio", "punto": 123, "lider": lider})
    assert c.j.contenido.ins is None
    assert enviados and enviados[0][0] == "ins" and enviados[0][1]["op"] == op
    if lider:
        assert enviados[0][1] == {"op": "fin", "id": 7, "valor": 123, "delito": 0, "res": "cortado"}
    else:
        assert enviados[0][1] == {"op": "salir", "id": 7}
    assert "no se puede reabrir" in dichos[-1]
