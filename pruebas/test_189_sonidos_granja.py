"""Los veintidós sonidos de la granja, el monte y el litoral (1.8.9): están en el pack de serie, en los cuatro packs de
data/sonidos y en los tres componentes (Genny, Modelado físico y Alquimia), con su ficha en el catálogo y su duración, no
pitan con auriculares, y cada mecánica los usa donde antes sonaba uno de reserva (la notificación, el trueno, el hacha,
la pala, la gallina, la cesta, la sierra de cinta, el tractor, la olla, el banco de herramientas, el zurcido, el surtidor
y la sirena de los bomberos), con el nombre en sus datos y su campo en el editor."""
import json
import os

import numpy as np
import pytest

from ayudas import partida
from juego import agroindustria as A, agua_campo, apicultura as AP, campo_crimen as CK, catalogo_sonidos as cat, emergencias_campo as E
from juego import ganado_aprovecha as GA, huerto, litoral as LI, maquinaria_campo as M, ocio, rutas, sintesis, sintesis_granja
from juego import trabajos_mundo as TM

NUEVOS = ("helada_campo", "granizo_campo", "corcho_descorche", "sal_rastrillo", "marisqueo_rastro", "abejas_colmena", "ahumador_colmena",
          "envasar_miel", "pato", "ganso", "pavo", "conejo", "cuchillo_carnicero", "empacadora_heno", "digestor_biogas", "curtir_piel",
          "compost_horca", "molino_pienso", "hilar_rueca", "sifonar_gasoil", "aviso_emergencia_campo", "motor_cosechadora")
DURACION = {"helada_campo": 3.0, "granizo_campo": 4.0, "corcho_descorche": 2.0, "sal_rastrillo": 2.5, "marisqueo_rastro": 2.5, "abejas_colmena": 3.0,
            "ahumador_colmena": 3.0, "envasar_miel": 2.0, "pato": 1.5, "ganso": 1.5, "pavo": 1.5, "conejo": 1.0, "cuchillo_carnicero": 2.0,
            "empacadora_heno": 3.5, "digestor_biogas": 3.0, "curtir_piel": 2.5, "compost_horca": 2.0, "molino_pienso": 3.0, "hilar_rueca": 3.0,
            "sifonar_gasoil": 2.0, "aviso_emergencia_campo": 2.0, "motor_cosechadora": 3.0}
RESERVA = ("notificacion", "trueno", "hacha", "tierra_pala", "palada_mineral", "tiempo_calor", "gallina", "cesta", "sierra_cinta", "motor_tractor",
           "obrador_prensa", "cocina_hervir", "surco_tierra", "herramienta_banco", "zurcir_ropa", "repostar", "sirena_bomberos")
SERIE = os.path.join(rutas.base(), "data", "sonidos", "por_defecto")
PACKS = [os.path.join(rutas.base(), "data", "sonidos", n) for n in ("por_defecto", "alternativo", "envolvente", "realista", "retro")]
PACKS += [os.path.join(rutas.base(), "componentes_extra", n, "pack") for n in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia")]


class Azar:
    """random() devuelve lo que se le diga, en orden, y repite el último; choice, el primero; uniform, el punto medio."""

    def __init__(self, *valores):
        self.valores, self.i = list(valores) or [0.99], 0

    def random(self):
        v = self.valores[min(self.i, len(self.valores) - 1)]
        self.i += 1
        return v

    def choice(self, seq):
        return list(seq)[0]

    def uniform(self, a, b):
        return (a + b) / 2.0


def _oido(p, monkeypatch):
    """Lo que suena en la partida, en orden, sin dejar de sonar de verdad."""
    oidos = []
    original = p.son

    def son(nombre, *a, **kw):
        oidos.append(nombre)
        return original(nombre, *a, **kw)
    monkeypatch.setattr(p, "son", son)
    return oidos


def _granja(robot, dinero=100000, **opciones):
    p = partida(robot, dinero=dinero, riesgos_campo="no", **opciones)
    p.lluvia = False
    p.j.mundo_vida.granja = True
    return p


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.personas = []
    robot.frames(1)
    return l


def _espectro(x):
    x = np.asarray(x, dtype=float)
    if x.ndim > 1:
        x = x.mean(axis=1)
    e = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1.0 / sintesis.SR)
    return x, e[f > 8000].sum() / e.sum()


# ====================================================================== los sonidos
def test_estan_en_todos_los_packs_con_su_ficha():
    for n in NUEVOS:
        assert n in cat.FICHAS and len(cat.describir(n)) > 40, n
        assert sintesis.es_bucle(n) == (n == "motor_cosechadora"), n          # el motor va en bucle, como todos los motores
        for carpeta in PACKS:
            assert os.path.exists(os.path.join(carpeta, n + ".flac")), (carpeta, n)
    for grupo, tope in ((g, len(lista)) for g, lista in cat.SONIDOS.items()):
        assert tope <= 45, grupo


def test_en_el_pack_de_serie_suenan_lo_que_deben_y_sin_agudos_que_piten():
    s = sintesis_granja._sonidos_granja()
    assert set(s) == set(NUEVOS)
    for n, x in s.items():
        x, agudos = _espectro(x)
        dur = len(x) / sintesis.SR
        assert abs(dur - DURACION[n]) <= 0.1, (n, dur)
        assert np.isfinite(x).all() and 0.4 <= np.max(np.abs(x)) <= 0.75, n               # suaves, para auriculares
        assert agudos < 0.03, (n, agudos)                                                 # nada que pite


@pytest.mark.parametrize("carpeta", PACKS[1:], ids=lambda c: os.path.basename(c if not c.endswith("pack") else os.path.dirname(c)))
def test_en_cada_pack_duran_lo_suyo_y_no_pitan(carpeta):
    for n in NUEVOS:
        x, agudos = _espectro(sintesis.leer_audio(os.path.join(carpeta, n + ".flac"), mono=True))
        dur = len(x) / sintesis.SR
        assert 0.65 * DURACION[n] <= dur <= 1.1 * DURACION[n], (carpeta, n, dur)
        assert np.isfinite(x).all() and 0.25 <= np.max(np.abs(x)) <= 0.95, (carpeta, n)
        assert agudos < 0.03, (carpeta, n, agudos)


def test_los_nombres_van_en_los_datos_con_su_campo_en_el_editor():
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        evo = json.load(f)
    with open(os.path.join(rutas.DATOS, "trabajos_mundo.json"), encoding="utf-8") as f:
        tm = json.load(f)
    especies = {x["id"]: x["sonido"] for x in evo["especies_ganaderia"]}
    assert [especies[k] for k in ("pato", "ganso", "pavo", "conejo")] == ["pato", "ganso", "pavo", "conejo"] and especies["gallina"] == "gallina"
    assert {x["id"]: x["sonido"] for x in evo["productos_silvicultura"]}["corcho"] == "corcho_descorche"
    assert {x["id"]: x["sonido"] for x in evo["productos_litoral"]}["almejas"] == "marisqueo_rastro"
    assert {x["id"]: x.get("sonido") for x in evo["delitos_campo"]}["robo_gasoil"] == "sifonar_gasoil"
    assert {x["id"]: x.get("sonido") for x in evo["maquinas_campo"]} == {"tractor": "motor_tractor", "cosechadora": "motor_cosechadora"}
    ga, ap, li = evo["ganado_aprovecha"][0], evo["apicultura"][0], evo["litoral"][0]
    assert (ga["sonidos_despiece"], ga["sonidos_heno"], ga["sonidos_pienso"], ga["sonidos_digestor"], ga["sonidos_compost"]) == (
        ["cuchillo_carnicero"], ["empacadora_heno"], ["molino_pienso"], ["digestor_biogas"], ["compost_horca"])
    assert ap["sonidos_colmena"] == ["abejas_colmena"] and ap["sonidos_catar"] == ["ahumador_colmena"] and li["sonidos_rastrillar"] == ["sal_rastrillo"]
    assert evo["ajuste_emergencias_campo"][0]["sonidos_aviso"] == ["aviso_emergencia_campo"]
    recetas = {r["id"]: r.get("sonido") for r in tm["recetas_obrador"]}
    assert all(recetas[k] == "curtir_piel" for k in ("cuero", "zalea", "piel_cabra_curtida", "piel_conejo_curtida"))
    assert recetas["madejas"] == recetas["manta"] == "hilar_rueca" and recetas["tarros_miel"] == "envasar_miel"
    assert recetas["jamon"] == "herramienta_banco" and recetas["almohada"] == "zurcir_ropa"           # lo demás, como estaba
    agua = next(x for x in tm["agua_campo"] if x["id"] == "general")
    assert agua["sonidos_helada"] == ["helada_campo"] and agua["sonidos_granizo"] == ["granizo_campo"]
    # el valor de serie del código es el mismo que el de los datos
    assert agua_campo.AJ.lista("sonidos_helada") == ["helada_campo"] and GA.AJ.lista("sonidos_heno") == ["empacadora_heno"]
    assert AP.AJ.lista("sonidos_catar") == ["ahumador_colmena"] and LI.AJ.lista("sonidos_rastrillar") == ["sal_rastrillo"]
    assert E.AJ.lista("sonidos_aviso") == ["aviso_emergencia_campo"]
    from editor import esquema
    for esq, clave, tipo in (("ajuste_emergencias_campo", "sonidos_aviso", "refs"), ("maquina_campo", "sonido", "ref"),
                             ("especie_ganaderia", "sonido", "ref"), ("receta_obrador", "sonido", "ref"), ("producto_silvicultura", "sonido", "ref"),
                             ("producto_litoral", "sonido", "ref")):
        campo = next(c for c in esquema.ESQUEMAS[esq]["campos"] if c["k"] == clave)
        assert campo.get("ref") == "sonido" and campo["t"] == tipo, (esq, clave)


# ====================================================================== suenan al usarlos
def test_la_helada_suena_a_campo_helado(robot, monkeypatch):
    from test_campo_agua_y_sellos import Siempre, _partida, _sembrar
    p = _partida(robot)
    p.j.mundo_vida.granja = True
    _sembrar(p, "tomate")
    oidos = _oido(p, monkeypatch)
    p.sis.agua_campo._azar = Siempre(0.0)
    p.sis.agua_campo._al_dia(p.dia)                                 # el primer día de la primavera todavía hiela
    assert "helada_campo" in oidos and "notificacion" not in oidos


def test_la_granizada_suena_a_pedrisco(robot, monkeypatch):
    from test_campo_agua_y_sellos import _partida
    p = _partida(robot, dia=22)                                     # verano
    p.j.mundo_vida.granja = True
    hu = p.sis.huerto
    hu.comprar_bancal()
    hu.sembrar(4, huerto.hortaliza("judias"))
    oidos = _oido(p, monkeypatch)
    p.sis.agua_campo._suceso("granizo", "verano")
    assert "granizada" in robot.dicho() and oidos[-1] == "granizo_campo"


def test_el_corcho_la_sal_y_el_marisqueo_con_su_sonido(robot, monkeypatch):
    p = partida(robot, dinero=1000)
    p.lluvia = False
    p.j.bosque.parcela = True
    p.j.bosque.rodales["alcornoque"] = {"adultos": 10, "jovenes": []}
    p.dia = 22                                                      # verano: se saca el corcho
    oidos = _oido(p, monkeypatch)
    assert p.sis.silvicultura.recoger("corcho").startswith("Recoges") and oidos[-1] == "corcho_descorche"
    li = p.sis.litoral
    p.dia = 1                                                       # otoño: las almejas
    li.sacar_permiso()
    assert li.sacar("almejas", Azar(0.99)) == "Sacas 3 kilos de almejas, el cupo de un día." and oidos[-1] == "marisqueo_rastro"
    p.dia = 15                                                      # primavera: la salina
    li.llenar_era()
    p.dia = 19
    assert li.rastrillar().startswith("Rastrillas 1 era") and oidos[-1] == "sal_rastrillo"


def test_las_colmenas_suenan_al_montarlas_con_la_varroa_y_al_catarlas(robot, monkeypatch):
    p = _granja(robot)
    ap = p.sis.apicultura
    oidos = _oido(p, monkeypatch)
    ap.montar()
    assert oidos[-1] == "abejas_colmena"
    monkeypatch.setattr(TM, "estacion", lambda p_, *a, **k: "primavera")
    del oidos[:]
    ap._al_dia(azar=Azar(0.0, 0.99))                                # entra la varroa
    assert p.j.apicultura.enfermas and oidos == ["abejas_colmena"]
    p.j.apicultura.en_colmena = 10.0
    ap.catar()
    assert oidos[-1] == "ahumador_colmena" and "tiempo_calor" not in oidos


@pytest.mark.parametrize("especie", ["pato", "ganso", "pavo", "conejo"])
def test_cada_animal_del_corral_suena_con_su_voz(robot, monkeypatch, especie):
    p = _granja(robot)
    oidos = _oido(p, monkeypatch)
    p.sis.ganaderia.comprar_animal(especie, 2)
    assert oidos[-1] == especie
    p.sis.ganaderia.sacrificar(especie)
    assert oidos[-1] == especie and not set(oidos) & {"gallina", "cesta", "vaca"}


def test_aprovechar_el_ganado_suena_a_cuchillo_empacadora_molino_digestor_y_horca(robot, monkeypatch):
    p = _granja(robot)
    g, ga = p.sis.ganaderia, p.sis.ganado_aprovecha
    g.comprar_animal("vaca", 10)
    g.sacrificar("vaca")
    oidos = _oido(p, monkeypatch)
    assert "sebo" in ga.despiezar() and oidos[-1] == "cuchillo_carnicero"
    monkeypatch.setattr(TM, "estacion", lambda p_, *a, **k: "primavera")
    ga.segar()
    assert oidos[-1] == "empacadora_heno"
    p.cfg["agronomia"] = True
    p.sis.agronomia._sumar("trigo", "normal", 400)
    ga.moler_trigo()
    assert oidos[-1] == "molino_pienso"
    assert "6000 euros" in ga.montar_digestor() and oidos[-1] == "digestor_biogas"
    p.j.ganaderia.estiercol = 2500.0
    ga.apilar_compost()
    assert oidos[-1] == "compost_horca"
    assert not set(oidos) & set(RESERVA), oidos


@pytest.mark.parametrize("receta, sonido, crudo", [("cuero", "curtir_piel", "piel_vaca"), ("zalea", "curtir_piel", "piel_oveja"),
                                                   ("madejas", "hilar_rueca", "lana"), ("manta", "hilar_rueca", "lana"),
                                                   ("tarros_miel", "envasar_miel", "miel")])
def test_el_obrador_curte_hila_y_envasa_con_su_sonido(robot, monkeypatch, receta, sonido, crudo):
    p = _granja(robot)
    ai = p.sis.agroindustria
    p.j.agroindustria.obrador = 3
    p.j.agroindustria.crudo = {crudo: 20}
    oidos = _oido(p, monkeypatch)
    ai.elaborar(A.receta(receta))
    assert oidos[-1] == sonido and p.j.agroindustria.crudo.get(crudo, 0) < 20


def test_sifonar_el_gasoleo_suena_a_goma_y_bidon(robot, monkeypatch):
    p = partida(robot, dinero=1000)
    p.j.banco = 5000
    _ir(robot, p, "vs_cooperativa")
    oidos = _oido(p, monkeypatch)
    g = next(x for x in CK.GOLPES if x["id"] == "robo_gasoil")
    assert "gasóleo" in p.sis.campo_crimen.golpe(g, Azar(0.99))
    assert "sifonar_gasoil" in oidos and "repostar" not in oidos


def test_el_aviso_de_la_cooperativa_toca_la_campana(robot, monkeypatch):
    p = partida(robot, dinero=1000)
    p.cfg["emergencias_campo"] = "normal"
    p.dia = next(d for d in range(1, 60) if ocio.estacion(p, d)[0] == "verano")
    p.lluvia = False
    _ir(robot, p, "vs_cooperativa")
    oidos = _oido(p, monkeypatch)
    ec = p.sis.emergencias_campo
    ec._al_dia(azar=Azar(0.0))
    assert ec.aviso() is not None and oidos == ["aviso_emergencia_campo"]


def test_cada_maquina_suena_con_su_motor(robot, monkeypatch):
    p = _granja(robot)
    p.cfg["maquinaria_campo"] = "normal"
    p.j.banco = 5000
    mq = p.sis.maquinaria_campo
    oidos = _oido(p, monkeypatch)
    mq.comprar("tractor")
    assert oidos[-1] == "motor_tractor"
    mq.comprar("cosechadora")
    assert oidos[-1] == "motor_cosechadora"
    mq.repostar("cosechadora")
    assert abs(mq.horas_cosechar(3) - 3 * M.AJ("cosecha_horas_pct") / 100.0) < 1e-6 and oidos[-1] == "motor_cosechadora"


def test_sin_sonido_en_los_datos_no_suena_nada_y_no_falla(robot, monkeypatch):
    p = _granja(robot)
    oidos = _oido(p, monkeypatch)
    monkeypatch.setitem(AP.AJ.l, "sonidos_colmena", [])
    assert p.sis.apicultura.montar()
    assert oidos[-1] == ""
    monkeypatch.setitem(M.modelo("cosechadora"), "sonido", "")
    p.cfg["maquinaria_campo"] = "normal"
    p.sis.maquinaria_campo.comprar("cosechadora")
    assert oidos[-1] == "motor_tractor"                             # sin su motor en los datos, el del tractor
