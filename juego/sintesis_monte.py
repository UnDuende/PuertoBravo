"""Los sonidos del campo, la caza, la pesca y los bajos fondos de la 1.8.9: el árbol que cae tras la motosierra, la sierra
de cinta de la serrería y la desbrozadora (bosque.py); el pienso y los peces del estanque y la red de la cosecha
(acuicultura.py); el ahumadero y la cerradora de latas (conservera.py); el público del ring clandestino (ring_calle.py);
la mochila pulverizadora, el abono y la poda de los frutales (sanidad_cultivos.py y huerto.py); la prensa y el molino de
piedra del obrador (agroindustria.py); el jabalí, el lobo, el oso, la embestida, la batida con su rehala y la caracola
de la montería (caza_mayor.py, rastreo_caza.py y las presas de ocio.json), y el pastor eléctrico de la ganadería.

Pensados para oírse con auriculares: sin agudos que piten (casi todo cae por debajo de los 7000 Hz), con su sala o su
distancia, y normalizados por debajo de los demás golpes del juego.
Cada uno con su propio generador de azar (semillas 21901 a 21919), para no mover el ruido de los demás sonidos."""
import numpy as np

from .sintesis_base import PI2, SR, _bordes, _bucle, _decae, _filtro, _gentio, _norm, _poner, _t


# ------------------------------------------------------------------ ayudantes
def _dos_tiempos(r, d, rpm, carga=None):
    """Un motor pequeño de dos tiempos (motosierra, desbrozadora): una explosión por vuelta, con su escape que zumba y el
    silenciador que lo redondea. rpm es un valor o una curva (un valor por muestra)."""
    n = int(SR * d)
    rpm = np.broadcast_to(np.asarray(rpm, dtype=float), (n,))
    f = rpm / 60.0 * (1 + 0.004 * _filtro(r.standard_normal(n), hi=30) * 40)      # no gira perfecto
    fase = np.cumsum(f) / SR
    pulso = np.exp(-(fase % 1.0) / 0.12) - 0.3                                     # cada explosión, un golpe que se apaga
    escape = _filtro(pulso, 60, 3200) + 0.25 * _filtro(r.standard_normal(n), 300, 2500) * (0.5 + 0.5 * np.exp(-(fase % 1.0) / 0.2))
    silenciador = _filtro(escape, 500, 1400, 2)
    return escape * 0.6 + silenciador * 0.8


def _crujido_madera(r, d, f0=900.0, f1=500.0, densidad=60.0):
    """Madera que se queja: rozamientos de pegar y soltar (stick-slip) cada vez más seguidos, con la fibra que resuena."""
    n = int(SR * d)
    v = np.zeros(n)
    t0 = 0.0
    while t0 < d - 0.02:
        k = t0 / d
        m = int(SR * 0.006)
        golpe = _filtro(r.standard_normal(m), 300, 3000) * np.exp(-np.arange(m) / (SR * 0.0015))
        _poner(v, golpe, t0, 0.4 + 0.6 * k)
        t0 += 1.0 / (densidad * (0.4 + 1.2 * k)) * r.uniform(0.6, 1.4)
    tono = f0 + (f1 - f0) * _t(d) / d
    resuena = np.sin(PI2 * np.cumsum(tono) / SR)
    return _filtro(v, 200, 4000) + 0.15 * _filtro(v * resuena, 300, 2500)


def _gota(r, f0=None, dur=0.06):
    """Una gota en el agua: el plic con su tono que sube (la burbuja que se cierra)."""
    f0 = f0 or r.uniform(700, 1800)
    t = _t(dur)
    return np.sin(PI2 * np.cumsum(f0 * (1 + 1.2 * t / dur)) / SR) * np.exp(-t / (dur / 4)) * np.minimum(1.0, t / 0.002)


def _chapoteo(r, d=0.35, fuerza=1.0):
    """Un chapoteo en la superficie: el golpe de agua, la espuma y unas burbujas."""
    t = _t(d)
    golpe = _filtro(r.standard_normal(len(t)), 250, 4500) * np.exp(-t / (0.05 + 0.04 * fuerza))
    espuma = _filtro(r.standard_normal(len(t)), 1200, 6000) * np.exp(-t / 0.12) * 0.35
    v = golpe + espuma
    for _ in range(int(3 + 5 * fuerza)):
        _poner(v, _gota(r, r.uniform(500, 1400), 0.05), r.uniform(0.02, d - 0.06), r.uniform(0.15, 0.4))
    return v


def _vocal(f0, formantes, r, aire=0.1, aspereza=0.0):
    """La voz de un animal: pulsos de garganta por sus formantes, con aire; con aspereza, la garganta tiembla (gruñido)."""
    n = len(f0)
    fase = np.cumsum(f0) / SR
    pulso = 2 * (fase % 1.0) - 1
    if aspereza:
        pulso = pulso * (1 + aspereza * np.sign(np.sin(PI2 * np.cumsum(f0 * 0.5) / SR)))      # medio tono por debajo: ronquera
        pulso += aspereza * 0.6 * _filtro(r.standard_normal(n), 80, 1500)
    voz = sum(g * _filtro(pulso, fo * 0.78, fo * 1.28, 4) for fo, g in formantes)
    return voz + aire * _filtro(r.standard_normal(n), 400, 4000)


def _sala(x, r, cola=0.5, mezcla=0.4, lo=150, hi=3500):
    """Una sala pequeña: la respuesta de ruido que se apaga deprisa, de un sótano o un local cerrado."""
    n = int(SR * cola)
    ir = _filtro(r.standard_normal(n), lo, hi) * np.exp(-_t(cola) / (cola / 5.0))
    ir[: int(SR * 0.006)] = 0.0
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]
    y /= np.max(np.abs(y)) or 1.0
    return x / (np.max(np.abs(x)) or 1.0) + mezcla * y


def _lejos(x, r, metros=200.0, cola=1.6):
    """Oído de lejos en el monte: se apaga lo agudo con la distancia y el valle devuelve una cola larga."""
    hi = max(900.0, 5000.0 - 12.0 * metros)
    seco = _filtro(x, 80, hi)
    return _sala(seco, r, cola=cola, mezcla=0.6, lo=120, hi=hi)


def _hojas(r, d, fuerza=1.0):
    """Hojas y ramas pequeñas que se rozan: ruido a ráfagas, seco."""
    n = int(SR * d)
    ondas = np.abs(_filtro(r.standard_normal(n), hi=14)) * 18
    return _filtro(r.standard_normal(n), 900, 6500) * np.clip(ondas, 0, 1.5) * fuerza


def _golpe_sordo(r, d=0.5, f=60.0, tau=0.12):
    """Un golpe grave contra el suelo: el cuerpo que cae, con su tierra."""
    t = _t(d)
    cuerpo = np.sin(PI2 * np.cumsum(f * (1 - 0.35 * t / d)) / SR) * np.exp(-t / tau)
    tierra = _filtro(r.standard_normal(len(t)), 80, 1200) * np.exp(-t / (tau * 0.6))
    return cuerpo + 0.7 * tierra


# ------------------------------------------------------------------ el bosque y la serrería
def _arbol_cae():
    """La motosierra que termina el corte y se queda al ralentí; el tronco cruje, la fibra salta, la copa barre el aire
    con sus ramas y el árbol golpea el suelo; después, unas ramitas que se asientan."""
    r = np.random.default_rng(21901)
    d = 3.4
    v = np.zeros(int(SR * d))
    dm = 1.5
    tm = _t(dm)
    rpm = np.where(tm < 0.95, 9800 - 600 * np.sin(PI2 * 2.2 * tm) ** 2, 9800 - 7000 * np.minimum(1.0, (tm - 0.95) / 0.35))
    sierra = _dos_tiempos(r, dm, rpm)
    cadena = _filtro(r.standard_normal(len(tm)), 1200, 5000) * (tm < 0.95) * (0.6 + 0.4 * np.sin(PI2 * 2.2 * tm) ** 2)
    _poner(v, (sierra + 0.45 * cadena) * np.minimum(1.0, tm / 0.05) * np.minimum(1.0, (dm - tm) / 0.3), 0.0, 0.55)
    _poner(v, _crujido_madera(r, 0.9, 700, 380, 45), 0.95, 0.7)                     # cruje la bisagra del corte
    m = int(SR * 0.18)
    chasquido = _filtro(r.standard_normal(m), 250, 4500) * np.exp(-np.arange(m) / (SR * 0.03))
    _poner(v, chasquido, 1.85, 1.0)                                                   # salta la fibra
    tc = _t(0.75)
    barrido = _hojas(r, 0.75, 1.0) * (tc / 0.75) ** 1.5                             # la copa cae: ramas y hojas contra el aire
    barrido += 0.6 * _filtro(r.standard_normal(len(tc)), 200, 1200) * (tc / 0.75) ** 2
    _poner(v, barrido, 1.95, 0.6)
    _poner(v, _golpe_sordo(r, 0.9, 48, 0.2), 2.68, 1.4)                             # el tronco contra el suelo
    _poner(v, _hojas(r, 0.6, 1.0) * _decae(0.6, 0.18), 2.7, 0.7)                   # la copa que se aplasta
    for _ in range(6):                                                                # ramitas que se asientan
        k = int(SR * 0.03)
        _poner(v, _filtro(r.standard_normal(k), 600, 4000) * np.exp(-np.arange(k) / (SR * 0.006)), r.uniform(2.95, 3.3), r.uniform(0.1, 0.25))
    return _norm(_bordes(_filtro(v, 40, 7000), 8), 0.75)


def _sierra_cinta():
    """La sierra de cinta de la serrería: el motor eléctrico que zumba, la cinta que silba al correr y el tronco que entra,
    con el serrín que escupen los dientes; al final el corte se suelta y la cinta vuelve a correr libre."""
    r = np.random.default_rng(21902)
    d = 3.0
    t = _t(d)
    corte = np.clip((t - 0.45) / 0.15, 0, 1) * np.clip((2.55 - t) / 0.12, 0, 1)
    f = 50.0 * (1 - 0.035 * corte)                                                    # el motor cede un poco al cortar
    fase = np.cumsum(f) / SR
    motor = sum(g * np.sin(PI2 * fase * k) for k, g in ((2, 1.0), (4, 0.4), (6, 0.25), (12, 0.12)))
    cinta = _filtro(r.standard_normal(len(t)), 1800, 4500) * 0.18
    dientes = 0.5 + 0.5 * np.sin(PI2 * np.cumsum(140 * (1 - 0.05 * corte)) / SR)     # cada diente que muerde la madera
    serrin = _filtro(r.standard_normal(len(t)), 700, 5500) * dientes ** 2 * corte
    madera = _filtro(r.standard_normal(len(t)), 250, 1200) * corte * (0.7 + 0.3 * np.sin(PI2 * 3.1 * t))
    v = 0.5 * _filtro(motor, 60, 1500) + cinta + 0.8 * serrin + 0.5 * madera
    env = np.minimum(1.0, t / 0.3) * np.minimum(1.0, (d - t) / 0.25)
    return _norm(_bordes(_filtro(v * env, 50, 6500), 8), 0.6)


def _desbrozadora():
    """La desbrozadora entre la maleza seca: el motor pequeño muy revolucionado, el hilo de nailon que zumba al girar y
    golpea los tallos, con acelerones y la maleza que salta."""
    r = np.random.default_rng(21903)
    d = 3.0
    t = _t(d)
    gas = 0.5 + 0.5 * np.clip(np.sin(PI2 * 0.55 * t - 0.6) * 1.6, -1, 1)            # acelera y suelta
    rpm = 6500 + 2500 * gas
    motor = _dos_tiempos(r, d, rpm)
    giro = np.cumsum(rpm / 60.0 * 1.4) / SR
    hilo = _filtro(r.standard_normal(len(t)), 900, 4200) * (0.6 + 0.4 * np.sin(PI2 * giro)) * (0.3 + 0.7 * gas)
    v = 0.6 * motor + 0.35 * hilo
    for _ in range(140):                                                              # los tallos secos que salta el hilo
        t0 = r.uniform(0.2, d - 0.05)
        k = int(SR * r.uniform(0.004, 0.012))
        g = 0.15 + 0.35 * gas[int(t0 * SR)]
        _poner(v, _filtro(r.standard_normal(k), 1500, 6000) * np.exp(-np.arange(k) / (SR * 0.002)), t0, g)
    env = np.minimum(1.0, t / 0.2) * np.minimum(1.0, (d - t) / 0.3)
    return _norm(_bordes(_filtro(v * env, 60, 6500), 8), 0.6)


# ------------------------------------------------------------------ el estanque y la conservera
def _estanque_peces():
    """El pienso que cae al agua como una lluvia fina, y los peces que suben a por él: bocas y coletazos en la superficie."""
    r = np.random.default_rng(21904)
    d = 2.0
    v = np.zeros(int(SR * d))
    for _ in range(70):                                                               # los granos de pienso
        _poner(v, _gota(r, r.uniform(1400, 2600), 0.025), r.uniform(0.0, 0.55) ** 1.3, r.uniform(0.05, 0.16))
    for _ in range(9):                                                                # los peces que suben
        _poner(v, _chapoteo(r, 0.3, r.uniform(0.4, 1.0)), r.uniform(0.35, 1.65), r.uniform(0.35, 0.7))
    for _ in range(14):                                                               # las bocas que sorben
        k = int(SR * 0.04)
        tt = np.arange(k) / SR
        boca = np.sin(PI2 * np.cumsum(np.full(k, r.uniform(300, 600)) * (1 + 2 * tt / 0.04)) / SR) * np.sin(np.pi * tt / 0.04)
        _poner(v, boca, r.uniform(0.4, 1.9), r.uniform(0.1, 0.25))
    return _norm(_bordes(_filtro(v, 120, 6500), 8), 0.55)


def _red_cosecha():
    """La red llena de peces que sale del agua: el tirón que levanta el agua, los chorros que caen por las mallas y los
    peces que coletean unos contra otros."""
    r = np.random.default_rng(21905)
    d = 2.2
    v = np.zeros(int(SR * d))
    tl = _t(0.6)
    levanta = _filtro(r.standard_normal(len(tl)), 300, 3000) * np.sin(np.pi * tl / 0.6) ** 2
    _poner(v, levanta, 0.0, 0.8)
    tc = _t(1.8)
    chorro = _filtro(r.standard_normal(len(tc)), 900, 5500) * np.exp(-tc / 0.7)          # el agua que cae por la red
    _poner(v, chorro, 0.35, 0.5)
    for _ in range(80):                                                                    # goteras de las mallas
        t0 = 0.4 + r.exponential(0.45)
        if t0 < d - 0.06:
            _poner(v, _gota(r, r.uniform(600, 1500), 0.05), t0, r.uniform(0.06, 0.18))
    for _ in range(16):                                                                    # coletazos: carne mojada contra carne
        t0 = r.uniform(0.5, d - 0.15)
        k = int(SR * 0.06)
        tt = np.arange(k) / SR
        golpe = (_filtro(r.standard_normal(k), 300, 2500) + 0.6 * np.sin(PI2 * r.uniform(90, 160) * tt)) * np.exp(-tt / 0.012)
        _poner(v, golpe, t0, r.uniform(0.25, 0.55))
    return _norm(_bordes(_filtro(v, 80, 6500), 8), 0.55)


def _ahumadero():
    """El ahumadero: la leña de roble que arde despacio con su rumor grave, los chasquidos de las brasas, algún nudo que
    revienta y el humo que sale silbando bajito por la rejilla."""
    r = np.random.default_rng(21906)
    d = 3.0
    t = _t(d)
    rumor = _filtro(r.standard_normal(len(t)), 60, 500) * (0.7 + 0.3 * np.abs(_filtro(r.standard_normal(len(t)), hi=3)) * 10)
    humo = _filtro(r.standard_normal(len(t)), 1500, 4500) * 0.06 * (0.7 + 0.3 * np.sin(PI2 * 0.4 * t))
    v = 0.5 * rumor + humo
    for _ in range(90):                                                               # las brasas que chascan
        k = int(SR * r.uniform(0.002, 0.008))
        _poner(v, _filtro(r.standard_normal(k), 1000, 6000) * np.exp(-np.arange(k) / (SR * 0.0015)), r.uniform(0, d - 0.01), r.uniform(0.1, 0.5))
    for t0 in r.uniform(0.3, d - 0.2, 3):                                             # un nudo que revienta
        k = int(SR * 0.05)
        _poner(v, _filtro(r.standard_normal(k), 400, 5000) * np.exp(-np.arange(k) / (SR * 0.008)), t0, 0.8)
    return _norm(_bordes(_filtro(v, 40, 6500), 30), 0.5)


def _lata_cierre():
    """La cerradora de latas: la tapa que se asienta, el plato que gira y las ruedas que enrollan el borde contra el metal,
    y el golpe seco al soltar la lata cerrada sobre la cinta."""
    r = np.random.default_rng(21907)
    d = 2.0
    v = np.zeros(int(SR * d))
    k = int(SR * 0.08)
    tapa = _filtro(r.standard_normal(k), 1200, 6000) * np.exp(-np.arange(k) / (SR * 0.006))
    tapa += 0.6 * np.sin(PI2 * 2300 * np.arange(k) / SR) * np.exp(-np.arange(k) / (SR * 0.02))
    _poner(v, tapa, 0.05, 0.7)
    dg = 1.1
    tg = _t(dg)
    giro = np.cumsum(14 + 10 * np.minimum(1.0, tg / 0.25)) / SR
    plato = _filtro(r.standard_normal(len(tg)), 200, 1500) * (0.6 + 0.4 * np.sin(PI2 * giro)) * 0.5
    roce = _filtro(r.standard_normal(len(tg)), 1500, 4500) * np.clip((tg - 0.3) / 0.1, 0, 1) * np.clip((0.95 - tg) / 0.1, 0, 1)
    chapa = sum(g * np.sin(PI2 * f * tg + r.uniform(0, 6)) for f, g in ((1180, 0.25), (2650, 0.15))) * np.clip((tg - 0.3) / 0.1, 0, 1) * np.clip((0.95 - tg) / 0.1, 0, 1)
    env = np.minimum(1.0, tg / 0.08) * np.minimum(1.0, (dg - tg) / 0.12)
    _poner(v, (plato + 0.45 * roce + 0.25 * chapa * (0.6 + 0.4 * np.sin(PI2 * giro * 2))) * env, 0.2, 0.9)
    k = int(SR * 0.12)
    suelta = _filtro(r.standard_normal(k), 300, 3500) * np.exp(-np.arange(k) / (SR * 0.015))
    suelta += 0.5 * np.sin(PI2 * 900 * np.arange(k) / SR) * np.exp(-np.arange(k) / (SR * 0.03))
    _poner(v, suelta, 1.4, 1.0)
    tr_ = _t(0.35)
    _poner(v, _filtro(r.standard_normal(len(tr_)), 400, 2500) * np.exp(-tr_ / 0.12) * 0.3, 1.5, 1.0)    # se va por la cinta
    return _norm(_bordes(_filtro(v, 80, 7000), 6), 0.55)


# ------------------------------------------------------------------ el ring clandestino
def _ring_clandestino():
    """El público de un ring clandestino en un sótano pequeño, de fondo: veinte o treinta personas que gritan y jalean a
    golpes, voces sueltas que se oyen más, algún pisotón, todo bajo un techo bajo de hormigón. Sin cortes al repetirse."""
    r = np.random.default_rng(21908)
    d = 7.4
    t = _t(d)
    gente = _gentio(r, d, n=26, f_lo=110, f_hi=300, brillo=0.9)
    oleaje = 0.55 + 0.45 * np.clip(np.sin(PI2 * t / d * 3 + 0.5) + 0.4 * np.sin(PI2 * t / d * 5 + 1.7), -1, 1)    # jalean a golpes
    v = gente * oleaje
    for _ in range(14):                                                               # un grito que sobresale
        dd = r.uniform(0.25, 0.55)
        tt = _t(dd)
        f0 = r.uniform(170, 320) * (1 + 0.25 * np.sin(np.pi * tt / dd))
        grito = _vocal(f0, ((700, 1.0), (1200, 0.7), (2500, 0.3)), r, aire=0.2) * np.sin(np.pi * tt / dd) ** 1.5
        _poner(v, grito, r.uniform(0.1, d - 0.7), r.uniform(0.25, 0.5) * np.max(np.abs(gente)))
    for _ in range(20):                                                               # pisotones en el suelo
        k = int(SR * 0.08)
        _poner(v, _filtro(r.standard_normal(k), 50, 400) * np.exp(-np.arange(k) / (SR * 0.02)), r.uniform(0, d - 0.1), 0.25 * np.max(np.abs(gente)))
    v = _sala(_filtro(v, 120, 3200), r, cola=0.45, mezcla=0.55, lo=150, hi=2600)
    return _norm(_bucle(v, 400), 0.4)


# ------------------------------------------------------------------ la parcela y los frutales
def _cultivo_fumigar():
    """La mochila pulverizadora: dos golpes de palanca que dan presión, con el bombín que sorbe y el líquido que se mueve
    dentro, y la boquilla que sisea en abanico sobre las hojas."""
    r = np.random.default_rng(21909)
    d = 2.2
    v = np.zeros(int(SR * d))
    for t0 in (0.0, 0.45):
        db = 0.36
        tb = _t(db)
        chirrido = np.sin(PI2 * np.cumsum(260 + 120 * tb / db) / SR) * np.sin(np.pi * tb / db) * 0.25
        bombin = _filtro(r.standard_normal(len(tb)), 150, 900) * np.sin(np.pi * tb / db) ** 2
        k = int(SR * 0.06)
        golpe = _filtro(r.standard_normal(k), 100, 1500) * np.exp(-np.arange(k) / (SR * 0.012))
        _poner(v, chirrido + bombin, t0, 0.6)
        _poner(v, golpe, t0 + db - 0.05, 0.6)
        for _ in range(5):                                                            # el líquido que se mueve en el depósito
            _poner(v, _gota(r, r.uniform(250, 600), 0.08), t0 + r.uniform(0.05, 0.35), 0.15)
    ts = _t(1.25)
    siseo = _filtro(r.standard_normal(len(ts)), 1800, 6500) * (1.0 - 0.25 * ts / 1.25) * np.minimum(1.0, ts / 0.04) * np.minimum(1.0, (1.25 - ts) / 0.08)
    _poner(v, siseo, 0.9, 0.45)
    return _norm(_bordes(_filtro(v, 80, 7000), 6), 0.5)


def _cultivo_abonar():
    """El abono: el saco que se vuelca y el grano que cae a chorro sobre la tierra, y dos paladas que lo reparten."""
    r = np.random.default_rng(21910)
    d = 2.2
    v = np.zeros(int(SR * d))
    tv = _t(0.9)
    chorro = _filtro(r.standard_normal(len(tv)), 900, 5500) * np.sin(np.pi * np.minimum(1.0, tv / 0.9)) ** 0.7
    for _ in range(260):                                                              # los granos que rebotan
        k = int(SR * 0.004)
        _poner(chorro, _filtro(r.standard_normal(k), 1500, 6000) * np.exp(-np.arange(k) / (SR * 0.001)), r.uniform(0.05, 0.85), r.uniform(0.2, 0.6))
    k = int(SR * 0.25)
    arpillera = _filtro(r.standard_normal(k), 400, 2500) * np.sin(np.pi * np.arange(k) / k) ** 2
    _poner(v, arpillera, 0.0, 0.4)
    _poner(v, chorro, 0.12, 0.6)
    for t0 in (1.15, 1.7):
        k = int(SR * 0.2)
        rasca = _filtro(r.standard_normal(k), 500, 3500) * np.sin(np.pi * np.arange(k) / k)              # la pala entra
        _poner(v, rasca, t0, 0.5)
        _poner(v, _golpe_sordo(r, 0.25, 110, 0.04), t0 + 0.27, 0.5)                                    # y suelta la palada
        k = int(SR * 0.15)
        _poner(v, _filtro(r.standard_normal(k), 700, 4000) * np.exp(-np.arange(k) / (SR * 0.04)), t0 + 0.28, 0.35)
    return _norm(_bordes(_filtro(v, 70, 6500), 6), 0.5)


def _frutal_poda():
    """La tijera de podar: tres cortes con su chasquido de muelle y la rama que cruje al ceder; la última rama cae entre
    las hojas y da en el suelo."""
    r = np.random.default_rng(21911)
    d = 2.2
    v = np.zeros(int(SR * d))
    for t0, g in ((0.05, 0.8), (0.55, 0.9), (1.0, 1.0)):
        k = int(SR * 0.03)
        clic = np.sin(PI2 * 2100 * np.arange(k) / SR) * np.exp(-np.arange(k) / (SR * 0.004)) + _filtro(r.standard_normal(k), 1500, 6000) * np.exp(-np.arange(k) / (SR * 0.003))
        k2 = int(SR * 0.07)
        rama = _filtro(r.standard_normal(k2), 500, 3500) * np.exp(-np.arange(k2) / (SR * 0.012))
        rama += 0.4 * np.sin(PI2 * r.uniform(700, 1100) * np.arange(k2) / SR) * np.exp(-np.arange(k2) / (SR * 0.01))
        _poner(v, rama, t0, g)
        _poner(v, clic, t0 + 0.04, 0.5 * g)
    tc = _t(0.55)
    _poner(v, _hojas(r, 0.55, 0.8) * np.sin(np.pi * tc / 0.55), 1.12, 0.5)          # cae entre las hojas
    _poner(v, _golpe_sordo(r, 0.3, 140, 0.03), 1.65, 0.5)
    _poner(v, _hojas(r, 0.3, 0.6) * _decae(0.3, 0.08), 1.66, 0.4)
    return _norm(_bordes(_filtro(v, 100, 7000), 6), 0.55)


def _obrador_prensa():
    """La prensa y el molino de piedra del obrador: la muela que rueda despacio sobre la piedra, triturando, y el husillo
    de madera de la prensa que cruje al apretar, con el caldo que empieza a escurrir."""
    r = np.random.default_rng(21912)
    d = 3.0
    t = _t(d)
    vuelta = 0.55 + 0.45 * np.sin(PI2 * 0.7 * t)                                      # la muela da la vuelta
    muela = _filtro(r.standard_normal(len(t)), 40, 400) * vuelta
    tritura = _filtro(r.standard_normal(len(t)), 500, 3000) * (np.abs(_filtro(r.standard_normal(len(t)), hi=25)) * 25).clip(0, 1.2) * vuelta
    v = 0.7 * muela + 0.35 * tritura
    _poner(v, _crujido_madera(r, 0.9, 420, 300, 30), 0.6, 0.55)                      # el husillo que aprieta
    _poner(v, _crujido_madera(r, 0.8, 380, 260, 28), 1.9, 0.5)
    for _ in range(18):                                                               # el caldo que escurre
        t0 = r.uniform(1.4, d - 0.1)
        _poner(v, _gota(r, r.uniform(500, 1100), 0.06), t0, r.uniform(0.05, 0.12))
    env = np.minimum(1.0, t / 0.2) * np.minimum(1.0, (d - t) / 0.3)
    return _norm(_bordes(_filtro(v * env, 35, 6000), 8), 0.55)


# ------------------------------------------------------------------ la caza
def _jabali_grunido():
    """El jabalí: gruñidos graves y roncos por la nariz, más hondos que los de un cerdo, un resoplido y el hocico que hoza
    la tierra y las hojas."""
    r = np.random.default_rng(21913)
    d = 1.6
    v = np.zeros(int(SR * d))
    for t0, dd, alto in ((0.02, 0.2, 1.0), (0.3, 0.16, 1.1), (0.55, 0.28, 0.9), (1.05, 0.22, 1.0)):
        tt = _t(dd)
        f0 = alto * (95 + 25 * np.sin(np.pi * tt / dd))
        s = _vocal(f0, ((300, 1.0), (750, 0.6), (1600, 0.2)), r, aire=0.4, aspereza=0.5)
        env = np.minimum(1.0, tt / 0.015) * np.minimum(1.0, (dd - tt) / 0.05)
        _poner(v, s * env, t0, 1.0)
    k = int(SR * 0.18)
    resopla = _filtro(r.standard_normal(k), 400, 2500) * np.sin(np.pi * np.arange(k) / k) ** 0.5     # el resoplido
    _poner(v, resopla, 0.85, 0.5)
    hoza = _filtro(r.standard_normal(len(v)), 150, 1800) * (np.abs(_filtro(r.standard_normal(len(v)), hi=12)) * 14).clip(0, 1)
    v += 0.18 * hoza
    return _norm(_bordes(_filtro(v, 60, 4500), 6), 0.6)


def _lobo_aullido():
    """Un lobo que aúlla lejos, en la sierra: la voz que sube desde abajo, se sostiene temblando un poco y cae al final,
    con el valle que la devuelve."""
    r = np.random.default_rng(21914)
    d = 2.8
    dd = 2.1
    tt = _t(dd)
    subida = np.minimum(1.0, tt / 0.35)
    caida = np.clip((tt - 1.55) / 0.55, 0, 1)
    f0 = 330 + 160 * subida ** 0.7 - 120 * caida ** 1.5 + 8 * np.sin(PI2 * 5.2 * tt) * subida
    fase = np.cumsum(f0) / SR
    voz = np.sin(PI2 * fase) + 0.25 * np.sin(PI2 * 2 * fase) + 0.08 * np.sin(PI2 * 3 * fase)
    voz += 0.06 * _filtro(r.standard_normal(len(tt)), 400, 2000)
    env = np.minimum(1.0, tt / 0.25) * np.minimum(1.0, (dd - tt) / 0.35)
    v = np.zeros(int(SR * d))
    _poner(v, voz * env, 0.05, 1.0)
    return _norm(_bordes(_lejos(v, r, 600, 1.4), 20), 0.4)


def _caza_oso():
    """El gruñido grave de un oso pardo: una garganta enorme, muy honda y temblona, con el aire que sale por la boca."""
    r = np.random.default_rng(21915)
    d = 1.6
    tt = _t(1.45)
    f0 = 62 + 18 * np.sin(np.pi * tt / 1.45) + 4 * _filtro(r.standard_normal(len(tt)), hi=8) * 10
    s = _vocal(f0, ((260, 1.0), (560, 0.8), (1100, 0.3)), r, aire=0.35, aspereza=0.7)
    temblor = 0.65 + 0.35 * np.abs(np.sin(PI2 * 11 * tt))                             # la garganta que vibra
    env = np.minimum(1.0, tt / 0.12) * np.minimum(1.0, (1.45 - tt) / 0.35)
    v = np.zeros(int(SR * d))
    _poner(v, s * temblor * env, 0.03, 1.0)
    return _norm(_bordes(_filtro(v, 40, 3200), 8), 0.65)


def _caza_embestida():
    """La embestida: un animal pesado que llega a la carrera entre los matorrales, rompiendo ramas cada vez más cerca, y
    el bufido de cuando se echa encima."""
    r = np.random.default_rng(21916)
    d = 1.6
    v = np.zeros(int(SR * d))
    t0, paso = 0.0, 0.17
    while t0 < 1.2:
        cerca = 0.35 + 0.65 * t0 / 1.2
        _poner(v, _golpe_sordo(r, 0.12, 75, 0.025), t0, 0.7 * cerca)                 # las pezuñas en la tierra
        _poner(v, _hojas(r, 0.12, 1.0) * _decae(0.12, 0.04), t0 + 0.01, 0.8 * cerca)    # las ramas que rompe
        if r.random() < 0.4:
            k = int(SR * 0.05)
            _poner(v, _filtro(r.standard_normal(k), 300, 4000) * np.exp(-np.arange(k) / (SR * 0.008)), t0 + 0.04, 0.5 * cerca)
        t0 += paso * r.uniform(0.85, 1.1)
        paso *= 0.97
    tb = _t(0.35)
    bufido = _filtro(r.standard_normal(len(tb)), 300, 2800) * np.exp(-tb / 0.12) * np.minimum(1.0, tb / 0.01)
    bufido += 0.5 * _vocal(np.full(len(tb), 110.0), ((350, 1.0), (900, 0.5)), r, aire=0.2, aspereza=0.5) * np.exp(-tb / 0.08)
    _poner(v, bufido, 1.2, 1.0)
    return _norm(_bordes(_filtro(v, 50, 6000), 6), 0.7)


def _ladrido_rehala(r, f0):
    """Un perro de rehala que late: un «auu» corto y ronco que sube y baja."""
    dd = r.uniform(0.16, 0.32)
    tt = _t(dd)
    f = f0 * (1 + 0.25 * np.sin(np.pi * tt / dd))
    s = _vocal(f, ((600, 1.0), (1300, 0.6), (2600, 0.2)), r, aire=0.25, aspereza=0.2)
    return s * np.minimum(1.0, tt / 0.01) * np.minimum(1.0, (dd - tt) / 0.06)


def _caza_batida():
    """La batida a lo lejos: la rehala que late por el monte, perros de voces distintas, y los batidores que se llaman a
    voces entre las jaras, todo devuelto por el valle."""
    r = np.random.default_rng(21917)
    d = 4.2
    v = np.zeros(int(SR * d))
    perros = [r.uniform(320, 560) for _ in range(6)]
    for f0 in perros:                                                                 # cada perro, a su ritmo
        t0 = r.uniform(0.0, 0.6)
        while t0 < d - 0.5:
            for _ in range(int(r.integers(1, 4))):
                _poner(v, _ladrido_rehala(r, f0), t0, r.uniform(0.35, 0.7))
                t0 += r.uniform(0.25, 0.4)
            t0 += r.uniform(0.3, 1.0)
    for t0 in (0.8, 2.3, 3.3):                                                        # los batidores: «¡eeeh!», «¡ahí vaaa!»
        dd = r.uniform(0.5, 0.8)
        tt = _t(dd)
        f0 = r.uniform(150, 230) * (1 + 0.2 * np.sin(np.pi * tt / dd))
        voz = _vocal(f0, ((750, 1.0), (1250, 0.7), (2500, 0.25)), r, aire=0.15) * np.sin(np.pi * tt / dd) ** 0.8
        _poner(v, voz, t0, 0.9)
    v += 0.08 * _hojas(r, d, 0.3)
    return _norm(_bordes(_lejos(v, r, 280, 1.5)[: int(SR * d)], 30), 0.45)


def _caza_caracola():
    """El toque de caracola que abre la montería: una nota grave y hueca, soplada con fuerza, que sube al empezar, se
    sostiene con el aire del soplo y cae al soltarla; el monte la devuelve."""
    r = np.random.default_rng(21918)
    d = 2.2
    dd = 1.6
    tt = _t(dd)
    f0 = 233 * (1 - 0.06 * np.exp(-tt / 0.08)) * (1 - 0.05 * np.clip((tt - 1.35) / 0.25, 0, 1)) * (1 + 0.004 * np.sin(PI2 * 4.5 * tt))
    fase = np.cumsum(f0) / SR
    tono = sum((0.55 ** (k - 1)) * np.sin(PI2 * k * fase) for k in range(1, 9))
    hueco = _filtro(tono, 180, 1200) + 0.4 * _filtro(tono, 900, 1600)                  # la concha resuena en sus medios
    soplo = _filtro(r.standard_normal(len(tt)), 600, 3000) * 0.08
    env = np.minimum(1.0, tt / 0.07) * np.minimum(1.0, (dd - tt) / 0.2)
    v = np.zeros(int(SR * d))
    _poner(v, (hueco + soplo) * env, 0.02, 1.0)
    return _norm(_bordes(_sala(_filtro(v, 120, 4000), r, cola=1.2, mezcla=0.45, lo=150, hi=2500)[: int(SR * d)], 30), 0.42)


def _pastor_electrico():
    """El pastor eléctrico: el chasquido seco del impulso en el alambre y el zumbido corto del aparato que se recarga."""
    r = np.random.default_rng(21919)
    d = 1.0
    v = np.zeros(int(SR * d))
    k = int(SR * 0.025)
    chasquido = _filtro(r.standard_normal(k), 400, 6000) * np.exp(-np.arange(k) / (SR * 0.003))
    _poner(v, chasquido, 0.02, 1.0)
    dz = 0.45
    tz = _t(dz)
    zumbido = sum(g * np.sin(PI2 * f * tz) for f, g in ((100, 1.0), (200, 0.5), (300, 0.35), (500, 0.2)))
    zumbido = (zumbido + 0.3 * _filtro(r.standard_normal(len(tz)), 800, 3000)) * np.exp(-tz / 0.18) * np.minimum(1.0, tz / 0.01)
    _poner(v, zumbido, 0.035, 0.35)
    return _norm(_bordes(_filtro(v, 60, 6500), 4), 0.55)


def _sonidos_monte():
    return {"arbol_cae": _arbol_cae(), "sierra_cinta": _sierra_cinta(), "desbrozadora": _desbrozadora(),
            "estanque_peces": _estanque_peces(), "red_cosecha": _red_cosecha(), "ahumadero": _ahumadero(), "lata_cierre": _lata_cierre(),
            "ring_clandestino": _ring_clandestino(), "cultivo_fumigar": _cultivo_fumigar(), "cultivo_abonar": _cultivo_abonar(),
            "frutal_poda": _frutal_poda(), "obrador_prensa": _obrador_prensa(), "jabali_grunido": _jabali_grunido(),
            "lobo_aullido": _lobo_aullido(), "caza_oso": _caza_oso(), "caza_embestida": _caza_embestida(), "caza_batida": _caza_batida(),
            "caza_caracola": _caza_caracola(), "pastor_electrico": _pastor_electrico()}
