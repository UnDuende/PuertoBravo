"""1.8.4, issue 92: el arte de crear caos. Golpear y destrozar vehículos (a puñetazos, con armas cuerpo a cuerpo y a
tiros; cristales, alarma, humo, fuego y explosión; quien va dentro y el dueño que sale) y atacar a la gente de la calle
(huir, defenderse, pedir auxilio, quien se mete por medio, el herido que pide una ambulancia), con sus consecuencias: la
búsqueda, las denuncias, la aseguradora, la fama, la conciencia, los rencores y la detención. Todo con sus opciones."""
import pytest

from juego import caos, catalogo_sonidos, config, mundo as M, opciones_dep as dep
from juego.entidades import Jugador, Persona

from pruebas.test_171_tanda5 import _empezar
from pruebas.test_183_policia import datos_de_serie  # noqa: F401


@pytest.fixture
def ajustes_caos():
    """Las pruebas tocan los números del caos: al acabar, los de serie."""
    antes = dict(caos.AJ.n)
    yield caos.AJ.n
    caos.AJ.n.clear()
    caos.AJ.n.update(antes)


def _coche(p, ia="aparcado", dx=2.0, modelo="sedan"):
    x, y = p.mundo.punto_libre(p.pos()[0] + dx, p.pos()[1])
    v = p.crear_vehiculo(modelo, x, y, 0, ia)
    v.con_alarma = False
    if ia == "trafico":
        v.ocupado = True
    return v


def _persona(p, dx=1.5, tono=None, **attrs):
    q = Persona("civil", *p.mundo.punto_libre(p.pos()[0] + dx, p.pos()[1]))
    if tono is not None:
        q.tono = tono
    for k, v in attrs.items():
        setattr(q, k, v)
    p.personas.append(q)
    return q


def _testigo(p):
    """Alguien que lo ve todo desde cerca, pero que no se mete."""
    return _persona(p, dx=8.0, caos="mira")


def _arma(p, ident):
    p.j.armas.setdefault(ident, {"cargador": 30, "reserva": 90})
    p.j.arma = ident


def _golpes(p, n):
    for _ in range(n):
        p.j.t_ataque = 0.0
        p.atacar()


def _empezar_caos(robot, **op):
    p = _empezar(robot, invulnerable=True, **op)
    p.personas = []
    p.t_poblar = 1e9
    return p


# ====================================================================== opciones, datos, sonido y editor
def test_opciones_datos_sonido_y_editor():
    M.cargar_datos()
    assert config.POR_DEFECTO["caos_peatones"] is True and config.POR_DEFECTO["caos_vehiculos"] is True
    assert config.POR_DEFECTO["caos_reacciones"] == "variadas" and config.OPCIONES["caos_reacciones"] == ["variadas", "huyen", "valientes"]
    assert config.POR_DEFECTO["caos_consecuencias"] == "normal" and config.OPCIONES["caos_consecuencias"] == ["normal", "suave", "dura"]
    for k in ("caos_peatones", "caos_vehiculos", "caos_reacciones", "caos_consecuencias"):
        assert k in dep.FOTO
    assert caos.AJ("leve_euros") == 400 and len(caos.AJ.lista("frases_conciencia")) >= 3     # de caos.json
    from juego import crimen_memoria as CM, periodico as PE
    assert "vandalismo" in CM.SUCESOS and "coche_quemado" in CM.SUCESOS
    assert any(t["id"] == "coches_quemados" for t in PE.TITULARES) and any(t["id"] == "coches_destrozados" for t in PE.TITULARES)
    assert '("humo_motor", ' in open(catalogo_sonidos.__file__, encoding="utf-8").read()
    from juego import sintesis
    S = {}
    sintesis._sonidos_caos(S)
    assert len(S["humo_motor"]) > 0
    from editor.esquema import ESQUEMAS, SECCIONES
    assert any(s[0] == "caos" for s in SECCIONES)
    claves = {c["k"] for c in ESQUEMAS["ajuste_caos"]["campos"]}
    assert set(caos.AJ._n) <= claves and set(caos.AJ._l) <= claves


def test_la_huella_del_servidor_no_cambia():
    from juego import enlinea
    assert enlinea.huella_datos(M.cargar_datos(traducir=False)) == "1d0b33876ae40ff3"
    M.cargar_datos()


def test_las_opciones_estan_en_combate_y_dificultad(robot):
    from juego import menus_juego
    menus_juego.opciones(robot.app)
    reg = robot.app.pila[-1].registro
    claves = {getattr(o, "clave", None) for titulo, ops in reg.secciones if titulo.startswith("Combate y dificultad") for o in ops}
    assert {"caos_peatones", "caos_vehiculos", "caos_reacciones", "caos_consecuencias"} <= claves


# ====================================================================== destrozar vehículos
def test_a_punetazos_un_coche_aparcado_se_abolla_y_duele_la_mano(robot, ajustes_caos):
    p = _empezar_caos(robot)
    ajustes_caos.update({"dueno_prob": 0, "dueno_alarma_prob": 0, "mano_prob": 100})
    _arma(p, "punos")
    v = _coche(p)
    antes = v.salud
    _golpes(p, 3)
    assert v.salud < antes and getattr(v, "caos", False)
    assert p.j.stats.get("coches_destrozados") == 1
    assert "nudillos" in robot.dicho() or "muñeca" in robot.dicho()


def test_con_un_bate_echa_humo_arde_y_explota_y_cuenta_en_el_periodico(robot, ajustes_caos):
    p = _empezar_caos(robot)
    ajustes_caos.update({"dueno_prob": 0, "dueno_alarma_prob": 0})
    _arma(p, "bate")
    v = _coche(p)
    _testigo(p)
    for _ in range(60):
        if v.ardiendo >= 0 or v.muerto:
            break
        _golpes(p, 1)
        if getattr(v, "caos_humo", None) is not None:
            assert "humo" in robot.dicho()
    assert v.ardiendo >= 0
    assert p.j.puntos_busqueda > 0                               # alguien lo ha visto: daños y destrozos graves
    p.explotar(v)
    assert p.j.stats.get("coches_quemados") == 1


def test_sin_la_opcion_no_se_destrozan_ni_se_fijan_los_aparcados(robot, ajustes_caos):
    p = _empezar_caos(robot, caos_vehiculos=False)
    _arma(p, "bate")
    v = _coche(p)
    _golpes(p, 3)
    assert v.salud == v.salud_max
    assert v not in p._objetivos(True)
    p.cfg["caos_vehiculos"] = True
    assert v in p._objetivos(True)                                # Mayúsculas Q (fijar a cualquiera) lo encuentra


def test_a_tiros_se_destroza_el_coche_que_se_fija(robot, ajustes_caos):
    p = _empezar_caos(robot)
    ajustes_caos.update({"dueno_prob": 0, "dueno_alarma_prob": 0})
    _arma(p, "pistola")
    v = _coche(p, dx=10)
    p.objetivo = v
    for _ in range(10):
        _golpes(p, 1)
    assert v.salud < v.salud_max and getattr(v, "caos", False)


def test_quien_conduce_reacciona_a_su_manera(robot, ajustes_caos):
    p = _empezar_caos(robot)
    _arma(p, "bate")
    for reaccion, mira in (("conductor_ataca", "ataca"), ("conductor_baja", "huye"), ("conductor_llama", "llama"), ("conductor_huye", "coche")):
        for k in ("conductor_huye", "conductor_baja", "conductor_ataca", "conductor_llama"):
            ajustes_caos[k] = 100 if k == reaccion else 0
        p.personas = []
        v = _coche(p, ia="trafico")
        _golpes(p, 1)
        if mira == "ataca":
            assert any(q.hostil and q.tipo == "civil" for q in p.personas) and v.ia is None and not v.ocupado
        elif mira == "huye":
            assert any(q.estado == "huye" for q in p.personas) and v.ia is None
        elif mira == "llama":
            assert not p.personas and v.ocupado and any(e["tipo"] == "denuncia" for e in caos._rt(p)["pendientes"])
            assert caos.estado(p)["deuda"] > 0                    # te ha visto: la aseguradora sabrá a quién reclamar
        else:
            assert v.ia == "trafico" and v.vel >= caos.AJ("huye_vel")
        p.quitar_vehiculo(v)


def test_el_coche_que_explota_con_alguien_dentro_es_un_homicidio(robot, ajustes_caos):
    p = _empezar_caos(robot)
    for k in ("conductor_huye", "conductor_baja", "conductor_ataca"):
        ajustes_caos[k] = 0
    ajustes_caos["conductor_llama"] = 100
    _arma(p, "bate")
    _testigo(p)
    v = _coche(p, ia="trafico")
    _golpes(p, 1)
    antes = p.j.puntos_busqueda
    p.explotar(v)
    assert p.j.stats.get("caos_ocupantes") == 1 and p.j.puntos_busqueda > antes
    assert "dentro" in robot.dicho().lower()


def test_el_dueno_o_la_duena_sale_y_te_encara_o_llama(robot, ajustes_caos):
    p = _empezar_caos(robot)
    ajustes_caos.update({"dueno_prob": 100, "dueno_min": 0, "dueno_max": 0, "dueno_encara": 100, "dueno_llama": 0, "dueno_graba": 0, "rencor_prob": 100})
    _arma(p, "bate")
    v = _coche(p)
    _golpes(p, 1)
    caos.actualizar(p, 0.1)
    duenos = [q for q in p.personas if q.tipo == "civil" and q.hostil]
    assert duenos and ("dueño" in robot.dicho() or "dueña" in robot.dicho())
    c = caos.estado(p)
    assert c["deuda"] > 0 and c["rencores"]
    ajustes_caos.update({"dueno_encara": 0, "dueno_llama": 100})
    p.personas = []
    v2 = _coche(p, dx=-2)
    p.j.t_ataque = 0
    caos.golpear(p, v2, p.armas_d["bate"], False)
    caos.actualizar(p, 0.1)
    assert any(e["tipo"] == "denuncia" for e in caos._rt(p)["pendientes"])
    assert v.salud < v.salud_max


# ====================================================================== atacar a la gente
def _solo(ajustes, que):
    for k in ("peaton_huye", "peaton_defiende", "peaton_auxilio"):
        ajustes[k] = 100 if k == "peaton_" + que else 0
    ajustes["intervenir_prob"] = 0
    ajustes["graban_prob"] = 0


def test_quien_atacas_se_defiende_y_al_no_poder_mas_huye(robot, ajustes_caos):
    p = _empezar_caos(robot)
    _arma(p, "punos")
    _solo(ajustes_caos, "defiende")
    q = _persona(p)
    from juego.charla import ficha
    ficha(q)["edad"] = 30
    p.danar_persona(q, 5)
    assert q.hostil and q.caos == "defiende" and q.estado == "ataca" and q.tipo == "civil"
    assert q in p._objetivos(False)
    p.danar_persona(q, 30)                                       # le queda poco: se rinde
    assert not q.hostil and q.estado == "huye"
    p.danar_persona(q, 999)
    assert q.muerto and p.j.puntos_busqueda >= 0                 # tumbarle sigue siendo un homicidio (combate.py)


def test_la_gente_mayor_y_quien_ve_un_arma_de_fuego_no_se_pelea(robot, ajustes_caos):
    p = _empezar_caos(robot)
    _solo(ajustes_caos, "defiende")
    ajustes_caos["peaton_huye"] = 1
    from juego.charla import ficha
    q = _persona(p)
    ficha(q)["edad"] = 80
    p.danar_persona(q, 5)
    assert not q.hostil and q.caos == "huye"
    ajustes_caos["con_arma_valor"] = 0
    _arma(p, "pistola")
    q2 = _persona(p, dx=-1.5)
    ficha(q2)["edad"] = 30
    p.danar_persona(q2, 5)
    assert not q2.hostil


def test_pide_auxilio_y_el_herido_pide_una_ambulancia(robot, ajustes_caos):
    p = _empezar_caos(robot)
    p.cfg["ambulancias"] = True
    _solo(ajustes_caos, "auxilio")
    ajustes_caos.update({"herido_prob": 100, "herido_pct": 90})
    q = _persona(p)
    p.danar_persona(q, 5)
    assert q.caos == "auxilio" and ("Socorro" in robot.dicho() or "Ayuda" in robot.dicho())
    p.danar_persona(q, 10)
    assert getattr(q, "caos_suelo", False) and q.estado == "quieto" and "ambulancia" in robot.dicho()


def test_otro_peaton_se_mete_por_medio(robot, ajustes_caos):
    p = _empezar_caos(robot)
    _solo(ajustes_caos, "huye")
    ajustes_caos["intervenir_prob"] = 100
    victima = _persona(p, tono=1.3)                              # una mujer
    otro = _persona(p, dx=4)
    p.danar_persona(victima, 5)
    assert otro.hostil and otro.caos == "defiende"
    assert "defender" in robot.dicho() or "Déjala" in robot.dicho()
    assert caos._huecos("¡Déjal{lo} en paz!", "h", lo="a") == "¡Déjala en paz!"      # la o de quien atacas, no la de quien interviene


def test_con_todos_huyen_nadie_planta_cara(robot, ajustes_caos):
    p = _empezar_caos(robot, caos_reacciones="huyen")
    _solo(ajustes_caos, "defiende")
    q = _persona(p)
    p.danar_persona(q, 5)
    assert not q.hostil and q.estado == "huye"


def test_sin_poder_atacar_a_la_gente_no_se_la_fija_ni_se_la_golpea(robot, ajustes_caos):
    p = _empezar_caos(robot, caos_peatones=False)
    _arma(p, "punos")
    q = _persona(p)
    assert q not in p._objetivos(True)
    _golpes(p, 2)
    assert q.salud == 50
    p.cfg["caos_peatones"] = True
    assert q in p._objetivos(True)


def test_la_victima_que_nadie_vio_denuncia_al_rato(robot, ajustes_caos):
    p = _empezar_caos(robot)
    _solo(ajustes_caos, "huye")
    ajustes_caos["denuncia_victima_prob"] = 100
    q = _persona(p)
    p.danar_persona(q, 5)
    pend = [e for e in caos._rt(p)["pendientes"] if e["tipo"] == "denuncia"]
    assert pend
    antes = p.j.puntos_busqueda
    for e in pend:
        e["t"] = p.t - 1
    caos.actualizar(p, 0.1)
    assert p.j.puntos_busqueda > antes and ("denunciado" in robot.dicho() or "descripción" in robot.dicho())


# ====================================================================== consecuencias
def test_la_dureza_cambia_lo_que_cuesta(robot, ajustes_caos):
    p = _empezar_caos(robot)
    _solo(ajustes_caos, "huye")
    ajustes_caos["denuncia_victima_prob"] = 0
    fama = []
    for dureza in ("suave", "dura"):
        p.cfg["caos_consecuencias"] = dureza
        p.j.reputacion = 0.0
        p.danar_persona(_persona(p), 5)
        fama.append(p.j.reputacion)
    assert fama[0] < fama[1]
    assert caos.factor(p) == caos.AJ("dura")


def test_la_aseguradora_te_reclama_y_se_cobra_al_detenerte(robot, ajustes_caos):
    p = _empezar_caos(robot)
    c = caos.estado(p)
    c["deuda"] = 500
    c["reclamado"].append({"dia": p.dia - 1, "euros": 500, "quien": "Marta"})
    caos.dia(p)
    assert "500" in robot.dicho()
    p.j.dinero = 2000
    n, texto = caos.al_detener(p)
    assert n == 500 and p.j.dinero == 1500 and "500" in texto and caos.estado(p)["deuda"] == 0


def test_quien_te_la_tiene_jurada_se_cruza_contigo(robot, ajustes_caos):
    p = _empezar_caos(robot)
    ajustes_caos.update({"rencor_encuentro_prob": 100, "rencor_encara": 100})
    x, y = p.pos()
    caos.estado(p)["rencores"].append({"n": "Lucía Pardo", "g": "m", "que": "coche", "barrio": caos._barrio_id(p, x, y), "mapa": p.mundo.id, "dia": p.dia - 1})
    caos._rt(p)["t_rencor"] = 0
    caos.actualizar(p, 0.1)
    assert any(q.hostil and q.ficha["nombre"] == "Lucía" for q in p.personas)
    assert "reconoce" in robot.dicho() and not caos.estado(p)["rencores"]


def test_conductores_y_victimas_de_los_dos_sexos():
    M.cargar_datos()
    for g, quien, no in (("h", "el conductor", "la conductora"), ("m", "la conductora", "el conductor")):
        for _ in range(6):
            t = caos._frase("frases_conductor_ataca", g).lower()
            assert quien in t and no not in t
    assert caos._huecos("Se baja hech{o} una furia", "m") == "Se baja hecha una furia"
    assert caos._huecos("Se baja hech{o} una furia", "h") == "Se baja hecho una furia"


# ====================================================================== en línea y partidas viejas
def test_en_un_servidor_solo_sin_conexion(robot, ajustes_caos):
    p = _empezar_caos(robot)
    _arma(p, "bate")
    v = _coche(p)
    p.en_servidor = True
    try:
        assert not caos.golpe_a_mano(p, p.armas_d["bate"], *p.pos())
        assert "versión anterior" in robot.dicho()                # dice por qué: este servidor no sabe arbitrar los destrozos
        q = _persona(p)
        assert not caos.peaton_herido(p, q, 5)
        assert not caos.fijable(p, v, *p.pos())
    finally:
        p.en_servidor = False


def test_una_partida_vieja_carga_y_el_caos_se_guarda():
    j = Jugador()
    d = j.a_dict()
    d.pop("caos", None)                                          # una partida de la 1.8.3
    j2 = Jugador()
    j2.de_dict(d)
    assert j2.caos == {}
    j2.caos = {"deuda": 300, "reclamado": [], "rencores": []}
    j3 = Jugador()
    j3.de_dict(j2.a_dict())
    assert j3.caos["deuda"] == 300
