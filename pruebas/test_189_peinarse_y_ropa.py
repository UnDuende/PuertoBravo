"""Dos avisos de jugadores (foro, 1.8.9), con protagonista hombre y mujer:

- Peinarse: se podía ir a hacerse las uñas o depilarse, pero no peinarse, y luego te decían que ibas hecho un desastre.
  Ahora el pelo revuelto (al dormir; con realista, también la lluvia, el casco y el mar) se arregla con un peine en el baño
  de casa, al vestirte, en el hotel y en el gimnasio, y en la peluquería hay «Lavar y peinar» y «Un repaso a tu corte de
  siempre».
- La ropa vieja: te decían que tu ropa estaba muy gastada, pero la tienda no te dejaba comprar otra igual («ya es tuyo: te
  lo pones gratis») ni te podías deshacer de la vieja. Ahora se compra nueva, se zurce en casa, se arregla en la sastrería,
  se tira o se dona.
"""
import pygame
import pytest

from juego import menus_juego, sistemas, vestuario, vida_protagonista as V, vida_sigue as VS
from juego.ciudad_viva import Escena
from juego.menus import Menu
from pruebas.ayudas import al_juego, elegir, partida, texto
from pruebas.ayudas.menus import cambiar_opcion, textos_del_menu


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    robot.frames(1)
    return l


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def _vivir(robot, tope=60):
    for _ in range(tope):
        if isinstance(robot.app.pila[-1], Escena):
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
            continue
        return
    raise AssertionError("La escena no acaba")


def _bano(robot, p):
    casa = p.lugares["casa_abuela"]
    interior = sistemas.Interior(p, casa, {"descansar": lambda: None, "garaje": lambda: None})
    robot.app.abrir(interior)
    interior.i = next(k for k, h in enumerate(interior.habitaciones) if h[2] == "bano")
    robot.tecla(pygame.K_RETURN)
    assert robot.app.pila[-1].titulo == "El baño"
    return interior


# ====================================================================== peinarse
@pytest.mark.parametrize("genero", ["h", "m"])
def test_aviso_del_foro_al_levantarte_vas_despeinado_y_en_casa_te_peinas(robot, genero):
    p = partida(robot)
    p.j.genero = genero
    assert not p.sis.peinado.despeinado()
    p.pasar_horas(8, dormir=True)
    assert p.sis.peinado.despeinado()
    assert "pelo revuelto" in p.vp_aspecto_txt() and "pelo revuelto" in p.vp_aspecto_corto()
    assert p.vp_impresion("entrevista")[0] < 0
    assert "Péinate" in robot.dicho()                            # la primera vez se dice dónde se arregla
    assert p.vp_entrevista({})[0] is False                      # nunca te cierra una puerta
    interior = _bano(robot, p)
    assert "Peinarte, que llevas el pelo revuelto" in _textos(robot)
    elegir(robot, "Peinarte")
    assert not p.sis.peinado.despeinado() and "pelo revuelto" not in p.vp_aspecto_txt()
    assert "peine" in robot.dicho().lower() or "cepillo" in robot.dicho().lower()
    robot.app.cerrar(robot.app.pila[-1])
    robot.app.cerrar(interior)
    # una siesta corta no despeina; otra noche, sí
    p.pasar_horas(1, dormir=True)
    assert not p.sis.peinado.despeinado()
    p.pasar_horas(7, dormir=True)
    assert p.sis.peinado.despeinado()


def test_al_vestirte_en_casa_tambien_te_peinas(robot):
    p = partida(robot)
    p.vp()["despeinado"] = "dormir"
    vestuario.menu_vestirte(p, p.lugares["casa_abuela"])
    elegir(robot, "Peinarte")
    assert not p.sis.peinado.despeinado()
    al_juego(robot)


@pytest.mark.parametrize("genero", ["h", "m"])
def test_en_la_peluqueria_lavar_y_peinar_y_un_repaso_al_corte_de_siempre(robot, genero):
    p = partida(robot, dinero=500)
    p.j.genero = genero
    l = _ir(robot, p, "ropa_pb")
    est = V.de_lista(V.ESTUDIOS, "peluqueria_carmela")
    menus_juego.lugar(p, l)
    elegir(robot, est["nombre"] + ": cortarte el pelo, peinarte")
    assert any(t.startswith("Lavar y peinar") for t in _textos(robot))
    # lavar y peinar: paga, quita el pelo revuelto y aguanta una noche
    p.vp()["despeinado"] = "lluvia"
    antes = p.j.dinero
    elegir(robot, "Lavar y peinar")
    _vivir(robot)
    precio = V.precio_de({"precio": V.AJ("peinado_precio")}, est)
    assert precio > 0 and p.j.dinero == antes - precio
    assert not p.sis.peinado.despeinado() and p.sis.peinado.salon_vigente()
    p.pasar_horas(8, dormir=True)
    assert not p.sis.peinado.despeinado()                       # la primera noche aguanta
    p.pasar_horas(8, dormir=True)
    assert p.sis.peinado.despeinado()                           # la segunda, ya no
    # el pelo de siempre ha crecido: un repaso lo deja como recién cortado sin cambiar de estilo
    p.vp()["pelo_dia"] = p.dia - 100
    assert p.vp_pelo_fase() == 2 and "sin arreglar" in p.vp_aspecto_txt()
    antes = p.j.dinero
    while not isinstance(robot.app.pila[-1], Menu) or not any(t.startswith("Un repaso") for t in _textos(robot)):
        robot.app.cerrar(robot.app.pila[-1])
        menus_juego.lugar(p, l)
        elegir(robot, est["nombre"] + ": cortarte el pelo, peinarte")
    elegir(robot, "Un repaso a tu corte de siempre")
    _vivir(robot)
    assert p.j.dinero == antes - V.precio_de({"precio": V.AJ("repaso_precio")}, est)
    assert p.vp_pelo_fase() == 0 and p.vp()["pelo"] == "" and not p.sis.peinado.despeinado()
    al_juego(robot)


def test_con_realista_la_lluvia_el_casco_y_el_mar_despeinan_y_con_suave_no(robot):
    p = partida(robot)
    pe = p.sis.peinado
    p.lluvia = True
    for paso in range(30):                                       # andando bajo la lluvia
        p.j.x += 3
        pe._al_tiempo(1)
    assert not pe.despeinado()                                   # con suave, que es lo de serie, no
    pe.al_subir_con_casco()
    pe._al_tiempo(1)
    pe.al_mojarse()
    assert not pe.despeinado()
    p.cfg["peinarse"] = "realista"
    for paso in range(30):
        p.j.x += 3
        pe._al_tiempo(1)
    assert pe.despeinado() and p.vp()["despeinado"] == "lluvia" and "peluquería" in robot.dicho()
    pe.peinarse()
    pe.al_subir_con_casco()
    pe._al_tiempo(1)
    assert p.vp()["despeinado"] == "casco"
    pe.peinarse()
    pe.al_mojarse()
    assert p.vp()["despeinado"] == "mar"


def test_con_no_el_pelo_no_se_revuelve(robot):
    p = partida(robot, peinarse="no")
    p.pasar_horas(8, dormir=True)
    assert not p.sis.peinado.despeinado() and "revuelto" not in p.vp_aspecto_txt()


def test_la_opcion_esta_en_opciones_con_su_ayuda(robot):
    c = cambiar_opcion(robot, "peinarse")
    assert c.antes == "suave" and "Peinarte es gratis" in c.ayuda and "Lavar y peinar" in c.ayuda
    c = cambiar_opcion(robot, "ropa_arreglos")
    assert c.antes is True and "zurce" in c.ayuda
    todo = textos_del_menu(robot)
    assert "El pelo revuelto: peinarte" in todo and "Arreglar la ropa gastada" in todo


# ====================================================================== la ropa vieja
def _ropa_gastada(p, g=90.0):
    v = vestuario.vestuario(p)
    pr = next(x for x in vestuario._datos(p, "prendas") if x.get("precio") and vestuario.grada.en_tienda(x, p.lugares["ropa_pb"])
              and not vestuario.grada.es_de_aficion(x))
    nombre = pr["nombre"].lower()
    if nombre not in v["prendas"]:
        v["prendas"].append(nombre)
    p.mv()["ropa"][nombre] = {"m": {}, "g": g}
    return pr, nombre


@pytest.mark.parametrize("genero", ["h", "m"])
def test_aviso_del_foro_la_ropa_gastada_se_compra_nueva_en_la_tienda(robot, genero):
    p = partida(robot, dinero=2000)
    p.j.genero = genero
    pr, nombre = _ropa_gastada(p)
    p.j.ropa = nombre
    p.mv()["ropa"][nombre]["g"] = VS.AJR("gastada") - 1
    p.dia_vida_sigue()
    assert "Zúrcela" in robot.dicho() and "tienda de ropa" in robot.dicho()      # el aviso dice dónde se arregla
    l = _ir(robot, p, "ropa_pb")
    menus_juego.lugar(p, l)
    estilo = vestuario.ESTILOS[pr.get("estilo", "calle")] if pr.get("estilo", "calle") in vestuario.ESTILOS else None
    elegir(robot, "Ropa " + estilo if estilo else "Otra ropa")
    op = next(t for t in _textos(robot) if t.startswith(pr["nombre"] + ":"))
    assert "comprar nueva" in op
    antes = p.j.dinero
    elegir(robot, pr["nombre"] + ":")
    assert robot.app.pila[-1].titulo.startswith(pr["nombre"])
    elegir(robot, "Comprar una nueva")
    assert p.j.dinero == antes - int(pr["precio"]) and p.sis.ropa_usada.desgaste(nombre) == 0
    assert p.j.ropa == nombre and "Estrenas" in robot.dicho()
    assert "comprar nueva" not in next(t for t in _textos(robot) if t.startswith(pr["nombre"] + ":"))
    al_juego(robot)


def test_en_casa_se_zurce_y_se_tira_lo_que_no_llevas_puesto(robot):
    p = partida(robot)
    pr, nombre = _ropa_gastada(p)
    otra = next(x["nombre"].lower() for x in vestuario._datos(p, "prendas") if x["nombre"].lower() != nombre)
    vestuario.vestuario(p)["prendas"].append(otra)
    p.j.ropa = nombre
    hora = p.dia * 1440 + p.reloj
    vestuario.menu_vestirte(p, p.lugares["casa_abuela"])
    elegir(robot, "Arreglar o deshacerte de tu ropa")
    elegir(robot, pr["nombre"])
    elegir(robot, "Zurcir tú")
    g = p.sis.ropa_usada.desgaste(nombre)
    assert VS.AJR("zurcir_minimo") <= g < 90 and p.dia * 1440 + p.reloj > hora
    assert g < VS.AJR("gastada") and "gastada" not in p.vs_ropa_txt()
    elegir(robot, "Tirar a la basura")                           # la llevas puesta: no
    assert nombre in vestuario.vestuario(p)["prendas"] and "puesto" in robot.dicho()
    robot.app.cerrar(robot.app.pila[-1])
    elegir(robot, vestuario.prenda(p, otra)["nombre"])
    elegir(robot, "Tirar a la basura")
    assert otra not in vestuario.vestuario(p)["prendas"] and "basura" in robot.dicho()
    al_juego(robot)


def test_se_dona_en_el_comedor_social_y_se_arregla_en_la_sastreria(robot):
    p = partida(robot, dinero=1000)
    pr, nombre = _ropa_gastada(p)
    otra = next(x["nombre"].lower() for x in vestuario._datos(p, "prendas") if x["nombre"].lower() != nombre)
    vestuario.vestuario(p)["prendas"].append(otra)
    p.j.ropa = otra
    # la sastrería
    l = _ir(robot, p, "sl_ropa")
    menus_juego.lugar(p, l)
    elegir(robot, "Arreglos de costura")
    precio = p.sis.ropa_usada.precio_arreglo(nombre)
    antes = p.j.dinero
    elegir(robot, pr["nombre"])
    assert p.j.dinero == antes - precio and p.sis.ropa_usada.desgaste(nombre) == max(VS.AJR("arreglo_minimo"), 90 - VS.AJR("arreglo_sastre"))
    al_juego(robot)
    # el comedor social
    animo = p.j.animo
    l = _ir(robot, p, "comedor_social")
    menus_juego.lugar(p, l)
    elegir(robot, "Donar ropa que ya no usas")
    assert not any(t.startswith(vestuario.prenda(p, otra)["nombre"]) for t in _textos(robot))      # lo puesto no se dona
    elegir(robot, pr["nombre"])
    assert nombre not in vestuario.vestuario(p)["prendas"] and p.j.animo > animo
    al_juego(robot)


def test_en_un_servidor_no_hay_nada_de_esto(robot):
    p = partida(robot)
    p.en_servidor = True
    try:
        assert p.sis.ropa_usada.opciones_lugar(p.lugares["comedor_social"]) == [] and p.sis.ropa_usada.opcion_casa() == []
    finally:
        p.en_servidor = False


def test_la_ropa_que_se_les_queda_pequena_a_los_hijos_se_dona(robot):
    from juego import ropa_hijos as R
    from test_183_familia_peligro import _pareja, _partida
    p = _partida(robot)
    _pareja(p)
    h = p.fam_nacer("Vega", sexo="m", via="parto", pareja=p.j.pareja)
    s = p.sis.ropa_hijos
    s.comprar(h, R.prenda("pelele"))
    assert p.sis.ropa_usada.ropa_pequena_hijos() == []            # aún es de su edad: no se ofrece
    s._al_dia()
    h["nacio"] -= p._fam_duracion(p.fam_etapa(h)) + 2              # crece
    s._al_dia()
    assert "comedor social" in robot.dicho()                      # el aviso dice dónde se dona
    assert [i for _, x in p.sis.ropa_usada.ropa_pequena_hijos() for i in x] == ["pelele"]
    l = _ir(robot, p, "comedor_social")
    menus_juego.lugar(p, l)
    elegir(robot, "Donar ropa que ya no usas")
    elegir(robot, "La ropa que se les ha quedado pequeña")
    assert "pelele" not in s.ropa(h)["armario"] and p.sis.ropa_usada.ropa_pequena_hijos() == []
    al_juego(robot)
