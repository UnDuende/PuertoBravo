"""Issue 228: el piloto con prisa chocaba. La frenada automática mira más lejos cuanto más rápido va, y frena ante el que
cruza por delante si va a llegar al cruce a la vez (con prisa se salta los semáforos y embestía de lado, policía incluida)."""


def _escena(robot):
    p = robot.nueva_partida()
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    x, y = p.pos()
    v = p.crear_vehiculo("sedan", x, y, 0, None)               # hacia el norte
    return p, v, x, y


def test_frena_ante_el_que_cruza_y_llegaria_a_la_vez(robot):
    p, v, x, y = _escena(robot)
    v.vel = 30.0
    o = p.crear_vehiculo("sedan", x - 20.0, y + 30.0, 1, "trafico")      # hacia el este, cruza 30 m por delante
    o.vel = 20.0                                                 # llega al cruce en 1 s; tú, en 1 s
    p._frenada_auto(v, 0.2, 10.0)
    assert v.vel < 30.0


def test_no_frena_si_el_que_cruza_ya_habra_pasado(robot):
    p, v, x, y = _escena(robot)
    v.vel = 30.0
    o = p.crear_vehiculo("sedan", x + 10.0, y + 45.0, 1, "trafico")      # ya ha cruzado tu camino y se aleja
    o.vel = 20.0
    p._frenada_auto(v, 0.2, 10.0)
    assert v.vel == 30.0


def test_a_mucha_velocidad_mira_mas_lejos_que_40_metros(robot):
    p, v, x, y = _escena(robot)
    v.vel = 45.0
    o = p.crear_vehiculo("sedan", x, y + 70.0, 0, "aparcado")            # parado en tu carril a 70 m
    p._frenada_auto(v, 0.2, 10.0)
    assert v.vel < 45.0
