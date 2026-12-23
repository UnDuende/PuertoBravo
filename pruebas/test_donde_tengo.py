"""«Dónde tengo cada cosa»: el buscador del móvil que mira en los sitios donde ya guardas lo tuyo (donde_tengo.py)."""
import json

import pytest

from ayudas import elegir, partida, texto
from juego import menus_juego


@pytest.fixture
def p(robot):
    p = partida(robot, dinero=500)
    j = p.j
    casa = p.lug("piso_centro")
    j.propiedades.append(casa.id)
    a = p.almacen(casa.id)
    a["objetos"] += [{"id": "reloj", "robado": True}, {"id": "reloj", "robado": True}, {"id": "anillo"}]
    a["armas"]["pistola"] = {"cargador": 5, "reserva": 0}
    a["dinero"] = 1234
    j.despensa[casa.id] = [{"id": "leche", "n": 2, "cad": p.dia + 3}, {"id": "arroz", "n": 1, "cad": 0}]
    j.mochila.append({"id": "reloj", "robado": False})
    j.garajes[casa.id] = [{"modelo": "utilitario", "nombre": "El Cascabel", "salud": 100}]
    j.barcos.append({"modelo": "lancha", "salud": 100, "nombre": "La Gaviota", "en": next(l.id for l in p.lugares.values() if l.tipo == "embarcadero")})
    j.arsenal.armas["pistola"] = 3
    j.farmacia_clinica.botiquin = {"gripe": [p.dia + 5]}
    j.agronomia.silo = {"trigo": {"buena": 40.0}}
    return p


def _donde(p, que):
    return {s.nombre: c for c, s in p.sis.donde_tengo.buscar(que)}


def test_busca_en_todos_los_sitios_que_ya_existen(p):
    casa = p.nombre_lugar(p.lug("piso_centro"))
    relojes = _donde(p, "reloj")
    assert relojes["El armario de " + casa].endswith("robado: 2") and "Lo que llevas encima y en la mochila" in relojes
    assert "La nevera de " + casa in _donde(p, "leche") and "La despensa de " + casa in _donde(p, "arroz")
    assert "El garaje de " + casa in _donde(p, "cascabel")
    assert any(s.startswith("Barcos amarrados") for s in _donde(p, "gaviota"))
    assert _donde(p, "pistola")["El armero de tu banda"].endswith(": 3")
    assert "El silo y el almacén de tu granja" in _donde(p, "trigo")
    assert any(s.nombre == "El botiquín de casa" for s in p.sis.donde_tengo.sitios())
    assert "1234" in _donde(p, "dinero armario")["El armario de " + casa]


def test_da_igual_con_tildes_y_mayusculas_y_sin_escribir_nada_no_sale_todo(p):
    assert _donde(p, "RELÓJ") == _donde(p, "reloj")
    assert not p.sis.donde_tengo.buscar("  ") and not p.sis.donde_tengo.buscar("elefante")


def test_mirar_no_cambia_nada(p):
    p.sis.donde_tengo.sitios()
    antes = json.dumps(p.j.a_dict(), sort_keys=True, default=str)
    p.sis.donde_tengo.buscar("reloj")
    assert json.dumps(p.j.a_dict(), sort_keys=True, default=str) == antes


@pytest.mark.parametrize("modo", ["lista", "categorias", "categorias_ahora"])
def test_desde_el_movil_se_busca_y_se_marca_en_el_gps(robot, p, modo):
    p.cfg["movil_categorias"] = modo
    menus_juego.movil(p)
    if modo != "lista":
        elegir(robot, "Tú: inventario")
    elegir(robot, "Dónde tengo cada cosa")
    elegir(robot, "Buscar por su nombre")
    for letra in "leche":
        robot.tecla(ord(letra), unicode=letra)
    robot.tecla(13)
    m = robot.app.pila[-1]
    assert "En: La nevera" in texto(m.opciones[0]), robot.dicho()[-300:]
    elegir(robot, texto(m.opciones[0]))
    assert robot.app.pila[-1] is p and p._lugar_del_gps().id == "piso_centro"


def test_se_recorren_los_sitios(robot, p):
    p.sis.donde_tengo.menu()
    elegir(robot, "El armario de")
    assert any("anillo" in texto(o) for o in robot.app.pila[-1].opciones)
