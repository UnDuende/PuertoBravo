"""La parcela del campo en un servidor en línea (1.8.8, contenido.py).

Sin conexión la parcela se alquila y se vende como siempre. En un servidor con la capacidad «vida» encendida
(tabla de contenido_en_linea.json, sistema parcela_campo) también: el alquiler y las demás labores son privados
y la venta de la cosecha se justifica con contenido.ingreso(p, "vida", ...) para que el servidor la audite.
En un servidor que la tiene apagada, la parcela lo dice con su motivo y no cobra ni paga nada.

Cubre: parcela_campo, trabajos_mundo, contenido_en_linea."""
import io
import json
import os

from juego import config, contenido, menus_trabajos_mundo as MT, rutas, trabajos_mundo as TM_
from juego.menus import Menu, Opcion
from servidor import contenido as SC

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _datos():
    with io.open(os.path.join(rutas.DATOS, "contenido_en_linea.json"), encoding="utf-8") as f:
        return json.load(f)


def _perfil(nombre):
    m = SC.matriz_de({"perfil_contenido": nombre})
    return {"v": 1, "perfil": nombre, "nivel": SC.nivel_de(m), "sis": m, "limites": {}}


def _partida(robot):
    p = robot.nueva_partida()
    for k, v in dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada").items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    p.lluvia = False
    return p


def _campo():
    from juego import trabajos_mundo as TM
    return next(c for c in TM.CAMPOS if c["id"] == "villaseca")


def _servidor(p, perfil="rol_completo", economia=True):
    p.en_servidor = True
    p.sv = {"info": {"contenido": _perfil(perfil), "economia": economia}, "funciones": ["contenido"]}
    return p


def test_sin_conexion_la_parcela_se_alquila_y_se_vende_como_siempre(robot):
    p = _partida(robot)
    p.dia = 15                                                    # primavera
    p.j.dinero = 1000
    assert contenido.permite(p, "parcela_campo")
    assert p.parcela_alquilar(_campo()) and p.parcela_tiene() and p.j.dinero == 1000 - int(TM_._num(_campo(), "parcela_precio", TM_.AJ("parcela_precio")))
    pa = p.parcela()
    pa.update(kg=100, kg_nombre="tomate", kg_precio=1.5)
    dinero = p.j.dinero
    assert p.parcela_vender_todo(_campo()) > 0 and p.j.dinero > dinero and pa["kg"] == 0


def test_en_servidor_con_vida_la_parcela_se_juega_y_justifica_la_venta(robot, monkeypatch):
    p = _partida(robot)
    p.dia = 15
    p.j.dinero = 1000
    _servidor(p, "rol_completo")
    assert contenido.permite(p, "parcela_campo")
    assert p.parcela_alquilar(_campo()) and p.parcela_tiene() and p.j.dinero == 1000 - int(TM_._num(_campo(), "parcela_precio", TM_.AJ("parcela_precio")))
    pa = p.parcela()
    pa.update(cultivo="tomate", kg=100, kg_nombre="tomate", kg_precio=1.5)

    vistos = []
    original = contenido.ingreso
    monkeypatch.setattr(contenido, "ingreso", lambda jug, fuente, n, **kw: (vistos.append((fuente, n)), original(jug, fuente, n, **kw))[1])
    dinero = p.j.dinero
    cobrado = p.parcela_vender_todo(_campo())
    assert cobrado > 0 and p.j.dinero == dinero + cobrado and pa["kg"] == 0
    assert vistos == [("vida", cobrado)]
    # la venta queda acumulada en la contabilidad del contenido en línea del servidor
    assert p.sis.contenido._acum.get("vida", [0, 0, 0])[0] == cobrado


def test_en_servidor_con_vida_el_menu_de_la_parcela_ofrece_alquilar(robot):
    p = _partida(robot)
    p.dia = 15
    p.j.dinero = 1000
    _servidor(p, "rol_completo")
    l = p.lugares["vs_cooperativa"]
    MT.menu_parcela(p, l, _campo())
    m = robot.app.pila[-1]
    assert isinstance(m, Menu)
    textos = [o.texto for o in m.opciones if isinstance(o, Opcion)]
    assert any(t.startswith("Alquilar una parcela") for t in textos)
    assert not any("no se puede en un servidor" in t for t in textos)


def test_en_servidor_sin_vida_la_parcela_dice_por_que_y_no_mueve_dinero(robot, monkeypatch):
    p = _partida(robot)
    p.dia = 15
    p.j.dinero = 1000
    _servidor(p, "basico")
    assert not contenido.permite(p, "parcela_campo")
    assert not p.parcela_alquilar(_campo()) and not p.parcela_tiene() and p.j.dinero == 1000
    assert robot.dicho()
    pa = p.parcela()
    pa.update(kg=100, kg_nombre="tomate", kg_precio=1.5)
    vistos = []
    monkeypatch.setattr(contenido, "ingreso", lambda *a, **k: vistos.append(a) or False)
    p.parcela_vender_todo(_campo())
    assert pa["kg"] == 100 and p.j.dinero == 1000 and vistos == []

    l = p.lugares["vs_cooperativa"]
    MT.menu_parcela(p, l, _campo())
    m = robot.app.pila[-1]
    assert isinstance(m, Menu)
    fuera = [o for o in m.opciones if "no se juega en este servidor" in o.texto]
    assert len(fuera) == 1 and "apagado" in (fuera[0].ayuda or "")


def test_registro_en_la_lista_y_en_la_capacidad_vida():
    assert contenido.SISTEMAS["parcela_campo"] == "vida"
    d = _datos()
    sistemas = [s for e in d["contenido_en_linea"] for s in (e.get("sistemas") or ())]
    assert "parcela_campo" in sistemas
    # sin conexión, todo se juega
    assert contenido.fuera(type("P", (), {"en_servidor": False})(), "parcela_campo") == ""