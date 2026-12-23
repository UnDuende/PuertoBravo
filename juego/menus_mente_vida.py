"""Las pantallas de la mente y la vida que sigue (1.8.3, mente.py y vida_sigue.py): los pensamientos, el diario, los
gustos de tu gente, cómo estás por dentro, la crisis de estrés, la terapia, la lavadora y la lavandería, la notaría con
el testamento, las respuestas que abren las voces interiores y los temas de conversación con chispa o frenazo."""
from .i18n import tr
from .formato import euros
from . import mente as MN
from . import vida_sigue as VS
from .menus import Menu, Opcion


# ====================================================================== el móvil
def opciones_movil(p, Opcion_=Opcion):
    ops = []
    if p.en_servidor:
        return ops
    if MN.voces_activas(p):
        ops.append(Opcion_(lambda: tr("Pensamientos: {n} tuyos, {o} por decidir").format(n=len(p.mv()["pens"]), o=len(p.mv()["ofrecidos"])),
                           lambda: menu_pensamientos(p),
                           ayuda=tr("Ideas que surgen de lo que vives. Haz tuya una y, en unos días, te deja una ventaja y un lastre para siempre. Hay pocos huecos, y quitar una cuesta.")))
    if MN.diario_activo(p):
        ops.append(Opcion_(lambda: tr("Tu diario personal: {n} entradas").format(n=len(p.mv()["diario"])), lambda: menu_diario(p),
                           ayuda=tr("Cada noche se escribe solo lo que piensas de tu día. Se lee por días, el más reciente primero.")))
    if VS.gustos_activo(p) and p.vs_gente():
        ops.append(Opcion_(tr("Gustos y cumpleaños de tu gente"), lambda: menu_gustos(p),
                           ayuda=tr("Lo que sabes de lo que le gusta y no le gusta a cada amistad y a quien conoces de tu vida social, y cuándo es su cumpleaños. Se descubre hablando.")))
    if MN.estres_activo(p) and any(MN.afrontar(i) for i in p.mv()["habitos"]):
        ops.append(Opcion_(lambda: tr("Dejar un hábito: tienes {n}").format(n=len([i for i in p.mv()["habitos"] if MN.afrontar(i)])), lambda: menu_habitos(p),
                           ayuda=tr("Las costumbres que se te han quedado al afrontar el estrés, con su ventaja, su lastre y lo que cuestan. Dejar una te sube el estrés.")))
    if MN.estres_activo(p) or VS.ropa_activa(p) or VS.envejecer_activo(p):
        ops.append(Opcion_(lambda: estado_txt(p), ayuda=tr("Cómo estás por dentro, cómo va tu ropa y tu edad. Intro lo vuelve a leer."),
                           accion=lambda: p.app.decir(estado_txt(p), True)))
    return ops


def estado_txt(p):
    partes = []
    if MN.estres_activo(p):
        partes.append(p.mv_estres_txt())
        hab = [MN.afrontar(i)["habito"] for i in p.mv()["habitos"] if MN.afrontar(i) and MN.afrontar(i).get("habito")]
        if hab:
            partes.append(tr("Tus hábitos: {l}.").format(l=", ".join(hab)))
        for k, t in (("temblor", tr("Te tiemblan las manos.")), ("insomnio", tr("Duermes mal.")), ("sangre_fria", tr("Tienes la sangre fría."))):
            if p.mv_secuela(k):
                partes.append(t)
    if VS.ropa_activa(p):
        partes.append(p.vs_ropa_txt() or tr("Tu ropa está limpia."))
        partes.append(p.sis.ropa_usada.resumen_txt())
    if VS.envejecer_activo(p):
        partes.append(tr("Tienes {e} años.").format(e=p.vs_edad()))
    return " ".join(x for x in partes if x) or tr("Nada que contar.")


def menu_habitos(p):
    """Dejar un hábito de afrontar el estrés."""
    app = p.app

    def dejar(ident):
        def f():
            app.decir(p.mv_habito_dejar(ident), True)
            if not any(MN.afrontar(i) for i in p.mv()["habitos"]):
                app.cerrar(m)
            else:
                m.refrescar(False)
        return f

    def ops():
        lista = []
        for ident in list(p.mv()["habitos"]):
            a = MN.afrontar(ident)
            if a:
                gasto = int(MN._num(a.get("gasto_semana"), 0))
                lista.append(Opcion(tr("Dejar lo de {n}").format(n=a.get("habito", ident)), dejar(ident), callado=True,
                                    ayuda=tr("Ventaja: {v} Lastre: {l}").format(v=a.get("ventaja", ""), l=a.get("lastre", "")) + (" " + tr("Cuesta {e} cada semana.").format(e=euros(gasto)) if gasto else "")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
        return lista
    m = Menu(app, tr("Dejar un hábito"), ops, intro=tr("Dejarlo te sube el estrés unos días; para que vuelva, tendrías que elegirlo otra vez varias veces"))
    app.abrir(m)


def menu_pensamientos(p):
    app = p.app

    def elegir(ident):
        def f():
            ok, frase = p.mv_pens_elegir(ident)
            if not ok:
                app.son("error")
            app.decir(frase, True)
            m.refrescar(False)
        return f

    def quitar(ident):
        def f():
            x = MN.pensamiento(ident)

            def si():
                app.cerrar(c)
                app.decir(p.mv_pens_quitar(ident), True)
                m.refrescar(False)
            c = Menu(app, tr("¿Quitar «{n}»? Cuesta ánimo y te sube el estrés").format(n=(x or {}).get("nombre", ident)),
                     [Opcion(tr("Sí, quitarla"), si, ayuda=tr("Confirmas que lo quitas, aunque cueste ánimo y te suba el estrés.")), Opcion(tr("No"), lambda: app.cerrar(c))])
            app.abrir(c)
        return f

    def ayuda(x):
        return f"{x.get('desc', '')} {tr('Ventaja:')} {x.get('ventaja', '')} {tr('Lastre:')} {x.get('lastre', '')}"

    def ops():
        d = p.mv()
        lista = []
        for ident, e in d["pens"].items():
            x = MN.pensamiento(ident)
            if x is None:
                continue
            estado = tr("tuya") if e.get("ok") else tr("madurando, faltan {n} días").format(n=max(0, int(e.get("listo", 0)) - p.dia))
            lista.append(Opcion(tr("{n}: {e}. Intro para quitarla").format(n=x["nombre"], e=estado), quitar(ident), ayuda=ayuda(x)))
        for ident in d["ofrecidos"]:
            x = MN.pensamiento(ident)
            if x is not None:
                lista.append(Opcion(tr("Te ronda: {n}. Intro para hacerla tuya").format(n=x["nombre"]), elegir(ident), ayuda=ayuda(x)))
        if not lista:
            lista.append(Opcion(tr("Aún no te ronda ninguna idea"), ayuda=tr("Las ideas surgen de lo que vives: la fama, los tiros, los hijos, las crisis, los días en la ciudad.")))
        return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    m = Menu(app, lambda: tr("Pensamientos. Huecos libres: {n}").format(n=p.mv_huecos_libres()), ops)
    app.abrir(m)


def menu_diario(p):
    app = p.app
    entradas = list(reversed(p.mv()["diario"]))
    ops = [Opcion(tr("{dia}: {t}").format(dia=p.fecha_txt(int(e.get("dia", 0))).capitalize(), t=e.get("texto", "")),
                  ayuda=tr("Una entrada de tu diario. Intro la vuelve a leer."), accion=(lambda e=e: app.decir(e.get("texto", ""), True)))
           for e in entradas if isinstance(e, dict)]
    if not ops:
        ops = [Opcion(tr("Tu diario está en blanco: cada noche se escribe una entrada"), ayuda=tr("Vuelve mañana."))]
    app.abrir(Menu(app, tr("Tu diario personal"), ops + [Opcion(tr("Volver"), lambda: app.cerrar())]))


def menu_gustos(p):
    app = p.app

    def ops():
        lista = []
        for clave, nombre, pers, social in p.vs_gente():
            genero = pers.get("genero", "h")
            cumple = p.vs_cumple_en(clave)
            accion = None
            if cumple == 0:
                def felicitar(clave=clave, nombre=nombre, genero=genero, social=social, pers=pers):
                    app.decir(p.vs_felicitar(clave, nombre, genero, pid=pers.get("id") if social else None, conocido=None if social else pers), True)
                accion = felicitar
            lista.append(Opcion(lambda clave=clave, nombre=nombre: tr("{n}: {s}. {c}").format(n=nombre, s=p.vs_sabe_txt(clave), c=p.vs_cumple_txt(clave)),
                                accion, ayuda=tr("Lo que has descubierto hablando. El día de su cumpleaños, Intro le llama para felicitarle; un regalo de lo que le gusta vale mucho más ese día.")))
        return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    m = Menu(app, tr("Gustos y cumpleaños de tu gente"), ops)
    app.abrir(m)


# ====================================================================== la crisis
def menu_crisis(p, texto, voz=""):
    app = p.app

    def hacer(a):
        def f():
            motivo = p.mv_puede_afrontar(a)
            if motivo:
                app.son("error")
                app.decir(tr("Ahora no: {m}.").format(m=motivo), True)
                return
            app.cerrar(m)
            app.decir(p.mv_afrontar(a["id"]), True)
        return f
    ops = [Opcion(a["nombre"] + (tr(": {e} euros").format(e=int(MN._num(a.get("precio")))) if MN._num(a.get("precio")) else ""), hacer(a), callado=True,
                  ayuda=MN.huecos(a.get("desc", "")) + " " + tr("Si lo eliges a menudo, se queda como hábito: {v} Pero {l}").format(v=a.get("ventaja", ""), l=a.get("lastre", "")))
           for a in MN.AFRONTAR]
    m = Menu(app, tr("Una crisis de estrés"), ops, intro=" ".join(x for x in (texto, voz) if x), escapable=False)
    app.abrir(m)


# ====================================================================== los lugares
def opciones_lugar(p, l, menu):
    """La terapia, la lavandería y la lavadora de tu casa, en el menú de cada sitio."""
    if p.en_servidor or menu is None:
        return
    app = p.app
    extra = []
    if p.mv_es_terapia(l):
        def terapia():
            ok, frase = p.mv_terapia()
            if ok:
                app.decir(frase, True)
        extra.append(Opcion(tr("Terapia: una hora con la terapeuta, {e} euros").format(e=MN.AJE.entero("terapia_precio")), terapia, callado=True,
                            ayuda=tr("Baja mucho el estrés y quita las manos que tiemblan y el insomnio. Si vas a menudo, se queda como hábito.")))
    if p.vs_es_lavanderia(l):
        def lavanderia():
            ok, frase = p.vs_lavar(True)
            if ok:
                app.decir(frase, True)
        extra.append(Opcion(tr("Lavar tu ropa: {e} euros").format(e=VS.AJR.entero("lavanderia_precio")), lavanderia, callado=True,
                            ayuda=tr("Toda tu ropa queda limpia en una hora. Cada lavado la gasta un poco.")))
    if p.vs_es_notaria(l) and not any(getattr(o, "testamento", False) for o in menu.opciones):     # el ayuntamiento con otro menú encima (divorcio, adopción)
        extra.append(_opcion_testamento(p))
    from .mudanza import es_hogar
    if VS.ropa_activa(p) and es_hogar(p, l):                    # también en casa de tu pareja, si vives allí (mudanza.py)
        extra.append(Opcion(tr("Poner la lavadora"), lambda: app.decir(p.vs_lavar(False)[1], True), callado=True,
                            ayuda=tr("Gratis, en una hora: toda tu ropa limpia. Cada lavado la gasta un poco.")))
    pos = max(0, len(menu.opciones) - 1)
    menu.opciones[pos:pos] = extra


def tiene_menu(p, l):
    return p.vs_es_notaria(l)


def menu_lugar(p, l):
    """La notaría: hacer o cambiar el testamento."""
    from .menus_juego import _menu_lugar
    _menu_lugar(p, l, [Opcion(l.desc or l.nombre, ayuda=tr("Cómo es este sitio. Intro lo vuelve a leer.")),
                       _opcion_testamento(p)])


def _opcion_testamento(p):
    o = Opcion(lambda: tr("Tu testamento, en la notaría: ") + testamento_txt(p), lambda: menu_testamento(p),
               ayuda=tr("Quién hereda tus casas, tus negocios, tu dinero y tu banda, y quién sigue tu historia si tienes la muerte permanente. Firmarlo cuesta {e} euros; se puede cambiar cuando quieras.").format(e=VS.AJV.entero("notario_precio")))
    o.testamento = True
    return o


def testamento_txt(p):
    t = p.vs_testamento()
    if not t:
        return tr("sin hacer")
    return tr("firmado el {d}").format(d=p.fecha_txt(int(t.get("dia", 0))))


def menu_testamento(p):
    app = p.app
    viejo = p.vs_testamento() or {}
    herederos = p.vs_herederos()
    relevos = p.vs_relevos()
    rep = {k: viejo.get(k) for k in ("casas", "negocios", "dinero", "banda", "joyas", "relevo")}
    claves = [k for k, _ in herederos]
    for k in ("casas", "negocios", "dinero", "banda", "joyas"):
        if rep.get(k) not in claves:
            rep[k] = claves[0]
    if rep.get("relevo") not in [k for k, _ in relevos]:
        rep["relevo"] = p.vs_relevo_elegido() or ""

    def cambiar(que, lista):
        def aj(d):
            ks = [k for k, _ in lista] or [""]
            i = ks.index(rep[que]) if rep[que] in ks else 0
            rep[que] = ks[(i + (d or 1)) % len(ks)]
        return aj

    def nombre(k, lista):
        return next((n for kk, n in lista if kk == k), tr("nadie"))

    def firmar():
        ok, frase = p.vs_firmar_testamento(rep)
        if ok:
            app.cerrar(m)
            app.decir(frase, True)
    ops = [Opcion(lambda que=que, txt=txt: tr("{q}: para {n}").format(q=txt, n=nombre(rep[que], herederos)), ajuste=cambiar(que, herederos),
                  ayuda=tr("Izquierda y derecha para elegir quién lo hereda: tus hijos, tu pareja o el comedor social."))
           for que, txt in (("casas", tr("Tus casas")), ("negocios", tr("Tus negocios")), ("dinero", tr("Tu dinero")), ("banda", tr("Tu banda")))
           + ((("joyas", tr("Tus joyas")),) if __import__("juego.joyeria", fromlist=["x"]).activo(p) else ())]      # las joyas de tu joyero (joyeria.py, 1.8.4)
    ops.append(Opcion(lambda: tr("Quién sigue tu historia: {n}").format(n=nombre(rep["relevo"], relevos) if relevos else tr("nadie, aún no hay quien pueda")),
                      ajuste=cambiar("relevo", relevos) if relevos else None,
                      ayuda=tr("Solo cuenta con la muerte permanente. Puede ser una hija o un hijo mayor de edad, tu pareja o, si no tienes hijos mayores de edad, una hermana o un hermano adulto. Lo que no le dejes a quien sigue, lo pierde.")))
    ops.append(Opcion(tr("Firmar ante notario: {e} euros").format(e=VS.AJV.entero("notario_precio")), firmar, callado=True,
                      ayuda=tr("Firmas el testamento ante notario y se queda como lo has dejado.")))
    ops.append(Opcion(tr("Volver sin firmar"), lambda: app.cerrar(m)))
    m = Menu(app, tr("Tu testamento"), ops)
    app.abrir(m)


# ====================================================================== las conversaciones
def opciones_charla(p, q, cerrar):
    """Las respuestas de más que abren las voces interiores fuertes, en la conversación con alguien de la calle."""
    app = p.app
    ops = []
    for v, texto in p.mv_respuestas_charla(q):
        def hacer(v=v):
            app.decir(p.mv_responder(q, v), True)
            if q.estado == "huye":
                cerrar()
        ops.append(Opcion(tr("{voz}: {t}").format(voz=v["nombre"], t=texto), hacer,
                          ayuda=tr("Una respuesta que solo ves porque esa voz interior es fuerte en ti. Se usa una vez con cada persona.")))
    return ops


def opciones_ficha_social(p, pid, pers):
    """En la ficha de alguien de tu vida social: hablarle de un tema (chispa o frenazo) y lo que sabes de sus gustos."""
    if not VS.gustos_activo(p):
        return []
    app = p.app
    clave = "s:" + pid

    def temas():
        def decir(t):
            def f():
                app.cerrar(m)
                app.decir(p.vs_hablar_tema(clave, pers["nombre"], pers.get("genero", "h"), t["id"], pid=pid, pers=pers), True)
            return f
        m = Menu(app, tr("De qué le hablas a {n}").format(n=pers["nombre"]),
                 [Opcion(MN.huecos(t.get("tema") or t["nombre"]), decir(t), callado=True,
                         ayuda=tr("Si le encanta, suena una chispa y os acerca; si no lo soporta, un frenazo. Así descubres sus gustos.")) for t in p.vs_temas_para(clave, pers)]
                 + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
        app.abrir(m)
    return [Opcion(tr("Hablarle de algo"), temas, ayuda=tr("Sacas un tema: según sus gustos, chispa o frenazo. Una vez al día cuenta para la relación.")),
            Opcion(lambda: tr("Sus gustos: {s}. {c}").format(s=p.vs_sabe_txt(clave), c=p.vs_cumple_txt(clave)),
                   ayuda=tr("Lo que has descubierto de lo que le gusta y no. En su cumpleaños, un regalo de lo que le gusta vale mucho más."))]
