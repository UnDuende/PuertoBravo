"""Lo que se aprovecha del ganado, las colmenas y los riesgos de las faenas del campo (ganado_aprovecha.py, apicultura.py,
riesgos_campo.py, y lo que tocan de ganaderia.py y del obrador): se llega desde Tu granja, se paga y se cobra de verdad con
los euros dichos, todo sale del único almacén del ganado, las especies nuevas crían con sus tiempos, el veterinario deja su
retirada, el obrador cura jamones, curte pieles y hace jabón con lo tuyo, las abejas suben la cosecha de lo que necesita
polinizar y no la del resto, las faenas pueden traer un golpe de calor o un corte, el equipo de protección y la vacuna los
evitan, las opciones lo apagan y todo se guarda."""
from editor import esquema
from juego import agroindustria as A, apicultura as AP, contenido, ganaderia as G, ganado_aprovecha as GA, menus_campo, menus_juego
from juego import huerto as H, menus_lugar, mundo as M, riesgos_campo as R, sanidad_cultivos as SC, trabajos_mundo as TM
from juego.entidades import Jugador
from ayudas import elegir, partida, texto
from ayudas.menus import cambiar_opcion


class Azar:
    """random() devuelve lo que se le diga, en orden, y repite el último."""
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


def _granja(robot, dinero=50000, **opciones):
    p = partida(robot, dinero=dinero, riesgos_campo="no", **opciones)
    p.lluvia = False
    p.j.mundo_vida.granja = True
    return p


def _estacion(monkeypatch, cual):
    monkeypatch.setattr(TM, "estacion", lambda p, *a, **k: cual)


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def _tu_granja(robot, p):
    l = p.lugares["vs_cooperativa"]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    robot.frames(1)
    menus_juego.lugar(p, l)
    elegir(robot, "Tu granja")
    assert robot.app.pila[-1].titulo == "Tu granja"


def test_los_datos_el_editor_y_el_servidor_lo_tienen_todo():
    d = M.cargar_datos(con_mods=False, traducir=False)
    secciones = {s[0]: s[2] for s in esquema.SECCIONES}
    for sec, mod in (("ganado_aprovecha", GA), ("apicultura", AP), ("riesgos_campo", R), ("ganaderia", G)):
        assert sec in M.SECCIONES_EVOLUCION and d[sec]
        assert set(mod.AJ._n) | set(mod.AJ._l) <= set(d[sec][0]), sec
        campos = {c["k"] for c in esquema.ESQUEMAS[secciones[sec]]["campos"]}
        assert set(mod.AJ._n) | set(mod.AJ._l) <= campos, sec
        assert contenido.SISTEMAS[sec] == "vida"
    campos = {c["k"] for c in esquema.ESQUEMAS["especie_ganaderia"]["campos"]}
    assert all(set(sp) <= campos for sp in d["especies_ganaderia"])
    for sec, tipo in (("cultivos", "cultivo"), ("hortalizas", "hortaliza"), ("frutales", "frutal")):
        assert all("polinizacion" in x for x in d[sec]), sec
        assert "polinizacion" in {c["k"] for c in esquema.ESQUEMAS[tipo]["campos"]}
    assert {"crudo_uno", "crudo_varios"} <= {c["k"] for c in esquema.ESQUEMAS["receta_obrador"]["campos"]}
    import json
    with open("data/datos/contenido_en_linea.json", encoding="utf-8") as f:
        sistemas = {s for x in json.load(f)["contenido_en_linea"] for s in x.get("sistemas", [])}
    assert {"ganado_aprovecha", "apicultura", "riesgos_campo"} <= sistemas


def test_las_especies_nuevas_crian_con_sus_tiempos_y_dan_lo_suyo(robot):
    """Los patos, gansos, pavos, codornices y conejos, con la incubación y la gestación de la vida real pasadas al año del juego."""
    p = _granja(robot)
    g = p.sis.ganaderia
    for ident, dias, madurez in (("pato", 28, 5), ("ganso", 30, 7), ("pavo", 28, 5), ("codorniz", 17, 1.5), ("conejo", 31, 3)):
        sp = G.especie(ident)
        assert sp and int(sp["gestacion_dias"]) == dias and float(sp["madurez_meses"]) == madurez
    assert G.dias_juego(31) == 2 and G.cuantos(G.especie("conejo"), 3) == "3 conejos"
    g.comprar_animal("pato", 4)
    g.comprar_animal("conejo", 2)
    g.comprar_pienso(2)
    assert p.j.dinero == 50000 - 4 * 12 - 2 * 18 - 28
    g._al_dia(dia=p.dia + 1, azar=Azar(0.99))
    assert g.existencias("huevos") > 0 and g.existencias("huevos_pato") == g.existencias("huevos")
    assert "huevos de pato" in g.estado_txt()


def test_al_sacrificar_quedan_la_piel_los_perniles_y_las_plumas_en_el_mismo_almacen(robot):
    p = _granja(robot)
    g = p.sis.ganaderia
    g.comprar_animal("cerdo", 1)
    g.comprar_animal("vaca", 1)
    g.comprar_animal("pato", 2)
    t = g.sacrificar("cerdo")
    assert "2 perniles de cerdo" in t
    assert g.existencias("pernil_cerdo") == 2 and abs(g.existencias("carne_cerdo") - (85 - 22)) < 0.5
    assert "una piel de vaca" in g.sacrificar("vaca") and g.existencias("piel") == 1 and g.existencias("piel_vaca") == 1
    g.sacrificar("pato")
    assert abs(g.existencias("plumas") - 0.15) < 0.01
    assert g.quitar("piel", 5) == 1 and g.existencias("piel_vaca") == 0          # el grupo «piel», como «leche»
    assert g.quitar("carne_cerdo", 10) == 10 and g.existencias("carne") > 200      # la carne de una especie, y toda
    p.cfg["ganado_aprovechar"] = False
    g.comprar_animal("vaca", 1)
    assert "piel" not in g.sacrificar("vaca") and g.existencias("piel_vaca") == 0


def test_despiezar_sube_el_precio_saca_el_sebo_y_el_obrador_hace_jabon(robot):
    p = _granja(robot)
    g, ga, ag = p.sis.ganaderia, p.sis.ganado_aprovecha, p.sis.agroindustria
    g.comprar_animal("vaca", 1)
    g.sacrificar("vaca")
    antes = g.valor_carne()
    hora = p.reloj
    t = ga.despiezar()
    assert "sebo" in t and g.existencias("sebo") > 5
    assert g.valor_carne() > antes * 1.2 and p.reloj != hora
    assert "No hay carne sin despiezar" in ga.despiezar()
    p.j.agroindustria.obrador = 1
    r = A.receta("jabon_sebo")
    sebo = g.existencias("sebo")
    ag.elaborar(r)
    assert abs(g.existencias("sebo") - (sebo - 2)) < 0.01 and "2 kilos de sebo" in robot.dicho()
    euros = int(round(g.valor_carne()))
    dinero = p.j.dinero
    assert f"{euros} euros" in g.vender_carne() and p.j.dinero == dinero + euros and not p.j.ganaderia.despiezada


def test_el_obrador_cura_jamones_y_curte_pieles_con_lo_tuyo(robot):
    p = _granja(robot)
    g, ag = p.sis.ganaderia, p.sis.agroindustria
    g.comprar_animal("cerdo", 1)
    g.comprar_animal("vaca", 1)
    g.sacrificar("cerdo")
    g.sacrificar("vaca")
    p.j.agroindustria.obrador = 3
    jamon, cuero = A.receta("jamon"), A.receta("cuero")
    assert A.crudo_txt(jamon, 1) == "un pernil de cerdo" and A.crudo_txt(jamon, 2) == "2 perniles de cerdo"
    ag.elaborar(jamon)
    assert "un jamón curado, de un pernil de cerdo" in robot.dicho() and g.existencias("pernil_cerdo") == 1
    assert p.j.agroindustria.proceso and p.j.agroindustria.proceso[-1]["listo"] == p.dia + 21
    ag.elaborar(cuero)
    assert g.existencias("piel_vaca") == 0
    assert "Hacen falta una piel de vaca y tienes 0." == ag.motivo(cuero)
    p.dia += 21
    ag._al_dia()
    assert p.j.agroindustria.producto.get("jamon") == 1 and p.j.agroindustria.producto.get("cuero") == 1


def test_las_pieles_y_las_plumas_se_venden_al_tratante_con_su_palabra(robot):
    p = _granja(robot)
    g, ga = p.sis.ganaderia, p.sis.ganado_aprovecha
    g.comprar_animal("oveja", 2)
    g.sacrificar("oveja")
    g.sacrificar("oveja")
    valor = int(round(ga.valor_subproductos()))
    dinero = p.j.dinero
    t = ga.vender_subproductos()
    assert valor >= 10 and "2 pieles de oveja" in t and f"{valor} euros" in t and p.j.dinero == dinero + valor
    assert "No tienes pieles" in ga.vender_subproductos()


def test_el_compost_tarda_pesa_menos_y_abona_la_parcela_mas_que_el_estiercol(robot):
    p = _granja(robot)
    g, ga, sc = p.sis.ganaderia, p.sis.ganado_aprovecha, p.sis.sanidad_cultivos
    g.comprar_animal("vaca", 1)
    p.j.ganaderia.estiercol = 2500.0
    t = ga.apilar_compost()
    assert p.j.ganaderia.estiercol == 1500 and "500 kilos" in t and g.existencias("compost") == 0
    p.dia += ga.compost_dias() - 1
    ga._al_dia()
    assert g.existencias("compost") == 0
    p.dia += 1
    ga._al_dia()
    assert g.existencias("compost") == 500 and "compost" in robot.dicho()
    campo = next(c for c in TM.CAMPOS if c["id"] == "villaseca")
    assert p.parcela_alquilar(campo)
    cabe, fert = sc.cabe_abono(), sc.fert()
    ga.abonar_con_compost()
    usados = min(500, cabe / 2)                                 # cada kilo de compost abona lo que dos de estiércol
    assert abs(g.existencias("compost") - (500 - usados)) < 1
    assert abs(sc.fert() - (fert + usados * 2 / SC.AJ("abono_kg_punto"))) < 0.5      # el doble que el mismo peso de estiércol


def test_el_heno_y_el_trigo_del_silo_llenan_el_almacen_de_pienso(robot, monkeypatch):
    p = _granja(robot)
    g, ga = p.sis.ganaderia, p.sis.ganado_aprovecha
    g.comprar_animal("vaca", 1)
    _estacion(monkeypatch, "invierno")
    assert "no tiene hierba" in ga.segar() and p.j.ganaderia.pienso == 0
    _estacion(monkeypatch, "primavera")
    dinero = p.j.dinero
    t = ga.segar()
    assert p.j.dinero == dinero - 90 and p.j.ganaderia.pienso == 900 and "90 euros" in t
    assert "ya está segado" in ga.segar() and p.j.ganaderia.pienso == 900
    p.cfg["agronomia"] = True
    assert "hacen falta 300 kilos de trigo" in ga.moler_trigo()
    p.sis.agronomia._sumar("trigo", "normal", 400)
    dinero = p.j.dinero
    ga.moler_trigo()
    assert p.sis.agronomia.existencias("trigo") == 100 and p.j.ganaderia.pienso == 1300 and p.j.dinero == dinero - 35


def test_el_digestor_vende_cada_dia_la_electricidad_del_estiercol(robot):
    p = _granja(robot)
    g, ga = p.sis.ganaderia, p.sis.ganado_aprovecha
    g.comprar_animal("vaca", 10)
    dinero = p.j.dinero
    assert "6000 euros" in ga.montar_digestor() and p.j.dinero == dinero - 6000
    banco = p.j.banco
    ga._al_dia()
    assert p.j.banco == banco + int(round(10 * 45 * 0.06 * 0.12))


def test_el_veterinario_deja_su_retirada_en_la_leche_y_en_el_matadero(robot):
    p = _granja(robot)
    g = p.sis.ganaderia
    g.comprar_animal("vaca", 2)
    g.comprar_pienso(10)
    p.j.ganaderia.rebano["vaca"]["enfermo"] = 2
    t = g.curar()
    assert "retirada" in t or "medicamento" in t
    assert g.retirada("vaca", 0) >= 1 and g.retirada("vaca", 1) >= 1
    assert "llevan el medicamento" in g.sacrificar("vaca") and g.adultos("vaca") == 2
    g._al_dia(dia=p.dia, azar=Azar(0.99))
    assert g.existencias("leche") == 0 and "Tiras lo que dan tus" in robot.dicho()
    p.cfg["retirada_veterinaria"] = False
    assert g.retirada("vaca", 1) == 0 and "Sacrificas" in g.sacrificar("vaca")


def test_desde_tu_granja_se_llega_a_aprovechar_el_ganado_y_a_las_colmenas(robot):
    p = _granja(robot)
    p.sis.ganaderia.comprar_animal("vaca", 1)
    _tu_granja(robot, p)
    assert any(t.startswith("Aprovechar el ganado") for t in _textos(robot))
    elegir(robot, "Las colmenas: todavía ninguna")
    assert robot.app.pila[-1].titulo == "Tus colmenas"
    elegir(robot, "Montar una colmena")
    assert p.j.apicultura.colmenas == 1 and p.j.dinero == 50000 - 1400 - 150 and "150 euros" in robot.dicho()


def test_las_abejas_hacen_miel_los_dias_de_flor_y_se_cata_y_se_vende(robot, monkeypatch):
    p = _granja(robot)
    ap = p.sis.apicultura
    for _ in range(4):
        ap.montar()
    _estacion(monkeypatch, "invierno")
    ap._al_dia(azar=Azar(0.99))
    assert p.j.apicultura.en_colmena == 0 and not ap.se_puede_catar()
    _estacion(monkeypatch, "primavera")
    for _ in range(3):
        ap._al_dia(azar=Azar(0.99))
    assert abs(p.j.apicultura.en_colmena - 4 * 0.4 * 3) < 0.01
    t = ap.catar()
    assert "4.8 kilos de miel" in t and "de tus 4 colmenas" in t
    assert ap.existencias("miel") == 4.8 and p.j.apicultura.en_colmena == 0
    valor = int(round(ap.valor()))
    dinero = p.j.dinero
    assert f"{valor} euros" in ap.vender() and p.j.dinero == dinero + valor


def test_la_varroa_baja_la_miel_y_en_tranquila_no_entra(robot, monkeypatch):
    p = _granja(robot)
    ap = p.sis.apicultura
    ap.montar()
    ap.montar()
    _estacion(monkeypatch, "primavera")
    ap._al_dia(azar=Azar(0.0, 0.99))                       # entra la varroa
    assert p.j.apicultura.enfermas and "varroa" in robot.dicho()
    p.j.apicultura.en_colmena = 0.0
    ap._al_dia(azar=Azar(0.99))
    assert abs(p.j.apicultura.en_colmena - 2 * 0.4 * 0.5) < 0.01
    dinero = p.j.dinero
    ap.tratar()
    assert not p.j.apicultura.enfermas and p.j.dinero == dinero - 16
    p.cfg["apicultura"] = "tranquila"
    ap._al_dia(azar=Azar(0.0))
    assert not p.j.apicultura.enfermas and p.j.apicultura.colmenas == 2
    p.cfg["apicultura"] = "no"
    assert ap.opciones_granja(lambda *a, **k: a) == [] and ap.factor_polinizacion({"polinizacion": 100}) == 1.0


def test_la_polinizacion_sube_lo_que_necesita_abejas_y_no_el_resto(robot, monkeypatch):
    p = _granja(robot)
    ap, hu = p.sis.apicultura, p.sis.huerto
    assert ap.factor_polinizacion({"polinizacion": 100}) == 1.0           # sin colmenas, nada
    for _ in range(5):
        ap.montar()
    _estacion(monkeypatch, "primavera")
    ap._al_dia(azar=Azar(0.99))
    assert ap.bono() == 25
    almendro, olivo = H.frutal("almendro"), H.frutal("olivo")
    assert ap.factor_polinizacion(almendro) == 1.25 and ap.factor_polinizacion(olivo) == 1.0
    assert ap.factor_polinizacion(next(c for c in TM.CULTIVOS if c["id"] == "melon")) == 1.25
    assert ap.factor_polinizacion(next(c for c in TM.CULTIVOS if c["id"] == "trigo")) == 1.0
    _estacion(monkeypatch, "otoño")                           # la flor del otoño es poca, pero lo que florece entonces también cuenta
    for f in (almendro, olivo):
        hu.st.frutales = dict(hu.st.frutales or {}, **{f["id"]: {"n": 10, "plantado": -1000}})
    monkeypatch.setattr(type(hu), "listos", lambda self, f, x: True)
    hu.coger_frutales(almendro)
    hu.coger_frutales(olivo)
    kg_almendra, kg_aceituna = hu.existencias("almendras"), hu.existencias("aceituna")
    assert kg_almendra >= int(10 * 5 * 0.9 * 1.2) and kg_aceituna <= int(10 * 20 * 1.1)


def test_las_faenas_pueden_traer_un_golpe_de_calor_o_un_corte_y_la_proteccion_los_evita(robot, monkeypatch):
    p = _granja(robot)
    rc = p.sis.riesgos_campo
    p.cfg["riesgos_campo"] = "normal"
    _estacion(monkeypatch, "verano")
    t = rc.al_trabajar("pastar", horas=3, azar=Azar(0.0))
    assert "golpe de calor" in t and p.sis.salud.actual()["id"] == "golpe_calor"
    p.sis.salud.curar(hablar=False)
    salud = p.j.salud
    t = rc.al_trabajar("cuchillo", azar=Azar(0.0, 0.99))
    assert "corte" in t and p.j.salud < salud and "tétanos" in t                # sin vacuna, el aviso del tétanos
    dinero = p.j.dinero
    assert "80 euros" in rc.comprar_epi() and p.j.dinero == dinero - 80 and rc.protegido()
    salud = p.j.salud
    assert rc.al_trabajar("cuchillo", azar=Azar(0.01)) == "" and p.j.salud == salud      # con el equipo, el 3 % se queda en 0,6 %
    assert p.j.riesgos_campo.epi == 39
    hospital = next(l for l in p.lugares.values() if l.tipo == "hospital")
    menus_lugar._hospital(p, hospital)
    elegir(robot, "Vacunarte contra el tétanos")
    assert rc.vacunado() and "tétanos" in robot.dicho()
    p.cfg["riesgos_campo"] = "no"
    assert rc.al_trabajar("cuchillo", azar=Azar(0.0)) == "" and rc.opciones_hospital() == []


def test_en_el_movil_el_campo_dice_como_estan_tus_colmenas(robot):
    p = _granja(robot)
    p.sis.apicultura.montar()
    o = next(o for o in menus_campo.opciones(p) if texto(o) == "Tus colmenas")
    o.accion()
    assert "Tienes una colmena, con 0 kilos de miel por catar" in robot.dicho()


def test_las_opciones_estan_en_el_campo_la_caza_y_la_pesca(robot):
    p = _granja(robot)
    for clave, serie in (("ganado_aprovechar", True), ("retirada_veterinaria", True), ("apicultura", "normal"), ("riesgos_campo", "no")):
        assert p.cfg[clave] == serie, clave
        cambiar_opcion(robot, clave)


def test_todo_se_guarda_en_la_partida(robot):
    p = _granja(robot)
    p.sis.apicultura.montar()
    p.j.apicultura.miel = 12.5
    p.j.ganaderia.subproductos = {"piel_vaca": 2, "sebo": 4.5}
    p.j.ganaderia.compost = 300.0
    p.j.riesgos_campo.epi = 7
    d = p.j.a_dict()
    j = Jugador()
    j.de_dict(d)
    assert j.apicultura.colmenas == 1 and j.apicultura.miel == 12.5 and j.ganaderia.subproductos == {"piel_vaca": 2, "sebo": 4.5}
    assert j.ganaderia.compost == 300.0 and j.riesgos_campo.epi == 7
