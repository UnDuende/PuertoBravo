"""La despensa del campo (despensa_campo.py): lo que da tu granja llega a tu cocina, a los restaurantes, a tu casa rural
y al compostador, sin otro inventario: se saca de donde ya está (el huerto, el silo, el ganado y el obrador).

Se comprueba jugando: la cesta se coge desde el menú de Tu granja y se cocina en casa; los restaurantes pagan de verdad,
entre lo de la cooperativa y lo de la tienda, con el menú del día y su tope; la casa rural ahorra en desayunos y cobra
las catas; la comida que se echa a perder se hace compost y se echa en la parcela; la opción tiene sus tres grados."""
import json
import os
from types import SimpleNamespace

import pygame

from ayudas import elegir, partida, texto
from juego import compra as C, config, contenido, despensa_campo as DC, huerto as H
from juego import menus_juego, menus_trabajos_mundo as MT, rutas, trabajos_mundo as TM
from juego.entidades import Jugador
from juego.menus import Menu, Opcion


class _Azar:
    def __init__(self, *valores):
        self.valores, self.i = list(valores) or [0.99], 0

    def random(self):
        v = self.valores[min(self.i, len(self.valores) - 1)]
        self.i += 1
        return v

    def choice(self, seq):
        return list(seq)[0]

    def uniform(self, a, b):
        return (a + b) / 2.0


def _partida(robot, **opciones):
    p = partida(robot, dinero=100000, **opciones)
    p.lluvia = False
    p.dia = 15
    p.j.mundo_vida.granja = True
    return p


def _campo():
    return next(c for c in TM.CAMPOS if c["id"] == "villaseca")


def _entrada(pid, origen):
    return next(x for x in DC.CESTA if x["id"] == pid and x["origen"] == origen)


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.personas = []
    robot.frames(1)
    return l


def _restaurante(p):
    return next(l for l in p.lugares.values() if l.tipo == "comida")


# ====================================================================== los datos
def test_la_cesta_apunta_a_productos_de_la_despensa_y_a_lo_que_da_la_granja():
    d = json.load(open(os.path.join(rutas.DATOS, "trabajos_mundo.json"), encoding="utf-8"))
    vida = json.load(open(os.path.join(rutas.DATOS, "vida.json"), encoding="utf-8"))
    prods = {x["id"] for x in vida["productos"]}
    recetas = {r["id"] for r in d["recetas_obrador"]}
    frutos = {f["fruto"] for f in d["frutales"]} | {h["id"] for h in d["hortalizas"]}
    especies = {e["id"]: e for e in json.load(open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8"))["especies_ganaderia"]}
    for e in d["cesta_granja"]:
        assert (e.get("producto") or e["id"]) in prods, e
        clave = e["clave"]
        assert {"huerto": clave in frutos, "agronomia": clave in {c["id"] for c in d["cultivos"]}, "agroindustria": clave in recetas,
                "ganaderia": clave in {x.get("producto") for x in especies.values()}, "carne": clave in especies,
                "apicultura": clave in ("miel", "cera")}[e["origen"]], e
    assert len({e["id"] for e in d["cesta_granja"]}) == len(d["cesta_granja"])         # cada entrada, su identificador
    assert {e["clave"] for e in d["cesta_granja"] if e.get("producto") == "carne_picada"} == {"vaca", "cerdo"}
    general = d["despensa_campo"][0]
    assert set(general) == set(DC.AJ._n) | set(DC.AJ._l) | {"id"}
    assert all(general[k] == v for k, v in DC.AJ._n.items()) and all(general[k] == v for k, v in DC.AJ._l.items())
    # las recetas nuevas del obrador, y la sidra sale de las manzanas, no de cualquier fruta
    assert {"pan", "pasta", "tomate_frito", "yogur", "cerveza", "sidra"} <= recetas
    assert next(r for r in d["recetas_obrador"] if r["id"] == "sidra")["crudo"] == "manzanas"


def test_las_recetas_nuevas_de_la_cocina_tienen_sus_ingredientes_y_un_fuego_que_existe():
    vida = json.load(open(os.path.join(rutas.DATOS, "vida.json"), encoding="utf-8"))
    prods = {x["id"]: x for x in vida["productos"]}
    for r in vida["recetas"]:
        assert r["fuego"] in C.FUEGOS and all(i in prods for i in r["ingredientes"]), r["id"]
        assert r["sed"] >= 0 and r["hambre"] > 0, r["id"]
    # lo fresco del huerto se vende también en las tiendas; solo la leche de cabra sale únicamente de la granja
    assert [x["id"] for x in vida["productos"] if x.get("solo_granja")] == ["leche_cabra"]
    for pid in ("te_hierbas", "te_menta", "te_manzanilla", "refresco_sirope"):
        assert prods[pid]["bebida"] and C.clase(prods[pid]) == "bebida"
    assert not any(pid in prods for pid in ("aceite_oliva", "aguardiente"))          # sin repetir el aceite ni bebidas sin efecto


# ====================================================================== la cesta, a casa y a la cocina
def test_la_cosecha_del_huerto_va_a_la_bolsa_desde_tu_granja_y_se_cocina_en_casa(robot):
    p = _partida(robot)
    j = p.j
    j.huerto.cosecha = {"lechugas": 3}
    MT.menu_campo(p, p.lugares["vs_cooperativa"], _campo())
    elegir(robot, "Tu granja")
    elegir(robot, "La cesta de la granja: 3 cosas")
    elegir(robot, "Lechuga: 3 en la granja")
    assert j.huerto.cosecha["lechugas"] == 2 and p._total(j.encima) == 1
    assert "lechuga (1)" in robot.dicho() and isinstance(robot.app.pila[-1], Menu)
    elegir(robot, "Llevarte todo lo que quepa de lechuga: 2")
    assert j.huerto.cosecha.get("lechugas", 0) == 0 and p._total(j.encima) == 3
    for _ in range(3):
        robot.tecla(pygame.K_ESCAPE)
    # en casa se guarda y se cocina con lo de la granja
    casa = p.lugares["casa_abuela"]
    assert p.guardar_compra(casa)[0] == 3
    for pid in ("tomates", "pimientos", "aceite"):
        p._meter(p.despensa(casa), p._lote_de(p.producto(pid), 1))
    C.AJ.configurar({"cocina": [{"id": "general", "prob_quemado": 0, "prob_especial": 0, "practica_especial": 0}]})
    r = next(x for x in C.recetas(p) if x["id"] == "ensalada_granja")
    j.hambre, j.sed, j.salud = 80.0, 60.0, 50.0
    assert "Te sirves un plato" in p.cocinar(casa, r, _Azar())
    assert sum(x["n"] for x in p.despensa(casa) if x.get("id") == "lechuga") == 2


def test_los_lotes_de_la_cesta_salen_con_su_medida(robot):
    p = _partida(robot)
    j, s = p.j, p.sis.despensa_campo
    j.ganaderia.rebano = {"gallina": {"adultos": 3, "crias": [], "salud": 100, "hambre": 0},
                          "vaca": {"adultos": 1, "crias": [], "salud": 100, "hambre": 0},
                          "cabra": {"adultos": 1, "crias": [], "salud": 100, "hambre": 0}}
    j.ganaderia.productos = {"gallina": 14.0, "vaca": 5.0, "cabra": 3.0}
    j.ganaderia.carne = {"gallina": 2.5}
    j.agroindustria.obrador = 2
    j.agroindustria.producto = {"queso": 1}
    assert s.llevar(_entrada("huevos", "ganaderia"), 5) == 2                 # 14 huevos: dos medias docenas, y sobran dos
    assert j.ganaderia.productos["gallina"] == 2.0
    assert s.llevar(_entrada("leche", "ganaderia"), 2) == 2                  # la de vaca no toca la de cabra
    assert j.ganaderia.productos["vaca"] == 3.0 and j.ganaderia.productos["cabra"] == 3.0
    assert s.llevar(_entrada("pollo", "carne"), None) == 2                   # la carne de tus gallinas, por kilos
    assert abs(j.ganaderia.carne["gallina"] - 0.5) < 1e-6
    assert s.llevar(_entrada("queso", "agroindustria"), 1) == 1               # un queso curado de un kilo, cuatro cuñas
    assert "queso" not in j.agroindustria.producto
    en_bolsa = {x["id"]: x["n"] for x in j.encima}
    assert en_bolsa == {"huevos": 2, "leche": 2, "pollo": 2, "queso": 4}


def test_la_bolsa_llena_no_deja_llevar_mas(robot):
    p = _partida(robot)
    p.j.huerto.cosecha = {"lechugas": 40}
    s = p.sis.despensa_campo
    assert s.llevar(_entrada("lechuga", "huerto")) == C.AJ.entero("capacidad_encima")
    assert s.llevar(_entrada("lechuga", "huerto"), 1) == 0 and "No te cabe más encima" in robot.dicho()


# ====================================================================== los restaurantes y el menú del día
def test_el_restaurante_paga_algo_mas_que_la_cooperativa_y_tiene_tope(robot):
    p = _partida(robot)
    j, s = p.j, p.sis.despensa_campo
    j.huerto.cosecha = {"lechugas": 30}
    e = _entrada("lechuga", "huerto")
    base = H.producto("lechugas")["precio_kg"]
    menu = 1.0 + DC.AJ("menu_pct") / 100.0 if "lechuga" in s.menu_del_dia() else 1.0
    precio = base * (1.0 + DC.AJ("restaurante_pct") / 100.0) * menu
    assert abs(s._precio_rest(e) - precio) < 1e-9
    assert base < s._precio_rest(e) / menu < base * 1.5                     # algo más que la cooperativa, sin pasarse
    l = _ir(robot, p, _restaurante(p).id)
    menus_juego.lugar(p, l)
    tope = DC.AJ.entero("restaurante_tope")
    esperado = max(1, int(round(tope * precio)))
    dinero = j.dinero
    elegir(robot, "Vender a la cocina lo de tu granja: {n} unidades, {e}".format(n=tope, e="1 euro" if esperado == 1 else f"{esperado} euros"))
    assert j.dinero == dinero + esperado and j.huerto.cosecha["lechugas"] == 30 - tope
    assert "euros" in robot.dicho() or "euro" in robot.dicho()
    # el mismo día ya no compra nadie más
    assert s.vender_restaurante(l) == 0 and j.dinero == dinero + esperado
    assert texto(s.opciones_lugar(l)[0]).startswith("Hoy los restaurantes ya no te compran")
    p.dia += 1
    assert s.vender_restaurante(l) > 0


def test_el_menu_del_dia_se_vende_primero_y_paga_mas(robot):
    p = _partida(robot)
    j, s = p.j, p.sis.despensa_campo
    j.huerto.cosecha = {k: 50 for k in ("lechugas", "rabanos", "espinacas", "acelgas", "zanahorias", "judias", "calabacines", "pimientos", "fresas")}
    huerta = {e["id"] for e, _ in s.entradas()}
    for p.dia in range(15, 80):                                                  # un día cuyo menú pide algo de la huerta
        if s.menu_del_dia() & huerta:
            break
    menu = s.menu_del_dia()
    assert menu & huerta and len(menu) == DC.AJ.entero("menu_platos") and menu == s.menu_del_dia()
    pedido = s._pedido()
    assert pedido[0][0]["id"] in menu                                          # lo del menú, lo primero
    e = pedido[0][0]
    assert abs(s._precio_rest(e) - s._precio_origen(e) * (1 + DC.AJ("restaurante_pct") / 100.0) * (1 + DC.AJ("menu_pct") / 100.0)) < 1e-9
    fuera = next(x for x in s.entradas() if x[0]["id"] not in menu)[0]
    assert abs(s._precio_rest(fuera) - s._precio_origen(fuera) * (1 + DC.AJ("restaurante_pct") / 100.0)) < 1e-9


def test_solo_compran_los_sitios_de_comer_y_no_con_solo_para_casa(robot):
    p = _partida(robot)
    p.j.huerto.cosecha = {"lechugas": 3}
    s = p.sis.despensa_campo
    for tipo in ("tienda", "farmacia", "cine"):
        assert s.opciones_lugar(SimpleNamespace(tipo=tipo, nombre="X")) == []
    assert s.opciones_lugar(SimpleNamespace(tipo="taberna", nombre="Taberna")) != []
    p.cfg["despensa_campo"] = "casa"
    assert s.si() and not s.vende()
    assert s.opciones_lugar(SimpleNamespace(tipo="taberna", nombre="Taberna")) == []
    assert s.llevar(_entrada("lechuga", "huerto"), 1) == 1                    # la cesta sigue
    p.cfg["despensa_campo"] = "no"
    assert s.llevar(_entrada("lechuga", "huerto"), 1) == 0 and s.opciones_granja(Menu, lambda: None) == []
    assert p.j.huerto.cosecha["lechugas"] == 2


# ====================================================================== la casa rural
def test_los_desayunos_de_la_casa_rural_salen_de_tu_granja(robot):
    p = _partida(robot)
    cv = p.sis.campo_vida
    l = p.lugares["vs_granja"]
    p.j.propiedades.append("vs_granja")
    assert "casa rural" in cv.abrir_casa(l)
    p.j.ganaderia.rebano = {"gallina": {"adultos": 3, "crias": [], "salud": 100, "hambre": 0}}
    p.j.ganaderia.productos = {"gallina": 12.0}
    banco = p.j.banco
    cv._casa_noche(_Azar(0.0, 0.0, 0.99))                     # las dos habitaciones llenas
    ahorro = 2 * DC.AJ.entero("desayuno_ahorro")
    assert p.j.banco == banco + 2 * (35 - 8) - 6 + ahorro
    assert p.j.ganaderia.productos["gallina"] == 0.0           # dos desayunos: dos medias docenas
    banco = p.j.banco
    cv._casa_noche(_Azar(0.0, 0.0, 0.99))                     # ya no queda nada en la granja: sin ahorro
    assert p.j.banco == banco + 2 * (35 - 8) - 6


def test_la_cata_en_la_casa_rural_cobra_gasta_y_espera_su_turno(robot):
    p = _partida(robot)
    cv, s = p.sis.campo_vida, p.sis.despensa_campo
    l = p.lugares["vs_granja"]
    p.j.propiedades.append("vs_granja")
    cv.abrir_casa(l)
    p.j.agroindustria.obrador = 2
    p.j.agroindustria.producto = {"vino": 6, "queso": 1}
    _ir(robot, p, "vs_granja")
    menus_juego.lugar(p, l)
    personas = s.personas_cata(l)
    dinero, prestigio = p.j.dinero, int(p.j.campo_vida.coop or 0)
    elegir(robot, "Organizar una cata de lo de tu granja")
    assert p.j.dinero == dinero + personas * DC.AJ.entero("cata_precio")
    assert int(p.j.campo_vida.coop) == prestigio + DC.AJ.entero("cata_prestigio")
    gastado = 7 - sum(p.j.agroindustria.producto.values())
    assert gastado == max(DC.AJ.entero("cata_minimo"), -(-personas // DC.AJ.entero("cata_por_unidad")))
    assert "euros de entradas" in robot.dicho()
    assert "dentro de" in s.cata(l) and p.j.dinero == dinero + personas * DC.AJ.entero("cata_precio")
    p.dia += DC.AJ.entero("cata_cada")
    p.j.agroindustria.producto = {}
    assert "no tienes tantas" in s.cata(l)


# ====================================================================== el compost
def test_la_comida_que_se_echa_a_perder_se_hace_compost_y_abona_la_parcela(robot):
    p = _partida(robot)
    s, sc = p.sis.despensa_campo, p.sis.sanidad_cultivos
    casa = p.lugares["casa_abuela"]
    lote = p._lote_de(p.producto("lechuga"), 10)
    lote["cad"] = p.dia - 1
    p.despensa(casa).append(lote)
    assert p.tirar_caducado(p.despensa(casa))
    assert abs(p.j.ganaderia.compost - 10 * DC.AJ("compost_kg_unidad")) < 1e-6, "un solo compost: el de la granja, con el del estiércol"
    s.bancal_seco()
    kilos = int(p.j.ganaderia.compost)
    assert kilos == int(10 * DC.AJ("compost_kg_unidad") + DC.AJ("compost_bancal_kg"))
    assert p.parcela_alquilar(_campo())
    fert = sc.fert()
    n = p.sis.ganado_aprovecha.compost_para_parcela()
    assert 0 < n <= kilos
    MT.menu_parcela(p, p.lugares["vs_cooperativa"], _campo())
    elegir(robot, "Echar el compost de la granja: {n} kilos".format(n=n))
    assert sc.fert() > fert and p.j.ganaderia.compost < kilos and "compost" in robot.dicho()


def test_sin_granja_no_hay_compost(robot):
    p = _partida(robot)
    p.j.mundo_vida.granja = False
    assert p.sis.despensa_campo.sobras(10) == 0 and p.j.ganaderia.compost == 0


# ====================================================================== el móvil, la opción y en línea
def test_el_campo_del_movil_dice_lo_que_hay_y_el_menu_del_dia(robot):
    p = _partida(robot)
    p.j.huerto.cosecha = {"lechugas": 4}
    ops = [texto(o) for o in p.sis.despensa_campo.opciones_campo(Opcion)]
    assert "En tu granja hay 4 cosas para llevar a casa" in ops
    assert any(t.startswith("El menú del día de los restaurantes lleva hoy") for t in ops)
    p.cfg["despensa_campo"] = "casa"
    ops = [texto(o) for o in p.sis.despensa_campo.opciones_campo(Opcion)]
    assert ops == ["En tu granja hay 4 cosas para llevar a casa"]


def test_la_opcion_tiene_tres_grados_y_vale_en_linea_con_la_vida(robot):
    assert config.POR_DEFECTO["despensa_campo"] == "todo" and config.OPCIONES["despensa_campo"] == ["todo", "casa", "no"]
    d = json.load(open(os.path.join(rutas.DATOS, "contenido_en_linea.json"), encoding="utf-8"))
    assert [x["capacidad"] for x in d["contenido_en_linea"] if "despensa_campo" in x.get("sistemas", [])] == ["vida"]
    p = _partida(robot)
    assert contenido.cap_de(p, "despensa_campo") == "vida"
    p.en_servidor = True
    p.sv = {"info": {"contenido": {"sis": {"vida": "no"}}}}
    assert not p.sis.despensa_campo.si()
    p.sv = {"info": {"contenido": {"sis": {"vida": "privado"}}}}
    assert p.sis.despensa_campo.si()


def test_lo_guardado_vuelve_al_cargar():
    j = Jugador()
    st = j.despensa_campo
    st.rest_dia, st.rest_hecho, st.cata_dia = 15, 4, 12
    d = st.a_dict()
    assert d["dc_cata_dia"] == 12 and "dc_compost" not in d
    otro = Jugador().despensa_campo
    otro.de_dict(d)
    assert (otro.rest_dia, otro.rest_hecho, otro.cata_dia) == (15, 4, 12)


# ====================================================================== lo nuevo de la granja en la despensa
def test_la_miel_de_tus_colmenas_va_a_la_cesta_y_a_los_desayunos(robot):
    p = _partida(robot)
    p.j.apicultura.miel = 2.0
    s = p.sis.despensa_campo
    e = next(x for x in DC.CESTA if x["id"] == "miel_colmena")
    assert s._lotes(e) == 4 and p.producto("miel") is not None, "cada tarro de la tienda es medio kilo de tu miel"
    assert s.llevar(e, 1) == 1 and abs(p.j.apicultura.miel - 1.5) < 1e-6
    assert any(x.get("id") == "miel" for x in p.j.encima)
    ahorro = s.desayunos(3)
    assert ahorro == 3 * DC.AJ.entero("desayuno_ahorro") and p.j.apicultura.miel < 1.5


def test_lo_vendido_a_un_restaurante_queda_en_el_cuaderno_de_campo(robot):
    p = _partida(robot)
    p.j.huerto.cosecha = {"lechugas": 3}
    p.j.apicultura.miel = 1.0
    bar = next(l for l in p.lugares.values() if p.sis.despensa_campo.es_restaurante(l))
    antes = len(p.j.registro_productos.lotes or [])
    total = p.sis.despensa_campo.vender_restaurante(bar)
    lotes = (p.j.registro_productos.lotes or [])[antes:]
    assert total > 0 and {x["origen"] for x in lotes} == {"huerto", "colmenas"}
    assert sum(x["euros"] for x in lotes) == total


def test_el_restaurante_no_paga_lo_del_obrador_mas_que_tu_puesto(robot):
    p = _partida(robot)
    s = p.sis.despensa_campo
    for e in DC.CESTA:
        if e["origen"] == "agroindustria":
            r = DC.agroindustria.receta(e["clave"])
            assert r is not None, e["id"]
            assert s._precio_rest(e) <= r["precio"] * e["kg_por_unidad"] + 1e-6, e["id"]
