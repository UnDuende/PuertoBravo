"""Cuánta gente entra de verdad en tus negocios, y las noches especiales que organizas (gracias a una propuesta en el foro).

Con la escala realista (Opciones, Vida, reputación y consecuencias, «Cuánta gente entra en tus negocios»), la clientela de
clientela.py ya no es la misma docena de personas en cualquier sitio:

- Cada clase de negocio trae su gente (los datos, evolucion.json, sección afluencia_negocios): una tienda de barrio unas
  decenas al día, un bar de puerto bastantes más, una discoteca famosa cientos de personas en una noche de sábado. Cada
  clase tiene su horario (la discoteca abre de noche y cierra de madrugada), sus horas fuertes, cómo le va cada día de la
  semana, lo que le hace la lluvia y lo que le dan las fiestas de la ciudad.
- La gente que entra sube con el nivel del negocio, lo que piensan de él, sus reseñas, el barrio, la ciudad (cruceros,
  ferias, el barrio de moda), el día de la semana, el tiempo, las fiestas y los eventos que organizas.
- Atender tiene un límite: cada persona de la plantilla atiende a tantos clientes por hora. Los que no caben se van sin
  que nadie los atienda, y algunos se quejan: la nota baja. Contratar y tener encargado se nota.
- El género se gasta con las ventas (cada unidad da para varias ventas, según la clase), así que más gente es más género
  que reponer, y lo que se acaba no se vende.
- Más gente no es más beneficio en proporción: lo que da cada noche sube o baja con la gente que de verdad has atendido
  frente a la de un día corriente, pero solo con el margen de cada clase, y cada cliente de más trae sus gastos de
  limpieza, seguridad y mantenimiento, que se pagan cada medianoche.
- Eventos: un concierto, una noche con pinchadiscos, el partido en pantalla grande, unas rebajas... Se organizan en el
  local (y por teléfono a tu encargado), cuestan, se preparan unos días, se anuncian, traen mucha más gente esa noche,
  y si sale bien suben la nota y el prestigio y se comenta en El Muelle; si se queda gente en la puerta, se comenta mal.
  Después hay que esperar unos días para otro.

Con «como antes», todo sigue igual que antes de esto. En un servidor en línea, siempre como antes: lo que da un negocio lo
arbitra el servidor. Los números y las frases, en los datos (evolucion.json, secciones afluencia, afluencia_negocios y
eventos_negocio) y en el editor. Subsistema p.sis.afluencia; lo que se guarda va en j.clientela (estado_evolucion.py).
"""
import random

from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import clientela, locales, negocios_vida
from .encuentros import dia_semana

AJ = Ajustes("afluencia", {
    "nivel2_pct": 150, "nivel3_pct": 220, "nivel4_pct": 320, "personas_base": 1, "encargado_personas": 1,
    "queja_espera_pct": 20, "nota_pct": 10, "afluencia_max": 5, "ampliado_horas": 2, "sonido_ritmo_max": 4, "evento_exito_pct": 80,
}, {
    "frases_parte": [tr("En {local}: {c} clientes y {v} ventas.")],
    "frases_parte_fuera": [tr("{r} se fueron sin que nadie los atendiera: faltaba gente trabajando.")],
    "frases_parte_quejas_espera": [tr("{q} se quejaron de la espera.")],
    "frases_parte_gastos": [tr("Tanta gente también gasta: {euros} en limpieza, seguridad y mantenimiento.")],
    "frases_organizas": [tr("Organizas {evento} en {local} para dentro de {dias} días. Se pegan carteles por el barrio y se anuncia en El Muelle.")],
    "frases_organizas_manana": [tr("Organizas {evento} en {local} para mañana. Se pegan carteles por el barrio y se anuncia en El Muelle.")],
    "frases_evento_hoy": [tr("Hoy es {evento} en {local}. Que no falte género ni gente para atender.")],
    "frases_evento_empieza": [tr("Empieza {evento}: {local} se llena de gente.")],
    "frases_evento_bien": [tr("{evento} en {local}: {c} personas y {v} ventas en una sola noche. Se habla de ello por toda la ciudad.")],
    "frases_evento_mal": [tr("{evento} en {local}: vinieron {c} personas, pero {r} se quedaron fuera sin que nadie las atendiera. Hacía falta más gente trabajando.")],
    "frases_muelle_bien": [tr("«Lo de anoche en {local} fue increíble. ¡Hay que repetir!»"), tr("«{evento} en {local}: lleno hasta la bandera y un ambiente de diez.»"),
                           tr("«No me lo esperaba de {local}. Volveremos seguro.»")],
    "frases_muelle_mal": [tr("«Dos horas de cola en {local} para nada. No vuelvo.»"), tr("«{evento} en {local}: más gente que sitio y nadie que atendiera.»")],
    "frases_muelle_anuncio": [tr("«Pronto en {local}: {evento}. ¡No os lo perdáis!»")],
    "frases_muelle": [tr("En El Muelle: {texto}")],
    "frases_espera": [tr("En {local} aún es pronto para otro evento: faltan {dias} días.")],
    "frases_ya_hay": [tr("Ya hay uno preparado en {local}: {evento}.")],
}, cero=("personas_base", "encargado_personas", "queja_espera_pct", "nota_pct", "ampliado_horas"))


def _t(**kw):
    return kw


# Cada clase de negocio: con qué lugares encaja (su identificador, su marca «especial», «discoteca», su clase de local o
# su mostrador), cuánta gente trae en un día corriente con el nivel 1, su horario (cierra puede pasar de 24: de madrugada),
# sus horas fuertes, cómo le va cada día de la semana (por ciento), cuántos clientes atiende cada persona por hora, y lo
# que deja y gasta cada cliente.
TIPOS_SERIE = [
    _t(id="tienda", nombre=tr("tienda de barrio"), encaja=["tienda", "supermercado", "barrio", "panaderia"], clientes_dia=45, abre=9, cierra=21,
       pico_desde=12, pico_hasta=14, pico2_desde=18, pico2_hasta=20, pico_pct=50, entre_semana_pct=95, viernes_pct=105, sabado_pct=120, domingo_pct=70,
       por_persona=14, compra_pct=85, ventas_por_unidad=8, margen_pct=40, gasto_cliente=0.3, fiesta_pct=20, lluvia_pct=-15),
    _t(id="ropa", nombre=tr("tienda de ropa"), encaja=["ropa"], clientes_dia=30, abre=10, cierra=21, pico_desde=17, pico_hasta=20, pico2_desde=0, pico2_hasta=0,
       pico_pct=60, entre_semana_pct=85, viernes_pct=110, sabado_pct=150, domingo_pct=60,
       por_persona=8, compra_pct=45, ventas_por_unidad=3, margen_pct=40, gasto_cliente=0.5, fiesta_pct=30, lluvia_pct=-20),
    _t(id="bar", nombre=tr("bar"), encaja=["bar", "taberna", "pub"], clientes_dia=60, abre=8, cierra=25, pico_desde=13, pico_hasta=15, pico2_desde=20, pico2_hasta=23,
       pico_pct=60, entre_semana_pct=85, viernes_pct=125, sabado_pct=145, domingo_pct=100,
       por_persona=16, compra_pct=85, ventas_por_unidad=20, margen_pct=30, gasto_cliente=0.4, fiesta_pct=50, lluvia_pct=-10),
    _t(id="club", nombre=tr("discoteca o club"), encaja=["discoteca", "club"], clientes_dia=45, abre=22, cierra=30, pico_desde=24, pico_hasta=27, pico2_desde=0,
       pico2_hasta=0, pico_pct=80, entre_semana_pct=45, viernes_pct=160, sabado_pct=200, domingo_pct=80,
       por_persona=20, compra_pct=85, ventas_por_unidad=30, margen_pct=20, gasto_cliente=1, fiesta_pct=60, lluvia_pct=-10),
    _t(id="taller", nombre=tr("taller"), encaja=["taller"], clientes_dia=8, abre=8, cierra=20, pico_desde=9, pico_hasta=11, pico2_desde=0, pico2_hasta=0,
       pico_pct=40, entre_semana_pct=105, viernes_pct=105, sabado_pct=70, domingo_pct=30,
       por_persona=1.5, compra_pct=90, ventas_por_unidad=2, margen_pct=45, gasto_cliente=2, fiesta_pct=0, lluvia_pct=15),
    _t(id="restaurante", nombre=tr("restaurante"), encaja=["restaurante"], clientes_dia=40, abre=10, cierra=24, pico_desde=13, pico_hasta=15, pico2_desde=21,
       pico2_hasta=23, pico_pct=100, entre_semana_pct=85, viernes_pct=120, sabado_pct=140, domingo_pct=110,
       por_persona=10, compra_pct=95, ventas_por_unidad=10, margen_pct=40, gasto_cliente=1, fiesta_pct=40, lluvia_pct=-10),
    _t(id="general", nombre=tr("negocio"), encaja=[], clientes_dia=40, abre=9, cierra=21, pico_desde=12, pico_hasta=14, pico2_desde=18, pico2_hasta=20,
       pico_pct=50, entre_semana_pct=95, viernes_pct=105, sabado_pct=120, domingo_pct=85,
       por_persona=12, compra_pct=75, ventas_por_unidad=8, margen_pct=40, gasto_cliente=0.5, fiesta_pct=30, lluvia_pct=-20),
]

EVENTOS_SERIE = [
    _t(id="concierto", nombre=tr("un concierto en directo"), tipos=["club", "bar"], precio=3000, dias=2, demanda_pct=200, espera_dias=7, nota=0.6, prestigio=2,
       sonido="concierto_rock", desc=tr("Un grupo de la ciudad toca en tu local: cartel, equipo de sonido y bebida de sobra para la noche, todo pagado.")),
    _t(id="pinchadiscos", nombre=tr("una noche con un pinchadiscos invitado"), tipos=["club"], precio=1200, dias=1, demanda_pct=100, espera_dias=4, nota=0.3,
       prestigio=1, sonido="concierto_pop", desc=tr("Alguien conocido pincha toda la noche. Más gente y más joven.")),
    _t(id="partido", nombre=tr("el partido en pantalla grande"), tipos=["bar", "restaurante"], precio=400, dias=1, demanda_pct=80, espera_dias=3, nota=0.2,
       prestigio=0, sonido="multitud", desc=tr("Pantalla grande, raciones y el barrio entero gritando los goles.")),
    _t(id="degustacion", nombre=tr("una noche de degustación"), tipos=["restaurante"], precio=800, dias=2, demanda_pct=90, espera_dias=5, nota=0.4, prestigio=1,
       sonido="aplausos", desc=tr("Un menú especial a buen precio para que la ciudad pruebe tu cocina.")),
    _t(id="rebajas", nombre=tr("unas rebajas con anuncios en el barrio"), tipos=["tienda", "ropa", "general"], precio=500, dias=1, demanda_pct=70, espera_dias=7,
       nota=0.2, prestigio=0, sonido="multitud", desc=tr("Carteles, cuñas en la radio y precios rebajados un día: el género extra va incluido.")),
    _t(id="revision", nombre=tr("una revisión gratis para quien pase"), tipos=["taller"], precio=400, dias=1, demanda_pct=60, espera_dias=7, nota=0.3, prestigio=1,
       sonido="", desc=tr("Niveles, luces y ruedas gratis: muchos se quedan para el arreglo.")),
]


def _lista(p, clave, serie):
    datos = getattr(p, "datos", None) or {}
    lista = [x for x in datos.get(clave, []) if isinstance(x, dict) and x.get("id")]
    return lista or serie


def _n(d, k, serie=0.0):
    try:
        return float((d or {}).get(k, serie))
    except (TypeError, ValueError):
        return float(serie)


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def realista(p):
    """¿Cuenta la gente con la escala realista? Sin conexión y con la opción; en un servidor, siempre como antes."""
    return not getattr(p, "en_servidor", False) and _cfg(p, "clientela_escala", "realista") == "realista"


def eventos_activos(p):
    return realista(p) and bool(_cfg(p, "eventos_negocios", True))


def tipos(p):
    return _lista(p, "afluencia_negocios", TIPOS_SERIE)


def eventos(p):
    return _lista(p, "eventos_negocio", EVENTOS_SERIE)


def tipo_de(p, l):
    """La clase de negocio de un lugar: por su identificador, su marca especial, si es discoteca, su clase de local o su mostrador."""
    claves = [getattr(l, "id", ""), str(l.get("especial") or "") if hasattr(l, "get") else ""]
    if hasattr(l, "get") and l.get("discoteca"):
        claves.append("discoteca")
    claves.append((locales.clase_de(p, l) or {}).get("id", ""))
    mo = locales.mostrador_local(p, l)
    claves.append((mo or {}).get("id", "") if isinstance(mo, dict) else "")
    lista = tipos(p)
    for k in claves:
        if not k:
            continue
        t = next((t for t in lista if k in (t.get("encaja") or [])), None)
        if t is not None:
            return t
    return next((t for t in lista if t.get("id") == "general"), None) or TIPOS_SERIE[-1]


# ------------------------------------------------------------------ el horario y la semana de cada clase
def horas_abierto(t, horario="normal"):
    """Las horas lógicas del día del negocio (de abre a cierra, que puede pasar de 24) en que está abierto."""
    a = int(_n(t, "abre", 9)) % 24
    c = int(_n(t, "cierra", 21))
    if c <= a:
        c += 24
    if horario == "ampliado":
        c += AJ.entero("ampliado_horas")
    return list(range(a, min(a + 24, c)))


def hora_logica(t, hora, horario="normal"):
    """La hora del reloj dentro del día del negocio: la una de la madrugada de una discoteca es su hora 25. None si está cerrado."""
    abiertas = horas_abierto(t, horario)
    for h in (hora, hora + 24):
        if h in abiertas:
            return h
    return None


def peso_hora(t, h):
    """Lo que pesa una hora lógica: más en las horas fuertes."""
    for a, b in (("pico_desde", "pico_hasta"), ("pico2_desde", "pico2_hasta")):
        if _n(t, a) <= h < _n(t, b):
            return 1 + _n(t, "pico_pct") / 100.0
    return 1.0


def dia_pct(t, ds):
    """Cómo le va a esta clase un día de la semana (0 es lunes), por ciento."""
    if ds == 4:
        return _n(t, "viernes_pct", 100)
    if ds == 5:
        return _n(t, "sabado_pct", 100)
    if ds == 6:
        return _n(t, "domingo_pct", 100)
    return _n(t, "entre_semana_pct", 100)


def media_semana_pct(t):
    return sum(dia_pct(t, d) for d in range(7)) / 7.0


def nivel_mult(nivel):
    nivel = max(1, int(nivel or 1))
    if nivel == 1:
        return 1.0
    return AJ("nivel%d_pct" % min(4, nivel)) / 100.0


# ------------------------------------------------------------------ cuánta gente quiere entrar
def _empresa(p, l):
    """El nivel, la gente que trabaja y si hay encargado, del negocio comprado o del local que llevas."""
    e = (p.j.locales or {}).get(l.id)
    if isinstance(e, dict) and e.get("modo") == "propio":
        return int(e.get("nivel", 1) or 1), int(e.get("emp", 0) or 0), bool(e.get("encargado")), str(e.get("horario", "normal"))
    x = p.hon_emp(l)
    return int(x.get("nivel", 1) or 1), int(x.get("emp", 0) or 0), bool(x.get("encargado")), str(x.get("horario", "normal"))


def _comunes(p, cl, l):
    """Lo que mueve la gente que entra y que ya se nota en lo que da el negocio: lo que piensan de él, los precios, el
    horario, las reseñas, el barrio y la ciudad. Pesa igual en la gente de hoy y en la de un día corriente."""
    precios, horario, rep, _ = cl._empresa(l)
    m = 0.6 + rep / 125.0
    m *= 1 + {"bajos": clientela.AJ("precios_bajos_pct"), "altos": clientela.AJ("precios_altos_pct")}.get(precios, 0) / 100.0
    if horario == "ampliado":
        m *= 1 + clientela.AJ("ampliado_pct") / 100.0
    nv = p.sis.negocios_vivos
    if nv.activo():
        m *= max(0.1, 1 + (nv.nota(l) - 3.0) * AJ("nota_pct") / 100.0)
    if l.id in p.j.propiedades and negocios_vida.activo(p):
        m *= p.sis.negocios.nivel_barrio(p.sis.apagones._barrio_de(l))[1]
    m *= p.sis.ciudad_mas.factor(l) * p.sis.mundo_vida.factor_negocios() * p.sis.adultos_ciudad.factor(l)
    return m


def evento_de_hoy(p, l, dia):
    """El evento de este negocio para ese día del negocio, si lo hay."""
    ev = (p.j.clientela.eventos or {}).get(l.id)
    if isinstance(ev, dict) and int(ev.get("dia", -1)) == int(dia):
        return ev
    return None


def evento_datos(p, eid):
    return next((x for x in eventos(p) if x.get("id") == eid), None)


def demanda(p, cl, l, hora):
    """(gente que quiere entrar en esta hora, la de un día corriente en esta hora, el evento si lo hay)."""
    t = tipo_de(p, l)
    nivel, _, _, horario = _empresa(p, l)
    h = hora_logica(t, hora, horario)
    dia = p.dia - (1 if h is not None and h >= 24 else 0)
    base = _n(t, "clientes_dia", 40) * nivel_mult(nivel) * _comunes(p, cl, l)
    abiertas = horas_abierto(t, horario)
    if h is None:
        if not p.sis.banda_negocios.abierto_noche(l):
            return 0.0, 0.0, None
        hora_media = base / max(1, len(abiertas)) * p.sis.banda_negocios.clientes_noche(l)
        ref = hora_media * media_semana_pct(t) / 100.0
        return hora_media * dia_pct(t, dia_semana(p, dia)) / 100.0, ref, None
    w = peso_hora(t, h) / sum(peso_hora(t, x) for x in abiertas)
    ref = base * w * media_semana_pct(t) / 100.0
    dem = base * w * dia_pct(t, dia_semana(p, dia)) / 100.0
    if getattr(p, "lluvia", False):
        dem *= max(0.0, 1 + _n(t, "lluvia_pct") / 100.0)
    if p.fi_ahora():
        dem *= 1 + _n(t, "fiesta_pct") / 100.0
    ev = evento_de_hoy(p, l, dia)
    if ev is not None:
        dem *= 1 + _n(evento_datos(p, ev.get("id")), "demanda_pct", 100) / 100.0
    return max(0.0, dem), max(0.0, ref), ev


def capacidad(p, l):
    """Clientes que puede atender en una hora la gente que trabaja hoy: quien está detrás del mostrador, los empleados que
    han venido, el encargado y, si lo lleva uno de los tuyos, él."""
    t = tipo_de(p, l)
    _, emp, enc, _ = _empresa(p, l)
    personas = AJ("personas_base") + emp + (AJ("encargado_personas") if enc else 0)
    personas -= int(p.j.negocios_vida.faltan.get(l.id, 0) or 0)
    if p.sis.banda_negocios.ahora(l) is not None:
        personas += 1
    return max(1.0, personas) * max(0.1, _n(t, "por_persona", 10))


def _azar_entero(x):
    return int(x) + (1 if random.random() < x - int(x) else 0)


# ------------------------------------------------------------------ cada hora (clientela._hora)
def atender_hora(cl, l, e, hora_reloj, secs):
    """La gente de una hora en un negocio, con la escala realista: entra la que cabe, compra, gasta género y se queja."""
    p = cl.p
    t = tipo_de(p, l)
    dem, ref, ev = demanda(p, cl, l, hora_reloj)
    d = cl._hoy(l)
    d["ref"] = float(d.get("ref", 0.0)) + ref
    quieren = _azar_entero(dem)
    entran = min(quieren, _azar_entero(capacidad(p, l)))
    fuera = quieren - entran
    d["c"] += entran
    d["r"] = int(d.get("r", 0)) + fuera
    d["qr"] = int(d.get("qr", 0)) + sum(1 for _ in range(fuera) if random.random() * 100 < AJ("queja_espera_pct"))
    g = e.setdefault("genero", {})
    fr = d.setdefault("fr", {})
    unidad = 1.0 / max(1.0, _n(t, "ventas_por_unidad", 1))
    if ev is not None:                                           # lo que se gasta de más esa noche va en el precio del evento
        unidad /= 1 + _n(evento_datos(p, ev.get("id")), "demanda_pct", 100) / 100.0
    ventas = 0
    for _ in range(entran):
        if random.random() * 100 >= _n(t, "compra_pct", 75):
            continue
        s = random.choice(secs)
        if int(g.get(s["id"], 0)) > 0:
            fr[s["id"]] = float(fr.get(s["id"], 0.0)) + unidad
            if fr[s["id"]] >= 1.0:
                fr[s["id"]] -= 1.0
                g[s["id"]] = int(g[s["id"]]) - 1
                if int(g[s["id"]]) == 0:
                    cl._agotado(l, e, s)
            d["v"] += 1
            ventas += 1
            if random.random() * 100 < clientela.AJ("elogio_pct"):
                d["e"] += 1
        else:
            d["p"] += 1
            if s["nombre"] not in d["agot"]:
                d["agot"].append(s["nombre"])
            if random.random() * 100 < clientela.AJ("queja_pct"):
                d["q"] += 1
    if ev is not None:
        primera = not ev.get("c") and not ev.get("r")
        ev["c"] = int(ev.get("c", 0)) + entran
        ev["r"] = int(ev.get("r", 0)) + fuera
        ev["v"] = int(ev.get("v", 0)) + ventas
        if primera and getattr(p, "_local", None) is l:
            x = evento_datos(p, ev.get("id")) or {}
            if x.get("sonido"):
                p.son(x["sonido"], cat="ambiente", vol=0.5)
            p.decir(AJ.frase("frases_evento_empieza", evento=x.get("nombre", ""), local=l.nombre))


# ------------------------------------------------------------------ lo que da y lo que cuesta (clientela.factor y _al_dia)
def afluencia_dia(d):
    """La gente atendida hoy frente a la de un día corriente: 1 es un día normal."""
    ref = float(d.get("ref", 0.0) or 0.0)
    if ref <= 0:
        return 1.0
    return max(0.0, min(AJ("afluencia_max"), d["c"] / ref))


def factor_ingreso(p, l, d):
    """Lo que multiplica lo que da el negocio hoy: sube o baja con la gente atendida, pero solo con el margen de su clase."""
    r = afluencia_dia(d)
    return max(0.0, 1 + _n(tipo_de(p, l), "margen_pct", 40) / 100.0 * (r - 1))


def gastos(p, l, d):
    """Los gastos de la gente de más sobre un día corriente: limpieza, seguridad y mantenimiento."""
    extra = d["c"] - float(d.get("ref", 0.0) or 0.0)
    if extra <= 0 or not d.get("ref"):
        return 0
    return int(round(extra * _n(tipo_de(p, l), "gasto_cliente", 0)))


def pagar_gastos(p, l, n):
    """Se pagan con la caja del local y, si no llega, del banco."""
    if n <= 0:
        return
    j = p.j
    caja = int(j.cajas.get(l.id, 0) or 0)
    if caja >= n:
        j.cajas[l.id] = caja - n
        return
    j.cajas[l.id] = 0
    j.banco -= n - caja


def peso_nota(d):
    """Lo que pesa cada queja y cada elogio en la nota: con cientos de clientes, lo mismo que antes por cada cliente."""
    ref = float(d.get("ref", 0.0) or 0.0)
    return min(1.0, clientela.AJ("clientes_dia") / ref) if ref > 0 else 1.0


def parte(p, l, d):
    """El parte de un negocio, corto y en frases enteras: clientes, ventas, los que se fueron, lo que se acabó y las quejas."""
    t = AJ.frase("frases_parte", local=l.nombre, c=d["c"], v=d["v"])
    if d.get("r"):
        t += " " + AJ.frase("frases_parte_fuera", r=d["r"])
        if d.get("qr"):
            t += " " + AJ.frase("frases_parte_quejas_espera", q=d["qr"])
    if d["agot"]:
        t += " " + clientela.AJ.frase("frases_parte_agotado", lista=", ".join(x.lower() for x in d["agot"]))
    if d["q"]:
        t += " " + clientela.AJ.frase("frases_parte_quejas", q=d["q"])
    if d["e"]:
        t += " " + clientela.AJ.frase("frases_parte_elogios", e=d["e"])
    n = gastos(p, l, d)
    if n > 0:
        t += " " + AJ.frase("frases_parte_gastos", euros=euros(n))
    return t


def clientes_estimados(p, l, f):
    """Para el mercado (mercado_precios.py): los que compran en un día corriente con el nivel 1, o None con la escala de antes."""
    if l is None or not realista(p):
        return None
    t = tipo_de(p, l)
    return max(1, int(round(_n(t, "clientes_dia", 40) * media_semana_pct(t) / 100.0 * _n(t, "compra_pct", 75) / 100.0 * max(0.1, f))))


def parte_abierta(p, l, hasta):
    """La parte del día del reloj que estuvo abierto un negocio que se mandó cerrar a esa hora (clientela.factor_cierre)."""
    t = tipo_de(p, l)
    _, _, _, horario = _empresa(p, l)
    pesos = {h: peso_hora(t, hora_logica(t, h, horario)) for h in range(24) if hora_logica(t, h, horario) is not None}
    total = sum(pesos.values())
    if total <= 0:
        return 1.0
    return max(0.0, min(1.0, sum(w for h, w in pesos.items() if h < hasta) / total))


# ------------------------------------------------------------------ los eventos
@registrar
class Afluencia(Subsistema):
    nombre = "afluencia"

    def conectar(self, eventos_):
        eventos_.escuchar("dia_nuevo", self._al_dia)
        eventos_.escuchar("tiempo", self._al_tiempo)

    # ------------------------------------------------------------------ lo que pregunta la clientela (clientela.py)
    def realista(self):
        return realista(self.p)

    def demanda(self, l, hora_reloj):
        """La gente que quiere entrar en esa hora (clientela._demanda)."""
        return demanda(self.p, self.p.sis.clientela, l, hora_reloj)[0]

    def hora(self, l, e, hora_reloj, secs):
        atender_hora(self.p.sis.clientela, l, e, hora_reloj, secs)

    def abierto(self, l, hora_reloj):
        _, _, _, horario = _empresa(self.p, l)
        return hora_logica(tipo_de(self.p, l), hora_reloj, horario) is not None

    def factor(self, l, d):
        return factor_ingreso(self.p, l, d)

    def parte(self, l, d):
        return parte(self.p, l, d)

    def cobrar_gastos(self, l, d):
        pagar_gastos(self.p, l, gastos(self.p, l, d))

    def parte_abierta(self, l, hasta):
        return parte_abierta(self.p, l, hasta)

    def ritmo_max(self):
        return AJ("sonido_ritmo_max")

    def pesos(self, hoy):
        """Antes de las reseñas de la noche (negocios_vivos.al_cerrar_dia): lo que pesa cada queja y cada elogio."""
        for d in hoy.values():
            if isinstance(d, dict) and d.get("ref"):
                d["peso"] = peso_nota(d)

    def puede(self, l):
        p = self.p
        return l is not None and eventos_activos(p) and p.sis.clientela.activa() and any(l is x for x, _ in p.sis.clientela.negocios())

    def de_su_clase(self, l):
        t = tipo_de(self.p, l).get("id")
        return [x for x in eventos(self.p) if t in (x.get("tipos") or [])]

    def espera(self, l):
        """Días que faltan para poder organizar otro evento en este negocio."""
        ultimo = (self.j.clientela.eventos_hechos or {}).get(l.id)
        if ultimo is None:
            return 0
        x = evento_datos(self.p, ultimo.get("id")) or {}
        return max(0, int(ultimo.get("dia", 0)) + int(_n(x, "espera_dias", 7)) - self.p.dia)

    def organizar(self, l, x):
        """Paga y deja preparado un evento. Devuelve la frase."""
        p, st = self.p, self.j.clientela
        ya = st.eventos.get(l.id)
        if ya:
            p.app.son("error")
            return AJ.frase("frases_ya_hay", local=l.nombre, evento=(evento_datos(p, ya.get("id")) or {}).get("nombre", ""))
        falta = self.espera(l)
        if falta:
            p.app.son("error")
            return AJ.frase("frases_espera", local=l.nombre, dias=falta)
        if not p.pagar_sin_fiar(int(_n(x, "precio"))):
            return ""
        dias = max(1, int(_n(x, "dias", 1)))
        st.eventos[l.id] = {"id": x["id"], "dia": p.dia + dias, "c": 0, "r": 0, "v": 0}
        p.son("notificacion", cat="interfaz", vol=0.6)
        self._muelle(AJ.frase("frases_muelle_anuncio", local=l.nombre, evento=x.get("nombre", "")))
        return AJ.frase("frases_organizas_manana" if dias == 1 else "frases_organizas", evento=x.get("nombre", ""), local=l.nombre, dias=dias)

    def _muelle(self, texto):
        """Lo que se comenta en El Muelle: sale en tu muro, junto a los cotilleos de estos días."""
        c = self.p.mv()["cotilleos"]
        c.append({"dia": self.p.dia, "texto": texto})
        del c[:-6]

    def _al_dia(self, dia):
        p, st = self.p, self.j.clientela
        if not realista(p):
            return
        for lid, ev in list(st.eventos.items()):
            l = p.lugares.get(lid)
            if l is None:
                st.eventos.pop(lid, None)
                continue
            if int(ev.get("dia", -1)) == p.dia:
                x = evento_datos(p, ev.get("id")) or {}
                p.decir(AJ.frase("frases_evento_hoy", evento=x.get("nombre", ""), local=l.nombre))

    def _al_tiempo(self, minutos, dt=0.0):
        """Cuando acaba la noche del evento (y la clientela ya la ha contado entera), el resultado."""
        p, st = self.p, self.j.clientela
        if not st.eventos or not realista(p):
            return
        hecho = st.ultima if isinstance(st.ultima, (int, float)) else -1
        ahora = int(p.dia) * 1440 + int(p.reloj % 1440)
        for lid, ev in list(st.eventos.items()):
            l = p.lugares.get(lid)
            if l is None:
                st.eventos.pop(lid, None)
                continue
            _, _, _, horario = _empresa(p, l)
            fin = int(ev.get("dia", 0)) * 1440 + horas_abierto(tipo_de(p, l), horario)[-1] * 60
            if hecho >= fin or ahora >= fin + 1440:             # sin clientela que la cuente, se cierra un día después
                self._terminar(l, ev)

    def _terminar(self, l, ev):
        p, st = self.p, self.j.clientela
        st.eventos.pop(l.id, None)
        st.eventos_hechos[l.id] = {"id": ev.get("id"), "dia": int(ev.get("dia", p.dia))}
        x = evento_datos(p, ev.get("id")) or {}
        c, r, v = int(ev.get("c", 0)), int(ev.get("r", 0)), int(ev.get("v", 0))
        if c <= 0:
            return
        nv = p.sis.negocios_vivos
        bien = c * 100.0 / max(1, c + r) >= AJ("evento_exito_pct")
        kw = dict(evento=x.get("nombre", ""), local=l.nombre, c=c, r=r, v=v)
        if bien:
            texto = AJ.frase("frases_evento_bien", **kw)
            if nv.activo():
                nv.st().nota[l.id] = round(min(5.0, nv.nota(l) + _n(x, "nota")), 2)
            if _n(x, "prestigio"):
                p.cambiar_ciudadania(_n(x, "prestigio"))
            muelle = AJ.frase("frases_muelle_bien", **kw)
            p.son("aplausos", cat="interfaz", vol=0.5)
        else:
            texto = AJ.frase("frases_evento_mal", **kw)
            if nv.activo():
                nv.st().nota[l.id] = round(max(1.0, nv.nota(l) - _n(x, "nota") / 2), 2)
            muelle = AJ.frase("frases_muelle_mal", **kw)
        self._muelle(muelle)
        p.sis.movil.notificar(texto)
        p.decir(texto + " " + AJ.frase("frases_muelle", texto=muelle))

    # ------------------------------------------------------------------ en el local y por teléfono
    def menu(self, l, al_cerrar=None):
        p = self.p
        app = p.app
        st = self.j.clientela

        def elegir(x):
            def f():
                app.cerrar(m)
                texto = self.organizar(l, x)
                if texto:
                    app.decir(texto, True)
                if al_cerrar:
                    al_cerrar()
            return f
        ops = []
        ya = st.eventos.get(l.id)
        if ya:
            x = evento_datos(p, ya.get("id")) or {}
            ops.append(Opcion(tr("Preparado: {evento}, dentro de {dias} días").format(evento=x.get("nombre", ""), dias=max(0, int(ya.get("dia", p.dia)) - p.dia)),
                              ayuda=tr("Ya está pagado y anunciado. Esa noche viene mucha más gente: ten género de sobra y gente para atender.")))
        else:
            falta = self.espera(l)
            if falta:
                ops.append(Opcion(tr("Aún es pronto para otro: faltan {dias} días").format(dias=falta),
                                  ayuda=tr("Después de un evento hay que esperar unos días para que el siguiente vuelva a llamar la atención.")))
            else:
                for x in self.de_su_clase(l):
                    ops.append(Opcion(tr("{evento}: {euros}, en {dias} días").format(evento=x.get("nombre", "").capitalize(), euros=euros(int(_n(x, "precio"))),
                                                                                    dias=max(1, int(_n(x, "dias", 1)))), elegir(x), callado=True,
                                      ayuda=tr("{desc} Esa noche viene un {pct} por ciento más de gente. Si casi todos encuentran quien les atienda, sube la nota "
                                               "y se habla bien en El Muelle; si se quedan muchos en la puerta, mal. Después, {espera} días hasta el siguiente.").format(
                                          desc=x.get("desc", ""), pct=int(_n(x, "demanda_pct")), espera=int(_n(x, "espera_dias", 7)))))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        m = Menu(app, tr("Eventos en {local}").format(local=l.nombre), ops)
        app.abrir(m)

    def opciones_lugar(self, l):
        if not self.puede(l) or not self.de_su_clase(l):
            return []
        return [Opcion(tr("Organizar un evento"), lambda: self.menu(l),
                       ayuda=tr("Un concierto, una noche especial, el partido o unas rebajas, según el negocio: cuesta, se prepara unos días, se anuncia y esa "
                                "noche viene mucha más gente."))]


def opciones(lista_p, si_no, D):
    """Las dos opciones, para Opciones, Vida, reputación y consecuencias, junto a las de la clientela."""
    con_clientela = D("clientela_negocios", cuando=lambda c: c["clientela_negocios"] != "no")
    return [
        lista_p("clientela_escala", tr("Cuánta gente entra en tus negocios"), {"realista": tr("realista"), "antes": tr("como antes")},
                tr("Con realista, que es lo de serie, cada clase de negocio trae su gente: una tienda de barrio unas decenas al día, un bar bastantes más y una "
                   "discoteca famosa cientos de personas en una noche de sábado. Cuenta el nivel, la gente que trabaja, lo que piensan del negocio, las reseñas, el "
                   "barrio, el día de la semana, el tiempo, las fiestas y los eventos que organizas. Cada persona de la plantilla atiende a tantos clientes por hora: "
                   "los que no caben se van y algunos se quejan. Más gente gasta más género y trae gastos de limpieza, seguridad y mantenimiento, así que lo que da "
                   "un negocio sube con la gente, pero no en proporción. Con como antes, unas pocas decenas de clientes en cualquier negocio, como antes. En un "
                   "servidor en línea, siempre como antes."), depende=con_clientela),
        si_no("eventos_negocios", tr("Eventos en tus negocios"),
              tr("Con sí, que es lo de serie, en tus negocios puedes organizar un evento según la clase: un concierto o una noche con pinchadiscos en la "
                 "discoteca, el partido en pantalla grande en el bar, unas rebajas en la tienda... Se organiza en el local o llamando a tu encargado, cuesta, se "
                 "prepara unos días y se anuncia, y esa noche viene mucha más gente. Si sale bien, sube la nota y el prestigio y se habla bien en El Muelle; si se "
                 "queda mucha gente en la puerta, mal. Después hay que esperar unos días para el siguiente. Con no, no hay eventos. Solo con la escala realista."),
              depende=D("clientela_negocios", "clientela_escala", cuando=lambda c: c["clientela_negocios"] != "no" and c["clientela_escala"] == "realista")),
    ]
