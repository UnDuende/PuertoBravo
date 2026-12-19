"""El voluntariado del pueblo (servicios_rurales.py): se llega desde la cooperativa, cuesta horas y a veces dinero, sube
el prestigio entre los vecinos y en la cooperativa, es una labor al día compartida con la ONG, unas pocas a la semana,
cuenta como voluntariado y se apaga en Opciones."""
from juego import config, contenido, menus_juego, servicios_rurales as S
from ayudas import elegir, partida, texto


def _pueblo(robot, **opciones):
    p = partida(robot, dinero=5000, **opciones)
    p.dia = 20
    l = p.lugares["vs_cooperativa"]
    p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    robot.frames(1)
    return p, l


def test_datos_y_opcion():
    assert config.POR_DEFECTO["servicios_rurales"] is True and contenido.SISTEMAS["servicios_rurales"] == "vida"
    ids = {x["id"] for x in S.SERVICIOS}
    assert {"clinica_rural", "bomberos_voluntarios", "patrulla_forestal", "replantar"} <= ids
    assert not ids & {"limpieza_rios", "fauna"}, "la limpieza del agua y los rescates de fauna ya están en el juego"
    for x in S.SERVICIOS:
        assert x["cada"] >= 1 and x["horas"] > 0 and x.get("ayuda") and "€" not in x["nombre"]


def test_desde_la_cooperativa_se_echa_una_mano(robot):
    p, l = _pueblo(robot)
    ciud, voluntariado = p.j.ciudadania, p.j.stats.get("voluntariado", 0)
    menus_juego.lugar(p, l)
    elegir(robot, "Echar una mano en el pueblo")
    assert robot.app.pila[-1].titulo == "Echar una mano en el pueblo"
    clinica = S.servicio("clinica_rural")
    elegir(robot, clinica["nombre"])
    assert p.j.dinero == 5000 - clinica["coste"]
    assert p.j.ciudadania > ciud and p.j.stats["voluntariado"] == voluntariado + 1
    assert "enfermera" in robot.dicho()
    elegir(robot, S.servicio("banco_alimentos")["nombre"])
    assert "Hoy ya has echado una mano" in robot.dicho() and p.j.stats["voluntariado"] == voluntariado + 1


def test_una_al_dia_con_la_ong_y_unas_pocas_a_la_semana(robot):
    p, _ = _pueblo(robot)
    sr = p.sis.servicios_rurales
    p.voluntariado()                                   # la ONG de la ciudad
    assert "Hoy ya" in sr.prestar("banco_alimentos")
    for ident in ("banco_alimentos", "comedor_escolar", "escuela_agraria"):
        p.dia += 1
        assert sr.prestar(ident) == S.servicio(ident)["hecho"]
    p.dia += 1
    assert sr.motivo(S.servicio("replantar")) == S.AJ.frase("frases_semana")
    assert sr.motivo(S.servicio("comedor_escolar")).startswith("Esa labor ya la hiciste")
    p.dia += 7
    assert sr.motivo(S.servicio("replantar")) == ""


def test_sube_el_prestigio_de_la_cooperativa_y_la_opcion_lo_apaga(robot):
    p, l = _pueblo(robot)
    sr = p.sis.servicios_rurales
    antes = int(p.j.campo_vida.coop or 0)
    sr.prestar("bomberos_voluntarios")
    assert int(p.j.campo_vida.coop) == antes + S.servicio("bomberos_voluntarios")["prestigio"]
    assert sr.veces("bomberos_voluntarios") == 1
    p.cfg["servicios_rurales"] = False
    assert sr.opciones_lugar(l) == []
    assert not [o for o in sr.opciones_lugar(p.lugares["vs_cooperativa"]) if "Echar una mano" in texto(o)]
