"""Los menús de los trabajos de la mina, el campo y el ferry (issue 68, versión 1.8.1): la bocamina de la mina, la
cooperativa del campo con su parcela y la terminal del ferry (en tierra y en el muelle de la isla).

Lo llama la entrada a los lugares (menus_juego.lugar) cuando el lugar es una mina, una cooperativa o una terminal de los
datos (trabajos_mundo.es_suyo), y el menú del embarcadero añade lo del ferry en el muelle de una isla. Las pantallas que
se juegan están en faenas.py.
"""
from .i18n import tr
import random

from . import faenas, menus_iglesia, trabajos_mundo as TM
from .menus import Menu, Opcion
from .trabajos_mundo import AJ, euros_txt, hora_txt


def _no(p, texto):
    p.app.son("error")
    p.decir(texto, True)


def _al_juego(p):
    """Cierra los menús que haya encima de la partida y sales del local: la faena se abre sobre el juego."""
    app = p.app
    while len(app.pila) > 1 and app.pila[-1] is not p:
        app.pila.pop()
    app.teclas.clear()
    p.salir_interior(silencio=True)


def _empleo(p, ident):
    return p.hon_empleo(ident) if ident else None


def _opciones_contrato(p, ident, refrescar):
    """Firmar aquí mismo el contrato fijo de este sitio, o lo que llevas de él."""
    c = _empleo(p, ident)
    if c is None:
        return []
    j = p.j
    if j.contrato and j.contrato.get("empleo") == ident:
        return [Opcion(lambda: tr("Tu contrato: ") + p.hon_contrato_txt(), ayuda=tr("Cada turno de aquí cuenta para tu contrato fijo. Se mira y se deja en el móvil, en Vida, reputación y consecuencias, Tu trabajo."))]
    motivo = p.hon_firma_motivo(c)
    pu = c["puestos"][0]

    def firmar():
        if p.hon_firmar(c):
            refrescar()
    return [Opcion(tr("Firmar el contrato fijo con {empresa}: empiezas de {puesto}, {n} euros de nómina").format(empresa=c["empresa"], puesto=pu["nombre"], n=int(TM._num(pu, "sueldo")))
                   + (tr(". Ahora no puedes: {motivo}").format(motivo=motivo) if motivo else ""), firmar,
                   ayuda=tr("Como los de la oficina de empleo: un jefe, unos turnos cada periodo, una evaluación y una nómina, además de lo que cobras por cada turno. Con buenas evaluaciones, asciendes."))]


# ====================================================================== la mina
def menu_mina(p, l, mina):
    app = p.app
    if p.j.veh:
        return app.decir(tr("{nombre}. Bájate del vehículo con F para entrar.").format(nombre=l.nombre), True)

    def titulo():
        e = p.mina_estado(mina)
        t = l.nombre + ". " + ({"compania": tr("Es de {e}").format(e=p.mina_empresa(mina)), "huelga": tr("Los mineros están en huelga"),
                                "cooperativa": tr("Es de {e}").format(e=p.mina_empresa(mina))}[e])
        return t + ". " + tr("Son las {hora}").format(hora=p.hora_txt())

    def bajar(turno):
        def f():
            mot = p.mina_turno_motivo(mina, turno)
            if mot:
                return _no(p, mot)
            espera = p.mina_espera(turno)
            _al_juego(p)
            if espera and espera > 0.5:
                p.son("pasan_horas", cat="interfaz")
                p.pasar_horas(espera / 60.0)
                p.decir(tr("Esperas en la bocamina, con los del relevo, hasta las {hora}.").format(hora=hora_txt(turno[2])))
            app.abrir(faenas.TurnoMina(p, mina, turno))
        return f

    def ayuda_turno(turno):
        euros, detalle = p.mina_paga(mina, turno, AJ.entero("mina_vagonetas"))
        espera = p.mina_espera(turno)
        t = tr("Paga unos {e} si cumples el turno entero: {d}").format(e=euros_txt(euros), d=detalle)
        if espera is None:
            t += " " + tr("Ahora no llegas: ya ha empezado.")
        elif espera > 0.5:
            t += " " + tr("Entra a las {hora}: esperarás en la bocamina.").format(hora=hora_txt(turno[2]))
        return t

    def esquirol():
        def si():
            app.cerrar(c)
            p.mina_esquirol(mina)
            m.refrescar(False)
        c = Menu(app, tr("¿Cruzas el piquete?"), [
            Opcion(tr("Sí, cruzar el piquete y trabajar para la compañía"), si,
                   ayuda=tr("La compañía paga un extra a los esquiroles, pero los vecinos no lo olvidan: baja tu prestigio. Puedes seguir yendo al piquete, aunque ya nadie te mirará igual.")),
            Opcion(tr("No, mejor no"), lambda: app.cerrar(c))])
        app.abrir(c)

    def como():
        app.decir(tr("Se baja en la jaula y se recorren las galerías de oído: en cada cruce, los martillos del tajo suenan por donde hay que ir. En el tajo se perforan los barrenos con Espacio, "
                     "se corre al refugio con flecha abajo cuando gritan «¡pega!», se sanea el techo con el pico y se carga el mineral en las vagonetas con Intro, empujándolas con flecha arriba hasta el pozo. "
                     "Si cruje el entibado, flecha abajo te aparta; si pita el grisú, flecha abajo te retira a la galería ventilada y ni se te ocurra hacer chispas. El cansancio te hace más lento: R descansa. "
                     "Es el trabajo mejor pagado del juego, con plus de peligrosidad y, de noche, de nocturnidad. Un turno al día."), True)

    def ops():
        e = p.mina_estado(mina)
        lista = []
        if e == "cooperativa":
            lista.append(Opcion(AJ.frase("frases_mina_coop"), ayuda=tr("Desde «Huelga general», la mina es de los mineros: más sueldo, mejor nómina y menos riesgo.")))
        elif e == "huelga":
            lista.append(Opcion(AJ.frase("frases_mina_huelga"), ayuda=tr("La huelga dura hasta que la mina deje de ser de Belmonte. Puedes unirte al piquete o cruzarlo.")))
            lista.append(Opcion(tr("Unirte al piquete unas horas"), lambda: (p.mina_piquete(mina), m.refrescar(False)),
                                ayuda=tr("No cobras, pero los vecinos y tu ánimo lo agradecen. Una vez al día.")))
            if p.tm()["huelga"] != "esquirol":
                lista.append(Opcion(tr("Cruzar el piquete como esquirol"), esquirol, ayuda=tr("Para trabajar en la mina durante la huelga. Te pregunta antes.")))
        if e != "huelga" or p.tm()["huelga"] == "esquirol":
            for turno in TM.TURNOS:
                lista.append(Opcion(tr("Bajar en el turno {nombre}, que entra a las {hora}").format(nombre=turno[1], hora=hora_txt(turno[2])), bajar(turno), ayuda=ayuda_turno(turno), callado=True))
        lista += _opciones_contrato(p, mina.get("empleo"), lambda: m.refrescar(False))
        lista.append(Opcion(tr("Cómo es el trabajo en la mina"), como, ayuda=tr("Lo explica todo, sin empezar nada.")))
        return lista
    if not TM.activo(p):
        return None
    m = Menu(app, titulo, ops, intro=(p.tm_motivo() if p.en_servidor else None))
    app.abrir(m)
    return m


# ====================================================================== el campo
def menu_campo(p, l, campo):
    app = p.app
    if p.j.veh:
        return app.decir(tr("{nombre}. Bájate del vehículo con F para entrar.").format(nombre=l.nombre), True)
    jefe = str(campo.get("jefe", ""))

    def titulo():
        return tr("{nombre}. {est} y {tiempo}. Tienes {dinero} euros").format(nombre=l.nombre, est=TM.estacion_txt(TM.estacion(p)), tiempo=tr("llueve") if p.lluvia else tr("no llueve"), dinero=p.j.dinero)

    def empezar(f):
        def g():
            mot = p.campo_motivo(campo, f)
            if mot:
                return _no(p, mot)
            _al_juego(p)
            clase = {"tractor": faenas.FaenaTractor, "recoleccion": faenas.FaenaRecoleccion, "sacos": faenas.FaenaSacos}[f["tipo"]]
            app.abrir(clase(p, campo, f))
        return g

    def ayuda_faena(f, motivo):
        t = str(f.get("desc", ""))
        if motivo:
            t += " " + motivo
        return t.strip() or None

    def parcela():
        menu_parcela(p, l, campo)

    def ops():
        lista = [Opcion(AJ.frase("frases_anselmo", jefe=jefe) if p.campo_confia(campo) else AJ.frase("frases_anselmo_desconfia", jefe=jefe),
                        ayuda=tr("Las faenas cambian con la estación: cada estación dura una semana. Con lluvia, con el tractor no se puede.") + (
                            "" if p.campo_confia(campo) else " " + tr("Hasta que te ganes su confianza, solo hay sacos, y a precio de forastero.")))]
        for f, motivo in p.faenas_hoy(campo):
            lista.append(Opcion(str(f["nombre"]) + (tr(". Hoy no: {m}").format(m=motivo.rstrip(".")) if motivo else ""), empezar(f),
                                ayuda=ayuda_faena(f, motivo), callado=True))
        lista.append(Opcion(lambda: tr("Tu parcela. ") + p.parcela_estado_txt(), parcela,
                            ayuda=tr("Alquila una parcela pequeña, siembra lo que toque en la estación, riégala, escárdala, cosecha y vende aquí tu cosecha.")))
        lista += p.sis.ganaderia.opciones_lugar(l)
        lista += _opciones_contrato(p, campo.get("empleo"), lambda: m.refrescar(False))
        return lista
    if not TM.activo(p):
        return None
    m = Menu(app, titulo, ops, intro=(p.tm_motivo() if p.en_servidor else None))
    app.abrir(m)
    return m


def menu_parcela(p, l, campo):
    app = p.app

    def alquilar():
        if p.parcela_alquilar(campo):
            m.refrescar(False)

    def sembrar():
        est = TM.estacion(p)
        ops = []
        for c in TM.CULTIVOS:
            if est in (c.get("siembra") or []):
                ops.append(Opcion(tr("{nombre}: semilla {s}, listo en {d} días, unos {kg} kilos").format(nombre=c["nombre"], s=euros_txt(TM._num(c, "semilla", 20)), d=int(TM._num(c, "dias", 7)), kg=int(TM._num(c, "kg", 100))),
                                  (lambda c=c: (app.cerrar(ms), p.parcela_sembrar(c), m.refrescar(False))),
                                  ayuda=tr("Se paga a {e} el kilo, más o menos según el día. Crece bien {est}.").format(e=round(TM._num(c, "precio_kg", 1.0), 2), est=", ".join(TM.en_estacion(x) for x in (c.get("crece") or c.get("siembra") or [])))))
        if not ops:
            return _no(p, tr("Ahora, {est}, no se siembra nada.").format(est=TM.en_estacion(est)))
        ms = Menu(app, tr("¿Qué siembras? {est}").format(est=TM.estacion_txt(est)), ops)
        app.abrir(ms)

    def labrar():
        mot = p.tm_motivo()
        if mot:
            return _no(p, mot)
        if p.lluvia:
            return _no(p, AJ.frase("frases_campo_lluvia"))

        def al_acabar(faena, motivo):
            if motivo == "fin":
                p.parcela()["labrada"] = True
                p.pasar_horas(1)
                p.decir(tr("Parcela labrada: lo que siembres crecerá con más fuerza. Son las {hora}.").format(hora=p.hora_txt()), True)
            else:
                p.decir(tr("Dejas la parcela a medio labrar."), True)
        _al_juego(p)
        app.abrir(faenas.FaenaTractor(p, campo, {"id": "labrar", "nombre": tr("Labrar tu parcela"), "tipo": "tractor"}, surcos=AJ.entero("parcela_labrar_surcos"), al_acabar=al_acabar))

    def ops():
        lista = [Opcion(lambda: p.parcela_estado_txt(), ayuda=tr("Cómo está tu parcela. Intro lo vuelve a leer."))]
        precio = int(TM._num(campo, "parcela_precio", AJ("parcela_precio")))
        if p.en_servidor:
            lista.append(Opcion(tr("Alquilar una parcela: no se puede en un servidor"), ayuda=tr("En un servidor en línea el dinero lo arbitra él.")))
            return lista
        tiene = p.parcela_tiene()
        lista.append(Opcion((tr("Renovar el alquiler {d} días más: {e}") if tiene else tr("Alquilar una parcela {d} días: {e}")).format(d=AJ.entero("parcela_dias"), e=euros_txt(precio)), alquilar,
                            ayuda=tr("Si se acaba el alquiler sin renovarlo, pierdes la parcela con lo que tenga sembrado.")))
        if tiene:
            if p.parcela_cultivo() is None:
                if not p.parcela().get("labrada"):
                    lista.append(Opcion(tr("Labrar la parcela con el tractor"), labrar, ayuda=tr("Dos surcos con el tractor, siguiendo el surco de oído. Lo que siembres después crecerá más fuerte. Con lluvia no se puede."), callado=True))
                lista.append(Opcion(tr("Sembrar"), sembrar, ayuda=tr("Lo que se siembra depende de la estación.")))
            else:
                if p.parcela_lista():
                    lista.append(Opcion(tr("Cosechar"), lambda: (p.parcela_cosechar(), m.refrescar(False)), ayuda=tr("La cosecha va al almacén de la cooperativa, para venderla cuando quieras.")))
                lista.append(Opcion(tr("Regar: {h} hora").format(h=int(AJ("parcela_regar_horas"))), lambda: (p.parcela_regar(), m.refrescar(False)),
                                    ayuda=tr("La tierra se seca cada día, más en verano. La lluvia riega sola.")))
                lista.append(Opcion(tr("Escardar las malas hierbas: {h} horas").format(h=int(AJ("parcela_escardar_horas"))), lambda: (p.parcela_escardar(), m.refrescar(False)),
                                    ayuda=tr("Las malas hierbas crecen cada día y le quitan fuerza al cultivo.")))
                if p.sis.ganaderia.parcela_abonable():      # el estiércol de tu ganado (ganaderia.py)
                    lista.append(Opcion(tr("Abonar la parcela con el estiércol de tu granja: {n} kilos").format(n=TM.AJ.entero("parcela_abono_estiercol")),
                                        lambda: (p.app.decir(p.sis.ganaderia.abonar_parcela(), True), m.refrescar(False)),
                                        ayuda=tr("Cada abono da un {p} por ciento más de cosecha. El abono se gasta al cosechar.").format(p=int(TM.AJ("parcela_abono_rendimiento")))))
            lista += p.sis.campo_conflictos.opciones_parcela(lambda: m.refrescar(False))      # el pastor eléctrico contra los jabalíes (campo_conflictos.py)
        kg = int(p.parcela().get("kg", 0) or 0)
        if kg:
            lista.append(Opcion(lambda: tr("Vender tu cosecha a la cooperativa: {kg} kilos de {c} a {e} el kilo").format(kg=int(p.parcela().get("kg", 0) or 0), c=p.parcela().get("kg_nombre", ""), e=round(p.parcela_precio_hoy(), 2)),
                                lambda: (p.parcela_vender_todo(campo), m.refrescar(False)), ayuda=tr("El precio cambia un poco cada día.")))
        return lista
    m = Menu(app, tr("Tu parcela en {nombre}").format(nombre=l.nombre), ops)
    app.abrir(m)
    return m


# ====================================================================== el ferry
def _salida_txt(p, linea, sentido, h, falta):
    dest = p.ferry_destino(linea, sentido)
    t = tr("a las {hora} hacia {dest}").format(hora=hora_txt(h), dest=dest.nombre if dest else "")
    if falta < 1:
        t += tr(", sale ya")
    elif falta < 60:
        t += tr(", dentro de {n} minutos").format(n=int(round(falta)))
    return t


def opciones_ferry(p, l, refrescar=None):
    """Lo del ferry en una terminal: el billete, el horario, el marinero y el patrón."""
    if not TM.activo(p):
        return []
    app = p.app
    out = []
    cierre = p.cl_ferry_cerrado()                                # temporal en la costa: hoy no sale ningún ferry (clima.py)
    if cierre and TM.ferris_de(l):
        return [Opcion(cierre, ayuda=tr("Con temporal, Capitanía cierra el puerto. Cuando amaine, vuelven a salir a su hora."))]
    for linea, sentido in TM.ferris_de(l):
        salidas = p.ferry_salidas(linea, sentido)
        precio = int(TM._num(linea, "precio", 18))

        def billete(linea=linea, sentido=sentido, h=None, falta=0.0):
            def f():
                if p.j.estrellas:
                    return _no(p, tr("En el control de embarque hay un agente mirando una foto tuya. Hoy no viajas."))
                if p.j.veh:
                    return _no(p, tr("Bájate del vehículo: el ferry de las islas solo lleva pasaje."))
                if falta > AJ("ferry_espera_max") * 60:
                    return _no(p, tr("Esa sale dentro de mucho. Elige una más cercana."))
                if not p.pagar(int(TM._num(linea, "precio", 18))):
                    return None
                _al_juego(p)
                if falta > 0.5:
                    p.son("pasan_horas", cat="interfaz")
                    p.pasar_horas(falta / 60.0)
                    p.decir(tr("Esperas en la terminal hasta las {hora}.").format(hora=hora_txt(h)))
                travesia(p, linea, sentido)
            return f

        def trabajar(linea=linea, sentido=sentido, h=None, falta=0.0, patron=False):
            def f():
                mot = p.tm_motivo() or (p.ferry_licencia_motivo(linea) if patron else "")
                if mot:
                    return _no(p, mot)
                if falta > AJ("ferry_espera_max") * 60:
                    return _no(p, tr("Esa sale dentro de mucho. Elige una más cercana."))
                _al_juego(p)
                if falta > 0.5:
                    p.son("pasan_horas", cat="interfaz")
                    p.pasar_horas(falta / 60.0)
                    p.decir(tr("Esperas en la terminal hasta las {hora}.").format(hora=hora_txt(h)))
                app.abrir((faenas.PuenteFerry if patron else faenas.TurnoMarinero)(p, linea, sentido))
            return f
        for h, falta in salidas:
            out.append(Opcion(tr("Billete del {barco} {salida}: {e}").format(barco=linea.get("barco", ""), salida=_salida_txt(p, linea, sentido, h, falta), e=euros_txt(precio)),
                              billete(h=h, falta=falta), callado=True,
                              ayuda=tr("De pasajero: la travesía dura unos {n} minutos, con la megafonía, el mar y la cafetería. Intro adelanta, Escape llega ya.").format(n=int(TM._num(linea, "minutos", 50)))))
        horario = ", ".join(hora_txt(h) for h in (linea["_ida"] if sentido == "ida" else linea["_vuelta"]))
        out.append(Opcion(tr("Horario de {nombre}: salidas a las {h}").format(nombre=linea.get("nombre", ""), h=horario), ayuda=tr("Todos los días. El último sale a medianoche.") if 0 in (linea["_ida"] if sentido == "ida" else linea["_vuelta"]) else None))
        if salidas:
            h, falta = salidas[0]
            out.append(Opcion(tr("Trabajar de marinero en la salida {salida}: unos {e}").format(salida=_salida_txt(p, linea, sentido, h, falta), e=euros_txt(TM._num(linea, "paga_marinero", 140) * p.mult_trabajo("marinero"))),
                              trabajar(h=h, falta=falta), callado=True,
                              ayuda=tr("Zarpas a las voces del contramaestre, atiendes al pasaje en la travesía y lanzas la estacha al llegar. Cada fallo resta de la paga. Te deja en el otro puerto.")))
            lic = p.ferry_licencia_motivo(linea)
            out.append(Opcion(tr("Llevar el ferry de patrón en la salida {salida}: unos {e}").format(salida=_salida_txt(p, linea, sentido, h, falta), e=euros_txt(TM._num(linea, "paga_patron", 320) * p.mult_trabajo("patron")))
                              + (tr(". Te falta la licencia") if lic else ""), trabajar(h=h, falta=falta, patron=True), callado=True,
                              ayuda=tr("Desde el puente: telégrafo, timón, canal balizado, veleros y atraque. Extra por puntualidad, descuentos por las quejas del pasaje y sanciones. ") + (lic or tr("Tienes la licencia."))))
    if out:
        out += _opciones_contrato(p, next((x.get("empleo") for x, _ in TM.ferris_de(l) if x.get("empleo")), None), refrescar or (lambda: None))
        out.append(Opcion(tr("Cómo es el trabajo en el ferry"), lambda: app.decir(tr(
            "De marinero, el contramaestre da voces y cada una se cumple con su tecla: larga a proa con flecha arriba, a popa con flecha abajo, los cabos de babor y estribor con las flechas izquierda y derecha, "
            "subir la rampa con Intro y trincar los coches con Espacio. En la travesía hay pasajeros mareados, hombre al agua y cubierta que baldear. Al llegar se lanza la estacha con Espacio cuando el bolardo suena delante. "
            "De patrón, con la licencia de patrón de pasaje que se saca en una academia: el telégrafo con flecha arriba y abajo, el timón con izquierda y derecha, la bocina con la H y la megafonía con la A, "
            "siguiendo la baliza del puerto de destino y sin salirse del canal balizado."), True), ayuda=tr("Lo explica todo, sin empezar nada.")))
    return out


def menu_terminal(p, l):
    app = p.app
    if p.j.veh:
        return app.decir(tr("{nombre}. Bájate del vehículo con F para entrar.").format(nombre=l.nombre), True)
    m = Menu(app, lambda: tr("{nombre}. Son las {hora}. Tienes {dinero} euros").format(nombre=l.nombre, hora=p.hora_txt(), dinero=p.j.dinero),
             lambda: opciones_ferry(p, l, lambda: m.refrescar(False)))
    app.abrir(m)
    return m


def travesia(p, linea, sentido):
    """La travesía de pasajero: una escena por partes, con la megafonía, el mar, la cafetería y la llegada."""
    dest = p.ferry_destino(linea, sentido)
    nombre_dest = dest.nombre if dest else ""
    barco = str(linea.get("barco", ""))
    minutos = int(TM._num(linea, "minutos", 50))
    hecho = [False]

    def llegar():
        if hecho[0]:
            return
        hecho[0] = True
        p.pasar_horas(minutos / 60.0)
        p.ferry_llegar(linea, sentido)

    if not p.cfg["viajes_trayecto"]:
        p.son("ferry_bocina", cat="interfaz", vol=0.6)
        return llegar()
    c = Travesia(p, tr("Ferry {barco} hacia {dest}").format(barco=barco, dest=nombre_dest), al_acabar=llegar, al_salir=llegar)
    seg = AJ("ferry_seg")
    mal = p.lluvia
    rng = random.Random()

    def embarque():
        c.son("rampa_ferry", vol=0.6)
        c.son("ferry_bocina", vol=0.8)
        c.bucle("ferry_motor", vol=0.25)
        c.bucle("olas_casco", vol=0.3)
        c.decir(AJ.frase("frases_ferry_embarque", barco=barco, destino=nombre_dest))

    def bienvenida():
        c.son("megafonia_ferry", vol=0.6)
        c.decir(AJ.frase("frases_ferry_bienvenida", barco=barco, destino=nombre_dest, minutos=minutos))

    def cafeteria_abre():
        c.son("megafonia_ferry", vol=0.6)
        c.decir(AJ.frase("frases_ferry_cafeteria_abre"))

    def que_haces():
        def cubierta():
            c.son("viento_playa", vol=0.5)
            c.son("gaviota", vol=0.5, pan=-0.5)
            p.cambiar_animo(2)
            c.decir(tr("Subes a cubierta. El viento te despeina, las gaviotas siguen la estela y el mar brilla hasta el horizonte."))

        def cafe():
            if not p.pagar(AJ.entero("ferry_cafe")):
                return c.decir(tr("No te llega ni para un café."))
            c.son("beber", vol=0.6)
            p.ha_bebido(40.0)
            c.decir(tr("Te tomas un café en la barra de la cafetería, mirando el mar por el ojo de buey."))

        def bocadillo():
            if not p.pagar(AJ.entero("ferry_bocadillo")):
                return c.decir(tr("No te llega para el bocadillo."))
            c.son("comer", vol=0.6)
            c.decir(tr("Un bocadillo de tortilla en la cafetería del ferry. Sabe a vacaciones."))

        def descansar():
            c.decir(tr("Te sientas en una butaca del salón, cierras los ojos y te dejas mecer por el barco."))
            p.cambiar_animo(1)
        c.elegir(tr("¿Qué haces durante la travesía?"), [
            (tr("Subir a cubierta a ver el mar"), tr("El viento, las gaviotas y el mar. Con mala mar, el aire fresco evita el mareo."), cubierta),
            (tr("Tomar un café en la cafetería: {e}").format(e=euros_txt(AJ.entero("ferry_cafe"))), tr("Quita la sed."), cafe),
            (tr("Comer un bocadillo: {e}").format(e=euros_txt(AJ.entero("ferry_bocadillo"))), tr("Quita el hambre."), bocadillo),
            (tr("Sentarte en el salón y descansar"), tr("No haces nada más: la travesía sigue."), descansar)])

    def mar():
        c.son("gaviota", vol=0.4, pan=0.4)
        if mal:
            c.son("trueno", vol=0.3)
            t = AJ.frase("frases_ferry_picado")
            if rng.random() < AJ("ferry_mareo_pct") / 100.0:
                p.cambiar_animo(-3)
                t += " " + AJ.frase("frases_ferry_mareo")
            return c.decir(t)
        if rng.random() < 0.4:
            c.son("salpicadura", vol=0.5, pan=0.6)
            return c.decir(AJ.frase("frases_ferry_delfines"))
        c.decir(AJ.frase("frases_ferry_mar"))

    def llegada():
        c.son("megafonia_ferry", vol=0.6)
        c.decir(AJ.frase("frases_ferry_llegada", destino=nombre_dest))

    def atraque():
        c.son("ferry_bocina", vol=0.8)
        c.son("cabo_amarre", vol=0.6)
        c.son("rampa_ferry", vol=0.6)
    c.paso(1.0, tr("el embarque"), embarque)
    c.paso(seg, tr("la bienvenida a bordo"), bienvenida)
    c.paso(seg, tr("la cafetería abre"), cafeteria_abre)
    c.paso(seg * 0.6, tr("la travesía"), que_haces)
    c.paso(seg, tr("en alta mar"), mar)
    c.paso(seg, tr("la llegada"), llegada)
    c.paso(seg * 0.8, tr("el atraque"), atraque)
    c.paso(2.0, tr("bajar a tierra"), lambda: None)
    p.app.abrir(c)


class Travesia(menus_iglesia.Ceremonia):
    """La travesía de pasajero: como una ceremonia por partes, pero Escape llega ya y F1 dice las teclas del ferry."""

    def al_entrar(self):
        if not self.empezado:
            self.empezado = True
            self.t = self.pasos[0][0] if self.pasos else 0.0
            self.app.decir(self.titulo + ". " + tr("Intro, al momento siguiente; Escape, llegar ya; F1, las teclas."), True)
            return
        super().al_entrar()

    def ayuda(self):
        return tr("Intro pasa al momento siguiente. N repite lo último. Tabulador dice en qué momento de la travesía estás. Escape te lleva ya al puerto de destino.")


def menu_lugar(p, l):
    """El menú de la mina, la cooperativa o la terminal del ferry."""
    mina, campo = TM.mina_de(l), TM.campo_de(l)
    if mina is not None:
        return menu_mina(p, l, mina)
    if campo is not None:
        return menu_campo(p, l, campo)
    return menu_terminal(p, l)
