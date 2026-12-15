"""Las relaciones que se tuercen o se estrechan (propuestas del foro): las adicciones de algunas personas de tu vida social
(señales, hablarlo, apoyo, ayuda profesional, redención, fomentarlo y sus consecuencias), proponerle el lado malo a tu
pareja (acepta y lo hacéis, se niega, te deja o te denuncia; que te acompañe en una misión), más formas de tratar a tus
conocidos (mensajes, regalos, ayudar, favores y deudas) y los padrinos de tus ceremonias (la boda, el bautizo o la fiesta
de un hijo y la renovación de los votos). Todo jugado por los menús de una partida real; las opciones, los datos, el
editor y las partidas antiguas."""
import random

import pygame

from ayudas import al_juego, elegir, partida, texto
from ayudas.menus import cambiar_opciones
from juego import adicciones_pareja as AD, config, conocidos_mas as CM, menus_adultos, menus_charla, menus_familia, opciones_dep as dep
from juego import padrinos as PD, pareja_complice as PC
from juego.entidades import Jugador
from juego.menus import Menu
from juego.menus_iglesia import Ceremonia

OPCIONES = (("adicciones_pareja", "si", ["si", "sin_sustancias", "no"]), ("pareja_complice", "si", ["si", "sin_denuncias", "no"]),
            ("conocidos_mas", True, None), ("padrinos", True, None))


class Fijo(random.Random):
    """Un azar que siempre saca lo mismo: 0.0 hace que pase lo que se tira; 0.999, que no."""

    def __init__(self, valor):
        super().__init__(1)
        self.valor = valor

    def random(self):
        return self.valor


def _partida(robot, **opciones):
    base = dict(pareja_familiar=True, vida_en_persona=False, adultos=True)
    return partida(robot, dinero=50000, **dict(base, **opciones))


def _relacion(p, pid, afinidad=60, pareja=False):
    r = p.relacion(pid)
    r.update(afinidad=afinidad, citas=10)
    if pareja:
        r["estado"] = "pareja"
        p.j.pareja = pid
    return r


def _ficha(robot, p, pid):
    al_juego(robot)
    menus_adultos.vida_social(p, directo=pid)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == p.persona_social(pid)["nombre"], m
    return m


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def _hasta_fin(robot, tope=60):
    for _ in range(tope):
        if not any(isinstance(x, Ceremonia) for x in robot.app.pila):
            return
        robot.tecla(pygame.K_RETURN)
        robot.frames(1)
    raise AssertionError("la escena no acaba: " + robot.dicho())


def _dia(p, n=1):
    for _ in range(n):
        p.eventos.emitir("dia_nuevo", dia=p.dia)


# ====================================================================== las opciones
def test_las_opciones_nuevas_en_el_menu(robot):
    hechos = cambiar_opciones(robot, [k for k, _v, _o in OPCIONES])
    for k, v, ops in OPCIONES:
        assert config.POR_DEFECTO[k] == v and k in dep.FOTO, k
        assert hechos[k].despues == (not v if ops is None else ops[1]), k
        if ops is not None:
            assert config.OPCIONES[k] == ops, k


def test_una_partida_antigua_se_lee_sin_nada_de_esto():
    j = Jugador()
    j.de_dict({})
    assert j.adicciones.casos == {} and j.complices.fichas == {} and j.padrinos.elegidos == {}
    j.adicciones.casos["teo"] = {"tipo": "alcohol"}
    otro = Jugador()
    otro.de_dict(j.a_dict())
    assert otro.adicciones.casos == {"teo": {"tipo": "alcohol"}}


# ====================================================================== las adicciones
def test_las_senales_llegan_y_te_lo_cuenta_si_hay_confianza(robot):
    p = _partida(robot)
    _relacion(p, "teo", afinidad=50)
    teo = p.persona_social("teo")
    assert AD.tipo_de(p, teo)["id"] == "alcohol"
    _ficha(robot, p, "teo")
    assert "Hablarle de lo que has notado" not in _textos(robot)          # sin señales, nada que hablar
    p.sis.adicciones.azar = Fijo(0.0)
    _dia(p, 3)
    caso = p.j.adicciones.casos["teo"]
    assert caso["senales"] == 3 and not caso["sabida"]
    assert "Teo" in robot.dicho()
    _ficha(robot, p, "teo")
    elegir(robot, "Hablarle de lo que has notado")
    assert caso["sabida"] and "Bebo más de lo que debería" in robot.dicho()
    t = _textos(robot)
    assert any(x.startswith("Lo que sabes: Teo Barrios tiene problemas con el alcohol") for x in t), t
    assert "Acompañarle y apoyarle" in t and any(x.startswith("Invitarle a unas copas: 30 euros") for x in t)


def test_si_no_hay_confianza_lo_niega(robot):
    p = _partida(robot)
    r = _relacion(p, "teo", afinidad=AD.AJ.entero("confesar_afinidad") - 5)
    caso = p.sis.adicciones.caso("teo", AD.tipo_de(p, p.persona_social("teo")))
    caso["senales"] = 5
    _ficha(robot, p, "teo")
    antes = r["afinidad"]
    elegir(robot, "Hablarle de lo que has notado")
    assert not caso["sabida"] and r["afinidad"] < antes and "Estoy bien, de verdad" in robot.dicho()
    elegir(robot, "Hablarle de lo que has notado", refrescar=True)
    assert "Hoy ya le has sacado el tema" in robot.dicho()


def test_apoyarle_y_la_ayuda_profesional_le_sacan_de_ello(robot):
    p = _partida(robot)
    r = _relacion(p, "valeria", afinidad=80)
    valeria = p.persona_social("valeria")
    caso = p.sis.adicciones.caso("valeria", AD.tipo_de(p, valeria))
    caso.update(senales=3, sabida=True)
    _ficha(robot, p, "valeria")
    nivel, antes = caso["nivel"], r["afinidad"]
    elegir(robot, "Acompañarle y apoyarle")
    assert caso["nivel"] < nivel and caso["ayuda"] > 0 and r["afinidad"] > antes
    p.sis.adicciones.azar = Fijo(0.0)
    dinero = p.j.dinero
    elegir(robot, "Proponerle una asociación de ayuda a jugadores", refrescar=True)
    assert caso["en_terapia"] and p.j.dinero == dinero - 250
    p.sis.adicciones.azar = Fijo(0.999)                         # no recae
    caso["ayuda"] = 70
    for _ in range(AD.AJ.entero("terapia_dias") + 1):
        p.dia += 1
        _dia(p)
    assert caso["redimida"], (caso, robot.dicho())
    assert "Sigo aquí porque tú seguiste aquí" in robot.dicho()
    _ficha(robot, p, "valeria")
    assert any(x.startswith("Valeria Duarte dejó atrás el juego") for x in _textos(robot))


def test_fomentarlo_la_hunde_y_si_es_tu_pareja_te_deja(robot):
    p = _partida(robot)
    r = _relacion(p, "teo", afinidad=50, pareja=True)
    caso = p.sis.adicciones.caso("teo", AD.tipo_de(p, p.persona_social("teo")))
    caso.update(senales=3, sabida=True, salud=30.0)
    ciudadania = p.j.ciudadania
    _ficha(robot, p, "teo")
    for _ in range(3):
        elegir(robot, "Invitarle a unas copas", refrescar=True)
        if p.j.pareja != "teo":
            break
    assert p.j.ciudadania < ciudadania
    assert "Desde el hospital no te coge el teléfono" in robot.dicho()
    assert p.j.pareja == "" and r["estado"] == "ex", robot.dicho()


def test_las_drogas_solo_con_el_contenido_para_adultos_y_la_opcion_en_si(robot):
    p = _partida(robot)
    andres = p.persona_social("andres")
    assert AD.tipo_de(p, andres)["id"] == "sustancias"
    p.cfg["adicciones_pareja"] = "sin_sustancias"
    assert AD.tipo_de(p, andres) is None and AD.tipo_de(p, p.persona_social("teo"))["id"] == "alcohol"
    p.cfg["adicciones_pareja"] = "si"
    p.cfg["adultos"] = False
    assert AD.tipo_de(p, andres) is None
    p.cfg["adicciones_pareja"] = "no"
    assert AD.tipo_de(p, p.persona_social("teo")) is None


# ====================================================================== el lado malo
def test_tu_pareja_acepta_y_lo_haceis_juntos(robot):
    p = _partida(robot)
    _relacion(p, "lucia", afinidad=90, pareja=True)
    p.sis.complices.azar = Fijo(0.0)
    _ficha(robot, p, "lucia")
    elegir(robot, "Proponerle algo al margen de la ley")
    assert robot.app.pila[-1].titulo == "Lo que le propones a Lucía Ferrer"
    assert not any(x.startswith("Pedirle que te acompañe") for x in _textos(robot))     # aún no ha ido contigo
    p.sis.complices.azar = Fijo(0.0)                             # acepta
    elegir(robot, "Llevaros algo de una tienda")
    assert isinstance(robot.app.pila[-1], Ceremonia)
    p.sis.complices.azar = Fijo(0.999)                           # no os pillan
    dinero = p.j.dinero
    _hasta_fin(robot)
    assert p.j.dinero > dinero and p.j.complices.fichas["lucia"]["veces"] == 1, robot.dicho()
    assert "Pensaba que no me lo ibas" not in robot.dicho() and "¿Cuándo empezamos?" in robot.dicho()
    _ficha(robot, p, "lucia")
    elegir(robot, "Proponerle algo al margen de la ley")
    elegir(robot, "Pedirle que te acompañe en tu próxima misión")
    assert p.j.complices.acompana["pid"] == "lucia"
    p.eventos.emitir("mision_empieza", mision="m1")
    assert "Lucía Ferrer va contigo en esto" in robot.dicho()
    p.j.stats["misiones"] = p.j.stats.get("misiones", 0) + 1
    p.eventos.emitir("mision_acaba", mision="m1")
    assert "Lo hemos hecho. Juntos." in robot.dicho() and p.j.complices.acompana == {}


def test_quien_es_recto_te_denuncia_y_sin_denuncias_solo_se_niega(robot):
    p = _partida(robot)
    _relacion(p, "ibai", afinidad=95, pareja=True)
    ibai = p.persona_social("ibai")
    caja = next(x for x in p.datos["planes_complice"] if x["id"] == "caja")
    assert PC.caracter_de(p, ibai)["id"] == "recto" and PC.Complices.probabilidad(p.sis.complices, "ibai", ibai, caja) <= 5
    p.cfg["pareja_complice"] = "sin_denuncias"
    p.sis.complices.azar = Fijo(0.999)                            # se niega y no te deja
    p.sis.complices.proponer("ibai", ibai, caja)
    assert not p.j.complices.fichas["ibai"]["denuncio"] and p.j.puntos_busqueda == 0 and p.j.pareja == "ibai"
    p.cfg["pareja_complice"] = "si"
    p.relacion("ibai")["hoy"].pop("complice", None)
    seq = iter([0.999, 0.0])                                      # no acepta; sí denuncia
    p.sis.complices.azar.random = lambda: next(seq)
    p.sis.complices.proponer("ibai", ibai, caja)
    assert p.j.complices.fichas["ibai"]["denuncio"] and p.j.puntos_busqueda > 0
    assert p.j.pareja == "" and "va a la comisaría" in robot.dicho()


def test_sin_confianza_ni_se_ofrece(robot):
    p = _partida(robot)
    _relacion(p, "noa", afinidad=30)
    _ficha(robot, p, "noa")
    assert "Proponerle algo al margen de la ley" not in _textos(robot)
    p.cfg["pareja_complice"] = "no"
    _relacion(p, "noa", afinidad=95, pareja=True)
    _ficha(robot, p, "noa")
    assert "Proponerle algo al margen de la ley" not in _textos(robot)


# ====================================================================== tus conocidos
def _conocido(p, amistad=50, genero="m", nombre="Marta"):
    k = {"nombre": nombre, "genero": genero, "edad": 30, "oficio": "panadera", "caracter": "amable", "mapa": p.mundo.id, "dia": 1,
         "ultimo": 0, "amistad": amistad}
    p.j.conocidos.append(k)
    return k


def test_mas_con_tus_conocidos(robot):
    p = _partida(robot)
    k = _conocido(p)
    menus_charla.conocidos(p)
    elegir(robot, "Más con Marta")
    assert robot.app.pila[-1].titulo == "Más con Marta"
    elegir(robot, "Mandarle un mensaje")
    assert k["amistad"] == 52
    elegir(robot, "Mandarle un mensaje")
    assert k["amistad"] == 52 and "Hoy ya le has escrito" in robot.dicho()
    elegir(robot, "Mandarle un regalo a domicilio")
    dinero = p.j.dinero
    elegir(robot, "Dos entradas para un concierto")
    assert k["amistad"] == 60 and p.j.dinero == dinero - 65
    elegir(robot, "Pedirle dinero prestado", contiene=True, refrescar=True)
    assert k["debe"] == 200 and k["amistad"] == 55
    elegir(robot, "Pedirle que hable bien de ti", refrescar=True)
    assert "Mejor dejarlo unos días" in robot.dicho()            # hace poco del préstamo
    p.dia = k["debe_dia"] + 1
    _dia(p)
    assert k["amistad"] == 51 and "aún le debes 200 euros" in robot.dicho()
    elegir(robot, "Devolverle lo que te prestó", refrescar=True)
    assert k["debe"] == 0 and k["amistad"] == 56


def test_echarle_una_mano_cuando_tiene_un_apuro(robot):
    p = _partida(robot)
    k = _conocido(p, amistad=20, genero="h", nombre="Luis")
    p.datos["ajuste_conocidos_mas"] = [{"id": "general", "apuro_pct": 100}]
    CM.AJ.configurar(p.datos)
    assert CM.apuro(p, k) is not None
    dia, hora = p.dia, p.reloj
    menus_charla.conocidos(p)
    elegir(robot, "Más con Luis")
    elegir(robot, "Ofrecerle tu ayuda")
    assert k["amistad"] > 20 and (p.dia, p.reloj) != (dia, hora) and "Le echas una mano a Luis" in robot.dicho()
    k["mapa"] = "otra_parte"
    k.pop("hoy_mas")
    elegir(robot, "Ofrecerle tu ayuda", refrescar=True)
    assert "para echarle una mano tienes que estar allí" in robot.dicho()


# ====================================================================== los padrinos
def test_los_padrinos_de_la_boda(robot):
    p = _partida(robot)
    r = _relacion(p, "ruben", afinidad=90, pareja=True)
    r["compromiso"] = "prometidos"
    k = _conocido(p, amistad=40)
    _relacion(p, "sole", afinidad=50)
    _ficha(robot, p, "ruben")
    elegir(robot, "Padrinos de la boda: sin elegir")
    t = _textos(robot)
    assert "Marta: elegirle" in t and "Sole Navas: elegirle" in t and not any(x.startswith("Rubén") for x in t)
    elegir(robot, "Marta: elegirle")
    assert k["amistad"] == 50 and "Será un honor" in robot.dicho()
    elegir(robot, "Sole Navas: elegirle", refrescar=True)
    assert [c["nombre"] for c in p.j.padrinos.elegidos["boda:ruben"]] == ["Marta", "Sole Navas"]
    al_juego(robot)
    r["compromiso"] = "casados"
    robot.frames(80)
    assert "boda:ruben" in p.j.padrinos.celebradas and k["amistad"] == 58 and "a vuestro lado todo el día: Marta y Sole Navas" in robot.dicho()


def test_el_bautizo_de_un_hijo_con_sus_padrinos(robot):
    p = _partida(robot, tener_hijos=True)
    _relacion(p, "andres", afinidad=90, pareja=True)
    k = _conocido(p, amistad=40, nombre="Paco", genero="h")
    h = p.fam_nacer("Lucas", sexo="h", via="parto", pareja=p.j.pareja)
    menus_familia.menu_hijo(p, h)
    elegir(robot, "Padrinos de Lucas")
    elegir(robot, "Paco: elegirle")
    robot.tecla(pygame.K_ESCAPE)
    dinero, animo = p.j.dinero, p.j.animo
    elegir(robot, "Celebrar el bautizo: 400 euros", refrescar=True)
    assert isinstance(robot.app.pila[-1], Ceremonia)
    _hasta_fin(robot)
    assert p.j.dinero == dinero - 400 and p.j.animo > animo and k["amistad"] > 50
    assert f"hijo:{h['id']}:bautizo" in p.j.padrinos.celebradas and "con la vela encendida: Paco" in robot.dicho()
    assert any(x.startswith("El bautizo de Lucas ya se celebró, con Paco") for x in _textos(robot)), _textos(robot)


def test_renovar_los_votos_casados(robot):
    p = _partida(robot)
    r = _relacion(p, "lucia", afinidad=70, pareja=True)
    r["compromiso"] = "casados"
    _ficha(robot, p, "lucia")
    antes = r["afinidad"]
    elegir(robot, "La renovación de los votos: 600 euros")
    _hasta_fin(robot)
    assert r["afinidad"] > antes and "votos:lucia:votos" in p.j.padrinos.celebradas
    _ficha(robot, p, "lucia")
    assert not any(x.startswith("La renovación de los votos") for x in _textos(robot))


def test_sin_la_opcion_no_hay_padrinos(robot):
    p = _partida(robot, padrinos=False)
    r = _relacion(p, "ruben", afinidad=90, pareja=True)
    r["compromiso"] = "prometidos"
    _ficha(robot, p, "ruben")
    assert not any(x.startswith("Padrinos de la boda") for x in _textos(robot))
    assert PD.candidatos(p) == [] or all(c["ref"] != "ruben" for c in PD.candidatos(p))


# ====================================================================== el editor y los datos
def test_el_editor_tiene_la_adiccion_y_el_caracter_de_cada_persona():
    from editor import esquema
    for nombre in ("persona", "perfil_citas"):
        claves = [x["k"] for x in esquema.ESQUEMAS[nombre]["campos"]]
        assert "adiccion" in claves and "complice" in claves, nombre
    secciones = [s[0] for s in esquema.SECCIONES]
    for k in ("adicciones", "caracteres_complice", "planes_complice", "favores_conocidos", "ceremonias"):
        assert k in secciones, k
