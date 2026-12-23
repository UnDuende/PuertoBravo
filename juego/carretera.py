"""Carreteras entre localidades, tráileres y encargos de carga (issue 156).

- Las carreteras: al tomar una salida en un vehículo, la carretera se puede conducir de verdad (carretera_viaje.py), con
  sus tramos (autovía de varios carriles, nacional, puertos de montaña, cerros y caminos de terracería), el tráfico, los
  sucesos y las paradas: áreas de descanso, gasolineras para tráileres, básculas, miradores y ventas. Los puentes, los
  túneles, los pasos a nivel, los cruces, el tiempo y el tráfico de frente están en carretera_entorno.py. Aquí se arma la
  ruta de cada carretera a partir de los datos.
- El tráiler: un vehículo con caja (marca «trailer» en vehiculos.json) que se compra en las centrales de cargas. Motor
  diésel, bocina de aire, freno de aire al soltar el pedal y el pitido de la marcha atrás. Lo que carga pesa: acelera y
  frena peor, y en las subidas y las bajadas se nota.
- Los encargos: en las centrales de cargas se elige una carga (normal, frágil, refrigerada o peligrosa) para llevarla a
  otra localidad por carretera. Se cobra al descargar delante del destino. La frágil sufre con los golpes, los baches y
  los frenazos; la refrigerada tiene plazo; la peligrosa paga más, pero un golpe fuerte la derrama. Con sobrepeso paga
  más, y las básculas abiertas lo descubren.

Los números, las frases, los tramos, las carreteras, los sucesos y las cargas están en data/datos/carreteras.json y en el
editor. Subsistema p.sis.carretera; lo que se guarda va en j.carretera (estado_carretera.py). Solo sin conexión.
"""
import math
import random

import pygame

from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_carretera", {
    "compresion": 8, "acelerado": 4, "largo_larga": 2.0, "largo_muy_larga": 3.0,
    "acel_base": 0.35, "freno_base": 0.5, "roce": 1.5, "freno_motor": 2.5, "pendiente_fuerza": 0.08, "ton_ref": 20,
    "firme_factor": 0.6, "bache_cada_km": 0.4, "bache_dano": 1.5,
    "calor_sube": 9, "calor_baja": 5, "calor_aviso": 60, "calor_fatiga": 0.35,
    "trafico_poco": 0.4, "trafico_mucho": 1.8, "trafico_vista": 0.25, "trafico_aviso": 0.12, "trafico_choque": 0.015, "carril_libre": 0.04,
    "dano_choque": 0.6, "dano_frontal": 45, "suceso_cada_km": 10, "suceso_aviso": 0.4,
    "aviso_lejos": 2.0, "aviso_cerca": 0.5, "vel_parada": 35, "ventana_parada": 0.2,
    "autonomia_km": 500, "precio_gasoleo": 1.3, "cafe_precio": 2, "comida_precio": 12, "descanso_horas": 1, "dormir_horas": 7,
    "animo_mirador": 4, "animo_descanso": 2,
    "fm_sobre": 3, "fm_bajo": 8, "piloto_respeta_s": 60, "reductora_vel": 8, "reductora_acel": 1.2, "arcen_vel": 20,
    "vent_aire": 0.3, "vent_rodar": 1.6, "vent_trafico": 1.8, "vent_ambiente": 0.3, "ambiente_cerrado": 0.04,
    "trayecto_ritmo": 4, "trayecto_aviso_km": 10, "trayecto_cerca_km": 2, "trayecto_reserva_pct": 20,
}, {
    "frases_empieza": [tr("Tomas {carretera} hacia {destino}: {km}. {tramo}")],
    "frases_tramo": [tr("Empieza {tramo}: {carriles}, a {limite} por hora como mucho.")],
    "frases_subida": [tr("Empieza la subida: un {pendiente} por ciento durante {km}.")],
    "frases_bajada": [tr("Empieza la bajada: un {pendiente} por ciento durante {km}. Con carga, cuidado con los frenos.")],
    "frases_tierra": [tr("Se acaba el asfalto: camino de tierra. Las piedras y los baches se notan.")],
    "frases_asfalto": [tr("Vuelves al asfalto.")],
    "frases_parada_lejos": [tr("{parada} a {km}, por la derecha.")],
    "frases_parada_cerca": [tr("{parada} a quinientos metros. Para entrar, ponte en el carril derecho y baja de {vel} por hora.")],
    "frases_parada_entras": [tr("Entras en {parada} y paras.")],
    "frases_parada_pasada": [tr("Has pasado de largo {parada}.")],
    "frases_bascula_abierta": [tr("La báscula está abierta: los camiones cargados tienen que pasar.")],
    "frases_bascula_cerrada": [tr("La báscula está cerrada hoy.")],
    "frases_bascula_saltada": [tr("Te has saltado la báscula abierta con el tráiler cargado. Si te para un control, te multan.")],
    "frases_pesaje": [tr("La plataforma cruje bajo las ruedas. El visor marca {peso} toneladas, con un máximo de {maximo}.")],
    "frases_pesaje_bien": [tr("Todo en regla. El encargado te despide con la mano.")],
    "frases_pesaje_mal": [tr("Vas con sobrepeso. El agente de tráfico rellena la denuncia.")],
    "frases_control": [tr("Un control de tráfico te hace parar en el arcén. Te piden el tique de la báscula.")],
    "frases_trafico_delante": [tr("{que} delante, en tu carril, más lento que tú.")],
    "frases_trafico_bloquea": [tr("No puedes cambiar de carril: viene alguien por ahí.")],
    "frases_choque_trafico": [tr("¡Golpeas por detrás a {que}!")],
    "frases_frontal": [tr("¡Choque de frente contra {que} que venía por su carril!")],
    "frases_frente_aviso": [tr("¡Viene {que} de frente por ese carril!")],
    "frases_calor": [tr("Los frenos se calientan y huelen a quemado. Suelta el pedal y usa el freno motor con la B.")],
    "frases_fatiga": [tr("¡Los frenos ya casi no frenan! Freno motor con la B y aparta el pie del pedal.")],
    "frases_frenos_bien": [tr("Los frenos se han enfriado.")],
    "frases_bache": [tr("Un bache te sacude entero.")],
    "frases_seco": [tr("Te has quedado sin combustible en plena carretera. La asistencia te trae lo justo para llegar, y te lo cobra.")],
    "frases_llegas": [tr("Tras {km} de carretera llegas a {destino}. Son las {hora}.")],
    "frases_vuelta": [tr("Das la vuelta en el siguiente cambio de sentido y vuelves a {origen}.")],
    "frases_mirador": [tr("Te asomas a la barandilla. Abajo se ve toda la comarca: los pueblos, la costa y el humo de las chimeneas.")],
    "frases_descanso": [tr("Estiras las piernas, te lavas la cara y vuelves a la cabina más despejad[o|a].")],
    "frases_cafe": [tr("Un café solo en la barra, entre camioneros que hablan del tiempo.")],
    "frases_comida": [tr("Plato del día en el mesón: lentejas, pan y un buen vaso de agua.")],
    "frases_dormir": [tr("Echas las cortinas de la cabina y duermes de un tirón.")],
    "frases_repostar": [tr("El surtidor de gasóleo profesional llena el depósito: {litros} litros, {euros}.")],
    "nombres_descanso": [tr("Área de descanso El Pinar")],
    "nombres_gasolinera": [tr("Estación de servicio para tráileres La Parada")],
    "nombres_bascula": [tr("Báscula de control de pesos")],
    "nombres_mirador": [tr("Mirador del Cerro")],
    "nombres_venta": [tr("Venta del Camino")],
    "nombres_trafico_coche": [tr("un coche")],
    "nombres_trafico_camion": [tr("un camión")],
    "frases_fm_respeta": [tr("El piloto deja el freno motor como dices hasta que acabe este tramo.")],
    "frases_fm_piloto": [tr("El piloto vuelve a llevar el freno motor.")],
    "frases_trayecto_empieza": [tr("Tomas {carretera} hacia {destino} y dejas que el vehículo vaya solo: {km}, unos {tiempo} de viaje. "
                                   "Pulsa Intro si quieres llegar ya; cualquier otra tecla dice cómo vas.")],
    "frases_trayecto_km": [tr("Kilómetro {km}: quedan {falta} hasta {destino}, unos {tiempo}.")],
    "frases_trayecto_cerca": [tr("Ya casi estás: {destino} queda a {falta}.")],
    "frases_trayecto_parada": [tr("{parada} a quinientos metros. Si quieres parar, pulsa la P.")],
    "frases_trayecto_entra": [tr("{parada} a quinientos metros. El piloto se pone a la derecha para entrar.")],
    "frases_trayecto_bascula": [tr("{parada} está abierta y llevas el tráiler cargado: el piloto parará para pasar por ella.")],
    "frases_trayecto_gasolina": [tr("Queda poco combustible: el piloto parará en {parada}.")],
    "frases_trayecto_hasta": [tr("El viaje se adelanta hasta {parada}: con el tráiler cargado hay que pasar por ella antes de llegar.")],
    "frases_trayecto_buscado": [tr("Con la policía buscándote no hay atajos: el viaje sigue a su ritmo. El Tabulador te da el volante.")],
    "frases_trayecto_volante": [tr("Tomas el volante. El piloto automático sigue puesto: las flechas conducen, el Tabulador lo quita, Intro dice cómo vas "
                                   "y Escape abre el menú del viaje.")],
    "frases_trayecto_suelta": [tr("Sueltas el volante y el vehículo sigue solo, como un viaje: quedan unos {tiempo}. Intro llega ya.")],
}, cero=("pendiente_fuerza", "bache_cada_km", "bache_dano", "dano_choque", "suceso_cada_km", "cafe_precio", "comida_precio", "animo_mirador",
         "animo_descanso", "precio_gasoleo", "trafico_poco", "calor_sube", "piloto_respeta_s", "reductora_acel", "vent_aire", "vent_ambiente",
         "ambiente_cerrado", "trayecto_aviso_km", "trayecto_cerca_km", "trayecto_reserva_pct"))

AJT = Ajustes("ajuste_trailer", {
    "trailer_precio": 32000, "tara": 16, "peso_max": 40, "empresa_pct": 50, "paga_km": 9, "paga_ton": 0.03,
    "peligrosa_paga": 1.8, "sobrepeso_paga": 1.4, "sobrepeso_pct": 25, "refrigerada_paga": 1.3, "fragil_paga": 1.2,
    "multa_sobrepeso": 600, "puntos_sobrepeso": 2, "multa_bascula": 400, "puntos_bascula": 2, "multa_vertido": 1500, "bascula_abierta_pct": 60,
    "control_pct": 40, "frio_horas_extra": 2, "frio_pct_hora": 15, "fragil_golpe": 0.8, "fragil_bache": 4, "fragil_frenazo": 3,
    "peligrosa_umbral": 30, "cancelar_multa": 150, "radio_entrega": 18, "ofertas": 4, "carga_minutos": 30, "marcha_atras_cada": 0.9,
}, {
    "frases_compra": [tr("El {nombre} es tuyo: cabina con litera, motor diésel y una caja de trece metros. Te espera en la puerta.")],
    "frases_empresa": [tr("Te dan las llaves de un tráiler de la empresa. Lo que ganes, a medias con la central.")],
    "frases_carga": [tr("La carretilla mete los palés en la caja y te firman el albarán: {carga}, {ton} toneladas, para {destino}.")],
    "frases_entrega": [tr("Descargas en {destino}. Te firman el albarán y cobras {euros}.")],
    "frases_entrega_dano": [tr("La carga ha llegado al {estado} por ciento: te descuentan lo que falta.")],
    "frases_cerca_destino": [tr("Para el tráiler delante de {destino} para descargar.")],
    "frases_fragil_rota": [tr("Se oye cristal roto en la caja: algo de la carga frágil se ha roto.")],
    "frases_fria_mal": [tr("El termómetro de la caja sube: la carga refrigerada se está estropeando.")],
    "frases_peligrosa": [tr("La carga peligrosa se ha derramado tras el golpe. Llega la policía y te multan por el vertido: se acaba el encargo.")],
    "frases_cancela": [tr("Llamas a la central y anulas el encargo. Te cobran {euros} por las molestias.")],
    "frases_sin_trailer": [tr("Para cargar tienes que llegar con un tráiler, o coger uno de la empresa.")],
    "frases_explica": [tr("En la central de cargas te dan encargos: llevas la carga en el tráiler hasta otra localidad, por carretera, y cobras al descargar.")],
}, cero=("empresa_pct", "paga_ton", "sobrepeso_pct", "multa_sobrepeso", "puntos_sobrepeso", "multa_bascula", "puntos_bascula", "multa_vertido",
         "bascula_abierta_pct", "control_pct", "frio_horas_extra", "frio_pct_hora", "fragil_golpe", "fragil_bache", "fragil_frenazo",
         "peligrosa_umbral", "cancelar_multa", "carga_minutos"))

TIPOS_CARGA = ("normal", "fragil", "refrigerada", "peligrosa")
TIPOS_PARADA = ("descanso", "gasolinera", "bascula", "mirador", "venta")
TIPOS_SUCESO = ("obras", "animal")
TIPOS_ELEMENTO = ("puente", "tunel", "paso_nivel", "cruce")      # lo que hay por el camino (carretera_entorno.py)
LARGO_ELEMENTO = {"puente": 0.8, "tunel": 1.2, "paso_nivel": 0.0, "cruce": 0.0}      # kilómetros, si los datos no los dicen
FIRMES = ("asfalto", "tierra")
CONDUCIR = ("preguntar", "siempre", "viaje", "nunca")
LARGOS = ("normal", "larga", "muy_larga")
TRAFICOS = ("normal", "poco", "mucho", "sin")
PESOS = ("realista", "suave", "no")
DESTINOS = ("tienda", "negocio", "comida", "taller", "desguace", "pescaderia", "armeria", "monumento", "concesionario")
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _num(x, serie):
    try:
        n = float(x)
    except (TypeError, ValueError):
        return float(serie)
    return n if n == n else float(serie)


def mayus(t):
    """La primera letra en mayúscula, sin tocar las demás (capitalize() bajaría «la Autovía del Norte»)."""
    return t[:1].upper() + t[1:] if t else t


def km_txt(km):
    """Los kilómetros como se dicen: con una cifra decimal por debajo de diez (1,5), y sin ella si es entera."""
    km = max(0.0, float(km))
    if km >= 10:
        return str(int(round(km)))
    t = f"{km:.1f}"
    return t[:-2] if t.endswith(".0") else t.replace(".", ",")


def km_frase(km):
    """«1 kilómetro», «1,5 kilómetros», «30 kilómetros»."""
    t = km_txt(km)
    return tr("1 kilómetro") if t == "1" else tr("{n} kilómetros").format(n=t)


def nombre_tipo_carga(tipo):
    return {"fragil": tr("frágil"), "refrigerada": tr("refrigerada"), "peligrosa": tr("peligrosa")}.get(tipo, tr("normal"))


def nombre_parada(tipo):
    return {"descanso": tr("área de descanso"), "gasolinera": tr("gasolinera para tráileres"), "bascula": tr("báscula"),
            "mirador": tr("mirador"), "venta": tr("venta de carretera")}.get(tipo, tr("parada"))


def nombre_elemento(tipo):
    return {"puente": tr("el puente"), "tunel": tr("el túnel"), "paso_nivel": tr("el paso a nivel"), "cruce": tr("el cruce")}.get(tipo, "")


def carriles_txt(n):
    return tr("un carril por sentido") if n <= 1 else tr("{n} carriles por sentido").format(n=n)


def es_trailer(v):
    return v is not None and bool((getattr(v, "modelo", None) or {}).get("trailer"))


def es_central(l):
    return l is not None and (l.get("especial") if hasattr(l, "get") else None) == "central_cargas"


def modelo_trailer(datos):
    return next((mo for mo in datos.get("vehiculos", []) if isinstance(mo, dict) and mo.get("trailer")), None)


def factor_largo(p):
    largo = _cfg(p, "carretera_largo", "larga")
    return {"larga": AJ("largo_larga"), "muy_larga": AJ("largo_muy_larga")}.get(largo, 1.0)


def factor_trafico(p):
    t = _cfg(p, "carretera_trafico", "normal")
    return {"poco": AJ("trafico_poco"), "mucho": AJ("trafico_mucho"), "sin": 0.0}.get(t, 1.0)


def conducible(p, v):
    """¿Se puede conducir la carretera con este vehículo? En tierra, sin volar y sin conexión."""
    return (v is not None and not getattr(p, "en_servidor", False) and _cfg(p, "carretera_conducir", "preguntar") != "nunca"
            and not v.modelo.get("vuela") and not v.modelo.get("barco"))


# ====================================================================== la ruta
def _tramos_tipo(datos):
    return {str(t["id"]): t for t in datos.get("tramos_carretera", []) if isinstance(t, dict) and t.get("id")}


def _carretera_entre(datos, de, a):
    for c in datos.get("carreteras", []):
        if not isinstance(c, dict):
            continue
        if c.get("de") == de and c.get("a") == a:
            return c, False
        if c.get("de") == a and c.get("a") == de:
            return c, True
    return None, False


def _espejo(tid, tipos):
    """El tipo de tramo del otro sentido: la subida de ida es la bajada de vuelta."""
    for a, b in (("_sube", "_baja"), ("_baja", "_sube")):
        if tid.endswith(a) and tid[:-len(a)] + b in tipos:
            return tid[:-len(a)] + b
    return tid


def _generada(de, a, tipos):
    """Una carretera que no está en los datos (la de un mod): una nacional, a veces con un cerro o un camino de tierra."""
    rng = random.Random(f"carretera:{min(de, a)}:{max(de, a)}")
    tramos = [{"tipo": "nacional" if "nacional" in tipos else next(iter(tipos), ""), "parte": 4}]
    if "lomas_sube" in tipos and rng.random() < 0.5:
        tramos += [{"tipo": "lomas_sube", "parte": 2}, {"tipo": "lomas_baja", "parte": 2}]
    if "terraceria" in tipos and rng.random() < 0.3:
        tramos.append({"tipo": "terraceria", "parte": 2})
    paradas = [{"tipo": "gasolinera", "nombre": rng.choice(AJ.lista("nombres_gasolinera")), "en": 0.3},
               {"tipo": "bascula", "nombre": rng.choice(AJ.lista("nombres_bascula")), "en": 0.5},
               {"tipo": rng.choice(("descanso", "mirador", "venta")), "en": 0.75}]
    for q in paradas:
        q.setdefault("nombre", rng.choice(AJ.lista("nombres_" + q["tipo"])))
    elementos = [{"tipo": "puente", "en": 0.15}, {"tipo": "paso_nivel", "en": 0.4}]
    return {"id": f"{de}-{a}", "nombre": tr("la carretera"), "de": de, "a": a, "tramos": tramos, "paradas": paradas, "elementos": elementos}


def _elementos(c, al_reves, km):
    """Los puentes, los túneles, los pasos a nivel y los cruces de una carretera: dónde empieza cada uno, en km, y lo que mide."""
    out = []
    for x in c.get("elementos", []):
        if not isinstance(x, dict) or x.get("tipo") not in TIPOS_ELEMENTO:
            continue
        en = min(0.99, max(0.01, _num(x.get("en"), 0.5)))
        largo = 0.0 if x["tipo"] in ("paso_nivel", "cruce") else max(0.1, _num(x.get("largo"), LARGO_ELEMENTO[x["tipo"]]))
        out.append({"tipo": x["tipo"], "km": km * (1.0 - en) - largo if al_reves else km * en, "largo": largo, "nombre": str(x.get("nombre") or nombre_elemento(x["tipo"]))})
    return sorted(out, key=lambda x: x["km"])


def ruta(datos, de, a, km, dia=0):
    """La carretera de la localidad `de` a la `a`, con `km` de largo: su nombre, los tramos en orden (con dónde empieza y
    acaba cada uno, en km) y las paradas. En el otro sentido, los tramos van al revés y las subidas son bajadas."""
    tipos = _tramos_tipo(datos)
    c, al_reves = _carretera_entre(datos, de, a)
    if c is None:
        c, al_reves = _generada(de, a, tipos), False
    lista = [t for t in c.get("tramos", []) if isinstance(t, dict) and t.get("tipo") in tipos] or [{"tipo": next(iter(tipos), ""), "parte": 1}]
    if al_reves:
        lista = list(reversed(lista))
    total = sum(max(0.01, _num(t.get("parte"), 1)) for t in lista)
    tramos, ini = [], 0.0
    for t in lista:
        tid = _espejo(t["tipo"], tipos) if al_reves else t["tipo"]
        base = tipos.get(tid) or tipos.get(t["tipo"]) or {}
        largo = km * max(0.01, _num(t.get("parte"), 1)) / total
        pendiente = _num(base.get("pendiente"), 0)
        nombre = (t.get("nombre_vuelta") if al_reves else None) or t.get("nombre") or base.get("nombre") or tr("la carretera")
        tramos.append({"ini": ini, "fin": ini + largo, "tipo": tid, "nombre": str(nombre),
                       "carriles": max(1, int(_num(t.get("carriles", base.get("carriles")), 1))), "limite": max(10, int(_num(base.get("limite"), 90))),
                       "pendiente": pendiente, "firme": base.get("firme") if base.get("firme") in FIRMES else "asfalto",
                       "trafico": max(0.0, _num(base.get("trafico"), 2)), "camiones": max(0.0, _num(base.get("camiones"), 25)),
                       "contrario": max(0.0, _num(base.get("contrario"), 0)), "ambiente": str(base.get("ambiente") or "amb_campo")})
        ini += largo
    paradas = []
    for q in c.get("paradas", []):
        if not isinstance(q, dict) or q.get("tipo") not in TIPOS_PARADA:
            continue
        en = min(0.97, max(0.03, _num(q.get("en"), 0.5)))
        en = 1.0 - en if al_reves else en
        nombre = str(q.get("nombre") or AJ.lista("nombres_" + q["tipo"])[0])
        abierta = q["tipo"] == "bascula" and random.Random(f"bascula:{nombre}:{dia}").random() * 100 < AJT("bascula_abierta_pct")
        paradas.append({"km": km * en, "tipo": q["tipo"], "nombre": nombre, "desc": str(q.get("desc") or ""), "abierta": abierta})
    paradas.sort(key=lambda q: q["km"])
    return {"id": str(c.get("id") or ""), "nombre": str(c.get("nombre") or tr("la carretera")), "km": km, "tramos": tramos, "paradas": paradas,
            "elementos": _elementos(c, al_reves, km)}


def sucesos(datos):
    return [s for s in datos.get("sucesos_carretera", []) if isinstance(s, dict) and s.get("tipo") in TIPOS_SUCESO]


def cargas(datos):
    return [c for c in datos.get("cargas_trailer", []) if isinstance(c, dict) and c.get("id") and c.get("tipo") in TIPOS_CARGA]


# ====================================================================== el subsistema
@registrar
class Carretera(Subsistema):
    nombre = "carretera"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        self._t_pitido = 0.0
        self._frenaba = False
        self._salud = None
        self._lugar = None
        self._avisado_destino = False
        self._dicho_frio = False

    def en_linea(self):
        return bool(getattr(self.p, "en_servidor", False))

    def trailers(self):
        return _cfg(self.p, "trailers", True) is True and not self.en_linea()

    def basculas(self):
        return _cfg(self.p, "basculas", True) is True

    def modo_peso(self):
        m = _cfg(self.p, "trailer_peso", "realista")
        return m if m in PESOS else "realista"

    def encargo(self):
        return self.j.carretera.encargo or {}

    def ahora(self):
        return self.p.dia * 1440 + self.p.reloj

    # ------------------------------------------------------------------ lo que pesa
    def carga_t(self, v=None):
        """Las toneladas que lleva el tráiler, si lleva un encargo; con el peso de la carga quitado en Opciones, nada."""
        v = self.j.veh if v is None else v
        enc = self.encargo()
        if not es_trailer(v) or not enc or self.modo_peso() == "no":
            return 0.0
        return _num(enc.get("ton"), 0) * (0.5 if self.modo_peso() == "suave" else 1.0)

    def factor_peso(self, v):
        """Cuánto acelera y frena con lo que lleva: 1 vacío; con veinte toneladas (ton_ref), la mitad."""
        t = self.carga_t(v)
        return 1.0 / (1.0 + t / max(1.0, AJ("ton_ref"))) if t > 0 else 1.0

    def peso_total(self, v=None):
        v = self.j.veh if v is None else v
        return AJT("tara") + (_num(self.encargo().get("ton"), 0) if es_trailer(v) else 0.0)

    # ------------------------------------------------------------------ cada momento
    def _al_tiempo(self, minutos=0.0, dt=0.0):
        p, j = self.p, self.j
        self._anunciar_lugar()
        if self.en_linea():
            return
        v = j.veh
        if es_trailer(v):
            v.freno_carga = self.factor_peso(v)                 # sistemas.factor_frenada lo usa al frenar
            self._sonidos_trailer(v, dt)
            if self.encargo():
                self._vigilar_golpes(v)
        else:
            self._salud = None
        if self.encargo():
            self._vigilar_frio(minutos)
            self._mirar_entrega(v)

    def _anunciar_lugar(self):
        """La partida dice el nombre al llegar; a los sitios de esto, que se entra con Intro (también al volante)."""
        l = getattr(self.p, "lugar_act", None)
        if l is self._lugar:
            return
        self._lugar = l
        if l is not None and (es_central(l) or l.get("especial") == "parque_rampas"):
            self.p.decir(tr("Pulsa Intro para entrar, también al volante."))

    def _sonidos_trailer(self, v, dt):
        p = self.p
        teclas = getattr(p.app, "teclas", ())
        if v.vel < -0.3:                                         # marcha atrás: el pitido de aviso
            self._t_pitido -= dt
            if self._t_pitido <= 0:
                self._t_pitido = AJT("marcha_atras_cada")
                p.son("marcha_atras", xy=(v.x, v.y), vol=0.5)
        else:
            self._t_pitido = 0.0
        frena = (pygame.K_DOWN in teclas or pygame.K_SPACE in teclas) and v.vel > 2
        if frena:
            self._frenaba = True
        elif self._frenaba:                                      # al soltar el freno, el soplido del aire
            self._frenaba = False
            p.son("freno_aire", vol=0.6)

    def _vigilar_golpes(self, v):
        salud = float(v.salud)
        if self._salud is not None and salud < self._salud:
            self.golpe(self._salud - salud)
        self._salud = salud

    def golpe(self, dano):
        """Un golpe del tráiler con la carga dentro: la frágil se rompe y la peligrosa, si el golpe es fuerte, se derrama."""
        enc, v = self.encargo(), self.j.veh
        if not enc:
            return
        if enc.get("tipo") == "fragil":
            self.danar_carga(dano * AJT("fragil_golpe"))
        if enc.get("tipo") == "peligrosa" and v is not None and v.salud <= getattr(v, "salud_max", v.modelo["salud"]) * AJT("peligrosa_umbral") / 100.0:
            self.derrame()

    def danar_carga(self, puntos):
        enc = self.encargo()
        if not enc or puntos <= 0:
            return
        antes = float(enc.get("estado", 100))
        enc["estado"] = max(0.0, antes - puntos)
        if int(antes // 10) != int(enc["estado"] // 10):
            self.p.son("cristal", vol=0.5)
            self.p.decir(AJT.frase("frases_fragil_rota"))

    def _vigilar_frio(self, minutos):
        enc = self.encargo()
        if enc.get("tipo") != "refrigerada" or enc.get("plazo") is None or self.ahora() <= enc["plazo"]:
            return
        if not self._dicho_frio:
            self._dicho_frio = True
            self.p.decir(AJT.frase("frases_fria_mal"))
        enc["estado"] = max(0.0, float(enc.get("estado", 100)) - AJT("frio_pct_hora") * minutos / 60.0)

    def derrame(self):
        p = self.p
        self.j.carretera.encargo = {}
        p.son("explosion", vol=0.4)
        p.decir(AJT.frase("frases_peligrosa"), True)
        p.multar(tr("un vertido de mercancía peligrosa"), AJT.entero("multa_vertido"), 0)
        perdido = p.sis.contrabando.perder_alijo()               # lo escondido se pierde con la carga
        if perdido:
            p.decir(perdido)

    def _mirar_entrega(self, v):
        p, enc = self.p, self.encargo()
        if enc.get("mapa") != p.mundo.id or not es_trailer(v):
            self._avisado_destino = False
            return
        l = p.lug(enc.get("destino"))
        if l is None:
            return
        d = math.hypot(l.x - v.x, l.y - v.y)
        if d < AJT("radio_entrega") * 3 and not self._avisado_destino:
            self._avisado_destino = True
            p.decir(AJT.frase("frases_cerca_destino", destino=l.nombre))
        if d < AJT("radio_entrega") and abs(v.vel) < 1:
            self.entregar(l)

    def entregar(self, l):
        p, est = self.p, self.j.carretera
        enc = self.encargo()
        estado = max(0.0, min(100.0, float(enc.get("estado", 100))))
        paga = int(round(_num(enc.get("paga"), 0) * estado / 100.0))
        est.encargo = {}
        est.entregas += 1
        est.ganado += paga
        self._dicho_frio = False
        self._avisado_destino = False
        p.son("carga_cajas", vol=0.7)
        p.son("suministro_entrega", cat="interfaz", vol=0.6)
        if paga > 0:
            p.j.dinero += paga
            p.j.stats["dinero_ganado"] = p.j.stats.get("dinero_ganado", 0) + paga
        texto = AJT.frase("frases_entrega", destino=l.nombre, euros=euros(paga))
        if estado < 99.5:
            texto += " " + AJT.frase("frases_entrega_dano", estado=int(estado))
        if p.gps and p.gps.get("nombre") == l.nombre:
            p.cancelar_gps()
        p.decir(texto, True)
        p.sis.contrabando.al_entregar(l)                         # y lo que iba escondido entre la carga (contrabando_pesado.py)

    # ------------------------------------------------------------------ la central de cargas
    def ofertas(self, l):
        """Los encargos de hoy en esta central: siempre los mismos durante el día."""
        p = self.p
        lista_cargas = cargas(p.datos)
        kms = p.km_por_tierra(p.mundo.id)
        mapas = [m for m, km in kms.items() if m != p.mundo.id and m in p.mapas and p.mapas[m].tipo not in ("mar", "recinto", "isla") and p.mapa_jugable(m)]
        if not lista_cargas or not mapas:
            return []
        rng = random.Random(f"cargas:{p.j.semilla}:{p.dia}:{l.id}")
        out = []
        for _ in range(max(1, AJT.entero("ofertas"))):
            c = rng.choices(lista_cargas, weights=[max(0.0, _num(x.get("peso"), 1)) or 0.01 for x in lista_cargas])[0]
            mapa = rng.choice(sorted(mapas))
            sitios = sorted((q for q in p.mapas[mapa].lugares.values() if es_central(q)), key=lambda q: q.id)
            if not sitios or rng.random() < 0.5:
                sitios = sorted((q for q in p.mapas[mapa].lugares.values() if q.tipo in DESTINOS and "xy" not in q.d and not getattr(q, "interior", False)
                                 and not (q.tipo == "monumento" and not es_central(q))), key=lambda q: q.id) or sitios
            if not sitios:
                continue
            dest = rng.choice(sitios)
            ton = rng.randint(int(_num(c.get("ton_min"), 5)), max(int(_num(c.get("ton_min"), 5)), int(_num(c.get("ton_max"), 15))))
            sobrepeso = c["tipo"] == "normal" and rng.random() * 100 < AJT("sobrepeso_pct")
            if sobrepeso:
                ton = max(ton, int(AJT("peso_max") - AJT("tara")) + rng.randint(2, 6))
            km = kms[mapa] * factor_largo(p)
            mult = {"fragil": AJT("fragil_paga"), "refrigerada": AJT("refrigerada_paga"), "peligrosa": AJT("peligrosa_paga")}.get(c["tipo"], 1.0)
            paga = km * AJT("paga_km") * (1.0 + ton * AJT("paga_ton")) * mult * (AJT("sobrepeso_paga") if sobrepeso else 1.0)
            out.append({"carga": c["id"], "nombre": str(c.get("nombre") or c["id"]), "tipo": c["tipo"], "ton": ton, "destino": dest.id, "mapa": mapa,
                        "km": round(km, 1), "paga": int(round(paga / 10.0) * 10), "sobrepeso": sobrepeso, "desc": str(c.get("desc") or ""),
                        "plazo_h": round(km / 60.0 + AJT("frio_horas_extra"), 1) if c["tipo"] == "refrigerada" else None})
        return out

    def oferta_txt(self, o):
        dest = self.p.lug(o["destino"])
        donde = tr("{lugar}, en {mapa}").format(lugar=dest.nombre, mapa=self.p.mapas[o["mapa"]].nombre) if dest else self.p.mapas[o["mapa"]].nombre
        return tr("{tipo}: {ton} toneladas de {nombre} a {donde}, {km} kilómetros, {euros}").format(
            tipo=mayus(nombre_tipo_carga(o["tipo"])), ton=o["ton"], nombre=o["nombre"], donde=donde, km=int(round(o["km"])), euros=euros(o["paga"]))

    def oferta_ayuda(self, o):
        partes = [o["desc"]] if o.get("desc") else []
        if o.get("plazo_h"):
            partes.append(tr("Hay que entregarla en menos de {h} horas de juego; después se va estropeando.").format(h=o["plazo_h"]))
        if o.get("sobrepeso"):
            partes.append(tr("Va con sobrepeso: paga más, pero si una báscula abierta te pesa, o un control te para tras saltártela, te multan."))
        partes.append(tr("Con un tráiler de la empresa cobras la mitad."))
        return " ".join(partes)

    def aceptar(self, o, empresa=False):
        """Carga el encargo en el tráiler que llevas. Devuelve el texto de lo que ha pasado."""
        p, j = self.p, self.j
        v = j.veh
        if self.encargo():
            return tr("Ya llevas un encargo. Entrégalo, o anúlalo aquí mismo.")
        if not es_trailer(v):
            return AJT.frase("frases_sin_trailer")
        if abs(v.vel) > 1:
            return tr("Para el tráiler primero.")
        p.son("carga_cajas", vol=0.8)
        p.pasar_horas(AJT("carga_minutos") / 60.0)
        enc = dict(o, estado=100.0, desde=self.ahora(), empresa=bool(empresa or getattr(v, "empresa", False)), saltadas=0, pesado=False)
        enc["plazo"] = self.ahora() + o["plazo_h"] * 60 if o.get("plazo_h") else None
        if enc["empresa"]:
            enc["paga"] = int(round(o["paga"] * AJT("empresa_pct") / 100.0))
        j.carretera.encargo = enc
        self._dicho_frio = False
        self._salud = float(v.salud)
        dest = p.lug(o["destino"])
        texto = AJT.frase("frases_carga", carga=o["nombre"], ton=o["ton"], destino=dest.nombre if dest else p.mapas[o["mapa"]].nombre)
        if dest is not None:
            p.gps_a_lugar(dest, callar=True)
        return texto

    def comprar(self, l):
        p = self.p
        mo = modelo_trailer(p.datos)
        if mo is None:
            return tr("Ahora no hay ningún tráiler a la venta.")
        if not p.pagar(AJT.entero("trailer_precio")):
            return ""
        x, y, d = p.mundo.plaza_junto_a(l)
        v = p.crear_vehiculo(mo["id"], x, y, d, None)
        v.propio = True
        p.hacer_mio(v, callar=True)
        p.son("mision_ok", cat="interfaz")
        return AJT.frase("frases_compra", nombre=mo["nombre"])

    def de_la_empresa(self, l):
        """Un tráiler de la central, para quien no tiene: te subes y cobras la mitad."""
        p = self.p
        mo = modelo_trailer(p.datos)
        if mo is None:
            return None
        if p.j.veh is not None:
            p.salir_vehiculo()
        x, y, d = p.mundo.plaza_junto_a(l)
        v = p.crear_vehiculo(mo["id"], x, y, d, None)
        v.empresa = True
        p.j.x, p.j.y = v.x, v.y
        p._subir(v, False, callar=True)
        p.decir(AJT.frase("frases_empresa"))
        return v

    def cancelar(self):
        p = self.p
        if not self.encargo():
            return tr("No llevas ningún encargo.")
        multa = min(p.j.dinero, AJT.entero("cancelar_multa"))
        p.j.dinero -= multa
        self.j.carretera.encargo = {}
        p.quitar_gps_auto(fin=True)
        p.sis.contrabando.al_anular()
        return AJT.frase("frases_cancela", euros=euros(multa))

    def encargo_txt(self):
        enc = self.encargo()
        if not enc:
            return tr("No llevas ningún encargo.")
        dest = self.p.lug(enc.get("destino"))
        t = tr("Llevas {ton} toneladas de {nombre}, carga {tipo}, para {destino}. Te pagarán {euros}.").format(
            ton=enc.get("ton"), nombre=enc.get("nombre"), tipo=nombre_tipo_carga(enc.get("tipo")), destino=dest.nombre if dest else "?",
            euros=euros(int(_num(enc.get("paga"), 0) * float(enc.get("estado", 100)) / 100.0)))
        if float(enc.get("estado", 100)) < 99.5:
            t += " " + tr("La carga está al {n} por ciento.").format(n=int(enc["estado"]))
        if enc.get("plazo") is not None:
            falta = (enc["plazo"] - self.ahora()) / 60.0
            t += " " + (tr("Quedan {h} horas de plazo.").format(h=km_txt(falta)) if falta > 0 else tr("Se ha pasado el plazo: se estropea."))
        return t

    # ------------------------------------------------------------------ la báscula y los controles
    def pesar(self):
        """Pasar por la báscula: dice el peso y, con sobrepeso, la multa. Lo que pesa sin un tráiler cargado no cuenta."""
        p, v, enc = self.p, self.j.veh, self.encargo()
        if not es_trailer(v) or not enc:
            return tr("Aquí solo se pesan los camiones cargados. Sigue tu camino.")
        p.son("bascula_camion", vol=0.7)
        enc["pesado"] = True
        peso = self.peso_total(v)
        texto = AJ.frase("frases_pesaje", peso=int(round(peso)), maximo=int(AJT("peso_max")))
        if peso > AJT("peso_max") and self.basculas():
            p.decir(texto + " " + AJ.frase("frases_pesaje_mal"), True)
            p.multar(tr("circular con sobrepeso"), AJT.entero("multa_sobrepeso"), AJT.entero("puntos_sobrepeso"))
            return ""
        return texto + " " + AJ.frase("frases_pesaje_bien")

    def bascula_saltada(self):
        enc = self.encargo()
        if enc and es_trailer(self.j.veh) and self.basculas():
            enc["saltadas"] = int(enc.get("saltadas", 0)) + 1
            self.p.decir(AJ.frase("frases_bascula_saltada"))

    def control_al_llegar(self, azar=_AZAR):
        """Al llegar a una localidad tras saltarte básculas abiertas, a veces te para un control y te multa."""
        p, enc = self.p, self.encargo()
        if not enc or not self.basculas() or int(enc.get("saltadas", 0)) <= 0:
            return False
        if azar.random() * 100 >= AJT("control_pct"):
            return False
        enc["saltadas"] = 0
        p.son("emisora", vol=0.5)
        p.decir(AJ.frase("frases_control"))
        p.multar(tr("saltarte una báscula abierta"), AJT.entero("multa_bascula"), AJT.entero("puntos_bascula"))
        if self.peso_total() > AJT("peso_max"):
            p.multar(tr("circular con sobrepeso"), AJT.entero("multa_sobrepeso"), AJT.entero("puntos_sobrepeso"))
        p.sis.contrabando.al_control(azar)                       # y puede mirar la caja (contrabando_pesado.py)
        return True


def opciones(si_no, lista_p, D):
    """Las opciones, en Movimiento y conducción (menus_opciones.py)."""
    conducir = D("carretera_conducir", cuando=lambda c: c["carretera_conducir"] != "nunca")
    return [lista_p("carretera_conducir", tr("Conducir las carreteras entre localidades"),
                    {"preguntar": tr("preguntar en cada salida"), "siempre": tr("siempre"), "viaje": tr("siempre como un viaje, sin conducir"),
                     "nunca": tr("nunca, se llega de un salto")},
                    tr("Al tomar una salida de la localidad en un vehículo, la carretera se puede conducir de verdad: autovías de varios carriles, carreteras "
                       "nacionales, puertos de montaña, cerros y caminos de terracería, con tráfico, obras, animales, áreas de descanso, gasolineras para "
                       "tráileres, básculas, miradores y ventas. Arriba acelera, abajo frena, izquierda y derecha cambian de carril, el Tabulador pone el "
                       "piloto automático y F1 lo explica todo. También se puede hacer como un viaje en autobús o en taxi: el vehículo va solo, se oyen el "
                       "motor y el camino, se dicen los kilómetros y el tiempo, pasan el tiempo y el combustible del trayecto, e Intro llega ya, con lo que "
                       "cueste. Con «preguntar en cada salida», que es lo de serie, eliges al salir si la conduces, la haces como un viaje o llegas de un "
                       "salto; con siempre, se conduce; con siempre como un viaje, va sola; con nunca, se llega de un salto, como antes. "
                       "Cámbialo con las flechas izquierda y derecha.")),
            lista_p("carretera_largo", tr("Lo largas que son las carreteras"),
                    {"normal": tr("como en el mapa"), "larga": tr("largas, el doble"), "muy_larga": tr("muy largas, el triple")},
                    tr("Los kilómetros de cada carretera que conduces, y con ellos lo que se paga por un encargo de carga. Con «largas, el doble», que es "
                       "lo de serie, los viajes se notan de verdad. La N acelera el viaje con el piloto automático. Cámbialo con las flechas izquierda y derecha."),
                    depende=conducir),
            lista_p("carretera_trafico", tr("Tráfico en la carretera"),
                    {"normal": tr("normal"), "poco": tr("poco"), "mucho": tr("mucho"), "sin": tr("sin tráfico")},
                    tr("Cuántos vehículos te encuentras al conducir una carretera: los que van más lentos en tu carril, a los que hay que adelantar, y los "
                       "que vienen de frente en las carreteras de un carril. Con sin tráfico, la carretera es tuya. Cámbialo con las flechas izquierda y derecha."),
                    depende=conducir),
            si_no("trailers", tr("Tráileres y encargos de carga"),
                  tr("Con sí, que es lo de serie, en las centrales de cargas de Puerto Bravo, San Lucero y Monteferro se compra un tráiler con caja, "
                     "con motor diésel, bocina de aire, freno de aire y el pitido de la marcha atrás, o se coge uno de la empresa, y se hacen encargos: "
                     "llevar una carga normal, frágil, refrigerada o peligrosa a otra localidad por carretera, y cobrar al descargar delante del destino. "
                     "Con no, las centrales no te dan trabajo. En un servidor en línea no hay tráileres.")),
            lista_p("trailer_peso", tr("El peso de la carga del tráiler"),
                    {"realista": tr("realista"), "suave": tr("suave, la mitad"), "no": tr("no se nota")},
                    tr("Con realista, que es lo de serie, lo que carga el tráiler hace que acelere y frene peor, que suba las cuestas despacio y que en las "
                       "bajadas largas los frenos se calienten si no usas el freno motor, con la B. Con suave, se nota la mitad. Con no se nota, el tráiler va "
                       "igual cargado que vacío. Cámbialo con las flechas izquierda y derecha."), depende=D("trailers")),
            si_no("basculas", tr("Básculas y controles de peso"),
                  tr("Con sí, que es lo de serie, en las carreteras hay básculas; si están abiertas, el tráiler cargado tiene que pasar: con sobrepeso, multa. "
                     "Si te la saltas, al llegar a la siguiente localidad te puede parar un control y multarte. Con no, las básculas pesan, pero nunca multan."),
                  depende=D("trailers")),
            si_no("carretera_bajarse", tr("Bajarse a explorar en la carretera"),
                  tr("Con sí, que es lo de serie, en el viaje por carretera la F te aparta al arcén y te bajas a explorar a pie: los cerros, el monte "
                     "o el campo, según el tramo. Hay miradores, arroyos, fuentes, ermitas, animales y fruta silvestre; las flechas te llevan, Intro dice "
                     "lo que hay cerca, la V dónde queda el vehículo, que suena con las luces de emergencia, y Escape o la F te suben y sigues el viaje. "
                     "Con el piloto puesto, la F le pide que se aparte y pare. Con no, solo se para en las paradas."), depende=conducir),
            si_no("carretera_bajarse_multa", tr("Multa por dejar el vehículo mucho rato en el arcén"),
                  tr("Con sí, que es lo de serie, si te alejas mucho del vehículo aparcado en el arcén y tardas en volver, puede pasar una patrulla de "
                     "tráfico y multarte por dejarlo mal parado. Con no, nunca te multan por eso."), depende=D("carretera_bajarse")),
            si_no("carretera_ventanillas", tr("Las ventanillas en la carretera"),
                  tr("Con sí, que es lo de serie, en el viaje por carretera Mayúsculas P sube y baja las ventanillas, como en la ciudad. Bajadas, se oye "
                     "más el aire, el camino, el tráfico y el campo; subidas, casi nada de fuera. Intro dice cómo van. Con no, van siempre subidas. "
                     "Si quitas las ventanillas del vehículo en Opciones, tampoco se bajan en la carretera."), depende=conducir)]

