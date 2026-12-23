"""La ficha de quien cumplió su sueño dice su oficio de ahora, no el de antes (foro)."""
import pytest

from ayudas import partida, texto
from juego import menus_adultos, suenos


@pytest.mark.parametrize("pid,sueno,antes,ahora", [("lucia", "bar_propio", "Camarera", "Dueña de su propio bar"),
                                                   ("andres", "gimnasio_propio", "Entrenador", "Dueño de su propio gimnasio de boxeo")])
def test_la_ficha_dice_su_oficio_de_ahora(robot, pid, sueno, antes, ahora):
    p = partida(robot, vida_en_persona=False)
    pers = p.persona_social(pid)
    p.relacion(pid).update(estado="pareja", afinidad=80)
    p.j.pareja = pid

    def ficha():
        menus_adultos.vida_social(p, directo=pid)
        t = texto(robot.app.pila[-1].opciones[0])
        while robot.app.pila[-1] is not p:
            robot.app.pila.pop()
        return t
    assert antes in ficha() and suenos.oficio_de(p, pers) == ""
    p.sn(pid)["cumplidos"].append({"id": sueno, "dia": p.dia, "local": None, "coche": None, "tu": True})
    assert ahora in ficha() and antes not in ficha()
    assert pers["desc"].split(". ")[1][:20] in ficha()           # lo demás de su ficha sigue
    assert ahora in p.relacion_ia_txt(pid)
    p.sn(pid)["cumplidos"].append({"id": "viaje_japon", "dia": p.dia})      # un sueño que no cambia el oficio no lo borra
    assert ahora in ficha()
