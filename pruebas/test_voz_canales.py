"""La radio de la policía y el GPS con su propia voz de Windows (propuesta del foro): en las persecuciones el lector se
cortaba y se perdían avisos. Cada canal puede ir por el lector, como siempre, o por una voz de Windows aparte, a la vez
que el lector y sin cortarse el uno al otro, con su cola, su velocidad y su volumen (juego/voz.py, juego/voz_canales.py).

Las pruebas usan un lector y una voz de Windows de mentira, como las demás pruebas de voz."""
import pytest

from ayudas import partida
from ayudas.menus import cambiar_opcion
from juego import lector, registro
from juego import voz as V
from juego.config import OPCIONES, POR_DEFECTO


class _Estado:
    RunningState = 1


class _Objeto:
    def __init__(self):
        self.Status = _Estado()


class SapiFalsa:
    """Una voz de Windows de mentira: apunta lo que dice y si está hablando lo decide la prueba."""
    creadas = []

    def __init__(self):
        self.dicho, self.cortes, self.ajustes = [], 0, {}
        self.object = _Objeto()
        SapiFalsa.creadas.append(self)

    def hablar(self, si):
        self.object.Status.RunningState = 2 if si else 1

    def speak(self, texto, interrupt=False):
        if interrupt:
            self.cortes += 1
        self.dicho.append(texto)
        self.hablar(True)

    def silence(self):
        self.cortes += 1
        self.hablar(False)

    def set_rate(self, v):
        self.ajustes["velocidad"] = v

    def set_pitch(self, v):
        self.ajustes["tono"] = v

    def set_volume(self, v):
        self.ajustes["volumen"] = v


class LectorFalso:
    name = "lector de mentira"

    def __init__(self):
        self.dicho, self.cortes, self.braille_ = [], 0, []

    def is_active(self):
        return True

    def speak(self, texto, interrupt=False):
        if interrupt:
            self.cortes += 1
        self.dicho.append(texto)

    def braille(self, texto):
        self.braille_.append(texto)

    def silence(self):
        self.cortes += 1


@pytest.fixture
def voz_con_lector():
    """Una Voz como la del juego con un lector de pantalla abierto (de mentira) y sus canales con la voz de mentira."""
    SapiFalsa.creadas = []
    v = V.Voz(muda=True)
    v.muda = False
    v.salida = lector.crear_salida(clases=[LectorFalso])
    v.sapi = False
    v.crear_canal = SapiFalsa
    v.cfg = dict(POR_DEFECTO)
    return v, v.salida.outputs[0]


def test_opciones_de_serie():
    for canal in V.CANALES:
        assert POR_DEFECTO["voz_canal_" + canal] == "lector" and OPCIONES["voz_canal_" + canal] == ["lector", "windows"]
        assert POR_DEFECTO["voz_canal_%s_velocidad" % canal] == 0 and POR_DEFECTO["voz_canal_%s_volumen" % canal] == 100


def test_de_serie_todo_va_por_el_lector(voz_con_lector):
    v, nvda = voz_con_lector
    v.decir("Radio: sospechoso hacia el norte.", canal="policia")
    v.decir("En 40 metros, gira a la derecha.", canal="gps")
    assert nvda.dicho == ["Radio: sospechoso hacia el norte.", "En 40 metros, gira a la derecha."]
    assert SapiFalsa.creadas == []


def test_con_su_voz_la_radio_no_corta_al_lector_ni_el_lector_a_la_radio(voz_con_lector):
    v, nvda = voz_con_lector
    v.cfg["voz_canal_policia"] = "windows"
    v.cfg["voz_canal_policia_velocidad"] = 4
    v.cfg["voz_canal_policia_volumen"] = 70
    v.decir("Radio: sospechoso hacia el norte.", canal="policia")
    radio = SapiFalsa.creadas[0]
    assert radio.dicho == ["Radio: sospechoso hacia el norte."] and nvda.dicho == []
    assert radio.ajustes["velocidad"] == 4 and radio.ajustes["volumen"] == 70
    assert nvda.braille_ == ["Radio: sospechoso hacia el norte."]          # al braille sí, como todo
    assert v.historial[-1] == "Radio: sospechoso hacia el norte."           # y al historial de Re Pág
    v.decir("Menú de pausa.", True)                                         # el lector corta lo suyo...
    v.callar()
    assert radio.cortes == 0 and nvda.dicho == ["Menú de pausa."]            # ...pero no a la radio


def test_la_cola_de_la_radio_no_pierde_avisos_ni_dice_los_que_ya_no_valen(voz_con_lector):
    v, nvda = voz_con_lector
    v.cfg["voz_canal_policia"] = "windows"
    v.decir("Radio: uno.", canal="policia")
    radio = SapiFalsa.creadas[0]
    v.decir("Radio: dos.", canal="policia")
    v.decir("Radio: tres.", canal="policia")
    assert radio.dicho == ["Radio: uno."]                                   # espera a que acabe, sin cortarlo
    v.paso()
    assert radio.dicho == ["Radio: uno."]                                   # sigue hablando
    radio.hablar(False)
    v.paso()
    assert radio.dicho == ["Radio: uno.", "Radio: dos."] and radio.cortes == 0
    radio.hablar(False)
    c = v.canales["policia"]
    c.cola[0] = (c.cola[0][0], c.cola[0][1] - V.CANAL_CADUCA["policia"] - 1)   # «tres» ha esperado más de lo que vale
    v.paso()
    assert radio.dicho == ["Radio: uno.", "Radio: dos."] and not c.cola
    for k in range(V.CANAL_COLA + 3):                                       # si llegan muchos, se van los más antiguos
        v.decir("Radio: %d." % k, canal="policia")
    assert len(c.cola) == V.CANAL_COLA and c.cola[-1][0] == "Radio: %d." % (V.CANAL_COLA + 2)


def test_el_gps_solo_dice_su_ultima_indicacion_y_la_g_corta_solo_al_gps(voz_con_lector):
    v, nvda = voz_con_lector
    v.cfg["voz_canal_gps"] = "windows"
    v.decir("En 100 metros, gira a la izquierda.", canal="gps")
    gps = SapiFalsa.creadas[0]
    v.decir("En 60 metros, gira a la izquierda.", canal="gps")
    v.decir("En 20 metros, gira a la izquierda.", canal="gps")
    gps.hablar(False)
    v.paso()
    assert gps.dicho == ["En 100 metros, gira a la izquierda.", "En 20 metros, gira a la izquierda."]
    v.decir("Repite: sigue recto.", True, canal="gps")                     # la G, con interrumpir
    assert gps.cortes == 1 and gps.dicho[-1] == "Repite: sigue recto." and nvda.cortes == 0


def test_con_la_voz_de_windows_de_siempre_todo_sigue_por_ella(voz_con_lector):
    v, nvda = voz_con_lector
    v.cfg["voz_canal_policia"] = "windows"
    v.sapi = True                                                          # sin lector, o con la voz de Windows en su lugar
    v.decir("Radio: uno.", canal="policia")
    assert SapiFalsa.creadas == [] and nvda.dicho == ["Radio: uno."]


def test_si_la_voz_del_canal_no_se_abre_lo_dice_el_lector(voz_con_lector):
    v, nvda = voz_con_lector
    v.cfg["voz_canal_gps"] = "windows"

    def rota():
        raise OSError("sin SAPI")
    v.crear_canal = rota
    v.decir("Has llegado.", canal="gps")
    assert nvda.dicho == ["Has llegado."]


def test_el_registro_de_la_sesion_apunta_el_canal(voz_con_lector, monkeypatch):
    v, nvda = voz_con_lector
    apuntado = []
    monkeypatch.setattr(registro, "voz", lambda texto, canal=None: apuntado.append((texto, canal)))
    v.decir("Radio: uno.", canal="policia")
    v.cfg["voz_canal_policia"] = "windows"
    v.decir("Radio: dos.", canal="policia")
    assert apuntado == [("Radio: uno.", None), ("Radio: dos.", "policia")]


def _con_canales(app):
    """La voz del juego abierto en la prueba, como con un lector de verdad, con los canales en su propia voz."""
    SapiFalsa.creadas = []
    voz = app.voz
    previo = (voz.muda, voz.salida, voz.sapi, voz.crear_canal)
    voz.muda, voz.salida, voz.sapi, voz.crear_canal = False, lector.crear_salida(clases=[LectorFalso]), False, SapiFalsa
    voz.canales = {}
    app.cfg["voz_canal_policia"] = "windows"
    app.cfg["voz_canal_gps"] = "windows"
    return voz.salida.outputs[0], previo


def test_en_la_partida_la_radio_y_el_gps_van_por_su_voz(robot):
    p = partida(robot, invulnerable=True)
    voz = robot.app.voz
    nvda, previo = _con_canales(robot.app)
    try:
        from juego import mundo as M
        m = p.mundo
        v = p.crear_vehiculo("sedan", m.carril("V", 3, 0), 30.0, 0, None)
        p._subir(v, False, callar=True)
        v.vel = 10.0
        p.poner_busqueda(3)
        p.j.estrellas = 3
        p.patrulla_enviada, p.t_policia = True, 1e9
        p.j.objetos["escaner"] = 1
        assert p.pol_radio_describir(prioridad=True)
        radio = voz.canales["policia"].salida
        assert radio.dicho and radio.dicho[-1].startswith("Radio: ") and not any(t.startswith("Radio: ") for t in nvda.dicho)
        p.fijar_gps(v.x + 3 * M.B, v.y + 5 * M.B, "el destino de prueba")
        p.t_gps = 0.0
        robot.frames(3)
        gps = voz.canales["gps"].salida
        assert gps is not radio and gps.dicho and "el destino de prueba" in " ".join(gps.dicho)
        assert "el destino de prueba" not in " ".join(nvda.dicho)
    finally:
        voz.muda, voz.salida, voz.sapi, voz.crear_canal = previo
        voz.canales = {}


def test_las_opciones_estan_en_voz_y_la_velocidad_solo_con_su_voz(robot):
    c = cambiar_opcion(robot, "voz_canal_gps")
    assert c.seccion == "Voz" and c.antes == "lector" and c.despues == "windows" and "a la vez que el lector" in c.texto_despues
    assert "braille" in c.ayuda and "Re Pág" in c.ayuda
    for clave in ("voz_canal_gps_velocidad", "voz_canal_gps_volumen", "voz_canal_policia_velocidad", "voz_canal_policia_volumen"):
        canal = clave.split("_")[2]
        c = cambiar_opcion(robot, clave, con={"voz_canal_" + canal: "windows"})
        assert c.despues != c.antes
    cambiar_opcion(robot, "voz_canal_policia")
