"""Issue 285: vendiendo pan en el Horno San Telmo, el juego se cerraba con un fallo. Pasaba en cualquier mostrador cuando
entraba un ladrón y no lo notabas: al darle el cambio, el juego decía qué te había robado después de haberlo quitado
del estante. Se juega como una persona: flechas por la panadería, Intro en los menús."""
import pygame

from juego import dependiente as D
from ayudas import partida, elegir


def _ladron_que_pide_pan(t):
    """El cliente que espera en el mostrador pasa a ser un ladrón que pide una barra de pan y se guarda otra cosa."""
    tipo = next(c for c in D.clientes(t.p) if c.get("clase") == "ladron")
    pan = next(a for _, arts in t.secciones for a in arts if a["nombre"].lower() == "barra de pan")
    otro = next(a for _, arts in t.secciones for a in arts if a["id"] != pan["id"])
    t.cliente = {"tipo": tipo, "clase": "ladron", "pide": {pan["id"]: 1}, "paciencia": 40, "pasos": 0, "fase": "pide", "errores": 0,
                 "charla": None, "trato": None, "descuento": None, "ayudado": False, "sospecha": False, "robado": otro["id"],
                 "aviso": False, "ultimo_aviso": False}
    return pan, otro


def test_el_ladron_que_no_notas_paga_y_se_va_sin_cerrar_el_juego(robot, monkeypatch):
    monkeypatch.setitem(D.AJ.n, "ladron_pista", 0)                 # no oyes nada raro: no lo notas
    p = partida(robot, dinero=100)
    l = p.lug("horno_santelmo")
    assert l.nombre == "Horno San Telmo" and D.mostrador_de(p, l, empleo=True)
    pant = D.jornada_jugada(p, l)
    assert pant is not None and robot.app.pila[-1] is pant
    t = pant.turno
    pan, otro = _ladron_que_pide_pan(t)
    robot.tecla(pygame.K_RIGHT)                                     # a la panadería
    robot.tecla(pygame.K_RETURN)
    elegir(robot, "Barra de pan")                                   # coges la barra
    assert t.llevas == {pan["id"]: 1}
    robot.tecla(pygame.K_ESCAPE)
    robot.tecla(pygame.K_LEFT)                                      # al mostrador
    robot.tecla(pygame.K_RETURN)
    elegir(robot, "Pasar por caja lo que llevas")
    elegir(robot, "Decirle: son " + D._euros(pan["precio"]))
    c = t.cliente
    elegir(robot, "Devolverle " + D._euros(c["billete"] - c["cobras"]))   # aquí se cerraba el juego
    dicho = robot.dicho()
    assert "Paga lo poco que ha pedido y sale deprisa." in dicho
    assert "Más tarde echas en falta " + otro["nombre"].lower() + " en el estante: te lo han robado." in dicho
    assert t.ladrones_idos == 1 and t.merma == otro["precio"] and t.servidos == 1 and t.cliente is not c


def test_el_ladron_que_pillas_no_dice_que_te_haya_robado(robot):
    p = partida(robot, dinero=100)
    l = p.lug("horno_santelmo")
    t = D.Turno(p, l, D.mostrador_de(p, l, empleo=True))
    pan, otro = _ladron_que_pide_pan(t)
    t.cliente["sospecha"] = True                                    # lo has oído, pero le dejas pagar
    t.llevas = {pan["id"]: 1}
    assert t.servir()
    t.decir_precio(pan["precio"])
    frase = t.dar_cambio(t.cliente["billete"] - t.cliente["cobras"])
    assert "Paga lo poco que ha pedido y sale deprisa." in frase and "te lo han robado" not in frase
    assert t.ladrones_idos == 1 and t.merma == otro["precio"]
