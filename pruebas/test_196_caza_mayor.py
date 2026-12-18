"""Caza mayor (ocio.py y ocio_juegos.py): la pieza grande que embiste, los trofeos de taxidermia y los guisos de caza."""
from juego import ocio, ocio_juegos as oj


class _Azar:
    """Un azar de prueba: devuelve lo que se le diga, en orden, y repite el último."""
    def __init__(self, valores):
        self.valores = list(valores)
        self.i = 0

    def random(self):
        v = self.valores[min(self.i, len(self.valores) - 1)] if self.valores else 0.99
        self.i += 1
        return v

    def uniform(self, a, b):
        return a

    def choices(self, seq, weights=None):
        return [seq[0]]


def _partida(robot):
    p = robot.nueva_partida()
    p.j.dinero = 1000
    return p


def test_datos_de_caza_mayor():
    from juego import mundo
    d = mundo.cargar_datos(con_mods=False)
    jabali = next(x for x in d["presas_caza"] if x["id"] == "jabali")
    ciervo = next(x for x in d["presas_caza"] if x["id"] == "ciervo")
    assert jabali["embiste"] is True and jabali["dano"] == 18 and jabali["trofeo"] == 45
    assert ciervo["trofeo"] == 80
    assert next(x for x in d["presas_caza"] if x["id"] == "conejo")["trofeo"] == 0
    assert ocio.AJ.entero("guiso_carne") == 20 and ocio.AJ.entero("taxidermia_precio") == 180


def test_la_pieza_grande_embiste(robot):
    p = _partida(robot)
    p.j.salud = 100.0
    c = oj.Caza(robot.app, p, {"juego": "caza", "arma": "escopeta", "alquilada": True, "cartuchos": 5, "horas": 0})
    a = {"presa": {"id": "jabali", "nombre": "jabalí", "embiste": True, "dano": 18}, "ang": 0.0, "dist": 20.0}
    c.animales.append(a)
    c._embestida(a)
    assert p.j.salud == 82.0 and a not in c.animales
    assert p.j.lesion["id"] == "herida" and p.j.lesion["hasta"] > 0

    # Un conejo no embiste nunca.
    b = {"presa": {"id": "conejo", "nombre": "conejo"}, "ang": 0.0, "dist": 20.0}
    assert c._embiste(b) is False


def test_el_trofeo_se_guarda_al_abatir(robot, monkeypatch):
    p = _partida(robot)
    monkeypatch.setattr(ocio, "en_temporada", lambda p, pr: True)
    monkeypatch.setattr(ocio, "licencia_para", lambda p, pr: None)
    c = oj.Caza(robot.app, p, {"juego": "caza", "arma": "escopeta", "alquilada": True, "cartuchos": 5, "horas": 0})
    c.rng = _Azar([0.49])                     # uniform devuelve 0,8; la tirada del trofeo, 0,49
    a = {"presa": {"id": "ciervo", "nombre": "ciervo", "carne": 260, "piel": 90, "trofeo": 80},
         "ang": 0.0, "dist": 30.0, "vida": 30.0}
    c.animales.append(a)
    c._abatida(a)
    trofeos = ocio.estado(p)["trofeos"]
    assert len(trofeos) == 1 and trofeos[0]["puntos"] == 80 and not trofeos[0]["montado"]


def test_guisos_de_caza(robot):
    p = _partida(robot)
    o = ocio.estado(p)
    o["capturas"] = [{"presa": "jabali", "nombre": "jabalí", "carne": 30, "piel": 10}]
    ocio.cocinar_guiso(p)
    assert o["guisos"] == 1 and o["capturas"][0]["carne"] == 10
    dinero = p.j.dinero
    ocio.vender_guisos(p)
    assert o["guisos"] == 0 and p.j.dinero == dinero + ocio.AJ.entero("guiso_precio")
    # Sin carne bastante, no se cocina nada.
    o["capturas"] = [{"presa": "conejo", "nombre": "conejo", "carne": 5, "piel": 0}]
    ocio.cocinar_guiso(p)
    assert o["guisos"] == 0


def test_trofeos_de_taxidermia(robot):
    p = _partida(robot)
    o = ocio.estado(p)
    o["trofeos"] = [{"presa": "jabali", "nombre": "jabalí", "puntos": 45, "montado": False},
                    {"presa": "ciervo", "nombre": "ciervo", "puntos": 80, "montado": False}]
    dinero = p.j.dinero
    ocio.montar_trofeo(p)
    assert p.j.dinero == dinero - ocio.AJ.entero("taxidermia_precio")
    assert o["trofeos"][0]["montado"] and not o["trofeos"][1]["montado"]
    dinero = p.j.dinero
    ocio.vender_trofeos(p)
    assert p.j.dinero == dinero + 45 * ocio.AJ.entero("trofeo_punto")
    assert len(o["trofeos"]) == 1 and not o["trofeos"][0]["montado"]


def test_las_opciones_salen_en_la_taberna(robot):
    p = _partida(robot)
    o = ocio.estado(p)
    o["capturas"] = [{"presa": "jabali", "nombre": "jabalí", "carne": 40, "piel": 10}]
    o["trofeos"] = [{"presa": "ciervo", "nombre": "ciervo", "puntos": 80, "montado": False}]
    l = next(x for x in p.lugares.values() if x.tipo == "taberna")
    textos = [str(x.texto() if callable(x.texto) else x.texto) for x in ocio.opciones(p, l)]
    assert any("Cocinar un guiso de caza" in t for t in textos), textos
    assert any("taxidermia" in t for t in textos), textos