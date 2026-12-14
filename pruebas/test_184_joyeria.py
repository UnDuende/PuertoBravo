"""1.8.4, idea del foro: la joyería, el oro y las piedras preciosas (joyeria.py, menus_joyeria.py). La mina da la materia
prima; la joyería tasa, compra, vende, encarga con grabado y talla; el oficio de joyero tiene mano que sube; las joyas se
regalan, el anillo de pedida ayuda a prometerse y las alianzas se ponen en la boda; la joyería se atraca y lo robado se
vende al perista. Todo con su opción, y nada en un servidor."""
import json
import os
import random

import pytest

from juego import config, joyeria as J, menus_joyeria as MJ, opciones_dep, rutas


class _Siempre:
    """Un azar que siempre sale: para que la mina dé de todo."""
    def __init__(self, v=0.0):
        self.v = v

    def random(self):
        return self.v

    def uniform(self, a, b):
        return (a + b) / 2.0

    def randint(self, a, b):
        return (a + b) // 2

    def choice(self, xs):
        return xs[0]


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    return p


def _cerrar(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.pila.pop()


def _joyeria(p):
    return p.lugares["joyeria_pb"]


# ====================================================================== opciones y datos
def test_las_opciones_existen_con_su_valor_de_serie_y_viajan_con_la_partida():
    for k, serie, valores in (("joyeria", "normal", ["normal", "generosa", "exigente", "no"]), ("joyeria_seguridad", "normal", ["normal", "baja", "alta"]),
                              ("joyeria_investigacion", "normal", ["normal", "poca", "mucha", "nunca"])):
        assert config.POR_DEFECTO[k] == serie
        assert config.OPCIONES[k] == valores
        assert k in opciones_dep.FOTO


def test_las_opciones_estan_en_opciones_con_su_ayuda():
    from juego import golpes_oficios
    vistas = []

    def lista_p(clave, nombre, valores, ayuda, depende=None):
        vistas.append((clave, valores, ayuda))
        return clave

    def si_no(clave, nombre, ayuda, depende=None):
        return clave
    golpes_oficios.opciones(lista_p, si_no, opciones_dep.Depende)
    claves = {c: (v, a) for c, v, a in vistas}
    for k in ("joyeria", "joyeria_seguridad", "joyeria_investigacion"):
        assert k in claves and len(claves[k][1]) > 80
        assert set(claves[k][0]) == set(config.OPCIONES[k])


def test_los_datos_estan_en_el_json_y_el_lugar_en_puerto_bravo(robot):
    with open(os.path.join(rutas.DATOS, "joyeria.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d) == {"joyeria", "materiales_joyeria", "piezas_joyeria"}
    p = _partida(robot)
    ids = {m["id"] for m in J.MATERIALES}
    assert {"oro", "plata", "diamante", "rubi", "esmeralda", "zafiro"} <= ids
    piezas = {x["id"] for x in J.PIEZAS}
    assert {"anillo_pedida", "alianzas", "collar", "pulsera", "pendientes", "reloj", "gemelos"} <= piezas
    l = _joyeria(p)
    assert l.tipo == "joyeria" and l.mapa == "puerto_bravo" and J.nivel_seguridad(p, l) == 2
    assert J.es_suyo(p, l)
    p.cfg["joyeria"] = "no"
    assert not J.es_suyo(p, l)


def test_en_un_servidor_no_hay_joyeria(robot):
    p = _partida(robot)
    p.en_servidor = True
    try:
        assert not J.activo(p) and not J.es_suyo(p, _joyeria(p))
        assert J.hallazgo_mina(p, {}, 3, rng=_Siempre()) == []
    finally:
        p.en_servidor = False


# ====================================================================== la mina
def test_la_mina_da_oro_plata_y_piedras_en_bruto(robot):
    p = _partida(robot)
    halla = J.hallazgo_mina(p, {}, 3, rng=_Siempre())
    d = J.estado(p)
    assert len(halla) == len(J.MATERIALES)                       # de cada material, uno por turno como mucho
    assert d["metales"]["oro"] > 0 and d["metales"]["plata"] > 0
    assert len(d["piedras"]) == 4 and all(not x["tallada"] for x in d["piedras"])
    assert "brilla" in robot.dicho() or "joyero" in robot.dicho().lower()


def test_la_opcion_cambia_los_hallazgos(robot):
    p = _partida(robot, joyeria="exigente")
    assert J.hallazgo_mina(p, {}, 4, rng=_Siempre(0.06)) == [J.metal_txt("plata", 25)]      # la plata (20 %) aún sale a la mitad; el oro (10 %) ya no
    p.cfg["joyeria"] = "generosa"
    assert len(J.hallazgo_mina(p, {}, 4, rng=_Siempre(0.06))) == 3      # el doble: oro, plata y el zafiro (7 %)


def test_el_turno_entero_de_la_mina_llama_al_hallazgo(robot, monkeypatch):
    from juego import faenas, trabajos_mundo as TM
    p = _partida(robot)
    llamado = []
    monkeypatch.setattr(J, "hallazgo_mina", lambda p_, mina, v, rng=None: llamado.append(v) or [])
    f = faenas.TurnoMina.__new__(faenas.TurnoMina)
    f.p, f.mina, f.turno, f.vagonetas, f.errores = p, TM.MINAS[0], ("manana", "mañana", 360), 3, 0
    f.fin("fin")
    assert llamado == [3]


# ====================================================================== comprar, vender y tasar: sin dinero de la nada
def test_no_se_gana_dinero_comprando_y_vendiendo(robot):
    p = _partida(robot)
    for me in J.metales():
        assert J.precio_compra_metal(me["id"], 10) > J.precio_venta_metal(me["id"], 10)
    for x in J.PIEZAS:
        pz = {"pieza": x["id"], "metal": "oro", "piedra": J.piedra_de_la_casa("diamante") if x.get("piedra") else None, "calidad": 70}
        pz["valor"] = J.valor_pieza(pz)
        assert J.precio_compra_pieza(pz) > J.precio_venta_pieza(pz)
    p.j.dinero = 100000
    antes = p.j.dinero
    pz = J.comprar_pieza(p, _joyeria(p), "collar", "oro", "rubi")
    assert pz is not None and pz["cert"] and not pz["robada"]
    J.vender_pieza(p, _joyeria(p), pz["uid"])
    assert p.j.dinero < antes and not J.estado(p)["piezas"]


def test_vender_piedras_y_metal_y_tasar(robot):
    p = _partida(robot)
    J.hallazgo_mina(p, {}, 3, rng=_Siempre())
    frases = J.tasar(p, _joyeria(p))
    assert len(frases) == 6
    antes = p.j.dinero
    pd = J.estado(p)["piedras"][0]
    euros = J.vender_piedra(p, pd["uid"])
    assert euros == J.precio_venta_piedra(pd) and p.j.dinero == antes + euros
    assert J.vender_metal(p, "oro") > 0 and "oro" not in J.estado(p)["metales"]


# ====================================================================== tallar, encargar, grabar
def test_tallar_en_la_casa_sube_el_valor(robot):
    p = _partida(robot)
    J.hallazgo_mina(p, {}, 3, rng=_Siempre())
    p.j.dinero = 10000
    pd = J.estado(p)["piedras"][0]
    bruto = J.valor_piedra(pd)
    assert J.tallar_casa(p, pd["uid"])
    assert pd["tallada"] and J.valor_piedra(pd) > bruto


def test_tallar_tu_pide_mano_y_puede_romperse(robot):
    p = _partida(robot)
    J.hallazgo_mina(p, {}, 3, rng=_Siempre())
    assert not J.puede_tallar(p)
    J.estado(p)["habilidad"] = 20
    pd = J.estado(p)["piedras"][0]
    assert J.tallar_tu(p, pd["uid"], 0.0, rng=_Siempre(0.0)) is False      # con la mano justa y mal compás, se rompe
    assert pd not in J.estado(p)["piedras"]
    pd = J.estado(p)["piedras"][0]
    assert J.tallar_tu(p, pd["uid"], 1.0, rng=_Siempre(0.99)) is True and pd["tallada"]


def test_encargar_con_grabado_y_recoger_a_los_dias(robot):
    p = _partida(robot)
    l = _joyeria(p)
    p.j.dinero = 100000
    e = J.encargar(p, l, "anillo_pedida", "oro", piedra_casa="diamante", grabado="Para Lucía")
    assert e is not None and e["listo"] == p.dia + J.AJ.entero("encargo_dias")
    assert J.recoger_encargos(p, l) == []                       # aún no está
    p.dia += J.AJ.entero("encargo_dias")
    pz = J.recoger_encargos(p, l)[0]
    assert pz["grabado"] == "Para Lucía" and pz["cert"] and pz["piedra"]["piedra"] == "diamante"
    assert "Para Lucía" in J.pieza_txt(pz)


def test_grabar_una_joya_tuya(robot):
    p = _partida(robot)
    p.j.dinero = 100000
    pz = J.comprar_pieza(p, _joyeria(p), "pulsera", "plata")
    assert J.grabar(p, pz["uid"], "Siempre") and pz["grabado"] == "Siempre"


# ====================================================================== el oficio
def test_el_turno_del_taller_paga_y_sube_la_mano_y_el_rango(robot):
    p = _partida(robot)
    pieza, metal = J.encargo_cliente(p, rng=random.Random(1))
    antes = p.j.dinero
    euros = J.turno_taller(p, pieza, metal, 1.0)
    assert euros >= J.AJ("taller_paga") and p.j.dinero == antes + euros
    assert J.habilidad(p) > 0 and p.servicios_de("joyero") == 1 and J.turno_hecho_hoy(p)
    assert "Son las" in robot.dicho()


def test_hacer_una_pieza_pide_mano_y_metal_y_da_certificado(robot):
    p = _partida(robot)
    l = _joyeria(p)
    assert "mano" in J.motivo_hacer(p, "reloj", "oro")
    J.estado(p)["habilidad"] = 30
    assert "gramos" in J.motivo_hacer(p, "sortija", "oro")
    J.estado(p)["metales"]["oro"] = 20
    pz = J.hacer_pieza(p, l, "sortija", "oro", None, 1.0, grabado="Mamá")
    assert pz is not None and pz["cert"] and pz["origen"] == "tuya" and J.estado(p)["metales"]["oro"] == 15
    mala = J.hacer_pieza(p, l, "sortija", "oro", None, 0.0)
    assert mala["calidad"] < pz["calidad"]


def test_el_menu_de_la_joyeria_se_abre_y_se_puede_atracar(robot):
    p = _partida(robot)
    l = _joyeria(p)
    p.teletransportar(l.x, l.y)
    from juego import menus_juego
    menus_juego.lugar(p, l)
    t = [o.texto for o in robot.app.pila[-1].opciones]
    for esperado in ("Vender a la joyería", "Comprar una joya", "Encargar una joya a medida, con grabado", "Tallar una piedra en bruto", "Hacer tú una joya en el banco del taller"):
        assert esperado in t, t
    assert any(x.startswith("Atracar este local") for x in t)
    assert any(x.startswith("Trabajar un turno de joyero") for x in t)
    _cerrar(robot)


def test_el_joyero_esta_en_el_inventario(robot):
    p = _partida(robot)
    t = [o.texto for o in MJ.opciones_inventario(p)]
    assert t and t[0].startswith("Tu joyero")
    p.cfg["joyeria"] = "no"
    assert MJ.opciones_inventario(p) == []


# ====================================================================== las relaciones
def _pareja(p):
    pers = p.persona_social("lucia")
    r = p.relacion("lucia")
    r.update(estado="pareja", afinidad=50, citas=9, ultimo=p.dia)
    p.j.pareja = "lucia"
    return pers, r


def test_regalar_una_joya_grabada_con_su_nombre_acerca_mas(robot):
    p = _partida(robot)
    pers, r = _pareja(p)
    p.cfg["gustos_cumples"] = False          # sin gustos: a veces le disgustan las joyas, al azar, y el regalo resta
    p.j.dinero = 100000
    a = J.comprar_pieza(p, _joyeria(p), "sortija", "plata")
    b = J.comprar_pieza(p, _joyeria(p), "sortija", "plata")
    b["grabado"] = "Para Lucía"
    assert J.afinidad_regalo(b, pers) == J.afinidad_regalo(a, pers) + J.AJ.entero("grabado_bonus")
    antes = r["afinidad"]
    assert J.regalar(p, "lucia", pers, b["uid"]) > 0
    assert r["afinidad"] > antes and r["joyas"] and b not in J.estado(p)["piezas"]
    assert J.regalar(p, "lucia", pers, b["uid"]) is None


def test_las_joyas_salen_en_el_menu_de_regalo(robot):
    p = _partida(robot)
    pers, r = _pareja(p)
    p.j.dinero = 100000
    J.comprar_pieza(p, _joyeria(p), "gemelos", "plata")
    ops = MJ.opciones_regalo(p, "lucia", pers, lambda: True, lambda: True, lambda: None)
    assert len(ops) == 1 and "gemelos" in ops[0].texto


def test_el_anillo_de_pedida_ayuda_a_prometerse_y_las_alianzas_van_a_la_boda(robot):
    from juego import honrado
    p = _partida(robot)
    pers, r = _pareja(p)
    r["afinidad"] = honrado.AJ("compromiso_afinidad") - J.AJ("pedida_rebaja") + 1
    p.hon_comprometerse(pers)
    assert not r.get("compromiso")                               # sin anillo, aún es pronto
    p.j.dinero = 100000
    J.comprar_pieza(p, _joyeria(p), "anillo_pedida", "oro", "diamante")
    p.hon_comprometerse(pers)
    assert r.get("compromiso") == "prometidos" and not J.piezas_de_uso(p, "pedida")
    assert "anillo de pedida" in robot.dicho()
    J.comprar_pieza(p, _joyeria(p), "alianzas", "oro")
    p.hon_boda_celebrar(pers)
    assert r["compromiso"] == "casados" and not J.piezas_de_uso(p, "boda") and len(r["joyas"]) == 2


def test_las_joyas_se_heredan_y_las_grabadas_son_un_recuerdo(robot):
    p = _partida(robot)
    p.j.dinero = 100000
    pz = J.comprar_pieza(p, _joyeria(p), "sortija", "oro")
    pz["grabado"] = "Para siempre"
    t = J.al_heredar(p, None, "h:1", "Ana Ruiz")
    assert "Ana Ruiz" in t and pz["recuerdo"] == "Ana Ruiz"
    J.al_heredar(p, "caridad", "h:1", "Ana Ruiz")
    assert J.estado(p)["piezas"] == []


# ====================================================================== el atraco y lo robado
def _mision_atraco(p, l):
    caja = p.caja_de_local(l)
    m = {"id": "atraco_local", "pasos": [{"tipo": "eliminar", "enemigos": caja["enemigos"]}, {"tipo": "recoger"}, {"tipo": "policia", "nivel": caja["busqueda"]}],
         "recompensa": {"dinero": caja["dinero"]}}
    return caja, m


@pytest.mark.parametrize("opcion,guardias,busqueda", [("baja", 1, 4), ("normal", 2, 4), ("alta", 4, 5)])
def test_la_seguridad_de_la_joyeria_cambia_el_atraco(robot, opcion, guardias, busqueda):
    p = _partida(robot, joyeria_seguridad=opcion)
    l = _joyeria(p)
    caja, m = _mision_atraco(p, l)
    J.preparar_atraco(p, l, m)
    assert m["pasos"][0]["enemigos"][0]["n"] == guardias and m["pasos"][2]["nivel"] == busqueda
    assert m["recompensa"]["dinero"] < caja["dinero"]
    m["al_completar"]()
    rob = J.robadas(p)
    assert len(rob) == J.AJ.entero("piezas_s%d" % J.nivel_seguridad(p, l)) and all(x["robada"] for x in rob)


def test_el_atraco_de_verdad_lleva_la_mision_de_la_joyeria(robot):
    p = _partida(robot)
    l = _joyeria(p)
    p.j.armas["pistola"] = 60
    p.j.arma = "pistola"
    p.teletransportar(l.x, l.y)
    assert p.atracar_local(l)
    m = p.mision["def"]
    assert callable(m.get("al_completar")) and any(x.get("tipo") == "policia" and x["nivel"] >= 4 for x in m["pasos"])
    p.mision = None
    p.limpiar_busqueda(hablar=False)


def test_la_joyeria_reconoce_lo_robado_y_el_perista_lo_compra(robot):
    p = _partida(robot, joyeria_investigacion="nunca")
    l = _joyeria(p)
    J.botin_atraco(p, l, 2, rng=random.Random(3))
    pz = J.robadas(p)[0]
    assert J.vender_pieza(p, l, pz["uid"]) == 0 and pz in J.estado(p)["piezas"]
    emp = p.lugares["empenos"]
    ops = MJ.opciones_empenos(p, emp, lambda: None)
    assert len(ops) == 2
    antes = p.j.dinero
    euros = J.vender_perista(p, emp, pz["uid"])
    assert 0 < euros < pz["valor"] and p.j.dinero == antes + euros and p.j.puntos_busqueda == 0


def test_la_policia_investiga_la_receptacion(robot):
    p = _partida(robot, joyeria_investigacion="mucha")
    l = _joyeria(p)
    J.botin_atraco(p, l, 1, rng=random.Random(3))
    pz = J.robadas(p)[0]
    J.vender_perista(p, p.lugares["empenos"], pz["uid"], rng=_Siempre(0.0))
    assert p.j.puntos_busqueda > 0 and "receptación" in robot.dicho()


def test_al_detenerte_te_quitan_las_joyas_robadas(robot):
    p = _partida(robot)
    p.j.dinero = 100000
    J.comprar_pieza(p, _joyeria(p), "sortija", "plata")
    J.botin_atraco(p, _joyeria(p), 3, rng=random.Random(2))
    assert p.moc_requisar() == 3
    assert len(J.estado(p)["piezas"]) == 1 and not J.robadas(p)


# ====================================================================== el editor de mods
def test_el_editor_tiene_la_joyeria():
    from editor import esquema
    assert "ajuste_joyeria" in esquema.ESQUEMAS and "pieza_joyeria" in esquema.ESQUEMAS and "material_joyeria" in esquema.ESQUEMAS
    claves = {c["k"] for c in esquema.ESQUEMAS["ajuste_joyeria"]["campos"]}
    assert set(J.AJ._n) <= claves and set(J.AJ._l) <= claves
    assert any(t[0] == "joyeria" for t in esquema.TIPOS_LUGAR)
    assert {"seguridad", "joyero"} <= {c["k"] for c in esquema.ESQUEMAS["lugar"]["campos"]}
    assert {"joyeria", "materiales_joyeria", "piezas_joyeria"} <= {s[0] for s in esquema.SECCIONES}


# ====================================================================== los menús, de punta a punta
def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    o = next(o for o in m.opciones if o.texto.startswith(empieza))
    o.accion()


def test_los_menus_de_comprar_encargar_tallar_y_el_taller_funcionan(robot):
    from juego.menus import EntradaTexto
    p = _partida(robot)
    p.cfg["reflejos_solos"] = True                              # el juego de oído se resuelve solo
    l = _joyeria(p)
    p.j.dinero = 200000
    MJ.menu_comprar(p, l)
    _elegir(robot, "anillo de pedida")
    _elegir(robot, "En oro con un diamante")
    assert J.piezas_de_uso(p, "pedida")
    MJ.encargo(p, l)
    _elegir(robot, "collar")
    _elegir(robot, "oro")
    _elegir(robot, "Con un rubí de la casa")
    e = robot.app.pila[-1]
    assert isinstance(e, EntradaTexto)
    e.texto = "Para Lucía"
    e.aceptado = True
    robot.app.cerrar(e)
    _elegir(robot, "Encargarla")
    assert J.estado(p)["encargos"][0]["grabado"] == "Para Lucía"
    _cerrar(robot)
    J.hallazgo_mina(p, {}, 3, rng=_Siempre())
    MJ.menu_tallar(p, l)
    _elegir(robot, "un diamante")
    _elegir(robot, "Que la talle la casa")
    assert any(x["tallada"] for x in J.estado(p)["piedras"])
    MJ.turno(p, l)
    assert J.turno_hecho_hoy(p) and J.habilidad(p) > 0
    J.estado(p)["habilidad"] = 30
    J.estado(p)["metales"]["oro"] = 10
    MJ.hacer(p, l)
    _elegir(robot, "sortija")
    _elegir(robot, "oro")
    _elegir(robot, "un diamante")
    assert any(x.get("origen") == "tuya" for x in J.estado(p)["piezas"])
    _cerrar(robot)


def test_la_joyeria_no_cambia_la_huella_del_servidor():
    """La joyería solo se juega sin conexión: su lugar no entra en la huella, que sigue siendo la de la 1.8.3."""
    from juego import enlinea, mundo as M
    d = M.cargar_datos(traducir=False)
    assert "joyeria_pb" in M.solo_sin_conexion(d, "lugares")
    assert enlinea.huella_datos(d) == "1d0b33876ae40ff3"
