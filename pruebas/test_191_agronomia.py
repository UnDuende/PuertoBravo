"""El silo de grano y los pedidos mayoristas (1.8.8): clasificación por calidad, almacenamiento y contratos."""
from juego import agronomia, contenido, mundo as M, trabajos_mundo as TM
from juego.entidades import Jugador
from editor import esquema


def _partida(robot):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    p.cfg["patrullas_calle"] = False
    p.cfg["ambulancias"] = False
    p.cfg["charla_peatones"] = "nada"
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    p.lluvia = False
    return p


def _campo():
    return next(c for c in TM.CAMPOS if c["id"] == "villaseca")


def test_clasificar_guardar_y_vender_por_calidad(robot, monkeypatch):
    p = _partida(robot)
    p.dia = 15
    p.j.dinero = 1000
    p.parcela_alquilar(_campo())
    b = p.sis.agronomia
    assert b.si()
    assert b.calificar(70) == "normal" and b.calificar(90) == "buena" and b.calificar(110) == "excelente"
    pa = p.parcela()
    pa.update(kg=120, kg_nombre="trigo", kg_precio=0.45, salud=110.0)
    assert "Guardas 120 kilos de trigo (excelente)" in b.guardar_cosecha()
    assert pa["kg"] == 0 and b.lotes() == [("trigo", "excelente", 120.0)]
    assert b.total_silo() == 120.0
    auditado = []
    monkeypatch.setattr(contenido, "ingreso", lambda jug, fuente, n: auditado.append((jug, fuente, n)))
    dinero = p.j.dinero
    assert "Vendes 120 kilos de trigo (excelente) del silo" in b.vender_lote("trigo", "excelente")
    assert p.j.dinero > dinero and auditado and auditado[-1][1] == "negocios" and auditado[-1][2] == p.j.dinero - dinero
    assert b.total_silo() == 0 and "No queda nada" in b.vender_lote("trigo", "excelente")


def test_la_calidad_sale_de_la_salud_con_la_que_se_cosecha(robot):
    p = _partida(robot)
    p.dia = 15
    p.j.dinero = 1000
    p.parcela_alquilar(_campo())
    b = p.sis.agronomia
    c = next(c for c in TM.CULTIVOS if c["id"] == "tomate")
    p.parcela_sembrar(c)
    pa = p.parcela()
    pa.update(cultivo=None, kg=30)
    pa["kg_nombre"] = c["nombre"]
    pa["kg_precio"] = c["precio_kg"]
    pa["salud"] = 88.0
    b.guardar_cosecha()                                     # sin cultivo en pie: manda la salud de la última cosecha
    assert pa["kg"] == 0 and b.lotes()[0][:2] == ("tomate", "buena")
    # Si se siembra antes de guardar, se conserva la salud de la cosecha anterior.
    pa.update(kg=40, kg_nombre=c["nombre"], kg_precio=c["precio_kg"], salud=110.0)
    p.parcela_sembrar(c)
    assert pa["kg_salud"] == 110.0
    assert "excelente" in b.guardar_cosecha()


def test_silo_capacidad_y_guardado_parcial(robot):
    p = _partida(robot)
    b = p.sis.agronomia
    cap = agronomia.AJ.entero("capacidad_silo")
    p.j.dinero = 1000
    p.dia = 15
    p.parcela_alquilar(_campo())
    pa = p.parcela()
    pa.update(kg=cap + 50, kg_nombre="trigo", kg_precio=0.45, salud=80.0)
    assert "solo admite %d kilos más" % cap in b.guardar_cosecha()
    assert pa["kg"] == 50 and b.total_silo() == cap
    assert "lleno" in b.guardar_cosecha()
    pa["kg"] = 0
    assert "No tienes cosecha" in b.guardar_cosecha()
    # Cambiar de cultivo no vende el lote del silo.
    pa.update(kg=10, kg_nombre="tomates", kg_precio=1.4, salud=80.0, cultivo=None)
    p.parcela_sembrar(next(c for c in TM.CULTIVOS if c["id"] == "tomate"))
    assert b.total_silo() == cap and pa["kg"] == 10


def test_pedidos_mayoristas_entrega_y_caducidad(robot, monkeypatch):
    p = _partida(robot)
    p.dia = 15
    b = p.sis.agronomia
    pedidos = b.pedidos_hoy()
    assert len(pedidos) == agronomia.AJ.entero("pedidos_dia")
    assert all(x["cultivo"] and x["calidad"] in agronomia.CALIDADES and x["kg"] > 0 and x["total"] > 0 for x in pedidos)
    assert b.pedidos_hoy() == pedidos
    item = pedidos[0]
    dinero = p.j.dinero
    assert "No tienes en el silo" in b.entregar_pedido(item["id"])
    assert p.j.dinero == dinero and len(b.pedidos_hoy()) == len(pedidos)
    b.st().silo[item["cultivo"]] = {item["calidad"]: item["kg"] + 10.0}
    auditado = []
    monkeypatch.setattr(contenido, "ingreso", lambda jug, fuente, n: auditado.append((jug, fuente, n)))
    assert "Entregas el pedido mayorista" in b.entregar_pedido(item["id"])
    assert p.j.dinero == dinero + item["total"]
    assert auditado and auditado[-1][1] == "negocios" and auditado[-1][2] == item["total"]
    assert b.st().silo[item["cultivo"]][item["calidad"]] == 10.0
    assert item not in b.pedidos_hoy() and len(b.pedidos_hoy()) == len(pedidos) - 1
    # Al día siguiente caducan los viejos pedidos y se publican otros.
    p.dia += 1
    nuevos = b.pedidos_hoy()
    assert nuevos is not pedidos and all(x["id"] != item["id"] or p.dia == 15 for x in nuevos)


def test_guardado_y_persistencia_del_silo(robot):
    p = _partida(robot)
    p.dia = 15
    b = p.sis.agronomia
    b.st().silo["trigo"] = {"normal": 25.0}
    j = Jugador()
    j.de_dict(p.j.a_dict())
    assert j.agronomia.silo == {"trigo": {"normal": 25.0}}
    p.cfg["agronomia"] = False
    assert not b.si() and b.opciones_parcela() == []


def test_el_editor_los_ajustes_y_la_paridad_en_linea():
    assert "ajuste_agronomia" in esquema.ESQUEMAS and any(s[0] == "agronomia" for s in esquema.SECCIONES)
    campos = {c["k"] for c in esquema.ESQUEMAS["ajuste_agronomia"]["campos"]}
    assert set(agronomia.AJ._n) | set(agronomia.AJ._l) <= campos
    vistos = {}

    def si_no(k, titulo, ayuda=""):
        vistos[k] = (titulo, ayuda)
        return k
    assert agronomia.opciones(si_no) == ["agronomia"] and "agronomia" in vistos
    assert contenido.SISTEMAS["agronomia"] == "negocios"
    d = M.cargar_datos(con_mods=False, traducir=False)
    assert "agronomia" in M.SECCIONES_EVOLUCION and d["agronomia"]
    serie = d["agronomia"][0]
    assert set(agronomia.AJ._n) | set(agronomia.AJ._l) <= set(serie)