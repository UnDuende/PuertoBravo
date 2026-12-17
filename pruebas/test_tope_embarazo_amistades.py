"""Tres propuestas de GitHub: el tope diario de ingresos en el banco (con grados, también para el dinero negro), el embarazo
sin buscarlo tras una noche sin protección con tu pareja, y las amistades sin dramas (una salida de amigos no es un ligue,
los celos de tu pareja con su opción y los planes de amigos con tus conocidos). Igual para protagonistas hombres y mujeres."""
import random

from ayudas import elegir, partida, texto
from ayudas.menus import cambiar_opciones
from juego import amistades as AM, capo, config, embarazo_imprevisto as EI, encuentros, menus_adultos, menus_capo, menus_charla
from juego import opciones_dep as dep
from juego.menus import Dialogo, Menu

from test_183_hijos import _cerrar, _pareja, _partida as _partida_hijos


class Fijo(random.Random):
    """Un azar que siempre saca lo mismo: 0.0 hace que pase lo que se tira; 0.999, que no."""

    def __init__(self, valor):
        super().__init__(1)
        self.valor = valor

    def random(self):
        return self.valor


OPCIONES = (("tope_ingresos", "normal", ["normal", "alto", "muy_alto", "sin_tope"]), ("embarazo_imprevisto", "normal", ["normal", "poco", "mucho", "no"]),
            ("celos_pareja", "normales", ["normales", "solo_ligue", "nunca"]), ("planes_amigos", True, None))


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def test_las_opciones_nuevas_en_el_menu(robot):
    hechos = cambiar_opciones(robot, [k for k, _v, _o in OPCIONES], con={"adultos": True, "tener_hijos": True, "hijos_noches": "noches"})
    for k, v, ops in OPCIONES:
        assert config.POR_DEFECTO[k] == v and k in dep.FOTO, k
        assert hechos[k].despues == (not v if ops is None else ops[1]), k
        if ops is not None:
            assert config.OPCIONES[k] == ops, k


# ====================================================================== el tope diario de ingresos
def _banco(robot, **opciones):
    return partida(robot, dinero=100000, **opciones)


def test_el_cajero_con_cada_grado(robot):
    p = _banco(robot)
    p.j.banco = 0
    menus_capo._ingresar(p, None)
    assert p.j.banco == 500 and menus_capo.queda_cajero(p) == 0
    p.dia += 1
    p.cfg["tope_ingresos"] = "alto"
    menus_capo._ingresar(p, None)
    assert p.j.banco == 500 + 1500
    p.dia += 1
    p.cfg["tope_ingresos"] = "muy_alto"
    menus_capo._ingresar(p, None)
    assert p.j.banco == 2000 + 5000
    p.dia += 1
    p.cfg["tope_ingresos"] = "sin_tope"
    menus_capo._ingresar(p, None)
    assert p.j.banco == 100000 and p.j.dinero == 0 and menus_capo.queda_cajero(p) is None
    p.j.dinero = 300
    menus_capo.menu_cajero(p)
    robot.frames(2)
    assert "sin tope diario" in robot.dicho() and "Ingresar 500 euros" in _textos(robot)


def test_el_cajero_que_solo_da_dinero_sigue_igual(robot):
    p = _banco(robot, tope_ingresos="sin_tope")
    p.datos["capo"] = [dict(p.datos["capo"][0], cajero_ingreso_max=0)]
    capo.AJ.configurar(p.datos)
    assert menus_capo.queda_cajero(p) == 0
    menus_capo.menu_cajero(p)
    assert not any(t.startswith("Ingresar") for t in _textos(robot))


def test_el_dinero_negro_con_el_tope_a_escala(robot):
    p = _banco(robot, consecuencias="normal", impuestos_facturas=True)
    assert p.blanqueo_activo()
    p.hon()["negro"] = 50000.0
    assert p.ingreso_admitido(10000) == 3000
    p.cfg["tope_ingresos"] = "alto"
    assert p.ingreso_admitido(10000) == 9000                     # por encima del tope, el banco sigue preguntando
    p.cfg["tope_ingresos"] = "muy_alto"
    assert p.ingreso_admitido(10000) == 10000
    p.apuntar_ingreso(25000)
    assert p.ingreso_admitido(10000) == 5000
    p.cfg["tope_ingresos"] = "sin_tope"
    assert p.ingreso_admitido(10 ** 7) == 10 ** 7
    p.hon()["negro"] = 0.0
    p.cfg["tope_ingresos"] = "normal"
    assert p.ingreso_admitido(10 ** 7) == 10 ** 7                 # el dinero limpio, sin tope en el banco


# ====================================================================== el embarazo sin buscarlo
def _p(robot, genero="h", **opciones):
    p = _partida_hijos(robot, genero=genero, adultos=True, noche_por_pasos=False, escenas_directas=False, vida_en_persona=False, **opciones)
    p.mision = None
    p.j.estrellas = 0
    return p


def _a_la_noche(robot, p, pid):
    menus_adultos.vida_social(p, directo=pid)
    next(o for o in robot.app.pila[-1].opciones if o.texto.startswith("Pasar la noche juntos")).accion()
    next(o for o in robot.app.pila[-1].opciones if o.texto.startswith("Una noche romántica")).accion()
    return robot.app.pila[-1]


def _elegir(robot, empieza):
    next(o for o in robot.app.pila[-1].opciones if o.texto.startswith(empieza)).accion()


def test_sin_proteccion_puede_llegar_sin_buscarlo(robot, monkeypatch):
    p = _p(robot)
    pers, pid, r = _pareja(p)
    pers["hijos"] = "si"
    monkeypatch.setattr(EI, "random", Fijo(0.0))
    m = _a_la_noche(robot, p, pid)
    assert m.titulo.startswith("Antes de empezar") and [o.texto for o in m.opciones][:2] == ["Proponerle intentar tener un hijo", "Sin protección"]
    assert "15 por ciento" in m.opciones[1].ayuda
    _elegir(robot, "Sin protección")
    assert "plan" not in p.fam() and "intento" not in p.fam()
    _cerrar(robot)
    p.eventos.emitir("dia_nuevo", dia=p.dia)
    e = p.fam().get("embarazo")
    assert e and e["quien"] == "pareja" and e["pareja"] == pid and "no lo buscabais" in robot.dicho()


def test_siendo_protagonista_mujer_y_con_proteccion_casi_nunca(robot, monkeypatch):
    p = _p(robot, genero="m")
    pers, pid, r = _pareja(p, genero="h")
    p.j.intimos["preservativos"] = 2
    monkeypatch.setattr(EI, "random", Fijo(0.5))
    m = _a_la_noche(robot, p, pid)
    assert [o.texto for o in m.opciones][1:3] == ["Con protección", "Sin protección"]
    _elegir(robot, "Con protección")
    assert p.j.intimos["preservativos"] == 1
    _cerrar(robot)
    p.eventos.emitir("dia_nuevo", dia=p.dia)
    assert not p.fam().get("embarazo")                           # un 1 por ciento: con 0.5, no
    p.fam()["imprevisto"] = {"pareja": pid, "prob": EI.probabilidad(p, "proteccion")}
    monkeypatch.setattr(EI, "random", Fijo(0.001))
    p.eventos.emitir("dia_nuevo", dia=p.dia)
    assert p.fam()["embarazo"]["quien"] == "tu" and "Llevas unos días rara" in robot.dicho()


def test_si_no_quiere_hijos_no_se_arriesga(robot):
    p = _p(robot)
    pers, pid, r = _pareja(p)
    pers["hijos"] = "no"
    m = _a_la_noche(robot, p, pid)
    _elegir(robot, "Sin protección")
    assert robot.app.pila[-1] is m and "prefiere no arriesgarse" in robot.dicho() and "imprevisto" not in p.fam()


def test_los_grados_y_con_no_como_antes(robot):
    p = _p(robot)
    pers, pid, r = _pareja(p)
    assert EI.probabilidad(p, "sin") == 15 and EI.probabilidad(p, "proteccion") == 1
    p.cfg["embarazo_imprevisto"] = "poco"
    assert EI.probabilidad(p, "sin") == 7.5
    p.cfg["embarazo_imprevisto"] = "mucho"
    assert EI.probabilidad(p, "sin") == 30
    p.cfg["embarazo_imprevisto"] = "no"
    m = _a_la_noche(robot, p, pid)
    assert [o.texto for o in m.opciones][:2] == ["Proponerle intentar tener un hijo", "Esta noche no buscar un hijo"]
    _cerrar(robot)
    p.cfg["embarazo_imprevisto"] = "normal"
    p.cfg["hijos_noches"] = "aparte"
    assert not EI.activo(p)


def test_dos_hombres_no_hay_embarazo_y_sin_adultos_nada(robot):
    p = _p(robot)
    pers, pid, r = _pareja(p, genero="h")
    m = _a_la_noche(robot, p, pid)
    assert isinstance(m, Dialogo)                                # no se pregunta: para tener hijos, la adopción
    _cerrar(robot)
    p.fam()["imprevisto"] = {"pareja": pid, "prob": 100}
    p.eventos.emitir("dia_nuevo", dia=p.dia)
    assert not p.fam().get("embarazo")
    robot.app.cfg["adultos"] = False
    assert not EI.activo(p)


# ====================================================================== amistades y celos
def _con_pareja(robot, **opciones):
    p = partida(robot, dinero=5000, pareja_familiar=True, vida_en_persona=False, adultos=True, horarios="apagado", fans_prensa=False,
                pareja_se_entera="realista", **opciones)
    pers = p.persona_social("lucia")
    p.j.pareja = pers["id"]
    p.relacion(pers["id"]).update(estado="pareja", afinidad=80)
    b = encuentros.base(p, pers)                                 # a su lado: si hay algo, te ve
    if p.mundo.id != b.mapa:
        p.cambiar_mapa(b.mapa, b.x, b.y)
    p.j.x, p.j.y = b.x + 3, b.y
    return p, pers


def test_una_salida_de_amigos_casi_nunca_da_celos(robot, monkeypatch):
    p, pers = _con_pareja(robot, atraccion="mujeres")             # Andrés no le atrae: es una amistad
    assert p.sis.amistades.es_amistad("andres")
    monkeypatch.setattr(AM, "random", Fijo(0.5))
    assert p.celos("andres", "cita") is False and not p.relacion(pers["id"]).get("secretos")
    assert p.relacion(pers["id"])["afinidad"] == 80
    assert p.celos("andres", "gesto") is True                    # un beso o un baile siempre es ligue
    p.relacion(pers["id"])["afinidad"] = 80
    p.relacion(pers["id"]).pop("desconfia_hasta", None)
    monkeypatch.setattr(AM, "random", Fijo(0.0))                  # una de cada cinco veces sí le preocupa
    assert p.sis.amistades.tipo_celos("andres", "cita") == "cita"
    p.cfg["celos_pareja"] = "solo_ligue"
    assert p.sis.amistades.tipo_celos("andres", "cita") is None and p.celos("andres", "cita") is False


def test_con_celos_nunca_no_se_pone_celosa(robot):
    p, pers = _con_pareja(robot, celos_pareja="nunca")
    assert p.celos("andres", "noche") is False and p.celos("andres", "gesto") is False
    r = p.relacion(pers["id"])
    assert r["afinidad"] == 80 and not r.get("secretos")
    r["secretos"] = [{"dia": p.dia, "min": 0, "mapa": p.mundo.id, "pid": "andres", "quien": "Andrés", "tipo": "noche"}]
    from juego import pareja_se_entera as PE
    PE.dia(p)
    assert r["secretos"] == [] and r["afinidad"] == 80


def test_dejar_claro_que_solo_sois_amigos(robot):
    p, pers = _con_pareja(robot, celos_pareja="solo_ligue")
    otro = "andres"
    p.relacion(otro).update(afinidad=70, citas=5)
    menus_adultos.vida_social(p, directo=otro)
    assert isinstance(robot.app.pila[-1], Menu)
    t = _textos(robot)
    assert "Darle un beso" in t and "Dejar claro que solo sois amigos" in t
    elegir(robot, "Dejar claro que solo sois amigos")
    assert p.relacion(otro).get("solo_amigos") and p.sis.amistades.es_amistad(otro)
    t = _textos(robot)
    assert "Darle un beso" not in t and not any(x.startswith("Pedirle que sea tu pareja") for x in t)
    assert p.celos(otro, "cita") is False and "Andrés" in robot.dicho()
    elegir(robot, "Solo sois amigos")
    assert not p.relacion(otro).get("solo_amigos") and "Darle un beso" in _textos(robot)
    assert p.sis.amistades.opciones_ficha(pers["id"], pers, lambda: None) == []      # con tu pareja, no


def _conocido(p, amistad=20, nombre="Marta"):
    k = {"nombre": nombre, "genero": "m", "edad": 30, "oficio": "panadera", "caracter": "amable", "mapa": p.mundo.id, "dia": 1, "ultimo": 0, "amistad": amistad}
    p.j.conocidos.append(k)
    return k


def test_planes_de_amigos_con_tus_conocidos(robot):
    p, pers = _con_pareja(robot)
    k = _conocido(p)
    dinero, hora = p.j.dinero, (p.dia, p.reloj)
    menus_charla.conocidos(p)
    elegir(robot, "Hacer un plan de amigos con Marta")
    assert robot.app.pila[-1].titulo == "Qué plan le propones a Marta"
    nombres = [x.split(":")[0] for x in _textos(robot)]
    for plan in ("Dar un paseo", "Ir al cine", "Ir juntos al gimnasio", "Salir a bailar en grupo", "Invitarle a cenar a casa"):
        assert plan in nombres, plan
    elegir(robot, "Ir al cine")
    assert k["amistad"] == 27 and p.j.dinero == dinero - 20 and (p.dia, p.reloj) != hora
    assert isinstance(robot.app.pila[-1], Dialogo) and not p.relacion(pers["id"]).get("secretos")
    robot.app.pila.pop()
    elegir(robot, "Hacer un plan de amigos con Marta")
    elegir(robot, "Dar un paseo")
    assert k["amistad"] == 27 and "Hoy ya habéis hecho un plan" in robot.dicho()
    k["hoy_amigos"] = {}
    p.j.propiedades = [x for x in p.j.propiedades if not (x in p.mundo.lugares and p.mundo.lugares[x].tipo == "casa")]
    elegir(robot, "Invitarle a cenar a casa")
    assert "necesitas una casa tuya" in robot.dicho() and k["amistad"] == 27
    k["mapa"] = "otra_parte"
    elegir(robot, "Dar un paseo")
    assert "tenéis que estar en la misma localidad" in robot.dicho()


def test_sin_la_opcion_no_hay_planes(robot):
    p, pers = _con_pareja(robot, planes_amigos=False)
    _conocido(p)
    menus_charla.conocidos(p)
    assert not any(t.startswith("Hacer un plan de amigos") for t in _textos(robot))
