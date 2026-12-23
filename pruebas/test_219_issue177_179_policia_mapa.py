"""Issues 177 y 179: la policía de cada localidad. Un perfil de policía por mapa (true y false siguen igual), un solo
predicado para lo que sale a por ti y para la radio, la búsqueda que se pierde donde no hay policía (el atraco al banco
de un pueblo sin policía termina), cambiar de localidad buscado (sigue, control o frontera), la radio sin unidades, el
tope del nivel y el retraso, el comprobador del editor y el servidor."""
import copy

import pytest

from editor import modelo
from juego import mundo as M
from juego import persecucion as P
from juego import policia_mapa as PM
from servidor.policia import Policia


@pytest.fixture(autouse=True)
def datos_de_serie():
    yield
    M.cargar_datos()


def _empezar(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in {"sucesos": False, "patrullas_calle": False, "ambulancias": False, "charla_peatones": "nada", "invulnerable": True}.items():
        p.cfg[k] = v
    for k, v in opciones.items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    return p


def _perfil(monkeypatch, m, valor):
    """Cambia la policía de un mapa ya construido durante la prueba (se deshace sola al acabar)."""
    pf = PM.perfil(valor)
    monkeypatch.setattr(m, "perfil_policia", pf)
    monkeypatch.setattr(m, "policia", pf["activa"])


def _desde(robot, n):
    return " | ".join(robot.app.voz.registro[n:])


def _segundos(robot, s):
    robot.frames(int(s * 30) + 2)


def _al_paso_policia(p):
    banco = next(l for l in p.mundo.lugares.values() if l.tipo == "banco")
    p.j.x, p.j.y = p.mundo.punto_libre(banco.x, banco.y)
    p.empezar_atraco_banco(banco)
    ms = p.mision
    assert ms is not None and ms["def"]["id"] == "atraco_banco"
    while ms["def"]["pasos"][ms["paso"]]["tipo"] != "policia":
        p._siguiente_paso()
    for e in ms.get("enemigos", []):
        e.muerto = True
    return ms


# ------------------------------------------------------------------ el perfil: true, false y un diccionario
def test_true_y_false_siguen_igual_y_el_perfil_se_lee_con_sus_topes(robot):
    p = _empezar(robot)
    assert PM.perfil(True)["activa"] is True and PM.perfil(True)["nivel_max"] == 5 and PM.perfil(True)["densidad"] == 1.0
    assert PM.perfil(False)["activa"] is False and not PM.perfil(False)["declarado"]
    pf = PM.perfil({"activa": True, "densidad": 9, "nivel_max": 0, "retraso": "8", "perros": False, "persecucion": "nada", "jurisdiccion": " Guardia rural "})
    assert pf["declarado"] and pf["densidad"] == 3.0 and pf["nivel_max"] == 1 and pf["retraso"] == 8.0 and pf["perros"] is False and pf["helicoptero"] is True
    assert pf["persecucion"] == "" and pf["jurisdiccion"] == "Guardia rural"
    # un mapa con «policia» como diccionario: {"activa": false} es sin policía (antes, bool() de un diccionario daba true)
    c = copy.deepcopy(next(x for x in p.datos["mapas"] if x["id"] == "villaseca"))
    for valor, activa in ((True, True), (False, False), ({"activa": False}, False), ({"nivel_max": 2}, True)):
        c["policia"] = valor
        m = M.Mundo(copy.deepcopy(c))
        assert m.policia is activa and PM.actua_en(m) is activa, valor
    # los mapas de serie: igual que siempre, y en el servidor sin «policia_perfil» (la huella no cambia)
    for m in p.mapas.values():
        assert m.perfil_policia["declarado"] == (m.id == "san_damian")        # la única de serie con su propia policía, y no va en el servidor
        if m.id == "san_damian":
            continue
        assert "policia_perfil" not in PM.para_servidor(m)
    assert p.mundo.policia and p._pol_ciudad() and p.pol_actua()


# ------------------------------------------------------------------ 177: el atraco al banco donde no hay policía termina
def test_el_atraco_al_banco_sin_policia_termina_al_irte_de_su_jurisdiccion(robot, monkeypatch):
    p = _empezar(robot)
    _perfil(monkeypatch, p.mundo, False)
    ms = _al_paso_policia(p)
    robot.frames(3)
    assert p.j.estrellas >= 1                                    # la alarma pone la búsqueda, aunque aquí no haya nadie
    assert not p._pol_ciudad() and not p.pol_actua()
    n = len(robot.app.voz.registro)
    _segundos(robot, P.AJ("jurisdiccion_seg") + 1)
    dicho = _desde(robot, n)
    assert "jurisdicción" in dicho, dicho
    assert p.j.estrellas == 0 and p.j.puntos_busqueda == 0
    robot.frames(5)
    assert p.mision is None or p.mision is not ms or ms["def"]["pasos"][ms["paso"]]["tipo"] != "policia"
    assert not any(v.ia == "policia" for v in p.vehiculos)       # y no ha salido ninguna patrulla


def test_con_policia_el_atraco_sigue_esperando_y_la_opcion_lo_quita(robot, monkeypatch):
    p = _empezar(robot)
    ms = _al_paso_policia(p)
    robot.frames(3)
    p.t_policia = 1e9                                            # que no lleguen patrullas: solo se mira que no se corta
    _segundos(robot, P.AJ("jurisdiccion_seg") + 1)
    assert p.j.estrellas >= 1 and p.mision is ms and ms["def"]["pasos"][ms["paso"]]["tipo"] == "policia"
    p.abandonar_mision()
    p.limpiar_busqueda(False)
    # con la opción quitada, en un sitio sin policía la búsqueda no se corta por la jurisdicción
    p.cfg["policia_jurisdiccion"] = False
    _perfil(monkeypatch, p.mundo, False)
    p.poner_busqueda(2)
    robot.frames(3)
    p.patrulla_enviada = False                                   # y que tampoco se despiste por su cuenta mientras se mira
    p.t_policia = 1e9
    n = len(robot.app.voz.registro)
    _segundos(robot, P.AJ("jurisdiccion_seg") + 1)
    assert p.j.estrellas >= 1 and "jurisdicción" not in _desde(robot, n)


# ------------------------------------------------------------------ cambiar de localidad buscado
def _cambiar(p, destino):
    m = p.mapas[destino]
    x, y = m.punto_libre(m.ancho / 2, m.alto / 2)
    p.cambiar_mapa(destino, x, y)


def test_cruzar_buscado_a_una_localidad_sin_policia_los_pierdes_en_la_frontera(robot, monkeypatch):
    p = _empezar(robot)
    _perfil(monkeypatch, p.mundo, {"activa": True, "persecucion": "sigue"})
    _perfil(monkeypatch, p.mapas["villaseca"], {"activa": False})
    ms = _al_paso_policia(p)
    robot.frames(3)
    assert p.j.estrellas >= 1
    n = len(robot.app.voz.registro)
    _cambiar(p, "villaseca")
    dicho = _desde(robot, n)
    assert "frontera" in dicho, dicho
    assert p.j.estrellas == 0
    robot.frames(5)
    assert p.mision is None or p.mision is not ms or ms["def"]["pasos"][ms["paso"]]["tipo"] != "policia"


def test_con_true_y_false_cambiar_de_localidad_es_como_siempre(robot):
    p = _empezar(robot)
    p.poner_busqueda(3)
    robot.frames(3)
    assert p.j.estrellas == 3
    n = len(robot.app.voz.registro)
    _cambiar(p, "villaseca")
    dicho = _desde(robot, n)
    assert p.j.estrellas == 0 and "frontera" not in dicho and "relevo" not in dicho


def test_la_policia_de_alli_toma_el_relevo_con_su_tope_y_su_retraso_y_la_radio_lo_dice(robot, monkeypatch):
    p = _empezar(robot)
    p.j.objetos["escaner"] = 1
    _perfil(monkeypatch, p.mapas["villaseca"], {"activa": True, "nivel_max": 2, "retraso": 8, "persecucion": "sigue", "jurisdiccion": "la Guardia de Villaseca"})
    p.poner_busqueda(4)
    robot.frames(3)
    assert p.j.estrellas == 4
    origen = p.mundo.nombre
    n = len(robot.app.voz.registro)
    _cambiar(p, "villaseca")
    dicho = _desde(robot, n)
    assert p.mundo.id == "villaseca" and p.j.estrellas == 2, dicho
    assert "la Guardia de Villaseca" in dicho and ("toma el relevo" in dicho or "ya sabe que vienes" in dicho), dicho
    assert "Radio:" in dicho and origen in dicho                 # el último avistamiento, en la otra localidad y dicho así
    assert p.t_policia >= 8.0                                    # la primera patrulla tarda lo de su perfil
    robot.frames(30)
    assert p.j.estrellas == 2                                    # y el nivel no pasa de su tope aunque los puntos den para más


def test_el_tope_del_nivel_y_el_retraso_en_la_propia_localidad(robot, monkeypatch):
    p = _empezar(robot)
    _perfil(monkeypatch, p.mundo, {"activa": True, "nivel_max": 2, "retraso": 12, "densidad": 0.5})
    n = len(robot.app.voz.registro)
    p.poner_busqueda(5)
    robot.frames(3)
    assert p.j.estrellas == 2 and "Nivel de búsqueda 2 de 5" in _desde(robot, n)
    assert p.t_policia >= 12.0 - 1.0
    assert PM.con_densidad(p.mundo, 4) == 2 and PM.con_densidad(p.mundo, 1) == 1
    # sin perfil, lo de siempre
    _perfil(monkeypatch, p.mundo, True)
    p.limpiar_busqueda(False)
    p.poner_busqueda(5)
    robot.frames(3)
    assert p.j.estrellas == 5 and PM.con_densidad(p.mundo, 4) == 4


# ------------------------------------------------------------------ 179: la radio y la policía, de acuerdo
def test_la_radio_no_cuenta_una_persecucion_donde_no_hay_policia(robot, monkeypatch):
    p = _empezar(robot, policia_jurisdiccion=False)
    p.j.objetos["escaner"] = 1
    _perfil(monkeypatch, p.mundo, {"activa": False, "jurisdiccion": "la Guardia del Páramo"})
    p.poner_busqueda(3)
    p.patrulla_enviada = False
    p.t_policia = 1e9
    n = len(robot.app.voz.registro)
    robot.frames(3)
    dicho = _desde(robot, n)
    assert "no hay unidades" in dicho or "no tenemos unidades" in dicho, dicho
    for clave in ("radio_vehiculo", "radio_pie", "radio_quieto", "radio_refuerzos"):
        for frase in P.AJ.lista(clave):
            assert frase.split("{")[0] not in dicho or not frase.split("{")[0].strip(), (clave, dicho)
    # una vez: después, calla
    n = len(robot.app.voz.registro)
    assert p.pol_radio_describir(prioridad=True) is False
    assert p.pol_radio("radio_refuerzos", prioridad=True, calle="x") is False
    assert "Radio:" not in _desde(robot, n)
    # con policía, la radio cuenta lo de siempre
    _perfil(monkeypatch, p.mundo, True)
    n = len(robot.app.voz.registro)
    assert p.pol_radio_describir(prioridad=True) is True and "Radio:" in _desde(robot, n)


def test_la_radio_se_oye_con_escaner_o_en_un_vehiculo_de_la_policia_robado(robot):
    p = _empezar(robot)
    p.j.objetos.pop("escaner", None)
    assert not p.pol_radio_oye()
    for modelo in ("patrulla", "furgon_asalto"):
        v = p.crear_vehiculo(modelo, p.mundo.carril("V", 3, 0), 50.0, 0, None)
        p._subir(v, False, callar=True)
        assert p.pol_radio_oye(), modelo
        p.salir_vehiculo(forzado=True)
    v = p.crear_vehiculo("sedan", p.mundo.carril("V", 3, 0), 50.0, 0, None)
    p._subir(v, False, callar=True)
    assert not p.pol_radio_oye()
    assert {"patrulla", "furgon_asalto"} <= P.vehiculos_con_radio()
    p.cfg["radio_policia"] = False
    p.j.objetos["escaner"] = 1
    assert not p.pol_radio_oye()


# ------------------------------------------------------------------ el comprobador, el editor y el servidor
def test_el_comprobador_avisa_de_un_banco_en_una_localidad_sin_policia(robot):
    p = _empezar(robot)
    cajas = {c["id"]: c.get("busqueda", 2) for c in p.datos["cajas_locales"]}
    base = M.cargar_datos(con_mods=False)
    assert PM.avisos(M.crear_mapas(base).values(), cajas) == []  # las localidades de serie, sin avisos
    pf = PM.perfil(False)
    assert "Banco del Páramo" in PM.aviso_mapa("El Páramo", pf, [("banco", "Banco del Páramo"), ("casa", "Casa")], cajas)
    assert PM.aviso_mapa("El Páramo", pf, [("casa", "Casa"), ("comida", "Bar")], cajas) is None
    assert PM.aviso_mapa("El Páramo", PM.perfil(True), [("banco", "Banco")], cajas) is None
    cat = modelo.Catalogo()
    m = modelo.Mod()
    m.secciones["mapas"].append({"id": "mod_paramo", "nombre": "El Páramo", "tipo": "pueblo", "avenidas": ["Calle A", "Calle B", "Calle C"], "calles": ["Calle 1", "Calle 2"],
                                 "barrios": [{"id": "mod_paramo", "nombre": "El Páramo", "i": [0, 1], "j": [0, 0], "ambiente": "amb_campo", "vehiculos": ["tractor"], "descripcion": "Polvo."}],
                                 "bloques": [{"i": 1, "j": 0, "tipo": "plaza"}], "trafico": 1, "peatones": 2, "policia": False})
    m.secciones["lugares"].append({"id": "mod_banco", "nombre": "Banco del Páramo", "tipo": "banco", "mapa": "mod_paramo", "bloque": [0, 0], "lado": "S", "pos": 40, "desc": "Un banco."})
    _, avisos = modelo.comprobar(m, cat)
    assert any("Banco del Páramo" in a and "jurisdicción" in a for a in avisos), avisos
    m.secciones["mapas"][0]["policia"] = True
    _, avisos = modelo.comprobar(m, cat)
    assert not any("Banco del Páramo" in a and "jurisdicción" in a for a in avisos), avisos


def test_el_editor_guarda_el_perfil_dentro_de_policia_y_lo_vuelve_a_abrir():
    crudo = {"id": "x", "nombre": "X", "tipo": "pueblo", "policia": {"activa": False, "nivel_max": 2, "persecucion": "frontera", "jurisdiccion": "Guardia"}}
    d = modelo.desempaquetar("mapa", crudo)
    assert d["policia"] is False and d["perfil_policia"]["nivel_max"] == 2 and "_extra" not in d
    vuelta = modelo.empaquetar("mapa", d)
    assert vuelta["policia"] == {"activa": False, "nivel_max": 2, "persecucion": "frontera", "jurisdiccion": "Guardia"}
    # sin perfil, un sí o un no como siempre
    for valor in (True, False):
        d = modelo.desempaquetar("mapa", {"id": "x", "nombre": "X", "policia": valor})
        assert modelo.empaquetar("mapa", d)["policia"] is valor
    d = modelo.desempaquetar("mapa", {"id": "x", "nombre": "X", "policia": True})
    d["perfil_policia"] = {"retraso": 5}
    assert modelo.empaquetar("mapa", d)["policia"] == {"activa": True, "retraso": 5}


def test_el_servidor_respeta_el_tope_y_la_densidad_si_el_mapa_los_trae():
    class Sv:
        _po_perfil = Policia._po_perfil
    s = Sv()
    s.mundo = {"mapas": {"a": {"policia": 1}, "b": {"policia": 1, "policia_perfil": {"nivel_max": 2, "densidad": 0.5}}, "c": {"policia_perfil": "mal"}}}
    assert s._po_perfil("a") == (5, 1.0) and s._po_perfil("b") == (2, 0.5) and s._po_perfil("c") == (5, 1.0) and s._po_perfil(None) == (5, 1.0)
    c = {"id": "x", "nombre": "X", "tipo": "pueblo", "avenidas": ["A", "B"], "calles": ["1", "2"], "barrios": [{"id": "b", "nombre": "B", "i": [0, 0], "j": [0, 0]}], "lugares": []}
    assert PM.para_servidor(M.Mundo(dict(c, policia=True))) == {"policia": 1}
    assert PM.para_servidor(M.Mundo(dict(c, policia={"activa": False}))) == {"policia": 0}
    assert PM.para_servidor(M.Mundo(dict(c, policia={"nivel_max": 3}))) == {"policia": 1, "policia_perfil": {"nivel_max": 3, "densidad": 1.0}}
