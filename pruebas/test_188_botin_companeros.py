"""1.8.8, foro: tus acompañantes y tus mascotas recogen el botín del suelo por ti.

Con la orden «Recoged lo que se caiga por el suelo» (Mayúsculas J, a pie) tu banda, tus guardaespaldas y tu pareja o
quien te acompañe cogen el dinero, la munición que te sirve, las armas que no tenías y los objetos de valor, cada uno
el más cercano y sin amontonarse. La orden de las mascotas está en su menú (por ejemplo, el perro con Mayúsculas Y):
vale para cualquier mascota que te acompañe, no solo para el perro, y no la obedecen si no pueden o están asustadas,
enfermas o sin fuerzas. No cogen munición de un arma que no llevas.
"""
import pygame

from juego import botin_companeros, perros, sistemas
from juego.entidades import Objeto, Persona
from juego.menus import Menu


def _partida(robot):
    p = robot.nueva_partida()
    p.personas = []
    p.objetos = []
    p.t_evento = 1e9
    p.t_poblar = 1e9
    for k, v in dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", movimiento="brujula").items():
        p.cfg[k] = v
    return p


def _abrir(robot, k, mod=0):
    robot.tecla(k, mod)
    return robot.app.pila[-1]


def _textos(m):
    return [o.texto for o in m.opciones]


def _objeto(tipo, nombre, x, y, **extra):
    o = Objeto(tipo, nombre, x, y)
    for k, v in extra.items():
        setattr(o, k, v)
    return o


def _cerca_de_jugador(p, dx=1.8, dy=0.0):
    x, y = p.pos()
    return p.mundo.punto_libre(x + dx, y + dy)


def _arma_valida(p):
    return next(k for k, v in p.armas_d.items() if v.get("tipo") in ("fuego", "explosivo") and v.get("cargador", 0) > 0)


def _acompanante(p, nombre="Lucía"):
    x, y = p.pos()
    return {"pid": "pareja_de_prueba", "nombre": nombre, "lugar": "casa",
            "x": x + 1.0, "y": y, "t_paso": 0.0, "metros": 0.0, "puntos": 0,
            "px": x, "py": y, "hasta": p.dia * 1440 + p.reloj + 180, "sitios": [], "plan": None}


def test_la_orden_a_los_tuyos_esta_en_mayusculas_j_y_se_quita(robot):
    p = _partida(robot)
    p.crear_aliado()
    banda = p.crear_aliado()
    banda.de_banda = True                       # la banda y los guardaespaldas cuentan igual: todos son aliados tuyos
    m = _abrir(robot, pygame.K_j, pygame.KMOD_SHIFT)
    assert isinstance(m, Menu)
    assert any("Van contigo 2 de los tuyos" in t for t in _textos(m))
    assert "Recoged lo que se caiga por el suelo" in _textos(m)
    m.i = _textos(m).index("Recoged lo que se caiga por el suelo")
    robot.tecla(pygame.K_RETURN)
    assert p.orden_recoge_botin is True and "iremos recogiendo" in robot.dicho()
    m = _abrir(robot, pygame.K_j, pygame.KMOD_SHIFT)
    assert "Dejad de recoger lo que se caiga por el suelo" in _textos(m)
    m.i = _textos(m).index("Dejad de recoger lo que se caiga por el suelo")
    robot.tecla(pygame.K_RETURN)
    assert p.orden_recoge_botin is False and "Dejamos el botín" in robot.dicho()


def test_la_pareja_o_acompanante_tambien_recibe_la_orden_y_recoge(robot):
    p = _partida(robot)
    p.acompanante = _acompanante(p, "Lucía")
    m = _abrir(robot, pygame.K_j, pygame.KMOD_SHIFT)
    textos = _textos(m)
    assert "Hablar con Lucía" in textos
    assert "Recoge lo que se caiga por el suelo" in textos      # sin banda al lado, la orden va en singular
    m.i = textos.index("Recoge lo que se caiga por el suelo")
    robot.tecla(pygame.K_RETURN)
    assert p.orden_recoge_botin is True and "Lucía" in robot.dicho() and "iré recogiendo" in robot.dicho()

    x, y = p.pos()
    ox, oy = p.mundo.punto_libre(x + 3.5, y)
    p.acompanante["x"], p.acompanante["y"] = p.mundo.punto_libre(x + 1.0, y)
    dinero = _objeto("dinero", "Dinero en el suelo", ox, oy, valor=35, tag="botin")
    p.objetos = [dinero]
    antes = p.j.dinero
    robot.app.voz.registro.clear()
    sistemas.paso_acompanante(p, 0.5)
    assert dinero in p.objetos and p.j.dinero == antes
    assert abs(p.acompanante["x"] - ox) + abs(p.acompanante["y"] - oy) < 3.5   # se acerca andando al botín
    p.acompanante["x"], p.acompanante["y"] = ox, oy
    sistemas.paso_acompanante(p, 0.5)
    assert dinero not in p.objetos and p.j.dinero == antes + 35
    assert "Lucía" in robot.dicho() and "una cartera con 35 euros" in robot.dicho()


def test_al_mandato_coge_dinero_municion_arma_y_valor(robot):
    p = _partida(robot)
    assert botin_companeros.alternar_tuyos(p, True) is True
    a = p.crear_aliado()
    a.de_banda = True                           # un miembro de tu banda, no solo el guardaespaldas
    # dinero
    ox, oy = _cerca_de_jugador(p, 2.0)
    a.x, a.y = p.mundo.punto_libre(ox + 0.4, oy)
    dinero = _objeto("dinero", "Dinero en el suelo", ox, oy, valor=45, tag="botin")
    p.objetos = [dinero]
    antes = p.j.dinero
    robot.app.voz.registro.clear()
    p.actualizar_aliado(a, 0.5)
    assert dinero not in p.objetos and p.j.dinero == antes + 45
    assert "una cartera con 45 euros" in robot.dicho() and "Guardaespaldas" in robot.dicho()
    # objeto de valor: va a la mochila
    ox, oy = _cerca_de_jugador(p, -2.0)
    a.x, a.y = ox, oy
    valor = p.moc_soltar(ox, oy, "movil", True)
    assert valor is not None and p.moc_libre() >= 1
    robot.app.voz.registro.clear()
    p.actualizar_aliado(a, 0.5)
    assert valor not in p.objetos and any(x["id"] == "movil" for x in p.j.mochila)
    assert "un teléfono móvil" in robot.dicho()
    # munición de un arma que ya llevas: a la reserva
    aid = _arma_valida(p)
    p.j.armas[aid] = {"cargador": 10, "reserva": 2}
    ox, oy = _cerca_de_jugador(p, 2.0, 1.0)
    a.x, a.y = ox, oy
    balas = _objeto("municion", "Munición de prueba", ox, oy, arma=aid, valor=5, tag="botin")
    p.objetos = [balas]
    p.actualizar_aliado(a, 0.5)
    assert balas not in p.objetos and p.j.armas[aid]["reserva"] == 7
    # el arma entera de una que no tenías
    otra = next(k for k, v in p.armas_d.items() if k != aid and v.get("tipo") in ("fuego", "explosivo"))
    p.j.armas.pop(otra, None)
    ox, oy = _cerca_de_jugador(p, -2.0, 1.0)
    a.x, a.y = ox, oy
    arma = _objeto("arma", "Pistola en el suelo", ox, oy, arma=otra, valor=8, tag="botin")
    p.objetos = [arma]
    p.actualizar_aliado(a, 0.5)
    assert arma not in p.objetos and otra in p.j.armas
    # munición de un arma que no llevas: se queda donde está y no atrae al aliado
    p.j.armas.pop(otra, None)
    inutil = _objeto("municion", "Munición de prueba", ox, oy, arma=otra, valor=5, tag="botin")
    p.objetos = [inutil]
    assert botin_companeros.buscar(p, a, 25) is None
    p.actualizar_aliado(a, 0.5)
    assert inutil in p.objetos


def test_sin_orden_no_recoge_y_entre_varios_se_reparten(robot):
    p = _partida(robot)
    a = p.crear_aliado()
    ox, oy = _cerca_de_jugador(p, 2.5)
    a.x, a.y = p.mundo.punto_libre(ox + 0.2, oy)
    o = _objeto("dinero", "Dinero en el suelo", ox, oy, valor=30, tag="botin")
    p.objetos = [o]
    p.actualizar_aliado(a, 0.5)
    assert o in p.objetos
    # con dos aliados, el que está más cerca se encarga del objeto y el otro lo ignora
    p.orden_recoge_botin = True
    b = p.crear_aliado()
    b.x, b.y = p.mundo.punto_libre(ox + 0.1, oy + 0.1)
    assert botin_companeros.buscar(p, b, 25) is o
    assert botin_companeros.buscar(p, a, 25) is not o
    p.actualizar_aliado(b, 0.5)
    assert o not in p.objetos
    # un objeto que no es botín (una caja de misión) no se toca
    caja = _objeto("mision", "Caja de un recado", *p.pos(), tag="mision")
    p.objetos = [caja]
    p.actualizar_aliado(b, 0.5)
    assert caja in p.objetos


def test_el_perro_tiene_su_orden_y_trae_el_botin(robot):
    p = _partida(robot)
    j = p.j
    j.perro, j.perro_hambre, j.perro_confianza = "Rex", 0.0, 100.0
    perros.al_adoptar(p, "pastor_aleman")
    j.perro_adiestra = {"nivel": 0}
    d = p.crear_perro()
    m = _abrir(robot, pygame.K_y, pygame.KMOD_SHIFT)
    assert "Tráeme lo que haya por el suelo" in _textos(m)
    m.i = _textos(m).index("Tráeme lo que haya por el suelo")
    robot.tecla(pygame.K_RETURN)
    assert p.orden_mascotas_botin is True and "Rex" in robot.dicho()
    m = _abrir(robot, pygame.K_y, pygame.KMOD_SHIFT)
    assert "Deja de recoger lo que haya por el suelo" in _textos(m)
    robot.tecla(pygame.K_ESCAPE)
    ox, oy = _cerca_de_jugador(p, 1.5)
    d.x, d.y = p.mundo.punto_libre(ox + 0.3, oy)
    o = _objeto("dinero", "Dinero en el suelo", ox, oy, valor=25, tag="botin")
    p.objetos = [o]
    antes = j.dinero
    robot.app.voz.registro.clear()
    p.actualizar_perro(d, 0.5)
    assert o not in p.objetos and j.dinero == antes + 25
    assert "una cartera con 25 euros" in robot.dicho() and "Rex" in robot.dicho()
    # con hambre no hace caso
    j.perro_hambre = 100.0
    o2 = _objeto("dinero", "Dinero en el suelo", *p.mundo.punto_libre(ox, oy), valor=15, tag="botin")
    p.objetos = [o2]
    d.x, d.y = o2.x, o2.y
    p.actualizar_perro(d, 0.5)
    assert o2 in p.objetos
    j.perro_hambre = 0.0
    p.actualizar_perro(d, 0.5)
    assert o2 not in p.objetos
    # y no coge munición de un arma que no llevas
    aid = _arma_valida(p)
    p.j.armas.pop(aid, None)
    balas = _objeto("municion", "Munición de prueba", d.x, d.y, arma=aid, valor=5, tag="botin")
    p.objetos = [balas]
    p.actualizar_perro(d, 0.5)
    assert balas in p.objetos


def test_cualquier_mascota_puede_recoger_no_solo_el_perro(robot):
    p = _partida(robot)
    assert botin_companeros.es_mascota(Persona("perro", 0, 0, "Rex"))
    assert botin_companeros.es_mascota(Persona("gato", 0, 0, "Michi"))
    assert botin_companeros.es_mascota(Persona("mascota_conejo", 0, 0, "Nube"))
    custom = Persona("criatura", 0, 0, "Luna")
    custom.es_mascota = True
    assert botin_companeros.es_mascota(custom)
    assert not botin_companeros.es_mascota(Persona("civil", 0, 0, "Ana"))
    gato = Persona("gato", *_cerca_de_jugador(p, 1.0), "Michi")
    p.personas = [gato]
    assert botin_companeros.alternar_mascotas(p, True) is True
    assert p.orden_mascotas_botin is True and "Michi" in robot.dicho()
    ox, oy = _cerca_de_jugador(p, 1.5)
    gato.x, gato.y = p.mundo.punto_libre(ox + 0.1, oy)
    o = _objeto("dinero", "Dinero en el suelo", ox, oy, valor=20, tag="botin")
    p.objetos = [o]
    antes = p.j.dinero
    robot.app.voz.registro.clear()
    assert botin_companeros.paso_mascota(p, gato, 0.5) is True
    assert o not in p.objetos and p.j.dinero == antes + 20
    assert "Michi" in robot.dicho() and "una cartera con 20 euros" in robot.dicho()
    # se puede apagar la orden y entonces no toca nada
    botin_companeros.alternar_mascotas(p, False)
    o2 = _objeto("dinero", "Dinero en el suelo", gato.x, gato.y, valor=10, tag="botin")
    p.objetos = [o2]
    assert botin_companeros.paso_mascota(p, gato, 0.5) is False
    assert o2 in p.objetos


def test_el_valor_no_se_saca_del_suelo_en_un_servidor_por_su_cuenta(robot):
    p = _partida(robot)
    assert botin_companeros.alternar_tuyos(p, True) is True
    a = p.crear_aliado()
    ox, oy = _cerca_de_jugador(p, 1.8)
    a.x, a.y = ox, oy
    # en el servidor las armas y objetos de valor caídos no aparecen (regla del servidor); lo que sí hay en el suelo,
    # como este dinero, se recoge igual que lo recogerías tú, sin fabricar ningún objeto nuevo
    p.en_servidor = True
    ox, oy = _cerca_de_jugador(p, 1.8)
    a.x, a.y = ox, oy
    dinero = _objeto("dinero", "Dinero en el suelo", ox, oy, valor=10, tag="botin")
    p.objetos = [dinero]
    antes = p.j.dinero
    p.actualizar_aliado(a, 0.5)
    assert dinero not in p.objetos and p.j.dinero == antes + 10
    assert not any(o.tipo in ("valor", "arma") for o in p.objetos)