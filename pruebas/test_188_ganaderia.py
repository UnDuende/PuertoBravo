"""La ganadería de la granja (ganaderia.py): pienso, producción diaria, cría, enfermedad, veterinario, sacrificio,
ventas, límite de capacidad, opción apagada, granja requerida y guardado."""
import random

from juego import ganaderia as G, mundo
from juego.entidades import Jugador
from juego.menus import Menu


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


def _partida(robot, granja=True, dinero=5000):
    p = robot.nueva_partida()
    for k, v in dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada").items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    p.j.dinero = dinero
    p.sis.mundo_vida.st().granja = granja
    return p


def test_datos_y_ajustes_de_ganaderia():
    d = mundo.cargar_datos(con_mods=False)
    G.configurar(d)
    ids = [e["id"] for e in G.ESPECIES]
    assert ids == ["vaca", "oveja", "cabra", "cerdo", "gallina"]
    vaca = G.especie("vaca")
    assert vaca["precio"] == 900 and vaca["producto"] == "leche"
    assert G.especie("cerdo")["producto"] == ""
    assert G.AJ.entero("capacidad") > 0 and G.AJ.entero("raciones_saco") > 0


def test_dia_a_dia_compra_produccion_y_ventas(robot):
    p = _partida(robot)
    g = p.sis.ganaderia
    assert g.tiene_granja() and g.si()
    dinero0 = p.j.dinero
    assert "vaca" in g.comprar_animal("vaca")
    assert "gallinas" in g.comprar_animal("gallina", 5)
    assert p.j.dinero == dinero0 - 900 - 5 * 18
    assert g.total_animales() == 6
    assert "raciones" in g.comprar_pienso(2)
    assert g.st().pienso == G.AJ.entero("raciones_saco") * 2

    p.dia = 5
    azar = _Azar([0.99])
    g._al_dia(dia=5, azar=azar)
    hambre_pienso = G.AJ.entero("raciones_saco") * 2 - (12 + 5 * 0.5)
    assert abs(g.st().pienso - hambre_pienso) < 0.01
    assert g.st().productos["vaca"] > 0
    assert g.st().productos["gallina"] > 0
    assert g.st().estiercol >= 4
    # El mismo día no vuelve a comer ni a producir dos veces.
    antes = dict(g.st().productos)
    g._al_dia(dia=5, azar=azar)
    assert g.st().productos == antes

    # Los productos se venden y el almacén queda vacío.
    dinero = p.j.dinero
    texto = g.vender_productos()
    assert "compra" in texto.lower()
    assert p.j.dinero > dinero and g.st().productos.get("vaca", 0) == 0 and g.st().productos.get("gallina", 0) == 0

    # Sacrificar y vender la carne.
    assert "kilos" in g.sacrificar("vaca")
    assert g.st().rebano.get("vaca", {}).get("adultos", 0) == 0 and g.st().carne["vaca"] > 0
    dinero = p.j.dinero
    assert g.vender_carne()
    assert p.j.dinero > dinero and not g.st().carne

    # El estiércol se vende por sacos y el resto se queda.
    g.st().estiercol = G.AJ.entero("estiercol_saco") + 3
    dinero = p.j.dinero
    assert "saco" in g.vender_estiercol()
    assert p.j.dinero == dinero + G.AJ.entero("estiercol_precio")
    assert g.st().estiercol == 3


def test_cria_enfermedad_veterinario_y_capacidad(robot):
    p = _partida(robot, dinero=5000)
    g = p.sis.ganaderia
    g.st().rebano["vaca"] = {"adultos": 2, "crias": [], "salud": 100.0, "hambre": 0.0, "enfermo": 0}
    g.st().pienso = 100
    # Enfermedad: primer azar 0.01 (< 3) enferma; segundo azar 0.99 evita más.
    g._al_dia(dia=10, azar=_Azar([0.01, 0.99, 0.99, 0.99]))
    assert g.st().rebano["vaca"]["enfermo"] >= 1
    assert g.st().rebano["vaca"]["salud"] < 100
    dinero = p.j.dinero
    assert "veterinario" in g.curar()
    assert p.j.dinero == dinero - G.AJ.entero("vet_precio")
    assert g.st().rebano["vaca"]["enfermo"] == 0
    assert g.curar() == "Todos los animales están sanos."

    # Cría: dos adultos sanos y azar bajo; luego la cría crece con los días.
    g.st().rebano["vaca"] = {"adultos": 2, "crias": [], "salud": 100.0, "hambre": 0.0, "enfermo": 0}
    g.st().pienso = 100
    g.st().ultimo = -1
    g._al_dia(dia=11, azar=_Azar([0.99, 0.01, 0.99, 0.99]))
    assert len(g.st().rebano["vaca"]["crias"]) == 1
    dias = g.st().rebano["vaca"]["crias"][0]
    for d in range(12, 12 + dias):
        g._al_dia(dia=d, azar=_Azar([0.99]))
    assert g.st().rebano["vaca"]["adultos"] >= 3

    # Límite de capacidad: no se compra si no cabe.
    g.st().rebano = {"vaca": {"adultos": G.AJ.entero("capacidad"), "crias": [], "salud": 100.0, "hambre": 0.0, "enfermo": 0}}
    dinero = p.j.dinero
    assert "No cabe" in g.comprar_animal("gallina")
    assert p.j.dinero == dinero


def test_hambre_guardado_y_opcion(robot):
    p = _partida(robot, dinero=5000)
    g = p.sis.ganaderia
    g.comprar_animal("oveja")
    g.st().pienso = 0
    g.st().rebano["oveja"]["salud"] = 90.0
    g._al_dia(dia=20, azar=_Azar([0.99]))
    assert g.st().rebano["oveja"]["hambre"] == G.AJ("hambre_dia")
    assert g.st().rebano["oveja"]["salud"] < 90.0
    assert g.st().productos.get("oveja", 0) == 0     # porque aún no toca a los 7 días

    d = p.j.a_dict()
    otro = Jugador()
    otro.de_dict(d)
    assert otro.ganaderia.rebano["oveja"]["hambre"] == G.AJ("hambre_dia")
    assert otro.ganaderia.pienso == 0

    # Sin granja no se compra nada; con la opción apagada desaparece el menú.
    p.sis.mundo_vida.st().granja = False
    assert "granja" in p.sis.ganaderia.comprar_animal("vaca").lower()
    p.cfg["ganaderia"] = False
    assert not p.sis.ganaderia.si()
    assert p.sis.ganaderia.opciones_movil(lambda *a, **k: a) == []


def test_abono_de_la_granja_para_la_parcela(robot):
    from juego import trabajos_mundo as TM
    p = _partida(robot, dinero=5000)
    p.dia = 15
    campo = next(c for c in TM.CAMPOS if c["id"] == "villaseca")
    assert p.parcela_alquilar(campo)
    tomate = next(c for c in TM.CULTIVOS if c["id"] == "tomate")
    p.parcela_sembrar(tomate)
    g = p.sis.ganaderia
    g.st().estiercol = TM.AJ.entero("parcela_abono_estiercol") - 1
    assert not g.parcela_abonable()
    assert "estiércol" in g.abonar_parcela().lower()
    g.st().estiercol = TM.AJ.entero("parcela_abono_estiercol")
    assert g.parcela_abonable()
    antes = p.parcela().get("abono", 0)
    assert "Abono 1" in g.abonar_parcela()
    assert p.parcela()["abono"] == antes + 1
    assert g.st().estiercol == 0
    base = int(float(tomate.get("kg", 100)) * 100.0 / 100.0)
    esperado = int(round(base * (1.0 + TM.AJ("parcela_abono_rendimiento") * p.parcela()["abono"] / 100.0)))
    p.dia += int(float(tomate.get("dias", 7)))
    p.parcela_cosechar()
    assert p.parcela()["kg"] == esperado
    assert p.parcela().get("abono", 0) == 0


def test_menu_de_ganaderia(robot):
    p = _partida(robot)
    g = p.sis.ganaderia
    g.comprar_animal("gallina", 2)
    m = g.menu()
    textos = [o.texto for o in m.opciones]
    assert any("Capacidad de la granja" in str(t) for t in textos)
    assert any("Comprar animales" in str(t) for t in textos)
    assert any("Comprar un saco de pienso" in str(t) for t in textos)
    # Se abre el submenú de compra y cada especie tiene su entrada.
    op = next(o for o in m.opciones if str(o.texto) == "Comprar animales")
    op.accion()
    sm = robot.app.pila[-1]
    assert isinstance(sm, Menu)
    assert any("gallinas" in str(o.texto) for o in sm.opciones)
    robot.app.cerrar(sm)
    robot.app.cerrar(m)