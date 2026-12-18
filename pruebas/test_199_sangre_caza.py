"""Rastro de sangre: la pieza herida deja un rastro que ayuda al día siguiente no, solo el mismo día (1.8.8)."""
from juego import mundo as M, rastreo_caza as R
from editor import esquema
from pruebas.test_196_caza_mayor import _partida
from pruebas.test_192_rastreo_caza import _Fijo


def test_la_sangre_sube_la_probabilidad_solo_ese_dia(robot):
    p = _partida(robot)
    b = p.sis.rastreo_caza
    base = b.prob_exito(False, "jabali")
    assert not b.sangre_hoy("jabali")
    b.marcar_sangre("jabali")
    assert b.sangre_hoy("jabali")
    assert b.prob_exito(False, "jabali") > base
    assert b.prob_exito(False, "ciervo") == base
    p.dia += 1
    assert not b.sangre_hoy("jabali")
    assert b.prob_exito(False, "jabali") == base


def test_el_rastro_con_sangre_lo_dice(robot):
    p = _partida(robot)
    b = p.sis.rastreo_caza
    ident = b.presas_legales()[0]["id"]
    b.marcar_sangre(ident)
    texto = b.intentar_rastro(ident, rng=_Fijo(0.0))
    assert "Sigues el rastro" in texto and "sangre seca" in texto


def test_datos_editor_y_guardado(robot):
    d = M.cargar_datos(con_mods=False, traducir=False)
    serie = d["rastreo_caza"][0]
    assert R.AJ.entero("rastreo_sangre") == 15
    assert "rastreo_sangre" in serie
    campos = {c["k"] for c in esquema.ESQUEMAS["ajuste_rastreo_caza"]["campos"]}
    assert "rastreo_sangre" in campos
    p = _partida(robot)
    b = p.sis.rastreo_caza
    b.marcar_sangre("jabali")
    j2 = type(p.j)()
    j2.de_dict(p.j.a_dict())
    assert j2.rastreo_caza.sangre == {"jabali": p.dia}