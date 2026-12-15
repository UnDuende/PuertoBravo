"""El nombre de quien conociste en la calle o en la aplicación de citas, nunca su identificador (1.8.7, aviso del foro).

Quien te da su número en la calle entra en tu vida social con un identificador interno («contacto_» y treinta y dos
letras y números). Sus datos van en la relación, y el juego los busca por ese identificador. Donde se buscaba a la
persona en otra parte (los datos de serie, la familia...) y no se encontraba, se decía el identificador: una tira de
letras y números en lugar del nombre de tu pareja.

La prueba hace lo que haría quien juega: se da el número con alguien de la calle, se hacen pareja, viven juntos, tienen
un hijo y lo dejan; en cada paso recorre el móvil entero por la parte de la gente (vida social, su ficha y sus menús,
la familia, las quedadas, la agenda, el diario, la vida y la reputación...), dice cómo está (V) y pasa un día; y
comprueba que nada de lo dicho ni de lo escrito lleva el identificador. Luego lo mismo tras guardar y cargar, y con una
partida antigua en la que se perdieron los datos del contacto.
"""
import json
import re

import pytest

from ayudas import al_juego, partida, texto
from juego import registro
from juego.charla import ficha
from juego.entidades import Persona
from juego.menus import Dialogo, Menu
from juego.menus_movil import movil

CRUDO = re.compile(r"contacto_|[0-9a-fA-F]{32}")

# Lo que no se pulsa al recorrer: lo que acaba la relación o te saca de la partida, y lo que no tiene que ver con la gente
# (sus menús no dicen el nombre de nadie y alargan mucho la prueba).
NO_PULSAR = ("Romper la relación", "Quitar a ", "Pedirle que se vaya", "Divorci", "Separaros", "Pedir el divorcio", "Jugar con amigos",
             "Llamar al 112", "Abandonar", "Explorar el mapa", "Misiones disponibles", "Lugares y GPS", "Marcadores", "Servicios:",
             "Pedir comida", "Mis vehículos", "Dónde está mi vehículo", "Política municipal", "Barrios", "Lotería", "Clasificaciones",
             "Acrobacias", "Territorios", "Estadísticas", "Inventario", "Encargos y oficios", "Tu carrera", "Repetir", "Exploración",
             "El agua", "Objetivo actual", "Volver al objetivo", "Habilidades y logros", "Tu perro", "Hablarle con tus palabras",
             "Volver", "Sustancias y mercancía", "Propiedades", "Enciclopedia de sonidos", "Mercado", "La alcaldía", "Comprar por internet",
             "Mecánico a domicilio", "Robar en una casa", "Silbar", "La grabadora", "Tus obras y parcelas", "Trabajos turbios", "Bajos fondos",
             "El Atlético Bravo", "Ajustes del móvil", "Aplicaciones de tus aparatos", "La calle y la policía", "El tiempo, las estaciones",
             "Crónica de", "Diario de Puerto Bravo", "Tus aficiones", "Tiempo libre y ciudad", "Pensamientos")


def _limpios(textos):
    return sorted({t for t in textos if isinstance(t, str) and CRUDO.search(t)})


@pytest.fixture
def oido(monkeypatch):
    """Todo lo que dice el juego, sin el tope del registro de la voz de las pruebas."""
    lo = []
    antes = registro.voz

    def voz(t, canal=None):                                     # el canal de la radio y el GPS con su voz (1.8.8)
        lo.append(str(t))
        return antes(t, canal)
    monkeypatch.setattr(registro, "voz", voz)
    return lo


def _escrito(app):
    """Lo que se ve en las pantallas abiertas: títulos, entradas, opciones y sus ayudas, y las frases de los diálogos."""
    out = []
    for m in app.pila:
        if isinstance(m, Menu):
            out += [m.titulo, m.intro or ""]
            for o in m.opciones:
                out += [texto(o), o.ayuda or ""]
        elif isinstance(m, Dialogo):
            out += [str(x) for linea in m.lineas for x in linea]
        else:
            out.append(str(getattr(m, "titulo", "") or ""))
    return [str(x) for x in out]


def recorrer(robot, abrir, hondo=5, tope=700):
    """Abre `abrir` y, desde ahí, cada opción y cada submenú (hasta `hondo` niveles y `tope` pulsaciones), como quien
    repasa todo el móvil. Devuelve lo escrito en todas las pantallas; lo dicho lo recoge el fixture oido."""
    app = robot.app
    visto, titulos = [], set()

    def ir(camino):
        al_juego(robot)
        abrir()
        for k in camino:
            m = app.pila[-1]
            if not isinstance(m, Menu):
                return None
            m.refrescar(False)
            if k >= len(m.opciones) or not m.opciones[k].accion:
                return None
            n = len(app.pila)
            m.opciones[k].accion()
            if len(app.pila) <= n or not isinstance(app.pila[-1], Menu):
                return None
        return app.pila[-1] if isinstance(app.pila[-1], Menu) else None

    pendientes, pulsadas = [()], 0
    while pendientes and pulsadas < tope:
        camino = pendientes.pop(0)
        m = ir(camino)
        if m is None:
            continue
        visto += _escrito(app)
        for k in range(len(m.opciones)):
            if m not in app.pila or app.pila[-1] is not m:
                m = ir(camino)
                if m is None:
                    break
            m.refrescar(False)
            if k >= len(m.opciones):
                break
            o = m.opciones[k]
            t = texto(o)
            visto += [t, o.ayuda or ""]
            if not o.accion or len(camino) >= hondo or str(t).startswith(NO_PULSAR) or pulsadas >= tope:
                continue
            pulsadas += 1
            n = len(app.pila)
            o.accion()
            visto += _escrito(app)
            if len(app.pila) > n and isinstance(app.pila[-1], Menu):
                clave = (len(camino), app.pila[-1].titulo)
                if clave not in titulos:
                    titulos.add(clave)
                    pendientes.append(camino + (k,))
            while len(app.pila) > n and app.pila[-1] is not robot.p:
                app.cerrar(app.pila[-1])
    al_juego(robot)
    return visto


def _todo(robot):
    """El móvil por la parte de la gente, cómo estás (V y Mayúsculas V), la hora y un día que pasa."""
    p = robot.p
    visto = recorrer(robot, lambda: movil(p))
    p.estado()
    p.decir(p.necesidades_txt())
    p.dia_nuevo(p.dia + 1)
    robot.frames(3)
    robot.saltar_dialogos()
    visto += _escrito(robot.app)
    al_juego(robot)
    return visto


def _de_la_calle(robot):
    p = partida(robot, dinero=50000, adultos=True, pareja_familiar=True, atraccion="todos", mi_genero="x", pareja_convive=True)
    q = Persona("civil", *p.pos())
    f = ficha(q)
    f.update(nombre="Maribel", apellido="Quintana", genero="m", confianza=60, disponible=True, le_atraen="hm", interes=True, calabazas=False)
    assert p.intercambiar_numero(q)
    pid = f["contacto_id"]
    assert pid.startswith("contacto_") and p.persona_social(pid)["nombre"] == "Maribel Quintana"
    return p, pid


def _pareja(p, pid):
    r = p.relacion(pid)
    r.update(estado="pareja", afinidad=95, citas=12, pareja_dia=p.dia, ultimo=p.dia)
    p.j.pareja = pid


def _convive(p, pid):
    casa = next(l for l in p.mundo.lugares.values() if l.tipo == "casa")
    p.j.propiedades.append(casa.id)
    p.j.convive, p.j.convive_casa, p.j.convive_desde = pid, casa.id, p.dia


def _comprobar(robot, oido, cuando):
    visto = _todo(robot)
    malos = _limpios(visto + oido)
    assert not malos, f"{cuando}: se dice o se ve el identificador del contacto: {malos[:12]}"
    return visto


def test_el_movil_dice_el_nombre_de_tu_pareja_de_la_calle(robot, oido):
    p, pid = _de_la_calle(robot)
    _comprobar(robot, oido, "conocida")
    _pareja(p, pid)
    _convive(p, pid)
    p.relacion(pid)["compromiso"] = "casados"
    p.relacion(pid)["boda_dia"] = p.dia
    p.fam_nacer("Lucía", "m", pareja=pid)
    visto = _comprobar(robot, oido, "pareja, casados, viviendo juntos y con una hija")
    assert any("Maribel Quintana" in t for t in visto)            # el recorrido ha llegado a su ficha
    p.cargar_dict(json.loads(json.dumps(p.a_dict())))
    _comprobar(robot, oido, "tras guardar y cargar")
    p.fin_convivencia("sola", callar=True)
    r = p.relacion(pid)
    p.marcar_ruptura(r)
    r.pop("compromiso", None)
    p.j.pareja = ""
    _comprobar(robot, oido, "ex, con una hija en común")


@pytest.mark.parametrize("roto, se_llama", [("Maribel Quintana", "Maribel Quintana"), ({"nombre": "Maribel Quintana"}, "Maribel Quintana"),
                                             (["?"], "Sin nombre")])
def test_una_partida_antigua_sin_los_datos_del_contacto(robot, oido, roto, se_llama):
    p, pid = _de_la_calle(robot)
    _pareja(p, pid)
    p.fam_nacer("Lucía", "m", pareja=pid)
    d = json.loads(json.dumps(p.a_dict()))
    d["jugador"]["relaciones"][pid]["contacto"] = roto            # lo que dejó una versión vieja: un texto, sin identificador...
    p.cargar_dict(d)
    r = p.relacion(pid)
    assert "contacto" not in r and p.persona_social(pid) is None
    assert p.nombre_social(pid) == ("alguien" if se_llama == "Sin nombre" else se_llama)
    visto = _comprobar(robot, oido, f"con el contacto guardado como {roto!r}")
    assert any(t.startswith(f"{se_llama}, tu pareja: confianza") for t in visto), "Tus relaciones no nombra a tu pareja"
    assert f"{se_llama}: tu pareja" in p.sis.historia_mas.arbol()


def test_el_nombre_se_busca_en_todas_partes_y_nunca_es_el_identificador(robot):
    p, pid = _de_la_calle(robot)
    assert p.nombre_social(pid) == "Maribel Quintana"
    de_serie = p.datos["adultos"]["personas"][0]
    assert p.nombre_social(de_serie["id"]) == de_serie["nombre"]
    p.j.relaciones["contacto_" + "a" * 32] = {"estado": "pareja", "afinidad": 50, "ultimo": 0, "hoy": {}}
    p.j.quedadas.append({"con": "contacto_" + "b" * 32, "nombre": "Ramón Iturbe", "lugar": "", "min": 0, "act": "paseo", "estado": "pendiente"})
    assert p.nombre_social("contacto_" + "a" * 32) == "alguien"
    assert p.nombre_social("contacto_" + "a" * 32, "tu pareja") == "tu pareja"
    assert p.nombre_social("contacto_" + "b" * 32) == "Ramón Iturbe"
    assert p.nombre_social("") == "alguien" and p.nombre_social(None, "tu ex") == "tu ex"
