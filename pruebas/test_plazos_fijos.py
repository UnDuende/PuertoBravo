"""Issue 258: los plazos fijos del banco. Se firman en el banco con el teclado, pagan sus intereses a la cuenta cada mes,
cada trimestre o al año del juego con su retención, vencen y se cobran o se renuevan, y romperlos antes cuesta una
penalización. Con su opción (realistas, generosos, no), sus datos, su editor y fuera de los servidores en línea."""
import json
import os

import pygame

from juego import config, menus_lugares, opciones_dep, plazos_fijos as PF, rutas
from juego.ganaderia import dias_ano
from ayudas import partida, elegir, al_juego, texto
from ayudas.menus import cambiar_opcion


def _al_banco(robot, banco=0, dinero=0, **opciones):
    p = partida(robot, dinero=dinero, **opciones)
    p.j.banco = banco
    menus_lugares.banco(p, p.lug("banco"))
    return p


def _escribir(robot, texto):
    for ch in texto:
        robot.tecla(ord(ch), unicode=ch)
    robot.tecla(pygame.K_RETURN)


def _dias(robot, p, n):
    for _ in range(n):
        p.pasar_horas(24)
        robot.frames(1)


# ====================================================================== la opción, los datos y el editor
def test_la_opcion_los_datos_el_editor_y_en_linea(robot):
    assert config.POR_DEFECTO["plazos_fijos"] == "realistas"
    assert config.OPCIONES["plazos_fijos"] == ["realistas", "generosos", "no"]
    assert "plazos_fijos" in opciones_dep.FOTO
    robot.nueva_partida()
    c = cambiar_opcion(robot, "plazos_fijos")
    assert "Vida, reputación" in c.seccion and "trimestre" in c.ayuda and "doceava parte del año" in c.ayuda and "servidor" in c.ayuda
    with open(os.path.join(rutas.DATOS, "evolucion.json"), encoding="utf-8") as f:
        d = json.load(f)["plazos_fijos"][0]
    assert set(d) == set(PF.AJ._n) | set(PF.AJ._l) | {"id"}
    from editor import esquema
    assert any(s[0] == "plazos_fijos" for s in esquema.SECCIONES)
    assert set(PF.AJ._n) | set(PF.AJ._l) <= {cp["k"] for cp in esquema.ESQUEMAS["ajuste_plazos_fijos"]["campos"]}
    with open(os.path.join(rutas.DATOS, "contenido_en_linea.json"), encoding="utf-8") as f:
        nunca = json.load(f)["nunca_en_linea"]
    assert next(x for x in nunca if x["id"] == "plazos_fijos")["motivo"]


# ====================================================================== firmar en el banco
def test_se_firma_en_el_banco_con_el_teclado(robot):
    p = _al_banco(robot, banco=60000)
    elegir(robot, "Plazos fijos: ninguno")
    elegir(robot, "Firmar un plazo fijo")
    _escribir(robot, "50000")
    elegir(robot, "A 3 años: el 4 por ciento al año")
    elegir(robot, "Intereses cada trimestre: el 3,9 por ciento al año")
    pf = p.j.plazos_fijos.lista
    assert len(pf) == 1 and pf[0]["capital"] == 50000 and pf[0]["anos"] == 3 and pf[0]["pago"] == "trimestral" and pf[0]["tasa"] == 3.9
    assert p.j.banco == 10000
    assert "Firmas un plazo fijo de 50000 euros a 3 años al 3,9 por ciento al año. Los intereses irán a tu cuenta cada trimestre" in robot.dicho()
    m = robot.app.pila[-1]
    assert m.titulo == "Plazos fijos" and any("vence dentro de 84 días" in texto(o) for o in m.opciones)


def test_no_se_firma_sin_dinero_en_la_cuenta_ni_por_encima_de_los_topes(robot):
    p = _al_banco(robot, banco=500, dinero=900000)
    s = p.sis.plazos_fijos
    assert "No tienes tanto en la cuenta" in s.por_que_no(5000)            # el efectivo no vale: no se salta el tope de ingresos
    assert "de menos de 1000 euros" in s.por_que_no(900)
    p.j.banco = 1000000
    assert s.contratar(150000, 1, "anual")[0]
    assert "te caben 50000 euros más" in s.por_que_no(60000)
    for _ in range(4):
        assert s.contratar(10000, 1, "anual")[0]
    assert "Ya tienes 5 plazos fijos" in s.por_que_no(1000)
    assert p.j.banco == 1000000 - 190000


# ====================================================================== los intereses, el vencimiento y cobrar
def test_paga_cada_trimestre_con_la_retencion_y_al_vencer_se_cobra(robot):
    p = _al_banco(robot, banco=40000)
    s = p.sis.plazos_fijos
    ok, _ = s.contratar(40000, 1, "trimestral")                    # 2,9 por ciento al año: 290 euros brutos por trimestre
    assert ok and dias_ano() == 28
    pf = p.j.plazos_fijos.lista[0]
    _dias(robot, p, 6)
    assert pf["cobrado"] == 0
    _dias(robot, p, 1)                                              # un trimestre es una estación: 7 días
    assert pf["cobrado"] == 246                                     # 290 menos el 15 por ciento, sin céntimos
    assert "Tu plazo fijo de 40000 euros te ha dado 246 euros de intereses, ya descontada la retención." in robot.dicho()
    _dias(robot, p, 21)
    assert pf["cobrado"] == 986 and pf["vencido"]                 # los cuatro trimestres: 1160 menos la retención
    assert "Ha vencido tu plazo fijo de 40000 euros. Pasa por el banco a cobrarlo o a renovarlo." in " | ".join(robot.app.voz.registro)
    _dias(robot, p, 3)
    assert pf["cobrado"] == 986                                     # vencido, ya no da nada
    al_juego(robot)
    antes = p.j.banco
    menus_lugares.banco(p, p.lug("banco"))
    elegir(robot, "Plazos fijos: 1, con 40000 euros")
    elegir(robot, "40000 euros a un año", contiene=True)
    elegir(robot, "Cobrarlo")
    assert p.j.banco == antes + 40000 and not p.j.plazos_fijos.lista
    assert "Cobras tu plazo fijo: vuelven a tu cuenta 40000 euros." in robot.dicho()


def test_cada_mes_es_la_doceava_parte_del_ano(robot):
    p = _al_banco(robot, banco=12000)
    s = p.sis.plazos_fijos
    s.contratar(12000, 2, "mensual")                                 # 3,5 - 0,2 = 3,3 por ciento: 33 euros brutos al mes
    pf = p.j.plazos_fijos.lista[0]
    assert pf["tasa"] == 3.3
    _dias(robot, p, 28)                                             # un año del juego: doce meses
    assert pf["cobrado"] == 336 and not pf["vencido"]              # 396 euros brutos al año, menos la retención
    _dias(robot, p, 2)                                              # dos días después, el primer mes del segundo año aún no
    assert pf["cobrado"] == 336
    _dias(robot, p, 1)
    assert pf["cobrado"] == 364                                     # trece meses: 429 brutos


# ====================================================================== romperlo antes de tiempo
def test_romperlo_antes_cuesta_la_penalizacion_y_pide_confirmacion(robot):
    p = _al_banco(robot, banco=20000)
    s = p.sis.plazos_fijos
    s.contratar(20000, 5, "anual")                                   # 5 por ciento: seis meses de intereses son 500 euros
    assert p.j.banco == 0
    robot.app.cerrar(robot.app.pila[-1])
    menus_lugares.banco(p, p.lug("banco"))
    elegir(robot, "Plazos fijos: 1, con 20000 euros")
    elegir(robot, "20000 euros a 5 años", contiene=True)
    elegir(robot, "Romperlo antes de tiempo: te cuesta 500 euros y vuelven a tu cuenta 19500 euros")
    robot.tecla(pygame.K_RETURN)                                    # Intro sin moverse: «No, lo dejo como está»
    assert p.j.plazos_fijos.lista and p.j.banco == 0
    elegir(robot, "Romperlo antes de tiempo", contiene=True)
    elegir(robot, "Sí, romperlo")
    assert p.j.banco == 19500 and not p.j.plazos_fijos.lista
    assert "El banco se queda 500 euros de penalización y vuelven a tu cuenta 19500 euros." in robot.dicho()


# ====================================================================== generosos, no y en línea
def test_generosos_no_y_en_un_servidor(robot):
    p = _al_banco(robot, banco=30000, plazos_fijos="generosos")
    s = p.sis.plazos_fijos
    s.contratar(10000, 1, "anual")
    pf = p.j.plazos_fijos.lista[0]
    assert pf["tasa"] == 4.5 and PF.penalizacion(p, pf) == int(round(10000 * 0.045 * 0.5 * 0.5))
    p.cfg["plazos_fijos"] = "no"
    assert PF.penalizacion(p, pf) == 0 and "no ofrece plazos fijos" in s.por_que_no(5000)
    _dias(robot, p, 1)
    assert not p.j.plazos_fijos.lista and p.j.banco >= 30000      # se devuelve entero, sin penalización
    assert "El banco ya no ofrece plazos fijos: te devuelve a la cuenta 10000 euros, sin penalización." in " | ".join(robot.app.voz.registro)
    assert s.opciones_banco() == []
    p.cfg["plazos_fijos"] = "realistas"
    assert s.opciones_banco()
    p.en_servidor = True
    try:
        assert s.opciones_banco() == [] and not s.contratar(5000, 1, "anual")[0]
    finally:
        p.en_servidor = False
