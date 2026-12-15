"""Los coches aparcados y el desguace: que la calle cambie cada día y que vender coches robados no sea una mina.

El modelo de cada plaza de aparcamiento se sortea cada día, con la semilla de la partida: los coches caros salen bastante
menos que los demás, y alguna plaza amanece vacía.

El desguace paga por lo que vale el vehículo y por cómo está, como siempre, pero:
- por un vehículo que no es tuyo, con papeles, paga menos: es mercancía que quema. Tuyo es el que compras y el que
  mejoras en un taller; el que robas, no (la marca «robado» se pone al subirte y se guarda con la partida). Uno
  alquilado no se vende;
- de un vehículo tuyo devuelve parte de lo que pagaste en mejoras, según cómo esté;
- las carreras y los piques que ha ganado lo suben, con un tope (palmares.py);
- un vehículo sin valor de mercado (el autobús, un barco, una aeronave) se paga como chatarra: una cantidad fija por
  modelo o una parte de su precio. Los oficiales (patrulla, ambulancia, bomberos...) no los compra nadie, y el menú
  dice por qué;
- si en los últimos días le han llegado vehículos del mismo modelo, paga cada vez menos: el mercado se llena;
- cada desguace compra unos pocos vehículos al día; el resto, vuelve mañana o prueba en otro.

Los números y las frases están en los datos (vida.json, sección desguace).
"""
from .i18n import tr
import math
import random

from .ajustes import Ajustes
from . import furgon_blindado

AJ = Ajustes("desguace", {
    "plaza_vacia_prob": 12, "caro_valor": 4000, "caro_peso": 20,
    "robado_pct": 60, "saturacion_pct": 25, "saturacion_min": 25, "saturacion_dias": 7, "cupo_dia": 3,
    "mejoras_pct": 35, "chatarra_precio_pct": 20,
    "radio_aparcado": 25,   # metros: un vehículo tuyo, o del que te has bajado, aparcado así de cerca de la puerta se puede vender a pie
    # el palmarés del vehículo (palmares.py, issue 158): por ciento del precio por cada victoria, topes y la policía
    "palmares_legal_pct": 4, "palmares_ilegal_pct": 3, "palmares_receptador_pct": 6, "palmares_repetida_pct": 50,
    "palmares_tope_pct": 30, "palmares_tope_euros": 4000,
    "palmares_policia_pct": 5, "palmares_policia_tope": 50,
    "palmares_reconocer_pct": 3, "palmares_reconocer_tope": 25, "palmares_reconocer_radio": 70, "palmares_reconocer_cada": 20, "palmares_reconocer_busqueda": 2,
}, {
    "chatarra": ["autobus=1800"],
    "oficiales": ["patrulla", "ambulancia", "bomberos", "furgon_asalto", "blindado"],
    # los modelos que piden los encargos de coche del desguace
    "modelos_encargo": ["sedan", "deportivo", "todoterreno", "furgoneta", "moto", "descapotable", "pickup", "utilitario", "buggy", "limusina"],
    "frases_oficial": [tr("Eso es un vehículo oficial: aquí no lo compra nadie, que se sabe de quién es y lo están buscando."),
                       tr("¿Un {modelo}? Ni loco. Eso lo reconoce cualquiera, y aquí no quiero problemas.")],
    "frases_alquilado": [tr("Ese vehículo es alquilado: no es tuyo para venderlo. Devuélvelo o déjalo donde te digan.")],
    "frases_lleno": [tr("Por hoy ya no compramos más. Vuelve mañana, o prueba en otro desguace."),
                     tr("Hoy ya tenemos el patio lleno. Mañana hablamos."),
                     tr("No me cabe ni un tornillo más hasta mañana.")],
    "frases_saturado": [tr("Otro {modelo}... Esta semana ya me han traído {n}. No me lo quitan de las manos, así que pago menos."),
                        tr("¿Otro {modelo}? Tengo {n} en el patio de estos días. Te doy lo que te doy.")],
    "frases_palmares": [tr("Este ha ganado {carreras} y {piques}, y eso se paga."),
                        tr("Con {carreras} y {piques} en el palmarés, este tiene nombre. Eso se nota en lo que te doy.")],
    "frases_palmares_carreras": [tr("Este ha ganado {carreras}, y eso se paga."),
                                 tr("Con {carreras} en el palmarés, este vale algo más.")],
    "frases_palmares_piques": [tr("Este ha ganado {piques} en la calle, y eso se paga."),
                               tr("Me han hablado de este: lleva {piques} de noche, y los ha ganado. Te doy algo más.")],
    "frases_palmares_receptador": [tr("El receptador conoce este coche por sus piques en la calle: lleva {piques}. A su gente eso le gusta, y lo paga.")],
    "frases_palmares_suma_carrera": [tr("{vehiculo} suma una victoria más a su palmarés: ya lleva {carreras}.")],
    "frases_palmares_suma_pique": [tr("{vehiculo} suma un pique más a su palmarés: ya lleva {piques}.")],
    "frases_palmares_policia": [tr("Una patrulla se fija en {vehiculo}: es el de los piques de la noche, y consta como robado. ¡Te buscan!"),
                                tr("Por la radio de una patrulla: «Ese es el coche robado de las carreras ilegales». Te han reconocido.")],
}, cero=("plaza_vacia_prob", "caro_peso", "saturacion_pct", "saturacion_min", "mejoras_pct", "chatarra_precio_pct",
         "palmares_legal_pct", "palmares_ilegal_pct", "palmares_receptador_pct", "palmares_repetida_pct", "palmares_tope_pct", "palmares_tope_euros",
         "palmares_policia_pct", "palmares_reconocer_pct", "palmares_reconocer_busqueda"))


def _caro(modelo):
    return int(modelo.get("valor", 0) or 0) >= AJ("caro_valor")


def modelo_de_plaza(p, plaza, ids, mapa_id):
    """El modelo aparcado hoy en esta plaza, o None si hoy está vacía. Cambia cada día y es el mismo todo el día."""
    rng = random.Random(f"{getattr(p.j, 'semilla', 0)}-{p.dia}-plaza-{mapa_id}-{plaza['id']}")
    if rng.random() * 100 < AJ("plaza_vacia_prob"):
        return None
    pesos = [AJ("caro_peso") / 100.0 if _caro(p.modelos[i]) else 1.0 for i in ids]
    if sum(pesos) <= 0:
        pesos = [1.0] * len(ids)
    return rng.choices(ids, weights=pesos)[0]


def plaza_tapada(plaza, posiciones):
    return any(math.hypot(x - plaza["x"], y - plaza["y"]) < 5 for x, y in posiciones)


def modelo_aparcado(p, mapa, plaza):
    """Modelo que puede aparecer en una plaza de calle sin ocupar."""
    ids = [i for i in mapa.barrio(plaza["x"], plaza["y"])["vehiculos"] if i in p.modelos and p.mt_en_calle(i)] or ["utilitario"]
    return modelo_de_plaza(p, plaza, ids, mapa.id)


def _datos(j):
    d = getattr(j, "desguace", None)
    if not isinstance(d, dict):
        d = j.desguace = {}
    d.setdefault("ventas", [])                                   # [[día, modelo]] de los últimos días
    d.setdefault("hoy", {})                                      # {desguace: [día, vendidos ese día]}
    return d


def vendidos_recientes(p, modelo_id):
    d = _datos(p.j)
    desde = p.dia - AJ.entero("saturacion_dias")
    d["ventas"] = [x for x in d["ventas"] if x[0] > desde]
    return sum(1 for x in d["ventas"] if x[1] == modelo_id)


def cupo_lleno(p, l):
    dia, n = _datos(p.j)["hoy"].get(l.id, [p.dia, 0])
    return dia == p.dia and n >= AJ.entero("cupo_dia")


def robado(v):
    """Si el desguace lo paga como robado: el que no es tuyo, con papeles. Uno guardado sin la marca cuenta como tuyo."""
    return bool(getattr(v, "robado", False)) or not getattr(v, "propio", False)


def _chatarra():
    r = {}
    for linea in AJ.lista("chatarra"):
        k, _, n = str(linea).partition("=")
        try:
            r[k.strip()] = int(float(n))
        except ValueError:
            pass
    return r


def oficial(v):
    return v.modelo["id"] in {str(x).strip() for x in AJ.lista("oficiales")}


def valor(v):
    """Lo que vale el vehículo entero para el desguace: su valor de mercado o, sin él, lo que vale como chatarra."""
    n = int(v.modelo.get("valor", 0) or 0)
    if n > 0:
        return n
    if oficial(v):
        return 0
    fija = _chatarra().get(v.modelo["id"])
    if fija is not None:
        return max(0, fija)
    return int(int(v.modelo.get("precio", 0) or 0) * AJ("chatarra_precio_pct") / 100.0)


def gastado_en_mejoras(v):
    """Lo que costaron las mejoras que lleva: cada nivel se pagó al precio de su mejora por el nivel."""
    from . import sistemas
    total = 0
    for k, n in (getattr(v, "mejoras", None) or {}).items():
        if k in sistemas.MEJORAS and n:
            total += sistemas.MEJORAS[k]["precio"] * int(n) * (int(n) + 1) // 2
    return total


def precio(p, v, l=None):
    """Lo que paga el desguace `l` por este vehículo, ahora. Las carreras que ha ganado lo suben (palmares.py); los piques,
    más ante el receptador que hoy busca ese modelo en ese desguace."""
    if getattr(v, "alquilado", False):
        return 0
    estado = 0.3 + 0.7 * max(0.0, v.salud) / v.salud_max
    base = (valor(v) + gastado_en_mejoras(v) * AJ("mejoras_pct") / 100.0) * estado
    if robado(v):
        from .social_red import factor_mercado                 # en un servidor, según lo que venden todos
        base *= AJ("robado_pct") / 100.0 * factor_mercado(p, "desguace_robado")
    n = vendidos_recientes(p, v.modelo["id"])
    if n:
        base *= max(AJ("saturacion_min") / 100.0, 1.0 - n * AJ("saturacion_pct") / 100.0)
    return int(base) + p.sis.palmares.extra(v, int(base), l)


def por_que_no(v):
    """Por qué no lo compran, cuando lo que pagan es cero."""
    if getattr(v, "alquilado", False):
        return AJ.frase("frases_alquilado", modelo=v.modelo["nombre"])
    if furgon_blindado.frase_desguace(v):                     # el furgón blindado: lo que vale es lo de dentro
        return furgon_blindado.frase_desguace(v)
    if oficial(v):
        nombre = v.modelo["nombre"]
        return AJ.frase("frases_oficial", modelo=nombre[:1].lower() + nombre[1:])     # «¿Un coche patrulla?», a media frase
    return tr("Eso no lo quieren ni regalado.")


def comentario(p, v):
    """Lo que dice el del desguace si ya le han llegado otros iguales estos días; cadena vacía si no."""
    n = vendidos_recientes(p, v.modelo["id"])
    return AJ.frase("frases_saturado", modelo=v.modelo["nombre"], n=n) if n else ""


def apuntar_venta(p, l, v):
    d = _datos(p.j)
    d["ventas"].append([p.dia, v.modelo["id"]])
    dia, n = d["hoy"].get(l.id, [p.dia, 0])
    d["hoy"][l.id] = [p.dia, (n if dia == p.dia else 0) + 1]
    if robado(v):
        from .social_red import venta_mercado                  # el boletín económico del servidor
        venta_mercado(p, "desguace_robado")


def frase_lleno():
    return AJ.frase("frases_lleno")
