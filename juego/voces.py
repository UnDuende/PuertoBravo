"""Voces grabadas para las escenas: si hay una grabación de una frase, suena en lugar de la voz sintética.

Las grabaciones van en data/voces, en WAV, OGG, FLAC o MP3. Las que trae el juego están en una subcarpeta por
historia y por idioma, como los documentos: historia_principal_es, historia_principal_en... Suenan las del idioma elegido
en Opciones (de serie, el del juego y, si una historia no lo tiene, el inglés). Una carpeta sin idioma detrás (la de un
mod, por ejemplo) vale para cualquiera.
Las del jugador van en data/voces/propias: tienen preferencia y las actualizaciones no las tocan.
Cada archivo se llama
como la misión, el número de paso y el número de frase, empezando en uno y separados por guion bajo:

    oc01_1_2.ogg      misión oc01, paso 1, frase 2

Las frases que dependen de quién sea el protagonista tienen varias grabaciones: detrás del nombre llevan una arroba
y a quién van (oc01_1_2@alex.ogg, oc01_1_2@m.ogg, oc01_1_2@alex_m.ogg). Las de un personaje hecho por el jugador
que dicen su nombre se generan en su equipo (juego/vozgen.py) y van aparte, en data/voces_generadas.

Sirve igual para las misiones del juego que para las de los mods. No hace falta grabarlas todas: las
frases sin archivo las sigue diciendo el lector de pantalla. El editor de mods escribe el guion completo
de un mod, con el nombre de archivo de cada frase, para repartirlo entre quienes vayan a grabar.
"""
from .i18n import tr
import json
import os
import re

from . import genero, registro, rutas
from . import i18n

EXT = (".ogg", ".wav", ".flac", ".mp3")
SONIDO = "_voz_escena"            # nombre interno con el que se carga la grabación que suena
_indice = {"t": None, "archivos": {}}


PROPIAS = "propias"
LISTA_PUENTE = "_lista.json"      # las voces que traía el puente, por si el juego se cierra a medias (_lista_del_puente)


def carpeta():
    """Todas las voces: las que trae el juego, en una subcarpeta por historia e idioma, y las del jugador."""
    return os.path.join(rutas.DATA, "voces")


def idioma_de_carpeta(nombre):
    """El idioma de una carpeta de voces por cómo acaba su nombre (historia_principal_en: en). None si no lo dice."""
    base, _, cod = nombre.lower().rpartition("_")
    return cod if base and cod in i18n.NOMBRES else None


def quitar_sin_idioma():
    """Hasta la 1.7.1 las voces de cada historia iban en una carpeta sin idioma (historia_principal). Ahora van con él
    (historia_principal_es): la vieja, si ya está la nueva, sobra. Devuelve cuántas carpetas ha quitado."""
    import shutil
    raiz, n = carpeta(), 0
    try:
        for d in os.listdir(raiz):
            if d.lower() != PROPIAS and idioma_de_carpeta(d) is None and os.path.isdir(os.path.join(raiz, d + "_es")):
                shutil.rmtree(os.path.join(raiz, d), ignore_errors=True)
                n += 1
    except OSError:
        pass
    return n


def carpeta_propias():
    """Donde el jugador o el autor de un mod dejan sus grabaciones. Las actualizaciones no la tocan, y ganan a las de serie."""
    return os.path.join(carpeta(), PROPIAS)


def carpeta_puente():
    """Copia de las voces del juego que viaja dentro de data/datos solo para quien actualiza desde la 1.6.0 o la 1.6.1.

    El actualizador de aquellas versiones tenía escrito que la carpeta «voces» no se toca nunca, porque entonces era solo
    del jugador. Así que no copia data/voces, y las voces nuevas no llegarían. data/datos, en cambio, sí la copia entera.
    """
    return os.path.join(rutas.DATA, "datos", "voces_puente")


def _lista_del_puente(puente):
    """{carpeta: voces que trae esta versión}, apuntado en el propio puente antes de mover nada.

    Si el juego se cierra a medias, en el puente ya solo queda una parte: sin la lista, al volver a abrirlo las voces ya
    colocadas parecerían de una versión anterior y se borrarían. Lo que haya en el puente se suma siempre a lo apuntado."""
    ruta = os.path.join(puente, LISTA_PUENTE)
    try:
        with open(ruta, encoding="utf-8") as f:
            lista = {str(k): {str(n) for n in v} for k, v in json.load(f).items()}
    except (OSError, ValueError, AttributeError, TypeError):
        lista = {}
    for base, _, nombres in os.walk(puente):
        voces = {n.lower() for n in nombres if os.path.splitext(n)[1].lower() in EXT}
        if voces:
            lista.setdefault(os.path.relpath(base, puente).lower(), set()).update(voces)
    with open(ruta + ".tmp", "w", encoding="utf-8") as f:
        json.dump({k: sorted(v) for k, v in lista.items()}, f, ensure_ascii=False)
    os.replace(ruta + ".tmp", ruta)
    return lista


def recoger_puente():
    """Al arrancar: lleva a data/voces las voces que trae esta versión y borra el puente. Devuelve cuántas ha puesto.

    Las voces del juego viajan dentro de data/datos, en la carpeta voces_puente, y es aquí donde se colocan: así llegan
    igual a una instalación nueva que a quien actualiza desde cualquier versión. Sustituyen a las de la versión anterior:
    cada grabación nueva pisa a la vieja del mismo nombre, y de las carpetas de las historias se quitan las que esta
    versión ya no trae. Las grabaciones del jugador, en la carpeta propias o sueltas, no se tocan.
    """
    import shutil
    puente = carpeta_puente()
    if not os.path.isdir(puente):
        return 0
    puestas = quitadas = 0
    try:
        lista = _lista_del_puente(puente)
        for base, _, nombres in os.walk(puente):
            rel = os.path.relpath(base, puente)
            if rel.split(os.sep)[0].lower() == PROPIAS:
                continue
            destino = os.path.join(carpeta(), rel) if rel != "." else carpeta()
            nuevas = lista.get(rel.lower())
            if not nuevas:
                continue
            os.makedirs(destino, exist_ok=True)
            if rel != ".":                                   # la carpeta de una historia: fuera lo que ya no viene
                for n in os.listdir(destino):
                    if os.path.splitext(n)[1].lower() in EXT and n.lower() not in nuevas and os.path.isfile(os.path.join(destino, n)):
                        os.remove(os.path.join(destino, n))
                        quitadas += 1
            for n in nombres:
                if os.path.splitext(n)[1].lower() in EXT:
                    os.replace(os.path.join(base, n), os.path.join(destino, n))
                    puestas += 1
        shutil.rmtree(puente, ignore_errors=True)
        quitadas += quitar_sin_idioma()
    except OSError:
        registro.excepcion("voces", "No se pudieron recoger las voces de la actualización")
        return puestas
    if puestas:
        registro.info("voces", "Voces de esta versión colocadas", cuantas=puestas, quitadas=quitadas)
    refrescar()
    return puestas


def limpiar_antigua():
    """Hasta la 1.6.1 las voces del juego iban en data/voces_serie. Ya no se usa: si queda de una versión anterior, se borra."""
    vieja = os.path.join(rutas.DATA, "voces_serie")
    if os.path.isdir(vieja):
        import shutil
        shutil.rmtree(vieja, ignore_errors=True)
        registro.info("voces", "Borrada la carpeta de voces de una versión anterior")
        return True
    return False


def nombre(mision, paso, frase):
    """Nombre de archivo, sin extensión, de una frase: los números empiezan en uno."""
    return f"{mision}_{paso + 1}_{frase + 1}"


# El idioma de las voces grabadas (1.8.3): «auto» es el del juego y, si una historia no lo tiene grabado, el inglés; o
# uno fijo de los que haya. Cada historia (o mod) va por su cuenta: si no tiene el elegido, el siguiente que tenga entre
# el del juego, el inglés y el español. El texto que se lee y sale en braille sigue en el idioma del juego.
AUTO = "auto"
ORDEN_RESERVA = ("en", "es")
_cfg = {"ref": None}


def usar_config(cfg):
    """El juego le da sus opciones al arrancar: de ahí sale el idioma elegido para las voces."""
    _cfg["ref"] = cfg
    refrescar()


def eleccion():
    """El idioma elegido para las voces grabadas: «auto» o un código (es, en, pl...)."""
    cfg = _cfg["ref"]
    try:
        v = cfg["voces_idioma"] if cfg is not None else AUTO
    except (KeyError, TypeError):
        v = AUTO
    return v if isinstance(v, str) and v else AUTO


def orden_idiomas(elegido=None, juego=None):
    """En qué orden se buscan las voces de una historia: el elegido (si no es automático), el del juego, inglés, español."""
    elegido = eleccion() if elegido is None else elegido
    juego = juego or i18n.actual()
    out = []
    for c in ([elegido] if elegido != AUTO else []) + [juego] + list(ORDEN_RESERVA):
        if c and c not in out:
            out.append(c)
    return out


def _historias():
    """{historia: {idiomas grabados}} de las carpetas de serie: historia_principal_es, historia_principal_en..."""
    raiz, out = carpeta(), {}
    try:
        nombres = os.listdir(raiz)
    except OSError:
        return out
    for d in nombres:
        if d.lower() == PROPIAS or not os.path.isdir(os.path.join(raiz, d)):
            continue
        cod = idioma_de_carpeta(d)
        if cod:
            out.setdefault(d.lower().rpartition("_")[0], set()).add(cod)
    return out


def idiomas_grabados():
    """Los idiomas en que hay alguna historia grabada: primero el español y el inglés, luego los demás."""
    todos = set()
    for cods in _historias().values():
        todos |= cods
    return sorted(todos, key=lambda c: (c not in ("es", "en"), c != "es", c))


def idioma_de_historia(historia, elegido=None, juego=None):
    """El idioma en que suenan las voces de una historia (o mod): el primero de orden_idiomas que tenga. None si ninguno."""
    cods = _historias().get(str(historia).lower(), set())
    return next((c for c in orden_idiomas(elegido, juego) if c in cods), None)


def _archivos():
    raiz_voces = carpeta()
    if not os.path.isdir(raiz_voces):
        return {}
    idioma = i18n.actual()
    orden_ = tuple(orden_idiomas(juego=idioma))
    elegidos = {h: next((c for c in orden_ if c in cods), None) for h, cods in _historias().items()}

    def del_idioma(base):                                    # cada historia, en el idioma que le toca
        rel = os.path.relpath(base, raiz_voces)
        if rel == ".":
            return True
        primera = rel.split(os.sep)[0]
        cod = idioma_de_carpeta(primera)
        return cod is None or elegidos.get(primera.lower().rpartition("_")[0]) == cod
    bases = [(base, nombres) for base, _, nombres in os.walk(raiz_voces) if del_idioma(base)]
    marca = (carpeta_propias(), idioma, orden_, max(os.path.getmtime(base) for base, _ in bases))
    if _indice["t"] != marca:
        _indice["t"], _indice["archivos"] = marca, {}
        propias = os.path.normcase(carpeta_propias())

        def orden(par):                                      # primero las del jugador, luego las sueltas, luego las de serie
            b = os.path.normcase(par[0])
            return (0 if b.startswith(propias) else 1 if b == os.path.normcase(raiz_voces) else 2, b)
        for base, nombres in sorted(bases, key=orden):
            for n in sorted(nombres):
                raiz, ext = os.path.splitext(n)
                if ext.lower() in EXT:
                    _indice["archivos"].setdefault(raiz.lower(), os.path.join(base, n))
    return _indice["archivos"]


def refrescar():
    _indice["t"] = None


def buscar(mision, paso, frase, forma=""):
    return _archivos().get((nombre(mision, paso, frase) + forma).lower())


# Las frases que dependen de quién sea el protagonista se graban en varias formas. El nombre del archivo lleva detrás:
#   nada          la de siempre: Dani, en masculino
#   @alex         le llaman por otro nombre
#   @m            le hablan en femenino
#   @alex_m       depende de las dos cosas, o la dice el propio protagonista con su voz
PROTA = tr("Dani")                                           # con este nombre figuran en los datos las frases del protagonista
PERSONAJES = ("dani", "alex", "sam", "cris")         # los que tienen sus frases grabadas
_DANI = re.compile(r"\bDani\b")


def depende(quien, texto):
    """De qué depende cómo hay que decir una frase: (dice su nombre, cambia con el género, la dice el protagonista).
    `texto` es la frase en el idioma en que está grabada (texto_grabado)."""
    return bool(_DANI.search(texto)), bool(genero._MARCA.search(texto)), quien == PROTA or (not i18n.es_origen() and i18n.original(quien) == "Dani")


def idioma_de_ruta(ruta):
    """El idioma de la carpeta de historia de una grabación (historia_principal_en: en). None si no lo dice."""
    rel = os.path.relpath(ruta, carpeta())
    return idioma_de_carpeta(rel.split(os.sep)[0]) if not rel.startswith("..") else None


def texto_grabado(texto, cod):
    """La frase de los datos (en el idioma del juego) en el idioma en que está grabada: así se sabe si la grabación de
    ese idioma cambia con el nombre o con el género del protagonista."""
    if not cod or cod == i18n.actual() or not isinstance(texto, str):
        return texto
    es_texto = i18n.original(texto)
    return es_texto if cod == i18n.ORIGEN else i18n.en_idioma(es_texto, cod)


def forma(quien, texto, personaje="dani", gen="h", voz="dani"):
    """Lo que lleva detrás el archivo de esta frase para este protagonista. None si no puede venir grabada: a un personaje
    hecho por el jugador, las frases que dicen su nombre hay que generárselas."""
    nombra, cambia, prota = depende(quien, texto)
    propio = personaje not in PERSONAJES
    if propio and nombra:
        return None
    if prota or (nombra and cambia):
        p = (voz if voz in PERSONAJES else "dani") if propio else personaje     # el personaje propio habla con la voz que eligió
        return "" if (p, gen) == ("dani", "h") else f"@{p}_{gen}"
    if nombra:
        return "" if personaje == "dani" else f"@{personaje}"
    if cambia:
        return "" if gen == "h" else "@m"
    return ""


def formas(quien, texto):
    """Todas las formas en que se graba una frase para los personajes de la lista: [(lo que lleva detrás, personaje, género)]."""
    vistas, out = set(), []
    for p in PERSONAJES:
        for g in genero.GENEROS:
            f = forma(quien, texto, p, g)
            if f not in vistas:
                vistas.add(f)
                out.append((f, p, g))
    return out


def de_dialogo(mision, paso, lineas, j, escena=None):
    """La grabación de cada frase de un paso de diálogo para este protagonista (None donde no hay). None si no hay ninguna.
    Con el reparto de la misión (`escena`, reparto.Escena), las frases que no dependen de quien juega tienen una sola
    grabación: las de un protagonista fijo o un narrador, y las de los papeles que no le nombran ni cambian con su trato."""
    lista, generadas = [], None
    for n, linea in enumerate(lineas):
        quien, texto = (linea.get("quien"), linea.get("texto")) if isinstance(linea, dict) else (linea[0], linea[1])
        base = buscar(mision, paso, n)                       # la grabación de serie dice en qué idioma suena esta historia
        texto = texto_grabado(texto, idioma_de_ruta(base) if base else None)
        mira = (quien, texto) if escena is None else escena.para_forma(quien, texto)
        f = "" if mira is None else forma(mira[0], mira[1], j.personaje, j.genero, getattr(j, "voz", "dani"))
        if f is not None:
            lista.append(buscar(mision, paso, n, f))
            continue
        if generadas is None:                                # las de su nombre: las que se le hayan generado ya
            from . import vozgen
            generadas = vozgen.Personaje.de_jugador(j).carpeta()
        ruta = os.path.join(generadas, nombre(mision, paso, n) + ".ogg")
        lista.append(ruta if os.path.exists(ruta) and os.path.exists(ruta + ".txt") else None)
    return lista if any(lista) else None


def de_paso(mision, paso, cuantas):
    """Lista con la grabación de cada frase de un paso de diálogo (None donde no hay). None si no hay ninguna."""
    lista = [buscar(mision, paso, k) for k in range(cuantas)]
    return lista if any(lista) else None


def idioma_de_ruta(ruta):
    """El idioma de una grabación por la carpeta en que está (historia_principal_en/oc01_1_2.ogg: en). None si no lo dice."""
    try:
        return idioma_de_carpeta(os.path.basename(os.path.dirname(str(ruta))))
    except Exception:
        return None


def leer_subtitulo(cfg, ruta):
    """¿Lee tu lector también el texto de una frase que suena grabada? (1.8.4, foro: oír el doblaje en un idioma y el texto
    en el tuyo). Según la opción «Con las voces grabadas, que tu lector lea también el texto»: no, como antes; solo cuando la
    voz va en otro idioma que el del juego; o siempre."""
    try:
        modo = cfg["voces_subtitulos"]
    except (KeyError, TypeError):
        return False
    if modo == "siempre":
        return True
    if modo != "otro_idioma":
        return False
    cod = idioma_de_ruta(ruta)
    return cod is not None and cod != i18n.actual()


def sonar(app, ruta):
    """Reproduce una grabación por el canal de la interfaz. Devuelve el canal, o None si no se pudo leer."""
    from .sintesis import leer_audio
    try:
        datos = leer_audio(ruta, mono=False, maximo=180)          # una frase no dura tres minutos: si el archivo es enorme, se corta
        if datos.ndim == 1:
            datos = datos.reshape(-1)
    except Exception as e:
        registro.una_vez("voces", "Una voz grabada no se pudo leer", error=type(e).__name__)
        return None
    app.mez.registrar(SONIDO, datos)
    return app.mez.sonar(SONIDO, cat="interfaz")


def _guion_reparto(escena):
    """Las líneas del guion que presentan el reparto de una misión: cada papel con su nombre, su trato y quién lo graba."""
    papeles, vista = escena.papeles, escena.vista
    if not papeles and vista == "jugador":
        return []
    out = [tr("Protagonista: quien juega.") if vista == "jugador" else tr("La cuenta un narrador.") if vista == "narrador"
           else tr("Protagonista fijo: {nombre}.").format(nombre=papeles[vista].get("nombre", vista))]
    for p in papeles.values():
        actor = tr(", lo graba {actor}").format(actor=p["actor"]) if p.get("actor") else ""
        out.append(tr("  {rol}: {nombre}, {trato}{actor}.").format(rol=p["rol"], nombre=f"{p.get('nombre', '')} {p.get('apellido', '')}".strip(),
                                                                trato=genero.NOMBRES[p["genero"]], actor=actor))
    return out + [""]


def guion(misiones, titulo="", existentes=None):
    """Texto del guion de grabación de unas misiones: cada frase con quién la dice y cómo se llama su archivo."""
    existentes = _archivos() if existentes is None else existentes
    lineas = [tr('Guion de voces{v}').format(v=(': ' + titulo if titulo else '')), "",
              tr("Graba cada frase en un archivo aparte, en WAV, OGG, FLAC o MP3, con el nombre que se indica,"),
              tr("y deja los archivos en la carpeta data, voces del juego. Las frases sin archivo las dice el lector de pantalla."),
              tr("Las frases marcadas con la palabra GRABADA ya tienen archivo."),
              tr("El archivo sin nada detrás es para el protagonista Dani en masculino. Las frases que le nombran, que cambian"),
              tr("si es hombre o mujer, o que dice él mismo, tienen más formas: se indican debajo de cada una."), ""]
    from . import reparto                                    # reparto importa este módulo en su cabecera
    total = hechas = 0
    personajes = {}
    for m in misiones:
        cab = False
        for k, paso in enumerate(m.get("pasos", [])):
            if paso.get("tipo") != "dialogo":
                continue
            escena = reparto.Escena(m, paso) if reparto.declara(m, paso) else None
            for n, linea in enumerate(paso.get("lineas", [])):
                quien, texto = (linea.get("quien"), linea.get("texto")) if isinstance(linea, dict) else (linea[0], linea[1])
                crudo = texto
                if escena is not None:                       # con reparto: con los nombres de sus papeles, como se oye
                    quien, texto = escena.quien(quien), escena.texto(texto)
                texto = genero.resolver(texto, "h")              # las voces se graban para el protagonista en masculino
                if not cab:
                    lineas += [tr('Misión {get}: {get2}').format(get=(m.get('id')), get2=(m.get('titulo', ''))), ""]
                    lineas += _guion_reparto(reparto.Escena(m))
                    cab = True
                arch = nombre(m.get("id"), k, n)
                hecha = arch.lower() in existentes
                total += 1
                hechas += hecha
                personajes[quien] = personajes.get(quien, 0) + 1
                lineas += [f"{arch}{tr('  GRABADA') if hecha else ''}", f"{quien}: {texto}"]
                mira = (linea.get("quien") if isinstance(linea, dict) else linea[0], crudo)
                mira = mira if escena is None else escena.para_forma(*mira)
                otras = [x for x in formas(*mira) if x[0]] if mira is not None else []
                if otras:                                        # cambia según quién sea el protagonista: sus otras formas
                    lineas.append(tr("  Esta frase cambia con el protagonista. Para que suene con todos, grábala también así:"))
                    for suf, pj, g in otras:
                        hecha2 = (arch + suf).lower() in existentes
                        lineas.append(tr('  {arch}{suf}{v}: con {capitalize}, {v2}').format(arch=(arch), suf=(suf), v=(tr('  GRABADA') if hecha2 else ''), capitalize=(pj.capitalize()), v2=(genero.NOMBRES[g])))
                lineas.append("")
    lineas += [tr('Total: {total} frases, {hechas} grabadas.').format(total=(total), hechas=(hechas)), "",
               tr("Frases por personaje: ") + ", ".join(f"{q} {c}" for q, c in sorted(personajes.items(), key=lambda x: -x[1])) + "."]
    return "\n".join(lineas) + "\n"
