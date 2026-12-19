"""Las emergencias del campo (emergencias_campo.py): el aviso llega solo, según la estación y la lluvia de verdad, lo
dice el móvil, dura hasta el día siguiente, se acude desde la cooperativa, es voluntario (prestigio, no sueldo), si sale
mal hiere, la práctica del voluntariado ayuda y las opciones lo apagan."""
from juego import config, contenido, emergencias_campo as E, menus_campo, menus_juego, ocio
from ayudas import elegir, partida, texto


class Azar:
    def __init__(self, *v):
        self.v, self.i = list(v), 0

    def random(self):
        x = self.v[min(self.i, len(self.v) - 1)]
        self.i += 1
        return x

    def choice(self, seq):
        return list(seq)[0]


def _campo(robot, estacion="verano", lluvia=False):
    p = partida(robot, dinero=1000)
    p.cfg["emergencias_campo"] = "normal"
    p.dia = next(d for d in range(1, 60) if ocio.estacion(p, d)[0] == estacion)
    p.lluvia = lluvia
    l = p.lugares["vs_cooperativa"]
    p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    robot.frames(1)
    return p, l


def test_datos_y_opcion():
    assert config.POR_DEFECTO["emergencias_campo"] == "normal" and contenido.SISTEMAS["emergencias_campo"] == "vida"
    for x in E.EMERGENCIAS:
        assert int(x.get("premio", 0)) <= 100, "es voluntario: a lo sumo una gratificación"
        assert 0 < x["exito_pct"] < 100 and x["herida"] > 0


def test_el_aviso_sigue_la_estacion_y_la_lluvia(robot):
    p, _ = _campo(robot, "verano", lluvia=False)
    ids = {x["id"] for x in p.sis.emergencias_campo.posibles()}
    assert "fuego_monte" in ids and "crecida" not in ids
    p.lluvia = True
    ids = {x["id"] for x in p.sis.emergencias_campo.posibles()}
    assert "crecida" in ids and "fuego_monte" not in ids


def test_del_aviso_del_movil_a_la_cooperativa(robot, monkeypatch):
    p, l = _campo(robot)
    ec = p.sis.emergencias_campo
    ec._al_dia(azar=Azar(0.99))
    assert ec.aviso() is None
    ec._al_dia(azar=Azar(0.0))
    x = ec.aviso()
    assert x is not None and x["nombre"] in robot.dicho()
    assert any(x["nombre"] in texto(o) for o in menus_campo.opciones(p))
    ciud = p.j.ciudadania
    monkeypatch.setattr(E.AZAR, "random", lambda: 0.0)          # sale bien
    menus_juego.lugar(p, l)
    elegir(robot, "Acudir a la emergencia")
    assert ec.aviso() is None and p.j.emergencias_campo.stats["acudidas"] == 1
    assert p.j.ciudadania > ciud and x["exito"][:20] in robot.dicho()


def test_si_sale_mal_hiere_y_si_bien_da_prestigio_sin_sueldo(robot):
    p, _ = _campo(robot)
    ec = p.sis.emergencias_campo
    p.j.emergencias_campo.aviso = {"id": "fuego_monte", "dia": p.dia}
    salud, dinero, banco = p.j.salud, p.j.dinero, p.j.banco
    t = ec.acudir(Azar(0.99))
    assert p.j.salud < salud and E.emergencia("fuego_monte")["fallo"][:20] in t
    p.j.emergencias_campo.aviso = {"id": "fuego_monte", "dia": p.dia}
    ciud = p.j.ciudadania
    ec.acudir(Azar(0.0))
    assert p.j.ciudadania > ciud and p.j.dinero == dinero and p.j.banco == banco
    assert "ninguna emergencia" in ec.acudir(Azar(0.0))


def test_el_aviso_caduca_la_practica_ayuda_y_la_opcion_lo_apaga(robot):
    p, l = _campo(robot)
    ec = p.sis.emergencias_campo
    p.j.emergencias_campo.aviso = {"id": "fuego_monte", "dia": p.dia}
    p.dia += 2
    assert ec.aviso() is None and ec.opciones_lugar(l) == []
    x = E.emergencia("fuego_monte")
    assert ec.practica(x) == 0
    p.j.servicios_rurales.stats = {"bomberos_voluntarios": 2, "patrulla_forestal": 1}
    assert ec.practica(x) == 3 * E.AJ("practica_pct")
    p.j.servicios_rurales.stats = {"bomberos_voluntarios": 50}
    assert ec.practica(x) == E.AJ("practica_max")
    p.j.emergencias_campo.aviso = {}
    p.cfg["emergencias_campo"] = "no"
    ec._al_dia(azar=Azar(0.0))
    assert not p.j.emergencias_campo.aviso
    p.cfg["emergencias_campo"] = "pocas"
    ec._al_dia(azar=Azar(E.AJ("aviso_pct") * 0.9 / 100))     # con pocas, lo que con normal traería aviso aquí no lo trae
    assert not p.j.emergencias_campo.aviso
