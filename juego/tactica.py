"""Información táctica y mercado negro (versión 1.8.1): lo que se ve, lo que se oye y lo que se paga en la calle.

- Información táctica (Mayúsculas T): a pie o al volante, el semáforo más cercano hacia donde vas, de qué color está para
  ti y cuántos segundos le faltan para cambiar; y si te busca la policía, a cuántos metros y hacia dónde está la patrulla
  o el agente más cercano, si viene hacia ti, y cuánto te falta para perderlos.
- Mirar por la ventanilla (Mayúsculas I, a pie, junto a un coche aparcado): el modelo, el color, cómo está, si tiene
  alarma, si la puerta tiene el seguro puesto y si se ve algo de valor dentro. Lo que se ve se lleva al robar el coche;
  o, pulsando otra vez enseguida, se rompe la ventanilla y se coge solo eso. Cada plaza, cada día, trae lo suyo.
- Receptadores (en el móvil, tras unos cuantos coches robados): qué modelos buscan hoy los desguaces y cuánto pagan de
  más por ellos, y lo que se paga hoy por la mercancía en cada barrio. Vender en el desguace un modelo que buscan paga
  la prima; la mercancía (las sustancias, con el contenido para adultos, y lo que sobre de un encargo de suministro) se
  vende en la calle al precio de ese barrio.
- Encargos de suministro: un contacto pide una cantidad de una mercancía con un plazo. Tú decides cómo conseguirla:
  asaltar el almacén o el local que la guarda (preguntando por ahí te dicen cuál), comprarla a quien la vende o producirla
  en un sitio tuyo. Se entrega en persona, donde está el contacto; tarde, se paga menos, y si pasa la gracia, se pierde.
- Las casas amuebladas se alquilan por más (alquiler.py): lo dicen los números de la sección alquiler de vida.json.

En un servidor en línea, la información táctica y la ventanilla valen igual (lo que se ve dentro no se coge, y cuándo te
pierde la policía lo decide el servidor); el mercado negro no, porque el dinero lo arbitra el servidor, y el juego lo
dice. Los números, las frases y las listas están en los datos (tactica.json: tactica, a_la_vista, mercancias,
contactos_suministro y mercado_barrios).
"""
from . import contenido
from .i18n import tr
import math
import random

from . import gente as G
from . import mundo as M
from .ajustes import Ajustes
from .menus import Menu, Opcion, SALIDAS

AJ = Ajustes("tactica", {
    # información táctica
    "semaforo_metros": 200, "patrulla_metros": 500, "viene_grados": 50,
    # la ventanilla
    "ventanilla_metros": 6, "asiento_prob": 30, "sin_seguro_prob": 8, "golpeado_prob": 25, "golpeado_min": 45, "romper_segundos": 4,
    "romper_puntos": 1.0, "romper_alarma_puntos": 1.6, "mirar_policia_metros": 25,
    # receptadores y reventa
    "receptadores_robos": 5, "por_desguace": 2, "prima_min": 25, "prima_max": 70,
    "reventa_min": 70, "reventa_max": 135, "reventa_calle_pct": 75, "reventa_lote": 10, "reventa_horas": 1, "reventa_riesgo": 12,
    # encargos de suministro
    "ofertas_dia": 2, "plazo_min": 2, "plazo_max": 4, "paga_pct": 165, "retraso_pct": 50, "gracia_dias": 1,
    "reputacion_entrega": 2, "reputacion_renuncia": 3, "reputacion_perdido": 4,
    "investigar_coste": 150, "investigar_horas": 1, "compra_min": 85, "compra_max": 130, "compra_riesgo": 6,
    "asalto_guardias_min": 2, "asalto_guardias_max": 4, "asalto_busqueda": 2, "asalto_min_pct": 70, "asalto_max_pct": 160,
    "producir_lote": 5, "producir_horas": 2, "producir_coste_pct": 45, "producir_fallo": 10, "prisa_fallo": 35, "fallo_pierde_pct": 50,
}, {
    "modelos_receptador": ["sedan", "deportivo", "todoterreno", "descapotable", "pickup", "limusina", "lujo", "buggy", "moto", "cross",
                           "zafiro", "quimera", "tormenta"],
    "colores": [tr("negro"), tr("blanco"), tr("gris plata"), tr("rojo"), tr("azul marino"), tr("verde botella"), tr("amarillo"), tr("granate"), tr("gris oscuro"), tr("beis")],
    "frases_semaforo": [tr("Semáforo del cruce con {calle}, a {metros}, hacia el {hacia}: en {color} para ti. Cambia en {segundos} segundos.")],
    "frases_semaforo_aqui": [tr("Estás en el cruce con {calle}: en {color} para ti hacia el {hacia}. Cambia en {segundos} segundos.")],
    "frases_sin_semaforo": [tr("Hacia el {hacia} ya no hay más semáforos: se acaba {localidad}.")],
    "frases_lejos": [tr("El próximo semáforo hacia el {hacia} está a {metros}: todavía lejos.")],
    "frases_sin_policia": [tr("Nadie te busca.")],
    "frases_patrulla": [tr("La patrulla más cercana está a {metros}, {direccion}, {movimiento}.")],
    "frases_agente": [tr("El agente más cercano está a {metros}, {direccion}.")],
    "frases_nadie_cerca": [tr("No hay ninguna patrulla a menos de {metros}.")],
    "frases_te_tienen": [tr("Te tienen a la vista: aléjate unos {metros} más y aguanta {segundos} segundos sin que te vean para perderlos.")],
    "frases_despistando": [tr("No te ven: si sigues así, los pierdes en {segundos} segundos.")],
    "frases_helicoptero": [tr("El helicóptero te tiene localizado: mientras sea así, no los pierdes. Métete bajo techo o cambia de vehículo sin que te vea.")],
    "frases_radar": [tr("El radar te sigue: vuela más bajo para que te pierda.")],
    "frases_servidor_despiste": [tr("En este servidor, cuándo te pierden lo decide el servidor.")],
    "frases_ventanilla": [tr("Miras por la ventanilla: {modelo}, {color}. {estado} {alarma} {puerta} {dentro}")],
    "frases_nada_dentro": [tr("Dentro no se ve nada que valga la pena.")],
    "frases_algo_dentro": [tr("Dentro se ve {objeto} {donde}. Si lo robas, te lo llevas; si pulsas otra vez Mayúsculas I enseguida, rompes la ventanilla y coges solo eso.")],
    "frases_policia_mira": [tr("Un agente te mira de reojo desde cerca: mejor no hacer nada ahora.")],
    "frases_rompes": [tr("Rompes la ventanilla de un codazo y coges {objeto}.")],
    "frases_al_robar": [tr("En el coche iba {objeto}: a la mochila.")],
    "frases_receptadores": [tr("Te llama un número oculto: «Me han dicho que te mueves bien con los coches. Los desguaces pagan de más por ciertos modelos: te lo voy contando en el móvil». En el móvil, Mercado negro.")],
    "frases_receptador_venta": [tr("Justo lo que buscaba el receptador: te paga un {prima} por ciento más por el {modelo}.")],
    "frases_oferta": [tr("{contacto} necesita {cantidad} {unidades} de {mercancia} antes de {plazo}. Paga {paga} euros.")],
    "frases_acepta": [tr("Trato hecho con {contacto}: {cantidad} {unidades} de {mercancia} antes de {plazo}. Se entregan en {lugar}. Asaltar a quien la tiene, comprarla o producirla: tú eliges. Todo está en el móvil, en Mercado negro.")],
    "frases_investigar": [tr("Preguntando por ahí te enteras de que en {lugar} guardan {mercancia} en la trastienda, con {guardias} vigilantes. Te lo marco en el GPS.")],
    "frases_asalto": [tr("¡Al suelo! Vienes a por {mercancia}. Acaba con los vigilantes.")],
    "frases_asalto_botin": [tr("Cargas {n} {unidades} de {mercancia}. Llevas {total} de las {cantidad} que pide {contacto}.")],
    "frases_compra": [tr("Compras {n} {unidades} de {mercancia} por {euros} euros. Llevas {total} de {cantidad}.")],
    "frases_chivato": [tr("El que te la vende es un chivato: alguien avisa a la policía.")],
    "frases_produce": [tr("Te pones manos a la obra. Salen {n} {unidades} de {mercancia}. Llevas {total} de {cantidad}. Son las {hora}.")],
    "frases_produce_mal": [tr("Las prisas no son buenas: se te estropea parte del lote y solo salen {n} {unidades} de {mercancia}. Llevas {total} de {cantidad}.")],
    "frases_entrega": [tr("{contacto} cuenta {cantidad} {unidades} de {mercancia}, asiente y te paga {paga} euros.")],
    "frases_entrega_tarde": [tr("{contacto} cuenta {cantidad} {unidades} de {mercancia} y te paga {paga} euros, la mitad de lo hablado: «Llegas tarde, y el tiempo es dinero»."),
                             tr("«Ya era hora». {contacto} recoge {cantidad} {unidades} de {mercancia} y te paga solo {paga} euros por el retraso.")],
    "frases_perdido": [tr("{contacto} se ha cansado de esperar {mercancia} y se lo ha encargado a otro. En la calle se comenta.")],
    "frases_renuncia": [tr("Le dices a {contacto} que no puedes con el encargo. No le hace ninguna gracia.")],
    "frases_reventa": [tr("Vendes {n} {unidades} de {mercancia} en {barrio} por {euros} euros. Te quedan {quedan}.")],
    "frases_reventa_policia": [tr("Alguien ha visto el trapicheo y llama a la policía.")],
}, cero=("asiento_prob", "sin_seguro_prob", "golpeado_prob", "romper_puntos", "romper_alarma_puntos", "prima_min", "prima_max", "reventa_riesgo",
         "compra_riesgo", "producir_fallo", "prisa_fallo", "gracia_dias", "retraso_pct", "reputacion_entrega", "reputacion_renuncia", "reputacion_perdido",
         "investigar_coste", "mirar_policia_metros", "receptadores_robos"))

_SERIE_VISTA = [
    {"id": "portatil_atras", "objeto": "portatil", "donde": tr("en el asiento de atrás"), "peso": 3},
    {"id": "tableta_copiloto", "objeto": "tableta", "donde": tr("en el asiento del copiloto"), "peso": 3},
    {"id": "movil_soporte", "objeto": "movil", "donde": tr("en el soporte del salpicadero"), "peso": 4},
    {"id": "camara_atras", "objeto": "camara", "donde": tr("en el asiento de atrás, en su funda"), "peso": 2},
    {"id": "consola_copiloto", "objeto": "consola", "donde": tr("tirada en el asiento del copiloto"), "peso": 2},
    {"id": "gafas_salpicadero", "objeto": "gafas", "donde": tr("en el salpicadero"), "peso": 4},
    {"id": "cartera_copiloto", "objeto": "cartera_piel", "donde": tr("en el asiento del copiloto"), "peso": 3},
    {"id": "herramientas_atras", "objeto": "herramientas", "donde": tr("en el suelo de atrás"), "peso": 2},
    {"id": "altavoz_atras", "objeto": "altavoz", "donde": tr("en el asiento de atrás"), "peso": 2},
    {"id": "dron_atras", "objeto": "dron", "donde": tr("en una maleta abierta en el asiento de atrás"), "peso": 1},
    {"id": "auriculares_consola", "objeto": "auriculares", "donde": tr("junto a la palanca de cambios"), "peso": 3},
]
_SERIE_MERCANCIAS = [
    {"id": "tabaco", "nombre": tr("tabaco de contrabando"), "unidad": tr("cartón"), "unidades": tr("cartones"), "precio": 35, "ilegal": True,
     "compra_en": ["taberna"], "asalto_en": ["tienda", "hotel"], "produce_en": [], "cantidad_min": 10, "cantidad_max": 30, "guardia": "maton",
     "desc": tr("Cartones sin el sello de Hacienda. Los venden bajo cuerda en algunas tabernas y los guardan tiendas y hoteles que hacen la vista gorda.")},
    {"id": "licor", "nombre": tr("licor sin precinto"), "unidad": tr("caja"), "unidades": tr("cajas"), "precio": 60, "ilegal": True,
     "compra_en": ["taberna", "bar"], "asalto_en": ["hotel", "comida"], "produce_en": ["negocio", "casa"], "cantidad_min": 5, "cantidad_max": 15, "guardia": "vigilante",
     "desc": tr("Cajas de licor destilado sin control. Se puede destilar en una casa tuya o en uno de tus negocios.")},
    {"id": "electronica", "nombre": tr("móviles de imitación"), "unidad": tr("móvil"), "unidades": tr("móviles"), "precio": 50, "ilegal": True,
     "compra_en": ["empenos"], "asalto_en": ["empenos", "tienda"], "produce_en": [], "cantidad_min": 8, "cantidad_max": 25, "guardia": "pandillero",
     "desc": tr("Copias baratas que parecen buenas. Las casas de empeños las venden por la trastienda.")},
    {"id": "recambios", "nombre": tr("recambios de coche"), "unidad": tr("juego"), "unidades": tr("juegos"), "precio": 90, "ilegal": False,
     "compra_en": ["taller", "desguace"], "asalto_en": ["taller", "concesionario"], "produce_en": ["taller", "negocio"], "cantidad_min": 4, "cantidad_max": 12, "guardia": "vigilante",
     "desc": tr("Juegos de piezas: frenos, filtros y correas. Se compran en talleres y desguaces, y en un taller o un negocio tuyo se sacan desmontando chatarra.")},
    {"id": "cemento", "nombre": tr("cemento"), "unidad": tr("saco"), "unidades": tr("sacos"), "precio": 9, "ilegal": False,
     "compra_en": ["tienda"], "asalto_en": [], "produce_en": [], "cantidad_min": 30, "cantidad_max": 80, "guardia": "",
     "desc": tr("Sacos de cemento para una obra con prisa. Un encargo limpio: se compra en cualquier tienda grande.")},
]
_SERIE_CONTACTOS = [
    {"id": "ramon", "nombre": tr("Ramón el Pirata"), "lugar": "taberna_puerto", "mercancias": ["tabaco", "licor", "electronica"]},
    {"id": "paca", "nombre": tr("Doña Paca, la del hostal"), "lugar": "hostal", "mercancias": ["licor", "tabaco"]},
    {"id": "tuercas", "nombre": tr("el Tuercas"), "lugar": "taller_chispas", "mercancias": ["recambios"]},
    {"id": "benito", "nombre": tr("Benito, el encargado de la obra"), "lugar": "ferreteria", "mercancias": ["cemento", "recambios"]},
    {"id": "rosi", "nombre": tr("Rosi, la de las fiestas"), "lugar": "sl_taberna", "mercancias": ["electronica", "licor"]},
    {"id": "eusebio", "nombre": tr("Eusebio, el del sindicato"), "lugar": "mf_taberna", "mercancias": ["recambios", "cemento", "tabaco"]},
]
_SERIE_BARRIOS = [
    {"id": "playa", "barrio": "playa", "factor": 130, "nota": tr("zona de fiesta: se paga bien")},
    {"id": "torres", "barrio": "torres", "factor": 140, "nota": tr("dinero fresco y pocas preguntas")},
    {"id": "colina", "barrio": "colina", "factor": 125, "nota": tr("pagan, pero desconfían")},
    {"id": "viejo", "barrio": "viejo", "factor": 85, "nota": tr("aquí nadie tiene un duro")},
    {"id": "poligono", "barrio": "poligono", "factor": 90, "nota": tr("se regatea mucho")},
    {"id": "sl_campus", "barrio": "sl_campus", "factor": 120, "nota": tr("estudiantes con ganas de fiesta")},
    {"id": "sl_marina", "barrio": "sl_marina", "factor": 120, "nota": tr("yates y turistas")},
    {"id": "mf_fundicion", "barrio": "mf_fundicion", "factor": 80, "nota": tr("sueldos de mina")},
]

A_LA_VISTA = []
MERCANCIAS = {}
CONTACTOS = []
BARRIOS = {}
_AZAR = random.Random()       # lo que se tira aquí no mueve el azar del resto del juego


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _lista(v):
    return [str(x) for x in v] if isinstance(v, list) else []


def configurar(datos):
    """Las listas salen de los datos (tactica.json), que un mod puede cambiar o ampliar; sin ellas, las de serie."""
    A_LA_VISTA.clear()
    for o in (datos.get("a_la_vista") or _SERIE_VISTA):
        if isinstance(o, dict) and o.get("id") and o.get("objeto"):
            A_LA_VISTA.append({"id": str(o["id"]), "objeto": str(o["objeto"]), "donde": str(o.get("donde") or ""), "peso": max(0.01, _num(o.get("peso"), 1.0))})
    MERCANCIAS.clear()
    for o in (datos.get("mercancias") or _SERIE_MERCANCIAS):
        if not isinstance(o, dict) or not o.get("id"):
            continue
        a, b = sorted((max(1, int(_num(o.get("cantidad_min"), 5))), max(1, int(_num(o.get("cantidad_max"), 15)))))
        MERCANCIAS[str(o["id"])] = {"id": str(o["id"]), "nombre": str(o.get("nombre") or o["id"]), "unidad": str(o.get("unidad") or tr("unidad")),
                                    "unidades": str(o.get("unidades") or tr("unidades")), "precio": max(1, int(_num(o.get("precio"), 20))),
                                    "ilegal": bool(o.get("ilegal", False)), "compra_en": _lista(o.get("compra_en")), "asalto_en": _lista(o.get("asalto_en")),
                                    "produce_en": _lista(o.get("produce_en")), "cantidad_min": a, "cantidad_max": b,
                                    "guardia": str(o.get("guardia") or ""), "desc": str(o.get("desc") or "")}
    CONTACTOS.clear()
    for o in (datos.get("contactos_suministro") or _SERIE_CONTACTOS):
        if isinstance(o, dict) and o.get("id") and o.get("nombre"):
            CONTACTOS.append({"id": str(o["id"]), "nombre": str(o["nombre"]), "lugar": str(o.get("lugar") or ""),
                              "mercancias": [m for m in _lista(o.get("mercancias")) if m in MERCANCIAS] or list(MERCANCIAS)})
    BARRIOS.clear()
    for o in (datos.get("mercado_barrios") or _SERIE_BARRIOS):
        if isinstance(o, dict) and o.get("barrio"):
            BARRIOS[str(o["barrio"])] = {"factor": max(1.0, _num(o.get("factor"), 100.0)), "nota": str(o.get("nota") or "")}


configurar({})


def activo(p):
    """El mercado negro: los receptadores, la reventa por barrio y los encargos de suministro."""
    return bool(p.cfg["mercado_negro"]) and contenido.permite(p, "tactica")


def _may(t):
    return t[:1].upper() + t[1:]


def _dias(n):
    return tr("1 día") if n == 1 else tr("{n} días").format(n=n)


def segundos_cambio(m, t):
    """Los segundos que le faltan a los semáforos para cambiar: todos van con el mismo reloj, de 14 en 14 segundos."""
    return 14.0 - ((t + getattr(m, "desfase_luces", 0.0)) % 14.0)


def radios_policia(p):
    """A cuántos metros te tienen que estar un agente a pie y una patrulla para no perderte (lo mismo que actualizar_policia)."""
    v = p.j.veh
    r_p, r_v = (70, 80) if v else (38, 45)
    if v:
        from . import sistemas
        r_p, r_v = r_p * sistemas.factor_oido_policia(v), r_v * sistemas.factor_oido_policia(v)
    return r_p, r_v


def despiste_total(p, n):
    """Los segundos sin que te vean que hacen falta para perder a la policía con el nivel de búsqueda n."""
    base = (9 + 4 * n) if p.j.veh else (7 + 3 * n)
    return base * (2.0 if p.t < getattr(p, "t_represalia", -1.0) else 1.0)


class Tactica:
    """Mixin de Partida."""

    def tactica_iniciar(self):
        self._tac_rompe = None                     # (vehículo, hasta): pulsar otra vez Mayúsculas I enseguida rompe la ventanilla
        self._tac_t = 0.0

    def tac(self):
        d = getattr(self.j, "tactica", None)
        if not isinstance(d, dict):
            d = self.j.tactica = {}
        d.setdefault("receptadores", False)        # el teléfono de los receptadores, desde unos cuantos coches robados
        d.setdefault("suministro", None)           # el encargo de suministro en curso
        d.setdefault("mercancia", {})              # lo que llevas para los encargos: {mercancía: unidades}
        d.setdefault("vendidos", [])               # los modelos vendidos hoy a un receptador: ["día:lugar:modelo"]
        d.setdefault("hechos", 0)
        d.setdefault("perdidos", 0)
        d.setdefault("ofertas", {})                # {"dia": día, "tomadas": [índices]}
        return d

    # ------------------------------------------------------------------ información táctica (Mayúsculas T)
    def info_tactica(self):
        self.son("info_tactica", cat="interfaz", vol=0.7)
        partes = [self._tac_semaforo()]
        partes.append(self._tac_policia())
        self.decir(" ".join(t for t in partes if t), True)

    def _tac_semaforo(self):
        m = self.mundo
        if m.tipo == "mar" or getattr(self, "interior", None) or m.NX < 2 or m.NY < 2:
            return tr("Aquí no hay semáforos.")
        v = self.j.veh
        if v and (v.modelo.get("barco") or getattr(v, "volando", False)):
            return tr("Aquí no hay semáforos.")
        x, y = self.pos()
        if v and self.modo_asistido():
            sentido = v.dir
        else:
            sentido = M.dir_de_rumbo(v.rumbo if v else self.j.rumbo)
        dx, dy = M.DIRS[sentido]
        hacia = (tr("norte"), tr("este"), tr("sur"), tr("oeste"))[sentido]
        a = y if dx == 0 else x
        s = dy if dx == 0 else dx
        cerca = int(round(a / M.B))
        if abs(cerca * M.B - a) <= M.ACERA and 0 <= cerca < (m.NY if dx == 0 else m.NX):
            idx, aqui = cerca, True                              # estás en el mismo cruce
        else:
            idx, aqui = (math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1), False
        if not (0 <= idx < (m.NY if dx == 0 else m.NX)):
            return AJ.frase("frases_sin_semaforo", hacia=hacia, localidad=m.nombre)
        dist = abs(idx * M.B - a)
        if dist > AJ("semaforo_metros"):
            return AJ.frase("frases_sin_semaforo", hacia=hacia, localidad=m.nombre) if False else \
                tr("El próximo semáforo hacia el {hacia} está a {metros}: todavía lejos.").format(hacia=hacia, metros=M.metros(dist))
        if dx == 0:
            verde = m.verde_vertical(m._idx(x, m.NX), idx, self.t)
            calle = m.calles[idx]
        else:
            verde = not m.verde_vertical(idx, m._idx(y, m.NY), self.t)
            calle = m.avenidas[idx]
        seg = max(1, int(math.ceil(segundos_cambio(m, self.t))))
        color = tr("verde") if verde else tr("rojo")
        self.son("semaforo_verde" if verde else "semaforo_rojo", cat="interfaz", vol=0.5)
        if aqui:
            return AJ.frase("frases_semaforo_aqui", calle=calle, color=color, hacia=hacia, segundos=seg)
        return AJ.frase("frases_semaforo", calle=calle, metros=M.metros(dist), hacia=hacia, color=color, segundos=seg)

    def _tac_movimiento(self, v):
        """Si la patrulla viene hacia ti, se aleja o va de lado."""
        if abs(getattr(v, "vel", 0.0)) < 1.0:
            return tr("y está parada")
        x, y = self.pos()
        hacia_ti = M.rumbo_a(x - v.x, y - v.y)
        dif = abs(M.norm180(v.rumbo - hacia_ti))
        if dif <= AJ("viene_grados"):
            return tr("y viene hacia ti")
        if dif >= 180 - AJ("viene_grados"):
            return tr("y se aleja")
        return tr("y pasa de largo")

    def _tac_policia(self):
        j = self.j
        if j.estrellas <= 0:
            return AJ.frase("frases_sin_policia")
        x, y = self.pos()
        out = [tr("Nivel de búsqueda {n}.").format(n=j.estrellas)]
        patrullas = [v for v in self.vehiculos if self.es_patrulla(v) and not v.muerto and v is not j.veh]
        agentes = [q for q in self.personas if q.tipo == "policia" and not q.muerto]
        pv = min(patrullas, key=lambda v: v.dist(x, y), default=None)
        pa = min(agentes, key=lambda q: q.dist(x, y), default=None)
        lejos = AJ("patrulla_metros")
        if pv is not None and pv.dist(x, y) <= lejos:
            out.append(AJ.frase("frases_patrulla", metros=M.metros(pv.dist(x, y)), direccion=self.direccion_txt(pv.x, pv.y), movimiento=self._tac_movimiento(pv)))
        if pa is not None and pa.dist(x, y) <= lejos and (pv is None or pa.dist(x, y) < pv.dist(x, y)):
            out.append(AJ.frase("frases_agente", metros=M.metros(pa.dist(x, y)), direccion=self.direccion_txt(pa.x, pa.y)))
        if len(out) == 1:
            out.append(AJ.frase("frases_nadie_cerca", metros=M.metros(lejos)))
        if self.sv_policia_comun():
            out.append(AJ.frase("frases_servidor_despiste"))
            return " ".join(out)
        if self.heli_te_tiene():
            out.append(AJ.frase("frases_helicoptero"))
            return " ".join(out)
        if self.radar_te_tiene():
            out.append(AJ.frase("frases_radar"))
            return " ".join(out)
        r_p, r_v = radios_policia(self)
        total = despiste_total(self, j.estrellas)
        falta_p = max((r_p - pa.dist(x, y)) for pa in agentes) if agentes else 0.0
        falta_v = max((r_v - v.dist(x, y)) for v in self.vehiculos if v.ia == "policia" and not v.muerto) if any(v.ia == "policia" and not v.muerto for v in self.vehiculos) else 0.0
        falta = max(falta_p, falta_v)
        if (falta > 0 and not self.vuelo_alto()) or self.pol_contacto(x, y):
            out.append(AJ.frase("frases_te_tienen", metros=M.metros(max(5.0, falta)), segundos=int(math.ceil(total))))
        else:
            out.append(AJ.frase("frases_despistando", segundos=max(1, int(math.ceil(total - getattr(self, "t_evasion", 0.0))))))
        return " ".join(out)

    # ------------------------------------------------------------------ la ventanilla (Mayúsculas I)
    def ventanilla_preparar(self, v, plaza, mapa_id):
        """Lo que trae hoy un coche aparcado en una plaza: algo a la vista, el seguro sin echar o un golpe. Lo mismo todo el día."""
        if not self.cfg["coches_a_la_vista"]:
            return
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-{self.dia}-ventanilla-{mapa_id}-{plaza.get('id')}")
        if rng.random() * 100 < AJ("sin_seguro_prob"):
            v.cerrado = False
        if rng.random() * 100 < AJ("golpeado_prob"):
            v.salud = v.salud_max * rng.uniform(AJ("golpeado_min") / 100.0, 0.9)
        if A_LA_VISTA and not getattr(self, "en_servidor", False) and rng.random() * 100 < AJ("asiento_prob"):
            from . import mochila
            vale = [o for o in A_LA_VISTA if o["objeto"] in mochila.CATALOGO]
            if vale:
                v.a_la_vista = rng.choices(vale, weights=[o["peso"] for o in vale])[0]["id"]
        v.color = rng.choice(AJ.lista("colores")) if AJ.lista("colores") else getattr(v, "color", None)

    def _vista_de(self, v):
        ident = getattr(v, "a_la_vista", None)
        o = next((o for o in A_LA_VISTA if o["id"] == ident), None)
        if o is None:
            return None
        from . import mochila
        c = mochila.CATALOGO.get(o["objeto"])
        return (o, c) if c else None

    def mirar_ventanilla(self):
        j = self.j
        if j.veh:
            self.decir(tr("Para mirar por la ventanilla de un coche aparcado, bájate y ponte a su lado."), True)
            return
        x, y = self.pos()
        cerca = [v for v in self.vehiculos if not v.muerto and v.ia == "aparcado" and v.dist(x, y) <= AJ("ventanilla_metros")
                 and not v.modelo.get("barco") and not v.modelo.get("vuela") and not __import__("juego.motos", fromlist=["x"]).dos_ruedas(v.modelo)]
        if not cerca:
            self.decir(tr("No hay ningún coche aparcado a tu lado. Acércate a uno: el radar los encuentra con Tabulador."), True)
            return
        v = min(cerca, key=lambda v: v.dist(x, y))
        r = self._tac_rompe
        if r and r[0] is v and self.t <= r[1]:
            self._tac_rompe = None
            self.romper_ventanilla(v)
            return
        self.son("ventanilla", xy=(v.x, v.y), vol=0.8)
        modelo = v.nombre
        color = getattr(v, "color", None) or self.color_vehiculo(v)
        pct = max(0.0, v.salud) / max(1.0, v.salud_max)
        estado = tr("Está como nuevo.") if pct > 0.92 else tr("Tiene algún golpe.") if pct > 0.7 else tr("Está bastante abollado.")
        alarma = tr("Una lucecita roja parpadea en el salpicadero: tiene alarma.") if v.con_alarma else tr("No se ve ninguna alarma.")
        puerta = tr("La puerta tiene el seguro puesto.") if v.cerrado else tr("¡La puerta no tiene el seguro echado!")
        vista = self._vista_de(v) if self.cfg["coches_a_la_vista"] else None
        if vista:
            dentro = AJ.frase("frases_algo_dentro", objeto=vista[1]["nombre"], donde=vista[0]["donde"])
            self._tac_rompe = (v, self.t + AJ("romper_segundos"))
        else:
            dentro = AJ.frase("frases_nada_dentro")
            self._tac_rompe = None
        texto = AJ.frase("frases_ventanilla", modelo=modelo, color=color, estado=estado, alarma=alarma, puerta=puerta, dentro=dentro)
        if any(q.tipo == "policia" and not q.muerto and q.dist(x, y) < AJ("mirar_policia_metros") for q in self.personas):
            texto += " " + AJ.frase("frases_policia_mira")
        self.decir(" ".join(texto.split()), True)

    def romper_ventanilla(self, v):
        """Un codazo a la ventanilla para coger solo lo que se ve: ruido, la alarma si la tiene y un delito si te ven."""
        vista = self._vista_de(v)
        if vista is None:
            self.decir(AJ.frase("frases_nada_dentro"), True)
            return
        o, c = vista
        self.son("cristal", xy=(v.x, v.y))
        if not self.moc_meter(c["id"], True):
            return                                               # la mochila va llena: lo dice moc_meter
        v.a_la_vista = None
        self.j.stats["ventanillas"] = self.j.stats.get("ventanillas", 0) + 1
        self.decir(AJ.frase("frases_rompes", objeto=c["nombre"]), True)
        if v.con_alarma and v.alarma is None:
            v.alarma = self.son("alarma", bucle=True, xy=(v.x, v.y), ref=8, maxd=110, vol=0.8)
            v.t_alarma = 18.0
            self.delito(AJ("romper_alarma_puntos"), tr("robo en un vehículo"), siempre=True)
        else:
            self.delito(AJ("romper_puntos"), tr("robo en un vehículo"))

    def ventanilla_al_robar(self, v):
        """Al subirte a un coche robado, lo que se veía dentro va a la mochila."""
        vista = self._vista_de(v)
        if vista is None:
            return
        v.a_la_vista = None
        if self.moc_meter(vista[1]["id"], True, callar=True):
            self.son("recoger", cat="interfaz")
            self.decir(AJ.frase("frases_al_robar", objeto=vista[1]["nombre"]))

    # ------------------------------------------------------------------ receptadores y reventa
    def receptadores_hoy(self):
        """Lo que buscan hoy los desguaces: [(lugar, modelo, prima por ciento)]. Igual todo el día, distinto cada día."""
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-{self.dia}-receptadores")
        ids = [i for i in AJ.lista("modelos_receptador") if i in self.modelos]
        out = []
        if not ids:
            return out
        a, b = sorted((AJ.entero("prima_min"), AJ.entero("prima_max")))
        for l in sorted((l for l in self.lugares.values() if l.tipo == "desguace"), key=lambda l: l.id):
            f = self.ms_factor("desguace:" + l.id, self.mundo.barrio(l.x, l.y)["id"] if l.mapa == self.mundo.id else None)    # su semana y la guerra de sucesión (mercado_semana.py)
            for mid in rng.sample(ids, min(len(ids), max(0, AJ.entero("por_desguace")))):
                out.append((l, self.modelos[mid], max(1, int(round(rng.randint(a, b) * f)))))
        return out

    def prima_receptador(self, v, l):
        """La prima que paga hoy ese desguace por ese modelo, por ciento; 0 si no lo busca o ya le vendiste uno hoy."""
        if not activo(self) or l is None or v is None:
            return 0
        clave = f"{self.dia}:{l.id}:{v.modelo['id']}"
        if clave in self.tac()["vendidos"]:
            return 0
        return next((pr for lu, mo, pr in self.receptadores_hoy() if lu.id == l.id and mo["id"] == v.modelo["id"]), 0)

    def precio_receptador(self, v, base, l):
        pr = self.prima_receptador(v, l)
        return int(base * (1 + pr / 100.0)) if pr and base > 0 else base

    def receptador_vendido(self, v, l):
        """Después de vender: si el receptador lo buscaba, lo dice, y ya no lo busca hasta mañana."""
        pr = self.prima_receptador(v, l)
        if not pr:
            return
        d = self.tac()
        d["vendidos"] = [x for x in d["vendidos"] if str(x).startswith(f"{self.dia}:")] + [f"{self.dia}:{l.id}:{v.modelo['id']}"]
        self.j.stats["receptadores"] = self.j.stats.get("receptadores", 0) + 1
        self.son("receptador", cat="interfaz")
        self.decir(AJ.frase("frases_receptador_venta", prima=pr, modelo=v.modelo["nombre"]))

    def factor_barrio(self, barrio_id):
        """Lo que se paga hoy por la mercancía en un barrio, en tanto por uno sobre la media. Cambia cada día."""
        if not activo(self):
            return 1.0
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-{self.dia}-reventa-{barrio_id}")
        a, b = sorted((AJ("reventa_min"), AJ("reventa_max")))
        base = BARRIOS.get(barrio_id, {}).get("factor", 100.0) / 100.0
        return base * rng.uniform(a, b) / 100.0 * self.ms_factor("barrio:" + str(barrio_id), barrio_id)     # su semana y la guerra de sucesión (mercado_semana.py)

    def precio_reventa(self, merc, barrio_id):
        return max(1, int(merc["precio"] * self.factor_barrio(barrio_id) * AJ("reventa_calle_pct") / 100.0))

    def receptadores_al_dia(self):
        """El teléfono de los receptadores llega solo, tras unos cuantos coches robados."""
        d = self.tac()
        if d["receptadores"] or not activo(self):
            return
        if self.j.stats.get("vehiculos_robados", 0) >= AJ.entero("receptadores_robos"):
            d["receptadores"] = True
            self.son("movil", cat="interfaz")
            self.son("receptador", cat="interfaz", vol=0.7)
            self.decir(AJ.frase("frases_receptadores"))

    def vender_reventa(self, mid):
        """Vender en la calle, en el barrio donde estás, lo que sobra de una mercancía de los encargos."""
        merc = MERCANCIAS.get(mid)
        d = self.tac()
        tengo = int(d["mercancia"].get(mid, 0))
        if merc is None or tengo <= 0:
            self.app.son("error")
            self.decir(tr("No llevas de eso."), True)
            return
        if self.mundo.tipo == "mar" or self.j.veh:
            self.app.son("error")
            self.decir(tr("Para vender en la calle, bájate en un barrio."), True)
            return
        s = self.tac()["suministro"]
        reservado = int(s["cantidad"]) if s and s.get("merc") == mid else 0
        libre = tengo - reservado
        if libre <= 0:
            self.app.son("error")
            self.decir(tr("Lo que llevas es para el encargo: no te sobra nada."), True)
            return
        b = self.mundo.barrio(*self.pos())
        n = min(libre, AJ.entero("reventa_lote"))
        euros = self.precio_reventa(merc, b["id"]) * n
        d["mercancia"][mid] = tengo - n
        self.vg_mercancia(n)                                     # mover mercancía llama la atención (vigilancia.py)
        self.pasar_horas(AJ("reventa_horas"))
        self.son("trato", cat="interfaz")
        self.dar_dinero(euros)
        if merc["ilegal"]:
            self.hon_negro(euros)
        self.decir(AJ.frase("frases_reventa", n=n, unidades=merc["unidades"] if n != 1 else merc["unidad"], mercancia=merc["nombre"], barrio=b["nombre"], euros=euros,
                            quedan=d["mercancia"][mid]), True)
        if merc["ilegal"] and _AZAR.random() * 100 < AJ("reventa_riesgo"):
            self.decir(AJ.frase("frases_reventa_policia"))
            self.delito(1.5, tr("venta de mercancía robada"), siempre=True)

    # ------------------------------------------------------------------ encargos de suministro
    def suministro(self):
        return self.tac()["suministro"]

    def ofertas_suministro(self):
        """Los encargos que ofrecen hoy los contactos, los mismos todo el día. Sin los ya aceptados hoy."""
        d = self.tac()
        if d["ofertas"].get("dia") != self.dia:
            d["ofertas"] = {"dia": self.dia, "tomadas": []}
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-{self.dia}-suministro")
        validos = [c for c in CONTACTOS if self.lug(c["lugar"]) is not None and c["mercancias"]]
        out = []
        for k in range(AJ.entero("ofertas_dia")):
            if not validos:
                break
            c = rng.choice(validos)
            merc = MERCANCIAS[rng.choice(c["mercancias"])]
            n = rng.randint(merc["cantidad_min"], merc["cantidad_max"])
            plazo = rng.randint(*sorted((AJ.entero("plazo_min"), AJ.entero("plazo_max"))))
            paga = int(round(merc["precio"] * n * AJ("paga_pct") / 100.0 * rng.uniform(0.9, 1.15) / 10.0)) * 10
            if k in d["ofertas"]["tomadas"]:
                continue
            out.append({"k": k, "contacto": c["id"], "nombre": c["nombre"], "lugar": c["lugar"], "merc": merc["id"], "cantidad": n, "plazo": plazo, "paga": paga})
        return out

    def oferta_txt(self, o):
        merc = MERCANCIAS[o["merc"]]
        return AJ.frase("frases_oferta", contacto=_may(o["nombre"]), cantidad=o["cantidad"], unidades=merc["unidades"], mercancia=merc["nombre"],
                        plazo=_dias(o["plazo"]), paga=o["paga"])

    def aceptar_suministro(self, o):
        d = self.tac()
        if d["suministro"]:
            self.app.son("error")
            return tr("Ya tienes un encargo de suministro: entrégalo o renuncia antes.")
        merc = MERCANCIAS[o["merc"]]
        l = self.lug(o["lugar"])
        d["suministro"] = {"contacto": o["contacto"], "nombre": o["nombre"], "lugar": o["lugar"], "merc": o["merc"], "cantidad": int(o["cantidad"]),
                           "paga": int(o["paga"]), "desde": self.dia, "hasta": self.dia + int(o["plazo"]), "objetivo": None}
        d["ofertas"].setdefault("tomadas", []).append(o["k"])
        self.son("suministro_encargo", cat="interfaz")
        return AJ.frase("frases_acepta", contacto=_may(o["nombre"]), cantidad=o["cantidad"], unidades=merc["unidades"], mercancia=merc["nombre"],
                        plazo=_dias(o["plazo"]), lugar=self.nombre_lugar(l) if l else o["lugar"])

    def suministro_txt(self):
        s = self.suministro()
        if not s:
            return tr("Sin encargo de suministro")
        merc = MERCANCIAS.get(s["merc"])
        if merc is None:
            return tr("Sin encargo de suministro")
        tengo = int(self.tac()["mercancia"].get(s["merc"], 0))
        quedan = int(s["hasta"]) - self.dia
        plazo = tr("vence hoy") if quedan == 0 else tr("quedan {d}").format(d=_dias(quedan)) if quedan > 0 else tr("vas con retraso")
        return tr("Encargo de {contacto}: {tengo} de {cantidad} {unidades} de {mercancia}, {paga} euros; {plazo}").format(
            contacto=s["nombre"], tengo=tengo, cantidad=s["cantidad"], unidades=merc["unidades"], mercancia=merc["nombre"], paga=s["paga"], plazo=plazo)

    def _sumar_mercancia(self, mid, n):
        d = self.tac()
        d["mercancia"][mid] = int(d["mercancia"].get(mid, 0)) + int(n)
        return d["mercancia"][mid]

    def investigar_suministro(self):
        s = self.suministro()
        merc = MERCANCIAS.get(s["merc"]) if s else None
        if merc is None or not merc["asalto_en"]:
            self.app.son("error")
            return tr("Esa mercancía no la guarda nadie a quien se pueda asaltar: cómprala o prodúcela.")
        if not self.pagar(AJ.entero("investigar_coste")):
            return ""
        cand = [l for l in self.mundo.lugares.values() if l.tipo in merc["asalto_en"] and l.id not in self.j.propiedades]
        if not cand:
            from . import epocas                                 # de tu época: no te mandan a un almacén de 1929 (1.8.4)
            cand = [l for l in self.lugares.values() if l.tipo in merc["asalto_en"] and l.id not in self.j.propiedades and epocas.de_aqui(self, l)]
        if not cand:
            self.app.son("error")
            return tr("Nadie sabe decirte quién la guarda.")
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-{self.dia}-{s['merc']}-almacen")
        l = rng.choice(sorted(cand, key=lambda l: l.id))
        s["objetivo"] = l.id
        s["guardias"] = rng.randint(*sorted((AJ.entero("asalto_guardias_min"), AJ.entero("asalto_guardias_max"))))
        self.pasar_horas(AJ("investigar_horas"))
        self.son("suministro_encargo", cat="interfaz", vol=0.6)
        texto = AJ.frase("frases_investigar", lugar=self.nombre_lugar(l), mercancia=merc["nombre"], guardias=s["guardias"])
        self.gps_a_lugar(l, callar=True)
        return texto

    def asaltar_almacen(self, l):
        s = self.suministro()
        merc = MERCANCIAS.get(s["merc"]) if s else None
        if merc is None:
            return
        if self.mision or self.trabajo or getattr(self, "guerra", None):
            self.app.son("error")
            self.decir(tr("Termina antes lo que tienes entre manos."), True)
            return
        if self.arma()["tipo"] not in ("fuego", "explosivo"):
            self.app.son("error")
            self.decir(tr("Para asaltar a esta gente tienes que empuñar un arma de fuego."), True)
            return
        n = max(1, int(s.get("guardias") or AJ.entero("asalto_guardias_min")))
        clase = merc["guardia"] or "vigilante"
        enemigos = [G.grupo(clase, n, tipo=tr("Vigilante del almacén"), arma="pistola", salud=80)]
        tengo = int(self.tac()["mercancia"].get(merc["id"], 0))
        falta = max(1, int(s["cantidad"]) - tengo)

        def hecho():
            rng = random.Random()
            cuanto = max(1, int(round(falta * rng.uniform(AJ("asalto_min_pct"), AJ("asalto_max_pct")) / 100.0)))
            total = self._sumar_mercancia(merc["id"], cuanto)
            ss = self.suministro()
            if ss:
                ss["objetivo"] = None
            self.j.stats["almacenes"] = self.j.stats.get("almacenes", 0) + 1
            self.cambiar_reputacion(2)
            self.son("suministro_entrega", cat="interfaz", vol=0.7)
            self.decir(AJ.frase("frases_asalto_botin", n=cuanto, unidades=merc["unidades"] if cuanto != 1 else merc["unidad"], mercancia=merc["nombre"], total=total,
                                cantidad=s["cantidad"], contacto=s["nombre"]))
        while len(self.app.pila) > 1 and self.app.pila[-1] is not self:
            self.app.pila.pop()
        self.app.teclas.clear()
        self.salir_interior(silencio=True)
        self.son("grito", vol=0.5)
        m = {"id": "asalto_almacen", "titulo": tr('Asalto al almacén de {nombre}').format(nombre=l.nombre), "lugar": l.id, "contador": "asaltos_almacen", "al_completar": hecho,
             "pasos": [
                 {"tipo": "eliminar", "lugar": l.id, "ya": True, "texto": AJ.frase("frases_asalto", mercancia=merc["nombre"]), "enemigos": enemigos},
                 {"tipo": "recoger", "lugar": l.id, "objeto": tr('Las cajas de {mercancia}').format(mercancia=merc["nombre"]), "texto": tr("Ya no queda nadie en pie. Carga la mercancía.")},
                 {"tipo": "policia", "nivel": max(1, AJ.entero("asalto_busqueda")), "texto": tr("¡Alguien ha llamado a la policía! Despístala para quedarte la mercancía.")}],
             "recompensa": {"dinero": 0}}
        self._empezar_repetible(m)

    def precio_compra(self, merc, l):
        rng = random.Random(f"{self.dia}:{l.id}:{merc['id']}:suministro")
        a, b = sorted((AJ("compra_min"), AJ("compra_max")))
        return max(1, int(round(merc["precio"] * rng.uniform(a, b) / 100.0)))

    def comprar_suministro(self, l, n):
        s = self.suministro()
        merc = MERCANCIAS.get(s["merc"]) if s else None
        if merc is None or n <= 0:
            return
        euros = self.precio_compra(merc, l) * n
        if not self.pagar(euros):
            return
        total = self._sumar_mercancia(merc["id"], n)
        self.son("trato", cat="interfaz")
        self.decir(AJ.frase("frases_compra", n=n, unidades=merc["unidades"] if n != 1 else merc["unidad"], mercancia=merc["nombre"], euros=euros, total=total,
                            cantidad=s["cantidad"]), True)
        if merc["ilegal"] and _AZAR.random() * 100 < AJ("compra_riesgo"):
            self.decir(AJ.frase("frases_chivato"))
            self.delito(2.0, tr("compra de mercancía de contrabando"), siempre=True)

    def puede_producir(self, l, merc=None):
        s = self.suministro()
        merc = merc or (MERCANCIAS.get(s["merc"]) if s else None)
        if merc is None or l is None or l.tipo not in merc["produce_en"]:
            return False
        if l.tipo == "casa" and self.alquilada(l.id):
            return False
        from . import locales
        return l.id in self.j.propiedades or locales.es_tomado(self, l)

    def producir_suministro(self, l, n, prisa=False):
        s = self.suministro()
        merc = MERCANCIAS.get(s["merc"]) if s else None
        if merc is None or n <= 0 or not self.puede_producir(l, merc):
            return
        lote = max(1, AJ.entero("producir_lote"))
        lotes = int(math.ceil(n / lote))
        coste = int(merc["precio"] * n * AJ("producir_coste_pct") / 100.0)
        if not self.pagar(coste):
            return
        horas = AJ("producir_horas") * lotes * (0.5 if prisa else 1.0)
        self.son("suministro_producir", cat="interfaz")
        self.pasar_horas(horas)
        fallo = AJ("prisa_fallo") if prisa else AJ("producir_fallo")
        if _AZAR.random() * 100 < fallo:
            salen = max(0, int(n * (100 - AJ("fallo_pierde_pct")) / 100.0))
            total = self._sumar_mercancia(merc["id"], salen)
            self.app.son("error")
            self.decir(AJ.frase("frases_produce_mal", n=salen, unidades=merc["unidades"] if salen != 1 else merc["unidad"], mercancia=merc["nombre"], total=total,
                                cantidad=s["cantidad"]), True)
            return
        total = self._sumar_mercancia(merc["id"], n)
        self.j.stats["producido"] = self.j.stats.get("producido", 0) + n
        self.decir(AJ.frase("frases_produce", n=n, unidades=merc["unidades"] if n != 1 else merc["unidad"], mercancia=merc["nombre"], total=total,
                            cantidad=s["cantidad"], hora=self.hora_txt()), True)

    def entregar_suministro(self):
        d = self.tac()
        s = d["suministro"]
        merc = MERCANCIAS.get(s["merc"]) if s else None
        if merc is None:
            return
        tengo = int(d["mercancia"].get(merc["id"], 0))
        if tengo < int(s["cantidad"]):
            self.app.son("error")
            self.decir(tr("Te faltan {n} {unidades}: llevas {tengo} de {cantidad}.").format(n=int(s["cantidad"]) - tengo, unidades=merc["unidades"], tengo=tengo,
                                                                                     cantidad=s["cantidad"]), True)
            return
        tarde = self.dia > int(s["hasta"])
        paga = int(s["paga"] * (AJ("retraso_pct") / 100.0 if tarde else 1.0))
        d["mercancia"][merc["id"]] = tengo - int(s["cantidad"])
        d["suministro"] = None
        d["hechos"] = int(d.get("hechos", 0)) + 1
        self.j.stats["suministros"] = self.j.stats.get("suministros", 0) + 1
        self.son("suministro_entrega", cat="interfaz")
        self.vg_mercancia(int(s["cantidad"]))                    # mover mercancía llama la atención (vigilancia.py)
        self.dar_dinero(paga)
        if merc["ilegal"]:
            self.hon_negro(paga)
            self.cambiar_reputacion(AJ("reputacion_entrega"))
        else:
            self.cambiar_ciudadania(AJ("reputacion_entrega") / 2.0)
        frase = "frases_entrega_tarde" if tarde else "frases_entrega"
        self.decir(AJ.frase(frase, contacto=_may(s["nombre"]), cantidad=s["cantidad"], unidades=merc["unidades"], mercancia=merc["nombre"], paga=paga), True)

    def renunciar_suministro(self):
        d = self.tac()
        s = d["suministro"]
        if not s:
            return ""
        d["suministro"] = None
        self.cambiar_reputacion(-AJ("reputacion_renuncia"))
        self.app.son("menu_atras")
        merc = MERCANCIAS.get(s["merc"])
        return AJ.frase("frases_renuncia", contacto=_may(s["nombre"]), mercancia=merc["nombre"] if merc else "")

    def dia_tactica(self):
        """Cada medianoche: un encargo que ha pasado la gracia se pierde."""
        d = self.tac()
        s = d["suministro"]
        if not s or getattr(self, "en_servidor", False):
            return
        if self.dia > int(s["hasta"]) + AJ.entero("gracia_dias"):
            d["suministro"] = None
            d["perdidos"] = int(d.get("perdidos", 0)) + 1
            self.cambiar_reputacion(-AJ("reputacion_perdido"))
            self.son("mision_fallo", cat="interfaz")
            merc = MERCANCIAS.get(s["merc"])
            self.decir(AJ.frase("frases_perdido", contacto=_may(s["nombre"]), mercancia=merc["nombre"] if merc else ""))

    def actualizar_tactica(self, dt):
        self._tac_t -= dt
        if self._tac_t > 0:
            return
        self._tac_t = 2.0
        self.receptadores_al_dia()


# ====================================================================== menús
def _inyectar(p, menu, extra):
    """Añade unas opciones al menú de un lugar, antes de la de salir, sin repetirlas."""
    if not extra or not isinstance(menu, Menu) or menu is p:
        return
    fuente = menu._fuente

    def ops():
        lista = list(fuente() if callable(fuente) else fuente)
        textos = {o.texto for o in lista}
        nuevas = [o for o in extra(lista) if o.texto not in textos]
        pos = len(lista) - 1 if lista and lista[-1].texto.startswith(SALIDAS) else len(lista)
        return lista[:pos] + nuevas + lista[pos:]
    menu._fuente = ops
    menu.refrescar(False)


def opciones_lugar(p, l, menu):
    """En el lugar del contacto, entregar; donde venden la mercancía, comprarla; donde la guardan, asaltar; donde es tuyo, producirla."""
    if not activo(p):
        return
    s = p.suministro()
    merc = MERCANCIAS.get(s["merc"]) if s else None
    if merc is None:
        return
    app = p.app

    def extra(_lista):
        s2 = p.suministro()
        if not s2:
            return []
        out = []
        tengo = int(p.tac()["mercancia"].get(merc["id"], 0))
        falta = max(0, int(s2["cantidad"]) - tengo)
        if l.id == s2["lugar"]:
            out.append(Opcion(tr("Entregar a {contacto}: llevas {tengo} de {cantidad} {unidades} de {mercancia}").format(
                contacto=s2["nombre"], tengo=tengo, cantidad=s2["cantidad"], unidades=merc["unidades"], mercancia=merc["nombre"]),
                lambda: (app.cerrar(menu), p.entregar_suministro()),
                ayuda=tr("Con toda la cantidad, te paga lo hablado; si llegas tarde, menos. Si te falta algo, te dice cuánto.")))
        if l.tipo in merc["compra_en"] and falta > 0:
            precio = p.precio_compra(merc, l)
            out.append(Opcion(tr("Comprar {mercancia} para el encargo: {precio} euros cada {unidad}").format(mercancia=merc["nombre"], precio=precio, unidad=merc["unidad"]),
                              lambda: menu_compra(p, l), ayuda=tr("El precio cambia cada día y en cada sitio. ") +
                              (tr("Es mercancía ilegal: a veces quien la vende es un chivato y avisa a la policía.") if merc["ilegal"] else tr("Es legal: no hay riesgo."))))
        if l.id == s2.get("objetivo"):
            out.append(Opcion(tr("Asaltar el almacén: {mercancia}, con {n} vigilantes").format(mercancia=merc["nombre"], n=s2.get("guardias", 2)),
                              lambda: p.asaltar_almacen(l), callado=True,
                              ayuda=tr("Necesitas un arma de fuego en la mano. Acaba con los vigilantes, carga la mercancía y despista a la policía. A veces sale más de la que falta, y lo que sobra se vende en la calle.")))
        if p.puede_producir(l, merc) and falta > 0:
            out.append(Opcion(tr("Producir {mercancia} aquí").format(mercancia=merc["nombre"]), lambda: menu_producir(p, l),
                              ayuda=tr("Pagas el material y pasan las horas. Con cuidado sale casi siempre bien; a toda prisa tardas la mitad, pero a menudo se estropea parte del lote.")))
        return out
    _inyectar(p, menu, extra)


def menu_compra(p, l):
    app = p.app

    def ops():
        s = p.suministro()
        merc = MERCANCIAS.get(s["merc"]) if s else None
        if merc is None:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        tengo = int(p.tac()["mercancia"].get(merc["id"], 0))
        falta = max(0, int(s["cantidad"]) - tengo)
        precio = p.precio_compra(merc, l)
        lista = []

        def compra(n):
            def f():
                p.comprar_suministro(l, n)
                m.refrescar(False)
            return f
        if falta > 0:
            lista.append(Opcion(tr("Comprar lo que falta: {n} {unidades} por {euros} euros").format(n=falta, unidades=merc["unidades"], euros=precio * falta), compra(falta),
                                ayuda=tr("Todo lo que te falta para el encargo, de una vez.")))
        for n in (10, 5, 1):
            if n < falta:
                lista.append(Opcion(tr("Comprar {n}: {euros} euros").format(n=n, euros=precio * n), compra(n), ayuda=tr("Por si no te llega el dinero para todo.")))
        if not lista:
            lista.append(Opcion(tr("Ya tienes todo lo que pide el encargo"), ayuda=tr("Llévalo al contacto.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, lambda: tr("Comprar para el encargo. {texto}. Tienes {dinero} euros").format(texto=p.suministro_txt(), dinero=p.j.dinero), ops)
    app.abrir(m)


def menu_producir(p, l):
    app = p.app

    def ops():
        s = p.suministro()
        merc = MERCANCIAS.get(s["merc"]) if s else None
        if merc is None:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        tengo = int(p.tac()["mercancia"].get(merc["id"], 0))
        falta = max(0, int(s["cantidad"]) - tengo)
        lote = max(1, AJ.entero("producir_lote"))
        lista = []

        def hacer(n, prisa):
            def f():
                app.cerrar(m)
                p.producir_suministro(l, n, prisa)
            return f
        for n in sorted({min(falta, lote), falta}):
            if n <= 0:
                continue
            lotes = int(math.ceil(n / lote))
            coste = int(merc["precio"] * n * AJ("producir_coste_pct") / 100.0)
            h = AJ("producir_horas") * lotes
            lista.append(Opcion(tr("Con cuidado: {n} {unidades} en {h} horas, {coste} euros de material").format(n=n, unidades=merc["unidades"], h=_horas(h), coste=coste),
                                hacer(n, False), ayuda=tr("Sale bien casi siempre: {pct} por ciento de que se estropee parte.").format(pct=AJ.entero("producir_fallo"))))
            lista.append(Opcion(tr("A toda prisa: {n} {unidades} en {h} horas, {coste} euros de material").format(n=n, unidades=merc["unidades"], h=_horas(h / 2.0), coste=coste),
                                hacer(n, True), ayuda=tr("Tardas la mitad, pero hay un {pct} por ciento de que se estropee parte del lote.").format(pct=AJ.entero("prisa_fallo"))))
        if not lista:
            lista.append(Opcion(tr("Ya tienes todo lo que pide el encargo"), ayuda=tr("Llévalo al contacto.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, lambda: tr("Producir para el encargo. {texto}").format(texto=p.suministro_txt()), ops)
    app.abrir(m)


def _horas(h):
    return str(int(h)) if float(h).is_integer() else str(round(h, 1)).replace(".", ",")


def opciones_movil(p, Opcion_):
    """La línea del móvil: Mercado negro, con la opción activada."""
    if not p.cfg["mercado_negro"]:
        return []
    if getattr(p, "en_servidor", False):
        return [Opcion_(tr("Mercado negro: no hay en un servidor"),
                        ayuda=tr("En un servidor en línea no hay receptadores, reventa ni encargos de suministro: el dinero lo arbitra el servidor."))]
    return [Opcion_(lambda: tr("Mercado negro. ") + p.suministro_txt(), lambda: menu_movil(p),
                    ayuda=tr("Los encargos de suministro, lo que buscan hoy los receptadores de coches y lo que se paga por la mercancía en cada barrio."))]


def menu_movil(p):
    app = p.app

    def ops():
        lista = []
        s = p.suministro()
        if s:
            lista.append(Opcion(lambda: p.suministro_txt(), lambda: menu_encargo(p), ayuda=tr("Lo que pide, lo que llevas y el plazo. Intro abre cómo conseguirla y dónde entregarla.")))
        else:
            ofertas = p.ofertas_suministro()
            for o in ofertas:
                lista.append(Opcion(p.oferta_txt(o), (lambda o=o: _aceptar(p, o, m)),
                                    ayuda=tr("Intro lo acepta. Luego eliges cómo conseguirla: asaltando a quien la guarda, comprándola o produciéndola en un sitio tuyo.")))
            if not ofertas:
                lista.append(Opcion(tr("Hoy nadie pide nada"), ayuda=tr("Mañana habrá encargos nuevos.")))
        if p.tac()["receptadores"]:
            lista.append(Opcion(tr("Receptadores: qué coches buscan hoy los desguaces"), lambda: menu_receptadores(p),
                                ayuda=tr("Cada desguace busca hoy unos modelos y paga una prima por ellos. Mañana, otros.")))
        else:
            lista.append(Opcion(tr("Receptadores: todavía no te conocen"),
                                ayuda=tr("Cuando hayas robado unos {n} vehículos, te llamarán para decirte qué modelos buscan los desguaces.").format(n=AJ.entero("receptadores_robos"))))
        lista.append(Opcion(tr("Reventa: lo que se paga hoy en cada barrio"), lambda: menu_reventa(p),
                            ayuda=tr("Cuánto pagan hoy por la mercancía en cada barrio de esta localidad, y vender aquí lo que te sobra.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Mercado negro"), ops)
    app.abrir(m)


def _aceptar(p, o, m):
    texto = p.aceptar_suministro(o)
    m.refrescar(False)
    p.app.decir(texto, True)


def menu_encargo(p):
    app = p.app

    def ops():
        s = p.suministro()
        merc = MERCANCIAS.get(s["merc"]) if s else None
        if merc is None:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        lista = [Opcion(merc["desc"] or merc["nombre"], ayuda=tr("Lo que es y dónde se consigue."))]
        l = p.lug(s["lugar"])
        if l is not None:
            lista.append(Opcion(tr("Llevarlo a {contacto}, en {lugar}").format(contacto=s["nombre"], lugar=p.nombre_lugar(l)), lambda: _gps(p, l, m),
                                ayuda=tr("Marca en el GPS dónde se entrega. Allí, con todo, Intro y Entregar.")))
        if merc["asalto_en"]:
            obj = p.lug(s.get("objetivo")) if s.get("objetivo") else None
            if obj is not None:
                lista.append(Opcion(tr("Ir al almacén de {lugar}").format(lugar=p.nombre_lugar(obj)), lambda: _gps(p, obj, m),
                                    ayuda=tr("Allí, con un arma de fuego en la mano, Intro y Asaltar el almacén.")))
            else:
                lista.append(Opcion(tr("Preguntar por ahí quién la guarda: {euros} euros y una hora").format(euros=AJ.entero("investigar_coste")), lambda: _investigar(p, m),
                                    ayuda=tr("Te dicen qué local guarda esta mercancía y con cuántos vigilantes, y lo marca el GPS.")))
        if merc["compra_en"]:
            cerca = _mas_cercano(p, lambda l: l.tipo in merc["compra_en"])
            if cerca is not None:
                lista.append(Opcion(tr("Comprarla: el sitio más cercano es {lugar}").format(lugar=p.nombre_lugar(cerca)), lambda: _gps(p, cerca, m),
                                    ayuda=tr("Marca en el GPS el sitio más cercano que la vende. Allí, Intro y Comprar para el encargo.")))
        if merc["produce_en"]:
            mios = [q for q in p.lugares.values() if p.puede_producir(q, merc)]
            if mios:
                q = min(mios, key=lambda q: (q.mapa != p.mundo.id, math.hypot(q.x - p.pos()[0], q.y - p.pos()[1])))
                lista.append(Opcion(tr("Producirla en {lugar}").format(lugar=p.nombre_lugar(q)), lambda: _gps(p, q, m),
                                    ayuda=tr("Un sitio tuyo donde se puede producir. Allí, Intro y Producir.")))
            else:
                lista.append(Opcion(tr("Producirla: no tienes dónde"), ayuda=tr("Se produce en un sitio tuyo de estos tipos: {tipos}.").format(tipos=", ".join(merc["produce_en"]))))
        lista.append(Opcion(tr("Renunciar al encargo"), lambda: _renunciar(p, m), ayuda=tr("El contacto no se lo toma bien: baja tu fama en la calle. Lo que lleves de la mercancía te lo quedas.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, lambda: p.suministro_txt(), ops)
    app.abrir(m)


def _mas_cercano(p, cond):
    x, y = p.pos()
    cand = [l for l in p.mundo.lugares.values() if cond(l)]
    return min(cand, key=lambda l: math.hypot(l.x - x, l.y - y), default=None)


def _gps(p, l, m):
    while p.app.pila and p.app.pila[-1] is not p:
        p.app.cerrar(p.app.pila[-1])
    p.gps_a_lugar(l)


def _investigar(p, m):
    texto = p.investigar_suministro()
    if texto:
        p.app.decir(texto, True)
    m.refrescar(False)


def _renunciar(p, m):
    texto = p.renunciar_suministro()
    p.app.cerrar(m)
    p.app.decir(texto, True)


class _Ficha:
    """Un vehículo de mentira, solo con su modelo: para preguntar al desguace cuánto vale uno así."""
    def __init__(self, modelo):
        self.modelo = modelo


def menu_receptadores(p):
    app = p.app
    from . import buscar_aparcados, desguace

    def ops():
        lista = []
        localizador = p.cfg["localizador_receptadores"] and not getattr(p, "en_servidor", False)
        for l, mo, pr in p.receptadores_hoy():
            vendido = f"{p.dia}:{l.id}:{mo['id']}" in p.tac()["vendidos"]
            hasta = int(desguace.valor(_Ficha(mo)) * desguace.AJ("robado_pct") / 100.0 * (1 + pr / 100.0))
            texto = tr("{lugar}: {modelo}, un {pct} por ciento más; hasta unos {euros} euros").format(lugar=p.nombre_lugar(l), modelo=mo["nombre"], pct=pr, euros=hasta)
            if vendido:
                texto = tr("{lugar}: {modelo}, ya le has vendido uno hoy").format(lugar=p.nombre_lugar(l), modelo=mo["nombre"])
            sabido = p.ms_sabido_txt("desguace:" + l.id)          # lo que has oído de su semana (mercado_semana.py)
            localizar = localizador and not vendido
            buscar = (lambda l=l, mo=mo: buscar_aparcados.marcar(p, l, mo)) if localizar else None
            ayuda_buscar = " " + tr("Intro marca en el GPS el más cercano que esté aparcado, o la estación si está en otra localidad. "
                                    "No se puede buscar durante una misión.") if localizar else ""
            lista.append(Opcion(texto + (". " + sabido if sabido else ""), buscar,
                                ayuda=tr("Lo que paga por uno robado y en buen estado. Llévalo montado en él al desguace y véndelo allí. Uno por modelo y día. "
                                         "Cada receptador tiene su semana: lo que oigas por la calle te dirá qué días paga más.") + ayuda_buscar))
        if not lista:
            lista.append(Opcion(tr("Hoy nadie busca nada"), ayuda=tr("Mañana habrá otros modelos.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Receptadores: lo que buscan hoy"), ops)
    app.abrir(m)


def menu_reventa(p):
    app = p.app

    def ops():
        lista = []
        mapa = p.mundo
        for b in getattr(mapa, "barrios", []) or []:
            f = p.factor_barrio(b["id"])
            nota = BARRIOS.get(b["id"], {}).get("nota", "")
            pct = int(round(f * 100)) - 100
            comp = tr("{n} por ciento más que la media").format(n=pct) if pct > 0 else tr("{n} por ciento menos que la media").format(n=-pct) if pct < 0 else tr("lo de siempre")
            precios = []
            for merc in MERCANCIAS.values():
                precios.append(tr("{mercancia}, {euros} euros el {unidad}").format(mercancia=merc["nombre"], euros=p.precio_reventa(merc, b["id"]), unidad=merc["unidad"]))
            if p.modo_adulto():
                precios.append(tr("las sustancias, al {pct} por ciento de su precio en la calle").format(pct=int(round(f * 100))))
            sabido = p.ms_sabido_txt("barrio:" + b["id"])         # lo que has oído de su semana (mercado_semana.py)
            lista.append(Opcion(tr("{barrio}: {comp}").format(barrio=b["nombre"], comp=comp) + (". " + _may(nota) if nota else "") + (". " + sabido if sabido else ""),
                                ayuda=". ".join(precios) + "."))
        tengo = {k: n for k, n in p.tac()["mercancia"].items() if n > 0 and k in MERCANCIAS}
        for mid, n in tengo.items():
            merc = MERCANCIAS[mid]
            lista.append(Opcion(tr("Vender aquí {mercancia}: llevas {n}").format(mercancia=merc["nombre"], n=n), (lambda mid=mid: (p.vender_reventa(mid), m.refrescar(False))),
                                ayuda=tr("Vendes en la calle, en el barrio donde estás, hasta {lote} de lo que te sobra del encargo, al precio de hoy aquí. Lleva un rato, y si es ilegal alguien puede avisar a la policía.").format(lote=AJ.entero("reventa_lote"))))
        if not lista:
            lista.append(Opcion(tr("Aquí no hay barrios"), ayuda=tr("En el mar no se vende nada.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Reventa por barrio, hoy"), ops)
    app.abrir(m)
