"""1.8.4, foro: el relevo de la muerte permanente, coherente. Quien hereda es otra persona: empieza con su propia salud, su
edad y su aspecto (sin las heridas, las adicciones, el cansancio, la ropa sucia ni los antecedentes de quien murió), deja de
estar por la ciudad como alguien aparte (ni en el chiringuito ni en tus contactos), quien era su pareja ya no lo es y quien
murió queda como recuerdo con su duelo. Lo heredado según el testamento se conserva. Con «Al morir con muerte permanente»
en preguntar, un menú deja elegir: seguir como el heredero, una partida nueva o terminar con el resumen de la vida."""
import pytest

from juego import config, genero, opciones_dep as dep
from juego.menus import Dialogo, Menu
from ayudas.menus import cambiar_opcion


def _partida(robot, gen="h", **opciones):
    p = robot.nueva_partida()
    # sin «Tu familia»: el hermano de Dani también podría seguir la historia (eso se prueba en test_211_heredero_familia.py)
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", muerte_permanente=True, familia_prota=False),
                     **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    p.j.genero = genero.poner(gen)
    return p


def _hijo_adulto(p, nombre="Mateo", sexo="h"):
    from juego import familia as F
    return p.fam_nacer(nombre, sexo=sexo, edad=p.fam_dias_para(F.ETAPAS[-1]["edad_desde"]) + 1)


def _con_pareja(p, pid="lucia"):
    r = p.relacion(pid)
    r["estado"] = "pareja"
    r["afinidad"] = 90
    p.j.pareja = pid
    p.j.convive = pid
    return p.persona_social(pid)


def _vida_dura(p):
    """Quien muere llega hecho polvo: herido, enfermo, con adicciones, cansado, sucio, con antecedentes y mayor."""
    j = p.j
    j.salud_max = 140.0
    j.salud = 0.0
    j.efectos = [{"id": "x", "hasta": 1e9}]
    j.adiccion = {"x": 70}
    j.ultima_dosis = {"x": p.dia}
    j.hambre, j.sed, j.sueno, j.suciedad = 80.0, 70.0, 90.0, 95.0
    j.its = p.dia
    j.lesion = {"id": "pierna", "hasta": 10 ** 9}
    j.antecedentes = [{"d": 1, "g": 3, "t": "atraco", "c": 999}]
    j.alias = "El Tuerto"
    j.carne_puntos = 0
    j.contrato = {"empleo": "taxi"}
    j.ropa = "traje manchado"
    p.mv()["edad"] = 71
    p.mv()["ropa"] = {"m": {"sangre": 80}, "g": 90}
    vp = p.vp()
    vp.update(peso=92.0, forma=10.0, tatuajes=[{"t": "calavera", "z": "cuello"}], pelo="cresta")
    vp["red"]["seguidores"] = 9000


def _dialogo(robot):
    """Todo lo que dirá el diálogo abierto, de una vez."""
    cima = robot.app.pila[-1]
    assert isinstance(cima, Dialogo)
    return " ".join(t for _, t in cima.lineas)


# ====================================================================== la opción
def test_la_opcion(robot):
    assert config.POR_DEFECTO["muerte_permanente_relevo"] == "preguntar"
    assert config.OPCIONES["muerte_permanente_relevo"] == ["preguntar", "heredero"]
    assert "muerte_permanente_relevo" in dep.FOTO
    r = cambiar_opcion(robot, "muerte_permanente_relevo", con={"muerte_permanente": True})
    assert r.antes == "preguntar" and r.despues == "heredero"


# ====================================================================== la pareja sigue: es otra persona
def test_sigue_tu_pareja_con_su_salud_su_edad_y_su_aspecto(robot):
    p = _partida(robot, muerte_permanente_relevo="heredero")
    pers = _con_pareja(p)
    assert pers is not None and pers["nombre"] == "Lucía Ferrer"
    _vida_dura(p)
    p.j.dinero, p.j.banco = 500, 1000
    casas = list(p.j.propiedades)
    p.morir()
    j = p.j
    # quién es
    assert j.nombre == "Lucía" and j.genero == "m" and j.voz != "dani"
    assert p.vs_edad() == pers["edad"]
    # su propia salud y su estado
    assert j.salud == j.salud_max == 100.0
    assert j.efectos == [] and j.adiccion == {} and j.ultima_dosis == {} and j.lesion == {} and j.its == 0
    assert j.hambre == j.sed == j.sueno == j.suciedad == 0.0
    assert j.antecedentes == [] and j.alias == "" and j.carne_puntos == 12 and j.contrato == {}
    assert j.ropa != "traje manchado" and p.mv()["ropa"] == {}
    # su aspecto: el de sus datos (el ancla del antebrazo), y un cuerpo que no es el de quien murió
    vp = p.vp()
    assert [t["t"] for t in vp["tatuajes"]] == ["ancla"] and vp["pelo"] == ""
    assert vp["peso"] < 80 and vp["forma"] > 20
    assert vp["red"]["seguidores"] < 9000
    # lo heredado se queda
    assert j.dinero == 500 and j.banco == 1000 and j.propiedades == casas
    # ya no está aparte: ni en el chiringuito ni en tu lista, ni es tu pareja
    assert p.persona_social("lucia") is None
    assert all(x["id"] != "lucia" for x in p.dato_adulto("personas"))
    assert j.pareja == "" and j.convive == "" and "lucia" not in j.relaciones
    # quien murió es un recuerdo, con su duelo
    assert p.mv()["antepasados"][-1]["nombre"] == "Dani Roca" and p.mv()["duelo"]["difunto"] == "Dani Roca"
    dicho = _dialogo(robot)
    assert "Ahora eres Lucía" in dicho and "Tu salud es tuya" in dicho and "Heredas" in dicho
    robot.saltar_dialogos()


@pytest.mark.parametrize("sexo", ["h", "m"])
def test_sigue_tu_hijo_y_tu_pareja_ya_no_es_su_pareja(robot, sexo):
    p = _partida(robot, gen="m" if sexo == "h" else "h", muerte_permanente_relevo="heredero")
    _con_pareja(p)
    h = _hijo_adulto(p, "Mateo" if sexo == "h" else "Alba", sexo)
    _vida_dura(p)
    p.morir()
    j = p.j
    assert j.nombre == h["nombre"] and j.genero == sexo
    assert p.vs_edad() == 18 and j.salud == 100.0 and j.adiccion == {}
    assert j.pareja == "" and j.convive == ""
    r = j.relaciones["lucia"]
    assert r["estado"] == "conocida" and r["parentesco"] == "progenitor"
    assert p.persona_social("lucia") is not None                  # tu madre sigue en el mundo: no es quien hereda
    assert p.vp()["tatuajes"] == [] and p.vp()["barba"] == ""
    robot.saltar_dialogos()


def test_partida_guardada_tras_el_relevo(robot):
    p = _partida(robot, muerte_permanente_relevo="heredero")
    _con_pareja(p)
    p.morir()
    robot.saltar_dialogos()
    d = p.a_dict()
    robot.app.empezar_partida(d)
    q = robot.app.partida
    assert q.j.nombre == "Lucía" and q.persona_social("lucia") is None


# ====================================================================== el menú al morir
def _menu_muerte(robot, p):
    p.morir()
    assert isinstance(robot.app.pila[-1], Dialogo)
    while isinstance(robot.app.pila[-1], Dialogo):
        robot.app.pila[-1]._fin()
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and not m.escapable
    return m


def test_preguntar_y_seguir_como_el_heredero(robot):
    p = _partida(robot)
    _con_pareja(p)
    _vida_dura(p)
    m = _menu_muerte(robot, p)
    textos = [o.texto for o in m.opciones]
    edad = p.persona_social("lucia")["edad"]
    assert textos == [f"Seguir como Lucía Ferrer: tu pareja, mujer de {edad} años", "Empezar una partida nueva", "Terminar con el resumen de tu vida"]
    assert all(o.ayuda for o in m.opciones)
    assert p.j.nombre == "Dani"                                    # hasta que eliges, nada cambia
    m.opciones[0].accion()
    assert p.j.nombre == "Lucía" and p.j.salud == 100.0
    assert "Ahora eres Lucía" in _dialogo(robot)
    robot.saltar_dialogos()
    assert robot.app.pila[-1] is p


def test_preguntar_y_empezar_una_partida_nueva(robot):
    p = _partida(robot)
    _con_pareja(p)
    m = _menu_muerte(robot, p)
    m.opciones[1].accion()
    robot.saltar_dialogos()
    cima = robot.app.pila[-1]
    assert robot.app.partida is None
    assert isinstance(cima, Menu) and cima.titulo == "Elige tu personaje"


def test_preguntar_sin_heredero(robot, monkeypatch):
    p = _partida(robot)
    vuelta = []
    monkeypatch.setattr(robot.app, "volver_al_menu", lambda: vuelta.append(1))
    m = _menu_muerte(robot, p)
    assert [o.texto for o in m.opciones] == ["Empezar una partida nueva", "Terminar con el resumen de tu vida"]
    m.opciones[-1].accion()
    assert "Una vida de" in _dialogo(robot)
    robot.saltar_dialogos()
    assert vuelta


def test_sin_muerte_permanente_todo_como_antes(robot):
    p = _partida(robot, muerte_permanente=False)
    _con_pareja(p)
    p.j.salud = 0.0
    p.morir()
    assert p.j.nombre == "Dani" and p.j.pareja == "lucia" and p.persona_social("lucia") is not None
    robot.saltar_dialogos()


def test_la_gente_de_quien_murio_no_es_la_tuya(robot):
    """Foro 1142: al seguir con tu hija, la ex de tu padre no es tu ex y sus amigos no son de golpe los tuyos: te conocen
    por ser de su familia, con algo de la confianza que le tenían."""
    p = _partida(robot, muerte_permanente_relevo="heredero")
    _con_pareja(p)
    ex = next(x["id"] for x in p.dato_adulto("personas") if x["id"] != "lucia")
    r = p.relacion(ex)
    r.update(estado="ex", afinidad=70, ruptura_dia=p.dia, citas=12)
    amiga = next(x["id"] for x in p.dato_adulto("personas") if x["id"] not in ("lucia", ex))
    p.relacion(amiga)["afinidad"] = 90
    _hijo_adulto(p, "Andrea", "m")
    p.morir()
    j = p.j
    r = j.relaciones[ex]
    assert r["estado"] == "conocida" and "ruptura_dia" not in r and "citas" not in r and r["de_antes"]
    assert r["afinidad"] <= 30 and j.relaciones[amiga]["afinidad"] == 30
    assert j.relaciones["lucia"]["parentesco"] == "progenitor"      # tu madre sigue siendo tu madre
    robot.saltar_dialogos()
