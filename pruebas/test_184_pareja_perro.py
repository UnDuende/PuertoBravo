"""1.8.4, foro: la pareja, los acompañantes y el perro.

1. Al pasar la noche con tu pareja lejos de una puerta, se decía siempre el piso de la abuela (la primera casa del mapa),
   aunque tuvieras una casa nueva o vivierais en otra.
2. Quien vive contigo se quejaba de que no pasabas por casa aunque os vierais a diario o fuera a tu lado: solo contaba
   entrar en casa.
3 y 4. A pie no se podía dar órdenes a los guardaespaldas ni a la banda: Mayúsculas J solo miraba la ropa de otro
   jugador, y la J decía que no había nadie aunque tuvieras a los tuyos al lado (o a alguien que no quiere hablar).
5. El perro: razas con sus características, adiestramiento y la orden de atacar a quien te agrede, con sus opciones.
"""
import pygame

from juego import config, encuentros, noches, perros
from juego.menus import Menu
from juego.mudanza import es_hogar

from pruebas.test_171_tanda5 import _persona


def _limpiar_calle(p):
    p.personas = [q for q in p.personas if q.tipo in ("aliado", "perro")]


def _abrir(robot, k, mod=0):
    robot.tecla(k, mod)
    return robot.app.pila[-1]


def _textos(m):
    return [o.texto for o in m.opciones]


# ========================================================================== 1. la casa de la noche
def test_la_noche_en_tu_casa_nueva_y_no_en_la_de_la_abuela(robot):
    p = robot.nueva_partida()
    j = p.j
    nueva = next(l for l in p.mundo.lugares.values() if l.tipo == "casa" and l.id != "casa_abuela")
    j.propiedades.append(nueva.id)
    j.x, j.y = p.mundo.punto_libre(nueva.x + 200, nueva.y + 200)
    while p.lugar_cercano(16) is not None and p.lugar_cercano(16).tipo == "casa":
        j.x += 40
    assert noches.casa_para_la_noche(p) is nueva
    assert noches.sitio_noche(p)[:2] == ("casa", nueva.nombre)
    # sin el contenido para adultos (o en un servidor), la puerta de una casa tuya también cuenta
    abuela = p.lugares["casa_abuela"]
    j.x, j.y = abuela.x, abuela.y
    assert es_hogar(p, abuela) and noches.sitio_noche(p)[:2] == ("casa", abuela.nombre)
    # si vivís juntos en una casa, esa
    j.x, j.y = p.mundo.punto_libre(nueva.x + 200, nueva.y + 200)
    while p.lugar_cercano(16) is not None and p.lugar_cercano(16).tipo == "casa":
        j.x += 40
    j.pareja = j.convive = "lucia"
    j.convive_casa = "casa_abuela"
    assert noches.casa_para_la_noche(p) is abuela
    # y una casa alquilada no
    j.convive = j.convive_casa = ""
    orig = p.alquilada
    p.alquilada = lambda i: i == nueva.id
    try:
        assert noches.casa_para_la_noche(p) is abuela
    finally:
        p.alquilada = orig


# ========================================================================== 2. la pareja no se queja si os veis
def _convives(p):
    j = p.j
    r = p.relacion("lucia")
    r.update(estado="pareja", afinidad=70, citas=5, ultimo=p.dia)
    j.pareja = j.convive = "lucia"
    j.convive_casa = "casa_abuela"
    j.convive_desde = p.dia
    return p.persona_social("lucia"), r


def test_ir_juntos_cuenta_como_pasar_por_casa(robot):
    p = robot.nueva_partida()
    j = p.j
    pers, r = _convives(p)
    p.dia += 5
    j.convive_hoy = {"visto": p.dia - 5}
    x, y = p.pos()
    p.acompanante = {"pid": "lucia", "nombre": pers["nombre"], "lugar": pers["lugar"], "x": x, "y": y}      # va contigo por la calle
    assert encuentros.juntos(p, pers)
    p._t_convive = 0.0
    p.actualizar_convivencia(0.1)
    assert j.convive_hoy["visto"] == p.dia and r["ultimo"] == p.dia
    robot.app.voz.registro.clear()
    afinidad = r["afinidad"]
    p.dia += 1
    p.dia_convivencia()
    assert r["afinidad"] >= afinidad and "hace días que no pasas por casa" not in robot.dicho()


def test_sin_veros_si_se_queja(robot):
    p = robot.nueva_partida()
    j = p.j
    pers, r = _convives(p)
    p.acompanante = None
    p.dia += 6
    j.convive_hoy = {"visto": p.dia - 6}
    j.x, j.y = p.mundo.punto_libre(j.x + 300, j.y + 300)
    p._t_convive = 0.0
    p.actualizar_convivencia(0.1)
    assert j.convive_hoy["visto"] == p.dia - 6
    afinidad = r["afinidad"]
    p.dia_convivencia()
    assert r["afinidad"] < afinidad


def test_una_cita_y_una_noche_cuentan(robot):
    p = robot.nueva_partida()
    j = p.j
    pers, r = _convives(p)
    j.convive_hoy = {"visto": p.dia - 4}
    act = next(a for a in encuentros.planes(p))
    encuentros.vivir_cita(p, pers, act, cobrar=False)
    assert j.convive_hoy["visto"] == p.dia
    j.convive_hoy = {"visto": p.dia - 4}
    p.visto_con_pareja("lucia")
    assert j.convive_hoy["visto"] == p.dia


# ========================================================================== 3 y 4. las órdenes a pie
def test_mayusculas_j_a_pie_da_ordenes_a_los_guardaespaldas(robot):
    p = robot.nueva_partida()
    _limpiar_calle(p)
    a = p.crear_aliado()
    m = _abrir(robot, pygame.K_j, pygame.KMOD_SHIFT)
    assert isinstance(m, Menu) and m.titulo == "Quién va contigo", robot.dicho()
    t = _textos(m)
    assert "Cubridme" in t and "Disparad a los enemigos" in t and "Esperad aquí" in t and "Agachaos" not in t
    m.i = t.index("Disparad a los enemigos")
    robot.tecla(pygame.K_RETURN)
    assert p.orden_aliados == "atacar"
    m = _abrir(robot, pygame.K_j, pygame.KMOD_SHIFT)
    m.i = _textos(m).index("Esperad aquí")
    robot.tecla(pygame.K_RETURN)
    assert a.espera is not None and a in p.personas
    j = p.j
    j.x, j.y = p.mundo.punto_libre(j.x + 30, j.y)
    robot.frames(30)
    lejos = a.dist(*p.pos())
    assert lejos > 20                                             # se ha quedado esperando
    m = _abrir(robot, pygame.K_j, pygame.KMOD_SHIFT)
    t = _textos(m)
    venid = next(x for x in t if x.startswith("Venid conmigo"))
    m.i = t.index(venid)
    robot.tecla(pygame.K_RETURN)
    assert a.espera is None
    robot.frames(150)
    assert a.dist(*p.pos()) < lejos / 2                           # vuelve andando a tu lado


def test_mayusculas_j_a_pie_sin_nadie(robot):
    p = robot.nueva_partida()
    _limpiar_calle(p)
    m = _abrir(robot, pygame.K_j, pygame.KMOD_SHIFT)
    assert isinstance(m, Menu) and "No va nadie contigo" in _textos(m)


def test_la_j_con_los_tuyos_al_lado_y_con_quien_no_quiere_hablar(robot):
    p = robot.nueva_partida()
    _limpiar_calle(p)
    robot.app.voz.registro.clear()
    robot.tecla(pygame.K_j)
    assert "No tienes a nadie al lado" in robot.dicho()
    malo = _persona(p, "banda", 2.0, nombre="Calavera", hostil=True, estado="pasea")
    robot.app.voz.registro.clear()
    robot.tecla(pygame.K_j)
    assert "Calavera no está para charlas" in robot.dicho(), robot.dicho()
    p.personas.remove(malo)
    _persona(p, "policia", 2.0, nombre="Agente")
    robot.app.voz.registro.clear()
    robot.tecla(pygame.K_j)
    assert "Circule" in robot.dicho()
    _limpiar_calle(p)
    amigo = p.crear_aliado()
    amigo.x, amigo.y = p.pos()                 # a tu lado ya: si el sitio al azar no se pisa, aparece a unos pasos y tarda en llegar
    m = _abrir(robot, pygame.K_j)
    assert isinstance(m, Menu) and m.titulo == "Quién va contigo" and "Cubridme" in _textos(m)


# ========================================================================== 5. el perro
def _con_perro(p, raza="pastor_aleman", nivel=0.0):
    j = p.j
    j.perro, j.perro_hambre, j.perro_confianza = "Rex", 0.0, 100.0
    perros.al_adoptar(p, raza)
    j.perro_adiestra = {"nivel": nivel}
    if p.perro() is None:
        p.crear_perro()
    return p.perro()


def test_las_razas_y_las_opciones_estan_en_los_datos():
    assert config.POR_DEFECTO["perro_defensa"] == "guardianes"
    assert config.OPCIONES["perro_defensa"] == ["guardianes", "todos", "no"]
    assert config.POR_DEFECTO["perro_adiestramiento"] == "normal"
    assert config.OPCIONES["perro_adiestramiento"] == ["normal", "rapido", "lento", "sin"]
    from juego import mundo
    d = mundo.cargar_datos(traducir=False)
    ids = {r["id"] for r in d["razas_perro"]}
    assert {"mestizo", "pastor_aleman", "rottweiler", "doberman", "pitbull"} <= ids
    for r in d["razas_perro"]:
        for k in perros.CARACTERISTICAS:
            assert 1 <= r[k] <= 10, (r["id"], k)
    assert d["perro_adiestrado"][0]["nivel_atacar"] == perros.AJ.entero("nivel_atacar")
    from editor import esquema_vida_protagonista as E
    assert {"perro_adiestrado", "razas_perro"} <= {s[0] for s in E.SECCIONES}
    claves = {c["k"] for c in E.ESQUEMAS["ajuste_perro"]["campos"]}
    assert set(perros.AJ._n) | set(perros.AJ._l) <= claves


def test_un_perro_de_antes_es_mestizo_y_no_ataca(robot):
    p = robot.nueva_partida()
    _limpiar_calle(p)
    _con_perro(p, raza="", nivel=100)
    p.j.perro_raza = ""
    assert perros.raza(p)["id"] == "mestizo" and not perros.es_guardian(perros.raza(p))
    assert "perro de compañía" in perros.motivo_atacar(p)
    p.cfg["perro_defensa"] = "todos"
    assert perros.motivo_atacar(p) == ""


def test_adiestrar_y_atacar_a_quien_te_agrede(robot):
    p = robot.nueva_partida()
    _limpiar_calle(p)
    d = _con_perro(p)
    assert "todavía no sabe esa orden" in perros.motivo_atacar(p)
    sesiones = 0
    while perros.nivel(p) < perros.AJ("nivel_atacar"):
        p.dia += 1
        assert perros.adiestrar(p), robot.dicho()
        sesiones += 1
        assert sesiones < 30
    assert "ya sabe atacar" in robot.dicho()
    # el menú de tu perro tiene la orden
    m = _abrir(robot, pygame.K_y, pygame.KMOD_SHIFT)
    t = _textos(m)
    assert "Ataca a quien me está agrediendo" in t and any(x.startswith("Raza: pastor alemán") for x in t) and any(x.startswith("Adiestrar:") for x in t)
    # sin nadie que te agreda, lo dice
    m.i = t.index("Ataca a quien me está agrediendo")
    robot.app.voz.registro.clear()
    robot.tecla(pygame.K_RETURN)
    assert "no hay nadie agrediéndote" in robot.dicho()
    while robot.app.pila[-1] is not p:
        robot.tecla(pygame.K_ESCAPE)
    # con un enemigo que te ataca
    malo = _persona(p, "enemigo", 10.0, nombre="Matón", hostil=True, estado="ataca", activo=True)
    malo.salud = 40.0
    p.cfg["invulnerable"] = True
    assert perros.ordenar_ataque(p) and d.ataca is malo
    robot.frames(240)
    assert malo.muerto or malo.salud < 40.0, (malo.salud, d.dist(malo.x, malo.y))


def test_a_alguien_de_la_calle_solo_lo_derriba(robot):
    p = robot.nueva_partida()
    _limpiar_calle(p)
    d = _con_perro(p, nivel=100)
    q = _persona(p, "civil", 1.0, nombre="Peatón furioso", hostil=True, estado="ataca", activo=True)
    q.salud = 20.0
    d.x, d.y = q.x, q.y
    d.ataca = q
    for _ in range(10):
        perros.morder(p, d, q)
        if not q.hostil:
            break
    assert not q.muerto and not q.hostil and q.estado == "huye" and q.salud >= 1
    assert p.j.puntos_busqueda == 0


def test_nunca_contra_la_policia_y_la_opcion_no(robot):
    p = robot.nueva_partida()
    _limpiar_calle(p)
    _con_perro(p, nivel=100)
    _persona(p, "policia", 8.0, nombre="Agente", hostil=True, estado="ataca", activo=True)
    robot.app.voz.registro.clear()
    assert not perros.ordenar_ataque(p) and "no se lanza contra la policía" in robot.dicho()
    p.cfg["perro_defensa"] = "no"
    m = _abrir(robot, pygame.K_y, pygame.KMOD_SHIFT)
    assert "Ataca a quien me está agrediendo" not in _textos(m)


def test_sin_adiestrar_ya_lo_sabe_todo(robot):
    p = robot.nueva_partida()
    _limpiar_calle(p)
    _con_perro(p, nivel=0)
    p.cfg["perro_adiestramiento"] = "sin"
    assert perros.nivel(p) == 100 and perros.motivo_atacar(p) == ""
    assert "ya sabe todas las órdenes" in perros.sesion_motivo(p)


def test_en_la_protectora_cada_perro_dice_su_raza(robot):
    p = robot.nueva_partida()
    from juego import menus_extra
    protectora = next(l for l in p.mundo.lugares.values() if l.tipo == "protectora") if any(l.tipo == "protectora" for l in p.mundo.lugares.values()) else p.lugares["casa_abuela"]
    p.j.dinero = 1000
    menus_extra.protectora(p, protectora)
    m = robot.app.pila[-1]
    op = next(o for o in m.opciones if o.texto.startswith("Adoptar a"))
    rz = next(r for r in perros.RAZAS if (", " + r["nombre"] + ":") in op.texto)
    m.i = m.opciones.index(op)
    robot.tecla(pygame.K_RETURN)
    assert p.j.perro and p.j.perro_raza == rz["id"] and p.j.perro_adiestra == {}


def test_se_guarda_con_la_partida(robot):
    import json
    p = robot.nueva_partida()
    _con_perro(p, raza="rottweiler", nivel=42)
    p.cargar_dict(json.loads(json.dumps(p.a_dict())))
    assert p.j.perro_raza == "rottweiler" and p.j.perro_adiestra["nivel"] == 42
