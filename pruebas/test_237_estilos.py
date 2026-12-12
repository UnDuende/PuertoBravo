"""Los estilos de juego (estilos.py, propuesta de un jugador en el foro): un estilo en cada camino, que cambia lo que ya hay.

Cada uno de los doce se elige por los menús, como una persona: el de la banda en el móvil, Territorios, Tu banda, Tu estilo
de banda; el de la vida honrada en el móvil, Tu estilo; el de la policía en la comisaría, siendo agente. Después se mira en
los sistemas de verdad lo que cambia (lo que paga un barrio, el botín de un golpe, lo que vendes en el puesto, lo que cobras
en la sala, lo que pagan los detenidos vivos...) y se provoca su consecuencia propia (el código roto, los comerciantes
hartos, el cargamento perdido, la banda que se desarma, los sobornos que salen a la luz, la comunidad que se enfría, las
trabas desde dentro, la presión de los superiores, el barrio descuidado). Sin estilo, todo como siempre.

Las tiradas se fijan con un azar propio de cada subsistema."""
import json
import os
import random

import pygame
import pytest

from juego import agente as AG, config, estilos as ES, menus_extra, menus_movil, opciones_dep, rutas
from juego import banda_encargos as BE, charla_pasajeros as CH, informante as IN, licitaciones as LI, puesto_mercado as PM
from juego.combate import UMBRAL
from juego.entidades import Jugador
from juego.menus import Menu
from ayudas import partida, elegir, texto, al_juego, camino_corto
from ayudas.menus import opciones_del_menu, secciones_del_menu
from test_171_calle import _persona
from test_171_golpes import _armado, _banda as _banda_golpe, _local, _plan, _sin_azar
from test_171_mando import _a

ESTILOS = {"banda": ("Con código", "Control territorial", "Contrabando y logística", "Golpe y fuga"),
           "honrada": ("Comerciante y empresario", "Trabajo comunitario y servicios", "Investigación y periodismo", "La ley: juez, abogado o fiscal"),
           "policia": ("Patrulla y respuesta", "Investigación y anticorrupción", "Jefe de zona o comisario", "Policía comunitario")}


class Siempre(random.Random):
    """Un azar cuyas tiradas de random() dan siempre lo mismo: 0.0 hace que pase todo lo que puede pasar; 0.999, nada."""

    def __init__(self, valor, eleccion=None):
        super().__init__(7)
        self.valor = valor
        self.eleccion = eleccion

    def random(self):
        return self.valor

    def choice(self, seq):
        return self.eleccion if self.eleccion in seq else super().choice(seq)


def _todo(robot):
    return " | ".join(robot.app.voz.registro)


def _cima(robot):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()[-300:]
    return m


def _p(robot, **kw):
    p = partida(robot, dinero=100000, **kw)
    camino_corto(robot.app)
    p.j.salud = p.j.salud_max
    return p


def _banda(p, n=4):
    b = p.mundo.barrio(*p.pos())
    p.j.territorios = [b["id"]] + [x["id"] for x in p.mundo.barrios if x["id"] != b["id"]][:1]
    p.j.banda, p.j.banda_nombre = n, "Los Nuestros"
    p.j.reputacion = 50
    gente = [("Marta", "m"), ("Rafa", "h"), ("Lucía", "m"), ("Tomás", "h"), ("Inés", "m"), ("Leo", "h")][:n]
    p.j.banda_gente = [{"id": k + 1, "n": nn, "g": g, "punteria": 60, "conduccion": 60, "nervios": 60, "lealtad": 60, "exp": 0, "rango": "soldado"}
                       for k, (nn, g) in enumerate(gente)]
    p.j.estilos.avisado = True
    return b["id"]


def _lealtades(p):
    return [int(f["lealtad"]) for f in p.banda_fichas()]


def _estilo_banda(robot, nombre):
    """Territorios, Tu banda, Tu estilo de banda, y el estilo, con Intro."""
    al_juego(robot)
    menus_extra.territorios(robot.p)
    elegir(robot, "Tu banda")
    elegir(robot, "Tu estilo de banda")
    m = _cima(robot)
    assert m.titulo == "Tu estilo de banda" and all(o.ayuda for o in m.opciones), "cada opción tiene su ayuda con F1"
    o = next(o for o in m.opciones if nombre in texto(o))
    assert "Te da:" in o.ayuda and "Te cuesta:" in o.ayuda and "Cuidado:" in o.ayuda
    elegir(robot, nombre, contiene=True)
    m.refrescar(False)
    return m


def _estilo_honrada(robot, nombre):
    """En el móvil, Tu estilo, La vida honrada, y el estilo."""
    al_juego(robot)
    menus_movil.movil(robot.p)
    elegir(robot, "Tu estilo: qué te da y qué te cuesta")
    elegir(robot, "La vida honrada")
    m = _cima(robot)
    assert all(o.ayuda for o in m.opciones)
    elegir(robot, nombre, contiene=True)
    return m


def _agente(p, rango=1):
    p.cfg["oficio_policia"] = True
    p.j.policia = {"alta": 1, "apercibimientos": 0, "detenciones": 0, "multas": 0, "bajas": 0, "avisos": 0}
    p.j.stats["serv_policia"] = AG.AJ.entero("ascenso_cada") * rango
    assert p.es_agente() and p.rango_policia() == rango


def _comisaria(robot, p):
    """Va andando hasta la comisaría y pulsa Intro."""
    al_juego(robot)
    l = p.lug("comisaria")
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    x, y, _ = p.mundo.plaza_junto_a(l)
    p.j.x, p.j.y = x, y
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    return _cima(robot)


def _estilo_policia(robot, nombre):
    _comisaria(robot, robot.p)
    elegir(robot, "Tu especialidad en la policía")
    m = _cima(robot)
    assert all(o.ayuda for o in m.opciones)
    elegir(robot, nombre, contiene=True)
    return m


def _medianoche(p):
    p.dia_nuevo(p.dia + 1)


# ====================================================================== opciones, datos y lo de siempre
def test_las_opciones_con_su_ayuda_en_vida_y_en_la_foto(robot):
    assert config.POR_DEFECTO["estilos_juego"] is True and config.POR_DEFECTO["estilos_intensidad"] == "normales"
    assert config.OPCIONES["estilos_intensidad"] == ["normales", "suaves", "marcados"]
    robot.nueva_partida()
    ops = opciones_del_menu(robot)
    secciones = secciones_del_menu(robot)
    for k in ("estilos_juego", "estilos_intensidad"):
        assert k in opciones_dep.FOTO, k
        assert ops[k].ayuda and len(ops[k].ayuda) > 150, k
        seccion = next(t for t, claves in secciones if k in claves)
        assert seccion.startswith("Vida, reputación y consecuencias"), (k, seccion)


def test_los_datos_traen_los_doce_con_sus_textos_y_sus_efectos():
    with open(os.path.join(rutas.DATOS, "estilos.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert set(d["ajuste_estilos"][0]) == set(ES.AJ._n) | set(ES.AJ._l) | {"id"}
    sonidos = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(rutas.DATOS, "..", "sonidos", "por_defecto"))}
    encargos = {"encargo_" + e["id"] for e in BE._ENCARGOS_SERIE}
    for camino in ES.CAMINOS:
        es = [e for e in d["estilos"] if e["camino"] == camino]
        assert [e["nombre"] for e in es] == list(ESTILOS[camino])
        for e in es:
            assert all(len(e.get(k, "")) > 40 for k in ("desc", "ventajas", "costes", "consecuencia")), e["id"]
            assert e["sonido"] in sonidos, e["id"]
            assert e["efectos"] and all(x["clave"] in ES.CLAVES or x["clave"] in encargos for x in e["efectos"]), e["id"]
    assert len({(e["camino"], e["id"]) for e in d["estilos"]}) == 12


def test_sin_estilo_todo_como_siempre_y_las_partidas_antiguas_cargan(robot):
    p = _p(robot)
    s = p.sis.estilos
    assert all(s.factor(k) == 1.0 for k in ES.CLAVES) and all(s.suma(k) == 0 for k in ES.CLAVES)
    assert s.factor("encargo_rival") == 1.0 and ES.factor(p, "negocios") == 1.0 and not ES.es(p, "banda", "codigo")
    bid = _banda(p)
    base = p.prot_tributo(bid)
    _estilo_banda(robot, "Control territorial")
    assert p.j.estilos.elegidos == {"banda": "control"} and p.prot_tributo(bid) > base
    p.cfg["estilos_juego"] = False                               # con la opción apagada, nada
    assert p.prot_tributo(bid) == base and s.factor("proteccion_dinero") == 1.0
    p.cfg["estilos_juego"] = True
    # se guarda y se carga; una partida de antes, sin las claves, carga sin estilos
    d = p.j.a_dict()
    assert d["est_elegidos"] == {"banda": "control"}
    otro = Jugador()
    otro.de_dict(d)
    assert otro.estilos.elegidos == {"banda": "control"}
    viejo = {k: v for k, v in d.items() if not k.startswith("est_")}
    otro = Jugador()
    otro.de_dict(viejo)
    assert otro.estilos.elegidos == {} and otro.estilos.comunidad == 50.0


def test_la_intensidad_acerca_o_aleja_cada_efecto(robot):
    p = _p(robot)
    _banda(p)
    _estilo_banda(robot, "Golpe y fuga")
    s = p.sis.estilos
    assert s.factor("golpe_botin") == pytest.approx(1.35) and s.suma("golpe_policia") == pytest.approx(15)
    p.cfg["estilos_intensidad"] = "suaves"
    assert s.factor("golpe_botin") == pytest.approx(1.175) and s.suma("golpe_policia") == pytest.approx(7.5)
    p.cfg["estilos_intensidad"] = "marcados"
    assert s.factor("golpe_botin") == pytest.approx(1.525)


# ====================================================================== tu banda
def test_con_codigo_el_barrio_te_esconde_y_los_golpes_a_rivales_rinden(robot, datos_de_serie):
    p = _p(robot)
    bid = _banda(p)
    p.prot_poner(bid, "nada")
    pv = p.sis.proteccion_vecinos
    tributo = p.prot_tributo(bid) or 1

    def buscado():
        p.j.estrellas, p.j.puntos_busqueda = 1, float(UMBRAL[0])
        p.j.proteccion_vecinos.escondido = -1
        pv.azar = Siempre(0.5)                                   # 50: no llega al 35 de siempre, sí al de un barrio con código
        pv._al_tiempo(0.0, dt=5.0)
        return p.j.estrellas
    assert buscado() == 1, "sin estilo, el barrio no te esconde con esa tirada"
    marta = p.banda_ficha(1)

    def robar():
        st = p.j.banda_encargos
        caja = p.bp()["caja"]
        t = p.sis.banda_encargos.volver({"id": 1, "enc": "rival", "arg": "Los Calaveras", "antes": ""}, azar=Siempre(0.0))
        st.exp.clear()
        return p.bp()["caja"] - caja, t
    sin, t = robar()
    assert "código" not in t
    m = _estilo_banda(robot, "Con código")
    assert p.j.estilos.elegidos["banda"] == "codigo" and "Con código" in robot.dicho()
    assert texto(m.opciones[0]).startswith("Tu estilo: Con código")
    assert buscado() == 0 and "tu banda tiene código" in _todo(robot)
    n, t = robar()
    assert n == int(round(sin * 1.35)) and "el código lo permite" in t and "recuerdan por qué tienen código" in t
    assert p.prot_tributo(bid) <= tributo
    # se rompe atacando a alguien de la calle: la banda y el barrio lo notan, y deja de esconderte
    antes, barrio = _lealtades(p), float(p.prot_lealtad(bid)["lealtad"])
    q = _persona(p, "civil", 4)
    p.danar_persona(q, 5)
    assert "Se ha roto el código" in _todo(robot)
    assert all(a - b == ES.AJ.entero("codigo_roto_lealtad") for a, b in zip(antes, _lealtades(p)))
    assert float(p.prot_lealtad(bid)["lealtad"]) < barrio and p.sis.estilos.suspendido("banda")
    assert p.sis.estilos.factor("esconde_barrio") == 1.0 and buscado() == 1
    assert p.sis.estilos.factor("proteccion_dinero") < 1.0, "el coste sigue aunque se pierdan las ventajas"
    # y cobrando a los puestos pequeños
    p.j.estilos.roto, p.j.estilos.roto_dia = -1, -1
    p.prot_poner(bid, "alta")
    n = p.j.estilos.rupturas
    p.dia_proteccion(azar=Siempre(0.999))
    assert p.j.estilos.rupturas == n + 1 and "cobras a los puestos pequeños" in _todo(robot)
    # la banda se impacienta sin trabajos grandes contra otras bandas
    p.j.estilos.roto = -1
    antes = _lealtades(p)
    p.dia += ES.AJ.entero("codigo_paciencia") + 1
    p.sis.estilos._al_dia(p.dia)
    assert _lealtades(p) == [x - ES.AJ.entero("codigo_impaciencia") for x in antes] and "se impacientan" in _todo(robot)


def test_control_territorial_cobra_mas_y_los_comerciantes_se_hartan(robot, datos_de_serie):
    p = _p(robot)
    bid = _banda(p)
    base = p.prot_tributo(bid)
    _estilo_banda(robot, "Control territorial")
    assert p.prot_tributo(bid) == int(round(base * 1.25))
    # con alguien a cargo y un precio normal, el barrio te es más leal cada noche
    p.banda_ficha(1)["tarea"] = "proteccion:" + bid
    leal = float(p.prot_lealtad(bid)["lealtad"])
    p.dia_proteccion(azar=Siempre(0.999))
    assert float(p.prot_lealtad(bid)["lealtad"]) == leal + ES.AJ("cargo_lealtad") and p.j.estilos.hartazgo.get(bid, 0) == 0
    # caro y sin nadie a cargo: se hartan, y uno cierra
    p.banda_ficha(1)["tarea"] = ""
    p.prot_poner(bid, "abusiva")
    cerrados = int(p.prot_barrio(bid)["cerrados"])
    for _ in range(2):                                            # 2,5 de caro y 1 sin nadie a cargo cada noche: a la segunda, estallan
        p.dia_proteccion(azar=Siempre(0.999, "cierra"))
    assert int(p.prot_barrio(bid)["cerrados"]) == cerrados + 1 and "baja la persiana" in _todo(robot)
    # cobrar deudas va con el estilo
    assert p.sis.estilos.factor("encargo_deuda") == pytest.approx(1.2)


def test_periodista_con_una_banda_de_control_la_denuncia_llega_a_tu_mesa(robot, datos_de_serie):
    p = _p(robot)
    bid = _banda(p)
    _estilo_banda(robot, "Control territorial")
    _estilo_honrada(robot, "Investigación y periodismo")
    assert p.j.estilos.elegidos == {"banda": "control", "honrada": "investigador"}
    al_juego(robot)
    ciudadania = p.j.ciudadania
    t = p.sis.estilos._hartos(bid, "el barrio", p.prot_barrio(bid), Siempre(0.999, "prensa"))
    assert "llega a tu mesa" in t and p.j.ciudadania < ciudadania
    assert int(p.j.proteccion_vecinos.prensa.get(bid, -1)) < p.dia, "la tapas: no sale en la prensa"


def test_contrabando_paga_mas_y_el_cargamento_perdido_cuesta_la_confianza(robot, datos_de_serie):
    p = _p(robot)
    _banda(p)
    con = p.sis.contrabando
    alijo = {"id": "x", "nombre": "unas cajas", "banda": "Los Calaveras", "valor": 2000, "paga": 1000, "sospecha": 1}
    l = p.lug("comisaria")

    def entregar():
        con.st.alijo = dict(alijo)
        d = p.j.dinero
        con.al_entregar(l)
        return p.j.dinero - d
    assert entregar() == 1000
    _estilo_banda(robot, "Contrabando y logística")
    assert entregar() == 1300 and "tu banda vive de las rutas" in _todo(robot)
    # menos retenes, y con la red pagada, menos aún
    assert p.sis.estilos.factor_reten() == pytest.approx(0.75)
    elegir(robot, "Pagar la red", contiene=True)
    assert p.j.estilos.red >= p.dia and "Pagas la red" in robot.dicho()
    assert p.sis.estilos.factor_reten() == pytest.approx(0.75 * ES.AJ("red_reten_pct") / 100.0)
    # un cargamento perdido: los tuyos pierden confianza
    antes = _lealtades(p)
    t = con.perder("Los Calaveras", 2000)
    assert "pierden confianza en ti" in t and _lealtades(p) == [x - ES.AJ.entero("perdido_lealtad") for x in antes]
    # lo que se vende del almacén, y el contacto que habla
    c = p.con()
    c["cajas"], c["valor"] = 10, 100.0
    euros, _ = p.con_vender(None, 5)
    assert euros == int(5 * 100.0 * p.con_mercado() / 100.0 * 1.2)
    p.j.estilos.red = -1
    p.sis.estilos.azar = Siempre(0.0)
    p.sis.estilos._al_dia(p.dia)
    assert c["cajas"] == 5 - max(1, int(5 * ES.AJ("delata_cajas_pct") / 100.0)) and "se ha ido de la lengua" in _todo(robot)


def test_golpe_y_fuga_mas_botin_mas_busqueda_y_la_banda_que_se_desarma(robot, datos_de_serie, monkeypatch):
    _sin_azar(monkeypatch)
    p = _p(robot)
    _banda(p, 4)
    fichas = _banda_golpe(p, 4)                                   # los cuatro a tu lado, para el golpe
    p.j.estilos.avisado = True
    _estilo_banda(robot, "Golpe y fuga")
    al_juego(robot)
    th = p.sis.tratos_hampa
    assert th.golpe_pct("sigilo") == pytest.approx(min(95.0, th.golpe_pct("sigilo")))
    p.cfg["estilos_juego"] = False
    sin = th.golpe_pct("sigilo")
    p.cfg["estilos_juego"] = True
    assert th.golpe_pct("sigilo") == pytest.approx(min(95.0, sin + 15))
    # un golpe preparado: el botín, mayor, y la policía, con un nivel más
    _armado(p)
    arm = _local(p, "armeria")
    _a(p, arm)
    caja = p.caja_de_local(arm)["dinero"]
    assert p.atracar_local(arm, _plan(fichas, conductor=0, caja=1, modelo="sedan"))
    g = p.golpe
    base = next(int(x.get("nivel", 1)) for x in p.mision["def"]["pasos"] if x["tipo"] == "policia")
    assert g["botin"] == int(round(caja * 1.35)) and g["nivel"] == min(5, base + 1)
    # sale mal: la banda se desarma
    p.sis.estilos.azar = Siempre(0.0)
    banda = p.j.banda
    p.fallar_mision("Te han cogido.")
    assert p.j.banda < banda and "la banda se desarma" in _todo(robot)
    al_juego(robot)
    # el escondite se paga cada noche y, tras un golpe bien hecho, enfría la búsqueda
    caja_banda = p.bp()["caja"] = 1000
    p.sis.estilos._al_dia(p.dia)
    assert p.bp()["caja"] == caja_banda - ES.AJ.entero("escondite_dia") and p.j.estilos.escondite == p.dia
    p.j.estrellas, p.j.puntos_busqueda = 2, float(UMBRAL[1])
    p.sis.estilos.al_golpe(True, [])
    assert p.j.estrellas == 1 and "la búsqueda baja" in _todo(robot)
    # sin dinero para el escondite, se impacientan
    p.bp()["caja"], p.j.dinero, p.j.banco = 0, 0, 0
    antes = _lealtades(p)
    p.sis.estilos._al_dia(p.dia + 1)
    assert _lealtades(p) == [x - ES.AJ.entero("escondite_lealtad") for x in antes] and "No llega para el escondite" in _todo(robot)


def test_cambiar_el_estilo_de_la_banda_cuesta_y_hay_que_esperar(robot, datos_de_serie):
    p = _p(robot)
    _banda(p)
    p.bp()["caja"] = 5000
    _estilo_banda(robot, "Con código")
    p.dia += ES.AJ.entero("cambio_dias")
    antes = _lealtades(p)
    m = _estilo_banda(robot, "Contrabando y logística")
    assert p.j.estilos.elegidos["banda"] == "contrabando" and p.bp()["caja"] == 5000 - ES.AJ.entero("banda_cambio_euros")
    assert _lealtades(p) == [x - ES.AJ.entero("banda_cambio_lealtad") for x in antes] and "no les gusta" in robot.dicho()
    assert p.j.estilos.cambios == 1
    elegir(robot, "Golpe y fuga", contiene=True)
    assert p.j.estilos.elegidos["banda"] == "contrabando" and "no se puede volver a cambiar" in robot.dicho()
    assert any("Golpe y fuga" in texto(o) and "no se puede volver a cambiar" in texto(o) for o in m.opciones)


def test_al_tener_banda_el_juego_dice_donde_se_elige_el_estilo(robot):
    p = _p(robot)
    _banda(p)
    p.j.estilos.avisado = False
    al_juego(robot)
    robot.frames(80)
    assert "Tu estilo de banda" in _todo(robot) and p.j.estilos.avisado


# ====================================================================== la vida honrada
def test_empresario_vende_mas_puntua_mas_y_el_concurso_amanado_sale_a_la_luz(robot, datos_de_serie):
    p = _p(robot)
    l = p.lug("lavanderia")
    p.j.propiedades.append(l.id)
    e = p.hon_emp(l)
    e["nivel"], e["rep"] = 3, 90.0
    p.j.ciudadania = 80.0
    LI.AJ.n["anuncio_pct"] = 0
    p.sis.licitaciones.anunciar(random.Random(3))
    oferta = {"lid": l.id, "precio": "normal", "juego": "limpio"}
    puntos = p.sis.licitaciones.puntos(l, oferta, random.Random(1))
    factor = p.sis.clientela.factor(l)
    p.j.puesto_mercado.puesto = "mercado_pb"
    bruto = PM.AJ.entre("venta_min", "venta_max", random.Random(5))
    assert p.sis.puesto_mercado.trabajar(random.Random(5)) == int(bruto)
    _estilo_honrada(robot, "Comerciante y empresario")
    assert p.j.estilos.elegidos == {"honrada": "empresario"}
    al_juego(robot)
    assert p.sis.licitaciones.puntos(l, oferta, random.Random(1)) == pytest.approx(puntos + 10)
    assert p.sis.clientela.factor(l) == pytest.approx(factor * 1.08)
    p.j.puesto_mercado.trabajado = -1
    assert p.sis.puesto_mercado.trabajar(random.Random(5)) == int(bruto * 1.1) and "sabes vender" in robot.dicho()
    # la tentación: te ofrecen amañar el concurso, y lo decides en el móvil
    s = p.sis.estilos
    s.azar = Siempre(0.0)
    s._al_dia(p.dia)
    assert "por debajo de la mesa" not in robot.dicho() and "Lo decides en el móvil" in _todo(robot)
    menus_movil.movil(p)
    elegir(robot, "Tu estilo: qué te da")
    elegir(robot, "Por decidir: amañar el concurso")
    elegir(robot, "Pagar")
    assert "por debajo de la mesa" in robot.dicho() and p.j.estilos.sobornos[0]["tipo"] == "empresa"
    al_juego(robot)
    assert p.sis.licitaciones.puntos(l, oferta, random.Random(1)) == pytest.approx(puntos + 10 + ES.AJ("amano_puntos"))
    # sale a la luz
    ciudadania, rep = p.j.ciudadania, p.hon_emp(l)["rep"]
    s._al_dia(p.dia + 1)
    assert "Ha salido a la luz" in _todo(robot) and p.j.ciudadania < ciudadania and p.hon_emp(l)["rep"] < rep and not p.j.estilos.sobornos


def test_trabajo_comunitario_ayuda_te_esconde_te_piden_y_se_enfria(robot, datos_de_serie):
    p = _p(robot)
    st = p.j.puesto_mercado
    st.puesto = "mercado_pb"
    p.sis.puesto_mercado.ayudar("banco")
    sin = st.banco
    _estilo_honrada(robot, "Trabajo comunitario y servicios")
    al_juego(robot)
    st.ayudas = {}
    p.sis.puesto_mercado.ayudar("banco")
    assert st.banco - sin == pytest.approx(PM.AJ("confianza_ayuda") * 1.5)
    assert p.j.estilos.ayuda == p.dia and p.j.estilos.comunidad == 50.0 + ES.AJ("comunidad_ayuda")
    b = {"id": p.mundo.barrio(*p.pos())["id"], "mapa": p.mundo.id, "nombre": "el barrio"}
    p.sis.emergencias._confianza(b, 10)
    assert p.sis.emergencias.st.barrios[f"{p.mundo.id}:{b['id']}"]["confianza"] == pytest.approx(15)
    assert CH._prob(p, "charla_pct") == pytest.approx(min(100.0, CH.AJ("charla_pct") * 1.3))
    # te buscan: la gente a la que ayudas te esconde
    p.j.estrellas, p.j.puntos_busqueda = 1, float(UMBRAL[0])
    s = p.sis.estilos
    s.azar = Siempre(0.0)
    s._al_tiempo(0.0, dt=5.0)
    assert p.j.estrellas == 0 and "Eres de los que ayudan" in _todo(robot)
    # dos te piden ayuda a la vez: eliges en el móvil
    s._al_dia(p.dia)
    x = next(x for x in p.j.estilos.pendientes if x["tipo"] == "peticion")
    ciudadania = p.j.ciudadania
    menus_movil.movil(p)
    elegir(robot, "Tu estilo: qué te da")
    elegir(robot, "Por decidir: a quién ayudas")
    elegir(robot, "Ayudar a " + x["b"])
    assert p.j.ciudadania > ciudadania and "Nadie se ha ocupado de " + x["a"] in robot.dicho() and not p.j.estilos.pendientes
    al_juego(robot)
    # días sin ayudar: la comunidad se enfría y pierdes lo bueno, pero no lo malo
    p.j.estilos.ayuda, p.j.estilos.comunidad = p.dia - 10, 30.0
    s.azar = Siempre(0.999)
    s._al_dia(p.dia + 1)
    assert p.j.estilos.fria and "deja de contar contigo" in _todo(robot)
    assert s.factor("confianza_ayuda") == 1.0 and s.factor("venta_puesto") == pytest.approx(0.85)


def test_periodista_encuentra_mas_le_amenazan_le_compran_y_sale_a_la_luz(robot, datos_de_serie):
    p = _p(robot)
    inf = p.sis.informante
    inf.buscar(Siempre(0.5))
    assert not inf.st.pruebas, "sin estilo, 50 no llega"
    _estilo_honrada(robot, "Investigación y periodismo")
    al_juego(robot)
    inf.st.buscar_dia = -1
    inf.buscar(Siempre(0.5))
    assert len(inf.st.pruebas) == 1
    # una portada: más prestigio, una amenaza y quien te quiere comprar
    c = inf.vivos()[0]
    inf.st.pendientes = [{"c": c["id"], "t": "Titular"}]
    s = p.sis.estilos
    s.azar = Siempre(0.0)
    p.j.ciudadania, animo = 20.0, p.j.animo
    inf._al_dia(p.dia)
    assert "eres quien saca la verdad" in _todo(robot) and p.j.animo < animo
    assert p.j.ciudadania == pytest.approx(20.0 + IN.AJ("prestigio_publicar") * 1.5)
    x = next(x for x in p.j.estilos.pendientes if x["tipo"] == "prensa")
    dinero = p.j.dinero
    menus_movil.movil(p)
    elegir(robot, "Tu estilo: qué te da")
    elegir(robot, "Por decidir: el dinero de")
    elegir(robot, "Aceptar el dinero")
    assert p.j.dinero == dinero + x["euros"] and inf.exp(c)["entregadas"] == 0 and "se queda en un cajón" in robot.dicho()
    al_juego(robot)
    ciudadania = p.j.ciudadania
    s._al_dia(p.dia + 1)
    assert "Nadie se fía ya" in _todo(robot) and p.j.ciudadania < ciudadania


def test_la_ley_cobra_mas_y_el_juicio_perdido_a_proposito_te_inhabilita(robot, datos_de_serie):
    p = _p(robot)
    ju = p.sis.juicios
    rol = ju.roles()[0]["id"]
    paga = ju.paga(rol, True)
    ju.st.ganados = 4
    exp = ju.experiencia()
    _estilo_honrada(robot, "La ley: juez, abogado o fiscal")
    al_juego(robot)
    assert ju.paga(rol, True) == int(paga * 1.25) and ju.experiencia() == exp - 4 + 6
    # un sobre antes de la vista: te lo guardas y pierdes a propósito
    caso = next(c for c in ju.casos() if not c.get("revision") and "defensa" in (c.get("roles") or ["defensa"]))
    p.sis.estilos.azar = Siempre(0.0)
    dinero, perdidos = p.j.dinero, ju.st.perdidos
    ju.empezar(caso, "defensa")
    m = _cima(robot)
    assert m.titulo == "Un sobre antes del juicio" and "quieren que pierdas" in robot.dicho()
    elegir(robot, "Guardarte el sobre")
    assert ju.st.perdidos == perdidos + 1 and p.j.dinero >= dinero + ES.AJ.entero("soborno_juicio_euros")
    assert p.j.estilos.sobornos[0]["tipo"] == "juicio"
    al_juego(robot)
    p.sis.estilos._al_dia(p.dia + 1)
    assert "Te inhabilitan para la sala" in _todo(robot) and p.j.estilos.inhabilitado > p.dia
    assert "inhabilitad" in ju.motivo(ju.roles()[0])
    # rechazarlo: la vista sigue
    p.j.estilos.inhabilitado = -1
    ju.empezar(caso, "defensa")
    elegir(robot, "Devolver el sobre")
    assert isinstance(_cima(robot), Menu) and _cima(robot).titulo.startswith("La vista")


# ====================================================================== la policía
def test_patrulla_los_vivos_pagan_y_ascienden_y_la_denuncia_frena(robot, datos_de_serie):
    p = _p(robot)
    _agente(p, 1)
    eq = p.sis.policia_equipo
    a = {"vivos": 2}
    sin = eq.extra_vivos(a)
    _estilo_policia(robot, "Patrulla y respuesta")
    assert p.j.estilos.elegidos == {"policia": "patrulla"}
    al_juego(robot)
    assert eq.extra_vivos(a) == int(sin * 1.6)
    cada = AG.AJ.entero("ascenso_cada")
    p.j.stats["serv_policia"] = cada * 2 - 1
    assert p.rango_policia() == 1
    p.sis.estilos.al_aviso(a)
    assert p.rango_policia() == 2, "los detenidos vivos cuentan para ascender"
    # sobornos: con la misma tirada, a quien patrulla le ofrecen
    pb = p.pb()
    pb["rango"], pb["soborno"] = p.rango_policia(), None
    p.dia_policia_bandas(rng=Siempre(0.07))
    assert pb["soborno"], "6 por ciento de siempre por 1,5: con 7 ya te lo ofrecen"
    # una denuncia que prospera frena el ascenso, sin bajarte de rango
    p.cfg["policia_camara"] = True
    p.j.stats["serv_policia"] = cada * 2 + 1
    m0 = p.j.estilos.meritos
    eq._denuncia({"nombre": "Alguien", "grabado": False, "exceso": True})
    assert "Otra denuncia que prospera" in _todo(robot) and p.j.estilos.meritos < m0 and p.rango_policia() == 2


def test_investigacion_revisa_informes_y_audios_con_trabas_y_tu_propio_topo(robot, datos_de_serie):
    p = _p(robot)
    _agente(p, 1)
    th = p.sis.tratos_hampa
    th.st().topo = {"n": "Paco", "g": "h", "desde": 0, "usos": 0, "sospecha": 0.0, "turno": -1, "investiga": -1}
    th._sospecha("sospecha_pregunta")
    uno = th.topo()["sospecha"]
    _estilo_policia(robot, "Investigación y anticorrupción")
    th.topo()["sospecha"] = 0.0
    th._sospecha("sospecha_pregunta")
    assert th.topo()["sospecha"] == pytest.approx(round(uno * 1.5, 1))
    th.topo()["sospecha"] = 0.0
    p.sis.estilos.azar = Siempre(0.0)
    for c in p.sis.informante.corruptos():
        p.sis.informante.exp(c)["rep"] = 100.0
    m = _cima(robot)
    elegir(robot, "Revisar informes y audios", contiene=True)
    dicho = robot.dicho()
    assert "tu propio contacto" in dicho and th.topo()["sospecha"] == ES.AJ("topo_sospecha")
    assert len(p.sis.informante.st.pruebas) == 1 and "encuentras algo contra" in dicho
    assert "te ponen trabas" in dicho or "Has tocado a alguien con poder" in dicho
    assert p.j.estilos.trabas > p.dia
    elegir(robot, "Revisar informes y audios", contiene=True)
    assert "Hoy ya has revisado" in robot.dicho()
    # descubre antes al compañero corrupto, y su denuncia prospera más
    assert p.sis.estilos.factor("corrupto_policia") == 2.0 and p.sis.estilos.suma("corrupto_denuncia") == 25


def test_jefe_reparte_agentes_y_los_superiores_presionan(robot, datos_de_serie):
    p = _p(robot)
    _agente(p, 1)
    _comisaria(robot, p)
    elegir(robot, "Tu especialidad en la policía")
    assert any("Jefe de zona o comisario" in texto(o) and "rango" in texto(o) for o in _cima(robot).opciones), "pide rango alto"
    al_juego(robot)
    _agente(p, 4)
    _estilo_policia(robot, "Jefe de zona o comisario")
    assert p.j.estilos.elegidos == {"policia": "jefe"} and p.j.estilos.delincuencia
    b = p.mundo.barrio(*p.pos())
    coche = {"modelo": "sedan"}
    x, y = p.pos()
    riesgo = p.rb_riesgo(coche, p.mundo, x, y, 12)
    elegir(robot, "Repartir los agentes por barrios")
    elegir(robot, b["nombre"] + ":")
    assert "Mandas refuerzos" in robot.dicho() and p.sis.estilos.reforzado(p.mundo.id, b["id"])
    assert p.rb_riesgo(coche, p.mundo, x, y, 12) == pytest.approx(riesgo * ES.AJ("jefe_robo_pct") / 100.0)
    assert p.sis.estilos.patrullas_aqui() == ES.AJ.entero("jefe_patrullas")
    al_juego(robot)
    # el complemento de mando, y si la zona arde, la presión y el mando que se pierde
    for k, r in p.j.estilos.delincuencia.items():
        r["d"] = 90.0
    dinero = p.j.dinero
    p.sis.estilos._al_dia(p.dia)
    assert p.j.estilos.presion == 1 and "quieren resultados" in _todo(robot)
    for d in range(ES.AJ.entero("jefe_presion_dias")):
        p.sis.estilos._al_dia(p.dia + d + 1)
    assert "policia" not in p.j.estilos.elegidos and "te quitan el mando" in _todo(robot)
    assert p.j.dinero >= dinero


def test_jefe_reforzar_calles_tranquilas_desmotiva_y_aprieta_a_las_bandas(robot, datos_de_serie):
    p = _p(robot)
    _agente(p, 4)
    _estilo_policia(robot, "Jefe de zona o comisario")
    al_juego(robot)
    st = p.j.estilos
    con_banda = next((b for b in p.mundo.barrios if p.banda_de_barrio(b)), None)
    tranquilo = next(b for b in p.mundo.barrios if b is not con_banda)
    st.refuerzos = [f"{p.mundo.id}:{tranquilo['id']}"]
    for k, r in st.delincuencia.items():
        r["d"] = 80.0
    st.delincuencia[str(tranquilo["id"])]["d"] = 2.0
    dinero = p.j.dinero
    p.sis.estilos._al_dia(p.dia)
    assert "La plantilla protesta" in _todo(robot) and p.j.dinero == dinero
    if con_banda is not None:
        n = p.banda_de_barrio(con_banda)
        presion = float(p.pb_banda(n).get("presion", 0))
        st.refuerzos = [f"{p.mundo.id}:{con_banda['id']}"]
        p.sis.estilos._al_dia(p.dia + 1)
        assert float(p.pb_banda(n)["presion"]) == pytest.approx(min(100.0, presion + ES.AJ("jefe_presion_banda")))


def test_policia_comunitario_el_barrio_te_cuenta_y_si_lo_descuidas_se_calla(robot, datos_de_serie):
    p = _p(robot)
    _agente(p, 1)
    _estilo_policia(robot, "Policía comunitario")
    st = p.j.estilos
    assert p.j.estilos.elegidos == {"policia": "proximidad"} and st.barrio and st.fuente
    al_juego(robot)
    x, y = p.pos()
    b = p.mundo.barrio(x, y)
    assert st.barrio["id"] == b["id"]
    s = p.sis.estilos
    assert s.robo_barrio(p.mundo.id, b) == pytest.approx(ES.AJ("fuente_robo_pct") / 100.0)
    assert s.factor("descubierto") == pytest.approx(0.5) and s.factor("intel") == pytest.approx(1.3)
    m0 = st.meritos
    s.al_aviso({"vivos": 0})
    assert st.meritos == pytest.approx(m0 - 0.2), "cada aviso cuenta menos para ascender"
    # si pasan días sin pasar por tu barrio, se callan
    st.visita = p.dia
    s._al_dia(p.dia + ES.AJ.entero("fuente_dias") + 1)
    assert not st.fuente and "ya no te cuentan nada" in _todo(robot)
    assert s.factor("descubierto") == 1.0 and s.robo_barrio(p.mundo.id, b) == 1.0 and s.factor("ascenso") == pytest.approx(0.8)
    s._t = 0.0
    s._al_tiempo(0.0, dt=5.0)
    assert st.fuente and "te vuelven a contar" in _todo(robot)
    # cruce: si te conocen por un rescate, tardan el doble en olvidarte
    p.j.emergencias.barrios[f"{p.mundo.id}:{b['id']}"] = {"nombre": "x", "confianza": 50.0, "saludo": -1, "aviso": -1}
    st.visita = p.dia
    s._al_dia(p.dia + ES.AJ.entero("fuente_dias") + 1)
    assert st.fuente


def test_infiltrado_de_policia_comunitario_le_descubren_menos(robot, datos_de_serie):
    p = _p(robot, policia_bandas=True)
    _agente(p, 2)
    n = p.pb_bandas()[0]

    def descubierto():
        al_juego(robot)
        p.pb_infiltrar(n, rng=Siempre(0.2))
        pasos = [x["tipo"] for x in p.mision["def"]["pasos"]] if p.mision else []
        p.abandonar_mision()
        al_juego(robot)
        p.pb()["hoy"] = -1
        return "eliminar" in pasos
    assert descubierto(), "30 por ciento: con 20, te descubren"
    _estilo_policia(robot, "Policía comunitario")
    assert not descubierto(), "con la mitad, ya no"
