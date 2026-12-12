"""La vida cívica (propuesta de un jugador): los rescates graves que se juegan de oído (emergencias.py), los juicios orales
como defensa, fiscal o juez, con las revisiones de presos inocentes (juicios_orales.py), y el informante del periódico
(informante.py). Jugado como una persona: llegar al sitio, Intro, elegir en los menús y, dentro del rescate, las flechas y
el Espacio. Con sus opciones apagadas, el juego de siempre."""
import json
import os

import pygame

from juego import config, emergencias as EM, informante as IN, juicios_orales as JO, opciones_dep, rutas
from juego.emergencias import EscenaRescate
from juego.entidades import Jugador
from juego.i18n import tr
from juego.menus import Menu
from ayudas import partida, elegir, texto, al_juego
from ayudas.menus import opciones_del_menu, secciones_del_menu

OPCIONES = ("rescates_graves", "rescates_reconocen", "juicios_orales", "juicios_revision", "informante_prensa", "informante_calle")


def _p(robot, **kw):
    p = partida(robot, dinero=1000, **kw)
    p.j.salud = p.j.salud_max
    return p


def _ir(p, lugar):
    l = p.lugares[lugar]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    x, y, _ = p.mundo.plaza_junto_a(l)
    p.j.x, p.j.y = x, y
    return l


def _entrar(robot, p, lugar):
    """Llega al sitio y pulsa Intro, como quien juega. Devuelve el menú que se abre."""
    al_juego(robot)
    _ir(p, lugar)
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    robot.saltar_dialogos()
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()[-300:]
    return m


def _textos(m):
    m.refrescar(False)
    return [texto(o) for o in m.opciones]


def _sonidos(p):
    oidos = []
    for quien in (p, p.app):
        def envolver(antes):
            def son(n, *a, **kw):
                oidos.append((n, kw.get("pan", 0.0), kw.get("vol", 1.0)))
                return antes(n, *a, **kw)
            return son
        quien.son = envolver(quien.son)
    return oidos


def _ir_a(robot, e, lado, fondo):
    """Dentro del rescate: flechas hasta esa casilla."""
    while e.fondo < fondo:
        robot.tecla(pygame.K_UP)
    while e.fondo > fondo:
        robot.tecla(pygame.K_DOWN)
    while e.lado < lado:
        robot.tecla(pygame.K_RIGHT)
    while e.lado > lado:
        robot.tecla(pygame.K_LEFT)


def _esperar(robot, e, segundos):
    robot.frames(int(segundos / 0.25) + 1, dt=0.25)


def _escena(robot):
    e = robot.app.pila[-1]
    assert isinstance(e, EscenaRescate), robot.dicho()[-300:]
    return e


def _rescate(robot, p, esc_id, **kw):
    esc = next(x for x in EM.lista(p, "emergencias") if x["id"] == esc_id)
    al_juego(robot)
    p.sis.emergencias.empezar(esc, **kw)
    return _escena(robot)


# ====================================================================== opciones y datos
def test_cada_opcion_con_su_ayuda_en_vida_y_en_la_foto(robot):
    assert config.POR_DEFECTO["rescates_graves"] == "normal" and config.OPCIONES["rescates_graves"] == ["normal", "facil", "dificil", "no"]
    assert config.POR_DEFECTO["juicios_orales"] == "normal" and config.OPCIONES["informante_prensa"] == ["si", "represalias", "no"]
    assert all(config.POR_DEFECTO[k] is True for k in ("rescates_reconocen", "juicios_revision", "informante_calle"))
    robot.nueva_partida()
    ops = opciones_del_menu(robot)
    secciones = secciones_del_menu(robot)
    for k in OPCIONES:
        assert k in opciones_dep.FOTO, k
        assert ops[k].ayuda and len(ops[k].ayuda) > 80, k
        seccion = next(t for t, claves in secciones if k in claves)
        assert seccion.startswith(tr("Vida, reputación y consecuencias")), (k, seccion)


def test_los_datos_traen_todo_y_los_sonidos_existen():
    with open(os.path.join(rutas.DATOS, "vida_civica.json"), encoding="utf-8") as f:
        d = json.load(f)
    for seccion, aj in (("ajuste_emergencias", EM.AJ), ("ajuste_juicios_orales", JO.AJ), ("ajuste_informante", IN.AJ)):
        assert set(d[seccion][0]) == set(aj._n) | set(aj._l) | {"id"}, seccion
    sonidos = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(rutas.DATOS, "..", "sonidos", "por_defecto"))}
    for e in d["emergencias"]:
        for k in ("aviso", "fondo_son", "crujido", "colapso"):
            assert e[k] in sonidos, (e["id"], k)
        assert all(v["sonido"] in sonidos for v in e["victimas"] + e["peligros"]), e["id"]
        assert any(v["gravedad"] == 3 for v in e["victimas"]), e["id"]           # siempre alguien que casi no se oye
    assert {e["clase"] for e in d["emergencias"]} == set(EM.CLASES)
    assert any(e.get("catastrofe") for e in d["emergencias"])
    casos = d["juicios_orales"]
    assert any(c["culpable"] for c in casos) and any(not c["culpable"] for c in casos) and sum(1 for c in casos if c.get("revision")) >= 2
    for c in casos:
        ids = {x["id"] for x in c["declaraciones"] + c["pruebas"]}
        for x in c["contradicciones"]:
            assert x["a"] in ids and x["b"] in ids, (c["id"], x["id"])
        hechas = {x["id"] for x in c["contradicciones"]}
        assert all(not a.get("requiere") or a["requiere"] in hechas for a in c["argumentos"]), c["id"]
        assert not c.get("corrupto") or c["corrupto"] in {x["id"] for x in d["corruptos_prensa"]}, c["id"]
    assert {r["id"] for r in d["roles_juicio"]} == set(JO.ROLES)
    assert {x["genero"] for x in d["corruptos_prensa"]} == {"h", "m"}
    from editor import esquema
    for seccion in ("ajuste_emergencias", "emergencias", "avisos_vecinos", "ajuste_juicios_orales", "roles_juicio", "juicios_orales",
                    "ajuste_informante", "corruptos_prensa"):
        assert any(s[0] == seccion for s in esquema.SECCIONES), seccion


def test_lo_guardado_se_lee_igual():
    j = Jugador()
    j.emergencias.salvados = 3
    j.emergencias.barrios = {"puerto_bravo:centro": {"nombre": "Centro", "confianza": 30.0, "saludo": -1, "aviso": -1}}
    j.juicios.revisiones = 2
    j.juicios.pesa = "Rosa"
    j.informante.pruebas = [{"c": "valls", "t": "unas fotos"}]
    otro = Jugador()
    otro.de_dict(json.loads(json.dumps(j.a_dict())))
    assert otro.emergencias.salvados == 3 and otro.emergencias.barrios["puerto_bravo:centro"]["confianza"] == 30.0
    assert otro.juicios.revisiones == 2 and otro.juicios.pesa == "Rosa" and otro.informante.pruebas[0]["c"] == "valls"
    viejo = Jugador()
    viejo.de_dict({k: v for k, v in j.a_dict().items() if not k.startswith(("emg_", "jor_", "inf_"))})     # una partida de antes
    assert viejo.emergencias.salvados == 0 and viejo.informante.pruebas == []


# ====================================================================== los rescates
def test_una_guardia_en_el_parque_de_bomberos_se_juega_de_oido_y_se_saca_a_todos(robot):
    p = _p(robot, rescates_graves="facil")
    m = _entrar(robot, p, "bomberos")
    assert any("guardia de emergencias" in t for t in _textos(m))
    prestigio, dinero = p.j.ciudadania, p.j.dinero + p.j.banco
    elegir(robot, "Hacer una guardia", contiene=False)
    e = _escena(robot)
    robot.frames(2)
    robot.tecla(pygame.K_TAB)
    assert "Oyes:" in robot.dicho() and "casi no se oye" in robot.dicho()
    robot.tecla(pygame.K_F1)
    assert "Flecha izquierda" in robot.dicho()
    for v in sorted(e.victimas, key=lambda v: -v["g"]):          # primero quien casi no se oye
        _ir_a(robot, e, v["lado"], v["fondo"])
        robot.tecla(pygame.K_SPACE)
        assert v["estado"] == "llevando", robot.dicho()[-200:]
        _esperar(robot, e, e.ocupado + 0.3)
        assert v["estado"] == "salvada", robot.dicho()[-200:]
    assert e.hecho and e not in robot.app.pila
    st = p.j.emergencias
    assert st.salvados == len(e.victimas) and st.perdidos == 0 and st.dia == p.dia
    assert p.j.ciudadania > prestigio and p.j.dinero + p.j.banco > dinero
    assert "Has sacado a" in robot.dicho() and st.barrios
    m = _entrar(robot, p, "bomberos")
    elegir(robot, "Hacer una guardia")
    assert "Hoy ya has hecho una guardia" in robot.dicho()


def test_cada_persona_suena_desde_su_sitio_y_quien_esta_grave_casi_no_se_oye(robot):
    p = _p(robot)
    e = _rescate(robot, p, "derrumbe_viviendas")
    oidos = _sonidos(p)
    _esperar(robot, e, 5)
    leve = next(v for v in e.victimas if v["g"] == 1)
    grave = next(v for v in e.victimas if v["g"] == 3)
    vol_leve = [vol for n, pan, vol in oidos if n == leve["sonido"]]
    vol_grave = [vol for n, pan, vol in oidos if n == grave["sonido"]]
    assert vol_leve and vol_grave and max(vol_grave) < min(vol_leve)
    assert all(pan < 0 for n, pan, vol in oidos if n == leve["sonido"])          # la mujer mayor, a la izquierda
    assert all(pan > 0 for n, pan, vol in oidos if n == grave["sonido"])         # el chico, al fondo a la derecha
    assert any(n == "alarma_grisu" for n, _, _ in oidos) and any(n == "pd_taser" for n, _, _ in oidos)


def test_no_siempre_se_salva_a_todos_y_lo_perdido_pesa(robot):
    p = _p(robot)
    animo = p.j.animo
    e = _rescate(robot, p, "derrumbe_viviendas")
    _esperar(robot, e, e.total + 2)                               # sin moverte: el grave se apaga antes, y al final cae todo
    assert e.hecho
    st = p.j.emergencias
    assert st.salvados == 0 and st.perdidos == len(e.victimas) and st.recuerdos
    assert "Ya no se oye" in robot.dicho() and "No pudiste sacar" in robot.dicho()
    assert p.j.animo < animo


def test_el_gas_se_cierra_y_si_no_explota_con_las_chispas(robot):
    p = _p(robot)
    e = _rescate(robot, p, "derrumbe_viviendas")
    gas = next(x for x in e.peligros if x["tipo"] == "gas")
    _ir_a(robot, e, gas["lado"], gas["fondo"])
    assert p.j.salud < p.j.salud_max                              # pasar por el gas hace daño
    robot.tecla(pygame.K_SPACE)
    _esperar(robot, e, e.ocupado + 0.3)
    assert not gas["activo"] and "detector deja de pitar" in robot.dicho()
    _esperar(robot, e, e.explota)
    assert not any(v["estado"] == "perdida" and v["g"] == 1 for v in e.victimas)    # sin gas, no hay explosión
    al_juego(robot)
    p.j.salud = p.j.salud_max
    p.j.emergencias.dia = -1
    e = _rescate(robot, p, "derrumbe_viviendas")
    _esperar(robot, e, e.explota + 0.5)
    assert "explota" in robot.dicho()
    gas = next(x for x in e.peligros if x["tipo"] == "gas")
    assert any(v["estado"] == "perdida" and v["fondo"] == gas["fondo"] for v in e.victimas)


def test_el_barrio_te_reconoce_te_para_y_te_avisa(robot):
    p = _p(robot)
    b = p.cm_barrio()
    p.sis.emergencias._confianza({"id": b["id"], "nombre": b["nombre"], "mapa": p.mundo.id}, 50)
    EM.AJ.n["saludo_pct"] = 100
    al_juego(robot)
    p.sis.emergencias._al_tiempo(30, 0.1)
    assert "te para por la calle" in robot.dicho() or "te reconocen" in robot.dicho()
    EM.AJ.n["aviso_pct"] = 100
    notifs = len(p.j.movil_vivo.notifs) if hasattr(p.j, "movil_vivo") else None
    r = next(iter(p.j.emergencias.barrios.values()))
    aviso = next(a for a in EM.lista(p, "avisos_vecinos") if a["efecto"] == "prueba")
    import random as _r

    class Fijo(_r.Random):
        def choice(self, seq):
            return aviso if aviso in seq else seq[0]
    p.sis.emergencias.aviso_vecino(r, azar=Fijo())
    assert p.j.informante.pruebas, robot.dicho()[-300:]           # una prueba para la redacción
    if notifs is not None:
        assert len(p.j.movil_vivo.notifs) > notifs
    p.cfg["rescates_reconocen"] = False
    assert not p.sis.emergencias.reconocen()


def test_en_una_catastrofe_el_rescate_se_juega(robot):
    p = _p(robot)
    st = p.j.mundo_vida
    st.catastrofe = {"cat": "una riada", "fase": "rescate", "dia": p.dia}
    al_juego(robot)
    assert p.sis.mundo_vida.ayudar_rescate() == ""
    e = _escena(robot)
    assert e.esc.get("catastrofe") and not e.pagado and st.catastrofe["ayudado"]
    al_juego(robot)
    st.catastrofe = {"cat": "una riada", "fase": "rescate", "dia": p.dia}
    p.cfg["rescates_graves"] = "no"
    prestigio = p.j.ciudadania
    assert p.sis.mundo_vida.ayudar_rescate()                       # como antes: unas horas y prestigio
    assert p.j.ciudadania > prestigio and not isinstance(robot.app.pila[-1], EscenaRescate)


# ====================================================================== los juicios
def _abogado(p, ganados=0):
    p.j.titulos["grado_derecho"] = {"ok": True}
    p.j.juicios.ganados = ganados


def _a_la_sala(robot, p, rol_txt, caso_id):
    """Del menú del sitio a la sala: la vista, el papel y el caso."""
    p.j.juicios.vistos = [c["id"] for c in JO.lista(p, "juicios_orales") if c["id"] != caso_id]
    m = _entrar(robot, p, "ayuntamiento")
    assert any("vista oral" in t for t in _textos(m)), _textos(m)
    elegir(robot, "Trabajar en una vista oral")
    elegir(robot, rol_txt)
    elegir(robot, "", contiene=True)                               # el único caso que queda hoy
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and "La vista" in m.titulo, robot.dicho()[-300:]
    return m


def _senalar(robot, vista, c):
    partes = {i: n for i, n, _, _ in vista.partes()}
    elegir(robot, "Señalar una contradicción")
    elegir(robot, partes[c["a"]])
    elegir(robot, partes[c["b"]])


def _jugar(robot, p, rol, buenos=True):
    """Escucha todo, señala las contradicciones de su parte y elige los mejores argumentos."""
    v = p.sis.juicios.ultima
    for i, nombre, _, _ in v.partes():
        elegir(robot, nombre)
    assert all(i in v.oidos for i, *_ in v.partes())
    mia = "acusacion" if rol == "fiscal" else "defensa"
    for c in v.contradicciones():
        if c["favorece"] == mia or rol == "juez":
            _senalar(robot, v, c)
    return v


def test_defender_a_un_inocente_en_la_sala_por_los_menus(robot):
    p = _p(robot)
    _abogado(p)
    _a_la_sala(robot, p, "Abogado defensor", "almacen_puerto")
    oidos = _sonidos(p)
    v = _jugar(robot, p, "defensa")
    assert len(v.halladas) == 3 and "farola" in robot.dicho()[-2000:]
    elegir(robot, "Pasar a los alegatos")
    prestigio, dinero = p.j.ciudadania, p.j.dinero + p.j.banco
    elegir(robot, "Nadie pudo reconocer")
    elegir(robot, "Mi cliente estaba en su casa")
    assert "absuelt" in robot.dicho()
    assert p.j.juicios.ganados == 1 and p.j.ciudadania > prestigio and p.j.dinero + p.j.banco > dinero
    assert any(n == "mazo_juez" for n, _, _ in oidos)
    m = _entrar(robot, p, "ayuntamiento")
    elegir(robot, "Trabajar en una vista oral")
    assert "Hoy ya has trabajado" in robot.dicho()


def test_senalar_lo_que_no_se_contradice_resta_y_sin_pruebas_se_pierde(robot):
    p = _p(robot)
    _abogado(p)
    _a_la_sala(robot, p, "Abogado defensor", "almacen_puerto")
    v = p.sis.juicios.ultima
    partes = {i: n for i, n, _, _ in v.partes()}
    elegir(robot, "Señalar una contradicción")
    elegir(robot, partes["capataz"])
    elegir(robot, partes["vecina"])
    assert v.fallos == 1 and v.puntos < 0 and "no se contradice" in robot.dicho()
    elegir(robot, "Pasar a los alegatos")
    elegir(robot, "Nadie pudo reconocer")                          # sin haber encontrado lo de la farola, no convence
    assert "no se lo cree" in robot.dicho()
    elegir(robot, "Terminar el alegato")
    assert "condenad" in robot.dicho() and p.j.juicios.perdidos == 1 and p.j.juicios.peso > 0
    animo = p.j.animo
    p.sis.juicios._al_dia(p.dia + 1)
    assert "Sigues pensando en" in robot.dicho() and p.j.animo < animo


def test_una_revision_ganada_libera_a_un_inocente_y_trae_mas(robot):
    p = _p(robot)
    _abogado(p)
    _a_la_sala(robot, p, "Abogado defensor", "revision_lavanderia")
    assert "seis años" in robot.dicho() or "6 años" in robot.dicho()
    v = _jugar(robot, p, "defensa")
    assert p.j.informante.pruebas and p.j.informante.pruebas[0]["c"] == "lledo"     # el seguro, para la redacción
    elegir(robot, "Pasar a los alegatos")
    prestigio, dinero = p.j.ciudadania, p.j.dinero + p.j.banco
    elegir(robot, "El fuego empezó cinco horas")
    elegir(robot, "Fue un cortocircuito")
    st = p.j.juicios
    assert st.revisiones == 1 and "después de 6 años" in robot.dicho()
    assert p.j.ciudadania >= prestigio + JO.AJ("prestigio_revision") - 1 and p.j.dinero + p.j.banco == dinero      # gratis
    p.sis.juicios._al_dia(p.dia + 1)
    assert "Rosa Villalba" in robot.dicho() and "Gracias" in robot.dicho()
    assert v.caso.get("revision")


def test_perder_una_revision_pesa_mas(robot):
    p = _p(robot)
    _abogado(p)
    _a_la_sala(robot, p, "Abogado defensor", "revision_gasolinera")
    elegir(robot, "Pasar a los alegatos")
    elegir(robot, "Terminar el alegato")
    st = p.j.juicios
    assert st.revisiones_perdidas == 1 and st.peso == JO.AJ.entero("peso_revision_dias") and "Joaquín Morell" in st.pesa


def test_la_fiscal_retira_la_acusacion_y_la_jueza_condena_con_la_pena_justa(robot):
    p = _p(robot)
    p.j.genero = "m"
    _abogado(p, ganados=20)
    _a_la_sala(robot, p, "Fiscal", "agresion_obra")
    assert "Hoy acusas" in robot.dicho()
    v = p.sis.juicios.ultima
    for c in v.contradicciones():                                  # todo ayuda a la defensa: no fue
        _senalar(robot, v, c)
    elegir(robot, "Pasar a los alegatos")
    prestigio = p.j.ciudadania
    elegir(robot, "Retirar la acusación")
    assert v.retirada and "retira la acusación" in robot.dicho() and p.j.juicios.ganados == 21 and p.j.ciudadania > prestigio
    p.j.juicios.dia = -1
    _a_la_sala(robot, p, "Jueza", "estafa_jubilados")
    assert "presides la sala" in robot.dicho()
    _jugar(robot, p, "juez")
    elegir(robot, "Dictar sentencia")
    elegir(robot, "Condenar con una pena media")
    assert "condenad" in robot.dicho() and "justicia" in robot.dicho() and p.j.juicios.ganados == 22


def test_los_requisitos_de_la_carrera(robot):
    p = _p(robot)
    ju = p.sis.juicios
    rol = {r["id"]: r for r in ju.roles()}
    assert "estudios" in ju.motivo(rol["defensa"])
    _abogado(p)
    assert ju.motivo(rol["defensa"]) == "" and "experiencia" in ju.motivo(rol["fiscal"]) and "experiencia" in ju.motivo(rol["juez"])
    p.j.juicios.ganados = 4
    assert ju.motivo(rol["fiscal"]) == "" and ju.motivo(rol["juez"])
    p.cfg["juicios_revision"] = False
    assert not any(c.get("revision") for c in ju.del_dia("defensa"))
    p.cfg["juicios_orales"] = "no"
    assert ju.opciones_lugar(p.lugares["ayuntamiento"]) == []


# ====================================================================== el informante
def test_las_pruebas_se_llevan_a_la_redaccion_y_salen_en_portada_hasta_que_cae(robot):
    p = _p(robot)
    IN.AJ.n["buscar_pct"] = 100
    m = _entrar(robot, p, "periodico")
    assert any("sección de investigación" in t for t in _textos(m)), _textos(m)
    elegir(robot, "Preguntar por la sección de investigación")
    assert "Inés Robles" in robot.dicho() and p.j.informante.conocido
    inf, st = p.sis.informante, p.j.informante
    c = inf.corrupto("valls")
    rep = 100
    for vuelta in range(3):
        for _ in range(int(c["pruebas_publicar"])):
            st.buscar_dia = -1
            m.refrescar(False)
            elegir(robot, "Buscar pruebas en el archivo")
            assert st.pruebas, robot.dicho()[-300:]
            st.pruebas = [x for x in st.pruebas if x["c"] == "valls"] or [{"c": "valls", "t": "unos papeles"}]
            m.refrescar(False)
            elegir(robot, "Llevarle las pruebas")
        assert st.pendientes and st.pendientes[0]["c"] == "valls"
        assert any(r.get("tipo") == "exclusiva_prensa" for r in p.pe_registro(p.dia))
        prestigio = p.j.ciudadania
        p.eventos.emitir("dia_nuevo", dia=p.dia)
        e = st.expedientes["valls"]
        assert e["rep"] < rep and p.j.ciudadania > prestigio and "Diario abre hoy" in robot.dicho()
        rep = e["rep"]
        if e["caido"]:
            break
    assert st.expedientes["valls"]["caido"] and "dimite" in robot.dicho() and st.publicadas >= 3


def test_represalias_y_la_calle_que_comenta(robot):
    p = _p(robot, informante_prensa="represalias")
    IN.AJ.n["represalia_pct"] = 100
    IN.AJ.n["calle_pct"] = 100
    st = p.j.informante
    inf = p.sis.informante
    inf.exp(inf.corrupto("sotomayor"))
    st.pendientes = [{"c": "sotomayor", "t": "Titular de prueba."}]
    animo = p.j.animo
    p.sis.informante._al_dia(p.dia + 1)
    assert p.j.animo < animo and st.publicadas == 1
    al_juego(robot)
    p.sis.informante._al_tiempo(30, 0.1)
    assert "saca la verdad" in robot.dicho() or "lo destapaste tú" in robot.dicho()
    p.cfg["informante_prensa"] = "no"
    assert inf.opciones_lugar(p.lugares["periodico"]) == []


def test_una_buena_jornada_de_periodista_trae_una_prueba(robot):
    p = _p(robot)
    from juego import oficios_jugados as OF
    IN.AJ.n["oficio_pct"] = 100
    o = OF.oficio("periodista")
    p.sis.oficios.jornada(o)
    for _ in range(20):
        m = robot.app.pila[-1]
        if not isinstance(m, Menu) or m.escapable:
            break
        caso = next(c for c in o["casos"] if c["texto"] == m.titulo)
        buena = next(x["t"] for x in caso["opciones"] if x["nota"] == "bien")
        next(x for x in m.opciones if x.texto == buena).accion()
    assert p.j.informante.pruebas and "Llévaselo" in robot.dicho()


def test_el_movil_lo_resume_todo(robot):
    p = _p(robot)
    ops = [texto(o) for o in p.sis.civica.opciones_movil()]
    assert ops == ["Vida cívica: rescates, juicios y la verdad"]
    al_juego(robot)
    p.sis.civica.menu_movil()
    t = _textos(robot.app.pila[-1])
    assert any(x.startswith("Emergencias") for x in t) and any(x.startswith("Juicios") for x in t) and any(x.startswith("La verdad") for x in t)
    for k, v in (("rescates_graves", "no"), ("juicios_orales", "no"), ("informante_prensa", "no")):
        p.cfg[k] = v
    assert p.sis.civica.opciones_movil() == []
