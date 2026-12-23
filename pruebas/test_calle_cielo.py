"""La calle, la policía y el cielo de la 1.8.9: a quién fija la Q (fijar_filtro.py), el helicóptero que dispara
(helicoptero_ataque.py), los aparatos que cruzan el cielo (cielo_ambiente.py), los nombres de los peatones
(nombres_gente.py) y cruzarte con gente que conoces (gente_conocida.py). Se juega con las teclas."""
import pygame
import pytest

from ayudas.menus import cambiar_opcion, entrar_en_opciones
from juego import cielo_ambiente as CI, config, encuentros, gente_conocida as GC, helicoptero_ataque as HA, nombres_gente as NG
from juego import mundo as M
from juego.entidades import Persona, Vehiculo
from juego.menus import EntradaTexto, Menu

from pruebas.test_171_calle import _al_descubierto, _con_helicoptero, _empezar, _hasta, _oir, _sin_policia_de_tierra, _todo


@pytest.fixture
def datos_de_serie():
    yield
    M.cargar_datos()


def _pone(p, tipo, dx, nombre=None, **kw):
    x, y = p.pos()
    q = Persona(tipo, x + dx, y, nombre)
    q.estado, q.acecha = "quieto", True
    for k, v in kw.items():
        setattr(q, k, v)
    p.personas.append(q)
    return q


def _elige(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu)
    m.i = next(i for i, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


def _escribe(robot, texto):
    e = robot.app.pila[-1]
    assert isinstance(e, EntradaTexto)
    e.texto = texto
    robot.tecla(pygame.K_RETURN)


# ---------------------------------------------------------------------- a quién fija la Q
def test_alt_q_elige_a_quien_fija_la_q(robot):
    p = _empezar(robot)
    atracador = _pone(p, "enemigo", 6, "Atracador", hostil=True)
    calavera = _pone(p, "banda", 12, "Calavera")                    # no te ha atacado
    agente = _pone(p, "policia", 18, "Agente Ruiz")
    paisano = _pone(p, "civil", 24, "Peatón")
    assert p.cfg["fijar_filtro"] == "todos"
    robot.tecla(pygame.K_q)
    assert p.objetivo is atracador
    robot.tecla(pygame.K_q, mod=pygame.KMOD_LALT)
    assert p.cfg["fijar_filtro"] == "bandas" and "La Q fija solo a las bandas. Hay 2 cerca." in robot.dicho()
    assert p.objetivo is atracador                                  # va a por ti y no es policía: sigue fijado
    robot.tecla(pygame.K_q)
    assert p.objetivo is calavera
    robot.tecla(pygame.K_q, mod=pygame.KMOD_LALT)
    assert p.cfg["fijar_filtro"] == "policia" and p.objetivo is None
    robot.tecla(pygame.K_q)
    robot.tecla(pygame.K_q)
    assert p.objetivo is agente
    robot.tecla(pygame.K_q, mod=pygame.KMOD_LALT)
    robot.tecla(pygame.K_q)
    assert p.objetivo is paisano
    robot.tecla(pygame.K_q, mod=pygame.KMOD_LALT)
    robot.tecla(pygame.K_q)
    assert p.cfg["fijar_filtro"] == "todos" and p.objetivo is atracador


def test_sin_poder_atacar_a_la_gente_la_q_dice_por_que(robot):
    p = _empezar(robot, fijar_filtro="peatones", caos_peatones=False)
    _pone(p, "civil", 5)
    robot.tecla(pygame.K_q)
    assert p.objetivo is None and "no se puede atacar a la gente de la calle" in robot.dicho()
    p.personas = []
    p.cfg["fijar_filtro"] = "policia"
    robot.tecla(pygame.K_q)
    assert "No hay policías cerca." in robot.dicho()


def test_el_juego_no_fija_solo_a_quien_no_te_ha_hecho_nada(robot):
    """Con la Q en los peatones, lo que el juego fija por su cuenta siguen siendo los que van a por ti."""
    p = _empezar(robot, fijar_filtro="peatones")
    _pone(p, "civil", 3)
    assert p.fijar(callar=True) is None
    malo = _pone(p, "enemigo", 10, "Atracador", hostil=True)
    assert p.fijar(callar=True) is malo


def test_mayusculas_q_sigue_fijando_a_cualquiera(robot):
    p = _empezar(robot, fijar_filtro="policia")
    q = _pone(p, "civil", 5)
    robot.tecla(pygame.K_q, mod=pygame.KMOD_LSHIFT)
    assert p.objetivo is q


def test_la_q_se_elige_tambien_con_el_mando_y_en_opciones(robot):
    from juego import ayuda, mando
    e = next(e for e in mando.MENU_ACCIONES if e[1] == pygame.K_q and e[2] == pygame.KMOD_ALT)
    assert e[3] == "ambos" and e[6]
    assert any(t == "Alt Q" for t, _ in ayuda.TECLAS["general"] + ayuda.TECLAS["pie"])
    _empezar(robot)
    r = cambiar_opcion(robot, "fijar_filtro")
    assert (r.antes, r.despues) == ("todos", "bandas")


# ---------------------------------------------------------------------- el helicóptero que dispara
def _localizado(robot, **ajustes):
    p = _con_helicoptero(robot, **ajustes)
    p.cfg["perros_policia"] = False
    HA.AJ.n.update(primera_espera=1, aviso_normal=2, aviso_implacable=2, espera_normal=60, espera_implacable=60, acierto_normal=100, acierto_implacable=100)
    assert _hasta(robot, lambda: p.heli is not None and p.heli["estado"] == "vigila", 20)
    _sin_policia_de_tierra(p)
    p.cfg["invulnerable"] = False
    p.j.salud = 100.0
    return p


def test_avisa_y_luego_dispara(robot, datos_de_serie):
    p = _localizado(robot)
    ha = p.sis.helicoptero_ataque
    son = _oir(p)
    assert _hasta(robot, lambda: ha.fase == "aviso", 5)
    assert p.j.salud == 100.0 and "megafono" in son and "disparo_rafaga" not in son and "Tienes 2 segundos" in _todo(robot)
    assert _hasta(robot, lambda: ha.fase == "rafaga", 5)
    assert _hasta(robot, lambda: ha.fase == "espera", 5)
    assert p.j.salud < 100.0 and "disparo_rafaga" in son and "El helicóptero te dispara" in _todo(robot)


def test_a_cubierto_no_dispara(robot, datos_de_serie):
    p = _localizado(robot)
    ha = p.sis.helicoptero_ataque
    son = _oir(p)
    assert _hasta(robot, lambda: ha.fase == "aviso", 5)
    p.cubierto = p.pos()
    assert _hasta(robot, lambda: ha.fase == "espera", 5)
    assert p.j.salud == 100.0 and "disparo_rafaga" not in son and "estás a cubierto" in _todo(robot)


@pytest.mark.parametrize("dureza, opcion, estrellas, dispara", [
    ("suave", True, 5, False), ("normal", False, 5, False), ("normal", True, 4, False), ("normal", True, 5, True), ("implacable", True, 5, True)])
def test_solo_con_la_busqueda_al_maximo_y_segun_la_dureza(robot, dureza, opcion, estrellas, dispara):
    p = _empezar(robot, policia_dureza=dureza, helicoptero_dispara=opcion)
    p.j.estrellas = estrellas
    assert (p.sis.helicoptero_ataque.grado() is not None) is dispara
    p.j.estrellas = 0


def test_la_opcion_del_helicoptero_depende_de_que_haya_helicoptero(robot):
    _empezar(robot)
    r = cambiar_opcion(robot, "helicoptero_dispara", con={"helicoptero_policia": True})
    assert (r.antes, r.despues) == (True, False)


# ---------------------------------------------------------------------- el cielo
def test_un_avion_cruza_el_cielo_se_dice_una_vez_y_no_se_puede_fijar(robot, datos_de_serie):
    p = _empezar(robot)
    ci = p.sis.cielo_ambiente
    a = next(x for x in ci.aparatos() if x["id"] == "avioneta")
    n = len(p.vehiculos)
    son = _oir(p)
    CI.AJ.n["recorrido"] = 200
    ci.pasar(a)
    c = ci.paso["canal"]
    assert "motor_avioneta" in son and c.alto > 0 and len(p.vehiculos) == n
    assert p._objetivos(True) == []
    assert _hasta(robot, lambda: ci.paso is None, 20)
    assert _todo(robot).count("Una avioneta pasa zumbando") == 1
    ci.pasar(a)
    assert _hasta(robot, lambda: ci.paso is None, 20)
    assert _todo(robot).count("Una avioneta pasa zumbando") == 1     # solo la primera vez


def test_pasan_solos_y_no_con_la_policia_detras_ni_con_la_opcion_quitada(robot, datos_de_serie):
    p = _empezar(robot, cielo_ambiente="muchos")
    ci = p.sis.cielo_ambiente
    CI.AJ.n.update(muchos_min=1, muchos_max=1, dentro_espera=1)
    ci.t = None
    p.j.estrellas = 1
    assert not ci.puede()
    p.j.estrellas = 0
    assert _hasta(robot, lambda: ci.paso is not None, 5)
    p.cfg["cielo_ambiente"] = "no"
    robot.frames(3)
    assert ci.paso is None
    robot.frames(90)
    assert ci.paso is None


# ---------------------------------------------------------------------- los nombres de los peatones
def test_la_lista_de_nombres_se_edita_con_el_teclado(robot):
    p = _empezar(robot)
    cfg = robot.app.cfg
    assert config.POR_DEFECTO["nombres_peatones"] == "no" and config.POR_DEFECTO["nombres_lista"] == []
    m = entrar_en_opciones(robot, "Tus nombres para los peatones")
    assert m.titulo == "Tus nombres para los peatones"
    _elige(robot, "Añadir nombres")
    _escribe(robot, "Kevin, Ana {x}, kevin,, ")
    _elige(robot, "De hombre o de mujer")
    assert [x["n"] for x in cfg["nombres_lista"]] == ["Kevin", "Ana x"]
    assert "Añadidos 2: Kevin, Ana x." in robot.dicho() and "Ya en la lista: kevin." in robot.dicho()
    assert robot.app.pila[-1] is m
    _elige(robot, "Ana x")
    _elige(robot, "Cambiar el nombre")
    _escribe(robot, "Ana")
    hijo = robot.app.pila[-1]
    hijo.i = next(i for i, o in enumerate(hijo.opciones) if o.texto.startswith("De quién es"))
    robot.tecla(pygame.K_LEFT)
    assert cfg["nombres_lista"][1] == {"n": "Ana", "g": "m"}
    robot.tecla(pygame.K_ESCAPE)
    _elige(robot, "Kevin")
    _elige(robot, "Borrarlo de la lista")
    assert [x["n"] for x in cfg["nombres_lista"]] == ["Ana"] and robot.app.pila[-1] is m
    _elige(robot, "Borrar todos los nombres")
    _elige(robot, "Sí, borrarlos todos")
    assert cfg["nombres_lista"] == [] and config.POR_DEFECTO["nombres_lista"] == [] and p is robot.p


def test_los_peatones_llevan_los_nombres_y_su_voz(robot):
    p = _empezar(robot, nombres_peatones="todos")
    p.cfg["nombres_lista"] = [{"n": "Kevin", "g": "h"}, {"n": "Ana", "g": "m"}]
    gente = [_pone(p, "civil", 50 + i) for i in range(4)]
    robot.frames(80)                                                # la gente que ya está en la calle también se pone al día
    con = {q.nombre: q for q in gente if q.nombre != "Peatón"}
    assert set(con) == {"Kevin", "Ana"}                             # sin repetir
    assert con["Kevin"].tono < 1.1 < con["Ana"].tono
    assert con["Kevin"].ficha["nombre"] == "Kevin"
    from juego import calle
    assert calle.quien(con["Ana"]) == "Ana"
    assert "Kevin, 5" in p.situar(con["Kevin"].x, con["Kevin"].y, con["Kevin"].nombre)
    p.cfg["nombres_peatones"] = "no"
    robot.frames(80)
    assert all(q.nombre == "Peatón" for q in gente)


def test_hablar_con_un_peatón_con_nombre_se_presenta_con_el(robot):
    p = _empezar(robot, nombres_peatones="todos")
    p.cfg["nombres_lista"] = [{"n": "Kevin", "g": "h"}]
    _pone(p, "civil", 2)
    robot.frames(80)
    robot.tecla(pygame.K_j)
    assert robot.app.pila[-1].titulo == "Hablas con Kevin"


def test_lo_que_no_vale_en_la_lista_se_descarta():
    cfg = {"nombres_lista": [None, 3, {"n": "  "}, "Leo", {"n": "A" * 80, "g": "x"}]}
    assert NG.lista(cfg) == [{"n": "Leo", "g": ""}, {"n": "A" * NG.LARGO, "g": ""}]


# ---------------------------------------------------------------------- cruzarte con quien conoces
def _con_lucia(robot, estado="conocida", **op):
    p = _empezar(robot, contenido_adulto=True, **op)
    pers = p.persona_social("lucia")
    r = p.relacion("lucia")
    r["estado"], r["afinidad"] = estado, 30
    l = encuentros.base(p, pers)
    if l.mapa != p.mundo.id:
        p.cambiar_mapa(l.mapa, l.x + 60, l.y)
    p.personas = []
    q = _pone(p, "civil", 3)
    gc = p.sis.gente_conocida
    gc.poner(q, "s:lucia", "social", pers)
    return p, q, r, gc


def test_te_cruzas_con_alguien_de_vida_social_y_le_saludas(robot, datos_de_serie):
    p, q, r, gc = _con_lucia(robot)
    robot.frames(3)
    assert "Alguien que conoces: Lucía Ferrer, de tu Vida social. 3 metros" in _todo(robot)
    antes = r["afinidad"]
    robot.tecla(pygame.K_j)
    assert robot.app.pila[-1].titulo == "Lucía Ferrer, de tu Vida social"
    _elige(robot, "Saludar")
    assert "Lucía" in robot.dicho() and r["afinidad"] > antes
    ya = r["afinidad"]
    _elige(robot, "Saludar")
    assert r["afinidad"] == ya                                      # una vez al día
    assert encuentros.juntos(p, p.persona_social("lucia"))
    _elige(robot, "Abrir su ficha de Vida social")
    assert isinstance(robot.app.pila[-1], Menu) and "a tu lado" in " ".join(o.texto for o in robot.app.pila[-1].opciones)


def test_cada_persona_una_vez_al_dia_y_con_la_opcion(robot, datos_de_serie):
    p, q, r, gc = _con_lucia(robot, horarios="apagado")
    p.personas = []
    robot.frames(2)
    assert gc.q is None and not [c for c in gc.candidatos() if c[0] == "s:lucia"]
    p.j.gente_conocida.vistos.clear()
    assert [c for c in gc.candidatos() if c[0] == "s:lucia"]
    GC.AJ.n["prob"] = 100
    gc.t, p.reloj = 0.0, 12 * 60
    otro = Persona("civil", *p.pos())
    p.cfg["conocidos_calle"] = "no"
    assert not gc.al_salir(otro)
    p.cfg["conocidos_calle"] = "normal"
    assert gc.al_salir(otro) and otro.conocido and not gc.al_salir(Persona("civil", *p.pos()))      # de uno en uno
    from juego.entidades import Jugador
    j = Jugador()
    j.de_dict(p.j.a_dict())
    assert j.gente_conocida.vistos == p.j.gente_conocida.vistos


def test_un_conocido_de_la_agenda(robot, datos_de_serie):
    p = _empezar(robot)
    k = {"nombre": "Paco", "genero": "h", "edad": 50, "oficio": "fontanero", "caracter": "seco", "mapa": p.mundo.id, "dia": 1, "ultimo": 0}
    p.j.conocidos.append(k)
    gc = p.sis.gente_conocida
    q = _pone(p, "civil", 3)
    gc.poner(q, *next(c for c in gc.candidatos() if c[1] == "conocido"))
    robot.frames(3)
    assert "Alguien que conoces: Paco, fontanero, uno de tus conocidos." in _todo(robot) and q.tono < 1.1
    robot.tecla(pygame.K_j)
    _elige(robot, "Saludar")
    assert k["amistad"] == 3 and any(f.replace("{n}", "Paco") in robot.dicho() for f in GC.AJ.lista("frases_saludo_seco"))


def test_si_le_atacas_se_acaba_lo_vuestro(robot, datos_de_serie):
    p, q, r, gc = _con_lucia(robot, noqueo="no")
    p._t_ultimo_ataque = p.t
    p.danar_persona(q, 5)
    robot.frames(90)
    assert p.sis.agresion_social.le_teme("lucia") and r["afinidad"] < 30 and gc.q is None
    assert "le has hecho daño tú" in _todo(robot)


def test_si_no_has_sido_tu_no_te_culpa(robot, datos_de_serie):
    p, q, r, gc = _con_lucia(robot)
    p._t_ultimo_ataque = -999.0
    p.danar_persona(q, 5)
    robot.frames(90)
    assert not p.sis.agresion_social.le_teme("lucia") and r["afinidad"] == 30


def test_tu_ex_dolido_te_corta(robot, datos_de_serie):
    p, q, r, gc = _con_lucia(robot, estado="ex")
    r["ruptura_dia"] = p.dia
    texto = gc.saludar(q)
    from juego.encuentros import AJ
    assert texto in [f.replace("{n}", "Lucía Ferrer") for f in AJ.lista("frases_hielo_charla")] and r["afinidad"] == 30 and gc.quien_txt(q) == "Lucía Ferrer, tu ex"


def test_tus_nombres_no_van_en_el_informe_de_fallos(app):
    """El registro promete que no lleva los nombres que escribes: solo cuántos hay en la lista."""
    from juego import registro
    app.cfg["nombres_lista"] = [{"n": "Zutanito", "g": "h"}]
    opciones = registro.datos_del_juego(app)[-1][1]
    assert "Zutanito" not in repr(opciones) and opciones["nombres para los peatones"] == 1
