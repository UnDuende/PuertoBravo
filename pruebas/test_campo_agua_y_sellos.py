"""El agua de riego de la parcela, la sequía, la helada y el granizo, el seguro de las cosechas (agua_campo.py), el cuaderno de
campo (registro_productos.py) y la cámara, la inspección y los sellos (certificacion_campo.py)."""
import random

from ayudas import elegir, partida, texto
from ayudas.menus import cambiar_opcion
from juego import agua_campo, certificacion_campo, cultivo, huerto, menus_campo, menus_granja, menus_lugar, trabajos_mundo as TM
from juego.entidades import Jugador


class Siempre:
    """Un azar que siempre sale lo que se le dice: 0.0, todo pasa; 0.99, nada pasa."""

    def __init__(self, valor):
        self.valor = valor

    def random(self):
        return self.valor

    def choice(self, seq):
        return seq[0]


def _campo():
    return next(c for c in TM.CAMPOS if c["id"] == "villaseca")


def _partida(robot, dia=15, **opciones):
    p = partida(robot, dinero=100000, **opciones)
    p.dia = dia                                                     # el 15, primer día de la primavera
    p.lluvia = False
    p.j.veh = None
    if "v01" not in p.completadas:
        p.completadas.append("v01")
    p.sis.sanidad_cultivos._azar = random.Random(7)
    p.sis.agua_campo._azar = Siempre(0.99)                          # que no hiele ni granice si la prueba no lo pide
    p.sis.certificacion_campo._azar = Siempre(0.99)
    return p


def _sembrar(p, ident):
    if not p.parcela_tiene():
        assert p.parcela_alquilar(_campo())
    p.parcela()["hasta"] = p.dia + 100
    c = next(c for c in TM.CULTIVOS if c["id"] == ident)
    p.parcela_sembrar(c)
    assert p.parcela_cultivo() is c
    return c


def _cooperativa(p):
    """El menú de la cooperativa del campo, como al entrar en ella: con lo que ponen los subsistemas (oficios_jugados.extras)."""
    l = p.lugares["vs_cooperativa"]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    return menus_lugar.lugar(p, l)


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


# ====================================================================== el agua de riego
def test_el_agua_de_la_parcela_se_gasta_se_compra_y_el_goteo_ahorra(robot):
    p = _partida(robot)
    _sembrar(p, "tomate")
    ag = p.sis.agua_campo
    riegos = agua_campo.AJ.entero("dotacion_m3") // agua_campo.AJ.entero("riego_m3")
    for _ in range(riegos):
        p.parcela()["agua"] = 10.0
        p.parcela_regar()
        assert p.parcela()["agua"] == 100.0
    p.parcela()["agua"] = 10.0
    p.parcela_regar()
    assert p.parcela()["agua"] == 10.0 and "comunidad de regantes ya no te da más agua" in robot.dicho()
    _cooperativa(p)
    elegir(robot, "El agua de riego, el tiempo y el seguro de las cosechas")
    dinero = p.j.dinero
    elegir(robot, "Comprar un turno de agua", refrescar=True)
    precio = int(round(agua_campo.AJ("riego_m3") * agua_campo.AJ("agua_precio_m3")))
    assert dinero - p.j.dinero == precio and ag.dotacion() == agua_campo.AJ.entero("riego_m3")
    assert "{} euros".format(precio) in robot.dicho()
    p.parcela_regar()
    assert p.parcela()["agua"] == 100.0 and ag.dotacion() == 0
    elegir(robot, "Poner riego por goteo en la parcela", refrescar=True)
    assert p.j.agua_campo.goteo and ag.m3_riego() == int(agua_campo.AJ("riego_m3") * 0.6) and ag.secado() < 1.0
    p.dia += 7                                                      # el verano: la comunidad de regantes da la concesión de la estación
    assert ag.dotacion() == agua_campo.AJ.entero("dotacion_m3")


def test_sin_la_opcion_el_agua_no_se_cuenta(robot):
    p = _partida(robot, agua_riego=False, desastres_campo="no")
    _sembrar(p, "tomate")
    p.reloj = 6 * 60.0
    for _ in range(agua_campo.AJ.entero("dotacion_m3") // agua_campo.AJ.entero("riego_m3") + 2):
        p.parcela()["agua"] = 10.0
        p.parcela_regar()
        assert p.parcela()["agua"] == 100.0
    _cooperativa(p)
    assert not any(t.startswith("El agua de riego") for t in _textos(robot))


# ====================================================================== la sequía, la helada y el granizo
def test_la_sequia_llega_tras_muchos_dias_sin_llover_y_acaba_con_la_lluvia(robot):
    p = _partida(robot)
    _sembrar(p, "tomate")
    ag, st = p.sis.agua_campo, p.j.agua_campo
    entera = ag.dotacion()
    turno = ag.precio_turno()
    st.sin_lluvia = agua_campo.AJ.entero("sequia_dias") - 1
    ag._azar = Siempre(0.0)
    p.cfg["desastres_campo"] = "no"
    ag._al_dia(p.dia)
    assert not st.sequia                                            # con la opción apagada no hay sequía
    p.cfg["desastres_campo"] = "normal"
    ag._sequia("primavera")
    assert st.sequia and "declara la sequía" in robot.dicho()
    assert ag.dotacion() == entera // 2 and ag.precio_turno() == 2 * turno and ag.secado() > 1.0
    p.lluvia = True
    ag._sequia("primavera")
    assert not st.sequia and st.sin_lluvia == 0 and "acabada la sequía" in robot.dicho()


def test_la_helada_quema_lo_que_no_aguanta_el_frio_y_el_seguro_paga_su_parte(robot):
    p = _partida(robot)
    p.j.mundo_vida.granja = True
    c = _sembrar(p, "tomate")
    hu = p.sis.huerto
    hu.comprar_invernadero()                                        # cubre los cuatro primeros bancales
    hu.comprar_bancal()
    hu.sembrar(0, huerto.hortaliza("judias"))                       # las judías no aguantan el frío, pero están bajo el invernadero
    hu.sembrar(4, huerto.hortaliza("rabanos"))                      # los rábanos, al aire libre, sí lo aguantan
    _cooperativa(p)
    elegir(robot, "El agua de riego, el tiempo y el seguro de las cosechas")
    cuota = p.sis.agua_campo.cuota_seguro()
    dinero = p.j.dinero
    elegir(robot, "Asegurar tus cosechas", refrescar=True)
    assert p.j.agua_campo.seguro and dinero - p.j.dinero == cuota and "te cubre el 70 por ciento" in robot.dicho()
    banco = p.j.banco
    p.sis.agua_campo._azar = Siempre(0.0)
    p.sis.agua_campo._al_dia(p.dia)                                 # el primer día de la primavera todavía hiela
    assert p.parcela()["salud"] == 100 - c["helada"] and hu.bancales()[0]["salud"] == 100 and hu.bancales()[4]["salud"] == 100
    helada = next(x for x in reversed(robot.app.voz.registro) if "ha helado" in x)
    assert helada.startswith("Esta noche ha helado en el campo") and "tomates de tu parcela" in helada
    assert "judías" not in helada and "rábanos" not in helada
    perdido = c["helada"] / 100.0 * c["kg"] * c["precio_kg"]
    assert p.j.banco - banco == int(round(perdido * 0.7)) and "te ingresa" in robot.dicho()


def test_el_invernadero_protege_del_granizo_y_lo_de_fuera_sufre(robot):
    p = _partida(robot, dia=22)                                     # verano
    p.j.mundo_vida.granja = True
    hu = p.sis.huerto
    hu.comprar_invernadero()                                        # cubre los cuatro primeros bancales
    hu.comprar_bancal()
    hu.sembrar(0, huerto.hortaliza("judias"))
    hu.sembrar(4, huerto.hortaliza("judias"))
    p.sis.agua_campo._suceso("granizo", "verano")
    assert hu.bancales()[0]["salud"] == 100 and hu.bancales()[4]["salud"] == 100 - agua_campo.AJ("granizo_dano")
    assert "granizada" in robot.dicho() and "judías verdes" in robot.dicho()


def test_el_granizo_se_lleva_fruta_y_la_malla_lo_frena(robot):
    p = _partida(robot, dia=1)                                      # otoño
    p.j.mundo_vida.granja = True
    hu, ag = p.sis.huerto, p.sis.agua_campo
    manzano = huerto.frutal("manzano")
    hu.plantar(manzano)
    x = p.j.huerto.frutales["manzano"]
    p.dia = 1 + 28 - 7                                              # el verano antes de su primera cosecha
    ag._suceso("granizo", "verano")
    assert x["tiempo"] == agua_campo.AJ("granizo_dano") and "la fruta de tus manzanos" in robot.dicho()
    ag.comprar_malla()
    ag._suceso("granizo", "verano")
    assert abs(x["tiempo"] - agua_campo.AJ("granizo_dano") * (1 + 0.3)) < 0.01
    p.dia = 1 + 28                                                  # el otoño: se recoge lo que ha quedado
    queda = 1 - x["tiempo"] / 100.0
    hu.coger_frutales(manzano)
    entero = x["n"] * manzano["kg"]
    assert entero * 0.9 * queda - 1 <= p.j.huerto.cosecha["manzanas"] <= entero * 1.1 * queda + 1
    assert "tiempo" not in x                                        # la próxima cosecha empieza entera


def test_la_helada_de_primavera_quema_la_flor_y_la_antihelada_la_frena(robot):
    p = _partida(robot, dia=1)
    p.j.mundo_vida.granja = True
    hu, ag = p.sis.huerto, p.sis.agua_campo
    almendro = huerto.frutal("almendro")
    hu.plantar(almendro)
    hu.plantar(huerto.frutal("olivo"))
    p.dia = 15
    ag.comprar_antiheladas()
    ag._suceso("helada", "primavera")
    x = p.j.huerto.frutales["almendro"]
    assert abs(x["tiempo"] - almendro["helada"] * 0.3) < 0.01 and "la flor de tus almendros" in robot.dicho()
    assert abs(p.j.huerto.frutales["olivo"]["tiempo"] - huerto.frutal("olivo")["helada"] * 0.3) < 0.01    # el olivo apenas lo nota


# ====================================================================== lo fresco y la cámara
def test_lo_fresco_se_estropea_y_la_camara_lo_frena(robot):
    p = _partida(robot)
    p.j.mundo_vida.granja = True
    p.j.huerto.cosecha = {"lechugas": 100, "almendras": 50}
    ce = p.sis.certificacion_campo
    ce._al_dia(p.dia)
    assert p.j.huerto.cosecha == {"lechugas": 92, "almendras": 50} and "8 kilos de lechugas" in robot.dicho()
    menus_granja.menu(p)
    elegir(robot, "Montar una cámara frigorífica", refrescar=True)
    assert p.j.certificacion_campo.camara and "cámara frigorífica" in robot.dicho()
    ce._al_dia(p.dia)
    assert p.j.huerto.cosecha["lechugas"] == 91
    p.cfg["merma_campo"] = "no"
    ce._al_dia(p.dia)
    assert p.j.huerto.cosecha["lechugas"] == 91


# ====================================================================== los sellos y el cuaderno
def test_el_sello_ecologico_sube_el_precio_se_apunta_y_se_pierde_con_quimico(robot):
    p = _partida(robot)
    _sembrar(p, "tomate")
    ag = p.sis.agronomia
    ag.silo()["trigo"] = {"buena": 100, "normal": 100}
    _cooperativa(p)
    elegir(robot, "La inspección y los sellos de la cooperativa")
    elegir(robot, "Pedir el sello ecológico", refrescar=True)
    assert p.j.certificacion_campo.eco_hasta < 0 and "inspección sanitaria" in robot.dicho()
    elegir(robot, "Pedir la inspección sanitaria", refrescar=True)
    assert p.j.certificacion_campo.inspeccion_hasta == p.dia + 28 and "aprobado hasta el día" in robot.dicho()
    elegir(robot, "Pedir el sello ecológico", refrescar=True)
    assert p.sis.certificacion_campo.eco() and "20 por ciento" in robot.dicho()
    sin = int(round(100 * ag.precio_kg("trigo", "buena")))
    dinero = p.j.dinero
    t = ag.vender_lote("trigo", "buena")
    cobrado = p.j.dinero - dinero
    assert cobrado == int(round(sin * 1.2)) and "{} euros".format(cobrado) in t
    lote = p.j.registro_productos.lotes[-1]
    assert lote["sellos"] == ["eco"] and lote["euros"] == cobrado and lote["origen"] == "silo"
    sc = p.sis.sanidad_cultivos
    p.j.sanidad_cultivos.plaga, p.j.sanidad_cultivos.plaga_vista = 50.0, True
    sc.tratar(True)
    assert not p.sis.certificacion_campo.eco() and "te retira el sello ecológico" in robot.dicho()
    dinero = p.j.dinero
    ag.vender_lote("trigo", "normal")
    assert p.j.dinero - dinero == int(round(100 * ag.precio_kg("trigo", "normal")))
    assert p.j.registro_productos.lotes[-1]["sellos"] == []
    assert "Pide no haber tratado con químico" in p.sis.certificacion_campo.motivo_eco()


def test_el_sello_de_origen_solo_sube_lo_del_obrador(robot):
    p = _partida(robot)
    p.j.mundo_vida.granja = True
    ce = p.sis.certificacion_campo
    ce.pedir_inspeccion()
    ce.pedir_origen()
    assert ce.sellos("obrador") == ["origen"] and ce.sellos("silo") == [] and ce.sellos("huerto") == []
    ce.pedir_eco()
    assert ce.sellos("obrador") == ["eco", "origen"] and abs(ce.factor(ce.sellos("obrador")) - 1.32) < 1e-9
    p.j.certificacion_campo.inspeccion_hasta = p.dia - 1           # se acaba la inspección: los sellos no valen
    assert ce.sellos("obrador") == [] and "no valen" in ce.estado_txt()


def test_guardar_fresco_sin_camara_puede_suspender_la_inspeccion(robot):
    p = _partida(robot)
    p.j.mundo_vida.granja = True
    p.j.huerto.cosecha = {"lechugas": 10}
    ce = p.sis.certificacion_campo
    ce._azar = Siempre(0.0)
    ce.pedir_inspeccion()
    assert not ce.inspeccion() and "te suspende" in robot.dicho()
    p.j.huerto.cosecha = {"almendras": 10}                         # lo seco no cuenta
    ce.pedir_inspeccion()
    assert ce.inspeccion()


def test_el_cuaderno_en_el_movil_dice_lo_que_tienes_y_lo_vendido(robot):
    p = _partida(robot)
    p.j.mundo_vida.granja = True
    p.sis.agronomia.silo()["trigo"] = {"buena": 40}
    p.j.huerto.cosecha = {"lechugas": 12}
    ops = menus_campo.opciones(p)
    o = next(o for o in ops if texto(o) == "Tu cuaderno de campo")
    o.accion()
    textos = _textos(robot)
    assert "En el silo de la cooperativa: 40 kilos de trigo de buena calidad." in textos
    assert "Guardado en tu granja, del huerto y los frutales: 12 kilos de lechugas." in textos
    p.sis.huerto.vender()
    robot.app.pila[-1].refrescar(False)
    elegir(robot, "Lo último que has vendido: 1 lotes")
    t = _textos(robot)[0]
    assert t.startswith("Lote ") and "12 kilos de lechugas" in t and "euros" in t
    p.cfg["registro_productos"] = False
    assert not any(texto(o) == "Tu cuaderno de campo" for o in menus_campo.opciones(p))
    assert p.sis.registro_productos.al_vender("silo", "algo", 100) == 100 and len(p.j.registro_productos.lotes) == 1


def test_las_opciones_nuevas_estan_en_el_campo(robot):
    _partida(robot)
    for clave in ("registro_productos", "certificacion_campo", "agua_riego"):
        c = cambiar_opcion(robot, clave)
        assert c.seccion == "El campo, la caza y la pesca" and c.antes is True and c.despues is False and c.ayuda
    c = cambiar_opcion(robot, "merma_campo", con={"granja": True})
    assert c.seccion == "El campo, la caza y la pesca" and c.antes == "normal" and "cámara" in c.ayuda
    c = cambiar_opcion(robot, "desastres_campo")
    assert c.antes == "normal" and "granizo" in c.ayuda and "sequía" in c.ayuda


def test_lo_que_se_guarda_vuelve_al_cargar():
    j = Jugador()
    j.agua_campo.goteo, j.agua_campo.dotacion, j.agua_campo.sequia = True, 800, True
    j.certificacion_campo.camara, j.certificacion_campo.eco_hasta = True, 40
    j.registro_productos.lotes = [{"codigo": "015-0001", "dia": 15, "origen": "silo", "que": "trigo", "euros": 50, "sellos": ["eco"]}]
    k = Jugador()
    k.de_dict(j.a_dict())
    assert (k.agua_campo.goteo, k.agua_campo.dotacion, k.agua_campo.sequia, k.certificacion_campo.camara, k.certificacion_campo.eco_hasta,
            k.registro_productos.lotes) == (True, 800, True, True, 40, j.registro_productos.lotes)


def test_cada_cosa_dice_lo_que_aguanta_la_helada():
    assert agua_campo.helada_de(next(c for c in TM.CULTIVOS if c["id"] == "trigo")) == 0
    assert agua_campo.helada_de(next(c for c in TM.CULTIVOS if c["id"] == "tomate")) >= 50
    assert certificacion_campo.perecedero("lechugas") and certificacion_campo.perecedero("manzanas") and not certificacion_campo.perecedero("almendras")
    assert cultivo.num({"helada": "mal"}, "helada", 0) == 0
