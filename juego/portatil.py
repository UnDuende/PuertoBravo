"""El ordenador portátil y las aplicaciones de tus aparatos (1.8.4).

El móvil (M) lo tenía todo y se había quedado sobrecargado. Ahora hay además un portátil (Mayúsculas M), y cada cosa del
móvil es una «aplicación» que el jugador pone donde quiera: en los dos aparatos, solo en el móvil o solo en el portátil.

Las aplicaciones no se registran a mano. Son las mismas opciones que monta menus_juego.movil(), con todo lo que añaden los
demás módulos (una Opcion más en la lista o su opciones_movil). Cada una tiene un identificador estable que sale del
principio de su texto en español, antes del primer «: » o «. » (lo que cambia con el estado va detrás: «Agenda: 2 cosas
hoy» es «agenda»), sin tildes y en minúscula con guiones bajos. Para sacarlo en español con el juego en otro idioma, el
texto se vuelve a pedir con el catálogo apagado un momento (o, si es fijo, con i18n.original). Un módulo que quiera otro
identificador le pone a su Opcion el atributo `app_aparatos`. Lo que elige el jugador va en la partida (j.portatil["apps"])
y una partida vieja, sin nada, lo tiene todo en los dos.

Hay aplicaciones que solo tienen sentido en el móvil porque son llamadas (el 112, los servicios que se piden por
teléfono, contestar o devolver una llamada, los encargos y los avisos que llegan por teléfono): esas no se mueven y lo
dicen. Mientras no tienes portátil (no lo has comprado o te lo han robado) todo sale en el móvil, para no perder nada.

El portátil se compra en las tiendas de portatil.json (modelos, precios con su variación por partida, autonomía y carga),
gasta batería mientras está abierto (se carga en casa, en un sitio con enchufe o con una batería externa) y se puede
perder si te roban durmiendo en la calle o te entran a robar en casa. No se usa al volante con el vehículo en marcha ni
corriendo; a pie te paras o te sientas. En un servidor en línea el portátil va siempre, sin comprarlo ni batería: es
solo una forma de ver tus cosas, y el dinero de la tienda lo lleva el servidor.
"""
import random
import time
import unicodedata

from .i18n import tr
from .ajustes import Ajustes, quien_es
from . import i18n
from .menus import Menu, Opcion

AJ = Ajustes("portatil", {
    "precio_variacion_pct": 12, "recompra_pct": 25, "externa_precio": 45, "externa_cargas": 3, "externa_carga_pct": 70,
    "uso_minutos": 10, "arranque_pct": 1, "suspension_minutos": 180, "aviso_bajo": 20, "aviso_critico": 5, "radio_enchufe": 25,
    "velocidad_parado": 0.6, "robo_calle_pct": 35, "robo_casa_pct": 30, "perdida_a_menudo": 2, "bateria_larga": 0.5, "bateria_corta": 2,
}, {
    "reparto_portatil": ["propiedades", "estadisticas", "politica_municipal", "barrios", "explorar_el_mapa_con_el_cursor", "exploracion", "tu_carrera", "vida_reputacion_y_consecuencias", "territorios", "habilidades_y_logros", "acrobacias_medallas_y_buceo", "encargos_y_oficios", "mercado_negro", "la_calle_y_la_policia", "lo_que_se_de_la_gente", "diario", "tu_diario_personal", "jugar_con_amigos", "loteria", "el_atletico_bravo", "diario_de_puerto_bravo", "cronica_de_puerto_bravo", "el_tiempo_las_estaciones_y_las_fiestas", "el_agua", "la_alcaldia", "mecanico_a_domicilio_y_chapuzas"],
    "reparto_movil": ["objetivo_actual", "volver_al_objetivo", "agenda", "lugares_y_gps", "marcadores_personales", "donde_esta_mi_vehiculo", "mis_vehiculos", "tu_perro", "tus_conocidos", "abandonar_la_mision_en_curso", "pedir_comida_a_domicilio", "brava_cita_la_aplicacion_de_citas", "el_muelle_la_red_social", "vida_social", "vida_sentimental"],
    "solo_movil": ["llamar_al_112_emergencias", "servicios"],
    "tipos_enchufe": ["hotel", "comida", "taberna", "estacion", "aeropuerto", "academia", "biblioteca", "universidad", "pizzeria"],
    "frases_abrir": [tr("Levantas la tapa del portátil. La pantalla se enciende con un resplandor suave.")],
    "frases_parar": [tr("Te paras a un lado de la acera y abres el portátil.")],
    "frases_sentarte": [tr("Te sientas en {lugar} y enchufas el portátil.")],
    "frases_casa": [tr("Lo enchufas en casa: carga mientras lo usas.")],
    "frases_vehiculo": [tr("Con el vehículo parado, apoyas el portátil en el volante.")],
    "frases_sin_bateria": [tr("El portátil se queda sin batería y se apaga. Cárgalo en casa, en un sitio con enchufe o con una batería externa.")],
    "frases_bateria_baja": [tr("Aviso del portátil: batería al {pct} por ciento.")],
    "frases_robo_calle": [tr("Además, se han llevado tu portátil, {modelo}.")],
    "frases_robo_casa": [tr("Y tu portátil, {modelo}, que estaba enchufado en casa.")],
    "frases_compra": [tr("Te llevas {modelo} con su cargador, en su caja. Mayúsculas M lo abre.")],
    "frases_recompra": [tr("Te descuentan {euros} euros por el viejo, que se queda en la tienda.")],
}, cero=("precio_variacion_pct", "recompra_pct", "arranque_pct", "aviso_bajo", "aviso_critico", "radio_enchufe", "robo_calle_pct", "robo_casa_pct",
         "externa_precio", "velocidad_parado"))

SECCIONES = ("portatil", "modelos_portatil", "tiendas_portatil")
# Lo de serie, por si faltan en los datos. Modelo: {"id", "nombre" (con su artículo), "desc", "precio", "autonomia_horas", "carga_minutos"}
MODELOS_SERIE = [
    {"id": "teclea_14", "nombre": tr("un Teclea 14"), "desc": tr("Sencillo y resistente, para lo de todos los días."), "precio": 349, "autonomia_horas": 7, "carga_minutos": 150},
]
# Tienda: {"id" del lugar, "modelos" que vende, "externa": si vende baterías externas}
TIENDAS_SERIE = [{"id": "bazar", "modelos": ["teclea_14"], "externa": True}]

LOS_DOS, MOVIL, PORTATIL = "los_dos", "movil", "portatil"
LUGARES_APP = (LOS_DOS, MOVIL, PORTATIL)
FLECHAS = None          # las teclas de andar, para saber si vas andando o corriendo (se ponen al usarlas, para no cargar pygame aquí)


# ====================================================================== datos y estado
def _lista(p, clave, serie):
    v = (getattr(p, "datos", None) or {}).get(clave)
    v = [x for x in v if isinstance(x, dict) and x.get("id")] if isinstance(v, list) else []
    return v or [dict(x) for x in serie]


def modelos(p):
    return _lista(p, "modelos_portatil", MODELOS_SERIE)


def modelo_def(p, mid):
    return next((m for m in modelos(p) if m["id"] == mid), None)


def tiendas(p):
    return _lista(p, "tiendas_portatil", TIENDAS_SERIE)


def estado(p):
    """Lo tuyo del portátil, en la partida: {"modelo", "bateria", "donde" (vacío: lo llevas encima; o la casa donde lo dejaste
    enchufado), "desde" (minuto del juego en que lo dejaste), "cerrado" (minuto en que lo cerraste), "externa" (cargas de
    batería externa), "avisos", "apps": {id: los_dos | movil | portatil}}. Una partida vieja empieza sin nada."""
    j = p.j
    d = getattr(j, "portatil", None)
    if not isinstance(d, dict):
        d = {}
        j.portatil = d
    d.setdefault("modelo", "")
    d.setdefault("bateria", 100.0)
    d.setdefault("donde", "")
    d.setdefault("externa", 0)
    if not isinstance(d.get("apps"), dict):
        d["apps"] = {}
    return d


def _ahora(p):
    return getattr(p, "dia", 0) * 1440.0 + float(getattr(p, "reloj", 0.0))


def en_servidor(p):
    return bool(getattr(p, "en_servidor", False))


def tiene(p):
    """¿Tienes portátil? En un servidor siempre: allí es solo una forma de ver tus cosas."""
    return en_servidor(p) or bool(estado(p)["modelo"])


def con_bateria(p):
    return p.cfg["portatil_bateria"] != "no" and not en_servidor(p)


# ====================================================================== las aplicaciones
def _slug(t):
    t = unicodedata.normalize("NFKD", str(t).lower())
    t = "".join(ch if ch.isascii() and ch.isalnum() else "_" for ch in t if not unicodedata.combining(ch))
    while "__" in t:
        t = t.replace("__", "_")
    return t.strip("_")[:60]


def _corte(t):
    """Lo que va antes de lo que cambia: el principio hasta el primer «: », «. » o « (»."""
    t = str(t or "").strip()
    for sep in (": ", ". ", " (", "：", "。"):
        n = t.find(sep)
        if n > 0:
            t = t[:n]
    return t.rstrip(".:")


def _texto_es(o):
    """El texto de una opción en español, aunque el juego vaya en otro idioma."""
    t = getattr(o, "_texto", None)
    if callable(t):
        textos = i18n._estado.get("textos")
        try:
            if textos:
                i18n._estado["textos"] = {}
                try:
                    return str(t())
                finally:
                    i18n._estado["textos"] = textos
            return str(t())
        except Exception:
            pass
        try:
            t = o.texto
        except Exception:
            return ""
    t = str(t or "")
    es = i18n.original(t)
    if es == t and not i18n.es_origen():                         # un texto fijo con algo detrás: se traduce solo el principio
        es = i18n.original(_corte(t))
    return es


def _de_la_accion(o):
    """Si el texto no da nada: el nombre de lo que hace la opción."""
    f = getattr(o, "accion", None)
    f = getattr(f, "func", f)
    f = getattr(f, "__func__", f)
    co = getattr(f, "__code__", None)
    if co is None:
        return ""
    if co.co_name != "<lambda>":
        return co.co_name
    nombres = [n for n in co.co_names if n not in ("__import__", "cerrar", "abrir", "decir", "son", "format", "tr", "app", "p")]
    return "_".join(nombres[-2:])


def clave_accion(o):
    """Otra forma de reconocer una aplicación cuyo texto cambia del todo con el estado («Por dentro estás tranquilo...»):
    el módulo y los nombres que usa lo que hace. Lo elegido se guarda también con ella."""
    f = getattr(o, "accion", None)
    f = getattr(f, "func", f)
    f = getattr(f, "__func__", f)
    co = getattr(f, "__code__", None)
    if co is None:
        return ""
    import os
    modulo = os.path.splitext(os.path.basename(co.co_filename))[0]
    textos = [c for c in co.co_consts if isinstance(c, str) and c.startswith("juego.")]
    return "@" + ":".join([modulo, co.co_name] + textos + [n for n in co.co_names if n not in ("__import__", "app", "p", "tr", "format")])


def id_app(o):
    """El identificador estable de una opción del móvil: el que le ponga su módulo, o el del principio de su texto."""
    propio = getattr(o, "app_aparatos", None)
    if propio:
        return str(propio)
    return _slug(_corte(_texto_es(o))) or _slug(_de_la_accion(o)) or "app"


def ids_de(lista):
    """[(id, opción)], sin repetir: si dos opciones dan el mismo, la segunda lleva _2."""
    vistos, out = {}, []
    for o in lista:
        if not hasattr(o, "_akey"):
            o._akey = clave_accion(o)
        b = id_app(o)
        n = vistos.get(b, 0) + 1
        vistos[b] = n
        out.append((b if n == 1 else f"{b}_{n}", o))
    cuantas = {}
    for _, o in out:
        cuantas[o._akey] = cuantas.get(o._akey, 0) + 1
    for _, o in out:
        if cuantas[o._akey] > 1:                                 # la que comparten varias no sirve para reconocer ninguna
            o._akey = ""
    return out


def solo_movil(aid):
    return aid in AJ.lista("solo_movil")


def donde_app(p, aid, akey=""):
    """Dónde está una aplicación: los_dos, movil o portatil. Lo que eligió el jugador (por su identificador o, si el
    texto ha cambiado del todo, por lo que hace), o el reparto de la opción."""
    if solo_movil(aid):
        return MOVIL
    apps = estado(p)["apps"]
    elegido = apps.get(aid)
    if elegido not in LUGARES_APP and akey:
        elegido = apps.get(akey)
    if elegido in LUGARES_APP:
        return elegido
    if p.cfg["aparatos_reparto"] == "recomendado":
        if aid in AJ.lista("reparto_portatil"):
            return PORTATIL
        if aid in AJ.lista("reparto_movil"):
            return MOVIL
    return LOS_DOS


def _visible(p, aid, aparato, akey=""):
    lugar = donde_app(p, aid, akey)
    if aparato == PORTATIL:
        return lugar in (LOS_DOS, PORTATIL)
    return lugar in (LOS_DOS, MOVIL) or not tiene(p)          # sin portátil, todo sale en el móvil


def _nombre(o):
    try:
        t = str(o.texto)
    except Exception:
        return "?"
    return _corte(t) or t


def txt_donde(lugar):
    return {LOS_DOS: tr("en los dos"), MOVIL: tr("solo en el móvil"), PORTATIL: tr("solo en el portátil")}[lugar]


def filtrar(p, construir, aparato, menu_de):
    """Las opciones de un aparato: las aplicaciones que están en él, en el orden por temas del móvil, y al final «Aplicaciones
    de tus aparatos». `construir` hace la lista entera, como el móvil de siempre; menu_de() da el menú abierto."""
    lista = construir()
    out = []
    ocultas = 0
    for aid, o in ids_de(lista):
        if _visible(p, aid, aparato, getattr(o, "_akey", "")):
            if aparato == PORTATIL:
                _teclear(p, o)
            out.append(o)
        else:
            ocultas += 1
    if aparato == PORTATIL:
        out[0:0] = _opciones_portatil(p, menu_de)

    def texto():
        if aparato == MOVIL and not tiene(p):
            return tr("Aplicaciones de tus aparatos: aún no tienes portátil, todo está en el móvil")
        if ocultas:
            return tr("Aplicaciones de tus aparatos: {n} en el otro aparato").format(n=ocultas)
        return tr("Aplicaciones de tus aparatos")
    out.append(Opcion(texto, lambda: menu_aplicaciones(p, construir, menu_de),
                      ayuda=tr("Cada cosa del móvil es una aplicación, y aquí eliges dónde la quieres: en los dos aparatos, solo en el móvil o solo en el portátil. "
                               "Intro sobre cada una lo cambia. Las llamadas, como el 112 y los servicios, se quedan siempre en el móvil. "
                               "El reparto de partida, todo en los dos o el recomendado, está en Opciones, El móvil y el portátil. Está en el móvil y en el portátil.")))
    return out


def _teclear(p, o):
    """En el portátil, elegir algo suena a teclear, en lugar del toque del menú."""
    f = o.accion
    if not f or getattr(o, "_tecleo", False):
        return
    o._tecleo = True
    o.callado = True

    def g():
        p.app.son("portatil_teclear")
        f()
    o.accion = g


def menu_aplicaciones(p, construir, menu_de=None):
    """Aplicaciones de tus aparatos: Intro cambia cada una entre en los dos, solo en el móvil y solo en el portátil."""
    app = p.app
    st = estado(p)

    def cambiar(aid, akey):
        def f():
            if solo_movil(aid):
                app.son("error")
                app.decir(tr("Esta se queda en el móvil: es para llamar por teléfono."), True)
                return
            orden = (LOS_DOS, MOVIL, PORTATIL)
            nuevo = orden[(orden.index(donde_app(p, aid, akey)) + 1) % 3]
            st["apps"][aid] = nuevo
            if akey:
                st["apps"][akey] = nuevo
            app.son("tarea_marca" if nuevo != LOS_DOS else "tarea_desmarca")
            m.refrescar(False)
            app.decir(m.opciones[m.i].texto, True)
        return f

    def reparto(cual):
        def f():
            st["apps"].clear()
            p.cfg["aparatos_reparto"] = cual
            app.son("menu_ok")
            app.decir(tr("Hecho: todo en los dos aparatos.") if cual == LOS_DOS else
                      tr("Hecho: el reparto recomendado. El trabajo, los negocios, el banco, la política, las estadísticas y los mapas, al portátil; "
                         "las llamadas, el GPS, el objetivo y la agenda, al móvil; lo demás, en los dos."), True)
            m.refrescar(False)
        return f

    def ops():
        lista = []
        for aid, o in ids_de(construir()):
            lugar = donde_app(p, aid, o._akey)
            if solo_movil(aid):
                t = tr("{n}: siempre en el móvil, es una llamada").format(n=_nombre(o))
            else:
                t = "{n}: {d}".format(n=_nombre(o), d=txt_donde(lugar))
            lista.append(Opcion(t, cambiar(aid, o._akey), callado=True,
                                ayuda=tr("Intro la pasa a la siguiente forma: en los dos, solo en el móvil, solo en el portátil. Lo que hace dentro es lo mismo en los dos aparatos.")))
        lista += [Opcion(tr("Volver a ponerlo todo en los dos aparatos"), reparto(LOS_DOS),
                         ayuda=tr("Olvida lo que has movido a mano y deja todas las aplicaciones en el móvil y en el portátil.")),
                  Opcion(tr("Poner el reparto recomendado"), reparto("recomendado"),
                         ayuda=tr("Olvida lo que has movido a mano y pone el reparto recomendado: al portátil, el trabajo, los negocios, el banco, la política, "
                                  "las estadísticas y los mapas; al móvil, las llamadas, el GPS, el objetivo y la agenda; lo demás, en los dos."))]
        return lista
    intro = tr("Intro cambia dónde está cada una")
    if not tiene(p):
        intro += ". " + tr("Aún no tienes portátil: mientras, todo sale en el móvil")
    m = Menu(app, tr("Aplicaciones de tus aparatos"), ops, intro=intro)
    app.abrir(m)


# ====================================================================== la batería
def _factor(p):
    op = p.cfg["portatil_bateria"]
    return AJ("bateria_larga") if op == "larga" else AJ("bateria_corta") if op == "corta" else 1.0


def enchufe_aqui(p):
    """El sitio con enchufe donde estás: tu casa (con el portátil allí o encima), o un local de los tipos con enchufe. None si no."""
    try:
        casa = p.casa_aqui()
    except Exception:
        casa = None
    if casa is not None:
        return casa
    if p.j.veh:
        return None
    try:
        x, y = p.pos()
        tipos = set(AJ.lista("tipos_enchufe"))
        radio = AJ("radio_enchufe")
        cerca = [l for l in p.mundo.lugares.values() if l.tipo in tipos and abs(l.x - x) + abs(l.y - y) <= radio * 1.5]
        if cerca:
            return min(cerca, key=lambda l: (l.x - x) ** 2 + (l.y - y) ** 2)
    except Exception:
        return None
    return None


def _carga_por_minuto(p):
    m = modelo_def(p, estado(p)["modelo"]) or {}
    return 100.0 / max(1.0, float(m.get("carga_minutos", 150)))


def _gasto_por_minuto(p):
    m = modelo_def(p, estado(p)["modelo"]) or {}
    return 100.0 / max(0.1, float(m.get("autonomia_horas", 7)) * 60.0) * _factor(p)


def cargar_dejado(p):
    """Lo que ha cargado el portátil que dejaste enchufado en casa, con el tiempo del juego que ha pasado."""
    st = estado(p)
    if st["donde"] and st.get("desde") is not None:
        ahora = _ahora(p)
        st["bateria"] = min(100.0, float(st["bateria"]) + max(0.0, ahora - float(st["desde"])) * _carga_por_minuto(p))
        st["desde"] = ahora


def gastar(p, segundos, enchufado=False):
    """El uso del portátil abierto durante unos segundos de verdad: cada uno vale uso_minutos minutos de uso.
    Enchufado, carga en lugar de gastar. Devuelve la batería que queda."""
    st = estado(p)
    if not con_bateria(p):
        return 100.0
    minutos = max(0.0, segundos) / 60.0 * AJ("uso_minutos")
    antes = float(st["bateria"])
    if enchufado:
        st["bateria"] = min(100.0, antes + minutos * _carga_por_minuto(p))
    else:
        st["bateria"] = max(0.0, antes - minutos * _gasto_por_minuto(p))
    _avisar(p, antes, st["bateria"])
    return st["bateria"]


def _avisar(p, antes, ahora):
    for umbral in (AJ("aviso_bajo"), AJ("aviso_critico")):
        if umbral > 0 and antes > umbral >= ahora > 0:
            p.app.son("portatil_bateria")
            p.decir(AJ.frase("frases_bateria_baja", pct=int(round(ahora))), True)
            break


def bateria_txt(p):
    if not con_bateria(p):
        return ""
    st = estado(p)
    return tr("batería al {pct} por ciento").format(pct=int(round(float(st["bateria"]))))


# ====================================================================== abrir y cerrar
def _flechas():
    import pygame
    return (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT)


def motivo_no(p, casa=None):
    """Por qué no se puede abrir ahora el portátil, o cadena vacía."""
    j = p.j
    st = estado(p)
    if not tiene(p):
        donde = []
        for t in tiendas(p):
            l = p.lugares.get(t["id"]) if hasattr(p, "lugares") else None
            if l is not None and t.get("modelos"):
                donde.append(p.nombre_lugar(l))
        txt = tr("No tienes ordenador portátil.")
        if donde:
            txt += " " + tr("Se compra en {sitios}. Mientras, todo está en el móvil, con la M.").format(sitios=", ".join(donde))
        return txt
    if en_servidor(p):
        return ""
    if st["donde"]:
        aqui = casa or (p.casa_aqui() if hasattr(p, "casa_aqui") else None)
        if aqui is None or aqui.id != st["donde"]:
            l = p.lugares.get(st["donde"]) if hasattr(p, "lugares") else None
            return tr("Tu portátil está en {casa}, enchufado. Ve a por él.").format(casa=p.nombre_lugar(l) if l is not None else tr("casa"))
    if casa is None and j.veh is not None and abs(float(getattr(j.veh, "vel", 0.0))) > AJ("velocidad_parado"):
        return tr("Al volante, con el vehículo en marcha, no: para antes.")
    if casa is None and j.veh is None:
        t = p.app.teclas
        if any(k in t for k in _flechas()) and p.corriendo_ahora():
            return tr("Corriendo no puedes abrir el portátil: para antes.")
    return ""


def abrir(p, casa=None):
    """Mayúsculas M: el portátil, si lo tienes y se puede usar aquí. casa es la casa en la que estás por dentro."""
    from . import menus_juego
    app = p.app
    st = estado(p)
    no = motivo_no(p, casa)
    if no:
        app.son("error")
        p.decir(no, True)
        return None
    partes = []
    enchufe = None
    if not en_servidor(p):
        if st["donde"]:
            cargar_dejado(p)
        enchufe = casa or enchufe_aqui(p)
        if con_bateria(p) and enchufe is None and float(st["bateria"]) <= 0:
            if int(st.get("externa", 0)) > 0:
                usar_externa(p, hablar=False)
                partes.append(tr("Estaba sin batería: lo conectas a la batería externa. Te quedan {n} cargas.").format(n=st["externa"]))
            else:
                app.son("error")
                p.decir(AJ.frase("frases_sin_bateria"), True)
                return None
        apagado = st.get("cerrado") is None or _ahora(p) - float(st.get("cerrado", 0)) > AJ("suspension_minutos") or st.get("apagado")
        st["apagado"] = False
        if con_bateria(p) and enchufe is None:
            st["bateria"] = max(0.0, float(st["bateria"]) - (AJ("arranque_pct") if apagado else 0))
        app.teclas.difference_update(_flechas())              # a pie te paras: no sigues andando con el portátil abierto
        if p.j.veh is not None:
            partes.insert(0, AJ.frase("frases_vehiculo"))
        elif casa is not None or (enchufe is not None and getattr(enchufe, "tipo", "") == "casa") or (enchufe is not None and enchufe.id == st["donde"]):
            partes.insert(0, AJ.frase("frases_casa"))
        elif enchufe is not None:
            partes.insert(0, AJ.frase("frases_sentarte", lugar=p.nombre_lugar(enchufe)))
        else:
            partes.insert(0, AJ.frase("frases_parar"))
        app.son("portatil_abrir")
        if apagado:
            app.son("portatil_arranque")
    else:
        app.son("portatil_abrir")
        partes.append(AJ.frase("frases_abrir"))
    if partes:
        p.decir(quien_es(" ".join(partes)), True)
    return menus_juego.movil(p, aparato=PORTATIL, enchufe=enchufe)


def _opciones_portatil(p, menu_de):
    """Lo del propio portátil, arriba del todo: la batería y dónde lo dejas."""
    if en_servidor(p):
        return []
    st = estado(p)
    m = modelo_def(p, st["modelo"]) or {}
    out = []

    def estado_txt():
        partes = [m.get("nombre", tr("tu portátil"))]
        b = bateria_txt(p)
        if b:
            partes.append(b)
        try:
            menu = menu_de()
        except NameError:
            menu = None
        if getattr(menu, "enchufe", None) is not None:
            partes.append(tr("enchufado"))
        if st.get("externa"):
            partes.append(tr("batería externa: {n} cargas").format(n=st["externa"]))
        return tr("Portátil: {txt}").format(txt=", ".join(partes))
    out.append(Opcion(estado_txt, ayuda=(m.get("desc") or "") + " " + tr("Gasta batería mientras está abierto; enchufado, carga. Se enchufa solo en tu casa y en los sitios con enchufe, "
                                                                          "como los hoteles, los bares y las estaciones. Con una batería externa, se carga en cualquier parte.")))
    if con_bateria(p) and int(st.get("externa", 0)) > 0 and float(st["bateria"]) < 100:
        out.append(Opcion(tr("Cargar con la batería externa"), lambda: (usar_externa(p), menu_de().refrescar(False)),
                          ayuda=tr("Gasta una de sus cargas y sube la batería del portátil.")))
    casa = None
    try:
        casa = p.casa_aqui()
    except Exception:
        pass
    if casa is not None and not st["donde"]:
        def dejar():
            st["donde"], st["desde"] = casa.id, _ahora(p)
            p.app.son("portatil_cerrar")
            p.decir(tr("Lo dejas enchufado en {casa}. Carga solo mientras estás fuera; para usarlo, vuelve a por él.").format(casa=p.nombre_lugar(casa)), True)
            p.app.cerrar(menu_de())
        out.append(Opcion(tr("Dejarlo aquí, enchufado"), dejar, callado=True,
                          ayuda=tr("Se queda en esta casa cargando mientras estás fuera. Fuera no lo tienes, y en casa pueden entrar a robar.")))
    elif st["donde"]:
        def llevar():
            cargar_dejado(p)
            st["donde"], st["desde"] = "", None
            p.app.son("menu_ok")
            p.decir(tr("Lo desenchufas y te lo llevas. {b}.").format(b=bateria_txt(p) or tr("Listo")), True)
            menu_de().refrescar(False)
        out.append(Opcion(tr("Llevártelo encima"), llevar, callado=True, ayuda=tr("Lo desenchufas y te lo llevas para usarlo fuera.")))
    return out


def usar_externa(p, hablar=True):
    st = estado(p)
    if int(st.get("externa", 0)) <= 0:
        return False
    st["externa"] = int(st["externa"]) - 1
    st["bateria"] = min(100.0, float(st["bateria"]) + AJ("externa_carga_pct"))
    p.app.son("portatil_cargar")
    if hablar:
        p.decir(tr("Lo conectas a la batería externa: {b}. Te quedan {n} cargas.").format(b=bateria_txt(p), n=st["externa"]), True)
    return True


def crear_menu(p, aparato, titulo, fuente, enchufe=None):
    """El menú del móvil, o el del portátil, que gasta batería y suena al abrirse y al cerrarse."""
    if aparato != PORTATIL:
        return Menu(p.app, titulo, fuente)

    class MenuPortatil(Menu):
        def __init__(self):
            self.enchufe = enchufe
            self.t = time.monotonic()
            Menu.__init__(self, p.app, titulo, fuente)

        def _uso(self):
            if getattr(self, "_fin", False):
                return False
            ahora = time.monotonic()
            seg, self.t = ahora - self.t, ahora
            if en_servidor(p):
                return True
            queda = gastar(p, seg, enchufado=self.enchufe is not None)
            if con_bateria(p) and queda <= 0 and self.enchufe is None:
                estado(p)["apagado"] = True
                self._fin = True
                app = p.app
                while self in app.pila:
                    app.cerrar(app.pila[-1])
                app.son("portatil_cerrar")
                p.decir(AJ.frase("frases_sin_bateria"), True)
                return False
            return True

        def al_entrar(self):
            if self._uso():
                Menu.al_entrar(self)

        def cerrado(self):
            self._uso()
            if not estado(p).get("apagado"):
                p.app.son("portatil_cerrar")
            estado(p)["cerrado"] = _ahora(p)
            Menu.cerrado(self)
    return MenuPortatil()


# ====================================================================== la tienda
def precio(p, mod, l=None):
    v = AJ("precio_variacion_pct") / 100.0
    semilla = getattr(p.j, "semilla", 0)
    f = random.Random(f"{semilla}-portatil-{mod['id']}").uniform(1 - v, 1 + v) if v and p.azar_activo() else 1.0
    try:
        f *= p.mercado("electronica", l.id if l is not None else "")
    except Exception:
        pass
    return max(1, int(round(float(mod.get("precio", 300)) * f)))


def opciones_tienda(p, l):
    """En las tiendas de portatil.json: los modelos que venden y la batería externa. En un servidor no se vende."""
    t = next((x for x in tiendas(p) if x["id"] == getattr(l, "id", None)), None)
    if t is None:
        return []
    st = estado(p)
    out = []
    for mid in t.get("modelos", []):
        mod = modelo_def(p, mid)
        if mod is None:
            continue

        def comprar(mod=mod):
            if en_servidor(p):
                p.app.son("error")
                p.decir(tr("En un servidor no se venden portátiles: el dinero lo lleva el servidor. Allí el portátil lo tienes siempre, con Mayúsculas M."), True)
                return
            if st["modelo"] == mod["id"] and not st["donde"]:
                p.decir(tr("Ya tienes este mismo portátil."), True)
                return
            viejo = modelo_def(p, st["modelo"])
            descuento = int(precio(p, viejo, l) * AJ("recompra_pct") / 100.0) if viejo else 0
            if not p.pagar(max(0, precio(p, mod, l) - descuento)):
                return
            st.update(modelo=mod["id"], bateria=100.0, donde="", desde=None, cerrado=None, apagado=False)
            p.son("dinero", cat="interfaz")
            frases = [AJ.frase("frases_compra", modelo=mod.get("nombre", ""))]
            if descuento:
                frases.append(AJ.frase("frases_recompra", euros=descuento))
            p.decir(quien_es(" ".join(frases)), True)
        out.append(Opcion(lambda mod=mod: tr("Ordenador portátil, {modelo}: {euros} euros. {aut} horas de batería{tuyo}").format(
            modelo=mod.get("nombre", ""), euros=precio(p, mod, l), aut=str(mod.get("autonomia_horas", 7)).replace(".0", ""),
            tuyo=tr(", es el que tienes") if st["modelo"] == mod["id"] else ""), comprar, callado=True,
            ayuda=(mod.get("desc") or "") + " " + tr("Con él, Mayúsculas M abre el portátil, y eliges qué aplicaciones van en él y cuáles en el móvil. "
                                                     "Si ya tienes uno, te descuentan algo por el viejo.")))
    if t.get("externa"):
        def externa():
            if en_servidor(p):
                p.app.son("error")
                p.decir(tr("En un servidor no se venden: allí el portátil no gasta batería."), True)
                return
            if p.pagar(int(round(AJ("externa_precio") * (p.mercado("electronica", l.id) if hasattr(p, "mercado") else 1)))):
                st["externa"] = int(st.get("externa", 0)) + AJ.entero("externa_cargas")
                p.son("dinero", cat="interfaz")
                p.decir(tr("Batería externa comprada. Llevas {n} cargas para el portátil.").format(n=st["externa"]), True)
        out.append(Opcion(lambda: tr("Batería externa para el portátil: {euros} euros, {n} cargas. Llevas {v}").format(
            euros=int(round(AJ("externa_precio") * p.mercado("electronica", l.id))), n=AJ.entero("externa_cargas"), v=st.get("externa", 0)), externa, callado=True,
            ayuda=tr("Para cargar el portátil en cualquier parte, desde el propio portátil. Cada carga sube bastante la batería.")))
    return out


# ====================================================================== perderlo
def _perdida(p):
    op = p.cfg["portatil_perdida"]
    return 0.0 if op == "no" else AJ("perdida_a_menudo") if op == "a_menudo" else 1.0


def al_robo_calle(p):
    """Te han robado durmiendo en la calle (dormir_calle.py): con el portátil encima, puede irse también. Devuelve la frase."""
    st = estado(p)
    if en_servidor(p) or not st["modelo"] or st["donde"]:
        return ""
    if random.random() * 100 >= AJ("robo_calle_pct") * _perdida(p):
        return ""
    return _quitar(p, "frases_robo_calle")


def al_robo_casa(p, casa_id):
    """Te han entrado a robar en casa (capo.py): si el portátil estaba allí enchufado, puede irse. Devuelve la frase."""
    st = estado(p)
    if en_servidor(p) or not st["modelo"] or st["donde"] != casa_id:
        return ""
    if random.random() * 100 >= AJ("robo_casa_pct") * _perdida(p):
        return ""
    return _quitar(p, "frases_robo_casa")


def _quitar(p, frase):
    st = estado(p)
    mod = modelo_def(p, st["modelo"]) or {}
    st.update(modelo="", donde="", desde=None, bateria=100.0)
    p.j.stats["portatiles_robados"] = p.j.stats.get("portatiles_robados", 0) + 1
    return AJ.frase(frase, modelo=mod.get("nombre", tr("tu portátil")))


# ====================================================================== Opciones
def opciones(lista_p, si_no, D):
    """Las entradas de la sección «El móvil y el portátil» de Opciones (menus_juego.opciones)."""
    return [
        lista_p("movil_categorias", tr("El móvil, por categorías"),
                {"lista": tr("una sola lista"), "categorias": tr("por categorías"), "categorias_ahora": tr("por categorías, con lo de ahora arriba")},
                tr("Cómo se ven las aplicaciones del móvil y del portátil. Con una sola lista, que es lo de serie, salen todas seguidas, ordenadas por temas. "
                   "Por categorías, cada tema es un submenú: lo de ahora, moverte, tú, tu gente, el trabajo y la calle, la ciudad, y jugar con amigos y estadísticas. "
                   "Intro abre una categoría y Escape vuelve a las categorías. Por categorías, con lo de ahora arriba, el objetivo, las misiones, el 112 y la agenda "
                   "siguen sueltos arriba y lo demás va en categorías. Las llamadas y los avisos que llegan al móvil salen siempre arriba.")),
        lista_p("aparatos_reparto", tr("Dónde están las aplicaciones al empezar"),
                {"los_dos": tr("todo en el móvil y en el portátil"), "recomendado": tr("el reparto recomendado")},
                tr("Cada cosa del móvil es una aplicación que puedes tener en el móvil (M), en el portátil (Mayúsculas M) o en los dos. "
                   "Con todo en los dos, que es lo de serie, el portátil tiene lo mismo que el móvil. Con el reparto recomendado, van al portátil el trabajo, "
                   "los negocios, el banco, la política, las estadísticas y los mapas, y se quedan en el móvil las llamadas, el GPS, el objetivo y la agenda; "
                   "lo demás, en los dos. Lo que muevas tú a mano, en «Aplicaciones de tus aparatos», dentro del móvil o del portátil, manda sobre esto. "
                   "Mientras no tengas portátil, todo sale en el móvil.")),
        lista_p("portatil_bateria", tr("Batería del portátil"),
                {"normal": tr("normal"), "larga": tr("dura el doble"), "corta": tr("dura la mitad"), "no": tr("sin batería, no se gasta nunca")},
                tr("El portátil gasta batería mientras lo tienes abierto, según su modelo, y carga enchufado: en tu casa, en los sitios con enchufe, como hoteles, "
                   "bares y estaciones, o con una batería externa. Al bajar del veinte y del cinco por ciento te avisa, y sin batería se apaga. "
                   "Con dura el doble o la mitad, gasta menos o más; con sin batería, no se gasta nunca y nunca hay que cargarlo.")),
        lista_p("portatil_perdida", tr("Te pueden robar el portátil"),
                {"normal": tr("a veces"), "a_menudo": tr("más a menudo"), "no": tr("no, nunca")},
                tr("Con a veces, que es lo de serie, si te roban mientras duermes en la calle puede irse también el portátil, y si lo dejas enchufado en casa "
                   "y te entran a robar, también. Con más a menudo, pasa más; con no, nunca lo pierdes. Sin portátil, todo vuelve a salir en el móvil.")),
    ]
