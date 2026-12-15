"""En un tiroteo muy grande (sirenas, helicóptero, explosiones, disparos de todos) el tope de sonidos a la vez se llena de
cosas importantes y tus pasos y tus disparos se quedaban sin sitio (foro, mensajes 1298 a 1300). Lo tuyo (un efecto corto
sin sitio en el mapa) y las señales de orientación entran siempre, quitando lo que menos se oye de los demás, y el motor
clásico no los deja fuera de la mezcla; con la opción «Tus propios sonidos, siempre por delante» en no, como antes."""
import numpy as np

from juego import audio
from juego.config import POR_DEFECTO


def _mez(grado="normal"):
    m = audio.Mezclador(dispositivo=False)
    for n in ("disparo_fusil", "sirena", "explosion", "grito", "paso_acera0", "disparo_francotirador", "baliza"):
        m.registrar(n, np.zeros(audio.SR, np.float32) + 0.1)
    m.poner_limite(grado)
    return m


def _tiroteo(m):
    """El tope lleno de lo importante de los demás: disparos, sirenas, explosiones y gritos, cada uno en su sitio."""
    nombres = ("disparo_fusil", "sirena", "explosion", "grito")
    k = 0
    while sum(not c.fin for c in m.canales) < m.limites[2] + 4:
        m.sonar(nombres[k % 4], xy=(3.0 + k % 30, 1.0 + k // 30))
        k += 1
        if k > 400:
            break


def test_tus_pasos_y_tus_disparos_suenan_en_un_tiroteo_lleno():
    for grado in ("normal", "reducido", "minimo"):
        m = _mez(grado)
        _tiroteo(m)
        lleno = sum(not c.fin for c in m.canales)
        paso = m.sonar("paso_acera0", vol=0.6, pan=0.15)
        tiro = m.sonar("disparo_francotirador", vol=0.75)
        assert not paso.fin and not tiro.fin and paso.propio and tiro.propio, grado
        assert sum(not c.fin for c in m.canales) <= lleno + 2
        otro = m.sonar("disparo_fusil", xy=(2.0, 0.0))               # uno de los demás no echa a los tuyos
        assert not paso.fin and not tiro.fin
        m.actualizar()
        callados = m._sobran(m.canales)
        assert paso not in callados and tiro not in callados, grado     # y el motor clásico los mezcla siempre
        assert otro is not None


def test_la_orientacion_entra_siempre():
    m = _mez("minimo")
    _tiroteo(m)
    for _ in range(10):
        m.sonar("paso_acera0")
    b = m.sonar("baliza", xy=(30.0, 0.0))
    assert not b.fin and b.protegido


def test_lo_de_los_demas_no_es_tuyo_y_la_opcion_lo_quita():
    m = _mez()
    assert not m.sonar("disparo_fusil", xy=(4.0, 0.0)).propio            # con sitio en el mapa: de otro
    assert not m.sonar("sirena", bucle=True).propio                     # un bucle
    assert not m.sonar("paso_acera0", cat="interfaz").propio            # la interfaz va aparte
    assert POR_DEFECTO["sonidos_propios"] is True
    m.prioridad_propios = False
    _tiroteo(m)
    assert m.sonar("paso_acera0", vol=0.6).fin                         # como antes: sin sitio, no suena
