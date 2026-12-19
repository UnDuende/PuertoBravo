"""Las plantas medicinales de la granja: se siembran en el huerto (huerto.py), se elaboran en el obrador (agroindustria.py)
y el remedio de hierbas cura al ganado sin el veterinario, con su periodo de retirada (ganaderia.py), que también deja el
veterinario y que se apaga en Opciones."""
from juego import agroindustria as A, huerto as H, ganaderia as G
from ayudas import partida, texto


class Azar:
    def __init__(self, v):
        self.v = v

    def random(self):
        return self.v

    def choice(self, seq):
        return list(seq)[0]


def _granja(robot):
    p = partida(robot, dinero=50000)
    p.lluvia = False
    p.j.mundo_vida.granja = True
    return p


def _vacas(p, n=3, enfermo=2):
    g = p.sis.ganaderia
    g.st().rebano = {"vaca": {"adultos": n, "crias": [], "gestantes": [], "salud": 90.0, "hambre": 0.0, "enfermo": enfermo}}
    return g


def test_las_plantas_medicinales_son_del_huerto_y_van_al_obrador():
    medicinales = [h for h in H.HORTALIZAS if h.get("grupo") == "medicinal"]
    assert {"manzanilla", "tomillo", "calendula", "lavanda"} <= {h["id"] for h in medicinales}
    for h in medicinales:
        assert h["siembra"] and 3 <= h["dias"] <= 12 and h["semilla"] > 0
    remedios = [r for r in A.RECETAS if r.get("remedio_ganado")]
    assert len(remedios) == 1 and remedios[0]["crudo"] == "medicinal"
    for r in A.RECETAS:
        if H.producto(r["crudo"]) and H.producto(r["crudo"])["grupo"] == "medicinal":
            assert r["comprar"] == 0, "lo de las plantas medicinales sale de tu huerto, no se compra"


def test_del_bancal_al_obrador(robot):
    p = _granja(robot)
    hu, ob = p.sis.huerto, p.sis.agroindustria
    p.dia = 1
    manz = H.hortaliza("manzanilla")
    hu.sembrar(0, manz)
    assert hu.bancales()[0]["cultivo"] == "manzanilla"
    hu.st.cosecha = {"manzanilla": 8}
    ob.st.obrador = 1
    r = A.receta("infusion_manzanilla")
    dinero = p.j.dinero
    ob.elaborar(r)
    assert hu.existencias("manzanilla") == 8 - r["kg"] and p.j.dinero == dinero - r["coste"]
    assert ob.st.proceso and ob.st.proceso[0]["receta"] == "infusion_manzanilla"          # se seca unos días antes de estar lista


def test_el_remedio_cura_al_enfermo_y_deja_la_retirada(robot):
    p = _granja(robot)
    g = _vacas(p)
    ob = p.sis.agroindustria
    ob.st.obrador = 1
    assert "Se preparan en el obrador" in g.remedio(Azar(0.0))
    ob.st.producto = {"remedio_ganado": 2, "infusion_manzanilla": 5}
    assert g.remedios() == 2
    t = g.remedio(Azar(0.0))
    assert "se les baja la fiebre" in t and "lleva medicamento" in t
    assert g.st().rebano["vaca"]["enfermo"] == 0 and ob.st.producto["remedio_ganado"] == 1
    assert g.retirada("vaca", 1) == G.dias_juego(G.AJ("retirada_remedio_carne_dias"))
    assert g.retirada("vaca", 1) <= G.dias_juego(G.AJ("retirada_carne_dias")), "la retirada de las hierbas es más corta que la del veterinario"
    assert "el matadero no los admite" in g.sacrificar("vaca") and g.adultos("vaca") == 3
    ob.vender(False)
    assert ob.st.producto == {"remedio_ganado": 1}, "el remedio para el ganado no se vende con lo demás"


def test_un_brote_no_se_cura_con_hierbas_y_el_remedio_puede_fallar(robot):
    p = _granja(robot)
    g = _vacas(p)
    p.sis.agroindustria.st.obrador = 1
    p.sis.agroindustria.st.producto = {"remedio_ganado": 3}
    g.st().brotes = {"vaca": {"id": "x", "dias": 3, "enfermos": 1}}
    assert "veterinario" in g.remedio(Azar(0.0)) and g.remedios() == 3
    g.st().brotes = {}
    assert "no les hace efecto" in g.remedio(Azar(0.99))
    assert g.st().rebano["vaca"]["enfermo"] == 2 and g.remedios() == 2 and not g.retirada("vaca", 1)


def test_el_veterinario_tambien_deja_retirada_y_la_opcion_la_quita(robot):
    p = _granja(robot)
    g = _vacas(p)
    t = g.curar()
    assert "lleva medicamento" in t and g.retirada("vaca", 1) == G.dias_juego(G.AJ("retirada_carne_dias"))
    opciones = [texto(o) for o in g.menu().opciones]
    assert any("con medicamento" in x for x in opciones)
    robot.app.cerrar(robot.app.pila[-1])
    p.cfg["retirada_veterinaria"] = False
    assert g.retirada("vaca", 1) == 0
    _vacas(p)
    g.st().retirada = {}
    assert "medicamento" not in g.curar() and not g.st().retirada


def test_en_retirada_lo_que_dan_se_tira(robot):
    p = _granja(robot)
    g = _vacas(p, enfermo=0)
    g.st().pienso = 1000
    g.st().retirada = {"vaca": [p.dia + 3, p.dia + 3]}
    g._dia_especie(G.especie("vaca"), 1.0, p.dia, Azar(0.99))
    assert float(g.st().productos.get("vaca", 0) or 0) == 0
    g.st().retirada = {}
    g._dia_especie(G.especie("vaca"), 1.0, p.dia, Azar(0.99))
    assert float(g.st().productos.get("vaca", 0) or 0) > 0
