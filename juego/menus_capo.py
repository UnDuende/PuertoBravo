"""Menús de la vida del capo (capo.py): el cajero, blanquear en el casino y el gestor discreto."""
from .i18n import tr
from .menus import Menu, Opcion, pedir_numero
from .capo import AJ, tope_dia


def _sacar(p, n):
    j = p.j
    n = j.banco if n is None else min(n, j.banco)
    if n <= 0:
        p.app.son("error")
        p.app.decir(tr("No tienes dinero en el banco."), True)
        return
    j.banco -= n
    j.dinero += n
    p.son("caja", cat="interfaz")
    p.app.decir(tr('El cajero te da {n} euros. Llevas {dinero} y en el banco quedan {banco}.').format(n=(n), dinero=(j.dinero), banco=(j.banco)), True)


def queda_cajero(p):
    """Lo que todavía se puede ingresar hoy en los cajeros, o None si no hay tope (Opciones, Tope diario de ingresos)."""
    j = p.j
    tope = tope_dia(p, "cajero_ingreso_max")
    if tope is None:
        return None
    hecho = j.cajero_ingresos if isinstance(getattr(j, "cajero_ingresos", None), list) and len(j.cajero_ingresos) == 2 else [0, 0]
    return max(0, tope - (int(hecho[1]) if int(hecho[0]) == p.dia else 0))


def _tope_txt(p):
    """Cuánto admite el cajero al día, para las ayudas."""
    tope = tope_dia(p, "cajero_ingreso_max")
    return tr("El cajero admite lo que lleves, sin tope diario.") if tope is None else tr("El cajero admite hasta {tope} euros al día; para más, el banco.").format(tope=tope)


def _ingresar(p, n):
    """Meter efectivo en el banco por el cajero: poco al día, y con dinero negro, con las mismas preguntas que en el banco."""
    j = p.j
    queda = queda_cajero(p)
    if queda is not None and queda <= 0:
        p.app.son("error")
        p.app.decir(tr("El cajero ya no admite más ingresos hoy. Para ingresar más, ve a un banco."), True)
        return
    cant = min(j.dinero if n is None else n, j.dinero, j.dinero if queda is None else queda)
    if cant <= 0:
        p.app.son("error")
        p.app.decir(tr("No llevas dinero encima."), True)
        return
    ok = p.ingreso_admitido(cant)                                # con dinero negro, solo hasta un tope al día (capo.py)
    aviso = " " + p.sospecha_bancaria(ok) if ok < cant else ""
    if ok <= 0:
        p.app.son("error")
        p.app.decir(aviso.strip(), True)
        return
    j.dinero -= ok
    j.banco += ok
    p.apuntar_ingreso(ok)
    hecho = j.cajero_ingresos if isinstance(getattr(j, "cajero_ingresos", None), list) and int(j.cajero_ingresos[0]) == p.dia else [p.dia, 0]
    j.cajero_ingresos = [p.dia, int(hecho[1]) + ok]
    p.son("caja", cat="interfaz")
    queda = queda_cajero(p)
    if queda is None:
        p.app.decir(tr('Ingresas {n} euros.{aviso} En el banco tienes {banco} y llevas {dinero}.').format(n=ok, aviso=aviso, banco=j.banco, dinero=j.dinero), True)
        return
    p.app.decir(tr('Ingresas {n} euros.{aviso} En el banco tienes {banco} y llevas {dinero}. Hoy el cajero te admite {queda} más.').format(
        n=(ok), aviso=(aviso), banco=(j.banco), dinero=(j.dinero), queda=(queda)), True)


def menu_cajero(p):
    app = p.app

    def ops():
        tope = tope_dia(p, "cajero_ingreso_max")
        lista = [Opcion(tr('Sacar {n} euros').format(n=(n)), (lambda n=n: _sacar(p, n)),
                        ayuda=tr("Pasan del banco a lo que llevas encima, sin comisión. Si en el banco tienes menos, sacas lo que haya.")) for n in (20, 50, 100, 200, 500)]
        if tope != 0:
            lista += [Opcion(tr('Ingresar {n} euros').format(n=(n)), (lambda n=n: (_ingresar(p, n), m.refrescar(False))),
                             ayuda=tr('Pasan de lo que llevas encima al banco. Si llevas menos, ingresas lo que lleves.') + " " + _tope_txt(p))
                      for n in (20, 50, 100, 200, 500) if tope is None or n <= tope]
        lista.append(Opcion(tr("Sacar otra cantidad"), lambda: pedir_numero(app, tr("¿Cuánto sacas? Escribe los euros y pulsa Intro"), lambda n: (_sacar(p, n), m.refrescar(False))),
                            ayuda=tr("Escribes tú la cantidad. Si en el banco tienes menos, sacas lo que haya.")))
        if tope != 0:
            lista.append(Opcion(tr("Ingresar otra cantidad"), lambda: pedir_numero(app, tr("¿Cuánto ingresas? Escribe los euros y pulsa Intro"),
                                                                                    lambda n: (_ingresar(p, n), m.refrescar(False))),
                                ayuda=tr("Escribes tú la cantidad.") + " " + _tope_txt(p)))
        return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    tope = tope_dia(p, "cajero_ingreso_max")
    intro = (tr("En el cajero solo se saca dinero. Para ingresar, ve a un banco") if tope == 0
             else tr("Se saca dinero y se ingresa lo que lleves, sin tope diario") if tope is None
             else tr('Se saca dinero y se ingresa poco: hasta {tope} euros al día. Para ingresar más, ve a un banco').format(tope=tope))
    m = Menu(app, lambda: tr('Cajero automático. En el banco tienes {banco} euros y llevas {dinero}').format(banco=(p.j.banco), dinero=(p.j.dinero)), ops, intro=intro)
    app.abrir(m)


def menu_fichas(p):
    app = p.app

    def blanquear(cant):
        def f():
            n, texto = p.blanquear_casino(cant)
            if not n:
                app.son("error")
            else:
                p.son("dinero", cat="interfaz")
            app.decir(texto, True)
            m.refrescar(False)
        return f
    m = Menu(app, lambda: tr('Blanquear en fichas. Dinero sin justificar: {int} euros. Llevas {dinero}').format(int=(int(p.negro())), dinero=(p.j.dinero)),
             lambda: [Opcion(tr('Blanquear {n} euros').format(n=(n)), blanquear(n),
                             ayuda=tr('Usas ese efectivo, pierdes un {entero} por ciento y pasan dos horas. Si llevas menos, tienes menos sin justificar o llegas al tope del día, se blanquea solo lo que se pueda.').format(entero=(AJ.entero('casino_comision')))) for n in (500, 1000, 2500, 5000)] + [Opcion(tr("Volver"), lambda: app.cerrar(m))],
             intro=tr('Compras fichas con efectivo, juegas poco y cobras como premio. Se pierde un {entero} por ciento por el camino, y aquí no se blanquean más de {entero2} euros al día').format(entero=(AJ.entero('casino_comision')), entero2=(AJ.entero('casino_maximo'))))
    app.abrir(m)


def menu_gestor(p):
    app = p.app

    def dar(cant):
        def f():
            texto = p.blanquear_gestor(cant)
            app.decir(texto, True)
            m.refrescar(False)
        return f
    pend = sum(int(g["euros"]) for g in (getattr(p.j, "gestor_pend", None) or []))
    m = Menu(app, lambda: tr('El gestor. Dinero sin justificar: {int} euros. Llevas {dinero}').format(int=(int(p.negro())), dinero=(p.j.dinero)) + (tr('. Tiene tuyos {pend} euros en camino').format(pend=(pend)) if pend else ""),
             lambda: [Opcion(tr('Darle {n} euros en efectivo').format(n=(n)), dar(n),
                             ayuda=tr('Se lo lleva ahora y, a los {dias} días, te ingresa en el banco lo que quede tras su {comision} por ciento. Alguna vez desaparece con el dinero.').format(dias=(AJ.entero('gestor_dias')), comision=(AJ.entero('gestor_comision')))) for n in (AJ.entero("gestor_minimo"), AJ.entero("gestor_minimo") * 2, AJ.entero("gestor_minimo") * 5)]
             + [Opcion(tr("Volver"), lambda: app.cerrar(m))],
             intro=tr('Se queda un {entero} por ciento y, a los {entero2} días, te lo ingresa en el banco, limpio. No siempre es de fiar').format(entero=(AJ.entero('gestor_comision')), entero2=(AJ.entero('gestor_dias'))))
    app.abrir(m)


def opciones_lugar(p, l, menu):
    """Lo que añade la vida del capo al menú de un lugar: cajero, si lo tiene; y, para blanquear, fichas en el casino y el gestor."""
    if not isinstance(menu, Menu) or menu is p or not p.capo_activo():
        return
    extra = []
    if l.get("cajero"):
        extra.append(Opcion(tr("Cajero automático: sacar o ingresar dinero"), lambda: menu_cajero(p),
                            ayuda=tr("Lo que compras se paga con lo que llevas encima: el dinero del banco hay que sacarlo antes. En el cajero también se ingresa, pero poco al día; para más, el banco.")))
    if p.blanqueo_activo():
        if l.tipo == "casino":
            extra.append(Opcion(tr("Blanquear dinero en fichas"), lambda: menu_fichas(p),
                                ayuda=tr("Para el dinero que no puedes justificar: compras fichas, juegas un poco y cobras como premio. Se pierde algo, y hay tope al día.")))
        if l.tipo in AJ.lista("lugares_gestor"):
            extra.append(Opcion(tr("Hablar con el gestor discreto"), lambda: menu_gestor(p),
                                ayuda=tr("Le das efectivo y te lo devuelve limpio en el banco a los pocos días, quedándose una buena parte. Alguna vez desaparece con el dinero.")))
    for o in extra:
        menu.opciones.insert(max(0, len(menu.opciones) - 1), o)


def opciones(lista_p):
    """La opción del tope diario de ingresos, en Vida, reputación y consecuencias (menus_opciones.py)."""
    return [lista_p("tope_ingresos", tr("Tope diario de ingresos en el banco"),
                    {"normal": tr("normal"), "alto": tr("alto"), "muy_alto": tr("muy alto"), "sin_tope": tr("sin tope")},
                    tr("Cuánto efectivo se ingresa cada día. Hay dos topes: el de los cajeros, que admiten poco (para más, el banco), y el del banco cuando tienes "
                       "dinero sin justificar, por encima del cual pide explicaciones, no admite el resto y avisa a Hacienda. El dinero limpio se ingresa en el banco sin tope. "
                       "Con normal, que es lo de serie, {cajero} euros al día en los cajeros y {banco} en el banco con dinero negro; con alto, el triple; con muy alto, "
                       "diez veces más; con sin tope, no hay tope en ninguno de los dos y el banco no pregunta, aunque el dinero negro sigue sin justificar para Hacienda. "
                       "Por encima del tope, el banco sospecha igual que siempre. Cuánto multiplica cada grado está en los datos. En un servidor en línea el banco "
                       "no pregunta y no hay cajeros del capo: el dinero lo arbitra el servidor.").format(cajero=AJ.entero("cajero_ingreso_max"), banco=AJ.entero("deposito_libre")))]
