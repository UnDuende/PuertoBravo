"""Lo que se juega en línea de lo que hay sin conexión, por perfiles (issues 154 y 155).

Sin conexión no cambia nada: permite() dice siempre que sí. En un servidor, cada mecánica que antes se apagaba con
«not en_servidor» pertenece a una de las quince capacidades, y el servidor dice en su saludo (ok["servidor"]["contenido"])
cómo tiene cada una: no (como siempre), privado (lo simula tu juego y el servidor justifica y audita el dinero) o comun
(además, lo aloja o lo arbitra el servidor). El jugador pone su propio techo en Opciones, Jugar en línea; vale lo más bajo
de los dos. Un servidor anterior no manda nada: todo queda en no, como siempre.

Módulo hoja: solo importa i18n, para que cualquier parte del juego lo pueda importar en su cabecera. Lo que se manda al
servidor (el ingreso que se justifica) va por p.red; lo que se guarda, por p.sis.contenido (contenido_red.py).
"""
from .i18n import tr

MODOS = ("no", "privado", "comun")
ORDEN = {"no": 0, "privado": 1, "comun": 2}
# Las quince capacidades, en el orden en que se dicen. Las mismas que servidor/contenido.py (pruebas/test_195_contenido_en_linea.py).
CAPACIDADES = ("vida", "oficios", "negocios", "clientela", "pesca", "delitos", "historias", "azar", "ciudad", "fiestas", "reglas", "banda",
               "epocas", "vehiculos", "heridas")
# En qué oleada se abre cada una (issue 155, R5): la orden «contenido oleada N» del servidor enciende las de 1 a N.
OLEADAS = {"vida": 1, "oficios": 1, "negocios": 2, "clientela": 2, "pesca": 2, "delitos": 2, "historias": 2, "azar": 2, "ciudad": 3, "fiestas": 3,
           "reglas": 3, "banda": 3, "epocas": 4, "vehiculos": 5, "heridas": 5}
# Las capacidades que admiten «comun»: las demás se quedan en privado aunque el servidor diga comun.
CON_COMUN = ("negocios", "pesca", "reglas", "fiestas", "azar", "heridas", "delitos")

# Cada puerta del juego (lo que antes era «not en_servidor») y su capacidad.
SISTEMAS = {
    # negocios propios
    "negocios_mas": "negocios", "negocios_vivos": "negocios", "negocios_vida": "negocios", "mercado_vivo": "negocios", "astillero": "negocios",
    "antiguo_dueno": "negocios", "inquilinos_trato": "negocios", "llamar_encargado": "negocios",
    "clientela": "clientela",
    # tu banda de personajes
    "banda_propia": "banda", "sedes_banda": "banda", "banda_viva": "banda", "banda_tareas": "banda", "banda_romance": "banda", "banda_chofer": "banda",
    "banda_negocios": "banda", "detenidos": "banda", "funeraria": "banda", "prestamo_vehiculos": "banda", "foro_banda": "banda",
    # los delitos por tu cuenta
    "robo_casas": "delitos", "trabajos_turbios": "delitos", "bajos_fondos": "delitos", "disfraces": "delitos", "suplantacion": "delitos",
    "robo_vehiculos": "delitos", "carreras_ilegales": "delitos", "duelos": "delitos", "fraude_seguro": "delitos", "reconocimiento": "delitos",
    "tactica": "delitos", "crimen_memoria": "delitos", "testigos": "delitos", "poder": "delitos", "sitios_abandonados": "delitos",
    "torneos": "delitos", "joyeria": "delitos", "menus_crimen": "delitos", "golpes_grandes": "delitos", "criptas": "delitos", "ring_calle": "delitos", "caza_furtiva": "delitos",
    "heridas": "heridas", "combate_mas": "heridas", "caos": "heridas", "guerra": "heridas",
    "vehiculos_mas": "vehiculos", "realismo": "vehiculos", "combustible": "vehiculos", "desgaste": "vehiculos", "destinos": "vehiculos",
    # la vida
    "salud": "vida", "movil_vivo": "vida", "carnes": "vida", "deportes": "vida", "metas": "vida", "parcela_campo": "vida", "agronomia": "vida", "sanidad_cultivos": "vida", "huerto": "vida", "agroindustria": "vida", "registro_productos": "vida", "certificacion_campo": "vida", "agua_campo": "vida", "despensa_campo": "vida", "alquileres": "vida", "familia_prota": "vida",
    "vida_mas": "vida", "mundo_vida": "vida", "ninera": "vida", "ropa_hijos": "vida", "familia": "vida", "familia_peligro": "vida", "mudanza": "vida",
    "divorcio": "vida", "coche_pareja": "vida", "llevar_conocido": "vida", "suenos": "vida", "esquiva": "vida", "convivencia": "vida",
    "encuentros": "vida", "mascotas": "vida", "recados": "vida", "dormir_calle": "vida", "mente": "vida", "asignaturas": "vida",
    "muelle_gente": "vida", "encargos_caza": "vida", "rastreo_caza": "vida", "caza_mayor": "vida",
    "oficios_jugados": "oficios", "rituales": "oficios", "grabaciones": "oficios", "seguridad_privada": "oficios",
    # la ciudad
    "ciudad_mas": "ciudad", "cruces": "ciudad", "adultos_ciudad": "ciudad", "noches": "ciudad", "apagones": "ciudad", "cronica": "ciudad",
    "periodico": "ciudad", "votar": "ciudad", "avisos_juego": "ciudad",
    "pesca_mas": "pesca", "acuicultura": "pesca", "conservera": "pesca", "bosque": "vida", "silvicultura": "vida", "litoral": "pesca", "reglas": "reglas", "sucesos_fases": "reglas", "acciones_lugar": "reglas", "fiestas": "fiestas", "nochevieja": "fiestas", "iglesias": "fiestas",
    "historia_mas": "historias", "historias": "historias",
    "tragaperras": "azar", "caballos": "azar", "bolsa": "azar",
    "epocas": "epocas",
    # el campo: la ganadería y la vida rural son la vida diaria; los conflictos y los delitos del campo, los delitos
    "ganaderia": "vida", "ganado_aprovecha": "vida", "apicultura": "vida", "riesgos_campo": "vida", "maquinaria_campo": "vida", "campo_vida": "vida", "servicios_rurales": "vida", "emergencias_campo": "vida", "campo_conflictos": "delitos", "campo_crimen": "delitos",
}

# De dónde sale el dinero que se justifica (el mensaje «ing»), y su capacidad. Las mismas que servidor/liquidacion.py.
FUENTES = {"negocios": "negocios", "clientela": "clientela", "banda": "banda", "robo_casas": "delitos", "trabajos_turbios": "delitos",
           "bajos_fondos": "delitos", "joyeria": "delitos", "oficios": "oficios", "deportes": "vida", "vida": "vida", "alquileres": "vida",
           "pesca": "pesca", "historias": "historias", "tragaperras": "azar", "caballos": "azar", "fiestas": "fiestas", "reglas": "reglas",
           "ciudad": "ciudad", "golpes": "delitos"}


def nombre_cap(cap):
    """Cómo se dice cada capacidad."""
    return {"vida": tr("la vida diaria: salud, móvil, familia, metas, alquileres, deporte y lo demás"),
            "oficios": tr("los oficios que se juegan"),
            "negocios": tr("tus negocios propios"),
            "clientela": tr("la clientela de tus negocios"),
            "pesca": tr("la pesca de verdad y la lonja"),
            "delitos": tr("los delitos por tu cuenta: robos en casas, trabajos turbios y bajos fondos"),
            "historias": tr("las Historias de la ciudad y La urna"),
            "azar": tr("los juegos de azar con premio comprobado"),
            "ciudad": tr("la vida de la ciudad: noches, apagones, crónica y periódico"),
            "fiestas": tr("las fiestas del calendario"),
            "reglas": tr("las reglas del mundo y sus sucesos"),
            "banda": tr("tu banda de personajes"),
            "epocas": tr("los viajes a otras épocas"),
            "vehiculos": tr("los vehículos a fondo: marchas, carga, averías y combustible"),
            "heridas": tr("las heridas y el combate realista")}.get(cap, cap)


def nombre_cap_corto(cap):
    """Cómo se dice cada capacidad en una lista: sin el detalle de lo que lleva."""
    return {"vida": tr("la vida diaria"),
            "delitos": tr("los delitos por tu cuenta"),
            "ciudad": tr("la vida de la ciudad")}.get(cap) or nombre_cap(cap)


def nombre_modo(modo):
    return {"no": tr("apagado"), "privado": tr("en tu juego, con el dinero justificado"), "comun": tr("común, lo lleva el servidor")}.get(modo, modo)


def nombre_nivel(nivel):
    return {"basico": tr("básico"), "mixto": tr("mixto"), "ampliado": tr("ampliado")}.get(nivel, nivel)


def perfil(p):
    """Lo que el servidor en el que juegas dice de su contenido, o None (sin conexión, o un servidor anterior)."""
    if not getattr(p, "en_servidor", False):
        return None
    c = ((getattr(p, "sv", None) or {}).get("info") or {}).get("contenido")
    return c if isinstance(c, dict) else None


def sabe(p):
    """¿Sabe este servidor repartir el contenido por perfiles?"""
    return getattr(p, "en_servidor", False) and "contenido" in ((getattr(p, "sv", None) or {}).get("funciones") or ())


def techo(cfg, cap):
    """Lo más que quiere el jugador para esa capacidad en línea (Opciones, Jugar en línea)."""
    try:
        modo = cfg["contenido_en_linea"]
    except (KeyError, TypeError):
        return "comun"
    if modo == "basico":
        return "no"
    if modo == "a_medida":
        try:
            return "comun" if cfg["en_linea_" + cap] else "no"
        except (KeyError, TypeError):
            return "comun"
    return "comun"


# Lo que el juego sabe dejar en manos del servidor, si el servidor dice que lo arbitra (perfil["arbitra"]): dónde cae cada
# golpe entre jugadores, los destrozos de vehículos, las peleas con las bandas y el botín de los bajos fondos. Un servidor
# de la 1.8.6 no dice nada: todo eso sigue como en la 1.8.6 (los destrozos y las peleas, sin conexión).
ARBITRA = ("heridas", "destrozos", "guerra", "bajos_fondos")
# Los juegos de azar cuyas jugadas repite el servidor antes de pagar el premio (perfil["repite"]).
REPITE = ("tragaperras", "caballos")


def techo_saludo(cfg):
    """Lo que el juego dice al saludar: qué capacidades conoce, su techo y qué azar sabe jugar con la semilla del servidor.
    Lo lee un servidor de la 1.8.6 o posterior; uno anterior, no."""
    return {"v": 1, "caps": list(CAPACIDADES), "techo": {c: techo(cfg, c) for c in CAPACIDADES}, "repite": list(REPITE)}


def modo_servidor(p, cap):
    m = ((perfil(p) or {}).get("sis") or {}).get(cap, "no")
    return m if m in ORDEN else "no"


def nivel(p, cap):
    """El modo que vale ahora para una capacidad: lo más bajo entre lo que dice el servidor y lo que quiere el jugador."""
    a, b = modo_servidor(p, cap), techo(getattr(p, "cfg", None), cap)
    return a if ORDEN[a] <= ORDEN[b] else b


def entrada(p, ident):
    """La ficha de un sistema de la lista de contenido en línea (data/datos/contenido_en_linea.json), o None. Busca también
    en lo que nunca se juega en línea (nunca_en_linea), que no tiene capacidad."""
    datos = getattr(p, "datos", None) or {}
    for clave in ("contenido_en_linea", "nunca_en_linea"):
        for e in datos.get(clave) or ():
            if isinstance(e, dict) and e.get("id") == ident:
                return e
    return None


def cap_de(p, sistema):
    """La capacidad de una puerta, de una capacidad o de un sistema de la lista. None: no se juega en línea (clase F)."""
    if sistema in SISTEMAS:
        return SISTEMAS[sistema]
    if sistema in ORDEN or sistema in OLEADAS:
        return sistema
    e = entrada(p, sistema)
    if e is None or e.get("clase") == "F":
        return None
    return e.get("capacidad") if e.get("capacidad") in OLEADAS else None


def permite(p, sistema):
    """¿Se puede usar esto ahora? Sin conexión, siempre. En un servidor, según su perfil y el techo del jugador."""
    if not getattr(p, "en_servidor", False):
        return True
    cap = cap_de(p, sistema)
    return cap is not None and ORDEN[nivel(p, cap)] >= 1


def comun(p, sistema):
    """¿Lo lleva o lo arbitra el servidor? Solo en un servidor, y solo si los dos lo quieren así."""
    cap = cap_de(p, sistema)
    return bool(getattr(p, "en_servidor", False)) and cap is not None and nivel(p, cap) == "comun"


def permite_ids(p, ident):
    """Una localidad, un lugar o una misión de un mod (o de una historia de serie) que declara sus capacidades: se juega en
    línea si el servidor y el jugador tienen todas encendidas. Lo que solo dice «sin conexión» no se juega en línea nunca."""
    caps = ((getattr(p, "datos", None) or {}).get("requiere_capacidades") or {}).get(str(ident))
    return bool(caps) and all(permite(p, c) for c in caps)


def motivo(p, sistema):
    """Por qué esto no se juega aquí, en una frase entera."""
    cap = cap_de(p, sistema)
    if cap is None:
        e = entrada(p, sistema) or {}
        return tr("{nombre} no se juega en línea: {motivo}").format(nombre=e.get("nombre", sistema), motivo=e.get("motivo") or tr("es solo para jugar sin conexión."))
    nombre = nombre_cap(cap)
    if not sabe(p):
        return tr("En este servidor no está {nombre}: es de una versión anterior que no reparte lo que se juega en línea.").format(nombre=nombre)
    if modo_servidor(p, cap) == "no":
        return tr("En este servidor no está {nombre}: quien lo lleva lo tiene apagado.").format(nombre=nombre)
    if techo(getattr(p, "cfg", None), cap) == "no":
        return tr("Has apagado {nombre} para jugar en línea. Se cambia en Opciones, Jugar en línea.").format(nombre=nombre)
    return ""


def arbitra(p, que):
    """¿Arbitra el servidor esto (uno de ARBITRA)? Solo en un servidor que lo dice en su perfil."""
    return que in ((perfil(p) or {}).get("arbitra") or ())


def repite(p, juego):
    """¿Repite el servidor las jugadas de este juego de azar antes de pagar? Solo con el azar encendido para los dos."""
    return juego in ((perfil(p) or {}).get("repite") or ()) and permite(p, juego)


def juega(p, sistema, arbitro=None):
    """¿Se juega esto aquí? Sin conexión, siempre. En un servidor, si lo permite su perfil y, con arbitro, si además el
    servidor arbitra esa parte (uno de ARBITRA): lo que necesita al servidor no se juega con uno que no sabe hacerlo."""
    if not getattr(p, "en_servidor", False):
        return True
    return permite(p, sistema) and (arbitro is None or arbitra(p, arbitro))


def fuera(p, sistema, arbitro=None):
    """En un servidor, por qué esto no se juega aquí, en una frase entera; sin conexión, o si se juega, cadena vacía."""
    if juega(p, sistema, arbitro):
        return ""
    texto = motivo(p, sistema)
    if texto:
        return texto
    if permite(p, sistema):                                     # lo permite, pero el servidor no sabe arbitrarlo
        e = entrada(p, sistema) or {}
        nombre = e.get("nombre") or nombre_cap(cap_de(p, sistema))
        return tr("En este servidor no está {nombre}: es de una versión anterior que no sabe llevarlo.").format(nombre=nombre[:1].lower() + nombre[1:])
    return tr("Esto no se juega en este servidor.")


def puerta(p, sistema, arbitro=None):
    """Al entrar en algo: True si se juega aquí. Si no, lo dice con el sistema y el motivo, con el sonido de error, y
    devuelve False. Sin conexión, siempre True."""
    texto = fuera(p, sistema, arbitro)
    if not texto:
        return True
    try:
        p.app.son("error")
    except AttributeError:
        pass
    p.decir(texto, True)
    return False


def opciones_fuera(p, sistema, Opcion_, etiqueta, arbitro=None):
    """La entrada de un menú para algo que en este servidor no se juega: en vez de desaparecer, dice que no y por qué. Sin
    conexión, o si se juega, una lista vacía (quien llama pone su entrada de siempre)."""
    texto = fuera(p, sistema, arbitro)
    if not texto:
        return []
    return [Opcion_(tr("{que}: no se juega en este servidor").format(que=etiqueta), lambda: puerta(p, sistema, arbitro), ayuda=texto)]


def resumen(c):
    """El perfil de un servidor en una frase: «Ampliado: tus negocios propios, la vida diaria...». c es el perfil, o None."""
    if not isinstance(c, dict):
        return tr("Básico: lo de siempre")
    caps = [cap for cap in CAPACIDADES if (c.get("sis") or {}).get(cap) in ("privado", "comun")]
    if not caps:
        return tr("Básico: lo de siempre")
    return nombre_nivel(c.get("nivel", "mixto")).capitalize() + ": " + ", ".join(nombre_cap_corto(x) for x in caps)


def bienvenida(p):
    """Lo que se dice al entrar del contenido del servidor: nada si es el de siempre."""
    c = perfil(p)
    if c is None or c.get("nivel", "basico") == "basico":
        return ""
    return tr("Contenido en línea {nivel}: lo verás en En línea, Datos y reglas de este servidor. ").format(nivel=nombre_nivel(c.get("nivel")))


def agregado(p, que):
    """La demanda de los negocios o el precio del pescado que lleva el servidor para todos (de 0,8 a 1,2), con su capacidad
    en común; si no, 1."""
    if not comun(p, que):
        return 1.0
    try:
        return max(0.8, min(1.2, float(((perfil(p) or {}).get("agregados") or {}).get(que, 1.0))))
    except (TypeError, ValueError):
        return 1.0


def ingreso(p, fuente, n, **mas):
    """Dinero que da una mecánica privada: en un servidor que lleva la cuenta, se justifica al momento (el servidor lo
    reconoce hasta sus techos). Sin conexión, en un servidor anterior o sin economía, no hace nada. Devuelve si se ha dicho."""
    try:
        n = int(n)
    except (TypeError, ValueError):
        return False
    if n <= 0 or not sabe(p) or fuente not in FUENTES or not permite(p, FUENTES[fuente]):
        return False
    if not ((p.sv.get("info") or {}).get("economia")):
        return False
    sis = getattr(getattr(p, "sis", None), "contenido", None)
    if sis is not None:
        return sis.ingreso(fuente, n, **mas)
    return False
