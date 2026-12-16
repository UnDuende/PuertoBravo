"""Las partidas guardadas: las ranuras, guardar, cargar y la partida más.

Sale de juego/menus_juego.py (issue 102, 1.8.5). menus_juego lo vuelve a importar: todo se llama como antes."""
from .i18n import tr
import os
import random
import shutil
import time
import zlib
from . import cifrado, ficha_mod, rutas
from .menus import Menu, Opcion
from . import registro


NUMERADAS = [str(n) for n in range(1, 11)]                # las ranuras de las partidas: diez, una por partida


RANURAS = ["auto", "rapido"] + NUMERADAS                  # «auto» y «rapido», los archivos compartidos de antes de la 1.7.4


NOMBRE_RANURA = {"auto": tr("Guardado automático"), "rapido": tr("Guardado rápido")}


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
    from . import opciones_dep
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
    from . import recuperado
    if recuperado.activo(p.app) and not getattr(p, "en_servidor", False):
        return "aparte" if recuperado.guardar(p, motivo) else False
    return escribir_ranura(p, ranura_para(p, "auto", callar=True))


def texto_ranura(ranura, p=None, anterior=False):
    estado, d = estado_ranura(ranura, anterior)
    nombre = NOMBRE_RANURA.get(ranura, tr('Ranura {ranura}').format(ranura=(ranura)))
    if anterior:
        nombre = tr('Copia anterior de la ranura {ranura}').format(ranura=ranura)
    elif p is not None and getattr(p, "ranura", None) == ranura:
        nombre = tr('{nombre}, la de esta partida').format(nombre=nombre)
    if estado == DANADA:
        if not anterior and leer_ranura(ranura, anterior=True) is not None:
            return tr('{nombre}: dañada, no se puede leer. Su copia anterior está al final de Cargar partida').format(nombre=nombre)
        return tr('{nombre}: dañada, no se puede leer').format(nombre=nombre)
    if not d:
        return tr('{nombre}: vacía').format(nombre=(nombre))
    return tr('{nombre}: {get}. {get2}. Guardada el {get3}').format(nombre=(nombre), get=(d.get('resumen', '')), get2=(d.get('lugar', '')), get3=(d.get('fecha', '')))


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
    from . import opciones_dep
    opciones_dep.al_cargar(p, d)                             # si sus opciones de juego eran otras, se dice o se ponen (1.8.3)
    ficha_mod.al_cargar(p, d)                                # si usaba un mod que ahora no se carga, se dice una vez
    return True


def autoguardar(p):
    if p.sis.suenos_noche.sonando():
        return                                                   # soñando no se guarda solo: lo de verdad ya se guardó al dormir
    from . import guardar_escaso
    if not guardar_escaso.permitido(p)[0]:                   # con el modo exigente, solo se guarda durmiendo (1.8.3)
        return
    if escribir_ranura(p, ranura_para(p, "auto")):
        p.decir(tr("Partida guardada automáticamente."))


def guardado_rapido(p):
    from . import guardar_escaso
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


def menu_guardar(p):
    app = p.app
    from . import guardar_escaso
    ok, motivo = guardar_escaso.permitido(p)
    if not ok:                                               # con el modo exigente, solo se guarda durmiendo (1.8.3)
        app.son("error")
        p.decir(motivo, True)
        return
    if p.mision:
        app.son("error")
        p.decir(tr("No se puede guardar durante una misión."), True)
        return

    def hacer(r):
        def f():
            if escribir_ranura(p, r):
                app.son("guardado")
                app.cerrar(m)
                app.decir(tr('Partida guardada en la ranura {r}.').format(r=(r)) + p.sis.suenos_noche.aviso_guardar(" "), True)
            else:
                app.son("error")
                app.decir(tr("No se pudo guardar la partida."), True)
        return f
    ayuda = (tr("Guarda aquí la partida tal como está ahora. Desde entonces, su guardado automático y el rápido van también a esta ranura. Si tenía otra partida, la sustituye; "
                "lo que había queda como copia anterior, y se recupera en Cargar partida.") if por_ranura(app) else
             tr("Guarda aquí la partida tal como está ahora. Si la ranura ya tenía una partida, la sustituye."))
    m = Menu(app, tr("Guardar partida. Elige una ranura"), lambda: [Opcion(texto_ranura(r, p), hacer(r), ayuda=ayuda) for r in NUMERADAS])
    app.abrir(m)


def menu_cargar(app):
    def hacer(r, anterior=False):
        return lambda: cargar(app, r, anterior)

    def ops():
        lista = [Opcion(texto_ranura(r), hacer(r), ayuda=tr("Carga la partida guardada en esta ranura y sigues desde ahí. Si estabas jugando, lo que no hayas guardado se pierde."))
                 for r in RANURAS if r in NUMERADAS or leer_ranura(r) is not None]        # los compartidos de antes, solo si los hay
        from . import recuperado
        if recuperado.leer() is not None:                    # lo guardado aparte en un cierre inesperado o al actualizar (1.8.3)
            lista.insert(0, Opcion(lambda: recuperado.texto(), lambda: recuperado.menu(app),
                                   ayuda=tr("Lo que llevabas sin guardar cuando el juego se cerró. Tu ranura no se ha tocado: aquí eliges si lo recuperas o lo descartas.")))
        for r in NUMERADAS:
            if leer_ranura(r, anterior=True) is not None:
                lista.append(Opcion(texto_ranura(r, anterior=True), hacer(r, True),
                                    ayuda=tr("Lo que había en esta ranura antes de su último guardado. Si lo cargas, sigues desde ahí, en la misma ranura; al volver a guardar, "
                                          "lo que hay ahora pasa a ser la copia anterior.")))
        if any(archivos_de(r) for r in RANURAS):
            lista.append(Opcion(tr("Borrar una partida guardada"), lambda: menu_borrar(app),
                                ayuda=tr("Eliges una partida y, tras confirmarlo, se borra para siempre con su copia anterior. Pide confirmación.")))
        return lista
    app.abrir(Menu(app, tr("Cargar partida"), ops))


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


def menu_borrar(app):
    """Cargar partida, Borrar una partida guardada: la lista de las ranuras con algo, y en cada una, la confirmación."""
    def preguntar(r, nombre):
        def f():
            def si():
                app.cerrar(conf)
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
                    if p is not None and getattr(p, "ranura", None) == r:
                        texto += " " + tr("La partida que estás jugando sigue abierta: si la guardas, vuelve a esta ranura.")
                    app.decir(texto, True)
                if not any(archivos_de(x) for x in RANURAS):
                    app.cerrar(m)
                elif m in app.pila:
                    m.refrescar(False)
            conf = Menu(app, tr("¿Borrar para siempre {t}? No se puede deshacer.").format(t=nombre), [
                Opcion(tr("No, dejarla como está"), lambda: app.cerrar(conf), ayuda=tr("No se borra nada.")),
                Opcion(tr("Sí, borrarla para siempre"), si, ayuda=tr("Se borran la partida de esta ranura, su copia anterior y lo que se apartó por dañado. No se puede deshacer."))])
            app.abrir(conf)
        return f

    def ops():
        lista = [Opcion(texto_ranura(r), preguntar(r, texto_ranura(r)), ayuda=tr("Intro pregunta si la borras. La primera respuesta es no: para borrarla hay que bajar a sí."))
                 for r in RANURAS if estado_ranura(r)[0] != VACIA]
        lista += [Opcion(texto_ranura(r, anterior=True), preguntar(r, texto_ranura(r, anterior=True)),
                         ayuda=tr("En esta ranura solo queda su copia anterior. Intro pregunta si la borras."))
                  for r in RANURAS if estado_ranura(r)[0] == VACIA and archivos_de(r)]
        return lista or [Opcion(tr("No hay ninguna partida guardada"), ayuda=tr("No queda nada que borrar."))]
    m = Menu(app, tr("Borrar una partida guardada. Elige cuál"), ops)
    app.abrir(m)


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
