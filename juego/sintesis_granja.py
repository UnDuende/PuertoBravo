"""Los sonidos de la granja, el monte y el litoral de la 1.8.9: la helada y el granizo (agua_campo.py); el corcho que se
saca del alcornoque (silvicultura.py); el rastrillo de la sal y el del marisqueo (litoral.py); la colmena que zumba, el
ahumador y la miel que cae en el tarro (apicultura.py y las recetas del obrador); el pato, el ganso, el pavo y el conejo
(las especies de la ganadería); el cuchillo y el hacha del despiece, la empacadora del heno, el digestor de biogás, la
horca del compost y el molino del pienso (ganado_aprovecha.py); el rascador del curtido y la rueca (recetas del obrador);
la goma que sifona el gasóleo (campo_crimen.py); la campana de la cooperativa que pide gente (emergencias_campo.py) y el
motor de la cosechadora (maquinaria_campo.py).

Pensados para oírse con auriculares: suaves, sin agudos que piten (casi todo cae por debajo de los 6500 Hz), con su sitio
(el campo abierto, la nave, la sierra lejos) y normalizados por debajo de los demás golpes del juego.
Cada uno con su propio generador de azar (semillas 21924 a 21945), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _bordes, _bucle, _campana, _decae, _filtro, _motor_taller, _norm, _poner, _seno, _t
from .sintesis_monte import _chapoteo, _crujido_madera, _golpe_sordo, _gota, _hojas, _lejos, _sala, _vocal


# ------------------------------------------------------------------ ayudantes
def _grano(r, k_ms=2.5, lo=600.0, hi=4000.0, tau_ms=0.6):
    """Un grano: un choque diminuto (una piedra de sal, un grano de arena o de trigo, una púa) que se apaga enseguida."""
    k = max(8, int(SR * k_ms / 1000))
    return _filtro(r.standard_normal(k), lo, hi) * np.exp(-np.arange(k) / (SR * tau_ms / 1000))


def _granulado(r, d, tasa, lo=600.0, hi=4000.0, k_ms=2.5, tau_ms=0.6):
    """Muchos granos seguidos: `tasa` es granos por segundo (un valor o una curva, un valor por muestra)."""
    n = int(SR * d)
    tasa = np.broadcast_to(np.asarray(tasa, dtype=float), (n,))
    v = np.zeros(n)
    t0 = 0.0
    while t0 < d - 0.005:
        i = min(n - 1, int(t0 * SR))
        if tasa[i] > 0.5:
            _poner(v, _grano(r, k_ms, lo, hi, tau_ms), t0, r.uniform(0.3, 1.0))
            t0 += r.exponential(1.0 / tasa[i])
        else:
            t0 += 0.01
    return v


def _arco(d, entrada=0.05, salida=0.1):
    """Una envolvente que entra y sale suave, de la duración dada."""
    t = _t(d)
    return np.minimum(1.0, t / entrada) * np.clip((d - t) / salida, 0, 1)


def _madera(r, f=420.0, d=0.18, fuerza=1.0):
    """Un golpe de madera (el mango de un rastrillo, un banco, una tapa de colmena): el chasquido y su tono hueco."""
    t = _t(d)
    tono = sum(g * np.sin(PI2 * f * k * t + r.uniform(0, PI2)) * np.exp(-t / (0.04 / k)) for k, g in ((1, 1.0), (2.3, 0.5), (3.9, 0.25)))
    return (0.6 * tono + _filtro(r.standard_normal(len(t)), 300, 3500) * np.exp(-t / 0.006)) * fuerza


def _cristal(r, f=1500.0, d=0.4):
    """Un tintineo de cristal grueso (un tarro): pocos parciales que suenan un rato, sin brillo de más."""
    t = _t(d)
    return sum(g * np.sin(PI2 * f * k * t + r.uniform(0, PI2)) * np.exp(-t / tau) for k, g, tau in ((1, 1.0, 0.12), (2.04, 0.45, 0.07), (2.9, 0.2, 0.05)))


def _chorro(r, d, lo=250.0, hi=2500.0):
    """Un chorro de líquido que cae: ruido de banda con su temblor y burbujas sueltas."""
    t = _t(d)
    temblor = 0.75 + 0.25 * _filtro(r.standard_normal(len(t)), hi=18) * 25
    v = _filtro(r.standard_normal(len(t)), lo, hi) * np.clip(temblor, 0.4, 1.2)
    for _ in range(int(d * 18)):
        _poner(v, _gota(r, r.uniform(400, 1100), 0.05), r.uniform(0, max(0.01, d - 0.06)), r.uniform(0.2, 0.5))
    return v


def _zumbido_abejas(r, d, n=28, f_lo=190.0, f_hi=260.0):
    """Muchas abejas a la vez: cada ala es un zumbido de sierra con su vaivén, por el cuerpo de la colmena."""
    t = _t(d)
    v = np.zeros(len(t))
    for _ in range(n):
        f = r.uniform(f_lo, f_hi) * (1 + 0.03 * np.sin(PI2 * r.uniform(0.3, 1.5) * t + r.uniform(0, 6)))
        fase = np.cumsum(f) / SR
        cerca = 0.5 + 0.5 * np.sin(PI2 * r.uniform(0.2, 0.8) * t + r.uniform(0, 6))
        v += (2 * (fase % 1.0) - 1) * cerca ** 2
    return _filtro(v, 150, 2800) + 0.5 * _filtro(v, 400, 900)


def _graznido(r, d, f0, formantes, aspereza=0.3, cae=0.2, aire=0.12):
    """Un graznido de ave de corral: la voz por la nariz, con su caída de tono y su ataque seco."""
    t = _t(d)
    f = f0 * (1 + 0.08 * np.exp(-t / 0.02) - cae * t / d)
    s = _vocal(f, formantes, r, aire=aire, aspereza=aspereza)
    return s * np.minimum(1.0, t / 0.008) * np.minimum(1.0, (d - t) / 0.04)


# ------------------------------------------------------------------ el tiempo en el campo
def _helada_campo():
    """La noche helada: el campo quieto, sin un pájaro; la escarcha que cruje en las hojas al moverse con el frío y un
    soplo de aire helado que pasa entre los surcos y se va."""
    r = np.random.default_rng(21924)
    d = 3.0
    t = _t(d)
    v = 0.05 * _filtro(r.standard_normal(len(t)), 60, 400)                            # la noche quieta, casi nada
    for t0 in (0.15, 0.9, 1.7, 2.35):                                                  # la escarcha que cruje, a ratos
        dd = r.uniform(0.25, 0.45)
        tasa = 260 * np.sin(np.pi * _t(dd) / dd)
        _poner(v, _granulado(r, dd, tasa, 1200, 4800, 1.8, 0.4), t0, r.uniform(0.35, 0.6))
    soplo = _filtro(r.standard_normal(len(t)), 250, 1800) * np.exp(-((t - 1.6) / 0.6) ** 2)        # el aire frío que pasa
    soplo *= 0.8 + 0.2 * np.sin(PI2 * 0.9 * t)
    v += 0.55 * soplo
    return _norm(_bordes(_sala(_filtro(v, 60, 5500), r, cola=1.0, mezcla=0.2, lo=200, hi=3000)[: len(t)], 40), 0.45)


def _granizo_campo():
    """El pedrisco: las piedras de hielo que golpean las hojas, la tierra y la chapa de una caseta, cada vez más seguidas,
    y un trueno que rueda lejos."""
    r = np.random.default_rng(21925)
    d = 4.0
    t = _t(d)
    n = len(t)
    v = np.zeros(n)
    tasa = 40 + 120 * np.minimum(1.0, t / 1.5)
    t0 = 0.05
    while t0 < d - 0.1:
        donde = r.random()
        if donde < 0.45:                                                                # en las hojas: un golpe seco y corto
            _poner(v, _grano(r, 6, 800, 4200, 1.5), t0, r.uniform(0.3, 0.7))
        elif donde < 0.8:                                                               # en la tierra: sordo
            _poner(v, _grano(r, 12, 150, 1200, 3.0), t0, r.uniform(0.4, 0.8))
        else:                                                                           # en la chapa: un tin pequeño
            k = int(SR * 0.12)
            tk = np.arange(k) / SR
            f = r.uniform(900, 1700)
            tin = sum(g * np.sin(PI2 * f * m * tk) * np.exp(-tk / (0.05 / m)) for m, g in ((1, 1.0), (2.7, 0.4)))
            _poner(v, tin, t0, r.uniform(0.15, 0.35))
            _poner(v, _grano(r, 3, 1000, 4000, 0.5), t0, 0.3)
        t0 += r.exponential(1.0 / tasa[min(n - 1, int(t0 * SR))])
    trueno = _filtro(r.standard_normal(n), 25, 260) * np.exp(-((t - 1.6) / 0.25) ** 2 * 0.5) * (0.5 + 0.5 * np.abs(_filtro(r.standard_normal(n), hi=6) * 30).clip(0, 1))
    trueno *= np.clip((t - 0.9) / 0.3, 0, 1) * np.exp(-np.maximum(0, t - 1.6) / 0.9)
    v = v / (np.max(np.abs(v)) or 1.0) + 0.9 * trueno / (np.max(np.abs(trueno)) or 1.0)
    return _norm(_bordes(_filtro(v, 30, 6000), 30), 0.6)


# ------------------------------------------------------------------ el monte y el litoral
def _corcho_descorche():
    """El descorche: el hacha que golpea la corteza del alcornoque dos veces, la plancha de corcho que cruje al
    despegarse del tronco y cae, ligera y hueca, al suelo."""
    r = np.random.default_rng(21926)
    d = 2.0
    v = np.zeros(int(SR * d))
    for t0 in (0.05, 0.5):                                                             # el hacha en la corteza blanda
        golpe = _madera(r, 260, 0.22, 1.0) + 0.6 * _golpe_sordo(r, 0.22, 110, 0.03)
        _poner(v, golpe, t0, 0.9)
    _poner(v, _crujido_madera(r, 0.55, 700, 400, 70) * _arco(0.55, 0.05, 0.1), 0.85, 0.5)       # se despega
    tc = _t(0.35)                                                                       # la plancha que cae: hueca y ligera
    plancha = sum(g * np.sin(PI2 * f * tc) * np.exp(-tc / 0.05) for f, g in ((330, 1.0), (520, 0.6), (870, 0.3)))
    plancha += _filtro(r.standard_normal(len(tc)), 200, 2500) * np.exp(-tc / 0.015)
    _poner(v, plancha, 1.48, 0.7)
    _poner(v, plancha * 0.5, 1.62, 0.3)                                                # rebota una vez
    _poner(v, _hojas(r, 0.3, 0.6) * _decae(0.3, 0.1), 1.5, 0.3)
    return _norm(_bordes(_filtro(v, 70, 6000), 8), 0.6)


def _rastrillo(r, d, lo, hi, tasa, humedo=0.0):
    """Una pasada de rastrillo: los dientes que arrastran los granos, con el roce de fondo; húmedo, más sordo."""
    t = _t(d)
    arco = np.sin(np.pi * t / d) ** 0.7
    granos = _granulado(r, d, tasa * (0.3 + 0.7 * arco), lo, hi, 3.0, 0.8)
    roce = _filtro(r.standard_normal(len(t)), lo * 0.6, hi * 0.6) * arco
    v = granos / (np.max(np.abs(granos)) or 1.0) + (0.35 + 0.4 * humedo) * roce / (np.max(np.abs(roce)) or 1.0)
    return v * arco


def _sal_rastrillo():
    """La sal de la era: el rastrillo de madera que arrastra la sal húmeda en dos pasadas largas, con el golpe del mango
    al empezar cada una y el crujido de los cristales que se amontonan."""
    r = np.random.default_rng(21927)
    d = 2.5
    v = np.zeros(int(SR * d))
    for t0, dd in ((0.05, 1.0), (1.3, 1.05)):
        _poner(v, _madera(r, 380, 0.15, 0.6), t0, 0.5)
        _poner(v, _rastrillo(r, dd, 500, 3800, 900, humedo=0.4), t0 + 0.04, 0.8)
    return _norm(_bordes(_filtro(v, 120, 5500), 10), 0.55)


def _marisqueo_rastro():
    """El marisqueo: el rastro que se hunde en la arena mojada y tira, con el agua que entra en el surco, y las conchas que
    chocan en la cesta."""
    r = np.random.default_rng(21928)
    d = 2.5
    v = np.zeros(int(SR * d))
    for t0, dd in ((0.05, 0.9), (1.2, 0.95)):
        _poner(v, _rastrillo(r, dd, 250, 2400, 600, humedo=1.0), t0, 0.75)
        _poner(v, _chapoteo(r, 0.4, 0.4), t0 + dd * 0.6, 0.35)                        # el agua que entra en el surco
    for t0 in (1.0, 1.07, 2.25, 2.3, 2.36):                                            # las conchas en la cesta
        k = int(SR * 0.04)
        tk = np.arange(k) / SR
        _poner(v, np.sin(PI2 * r.uniform(1800, 2600) * tk) * np.exp(-tk / 0.008), t0, 0.25)
    v += 0.05 * _filtro(r.standard_normal(len(v)), 200, 1500)                          # la orilla, muy quieta
    return _norm(_bordes(_filtro(v, 80, 5500), 10), 0.55)


# ------------------------------------------------------------------ las colmenas y la miel
def _abejas_colmena():
    """La colmena que se abre: el golpe de la tapa al levantarla y el zumbido de las abejas, que sube y se hace grande al
    quedar los cuadros al aire."""
    r = np.random.default_rng(21929)
    d = 3.0
    t = _t(d)
    zumbido = _zumbido_abejas(r, d)
    zumbido = zumbido / (np.max(np.abs(zumbido)) or 1.0) * (0.25 + 0.75 * np.clip((t - 0.3) / 1.4, 0, 1) ** 0.8) * _arco(d, 0.2, 0.4)
    v = zumbido.copy()
    _poner(v, _madera(r, 300, 0.2, 1.0), 0.3, 0.6)                                    # la tapa de madera
    _poner(v, _crujido_madera(r, 0.25, 900, 600, 50), 0.2, 0.25)                      # el propóleo que pega la tapa
    return _norm(_bordes(_filtro(v, 120, 5000), 20), 0.5)


def _ahumador_colmena():
    """El ahumador y la cata: tres soplidos del fuelle que echan humo, con el cuero que cruje, y dos cuadros que se sacan
    rozando la madera de la colmena; las abejas, calmadas, zumban bajo."""
    r = np.random.default_rng(21930)
    d = 3.0
    t = _t(d)
    v = 0.18 * _zumbido_abejas(r, d, 14, 180, 230) / 40.0
    for t0 in (0.08, 0.55, 1.02):
        dd = 0.3
        tt = _t(dd)
        soplo = _filtro(r.standard_normal(len(tt)), 300, 2200) * np.sin(np.pi * tt / dd) ** 1.5
        _poner(v, soplo, t0, 0.7)
        _poner(v, _crujido_madera(r, 0.12, 600, 400, 60) * 0.4, t0 - 0.02, 0.3)      # el cuero del fuelle
    for t0 in (1.6, 2.3):                                                              # los cuadros que salen rozando
        dd = 0.5
        tt = _t(dd)
        roce = _filtro(r.standard_normal(len(tt)), 400, 2600) * np.sin(np.pi * tt / dd)
        roce *= 0.6 + 0.4 * np.abs(np.sin(PI2 * 22 * tt))
        _poner(v, roce, t0, 0.5)
        _poner(v, _madera(r, 520, 0.12, 0.5), t0 + dd, 0.4)
    return _norm(_bordes(_filtro(v, 120, 5500), 20), 0.5)


def _envasar_miel():
    """La miel que se envasa: el tarro de cristal que se deja en la mesa, el hilo espeso de miel que cae despacio y lo va
    llenando (el tarro suena cada vez más agudo) y la tapa que se enrosca."""
    r = np.random.default_rng(21931)
    d = 2.0
    v = np.zeros(int(SR * d))
    _poner(v, _cristal(r, 1250, 0.3) + 0.4 * _golpe_sordo(r, 0.3, 180, 0.02), 0.03, 0.4)
    dd = 1.2
    tt = _t(dd)
    hilo = _filtro(r.standard_normal(len(tt)), 120, 900) * (0.7 + 0.3 * np.sin(PI2 * 1.6 * tt))      # espesa: grave y lenta
    llenado = 650 + 600 * tt / dd                                                      # el aire del tarro que se acorta
    reson = np.sin(PI2 * np.cumsum(llenado) / SR) * _filtro(r.standard_normal(len(tt)), hi=40) * 6
    _poner(v, (hilo + 0.25 * reson) * _arco(dd, 0.1, 0.2), 0.3, 0.6)
    for t0 in (1.6, 1.72, 1.84):                                                       # la tapa que se enrosca
        k = int(SR * 0.05)
        _poner(v, _filtro(r.standard_normal(k), 900, 4000) * np.exp(-np.arange(k) / (SR * 0.006)), t0, 0.35)
    return _norm(_bordes(_filtro(v, 90, 5500), 10), 0.5)


# ------------------------------------------------------------------ el corral
def _pato():
    """«Cua, cua, cua»: tres graznidos cortos y nasales de pato, roncos, y uno más largo que cae."""
    r = np.random.default_rng(21932)
    d = 1.5
    v = np.zeros(int(SR * d))
    for t0, dd, alto in ((0.03, 0.16, 1.0), (0.27, 0.15, 1.04), (0.5, 0.15, 0.98), (0.86, 0.3, 0.95)):
        _poner(v, _graznido(r, dd, 260 * alto, ((900, 1.0), (1750, 0.7), (2700, 0.25)), aspereza=0.55, cae=0.25, aire=0.15), t0, 1.0)
    return _norm(_bordes(_filtro(v, 200, 5000), 6), 0.55)


def _ganso():
    """El graznido fuerte de una oca: dos «¡onc!» metálicos y altos, de garganta larga, que se oyen en todo el corral."""
    r = np.random.default_rng(21933)
    d = 1.5
    v = np.zeros(int(SR * d))
    for t0, dd, alto in ((0.03, 0.34, 1.0), (0.55, 0.42, 1.08)):
        tt = _t(dd)
        f0 = 430 * alto * (1 + 0.12 * np.sin(np.pi * tt / dd) - 0.1 * tt / dd)
        s = _vocal(f0, ((1000, 1.0), (2100, 0.8), (3100, 0.3)), r, aire=0.12, aspereza=0.25)
        _poner(v, s * np.minimum(1.0, tt / 0.012) * np.minimum(1.0, (dd - tt) / 0.06), t0, 1.0)
    return _norm(_bordes(_sala(_filtro(v, 250, 5500), r, cola=0.5, mezcla=0.15, lo=200, hi=3000)[: len(v)], 8), 0.55)


def _pavo():
    """El gluglú del pavo: una ráfaga rápida de golpes de garganta, gorgoteando, que baja de tono y se apaga."""
    r = np.random.default_rng(21934)
    d = 1.5
    v = np.zeros(int(SR * d))
    dd = 0.95
    tt = _t(dd)
    f0 = 620 * (1 - 0.3 * tt / dd) * (1 + 0.05 * np.sin(PI2 * 19 * tt))
    s = _vocal(f0, ((850, 1.0), (1700, 0.6), (2600, 0.2)), r, aire=0.1, aspereza=0.2)
    gorgoteo = (0.5 + 0.5 * np.sin(PI2 * (18 - 4 * tt / dd) * tt)) ** 2            # glu-glu-glu
    _poner(v, s * gorgoteo * np.minimum(1.0, tt / 0.02) * np.minimum(1.0, (dd - tt) / 0.25), 0.08, 1.0)
    return _norm(_bordes(_filtro(v, 250, 5000), 6), 0.55)


def _conejo():
    """El conejo en la jaula: roe deprisa (los incisivos rascan, a golpecitos muy seguidos) y da un golpe con la pata en
    el suelo, que hace temblar la rejilla."""
    r = np.random.default_rng(21935)
    d = 1.0
    v = np.zeros(int(SR * d))
    t0 = 0.03
    while t0 < 0.6:                                                                    # roe
        _poner(v, _grano(r, 8, 1200, 4500, 1.5), t0, r.uniform(0.3, 0.6))
        t0 += r.uniform(0.06, 0.09)
    _poner(v, _golpe_sordo(r, 0.25, 90, 0.03), 0.72, 0.9)                              # la pata en el suelo
    tr = _t(0.2)
    rejilla = sum(g * np.sin(PI2 * f * tr + r.uniform(0, 6)) * np.exp(-tr / 0.04) for f, g in ((1250, 1.0), (1900, 0.6), (2700, 0.3)))
    _poner(v, rejilla, 0.73, 0.25)
    return _norm(_bordes(_filtro(v, 70, 5500), 6), 0.55)


# ------------------------------------------------------------------ lo que se aprovecha del ganado
def _cuchillo_carnicero():
    """El despiece: tres cortes del cuchillo sobre la tabla de madera, con la hoja que se desliza por la carne, y dos
    golpes secos del hacha de carnicero que parten el hueso."""
    r = np.random.default_rng(21936)
    d = 2.0
    v = np.zeros(int(SR * d))
    for t0 in (0.05, 0.33, 0.6):
        dd = 0.18
        tt = _t(dd)
        hoja = _filtro(r.standard_normal(len(tt)), 900, 4000) * np.sin(np.pi * tt / dd) * 0.5        # la hoja en la carne
        _poner(v, hoja, t0, 0.5)
        _poner(v, _madera(r, 480, 0.12, 0.6), t0 + dd, 0.5)                          # la tabla
    for t0 in (1.05, 1.55):
        golpe = _golpe_sordo(r, 0.35, 120, 0.05) + _madera(r, 300, 0.35, 1.0)
        k = int(SR * 0.03)
        golpe[:k] += _filtro(r.standard_normal(k), 500, 3500) * np.exp(-np.arange(k) / (SR * 0.004))   # el hueso que se parte
        _poner(v, golpe, t0, 1.0)
    return _norm(_bordes(_sala(_filtro(v, 70, 5500), r, cola=0.4, mezcla=0.15)[: len(v)], 8), 0.6)


def _empacadora_heno():
    """La siega y el empacado del heno: el tractor diésel que tira, la barra de corte que traquetea deprisa, la paja que
    entra y el pistón de la empacadora que prensa a golpes, con el clac del atador al cerrar la paca."""
    r = np.random.default_rng(21937)
    d = 3.5
    t = _t(d)
    n = len(t)
    motor = _motor_taller(d, r, rpm=1150, irregular=0.2)
    motor = motor / (np.max(np.abs(motor)) or 1.0)
    barra = _filtro(r.standard_normal(n), 900, 3500) * (0.5 + 0.5 * np.abs(np.sin(PI2 * 8.5 * t))) ** 3       # la barra de corte
    barra *= np.clip((1.9 - t) / 0.3, 0, 1)
    paja = _hojas(r, d, 0.5) * np.clip((t - 0.4) / 0.4, 0, 1)
    v = 0.7 * motor + 0.18 * barra + 0.3 * paja / (np.max(np.abs(paja)) or 1.0)
    for t0 in np.arange(0.5, d - 0.3, 0.62):                                           # el pistón que prensa
        _poner(v, _golpe_sordo(r, 0.25, 70, 0.04), t0, 0.6)
        _poner(v, _madera(r, 700, 0.08, 0.3), t0 + 0.02, 0.2)
    k = int(SR * 0.1)                                                                  # el atador
    tk = np.arange(k) / SR
    _poner(v, sum(g * np.sin(PI2 * f * tk) * np.exp(-tk / 0.025) for f, g in ((900, 1.0), (1500, 0.5))), 2.9, 0.35)
    return _norm(_bordes(_filtro(v, 40, 5500), 30), 0.6)


def _digestor_biogas():
    """El digestor de biogás: el burbujeo grave del estiércol que fermenta dentro del depósito, el siseo del gas por la
    tubería y la bomba que mueve el lodo a su ritmo."""
    r = np.random.default_rng(21938)
    d = 3.0
    t = _t(d)
    n = len(t)
    v = np.zeros(n)
    t0 = 0.05
    while t0 < d - 0.3:                                                                # burbujas gordas que suben y revientan
        dd = r.uniform(0.12, 0.25)
        tt = _t(dd)
        f = r.uniform(70, 160) * (1 + 0.8 * tt / dd)
        burbuja = np.sin(PI2 * np.cumsum(f) / SR) * np.exp(-tt / (dd / 3)) * np.minimum(1.0, tt / 0.01)
        _poner(v, burbuja + 0.3 * _filtro(r.standard_normal(len(tt)), 150, 900) * np.exp(-tt / 0.03), t0, r.uniform(0.5, 1.0))
        t0 += r.uniform(0.15, 0.45)
    siseo = _filtro(r.standard_normal(n), 1500, 4500) * 0.12                           # el gas por la tubería
    bomba = sum(g * np.sin(PI2 * f * t) for f, g in ((50, 1.0), (100, 0.6), (150, 0.3)))
    bomba *= 0.6 + 0.4 * np.abs(np.sin(PI2 * 1.1 * t))                                 # el pistón de la bomba
    v = v / (np.max(np.abs(v)) or 1.0) + siseo + 0.3 * bomba
    return _norm(_bordes(_filtro(v, 40, 5500) * _arco(d, 0.2, 0.3), 20), 0.55)


def _curtir_piel():
    """El curtido: el rascador de hoja roma que se pasa por la piel tendida en el banco, en tres pasadas largas que pegan y
    sueltan, y el banco de madera que cruje con el peso."""
    r = np.random.default_rng(21939)
    d = 2.5
    v = np.zeros(int(SR * d))
    for t0 in (0.05, 0.85, 1.65):
        dd = 0.62
        tt = _t(dd)
        rasca = _filtro(r.standard_normal(len(tt)), 300, 2600) * np.sin(np.pi * tt / dd)
        rasca *= 0.5 + 0.5 * np.abs(np.sin(PI2 * r.uniform(14, 20) * tt))              # el cuero que pega y suelta
        _poner(v, rasca, t0, 0.7)
        _poner(v, _crujido_madera(r, 0.2, 500, 350, 40), t0 + 0.05, 0.25)             # el banco
    return _norm(_bordes(_filtro(v, 120, 5000), 10), 0.55)


def _compost_horca():
    """El compost: la horca que se clava en la paja y el estiércol húmedo, el montón que se levanta crujiendo y cae
    blando sobre la pila, dos veces."""
    r = np.random.default_rng(21940)
    d = 2.0
    v = np.zeros(int(SR * d))
    for t0 in (0.05, 1.0):
        _poner(v, _hojas(r, 0.25, 1.0) * _decae(0.25, 0.08), t0, 0.6)                 # se clava en la paja
        tt = _t(0.2)
        _poner(v, _filtro(r.standard_normal(len(tt)), 120, 700) * np.exp(-tt / 0.05), t0 + 0.03, 0.5)      # húmedo
        _poner(v, _hojas(r, 0.35, 0.7) * np.sin(np.pi * _t(0.35) / 0.35), t0 + 0.3, 0.4)                    # se levanta
        _poner(v, _golpe_sordo(r, 0.3, 80, 0.05) + 0.6 * _hojas(r, 0.3, 0.6) * _decae(0.3, 0.06), t0 + 0.7, 0.6)     # cae blando
    return _norm(_bordes(_filtro(v, 60, 5500), 8), 0.55)


def _molino_pienso():
    """El molino del pienso: el motor eléctrico que arranca, el grano que cae por la tolva y los martillos que lo
    muelen con un rugido de harina, y el motor que se para."""
    r = np.random.default_rng(21941)
    d = 3.0
    t = _t(d)
    n = len(t)
    marcha = np.minimum(1.0, t / 0.4) * np.clip((d - 0.05 - t) / 0.5, 0, 1)
    rps = 24 + 26 * marcha                                                             # vueltas por segundo del rotor
    fase = np.cumsum(rps) / SR
    motor = sum(g * np.sin(PI2 * k * fase) for k, g in ((2, 0.6), (4, 0.4), (6, 0.25), (12, 0.12)))
    carga = np.clip((t - 0.45) / 0.2, 0, 1) * np.clip((2.4 - t) / 0.3, 0, 1)
    molienda = _granulado(r, d, 2500 * carga, 400, 3200, 2.5, 0.7)
    rugido = _filtro(r.standard_normal(n), 100, 900) * carga
    tolva = _granulado(r, d, 700 * np.clip((t - 0.3) / 0.1, 0, 1) * np.clip((2.3 - t) / 0.2, 0, 1), 1500, 4500, 2.0, 0.5)
    v = 0.5 * motor * marcha + 0.4 * molienda / (np.max(np.abs(molienda)) or 1.0) + 0.45 * rugido / (np.max(np.abs(rugido)) or 1.0)
    v += 0.15 * tolva / (np.max(np.abs(tolva)) or 1.0)
    return _norm(_bordes(_sala(_filtro(v, 50, 5500), r, cola=0.5, mezcla=0.15)[: n], 20), 0.55)


def _hilar_rueca():
    """La rueca: el pedal de madera que golpea a su ritmo, la rueda grande que gira con un siseo que va y viene, el eje que
    cruje un poco en cada vuelta y la lana que se retuerce en el huso."""
    r = np.random.default_rng(21942)
    d = 3.0
    t = _t(d)
    n = len(t)
    vuelta = 1.25                                                                      # vueltas por segundo de la rueda
    giro = 0.6 + 0.4 * np.sin(PI2 * vuelta * t) ** 2
    rueda = _filtro(r.standard_normal(n), 300, 1500) * giro * 0.4
    huso = _filtro(r.standard_normal(n), 1200, 3500) * (0.5 + 0.5 * np.sin(PI2 * 9 * t) ** 2) * 0.12      # la lana que se tuerce
    v = rueda + huso
    for t0 in np.arange(0.1, d - 0.2, 1.0 / vuelta):
        _poner(v, _madera(r, 240, 0.15, 0.7), t0, 0.5)                                # el pedal
        _poner(v, _crujido_madera(r, 0.12, 800, 600, 50), t0 + 0.4, 0.15)             # el eje
    return _norm(_bordes(_filtro(v, 80, 5000) * _arco(d, 0.3, 0.3), 20), 0.5)


# ------------------------------------------------------------------ el robo, la cooperativa y la cosechadora
def _sifonar_gasoil():
    """El gasóleo sifonado: alguien chupa por la goma (el aire que sale de golpe), escupe, y el gasóleo cae a borbotones
    en un bidón de plástico que suena hueco y se va llenando."""
    r = np.random.default_rng(21943)
    d = 2.0
    v = np.zeros(int(SR * d))
    for t0, dd in ((0.05, 0.25), (0.38, 0.22)):                                        # chupar por la goma
        tt = _t(dd)
        _poner(v, _filtro(r.standard_normal(len(tt)), 300, 2000) * np.sin(np.pi * tt / dd) ** 2, t0, 0.5)
    _poner(v, _filtro(r.standard_normal(int(SR * 0.06)), 400, 2500) * _decae(0.06, 0.015), 0.68, 0.5)    # escupe
    dd = 1.15
    tt = _t(dd)
    chorro = _chorro(r, dd, 200, 1800)
    borbotones = 0.55 + 0.45 * np.abs(np.sin(PI2 * 3.2 * tt))
    hueco = 170 + 120 * tt / dd                                                        # el bidón que se llena
    reson = np.sin(PI2 * np.cumsum(hueco) / SR) * _filtro(r.standard_normal(len(tt)), hi=30) * 8
    _poner(v, (chorro / (np.max(np.abs(chorro)) or 1.0) * borbotones + 0.35 * reson) * _arco(dd, 0.05, 0.15), 0.8, 0.7)
    return _norm(_bordes(_filtro(v, 70, 5500), 8), 0.55)


def _aviso_emergencia_campo():
    """La campana de la cooperativa que toca a rebato: golpes seguidos y apremiantes del badajo, oídos desde el campo,
    con el pueblo que los devuelve."""
    r = np.random.default_rng(21944)
    d = 2.0
    v = np.zeros(int(SR * d))
    for i, t0 in enumerate((0.02, 0.3, 0.58, 0.86, 1.14)):
        _poner(v, _campana(470, 0.9, 0.5), t0, 1.0 if i % 2 == 0 else 0.85)
    return _norm(_bordes(_lejos(v, r, 220, 1.2)[: len(v)], 30), 0.5)


def _motor_cosechadora():
    """La cosechadora en marcha (en bucle): el diésel grande de seis cilindros, el rotor de la trilla que gira con su
    zumbido, la barra de corte que traquetea y la paja que sale por detrás."""
    r = np.random.default_rng(21945)
    d = 3.0
    t = _t(d + 0.06)
    n = len(t)
    motor = _motor_taller(d + 0.06, r, rpm=1500, irregular=0.1)
    motor = _filtro(motor, 30, 1800)
    motor /= np.max(np.abs(motor)) or 1.0
    rotor = sum(g * np.sin(PI2 * f * t + r.uniform(0, 6)) for f, g in ((60, 0.5), (120, 0.35), (240, 0.15)))
    rotor *= 0.85 + 0.15 * np.sin(PI2 * 1.0 * t)                                       # una vuelta por segundo del molinete
    barra = _filtro(r.standard_normal(n), 800, 3000) * (0.5 + 0.5 * np.abs(np.sin(PI2 * 9.0 * t))) ** 3
    paja = _hojas(r, d + 0.06, 0.4)
    v = 0.8 * motor + 0.35 * rotor + 0.12 * barra / (np.max(np.abs(barra)) or 1.0) + 0.15 * paja / (np.max(np.abs(paja)) or 1.0)
    return _norm(_bucle(_filtro(v, 30, 5000), 60), 0.6)


def _sonidos_granja():
    return {"helada_campo": _helada_campo(), "granizo_campo": _granizo_campo(), "corcho_descorche": _corcho_descorche(),
            "sal_rastrillo": _sal_rastrillo(), "marisqueo_rastro": _marisqueo_rastro(), "abejas_colmena": _abejas_colmena(),
            "ahumador_colmena": _ahumador_colmena(), "envasar_miel": _envasar_miel(), "pato": _pato(), "ganso": _ganso(),
            "pavo": _pavo(), "conejo": _conejo(), "cuchillo_carnicero": _cuchillo_carnicero(), "empacadora_heno": _empacadora_heno(),
            "digestor_biogas": _digestor_biogas(), "curtir_piel": _curtir_piel(), "compost_horca": _compost_horca(),
            "molino_pienso": _molino_pienso(), "hilar_rueca": _hilar_rueca(), "sifonar_gasoil": _sifonar_gasoil(),
            "aviso_emergencia_campo": _aviso_emergencia_campo(), "motor_cosechadora": _motor_cosechadora()}
