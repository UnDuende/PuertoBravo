"""Cada personaje puede traer su propia historia y su propio sitio de inicio."""
from types import SimpleNamespace

from juego import inicio_personaje


def _partida(personajes, misiones, j=None):
    p = SimpleNamespace(datos={"personajes": personajes, "misiones": misiones}, j=j or SimpleNamespace(personaje=""))
    return p


def test_una_historia_propia_deja_fuera_la_de_serie():
    p = _partida(
        [{"id": "sh", "historia": "sh"}],
        [{"id": "m01", "historia": "base"}, {"id": "sh01", "historia": "sh"}, {"id": "tut01"}],
        j=SimpleNamespace(personaje="sh"),
    )
    assert inicio_personaje.historia(p) == "sh"
    assert not inicio_personaje.vale_mision(p, {"id": "m01", "historia": "base"})
    assert inicio_personaje.vale_mision(p, {"id": "sh01", "historia": "sh"})
    assert inicio_personaje.vale_mision(p, {"id": "tut01"})


def test_sin_historia_sigue_viendo_todo():
    p = _partida(
        [{"id": "sh"}],
        [{"id": "m01", "historia": "base"}, {"id": "sh01", "historia": "sh"}],
        j=SimpleNamespace(personaje="sh"),
    )
    assert inicio_personaje.historia(p) == ""
    assert inicio_personaje.vale_mision(p, {"id": "m01", "historia": "base"})
    assert inicio_personaje.vale_mision(p, {"id": "sh01", "historia": "sh"})


def test_el_personaje_propio_pertenece_a_la_historia_de_serie():
    p = _partida([{"id": "propio"}], [], j=SimpleNamespace(personaje="propio"))
    assert inicio_personaje.historia(p) == "base"
    assert inicio_personaje.vale_mision(p, {"id": "m01", "historia": "base"})
    assert not inicio_personaje.vale_mision(p, {"id": "sh01", "historia": "sh"})


def _con_inicio():
    lugar = SimpleNamespace(id="sh_plaza", mapa="sh_1927", x=320, y=480, nombre="Plaza del Pueblo")
    mapa = SimpleNamespace(id="sh_1927", lugares={"sh_plaza": lugar})
    p = SimpleNamespace(
        datos={
            "personajes": [{"id": "sh", "historia": "sh", "inicio": {"lugar": "sh_plaza", "mapa": "sh_1927", "mision": "sh01", "intro": "Empiezas en la plaza."}}],
            "misiones": [{"id": "sh01", "historia": "sh"}],
        },
        mapas={"sh_1927": mapa},
        lugares={"sh_plaza": lugar},
        j=SimpleNamespace(personaje="sh", x=0, y=0),
    )
    return p, lugar, mapa


def test_el_inicio_se_resuelve_con_su_mapa_y_su_lugar():
    p, lugar, mapa = _con_inicio()
    ini = inicio_personaje.resolver(p, "sh")
    assert ini["mapa"] is mapa
    assert ini["lugar"] is lugar
    assert ini["mision"] == "sh01"
    assert ini["intro"] == "Empiezas en la plaza."
    assert inicio_personaje.mundo_inicio(p, "sh") is mapa


def test_colocar_pone_al_jugador_y_marca_su_primera_mision():
    p, lugar, _mapa = _con_inicio()
    visto = []

    def aplicar(ident):
        visto.append(ident)

    p.aplicar_personaje = aplicar
    inicio_personaje.colocar(p, "sh")
    assert visto == ["sh"]
    assert (p.j.x, p.j.y) == (lugar.x, lugar.y)
    assert p.mision_marcada == "sh01"


def test_sin_inicio_se_queda_en_el_bar_de_siempre():
    bar = SimpleNamespace(id="bar_gaviota", x=100, y=50)
    p = SimpleNamespace(
        datos={"personajes": [{"id": "sh"}], "misiones": []},
        mundo=SimpleNamespace(lugares={"bar_gaviota": bar}),
        j=SimpleNamespace(personaje="sh", x=0, y=0),
    )
    p.aplicar_personaje = lambda ident: None
    inicio_personaje.colocar(p, "sh")
    assert (p.j.x, p.j.y) == (75, 50)


def test_un_inicio_sin_lugar_no_rompe_la_partida():
    p = SimpleNamespace(
        datos={"personajes": [{"id": "sh", "inicio": {"lugar": "no_existe"}}], "misiones": []},
        mapas={},
        lugares={},
        j=SimpleNamespace(personaje="sh"),
    )
    assert inicio_personaje.resolver(p, "sh") is None
    assert inicio_personaje.mundo_inicio(p, "sh") is None


def test_una_partida_de_mod_empieza_en_su_lugar_y_su_mision(robot):
    robot.app.datos["personajes"].append({
        "id": "zz_mod", "nombre": "Mod", "apellido": "Prueba", "genero": "h", "historia": "prueba",
        "desc": "Personaje de prueba con su propio inicio.",
        "inicio": {"lugar": "casa_abuela", "mision": "tut01", "intro": "Empiezas en tu casa."},
    })
    p = robot.nueva_partida("Mod")
    lugar = p.mundo.lugares["casa_abuela"]
    assert p.j.personaje == "zz_mod"
    assert p.mundo.id == "puerto_bravo"
    assert (p.j.x, p.j.y) == (lugar.x, lugar.y)
    assert p.mision_marcada == "tut01"
    assert "Empiezas en tu casa." in robot.dicho()


def test_una_partida_de_mod_puede_empezar_en_otra_localidad(robot):
    robot.app.datos["personajes"].append({
        "id": "zz_mod_lejos", "nombre": "Lejos", "apellido": "Prueba", "genero": "h", "historia": "prueba",
        "desc": "Personaje de prueba que empieza fuera de Puerto Bravo.",
        "inicio": {"mapa": "san_lucero", "lugar": "sl_hospital", "mision": "tut01"},
    })
    p = robot.nueva_partida("Lejos")
    assert "san_lucero" in p.mapas, list(p.mapas)[:30]
    assert "sl_hospital" in p.lugares
    assert p.mundo.id == "san_lucero"
    lugar = p.mundo.lugares["sl_hospital"]
    assert p.j.personaje == "zz_mod_lejos"
    assert (p.j.x, p.j.y) == (lugar.x, lugar.y)