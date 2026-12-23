"""Los menús de los estilos de juego (estilos.py): elegir, consultar y cambiar el estilo de cada camino, con lo que te da y
lo que te cuesta en la ayuda de F1, y decidir lo que te pide tu estilo.

- Tu banda: en el móvil, Territorios, Tu banda, «Tu estilo de banda» (menus_banda.py).
- La vida honrada: en el móvil, «Tu estilo: qué te da y qué te cuesta», y en los menús Vida honrada y Vida cívica.
- La policía: en la comisaría, siendo agente, «Tu especialidad en la policía» (agente.py), con lo propio de cada una:
  revisar informes y audios, o repartir los agentes por barrios.

Las funciones reciben el subsistema (p.sis.estilos)."""
from . import estilos as E
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion


def _pct(v):
    return int(round(abs(v - 1.0) * 100))


def efectos_txt(s, e):
    """Los efectos de un estilo, en palabras, con la intensidad de Opciones."""
    k = s.k()
    partes = []
    for clave, v, ventaja, _ in E.efectos_de(e):
        que = E.que_es(clave)
        if E.tipo_clave(clave) == "+":
            n = v * k
            if n:
                partes.append(tr("{que}: {n} más").format(que=que, n=int(round(n))) if n > 0 else tr("{que}: {n} menos").format(que=que, n=int(round(-n))))
            continue
        f = 1.0 + (v - 1.0) * k
        if abs(f - 1.0) < 0.005:
            continue
        partes.append(tr("{que}: un {n} por ciento más").format(que=que, n=_pct(f)) if f > 1 else tr("{que}: un {n} por ciento menos").format(que=que, n=_pct(f)))
    return "; ".join(partes)


def ayuda_estilo(s, e):
    """Lo que dice F1 de un estilo: qué es, qué te da, qué te cuesta, su consecuencia, sus efectos y sus cruces."""
    partes = [str(e.get("desc") or "")]
    if e.get("ventajas"):
        partes.append(tr("Te da: {t}").format(t=e["ventajas"]))
    if e.get("costes"):
        partes.append(tr("Te cuesta: {t}").format(t=e["costes"]))
    if e.get("consecuencia"):
        partes.append(tr("Cuidado: {t}").format(t=e["consecuencia"]))
    ef = efectos_txt(s, e)
    if ef:
        partes.append(tr("En números: {t}.").format(t=ef))
    if e.get("cruces"):
        partes.append(tr("Con otros caminos: {t}").format(t=e["cruces"]))
    if e["camino"] == "policia" and int(E._num(e.get("rango_min"), E.AJ("policia_rango"))) > 0:
        partes.append(tr("Hace falta el rango de {rango}.").format(rango=s.rango_txt(int(E._num(e.get("rango_min"), E.AJ("policia_rango"))))))
    return E._may(" ".join(x.strip() for x in partes if x and x.strip()))


def estado_txt(s, camino):
    e = s.elegido(camino)
    if e is None:
        return tr("Sin estilo: todo como siempre.")
    t = tr("{nombre}.").format(nombre=s.nombre_de(e))
    if s.actual(camino) is None:
        t += " " + tr("Ahora no cuenta.")
    elif s.suspendido(camino):
        t += " " + tr("Sus ventajas están perdidas por ahora.")
    return t


def _titulo(camino):
    return {"banda": tr("Tu estilo de banda"), "honrada": tr("Tu estilo de vida honrada"), "policia": tr("Tu especialidad en la policía")}[camino]


def opciones_camino(s, camino, Opcion_=Opcion):
    """La opción que abre el menú del estilo de un camino (Tu banda, Vida honrada, Vida cívica, la comisaría)."""
    if not s.activo() or (camino == "banda" and not s.vigente("banda")):
        return []
    return [Opcion_(lambda: tr("{titulo}: {estado}").format(titulo=_titulo(camino), estado=estado_txt(s, camino)), lambda: menu_camino(s, camino),
                    ayuda=tr("Elegir, consultar o cambiar el estilo. Cada uno trae sus ventajas, sus costes y una consecuencia propia, y cambia cómo te tratan la ciudad "
                             "y tu gente. Dentro, F1 sobre cada estilo dice con detalle qué te da y qué te cuesta."))]


def menu_camino(s, camino):
    p, app = s.p, s.p.app

    def elegir(ident):
        def f():
            t = s.elegir(camino, ident)
            if t:
                app.decir(t, True)
            m.refrescar(False)
        return f

    def ops():
        out = []
        actual = s.elegido(camino)
        if actual is not None:
            out.append(Opcion(tr("Tu estilo: {nombre}. Qué te da y qué te cuesta").format(nombre=s.nombre_de(actual)),
                              lambda: app.decir(ayuda_estilo(s, actual), True), ayuda=ayuda_estilo(s, actual)))
        else:
            out.append(Opcion(tr("Ahora no tienes estilo: todo como siempre"), ayuda=tr("Elige uno de la lista. F1 sobre cada uno dice qué te da y qué te cuesta.")))
        motivo = s.motivo(camino)
        for e in s.de_camino(camino):
            if actual is not None and e["id"] == actual["id"]:
                continue
            verbo = tr("Cambiar a") if actual is not None else tr("Elegir")
            texto = tr("{verbo}: {nombre}").format(verbo=verbo, nombre=s.nombre_de(e))
            falta = s.motivo(camino, e)
            if falta:
                texto += ". " + falta
            elif camino == "banda" and actual is not None:
                texto += ". " + tr("Cuesta {euros} y los tuyos lo notan").format(euros=euros(E.AJ.entero("banda_cambio_euros")))
            out.append(Opcion(texto, elegir(e["id"]), ayuda=ayuda_estilo(s, e)))
        if actual is not None:
            out.append(Opcion(tr("Dejar el estilo") + ((". " + motivo) if motivo else ""), elegir(""),
                              ayuda=tr("Vuelves a hacer las cosas como siempre: sin sus ventajas ni sus costes. Cuenta como un cambio.")))
        out += _propias(s, camino, lambda: m.refrescar(False))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve al menú de antes.")))
        return out
    m = Menu(app, _titulo(camino), ops)
    app.abrir(m)
    return m


def _propias(s, camino, refrescar):
    """Lo que trae cada estilo en su menú: la red del contrabando, y en la policía, lo de la especialidad."""
    p, app = s.p, s.p.app
    out = []
    if camino == "banda" and s.es("banda", "contrabando"):
        hasta = tr(". Pagada hasta el día {dia}").format(dia=s.st.red) if s.red_pagada() else ""
        out.append(Opcion(tr("Pagar la red: sobornos, rutas alternas y gente de confianza, {euros}").format(euros=euros(E.AJ.entero("red_precio"))) + hasta,
                          lambda: (app.decir(s.pagar_red(), True), refrescar()),
                          ayuda=tr("Durante {dias} días salen menos retenes con la mercancía escondida y es más difícil que un contacto de las rutas se vaya de la lengua. "
                                   "Sale de la caja de la banda, del bolsillo y del banco.").format(dias=E.AJ.entero("red_dias"))))
    if camino == "banda" and s.es("banda", "golpe"):
        out.append(Opcion(tr("El escondite: {euros} cada noche").format(euros=euros(E.AJ.entero("escondite_dia"))) + (tr(". Pagado") if int(s.st.escondite) >= p.dia else ""),
                          ayuda=tr("Se paga solo cada medianoche, de la caja, el bolsillo y el banco. Pagado, tras un golpe bien hecho os escondéis y la búsqueda baja un nivel; "
                                   "si no llega, los tuyos pierden la paciencia.")))
    if camino == "policia":
        out += opciones_especialidad(s)
    return out


def opciones_especialidad(s):
    """Lo propio de la especialidad de policía: revisar informes y audios, o repartir los agentes por barrios."""
    p, app = s.p, s.p.app
    out = []
    if s.es("policia", "investigacion"):
        out.append(Opcion(tr("Revisar informes y audios: unas {h} horas").format(h=E.AJ.entero("revisar_horas")) + (tr(". Hoy ya lo has hecho") if int(s.st.revisado) == p.dia else ""),
                          lambda: app.decir(s.revisar(), True),
                          ayuda=tr("Una vez al día. Entre informes y grabaciones a veces aparece algo contra un corrupto (para tu contacto de la redacción) o cómo se mueve una "
                                   "banda. Cuenta para ascender. Si tocas a alguien con poder, te ponen trabas desde dentro.")))
    if s.es("policia", "jefe"):
        out.append(Opcion(lambda: tr("Repartir los agentes por barrios: {n} de {max} reforzados").format(n=len(s.st.refuerzos), max=E.AJ.entero("jefe_refuerzos")),
                          lambda: menu_zonas(s),
                          ayuda=tr("En un barrio reforzado pasan más patrullas, se roban menos coches y baja la delincuencia; en los demás sube, y más donde manda una banda. "
                                   "Reforzar un barrio de una banda la aprieta. Si la delincuencia media pasa de la raya, los superiores presionan, y si sigue, te quitan el mando; "
                                   "reforzar calles tranquilas mientras otras arden desmotiva a la plantilla.")))
    if s.es("policia", "proximidad") and s.st.barrio:
        out.append(Opcion(tr("Tu barrio: {barrio}").format(barrio=s.st.barrio.get("nombre", "")) + ("" if s.st.fuente else tr(". Los vecinos ya no te cuentan nada")),
                          ayuda=tr("El barrio donde elegiste ser policía comunitario. Pasa por él cada pocos días: si lo descuidas, los vecinos dejan de contarte cosas y pierdes "
                                   "las ventajas hasta que vuelvas.")))
    return out


def menu_zonas(s):
    p, app = s.p, s.p.app

    def ops():
        out = []
        for b in p.mundo.barrios if p.mundo.tipo not in ("mar", "recinto") else []:
            bid = b.get("id")
            if not bid:
                continue
            r = s.st.delincuencia.get(str(bid)) or {}
            d = int(E._num(r.get("d"), E.AJ("jefe_inicial")))
            puesto = s.reforzado(p.mundo.id, bid)
            texto = tr("{barrio}: delincuencia {d} de 100, {estado}").format(barrio=b.get("nombre", bid), d=d,
                                                                               estado=tr("reforzado") if puesto else tr("sin refuerzo"))
            out.append(Opcion(texto, (lambda bid=bid: (app.decir(s.poner_refuerzo(bid), True), m.refrescar(False))),
                              ayuda=tr("Intro pone o quita los refuerzos en este barrio.")))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve al menú de antes.")))
        return out
    m = Menu(app, tr("Los agentes por barrios"), ops)
    app.abrir(m)


def opciones_comisaria(s, Opcion_=Opcion):
    """En la comisaría, siendo agente: tu especialidad y lo suyo."""
    if not s.activo() or not s.vigente("policia"):
        return []
    return opciones_camino(s, "policia", Opcion_) + opciones_especialidad(s)


# ====================================================================== el móvil
def opciones_movil(s, Opcion_=Opcion):
    if not s.activo():
        return []
    n = len(s.st.pendientes)
    return [Opcion_(tr("Tu estilo: qué te da y qué te cuesta") + (tr(". {n} por decidir").format(n=n) if n else ""), lambda: menu_movil(s),
                    ayuda=tr("Tu estilo en cada camino: tu banda, la vida honrada y la policía. Aquí se elige el de la vida honrada; el de la banda, en Territorios, "
                             "Tu banda; el de la policía, en la comisaría. Y lo que te pide decidir tu estilo."))]


def menu_movil(s):
    p, app = s.p, s.p.app

    def ops():
        out = []
        for x in list(s.st.pendientes):
            out.append(Opcion(_pendiente_txt(s, x), (lambda x=x: decidir(s, x)), ayuda=tr("Intro para decidir.")))
        out.append(Opcion(lambda: tr("La vida honrada: {estado}").format(estado=estado_txt(s, "honrada")), lambda: menu_camino(s, "honrada"),
                          ayuda=tr("Intro para elegir, consultar o cambiar tu estilo de vida honrada.")))
        for camino, donde in (("banda", tr("Se elige en Territorios, Tu banda.")), ("policia", tr("Se elige en la comisaría, siendo agente."))):
            e = s.elegido(camino)
            out.append(Opcion(tr("{titulo}: {estado}").format(titulo=_titulo(camino), estado=estado_txt(s, camino)),
                              (lambda e=e: app.decir(ayuda_estilo(s, e) if e else tr("Sin estilo."), True)),
                              ayuda=(ayuda_estilo(s, e) + " " if e else "") + donde))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve al menú de antes.")))
        return out
    m = Menu(app, tr("Tu estilo"), ops)
    app.abrir(m)


def _pendiente_txt(s, x):
    tipo = x.get("tipo")
    if tipo == "amano":
        return tr("Por decidir: amañar el concurso {concurso} por {euros}").format(concurso=x.get("concurso", ""), euros=euros(int(x.get("euros", 0))))
    if tipo == "prensa":
        return tr("Por decidir: el dinero de {nombre}, {euros}").format(nombre=x.get("nombre", ""), euros=euros(int(x.get("euros", 0))))
    if tipo == "peticion":
        return tr("Por decidir: a quién ayudas hoy").format()
    return tr("Por decidir: un sobre antes del juicio")


def decidir(s, x, intro=None, al_resolver=None):
    """Lo que te pide decidir tu estilo, con sus dos salidas."""
    p, app = s.p, s.p.app
    tipo = x.get("tipo")

    def hacer(si):
        def f():
            app.cerrar(m)
            t = s.resolver(x, si)
            if t:
                app.decir(E._may(t), True)
            if al_resolver:
                al_resolver()
        return f
    if tipo == "peticion":
        ops = [Opcion(tr("Ayudar a {quien}").format(quien=x.get("a", "")), hacer("si"), ayuda=tr("Unas horas. A la otra persona no llegas.")),
               Opcion(tr("Ayudar a {quien}").format(quien=x.get("b", "")), hacer("no"), ayuda=tr("Unas horas. A la otra persona no llegas."))]
        titulo = tr("¿A quién ayudas hoy?")
    elif tipo == "amano":
        ops = [Opcion(tr("Pagar {euros}").format(euros=euros(int(x.get("euros", 0)))), hacer("si"),
                      ayuda=tr("Tu oferta tendrá padrino en este concurso. Pero lo pagado por debajo de la mesa puede salir a la luz durante un mes: tu nombre de "
                               "empresario quedaría por los suelos y en tus antecedentes.")),
               Opcion(tr("Colgar"), hacer("no"), ayuda=tr("Ganas lo que ganes limpiamente, y algo de aprecio."))]
        titulo = tr("Un concurso con padrino")
    elif tipo == "prensa":
        ops = [Opcion(tr("Aceptar el dinero y olvidar el expediente"), hacer("si"),
                      ayuda=tr("Cobras, y lo que llevabas contra esa persona vuelve a cero. Si sale a la luz en el próximo mes, nadie volverá a fiarse de lo que destapas.")),
               Opcion(tr("Decir que no"), hacer("no"), ayuda=tr("El expediente sigue, y la redacción sabe que no te vendes."))]
        titulo = tr("Te quieren comprar")
    else:
        ops = [Opcion(tr("Guardarte el sobre y perder el caso"), hacer("si"),
                      ayuda=tr("Cobras, y la vista acaba ya, perdida a propósito. Si sale a la luz en el próximo mes, te inhabilitan para la sala y queda en tus antecedentes.")),
               Opcion(tr("Devolver el sobre y entrar en la sala"), hacer("no"), ayuda=tr("La vista sigue como siempre, y algo de aprecio por no venderte."))]
        titulo = tr("Un sobre antes del juicio")
    m = Menu(app, titulo, ops, escapable=tipo != "juicio", intro=E._may(intro) if intro else None)
    app.abrir(m)
    return m
