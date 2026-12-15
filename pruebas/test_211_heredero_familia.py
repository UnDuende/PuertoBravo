"""Quién sigue tu historia al morir, y la familia que queda (aviso en el foro, 1.8.7).

Con la muerte permanente, al morir con varios que pueden seguir tu historia (tus hijas e hijos mayores de edad, tu pareja
y, si no hay hijos mayores, tus hermanos adultos) se elige en un menú: cada uno con su nombre, lo que es de ti, si es
hombre o mujer y su edad; Escape sigue con el primero. Quien sigue es hija o hijo de quien murió: sus demás hijos son sus
hermanos, no sus hijos. Los mayores de edad hacen su vida y se les llama en Tu familia; los menores se van con su otro
padre o su otra madre, con sus abuelos o, si no hay nadie, quedan a tu cargo sin dejar de ser tus hermanos. La madre de
quien murió es tu abuela, y su hermano, tu tío. Lo heredado (dinero, casas y negocios) sigue como antes."""
import pygame

from juego import familia as F, familia_prota as FP
from juego.menus import Dialogo, Menu


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", muerte_permanente=True), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    return p


def _adulto(p, nombre, sexo, mas_dias=1, pareja=None):
    return p.fam_nacer(nombre, sexo=sexo, edad=p.fam_dias_para(F.ETAPAS[-1]["edad_desde"]) + mas_dias, pareja=pareja)


def _menor(p, nombre, sexo, anios=10, pareja=None):
    return p.fam_nacer(nombre, sexo=sexo, edad=p.fam_dias_para(anios), pareja=pareja)


def _con_pareja(p, pid="lucia"):
    r = p.relacion(pid)
    r["estado"] = "pareja"
    r["afinidad"] = 90
    p.j.pareja = pid
    p.j.convive = pid
    return p.persona_social(pid)


def _morir_hasta_el_menu(robot, p):
    p.j.salud = 0.0
    p.morir()
    while isinstance(robot.app.pila[-1], Dialogo):
        robot.tecla(pygame.K_ESCAPE)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "Has muerto. ¿Cómo sigue la historia?"
    return m


def _dialogo(robot):
    cima = robot.app.pila[-1]
    assert isinstance(cima, Dialogo)
    return " ".join(t for _, t in cima.lineas)


def _familia(p):
    return {x["nombre"]: x for x in p.sis.familia_prota.miembros()}


def test_eliges_quien_sigue_y_tus_hermanos_son_tus_hermanos(robot):
    p = _partida(robot)
    _con_pareja(p)
    nora = _adulto(p, "Nora", "m", mas_dias=40, pareja="lucia")
    leo = _adulto(p, "Leo", "h", mas_dias=5, pareja="lucia")
    sara = _menor(p, "Sara", "m", pareja="lucia")                # su madre sigue viva: se queda con ella
    pablo = _menor(p, "Pablo", "h", pareja="nadie_ya")            # sin su otro padre o madre: con su abuela
    p.j.dinero, p.j.banco = 1234, 5000
    casas = list(p.j.propiedades)
    m = _morir_hasta_el_menu(robot, p)
    textos = [o.texto for o in m.opciones]
    edad_lucia = p.persona_social("lucia")["edad"]
    assert textos[:3] == ["Seguir como Nora: tu hija, mujer de 18 años", "Seguir como Leo: tu hijo, hombre de 18 años",
                          f"Seguir como Lucía Ferrer: tu pareja, mujer de {edad_lucia} años"]
    assert textos[3:] == ["Empezar una partida nueva", "Terminar con el resumen de tu vida"]
    assert "Pueden seguir tu historia 3 personas" in robot.dicho()
    assert p.j.nombre == "Dani"                                   # hasta que eliges, nada cambia
    # eliges a Leo, el segundo, con las flechas y Intro
    robot.tecla(pygame.K_DOWN)
    robot.tecla(pygame.K_RETURN)
    j = p.j
    assert j.nombre == "Leo" and j.genero == "h" and j.apellido == "Roca"
    dicho = _dialogo(robot)
    # tus hermanos no son tus hijos
    assert p.fam_hijos() == []
    assert all(h not in p.fam_hijos() for h in (nora, leo, sara, pablo))
    fam = _familia(p)
    assert fam["Nora"]["parentesco"] == "tu hermana" and p.sis.familia_prota.es_adulto(fam["Nora"])
    assert fam["Sara"]["parentesco"] == "tu hermana" and "Lucía Ferrer, su madre" in fam["Sara"]["vive_con"]
    assert fam["Pablo"]["parentesco"] == "tu hermano" and fam["Pablo"]["vive_con"] == "Carmen, tu abuela"
    # la familia de tu padre: su madre es tu abuela, su hermano tu tío y su prima una pariente
    assert fam["Carmen"]["parentesco"] == "tu abuela" and fam["Nico"]["parentesco"] == "tu tío"
    assert fam["Lola"]["parentesco"] == "una pariente tuya"
    assert "Nora, tu hermana, ya es mayor de edad" in dicho and "Sara, tu hermana, aún es menor de edad" in dicho
    # la pareja de quien murió es tu madre, no tu pareja
    assert j.pareja == "" and j.relaciones["lucia"]["parentesco"] == "progenitor"
    # la herencia, como antes
    assert j.dinero == 1234 and j.banco == 5000 and j.propiedades == casas
    assert "Ahora eres Leo Roca, hijo de Dani Roca" in dicho
    robot.saltar_dialogos()
    assert robot.app.pila[-1] is p
    # en el móvil, en Tu familia, se les llama
    p.sis.familia_prota.menu()
    llamadas = [o.texto for o in robot.app.pila[-1].opciones]
    assert any(t.startswith("Llamar a Nora, tu hermana") for t in llamadas)
    assert any(t.startswith("Llamar a Carmen, tu abuela") for t in llamadas)
    robot.tecla(pygame.K_ESCAPE)


def test_escape_sigue_con_el_mayor(robot):
    p = _partida(robot)
    _adulto(p, "Marcos", "h", mas_dias=3)
    _adulto(p, "Irene", "m", mas_dias=60)                         # la mayor, aunque nació después en la lista
    m = _morir_hasta_el_menu(robot, p)
    assert m.opciones[0].texto.startswith("Seguir como Irene: tu hija, mujer")
    assert "Escape sigue con Irene" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    assert p.j.nombre == "Irene" and p.j.genero == "m"
    assert _familia(p)["Marcos"]["parentesco"] == "tu hermano"
    robot.saltar_dialogos()


def test_con_uno_solo_dice_quien_es(robot):
    p = _partida(robot)
    _adulto(p, "Alba", "m")
    m = _morir_hasta_el_menu(robot, p)
    assert "Solo puede seguir tu historia Alba: tu hija, mujer de 18 años" in robot.dicho()
    assert [o.texto for o in m.opciones][0] == "Seguir como Alba: tu hija, mujer de 18 años"
    m.opciones[0].accion()
    assert p.j.nombre == "Alba"
    robot.saltar_dialogos()


def test_el_testamento_va_primero(robot):
    p = _partida(robot)
    _adulto(p, "Mayor", "h", mas_dias=90)
    menor = _adulto(p, "Benjamina", "m", mas_dias=2)
    p.mv()["testamento"] = {"relevo": "h:" + str(menor["id"]), "dia": p.dia}
    m = _morir_hasta_el_menu(robot, p)
    assert m.opciones[0].texto.startswith("Seguir como Benjamina")
    robot.tecla(pygame.K_ESCAPE)
    assert p.j.nombre == "Benjamina" and _familia(p)["Mayor"]["parentesco"] == "tu hermano"
    robot.saltar_dialogos()


def test_seguir_con_el_heredero_como_antes(robot):
    p = _partida(robot, muerte_permanente_relevo="heredero")
    _adulto(p, "Ana", "m", mas_dias=50)
    _adulto(p, "Bruno", "h", mas_dias=4)
    p.j.dinero = 900
    p.j.salud = 0.0
    p.morir()
    assert p.j.nombre == "Ana" and p.j.dinero == 900              # el mayor, sin preguntar
    assert p.fam_hijos() == [] and _familia(p)["Bruno"]["parentesco"] == "tu hermano"
    robot.saltar_dialogos()


def test_sin_hijos_sigue_tu_hermano(robot):
    p = _partida(robot)
    m = _morir_hasta_el_menu(robot, p)
    assert m.opciones[0].texto == "Seguir como Nico: tu hermano pequeño, hombre de 21 años"
    m.opciones[0].accion()
    j = p.j
    assert j.nombre == "Nico" and j.genero == "h" and p.vs_edad() == 21
    assert "Ahora eres Nico Roca, hermano de Dani Roca" in _dialogo(robot)
    fam = _familia(p)
    assert "Nico" not in fam
    assert fam["Carmen"]["parentesco"] == "tu madre" and fam["Lola"]["parentesco"] == "tu prima"
    robot.saltar_dialogos()


def test_un_menor_sin_nadie_queda_a_tu_cargo_y_crece(robot):
    p = _partida(robot)
    FP.AJ.l["cuidan_menores"] = ["a_tu_cargo"]
    _adulto(p, "Clara", "m")
    dani_hijo = _menor(p, "Teo", "h", anios=17)
    m = _morir_hasta_el_menu(robot, p)
    m.opciones[0].accion()
    assert p.j.nombre == "Clara"
    assert p.fam_hijos() == [dani_hijo] and dani_hijo["tutela"] == "hermano" and dani_hijo["custodia"] == "tuya"
    assert "Teo, tu hermano, aún es menor de edad y no tiene a nadie más" in _dialogo(robot)
    robot.saltar_dialogos()
    assert "Teo: tu hermano" in p.sis.historia_mas.arbol()
    assert all(c["clave"] != "h:" + str(dani_hijo["id"]) for c in p.vs_candidatos())   # no es tu hijo
    # se hace mayor de edad: se va a vivir por su cuenta y sigue en tu familia
    dani_hijo["edad"] = p.fam_dias_para(F.ETAPAS[-1]["edad_desde"]) + 1
    dani_hijo["edad_dia"] = p.dia
    p.sis.familia_prota._al_dia(p.dia)
    assert p.fam_hijos() == [] and _familia(p)["Teo"]["parentesco"] == "tu hermano"
    assert "se va a vivir por su cuenta" in robot.dicho()


def test_la_familia_se_guarda(robot):
    p = _partida(robot, muerte_permanente_relevo="heredero")
    _adulto(p, "Eva", "m", mas_dias=30)
    _adulto(p, "Gael", "h")
    p.j.salud = 0.0
    p.morir()
    robot.saltar_dialogos()
    robot.app.empezar_partida(p.a_dict())
    q = robot.app.partida
    assert q.j.nombre == "Eva" and q.fam_hijos() == []
    assert {x["nombre"]: x["parentesco"] for x in q.sis.familia_prota.miembros()}["Gael"] == "tu hermano"
