"""El paso del tiempo en la familia: mientras crece un hijo menor de edad, tú y tu pareja cumplís los mismos años que él
(opción «El paso del tiempo en la familia», de serie todos al mismo ritmo), o los hijos van más deprisa, como antes.

También: las partidas de antes no saltan de golpe, los hijos mayores cumplen años con los adultos, tu familia cumple
años contigo y, con la edad, ya no se puede gestar."""
import pytest

from juego import config
from juego import familia as F
from juego.vida_sigue import AJV
from ayudas.menus import cambiar_opcion


def _partida(robot, genero="h", **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", tener_hijos=True,
                          envejecer="despacio"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.j.genero = genero
    return p


def _pareja(p, genero="m"):
    pers = next(x for x in p.dato_adulto("personas") if x.get("genero") == genero and int(x.get("edad", 99)) < 40)
    pid = pers["id"]
    p.relacion(pid).update(estado="pareja", afinidad=90, citas=10)
    p.j.pareja = pid
    p.j.convive, p.j.convive_casa, p.j.convive_desde = pid, "casa_abuela", p.dia
    return pers


def _dias(p, n):
    for _ in range(n):
        p.dia += 1
        p.dia_vida_sigue()


def test_la_opcion(robot):
    assert config.POR_DEFECTO["familia_tiempo"] == "juntos"
    assert config.OPCIONES["familia_tiempo"] == ["juntos", "hijos_deprisa"]
    _partida(robot)
    c = cambiar_opcion(robot, "familia_tiempo", con={"tener_hijos": True})
    assert c.antes == "juntos" and c.despues == "hijos_deprisa"
    assert "si tu hijo pasa diez años, vosotros también" in c.ayuda


def test_con_un_hijo_creciendo_cumples_sus_mismos_anios(robot):
    p = _partida(robot)
    pers = _pareja(p)
    edad, edad_pareja = p.vs_edad(), p.vs_edad_de(pers)
    h = p.fam_nacer("Lucía", sexo="m", pareja=pers["id"])
    _dias(p, 11)
    anios_hijo = p.fam_anios(h)
    assert anios_hijo >= 8
    assert abs((p.vs_edad() - edad) - anios_hijo) <= 2          # tú, lo mismo que tu hija
    assert abs((p.vs_edad_de(pers) - edad_pareja) - anios_hijo) <= 2      # y tu pareja
    assert "cumples" in robot.dicho()


def test_con_los_hijos_mas_deprisa_como_antes(robot):
    p = _partida(robot, familia_tiempo="hijos_deprisa")
    pers = _pareja(p)
    edad = p.vs_edad()
    h = p.fam_nacer("Lucía", sexo="m", pareja=pers["id"])
    _dias(p, 11)
    assert p.fam_anios(h) >= 8
    assert p.vs_edad() == edad                                   # despacio: un año cada sesenta días
    _dias(p, AJV.entero("despacio_dias"))
    assert p.vs_edad() == edad + 1


def test_sin_hijos_al_ritmo_de_envejecer(robot):
    p = _partida(robot)
    edad = p.vs_edad()
    _dias(p, AJV.entero("despacio_dias") - 1)
    assert p.vs_edad() == edad
    _dias(p, 1)
    assert p.vs_edad() == edad + 1


def test_sin_envejecer_los_adultos_no_cumplen_anios(robot):
    p = _partida(robot, envejecer="no")
    pers = _pareja(p)
    edad, edad_pareja = p.vs_edad(), p.vs_edad_de(pers)
    p.fam_nacer("Lucía", sexo="m", pareja=pers["id"])
    _dias(p, 11)
    assert p.vs_edad() == edad and p.vs_edad_de(pers) == edad_pareja
    p.cfg["envejecer"] = "despacio"                              # al encenderlo, lo de antes no se cobra de golpe
    _dias(p, 1)
    assert p.vs_edad() - edad <= 2


def test_una_partida_de_antes_no_salta_de_golpe(robot):
    p = _partida(robot)
    pers = _pareja(p)
    h = p.fam_nacer("Lucía", sexo="m", pareja=pers["id"], nacio=p.dia - 15)     # una hija de hace quince días, de una partida antigua
    d = p.mv()
    edad = p.vs_edad()
    d.pop("edad_visto", None)
    d.pop("anios", None)
    d["edad_dia"] = p.dia - 20
    assert p.vs_anios_pasados() == 0.0
    edad_pareja = p.vs_edad_de(pers)
    _dias(p, 1)
    assert p.vs_edad() - edad <= 2 and p.vs_edad_de(pers) - edad_pareja <= 2
    assert p.fam_anios(h) >= 10


def test_los_hijos_mayores_cumplen_anios_con_los_adultos(robot):
    p = _partida(robot)
    pers = _pareja(p)
    mayor = p.fam_nacer("Marta", sexo="m", pareja=pers["id"], nacio=p.dia - 40)     # ya mayor de edad
    assert p.fam_es_adulto(mayor)
    _dias(p, 1)
    a = p.vs_anios_hijo(mayor)
    p.fam_nacer("Leo", sexo="h", pareja=pers["id"])                # un hermano pequeño: los años corren para todos
    _dias(p, 11)
    assert p.vs_anios_hijo(mayor) - a >= 8


def test_tu_familia_cumple_anios_contigo(robot):
    p = _partida(robot)
    fp = p.sis.familia_prota
    x = {"edad": 21}
    assert fp.edad(x) == 21
    pers = _pareja(p)
    p.fam_nacer("Lucía", sexo="m", pareja=pers["id"])
    _dias(p, 11)
    assert fp.edad(x) >= 29


def test_con_la_edad_ya_no_se_puede_gestar(robot):
    p = _partida(robot, genero="m")
    pers = _pareja(p, genero="h")
    assert ("natural", "tu") in p.fam_vias(pers)
    p.mv()["edad"] = F.AJ.entero("gestar_edad_max")
    vias = p.fam_vias(pers)
    assert ("natural", "tu") not in vias and ("adopcion", "") in vias
    p.cfg["envejecer"] = "no"                                    # sin envejecer, la edad no cuenta
    assert ("natural", "tu") in p.fam_vias(pers)


@pytest.mark.parametrize("ritmo", config.OPCIONES["familia_ritmo"])
def test_de_bebe_a_mayor_de_edad_tu_y_tu_pareja_cumplis_sus_dieciocho(robot, ritmo):
    """Con cualquier ritmo de la familia y todos al mismo ritmo: cuando tu hija cumple dieciocho, tú tienes los que tenías al
    tenerla y dieciocho más (con un año de margen por el redondeo), y tu pareja también; después seguís a la par."""
    p = _partida(robot, familia_ritmo=ritmo, envejecer="normal")
    pers = _pareja(p)
    _dias(p, 1)                                                  # la primera medianoche de la partida, antes de que nazca
    edad, edad_pareja = p.vs_edad(), p.vs_edad_de(pers)
    h = p.fam_nacer("Lucía", sexo="m", pareja=pers["id"])
    dias = 0
    while not p.fam_es_adulto(h) and dias < 400:
        _dias(p, 1)
        dias += 1
    assert p.fam_es_adulto(h) and p.vs_anios_hijo(h) == 18
    assert abs((p.vs_edad() - edad) - 18) <= 1 and abs((p.vs_edad_de(pers) - edad_pareja) - 18) <= 1
    _dias(p, AJV.entero("normal_dias"))                         # ya sin hijos que crecer: un año por cada año del calendario
    assert p.vs_anios_hijo(h) == 19 and abs((p.vs_edad() - edad) - p.vs_anios_hijo(h)) <= 1


def test_envejecer_normal_es_un_ano_del_calendario():
    from juego import ganaderia
    assert AJV.entero("normal_dias") == ganaderia.dias_ano() and AJV.entero("despacio_dias") == 2 * ganaderia.dias_ano()
