"""El contrabando pesado (juego/contrabando_pesado.py y juego/menus_contrabando.py): la mercancía de las bandas escondida en
el tráiler, los retenes de la carretera (barato, el que pide más y el que no acepta dinero: abrir la caja, dar la vuelta,
saltárselo o abandonar el tráiler), la báscula que mira la caja, los cargamentos por avión con los agentes de la pista, las
trastiendas ocultas de tus negocios y la confianza de las bandas cuando se pierde su mercancía.

Se juega como una persona: la central de cargas, el viaje por la carretera con su retén, el almacén y el negocio se
manejan por sus menús con las teclas."""
import random

import pygame

from juego import carretera as C, carretera_viaje as CV, config, contrabando_pesado as CP, menus_carretera, menus_imperio, menus_lugar, menus_lugares
from juego import opciones_dep as dep
from juego.entidades import Jugador
from juego.menus import Menu
from ayudas import al_juego, elegir, partida, texto
from ayudas.menus import cambiar_opciones

OPCIONES = ("contrabando_trailer", "retenes", "contrabando_avion", "trastiendas", "banda_confianza")
BANDAS = ("Los Tiburones", "Los Lagartos", "Los Calaveras", "Los Cuervos", "Los Barrenos")


def _menu(robot):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()[-300:]
    return m


def _textos(robot):
    return [texto(o) for o in _menu(robot).opciones]


def _oir(p):
    """Apunta los sonidos que suenan en la partida."""
    oidos = []
    original = p.son

    def son(nombre, xy=None, **kw):
        oidos.append(nombre)
        return original(nombre, xy, **kw)
    p.son = son
    return oidos


def _al_volante(p, lugar=None):
    x, y = (lugar.x, lugar.y) if lugar is not None else p.pos()
    v = p.crear_vehiculo("trailer", x, y, 0, None)
    p.j.x, p.j.y = x, y
    p._subir(v, False, callar=True)
    return v


def _encargo(p, destino="vs_salida_sur", mapa="villaseca", paga=1000):
    p.j.carretera.encargo = {"carga": "prueba", "nombre": "cajas de prueba", "tipo": "normal", "ton": 12, "destino": destino, "mapa": mapa,
                             "km": 30, "paga": paga, "sobrepeso": False, "estado": 100.0, "desde": 0, "plazo": None, "empresa": False,
                             "saltadas": 0, "pesado": False}
    return p.j.carretera.encargo


def _alijo(p, banda="Los Tiburones", valor=6000, paga=1800):
    p.j.contrabando.alijo = {"id": "tabaco", "nombre": "cajas de tabaco sin precinto", "banda": banda, "valor": valor, "paga": paga, "sospecha": 10}


def _reten_solo(p, tipo, soborno=200):
    p.datos["retenes"] = [{"id": "prueba", "tipo": tipo, "soborno": soborno, "peso": 1, "sonido": "sirena", "texto": "Una agente de prueba en el arcén."}]


def _viaje_con_reten(robot, p, tipo, soborno=200):
    """Al volante de un tráiler con un encargo y algo escondido, por la carretera del norte, hasta que sale el retén."""
    v = _al_volante(p)
    _encargo(p)
    _alijo(p)
    _reten_solo(p, tipo, soborno)
    C.AJ.n["suceso_cada_km"] = 0
    p.cfg["carretera_trafico"] = "sin"
    CP.AJ.n["reten_pct"] = 100
    l = p.lug("salida_norte")
    dest = p.lug(l.get("a_lugar"))
    vj = CV.Viaje(p, v, l, dest, p.mapas[dest.mapa], 20.0, azar=random.Random(7))
    assert vj.km_reten is not None and 0 < vj.km_reten < vj.total
    robot.app.abrir(vj)
    vj.parada_sig = len(vj.ruta["paradas"])
    vj.km, vj.vel = vj.km_reten + 0.001, 80.0
    robot.frames(1)
    m = _menu(robot)
    assert m.titulo == "Retén en la carretera" and vj.en_parada == -1 and vj.vel == 0
    assert "Una agente de prueba en el arcén" in robot.dicho()
    return v, vj


# ====================================================================== las opciones y lo que se guarda
def test_las_opciones_existen_viajan_con_la_partida_y_se_cambian_en_el_menu(robot):
    for k in OPCIONES:
        assert k in config.POR_DEFECTO and k in dep.FOTO, k
    assert config.POR_DEFECTO["retenes"] == "normal" and config.OPCIONES["retenes"] == ["normal", "blandos", "duros", "sin"]
    partida(robot)
    cambios = cambiar_opciones(robot, OPCIONES)
    for k, c in cambios.items():
        assert c.ayuda and len(c.ayuda) > 60, k                 # cada una con su ayuda F1
        assert c.seccion.startswith("La calle"), (k, c.seccion)


def test_se_guarda_con_la_partida_y_una_partida_antigua_carga(robot):
    p = partida(robot)
    _alijo(p)
    p.j.contrabando.deudas = {"Los Cuervos": 900}
    p.j.contrabando.trastiendas = {"bar_puerto": 4}
    d = p.j.a_dict()
    assert d["cp_alijo"]["banda"] == "Los Tiburones" and d["cp_deudas"] == {"Los Cuervos": 900}
    j2 = Jugador()
    j2.de_dict(d)
    assert j2.contrabando.alijo["valor"] == 6000 and j2.contrabando.trastiendas == {"bar_puerto": 4}
    vieja = {k: v for k, v in d.items() if not k.startswith("cp_")}      # una partida de antes del contrabando
    j3 = Jugador()
    j3.de_dict(vieja)
    assert j3.contrabando.alijo == {} and j3.contrabando.deudas == {} and j3.contrabando.entregas == 0


# ====================================================================== esconder y entregar
def test_en_la_central_se_esconde_la_mercancia_y_se_cobra_al_descargar(robot):
    p = partida(robot, dinero=100000)
    oidos = _oir(p)
    l = p.lug("pb_cargas")
    _al_volante(p, lugar=l)
    menus_carretera.central(p, l)
    elegir(robot, "Mercancía de las bandas")
    assert _menu(robot).titulo == "Mercancía de las bandas"
    o = p.sis.contrabando.ofertas(l)[0]
    elegir(robot, o["banda"] + ": " + o["nombre"])               # sin encargo cargado, no
    assert not p.j.contrabando.alijo and "Primero carga un encargo" in robot.dicho()
    al_juego(robot)
    oferta = p.sis.carretera.ofertas(l)[0]
    p.sis.carretera.aceptar(oferta)
    menus_carretera.central(p, l)
    elegir(robot, "Mercancía de las bandas")
    assert len([t for t in _textos(robot) if "Te pagan" in t]) == CP.AJ.entero("ofertas")
    elegir(robot, o["banda"] + ": " + o["nombre"])
    a = p.j.contrabando.alijo
    assert a["id"] == o["id"] and a["banda"] == o["banda"] and "carga_cajas" in oidos
    assert "entre los palés" in robot.dicho() and _menu(robot).titulo != "Mercancía de las bandas"
    al_juego(robot)
    dest = p.lug(oferta["destino"])
    v = p.j.veh
    p.cambiar_mapa(dest.mapa, dest.x, dest.y, 0.0, "")
    v.x, v.y, v.vel = dest.x, dest.y, 0.0
    dinero, rep = p.j.dinero, p.rep_banda(o["banda"])
    robot.frames(3)
    assert not p.j.carretera.encargo and not p.j.contrabando.alijo and p.j.contrabando.entregas == 1
    assert p.j.dinero == dinero + oferta["paga"] + o["paga"] and "en un sobre" in robot.dicho() and "dinero" in oidos
    assert p.rep_banda(o["banda"]) == rep + CP.AJ("rep_entrega") and p.hon()["negro"] >= o["paga"]


def test_anular_el_encargo_devuelve_la_mercancia_sin_perdidas(robot):
    p = partida(robot, dinero=1000)
    _al_volante(p)
    _encargo(p)
    _alijo(p)
    p.sis.carretera.cancelar()
    assert not p.j.contrabando.alijo and not p.j.contrabando.deudas and p.rep_banda("Los Tiburones") == 0
    assert "sacan su mercancía" in robot.dicho()


def test_la_peligrosa_derramada_pierde_lo_escondido(robot):
    p = partida(robot, dinero=10000)
    _al_volante(p)
    _encargo(p)
    _alijo(p)
    p.sis.carretera.derrame()
    assert not p.j.contrabando.alijo and p.j.contrabando.deudas["Los Tiburones"] == 3000
    assert p.rep_banda("Los Tiburones") < 0 and "Te reclaman" in robot.dicho()


def test_el_control_de_la_bascula_puede_mirar_la_caja(robot):
    p = partida(robot, dinero=20000)
    _al_volante(p)
    enc = _encargo(p)
    _alijo(p)
    enc["saltadas"] = 1

    class Siempre:
        def random(self):
            return 0.0
    assert p.sis.carretera.control_al_llegar(azar=Siempre())
    assert not p.j.contrabando.alijo and "aparece lo escondido" in robot.dicho()
    assert p.j.dinero < 20000 - C.AJT.entero("multa_bascula") - CP.AJ.entero("pillado_multa") + 1


# ====================================================================== los retenes
def test_sin_nada_escondido_o_sin_retenes_no_hay_reten(robot):
    p = partida(robot)
    CP.AJ.n["reten_pct"] = 100
    _al_volante(p)
    assert p.sis.contrabando.km_reten(20.0) is None              # sin mercancía escondida
    _alijo(p)
    assert p.sis.contrabando.km_reten(20.0) is not None
    p.cfg["retenes"] = "sin"
    assert p.sis.contrabando.km_reten(20.0) is None
    p.cfg["retenes"] = "normal"
    p.cfg["contrabando_trailer"] = False
    assert p.sis.contrabando.km_reten(20.0) is None


def test_con_retenes_duros_salen_mas_agentes_que_no_aceptan_dinero(robot):
    p = partida(robot)
    _alijo(p)

    def cuenta(rigor):
        p.cfg["retenes"] = rigor
        azar = random.Random(3)
        return sum(1 for _ in range(400) if p.sis.contrabando.elegir_reten(azar)["tipo"] != "barato")
    assert cuenta("blandos") < cuenta("normal") < cuenta("duros")


def test_el_reten_barato_se_arregla_con_poco_y_sigues(robot, datos_de_serie):
    p = partida(robot, dinero=1000)
    oidos = _oir(p)
    v, vj = _viaje_con_reten(robot, p, "barato", soborno=150)
    assert "Darle 150 euros con los papeles" in _textos(robot) and not any("Saltarte" in t for t in _textos(robot))
    robot.tecla(pygame.K_ESCAPE)                                  # Escape no se salta el retén
    assert _menu(robot).titulo == "Retén en la carretera"
    elegir(robot, "Darle 150 euros")
    assert robot.app.pila[-1] is vj and vj.en_parada is None and not vj.hecho
    assert p.j.dinero == 850 and p.j.contrabando.alijo and "te hace un gesto: sigue" in robot.dicho() and "dinero" in oidos
    km = vj.km
    robot.frames(3, mantener=(pygame.K_UP,))
    assert vj.km > km                                             # el viaje sigue


def test_solo_los_papeles_y_no_lo_ven(robot, datos_de_serie):
    p = partida(robot, dinero=1000)
    _viaje_con_reten(robot, p, "barato")
    CP.AJ.n["registro_pct"] = 0
    elegir(robot, "Enseñarle solo los papeles")
    assert p.j.dinero == 1000 and p.j.contrabando.alijo and "No ven nada" in robot.dicho()


def test_el_que_nota_algo_pide_mas_y_si_no_cuela_hay_que_decidir_y_saltarse_el_reten(robot, datos_de_serie):
    p = partida(robot, dinero=5000)
    oidos = _oir(p)
    v, vj = _viaje_con_reten(robot, p, "sospecha", soborno=300)
    pide = int(round(300 * CP.AJ("sospecha_pide_pct") / 100.0))
    assert "Pagarle lo que pide: {} euros".format(pide) in _textos(robot) and "va a pedir más" in robot.dicho()
    CP.AJ.n["regateo_pct"] = 0
    elegir(robot, "Ofrecerle 300 euros")
    ops = _textos(robot)
    assert p.j.dinero == 5000 and "Me tomas por tonto" in robot.dicho()
    assert {"Dejar que abran la caja", "Dar la vuelta antes de que abran", "Saltarte el retén acelerando", "Abandonar el tráiler y huir a pie"} <= set(ops)
    CP.AJ.n["saltar_pct"] = 100
    salud = v.salud
    elegir(robot, "Saltarte el retén")
    assert robot.app.pila[-1] is vj and not vj.hecho and p.j.contrabando.alijo
    assert p.j.puntos_busqueda > 0 and v.salud == salud - CP.AJ("saltar_dano") and "ahora te buscan" in robot.dicho() and "sirena" in oidos


def test_el_que_no_acepta_dinero_abre_la_caja_y_la_banda_pierde_la_confianza(robot, datos_de_serie):
    p = partida(robot, dinero=10000)
    oidos = _oir(p)
    _viaje_con_reten(robot, p, "honrado")
    assert not any(t.startswith("Darle") or t.startswith("Pagarle") for t in _textos(robot))
    CP.AJ.n["registro_sospecha_pct"] = 100
    antecedentes = len(p.hon_antecedentes())
    elegir(robot, "Dejar que abran la caja")
    st = p.j.contrabando
    assert not st.alijo and st.perdidos == 1 and st.deudas["Los Tiburones"] == 3000 and p.j.carretera.encargo
    assert p.j.dinero == 10000 - CP.AJ.entero("pillado_multa") and len(p.hon_antecedentes()) > antecedentes
    perdida = CP.AJ("rep_perdida") + CP.AJ("rep_perdida_mil") * 6
    assert p.rep_banda("Los Tiburones") == -perdida and "esposas" in oidos and "Te reclaman 3000 euros" in robot.dicho()


def test_dar_la_vuelta_en_el_reten_salva_la_carga(robot, datos_de_serie):
    p = partida(robot)
    origen = p.mundo.id
    _viaje_con_reten(robot, p, "honrado")
    vj = robot.app.pila[-2]
    elegir(robot, "Dar la vuelta")
    assert vj.hecho and robot.app.pila[-1] is p and p.mundo.id == origen
    assert p.j.contrabando.alijo and p.j.carretera.encargo and "apunta algo en su libreta" in robot.dicho()


def test_abandonar_el_trailer_y_huir_a_pie(robot, datos_de_serie):
    p = partida(robot)
    v, vj = _viaje_con_reten(robot, p, "honrado")
    elegir(robot, "Abandonar el tráiler")
    assert vj.hecho and robot.app.pila[-1] is p and p.j.veh is None and v not in p.vehiculos
    assert not p.j.carretera.encargo and not p.j.contrabando.alijo and p.j.contrabando.deudas["Los Tiburones"] == 3000
    assert "te pierdes campo a través" in robot.dicho() and p.j.puntos_busqueda > 0


def test_la_banda_no_da_mas_hasta_que_pagas_la_deuda(robot):
    p = partida(robot, dinero=50000)
    l = p.lug("pb_cargas")
    _al_volante(p, lugar=l)
    p.sis.carretera.aceptar(p.sis.carretera.ofertas(l)[0])
    o = p.sis.contrabando.ofertas(l)[0]
    p.j.contrabando.deudas = {o["banda"]: 2500}
    menus_carretera.central(p, l)
    elegir(robot, "Mercancía de las bandas")
    elegir(robot, o["banda"] + ": " + o["nombre"])
    assert not p.j.contrabando.alijo and "les pagues los 2500 euros" in robot.dicho()
    rep = p.rep_banda(o["banda"])
    elegir(robot, "Pagar a " + o["banda"])
    assert not p.sis.contrabando.deudas() and p.j.dinero == 50000 - 2500 and p.rep_banda(o["banda"]) == rep + CP.AJ("rep_saldar")
    elegir(robot, o["banda"] + ": " + o["nombre"])
    assert p.j.contrabando.alijo["id"] == o["id"]


def test_sin_la_confianza_de_las_bandas_solo_pierdes_tu(robot):
    p = partida(robot)
    p.cfg["banda_confianza"] = False
    _alijo(p)
    assert p.sis.contrabando.perder_alijo() == "" and not p.j.contrabando.deudas and p.rep_banda("Los Tiburones") == 0


def test_llegando_de_un_salto_tambien_puede_haber_reten(robot, datos_de_serie):
    p = partida(robot, dinero=1000)
    p.cfg["carretera_conducir"] = "nunca"
    l = p.lug("salida_norte")
    _al_volante(p, lugar=l)
    _encargo(p)
    _alijo(p)
    _reten_solo(p, "honrado")
    CP.AJ.n["reten_pct"] = 100
    menus_lugares.salida(p, l)
    elegir(robot, "Tomar la carretera")
    assert p.mundo.id == "villaseca" and _menu(robot).titulo == "Retén en la carretera"
    ops = _textos(robot)
    assert "Saltarte el retén acelerando" in ops and not any(t.startswith("Dar la vuelta") for t in ops)    # sin carretera, no hay vuelta


# ====================================================================== los cargamentos por avión
def _almacen(p):
    l = p.lug("almacen_contrabando")
    p.imp()["locales"].append(l.id)
    p.j.x, p.j.y = l.x, l.y
    return l


def test_por_avion_hace_falta_la_confianza_y_los_agentes_de_la_pista(robot):
    p = partida(robot, dinero=100000)
    oidos = _oir(p)
    l = _almacen(p)
    CP.AJ.n["avion_ofertas"] = 3
    menus_imperio.contrabando(p, l)
    almacen = _menu(robot)
    elegir(robot, "Cargamentos por avión")
    assert _menu(robot) is almacen and "entrega antes 3 cargamentos" in robot.dicho()
    p.j.contrabando.entregas = 3
    for b in BANDAS:
        p.cambiar_rep_banda(b, 40, hablar=False)
    elegir(robot, "Cargamentos por avión")
    assert _menu(robot).titulo == "Cargamentos por avión"
    vuelos = p.sis.contrabando.vuelos(l)
    assert len(vuelos) == 3
    # 1. Pagando generoso, con riesgo cero: las cajas que son tuyas llegan al almacén
    CP.AJ.n["avion_riesgo_generoso"] = 0
    o = vuelos[0]
    cajas, rep = int(p.con()["cajas"]), p.rep_banda(o["banda"])
    elegir(robot, o["nombre"])
    assert _menu(robot).titulo == "Los agentes de la pista"
    elegir(robot, "generoso", contiene=True)
    assert int(p.con()["cajas"]) == cajas + p.sis.contrabando.parte(o) and p.j.contrabando.vuelos == 1
    assert p.rep_banda(o["banda"]) == rep + CP.AJ("rep_vuelo") and p.j.dinero == 100000 - CP.AJ.entero("avion_generoso")
    assert "avion_despegue" in oidos and "aterrizaje" in oidos and "miran hacia otro lado" in robot.dicho()
    assert _menu(robot).titulo == "Cargamentos por avión"
    # 2. Un agente que no conoces: el avión da la vuelta y no se pierde nada
    CP.AJ.n["avion_nuevo_pct"] = 100
    o = p.sis.contrabando.vuelos(l)[0]
    cajas = int(p.con()["cajas"])
    elegir(robot, o["nombre"])
    elegir(robot, "lo normal", contiene=True)
    assert _menu(robot).titulo == "Un agente que no conoces" and "no conoces" in robot.dicho()
    elegir(robot, "Que el avión dé la vuelta")
    assert int(p.con()["cajas"]) == cajas and not p.sis.contrabando.deudas() and "vuelva por donde vino" in robot.dicho()
    # 3. Sin pagar a nadie, y alguien habla: se pierde todo y la banda lo nota
    CP.AJ.n["avion_riesgo_sin"] = 100
    CP.AJ.n["avion_nuevo_pct"] = 0
    o = p.sis.contrabando.vuelos(l)[0]
    dinero = p.j.dinero
    elegir(robot, o["nombre"])
    elegir(robot, "No pagar a nadie")
    assert int(p.con()["cajas"]) == cajas and p.sis.contrabando.deudas()[o["banda"]] == int(round(o["valor"] * CP.AJ("deuda_pct") / 100.0))
    assert p.j.dinero == dinero - CP.AJ.entero("avion_multa") and p.j.puntos_busqueda > 0 and "Requisan el avión" in robot.dicho()
    assert not p.sis.contrabando.vuelos(l)                         # hoy no quedan más


def test_sin_la_opcion_el_almacen_no_tiene_aviones(robot):
    p = partida(robot)
    l = _almacen(p)
    p.cfg["contrabando_avion"] = False
    menus_imperio.contrabando(p, l)
    assert not any("avión" in t for t in _textos(robot))


# ====================================================================== las trastiendas
def test_la_trastienda_oculta_guarda_cajas_que_la_redada_del_almacen_no_encuentra(robot):
    p = partida(robot, dinero=100000)
    oidos = _oir(p)
    alm = _almacen(p)
    p.con()["cajas"], p.con()["valor"] = 12, 300.0
    l = p.lug("bar_puerto")
    p.j.propiedades.append(l.id)
    menus_lugar._negocio(p, l)
    elegir(robot, "Levantar una trastienda oculta")
    assert p.j.contrabando.trastiendas == {l.id: 0} and "martillo" in oidos and "pared falsa" in robot.dicho()
    elegir(robot, "Esconder 5 cajas")
    assert p.j.contrabando.trastiendas[l.id] == 5 and p.con()["cajas"] == 7
    assert any(t.startswith("Trastienda oculta: 5 cajas de 25") for t in _textos(robot))
    import juego.imperio as I
    I.AJ_CON.n["redada_base"] = 100                                # redada segura en el almacén
    p.dia_imperio()
    assert p.con()["cajas"] == 0 and p.j.contrabando.trastiendas[l.id] == 5
    elegir(robot, "Llevar 5 cajas al almacén")
    assert p.con()["cajas"] == 5 and p.j.contrabando.trastiendas[l.id] == 0
    elegir(robot, "Esconder 5 cajas")
    CP.AJ.n["trastienda_redada_base"] = 100                         # una inspección da con ella
    dinero = p.j.dinero
    p.eventos.emitir("dia_nuevo", dia=p.dia)
    assert p.j.contrabando.trastiendas[l.id] == 0 and p.j.dinero <= dinero - CP.AJ.entero("trastienda_multa") and "pared falsa" in robot.dicho()
    assert alm.id in p.imp()["locales"]


def test_vender_el_negocio_lleva_la_trastienda_al_almacen(robot):
    p = partida(robot)
    _almacen(p)
    p.con()["cajas"] = 0
    p.j.contrabando.trastiendas = {"bar_puerto": 6}
    CP.AJ.n["trastienda_redada_base"] = 0
    p.sis.contrabando._al_dia(p.dia)                              # bar_puerto no es tuyo
    assert p.j.contrabando.trastiendas == {} and p.con()["cajas"] == 6 and "las lleva al almacén" in robot.dicho()


def test_sin_almacen_o_en_una_discoteca_no_hay_trastienda(robot):
    p = partida(robot, dinero=100000)
    l = p.lug("bar_puerto")
    p.j.propiedades.append(l.id)
    assert not p.sis.contrabando.puede_trastienda(l)              # sin almacén de contrabando
    _almacen(p)
    assert p.sis.contrabando.puede_trastienda(l)
    p.cfg["trastiendas"] = False
    assert not p.sis.contrabando.puede_trastienda(l)
