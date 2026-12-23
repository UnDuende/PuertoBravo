"""Lo que te piden y espera respuesta: «Por contestar» en el móvil (por_contestar.py) y los tres niveles de los avisos
(avisar.py), cada uno con su sonido y su vibración."""
import pygame
import pytest

from ayudas import elegir, partida, texto
from ayudas.menus import cambiar_opcion
from juego import avisar, config, encuentros, inquilinos_trato as IT, menus_juego, mundo
from juego.menus import Menu, Opcion


@pytest.fixture
def p(robot):
    p = partida(robot, dinero=5000)
    p.cfg["vida_sentimental"] = True
    p.reloj = 12 * 60.0
    p.dia = 40
    return p


def _pareja(p):
    pers = p.persona_social("lucia")
    r = p.relacion(pers["id"])
    r.update(estado="pareja", afinidad=70, ultimo=p.dia)
    p.j.pareja = pers["id"]
    return pers


def _textos(p):
    return [x.texto for x in p.sis.por_contestar.pendientes()]


def _abrir(robot, modo="lista"):
    robot.p.cfg["movil_categorias"] = modo
    menus_juego.movil(robot.p)
    return elegir(robot, "Por contestar")


def _apuntar_vibracion(p, monkeypatch):
    dado = []
    monkeypatch.setattr(p.app, "vibrar", lambda *a: dado.append(a))
    return dado


def _apuntar_sonidos(p, monkeypatch):
    oido, sonar = [], p.mez.sonar
    monkeypatch.setattr(p.mez, "sonar", lambda nombre, *a, **kw: (oido.append((nombre, kw.get("vol"))), sonar(nombre, *a, **kw))[1])
    return oido


# ---------------------------------------------------------------- lo que antes no se podía contestar
def _en_fiesta(p):
    f = next(f for f in __import__("juego.fiestas", fromlist=["x"]).FIESTAS if f["mapa"] == p.mundo.id and p.fi_lugar(f) is not None)
    p.fi_ahora = lambda solo_aqui=True: [f]
    return f


@pytest.mark.parametrize("modo", ["lista", "categorias"])
def test_la_fiesta_con_tu_pareja_se_acepta_y_se_apunta(robot, p, modo):
    pers, f = _pareja(p), _en_fiesta(p)
    p.sis.reglas._al_evento("empieza_fiesta", {}, azar=type("A", (), {"random": lambda s: 0.0})())
    assert "¿Vamos a la fiesta?" in robot.dicho()
    _abrir(robot, modo)
    elegir(robot, pers["nombre"] + " quiere ir contigo a la fiesta")
    elegir(robot, "Quedar allí")
    q = encuentros.quedadas(p)[-1]
    assert q["con"] == pers["id"] and q["lugar"] == p.fi_lugar(f).id
    assert p.gps and "Te lo marco en el GPS" in robot.dicho()
    assert not _textos(p)


def test_decir_que_no_a_la_fiesta_no_os_separa(robot, p):
    pers = _pareja(p)
    _en_fiesta(p)
    assert p.sis.por_contestar.pedir_fiesta()
    antes = p.relacion(pers["id"])["afinidad"]
    _abrir(robot)
    elegir(robot, pers["nombre"])
    elegir(robot, "Decirle que hoy no")
    assert p.relacion(pers["id"])["afinidad"] == antes and not encuentros.quedadas(p) and not _textos(p)


def _inquilino(p):
    casa = p.lug("piso_centro")
    if casa.id not in p.j.propiedades:
        p.j.propiedades.append(casa.id)
    p.alquilar_casa(casa)
    f = IT.ficha(p, casa.id)
    f["confianza"], f["invita"] = 60.0, p.dia + 1
    return casa, f


def test_el_cumpleanos_de_quien_te_alquila_se_acepta_y_el_dia_se_va(robot, p):
    casa, f = _inquilino(p)
    _abrir(robot)
    elegir(robot, f["nombre"] + " te invita mañana")
    elegir(robot, "Decirle que irás")
    assert f["cumple_si"] == f["invita"] and not _textos(p)
    p.dia += 1
    assert any("Hoy es el cumpleaños de " + f["nombre"] in t for t in _textos(p))
    robot.app.cerrar(robot.app.pila[-1])
    elegir(robot, "Por contestar", refrescar=True)
    elegir(robot, "Hoy es el cumpleaños")
    elegir(robot, "Ir: marcar")
    assert robot.app.pila[-1] is p and p._lugar_del_gps().id == casa.id


def test_rechazar_el_cumpleanos_cuesta_menos_que_faltar(robot, p):
    casa, f = _inquilino(p)
    x, = p.sis.por_contestar.pendientes()
    p.sis.por_contestar.abrir(x)
    elegir(robot, "Decirle que no puedes")
    assert 60.0 - IT.AJ("cumple_falta_conf") < f["confianza"] < 60.0
    p.dia += 2
    IT.dia(p)
    assert "No fuiste al cumpleaños" not in robot.dicho()


def test_lo_que_pide_quien_vive_contigo_se_puede_rechazar(robot, p):
    pers = _pareja(p)
    p.j.convive, p.j.convive_casa = pers["id"], "piso_centro"
    p.j.propiedades.append("piso_centro")
    p.j.peticion_pareja = {"que": "plan", "dia": p.dia, "hasta": p.dia + 2, "muebles": 0}
    antes = p.relacion(pers["id"])["afinidad"]
    _abrir(robot)
    elegir(robot, pers["nombre"] + " te ha pedido")
    elegir(robot, "Decirle que ahora")
    assert p.j.peticion_pareja is None and antes - 5 < p.relacion(pers["id"])["afinidad"] <= antes
    p.j.peticion_pareja = {"que": "dinero", "dia": p.dia, "hasta": p.dia + 2, "muebles": 0}
    x = next(x for x in p.sis.por_contestar.pendientes() if x.clave.startswith("pareja:"))
    dinero = p.j.dinero
    p.sis.por_contestar.abrir(x)
    elegir(robot, "Darle")
    assert p.j.dinero < dinero and p.j.peticion_pareja is None


def test_felicitar_por_telefono_o_dejarlo(robot, p):
    p.j.conocidos.append({"nombre": "Ramona", "oficio": "panadera", "genero": "m", "amistad": 40})
    clave = next(k for k, n, *_ in p.vs_gente() if n == "Ramona")
    p.vs_cumple_en = lambda k: 0 if k == clave else 9
    x, = p.sis.por_contestar.pendientes()
    p.sis.por_contestar.abrir(x)
    elegir(robot, "Dejarlo estar")
    assert not _textos(p)
    p.j.contestado.hecho.clear()
    p.sis.por_contestar.abrir(x)
    elegir(robot, "Llamar para felicitarle")
    assert p.vs_ficha(clave)["fel"] == p.dia and not _textos(p)


# ---------------------------------------------------------------- las notificaciones que fallaban
def test_intro_en_lo_que_pide_tu_estilo_lo_abre(robot, p):
    """Antes daba un error: abrir_peticion no admitía el aviso de «ya está resuelto» que le manda el móvil."""
    s = p.sis.estilos
    s._pendiente({"tipo": "amano", "euros": 100, "concurso": "Obras"}, "Te llaman para amañar un concurso.")
    p.sis.movil.menu_notificaciones()
    elegir(robot, "Espera tu respuesta")
    assert robot.app.pila[-1].titulo == "Un concurso con padrino"
    elegir(robot, "Colgar")
    assert not p.sis.movil.pendientes()


def test_abrir_el_favor_del_casino_no_lo_da_por_resuelto(robot, p):
    """Antes, con solo abrirlo, la notificación decía «Ya no espera respuesta» y no se volvía a encontrar."""
    p.j.tratos_hampa.casino = {"n": "Don Julián", "g": "h", "favores": 1, "favor": {"trabajo": "llevar un paquete", "hasta": p.dia + 3}}
    p.sis.movil.peticion("Don Julián te pide un favor.", p.sis.tratos_hampa.nombre, "favor")
    p.sis.movil.menu_notificaciones()
    elegir(robot, "Espera tu respuesta")
    assert any(texto(o) == "Negarte" for o in robot.app.pila[-1].opciones)
    robot.tecla(pygame.K_ESCAPE)
    assert len(p.sis.movil.pendientes()) == 1 and len(_textos(p)) == 1


# ---------------------------------------------------------------- decir dónde se contesta
def test_se_dice_una_vez_donde_se_contesta(robot, p):
    robot.frames(120)
    _inquilino(p)
    n = len(p.voz.registro)
    robot.frames(300)
    assert " ".join(p.voz.registro[n:]).count("Contéstalo en el móvil, en Por contestar.") == 1
    p.cfg["avisos_donde"] = False
    IT.ficha(p, "piso_centro")["invita"] = p.dia
    n = len(p.voz.registro)
    robot.frames(300)
    assert "Contéstalo" not in " ".join(p.voz.registro[n:])


def test_sin_nada_que_contestar_no_ocupa_sitio_en_el_movil(p):
    assert not p.sis.por_contestar.opciones_movil(Opcion, lambda: None)


# ---------------------------------------------------------------- los niveles
@pytest.mark.parametrize("nivel, primero", [("urgente", "fp_aviso"), ("contestar", "agenda_aviso"), ("normal", "movil")])
def test_cada_nivel_suena_y_vibra_a_su_manera(robot, p, monkeypatch, nivel, primero):
    monkeypatch.setattr(p.mez, "sonidos", {k: v for k, v in p.mez.sonidos.items() if k not in ("aviso_urgente", "aviso_contestar")})
    oido, vibra = _apuntar_sonidos(p, monkeypatch), _apuntar_vibracion(p, monkeypatch)
    p.sis.avisador.avisar("Una cosa.", nivel)
    assert oido[0][0] == primero                             # sin el sonido propio en el pack, uno parecido
    assert bool(vibra) == (nivel != "normal")
    robot.frames(30)
    assert p.j.movil_vivo.notifs[-1].get("nivel", "normal") == nivel


@pytest.mark.parametrize("modo, suena, vibra", [("todo", True, True), ("sonido", True, False), ("vibracion", False, True), ("no", False, False)])
def test_la_opcion_de_los_avisos(p, monkeypatch, modo, suena, vibra):
    p.cfg["avisos_importantes"] = modo
    oido, dado = _apuntar_sonidos(p, monkeypatch), _apuntar_vibracion(p, monkeypatch)
    p.sis.avisador.avisar("Una cosa.", "urgente")
    assert (oido[0][0] != "movil", bool(dado)) == (suena, vibra)


def test_no_molestar_calla_y_lo_urgente_solo_suena_si_se_quiere(p, monkeypatch):
    p.j.movil_vivo.modo = "no_molestar"
    oido, dado = _apuntar_sonidos(p, monkeypatch), _apuntar_vibracion(p, monkeypatch)
    p.sis.avisador.avisar("Una cosa.", "urgente")
    assert oido[0][1] == 0.0 and not dado
    p.cfg["urgentes_siempre"] = True
    p.sis.avisador.avisar("Una cosa.", "urgente")
    assert oido[1][1] > 0 and dado
    p.sis.avisador.avisar("Otra.", "contestar")
    assert oido[2][1] == 0.0 and len(dado) == 1


def test_los_avisos_de_siempre_tienen_su_nivel(robot, p, monkeypatch):
    """Los que hacen sonar el móvil a mano se clasifican por quien avisa (clases_aviso), sin tocar cada uno."""
    monkeypatch.setitem(avisar._CLASES, "avisos", {"nochevieja.f_prueba": "urgente"})
    dado = _apuntar_vibracion(p, monkeypatch)
    espacio = {"__name__": "juego.nochevieja", "p": p}
    exec("def f_prueba():\n    p.son('movil', cat='interfaz')\n    p.decir('Pasa algo grave.')\ndef otra():\n    p.son('movil', cat='interfaz')", espacio)
    espacio["otra"]()
    assert not dado
    espacio["f_prueba"]()
    assert len(dado) == 1
    robot.frames(30)
    menus_juego.movil(p)
    elegir(robot, "Avisos urgentes: 1 sin leer")
    elegir(robot, "", contiene=True)
    assert not p.sis.movil.urgentes() and "Pasa algo grave" in robot.dicho()


def test_un_sonido_que_ya_es_suyo_no_se_cambia(p, monkeypatch):
    oido, dado = _apuntar_sonidos(p, monkeypatch), _apuntar_vibracion(p, monkeypatch)
    p.son("fp_secuestro", cat="interfaz")
    assert oido[0][0] == "fp_secuestro" and dado


def test_los_avisos_clasificados_existen():
    """Cada «módulo.función» de clases_aviso está en el juego: si se le cambia el nombre, dejaría de ser urgente sin avisar."""
    import importlib
    import inspect
    clases = mundo.cargar_datos(con_mods=False)["clases_aviso"]
    assert {c["id"] for c in clases} == {"urgente", "contestar"}
    for a in [a for c in clases for a in c["avisos"]]:
        modulo, funcion = a.split(".")
        assert "def " + funcion + "(" in inspect.getsource(importlib.import_module("juego." + modulo)), a


def test_los_tonos_se_eligen_en_los_ajustes_del_movil(robot, p):
    p.sis.movil.menu_ajustes()
    antes = p.sis.avisador.tono("urgente")
    elegir(robot, "Sonido de lo urgente")
    assert p.sis.avisador.tono("urgente") != antes == avisar.TONOS["urgente"][0][0] or antes == "fp_aviso"
    assert p.j.a_dict()["pc_tonos"]


def test_las_opciones_estan_en_su_seccion(robot):
    robot.nueva_partida()
    for clave in ("avisos_importantes", "urgentes_siempre", "avisos_donde"):
        c = cambiar_opcion(robot, clave)
        assert c.antes == config.POR_DEFECTO[clave] != c.despues and c.seccion == "El móvil y el portátil"
        robot.app.cfg[clave] = config.POR_DEFECTO[clave]
    assert isinstance(robot.app.pila[-1], Menu) or robot.app.pila[-1] is robot.p
