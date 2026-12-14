"""1.8.5, foro, mensaje 1013: las sedes de tu banda en el mapa, varias y con sus plazas sumadas, la caja con su libro,
las fiestas y los cumpleaños, los asaltos y las bases fijas de las bandas rivales (sedes_banda.py)."""
from juego import banda_propia as BP
from juego import sedes_banda
from juego.menus import Menu


def _banda(p):
    p.j.territorios = [b["id"] for b in p.mundo.barrios[:2]]
    p.j.banda, p.j.banda_nombre = 3, "Los Nuestros"
    p.j.reputacion = 90
    p.j.banda_gente = [{"id": k + 1, "n": n, "g": "h", "punteria": 5, "conduccion": 5, "nervios": 5, "lealtad": 50, "exp": 0, "rango": "soldado"}
                       for k, n in enumerate(["Marcos", "Rafa", "Tomás"])]
    p.j.dinero = 500000
    return p


def _comprar(p, tipo="piso_franco"):
    s = next(x for x in BP.SEDES if x["id"] == tipo)
    ok, texto = p.bp_comprar_sede(s)
    assert ok, texto
    return texto


def test_cada_sede_es_un_lugar_del_mapa_y_se_suman(robot):
    p = _banda(robot.nueva_partida())
    if not p.bp_activa():
        return
    antes = BP.cupo(p.j)
    assert "GPS" in _comprar(p)
    _comprar(p, "piso_franco")
    assert len(p.j.sedes.lista) == 2
    assert BP.cupo(p.j) >= min(BP.tope(), antes + 8)
    p.sis.sedes.colocar(forzar=True)
    sedes = [l for l in p.lugares.values() if l.tipo == "sede_banda"]
    assert len(sedes) == 2 and all(l.nombre.endswith("Los Nuestros") for l in sedes)
    assert p.bp_mantenimiento() == 2 * int(next(x for x in BP.SEDES if x["id"] == "piso_franco")["mantenimiento"])


def test_dentro_de_la_sede_caja_libro_fiesta_y_cumpleanos(robot):
    p = _banda(robot.nueva_partida())
    if not p.bp_activa():
        return
    _comprar(p)
    p.sis.sedes.colocar(forzar=True)
    l = next(l for l in p.lugares.values() if l.tipo == "sede_banda")
    f = p.banda_fichas()[0]
    p.dia = p.sis.sedes.cumple_de(f)                              # hoy es su cumpleaños
    p.sis.sedes.menu_lugar(p, l)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu)
    textos = [o.texto for o in m.opciones]
    assert any(t.startswith("Pasar lista") for t in textos) and any("Celebrar el cumpleaños de Marcos" in t for t in textos)
    leal = f["lealtad"]
    next(o for o in m.opciones if "Celebrar el cumpleaños de Marcos" in o.texto).accion()
    assert f["lealtad"] > leal
    next(o for o in m.opciones if str(o.texto).startswith("Lo que traen los que venden")).accion()
    assert p.j.sedes.droga_caja
    caja = p.bp()["caja"]
    assert p.sis.sedes.cobro_venta(300) and p.bp()["caja"] == caja + 300 and p.j.sedes.libro


def test_un_asalto_cuando_no_estas_se_lleva_parte_de_la_caja_si_la_puerta_no_aguanta(robot):
    p = _banda(robot.nueva_partida())
    if not p.bp_activa():
        return
    _comprar(p)
    x = p.j.sedes.lista[0]
    x["resistencia"] = 0
    p.bp()["caja"] = 1000
    p.sis.arsenal.meter("pistola", 10)
    p.j.x, p.j.y = p.j.x + 5000, p.j.y                           # lejos
    sedes_banda.AJ.n["asalto_fuerza"] = 1000
    try:
        p.sis.sedes._resolver_asalto({"uid": x["uid"], "rival": "Los Tiburones"})
    finally:
        sedes_banda.AJ.n["asalto_fuerza"] = sedes_banda.AJ._n["asalto_fuerza"]
    assert p.bp()["caja"] < 1000 and p.j.arsenal.armas.get("pistola", 0) < 10


def test_cada_banda_rival_tiene_su_base_y_el_golpe_va_alli(robot):
    p = _banda(robot.nueva_partida())
    if not p.bp_activa() or p.mundo.tipo != "ciudad":
        return
    p.cfg["guerra_calle"] = True                                  # cada barrio, de una banda: cada una tiene su base donde manda
    p.sis.sedes.colocar(forzar=True)
    bases = [l for l in p.lugares.values() if l.tipo == "base_rival"]
    assert bases and all(p.banda_de_barrio(p.mundo.barrio(l.x, l.y)) == l.d["banda"] for l in bases)
    banda = bases[0].d["banda"]
    assert p.sis.sedes.base_de(banda) is bases[0]


def test_como_antes_la_sede_es_un_nombre(robot):
    p = _banda(robot.nueva_partida())
    if not p.bp_activa():
        return
    p.cfg["sedes_mapa"] = "antes"
    _comprar(p, "trastienda")
    assert p.bp()["sede"] == "trastienda" and not p.j.sedes.lista


# ---------------------------------------------------------------------- la seguridad contratada y los almacenes
def test_la_seguridad_contratada_baja_los_robos_y_cobra_su_cuota(robot):
    from juego import seguridad_privada as S
    p = robot.nueva_partida()
    casa = next(l for l in p.lugares.values() if l.tipo == "casa" and l.id in p.j.propiedades) if any(
        l.tipo == "casa" and l.id in p.j.propiedades for l in p.lugares.values()) else None
    if casa is None:
        casa = next(l for l in p.lugares.values() if l.tipo == "casa")
        p.j.propiedades.append(casa.id)
    p.j.dinero = 10000
    assert p.sis.seguridad.opciones_lugar(casa)
    p.sis.seguridad.menu(casa)
    m = robot.app.pila[-1]
    next(o for o in m.opciones if str(o.texto).startswith("Un guardia de noche")).accion()
    assert p.sis.seguridad.reduce_robo(casa.id) == S.nivel("guardia")["robo_pct"] / 100
    dinero = p.j.dinero
    p.sis.seguridad._al_dia(p.dia + 1)
    assert p.j.dinero == dinero - S.nivel("guardia")["cuota"]


def test_el_almacen_se_amplia(robot):
    from juego import seguridad_privada as S
    p = robot.nueva_partida()
    p.j.dinero = 100000
    op = p.sis.seguridad.opcion_ampliar("almacen", 60, __import__("juego.menus", fromlist=["x"]).Opcion)[0]
    op.accion()
    assert p.sis.seguridad.tope("almacen", 60) == 60 + S.AJ.entero("ampliar_paso")


def test_las_armas_van_del_armario_al_armero_y_vuelven(robot):
    from juego.menus import Opcion
    p = robot.nueva_partida()
    casa = next(l for l in p.lugares.values() if l.tipo == "casa")
    p.almacen(casa.id)["armas"]["escopeta"] = {"cargador": 2, "reserva": 10}
    ops = p.sis.arsenal.opciones_armario(casa.id, Opcion)
    next(o for o in ops if o.texto.startswith("Llevar")).accion()
    assert p.j.arsenal.armas["escopeta"] == 1 and "escopeta" not in p.almacen(casa.id)["armas"]
    ops = p.sis.arsenal.opciones_armario(casa.id, Opcion)
    next(o for o in ops if o.texto.startswith("Traer")).accion()
    assert "escopeta" in p.almacen(casa.id)["armas"] and not p.j.arsenal.armas.get("escopeta")


def test_un_negocio_tuyo_puede_ser_sede_y_la_policia_la_registra(robot):
    p = _banda(robot.nueva_partida())
    l = next(x for x in p.lugares.values() if x.tipo == "negocio")
    p.j.propiedades.append(l.id)
    ops = p.sis.sedes.opciones_lugar(l)
    assert ops and ops[0].texto.startswith("Hacer de este sitio una sede")
    antes = BP.cupo(p.j)
    ops[0].accion()
    assert p.sis.sedes.sede_de_lugar(l) is not None and BP.cupo(p.j) >= min(BP.tope(), antes)
    assert p.sis.sedes.opciones_lugar(l)[0].texto.startswith("La sede de tu banda")
    p.sis.arsenal.meter("pistola", 10)
    sedes_banda.AJ.n["registro_pct"] = 100
    try:
        p.sis.sedes._registro_policia(p.dia)
    finally:
        sedes_banda.AJ.n["registro_pct"] = sedes_banda.AJ._n["registro_pct"]
    assert p.j.arsenal.armas.get("pistola", 0) < 10
    p.j.propiedades.remove(l.id)
    p.sis.sedes._al_dia(p.dia + 1)
    assert p.sis.sedes.sede_de_lugar(l) is None
