"""El modo constructor: construir algo tuyo en el pueblo (1.8.4, issue 91). Opción «Modo constructor» (Opciones, Modo
constructor: construir lo tuyo): normal, sencillo (la mitad de los problemas), exigente (más problemas) o no; y sus grados:
las inspecciones, el tiempo de las obras y los precios.

La cadena, de la parcela al edificio que usas, sobre lo que ya había:
- Las parcelas (parcelas_constructor de constructor.json), en cada localidad y en el campo, la costa y la montaña, con su
  tamaño en casillas, sus plantas, su precio, su alquiler por semana y sus usos (vivienda, comercio, industria, agrícola).
  Se compran o se alquilan en la oficina que diga el dato: una inmobiliaria o la oficina de urbanismo del ayuntamiento.
  Están en el mapa como solares, con su dirección, en el GPS, el escáner y la lista de lugares.
- El plano: se dibuja de oído en una cuadrícula de la parcela, casilla a casilla y planta a planta (menus_constructor.py),
  o se elige uno hecho (planos_constructor) y se ajusta. Cada casilla es una estancia (estancias_constructor) y las
  estancias iguales y juntas forman una habitación. Hay puertas y ventanas. El juego lee el plano y dice lo que falta.
- El permiso de obra: en la oficina de urbanismo. Cuesta una tasa y tarda unos días, y lo niegan si el plano no cumple
  las normas de la parcela (su uso, sus plantas, lo que pide cada edificio, ventanas donde hacen falta). Se puede untar
  al funcionario, con su riesgo; y si eres alcalde o alcaldesa (alcaldia.py), lo firmas tú, y la prensa lo cuenta.
- La obra: con una constructora (buena y cara, normal o barata que recorta), con obreros contratados por días o con tus
  manos, en jornadas con un juego de oído al compás. Va por fases (fases_obra), cada una con su sonido y sus materiales.
  Los materiales se compran en el almacén (materiales_constructor), te los lleva su camión o los cargas en un vehículo
  de carga (vehiculos_carga), o se roban de noche de otra obra (lugares de tipo obra_ajena). Sin permiso, el inspector
  puede venir: multa y precinto, plazo para legalizar y orden de derribo; al inspector también se le puede untar.
- El edificio: al terminar la obra pasa a ser una casa o un negocio tuyo como los demás (sus facturas, sus impuestos, sus
  robos, sus empleados y su caja), con sus estancias por dentro, que se recorren como las de cualquier casa o local, su
  sonido y su garaje. Un bloque alquila sus pisos; un escondite tiene cuarto secreto y hace sitio a tu banda; una
  gasolinera tiene surtidor. Lo mal hecho da averías; hay incendios y un seguro; se reforma, se amplía, se cambia de uso
  y se vende.

Todo es igual para protagonistas hombres y mujeres. En un servidor en línea no hay modo constructor: el mapa y el dinero
son de todos y los arbitra el servidor; los lugares se ponen en los mapas al jugar (nunca en los datos del mundo), así
que la huella del servidor no cambia. Los números, las frases y los catálogos están en data/datos/constructor.json,
editables con el editor de mods.
"""
import json
import math
import random

from .i18n import tr
from .ajustes import Ajustes, quien_es
from .constructor_carga import parte_que_cabe

AJ = Ajustes("constructor", {
    "metros_casilla": 20, "trabajo_casilla": 2, "equipo_empresa": 6, "obra_dias_min": 3,
    "licencia_base": 300, "licencia_pct": 4, "licencia_dias": 4, "licencia_recargo_pct": 50,
    "soborno_licencia_pct": 60, "soborno_riesgo": 20, "soborno_puntos": 60, "alcalde_prestigio": 3, "alcalde_escandalo": 30,
    "inspeccion_pct": 12, "inspeccion_con_licencia_pct": 2, "inspeccion_terminada_pct": 3, "inspeccion_pocas": 0.4, "inspeccion_muchas": 2,
    "multa_pct": 15, "multa_robado": 400, "plazo_legalizar": 6, "plazo_derribo": 5, "derribo_pct": 10,
    "soborno_inspector_pct": 50, "soborno_inspector_riesgo": 30,
    "obrero_jornal": 70, "obreros_max": 8, "obrero_calidad": 70, "vigilante_jornal": 50, "robo_obra_pct": 8, "robo_obra_parte": 30,
    "jornada_tu": 2, "jornada_horas": 6, "habilidad_jornada": 2, "compas_golpes": 8, "peon_paga": 75, "peon_horas": 6,
    "portes_base": 60, "portes_unidad": 1, "entrega_dias": 1, "descarga_metros": 25, "descarga_minutos": 2,
    "robo_material_riesgo": 30, "robo_material_puntos": 40, "robo_material_max": 30, "noche_desde": 22, "noche_hasta": 6,
    "oficina_abre": 8, "oficina_cierra": 20,
    "defecto_pct": 40, "averias_max": 4, "incendio_pct": 0.3, "incendio_chapuza": 3, "incendio_dano": 30,
    "seguro_milesimas": 3, "seguro_franquicia": 150, "valor_calidad_min": 60, "venta_pct": 115, "venta_ilegal_pct": 50,
    "parcela_venta_pct": 85, "alquiler_parcela_impagos": 3, "renta_piso_casilla": 6, "piso_impago_pct": 6, "piso_vacio_pct": 10,
    "plazas_banda_casilla": 0.5, "escondite_estrellas": 4, "escondite_horas": 3, "cambio_uso_pct": 25,
    "sin_certificado_ingresos_pct": 60, "averia_ingresos_pct": 10,
    "tiempo_rapido": 0.6, "tiempo_lento": 1.6, "precios_baratos": 0.75, "precios_caros": 1.35, "sencillo": 0.5, "exigente": 1.5,
    "prensa_dias": 3,
}, {
    "frases_entrar_urbanismo": [tr("Un mostrador largo, carpetas de colores hasta el techo y alguien que sella papeles sin levantar la vista.")],
    "frases_entrar_inmobiliaria": [tr("Fotos de casas en el escaparate y una moqueta que amortigua los pasos. Te reciben con una sonrisa ensayada.")],
    "frases_entrar_materiales": [tr("Palés de ladrillos, sacos de cemento apilados y el pitido de una carretilla que va marcha atrás.")],
    "frases_comprar_parcela": [tr("Firmas y te dan una carpeta con el plano: {parcela} es tuya.")],
    "frases_alquilar_parcela": [tr("Firmas el contrato de alquiler de {parcela}: {renta} euros cada semana.")],
    "frases_licencia_pedida": [tr("Dejas el plano y pagas la tasa: {euros} euros. El permiso tardará unos {dias} días.")],
    "frases_licencia_concedida": [tr("Te llega una carta del ayuntamiento: el permiso de obra para {parcela} está concedido.")],
    "frases_licencia_denegada": [tr("Urbanismo deniega el permiso de {parcela}: {motivo}. Corrige el plano y vuelve a pedirlo.")],
    "frases_soborno_ok": [tr("Un sobre pasa por debajo del cristal. «Mañana tiene su permiso».")],
    "frases_soborno_mal": [tr("El funcionario mira el sobre y llama a su jefe. Te han pillado intentando comprar un permiso.")],
    "frases_alcalde_firma": [tr("Firmas tú mismo el permiso de {parcela}, con el sello de la alcaldía.")],
    "frases_prensa_alcalde": [tr("Quien ocupa la alcaldía firma su propio permiso de obra para {parcela}.")],
    "frases_prensa_soborno": [tr("Detenido un particular por intentar sobornar a un funcionario de urbanismo.")],
    "frases_prensa_derribo": [tr("Las máquinas derriban una construcción ilegal en {parcela}.")],
    "frases_prensa_obra": [tr("Nueva construcción en {parcela}: {edificio} abre sus puertas.")],
    "frases_obra_empieza": [tr("Llega la primera furgoneta a {parcela}: vallas, una caseta y una hormigonera. La obra ha empezado.")],
    "frases_fase": [tr("En la obra de {parcela} empieza una nueva fase: {fase}.")],
    "frases_falta_material": [tr("La obra de {parcela} está parada: faltan materiales para {fase}. Hace falta {falta}.")],
    "frases_obra_terminada": [tr("Te dan las llaves de {edificio}. Ya sale en el GPS y en tus propiedades.")],
    "frases_obreros_sin_paga": [tr("Hoy no llega para pagar a la cuadrilla de {parcela}: se van a casa.")],
    "frases_robo_obra": [tr("Esta noche han entrado en la obra de {parcela}: se han llevado {que}.")],
    "frases_inspector": [tr("Un inspector municipal se presenta en {parcela}. No hay permiso de obra: multa de {euros} euros y precinto. Tienes {dias} días para legalizarla.")],
    "frases_inspector_robado": [tr("El inspector pide los albaranes de los materiales de {parcela} y no cuadran: hay material robado. Multa de {euros} euros.")],
    "frases_inspector_limpio": [tr("Un inspector pasa por {parcela}, revisa el permiso y se va sin decir nada.")],
    "frases_orden_derribo": [tr("Ha vencido el plazo: hay orden de derribo para lo construido en {parcela}. Tienes {dias} días para legalizarlo o lo tirarán.")],
    "frases_derribo": [tr("Las máquinas del ayuntamiento tiran lo que habías construido en {parcela}. La factura del derribo: {euros} euros.")],
    "frases_soborno_inspector_ok": [tr("El inspector cuenta los billetes y rompe el acta. El expediente de {parcela} no existe.")],
    "frases_soborno_inspector_mal": [tr("El inspector levanta la vista del sobre: «Esto también va al acta». La multa se dobla y te denuncia.")],
    "frases_jornada": [tr("Una jornada en la obra: {tarea}. La obra avanza un {avance} por ciento. Son las {hora}.")],
    "frases_peon": [tr("Una jornada de peón en la obra de la promotora. Te pagan {euros} euros. Son las {hora}.")],
    "frases_robar_material": [tr("Saltas la valla a oscuras y cargas {n} unidades de {material} en el vehículo.")],
    "frases_descarga_obreros": [tr("Paras junto a la obra y la cuadrilla descarga sin que te bajes: {material}.")],
    "frases_descarga_tu": [tr("Te bajas, descargas en la obra {material} y vuelves a subir.")],
    "frases_robar_pillado": [tr("Se enciende un foco y ladra un perro: el vigilante de la obra te ha visto. Llama a la policía.")],
    "frases_averia": [tr("En {edificio} aparece un problema: {averia}. Arreglarlo cuesta unos {euros} euros.")],
    "frases_incendio": [tr("Fuego en {edificio}: un cortocircuito y humo por las ventanas. Los daños son de {euros} euros.")],
    "frases_seguro_paga": [tr("El seguro de {edificio} cubre los daños: pagas solo la franquicia, {euros} euros.")],
    "frases_pisos": [tr("Te llegan las rentas de {edificio}: {euros} euros de {n}.")],
    "frases_piso_impago": [tr("En {edificio}, un inquilino no paga este mes.")],
    "frases_parcela_renta": [tr("Pagas el alquiler semanal de {parcela}: {euros} euros.")],
    "frases_parcela_impago": [tr("No llega para el alquiler de {parcela}: {euros} euros. Van {n} semanas sin pagar.")],
    "frases_parcela_perdida": [tr("El dueño de {parcela} recupera el terreno por impago. Lo que habías construido allí se queda con él.")],
    "frases_vender": [tr("Firmas la venta de {cosa} por {euros} euros. Ya no es tuyo.")],
    "frases_escondite": [tr("Bajas al cuarto secreto y esperas a oscuras. Arriba, las sirenas pasan de largo. Son las {hora}.")],
    "frases_arreglo": [tr("Arreglado: {averia} en {edificio}.")],
    "tareas_jornada": [tr("mezclar cemento y subirlo en cubos"), tr("levantar una hilera de ladrillos con la paleta y el nivel")],
    "inquilinos_pisos": [tr("una pareja de enfermeros"), tr("un estudiante con su gato")],
}, cero=("licencia_base", "licencia_pct", "licencia_dias", "licencia_recargo_pct", "soborno_riesgo", "soborno_puntos", "alcalde_prestigio",
         "alcalde_escandalo", "inspeccion_pct", "inspeccion_con_licencia_pct", "inspeccion_terminada_pct", "inspeccion_pocas", "multa_pct", "multa_robado",
         "derribo_pct", "soborno_inspector_riesgo", "vigilante_jornal", "robo_obra_pct", "robo_obra_parte", "portes_base", "portes_unidad", "entrega_dias",
         "robo_material_riesgo", "robo_material_puntos", "oficina_abre", "noche_hasta", "defecto_pct", "incendio_pct", "incendio_chapuza", "incendio_dano",
         "seguro_milesimas", "seguro_franquicia", "valor_calidad_min", "venta_ilegal_pct", "piso_impago_pct", "piso_vacio_pct", "plazas_banda_casilla",
         "cambio_uso_pct", "averia_ingresos_pct", "habilidad_jornada", "obra_dias_min", "prensa_dias"))

# Lo de serie, por si faltan en los datos: lo mínimo para que el modo funcione. Lo completo está en constructor.json.
PARCELAS_SERIE = [{"id": "par_pb_puerto", "nombre": tr("el Solar del Puerto"), "sitio": tr("del Puerto"), "mapa": "puerto_bravo", "junto": "casa_puerto", "zona": "ciudad",
                   "suelo": "urbano", "ancho": 4, "fondo": 3, "plantas_max": 3, "usos": ["vivienda", "comercio"], "precio": 9000, "alquiler_semana": 180,
                   "oficina": "cons_urbanismo_pb", "revalorizacion": 10, "desc": tr("Un solar entre dos edificios viejos, a dos calles de los muelles.")}]
LUGARES_SERIE = [{"id": "cons_urbanismo_pb", "nombre": tr("Oficina de Urbanismo de Puerto Bravo"), "tipo": "urbanismo", "mapa": "puerto_bravo", "junto": "piso_centro",
                  "desc": tr("La ventanilla del ayuntamiento para las obras: permisos, parcelas municipales, inspecciones y multas.")},
                 {"id": "cons_materiales_pb", "nombre": tr("Almacén de materiales El Ladrillo"), "tipo": "materiales", "mapa": "puerto_bravo", "junto": "taller_poligono",
                  "desc": tr("Ladrillos, cemento, vigas y todo lo de la obra.")}]
EDIFICIOS_SERIE = [{"id": "casa", "nombre": tr("casa"), "un": tr("una casa"), "uso": "vivienda", "tipo_lugar": "casa", "coste_casilla": 700, "plantas_max": 3,
                    "obligatorias": ["cocina", "bano", "dormitorio"], "sonido": "lugar_casa", "desc": tr("Una vivienda para ti.")}]
ESTANCIAS_SERIE = [
    {"id": "salon", "nombre": tr("el salón"), "letra": "S", "accion": "salon", "accion_local": "sentarse", "ventana": True, "desc": tr("Un salón amplio.")},
    {"id": "cocina", "nombre": tr("la cocina"), "letra": "C", "accion": "cocina", "accion_local": "mirar", "desc": tr("Encimera, fogones y fregadero.")},
    {"id": "bano", "nombre": tr("el baño"), "letra": "B", "accion": "bano", "accion_local": "aseo", "desc": tr("Azulejos, lavabo y ducha.")},
    {"id": "dormitorio", "nombre": tr("el dormitorio"), "letra": "D", "accion": "dormitorio", "accion_local": "mirar", "ventana": True, "desc": tr("Un cuarto para la cama.")},
    {"id": "escalera", "nombre": tr("la escalera"), "letra": "E", "accion": "escalera", "accion_local": "mirar", "desc": tr("Peldaños que suben y bajan.")},
    {"id": "garaje", "nombre": tr("el garaje"), "letra": "G", "accion": "garaje", "accion_local": "mirar", "solo_baja": True, "garaje": 0.5, "desc": tr("Sitio para los vehículos.")},
]
FASES_SERIE = [{"id": "terreno", "nombre": tr("preparar el terreno"), "pct": 10, "sonido": "palada_mineral", "materiales": {}, "solo_suelo": True},
               {"id": "estructura", "nombre": tr("la estructura"), "pct": 50, "sonido": "hormigonera", "materiales": {"cemento": 3, "ladrillos": 2}},
               {"id": "acabados", "nombre": tr("los acabados"), "pct": 40, "sonido": "ladrillo_paleta", "materiales": {"pintura": 1}}]
MATERIALES_SERIE = [{"id": "ladrillos", "nombre": tr("palés de ladrillos"), "un": tr("un palé de ladrillos"), "precio": 45},
                    {"id": "cemento", "nombre": tr("sacos de cemento"), "un": tr("un saco de cemento"), "precio": 9},
                    {"id": "pintura", "nombre": tr("botes de pintura"), "un": tr("un bote de pintura"), "precio": 12}]
CONSTRUCTORAS_SERIE = [{"id": "media", "nombre": tr("Obras Hermanos Pardo"), "tipo": "empresa", "precio_pct": 100, "dias_pct": 100, "calidad_min": 62, "calidad_max": 82,
                        "desc": tr("Ni caros ni baratos.")},
                       {"id": "tu", "nombre": tr("tú, con tus manos"), "tipo": "tu", "precio_pct": 0, "dias_pct": 100, "calidad_min": 30, "calidad_max": 90,
                        "desc": tr("Solo pagas los materiales.")}]
AVERIAS_SERIE = [{"id": "gotera", "nombre": tr("una gotera en el techo"), "coste_pct": 2}]
CARGA_SERIE = [{"id": "furgoneta", "carga": 40}, {"id": "camion", "carga": 120}, {"id": "pickup", "carga": 25}]

PARCELAS = [dict(x) for x in PARCELAS_SERIE]
LUGARES = [dict(x) for x in LUGARES_SERIE]
EDIFICIOS = [dict(x) for x in EDIFICIOS_SERIE]
ESTANCIAS = [dict(x) for x in ESTANCIAS_SERIE]
FASES = [dict(x) for x in FASES_SERIE]
MATERIALES = [dict(x) for x in MATERIALES_SERIE]
CONSTRUCTORAS = [dict(x) for x in CONSTRUCTORAS_SERIE]
AVERIAS = [dict(x) for x in AVERIAS_SERIE]
CARGA = [dict(x) for x in CARGA_SERIE]
PLANOS = []

PREFIJO = "cons_"
TIPOS = ("solar", "urbanismo", "inmobiliaria", "materiales", "obra_ajena", "edificio_ajeno")
USOS = {"vivienda": tr("vivienda"), "comercio": tr("comercio"), "industria": tr("industria"), "agricola": tr("agrícola")}
SUELOS = {"urbano": tr("suelo urbano, para edificar"), "industrial": tr("suelo industrial"), "rustico": tr("suelo rústico, de campo")}
SERVIDOR = tr("El modo constructor solo se juega sin conexión: en un servidor, el mapa y el dinero son de todos y los arbitra el servidor.")


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _validos(d, clave, serie, req=("id",)):
    v = d.get(clave)
    lista = [x for x in v if isinstance(x, dict) and all(x.get(k) for k in req)] if isinstance(v, list) else []
    return lista or [dict(x) for x in serie]


def configurar(d):
    PARCELAS[:] = _validos(d, "parcelas_constructor", PARCELAS_SERIE, ("id", "mapa"))
    LUGARES[:] = _validos(d, "lugares_constructor", LUGARES_SERIE, ("id", "mapa", "tipo"))
    EDIFICIOS[:] = _validos(d, "edificios_constructor", EDIFICIOS_SERIE, ("id", "tipo_lugar"))
    ESTANCIAS[:] = _validos(d, "estancias_constructor", ESTANCIAS_SERIE, ("id", "letra"))
    FASES[:] = _validos(d, "fases_obra", FASES_SERIE)
    MATERIALES[:] = _validos(d, "materiales_constructor", MATERIALES_SERIE)
    CONSTRUCTORAS[:] = _validos(d, "constructoras", CONSTRUCTORAS_SERIE, ("id", "tipo"))
    AVERIAS[:] = _validos(d, "averias_constructor", AVERIAS_SERIE)
    CARGA[:] = _validos(d, "vehiculos_carga", CARGA_SERIE)
    PLANOS[:] = [x for x in d.get("planos_constructor", []) if isinstance(x, dict) and x.get("id") and x.get("plantas")]


def _de(lista, ident):
    return next((x for x in lista if x.get("id") == ident), None)


def parcela(pid):
    return _de(PARCELAS, pid)


def edificio(eid):
    return _de(EDIFICIOS, eid)


def material(mid):
    return _de(MATERIALES, mid)


def constructora(cid):
    return _de(CONSTRUCTORAS, cid)


def estancia_letra(letra):
    return next((e for e in ESTANCIAS if str(e.get("letra", "")) == letra), None)


def estancia(eid):
    return _de(ESTANCIAS, eid)


def lid_de(pid):
    return PREFIJO + str(pid)


def pid_de(lid):
    return str(lid)[len(PREFIJO):] if str(lid).startswith(PREFIJO) else None


def euros(n):
    n = int(round(n))
    return tr("1 euro") if n == 1 else tr("{n} euros").format(n=n)


# ====================================================================== las opciones
def _cfg(p, k):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        from . import config
        return config.POR_DEFECTO.get(k, "normal")


def activo(p):
    """¿Hay modo constructor? Con la opción y fuera de un servidor en línea."""
    return _cfg(p, "constructor") != "no" and not getattr(p, "en_servidor", False)


def f_problemas(p):
    g = _cfg(p, "constructor")
    return AJ("sencillo") if g == "sencillo" else AJ("exigente") if g == "exigente" else 1.0


def f_tiempo(p):
    g = _cfg(p, "constructor_tiempo")
    return AJ("tiempo_rapido") if g == "rapido" else AJ("tiempo_lento") if g == "lento" else 1.0


def f_precios(p):
    g = _cfg(p, "constructor_precios")
    return AJ("precios_baratos") if g == "baratos" else AJ("precios_caros") if g == "caros" else 1.0


def f_inspecciones(p):
    g = _cfg(p, "constructor_inspecciones")
    return 0.0 if g == "nunca" else AJ("inspeccion_pocas") if g == "pocas" else AJ("inspeccion_muchas") if g == "muchas" else 1.0


def eres_alcalde(p, mapa=None):
    """¿Eres alcalde o alcaldesa de esa localidad? Lo dice la alcaldía (alcaldia.py). Sin red: un fallo de la alcaldía no
    puede contar como «no eres alcalde» (issue 123, B9b)."""
    from . import alcaldia
    return bool(alcaldia.eres_alcalde(p, mapa=mapa))


# ====================================================================== el estado guardado
def estado(p):
    """j.constructor: {"proyectos": {parcela: proyecto}, "habilidad", "carga", "pedidos", "prensa", "vendidas", "xy", "peon_dia", "robo_dia", "jornada_dia"}."""
    d = getattr(p.j, "constructor", None)
    if not isinstance(d, dict):
        d = p.j.constructor = {}
    d.setdefault("proyectos", {})
    d.setdefault("habilidad", 0.0)
    d.setdefault("carga", {})
    d.setdefault("robado_carga", 0)
    d.setdefault("pedidos", [])
    d.setdefault("prensa", [])
    d.setdefault("vendidas", {})
    d.setdefault("xy", {})
    d.setdefault("peon_dia", -1)
    d.setdefault("robo_dia", -1)
    d.setdefault("jornada_dia", -1)
    return d


def proyecto(p, pid):
    return estado(p)["proyectos"].get(pid)


def proyectos(p):
    return estado(p)["proyectos"]


def _cobrar(p, n):
    """Cobra del bolsillo y, si no llega, del banco. False si no hay bastante entre los dos (y no cobra nada)."""
    j = p.j
    n = int(round(n))
    if n <= 0:
        return True
    banco = int(getattr(j, "banco", 0) or 0)
    if j.dinero + banco < n:
        return False
    de_mano = min(j.dinero, n)
    j.dinero -= de_mano
    if n > de_mano:
        j.banco = banco - (n - de_mano)
    return True


def _cobrar_o_deuda(p, pr, n):
    """Lo que se debe al ayuntamiento: se cobra si se puede; si no, queda como deuda del proyecto."""
    if _cobrar(p, n):
        return True
    pr["deuda"] = int(pr.get("deuda", 0)) + int(round(n))
    return False


def _prensa(p, texto):
    st = estado(p)
    st["prensa"].append({"dia": int(p.dia), "t": texto})
    st["prensa"][:] = st["prensa"][-12:]


def noticias(p):
    """Lo que cuenta la prensa estos días de tus obras (extras2.noticia)."""
    try:
        st = estado(p)
    except AttributeError:
        return []
    return [x["t"] for x in st["prensa"] if int(p.dia) - int(x.get("dia", 0)) <= AJ.entero("prensa_dias")]


def _avisar(p, texto, sonido=None):
    if sonido:
        p.son(sonido, cat="interfaz", vol=0.7)
    p.decir(quien_es(texto))


# ====================================================================== el plano
def plano_vacio(par):
    w, h = max(1, int(_num(par.get("ancho"), 4))), max(1, int(_num(par.get("fondo"), 3)))
    return {"ancho": w, "fondo": h, "plantas": [["." * w for _ in range(h)]], "puertas": [], "ventanas": []}


def _xyz(t):
    try:
        if isinstance(t, (list, tuple)):
            return [int(t[0]), int(t[1]), int(t[2]) if len(t) > 2 else 0]
        partes = [int(x) for x in str(t).replace(" ", "").split(",")]
        return [partes[0], partes[1], partes[2] if len(partes) > 2 else 0]
    except (ValueError, IndexError, TypeError):
        return None


def plano_de_datos(pl, par):
    """Un plano hecho de los datos, puesto en la parcela (desde la esquina de la calle). None si no cabe."""
    w, h = int(_num(pl.get("ancho"), 0)), int(_num(pl.get("fondo"), 0))
    if w > int(par.get("ancho", 0)) or h > int(par.get("fondo", 0)) or w < 1 or h < 1:
        return None
    nuevo = plano_vacio(par)
    plantas = []
    for planta in pl.get("plantas", []):
        filas = planta.get("filas", []) if isinstance(planta, dict) else planta
        rejilla = []
        for y in range(nuevo["fondo"]):
            fila = str(filas[y]) if y < len(filas) else ""
            fila = "".join(c if estancia_letra(c) else "." for c in fila[:w])
            rejilla.append((fila + "." * nuevo["ancho"])[:nuevo["ancho"]])
        plantas.append(rejilla)
    if not plantas:
        return None
    nuevo["plantas"] = plantas
    nuevo["puertas"] = [t for t in (_xyz(x) for x in pl.get("puertas", [])) if t]
    nuevo["ventanas"] = [t for t in (_xyz(x) for x in pl.get("ventanas", [])) if t]
    return nuevo


def letra(plano, x, y, z):
    try:
        return plano["plantas"][z][y][x]
    except (IndexError, KeyError, TypeError):
        return "."


def poner(plano, x, y, z, c):
    while len(plano["plantas"]) <= z:
        plano["plantas"].append(["." * plano["ancho"] for _ in range(plano["fondo"])])
    fila = plano["plantas"][z][y]
    plano["plantas"][z][y] = fila[:x] + c + fila[x + 1:]
    if c == ".":
        for k in ("puertas", "ventanas"):
            plano[k] = [t for t in plano[k] if list(t) != [x, y, z]]
    while len(plano["plantas"]) > 1 and all(set(f) <= {"."} for f in plano["plantas"][-1]):
        plano["plantas"].pop()


def alternar(plano, clave, x, y, z):
    t = [x, y, z]
    if t in [list(v) for v in plano[clave]]:
        plano[clave] = [v for v in plano[clave] if list(v) != t]
        return False
    plano[clave].append(t)
    return True


def tiene(plano, clave, x, y, z):
    return [x, y, z] in [list(v) for v in plano.get(clave, [])]


def plantas_con_algo(plano):
    return sum(1 for pl in plano["plantas"] if any(c != "." for f in pl for c in f))


def casillas(plano):
    return sum(1 for pl in plano["plantas"] for f in pl for c in f if c != ".")


def suelo(plano):
    return sum(1 for f in plano["plantas"][0] for c in f if c != ".") if plano["plantas"] else 0


def habitaciones(plano):
    """Las estancias iguales y juntas de cada planta, como habitaciones: [{"est", "z", "celdas", "ventanas", "puerta"}]."""
    res = []
    for z, pl in enumerate(plano["plantas"]):
        visto = set()
        for y in range(len(pl)):
            for x in range(len(pl[y])):
                c = pl[y][x]
                if c == "." or (x, y) in visto:
                    continue
                pila, celdas = [(x, y)], []
                visto.add((x, y))
                while pila:
                    cx, cy = pila.pop()
                    celdas.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if (nx, ny) not in visto and 0 <= ny < len(pl) and 0 <= nx < len(pl[ny]) and pl[ny][nx] == c:
                            visto.add((nx, ny))
                            pila.append((nx, ny))
                celdas.sort(key=lambda t: (t[1], t[0]))
                res.append({"est": estancia_letra(c) or {}, "letra": c, "z": z, "celdas": celdas,
                            "ventanas": sum(1 for cx, cy in celdas if tiene(plano, "ventanas", cx, cy, z)),
                            "puerta": any(tiene(plano, "puertas", cx, cy, z) for cx, cy in celdas)})
    return res


def planta_txt(z):
    return tr("la planta baja") if z == 0 else tr("la planta {n}").format(n=z)


def errores_fisicos(plano):
    """Lo que hace imposible levantarlo: sin nada, sin puerta, casillas en el aire, plantas sin escalera..."""
    err = []
    if not plano or casillas(plano) == 0:
        return [tr("el plano está vacío")]
    if not any(t[2] == 0 and letra(plano, t[0], t[1], 0) != "." for t in plano.get("puertas", [])):
        err.append(tr("no hay ninguna puerta a la calle en la planta baja"))
    n = len(plano["plantas"])
    for z in range(1, n):
        for y in range(plano["fondo"]):
            for x in range(plano["ancho"]):
                c = letra(plano, x, y, z)
                if c == ".":
                    continue
                abajo = estancia_letra(letra(plano, x, y, z - 1))
                if abajo is None or abajo.get("sin_techo"):
                    err.append(tr("en {p} hay casillas en el aire, sin nada debajo que las sostenga").format(p=planta_txt(z)))
                    break
            else:
                continue
            break
        con_escalera = any(estancia_letra(letra(plano, x, y, z)) and estancia_letra(letra(plano, x, y, z)).get("accion") == "escalera"
                           and estancia_letra(letra(plano, x, y, z - 1)) and estancia_letra(letra(plano, x, y, z - 1)).get("accion") == "escalera"
                           for y in range(plano["fondo"]) for x in range(plano["ancho"]))
        if not con_escalera:
            err.append(tr("no hay una escalera que suba de {a} a {b}: una casilla de escalera en las dos plantas, una encima de otra").format(a=planta_txt(z - 1), b=planta_txt(z)))
    for z in range(1, n):
        if any(estancia_letra(c) and estancia_letra(c).get("solo_baja") for f in plano["plantas"][z] for c in f):
            err.append(tr("en {p} hay estancias que solo pueden ir en la planta baja").format(p=planta_txt(z)))
    return err


def errores_normas(plano, ed, par):
    """Lo que el ayuntamiento no permite: el uso de la parcela, las plantas, lo que pide el edificio y las ventanas."""
    err = []
    if ed is None or par is None:
        return [tr("falta saber qué se construye")]
    uso = ed.get("uso", "vivienda")
    if uso not in (par.get("usos") or []):
        err.append(tr("en esta parcela no se permite {uso}; solo {usos}").format(uso=USOS.get(uso, uso), usos=", ".join(USOS.get(u, u) for u in par.get("usos") or [])))
    n = plantas_con_algo(plano)
    tope = min(int(_num(par.get("plantas_max"), 2)), int(_num(ed.get("plantas_max"), 2)))
    if n > tope:
        err.append(tr("tiene {n} plantas y aquí se permiten {m}").format(n=n, m=tope))
    if n < int(_num(ed.get("plantas_min"), 1)):
        err.append(tr("{un} necesita al menos {m} plantas").format(un=ed.get("un", ed.get("nombre", "")), m=int(_num(ed.get("plantas_min"), 1))))
    letras = {c for pl in plano["plantas"] for f in pl for c in f}
    for eid in ed.get("obligatorias") or []:
        e = estancia(eid)
        if e is not None and e.get("letra") not in letras:
            err.append(tr("le falta {e}").format(e=e.get("nombre", eid)))
    for h in habitaciones(plano):
        if h["est"].get("ventana") and not h["ventanas"]:
            err.append(tr("{e} de {p} necesita una ventana").format(e=h["est"].get("nombre", "?"), p=planta_txt(h["z"])))
    return err


def clave_plano(pr):
    return json.dumps([pr.get("edificio"), pr.get("plano")], sort_keys=True)


def leer_plano(pr):
    """El plano leído en voz alta: tamaño, plantas, habitaciones y lo que falta."""
    plano = pr.get("plano")
    ed = edificio(pr.get("edificio"))
    par = parcela(pr["parcela"])
    if not plano or casillas(plano) == 0:
        return tr("Aún no hay plano: el solar está vacío.")
    n = casillas(plano)
    partes = [tr("{que}. Plano de {w} casillas de ancho por {h} de fondo, con {pl} plantas: {n} casillas construidas, unos {m} metros cuadrados.").format(
        que=_mayus((ed or {}).get("un", tr("Sin decidir qué se construye"))), w=plano["ancho"], h=plano["fondo"], pl=plantas_con_algo(plano), n=n,
        m=int(n * AJ("metros_casilla")))]
    for z in range(len(plano["plantas"])):
        hs = [h for h in habitaciones(plano) if h["z"] == z]
        if not hs:
            continue
        cosas = []
        for h in hs:
            t = tr("{e}, de {n} casillas").format(e=h["est"].get("nombre", "?"), n=len(h["celdas"])) if len(h["celdas"]) > 1 else str(h["est"].get("nombre", "?"))
            if h["ventanas"]:
                t += tr(", con ventana") if h["ventanas"] == 1 else tr(", con {n} ventanas").format(n=h["ventanas"])
            if h["puerta"]:
                t += tr(", con la puerta de la calle")
            cosas.append(t)
        partes.append(tr("En {p}: {c}.").format(p=planta_txt(z), c="; ".join(cosas)))
    fis = errores_fisicos(plano)
    nor = errores_normas(plano, ed, par)
    if fis:
        partes.append(tr("No se puede levantar así: {e}.").format(e="; ".join(fis)))
    if nor:
        partes.append(tr("Para el permiso de obra: {e}.").format(e="; ".join(nor)))
    if not fis and not nor:
        partes.append(tr("El plano está bien: se puede levantar y cumple las normas de la parcela."))
    return " ".join(partes)


# ====================================================================== precios y tiempos
def precio_parcela(p, par):
    return int(round(_num(par.get("precio"), 5000) * f_precios(p)))


def renta_parcela(p, par):
    return int(round(_num(par.get("alquiler_semana"), 100) * f_precios(p)))


def casillas_obra(pr):
    """Las casillas que hay que levantar: todo el plano, o lo que cambia respecto a lo ya construido (una reforma)."""
    plano = pr.get("plano") or {"plantas": []}
    hecho = pr.get("hecho")
    if not hecho:
        return casillas(plano)
    viejo = hecho.get("plano") or {"plantas": []}
    n = 0
    for z in range(max(len(plano["plantas"]), len(viejo["plantas"]))):
        for y in range(plano.get("fondo", 0)):
            for x in range(plano.get("ancho", 0)):
                a, b = letra(plano, x, y, z), letra(viejo, x, y, z)
                if a != b and a != ".":
                    n += 1
                elif a != b:
                    n += 0.3
    return int(math.ceil(n))


def _extras(pr):
    plano = pr.get("plano") or {"plantas": []}
    return sum(_num((estancia_letra(c) or {}).get("coste_extra"), 0) for pl in plano["plantas"] for f in pl for c in f if c != ".")


def presupuesto(p, pr, con=None):
    """Lo que cuesta la obra con una constructora: casillas por el precio de la casilla del edificio, y lo de más."""
    ed = edificio(pr.get("edificio")) or {}
    base = casillas_obra(pr) * _num(ed.get("coste_casilla"), 700) + (_extras(pr) if not pr.get("hecho") else 0)
    hecho = pr.get("hecho")
    if hecho and hecho.get("edificio") != pr.get("edificio"):
        base += valor(p, pr) * AJ("cambio_uso_pct") / 100.0
    pct = _num((con or {}).get("precio_pct"), 100) if con else 100
    return int(round(base * f_precios(p) * pct / 100.0))


def trabajo_total(pr):
    return max(1.0, casillas_obra(pr) * AJ("trabajo_casilla"))


def dias_empresa(p, pr, con):
    return max(AJ.entero("obra_dias_min"), int(math.ceil(trabajo_total(pr) / max(1.0, AJ("equipo_empresa")) * _num(con.get("dias_pct"), 100) / 100.0 * f_tiempo(p))))


def tasa_licencia(p, pr):
    return int(round(AJ("licencia_base") * f_precios(p) + presupuesto(p, pr) * AJ("licencia_pct") / 100.0))


def dias_licencia(p):
    return max(1, int(math.ceil(AJ("licencia_dias") * f_tiempo(p)))) if AJ("licencia_dias") > 0 else 0


def precio_material(p, mid):
    return max(1, int(round(_num((material(mid) or {}).get("precio"), 10) * f_precios(p))))


def _fases_tramos():
    total = sum(max(0.0, _num(f.get("pct"), 0)) for f in FASES) or 1.0
    tramos, acum = [], 0.0
    for f in FASES:
        a = acum
        acum += max(0.0, _num(f.get("pct"), 0)) / total
        tramos.append((a, acum, f))
    return tramos


def materiales_fase(pr, k):
    """{material: unidades} que pide la fase k de la obra de este proyecto."""
    f = FASES[k]
    n = casillas_obra(pr)
    if f.get("solo_suelo"):
        plano = pr.get("plano")
        n = suelo(plano) if not pr.get("hecho") else min(n, suelo(plano))
    mats = f.get("materiales") or {}
    return {m: int(math.ceil(_num(c, 0) * n)) for m, c in mats.items() if material(m) and _num(c, 0) > 0}


def fase_actual(pr):
    o = pr.get("obra") or {}
    r = float(o.get("avance", 0)) / max(1e-9, float(o.get("total", 1)))
    for k, (a, b, f) in enumerate(_fases_tramos()):
        if r < b - 1e-9:
            return k
    return len(FASES) - 1


def falta_fase(pr, k=None):
    """Lo que falta en la obra para empezar la fase k (la de ahora si no se dice): {material: unidades}."""
    o = pr.get("obra") or {}
    k = fase_actual(pr) if k is None else k
    if k in o.get("fases_hechas", []):
        return {}
    stock = o.get("material", {})
    return {m: n - int(stock.get(m, 0)) for m, n in materiales_fase(pr, k).items() if n > int(stock.get(m, 0))}


def falta_total(pr):
    """Lo que falta para acabar la obra entera, con lo que ya hay en ella."""
    o = pr.get("obra") or {}
    hechas = set(o.get("fases_hechas", []))
    total = {}
    for k in range(fase_actual(pr), len(FASES)):
        if k in hechas:
            continue
        for m, n in materiales_fase(pr, k).items():
            total[m] = total.get(m, 0) + n
    stock = o.get("material", {})
    return {m: n - int(stock.get(m, 0)) for m, n in total.items() if n > int(stock.get(m, 0))}


def materiales_txt(d):
    if not d:
        return tr("nada")
    return ", ".join(tr("{n} {m}").format(n=n, m=(material(m) or {}).get("nombre", m)) for m, n in sorted(d.items()) if n > 0) or tr("nada")


def coste_materiales(p, d):
    return sum(precio_material(p, m) * n for m, n in d.items() if n > 0)


def es_propia(pr):
    o = pr.get("obra") or {}
    return (constructora(o.get("constructora")) or {}).get("tipo") in ("tu", "obreros")


# ====================================================================== el valor de lo construido
def valor(p, pr):
    """Lo que vale el edificio terminado: lo que costaría hacerlo, por su calidad, y el terreno."""
    h = pr.get("hecho")
    par = parcela(pr["parcela"]) or {}
    terreno = _num(par.get("precio"), 5000) * (1 + _num(par.get("revalorizacion"), 0) / 100.0)
    if not h:
        return int(terreno)
    ed = edificio(h.get("edificio")) or {}
    base = casillas(h.get("plano") or {"plantas": []}) * _num(ed.get("coste_casilla"), 700)
    mn = AJ("valor_calidad_min")
    cal = float(h.get("calidad", 60))
    return int(round(base * (mn + (100 - mn) * cal / 100.0) / 100.0 + terreno))


def precio_venta(p, pr):
    par = parcela(pr["parcela"]) or {}
    if pr.get("modo") == "alquiler":
        return 0
    h = pr.get("hecho")
    if not h:
        return int(round(precio_parcela(p, par) * AJ("parcela_venta_pct") / 100.0))
    pct = AJ("venta_pct") if h.get("legal") else AJ("venta_ilegal_pct")
    return int(round(valor(p, pr) * f_precios(p) * pct / 100.0 * (1 - 0.05 * len(h.get("averias", [])))))


def ingresos(p, pr):
    """Lo que da al día un negocio construido: lo que rinde cada casilla de sus estancias, con sus averías y su permiso."""
    h = pr.get("hecho") or {}
    plano = h.get("plano") or {"plantas": []}
    base = sum(_num((estancia_letra(c) or {}).get("rinde"), 0) for pl in plano["plantas"] for f in pl for c in f if c != ".")
    base *= f_precios(p)
    if not h.get("uso_ok"):
        base *= AJ("sin_certificado_ingresos_pct") / 100.0
    base *= max(0.0, 1 - AJ("averia_ingresos_pct") * len(h.get("averias", [])) / 100.0)
    return int(round(base))


def pisos(pr):
    """Los pisos de alquiler de un bloque: las habitaciones de estancia «piso» (cada una es un piso)."""
    h = pr.get("hecho") or {}
    return [x for x in habitaciones(h.get("plano") or {"plantas": []}) if x["est"].get("id") == "piso"]


def garaje_de(plano):
    return int(sum(_num((estancia_letra(c) or {}).get("garaje"), 0) for pl in plano["plantas"] for f in pl for c in f if c != "."))


def plazas_banda(j):
    """Las plazas para tu banda que dan tus escondites construidos (banda_propia.cupo)."""
    d = getattr(j, "constructor", None)
    if not isinstance(d, dict):
        return 0
    n = 0
    for pr in (d.get("proyectos") or {}).values():
        h = pr.get("hecho") if isinstance(pr, dict) else None
        if h and (edificio(h.get("edificio")) or {}).get("banda"):
            n += casillas(h.get("plano") or {"plantas": []}) * AJ("plazas_banda_casilla")
    return int(n)


def con_secreto(pr):
    h = (pr or {}).get("hecho") or {}
    return any(x["est"].get("accion") == "secreto" for x in habitaciones(h.get("plano") or {"plantas": []}))


# ====================================================================== los lugares en el mapa
def es_suyo(p, l):
    """¿Abre este lugar un menú del modo constructor? (las oficinas, el almacén, las obras y los solares)."""
    return l is not None and str(getattr(l, "id", "")).startswith(PREFIJO) and getattr(l, "tipo", None) in TIPOS


def es_edificio(l):
    """¿Es un edificio construido por ti (una casa o un negocio de los tuyos)?"""
    return l is not None and str(getattr(l, "id", "")).startswith(PREFIJO) and bool(getattr(l, "d", {}).get("constructor"))


def _mayus(t):
    t = str(t)
    return t[:1].upper() + t[1:]


def _nombre_edificio(pr):
    h = pr.get("hecho") or {}
    if h.get("nombre"):
        return h["nombre"]
    ed = edificio(h.get("edificio")) or {}
    par = parcela(pr["parcela"]) or {}
    corto = str(ed.get("corto") or ed.get("nombre") or tr("edificio"))
    return _mayus((corto + " " + str(par.get("sitio", ""))).strip())          # solo la primera letra: capitalize() bajaba los nombres propios


def nombre_obra(pr):
    """Cómo se llama lo de esa parcela al hablar de ello: el edificio o el solar."""
    if pr.get("hecho"):
        return _nombre_edificio(pr)
    return str((parcela(pr["parcela"]) or {}).get("nombre", pr["parcela"]))


def _cap(t):
    t = str(t)
    return t[:1].upper() + t[1:]


def _dict_lugar(p, par, pr):
    """El diccionario del lugar de una parcela: el solar (con o sin obra) o el edificio construido."""
    lid = lid_de(par["id"])
    obra = bool(pr and pr.get("obra"))
    h = (pr or {}).get("hecho")
    if pr is None or not h:
        desc = str(par.get("desc", ""))
        if pr is None:
            of = _de(LUGARES, par.get("oficina")) or {}
            desc += " " + tr("Se vende o se alquila: pregunta en {o}.").format(o=of.get("nombre", tr("la oficina de urbanismo")))
        elif obra:
            desc += " " + tr("Tuya, y en obras.")
        else:
            desc += " " + tr("Tuya.")
        return {"id": lid, "nombre": _cap(par.get("nombre", lid)), "tipo": "solar", "desc": desc.strip(), "sonido": "lugar_obra" if obra else "lugar_generico",
                "parcela": par["id"]}
    ed = edificio(h.get("edificio")) or {}
    d = {"id": lid, "nombre": _nombre_edificio(pr), "tipo": ed.get("tipo_lugar", "casa"),
         "desc": (str(ed.get("desc", "")) + " " + tr("Lo has construido tú.") + (" " + tr("Ahora, en obras.") if obra else "")).strip(),
         "sonido": "lugar_obra" if obra else ed.get("sonido", "lugar_casa"), "precio": valor(p, pr), "constructor": par["id"], "parcela": par["id"]}
    if d["tipo"] == "negocio":
        d["ingresos"] = ingresos(p, pr)
        d["_plano"] = h.get("plano")                             # sus salas, para recorrerlo por dentro (sistemas.Local)
    else:
        d["garaje"] = garaje_de(h.get("plano") or {"plantas": []})
    if ed.get("surtidor"):
        d["surtidor"] = True
    return d


def _quiere(p):
    """{id: (mapa, diccionario, ancla)} de los lugares del modo constructor que tienen que estar ahora en los mapas."""
    if getattr(p, "en_servidor", False):
        return {}
    st = estado(p)
    on = activo(p)
    res = {}
    if on:
        for d in LUGARES:
            res[str(d["id"])] = (d.get("mapa"), {"id": str(d["id"]), "nombre": d.get("nombre", d["id"]), "tipo": d.get("tipo"), "desc": d.get("desc", ""),
                                                 "sonido": d.get("sonido") or {"materiales": "lugar_taller", "obra_ajena": "lugar_obra"}.get(d.get("tipo"), "lugar_generico")},
                                  d.get("junto"))
    for par in PARCELAS:
        pid = par["id"]
        lid = lid_de(pid)
        pr = st["proyectos"].get(pid)
        if pid in st["vendidas"]:
            v = st["vendidas"][pid]
            if isinstance(v, dict) and v.get("nombre") and on:
                res[lid] = (par.get("mapa"), {"id": lid, "nombre": v["nombre"], "tipo": "edificio_ajeno",
                                              "desc": tr("Lo construiste tú, pero ya no es tuyo: lo vendiste."), "sonido": v.get("sonido") or "lugar_casa"}, par.get("junto"))
            continue
        if pr is None and not on:
            continue
        if pr is not None and not on and not pr.get("hecho"):
            continue
        res[lid] = (par.get("mapa"), _dict_lugar(p, par, pr), par.get("junto"))
    return res


def limpiar_mapas(mapas):
    """Quita de los mapas los lugares del modo constructor (los de otra partida: los mapas se comparten)."""
    for m in mapas.values():
        for dic in (m.lugares, getattr(m, "lugares_todos", {})):
            for k in [k for k in dic if str(k).startswith(PREFIJO)]:
                dic.pop(k, None)


def _parar_canal(p, lid):
    canales = getattr(p, "canales_lugar", None)
    if isinstance(canales, dict) and lid in canales:
        try:
            canales.pop(lid).parar()
        except Exception:
            pass


def colocar(p, forzar=False):
    """Pone en los mapas los lugares del modo constructor que tocan y quita los demás. Barato: se llama a menudo."""
    mapas = getattr(p, "mapas", None)
    if not mapas:
        return
    quiere = _quiere(p)
    firma = json.dumps({k: [v[0], v[1]] for k, v in quiere.items()}, sort_keys=True, default=str)
    hay = {k for m in mapas.values() for k in m.lugares if str(k).startswith(PREFIJO)}
    if not forzar and firma == getattr(p, "_cons_firma", None) and hay == set(quiere) and all(k in p.lugares for k in quiere):
        return
    p._cons_firma = firma
    from .mundo import Lugar
    from . import mudanza
    st = estado(p) if not getattr(p, "en_servidor", False) else {"xy": {}}
    for m in mapas.values():                                     # lo que sobra, fuera
        for dic in (m.lugares, getattr(m, "lugares_todos", {})):
            for k in [k for k in dic if str(k).startswith(PREFIJO) and k not in quiere]:
                dic.pop(k, None)
    for k in [k for k in p.lugares if str(k).startswith(PREFIJO) and k not in quiere]:
        p.lugares.pop(k, None)
        _parar_canal(p, k)
        if getattr(p, "lugar_act", None) is not None and getattr(p.lugar_act, "id", None) == k:
            p.lugar_act = None
    for lid in sorted(quiere):
        mapa, dl, junto = quiere[lid]
        m = mapas.get(mapa)
        if m is None:
            continue
        viejo = m.lugares.get(lid)
        if viejo is not None and viejo.tipo == dl["tipo"]:
            if viejo.sonido != dl.get("sonido"):
                _parar_canal(p, lid)
            viejo.d.update(dl)
            viejo.nombre = dl["nombre"]
            viejo.desc = dl.get("desc", "")
            viejo.sonido = dl.get("sonido") or viejo.sonido
            p.lugares[lid] = viejo
            continue
        if viejo is not None:
            _parar_canal(p, lid)
        xy = st["xy"].get(lid)
        ancla = m.lugares_todos.get(junto) if junto else None
        if ancla is None and not xy:
            ancla = next((l for l in m.lugares_todos.values() if not str(l.id).startswith(PREFIJO)), None)
            if ancla is None:
                continue
        d = dict(dl)
        d["xy"] = list(xy) if xy else [ancla.x, ancla.y]
        lugar = Lugar(d, m)
        if not xy:
            d.pop("xy", None)
            mudanza._situar(lugar, ancla, m)
            st["xy"][lid] = [round(lugar.x, 2), round(lugar.y, 2)]
            lugar.d.pop("bloque", None)
            lugar.d.pop("lado", None)
            lugar.d.pop("pos", None)
        lugar.d["xy"] = [lugar.x, lugar.y]
        m.lugares[lid] = lugar
        m.lugares_todos[lid] = lugar
        p.lugares[lid] = lugar


def actualizar(p, dt):
    """Cada poco: que estén en los mapas los lugares que tocan."""
    p._t_constructor = getattr(p, "_t_constructor", 0.0) - dt
    if p._t_constructor > 0:
        return
    p._t_constructor = 2.0
    colocar(p)


# ====================================================================== comprar y alquilar parcelas
def disponible(p, par):
    st = estado(p)
    return par["id"] not in st["proyectos"] and par["id"] not in st["vendidas"]


def parcelas_de_oficina(p, l):
    """Las parcelas que se compran o alquilan en esta oficina (y, en una oficina de urbanismo, las de su localidad sin oficina propia)."""
    res = []
    for par in PARCELAS:
        of = par.get("oficina")
        if of == l.id or (not _de(LUGARES, of) and l.tipo == "urbanismo" and par.get("mapa") == l.mapa):
            res.append(par)
    return res


def _nuevo_proyecto(p, par, modo, pagado, renta=0):
    return {"parcela": par["id"], "modo": modo, "precio": int(pagado), "renta": int(renta), "renta_dia": int(p.dia) + 7, "impagos": 0,
            "edificio": None, "plano": None, "licencia": "no", "licencia_dia": 0, "licencia_firma": "", "licencia_plano": "",
            "obra": None, "precinto": False, "plazo": 0, "derribo": 0, "deuda": 0, "multas": 0, "hecho": None, "desde": int(p.dia)}


def comprar_parcela(p, pid):
    par = parcela(pid)
    if par is None or not disponible(p, par):
        return False
    precio = precio_parcela(p, par)
    if not p.pagar(precio):
        return False
    estado(p)["proyectos"][pid] = _nuevo_proyecto(p, par, "compra", precio)
    p.son("mision_ok", cat="interfaz")
    p.decir(AJ.frase("frases_comprar_parcela", parcela=par.get("nombre", pid)), True)
    colocar(p, forzar=True)
    return True


def alquilar_parcela(p, pid):
    par = parcela(pid)
    if par is None or not disponible(p, par):
        return False
    renta = renta_parcela(p, par)
    if not p.pagar(renta):                                        # la primera semana, por adelantado
        return False
    estado(p)["proyectos"][pid] = _nuevo_proyecto(p, par, "alquiler", 0, renta)
    p.son("mision_ok", cat="interfaz")
    p.decir(AJ.frase("frases_alquilar_parcela", parcela=par.get("nombre", pid), renta=renta), True)
    colocar(p, forzar=True)
    return True


def _quitar(p, pid, vendida=None):
    st = estado(p)
    pr = st["proyectos"].pop(pid, None)
    lid = lid_de(pid)
    if lid in p.j.propiedades:
        p.j.propiedades.remove(lid)
    if vendida is not None:
        st["vendidas"][pid] = vendida
    st["pedidos"][:] = [x for x in st["pedidos"] if x.get("parcela") != pid]
    colocar(p, forzar=True)
    return pr


def vender(p, pid):
    """Vende la parcela o el edificio (si es tuya, no alquilada). Lo construido sigue en el mapa, de otros."""
    pr = proyecto(p, pid)
    if pr is None or pr.get("modo") == "alquiler":
        return False
    if pr.get("deuda"):
        p.app.son("error")
        p.decir(tr("Primero paga lo que debes al ayuntamiento por esta obra: {e}.").format(e=euros(pr["deuda"])), True)
        return False
    n = precio_venta(p, pr)
    cosa = nombre_obra(pr)
    h = pr.get("hecho")
    _quitar(p, pid, vendida={"nombre": _nombre_edificio(pr), "sonido": (edificio(h.get("edificio")) or {}).get("sonido")} if h else {})
    p.dar_dinero(n)
    p.decir(AJ.frase("frases_vender", cosa=cosa, euros=n), True)
    return True


def dejar_alquiler(p, pid):
    pr = proyecto(p, pid)
    if pr is None or pr.get("modo") != "alquiler":
        return False
    _quitar(p, pid)
    p.decir(tr("Devuelves las llaves de {p}: se acaba el alquiler. Lo que hubieras construido allí se queda con el dueño.").format(
        p=(parcela(pid) or {}).get("nombre", pid)), True)
    return True


# ====================================================================== el permiso de obra
def licencia_valida(pr):
    return pr.get("licencia") == "si" and pr.get("licencia_plano") == clave_plano(pr)


def licencia_txt(p, pr):
    lic = pr.get("licencia")
    if lic == "pedida":
        return tr("permiso de obra pedido: lo resuelven el {f}").format(f=p.fecha_txt(int(pr.get("licencia_dia", p.dia))))
    if lic == "si" and licencia_valida(pr):
        return {"alcalde": tr("con permiso de obra, firmado por ti desde la alcaldía"), "soborno": tr("con permiso de obra, comprado bajo cuerda")}.get(
            pr.get("licencia_firma"), tr("con permiso de obra"))
    if lic == "si":
        return tr("el permiso de obra era para otro plano: el de ahora no tiene permiso")
    if lic == "denegada":
        return tr("permiso de obra denegado")
    return tr("sin permiso de obra")


def motivo_licencia(p, pr):
    """Por qué no se puede pedir el permiso ahora, o cadena vacía."""
    if not pr.get("edificio") or not pr.get("plano") or casillas(pr["plano"]) == 0:
        return tr("Primero decide qué vas a construir y dibuja el plano.")
    if pr.get("licencia") == "pedida":
        return tr("Ya está pedido: lo resuelven el {f}.").format(f=p.fecha_txt(int(pr.get("licencia_dia", p.dia))))
    if licencia_valida(pr):
        return tr("Ya tienes el permiso de este plano.")
    if pr.get("deuda"):
        return tr("Debes {e} de multas de esta obra: págalas antes.").format(e=euros(pr["deuda"]))
    fis = errores_fisicos(pr["plano"])
    if fis:
        return tr("El plano no se puede levantar así: {e}.").format(e="; ".join(fis))
    return ""


def pedir_licencia(p, pid):
    pr = proyecto(p, pid)
    if pr is None:
        return False
    motivo = motivo_licencia(p, pr)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return False
    tasa = tasa_licencia(p, pr)
    if not p.pagar(tasa):
        return False
    dias = dias_licencia(p)
    pr["licencia"] = "pedida"
    pr["licencia_dia"] = int(p.dia) + dias
    pr["licencia_firma"] = "normal"
    pr["licencia_plano"] = clave_plano(pr)
    p.son("caja", cat="interfaz", vol=0.6)
    p.decir(AJ.frase("frases_licencia_pedida", euros=tasa, dias=dias), True)
    if dias == 0:
        _resolver_licencia(p, pid, pr)
    return True


def _resolver_licencia(p, pid, pr):
    par = parcela(pid) or {}
    nor = errores_normas(pr.get("plano") or plano_vacio(par), edificio(pr.get("edificio")), par)
    if pr.get("licencia_plano") != clave_plano(pr):
        nor = [tr("el plano que presentaste ya no es el de la obra")] + nor
    if nor and pr.get("licencia_firma") == "normal":
        pr["licencia"] = "denegada"
        _avisar(p, AJ.frase("frases_licencia_denegada", parcela=par.get("nombre", pid), motivo="; ".join(nor)), "error")
        return
    pr["licencia"] = "si"
    pr["precinto"] = False
    pr["plazo"] = pr["derribo"] = 0
    _avisar(p, AJ.frase("frases_licencia_concedida", parcela=par.get("nombre", pid)), "mision_ok")


def coste_soborno(p, pr):
    return int(round(tasa_licencia(p, pr) * (1 + AJ("soborno_licencia_pct") / 100.0)))


def sobornar_funcionario(p, pid, rng=random):
    """Tasa y sobre: el permiso al día siguiente, sin mirar las normas. Si te pillan, delito, prensa y nada de permiso."""
    pr = proyecto(p, pid)
    if pr is None:
        return False
    motivo = motivo_licencia(p, pr)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return False
    n = coste_soborno(p, pr)
    if not p.pagar(n):
        return False
    if rng.random() * 100 < AJ("soborno_riesgo"):
        pr["licencia"] = "denegada"
        p.app.son("error")
        p.decir(AJ.frase("frases_soborno_mal"), True)
        p.delito(AJ("soborno_puntos"), denuncia=True)
        p.cambiar_ciudadania(-AJ("alcalde_prestigio"))
        _prensa(p, AJ.frase("frases_prensa_soborno"))
        return False
    pr["licencia"] = "pedida"
    pr["licencia_dia"] = int(p.dia) + 1
    pr["licencia_firma"] = "soborno"
    pr["licencia_plano"] = clave_plano(pr)
    p.son("caja", cat="interfaz", vol=0.6)
    p.decir(AJ.frase("frases_soborno_ok"), True)
    return True


def firmar_alcalde(p, pid, rng=random):
    """Si eres alcalde o alcaldesa de esa localidad, el permiso lo firmas tú: al momento, gratis y sin mirar las normas.
    La prensa lo cuenta y baja cómo te ven; a veces, escándalo."""
    pr = proyecto(p, pid)
    par = parcela(pid) or {}
    if pr is None or not eres_alcalde(p, par.get("mapa")):
        return False
    motivo = motivo_licencia(p, pr)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return False
    pr["licencia"] = "si"
    pr["licencia_firma"] = "alcalde"
    pr["licencia_plano"] = clave_plano(pr)
    pr["precinto"] = False
    pr["plazo"] = pr["derribo"] = 0
    p.son("mision_ok", cat="interfaz")
    p.decir(quien_es(AJ.frase("frases_alcalde_firma", parcela=par.get("nombre", pid))), True)
    _prensa(p, AJ.frase("frases_prensa_alcalde", parcela=par.get("nombre", pid)))
    p.cambiar_ciudadania(-AJ("alcalde_prestigio") * (2 if rng.random() * 100 < AJ("alcalde_escandalo") else 1))
    return True


def coste_legalizar(p, pr):
    return int(round(tasa_licencia(p, pr) * (1 + AJ("licencia_recargo_pct") / 100.0)))


def motivo_legalizar(p, pr):
    if pr.get("deuda"):
        return tr("Debes {e} de multas de esta obra: págalas antes.").format(e=euros(pr["deuda"]))
    nor = errores_normas(pr.get("plano") or {"plantas": []}, edificio(pr.get("edificio")), parcela(pr["parcela"]))
    if nor:
        return tr("No se puede legalizar: {e}. Cambia el plano para que cumpla, o se queda como está.").format(e="; ".join(nor))
    fis = errores_fisicos(pr.get("plano") or {"plantas": []})
    if fis:
        return tr("No se puede legalizar: {e}.").format(e="; ".join(fis))
    return ""


def necesita_legalizar(pr):
    h = pr.get("hecho")
    return bool(pr.get("precinto") or pr.get("derribo") or (h and not h.get("legal") and not pr.get("obra")))


def legalizar(p, pid):
    """Pedir el permiso tarde, con recargo: se levanta el precinto y se acaba la orden de derribo."""
    pr = proyecto(p, pid)
    if pr is None:
        return False
    motivo = motivo_legalizar(p, pr)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return False
    n = coste_legalizar(p, pr)
    if not p.pagar(n):
        return False
    pr["licencia"] = "si"
    pr["licencia_firma"] = "normal"
    pr["licencia_plano"] = clave_plano(pr)
    pr["precinto"] = False
    pr["plazo"] = pr["derribo"] = 0
    h = pr.get("hecho")
    if h and not pr.get("obra"):
        h["legal"] = True
    p.son("mision_ok", cat="interfaz")
    p.decir(tr("Pagas {e} entre la tasa y el recargo: {n} queda en regla. Se levanta el precinto.").format(e=euros(n), n=nombre_obra(pr)), True)
    colocar(p, forzar=True)
    return True


def pagar_deuda(p, pid):
    pr = proyecto(p, pid)
    if pr is None or not pr.get("deuda"):
        return False
    if not p.pagar(int(pr["deuda"])):
        return False
    p.decir(tr("Pagas lo que debías de {n}: {e}.").format(n=nombre_obra(pr), e=euros(pr["deuda"])), True)
    pr["deuda"] = 0
    return True


def pedir_uso(p, pid):
    """El visto bueno final del ayuntamiento al edificio terminado: el permiso de uso. Pide la obra en regla y sin averías."""
    pr = proyecto(p, pid)
    h = (pr or {}).get("hecho")
    if not h or h.get("uso_ok"):
        return False
    if not h.get("legal"):
        p.app.son("error")
        p.decir(tr("Sin permiso de obra no hay permiso de uso: legalízalo antes."), True)
        return False
    if h.get("averias"):
        p.app.son("error")
        p.decir(tr("El inspector encuentra problemas por arreglar: {a}. Arréglalos y vuelve.").format(a=", ".join(a.get("nombre", "?") for a in h["averias"])), True)
        return False
    h["uso_ok"] = True
    p.son("mision_ok", cat="interfaz")
    p.decir(tr("El inspector recorre {n} y firma: tiene permiso de uso. Ya rinde lo que debe.").format(n=_nombre_edificio(pr)), True)
    colocar(p, forzar=True)
    return True


# ====================================================================== la obra
def motivo_obra(p, pr, con=None):
    if pr.get("obra"):
        return tr("Ya hay una obra en marcha.")
    if not pr.get("edificio") or not pr.get("plano"):
        return tr("Primero decide qué vas a construir y dibuja el plano.")
    if pr.get("deuda"):
        return tr("Debes {e} de multas de esta obra: págalas antes en la oficina de urbanismo.").format(e=euros(pr["deuda"]))
    if pr.get("derribo"):
        return tr("Hay orden de derribo: legaliza lo que hay o espera al derribo.")
    fis = errores_fisicos(pr["plano"])
    if fis:
        return tr("El plano no se puede levantar así: {e}.").format(e="; ".join(fis))
    if pr.get("hecho") and clave_plano(pr) == json.dumps([pr["hecho"].get("edificio"), pr["hecho"].get("plano")], sort_keys=True):
        return tr("El plano es el mismo que ya está construido: cámbialo para reformar o ampliar.")
    return ""


def empezar_obra(p, pid, cid, obreros=0, rng=random):
    pr = proyecto(p, pid)
    con = constructora(cid)
    if pr is None or con is None:
        return False
    motivo = motivo_obra(p, pr, con)
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return False
    empresa = con.get("tipo") == "empresa"
    coste = presupuesto(p, pr, con) if empresa else 0
    if coste and not p.pagar(coste):
        return False
    o = {"constructora": cid, "inicio": int(p.dia), "avance": 0.0, "total": trabajo_total(pr), "material": {}, "robado": 0, "fases_hechas": [],
         "obreros": 0 if empresa else max(0, min(AJ.entero("obreros_max"), int(obreros))), "vigilante": False, "falta_aviso": -1, "pagado": coste,
         "cal_suma": 0.0, "cal_peso": 0.0, "reforma": bool(pr.get("hecho"))}
    if empresa:
        o["dias"] = dias_empresa(p, pr, con)
        o["calidad"] = rng.uniform(_num(con.get("calidad_min"), 50), _num(con.get("calidad_max"), 80))
    pr["obra"] = o
    par = parcela(pid) or {}
    p.son("hormigonera", cat="interfaz", vol=0.6)
    p.decir(AJ.frase("frases_obra_empieza", parcela=par.get("nombre", pid)) + " " + (
        tr("{c} la termina en unos {d} días, por {e}.").format(c=con.get("nombre", ""), d=o["dias"], e=euros(coste)) if empresa else
        tr("La levantas tú{o}: trae los materiales de la fase de ahora, {f}.").format(
            o=tr(", con {n} obreros a jornal").format(n=o["obreros"]) if o["obreros"] else "", f=materiales_txt(falta_fase(pr)))), True)
    colocar(p, forzar=True)
    return True


def avance_pct(pr):
    o = pr.get("obra") or {}
    return int(100 * float(o.get("avance", 0)) / max(1e-9, float(o.get("total", 1))))


def obra_txt(p, pr):
    """Cómo va la obra, para decirla."""
    o = pr.get("obra")
    if not o:
        return ""
    con = constructora(o.get("constructora")) or {}
    fase = FASES[fase_actual(pr)]
    partes = [tr("Obra de {un}: {pct} por ciento, en {fase}.").format(un=(edificio(pr.get("edificio")) or {}).get("un", ""), pct=avance_pct(pr), fase=fase.get("nombre", ""))]
    if con.get("tipo") == "empresa":
        quedan = max(0, int(o.get("dias", 1)) - (int(p.dia) - int(o.get("inicio", p.dia))))
        partes.append(tr("La hace {c}: faltan unos {d} días.").format(c=con.get("nombre", ""), d=quedan))
    else:
        partes.append(tr("La levantas tú, con {n} obreros a jornal.").format(n=o.get("obreros", 0)) if o.get("obreros") else tr("La levantas tú, sin obreros."))
        falta = falta_fase(pr)
        partes.append(tr("Para esta fase falta: {m}.").format(m=materiales_txt(falta)) if falta else tr("Hay material para esta fase."))
        if o.get("vigilante"):
            partes.append(tr("Un vigilante la guarda de noche."))
    if pr.get("precinto"):
        partes.append(tr("Está precintada por el ayuntamiento: no se puede trabajar. Plazo para legalizarla: el {f}.").format(f=p.fecha_txt(int(pr.get("plazo") or p.dia))))
    if pr.get("derribo"):
        partes.append(tr("Hay orden de derribo para el {f}.").format(f=p.fecha_txt(int(pr["derribo"]))))
    return " ".join(partes)


def _consumir_fase(p, pr, k):
    """Gasta los materiales de la fase k del montón de la obra. False si faltan (y la obra se para)."""
    o = pr["obra"]
    if k in o["fases_hechas"]:
        return True
    if not es_propia(pr):
        o["fases_hechas"].append(k)
        return True
    falta = falta_fase(pr, k)
    if falta:
        if o.get("falta_aviso") != p.dia:
            o["falta_aviso"] = p.dia
            _avisar(p, AJ.frase("frases_falta_material", parcela=(parcela(pr["parcela"]) or {}).get("nombre", ""), fase=FASES[k].get("nombre", ""),
                                falta=materiales_txt(falta)), "error")
        return False
    for m, n in materiales_fase(pr, k).items():
        o["material"][m] = int(o["material"].get(m, 0)) - n
    o["fases_hechas"].append(k)
    if k > 0:
        _avisar(p, AJ.frase("frases_fase", parcela=(parcela(pr["parcela"]) or {}).get("nombre", ""), fase=FASES[k].get("nombre", "")))
    return True


def avanzar(p, pid, unidades, calidad):
    """La obra avanza tantas unidades de trabajo, con esa calidad. Devuelve las unidades que de verdad ha avanzado."""
    pr = proyecto(p, pid)
    o = (pr or {}).get("obra")
    if not o or pr.get("precinto") or unidades <= 0:
        return 0.0
    hecho = 0.0
    tramos = _fases_tramos()
    while unidades > 1e-9 and o["avance"] < o["total"] - 1e-9:
        k = fase_actual(pr)
        if not _consumir_fase(p, pr, k):
            break
        fin = tramos[k][1] * o["total"]
        paso = min(unidades, max(1e-6, fin - o["avance"]))
        o["avance"] += paso
        unidades -= paso
        hecho += paso
    if hecho:
        o["cal_suma"] = float(o.get("cal_suma", 0)) + hecho * calidad
        o["cal_peso"] = float(o.get("cal_peso", 0)) + hecho
    if o["avance"] >= o["total"] - 1e-9:
        terminar(p, pid)
    return hecho


def terminar(p, pid):
    """Se acaba la obra: el edificio pasa a ser tuyo y a estar en el mapa, con su calidad y su permiso."""
    pr = proyecto(p, pid)
    o = (pr or {}).get("obra")
    if not o:
        return
    cal = float(o["calidad"]) if "calidad" in o else (float(o.get("cal_suma", 0)) / float(o["cal_peso"]) if o.get("cal_peso") else 60.0)
    viejo = pr.get("hecho") or {}
    if viejo and o.get("reforma"):                               # en una reforma, lo que no se toca conserva su calidad
        cal = (cal + float(viejo.get("calidad", cal))) / 2.0
    legal = licencia_valida(pr)
    pr["hecho"] = {"edificio": pr["edificio"], "plano": json.loads(json.dumps(pr["plano"])), "nombre": viejo.get("nombre", ""), "calidad": round(cal, 1),
                   "legal": legal, "uso_ok": legal, "averias": [], "seguro": bool(viejo.get("seguro")), "rentas": 0, "rentas_n": 0, "rentas_dia": int(p.dia),
                   "dia_fin": int(p.dia)}
    pr["obra"] = None
    pr["precinto"] = False
    pr["plazo"] = 0
    lid = lid_de(pid)
    if lid not in p.j.propiedades:
        p.j.propiedades.append(lid)
    colocar(p, forzar=True)
    nombre = _nombre_edificio(pr)
    par = parcela(pid) or {}
    p.son("mision_ok", cat="interfaz")
    p.decir(AJ.frase("frases_obra_terminada", edificio=nombre, parcela=par.get("nombre", pid)) + ("" if legal else " " + tr(
        "Sin permiso de obra, el edificio no tiene permiso de uso: rinde menos, vale menos y el inspector puede venir.")), True)
    _prensa(p, AJ.frase("frases_prensa_obra", edificio=nombre, parcela=par.get("nombre", pid)))


def contratar_obreros(p, pid, n):
    pr = proyecto(p, pid)
    o = (pr or {}).get("obra")
    if not o or not es_propia(pr):
        return False
    o["obreros"] = max(0, min(AJ.entero("obreros_max"), int(o.get("obreros", 0)) + int(n)))
    return True


def poner_vigilante(p, pid):
    pr = proyecto(p, pid)
    o = (pr or {}).get("obra")
    if not o or not es_propia(pr):
        return False
    o["vigilante"] = not o.get("vigilante")
    return True


def jornada(p, pid, ratio, rng=random):
    """Una jornada tuya en tu obra, tras el juego al compás (ratio de 0 a 1): avanza, sube tu mano y pasan las horas."""
    pr = proyecto(p, pid)
    o = (pr or {}).get("obra")
    st = estado(p)
    if not o:
        return 0
    hab = float(st.get("habilidad", 0))
    unidades = AJ("jornada_tu") * (0.6 + 0.8 * ratio) * (0.75 + hab / 200.0) / f_tiempo(p)
    calidad = max(20.0, min(95.0, 30 + hab * 0.5 + ratio * 30))
    antes = avance_pct(pr)
    st["jornada_dia"] = int(p.dia)
    p.pasar_horas(AJ("jornada_horas"))
    hecho = avanzar(p, pid, unidades, calidad)
    sube = AJ("habilidad_jornada") * (0.5 + ratio)
    viejo = int(hab)
    st["habilidad"] = min(100.0, hab + sube)
    p.servicio_hecho("albanil", quien_es(tr("albañil")))
    if int(st["habilidad"]) // 10 > viejo // 10:
        p.decir(tr("Tu mano en la obra sube: {n} de 100.").format(n=int(st["habilidad"])))
    ahora = 100 if not pr.get("obra") else avance_pct(pr)
    if hecho:
        p.decir(AJ.frase("frases_jornada", tarea=rng.choice(AJ.lista("tareas_jornada")) if AJ.lista("tareas_jornada") else "", avance=max(1, ahora - antes),
                         hora=p.hora_txt()), True)
    return hecho


def motivo_jornada(p, pr):
    o = (pr or {}).get("obra")
    if not o:
        return tr("No hay obra en marcha.")
    if not es_propia(pr):
        return tr("La obra la hace una constructora: no te dejan meter mano.")
    if pr.get("precinto"):
        return tr("La obra está precintada: trabajar ahora sería otra infracción. Legalízala antes.")
    if estado(p).get("jornada_dia") == p.dia:
        return tr("Hoy ya has echado una jornada en tu obra. Vuelve mañana.")
    if p.j.estrellas:
        return tr("Con la policía buscándote, mejor no quedarse quiet[o|a] en una obra.")
    falta = falta_fase(pr)
    if falta:
        return tr("No hay material para la fase de ahora: falta {m}. Cómpralo en un almacén de materiales.").format(m=materiales_txt(falta))
    return ""


def jornada_peon(p, ratio):
    """Una jornada de peón en la obra de otro: cobras, sube tu mano y cuenta para el oficio."""
    st = estado(p)
    st["peon_dia"] = int(p.dia)
    p.pasar_horas(AJ("peon_horas"))
    n = int(round(AJ("peon_paga") * (0.8 + 0.4 * ratio) * p.mult_trabajo("albanil")))
    p.dar_dinero(n)
    st["habilidad"] = min(100.0, float(st.get("habilidad", 0)) + AJ("habilidad_jornada") * 0.5 * (0.5 + ratio))
    p.servicio_hecho("albanil", quien_es(tr("albañil")))
    p.decir(AJ.frase("frases_peon", euros=n, hora=p.hora_txt()), True)
    return n


def noche(p):
    """La noche de hoy: la del día en que empezó (de madrugada, la de ayer)."""
    return int(p.dia) if (p.reloj // 60) % 24 >= 12 else int(p.dia) - 1


def es_de_noche(p):
    h = (p.reloj // 60) % 24
    a, b = AJ("noche_desde"), AJ("noche_hasta")
    return h >= a or h < b if a > b else a <= h < b


# ====================================================================== los materiales y la carga
def vehiculo_carga(p):
    """(vehículo, capacidad): en el que vas o el tuyo aparcado al lado, si es de carga. (None, 0) si no hay."""
    v = p.j.veh or p.tu_vehiculo(60)
    if v is None:
        return None, 0
    c = next((int(_num(x.get("carga"), 0)) for x in CARGA if x.get("id") == v.modelo.get("id")), 0)
    return (v, c) if c > 0 else (v, 0)


def carga_total(p):
    return sum(int(n) for n in estado(p)["carga"].values())


def carga_txt(p):
    c = estado(p)["carga"]
    return materiales_txt({m: n for m, n in c.items() if n > 0}) if c else tr("nada")


def comprar_material(p, pid, pedido, entrega):
    """Compra en el almacén: entrega «camion» (llega mañana a la obra, con portes) o «cargar» (a tu vehículo de carga)."""
    pr = proyecto(p, pid) if pid else None
    pedido = {m: int(n) for m, n in pedido.items() if int(n) > 0 and material(m)}
    if not pedido:
        return False
    total = coste_materiales(p, pedido)
    unidades = sum(pedido.values())
    if entrega == "cargar":
        v, cap = vehiculo_carga(p)
        if v is None or cap <= 0:
            p.app.son("error")
            p.decir(tr("Hace falta un vehículo de carga aquí al lado: una furgoneta, una pick-up o un camión."), True)
            return False
        parte = parte_que_cabe(falta_fase(pr) if pr and pr.get("obra") else {}, pedido, cap - carga_total(p))
        if not parte:
            p.app.son("error")
            p.decir(tr("En {v} caben {c} unidades y ya llevas {n}.").format(v=v.nombre, c=cap, n=carga_total(p)), True)
            return False
        resto = {m: n - parte.get(m, 0) for m, n in pedido.items() if n > parte.get(m, 0)}      # más de lo que cabe: en otro viaje (1.8.9, foro)
        pedido = parte
        if not p.pagar(coste_materiales(p, pedido)):
            return False
        c = estado(p)["carga"]
        for m, n in pedido.items():
            c[m] = int(c.get(m, 0)) + n
        p.son("camion_descarga", cat="interfaz", vol=0.6)
        p.decir(tr("Cargas {m} en {v}. Lleva la carga a tu obra y descárgala allí.").format(m=materiales_txt(pedido), v=v.nombre)
                + (" " + tr("No cabía todo: para otro viaje quedan {m}.").format(m=materiales_txt(resto)) if resto else ""), True)
        return True
    if pr is None or not pr.get("obra"):
        return False
    portes = int(round((AJ("portes_base") + AJ("portes_unidad") * unidades) * f_precios(p)))
    if not p.pagar(total + portes):
        return False
    dia = int(p.dia) + AJ.entero("entrega_dias")
    estado(p)["pedidos"].append({"parcela": pid, "mat": pedido, "dia": dia})
    p.son("caja", cat="interfaz", vol=0.6)
    p.decir(tr("Pagas {e} con los portes. El camión lleva {m} a {par} el {f}.").format(e=euros(total + portes), m=materiales_txt(pedido),
                                                                                      par=(parcela(pid) or {}).get("nombre", pid), f=p.fecha_txt(dia)), True)
    if dia <= p.dia:
        _entregas(p)
    return True


def descargar(p, pid, texto=""):
    """Descargas en tu obra lo que llevas en el vehículo. `texto`: lo que se dice, si no es lo de siempre (descarga_obra.py)."""
    pr = proyecto(p, pid)
    o = (pr or {}).get("obra")
    st = estado(p)
    if not o or not st["carga"] or carga_total(p) <= 0:
        return False
    v, cap = vehiculo_carga(p)
    if v is None:
        p.app.son("error")
        p.decir(tr("Trae aquí el vehículo con la carga."), True)
        return False
    for m, n in st["carga"].items():
        o["material"][m] = int(o["material"].get(m, 0)) + int(n)
    o["robado"] = int(o.get("robado", 0)) + int(st.get("robado_carga", 0))
    txt = carga_txt(p)
    st["carga"] = {}
    st["robado_carga"] = 0
    p.son("camion_descarga", cat="interfaz", vol=0.7)
    p.decir(texto or tr("Descargas en la obra: {m}.").format(m=txt), True)
    return True


def robar_material(p, rng=random):
    """De noche, en la obra de otro: cargas material en tu vehículo. Puede verte el vigilante."""
    st = estado(p)
    v, cap = vehiculo_carga(p)
    if v is None or cap <= 0:
        p.app.son("error")
        p.decir(tr("Sin un vehículo de carga al lado no te llevas nada que valga la pena."), True)
        return False
    st["robo_dia"] = noche(p)
    if rng.random() * 100 < AJ("robo_material_riesgo"):
        p.app.son("error")
        p.decir(AJ.frase("frases_robar_pillado"), True)
        p.delito(AJ("robo_material_puntos"), denuncia=True)
        return False
    hueco = max(0, min(cap - carga_total(p), AJ.entero("robo_material_max")))
    if hueco <= 0:
        p.decir(tr("No cabe nada más en {v}.").format(v=v.nombre), True)
        return False
    m = rng.choice(MATERIALES)
    n = rng.randint(max(1, hueco // 2), hueco)
    st["carga"][m["id"]] = int(st["carga"].get(m["id"], 0)) + n
    st["robado_carga"] = int(st.get("robado_carga", 0)) + n
    p.son("camion_descarga", cat="interfaz", vol=0.5)
    p.decir(AJ.frase("frases_robar_material", n=n, material=m.get("nombre", m["id"])), True)
    return True


# ====================================================================== el mantenimiento
def arreglar(p, pid, k):
    pr = proyecto(p, pid)
    h = (pr or {}).get("hecho")
    if not h or not 0 <= k < len(h.get("averias", [])):
        return False
    a = h["averias"][k]
    if not p.pagar(int(a.get("coste", 0))):
        return False
    h["averias"].pop(k)
    p.son("martillo", cat="interfaz", vol=0.6)
    p.decir(AJ.frase("frases_arreglo", averia=a.get("nombre", ""), edificio=_nombre_edificio(pr)), True)
    colocar(p, forzar=True)
    return True


def cuota_seguro(p, pr):
    return max(1, int(round(valor(p, pr) * AJ("seguro_milesimas") / 1000.0 / 7.0)))


def alternar_seguro(p, pid):
    pr = proyecto(p, pid)
    h = (pr or {}).get("hecho")
    if not h:
        return False
    h["seguro"] = not h.get("seguro")
    return True


def esconderse(p, l):
    """En el cuarto secreto: con búsqueda de hasta el tope de los datos, pasan unas horas y dejan de buscarte."""
    p.pasar_horas(AJ("escondite_horas"))
    p._fin_persecucion()
    p.son("pasan_horas", cat="interfaz")
    p.decir(AJ.frase("frases_escondite", hora=p.hora_txt()), True)


def puede_esconderse(p, l):
    pr = proyecto(p, pid_de(getattr(l, "id", "")) or "")
    return bool(pr and con_secreto(pr) and 0 < p.j.estrellas <= AJ.entero("escondite_estrellas"))


# ====================================================================== cada medianoche
def _entregas(p):
    st = estado(p)
    quedan = []
    for ped in st["pedidos"]:
        if int(ped.get("dia", 0)) > p.dia:
            quedan.append(ped)
            continue
        pr = proyecto(p, ped.get("parcela"))
        o = (pr or {}).get("obra")
        if not o:
            continue
        for m, n in (ped.get("mat") or {}).items():
            o["material"][m] = int(o["material"].get(m, 0)) + int(n)
        _avisar(p, tr("Llega el camión del almacén a {par} y descarga {m}.").format(par=(parcela(ped["parcela"]) or {}).get("nombre", ""), m=materiales_txt(ped.get("mat") or {})),
                "camion_descarga")
    st["pedidos"][:] = quedan


def _inspeccion(p, pid, pr, rng):
    """El inspector municipal: sin permiso, multa y precinto; con el plazo vencido, orden de derribo; y el material robado."""
    par = parcela(pid) or {}
    nombre = par.get("nombre", pid)
    if pr.get("derribo"):
        return
    o = pr.get("obra")
    legal = licencia_valida(pr) if o else (pr.get("hecho") or {}).get("legal", True)
    f = f_inspecciones(p)
    if f <= 0:
        return
    if pr.get("precinto"):
        if int(pr.get("plazo", 0)) and p.dia >= int(pr["plazo"]):
            pr["derribo"] = int(p.dia) + AJ.entero("plazo_derribo")
            _avisar(p, AJ.frase("frases_orden_derribo", parcela=nombre, dias=AJ.entero("plazo_derribo")), "inspeccion")
        return
    if legal:
        prob = AJ("inspeccion_con_licencia_pct") if o else 0
    else:
        prob = AJ("inspeccion_pct") if o else AJ("inspeccion_terminada_pct")
    if rng.random() * 100 >= prob * f:
        return
    multa = 0
    textos = []
    if o and int(o.get("robado", 0)) > 0:
        multa += int(round(AJ("multa_robado") * f_precios(p)))
        o["robado"] = 0
        textos.append(AJ.frase("frases_inspector_robado", parcela=nombre, euros=int(round(AJ("multa_robado") * f_precios(p)))))
    if not legal:
        m = int(round(presupuesto(p, pr) * AJ("multa_pct") / 100.0)) if o else int(round(valor(p, pr) * AJ("multa_pct") / 100.0))
        multa += m
        pr["precinto"] = True
        pr["plazo"] = int(p.dia) + AJ.entero("plazo_legalizar")
        pr["multas"] = int(pr.get("multas", 0)) + 1
        pr["ultima_multa"] = m
        textos.insert(0, AJ.frase("frases_inspector", parcela=nombre, euros=m, dias=AJ.entero("plazo_legalizar")))
    if not textos:
        _avisar(p, AJ.frase("frases_inspector_limpio", parcela=nombre))
        return
    if multa:
        _cobrar_o_deuda(p, pr, multa)
    _avisar(p, " ".join(textos), "inspeccion")
    colocar(p, forzar=True)


def coste_soborno_inspector(p, pr):
    return max(100, int(round(int(pr.get("ultima_multa") or presupuesto(p, pr) * AJ("multa_pct") / 100.0) * AJ("soborno_inspector_pct") / 100.0)))


def sobornar_inspector(p, pid, rng=random):
    """Untar al inspector: se levanta el precinto y se acaba el expediente (pero sigue sin permiso). Si sale mal, la multa se dobla."""
    pr = proyecto(p, pid)
    if pr is None or not (pr.get("precinto") or pr.get("derribo")):
        return False
    n = coste_soborno_inspector(p, pr)
    if not p.pagar(n):
        return False
    nombre = (parcela(pid) or {}).get("nombre", pid)
    if rng.random() * 100 < AJ("soborno_inspector_riesgo"):
        p.app.son("error")
        p.decir(AJ.frase("frases_soborno_inspector_mal"), True)
        _cobrar_o_deuda(p, pr, int(pr.get("ultima_multa") or 0))
        p.delito(AJ("soborno_puntos"), denuncia=True)
        _prensa(p, AJ.frase("frases_prensa_soborno"))
        return False
    pr["precinto"] = False
    pr["plazo"] = pr["derribo"] = 0
    p.son("caja", cat="interfaz", vol=0.6)
    p.decir(AJ.frase("frases_soborno_inspector_ok", parcela=nombre), True)
    colocar(p, forzar=True)
    return True


def _derribo(p, pid, pr):
    par = parcela(pid) or {}
    coste = int(round(valor(p, pr) * AJ("derribo_pct") / 100.0)) if pr.get("hecho") and not pr.get("obra") else int(round(presupuesto(p, pr) * AJ("derribo_pct") / 100.0))
    o = pr.get("obra")
    if o and pr.get("hecho"):                                    # una reforma ilegal: se tira lo nuevo, el edificio de antes queda
        pr["obra"] = None
        pr["edificio"] = pr["hecho"]["edificio"]
        pr["plano"] = json.loads(json.dumps(pr["hecho"]["plano"]))
    else:
        pr["obra"] = None
        pr["hecho"] = None
        lid = lid_de(pid)
        if lid in p.j.propiedades:
            p.j.propiedades.remove(lid)
    pr["precinto"] = False
    pr["plazo"] = pr["derribo"] = 0
    _cobrar_o_deuda(p, pr, coste)
    _avisar(p, AJ.frase("frases_derribo", parcela=par.get("nombre", pid), euros=coste), "error")
    _prensa(p, AJ.frase("frases_prensa_derribo", parcela=par.get("nombre", pid)))
    colocar(p, forzar=True)


def _dia_obra(p, pid, pr, rng):
    o = pr.get("obra")
    if not o:
        return
    par = parcela(pid) or {}
    con = constructora(o.get("constructora")) or {}
    if con.get("tipo") == "empresa":
        if not pr.get("precinto"):
            avanzar(p, pid, float(o["total"]) / max(1, int(o.get("dias", 1))), float(o.get("calidad", 60)))
        return
    if o.get("vigilante"):
        if not _cobrar(p, AJ("vigilante_jornal")):
            o["vigilante"] = False
    elif any(int(n) > 0 for n in o["material"].values()) and rng.random() * 100 < AJ("robo_obra_pct") * f_problemas(p):
        robado = {}
        for m, n in o["material"].items():
            q = int(int(n) * AJ("robo_obra_parte") / 100.0)
            if q > 0:
                robado[m] = q
                o["material"][m] = int(n) - q
        if robado:
            _avisar(p, AJ.frase("frases_robo_obra", parcela=par.get("nombre", pid), que=materiales_txt(robado)), "error")
    n = int(o.get("obreros", 0))
    if n and not pr.get("precinto"):
        jornal = int(round(AJ("obrero_jornal") * n * f_precios(p)))
        if _cobrar(p, jornal):
            cal = AJ("obrero_calidad") + rng.uniform(-10, 10)
            avanzar(p, pid, n / f_tiempo(p), cal)
        else:
            o["obreros"] = 0
            _avisar(p, AJ.frase("frases_obreros_sin_paga", parcela=par.get("nombre", pid)), "error")


def _dia_edificio(p, pid, pr, rng):
    h = pr.get("hecho")
    if not h or pr.get("obra"):
        return
    nombre = _nombre_edificio(pr)
    val = valor(p, pr)
    fp = f_problemas(p)
    if h.get("seguro"):
        if not _cobrar(p, cuota_seguro(p, pr)):
            h["seguro"] = False
            _avisar(p, tr("No llega para el seguro de {e}: te dan de baja.").format(e=nombre), "error")
    cal = float(h.get("calidad", 60))
    if len(h["averias"]) < AJ.entero("averias_max") and AVERIAS and rng.random() < AJ("defecto_pct") / 100.0 * (1 - cal / 100.0) / 7.0 * fp:
        a = rng.choice(AVERIAS)
        coste = max(20, int(round(val * _num(a.get("coste_pct"), 2) / 100.0)))
        h["averias"].append({"id": a.get("id"), "nombre": a.get("nombre", ""), "coste": coste, "incendio": bool(a.get("incendio"))})
        _avisar(p, AJ.frase("frases_averia", edificio=nombre, averia=a.get("nombre", ""), euros=coste), "error")
        colocar(p, forzar=True)
    prob = AJ("incendio_pct") + (AJ("incendio_chapuza") if any(a.get("incendio") for a in h["averias"]) else 0)
    if rng.random() * 100 < prob * fp:
        dano = int(round(val * AJ("incendio_dano") / 100.0))
        _avisar(p, AJ.frase("frases_incendio", edificio=nombre, euros=dano), "error")
        if h.get("seguro"):
            fr = int(round(AJ("seguro_franquicia") * f_precios(p)))
            _cobrar_o_deuda(p, pr, fr)
            p.decir(AJ.frase("frases_seguro_paga", edificio=nombre, euros=fr))
        elif len(h["averias"]) < AJ.entero("averias_max") + 2:
            h["averias"].append({"id": "incendio", "nombre": tr("los daños del incendio"), "coste": dano})
        h["averias"] = [a for a in h["averias"] if not a.get("incendio")]       # lo que ardió ya no da chispas
        colocar(p, forzar=True)
    ps = pisos(pr)
    if ps:
        suma, n = 0, 0
        for piso in ps:
            if rng.random() * 100 < AJ("piso_vacio_pct") * fp:
                continue
            if rng.random() * 100 < AJ("piso_impago_pct") * fp:
                continue
            renta = AJ("renta_piso_casilla") * len(piso["celdas"]) * f_precios(p)
            renta *= 1.0 if h.get("uso_ok") else AJ("sin_certificado_ingresos_pct") / 100.0
            renta *= max(0.0, 1 - AJ("averia_ingresos_pct") * len(h["averias"]) / 100.0)
            suma += renta
            n += 1
        h["rentas"] = float(h.get("rentas", 0)) + suma
        h["rentas_n"] = max(int(h.get("rentas_n", 0)), n)
        if p.dia - int(h.get("rentas_dia", p.dia)) >= 7:
            total = int(round(h["rentas"]))
            h["rentas"], h["rentas_dia"] = 0, int(p.dia)
            if total > 0:
                p.dar_dinero(total)
                p.decir(AJ.frase("frases_pisos", edificio=nombre, euros=total, n=tr("{n} pisos alquilados").format(n=h["rentas_n"])))
            if h["rentas_n"] < len(ps):
                p.decir(AJ.frase("frases_piso_impago", edificio=nombre))
            h["rentas_n"] = 0


def _dia_parcela(p, pid, pr):
    if pr.get("modo") != "alquiler" or p.dia < int(pr.get("renta_dia", 0)):
        return False
    par = parcela(pid) or {}
    pr["renta_dia"] = int(p.dia) + 7
    if _cobrar(p, int(pr.get("renta", 0))):
        pr["impagos"] = 0
        p.decir(AJ.frase("frases_parcela_renta", parcela=par.get("nombre", pid), euros=int(pr.get("renta", 0))))
        return False
    pr["impagos"] = int(pr.get("impagos", 0)) + 1
    _avisar(p, AJ.frase("frases_parcela_impago", parcela=par.get("nombre", pid), euros=int(pr.get("renta", 0)), n=pr["impagos"]), "error")
    if pr["impagos"] >= AJ.entero("alquiler_parcela_impagos"):
        _quitar(p, pid)
        _avisar(p, AJ.frase("frases_parcela_perdida", parcela=par.get("nombre", pid)), "error")
        return True
    return False


def dia(p, rng=random):
    """Cada medianoche (partida._cobrar_negocios): entregas, permisos, alquileres, la obra, el inspector y el mantenimiento."""
    if not activo(p):
        return
    st = estado(p)
    _entregas(p)
    for pid in list(st["proyectos"]):
        pr = st["proyectos"].get(pid)
        if not isinstance(pr, dict):
            continue
        if _dia_parcela(p, pid, pr):
            continue
        if pr.get("licencia") == "pedida" and p.dia >= int(pr.get("licencia_dia", 0)):
            _resolver_licencia(p, pid, pr)
        if pr.get("derribo") and p.dia >= int(pr["derribo"]):
            _derribo(p, pid, pr)
            continue
        _dia_obra(p, pid, pr, rng)
        pr = st["proyectos"].get(pid)
        if pr is None:
            continue
        if pr.get("obra") or (pr.get("hecho") and not pr["hecho"].get("legal")):
            _inspeccion(p, pid, pr, rng)
        _dia_edificio(p, pid, pr, rng)
    colocar(p)


# ====================================================================== por dentro
def habitaciones_casa(p, l, actuales):
    """Las habitaciones de una casa construida por ti (sistemas.Interior): las de su plano, planta a planta."""
    if not es_edificio(l):
        return actuales
    pr = proyecto(p, l.d.get("constructor"))
    h = (pr or {}).get("hecho")
    if not h:
        return actuales
    plano = h.get("plano") or {"plantas": []}
    varias = plantas_con_algo(plano) > 1
    entrada_desc = tr("La puerta de la calle. Por aquí se sale.")
    if h.get("averias"):
        entrada_desc += " " + tr("Se nota: {a}.").format(a=", ".join(a.get("nombre", "") for a in h["averias"]))
    res = [(tr("la entrada"), entrada_desc, "salir")]
    for x in habitaciones(plano):
        e = x["est"]
        nombre = str(e.get("nombre", "?")) + (", " + planta_txt(x["z"]) if varias else "")
        desc = str(e.get("desc", ""))
        n = len(x["celdas"])
        desc += " " + tr("Unos {m} metros cuadrados.").format(m=int(n * AJ("metros_casilla")))
        if x["ventanas"]:
            desc += " " + (tr("Tiene una ventana.") if x["ventanas"] == 1 else tr("Tiene {n} ventanas.").format(n=x["ventanas"]))
        que = e.get("accion") or "mirar"
        if e.get("id") == "piso" and AJ.lista("inquilinos_pisos"):      # cada piso, su inquilino: siempre el mismo en esa partida
            rng = random.Random(f"{getattr(p.j, 'semilla', 0)}-{l.id}-{x['z']}-{x['celdas'][0]}")
            desc += " " + tr("Vive {q}.").format(q=rng.choice(AJ.lista("inquilinos_pisos")))
        if que == "garaje":
            desc += " " + tr("Caben {n} vehículos en todo el garaje.").format(n=int(l.get("garaje", 0)))
        res.append((nombre, desc.strip(), que))
    return res


def salas_de(lugar):
    """Las salas de un negocio construido por ti (sistemas.Local): la puerta y sus estancias, con lo que hace Intro en cada una."""
    if not es_edificio(lugar) or getattr(lugar, "tipo", "") != "negocio":
        return None
    plano = lugar.d.get("_plano")
    if plano is None:
        return None
    varias = plantas_con_algo(plano) > 1
    res = [(tr("la puerta"), tr("Por aquí se sale."), "salir")]
    for x in habitaciones(plano):
        e = x["est"]
        nombre = str(e.get("nombre", "?")) + (", " + planta_txt(x["z"]) if varias else "")
        res.append((nombre, (str(e.get("desc", "")) + " " + tr("Unos {m} metros cuadrados.").format(m=int(len(x["celdas"]) * AJ("metros_casilla")))).strip(),
                    e.get("accion_local") or "mirar"))
    return res


def usar_estancia(p, interior, que):
    """Lo que hace Intro en una estancia de una casa tuya construida que no sea de las de siempre."""
    app = p.app
    nombre, desc, _ = interior.habitaciones[interior.i]
    if que == "secreto":
        if puede_esconderse(p, interior.l):
            app.cerrar(interior)
            esconderse(p, interior.l)
            return
        app.son("puerta_entrar", vol=0.5)
        app.decir(tr("Corres el armario y bajas. {d} Aquí, con la policía buscándote, te escondes aunque te busquen mucho.").format(d=desc), True)
    elif que == "jardin":
        p.pasar_horas(0.5)
        p.cambiar_animo(3)
        app.son("pasan_horas")
        app.decir(tr("Te sientas un rato en el jardín. Se oyen pájaros. Son las {h}.").format(h=p.hora_txt()), True)
    elif que == "piscina":
        p.pasar_horas(0.5)
        p.cambiar_animo(5)
        p.ha_duchado()
        app.son("salpicadura", vol=0.6)
        app.decir(tr("Te das un baño en tu piscina. Sales como nuev[o|a]. Son las {h}.").format(h=p.hora_txt()), True)
    elif que == "escalera":
        for n in range(4):
            app.son(("paso_acera0", "paso_acera1")[n % 2], vol=0.5).eco = True
        app.decir(tr("Subes y bajas la escalera. Con las flechas sigues a la siguiente estancia."), True)
    elif que == "establo":
        app.son("murmullo", vol=0.4)
        app.decir(tr("Los animales resoplan y se mueven en la paja. {d}").format(d=desc), True)
    elif que == "oficina":
        pr = proyecto(p, interior.l.d.get("constructor"))
        app.decir(estado_edificio_txt(p, pr) if pr else desc, True)
    else:
        app.decir(f"{nombre[:1].upper()}{nombre[1:]}. {desc}", True)


def estado_edificio_txt(p, pr):
    h = (pr or {}).get("hecho")
    if not h:
        return ""
    partes = [tr("{n}: vale unos {v} y su calidad es de {c} sobre 100.").format(n=_nombre_edificio(pr), v=euros(valor(p, pr)), c=int(h.get("calidad", 0)))]
    partes.append(tr("Tiene permiso de obra y permiso de uso.") if h.get("legal") and h.get("uso_ok") else
                  tr("Tiene permiso de obra, pero no permiso de uso: pídelo en la oficina de urbanismo.") if h.get("legal") else
                  tr("Se hizo sin permiso: no tiene permiso de uso, rinde menos y el inspector puede venir."))
    if h.get("averias"):
        partes.append(tr("Por arreglar: {a}.").format(a=", ".join(tr("{n}, {e}").format(n=a.get("nombre", ""), e=euros(a.get("coste", 0))) for a in h["averias"])))
    partes.append(tr("Asegurado: {c} al día.").format(c=euros(cuota_seguro(p, pr))) if h.get("seguro") else tr("Sin seguro."))
    ps = pisos(pr)
    if ps:
        partes.append(tr("{n} pisos de alquiler; esta semana llevan {e}.").format(n=len(ps), e=euros(h.get("rentas", 0))))
    ed = edificio(h.get("edificio")) or {}
    if ed.get("tipo_lugar") == "negocio":
        partes.append(tr("De base da {e} al día.").format(e=euros(ingresos(p, pr))))
    if ed.get("banda"):
        partes.append(tr("Hace sitio a {n} más de tu banda.").format(n=int(casillas(h.get("plano") or {"plantas": []}) * AJ("plazas_banda_casilla"))))
    if pr.get("obra"):
        partes.append(obra_txt(p, pr))
    if pr.get("deuda"):
        partes.append(tr("Debes al ayuntamiento {e}.").format(e=euros(pr["deuda"])))
    return " ".join(partes)


def estado_txt(p, pr):
    """Una línea de cómo está lo de esa parcela."""
    par = parcela(pr["parcela"]) or {}
    if pr.get("hecho"):
        return estado_edificio_txt(p, pr)
    partes = [_cap(par.get("nombre", "")) + ("" if pr.get("modo") != "alquiler" else " " + tr("(alquilada, {e} a la semana)").format(e=euros(pr.get("renta", 0)))) + "."]
    ed = edificio(pr.get("edificio"))
    partes.append(tr("Vas a construir {un}.").format(un=ed.get("un", "")) if ed else tr("Aún no has decidido qué construir."))
    if pr.get("plano") and casillas(pr["plano"]):
        partes.append(tr("Plano de {n} casillas.").format(n=casillas(pr["plano"])))
    partes.append(_cap(licencia_txt(p, pr)) + ".")
    if pr.get("obra"):
        partes.append(obra_txt(p, pr))
    if pr.get("deuda"):
        partes.append(tr("Debes al ayuntamiento {e}.").format(e=euros(pr["deuda"])))
    return " ".join(partes)


# ====================================================================== las opciones del menú
def opciones(lista_p, si_no, D):
    """Las entradas de la sección «Modo constructor: construir lo tuyo» de Opciones."""
    servidor = SERVIDOR
    depende = D("constructor", cuando=lambda c: c["constructor"] != "no")
    return [
        lista_p("constructor", tr("Modo constructor"),
                {"normal": tr("normal"), "sencillo": tr("sencillo, la mitad de problemas"), "exigente": tr("exigente, más problemas"), "no": tr("no")},
                tr("Compra o alquila una parcela en una inmobiliaria o en la oficina de urbanismo de cada localidad, también en el campo, la costa y la montaña, "
                   "dibuja el plano de oído casilla a casilla o elige uno hecho, pide el permiso de obra y construye: con una constructora, con obreros a jornal "
                   "o con tus manos, en jornadas al compás. Los materiales se compran en el almacén, te los lleva su camión o los cargas en una furgoneta, o se roban "
                   "de noche de otra obra. Sin permiso es más barato, pero el inspector puede multarte, precintarla y mandar derribarla. Al terminar, el edificio es "
                   "tuyo y está en el mapa: vives en él, alquilas sus pisos, abres tu negocio o lo usas para tu banda; tiene facturas, averías, incendios y seguro; "
                   "se reforma, se amplía y se vende. Con normal, que es lo de serie, las averías, los robos en la obra, los incendios y los impagos según los datos; "
                   "con sencillo, la mitad; con exigente, la mitad más; con no, no hay nada de esto y lo que ya construiste sigue siendo tuyo. ") + servidor),
        lista_p("constructor_inspecciones", tr("Inspecciones de obra"),
                {"normal": tr("normales"), "pocas": tr("pocas"), "muchas": tr("muchas"), "nunca": tr("nunca")},
                tr("Cuánto viene el inspector municipal a las obras sin permiso y a los edificios hechos sin él: multa y precinto, plazo para legalizar y orden de "
                   "derribo. Con normales, que es lo de serie, la probabilidad de los datos; con pocas, menos de la mitad; con muchas, el doble; con nunca, no viene."),
                depende=depende),
        lista_p("constructor_tiempo", tr("Tiempo de las obras"),
                {"normal": tr("normal"), "rapido": tr("rápido"), "lento": tr("lento")},
                tr("Cuánto tardan las obras y los permisos. Con normal, que es lo de serie, lo de los datos; con rápido, algo más de la mitad; con lento, la mitad más."),
                depende=depende),
        lista_p("constructor_precios", tr("Precios de la construcción"),
                {"normales": tr("normales"), "baratos": tr("baratos"), "caros": tr("caros")},
                tr("Lo que cuestan las parcelas, los materiales, las constructoras, los permisos y los jornales, y lo que rinden los pisos y los negocios. "
                   "Con normales, que es lo de serie, lo de los datos; con baratos, una cuarta parte menos; con caros, un tercio más."),
                depende=depende),
    ]
