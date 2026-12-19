"""Encargos de caza y rondas contra furtivos (1.8.8): aceptar, avance legal, cobro auditado, plazo y patrulla."""
import random

from juego import encargos_caza
from juego import contenido
from juego import ocio
from juego import ocio_juegos
from editor import esquema


class _Azar:
    def __init__(self, valores):
        self.valores = list(valores)

    def random(self):
        return self.valores.pop(0)

    def choice(self, seq):
        return seq[0]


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


def test_aceptar_avance_legal_cobro_auditado_y_plazo(robot, monkeypatch):
    p = _partida(robot)
    p.mundo.id = "puerto_bravo"
    s = p.sis.encargos_caza
    assert s.si()
    assert [c["id"] for c in s.disponibles()] == ["control_jabalies", "conejos_huerta", "perdices_taberna"]
    auditado = []
    monkeypatch.setattr(contenido, "ingreso", lambda jug, fuente, n: auditado.append((jug, fuente, n)))
    p.dia = 10
    # Aceptar un encargo y no dejar llevar dos a la vez.
    assert "Control de jabalíes" in s.aceptar("control_jabalies")
    assert p.j.encargos_caza.contrato == "control_jabalies" and p.j.encargos_caza.dia_limite == 13
    assert "Ya llevas" in s.aceptar("conejos_huerta")
    # La pieza de otra especie no cuenta; la ilegal tampoco; las legales sí y avisan.
    assert s.al_abatida({"id": "conejo"}) == ""
    assert s.al_abatida({"id": "jabali"}, legal=False) == ""
    assert p.j.encargos_caza.progreso == 0
    assert "1 de 2" in s.al_abatida({"id": "jabali"})
    assert p.j.encargos_caza.progreso == 1
    assert "completo" in s.al_abatida({"id": "jabali"}).lower()
    assert p.j.encargos_caza.progreso == 2
    # Cobrar: dinero, auditoría y estadística; luego ya no hay encargo.
    dinero = p.j.dinero
    assert "320" in s.cobrar()
    assert p.j.dinero == dinero + 320 and auditado == [(p, "vida", 320)]
    assert p.j.encargos_caza.contrato == "" and p.j.encargos_caza.stats["cumplidos"] == 1
    assert "No llevas ningún encargo" in s.cobrar()
    # Plazo vencido: falla y no paga; sin completar tampoco paga.
    assert "Conejos" in s.aceptar("conejos_huerta")
    assert "Todavía falta" in s.cobrar()
    p.dia = 20
    assert s.vencido()
    dinero = p.j.dinero
    assert "vencido" in s.cobrar()
    assert p.j.dinero == dinero and p.j.encargos_caza.contrato == ""
    assert p.j.encargos_caza.stats["fallidos"] == 1


def test_patrulla_una_vez_al_dia_y_auditada(robot, monkeypatch):
    p = _partida(robot)
    s = p.sis.encargos_caza
    auditado = []
    monkeypatch.setattr(contenido, "ingreso", lambda jug, fuente, n: auditado.append((jug, fuente, n)))
    p.dia = 10
    antes = p.j.ciudadania
    t = s.patrullar(azar=_Azar([0.10]))
    assert "furtivo" in t.lower() and p.j.dinero >= 120
    assert auditado and auditado[-1][1] == "vida" and auditado[-1][2] == 120
    assert p.j.ciudadania > antes and p.j.encargos_caza.stats["furtivos"] == 1
    dinero = p.j.dinero
    assert "Ya has patrullado" in s.patrullar(azar=_Azar([0.10]))
    assert p.j.dinero == dinero
    p.dia = 11
    assert "sin encontrar rastro" in s.patrullar(azar=_Azar([0.90]))
    assert p.j.dinero == dinero and p.j.encargos_caza.stats["rondas"] == 2


def test_la_caza_avisa_del_encargo_al_abatir(robot, monkeypatch):
    p = _partida(robot)
    p.mundo.id = "puerto_bravo"
    p.dia = 10
    s = p.sis.encargos_caza
    assert "Conejos" in s.aceptar("conejos_huerta")
    monkeypatch.setattr(ocio, "en_temporada", lambda jug, pr: True)
    monkeypatch.setattr(ocio, "licencia_para", lambda jug, pr: None)
    c = object.__new__(ocio_juegos.Caza)
    c.p = p
    c.rng = random.Random(1)
    c.ctx = {"alquilada": True, "cartuchos": 2}
    c.cartuchos = 2
    c.cazadas = []
    dichos = []
    c.son = lambda *a, **k: None
    c.decir = lambda texto, *a, **k: dichos.append(texto)
    pr = next(x for x in p.datos["presas_caza"] if x["id"] == "conejo")
    c._abatida({"presa": pr, "dist": 30})
    assert p.j.encargos_caza.progreso == 1
    assert dichos and "Encargo" in dichos[-1] and "1 de 4" in dichos[-1]


def test_editor_datos_menu_y_permisos(robot, monkeypatch):
    assert "ajuste_caza_encargos" in esquema.ESQUEMAS and "encargo_caza" in esquema.ESQUEMAS
    assert any(s[0] == "encargos_caza" for s in esquema.SECCIONES)
    p = _partida(robot)
    assert [e["id"] for e in encargos_caza.ENCARGOS] == [
        "control_jabalies", "conejos_huerta", "perdices_taberna", "ciervo_encargo"]
    ids = {x["id"] for x in p.datos["presas_caza"]}
    assert all(e["presa"] in ids for e in encargos_caza.ENCARGOS)
    p.mundo.id = "fuentefria"
    assert any(e["id"] == "ciervo_encargo" for e in p.sis.encargos_caza.disponibles())
    vistos = {}

    def si_no(k, titulo, ayuda=""):
        vistos[k] = (titulo, ayuda)
        return k
    assert encargos_caza.opciones(si_no) == ["encargos_caza"] and "encargos_caza" in vistos
    p.mundo.id = "puerto_bravo"
    assert len(p.sis.encargos_caza.opciones_coto()) == 1
    p.cfg["encargos_caza"] = False
    assert not p.sis.encargos_caza.si() and p.sis.encargos_caza.opciones_coto() == []
    p.cfg["encargos_caza"] = True

    class _P:
        cfg = {"encargos_caza": True}
        en_servidor = True
    monkeypatch.setattr(encargos_caza.contenido, "permite", lambda jug, sis: False)
    q = encargos_caza.EncargosCaza(_P())
    assert not q.si() and q.aceptar("control_jabalies") == "" and q.opciones_coto() == []


def test_ajustes_en_los_datos_y_traduccion_ingles():
    import io
    import json
    import os
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with io.open(os.path.join(raiz, "data", "datos", "evolucion.json"), encoding="utf-8") as f:
        datos = json.load(f)
    aj = datos["caza_encargos"][0]
    assert set(encargos_caza.AJ._n) <= set(aj) and set(encargos_caza.AJ._l) <= set(aj)
    with io.open(os.path.join(raiz, "data", "idiomas", "en", "textos.json"), encoding="utf-8") as f:
        en = json.load(f)["textos"]
    for e in datos["encargos_caza"]:
        assert e["nombre"] in en and e["desc"] in en
    for k in encargos_caza.AJ._l:
        assert aj[k][0] in en