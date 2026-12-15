"""Los sonidos del trabajo de periodista (periodismo.py) y del furgón blindado robado (furgon_blindado.py): la redacción
con sus teléfonos y teclados, el tecleo de la crónica, la grabadora de una entrevista, la radial que corta la puerta del
furgón, la puerta de la caja fuerte que cede y la tinta antirrobo que revienta.
Cada uno con su propio generador de azar (semillas 21881 a 21886), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _bordes, _bucle, _filtro, _metal, _murmullo, _norm, _poner, _t


def _tecla(r, fuerte=1.0):
    """Una tecla: el clic del plástico y el golpe sordo del final del recorrido."""
    n = int(SR * 0.03)
    k = np.arange(n)
    clic = _filtro(r.standard_normal(n), 2500, 9000) * np.exp(-k / (SR * 0.002))
    golpe = _filtro(r.standard_normal(n), 300, 1500) * np.exp(-k / (SR * 0.006))
    return fuerte * (0.7 * clic + 0.5 * golpe)


def _timbre_telefono(r, d=0.9):
    """Un teléfono de mesa que suena a lo lejos: dos tonos que se alternan muy deprisa."""
    t = _t(d)
    tono = np.where(np.sin(PI2 * 20 * t) > 0, np.sin(PI2 * 1300 * t), np.sin(PI2 * 1650 * t))
    return _filtro(tono, 500, 3500) * np.minimum(1.0, t / 0.01) * np.minimum(1.0, (d - t) / 0.05)


def _pr_redaccion():
    """La redacción: gente hablando, teclados a ráfagas, un teléfono que suena al fondo y alguien que pasa papeles."""
    r = np.random.default_rng(21881)
    d = 3.2
    v = _murmullo(d, r, voces=9) * 0.35
    t0 = 0.0
    while t0 < d - 0.1:                                              # dos o tres teclados a la vez, con sus pausas
        for _ in range(r.integers(4, 10)):
            _poner(v, _tecla(r, r.uniform(0.4, 0.8)), t0, 0.5)
            t0 += r.uniform(0.07, 0.16)
        t0 += r.uniform(0.2, 0.5)
    _poner(v, _timbre_telefono(r), 0.9, 0.18)
    _poner(v, _timbre_telefono(r), 2.1, 0.15)
    tp = _t(0.35)
    papel = _filtro(r.standard_normal(len(tp)), 1500, 7000) * np.sin(np.pi * tp / 0.35) ** 2
    _poner(v, papel, 1.6, 0.25)
    return _norm(_bordes(_filtro(v, 80, 9000), 20), 0.5)


def _pr_teclear():
    """El tecleo de la crónica: deprisa, con la barra espaciadora más grave y el retorno de carro de vez en cuando."""
    r = np.random.default_rng(21882)
    d = 2.4
    v = np.zeros(int(SR * d))
    t0 = 0.05
    while t0 < d - 0.2:
        palabra = r.integers(3, 8)
        for _ in range(palabra):
            _poner(v, _tecla(r, r.uniform(0.7, 1.0)), t0, 0.8)
            t0 += r.uniform(0.06, 0.11)
        n = int(SR * 0.05)
        barra = _filtro(r.standard_normal(n), 150, 900) * np.exp(-np.arange(n) / (SR * 0.01))
        _poner(v, barra, t0, 0.9)                                    # la barra espaciadora, grave y larga
        t0 += r.uniform(0.12, 0.2)
    n = int(SR * 0.12)
    retorno = _filtro(r.standard_normal(n), 400, 3000) * np.exp(-np.arange(n) / (SR * 0.025))
    _poner(v, retorno, d - 0.18, 1.0)                                # el punto y aparte, con fuerza
    return _norm(_bordes(v, 6), 0.55)


def _pr_entrevista():
    """La grabadora: el clic del botón, el siseo de la cinta y una voz que contesta, sin que se entienda, de cerca."""
    r = np.random.default_rng(21883)
    d = 2.0
    v = np.zeros(int(SR * d))
    n = int(SR * 0.04)
    clic = _filtro(r.standard_normal(n), 1200, 6000) * np.exp(-np.arange(n) / (SR * 0.004))
    _poner(v, clic, 0.0, 1.0)
    ts = _t(1.85)
    siseo = _filtro(r.standard_normal(len(ts)), 3000, 9000) * 0.05 * np.minimum(1.0, ts / 0.05)
    _poner(v, siseo, 0.08, 1.0)
    tv = _t(1.4)
    f0 = 140 + 25 * np.sin(PI2 * 0.8 * tv) + 15 * np.sin(PI2 * 2.3 * tv)
    fase = np.cumsum(f0) / SR
    pulso = 2 * (fase % 1.0) - 1
    silabas = (0.5 + 0.5 * np.sin(PI2 * 4.2 * tv)) ** 2 * (np.sin(PI2 * 0.9 * tv + 0.4) > -0.5)
    voz = sum(g * _filtro(pulso, fo * 0.8, fo * 1.2, 4) for fo, g in ((600, 1.0), (1100, 0.6), (2400, 0.25))) * silabas
    voz = _filtro(voz, 300, 3400)                                    # el micrófono pequeño de la grabadora
    _poner(v, voz * np.sin(np.pi * tv / 1.4) ** 0.3, 0.3, 0.7)
    _poner(v, clic * 0.6, 1.9, 1.0)
    return _norm(_bordes(v, 6), 0.5)


def _fb_radial():
    """La radial cortando acero, en bucle: el motor que chilla, el disco que muerde y las chispas que saltan."""
    r = np.random.default_rng(21884)
    d = 2.2
    t = _t(d)
    carga = 1.0 - 0.08 * (0.5 + 0.5 * np.sin(PI2 * 1.8 * t))         # el disco frena un poco al apretar
    f = 180 * carga
    fase = np.cumsum(f) / SR
    motor = sum(g * np.sin(PI2 * fase * k) for k, g in ((1, 0.5), (2, 0.4), (3, 0.3), (5, 0.2), (8, 0.15)))
    chirrido = _filtro(r.standard_normal(len(t)), 2500, 9000) * (0.6 + 0.4 * np.sin(PI2 * 1.8 * t + 1.0))
    chillido = np.sin(PI2 * np.cumsum(3400 * carga) / SR) * 0.15
    v = 0.4 * _filtro(motor, 100, 3000) + 0.7 * chirrido + chillido
    for _ in range(60):                                              # chispas
        n = int(SR * 0.006)
        _poner(v, _filtro(r.standard_normal(n), 4000, 12000) * np.exp(-np.arange(n) / (SR * 0.001)), r.uniform(0, d - 0.01), r.uniform(0.1, 0.35))
    return _norm(_bucle(v, 80), 0.6)


def _fb_abrir():
    """La puerta de la caja fuerte que cede: un último golpe, el cerrojo que salta, las bisagras que chirrían y la puerta que choca."""
    r = np.random.default_rng(21885)
    d = 2.6
    v = np.zeros(int(SR * d))
    _poner(v, _metal(140, 0.8, 0.25, r), 0.0, 1.0)                  # el último golpe de palanca
    _poner(v, _metal(420, 0.4, 0.08, r), 0.55, 0.7)                 # el cerrojo que salta
    tb = _t(1.1)
    frec = 520 + 260 * np.sin(np.pi * tb / 1.1) + 40 * np.sin(PI2 * 7 * tb)
    bisagra = np.sin(PI2 * np.cumsum(frec) / SR) * (0.5 + 0.5 * (r.random(len(tb)) > 0.4))
    bisagra = _filtro(bisagra, 300, 3000) * np.sin(np.pi * tb / 1.1) * 0.35
    _poner(v, bisagra, 0.8, 1.0)
    _poner(v, _metal(95, 0.7, 0.3, r), 1.95, 0.9)                   # la puerta pesada que choca al abrirse del todo
    return _norm(_bordes(v, 8), 0.7)


def _fb_tinta():
    """La tinta antirrobo: el petardo seco del cartucho, el silbido del humo de colores y el papel que se moja."""
    r = np.random.default_rng(21886)
    d = 1.8
    v = np.zeros(int(SR * d))
    n = int(SR * 0.05)
    pum = _filtro(r.standard_normal(n), 200, 4000) * np.exp(-np.arange(n) / (SR * 0.008))
    _poner(v, pum, 0.0, 1.0)
    th = _t(1.4)
    humo = _filtro(r.standard_normal(len(th)), 1500, 6000) * np.exp(-th / 0.5) * 0.5
    _poner(v, humo, 0.03, 1.0)
    for _ in range(14):                                               # gotas sobre los billetes
        m = int(SR * 0.02)
        _poner(v, _filtro(r.standard_normal(m), 800, 3500) * np.exp(-np.arange(m) / (SR * 0.004)), r.uniform(0.2, 1.6), r.uniform(0.1, 0.25))
    return _norm(_bordes(v, 6), 0.6)


def _sonidos_prensa():
    return {"pr_redaccion": _pr_redaccion(), "pr_teclear": _pr_teclear(), "pr_entrevista": _pr_entrevista(),
            "fb_radial": _fb_radial(), "fb_abrir": _fb_abrir(), "fb_tinta": _fb_tinta()}
