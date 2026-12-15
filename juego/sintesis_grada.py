"""Los sonidos de la grada del estadio (grada.py): la grada que se lamenta cuando falla el Atlético y la que respira aliviada
cuando falla el rival, el estadio que se queda callado con el gol del rival, la grada que jalea la tarjeta al rival, la
vuvuzela, lo que se lanza al campo y un altercado en la grada.
Cada uno con su propio generador de azar (semillas 20801 a 20807), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _barrido, _bordes, _decae, _filtro, _gentio, _norm, _poner, _sierra, _t


def _coro_vocal(r, d, voces, f_lo, f_hi, curva, lo=250, hi=900):
    """Muchas voces que dicen la misma vocal a la vez, cada una a su altura, siguiendo la misma curva de tono."""
    t = _t(d)
    out = np.zeros(len(t))
    for _ in range(voces):
        fv = r.uniform(f_lo, f_hi) * curva(t) * (1 + 0.01 * np.sin(PI2 * r.uniform(4, 6) * t + r.uniform(0, 6)))
        fase = PI2 * np.cumsum(fv) / SR
        out += _filtro(2 * ((fase / PI2) % 1.0) - 1, lo, hi)
    return out / voces


def _ocasion_propia():
    """El Atlético falla: un «¡uyyy!» de pena que sube con la esperanza, se queda arriba y cae despacio, largo, con algún
    lamento suelto al final y unas palmas de ánimo."""
    r = np.random.default_rng(20801)
    d = 2.6
    t = _t(d)
    def curva(tt):
        return (1 + 0.4 * np.minimum(1.0, tt / 0.5)) * (1 - 0.32 * np.clip((tt - 0.9) / 1.4, 0.0, 1.0))
    uy = _coro_vocal(r, d, 18, 150, 300, curva)
    env = np.minimum(1.0, t / 0.45) * np.where(t < 1.0, 1.0, np.exp(-(t - 1.0) / 0.7))
    x = (uy + 0.18 * _filtro(r.standard_normal(len(t)), 300, 1300)) * env
    for t0 in (1.6, 1.9):                                       # alguien que se lamenta en voz alta
        _poner(x, _filtro(_barrido(260, 170, 0.5, "sierra"), 300, 1500) * np.sin(np.pi * _t(0.5) / 0.5), t0, 0.12)
    for k in range(5):                                          # unas palmas: «¡vamos, que entra!»
        _poner(x, _filtro(r.standard_normal(int(SR * 0.05)), 900, 5000) * _decae(0.05, 0.012), 1.9 + 0.13 * k, 0.12)
    return _norm(_bordes(x, 10), 0.5)


def _ocasion_rival():
    """El rival falla: la grada contiene la respiración y la suelta de golpe, un «¡fuuu!» de alivio que baja, con unos
    silbidos y algún aplauso al portero."""
    r = np.random.default_rng(20802)
    d = 2.3
    t = _t(d)
    tension = _gentio(r, d, 10, 120, 240) / 10.0 * np.minimum(1.0, t / 0.4) * (t < 0.55)
    alivio = _filtro(r.standard_normal(len(t)), 250, 2600) * np.where(t < 0.55, 0.0, np.exp(-(t - 0.55) / 0.45))
    def curva(tt):
        return 1 - 0.2 * np.clip((tt - 0.55) / 1.0, 0.0, 1.0)
    voces = _coro_vocal(r, d, 12, 110, 220, curva, 200, 700) * np.where(t < 0.55, 0.0, np.exp(-(t - 0.55) / 0.6))
    x = 0.4 * tension + 0.6 * alivio + 0.6 * voces
    for _ in range(8):                                          # unos pitos a los del rival
        dd = r.uniform(0.25, 0.5)
        f0 = r.uniform(2400, 3400)
        _poner(x, _barrido(f0, f0 * 0.92, dd) * np.sin(np.pi * _t(dd) / dd) ** 0.5, r.uniform(0.8, d - dd), 0.05)
    for _ in range(30):                                         # y unos aplausos al portero
        _poner(x, _filtro(r.standard_normal(int(SR * 0.04)), 900, 6000) * _decae(0.04, 0.01), r.uniform(1.0, 2.1), 0.06)
    return _norm(_bordes(x, 10), 0.5)


def _gol_rival():
    """Gol del rival: el estadio se queda callado de golpe, un murmullo bajo de decepción y, al fondo y lejos, un puñado de
    visitantes que lo celebran."""
    r = np.random.default_rng(20803)
    d = 3.2
    t = _t(d)
    murmullo = _gentio(r, d, 14, 100, 190) / 14.0
    murmullo = _filtro(murmullo, 120, 900) * (0.25 + 0.75 * np.exp(-t / 0.35)) * np.minimum(1.0, (d - t) / 0.8)
    lejos = _gentio(r, d, 6, 200, 380, 1.3) / 6.0 * np.minimum(1.0, np.maximum(0.0, t - 0.4) / 0.3) * np.minimum(1.0, (d - t) / 0.6)
    lejos = _filtro(lejos, 400, 2200)                           # la alegría del rincón visitante, apagada por la distancia
    for k in range(4):
        _poner(lejos, _filtro(r.standard_normal(int(SR * 0.2)), 40, 170) * _decae(0.2, 0.06), 0.8 + 0.45 * k, 0.4)
    x = 0.8 * murmullo + 0.45 * lejos
    return _norm(_bordes(x, 10), 0.45)


def _tarjeta_rival():
    """Tarjeta al rival: la grada lo jalea con un «¡fuera, fuera!» rítmico, palmas al compás y alguna risa."""
    r = np.random.default_rng(20804)
    d = 2.6
    x = np.zeros(int(SR * d))
    for t0, f in ((0.15, 300.0), (0.45, 250.0), (1.05, 300.0), (1.35, 250.0)):     # «¡fue-ra!», dos veces
        dd = 0.28
        _poner(x, _coro_vocal(r, dd, 14, f * 0.8, f * 1.2, np.ones_like, 280, 1100) * np.sin(np.pi * _t(dd) / dd), t0, 1.0)
    for k in range(10):                                         # las palmas
        palma = sum(_filtro(r.standard_normal(int(SR * 0.05)), 900, 6000) * _decae(0.05, 0.012) for _ in range(3))
        _poner(x, palma, 0.15 + 0.3 * k, 0.25)
    t = _t(d)
    x += 0.15 * _gentio(r, d, 10, 160, 320, 1.2) / 10.0 * np.minimum(1.0, t / 0.3)
    return _norm(_bordes(x, 10), 0.5)


def _vuvuzela():
    """Una vuvuzela: el bocinazo de plástico, una nota grave de lengüeta con muchos armónicos, que entra de golpe, se
    tambalea con el aliento y se corta."""
    r = np.random.default_rng(20805)
    d = 1.6
    t = _t(d)
    f = 233.0 * (1 + 0.012 * np.sin(PI2 * 5.5 * t) + 0.02 * np.convolve(r.standard_normal(len(t)), np.ones(1500) / 1500, "same")) * (1 - 0.02 * np.exp(-t / 0.05))
    fase = np.cumsum(f) / SR
    lengueta = np.tanh(3.0 * (2 * (fase % 1.0) - 1))           # la lengüeta saturada que da el zumbido
    x = _filtro(lengueta, 180, 4200) + 0.5 * _filtro(lengueta, 900, 1600)
    x += 0.08 * _filtro(r.standard_normal(len(t)), 1500, 6000)  # el aire del soplido
    env = np.minimum(1.0, t / 0.04) * np.minimum(1.0, (d - t) / 0.08) * (0.85 + 0.15 * np.sin(PI2 * 3.0 * t))
    return _norm(_bordes(x * env, 6), 0.5)


def _lanzamiento():
    """Algo lanzado al campo: el silbido del aire al pasar, el golpe blando en el césped y la grada que murmura y pita."""
    r = np.random.default_rng(20806)
    d = 2.4
    x = np.zeros(int(SR * d))
    dd = 0.55
    tt = _t(dd)
    aire = _filtro(r.standard_normal(len(tt)), 900, 5000) * np.sin(np.pi * tt / dd) ** 2 * (0.6 + 0.4 * np.sin(PI2 * 9 * tt))
    _poner(x, aire, 0.05, 0.5)
    golpe = _filtro(r.standard_normal(int(SR * 0.12)), 60, 700) * _decae(0.12, 0.03) + 0.7 * np.sin(PI2 * 90 * _t(0.12)) * _decae(0.12, 0.04)
    _poner(x, golpe, 0.62, 0.9)
    t = _t(d)
    mur = _gentio(r, d, 10, 120, 260) / 10.0 * np.clip((t - 0.7) / 0.4, 0.0, 1.0) * np.minimum(1.0, (d - t) / 0.5)
    x += 0.45 * mur
    for _ in range(10):
        ds = r.uniform(0.25, 0.6)
        f0 = r.uniform(2300, 3500)
        _poner(x, _barrido(f0, f0 * 0.9, ds) * np.sin(np.pi * _t(ds) / ds) ** 0.5, r.uniform(0.9, d - ds), 0.06)
    return _norm(_bordes(x, 8), 0.5)


def _altercado():
    """Un altercado en la grada: gritos encarados de varias voces, empujones contra los asientos de plástico y la gente
    de alrededor que protesta."""
    r = np.random.default_rng(20807)
    d = 2.8
    x = np.zeros(int(SR * d))
    for t0, f0, f1, dd in ((0.0, 230, 300, 0.5), (0.45, 180, 240, 0.55), (0.95, 260, 320, 0.45), (1.4, 170, 230, 0.6), (1.9, 240, 290, 0.5)):
        grito = _filtro(_barrido(f0, f1, dd, "sierra") + 0.3 * r.standard_normal(int(SR * dd)), 300, 2600)
        _poner(x, grito * np.sin(np.pi * _t(dd) / dd) ** 0.7, t0, 0.35)
    for t0 in (0.55, 1.15, 1.7):                                # empujones contra los asientos
        golpe = _filtro(r.standard_normal(int(SR * 0.15)), 80, 1800) * _decae(0.15, 0.03) + 0.4 * _sierra(140, 0.15) * _decae(0.15, 0.02)
        _poner(x, golpe, t0, 0.7)
    t = _t(d)
    x += 0.3 * _gentio(r, d, 12, 140, 300, 1.2) / 12.0 * np.minimum(1.0, t / 0.6)
    return _norm(_bordes(x, 8), 0.55)


def _sonidos_grada():
    return {"estadio_ocasion_propia": _ocasion_propia(), "estadio_ocasion_rival": _ocasion_rival(), "estadio_gol_rival": _gol_rival(),
            "estadio_tarjeta_rival": _tarjeta_rival(), "vuvuzela": _vuvuzela(), "estadio_lanzamiento": _lanzamiento(),
            "estadio_altercado": _altercado()}
