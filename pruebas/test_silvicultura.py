"""La silvicultura (silvicultura.py): aprovechamientos del bosque (leña, corcho, nueces, castañas, setas, resina), sus
elaborados (carbón, pellets, tapones, conservas, aguarrás y barricas de roble) y la venta con ingreso auditado."""
from juego import silvicultura as S, menus_juego
from juego import trabajos_mundo as TM
from ayudas import elegir, partida, texto


def _bosque(robot, dinero=50000):
    p = partida(robot, dinero=dinero)
    p.lluvia = False
    p.j.mundo_vida.granja = True
    p.j.bosque.parcela = True
    return p


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.personas = []
    robot.frames(1)
    return l


def _dia_de(p, estacion):
    for d in range(1, 40):
        p.dia = d
        if TM.estacion(p) == estacion:
            return d
    raise AssertionError(estacion)


def test_datos_y_editor_de_la_silvicultura():
    assert len(S.PRODUCTOS) >= 6 and len(S.RECETAS) >= 8
    assert {x["id"] for x in S.PRODUCTOS} >= {"lena", "corcho", "nueces", "castanas", "setas", "resina"}
    assert {r["id"] for r in S.RECETAS} >= {"carbon_vegetal", "pellets", "tapones_corcho", "nueces_peladas",
                                            "castanas_asadas", "setas_desecadas", "aguarras", "barrica_roble"}
    for x in S.PRODUCTOS:
        assert x["nombre"] and float(x["kg"]) > 0 and float(x["precio_kg"]) >= 0
    for r in S.RECETAS:
        assert r["nombre"] and r["entrada"] and float(r["kg"]) > 0 and int(r["sale"]) >= 1 and float(r["precio"]) > 0
        assert r["entrada"] == "tablones_roble" or S.producto(r["entrada"]) is not None
    from editor import esquema
    for sec in ("silvicultura", "productos_silvicultura", "recetas_silvicultura"):
        assert any(x[0] == sec for x in esquema.SECCIONES)
    assert "producto_silvicultura" in esquema.ESQUEMAS and "receta_silvicultura" in esquema.ESQUEMAS


def test_recoger_por_temporada_y_una_vez_al_dia(robot):
    p = _bosque(robot)
    s, st = p.sis.silvicultura, p.j.silvicultura
    assert s.recolectar(S.producto("lena")) == 60 and st.brutos["lena"] == 60
    assert s.recolectar(S.producto("lena")) == 0 and "Hoy ya" in robot.dicho()
    verano = _dia_de(p, "verano")
    assert s.recolectar(S.producto("corcho")) == 35
    p.dia = _dia_de(p, "primavera")
    assert s.recolectar(S.producto("corcho")) == 0 and "temporada" in robot.dicho()


def test_elaborar_carbon_barrica_y_vender(robot):
    p = _bosque(robot, dinero=1000)
    s, st = p.sis.silvicultura, p.j.silvicultura
    st.brutos = {"lena": 60.0, "corcho": 4.0}
    p.j.bosque.tablones = {"roble": 20.0}
    assert s.elaborar(S.receta("carbon_vegetal")) == 8
    assert st.brutos["lena"] == 36.0 and st.productos["carbon_vegetal"] == 8
    assert s.elaborar(S.receta("tapones_corcho")) == 24
    assert "corcho" not in st.brutos
    assert s.elaborar(S.receta("barrica_roble")) == 1
    assert p.j.bosque.tablones["roble"] == 5.0 and st.productos["barrica_roble"] == 1
    assert s.elaborar(S.receta("barrica_roble")) == 0 and "Te falta" in robot.dicho()
    valor = s.valor()
    assert valor > 0
    antes = p.j.dinero
    importe = s.vender()
    assert importe == valor and p.j.dinero == antes + valor
    assert st.productos == {} and st.brutos == {}
    assert "cooperativa" in robot.dicho()


def test_el_menu_de_la_cooperativa_ofrece_los_aprovechamientos(robot):
    p = _bosque(robot)
    l = _ir(robot, p, "vs_cooperativa")
    menus_juego.lugar(p, l)
    elegir(robot, "Aprovechamientos del bosque")
    menu = robot.app.pila[-1]
    assert "Aprovechamientos del bosque" in menu.titulo
    textos = [texto(o) for o in menu.opciones]
    assert any("Recoger leña" in t for t in textos)
    elegir(robot, "Recoger leña")
    assert p.j.silvicultura.brutos["lena"] == 60


def test_sin_parcela_o_apagada_no_hay_aprovechamientos(robot):
    p = _bosque(robot)
    assert p.sis.silvicultura.si()
    p.j.bosque.parcela = False
    assert p.sis.silvicultura.opciones_lugar(None) == []
    assert p.sis.silvicultura.recolectar(S.producto("lena")) == 0
    p.j.bosque.parcela = True
    p.cfg["silvicultura"] = False
    assert not p.sis.silvicultura.si()
    assert S.opciones(lambda k, n, a: {"k": k, "n": n, "a": a})[0]["k"] == "silvicultura"