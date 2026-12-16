"""El tiempo libre (1.8.0) y el reparto de todos los grupos: _ocio() llama a cada uno.

Sale de juego/sintesis.py (issue 102, 1.8.5): cada grupo de sonidos en su módulo, con los ayudantes en sintesis_base."""

import numpy as np

from .sintesis_base import *  # noqa: F401,F403
from .sintesis_ciudad import _sonidos_constructor, _sonidos_portatil, _sonidos_golpes_oficios, _sonidos_mundo_cuenta, _sonidos_taller_red, _sonidos_limpieza, _sonidos_defensa, _sonidos_iglesia, _sonidos_ciudad, _sonidos_trabajos_mundo, _sonidos_museo, _sonidos_justicia  # noqa: F401
from .sintesis_negocios import _sonidos_negocios
from .sintesis_calle import _sonidos_taller, _sonidos_mecanico_mas, _sonidos_tactica, _sonidos_banda, _sonidos_vehiculos_calle, _sonidos_foro_183_policia, _sonidos_investigacion_b, _sonidos_investigacion_a, _sonidos_crimen_memoria, _sonidos_foro_banda, _sonidos_caos, _sonidos_policia_golpes, _sonidos_ventanillas, _sonidos_votar_bano, _sonidos_esquiva, _sonidos_foro_1012  # noqa: F401
from .sintesis_epocas import _sonidos_rocaviva, _sonidos_new_calder  # noqa: F401
from .sintesis_vida import _sonidos_vida_protagonista, _sonidos_mejoras_foro, _sonidos_igualdad, _sonidos_familia, _sonidos_mascotas, _sonidos_mudanza, _sonidos_familia_peligro, _sonidos_mente_vida, _sonidos_poder, _sonidos_orientacion_183, _sonidos_aliento_motos, _sonidos_foro_183c, _sonidos_foro_183, _sonidos_granja_movil  # noqa: F401
from .sintesis_social import _sonidos_trucos, _sonidos_acustica, _sonidos_ocio_mesa, _sonidos_servidor_social, _sonidos_social_foro  # noqa: F401


def _ocio():
    """El tiempo libre (versión 1.8.0): la puntería por tono, el billar, los dardos, los bolos, el golf, el tenis, los pulsos,
    las cartas y las fichas, los caballos, la caza y el silbato de las carreras. Cada sonido con su propia semilla, para no
    cambiar ninguno de los demás."""
    S = {}

    def rui(r, d):
        return r.standard_normal(int(SR * d))
    # la puntería: una nota corta y limpia, que el juego sube y baja, y el toque doble de cuando apuntas bien
    S["punteria_tono"] = _norm((_seno(880, 0.07) + 0.15 * _seno(1760, 0.07)) * np.sin(np.pi * _t(0.07) / 0.07) ** 0.7, 0.45)
    pc = np.zeros(int(SR * 0.14))
    for t0, f0 in ((0.0, 1320.0), (0.07, 1760.0)):
        _poner(pc, (_seno(f0, 0.05) + 0.3 * _seno(f0 * 2, 0.05)) * _decae(0.05, 0.015), t0)
    S["punteria_centro"] = _norm(pc, 0.5)
    r = np.random.default_rng(5701)                              # billar: la punta del taco y el choque seco de las bolas
    bt = np.zeros(int(SR * 0.3))
    _poner(bt, _filtro(rui(r, 0.02), 1500, 6000) * _decae(0.02, 0.004), 0.0, 0.6)
    for t0, g in ((0.06, 1.0), (0.2, 0.5)):
        _poner(bt, (_seno(2600, 0.03) + 0.5 * _seno(4100, 0.03)) * _decae(0.03, 0.006), t0, g)
        _poner(bt, _filtro(rui(r, 0.015), 2000, 8000) * _decae(0.015, 0.003), t0, 0.4 * g)
    S["billar_tacada"] = _norm(bt, 0.6)
    r = np.random.default_rng(5702)                              # la bola rueda, cae en la tronera y baja por el canal
    tb = np.zeros(int(SR * 0.75))
    tt = _t(0.3)
    _poner(tb, _filtro(rui(r, 0.3), 200, 900) * (0.6 + 0.4 * np.sin(PI2 * 22 * tt)) * np.sin(np.pi * tt / 0.3), 0.0, 0.5)
    _poner(tb, _barrido(150, 90, 0.18) * _decae(0.18, 0.05), 0.3, 0.9)
    for k in range(4):
        _poner(tb, _seno(1900 - 200 * k, 0.02) * _decae(0.02, 0.005), 0.42 + 0.06 * k, 0.35 - 0.06 * k)
    S["billar_tronera"] = _norm(tb, 0.6)
    r = np.random.default_rng(5703)                              # dardos: el silbido en el aire y el golpe en el corcho
    da = np.zeros(int(SR * 0.32))
    td = _t(0.16)
    _poner(da, _filtro(rui(r, 0.16), 1800, 6000) * np.sin(np.pi * td / 0.16) ** 2, 0.0, 0.35)
    _poner(da, _barrido(380, 260, 0.08) * _decae(0.08, 0.02), 0.16, 1.0)
    _poner(da, _filtro(rui(r, 0.02), 1200, 5000) * _decae(0.02, 0.004), 0.16, 0.6)
    S["dardo"] = _norm(da, 0.6)
    r = np.random.default_rng(5704)                              # bolos: la bola que rueda por la pista de madera
    tr_ = _t(1.3)
    ro = _filtro(rui(r, 1.3), 40, 420) * np.minimum(1.0, tr_ / 0.15) * (0.7 + 0.3 * tr_ / 1.3) * (0.85 + 0.15 * np.sin(PI2 * 9 * tr_))
    S["bolos_rodar"] = _norm(_bordes(ro, 30), 0.6)
    r = np.random.default_rng(5705)                              # el estruendo de los bolos al caer
    bp = np.zeros(int(SR * 0.9))
    _poner(bp, _filtro(rui(r, 0.25), 300, 3000) * _decae(0.25, 0.07), 0.0, 0.7)
    for k in range(10):
        f0 = r.uniform(650, 1400)
        _poner(bp, (_seno(f0, 0.07) + 0.4 * _seno(f0 * 2.7, 0.07)) * _decae(0.07, 0.018), r.uniform(0.0, 0.55), r.uniform(0.4, 0.9))
    S["bolos_pleno"] = _norm(bp, 0.7)
    r = np.random.default_rng(5706)                              # golf: el palo cortando el aire y el golpe seco a la bola
    gg = np.zeros(int(SR * 0.4))
    tg = _t(0.22)
    _poner(gg, _filtro(rui(r, 0.22), 900, 4500) * (tg / 0.22) ** 2, 0.0, 0.5)
    _poner(gg, (_seno(3100, 0.03) + 0.4 * _seno(5200, 0.03)) * _decae(0.03, 0.005), 0.22, 1.0)
    _poner(gg, _filtro(rui(r, 0.012), 3000, 9000) * _decae(0.012, 0.003), 0.22, 0.7)
    S["golf_golpe"] = _norm(gg, 0.6)
    gh = np.zeros(int(SR * 0.6))                                 # la bola que entra en el hoyo y da vueltas en el fondo
    for k, t0 in enumerate((0.0, 0.12, 0.21, 0.27, 0.31)):
        _poner(gh, (_seno(1500 + 120 * k, 0.03) + 0.3 * _seno(3300, 0.03)) * _decae(0.03, 0.007), t0, 0.9 - 0.12 * k)
    _poner(gh, _barrido(200, 120, 0.12) * _decae(0.12, 0.035), 0.36, 0.7)
    S["golf_hoyo"] = _norm(gh, 0.55)
    r = np.random.default_rng(5707)                              # tenis: el golpe de la raqueta y el bote en la pista
    tg2 = np.zeros(int(SR * 0.12))
    _poner(tg2, _filtro(rui(r, 0.03), 700, 3200) * _decae(0.03, 0.008), 0.0, 0.8)
    _poner(tg2, (_seno(540, 0.06) + 0.5 * _seno(1080, 0.06)) * _decae(0.06, 0.014), 0.0, 1.0)
    S["tenis_golpe"] = _norm(tg2, 0.6)
    tbo = np.zeros(int(SR * 0.12))
    _poner(tbo, _barrido(190, 120, 0.07) * _decae(0.07, 0.02), 0.0, 1.0)
    _poner(tbo, _filtro(rui(r, 0.03), 200, 1500) * _decae(0.03, 0.008), 0.0, 0.5)
    S["tenis_bote"] = _norm(tbo, 0.55)
    r = np.random.default_rng(5708)                              # pulsos: el golpe del ritmo en la mesa y el brazo que cae contra ella
    pr_ = np.zeros(int(SR * 0.14))
    _poner(pr_, _barrido(230, 170, 0.1) * _decae(0.1, 0.025), 0.0, 1.0)
    _poner(pr_, _filtro(rui(r, 0.02), 300, 1600) * _decae(0.02, 0.005), 0.0, 0.5)
    S["pulso_ritmo"] = _norm(pr_, 0.55)
    pm = np.zeros(int(SR * 0.9))
    _poner(pm, _barrido(95, 45, 0.35) * _decae(0.35, 0.09), 0.0, 1.0)
    _poner(pm, _filtro(rui(r, 0.12), 150, 2500) * _decae(0.12, 0.03), 0.0, 0.8)
    for k in range(5):
        f0 = r.uniform(2400, 4200)
        _poner(pm, _seno(f0, 0.08) * _decae(0.08, 0.02), 0.08 + r.uniform(0, 0.35), 0.25)
    S["pulso_mesa"] = _norm(np.tanh(1.5 * pm), 0.65)
    r = np.random.default_rng(5709)                              # póquer: las cartas que se reparten y las fichas que se apilan
    ca = np.zeros(int(SR * 0.4))
    for t0 in (0.0, 0.12, 0.24):
        tt2 = _t(0.05)
        _poner(ca, _filtro(rui(r, 0.05), 2500, 9000) * np.sin(np.pi * tt2 / 0.05) ** 2, t0, 0.8)
        _poner(ca, _filtro(rui(r, 0.01), 800, 3000) * _decae(0.01, 0.003), t0 + 0.05, 0.4)
    S["cartas"] = _norm(ca, 0.45)
    fi = np.zeros(int(SR * 0.35))
    for k in range(5):
        f0 = r.uniform(3000, 4600)
        _poner(fi, (_seno(f0, 0.025) + 0.5 * _seno(f0 * 1.5, 0.025)) * _decae(0.025, 0.005), 0.05 * k + r.uniform(0, 0.02), 0.9 - 0.1 * k)
    S["fichas"] = _norm(fi, 0.45)
    r = np.random.default_rng(5710)                              # caballos: el galope en bucle, cuatro tiempos y un respiro
    gl = np.zeros(int(SR * 1.2))
    for vuelta in (0.0, 0.6):
        for k, t0 in enumerate((0.0, 0.09, 0.18, 0.28)):
            _poner(gl, _filtro(rui(r, 0.06), 60, 700) * _decae(0.06, 0.015), vuelta + t0, 0.9 if k == 3 else 0.7)
            _poner(gl, _barrido(110, 70, 0.05) * _decae(0.05, 0.013), vuelta + t0, 0.6)
    S["caballos_galope"] = _norm(_bucle(gl, 20), 0.6)
    hs = np.zeros(int(SR * 1.0))                                 # la campana de salida del hipódromo
    for k in range(6):
        tt3 = _t(0.16)
        _poner(hs, (_seno(1050, 0.16) + 0.6 * _seno(2730, 0.16) + 0.3 * _seno(5300, 0.16)) * np.exp(-tt3 / 0.06), 0.14 * k, 0.8)
    S["hipodromo_salida"] = _norm(hs, 0.5)
    r = np.random.default_rng(5711)                              # caza: un crujido entre las hojas secas
    tc = _t(0.5)
    cr = _filtro(rui(r, 0.5), 1500, 6500) * (r.random(len(tc)) < 0.02).astype(float) * 1.0
    cr = _filtro(cr, 1200, 7000) * 6 + _filtro(rui(r, 0.5), 1500, 5000) * 0.25 * np.sin(np.pi * tc / 0.5)
    S["caza_crujido"] = _norm(cr, 0.55)
    pa = np.zeros(int(SR * 0.9))                                 # pasos de un animal grande sobre la tierra, con alguna rama que se parte
    for k, t0 in enumerate((0.0, 0.22, 0.47, 0.68)):
        _poner(pa, _filtro(rui(r, 0.07), 80, 900) * _decae(0.07, 0.02), t0, 0.8)
        if k in (1, 3):
            _poner(pa, _filtro(rui(r, 0.015), 1500, 6000) * _decae(0.015, 0.004), t0 + 0.03, 0.6)
    S["caza_pasos"] = _norm(pa, 0.55)
    tr4 = _t(0.7)                                                # el reclamo: dos notas de caña que tiemblan
    f = np.where(tr4 < 0.3, 1150, 1450) + 60 * np.sin(PI2 * 11 * tr4)
    rc = np.sin(PI2 * np.cumsum(f) / SR) * (np.sin(np.pi * np.minimum(tr4, 0.3) / 0.3) * (tr4 < 0.3) + np.sin(np.pi * np.clip(tr4 - 0.33, 0, 0.37) / 0.37) * (tr4 >= 0.33))
    S["caza_reclamo"] = _norm(rc + 0.15 * _filtro(rui(r, 0.7), 1000, 3000) * np.abs(rc), 0.45)
    hu = np.zeros(int(SR * 1.1))                                 # el animal que huye a la carrera entre los matorrales
    for k in range(9):
        _poner(hu, _filtro(rui(r, 0.05), 100, 1200) * _decae(0.05, 0.015), 0.1 * k, 1.0 - 0.1 * k)
    th = _t(1.1)
    _poner(hu, _filtro(rui(r, 1.1), 1500, 6000) * np.exp(-th / 0.5) * 0.5, 0.0)
    S["caza_huye"] = _norm(hu, 0.6)
    r = np.random.default_rng(5712)                              # el silbato de salida de las carreras deportivas
    ts = _t(0.6)
    sl = np.sin(PI2 * np.cumsum(2900 + 140 * np.sign(np.sin(PI2 * 28 * ts))) / SR) * np.minimum(1, ts / 0.02) * np.minimum(1, (0.6 - ts) / 0.05)
    S["silbato"] = _norm(sl + 0.12 * _filtro(rui(r, 0.6), 2000, 6000), 0.45)
    # ----- más para los vehículos (issue 58, versión 1.8.0): tuneo, claxon, saltos, paracaídas y buceo.
    # Cada sonido lleva su propia semilla (5801 a 5821): así no cambia ninguno de los de arriba ni de los que se pongan detrás.
    r = np.random.default_rng(5801)                              # nitro: el golpe de gas a presión y un rugido que sube
    tv = _t(2.0)
    gas = _filtro(r.standard_normal(len(tv)), 1500, 9000) * _decae(2.0, 0.22, 0.004)
    fase_n = PI2 * np.cumsum(70 + 95 * (tv / 2.0) ** 0.7) / SR
    cola = np.minimum(1.0, tv / 0.5) * (1 - (tv / 2.0) ** 6)
    rug = sum(np.sin(k * fase_n) / k for k in range(1, 10)) + 0.5 * _filtro(r.standard_normal(len(tv)), 150, 1600)
    S["nitro"] = _norm(_bordes(1.2 * gas + 0.8 * np.tanh(1.3 * rug) * cola, 10), 0.6)
    r = np.random.default_rng(5802)                              # turbo: el soplido de la válvula de descarga y su silbido que baja
    tv = _t(0.5)
    sop = _filtro(r.standard_normal(len(tv)), 700, 6500) * np.minimum(1.0, tv / 0.01) * np.exp(-tv / 0.13)
    sil = _barrido(5200, 2300, 0.5) * np.minimum(1.0, tv / 0.02) * np.exp(-tv / 0.16)
    S["turbo"] = _norm(_bordes(sop + 0.35 * sil, 6), 0.5)
    r = np.random.default_rng(5803)                              # escape deportivo: un segundo exacto, con frecuencias enteras, para que empalme
    tv = _t(1.0)
    esc = sum(np.sin(PI2 * 62 * k * tv + r.uniform(0, PI2)) / k ** 0.9 for k in range(1, 15))
    pulso = 0.6 + 0.4 * np.sin(PI2 * 31 * tv)
    borb = 1 + 0.25 * np.sin(PI2 * 3 * tv + r.uniform(0, PI2)) + 0.2 * np.sin(PI2 * 7 * tv + r.uniform(0, PI2)) + 0.15 * np.sin(PI2 * 11 * tv + r.uniform(0, PI2))
    ras = _filtro(r.standard_normal(len(tv)), 90, 1100)
    esc = _filtro((esc / np.max(np.abs(esc)) * pulso + 0.6 * ras / np.max(np.abs(ras)) * pulso) * borb, hi=2200)
    S["motor_escape_deportivo"] = _norm(np.tanh(1.6 * esc), 0.55)
    r = np.random.default_rng(5804)                              # petardeo: cuatro estallidos secos y graves del escape
    pe = np.zeros(int(SR * 0.5))
    for t0, g in ((0.0, 1.0), (0.14, 0.75), (0.23, 0.9), (0.37, 0.55)):
        est = _filtro(r.standard_normal(int(SR * 0.09)), 60, 2000) * _decae(0.09, 0.018, 0.0008) + 0.9 * _barrido(130, 45, 0.09) * _decae(0.09, 0.03, 0.001)
        _poner(pe, est, t0 + r.uniform(0, 0.012), g)
    S["petardeo"] = _norm(_bordes(np.tanh(3 * pe), 4), 0.7)
    r = np.random.default_rng(5805)                              # claxon doble: dos tonos a la vez, de coche europeo, más grave que el claxon normal
    cd = _filtro(_cuadrada(370, 0.7) + 0.9 * _cuadrada(466, 0.7) + 0.08 * r.standard_normal(int(SR * 0.7)), 250, 2800)
    S["claxon_doble"] = _norm(_bordes(cd * (1 + 0.06 * np.sin(PI2 * 6 * _t(0.7))), 12), 0.6)
    r = np.random.default_rng(5806)                              # claxon musical: seis notas de trompeta, una melodía inventada

    def trompeta(f0, dn):
        tn = _t(dn)
        x = _filtro(_sierra(f0, dn) + 0.05 * r.standard_normal(len(tn)), 200, 3200)
        return x * np.minimum(1.0, tn / 0.025) * np.clip((dn - tn) / 0.04, 0.0, 1.0) * (1 - 0.3 * tn / dn)
    cm = np.zeros(int(SR * 1.3))
    for f0, t0, dn in ((440.0, 0.0, 0.16), (554.4, 0.17, 0.16), (493.9, 0.34, 0.16), (659.3, 0.51, 0.16), (587.3, 0.68, 0.16), (880.0, 0.85, 0.42)):
        _poner(cm, trompeta(f0, dn), t0)
    S["claxon_musical"] = _norm(cm, 0.55)
    r = np.random.default_rng(5807)                              # claxon de trompeta: la bocina de aire de un camión, tres tonos graves
    tv = _t(1.0)
    ct = np.zeros_like(tv)
    for f0, g in ((138.0, 1.0), (174.0, 0.8), (207.0, 0.6)):
        ff = f0 * (1 - 0.06 * np.exp(-tv / 0.04))               # el aire entra y el tono sube un poco al principio
        ct += g * (2 * ((np.cumsum(ff) / SR) % 1.0) - 1)
    ct = _filtro(ct + 0.15 * _filtro(r.standard_normal(len(tv)), 500, 3000), 90, 2200)
    S["claxon_trompeta"] = _norm(_bordes(np.tanh(0.9 * ct), 40), 0.7)
    r = np.random.default_rng(5808)                              # detector de radares: un pitido doble agudo; el juego lo repite más deprisa cuanto más cerca
    dr = np.zeros(int(SR * 0.2))
    for t0 in (0.0, 0.1):
        _poner(dr, (_seno(2900, 0.07) + 0.3 * _seno(5800, 0.07) + 0.02 * r.standard_normal(int(SR * 0.07))) * np.sin(np.pi * _t(0.07) / 0.07) ** 0.5, t0)
    S["detector_radar"] = _norm(dr, 0.45)
    r = np.random.default_rng(5809)                              # aviso de rampa: un toque metálico hueco, de chapa
    ra = 0.6 * _filtro(r.standard_normal(int(SR * 0.15)), 1500, 6000) * _decae(0.15, 0.004, 0.0005)
    for f0, g, tau in ((410, 1.0, 0.05), (1090, 0.6, 0.035), (1830, 0.4, 0.025), (2710, 0.25, 0.018)):
        ra += g * _seno(f0 * r.uniform(0.99, 1.01), 0.15) * _decae(0.15, tau, 0.001)
    S["rampa_aviso"] = _norm(_bordes(ra, 3), 0.5)
    r = np.random.default_rng(5810)                              # salto: el golpe de la suspensión, el motor que se queda al aire y el viento
    sa = np.zeros(SR)
    _poner(sa, _barrido(95, 40, 0.18) * _decae(0.18, 0.06), 0.0, 0.9)
    _poner(sa, _filtro(r.standard_normal(int(SR * 0.12)), 300, 2500) * _decae(0.12, 0.03), 0.0, 0.5)
    tv = _t(0.9)
    mot = _filtro(2 * ((np.cumsum(85 + 70 * (1 - np.exp(-tv / 0.15))) / SR) % 1.0) - 1, hi=1200) * np.minimum(1.0, tv / 0.03) * np.exp(-tv / 0.5)
    _poner(sa, mot, 0.05, 0.45)
    sa += 0.35 * _filtro(r.standard_normal(SR), 1200, 5500) * np.sin(np.pi * _t(1.0)) ** 1.5
    S["salto"] = _norm(_bordes(sa, 10), 0.6)
    r = np.random.default_rng(5811)                              # el coche cae: golpe sordo de los amortiguadores y un chirrido corto de las ruedas
    sz = np.zeros(int(SR * 0.8))
    _poner(sz, _barrido(85, 35, 0.3) * _decae(0.3, 0.08), 0.0)
    _poner(sz, _filtro(r.standard_normal(int(SR * 0.2)), 40, 450) * _decae(0.2, 0.05), 0.0, 0.8)
    _poner(sz, _filtro(r.standard_normal(int(SR * 0.1)), 700, 3000) * _decae(0.1, 0.02), 0.11, 0.3)
    tv = _t(0.22)
    _poner(sz, (0.5 * _barrido(1750, 1350, 0.22) + 0.6 * _filtro(r.standard_normal(len(tv)), 1500, 4500)) * np.sin(np.pi * tv / 0.22) ** 1.5, 0.12, 0.4)
    S["salto_aterriza"] = _norm(_bordes(sz, 8), 0.6)
    r = np.random.default_rng(5812)                              # viento de caída libre: dos segundos que empalman (el filtro es circular y las ráfagas, ciclos enteros)
    tv = _t(2.0)
    gr = _filtro(r.standard_normal(len(tv)), 60, 900)
    ag = _filtro(r.standard_normal(len(tv)), 900, 5000)
    raf = 0.7 + 0.18 * np.sin(PI2 * 0.5 * tv + r.uniform(0, PI2)) + 0.12 * np.sin(PI2 * 1.5 * tv + r.uniform(0, PI2)) + 0.08 * np.sin(PI2 * 3.5 * tv + r.uniform(0, PI2))
    vc = gr / np.std(gr) * raf + 0.5 * ag / np.std(ag) * (0.8 + 0.3 * np.sin(PI2 * 2.5 * tv + r.uniform(0, PI2)))
    S["viento_caida"] = _norm(np.tanh(0.5 * vc), 0.6)
    r = np.random.default_rng(5813)                              # el paracaídas se abre: siseo de la tela y el tirón seco cuando se llena
    pa = np.zeros(SR)
    tv = _t(0.6)
    _poner(pa, _filtro(r.standard_normal(len(tv)), 1500, 7000) * (tv / 0.6) ** 2 * (0.7 + 0.3 * np.sin(PI2 * 23 * tv)) * np.minimum(1.0, (0.6 - tv) / 0.03), 0.0, 0.6)
    _poner(pa, _barrido(120, 50, 0.22) * _decae(0.22, 0.06), 0.56)
    _poner(pa, _filtro(r.standard_normal(int(SR * 0.12)), 250, 3500) * _decae(0.12, 0.03, 0.001), 0.56, 0.8)
    tv = _t(0.4)
    _poner(pa, _filtro(r.standard_normal(len(tv)), 400, 2500) * np.exp(-tv / 0.12) * (0.6 + 0.4 * np.sin(PI2 * 9 * tv)), 0.6, 0.3)
    S["paracaidas_abrir"] = _norm(_bordes(pa, 10), 0.6)
    r = np.random.default_rng(5814)                              # planeo: la tela que aletea con viento flojo, dos segundos que empalman
    tv = _t(2.0)
    suave = _filtro(r.standard_normal(len(tv)), 150, 1500)
    tela = _filtro(r.standard_normal(len(tv)), 500, 3500)
    alet = (0.5 + 0.5 * np.sin(PI2 * 6 * tv + r.uniform(0, PI2))) ** 4 * (0.55 + 0.3 * np.sin(PI2 * 1 * tv + r.uniform(0, PI2)) + 0.15 * np.sin(PI2 * 2.5 * tv + r.uniform(0, PI2)))
    S["paracaidas_planeo"] = _norm(0.35 * suave / np.std(suave) + 0.8 * tela / np.std(tela) * alet, 0.45)
    r = np.random.default_rng(5815)                              # tomar tierra: unos pasos rápidos y la tela que cae
    pt = np.zeros(SR)
    for t0, g in ((0.0, 1.0), (0.15, 0.8), (0.28, 0.65), (0.4, 0.45)):
        _poner(pt, _filtro(r.standard_normal(int(SR * 0.1)), 200, 2400) * _decae(0.1, 0.025, 0.002), t0 + r.uniform(0, 0.015), g)
    _poner(pt, _seno(70, 0.12) * _decae(0.12, 0.035), 0.0, 0.6)
    tv = _t(0.55)
    _poner(pt, _filtro(r.standard_normal(len(tv)), 700, 5000) * np.sin(np.pi * tv / 0.55) ** 2 * (0.6 + 0.4 * np.sin(PI2 * 13 * tv)), 0.42, 0.45)
    S["paracaidas_toma"] = _norm(_bordes(pt, 8), 0.55)
    r = np.random.default_rng(5816)                              # medalla: tres notas brillantes que suben; el juego le cambia el tono (oro, plata, bronce)
    me = np.zeros(SR)
    for f0, t0, dn, tau in ((784.0, 0.0, 0.2, 0.09), (1046.5, 0.12, 0.2, 0.09), (1318.5, 0.24, 0.76, 0.3)):
        _poner(me, _nota(f0, dn, tau, (1, 0.55, 0.35, 0.2, 0.1)), t0, 0.8)
    _poner(me, 0.4 * _nota(1568.0, 0.7, 0.25, (1, 0.3)), 0.26)
    _poner(me, _filtro(r.standard_normal(int(SR * 0.5)), 5000, 12000) * _decae(0.5, 0.12), 0.24, 0.08)
    S["medalla"] = _norm(_bordes(me, 15), 0.55)
    r = np.random.default_rng(5817)                              # bajo un puente: el aire que crece y se corta de golpe, con su eco
    tv = _t(0.5)
    cierre = np.minimum(1.0, (0.5 - tv) / 0.04)
    zum = _filtro(r.standard_normal(len(tv)), 250, 2600) * (tv / 0.5) ** 2.5 * cierre + 0.5 * _filtro(r.standard_normal(len(tv)), 60, 300) * (tv / 0.5) ** 3 * cierre
    pu_ = np.zeros(SR)
    _poner(pu_, zum, 0.0)
    for k, g in enumerate((0.55, 0.35, 0.22, 0.13), start=1):
        _poner(pu_, _filtro(zum, hi=2000 - 300 * k), 0.11 * k, g)
    S["puente_eco"] = _norm(_bordes(pu_, 10), 0.5)
    r = np.random.default_rng(5818)                              # propulsor de buceo: zumbido eléctrico apagado y burbujas, un segundo que empalma
    tv = _t(1.0)
    hum = sum(g * np.sin(PI2 * 110 * k * tv + r.uniform(0, PI2)) for k, g in ((1, 1.0), (2, 0.5), (3, 0.3), (5, 0.15)))
    hum *= 0.75 + 0.25 * np.sin(PI2 * 22 * tv)                  # las palas de la hélice
    agua = _filtro(r.standard_normal(len(tv)), 40, 500)
    pr = 0.6 * _filtro(hum, hi=700) + 0.25 * agua / np.std(agua)
    for _ in range(14):                                          # burbujas que suben de tono; las que no caben dan la vuelta al principio
        db = r.uniform(0.02, 0.05)
        f0 = r.uniform(500, 1400)
        bur = _barrido(f0, f0 * 1.6, db) * _decae(db, db / 3, 0.002)
        pr[(int(r.uniform(0, 1.0) * SR) + np.arange(len(bur))) % len(pr)] += bur * r.uniform(0.15, 0.4)
    S["propulsor"] = _norm(pr, 0.5)
    r = np.random.default_rng(5819)                              # sonar del pecio: una nota pura con una cola larga y tres ecos
    ps = np.zeros(int(SR * 1.2))
    _poner(ps, _seno(1046.5, 0.5) * _decae(0.5, 0.09, 0.004), 0.0)
    _poner(ps, _seno(1046.5, 1.2) * _decae(1.2, 0.45, 0.03), 0.0, 0.25)
    for k, g in ((1, 0.4), (2, 0.2), (3, 0.1)):
        _poner(ps, _seno(1046.5 * r.uniform(0.996, 1.0), 0.5) * _decae(0.5, 0.11, 0.006), 0.33 * k, g)
    S["pecio_sonar"] = _norm(_bordes(ps, 10), 0.5)
    r = np.random.default_rng(5820)                              # el casco hundido cruje: madera que rechina a golpecitos, metal que gime, todo apagado por el agua
    tv = _t(1.5)
    cru = np.zeros(len(tv))
    t0 = 0.08
    while t0 < 1.42:
        fuerza = np.sin(np.pi * min(1.0, (t0 - 0.08) / 0.6)) if t0 < 0.68 else 0.7 * np.sin(np.pi * min(1.0, max(0.0, (t0 - 0.78) / 0.6)))
        cru[int(t0 * SR)] += fuerza * r.uniform(0.5, 1.0)
        t0 += 1.0 / (40 + 35 * np.sin(PI2 * 1.3 * t0) ** 2 + r.uniform(-5, 5))
    res = (_seno(520, 0.03) + 0.6 * _seno(1150, 0.03) + 0.3 * _seno(2300, 0.03)) * _decae(0.03, 0.006, 0.0005)
    cru = np.convolve(cru, res)[:len(tv)]
    gime = _filtro(_barrido(150, 105, 1.5, "sierra"), hi=600) * np.sin(np.pi * tv / 1.5) ** 2
    fondo_ = _filtro(r.standard_normal(len(tv)), 30, 200)
    pc = cru / (np.max(np.abs(cru)) or 1.0) + 0.35 * gime + 0.25 * fondo_ / np.std(fondo_)
    S["pecio_cruje"] = _norm(_bordes(_filtro(pc, hi=2200), 15), 0.55)
    r = np.random.default_rng(5821)                              # compartimento oculto: el chasquido del panel y su deslizamiento hasta que topa
    co = np.zeros(int(SR * 0.4))
    _poner(co, _filtro(r.standard_normal(int(SR * 0.02)), 2000, 7000) * _decae(0.02, 0.004, 0.0003) + 0.5 * _seno(2400, 0.02) * _decae(0.02, 0.005, 0.0003), 0.0)
    tv = _t(0.26)
    _poner(co, _filtro(r.standard_normal(len(tv)), 800, 4000) * np.sin(np.pi * tv / 0.26) ** 1.5 * (0.8 + 0.2 * np.sin(PI2 * 40 * tv)), 0.04, 0.35)
    _poner(co, _seno(300, 0.06) * _decae(0.06, 0.018) + 0.5 * _filtro(r.standard_normal(int(SR * 0.06)), 500, 2000) * _decae(0.06, 0.012), 0.31, 0.7)
    S["compartimento"] = _norm(_bordes(co, 4), 0.5)
    # ----------------------------------------------- detrás del mostrador y los locales que tomas (issue 55). Cada uno con su semilla
    ct = np.zeros(int(SR * 0.9))                                 # campanilla de la puerta de la tienda: dos golpes de campanita, con sus parciales inarmónicos
    for t0, g in ((0.0, 1.0), (0.16, 0.75)):
        golpe = sum(a * _seno(f, 0.7) * _decae(0.7, tau, 0.001) for f, a, tau in ((1568.0, 1.0, 0.28), (2350.0, 0.55, 0.18), (3720.0, 0.3, 0.1), (5100.0, 0.15, 0.06)))
        _poner(ct, golpe, t0, g)
    _poner(ct, _filtro(np.random.default_rng(5501).standard_normal(int(SR * 0.01)), 4000, 9000) * _decae(0.01, 0.003), 0.0, 0.3)
    S["campanilla_tienda"] = _norm(ct, 0.45)
    S["escaner_caja"] = _norm(_bordes((_seno(2350, 0.085) + 0.2 * _seno(4700, 0.085)) * (0.6 + 0.4 * np.minimum(1.0, _t(0.085) / 0.01)), 3), 0.4)   # el pitido del lector de la caja
    cc = np.zeros(int(SR * 0.55))                                # cliente contento: dos notas de marimba que suben
    _poner(cc, _nota(523.3, 0.3, 0.1, (1, 0.25, 0.05)), 0.0)
    _poner(cc, _nota(784.0, 0.4, 0.14, (1, 0.25, 0.05)), 0.11)
    S["cliente_contento"] = _norm(cc, 0.4)
    te = _t(0.45)                                                # cliente enfadado: un gruñido grave que baja, áspero
    gr = _filtro(_barrido(210, 140, 0.45, "sierra"), 90, 1200) * (0.7 + 0.3 * np.sin(PI2 * 13 * te)) * np.sin(np.pi * te / 0.45) ** 0.7
    gr += 0.25 * _filtro(np.random.default_rng(5502).standard_normal(len(te)), 200, 1500) * np.sin(np.pi * te / 0.45)
    S["cliente_enfadado"] = _norm(np.tanh(1.5 * gr), 0.45)
    ri = np.random.default_rng(5509)                             # cliente impaciente: tamborilea con los dedos en el mostrador, dos veces, y resopla
    ci = np.zeros(int(SR * 1.25))
    for vuelta in (0.0, 0.42):
        for k, t0 in enumerate((0.0, 0.07, 0.14, 0.24)):          # meñique, anular, corazón... y el índice, más fuerte
            n = int(SR * 0.05)
            dedo = _filtro(ri.standard_normal(n), 250, 1800) * _decae(0.05, 0.008, 0.0005) + 0.6 * _seno(190.0 + 12 * k, 0.05) * _decae(0.05, 0.012, 0.0005)
            _poner(ci, dedo, vuelta + t0, 0.55 + (0.35 if k == 3 else 0.0))
    tr_ = _t(0.42)                                               # el resoplido: aire por la nariz que sale de golpe y se apaga
    _poner(ci, _filtro(ri.standard_normal(len(tr_)), 400, 2600) * np.minimum(1.0, tr_ / 0.03) * np.exp(-tr_ / 0.13), 0.8, 0.45)
    S["cliente_impaciente"] = _norm(_bordes(ci, 4), 0.45)
    rr = np.random.default_rng(5503)                             # reponer: cajas de cartón que se dejan en el estante y unas latas que tintinean
    rp = np.zeros(int(SR * 0.85))
    for t0 in (0.0, 0.24, 0.5):
        _poner(rp, _filtro(rr.standard_normal(int(SR * 0.09)), 80, 900) * _decae(0.09, 0.025), t0, 0.9)
        _poner(rp, _filtro(rr.standard_normal(int(SR * 0.05)), 1200, 3500) * _decae(0.05, 0.012), t0 + 0.005, 0.3)
    for t0, f in ((0.32, 2900.0), (0.37, 3400.0), (0.6, 3100.0)):
        _poner(rp, _seno(f, 0.08) * _decae(0.08, 0.02), t0, 0.25)
    S["reponer"] = _norm(rp, 0.5)
    rl = np.random.default_rng(5504)                             # las llaves de un local que pasa a ser tuyo: un manojo que tintinea y la cerradura que gira
    ll = np.zeros(int(SR * 0.95))
    for k in range(14):
        t0 = 0.02 + rl.uniform(0.0, 0.5)
        f = rl.uniform(3800.0, 7200.0)
        _poner(ll, (_seno(f, 0.06) + 0.4 * _seno(f * 1.47, 0.06)) * _decae(0.06, rl.uniform(0.008, 0.02), 0.0005), t0, rl.uniform(0.2, 0.5))
    _poner(ll, _filtro(rl.standard_normal(int(SR * 0.05)), 300, 2500) * _decae(0.05, 0.012), 0.66, 0.9)
    _poner(ll, _filtro(rl.standard_normal(int(SR * 0.04)), 500, 3000) * _decae(0.04, 0.01), 0.78, 0.8)
    S["llaves_local"] = _norm(ll, 0.5)
    _sonidos_acustica(S)
    # ----------------------------------------------- el cinturón de tu acompañante, cada uno con su propia semilla
    rc = np.random.default_rng(6101)                             # abrocharse: la cinta que se estira, la lengüeta que entra y el clic del cierre
    ca = np.zeros(int(SR * 0.55))
    tc = _t(0.3)
    _poner(ca, _filtro(rc.standard_normal(len(tc)), 900, 5000) * np.sin(np.pi * tc / 0.3) ** 2 * 0.25, 0.0)
    _poner(ca, _filtro(rc.standard_normal(int(SR * 0.03)), 1500, 6000) * _decae(0.03, 0.006, 0.0005), 0.3, 0.5)
    _poner(ca, (_seno(3400, 0.05) + 0.5 * _seno(5150, 0.05)) * _decae(0.05, 0.007, 0.0003), 0.335, 0.9)
    _poner(ca, _filtro(rc.standard_normal(int(SR * 0.04)), 2500, 8000) * _decae(0.04, 0.005, 0.0003), 0.335, 0.6)
    S["cinturon_abrochar"] = _norm(ca, 0.5)
    rq = np.random.default_rng(6102)                             # quitárselo: el botón que suelta, el metal que salta y la cinta que se recoge
    cq = np.zeros(int(SR * 0.85))
    _poner(cq, (_seno(2900, 0.04) + 0.4 * _seno(4600, 0.04)) * _decae(0.04, 0.006, 0.0003), 0.0, 0.8)
    _poner(cq, _filtro(rq.standard_normal(int(SR * 0.03)), 2000, 7000) * _decae(0.03, 0.005, 0.0003), 0.0, 0.5)
    _poner(cq, (_seno(2300, 0.06) + 0.3 * _seno(3900, 0.06)) * _decae(0.06, 0.012, 0.0005), 0.09, 0.45)
    tr3 = _t(0.6)
    _poner(cq, _filtro(rq.standard_normal(len(tr3)), 700, 4000) * np.exp(-tr3 / 0.22) * np.minimum(1.0, tr3 / 0.03) * 0.3, 0.14)
    _poner(cq, _filtro(rq.standard_normal(int(SR * 0.04)), 300, 2500) * _decae(0.04, 0.01), 0.7, 0.35)
    S["cinturon_quitar"] = _norm(cq, 0.5)
    _sonidos_limpieza(S)
    _sonidos_defensa(S)
    _sonidos_iglesia(S)
    _sonidos_ciudad(S)
    _sonidos_trabajos_mundo(S)
    _sonidos_museo(S)
    _sonidos_justicia(S)
    _sonidos_taller(S)
    _sonidos_taller_red(S)
    _sonidos_mecanico_mas(S)
    _sonidos_tactica(S)
    _sonidos_banda(S)
    _sonidos_rocaviva(S)
    _sonidos_new_calder(S)
    _sonidos_vehiculos_calle(S)
    _sonidos_vida_protagonista(S)
    _sonidos_mejoras_foro(S)
    _sonidos_trucos(S)
    _sonidos_igualdad(S)
    _sonidos_foro_183(S)
    _sonidos_aliento_motos(S)
    _sonidos_foro_183_policia(S)
    _sonidos_policia_golpes(S)                                   # la policía en los golpes: táser, pelotas de goma y el cerco (1.8.4, issue 90)
    _sonidos_investigacion_a(S)
    _sonidos_foro_183c(S)
    _sonidos_investigacion_b(S)
    _sonidos_familia(S)
    _sonidos_mascotas(S)
    _sonidos_social_foro(S)
    _sonidos_mudanza(S)
    _sonidos_familia_peligro(S)
    _sonidos_mundo_cuenta(S)
    _sonidos_ocio_mesa(S)
    _sonidos_orientacion_183(S)
    _sonidos_crimen_memoria(S)
    _sonidos_mente_vida(S)
    _sonidos_poder(S)
    _sonidos_golpes_oficios(S)
    _sonidos_servidor_social(S)
    _sonidos_foro_banda(S)
    _sonidos_portatil(S)
    _sonidos_caos(S)                                             # el humo de un motor destrozado (caos.py, 1.8.4, issue 92)
    _sonidos_constructor(S)                                      # la obra, la paleta, la hormigonera y el camión que descarga (constructor.py, 1.8.4, issue 91)
    _sonidos_ventanillas(S)                                      # las ventanillas que suben y bajan y desarmar (ventanillas.py y desarme.py, 1.8.5, foro 976)
    _sonidos_votar_bano(S)                                       # la cisterna y la urna (bano.py y votar.py, 1.8.5, issue 114)
    _sonidos_esquiva(S)                                          # la persona que no se deja conquistar (esquiva.py, 1.8.5, foro 999 a 1001)
    _sonidos_foro_1012(S)                                        # joyas, taller, a tiro, apagón, sede y avería (1.8.5, foro 1012 a 1021)
    _sonidos_negocios(S)                                         # las tragaperras y los negocios nuevos (1.8.6, issue 135)
    _sonidos_granja_movil(S)                                     # la vaca de la granja y el móvil que vibra (1.8.6)
    return S
