"""Los sonidos del cuidado del pelo y de la ropa de la 1.8.9: el peine o el cepillo que pasa por el pelo y el secador de
mano (peinado.py: peinarte en casa, en el hotel o en el gimnasio, y lavar y peinar en la peluquería); la aguja que
atraviesa la tela, el hilo que se tensa y el corte de tijera del zurcido (ropa_usada.py: zurcir en casa y los arreglos de
costura), y la bolsa de tela llena que se deja en el contenedor de ropa usada (donar).

Pensados para oírse con auriculares: suaves, sin agudos que piten (casi todo cae por debajo de los 6500 Hz) y
normalizados por debajo de los demás golpes del juego.
Cada uno con su propio generador de azar (semillas 21920 a 21923), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _bordes, _decae, _filtro, _norm, _poner, _seno, _t


# ------------------------------------------------------------------ ayudantes
def _roce(r, d, lo=600.0, hi=4500.0):
    """Un roce de tela o de pelo: ruido de banda que entra y sale en arco."""
    t = _t(d)
    return _filtro(r.standard_normal(len(t)), lo, hi) * np.sin(np.pi * t / d) ** 1.5


def _pasada_peine(r, d=0.42, dientes=900.0, lo=1200.0, hi=5200.0):
    """Una pasada del peine: los dientes van enganchando los mechones (muchos tics diminutos, más seguidos en el centro
    de la pasada) sobre el siseo del pelo que se desliza."""
    n = int(SR * d)
    v = np.zeros(n)
    t0 = 0.004
    k = int(SR * 0.0025)
    tic = _filtro(r.standard_normal(k), lo, hi) * np.exp(-np.arange(k) / (SR * 0.0005))
    while t0 < d - 0.006:
        arco = np.sin(np.pi * t0 / d)
        _poner(v, tic, t0, r.uniform(0.25, 1.0) * arco)
        t0 += 1.0 / (dientes * (0.35 + 0.65 * arco)) * r.uniform(0.5, 1.5)
    return v + 0.35 * _roce(r, d, 700, 4200)


# ------------------------------------------------------------------ el pelo
def _peine_pelo():
    """El peine o el cepillo pasando por el pelo: cuatro pasadas de arriba abajo, la tercera se engancha un momento en un
    nudo, y el peine que se deja sobre el lavabo."""
    r = np.random.default_rng(21920)
    d = 2.0
    v = np.zeros(int(SR * d))
    for i, (t0, dd) in enumerate(((0.04, 0.4), (0.5, 0.36), (0.93, 0.44), (1.42, 0.34))):
        p = _pasada_peine(r, dd, dientes=r.uniform(750, 1000))
        if i == 2:                                                                   # un nudo: la pasada se frena y tira
            tt = _t(dd)
            p *= 1 + 0.9 * np.exp(-((tt - 0.2) / 0.03) ** 2)
        _poner(v, p, t0, r.uniform(0.75, 1.0))
    k = int(SR * 0.06)                                                               # el peine sobre el lavabo
    golpe = _filtro(r.standard_normal(k), 500, 3500) * np.exp(-np.arange(k) / (SR * 0.006))
    golpe += 0.5 * _seno(1350, 0.06) * _decae(0.06, 0.012)
    _poner(v, golpe, 1.84, 0.45)
    return _norm(_bordes(_filtro(v, 150, 6000), 8), 0.5)


def _secador_pelo():
    """El secador de mano: el motor pequeño que arranca y silba con las aspas, el aire que sale a chorro; a mitad, el clic
    del mando a la potencia fuerte (más agudo y más aire), y al final se apaga y el motor se frena."""
    r = np.random.default_rng(21921)
    d = 4.0
    t = _t(d)
    n = len(t)
    clic, fin = 1.75, 3.55
    subir = np.clip((t - clic) / 0.35, 0, 1)
    arranque = np.minimum(1.0, t / 0.35)
    parada = np.clip((d - 0.05 - t) / (d - 0.05 - fin), 0, 1)
    marcha = arranque * np.where(t < fin, 1.0, parada ** 0.7)
    rps = (210 + 70 * subir) * (0.55 + 0.45 * marcha)                               # vueltas por segundo del motor
    fase = np.cumsum(rps) / SR
    motor = sum(g * np.sin(PI2 * k * fase) for k, g in ((1, 0.35), (2, 0.5), (3, 0.2), (6, 0.12)))     # el zumbido del motor
    aspas = np.sin(PI2 * 5 * fase) * 0.22                                            # cinco aspas que silban
    aire = _filtro(r.standard_normal(n), 250, 3800) * (0.7 + 0.5 * subir)            # el chorro de aire caliente
    aire += 0.4 * _filtro(r.standard_normal(n), 80, 600) * (0.6 + 0.4 * subir)
    temblor = 1 + 0.05 * _filtro(r.standard_normal(n), hi=8) * 30                    # la mano que lo mueve
    v = (0.6 * motor + aspas + 0.55 * aire / (np.max(np.abs(aire)) or 1.0) * 2.2) * marcha * np.clip(temblor, 0.85, 1.15)
    for t0 in (0.02, clic, fin):                                                     # los clics del mando
        k = int(SR * 0.02)
        _poner(v, _filtro(r.standard_normal(k), 900, 4500) * np.exp(-np.arange(k) / (SR * 0.002)), t0, 0.9)
    return _norm(_bordes(_filtro(v, 70, 6500), 10), 0.48)


# ------------------------------------------------------------------ la ropa
def _zurcir_ropa():
    """El zurcido: la aguja que pincha y atraviesa la tela con un golpecito seco, el hilo que corre tirante con su roce
    áspero, tres puntadas, y al final dos cortes de tijera pequeños que rematan el hilo."""
    r = np.random.default_rng(21922)
    d = 3.0
    v = np.zeros(int(SR * d))
    for t0 in (0.05, 0.75, 1.45):
        k = int(SR * 0.012)                                                          # la aguja atraviesa la tela
        pincha = _filtro(r.standard_normal(k), 1200, 4500) * np.exp(-np.arange(k) / (SR * 0.0015))
        _poner(v, pincha, t0, 0.7)
        _poner(v, _filtro(r.standard_normal(int(SR * 0.08)), 400, 2500) * _decae(0.08, 0.02), t0 + 0.012, 0.35)       # la tela que cede
        dd = r.uniform(0.42, 0.5)                                                    # el hilo que corre y se tensa
        tt = _t(dd)
        hilo = _filtro(r.standard_normal(len(tt)), 900, 4200)
        hilo *= (0.55 + 0.45 * np.abs(np.sin(PI2 * r.uniform(35, 50) * tt)))          # roce a tirones (pega y suelta)
        hilo *= np.minimum(1.0, tt / 0.05) * np.clip((dd - tt) / 0.08, 0, 1) * (0.5 + 0.5 * tt / dd)
        tono = _seno(r.uniform(520, 640), dd) * np.clip((tt - dd * 0.6) / (dd * 0.4), 0, 1) * 0.15                 # tirante al final
        _poner(v, hilo + tono * np.clip((dd - tt) / 0.06, 0, 1), t0 + 0.1, 0.45)
    for t0 in (2.3, 2.55):                                                           # la tijera remata el hilo
        k = int(SR * 0.05)
        corte = _filtro(r.standard_normal(k), 1500, 6000) * _decae(0.05, 0.007)
        corte += 0.5 * (_seno(2900 + 200 * r.random(), 0.05) + 0.4 * _seno(4300, 0.05)) * _decae(0.05, 0.006)
        _poner(v, corte, t0, 0.65)
        _poner(v, _roce(r, 0.12, 1500, 5000), t0 - 0.1, 0.12)                      # las hojas que se rozan al cerrar
    return _norm(_bordes(_filtro(v, 200, 6500), 8), 0.5)


def _ropa_donar():
    """La bolsa de tela llena de ropa: se levanta con su roce, cae blanda dentro del contenedor de chapa, que retumba
    grave y apagado, la ropa se asienta y la trampilla vuelve a su sitio."""
    r = np.random.default_rng(21923)
    d = 2.0
    v = np.zeros(int(SR * d))
    _poner(v, _roce(r, 0.45, 400, 3200), 0.03, 0.4)                                 # la bolsa que se coge y se mete por la boca
    tb = _t(0.6)                                                                     # el golpe blando en el fondo
    blando = _filtro(r.standard_normal(len(tb)), 60, 700) * np.exp(-tb / 0.06)
    chapa = sum(g * np.sin(PI2 * f * tb + r.uniform(0, PI2)) * np.exp(-tb / tau)
                for f, g, tau in ((118, 1.0, 0.22), (187, 0.6, 0.16), (262, 0.4, 0.12), (431, 0.2, 0.08)))
    _poner(v, blando + 0.35 * chapa, 0.62, 0.9)
    _poner(v, _roce(r, 0.4, 300, 2500) * 0.8, 0.7, 0.3)                              # la ropa que se asienta dentro
    k = int(SR * 0.35)                                                               # la trampilla que vuelve
    tk = np.arange(k) / SR
    trampilla = _filtro(r.standard_normal(k), 300, 2500) * np.exp(-tk / 0.01)
    trampilla += sum(g * np.sin(PI2 * f * tk) * np.exp(-tk / 0.07) for f, g in ((340, 0.5), (590, 0.3), (980, 0.15)))
    _poner(v, trampilla, 1.38, 0.4)
    return _norm(_bordes(_filtro(v, 50, 6000), 8), 0.55)


def _sonidos_cuidados():
    return {"peine_pelo": _peine_pelo(), "secador_pelo": _secador_pelo(), "zurcir_ropa": _zurcir_ropa(), "ropa_donar": _ropa_donar()}
