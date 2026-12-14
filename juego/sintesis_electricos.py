"""Los sonidos de los vehículos eléctricos: la puerta neumática del autobús al abrirse y al cerrarse, los motores del coche
y del autobús eléctricos (bucles que el juego sube de tono con la velocidad, como los demás motores) y la carga en el
poste. Cada uno con su propio generador de azar (semillas 20301 a 20305), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _bordes, _bucle, _decae, _filtro, _norm, _poner, _seno, _t


def _soplido(r, d, lo=1500, hi=9000, ataque=0.01, tau=0.18):
    """El aire comprimido que se escapa: un soplido de ruido que arranca de golpe y se apaga."""
    return _filtro(r.standard_normal(int(SR * d)), lo, hi) * _decae(d, tau, ataque)


def _golpe_hojas(r, grave=1.0):
    """Las hojas plegables de la puerta que llegan a su tope: goma y chapa, un golpe sordo con algo de vibración."""
    d = 0.22
    x = 1.2 * _seno(95 * grave, d) * _decae(d, 0.05) + _filtro(r.standard_normal(int(SR * d)), 120, 1400) * _decae(d, 0.03, 0.001)
    x += 0.25 * sum(_seno(f, d, r.uniform(0, 6)) * _decae(d, 0.06) for f in (430, 1130, 1870))    # la chapa que vibra
    return x


def _puerta_autobus_abrir():
    """La puerta neumática del autobús que se abre: el soplido del aire al soltarse, el mecanismo que gira y el golpe de
    las hojas plegables al llegar al tope, con el último siseo."""
    r = np.random.default_rng(20301)
    v = np.zeros(int(SR * 1.5))
    _poner(v, _soplido(r, 0.55, 1200, 9000, 0.004, 0.14), 0.0, 0.9)                          # «pssh»
    tm = _t(0.75)
    giro = _filtro(r.standard_normal(len(tm)), 200, 900) * (0.7 + 0.3 * np.sin(PI2 * 23 * tm)) * np.sin(np.pi * tm / 0.75)
    _poner(v, giro, 0.12, 0.35)                                                               # el brazo de la puerta
    _poner(v, _golpe_hojas(r), 0.88, 1.0)
    _poner(v, _golpe_hojas(r, 1.15), 0.95, 0.5)                                               # la segunda hoja, un pelo después
    _poner(v, _soplido(r, 0.45, 2500, 9000, 0.02, 0.15), 1.0, 0.25)
    return _norm(_bordes(v, 8), 0.6)


def _puerta_autobus_cerrar():
    """La puerta neumática del autobús que se cierra: el pitido corto de aviso, el siseo del aire que empuja las hojas y el
    golpe de goma al juntarse."""
    r = np.random.default_rng(20302)
    v = np.zeros(int(SR * 1.5))
    tb = _t(0.16)
    pitido = (np.sin(PI2 * 1750 * tb) + 0.3 * np.sign(np.sin(PI2 * 1750 * tb))) * np.minimum(1.0, tb / 0.005) * np.minimum(1.0, (0.16 - tb) / 0.01)
    _poner(v, _filtro(pitido, 500, 6000), 0.0, 0.35)
    ts = _t(0.75)
    siseo = _filtro(r.standard_normal(len(ts)), 1800, 8000) * np.minimum(1.0, ts / 0.03) * np.minimum(1.0, (0.75 - ts) / 0.2)
    _poner(v, siseo, 0.25, 0.45)
    tm = _t(0.6)
    _poner(v, _filtro(r.standard_normal(len(tm)), 200, 900) * np.sin(np.pi * tm / 0.6), 0.35, 0.25)
    goma = 1.4 * _seno(80, 0.25) * _decae(0.25, 0.06) + _filtro(r.standard_normal(int(SR * 0.25)), 80, 600) * _decae(0.25, 0.04, 0.002)
    _poner(v, goma, 1.0, 1.0)                                                                  # las hojas se juntan: goma contra goma
    _poner(v, _golpe_hojas(r, 0.9), 1.02, 0.35)
    return _norm(_bordes(v, 8), 0.6)


def _motor_electrico(r, d, f_motor, f_portadora, grave, rodadura, compresor=0.0):
    """Un motor eléctrico en marcha, en bucle: el gemido del motor (su fundamental y armónicos limpios), el silbido fino
    del inversor con sus bandas laterales, un zumbido de la red interna y la rodadura de las ruedas. Sin explosiones.
    Las frecuencias dan vueltas enteras en d segundos para que el bucle empalme; el ruido se funde con _bucle."""
    m = 0.06
    dd = d + m
    t = _t(dd)
    gemido = sum(g * np.sin(PI2 * f_motor * k * t) for k, g in ((1, 1.0), (2, 0.35), (3, 0.12), (6, 0.08)))
    gemido *= 1 + 0.05 * np.sin(PI2 * (2.0 / d) * t)
    inversor = sum(g * np.sin(PI2 * (f_portadora + s * f_motor) * t) for s, g in ((0, 0.3), (-2, 0.18), (2, 0.18)))
    red = sum(g * np.sin(PI2 * f * t) for f, g in ((grave, 0.5), (grave * 2, 0.25)))
    ruedas = _filtro(r.standard_normal(len(t)), 60, 600) * (1 + 0.15 * np.sin(PI2 * (4.0 / d) * t))
    soplo = _filtro(r.standard_normal(len(t)), 900, 4000)
    v = 0.55 * gemido + 0.1 * inversor + 0.25 * red + rodadura * ruedas + 0.12 * rodadura * soplo
    if compresor:                                                                    # el compresor del aire, que trabaja suave
        ciclo = np.clip(np.sin(PI2 * (1.0 / d) * t), 0, None) ** 3
        v += compresor * _filtro(r.standard_normal(len(t)), 700, 3500) * ciclo
        v += compresor * 0.8 * _filtro(np.sign(np.sin(PI2 * 12 * t)), 40, 300) * 0.3
    return _bucle(v, int(m * 1000))


def _motor_coche_electrico():
    """El coche eléctrico: un zumbido limpio con el gemido agudo del motor y el silbido del inversor, y algo de rodadura."""
    r = np.random.default_rng(20303)
    return _norm(_motor_electrico(r, 2.0, 420.0, 3150.0, 100.0, 0.6), 0.55)


def _motor_autobus_electrico():
    """El autobús eléctrico: el mismo zumbido, más grave y ancho, con más rodadura y el compresor del aire de fondo."""
    r = np.random.default_rng(20304)
    return _norm(_motor_electrico(r, 2.5, 180.0, 1800.0, 50.0, 1.0, compresor=0.35), 0.6)


def _carga_electrica():
    """Cargar en el poste: el clic del conector que encaja, un pitido corto de que la carga empieza y el zumbido suave de la
    corriente que entra."""
    r = np.random.default_rng(20305)
    v = np.zeros(int(SR * 1.5))
    for t0, g in ((0.0, 0.7), (0.045, 1.0)):                                            # el conector entra y encaja
        clic = _filtro(r.standard_normal(int(SR * 0.03)), 1500, 8000) * _decae(0.03, 0.004, 0.0003)
        clic += 0.5 * _seno(2300, 0.03) * _decae(0.03, 0.006)
        _poner(v, clic, t0, g)
    _poner(v, _filtro(r.standard_normal(int(SR * 0.06)), 100, 900) * _decae(0.06, 0.015), 0.05, 0.5)
    for t0, f in ((0.25, 1320.0), (0.37, 1760.0)):                                     # el pitido que confirma, dos notas que suben
        tb = _t(0.1)
        _poner(v, np.sin(PI2 * f * tb) * np.minimum(1.0, tb / 0.004) * np.minimum(1.0, (0.1 - tb) / 0.02), t0, 0.35)
    d = 1.0
    t = _t(d)
    f = 100 * (1 + 0.04 * t / d)                                                         # la corriente que sube un poco
    fase = np.cumsum(f) / SR
    zumbido = np.sin(PI2 * fase) + 0.5 * np.sin(PI2 * 2 * fase) + 0.25 * np.sin(PI2 * 3 * fase) + 0.1 * np.sin(PI2 * 8000 * t)
    zumbido += 0.15 * _filtro(r.standard_normal(len(t)), 2000, 6000)
    _poner(v, zumbido * np.minimum(1.0, t / 0.25) * np.minimum(1.0, (d - t) / 0.3), 0.5, 0.22)
    return _norm(_bordes(v, 8), 0.5)


def _sonidos_electricos():
    return {"puerta_autobus_abrir": _puerta_autobus_abrir(), "puerta_autobus_cerrar": _puerta_autobus_cerrar(),
            "motor_coche_electrico": _motor_coche_electrico(), "motor_autobus_electrico": _motor_autobus_electrico(),
            "carga_electrica": _carga_electrica()}
