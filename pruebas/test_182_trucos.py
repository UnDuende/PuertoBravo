"""Los trucos (1.8.2): la opción apagada de serie, la sección del móvil y su aviso, la partida marcada sin logros, cada
interruptor en su enganche, cada acción al momento y cada pequeño menú, lo que se mueve solo (minas, fuego, extintor,
helicópteros, vehículos aliados, guerra que se reanuda, noticias, mercado, plazos, conocidos), el servidor y la partida
con amigos, el editor, las traducciones, los sonidos y las partidas antiguas. Las ideas de los casos vienen de las
pruebas de las dos propuestas de la comunidad que dieron origen al sistema."""
import json
import os

import pygame

from juego import i18n, menus_juego, menus_trucos as MT, mundo as M, rutas, trucos as T, trucos_mundo as TM
from juego.entidades import Jugador, Objeto, Persona, Vehiculo
from juego.menus import Menu


def _partida(robot, trucos=True, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.cfg["permitir_trucos"] = trucos
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    return p


def _poner(p, *ids):
    for i in ids:
        assert p.truco_alternar(i).endswith(T.tr("puesto.").split()[-1]) or p.truco_guardado(i), i
        assert p.truco(i), i


def _enemigo(p, x, y, salud=60.0, tipo="enemigo"):
    q = Persona(tipo, x, y, "Matón")
    q.hostil, q.estado, q.activo, q.agresor = True, "ataca", True, True
    q.arma, q.salud = "pistola", salud
    p.personas.append(q)
    return q


def _cerrar(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.cerrar(robot.app.pila[-1])


def _textos(robot):
    return [o.texto for o in robot.app.pila[-1].opciones]


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


# ====================================================================== los datos y la opción
def test_los_datos_tienen_cada_truco_con_su_codigo_y_su_categoria(robot):
    _partida(robot)
    ids = {t["id"] for t in T.TRUCOS}
    assert ids == set(T.TIPOS), set(T.TIPOS) ^ ids                # cada truco de los datos tiene código y cada código está en los datos
    cats = {c["id"] for c in T.CATEGORIAS}
    for t in T.TRUCOS:
        assert t["categoria"] in cats and t["nombre"] and t["ayuda"], t["id"]
        assert t["tipo"] == T.TIPOS[t["id"]][0]
    assert {a["truco"] for a in T.ARMAS} == {"mina", "lanzallamas", "extintor"}
    with open(os.path.join(rutas.DATOS, "trucos.json"), encoding="utf-8") as f:
        datos = json.load(f)
    assert {"ajustes_trucos", "categorias_trucos", "trucos", "armas_trucos"} <= set(datos)
    # ningún truco que dé dinero vale en un servidor, digan lo que digan los datos
    for i in ("dar_dinero", "dar_banco", "soltar_maletin", "vender_vehiculo", "todas_las_propiedades", "municion_a_dinero", "negocios_a_plazos"):
        assert T.POR_ID[i]["donde"] != "servidor", i


def test_un_mod_quita_trucos_y_cambia_cantidades_pero_no_anade_codigo_ni_los_lleva_al_servidor():
    datos = M.cargar_datos(con_mods=False)
    datos["trucos"] = [dict(t) for t in datos["trucos"]]
    for t in datos["trucos"]:
        if t["id"] == "dar_dinero":
            t["cantidad"] = 77
            t["donde"] = "servidor"                               # un mod no puede llevarlo al servidor
        if t["id"] == "curar":
            t["disponible"] = False
    datos["trucos"].append({"id": "codigo_nuevo", "categoria": "dinero", "tipo": "accion", "nombre": "Algo", "ayuda": "Nada"})
    try:
        T.configurar(datos)
        assert "curar" not in T.POR_ID and "codigo_nuevo" not in T.POR_ID
        assert T.cantidad("dar_dinero", 10000) == 77 and T.POR_ID["dar_dinero"]["donde"] == "amigos"
    finally:
        T.configurar(M.cargar_datos(con_mods=False))


def test_la_opcion_viene_apagada_y_sin_ella_no_hay_trucos_en_el_movil(robot):
    from juego import config
    assert config.POR_DEFECTO["permitir_trucos"] is False and config.POR_DEFECTO["trucos_amigos"] is False
    p = _partida(robot, trucos=False)
    assert MT.opciones_movil(p) == []
    assert p.truco_alternar("municion_infinita") and not p.truco("municion_infinita")
    assert not p.tru()["marcada"]
    menus_juego.movil(p)
    assert not any(t.startswith("Trucos") for t in _textos(robot))


def test_opciones_tiene_la_seccion_trucos_con_su_ayuda(robot):
    _partida(robot)
    menus_juego.opciones(robot.app)
    _elegir(robot, "Trucos")
    t = _textos(robot)
    assert t[0].startswith("Permitir trucos") and t[1].startswith("Dejar usar trucos")
    assert "logros" in robot.app.pila[-1].opciones[0].ayuda


# ====================================================================== el móvil, el aviso y la marca
def test_el_movil_avisa_la_primera_vez_y_la_partida_queda_marcada_sin_logros(robot):
    p = _partida(robot)
    menus_juego.movil(p)
    _elegir(robot, "Trucos")
    assert robot.app.pila[-1].titulo.startswith("Aviso")
    _elegir(robot, "Sí, ver los trucos")
    assert robot.app.pila[-1].titulo == "Trucos"
    assert not p.tru()["marcada"]                                 # mirar no marca
    _elegir(robot, "Dinero y objetos")
    antes = p.j.dinero
    _elegir(robot, "Dar dinero en mano")
    assert p.j.dinero == antes + 10000 and p.tru()["marcada"]
    assert "marcada con trucos" in robot.dicho()
    _cerrar(robot)
    n = len(p.j.logros)
    p.completadas.append("m01")
    p.comprobar_logros()
    assert len(p.j.logros) == n                                   # sin logros
    menus_juego.movil(p)
    _elegir(robot, "Trucos")
    assert robot.app.pila[-1].titulo == "Trucos"                  # la segunda vez, sin aviso


def test_el_guardado_dice_con_trucos_y_una_partida_antigua_carga_sin_ellos(robot):
    p = _partida(robot)
    p.truco_hacer("curar")
    d = p.a_dict()
    assert d["jugador"]["trucos"]["marcada"]
    menus_juego.escribir_ranura(p, "1")
    assert "con trucos" in menus_juego.texto_ranura("1")
    viejo = dict(d)
    viejo["jugador"] = {k: v for k, v in d["jugador"].items() if k != "trucos"}
    robot.app.empezar_partida(viejo)
    q = robot.app.partida
    assert q.j.trucos == {} and not q.trucos_marcada()
    assert not q.truco("municion_infinita")
    q.comprobar_logros()


def test_los_interruptores_se_ponen_y_se_quitan_con_sonido_y_se_guardan(robot):
    p = _partida(robot)
    menus_juego.movil(p)
    _elegir(robot, "Trucos")
    _elegir(robot, "Sí")
    _elegir(robot, "Dinero y objetos")
    _elegir(robot, "Munición infinita")
    assert p.truco("municion_infinita")
    assert any(t.startswith("Munición infinita: sí") for t in _textos(robot))
    _elegir(robot, "Munición infinita")
    assert not p.truco("municion_infinita")
    p.truco_alternar("municion_infinita")
    d = p.a_dict()
    robot.app.empezar_partida(d)
    assert robot.app.partida.truco("municion_infinita")


def test_cada_categoria_se_abre_y_cada_truco_tiene_ayuda_f1(robot):
    p = _partida(robot)
    p.tru()["avisado"] = True
    MT.abrir(p)
    for c in T.categorias_con_trucos():
        MT.menu_categoria(p, c)
        m = robot.app.pila[-1]
        assert all(o.ayuda for o in m.opciones), c["id"]
        robot.app.cerrar(m)


# ====================================================================== dinero y objetos
def test_acciones_de_dinero_y_objetos(robot):
    p = _partida(robot)
    j = p.j
    banco = j.banco
    p.truco_hacer("dar_banco")
    assert j.banco == banco + 50000
    p.truco_hacer("soltar_maletin")
    assert any(o.tipo == "dinero" and o.valor == 1000 for o in p.objetos)
    p.truco_hacer("todas_las_armas")
    assert "fusil" in j.armas and "mina_incendiaria" not in j.armas
    j.armas["fusil"]["reserva"] = 0
    p.truco_hacer("llenar_municion")
    assert j.armas["fusil"]["reserva"] >= 200
    b = j.objetos.get("botiquin", 0)
    p.truco_hacer("dar_botiquines")
    assert j.objetos["botiquin"] == b + 5
    p.truco_hacer("dar_ganzuas")
    j.blindaje = 0
    p.truco_hacer("dar_chaleco")
    assert j.blindaje == 100
    p.truco_hacer("mochila_grande")
    assert j.mochila_grande
    from juego.mochila import CATALOGO
    j.mochila.append({"id": next(iter(CATALOGO)), "robado": True})
    p.truco_hacer("limpiar_robados")
    assert not any(x.get("robado") for x in j.mochila)


def test_municion_y_explosivos_infinitos(robot):
    p = _partida(robot)
    j = p.j
    p.dar_arma("pistola", 0)
    j.arma = "pistola"
    j.armas["pistola"]["cargador"] = 0
    _poner(p, "municion_infinita")
    x, y = p.pos()
    _enemigo(p, x + 3, y)
    p.atacar()
    assert j.armas["pistola"]["cargador"] >= 1                    # dispara con el cargador a cero y no gasta
    p.dar_arma("granada", 0)
    j.arma = "granada"
    j.armas["granada"].update(cargador=1, reserva=0)
    _poner(p, "explosivos_infinitos")
    j.t_ataque = 0
    p.atacar()
    assert j.armas["granada"]["cargador"] == 1 and p.explosiones


def test_la_municion_recogida_se_cobra_y_la_mochila_no_tiene_limite(robot):
    p = _partida(robot)
    j = p.j
    p.dar_arma("pistola", 10)
    _poner(p, "municion_infinita", "municion_a_dinero")
    o = Objeto("municion", "Munición", *p.pos())
    o.arma, o.valor = "pistola", 12
    reserva, dinero = j.armas["pistola"]["reserva"], j.dinero
    p.recoger_botin(o)
    assert j.armas["pistola"]["reserva"] == reserva and j.dinero > dinero
    base = p.moc_capacidad()
    _poner(p, "mochila_ilimitada")
    assert p.moc_capacidad() >= base and p.moc_libre() > 0
    from juego.mochila import CATALOGO
    ident = next(iter(CATALOGO))
    for _ in range(80):
        assert p.moc_meter(ident, False, callar=True)


def test_recoger_todo_coge_lo_suelto_del_mapa_desde_lejos(robot):
    p = _partida(robot)
    x, y = p.pos()
    o = Objeto("dinero", "Billetes", *p.mundo.punto_libre(x + 200, y))
    o.valor = 55
    p.objetos.append(o)
    _poner(p, "recoger_todo")
    d = p.j.dinero
    robot.frames(20)
    assert o not in p.objetos and p.j.dinero >= d + 55


def test_conservar_lo_que_llevas_al_ser_detenido(robot):
    p = _partida(robot, multas=False)
    p.dar_arma("pistola", 30)
    p.j.blindaje = 80
    _poner(p, "conservar_inventario")
    p.detener(sin_trato=True)
    assert "pistola" in p.j.armas


# ====================================================================== salud y cuerpo
def test_curar_necesidades_invencible_y_sin_hambre(robot):
    p = _partida(robot, vida_realista=True)
    j = p.j
    j.salud, j.hambre, j.sed, j.sueno = 20, 80, 80, 80
    p.truco_hacer("curar")
    assert j.salud == j.salud_max
    p.truco_hacer("llenar_necesidades")
    assert j.hambre == j.sed == j.sueno == 0
    _poner(p, "invencible")
    p.danar_jugador(500, None)
    assert j.salud == j.salud_max
    _poner(p, "sin_necesidades")
    p.pasar_necesidades(600)
    assert j.hambre == 0 and j.sueno == 0


def test_concentracion_infinita_y_velocidad_del_mundo(robot):
    p = _partida(robot)
    p.j.foco = 10
    _poner(p, "concentracion_infinita")
    p._paso_lento(0.1)
    assert p.j.foco == 100
    _poner(p, "velocidad_mundo")
    p.tru()["velocidad"] = 200
    assert abs(p._paso_lento(0.1) - 0.2) < 1e-6
    MT.SUBMENUS["ajustar_velocidad"](p, T.POR_ID["ajustar_velocidad"])
    robot.app.pila[-1].opciones[0].ajuste(1)
    assert p.tru()["velocidad"] == 210


def test_espiritu_vampiro_y_letal(robot):
    p = _partida(robot)
    x, y = p.pos()
    _poner(p, "espiritu_vampiro", "espiritu_letal")
    q = _enemigo(p, x + 2, y, salud=60)
    p.danar_persona(q, 30)
    assert p.truco_espiritu() == 30
    p.tru()["espiritu"] = 100
    q2 = _enemigo(p, x + 3, y, salud=500)
    p.danar_persona(q2, 1)
    assert q2.muerto                                               # con el Espíritu a cien, de un golpe
    civil = Persona("civil", x + 4, y, "Paco")
    p.personas.append(civil)
    p.tru()["espiritu"] = 0
    p.danar_persona(civil, 5)
    assert p.truco_espiritu() == 0                                 # a la gente de la calle no
    assert "Espíritu" in p.truco_espiritu_txt()


def test_crecer_con_bajas_y_comiendo_sin_hambre(robot):
    p = _partida(robot, vida_realista=True)
    j = p.j
    _poner(p, "crecer_con_bajas")
    salud = j.salud_max
    x, y = p.pos()
    q = _enemigo(p, x + 2, y, salud=10)
    p.danar_persona(q, 50)
    assert q.muerto and p.tru()["bajas"] == 1 and j.salud_max == salud + 1
    p.truco_alternar("crecer_con_bajas")                          # quitado: la salud de más queda en suspenso
    robot.frames(20)
    assert j.salud_max == salud
    _poner(p, "comer_saciado")
    j.hambre = 0
    p.ha_comido(20)
    assert p.tru()["comidas"] == 1


def test_habilidades_estadisticas_perro_y_guardaespaldas(robot):
    p = _partida(robot)
    p.truco_hacer("max_habilidades")
    assert p.nivel("punteria") == 10
    MT.SUBMENUS["habilidades"](p, T.POR_ID["habilidades"])
    robot.app.pila[-1].opciones[1].ajuste(-1)
    assert p.nivel("punteria") == 9
    _cerrar(robot)
    MT.SUBMENUS["estadisticas"](p, T.POR_ID["estadisticas"])
    sm = p.j.salud_max
    robot.app.pila[-1].opciones[0].ajuste(1)
    assert p.j.salud_max == sm + 10
    _cerrar(robot)
    p.truco_hacer("adoptar_perro")
    assert p.j.perro and p.perro() is not None
    MT.SUBMENUS["guardaespaldas"](p, T.POR_ID["guardaespaldas"])
    robot.app.pila[-1].opciones[0].ajuste(1)
    assert sum(1 for q in p.personas if q.tipo == "aliado") == 1


# ====================================================================== policía
def test_policia_busqueda_detencion_y_antecedentes(robot):
    p = _partida(robot)
    j = p.j
    p.poner_busqueda(3)
    robot.frames(2)
    p.truco_hacer("quitar_busqueda")
    assert not j.estrellas and not j.puntos_busqueda
    MT.SUBMENUS["poner_estrellas"](p, T.POR_ID["poner_estrellas"])
    _elegir(robot, "2 estrellas")
    robot.frames(2)
    assert j.estrellas == 2
    _poner(p, "sin_busqueda")
    assert not j.estrellas
    p.delito(10, "prueba", siempre=True)
    p.poner_busqueda(5)
    assert not j.puntos_busqueda
    p.truco_alternar("sin_busqueda")
    _poner(p, "no_detienen")
    det = j.stats["detenciones"]
    p.detener(sin_trato=True)
    assert j.stats["detenciones"] == det and not p.transicion
    j.antecedentes = [{"delito": "robo", "dia": 1}]
    p.truco_hacer("borrar_antecedentes")
    assert j.antecedentes == []
    _poner(p, "antecedentes_comisaria")
    assert TM.opciones_comisaria(p, MT.Opcion, lambda: None)
    p.atracadas["x"] = 1
    p.truco_hacer("limpiar_vetos")
    assert not p.atracadas


def test_atropellos_letales_y_el_helicoptero(robot):
    p = _partida(robot, helicoptero_policia=True)
    x, y = p.pos()
    poli = _enemigo(p, x + 2, y, salud=300, tipo="policia")
    _poner(p, "atropellos_letales")
    p.danar_persona(poli, 5, atropello=True)
    assert poli.muerto
    p.truco_hacer("llamar_helicoptero")
    assert p.heli is not None and p.j.estrellas == 5
    p.truco_hacer("quitar_helicoptero")
    assert p.heli is None
    p.truco_hacer("llamar_patrulla")


# ====================================================================== combate y gente
def test_enemigos_al_contacto_y_disparos_que_vuelven(robot):
    p = _partida(robot)
    x, y = p.pos()
    q = _enemigo(p, x + 1, y, salud=200)
    _poner(p, "eliminar_al_contacto")
    robot.frames(2)
    assert q.muerto
    p.truco_alternar("eliminar_al_contacto")
    tirador = _enemigo(p, x + 8, y, salud=100)
    _poner(p, "devolver_disparos")
    assert p.truco_devolver(tirador, {"dano": 30})
    assert tirador.salud < 100


def test_armas_desde_vehiculo_y_en_el_gimnasio(robot):
    p = _partida(robot)
    x, y = p.pos()
    v = p.crear_vehiculo("sedan", x + 3, y, 0, None)
    p._subir(v, False, callar=True)
    p.dar_arma("bate", 0)
    p.j.arma = "bate"
    _enemigo(p, x + 4, y)
    p.atacar()
    assert "solo puedes usar armas de fuego" in robot.dicho()
    _poner(p, "armas_desde_vehiculo")
    p.j.t_ataque = 0
    robot.app.voz.registro.clear()
    p.atacar()
    assert "solo puedes usar armas de fuego" not in robot.dicho()
    p.mision = {"def": {"solo_punos": True}}
    p.elegir_arma("bate")
    assert p.j.arma != "bate" or "solo valen los puños" in robot.dicho()
    _poner(p, "armas_gimnasio")
    p.elegir_arma("bate")
    assert p.j.arma == "bate"
    p.mision = None


def test_categorias_de_la_q_y_de_la_e(robot):
    p = _partida(robot)
    x, y = p.pos()
    civil = Persona("civil", x + 3, y, "Lola")
    p.personas.append(civil)
    _poner(p, "categorias_objetivo")
    p.tru()["cat_objetivo"] = "personas"
    assert p.fijar() is civil
    o = Objeto("dinero", "Cartera", x + 30, y)
    p.objetos.append(o)
    p.tru()["cat_objetivo"] = "objetos"
    p.fijar()
    assert p.gps and p.gps["nombre"] == "Cartera"
    poli = _enemigo(p, x + 2, y, tipo="policia")
    poli.hostil = False
    _poner(p, "categorias_atraco")
    p.tru()["cat_atraco"] = "policias"
    assert p.truco_atracables(4.5) == [poli]
    MT.SUBMENUS["elegir_categoria_atraco"](p, T.POR_ID["elegir_categoria_atraco"])
    _elegir(robot, "peatones")
    assert p.tru()["cat_atraco"] == "peatones"


def test_vehiculos_vacios_embisten_a_los_enemigos(robot):
    p = _partida(robot)
    x, y = p.pos()
    v = p.crear_vehiculo("sedan", *p.mundo.punto_libre(x + 6, y), 0, "aparcado")
    q = _enemigo(p, *p.mundo.punto_libre(x + 12, y), salud=50)
    _poner(p, "vehiculos_aliados")
    for _ in range(90):
        robot.frames(1)
        if q.muerto:
            break
    assert v.id in p.tr_aliados or q.muerto
    p.truco_alternar("vehiculos_aliados")
    assert not p.tr_aliados


def test_minas_se_compran_se_ponen_y_estallan_con_fuego(robot):
    p = _partida(robot, bomberos_acuden=True)
    j = p.j
    _poner(p, "minas")
    ops = TM.armeria(p, MT.Opcion, lambda a: (lambda: p.dar_arma(a["id"], a.get("balas", 0))), 1.0, lambda: None)
    assert any("Mina incendiaria" in o.texto for o in ops)
    p.dar_arma("mina_incendiaria", 2)
    j.arma = "mina_incendiaria"
    p.atacar()
    minas = p.tru()["minas"]
    assert len(minas) == 1
    robot.frames(40)                                               # se arma
    m = minas[0]
    _enemigo(p, m["x"] + 0.5, m["y"], salud=40)
    robot.frames(3)
    assert not p.tru()["minas"]
    assert p.vc_fuegos                                             # la explosión prende fuego


def test_minas_pegadas_a_un_vehiculo_y_minas_que_buscan_enemigos(robot):
    p = _partida(robot)
    j = p.j
    x, y = p.pos()
    _poner(p, "minas", "minas_vehiculos")
    v = p.crear_vehiculo("sedan", *p.mundo.punto_libre(x + 5, y), 0, "aparcado")
    p.dar_arma("mina_incendiaria", 2)
    j.arma = "mina_incendiaria"
    p.atacar()
    assert p.tru()["minas"][0]["veh"] == v.id
    p.truco_alternar("minas_vehiculos")
    _poner(p, "minas_teletransporte")
    lejos = _enemigo(p, *p.mundo.punto_libre(x + 150, y), salud=30)
    robot.frames(40)
    assert not p.tru()["minas"]
    assert lejos.muerto or lejos.salud < 30


def test_lanzallamas_y_extintor(robot):
    p = _partida(robot, bomberos_acuden=True)
    j = p.j
    x, y = p.pos()
    _poner(p, "armas_incendio", "fuego_propagable")
    p.dar_arma("lanzallamas", 20)
    j.arma = "lanzallamas"
    q = _enemigo(p, x + 3, y, salud=100)
    p.objetivo = q
    p.atacar()
    assert q.salud < 100 and p.vc_fuegos
    p.dar_arma("extintor", 0)
    j.arma = "extintor"
    for f in p.vc_fuegos:
        f["x"], f["y"] = x + 1, y
    for _ in range(6):
        j.t_ataque = 0
        p.atacar()
    assert not p.vc_fuegos
    from juego.combate import ficha_arma, municion_txt
    assert "ninguno" in ficha_arma(p.armas_d["extintor"]).lower()
    assert "descarga" in municion_txt(p.armas_d["extintor"], j.armas["extintor"])


def test_el_fuego_se_extiende_y_quema_los_vehiculos(robot):
    p = _partida(robot, bomberos_acuden=False)
    x, y = p.pos()
    _poner(p, "fuego_propagable")
    TM.prender(p, x + 20, y, "un fuego")
    v = p.crear_vehiculo("sedan", x + 20, y, 0, "aparcado")
    for f in p.vc_fuegos:
        f["t_propaga"] = 0.01
    robot.frames(60)
    assert len(p.vc_fuegos) >= 2
    assert v.ardiendo >= 0 or v.muerto


def test_acciones_sobre_la_gente(robot):
    p = _partida(robot)
    x, y = p.pos()
    _enemigo(p, x + 10, y)
    p.truco_hacer("pacificar")
    assert not any(q.hostil for q in p.personas)
    _enemigo(p, x + 10, y)
    p.truco_hacer("eliminar_hostiles")
    assert not any(q.hostil for q in p.personas)
    MT.SUBMENUS["hacer_aparecer"](p, T.POR_ID["hacer_aparecer"])
    robot.app.pila[-1].opciones[0].ajuste(2)
    _elegir(robot, "Enemigos que te atacan")
    assert sum(1 for q in p.personas if q.hostil) == 3
    _cerrar(robot)
    MT.SUBMENUS["personas_cercanas"](p, T.POR_ID["personas_cercanas"])
    _elegir(robot, "Matón") if any(t.startswith("Matón") for t in _textos(robot)) else robot.tecla(pygame.K_RETURN)
    _elegir(robot, "Derribarla")
    assert any(q.muerto for q in p.personas)
    _cerrar(robot)
    p.truco_hacer("quitar_caidos")
    assert not any(q.muerto for q in p.personas)
    p.personas.append(Persona("civil", x + 5, y, "Ana"))
    p.truco_hacer("despejar_civiles")
    assert not any(q.tipo == "civil" for q in p.personas)


# ====================================================================== vehículos
def test_acciones_de_vehiculos(robot):
    p = _partida(robot)
    x, y = p.pos()
    MT.SUBMENUS["traer_vehiculo"](p, T.POR_ID["traer_vehiculo"])
    _elegir(robot, p.modelos["sedan"]["nombre"])
    v = next(v for v in p.vehiculos if v.modelo["id"] == "sedan")
    assert p.es_mio(v)
    p._subir(v, False, callar=True)
    v.salud = 5
    p.truco_hacer("reparar_vehiculo")
    assert v.salud == v.salud_max
    v.litros = 0
    p.truco_hacer("llenar_combustible")
    assert v.litros > 0
    p.truco_hacer("quitar_averias")
    p.truco_hacer("mejoras_al_maximo")
    MT.SUBMENUS["ajustar_vehiculo"](p, T.POR_ID["ajustar_vehiculo"])
    vm = v.modelo["vel_max"]
    robot.app.pila[-1].opciones[0].ajuste(1)
    assert v.modelo["vel_max"] == vm + 5 and p.modelos["sedan"]["vel_max"] == vm      # solo este
    _cerrar(robot)
    _poner(p, "vehiculo_indestructible", "combustible_infinito")
    p.danar_vehiculo(v, 9999)
    assert v.salud == v.salud_max
    litros = v.litros
    v.vel = 10
    p.gastar_combustible(v, 5)
    assert v.litros == litros
    d = p.j.dinero
    p.truco_hacer("vender_vehiculo")
    assert p.j.dinero > d and p.j.veh is None and v not in p.vehiculos
    otro = p.crear_vehiculo("sedan", *p.mundo.punto_libre(x + 30, y), 0, "aparcado")
    p.objetivo = otro
    p.truco_hacer("hacer_mio")
    assert p.es_mio(otro)
    p.crear_vehiculo("sedan", *p.mundo.punto_libre(x + 40, y), 0, "aparcado")
    p.truco_hacer("limpiar_trafico")
    assert all(p.es_mio(w) or w.tag for w in p.vehiculos)


def test_entrar_en_cualquiera_y_volar(robot):
    p = _partida(robot)
    x, y = p.pos()
    lejos = p.crear_vehiculo("sedan", *p.mundo.punto_libre(x + 120, y), 0, "aparcado")
    lejos.cerrado = True
    _poner(p, "entrar_en_cualquiera")
    p.objetivo = lejos
    p.entrar_salir()
    assert p.j.veh is lejos
    _poner(p, "volar_con_cualquiera")
    robot.frames(2)
    assert lejos.modelo.get("vuela") and not p.modelos["sedan"].get("vuela")
    p.truco_alternar("volar_con_cualquiera")
    robot.frames(2)
    assert not lejos.modelo.get("vuela")


def test_entrar_en_los_sitios_sin_bajarte(robot):
    p = _partida(robot)
    l = next(l for l in p.mundo.lugares.values() if l.tipo == "armeria")
    v = p.crear_vehiculo("sedan", l.x, l.y, 0, None)
    p._subir(v, False, callar=True)
    menus_juego.lugar(p, l)
    assert "Bájate del vehículo" in robot.dicho()
    _poner(p, "edificios_desde_vehiculo")
    menus_juego.lugar(p, l)
    assert isinstance(robot.app.pila[-1], Menu)


def test_piloto_del_gps_para_barcos(robot):
    p = _partida(robot)
    mar = next(m for m in p.mapas.values() if m.tipo == "mar")
    p.cambiar_mapa(mar.id, *mar.punto_libre(mar.ancho / 2, mar.alto / 2))
    barco = next((mo for mo in p.datos["vehiculos"] if mo.get("barco")), None)
    v = p.crear_vehiculo(barco["id"], p.j.x, p.j.y, 0, None)
    p._subir(v, False, callar=True)
    dx, dy = mar.punto_libre(v.x + 60, v.y)
    p.fijar_gps(dx, dy, "Boya", callar=True)
    p.cfg["piloto_gps"] = True
    _poner(p, "piloto_barcos")
    antes = (v.x, v.y)
    robot.frames(30)
    assert (v.x, v.y) != antes


def test_mercado_de_segunda_mano(robot):
    p = _partida(robot)
    l = next(l for l in p.mundo.lugares.values() if l.tipo == "desguace")
    _poner(p, "mercado_vehiculos")
    ops = TM.opciones_mercado(p, l, MT.Opcion, lambda: None)
    assert any(o.texto.startswith("Segunda mano") for o in ops)
    p.j.dinero = 10 ** 7
    n = len(p.vehiculos)
    next(o for o in ops if o.texto.startswith("Segunda mano")).accion()
    assert len(p.vehiculos) == n + 1 and p.es_mio(p.vehiculos[-1])
    p._subir(p.vehiculos[-1], False, callar=True)
    ops = TM.opciones_mercado(p, l, MT.Opcion, lambda: None)
    d = p.j.dinero
    next(o for o in ops if o.texto.startswith("Mercado de segunda mano: vender")).accion()
    assert p.j.dinero > d and any(x.get("de") == "tu" for x in p.tru()["mercado"]["lotes"])


# ====================================================================== mundo y tiempo
def test_ir_al_gps_y_a_un_lugar_y_la_u(robot):
    p = _partida(robot)
    l = next(l for l in p.mundo.lugares.values() if l.tipo == "hospital")
    p.gps_a_lugar(l, callar=True)
    p.truco_hacer("ir_al_gps")
    import math
    assert math.hypot(p.j.x - l.x, p.j.y - l.y) < 15
    otro = next(l for l in p.lugares.values() if l.mapa != p.mundo.id and p.mapas[l.mapa].tipo == "ciudad")
    p.llevarte_a(otro.mapa, otro.x, otro.y)
    assert p.mundo.id == otro.mapa
    _poner(p, "teletransporte_u")
    q = _enemigo(p, *p.mundo.punto_libre(p.j.x + 100, p.j.y))
    p.objetivo = q
    p.tecla_pie(type("E", (), {"key": pygame.K_u, "mod": 0})(), False)
    assert math.hypot(p.j.x - q.x, p.j.y - q.y) < 10


def test_hora_lluvia_dia_y_sucesos(robot):
    p = _partida(robot)
    MT.SUBMENUS["poner_hora"](p, T.POR_ID["poner_hora"])
    robot.app.pila[-1].opciones[0].ajuste(3)
    h = int(p.reloj // 60)
    robot.tecla(pygame.K_RETURN)
    assert int(p.reloj // 60) == (h + 3) % 24
    ll = p.lluvia
    p.truco_hacer("cambiar_lluvia")
    assert p.lluvia != ll
    MT.SUBMENUS["tipo_de_dia"](p, T.POR_ID["tipo_de_dia"])
    _elegir(robot, "Hoy es fiesta")
    assert p.dia_azar["id"] == "fiesta"
    dia = p.dia
    MT.SUBMENUS["pasar_horas"](p, T.POR_ID["pasar_horas"])
    robot.app.pila[-1].opciones[0].ajuste(23)
    robot.tecla(pygame.K_RETURN)
    assert p.dia == dia + 1
    MT.SUBMENUS["provocar_suceso"](p, T.POR_ID["provocar_suceso"])
    _elegir(robot, "Un maletín perdido")
    assert p.evento and p.evento["tipo"] == "maletin"


# ====================================================================== propiedades, bandas y estudios
def test_propiedades_barrios_y_bandas(robot):
    p = _partida(robot)
    p.truco_hacer("conquistar_barrio")
    assert p.mundo.barrio(*p.pos())["id"] in p.j.territorios
    p.truco_hacer("todas_las_propiedades")
    assert any(p.lug(i).tipo == "negocio" for i in p.j.propiedades)
    MT.SUBMENUS["reputacion_bandas"](p, T.POR_ID["reputacion_bandas"])
    robot.app.pila[-1].opciones[0].ajuste(1)
    assert all(v >= 10 for v in p.j.rep_bandas.values())


def test_negocios_a_plazos_personal_y_mejoras_solas(robot):
    p = _partida(robot)
    l = next(l for l in p.lugares.values() if l.tipo == "negocio" and l.get("precio"))
    _poner(p, "negocios_a_plazos", "personal_automatico", "mejoras_automaticas", "negocios_sin_prestigio")
    ops = TM.opciones_negocio(p, l, MT.Opcion, lambda: None)
    ops[0].accion()
    assert l.id in p.j.propiedades and TM.deuda_total(p) > 0
    p.j.dinero, p.j.banco = 10 ** 8, 0
    p.dia_trucos()
    assert TM.deuda_total(p) == 0
    e = p.hon_emp(l)
    assert e["emp"] == p.hon_max_empleados(e)
    assert int(e["nivel"]) >= 1
    p.j.ciudadania = 0
    assert "prestigio" not in p.hon_mejora_motivo(l)


def test_guerras_que_siguen_y_barrios_protegidos(robot):
    p = _partida(robot, guerra_calle=True)
    _poner(p, "guerras_persistentes", "territorios_protegidos")
    b = p.mundo.barrio(*p.pos())
    assert p.empezar_guerra(b)
    p.guerra_retirada(callar=True)
    assert p.tru()["guerra"]["barrio"] == b["id"]
    robot.frames(20)
    assert p.guerra is not None
    p.j.territorios.append("x")
    p.j.amenaza = {"dia": p.dia - 1, "territorio": "x", "banda": "Los Calaveras"}
    from juego import sistemas
    sistemas.sucesos_territorio(p)
    assert "x" in p.j.territorios


def test_estudiar_sin_espera_y_admision_libre(robot):
    p = _partida(robot)
    t = next(t for t in p.datos["titulos"] if not t.get("requiere") and float(t.get("prestigio", 0) or 0) > 0)
    p.j.ciudadania = 0
    assert p.hon_titulo_motivo(t)                                  # sin el truco, sin prestigio no te admiten
    _poner(p, "admision_libre", "estudiar_sin_espera")
    p.j.estrellas = 2
    p.hon()["estudio_dia"] = p.dia
    assert p.hon_titulo_motivo(t) == ""
    p.uni()["hoy"]["clase"] = p.dia
    assert not p.uni_hecho_hoy("clase")


def test_ultima_casa_y_tienda_de_campana(robot):
    p = _partida(robot)
    casa = next(l for l in p.lugares.values() if l.tipo == "casa")
    p.j.propiedades = [casa.id]
    assert "única casa" in p.alquiler_motivo(casa)
    _poner(p, "ultima_casa_y_tienda")
    assert "única casa" not in p.alquiler_motivo(casa)
    assert p.tru()["tienda"]
    p.j.salud = 30
    MT.SUBMENUS["tienda_campana"](p, T.POR_ID["tienda_campana"])
    _elegir(robot, "Descansar")
    assert p.j.salud == p.j.salud_max
    MT.SUBMENUS["tienda_campana"](p, T.POR_ID["tienda_campana"])
    _elegir(robot, "El armario de la tienda")
    assert isinstance(robot.app.pila[-1], Menu)


def test_nueva_partida_conservando_estudios(robot):
    p = _partida(robot)
    _poner(p, "partida_nueva_con_estudios", "crecer_con_bajas")
    p.j.titulos = {"x": {"s": 4, "ok": 1}}
    p.tru()["bajas"] = 3
    menus_juego.escribir_ranura(p, "2")
    menus_juego.partida_mas(robot.app)
    _elegir(robot, menus_juego.texto_ranura("2")[:10])
    q = robot.app.partida
    assert q is not p and q.j.titulos.get("x") and q.trucos_marcada() and q.tru()["bajas"] == 3


# ====================================================================== una ciudad más viva
def test_noticias_periodicos_radio_y_tele(robot):
    p = _partida(robot)
    _poner(p, "noticias_mundo")
    TM.noticia(p, "noticias_fuego", barrio="El Puerto")
    assert any("El Puerto" in t for t in p.trucos_noticias())
    assert any("El Puerto" in t for t in p.vp_noticias())
    l = next(l for l in p.lugares.values() if l.tipo == "periodico")
    menus_juego.lugar(p, l) if p.mundo.id == l.mapa else menus_juego._periodico(p, l)
    _elegir(robot, "Comprar El Faro")
    assert p.tru()["periodicos"] and "El Puerto" in robot.dicho()
    _cerrar(robot)
    MT.SUBMENUS["mis_periodicos"](p, T.POR_ID["mis_periodicos"])
    assert any(t.startswith("El Faro del") for t in _textos(robot))


def test_helicopteros_de_la_prensa_y_medicos(robot):
    p = _partida(robot)
    _poner(p, "helicopteros_prensa", "helicopteros_medicos")
    p.poner_busqueda(3)
    robot.frames(2)
    assert p.tr_prensa is not None
    p.limpiar_busqueda(hablar=False)
    robot.frames(2)
    assert p.tr_prensa is None and p.tru().get("noticias")
    import random
    random.seed(1)
    for _ in range(10):
        TM.medico_aviso(p, *p.pos())
    assert p.tr_medico is not None
    p.tr_medico["t"] = 0.01
    robot.frames(3)
    assert p.tr_medico["estado"] == "posado"
    p.tr_medico["t"] = 0.01
    robot.frames(3)
    assert p.tr_medico is None


def test_la_vida_de_tus_conocidos(robot):
    p = _partida(robot)
    p.j.conocidos = [{"nombre": "Rosa", "genero": "m"}, {"nombre": "Luis", "genero": "h"}]
    _poner(p, "vida_personajes", "negocios_personajes")
    TM.estado_conocido(p, p.j.conocidos[0])["dinero"] = 10 ** 7
    p.dia_trucos()
    st = p.tru()["vida"]["Rosa"]
    assert st["comidas"] == 1 and st["negocio"]
    assert "Rosa" in TM.vida_txt(p, p.j.conocidos[0])
    MT.SUBMENUS["vida_conocidos"](p, T.POR_ID["vida_conocidos"])
    assert any(t.startswith("Rosa") for t in _textos(robot))


# ====================================================================== en línea
def test_en_un_servidor_no_hay_trucos_salvo_que_lo_permita_y_nunca_dinero(robot):
    p = _partida(robot)
    p.en_servidor = True
    p.sv = {"info": {}}
    assert p.trucos_motivo()
    ops = MT.opciones_movil(p)
    assert ops and "no disponibles" in ops[0].texto
    p.sv["info"]["trucos"] = True
    assert not p.trucos_motivo()
    assert p.trucos_motivo(T.POR_ID["dar_dinero"])
    assert not p.trucos_motivo(T.POR_ID["curar"])
    d = p.j.dinero
    p.truco_hacer("dar_dinero")
    assert p.j.dinero == d
    p.en_servidor = False


def test_el_servidor_tiene_su_opcion_y_la_manda_a_los_juegos():
    from servidor import opciones
    o = next(o for o in opciones.OPCIONES if o.clave == "permitir_trucos")
    assert o.defecto == "no"
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "servidor", "nucleo.py"), encoding="utf-8") as f:
        assert '"trucos_nivel"' in f.read()                         # 1.8.3: con su nivel (test_183_foro_fallos.py)


def test_con_amigos_solo_si_quien_abre_lo_permite(robot):
    p = _partida(robot)

    class Red:
        conectado = True
    p.red = Red()
    p._trucos_anfitrion = False
    assert p.trucos_motivo()
    p._trucos_anfitrion = True
    assert not p.trucos_motivo(T.POR_ID["curar"])
    assert p.trucos_motivo(T.POR_ID["poner_hora"])                 # lo que cambia el mundo de todos, no
    p.red = None


# ====================================================================== editor, sonidos y traducciones
def test_el_editor_tiene_las_secciones_de_los_trucos():
    from editor import esquema
    claves = [s[0] for s in esquema.SECCIONES]
    for k in ("ajustes_trucos", "categorias_trucos", "trucos", "armas_trucos"):
        assert k in claves, k
    campos = {c["k"] for c in esquema.ESQUEMAS["truco"]["campos"]}
    assert {"id", "categoria", "nombre", "ayuda", "cantidad", "donde", "disponible"} <= campos


def test_los_sonidos_de_los_trucos_estan_en_todos_los_packs():
    from juego import catalogo_sonidos, sintesis
    nuevos = ("truco_activar", "truco_desactivar", "truco_accion", "teletransporte", "extintor", "lanzallamas", "mina_colocar", "mina_armada", "fuego_propaga")
    nombres = {n for g in catalogo_sonidos.SONIDOS.values() for n, *_ in g}
    for n in nuevos:
        assert n in nombres, n
        for pack in ("por_defecto", "alternativo", "envolvente", "realista", "retro"):
            assert sintesis.archivos_de(os.path.join(rutas.PACKS, pack)).get(n) or os.path.exists(os.path.join(rutas.PACKS, pack, n + sintesis.FORMATO)), (pack, n)
        assert os.path.exists(os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack", n + sintesis.FORMATO)), n


def test_los_textos_estan_traducidos_a_los_cinco_idiomas():
    datos = M.cargar_datos(con_mods=False, traducir=False)
    textos = [t["nombre"] for t in datos["trucos"]] + [t["ayuda"] for t in datos["trucos"]] + [c["nombre"] for c in datos["categorias_trucos"]]
    for cod in ("en", "pt", "ru", "vi", "pl", "zh", "de"):
        with open(os.path.join(rutas.base(), "data", "idiomas", cod, "textos.json"), encoding="utf-8") as f:
            cat = json.load(f)["textos"]
        faltan = [t for t in textos if t not in cat]
        assert not faltan, (cod, faltan[:3])
        for t in ("Permitir trucos", "Trucos", "Esta partida queda marcada con trucos: desde ahora no gana logros."):
            assert t in cat, (cod, t)


def test_en_ingles_el_menu_de_trucos_sale_traducido(robot):
    _partida(robot)
    for cod, sale in (("en", "Allow cheats"), ("ru", "Разрешить читы")):
        assert i18n.en_idioma("Permitir trucos", cod) == sale
    assert i18n.en_idioma("Trucos", "en") == "Cheats"


def test_la_u_sin_nada_fijado_ni_gps_lo_dice_y_no_cierra_el_juego(robot):
    """Foro, 1.8.2: con el truco de la U y sin nada fijado con la Q ni destino en el GPS, el juego se cerraba."""
    p = _partida(robot)
    _poner(p, "teletransporte_u")
    p.objetivo = None
    p.gps = None
    assert p.truco("teletransporte_u")
    assert p.truco_u() is True
    assert "No tienes nada fijado" in robot.dicho()
