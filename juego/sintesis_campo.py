"""Los sonidos de la comarca de Tierra Mansa (el mapa rural y la naturaleza, naturaleza.py): el ambiente de La Espesura
(bosque espeso y húmedo) y el de las Dunas de Arenisca, los monos aulladores en las copas y los cencerros de las vacas.
Cada uno con su propio generador de azar (semillas 20201 a 20204), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _bordes, _bucle, _decae, _filtro, _norm, _poner, _seno, _t


def _silbo(r, d, f0, f1, vibrato=0.0):
    """Un pájaro que silba: una nota pura que se desliza de f0 a f1, con un trino si lleva vibrato."""
    t = _t(d)
    f = f0 + (f1 - f0) * (t / d) + vibrato * f0 * np.sin(PI2 * r.uniform(18, 30) * t)
    return np.sin(PI2 * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 1.5


def _graznido(r, d, f0):
    """Un graznido ronco de pájaro grande (un tucán, un loro): pulsos ásperos con su formante."""
    t = _t(d)
    pulsos = 2 * ((f0 * t) % 1.0) - 1 + 0.4 * r.standard_normal(len(t))
    return _filtro(pulsos, 600, 2600) * np.sin(np.pi * t / d) ** 0.8


def _aullido(r, d, f0, distancia=1.0):
    """Un mono aullador: un rugido hueco y grave, de pulsos muy seguidos por una boca abierta, que se hincha a golpes.
    Con distancia, se apaga lo agudo."""
    t = _t(d)
    f = f0 * (1 + 0.08 * np.sin(PI2 * 0.6 * t + r.uniform(0, 6))) * (1 + 0.01 * r.standard_normal(len(t)).cumsum() / np.sqrt(len(t)))
    fase = np.cumsum(f) / SR
    pulso = 2 * (fase % 1.0) - 1 + 0.5 * _filtro(r.standard_normal(len(t)), 100, 2000)
    voz = sum(g * _filtro(pulso, fo * 0.8, fo * 1.25, 4) for fo, g in ((320, 1.0), (650, 0.8), (1050, 0.35)))
    golpes = 0.45 + 0.55 * np.abs(np.sin(PI2 * r.uniform(1.6, 2.4) * t)) ** 0.6       # «uoh-uoh-uoh», a empujones
    env = np.minimum(1.0, t / 0.4) * np.minimum(1.0, (d - t) / 0.6)
    return _filtro(voz * golpes * env, 60, 2200 / distancia)


def _gota(r):
    """Una gota que cae de una hoja a otra: un plop corto que baja de tono."""
    d = 0.05
    t = _t(d)
    f0 = r.uniform(900, 2200)
    return np.sin(PI2 * np.cumsum(f0 * (1 - 0.5 * t / d)) / SR) * _decae(d, 0.012, 0.001)


def _amb_tm_selva():
    """La Espesura: aire húmedo, insectos que no paran, pájaros de muchas clases, el goteo de las hojas, los aulladores
    muy lejos una vez por vuelta y un chaparrón suave que llega sobre las copas y se va. Sin cortes al repetirse."""
    r = np.random.default_rng(20201)
    d = 14.3
    t = _t(d)
    v = 0.18 * _filtro(r.standard_normal(len(t)), 120, 2500)                          # el aire húmedo y las hojas
    chicharra = _filtro(r.standard_normal(len(t)), 5200, 8000) * (0.6 + 0.4 * np.sin(PI2 * 42 * t)) ** 2
    v += 0.22 * chicharra * (0.55 + 0.45 * np.sin(PI2 * t / d * 2 + 0.7))            # las chicharras suben y bajan
    grillo = _seno(4300, d) * (np.sin(PI2 * 28 * t) > 0.3) * (np.sin(PI2 * 0.9 * t) > 0.1)
    v += 0.05 * grillo
    for _ in range(14):                                                              # silbos y trinos
        dd = r.uniform(0.15, 0.6)
        f0 = r.uniform(1800, 4200)
        _poner(v, _silbo(r, dd, f0, f0 * r.uniform(0.7, 1.4), r.choice([0.0, 0.0, 0.03])), r.uniform(0.2, d - 1.0), r.uniform(0.08, 0.22))
    for _ in range(4):                                                               # un tucán o un loro, más grave y ronco
        t0 = r.uniform(0.5, d - 1.5)
        f0 = r.uniform(25, 45)
        for k in range(int(r.integers(2, 5))):
            _poner(v, _graznido(r, 0.12, f0), t0 + 0.18 * k, 0.1)
    for _ in range(70):                                                              # el goteo de las hojas
        _poner(v, _gota(r), r.uniform(0.0, d - 0.1), r.uniform(0.04, 0.14))
    for k in range(3):                                                               # los aulladores, muy lejos
        _poner(v, _aullido(r, 3.0, r.uniform(65, 85), 3.0), 7.2 + 0.7 * k, 0.12)
    lluvia = _filtro(r.standard_normal(len(t)), 1200, 9000)                          # el chaparrón sobre las copas
    ola = np.clip(np.sin(PI2 * (t - 2.0) / 9.0), 0, None) ** 2 * (t > 2.0) * (t < 6.5)
    v += 0.4 * lluvia * ola
    for _ in range(120):
        t0 = r.uniform(2.5, 6.0)
        _poner(v, _gota(r), t0, 0.08 * np.sin(PI2 * (t0 - 2.0) / 9.0) ** 2)
    return _norm(_bucle(v, 300), 0.55)


def _amb_tm_dunas():
    """Las Dunas de Arenisca: viento seco que va y viene, la arena que se arrastra por la cresta y, de tarde en tarde, el
    zumbido grave de la arena que canta. Sin cortes al repetirse."""
    r = np.random.default_rng(20202)
    d = 12.3
    t = _t(d)
    rafagas = 0.45 + 0.35 * np.sin(PI2 * t / d * 2) + 0.2 * np.sin(PI2 * t / d * 5 + 1.3)
    viento = _filtro(r.standard_normal(len(t)), 120, 900) * rafagas
    silbo = _filtro(r.standard_normal(len(t)), 600, 1500, 6) * np.clip(rafagas - 0.55, 0, None) * 2.5
    granos = _filtro(r.standard_normal(len(t)), 3500, 10000) * (r.random(len(t)) > 0.6)      # la arena fina que corre
    arena = granos * np.clip(rafagas - 0.35, 0, None) ** 1.5
    v = 0.6 * viento + 0.25 * silbo + 0.45 * arena
    dc = 4.0                                                                         # la duna que canta: un zumbido grave
    tc = _t(dc)
    f = 96 * (1 + 0.02 * np.sin(PI2 * 0.7 * tc))
    fase = np.cumsum(f) / SR
    canto = sum((0.55 ** k) * np.sin(PI2 * fase * (k + 1)) for k in range(6)) * (1 + 0.3 * np.sin(PI2 * 7 * tc))
    canto += 0.4 * _filtro(r.standard_normal(len(tc)), 80, 400)
    _poner(v, canto * np.sin(np.pi * tc / dc) ** 2, 5.5, 0.35)
    return _norm(_bucle(v, 300), 0.4)


def _tm_mono_aullador():
    """Varios monos aulladores rugen en las copas, lejos: rugidos graves y huecos que se pisan y se contestan."""
    r = np.random.default_rng(20203)
    d = 4.0
    v = np.zeros(int(SR * d))
    for t0, dd, f0, g in ((0.0, 2.6, 72, 1.0), (0.5, 2.8, 84, 0.8), (1.1, 2.4, 64, 0.9), (1.9, 2.0, 90, 0.6)):
        _poner(v, _aullido(r, dd, f0, 1.6), t0, g)
    n = int(SR * 0.9)                                                                # el eco del bosque
    ir = _filtro(r.standard_normal(n), 150, 2000) * np.exp(-_t(0.9) / 0.18)
    ir[: int(SR * 0.03)] = 0.0
    L = len(v) + n
    eco = np.fft.irfft(np.fft.rfft(v, L) * np.fft.rfft(ir, L), L)[: len(v)]
    v = v / (np.max(np.abs(v)) or 1.0) + 0.35 * eco / (np.max(np.abs(eco)) or 1.0)
    return _norm(_bordes(v, 20), 0.6)


def _cencerro(r, f):
    """Un cencerro de chapa: un toque hueco y metálico de parciales inarmónicos, corto, con el golpe del badajo."""
    d = 0.35
    x = sum(g * _seno(f * k, d, r.uniform(0, 6)) * _decae(d, tau, 0.001) for k, g, tau in ((1.0, 1.0, 0.09), (1.47, 0.7, 0.07), (2.09, 0.5, 0.05), (2.56, 0.35, 0.04), (3.9, 0.2, 0.03)))
    return _filtro(x, 300, 6000) + 0.4 * _filtro(r.standard_normal(int(SR * d)), 800, 5000) * _decae(d, 0.008, 0.0005)


def _tm_cencerro():
    """Unas vacas que caminan: sus cencerros, cada uno con su tono, al paso de cada una; el badajo a veces da dos veces."""
    r = np.random.default_rng(20204)
    d = 2.6
    v = np.zeros(int(SR * d))
    for f, paso, t0, g in ((560.0, 0.52, 0.0, 1.0), (720.0, 0.61, 0.22, 0.7), (470.0, 0.57, 0.4, 0.55)):
        t = t0
        while t < d - 0.35:
            _poner(v, _cencerro(r, f * r.uniform(0.99, 1.01)), t, g * r.uniform(0.6, 1.0))
            if r.random() < 0.45:                                                    # el vaivén: el badajo vuelve a dar
                _poner(v, _cencerro(r, f), t + r.uniform(0.07, 0.12), g * 0.4)
            t += paso * r.uniform(0.85, 1.15)
    return _norm(_bordes(v, 30), 0.5)


def _sonidos_campo():
    return {"amb_tm_selva": _amb_tm_selva(), "amb_tm_dunas": _amb_tm_dunas(),
            "tm_mono_aullador": _tm_mono_aullador(), "tm_cencerro": _tm_cencerro()}
