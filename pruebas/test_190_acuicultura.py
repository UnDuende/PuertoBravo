"""PR 239: acuicultura: estanque de engorde, pienso diario, enfermedad y cosecha en la lonja."""
import json
import pathlib
import random
import re

from juego import acuicultura as AC
from juego import config, contenido

RAIZ = pathlib.Path(__file__).resolve().parents[1]


def test_la_opcion_y_los_datos_de_especies():
    assert config.POR_DEFECTO["acuicultura"] is True
    d = json.loads((RAIZ / "data" / "datos" / "evolucion.json").read_text(encoding="utf-8"))
    assert len(d["especies_acuicultura"]) == 3
    assert {x["id"] for x in d["especies_acuicultura"]} == {"dorada", "lubina", "trucha"}
    assert AC.especies() and all(x["dias_engorde"] > 0 for x in AC.especies())


def test_compra_alimentar_y_cosecha_se_audita(robot):
    p = robot.nueva_partida()
    ac = p.sis.acuicultura
    p.j.dinero = 5000
    antes = p.j.dinero
    texto = ac.comprar("dorada")
    assert "alevines" in texto and ac.activo() and p.j.dinero == antes - 45
    assert ac.st().cantidad == 100 and ac.st().especie == "dorada"
    # No se puede meter otro lote mientras haya uno.
    assert ac.comprar("lubina")
    assert ac.st().especie == "dorada"

    viejos = (AC.AJ.n["enfermedad_pct"], AC.AJ.n["temporal_pct"])
    AC.AJ.n["enfermedad_pct"] = 0
    AC.AJ.n["temporal_pct"] = 0
    auditados = []
    original = contenido.ingreso
    contenido.ingreso = lambda p_, fuente, n, **kw: (auditados.append((fuente, n)), original(p_, fuente, n, **kw))[1]
    try:
        assert "engordar" in ac.cosechar()                       # aún no ha cumplido los días
        p.dia += 1
        assert ac.alimentar() and "Ya has alimentado" in ac.alimentar()
        for _ in range(4):
            p.dia += 1
            ac.alimentar()
            ac._al_dia(p.dia, azar=random.Random(1))
        assert ac.dias_faltan() == 0 and ac.st().salud == 100.0
        dinero = p.j.dinero
        kg_esperados = int(round(1.0 * 90))                     # lote de 100 * 90 kg/100 * salud 100
        texto = ac.cosechar()
        assert "Cosechas" in texto and "kilos" in texto
        assert not ac.activo() and p.j.dinero > dinero
        assert auditados and auditados[0][0] == "pesca" and auditados[0][1] > 0
        assert ac.st().stats["cosechas"] == 1 and ac.st().stats["kg"] == kg_esperados
    finally:
        AC.AJ.n["enfermedad_pct"], AC.AJ.n["temporal_pct"] = viejos
        contenido.ingreso = original


def test_el_descudo_enferma_y_el_veterinario_cura(robot):
    p = robot.nueva_partida()
    ac = p.sis.acuicultura
    p.j.dinero = 5000
    ac.comprar("lubina")
    st = ac.st()
    st.alimentado = -10
    st.salud = 45.0
    viejos = (AC.AJ.n["enfermedad_pct"], AC.AJ.n["temporal_pct"])
    AC.AJ.n["enfermedad_pct"] = 100
    AC.AJ.n["temporal_pct"] = 0
    try:
        ac._al_dia(p.dia + 1, azar=random.Random(7))
        assert st.enfermo and st.salud < 45.0
        enfermo = st.enfermo
        dinero = p.j.dinero
        texto = ac.tratar()
        assert "Tratas" in texto
        assert not st.enfermo and p.j.dinero < dinero
        assert ac.st().stats["tratamientos"] == 1
        assert ac.tratar()                                       # ya está sano
    finally:
        AC.AJ.n["enfermedad_pct"], AC.AJ.n["temporal_pct"] = viejos


def test_el_temporal_puede_vaciar_el_estanque(robot):
    p = robot.nueva_partida()
    ac = p.sis.acuicultura
    p.j.dinero = 5000
    ac.comprar("trucha")
    st = ac.st()
    viejos = (AC.AJ.n["temporal_pct"], AC.AJ.n["enfermedad_pct"])
    AC.AJ.n["temporal_pct"] = 100
    AC.AJ.n["enfermedad_pct"] = 0
    try:
        st.cantidad = 3
        st.salud = 5.0
        ac._al_dia(p.dia + 1, azar=random.Random(3))
        assert not ac.activo() and ac.st().stats["muertos"] >= 1
    finally:
        AC.AJ.n["temporal_pct"], AC.AJ.n["enfermedad_pct"] = viejos


def test_la_lonja_y_el_menu_del_estanque(robot):
    p = robot.nueva_partida()
    ac = p.sis.acuicultura
    ops = p.sis.pesca_mas.opciones_lonja(lambda: None)
    assert any("Estanque de engorde" in (o.texto() if callable(o.texto) else o.texto) for o in ops)
    ac.menu(lambda: None)
    m = robot.app.pila[-1]
    assert any("Sembrar" in (o.texto() if callable(o.texto) else o.texto) for o in m.opciones)
    robot.app.cerrar(m)
    p.j.dinero = 5000
    ac.comprar("dorada")
    ac.menu(lambda: None)
    m = robot.app.pila[-1]
    textos = [o.texto() if callable(o.texto) else o.texto for o in m.opciones]
    assert any("Echar pienso" in t for t in textos) and any("Cosechar" in t for t in textos)
    robot.app.cerrar(m)


def test_datos_y_traduccion_ingles_completos():
    d = json.loads((RAIZ / "data" / "datos" / "evolucion.json").read_text(encoding="utf-8"))
    cat = json.loads((RAIZ / "data" / "idiomas" / "en" / "textos.json").read_text(encoding="utf-8"))
    cat = cat.get("textos", cat)
    lote = json.loads((RAIZ / "traduccion" / "en" / "hechos" / "lote_v188_pr239_001.json").read_text(encoding="utf-8"))
    assert lote and all(cat.get(k) == v for k, v in lote.items())
    for k, v in lote.items():
        assert sorted(re.findall(r"\{[^}]+\}", k)) == sorted(re.findall(r"\{[^}]+\}", v))
    ajuste = d["acuicultura"][0]
    for k in AC.AJ._n:
        assert k in ajuste
    for k in AC.AJ._l:
        assert ajuste.get(k)
    for x in d["especies_acuicultura"]:
        assert x["nombre"] in cat
        for f in ("precio_allevin", "dias_engorde", "pienso_dia", "kg_100", "precio_kg"):
            assert f in x
    for k in ("frases_compra", "frases_enfermedad", "frases_cosecha", "frases_temporal", "frases_listo"):
        assert ajuste[k][0] in cat