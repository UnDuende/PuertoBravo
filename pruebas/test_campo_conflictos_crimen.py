"""Lo malo del campo (campo_conflictos.py y campo_crimen.py): los cuatreros se llevan tu ganado de verdad y el seguro paga,
el robo se denuncia en el cuartel y a veces se recupera, la guardia es una pelea con tu arma y tu gente, los jabalíes
estropean la parcela salvo con pastor eléctrico, robar ganado da dinero negro de verdad y si te pillan te buscan; la
protección y los sabotajes pagan en negro; el fraude al seguro agrario va con la opción del fraude al seguro y nunca en
línea; la ayuda inflada puede traer una inspección con su multa, su soborno caro y su denuncia si no se paga; los
anabolizantes pueden acabar en decomiso; y el dinero negro se blanquea por la granja solo hasta lo que explica tu ganado."""
from juego import campo_crimen as CK, huerto as HU, menus_juego, ocio
from ayudas import elegir, partida, texto
from ayudas.menus import cambiar_opcion
from test_campo_ganaderia import Azar


def _granja(robot, dinero=50000, **opciones):
    p = partida(robot, dinero=dinero, **opciones)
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


def test_los_cuatreros_se_llevan_ganado_el_seguro_paga_y_se_denuncia_en_el_cuartel(robot):
    p = _granja(robot)
    g, cc = p.sis.ganaderia, p.sis.campo_conflictos
    g.comprar_animal("vaca", 4)
    g.seguro()
    p.j.campo_conflictos.rastro = p.dia                        # ya los han visto rondar
    banco = p.j.banco
    cc._al_dia(dia=p.dia, azar=Azar(0.0, 0.5))                 # entran esa noche y se llevan dos
    assert g.adultos("vaca") == 2 and p.j.banco == banco + 2 * 980
    assert "cuatreros" in robot.dicho()
    l = _ir(robot, p, "vs_cuartel")
    menus_juego.lugar(p, l)
    elegir(robot, "Denunciar el robo de tu ganado")
    assert p.j.campo_conflictos.robo["denunciado"]
    p.j.campo_conflictos.robo["recupera"] = p.dia + 1          # la policía los encuentra al día siguiente
    p.dia += 1
    cc._al_dia(dia=p.dia, azar=Azar(0.99))
    assert g.adultos("vaca") == 4 and "de vuelta" in robot.dicho()


def test_la_guardia_es_una_pelea_con_tu_arma_tu_gente_y_tu_perro(robot):
    p = _granja(robot)
    g, cc = p.sis.ganaderia, p.sis.campo_conflictos
    g.comprar_animal("vaca", 3)
    p.j.campo_conflictos.rastro = p.dia
    banco = p.j.banco
    t = cc.guardia(Azar(0.0, 0.0, 0.0))                        # vienen, ganas y coges a uno
    assert "recompensa" in t and p.j.banco == banco + 250 and g.adultos("vaca") == 3
    p.dia += 1
    p.j.campo_conflictos.rastro = p.dia
    salud = p.j.salud
    t = cc.guardia(Azar(0.0, 0.99))                            # vienen y pierdes: te hieren y se llevan ganado
    assert "paliza" in t and g.adultos("vaca") < 3 and p.j.salud < salud


def test_los_jabalies_estropean_la_parcela_salvo_con_pastor_electrico(robot):
    p = _granja(robot)
    cc = p.sis.campo_conflictos
    pa = p.parcela()
    pa.update(hasta=p.dia + 10, cultivo="tomate", salud=100.0)
    p.dia = next(d for d in range(1, 29) if ocio.estacion(p, d)[0] == "verano")
    pa["hasta"] = p.dia + 10
    cc._jabalies(Azar(0.0))
    assert pa["salud"] == 75 and "jabalíes" in robot.dicho()
    dinero = p.j.dinero
    assert "pastor eléctrico" in cc.poner_cerca() and p.j.dinero == dinero - 180
    cc._jabalies(Azar(0.05))                                   # con la cerca la probabilidad baja del 6 al 0,9 por ciento
    assert pa["salud"] == 75


def test_los_jabalies_tambien_entran_en_el_huerto_y_los_frutales(robot):
    """En la granja estropean los bancales al aire libre (el invernadero protege el suyo) y se comen parte de la fruta madura."""
    p = _granja(robot)
    cc, hu = p.sis.campo_conflictos, p.sis.huerto
    p.dia = next(d for d in range(41, 100) if ocio.estacion(p, d)[0] == "otoño")
    p.j.huerto.invernadero = 1
    h = HU.HORTALIZAS[0]
    for b in hu.bancales()[:2]:
        b.update(cultivo=h["id"], siembra=p.dia, agua=100.0, hierba=0.0, salud=100.0)
    olivo = HU.frutal("olivo")
    p.j.huerto.frutales = {"olivo": {"n": 10, "plantado": p.dia - 40, "cosechado": -1, "podado": -1}}
    assert hu.listos(olivo, p.j.huerto.frutales["olivo"]) and hu.al_aire()
    cc._jabalies(Azar(0.0))
    assert hu.bancales()[0]["salud"] == 100 and hu.bancales()[1]["salud"] == 75
    assert "tu granja" in robot.dicho() and "olivos" in robot.dicho()
    hu.coger_frutales(olivo)
    assert 135 <= p.j.huerto.cosecha["aceituna"] <= 165           # 10 olivos de 20 kilos, menos el 25 por ciento


def test_robar_ganado_da_dinero_negro_y_si_te_pillan_te_buscan(robot):
    p = _granja(robot)
    cc = p.sis.campo_conflictos
    p.reloj = 12 * 60
    assert "de noche" in cc.robar(Azar(0.0))
    p.reloj = 23 * 60
    negro, dinero = p.negro(), p.j.dinero
    t = cc.robar(Azar(0.0, 0.99))
    assert "en negro" in t and p.j.dinero > dinero and p.negro() - negro == p.j.dinero - dinero
    assert f"{p.j.dinero - dinero} euros" in t
    p.dia += 5
    p.reloj = 23 * 60
    p.j.ciudadania = 0
    antes = p.j.puntos_busqueda
    t = cc.robar(Azar(0.99))
    assert "denuncian" in t and p.j.puntos_busqueda > antes


def test_la_proteccion_y_los_sabotajes_pagan_en_negro(robot):
    p = _granja(robot)
    ck = p.sis.campo_crimen
    negro = p.negro()
    t = ck.proteccion(Azar(0.0, 0.99))
    assert "en negro" in t and p.negro() > negro
    assert "esta semana" in ck.proteccion(Azar(0.0))
    s = next(x for x in CK.SABOTAJES if x["id"] == "riego")
    negro = p.negro()
    t = ck.sabotaje(s, Azar(0.0, 0.99))
    assert "en negro" in t and p.negro() - negro >= 200


def test_el_fraude_al_seguro_agrario_va_con_su_opcion_y_nunca_en_linea(robot):
    p = _granja(robot)
    g, ck = p.sis.ganaderia, p.sis.campo_crimen
    g.comprar_animal("vaca", 3)
    assert "asegurado" in ck.fraude_motivo()
    g.seguro()
    p.cfg["fraude_seguro"] = "no"
    assert "apagado" in ck.fraude_motivo()
    p.cfg["fraude_seguro"] = "normal"
    p.en_servidor = True
    try:
        assert "servidor" in ck.fraude_motivo()
    finally:
        p.en_servidor = False
    banco = p.j.banco
    t = ck.fraude_seguro(Azar(0.99))
    assert p.j.banco == banco + 2 * 980 and "1960 euros" in t and g.adultos("vaca") == 3
    p.dia += 20
    p.j.ciudadania = 0
    antes = p.j.puntos_busqueda
    t = ck.fraude_seguro(Azar(0.0))
    assert "denuncia" in t and not g.asegurado() and p.j.puntos_busqueda > antes


def test_la_ayuda_inflada_trae_inspeccion_soborno_caro_y_denuncia(robot):
    p = _granja(robot)
    g, ck = p.sis.ganaderia, p.sis.campo_crimen
    g.comprar_animal("vaca", 4)
    t = ck.ayuda_inflada(Azar(0.0))
    assert "6 unidades de ganado en vez de las 4" in t and ck.inspeccion()["multa"] == (150 - 100) * 3
    assert ck.precio_soborno() == 1500                          # mucho más que la multa
    negro0 = p.negro()
    p.hon_negro(1000)
    t = ck.sobornar(Azar(0.99))                                 # no lo acepta: además es soborno
    assert "soborno" in t and ck.inspeccion().get("soborno") and p.negro() == max(0.0, negro0 + 1000 - 1500)
    assert "fichad" in ck.sobornar(Azar(0.0))                   # no se puede volver a intentar tan pronto
    banco = p.j.banco
    p.j.ciudadania = 0
    antes = p.j.puntos_busqueda
    p.dia += 1
    ck._al_dia(dia=p.dia)
    assert p.j.banco == banco - 150 and p.j.puntos_busqueda > antes and not ck.inspeccion()


def test_los_anabolizantes_pueden_acabar_en_decomiso(robot):
    p = _granja(robot)
    g, ck = p.sis.ganaderia, p.sis.campo_crimen
    g.comprar_animal("cerdo", 3)
    assert "prohibido" in ck.engordar("cerdo")
    assert ck.engorde("cerdo", Azar(0.99)) == 1.2
    viejo = CK.AZAR
    CK.AZAR = Azar(0.0)
    try:
        t = g.sacrificar("cerdo")
    finally:
        CK.AZAR = viejo
    assert "decomisa" in t and not p.j.ganaderia.carne and ck.inspeccion()["multa"] == 400


def test_el_dinero_negro_se_blanquea_por_la_granja_solo_hasta_lo_que_explica_el_ganado(robot):
    p = _granja(robot, consecuencias="normal", impuestos_facturas=True)
    g, ck = p.sis.ganaderia, p.sis.campo_crimen
    g.comprar_animal("vaca", 5)
    p.hon()["negro"] = 2000.0
    p.j.dinero = 5000
    banco = p.j.banco
    t = ck.lavar(Azar(0.99))
    assert ck.tope_lavado() == 300 and p.negro() == 1700 and p.j.banco == banco + 300 - 18 and p.j.dinero == 4700
    assert "300 euros" in t and "18 euros" in t
    assert "semana ya has pasado" in ck.lavado_motivo()


def test_desde_la_granja_se_llega_a_los_tratos_sucios(robot):
    p = _granja(robot)
    p.sis.ganaderia.comprar_animal("vaca", 2)
    l = _ir(robot, p, "vs_cooperativa")
    menus_juego.lugar(p, l)
    elegir(robot, "Tu granja")
    textos = [texto(o) for o in robot.app.pila[-1].opciones]
    assert "Hacer guardia esta noche en la granja" in textos and "Los tratos sucios del campo" in textos
    elegir(robot, "Los tratos sucios del campo")
    textos = [texto(o) for o in robot.app.pila[-1].opciones]
    assert "Cobrar la protección a los agricultores de la vega" in textos and "Aceptar un encargo de sabotaje" in textos


def test_las_opciones_apagan_lo_malo_del_campo(robot):
    p = _granja(robot)
    for clave in ("campo_conflictos", "campo_crimen"):
        assert p.cfg[clave] == "normal"
        cambiar_opcion(robot, clave)
    p.cfg["campo_conflictos"] = "no"
    p.cfg["campo_crimen"] = "no"
    p.sis.ganaderia.comprar_animal("vaca", 2)
    assert p.sis.campo_conflictos.opciones_granja(None) == [] and p.sis.campo_crimen.opciones_granja(None) == []


def test_los_golpes_del_campo_por_tu_cuenta_en_la_cooperativa_sin_granja(robot):
    p = partida(robot, dinero=1000)
    p.j.banco = 5000
    ck = p.sis.campo_crimen
    l = _ir(robot, p, "vs_cooperativa")
    menus_juego.lugar(p, l)
    elegir(robot, "Los golpes del campo")
    assert robot.app.pila[-1].titulo == "Los golpes del campo"
    g = next(x for x in CK.GOLPES if x["id"] == "robo_gasoil")
    negro = p.negro()
    t = ck.golpe(g, Azar(0.99))
    assert p.negro() - negro >= g["botin_min"] and "gasóleo" in t
    assert "unos días" in ck.golpe(next(x for x in CK.GOLPES if x["id"] == "robo_cobre"), Azar(0.99))      # la calma entre golpes
    p.dia += int(CK.AJ("golpe_cada"))
    assert "hace poco" in ck.golpe_motivo(g)
    cobre = next(x for x in CK.GOLPES if x["id"] == "robo_cobre")
    antecedentes, ciud = len(p.j.antecedentes), p.j.ciudadania
    t = ck.golpe(cobre, Azar(0.0))                    # te pillan: multa del banco, denuncia y antecedente
    assert p.j.banco == 5000 - cobre["multa"] and len(p.j.antecedentes) == antecedentes + 1 and p.j.ciudadania < ciud
    assert CK.euros(cobre["multa"]) in t
    for x in CK.GOLPES:
        assert x["multa"] >= 2 * (x["botin_min"] + x["botin_max"]) / 2, "si te pillan, tiene que salir caro"
    p.cfg["campo_crimen"] = "no"
    assert ck.opciones_lugar(l) == []
