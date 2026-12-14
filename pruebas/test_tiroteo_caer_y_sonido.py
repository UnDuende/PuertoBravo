"""Un tiroteo grande que acaba mal (aviso del foro): el coche que arde no anda y se recuerda cómo salir; al caer (horas en
el hospital) o al volver a una misión, la escena queda despejada (sin el fuego de los restos, lo que soltaron los caídos
ni objetos de una misión que ya no está en marcha); y con muchos sonidos, los disparos siguen sonando: los bucles que no
se oyen no ocupan sitio, y en el motor envolvente sueltan su fuente de OpenAL y se la ceden a lo que se oye."""
import ctypes

import numpy as np

from ayudas import partida
from juego import audio, audio_al
from juego.entidades import Objeto


# ====================================================================== la escena, al caer
def test_al_caer_la_escena_queda_despejada(robot):
    p = partida(robot)
    p.cfg["bomberos_acuden"] = True
    x, y = p.pos()
    v = p.crear_vehiculo("utilitario", x + 6, y, 0, "aparcado", "Tu coche", None)
    p.explotar(v)                                            # sus restos arden
    assert any(f.get("restos") for f in p.vc_fuegos)
    botin = Objeto("municion", "Munición de pistola", x + 3, y)
    botin.tag = "botin"
    sobre = Objeto("mision", "Sobre del chiringuito", x + 4, y)      # de una misión que ya no está en marcha
    valor = Objeto("valor", "Un reloj", x + 5, y)            # lo demás que hay en el suelo sigue
    p.objetos += [botin, sobre, valor]
    p.morir()
    robot.saltar_dialogos()
    assert not any(f.get("restos") for f in p.vc_fuegos)
    assert botin not in p.objetos and sobre not in p.objetos and valor in p.objetos


def test_el_objeto_de_la_mision_en_marcha_se_queda(robot):
    p = partida(robot)
    x, y = p.pos()
    o = Objeto("mision", "Sobre", x + 2, y)
    p.objetos.append(o)
    p.mision = {"objeto": o}
    p.despejar_escena()
    assert o in p.objetos
    p.mision = None


def test_los_caidos_sueltan_botin_que_se_recoge_al_caer(robot, monkeypatch):
    p = partida(robot, soltar_municion=True)
    p.j.armas["pistola"] = {"cargador": 5, "reserva": 10}
    monkeypatch.setattr("random.random", lambda: 0.0)
    from juego.entidades import Persona
    e = Persona("enemigo", p.j.x + 3, p.j.y, "Guardaespaldas")
    e.arma = "pistola"
    o = p.soltar_botin(e)
    assert o is not None and o.tag == "botin"


# ====================================================================== el coche que arde
def test_el_coche_que_arde_recuerda_salir(robot):
    p = partida(robot)
    x, y = p.pos()
    v = p.crear_vehiculo("utilitario", x + 2, y, 0, "aparcado", "Tu coche", None)
    p._subir(v, False, callar=True)
    assert p.j.veh is v
    v.salud = 0
    v.ardiendo = 7.0
    robot.app.voz.registro.clear()
    robot.frames(90)                                         # tres segundos dentro
    assert "Sal con F" in robot.dicho(), robot.dicho()[-300:]


# ====================================================================== los sonidos
def _mez():
    m = audio.Mezclador(dispositivo=False)
    m.registrar("motor_coche", np.zeros(audio.SR, np.float32) + 0.1)
    m.registrar("disparo_pistola", np.zeros(audio.SR, np.float32) + 0.1)
    m.registrar("paso", np.zeros(audio.SR, np.float32) + 0.1)
    return m


def test_los_bucles_lejanos_no_quitan_sitio_a_los_disparos():
    m = _mez()
    m.poner_limite("minimo")
    for k in range(60):                                      # motores y sirenas lejos, que no se oyen
        m.sonar("motor_coche", bucle=True, xy=(500.0 + k, 0.0), maxd=100)
    m.actualizar()
    pasos = [m.sonar("paso", xy=(2.0, 0.0)) for _ in range(5)]
    assert not any(c.fin for c in pasos)
    assert not m.sonar("disparo_pistola", xy=(3.0, 0.0)).fin


class _AL:
    """OpenAL de mentira, con pocas fuentes: lo justo para ver quién se queda la suya."""

    def __init__(self, fuentes):
        self.libres = list(range(1, fuentes + 1))
        self.error = 0
        self.offset = {}

    def __getattr__(self, nombre):
        return lambda *a: None

    def alGetError(self):
        e, self.error = self.error, 0
        return e

    def alGenSources(self, n, ref):
        if self.libres:
            ref._obj.value = self.libres.pop(0)
        else:
            ref._obj.value = 0
            self.error = 0xA003

    def alDeleteSources(self, n, ref):
        self.libres.append(ref._obj.value)

    def alGenBuffers(self, n, ref):
        ref._obj.value = 99

    def alGetSourcei(self, s, que, ref):
        ref._obj.value = audio_al.AL_PLAYING if que == audio_al.AL_SOURCE_STATE else 0


def _mez_al(fuentes):
    m = object.__new__(audio_al.MezcladorAL)
    audio.Mezclador.__init__(m, dispositivo=False)
    m.al = _AL(fuentes)
    m._buffers = {}
    m._eco_slot = 0
    m._filtro_paso_bajo = ctypes.c_uint(0)
    m._t_vigila = 0.0
    m.vigilar = lambda ahora=None: False
    for n in ("motor_coche", "disparo_pistola", "paso"):
        m.registrar(n, np.zeros(audio.SR, np.float32) + 0.1)
    return m


def test_envolvente_lo_que_no_se_oye_suelta_su_fuente():
    m = _mez_al(4)
    lejos = [m.sonar("motor_coche", bucle=True, xy=(500.0 + k, 0.0), maxd=100) for k in range(10)]
    m.actualizar()
    assert all(not c.fin and not c._src for c in lejos)      # siguen vivos, sin fuente
    tiros = [m.sonar("disparo_pistola", xy=(2.0, 0.0)) for _ in range(3)]
    m.actualizar()
    assert all(c._src for c in tiros)
    m.oyente = (500.0, 0.0, 0.0)                             # te acercas a los motores: los de cerca vuelven a sonar
    m.actualizar()
    assert any(c._src for c in lejos) and all(not c.fin for c in lejos)
    assert all(not c._src for c in tiros if not c.fin)       # los disparos, ahora lejos, sueltan la suya


def test_envolvente_sin_fuentes_libres_cede_la_del_que_menos_se_oye():
    m = _mez_al(3)
    motores = [m.sonar("motor_coche", bucle=True, xy=(10.0 + k, 0.0), maxd=100, vol=0.05) for k in range(3)]
    m.actualizar()
    m.actualizar()
    assert all(c._src for c in motores)
    tiro = m.sonar("disparo_pistola", xy=(1.0, 0.0))
    m.actualizar()
    assert tiro._src and not tiro.fin                        # el disparo suena
    cedido = [c for c in motores if not c._src]
    assert len(cedido) == 1 and not cedido[0].fin            # y el motor que cedió sigue, sin fuente, hasta que haya una


def test_al_volver_a_la_mision_tambien_se_despeja(robot):
    p = partida(robot)
    x, y = p.pos()
    botin = Objeto("dinero", "Dinero en el suelo", x + 3, y)
    botin.tag = "botin"
    p.objetos.append(botin)
    p._sin_persecucion_al_volver()                          # lo que hacen «Reintentar» y «Volver al punto de control»
    assert botin not in p.objetos
