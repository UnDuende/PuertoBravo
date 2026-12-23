"""Menús de los lugares de la ampliación: viajes, barcos, banco, ocio y comercios."""
from .i18n import tr
import math
import random

from . import banco_intereses, contenido, contratos, epocas, ficha_vehiculo, mundo as M, cruces, carretera, carretera_viaje, menus_contrabando, oficios_jugados
from .extras import agua_de
from .formato import euros
from .menus import Menu, Opcion, pedir_numero

PELICULAS = [
    tr("«El último tranvía»: un drama lentísimo en el que no pasa nada, pero pasa muy bien."),
    tr("«Tiburones en la Gran Vía»: tan mala que el público aplaude de pie."),
    tr("«Amor en el desguace»: lloras, y no sabes si de pena o de risa."),
    tr("«El comisario honrado»: ciencia ficción, según el señor de la butaca de al lado."),
    tr("«Rápidos y jubilados»: persecuciones en utilitario a cuarenta por hora. Una joya."),
    tr("«La venganza del boquerón»: cine de terror marinero. Sales con hambre."),
]
def _menu(p, l, ops, intro=None, clase=Menu):
    ops = __import__("juego.golpes_oficios", fromlist=["x"]).con_lugar(p, l, ops)      # uniformes, retos a navaja, sitios, materiales, asignaturas (1.8.3)
    ops = oficios_jugados.con_lugar(p, l, ops)                   # los oficios, los deportes, los alquileres... como en menus_lugar._menu_lugar
    m = clase(p.app, lambda: tr('{nombre}. Tienes {dinero} euros').format(nombre=(l.nombre), dinero=(p.j.dinero)), ops, intro=intro)
    p.app.abrir(m)
    return m


def _policia_cerca(p, radio=60):
    x, y = p.pos()
    return any(e.tipo == "policia" and not e.muerto and e.dist(x, y) < radio for e in p.personas) or \
        any(p.es_patrulla(o) and o.dist(x, y) < radio for o in p.vehiculos)


# ======================================================================== viajes
def salida(p, l):
    app = p.app
    j = p.j
    dest = p.lug(l.get("a_lugar"))
    if dest is None:
        app.decir(tr('{nombre}. La carretera está cortada.').format(nombre=(l.nombre)), True)
        return
    if l.get("a_pie"):
        dest = epocas.destino_vuelta(p, dest)[0]                   # el baúl en tu casa: al cerrar el diario, vuelves allí (1.8.4)
    mapa = p.mapas[dest.mapa]
    horas = float(l.get("horas", 1))
    if not p.mapa_jugable(dest.mapa):                            # una expansión que solo se juega sin conexión
        app.son("error")
        app.decir(f"{l.nombre}. " + p.aviso_sin_conexion(dest.mapa), True)
        return
    if l.get("a_pie"):                                           # una puerta a otro mapa que se cruza andando (el baúl de New Calder, 1.8.3)
        return _salida_a_pie(p, l, dest, mapa, horas)
    if not j.veh:
        final = p.lug(p.gps["final"]) if p.gps and p.gps.get("final") else None
        estacion_aqui = next((e for e in p.mundo.lugares.values() if e.tipo == "estacion"), None)
        texto = (tr('{nombre}. Por aquí se va a {nombre2}, pero solo en un vehículo: llega hasta aquí al volante, de cualquier coche o moto, y pulsa Intro sin bajarte.').format(nombre=(l.nombre), nombre2=(mapa.nombre)))
        if estacion_aqui is None:
            app.decir(texto + tr(" Aquí no hay estación de autobuses."), True)
        elif final is not None and p.conexion_hacia(final.mapa) is not l:        # ibas de viaje: a pie, el GPS te lleva al autobús
            app.decir(texto + tr(" A pie se viaja en autobús."), True)
            p.gps_a_lugar(final, callar=True)
        else:
            app.decir(texto + tr(' A pie se viaja en autobús, desde {nombre}: márcala con la tecla L, en Viajes.').format(nombre=(estacion_aqui.nombre)), True)
        return
    if j.estrellas and _policia_cerca(p):
        app.son("error")
        app.decir(tr("¡Con la policía pegada no puedes salir a la carretera! Despístalos primero."), True)
        return
    corte = p.salida_cortada(l)                                  # con el nivel más alto, un control corta la carretera (persecucion.py)
    if corte:
        app.son("error")
        app.decir(corte, True)
        return

    def ir():
        app.cerrar(m)
        x, y, d = mapa.plaza_junto_a(dest)
        x, y = (x, mapa.carril("H", mapa._idx(y, mapa.NY), d)) if d in (1, 3) else (mapa.carril("V", mapa._idx(x, mapa.NX), d), y)
        p.pasar_horas(horas)
        p.son("lugar_salida", cat="interfaz")
        p.cambiar_mapa(mapa.id, x, y, d * 90.0,
                       tr('Tras {get} kilómetros de carretera llegas a {nombre}. Son las {hora_txt}. Vas hacia el {v} por {describir}.').format(get=(l.get('km', 20)), nombre=(mapa.nombre), hora_txt=(p.hora_txt()), v=(M.NOMBRE_DIR[d]), describir=(mapa.describir(x, y))))
        menus_contrabando.tras_salto(p)                          # con algo escondido en el tráiler, a veces un retén a la entrada
    ops = [Opcion(tr('Tomar la carretera hasta {nombre}, {get} kilómetros').format(nombre=(mapa.nombre), get=(l.get('km', 20))), ir, ayuda=p.desc_localidad(mapa))]
    if carretera.conducible(p, j.veh):                            # conducirla de verdad, kilómetro a kilómetro (issue 156)
        km = int(round(float(l.get("km", 20) or 20) * carretera.factor_largo(p)))
        conducir = Opcion(tr('Conducir la carretera hasta {nombre}: {km} kilómetros al volante').format(nombre=mapa.nombre, km=km),
                          lambda: (app.cerrar(m), carretera_viaje.empezar(p, l, dest, mapa)),
                          ayuda=tr("Con sus carriles, sus cuestas, el tráfico y las paradas por el camino. El Tabulador pone el piloto automático y F1 lo explica todo."))
        trayecto = Opcion(tr('Hacer el viaje hasta {nombre} sin conducir: {km} kilómetros, con Intro para llegar ya').format(nombre=mapa.nombre, km=km),
                          lambda: (app.cerrar(m), carretera_viaje.empezar(p, l, dest, mapa, trayecto=True)),
                          ayuda=tr("Como en el autobús o el taxi: tu vehículo va solo, se oyen el motor y el camino, se dicen los kilómetros y el tiempo, "
                                   "y pasan el tiempo y el combustible del trayecto. Intro llega ya, con lo que cueste."))
        modo = p.cfg["carretera_conducir"]
        ops = [conducir] if modo == "siempre" else [trayecto] if modo == "viaje" else ops + [conducir, trayecto]
    elif p.en_servidor and j.veh is not None and not j.veh.modelo.get("vuela") and not j.veh.modelo.get("barco"):
        ops += contenido.opciones_fuera(p, "carretera", Opcion, tr("Conducir la carretera"))      # en un servidor no se conduce: dice por qué
    m = _menu(p, l, ops)


def _salida_a_pie(p, l, dest, mapa, horas):
    """Una salida que se cruza a pie («a_pie» en el lugar): una puerta, una escalera, un recuerdo. El texto de la opción
    («opcion») y el de la llegada («llegada») vienen del lugar; sin ellos se dicen unos de serie."""
    app = p.app
    if not _puede_cruzar_a_pie(p, l):
        return

    def ir():
        app.cerrar(m)
        _cruzar(p, l, dest, mapa, horas)
    from .ajustes import quien_es
    texto = quien_es(tr(l.get("opcion"))) if l.get("opcion") else tr('Ir a {nombre}').format(nombre=mapa.nombre)
    m = _menu(p, l, epocas.opciones_baul(p, l, Opcion, Opcion(texto, ir, ayuda=p.desc_localidad(mapa))))      # el baúl: mirar dentro y llevártelo a casa (1.8.4)


def _puede_cruzar_a_pie(p, l):
    app = p.app
    if p.j.veh:
        app.decir(tr('{nombre}. Por aquí solo se pasa a pie: bájate del vehículo.').format(nombre=l.nombre), True)
        return False
    if p.j.estrellas and _policia_cerca(p):
        app.son("error")
        app.decir(tr("¡Con la policía pegada no puedes irte! Despístalos primero."), True)
        return False
    return True


def _cruzar(p, l, dest, mapa, horas):
    p.pasar_horas(horas)
    p.son(l.get("sonido_paso") or "lugar_salida", cat="interfaz")
    from .ajustes import quien_es
    llegada = epocas.destino_vuelta(p, p.lug(l.get("a_lugar")))[1] if l.get("a_lugar") else ""     # vuelves a tu casa, si el baúl está allí
    if not llegada:
        llegada = quien_es(tr(l.get("llegada"))) if l.get("llegada") else tr('Llegas a {nombre}.').format(nombre=mapa.nombre)
    p.cambiar_mapa(mapa.id, dest.x, dest.y, None,
                   tr('{llegada} Son las {hora_txt}. Estás en {lugar}.').format(llegada=llegada, hora_txt=p.hora_txt(), lugar=dest.nombre))


def cruzar_a_pie(p, l):
    """Cruzar una puerta a pie desde otro sitio, como el baúl que te has llevado a casa (epocas.py, 1.8.4)."""
    app = p.app
    dest = p.lug(l.get("a_lugar"))
    if dest is None or not _puede_cruzar_a_pie(p, l):
        return
    if not p.mapa_jugable(dest.mapa):
        app.son("error")
        app.decir(p.aviso_sin_conexion(dest.mapa), True)
        return
    while app.pila and app.pila[-1] is not p:
        app.cerrar(app.pila[-1])
    _cruzar(p, l, dest, p.mapas[dest.mapa], float(l.get("horas", 1)))


def estacion(p, l):
    app = p.app
    if p.sis.mundo_vida.huelga_transporte():                     # huelga de transporte (mundo_vida.py, 1.8.6)
        app.son("error")
        return app.decir(tr("{nombre}. Hoy hay huelga de transporte: no sale ningún autobús.").format(nombre=l.nombre), True)
    if p.j.veh:
        if p.trabajo and p.trabajo.get("tipo") == "camion" and p.trabajo.get("veh") is p.j.veh:
            app.decir(tr('{nombre}. La carga no viaja en autobús: se lleva con el camión, por carretera. Pulsa G y el GPS te guía hasta la salida.').format(nombre=(l.nombre)), True)
            p.gps_a_lugar(p.trabajo["lugar"], auto=True, callar=True)
            return
        app.decir(tr('{nombre}. Bájate del vehículo para coger el autobús.').format(nombre=(l.nombre)), True)
        return
    if p.j.estrellas:
        app.son("error")
        app.decir(tr("El conductor te mira, mira el cartel de se busca y cierra la puerta."), True)
        return

    def viajar(dest):
        def f():
            precio = int(dest.get("precio", p.precio("autobus", 20)))
            if not p.pagar(precio):
                return
            app.cerrar(m)
            p.son("lugar_estacion", cat="interfaz")

            def llegar():
                p.pasar_horas(1.5)
                p.cambiar_mapa(dest.mapa, dest.x, dest.y, None,
                               tr('El autobús te deja en {nombre}, {nombre2}. Son las {hora_txt}.').format(nombre=(dest.nombre), nombre2=(p.mapas[dest.mapa].nombre), hora_txt=(p.hora_txt())))
            from .pantallas import viajar as trayecto
            trayecto(app, 50.0, llegar, autobus=True, destino=p.mapas[dest.mapa].nombre)
        return f
    ops = [Opcion(tr('Autobús a {nombre}: {int} euros').format(nombre=(p.mapas[e.mapa].nombre), int=(int(e.get('precio', p.precio('autobus', 20))))), viajar(e), ayuda=p.desc_localidad(p.mapas[e.mapa]))
           for e in p.lugares.values() if e.tipo == "estacion" and e.mapa != p.mundo.id and p.mapa_jugable(e.mapa)]
    ops = ops or [Opcion(tr("Hoy no sale ningún autobús"), ayuda=tr("Ninguna otra localidad tiene estación de autobuses. Para salir de aquí, prueba el tren o tu propio vehículo."))]
    m = _menu(p, l, ops + p.opciones_vehiculo_oficio(l, Opcion, lambda: app.cerrar(m)))      # trabajar de conductor: el autobús de la puerta o el eléctrico (issue 169)


# ------------------------------------------------------------------ tranvía: para moverse dentro de la ciudad
PRECIO_TRANVIA = 2


def linea_tranvia(p, mapa=None):
    """Las paradas de tranvía de una ciudad, en el orden en que las recorre la línea: dando la vuelta a la ciudad."""
    m = p.mapas[mapa] if mapa else p.mundo
    return m.linea_tranvia() if hasattr(m, "linea_tranvia") else []


def recorrido_tranvia(p, origen, destino):
    """Las paradas por las que pasa el tranvía de una a otra, por el lado más corto de la línea, sin la de origen."""
    linea = linea_tranvia(p, origen.mapa)
    a, b = linea.index(origen), linea.index(destino)
    n = len(linea)
    adelante = [linea[(a + k) % n] for k in range(1, (b - a) % n + 1)]
    atras = [linea[(a - k) % n] for k in range(1, (a - b) % n + 1)]
    return adelante if len(adelante) <= len(atras) else atras


def tranvia(p, l):
    app = p.app
    if p.j.veh:
        app.decir(tr('{nombre}. Bájate del vehículo para coger el tranvía.').format(nombre=(l.nombre)), True)
        return
    if p.j.estrellas:
        app.son("error")
        app.decir(tr("El conductor del tranvía te reconoce y no abre las puertas."), True)
        return
    linea = linea_tranvia(p)
    corto = lambda x: x.nombre.replace("Parada de tranvía de ", "")           # noqa: E731

    def ir(dest):
        def f():
            if not p.pagar(p.precio("tranvia", PRECIO_TRANVIA)):
                return
            app.cerrar(m)
            paradas = recorrido_tranvia(p, l, dest)
            from . import transporte
            transporte.subir(p, l)                              # el tranvía que te recoge es uno de los que circulan por la línea

            def bajar(parada, cuantas):
                p.pasar_horas(0.05 * max(1, cuantas))
                p.teletransportar(parada.x, parada.y)
                transporte.bajar(p, parada)
                p.j.stats["tranvias"] = p.j.stats.get("tranvias", 0) + 1
                p.decir(tr('Te bajas del tranvía en {corto}. {describir}. Son las {hora_txt}.').format(corto=(corto(parada)), describir=(p.mundo.describir(parada.x, parada.y)), hora_txt=(p.hora_txt())))
            from . import pantallas
            if pantallas.con_trayecto(app):
                app.abrir(pantallas.LineaTranvia(app, paradas, bajar, corto))
            else:
                bajar(dest, len(paradas))
        return f
    otras = [x for x in linea if x is not l]
    otras.sort(key=lambda x: len(recorrido_tranvia(p, l, x)))
    ops = [Opcion(tr('Ir a {corto}: {len} {v}, {precio} euros').format(corto=(corto(x)), len=(len(recorrido_tranvia(p, l, x))), v=(tr('parada') if len(recorrido_tranvia(p, l, x)) == 1 else tr('paradas')), precio=(p.precio('tranvia', PRECIO_TRANVIA))), ir(x),
                  ayuda=tr("El tranvía va parando en cada parada y la anuncia. Durante el viaje, con Intro te bajas en la próxima, aunque no sea la que habías elegido. ")
                        + p.mundo.describir(x.x, x.y) + ".") for x in otras]
    from . import ferrocarril                                    # conducir el tranvía: de conductor, o uno vacío de las cocheras
    ops = (ops or [Opcion(tr("Esta es la única parada de la línea"), ayuda=tr("El tranvía no tiene otra parada a la que llevarte desde aquí."))]) + ferrocarril.opciones_parada(p, l)
    m = _menu(p, l, ops,
              intro=tr('El tranvía recorre {nombre}. Hay {len} paradas. Elige en cuál quieres bajarte').format(nombre=(p.mundo.nombre), len=(len(linea))))


# ------------------------------------------------------------------ tren: para ir a otras localidades por tierra
def tren(p, l):
    app = p.app
    if p.sis.mundo_vida.huelga_transporte():                     # huelga de transporte (mundo_vida.py, 1.8.6)
        app.son("error")
        return app.decir(tr("{nombre}. Hoy hay huelga de transporte: no sale ningún tren.").format(nombre=l.nombre), True)
    if p.j.veh:
        app.decir(tr('{nombre}. Bájate del vehículo para coger el tren.').format(nombre=(l.nombre)), True)
        return
    if p.j.estrellas:
        app.son("error")
        app.decir(tr("En la taquilla hay un cartel con tu cara. Mejor no."), True)
        return

    def ir(dest, saltos):
        def f():
            if not p.pagar(precio(saltos)):
                return
            app.cerrar(m)

            def llegar():
                p.pasar_horas(0.5 * saltos)
                p.j.stats["trenes"] = p.j.stats.get("trenes", 0) + 1
                p.cambiar_mapa(dest.mapa, dest.x, dest.y, None, tr('El tren te deja en {nombre}. Son las {hora_txt}.').format(nombre=(dest.nombre), hora_txt=(p.hora_txt())))
            from .pantallas import viajar as trayecto
            trayecto(app, min(60.0, 25.0 + 10.0 * saltos), llegar, destino=p.mapas[dest.mapa].nombre, medio="tren")
        return f

    def precio(saltos):
        return p.precio("tren_base", 10) + p.precio("tren_salto", 12) * saltos
    ops = []
    for e in sorted((x for x in p.lugares.values() if x.tipo == "tren" and x.mapa != p.mundo.id and p.mapa_jugable(x.mapa)), key=lambda x: (p.saltos_por_tierra(p.mundo.id, x.mapa) or 99, x.mapa)):
        saltos = p.saltos_por_tierra(p.mundo.id, e.mapa)
        if saltos:
            ops.append(Opcion(tr('Tren a {nombre}: {precio} euros').format(nombre=(p.mapas[e.mapa].nombre), precio=(precio(saltos))), ir(e, saltos),
                              ayuda=(tr("Es la localidad vecina. ") if saltos == 1 else tr('Está a {saltos} localidades de aquí. ').format(saltos=(saltos))) + p.desc_localidad(p.mapas[e.mapa])))
    intro = tr("El tren llega a todas las localidades a las que se puede ir por tierra")
    if p.mundo.tren_donde():
        intro += tr('. La vía cruza {nombre} por {tren_donde}: cada minuto y medio, más o menos, pasa un tren, y se le oye venir').format(nombre=(p.mundo.nombre), tren_donde=(p.mundo.tren_donde()))
    from . import ferrocarril                                    # conducir el tren: de maquinista, mercancías o uno vacío del depósito
    ops = (ops or [Opcion(tr("De esta estación no sale ningún tren"), ayuda=tr("Desde esta localidad no se llega por tierra a ninguna otra estación de tren."))]) + ferrocarril.opciones_estacion(p, l)
    m = _menu(p, l, ops, intro=intro)


# ------------------------------------------------------------------ aeropuerto: trayectos largos, avionetas y helicópteros
ALQUILER = {"avioneta": 600, "helicoptero": 900}


def aeropuerto(p, l):
    app = p.app
    j = p.j
    if j.veh is not None and j.veh.modelo.get("vuela"):
        from . import menus_extra
        menus_extra.helipuerto(p, l)                        # llegas pilotando: vuelas tú adonde quieras
        return
    if j.veh:
        app.decir(tr('{nombre}. Bájate del vehículo para entrar en la terminal.').format(nombre=(l.nombre)), True)
        return
    if j.estrellas:
        app.son("error")
        app.decir(tr("En el control de seguridad hay dos agentes mirando una foto tuya. Vuelve cuando no te busquen."), True)
        return

    def volar(dest, medio):
        def f():
            aviso, factor = cruces.vuelos(p)                     # el tiempo y los vuelos (cruces.py, 1.8.6)
            if not factor:
                app.son("error")
                return app.decir(aviso, True)
            precio = int(precio_de(dest, medio) * factor)
            if aviso:
                app.decir(aviso)
            if not p.pagar(precio):
                return
            app.cerrar(m)

            def llegar():
                p.pasar_horas({"avion": 1.0, "avioneta": 0.7, "helicoptero": 0.5}[medio])
                j.stats["vuelos"] = j.stats.get("vuelos", 0) + 1
                p.cambiar_mapa(dest.mapa, dest.x, dest.y, None, (tr('Aterrizas en el {nombre}.').format(nombre=(dest.nombre)) if dest.tipo == "aeropuerto" else tr('Aterrizas en {nombre}, {nombre2}.').format(nombre=(dest.nombre), nombre2=(p.mapas[dest.mapa].nombre))) + tr(' Son las {hora_txt}.').format(hora_txt=(p.hora_txt())))
            from .pantallas import viajar as trayecto
            if medio == "helicoptero":
                trayecto(app, 35.0, llegar, destino=p.mapas[dest.mapa].nombre, vuelo=True)
            else:
                trayecto(app, 45.0 if medio == "avion" else 38.0, llegar, destino=p.mapas[dest.mapa].nombre, medio=medio)
        return f

    def precio_de(dest, medio):
        return int(dest.get("precio", p.precio("vuelo_avion", 180) if medio == "avion" else p.precio("vuelo_avioneta", 120) if medio == "avioneta" else p.precio("vuelo_helicoptero", 150)))

    def alquilar(modelo):
        def f():
            if any(v.modelo["id"] == modelo and not v.muerto and v.dist(l.x, l.y) < 40 and v is not j.veh for v in p.vehiculos):
                app.decir(tr("Ya tienes uno esperando en la pista. Sal de la terminal y súbete con F."), True)
                return
            if not p.pagar(p.precio("alquiler_" + modelo, ALQUILER[modelo])):
                return
            x, y, d = p.mundo.plaza_junto_a(l)
            v = p.crear_vehiculo(modelo, x, y, d, "aparcado")
            v.cerrado = False
            v.propio = True
            v.alquilado = True                                   # no es tuyo para venderlo en un desguace
            p.son("llegada", cat="interfaz")
            app.cerrar(m)
            p.fijar_gps(x, y, v.nombre, auto=True, radio=4, callar=True)
            p.decir(tr('Alquilado: {nombre}. Te espera en la pista, {situar}. Súbete con F. Se pilota a mano y aterriza en cualquier aeropuerto, helipuerto o espacio abierto.').format(nombre=(v.nombre), situar=(p.situar(x, y, 'está'))))
        return f
    pequeno = bool(l.get("aerodromo"))
    ops = []
    con_pista = set()
    for a in sorted((x for x in p.lugares.values() if x.tipo == "aeropuerto" and x.mapa != p.mundo.id and p.mapa_jugable(x.mapa)), key=lambda x: (bool(x.get("aerodromo")), x.mapa)):
        con_pista.add(a.mapa)
        # el avión grande solo va de aeropuerto a aeropuerto; a un aeródromo, o desde él, se va en avioneta de línea
        medio = "avioneta" if pequeno or a.get("aerodromo") else "avion"
        ops.append(Opcion(tr('{v} a {nombre}: {precio_de} euros').format(v=(tr('Vuelo') if medio == 'avion' else tr('Avioneta de línea')), nombre=(p.mapas[a.mapa].nombre), precio_de=(precio_de(a, medio))), volar(a, medio),
                          ayuda=(tr("Avión de pasajeros, para los trayectos largos entre ciudades. ") if medio == "avion"
                                 else tr("Una avioneta de ocho plazas con piloto, que aterriza en las pistas cortas de los pueblos. ")) + p.desc_localidad(p.mapas[a.mapa])))
    # a las islas, donde no cabe una pista, se llega en helicóptero de línea
    for h in sorted((x for x in p.lugares.values() if x.tipo == "helipuerto" and x.mapa != p.mundo.id and x.mapa not in con_pista and p.mapa_jugable(x.mapa)), key=lambda x: x.mapa):
        ops.append(Opcion(tr('Helicóptero de línea a {nombre}, en {nombre2}: {precio_de} euros').format(nombre=(h.nombre), nombre2=(p.mapas[h.mapa].nombre), precio_de=(precio_de(h, 'helicoptero'))), volar(h, "helicoptero"),
                          ayuda=tr("Allí no hay pista: se llega en helicóptero con piloto. ") + p.desc_localidad(p.mapas[h.mapa])))
    ops.append(Opcion(tr('Alquilar una avioneta: {precio} euros').format(precio=(p.precio('alquiler_avioneta', ALQUILER['avioneta']))), alquilar("avioneta"),
                      ayuda=tr("Te la dejan en la pista y la pilotas tú. Más rápida que el helicóptero. Con ella puedes ir a cualquier aeropuerto, aeródromo o helipuerto pulsando Intro al llegar.")))
    if not pequeno:
        ops.append(Opcion(tr('Alquilar un helicóptero: {precio} euros').format(precio=(p.precio('alquiler_helicoptero', ALQUILER['helicoptero']))), alquilar("helicoptero"),
                          ayuda=tr("Te lo dejan en la pista y lo pilotas tú. Más lento que la avioneta, pero se detiene en el aire y aterriza en menos sitio.")))
    from . import vuelo_pantalla
    ops += vuelo_pantalla.opciones_campo(p, l)
    m = _menu(p, l, ops, intro=tr("Avionetas de línea a las ciudades, a los otros pueblos y helicópteros a las islas, y avionetas de alquiler") if pequeno
              else tr("Aviones de pasajeros a las otras ciudades, avionetas de línea a los pueblos, helicópteros a las islas, y avionetas y helicópteros de alquiler"))


def _zarpar(p, l, modelo, salud=None, nombre=None, propio=None):
    j = p.j
    muelle = p.lug(l.get("a_lugar"))
    mar = p.mapas[muelle.mapa]
    x, y, d = mar.plaza_junto_a(muelle)
    p.cambiar_mapa(mar.id, x, y)
    v = p.crear_vehiculo(modelo, x, y, d, None, nombre)
    if salud is not None:
        v.salud = min(v.salud_max, float(salud))
    v.rumbo = M.rumbo_a(mar.ancho / 2 - x, mar.alto / 2 - y)
    v.propio = True
    j.barco_actual = propio
    from . import astillero
    astillero.al_zarpar(p, v, propio, salud)                     # las mejoras del astillero y el gasóleo que le quedaba (1.8.3)
    p._subir(v, False, callar=True)
    p.son("sirena_barco", cat="interfaz", vol=0.5)
    p.decir(tr('Sueltas amarras a bordo de {nombre} y sales a {nombre2}. Proa al {cardinal}. En el mar llevas el timón tú: izquierda y derecha giran, arriba acelera. Pulsa P para pescar, Tabulador para oír qué hay cerca y L para elegir un rumbo.').format(nombre=(v.nombre), nombre2=(mar.nombre), cardinal=(M.cardinal(v.rumbo))))


def embarcadero(p, l):
    app = p.app
    j = p.j
    if j.veh:
        app.decir(tr('{nombre}. Bájate del vehículo para subir a un barco.').format(nombre=(l.nombre)), True)
        return
    if not p.lug(l.get("a_lugar")):
        app.decir(f"{l.nombre}. {l.desc}", True)
        return

    def con_propio(k):
        def f():
            b = j.barcos.pop(k)
            app.cerrar(m)
            _zarpar(p, l, b["modelo"], b.get("salud"), b.get("nombre"), {k: x for k, x in b.items() if k not in ("en", "salud")})
        return f

    def alquilar():
        if p.pagar(p.precio("alquiler_lancha", 60)):
            app.cerrar(m)
            _zarpar(p, l, "lancha", nombre=tr("Lancha de alquiler"))

    def robar():
        app.cerrar(m)
        p.son("ganzua", cat="interfaz")
        modelo = random.choice(["lancha", "lancha", "pesquero", "lancha_rapida"])
        if random.random() < 0.5:
            p.decir(tr("¡Un marinero te ha visto y da la voz de alarma!"))
            p.delito(2, tr("robo de una embarcación"), siempre=True)
        p.j.stats["vehiculos_robados"] += 1
        _zarpar(p, l, modelo)

    def pescar():
        app.cerrar(m)
        p.empezar_pesca(desde_muelle=True, agua=agua_de(l, p.mundo))

    def practicas():
        app.cerrar(m)
        _zarpar(p, l, "lancha", nombre=tr("Lancha de prácticas"))

    def ops():
        lista = []
        if p.practica_de("zarpar", "timon", "atracar"):          # el tutorial de navegar presta una lancha
            lista.append(Opcion(tr("Zarpar con la lancha de prácticas del tutorial: gratis"), practicas, ayuda=tr("Para los ejercicios del tutorial de navegar. Se devuelve sola al atracar en cualquier muelle.")))
        for k, b in enumerate(j.barcos):
            if b.get("en") == l.id:
                lista.append(Opcion(tr('Zarpar con tu barco: {get}').format(get=(b.get('nombre', b['modelo']))), con_propio(k),
                                    ayuda=tr("Sales al mar con tu barco, gratis y con el estado en que lo dejaste. Al atracar en otro muelle, queda amarrado allí.")))
        lista.append(Opcion(tr('Alquilar una lancha: {precio} euros').format(precio=(p.precio('alquiler_lancha', 60))), alquilar, ayuda=tr("La lancha de alquiler se devuelve sola al atracar en cualquier muelle.")))
        lista += p.sis.alquileres.moto_agua(l, lambda modelo, nombre: (app.cerrar(m), _zarpar(p, l, modelo, nombre=nombre)))      # alquilarla, o zarpar con la que tienes amarrada aquí (alquileres.py)
        lista += p.sis.pesca_mas.opciones_embarcadero(l, lambda: app.cerrar(m))      # salir con turistas (pesca_mas.py, issue 144)
        lista.append(Opcion(tr("Robar una embarcación amarrada"), robar, ayuda=tr("Gratis, pero puede que te vean.")))
        lista.append(Opcion(tr("Pescar desde el muelle"), pescar, ayuda=tr("Desde tierra solo pican peces pequeños. Los grandes están mar adentro.")))
        from . import escuelas, limpieza
        lista += escuelas.opciones_embarcadero(p, l)             # la escuela de navegación (issue 58)
        lista += limpieza.opciones_lugar(p, l, lambda: m.refrescar(False))      # el contenedor y la limpieza del agua (issue 67)
        from . import menus_trabajos_mundo
        lista += menus_trabajos_mundo.opciones_ferry(p, l, lambda: m.refrescar(False))     # el ferry en el muelle de una isla (issue 68)
        otros = [b for b in j.barcos if b.get("en") != l.id]
        for b in otros:
            e = p.lug(b.get("en"))
            lista.append(Opcion(tr('Tu barco {get} está amarrado en {v}').format(get=(b.get('nombre', b['modelo'])), v=(p.nombre_lugar(e) if e else tr('otro puerto'))),
                                ayuda=tr("Solo puedes zarpar con él desde el muelle donde está amarrado.")))
        return lista
    m = _menu(p, l, ops)


def muelle(p, l):
    app = p.app
    j = p.j
    v = j.veh
    dest = p.lug(l.get("a_lugar"))
    if dest is None or v is None:
        app.decir(f"{l.nombre}. {l.desc}", True)
        return
    if not p.mapa_jugable(dest.mapa):                            # una expansión que solo se juega sin conexión
        app.son("error")
        app.decir(f"{l.nombre}. " + p.aviso_sin_conexion(dest.mapa), True)
        return
    cerrada = p.sis.mundo_abierto.cerrada(dest.mapa)            # el mundo que se abre poco a poco: sigues a bordo
    if cerrada:
        app.son("error")
        app.decir(f"{l.nombre}. " + cerrada, True)
        return
    if abs(v.vel) > 3:
        app.decir(tr("Reduce la velocidad para atracar."), True)
        return

    def atracar():
        app.cerrar(m)
        p.sis.mundo_abierto.llegar(dest.mapa)                    # has llegado en barco: queda abierta aunque bajes a tierra
        extra = p.sis.alquileres.al_atracar(v, dest)              # la moto de agua alquilada queda amarrada aquí hasta medianoche
        if j.barco_actual:
            from . import astillero
            j.barcos.append(astillero.guardar(j.barco_actual, v, dest.id))      # con sus mejoras y su gasóleo
            extra = tr(' Tu barco queda amarrado en {nombre}.').format(nombre=(dest.nombre))
        j.barco_actual = None
        p.salir_vehiculo(forzado=True)
        p.quitar_vehiculo(v)
        p.son("lugar_embarcadero", cat="interfaz")
        p.cambiar_mapa(dest.mapa, dest.x, dest.y, None, tr('Atracas y saltas a tierra en {nombre}, {nombre2}.{extra}').format(nombre=(dest.nombre), nombre2=(p.mapas[dest.mapa].nombre), extra=(extra)))
        p.practica_evento("atracar")                             # el tutorial de navegar comprueba que has atracado de verdad
    from . import limpieza
    repostar = [Opcion(lambda: tr("Repostar gasóleo.") + p.combustible_txt(v), p.ast_repostar_mar, callado=True,
                       ayuda=tr("Llenas el depósito de tu barco en el surtidor del muelle. Con el combustible activado, tu barco gasta en el mar."))] if p.gasta(v) and p.ast_mio(v) else []
    m = _menu(p, l, lambda: [Opcion(tr('Atracar y desembarcar en {nombre}').format(nombre=(p.mapas[dest.mapa].nombre)), atracar, ayuda=l.desc)] + repostar
              + limpieza.opciones_lugar(p, l, lambda: m.refrescar(False)))      # el contenedor del puerto y la limpieza de la bahía (issue 67)


def punto_pesca(p, l):
    if p.j.veh and p.mundo.tipo != "mar":
        p.app.decir(tr('{nombre}. Bájate del vehículo para pescar.').format(nombre=(l.nombre)), True)
        return
    if not p.cfg["limpieza_agua"] or p.pesca:
        p.app.decir(f"{l.nombre}. {l.desc}", True)
        if not p.pesca:
            p.empezar_pesca(desde_muelle=p.mundo.tipo != "mar", agua=agua_de(l, p.mundo))
        return

    def pescar():
        p.app.cerrar(m)
        p.empezar_pesca(desde_muelle=p.mundo.tipo != "mar", agua=agua_de(l, p.mundo))
    from . import limpieza                                       # con el agua limpia, aquí también se limpia la orilla (issue 67)
    m = _menu(p, l, lambda: [Opcion(tr("Pescar aquí"), pescar, ayuda=(l.desc + " " if l.desc else "") + tr("Lanzas el anzuelo. Cuando oigas que pican, pulsa Espacio enseguida."))]
              + limpieza.opciones_trabajo(p, l))


def nautica(p, l):
    app = p.app
    j = p.j
    emb = p.lug(l.get("embarcadero")) or next((e for e in p.mundo.lugares.values() if e.tipo == "embarcadero"), None)

    mk = p.sis.mercado_precios

    def comprar(mo):
        def f():
            if emb is None:
                app.decir(tr("No hay amarre disponible."), True)
                return
            n, aid = mk.precio_compra("vehiculo", l, mo["id"], int(mo["precio"]))      # lo que dice el mercado, si se mueve (mercado_precios.py)
            if mk.confirmar(aid, n) and p.pagar(n):
                j.barcos.append({"modelo": mo["id"], "nombre": mo["nombre"], "salud": mo["salud"], "en": emb.id})
                app.son("mision_ok")
                app.decir(tr('¡{nombre} es tuyo! Te espera amarrado en {nombre2}.').format(nombre=(mo['nombre']), nombre2=(emb.nombre)), True)
        return f
    ops = [Opcion(lambda mo=mo: tr('{nombre}: {precio} euros').format(nombre=(mo['nombre']), precio=mk.precio_dicho("vehiculo", l, mo["id"], int(mo["precio"]))),
                  comprar(mo), ayuda=ficha_vehiculo.ayuda_compra(p, mo)) for mo in p.datos["vehiculos"] if mo.get("barco") and mo.get("precio")]
    from . import pecios
    ops.append(pecios.opcion_nautica(p))                         # el equipo de buceo con propulsor (issue 58)
    from . import astillero
    ast = astillero.opcion_nautica(p, l, Menu, Opcion)           # el astillero: mejoras para tu barco (1.8.3)
    if ast is not None:
        ops.insert(0, ast)
    _menu(p, l, ops, tr("F1 dice cómo es cada embarcación, su ficha técnica y cómo queda frente a la tuya"))


def concesionario(p, l):
    app = p.app
    mk = p.sis.mercado_precios

    def comprar(mo):
        def f():
            n, aid = mk.precio_compra("vehiculo", l, mo["id"], int(mo["precio"]))      # lo que dice el mercado, si se mueve (mercado_precios.py)
            if mk.confirmar(aid, n) and p.pagar(n):
                x, y, d = p.mundo.plaza_junto_a(l)
                v = p.crear_vehiculo(mo["id"], x, y, d, None)
                v.propio = True
                app.cerrar(m)
                app.son("mision_ok")
                app.decir(tr('¡{nombre} es tuyo, con papeles y todo! {situar}. ').format(nombre=(mo['nombre']), situar=(p.situar(x, y, tr('Te espera')))) + (tr("Guárdalo en el garaje de una de tus casas.") if p.en_servidor else
                          tr("No se pierde aunque lo dejes en la calle: lo tienes en el móvil, en Mis vehículos.")), True)
                p.hacer_mio(v)
        return f
    def vender():
        app.cerrar(m)
        p.jornada_vendedor(l)

    def elegir_para_llevarse():
        """Antes te llevabas siempre el mismo, el de precio medio: ahora eliges cuál pides para «probarlo»."""
        caros = sorted((mo for mo in p.datos["vehiculos"] if mo.get("precio") and not mo.get("barco") and (not marcas or mo["id"] in marcas) and epocas.se_vende_aqui(p, mo, "vehiculo")), key=lambda mo: mo["precio"])
        if not caros:
            return
        if p.mision:
            app.son("error")
            app.decir(tr("Durante una misión no te la juegas con esto."), True)
            return
        if len(caros) == 1:
            return llevarse(caros[0], caros)

        def con(mo):
            def f():
                app.cerrar(sub)
                llevarse(mo, caros)
            return f
        sub = Menu(app, tr("¿De cuál pides las llaves? Cuanto más caro, con más ganas te busca la policía"),
                   [Opcion(tr('{nombre}, que vale {precio} euros').format(nombre=(mo['nombre']), precio=(mo['precio'])), con(mo), ayuda=ficha_vehiculo.ayuda_compra(p, mo)) for mo in caros] + [Opcion(tr("Dejarlo"), lambda: app.cerrar(sub))])
        app.abrir(sub)

    def llevarse(mo, caros):
        x, y, d = p.mundo.plaza_junto_a(l)
        v = p.crear_vehiculo(mo["id"], x, y, d, None)
        app.cerrar(m)
        p.salir_interior()
        p.j.x, p.j.y = p.mundo.punto_libre(x + 3, y)
        p.son("cristal", xy=(x, y))
        puntos = 3 if caros.index(mo) <= len(caros) // 2 else 4          # los de la mitad cara del escaparate, un nivel más de búsqueda
        p.delito(puntos, tr('Pides las llaves de un {nombre} para probarlo y sales con él sin pagar. Salta la alarma del concesionario.').format(nombre=(mo['nombre'])), siempre=True)
        p.j.stats["vehiculos_robados"] = p.j.stats.get("vehiculos_robados", 0) + 1
        p.cambiar_ciudadania(-2.0)
        app.decir(tr('{situar}. Sube con F y sal de aquí.').format(situar=(p.situar(v.x, v.y, tr('El coche está')))))
    marcas = l.get("modelos")
    ops = [Opcion(lambda mo=mo: tr('{nombre}: {precio} euros').format(nombre=(mo['nombre']), precio=mk.precio_dicho("vehiculo", l, mo["id"], int(mo["precio"]))),
                  comprar(mo), ayuda=ficha_vehiculo.ayuda_compra(p, mo))
           for mo in p.datos["vehiculos"] if mo.get("precio") and not mo.get("barco") and (not marcas or mo["id"] in marcas) and epocas.se_vende_aqui(p, mo, "vehiculo")]
    from . import motos
    casco = motos.opcion_casco(p, l, Opcion)                     # en las tiendas de motos, el casco (1.8.3)
    if casco is not None:
        ops.append(casco)
    ops.append(Opcion(lambda: tr('Trabajar aquí de vendedor[|a]: ocho horas, sueldo y comisión. Llevas {get} coches vendidos').format(get=(p.j.stats.get('coches_vendidos', 0))), vender,
                      ayuda=tr("Una jornada atendiendo clientes. Cobras un sueldo fijo y una comisión por cada coche que vendas: vendes más cuanto mejor sea tu labia y tu prestigio entre los vecinos. Una jornada al día.")))
    ops.append(Opcion(tr("Pedir las llaves para una prueba y no volver"), elegir_para_llevarse,
                      ayuda=tr("Te llevas un coche de exposición sin pagarlo: eliges cuál. Es un robo a la vista de todos: salta la alarma y la policía sale a por ti con fuerza, más cuanto más caro sea.")))
    ops += __import__("juego.trucos_mundo", fromlist=["x"]).opciones_mercado(p, l, Opcion, lambda: app.cerrar(m))      # el mercado de segunda mano (trucos)
    m = _menu(p, l, ops, tr("F1 dice cómo es cada vehículo, su ficha técnica y cómo queda frente al tuyo"))


# ======================================================================= dinero
def banco(p, l):
    app = p.app
    j = p.j

    def mover(n, ingresar):
        def f():
            cant = (j.dinero if ingresar else j.banco) if n is None else n
            if cant <= 0 or cant > (j.dinero if ingresar else j.banco):
                app.son("error")
                app.decir(tr("No tienes tanto."), True)
                return
            if ingresar:
                ok = p.ingreso_admitido(cant)                    # con dinero negro, solo hasta un tope al día (capo.py)
                aviso = ""
                if ok < cant:
                    aviso = " " + p.sospecha_bancaria(ok)
                    cant = ok
                if cant <= 0:
                    app.son("error")
                    app.decir(aviso.strip(), True)
                    return
                j.dinero -= cant
                j.banco += cant
                p.apuntar_ingreso(cant)
                if aviso:
                    p.son("caja", cat="interfaz")
                    app.decir(tr('Ingresas {cant} euros.{aviso} En la cuenta hay {banco} y llevas encima {dinero}.').format(cant=(cant), aviso=(aviso), banco=(j.banco), dinero=(j.dinero)), True)
                    return
            else:
                j.dinero += cant
                j.banco -= cant
            p.son("caja", cat="interfaz")
            app.decir(tr('Hecho. En la cuenta hay {banco} euros y llevas encima {dinero}.').format(banco=(j.banco), dinero=(j.dinero)), True)
        return f
    def atracar(plan=None):
        if p.mision or p.trabajo:
            app.son("error")
            app.decir(tr("Termina antes lo que tienes entre manos."), True)
        elif p.arma()["tipo"] not in ("fuego", "explosivo"):
            app.son("error")
            app.decir(tr("Para atracar un banco tienes que empuñar un arma de fuego."), True)
        elif p.atracadas.get("banco:" + l.id) == p.dia:
            app.son("error")
            app.decir(tr("La cámara acorazada está vacía y llena de policías: ya lo atracaste hoy."), True)
        else:
            p.empezar_atraco_banco(l, plan)
            return True
        return False

    def preparar_golpe():
        from . import golpes
        golpes.preparar(p, l, atracar, tr("el golpe al banco"))
    AY_INGRESAR = tr("Pasas esa cantidad del efectivo a tu cuenta, si la llevas encima. Con dinero negro, el banco solo admite cada día hasta cierta cantidad sin preguntar.")
    AY_RETIRAR = tr("Sacas esa cantidad de tu cuenta, si la tienes, y la llevas encima, donde no está a salvo si te detienen o acabas en el hospital.")
    ops = [Opcion(lambda: tr('Saldo de tu cuenta: {banco} euros').format(banco=(j.banco)), ayuda=tr("El dinero del banco no se pierde si te detienen o acabas en el hospital, y da un pequeño interés cada día.")),
           Opcion(lambda: banco_intereses.ultimo_txt(p), ayuda=tr("Lo que te dio el banco la última medianoche por el dinero de tu cuenta. Cuánto da se elige en Opciones, "
                                                                  "Vida, reputación y consecuencias, en Intereses del banco; y si se dice cada noche, en Decir los intereses del banco.")),
           Opcion(tr("Ingresar todo el efectivo"), mover(None, True), ayuda=tr("Con dinero negro, el banco solo admite cada día hasta cierta cantidad sin preguntar: por encima, pide explicaciones, "
                                                                          "no te lo admite y avisa a Hacienda. Ingresar poco a poco, día a día, es una manera de blanquear.")),
           Opcion(tr("Ingresar 100 euros"), mover(100, True), ayuda=AY_INGRESAR), Opcion(tr("Ingresar 500 euros"), mover(500, True), ayuda=AY_INGRESAR),
           Opcion(tr("Ingresar 1000 euros"), mover(1000, True), ayuda=AY_INGRESAR),
           Opcion(tr("Ingresar otra cantidad"), lambda: pedir_numero(app, tr("¿Cuánto ingresas? Escribe los euros y pulsa Intro"), lambda n: mover(n, True)()),
                  ayuda=AY_INGRESAR + " " + tr("Escribes tú la cantidad.")),
           Opcion(tr("Retirar 100 euros"), mover(100, False), ayuda=AY_RETIRAR), Opcion(tr("Retirar 500 euros"), mover(500, False), ayuda=AY_RETIRAR),
           Opcion(tr("Retirar 1000 euros"), mover(1000, False), ayuda=AY_RETIRAR),
           Opcion(tr("Retirar otra cantidad"), lambda: pedir_numero(app, tr("¿Cuánto retiras? Escribe los euros y pulsa Intro"), lambda n: mover(n, False)()),
                  ayuda=AY_RETIRAR + " " + tr("Escribes tú la cantidad.")),
           Opcion(tr("Retirar todo"), mover(None, False), ayuda=tr("Sacas todo el saldo de la cuenta y lo llevas encima, donde no está a salvo si te detienen o acabas en el hospital.")),
           Opcion(tr("Bolsa: comprar y vender acciones"), lambda: __import__("juego.menus_extra", fromlist=["x"]).bolsa(p), ayuda=tr("Cinco empresas de la comarca. Los precios cambian cada medianoche.")),
           Opcion(tr("Atracar el banco"), lambda: atracar(), ayuda=tr("Necesitas un arma de fuego. Cinco vigilantes, un botín enorme y cuatro niveles de búsqueda. Una vez al día por banco."))]
    if j.banda and not p.en_servidor:
        from .atracos import AYUDA_GOLPE, TEXTO_GOLPE
        ops.append(Opcion(TEXTO_GOLPE, preparar_golpe, ayuda=AYUDA_GOLPE))
    ops += p.sis.golpes_red.opciones_local(l, Opcion)        # en un servidor, el golpe grande con tu grupo o tu banda (golpes_red.py)
    if not p.en_servidor:
        from . import menus_honrado as mh
        ops.insert(13, Opcion(lambda: tr("Créditos, hipotecas y obligaciones. ") + mh.banco_txt(p), lambda: mh.menu_banco(p, l),
                             ayuda=tr("Pedir un crédito personal, ver tus cuotas y liquidarlas, y consultar lo que te van a cobrar de facturas e impuestos. "
                                   "Lo que te prestan depende de tu prestigio, de tus ingresos estables y de tus antecedentes.")))
        ops[14:14] = p.sis.vida_mas.opciones_seguros() + p.sis.plazos_fijos.opciones_banco()      # los seguros y los plazos fijos (issue 258)
    _menu(p, l, ops)


def loteria(p, l):
    from . import loteria as lot
    m = _menu(p, l, lambda: lot.opciones_venta(p, l, lambda: m.refrescar(False)),
              intro=tr("Administración de lotería. El sorteo es cada día a las nueve de la noche"))


def empenos(p, l):
    app = p.app
    j = p.j

    def vender(a):
        def f():
            precio = int(a["precio"] * 0.4 * epocas.prima_coleccion(p, a, "arma"))      # una pieza de otra época, en el presente: precio de coleccionista (1.8.4)
            del j.armas[a["id"]]
            if j.arma == a["id"]:
                j.arma = "punos"
            p.dar_dinero(precio)
            m.refrescar(False)
            app.decir(tr('Vendes {nombre} por {precio} euros.').format(nombre=(a['nombre']), precio=(precio)), True)
        return f

    def ops():
        from .menus_juego import armas_en_venta
        lista = [Opcion(tr('Vender {nombre} por {int} euros').format(nombre=(a['nombre']), int=(int(a['precio'] * 0.4 * epocas.prima_coleccion(p, a, "arma"))))
                        + epocas.coleccion_txt(p, a, "arma"), vender(a),
                        ayuda=tr("Te paga el 40 por ciento de lo que cuesta nueva. El arma deja de ser tuya y, si la llevabas en la mano, te quedas con los puños."))
                 for a in p.datos["armas"] if a["id"] in j.armas and a["precio"] > 0]
        venta = armas_en_venta(p, l)                              # lo que el prestamista tiene de segunda mano
        from . import mochila
        lista += mochila.opciones_empenos(p, l, lambda: m.refrescar(False))      # y lo que llevas en la mochila
        lista += __import__("juego.menus_joyeria", fromlist=["x"]).opciones_empenos(p, l, lambda: m.refrescar(False))      # y las joyas robadas, al perista (1.8.4)
        return venta + (lista or [Opcion(tr("No tienes nada que le interese al prestamista"),
                                         ayuda=tr("Compra las armas que hayas pagado y lo que lleves de valor en la mochila. Ahora no llevas nada de eso."))])
    m = _menu(p, l, ops)


def vender_pesca_directa(p):
    """Vende de una vez la pesca en la pescadería: antes, el inspector de la veda; el ingreso, justificado en un servidor.
    Devuelve (aviso, n, total), o None si no traes pesca."""
    j = p.j
    if not j.pescado:
        return None
    aviso = p.sis.pesca_mas.revisar_veda()                   # lo que está en veda, si hay inspector (pesca_mas.py)
    total = sum(x["valor"] for x in j.pescado)
    n = len(j.pescado)
    j.pescado = []
    contenido.ingreso(p, "pesca", total)                     # el servidor puede auditar también la venta directa
    p.dar_dinero(total)
    p.son("dinero", cat="interfaz")
    return aviso, n, total


def pescaderia(p, l):
    app = p.app
    j = p.j

    def vender():
        r = vender_pesca_directa(p)
        if r is None:
            app.decir(tr("No traes pescado. Sal al mar en barco y pulsa P para pescar."), True)
            return
        aviso, n, total = r
        if aviso:
            app.decir(aviso, True)
        app.decir(tr("Vendes {n} capturas por {euros}.").format(n=n, euros=euros(total)), True)
    from . import limpieza
    m = _menu(p, l, lambda: [Opcion(lambda: tr('Vender tu pesca: {len} capturas por {sum} euros').format(len=(len(j.pescado)), sum=(sum(x['valor'] for x in j.pescado))), vender,
                                    ayuda=tr("Vendes todo lo que has pescado de una vez y cobras al momento. Se pesca en barco, pulsando P, o desde un muelle.")),
                             Opcion(lambda: tr("Tus capturas: ") + (", ".join(x["nombre"] for x in j.pescado) or "ninguna"),
                                    ayuda=tr("Lo que has pescado y aún no has vendido. Desde tierra solo pican peces pequeños; los grandes están mar adentro."))]
              + p.sis.pesca_mas.opciones_lonja(lambda: m.refrescar(False))      # la subasta y el vivero (pesca_mas.py, issue 144)
              + limpieza.opciones_lugar(p, l, lambda: m.refrescar(False)))      # el contenedor de la lonja y la limpieza del agua (issue 67)


# ========================================================================= ocio
def gimnasio(p, l):
    j = p.j

    def entrenar():
        cuerpo = p.vp_cuerpo_activo()                            # con el cuerpo que cambia, entrenar sigue sirviendo aunque la salud esté al máximo
        if j.gimnasio_dia == p.dia:
            p.app.decir(tr("Ya has entrenado hoy. Tienes agujetas hasta en las pestañas."), True)
        elif j.salud_max >= 150 and not cuerpo:
            p.app.decir(tr("Estás en tu mejor forma. Ya no puedes mejorar más."), True)
        elif p.pagar(p.precio("gimnasio", 60)):
            j.gimnasio_dia = p.dia
            maximo = j.salud_max >= 150
            j.salud_max = min(150.0, j.salud_max + 5)
            j.salud = j.salud_max
            p.pasar_horas(2)
            p.son("lugar_gimnasio", cat="interfaz")
            p.app.decir((tr("Dos horas de pesas y saco. Tu salud máxima ya está en lo más alto, {int}.") if maximo else tr('Dos horas de pesas y saco. Tu salud máxima sube a {int}.')).format(int=(int(j.salud_max)))
                        + p.vp_entrenar(), True)
    def combate(c):
        def f():
            if p.mision or p.trabajo:
                p.app.son("error")
                p.app.decir(tr("Termina antes lo que tienes entre manos."), True)
            elif j.estrellas and p.hay_arena() and c.get("deportivo", True):     # al pabellón no se entra para despistar a la policía
                p.app.son("error")
                p.app.decir(tr("Con la policía buscándote, en el gimnasio no te dejan subir al ring. Despístalos antes."), True)
            elif p.pagar(int(c.get("inscripcion", 0))):
                p.empezar_combate(l, c)
        return f
    def ducha():
        from .necesidades import AJ as NEC
        precio = 0 if j.gimnasio_dia == p.dia else NEC.entero("ducha_gimnasio_precio")
        if p.pagar(precio):
            p.pasar_horas(0.25)
            p.son("salpicadura", vol=0.5)
            p.ha_duchado()
            p.ha_bebido(40)
            p.app.decir(tr("Te duchas en los vestuarios") + (tr(", gratis después de entrenar") if not precio else tr(', por {precio} euros').format(precio=(precio))) + tr(". Sales como nuevo."), True)
    vestuario = [Opcion(lambda: tr("Ducharte en los vestuarios") + (tr(": gratis, has entrenado hoy") if j.gimnasio_dia == p.dia else tr(': {entero} euros').format(entero=(__import__('juego.necesidades', fromlist=['x']).AJ.entero('ducha_gimnasio_precio')))),
                        ducha, ayuda=tr("Te deja limpio, como la ducha de casa. Después de entrenar, gratis."))] if p.vida_realista() else []
    _menu(p, l, vestuario + [Opcion(lambda: tr('Entrenar dos horas: {precio} euros. Salud máxima actual {int}').format(precio=(p.precio('gimnasio', 60)), int=(int(j.salud_max))), entrenar, ayuda=tr("Cada entrenamiento sube cinco puntos tu salud máxima, hasta 150. Uno al día."))] +
          [Opcion((lambda c=c: tr('{nombre}: inscripción de {get} euros. Llevas {get2} victorias').format(nombre=(c['nombre']), get=(c.get('inscripcion', 0)), get2=(j.stats.get(c['id'], 0)))), combate(c), ayuda=c.get("ayuda", ""))
           for c in p.datos.get("combates", [])])


def ropa(p, l):
    """La tienda de ropa: ropa por estilos, calzado y complementos (vestuario.py), la cesta (cesta_ropa.py) y la mochila grande."""
    from . import mochila, vestuario
    p.sis.cesta_ropa.entrar()
    ops = vestuario.menu_tienda(p, l, Menu, Opcion, _menu)
    ops.append(Opcion(tr("Vestirte con lo que ya tienes"), lambda: vestuario.menu_vestirte(p, l),
                      ayuda=tr("Lo que has comprado alguna vez es tuyo: aquí, o en tus casas, te lo pones sin pagar.")))
    ops += mochila.opcion_mochila_grande(p, lambda: None)
    ops += p.sis.ropa_hijos.opciones_tienda()                  # ropa para tus hijos (1.8.5, issue 114)
    ops.append(Opcion(lambda: p.aspecto_txt(), ayuda=tr("Lo que llevas puesto ahora. Hay quien se fija en tu estilo, y en una cita se nota si vas a su gusto.")))
    ops += p.sis.cesta_ropa.opcion(lambda: None)
    _menu(p, l, ops, clase=p.sis.cesta_ropa.menu)


def cine(p, l):
    def ver():
        if p.pagar(p.precio("cine", 12)):
            p.pasar_horas(2)
            p.j.salud = min(p.j.salud_max, p.j.salud + 10)
            p.son("lugar_cine", cat="interfaz")
            p.app.decir(tr('Hoy ponen {choice} Sales dos horas después, a las {hora_txt}.').format(choice=(random.choice(PELICULAS)), hora_txt=(p.hora_txt())), True)
    from . import espectaculos                                   # el teatro y los conciertos de esta sala (1.8.3)
    m = _menu(p, l, lambda: espectaculos.opciones_lugar(p, l, Menu, Opcion, lambda: m and p.app.cerrar(m))
              + [Opcion(tr('Ver la película de hoy: {precio} euros').format(precio=(p.precio('cine', 12))), ver, ayuda=tr("Pasan dos horas y recuperas un poco de salud."))])


def hotel(p, l):
    j = p.j

    def dormir():
        if j.estrellas:
            p.app.son("error")
            p.app.decir(tr("El recepcionista no admite huéspedes con la policía detrás."), True)
        elif p.pagar(int(l.get("precio_noche", p.precio("hotel_noche", 70)))):
            p.pasar_horas(8, dormir=True)
            j.salud = j.salud_max
            p.ha_duchado()                                       # la habitación tiene ducha
            p.ha_bebido(100)
            p.son("pasan_horas", cat="interfaz")
            p.app.decir(tr('Duermes ocho horas en una cama estupenda. Salud al máximo. Son las {hora_txt} del día {dia}.').format(hora_txt=(p.hora_txt()), dia=(p.dia)), True)
            from . import guardar_escaso
            guardado = guardar_escaso.al_dormir(p, l)            # con el modo exigente de guardar, en los sitios contados (1.8.3)
            if guardado:
                p.app.decir(guardado.strip())
    from . import limpieza
    noche = [Opcion(tr('Pasar la noche: {int} euros').format(int=(int(l.get('precio_noche', p.precio('hotel_noche', 70))))), dormir,
                    ayuda=tr("Duermes ocho horas y sales con la salud al máximo, duchado y sin sed. Con la policía detrás no te admiten."))]
    if p.limpieza_cerrado(l):                                    # un balneario con el agua aún sucia, después de su misión (issue 67)
        zona = p.limpieza_zona_lugar(l)
        _menu(p, l, lambda: [Opcion(lambda: p.limpieza_balneario_txt(l), ayuda=tr("Después de echar a los que vertían, el agua tarda unos días en bajar limpia. Si la limpias tú, abren antes."))]
              + noche + limpieza.opciones_trabajo(p, l, zona))
        return
    _menu(p, l, noche + limpieza.opciones_balneario(p, l))     # los baños del balneario, ya abiertos


def taberna(p, l):
    app = p.app
    j = p.j
    from .menus_juego import opcion_pedir_carta

    def beber():
        if p.pagar(p.precio("cana_tapa", 4)):
            p.ha_bebido(50)
            j.salud = min(j.salud_max, j.salud + 10)
            p.son("comer", cat="interfaz")
            app.decir(tr('Una caña y una tapa. Salud {int}.').format(int=(int(j.salud))), True)

    def dados(apuesta):
        def f():
            if not p.pagar(apuesta):
                return
            p.son("dados", cat="interfaz")
            yo = random.randint(1, 6) + random.randint(1, 6)
            casa = random.randint(1, 6) + random.randint(1, 6)
            if yo > casa:
                p.dar_dinero(apuesta * 2)
                txt = tr('Sacas {yo} contra {casa}. ¡Ganas {apuesta} euros!').format(yo=(yo), casa=(casa), apuesta=(apuesta))
            elif yo == casa:
                j.dinero += apuesta
                txt = tr('Empate a {yo}. Recuperas la apuesta.').format(yo=(yo))
            else:
                txt = tr('Sacas {yo} contra {casa}. Pierdes {apuesta} euros.').format(yo=(yo), casa=(casa), apuesta=(apuesta))
            app.decir(txt + tr(' Tienes {dinero}.').format(dinero=(j.dinero)), True)
        return f

    def contratar():
        n = sum(1 for e in p.personas if e.tipo == "aliado" and not e.muerto)
        if n >= 2:
            app.decir(tr("Ya llevas dos guardaespaldas. Más sería un desfile."), True)
        elif p.pagar(int(p.precio("guardaespaldas_taberna", 300) * p.hon_fama_factor())):
            p.crear_aliado()
            app.decir(tr('Un tipo enorme deja la cerveza y se levanta. Desde ahora te sigue y dispara a quien te ataque. Cobra {precio} euros cada medianoche.').format(precio=(p.precio('guardaespaldas_sueldo', 200))), True)

    def contrato():
        if p.mision or p.trabajo:
            app.son("error")
            app.decir(tr("Termina antes lo que tienes entre manos."), True)
        else:
            contratos.menu_contratos(p, l)

    def despedir():
        n = sum(1 for e in p.personas if e.tipo == "aliado")
        p.personas = [e for e in p.personas if e.tipo != "aliado"]
        app.decir(tr("Despides a tus guardaespaldas.") if n else tr("No tienes guardaespaldas."), True)
    AY_DADOS = tr("Tiras dos dados contra la casa. Si sacas más, ganas lo apostado; si empatáis, lo recuperas; si sacas menos, lo pierdes.")
    ops = ([Opcion(tr('Tomar una copa: {precio} euros').format(precio=(p.precio('copa_bar', 6))), lambda: p.consumir("alcohol", de_inventario=False) if p.pagar(p.precio("copa_bar", 6)) else None, ayuda=tr("Alcohol: sube el ánimo, pero caminas torcido y apuntas peor."))] if p.modo_adulto() else []) + \
          [Opcion(tr('Tomar una caña con tapa: {precio} euros').format(precio=(p.precio('cana_tapa', 4))), beber, ayuda=tr("Te quita la sed y recuperas un poco de salud."))] +           opcion_pedir_carta(p, l) +           [Opcion(tr("Jugar a los dados: 20 euros"), dados(20), ayuda=AY_DADOS), Opcion(tr("Jugar a los dados: 200 euros"), dados(200), ayuda=AY_DADOS),
           Opcion(lambda: tr('Contratar un guardaespaldas: {int} euros').format(int=(int(p.precio('guardaespaldas_taberna', 300) * p.hon_fama_factor()))), contratar, ayuda=tr("Te sigue a pie, sube contigo a los vehículos y dispara a tus enemigos. Máximo dos.")),
           Opcion(tr("Despedir a los guardaespaldas"), despedir, ayuda=tr("Se van todos los que llevas y dejan de cobrarte cada medianoche.")),
           Opcion(tr("Tablón de encargos: ver los contratos de hoy"), contrato, ayuda=tr("Tres encargos para elegir, cada uno de una manera: quitar de en medio a alguien con sus guardaespaldas, cazar a uno que huye en coche, "
                  "entrar a buscarle a un local, seguir a su recadero hasta la guarida, dar un escarmiento sin matar, recuperar algo robado, proteger a alguien o distraer a la policía en una redada. Cada contrato cumplido hace los siguientes más difíciles y mejor pagados."))]
    from . import loteria as lot
    ops.append(lot.opcion_en_local(p, l))
    from . import espectaculos                                   # los conciertos de la taberna, si los tiene (1.8.3)
    ops[0:0] = contratos.opciones_redada(p, l) + espectaculos.opciones_lugar(p, l, Menu, Opcion, lambda: p.app.cerrar(m))
    m = _menu(p, l, ops)
