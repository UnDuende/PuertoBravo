"""De agente, lo que sueltan los caídos es una prueba y el coche patrulla de las operaciones (policia_pruebas.py,
patrulla_operacion.py); y en la vida social, ir en el coche de quien te lleva es estar en persona, y atacarle tiene sus
consecuencias (encuentros.py, agresion_social.py). Lo pidió el foro.

Se juega como una persona: recoger del suelo (partida.recoger), la comisaría, el coche que se ataca (danar_vehiculo).
"""
import random

import pytest

from juego import agresion_social as AGS, config, encuentros, llevar_conocido as LL, opciones_dep, policia_equipo as EQ, recogida
from juego.entidades import Objeto
from juego.menus import Opcion

from pruebas.test_171_tanda5 import _agente
from pruebas.test_183_policia import datos_de_serie  # noqa: F401
from ayudas.menus import cambiar_opciones

OPCIONES = (("policia_pruebas", "pruebas", ["pruebas", "armas", "no"]), ("policia_patrulla_operacion", True, None),
            ("agresion_conocidos", "todo", ["todo", "sin_muertes", "no"]))


def test_las_opciones_nuevas(robot):
    hechos = cambiar_opciones(robot, [k for k, _v, _o in OPCIONES], con={"oficio_policia": True, "adultos": True, "pareja_familiar": True})
    for k, v, ops in OPCIONES:
        assert config.POR_DEFECTO[k] == v and k in opciones_dep.FOTO, k
        assert hechos[k].despues == (not v if ops is None else ops[1]), k
        assert hechos[k].ayuda, k
        if ops is not None:
            assert config.OPCIONES[k] == ops, k


# ====================================================================== de agente: las pruebas
def _de_servicio(robot):
    p = _agente(robot)
    assert p.ingresar_policia() and p.empezar_turno(p.lugares["comisaria"])
    return p


def _suelta(p, tipo, **kw):
    x, y = p.pos()
    o = Objeto(tipo, tr_nombre(tipo), x, y)
    o.tag = "botin"
    for k, v in kw.items():
        setattr(o, k, v)
    p.objetos.append(o)
    return o


def tr_nombre(tipo):
    return {"arma": "Arma en el suelo", "dinero": "Dinero en el suelo", "valor": "Algo en el suelo"}[tipo]


def test_de_servicio_lo_de_los_caidos_va_a_la_bolsa_de_pruebas(robot, datos_de_serie):
    p = _de_servicio(robot)
    j = p.j
    arma = next(a for a in p.armas_d if a not in j.armas and p.armas_d[a]["tipo"] == "fuego")
    dinero = j.dinero
    p.recoger(_suelta(p, "arma", arma=arma, valor=6))
    assert arma not in j.armas                                   # no es tuya
    p.recoger(_suelta(p, "dinero", valor=80))
    assert j.dinero == dinero                                    # ni el dinero
    p.recoger(_suelta(p, "valor", item="reloj", robado=True))
    assert not any(x["id"] == "reloj" for x in j.mochila)        # ni cuenta como robado en tu mochila
    assert [x["tipo"] for x in j.policia_pruebas.bolsa] == ["arma", "dinero", "objeto"]
    assert "comisaría" in robot.dicho()


def test_con_solo_las_armas_el_dinero_es_tuyo_y_sin_la_opcion_todo_como_antes(robot, datos_de_serie):
    p = _de_servicio(robot)
    j = p.j
    p.cfg["policia_pruebas"] = "armas"
    dinero = j.dinero
    p.recoger(_suelta(p, "dinero", valor=50))
    assert j.dinero == dinero + 50 and not j.policia_pruebas.bolsa
    p.cfg["policia_pruebas"] = "no"
    arma = next(a for a in p.armas_d if a not in j.armas and p.armas_d[a]["tipo"] == "fuego")
    p.recoger(_suelta(p, "arma", arma=arma, valor=6))
    assert arma in j.armas and not j.policia_pruebas.bolsa


def test_fuera_de_servicio_el_arma_es_tuya(robot, datos_de_serie):
    p = _agente(robot)
    assert p.ingresar_policia()
    arma = next(a for a in p.armas_d if a not in p.j.armas and p.armas_d[a]["tipo"] == "fuego")
    p.recoger(_suelta(p, "arma", arma=arma, valor=6))
    assert arma in p.j.armas and not p.j.policia_pruebas.bolsa


def test_al_desarmar_de_servicio_el_arma_es_una_prueba(robot, datos_de_serie):
    p = _de_servicio(robot)
    arma = next(a for a in p.armas_d if a not in p.j.armas and p.armas_d[a]["tipo"] == "fuego")
    assert p.sis.policia_pruebas.al_desarmar(arma)
    assert p.j.policia_pruebas.bolsa[-1]["id"] == arma and arma not in p.j.armas


def test_se_entregan_en_la_comisaria_con_gratificacion_y_merito(robot, datos_de_serie):
    p = _de_servicio(robot)
    j = p.j
    cada = EQ.AJ.entero("pruebas_por_servicio")
    for _ in range(cada):
        j.policia_pruebas.bolsa.append({"tipo": "arma", "id": "pistola", "nombre": "Pistola", "valor": 0})
    ops = p.sis.policia_pruebas.opciones_comisaria(Opcion)
    assert len(ops) == 1 and ops[0].ayuda
    dinero, servicios = j.dinero, j.stats.get("serv_policia", 0)
    ops[0].accion()
    assert not j.policia_pruebas.bolsa and j.policia_pruebas.entregadas == cada
    assert j.dinero == dinero + cada * EQ.AJ.entero("pruebas_paga_arma")
    assert j.stats["serv_policia"] == servicios + 1
    assert p.sis.policia_pruebas.opciones_comisaria(Opcion) == []


def test_la_bolsa_se_guarda_en_la_partida(robot):
    p = robot.nueva_partida()
    p.j.policia_pruebas.bolsa.append({"tipo": "objeto", "id": "reloj", "nombre": "un reloj", "valor": 150})
    d = p.j.a_dict()
    assert d["ppr_bolsa"] and "agresion_social" not in d and "ags_muertos" in d


# ====================================================================== de agente: el coche patrulla de las operaciones
def test_en_una_redada_te_dejan_un_coche_patrulla_y_lo_devuelves_en_la_comisaria(robot, datos_de_serie):
    from juego.agente import AJ as AG
    p = _agente(robot)
    assert p.ingresar_policia()
    p.j.stats["serv_policia"] = AG.entero("ascenso_cada") * 3
    c = p.lugares["comisaria"]
    p.j.x, p.j.y = p.mundo.punto_libre(c.x, c.y)
    assert p.pb_redada("Los Calaveras")
    v = p.sis.patrulla_operacion.v
    assert v is not None and v in p.vehiculos and v.modelo["id"] == "patrulla" and v.propio
    assert "coche patrulla" in " | ".join(robot.app.voz.registro)
    p.fallar_mision("prueba")
    p.sis.patrulla_operacion._al_tiempo(0.0, 0.1)
    assert not p.sis.patrulla_operacion.en_curso and v in p.vehiculos
    assert "comisaría" in robot.dicho()
    import math
    assert math.hypot(v.x - c.x, v.y - c.y) < 45, (v.x, v.y, c.x, c.y)
    p.sis.patrulla_operacion._al_tiempo(0.0, 0.1)
    assert v not in p.vehiculos                                  # aparcado junto a la comisaría y sin ti dentro: devuelto
    assert p.sis.patrulla_operacion.v is None


def test_sin_la_opcion_o_lejos_de_la_comisaria_no_hay_coche(robot, datos_de_serie):
    from juego.agente import AJ as AG
    p = _agente(robot, policia_patrulla_operacion=False)
    assert p.ingresar_policia()
    p.j.stats["serv_policia"] = AG.entero("ascenso_cada") * 3
    c = p.lugares["comisaria"]
    p.j.x, p.j.y = p.mundo.punto_libre(c.x, c.y)
    assert p.pb_redada("Los Calaveras")
    assert p.sis.patrulla_operacion.v is None


# ====================================================================== la vida social en su coche
def _social(robot, **opciones):
    p = robot.nueva_partida()
    base = dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", pareja_familiar=True, sin_policia=False)
    for k, v in dict(base, **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    return p


def _pareja(p, genero="m"):
    pers = next(x for x in p.dato_adulto("personas") if x.get("genero") == genero)
    r = p.relacion(pers["id"])
    r.update(afinidad=90, citas=10, estado="pareja")
    p.j.pareja = pers["id"]
    return pers, r


def _te_lleva(p, pers, monkeypatch, dentro=True):
    """Le pides que te lleve, en persona: su coche, aparcado al lado; y te subes."""
    monkeypatch.setattr(encuentros, "cara_a_cara", lambda _p, _x: True)
    monkeypatch.setattr(random, "random", lambda: 0.0)
    ok, _ = LL.pedir(p, pers, None)
    monkeypatch.undo()
    assert ok
    c = LL.es_suyo(p)
    v = c["veh"]
    if dentro:
        p.j.veh = v
        c["estado"] = "contigo"
    return c, v


@pytest.mark.parametrize("genero", ["m", "h"])
def test_en_su_coche_es_estar_en_persona(robot, monkeypatch, genero):
    p = _social(robot)
    pers, _ = _pareja(p, genero)
    p.j.x, p.j.y = 5.0, 5.0
    assert not encuentros.juntos(p, pers)
    c, v = _te_lleva(p, pers, monkeypatch)
    assert encuentros.juntos(p, pers) and encuentros.en_su_coche(p, pers)
    assert "coche" in encuentros.coche_txt(p, pers, "gesto")
    p.j.veh = None                                               # a pie, junto a su coche mientras te espera
    c["estado"] = "aqui"
    p.j.x, p.j.y = v.x + 2, v.y
    assert encuentros.juntos(p, pers) and not encuentros.en_su_coche(p, pers)
    p.j.x, p.j.y = v.x + 60, v.y
    assert not encuentros.juntos(p, pers)


def test_en_su_coche_la_ficha_deja_charlar_pero_no_bailar(robot, monkeypatch):
    from juego import menus_adultos
    p = _social(robot, adultos=True)
    pers, r = _pareja(p)
    _te_lleva(p, pers, monkeypatch)
    menus_adultos.vida_social(p, directo=pers["id"])
    ficha = p.app.pila[-1]
    textos = [o.texto for o in ficha.opciones]
    assert "Charlar un rato" in textos and "Llamarle por teléfono" not in textos      # en persona, no por teléfono
    afinidad = r["afinidad"]
    ficha.opciones[textos.index("Charlar un rato")].accion()
    assert r["afinidad"] > afinidad
    antes = len(robot.app.voz.registro)
    ficha.opciones[textos.index("Bailar juntos")].accion()
    dicho = " | ".join(robot.app.voz.registro[antes:])
    assert "coche" in dicho and "en persona" not in dicho
    antes = len(robot.app.voz.registro)
    ficha.opciones[textos.index("Darle un beso")].accion()
    assert "beso" in " | ".join(robot.app.voz.registro[antes:]).lower()


# ====================================================================== atacar su coche
def test_si_atacas_su_coche_y_sobrevive_te_tiene_miedo_y_te_denuncia(robot, monkeypatch):
    p = _social(robot)
    pers, r = _pareja(p)
    c, v = _te_lleva(p, pers, monkeypatch, dentro=False)
    c["estado"] = "aqui"
    p.j.x, p.j.y = v.x + 10, v.y
    monkeypatch.setattr(random, "random", lambda: 0.0)          # denuncia
    p._t_ultimo_ataque = p.t
    p.danar_vehiculo(v, 5)
    assert p.chofer is None and p.j.pareja == "" and r["estado"] == "ex"
    assert p.sis.agresion_social.le_teme(pers["id"])
    assert not LL.puede(p, pers["id"])[0] and not recogida.puede(p, pers["id"])
    assert p.j.puntos_busqueda > 0 or p.j.estrellas
    assert p.persona_social(pers["id"]) is not None              # sigue viva


def test_si_revienta_con_ella_dentro_muere_de_verdad(robot, monkeypatch):
    p = _social(robot)
    pers, r = _pareja(p, "h")                                    # vale igual si es un hombre
    c, v = _te_lleva(p, pers, monkeypatch, dentro=False)
    c["estado"] = "aqui"
    p.j.x, p.j.y = v.x + 10, v.y
    p._t_ultimo_ataque = p.t
    p.danar_vehiculo(v, 10000)
    assert pers["id"] in p.j.agresion_social.muertos
    assert p.persona_social(pers["id"]) is None and p.j.pareja == "" and p.chofer is None
    assert all(x["id"] != pers["id"] for x in p.dato_adulto("personas"))
    assert "dentro" in robot.dicho() or p.j.agresion_social.muertos


def test_sin_muertes_sale_con_vida(robot, monkeypatch):
    p = _social(robot, agresion_conocidos="sin_muertes")
    pers, _ = _pareja(p)
    c, v = _te_lleva(p, pers, monkeypatch, dentro=False)
    c["estado"] = "aqui"
    p.j.x, p.j.y = v.x + 10, v.y
    p._t_ultimo_ataque = p.t
    p.danar_vehiculo(v, 10000)
    assert not p.j.agresion_social.muertos and p.sis.agresion_social.le_teme(pers["id"])


def test_sin_la_opcion_o_sin_culpa_no_pasa_nada(robot, monkeypatch):
    p = _social(robot, agresion_conocidos="no")
    pers, _ = _pareja(p)
    c, v = _te_lleva(p, pers, monkeypatch, dentro=False)
    c["estado"] = "aqui"
    p.j.x, p.j.y = v.x + 10, v.y
    p._t_ultimo_ataque = p.t
    p.danar_vehiculo(v, 5)
    assert p.chofer is c and not p.sis.agresion_social.le_teme(pers["id"])
    p.cfg["agresion_conocidos"] = "todo"
    p._t_ultimo_ataque = -999.0                                  # un golpe que no es tuyo
    p.danar_vehiculo(v, 5)
    assert p.chofer is c and not p.sis.agresion_social.le_teme(pers["id"])
    p.j.veh = v                                                  # vas dentro: lo que le pase al coche no es cosa tuya
    c["estado"] = "contigo"
    p._t_ultimo_ataque = p.t
    p.danar_vehiculo(v, 5)
    assert p.chofer is c


def test_datos_y_editor():
    from editor.esquema import ESQUEMAS
    claves = {x["k"] for x in ESQUEMAS["ajuste_agresion_social"]["campos"]}
    assert set(AGS.AJ._n) | set(AGS.AJ._l) <= claves
    claves = {x["k"] for x in ESQUEMAS["ajuste_llevar_conocido"]["campos"]}
    assert {"metros_junto", "frases_coche_gesto", "frases_coche_noche"} <= claves
    claves = {x["k"] for x in ESQUEMAS["ajuste_policia_equipo"]["campos"]}
    assert {"pruebas_paga_arma", "frases_prueba_arma", "frases_patrulla_operacion"} <= claves
