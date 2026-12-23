"""Los sonidos del viaje por carretera, de la casa, de las criptas y de los avisos del móvil: el puente, el túnel, el paso
a nivel y lo que se cruza (carretera_entorno.py); barrer, fregar, quitar el polvo y los platos (casa_limpia.py); la sal y
el altavoz de la ventanilla (tiendas_casa.json); los hermanos que juegan o se pelean y el baño (vida_comun.json); la losa
que se tantea con el bastón y el taller donde se restaura (museos.json, criptas_museo.py); los avisos de urgencia y de
contestar (avisar.py); el avión que cruza el cielo (calle_cielo.json); la sequía, la marea roja y la vacuna (reglas_mundo.json) y el intermitente con una bombilla fundida.

Pensados para auriculares: casi todo cae por debajo de los 5500 Hz, sin silbidos y con los extremos suaves.
Los bucles se hacen en redondo: el ruido se filtra dando la vuelta y cada golpe que se sale por el final sigue por el
principio, así que no hay nada que fundir en la costura.
Cada uno con su propio generador de azar (semillas 21946 a 21972), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _bordes, _decae, _filtro, _norm, _poner, _seno, _t, _voz_nino
from .sintesis_granja import _arco, _cristal, _granulado, _madera
from .sintesis_monte import _chapoteo, _crujido_madera, _golpe_sordo, _gota, _sala


# ------------------------------------------------------------------ ayudantes
def _uno(x):
    """El mismo sonido con el pico en 1, para mezclar capas sabiendo cuánto pesa cada una."""
    return x / (np.max(np.abs(x)) or 1.0)


def _ruido(r, d, lo, hi):
    """Ruido de una banda, con el pico en 1. Da la vuelta: su final empalma con su principio."""
    return _uno(_filtro(r.standard_normal(int(SR * d)), lo, hi))


def _en_redondo(dest, x, t0, g=1.0):
    """Como _poner, pero lo que se sale por el final sigue por el principio: para los bucles."""
    i = (int(t0 * SR) + np.arange(len(x))) % len(dest)
    np.add.at(dest, i, x * g)


def _vaiven(d, vueltas, hondo, fase=0.0):
    """Una subida y bajada suave que cabe justa en el bucle: de 1 - hondo a 1, tantas vueltas enteras."""
    return 1.0 - hondo * (0.5 - 0.5 * np.cos(PI2 * vueltas * _t(d) / d + fase))


def _modos(r, d, parciales):
    """Un golpe que resuena: (frecuencia, fuerza, segundos que tarda en apagarse) de cada parcial."""
    t = _t(d)
    return sum(g * np.sin(PI2 * f * t + r.uniform(0, 0.6)) * np.exp(-t / tau) for f, g, tau in parciales) * np.minimum(1.0, t / 0.0008)


def _pasada(r, d, lo, hi, forma=0.8):
    """Una pasada de algo que roza (escoba, paño, fregona): ruido que entra, corre y se levanta."""
    t = _t(d)
    return _ruido(r, d, lo, hi) * np.sin(np.pi * t / d) ** forma


def _nino(r, d, curva, abre=1.0, aire=0.12):
    """La voz de un niño sin palabras: la curva son las alturas (Hz) por las que pasa; abre, lo abierta que tiene la boca."""
    n = int(SR * d)
    f0 = np.interp(np.arange(n) / n, np.linspace(0, 1, len(curva)), curva) * (1 + 0.012 * np.sin(PI2 * 5.5 * _t(d) + r.uniform(0, 6)))
    v = _uno(_voz_nino(f0, r, ((850 * abre, 1.0), (1900, 0.5), (3200, 0.12)), aire))
    t = _t(d)
    return v * np.minimum(1.0, t / 0.02) * np.clip((d - t) / min(0.09, d / 2), 0, 1)


def _risa(r, f0, golpes, paso=0.17):
    """Una risa de niño: «ja» cortos que empiezan con aire y van bajando de tono."""
    v = np.zeros(int(SR * (paso * golpes + 0.2)))
    for i in range(golpes):
        alto = f0 * (1.08 - 0.05 * i) * r.uniform(0.97, 1.03)
        dd = paso * r.uniform(0.62, 0.75)
        _poner(v, _nino(r, dd, (alto * 1.05, alto * 1.12, alto * 0.86), 1.1, 0.2), i * paso * r.uniform(0.98, 1.02), 1.0 - 0.09 * i)
    return v


# ------------------------------------------------------------------ los sucesos de la comarca y los avisos
def _intermitente_rapido():
    """El intermitente con una bombilla fundida: los mismos clics que el de siempre, al doble de velocidad."""
    v = np.zeros(int(SR * 0.8))
    for i in range(4):
        _poner(v, _seno(1800 if i % 2 == 0 else 1300, 0.02) * _decae(0.02, 0.005), 0.2 * i)
    return _norm(v, 0.35)


def _suceso_sequia():
    """La sequía: un viento seco que arrastra polvo y la tierra que se abre, con crujidos secos cada vez más hondos."""
    r = np.random.default_rng(21946)
    d = 3.0
    t = _t(d)
    racha = 0.35 + 0.65 * np.exp(-((t - 1.1) / 0.75) ** 2)
    v = 0.4 * _ruido(r, d, 180, 1300) * racha + 0.12 * _uno(_granulado(r, d, 500 * racha, 1200, 4200, 2.0, 0.5))
    for t0, hondo in ((0.45, 1.0), (1.15, 0.85), (1.95, 0.7)):
        dd = 0.4
        grieta = _uno(_crujido_madera(r, dd, 620 * hondo, 300 * hondo, 55)) * _arco(dd, 0.02, 0.2)
        terrones = _uno(_granulado(r, dd, 160 * _decae(dd, 0.12), 250, 1900, 9, 2.2))
        _poner(v, 0.5 * grieta + 0.75 * terrones, t0, 0.7)
        _poner(v, _golpe_sordo(r, 0.18, 110 * hondo, 0.03), t0 + 0.05, 0.35)
    return _norm(_bordes(_filtro(v, 70, 5000) * _arco(d, 0.25, 0.45), 20), 0.45)


def _mosca(r, d, f0, cerca):
    """Una mosca que da vueltas: el zumbido de las alas, que sube al acercarse y baja al irse."""
    t = _t(d)
    f = f0 * (1 + 0.07 * np.cos(np.pi * t / d) + 0.02 * np.sin(PI2 * 3.1 * t + r.uniform(0, 6)))
    v = _filtro(2 * ((np.cumsum(f) / SR) % 1.0) - 1, 150, 2300)
    return _uno(v) * np.exp(-((t - cerca * d) / (0.24 * d)) ** 2) * np.sin(np.pi * t / d)


def _suceso_marea_roja():
    """La marea roja: dos olas espesas que rompen sin fuerza, burbujas gordas en la espuma y las moscas que rondan la orilla."""
    r = np.random.default_rng(21947)
    d = 3.0
    t = _t(d)
    ola = 0.25 + np.exp(-((t - 0.75) / 0.42) ** 2) + 0.85 * np.exp(-((t - 2.1) / 0.45) ** 2)
    v = 0.6 * _ruido(r, d, 70, 750) * ola + 0.14 * _ruido(r, d, 500, 2200) * ola
    for _ in range(26):
        t0 = r.uniform(0.6, 2.7)
        _poner(v, _gota(r, r.uniform(170, 420), 0.11), t0, r.uniform(0.08, 0.2))
    for t0, dd, f0, cerca in ((0.1, 1.5, 205, 0.5), (0.9, 1.3, 172, 0.45), (1.55, 1.4, 228, 0.5)):
        _poner(v, _mosca(r, dd, f0, cerca), t0, 0.27)
    return _norm(_bordes(_filtro(v, 60, 4200) * _arco(d, 0.2, 0.4), 20), 0.5)


def _vacuna():
    """La vacuna: el tapón del frasco que salta, el algodón que frota el brazo dos veces y el pinchazo, corto."""
    r = np.random.default_rng(21948)
    d = 1.5
    v = np.zeros(int(SR * d))
    tt = _t(0.09)
    tapon = np.sin(PI2 * np.cumsum(520 + 480 * tt / 0.09) / SR) * np.exp(-tt / 0.018) * np.minimum(1.0, tt / 0.002)
    _poner(v, tapon, 0.05, 0.75)
    _poner(v, _ruido(r, 0.05, 700, 3200) * _decae(0.05, 0.008), 0.05, 0.3)
    _poner(v, _modos(r, 0.2, ((1450, 1.0, 0.03), (2350, 0.35, 0.02))), 0.17, 0.16)              # el frasco en la bandeja
    for t0 in (0.42, 0.68):
        _poner(v, _pasada(r, 0.25, 700, 3600), t0, 0.32)                                         # el algodón
    _poner(v, _modos(r, 0.05, ((1900, 1.0, 0.006), (2900, 0.4, 0.004))), 1.08, 0.5)              # la aguja
    _poner(v, _pasada(r, 0.22, 900, 3300, 0.6) * _decae(0.22, 0.12), 1.1, 0.26)                  # el émbolo que empuja
    _poner(v, _modos(r, 0.05, ((1250, 1.0, 0.008),)), 1.33, 0.25)                                # llega al tope
    return _norm(_bordes(_filtro(v, 120, 5000), 8), 0.5)


def _aviso_urgente():
    """El aviso de móvil que no puede esperar: tres golpes graves, iguales y rápidos, con cuerpo para oírlos en la calle."""
    v = np.zeros(int(SR * 0.8))
    for i, (t0, g) in enumerate(((0.0, 0.9), (0.17, 0.95), (0.34, 1.0))):
        dd = 0.17 if i < 2 else 0.45
        golpe = sum(a * _seno(f, dd) for f, a in ((196, 1.0), (392, 0.75), (588, 0.4), (784, 0.2)))
        _poner(v, _bordes(golpe * _decae(dd, 0.07 if i < 2 else 0.12, 0.004), 6), t0, g)
    return _norm(_bordes(v, 6), 0.6)


def _aviso_contestar():
    """El aviso de móvil que pide respuesta: dos notas redondas que suben, como una pregunta."""
    v = np.zeros(int(SR * 0.6))
    for t0, f, dd in ((0.0, 523.25, 0.22), (0.16, 784.0, 0.44)):
        nota = _seno(f, dd) + 0.25 * _seno(2 * f, dd) * _decae(dd, 0.05) + 0.1 * _seno(3 * f, dd) * _decae(dd, 0.02)
        _poner(v, _bordes(nota * _decae(dd, 0.11, 0.006), 8), t0, 1.0)
    return _norm(_bordes(v, 6), 0.5)


# ------------------------------------------------------------------ las tareas de casa
def _barrer_casa():
    """La escoba en el suelo de casa: cuatro pasadas cortas, con las cerdas que se arrastran y el golpecito al apoyarla."""
    r = np.random.default_rng(21949)
    d = 2.0
    v = np.zeros(int(SR * d))
    for i, t0 in enumerate((0.04, 0.52, 1.0, 1.48)):
        dd = 0.38 * r.uniform(0.92, 1.06)
        cerdas = 0.6 * _pasada(r, dd, 900, 4200, 0.7) + 0.55 * _uno(_granulado(r, dd, 700, 900, 4300, 2.2, 0.6)) * _arco(dd, 0.08, 0.16)
        _poner(v, cerdas, t0, 1.0 if i % 2 == 0 else 0.8)
        _poner(v, _golpe_sordo(r, 0.1, 150, 0.015), t0, 0.22)
        _poner(v, _uno(_granulado(r, 0.14, 130, 700, 3000, 4, 1.0)), t0 + dd * 0.7, 0.22)         # las migas que corren
    return _norm(_bordes(_sala(_filtro(v, 150, 5000), r, cola=0.35, mezcla=0.12)[: len(v)], 10), 0.45)


def _fregar_suelo():
    """La fregona: se escurre en el cubo, con el agua que chorrea, y dos pasadas largas y mojadas por el suelo."""
    r = np.random.default_rng(21950)
    d = 2.5
    v = np.zeros(int(SR * d))
    dd = 0.95
    tt = _t(dd)
    escurre = _ruido(r, dd, 280, 2400) * np.exp(-((tt - 0.28) / 0.24) ** 2)
    for _ in range(22):
        _poner(escurre, _gota(r, r.uniform(380, 1050), 0.06), 0.15 + 0.75 * r.random() ** 1.3, r.uniform(0.15, 0.4))
    _poner(v, escurre, 0.03, 0.7)
    _poner(v, _uno(_crujido_madera(r, 0.3, 420, 300, 45)) * _arco(0.3, 0.05, 0.1), 0.1, 0.2)      # el escurridor de plástico
    _poner(v, _golpe_sordo(r, 0.2, 120, 0.03) + 0.4 * _chapoteo(r, 0.2, 0.3), 1.08, 0.4)          # la fregona cae al suelo
    for t0, largo in ((1.15, 0.62), (1.8, 0.64)):
        mojada = _pasada(r, largo, 260, 2100, 0.7) * (0.8 + 0.2 * _uno(_filtro(r.standard_normal(int(SR * largo)), hi=16)))
        _poner(v, mojada, t0, 0.65)
    return _norm(_bordes(_sala(_filtro(v, 90, 4500), r, cola=0.35, mezcla=0.12)[: len(v)], 12), 0.45)


def _quitar_polvo():
    """El paño seco sobre un mueble: pasadas ligeras y rápidas, de ida y vuelta, y dos sacudidas al final."""
    r = np.random.default_rng(21951)
    d = 1.5
    v = np.zeros(int(SR * d))
    for i in range(4):
        ida = i % 2 == 0
        _poner(v, _pasada(r, 0.23, 800 if ida else 650, 3900 if ida else 3000), 0.03 + 0.24 * i, 0.8 if ida else 0.65)
    for t0, g in ((1.05, 0.9), (1.24, 0.75)):                                                    # el paño que se sacude
        tt = _t(0.16)
        _poner(v, _ruido(r, 0.16, 250, 2600) * np.exp(-tt / 0.035) * np.minimum(1.0, tt / 0.006), t0, g)
    return _norm(_bordes(_filtro(v, 150, 4600), 10), 0.4)


def _loza(r, f, d=0.3):
    """Un plato que toca otro: la loza suena seca, con pocos parciales."""
    return _modos(r, d, ((f, 1.0, 0.045), (f * 1.58, 0.55, 0.03), (f * 2.4, 0.25, 0.018))) + 0.25 * _ruido(r, d, 700, 3500) * _decae(d, 0.006)


def _fregar_platos():
    """Los platos: el grifo que corre en la pila, el estropajo que da vueltas en un plato y la loza que se deja a escurrir."""
    r = np.random.default_rng(21952)
    d = 2.5
    t = _t(d)
    v = 0.22 * _ruido(r, d, 350, 2600) * (0.85 + 0.15 * _uno(_filtro(r.standard_normal(len(t)), hi=9)))
    for _ in range(40):
        _poner(v, _gota(r, r.uniform(450, 1300), 0.05), r.uniform(0.0, 2.4), r.uniform(0.04, 0.12))
    dd = 1.25
    frota = _ruido(r, dd, 800, 3600) * (0.35 + 0.65 * np.sin(np.pi * 3.4 * _t(dd)) ** 2) * _arco(dd, 0.08, 0.15)
    _poner(v, frota, 0.15, 0.5)
    for t0, f, g in ((0.1, 1150, 0.35), (1.55, 1020, 0.7), (1.98, 1270, 0.6), (2.09, 1130, 0.3)):
        _poner(v, _uno(_loza(r, f)), t0, g)
    return _norm(_bordes(_filtro(v, 150, 5000) * _arco(d, 0.12, 0.25), 15), 0.45)


def _echar_sal():
    """Una pizca de sal: un puñado de granos que cae en la olla y se apaga."""
    r = np.random.default_rng(21953)
    d = 0.3
    t = _t(d)
    granos = _uno(_granulado(r, d, 900 * np.exp(-((t - 0.1) / 0.06) ** 2), 1300, 4800, 2.2, 0.6))
    v = granos + 0.14 * _ruido(r, d, 600, 2200) * np.exp(-((t - 0.12) / 0.06) ** 2)
    _poner(v, _modos(r, 0.2, ((620, 1.0, 0.035), (980, 0.5, 0.025))), 0.07, 0.14)                 # el metal de la olla
    return _norm(_bordes(_filtro(v, 300, 5200), 12), 0.4)


def _altavoz_ventanilla():
    """El altavoz de los pedidos que se abre: el chasquido del interruptor, el golpe del cono y el zumbido de la línea."""
    r = np.random.default_rng(21954)
    d = 1.0
    t = _t(d)
    abierto = np.clip((t - 0.06) / 0.03, 0, 1) * np.clip((d - 0.02 - t) / 0.22, 0, 1)
    zumbido = sum(g * np.sin(PI2 * f * t) for f, g in ((100, 0.5), (200, 1.0), (300, 0.6), (500, 0.35), (700, 0.2)))
    v = 0.3 * _uno(zumbido) * abierto + 0.22 * _ruido(r, d, 400, 2600) * abierto
    _poner(v, _ruido(r, 0.04, 500, 3200) * _decae(0.04, 0.006, 0.001), 0.03, 0.9)
    _poner(v, _modos(r, 0.12, ((330, 1.0, 0.02), (780, 0.6, 0.012))), 0.045, 0.75)
    _poner(v, _ruido(r, 0.03, 500, 2800) * _decae(0.03, 0.005, 0.001), 0.95, 0.12)
    return _norm(_bordes(_filtro(v, 170, 3400), 8), 0.45)


# ------------------------------------------------------------------ los hermanos y el baño
def _juguete_cae(r):
    """Un juguete de plástico hueco que cae al suelo y rebota."""
    v = np.zeros(int(SR * 0.55))
    for t0, g in ((0.0, 1.0), (0.17, 0.5), (0.28, 0.28), (0.35, 0.15)):
        _poner(v, _modos(r, 0.14, ((410 * r.uniform(0.96, 1.05), 1.0, 0.022), (870, 0.6, 0.014), (1560, 0.3, 0.008))), t0, g)
        _poner(v, _ruido(r, 0.05, 400, 3000) * _decae(0.05, 0.007, 0.001), t0, 0.35 * g)
    return v


def _hermanos_pelea():
    """Dos hermanos que se pelean: tirones de ropa, dos voces pequeñas que protestan a la vez, sin palabras, y un juguete que
    acaba en el suelo."""
    r = np.random.default_rng(21955)
    d = 2.0
    v = np.zeros(int(SR * d))
    for t0, dd in ((0.05, 0.22), (0.4, 0.18), (0.72, 0.25), (1.1, 0.2)):
        _poner(v, _pasada(r, dd, 350, 2600), t0, 0.28)
        _poner(v, _golpe_sordo(r, 0.12, 130, 0.02), t0 + 0.06, 0.25)
    for t0, dd, curva, abre in ((0.08, 0.3, (330, 390, 350), 0.8), (0.32, 0.42, (420, 520, 470, 400), 1.0), (0.78, 0.26, (310, 370, 300), 0.75),
                                (0.95, 0.55, (440, 560, 540, 430, 360), 1.05), (1.62, 0.32, (350, 330, 270), 0.85)):
        _poner(v, _nino(r, dd, curva, abre, 0.14), t0, 0.62)
    _poner(v, _juguete_cae(r), 1.36, 0.6)
    return _norm(_bordes(_sala(_filtro(v, 110, 4600), r, cola=0.35, mezcla=0.14)[: len(v)], 12), 0.5)


def _hermanos_juegan():
    """Dos hermanos que juegan: carreritas de pies pequeños por el pasillo y dos risas, una más aguda que la otra."""
    r = np.random.default_rng(21956)
    d = 2.6
    v = np.zeros(int(SR * d))
    t0 = 0.05
    while t0 < 2.3:
        _poner(v, _golpe_sordo(r, 0.1, r.uniform(125, 165), 0.018) + 0.35 * _madera(r, r.uniform(330, 420), 0.1, 0.5), t0, r.uniform(0.2, 0.34))
        t0 += r.uniform(0.12, 0.17)
    _poner(v, _risa(r, 430, 5), 0.25, 0.6)
    _poner(v, _risa(r, 345, 4, 0.19), 0.95, 0.5)
    _poner(v, _risa(r, 455, 4, 0.16), 1.65, 0.6)
    return _norm(_bordes(_sala(_filtro(v, 100, 4600), r, cola=0.4, mezcla=0.16)[: len(v)] * _arco(d, 0.02, 0.25), 12), 0.5)


def _bano_nino():
    """El baño: manotazos en el agua de la bañera, gotas que caen y una risa corta entre las baldosas."""
    r = np.random.default_rng(21957)
    d = 2.6
    v = np.zeros(int(SR * d))
    for t0, dd, g in ((0.05, 0.35, 0.8), (0.42, 0.4, 1.0), (0.95, 0.35, 0.75), (1.75, 0.45, 0.9), (2.05, 0.4, 0.6)):
        _poner(v, _uno(_filtro(_chapoteo(r, dd, 0.8), 150, 3200)), t0, 0.55 * g)
        _poner(v, _golpe_sordo(r, 0.15, 140, 0.025), t0, 0.25 * g)
    for _ in range(34):
        _poner(v, _gota(r, r.uniform(420, 1250), 0.06), r.uniform(0.1, 2.45), r.uniform(0.06, 0.2))
    _poner(v, _risa(r, 440, 3), 1.2, 0.42)
    return _norm(_bordes(_sala(_filtro(v, 110, 4600), r, cola=0.6, mezcla=0.2)[: len(v)] * _arco(d, 0.02, 0.3), 12), 0.5)


# ------------------------------------------------------------------ la carretera
def _puente_agua():
    """El río desde lo alto de un puente (en bucle): el agua que corre abajo, sin brillo por la distancia, y el hueco del
    arco, que la devuelve grave."""
    r = np.random.default_rng(21958)
    d = 9.0
    v = 0.55 * _ruido(r, d, 160, 1300) * _vaiven(d, 4, 0.25) + 0.22 * _ruido(r, d, 700, 2600) * _vaiven(d, 7, 0.35, 1.7)
    for _ in range(420):
        _en_redondo(v, _gota(r, r.uniform(260, 950), 0.08), r.uniform(0, d), r.uniform(0.03, 0.14))
    v += 0.5 * _ruido(r, d, 85, 210) * _vaiven(d, 3, 0.3, 0.8)                                   # el aire bajo el arco
    eco = sum(g * np.roll(v, int(SR * s)) for s, g in ((0.043, 0.45), (0.081, 0.3), (0.127, 0.2)))
    v = _filtro(v, 60, 3000) + _filtro(eco, 80, 900)
    return _norm(v, 0.45)


def _puente_junta():
    """Las ruedas de delante y las de atrás sobre la junta metálica de un puente: dos golpes secos."""
    r = np.random.default_rng(21959)
    v = np.zeros(int(SR * 0.4))
    for t0, g in ((0.008, 1.0), (0.15, 0.85)):
        _poner(v, _golpe_sordo(r, 0.16, 85, 0.028), t0, 0.8 * g)
        _poner(v, _modos(r, 0.18, ((215, 1.0, 0.03), (465, 0.7, 0.022), (890, 0.35, 0.013), (1430, 0.15, 0.008))), t0, 0.6 * g)
        _poner(v, _ruido(r, 0.04, 300, 2200) * _decae(0.04, 0.006, 0.001), t0, 0.3 * g)
    return _norm(_bordes(_filtro(v, 50, 3500), 6), 0.6)


def _tunel_dentro():
    """Rodar dentro de un túnel (en bucle): el retumbo grave que llena el tubo y el ruido de las ruedas, cerrado y sin brillo."""
    r = np.random.default_rng(21960)
    d = 7.0
    v = 0.7 * _ruido(r, d, 45, 190) * _vaiven(d, 3, 0.2) + 0.5 * _ruido(r, d, 110, 420) * _vaiven(d, 5, 0.25, 2.0)
    for f in (74, 111, 148):                                                                     # los tonos propios del tubo
        v += 0.22 * _ruido(r, d, f * 0.94, f * 1.06) * _vaiven(d, 4, 0.4, f)
    v += 0.13 * _ruido(r, d, 350, 1100) * _vaiven(d, 6, 0.3, 1.0)
    return _norm(_filtro(v, 40, 1400), 0.5)


def _avion_cielo():
    """Un avión de pasajeros muy alto, oído desde el suelo (en bucle): el rumor ancho y grave de los reactores, que el aire
    hace ir y venir, sin el silbido de cerca, que no llega."""
    r = np.random.default_rng(21972)
    d = 8.0
    v = 0.7 * _ruido(r, d, 70, 240) * _vaiven(d, 2, 0.25) + 0.6 * _ruido(r, d, 180, 620) * _vaiven(d, 3, 0.35, 1.3)
    v += 0.22 * _ruido(r, d, 500, 1500) * _vaiven(d, 5, 0.45, 2.4)
    for f, g in ((96, 0.2), (143, 0.16), (212, 0.1)):                                            # los reactores, desafinados entre sí
        v += g * _ruido(r, d, f * 0.97, f * 1.03) * _vaiven(d, 3, 0.4, f)
    eco = np.roll(v, int(SR * 0.021)) * 0.4                                                     # lo que rebota en el suelo
    return _norm(_filtro(v + eco, 60, 1600), 0.5)


def _tunel_boca():
    """La boca del túnel: el golpe de aire que empuja el coche y se cierra detrás."""
    r = np.random.default_rng(21961)
    d = 0.8
    t = _t(d)
    env = np.minimum(1.0, t / 0.07) ** 2 * np.exp(-np.maximum(0, t - 0.09) / 0.16)
    golpe = 0.9 * _ruido(r, d, 45, 260) * env + 0.5 * _ruido(r, d, 250, 1500) * np.minimum(1.0, t / 0.05) ** 2 * np.exp(-np.maximum(0, t - 0.06) / 0.09)
    golpe += 0.45 * np.sin(PI2 * np.cumsum(92 - 38 * t / d) / SR) * env
    return _norm(_bordes(_filtro(golpe, 40, 2600), 25), 0.6)


def _barrera(semilla, f_ini, f_fin, tope):
    """La barrera del paso a nivel: el motor eléctrico con su reductora, el brazo que tiembla y el tope al llegar."""
    r = np.random.default_rng(semilla)
    d = 2.0
    t = _t(d)
    fin = 1.6
    marcha = np.minimum(1.0, t / 0.12) * np.clip((fin - t) / 0.06, 0, 1)
    f = (f_ini + (f_fin - f_ini) * np.clip(t / fin, 0, 1)) * np.minimum(1.0, 0.7 + 0.3 * t / 0.15)
    fase = np.cumsum(f) / SR
    motor = sum(g * np.sin(PI2 * k * fase) for k, g in ((0.5, 0.5), (1, 1.0), (2, 0.4), (3, 0.22), (4, 0.1)))
    motor *= 0.82 + 0.18 * np.sin(PI2 * 13 * t)
    v = (0.6 * _uno(motor) + 0.2 * _ruido(r, d, 350, 2000)) * marcha
    _poner(v, _ruido(r, 0.04, 400, 2600) * _decae(0.04, 0.006, 0.001), 0.01, 0.3)                 # el relé que salta
    _poner(v, _golpe_sordo(r, 0.25, 95, 0.04), fin, 0.75 * tope)
    _poner(v, _modos(r, 0.35, ((290, 1.0, 0.05), (640, 0.6, 0.035), (1130, 0.25, 0.02))), fin, 0.55 * tope)
    _poner(v, _modos(r, 0.2, ((300, 1.0, 0.04), (655, 0.5, 0.025))), fin + 0.13, 0.2 * tope)      # el brazo que rebota
    return _norm(_bordes(_filtro(v, 60, 3800), 10), 0.5)


def _barrera_baja():
    """La barrera que baja: el motor pierde tono y el brazo da en el apoyo con un golpe claro."""
    return _barrera(21962, 330, 205, 0.6)


def _barrera_sube():
    """La barrera que sube: el motor gana tono y el brazo llega arriba con un tope más flojo."""
    return _barrera(21963, 205, 330, 0.4)


def _barrera_rota():
    """La barrera que te llevas por delante: la madera que se parte, el herraje que golpea y los trozos que caen."""
    r = np.random.default_rng(21964)
    d = 1.0
    v = np.zeros(int(SR * d))
    _poner(v, _golpe_sordo(r, 0.3, 80, 0.05), 0.01, 0.9)
    _poner(v, _uno(_granulado(r, 0.3, 260 * _decae(0.3, 0.08), 450, 3300, 9, 2.0)), 0.01, 0.8)
    _poner(v, _uno(_crujido_madera(r, 0.28, 760, 380, 90)) * _arco(0.28, 0.004, 0.15), 0.02, 0.5)
    _poner(v, _modos(r, 0.4, ((375, 1.0, 0.07), (820, 0.6, 0.045), (1390, 0.3, 0.03), (2050, 0.12, 0.02))), 0.035, 0.5)
    for t0, f, g in ((0.44, 520, 0.42), (0.57, 430, 0.3), (0.63, 610, 0.26), (0.79, 480, 0.17)):
        _poner(v, _madera(r, f, 0.12, 1.0), t0, g)
    return _norm(_bordes(_filtro(v, 55, 4600), 8), 0.6)


def _tren_cruza():
    """El tren que cruza delante de ti (en bucle): cinco coches, cada uno con las cuatro ruedas de sus dos bogies sobre la
    junta del raíl, el retumbo en el suelo y el aire que empuja entre coche y coche."""
    r = np.random.default_rng(21965)
    d = 7.0
    coches = 5
    paso = d / coches
    v = 0.6 * _ruido(r, d, 45, 260) * _vaiven(d, coches, 0.35) + 0.3 * _ruido(r, d, 220, 1100) * _vaiven(d, coches, 0.5, 0.9)
    v += 0.1 * _ruido(r, d, 900, 2800) * _vaiven(d, coches, 0.6, 0.9)
    for c in range(coches):
        for k, dt in enumerate((0.0, 0.13, 0.5, 0.63)):
            t0 = c * paso + 0.1 + dt + r.uniform(-0.006, 0.006)
            g = r.uniform(0.85, 1.0) * (1.0 if k % 2 == 0 else 0.8)
            _en_redondo(v, _golpe_sordo(r, 0.2, 72, 0.04), t0, 0.8 * g)
            _en_redondo(v, _modos(r, 0.2, ((245, 1.0, 0.03), (530, 0.7, 0.022), (980, 0.4, 0.015), (1620, 0.15, 0.009))), t0, 0.5 * g)
            _en_redondo(v, _ruido(r, 0.05, 350, 2600) * _decae(0.05, 0.009, 0.001), t0, 0.35 * g)
    return _norm(_filtro(v, 40, 3600), 0.6)


def _coche_pasa():
    """Un vehículo que se cruza deprisa: el soplo que llega, su motor que cae de tono al pasar y se va."""
    r = np.random.default_rng(21966)
    d = 0.8
    t = _t(d)
    env = np.where(t < 0.3, np.exp(-((t - 0.3) / 0.12) ** 2), np.exp(-((t - 0.3) / 0.19) ** 2))
    cae = 0.5 - 0.5 * np.tanh((t - 0.32) / 0.06)
    soplo = _ruido(r, d, 260, 2300) * cae + 0.8 * _ruido(r, d, 160, 1200) * (1 - cae)
    fase = np.cumsum(118 + 38 * cae) / SR
    motor = sum(g * np.sin(PI2 * k * fase) for k, g in ((1, 1.0), (2, 0.6), (3, 0.35), (4, 0.2)))
    v = (0.75 * soplo + 0.28 * _uno(motor) + 0.35 * _ruido(r, d, 50, 200)) * env
    return _norm(_bordes(_filtro(v, 45, 3600), 20), 0.5)


def _limpiaparabrisas():
    """El limpiaparabrisas en mojado (en bucle): la goma que barre el agua a un lado y al otro, el golpe blando al dar la
    vuelta y el motorcillo debajo."""
    r = np.random.default_rng(21967)
    d = 2.0
    t = _t(d)
    v = 0.05 * sum(g * np.sin(PI2 * f * t) for f, g in ((95, 1.0), (190, 0.5), (285, 0.25))) * _vaiven(d, 2, 0.4)
    for t0, lo, hi, g in ((0.12, 480, 2500, 1.0), (1.12, 380, 2000, 0.9)):
        dd = 0.72
        tt = _t(dd)
        goma = _pasada(r, dd, lo, hi, 0.6) * (0.88 + 0.12 * np.sin(PI2 * 31 * tt))
        _en_redondo(v, goma, t0, 0.6 * g)
        _en_redondo(v, _golpe_sordo(r, 0.16, 105, 0.025), t0 + dd - 0.02, 0.4 * g)
    return _norm(_filtro(v, 70, 3400), 0.4)


# ------------------------------------------------------------------ las criptas y el taller del museo
def _cripta_losa():
    """El bastón en una losa: un toque con el tono de la piedra bien claro, para que al subirlo suene firme y al bajarlo,
    hueca."""
    r = np.random.default_rng(21968)
    d = 0.4
    v = _modos(r, d, ((430, 1.0, 0.07), (860 * 1.17, 0.4, 0.035), (430 * 3.6, 0.14, 0.016)))
    _poner(v, _ruido(r, 0.03, 500, 3000) * _decae(0.03, 0.004, 0.0008), 0.0, 0.5)                 # la contera del bastón
    return _norm(_bordes(_sala(_filtro(v, 120, 4200), r, cola=0.35, mezcla=0.14)[: int(SR * d)] * np.clip((d - _t(d)) / 0.1, 0, 1), 1.5), 0.6)


def _cripta_losa_cae():
    """La losa que se hunde: el roce de la piedra al ceder, el golpe hondo y los cascotes que siguen cayendo."""
    r = np.random.default_rng(21969)
    d = 1.0
    v = np.zeros(int(SR * d))
    _poner(v, _pasada(r, 0.2, 180, 1500, 0.6), 0.01, 0.45)
    _poner(v, _golpe_sordo(r, 0.5, 62, 0.1), 0.17, 1.0)
    _poner(v, _modos(r, 0.3, ((185, 1.0, 0.05), (410, 0.5, 0.03))), 0.17, 0.5)
    dd = 0.75
    _poner(v, _uno(_granulado(r, dd, 120 * _decae(dd, 0.3) + 4, 220, 2300, 14, 3.0)), 0.2, 0.75)
    for t0, f, g in ((0.36, 520, 0.4), (0.5, 690, 0.3), (0.68, 600, 0.22), (0.8, 780, 0.14)):
        _poner(v, _modos(r, 0.1, ((f, 1.0, 0.012), (f * 2.3, 0.4, 0.007))), t0, g)
    return _norm(_bordes(_sala(_filtro(v, 42, 3800), r, cola=0.6, mezcla=0.2)[: len(v)], 15), 0.6)


def _restaurar_frotar():
    """El pincel sobre una pieza antigua: cuatro pasadas cortas de ida y vuelta, con un tono propio para que se note cuándo
    suena limpia y cuándo sucia."""
    r = np.random.default_rng(21970)
    d = 1.0
    v = np.zeros(int(SR * d))
    for i, t0 in enumerate((0.02, 0.26, 0.5, 0.74)):
        dd = 0.22
        roce = 0.7 * _pasada(r, dd, 750, 1500) + 0.35 * _pasada(r, dd, 500, 3200)
        _poner(v, roce + 0.18 * _uno(_granulado(r, dd, 400, 800, 3000, 2.5, 0.7)) * _arco(dd, 0.05, 0.08), t0, 1.0 if i % 2 == 0 else 0.8)
    return _norm(_bordes(_filtro(v, 250, 4200), 12), 0.45)


def _restaurar_rompe():
    """La pieza que se estropea: un raspón que se engancha, el crujido de la grieta y dos esquirlas que caen en la mesa."""
    r = np.random.default_rng(21971)
    d = 0.6
    v = np.zeros(int(SR * d))
    tt = _t(0.2)
    raspon = _ruido(r, 0.2, 700, 3400) * (0.45 + 0.55 * np.abs(np.sin(PI2 * 27 * tt))) * _arco(0.2, 0.03, 0.03)
    _poner(v, raspon, 0.01, 0.55)
    _poner(v, _uno(_granulado(r, 0.12, 330 * _decae(0.12, 0.04), 700, 4000, 5, 1.2)), 0.2, 1.0)
    _poner(v, _modos(r, 0.15, ((740, 1.0, 0.02), (1660, 0.6, 0.012))), 0.2, 0.7)
    for t0, f, g in ((0.35, 1750, 0.3), (0.41, 1500, 0.2), (0.48, 1900, 0.12)):
        _poner(v, _cristal(r, f, 0.1) * _decae(0.1, 0.015), t0, g)
    return _norm(_bordes(_filtro(v, 250, 4800), 10), 0.5)


def _sonidos_viaje_casa():
    return {"intermitente_rapido": _intermitente_rapido(), "suceso_sequia": _suceso_sequia(), "suceso_marea_roja": _suceso_marea_roja(),
            "vacuna": _vacuna(), "aviso_urgente": _aviso_urgente(), "aviso_contestar": _aviso_contestar(), "barrer_casa": _barrer_casa(),
            "fregar_suelo": _fregar_suelo(), "quitar_polvo": _quitar_polvo(), "fregar_platos": _fregar_platos(), "echar_sal": _echar_sal(),
            "altavoz_ventanilla": _altavoz_ventanilla(), "hermanos_pelea": _hermanos_pelea(), "hermanos_juegan": _hermanos_juegan(),
            "bano_nino": _bano_nino(), "puente_agua": _puente_agua(), "puente_junta": _puente_junta(), "tunel_dentro": _tunel_dentro(),
            "tunel_boca": _tunel_boca(), "avion_cielo": _avion_cielo(), "barrera_baja": _barrera_baja(), "barrera_sube": _barrera_sube(), "barrera_rota": _barrera_rota(),
            "tren_cruza": _tren_cruza(), "coche_pasa": _coche_pasa(), "limpiaparabrisas": _limpiaparabrisas(), "cripta_losa": _cripta_losa(),
            "cripta_losa_cae": _cripta_losa_cae(), "restaurar_frotar": _restaurar_frotar(), "restaurar_rompe": _restaurar_rompe()}
