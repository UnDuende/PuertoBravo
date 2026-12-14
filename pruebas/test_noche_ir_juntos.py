"""Pasar la noche con alguien que no está a la puerta de tu casa: os vais juntos, el GPS marca la casa y, al llegar, se
queda contigo (no se despide en la puerta) y la noche se empieza desde allí; también si hoy ya habíais salido (aviso del
foro: al llegar, la chica desaparecía y en su ficha no se podía pasar la noche)."""
import pygame

from ayudas import elegir, partida, texto
from juego import encuentros, menus_adultos, menus_juego, sistemas


def _preparar(robot):
    robot.app.cfg["adultos"] = True
    robot.app.aplicar_adultos()
    p = partida(robot, vida_en_persona=True, pareja_familiar=True)
    j = p.j
    pers = p.persona_social("lucia")
    r = p.relacion("lucia")
    r.update(estado="pareja", afinidad=95, citas=8, ultimo=p.dia)
    j.pareja = "lucia"
    casa = p.lugares["casa_abuela"]
    if casa.id not in j.propiedades:
        j.propiedades.append(casa.id)
    lejos = p.lugares[pers["lugar"]]
    j.x, j.y = lejos.x, lejos.y                             # en su sitio, lejos de tu casa
    p.reloj = 18 * 60                                       # de día: en la playa de noche, la noche sería allí
    return p, pers, r, casa


def _pedir_la_noche(robot, p):
    menus_adultos.vida_social(p, directo="lucia")
    elegir(robot, "Pasar la noche juntos")
    assert "id juntos" in robot.dicho(), robot.dicho()[-300:]
    assert p.acompanante and p.acompanante["pid"] == "lucia"
    while robot.app.pila[-1] is not p:
        robot.app.pila.pop()


def _llegar_y_empezar(robot, p, r, casa):
    p.teletransportar(casa.x, casa.y)
    menus_juego.lugar(p, casa)                               # Intro en la puerta de casa
    assert p.acompanante and p.acompanante["pid"] == "lucia", robot.dicho()[-300:]
    assert "Llegáis juntos" in robot.dicho()
    elegir(robot, "Pasar la noche con")
    assert any(texto(o) == "Pasar la noche juntos" for o in robot.app.pila[-1].opciones)
    elegir(robot, "Pasar la noche juntos")
    for _ in range(30):
        if (r.get("hoy") or {}).get("noche") == p.dia:
            break
        robot.tecla(pygame.K_RETURN)
        robot.frames(2)
    assert (r.get("hoy") or {}).get("noche") == p.dia, robot.dicho()[-400:]


def test_ir_juntos_a_casa_y_pasar_la_noche(robot):
    p, pers, r, casa = _preparar(robot)
    _pedir_la_noche(robot, p)
    assert p.gps is not None and p.gps["nombre"] == casa.nombre
    _llegar_y_empezar(robot, p, r, casa)


def test_aunque_hoy_ya_hayais_salido(robot, monkeypatch):
    p, pers, r, casa = _preparar(robot)
    monkeypatch.setattr(encuentros, "cara_a_cara", lambda _p, _x: True)      # estáis juntos en su sitio
    r.setdefault("hoy", {})["paseo"] = p.dia                  # esta tarde ya habíais salido a dar una vuelta
    _pedir_la_noche(robot, p)
    monkeypatch.undo()
    assert encuentros.cara_a_cara(p, pers)                   # va contigo de verdad
    _llegar_y_empezar(robot, p, r, casa)


def test_un_paseo_normal_se_sigue_despidiendo_en_la_puerta(robot):
    p, pers, r, casa = _preparar(robot)
    assert sistemas.empezar_paseo(p, pers)
    p.acompanante["metros"] = 100
    p.teletransportar(casa.x, casa.y)
    menus_juego.lugar(p, casa)
    assert p.acompanante is None and "hasta la puerta de casa" in robot.dicho()
