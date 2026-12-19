"""El rastreo de caza y el perro del coto (1.8.8): huellas, ventaja de un solo uso y pantalla de caza."""
from juego import contenido, mundo as M, ocio, ocio_juegos as oj, rastreo_caza
from juego.entidades import Jugador
from editor import esquema


class _Fijo:
    def __init__(self, valor):
        self.valor = valor

    def random(self):
        return self.valor

    def uniform(self, a, b):
        return (a + b) / 2.0

    def choice(self, seq):
        return seq[0]

    def choices(self, seq, weights=None):
        return [seq[0]]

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
    p.dia = 1
    return p


def test_rastrear_una_presa_legal_da_ventaja_de_un_solo_uso(robot):
    p = _partida(robot)
    b = p.sis.rastreo_caza
    assert b.si()
    legales = b.presas_legales()
    ids = [x["id"] for x in legales]
    assert "conejo" in ids and "lince" not in ids                 # el lince está protegido siempre
    assert b.prob_exito(True) > b.prob_exito(False)
    assert "no está en temporada" in b.intentar_rastro("lince", rng=_Fijo(0.0))
    p.j.dinero = 100
    assert "Sigues el rastro del conejo" in b.intentar_rastro("conejo", con_perro=False, rng=_Fijo(0.0))
    assert b.ventaja_activa().get("presa") == "conejo"
    assert "Ya tienes localizada" in b.intentar_rastro("perdiz", rng=_Fijo(0.0))
    assert "Rastreo: sigues el rastro de conejo" in b.opciones_coto()[0].texto
    ctx = b.contexto_caza()
    assert ctx["ventaja"] == "conejo" and 0.3 <= ctx["ventaja_factor"] <= 1.0
    assert b.contexto_caza() == {} and b.st().ventaja == {}
    assert "1 intentos, 1 aciertos" in b.estado_txt()


def test_rastro_fallido_perro_y_caducidad(robot):
    p = _partida(robot)
    b = p.sis.rastreo_caza
    p.j.dinero = 1000
    assert "huellas se borran" in b.intentar_rastro("perdiz", con_perro=False, rng=_Fijo(0.99))
    assert not b.ventaja_activa()
    dinero = p.j.dinero
    assert "con el perro del coto" in b.intentar_rastro("perdiz", con_perro=True, rng=_Fijo(0.0))
    assert p.j.dinero == dinero - rastreo_caza.AJ.entero("rastreo_precio_perro")
    assert b.ventaja_activa().get("perro") is True
    p.dia += 1
    assert not b.ventaja_activa() and b.contexto_caza() == {}
    p.j.dinero = 0
    assert "No te llega" in b.intentar_rastro("conejo", con_perro=True, rng=_Fijo(0.0))
    p.cfg["rastreo_caza"] = False
    assert not b.si() and b.opciones_coto() == [] and b.contexto_caza() == {}


def test_la_caza_empieza_con_la_presa_localizada_mas_cerca(robot):
    p = _partida(robot)
    b = p.sis.rastreo_caza
    p.j.dinero = 1000
    b.intentar_rastro("conejo", con_perro=True, rng=_Fijo(0.0))
    ctx = {"juego": "caza", "arma": "escopeta", "cartuchos": 0, "alquilada": False, "rival": {"tipo": "solo"}, "apuesta": 0}
    ctx.update(b.contexto_caza())
    c = oj.Caza(p.app, p, ctx, rng=random_fijo())
    c._nuevo()
    assert c.animales and c.animales[0]["presa"]["id"] == "conejo"
    assert c.animales[0]["dist"] < float(c.animales[0]["presa"].get("distancia", 50)) * 2.2
    assert c.ventaja is None


def random_fijo():
    return _Fijo(0.5)


def test_guardado_opcion_editor_y_paridad():
    p = None
    d = M.cargar_datos(con_mods=False, traducir=False)
    assert "rastreo_caza" in M.SECCIONES_EVOLUCION and d["rastreo_caza"]
    serie = d["rastreo_caza"][0]
    assert set(rastreo_caza.AJ._n) | set(rastreo_caza.AJ._l) <= set(serie)
    assert "ajuste_rastreo_caza" in esquema.ESQUEMAS and any(s[0] == "rastreo_caza" for s in esquema.SECCIONES)
    campos = {c["k"] for c in esquema.ESQUEMAS["ajuste_rastreo_caza"]["campos"]}
    assert set(rastreo_caza.AJ._n) | set(rastreo_caza.AJ._l) <= campos
    vistos = {}

    def si_no(k, titulo, ayuda=""):
        vistos[k] = (titulo, ayuda)
        return k
    assert rastreo_caza.opciones(si_no) == ["rastreo_caza"] and "rastreo_caza" in vistos
    assert contenido.SISTEMAS["rastreo_caza"] == "vida"
    j = Jugador()
    j.rastreo_caza.stats = {"intentos": 2, "aciertos": 1, "con_perro": 1}
    j2 = Jugador()
    j2.de_dict(j.a_dict())
    assert j2.rastreo_caza.stats == {"intentos": 2, "aciertos": 1, "con_perro": 1}
    assert p is None