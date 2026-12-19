"""Las partidas guardadas: las ranuras, guardar, cargar, lo que se hace con cada una (nota, copia, exportar, borrar),
importar y la partida más.

Sale de juego/menus_juego.py (issue 102, 1.8.5). menus_juego lo vuelve a importar: todo se llama como antes."""
from .i18n import tr
import os
import random
import re
import shutil
import time
import zlib
from . import cifrado, ficha_mod, formato, guardar_escaso, opciones_dep, recuperado, rutas
from . import ficha_partida as FP, partidas_exportar as PE
from .menus import EntradaTexto, Menu, Opcion
from . import registro


NUMERADAS = [str(n) for n in range(1, 11)]                # las ranuras de las partidas, una por partida: diez de serie (poner_ranuras)


RANURAS = ["auto", "rapido"] + NUMERADAS                  # «auto» y «rapido», los archivos compartidos de antes de la 1.7.4


NOMBRE_RANURA = {"auto": tr("Guardado automático"), "rapido": tr("Guardado rápido")}
RANURAS_MAX = 99                                          # el número más alto de ranura que se busca en la carpeta


def poner_ranuras(cfg):
    """Pone cuántas ranuras hay según la opción «ranuras_partidas». Si con menos ranuras quedaría fuera alguna con partida,
    llega hasta ella: una partida guardada nunca desaparece de los menús por bajar la opción. NUMERADAS y RANURAS cambian
    en su sitio, así que quien las importó ve las de ahora."""
    try:
        n = max(1, min(RANURAS_MAX, int(cfg["ranuras_partidas"])))
    except (KeyError, TypeError, ValueError):
        n = 10
    patron = re.compile(r"partida_(\d{1,2})(?:\.json|\.pbs)", re.I)
    for carpeta in (rutas.data(CARPETA), rutas.data(CARPETA, ANTERIORES)):
        try:
            nombres = os.listdir(carpeta)
        except OSError:
            continue
        for x in nombres:
            m = patron.match(x)
            if m:
                n = max(n, int(m.group(1)))
    nuevas = [str(i) for i in range(1, n + 1)]
    if nuevas != NUMERADAS:
        NUMERADAS[:] = nuevas
        RANURAS[:] = ["auto", "rapido"] + nuevas
    return NUMERADAS


# ====================================================================== guardado
# Desde la 1.7.4 la ranura es la partida (Opciones, Partidas guardadas): cada partida recuerda en qué ranura está y quién
# es (id_partida), y el guardado automático, el rápido, el de un cierre inesperado y el de antes de actualizar van a esa
# ranura, nunca a la de otra partida. Antes de escribir encima, lo que había se aparta a data/partidas/anteriores, para
# poder volver a ello desde Cargar partida. Una partida que aún no tiene ranura toma la primera libre al guardarse; si no
# queda ninguna, usa los archivos compartidos de siempre. Con la opción apagada, todo va como antes.
CARPETA = "partidas"                   # solo aquí: las pruebas la cambian en menus_partidas (issue 102); menus_juego no la tiene


ANTERIORES = "anteriores"


def _archivo(ranura, ext=None, anterior=False):
    """Archivo de una ranura. En el juego compilado las partidas van protegidas y con extensión propia."""
    ext = ext or (rutas.EXT_PARTIDA if cifrado.COMPILADO else ".json")
    carpeta = rutas.carpeta_data(CARPETA)
    if anterior:
        carpeta = os.path.join(carpeta, ANTERIORES)
    return os.path.join(carpeta, f"partida_{ranura}{ext}")


def _archivos_validos(ranura, anterior=False):
    """Los archivos de una ranura que el juego acepta. En el juego compilado solo valen las partidas protegidas:
    una partida legible, escrita o retocada a mano, no se carga."""
    posibles = [r for r in (_archivo(ranura, rutas.EXT_PARTIDA, anterior), _archivo(ranura, ".json", anterior)) if os.path.exists(r)]
    if cifrado.COMPILADO:
        posibles = [r for r in posibles if cifrado.esta_cifrado(r)]
    return posibles


VACIA, DANADA, BUENA = "vacia", "danada", "buena"


def estado_ranura(ranura, anterior=False):
    """(estado, partida) de una ranura o de su copia anterior. El estado es VACIA (no hay archivo), DANADA (hay archivo, pero
    no se puede leer, está manipulado o, en el juego compilado, no está protegido) o BUENA. Una ranura dañada no es una
    ranura libre: nunca se elige para otra partida ni se aparta como copia anterior (issue 119, B2)."""
    hay = [r for r in (_archivo(ranura, rutas.EXT_PARTIDA, anterior), _archivo(ranura, ".json", anterior)) if os.path.exists(r)]
    if not hay:
        return VACIA, None
    for ruta in sorted(_archivos_validos(ranura, anterior), key=os.path.getmtime, reverse=True):
        try:
            d = cifrado.leer_json(ruta)
        except (OSError, ValueError, zlib.error) as e:
            registro.una_vez("partidas", "Ranura que no se puede leer", ranura=ranura, anterior=anterior, error=type(e).__name__)
            continue
        if isinstance(d, dict):
            return BUENA, d
        registro.una_vez("partidas", "Ranura con un contenido que no es una partida", ranura=ranura, anterior=anterior)
    return DANADA, None


def leer_ranura(ranura, anterior=False):
    """Lee la ranura, o su copia anterior: la partida, o None si está vacía o dañada (para saber cuál, estado_ranura).
    En el código fuente, si hay una partida con cada extensión, vale la más reciente."""
    return estado_ranura(ranura, anterior)[1]


def ranura_libre(ranura):
    """Libre de verdad: sin ningún archivo. Una ranura dañada no está libre."""
    return estado_ranura(ranura)[0] == VACIA


def _apartar_anterior(ranura):
    """Antes de escribir encima de una ranura, lo que había pasa a ser su copia anterior. Si lo que había está dañado, la
    copia anterior buena no se toca y el archivo dañado se guarda aparte, con «.danada» al final, por si se puede rescatar."""
    estado, _ = estado_ranura(ranura)
    if estado == VACIA:
        return
    if estado == DANADA:
        for ruta in (_archivo(ranura, rutas.EXT_PARTIDA), _archivo(ranura, ".json")):
            if os.path.exists(ruta):
                try:
                    shutil.copy2(ruta, ruta + ".danada")
                except OSError:
                    registro.excepcion("partidas", "No se pudo apartar una ranura dañada", ranura=ranura)
        return
    origen = max(_archivos_validos(ranura), key=os.path.getmtime)
    destino = _archivo(ranura, os.path.splitext(origen)[1], anterior=True)
    try:
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        for viejo in _archivos_validos(ranura, anterior=True):
            os.remove(viejo)
        shutil.copy2(origen, destino)
    except OSError:
        registro.excepcion("partidas", "No se pudo hacer la copia anterior de una ranura", ranura=ranura)   # se guarda igual


def id_partida(p):
    """Quién es esta partida: se crea al guardarla por primera vez y viaja con ella en cada guardado."""
    if not getattr(p, "id_partida", None):
        p.id_partida = "%016x" % random.getrandbits(64)
    return p.id_partida


def escribir_ranura(p, ranura):
    if getattr(p, "en_servidor", False):                 # en un servidor, el personaje se guarda en el servidor
        return p.sv_guardar(ya=True)
    d = p.sis.suenos_noche.real_para_guardar() or p.a_dict()      # soñando, se guarda la partida de verdad (suenos_noche.py)
    d["fecha"] = time.strftime("%d/%m/%Y %H:%M")
    d["resumen"] = tr('{len} misiones, {dinero} euros, día {dia}').format(len=len(d.get("completadas") or []), dinero=d["jugador"].get("dinero", 0), dia=d.get("dia", p.dia)) + (tr(", con trucos") if p.trucos_marcada() else "")
    d["id_partida"] = id_partida(p)
    d["opciones_juego"] = opciones_dep.foto(p.cfg)           # las opciones de juego con las que se guarda (1.8.3)
    d["mods"] = ficha_mod.para_guardar()                     # y los mods con que se juega: al cargarla, se dice si falta alguno
    ranura = str(ranura)
    if ranura in NUMERADAS:
        d["ranura"] = ranura
        _apartar_anterior(ranura)
    try:
        cifrado.escribir_json(_archivo(ranura), d)          # en el juego compilado la partida queda protegida
    except OSError:
        return False
    if ranura in NUMERADAS:
        p.ranura = ranura                                # desde ahora, esta partida es la de esta ranura
    p.opciones_guardadas = dict(d["opciones_juego"])     # lo guardado ya lleva las opciones de ahora (1.8.3)
    return True


def por_ranura(app):
    return bool(app.cfg["guardado_por_ranura"])


def _libre_o_nuestra(p, r):
    estado, d = estado_ranura(r)
    if estado == DANADA:                                 # dañada: no se sabe de quién es, así que no se pisa (issue 119, B2)
        return False
    # libre, de esta misma partida, o de antes de la 1.7.4 (sin identidad): si la cargaste de ahí, es tuya
    return d is None or not d.get("id_partida") or d.get("id_partida") == getattr(p, "id_partida", None)


def ranura_para(p, compartida, callar=False):
    """Dónde va un guardado automático o rápido. Con la opción de serie, a la ranura de esta partida; si aún no tiene, o
    en la suya ya hay otra partida, a la primera libre; y si no queda ninguna, al archivo compartido de siempre."""
    if not por_ranura(p.app):
        return compartida
    poner_ranuras(p.app.cfg)
    r = getattr(p, "ranura", None)
    if r in NUMERADAS and _libre_o_nuestra(p, r):
        return r
    libre = next((x for x in NUMERADAS if ranura_libre(x)), None)
    if libre is not None:
        if not callar:
            p.decir(tr('Esta partida se guarda desde ahora en la ranura {r}.').format(r=libre))
        return libre
    if not callar and not getattr(p, "aviso_sin_ranura", False):
        p.aviso_sin_ranura = True
        p.decir(tr("No queda ninguna ranura libre: el guardado automático y el rápido de esta partida van a sus archivos de siempre hasta que la guardes en una ranura."))
    return compartida


def guardar_por_si_acaso(p, motivo="fallo"):
    """El guardado de un cierre inesperado y el de antes de actualizar. Desde la 1.8.3, de serie, va aparte («Recuperado tras
    un cierre», recuperado.py) y no pisa la ranura: devuelve "aparte". Con esa opción apagada, o en un servidor, como antes:
    a la ranura de la partida, con su copia anterior."""
    if recuperado.activo(p.app) and not getattr(p, "en_servidor", False):
        return "aparte" if recuperado.guardar(p, motivo) else False
    return escribir_ranura(p, ranura_para(p, "auto", callar=True))


def jugado_txt(seg):
    """El tiempo jugado, en una frase entera."""
    minutos = int(seg) // 60
    h, m = divmod(minutos, 60)
    if h == 0:
        return (tr("Jugada menos de un minuto") if m < 1 else tr("Jugado 1 minuto") if m == 1 else tr("Jugados {m} minutos").format(m=m))
    if m == 0:
        return tr("Jugada 1 hora") if h == 1 else tr("Jugadas {h} horas").format(h=h)
    if h == 1:
        return tr("Jugada 1 hora y 1 minuto") if m == 1 else tr("Jugada 1 hora y {m} minutos").format(m=m)
    return tr("Jugadas {h} horas y 1 minuto").format(h=h) if m == 1 else tr("Jugadas {h} horas y {m} minutos").format(h=h, m=m)


def describir(d):
    """Lo que se dice de una partida guardada: su nota, quién es, el día, el dinero, las misiones, dónde está, cuánto se ha
    jugado y cuándo se guardó. Se calcula de la partida, no del resumen que se escribió al guardarla: sale en el idioma de
    ahora y con la moneda de ahora."""
    j = d.get("jugador") if isinstance(d.get("jugador"), dict) else {}
    partes = []
    nota = FP.nota(j)
    if nota:
        partes.append(tr("«{nota}»").format(nota=nota))
    quien = " ".join(str(j.get(k)) for k in ("nombre", "apellido") if isinstance(j.get(k), str) and j.get(k).strip())
    if quien:
        partes.append(quien)
    dia = d.get("dia")
    if isinstance(dia, (int, float)) and not isinstance(dia, bool):
        partes.append(tr("día {dia}").format(dia=int(dia)))
    dinero = j.get("dinero", 0) if isinstance(j.get("dinero", 0), (int, float)) else 0
    banco = j.get("banco", 0) if isinstance(j.get("banco", 0), (int, float)) else 0
    partes.append(tr("{dinero} encima y {banco} en el banco").format(dinero=formato.euros(dinero), banco=formato.euros(banco)) if banco
                  else tr("{dinero} encima").format(dinero=formato.euros(dinero)))
    n = len(d.get("completadas") or []) if isinstance(d.get("completadas") or [], list) else 0
    partes.append(tr("ninguna misión hecha") if n == 0 else tr("1 misión hecha") if n == 1 else tr("{n} misiones hechas").format(n=n))
    trucos = j.get("trucos")
    if isinstance(trucos, dict) and trucos.get("marcada"):
        partes.append(tr("con trucos"))
    if isinstance(d.get("lugar"), str) and d.get("lugar"):
        partes.append(d["lugar"])
    seg = FP.segundos(j)
    if seg:
        partes.append(jugado_txt(seg))
    if isinstance(d.get("fecha"), str) and d.get("fecha"):
        partes.append(tr("Guardada el {fecha}").format(fecha=d["fecha"]))
    return ". ".join(partes)


def nombre_ranura(ranura, p=None, anterior=False):
    """Cómo se llama una ranura en los menús: «Ranura 3», «Ranura 3, la de esta partida», «Copia anterior de la ranura 3»;
    los archivos compartidos de antes dicen que no ocupan ninguna ranura tuya."""
    if anterior:
        return tr('Copia anterior de la ranura {ranura}').format(ranura=ranura)
    if ranura in NOMBRE_RANURA:
        return tr('{nombre}, aparte de tus ranuras').format(nombre=NOMBRE_RANURA[ranura])
    nombre = tr('Ranura {ranura}').format(ranura=ranura)
    if p is not None and getattr(p, "ranura", None) == ranura:
        nombre = tr('{nombre}, la de esta partida').format(nombre=nombre)
    return nombre


def texto_ranura(ranura, p=None, anterior=False):
    estado, d = estado_ranura(ranura, anterior)
    nombre = nombre_ranura(ranura, p, anterior)
    if estado == DANADA:
        if not anterior and leer_ranura(ranura, anterior=True) is not None:
            return tr('{nombre}: dañada, no se puede leer. Su copia anterior está al final de Cargar partida').format(nombre=nombre)
        return tr('{nombre}: dañada, no se puede leer').format(nombre=nombre)
    if not d:
        return tr('{nombre}: vacía').format(nombre=(nombre))
    return tr('{nombre}: {info}').format(nombre=nombre, info=describir(d))


def ocupadas():
    """Cuántas de tus ranuras tienen algo (una partida o un archivo dañado)."""
    return sum(1 for r in NUMERADAS if estado_ranura(r)[0] != VACIA)


def primera_libre():
    return next((x for x in NUMERADAS if ranura_libre(x)), None)


def _ruta_buena(ranura, anterior=False):
    """El archivo de una ranura que se lee (el más reciente de los válidos), o None."""
    validos = _archivos_validos(ranura, anterior)
    return max(validos, key=os.path.getmtime) if validos else None


def poner_nota(app, ranura, anterior, texto):
    """Pone (o quita, si va vacía) la nota de una partida guardada, sin cambiar nada más ni la fecha del archivo: la nota no
    es un guardado nuevo. Si es la partida que juegas, también la suya, para que el próximo guardado la conserve."""
    d = leer_ranura(ranura, anterior)
    ruta = _ruta_buena(ranura, anterior)
    if not d or ruta is None or not isinstance(d.get("jugador"), dict):
        return False
    nota = FP.limpiar_nota(texto)
    d["jugador"]["pg_nota"] = nota
    try:
        t = os.stat(ruta)
        cifrado.escribir_json(ruta, d, cifrado=cifrado.esta_cifrado(ruta))
        os.utime(ruta, (t.st_atime, t.st_mtime))             # sigue siendo igual de reciente: Continuar no cambia de partida
    except OSError:
        registro.excepcion("partidas", "No se pudo poner la nota de una partida", ranura=ranura)
        return False
    p = getattr(app, "partida", None)
    if p is not None and not anterior and getattr(p, "ranura", None) == ranura and d.get("id_partida") == getattr(p, "id_partida", None):
        p.j.ficha_partida.nota = nota
    return True


def _a_ranura(d, destino):
    """Escribe en una ranura una partida que viene de otro sitio (otra ranura, una copia, un archivo importado) como una
    partida nueva: con su propia identidad, para que sus guardados nunca vayan a la ranura de la otra. Lo que había en la
    ranura de destino queda como copia anterior."""
    d = dict(d)
    for k in ("recuperado_de", "recuperado_motivo"):
        d.pop(k, None)
    d["id_partida"] = "%016x" % random.getrandbits(64)
    d["ranura"] = destino
    _apartar_anterior(destino)
    try:
        cifrado.escribir_json(_archivo(destino), d)
    except OSError:
        registro.excepcion("partidas", "No se pudo escribir una partida en una ranura", ranura=destino)
        return False
    return True


def duplicar(ranura, anterior=False):
    """Copia una partida guardada a la primera ranura libre. Devuelve la ranura nueva, None si no queda ninguna libre o
    False si no se ha podido."""
    d = leer_ranura(ranura, anterior)
    destino = primera_libre()
    if not d or destino is None:
        return None if d else False
    return destino if _a_ranura(d, destino) else False


def borrar_anterior(ranura):
    """Borra solo la copia anterior de una ranura (con lo apartado de ella). Devuelve cuántos archivos no se han podido borrar."""
    fallos = 0
    for ext in (rutas.EXT_PARTIDA, ".json"):
        base = _archivo(ranura, ext, anterior=True)
        for ruta in (base, base + ".danada", base + ".tmp"):
            if os.path.exists(ruta):
                try:
                    os.remove(ruta)
                except OSError:
                    registro.excepcion("partidas", "No se pudo borrar una copia anterior", ranura=ranura)
                    fallos += 1
    return fallos


def mas_reciente():
    mejor = None
    for r in RANURAS:
        tiempos = [os.path.getmtime(a) for a in _archivos_validos(r)]
        if not tiempos or leer_ranura(r) is None:      # una partida estropeada o manipulada no cuenta
            continue
        t = max(tiempos)
        if mejor is None or t > mejor[0]:
            mejor = (t, r)
    return mejor[1] if mejor else None


def cargar(app, ranura, anterior=False):
    """Carga una ranura (o su copia anterior) y deja la partida unida a ella: sus guardados irán ahí."""
    estado, d = estado_ranura(ranura, anterior)
    if not d:
        app.son("error")
        if estado == DANADA and not anterior and leer_ranura(ranura, anterior=True) is not None:
            app.decir(tr("Esa ranura está dañada y no se puede leer. El archivo se queda donde está. Su copia anterior sí se puede cargar: está al final de esta lista."), True)
        elif estado == DANADA:
            app.decir(tr("Esa ranura está dañada y no se puede leer. El archivo se queda donde está, por si se puede rescatar."), True)
        else:
            app.decir(tr("Esa ranura está vacía."), True)
        return False
    antes = app.partida
    app.empezar_partida(d)
    p = app.partida
    if p is None or p is antes:                              # no se ha podido cargar (una partida de una versión más nueva)
        return False
    p.ranura = ranura if ranura in NUMERADAS else (d.get("ranura") if d.get("ranura") in NUMERADAS else None)
    opciones_dep.al_cargar(p, d)                             # si sus opciones de juego eran otras, se dice o se ponen (1.8.3)
    ficha_mod.al_cargar(p, d)                                # si usaba un mod que ahora no se carga, se dice una vez
    return True


def autoguardar(p):
    if p.sis.suenos_noche.sonando():
        return                                                   # soñando no se guarda solo: lo de verdad ya se guardó al dormir
    if not guardar_escaso.permitido(p)[0]:                   # con el modo exigente, solo se guarda durmiendo (1.8.3)
        return
    if escribir_ranura(p, ranura_para(p, "auto")):
        p.decir(tr("Partida guardada automáticamente."))


def guardado_rapido(p):
    ok, motivo = guardar_escaso.permitido(p)
    if not ok:                                               # con el modo exigente, solo se guarda durmiendo (1.8.3)
        p.app.son("error")
        p.decir(motivo, True)
        return
    if p.mision:
        p.app.son("error")
        p.decir(tr("No se puede guardar durante una misión."), True)
    elif p.sis.suenos_noche.mundo_activo() is not None:
        if escribir_ranura(p, ranura_para(p, "rapido")):         # la partida de verdad, no el sueño
            p.app.son("guardado")
            p.decir(p.sis.suenos_noche.aviso_guardar(), True)
    elif p.j.estrellas:
        p.app.son("error")
        p.decir(tr("No se puede guardar mientras te busca la policía."), True)
    elif escribir_ranura(p, ranura_para(p, "rapido")):
        p.app.son("guardado")
        p.decir(tr("Guardado rápido hecho."), True)


def archivos_de(ranura):
    """Todos los archivos de una ranura: su partida, su copia anterior, lo apartado por dañado y lo que quedó a medio
    escribir, con las dos extensiones."""
    out = []
    for anterior in (False, True):
        for ext in (rutas.EXT_PARTIDA, ".json"):
            base = _archivo(ranura, ext, anterior)
            out += [r for r in (base, base + ".danada", base + ".tmp") if os.path.exists(r)]
    return out


def borrar_ranura(ranura):
    """Borra la partida de una ranura y sus copias. Devuelve (partida, copias, fallos): si se ha borrado la partida, cuántas
    copias se han borrado con ella y cuántos archivos no se han podido borrar."""
    principales = {_archivo(ranura, ext) for ext in (rutas.EXT_PARTIDA, ".json")}
    partida, copias, fallos = False, 0, 0
    for ruta in archivos_de(ranura):
        try:
            os.remove(ruta)
        except OSError:
            registro.excepcion("partidas", "No se pudo borrar un archivo de una ranura", ranura=ranura)
            fallos += 1
            continue
        if ruta in principales:
            partida = True
        else:
            copias += 1
    return partida, copias, fallos


# ====================================================================== los menús
def _hay_algo():
    return any(archivos_de(r) for r in RANURAS)


def _cerrar(app, *menus):
    for m in menus:
        if m is not None and m in app.pila:
            app.cerrar(m)


def confirmar_borrar(app, r, anterior=False, al_borrar=None):
    """Pregunta si se borra una ranura entera (o solo su copia anterior) y lo hace. La primera respuesta es no."""
    nombre = texto_ranura(r, anterior=anterior) if (anterior or estado_ranura(r)[0] != VACIA) else nombre_ranura(r)

    def si():
        app.cerrar(conf)
        if anterior and estado_ranura(r)[0] != VACIA:
            fallos, partida, copias = borrar_anterior(r), False, 1
        else:
            partida, copias, fallos = borrar_ranura(r)
        if fallos:
            app.son("error")
            app.decir(tr("No se ha podido borrar todo: {n} archivos siguen en la carpeta de partidas. Puede que otro programa los tenga abiertos.").format(n=fallos), True)
        else:
            app.son("menu_atras")
            texto = (tr("Partida borrada, con su copia anterior.") if copias == 1 and partida else
                     tr("Partida borrada, con {n} copias.").format(n=copias) if copias and partida else
                     tr("Copia anterior borrada.") if copias == 1 else tr("{n} archivos borrados.").format(n=copias) if copias else tr("Partida borrada."))
            p = getattr(app, "partida", None)
            if partida and p is not None and getattr(p, "ranura", None) == r:
                texto += " " + tr("La partida que estás jugando sigue abierta: si la guardas, vuelve a esta ranura.")
            app.decir(texto, True)
        if al_borrar:
            al_borrar()
    if anterior and estado_ranura(r)[0] != VACIA:
        titulo = tr("¿Borrar para siempre {t}? La partida de la ranura no se toca. No se puede deshacer.").format(t=nombre)
        ayuda_si = tr("Se borra solo esta copia anterior. La partida de la ranura sigue como está. No se puede deshacer.")
    else:
        titulo = tr("¿Borrar para siempre {t}? No se puede deshacer.").format(t=nombre)
        ayuda_si = tr("Se borran la partida de esta ranura, su copia anterior y lo que se apartó por dañado. No se puede deshacer.")
    conf = Menu(app, titulo, [
        Opcion(tr("No, dejarla como está"), lambda: app.cerrar(conf), ayuda=tr("No se borra nada.")),
        Opcion(tr("Sí, borrarla para siempre"), si, ayuda=ayuda_si)])
    app.abrir(conf)


def exportar_ranura(app, r, anterior=False):
    d = leer_ranura(r, anterior)
    if not d:
        app.son("error")
        app.decir(tr("Esa partida no se puede leer, así que no se puede exportar."), True)
        return None
    try:
        ruta = PE.exportar(d, PE.carpeta(app.cfg))
    except OSError:
        registro.excepcion("partidas", "No se pudo exportar una partida", ranura=r)
        app.son("error")
        app.decir(tr("No se ha podido escribir el archivo en {donde}. Prueba a exportar a la carpeta del juego en Opciones, Partidas guardadas.").format(donde=PE.donde_txt(app.cfg)), True)
        return None
    app.son("guardado")
    app.decir(tr("Partida exportada a {donde}, en el archivo {a}. Cópialo donde quieras para guardarlo o compartirlo; para importarlo, ponlo en esa carpeta y entra en "
                 "Cargar partida, Importar una partida.").format(donde=PE.donde_txt(app.cfg), a=os.path.basename(ruta)), True)
    return ruta


def pedir_nota(app, r, anterior=False, al_acabar=None):
    d = leer_ranura(r, anterior) or {}

    def hecho(texto):
        if poner_nota(app, r, anterior, texto):
            app.son("guardado")
            nota = FP.limpiar_nota(texto)
            app.decir(tr("Nota puesta: {nota}.").format(nota=nota) if nota else tr("Nota quitada."), True)
            if al_acabar:
                al_acabar()
        else:
            app.son("error")
            app.decir(tr("No se ha podido poner la nota: la partida no se puede leer o escribir."), True)
    app.abrir(EntradaTexto(app, tr("Nombre o nota de la partida. Escríbelo y pulsa Intro; déjalo vacío para quitarla"), hecho,
                           inicial=FP.nota(d.get("jugador")), maximo=FP.NOTA_MAX,
                           ayuda=tr("Un nombre para reconocer esta partida al recorrer las ranuras, como «la buena» o «antes del atraco». Se dice al principio de la ranura.")))


def hacer_duplicar(app, r, anterior=False):
    nueva = duplicar(r, anterior)
    if nueva is None:
        app.son("error")
        app.decir(tr("No queda ninguna ranura libre para la copia. Borra alguna partida o pon más ranuras en Opciones, Partidas guardadas."), True)
    elif nueva is False:
        app.son("error")
        app.decir(tr("No se ha podido copiar la partida."), True)
    else:
        app.son("guardado")
        app.decir(tr("Copiada en la ranura {r}. Es otra partida: lo que guardes en una no toca la otra.").format(r=nueva), True)
    return nueva


def guardar_en(p, r, al_guardar=None):
    """Guarda la partida en la ranura r, preguntando antes si la ranura tiene otra partida (según «guardar_confirmar»)."""
    app = p.app
    estado, d = estado_ranura(r)
    suya = bool(d and d.get("id_partida") and d.get("id_partida") == getattr(p, "id_partida", None))
    modo = app.cfg["guardar_confirmar"]
    preguntar = estado != VACIA and (modo == "siempre" or (modo == "otra" and not suya))

    def hacer():
        if escribir_ranura(p, r):
            app.son("guardado")
            if al_guardar:
                al_guardar()
            app.decir(tr('Partida guardada en la ranura {r}.').format(r=(r)) + p.sis.suenos_noche.aviso_guardar(" "), True)
        else:
            app.son("error")
            app.decir(tr("No se pudo guardar la partida."), True)
    if not preguntar:
        hacer()
        return

    def si():
        app.cerrar(conf)
        hacer()
    queda = (tr("Lo que hay ahora queda como copia anterior, y se recupera en Cargar partida.") if por_ranura(app) and estado == BUENA else
             tr("El archivo dañado se guarda aparte, por si se puede rescatar.") if estado == DANADA else tr("Lo que hay ahora se pierde."))
    conf = Menu(app, tr("¿Guardar encima de {t}? {queda}").format(t=texto_ranura(r, p), queda=queda), [
        Opcion(tr("No, elegir otra"), lambda: app.cerrar(conf), ayuda=tr("No se guarda nada. Vuelves a la lista de ranuras.")),
        Opcion(tr("Sí, guardar encima"), si, ayuda=tr("Tu partida se guarda en esta ranura en lugar de la que había."))])
    app.abrir(conf)


def menu_ranura(app, r, anterior=False, p=None, padre=None):
    """Lo que se puede hacer con una partida guardada: cargarla, guardar encima (desde Guardar partida), ponerle una nota,
    copiarla a una ranura libre, exportarla o borrarla."""
    estado = estado_ranura(r, anterior)[0]

    def ops():
        lista = []
        buena = leer_ranura(r, anterior) is not None
        if p is not None and not anterior and r in NUMERADAS:
            lista.append(Opcion(tr("Guardar aquí tu partida"), lambda: guardar_en(p, r, al_guardar=lambda: _cerrar(app, m, padre)),
                                ayuda=lambda: (tr("Guardas aquí tu partida tal como está. Es la de esta ranura: lo de antes queda como copia anterior.")
                                               if getattr(p, "ranura", None) == r else
                                               tr("Guardas aquí tu partida en lugar de la que hay. Según la opción «Al guardar encima de otra partida, preguntar», pide confirmación; "
                                                  "la primera respuesta es no."))))
        if p is None and buena:
            lista.append(Opcion(tr("Cargar esta partida"), lambda: cargar(app, r, anterior),
                                ayuda=tr("La cargas y sigues desde ahí. Si estabas jugando, lo que no hayas guardado se pierde.")))
        if buena:
            lista.append(Opcion(tr("Ponerle un nombre o una nota"), lambda: pedir_nota(app, r, anterior, al_acabar=lambda: m.refrescar(False)),
                                ayuda=tr("Un nombre para reconocerla, como «la buena» o «antes del atraco». Se dice al principio de la ranura y viaja con la partida.")))
            lista.append(Opcion(tr("Copiar a una ranura libre"), lambda: hacer_duplicar(app, r, anterior),
                                ayuda=tr("Hace una copia en la primera ranura libre. La copia es otra partida: sus guardados no tocan esta. Sirve para probar algo sin perder la buena.")))
            lista.append(Opcion(tr("Exportar a un archivo"), lambda: exportar_ranura(app, r, anterior),
                                ayuda=lambda: tr("Escribe la partida, con sus opciones propias y sus mods, en un archivo de {donde}, para guardarla en otro sitio o compartirla. "
                                                 "La ranura no se toca. Las partidas de un servidor en línea no están aquí: tu personaje lo guarda el servidor, así que ni va a una ranura ni se exporta.").format(donde=PE.donde_txt(app.cfg))))
        if anterior:
            lista.append(Opcion(tr("Borrar solo esta copia anterior"), lambda: confirmar_borrar(app, r, True, al_borrar=lambda: _cerrar(app, m)),
                                ayuda=tr("Pide confirmación; la primera respuesta es no. La partida de la ranura no se toca.")))
        elif archivos_de(r):
            lista.append(Opcion(tr("Borrar esta partida"), lambda: confirmar_borrar(app, r, False, al_borrar=lambda: _cerrar(app, m)),
                                ayuda=tr("Se borra para siempre, con su copia anterior. Pide confirmación; la primera respuesta es no.")))
        return lista
    intro = None
    if estado == DANADA:
        intro = tr("Esta partida está dañada y no se puede leer. Puedes borrarla o, desde Guardar partida, guardar encima; el archivo dañado se guarda aparte.")
    m = Menu(app, lambda: texto_ranura(r, p, anterior), ops, intro=intro)
    app.abrir(m)
    return m


def menu_guardar(p):
    app = p.app
    ok, motivo = guardar_escaso.permitido(p)
    if not ok:                                               # con el modo exigente, solo se guarda durmiendo (1.8.3)
        app.son("error")
        p.decir(motivo, True)
        return
    if p.mision:
        app.son("error")
        p.decir(tr("No se puede guardar durante una misión."), True)
        return
    poner_ranuras(app.cfg)

    def elegir(r):
        def f():
            if estado_ranura(r)[0] == VACIA:
                guardar_en(p, r, al_guardar=lambda: _cerrar(app, m))
            else:
                menu_ranura(app, r, p=p, padre=m)
        return f
    ayuda_vacia = (tr("Ranura libre: Intro guarda aquí la partida tal como está. Desde entonces, su guardado automático y el rápido van también a esta ranura.")
                   if por_ranura(app) else tr("Ranura libre: Intro guarda aquí la partida tal como está."))
    ayuda_llena = tr("Intro abre lo que puedes hacer con esta ranura: guardar aquí tu partida, ponerle una nota, copiarla, exportarla o borrarla.")

    def ops():
        lista = [Opcion(texto_ranura(r, p), elegir(r), ayuda=ayuda_vacia if estado_ranura(r)[0] == VACIA else ayuda_llena) for r in NUMERADAS]
        if _hay_algo():
            lista.append(Opcion(tr("Borrar una partida guardada"), lambda: menu_borrar(app),
                                ayuda=tr("Eliges una partida y, tras confirmarlo, se borra para siempre con su copia anterior. Sirve para hacer sitio.")))
        return lista
    intro = None
    if primera_libre() is None:
        intro = tr("Todas las ranuras están ocupadas. Elige una para guardar encima, que pide confirmación si es de otra partida, o borra alguna con "
                   "«Borrar una partida guardada», al final. En Opciones, Partidas guardadas, puedes tener más ranuras.")
    m = Menu(app, tr("Guardar partida. Elige una ranura"), ops, intro=intro)
    app.abrir(m)


def menu_cargar(app):
    poner_ranuras(app.cfg)

    def hacer(r, anterior=False):
        def f():
            if leer_ranura(r, anterior) is None and estado_ranura(r, anterior)[0] == VACIA:
                cargar(app, r, anterior)                     # vacía: lo dice
            else:
                menu_ranura(app, r, anterior)
        return f
    ayuda = tr("Intro abre lo que puedes hacer con esta partida: cargarla, ponerle una nota, copiarla a una ranura libre, exportarla o borrarla.")

    def ops():
        lista = [Opcion(texto_ranura(r), hacer(r), ayuda=ayuda if r in NUMERADAS else
                        tr("Un archivo de guardado compartido de antes, que no ocupa ninguna de tus ranuras. ") + ayuda)
                 for r in RANURAS if r in NUMERADAS or leer_ranura(r) is not None]        # los compartidos de antes, solo si los hay
        if recuperado.leer() is not None:                    # lo guardado aparte en un cierre inesperado o al actualizar (1.8.3)
            lista.insert(0, Opcion(lambda: recuperado.texto(), lambda: recuperado.menu(app),
                                   ayuda=tr("Lo que llevabas sin guardar cuando el juego se cerró. No ocupa ninguna ranura y tu ranura no se ha tocado: aquí eliges si lo recuperas o lo descartas.")))
        for r in NUMERADAS:
            if leer_ranura(r, anterior=True) is not None:
                lista.append(Opcion(texto_ranura(r, anterior=True), hacer(r, True),
                                    ayuda=tr("Lo que había en esta ranura antes de su último guardado; no ocupa otra ranura. Si la cargas, sigues desde ahí, en la misma ranura; "
                                             "al volver a guardar, lo que hay ahora pasa a ser la copia anterior. Intro abre lo que puedes hacer con ella.")))
        lista.append(Opcion(tr("Importar una partida desde un archivo"), lambda: menu_importar(app),
                            ayuda=lambda: tr("Pone en una ranura una partida exportada, tuya o que te han pasado. El archivo tiene que estar en {donde}. ").format(donde=PE.donde_txt(app.cfg))
                            + tr("Se comprueba antes que es una partida del juego, que no está dañada y que no es de una versión más nueva.")))
        if _hay_algo():
            lista.append(Opcion(tr("Borrar una partida guardada"), lambda: menu_borrar(app),
                                ayuda=tr("Eliges una partida y, tras confirmarlo, se borra para siempre con su copia anterior. Pide confirmación.")))
        return lista
    intro = tr("{n} de {t} ranuras ocupadas.").format(n=ocupadas(), t=len(NUMERADAS))
    app.abrir(Menu(app, tr("Cargar partida"), ops, intro=intro))


def menu_borrar(app):
    """Borrar una partida guardada: la lista de las ranuras con algo, y en cada una, la confirmación."""
    def preguntar(r, anterior=False):
        def f():
            confirmar_borrar(app, r, anterior, al_borrar=lambda: m.refrescar(False) if _hay_algo() else _cerrar(app, m))
        return f

    def ops():
        lista = [Opcion(texto_ranura(r), preguntar(r), ayuda=tr("Intro pregunta si la borras. La primera respuesta es no: para borrarla hay que bajar a sí."))
                 for r in RANURAS if estado_ranura(r)[0] != VACIA]
        lista += [Opcion(texto_ranura(r, anterior=True), preguntar(r, True),
                         ayuda=tr("En esta ranura solo queda su copia anterior. Intro pregunta si la borras."))
                  for r in RANURAS if estado_ranura(r)[0] == VACIA and archivos_de(r)]
        return lista or [Opcion(tr("No hay ninguna partida guardada"), ayuda=tr("No queda nada que borrar."))]
    m = Menu(app, tr("Borrar una partida guardada. Elige cuál"), ops)
    app.abrir(m)


def importar_a(app, d, r):
    if not _a_ranura(d, r):
        app.son("error")
        app.decir(tr("No se ha podido escribir la partida en la ranura {r}.").format(r=r), True)
        return False
    app.son("guardado")
    app.decir(tr("Partida importada en la ranura {r}: {info}. Ya la puedes cargar desde Cargar partida.").format(r=r, info=describir(d)), True)
    return True


def abrir_carpeta(app):
    c = PE.carpeta(app.cfg)
    try:
        os.makedirs(c, exist_ok=True)
        os.startfile(c)
        app.decir(tr("Carpeta abierta en el Explorador de Windows."), True)
    except (OSError, AttributeError):
        app.son("error")
        app.decir(tr("No se pudo abrir la carpeta."), True)


def menu_importar(app):
    """Importar una partida: los archivos de las carpetas de partidas exportadas y, en cada uno, a qué ranura va."""
    def elegir(ruta):
        def f():
            try:
                d, sobre = PE.leer(ruta)
            except PE.Rechazo as e:
                app.son("error")
                app.decir(tr("No se puede importar {a}: {motivo}").format(a=os.path.basename(ruta), motivo=str(e)), True)
                return
            libre = primera_libre()

            def a_libre():
                if importar_a(app, d, libre):
                    _cerrar(app, sub, m)

            def sustituir():
                def preguntar(r):
                    def g():
                        def si():
                            app.cerrar(conf)
                            if importar_a(app, d, r):
                                _cerrar(app, cual, sub, m)
                        conf = Menu(app, tr("¿Poner la partida importada en lugar de {t}? Lo que hay ahora queda como copia anterior.").format(t=texto_ranura(r)), [
                            Opcion(tr("No, elegir otra"), lambda: app.cerrar(conf), ayuda=tr("No se toca nada.")),
                            Opcion(tr("Sí, poner la importada"), si, ayuda=tr("La partida de esta ranura pasa a ser su copia anterior y la importada ocupa la ranura."))])
                        app.abrir(conf)
                    return g
                cual = Menu(app, tr("¿En lugar de qué partida? Elige la ranura"),
                            [Opcion(texto_ranura(r), preguntar(r), ayuda=tr("Pide confirmación; la primera respuesta es no.")) for r in NUMERADAS])
                app.abrir(cual)
            ops = []
            if libre is not None:
                ops.append(Opcion(tr("Importar a la ranura {r}, la primera libre").format(r=libre), a_libre,
                                  ayuda=tr("La partida importada ocupa esa ranura como una partida tuya más.")))
            ops.append(Opcion(tr("Importar en lugar de otra partida"), sustituir,
                              ayuda=tr("Eliges una ranura ocupada; lo que tenía queda como copia anterior. Pide confirmación.")))
            vj = sobre.get("version_juego") if isinstance(sobre.get("version_juego"), str) else "?"
            sub = Menu(app, tr("Importar {info}. Exportada con la versión {v} del juego").format(info=describir(d), v=vj[:20]), ops,
                       intro=None if libre is not None else tr("No queda ninguna ranura libre."))
            app.abrir(sub)
        return f

    def ops():
        lista = [Opcion(os.path.basename(r)[:-len(PE.EXT)], elegir(r), ayuda=tr("Intro comprueba el archivo y pregunta a qué ranura va.")) for r in PE.archivos(app.cfg)]
        if not lista:
            lista.append(Opcion(tr("No hay ninguna partida para importar"),
                                ayuda=lambda: tr("Pon el archivo .pbpartida en {donde} y vuelve aquí. La carpeta se crea al exportar una partida, o con la opción siguiente.").format(donde=PE.donde_txt(app.cfg))))
        lista.append(Opcion(tr("Abrir la carpeta de partidas exportadas"), lambda: abrir_carpeta(app),
                            ayuda=lambda: tr("Abre {donde} en el Explorador de Windows, para copiar ahí los archivos o sacarlos.").format(donde=PE.donde_txt(app.cfg))))
        return lista
    m = Menu(app, tr("Importar una partida. Elige el archivo"), ops)
    app.abrir(m)


def opciones_ranuras(app, lista_p, si_no):
    """Las opciones de las ranuras en Opciones, Partidas guardadas."""
    return [
        si_no("guardado_por_ranura", tr("Cada partida en su ranura, con su guardado automático y el rápido"),
              tr("Con sí, que es como viene, cada partida es la de su ranura: el guardado automático, el rápido y el de un cierre inesperado van a la ranura de la partida que juegas, "
              "y nunca pisan la de otro personaje. Una partida nueva toma la primera ranura libre al guardarse. Antes de escribir encima, lo que había queda como copia anterior, "
              "y en Cargar partida puedes volver a ella. Con no, como antes de la versión 1.7.4: el guardado automático y el rápido van a dos archivos que comparten todas las partidas.")),
        lista_p("ranuras_partidas", tr("Ranuras para partidas"),
                {"10": "10", "20": "20", "30": "30", "50": "50"},
                tr("Cuántas ranuras hay en Guardar partida y en Cargar partida, una por partida. De serie, 10. Con más, caben más personajes o más copias para probar cosas. "
                   "Si bajas el número y alguna ranura de más arriba tiene una partida, esa ranura sigue saliendo hasta que la borres: nunca se pierde nada. "
                   "La copia anterior de cada ranura y lo recuperado tras un cierre no ocupan ranura."),
                muestra=lambda: poner_ranuras(app.cfg)),
        lista_p("guardar_confirmar", tr("Al guardar encima de otra partida, preguntar"),
                {"otra": tr("si es de otra partida"), "siempre": tr("siempre"), "nunca": tr("nunca")},
                tr("Qué pasa al elegir en Guardar partida una ranura que ya tiene una partida. Con si es de otra partida, que es lo de serie, se pregunta antes de guardar "
                   "encima de otro personaje o de otra partida, con no como primera respuesta; en la ranura de la partida que juegas se guarda sin preguntar, porque lo de antes "
                   "queda como copia anterior. Con siempre, se pregunta también en la suya. Con nunca, no se pregunta. Una ranura libre nunca pregunta.")),
        lista_p("exportar_donde", tr("Dónde van las partidas exportadas"),
                {"documentos": tr("en Documentos, Puerto Bravo, Partidas exportadas"), "juego": tr("en la carpeta del juego, data, partidas_exportadas")},
                tr("Desde Cargar partida o Guardar partida, Intro en una partida y Exportar a un archivo la escribe en un archivo .pbpartida, con sus opciones propias y sus mods, "
                   "para guardarla en otro sitio o pasársela a alguien. Con en Documentos, que es lo de serie, va a la carpeta Documentos de Windows, en Puerto Bravo, Partidas exportadas, "
                   "fácil de encontrar y que no se borra al quitar el juego. Con en la carpeta del juego, va dentro de data, en partidas_exportadas, para llevarlo todo junto en una memoria. "
                   "Para importar, Cargar partida, Importar una partida, busca en las dos carpetas. Las partidas de un servidor en línea las guarda el servidor y no se exportan.")),
        si_no("guardado_emergencia_aparte", tr("Tras un cierre inesperado o al actualizar, guardar aparte sin pisar tu ranura"),
              tr("Con sí, que es lo de serie, si el juego se cierra por un fallo o para actualizarse mientras juegas, lo que llevabas sin guardar se guarda aparte, "
              "como Recuperado tras un cierre, y tu ranura queda como estaba. Al volver al menú principal el juego te pregunta si lo recuperas, que lo pone en su ranura "
              "con lo que había como copia anterior, si lo dejas para más tarde, que también está en Cargar partida, o si lo descartas, por ejemplo si estabas probando "
              "trucos que no querías guardar. Con no, como antes: va directo a la ranura de la partida, con su copia anterior.")),
    ]


# Lo que pasa de una partida a la siguiente al empezar de nuevo conservando lo ganado.
CONSERVA = ("dinero", "banco", "armas", "arma", "objetos", "mochila", "mochila_grande", "vestuario", "calzado", "hab", "logros", "propiedades", "garajes", "barcos", "salud_max", "ropa", "casetes", "stats",
            "bolsa", "negocios", "personaje", "nombre", "apellido", "genero", "perro", "conocidos", "cobro_negocios", "voz", "nombre_dicho")


def partida_mas(app):
    """Nueva partida conservando lo ganado en una partida guardada."""
    from .partida import PartidaMasNueva, migrar

    def empezar(r):
        def f():
            try:
                d = migrar(leer_ranura(r))
            except (PartidaMasNueva, TypeError):
                app.son("error")
                app.decir(tr("Esa partida no se puede leer con esta versión del juego."), True)
                return
            viejo = d.get("jugador", {})
            app.empezar_partida(None, personaje=viejo.get("personaje"))
            p = app.partida
            for k in CONSERVA:
                if k in viejo and hasattr(p.j, k):
                    setattr(p.j, k, viejo[k])
            p.j.ciclo = int(viejo.get("ciclo", 0)) + 1
            __import__("juego.genero", fromlist=["x"]).poner(p.j.genero)
            if p.j.personaje == "propio":
                registro.ocultar(p.j.nombre)
                registro.ocultar(p.j.apellido)
            p.j.salud = p.j.salud_max
            if p.j.arma not in p.j.armas:
                p.j.arma = "punos"
            if p.j.perro and p.mundo.tipo != "mar" and p.perro() is None:
                p.crear_perro()                                  # tu perro viene contigo a la partida nueva (1.8.3)
            conserva = p.truco_conservar(viejo)                  # con el truco de la partida de la que vienes, también los estudios (trucos.py)
            app.decir(tr('Empiezas de nuevo con lo que tenías: {dinero} euros, {len} armas y {len2} propiedades. Es tu vuelta número {v}: los enemigos de las misiones aguantan algo más.').format(dinero=(p.j.dinero), len=(len(p.j.armas)), len2=(len(p.j.propiedades)), v=(p.j.ciclo + 1)) + (" " + conserva if conserva else ""))
        return f
    ops = [Opcion(texto_ranura(r), empezar(r), ayuda=tr("Empiezas la historia desde el principio con el dinero, las armas, las propiedades y lo demás que tenías en esta partida. La partida guardada no se toca.")) for r in RANURAS if leer_ranura(r) is not None]
    app.abrir(Menu(app, tr("Nueva partida conservando lo ganado. Elige de qué partida guardada"), ops or [Opcion(tr("No hay ninguna partida guardada"), ayuda=tr("Para esto hace falta una partida guardada. Guarda una desde el menú de pausa o en una casa tuya y vuelve aquí."))]))
