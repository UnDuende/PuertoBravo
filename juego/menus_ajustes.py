"""Música, manual, sonidos, packs, teclado, ayuda de teclas, volúmenes y sucesos.

Sale de juego/menus_juego.py (issue 102, 1.8.5). menus_juego lo vuelve a importar: todo se llama como antes."""
from .i18n import tr
import os
from . import ayuda, i18n, packs, rutas, sucesos_entorno
from .menus import Menu, Opcion
from . import opciones_serie as serie      # si cada opción es nueva, está cambiada o de serie
from . import ayuda_teclas as _ayuda_teclas


def _canciones_txt(app):
    try:
        n = sum(1 for f in os.listdir(app.radio.usuario) if f.lower().endswith(rutas.EXT_AUDIO))
    except OSError:
        n = 0
    return tr("está vacía") if n == 0 else tr("tiene una canción") if n == 1 else tr('tiene {n} canciones').format(n=(n))


def abrir_mi_musica(app):
    """Abre en el Explorador la carpeta de la emisora Mi música, creándola si falta."""
    ruta = app.radio.usuario
    try:
        os.makedirs(ruta, exist_ok=True)
        os.startfile(ruta)
        app.decir(tr('Carpeta de mi música abierta en el Explorador de Windows. Ahora {_canciones_txt}. Copia en ella tus canciones y sintoniza Mi música en la radio de un vehículo.').format(_canciones_txt=(_canciones_txt(app))), True)
    except (OSError, AttributeError):
        app.son("error")
        app.decir(tr('No he podido abrir la carpeta. Está en {ruta}').format(ruta=(ruta)), True)


def mi_musica(app):
    """Cómo poner tu propia música, paso a paso y sin nombrar carpetas internas: la carpeta la abre el juego."""
    md = getattr(app, "mando", None)
    con_mando = md is not None and md.conectado
    pasos = [
        tr("Uno. Elige más abajo Abrir la carpeta de mi música. Se abre una ventana de Windows con una carpeta: es la de tus canciones. El juego sigue abierto detrás."),
        tr("Dos. Copia ahí tus canciones, como en cualquier carpeta: búscalas en tu ordenador, cópialas con Control C y pégalas en esa ventana con Control V. "
        "Valen archivos mp3, ogg, flac y wav. También puedes pegar carpetas enteras."),
        tr("Tres. Vuelve al juego con Alt y Tabulador. No hace falta cerrarlo ni reiniciarlo."),
        tr("Cuatro. Sube a cualquier vehículo y cambia de emisora, ") + (tr("con la combinación del mando que dice la ayuda, ") if con_mando else tr("con la R, "))
        + (tr("hasta oír Mi música. Ahí, Alt y el punto pasan a la canción siguiente, y Alt y la coma a la anterior; la R sigue a la emisora siguiente, y Alt R vuelve a la anterior. "
              "Si tienes el reproductor con auriculares, también suena a pie.") if app.cfg["radio_una_parada"] else
           tr("hasta oír Mi música. Dentro de Mi música, la misma tecla pasa a la canción siguiente. Si tienes el reproductor con auriculares, también suena a pie.")),
        tr("Tus canciones no salen de tu ordenador: en un servidor en línea nadie las oye, y las actualizaciones del juego no las tocan."),
    ]
    ops = [Opcion(t.rstrip("."), ayuda=tr("Es un paso de la explicación: Intro lo vuelve a leer. La opción que abre la carpeta está después del último paso.")) for t in pasos]               # el menú pone el punto
    ops.append(Opcion(lambda: tr('Abrir la carpeta de mi música: {_canciones_txt}').format(_canciones_txt=(_canciones_txt(app))), lambda: abrir_mi_musica(app),
                      ayuda=tr("Abre la carpeta en el Explorador de Windows, y la crea si no existe. Al volver a este menú dice cuántas canciones hay.")))
    ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
    m = Menu(app, tr("Mi música: cómo poner tus canciones en la radio. Son cuatro pasos: recórrelos con las flechas"), ops)
    app.abrir(m)


def abrir_manual(app):
    ruta = i18n.doc("manual")
    try:
        os.startfile(ruta)
        app.decir(tr("Abriendo el manual en tu navegador."), True)
    except (OSError, AttributeError):
        app.son("error")
        app.decir(tr("No se encontró el manual. Está en la carpeta data, docs."), True)


def grupos_de_sonidos(nombres):
    """Los sonidos, repartidos en los grupos del catálogo: [(título, [sonido, ...]), ...], cada grupo por orden alfabético del
    nombre que se dice. Es la misma clasificación para Aprender los sonidos, para el volumen de cada sonido y para la guía.
    Ninguno se queda fuera: el que no esté en el catálogo va a «Otros sonidos». Las canciones de la radio y la música no entran."""
    from . import catalogo_sonidos as cat
    return cat.clasificar(nombres)


def sonidos_aprender(nombres):
    """Lo que enseña Aprender los sonidos: [(título del grupo, [(sonido, texto), ...]), ...]. Primero los más importantes,
    en el orden en que conviene aprenderlos, y después todos, por grupos, cada uno con su nombre y su explicación."""
    from . import catalogo_sonidos as cat
    return ([(tr("Los más importantes"), [(s, cat.texto_aprender(s, suelto=True)) for s in cat.importantes(nombres)])]
            + [(titulo, [(s, cat.texto_aprender(s)) for s in lista]) for titulo, lista in cat.clasificar(nombres)])


def _n_sonidos(n):
    return tr("1 sonido") if n == 1 else tr('{n} sonidos').format(n=(n))


def buscar_sonido(app, mostrar):
    """Pide una palabra y enseña los sonidos que la tienen en el nombre o en la explicación, sin contar tildes ni mayúsculas.
    mostrar(texto, [(sonido, título de su grupo), ...]) abre la lista. Con mando se escribe con la rueda de letras."""
    from . import catalogo_sonidos as cat
    from .menus import EntradaTexto

    def hecho(texto):
        texto = (texto or "").strip()
        if not texto:
            app.decir(tr("No has escrito nada."), True)
            return
        hallados = cat.buscar(texto, app.mez.sonidos)
        if not hallados:
            app.son("error")
            app.decir(tr('Ningún sonido tiene {texto} en el nombre ni en la explicación. Prueba con otra palabra, o con menos letras.').format(texto=(texto)), True)
            return
        mostrar(texto, hallados)
    app.abrir(EntradaTexto(app, tr("Buscar un sonido. Escribe parte de su nombre o de lo que significa"), hecho, maximo=40,
                           ayuda=tr("Vale una palabra o un trozo: por ejemplo sirena, puerta o policía. Da igual escribirlo con tildes o sin ellas, y en mayúsculas o en minúsculas. "
                                 "Con varias palabras, salen los sonidos que las tienen todas.")))


MUESTRA_PACK = "_pack_muestra"                # la muestra que suena al elegir pack con las flechas, sin cargarlo entero (1.8.4)


MUESTRA_APRENDER = "_aprender_muestra"        # el nombre con el que suena el sonido de otro pack en Aprender los sonidos


def pack_aprender(cfg):
    """El pack que se escucha en Aprender los sonidos (1.8.4): el id de un pack, o "" para los de serie. Con «actual», o si
    el que elegiste ya no está instalado, el que usas en el juego."""
    from . import packs
    elegido = cfg["aprender_pack"]
    if elegido == "actual" or (elegido and not packs.instalado(elegido)):
        return pack_usado(cfg)
    return elegido


def pack_usado(cfg):
    """El pack que usas en el juego, o "" si son los de serie (o el elegido ya no está instalado)."""
    from . import packs
    return cfg["pack_sonidos"] if packs.instalado(cfg["pack_sonidos"]) else ""


def nombre_pack_aprender(app):
    """«Realista, pack normal...», «los de serie»; y si es el que usas, lo dice."""
    from . import packs
    cfg = app.cfg
    p = pack_aprender(cfg)
    if not p:
        txt = tr("los de serie")
    else:
        pk = next((x for x in packs.listar() if x["id"] == p), None)
        txt = tr("{nombre}, {clase}").format(nombre=pk["nombre"], clase=packs.clase_txt(pk["clase"])) if pk else p
    usas = pack_usado(cfg)
    if cfg["aprender_pack"] == "actual":
        return tr("{pack}, el que usas en el juego").format(pack=txt)
    return txt + (tr(", el que usas en el juego") if p == usas else tr(", no es el que usas"))


def sonidos(app):
    """Aprender los sonidos: todos los del juego. Primero los más importantes y después todos, por grupos, y un buscador.
    Arriba se elige de qué pack se escuchan (1.8.4, foro 861), sin cambiar el que usas; con uno extendido, sus sonidos de
    más van en un grupo propio; y con Usar este pack en el juego te quedas con él."""
    from . import packs
    cfg = app.cfg

    def tocar(s):
        def hacer():
            p = pack_aprender(cfg)
            usas = pack_usado(cfg)
            if p == usas and s in app.mez.sonidos:
                app.mez.sonar(s, cat="interfaz", vol=0.9)                # el del pack que usas: tal como suena en el juego
                return
            d, del_pack = packs.muestra(p, s, cfg)
            if d is None:
                d = packs.muestra_de_serie(s, cfg) if p != usas else None
            if d is None:
                if s in app.mez.sonidos:
                    app.mez.sonar(s, cat="interfaz", vol=0.9)
                else:
                    app.son("menu_borde")
                return
            app.mez.registrar(MUESTRA_APRENDER, d)
            app.mez.sonar(MUESTRA_APRENDER, cat="interfaz", vol=0.9)
            if p and not del_pack:
                app.decir(tr("Este pack no lo trae: suena el de serie."), False)
        return hacer

    def lista_(titulo, pares, intro=tr("Pulsa Intro sobre cada elemento para escuchar su sonido. Una letra salta al siguiente que empieza por ella")):
        m = Menu(app, f"{titulo}, {_n_sonidos(len(pares))}", [Opcion(texto, tocar(s), callado=True, ayuda=tr("Intro lo hace sonar otra vez, del pack que has elegido arriba en Aprender los sonidos. Su volumen se ajusta en Opciones, Sonido y música, Ajustar el volumen de cada sonido.")) for s, texto in pares] + [Opcion(tr("Volver"), lambda: app.cerrar(m))],      # solo suena el sonido que se está aprendiendo
                 intro=intro)
        app.abrir(m)

    def hallados(texto, lista):
        from . import catalogo_sonidos as cat
        lista_(tr('Sonidos con {texto}').format(texto=(texto)), [(s, tr('{nombre}, del grupo {titulo}. {describir}').format(nombre=(cat.nombre(s)), titulo=(titulo), describir=(cat.describir(s)))) for s, titulo in lista],
               intro=tr("Pulsa Intro sobre cada uno para escucharlo"))

    def cambiar(d):
        ids = ["actual", ""] + [pk["id"] for pk in packs.listar()]
        actual = cfg["aprender_pack"] if cfg["aprender_pack"] in ids else "actual"
        cfg["aprender_pack"] = ids[(ids.index(actual) + d) % len(ids)]
        cfg.guardar()
        principal_.refrescar(False)                  # el menú lee después la opción: el pack, su clase y si es el que usas

    def usar():
        p = pack_aprender(cfg)
        if p == cfg["pack_sonidos"]:
            app.decir(tr("Ya es el pack que usas en el juego."), True)
            return
        cfg["pack_sonidos"] = p
        cfg["aprender_pack"] = "actual"
        app.recargar_sonidos()
        cfg.guardar()
        app.son("guardado")
        principal_.refrescar(False)
        c = (app.info_sonidos or {}).get("clase")
        app.decir(tr("Hecho: ahora usas {pack} en el juego.").format(pack=nombre_pack_aprender(app).split(",")[0])
                  + (" " + packs.clase_txt(c) + tr(". Sus opciones están en Opciones, Sonido y música, debajo de Pack de sonidos.") if p and c and c["tipo"] == "extendido" else ""), True)

    juego = packs.sonidos_del_juego()

    def del_juego():
        """Los sonidos que se aprenden por grupos: los del juego y los de los mods; los extendidos del pack, aparte."""
        return [s for s in app.mez.sonidos if s != MUESTRA_APRENDER and (s in juego or not packs.extra(s, juego))]

    def ops():
        partes = sonidos_aprender(del_juego())
        r = [Opcion(lambda: tr("Escuchar los sonidos de: {pack}").format(pack=nombre_pack_aprender(app)), ajuste=cambiar,
                    ayuda=tr("Con las flechas izquierda y derecha eliges de qué pack escuchas los sonidos aquí: el que usas en el juego, los de serie o cualquier pack instalado. "
                             "No cambia el pack del juego, así puedes comparar cómo suena cada sonido en cada pack antes de elegir. Si un pack no trae un sonido, suena el de serie y se dice. "
                             "Con un pack extendido aparece abajo el grupo de sus sonidos extendidos. Se recuerda para la próxima vez."))]
        r += [Opcion(f"{titulo}: {_n_sonidos(len(lista))}", (lambda titulo=titulo, lista=lista: lista_(titulo, lista)),
                     ayuda=tr("Los que más se oyen y más ayudan a orientarse, en el orden en que conviene aprenderlos.") if k == 0
                     else tr("Dentro, los sonidos van por orden alfabético de su nombre."))
              for k, (titulo, lista) in enumerate(partes)]
        r.insert(2, Opcion(tr("Buscar un sonido"), lambda: buscar_sonido(app, hallados),
                           ayuda=tr("Escribe parte del nombre de un sonido o de lo que significa, y te salen los que coinciden, cada uno con su grupo. No hace falta poner las tildes.")))
        from . import catalogo_sonidos as cat
        ext = packs.extendidos_de(pack_aprender(cfg))
        if ext:
            que = {"lejos": tr("oído de lejos"), "interior": tr("oído desde dentro de un local")}
            pares = [(n, tr("{nombre}, {como}. {describir}").format(nombre=cat.nombre(b), como=que[k], describir=cat.describir(b)) if b
                      else tr("Pitido de oídos {n}. Lo que se oye tras un estallido muy cercano, si está activado en Opciones, Sonido y música.").format(n=n.rsplit("_", 1)[-1]))
                     for n, k, b in ext]
            r.append(Opcion(tr("Sonidos extendidos de este pack: {n}").format(n=_n_sonidos(len(pares))), lambda pares=pares: lista_(tr("Sonidos extendidos de este pack"), pares),
                            ayuda=tr("Lo que trae de más un pack extendido: disparos y explosiones oídos de lejos y desde dentro de un local, y pitidos de oídos. El juego los usa solos, según sus opciones de Opciones, Sonido y música.")))
        if pack_aprender(cfg) != pack_usado(cfg):
            r.append(Opcion(tr("Usar este pack en el juego"), usar,
                            ayuda=tr("Pone en el juego el pack que estás escuchando aquí, igual que en Opciones, Sonido y música, Pack de sonidos. Se puede cambiar cuando quieras.")))
        return r + [Opcion(tr("Volver"), lambda: app.cerrar(principal_))]

    total = sum(len(lista) for _, lista in sonidos_aprender(del_juego())[1:])
    principal_ = Menu(app, tr("Aprender los sonidos"), ops,
                      intro=tr('El juego tiene {total} sonidos. Arriba eliges de qué pack los escuchas; después están los más importantes, Buscar un sonido y todos, por grupos y en orden alfabético. Pulsa Intro para entrar en un grupo').format(total=(total)))
    app.abrir(principal_)


def opciones_teclado(app):
    """Cambiar con qué tecla se hace cada función del juego."""
    from . import teclado
    cfg = app.cfg

    def cambiar(funcion, que):
        def abrir():
            def elegida(k):
                desplazada = teclado.cambiar(cfg, funcion, k)
                cfg.guardar()
                app.son("guardado")
                extra = tr(' Lo que hacía {nombre} pasa a {nombre2}.').format(nombre=(teclado.nombre(k)), nombre2=(teclado.nombre(teclado.tecla_de(cfg, desplazada)))) if desplazada is not None else ""
                app.decir(tr('Hecho: {v}, con {nombre}.{extra}').format(v=(que.split(':')[0].split('.')[0]), nombre=(teclado.nombre(k)), extra=(extra)), True)
            app.abrir(teclado.Captura(app, tr('Tecla nueva para: {v}').format(v=(que.split('.')[0])), elegida))
        return abrir

    def restablecer():
        teclado.restablecer(cfg)
        cfg.guardar()
        app.decir(tr("Teclas originales restablecidas."), True)

    def ops():
        def en_menus(_d=1):
            cfg["teclas_menus"] = not cfg["teclas_menus"]
            cfg.guardar()
        lista = [Opcion(lambda: tr('Teclas cambiadas: {len}').format(len=(len(teclado.cambios(cfg)))),
                        ayuda=tr("Cuántas funciones tienes ahora con una tecla distinta de la original. Debajo, cada función dice con qué tecla va.")),
                 serie.marcar(app, Opcion(lambda: tr('Usar también las teclas cambiadas en los menús y los diálogos: {v}').format(v=(tr('sí') if cfg['teclas_menus'] else tr('no'))), ajuste=en_menus,
                        ayuda=tr("Con sí, si has puesto el movimiento en otras teclas, los menús también se recorren con ellas. Sirve, por ejemplo, si tu lector de pantalla se queda con las flechas. "
                              "Al escribir un texto las teclas son siempre las normales. Si te lías, Restablecer las teclas originales lo deja todo como estaba.")), "teclas_menus")]
        for cid, titulo, que, dentro in teclado.por_categorias():         # en bloques (1.8.5, foro 976): nada de una lista infinita
            lista.append(Opcion(tr('{titulo}: {n} teclas').format(titulo=titulo, n=len(dentro)), bloque(titulo, dentro),
                                ayuda=que + " " + tr("Intro abre el bloque. Dentro, cada función dice con qué tecla va, y F1 la explica.")))
        lista.append(Opcion(tr("Todas las teclas, en una sola lista"), bloque(tr("Todas las teclas"), teclado.funciones(), con_ctx=True),
                            ayuda=tr("Las mismas funciones de los bloques, todas seguidas, como antes.")))
        lista.append(Opcion(tr("Restablecer las teclas originales"), restablecer, ayuda=tr("Devuelve todas las funciones a su tecla de siempre y lo guarda al momento.")))
        return lista

    def bloque(titulo, dentro, con_ctx=False):
        def ops_bloque():
            r = []
            for k, ctx, que in dentro:
                pre = f"{ctx}. " if con_ctx else ""
                r.append(Opcion(lambda k=k, ctx=ctx, que=que, pre=pre: f"{pre}{teclado.nombre(k).capitalize()}"
                                + (tr(', ahora con {nombre}').format(nombre=teclado.nombre(teclado.tecla_de(cfg, k))) if teclado.tecla_de(cfg, k) != k else "") + f": {que}",
                                cambiar(k, que),
                                ayuda=f"{ctx}: {que}. " + tr("Intro, y después pulsa la tecla que quieres usar. Las dos teclas se intercambian, así que ninguna función se queda sin tecla. "
                                                            "Las combinaciones con Mayúsculas siguen a su tecla: si mueves la P, Mayúsculas P va con ella.")))
            return r
        return lambda: app.abrir(Menu(app, titulo, ops_bloque, intro=tr("Elige una función y pulsa Intro para cambiar su tecla. F1 la explica")))
    app.abrir(Menu(app, tr("Teclado: cambiar las teclas"), ops, al_cerrar=cfg.guardar,
                   intro=tr("Las teclas van por bloques: entra en uno con Intro. No se pueden cambiar Escape, Intro, F1, F12, la Mayúsculas derecha ni las teclas de control y alt")))


def teclas_y_mando(app, abrir_mando):
    """Opciones, Teclas y mando (1.8.5): cambiar las teclas, el mando y consultar lo que tienes, todo junto."""
    def ops():
        return [Opcion(tr("Teclado: cambiar las teclas"), lambda: opciones_teclado(app),
                       ayuda=tr("Las teclas por categorías: elige con qué tecla se hace cada cosa. Sirve si tu teclado es distinto, si juegas con una mano o si alguna tecla choca con tu lector de pantalla.")),
                Opcion(tr("Mando: botones, nombres y vibración"), abrir_mando,
                       ayuda=tr("Mandos de Xbox, PlayStation, Nintendo y compatibles: cambiar los botones por funciones o botón a botón, cómo se llaman los botones y la vibración.")),
                Opcion(tr("Consultar las teclas y los botones"), lambda: ayuda_teclas(app, "todo"),
                       ayuda=tr("El teclado y el mando por categorías, con lo que tienes ahora: lo de serie o lo que hayas cambiado.")),
                Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))]
    m = Menu(app, tr("Teclas y mando"), ops, intro=tr("El teclado, el mando y consultar lo que tienes"))
    app.abrir(m)


def ayuda_teclas(app, contexto, con_mando=None):
    """Teclas y mando, por categorías (ayuda_teclas.py, 1.8.5). Con F1 jugando, con_mando dice si se pulsó desde el mando."""
    _ayuda_teclas.abrir(app, contexto, con_mando)


class MenuVolumenes(Menu):
    """Un menú de sonidos con su volumen: además de lo de cualquier menú, Suprimir devuelve el sonido elegido a su volumen de serie."""

    def tecla(self, ev):
        import pygame
        if ev.key == pygame.K_DELETE:
            quitar = getattr(self.opciones[self.i], "restablecer", None) if self.opciones else None
            if quitar:
                quitar()
            else:
                self.app.son("menu_borde")
            return
        super().tecla(ev)


def volumen_sonidos(app):
    """El volumen de cada sonido, por los mismos grupos que Aprender los sonidos: Intro escucha y las flechas ajustan ese sonido.
    Se puede buscar un sonido, ver los que están cambiados y restablecer uno, un grupo o todos."""
    from . import catalogo_sonidos as cat
    cfg = app.cfg

    def tocar(s):
        return lambda: app.mez.sonar(s, cat="interfaz", vol=0.9)

    def cambiados(nombres):
        return [s for s in nombres if packs.cambiado(cfg, s)]

    def quitar(nombres):
        """Devuelve esos sonidos a su volumen de serie y guarda. Dice cuántos estaban cambiados."""
        n, recargar = packs.restablecer(app.mez, cfg, nombres)
        if recargar:
            app.recargar_sonidos()
        cfg.guardar()
        return n

    def op(s, prefijo=None):
        def aj(d):
            packs.ajustar(app.mez, cfg, s, d)
            tocar(s)()

        def texto():
            pct = int(round(packs.factor(cfg, s) * 100))
            return tr('{v}: {pct} por ciento').format(v=(prefijo or cat.nombre(s)), pct=(pct)) + (tr(", cambiado") if pct != 100 else "")

        def restablecer():
            if quitar([s]):
                tocar(s)()
                app.decir(tr('{nombre} vuelve al 100 por ciento.').format(nombre=(cat.nombre(s))), True)
            else:
                app.son("menu_borde")
                app.decir(tr('{nombre} ya está al 100 por ciento.').format(nombre=(cat.nombre(s))), True)
        o = Opcion(texto, tocar(s), ajuste=aj, callado=True,
                   ayuda=tr('Archivo {s}. {describir} Intro lo hace sonar. Izquierda y derecha lo bajan o lo suben, del 30 al 200 por ciento. Suprimir lo devuelve al 100.').format(s=(s), describir=(cat.describir(s))))
        o.restablecer = restablecer
        return o

    def lista_(titulo, nombres, prefijos=None, que=tr("este grupo")):
        def restablecer():
            n = quitar(nombres)
            if n:
                app.son("guardado")
            app.decir(tr('{_n_sonidos} de {que} vuelven a su volumen de serie.').format(_n_sonidos=(_n_sonidos(n)), que=(que)) if n > 1 else tr('Un sonido de {que} vuelve a su volumen de serie.').format(que=(que)) if n
                      else tr('En {que} no hay ningún sonido cambiado.').format(que=(que)), True)

        def titulo_():
            n = len(cambiados(nombres))
            return f"{titulo}, {_n_sonidos(len(nombres))}" + (tr(', cambiados: {n}').format(n=(n)) if n else "")
        m = MenuVolumenes(app, titulo_, [op(s, (prefijos or {}).get(s)) for s in nombres]
                          + [Opcion(lambda: tr('Restablecer {que}. Cambiados: {len}').format(que=(que), len=(len(cambiados(nombres)))), restablecer,
                                    ayuda=tr("Devuelve al 100 por ciento todos los sonidos de esta lista. Los demás no se tocan.")),
                             Opcion(tr("Volver"), lambda: app.cerrar(m))],
                          al_cerrar=cfg.guardar, intro=tr("Intro para escuchar. Izquierda y derecha para ajustar. Suprimir devuelve ese sonido al 100 por ciento"))
        app.abrir(m)

    def hallados(texto, lista):
        lista_(tr('Sonidos con {texto}').format(texto=(texto)), [s for s, _ in lista], {s: tr('{nombre}, del grupo {titulo}').format(nombre=(cat.nombre(s)), titulo=(titulo)) for s, titulo in lista}, que=tr("esta búsqueda"))

    def ver_cambiados():
        """Los que no están a su volumen de serie, de todos los grupos: Intro devuelve uno al 100 por ciento."""
        def uno(s, titulo):
            def hacer():
                quitar([s])
                tocar(s)()
                if cambiados(app.mez.sonidos):
                    m.refrescar(False)
                    app.decir(tr('{nombre} vuelve al 100 por ciento. {texto}').format(nombre=(cat.nombre(s)), texto=(m.opciones[m.i].texto)), True)
                else:
                    app.cerrar(m)
                    app.decir(tr('{nombre} vuelve al 100 por ciento. Ya no queda ningún sonido cambiado.').format(nombre=(cat.nombre(s))), True)
            return Opcion(lambda: tr('Restablecer {nombre}, del grupo {titulo}: está al {int} por ciento').format(nombre=(cat.nombre(s)), titulo=(titulo), int=(int(round(packs.factor(cfg, s) * 100)))), hacer, callado=True,
                          ayuda=tr('Archivo {s}. {describir} Intro lo devuelve al 100 por ciento y lo hace sonar. Para ajustarlo de otra forma, búscalo en su grupo.').format(s=(s), describir=(cat.describir(s))))

        def ops():
            return ([uno(s, titulo) for titulo, lista in grupos for s in cambiados(lista)]
                    + [Opcion(tr("Restablecerlos todos"), lambda: (app.cerrar(m), restablecer_todos()),
                              ayuda=tr("Devuelve al 100 por ciento todos los sonidos cambiados, de todos los grupos, y cierra esta lista.")), Opcion(tr("Volver"), lambda: app.cerrar(m))])
        if not cambiados(app.mez.sonidos):
            app.son("menu_borde")
            app.decir(tr("No tienes ningún sonido cambiado: todos están a su volumen de serie."), True)
            return
        m = Menu(app, lambda: tr('Sonidos cambiados, {_n_sonidos}').format(_n_sonidos=(_n_sonidos(len(cambiados(app.mez.sonidos))))), ops, al_cerrar=cfg.guardar,
                 intro=tr("Pulsa Intro sobre uno para devolverlo a su volumen de serie"))
        app.abrir(m)
    grupos = grupos_de_sonidos(app.mez.sonidos)

    def restablecer_todos():
        n = len(cambiados(app.mez.sonidos))
        cfg["vol_sonidos"].clear()
        cfg.guardar()
        app.recargar_sonidos()
        app.decir(tr("Todos los sonidos vuelven a su volumen normal.") if n else tr("Ningún sonido estaba cambiado: todos siguen a su volumen normal."), True)

    def grupo_txt(titulo, v):
        def texto():
            n = len(cambiados(v))
            return f"{titulo}: {_n_sonidos(len(v))}" + (tr(', cambiados: {n}').format(n=(n)) if n else "")
        return texto
    ops = [Opcion(tr("Buscar un sonido"), lambda: buscar_sonido(app, hallados),
                  ayuda=tr("Escribe parte del nombre de un sonido o de lo que significa, y te salen los que coinciden, cada uno con su grupo y su volumen, listos para ajustar. No hace falta poner las tildes.")),
           Opcion(lambda: tr('Sonidos cambiados: {len}').format(len=(len(cambiados(app.mez.sonidos)))), ver_cambiados,
                  ayuda=tr("La lista de los sonidos que no están a su volumen de serie, de todos los grupos. Dentro, Intro devuelve uno al 100 por ciento."))]
    ops += [Opcion(grupo_txt(titulo, v), (lambda titulo=titulo, v=v: lista_(titulo, v)),
                   ayuda=tr("Dentro, los sonidos van por orden alfabético de su nombre. Una letra salta al siguiente que empieza por ella.")) for titulo, v in grupos]
    ops.append(Opcion(lambda: tr('Restablecer todos. Tienes {_n_sonidos} {v}').format(_n_sonidos=(_n_sonidos(len(cambiados(app.mez.sonidos)))), v=(tr('ajustado') if len(cambiados(app.mez.sonidos)) == 1 else tr('ajustados'))), restablecer_todos,
                      ayuda=tr("Devuelve todos los sonidos del juego al 100 por ciento.")))
    principal_ = Menu(app, tr("Ajustar el volumen de cada sonido"), ops + [Opcion(tr("Volver"), lambda: app.cerrar(principal_))], al_cerrar=cfg.guardar,
                      intro=tr("Los sonidos están por los mismos grupos que en Aprender los sonidos. Cada uno se ajusta del 30 al 200 por ciento de su volumen de serie, "
                            "y encima se aplican los volúmenes generales de efectos, de ambiente y de avisos. Pulsa Intro para entrar en un grupo"))
    app.abrir(principal_)


# ======================================================================= opciones
def menu_sucesos(app):
    """Opciones, Qué sucesos callejeros salen (issue 41): cada suceso de los datos, con sí o no. Se guarda en
    sucesos_apagados, por su id, así que vale también para los de los mods."""
    cfg = app.cfg
    sucesos = [s for s in (getattr(app, "datos", None) or {}).get("sucesos") or [] if isinstance(s, dict) and s.get("id")]

    def opcion(s):
        def aj(d):
            apagados = [x for x in cfg["sucesos_apagados"] if x != s["id"]]
            if s["id"] not in cfg["sucesos_apagados"]:
                apagados.append(s["id"])
            cfg["sucesos_apagados"] = apagados
        ayuda_ = str(s.get("ayuda") or "") or (tr("Con enemigos: hay que pelear.") if s.get("violento") else tr("Sin enemigos."))
        if s.get("mapas"):
            ayuda_ += " " + tr("Solo sale en algunas localidades.")
        ayuda_ += " " + sucesos_entorno.ayuda_suceso(s)      # dónde sale, y si vale en un servidor
        return Opcion(lambda: f"{s.get('nombre', s['id'])}: {tr('no') if s['id'] in cfg['sucesos_apagados'] else tr('sí')}", ajuste=aj, ayuda=ayuda_)
    ops = [opcion(s) for s in sucesos] or [Opcion(tr("No hay sucesos callejeros en los datos."))]
    m = Menu(app, tr("Qué sucesos callejeros salen"), ops + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve al menú de opciones. También sirve Escape."))],
             al_cerrar=cfg.guardar, intro=tr("Cambia cada uno con las flechas izquierda y derecha. Con no, ese suceso no sale nunca. Los sucesos solo salen con la opción Sucesos callejeros al azar en sí"))
    app.abrir(m)
