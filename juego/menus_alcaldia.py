"""Las pantallas de la alcaldía (alcaldia.py, 1.8.4, issue 87): el ayuntamiento de cada localidad (el registro de
candidaturas y tu despacho), y en el móvil, La alcaldía: tu candidatura y la campaña, lo que gobiernas (los asuntos que
llegan al móvil, las crisis y la valoración; con un títere, todo) y tomar un ayuntamiento sin elecciones."""
from .i18n import tr

from .formato import euros
from .menus import Menu, Opcion
from . import alcaldia as AL, menus_alcaldia_red, poder as PO


def _decir(p, t, error=False):
    if error:
        p.app.son("error")
    if t:
        p.decir(PO.huecos(t), True)


def _al_juego(p):
    while len(p.app.pila) > 1 and p.app.pila[-1] is not p:
        p.app.pila.pop()


def _hecho(p, m, f, cerrar=None):
    """Una acción que dice su resultado y refresca el menú (o vuelve al que se diga)."""
    def g():
        t = f()
        if cerrar is not None:
            while p.app.pila[-1] is not cerrar and len(p.app.pila) > 1:
                p.app.pila.pop()
        _decir(p, t, not t)
        cima = p.app.pila[-1]
        if hasattr(cima, "refrescar"):
            cima.refrescar(False)
    return g


def _volver(app, m_ref):
    return Opcion(tr("Volver"), lambda: app.cerrar(m_ref[0]))


def _resumen(p):
    gob = p.alc_gobernadas()
    if gob:
        return "; ".join(_gob_txt(p, mid) for mid in gob)
    c = p.alc_cand()
    if c:
        return tr("candidat[o|a] en {loc}").format(loc=p.alc_nombre_loc(c["loc"]))
    return tr("sin cargo")


def _gob_txt(p, mid):
    l = p.alc_l(mid)
    quien = tr("tu títere") if p.alc_titere(mid) else p.alc_cargo(p.j.genero)
    return tr("{loc}, {quien}: aprobación del {pct} por ciento, {arcas} euros en las arcas").format(loc=p.alc_nombre_loc(mid), quien=quien,
                                                                                                   pct=int(round(p.alc_aprobacion(mid))), arcas=int(l.get("arcas") or 0))


def opciones_movil(p, Opcion_):
    if AL.nivel(p) == "no":
        return []
    return [Opcion_(lambda: PO.huecos(tr("La alcaldía: ") + _resumen(p)), lambda: menu_movil(p),
                    ayuda=tr("Presentarte a las elecciones de cualquier localidad y hacer la campaña, lo que gobiernas (los asuntos que llegan al móvil, "
                             "las crisis y la valoración; con un títere, todo) y tomar un ayuntamiento sin elecciones. El registro y tu despacho están en el "
                             "ayuntamiento de cada localidad."))]


# ====================================================================== el móvil
def menu_movil(p):
    app = p.app
    mr = [None]

    def ops():
        lista = []
        yo = p.alc_yo()
        for mid in p.alc_gobernadas():
            lista.append(Opcion(lambda mid=mid: _gob_txt(p, mid), (lambda mid=mid: menu_despacho(p, mid, movil=not p.alc_titere(mid))),
                                ayuda=tr("Con un títere lo decides todo por el móvil. Siendo tú quien gobierna, por el móvil llevas los asuntos que te deja tu "
                                         "secretaria o secretario, las crisis y la valoración; el presupuesto, el pleno, las obras y los sobres, en el despacho.")))
        if yo.get("periodista"):
            lista.append(Opcion(tr("Un periodista pregunta por tus sobres"), lambda: menu_periodista(p),
                                ayuda=tr("Pagarle para que lo guarde, negarlo todo o dejar los sobres para que la investigación se enfríe.")))
        if float(yo.get("inv", 0)) > 0 or yo.get("causa"):
            if hasattr(p, "jus"):
                p._alc_revisar_causa()                           # si el juicio ya ha acabado, que no espere a medianoche (foro 982)
            lista.append(Opcion(lambda: tr("La investigación: ") + p.alc_inv_txt(),
                                ayuda=tr("Sube con cada sobre y con el hilo de tus títeres; baja si lo dejas. Al final, una jueza abre una causa.")))
        c = p.alc_cand()
        if c:
            lista.append(Opcion(lambda: PO.huecos(tr("Tu candidatura en {loc}. ").format(loc=p.alc_nombre_loc(c["loc"]))) + (p.alc_encuesta_txt(c["loc"]) or tr("La campaña aún no ha empezado.")),
                                lambda: menu_campana(p, c["loc"]), ayuda=tr("Tu programa, los mítines, el puerta a puerta, la radio, la prensa y la campaña sucia.")))
        elif not p.alc_gobernadas():
            lista.append(Opcion(tr("Presentarte a unas elecciones"), lambda: menu_localidades(p),
                                ayuda=tr("Lo que piden en cada localidad y las firmas que llevas. Las firmas se recogen desde aquí; la candidatura se registra en el ayuntamiento.")))
        if yo.get("concejal"):
            lista.append(Opcion(tr("Eres concejal en la oposición en {loc}, con {n} de los tuyos").format(loc=p.alc_nombre_loc(yo["concejal"]["loc"]), n=yo["concejal"]["esc"]),
                                ayuda=tr("Con los votos que te faltan, una moción de censura te hace alcalde o alcaldesa. Está en Tomar un ayuntamiento sin elecciones.")))
        if AL.gobierno(p) and AL._cfg(p, "alcaldia_sin_elecciones", True):
            lista.append(Opcion(tr("Tomar un ayuntamiento sin elecciones"), lambda: menu_sombra_lista(p),
                                ayuda=tr("Un alcalde títere, chantajeado con un secreto suyo, o una moción de censura con concejales comprados o que te deben un favor.")))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("La alcaldía"), ops)
    app.abrir(mr[0])


def menu_localidades(p):
    app = p.app
    mr = [None]

    def ops():
        lista = []
        for mid in p.alc_localidades():
            r = p.alc_requisitos(mid)
            a = p.alc_alcalde(mid)
            e = p.alc_eleccion(mid)
            txt = tr("{loc}: manda {n}. Piden {pr} de prestigio, {f} firmas (llevas {t}) y {eu} euros de fianza.").format(
                loc=p.alc_nombre_loc(mid), n=a["nombre"], pr=r["prestigio"], f=r["firmas"], t=p.alc_firmas(mid), eu=r["fianza"])
            if e is not None:
                txt += " " + tr("Elecciones dentro de {d} días.").format(d=max(0, int(e) - p.dia))
            lista.append(Opcion(txt, (lambda mid=mid: menu_preparar(p, mid)), ayuda=tr("Intro: recoger las firmas y dónde registrarte.")))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("¿Dónde te presentas?"), ops)
    app.abrir(mr[0])


def menu_preparar(p, mid):
    app = p.app
    mr = [None]

    def firmas():
        if p.alc_firmas_mision(mid):
            _al_juego(p)

    def ops():
        r = p.alc_requisitos(mid)
        lista = [Opcion(lambda: tr("Firmas: {t} de {f}").format(t=p.alc_firmas(mid), f=r["firmas"]), ayuda=tr("Sin todas las firmas, el registro no admite la candidatura."))]
        lista.append(Opcion(tr("Salir a recoger firmas por la calle"), firmas,
                            ayuda=tr("Una misión corta: unas paradas en sitios con gente de la localidad. Cuanto más prestigio, más firmas en cada una.")))
        lista.append(Opcion(lambda: tr("Pagar a una gestoría por las que faltan: {e} euros").format(e=max(0, r["firmas"] - p.alc_firmas(mid)) * AL.AJ.entero("firmas_euros")),
                            _hecho(p, mr, lambda: p.alc_firmas_pagar(mid)), ayuda=tr("Al momento, pero algunas salen falsas y te las quitan.")))
        if int(p.j.banda or 0) >= AL.AJ("firmas_banda"):
            lista.append(Opcion(tr("Que tu banda recoja firmas"), _hecho(p, mr, lambda: p.alc_firmas_banda(mid)), ayuda=tr("Una vez al día. La gente firma por si acaso, y algo se comenta.")))
        lugar = p.alc_despacho(mid)
        if lugar is not None:
            lista.append(Opcion(tr("El registro está en {l}: ve allí a presentar la candidatura").format(l=lugar.nombre),
                                ayuda=tr("Con el prestigio, las firmas y la fianza, en la ventanilla del ayuntamiento.")))
        else:
            lista.append(Opcion(tr("Registrar la candidatura"), _hecho(p, mr, lambda: p.alc_registrar(mid)),
                                ayuda=tr("Esta localidad no tiene un ayuntamiento al que ir: se hace por el móvil.")))
        motivo = p.alc_motivo_registro(mid)
        if motivo:
            lista.append(Opcion(PO.huecos(motivo), ayuda=tr("Lo que falta para poder presentarte.")))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, p.alc_nombre_loc(mid), ops)
    app.abrir(mr[0])


# ====================================================================== el ayuntamiento
def menu_lugar(p, l):
    from .menus_juego import _menu_lugar
    app = p.app
    mid = l.mapa
    ops = [Opcion(l.desc or l.nombre, ayuda=tr("Cómo es este sitio. Intro lo vuelve a leer."))]
    if getattr(p, "en_servidor", False):                        # la del servidor, o por qué no la hay (menus_alcaldia_red.py)
        ops += menus_alcaldia_red.opciones_lugar(p)
    else:
        a = p.alc_alcalde(mid)
        ops.append(Opcion(PO.huecos(tr("El ayuntamiento de {loc}. Manda {n}.").format(loc=p.alc_nombre_loc(mid), n=tr("tú") if a.get("tu") and p.alc_eres_alcalde(mid) else a["nombre"])),
                          ayuda=tr("Aquí está el registro de candidaturas y el despacho de quien gobierna.")))
        if p.alc_eres_alcalde(mid):
            ops.append(Opcion(tr("Subir a tu despacho"), lambda: menu_despacho(p, mid), ayuda=tr("Los asuntos del día, el presupuesto, el pleno, las obras, las crisis y la valoración.")))
        c = p.alc_cand(mid)
        if c:
            ops.append(Opcion(tr("Tu candidatura está registrada aquí"), lambda: menu_campana(p, mid), ayuda=tr("Intro: tu campaña.")))
        elif not p.alc_gobiernas(mid):
            r = p.alc_requisitos(mid)
            ops.append(Opcion(tr("Registro: presentar tu candidatura a la alcaldía. Piden {pr} de prestigio, {f} firmas y {e} euros de fianza").format(pr=r["prestigio"], f=r["firmas"], e=r["fianza"]),
                              _hecho(p, None, lambda: p.alc_registrar(mid)),
                              ayuda=tr("Sin antecedentes graves ni causas pendientes. Las firmas se recogen desde el móvil, en La alcaldía. La fianza vuelve si sacas votos bastantes.")))
    from . import justicia
    if justicia.es_juzgado(p, l):
        from . import menus_justicia
        ops.append(Opcion(tr("Ir a los juzgados"), lambda: menus_justicia.menu_juzgado(p, l), ayuda=tr("Tu juicio, o entregarte si te buscan.")))
    else:
        from . import menus_mejoras
        if menus_mejoras.tiene_menu(p, l):
            ops.append(Opcion(tr("Ir a los juzgados"), lambda: menus_mejoras.menu_lugar(p, l), ayuda=tr("Los juzgados, por tu divorcio.")))
    # Lo que este mismo sitio ya tenía antes de la alcaldía: los servicios sociales, la notaría y la fuente de la plaza
    from . import menus_familia, menus_mente_vida
    if menus_familia.tiene_menu(p, l):
        ops.append(Opcion(tr("Ir a los servicios sociales"), lambda: menus_familia.menu_lugar(p, l), ayuda=tr("Tu adopción a medias.")))
    if menus_mente_vida.tiene_menu(p, l):
        ops.append(Opcion(tr("Ir a la notaría"), lambda: menus_mente_vida.menu_lugar(p, l), ayuda=tr("El testamento.")))
    if p.vida_realista() and p.tiene_fuente(l):
        ops.append(Opcion(tr("Beber agua de la fuente"), lambda: p.app.decir(p.beber_en_fuente(), True), ayuda=tr("Gratis. Quita la sed, con la vida realista.")))
    p.son("puerta_entrar", cat="interfaz", vol=0.6)
    return _menu_lugar(p, l, ops)


def _asuntos_txt(p, mid, movil):
    n = len(p.alc_asuntos(mid, movil))
    return tr("ningún asunto") if not n else tr("un asunto") if n == 1 else tr("{n} asuntos").format(n=n)


def menu_despacho(p, mid, movil=False):
    """El despacho (o el móvil). «movil»: siendo tú quien gobierna, por el móvil solo lo que llega al móvil."""
    app = p.app
    mr = [None]
    if not movil:
        p.decir(AL.AJ.frase("frases_despacho", loc=p.alc_nombre_loc(mid), sec=p.alc_sec(mid), asuntos=_asuntos_txt(p, mid, False)))

    def dimitir():
        def si():
            t = p.alc_dimitir(mid)
            _al_juego(p)
            _decir(p, t)
        mm = Menu(app, tr("¿Dimites? Gobernará otra persona en funciones hasta las elecciones."), [Opcion(tr("Sí, dimito"), si, ayuda=tr("Dejas el cargo ahora: gobierna otra persona en funciones hasta las próximas elecciones.")), Opcion(tr("No"), lambda: app.cerrar(mm))])
        app.abrir(mm)

    def cortar():
        t = p.alc_cortar_titere(mid)
        _al_juego(p)
        _decir(p, t)

    def ops():
        if not p.alc_gobiernas(mid):
            return [Opcion(tr("Ya no gobiernas aquí."), lambda: app.cerrar(mr[0]), ayuda=tr("Ya no tienes el cargo en esta localidad. Intro cierra este menú."))]
        l = p.alc_l(mid)
        lista = [Opcion(lambda: tr("Valoración: aprobación del {pct} por ciento").format(pct=int(round(p.alc_aprobacion(mid)))), lambda: menu_valoracion(p, mid),
                        ayuda=tr("Intro: lo que piensa cada grupo de vecinos de tu gestión."))]
        if not AL.gobierno(p):
            lista.append(Opcion(tr("El ayuntamiento lo llevan los técnicos: cobras tu sueldo y se aplica tu programa"),
                                ayuda=tr("Con la alcaldía en solo la candidatura, no hay presupuesto, obras, pleno ni crisis. Se cambia en Opciones, La alcaldía.")))
        else:
            if l.get("crisis"):
                d = AL.crisis_def(l["crisis"]["id"])
                if d:
                    lista.append(Opcion(tr("Crisis: {t}").format(t=d["texto"]), lambda: menu_crisis(p, mid), ayuda=tr("Decide antes de mañana, o pasa lo peor.")))
            lista.append(Opcion(lambda: tr("Agenda de {sec}: {a}").format(sec=p.alc_sec(mid), a=_asuntos_txt(p, mid, movil)), lambda: menu_asuntos(p, mid, movil),
                                ayuda=tr("Peticiones, quejas, informes y visitas. Si no los atiendes en su plazo, se resuelven solos.")))
            if movil:
                lugar = p.alc_despacho(mid)
                lista.append(Opcion(tr("El presupuesto, el pleno, las obras y los sobres, en tu despacho: {l}").format(l=lugar.nombre if lugar else p.alc_nombre_loc(mid)),
                                    ayuda=tr("Ve al ayuntamiento y pulsa Intro.")))
            else:
                lista.append(Opcion(lambda: tr("Presupuesto: {a} euros en las arcas").format(a=int(l.get("arcas") or 0)), lambda: menu_presupuesto(p, mid),
                                    ayuda=tr("Impuestos, licencias y multas; policía, bomberos, limpieza y autobuses. Los vecinos lo notan.")))
                lista.append(Opcion(tr("El pleno: proponer una ordenanza"), lambda: menu_pleno(p, mid), ayuda=tr("La propones tú y buscas los votos.")))
                lista.append(Opcion(lambda: tr("Obras: {n} en marcha").format(n=len(l["obras"])), lambda: menu_obras(p, mid),
                                    ayuda=tr("Contratarlas, ir a verlas y reparar las que salieron mal.")))
                lista.append(Opcion(tr("Sobres y favores"), lambda: menu_corrupcion(p, mid), ayuda=tr("Dinero fácil. Cada sobre hace avanzar una investigación.")))
            if l["programa"]:
                lista.append(Opcion(tr("Tus promesas"), lambda: menu_promesas(p, mid), ayuda=tr("Las de la campaña: cumplidas o no, se notan en la reelección.")))
        if p.alc_titere(mid):
            lista.append(Opcion(tr("Dejar de mover los hilos"), cortar, ayuda=tr("Dejas de llamar a tu títere. El hilo deja de crecer.")))
        else:
            lista.append(Opcion(tr("Dimitir"), dimitir, ayuda=tr("Dejas la alcaldía: gobierna alguien en funciones y hay elecciones anticipadas.")))
        lista.append(_volver(app, mr))
        return lista
    titulo = tr("Tu títere en {loc}").format(loc=p.alc_nombre_loc(mid)) if p.alc_titere(mid) else tr("Alcaldía de {loc}").format(loc=p.alc_nombre_loc(mid))
    mr[0] = Menu(app, titulo, ops)
    app.abrir(mr[0])


def menu_valoracion(p, mid):
    app = p.app
    l = p.alc_l(mid)
    ops = []
    for g, v in sorted(l["grupos"].items(), key=lambda x: -x[1]):
        ops.append(Opcion(tr("{g}: {v} de cien").format(g=PO.may(AL.grupo_def(g)["nombre"]), v=int(round(v))), ayuda=tr("Lo que piensa ese grupo de tu gestión.")))
    m = Menu(app, tr("Valoración en {loc}").format(loc=p.alc_nombre_loc(mid)), ops + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
    app.abrir(m)


def menu_promesas(p, mid):
    app = p.app
    ops = []
    for i in p.alc_l(mid)["programa"]:
        pr = AL.promesa_def(i)
        if pr:
            hecha = p._alc_cumplida(mid, pr)
            ops.append(Opcion(tr("{n}: {e}").format(n=PO.may(pr["nombre"]), e=tr("cumplida") if hecha else tr("pendiente")), ayuda=pr.get("lema") or None))
    m = Menu(app, tr("Tus promesas"), ops + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
    app.abrir(m)


def _efecto_txt(op):
    partes = []
    if op.get("arcas"):
        partes.append(tr("{n} euros de las arcas").format(n=int(-op["arcas"])) if op["arcas"] < 0 else tr("{n} euros para las arcas").format(n=int(op["arcas"])))
    if op.get("euros"):
        partes.append(tr("{n} euros para ti").format(n=int(op["euros"])))
    for g, v in (op.get("grupos") or {}).items():
        if v:
            partes.append((tr("gusta a {g}") if v > 0 else tr("disgusta a {g}")).format(g=AL.grupo_def(g)["nombre"]))
    if op.get("investigacion"):
        partes.append(tr("y si sale, investigación"))
    return "; ".join(partes)


def efecto_municipal_txt(p, mid, op):
    """Lo que trae una opción, con lo que de verdad sale de las arcas (los servicios abaratan: alcaldia.alc_impacto_arcas)."""
    return _efecto_txt(dict(op, arcas=p.alc_impacto_arcas(mid, op)))


def _confirmar_arcas(p, mid, coste, hacer, vigente):
    """Antes de sacar dinero de las arcas: lo que cuesta, lo que hay y lo que quedaría, y Sí o No. vigente() dice si la
    decisión y el saldo siguen como estaban al preguntar. Con la opción alcaldia_confirmar_gasto en no, se hace sin preguntar."""
    if not AL._cfg(p, "alcaldia_confirmar_gasto", True):
        return hacer()
    app = p.app
    saldo = int(p.alc_l(mid).get('arcas') or 0)
    confirmado = False
    if saldo < coste:
        texto = tr('Gasto único: {c} de las arcas. Hay {s}; quedarían {r}. Las arcas quedarían en deuda.')
    else:
        texto = tr('Gasto único: {c} de las arcas. Hay {s}; quedarían {r}.')
    texto = texto.format(c=euros(coste), s=euros(saldo), r=euros(saldo - coste))

    def si():
        nonlocal confirmado
        if confirmado:
            return
        confirmado = True
        app.cerrar(menu)
        if int(p.alc_l(mid).get('arcas') or 0) != saldo or not vigente():
            return _decir(p, tr('Cambió la decisión o el saldo. Vuelve a revisarlo. No se ha cobrado nada.'), True)
        hacer()

    menu = Menu(app, texto, [Opcion(tr('No, volver'), lambda: app.cerrar(menu)),
                             Opcion(tr('Sí, confirmar el gasto'), si,
                                    ayuda=tr('Se paga de las arcas y se hace lo que has elegido. Si mientras tanto ha cambiado el saldo o la decisión, no se cobra nada. '
                                             'Esta pregunta se quita en Opciones, La alcaldía.'))])
    app.abrir(menu)


def _menu_opciones(p, titulo, opciones, elegir, mid=None, vigente=None):
    app = p.app
    mr = [None]
    padre = app.pila[-1]

    def f(i):
        def ejecutar():
            if vigente is not None and not vigente():
                return _decir(p, tr('El asunto ya no está pendiente.'), True)
            app.cerrar(mr[0])
            t = elegir(i)
            _decir(p, t, not t)
            if app.pila and app.pila[-1] is padre and hasattr(padre, 'refrescar'):
                padre.refrescar(False)
        def g():
            coste = -p.alc_impacto_arcas(mid, opciones[i]) if mid is not None else 0
            if coste > 0:
                _confirmar_arcas(p, mid, coste, ejecutar,
                                 lambda: vigente() and -p.alc_impacto_arcas(mid, opciones[i]) == coste)
            else:
                ejecutar()
        return g
    ops = [Opcion(op['texto'], f(i), ayuda=(efecto_municipal_txt(p, mid, op) if mid is not None else _efecto_txt(op)) or None)
           for i, op in enumerate(opciones)]
    mr[0] = Menu(app, titulo, ops + [Opcion(tr("Volver"), lambda: app.cerrar(mr[0]))])
    app.abrir(mr[0])


def abrir_asunto(p, mid, asunto, desde_movil=False):
    def hallar():
        if not p.alc_gobiernas(mid) or not AL.gobierno(p) or int(asunto['plazo']) < p.dia:
            return None
        return next(((k, d) for k, a, d in p.alc_asuntos(mid, desde_movil) if a is asunto), None)

    par = hallar()
    if par is None:
        return _decir(p, tr('El asunto ya no está pendiente.'), True)
    _, d = par
    _menu_opciones(p, d['texto'], d['opciones'], lambda i: p.alc_resolver_asunto(mid, hallar()[0], i),
                   mid=mid, vigente=lambda: hallar() is not None)


def menu_asuntos(p, mid, movil=False):
    app = p.app
    mr = [None]

    def ops():
        lista = []
        for k, a, d in p.alc_asuntos(mid, movil):
            lista.append(Opcion(tr("{texto} Plazo: día {d}.").format(texto=d["texto"], d=a.get("plazo")),
                                lambda a=a: abrir_asunto(p, mid, a, desde_movil=movil),
                                ayuda=tr("Intro: lo que decides.")))
        if not lista:
            lista.append(Opcion(tr("No hay nada pendiente."), ayuda=tr("Cada día llegan asuntos nuevos.")))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("La agenda de {sec}").format(sec=p.alc_sec(mid)), ops)
    app.abrir(mr[0])


def menu_crisis(p, mid):
    l = p.alc_l(mid)
    crisis = l.get('crisis')
    def vigente():
        return (p.alc_gobiernas(mid) and AL.gobierno(p) and crisis is not None
                and l.get('crisis') is crisis and p.dia <= int(crisis['plazo']))
    d = AL.crisis_def(crisis.get('id')) if vigente() else None
    if d:
        _menu_opciones(p, d['texto'], d['opciones'], lambda i: p.alc_resolver_crisis(mid, i), mid=mid, vigente=vigente)


def menu_presupuesto(p, mid):
    app = p.app
    mr = [None]

    def cuentas():
        ing, gas = p.alc_cuentas(mid)
        return tr("Arcas: {a} euros. Cada día entran {i} y salen {g}.").format(a=int(p.alc_l(mid).get("arcas") or 0), i=ing, g=gas)

    def ops():
        lista = [Opcion(cuentas, ayuda=tr("Lo que entra: impuestos, licencias y multas. Lo que sale: el personal, los servicios y tu sueldo. Las obras se pagan al contratarlas."))]
        for pa in AL.PARTIDAS:
            def txt(pa=pa):
                return tr("{n}: {v}").format(n=pa["nombre"], v=AL.niveles_txt(p.alc_nivel_partida(mid, pa["id"])))

            def aj(dl, pa=pa):
                n = p.alc_cambiar_partida(mid, pa["id"], dl)
                if n is not None:
                    p.decir(txt(pa), True)

            def ciclo(pa=pa):
                n = p.alc_nivel_partida(mid, pa["id"])
                aj(1 if n < 2 else -4, pa)
            lista.append(Opcion(txt, ciclo, ajuste=aj, ayuda=pa.get("desc") or tr("Cámbialo con las flechas izquierda y derecha, o con Intro.")))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("Presupuesto de {loc}").format(loc=p.alc_nombre_loc(mid)), ops)
    app.abrir(mr[0])


def menu_pleno(p, mid):
    app = p.app
    mr = [None]

    def negociar():
        pesos = (AL.loc_def(p, mid) or {}).get("grupos", {})
        pleno = p.alc_pleno(mid)
        coste = AL.AJ.entero('negociar_euros')

        def oferta(g):
            pactar = _hecho(p, None, lambda: p.alc_negociar(mid, g), mr[0])
            _confirmar_arcas(p, mid, coste, pactar, lambda: pleno is not None and p.alc_pleno(mid) is pleno
                             and p.alc_gobiernas(mid) and AL.gobierno(p) and AL.AJ.entero('negociar_euros') == coste)

        mm = Menu(app, tr('¿Para quién es la partida que ofreces?'),
                  [Opcion(PO.may(AL.grupo_def(g)['nombre']), lambda g=g: oferta(g),
                          ayuda=tr('Sale de las arcas y gusta a ese grupo. Antes de pagar, se dice lo que cuesta y lo que quedaría en las arcas.')) for g in pesos]
                  + [Opcion(tr('Volver'), lambda: app.cerrar(mm))])
        app.abrir(mm)

    def ops():
        lista = []
        pl = p.alc_pleno(mid)
        if pl:
            o = AL.ordenanza_def(pl["ordenanza"])
            lista.append(Opcion(tr("Pleno dentro de {d} días: {o}. Votos que has movido: {v}.").format(d=max(0, int(pl["dia"]) - p.dia), o=o["nombre"] if o else "", v=pl.get("votos", 0)),
                                ayuda=tr("Se vota a medianoche del día del pleno. Tus concejales votan contigo; el resto, según tu aprobación y lo que guste la ordenanza.")))
            lista.append(Opcion(tr("Negociar con la oposición: {e} euros de las arcas").format(e=AL.AJ.entero("negociar_euros")), negociar,
                                ayuda=tr("Unos votos más a cambio de una partida para un grupo.")))
            if not pl.get("convencer"):
                lista.append(Opcion(tr("Reunirte con los indecisos"), _hecho(p, mr, lambda: p.alc_convencer(mid)), ayuda=tr("Una vez. Con más prestigio, más fácil.")))
            lista.append(Opcion(tr("Sobornar a un concejal: {e} euros").format(e=AL.AJ.entero("sobornar_euros")), _hecho(p, mr, lambda: p.alc_sobornar_pleno(mid, 1)),
                                ayuda=tr("Un voto más. Si alguno lo cuenta, se anula lo comprado y empieza una investigación.")))
            if AL.es_pb(p, mid) and any(f["tipo"] == "pleno" for f in p.po_favores()):
                from . import menus_poder
                lista.append(Opcion(tr("Presionar con un favor que te deben"), lambda: menus_poder.menu_favores(p), ayuda=tr("En Favores que te deben, los de votos en el pleno.")))
        else:
            for o in p.alc_ordenanzas_posibles(mid):
                lista.append(Opcion(tr("Proponer {n}: {lema}").format(n=o["nombre"], lema=o.get("lema", "")), _hecho(p, mr, lambda o=o: p.alc_proponer(mid, o["id"])),
                                    ayuda=(_efecto_txt(o) or "") + " " + tr("Dura {d} días si sale.").format(d=o.get("dias", 20))))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("El pleno de {loc}").format(loc=p.alc_nombre_loc(mid)), ops)
    app.abrir(mr[0])


def menu_obras(p, mid):
    app = p.app
    mr = [None]

    def ver(k):
        def g():
            if p.alc_ver_obra(mid, k):
                _al_juego(p)
        return g

    def contratar(o):
        def g():
            seria = p.alc_coste_obra(o, False)
            barata = p.alc_coste_obra(o, True)
            mm = Menu(app, tr("¿Con quién haces {obra}?").format(obra=o["nombre"]), [
                Opcion(tr("Con una constructora seria: {e} euros").format(e=seria), _hecho(p, None, lambda: p.alc_contratar(mid, o["id"]), mr[0]),
                       ayuda=tr("Sale bien y a su tiempo.")),
                Opcion(tr("Con la empresa barata: {e} euros").format(e=barata), _hecho(p, None, lambda: p.alc_contratar(mid, o["id"], barata=True), mr[0]),
                       ayuda=tr("Más barata, pero recortan: puede salir con fallos. Si vas a ver las obras, a lo mejor lo pillas a tiempo.")),
                Opcion(tr("Con la empresa barata, y aceptando su sobre"), _hecho(p, None, lambda: p.alc_contratar(mid, o["id"], barata=True, mordida=True), mr[0]),
                       ayuda=tr("Te dan una comisión. Avanza la investigación.")),
                Opcion(tr("Volver"), lambda: app.cerrar(mm))])
            app.abrir(mm)
        return g

    def ops():
        l = p.alc_l(mid)
        lista = []
        for k, ob in enumerate(l["obras"]):
            o = AL.obra_def(ob.get("id"))
            if o:
                lista.append(Opcion(tr("En obras: {n}, hasta el día {d}. Ir a verlas").format(n=o["nombre"], d=ob.get("fin")), ver(k),
                                    ayuda=tr("Una misión corta. Aceleran un día y sales en la foto; y si recortan, puede que lo veas.")))
        for h in l["hechas"]:
            o = AL.obra_def(h.get("id"))
            if o and h.get("defecto"):
                lista.append(Opcion(tr("Reparar {n}, que salió mal").format(n=o["nombre"]), _hecho(p, mr, lambda o=o: p.alc_reparar(mid, o["id"])),
                                    ayuda=tr("Mientras no se repare, no sirve de nada.")))
            elif o:
                lista.append(Opcion(tr("Hecha: {n}").format(n=o["nombre"]), ayuda=o.get("desc") or None))
        for o in p.alc_obras_posibles(mid):
            lista.append(Opcion(tr("{n}: {c} euros, {d} días").format(n=PO.may(o["nombre"]), c=o["coste"], d=o["dias"]), contratar(o),
                                ayuda=(o.get("desc") or "") + " " + (_efecto_txt(o) or "")))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("Obras en {loc}").format(loc=p.alc_nombre_loc(mid)), ops)
    app.abrir(mr[0])


def menu_corrupcion(p, mid):
    app = p.app
    mr = [None]

    def ops():
        l = p.alc_l(mid)
        lista = [Opcion(lambda: tr("La investigación: ") + p.alc_inv_txt(), ayuda=tr("Cada sobre la hace avanzar; si lo dejas, se enfría."))]
        for cid in l["corrupcion"]:
            c = AL.corrupcion_def(cid)
            if c:
                lista.append(Opcion(tr("En marcha: {n}. Intro lo deja").format(n=c["nombre"]), _hecho(p, mr, lambda cid=cid: p.alc_dejar(mid, cid)), ayuda=c.get("desc") or None))
        for c in p.alc_corrupcion_posible(mid):
            lista.append(Opcion(c["nombre"], _hecho(p, mr, lambda c=c: p.alc_corromper(mid, c["id"])), ayuda=c.get("desc") or None))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("Sobres y favores"), ops)
    app.abrir(mr[0])


def menu_periodista(p):
    app = p.app
    mr = [None]
    ops = [Opcion(tr("Pagarle para que lo guarde: {e} euros").format(e=AL.AJ.entero("periodista_soborno")), _hecho(p, None, lambda: p.alc_periodista("pagar")),
                  ayuda=tr("La investigación baja. Si graba la conversación, sale peor.")),
           Opcion(tr("Negarlo todo"), _hecho(p, None, lambda: p.alc_periodista("negar")), ayuda=tr("Baja tu aprobación; la investigación sigue.")),
           Opcion(tr("Dejar los sobres"), _hecho(p, None, lambda: p.alc_periodista("limpiar")), ayuda=tr("Se acaba lo que tenías en marcha y la investigación se enfría.")),
           Opcion(tr("Volver"), lambda: app.cerrar(mr[0]))]
    mr[0] = Menu(app, tr("Un periodista de El Faro"), ops)
    for o in ops[:3]:
        f = o.accion

        def g(f=f):
            app.cerrar(mr[0])
            f()
        o.accion = g
    app.abrir(mr[0])


# ====================================================================== la campaña
def menu_campana(p, mid):
    app = p.app
    mr = [None]

    def ops():
        c = p.alc_cand(mid)
        if not c:
            return [Opcion(tr("Ya no hay candidatura."), lambda: app.cerrar(mr[0]), ayuda=tr("Tu candidatura ya no sigue en pie. Intro cierra este menú."))]
        lista = [Opcion(lambda: p.alc_encuesta_txt(mid) or tr("La campaña empieza unos días antes de las elecciones."), ayuda=tr("La encuesta de El Faro."))]
        if not c.get("reeleccion"):
            lista.append(Opcion(lambda: tr("Tu programa: {n} promesas").format(n=len(p.alc_cand(mid)["programa"])), lambda: menu_programa(p, mid),
                                ayuda=tr("Hasta {n} promesas. Cada una gusta a unos grupos y disgusta a otros.").format(n=AL.AJ.entero("programa_max"))))
        if c.get("pregunta"):
            q = AL.pregunta_def(c["pregunta"])
            if q:
                lista.append(Opcion(tr("La periodista espera respuesta: {q}").format(q=q["texto"]), lambda: _preguntas(p, mid, [q], 1.0, lambda f: _fin_pregunta(p, mid)),
                                    ayuda=tr("Si no contestas antes de medianoche, pierdes apoyo.")))
        if p.alc_en_campana(mid):
            lista.append(Opcion(tr("Dar un mitin"), lambda: menu_mitin(p, mid), ayuda=tr("Una vez al día. Vas al sitio y eliges de qué hablas; cada sitio tiene su público.")))
            lista.append(Opcion(tr("Puerta a puerta"), _hecho(p, mr, lambda: p.alc_puerta(mid)), ayuda=tr("Tres horas de timbres. Una vez al día.")))
            if not c.get("radio"):
                lista.append(Opcion(tr("Entrevista en la radio"), lambda: _radio(p, mid), ayuda=tr("Tres preguntas. Una vez por campaña.")))
            if not c.get("debate"):
                lista.append(Opcion(tr("Debate en la radio con tus rivales"), lambda: _debate(p, mid), ayuda=tr("Tres preguntas. Si lo ganas, tus rivales bajan.")))
            lista.append(Opcion(tr("Campaña sucia"), lambda: menu_sucia(p, mid), ayuda=tr("Comprar votos, trapos sucios de un rival o tu banda. Si sale, se anula tu candidatura.")))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("Tu campaña en {loc}").format(loc=p.alc_nombre_loc(mid)), ops)
    app.abrir(mr[0])


def menu_programa(p, mid):
    app = p.app
    mr = [None]

    def ops():
        c = p.alc_cand(mid)
        lista = []
        for pr in AL.PROMESAS:
            dentro = c and pr["id"] in c["programa"]
            lista.append(Opcion(tr("{n}: {s}").format(n=PO.may(pr["nombre"]), s=tr("en tu programa") if dentro else tr("no")), _hecho(p, mr, lambda pr=pr: p.alc_promesa(mid, pr["id"])),
                                ayuda=(pr.get("lema") or "") + ". " + _efecto_txt(pr)))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("Tu programa"), ops)
    app.abrir(mr[0])


def menu_mitin(p, mid):
    app = p.app
    mr = [None]

    def ir(e, l):
        def g():
            if p.alc_mitin(mid, e["id"], l.id):
                _al_juego(p)
        return g
    ops = [Opcion(tr("{e}: {l}").format(e=PO.may(e["nombre"]), l=l.nombre), ir(e, l),
                  ayuda=tr("Su público: {g}.").format(g=", ".join(AL.grupo_def(g)["nombre"] for g in e["grupos"]))) for e, l in p.alc_escenarios(mid)]
    mr[0] = Menu(app, tr("¿Dónde das el mitin?"), ops + [_volver(app, mr)])
    app.abrir(mr[0])


def menu_discurso(p, mid, eid, lid):
    """Al llegar al mitin: de qué hablas."""
    app = p.app
    mr = [None]
    c = p.alc_cand(mid)
    temas = [AL.promesa_def(i) for i in (c or {}).get("programa", [])] or list(AL.PROMESAS)

    def hablar(pr):
        def g():
            app.cerrar(mr[0])
            _decir(p, p.alc_discurso(mid, eid, lid, pr["id"]))
        return g
    mr[0] = Menu(app, tr("¿De qué hablas en el mitin?"), [Opcion(PO.may(pr["nombre"]), hablar(pr), ayuda=_efecto_txt(pr) or None) for pr in temas if pr])
    app.abrir(mr[0])


def _preguntas(p, mid, lista, factor, fin):
    """Las preguntas, una detrás de otra; al acabar, fin(fuerza total)."""
    app = p.app
    estado = {"k": 0, "fuerza": 0.0}

    def abrir():
        if estado["k"] >= len(lista):
            fin(estado["fuerza"])
            return
        q = lista[estado["k"]]
        mr = [None]

        def resp(i):
            def g():
                app.cerrar(mr[0])
                estado["fuerza"] += p.alc_responder(mid, q["id"], i, factor)
                estado["k"] += 1
                abrir()
            return g
        mr[0] = Menu(app, q["texto"], [Opcion(r["texto"], resp(i), ayuda=_efecto_txt(r) or None) for i, r in enumerate(q["respuestas"])], escapable=False)
        app.abrir(mr[0])
    abrir()


def _radio(p, mid):
    t = p.alc_motivo_accion(mid, "radio")
    if t:
        return _decir(p, t, True)
    p.son("boletin_radio", cat="interfaz")
    p.decir(AL.AJ.frase("frases_radio"), True)
    p.alc_radio_hecha(mid)
    _preguntas(p, mid, p.alc_preguntas("radio", 3), AL.AJ("radio_factor"), lambda f: _decir(p, tr("Se acaba la entrevista. ") + p.alc_encuesta_txt(mid)))


def _debate(p, mid):
    t = p.alc_motivo_accion(mid, "debate")
    if t:
        return _decir(p, t, True)
    p.son("boletin_radio", cat="interfaz")
    rivales = ", ".join(p.alc_nombre_cand(mid, c) for c in p.alc_rivales(mid))
    p.decir(AL.AJ.frase("frases_debate", rivales=rivales), True)
    _preguntas(p, mid, p.alc_preguntas("debate", 3), AL.AJ("debate_factor"), lambda f: _decir(p, p.alc_debate_fin(mid, f)))


def _fin_pregunta(p, mid):
    c = p.alc_cand(mid)
    if c:
        c["pregunta"] = None
    _decir(p, tr("Tu respuesta sale mañana en El Faro."))


def menu_sucia(p, mid):
    app = p.app
    mr = [None]

    def ops():
        lista = [Opcion(tr("Comprar votos: {e} euros").format(e=AL.AJ.entero("comprar_euros")), _hecho(p, mr, lambda: p.alc_comprar(mid)),
                        ayuda=tr("Sube tu apoyo. Si te pillan, se anula tu candidatura y la policía te busca."))]
        for c in p.alc_rivales(mid):
            lista.append(Opcion(tr("Trapos sucios de {n}: {e} euros").format(n=p.alc_nombre_cand(mid, c), e=AL.AJ.entero("trapos_euros")),
                                _hecho(p, mr, lambda c=c: p.alc_trapos(mid, c)), ayuda=tr("Un informante busca algo contra esa persona. No siempre lo encuentra.")))
        if AL.es_pb(p, mid):
            lista.append(Opcion(tr("Los secretos de tus rivales, en Lo que sé de la gente y en Política municipal"),
                                ayuda=tr("En Puerto Bravo tus rivales son los de siempre: sus secretos se descubren y se destapan desde allí.")))
        if int(p.j.banda or 0) >= AL.AJ("banda_min"):
            lista.append(Opcion(tr("Que tu banda convenza a un barrio"), _hecho(p, mr, lambda: p.alc_banda_barrio(mid)),
                                ayuda=tr("Una vez al día. Funciona, pero la doble vida sube y si alguien lo cuenta, se acabó.")))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, tr("Campaña sucia"), ops)
    app.abrir(mr[0])


# ====================================================================== sin elecciones
def menu_sombra_lista(p):
    app = p.app
    mr = [None]
    ops = [Opcion(tr("{loc}: manda {n}").format(loc=p.alc_nombre_loc(mid), n=p.alc_alcalde(mid)["nombre"]), (lambda mid=mid: menu_sombra(p, mid)),
                  ayuda=tr("Intro: un títere o una moción de censura.")) for mid in p.alc_localidades() if not p.alc_gobiernas(mid)]
    mr[0] = Menu(app, tr("¿Qué ayuntamiento?"), ops + [_volver(app, mr)])
    app.abrir(mr[0])


def menu_sombra(p, mid):
    app = p.app
    mr = [None]

    def ops():
        lista = []
        motivo = p.alc_motivo_sombra(mid)
        if motivo:
            return [Opcion(PO.huecos(motivo), ayuda=tr("Por eso no puedes hacerlo ahora.")), _volver(app, mr)]
        a = p.alc_alcalde(mid)
        s = p.alc_secreto_alcalde(mid)
        if s:
            lista.append(Opcion(tr("Hacer de {n} tu títere: sabes que {s}").format(n=a["nombre"], s=s[0]), _hecho(p, mr, lambda: p.alc_titere_chantaje(mid)),
                                ayuda=tr("Según su carácter, puede denunciarte. Si cede, gobiernas desde el móvil.")))
        elif AL.es_pb(p, mid):
            lista.append(Opcion(tr("No sabes nada de {n}: sus secretos se descubren en Lo que sé de la gente").format(n=a["nombre"]),
                                ayuda=tr("Siguiéndole, grabándole o pagando a un informante.")))
        else:
            lista.append(Opcion(tr("Pagar a un informante por un secreto de {n}: {e} euros").format(n=a["nombre"], e=AL.AJ.entero("titere_informante")),
                                _hecho(p, mr, lambda: p.alc_informante(mid)), ayuda=tr("No siempre sabe algo.")))
        lista.append(Opcion(lambda: tr("Moción de censura: tienes {v} de los {m} votos que hacen falta").format(v=p.alc_mocion_votos(mid), m=p.alc_mayoria(mid)),
                            ayuda=tr("Cuentan tus concejales, si los tienes, y los que compras o te deben un favor.")))
        lista.append(Opcion(tr("Comprar la firma de un concejal: {e} euros").format(e=AL.AJ.entero("mocion_soborno")), _hecho(p, mr, lambda: p.alc_mocion_comprar(mid)),
                            ayuda=tr("Si alguno lo cuenta, pierdes los comprados y empieza una investigación.")))
        if AL.es_pb(p, mid) and any(f["tipo"] == "pleno" for f in p.po_favores()):
            lista.append(Opcion(tr("Gastar un favor de votos en el pleno"), _hecho(p, mr, lambda: p.alc_mocion_favor(mid)), ayuda=tr("Unos cuantos concejales firman la moción.")))
        if p.alc_mocion_votos(mid) >= p.alc_mayoria(mid):
            lista.append(Opcion(tr("Presentar la moción con un títere"), _hecho(p, mr, lambda: p.alc_mocion(mid, titere=True)),
                                ayuda=tr("Gobierna quien tú digas, y tú desde el móvil.")))
            yo = p.alc_yo()
            if (yo.get("concejal") or {}).get("loc") == mid and not yo.get("cargo"):
                lista.append(Opcion(tr("Presentar la moción y gobernar tú"), _hecho(p, mr, lambda: p.alc_mocion(mid)), ayuda=tr("Eres concejal: la alcaldía es para ti.")))
        lista.append(_volver(app, mr))
        return lista
    mr[0] = Menu(app, p.alc_nombre_loc(mid), ops)
    app.abrir(mr[0])
