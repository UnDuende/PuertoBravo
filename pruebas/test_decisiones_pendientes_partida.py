"""Decisiones pendientes en el móvil y la confirmación del gasto de las arcas, en una partida de verdad: el robot gobierna
un pueblo, llega una crisis, la ve en la lista del móvil, la abre desde ahí y confirma (o no) lo que sale de las arcas.
Y las dos opciones: sin confirmación se paga al elegir, y sin la lista no sale en el móvil."""
import pygame

from ayudas import elegir, partida, texto
from ayudas.menus import cambiar_opciones
from juego import decisiones_pendientes as dp

PUEBLO = "villaseca"


class Azar:
    def random(self):
        return 0.5

    def choice(self, s):
        return list(s)[0]

    def uniform(self, a, b):
        return (a + b) / 2.0

    def randint(self, a, b):
        return (a + b) // 2

    def shuffle(self, s):
        pass


def _alcalde_con_crisis(robot, **opciones):
    p = partida(robot, dinero=200000, politica_municipal="efectos", alcaldia="todo", secretos_favores=True, **opciones)
    c = {"grupos": p.alc_grupos_iniciales(PUEBLO), "programa": []}
    p._alc_posesion(PUEBLO, p.alc_concejales(PUEBLO) // 2 + 1, c)
    l = p.alc_l(PUEBLO)
    l["arcas"] = 50000
    assert p.alc_nueva_crisis(PUEBLO, "temporal", rng=Azar())
    return p, l


def _abrir_la_crisis_desde_el_movil(robot, p):
    dp.abrir(p)
    lista = robot.app.pila[-1]
    assert lista.titulo.startswith("Decisiones pendientes"), lista.titulo
    elegir(robot, "Crisis en", contiene=True)
    elegir(robot, "Abrir la decisión original")
    assert robot.app.pila[-1].titulo.startswith("Un temporal"), robot.app.pila[-1].titulo
    return lista


def test_la_crisis_en_la_lista_y_el_gasto_que_se_confirma(robot):
    p, l = _alcalde_con_crisis(robot)
    fila = next(f for f in dp.reunir(p) if f.clave[0] == "crisis")
    assert fila.texto.startswith("Crisis en") and fila.ayuda.startswith("Si vence: Esperar a que pase")
    _abrir_la_crisis_desde_el_movil(robot, p)
    m = elegir(robot, "Todos los servicios")
    pregunta = robot.app.pila[-1]
    assert pregunta is not m and "Gasto único" in pregunta.titulo and "euros de las arcas" in pregunta.titulo
    assert l["arcas"] == 50000 and l["crisis"]
    elegir(robot, "No, volver")
    assert l["arcas"] == 50000 and l["crisis"]
    elegir(robot, "Todos los servicios")
    pregunta = robot.app.pila[-1]
    pregunta.i = next(i for i, o in enumerate(pregunta.opciones) if texto(o).startswith("Sí, confirmar"))
    robot.tecla(pygame.K_F1)
    assert "Se paga de las arcas" in robot.app.voz.registro[-1]
    robot.tecla(pygame.K_RETURN)
    assert l["crisis"] is None and l["arcas"] < 50000
    assert not any(f.clave[0] == "crisis" for f in dp.reunir(p))


def test_sin_confirmacion_se_paga_al_elegir(robot):
    p, l = _alcalde_con_crisis(robot, alcaldia_confirmar_gasto=False)
    _abrir_la_crisis_desde_el_movil(robot, p)
    elegir(robot, "Todos los servicios")
    assert l["crisis"] is None and l["arcas"] < 50000
    assert not any("Gasto único" in str(getattr(x, "titulo", "")) for x in robot.app.pila)


def test_la_opcion_del_movil(robot):
    p, _ = _alcalde_con_crisis(robot)
    assert [o.texto for o in dp.opciones_movil(p)] == ["Decisiones pendientes"]
    p.cfg["movil_decisiones"] = False
    assert dp.opciones_movil(p) == []


def test_las_opciones_estan_en_su_seccion(robot):
    partida(robot)
    hechos = cambiar_opciones(robot, ("alcaldia_confirmar_gasto", "movil_decisiones"),
                              con={"politica_municipal": "efectos", "alcaldia": "todo"})
    assert hechos["alcaldia_confirmar_gasto"].antes is True and hechos["alcaldia_confirmar_gasto"].seccion.startswith("La alcaldía")
    assert hechos["movil_decisiones"].antes is True and hechos["movil_decisiones"].seccion.startswith("El móvil")
    assert "lo de serie" in hechos["alcaldia_confirmar_gasto"].ayuda and "lo de serie" in hechos["movil_decisiones"].ayuda
