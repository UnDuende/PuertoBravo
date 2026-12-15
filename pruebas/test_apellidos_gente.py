"""Nombre y apellido para la gente de tu banda, tu vida social y Brava Cita, como la gente de la calle: así se distingue
a dos Saúles o a dos Lucías en los avisos y en los menús (foro, mensajes 1284 y 1294 a 1296). Los apellidos están en los
datos (gente.json, y el campo «apellido» de cada persona y perfil); una partida antigua los recibe al cargarse, siempre
los mismos; un nombre que ya trae apellido o un apodo se quedan como están."""
import json

from juego import gente as G, vida_protagonista as VP
from ayudas import partida


def test_la_gente_nueva_de_la_banda_lleva_apellido_y_no_se_repite(robot):
    p = partida(robot)
    p.j.banda = 60
    fichas = p.banda_fichas()
    nombres = [f["n"] for f in fichas]
    assert all(len(n.split()) == 2 and n.split()[1] in G.lista("apellidos") for n in nombres), nombres[:5]
    assert len(set(nombres)) == len(nombres)
    p.j.banda += 1
    nuevo = p.banda_alta("Saúl", "h")
    assert nuevo["n"].startswith("Saúl ") and len(nuevo["n"].split()) == 2
    p.j.banda += 1
    assert p.banda_alta("el Gallego", "h")["n"] == "el Gallego"           # un apodo de la cárcel, tal cual


def test_una_partida_antigua_recibe_apellidos_fijos(robot):
    p = partida(robot)
    antiguas = [{"id": 1, "n": "Saúl", "g": "h"}, {"id": 2, "n": "Saúl", "g": "h"}, {"id": 3, "n": "Ramón Cano", "g": "h"},
                {"id": 4, "n": "Ramón", "g": "h"}]
    p.j.banda = 4
    p.j.banda_gente = json.loads(json.dumps(antiguas))
    primera = [f["n"] for f in p.banda_fichas()]
    assert primera[0].startswith("Saúl ") and primera[1].startswith("Saúl ") and primera[0] != primera[1]
    assert primera[2] == "Ramón Cano" and primera[3].startswith("Ramón ") and primera[3] != "Ramón Cano"
    assert [f["n"] for f in p.banda_fichas()] == primera                  # no cambian al volver a mirar
    p.j.banda_gente = json.loads(json.dumps(antiguas))
    assert [f["n"] for f in p.banda_fichas()] == primera                  # la misma partida, los mismos apellidos


def test_vida_social_y_brava_cita_con_apellido(robot):
    p = partida(robot)
    assert p.nombre_social("lucia") == "Lucía Ferrer"
    pf = next(x for x in VP.PERFILES if x["id"] == "lucia_c")
    assert pf["nombre"] == "Lucía Herrera"
    assert all(len(x["nombre"].split()) >= 2 for x in p.dato_adulto("personas") + VP.PERFILES)
    # un mod sin apellidos: uno fijo por su identificador; uno con el apellido en el nombre, tal cual
    d = {"adultos": {"personas": [{"id": "mod_ana", "nombre": "Ana"}, {"id": "mod_eva", "nombre": "Eva Luna"}]},
         "perfiles_citas": [{"id": "mod_leo", "nombre": "Leo", "apellido": "Cifuentes"}]}
    G.completar_apellidos(d)
    G.completar_apellidos(d)                                             # se puede repetir
    ana, eva = d["adultos"]["personas"]
    assert ana["nombre"].startswith("Ana ") and ana["nombre"].split()[1] in G.lista("apellidos")
    assert eva["nombre"] == "Eva Luna" and d["perfiles_citas"][0]["nombre"] == "Leo Cifuentes"
    otra = {"adultos": {"personas": [{"id": "mod_ana", "nombre": "Ana"}]}}
    G.completar_apellidos(otra)
    assert otra["adultos"]["personas"][0]["nombre"] == ana["nombre"]


def test_la_cita_de_una_partida_antigua_recibe_el_apellido_de_su_perfil(robot):
    p = partida(robot)
    p.j.relaciones["contacto_cita_marina"] = {"afinidad": 20, "contacto": {"id": "contacto_cita_marina", "nombre": "Marina", "perfil": "marina",
                                                                            "edad": 27, "genero": "m"}}
    robot.app.empezar_partida(json.loads(json.dumps(p.a_dict())), avisar=False)
    q = robot.app.partida
    assert q.nombre_social("contacto_cita_marina") == "Marina Esteve"
