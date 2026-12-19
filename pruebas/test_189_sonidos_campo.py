"""Los diecinueve sonidos del campo, la caza, la pesca y el ring clandestino (1.8.9): están en el pack de serie, en los
cuatro packs de data/sonidos y en los tres componentes (Genny, Modelado físico y Alquimia), con su ficha en el catálogo,
no pitan con auriculares, y cada mecánica los usa donde antes sonaba uno de reserva, con el nombre en sus datos."""
import json
import os

import numpy as np
import pytest

from ayudas import partida
from juego import agroindustria, caza_mayor, catalogo_sonidos as cat, huerto, ocio, rutas, sintesis, sintesis_monte

NUEVOS = ("arbol_cae", "sierra_cinta", "desbrozadora", "estanque_peces", "red_cosecha", "ahumadero", "lata_cierre", "ring_clandestino",
          "cultivo_fumigar", "cultivo_abonar", "frutal_poda", "obrador_prensa", "jabali_grunido", "lobo_aullido", "caza_oso",
          "caza_embestida", "caza_batida", "caza_caracola", "pastor_electrico")
PACKS = [os.path.join(rutas.base(), "data", "sonidos", n) for n in ("por_defecto", "alternativo", "envolvente", "realista", "retro")]
PACKS += [os.path.join(rutas.base(), "componentes_extra", n, "pack") for n in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia")]


class Dados:
    """Un azar que saca siempre lo mismo: random() da `v`, uniform el punto medio y choice o choices el primero."""

    def __init__(self, v=0.0):
        self.v = v

    def random(self):
        return self.v

    def uniform(self, a, b):
        return (a + b) / 2.0

    def choice(self, xs):
        return xs[0]

    def choices(self, xs, weights=None):
        return [xs[0]]


def _oido(p, monkeypatch):
    """Lo que suena en la partida, en orden, sin dejar de sonar de verdad."""
    oidos = []
    original = p.son

    def son(nombre, *a, **kw):
        oidos.append(nombre)
        return original(nombre, *a, **kw)
    monkeypatch.setattr(p, "son", son)
    return oidos


def test_estan_en_todos_los_packs_con_su_ficha():
    for n in NUEVOS:
        assert n in cat.FICHAS and len(cat.describir(n)) > 40, n
        for carpeta in PACKS:
            assert os.path.exists(os.path.join(carpeta, n + ".flac")), (carpeta, n)
    assert sintesis.es_bucle("ring_clandestino") and not sintesis.es_bucle("arbol_cae")


def test_suenan_lo_que_deben_y_sin_agudos_que_piten():
    s = sintesis_monte._sonidos_monte()
    assert set(s) == set(NUEVOS)
    duraciones = {"arbol_cae": (2.8, 3.6), "caza_batida": (3.5, 4.5), "ring_clandestino": (6.0, 8.0), "pastor_electrico": (0.8, 1.2),
                  "jabali_grunido": (1.2, 1.8), "caza_oso": (1.2, 1.8), "caza_embestida": (1.2, 1.8), "lobo_aullido": (2.0, 3.0)}
    for n, x in s.items():
        x = np.asarray(x, dtype=float)
        dur = len(x) / sintesis.SR
        lo, hi = duraciones.get(n, (1.5, 3.5))
        assert lo <= dur <= hi, (n, dur)
        assert np.isfinite(x).all() and 0.3 <= np.max(np.abs(x)) <= 0.8, n
        espectro = np.abs(np.fft.rfft(x)) ** 2
        f = np.fft.rfftfreq(len(x), 1.0 / sintesis.SR)
        assert espectro[f > 8000].sum() / espectro.sum() < 0.03, n               # nada que pite con auriculares


def test_los_nombres_van_en_los_datos_con_su_campo_en_el_editor():
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        evo = json.load(f)
    assert evo["bosque"][0]["sonidos_talar"] == ["arbol_cae"] and evo["acuicultura"][0]["sonidos_cosechar"] == ["red_cosecha"]
    assert evo["ring_calle"][0]["sonidos_fondo"] == ["ring_clandestino"]
    recetas = {r["id"]: r["sonido"] for r in evo["recetas_conservera"]}
    assert recetas["ahumado"] == "ahumadero" and recetas["conserva"] == "lata_cierre"
    with open(os.path.join(rutas.DATOS, "ocio.json"), encoding="utf-8") as f:
        presas = {x["id"]: x for x in json.load(f)["presas_caza"]}
    assert presas["jabali"]["sonido"] == presas["jabali_rey"]["sonido"] == "jabali_grunido"
    assert presas["lobo_alfa"]["sonido"] == "lobo_aullido" and presas["oso_pardo"]["sonido"] == "caza_oso"
    from editor import esquema
    for esq, clave in (("ajuste_bosque", "sonidos_aserrar"), ("ajuste_acuicultura", "sonidos_alimentar"), ("ajuste_ring_calle", "sonidos_fondo"),
                       ("ajuste_caza_mayor", "sonidos_batida_inicio"), ("ajuste_sanidad_cultivos", "sonidos_tratar"), ("ajuste_huerto", "sonidos_podar"),
                       ("receta_obrador", "sonido")):
        campo = next(c for c in esquema.ESQUEMAS[esq]["campos"] if c["k"] == clave)
        assert campo.get("ref") == "sonido", (esq, clave)


def test_el_bosque_tala_desbroza_y_asierra_con_su_sonido(robot, monkeypatch):
    p = partida(robot, dinero=50000)
    oidos = _oido(p, monkeypatch)
    b = p.sis.bosque
    p.j.bosque.parcela = True
    p.j.bosque.rodales["pino"] = {"adultos": 3, "jovenes": []}
    assert b.talar("pino", 1).startswith("Talas un pino")
    assert "desbrozando" in b.desbrozar()
    assert "kilos de tablones" in b.aserrar()
    assert ["arbol_cae", "desbrozadora", "sierra_cinta"] == [n for n in oidos if n in NUEVOS]


def test_el_estanque_y_la_conservera_con_su_sonido(robot, monkeypatch):
    p = partida(robot, dinero=50000, acuicultura="tranquila", acuicultura_cuidados=False)
    oidos = _oido(p, monkeypatch)
    ac, st = p.sis.acuicultura, p.j.acuicultura
    ac.comprar("dorada")
    p.dia += 1
    assert ac.alimentar().startswith("Echas el pienso") and oidos[-1] == "estanque_peces"
    st.dia_inicio = p.dia - 1000
    ac.cosechar(llevar=True)
    assert "red_cosecha" in oidos
    l = p.lugares["lonja"]
    p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.j.pescado = [{"nombre": "una dorada", "valor": 22}]
    assert p.sis.conservera.dejar(l, "ahumado").startswith("Dejas 1 piezas para el ahumado")
    assert oidos[-1] == "ahumadero"
    p.j.pescado = [{"nombre": "una lubina", "valor": 32}]
    p.sis.conservera.dejar(l, "conserva")
    assert oidos[-1] == "lata_cierre"


def test_el_publico_del_ring_suena_de_fondo_y_calla_al_acabar(robot, monkeypatch):
    from juego import ring_calle as RC
    p = partida(robot, dinero=1000)
    oidos = _oido(p, monkeypatch)
    RC.AJ.n["redada_pct"] = 0
    l = p.lugares["mf_taberna"]
    p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj = 23 * 60.0
    robot.frames(1)
    rc = p.sis.ring_calle
    rc.pelear(l, "callejera")
    assert p.mision and "ring_clandestino" in oidos and rc.fondo is not None
    canal = rc.fondo[0]
    assert not canal.fin
    p.mision = None                                               # se acaba la pelea, de cualquier manera
    robot.frames(3)
    assert rc.fondo is None and canal.fin


def test_la_parcela_los_frutales_y_el_obrador_con_su_sonido(robot, monkeypatch):
    p = partida(robot, dinero=100000)
    p.dia, p.lluvia = 15, False
    oidos = _oido(p, monkeypatch)
    from juego import trabajos_mundo as TM
    p.parcela_alquilar(next(c for c in TM.CAMPOS if c["id"] == "villaseca"))
    p.parcela_sembrar(next(c for c in TM.CULTIVOS if c["id"] == "tomate"))
    s, sc = p.sis.sanidad_cultivos, p.j.sanidad_cultivos
    sc.plaga, sc.plaga_vista = 20.0, True
    s.tratar(False)
    assert oidos[-1] == "cultivo_fumigar"
    salud = p.parcela()["salud"]
    assert s.abonar(200, "estiercol") == 200 and oidos[-1] == "cultivo_abonar"
    assert salud <= p.parcela()["salud"] <= 100.0                 # con algo sembrado, el abono también cuida la salud, con su tope
    p.j.mundo_vida.granja = True
    olivo = huerto.frutal("olivo")
    p.sis.huerto.plantar(olivo)
    p.dia = 1 + 28 + 7                                            # invierno: se podan
    p.sis.huerto.podar(olivo)
    assert oidos[-1] == "frutal_poda"
    ai = p.sis.agroindustria
    ai.montar()
    p.j.huerto.cosecha["aceituna"] = 30
    ai.elaborar(agroindustria.receta("aceite"))
    assert oidos[-1] == "obrador_prensa"


@pytest.mark.parametrize("presa, sonido", [("jabali", "jabali_grunido"), ("lobo_alfa", "lobo_aullido"), ("oso_pardo", "caza_oso")])
def test_cada_presa_suena_con_su_voz_en_el_coto(robot, presa, sonido):
    p = partida(robot)
    assert ocio.presa_de(p, presa)["sonido"] == sonido


def test_la_batida_empieza_con_la_caracola_y_la_rehala_y_la_embestida_suena(robot, monkeypatch):
    p = partida(robot, dinero=5000)
    p.cambiar_mapa("villaseca", *p.pos())
    for lic in ("caza", "caza_mayor"):
        ocio.estado(p)["licencias"][lic] = p.dia + 28
    oidos = _oido(p, monkeypatch)
    cm = p.sis.caza_mayor
    del oidos[:]
    cm.batida(Dados(0.99))
    assert [n for n in oidos if n.startswith("caza_")][:2] == ["caza_caracola", "caza_batida"], oidos
    p.j.salud = 100.0
    del oidos[:]
    assert "echa encima" in cm.embestir(ocio.presa_de(p, "jabali"), True, Dados(0.0))
    assert oidos[0] == "caza_embestida" and "golpe" not in oidos, oidos
    assert caza_mayor.AJ.lista("sonidos_batida_inicio") == ["caza_caracola"]


def test_rastrear_sin_perro_te_deja_oir_la_pieza(robot, monkeypatch):
    from juego import rastreo_caza
    p = partida(robot, dinero=5000)
    p.cambiar_mapa("villaseca", *p.pos())
    for lic in ("caza", "caza_mayor"):
        ocio.estado(p)["licencias"][lic] = p.dia + 28
    oidos = _oido(p, monkeypatch)
    monkeypatch.setattr(rastreo_caza, "AZAR", Dados(0.0))
    rc = p.sis.rastreo_caza
    presas = [x["id"] for x in rc.presas()]
    assert "jabali" in presas
    rc.rastrear("jabali", None, Dados(0.0))
    assert rc.ventaja()["id"] == "jabali" and oidos[-1] == "jabali_grunido", oidos
