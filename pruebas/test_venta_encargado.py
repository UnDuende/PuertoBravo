"""El encargado de tu concesionario vende los coches que restauras en tu taller (taller_restaurar.py y locales.py).

Al acabar una restauración: llevarlo a la exposición para venderlo tú, o que lo venda el encargado. Cada medianoche el
encargado intenta venderlo (unos intentos por empleado) a precio de lista, con su comisión, y el dinero llega según la
forma de cobro de tus negocios. Sin empleados no vende y lo dice; desde la exposición se le puede quitar el coche."""
from random import Random

from ayudas import partida
from ayudas.menus import elegir
from juego import locales
from juego import menus_taller as MT


def _textos(robot):
    return [o.texto() if callable(o.texto) else o.texto for o in robot.app.pila[-1].opciones]


def _concesionario_tomado(p, emp=1, encargado=True):
    c = p.lug("concesionario")
    locales.tomar(p, c, "sin_dueno", elegir=False)
    locales.cambiar_modo(p, c, "propio")
    e = locales.estado(p, c)
    e.update(encargado=encargado, emp=emp)
    return c, e


def _restaurado(p):
    taller = p.lug("taller_chispas")
    restauraciones = p.tal_mio(taller)["restauraciones"]
    restauraciones.append({"modelo": "utilitario", "fases": []})
    return taller, restauraciones


def _comprador_justo(p, precio):
    p.datos["compradores_coches"] = [{"id": "comprador_de_prueba", "peso": 1, "presupuesto_min": precio, "presupuesto_max": precio}]


def _neto(precio):
    return precio - int(precio * locales.AJC("encargado_comision_pct") / 100.0)


def test_restaurado_al_encargado_y_vendido_a_medianoche_al_banco(robot):
    p = partida(robot)
    c, e = _concesionario_tomado(p)
    taller, restauraciones = _restaurado(p)
    MT.menu_restaurar(p, taller)
    menu = robot.app.pila[-1]
    textos = _textos(robot)
    assert any("venderlo por" in t for t in textos)
    tu = next(o for o in menu.opciones if "para venderlo tú" in o.texto)
    enc = next(o for o in menu.opciones if "que lo venda el encargado" in o.texto)
    assert tu.ayuda and enc.ayuda and tu.ayuda != enc.ayuda          # cada una, su ayuda F1
    elegir(robot, enc.texto)
    assert not restauraciones
    coche = e["coches"][-1]
    assert coche["venta_encargado"] is True and coche["restaurado"] is True
    assert "a cargo del encargado" in robot.dicho()
    precio = locales.precio_coche(p, coche, e)
    _comprador_justo(p, precio)
    p.j.cobro_negocios = "banco"
    banco, vendidos = p.j.banco, p.j.stats.get("coches_vendidos_propios", 0)
    p.reloj = 23 * 60 + 30
    p.pasar_horas(1)                                              # pasa la medianoche jugando
    assert coche not in e["coches"]
    assert p.j.stats["coches_vendidos_propios"] == vendidos + 1
    assert p.j.banco - banco >= _neto(precio)
    assert "comisión" in robot.dicho() and "en el banco" in robot.dicho()


def test_el_encargado_gana_menos_que_tu_y_paga_en_mano(robot):
    p = partida(robot)
    c, e = _concesionario_tomado(p, emp=2)
    coche = {"modelo": "utilitario", "robado": False, "dano": 0, "restaurado": True, "venta_encargado": True}
    e["coches"].append(coche)
    precio = locales.precio_coche(p, coche, e)
    _comprador_justo(p, precio)
    p.j.cobro_negocios = "mano"
    dinero = p.j.dinero
    locales.vender_coches_encargados(p, Random(1))
    assert coche not in e["coches"]
    assert p.j.dinero - dinero == _neto(precio) < precio              # con su comisión: tú, en persona, vendes a precio de lista o cerca
    locales.vender_coches_encargados(p, Random(1))                     # una tanda por noche
    assert p.j.dinero - dinero == _neto(precio)


def test_el_dia_que_atiendes_tu_la_exposicion_el_encargado_no_vende(robot):
    p = partida(robot)
    c, e = _concesionario_tomado(p)
    coche = {"modelo": "utilitario", "robado": False, "dano": 0, "restaurado": True, "venta_encargado": True}
    e["coches"].append(coche)
    _comprador_justo(p, locales.precio_coche(p, coche, e))
    e["en_persona"] = p.dia - 1                                      # ayer la llevaste tú: la medianoche de hoy no vende
    locales.vender_coches_encargados(p, Random(1))
    assert coche in e["coches"]


def test_negocio_comprado_con_cobro_recoger_va_a_su_caja(robot):
    p = partida(robot)
    neg = next(l for l in p.lugares.values() if l.tipo == "negocio")
    clase = next(dict(x) for x in locales.clases(p) if x.get("concesionario"))
    clase["lugares"] = [neg.id]
    p.datos["locales_propios"] = [clase] + [x for x in locales.clases(p) if not x.get("concesionario")]
    p.j.propiedades.append(neg.id)
    p.hon_emp(neg).update(encargado=True, emp=1)
    assert any("La exposición" in o.texto for o in locales.opciones_negocio(p, neg, lambda: None))     # se llega a la exposición
    e = locales.estado_comprado(p, neg)
    coche = {"modelo": "utilitario", "robado": False, "dano": 0, "restaurado": True, "venta_encargado": True}
    e["coches"].append(coche)
    precio = locales.precio_coche(p, coche, e)
    _comprador_justo(p, precio)
    p.j.cobro_negocios = "recoger"
    p.j.cajas.pop(neg.id, None)
    dinero = p.j.dinero
    locales.vender_coches_encargados(p, Random(1))
    assert coche not in e["coches"] and p.j.dinero == dinero
    assert p.j.cajas[neg.id] == _neto(precio)
    assert p.recoger_caja(neg) >= _neto(precio) and p.j.cajas[neg.id] == 0


def test_sin_empleados_no_se_ofrece_avisa_y_se_recupera_el_coche(robot):
    p = partida(robot)
    c, e = _concesionario_tomado(p, emp=0)
    taller, restauraciones = _restaurado(p)
    MT.menu_restaurar(p, taller)
    textos = _textos(robot)
    assert not any("que lo venda el encargado" in t for t in textos)
    elegir(robot, next(t for t in textos if "no puede venderlo" in t))
    assert restauraciones and "al menos un empleado" in robot.dicho()
    robot.app.cerrar(robot.app.pila[-1])
    coche = {"modelo": "utilitario", "robado": False, "dano": 0, "restaurado": True, "venta_encargado": True}
    e["coches"].append(coche)
    _comprador_justo(p, locales.precio_coche(p, coche, e))
    locales.vender_coches_encargados(p, Random(1))
    assert coche in e["coches"] and "siguen sin vender" in robot.dicho()
    locales.menu_concesionario(p, c)
    elegir(robot, "Quitarle al encargado el")
    assert coche["venta_encargado"] is False
    elegir(robot, "Dejarle al encargado el")                         # sin empleados, no se lo deja
    assert coche["venta_encargado"] is False
    e["emp"] = 1
    elegir(robot, "Dejarle al encargado el")
    assert coche["venta_encargado"] is True


def test_con_la_opcion_apagada_lo_vendes_siempre_tu(robot):
    p = partida(robot)
    p.cfg["encargado_vende_restaurados"] = False
    c, e = _concesionario_tomado(p)
    taller, _ = _restaurado(p)
    MT.menu_restaurar(p, taller)
    textos = _textos(robot)
    assert any("para venderlo tú" in t for t in textos)
    assert not any("encargado" in t for t in textos)
    coche = {"modelo": "utilitario", "robado": False, "dano": 0, "restaurado": True, "venta_encargado": True}
    e["coches"].append(coche)
    _comprador_justo(p, locales.precio_coche(p, coche, e))
    locales.vender_coches_encargados(p, Random(1))
    assert coche in e["coches"]
