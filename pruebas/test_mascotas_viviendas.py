"""Tus animales, cada uno en su casa (foro, mensaje 1327): mascotas_hogar.py, perros_guardia.py y menus_animales.py.

1. El fallo: con varias casas, el perro que dejabas en una aparecía en cualquier otra (también en otra localidad) y el
   gato salía en todas, también en la que tenías alquilada a un inquilino. Ahora cada uno está en la suya.
2. Al alquilar o vender la casa de un animal, se pregunta adónde va (o va solo a otra), y en el móvil «Tus animales»
   dice dónde está cada uno y lo cambia de casa.
3. Varios perros que guardan tus sitios, ladran, muerden y defienden; el rastreo de personas; el vecino que los cuida.
"""
import random

from ayudas.menus import cambiar_opcion
from juego import alquiler, menus_lugar, perros, perros_guardia as PG, venta_casa
from juego.entidades import Persona


def _casas(p, n):
    """n casas tuyas: la de la abuela y otras, de la misma localidad o de otras."""
    otras = [l for l in p.lugares.values() if l.tipo == "casa" and l.id != "casa_abuela"]
    aqui = [l for l in otras if l.mapa == p.mundo.id]
    fuera = [l for l in otras if l.mapa != p.mundo.id]
    elegidas = [p.lugares["casa_abuela"]] + (aqui + fuera)[:n - 1]
    for l in elegidas:
        if l.id not in p.j.propiedades:
            p.j.propiedades.append(l.id)
    return elegidas


def _textos(robot):
    return [str(o.texto) for o in robot.app.pila[-1].opciones]


def _cerrar(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.cerrar(robot.app.pila[-1])


def _con_perro(p, nombre="Rufo"):
    p.j.perro = nombre
    perros.al_adoptar(p, "pastor_aleman", "h")
    p.j.perro_confianza = 100.0
    if p.perro() is None:
        p.crear_perro()


# ====================================================================== 1. el fallo: cada uno en su casa
def test_el_perro_espera_en_la_casa_donde_lo_dejaste_y_no_en_otra(robot):
    p = robot.nueva_partida()
    a, b = _casas(p, 2)
    _con_perro(p)
    menus_lugar.lugar(p, a)
    o = next(o for o in robot.app.pila[-1].opciones if str(o.texto).startswith("Dejar a Rufo en casa"))
    o.accion()
    _cerrar(robot)
    assert p.j.perro_en_casa and p.j.mascotas_mas.perro_casa == a.id
    menus_lugar.lugar(p, b)                                      # la otra casa: no está allí
    assert not any("te espera en casa" in t for t in _textos(robot)), _textos(robot)
    _cerrar(robot)
    menus_lugar.lugar(p, a)                                      # en la suya, sí
    assert any("Rufo te espera en casa" in t for t in _textos(robot))
    _cerrar(robot)
    assert a.nombre in p.perro_txt()
    # aunque cambies de localidad, sigue en la suya
    otra = next((m for m in p.mapas.values() if m.id != p.mundo.id and m.tipo == "ciudad"), None)
    if otra is not None:
        p.cambiar_mapa(otra.id, *otra.punto_libre(10, 10))
        robot.frames(2)
        assert p.sis.mascotas.casa_perro() is a


def test_el_gato_vive_en_su_casa_y_no_sale_en_la_alquilada(robot):
    p = robot.nueva_partida()
    a, b, c = _casas(p, 3)
    p.j.mascotas_mas.gato = {"nombre": "Mishi", "vinculo": 50, "hambre": 0, "casa": a.id, "sexo": "m"}
    assert any("Mishi" in str(o.texto) for o in p.sis.mascotas.opciones_lugar(a))
    assert not any("Mishi" in str(o.texto) for o in p.sis.mascotas.opciones_lugar(b))
    # alquilarla: con «preguntar», eliges adónde se muda antes de firmar
    p.app.cfg["animales_traslado"] = "preguntar"
    op = alquiler.opciones_casa(p, a, menus_lugar.Menu, menus_lugar.Opcion, lambda: None)[0]
    op.accion()
    si = next(o for o in robot.app.pila[-1].opciones if str(o.texto).startswith("Sí, alquilarla"))
    si.accion()
    m = robot.app.pila[-1]
    assert "Mishi" in m.titulo and "se muda" in m.titulo, m.titulo
    o = next(o for o in m.opciones if str(o.texto) == p.nombre_lugar(c))
    o.accion()
    assert p.alquilada(a.id) and p.j.mascotas_mas.gato["casa"] == c.id
    assert "Mishi" in robot.dicho() and p.nombre_lugar(c) in robot.dicho()
    _cerrar(robot)
    # en la alquilada ya no está, ni aunque llames a la puerta
    assert not any("Mishi" in str(o.texto) for o in p.sis.mascotas.opciones_lugar(a))
    assert any("Mishi" in str(o.texto) for o in p.sis.mascotas.opciones_lugar(c))


def test_alquilar_con_traslado_solo_lo_lleva_y_lo_dice(robot):
    p = robot.nueva_partida()
    a, b = _casas(p, 2)
    _con_perro(p)
    p.mandar_perro_a_casa(a)
    p.app.cfg["animales_traslado"] = "solo"
    p.j.alquiladas[a.id] = {"desde": p.dia, "renta": 30, "inquilino": "una pareja", "cobrado": 0}
    robot.frames(2)                                              # revisar() lo ve al pasar el tiempo
    assert p.j.mascotas_mas.perro_casa == b.id
    assert "Rufo" in robot.dicho() and p.nombre_lugar(b) in robot.dicho()


def test_al_vender_la_casa_se_va_con_tus_cosas(robot):
    p = robot.nueva_partida()
    a, b = _casas(p, 2)
    p.app.cfg["venta_casas"] = "normal"
    p.j.mascotas_mas.gato = {"nombre": "Tizón", "vinculo": 50, "hambre": 0, "casa": b.id}
    t = venta_casa.vender(p, b, a)
    assert t and "Tizón" in t and p.j.mascotas_mas.gato["casa"] == a.id


def test_una_partida_de_antes_los_deja_donde_estaban_y_ya_no_se_mueven(robot):
    p = robot.nueva_partida()
    a, b = _casas(p, 2)
    st = p.j.mascotas_mas
    st.gato = {"nombre": "Luna", "vinculo": 40, "hambre": 0}     # sin «casa», como se guardaba antes
    p.j.perro, p.j.perro_en_casa, st.perro_casa = "Toby", True, ""
    casa = p.sis.mascotas.casa_perro()
    assert casa is not None and casa.mapa == p.mundo.id
    robot.frames(2)
    assert st.gato["casa"] and st.perro_casa == casa.id
    guardada = st.gato["casa"]
    p.j.x += 300                                                 # te vas lejos: siguen donde estaban
    robot.frames(2)
    assert st.gato["casa"] == guardada and st.perro_casa == casa.id


def test_sin_casa_el_gato_va_a_la_protectora_y_el_perro_vuelve_contigo(robot):
    p = robot.nueva_partida()
    a, = _casas(p, 1)
    _con_perro(p)
    p.mandar_perro_a_casa(a)
    p.j.mascotas_mas.gato = {"nombre": "Mishi", "vinculo": 50, "hambre": 0, "casa": a.id}
    p.j.propiedades.remove(a.id)
    robot.frames(2)
    assert p.j.mascotas_mas.gato["casa"] == "" and not p.j.perro_en_casa and p.perro() is not None
    assert "protectora" in robot.dicho()


# ====================================================================== 2. el móvil: dónde está cada uno
def test_tus_animales_en_el_movil_dice_donde_estan_y_los_cambia_de_casa(robot):
    p = robot.nueva_partida()
    a, b = _casas(p, 2)
    p.j.dinero = 1000
    p.j.mascotas_mas.gato = {"nombre": "Mishi", "vinculo": 50, "hambre": 0, "casa": a.id}
    op = p.sis.mascotas.opcion_movil()
    assert op
    op[0].accion()
    m = robot.app.pila[-1]
    o = next(o for o in m.opciones if "Mishi" in str(o.texto))
    assert a.nombre in str(o.texto)
    o.accion()
    elegir = robot.app.pila[-1]
    next(x for x in elegir.opciones if str(x.texto) == p.nombre_lugar(b)).accion()
    assert p.j.mascotas_mas.gato["casa"] == b.id and p.j.dinero == 1000 - 15
    assert "Mishi se muda" in robot.dicho()
    _cerrar(robot)


# ====================================================================== 3. guardar, varios perros, rastreo y vecino
def test_un_perro_que_guarda_la_casa_espanta_al_ladron_y_avisa_al_movil(robot, monkeypatch):
    p = robot.nueva_partida()
    a, = _casas(p, 1)
    PG.adoptar(p, "Sombra", "rottweiler", "m")
    f = PG.lista(p)[0]
    assert f["puesto"] == {"tipo": "lugar", "id": a.id}
    f["adiestra"] = 80.0
    monkeypatch.setattr(random, "random", lambda: 0.0)          # todo sale: lo impide y, guardián fuerte y adiestrado, lo mata
    antes = len(p.sis.movil.st().notifs)
    assert p.sis.mascotas.repele("lugar", a.id)
    robot.frames(40)
    assert "Sombra" in robot.dicho() and "no se ha levantado" in robot.dicho()
    assert len(p.sis.movil.st().notifs) > antes and "Sombra" in p.sis.movil.st().notifs[-1]["t"]
    p.app.cfg["perros_guardan"] = "ladra"                        # solo ladran: nunca hieren
    assert p.sis.mascotas.repele("lugar", a.id)
    robot.frames(40)
    assert "ha ladrado tanto" in robot.dicho()
    p.app.cfg["perros_guardan"] = "no"
    assert not p.sis.mascotas.repele("lugar", a.id)
    p.app.cfg["perros_guardan"] = "normal"
    f["hambre"] = 95.0                                           # con hambre no guarda
    assert not p.sis.mascotas.repele("lugar", a.id)


def test_un_robo_en_casa_lo_para_el_perro(robot, monkeypatch):
    p = robot.nueva_partida()
    a, = _casas(p, 1)
    PG.adoptar(p, "Sombra", "rottweiler", "m")
    p.almacen(a.id)["dinero"] = 1000
    llamadas = []
    monkeypatch.setattr(type(p), "_robo_casa", lambda self, cid: llamadas.append(cid) or "")
    monkeypatch.setattr(random, "random", lambda: 0.0)
    assert p.capo_activo()
    p.dia_capo()
    robot.frames(40)
    assert a.id not in llamadas and "Sombra" in robot.dicho()
    p.app.cfg["perros_guardan"] = "no"                           # sin perros que guarden, entran
    p.dia_capo()
    assert a.id in llamadas


def test_el_perro_suma_a_la_defensa_de_tu_barrio(robot):
    p = robot.nueva_partida()
    bid = p.mundo.barrios[0]["id"]
    p.j.territorios.append(bid)
    antes = p.rec_defensa(bid)
    PG.lista(p).append(PG.nuevo("Rayo", "mastin", "h", {"tipo": "barrio", "id": bid}))
    assert p.rec_defensa(bid) > antes or antes >= 100
    assert "Rayo" in p.sis.mascotas.aviso("barrio", bid)


def test_varios_perros_te_llevas_a_otro_y_el_tuyo_se_queda_guardando(robot):
    p = robot.nueva_partida()
    a, = _casas(p, 1)
    _con_perro(p)
    PG.adoptar(p, "Nube", "beagle", "m")
    assert PG.total(p) == 2
    t = PG.llevar_contigo(p, PG.lista(p)[0])
    assert p.j.perro == "Nube" and p.j.perro_raza == "beagle" and p.j.mascotas_mas.perro_sexo == "m"
    assert PG.lista(p)[0]["nombre"] == "Rufo" and "Rufo se queda guardando" in t
    assert p.perro() is not None and p.perro().nombre == "Nube"
    p.app.cfg["perros_max"] = 1
    assert not p.sis.mascotas.cabe_otro_perro()
    p.app.cfg["perros_max"] = 3
    assert p.sis.mascotas.cabe_otro_perro()


def test_el_perro_rastrea_a_uno_de_los_tuyos_herido(robot):
    p = robot.nueva_partida()
    _con_perro(p, "Toby")
    p.j.perro_raza = "beagle"
    p.personas = [q for q in p.personas if q.tipo == "perro"]
    p.objetos = [o for o in p.objetos if o.tipo not in PG.RASTREO_OBJETOS and not isinstance(o.tag, dict)]
    x, y = p.pos()
    herido = Persona("aliado", x + 30, y, "Paco")
    herido.salud = 10
    p.personas.append(herido)
    hay = PG.candidatos(p)
    assert any("Paco" in c[1] for c in hay)
    p.sis.mascotas.rastrear()
    assert "Paco" in robot.dicho() and p.gps is not None
    p.app.cfg["perro_rastreo"] = "no"
    p.sis.mascotas.rastrear()
    assert "desactivado" in robot.dicho()


def test_el_vecino_da_de_comer_a_tus_animales_y_cobra_cada_dia(robot):
    p = robot.nueva_partida()
    a, = _casas(p, 1)
    st = p.j.mascotas_mas
    st.gato = {"nombre": "Mishi", "vinculo": 50, "hambre": 0, "casa": a.id}
    PG.adoptar(p, "Sombra", "rottweiler", "m")
    p.j.dinero, p.j.banco = 100, 0
    from juego import mascotas_hogar as H
    assert "Mishi" not in H.contratar_vecino(p) and st.vecino
    p.sis.mascotas._al_dia(p.dia + 1)
    assert st.gato["hambre"] == 0 and PG.lista(p)[0]["hambre"] == 0 and p.j.dinero == 80
    p.j.dinero = 0
    p.sis.mascotas._al_dia(p.dia + 2)
    assert not st.vecino and "deja de cuidar" in robot.dicho()
    p.sis.mascotas._al_dia(p.dia + 3)                            # sin vecino, el gato y el perro que guarda pasan hambre
    assert st.gato["hambre"] > 0 and PG.lista(p)[0]["hambre"] > 0


def test_las_opciones_estan_en_el_menu(robot):
    for clave in ("animales_traslado", "perros_max", "perros_guardan", "perro_rastreo", "vecino_animales"):
        r = cambiar_opcion(robot, clave, con={"mascotas_mas": True})
        assert r.antes != r.despues


def test_en_la_protectora_otro_perro_y_el_sexo(robot):
    p = robot.nueva_partida()
    _casas(p, 1)
    _con_perro(p)
    p.j.dinero = 5000
    ops = p.sis.mascotas.opciones_protectora(menus_lugar.Opcion)
    o = next(o for o in ops if str(o.texto).startswith("Adoptar otro perro"))
    o.accion()
    m = robot.app.pila[-1]
    elegido = m.opciones[0]
    assert "macho" in str(elegido.texto) or "hembra" in str(elegido.texto)
    elegido.accion()
    assert len(PG.lista(p)) == 1 and PG.lista(p)[0]["sexo"] in ("h", "m")
    _cerrar(robot)
