"""Las épocas (1.8.4): lo que pasa en segundo plano no mezcla el presente con New Calder en 1929 (la banda detenida va a
una comisaría de hoy, las bandas pelean por los barrios de su época), lo que llevas encima al cruzar el baúl según la
opción «epoca_equipo», las tiendas que venden lo de su época, los coleccionistas del presente, la gente que se fija en
lo que no es de su tiempo, la guía hablada al llegar y el cuarto de la pensión de 1929."""
import random

from juego import config, epocas, gente, opciones_dep


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    return p


def _oir(robot):
    """Lo dicho desde la última vez, y se vacía."""
    reg = robot.app.voz.registro
    out = " | ".join(reg)
    del reg[:]
    return out


def _a_new_calder(p):
    l = p.lugares["nc_volver"]
    p.cambiar_mapa("new_calder", l.x, l.y)
    assert p.mundo.id == "new_calder" and epocas.actual(p) == 1929


def _a_puerto_bravo(p):
    l = p.lugares["pb_baul_new_calder"]
    p.cambiar_mapa("puerto_bravo", l.x, l.y)
    assert p.mundo.id == "puerto_bravo" and epocas.actual(p) is None


# ====================================================================== opciones
def test_las_opciones_existen_con_su_valor_de_serie():
    for k, serie, valores in (("epoca_equipo", "todo", ["todo", "armas", "epoca"]), ("epoca_reacciones", "a_veces", ["a_veces", "a_menudo", "no"]),
                              ("epoca_guia", "primera", ["primera", "siempre", "no"])):
        assert config.POR_DEFECTO[k] == serie and config.OPCIONES[k] == valores and k in opciones_dep.FOTO
    assert config.POR_DEFECTO["epoca_coleccion"] is True and "epoca_coleccion" in opciones_dep.FOTO


def test_las_opciones_estan_en_opciones_con_su_ayuda():
    vistas = {}

    def lista_p(clave, nombre, valores, ayuda, depende=None):
        vistas[clave] = (valores, ayuda)
        return clave

    def si_no(clave, nombre, ayuda, depende=None):
        vistas[clave] = (None, ayuda)
        return clave
    epocas.opciones(lista_p, si_no, opciones_dep.Depende)
    for k in ("epoca_equipo", "epoca_reacciones", "epoca_coleccion", "epoca_guia"):
        assert k in vistas and len(vistas[k][1]) > 60
        if vistas[k][0] is not None:
            assert set(vistas[k][0]) == set(config.OPCIONES[k])


# ====================================================================== el fallo: la banda detenida en 1929
def test_la_banda_detenida_en_1929_va_a_una_comisaria_del_presente(robot):
    p = _partida(robot)
    _a_new_calder(p)
    c = p.det_comisaria()
    assert c is not None and c.tipo == "comisaria" and epocas.del_presente(p, c)
    _a_puerto_bravo(p)
    c = p.det_comisaria()
    assert c is not None and c.mapa == "puerto_bravo"


def test_en_1929_no_hay_juez_de_hoy(robot):
    p = _partida(robot)
    _a_new_calder(p)
    assert p.jus_aplica(5) is False


# ====================================================================== las bandas, cada una en su época
def test_las_familias_de_1929_son_de_1929(robot):
    p = _partida(robot)
    for n in ("Familia Varrone", "Familia Scarano", "Los de Kinnane"):
        assert gente.epoca_banda(n) == 1929
    hoy = gente.nombres_bandas(None)
    antes = gente.nombres_bandas(1929)
    assert hoy and not set(hoy) & set(antes) and set(antes) == {"Familia Varrone", "Familia Scarano", "Los de Kinnane"}
    aqui = {n for n in hoy if gente.activa_en(n, "puerto_bravo")}       # las de hoy que operan en Puerto Bravo (no las de Rocaviva)
    assert set(gente.nombres_bandas()) == aqui                   # en el presente, las de hoy
    _a_new_calder(p)
    assert set(gente.nombres_bandas()) == set(antes)             # en 1929, las de 1929
    _a_puerto_bravo(p)
    assert set(gente.nombres_bandas()) == aqui


def test_la_guerra_de_bandas_reparte_cada_barrio_entre_las_de_su_epoca(robot):
    p = _partida(robot, guerra_calle=True)
    assert p.guerra_activa()
    vistos = set()
    hoy, antes = set(gente.nombres_bandas(None)), set(gente.nombres_bandas(1929))
    for m in p.mapas.values():
        if m.tipo != "ciudad":
            continue
        for b in m.barrios:
            dueno = p.banda_guerra(b)
            if dueno:
                assert dueno in (antes if m.epoca == 1929 else hoy), (m.id, b["id"], dueno)
                vistos.add(m.epoca)
    assert vistos == {None, 1929}


def test_la_reconquista_solo_mira_los_barrios_de_la_epoca_de_la_banda(robot):
    p = _partida(robot)
    uno_hoy = p.mapas["puerto_bravo"].barrios[0]["id"]
    uno_1929 = p.mapas["new_calder"].barrios[0]["id"]
    p.j.territorios += [uno_hoy, uno_1929]
    for banda in gente.nombres_bandas(gente.TODAS):
        m, b, _ = p.rec_elegir_objetivo(banda, azar=random.Random(3))
        if not (gente.activa_en(banda, "puerto_bravo") or gente.activa_en(banda, "new_calder")):
            assert b is None                                     # una banda de Rocaviva solo va a por barrios de Rocaviva
            continue
        assert m is not None and m.epoca == gente.epoca_banda(banda)
        assert b["id"] == (uno_1929 if gente.epoca_banda(banda) == 1929 else uno_hoy)


# ====================================================================== lo que llevas al cruzar
def test_de_serie_te_lo_llevas_todo(robot):
    p = _partida(robot)
    p.j.armas["uzi"] = {"cargador": 20, "reserva": 40}
    p.j.arma = "uzi"
    _a_new_calder(p)
    assert "uzi" in p.j.armas and p.j.arma == "uzi"
    assert not (p.j.baul_epoca.get("armas") or {})


def test_con_armas_lo_moderno_se_queda_en_el_baul_y_vuelve(robot):
    p = _partida(robot, epoca_equipo="armas")
    p.j.armas["uzi"] = {"cargador": 20, "reserva": 40}
    p.j.armas["revolver"] = {"cargador": 6, "reserva": 12}
    p.j.armas["bate"] = {"cargador": 0, "reserva": 0}
    p.j.arma = "uzi"
    _oir(robot)
    _a_new_calder(p)
    dicho = _oir(robot)
    assert "uzi" not in p.j.armas and "revolver" in p.j.armas and "bate" in p.j.armas      # el revólver y el bate existen en 1929
    assert p.j.arma == "punos" and "baúl" in dicho
    assert p.j.baul_epoca["armas"]["presente"]["uzi"] == {"cargador": 20, "reserva": 40}
    # lo de 1929 que consigues allí se queda allí al volver
    p.j.armas["nc_tambor"] = {"cargador": 50, "reserva": 100}
    p.j.arma = "nc_tambor"
    _a_puerto_bravo(p)
    dicho = _oir(robot)
    assert p.j.armas["uzi"] == {"cargador": 20, "reserva": 40} and p.j.arma == "uzi"      # te lo devuelven, y en la mano
    assert "nc_tambor" not in p.j.armas and ("Recuperas" in dicho or "Sacas" in dicho)
    # y al volver a 1929, la ametralladora de tambor te espera
    _a_new_calder(p)
    assert "nc_tambor" in p.j.armas and p.j.arma == "nc_tambor" and "uzi" not in p.j.armas
    assert "nc_tambor" not in epocas.guardado_txt(p) and epocas.guardado_txt(p)


def test_con_epoca_los_objetos_modernos_no_van_al_pasado(robot):
    p = _partida(robot, epoca_equipo="epoca")
    p.j.mochila = [{"id": "movil"}, {"id": "reloj"}]
    _a_new_calder(p)
    assert [x["id"] for x in p.j.mochila] == ["reloj"]
    p.j.mochila.append({"id": "nc_petaca"})
    _a_puerto_bravo(p)
    ids = sorted(x["id"] for x in p.j.mochila)
    assert ids == ["movil", "nc_petaca", "reloj"]                # lo antiguo sí llega a hoy: un coleccionista lo paga


def test_el_mecanico_no_cruza_epocas_con_la_opcion(robot):
    p = _partida(robot)
    coche = next(mo for mo in p.datos["vehiculos"] if mo["id"] == "nc_berlina")
    hoy = next(mo for mo in p.datos["vehiculos"] if not mo.get("barco") and epocas.epoca_de(mo, "vehiculo") is None)
    assert epocas.motivo_traer(p, hoy, "puerto_bravo") == ""         # de serie, como siempre
    p.cfg["epoca_equipo"] = "epoca"
    assert epocas.motivo_traer(p, coche, "new_calder")              # una berlina de 1929 no llega a hoy
    assert epocas.motivo_traer(p, hoy, "puerto_bravo") == ""
    _a_new_calder(p)
    assert epocas.motivo_traer(p, hoy, "puerto_bravo")
    assert epocas.motivo_traer(p, coche, "new_calder") == ""


# ====================================================================== tiendas y coleccionistas
def test_cada_tienda_vende_lo_de_su_epoca(robot):
    p = _partida(robot)
    uzi, tambor, bate = p.armas_d["uzi"], p.armas_d["nc_tambor"], p.armas_d["bate"]
    assert epocas.se_vende_aqui(p, uzi) and not epocas.se_vende_aqui(p, tambor) and epocas.se_vende_aqui(p, bate)
    berlina = next(mo for mo in p.datos["vehiculos"] if mo["id"] == "nc_berlina")
    bici = next(mo for mo in p.datos["vehiculos"] if mo["id"] == "bici")
    assert not epocas.se_vende_aqui(p, berlina, "vehiculo") and epocas.se_vende_aqui(p, bici, "vehiculo")
    _a_new_calder(p)
    assert not epocas.se_vende_aqui(p, uzi) and epocas.se_vende_aqui(p, tambor) and epocas.se_vende_aqui(p, bate)
    assert epocas.se_vende_aqui(p, berlina, "vehiculo") and epocas.se_vende_aqui(p, bici, "vehiculo")


def test_lo_que_se_encuentra_es_de_la_epoca(robot):
    from juego import mochila
    _partida(robot)
    random.seed(1)
    for _ in range(80):
        o = mochila.de("guantera", 1929)
        assert o is None or epocas.vale_en(o, 1929, "objeto")
        o = mochila.de("guantera", None)
        assert o is None or epocas.vale_en(o, None, "objeto")
    assert any(mochila.de("guantera", 1929)["id"].startswith("nc_") for _ in range(80))


def test_un_coleccionista_paga_mas_por_lo_de_otra_epoca(robot):
    p = _partida(robot)
    petaca = mochila_d("nc_petaca")
    assert epocas.prima_coleccion(p, petaca) == epocas.AJ("coleccion_pct") / 100.0 > 1
    assert "1929" in epocas.coleccion_txt(p, petaca)
    assert epocas.prima_coleccion(p, mochila_d("reloj")) == 1.0 and epocas.prima_coleccion(p, mochila_d("movil")) == 1.0
    assert epocas.prima_coleccion(p, p.armas_d["nc_tambor"], "arma") > 1
    p.cfg["epoca_coleccion"] = False
    assert epocas.prima_coleccion(p, petaca) == 1.0 and epocas.coleccion_txt(p, petaca) == ""
    p.cfg["epoca_coleccion"] = True
    _a_new_calder(p)
    assert epocas.prima_coleccion(p, petaca) == 1.0               # en 1929 es una petaca cualquiera


def mochila_d(ident):
    from juego import mochila
    return mochila.CATALOGO[ident]


# ====================================================================== la gente y la guía
def test_la_gente_se_fija_en_el_arma_que_no_es_de_su_epoca(robot):
    p = _partida(robot, epoca_reacciones="a_menudo")
    _a_new_calder(p)
    p.j.armas["uzi"] = {"cargador": 20, "reserva": 40}
    p.j.arma = "uzi"
    p.j.estrellas = 0
    x, y = p.pos()
    from juego.entidades import Persona
    q = Persona("civil", x + 2, y, "Vecina")
    p.personas = [q]
    _oir(robot)
    vieja = random.random
    random.random = lambda: 0.0
    try:
        p._ep_t = 0.01
        epocas.actualizar(p, 1.0)
    finally:
        random.random = vieja
    assert _oir(robot)
    p.cfg["epoca_reacciones"] = "no"
    p._ep_t = 0.01
    epocas.actualizar(p, 1.0)
    assert not _oir(robot)


def test_la_guia_del_diario_se_dice_la_primera_vez(robot):
    p = _partida(robot)
    assert p.mapas["new_calder"].guia_llegada
    _oir(robot)
    _a_new_calder(p)
    assert "Remedios" in _oir(robot)
    _a_puerto_bravo(p)
    _oir(robot)
    _a_new_calder(p)
    assert "Remedios" not in _oir(robot)
    p.cfg["epoca_guia"] = "siempre"
    _a_puerto_bravo(p)
    _a_new_calder(p)
    assert "Remedios" in _oir(robot)
    p.cfg["epoca_guia"] = "no"
    _a_puerto_bravo(p)
    _a_new_calder(p)
    assert "Remedios" not in _oir(robot)


def test_en_1929_hay_un_cuarto_en_la_pension(robot):
    p = _partida(robot)
    l = p.lugares["nc_cuarto_ugarte"]
    assert l.mapa == "new_calder" and l.tipo == "casa"
    assert not p.lugar_abierto(l)
    p.completadas += ["m01", "nc00", "nc01"]
    assert p.lugar_abierto(l)


def test_el_editor_conoce_la_epoca():
    from editor import esquema
    for nombre in ("arma", "vehiculo", "objeto_valor", "banda"):
        assert any(c["k"] == "epoca" for c in esquema.ESQUEMAS[nombre]["campos"])
    assert any(c["k"] == "guia_llegada" for c in esquema.ESQUEMAS["mapa"]["campos"])
    assert any(s[0] == "epocas" for s in esquema.SECCIONES)
