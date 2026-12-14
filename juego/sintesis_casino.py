"""Los sonidos de los juegos nuevos del casino y los bares (mesa_guerra.py, mesa_escoba.py, mesa_truco.py, bingo.py y
tragaperras_historia.py): el empate en la guerra, la escoba, el canto del truco, la bola del bingo, el aviso de que tienes
línea o bingo y el premio, y la tragaperras con historia (la pista, el capítulo completo y el cofre).
Cada uno con su propio generador de azar (semillas 20101 a 20109), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _aplausos, _bordes, _campana, _decae, _filtro, _norm, _poner, _seno, _t


def _golpe_carta(r, d=0.06, lo=400, hi=3500):
    """El golpe seco de una carta de cartón contra el tapete."""
    return _filtro(r.standard_normal(int(SR * d)), lo, hi) * _decae(d, d / 4, 0.001)


def _roce(r, d, lo=2500, hi=9000):
    """Una carta que se desliza por el tapete: un soplo de ruido que sube y baja."""
    t = _t(d)
    return _filtro(r.standard_normal(len(t)), lo, hi) * np.sin(np.pi * t / d) ** 2


def _nota_viva(f, d, tau=0.18):
    """Una nota brillante y corta, de vibráfono: fundamental, la cuarta y la décima parcial, con un temblor suave."""
    t = _t(d)
    x = _seno(f, d) + 0.25 * _seno(4 * f, d) * _decae(d, tau / 3) + 0.08 * _seno(10 * f, d) * _decae(d, tau / 8)
    return x * _decae(d, tau, 0.004) * (1 + 0.12 * np.sin(PI2 * 6 * t))


def _metalica(f, d, tau, sierra=0.6):
    """Una nota de máquina tragaperras: cuadrada suavizada con algo de sierra, de las que suenan por un altavoz pequeño."""
    t = _t(d)
    x = np.sign(np.sin(PI2 * f * t)) * (1 - sierra) + sierra * (2 * ((f * t) % 1.0) - 1)
    return _filtro(x, 200, 5000) * _decae(d, tau, 0.004)


def _mesa_guerra():
    """La guerra empata: las dos cartas golpean la mesa a la vez y un redoble corto de caja que crece y remata."""
    r = np.random.default_rng(20101)
    v = np.zeros(int(SR * 1.0))
    _poner(v, _golpe_carta(r, 0.08), 0.0, 1.0)
    _poner(v, _golpe_carta(r, 0.08), 0.025, 0.9)
    t0, k = 0.22, 0
    while t0 < 0.78:                                                     # el redoble: golpes de caja cada vez más fuertes
        g = _filtro(r.standard_normal(int(SR * 0.04)), 1200, 7000) * _decae(0.04, 0.01, 0.0005)
        g += 0.4 * _seno(190, 0.04) * _decae(0.04, 0.012)
        _poner(v, g, t0, 0.25 + 0.6 * (t0 - 0.22) / 0.56)
        t0 += 0.034 + 0.004 * (k % 2)
        k += 1
    remate = _filtro(r.standard_normal(int(SR * 0.18)), 150, 6000) * _decae(0.18, 0.05, 0.001) + 0.9 * _seno(95, 0.18) * _decae(0.18, 0.06)
    _poner(v, remate, 0.8, 1.0)
    return _norm(_bordes(v, 6), 0.6)


def _mesa_escoba():
    """Escoba: un barrido rápido de cartas por el tapete, recogidas de un manotazo, y tres notas alegres que suben."""
    r = np.random.default_rng(20102)
    v = np.zeros(int(SR * 1.0))
    _poner(v, _roce(r, 0.42, 1800, 8000), 0.0, 0.55)                    # la mano que arrastra las cartas
    for k in range(7):                                                   # las cartas que chocan unas con otras al recogerlas
        _poner(v, _golpe_carta(r, 0.025, 1500, 7000), 0.04 + 0.05 * k + 0.01 * r.random(), 0.3 + 0.2 * r.random())
    _poner(v, _golpe_carta(r, 0.07, 300, 3000), 0.44, 0.9)               # el montón que se cuadra en la mano
    for k, f in enumerate((1047.0, 1319.0, 1568.0)):
        _poner(v, _nota_viva(f, 0.4, 0.16), 0.52 + 0.09 * k, 0.4 + 0.08 * k)
    return _norm(_bordes(v, 6), 0.55)


def _truco_canto():
    """El canto del truco: una palmada en la mesa y un acento enérgico de metales, dos golpes de acorde, sin voz."""
    r = np.random.default_rng(20103)
    v = np.zeros(int(SR * 0.7))
    palma = _filtro(r.standard_normal(int(SR * 0.09)), 250, 3000) * _decae(0.09, 0.018, 0.0005)
    palma += 1.2 * _seno(110, 0.09) * _decae(0.09, 0.03)                 # la madera de la mesa debajo de la mano
    _poner(v, palma, 0.0, 1.0)
    for t0, d, notas in ((0.13, 0.12, (392.0, 494.0, 587.0)), (0.28, 0.38, (523.0, 659.0, 784.0))):
        t = _t(d)
        acorde = sum(2 * ((f * t + 0.1 * j) % 1.0) - 1 for j, f in enumerate(notas))
        brillo = np.exp(-t / 0.08)                                       # el ataque abierto de un metal que se cierra enseguida
        x = _filtro(acorde, 150, 1500) * (1 - brillo) + _filtro(acorde, 150, 5000) * brillo
        _poner(v, x * np.minimum(1.0, t / 0.008) * np.minimum(1.0, (d - t) / 0.05), t0, 0.35)
    return _norm(_bordes(v, 6), 0.6)


def _bingo_bola():
    """El bombo del bingo que gira con las bolas dentro y una bola que cae por el tubo a la bandeja y se queda quieta."""
    r = np.random.default_rng(20104)
    v = np.zeros(int(SR * 1.0))
    t = _t(0.62)
    giro = 0.5 + 0.5 * np.sin(PI2 * 3.2 * t) ** 2                       # las bolas suben y caen con cada vuelta
    _poner(v, _filtro(r.standard_normal(len(t)), 150, 600) * 0.25 * np.sin(np.pi * t / 0.62), 0.0, 1.0)
    for _ in range(90):                                                  # bolas de plástico que chocan entre sí
        t0 = r.uniform(0.0, 0.58)
        f = r.uniform(2200, 4200)
        clic = _seno(f, 0.02) * _decae(0.02, 0.004, 0.0003) + 0.5 * _filtro(r.standard_normal(int(SR * 0.02)), 2000, 8000) * _decae(0.02, 0.002, 0.0003)
        _poner(v, clic, t0, 0.12 + 0.18 * giro[min(int(t0 * SR), len(giro) - 1)])
    for t0, g, f in ((0.68, 1.0, 880.0), (0.79, 0.45, 950.0), (0.85, 0.2, 1000.0)):   # la bola en la bandeja y dos botes
        golpe = _seno(f, 0.06) * _decae(0.06, 0.012) + 0.6 * _seno(f * 2.7, 0.06) * _decae(0.06, 0.006)
        golpe += 0.5 * _filtro(r.standard_normal(int(SR * 0.06)), 600, 5000) * _decae(0.06, 0.005, 0.0003)
        _poner(v, golpe, t0, g)
    tr_ = _t(0.12)
    _poner(v, _filtro(r.standard_normal(len(tr_)), 800, 3000) * np.exp(-tr_ / 0.04) * 0.15, 0.87, 1.0)   # rueda un poco y para
    return _norm(_bordes(v, 6), 0.55)


def _bingo_tienes():
    """Tienes línea o bingo: dos notas de vibráfono, suaves y claras, la segunda una quinta más arriba."""
    v = np.zeros(int(SR * 0.5))
    _poner(v, _nota_viva(659.0, 0.3, 0.12), 0.0, 0.8)
    _poner(v, _nota_viva(988.0, 0.32, 0.13), 0.17, 0.8)
    return _norm(_bordes(v, 6), 0.45)


def _bingo_premio():
    """Premio en el bingo: un aplauso corto de toda la sala y unas campanillas que suben por encima."""
    r = np.random.default_rng(20106)
    v = np.zeros(int(SR * 1.5))
    _poner(v, _aplausos(r, 1.5, n=220), 0.0, 1.0)
    for k, f in enumerate((1568.0, 1976.0, 2349.0, 3136.0)):
        _poner(v, _campana(f, 0.6, 0.25), 0.05 + 0.11 * k, 0.12)
    _poner(v, _campana(2093.0, 0.9, 0.35) + _campana(2637.0, 0.9, 0.35), 0.5, 0.1)
    return _norm(_bordes(v, 8), 0.6)


def _tragaperras_pista():
    """La historia avanza: el «clinc» metálico de la máquina y un acorde disminuido que se queda flotando, de misterio."""
    r = np.random.default_rng(20107)
    v = np.zeros(int(SR * 0.6))
    clinc = sum(g * _seno(f, 0.25, r.uniform(0, 6)) * _decae(0.25, tau) for f, g, tau in ((3150, 1.0, 0.06), (4720, 0.6, 0.04), (6610, 0.3, 0.025)))
    _poner(v, clinc, 0.0, 0.7)
    d = 0.52
    t = _t(d)
    acorde = sum(np.sin(PI2 * f * t * (1 + 0.004 * np.sin(PI2 * 5.0 * t + k))) for k, f in enumerate((220.0, 261.6, 311.1, 370.0)))
    acorde += 0.3 * sum(np.sin(PI2 * 2 * f * t) for f in (261.6, 370.0))
    env = np.minimum(1.0, t / 0.12) * np.minimum(1.0, (d - t) / 0.22)
    _poner(v, _filtro(acorde, 150, 2500) * env, 0.07, 0.22)
    return _norm(_bordes(v, 6), 0.5)


def _tragaperras_capitulo():
    """Capítulo completo: una fanfarria corta de máquina, notas de metal electrónico que suben y un acorde final con campanillas."""
    v = np.zeros(int(SR * 2.0))
    for t0, f, d in ((0.0, 392.0, 0.12), (0.12, 523.0, 0.12), (0.24, 659.0, 0.12), (0.36, 784.0, 0.32),
                     (0.72, 659.0, 0.12), (0.84, 784.0, 0.14)):
        _poner(v, _metalica(f, d + 0.06, d * 0.9), t0, 0.5)
    for f in (523.0, 659.0, 784.0, 1047.0):                              # el acorde final, largo
        _poner(v, _metalica(f, 1.0, 0.45, 0.4), 1.0, 0.3)
    for k, f in enumerate((2093.0, 2637.0, 3136.0, 4186.0, 3136.0, 4186.0)):
        _poner(v, _campana(f, 0.5, 0.2), 1.02 + 0.08 * k, 0.08)
    return _norm(_bordes(v, 10), 0.6)


def _tragaperras_cofre():
    """El cofre: el pestillo, la tapa de madera que cruje al abrirse, cae hacia atrás y las monedas que brillan dentro."""
    r = np.random.default_rng(20109)
    v = np.zeros(int(SR * 1.0))
    _poner(v, _filtro(r.standard_normal(int(SR * 0.02)), 1500, 7000) * _decae(0.02, 0.004, 0.0003), 0.0, 0.6)
    d = 0.4
    t = _t(d)
    ritmo = 35 + 45 * t / d                                              # la bisagra: la fricción que se agarra y suelta
    fase = np.cumsum(ritmo) / SR
    pulsos = (np.diff(np.floor(fase), prepend=0) > 0).astype(float)
    cruje = sum(g * _filtro(pulsos, fo * 0.85, fo * 1.15, 6) for fo, g in ((420, 1.0), (900, 0.6), (1700, 0.3)))
    _poner(v, cruje * np.sin(np.pi * t / d) * 6.0, 0.05, 1.0)
    tapa = _filtro(r.standard_normal(int(SR * 0.12)), 80, 1200) * _decae(0.12, 0.03, 0.001) + _seno(150, 0.12) * _decae(0.12, 0.04)
    _poner(v, tapa, 0.47, 0.9)                                           # la tapa cae hacia atrás
    for _ in range(26):                                                  # las monedas que se mueven y brillan
        t0 = r.uniform(0.5, 0.9)
        f = r.uniform(3000, 6500)
        moneda = sum(g * _seno(f * k, 0.12, r.uniform(0, 6)) * _decae(0.12, 0.04 / k) for k, g in ((1.0, 1.0), (1.53, 0.5), (2.41, 0.3)))
        _poner(v, moneda, t0, r.uniform(0.04, 0.12))
    return _norm(_bordes(v, 8), 0.55)


def _sonidos_casino():
    return {"mesa_guerra": _mesa_guerra(), "mesa_escoba": _mesa_escoba(), "truco_canto": _truco_canto(),
            "bingo_bola": _bingo_bola(), "bingo_tienes": _bingo_tienes(), "bingo_premio": _bingo_premio(),
            "tragaperras_pista": _tragaperras_pista(), "tragaperras_capitulo": _tragaperras_capitulo(),
            "tragaperras_cofre": _tragaperras_cofre()}
