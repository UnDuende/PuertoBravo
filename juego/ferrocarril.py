"""Conducir el tren y el tranvía (1.8.0): maquinista, conductor de tranvía, mercancías, depósito y robo.

Hasta ahora el tren y el tranvía solo se cogían de pasajero. Ahora también se conducen:

- De maquinista o de conductor de tranvía, como trabajo legal: en la estación o en una parada eliges una salida del
  horario, llevas a los viajeros parando en cada andén y cobras al terminar, con extras por la puntualidad y por una
  marcha suave. Hace falta la licencia de conducción ferroviaria, que se saca en una academia o en la autoescuela.
- Trenes de mercancías, entre localidades o hasta la terminal del puerto: largos y pesados, cuesta más frenarlos.
- Del depósito o de las cocheras se saca un tren o un tranvía vacío, solo para conducir, sin viajeros.
- Un tren parado en la estación o un tranvía parado en su parada se roban con la F, como cualquier vehículo, y la
  policía va detrás.

La conducción es una pantalla que se juega de oído, la cabina: el tren va solo por la vía y tú llevas el manipulador
(tracción y freno), el freno de emergencia, la bocina, las puertas y la megafonía. El juego dice la estación siguiente y
a cuánto está, el límite de cada tramo, las señales, los pasos a nivel, las curvas y que llega el andén, y hay que parar
en la marca: pasarse o quedarse corto hace que los viajeros se quejen.

Todo lo que es un número, una frase, una línea, una parada, un límite, un horario, un modelo o un suceso está en los
datos (data/datos/ferrocarril.json: ferrocarril, trenes, lineas_tren y sucesos_tren), que los mods amplían con el editor.
En un servidor en línea y jugando con amigos no se conduce: el mundo se para mientras vas en la cabina.
"""
from .i18n import tr
import math
import random

import pygame

from . import ferrocarril_sucesos as SUC, mundo as M
from .ajustes import Ajustes
from .menus import Menu, Opcion

AJ = Ajustes("ferrocarril", {
    # la vía entre estaciones
    "km_escala": 30, "km_minimo": 2.5, "km_defecto": 4,
    "limite_tren": 120, "limite_mercancias": 80, "limite_tranvia": 50,
    "limite_estacion": 40, "salida_m": 400, "limite_entrada": 60, "entrada_m": 900,
    "curvas_min": 1, "curvas_max": 3, "curva_lim_min": 60, "curva_lim_max": 90, "curva_largo_min": 250, "curva_largo_max": 600,
    "pasos_min": 0, "pasos_max": 2, "senal_cada": 1800, "limite_amarillo": 60,
    "prob_rojo": 15, "rojo_min": 8, "rojo_max": 20, "topera_m": 120,
    # el tranvía
    "tranvia_curva": 15, "tranvia_curva_m": 14, "tranvia_cruce": 30, "tranvia_limite_parada": 20, "tranvia_parada_m": 40,
    "tranvia_prob_rojo": 25, "tranvia_rojo_min": 4, "tranvia_rojo_max": 10, "tranvia_paradas_min": 5, "tranvia_paradas_max": 9, "vueltas_libre": 4,
    # parar en el andén
    "tol_tren": 6, "tol_tranvia": 3, "tol_mercancias": 15, "max_tren": 40, "max_tranvia": 12, "max_mercancias": 60,
    "embarque_tren": 12, "embarque_tranvia": 6, "silbato_s": 3, "viajeros_min": 5, "viajeros_max": 40,
    # el manipulador y el freno
    "puntos": 4, "resistencia": 2, "brusco_tren": 1.1, "brusco_tranvia": 1.6, "margen_exceso": 5, "margen_freno": 15,
    # los avisos de la cabina, en metros
    "aviso_tren": 900, "aviso_cerca_tren": 300, "aviso_tranvia": 70, "aviso_cerca_tranvia": 25, "megafonia_tren": 700, "megafonia_tranvia": 60,
    "bocina_lejos": 500, "bocina_cerca": 40, "paso_oir": 450,
    # el horario y la paga
    "ofertas": 3, "espera_max": 180, "media_horario": 72, "parada_horario": 30, "parada_horario_tranvia": 16, "salida_inicial": 25,
    "puntual_s": 20, "puntual_extra": 30, "suave_extra": 20, "suave_umbral": 80, "queja_resta": 8,
    "resta_brusco": 6, "resta_emergencia": 15, "resta_exceso": 10, "multa_rojo": 150, "multa_exceso": 60, "multa_paso": 40,
    "prob_contrarreloj": 20, "contrarreloj_factor": 85, "contrarreloj_extra": 60, "reloj": 8,
    # los sucesos
    "suceso_prob": 55, "sucesos_max": 2, "animal_aviso": 700, "animal_aviso_tranvia": 70, "animal_espanta": 60, "animal_espera": 8, "mareo_espera": 20,
    "averiada_limite": 30, "averiada_radio": 200,
    # el robo
    "robo_busqueda": 3, "robo_puntos": 3, "robo_radio": 7, "robo_rojo": 60, "robo_espera": 25, "robo_policia_estacion": 50,
}, {
    "frases_megafonia": [tr("Próxima estación: {estacion}.")],
    "frases_megafonia_final": [tr("Próxima estación: {estacion}, final de trayecto.")],
    "frases_megafonia_tranvia": [tr("Próxima parada: {estacion}.")],
    "frases_anden": [tr("Tren con destino {destino}, va a efectuar su salida.")],
    "frases_anden_tranvia": [tr("Tranvía con dirección {destino}.")],
    "frases_silbato": [tr("El jefe de estación toca el silbato: vía libre, puedes salir.")],
    "frases_listo_tranvia": [tr("Puertas cerradas y semáforo en verde: puedes arrancar.")],
    "frases_bien_parado": [tr("Paras justo en la marca.")],
    "frases_corto": [tr("Te has quedado corto: faltan {metros}.")],
    "frases_pasado": [tr("Te has pasado {metros} de la marca.")],
    "frases_queja_corto": [tr("Los viajeros de la cola bajan a la grava y se quejan.")],
    "frases_queja_pasado": [tr("Los viajeros tienen que andar por el andén y protestan.")],
    "frases_perdida": [tr("Te has pasado el andén de {estacion}: los viajeros que bajaban aquí protestan.")],
    "frases_sin_parar": [tr("No has parado en {estacion}: los viajeros que esperaban se quedan en tierra.")],
    "frases_puertas_pronto": [tr("Cierras las puertas antes de que terminen de subir: alguien se queda en el andén.")],
    "frases_frenazo": [tr("¡Frenazo! Los viajeros de pie se van hacia delante.")],
    "frases_sin_megafonia": [tr("Los viajeros preguntan cuál es la próxima estación: no la has anunciado.")],
    "frases_puntual": [tr("Llegas a {estacion} a la hora.")],
    "frases_retraso": [tr("Llegas a {estacion} con {retraso} de retraso.")],
    "frases_adelanto": [tr("Llegas a {estacion} con adelanto: espera a la hora de salida.")],
    "frases_paga": [tr("Fin del servicio. Cobras {paga} euros.")],
    "frases_sin_paga": [tr("Fin del servicio. Con tantas faltas, no cobras nada.")],
    "frases_rojo_rebasado": [tr("¡Rebasas una señal en rojo! El sistema de seguridad frena el tren de golpe.")],
    "frases_exceso": [tr("Exceso de velocidad: vas a {velocidad} y el límite es {limite}.")],
    "frases_freno_seguridad": [tr("El sistema de seguridad frena: ibas muy por encima del límite.")],
    "frases_paso_sin_bocina": [tr("Cruzas el paso a nivel de {nombre} sin tocar la bocina.")],
    "nombres_paso_nivel": [tr("el camino de la vega")],
    "frases_robo_tren": [tr("Saltas a la cabina y echas al maquinista. Los viajeros bajan corriendo. El tren es tuyo, y el puesto de mando ya lo sabe.")],
    "frases_robo_tranvia": [tr("Te subes a la cabina y echas al conductor. Los viajeros salen huyendo. El tranvía es tuyo.")],
    "frases_policia_estacion": [tr("En el andén de {estacion} te espera la policía.")],
    "frases_policia_rojo": [tr("El puesto de mando te pone la señal en rojo para pararte.")],
    "frases_policia_llega": [tr("La policía llega por la vía: tienes que saltar y correr.")],
    "frases_deposito": [tr("Te dan un {modelo} vacío, sin viajeros: solo para conducir.")],
    "frases_mando_paso": [tr("Puesto de mando: autorizado a rebasar la señal averiada. Marcha con cuidado, como mucho a {limite}.")],
    "frases_mando_mareo": [tr("Puesto de mando: recibido. En {estacion} esperará una ambulancia.")],
    "frases_mando_nada": [tr("Puesto de mando: sin novedad. Sigue tu marcha.")],
    "frases_mando_robo": [tr("El puesto de mando solo te repite que pares el tren.")],
    "frases_topera": [tr("¡Chocas contra la topera del final de la vía!")],
    "cargas": [tr("contenedores")],
    "avisos_estacion_tren": ["3000", "1500", "800", "400", "200", "100", "50", "25", "10"],
    "avisos_estacion_tranvia": ["150", "80", "40", "20", "10"],
}, cero=("pasos_min", "pasos_max", "curvas_min", "curvas_max", "prob_rojo", "tranvia_prob_rojo", "puntual_extra", "suave_extra", "queja_resta", "resta_brusco", "resta_emergencia",
         "resta_exceso", "multa_rojo", "multa_exceso", "multa_paso", "prob_contrarreloj", "contrarreloj_extra", "suceso_prob", "sucesos_max", "animal_espanta", "mareo_espera",
         "robo_rojo", "robo_policia_estacion", "robo_puntos", "viajeros_min", "resistencia", "salida_inicial", "reloj"))

# Lo que se conduce, y cómo: lo que diga la sección «trenes» de los datos. Esto es solo la copia de serie, por si falta.
MODELOS_SERIE = [
    {"id": "regional", "nombre": tr("Tren regional eléctrico"), "tipo": "tren", "vel_max": 120, "acel": 0.8, "freno": 1.0, "emergencia": 1.5, "largo": 75, "toneladas": 160, "plazas": 220,
     "motor": "tranvia", "tono": 0.7, "rodar": "tren", "bocina": "tren_silbato"},
    {"id": "tranvia", "nombre": tr("Tranvía articulado"), "tipo": "tranvia", "vel_max": 50, "acel": 1.1, "freno": 1.3, "emergencia": 2.6, "largo": 30, "toneladas": 40, "plazas": 180,
     "motor": "tranvia", "tono": 1.0, "rodar": "tren", "bocina": "tranvia_campana"},
    {"id": "mercancias", "nombre": tr("Tren de mercancías"), "tipo": "mercancias", "vel_max": 90, "acel": 0.25, "freno": 0.45, "emergencia": 0.8, "largo": 420, "toneladas": 1400, "plazas": 0,
     "motor": "motor_locomotora", "tono": 1.0, "rodar": "tren", "bocina": "tren_silbato"},
]
TIPOS_MODELO = ("tren", "tranvia", "mercancias")
TIPOS_LINEA = ("pasajeros", "mercancias", "tranvia")
TIPOS_SUCESO = ("animal", "mareo", "senal_averiada", "retraso") + SUC.TIPOS        # los últimos, en ferrocarril_sucesos.py
MODELO_DE_LINEA = {"pasajeros": "tren", "mercancias": "mercancias", "tranvia": "tranvia"}
TITULO = "ferroviario"           # la licencia que piden las líneas que no dicen otra
MODELOS = {}
LINEAS = []
SUCESOS = []

# Los botones del mando en la cabina: cada uno manda la tecla que hace lo mismo con el teclado.
K = pygame
BOTONES = {"a": K.K_RETURN, "b": K.K_ESCAPE, "start": K.K_ESCAPE, "x": K.K_h, "y": K.K_p, "lb": K.K_HOME, "rb": K.K_a, "back": K.K_F1,
           "rt": K.K_UP, "lt": K.K_DOWN, "arriba": K.K_UP, "abajo": K.K_DOWN, "izquierda": K.K_TAB, "derecha": K.K_w, "l3": K.K_SPACE, "r3": K.K_t, "misc": K.K_t,
           "touchpad": K.K_TAB}


def _num(d, k, serie):
    try:
        return float(d.get(k, serie))
    except (TypeError, ValueError):
        return float(serie)


def _modelo(x, serie):
    """Un modelo de los datos, con lo que falte o venga mal sacado del de serie de su tipo."""
    tipo = x.get("tipo") if x.get("tipo") in TIPOS_MODELO else serie["tipo"]
    return {"id": str(x["id"]), "nombre": str(x.get("nombre") or serie["nombre"]), "tipo": tipo,
            "vel_max": max(10.0, min(400.0, _num(x, "vel_max", serie["vel_max"]))), "acel": max(0.05, min(5.0, _num(x, "acel", serie["acel"]))),
            "freno": max(0.1, min(5.0, _num(x, "freno", serie["freno"]))), "emergencia": max(0.2, min(8.0, _num(x, "emergencia", serie["emergencia"]))),
            "largo": max(10.0, min(2000.0, _num(x, "largo", serie["largo"]))), "toneladas": max(1.0, _num(x, "toneladas", serie["toneladas"])),
            "plazas": max(0, int(_num(x, "plazas", serie["plazas"]))), "motor": str(x.get("motor") or serie["motor"]), "tono": max(0.2, min(3.0, _num(x, "tono", serie["tono"]))),
            "rodar": str(x.get("rodar") or serie["rodar"]), "bocina": str(x.get("bocina") or serie["bocina"]), "desc": str(x.get("desc", ""))}


def configurar(datos):
    MODELOS.clear()
    for x in MODELOS_SERIE:
        MODELOS[x["id"]] = _modelo(x, x)
    for x in datos.get("trenes") or []:
        if isinstance(x, dict) and x.get("id"):
            serie = MODELOS.get(str(x["id"])) or modelo_de_tipo(x.get("tipo", "tren"))
            MODELOS[str(x["id"])] = _modelo(x, serie)
    LINEAS[:] = [x for x in (datos.get("lineas_tren") or []) if isinstance(x, dict) and x.get("id")]
    SUCESOS[:] = [x for x in (datos.get("sucesos_tren") or []) if isinstance(x, dict) and x.get("id") and x.get("tipo") in TIPOS_SUCESO]


def modelo_de_tipo(tipo):
    serie = next((m for m in MODELOS_SERIE if m["tipo"] == tipo), MODELOS_SERIE[0])
    return MODELOS.get(serie["id"]) or _modelo(serie, serie)


def modelo_de(linea):
    tipo = MODELO_DE_LINEA.get(linea.get("tipo", "pasajeros"), "tren")
    m = MODELOS.get(str(linea.get("modelo") or ""))
    return m if m is not None else modelo_de_tipo(tipo)


# ====================================================================== textos
def metros_txt(d):
    d = max(0.0, d)
    if d >= 1000:
        km = round(d / 100.0) / 10.0
        return (tr("{km} kilómetros").format(km=str(km).replace(".0", "").replace(".", ","))) if km != 1 else tr("1 kilómetro")
    return M.metros(round(d / 10.0) * 10 if d >= 100 else d)


def dur_txt(seg):
    seg = int(round(abs(seg)))
    m, s = divmod(seg, 60)
    if m and s:
        return (tr("1 minuto") if m == 1 else tr("{m} minutos").format(m=m)) + tr(" y ") + (tr("1 segundo") if s == 1 else tr("{s} segundos").format(s=s))
    if m:
        return tr("1 minuto") if m == 1 else tr("{m} minutos").format(m=m)
    return tr("1 segundo") if s == 1 else tr("{s} segundos").format(s=s)


def hora_txt(minutos):
    minutos = int(round(minutos)) % 1440
    return f"{minutos // 60}:{minutos % 60:02d}"


def _hora(txt):
    """«14:30» en minutos desde medianoche, o None."""
    try:
        h, m = str(txt).strip().split(":")
        h, m = int(h), int(m)
        return h * 60 + m if 0 <= h < 24 and 0 <= m < 60 else None
    except (ValueError, AttributeError):
        return None


def salidas(linea):
    """Las horas de salida de un día, en minutos: las que diga la línea, o una cada tantos minutos entre dos horas."""
    horas = sorted({h for h in (_hora(x) for x in (linea.get("salidas") or [])) if h is not None})
    if horas:
        return horas
    cada = max(5, int(_num(linea, "cada", 30)))
    desde, hasta = _hora(linea.get("desde", "6:00")), _hora(linea.get("hasta", "23:00"))
    desde = 360 if desde is None else desde
    hasta = 1380 if hasta is None else hasta
    return list(range(desde, max(desde, hasta) + 1, cada))


def proximas(linea, ahora, n):
    """Las próximas n salidas desde ahora (en minutos; las de mañana, sumando un día)."""
    hoy = salidas(linea)
    out = [h for h in hoy if h >= ahora - 1] + [h + 1440 for h in hoy]
    return out[:max(1, n)]


# ====================================================================== líneas y estaciones
def estacion(p, mapa_id):
    m = p.mapas.get(mapa_id)
    return next((l for l in m.lugares.values() if l.tipo == "tren"), None) if m is not None else None


def camino_tierra(p, origen, destino):
    """Las localidades por las que pasa la vía de una a otra, por tierra, con las dos puntas. None si no se llega."""
    def vecinos(mid):
        m = p.mapas.get(mid)
        if m is None or m.tipo == "mar":
            return []
        return sorted({l.get("a_mapa") for l in m.lugares.values() if l.tipo == "salida" and not l.get("a_pie") and l.get("a_mapa") in p.mapas and p.mapas[l.get("a_mapa")].tipo != "mar"})
    previo, cola = {origen: None}, [origen]
    while cola:
        mid = cola.pop(0)
        if mid == destino:
            out = []
            while mid is not None:
                out.append(mid)
                mid = previo[mid]
            return out[::-1]
        for v in vecinos(mid):
            if v not in previo:
                previo[v] = mid
                cola.append(v)
    return None


def _automaticas(p, tipo, mapa_id):
    """Una localidad de un mod con estación o con tranvía, pero sin línea en los datos: el juego le pone las suyas."""
    m = p.mapas.get(mapa_id)
    if m is None:
        return []
    if tipo == "tranvia":
        return [{"id": "auto_tranvia_" + mapa_id, "nombre": tr("Línea de tranvía de {nombre}").format(nombre=m.nombre), "tipo": "tranvia", "mapa": mapa_id}] if getattr(m, "via_largo", 0) > 0 else []
    if tipo != "pasajeros" or estacion(p, mapa_id) is None:
        return []
    out = []
    for otro in sorted(p.mapas):
        if otro == mapa_id or estacion(p, otro) is None:
            continue
        camino = camino_tierra(p, mapa_id, otro)
        if camino and all(estacion(p, x) is not None for x in camino):
            out.append({"id": "auto_" + mapa_id + "_" + otro, "nombre": tr("Regional de {a} a {b}").format(a=m.nombre, b=p.mapas[otro].nombre), "tipo": "pasajeros",
                        "paradas": [{"mapa": x} for x in camino]})
    return out


def paradas_validas(p, linea):
    """Las paradas de una línea de tren que existen y tienen estación (o el lugar en el que acaba la línea)."""
    out = []
    for x in linea.get("paradas") or []:
        if not isinstance(x, dict) or x.get("mapa") not in p.mapas:
            continue
        if estacion(p, x["mapa"]) is None and not (x.get("lugar") and x["lugar"] in p.mapas[x["mapa"]].lugares_todos):
            continue
        out.append(x)
    return out


def lineas(p, tipo, mapa_id):
    """Las líneas de ese tipo que pasan por esa localidad. Si los datos no traen ninguna, las que se pone el juego."""
    out = []
    for x in LINEAS:
        if x.get("tipo", "pasajeros") != tipo:
            continue
        if tipo == "tranvia":
            if x.get("mapa") == mapa_id:
                out.append(x)
        elif any(pp.get("mapa") == mapa_id for pp in paradas_validas(p, x)):
            out.append(x)
    if not out and tipo in ("pasajeros", "tranvia") and not any(x.get("tipo", "pasajeros") == tipo and (x.get("mapa") == mapa_id or any(pp.get("mapa") == mapa_id for pp in x.get("paradas") or [] if isinstance(pp, dict))) for x in LINEAS):
        out = _automaticas(p, tipo, mapa_id)
    return out


def sentidos(p, linea, mapa_id):
    """Los recorridos posibles de una línea de tren desde esa localidad: hacia una punta y hacia la otra."""
    pp = paradas_validas(p, linea)
    idx = [k for k, x in enumerate(pp) if x["mapa"] == mapa_id]
    if not idx:
        return []
    i = idx[0]
    out = []
    if i < len(pp) - 1:
        out.append(pp[i:])
    if i > 0 and not linea.get("solo_ida"):
        out.append(pp[i::-1])
    return out


def _tramo(p, linea, a, b):
    """Kilómetros y límite del tramo entre dos paradas seguidas de una línea: lo que diga la parada que va después en los datos."""
    pp = linea.get("paradas") or []
    km, lim = None, None
    for k in range(1, len(pp)):
        x, y = pp[k - 1], pp[k]
        if isinstance(x, dict) and isinstance(y, dict) and {x.get("mapa"), y.get("mapa")} == {a, b}:
            km = y.get("km")
            lim = y.get("limite")
            break
    if not isinstance(km, (int, float)) or isinstance(km, bool) or km <= 0:
        sal = next((l for l in p.mapas[a].lugares.values() if l.tipo == "salida" and not l.get("a_pie") and l.get("a_mapa") == b), None) if a in p.mapas else None
        km = _num(sal.d, "km", 20) * AJ("km_escala") / 100.0 if sal is not None else AJ("km_defecto")
    lim = lim if isinstance(lim, (int, float)) and not isinstance(lim, bool) and lim > 0 else None
    return max(AJ("km_minimo"), float(km)), lim


def nombre_parada(p, x):
    if x.get("nombre"):
        return str(x["nombre"])
    if x.get("lugar") and x["lugar"] in p.mapas[x["mapa"]].lugares_todos:
        return p.mapas[x["mapa"]].lugares_todos[x["lugar"]].nombre
    e = estacion(p, x["mapa"])
    return e.nombre if e is not None else p.mapas[x["mapa"]].nombre


def lugar_parada(p, x):
    if x.get("lugar") and x["lugar"] in p.mapas[x["mapa"]].lugares_todos:
        return p.mapas[x["mapa"]].lugares_todos[x["lugar"]]
    return estacion(p, x["mapa"])


# ====================================================================== el recorrido
def _limite_base(linea, modelo):
    tipo = linea.get("tipo", "pasajeros")
    serie = AJ("limite_tranvia") if tipo == "tranvia" else AJ("limite_mercancias") if tipo == "mercancias" else AJ("limite_tren")
    return min(modelo["vel_max"], _num(linea, "limite", serie))


def _senal(s, tipo, estado="verde", nombre=""):
    return {"s": s, "tipo": tipo, "estado": estado, "t_rojo": None, "activa": False, "policia": False, "permiso": False, "nombre": nombre, "avisos": set(), "pasada": False}


def _repartir(rng, a, b, n):
    """n puntos al azar entre a y b, cada uno en su trozo, para que no se amontonen."""
    if n <= 0 or b - a < 100:
        return []
    paso = (b - a) / n
    return [a + paso * k + rng.uniform(0.15, 0.85) * paso for k in range(n)]


def recorrido_tren(p, linea, ruta, modo, rng):
    """El recorrido de un tren de una estación a otra, pasando por las de en medio: dónde está cada cosa, en metros desde la salida."""
    modelo = modelo_de(linea)
    mercancias = linea.get("tipo") == "mercancias"
    base = _limite_base(linea, modelo)
    R = {"tranvia": False, "circular": False, "paradas": [], "zonas": [], "curvas": [], "pasos": [], "senales": [], "largo": 0.0, "modelo": modelo}
    s = 0.0
    nombres_pn = list(AJ.lista("nombres_paso_nivel"))
    rng.shuffle(nombres_pn)
    para_todas = bool(linea.get("para_en_todas", not mercancias))
    for k, x in enumerate(ruta):
        if k > 0:
            km, lim = _tramo(p, linea, ruta[k - 1]["mapa"], x["mapa"])
            lim = min(base, lim) if lim else base
            largo = km * 1000.0
            a, b = s, s + largo
            R["zonas"].append((a, b, lim, "tramo"))
            R["zonas"].append((a, a + AJ("salida_m"), min(lim, AJ("limite_estacion")), "salida"))
            R["zonas"].append((b - AJ("entrada_m"), b, min(lim, AJ("limite_entrada")), "entrada"))
            libre_a, libre_b = a + AJ("salida_m") + 200, b - AJ("entrada_m") - 200
            n_curvas = rng.randint(AJ.entero("curvas_min"), max(AJ.entero("curvas_min"), AJ.entero("curvas_max")))
            for c in _repartir(rng, libre_a, libre_b, n_curvas):
                largo_c = AJ.entre("curva_largo_min", "curva_largo_max", rng)
                lim_c = min(lim, round(AJ.entre("curva_lim_min", "curva_lim_max", rng) / 5.0) * 5)
                R["curvas"].append({"s0": c - largo_c / 2, "s1": c + largo_c / 2, "lim": lim_c, "lado": rng.choice(("izquierda", "derecha")), "avisos": set()})
                R["zonas"].append((c - largo_c / 2, c + largo_c / 2, lim_c, "curva"))
            n_pasos = rng.randint(AJ.entero("pasos_min"), max(AJ.entero("pasos_min"), AJ.entero("pasos_max")))
            for c in _repartir(rng, libre_a, libre_b, n_pasos):
                if any(cu["s0"] - 60 < c < cu["s1"] + 60 for cu in R["curvas"]):
                    continue
                nombre = nombres_pn.pop() if nombres_pn else tr("un camino")
                R["pasos"].append({"s": c, "nombre": nombre, "bocina": False, "avisos": set(), "pasado": False})
            # señales: de bloqueo a lo largo del tramo, y la de entrada antes de la estación
            n_bloq = int((libre_b - libre_a) // max(300.0, AJ("senal_cada")))
            for j in range(1, n_bloq + 1):
                R["senales"].append(_senal(libre_a + (libre_b - libre_a) * j / (n_bloq + 1), "bloqueo"))
            R["senales"].append(_senal(b - AJ("entrada_m") - 100, "entrada"))
            s = b
        para = k == len(ruta) - 1 or (k == 0) or para_todas
        R["paradas"].append({"s": s, "nombre": nombre_parada(p, x), "mapa": x["mapa"], "lugar": lugar_parada(p, x), "para": para and modo == "trabajo",
                             "hecha": k == 0, "prevista": 0.0, "salida": 0.0, "retraso": None, "policia": False, "extra": 0.0, "mareo": False, "avisos": set()})
    R["largo"] = s
    # la señal de salida de cada estación en la que se para, al final del andén
    tol_max = AJ("max_mercancias") if mercancias else AJ("max_tren")
    for k, st in enumerate(R["paradas"][:-1]):
        if st["para"] or k == 0:
            R["senales"].append(_senal(st["s"] + tol_max + 10, "salida", "rojo" if modo == "trabajo" else "verde", nombre=st["nombre"]))
    _colores(R, rng, modo, AJ("prob_rojo"), AJ.entre("rojo_min", "rojo_max", rng))
    return R


def recorrido_tranvia(p, linea, s_ini, n, modo, rng):
    """El recorrido de un tranvía por la línea de la ciudad, desde un punto de la vía: n paradas, o unas vueltas enteras."""
    m = p.mundo
    modelo = modelo_de(linea)
    base = _limite_base(linea, modelo)
    largo_via = m.via_largo
    R = {"tranvia": True, "circular": n is None, "paradas": [], "zonas": [], "curvas": [], "pasos": [], "senales": [], "largo": 0.0, "modelo": modelo, "via0": s_ini}
    rel = lambda s: (s - s_ini) % largo_via            # noqa: E731
    marcas = sorted(((rel(s), m.lugares_todos.get(lid)) for lid, s in m._via_de_parada.items() if m.lugares_todos.get(lid) is not None), key=lambda e: e[0])
    inicio = None                                      # la parada en la que se empieza, si se empieza en una
    for r, l in marcas:
        if r < 1.0 or r > largo_via - 1.0:
            inicio = l
            break
    marcas = [(r, l) for r, l in marcas if 1.0 <= r <= largo_via - 1.0]
    vueltas = AJ.entero("vueltas_libre") if n is None else 1 + (n - 1) // max(1, len(marcas) + 1)
    lista = []
    for v in range(vueltas + 1):
        for r, l in marcas:
            lista.append((r + v * largo_via, l))
        if inicio is not None:
            lista.append((largo_via * (v + 1), inicio))  # la parada de salida, al dar la vuelta
    if n is None:
        lista = [(r, l) for r, l in lista if r <= vueltas * largo_via + 1]
    else:
        lista = lista[:max(1, n)]
    largo = lista[-1][0] if lista else largo_via
    nombre_ini = inicio.nombre if inicio is not None else tr("la cochera")
    R["paradas"].append({"s": 0.0, "nombre": nombre_ini, "mapa": m.id, "lugar": inicio, "para": modo == "trabajo", "hecha": True, "prevista": 0.0, "salida": 0.0,
                         "retraso": None, "policia": False, "extra": 0.0, "mareo": False, "avisos": set()})
    for r, l in lista:
        R["paradas"].append({"s": r, "nombre": l.nombre, "mapa": m.id, "lugar": l, "para": modo == "trabajo", "hecha": False, "prevista": 0.0, "salida": 0.0,
                             "retraso": None, "policia": False, "extra": 0.0, "mareo": False, "avisos": set()})
    R["zonas"].append((0.0, largo + 1000.0, base, "tramo"))
    ruta, cum, nodos = m.via_ruta, m.via_cum, m.via_nodos
    nn = len(ruta)
    for v in range(int(largo // largo_via) + 2):
        for k in range(nn):
            sk = rel(cum[k]) + v * largo_via
            if sk <= 0.5 or sk > largo + 1:
                continue
            (xa, ya), (xb, yb), (xc, yc) = ruta[(k - 1) % nn], ruta[k], ruta[(k + 1) % nn]
            d1, d2 = (xb - xa, yb - ya), (xc - xb, yc - yb)
            i, j = nodos[k]
            if (d1[0] == 0) != (d2[0] == 0):                         # cambia de calle a avenida, o al revés: una curva
                cruz = d1[0] * d2[1] - d1[1] * d2[0]
                hacia = m.calles[j] if d2[1] == 0 else m.avenidas[i]
                c = AJ("tranvia_curva_m")
                R["curvas"].append({"s0": sk - c, "s1": sk + c, "lim": min(base, AJ("tranvia_curva")), "lado": "izquierda" if cruz > 0 else "derecha", "avisos": set(), "hacia": hacia})
                R["zonas"].append((sk - c, sk + c, min(base, AJ("tranvia_curva")), "curva"))
            else:
                cruza = m.avenidas[i] if d2[1] == 0 else m.calles[j]
                sc = sk + 12.0
                R["zonas"].append((sc - 25.0, sc + 5.0, min(base, AJ("tranvia_cruce")), "cruce"))
                R["senales"].append(_senal(sc, "semaforo", nombre=cruza))
    for st in R["paradas"][1:]:
        R["zonas"].append((st["s"] - AJ("tranvia_parada_m"), st["s"] + 2.0, min(base, AJ("tranvia_limite_parada")), "parada"))
    R["largo"] = largo
    _colores(R, rng, modo, AJ("tranvia_prob_rojo"), AJ.entre("tranvia_rojo_min", "tranvia_rojo_max", rng), tranvia=True)
    return R


def _colores(R, rng, modo, prob, t_rojo, tranvia=False):
    """El color con que se encuentra cada señal: algunas en rojo un rato (otro tren en el tramo), la anterior a una roja
    en amarillo, la de entrada a una estación en la que se para en amarillo. Robando, el puesto de mando pone rojas."""
    R["senales"].sort(key=lambda x: x["s"])
    paradas_s = [st["s"] for st in R["paradas"] if st["para"]]
    for k, sg in enumerate(R["senales"]):
        if sg["tipo"] == "salida":
            continue
        if modo == "robo" and rng.random() * 100 < AJ("robo_rojo"):
            sg.update(estado="rojo", policia=True)
            continue
        if rng.random() * 100 < prob:
            sg.update(estado="rojo", t_rojo=t_rojo * rng.uniform(0.7, 1.3))
        elif sg["tipo"] == "entrada" and any(0 < ps - sg["s"] < 2000 for ps in paradas_s):
            sg["estado"] = "amarillo"
    for k in range(len(R["senales"]) - 1):
        a, b = R["senales"][k], R["senales"][k + 1]
        if b["estado"] == "rojo" and a["estado"] == "verde" and a["tipo"] != "salida" and 0 < b["s"] - a["s"] < (400 if tranvia else 3000):
            a["estado"] = "amarillo"


def plan_sucesos(R, tipo_linea, modo, rng, cfg):
    """Lo que va a pasar en el trayecto, sorteado entre los sucesos de los datos que valen para esta línea y las opciones."""
    con_viajeros = modo == "trabajo" and tipo_linea != "mercancias"
    vale = []
    for x in SUCESOS:
        if not x.get({"pasajeros": "en_tren", "mercancias": "en_mercancias", "tranvia": "en_tranvia"}[tipo_linea], True):
            continue
        if x["tipo"] in ("mareo", "retraso") and not con_viajeros or not SUC.vale(x, cfg, con_viajeros):
            continue
        vale.append(x)
    out = []
    largo = R["largo"]
    if not vale or largo < 200:
        return out
    maximo, prob = SUC.cuantos(cfg, AJ.entero("sucesos_max"), AJ("suceso_prob"))
    for _ in range(maximo):
        if rng.random() * 100 >= prob:
            continue
        pesos = [max(0.0, _num(x, "peso", 10)) for x in vale]
        if sum(pesos) <= 0:
            break
        x = rng.choices(vale, weights=pesos)[0]
        s = rng.uniform(0.2, 0.8) * largo
        e = {"def": x, "tipo": x["tipo"], "s": s, "estado": "espera"}
        if x["tipo"] == "animal":
            nombres = [str(a) for a in x.get("animales") or [] if str(a).strip()] or [tr("un animal")]
            e["animal"] = rng.choice(nombres)
            e["s_obs"] = s + (AJ("animal_aviso_tranvia") if R["tranvia"] else AJ("animal_aviso"))
            if any(abs(st["s"] - e["s_obs"]) < 80 for st in R["paradas"]):
                continue
        elif x["tipo"] == "senal_averiada":
            sg = next((sg for sg in R["senales"] if sg["s"] > s and sg["tipo"] in ("bloqueo", "entrada", "semaforo") and not sg["policia"]), None)
            if sg is None:
                continue
            sg.update(estado="averiada", t_rojo=None)
            e["senal"] = sg
        elif x["tipo"] in SUC.TIPOS:
            if not SUC.preparar(e, R, out, rng):
                continue
        elif x["tipo"] == "retraso":
            st = next((st for st in R["paradas"][1:-1] if st["s"] > s and st["para"]), None)
            if st is None:
                continue
            st["extra"] += max(1.0, _num(x, "segundos", 25))
            e["parada"] = st
        out.append(e)
    return out


def horario(R, modelo, factor=1.0):
    """Las horas previstas de llegada y de salida de cada parada, en segundos desde que empieza el servicio."""
    t = AJ("salida_inicial")
    P = R["paradas"]
    P[0]["salida"] = t
    dwell = AJ("parada_horario_tranvia") if R["tranvia"] else AJ("parada_horario")
    for k in range(1, len(P)):
        a, b = P[k - 1]["s"], P[k]["s"]
        recorrido = 0.0
        pasos = max(1, int((b - a) // 50))
        for j in range(pasos):
            x = a + (b - a) * (j + 0.5) / pasos
            lim = min([z[2] for z in R["zonas"] if z[0] <= x < z[1]] or [modelo["vel_max"]])
            recorrido += (b - a) / pasos / max(1.5, lim / 3.6 * AJ("media_horario") / 100.0)
        t += recorrido * factor
        P[k]["prevista"] = t
        t += dwell if P[k]["para"] else 0.0
        P[k]["salida"] = t


# ====================================================================== la cabina
ESTADO_TXT = {"verde": tr("en verde"), "amarillo": tr("en amarillo"), "rojo": tr("en rojo"), "averiada": tr("apagada: está averiada")}
LADO_TXT = {"izquierda": tr("izquierda"), "derecha": tr("derecha")}
TONO_SENAL = {"verde": 1.25, "amarillo": 1.0, "rojo": 0.75, "averiada": 0.6}
NOMBRE_TRABAJO = {"maquinista": tr("maquinista"), "tranviario": tr("conductor[|a] de tranvía"), "mercancias": tr("maquinista de mercancías")}


class Cabina:
    """La cabina de un tren o de un tranvía. Se abre parado en el andén de salida."""
    pausa_mundo = True
    botones_mando = BOTONES
    metros_txt = staticmethod(metros_txt)

    def __init__(self, p, servicio):
        self.p, self.app = p, p.app
        self.sv = servicio
        self.modo = servicio["modo"]                   # trabajo, deposito o robo
        self.linea = servicio["linea"]
        self.tipo_linea = self.linea.get("tipo", "pasajeros")
        self.R = servicio["R"]
        self.mod = self.R["modelo"]
        self.tranvia = self.R["tranvia"]
        self.mercancias = self.tipo_linea == "mercancias"
        self.viajeros = self.modo == "trabajo" and not self.mercancias
        self.rng = servicio.get("rng") or random.Random()
        self.sucesos = servicio.get("sucesos", [])
        self.vivos = SUC.Vivos(self)
        self.largo = self.mod["largo"]
        self.vmax = self.mod["vel_max"] / 3.6
        tipo = "tranvia" if self.tranvia else "mercancias" if self.mercancias else "tren"
        self.tol, self.maxi = AJ("tol_" + tipo), AJ("max_" + tipo)
        self.aviso, self.aviso_cerca = (AJ("aviso_tranvia"), AJ("aviso_cerca_tranvia")) if self.tranvia else (AJ("aviso_tren"), AJ("aviso_cerca_tren"))
        self.umbral_brusco = AJ("brusco_tranvia") if self.tranvia else AJ("brusco_tren")
        self.N = max(1, AJ.entero("puntos"))
        self.s = 0.0
        self.v = 0.0
        self.mando = 0
        self.emergencia = False
        self.seguridad = False           # el sistema de seguridad está frenando
        self.t = 0.0
        self.k = 1                       # la próxima parada
        self.en_anden = True             # parado en el andén de la parada k-1 (o la k, al llegar)
        self.anden = self.R["paradas"][0]
        self.puertas = self.viajeros
        self.t_embarque = (AJ("embarque_tranvia") if self.tranvia else AJ("embarque_tren")) if self.viajeros else 0.0
        self.t_silbato = None
        self.anunciada = False
        self.sin_anuncio_dicho = False
        self.amarillo_hasta = 0.0
        self.averiada_hasta = 0.0
        self.a_bordo = self.rng.randint(AJ.entero("viajeros_min"), max(AJ.entero("viajeros_min"), AJ.entero("viajeros_max"))) if self.viajeros else 0
        self.quejas = 0
        self.suavidad = 100.0
        self.multas = 0
        self.faltas = []
        self.puntuales = 0
        self.llegadas = 0
        self.brusco = False
        self.exceso = False
        self.t_alarma = 0.0
        self.t_rojo_parado = 0.0
        self.ultimo = ""
        self.hecho = False
        self.terminando = None
        self.canales = []
        self.motor = self.rodar = self.freno_c = self.paso_c = None
        self.s_previa = 0.0
        self.v_previa = 0.0
        self.dichos = set()
        lista = AJ.lista("avisos_estacion_tranvia" if self.tranvia else "avisos_estacion_tren")
        self.umbrales_est = sorted({float(x) for x in lista if _es_num(x)}, reverse=True) or [100.0, 50.0, 10.0]
        self._parado = True
        if self.modo == "robo":
            for st in self.R["paradas"][1:]:
                st["policia"] = self.rng.random() * 100 < AJ("robo_policia_estacion")
        if self.modo == "trabajo" and not self.viajeros:
            self.t_silbato = max(AJ("silbato_s"), self.R["paradas"][0]["salida"])      # un mercancías: sale en cuanto se lo autorizan

    # ------------------------------------------------------------- hablar y sonar
    def decir(self, texto, interrumpir=False):
        if texto:
            self.p.decir(_mayus(texto), interrumpir)

    def aviso_importante(self, texto):
        self.ultimo = _mayus(texto)
        self.decir(texto)

    def _k(self, key, nombre):
        return self.app.mando.boton_pantalla(key, nombre, BOTONES)

    def que_es(self):
        return tr("el tranvía") if self.tranvia else tr("el tren")

    def al_entrar(self):
        if self.motor is not None:
            return
        app = self.app
        self.motor = app.son(self.mod["motor"], bucle=True, vol=0.12, tono=self.mod["tono"] * 0.55)
        self.rodar = app.son(self.mod["rodar"], bucle=True, vol=0.0, tono=0.5)
        self.freno_c = app.son("freno_tren", bucle=True, vol=0.0)
        self.canales = [self.motor, self.rodar, self.freno_c]
        P = self.R["paradas"]
        destino = P[-1]["nombre"]
        k = self._k
        if self.modo == "trabajo":
            que = (tr("Mercancías: {carga}. ").format(carga=self.sv.get("carga", "")) if self.mercancias else "")
            texto = (tr("Estás en la cabina de {modelo}, en {origen}. {que}Destino, {destino}: {n}, {km}. ").format(
                modelo=self.mod["nombre"], origen=P[0]["nombre"], que=que, destino=destino, n=_paradas_txt(len(P) - 1), km=metros_txt(self.R["largo"]))
                + (tr("Servicio contra el reloj: el horario está apretado y, si llegas a tiempo a todas, cobras un extra. ") if self.sv.get("contrarreloj") else ""))
            if self.viajeros:
                texto += tr("Las puertas están abiertas y suben {n} viajeros. Cuando acaben, ciérralas con {p}; el jefe de estación tocará el silbato a la hora de salida, y entonces puedes arrancar. ").format(
                    n=self.a_bordo, p=k(pygame.K_p, tr("la P"))) if not self.tranvia else tr("Las puertas están abiertas y suben {n} viajeros. Cuando acaben, ciérralas con {p} y arranca. ").format(
                    n=self.a_bordo, p=k(pygame.K_p, tr("la P")))
            else:
                texto += tr("La señal de salida se abrirá en cuanto estés list[o|a]. ")
        elif self.modo == "deposito":
            texto = AJ.frase("frases_deposito", modelo=self.mod["nombre"]) + " " + (
                tr("Das vueltas a la línea, sin paradas obligatorias. Para bajarte, para y pulsa {esc}. ").format(esc=k(pygame.K_ESCAPE, tr("Escape"))) if self.R["circular"] else
                tr("Vas hasta {destino}, {km}. ").format(destino=destino, km=metros_txt(self.R["largo"])))
        else:
            texto = AJ.frase("frases_robo_tranvia" if self.tranvia else "frases_robo_tren") + " " + (
                tr("Va hacia {destino}. ").format(destino=destino) if not self.R["circular"] else "")
        texto += tr("Flecha arriba da tracción y flecha abajo frena, un punto cada vez. {f1} lo explica todo.").format(f1=k(pygame.K_F1, "F1"))
        from . import genero
        self.decir(genero.resolver(texto))
        if self.R["senales"] and self.R["senales"][0]["tipo"] == "salida" and self.R["senales"][0]["estado"] == "verde":
            self.app.son("aviso_senal", vol=0.5, tono=TONO_SENAL["verde"])

    def cerrado(self):
        if not self.hecho:                                    # si algo cierra la cabina por fuera, te bajas donde estés
            self._terminar("fuera", cerrar=False)

    def _callar(self):
        for c in self.canales + [self.paso_c]:
            if c is not None:
                c.parar()
        self.canales = []
        self.paso_c = None
        self.vivos.callar()

    # ------------------------------------------------------------- lo que se pregunta
    def v_kmh(self):
        return self.v * 3.6

    def limite(self, s=None):
        """El límite que vale ahora, en kilómetros por hora: el más bajo de lo que ocupa el tren, de la cabeza a la cola."""
        s = self.s if s is None else s
        cola = s - self.largo
        lim = self.mod["vel_max"]
        for a, b, l, _ in self.R["zonas"]:
            if a < s + 0.01 and b > cola:
                lim = min(lim, l)
        if s < self.amarillo_hasta:
            lim = min(lim, AJ("limite_amarillo"))
        if s < self.averiada_hasta:
            lim = min(lim, AJ("averiada_limite"))
        return lim

    def proxima(self):
        P = self.R["paradas"]
        return P[self.k] if self.k < len(P) else None

    def proxima_para(self):
        return next((st for st in self.R["paradas"][self.k:] if st["para"]), None)

    def mando_txt(self):
        if self.emergencia:
            return tr("freno de emergencia")
        if self.mando > 0:
            return tr("tracción {n} de {N}").format(n=self.mando, N=self.N)
        if self.mando < 0:
            return tr("freno {n} de {N}").format(n=-self.mando, N=self.N)
        return tr("neutro")

    def horario_txt(self):
        """Cómo vas de horario: lo que dice el reloj frente a lo previsto en este punto del trayecto."""
        P = self.R["paradas"]
        if self.modo != "trabajo" or self.k >= len(P):
            return ""
        a, b = P[self.k - 1], P[self.k]
        tramo = max(1.0, b["s"] - a["s"])
        f = max(0.0, min(1.0, (self.s - a["s"]) / tramo))
        previsto = a["salida"] + (b["prevista"] - a["salida"]) * f
        dif = self.t - previsto
        if abs(dif) <= AJ("puntual_s"):
            return tr("Vas a la hora.")
        return tr("Vas {d} retrasad[o|a].").format(d=dur_txt(dif)) if dif > 0 else tr("Vas {d} adelantad[o|a].").format(d=dur_txt(dif))

    def estado_txt(self):
        st = self.proxima()
        t = tr("{v} kilómetros por hora; límite, {lim}. Manipulador en {m}.").format(v=int(round(self.v_kmh())), lim=int(self.limite()), m=self.mando_txt())
        if st is not None:
            d = st["s"] - self.s
            t += " " + (tr("Estás en el andén de {nombre}.").format(nombre=st["nombre"]) if self.en_anden and abs(d) <= self.maxi else
                        tr("Próxima parada: {nombre}, a {d}.").format(nombre=st["nombre"], d=metros_txt(d)) if d >= 0 else
                        tr("Te has pasado el andén de {nombre}.").format(nombre=st["nombre"]))
        elif self.en_anden:
            t += " " + tr("Estás en el andén de {nombre}.").format(nombre=self.anden["nombre"])
        if not self.mercancias:
            t += " " + (tr("Puertas abiertas.") if self.puertas else tr("Puertas cerradas."))
        if self.viajeros:
            t += " " + tr("Llevas {n} viajeros.").format(n=self.a_bordo)
        h = self.horario_txt()
        if h:
            t += " " + h
        if self.modo == "robo":
            t += " " + tr("La policía te busca.")
        from . import genero
        return genero.resolver(t)

    def delante_txt(self):
        """Lo que viene por delante, de lo más cercano a lo más lejano."""
        cosas = []
        alcance = self.aviso * 3.5
        for sg in self.R["senales"]:
            d = sg["s"] - self.s
            if 0 < d <= alcance:
                cosas.append((d, tr("señal {e}").format(e=ESTADO_TXT[sg["estado"]]) + (tr(" en el cruce con {c}").format(c=sg["nombre"]) if sg["tipo"] == "semaforo" else "")))
        for c in self.R["curvas"]:
            d = c["s0"] - self.s
            if 0 < d <= alcance:
                cosas.append((d, tr("curva a la {lado}, límite {lim}").format(lado=LADO_TXT.get(c["lado"], c["lado"]), lim=int(c["lim"]))))
        for pn in self.R["pasos"]:
            d = pn["s"] - self.s
            if 0 < d <= alcance:
                cosas.append((d, tr("paso a nivel de {nombre}").format(nombre=pn["nombre"])))
        for e in self.sucesos:
            if e["tipo"] == "animal" and e["estado"] == "en_via" and e["s_obs"] > self.s:
                cosas.append((e["s_obs"] - self.s, e["animal"] + tr(" en la vía")))
        cosas += self.vivos.delante()
        st = self.proxima()
        if st is not None and st["s"] - self.s > 0:
            cosas.append((st["s"] - self.s, tr("el andén de {nombre}").format(nombre=st["nombre"])))
        cosas.sort(key=lambda c: c[0])
        if not cosas:
            return tr("Vía libre por delante.")
        return ". ".join(tr("A {d}, {que}").format(d=metros_txt(d), que=q) for d, q in cosas[:4]) + "."

    def ayuda_txt(self):
        k = self._k
        return (tr("Cabina de {que}. El vehículo va solo por la vía: tú llevas el manipulador. {arr} da un punto más de tracción, o quita freno; {aba} quita tracción y, pasado el neutro, frena más. "
                   "{esp} es el freno de emergencia; parado, otra pulsación lo quita. {h} toca la bocina, o la campana del tranvía: tócala antes de cada paso a nivel y si hay algo en la vía. "
                   "{p} abre y cierra las puertas, con el vehículo parado en el andén. {a} da el aviso de la próxima parada por megafonía. {intro} dice la velocidad, el límite, el manipulador, la próxima parada y cómo vas de horario; "
                   "{w}, solo la velocidad y el límite; {tab}, lo que viene por delante; {t}, la hora y el horario. {ini} llama al puesto de mando: para pedir paso ante una señal averiada, "
                   "avisar de un viajero que se encuentra mal o de una pelea a bordo, o repetir el último aviso; con una pelea, {a} pide calma por megafonía. {esc} abre el menú de la cabina, para bajarte. "
                   "El juego te avisa de las señales, los límites, las curvas, los pasos a nivel y el andén. Hay que parar con la cabeza del tren en la marca del andén: "
                   "si te pasas o te quedas corto, los viajeros se quejan. Con las puertas abiertas no hay tracción. Pasar una señal en rojo, o ir muy por encima del límite, hace frenar al sistema de seguridad. "
                   "Al terminar se cobra la paga, con extras por llegar a la hora y por una marcha suave, y descuentos por las quejas y las faltas.").format(
            que=self.que_es(), arr=k(pygame.K_UP, tr("Flecha arriba")), aba=k(pygame.K_DOWN, tr("flecha abajo")), esp=k(pygame.K_SPACE, tr("Espacio")), h=k(pygame.K_h, tr("La H")),
            p=k(pygame.K_p, tr("La P")), a=k(pygame.K_a, tr("La A")), intro=k(pygame.K_RETURN, tr("Intro")), w=k(pygame.K_w, tr("la W")), tab=k(pygame.K_TAB, tr("Tabulador")),
            t=k(pygame.K_t, tr("la T")), ini=k(pygame.K_HOME, tr("Inicio")), esc=k(pygame.K_ESCAPE, tr("Escape"))))

    def hora_juego(self):
        return self.p.reloj + self.t * AJ("reloj") / 60.0

    def reloj_txt(self):
        t = tr("Son las {h}.").format(h=hora_txt(self.hora_juego()))
        st = self.proxima_para() if self.modo == "trabajo" else None
        if st is not None:
            t += " " + tr("Llegada prevista a {nombre} dentro de {d}.").format(nombre=st["nombre"], d=dur_txt(max(0.0, st["prevista"] - self.t))) + " " + self.horario_txt()
        from . import genero
        return genero.resolver(t)

    # ------------------------------------------------------------- teclas
    def tecla(self, ev):
        k = ev.key
        if self.hecho or self.terminando is not None:
            return
        if k == pygame.K_F1:
            self.decir(self.ayuda_txt(), True)
        elif k in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.decir(self.estado_txt(), True)
        elif k == pygame.K_UP:
            self._manipulador(1)
        elif k == pygame.K_DOWN:
            self._manipulador(-1)
        elif k == pygame.K_SPACE:
            self._emergencia()
        elif k == pygame.K_h:
            self._bocina()
        elif k == pygame.K_p:
            self._puertas()
        elif k == pygame.K_a:
            self._megafonia()
        elif k == pygame.K_w:
            self.decir(tr("{v} kilómetros por hora; límite, {lim}.").format(v=int(round(self.v_kmh())), lim=int(self.limite())), True)
        elif k == pygame.K_TAB:
            self.decir(self.delante_txt(), True)
        elif k == pygame.K_t:
            self.decir(self.reloj_txt(), True)
        elif k == pygame.K_HOME:
            self._puesto_de_mando()
        elif k in (pygame.K_ESCAPE, pygame.K_d):
            menu_cabina(self)
        elif k in (pygame.K_LEFT, pygame.K_RIGHT):
            self.decir(tr("{que} va solo por la vía: no hay volante. Flecha arriba y flecha abajo llevan el manipulador.").format(que=self.que_es()), True)
        else:
            self.decir(self.estado_txt(), True)

    def _manipulador(self, paso):
        if self.emergencia:
            return self.decir(tr("Está puesto el freno de emergencia. Con el vehículo parado, quítalo con {esp}.").format(esp=self._k(pygame.K_SPACE, tr("Espacio"))), True)
        nuevo = max(-self.N, min(self.N, self.mando + paso))
        if nuevo == self.mando:
            return self.decir(tr("Tracción al máximo.") if paso > 0 else tr("Freno al máximo. Para frenar más, el freno de emergencia."), True)
        self.mando = nuevo
        self.app.son("menu_ajuste", vol=0.4, tono=1.0 + 0.08 * nuevo)
        t = self.mando_txt() + "."
        if nuevo > 0 and self.puertas:
            t += " " + tr("Con las puertas abiertas no hay tracción.")
        elif nuevo > 0 and self.seguridad:
            t += " " + tr("El sistema de seguridad sigue frenando.")
        self.decir(t, True)

    def _emergencia(self):
        if self.emergencia:
            if self.v > 0.05:
                return self.decir(tr("Freno de emergencia puesto. Se quita con el vehículo parado."), True)
            self.emergencia = False
            self.mando = 0
            return self.decir(tr("Quitas el freno de emergencia. Manipulador en neutro."), True)
        self.emergencia = True
        self.mando = 0
        self.app.son("frenazo", vol=0.6)
        if self.v > 1.0:
            self._resta(AJ("resta_emergencia"))
            if self.viajeros:
                self._queja(AJ.frase("frases_frenazo"))
        self.decir(tr("¡Freno de emergencia!"), True)

    def _bocina(self):
        self.app.son(self.mod["bocina"], vol=0.9)
        self.vivos.bocina()
        for pn in self.R["pasos"]:
            d = pn["s"] - self.s
            if AJ("bocina_cerca") <= d <= AJ("bocina_lejos"):
                pn["bocina"] = True
        for e in self.sucesos:
            if e["tipo"] == "animal" and e["estado"] == "en_via" and 0 < e["s_obs"] - self.s <= AJ("bocina_lejos") * (0.3 if self.tranvia else 1.0) + 30:
                if self.rng.random() * 100 < AJ("animal_espanta"):
                    e["estado"] = "ido"
                    self.decir(_hueco(_frase_de(e["def"], "frases_ido", tr("{animal} se aparta de la vía.")), animal=e["animal"]))
                else:
                    self.decir(_hueco(_frase_de(e["def"], "frases_quieto", tr("{animal} no se mueve: tendrás que parar.")), animal=e["animal"]))

    def _puertas(self):
        if self.mercancias:
            return self.decir(tr("Un tren de mercancías no lleva puertas de viajeros."), True)
        if self.puertas:
            if self.t_embarque > 0 and self.viajeros:
                self._queja(AJ.frase("frases_puertas_pronto"))
            self.puertas = False
            self.t_embarque = 0.0
            self.app.son("puertas_cerrar", vol=0.8)
            self.decir(tr("Cierras las puertas."), True)
            if self.en_anden:
                self._preparar_salida()
            return
        if self.v > 0.05:
            return self.decir(tr("No se abren las puertas en marcha: para primero."), True)
        st = self._anden_aqui()
        if st is None:
            return self.decir(tr("Aquí no hay andén: las puertas no se abren en plena vía."), True)
        if self.mando > 0:
            self.mando = 0
        self.puertas = True
        self.app.son("puertas_abrir", vol=0.8)
        err = self.s - st["s"]
        texto = tr("Abres las puertas en {nombre}.").format(nombre=st["nombre"])
        if self.viajeros and st is not self.R["paradas"][0] and not st.get("abierta"):
            st["abierta"] = True
            if abs(err) > self.tol:
                self._queja(AJ.frase("frases_queja_corto" if err < 0 else "frases_queja_pasado"), callar=True)
                texto += " " + AJ.frase("frases_queja_corto" if err < 0 else "frases_queja_pasado")
            final = st is self.R["paradas"][-1]
            bajan = self.a_bordo if final else self.rng.randint(0, self.a_bordo)
            suben = 0 if final else self.rng.randint(AJ.entero("viajeros_min"), max(AJ.entero("viajeros_min"), AJ.entero("viajeros_max")))
            suben = min(suben, max(0, self.mod["plazas"] - self.a_bordo + bajan))
            self.a_bordo += suben - bajan
            texto += " " + (tr("Fin de trayecto: bajan todos, {n} viajeros.").format(n=bajan) if final else tr("Bajan {b} y suben {s}.").format(b=bajan, s=suben))
            self.t_embarque = (AJ("embarque_tranvia") if self.tranvia else AJ("embarque_tren")) + st["extra"]
            if st["extra"]:
                texto += " " + _hueco(_frase_de(next((e["def"] for e in self.sucesos if e.get("parada") is st), {}), "frases", tr("Hay retraso en el andén.")),
                                      estacion=st["nombre"], segundos=int(st["extra"]))
            if st.get("mareo"):
                self.t_embarque += AJ("mareo_espera")
                e = next((e for e in self.sucesos if e["tipo"] == "mareo" and e.get("parada") is st), None)
                if e is not None and e.get("avisado"):
                    texto += " " + _hueco(_frase_de(e["def"], "frases_ambulancia", tr("La ambulancia recoge al viajero que se encontraba mal.")), estacion=st["nombre"])
                    self.p.cambiar_ciudadania(0.5)
                else:
                    self._queja(None, callar=True)
                    texto += " " + _hueco(_frase_de(e["def"] if e else {}, "frases_sin_aviso", tr("Nadie esperaba al viajero que se encontraba mal: sus acompañantes protestan.")), estacion=st["nombre"])
                st["mareo"] = False
            texto += self.vivos.al_abrir(st)
            if not final:
                self.app.son("megafonia_tren", vol=0.45, tono=0.85)
                destino = self.R["paradas"][-1]["nombre"]
                texto += " " + AJ.frase("frases_anden_tranvia" if self.tranvia else "frases_anden", destino=destino, linea=self.linea.get("nombre", ""))
        self.decir(texto, True)

    def _megafonia(self):
        if not self.viajeros:
            return self.decir(tr("No llevas viajeros: no hace falta anunciar nada."), True)
        if self.vivos.pedir_calma():
            return
        st = self.proxima_para()
        if st is None:
            return self.decir(tr("No queda ninguna parada por anunciar."), True)
        self.app.son("megafonia_tren", vol=0.6)
        final = st is self.R["paradas"][-1]
        clave = "frases_megafonia_tranvia" if self.tranvia else "frases_megafonia_final" if final else "frases_megafonia"
        self.anunciada = True
        self.decir(AJ.frase(clave, estacion=st["nombre"]), True)

    def _puesto_de_mando(self):
        self.app.son("emisora", vol=0.5)
        if self.modo == "robo":
            return self.decir(AJ.frase("frases_mando_robo"), True)
        sg = next((sg for sg in self.R["senales"] if not sg["pasada"] and sg["estado"] == "averiada" and not sg["permiso"] and 0 < sg["s"] - self.s <= AJ("averiada_radio")), None)
        if sg is not None:
            if self.v > 0.05:
                return self.decir(tr("Puesto de mando: para antes ante la señal averiada y vuelve a llamar."), True)
            sg["permiso"] = True
            return self.aviso_importante(AJ.frase("frases_mando_paso", limite=AJ.entero("averiada_limite")))
        if self.vivos.avisar_mando():
            return
        e = next((e for e in self.sucesos if e["tipo"] == "mareo" and e["estado"] == "activo" and not e.get("avisado")), None)
        if e is not None:
            st = self.proxima_para()
            if st is not None:
                e["avisado"] = True
                return self.aviso_importante(AJ.frase("frases_mando_mareo", estacion=st["nombre"]))
        self.decir(self.ultimo or AJ.frase("frases_mando_nada"), True)

    # ------------------------------------------------------------- faltas y quejas
    def _resta(self, n):
        self.suavidad = max(0.0, self.suavidad - n)

    def _queja(self, texto, callar=False):
        if not self.viajeros:
            return
        self.quejas += 1
        self.app.son("murmullo", vol=0.5)
        if texto and not callar:
            self.decir(texto)

    def _multa(self, n, que):
        if self.modo != "trabajo":
            return
        self.multas += int(n)
        self.faltas.append(que)

    # ------------------------------------------------------------- por fotograma
    def actualizar(self, dt):
        if self.hecho:
            return
        if self.terminando is not None:
            self.terminando -= dt
            if self.terminando <= 0:
                self._terminar("fin")
            return
        self.t += dt
        self.s_previa, self.v_previa = self.s, self.v
        self._fisica(dt)
        self._sonido(dt)
        self._senales(dt)
        self._pasos()
        self._curvas_y_limites()
        self._velocidad(dt)
        self._sucesos(dt)
        self._estaciones(dt)
        if self.modo == "robo":
            self._policia(dt)
        if self.t_embarque > 0:
            self.t_embarque -= dt
            if self.t_embarque <= 0 and self.puertas and self.viajeros and self.anden is not self.R["paradas"][-1]:
                self.decir(tr("Ya han subido y bajado todos: puedes cerrar las puertas."))

    def _fisica(self, dt):
        m = self.mod
        frenando = 0.0
        if self.emergencia or self.seguridad:
            frenando = m["emergencia"]
        elif self.mando < 0:
            frenando = m["freno"] * (-self.mando) / self.N
        traccion = 0.0
        if self.mando > 0 and not self.puertas and not self.emergencia and not self.seguridad:
            traccion = m["acel"] * self.mando / self.N * max(0.08, 1.0 - (self.v / self.vmax) ** 2)
        resist = (AJ("resistencia") / 100.0) + 0.0006 * self.v if self.v > 0 else 0.0
        self.v = max(0.0, min(self.vmax * 1.03, self.v + (traccion - frenando - resist) * dt))
        if self.v < 0.02 and traccion <= 0:
            self.v = 0.0
        self.s += self.v * dt
        self._frenado = frenando
        # la marcha suave: un frenazo brusco cuenta una vez
        dec = (self.v_previa - self.v) / dt if dt > 0 else 0.0
        if dec > self.umbral_brusco and self.v > 2 and not self.emergencia and not self.seguridad:
            if not self.brusco:
                self.brusco = True
                self._resta(AJ("resta_brusco"))
                if self.viajeros:
                    self._queja(AJ.frase("frases_frenazo"))
        elif dec < self.umbral_brusco * 0.6:
            self.brusco = False

    def _sonido(self, dt):
        f = self.v / self.vmax
        if self.motor is not None:
            empuje = (self.mando / self.N) if self.mando > 0 and not self.puertas else 0.0
            self.motor.tono(self.mod["tono"] * (0.55 + 0.9 * f + 0.1 * empuje))
            self.motor.volumen(0.12 + 0.12 * f + 0.28 * empuje)
        if self.rodar is not None:
            self.rodar.tono(0.5 + 0.8 * f)
            self.rodar.volumen(0.0 if self.v < 0.3 else min(0.7, 0.15 + f * 0.8))
        if self.freno_c is not None:
            fr = getattr(self, "_frenado", 0.0) / max(0.1, self.mod["emergencia"])
            self.freno_c.volumen(0.0 if self.v < 0.3 else min(0.7, 0.15 + 0.55 * fr) if fr > 0 else 0.0)
            self.freno_c.tono(0.8 + 0.4 * f)
        cerca = min((pn["s"] - self.s for pn in self.R["pasos"] if -20 < pn["s"] - self.s < AJ("paso_oir")), default=None)
        if cerca is None:
            if self.paso_c is not None:
                self.paso_c.parar()
                self.paso_c = None
        else:
            if self.paso_c is None:
                self.paso_c = self.app.son("paso_nivel", bucle=True, vol=0.1)
            self.paso_c.volumen(0.15 + 0.55 * (1.0 - max(0.0, cerca) / AJ("paso_oir")))

    def _cruza(self, s):
        return self.s_previa < s <= self.s

    def _avisar(self, cosa, d, texto, tono=None):
        """Dice algo que viene cuando el tren cruza la distancia de aviso, una vez lejos y otra cerca."""
        lejos = self.aviso * self.vivos.factor_aviso(self.s + d)      # en la niebla, lo que viene se ve más tarde
        for umbral in (lejos, self.aviso_cerca):
            if d <= umbral and umbral not in cosa["avisos"]:
                cosa["avisos"].update(u for u in (lejos, self.aviso_cerca) if u >= d)
                if tono is not None:
                    self.app.son("aviso_senal", vol=0.5, tono=tono)
                self.aviso_importante(texto(d))
                return

    def _senales(self, dt):
        lista = self.R["senales"]
        for n, sg in enumerate(lista):
            if sg["pasada"]:
                continue
            d = sg["s"] - self.s
            # una roja que se pone en verde al rato, cuando el otro tren deja libre el tramo
            if sg["estado"] == "rojo" and sg["t_rojo"] is not None and d < self.aviso * 1.5:
                sg["t_rojo"] -= dt
                if sg["t_rojo"] <= 0:
                    sg["estado"], sg["t_rojo"] = "verde", None
                    self.app.son("aviso_senal", vol=0.5, tono=TONO_SENAL["verde"])
                    self.aviso_importante(tr("El semáforo se pone en verde.") if sg["tipo"] == "semaforo" else tr("La señal se pone en verde."))
            if sg["tipo"] != "salida" and d > 0:
                if sg["estado"] == "verde" and (self.tranvia or sg["avisos"]):
                    # en verde, el tranvía solo oye el tono al llegar al cruce, y el tren lo oye dicho una vez
                    if self.tranvia and d <= self.aviso_cerca and not sg["avisos"]:
                        sg["avisos"].add(self.aviso_cerca)
                        self.app.son("aviso_senal", vol=0.3, tono=TONO_SENAL["verde"])
                else:
                    def texto(dd, sg=sg):
                        que = tr("Semáforo del cruce con {c}").format(c=sg["nombre"]) if sg["tipo"] == "semaforo" else tr("Señal de entrada") if sg["tipo"] == "entrada" else tr("Señal")
                        extra = "."
                        if sg["estado"] == "rojo":
                            extra = tr(": para antes de llegar.") if not sg["policia"] else ". " + AJ.frase("frases_policia_rojo")
                        elif sg["estado"] == "amarillo":
                            extra = tr(": como mucho a {lim} hasta la siguiente.").format(lim=AJ.entero("limite_amarillo"))
                        elif sg["estado"] == "averiada":
                            extra = tr(": para ante ella y pide paso al puesto de mando con {ini}.").format(ini=self._k(pygame.K_HOME, tr("Inicio")))
                        return tr("{que} {estado}, a {d}").format(que=que, estado=ESTADO_TXT[sg["estado"]], d=metros_txt(dd)) + extra
                    self._avisar(sg, d, texto, TONO_SENAL[sg["estado"]])
            if self._cruza(sg["s"]):
                sg["pasada"] = True
                siguiente = next((x["s"] for x in lista[n + 1:]), self.R["largo"] + 1)
                if sg["estado"] == "rojo" or (sg["estado"] == "averiada" and not sg["permiso"]):
                    self.seguridad = True
                    self.emergencia = True
                    self.mando = 0
                    self._resta(AJ("resta_emergencia"))
                    self._multa(AJ("multa_rojo"), tr("una señal en rojo rebasada"))
                    self.app.son("alarma_cabina", vol=0.8)
                    self.aviso_importante(AJ.frase("frases_rojo_rebasado"))
                    if self.modo == "robo" and self.p.mundo.policia:
                        self.p.poner_busqueda(min(5, self.p.j.estrellas + 1))
                elif sg["estado"] == "averiada":
                    self.averiada_hasta = siguiente
                elif sg["estado"] == "amarillo":
                    self.amarillo_hasta = siguiente
                else:
                    self.amarillo_hasta = 0.0
                    self.averiada_hasta = 0.0

    def _pasos(self):
        for pn in self.R["pasos"]:
            if pn["pasado"]:
                continue
            d = pn["s"] - self.s
            if d > 0:
                self._avisar(pn, d, lambda dd, pn=pn: tr("Paso a nivel de {nombre} a {d}: toca la bocina.").format(nombre=pn["nombre"], d=metros_txt(dd)))
            if self._cruza(pn["s"]):
                pn["pasado"] = True
                if not pn["bocina"] and self.modo != "robo":
                    self._resta(AJ("resta_exceso") / 2)
                    self._multa(AJ("multa_paso"), tr("un paso a nivel sin bocina"))
                    self.aviso_importante(AJ.frase("frases_paso_sin_bocina", nombre=pn["nombre"]))

    def _curvas_y_limites(self):
        for c in self.R["curvas"]:
            d = c["s0"] - self.s
            if d > 0:
                self._avisar(c, d, lambda dd, c=c: tr("Curva a la {lado} a {d}: límite {lim}.").format(lado=LADO_TXT.get(c["lado"], c["lado"]), d=metros_txt(dd), lim=int(c["lim"]))
                             + (tr(" Giras hacia {h}.").format(h=c["hacia"]) if c.get("hacia") else ""))
        # se acaba una limitación: la cola ha salido de ella. En el tranvía, con un cruce cada pocos metros, solo tras las curvas
        lim = self.limite()
        antes = getattr(self, "_lim_antes", lim)
        en_curva = any(c["s0"] - 1 < self.s and c["s1"] > self.s - self.largo for c in self.R["curvas"])
        if lim > antes + 0.5 and self.v > 0.5 and (not self.tranvia or getattr(self, "_en_curva", False)) and not self.en_anden:
            self.aviso_importante(tr("Fin de la limitación: ahora, {lim}.").format(lim=int(lim)))
        self._lim_antes = lim
        self._en_curva = en_curva if en_curva or lim > antes + 0.5 else getattr(self, "_en_curva", False)

    def _decir_tramo(self):
        """Al salir de una estación: hasta dónde va el tramo y su límite."""
        st = self.proxima()
        if st is None:
            return
        lim = min([z[2] for z in self.R["zonas"] if z[3] == "tramo" and z[0] <= self.s + self.maxi < z[1]] or [self.mod["vel_max"]])
        self.aviso_importante(tr("Tramo hasta {nombre}, {d}: límite {lim}. A la salida de la estación, {sal}.").format(
            nombre=st["nombre"], d=metros_txt(st["s"] - self.s), lim=int(lim), sal=int(self.limite())) if not self.tranvia else
            tr("Próxima parada: {nombre}, a {d}.").format(nombre=st["nombre"], d=metros_txt(st["s"] - self.s)))

    def _velocidad(self, dt):
        lim = self.limite()
        vk = self.v_kmh()
        if self.seguridad:
            if self.v <= 0.05 or (not self.emergencia and vk <= lim - 2):
                self.seguridad = False
                if self.emergencia:
                    self.decir(tr("El sistema de seguridad ha parado {que}. Quita el freno de emergencia con {esp} para seguir.").format(que=self.que_es(), esp=self._k(pygame.K_SPACE, tr("Espacio"))))
                else:
                    self.mando = 0
                    self.decir(tr("Ya vas dentro del límite: puedes volver a dar tracción."))
            return
        if vk > lim + AJ("margen_freno"):
            self.seguridad = True
            self.mando = 0
            self._resta(AJ("resta_exceso"))
            self._multa(AJ("multa_exceso"), tr("exceso de velocidad"))
            self.app.son("alarma_cabina", vol=0.8)
            self.aviso_importante(AJ.frase("frases_freno_seguridad"))
            return
        if vk > lim + AJ("margen_exceso"):
            self.t_alarma -= dt
            if self.t_alarma <= 0:
                self.t_alarma = 2.0
                self.app.son("alarma_cabina", vol=0.5)
            if not self.exceso:
                self.exceso = True
                self._resta(AJ("resta_exceso") / 2)
                self.decir(AJ.frase("frases_exceso", velocidad=int(round(vk)), limite=int(lim)))
        elif vk <= lim:
            self.exceso = False
            self.t_alarma = 0.0

    def _anden_aqui(self):
        """La parada en cuyo andén estás, o None."""
        P = self.R["paradas"]
        for st in P[max(0, self.k - 1):self.k + 1]:
            if abs(self.s - st["s"]) <= self.maxi:
                return st
        return None

    def _preparar_salida(self):
        """Cerradas las puertas en un andén: el silbato a su hora, y la señal de salida en verde."""
        st = self.anden
        if st is self.R["paradas"][-1] or self.modo != "trabajo":
            return
        self.t_silbato = max(AJ("silbato_s"), st["salida"] - self.t)

    def _abrir_salida(self):
        st = self.anden
        sg = next((sg for sg in self.R["senales"] if sg["tipo"] == "salida" and not sg["pasada"] and 0 <= sg["s"] - st["s"] <= self.maxi + 20), None)
        if sg is not None:
            sg["estado"] = "verde"
        if self.tranvia:
            self.app.son("aviso_senal", vol=0.5, tono=TONO_SENAL["verde"])
            self.aviso_importante(AJ.frase("frases_listo_tranvia"))
        else:
            self.app.son("silbato_anden", vol=0.8)
            self.aviso_importante(AJ.frase("frases_silbato"))

    def _estaciones(self, dt):
        P = self.R["paradas"]
        parado = self.v < 0.05
        if self.t_silbato is not None and not self.puertas and self.en_anden and parado:
            self.t_silbato -= dt
            if self.t_silbato <= 0:
                self.t_silbato = None
                self._abrir_salida()
        if self.en_anden:
            err = self.s - self.anden["s"]
            if err > self.maxi:
                self._dejar_anden()
            elif parado and not getattr(self, "_parado", True):
                if self.anden is not P[0] or self.s > 0.5:
                    self.decir(self._marca_txt(err))        # has vuelto a parar en el mismo andén: dónde ha quedado
            self._parado = parado
            # al final del trayecto, con los viajeros ya fuera, se acaba
            if self.anden is P[-1] and self.viajeros and self.puertas and self.t_embarque <= 0 and P[-1].get("abierta"):
                self.terminando = 1.5
            return
        self._parado = parado
        if self.k >= len(P):
            tope = self.R["largo"] + self.maxi + AJ("topera_m")
            if self.s > tope:
                self.app.son("choque", vol=0.9)
                self.v = 0.0
                self.mando = 0
                self.s = tope
                self._resta(AJ("resta_emergencia"))
                self.aviso_importante(AJ.frase("frases_topera"))
                if self.modo == "trabajo":
                    self.quejas += 1
                    self.terminando = 2.0
            return
        st = P[self.k]
        d = st["s"] - self.s
        if d > 0:
            self._anunciar_llegada(st, d)
            if self.viajeros and st["para"] and not self.anunciada and not self.sin_anuncio_dicho and d < (AJ("megafonia_tranvia") if self.tranvia else AJ("megafonia_tren")):
                self.sin_anuncio_dicho = True
                self._queja(AJ.frase("frases_sin_megafonia"))
        if parado and abs(d) <= self.maxi:
            self.en_anden = True
            self.anden = st
            self.k += 1
            self._llegar(st, -d)
        elif -d > self.maxi:
            self._pasar_de_largo(st)

    def _anunciar_llegada(self, st, d):
        """La llegada a una parada, cada vez más cerca: lejos, el nombre; al llegar el andén, cada vez menos metros."""
        cerca = max([u for u in self.umbrales_est if u < 1000], default=None)
        for u in self.umbrales_est:
            if d <= u and u not in st["avisos"]:
                st["avisos"].update(x for x in self.umbrales_est if x >= d)
                if u >= 1000:
                    texto = tr("{nombre}, a {d}.").format(nombre=st["nombre"], d=metros_txt(d))
                    if st["policia"]:
                        texto += " " + AJ.frase("frases_policia_estacion", estacion=st["nombre"])
                elif u == cerca:
                    texto = tr("Llega el andén de {nombre}: {d}.").format(nombre=st["nombre"], d=metros_txt(d))
                    if st["policia"] and self.tranvia:
                        texto += " " + AJ.frase("frases_policia_estacion", estacion=st["nombre"])
                elif st["para"] or self.modo != "trabajo":
                    texto = metros_txt(d) + "."
                else:
                    return
                self.aviso_importante(texto)
                return

    def _marca_txt(self, err):
        if abs(err) <= self.tol:
            return AJ.frase("frases_bien_parado")
        return AJ.frase("frases_corto", metros=metros_txt(-err)) if err < 0 else AJ.frase("frases_pasado", metros=metros_txt(err))

    def _llegar(self, st, err):
        final = st is self.R["paradas"][-1]
        texto = self._marca_txt(err)
        if self.modo == "trabajo" and st["retraso"] is None and (st["para"] or final):
            st["retraso"] = self.t - st["prevista"]
            self.llegadas += 1
            if st["retraso"] <= AJ("puntual_s"):
                self.puntuales += 1
                texto += " " + (AJ.frase("frases_adelanto", estacion=st["nombre"]) if st["retraso"] < -AJ("puntual_s") and not final else AJ.frase("frases_puntual", estacion=st["nombre"]))
            else:
                texto += " " + AJ.frase("frases_retraso", estacion=st["nombre"], retraso=dur_txt(st["retraso"]))
        if self.viajeros:
            if not self.puertas:
                texto += " " + tr("Abre las puertas con {p}.").format(p=self._k(pygame.K_p, tr("la P")))
        elif final and self.modo != "robo":
            if self.mercancias and self.modo == "trabajo" and abs(err) > self.tol:
                self.quejas += 1
                texto += " " + tr("El capataz de la terminal protesta: hay que mover los vagones para descargar.")
            texto += " " + (tr("Has dado las vueltas que te tocaban.") if self.R["circular"] else tr("Has llegado."))
            self.terminando = 2.0
        else:
            texto += " " + tr("Para bajarte, pulsa {esc}.").format(esc=self._k(pygame.K_ESCAPE, tr("Escape")))
        self.decir(texto)
        self.anunciada = False
        self.sin_anuncio_dicho = False

    def _dejar_anden(self):
        """El tren sale del andén: si en él había que parar y no se han abierto las puertas, los viajeros se quejan."""
        st = self.anden
        self.en_anden = False
        self.t_silbato = None
        if st is not self.R["paradas"][0] and self.viajeros and st["para"] and not st.get("abierta"):
            self._queja(AJ.frase("frases_sin_parar", estacion=st["nombre"]))
            self._queja(None, callar=True)
        st["hecha"] = True
        self._decir_tramo()

    def _pasar_de_largo(self, st):
        if self.viajeros and st["para"]:
            self._queja(AJ.frase("frases_perdida", estacion=st["nombre"]))
            self._queja(None, callar=True)
        if self.modo == "trabajo" and st["retraso"] is None and st["para"]:
            st["retraso"] = 9999.0
            self.llegadas += 1
        st["hecha"] = True
        self.k += 1
        self.anunciada = False
        self.sin_anuncio_dicho = False
        if self.k >= len(self.R["paradas"]):
            if self.modo != "robo":
                self.decir(tr("Era la última parada. Para y pulsa {esc} para bajarte.").format(esc=self._k(pygame.K_ESCAPE, tr("Escape"))))
        else:
            self._decir_tramo()

    def _sucesos(self, dt):
        for e in self.sucesos:
            x = e["def"]
            if e["tipo"] == "animal":
                d = e["s_obs"] - self.s
                if e["estado"] == "espera" and self.s >= e["s"]:
                    e["estado"] = "en_via"
                    if x.get("sonido"):
                        self.app.son(str(x["sonido"]), vol=0.7)
                    self.aviso_importante(_hueco(_frase_de(x, "frases", tr("Hay {animal} en la vía, a {distancia}.")), animal=e["animal"], distancia=metros_txt(d)))
                elif e["estado"] == "en_via":
                    if self.v < 0.05 and 0 < d < 250:
                        e["t"] = e.get("t", 0.0) + dt
                        if e["t"] >= AJ("animal_espera"):
                            e["estado"] = "ido"
                            self.decir(_hueco(_frase_de(x, "frases_ido", tr("{animal} se aparta de la vía.")), animal=e["animal"]))
                    if self._cruza(e["s_obs"]):
                        e["estado"] = "ido"
                        if self.v_kmh() > 10:
                            self.app.son("choque_leve", vol=0.8)
                            self._resta(AJ("resta_brusco"))
                            self._queja(None, callar=True)
                            self.aviso_importante(_hueco(_frase_de(x, "frases_golpe", tr("¡Arrollas a {animal}!")), animal=e["animal"]))
                        else:
                            self.decir(_hueco(_frase_de(x, "frases_despacio", tr("Llegas despacio hasta {animal}, que se aparta.")), animal=e["animal"]))
            elif e["tipo"] == "mareo" and e["estado"] == "espera" and self.s >= e["s"]:
                st = self.proxima_para()
                if st is None:
                    e["estado"] = "ido"
                    continue
                e["estado"] = "activo"
                e["parada"] = st
                st["mareo"] = True
                vagon = self.rng.randint(1, 4)
                self.aviso_importante(_hueco(_frase_de(x, "frases", tr("Un viajero del vagón {vagon} se encuentra mal. Avisa al puesto de mando.")), vagon=vagon, estacion=st["nombre"])
                                      + " " + tr("Llama con {ini}.").format(ini=self._k(pygame.K_HOME, tr("Inicio"))))
            elif e["tipo"] in ("senal_averiada", "retraso") and e["estado"] == "espera" and self.s >= e["s"]:
                e["estado"] = "dicho"
                if e["tipo"] == "senal_averiada" and x.get("frases"):
                    self.aviso_importante(_hueco(_frase_de(x, "frases", ""), distancia=metros_txt(e["senal"]["s"] - self.s)))
        self.vivos.actualizar(dt)

    def _policia(self, dt):
        sg = next((sg for sg in self.R["senales"] if not sg["pasada"] and sg["policia"] and sg["estado"] == "rojo" and 0 < sg["s"] - self.s < 300), None)
        if sg is not None and self.v < 0.05:
            self.t_rojo_parado += dt
            if self.t_rojo_parado >= AJ("robo_espera"):
                self.aviso_importante(AJ.frase("frases_policia_llega"))
                if self.p.mundo.policia:
                    self.p.poner_busqueda(min(5, self.p.j.estrellas + 1))
                self._terminar("policia")
        else:
            self.t_rojo_parado = 0.0

    # ------------------------------------------------------------- bajarse y cobrar
    def puede_bajar(self):
        return self.v < 0.05

    def _terminar(self, motivo, cerrar=True):
        """Se acaba la cabina: te bajas donde toque, pasa el tiempo y, si era un servicio, se cobra."""
        if self.hecho:
            return
        self.hecho = True
        self._callar()
        if cerrar:
            self.app.cerrar(self)
        p = self.p
        p.pasar_horas(self.t * AJ("reloj") / 3600.0)
        p.j.stats["ferro_km"] = int(p.j.stats.get("ferro_km", 0)) + int(self.s // 1000)
        textos = []
        P = self.R["paradas"]
        completo = motivo == "fin"
        if self.tranvia:
            m = p.mundo
            s_abs = (self.R["via0"] + self.s) % m.via_largo
            st = self._anden_aqui()
            x, y = (st["lugar"].x, st["lugar"].y) if st is not None and st["lugar"] is not None else m.fuera_de_la_via(*m.via_punto(s_abs))
            p.teletransportar(x, y)
            t = self.sv.get("tranvia_mundo")
            if t is not None:
                t["a_bordo"], t["s"], t["espera"] = False, s_abs, 6.0
            textos.append(tr("Te bajas del tranvía en {donde}.").format(donde=st["nombre"] if st is not None else m.describir(x, y)))
        else:
            st = self._anden_aqui()
            if st is None:                                   # en plena vía: andando hasta la estación más cercana
                st = min(P, key=lambda e: abs(e["s"] - self.s))
                textos.append(tr("Bajas a la vía y caminas hasta {nombre}.").format(nombre=st["nombre"]))
                p.pasar_horas(min(1.5, abs(st["s"] - self.s) / 5000.0))
            else:
                textos.append(tr("Te bajas en {nombre}.").format(nombre=st["nombre"]))
            l = st["lugar"]
            if l is not None:
                if l.mapa != p.mundo.id:
                    p.cambiar_mapa(l.mapa, l.x, l.y, None, None)
                p.teletransportar(l.x, l.y)
            if st.get("policia") and self.modo == "robo" and p.mundo.policia:
                p.poner_busqueda(min(5, p.j.estrellas + 1))
                textos.append(tr("La policía te esperaba en el andén."))
        if self.modo == "trabajo":
            if completo:
                textos.append(self._cobrar())
            else:
                textos.append(tr("Dejas el servicio a medias: no cobras."))
        elif self.modo == "robo":
            p.j.stats["trenes_robados"] = int(p.j.stats.get("trenes_robados", 0)) + 1
        p.decir(" ".join(t for t in textos if t))

    def _cobrar(self):
        p = self.p
        lin = self.linea
        km = self.R["largo"] / 1000.0
        tipo = "tranviario" if self.tranvia else "mercancias" if self.mercancias else "maquinista"
        base = _num(lin, "pago_base", 60 if self.tranvia else 90) + _num(lin, "pago_km", 6 if self.tranvia else 12) * km + _num(lin, "pago_parada", 8 if self.tranvia else 0) * (len(self.R["paradas"]) - 1)
        partes = []
        extra = 0.0
        if self.llegadas:
            ep = base * AJ("puntual_extra") / 100.0 * self.puntuales / self.llegadas
            if ep >= 1:
                extra += ep
                partes.append(tr("{n} de puntualidad").format(n=int(ep)))
        if self.suavidad >= AJ("suave_umbral"):
            es = base * AJ("suave_extra") / 100.0
            if es >= 1:
                extra += es
                partes.append(tr("{n} por la marcha suave").format(n=int(es)))
        if self.sv.get("contrarreloj") and self.llegadas and self.puntuales == self.llegadas:
            ec = base * AJ("contrarreloj_extra") / 100.0
            extra += ec
            partes.append(tr("{n} por llegar a tiempo contra el reloj").format(n=int(ec)))
        resta = base * min(90.0, self.quejas * AJ("queja_resta")) / 100.0
        paga = int(max(0.0, base + extra - resta) * p.mult_trabajo(tipo)) - self.multas
        textos = []
        if paga > 0:
            textos.append(AJ.frase("frases_paga", paga=paga))
            p.dar_dinero(paga)
        else:
            textos.append(AJ.frase("frases_sin_paga"))
        if partes:
            textos.append(tr("Incluye {lista}.").format(lista=", ".join(partes)))
        if self.quejas:
            textos.append(tr("Descuento por {n} quejas de los viajeros.").format(n=self.quejas) if self.quejas != 1 else tr("Descuento por una queja de los viajeros."))
        if self.multas:
            textos.append(tr("Sanciones: {n} euros, por {que}.").format(n=self.multas, que=", ".join(sorted(set(self.faltas)))))
        textos.append(tr("Marcha suave: {n} de 100. Puntualidad: {a} de {b} paradas.").format(n=int(self.suavidad), a=self.puntuales, b=self.llegadas))
        p.j.stats["servicios"] = p.j.stats.get("servicios", 0) + 1
        p.j.stats["trenes_conducidos"] = int(p.j.stats.get("trenes_conducidos", 0)) + 1
        p.servicio_hecho(tipo, NOMBRE_TRABAJO[tipo])
        return " ".join(textos)


def _mayus(t):
    """La primera letra en mayúscula, sin tocar las demás: una frase de los datos puede empezar por el hueco de un animal."""
    t = str(t).lstrip()
    return t[:1].upper() + t[1:]


def _es_num(x):
    try:
        float(x)
        return True
    except (TypeError, ValueError):
        return False


def _hueco(texto, **kw):
    for k, v in kw.items():
        texto = texto.replace("{" + k + "}", str(v))
    return texto


def _frase_de(d, clave, serie):
    lista = [str(x) for x in (d.get(clave) or []) if str(x).strip()] if isinstance(d, dict) else []
    return random.choice(lista) if lista else serie


def _paradas_txt(n):
    return tr("1 parada") if n == 1 else tr("{n} paradas").format(n=n)


# ====================================================================== menús
def menu_cabina(c):
    app = c.app

    def seguir():
        app.cerrar(m)

    def bajar():
        if not c.puede_bajar():
            app.son("error")
            return app.decir(tr("Para antes del todo para bajarte."), True)
        app.cerrar(m)
        c._terminar("bajar")

    def ops():
        out = [Opcion(tr("Seguir conduciendo"), seguir),
               Opcion(lambda: c.estado_txt(), ayuda=tr("Solo informa. Intro lo vuelve a leer.")),
               Opcion(lambda: c.delante_txt(), ayuda=tr("Lo que viene por delante, de lo más cercano a lo más lejano."))]
        if c.modo == "trabajo":
            out.append(Opcion(tr("Dejar el servicio y bajarte aquí: no cobras"), bajar, ayuda=tr("Con el vehículo parado. El servicio se queda a medias y no se cobra nada.")))
        else:
            out.append(Opcion(tr("Bajarte aquí"), bajar, ayuda=tr("Con el vehículo parado. En un andén te bajas en esa parada; en plena vía, caminas hasta la estación más cercana.")))
        out.append(Opcion(tr("Cómo se conduce"), lambda: app.decir(c.ayuda_txt(), True), ayuda=tr("Las teclas de la cabina y lo que hay que hacer.")))
        out.append(Opcion(tr("Volver a la cabina"), seguir))
        return out
    m = Menu(app, tr("Menú de la cabina"), ops)
    app.abrir(m)


def motivo(p, trabajo=True):
    """Por qué no se puede conducir ahora, o vacío."""
    if getattr(p, "en_servidor", False) or p.online_activo():
        return tr("En un servidor en línea y jugando con amigos no se conducen trenes ni tranvías: mientras vas en la cabina el mundo se para, y eso no se puede hacer con más gente.")
    if p.j.veh:
        return tr("Bájate antes del vehículo.")
    if trabajo and p.j.estrellas:
        return tr("Con la policía buscándote no te dejan ni acercarte a la cabina.")
    if p.mision and trabajo:
        return tr("No puedes trabajar durante una misión.")
    if trabajo and p.trabajo:
        return tr("Termina antes el trabajo que tienes entre manos.")
    return ""


def licencia_motivo(p, linea):
    t = linea.get("titulo", TITULO)
    if t and p.hon_titulo(t) is not None and t not in p.hon_titulos():
        return tr("Para eso hace falta la {lic}. Se saca en una academia o en la autoescuela, una sesión cada día.").format(lic=p.hon_titulo_nombre(t).lower())
    return ""


def _no(p, texto):
    p.app.son("error")
    p.decir(texto, True)


def ofertas(p, tipo):
    """Las próximas salidas de este tipo desde aquí, ordenadas por hora."""
    mapa = p.mundo.id
    out = []
    for x in lineas(p, tipo, mapa):
        rutas = [None] if tipo == "tranvia" else sentidos(p, x, mapa)
        for ruta in rutas:
            for h in proximas(x, p.reloj, AJ.entero("ofertas")):
                rng = random.Random(f"{p.dia}:{x['id']}:{h}:{ruta[-1]['mapa'] if ruta else ''}")
                o = {"linea": x, "ruta": ruta, "hora": h, "contrarreloj": rng.random() * 100 < AJ("prob_contrarreloj"), "semilla": rng.randrange(1 << 30)}
                if tipo == "tranvia":
                    o["n"] = rng.randint(AJ.entero("tranvia_paradas_min"), max(AJ.entero("tranvia_paradas_min"), AJ.entero("tranvia_paradas_max")))
                if tipo == "mercancias":
                    o["carga"] = rng.choice([str(c) for c in (x.get("cargas") or AJ.lista("cargas"))])
                out.append(o)
    out.sort(key=lambda o: (o["hora"], o["linea"].get("nombre", "")))
    return out[:max(1, AJ.entero("ofertas")) * 3]


def oferta_txt(p, o):
    x = o["linea"]
    hora = hora_txt(o["hora"])
    if o["ruta"] is None:
        texto = tr("{nombre}, salida de las {hora}: {n}").format(nombre=x.get("nombre", ""), hora=hora, n=_paradas_txt(o["n"]))
    else:
        destino = nombre_parada(p, o["ruta"][-1])
        por = [p.mapas[pp["mapa"]].nombre for pp in o["ruta"][1:-1]]
        texto = tr("{nombre}, salida de las {hora} hacia {destino}").format(nombre=x.get("nombre", ""), hora=hora, destino=destino)
        if por:
            texto += tr(", por {lista}").format(lista=", ".join(por))
        if o.get("carga"):
            texto += tr(", con {carga}").format(carga=o["carga"])
    if o["contrarreloj"]:
        texto += tr(". Contra el reloj: horario apretado y paga extra")
    return texto


def _al_juego(p):
    """Cierra los menús que haya abiertos encima de la partida: la cabina se abre sobre el juego, no sobre el menú de la estación."""
    while len(p.app.pila) > 1 and p.app.pila[-1] is not p:
        p.app.pila.pop()
    p.app.teclas.clear()


def empezar_oferta(p, o, l):
    """Acepta una salida: esperas en el andén hasta la hora, si hace falta, y entras en la cabina."""
    x = o["linea"]
    lic = licencia_motivo(p, x)
    mot = motivo(p) or lic
    if mot:
        return _no(p, mot)
    espera = o["hora"] - p.reloj
    if espera > AJ("espera_max"):
        return _no(p, tr("Esa sale dentro de mucho: a las {hora}. Elige una más cercana.").format(hora=hora_txt(o["hora"])))
    if espera > 0.5:
        p.pasar_horas(espera / 60.0)
        p.decir(tr("Esperas en el andén hasta las {hora}.").format(hora=hora_txt(o["hora"])))
    rng = random.Random(o["semilla"])
    if o["ruta"] is None:
        R = recorrido_tranvia(p, x, p.mundo.via_marca(l), o["n"], "trabajo", rng)
    else:
        R = recorrido_tren(p, x, o["ruta"], "trabajo", rng)
    sucesos = plan_sucesos(R, x.get("tipo", "pasajeros"), "trabajo", rng, p.app.cfg)
    horario(R, R["modelo"], AJ("contrarreloj_factor") / 100.0 if o["contrarreloj"] else 1.0)      # ya con los límites de la niebla y las obras
    sv = {"modo": "trabajo", "linea": x, "R": R, "rng": rng, "contrarreloj": o["contrarreloj"], "carga": o.get("carga", ""),
          "sucesos": sucesos}
    _al_juego(p)
    p.app.abrir(Cabina(p, sv))


def empezar_deposito(p, linea, ruta, l):
    mot = motivo(p) or licencia_motivo(p, linea)
    if mot:
        return _no(p, mot)
    rng = random.Random()
    if ruta is None:
        s0 = p.mundo.via_marca(l)
        R = recorrido_tranvia(p, linea, s0 if s0 is not None else 0.0, None, "deposito", rng)
    else:
        R = recorrido_tren(p, linea, ruta, "deposito", rng)
    sv = {"modo": "deposito", "linea": linea, "R": R, "rng": rng, "sucesos": plan_sucesos(R, linea.get("tipo", "pasajeros"), "deposito", rng, p.app.cfg)}
    _al_juego(p)
    p.app.abrir(Cabina(p, sv))


def opciones_estacion(p, l):
    """Lo que se añade al menú de una estación de tren: trabajar de maquinista, mercancías y el depósito."""
    def lista(tipo):
        def f():
            mot = motivo(p)
            if mot:
                return _no(p, mot)
            os_ = ofertas(p, tipo)
            if not os_:
                return _no(p, tr("De esta estación no sale ningún tren de mercancías.") if tipo == "mercancias" else tr("De esta estación no sale ningún tren que puedas conducir."))
            ops = [Opcion(oferta_txt(p, o), (lambda o=o: (p.app.cerrar(m2), empezar_oferta(p, o, l))),
                          ayuda=_ayuda_oferta(p, o)) for o in os_]
            ops.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m2)))
            m2 = Menu(p.app, tr("Trenes de mercancías: próximas salidas") if tipo == "mercancias" else tr("Trabajar de maquinista: próximas salidas"), ops,
                      intro=tr("Son las {hora}").format(hora=hora_txt(p.reloj)))
            p.app.abrir(m2)
        return f

    def deposito():
        mot = motivo(p)
        if mot:
            return _no(p, mot)
        destinos = []
        vistos = set()
        for x in lineas(p, "pasajeros", p.mundo.id):
            for ruta in sentidos(p, x, p.mundo.id):
                clave = ruta[-1]["mapa"]
                if clave not in vistos:
                    vistos.add(clave)
                    destinos.append((x, ruta))
        if not destinos:
            return _no(p, tr("Desde aquí no sale ninguna vía por la que llevar un tren."))
        ops = [Opcion(tr("Hasta {destino}, {km}").format(destino=nombre_parada(p, ruta[-1]), km=metros_txt(sum(_tramo(p, x, ruta[k - 1]["mapa"], ruta[k]["mapa"])[0] for k in range(1, len(ruta))) * 1000)),
                      (lambda x=x, ruta=ruta: (p.app.cerrar(m2), empezar_deposito(p, x, ruta, l))),
                      ayuda=tr("Un tren vacío, sin viajeros ni horario: no cobras, pero tampoco hay quejas. Las señales y los límites valen igual.")) for x, ruta in destinos]
        ops.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m2)))
        m2 = Menu(p.app, tr("Depósito: sacar un tren vacío"), ops)
        p.app.abrir(m2)
    return [Opcion(tr("Trabajar de maquinista: próximas salidas"), lista("pasajeros"),
                   ayuda=tr("Conduces un tren con viajeros hasta otra localidad, parando en cada estación, y cobras al terminar: más si llegas a la hora y si la marcha es suave. Hace falta la licencia de conducción ferroviaria, que se saca en una academia o en la autoescuela.")),
            Opcion(tr("Trenes de mercancías: próximas salidas"), lista("mercancias"),
                   ayuda=tr("Un tren largo y pesado, que cuesta frenar, hasta otra localidad o hasta la terminal del puerto. Se para solo al llegar. Hace falta la misma licencia.")),
            Opcion(tr("Sacar un tren vacío del depósito"), deposito, ayuda=tr("Para conducir sin viajeros y sin horario, hasta la estación que elijas. No se cobra. Hace falta la licencia.")),
            Opcion(tr("Cómo se conduce un tren"), lambda: como_funciona(p), ayuda=tr("Lo explica todo, sin empezar nada."))]


def opciones_parada(p, l):
    """Lo que se añade al menú de una parada de tranvía: trabajar de conductor y las cocheras."""
    def trabajo():
        mot = motivo(p)
        if mot:
            return _no(p, mot)
        os_ = ofertas(p, "tranvia")
        if not os_ or p.mundo.via_marca(l) is None:
            return _no(p, tr("En esta ciudad no hay línea de tranvía que puedas conducir."))
        ops = [Opcion(oferta_txt(p, o), (lambda o=o: (p.app.cerrar(m2), empezar_oferta(p, o, l))), ayuda=_ayuda_oferta(p, o)) for o in os_]
        ops.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m2)))
        m2 = Menu(p.app, tr("Conducir el tranvía: próximas salidas"), ops, intro=tr("Son las {hora}").format(hora=hora_txt(p.reloj)))
        p.app.abrir(m2)

    def cocheras():
        mot = motivo(p)
        if mot:
            return _no(p, mot)
        ls = lineas(p, "tranvia", p.mundo.id)
        if not ls or p.mundo.via_marca(l) is None:
            return _no(p, tr("En esta ciudad no hay línea de tranvía que puedas conducir."))
        empezar_deposito(p, ls[0], None, l)
    return [Opcion(tr("Trabajar de conductor[|a] de tranvía: próximas salidas"), trabajo,
                   ayuda=tr("Llevas el tranvía parada a parada por la ciudad y cobras al terminar: más si llegas a la hora y si la marcha es suave. Hace falta la licencia de conducción ferroviaria.")),
            Opcion(tr("Sacar un tranvía vacío de las cocheras"), cocheras, ayuda=tr("Das unas vueltas a la línea sin viajeros, solo por conducir. No se cobra. Hace falta la licencia.")),
            Opcion(tr("Cómo se conduce un tranvía"), lambda: como_funciona(p, tranvia=True), ayuda=tr("Lo explica todo, sin empezar nada."))]


def paga_estimada(p, o):
    """Lo que paga una salida sin extras ni descuentos, para decirlo al elegirla."""
    x = o["linea"]
    if o["ruta"] is None:
        km = o["n"] * p.mundo.via_largo / max(1, len(p.mundo.via_marcas)) / 1000.0
        paradas = o["n"]
    else:
        km = sum(_tramo(p, x, o["ruta"][k - 1]["mapa"], o["ruta"][k]["mapa"])[0] for k in range(1, len(o["ruta"])))
        paradas = len(o["ruta"]) - 1
    tranvia = o["ruta"] is None
    base = _num(x, "pago_base", 60 if tranvia else 90) + _num(x, "pago_km", 6 if tranvia else 12) * km + _num(x, "pago_parada", 8 if tranvia else 0) * paradas
    return int(base * p.mult_trabajo("tranviario" if tranvia else "mercancias" if x.get("tipo") == "mercancias" else "maquinista"))


def _ayuda_oferta(p, o):
    t = tr("Paga unos {n} euros, más los extras por puntualidad y por marcha suave.").format(n=paga_estimada(p, o))
    if o["contrarreloj"]:
        t += " " + tr("Si llegas a la hora a todas las paradas, cobras además un {n} por ciento.").format(n=AJ.entero("contrarreloj_extra"))
    lic = licencia_motivo(p, o["linea"])
    if lic:
        t += " " + lic
    if o["hora"] > p.reloj + 0.5:
        t += " " + tr("Sale a las {hora}: esperarás en el andén.").format(hora=hora_txt(o["hora"]))
    return t


def como_funciona(p, tranvia=False):
    p.decir(tr("Desde la cabina, el vehículo va solo por la vía y tú llevas la velocidad. Flecha arriba da tracción y flecha abajo frena, un punto cada vez; Espacio es el freno de emergencia. "
               "La H toca la bocina, o la campana del tranvía. La P abre y cierra las puertas en el andén y la A anuncia la próxima parada. Intro dice cómo vas, Tabulador lo que viene, "
               "W la velocidad y T el horario. Inicio llama al puesto de mando. El juego avisa de las señales en verde, amarillo o rojo, de los límites, las curvas, los pasos a nivel y del andén, "
               "y hay que parar con la cabeza en la marca. Con mando: los gatillos o la cruceta arriba y abajo llevan el manipulador, {x} es la bocina, {y} las puertas, "
               "{rb} la megafonía, {a} cómo vas y {b} el menú.").format(**{b: __import__("juego.mando", fromlist=["x"]).boton_txt(b) for b in ("a", "b", "x", "y", "rb")}) + " " +
            (tr("En el tranvía no hay pasos a nivel: hay semáforos en los cruces y curvas cerradas, y cada parada está muy cerca de la anterior.") if tranvia else
             tr("Un tren de mercancías pesa mucho: empieza a frenar con tiempo.")), True)


# ====================================================================== robar con la F
def robar_cercano(p, cerca_veh=None):
    """La F junto a un tranvía parado en su parada o a un tren parado en la estación: te lo llevas. Devuelve True si había uno."""
    j = p.j
    if j.veh:
        return False
    x, y = p.pos()
    m = p.mundo
    radio = AJ("robo_radio")
    candidato = None
    for t in getattr(p, "tranvias", []):
        if t.get("a_bordo") or getattr(m, "via_largo", 0) <= 0:
            continue
        tx, ty = m.via_punto(t["s"])
        d = math.hypot(tx - x, ty - y)
        if d <= radio and (candidato is None or d < candidato[0]):
            candidato = (d, "tranvia", t)
    t = getattr(p, "tren", None)
    if t is not None and getattr(m, "tren_eje", None) is not None:
        mod = modelo_de_tipo("tren")
        cab = t["s"]
        cola = cab - mod["largo"] * t["sentido"]
        a, b = sorted((cab, cola))
        px = x if m.tren_eje == "H" else y
        py = y if m.tren_eje == "H" else x
        dx = max(a - px, 0.0, px - b)
        d = math.hypot(dx, py - m.tren_n * M.B)
        if d <= radio + 2 and (candidato is None or d < candidato[0]):
            candidato = (d, "tren", t)
    if candidato is None or (cerca_veh is not None and cerca_veh < candidato[0]):
        return False
    d, que, t = candidato
    mot = motivo(p, trabajo=False)
    if mot:
        _no(p, mot)
        return True
    if que == "tranvia":
        if t["espera"] <= 0:
            _no(p, tr("El tranvía va en marcha: espera a que pare en una parada."))
            return True
        ls = lineas(p, "tranvia", m.id)
        if not ls:
            return False
        linea = dict(ls[0])
        rng = random.Random()
        R = recorrido_tranvia(p, linea, t["s"], None, "robo", rng)
        t["a_bordo"] = True
        if t.get("canal") is not None:
            t["canal"].parar()
            t["canal"] = None
        p.delito(AJ("robo_puntos"), tr("robo de un tranvía"), siempre=True)
        if m.policia:
            p.poner_busqueda(max(p.j.estrellas, AJ.entero("robo_busqueda")))
        sv = {"modo": "robo", "linea": linea, "R": R, "rng": rng, "sucesos": plan_sucesos(R, "tranvia", "robo", rng, p.app.cfg), "tranvia_mundo": t}
        p.app.abrir(Cabina(p, sv))
        return True
    if not t["parado"]:
        _no(p, tr("El tren va en marcha: solo se puede subir a la cabina cuando está parado en la estación."))
        return True
    rutas = [r for x in lineas(p, "pasajeros", m.id) for r in sentidos(p, x, m.id)]
    if not rutas:
        _no(p, tr("Este tren no tiene adónde ir: la vía no lleva a ninguna otra estación."))
        return True
    rng = random.Random()
    linea_ruta = [(x, r) for x in lineas(p, "pasajeros", m.id) for r in sentidos(p, x, m.id)]
    linea, ruta = rng.choice(linea_ruta)
    ruta = ruta[:2]
    R = recorrido_tren(p, linea, ruta, "robo", rng)
    if t.get("canal") is not None:
        t["canal"].parar()
    p.tren = None
    p.delito(AJ("robo_puntos"), tr("robo de un tren"), siempre=True)
    if m.policia:
        p.poner_busqueda(max(p.j.estrellas, AJ.entero("robo_busqueda")))
    sv = {"modo": "robo", "linea": linea, "R": R, "rng": rng, "sucesos": plan_sucesos(R, linea.get("tipo", "pasajeros"), "robo", rng, p.app.cfg)}
    p.app.abrir(Cabina(p, sv))
    return True
