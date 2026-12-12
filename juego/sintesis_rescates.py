"""Los sonidos de los rescates graves (emergencias.py) y del informante del periódico (informante.py): la voz de quien
pide ayuda bajo los escombros y el quejido de quien casi no puede, de hombre y de mujer; la fuga de gas, el cable que
echa chispas, la estructura que cruje antes de ceder y la rotativa que saca la portada.
Cada uno con su propio generador de azar (semillas 19901 a 19908), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _bordes, _filtro, _norm, _poner, _t


def _voz(f0, d, formantes, r, aire=0.1, temblor=0.0):
    """Una vocal sostenida: pulsos glotales (diente de sierra con un poco de vibrato) por sus formantes, con aire."""
    t = _t(d)
    f = f0 * (1 + 0.012 * np.sin(PI2 * 5.0 * t) + temblor * np.convolve(r.standard_normal(len(t)), np.ones(800) / 800, "same"))
    fase = np.cumsum(f) / SR
    pulso = 2 * (fase % 1.0) - 1
    voz = sum(g * _filtro(pulso, fo * 0.85, fo * 1.18, 6) for fo, g in formantes)
    return voz + aire * _filtro(r.standard_normal(len(t)), 600, 4000)


def _ayuda(f0, r, formantes_a, formantes_u):
    """«¡A-yu-da!» dos veces, apagado por los cascotes: la voz pasa por un filtro muy grave, como a través de una losa,
    con un golpe en una piedra entre una llamada y otra y tierra que cae."""
    v = np.zeros(int(SR * 2.4))
    for t0, sube in ((0.0, 1.0), (1.25, 1.06)):                     # la segunda llamada, un poco más desesperada
        for k, (dur, fs, tono) in enumerate(((0.16, formantes_a, 1.0), (0.14, formantes_u, 1.12), (0.34, formantes_a, 0.92))):
            s = _voz(f0 * tono * sube, dur, fs, r)
            tt = _t(dur)
            s *= np.minimum(1.0, tt / 0.03) * np.minimum(1.0, (dur - tt) / 0.06)
            _poner(v, s, t0 + (0.0, 0.17, 0.32)[k], 1.0)
    v = _filtro(v, 90, 650, 4)                                      # todo lo agudo se queda en los escombros
    golpe = _filtro(r.standard_normal(int(SR * 0.06)), 120, 900) * np.exp(-_t(0.06) / 0.012)
    for t0 in (0.85, 1.0):
        _poner(v, golpe, t0, 0.9)                                   # golpea una piedra para que le oigan
    tierra = np.zeros(len(v))
    for _ in range(40):
        g = r.uniform(0.0, 2.3)
        _poner(tierra, _filtro(r.standard_normal(200), 1500, 6000) * np.exp(-np.arange(200) / 40), g, r.uniform(0.03, 0.1))
    return _norm(_bordes(v + tierra, 6), 0.55)


def _rescate_atrapado():
    r = np.random.default_rng(19901)
    return _ayuda(150.0, r, ((700, 1.0), (1150, 0.6)), ((320, 1.0), (800, 0.5)))


def _rescate_atrapada():
    r = np.random.default_rng(19902)
    return _ayuda(255.0, r, ((850, 1.0), (1400, 0.6)), ((380, 1.0), (950, 0.5)))


def _quejido(f0, r, formantes):
    """Un «mmm» largo que se cae, casi sin voz y con mucho aire, y una respiración corta y temblona: alguien muy grave."""
    d = 1.6
    t = _t(d)
    v = np.zeros(int(SR * 2.3))
    f = f0 * (1.0 - 0.18 * t / d)
    fase = np.cumsum(f * (1 + 0.02 * np.sin(PI2 * 6.5 * t))) / SR
    pulso = np.sin(PI2 * fase) + 0.35 * np.sin(PI2 * 2 * fase) + 0.12 * np.sin(PI2 * 3 * fase)
    nasal = sum(g * _filtro(pulso, fo * 0.8, fo * 1.25, 4) for fo, g in formantes)
    aire = _filtro(r.standard_normal(len(t)), 400, 2500) * 0.45
    env = np.sin(np.pi * t / d) ** 1.2 * (0.75 + 0.25 * np.sin(PI2 * 3.0 * t))     # tiembla, le cuesta sostenerlo
    _poner(v, (0.6 * nasal + aire) * env, 0.0, 1.0)
    tr_ = _t(0.45)
    respira = _filtro(r.standard_normal(len(tr_)), 500, 2200) * np.sin(np.pi * tr_ / 0.45) ** 2 * (0.6 + 0.4 * np.sin(PI2 * 11 * tr_))
    _poner(v, respira, 1.75, 0.5)
    return _norm(_bordes(_filtro(v, 70, 3000), 10), 0.45)


def _quejido_debil():
    r = np.random.default_rng(19903)
    return _quejido(115.0, r, ((250, 1.0), (520, 0.5), (900, 0.2)))


def _quejido_debil_mujer():
    r = np.random.default_rng(19904)
    return _quejido(205.0, r, ((300, 1.0), (640, 0.5), (1100, 0.2)))


def _fuga_gas():
    """El siseo agudo y constante de una tubería de gas rota, con el aleteo del chorro y un silbido fino."""
    r = np.random.default_rng(19905)
    d = 1.5
    t = _t(d)
    chorro = _filtro(r.standard_normal(len(t)), 2500, 11000) * (0.85 + 0.15 * np.sin(PI2 * 17 * t + 0.6 * np.sin(PI2 * 1.3 * t)))
    silbido = np.sin(PI2 * np.cumsum(5200 + 60 * np.sin(PI2 * 0.7 * t)) / SR) * 0.12
    cuerpo = _filtro(r.standard_normal(len(t)), 700, 2000) * 0.25
    env = np.minimum(1.0, t / 0.08) * np.minimum(1.0, (d - t) / 0.15)
    return _norm(_bordes((chorro + silbido + cuerpo) * env, 6), 0.45)


def _chispas_cable():
    """Un cable pelado que chisporrotea: chasquidos secos a ráfagas, el zumbido de la corriente y un arco que crepita."""
    r = np.random.default_rng(19906)
    d = 1.3
    t = _t(d)
    v = 0.12 * np.sign(np.sin(PI2 * 50 * t)) * _filtro(np.ones(len(t)), hi=900)    # el zumbido de la red, áspero
    v = _filtro(v, 80, 1500)
    for t0, n in ((0.05, 7), (0.5, 4), (0.85, 9)):                                # tres ráfagas de chispas
        for _ in range(n):
            ch = r.standard_normal(int(SR * 0.012)) * np.exp(-np.arange(int(SR * 0.012)) / (SR * 0.002))
            _poner(v, _filtro(ch, 2000, 12000), t0 + r.uniform(0.0, 0.22), r.uniform(0.6, 1.0))
        ta = _t(0.2)
        arco = _filtro(r.standard_normal(len(ta)), 1500, 8000) * (r.random(len(ta)) > 0.82) * np.exp(-ta / 0.08)
        _poner(v, arco, t0 + 0.02, 0.7)
    return _norm(_bordes(v, 4), 0.6)


def _estructura_cruje():
    """Vigas y forjado que gimen bajo el peso: un crujido grave que se arrastra, chasquidos del hormigón y polvo que cae."""
    r = np.random.default_rng(19907)
    d = 2.4
    t = _t(d)
    ritmo = 28 + 22 * np.sin(np.pi * t / d) + 6 * np.sin(PI2 * 0.9 * t)           # la fricción que se agarra y suelta
    fase = np.cumsum(ritmo) / SR
    pulsos = (np.diff(np.floor(fase), prepend=0) > 0).astype(float) * (0.6 + 0.4 * r.random(len(t)))
    gemido = sum(g * _filtro(pulsos, fo * 0.85, fo * 1.15, 6) for fo, g in ((160, 1.0), (310, 0.7), (520, 0.4)))
    gemido *= np.sin(np.pi * t / d) ** 0.7
    fondo = _filtro(r.standard_normal(len(t)), 30, 120) * 0.6 * np.sin(np.pi * t / d)   # el edificio entero que se queja
    v = gemido * 3.0 + fondo
    for t0 in (0.7, 1.55, 2.0):                                                     # el hormigón que se raja
        ch = _filtro(r.standard_normal(int(SR * 0.08)), 200, 2500) * np.exp(-_t(0.08) / 0.015)
        _poner(v, ch, t0, 0.35)
    for _ in range(30):
        _poner(v, _filtro(r.standard_normal(300), 1200, 5000) * np.exp(-np.arange(300) / 60), r.uniform(1.6, 2.35), r.uniform(0.05, 0.15))
    return _norm(_bordes(v, 10), 0.7)


def _rotativa():
    """La rotativa del periódico que arranca: el golpe de los rodillos que coge velocidad, el papel que corre y el pliego que cae."""
    r = np.random.default_rng(19908)
    d = 2.6
    v = np.zeros(int(SR * d))
    t0, paso = 0.0, 0.32
    while t0 < 2.1:                                                                 # golpe y clac, cada vez más seguidos
        tg = _t(0.09)
        golpe = np.sin(PI2 * (110 - 40 * tg / 0.09) * tg) * np.exp(-tg / 0.03) + 0.5 * _filtro(r.standard_normal(len(tg)), 300, 2000) * np.exp(-tg / 0.015)
        _poner(v, golpe, t0, 0.8)
        clac = _filtro(r.standard_normal(int(SR * 0.025)), 2500, 9000) * np.exp(-_t(0.025) / 0.005)
        _poner(v, clac, t0 + paso * 0.5, 0.45)
        t0 += paso
        paso = max(0.12, paso * 0.86)
    tp = _t(2.1)
    papel = _filtro(r.standard_normal(len(tp)), 1800, 7000) * np.minimum(1.0, tp / 1.2) * 0.25
    _poner(v, papel, 0.2, 1.0)
    tf = _t(0.3)
    pliego = _filtro(r.standard_normal(len(tf)), 600, 4000) * np.exp(-tf / 0.07)    # el pliego doblado cae en la bandeja
    _poner(v, pliego, 2.25, 0.7)
    return _norm(_bordes(v, 6), 0.55)


def _sonidos_rescates():
    return {"rescate_atrapado": _rescate_atrapado(), "rescate_atrapada": _rescate_atrapada(),
            "quejido_debil": _quejido_debil(), "quejido_debil_mujer": _quejido_debil_mujer(),
            "fuga_gas": _fuga_gas(), "chispas_cable": _chispas_cable(), "estructura_cruje": _estructura_cruje(), "rotativa": _rotativa()}
