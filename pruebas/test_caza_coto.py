"""La caza del coto, a fondo: la calidad de las piezas y el despiece, los encargos y la patrulla contra furtivos, el rastreo
con el perro, los animales jefe y las batidas, las embestidas, los trofeos, los guisos y la caza furtiva con su mercado
negro. Todo dentro del coto que ya había (ocio.py), con su licencia, su temporada y su guarda."""
import pygame

from ayudas import al_juego, elegir, partida, texto
from ayudas.menus import cambiar_opcion
from juego import caza_furtiva, caza_mayor, encargos_caza, menus_campo, ocio, rastreo_caza
from juego import ocio_juegos as oj
from juego.ocio import AJ


class Dados:
    """Un azar que saca siempre lo mismo: random() da `v`, uniform(a, b) el punto medio y choices el primero."""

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


def _coto(robot, mapa="villaseca", licencias=("caza", "caza_mayor"), **opciones):
    p = partida(robot, dinero=5000, **opciones)
    p.cambiar_mapa(mapa, *p.pos())
    for lic in licencias:
        ocio.estado(p)["licencias"][lic] = p.dia + 28
    return p


def _caseta(robot, p, coto="vs_coto"):
    from juego import menus_juego
    menus_juego.lugar(p, p.lug(coto))
    return robot.app.pila[-1]


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def _abatir(robot, p, presa_id, ctx=None, dist=20.0, rng=0.0):
    """Abre la jornada de caza, pone la presa delante y dispara con un azar que siempre acierta."""
    c = {"juego": "caza", "lugar": "vs_coto", "arma": "escopeta", "cartuchos": 5, "alquilada": True, "rival": {"tipo": "solo"}, "apuesta": 0}
    c.update(ctx or {})
    t = oj.Caza(robot.app, p, c)
    robot.app.abrir(t)
    a = {"presa": ocio.presa_de(p, presa_id), "ang": t.rumbo, "dist": dist, "t_son": 99.0, "vida": 99.0}
    t.animales = [a]
    t.ultimo = a
    t.rng = Dados(rng)
    robot.tecla(pygame.K_RETURN)
    return t


# ------------------------------------------------------------------ la calidad de la pieza y el despiece (PR 232)
def test_la_calidad_sale_del_tiro_y_sube_lo_que_pagan(robot):
    p = _coto(robot)
    t = _abatir(robot, p, "jabali", dist=10.0)
    pieza = ocio.estado(p)["capturas"][-1]
    assert "Abates un jabalí" in robot.dicho() and "calidad" in robot.dicho()
    assert 1 <= pieza["calidad"] <= 5 and pieza["kg"] > 30 and not pieza["furtiva"]
    al_juego(robot)
    peor = dict(pieza, calidad=1)
    assert ocio.valor_pieza(p, pieza) == round((pieza["carne"] + pieza["piel"]) * (1 + (pieza["calidad"] - 1) * 0.10))
    assert ocio.valor_pieza(p, pieza) >= ocio.valor_pieza(p, peor)
    assert ocio.estrellas(1.0) == 5 and ocio.estrellas(0.0) == 1
    assert t not in robot.app.pila


def test_despiezar_tarda_segun_los_kilos_y_vale_mas(robot):
    p = _coto(robot)
    ocio.estado(p)["capturas"] += [ocio.nueva_pieza(p, ocio.presa_de(p, "jabali"), 0.0, Dados()), ocio.nueva_pieza(p, ocio.presa_de(p, "conejo"), 0.0, Dados())]
    antes = ocio.valor_capturas(p)
    assert ocio.horas_despiece(p) == 1.5                         # 45,8 kilos a 30 por hora, en cuartos de hora
    _caseta(robot, p)
    reloj = p.dia * 1440 + p.reloj
    elegir(robot, "Despiezar las piezas")
    assert "Despiezas 2 piezas" in robot.dicho() and "hora" in robot.dicho()
    assert p.dia * 1440 + p.reloj - reloj >= 85
    assert ocio.valor_capturas(p) == sum(round((x["carne"] + x["piel"]) * 1.25) for x in ocio.estado(p)["capturas"]) > antes
    assert not any(t.startswith("Despiezar") for t in _textos(robot))
    dinero, valor = p.j.dinero, ocio.valor_capturas(p)
    elegir(robot, "Vender la carne")
    assert p.j.dinero == dinero + valor
    assert "euros" in robot.dicho() and not ocio.estado(p)["capturas"]


def test_sin_la_opcion_no_hay_estrellas_ni_despiece(robot):
    p = _coto(robot, caza_calidad=False)
    _abatir(robot, p, "conejo")
    assert "calidad" not in robot.dicho()
    al_juego(robot)
    pieza = ocio.estado(p)["capturas"][-1]
    assert ocio.valor_pieza(p, dict(pieza, calidad=5, aderezada=True)) == pieza["carne"] + pieza["piel"]
    _caseta(robot, p)
    assert not any(t.startswith("Despiezar") for t in _textos(robot))


def test_la_opcion_de_la_calidad_esta_en_el_campo(robot):
    robot.nueva_partida()
    r = cambiar_opcion(robot, "caza_calidad")
    assert r.antes is True and r.despues is False and r.seccion.startswith("El campo")
    for clave in ("encargos_caza", "rastreo_caza", "caza_mayor", "caza_embestidas", "caza_trofeos", "caza_guisos", "caza_furtiva"):
        assert cambiar_opcion(robot, clave).seccion.startswith("El campo"), clave


def test_las_presas_se_dicen_con_su_genero(robot):
    p = _coto(robot)
    _abatir(robot, p, "perdiz")
    assert "Abates una perdiz" in robot.dicho() and "un perdiz" not in robot.dicho()
    perdiz = ocio.presa_de(p, "perdiz")
    assert ocio.cuantas(perdiz, 1) == "una perdiz" and ocio.cuantas(perdiz, 3) == "3 perdices"
    assert ocio.cuantas(ocio.presa_de(p, "jabali"), 2) == "2 jabalíes"


# ------------------------------------------------------------------ los encargos y la patrulla (PR 238)
def test_un_encargo_se_acepta_cuenta_lo_legal_y_paga(robot):
    p = _coto(robot)
    _caseta(robot, p)
    elegir(robot, "Encargos del coto")
    assert not any("escuderaje" in t for t in _textos(robot))
    elegir(robot, "Aceptar «Control de jabalíes»")
    assert "2 jabalíes en 3 días" in robot.dicho() and p.sis.encargos_caza.activo()["id"] == "control_jabalies"
    al_juego(robot)
    jabali = ocio.presa_de(p, "jabali")
    assert p.sis.encargos_caza.al_abatir(jabali, legal=False) == ""           # una pieza fuera de la ley no cuenta
    _abatir(robot, p, "jabali")
    assert "llevas 1 de 2" in robot.dicho()
    al_juego(robot)
    p.sis.encargos_caza.al_abatir(jabali)
    dinero = p.j.dinero
    t = p.sis.encargos_caza.entregar()
    assert p.j.dinero == dinero + 300 and "300 euros" in t and p.sis.encargos_caza.activo() is None


def test_un_encargo_vencido_no_paga(robot):
    p = _coto(robot)
    p.sis.encargos_caza.aceptar("conejos_huerta")
    p.dia += 5
    dinero = p.j.dinero
    assert "vencido" in p.sis.encargos_caza.entregar() and p.j.dinero == dinero
    assert p.j.encargos_caza.stats["fallidos"] == 1


def test_la_patrulla_solo_paga_si_hay_furtivos(robot):
    p = _coto(robot)
    ec = p.sis.encargos_caza
    sin = next(d for d in range(1, 200) if not (setattr(p, "dia", d) or ec.hay_furtivos()))
    con = next(d for d in range(1, 200) if (setattr(p, "dia", d) or ec.hay_furtivos()))
    p.dia = sin
    dinero = p.j.dinero
    t = ec.patrullar(Dados(0.0))
    assert p.j.dinero == dinero and "furtivos" in t
    assert "Ya has patrullado hoy" in ec.patrullar(Dados(0.0))
    p.dia = con
    assert ec.hay_furtivos() and ec.hay_furtivos() == ec.hay_furtivos()      # lo mismo todo el día
    t = ec.patrullar(Dados(0.0))
    assert p.j.dinero == dinero + 80 and "80 euros" in t
    assert not ec.hay_furtivos()                                           # ya los has sorprendido hoy
    p.cfg["encargos_caza"] = False
    p.dia = con + 1
    assert not ec.hay_furtivos() and ec.opciones_coto() == []


def test_el_encargo_sale_en_el_campo_del_movil(robot):
    p = _coto(robot)
    assert not any("Encargo del coto" in texto(o) for o in menus_campo.opciones(p))
    p.sis.encargos_caza.aceptar("control_jabalies")
    o = menus_campo.opcion_movil(p)
    assert o
    o[0].accion()
    assert any(texto(x).startswith("Encargo del coto: Encargo «Control de jabalíes»") for x in robot.app.pila[-1].opciones)


# ------------------------------------------------------------------ el rastreo y el perro (PR 242)
def test_rastrear_con_el_perro_del_coto_localiza_la_pieza(robot, monkeypatch):
    p = _coto(robot)
    rc = p.sis.rastreo_caza
    monkeypatch.setattr(rastreo_caza, "AZAR", Dados(0.0))
    _caseta(robot, p)
    elegir(robot, "Rastrear una pieza")
    dinero = p.j.dinero
    elegir(robot, "Seguir el rastro con el perro del coto: jabalí")
    assert p.j.dinero == dinero - 25 and "perro del coto" in robot.dicho()
    assert rc.ventaja()["id"] == "jabali"
    ctx = rc.contexto_caza()
    assert ctx["ventaja"] == "jabali" and rc.ventaja() is None
    t = oj.Caza(robot.app, p, dict(ctx, juego="caza", lugar="vs_coto", arma="escopeta", cartuchos=5, alquilada=True, rival={"tipo": "solo"}, apuesta=0))
    t._nuevo()
    assert t.animales[0]["presa"]["id"] == "jabali" and t.animales[0]["dist"] <= 60 * 2.2 * 0.6


def test_tu_perro_de_buen_olfato_rastrea_gratis(robot, monkeypatch):
    p = _coto(robot)
    rc = p.sis.rastreo_caza
    p.j.perro, p.j.perro_raza = "Toby", "beagle"
    monkeypatch.setattr(p, "perro", lambda: object())
    monkeypatch.setattr(p, "perro_asustado", lambda: False)
    assert rc.perro_propio() == ("Toby", 10.0)
    dinero = p.j.dinero
    t = rc.rastrear("conejo", "propio", Dados(0.0))
    assert p.j.dinero == dinero and "Toby va delante" in t and rc.ventaja()["id"] == "conejo"
    p.j.perro_raza = "bulldog_frances"
    assert rc.perro_propio() is None


def test_el_rastro_de_sangre_solo_con_el_rastreo(robot):
    p = _coto(robot)
    jabali = ocio.presa_de(p, "jabali")
    assert "rastro de sangre" in p.sis.rastreo_caza.herida(jabali, Dados(0.0)) and p.sis.rastreo_caza.sangre_hoy("jabali")
    p.cfg["rastreo_caza"] = False
    assert p.sis.rastreo_caza.herida(jabali, Dados(0.0)) == ""
    _abatir(robot, p, "conejo", dist=300.0, rng=0.99)                     # tan lejos que falla
    assert "Fallas" in robot.dicho() and "sangre" not in robot.dicho()


# ------------------------------------------------------------------ los animales jefe y las batidas (PR 248)
def test_los_jefes_no_salen_en_una_jornada_normal(robot):
    p = _coto(robot, mapa="fuentefria")
    assert not any(x.get("jefe") for x in ocio.presas_normales(p))
    assert {x["id"] for x in caza_mayor.presas_jefe(p)} == {"jabali_rey", "lobo_alfa", "oso_pardo"}


def test_el_rececho_pide_permiso_y_temporada_y_cobra_al_guia(robot):
    p = _coto(robot, licencias=("caza",))
    cm = p.sis.caza_mayor
    rey = ocio.presa_de(p, "jabali_rey")
    assert ocio.estacion(p)[0] == "otoño"
    dinero = p.j.dinero
    assert not cm.recechar(p.lug("vs_coto"), rey) and "Permiso de caza mayor" in robot.dicho() and p.j.dinero == dinero
    ocio.estado(p)["licencias"]["caza_mayor"] = p.dia + 28
    assert cm.recechar(p.lug("vs_coto"), rey)
    t = robot.app.pila[-1]
    assert isinstance(t, oj.Caza) and t.jefe["id"] == "jabali_rey" and t.presas == [rey]
    assert p.j.dinero == dinero - 150 - 40                               # el guía y la escopeta alquilada
    al_juego(robot)
    assert cm.espera(rey) == 14 and not cm.recechar(p.lug("vs_coto"), rey)
    p.dia += 14
    assert cm.espera(rey) == 0


def test_abatir_un_jefe_deja_trofeo_siempre(robot):
    p = _coto(robot)
    t = _abatir(robot, p, "jabali_rey", ctx={"jefe": "jabali_rey"})
    assert "Abates un jabalí rey" in robot.dicho() and "trofeo" in robot.dicho()
    assert p.j.caza_mayor.abatidos["jabali_rey"] == 1 and t.tiempo <= 4.0
    assert p.j.caza_mayor.trofeos[-1]["presa"] == "jabali_rey" and p.j.caza_mayor.trofeos[-1]["puntos"] >= 96


def test_la_batida_da_piezas_de_verdad_en_regla(robot):
    p = _coto(robot)
    cm = p.sis.caza_mayor
    p.sis.encargos_caza.aceptar("control_jabalies")
    dinero = p.j.dinero
    t = cm.batida(Dados(0.0))
    assert p.j.dinero == dinero - 90 and "has cobrado 3 jabalíes" in t
    assert len(ocio.legales(p)) == 3 and p.j.encargos_caza.progreso == 2
    assert "Hoy ya has salido de batida" in cm.batida(Dados(0.0))
    p.dia += 1
    del ocio.estado(p)["licencias"]["caza_mayor"]
    assert "Permiso de caza mayor" in cm.batida(Dados(0.0))


def test_con_tu_caballo_en_forma_la_batida_es_mas_corta(robot):
    p = _coto(robot)
    p.j.deportes.caballo = {"n": "Lucero", "forma": 80, "carino": 50, "ultimo": p.dia}
    reloj = p.dia * 1440 + p.reloj
    t = p.sis.caza_mayor.batida(Dados(0.99))
    assert "Lucero" in t and "no entra ninguna pieza" in t
    assert 280 <= p.dia * 1440 + p.reloj - reloj <= 320 and p.j.deportes.caballo["forma"] == 70


# ------------------------------------------------------------------ las embestidas (PR 242)
def test_las_embestidas_con_sus_grados(robot):
    p = _coto(robot)
    cm = p.sis.caza_mayor
    jabali = ocio.presa_de(p, "jabali")
    p.j.salud = 100.0
    assert "echa encima" in cm.embestir(jabali, True, Dados(0.0)) and p.j.salud == 80.0 and p.vc_lesion()["id"] == "herida"
    p.j.lesion = {}
    p.cfg["caza_embestidas"] = "suaves"
    p.j.salud = 100.0
    assert cm.embestir(jabali, True, Dados(0.0)) and p.j.salud == 90.0 and not p.j.lesion
    p.cfg["caza_embestidas"] = "no"
    assert cm.embestir(jabali, True, Dados(0.0)) == "" and p.j.salud == 90.0
    assert p.sis.caza_mayor.embestir(ocio.presa_de(p, "conejo"), True, Dados(0.0)) == ""


# ------------------------------------------------------------------ los trofeos y los guisos (PR 242)
def test_el_taxidermista_tarda_y_el_coleccionista_paga(robot):
    p = _coto(robot)
    cm = p.sis.caza_mayor
    pieza = ocio.nueva_pieza(p, ocio.presa_de(p, "ciervo"), 1.0, Dados())
    assert "trofeo" in cm.al_abatir(pieza, ocio.presa_de(p, "ciervo"), Dados(0.0))
    puntos = p.j.caza_mayor.trofeos[0]["puntos"]
    assert puntos == 120                                                  # cien puntos, con la mejor calidad
    _caseta(robot, p)
    dinero = p.j.dinero
    elegir(robot, "Llevar los trofeos al taxidermista")
    assert p.j.dinero == dinero - 150 and "día" in robot.dicho()
    assert not any(t.startswith("Vender los trofeos") for t in _textos(robot))
    p.dia += 3
    robot.app.pila[-1].refrescar(False)
    dinero = p.j.dinero
    elegir(robot, "Vender los trofeos montados")
    assert p.j.dinero == dinero + puntos * 5 and "euros" in robot.dicho()


def test_el_guiso_va_por_kilos_y_usa_la_carne_mas_barata(robot):
    p = _coto(robot)
    cm = p.sis.caza_mayor
    capt = ocio.estado(p)["capturas"]
    capt.append(ocio.nueva_pieza(p, ocio.presa_de(p, "conejo"), 0.0, Dados()))
    assert cm.opciones_local(p.lug("vs_bar")) == []                       # con un conejo no llega a una olla
    capt.append(ocio.nueva_pieza(p, ocio.presa_de(p, "jabali"), 0.0, Dados()))
    jabali = capt[-1]
    carne, kg = jabali["carne"], jabali["kg"]
    o = cm.opciones_local(p.lug("vs_bar"))
    assert o and "5 kilos" in texto(o[0]) and "50 euros" in texto(o[0])
    dinero = p.j.dinero
    t = cm.guisar()
    assert p.j.dinero == dinero + 50 and "5 kilos" in t
    assert jabali["kg"] == round(kg - 5, 1) and jabali["carne"] == round(carne * (kg - 5) / kg) and capt[0]["kg"] == 0.8      # el conejo, intacto
    cm.guisar()
    assert "Vuelve mañana" in cm.guisar() and p.j.dinero == dinero + 100


def test_el_guiso_se_ofrece_en_la_taberna(robot):
    p = _coto(robot)
    ocio.estado(p)["capturas"].append(ocio.nueva_pieza(p, ocio.presa_de(p, "jabali"), 0.0, Dados()))
    from juego import menus_juego
    menus_juego.lugar(p, p.lug("vs_bar"))
    assert any(t.startswith("Guisar 5 kilos de carne de caza") for t in _textos(robot))


# ------------------------------------------------------------------ la caza furtiva (PR 251)
def test_lo_cazado_fuera_de_la_ley_va_sin_precinto(robot):
    p = _coto(robot, licencias=())
    AJ.n["caza_guarda_prob"] = 0
    _abatir(robot, p, "conejo")
    assert "Nadie te ha visto" in robot.dicho()
    al_juego(robot)
    assert ocio.furtivas(p) and not ocio.legales(p)
    _caseta(robot, p)
    assert not any(t.startswith("Vender la carne") for t in _textos(robot))
    assert any("sin precinto" in t for t in _textos(robot))
    assert "Sin precinto" in ocio.capturas_txt(p)


def test_el_mercado_negro_paga_menos_y_a_veces_es_un_agente(robot, monkeypatch):
    p = _coto(robot, licencias=())
    cf = p.sis.caza_furtiva
    pieza = ocio.nueva_pieza(p, ocio.presa_de(p, "ciervo"), 0.0, Dados(), furtiva=True)
    ocio.estado(p)["capturas"].append(pieza)
    valor = ocio.valor_pieza(p, pieza)
    assert cf.valor_negro() == round(valor * 55 / 100)
    dinero = p.j.dinero
    t = cf.vender_negro(Dados(0.5))
    assert p.j.dinero == dinero + round(valor * 55 / 100) and "euros" in t and cf.beneficio() == round(valor * 55 / 100)
    ocio.estado(p)["capturas"].append(dict(pieza))
    p.j.dinero, p.j.banco = 100, 0
    t = cf.vender_negro(Dados(0.0))
    assert "agente de paisano" in t and "solo te llega para pagar 100 euros" in t and "Multa de 900" not in t
    assert p.j.dinero == 0 and not ocio.furtivas(p) and p.j.caza_furtiva.pillado == 1


def test_la_carne_sin_inspeccionar_y_su_brote(robot):
    p = _coto(robot, licencias=())
    cf = p.sis.caza_furtiva
    ocio.estado(p)["capturas"].append(ocio.nueva_pieza(p, ocio.presa_de(p, "jabali"), 0.0, Dados(), furtiva=True))
    o = cf.opciones_local(p.lug("vs_bar"))
    assert any("puerta de atrás" in texto(x) for x in o)
    dinero = p.j.dinero
    t = cf.vender_carne(Dados(0.0))                                       # sale mal: alguien enferma
    assert "enferman" in t and "Multa de 1500 euros" in t and p.j.puntos_busqueda > 0
    assert p.j.dinero == dinero + round(45 * 3) - 1500
    assert ocio.estado(p)["capturas"][0]["kg"] == 0                       # queda la piel, para el mercado negro


def test_comerte_la_carne_puede_sentar_mal(robot):
    p = _coto(robot, licencias=())
    ocio.estado(p)["capturas"].append(ocio.nueva_pieza(p, ocio.presa_de(p, "jabali"), 0.0, Dados(), furtiva=True))
    p.j.hambre = 80.0
    p.sis.caza_furtiva.comer(Dados(0.0))
    assert p.j.hambre == 45.0 and p.sis.salud.actual()["id"] == "intoxicacion"
    assert "ya has comido" in p.sis.caza_furtiva.comer(Dados(0.0))


def test_los_grados_de_la_caza_furtiva(robot):
    p = _coto(robot, licencias=(), caza_furtiva="piezas")
    cf = p.sis.caza_furtiva
    ocio.estado(p)["capturas"].append(ocio.nueva_pieza(p, ocio.presa_de(p, "jabali"), 0.0, Dados(), furtiva=True))
    assert cf.opciones_local(p.lug("vs_bar")) == [] and cf.opciones_local(p.lug("vs_bar")) == []
    p.cambiar_mapa("puerto_bravo", *p.pos())
    assert any("mercado negro" in texto(x) for x in cf.opciones_local(p.lug("empenos")))
    assert not any("medicinas" in texto(x) for x in cf.opciones_local(p.lug("almacen_contrabando")))
    p.cambiar_mapa("villaseca", *p.pos())
    p.cfg["caza_furtiva"] = "no"
    assert not cf.si()
    ocio.estado(p)["capturas"] = []
    AJ.n["caza_guarda_prob"] = 0
    _abatir(robot, p, "conejo")
    assert ocio.legales(p) and not ocio.furtivas(p)                      # sin la opción, se vende como siempre


def test_las_medicinas_cobran_el_lote_y_esperan(robot):
    p = _coto(robot, licencias=())
    cf = p.sis.caza_furtiva
    dinero = p.j.dinero
    t = cf.medicinas(Dados(0.5))
    assert "ganas 170 euros" in t and p.j.dinero == dinero + 170 and cf.beneficio() == 170
    assert "espera 3 días" in cf.medicinas(Dados(0.5))
    p.dia += 3
    t = cf.medicinas(Dados(0.0))
    assert "lo pierdes todo" in t and "Multa de 600 euros" in t and cf.beneficio() == 170 - 90 - 600


def test_la_caza_furtiva_va_con_los_delitos_en_linea():
    from juego import contenido
    assert contenido.SISTEMAS["caza_furtiva"] == "delitos" and contenido.SISTEMAS["caza_mayor"] == "vida"
    assert contenido.SISTEMAS["encargos_caza"] == "vida" and contenido.SISTEMAS["rastreo_caza"] == "vida"
    assert caza_furtiva.AJ.lista("tipos_mercado_negro") and encargos_caza.ENCARGOS
