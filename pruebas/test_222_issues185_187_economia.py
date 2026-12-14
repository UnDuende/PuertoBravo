"""La economía de cada mundo (issues 185, 186 y 187).

- 186: el dinero se dice con la moneda de donde estás (sección «moneda», con su ámbito): nombre, plural, símbolo, decimales
  y forma. El juego de serie se dice exactamente igual que siempre, y el dinero sigue siendo un número entero.
- 187: la producción de un negocio puede gastar material comprado al por mayor y costar algo cada noche; el género de una
  tienda cuesta lo que diga su sección, su mostrador, su clase de tienda o cada artículo. Sin decirlo, lo de siempre.
- 185: la moneda y los márgenes, por localidad y por época con «mapas» y «epocas».
"""
import json
import os
import random
import shutil

import pytest

from juego import ambito, dependiente as D, formato, locales as L, negocios_mas as NM, rutas
from juego import mundo as M
from juego.enlinea import huella_datos
from juego.entidades import Jugador
from pruebas.test_180_locales import _empezar

ALFA = "san_lucero"
DOBLON = {"id": "moneda", "mapas": [ALFA], "nombre": "doblón", "plural": "doblones", "simbolo": "D", "decimales": 2, "separador_miles": "."}
PANADERIA = {"id": "panaderia_mod", "nombre": "Tahona del mod", "desc": "Pan de horno.", "produccion_nombre": "pan de madrugada", "produccion_por_noche": 600,
             "produccion_riesgo_pct": 0, "produccion_multa": 0, "produccion_material": "harina", "produccion_material_noche": 2,
             "produccion_material_precio": 50, "produccion_material_tope": 6, "produccion_coste_noche": 150}


def _texto(o):
    return o.texto() if callable(o.texto) else o.texto


@pytest.fixture
def con_mod(tmp_path, monkeypatch):
    """Los mods de serie y uno de prueba con la moneda de San Lucero, su margen en las tiendas y una tahona con material."""
    for nombre in os.listdir(rutas.MODS):
        if os.path.isfile(os.path.join(rutas.MODS, nombre)):
            shutil.copy(os.path.join(rutas.MODS, nombre), tmp_path / nombre)
    mod = {"moneda": [DOBLON], "tipos_tienda": [{"id": "ultramarinos", "mapas": [ALFA], "genero_coste": 80}], "tipos_negocio_mas": [PANADERIA]}
    (tmp_path / "mod_economia.json").write_text(json.dumps(mod, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(rutas, "MODS", str(tmp_path))
    yield tmp_path
    monkeypatch.undo()
    ambito.reiniciar()
    M.cargar_datos()


# ---------------------------------------------------------------------------------------------------- 186: la moneda
@pytest.mark.unit
def test_la_moneda_de_serie_se_dice_como_siempre():
    formato.configurar(M.cargar_datos(traducir=False))
    try:
        assert formato.de_serie() and formato.moneda()["nombre"] == "euro"
        assert [formato.euros(n) for n in (1, 2, 0, 1500, 7.9, "3", -4)] == ["1 euro", "2 euros", "0 euros", "1500 euros", "7 euros", "3 euros", "-4 euros"]
        frase = "Encargas género por 300 euros: 1 euro la unidad. En euros, 5€."
        assert formato.en_moneda(frase) is frase                      # ni se toca
    finally:
        formato.configurar({})


@pytest.mark.unit
def test_otra_moneda_con_sus_decimales_su_simbolo_y_su_forma():
    try:
        formato.configurar({"moneda": [{"id": "moneda", "nombre": "doblón", "plural": "doblones", "simbolo": "D", "decimales": 2, "separador_miles": "."}]})
        assert not formato.de_serie()
        assert formato.euros(1) == "1,00 doblón" and formato.euros(1500) == "1.500,00 doblones" and formato.euros(0) == "0,00 doblones"
        assert formato.euros(-3) == "-3,00 doblones"
        assert formato.en_moneda("Cuesta 1.500 euros y 1 euro más; pagas en euros. Euros, 5€. Europa no cambia.") == \
            "Cuesta 1.500,00 doblones y 1,00 doblón más; pagas en doblones. Doblones, 5,00 doblones. Europa no cambia."
        formato.configurar({"moneda": [{"id": "moneda", "nombre": "dólar", "plural": "dólares", "simbolo": "$", "formato": "{simbolo}{n}"}]})
        assert formato.euros(12) == "$12" and formato.en_moneda("Encargas género por 300 euros.") == "Encargas género por $300."
        formato.configurar({"moneda": [{"id": "moneda", "nombre": "chelín"}]})     # sin plural ni símbolo
        assert formato.euros(2) == "2 chelín" and formato.en_moneda("Son 5 € y 3€.") == "Son 5 chelín y 3 chelín."
        formato.configurar({"moneda": [{"id": "moneda", "nombre": "euro", "plural": "euros", "decimales": "mal", "formato": "sin cifra"}]})
        assert formato.de_serie()                                     # lo mal puesto, como en la de serie
    finally:
        formato.configurar({})
    assert formato.de_serie()


def test_un_mapa_de_un_mod_con_su_moneda(robot, con_mod):
    ambito.reiniciar()
    app = robot.app
    app.datos = M.cargar_datos()
    assert not [a for a in app.datos["errores_mods"] if "mod_economia" in a], app.datos["errores_mods"]
    app.mapas = M.crear_mapas(app.datos)
    app.mundo = app.mapas["puerto_bravo"]
    p = _empezar(robot)
    p.decir("Cuesta 5 euros.")
    assert "Cuesta 5 euros." in robot.dicho() and formato.euros(5) == "5 euros"
    dinero = p.j.dinero
    l = p.lugares["sl_estacion"]
    p.cambiar_mapa(ALFA, l.x, l.y)
    assert formato.moneda()["nombre"] == "doblón" and formato.euros(5) == "5,00 doblones"
    p.decir("Cuesta 5 euros.")
    assert "Cuesta 5,00 doblones." in robot.dicho()
    assert p.j.dinero == dinero and isinstance(p.j.dinero, int)    # el dinero no cambia: solo cómo se dice
    l = p.lugares["tienda_paco"]
    p.cambiar_mapa("puerto_bravo", l.x, l.y)
    assert formato.de_serie() and formato.euros(5) == "5 euros"


def test_la_moneda_no_cambia_el_mundo_del_servidor(con_mod):
    ambito.reiniciar()
    d = M.cargar_datos(traducir=False)
    assert huella_datos(d) == "1d0b33876ae40ff3"


@pytest.mark.unit
def test_una_partida_antigua_se_lee_con_su_dinero():
    j = Jugador()
    j.de_dict({"dinero": 1234, "banco": 99, "negocios_mas": {"negocios": {"pb_imprenta": {"flota": 0, "programa": None, "produce": True}}}})
    assert (j.dinero, j.banco) == (1234, 99)
    d = j.a_dict()
    assert d["dinero"] == 1234 and d["banco"] == 99 and "moneda" not in d


# ---------------------------------------------------------------------------------------------------- 187: costes y márgenes
def test_la_produccion_de_serie_da_lo_de_siempre(robot):
    p = _empezar(robot)
    p.j.dinero = 0
    l = p.lug("pb_imprenta")
    p.j.propiedades.append(l.id)
    t = NM.tipo_de(l)
    prod = NM._parte(t, "produccion", NM._PRODUCCION)
    assert NM.material(prod) is None and NM.neto(prod) == 2500
    e = p.sis.negocios_mas.estado(l)
    e["produce"] = True
    riesgo = t.get("produccion_riesgo_pct")
    t["produccion_riesgo_pct"] = 0
    try:
        p.sis.negocios_mas._al_dia(p.dia + 1)
    finally:
        t["produccion_riesgo_pct"] = riesgo
    assert p.j.dinero == 2500 and "material" not in e
    textos = [_texto(o) for o in p.sis.negocios_mas.opciones_negocio(l, lambda: None)]
    assert not any(x.startswith("Comprar") and "Tienes" in x and "de 6" in x for x in textos)


def test_un_negocio_de_un_mod_gasta_material_y_paga_sus_gastos(robot, con_mod):
    ambito.reiniciar()
    app = robot.app
    app.datos = M.cargar_datos()
    tipo = next(t for t in NM.tipos() if t["id"] == "panaderia_mod")
    prod = NM._parte(tipo, "produccion", NM._PRODUCCION)
    assert NM.material(prod) == ("harina", 2, 50, 6) and NM.neto(prod) == 600 - 150 - 100
    p = _empezar(robot)
    p.j.dinero = 1000
    l = p.lug("pb_imprenta")
    p.j.propiedades.append(l.id)
    especial = l.d.get("especial")
    l.d["especial"] = "panaderia_mod"                                # la imprenta, llevada como la tahona del mod
    try:
        assert NM.tipo_de(l)["id"] == "panaderia_mod"
        e = p.sis.negocios_mas.estado(l)
        e["produce"] = True
        # sin harina no se produce: ni dinero ni gasto
        p.sis.negocios_mas._al_dia(p.dia + 1)
        assert p.j.dinero == 1000 and "no queda harina" in robot.dicho()
        # se compra la harina al por mayor: el almacén entero, 6 unidades a 50
        ops = {_texto(o): o for o in p.sis.negocios_mas.opciones_negocio(l, lambda: None)}
        comprar = next(o for x, o in ops.items() if x.startswith("Comprar harina"))
        comprar.accion()
        assert e["material"] == 6 and p.j.dinero == 1000 - 300
        # cada noche gasta 2 de harina y 150 de gastos: deja 450 en mano
        p.sis.negocios_mas._al_dia(p.dia + 2)
        assert e["material"] == 4 and p.j.dinero == 700 + 450
        assert "450 euros" in robot.dicho()
        # con más gastos de los que da, se pierde dinero (del banco, como las multas)
        tipo["produccion_coste_noche"] = 900
        banco = p.j.banco
        p.sis.negocios_mas._al_dia(p.dia + 3)
        assert p.j.banco == banco - 300 and e["material"] == 2 and "pierde esta noche 300 euros" in robot.dicho()
    finally:
        tipo["produccion_coste_noche"] = 150
        l.d["especial"] = especial


def test_el_margen_del_genero_por_clase_de_tienda_y_por_articulo(robot):
    p = _empezar(robot)
    l = p.lug("tienda_paco")
    L.tomar(p, l, "deuda", elegir=False)
    L.cambiar_modo(p, l, "propio")
    e = L.estado(p, l)
    s, arts = L.secciones_genero(p, l, e)[0]
    media = sum(a["precio"] for a in arts) / len(arts)
    assert L.pct_genero(p, l, s) == D.AJ("genero_coste")
    assert L.coste_unidades(p, l, s["id"], 5) == int(round(5 * media * D.AJ("genero_coste") / 100.0))      # lo de siempre
    tt = p.tipo_tienda(l)
    try:
        tt["genero_coste"] = 80
        assert L.pct_genero(p, l, s) == 80 and L.coste_unidades(p, l, s["id"], 5) == int(round(5 * media * 0.8))
        assert L.coste_unidad([{"precio": 10, "coste": 3}, {"precio": 10}], 50) == (3 + 5) / 2      # un artículo con su precio al por mayor
    finally:
        tt.pop("genero_coste", None)
    assert L.coste_unidades(p, l, s["id"], 5) == int(round(5 * media * D.AJ("genero_coste") / 100.0))


# ---------------------------------------------------------------------------------------------------- 185: por localidad
def test_la_moneda_y_el_margen_van_con_la_localidad(con_mod):
    ambito.reiniciar()
    d = M.cargar_datos()
    ultramarinos = lambda: next(t for t in d["tipos_tienda"] if t["id"] == "ultramarinos")
    assert formato.de_serie() and not ultramarinos().get("genero_coste")
    assert ambito.situar(ALFA) is True
    assert formato.euros(2) == "2,00 doblones" and ultramarinos()["genero_coste"] == 80
    assert ambito.situar("puerto_bravo") is True
    assert formato.de_serie() and not ultramarinos().get("genero_coste")
