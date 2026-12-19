"""Los cuatro sonidos del pelo y la ropa (1.8.9): el peine, el secador de la peluquería, zurcir y donar ropa. Están en el
pack de serie, en los cuatro packs de data/sonidos y en los tres componentes (Genny, Modelado físico y Alquimia), con su
ficha en el catálogo, no pitan con auriculares, y peinarse, lavar y peinar, el repaso, zurcir, los arreglos de costura y
donar los usan donde antes sonaba uno de reserva (la brocha, la maquinilla, las tijeras y la bolsa de basura), con el
nombre en sus datos y su campo en el editor."""
import json
import os

import numpy as np
import pygame
import pytest

from juego import catalogo_sonidos as cat, menus_juego, rutas, sintesis, sintesis_cuidados, vestuario, vida_protagonista as V, vida_sigue as VS
from juego.ciudad_viva import Escena
from pruebas.ayudas import al_juego, elegir, partida

NUEVOS = ("peine_pelo", "secador_pelo", "zurcir_ropa", "ropa_donar")
RESERVA = ("maquillaje_brocha", "maquinilla_pelo", "tijeras_pelo", "basura_bolsa")
PACKS = [os.path.join(rutas.base(), "data", "sonidos", n) for n in ("por_defecto", "alternativo", "envolvente", "realista", "retro")]
PACKS += [os.path.join(rutas.base(), "componentes_extra", n, "pack") for n in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia")]


def _oido(p, monkeypatch):
    """Lo que suena en la partida y en las escenas (que suenan por la aplicación), en orden, sin dejar de sonar de verdad."""
    oidos = []
    for dueno in (p, p.app):
        original = dueno.son

        def son(nombre, *a, _original=original, **kw):
            oidos.append(nombre)
            return _original(nombre, *a, **kw)
        monkeypatch.setattr(dueno, "son", son)
    return oidos


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    robot.frames(1)
    return l


def _vivir(robot, tope=60):
    for _ in range(tope):
        if isinstance(robot.app.pila[-1], Escena):
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
            continue
        return
    raise AssertionError("La escena no acaba")


def _ropa_gastada(p, g=90.0):
    pr = next(x for x in vestuario._datos(p, "prendas") if x.get("precio") and vestuario.grada.en_tienda(x, p.lugares["ropa_pb"])
              and not vestuario.grada.es_de_aficion(x))
    nombre = pr["nombre"].lower()
    v = vestuario.vestuario(p)
    if nombre not in v["prendas"]:
        v["prendas"].append(nombre)
    p.mv()["ropa"][nombre] = {"m": {}, "g": g}
    return pr, nombre


def test_estan_en_todos_los_packs_con_su_ficha():
    for n in NUEVOS:
        assert n in cat.FICHAS and len(cat.describir(n)) > 40, n
        assert not sintesis.es_bucle(n), n
        for carpeta in PACKS:
            assert os.path.exists(os.path.join(carpeta, n + ".flac")), (carpeta, n)


def test_suenan_lo_que_deben_y_sin_agudos_que_piten():
    s = sintesis_cuidados._sonidos_cuidados()
    assert set(s) == set(NUEVOS)
    duraciones = {"peine_pelo": (1.8, 2.2), "secador_pelo": (3.6, 4.4), "zurcir_ropa": (2.7, 3.3), "ropa_donar": (1.8, 2.2)}
    for n, x in s.items():
        x = np.asarray(x, dtype=float)
        lo, hi = duraciones[n]
        assert lo <= len(x) / sintesis.SR <= hi, n
        assert np.isfinite(x).all() and 0.4 <= np.max(np.abs(x)) <= 0.75, n                # suaves, para auriculares
        espectro = np.abs(np.fft.rfft(x)) ** 2
        f = np.fft.rfftfreq(len(x), 1.0 / sintesis.SR)
        assert espectro[f > 8000].sum() / espectro.sum() < 0.03, n                       # nada que pite


def test_los_nombres_van_en_los_datos_con_su_campo_en_el_editor():
    with open(os.path.join(rutas.DATOS, "vida_protagonista.json"), encoding="utf-8") as f:
        vp = json.load(f)["vida_protagonista"][0]
    assert vp["sonidos_peinarse"] == ["peine_pelo"] and vp["sonidos_secador"] == ["secador_pelo"]
    with open(os.path.join(rutas.DATOS, "mente_vida.json"), encoding="utf-8") as f:
        ro = json.load(f)["ropa_olor"][0]
    assert ro["sonidos_zurcir"] == ro["sonidos_arreglo"] == ["zurcir_ropa"] and ro["sonidos_donar"] == ["ropa_donar"]
    assert V.AJ.lista("sonidos_peinarse") == ["peine_pelo"] and VS.AJR.lista("sonidos_donar") == ["ropa_donar"]
    from editor import esquema
    for esq, clave in (("ajuste_vida_prot", "sonidos_peinarse"), ("ajuste_vida_prot", "sonidos_secador"),
                       ("ajuste_ropa", "sonidos_zurcir"), ("ajuste_ropa", "sonidos_arreglo"), ("ajuste_ropa", "sonidos_donar")):
        campo = next(c for c in esquema.ESQUEMAS[esq]["campos"] if c["k"] == clave)
        assert campo.get("ref") == "sonido" and campo["t"] == "refs", (esq, clave)


@pytest.mark.parametrize("genero", ["h", "m"])
def test_peinarte_en_casa_suena_al_peine(robot, monkeypatch, genero):
    p = partida(robot)
    p.j.genero = genero
    oidos = _oido(p, monkeypatch)
    p.vp()["despeinado"] = "dormir"
    p.sis.peinado.peinarse()
    assert oidos[-1] == "peine_pelo" and not p.sis.peinado.despeinado()


def test_en_la_peluqueria_suenan_el_secador_y_el_peine(robot, monkeypatch):
    p = partida(robot, dinero=500)
    l = _ir(robot, p, "ropa_pb")
    est = V.de_lista(V.ESTUDIOS, "peluqueria_carmela")
    oidos = _oido(p, monkeypatch)
    p.sis.peinado.lavar_y_peinar(est, l.nombre)
    _vivir(robot)
    assert "secador_pelo" in oidos and "maquinilla_pelo" not in oidos
    del oidos[:]
    p.sis.peinado.repaso(est, l.nombre)
    _vivir(robot)
    assert "peine_pelo" in oidos and "maquillaje_brocha" not in oidos
    al_juego(robot)


def test_zurcir_arreglar_y_donar_con_su_sonido(robot, monkeypatch):
    p = partida(robot, dinero=1000)
    pr, nombre = _ropa_gastada(p)
    otra = next(x["nombre"].lower() for x in vestuario._datos(p, "prendas") if x["nombre"].lower() != nombre)
    vestuario.vestuario(p)["prendas"].append(otra)
    p.j.ropa = otra
    oidos = _oido(p, monkeypatch)
    ru = p.sis.ropa_usada
    ru.zurcir(nombre)
    assert oidos[-1] == "zurcir_ropa"
    p.mv()["ropa"][nombre]["g"] = 90.0
    _ir(robot, p, "sl_ropa")
    ok, _txt = ru.arreglar(nombre)
    assert ok and oidos[-1] == "zurcir_ropa"
    l = _ir(robot, p, "comedor_social")
    menus_juego.lugar(p, l)
    elegir(robot, "Donar ropa que ya no usas")
    elegir(robot, pr["nombre"])
    assert nombre not in vestuario.vestuario(p)["prendas"] and "ropa_donar" in oidos
    assert not set(RESERVA) & set(oidos), oidos
    al_juego(robot)


def test_sin_sonido_en_los_datos_no_suena_nada_y_no_falla(robot, monkeypatch):
    p = partida(robot)
    oidos = _oido(p, monkeypatch)
    monkeypatch.setitem(V.AJ.l, "sonidos_peinarse", [])
    p.vp()["despeinado"] = "dormir"
    assert p.sis.peinado.peinarse()
    assert oidos[-1] == ""
