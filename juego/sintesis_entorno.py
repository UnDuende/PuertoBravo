"""Los sonidos de los sucesos del campo y del mar (sucesos_entorno.py): la oveja, la gallina, el relincho del caballo y el
cerdo de los animales extraviados; la llamada de socorro por la radio del barco, el silbato del náufrago, el barco a la
deriva y los garfios del abordaje.
Cada uno con su propio generador de azar (semillas 20301 a 20308), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _bordes, _filtro, _metal, _norm, _poner, _t


def _vocal(f0, formantes, r, aire=0.08):
    """Pulsos de una garganta (diente de sierra) por sus formantes, con algo de aire: la voz de un animal."""
    fase = np.cumsum(f0) / SR
    pulso = 2 * (fase % 1.0) - 1
    voz = sum(g * _filtro(pulso, fo * 0.8, fo * 1.25, 4) for fo, g in formantes)
    return voz + aire * _filtro(r.standard_normal(len(f0)), 500, 5000)


def _oveja():
    """«Beeeh»: un balido temblón, con la voz que vibra deprisa y cae al final, dos veces."""
    r = np.random.default_rng(20301)
    v = np.zeros(int(SR * 2.0))
    for t0, d, alto in ((0.02, 0.75, 1.0), (1.05, 0.85, 0.93)):
        t = _t(d)
        f0 = alto * (330 + 40 * np.sin(np.pi * t / d) - 60 * np.maximum(0.0, t / d - 0.6)) * (1 + 0.06 * np.sin(PI2 * 7.5 * t))
        s = _vocal(f0, ((700, 1.0), (1500, 0.7), (2600, 0.3)), r)
        env = np.minimum(1.0, t / 0.04) * np.minimum(1.0, (d - t) / 0.2) * (0.75 + 0.25 * np.sin(PI2 * 7.5 * t))
        _poner(v, s * env, t0, 1.0)
    return _norm(_bordes(v, 6), 0.55)


def _gallina():
    """El cacareo: unos «co, co, co» cortos y nerviosos y el «cocoroco» largo que sube al final."""
    r = np.random.default_rng(20302)
    v = np.zeros(int(SR * 1.9))
    golpes = [(0.02, 0.07, 1.0), (0.2, 0.07, 1.05), (0.36, 0.06, 0.98), (0.55, 0.08, 1.1), (0.85, 0.09, 1.0), (1.0, 0.45, 1.35)]
    for t0, d, alto in golpes:
        t = _t(d)
        f0 = alto * (520 + 260 * np.exp(-t / 0.03)) * (1 + 0.04 * r.standard_normal() + (0.25 * t / d if d > 0.2 else 0.0))
        s = _vocal(f0 * np.ones(len(t)), ((900, 1.0), (1900, 0.6), (3200, 0.25)), r, aire=0.25)
        env = np.minimum(1.0, t / 0.006) * np.exp(-t / (0.05 if d < 0.2 else 0.3)) * np.minimum(1.0, (d - t) / 0.02)
        _poner(v, s * env, t0, 0.9 if d < 0.2 else 1.0)
    return _norm(_bordes(_filtro(v, 250, 6000), 4), 0.55)


def _caballo_relincho():
    """El relincho: un grito agudo que tiembla muy deprisa y baja a trompicones, y el resoplido por los ollares."""
    r = np.random.default_rng(20303)
    d = 1.5
    t = _t(d)
    x = t / d
    f0 = (950 - 620 * x ** 0.8) * (1 + 0.09 * np.sin(PI2 * (22 - 8 * x) * t))
    s = _vocal(f0, ((1100, 1.0), (2300, 0.6), (3500, 0.3)), r, aire=0.2)
    env = np.minimum(1.0, t / 0.05) * np.minimum(1.0, (d - t) / 0.3) * (0.7 + 0.3 * np.abs(np.sin(PI2 * (11 - 4 * x) * t)))
    v = np.zeros(int(SR * 2.3))
    _poner(v, s * env, 0.02, 1.0)
    dr = 0.45
    tr_ = _t(dr)
    resopla = _filtro(r.standard_normal(len(tr_)), 200, 1800) * np.exp(-tr_ / 0.15) * (0.6 + 0.4 * np.sin(PI2 * 28 * tr_))
    _poner(v, resopla, 1.7, 0.7)
    return _norm(_bordes(v, 6), 0.6)


def _cerdo():
    """Tres gruñidos graves por la nariz, cortos y ásperos, mientras hoza."""
    r = np.random.default_rng(20304)
    v = np.zeros(int(SR * 1.5))
    for t0, d, alto in ((0.02, 0.22, 1.0), (0.42, 0.18, 1.12), (0.8, 0.35, 0.9)):
        t = _t(d)
        f0 = alto * (130 + 30 * np.sin(np.pi * t / d)) * (1 + 0.15 * np.sign(np.sin(PI2 * 35 * t)) * 0.3)
        s = _vocal(f0, ((350, 1.0), (900, 0.6), (1800, 0.2)), r, aire=0.35)
        env = np.minimum(1.0, t / 0.02) * np.minimum(1.0, (d - t) / 0.06)
        _poner(v, s * env, t0, 1.0)
    tierra = _filtro(r.standard_normal(len(v)), 150, 700) * 0.05
    return _norm(_bordes(_filtro(v + tierra, 80, 3500), 6), 0.55)


def _mar_socorro():
    """La radio del barco: el chasquido al abrirse el canal, la estática y la alarma de socorro de dos tonos, tres veces."""
    r = np.random.default_rng(20305)
    d = 2.2
    v = 0.12 * _filtro(r.standard_normal(int(SR * d)), 400, 3500)                # la estática del canal
    clic = _filtro(r.standard_normal(int(SR * 0.03)), 1500, 6000) * np.exp(-_t(0.03) / 0.006)
    _poner(v, clic, 0.0, 0.8)
    for k in range(3):
        for j, f in enumerate((1300.0, 2200.0)):
            dt = 0.25
            tt = _t(dt)
            tono = np.sign(np.sin(PI2 * f * tt)) * 0.35 + np.sin(PI2 * f * tt)
            _poner(v, tono * np.minimum(1.0, tt / 0.01) * np.minimum(1.0, (dt - tt) / 0.01), 0.15 + k * 0.6 + j * 0.27, 0.5)
    v = _filtro(v, 350, 3200)                                                    # todo, por el altavoz de la radio
    _poner(v, clic, d - 0.05, 0.6)
    return _norm(_bordes(v, 4), 0.55)


def _naufrago_silbato():
    """Tres toques de silbato con su bolita que repiquetea, la señal de socorro de quien está en el agua, y el agua alrededor."""
    r = np.random.default_rng(20306)
    v = np.zeros(int(SR * 2.2))
    for t0 in (0.05, 0.6, 1.15):
        d = 0.4
        t = _t(d)
        f = 3100 * (1 + 0.04 * np.sin(PI2 * 32 * t))                            # la bolita que hace trinar el silbido
        fase = np.cumsum(f) / SR
        s = np.sin(PI2 * fase) + 0.15 * np.sin(2 * PI2 * fase) + 0.25 * _filtro(r.standard_normal(len(t)), 2500, 4500)
        env = np.minimum(1.0, t / 0.02) * np.minimum(1.0, (d - t) / 0.04) * (0.8 + 0.2 * np.sin(PI2 * 32 * t))
        _poner(v, s * env, t0, 1.0)
    agua = _filtro(r.standard_normal(len(v)), 200, 1500) * (0.5 + 0.5 * np.sin(PI2 * 0.6 * _t(len(v) / SR))) * 0.12
    return _norm(_bordes(v + agua, 8), 0.5)


def _barco_deriva():
    """Un casco de madera que cruje despacio con cada ola, un cabo suelto que golpea y el agua que chapotea contra él."""
    r = np.random.default_rng(20307)
    d = 2.6
    t = _t(d)
    v = np.zeros(len(t))
    for t0, dc, f in ((0.1, 0.9, 140.0), (1.3, 1.0, 110.0)):                  # el crujido: fricción a trompicones
        tc = _t(dc)
        pulsos = (np.sin(PI2 * np.cumsum(f * (1 + 0.4 * np.sin(PI2 * 1.3 * tc))) / SR) > 0.97).astype(float)
        cruje = _filtro(pulsos + 0.1 * r.standard_normal(len(tc)), 300, 2200) * np.sin(np.pi * tc / dc)
        _poner(v, cruje, t0, 1.0)
    for t0 in (0.7, 1.9, 2.25):                                                # el cabo que golpea la borda
        _poner(v, _filtro(r.standard_normal(int(SR * 0.05)), 300, 2500) * np.exp(-_t(0.05) / 0.01), t0, 0.7)
    agua = _filtro(r.standard_normal(len(t)), 150, 1200) * (0.4 + 0.6 * np.sin(PI2 * 0.5 * t) ** 2) * 0.35
    return _norm(_bordes(v + agua, 10), 0.55)


def _abordaje():
    """El abordaje: dos garfios de hierro que caen sobre la borda, los cabos que se tensan y un golpe seco en la cubierta."""
    r = np.random.default_rng(20308)
    v = np.zeros(int(SR * 2.0))
    for t0 in (0.02, 0.38):
        _poner(v, _metal(1150.0, 0.5, 0.12, r), t0, 1.0)                       # el garfio contra el metal de la borda
        _poner(v, _filtro(r.standard_normal(int(SR * 0.04)), 200, 1200) * np.exp(-_t(0.04) / 0.01), t0, 0.8)
    for t0 in (0.8, 1.05):                                                     # los cabos que se tensan
        dc = 0.3
        tc = _t(dc)
        _poner(v, np.sin(PI2 * np.cumsum(180 + 220 * tc / dc) / SR) * np.sin(np.pi * tc / dc) * 0.5 + 0.2 * _filtro(r.standard_normal(len(tc)), 800, 3000), t0, 0.6)
    golpe = _filtro(r.standard_normal(int(SR * 0.15)), 60, 500) * np.exp(-_t(0.15) / 0.04)
    _poner(v, golpe, 1.45, 1.0)                                                # alguien salta a la cubierta
    return _norm(_bordes(v, 6), 0.6)


def _sonidos_entorno():
    return {"oveja": _oveja(), "gallina": _gallina(), "caballo_relincho": _caballo_relincho(), "cerdo": _cerdo(),
            "mar_socorro": _mar_socorro(), "naufrago_silbato": _naufrago_silbato(), "barco_deriva": _barco_deriva(), "abordaje": _abordaje()}
