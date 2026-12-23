"""De serie, cambiada o nueva: lo que dice cada opción de Opciones (foro, 1.8.8).

- Al cargar las opciones, config.py apunta en «opciones_nuevas» las que no estaban en el archivo guardado por la versión
  que jugabas antes: esas son las nuevas de esta versión, hasta la siguiente.
- marcar(app, o, clave) apunta en una opción qué clave cambia y hace que diga al final, según «opciones_marcas», si es
  nueva, si la tienes cambiada o si está de serie; su ayuda F1 lo dice siempre, con el valor de serie si la has cambiado.
  Lo usan el menú de Opciones (marcar_registro, con todas las de sus secciones) y los menús propios que cuelgan de él
  (Actualizaciones, Mando, Lo que juegas en línea a tu medida...).
- contiene(o, claves) apunta en la opción que abre uno de esos menús propios qué opciones hay dentro: así «Opciones nuevas
  de esta versión» (asistente.py) encuentra también las nuevas que no están en una sección.
"""
from .config import POR_DEFECTO, PRIVADAS
from .i18n import tr

# Las opciones de los menús propios que cuelgan de Opciones (contiene): qué hay dentro de cada uno.
EN_TECLAS_Y_MANDO = ("teclas", "teclas_menus", "mando_vibracion", "vibracion_fuerza", "mando_textos", "mando_nombres")
EN_IA = ("ia_activa", "ia_acciones", "ia_local_arranque")
EN_ACTUALIZACIONES = ("act_auto", "act_instalar_solo", "act_al_reabrir", "act_descarga", "act_musica_radio", "act_fuente", "comp_auto", "comp_instalar_solo")
EN_REGISTRO = ("informe_tras_fallo", "entrada_compatible")


def opcion(lista_p):
    """La opción de Opciones que elige qué se dice al final de cada una."""
    return lista_p("opciones_marcas", tr("Decir en cada opción si es nueva o está cambiada"),
                   {"nuevas": tr("solo las nuevas de esta versión"), "cambiadas": tr("las nuevas y las que has cambiado"),
                    "todas": tr("todas: nueva, cambiada o de serie"), "no": tr("no, nunca")},
                   tr("Lo que se dice al final de cada opción, después de su valor. Con solo las nuevas, que es lo de serie, las opciones que no había en la versión "
                      "que jugabas antes terminan en «nueva», y cada sección dice cuántas nuevas tiene; así las encuentras sin recorrerlo todo. Con las nuevas y las que has cambiado, "
                      "además terminan en «cambiada» las que no tienes como vienen de serie. Con todas, cada opción dice «nueva», «cambiada» o «de serie». Con no, nunca se dice. "
                      "Se diga o no, F1 en cada opción dice siempre si la tienes de serie y, si la has cambiado, cuál es la de serie. "
                      "Las nuevas están también juntas en «Opciones nuevas de esta versión», y las tuyas en «Lo que has cambiado». Cámbialo con las flechas izquierda y derecha."))


def cuenta(k):
    """¿Es una preferencia que se puede decir de serie o cambiada?"""
    return k in POR_DEFECTO and k not in PRIVADAS


def de_serie(cfg, k):
    return cfg[k] == POR_DEFECTO[k]


def nuevas(cfg):
    return [k for k in cfg["opciones_nuevas"] if cuenta(k)]


def es_nueva(cfg, k):
    return k in cfg["opciones_nuevas"]


def marca(cfg, k):
    """Lo que se dice al final de la opción, según «opciones_marcas»: « (nueva)», « (cambiada)», « (de serie)»..."""
    modo = cfg["opciones_marcas"]
    if modo == "no" or not cuenta(k):
        return ""
    nueva = es_nueva(cfg, k)
    serie = de_serie(cfg, k)
    if modo == "nuevas":
        return tr(" (nueva)") if nueva else ""
    if modo == "cambiadas" and serie:
        return tr(" (nueva)") if nueva else ""
    if nueva:
        return tr(" (nueva, de serie)") if serie else tr(" (nueva, cambiada)")
    return tr(" (de serie)") if serie else tr(" (cambiada)")


def _valor(texto, nombre):
    """Solo el valor de lo que dice una opción: «Volumen general: 80 por ciento» da «80 por ciento»."""
    texto = texto.replace(tr(" (ahora sin efecto)"), "")
    if nombre and texto.startswith(nombre + ": "):
        return texto[len(nombre) + 2:]
    return texto.split(": ", 1)[1] if ": " in texto else texto


def texto_de_serie(cfg, o, original, k):
    """Lo que diría la opción con su valor de serie, sin cambiar nada."""
    antes = cfg.v[k]
    try:
        cfg.v[k] = _copia(POR_DEFECTO[k])
        t = original() if callable(original) else original
    finally:
        cfg.v[k] = antes
    return _valor(t, getattr(o, "nombre", None))


def _copia(v):
    return dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v


def ayuda_extra(cfg, o, original, k):
    """La frase de F1: si está de serie o cuál es la de serie, y si es nueva."""
    if de_serie(cfg, k):
        frase = tr("Ahora la tienes como viene de serie.")
    else:
        frase = tr("La tienes cambiada; de serie es: {serie}.").format(serie=texto_de_serie(cfg, o, original, k))
    if es_nueva(cfg, k):
        frase += " " + tr("Es nueva en esta versión del juego.")
    return frase


def marcar(app, o, clave):
    """Apunta la clave en la opción y le pone su marca al final y su frase en F1. Devuelve la opción."""
    o.clave = clave
    if not cuenta(clave) or getattr(o, "_marcada_serie", False):
        return o
    o._marcada_serie = True
    cfg = app.cfg
    original, ayuda = o._texto, o._ayuda

    def texto():
        t = original() if callable(original) else original
        return t + marca(cfg, clave)

    def explica():
        base = ayuda() if callable(ayuda) else (ayuda or "")
        return (base + " " + ayuda_extra(cfg, o, original, clave)).strip()
    o._texto = texto
    o.ayuda = explica
    return o


def contiene(o, claves):
    """Apunta en la opción que abre un menú propio las claves de las opciones que hay dentro."""
    o.contiene = tuple(claves)
    return o


def nombre(o):
    """Lo que dice una sección o un menú propio, sin «(2 opciones nuevas)»."""
    sin = getattr(o, "texto_sin_marca", None)
    return sin() if sin else o.texto


def marcar_registro(app, reg):
    """Todas las opciones del menú de Opciones con su marca, y cada sección dice cuántas nuevas tiene."""
    cfg = app.cfg
    for o, _ in reg.todas():
        k = getattr(o, "clave", None)
        if k:
            marcar(app, o, k)
        hijas = getattr(o, "hijas", None)
        claves = [getattr(h, "clave", None) for h in hijas or ()] + list(getattr(o, "contiene", ()))
        if claves:
            _marcar_entrada(cfg, o, tuple(c for c in claves if c))


def _marcar_entrada(cfg, o, claves):
    """«Voz (2 opciones nuevas)»: una sección o un menú propio con opciones nuevas lo dice al final."""
    original = o._texto
    o.texto_sin_marca = lambda: original() if callable(original) else original

    def texto():
        t = original() if callable(original) else original
        if cfg["opciones_marcas"] == "no":
            return t
        n = len({k for k in claves if es_nueva(cfg, k) and cuenta(k)})
        if not n:
            return t
        return (tr("{t} (una opción nueva)") if n == 1 else tr("{t} ({n} opciones nuevas)")).format(t=t, n=n)
    o._texto = texto
