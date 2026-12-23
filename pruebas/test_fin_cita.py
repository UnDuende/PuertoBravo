"""Al acabar una cita (foro): seguir juntos, acompañar a la otra persona o despediros, según cómo haya ido, y que siempre se diga
cómo se va. Antes desaparecía sin decir nada."""
import pytest

from ayudas import elegir, partida, texto
from juego import encuentros, fin_cita, sistemas


def _cita(robot, pid="lucia", afinidad=60, **cfg):
    """Una cita ya empezada, en un sitio lejos del suyo, con la escena abierta."""
    p = partida(robot, dinero=5000, pareja_familiar=True, **cfg)
    p.j.ropa_puesta = getattr(p.j, "ropa_puesta", None)
    pers = p.persona_social(pid)
    p.relacion(pid).update(afinidad=afinidad, ultimo=p.dia)
    p.reloj = 17 * 60.0
    lugar = next(l for l in p.mundo.lugares.values() if l.tipo == "cine")
    p.teletransportar(lugar.x, lugar.y)
    act = next(a for a in p.dato_adulto("actividades") if a["id"] == "cine")
    assert encuentros.vivir_cita(p, pers, act, lugar)
    while robot.app.pila[-1].__class__.__name__ == "Dialogo":
        robot.tecla(27)
    return p, pers, lugar


@pytest.mark.parametrize("pid", ["lucia", "andres"])
def test_despedirse_dice_como_se_va(robot, pid):
    p, pers, _ = _cita(robot, pid)
    assert "¿Qué hacéis?" in robot.app.pila[-1].titulo and pers["nombre"] in robot.app.pila[-1].titulo
    elegir(robot, "Despediros")
    assert robot.app.pila[-1] is p and p.acompanante is None and any("se va " + m in robot.dicho() for m in fin_cita.AJ.lista("medios_dia"))


def test_seguir_juntos_y_acompanarla(robot):
    p, pers, _ = _cita(robot)
    elegir(robot, "Seguir juntos")
    assert p.acompanante["pid"] == "lucia" and robot.app.pila[-1] is p
    sistemas.terminar_paseo(p, calle=True)
    assert "Se va en" in robot.dicho() or "Se va andando" in robot.dicho()
    p.sis.fin_cita.al_acabar(pers, p.lugar_cercano(16), True)
    base = encuentros.base(p, pers)
    elegir(robot, "Acompañar a Lucía")
    assert p.acompanante and p.gps["nombre"] == base.nombre
    antes = p.relacion("lucia")["afinidad"]
    sistemas.visita_con_acompanante(p, base)
    assert p.acompanante is None and p.relacion("lucia")["afinidad"] >= antes + 3 and "Gracias por acompañarme" in robot.dicho()


def test_si_ha_ido_mal_prefiere_irse(robot):
    p, pers, lugar = _cita(robot)
    elegir(robot, "Despediros")
    p.j.estrellas = 2
    p.sis.fin_cita.al_acabar(pers, lugar, True)
    elegir(robot, "Seguir juntos")
    assert p.acompanante is None and "se despide deprisa" in robot.dicho()


def test_con_las_otras_opciones_no_hay_menu(robot):
    p, pers, lugar = _cita(robot, fin_cita="avisar")
    assert robot.app.pila[-1] is p and "se va" in robot.dicho()
    p.cfg["fin_cita"] = "no"
    antes = robot.dicho()
    p.sis.fin_cita.al_acabar(pers, lugar, True)
    assert robot.dicho() == antes and robot.app.pila[-1] is p


def test_viviendo_juntos_se_vuelve_a_casa(robot):
    p, pers, lugar = _cita(robot)
    elegir(robot, "Despediros")
    p.j.pareja = p.j.convive = "lucia"
    p.j.convive_casa = "casa_abuela"
    p.relacion("lucia")["estado"] = "pareja"
    if "casa_abuela" not in p.j.propiedades:
        p.j.propiedades.append("casa_abuela")
    p.sis.fin_cita.al_acabar(pers, lugar, True)
    assert any(texto(o).startswith("Volver a casa juntos") for o in robot.app.pila[-1].opciones)
    elegir(robot, "Volver a casa juntos")
    sistemas.visita_con_acompanante(p, p.lugares["casa_abuela"])
    assert p.acompanante is None and "Llegáis juntos a casa" in robot.dicho()
