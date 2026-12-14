"""Las tareas de tu banda, a varios a la vez (1.8.3, lo que pidieron en el foro). Opcional: Opciones, La calle, «Tareas
de la banda a varios a la vez», con sus subopciones (en qué orden salen los tuyos y si se pide confirmación).

En el móvil, Territorios, Tu banda, «Tareas, a varios a la vez»: eliges la tarea (acompañarte, vigilar, defender o cobrar
protección en un barrio, entrenar en el gimnasio, la galería de tiro o la autoescuela, vender, cocinar en un laboratorio,
llevar mercancía en un vehículo tuyo a otra localidad) o quitarla, y sale la lista de los tuyos como casillas: cada una
dice su nombre, lo que hace ahora («ya vigila Barrio Viejo», «sin tarea») y si está marcada. Espacio o Intro marca y
desmarca, con su sonido; con las flechas izquierda y derecha en la primera línea se filtra la lista (todos, sin tarea, con tarea, con esta tarea o con otra), y hay opciones
para marcar o desmarcar a todos los que se ven y para confirmar. La inicial de un nombre salta a él. Con el mando,
igual que cualquier menú. La tarea de cada uno sigue pudiéndose cambiar desde su ficha, como siempre.

Las frases están en data/datos/foro_banda.json (tareas_grupo); la mecánica de cada tarea, en banda_propia.py, capo.py y
prestamo_vehiculos.py.
"""
from .i18n import tr

from .ajustes import Ajustes

AJ = Ajustes("tareas_grupo", {"aviso_marcados": 10}, {
    "frases_hecho": [tr("Hecho: {lista} ya tienen su tarea: {tarea}."), tr("Dicho y hecho. {lista}: {tarea}.")],
    "frases_quitar": [tr("{lista} dejan lo que hacían. Siguen en la banda y vienen cuando llamas."), tr("Se acabó la tarea para {lista}.")],
}, cero=("aviso_marcados",))

FILTROS = ("todos", "sin_tarea", "con_tarea", "esta", "otra")
ORDENES = ("rango", "nombre", "lealtad", "tarea")


def activo(p):
    return bool(p.cfg["tareas_en_grupo"])


def _filtro_txt(fl):
    return {"todos": tr("todos"), "sin_tarea": tr("los que no tienen tarea"), "con_tarea": tr("los que tienen alguna tarea"),
            "esta": tr("los que ya tienen esta tarea"), "otra": tr("los que tienen otra tarea")}[fl]


def tareas_posibles(p):
    """[(tarea, nombre de la tarea)]. La tarea «prestamo:mapa» presta un vehículo a cada uno; vacía, se la quita."""
    from .sistemas import _nombre_barrio
    from . import capo
    j = p.j
    out = [("acompanar", tr("acompañarte"))]
    if p.bp_activa():
        for bid in j.territorios:
            b = _nombre_barrio(p, bid)[0]
            out += [("vigilar:" + bid, tr("vigilar {b}").format(b=b)), ("defender:" + bid, tr("defender {b}").format(b=b)),
                    ("proteccion:" + bid, tr("cobrar protección en {b}").format(b=b))]
    bt = getattr(p.sis, "banda_tareas", None)
    if bt is not None and bt.activo():
        from . import banda_tareas as BT
        for k, e in BT.ENTRENOS.items():
            out.append(("entrenar:" + k, tr("entrenar en {sitio}").format(sitio=e[1])))
    if p.modo_adulto() and p.capo_activo():
        tt = capo.tareas()
        if "vender" in tt:
            out.append(("vender", tt["vender"]))
        if "cocinar" in tt:
            for cid in j.laboratorios:
                l = p.lug(cid)
                if l is not None:
                    out.append(("cocinar:" + cid, tr("{t}: el de {casa}").format(t=tt["cocinar"], casa=p.nombre_lugar(l))))
        from . import prestamo_vehiculos as PV
        if PV.activo(p):
            vistos = set()
            for o, d, c in p.pres_vehiculos():
                for loc, m in p.pres_destinos(c):
                    if loc["mapa"] not in vistos:
                        vistos.add(loc["mapa"])
                        out.append(("prestamo:" + loc["mapa"], tr("llevar mercancía a {destino} en un vehículo tuyo").format(destino=m.nombre)))
    return out


def ordenar(p, fichas):
    from .banda_propia import rango_de
    o = p.cfg["tareas_grupo_orden"]
    if o == "nombre":
        return sorted(fichas, key=lambda f: str(f.get("n", "")).lower())
    if o == "lealtad":
        return sorted(fichas, key=lambda f: -int(f.get("lealtad", 0)))
    if o == "tarea":
        return sorted(fichas, key=lambda f: (str(f.get("tarea", "") or "~"), str(f.get("n", "")).lower()))
    return sorted(fichas, key=lambda f: (-rango_de(f)["nivel"], str(f.get("n", "")).lower()))


def aplicar(p, fichas, tarea):
    """Pone la tarea a todos esos (o se la quita, con tarea vacía). Devuelve la frase."""
    if not fichas:
        return ""
    if tarea.startswith("prestamo:"):
        from . import prestamo_vehiculos as PV
        return PV.prestar_varios(p, fichas, tarea.split(":", 1)[1])
    for f in fichas:
        f["tarea"] = tarea
        if tarea != "acompanar":                                 # quien se va a otra cosa deja de ir contigo
            for e in [e for e in p.personas if getattr(e, "de_banda", False) and getattr(e, "bid", None) == f["id"]]:
                p.personas.remove(e)
    nombres = [f["n"] for f in fichas]
    lista = ", ".join(nombres[:8]) + (tr(" y {k} más").format(k=len(nombres) - 8) if len(nombres) > 8 else "")
    if not tarea:
        return AJ.frase("frases_quitar", lista=lista)
    return AJ.frase("frases_hecho", lista=lista, tarea=p.tarea_txt(fichas[0]).rstrip("."))


def menu_tareas(p, al_cambiar=None):
    """Primero, qué tarea; luego, a quién."""
    from .menus import Menu, Opcion
    app = p.app
    if not p.j.banda:
        app.son("error")
        return app.decir(tr("No tienes a nadie en tu banda."), True)
    ops = [Opcion(tr("Quitar la tarea a varios"), lambda: menu_casillas(p, "", tr("quitarles la tarea"), al_cambiar),
                  ayuda=tr("Dejan lo que hacían: siguen en la banda y vienen cuando llamas, si hay sitio."))]
    for t, nombre in tareas_posibles(p):
        ops.append(Opcion(nombre[:1].upper() + nombre[1:], lambda t=t, nombre=nombre: menu_casillas(p, t, nombre, al_cambiar),
                          ayuda=tr("Sale la lista de los tuyos como casillas, con lo que hace cada uno: marca a los que quieras y confirma.")))
    if not (p.modo_adulto() and p.capo_activo()):
        ops.append(Opcion(tr("Vender, cocinar y llevar mercancía necesitan el contenido para adultos, y no hay en un servidor"),
                          ayuda=tr("El contenido para adultos se activa en Opciones, en una partida que no sea en un servidor.")))
    m = Menu(app, tr("Tareas de la banda, a varios a la vez: elige la tarea"), ops)
    app.abrir(m)


def menu_casillas(p, tarea, nombre, al_cambiar=None):
    """La lista de casillas: cada uno de los tuyos, lo que hace y si está marcado."""
    from .menus import Menu, Opcion
    app = p.app
    estado = {"filtro": "con_tarea" if not tarea else "todos", "marcados": set()}

    def de_viaje(f):
        return str(f.get("tarea", "")).startswith("prestamo:")

    def visibles():
        out = []
        for f in p.banda_fichas():
            t = str(f.get("tarea", "") or "")
            fl = estado["filtro"]
            if ((fl == "sin_tarea" and t) or (fl == "con_tarea" and not t) or (fl == "esta" and t != tarea)
                    or (fl == "otra" and (not t or t == tarea))):
                continue
            out.append(f)
        return ordenar(p, out)

    def que_hace(f):
        if de_viaje(f):
            return tr("está de viaje con un vehículo tuyo, no se le puede cambiar")
        t = str(f.get("tarea", "") or "")
        if not t:
            return tr("sin tarea")
        if t == tarea:
            return tr("ya tiene esta tarea")
        return tr("ya {tarea}").format(tarea=p.tarea_txt(f)[:1].lower() + p.tarea_txt(f)[1:])

    def casilla_txt(f):
        marca = tr("casilla marcada") if f["id"] in estado["marcados"] else tr("casilla sin marcar")
        baja = tr(", hoy no está disponible") if f.get("baja", 0) >= p.dia else ""
        return tr("{n}, {que}{baja}. {marca}").format(n=f["n"], que=que_hace(f), baja=baja, marca=marca)

    def alternar(f):
        def g():
            if de_viaje(f):
                app.son("error")
                return app.decir(tr("{n} está de viaje: vuelve a medianoche.").format(n=f["n"]), True)
            if f["id"] in estado["marcados"]:
                estado["marcados"].discard(f["id"])
                p.son("tarea_desmarca", cat="interfaz", vol=0.6)
                app.decir(tr("Sin marcar"), True)
            else:
                estado["marcados"].add(f["id"])
                p.son("tarea_marca", cat="interfaz", vol=0.6)
                app.decir(tr("Marcada"), True)
        return g

    def filtrar(d):
        i = FILTROS.index(estado["filtro"])
        estado["filtro"] = FILTROS[(i + d) % len(FILTROS)]
        m.refrescar(False)
        m.i = 0

    def todos(si):
        def g():
            vis = [f for f in visibles() if not de_viaje(f)]
            for f in vis:
                (estado["marcados"].add if si else estado["marcados"].discard)(f["id"])
            p.son("tarea_marca" if si else "tarea_desmarca", cat="interfaz", vol=0.6)
            app.decir((tr("Marcados los {k} de la lista.") if si else tr("Desmarcados los {k} de la lista.")).format(k=len(vis)), True)
        return g

    def elegidos():
        return [f for f in p.banda_fichas() if f["id"] in estado["marcados"] and not de_viaje(f)]

    def hacer():
        fs = elegidos()
        texto = aplicar(p, fs, tarea)
        while m in app.pila:
            app.cerrar(app.pila[-1])
        app.decir(texto, True)
        if al_cambiar:
            al_cambiar()

    def confirmar():
        fs = elegidos()
        if not fs:
            app.son("error")
            return app.decir(tr("No has marcado a nadie. Marca con Espacio o Intro a los que quieras."), True)
        if not p.cfg["tareas_grupo_confirmar"]:
            return hacer()
        pregunta = (tr("¿Les quitas la tarea a {k}?") if not tarea else tr("¿{k} se ponen a {tarea}?")).format(k=len(fs), tarea=nombre)
        conf = Menu(app, pregunta, [Opcion(tr("Sí"), lambda: (app.cerrar(conf), hacer()), ayuda=tr("Se hace ya.")),
                                    Opcion(tr("No, volver a la lista"), lambda: app.cerrar(conf), ayuda=tr("No cambia nada: los marcados siguen marcados."))])
        app.abrir(conf)

    def ops():
        vis = visibles()
        lista = [Opcion(lambda: tr("Filtro: {f}. Se ven {k}. Flechas izquierda y derecha para cambiarlo").format(f=_filtro_txt(estado["filtro"]), k=len(visibles())),
                        ajuste=filtrar, ayuda=tr("Cambia qué casillas se ven: todos, los que no tienen tarea, los que tienen alguna, los que ya tienen esta tarea o los que tienen otra. "
                                                 "Lo marcado sigue marcado aunque no se vea."))]
        lista += [Opcion(lambda f=f: casilla_txt(f), alternar(f), callado=True,
                         ayuda=tr("Espacio o Intro marca o desmarca. La inicial de un nombre salta a él.")) for f in vis]
        if not vis:
            lista.append(Opcion(tr("Nadie con este filtro"), ayuda=tr("Cambia el filtro en la primera línea, con las flechas izquierda y derecha.")))
        lista += [Opcion(tr("Marcar a todos los de la lista"), todos(True), callado=True, ayuda=tr("Solo los que se ven con el filtro de ahora.")),
                  Opcion(tr("Desmarcar a todos los de la lista"), todos(False), callado=True, ayuda=tr("Solo los que se ven con el filtro de ahora.")),
                  Opcion(lambda: (tr("Confirmar: quitarles la tarea a los {k} marcados") if not tarea else tr("Confirmar: {tarea}, a los {k} marcados")).format(
                      k=len(elegidos()), tarea=nombre), confirmar, ayuda=tr("Les da la tarea, o se la quita, a todos los marcados a la vez."))]
        return lista
    m = Menu(app, tr("Tarea: {tarea}. Marca a quién").format(tarea=nombre), ops,
             intro=tr("Espacio o Intro marca o desmarca; flechas izquierda y derecha en la primera línea, el filtro"))
    app.abrir(m)
    return m
