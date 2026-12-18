"""El bosque (1.8.8): parcela forestal, plantar, crecer, talar, vender troncos, aserrar tablones e incendios."""
from juego import bosque
from juego import contenido
from editor import esquema


class _Azar:
    """Un azar de mentira: devuelve siempre lo mismo, para que el incendio salga o no salga a voluntad."""

    def __init__(self, valor=0.99):
        self.valor = valor

    def random(self):
        return self.valor

    def uniform(self, a, b):
        return (a + b) / 2.0

    def choice(self, seq):
        return seq[0]

    def randint(self, a, b):
        return a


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


def test_del_planton_a_los_tablones_y_la_venta(robot, monkeypatch):
    p = _partida(robot)
    b = p.sis.bosque
    p.j.dinero = 20000
    assert b.si()
    assert "parcela forestal" in b.comprar_parcela()
    assert p.j.dinero == 20000 - bosque.AJ.entero("precio_parcela")
    assert b.tiene_parcela()
    # Plantar dos chopos (18 días) y dejar que crezcan día a día.
    assert "Plantas 2" in b.plantar("chopo", 2)
    assert b.total_arboles() == 2 and p.j.dinero == 20000 - bosque.AJ.entero("precio_parcela") - 10
    for dia in range(2, 2 + 18):
        p.dia = dia
        b._al_dia(dia=dia, azar=_Azar(0.99))
    assert b.total_arboles() == 2
    assert (p.j.bosque.rodales["chopo"]["adultos"]) == 2
    # Talar y vender los troncos.
    assert "Talas 2" in b.talar("chopo", 2)
    assert p.j.bosque.troncos["chopo"] == 18.0
    auditado = []
    monkeypatch.setattr(contenido, "ingreso", lambda jug, fuente, n: auditado.append((jug, fuente, n)))
    dinero = p.j.dinero
    assert "Vendes 18 kilos de troncos" in b.vender_troncos()
    assert p.j.dinero > dinero and auditado and auditado[-1][1] == "vida" and auditado[-1][2] == p.j.dinero - dinero
    # Plantar, crecer, talar y aserrar para vender tablones más caros.
    b.plantar("pino", 3)
    for dia in range(30, 30 + 30):
        p.dia = dia
        b._al_dia(dia=dia, azar=_Azar(0.99))
    b.talar("pino", 3)
    assert p.j.bosque.troncos["pino"] == 42.0
    dinero = p.j.dinero
    assert "tablones" in b.aserrar()
    assert p.j.bosque.troncos == {} and p.j.bosque.tablones["pino"] == 35.7
    assert p.j.dinero == dinero - bosque.AJ.entero("aserrado_precio")
    dinero = p.j.dinero
    assert "Vendes 35.7 kilos de tablones" in b.vender_tablones()
    assert p.j.dinero > dinero and auditado[-1][1] == "vida"


def test_incendio_quema_parte_del_bosque_y_avisa(robot):
    p = _partida(robot)
    b = p.sis.bosque
    p.j.dinero = 50000
    b.comprar_parcela()
    b.plantar("roble", 10)
    b._al_dia(dia=1, azar=_Azar(0.99))        # sin incendio: no pierde nada
    assert b.total_arboles() == 10
    p.j.bosque.rodales["roble"] = {"adultos": 10, "jovenes": []}
    b._al_dia(dia=2, azar=_Azar(0.0))
    assert b.total_arboles() < 10
    assert p.j.bosque.aviso.get("incendio") == 2


def test_el_editor_y_los_ajustes_traen_el_bosque():
    assert "ajuste_bosque" in esquema.ESQUEMAS and "especie_bosque" in esquema.ESQUEMAS
    assert any(s[0] == "especies_bosque" for s in esquema.SECCIONES)
    assert [e["id"] for e in bosque.ESPECIES] == ["pino", "roble", "eucalipto", "chopo"]
    vistos = {}

    def si_no(k, titulo, ayuda=""):
        vistos[k] = (titulo, ayuda)
        return k
    assert bosque.opciones(si_no) == ["bosque"] and "bosque" in vistos