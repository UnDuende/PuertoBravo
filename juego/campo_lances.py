"""Los lances del campo: lo que comparten la ganadería, los conflictos y los delitos del campo cuando hay que plantar cara.

Una pelea en el campo (los cuatreros que vienen a por tu ganado, los guardas de una finca, los agricultores que no quieren
pagar) no es una tirada de dados suelta: cuenta tu puntería, si llevas un arma con balas y cuánta gente de tu banda te
acompaña, contra lo fuerte que es el otro. Lo que pierdes al salir mal es salud de verdad (combate.danar_jugador), sin
llegar a matarte en un lance de menú. Funciones, no un subsistema: cada mecánica decide cuándo hay lance.
"""
import random

AZAR = random.Random()                 # las tiradas del campo no tocan el azar del resto del juego


def gente(p):
    """La gente de tu banda que puede venir contigo hoy: la que no está de baja, herida ni detenida (golpes.py)."""
    return [f for f in (p.j.banda_gente or []) if isinstance(f, dict) and int(f.get("baja", 0) or 0) < p.dia and not f.get("detenido")]


def arma_cargada(p):
    """¿Llevas en la mano un arma de fuego con balas en el cargador o en la reserva?"""
    arma = p.j.arma or "punos"
    if arma == "punos":
        return False
    m = p.j.armas.get(arma) or {}
    return int(m.get("cargador", 0) or 0) + int(m.get("reserva", 0) or 0) > 0


def fuerza(p, con_gente=True, extra=0.0):
    """Lo que pesas en un lance: 1 de base, hasta 2 más por la puntería, 1,5 con un arma cargada y medio punto por cada uno
    de tu gente (tres como mucho)."""
    f = 1.0 + min(100.0, float(p.j.hab.get("punteria", 0.0))) / 50.0
    f += 1.5 if arma_cargada(p) else 0.0
    if con_gente:
        f += 0.5 * min(3, len(gente(p)))
    return f + float(extra)


def gana(p, rival, azar=AZAR, con_gente=True, extra=0.0, base=50.0):
    """¿Sale bien el lance? La probabilidad parte de `base` por ciento y sube o baja 12 puntos por cada punto de fuerza de
    diferencia con el rival, entre el 8 y el 92 por ciento: nunca está todo ganado ni todo perdido."""
    pct = base + (fuerza(p, con_gente, extra) - float(rival)) * 12.0
    return azar.random() * 100 < max(8.0, min(92.0, pct))


def herir(p, dano):
    """Te llevas un golpe de verdad, pero un lance de menú no te mata: te deja con 5 de salud como poco."""
    dano = min(float(dano), float(p.j.salud) - 5.0)
    if dano > 0:
        p.danar_jugador(dano, None)


def horas(p, h):
    """Lo que tarda: pasa el reloj, como al hacer cualquier faena."""
    if h > 0:
        p.pasar_horas(float(h))
