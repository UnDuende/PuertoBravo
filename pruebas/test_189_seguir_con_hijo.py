"""1.8.9: con una hija o un hijo mayor de edad, llevar también su vida (se vuelve desde Protagonistas) o pasarle el
testigo y retirarse (no se deshace, pide confirmación, con su edad y su aspecto, y quien eras queda como su madre)."""
from juego import familia as F


def _adulta(p, nombre, sexo):
    return p.fam_nacer(nombre, sexo=sexo, edad=p.fam_dias_para(F.ETAPAS[-1]["edad_desde"]) + 1)


def test_llevar_tambien_su_vida_y_volver(robot):
    p = robot.nueva_partida()
    hm = p.sis.historia_mas
    p.j.nombre, p.j.apellido, p.j.genero = "Romina", "Fiola", "m"
    p.mv().update(edad=52, edad_dia=p.dia)
    alba = _adulta(p, "Alba", "m")
    _adulta(p, "Hugo", "h")
    p.j.dinero = 5000
    o, _ = hm.llevar_vida(hm.candidatos()[0])
    assert o is not None and alba.get("vida") == o["id"]
    assert [c["nombre"] for c in hm.candidatos()] == ["Hugo"]          # ya es otra de tus vidas: no toma el testigo
    assert "Alba: tu hija, otra de tus vidas" in hm.arbol()
    ok, _ = p.vp_cambiar_a(o)
    q = robot.app.partida
    assert ok and q.j.nombre == "Alba" and q.j.apellido == "Fiola"
    assert q.vs_edad() == p.fam_anios(alba) < 30                      # su edad, no la de su madre
    fam = [x["nombre"] for x in q.sis.familia_prota.miembros()]
    assert "Romina Fiola" in fam and "Hugo" in fam
    romina = next(x for x in q.vp_otros if (x.get("jugador") or {}).get("nombre") == "Romina")
    ok, _ = q.vp_cambiar_a(romina)                                    # y se vuelve a Romina, con lo suyo
    r = robot.app.partida
    assert ok and r.j.nombre == "Romina" and r.j.dinero >= 5000


def test_pasar_el_testigo_con_su_edad_y_quien_eras_se_retira(robot):
    p = robot.nueva_partida()
    hm = p.sis.historia_mas
    p.j.nombre, p.j.apellido, p.j.genero = "Romina", "Fiola", "m"
    p.mv().update(edad=60, edad_dia=p.dia)
    alba = _adulta(p, "Alba", "m")
    edad_alba = p.fam_anios(alba)
    hm.pasar_testigo(hm.candidatos()[0])
    assert p.j.nombre == "Alba" and p.vs_edad() == edad_alba
    fam = {x["nombre"]: x["parentesco"] for x in p.sis.familia_prota.miembros()}
    assert fam.get("Romina Fiola") == "tu madre"


def test_el_testigo_pide_confirmacion(robot):
    p = robot.nueva_partida()
    hm = p.sis.historia_mas
    _adulta(p, "Alba", "m")
    nombre = p.j.nombre
    hm.menu_testigo(hm.candidatos()[0])
    m = robot.app.pila[-1]
    textos = [o.texto if isinstance(o.texto, str) else o.texto() for o in m.opciones]
    assert any("Llevar también la vida de Alba" in t for t in textos)
    i = next(k for k, t in enumerate(textos) if t.startswith("Pasar el testigo"))
    m.opciones[i].accion()                                          # abre la confirmación, no pasa nada todavía
    assert p.j.nombre == nombre and "no se deshace" in robot.app.pila[-1].titulo
