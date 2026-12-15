"""El atropello a un peatón deja una escena de verdad: el coche lo lanza, el daño depende de la masa del vehículo, el
herido se queda un rato en el suelo antes de levantarse, el muerto yace más tiempo y se ve en el radar, y de sus bolsillos
saltan la cartera y algún objeto de valor. En un servidor en línea los objetos de valor caídos siguen sin salir (regla
del servidor), pero la cartera, la escena y el cuerpo sí."""
import pygame

from juego import vehiculos_calle as VC
from juego.entidades import Persona


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in {**dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada", movimiento="brujula"), **opciones}.items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    return p


def _sitio_libre(p, largo=16.0):
    m = p.mundo
    x0, y0 = p.pos()
    for r in range(0, 400, 3):
        for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)):
            x, y = x0 + dx, y0 + dy
            if all(m.transitable(x, y + k * 0.5) for k in range(int(largo * 2))) and all(m.transitable(x + s, y + 4) for s in (-3, 3)):
                return x, y
    raise AssertionError("no hay sitio libre")


def _subir(robot, p, modelo, x, y):
    v = p.crear_vehiculo(modelo, x + 2, y, 0, "aparcado")
    p.j.x, p.j.y = x, y
    robot.tecla(pygame.K_f)
    robot.saltar_dialogos()
    assert p.j.veh is v, robot.dicho()
    v.x, v.y = x, y
    return v


def _atropellar(robot, monkeypatch, p, modelo="sedan", vel=16.0, azar=0.0):
    x, y = _sitio_libre(p)
    v = _subir(robot, p, modelo, x, y)
    v.dir = v.rumbo = 0.0
    q = Persona("civil", x, y + 1.6)
    p.personas.append(q)
    monkeypatch.setattr(VC.random, "random", lambda: azar)
    v.vel = vel
    p._choques_jugador(v)
    monkeypatch.undo()
    return v, q, x, y


def test_un_atropello_a_toda_velocidad_deja_el_cadaver_y_lo_que_llevaba(robot, monkeypatch):
    p = _partida(robot)
    v, q, x, y = _atropellar(robot, monkeypatch, p, "sedan", 16.0)
    assert q.muerto and q.queda and q in p.personas
    assert v.vel < 16.0                                            # el golpe frena un poco el coche
    assert q.y > y + 1.6 or q.x != x                               # el cuerpo sale despedido hacia delante
    dicho = robot.dicho()
    assert "Has atropellado a un peatón." in dicho and ("cae tendido" in dicho or "queda inmóvil" in dicho)
    dinero = [o for o in p.objetos if o.tipo == "dinero" and o.tag == "botin"]
    valor = [o for o in p.objetos if o.tipo == "valor"]
    assert dinero and valor and "cartera" in dicho
    # el cuerpo ya no desaparece a los 50 metros ni a los 25 segundos como el resto de caídos
    assert p.vc_poblar_persona(q, 60.0) is False
    p.t += 30.0
    assert p.vc_poblar_persona(q, 60.0) is False
    assert p.vc_poblar_persona(q, VC.AJ("escena_metros") + 1) is True
    p.t += VC.AJ("escena_seg")
    assert p.vc_poblar_persona(q, 5.0) is True
    # y se ve en el radar como cadáver
    p.cfg["radar_filtro"] = "todo"
    p.j.veh = None
    p.j.x, p.j.y = x, y
    lista = p._radar_construir()
    assert any(q is obj and "cadáver" in txt for txt, _, _, obj in lista)


def test_el_golpe_depende_de_la_masa_y_el_herido_se_queda_en_el_suelo(robot, monkeypatch):
    p = _partida(robot, sin_policia=True)
    v, q, x, y = _atropellar(robot, monkeypatch, p, "sedan", 7.0, azar=0.99)
    dano = 7.0 * VC.clase_de(v.modelo)["dano_ms"]
    assert not q.muerto and q.salud == max(0.0, 50.0 - max(VC.AJ("dano_min"), dano))
    assert q.atrop_suelo > 0 and q.estado == "atropellado" and not q.hostil
    assert "se queda en el suelo" in robot.dicho() or "Cae al asfalto" in robot.dicho()
    # tirado en el suelo no se mueve ni se va corriendo mientras le dure
    antes = (q.x, q.y)
    p.actualizar_personas(0.5)
    assert (q.x, q.y) == antes and q.estado == "atropellado"
    q.atrop_suelo = 0.05
    p.actualizar_personas(0.1)
    assert q.estado == "huye" and q.t_estado >= 6.0 and q.atrop_suelo == 0.0
    assert "se incorpora" in robot.dicho() or "se levanta" in robot.dicho()
    # un coche pesado a la misma velocidad hace mucho más daño que uno ligero
    assert VC.clase_de(p.modelos["camion"])["dano_ms"] > VC.clase_de(v.modelo)["dano_ms"]


def test_en_el_servidor_no_salen_objetos_de_valor_pero_si_la_cartera(robot, monkeypatch):
    p = _partida(robot)
    q = Persona("civil", *p.pos())
    p.personas.append(q)
    p.en_servidor = True
    monkeypatch.setattr(VC.random, "random", lambda: 0.0)
    p.vc_botin_atropello(q, 1.0)
    monkeypatch.undo()
    assert any(o.tipo == "dinero" for o in p.objetos)
    assert not any(o.tipo == "valor" for o in p.objetos)


def test_el_atropellado_no_se_vuelve_a_golpear_en_el_mismo_empujon(robot, monkeypatch):
    p = _partida(robot)
    v, q, x, y = _atropellar(robot, monkeypatch, p, "sedan", 7.0, azar=0.99)
    salud = q.salud
    v.vel = 7.0
    p._choques_jugador(v)
    assert q.salud == salud                                     # el atropello tiene un margen de 0,8 s

def test_con_la_opcion_en_no_el_atropello_es_el_de_antes(robot, monkeypatch):
    p = _partida(robot, atropello_escena=False)
    v, q, x, y = _atropellar(robot, monkeypatch, p, "sedan", 16.0)
    assert q.muerto and not getattr(q, "queda", False)            # sin escena: el cuerpo no se queda
    assert not getattr(q, "atrop_suelo", 0.0)
    assert "cae tendido" not in robot.dicho() and "queda inmóvil" not in robot.dicho()
