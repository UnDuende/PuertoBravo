"""Los sucesos que duran varios días (sucesos_fases.py) y las acciones de los sitios escritas en los datos (acciones_lugar.py)."""
import json
import os

import pytest

from juego import acciones_lugar as AL, config, contenido, entidades, menus_lugar, oficios_jugados, opciones_dep, rutas, sucesos_fases as SF, vigia
from juego.menus import Menu
from ayudas import al_juego, elegir, partida, texto
from ayudas.menus import cambiar_opcion


def _suceso(*fases, **mas):
    return dict({"id": "prueba", "nombre": "Prueba", "fases": list(fases)}, **mas)


@pytest.fixture
def datos(monkeypatch):
    """datos(sucesos, acciones): pone esos en vez de los de serie, solo en esta prueba."""
    def poner(sucesos=(), acciones=()):
        monkeypatch.setitem(SF._DATOS, "sucesos", {s["id"]: s for s in sucesos})
        monkeypatch.setitem(AL._DATOS, "acciones", list(acciones))
    return poner


def _dia(p, n=1):
    for _ in range(n):
        p.dia_nuevo(p.dia + 1)


def _en(p, tipo):
    return next(l for l in p.lugares.values() if l.tipo == tipo and l.mapa == p.mundo.id)


# ====================================================================== los datos y las opciones
def test_opciones_datos_y_editor(robot):
    from editor import modelo
    assert config.OPCIONES["sucesos_fases"][0] == config.POR_DEFECTO["sucesos_fases"] == "normales"
    assert config.POR_DEFECTO["acciones_lugar"] is True
    assert {"sucesos_fases", "sucesos_fases_efecto", "acciones_lugar"} <= set(opciones_dep.FOTO)
    assert contenido.SISTEMAS["sucesos_fases"] == contenido.SISTEMAS["acciones_lugar"] == "reglas"
    with open(os.path.join(rutas.DATOS, "reglas_mundo.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["ajuste_reglas_mundo"][0]) == set(SF.AJ._n) | set(SF.AJ._l) | {"id"}
    sonidos = {os.path.splitext(n)[0] for n in os.listdir(rutas.SONIDOS)}
    for x in [f for s in d["sucesos_fases"] for f in s["fases"]] + d["acciones_lugar"]:
        assert x["sonido"] in sonidos, x["sonido"]
    # lo de serie pasa el Comprobar, y abrirlo y guardarlo en el editor no lo cambia
    mod = modelo.Mod.desde_crudo(dict(d, info={"nombre": "x"}))
    errores, _ = modelo.comprobar(mod, modelo.Catalogo())
    assert not errores
    for clave, esq in (("sucesos_fases", "suceso_fases"), ("acciones_lugar", "accion_lugar")):
        for x in d[clave]:
            vuelta = modelo.empaquetar(esq, modelo.desempaquetar(esq, x))
            assert vuelta["id"] == x["id"] and len(vuelta.get("fases", [])) == len(x.get("fases", [])) and vuelta.get("hacer") == x.get("hacer")


# ====================================================================== los sucesos
def test_un_suceso_empieza_empeora_y_acaba(robot, datos):
    datos([_suceso({"nombre": "uno", "dias": 1, "texto": "Empieza la prueba.", "mientras": [{"que": "negocios", "valor": -50}, {"que": "comida", "valor": 20}, {"que": "patrullas", "valor": 2}]},
                   {"nombre": "dos", "dias": 2, "texto": "Empeora la prueba.", "hacer": [{"que": "stat", "dato": "entra", "valor": 1}], "cada_dia": [{"que": "stat", "dato": "cada", "valor": 1}]},
                   probabilidad=100, texto_fin="Acaba la prueba.")])
    p = partida(robot)
    vistos = []
    p.eventos.escuchar("evento", lambda cual, datos=None: vistos.append(cual) if cual in vigia.EVENTOS else None)
    comida = p.mercado("comida")
    _dia(p)
    assert "Empieza la prueba." in robot.dicho() and p.sis.fases.fase("prueba") == 1
    assert p.sis.mundo_vida.factor_negocios() == 0.5 and p.mercado("comida") == pytest.approx(comida * 1.2) and p.mc_patrullas() == 2
    assert "Prueba: uno." in p.dia_txt()
    assert any("Empieza la prueba." in n["t"] for n in p.j.movil_vivo.notifs)
    _dia(p)
    assert "Empeora la prueba." in robot.dicho() and p.sis.fases.fase("prueba") == 2 and p.j.stats["entra"] == 1 and "cada" not in p.j.stats
    assert p.sis.mundo_vida.factor_negocios() == 1.0 and p.mc_patrullas() == 0
    _dia(p)
    assert p.j.stats["cada"] == 1
    _dia(p)
    assert "Acaba la prueba." in robot.dicho() and p.sis.fases.fase("prueba") == 0 and p.dia_txt() == ""
    assert [v for v in vistos if v.startswith("suceso")] == ["suceso_empieza", "suceso_fase", "suceso_fase", "suceso_acaba"]


def test_las_opciones_y_la_intensidad(robot, datos):
    datos([_suceso({"nombre": "uno", "dias": 5, "texto": "Empieza.", "mientras": [{"que": "negocios", "valor": -20}]}, probabilidad=100)])
    p = partida(robot, sucesos_fases="no")
    _dia(p)
    assert not p.j.sucesos_fases.activos
    p.cfg["sucesos_fases"] = "normales"
    _dia(p)
    assert p.sis.fases.factor("negocios") == pytest.approx(0.8)
    p.cfg["sucesos_fases_efecto"] = "suave"
    assert p.sis.fases.factor("negocios") == pytest.approx(0.9)
    p.cfg["sucesos_fases_efecto"] = "nada"
    assert p.sis.fases.factor("negocios") == 1.0
    p.cfg["sucesos_fases_efecto"] = "normal"
    p.cfg["sucesos_fases"] = "no"
    assert p.sis.fases.factor("negocios") == 1.0 and p.dia_txt() == ""


def test_la_sequia_es_una_sola_con_la_del_campo_y_acaba_lloviendo(robot):
    p = partida(robot, desastres_campo="normal")
    p.lluvia = False
    agua = p.j.agua_campo
    assert p.sis.fases.empezar("sequia") and p.sis.fases.seco() and not agua.sequia
    p.sis.fases._entrar("sequia", 1)
    assert agua.sequia and agua.sequia_suceso
    dotacion = agua.dotacion
    p.sis.fases._entrar("sequia", 2)
    assert agua.sequia and agua.dotacion == dotacion              # no se recorta dos veces
    assert not any(SF_lluvioso(p, i) for i, _ in p.cl_posibles())
    p.sis.fases._entrar("sequia", 3)
    assert p.lluvia and not agua.sequia and not p.sis.fases.seco()


def SF_lluvioso(p, ident):
    from juego.clima import TIEMPOS
    return bool(TIEMPOS[ident]["lluvia"])


def test_al_apagar_los_sucesos_la_sequia_del_campo_no_se_queda(robot):
    p = partida(robot, desastres_campo="normal")
    p.sis.fases.empezar("sequia")
    p.sis.fases._entrar("sequia", 1)
    assert p.j.agua_campo.sequia
    p.cfg["sucesos_fases"] = "no"
    p.sis.fases._al_evento("dia", {})
    assert not p.j.agua_campo.sequia


def test_la_gripe_se_contagia_salvo_a_quien_se_vacuna(robot, datos):
    fase = {"nombre": "uno", "dias": 9, "texto": "Gripe.", "mientras": [{"que": "contagio", "dato": "gripe", "valor": 100, "salvo_marca": "vacuna"}]}
    datos([_suceso(fase)])
    p = partida(robot, enfermedades="normales")
    p.sis.fases.empezar("prueba")
    p.j.reglas_mundo.marcas["vacuna"] = "si"
    p.sis.fases._contagiar()
    assert not p.j.salud_vida.enferma
    p.j.reglas_mundo.marcas.clear()
    p.sis.fases._contagiar()
    assert p.j.salud_vida.enferma["id"] == "gripe"


def test_se_guarda_y_un_mod_que_ya_no_esta_no_rompe(robot, datos):
    datos([_suceso({"nombre": "uno", "dias": 2, "texto": "Empieza.", "mientras": [{"que": "negocios", "valor": -50}]})])
    p = partida(robot)
    p.sis.fases.empezar("prueba")
    guardado = json.loads(json.dumps(p.j.sucesos_fases.a_dict()))
    otro = entidades.EstadoSucesosFases()
    otro.de_dict(guardado)
    assert otro.activos == p.j.sucesos_fases.activos
    datos([])
    _dia(p, 3)
    assert p.sis.fases.factor("negocios") == 1.0 and p.dia_txt() == ""


def test_una_regla_empieza_un_suceso_y_lo_mira(robot, datos):
    datos([_suceso({"nombre": "uno", "dias": 2, "texto": "Empieza."})])
    p = partida(robot)
    c = {"que": "fase", "dato": "prueba", "op": ">=", "valor": 1}
    assert not p.sis.reglas.cumple(c)
    p.sis.reglas.hacer([{"que": "suceso", "valor": "prueba"}])
    assert p.sis.reglas.cumple(c)
    p.sis.reglas.hacer([{"que": "acaba_suceso", "valor": "prueba"}])
    assert not p.sis.reglas.cumple(c)
    p.sis.reglas.hacer([{"que": "suceso", "valor": "prueba"}])
    assert not p.sis.reglas.cumple(c)                             # el mismo día no vuelve a empezar


def test_reputacion_con_los_grupos_que_ya_hay(robot):
    p = partida(robot)
    banda = "Los Prueba"
    p.sis.reglas.hacer([{"que": "rep_banda", "dato": banda, "valor": 40}])
    assert p.rep_banda(banda) == 40 and p.sis.reglas.cumple({"que": "rep_banda", "dato": banda, "op": ">=", "valor": 30})
    p.sis.reglas.hacer([{"que": "confianza_barrio", "valor": 5}])
    assert p.sis.reglas.cumple({"que": "confianza_barrio", "op": ">", "valor": 0})


# ====================================================================== las acciones de los sitios
ACCION = {"id": "a1", "texto": "Barrer la entrada", "tipo": "farmacia", "ayuda": "Se agradece.", "precio": 10, "horas": 2, "frecuencia": "dias", "espera_dias": 2,
          "sonido": "donativo", "mensaje": "Dejas la entrada como nueva.", "hacer": [{"que": "prestigio", "valor": 3}, {"que": "dinero", "valor": 50}]}


def test_la_accion_sale_en_su_sitio_y_se_hace_con_el_teclado(robot, datos):
    datos((), [ACCION])
    p = partida(robot, dinero=100, horarios=False)
    l = _en(p, "farmacia")
    assert not any("Barrer" in texto(o) for o in p.sis.acciones_lugar.opciones_lugar(_en(p, "hospital")))
    p.j.x, p.j.y = l.x, l.y
    p.reloj = 11 * 60.0
    robot.frames(1)
    menus_lugar.lugar(p, l)
    assert isinstance(robot.app.pila[-1], Menu)
    prestigio = p.j.ciudadania
    elegir(robot, "Barrer la entrada: 10 euros")
    assert "Dejas la entrada como nueva." in robot.dicho()
    assert p.j.dinero == 140 and p.j.ciudadania == prestigio + 3 and int(p.reloj // 60) == 13
    al_juego(robot)
    o = next(o for o in oficios_jugados.extras(p, l) if "Barrer" in texto(o))
    assert "Otra vez dentro de 2 días" in texto(o)
    ayuda = o.ayuda() if callable(o.ayuda) else o.ayuda
    assert "Cuesta 10 euros." in ayuda and "Lleva 2 horas." in ayuda and "una vez cada 2 días" in ayuda
    assert not p.sis.acciones_lugar.hacer(ACCION, l) and p.j.dinero == 140
    p.dia += 2
    assert p.sis.acciones_lugar.hacer(ACCION, l)


def test_una_sola_vez_condicion_motivo_y_opcion(robot, datos):
    una = dict(ACCION, id="a2", frecuencia="una_vez", texto="Firmar")
    cond = dict(ACCION, id="a3", texto="Con condición", si=[{"que": "banda", "op": ">=", "valor": 99}])
    datos((), [una, cond, dict(cond, id="a4", texto="Con motivo", motivo="Te falta gente")])
    p = partida(robot, dinero=1000)
    l = _en(p, "farmacia")

    def salen():
        return [texto(o) for o in p.sis.acciones_lugar.opciones_lugar(l)]
    assert salen() == ["Firmar: 10 euros", "Con motivo. Te falta gente"]
    assert p.sis.acciones_lugar.hacer(una, l)
    assert "Firmar: 10 euros" not in salen()
    p.dia += 50
    assert not p.sis.acciones_lugar.hacer(una, l)
    p.cfg["acciones_lugar"] = False
    assert salen() == []


def test_sin_dinero_no_se_hace_ni_se_gasta_la_vez(robot, datos):
    datos((), [ACCION])
    p = partida(robot, dinero=5)
    p.j.banco = 0
    assert not p.sis.acciones_lugar.hacer(ACCION, _en(p, "farmacia"))
    assert p.j.dinero == 5 and not p.j.acciones_lugar.ultima


def test_el_dinero_tiene_topes_tambien_con_reglas_encadenadas(robot, datos, monkeypatch):
    from juego import reglas as RG
    rica = dict(ACCION, precio=0, horas=0, hacer=[{"que": "dinero", "valor": 150}, {"que": "banco", "valor": 5000}])
    datos((), [dict(rica, id=f"r{n}") for n in range(4)])
    monkeypatch.setitem(RG._DATOS, "reglas", [{"id": "mas", "cuando": "accion_lugar", "hacer": [{"que": "dinero", "valor": 9999}]}])
    p = partida(robot, dinero=0)
    p.j.banco = 0
    l = _en(p, "farmacia")
    hechas = [p.sis.acciones_lugar.hacer(a, l) for a in AL.acciones()]
    assert hechas == [True, False, False, False]                  # la segunda daría menos de lo suyo: se dice, y no se gasta
    assert p.j.dinero + p.j.banco == SF.AJ("accion_tope")
    assert "bastante dinero" in robot.dicho()
    p.sis.reglas.hacer([{"que": "dinero", "valor": 500}])
    assert p.j.dinero + p.j.banco == SF.AJ("accion_tope") + 500   # fuera de una acción, las reglas dan lo que dicen


def test_las_de_serie_salen_con_su_suceso(robot):
    p = partida(robot, dinero=500)
    l = _en(p, "ong")
    assert not p.sis.acciones_lugar.opciones_lugar(l)
    p.sis.fases.empezar("sequia")
    p.sis.fases._entrar("sequia", 1)
    assert [texto(o) for o in p.sis.acciones_lugar.opciones_lugar(l)] == ["Comprar y repartir garrafas de agua: 25 euros"]


def test_las_opciones_se_cambian_desde_el_menu(robot):
    robot.nueva_partida()
    r = cambiar_opcion(robot, "sucesos_fases")
    assert r.antes == "normales" and r.despues == "pocos"
    assert cambiar_opcion(robot, "acciones_lugar").despues is False
    assert cambiar_opcion(robot, "sucesos_fases_efecto").despues == "suave"


# ====================================================================== el editor
def test_el_comprobar_dice_lo_que_no_existe():
    from editor import modelo
    mod = modelo.Mod.desde_crudo({"info": {"nombre": "x"},
                                  "sucesos_fases": [_suceso({"nombre": "u", "texto": "t", "dias": 1, "mientras": [{"que": "contagio", "dato": "peste_x", "valor": 5}]})],
                                  "acciones_lugar": [{"id": "z", "texto": "Z", "mensaje": "z", "frecuencia": "dias", "si": [{"que": "fase", "dato": "no_hay", "valor": 1}], "hacer": [{"que": "dinero", "valor": 9000}]}]})
    errores, avisos = modelo.comprobar(mod, modelo.Catalogo())
    assert any("peste_x" in e for e in errores) and any("no_hay" in e for e in errores) and any("tipo de sitio" in e for e in errores)
    assert any("no empezará nunca" in a for a in avisos) and any("9000" in a for a in avisos)
