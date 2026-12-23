"""Las criptas del cementerio (criptas.py): se baja solo desde el cementerio, se juega de oído, sala por sala, con trampas que se
oyen antes de saltar, atajos, derrumbes y el vigilante; con tu perro o con uno de tu banda. Lo hallado es robado: venderlo
puede acabar en expolio, y entregarlo en un museo sube el prestigio. Con un permiso, que caduca, es legal y va al taller del
museo, donde se restaura de oído, se cobra al entregarlo y completa colecciones."""
import copy
import json
import os
import random

import pygame
import pytest

from juego import config, contenido, criptas as CR, criptas_museo as CM, menus_lugar, menus_movil, museos, opciones_dep, rutas
from juego.ciudad_viva import Escena
from juego.menus import Menu
from juego.mochila import CATALOGO, opciones_empenos
from ayudas import partida, elegir, texto, al_juego
from ayudas.menus import opciones_del_menu, secciones_del_menu


def _ir(robot, p, ident, hora):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.reloj = hora * 60.0
    robot.frames(1)
    return l


def _al_museo(robot, p):
    """Entra en el Museo del Mar un día que no cierra por descanso."""
    l = _ir(robot, p, "museo", 11)
    while not p.mus_abierto(museos.museo(l)):
        p.dia += 1
    menus_lugar.lugar(p, l)


def _sitios(monkeypatch, p, **cambios):
    """Las criptas de la partida con los números cambiados (se deshace al acabar la prueba)."""
    sitios = copy.deepcopy(p.datos["sitios_cripta"])
    for s in sitios:
        s.update(cambios)
    monkeypatch.setitem(p.datos, "sitios_cripta", sitios)


def _salas(monkeypatch, p, **cambios):
    salas = copy.deepcopy(p.datos["salas_cripta"])
    for s in salas:
        s.update(cambios)
    monkeypatch.setitem(p.datos, "salas_cripta", salas)


def _bajar(robot, p, l, como="Despacio", decide=None, cripta="La cripta de la capilla vieja"):
    """Baja a una cripta desde el menú del cementerio y juega la escena con Intro. En cada menú, decide(menú) dice qué se
    elige; si no dice nada, cómo avanzar, o la última opción, que es subir."""
    menus_lugar.lugar(p, l)
    elegir(robot, "Bajar a las criptas")
    elegir(robot, cripta)
    return _jugar(robot, como, decide)


def _jugar(robot, como="Despacio", decide=None):
    e = robot.app.pila[-1]
    assert isinstance(e, Escena)
    for _ in range(200):
        if e.acabado:
            return e
        cima = robot.app.pila[-1]
        if isinstance(cima, Menu):
            textos = [texto(o) for o in cima.opciones]
            elige = (decide(cima, textos) if decide else None) or next((t for t in textos if t.startswith(como)), textos[-1])
            elegir(robot, elige)
        else:
            robot.tecla(pygame.K_RETURN)
            robot.frames(2)
    raise AssertionError("la escena no acaba")


def test_la_opcion_los_datos_y_el_editor(robot):
    assert config.POR_DEFECTO["criptas"] == "normal" and config.OPCIONES["criptas"] == ["normal", "suave", "no"]
    assert "criptas" in opciones_dep.FOTO and contenido.SISTEMAS["criptas"] == "delitos"
    with open(os.path.join(rutas.DATOS, "museos.json"), encoding="utf-8") as f:
        d = json.load(f)
    for seccion, aj in (("criptas", CR.AJ), ("criptas_museo", CM.AJ)):
        assert set(d[seccion][0]) == set(aj._n) | set(aj._l) | {"id"}
    piezas = {x for s in d["sitios_cripta"] for x in s["piezas"]}
    assert len(d["sitios_cripta"]) == 3 and piezas <= set(CATALOGO)          # cada pieza es un objeto de la mochila
    from editor import esquema
    assert {"ajuste_criptas", "sitio_cripta", "sala_cripta", "trampa_cripta", "ajuste_criptas_museo", "material_cripta", "coleccion_cripta"} <= set(esquema.ESQUEMAS)
    sitios, trampas = {s["id"] for s in d["sitios_cripta"]}, {t["id"] for t in d["trampas_cripta"]}
    salas = {s["id"]: s for s in d["salas_cripta"]}
    for s in salas.values():
        assert s["cripta"] in sitios and set(s["trampas"]) <= trampas and set(s.get("piezas", [])) <= piezas
        assert all(salas[x]["cripta"] == s["cripta"] for x in s["lleva"])
    for c in sitios:                                       # en cada cripta, varias salas y un atajo
        assert len([s for s in salas.values() if s["cripta"] == c]) >= 2 and any(s.get("atajo") for s in salas.values() if s["cripta"] == c)
    assert sorted(x for m in d["materiales_cripta"] for x in m["piezas"]) == sorted(piezas)     # cada pieza, con su material y en su colección
    assert {x for c in d["colecciones_cripta"] for x in c["piezas"]} == piezas
    assert {c["sala"] for c in d["colecciones_cripta"]} <= {s["id"] for s in d["salas_museo"]}
    robot.nueva_partida()
    seccion = next(t for t, claves in secciones_del_menu(robot) if "criptas" in claves)
    ops = opciones_del_menu(robot)
    assert seccion.startswith("La calle") and "expolio" in ops["criptas"].ayuda
    for clave in ("criptas_salas", "criptas_trampas", "criptas_restaurar", "criptas_permiso", "criptas_compania"):
        assert clave in opciones_dep.FOTO and len(ops[clave].ayuda) > 80, clave


def test_solo_se_baja_desde_el_cementerio_y_no_desde_el_movil(robot):
    p = partida(robot)
    menus_movil.movil(p)
    assert not [texto(o) for o in robot.app.pila[-1].opciones if "cripta" in texto(o).lower()]
    al_juego(robot)
    l = _ir(robot, p, "cementerio", 10)
    assert [texto(o) for o in p.sis.criptas.opciones_lugar(l)] == ["Bajar a las criptas"]
    assert not p.sis.criptas.opciones_lugar(p.lugares["lonja"])


def test_la_bajada_corta_se_juega_de_oido_y_la_pieza_va_a_la_mochila_como_robada(robot, monkeypatch):
    p = partida(robot, dinero=500, criptas_salas="corta")
    _sitios(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, vigilante_pct=0)
    l = _ir(robot, p, "cementerio", 10)
    reloj = p.reloj
    e = _bajar(robot, p, l)
    assert e.acabado and p.j.dinero == 500 - 15
    pieza = p.sis.criptas.piezas()
    assert len(pieza) == 1 and pieza[0]["robado"] and pieza[0]["id"] in p.datos["sitios_cripta"][0]["piezas"]
    nombre = CATALOGO[pieza[0]["id"]]["nombre"]
    assert "Entre el polvo de un nicho encuentras " + nombre in robot.dicho()
    assert "Avanzas despacio" in robot.dicho() and p.reloj - reloj >= (2 + CR.AJ("despacio_horas")) * 60 - 1
    menus_lugar.lugar(p, l)
    elegir(robot, "Bajar a las criptas")
    elegir(robot, "La cripta de la capilla vieja")
    assert "Hoy ya has bajado a las criptas" in robot.dicho() and not isinstance(robot.app.pila[-1], Escena)


def test_el_derrumbe_hace_dano_y_sales_sin_nada(robot, monkeypatch):
    p = partida(robot, dinero=500, criptas_salas="corta")
    _sitios(monkeypatch, p, derrumbe_pct=100, hallazgo_pct=100, vigilante_pct=0)
    p.j.salud = 100.0
    _bajar(robot, p, _ir(robot, p, "cementerio", 10), como="Deprisa")
    assert p.j.salud <= 100 - CR.AJ("dano_min") and not p.sis.criptas.piezas()
    assert "Un tramo del techo cede" in robot.dicho()


def test_el_vigilante_te_pilla_es_expolio(robot, monkeypatch):
    p = partida(robot, dinero=500, criptas_salas="corta")
    _sitios(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, vigilante_pct=100)
    prestigio = p.j.ciudadania = 50.0
    _bajar(robot, p, _ir(robot, p, "cementerio", 10))
    assert not p.sis.criptas.piezas() and p.j.puntos_busqueda > 0 and p.j.ciudadania < prestigio
    assert "expolio de tumbas" in robot.dicho() and p.j.criptas.stats["pillado"] == 1


def test_vender_al_prestamista_puede_salir_caro(robot):
    p = partida(robot, dinero=0)
    _llevar(p, "lucerna_bronce")
    CR.AJ.n["venta_pillado_pct"] = 100
    empenos = next(l for l in p.lugares.values() if l.tipo == "empenos")
    ops = opciones_empenos(p, empenos, lambda: None)
    next(o for o in ops if texto(o).startswith("Vender una lucerna de bronce, robado")).accion()
    assert p.j.dinero > 0 and p.j.puntos_busqueda > 0 and "se va de la lengua" in robot.dicho()


def _llevar(p, ident):
    assert p.moc_meter(ident, robado=True)
    p.j.mochila[-1]["cripta"] = True
    return p.j.mochila[-1]


def _taller(p, *idents, **extra):
    """Piezas sacadas con permiso, que esperan en el taller del museo."""
    p.j.criptas.taller = [dict({"id": x, "robado": False, "cripta": True, "permiso": True}, **extra) for x in idents]
    return p.j.criptas.taller


# ------------------------------------------------------------------ las salas, las trampas y la compañía
def test_sala_por_sala_hasta_el_atajo_y_al_dia_siguiente_se_entra_por_el(robot, monkeypatch):
    p = partida(robot, dinero=500)
    _sitios(monkeypatch, p, vigilante_pct=0)
    _salas(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, trampa_pct=0)
    l = _ir(robot, p, "cementerio", 10)
    reloj = p.reloj
    e = _bajar(robot, p, l, como="Deprisa", decide=lambda m, t: next((x for x in t if x.startswith("Seguir adentro") or x.startswith("Salir por el atajo")), None))
    assert e.vistas == 2 and len(p.sis.criptas.piezas()) == 2 and e.salida_atajo
    assert p.reloj - reloj >= (2 + CR.AJ("sala_horas")) * 60 - 1
    assert p.j.criptas.atajos == ["capilla_osario"]
    assert "El sepulcro de los fundadores" in robot.dicho() and "Descubres un atajo: la trampilla de la sacristía" in robot.dicho()
    p.dia += 1
    e = _bajar(robot, p, _ir(robot, p, "cementerio", 10), como="Deprisa", cripta="La cripta de la capilla vieja, por el atajo")
    assert e.vistas == 1 and e.sala["id"] == "capilla_osario"


def test_se_sube_en_cuanto_se_quiere_y_como_mucho_dos_piezas(robot, monkeypatch):
    p = partida(robot, dinero=500)
    _sitios(monkeypatch, p, vigilante_pct=0)
    _salas(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, trampa_pct=0)
    e = _bajar(robot, p, _ir(robot, p, "cementerio", 10), cripta="El panteón")                      # la última opción: subir
    assert e.vistas == 1 and len(e.halladas) == 1
    p.dia += 1
    e = _bajar(robot, p, _ir(robot, p, "cementerio", 10), cripta="El panteón", decide=lambda m, t: next((x for x in t if x.startswith("Seguir adentro")), None))
    assert e.vistas == 2 and len(e.halladas) == 2 and "No puedes cargar con nada más" in robot.dicho()


def test_si_cede_el_techo_mas_adentro_se_pierde_lo_de_hoy(robot, monkeypatch):
    p = partida(robot, dinero=500)
    _sitios(monkeypatch, p, vigilante_pct=0)
    _salas(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, trampa_pct=0)
    p.datos["salas_cripta"][1]["derrumbe_pct"] = 100
    antes = _llevar(p, "lucerna_bronce")
    e = _bajar(robot, p, _ir(robot, p, "cementerio", 10), como="Deprisa", decide=lambda m, t: next((x for x in t if x.startswith("Seguir adentro")), None))
    assert e.derrumbe and p.sis.criptas.piezas() == [antes]                 # lo de otro día no estaba en juego


@pytest.mark.parametrize("trampa", ["viga", "losas"])
def test_la_trampa_se_oye_antes_y_se_evita_de_oido(robot, monkeypatch, trampa):
    p = partida(robot, dinero=5000)
    _sitios(monkeypatch, p, vigilante_pct=0)
    _salas(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=0, trampa_pct=100, trampas=[trampa])
    suena = []
    original = robot.app.son

    def son(nombre, **kw):
        suena.append((nombre, kw))
        return original(nombre, **kw)
    monkeypatch.setattr(robot.app, "son", son)
    lados = {-1: "Por la izquierda", 0: "Por el centro", 1: "Por la derecha"}
    escuchadas = []

    def de_oido(bien):
        """Elige solo por lo que ha sonado: la viga cruje por el lado malo; de las tres losas, la buena es la más aguda."""
        def decide(m, textos):
            if not any(t.startswith("Por la") for t in textos):
                return None
            if not escuchadas:
                escuchadas.append(len(suena))
                return "Escuchar otra vez"
            if trampa == "viga":
                pan = next(kw["pan"] for n, kw in reversed(suena) if n == "crujido_entibado" and kw.get("pan"))
                bueno = -1 if pan > 0 else 1
            else:
                golpes = [kw for n, kw in suena if kw.get("tono") in (0.7, 1.35)][-3:]
                assert len(golpes) == 3 and [k["pan"] for k in golpes] == [-0.8, 0.0, 0.8]
                bueno = next(x for x, k in zip((-1, 0, 1), golpes) if k["tono"] > 1)
            return lados[bueno if bien else (-bueno if trampa == "viga" else (0 if bueno else 1))]
        return decide
    for _ in range(4):                                     # el lado cambia: acertar no es suerte
        p.j.salud, escuchadas[:] = 100.0, []
        _bajar(robot, p, _ir(robot, p, "cementerio", 10), decide=de_oido(True))
        assert p.j.salud == 100.0 and escuchadas
        p.dia += 1
    assert p.j.criptas.stats["trampas_evitadas"] == 4
    escuchadas[:] = [0]
    _bajar(robot, p, _ir(robot, p, "cementerio", 10), decide=de_oido(False))
    assert p.j.salud < 100.0 and p.j.criptas.stats["trampas"] == 1


def test_las_trampas_en_dicho_se_dicen_y_en_no_no_hay(robot, monkeypatch):
    p = partida(robot, dinero=5000, criptas_trampas="dicho")
    c = p.sis.criptas
    assert c.dice_el_lado("") and not p.cfg["sonido_mono"]
    p.cfg["criptas_trampas"] = "oido"
    assert not c.dice_el_lado("") and c.dice_el_lado("perro")
    p.cfg["sonido_mono"] = True
    assert c.dice_el_lado("")                              # con el sonido en mono, el lado no se puede oír
    p.cfg["sonido_mono"] = False
    sala = dict(c.salas(c.sitios()[0])[0], trampa_pct=100)
    assert c.trampa_en(sala, random.Random(1))["id"] == "viga"
    p.cfg["criptas_trampas"] = "no"
    assert c.trampa_en(sala, random.Random(1)) is None


def test_con_tu_perro_dice_por_donde_se_pasa_y_siguiendolo_no_salta_ninguna(robot, monkeypatch):
    p = partida(robot, dinero=5000)
    _sitios(monkeypatch, p, vigilante_pct=0)
    _salas(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=0, trampa_pct=100)
    l = _ir(robot, p, "cementerio", 10)
    assert not p.sis.criptas.compania_posible()
    p.j.perro = "Trasto"
    menus_lugar.lugar(p, l)
    elegir(robot, "Bajar a las criptas")
    elegir(robot, "Con quién bajas: por tu cuenta")
    assert "Con quién bajas: con Trasto" in robot.dicho()
    al_juego(robot)

    def con_el_perro(m, textos):
        if any(t.startswith("Por la") for t in textos):
            return next(t for t in textos if m.titulo.split(" hacia ")[1].startswith({"Por la izquierda": "la izquierda", "Por el centro": "el centro", "Por la derecha": "la derecha"}.get(t, "?")))
        return next((x for x in textos if x.startswith("Seguir adentro")), None)
    for cripta in ("La cripta", "El panteón", "Las catacumbas"):
        _bajar(robot, p, _ir(robot, p, "cementerio", 10), decide=con_el_perro, cripta=cripta)
        p.dia += 1
    assert p.j.salud == 100.0 and p.j.criptas.stats["trampas_evitadas"] == 8 and "Trasto baja delante" in robot.dicho()
    p.j.perro_en_casa = True
    assert p.sis.criptas.quien_baja() == ("", "")          # en casa no puede venir


def test_con_uno_de_tu_banda_te_saca_del_derrumbe_con_lo_que_llevas(robot, monkeypatch):
    p = partida(robot, dinero=500)
    _sitios(monkeypatch, p, vigilante_pct=0)
    _salas(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, trampa_pct=0)
    p.datos["salas_cripta"][1]["derrumbe_pct"] = 100
    p.j.banda = 1
    p.j.banda_gente = [{"id": 7, "n": "Rita", "g": "m", "punteria": 50, "conduccion": 50, "nervios": 50, "lealtad": 80, "exp": 0, "baja": 0}]
    p.j.criptas.compania = "banda:7"
    e = _bajar(robot, p, _ir(robot, p, "cementerio", 10), como="Deprisa", decide=lambda m, t: next((x for x in t if x.startswith("Seguir adentro")), None))
    assert e.derrumbe and len(p.sis.criptas.piezas()) == 1 and "Rita tira de la cuerda" in robot.dicho()
    assert p.j.salud >= 100 - CR.AJ("dano_max") * CR.AJ("banda_dano") - 1
    p.j.banda_gente[0]["detenido"] = True
    assert p.sis.criptas.quien_baja() == ("", "")


def test_el_atajo_y_la_banda_bajan_a_la_mitad_que_te_pille_el_vigilante(robot):
    p = partida(robot)
    c = p.sis.criptas

    class Tirada:
        def random(self):
            return 0.30

        def choice(self, xs):
            return xs[0]

    class Fin:
        sitio, abierto, despacio, legal, vistas, azar = dict(c.sitios()[0], vigilante_pct=50), True, False, False, 1, Tirada()
        halladas = []

        def __init__(self, compania="", salida_atajo=False):
            self.compania, self.salida_atajo = compania, salida_atajo
    for extra, pillado in ((dict(), True), (dict(salida_atajo=True), False), (dict(compania="banda"), False), (dict(compania="perro"), True)):
        p.j.mochila = []
        _llevar(p, "cruz_hierro")
        c.al_subir(Fin(**extra))
        assert bool(c.piezas()) is not pillado, extra


def test_nunca_te_quedas_atrapado_ni_mueres_abajo(robot, monkeypatch):
    """Muchas bajadas eligiendo al azar, con trampas y derrumbes de sobra: todas acaban, y arriba."""
    p = partida(robot, dinero=100000)
    _salas(monkeypatch, p, derrumbe_pct=20, hallazgo_pct=50, trampa_pct=80)
    azar = random.Random(5)
    for k in range(25):
        p.j.salud = azar.choice((100.0, 20.0, 16.0))
        p.j.mochila = []
        p.reloj = 10 * 60.0
        e = p.sis.criptas.bajar(p.lugares["cementerio"], azar.choice(("capilla_vieja", "panteon_noble", "catacumbas")), azar=azar)
        _jugar(robot, decide=lambda m, t: azar.choice(t))
        assert e.acabado and p.j.salud >= 1 and e.vistas <= 4 and len(e.halladas) <= 2, k
        al_juego(robot)
        p.dia += 1
    p.j.salud = 10.0
    assert p.sis.criptas.bajar(p.lugares["cementerio"], "capilla_vieja") is None and "no aguantarías" in robot.dicho()


def test_con_escape_se_sale_desde_cualquier_menu(robot, monkeypatch):
    p = partida(robot, dinero=500)
    _sitios(monkeypatch, p, vigilante_pct=0)
    _salas(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, trampa_pct=100)
    e = p.sis.criptas.bajar(p.lugares["cementerio"], "capilla_vieja")
    for _ in range(100):
        if e.acabado:
            break
        robot.tecla(pygame.K_ESCAPE if isinstance(robot.app.pila[-1], Menu) else pygame.K_RETURN)
        robot.frames(2)
    assert e.acabado and e.vistas == 1 and not e.halladas and p.j.salud == 100.0


# ------------------------------------------------------------------ el permiso
def test_con_permiso_ni_vigilante_ni_expolio_y_va_al_taller_del_museo(robot, monkeypatch):
    p = partida(robot, dinero=500)
    _sitios(monkeypatch, p, vigilante_pct=100)
    _salas(monkeypatch, p, derrumbe_pct=0, hallazgo_pct=100, trampa_pct=0)
    _al_museo(robot, p)
    elegir(robot, "El taller de las criptas")
    elegir(robot, "Pedir un permiso de excavación: 120 euros, para 7 días")
    assert p.j.dinero == 380 and texto(robot.app.pila[-1].opciones[0]) == "Tu permiso de excavación: quedan 7 días, contando hoy"
    al_juego(robot)
    prestigio = p.j.ciudadania
    e = _bajar(robot, p, _ir(robot, p, "cementerio", 12))
    assert e.legal and not p.j.mochila and p.j.puntos_busqueda == 0 and p.j.ciudadania == prestigio
    assert len(p.j.criptas.taller) == 1 and not p.j.criptas.taller[0]["robado"] and "enseñas el permiso" in robot.dicho()


def test_el_permiso_caduca_y_avisa(robot):
    p = partida(robot, dinero=500)
    c = p.sis.criptas
    hoy = p.dia
    assert CM.pedir_permiso(c) and not CM.pedir_permiso(c)                # con uno en vigor no se paga otro
    assert p.j.dinero == 380 and p.j.criptas.permiso_hasta == hoy + 6
    p.dia = hoy + 6
    CM.al_dia(c, p.dia)
    assert c.permiso()
    p.dia = hoy + 7
    p.eventos.emitir("dia_nuevo", dia=p.dia)
    assert not c.permiso() and p.j.criptas.permiso_hasta == -1
    assert "ha caducado" in str(p.j.movil_vivo.__dict__) + robot.dicho()


def test_a_quien_han_pillado_no_le_dan_el_permiso_en_unos_dias(robot):
    p = partida(robot, dinero=500)
    c = p.sis.criptas
    c._expolio()
    assert "dentro de 5 días" in CM.pedir_permiso(c) and not c.permiso() and p.j.dinero == 500
    p.dia += 5
    assert CM.pedir_permiso(c) and c.permiso()
    p.cfg["criptas_permiso"] = False
    assert not c.permiso()


# ------------------------------------------------------------------ el taller y las colecciones
def _restaurar(robot, p, x, util, parar_en_agudo=True, pasadas=None):
    """Restaura una pieza en su menú, parando por lo que suena (o a las pasadas dichas)."""
    suena, hechas = [], [0]
    original = robot.app.son

    def son(nombre, **kw):
        if nombre == CM.AJ.lista("sonidos_frotar")[-1] or nombre == CM.AJ.lista("sonidos_frotar")[0]:
            suena.append(kw["tono"])
        return original(nombre, **kw)
    robot.app.son = son

    def decide(m, textos):
        if "Parar" not in textos:
            return util
        hechas[0] = len(suena)
        if pasadas is not None:
            return "Parar" if hechas[0] >= pasadas else "Otra pasada"
        return "Parar" if suena[-1] > suena[0] * 1.5 else "Otra pasada"
    try:
        CM.restaurar(p.sis.criptas, x, random.Random(3))
        _jugar(robot, decide=decide)
    finally:
        robot.app.son = original
    return hechas[0]


def test_restaurar_de_oido_y_cobrar_mas(robot):
    p = partida(robot, dinero=100)
    x, y, z = _taller(p, "lucerna_bronce", "lucerna_bronce", "cruz_hierro")
    n = _restaurar(robot, p, x, "El cepillo de cerdas")
    assert n >= 2 and x["resto"] == "bien" and p.j.dinero == 85, robot.dicho()[-600:]
    _restaurar(robot, p, z, "La esponja húmeda")                       # con lo que no es, se estropea
    assert z["resto"] == "mal" and p.j.dinero == 70
    _restaurar(robot, p, y, "El cepillo de cerdas", pasadas=1)         # parar antes de tiempo no la estropea
    assert "resto" not in y and "Paras demasiado pronto" in robot.dicho()
    _restaurar(robot, p, y, "El cepillo de cerdas", pasadas=99)        # y pasarse, sí
    assert y["resto"] == "mal"
    assert CM.recompensa(x) == 63 and CM.recompensa(y) == 17 and CM.recompensa({"id": "lucerna_bronce", "permiso": True}) == 42
    assert CM.recompensa({"id": "lucerna_bronce", "resto": "bien"}) == 0


def test_dejarla_como_esta_no_cuesta_nada(robot):
    p = partida(robot, dinero=100)
    x, = _taller(p, "lucerna_bronce")
    _restaurar(robot, p, x, "Dejarla como está")
    assert p.j.dinero == 100 and "resto" not in x


def test_por_encargo_cuesta_mas_y_no_falla(robot):
    p = partida(robot, dinero=100, criptas_restaurar="encargo")
    x, = _taller(p, "relicario_plata")
    _al_museo(robot, p)
    elegir(robot, "El taller de las criptas: una pieza por entregar")
    elegir(robot, "Un relicario de plata, con permiso, sin restaurar")
    elegir(robot, "Encargar que la restauren: 45 euros")
    assert x["resto"] == "bien" and p.j.dinero == 55 and "impecable" in robot.dicho()
    elegir(robot, "Entregarla al museo: 171 euros")
    assert p.j.dinero == 55 + 171 and not p.j.criptas.taller


def test_entregar_lo_de_sin_permiso_sube_el_prestigio_pero_no_da_dinero(robot):
    p = partida(robot, dinero=0)
    _llevar(p, "relicario_plata")
    _llevar(p, "cruz_hierro")
    prestigio, fama = p.j.ciudadania, p.mus_fama("mar")
    _al_museo(robot, p)
    elegir(robot, "El taller de las criptas: 2 piezas por entregar")
    elegir(robot, "Entregar todo lo hallado en las criptas")
    assert p.j.ciudadania > prestigio and p.mus_fama("mar") > fama and p.j.dinero == 0 and not p.sis.criptas.piezas()
    assert "Entregas al museo lo que sacaste de las criptas: un relicario de plata y una cruz de hierro forjado." in robot.dicho()


def test_completar_una_coleccion_da_su_premio_una_sola_vez_y_sale_en_la_audioguia(robot):
    p = partida(robot, dinero=0)
    c, museo = p.sis.criptas, p.lugares["museo"]
    joyas = ["broche_azabache", "anillo_sello", "relicario_plata"]
    CM.entregar(c, museo, list(_taller(p, *joyas[:2], resto="bien")))
    CM.entregar(c, museo, list(_taller(p, joyas[2])))                    # sin restaurar no entra en la vitrina
    assert not p.j.criptas.colecciones and not p.sis.criptas.vitrinas("mar_barcos")
    assert CM.coleccion_txt(c, CM.colecciones(p.datos)[1]) == "Las joyas del panteón: falta un relicario de plata"
    antes = p.j.dinero
    t = CM.entregar(c, museo, list(_taller(p, joyas[2], resto="bien")))
    assert "¡Colección completa: las joyas del panteón!" in t and p.j.dinero == antes + 171 + 500
    assert [x["nombre"] for x in p.mus_piezas("mar_barcos") if x["id"].startswith("h:cripta_")] == ["Las joyas del panteón"]
    antes = p.j.dinero
    t = CM.entregar(c, museo, list(_taller(p, *joyas, resto="bien")))
    assert "Colección" not in t and p.j.dinero == antes + sum(CM.recompensa({"id": x, "permiso": True, "resto": "bien"}) for x in joyas)


def test_una_coleccion_con_piezas_sin_permiso_no_da_dinero(robot):
    p = partida(robot, dinero=0)
    for x in ("broche_azabache", "anillo_sello", "relicario_plata"):
        _llevar(p, x)["resto"] = "bien"
    t = CM.entregar(p.sis.criptas, p.lugares["museo"], p.sis.criptas.por_entregar())
    assert p.j.criptas.colecciones == ["joyas_panteon"] and p.j.dinero == 0 and "Sin premio en dinero" in t


def test_se_guarda_y_una_partida_de_antes_tambien_vale(robot):
    p = partida(robot)
    st = p.j.criptas
    _taller(p, "cruz_hierro")
    st.atajos, st.permiso_hasta, st.vitrina = ["capilla_osario"], 9, {"lucerna_bronce": True}
    d = json.loads(json.dumps(st.a_dict()))
    otro = type(st)()
    otro.de_dict(d)
    assert otro.a_dict() == st.a_dict() and otro.taller[0]["permiso"]
    viejo = type(st)()
    viejo.de_dict({"cr_ultimo": 4, "cr_stats": {"bajadas": 2}})
    assert viejo.ultimo == 4 and viejo.taller == [] and viejo.permiso_hasta == -1


def test_con_suave_la_mitad_de_riesgo_y_con_no_desaparece(robot):
    p = partida(robot)
    assert p.sis.criptas.riesgo() == 1.0
    p.cfg["criptas"] = "suave"
    assert p.sis.criptas.riesgo() == 0.5
    p.cfg["criptas"] = "no"
    assert not p.sis.criptas.opciones_lugar(p.lugares["cementerio"]) and not p.sis.criptas.opciones_lugar(p.lugares["museo"])
