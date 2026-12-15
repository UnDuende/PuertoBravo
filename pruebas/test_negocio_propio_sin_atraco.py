"""Un negocio tuyo que era de un rival (el restaurante del Grupo Belmonte, por ejemplo) se comporta como tuyo: su menú ya
no ofrece atracarlo, destrozarlo ni sabotear los camiones de la empresa, y si se intenta por otra vía, se dice que es tuyo.
Vale igual comprado, tomado a la fuerza o del imperio del crimen (venta_lugares.es_tuyo; foro, mensajes 1282 y 1283)."""
from juego import bolsa, menus_imperio, menus_juego, venta_lugares
from juego.menus import Menu
from ayudas import partida, texto


def _en(p, l):
    if p.j.veh:
        p.salir_vehiculo(forzado=True)
    if l.mapa != p.mundo.id:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = p.mundo.punto_libre(l.x + 2.0, l.y)


def _textos_lugar(robot, p, l):
    _en(p, l)
    menus_juego.lugar(p, l)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()[-300:]
    t = [texto(o) for o in m.opciones]
    robot.app.cerrar(m)
    return t


def _de_belmonte(p):
    """Un local del Grupo Belmonte con caja que atracar."""
    return next(p.lugares[i] for i in bolsa.EMPRESAS["belmonte"]["locales"] if i in p.lugares and p.local_atracable(p.lugares[i]))


def test_el_negocio_de_un_rival_se_atraca_y_el_tuyo_no(robot):
    p = partida(robot)
    p.dar_arma("pistola", 50)
    p.j.arma = "pistola"
    l = _de_belmonte(p)
    antes = _textos_lugar(robot, p, l)
    assert any(t.startswith(("Atracar este local", "Atracar la tienda")) for t in antes), antes
    assert any(t.startswith("Destrozar el local") for t in antes), antes
    p.j.propiedades.append(l.id)                                  # ahora es tuyo
    ahora = _textos_lugar(robot, p, l)
    assert not any(t.startswith(("Atracar", "Destrozar el local", "Sabotear un camión", "Preparar el golpe")) for t in ahora), ahora
    assert not p.local_atracable(l)
    assert "es tuyo" in p.atraco_motivo(l)
    ok, motivo = p.destrozar_local(l)
    assert not ok and "es tuyo" in motivo


def test_tomado_a_la_fuerza_o_del_imperio_tambien_es_tuyo(robot):
    p = partida(robot)
    l = _de_belmonte(p)
    assert not venta_lugares.es_tuyo(p, l)
    p.j.locales[l.id] = {"modo": "tributo", "dueno": "Octavio", "dia": p.dia}
    assert venta_lugares.es_tuyo(p, l) and not p.local_atracable(l)
    p.j.locales.pop(l.id)
    p.imp()["locales"].append(l.id)
    assert venta_lugares.es_tuyo(p, l)
    m = Menu(robot.app, "Prueba", [])
    robot.app.abrir(m)
    menus_imperio.opciones_lugar(p, l, m)
    assert not any("Sabotear" in texto(o) or "Destrozar" in texto(o) for o in m.opciones)
