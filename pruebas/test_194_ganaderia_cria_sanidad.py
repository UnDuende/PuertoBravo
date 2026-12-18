"""La ganadería, segunda parte (ganaderia.py): partos por especie, estaciones, calidad de la producción,
despojos del sacrificio, brotes con contagio, cuarentena, vacuna y guardado de los campos nuevos."""
from juego import ganaderia as G, mundo
from juego.entidades import Jugador


class _Azar:
    """Un azar de prueba: devuelve lo que se le diga, en orden, y repite el último."""
    def __init__(self, valores):
        self.valores = list(valores)
        self.i = 0

    def random(self):
        v = self.valores[min(self.i, len(self.valores) - 1)] if self.valores else 0.99
        self.i += 1
        return v

    def choice(self, seq):
        return seq[0]

    def uniform(self, a, b):
        return a


def _partida(robot, dinero=5000):
    p = robot.nueva_partida()
    for k, v in dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada").items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    p.j.dinero = dinero
    p.sis.mundo_vida.st().granja = True
    return p


def _rebano(adultos, salud=100.0, hambre=0.0):
    return {"adultos": adultos, "crias": [], "salud": salud, "hambre": hambre, "enfermo": 0}


def test_datos_de_cria_y_enfermedades():
    d = mundo.cargar_datos(con_mods=False)
    G.configurar(d)
    assert G.especie("vaca")["crias_parto"] == 1 and G.especie("vaca")["cria_min"] == 2
    assert G.especie("cerdo")["crias_parto"] == 7
    assert G.especie("gallina")["cria_pct"] == 12
    assert G.especie("oveja")["producto_temporada"] == ["primavera"]
    assert G.enfermedad("fiebre_aftosa")["especies"] == ["vaca", "oveja", "cabra", "cerdo"]
    assert G.enfermedad("coriza")["dias"] == 4


def test_parto_por_especie_y_capacidad(robot):
    p = _partida(robot)
    g = p.sis.ganaderia
    g.st().rebano["cerdo"] = _rebano(2)
    g.st().pienso = 200
    g.st().vacuna = {"cerdo": 10}          # sin brotes: la prueba va del parto
    g._al_dia(dia=30, azar=_Azar([0.99, 0.01]))
    assert len(g.st().rebano["cerdo"]["crias"]) == 7     # la camada del cerdo
    assert g.st().rebano["cerdo"]["crias"][0] == G.AJ.entero("dias_cria")

    # Con la granja llena, la camada no cabe y se vende a la cooperativa.
    g.st().rebano = {"cerdo": _rebano(G.AJ.entero("capacidad"))}
    g.st().pienso = 1000
    g.st().vacuna = {"cerdo": 10}
    g.st().ultimo = -1
    dinero = p.j.dinero
    g._al_dia(dia=31, azar=_Azar([0.99, 0.01]))
    assert not g.st().rebano["cerdo"]["crias"]
    assert g.total_animales() == G.AJ.entero("capacidad")
    assert p.j.dinero > dinero            # la cooperativa paga por las crías sin sitio


def test_lana_solo_en_primavera(robot, monkeypatch):
    p = _partida(robot)
    g = p.sis.ganaderia
    g.st().rebano["oveja"] = _rebano(2)
    g.st().pienso = 100
    monkeypatch.setattr(G.TM, "estacion", lambda p: ("invierno", 1, 28))
    g._al_dia(dia=7, azar=_Azar([0.99]))
    assert g.st().productos.get("oveja", 0) == 0
    monkeypatch.setattr(G.TM, "estacion", lambda p: ("primavera", 1, 28))
    g.st().ultimo = -1
    g._al_dia(dia=7, azar=_Azar([0.99]))
    assert g.st().productos["oveja"] > 0


def test_calidad_y_precio_de_la_produccion(robot):
    p = _partida(robot)
    g = p.sis.ganaderia
    g.st().rebano["vaca"] = _rebano(2)
    g.st().pienso = 100
    g._al_dia(dia=40, azar=_Azar([0.99]))
    assert g.st().productos["vaca"] > 0
    assert g.st().calidad["vaca"]["excelente"] > 0
    con_calidad = g.valor_productos()
    g.st().calidad = {}
    sin_calidad = g.valor_productos()
    assert con_calidad > sin_calidad      # lo excelente se paga mejor
    assert abs(con_calidad - sin_calidad - g.st().productos["vaca"] * G.AJ("calidad_excelente") / 100.0
               * g.precio_hoy(float(G.especie("vaca")["producto_precio"]), "prod_vaca")) < 0.05


def test_despojos_del_sacrificio(robot):
    p = _partida(robot)
    g = p.sis.ganaderia
    g.st().rebano["vaca"] = _rebano(1)
    assert "kilos" in g.sacrificar("vaca")
    assert g.st().despojos["vaca"] > 0
    assert g.valor_despojos() > 0
    dinero = p.j.dinero
    assert "despojos" in g.vender_despojos().lower()
    assert p.j.dinero > dinero and not g.st().despojos


def test_brote_contagio_cuarentena_y_vacuna(robot, monkeypatch):
    p = _partida(robot)
    g = p.sis.ganaderia
    g.st().rebano["gallina"] = _rebano(6)
    g.st().pienso = 100
    monkeypatch.setattr(g, "_brote_nuevo", lambda ident, dia: None)
    g.st().brotes = {"gallina": {"id": "coriza", "dias": 2, "enfermos": 1}}
    g._al_dia(dia=50, azar=_Azar([0.99]))
    assert g.st().brotes["gallina"]["dias"] == 1
    assert g.st().productos["gallina"] < 6 * 0.85        # enfermas producen menos

    # La cuarentena bloquea los brotes nuevos.
    g.st().cuarentena = True
    g.st().brotes = {}
    g.st().ultimo = -1
    llamadas = []
    monkeypatch.setattr(g, "_brote_nuevo", lambda ident, dia: llamadas.append(ident) or
                        {"id": "coriza", "nombre": "coriza infecciosa", "prod": 0.4, "dias": 3,
                         "muerte": 0, "contagio": 0})
    g._al_dia(dia=51, azar=_Azar([0.99]))
    assert not llamadas and not g.st().brotes

    # La vacuna también, hasta que se acaban sus días.
    g.st().cuarentena = False
    g.st().vacuna = {"gallina": 2}
    g.st().ultimo = -1
    g._al_dia(dia=52, azar=_Azar([0.99]))
    assert not llamadas and g.st().vacuna.get("gallina") == 1
    g.st().ultimo = -1
    g._al_dia(dia=53, azar=_Azar([0.99]))
    assert llamadas and g.st().brotes["gallina"]["id"] == "coriza"


def test_guardado_de_los_campos_nuevos(robot):
    p = _partida(robot)
    g = p.sis.ganaderia
    g.st().brotes = {"vaca": {"id": "mastitis", "dias": 2, "enfermos": 1}}
    g.st().vacuna = {"oveja": 7}
    g.st().calidad = {"vaca": {"excelente": 3.5}}
    g.st().despojos = {"vaca": 12.0}
    g.st().cuarentena = True
    otro = Jugador()
    otro.de_dict(p.j.a_dict())
    assert otro.ganaderia.brotes["vaca"]["id"] == "mastitis"
    assert otro.ganaderia.vacuna["oveja"] == 7
    assert otro.ganaderia.calidad["vaca"]["excelente"] == 3.5
    assert otro.ganaderia.despojos["vaca"] == 12.0
    assert otro.ganaderia.cuarentena is True