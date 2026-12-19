"""La acuicultura (acuicultura.py): el estanque de engorde de la lonja. Se siembra, se alimenta a mano o con quien echa el
pienso, enferma, el veterinario lo cura, y se cosecha para vender en la lonja o para el ahumadero."""
import json
import os
import random

from juego import acuicultura as AC, config, contenido, menus_lugar, opciones_dep, rutas
from juego.formato import euros
from juego.menus import Menu
from ayudas import partida, elegir, texto
from ayudas.menus import opciones_del_menu, secciones_del_menu


def _lonja(robot, p):
    l = p.lugares["lonja"]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj = 9 * 60.0
    robot.frames(1)
    return l


def _estanque(robot, p, l):
    menus_lugar.lugar(p, l)
    elegir(robot, "Tu estanque de engorde")
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "Tu estanque de engorde"
    return m


def test_la_opcion_los_datos_y_el_nombre_antiguo_del_precio(robot):
    assert config.POR_DEFECTO["acuicultura"] == "normal" and config.OPCIONES["acuicultura"] == ["normal", "tranquila", "no"]
    assert "acuicultura" in opciones_dep.FOTO and contenido.SISTEMAS["acuicultura"] == "pesca"
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["acuicultura"][0]) == set(AC.AJ._n) | set(AC.AJ._l) | {"id"}
    esp = {e["id"]: e for e in d["especies_acuicultura"]}
    assert set(esp) == {"dorada", "lubina", "trucha"} and all("precio_allevin" not in e for e in esp.values())
    assert esp["trucha"]["dias_engorde"] < esp["dorada"]["dias_engorde"] < esp["lubina"]["dias_engorde"]
    assert all(0.2 <= e["peso_racion"] <= 0.6 for e in esp.values())                # peces de ración, no de un kilo
    viejo = AC.especies({"especies_acuicultura": [{"id": "rodaballo", "nombre": "rodaballo", "precio_allevin": 420}]})
    assert viejo[0]["precio_alevin"] == 420                       # un mod con el nombre antiguo sigue valiendo
    robot.nueva_partida()
    seccion = next(t for t, claves in secciones_del_menu(robot) if "acuicultura" in claves)
    assert seccion.startswith("El campo, la caza y la pesca") and len(opciones_del_menu(robot)["acuicultura"].ayuda) > 200


def test_se_siembra_se_alimenta_y_se_cosecha_en_la_lonja_y_se_justifica(robot, monkeypatch):
    p = partida(robot, dinero=10000, acuicultura="tranquila")
    l = _lonja(robot, p)
    _estanque(robot, p, l)
    dorada = p.sis.acuicultura.especie("dorada")
    elegir(robot, "Sembrar 1000 alevines de dorada")
    st = p.j.acuicultura
    assert st.especie == "dorada" and st.cantidad == 1000 and p.j.dinero == 10000 - 300
    assert "Echas al estanque 1000 alevines de dorada. Te cuestan 300 euros." in robot.dicho()
    justificado = []
    monkeypatch.setattr(contenido, "ingreso", lambda p_, fuente, n, **kw: justificado.append((fuente, n)))
    for d in range(p.dia + 1, p.dia + 1 + dorada["dias_engorde"]):
        p.dia, p.reloj = d, 9 * 60.0
        assert p.sis.acuicultura.alimentar().startswith("Echas el pienso")
        assert p.sis.acuicultura.alimentar() == "Hoy ya han comido."
        p.sis.acuicultura._al_dia(d, azar=random.Random(d))
    assert p.sis.acuicultura.dias_faltan() == 0 and 900 <= st.cantidad <= 960        # la mortalidad de siempre
    kg = p.sis.acuicultura.kilos()
    assert kg == int(round(st.cantidad * 0.4))
    dinero = p.j.dinero
    _estanque(robot, p, l)
    elegir(robot, "Cosechar y vender aquí")
    assert not p.sis.acuicultura.activo() and justificado and justificado[0][0] == "pesca"
    assert p.j.dinero == dinero + justificado[0][1] and 0.9 * kg * 5.5 <= justificado[0][1] <= 1.1 * kg * 5.5
    assert "kilos de dorada. Los vendes en la lonja por " + euros(justificado[0][1]) in robot.dicho()


def test_quien_echa_el_pienso_cobra_cada_dia_y_si_no_hay_dinero_se_va(robot):
    p = partida(robot, dinero=1000, acuicultura="tranquila")
    ac = p.sis.acuicultura
    ac.comprar("trucha")
    assert "18 euros" not in ac.cuidador(True) and p.j.acuicultura.cuidador
    dinero = p.j.dinero
    ac._al_dia(p.dia + 1, azar=random.Random(1))
    assert p.j.acuicultura.alimentado == p.dia + 1 and dinero - p.j.dinero == 18 + AC.AJ.entero("cuidador_dia")
    p.j.dinero = 0
    ac._al_dia(p.dia + 2, azar=random.Random(1))
    assert not p.j.acuicultura.cuidador and "se han quedado sin comer" in robot.dicho()


def test_el_descuido_enferma_al_lote_y_el_veterinario_lo_cura(robot):
    p = partida(robot, dinero=5000)
    ac = p.sis.acuicultura
    ac.comprar("lubina")
    st = p.j.acuicultura
    st.alimentado, st.salud = -10, 45.0
    AC.AJ.n["enfermedad_pct"], AC.AJ.n["temporal_pct"] = 100, 0
    ac._al_dia(p.dia + 1, azar=random.Random(7))
    assert st.enfermo and st.salud < 45.0 and st.cantidad < 1000
    assert "Llama al veterinario" in robot.dicho()
    enfermedad, dinero = st.enfermo, p.j.dinero
    assert ac.tratar() == "El veterinario trata el agua del estanque y cura {e}. Te cobra 180 euros.".format(e=enfermedad)
    assert not st.enfermo and p.j.dinero == dinero - 180 and ac.tratar() == "El estanque está sano: no hay nada que tratar."
    p.cfg["acuicultura"] = "tranquila"                            # sin enfermedades
    st.salud = 10.0
    ac._al_dia(p.dia + 2, azar=random.Random(7))
    assert not st.enfermo


def test_lo_cosechado_puede_llevarse_al_ahumadero_y_el_movil_dice_como_esta(robot):
    from juego import menus_campo
    p = partida(robot, dinero=5000, acuicultura="tranquila")
    ac = p.sis.acuicultura
    ac.comprar("trucha")
    assert [texto(o) for o in menus_campo.opciones(p) if texto(o).startswith("Tu estanque")]
    p.j.acuicultura.dia_inicio = p.dia - 100
    assert "en cajas con hielo" in ac.cosechar(llevar=True)
    pieza = p.j.pescado[-1]
    assert pieza["estanque"] == "trucha" and pieza["valor"] > 0 and pieza["nombre"].endswith("kilos de trucha de tu estanque")
    assert pieza in p.sis.conservera.crudas()
