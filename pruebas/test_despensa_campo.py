"""La despensa del campo (despensa_campo.py): de la granja a la cocina de casa y al restaurante.

Cubre: cesta_granja, despensa_campo, productos y recetas nuevos de vida.json, menús de la granja y del sitio,
despiece exacto de leche y leche de cabra, huevos por media docena, obrador, tope diario de restaurante y apagado.
"""
import random
from types import SimpleNamespace

import pygame

from ayudas import elegir, partida, texto
from juego import compra as C, contenido, despensa_campo as DC, menus_trabajos_mundo as MT, mundo as M, trabajos_mundo as TM
from juego.menus import Menu


class _Azar:
    def __init__(self, valor=0.99):
        self.valor = valor

    def random(self):
        return self.valor

    def choice(self, seq):
        return seq[0]

    def uniform(self, a, b):
        return a


def _partida(robot, **opciones):
    p = partida(robot, dinero=100000, **opciones)
    p.dia = 15
    p.j.veh = None
    if "v01" not in p.completadas:
        p.completadas.append("v01")
    p.j.mundo_vida.granja = True
    return p


def _campo():
    return next(c for c in TM.CAMPOS if c["id"] == "villaseca")


def _entrada(p, pid, origen=None):
    e = next((x for x in p.datos["cesta_granja"] if x["id"] == pid and (origen is None or x["origen"] == origen)), None)
    assert e is not None, (pid, origen)
    return e


def _dar(p, casa, *ids):
    for pid in ids:
        p._meter(p.despensa(casa), p._lote_de(p.producto(pid), 1))


# ====================================================================== datos y esquema
def test_los_productos_y_las_recetas_nuevos_son_validos():
    d = M.cargar_datos(traducir=False)
    M.restaurar_configuracion()
    prods = {x["id"]: x for x in d["productos"]}
    assert len(prods) == len(d["productos"])
    for pid in ("harina", "aceite", "vinagre", "sal", "azucar", "pimenton", "hierbas", "vino", "mermelada",
                "tomate_conserva", "mantequilla", "fresas", "cerezas", "melocotones", "higos", "almendras",
                "habas", "judias", "zanahorias", "calabacines", "espinacas", "acelgas", "rabanos", "melon", "leche_cabra"):
        assert pid in prods, pid
        assert prods[pid]["nombre"] and prods[pid]["pasillo"] in {x["id"] for x in d["pasillos"]}
        assert prods[pid]["precio"] > 0 and prods[pid]["sitio"] in ("nevera", "despensa")
    recetas = {x["id"]: x for x in d["recetas"]}
    for rid in ("tostadas_tomate", "gazpacho", "pisto", "menestra", "ensalada_granja", "revuelto_calabacin",
                "arroz_verduras", "pollo_al_ajillo", "migas", "arroz_con_leche", "natillas", "tarta_fruta",
                "crepes", "pizza_casera", "mermelada_tostada", "batido_fresas"):
        r = recetas[rid]
        assert r["fuego"] in ("no", "freir", "hervir") and r["raciones"] >= 1 and r["minutos"] >= 1
        assert all(i in prods for i in r["ingredientes"]), (rid, [i for i in r["ingredientes"] if i not in prods])
        assert len(set(r["ingredientes"])) == len(r["ingredientes"])


def test_la_tabla_de_la_cesta_apunta_a_productos_y_origenes_conocidos():
    d = M.cargar_datos(traducir=False)
    M.restaurar_configuracion()
    prods = {x["id"] for x in d["productos"]}
    assert DC.AJ.seccion == "despensa_campo"
    assert d["despensa_campo"] and d["cesta_granja"]
    for e in d["cesta_granja"]:
        assert e["id"] in prods and e["origen"] in ("huerto", "agronomia", "ganaderia", "agroindustria")
        assert float(e["kg_por_unidad"]) > 0
    ids = [e["id"] for e in d["cesta_granja"]]
    assert len(ids) == len(set(ids))                                 # un producto entra una sola vez en la cesta
    assert d["despensa_campo"][0]["restaurante_tope"] == DC.AJ.entero("restaurante_tope")


# ====================================================================== la cesta: huerto a la cocina
def test_la_cosecha_del_huerto_va_a_la_bolsa_y_se_cocina_en_casa(robot):
    p = _partida(robot)
    j = p.j
    j.huerto.cosecha = {"lechugas": 5, "tomates": 3}
    e = _entrada(p, "lechuga", "huerto")
    assert p.sis.despensa_campo.llevar(e, 1) == 1
    assert j.huerto.cosecha["lechugas"] == 4
    assert p._total(j.encima) == 1
    lote = next(x for x in j.encima if x["id"] == "lechuga")
    assert lote["n"] == 1 and lote["cad"] > p.dia
    # el resto cabe hasta el límite de la bolsa
    assert p.sis.despensa_campo.llevar(e, 100) == 4
    assert j.huerto.cosecha.get("lechugas", 0) == 0
    assert p._total(j.encima) == 5
    # a casa: se guarda en la despensa/nevera y se cocina una ensalada de la granja
    casa = p.lugares["casa_abuela"]
    assert p.guardar_compra(casa)[0] == 5
    assert any(x["id"] == "lechuga" for x in p.despensa(casa))
    _dar(p, casa, "tomates", "pimientos", "aceite", "sal")
    C.AJ.configurar({"cocina": [{"id": "general", "falta_prob": 0, "prob_quemado": 0, "prob_especial": 0,
                                 "practica_especial": 0, "oferta_descuento": 0}]})
    try:
        r = next(x for x in C.recetas(p) if x["id"] == "ensalada_granja")
        j.hambre, j.sed, j.salud, j.animo = 80.0, 60.0, 50.0, 50.0
        dicho = p.cocinar(casa, r, _Azar())
        assert dicho and "Te sirves un plato" in dicho and any(x.get("plato") == "ensalada_granja" for x in p.despensa(casa))
        assert sum(x.get("n", 0) for x in p.despensa(casa) if x.get("id") == "lechuga") == 4   # gastó una lechuga de la granja
    finally:
        M.cargar_datos()


def test_la_bolsa_llena_no_deja_llevar_mas(robot):
    p = _partida(robot)
    j = p.j
    j.huerto.cosecha = {"lechugas": 40}
    e = _entrada(p, "lechuga", "huerto")
    assert p.sis.despensa_campo.llevar(e, 100) == C.AJ.entero("capacidad_encima")
    assert p.encima_cabe() == 0
    assert p.sis.despensa_campo.llevar(e, 1) == 0
    assert "No te cabe más encima" in robot.dicho()


def test_el_menu_de_la_granja_ofrece_la_cesta_y_lleva_una_unidad(robot):
    p = _partida(robot)
    p.j.huerto.cosecha = {"lechugas": 3}
    MT.menu_campo(p, p.lugares["vs_cooperativa"], _campo())
    elegir(robot, "Tu granja")
    ops = [texto(o) for o in robot.app.pila[-1].opciones]
    assert any("La cesta de la granja: 3 cosas" in t for t in ops)
    elegir(robot, "La cesta de la granja")
    elegir(robot, "Llevar 1: Lechuga")
    assert p._total(p.j.encima) == 1 and p.j.huerto.cosecha["lechugas"] == 2
    assert isinstance(robot.app.pila[-1], Menu)
    robot.tecla(pygame.K_ESCAPE)
    robot.tecla(pygame.K_ESCAPE)
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is p


# ====================================================================== ganado y obrador: unidades exactas
def test_la_leche_de_vaca_y_la_de_cabra_se_separan(robot):
    p = _partida(robot)
    j = p.j
    j.ganaderia.rebano = {"vaca": {"adultos": 2, "crias": 0, "salud": 100, "hambre": 0},
                          "cabra": {"adultos": 2, "crias": 0, "salud": 100, "hambre": 0}}
    j.ganaderia.productos = {"vaca": 5.0, "cabra": 3.0}
    s = p.sis.despensa_campo
    assert s._existencias(_entrada(p, "leche", "ganaderia")) == 5.0
    assert s._existencias(_entrada(p, "leche_cabra", "ganaderia")) == 3.0
    assert s.llevar(_entrada(p, "leche", "ganaderia"), 2) == 2
    assert j.ganaderia.productos["vaca"] == 3.0 and j.ganaderia.productos["cabra"] == 3.0
    assert s.llevar(_entrada(p, "leche_cabra", "ganaderia"), 1) == 1
    assert j.ganaderia.productos["cabra"] == 2.0
    assert p.sis.ganaderia.existencias("leche", exacto=False) == 5.0
    assert p.sis.ganaderia.existencias("leche", exacto=True) == 3.0
    assert p.sis.ganaderia.existencias("leche_cabra", exacto=True) == 2.0
    assert any(x["id"] == "leche" for x in j.encima) and any(x["id"] == "leche_cabra" for x in j.encima)


def test_los_huevos_salen_por_media_docena(robot):
    p = _partida(robot)
    j = p.j
    j.ganaderia.rebano = {"gallina": {"adultos": 3, "crias": 0, "salud": 100, "hambre": 0}}
    j.ganaderia.productos = {"gallina": 14.0}
    e = _entrada(p, "huevos", "ganaderia")
    assert p.sis.despensa_campo._unidades(e) == 2
    assert p.sis.despensa_campo.llevar(e, 1) == 1
    assert j.ganaderia.productos["gallina"] == 8.0
    assert next(x for x in j.encima if x["id"] == "huevos")["n"] == 1


def test_el_obrador_entra_en_la_cesta(robot):
    p = _partida(robot)
    j = p.j
    j.agroindustria.obrador = 1
    j.agroindustria.producto = {"harina": 4, "queso": 2}
    s = p.sis.despensa_campo
    assert s.llevar(_entrada(p, "harina", "agroindustria"), 3) == 3
    assert j.agroindustria.producto["harina"] == 1 and j.agroindustria.producto["queso"] == 2
    assert p.sis.agroindustria.existencias("harina") == 1
    assert p.sis.agroindustria.quitar("harina", 10) == 1
    assert "harina" not in j.agroindustria.producto


# ====================================================================== restaurantes y tope diario
def test_vender_lo_de_la_granja_a_un_restaurante_paga_mas_y_tiene_tope(robot):
    p = _partida(robot)
    j = p.j
    j.huerto.cosecha = {"lechugas": 20, "fresas": 5}
    s = p.sis.despensa_campo
    l = SimpleNamespace(tipo="restaurante", nombre="Mesón de prueba")
    ops = s.opciones_lugar(l)
    assert len(ops) == 1 and "Vender lo de la granja" in texto(ops[0])
    dinero = j.dinero
    euros = s.vender_restaurante(l)
    tope = DC.AJ.entero("restaurante_tope")
    # lo más caro primero: 5 fresas (3 €) y 7 lechugas (1 €) = 15 + 7 = 22 -> 22 * 1,15 = 25,3 -> 25
    assert euros == round((5 * 3 + 7 * 1) * 1.15)
    assert j.dinero == dinero + euros
    assert j.huerto.cosecha == {"lechugas": 13}
    assert j.despensa_campo.rest_dia == p.dia and j.despensa_campo.rest_hecho == tope
    assert j.despensa_campo.stats == {"restaurante": tope}
    # el mismo día ya no compra nadie: ni dinero ni stock
    otro = SimpleNamespace(tipo="bar", nombre="Bar de la esquina")
    assert s.vender_restaurante(otro) == 0 and j.dinero == dinero + euros
    assert "Hoy ya le has llevado" in robot.dicho()
    assert s.opciones_lugar(otro) and "Hoy ya has surtido" in texto(s.opciones_lugar(otro)[0])
    # al día siguiente vuelve el tope
    p.dia += 1
    assert s.vender_restaurante(otro) > 0 and j.despensa_campo.rest_dia == p.dia
    assert j.despensa_campo.rest_hecho == tope


def test_el_restaurante_solo_compra_a_sitios_de_comer(robot):
    p = _partida(robot)
    p.j.huerto.cosecha = {"lechugas": 3}
    s = p.sis.despensa_campo
    for tipo in ("tienda", "farmacia", "cooperativa", ""):
        assert s.opciones_lugar(SimpleNamespace(tipo=tipo, nombre="X")) == []
        assert s.vender_restaurante(SimpleNamespace(tipo=tipo, nombre="X")) == 0
    assert s.opciones_lugar(SimpleNamespace(tipo="meson", nombre="Mesón")) != []


def test_sin_genero_no_sale_la_opcion_de_vender(robot):
    p = _partida(robot)
    s = p.sis.despensa_campo
    assert s.opciones_lugar(SimpleNamespace(tipo="restaurante", nombre="Mesón")) == []
    assert s.opciones_granja(object, lambda: None) == []


# ====================================================================== apagado y en línea
def test_con_la_opcion_apagada_no_hay_cesta_ni_restaurante(robot):
    p = _partida(robot)
    p.cfg["despensa_campo"] = False
    p.j.huerto.cosecha = {"lechugas": 5}
    s = p.sis.despensa_campo
    assert not s.si() and s.disponibles() == []
    assert s.llevar(_entrada(p, "lechuga", "huerto"), 1) == 0
    assert s.opciones_granja(object, lambda: None) == []
    assert s.opciones_lugar(SimpleNamespace(tipo="restaurante", nombre="X")) == []
    assert p.j.huerto.cosecha["lechugas"] == 5 and not p.j.encima


def test_en_servidor_necesita_la_capacidad_vida(robot):
    p = _partida(robot)
    p.en_servidor = True
    p.sv = {"info": {"contenido": {"sis": {"vida": "no"}}}}
    assert not contenido.permite(p, "despensa_campo") and not p.sis.despensa_campo.si()
    p.sv = {"info": {"contenido": {"sis": {"vida": "privado"}}}}
    assert contenido.permite(p, "despensa_campo") and p.sis.despensa_campo.si()
    assert contenido.cap_de(p, "despensa_campo") == "vida"

# ====================================================================== envasado y frío
def test_envasado_camara_y_venta_con_mejor_precio(robot):
    p = _partida(robot)
    s, j = p.sis.despensa_campo, p.j
    j.huerto.cosecha = {"lechugas": 10}
    e = _entrada(p, "lechuga", "huerto")
    assert s.envasar(e, 2) == 0 and "cámara frigorífica" in robot.dicho()
    assert s.comprar_nevera() and s.nevera_comprada()
    assert not s.comprar_nevera()
    assert s.comprar_envases(5) == 5 and j.despensa_campo.envases == 5
    assert s.envasar(e, 2) == 2
    assert j.huerto.cosecha["lechugas"] == 8 and s.total_envasado() == 2 and j.despensa_campo.envases == 3
    assert j.despensa_campo.lotes[0]["caduca"] == p.dia + DC.AJ.entero("conserva_dias")
    l = p.lugares["vs_cooperativa"]
    ops = s.opciones_lugar(l)
    assert any("conservas de la cámara" in texto(o) for o in ops)
    prod = p.producto("lechuga")
    esperado = max(1, int(round(2 * prod["precio"] * (1 + DC.AJ("conserva_extra_pct") / 100.0))))
    dinero = j.dinero
    assert s.vender_conservas() == esperado and j.dinero == dinero + esperado
    assert s.conservas() == [] and j.despensa_campo.stats["conservas_vendidas"] == 2


def test_la_camara_tiene_tope_y_las_conservas_caducan(robot):
    p = _partida(robot)
    s, j = p.sis.despensa_campo, p.j
    j.huerto.cosecha = {"lechugas": 60}
    s.comprar_nevera()
    s.comprar_envases(60)
    e = _entrada(p, "lechuga", "huerto")
    cap = DC.AJ.entero("nevera_cap")
    assert s.envasar(e) == cap and s.total_envasado() == cap
    assert s.envasar(e, 1) == 0 and "llena" in robot.dicho()
    p.dia += DC.AJ.entero("conserva_dias") + 1
    assert s.conservas() == [] and j.despensa_campo.stats["caducadas"] == cap
    assert s.vender_conservas() == 0
