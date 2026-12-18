"""El ahumadero y las conservas (1.8.8): procesar pescado, respetar veda y auditar la venta directa."""
from juego import conservera
from juego import contenido
from juego import menus_lugares
from editor import esquema


def _partida(robot):
    p = robot.nueva_partida()
    p.cfg["sucesos"] = False
    p.cfg["patrullas_calle"] = False
    p.cfg["ambulancias"] = False
    p.cfg["charla_peatones"] = "nada"
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    p.lluvia = False
    return p


def test_procesar_pesca_fresca_respeta_veda_y_multiplica_valor(robot):
    p = _partida(robot)
    c = p.sis.conservera
    assert c.si()
    p.j.dinero = 1000
    ya = {"nombre": "conserva de sardina", "valor": 9, "conservera": "conserva", "base": "una sardina"}
    p.j.pescado = [
        {"nombre": "una dorada", "valor": 22},
        {"nombre": "una lubina", "valor": 32},
        {"nombre": "un pulpo", "valor": 38, "veda": True},
        ya,
    ]
    assert c.piezas_crudas() == 2
    t = c.procesar("ahumado")
    assert "Procesas 2 piezas" in t and "ahumado" in t
    # Cuesta el 20 % de 54 = 11 euros y sube cada pieza un 55 %.
    assert p.j.dinero == 1000 - 11
    assert [x["valor"] for x in p.j.pescado] == [34, 50, 38, 9]
    assert p.j.pescado[0]["nombre"] == "ahumado de una dorada" and p.j.pescado[0]["conservera"] == "ahumado"
    assert p.j.pescado[2].get("veda") is True and p.j.pescado[3] is ya
    assert p.j.conservera.stats == {"procesados": 2, "valor": 84}
    # Ya solo queda pescado en veda y curado: no se puede volver a procesar.
    dinero = p.j.dinero
    assert "veda" in c.procesar("salazon") and p.j.dinero == dinero
    p.j.pescado = []
    assert "No tienes pescado fresco" in c.procesar("salazon")


def test_venta_directa_en_pescaderia_audita_el_ingreso(robot, monkeypatch):
    p = _partida(robot)
    p.j.dinero = 500
    p.j.pescado = [{"nombre": "una dorada", "valor": 22}, {"nombre": "un bonito", "valor": 45}]
    monkeypatch.setattr(p.sis.pesca_mas, "revisar_veda", lambda: "")
    auditado = []
    monkeypatch.setattr(menus_lugares.contenido, "ingreso", lambda jug, fuente, n: auditado.append((jug, fuente, n)))
    aviso, n, total = menus_lugares.vender_pesca_directa(p)
    assert aviso == "" and n == 2 and total == 67
    assert p.j.dinero == 567 and p.j.pescado == []
    assert auditado == [(p, "pesca", 67)]
    assert menus_lugares.vender_pesca_directa(p) is None


def test_el_editor_y_los_datos_traen_las_recetas():
    assert "ajuste_conservera" in esquema.ESQUEMAS and "receta_conservera" in esquema.ESQUEMAS
    assert any(s[0] == "recetas_conservera" for s in esquema.SECCIONES)
    assert [r["id"] for r in conservera.RECETAS] == ["salazon", "ahumado", "conserva"]
    assert conservera.receta("conserva")["factor"] == 1.9
    vistos = {}

    def si_no(k, titulo, ayuda=""):
        vistos[k] = (titulo, ayuda)
        return k
    assert conservera.opciones(si_no) == ["conservera"] and "conservera" in vistos