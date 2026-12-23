"""El informe de un fallo en un paso (versión 1.8.3).

«Preparar un informe de fallo» pregunta qué pasó (1.8.9), comprime la carpeta de una sesión de data/logs en un ZIP, lo deja en data/informes_fallo, lo
dice, copia su ruta al portapapeles y da a elegir: abrir en el navegador la página de incidencias de GitHub, con lo contado
ya escrito, para adjuntarlo; abrir su carpeta; o copiar la ruta otra vez. No envía nada por su cuenta: quien juega lo adjunta si quiere. El registro ya va sin datos personales (registro.py); el
fallo_grave.log de la sesión en curso, que Python escribe sin pasar por el filtro, se limpia al meterlo en el ZIP.

Está en Opciones, Registro para informar de fallos, y tras un cierre inesperado: al volver a abrir el juego, si la sesión
anterior se cerró por un error, lo ofrece una vez (opción informe_tras_fallo).
"""
from .i18n import tr
import os
import subprocess
import urllib.parse
import webbrowser
import zipfile

from . import registro, rutas
from .menus import EntradaTexto, Menu, Opcion

DONDE_ENVIAR = "https://github.com/hxebolax/PuertoBravo/issues"
CARPETA = "informes_fallo"
QUE_PASO = "que_paso.txt"                    # lo que cuenta quien juega, dentro del ZIP: así no se pierde aunque se envíe por otro sitio
QUE_MAXIMO = 1500                            # letras que se pueden escribir
LETRAS_MINIMAS = 15                          # con menos no se ha contado nada
DIRECCION_MAXIMA = 7000                      # GitHub no acepta direcciones más largas de unos 8.000 caracteres
MARCA_FALLO = "El juego se ha cerrado por un error inesperado"     # lo que app._registrar_error deja en errores.log


def carpeta():
    return rutas.data(CARPETA)


def sesiones():
    """Las sesiones guardadas, de la más reciente a la más antigua: [(nombre, ruta, se_cerro_por_un_fallo)]."""
    raiz = registro.carpeta_logs()
    try:
        nombres = sorted((d for d in os.listdir(raiz) if os.path.isdir(os.path.join(raiz, d))), reverse=True)
    except OSError:
        return []
    return [(n, os.path.join(raiz, n), fallo_en(os.path.join(raiz, n))) for n in nombres]


def fallo_en(ruta):
    """¿Esa sesión se cerró por un error? Un error inesperado anotado, o un fallo_grave.log con algo dentro."""
    try:
        grave = os.path.join(ruta, "fallo_grave.log")
        if os.path.isfile(grave) and os.path.getsize(grave) > 0 and ruta != registro.carpeta_sesion():
            return True
        errores = os.path.join(ruta, "errores.log")
        if os.path.isfile(errores):
            with open(errores, encoding="utf-8", errors="replace") as f:
                return MARCA_FALLO in f.read()
    except OSError:
        pass
    return False


def ultimo_fallo():
    """La sesión anterior del juego, si se cerró por un fallo: (nombre, ruta) o None."""
    actual = registro.carpeta_sesion()
    for nombre, ruta, fallo in sesiones():
        if ruta == actual or "_juego" not in nombre:
            continue
        return (nombre, ruta) if fallo else None                # solo cuenta la última sesión del juego antes de esta
    return None


def preparar(ruta_sesion, destino=None, que=""):
    """Comprime la carpeta de una sesión, con lo que se ha contado de lo que pasó. Devuelve la ruta del ZIP, o None si no se pudo."""
    if not ruta_sesion or not os.path.isdir(ruta_sesion):
        return None
    destino = destino or carpeta()
    nombre = "PuertoBravo_informe_" + os.path.basename(ruta_sesion) + ".zip"
    actual = ruta_sesion == registro.carpeta_sesion()
    try:
        os.makedirs(destino, exist_ok=True)
        ruta_zip = os.path.join(destino, nombre)
        with zipfile.ZipFile(ruta_zip, "w", zipfile.ZIP_DEFLATED) as z:
            for archivo in sorted(os.listdir(ruta_sesion)):
                origen = os.path.join(ruta_sesion, archivo)
                if not os.path.isfile(origen):
                    continue
                dentro = os.path.basename(ruta_sesion) + "/" + archivo
                if actual and archivo == "fallo_grave.log":       # sin pasar aún por el filtro: se limpia línea a línea
                    with open(origen, encoding="utf-8", errors="replace") as f:
                        z.writestr(dentro, "\n".join(registro.limpiar(l) for l in f.read().splitlines()))
                else:
                    z.write(origen, dentro)
            if que:
                z.writestr(os.path.basename(ruta_sesion) + "/" + QUE_PASO, que + "\n")
        return ruta_zip
    except OSError:
        return None


def direccion_incidencia(archivo="", que=""):
    """La página para abrir una incidencia nueva, con el título y lo que se ha contado; sin datos personales.

    Desde la 1.8.6 (issue 152) dice qué archivo hay que adjuntar y cómo, porque llegaban incidencias con la plantilla vacía y
    sin el ZIP, y sin él no se sabe qué falló. Desde la 1.8.9 lo que pasó ya va escrito: lo pregunta el juego."""
    from . import VERSION
    adjuntar = tr("Falta adjuntar aquí el informe del fallo, y sin él no se puede saber qué falló: arrastra a este cuadro el archivo {a}, de la carpeta data, informes_fallo, "
                  "o pulsa el botón para adjuntar archivos, debajo del cuadro, y pega su ruta, que el juego ya ha copiado.").format(a=archivo or "ZIP")

    def direccion(texto):
        cuerpo = tr("Qué estaba haciendo y qué pasó:") + "\n\n" + texto + "\n\n" + adjuntar + "\n"
        return DONDE_ENVIAR + "/new?" + urllib.parse.urlencode({"title": tr("Fallo en la versión {v}").format(v=VERSION), "body": cuerpo})
    d, n = direccion(que), len(que)
    while len(d) > DIRECCION_MAXIMA and n > 100:                 # las tildes y otras letras ocupan más en la dirección
        n = n * 9 // 10
        d = direccion(que[:n].rstrip() + tr("... (sigue en {archivo}, dentro del informe)").format(archivo=QUE_PASO))
    return d


def copiar_ruta(ruta):
    """Copia la ruta del ZIP al portapapeles de Windows, para pegarla al adjuntar. Devuelve si se pudo."""
    if os.name != "nt":
        return False
    try:
        clip = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "clip.exe")
        subprocess.run([clip], input=ruta.encode("utf-16-le"), check=True, timeout=5,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def basta(texto):
    """¿Cuenta algo lo que se ha escrito? Unas pocas palabras: un «no va», unas letras al azar o nada no sirven para arreglar
    un fallo. En los idiomas que escriben una palabra con uno o dos signos, como el chino, con menos basta."""
    letras = [c for c in str(texto or "").lower() if c.isalnum()]
    return sum(3 if ord(c) > 0x2E80 else 1 for c in letras) >= LETRAS_MINIMAS and len(set(letras)) >= 5


def contar(app, ruta_sesion, escrito=""):
    """Lo primero, qué pasó, con las palabras de quien juega (1.8.9): llegaban incidencias con la plantilla vacía y sin el
    archivo. Sin contarlo no se prepara; Escape lo deja sin hacer."""
    def hecho(texto):
        if not basta(texto):
            app.son("error")
            contar(app, ruta_sesion, texto)
            app.decir(tr("Hace falta un poco más: cuenta qué estabas haciendo y qué pasó, aunque sea en una frase. Sin eso no se puede arreglar."), True)
            return
        preparar_y_decir(app, ruta_sesion, que=texto)
    app.abrir(EntradaTexto(app, tr("¿Qué estabas haciendo y qué pasó?"), hecho, inicial=escrito, maximo=QUE_MAXIMO,
                           ayuda=tr("Cuéntalo con tus palabras: dónde estabas, qué pulsaste, qué esperabas y qué pasó. Por ejemplo: «Iba en el coche, entré en el garaje y el juego se cerró». "
                                    "Va al principio del aviso y dentro del archivo, y tú lo ves antes de enviarlo. No escribas datos personales.")))


def _abrir_github(app, ruta, que):
    archivo = os.path.basename(ruta)
    if not app.pruebas:
        copiar_ruta(ruta)                                       # por si se ha copiado otra cosa entre medias
        try:
            abierto = webbrowser.open(direccion_incidencia(archivo, que))
        except (webbrowser.Error, OSError):
            registro.excepcion("registro", "No se pudo abrir el navegador para contar el fallo")
            abierto = False
        if not abierto:
            app.son("error")
            app.decir(tr("No se ha podido abrir el navegador. La página es {d}.").format(d=DONDE_ENVIAR), True)
            return
    app.decir(tr("Se abre GitHub con lo que has escrito. Antes de enviarlo, adjunta el archivo: pulsa el botón de adjuntar archivos y pega la ruta con Control V."), True)


def _abrir_carpeta(app, ruta):
    if not app.pruebas:
        try:
            os.startfile(os.path.dirname(ruta))
        except (OSError, AttributeError):
            app.son("error")
            app.decir(tr("No se ha podido abrir la carpeta. Está en data, {c}.").format(c=CARPETA), True)
            return
    app.decir(tr("Se abre la carpeta con el archivo {a}.").format(a=os.path.basename(ruta)), True)


def _copiar(app, ruta):
    if app.pruebas or copiar_ruta(ruta):
        app.son("menu_ajuste")
        app.decir(tr("Ruta copiada. Pégala en el cuadro del nombre del archivo."), True)
    else:
        app.son("error")
        app.decir(tr("No se ha podido copiar la ruta. El archivo está en data, {c}.").format(c=CARPETA), True)


def preparar_y_decir(app, ruta_sesion, que=""):
    """Prepara el informe, copia su ruta y abre un menú que dice que falta adjuntarlo. El navegador no se abre solo: taparía
    el aviso, que es lo que se perdía. Devuelve la ruta del ZIP o None."""
    que = registro.limpiar(que).strip()
    ruta = preparar(ruta_sesion, que=que)
    if not ruta:
        app.son("error")
        app.decir(tr("No se ha podido preparar el informe: no se puede escribir en la carpeta data."), True)
        return None
    registro.info("registro", "Informe de fallo preparado", sesion=os.path.basename(ruta_sesion))
    app.son("informe_fallo")
    copiado = False if app.pruebas else copiar_ruta(ruta)
    texto = tr("Informe preparado: el archivo {a}, en la carpeta data, {c}. No lleva datos personales, y no se ha enviado nada.").format(
        a=os.path.basename(ruta), c=CARPETA)
    if copiado:
        texto += " " + tr("Su ruta está copiada: al adjuntar, pégala en el cuadro del nombre del archivo.")
    ops = []
    if que:
        ops.append(Opcion(tr("Abrir GitHub con lo que has escrito, para adjuntar el archivo y enviarlo"), lambda: _abrir_github(app, ruta, que), callado=True,
                          ayuda=tr("Abre tu navegador con el aviso ya escrito. Falta que adjuntes tú el archivo: el juego no puede hacerlo por ti. "
                                   "Pulsa el botón de adjuntar archivos, pega la ruta con Control V, pulsa Intro y, cuando esté subido, envía el aviso.")))
    ops += [Opcion(tr("Abrir la carpeta donde está el archivo"), lambda: _abrir_carpeta(app, ruta), callado=True,
                   ayuda=tr("Para adjuntarlo desde ahí o enviarlo de otra manera, por ejemplo por Mastodon.")),
            Opcion(tr("Copiar otra vez la ruta del archivo"), lambda: _copiar(app, ruta), callado=True,
                   ayuda=tr("La ruta se pega en el cuadro del nombre del archivo al adjuntarlo.")),
            Opcion(tr("Terminar"), lambda: app.cerrar(m), ayuda=tr("El archivo se queda en la carpeta data, {c}, para cuando quieras.").format(c=CARPETA))]
    m = Menu(app, texto + " " + tr("Falta adjuntar el archivo: sin él no se puede saber qué falló"), ops)
    app.abrir(m)
    return ruta


def _nombre_sesion(nombre, fallo, actual):
    partes = nombre.split("_")
    fecha = partes[0] if partes else nombre
    hora = partes[1].replace("-", ":") if len(partes) > 1 else ""
    t = tr("Sesión del {fecha} a las {hora}").format(fecha=fecha, hora=hora)
    if "_editor" in nombre:
        t += tr(", del editor de mods")
    if actual:
        t += tr(", esta sesión")
    if fallo:
        t += tr(", se cerró por un fallo")
    return t


def menu(app):
    """Elegir la sesión y preparar su informe."""
    actual = registro.carpeta_sesion()
    lista = sesiones()
    if not lista:
        app.son("error")
        app.decir(tr("No hay ninguna sesión guardada en la carpeta data, logs."), True)
        return

    def hacer(ruta):
        def f():
            app.cerrar(m)
            contar(app, ruta)
        return f

    def solo_archivo():
        app.cerrar(m)
        preparar_y_decir(app, next((r for _, r, fallo in lista if fallo), lista[0][1]))
    ops = [Opcion(_nombre_sesion(n, fallo, ruta == actual), hacer(ruta),
                  ayuda=tr("Te pregunta qué pasó, comprime esta sesión en un ZIP en la carpeta data, {c}, y te deja abrir la página para contarlo. No envía nada solo.").format(c=CARPETA))
           for n, ruta, fallo in lista]
    ops.append(Opcion(tr("Solo preparar el archivo, sin contar nada ni abrir GitHub"), solo_archivo,
                      ayuda=tr("Para enviarlo tú de otra manera. Comprime la sesión más reciente que se cerró por un fallo o, si no hay ninguna, la última.")))
    m = Menu(app, tr("Preparar un informe de fallo: elige la sesión"), ops,
             intro=tr("La primera es la más reciente. Si el juego se cerró, elige la que dice que se cerró por un fallo"))
    app.abrir(m)


def ofrecer_tras_fallo(app):
    """Al abrir el juego después de un cierre inesperado, una vez por sesión cerrada, ofrece preparar el informe."""
    cfg = app.cfg
    antes = ""
    if getattr(app, "entrada_recien", False):              # se acaba de poner solo el modo compatible del teclado (1.8.4)
        app.entrada_recien = False
        from . import entrada_compatible
        antes = entrada_compatible.aviso() + " "
    if not cfg["informe_tras_fallo"]:
        if antes:
            app.decir(antes.strip())
        return
    ultimo = ultimo_fallo()
    if not ultimo or cfg["fallo_avisado"] == ultimo[0]:
        if antes:
            app.decir(antes.strip())
        return
    cfg["fallo_avisado"] = ultimo[0]
    cfg.guardar()
    nombre, ruta = ultimo

    def si():
        app.cerrar(m)
        contar(app, ruta)

    def no():
        app.cerrar(m)
    m = Menu(app, antes + tr("La última vez el juego se cerró por un error. ¿Preparas un informe del fallo para ayudar a arreglarlo?"), [
        Opcion(tr("Sí, preparar el informe"), si, ayuda=tr("Te pregunta qué pasó, comprime el registro de aquella sesión, sin datos personales, en la carpeta data, {c}, y te deja abrir la página para contarlo en GitHub. "
                                                            "No se envía nada solo.").format(c=CARPETA)),
        Opcion(tr("Ahora no"), no, ayuda=tr("No vuelve a preguntar por este fallo. El informe se prepara cuando quieras en Opciones, Registro para informar de fallos.")),
    ])
    app.abrir(m)
