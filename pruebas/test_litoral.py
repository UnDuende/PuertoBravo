"""El litoral (litoral.py): marisco, algas y agua de mar, sus elaborados (alga desecada, sal marina, sal en escamas y
harina de pescado) y la venta con ingreso auditado en la lonja y la pescadería."""
from juego import litoral as L, contenido, menus_juego
from juego import trabajos_mundo as TM
from ayudas import elegir, partida, texto


def _partida(robot, dinero=50000):
    p = partida(robot, dinero=dinero)
    p.lluvia = False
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


def test_datos_editor_y_contenido_en_linea_del_litoral():
    assert len(L.PRODUCTOS) >= 5 and len(L.RECETAS) >= 4
    assert {x["id"] for x in L.PRODUCTOS} >= {"almejas", "mejillones", "percebes", "algas", "agua_mar"}
    assert {r["id"] for r in L.RECETAS} >= {"alga_desecada", "harina_pescado", "sal_marina", "sal_escamas"}
    for x in L.PRODUCTOS:
        assert x["nombre"] and float(x["kg"]) > 0 and float(x["precio_kg"]) >= 0
    for r in L.RECETAS:
        assert r["nombre"] and r["entrada"] and float(r["kg"]) > 0 and int(r["sale"]) >= 1 and float(r["precio"]) > 0
        assert r["entrada"] in ("pescado", "sal_marina") or L.producto(r["entrada"]) is not None
    assert contenido.SISTEMAS["litoral"] == "pesca"
    from editor import esquema
    for sec in ("litoral", "productos_litoral", "recetas_litoral"):
        assert any(x[0] == sec for x in esquema.SECCIONES)
    assert "producto_litoral" in esquema.ESQUEMAS and "receta_litoral" in esquema.ESQUEMAS


def test_sacar_marisco_por_temporada_y_una_vez_al_dia(robot):
    p = _partida(robot)
    s, st = p.sis.litoral, p.j.litoral
    assert s.recolectar(L.producto("almejas")) == 12 and st.brutos["almejas"] == 12
    assert s.recolectar(L.producto("almejas")) == 0 and "Hoy ya" in robot.dicho()
    p.dia = _dia_de(p, "invierno")
    assert s.recolectar(L.producto("percebes")) == 4
    p.dia = _dia_de(p, "primavera")
    assert s.recolectar(L.producto("percebes")) == 0 and "temporada" in robot.dicho()


def test_elaborar_algas_sal_y_harina_de_pescado_y_vender(robot):
    p = _partida(robot, dinero=1000)
    s, st = p.sis.litoral, p.j.litoral
    st.brutos = {"algas": 10.0, "agua_mar": 100.0}
    p.j.pescado = [{"nombre": "sardina", "valor": 5} for _ in range(6)]
    p.j.pescado += [{"nombre": "dorada en veda", "valor": 20, "veda": True}, {"nombre": "sardina en lata", "valor": 30, "conservera": "conserva"}]
    assert s.elaborar(L.receta("alga_desecada")) == 4
    assert "algas" not in st.brutos and st.productos["alga_desecada"] == 4
    assert s.elaborar(L.receta("harina_pescado")) == 10
    assert len(p.j.pescado) == 2 and st.productos["harina_pescado"] == 10
    assert s.elaborar(L.receta("sal_marina")) == 15
    assert "agua_mar" not in st.brutos and st.productos["sal_marina"] == 15
    assert s.elaborar(L.receta("sal_escamas")) == 5
    assert st.productos["sal_marina"] == 5 and st.productos["sal_escamas"] == 5
    assert s.elaborar(L.receta("harina_pescado")) == 0 and "pesca fresca" in robot.dicho()
    valor = s.valor()
    assert valor > 0
    antes = p.j.dinero
    importe = s.vender()
    assert importe == valor and p.j.dinero == antes + valor
    assert st.productos == {} and st.brutos == {}
    assert "litoral" in robot.dicho()


def test_el_menu_de_la_lonja_ofrece_el_litoral(robot):
    p = _partida(robot)
    l = _ir(robot, p, "lonja")
    menus_juego.lugar(p, l)
    elegir(robot, "El litoral")
    menu = robot.app.pila[-1]
    assert "litoral" in menu.titulo
    textos = [texto(o) for o in menu.opciones]
    assert any("Sacar Almejas" in t for t in textos)
    elegir(robot, "Sacar Almejas")
    assert p.j.litoral.brutos["almejas"] == 12


def test_sin_pescaderia_o_apagado_no_hay_litoral(robot):
    p = _partida(robot)
    assert p.sis.litoral.si()
    assert p.sis.litoral.opciones_lugar(p.lugares["lonja"])
    assert p.sis.litoral.opciones_lugar(None) == []
    assert p.sis.litoral.opciones_lugar(p.lugares["ayuntamiento"]) == []
    p.cfg["litoral"] = False
    assert not p.sis.litoral.si()
    assert p.sis.litoral.opciones_lugar(p.lugares["lonja"]) == []
    assert L.opciones(lambda k, n, a: {"k": k, "n": n, "a": a}, None, None)[0]["k"] == "litoral"
