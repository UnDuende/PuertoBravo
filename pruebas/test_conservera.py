"""El ahumadero y las conservas (conservera.py): la pesca fresca se deja en la pescadería o en tu local con cocina y se
recoge cuando está curada; vale más, se llama bien, la veda no se cura y la venta directa se justifica."""
import json
import os

from juego import config, contenido, conservera as CV, menus_lugar, menus_lugares, opciones_dep, rutas
from juego.menus import Menu
from ayudas import partida, elegir, texto
from ayudas.menus import secciones_del_menu


def _lonja(robot, p):
    l = p.lugares["lonja"]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj = 9 * 60.0
    robot.frames(1)
    return l


def test_la_opcion_los_datos_y_el_editor(robot):
    assert config.POR_DEFECTO["conservera"] == "normal" and config.OPCIONES["conservera"] == ["normal", "corta", "no"]
    assert "conservera" in opciones_dep.FOTO and contenido.SISTEMAS["conservera"] == "pesca"
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["conservera"][0]) == set(CV.AJ._n) | set(CV.AJ._l) | {"id"}
    recetas = {r["id"]: r for r in d["recetas_conservera"]}
    assert set(recetas) == {"salazon", "ahumado", "conserva"} and all("{pez}" in r["plantilla"] for r in recetas.values())
    assert recetas["conserva"]["horas"] < recetas["ahumado"]["horas"] < recetas["salazon"]["horas"]
    from editor import esquema
    assert {"plantilla", "coste_pct", "horas", "factor"} <= {c["k"] for c in esquema.ESQUEMAS["receta_conservera"]["campos"]}
    robot.nueva_partida()
    seccion = next(t for t, claves in secciones_del_menu(robot) if "conservera" in claves)
    assert seccion.startswith("El campo, la caza y la pesca")


def test_se_deja_en_la_lonja_se_espera_y_se_recoge_con_su_nombre_y_su_valor(robot):
    p = partida(robot, dinero=1000)
    l = _lonja(robot, p)
    p.j.pescado = [{"nombre": "una dorada", "valor": 22}, {"nombre": "una lubina", "valor": 32},
                   {"nombre": "un pulpo", "valor": 38, "veda": True}]
    menus_lugar.lugar(p, l)
    elegir(robot, "El ahumadero y las conservas")
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "El ahumadero y las conservas"
    elegir(robot, "El ahumado: cuesta 14 euros")                  # el 25 por ciento de 54
    assert p.j.dinero == 1000 - 14 and [x["nombre"] for x in p.j.pescado] == ["un pulpo"]
    assert "Dejas 2 piezas para el ahumado. Pagas 14 euros y estarán listas dentro de 24 horas." in robot.dicho()
    assert p.sis.conservera.recoger(l).startswith("Todavía no está")
    assert "faltan" in p.sis.conservera.pendientes_txt()
    p.dia += 1
    m.refrescar(False)
    elegir(robot, "Recoger lo que está listo")
    curadas = [x for x in p.j.pescado if x.get("conservera")]
    assert [x["nombre"] for x in curadas] == ["una dorada al humo", "una lubina al humo"]
    assert [x["valor"] for x in curadas] == [44, 64] and "Ya está tu tanda para el ahumado: recoges 2 piezas, que ahora valen 108 euros." in robot.dicho()
    assert p.j.conservera.tandas == [] and p.j.conservera.stats == {"procesados": 2, "valor": 108}
    assert "veda" in p.sis.conservera.dejar(l, "salazon")        # solo queda lo de la veda y lo curado


def test_con_menos_espera_la_mitad_y_en_un_local_tuyo_solo_los_materiales(robot):
    p = partida(robot, dinero=1000, conservera="corta")
    cv = p.sis.conservera
    r = cv.receta("salazon")
    assert cv.horas(r) == 24
    bar = next(l for l in p.lugares.values() if l.tipo == "bar")
    assert cv.sitio(bar) is None and not cv.opciones_lugar(bar)
    p.j.propiedades.append(bar.id)
    assert cv.sitio(bar) == "propio"
    p.j.pescado = [{"nombre": "una caballa", "valor": 100}]
    assert cv.coste(r, "propio") == 6 and cv.coste(r, "obrador") == 15
    p.cfg["conservera"] = "no"
    assert not cv.opciones_lugar(p.lugares["lonja"])


def test_la_venta_directa_dice_los_euros_y_se_justifica(robot, monkeypatch):
    p = partida(robot, dinero=500)
    p.j.pescado = [{"nombre": "una dorada", "valor": 22}, {"nombre": "un bonito", "valor": 45}]
    monkeypatch.setattr(p.sis.pesca_mas, "revisar_veda", lambda: "")
    justificado = []
    monkeypatch.setattr(menus_lugares.contenido, "ingreso", lambda jug, fuente, n: justificado.append((fuente, n)))
    assert menus_lugares.vender_pesca_directa(p) == ("", 2, 67)
    assert p.j.dinero == 567 and p.j.pescado == [] and justificado == [("pesca", 67)]
    assert menus_lugares.vender_pesca_directa(p) is None
