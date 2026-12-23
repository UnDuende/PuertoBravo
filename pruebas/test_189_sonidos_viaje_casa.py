"""Los sonidos del viaje por carretera, de la casa, de las criptas y de los avisos del móvil: están en el pack de serie, en los
cuatro de data/sonidos y en los tres componentes (Genny, Modelado físico y Alquimia), con su ficha y su duración; no pitan con
auriculares ni hacen clic al empezar o al acabar, los que van en bucle empalman, y el juego y sus datos los usan."""
import json
import os

import numpy as np
import pytest

from juego import avisar, carretera_entorno as E, casa_limpia as CL, catalogo_sonidos as cat, cielo_ambiente, cocina_pasos, criptas_museo, rutas, sintesis
from juego import sintesis_viaje_casa, ventanilla_comida

DURACION = {"intermitente_rapido": 0.8, "suceso_sequia": 3.0, "suceso_marea_roja": 3.0, "vacuna": 1.5, "aviso_urgente": 0.8, "aviso_contestar": 0.6,
            "barrer_casa": 2.0, "fregar_suelo": 2.5, "quitar_polvo": 1.5, "fregar_platos": 2.5, "echar_sal": 0.3, "altavoz_ventanilla": 1.0,
            "hermanos_pelea": 2.0, "hermanos_juegan": 2.6, "bano_nino": 2.6, "puente_agua": 9.0, "puente_junta": 0.4, "tunel_dentro": 7.0,
            "tunel_boca": 0.8, "barrera_baja": 2.0, "barrera_sube": 2.0, "barrera_rota": 1.0, "tren_cruza": 7.0, "coche_pasa": 0.8,
            "limpiaparabrisas": 2.0, "cripta_losa": 0.4, "cripta_losa_cae": 1.0, "restaurar_frotar": 1.0, "restaurar_rompe": 0.6, "avion_cielo": 8.0}
BUCLES = {"intermitente_rapido", "puente_agua", "tunel_dentro", "tren_cruza", "limpiaparabrisas", "avion_cielo"}
PACKS = [os.path.join(rutas.base(), "data", "sonidos", n) for n in ("por_defecto", "alternativo", "envolvente", "realista", "retro")]
PACKS += [os.path.join(rutas.base(), "componentes_extra", n, "pack") for n in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia")]


def _nombre(carpeta):
    return os.path.basename(carpeta if not carpeta.endswith("pack") else os.path.dirname(carpeta))


def _datos(archivo):
    with open(os.path.join(rutas.DATOS, archivo), encoding="utf-8") as f:
        return json.load(f)


def _sonidos(x, clave="sonido"):
    """Todos los valores de esa clave en unos datos."""
    if isinstance(x, dict):
        return [v for k, v in x.items() if k == clave] + [s for v in x.values() for s in _sonidos(v, clave)]
    return [s for v in x for s in _sonidos(v, clave)] if isinstance(x, list) else []


def test_tienen_su_ficha_y_el_pack_de_serie_los_hace_con_su_duracion():
    s = sintesis_viaje_casa._sonidos_viaje_casa()
    assert set(s) == set(DURACION)
    for n, x in s.items():
        assert n in cat.FICHAS and len(cat.describir(n)) > 40, n
        assert sintesis.es_bucle(n) == (n in BUCLES), n
        assert abs(len(x) / sintesis.SR - DURACION[n]) <= 0.05, n
        assert np.isfinite(x).all() and 0.3 <= np.max(np.abs(x)) <= 0.75, n               # suaves, para auriculares


@pytest.mark.parametrize("carpeta", PACKS, ids=_nombre)
def test_en_cada_pack_ni_pitan_ni_hacen_clic_y_los_bucles_empalman(carpeta):
    for n, dura in DURACION.items():
        x = np.asarray(sintesis.leer_audio(os.path.join(carpeta, n + ".flac"), mono=True), dtype=float).ravel()
        dur, pico = len(x) / sintesis.SR, np.max(np.abs(x))
        assert 0.55 * dura <= dur <= 1.1 * dura, (n, dur)
        assert np.isfinite(x).all() and 0.12 <= pico <= 0.99 and abs(x.mean()) < 0.01, n
        e = np.abs(np.fft.rfft(x)) ** 2
        assert e[np.fft.rfftfreq(len(x), 1.0 / sintesis.SR) > 8000].sum() / e.sum() < 0.03, n
        if n in BUCLES:
            assert abs(x[0] - x[-1]) <= 1.5 * np.max(np.abs(np.diff(x))), n
        else:
            assert abs(x[0]) < 0.02 * pico and abs(x[-1]) < 0.02 * pico, n


@pytest.mark.parametrize("carpeta", PACKS, ids=_nombre)
def test_la_barrera_que_baja_no_es_la_que_sube(carpeta):
    baja, sube = (sintesis.leer_audio(os.path.join(carpeta, n + ".flac"), mono=True) for n in ("barrera_baja", "barrera_sube"))
    assert len(baja) != len(sube) or np.max(np.abs(np.asarray(baja, float) - np.asarray(sube, float))) > 0.05


def test_el_juego_y_sus_datos_los_usan():
    assert set(E.SONIDOS.values()) == {"puente_agua", "puente_junta", "tunel_dentro", "tunel_boca", "barrera_baja", "barrera_sube", "barrera_rota",
                                       "tren_cruza", "coche_pasa", "limpiaparabrisas"}
    assert avisar.TONOS["urgente"][0][0] == "aviso_urgente" and avisar.TONOS["contestar"][0][0] == "aviso_contestar"
    reglas, casa, comun, museos = (_datos(a) for a in ("reglas_mundo.json", "tiendas_casa.json", "vida_comun.json", "museos.json"))
    assert {"suceso_sequia", "suceso_marea_roja", "vacuna"} <= set(_sonidos(reglas))
    tareas = {t["id"]: t["sonido"] for t in casa["tareas_casa"]}
    assert [tareas[k] for k in ("barrer", "fregar", "polvo", "cocina")] == ["barrer_casa", "fregar_suelo", "quitar_polvo", "fregar_platos"]
    assert {t["id"]: t["sonido"] for t in CL.TAREAS} == tareas                                     # los de serie, iguales que los datos
    assert _sonidos(casa, "sonidos_sal") == [["echar_sal"]] and ["altavoz_ventanilla"] in _sonidos(casa, "sonidos_abrir")
    assert cocina_pasos.AJ.lista("sonidos_sal") == ["echar_sal"] and ventanilla_comida.AJ.lista("sonidos_abrir") == ["altavoz_ventanilla"]
    assert {"hermanos_pelea", "hermanos_juegan", "bano_nino"} <= set(_sonidos(comun))
    assert ["cripta_losa"] in _sonidos(museos, "sonidos") and ["cripta_losa_cae"] in _sonidos(museos, "sonidos_salta")
    assert criptas_museo.AJ.lista("sonidos_frotar") == ["restaurar_frotar"] and criptas_museo.AJ.lista("sonidos_estropeada") == ["restaurar_rompe"]
    aviones = {a["id"]: a for a in _datos("calle_cielo.json")["aparatos_cielo"]}
    assert aviones["avion_pasajeros"]["sonido"] == aviones["avion_carga"]["sonido"] == "avion_cielo"
    assert aviones["avion_carga"]["tono"] < aviones["avion_pasajeros"]["tono"]                      # el de carga, algo más grave
    assert {a["id"]: (a["sonido"], a["tono"]) for a in cielo_ambiente.SERIE} == {k: (a["sonido"], a["tono"]) for k, a in aviones.items()}
    assert "intermitente_rapido" in _sonidos(_datos("talleres.json"), "sonido_vista")
