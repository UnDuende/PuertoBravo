"""Las pantallas del juicio y la cárcel (versión 1.8.1): el juez de guardia y la fianza, el juicio por partes, el ingreso
y la salida de Monteferro, la vida dentro (el patio, el comedor, el taller, el locutorio, la celda y los días que pasan
deprisa), los presos, las peleas y la fuga; y, fuera, la consulta del móvil, los juzgados y los contactos de la cárcel.

Las escenas que pasan solas (Escena) son las de las ceremonias de la iglesia (menus_iglesia.Ceremonia), con las mismas
teclas: Intro adelanta, N repite, Tabulador dice el momento, F1 las teclas y Escape sale. En los momentos de elegir, la
última opción es la de no hacer nada, y es lo que hace Escape. El contenido sale de justicia.py y de los datos.
"""
from .i18n import tr
import random

from . import justicia as J
from .justicia import AJ, dias_txt, euros_txt, hueco, lista_txt
from .menus import Dialogo, Menu, Opcion
from .menus_iglesia import Ceremonia


class Escena(Ceremonia):
    """Una escena de oído con tiempo, como la misa: el juicio, el ingreso, la salida, una pelea, una visita o la fuga."""

    def frase(self, seg, parte, clave, son=None, vol=0.8, **kw):
        def f():
            if son:
                self.son(son, vol=vol)
            self.decir(AJ.frase(clave, **kw))
        return self.paso(seg, parte, f)

    def dice(self, seg, parte, texto, son=None, vol=0.8):
        def f():
            if son:
                self.son(son, vol=vol)
            self.decir(texto)
        return self.paso(seg, parte, f)

    def ayuda(self):
        from . import ayuda as A
        md = getattr(self.app, "mando", None)
        if md is not None:                                       # con mando, cada tecla dicha con su botón (1.8.4)
            return md.lineas_teclas(A.TECLAS_JUSTICIA, __import__("juego.mando", fromlist=["x"]).PANTALLA)
        return ". ".join(f"{tecla}: {que}" for tecla, que in A.TECLAS_JUSTICIA) + "."


def _seg(k):
    return AJ("seg_" + k)


def _may(t):
    return t[:1].upper() + t[1:] if t else t


def _limpiar_pila(p, menos=None):
    """Cierra lo que haya encima del juego (los menús del juzgado, del patio...), salvo la escena que está en marcha."""
    app = p.app
    if p not in app.pila:
        return
    for s in list(app.pila[app.pila.index(p) + 1:]):
        if s is menos:
            continue
        if s is getattr(p, "_jus_menu", None):
            p._jus_cerrar_menu()
        elif s in app.pila:
            if isinstance(s, Menu):
                s.al_cerrar = None
            app.cerrar(s)


def dialogo(p, texto, al_fin):
    return Dialogo(p.app, [(tr("Narrador"), hueco(texto))], al_fin)


# ====================================================================== el juez de guardia y la fianza
def juez_de_guardia(p):
    c = p.jus_causa()
    if c is None:
        return
    juez = J.juez_def(c.get("juez"))
    e = Escena(p, tr("Juzgado de guardia"), final=None)
    e.bucle("sala_juicio", 0.2)
    e.frase(0.5, tr("el pasillo"), "frases_guardia_entrada", son="cancela_prision", vol=0.5)
    e.frase(_seg("medio"), tr("el juez de guardia"), "frases_guardia_juez", son="mazo_juez", juez=_may(juez["nombre"]))
    e.frase(_seg("medio"), tr("los cargos"), "frases_guardia_cargos", cargos=lista_txt([x["t"] for x in c["cargos"]]))

    def abogado():
        e.elegir(tr("¿Quién te va a defender?"), _ops_abogado(p, c, al_elegir=lambda: None))
    e.paso(_seg("largo"), tr("el abogado"), abogado)

    def despues():
        fianza(p)
    e.al_acabar = despues
    e.al_salir = despues
    p.app.abrir(e)


def _ops_abogado(p, c, al_elegir):
    """(texto, ayuda, función) de cada abogado. El de oficio va el último: es el de Escape."""
    ops = []
    hay = p.j.dinero + p.j.banco
    if p.hon_abogado():
        ops.append((tr("Llamar a tu abogado de confianza, que ya le pagas cada semana"), tr("Te defiende sin pagar más: rebaja la pena un {r} por ciento.").format(r=int(AJ("confianza_rebaja"))),
                    lambda: (p.jus_contratar("confianza"), al_elegir())))
    banda = p.sis.tratos_hampa.opcion_guardia(p, c, al_elegir)      # el abogado de la banda (tratos_hampa.py)
    if banda:
        ops.append(banda)
    oficio = None
    for a in J.ABOGADOS:
        if not a["precio"]:
            oficio = oficio or a
            continue
        ayuda = a["desc"] + " " + tr("Rebaja la pena un {r} por ciento y suma {a} por ciento a la absolución si te declaras inocente.").format(r=int(a["rebaja"]), a=int(a["absolucion"]))
        if hay < a["precio"]:
            ayuda += " " + tr("Entre el bolsillo y el banco no te llega.")

        def f(a=a):
            if not p.jus_contratar(a["id"]):
                p.jus_contratar(oficio["id"] if oficio else "oficio")
            al_elegir()
        ops.append((tr("{nombre}: {precio}").format(nombre=_may(a["nombre"]), precio=euros_txt(a["precio"])), ayuda.strip(), f))
    if oficio:
        ops.append((tr("{nombre}, gratis").format(nombre=_may(oficio["nombre"])), (oficio["desc"] + " " + tr("Hace lo que puede con lo que tiene.")).strip(),
                    lambda: (p.jus_contratar(oficio["id"]), al_elegir())))
    return ops


def fianza(p):
    """Pagar la fianza y esperar el juicio fuera, o la prisión provisional."""
    c = p.jus_causa()
    if c is None or c.get("situacion") != "guardia":
        return
    if not c.get("abogado"):
        oficio = next((a for a in J.ABOGADOS if not a["precio"]), J.ABOGADOS[0])
        c["abogado"] = oficio["id"]
    f, h, z = p.jus_juicio_cuando(c)
    hecho = [False]

    def pagar():
        if not p.jus_pagar_fianza():
            return
        hecho[0] = True
        p.app.cerrar(m)
        p.decir(AJ.frase("frases_fianza_pagada") + " " + tr("El juicio: el {dia} a las {hora}, en {juzgado}. Lo tienes en el móvil, en Vida, en El juicio y la cárcel.").format(dia=f, hora=h, juzgado=z), True)

    def preventiva():
        if hecho[0]:
            return
        hecho[0] = True
        if m in p.app.pila:
            m.al_cerrar = None
            p.app.cerrar(m)
        c["situacion"] = "preventiva"
        p.decir(AJ.frase("frases_preventiva"))
        p.jus_ingresar(0, preventiva=True)
    texto = AJ.frase("frases_guardia_fianza", fianza=euros_txt(c["fianza"]), dia=f, hora=h, juzgado=z)
    m = Menu(p.app, hueco(texto), [
        Opcion(tr("Pagar la fianza: {euros}").format(euros=euros_txt(c["fianza"])), pagar,
               ayuda=tr("Se paga del bolsillo y, si no llega, del banco. Esperas el juicio en libertad y te la devuelven al acabar, si te presentas. Tienes {n} entre los dos.").format(n=euros_txt(p.j.dinero + p.j.banco))),
        Opcion(tr("No pagar: prisión provisional hasta el juicio"), preventiva,
               ayuda=tr("Vas a la Prisión de Monteferro hasta el día del juicio. Los días que pases dentro se descuentan de la condena, si la hay. Escape también elige esto."))],
        al_cerrar=preventiva)
    m.escapable = True
    p.app.abrir(m)


# ====================================================================== el juicio
def juicio(p, desde_prision=False):
    c = p.jus_causa()
    if c is None:
        return
    _limpiar_pila(p)
    juez = J.juez_def(c.get("juez"))
    jn = _may(juez["nombre"])
    z = next((x for x in J.JUZGADOS if x["id"] == c.get("juzgado")), J.JUZGADOS[0] if J.JUZGADOS else None)
    estado = {"culpable": False, "perdon": False, "fallo": None}
    e = Escena(p, tr("Tu juicio en {juzgado}").format(juzgado=z["nombre"] if z else tr("los juzgados")))
    e.bucle("sala_juicio", 0.25)
    if desde_prision:
        e.dice(0.5, tr("el traslado"), tr("Por la mañana te sacan de la celda, te esposan y un furgón te lleva a los juzgados."), son="cancela_prision", vol=0.6)
    e.frase(0.5 if not desde_prision else _seg("corto"), tr("la sala"), "frases_juicio_entrada")
    e.frase(_seg("medio"), tr("se abre la sesión"), "frases_juicio_juez", son="mazo_juez", juez=jn)
    pide, _pena = p.jus_pide(c)
    e.frase(_seg("largo"), tr("la acusación"), "frases_juicio_fiscal", fiscal=c.get("fiscal", ""), cargos=lista_txt([x["t"] for x in c["cargos"]]),
            pide=dias_txt(max(1, round(pide))))
    if c["pruebas"]:
        e.frase(_seg("corto"), tr("las pruebas"), "frases_juicio_pruebas")
        for prueba in c["pruebas"]:
            e.dice(_seg("medio"), tr("las pruebas"), prueba)
    for t in c["testigos"]:
        def testigo(t=t):
            if t.get("estado") == "sobornado":
                e.decir(AJ.frase("frases_testigo_sobornado", n=t["n"]))
            elif t.get("estado") == "asustado":
                e.decir(AJ.frase("frases_testigo_asustado", n=t["n"]))
                if random.random() * 100 < AJ("juez_nota_pct"):
                    p._jus_cargo_nuevo("amenazas")
                    t["estado"] = "denuncio"
                    e.decir(AJ.frase("frases_juez_nota", juez=jn))
            else:
                e.decir(AJ.frase("frases_testigo_firme", n=t["n"], que=t["que"]))
        e.paso(_seg("largo"), tr("los testigos"), testigo)

    def defensa():
        a = J.abogado_def(c.get("abogado"))
        frases = (a or {}).get("defensa") or [tr("Tu abogado se levanta y habla de dudas razonables, de un barrio difícil y de una persona que merece otra oportunidad.")]
        e.decir(tr("Habla la defensa, {abogado}. ").format(abogado=p.jus_abogado_nombre(c)) + hueco(random.choice(frases), juez=jn))
    e.paso(_seg("largo"), tr("la defensa"), defensa)

    def declarar():
        absol = int(p.jus_absolucion(c))
        _p, conf = p.jus_pide(c, culpable=True)
        e.elegir(AJ.frase("frases_juicio_declarar", juez=jn), [
            (tr("Declararte culpable"), tr("Con la conformidad, la fiscal rebaja lo que pide: te caerían unos {d}. No hay absolución posible.").format(d=dias_txt(max(1, round(conf)))),
             lambda: (estado.update(culpable=True), e.decir(AJ.frase("frases_culpable")))),
            (tr("Declararte inocente"), tr("Con lo que hay en tu contra, la absolución tiene un {a} por ciento. Si te condenan, la pena es algo mayor que si te declaras culpable.").format(a=absol),
             lambda: e.decir(AJ.frase("frases_inocente"))),
            (tr("No decir nada: que hable tu abogado"), tr("Es como declararte inocente, sin abrir la boca."), lambda: e.decir(AJ.frase("frases_silencio")))])
    e.paso(_seg("medio"), tr("la declaración"), declarar)

    def ultima():
        ops = [
            (tr("Pedir perdón"), tr("Si te condenan, la pena baja un poco."), lambda: (estado.update(perdon=True), e.decir(AJ.frase("frases_perdon")))),
            (tr("No decir nada más"), tr("El juicio queda visto para sentencia."), lambda: e.decir(tr("Niegas con la cabeza.")))]
        alegato = __import__("juego.asignaturas", fromlist=["x"]).opcion_alegato(p, e, estado)      # con Retórica aprobada (asignaturas.py, 1.8.3)
        if alegato:
            ops.insert(1, alegato)
        e.elegir(AJ.frase("frases_ultima"), ops)
    e.paso(_seg("corto"), tr("la última palabra"), ultima)

    def sentencia():
        e.son("mazo_juez")
        e.decir(_sentencia(p, c, estado, jn))
    e.paso(_seg("largo"), tr("la sentencia"), sentencia)

    def acabar():
        if estado["fallo"] is None:
            p.son("mazo_juez", cat="interfaz")
            e.final = tr("Te levantas y dejas que el juicio siga sin ti. ") + _sentencia(p, c, estado, jn)
        ver, dias = estado["fallo"]
        resto = p.jus_fallo(c, ver, dias, estado["culpable"])
        if resto:
            e.final = ((e.final + " ") if isinstance(e.final, str) and e.final else "") + resto
        if ver == "carcel" and not desde_prision:
            _limpiar_pila(p, menos=e)
            p.jus_ingresar(dias, preventiva=False)
        elif not desde_prision:
            _limpiar_pila(p, menos=e)
        elif not p.jus_preso():                                  # desde la cárcel y libre: sales por la puerta de los juzgados
            p.jus_ir_al_juzgado()
    e.al_acabar = acabar
    e.al_salir = acabar
    p.app.abrir(e)


def _sentencia(p, c, estado, jn):
    ver, n = p.jus_sentencia(c, estado["culpable"], estado["perdon"])
    n = __import__("juego.asignaturas", fromlist=["x"]).rebaja_sentencia(estado, ver, n)      # el alegato de Retórica rebaja la pena (1.8.3)
    estado["fallo"] = (ver, n)
    if ver == "absuelto":
        return AJ.frase("frases_sentencia_absuelto", juez=jn)
    if ver == "multa":
        return AJ.frase("frases_sentencia_multa", juez=jn, euros=euros_txt(n))
    return AJ.frase("frases_sentencia_condena", juez=jn, dias=dias_txt(n))


# ====================================================================== el ingreso y la salida
def ingreso(p):
    j = p.j
    d = p.jus()
    preso = d["preso"]
    e = Escena(p, tr("Ingreso en la Prisión de Monteferro"))
    frases = AJ.lista("frases_ingreso")
    for k, t in enumerate(frases):
        e.dice(0.5 if k == 0 else _seg("medio"), tr("el ingreso"), hueco(t), son="cancela_prision" if k == 0 else None)
    if int(d.get("ingresos", 1)) <= 1 and j.personaje == "dani":
        e.frase(_seg("medio"), tr("el funcionario"), "frases_ingreso_dani")
    elif int(d.get("ingresos", 1)) > 1:
        e.frase(_seg("medio"), tr("el funcionario"), "frases_ingreso_otra")
    x = J.preso_def(preso.get("celda"))
    if x:
        e.frase(_seg("medio"), tr("la celda"), "frases_celda", son="cancela_prision", vol=0.4, n=x["nombre"], apodo=x["apodo"], desc=x["desc"])
        if x.get("conoce") and x["conoce"] == j.personaje and x["reencuentro"]:
            e.dice(_seg("medio"), tr("la celda"), hueco(random.choice(x["reencuentro"])))
            p.jus_sumar_confianza(x["id"], 30)
    e.final = lambda: _estado_preso_txt(p)
    p.app.abrir(e)


def salida(p):
    p._jus_cerrar_menu()
    _limpiar_pila(p)
    e = Escena(p, tr("La salida de Monteferro"))
    e.frase(0.5, tr("la salida"), "frases_salida", son="cancela_prision")
    if p.j.personaje == "dani":
        e.frase(_seg("medio"), tr("la salida"), "frases_salida_dani")
    peculio = int((p.jus_preso() or {}).get("peculio", 0))

    def fin():
        p.jus_liberar()
        p.decir(tr("Estás en la puerta de la Prisión de Monteferro. Con el peculio, llevas {euros} encima. Son las {hora}.").format(euros=euros_txt(p.j.dinero), hora=p.hora_txt())
                + (" " + tr("El peculio eran {euros}.").format(euros=euros_txt(peculio)) if peculio else ""))
    e.al_acabar = fin
    e.al_salir = fin
    p.app.abrir(e)


def _estado_preso_txt(p):
    preso = p.jus_preso()
    if not preso:
        return ""
    if preso.get("preventiva"):
        c = p.jus_causa()
        return tr("Prisión provisional: tu juicio es el {dia}.").format(dia=p.fecha_txt(c["juicio"])) if c else tr("Prisión provisional.")
    salida_ = p.jus_salida_dia(preso)
    return tr("Te quedan {dias}: sales el {dia}.").format(dias=dias_txt(max(0, salida_ - p.dia)), dia=p.fecha_txt(salida_))


# ====================================================================== la cárcel
def menu_prision(p):
    """El menú de la vida dentro: es el mundo mientras estás preso. Escape lleva al menú de pausa, y al cerrarlo vuelves aquí."""
    app = p.app
    if getattr(p, "_jus_bucle", None) is None:
        p._jus_bucle = p.app.son("carcel_ambiente", cat="interfaz", bucle=True, vol=0.25)
    p.mez.entorno = "nave"

    def titulo():
        preso = p.jus_preso()
        if not preso:
            return tr("Prisión de Monteferro")
        t = tr("Prisión de Monteferro. ") + _estado_preso_txt(p)
        if p.jus_aislado():
            t += " " + tr("Estás en aislamiento hasta el {dia}.").format(dia=p.fecha_txt(int(preso["aislado"])))
        return t + " " + tr("Son las {hora}, {fecha}.").format(hora=p.hora_txt(), fecha=p.fecha_txt())

    def ops():
        preso = p.jus_preso()
        if not preso:
            return []
        lista = [
            *p.sis.bajos_fondos.opciones_carcel(Opcion),        # motines, negocios del patio y recurrir (bajos_fondos.py, issue 143)
            Opcion(lambda: tr("Salir al patio") + _abre_txt(p, "patio"), lambda: patio(p),
                   ayuda=tr("Los demás presos, cada uno con su carácter y su banda: charlar, hacer favores, entrar en una banda y, con quien se fíe de ti, hablar de salir de aquí. A veces hay peleas.")),
            Opcion(lambda: tr("Ir al comedor") + _abre_txt(p, "comedor"), lambda: comedor(p),
                   ayuda=tr("Comer y beber, a mediodía y por la noche. Si no comes aquí, pasas hambre.")),
            Opcion(lambda: tr("Trabajar en el taller: {h} horas, {euros}").format(h=AJ.entero("taller_horas"), euros=euros_txt(AJ.entero("taller_paga"))) + _abre_txt(p, "taller"), lambda: taller(p),
                   ayuda=tr("De lunes a viernes. Se cobra en el peculio, que te dan al salir; con buena conducta, cada día de taller redime parte de la condena, y tras {n} días te dan un certificado que ayuda en las entrevistas de trabajo.").format(n=AJ.entero("taller_certificado"))),
            Opcion(lambda: tr("Bajar al locutorio: las visitas") + _abre_txt(p, "visitas"), lambda: visitas(p),
                   ayuda=tr("Los fines de semana: tu pareja, tus amistades y tu familia, si quieren venir. Se habla a través del cristal.")),
            Opcion(tr("Dormir hasta mañana"), lambda: dormir(p), ayuda=tr("Hasta el recuento de las ocho. Pasa la noche.")),
            Opcion(tr("Dejar pasar los días sin meterte en líos"), lambda: pasar_dias(p),
                   ayuda=tr("El tiempo dentro va más deprisa: un día, una semana o hasta que pase algo, trabajando en el taller los días de diario y comiendo a sus horas. Se para si llega el juicio o la salida.")),
            Opcion(lambda: tr("Tu condena y tu conducta. ") + condena_txt(p), ayuda=tr("La conducta sube cada día sin problemas y con el taller; baja con las peleas, los favores que pilla un funcionario y la fuga. Con buena conducta y taller, se redimen días.")),
            Opcion(tr("Tus compañeros"), lambda: companeros(p), ayuda=tr("Quién es quién en el módulo y cuánto se fía de ti cada uno.")),
            Opcion(tr("Salir al menú de pausa: guardar, opciones o salir del juego"), lambda: app.cerrar(m),
                   ayuda=tr("Escape también. Al cerrar el menú de pausa vuelves aquí: mientras estés preso, la cárcel es tu mundo.")),
        ]
        return lista

    def al_cerrar():
        if p._jus_menu is m:
            p._jus_menu = None
        if p.jus_preso():
            from . import menus_juego as mj
            mj.pausa(p)
    m = Menu(app, titulo, ops, al_cerrar=al_cerrar)
    p._jus_menu = m
    app.abrir(m)
    return m


def _abre_txt(p, que):
    if p.jus_aislado() and que != "comedor":
        return tr(": en aislamiento, no")
    a = p.jus_abierto(que)
    if a is None:
        return tr(": ahora")
    from .iglesias import hora_dicha
    minuto, dias = a
    return tr(": abre a las {hora}").format(hora=hora_dicha(minuto)) + (tr(", mañana") if dias == 1 else tr(", el {dia}").format(dia=p.fecha_txt(p.dia + dias)) if dias > 1 else "")


def condena_txt(p):
    preso = p.jus_preso()
    if not preso:
        return ""
    partes = [tr("Conducta {c}").format(c=p.jus_conducta_txt(preso))]
    if not preso.get("preventiva"):
        partes.append(tr("{d} de condena, {r} redimidos").format(d=dias_txt(preso["dias"]), r=dias_txt(int(preso.get("redimidos", 0)))))
    partes.append(tr("{n} de taller").format(n=dias_txt(preso.get("taller_dias", 0))))
    partes.append(tr("peculio de {e}").format(e=euros_txt(preso.get("peculio", 0))))
    if preso.get("banda"):
        b = J.banda_def(preso["banda"])
        if b:
            partes.append(tr("eres de {b}").format(b=b["nombre"]))
    return ". ".join(partes) + "."


def _esperar(p, que, nombre):
    """Si está cerrado, esperas en la celda hasta que abra. True si se puede seguir (no ha llegado el juicio ni la salida)."""
    a = p.jus_abierto(que)
    if a is None:
        return True
    from .iglesias import hora_dicha
    minuto, dias = a
    p.decir(tr("{que} está cerrado.").format(que=nombre) + " " + AJ.frase("frases_esperar", hora=hora_dicha(minuto)))
    p.jus_esperar_a(minuto, dias)
    return not p.jus_revisar()


def _aislado(p):
    if p.jus_aislado():
        p.app.son("error")
        p.decir(tr("Estás en aislamiento: de la celda no sales hasta el {dia}.").format(dia=p.fecha_txt(int(p.jus_preso()["aislado"]))), True)
        return True
    return False


def _tras(p):
    """Después de que pase el tiempo: si toca el juicio o la salida, se abre; si no, nada."""
    return p.jus_revisar()


# ---------------------------------------------------------------------- el patio y los presos
def presentes(p):
    """Los presos que hay hoy en el patio: unos cuantos al azar (siempre los mismos en el día) y tu compañero de celda."""
    preso = p.jus_preso() or {}
    todos = p.jus_presos_modulo()
    rng = random.Random(f"patio:{p.j.semilla}:{p.dia}")
    hoy = rng.sample(todos, min(len(todos), AJ.entero("presos_patio")))
    x = J.preso_def(preso.get("celda"))
    if x and x not in hoy:
        hoy.insert(0, x)
    return hoy


def confianza_txt(n):
    return tr("no te conoce") if n < 15 else tr("te saluda") if n < 40 else tr("se fía de ti") if n < 60 else tr("es de tu confianza")


def _ficha(p, x):
    t = tr("{apodo}, {caracter}").format(apodo=x["apodo"], caracter=x["caracter"]) if x["caracter"] else x["apodo"]
    b = J.banda_def(x["banda"])
    if b:
        t += tr(", de {b}").format(b=b["nombre"])
    return t + ". " + _may(confianza_txt(p.jus_confianza(x["id"])))


def patio(p):
    if _aislado(p) or not _esperar(p, "patio", tr("El patio")):
        return
    p.son("patio_carcel", cat="interfaz", vol=0.6)
    p.decir(AJ.frase("frases_patio"))
    p.rv_en_carcel()                                             # un rival que también está dentro (rivales.py)
    p.pasar_horas(AJ("patio_horas"))
    p.j.stats["patio_carcel"] = p.j.stats.get("patio_carcel", 0) + 1
    if _tras(p):
        return
    preso = p.jus_preso()
    gente = presentes(p)

    def ops():
        lista = [Opcion(_ficha(p, x), (lambda x=x: hablar_preso(p, x)), ayuda=x["desc"] or None) for x in gente]
        lista.append(Opcion(tr("Hacer ejercicio en un rincón"), lambda: _ejercicio(p), ayuda=tr("Flexiones y carreras de muro a muro. Despeja la cabeza.")))
        lista.append(Opcion(tr("Volver a la celda"), lambda: p.app.cerrar(m)))
        return lista
    m = Menu(p.app, tr("El patio. Hay {n} presos cerca").format(n=len(gente)), ops)
    p.app.abrir(m)
    pct = AJ("pelea_pct") + (AJ("pelea_banda_extra") if preso.get("banda") else 0)
    if random.random() * 100 < pct:
        rivales = [x for x in gente if x["id"] != preso.get("celda") and (not preso.get("banda") or x["banda"] != preso["banda"])]
        if rivales:
            pelea(p, random.choice(rivales))


def _ejercicio(p):
    preso = p.jus_preso()
    if preso["hoy"].get("ejercicio") == p.dia:
        return p.decir(tr("Hoy ya has hecho ejercicio."), True)
    preso["hoy"]["ejercicio"] = p.dia
    p.son("golpe_aire", cat="interfaz", vol=0.4)
    p.cambiar_animo(3)
    p.decir(tr("Cuarenta flexiones, sesenta abdominales y diez vueltas al patio. Sudas, y por un rato no piensas en nada."), True)


def hablar_preso(p, x):
    preso = p.jus_preso()
    d = p.jus()

    def una_vez(que):
        k = f"{que}:{x['id']}"
        if preso["hoy"].get(k) == p.dia:
            return False
        preso["hoy"][k] = p.dia
        return True

    def charlar():
        if not una_vez("charla"):
            return p.decir(tr("Ya habéis hablado hoy. {apodo} tiene sus cosas.").format(apodo=x["apodo"]), True)
        frases = x["charla"] or [tr("{apodo} te cuenta cómo acabó aquí. No te lo crees del todo.")]
        p.decir(hueco(random.choice(frases), apodo=x["apodo"], n=x["nombre"]), True)
        p.jus_sumar_confianza(x["id"], AJ.entero("charla_confianza"))
        p.son("afinidad_sube", cat="interfaz", vol=0.4)

    def favor():
        if not una_vez("favor"):
            return p.decir(tr("Hoy ya le has hecho un favor."), True)
        frases = x["favores"] or [tr("«Guárdame esto en tu celda un par de días. No preguntes»."), tr("«Pásale este papel a uno del comedor. Sin que te vea nadie»."
                                                                                                    )]
        pide = hueco(random.choice(frases), apodo=x["apodo"])

        def si():
            p.app.cerrar(f)
            if random.random() * 100 < AJ("favor_riesgo"):
                p.jus_conducta(-AJ("favor_conducta"))
                preso["incidente"] = p.dia
                p.son("timbre_carcel", cat="interfaz", vol=0.6)
                p.decir(AJ.frase("frases_favor_pillado"), True)
            else:
                n = p.jus_sumar_confianza(x["id"], AJ.entero("favor_confianza"))
                p.son("afinidad_sube", cat="interfaz", vol=0.4)
                p.decir(tr("Hecho. {apodo} te lo agradece con un gesto: ahora {c}.").format(apodo=x["apodo"], c=confianza_txt(n)), True)

        def no():
            p.app.cerrar(f)
            p.jus_sumar_confianza(x["id"], -AJ.entero("rechazo_confianza"))
            p.decir(tr("{apodo} se encoge de hombros: «Tú verás»."
                       ).format(apodo=x["apodo"]), True)
        f = Menu(p.app, tr("{apodo}: {pide}").format(apodo=x["apodo"], pide=pide), [
            Opcion(tr("Hacerle el favor"), si, ayuda=tr("Sube su confianza en ti. Si te pilla un funcionario, baja tu conducta.")),
            Opcion(tr("No: mejor no meterte en líos"), no, ayuda=tr("No pasa nada, pero se fía un poco menos de ti."))])
        p.app.abrir(f)

    def banda():
        b = J.banda_def(x["banda"])
        if p.jus_confianza(x["id"]) < AJ("banda_confianza"):
            p.app.son("error")
            return p.decir(tr("{apodo} no se fía todavía de ti lo bastante como para meterte en {b}.").format(apodo=x["apodo"], b=b["nombre"]), True)
        preso["banda"] = b["id"]
        p.j.stats["bandas_carcel"] = p.j.stats.get("bandas_carcel", 0) + 1
        p.son("pareja", cat="interfaz", vol=0.4)
        p.decir(AJ.frase("frases_banda", n=x["apodo"], banda=b["nombre"]) + (" " + b["desc"] if b["desc"] else ""), True)
        m.refrescar(False)

    def fugarse():
        plan = next((pl for pl in J.PLANES if pl["preso"] == x["id"]), None) or (J.PLANES[0] if J.PLANES else None)
        if plan is None:
            return p.decir(tr("{apodo} no tiene ningún plan.").format(apodo=x["apodo"]), True)

        def si():
            p.app.cerrar(f)
            fuga(p, plan, x)
        f = Menu(p.app, tr("{apodo} baja la voz: {plan}. {desc}").format(apodo=x["apodo"], plan=plan["nombre"], desc=plan["desc"]), [
            Opcion(tr("Intentarlo esta noche"), si, ayuda=tr("Si sale bien, estás fuera, con la búsqueda muy alta y fugad[o|a] hasta que te cojan. Si sale mal, aislamiento, toda la conducta perdida y {d} más de condena.").format(
                d=dias_txt(AJ.entero("fuga_dias_extra")))),
            Opcion(tr("No: ahora no"), lambda: p.app.cerrar(f), ayuda=tr("El plan seguirá ahí."))])
        p.app.abrir(f)

    def contacto():
        if x["id"] not in d["contactos"]:
            d["contactos"].append(x["id"])
        p.decir(tr("{apodo} te da un número y un nombre de bar: «Cuando salgas, búscame. Habrá trabajo»."
                   ).format(apodo=x["apodo"]), True)
        m.refrescar(False)

    def ops():
        n = p.jus_confianza(x["id"])
        lista = [Opcion(tr("Charlar un rato"), charlar, ayuda=tr("Una vez al día. Se va ganando su confianza.")),
                 Opcion(tr("Ofrecerte para un favor"), favor, ayuda=tr("Una vez al día. Gana mucha confianza, pero tiene su riesgo."))]
        b = J.banda_def(x["banda"])
        if b and not preso.get("banda"):
            lista.append(Opcion(tr("Pedirle entrar en {b}").format(b=b["nombre"]), banda,
                                ayuda=tr("Hace falta que se fíe de ti. Con banda te cubren en las peleas, pero los rivales te buscan más.") + (" " + b["desc"] if b["desc"] else "")))
        if x["oficio"] == "fuga" and n >= AJ("fuga_confianza") and J.PLANES:
            lista.append(Opcion(tr("Hablar del plan para salir de aquí"), fugarse, ayuda=tr("Solo te lo cuenta porque se fía de ti.")))
        if x["oficio"] in ("encargos", "banda") and n >= AJ("contacto_confianza"):
            lista.append(Opcion(tr("Ya tenéis el contacto para cuando salgas") if x["id"] in d["contactos"] else tr("Quedar en buscaros cuando salgas"), contacto,
                                ayuda=tr("Fuera, te pasará encargos.") if x["oficio"] == "encargos" else tr("Fuera, entraría en tu banda.")))
        lista.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
        return lista
    m = Menu(p.app, tr("Hablas con {nombre}, {apodo}. {c}").format(nombre=x["nombre"], apodo=x["apodo"], c=_may(confianza_txt(p.jus_confianza(x["id"])))), ops)
    p.app.abrir(m)


def companeros(p):
    gente = p.jus_presos_modulo()
    preso = p.jus_preso() or {}

    def ops():
        lista = []
        for x in gente:
            t = _ficha(p, x)
            if x["id"] == preso.get("celda"):
                t = tr("Tu compañero de celda: ") + t
            lista.append(Opcion(t, ayuda=x["desc"] or None))
        return lista
    p.app.abrir(Menu(p.app, tr("Tus compañeros del módulo"), ops, intro=tr("F1 dice cómo es cada uno")))


# ---------------------------------------------------------------------- una pelea
def pelea(p, x):
    preso = p.jus_preso()
    estado = {"puntos": 0, "hecho": False}
    e = Escena(p, tr("Pelea en el patio"))
    e.frase(0.5, tr("la provocación"), "frases_pelea_provoca", son="grito", vol=0.6, n=x["apodo"])
    golpes = ("golpear", "cubrirte", "agarrar")
    gana = {"golpear": "agarrar", "agarrar": "cubrirte", "cubrirte": "golpear"}
    textos = {"golpear": tr("Golpear"), "cubrirte": tr("Cubrirte"), "agarrar": tr("Agarrarle")}
    dice_el = {"golpear": tr("{n} lanza el puño."), "cubrirte": tr("{n} se cubre la cara."), "agarrar": tr("{n} se te echa encima para agarrarte.")}

    def asalto(k):
        def f():
            e.elegir(tr("Asalto {k} de 3. ¿Qué haces?").format(k=k), [
                (textos[g], {"golpear": tr("Gana a agarrar; pierde contra cubrirse."), "cubrirte": tr("Gana a golpear; pierde contra agarrar."),
                             "agarrar": tr("Gana a cubrirse; pierde contra golpear.")}[g], (lambda g=g: _choque(g))) for g in golpes])

        def _choque(g):
            otro = random.choice(golpes)
            t = hueco(dice_el[otro], n=x["apodo"]) + " "
            if gana[g] == otro:
                estado["puntos"] += 1
                e.son("golpe", vol=0.8)
                t += tr("Aciertas.")
            elif gana[otro] == g:
                estado["puntos"] -= 1
                e.son("golpe", vol=0.6)
                t += tr("Te alcanza.")
            else:
                e.son("golpe_aire", vol=0.6)
                t += tr("Nadie gana el asalto.")
            e.decir(t)
        return f

    def responder():
        def plantar():
            estado["hecho"] = True
            for k in (1, 2, 3):
                e.paso(_seg("corto"), tr("la pelea"), asalto(k))
            e.paso(_seg("corto"), tr("el final"), final)

        def avisar():
            p.jus_conducta(AJ("aviso_conducta"))
            for y in presentes(p):
                p.jus_sumar_confianza(y["id"], -AJ.entero("aviso_confianza"))
            e.son("timbre_carcel", vol=0.6)
            e.decir(AJ.frase("frases_aviso_funcionario", n=x["apodo"]))

        def apartarte():
            p.cambiar_animo(-AJ("pelea_animo") / 2)
            e.decir(AJ.frase("frases_apartarte", n=x["apodo"]))
        from . import duelos
        ops = [
            (tr("Plantar cara"), tr("Tres asaltos. Si ganas, te respetan; pelear baja la conducta, y si te pillan, aislamiento."), plantar),
            (tr("Llamar al funcionario"), tr("Sube tu conducta, pero los del patio se fían menos de ti."), avisar),
            (tr("Apartarte sin decir nada"), tr("Te ahorras el lío y pierdes algo de ánimo."), apartarte)]
        if duelos.activo(p):                                     # sacar el pincho: un duelo a navaja por oído decide la pelea (duelos.py, 1.8.3)
            ops.insert(1, (tr("Sacar el pincho"), tr("Un duelo a navaja por oído: para por el lado del acero y ataca por el hueco. Gana o pierde la pelea entera."),
                           lambda: duelos.carcel(p, e, x, estado, final, _seg("corto"))))
        e.elegir(tr("¿Qué haces?"), ops)
    e.paso(_seg("corto"), tr("la provocación"), responder)

    def final():
        ayuda = AJ("pelea_ayuda_banda") / 100.0 if preso.get("banda") else 0.0
        gano = estado["puntos"] > 0 or (estado["puntos"] == 0 and random.random() < 0.5 + ayuda)
        p.j.stats["peleas_carcel"] = p.j.stats.get("peleas_carcel", 0) + 1
        if gano:
            p.j.stats["peleas_carcel_ganadas"] = p.j.stats.get("peleas_carcel_ganadas", 0) + 1
            p.cambiar_animo(AJ("pelea_animo"))
            p.cambiar_reputacion(1)
            e.decir(AJ.frase("frases_pelea_gana", n=x["apodo"]))
        else:
            p.j.salud = max(5.0, p.j.salud - AJ("pelea_dano"))
            p.cambiar_animo(-AJ("pelea_animo"))
            e.decir(AJ.frase("frases_pelea_pierde", n=x["apodo"]))
        p.jus_conducta(-AJ("pelea_conducta"))
        preso["incidente"] = p.dia
        e.son("timbre_carcel", vol=0.7)
        texto = AJ.frase("frases_pelea_funcionarios")
        if random.random() * 100 < AJ("pelea_pillado"):
            preso["aislado"] = p.dia + AJ.entero("aislamiento_dias")
            texto += " " + AJ.frase("frases_aislamiento", dias=dias_txt(AJ.entero("aislamiento_dias")))
        e.final = texto
    p.app.abrir(e)


# ---------------------------------------------------------------------- el comedor, el taller, las visitas y la celda
def comedor(p):
    if not _esperar(p, "comedor", tr("El comedor")):
        return
    p.son("comedor_carcel", cat="interfaz", vol=0.6)
    p.ha_comido(60.0)
    p.ha_bebido(60.0)
    preso = p.jus_preso()
    hoy = f"comedor:{p.jus_hora()}"
    if preso["hoy"].get(hoy) != p.dia:
        preso["hoy"][hoy] = p.dia
        p.cambiar_animo(AJ("comedor_animo"))
    texto = AJ.frase("frases_comedor")
    p.pasar_horas(AJ("comedor_horas"))
    gente = [x for x in presentes(p) if x["id"] != preso.get("celda")]
    if gente and random.random() < 0.3:
        x = random.choice(gente)

        def dar():
            p.app.cerrar(m)
            p.jus_sumar_confianza(x["id"], 3)
            p.decir(tr("Le pasas el flan. {apodo} sonríe por primera vez: «Te debo una»."
                       ).format(apodo=x["apodo"]), True)
            _tras(p)

        def no():
            p.app.cerrar(m)
            p.decir(tr("Te lo comes tú. {apodo} no dice nada.").format(apodo=x["apodo"]), True)
            _tras(p)
        m = Menu(p.app, texto + " " + AJ.frase("frases_comedor_postre", n=x["apodo"]), [
            Opcion(tr("Darle el postre"), dar, ayuda=tr("Se fía un poco más de ti.")),
            Opcion(tr("No: te lo comes tú"), no)])
        p.app.abrir(m)
        return
    p.decir(texto, True)
    _tras(p)


def taller(p):
    if _aislado(p):
        return
    preso = p.jus_preso()
    if int(preso.get("taller_dia", -1)) == p.dia:
        return p.decir(tr("Hoy ya has trabajado en el taller. Vuelve mañana."), True)
    if not _esperar(p, "taller", tr("El taller")):
        return
    p.son("taller_carcel", cat="interfaz", vol=0.6)
    texto = AJ.frase("frases_taller")
    _trabajar(p, preso)
    texto += " " + AJ.frase("frases_taller_paga", euros=euros_txt(AJ.entero("taller_paga")))
    if int(preso["taller_dias"]) == AJ.entero("taller_certificado"):
        texto += " " + AJ.frase("frases_certificado")
        p.son("diploma", cat="interfaz")
    p.pasar_horas(AJ("taller_horas"))
    p.decir(texto + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)
    _tras(p)


def _trabajar(p, preso):
    preso["taller_dia"] = p.dia
    preso["taller_dias"] = int(preso.get("taller_dias", 0)) + 1
    preso["peculio"] = int(preso.get("peculio", 0)) + AJ.entero("taller_paga")
    p.jus_conducta(AJ("taller_conducta"))
    p.j.stats["taller_carcel"] = p.j.stats.get("taller_carcel", 0) + 1


def quien_visita(p, rng=random):
    """Quién viene hoy: tu pareja, alguna amistad de tu vida social y tu familia, cada uno si quiere venir."""
    from . import encuentros
    j = p.j
    vienen = []
    if j.pareja:
        pers = p.persona_social(j.pareja)
        if pers and rng.random() * 100 < AJ("visita_pct"):
            vienen.append(("pareja", pers["nombre"], j.pareja))
    amigos = []
    for pid, r in (j.relaciones.items() if isinstance(j.relaciones, dict) else ()):
        if pid == j.pareja or not isinstance(r, dict) or r.get("estado") == "ex" or r.get("afinidad", 0) < AJ("visita_afinidad_min"):
            continue
        pers = p.persona_social(pid)
        if pers and encuentros.sale_en_vida_social(p, pid):
            amigos.append((pers["nombre"], pid))
    if amigos and rng.random() * 100 < AJ("visita_pct"):
        n, pid = rng.choice(amigos)
        vienen.append(("amigo", n, pid))
    fam = [f for f in J.FAMILIAS if f["personaje"] == j.personaje] or [f for f in J.FAMILIAS if not f["personaje"]]
    if fam and rng.random() * 100 < AJ("visita_pct"):
        f = rng.choice(fam)
        vienen.append(("familia", f["nombre"], f))
    return vienen


def visitas(p):
    if _aislado(p):
        return
    preso = p.jus_preso()
    if not _esperar(p, "visitas", tr("El locutorio")):
        return
    if int(preso.get("visita", -1)) == p.dia:
        return p.decir(tr("Hoy ya has bajado al locutorio. Las visitas, el próximo día de visita."), True)
    preso["visita"] = p.dia
    vienen = quien_visita(p)
    e = Escena(p, tr("El locutorio"))
    e.frase(0.5, tr("el locutorio"), "frases_visita_entrada", son="locutorio")
    if not vienen:
        e.frase(_seg("medio"), tr("la espera"), "frases_visita_nadie")
        e.al_acabar = lambda: p.cambiar_animo(-3)
    for tipo, nombre, ref in vienen:
        def visita(tipo=tipo, nombre=nombre, ref=ref):
            if tipo == "familia":
                e.decir(hueco(random.choice(ref["frases"])) if ref["frases"] else AJ.frase("frases_visita_familia", n=nombre))
            else:
                e.decir(AJ.frase("frases_visita_pareja" if tipo == "pareja" else "frases_visita_amigo", n=nombre))

            def verdad():
                p.cambiar_animo(AJ("visita_animo"))
                if tipo != "familia":
                    p.sumar_afinidad(ref, AJ.entero("visita_afinidad"))
                e.decir(tr("Le cuentas cómo es esto de verdad. Al otro lado del cristal, {n} te escucha sin apartar la vista.").format(n=nombre))

            def bien():
                p.cambiar_animo(AJ("visita_animo") / 2)
                e.decir(tr("«Estoy bien, de verdad». {n} hace como que se lo cree.").format(n=nombre))
            e.elegir(tr("¿Qué le dices a {n}?").format(n=nombre), [
                (tr("Contarle cómo estás de verdad"), tr("Te sienta mejor, y os acerca."), verdad),
                (tr("Decirle que estás bien, para no preocuparle"), tr("Algo de ánimo, sin más."), bien)])
            if tipo == "familia" and AJ.entero("visita_dinero"):
                preso["peculio"] = int(preso.get("peculio", 0)) + AJ.entero("visita_dinero")
        e.paso(_seg("medio"), tr("la visita"), visita)
        if tipo == "familia" and AJ.entero("visita_dinero"):
            e.frase(_seg("corto"), tr("la visita"), "frases_visita_dinero", euros=euros_txt(AJ.entero("visita_dinero")))
    if vienen:
        p.j.stats["visitas_carcel"] = p.j.stats.get("visitas_carcel", 0) + len(vienen)

    def fin():
        p.pasar_horas(1)
        _tras(p)
    e.al_acabar = (lambda f=e.al_acabar: ((f() if f else None), fin()))
    e.al_salir = fin
    p.app.abrir(e)


def dormir(p):
    p.son("cancela_prision", cat="interfaz", vol=0.4)
    p.decir(AJ.frase("frases_dormir"))
    minuto = AJ.entero("despertar") * 60
    dias = 0 if p.reloj < minuto else 1
    falta = dias * 1440 + minuto - p.reloj
    p.pasar_horas(falta / 60.0, dormir=True)
    if _tras(p):
        return
    p.son("timbre_carcel", cat="interfaz", vol=0.6)
    p.decir(AJ.frase("frases_despertar"), True)
    _hasta_lo_de_hoy(p)
    _tras(p)


def _hasta_lo_de_hoy(p):
    """Si hoy es el juicio o la salida, el reloj llega hasta su hora: así no se pasa de largo al dejar pasar los días."""
    preso = p.jus_preso()
    if not preso:
        return
    c = p.jus_causa()
    if preso.get("preventiva") and c and p.dia == c["juicio"]:
        p.jus_esperar_a(AJ.entero("juicio_hora") * 60)
    elif not preso.get("preventiva") and p.jus_salida_dia(preso) == p.dia:
        p.jus_esperar_a(AJ.entero("salida_hora") * 60)


def pasar_dias(p):
    preso = p.jus_preso()
    limite = tr("Hasta el juicio") if preso.get("preventiva") else tr("Hasta que salgas")

    def pasar(n):
        def f():
            p.app.cerrar(m)
            _pasar(p, n)
        return f
    m = Menu(p.app, tr("¿Cuánto tiempo dejas pasar?"), [
        Opcion(tr("Un día"), pasar(1), ayuda=tr("Hasta mañana a las ocho.")),
        Opcion(tr("Una semana"), pasar(7), ayuda=tr("Siete días seguidos de rutina. Se para antes si pasa algo.")),
        Opcion(limite, pasar(400), ayuda=tr("Se para antes si pasa algo.")),
        Opcion(tr("Volver"), lambda: p.app.cerrar(m))])
    p.app.abrir(m)


def _pasar(p, n):
    """Días tranquilos: el taller los de diario, el comedor a sus horas y nada más. Se para en cuanto pasa algo."""
    from .encuentros import dia_semana
    hechos, ganado = 0, 0
    p.son("pasan_horas", cat="interfaz")
    for _ in range(n):
        preso = p.jus_preso()
        if not preso:
            return
        if not p.jus_aislado() and dia_semana(p) + 1 not in (AJ.entero("visita_dia_a"), AJ.entero("visita_dia_b")) and int(preso.get("taller_dia", -1)) != p.dia:
            _trabajar(p, preso)
            ganado += AJ.entero("taller_paga")
        p.ha_comido(100.0)
        p.ha_bebido(100.0)
        minuto = AJ.entero("despertar") * 60
        p.pasar_horas((1440 + minuto - p.reloj) / 60.0 if p.reloj >= minuto else (minuto - p.reloj) / 60.0, dormir=True)
        hechos += 1
        _hasta_lo_de_hoy(p)
        if p.jus_revisar():
            return
    p.decir(tr("Pasan {dias} sin nada que contar: el taller, el comedor, el patio y la celda. Has ganado {euros} en el taller. ").format(dias=dias_txt(hechos), euros=euros_txt(ganado))
            + _estado_preso_txt(p), True)


# ---------------------------------------------------------------------- la fuga
def fuga(p, plan, x):
    estado = {"ok": True, "atras": False}
    e = Escena(p, tr("La fuga: {plan}").format(plan=plan["nombre"]))
    e.dice(0.5, tr("la noche"), tr("Esa noche no duermes. {apodo} da tres golpes en la pared: es la hora.").format(apodo=x["apodo"]), son="cancela_prision", vol=0.3)
    for k, paso in enumerate(plan["pasos"]):
        def momento(paso=paso, k=k):
            def opcion(o):
                def f():
                    if random.random() * 100 < o["riesgo"]:
                        estado["ok"] = False
                        e.son("alarma_fuga", vol=0.9)
                        e.decir(hueco(o["mal"]) if o["mal"] else AJ.frase("frases_fuga_alarma"))
                        e.pasos.clear()
                    else:
                        e.son("tunel_fuga", vol=0.6)
                        if o["bien"]:
                            e.decir(hueco(o["bien"]))
                return f

            def atras():
                estado["atras"] = True
                e.pasos.clear()
                p.jus_sumar_confianza(x["id"], -5)
                e.decir(tr("Te echas atrás y vuelves a la celda sin hacer ruido. {apodo} no te lo perdonará fácil.").format(apodo=x["apodo"]))
            ops = [(hueco(o["texto"]), tr("Riesgo: {r} por ciento.").format(r=int(o["riesgo"])), opcion(o)) for o in paso["opciones"]]
            ops.append((tr("Echarte atrás"), tr("Vuelves a la celda. No pasa nada, pero se fía menos de ti."), atras))
            e.elegir(hueco(paso["texto"], apodo=x["apodo"]), ops)
        e.paso(_seg("medio") if k else _seg("corto"), tr("paso {k} de {n}").format(k=k + 1, n=len(plan["pasos"])), momento)

    def fin():
        if estado["atras"]:
            return
        if estado["ok"]:
            _limpiar_pila(p, menos=e)
            p.jus_fuga_hecha()
            e.final = AJ.frase("frases_fuga_exito")
        else:
            p.jus_fuga_fallida()
            e.final = AJ.frase("frases_fuga_fracaso", dias=dias_txt(AJ.entero("fuga_dias_extra")))

    def salir():
        estado["atras"] = True
    e.al_acabar = fin
    e.al_salir = salir
    p.app.abrir(e)


# ====================================================================== fuera: los juzgados y el móvil
def menu_juzgado(p, l):
    """Los juzgados: entrar a tu juicio el día que toca, o entregarte si te buscan por no venir."""
    app = p.app
    if p.j.veh:
        app.decir(tr("{nombre}. Bájate del vehículo con F para entrar.").format(nombre=l.nombre), True)
        return None
    p.son("puerta_entrar", cat="interfaz", vol=0.6)

    def entrar():
        motivo, falta = p.jus_puede_juicio()
        if motivo:
            app.son("error")
            return app.decir(motivo, True)
        if falta > 0:
            p.decir(tr("Esperas en el pasillo, en un banco de madera, hasta que te llaman."))
            p.son("pasan_horas", cat="interfaz")
            p.pasar_horas(falta / 60.0)
        juicio(p)

    def entregarte():
        c = p.jus_causa()
        app.cerrar(m)
        p.limpiar_busqueda(hablar=False)
        c["situacion"] = "preventiva"
        c["juicio"] = p.dia + AJ.entero("rebelde_juicio_dias")
        p.decir(tr("Te presentas en el mostrador de los juzgados. Un agente te pone las esposas sin decir nada."), True)
        p.jus_ingresar(0, preventiva=True)

    def ops():
        c = p.jus_causa()
        lista = []
        if c and c.get("situacion") == "libertad":
            motivo, falta = p.jus_puede_juicio()
            lista.append(Opcion(tr("Entrar a tu juicio") + (tr(": te llaman a las {hora}").format(hora=p.jus_juicio_cuando(c)[1]) if not motivo and falta > 0 else ""), entrar,
                                ayuda=motivo or tr("La acusación, las pruebas, los testigos, tu abogado, cómo te declaras y la sentencia. Se vive por partes, como la misa.")))
        if c and c.get("situacion") == "rebelde":
            lista.append(Opcion(tr("Entregarte en los juzgados"), entregarte,
                                ayuda=tr("Se acaba la orden de busca: esperas el juicio en prisión provisional, mañana mismo.")))
        lista.append(Opcion(tr("Tu causa. ") + p.jus_estado_txt(), lambda: menu_causa(p), ayuda=tr("Los cargos, tu abogado, los testigos y lo que te pide la fiscal.")))
        if not c:
            lista.append(Opcion(tr("Aquí se celebran los juicios de la comarca. Hoy no tienes nada pendiente"), ayuda=tr("Si te detienen con búsqueda alta, aquí será tu juicio.")))
        lista.append(Opcion(tr("Salir"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("{nombre}: los juzgados").format(nombre=l.nombre), ops)
    app.abrir(m)
    return m


def menu_causa(p):
    """Desde el móvil (Vida, reputación y consecuencias) o en los juzgados: tu causa, tu abogado, los testigos y los contactos."""
    app = p.app
    d = p.jus()

    def gps():
        z, l = p.jus_juzgado()
        if l is None:
            return
        while app.pila and app.pila[-1] is not p:
            app.cerrar(app.pila[-1])
        p.gps_a_lugar(l)

    def entregarte():
        def si():
            while app.pila and app.pila[-1] is not p:
                app.cerrar(app.pila[-1])
            p.jus_entregarse()
        app.abrir(Menu(app, tr("¿Entregarte? Vuelves a Monteferro a cumplir lo que te quedaba, sin castigo por la fuga"), [
            Opcion(tr("No"), lambda: app.cerrar()), Opcion(tr("Sí, entregarte"), si, ayuda=tr("Se acaba la búsqueda y entras en la cárcel."))]))

    def ops():
        lista = [Opcion(p.jus_estado_txt, ayuda=tr("El juicio y la cárcel se activa en Opciones, en Vida, reputación y consecuencias. En un servidor en línea no hay."))]
        if not J.activo(p):
            return lista
        c = d.get("causa")
        if c:
            lista.append(Opcion(tr("Cargos: ") + lista_txt([x["t"] for x in c["cargos"]]), ayuda=tr("Lo que te imputan, sacado de lo que pasó: los delitos que te vieron, la búsqueda, las armas y lo que te requisaron.")))
            if c["pruebas"]:
                lista.append(Opcion(tr("Pruebas de la policía: {n}").format(n=len(c["pruebas"])), lambda: app.decir(" ".join(c["pruebas"]), True),
                                    ayuda=tr("Intro las lee. Cuantas más, menos probable es que te absuelvan.")))
            pide, conf = p.jus_pide(c)
            _p, conf = p.jus_pide(c, culpable=True)
            lista.append(Opcion(tr("La fiscal pide {d}; declarándote culpable, unos {c}. Si te declaras inocente, la absolución tiene un {a} por ciento").format(
                d=dias_txt(max(1, round(pide))), c=dias_txt(max(1, round(conf))), a=int(p.jus_absolucion(c))), ayuda=tr("Cambia con tu abogado y con lo que digan los testigos.")))
            if c["situacion"] in ("libertad", "guardia", "preventiva"):
                lista.append(Opcion(tr("Tu abogado: ") + p.jus_abogado_nombre(c), lambda: abogados(p), ayuda=tr("Intro para cambiarlo. Un abogado mejor rebaja la pena y ayuda a que te absuelvan.")))
            for t in c["testigos"]:
                lista.append(Opcion(tr("Testigo: {n}. {e}").format(n=t["n"], e=_estado_testigo(t)), (lambda t=t: testigo(p, t)),
                                    ayuda=tr("Lo que vio: {q}. En libertad puedes intentar comprarle o asustarle, con lo que arriesga.").format(q=t["que"])))
            if c["situacion"] in ("libertad", "rebelde"):
                lista.append(Opcion(tr("Marcar los juzgados en el GPS"), gps, ayuda=tr("Están en el Ayuntamiento de Puerto Bravo.")))
        if d.get("fugado"):
            lista.append(Opcion(tr("Entregarte a la policía"), entregarte, ayuda=tr("Vuelves a cumplir lo que te quedaba, sin los días de más que trae que te cojan.")))
        if d["contactos"]:
            lista.append(Opcion(tr("Tus contactos de la cárcel: {n}").format(n=len(d["contactos"])), lambda: contactos(p), ayuda=tr("Gente que conociste dentro y que te pasa encargos o entraría en tu banda.")))
        lista.append(Opcion(tr("Tu historial: {j} juicios, {c} condenas, {d} en prisión. Certificado del taller: {s}").format(
            j=p.j.stats.get("juicios", 0), c=d.get("condenas", 0), d=dias_txt(p.j.stats.get("dias_prision", 0)), s=tr("sí") if d.get("certificado") else tr("no")),
            ayuda=tr("Haber salido de la cárcel hace poco pesa en las entrevistas de trabajo; el certificado del taller lo compensa.")))
        return lista
    app.abrir(Menu(app, tr("El juicio y la cárcel"), ops))


def _estado_testigo(t):
    return {"firme": tr("Declarará contra ti"), "sobornado": tr("Le has comprado: dirá que no se acuerda"), "asustado": tr("Le has asustado: se retractará"),
            "denuncio": tr("Te denunció: declarará con más ganas")}.get(t.get("estado"), "")


def abogados(p):
    c = p.jus_causa()
    if c is None:
        return

    def elegir(fn):
        def f():
            p.app.cerrar(m)
            fn()
        return f
    ops = [Opcion(t, elegir(fn), ayuda=a) for t, a, fn in _ops_abogado(p, c, al_elegir=lambda: None)]
    ops.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
    m = Menu(p.app, tr("¿Quién te defiende? Ahora, {a}").format(a=p.jus_abogado_nombre(c)), ops, intro=tr("Lo que pagues ahora no se devuelve si cambias otra vez"))
    p.app.abrir(m)


def testigo(p, t):
    c = p.jus_causa()
    if c is None:
        return
    if c.get("situacion") != "libertad":
        p.app.son("error")
        return p.decir(tr("Solo en libertad, esperando juicio, puedes llegar a un testigo."), True)
    if t.get("estado") != "firme":
        return p.decir(_estado_testigo(t) + ".", True)
    precio = int(AJ("soborno_testigo") * max(1, int(c.get("nivel", 3))))

    def hacer(fn):
        def f():
            p.app.cerrar(m)
            texto = fn(t)
            if texto:
                p.decir(texto, True)
        return f
    m = Menu(p.app, tr("Testigo: {n}. Vio esto: {q}").format(n=t["n"], q=t["que"]), [
        Opcion(tr("Ofrecerle dinero para que no se acuerde: {euros}").format(euros=euros_txt(precio)), hacer(p.jus_sobornar),
               ayuda=tr("Si acepta, en el juicio dirá que no se acuerda. Hay un {r} por ciento de que vaya a la policía: un cargo más y te buscan.").format(r=int(AJ("soborno_pillado")))),
        Opcion(tr("Hacerle una visita para asustarle"), hacer(p.jus_intimidar),
               ayuda=tr("Hace falta fama en la calle. Si se asusta, se retracta; si no, te denuncia y te buscan. En el juicio pueden notarlo. Baja tu prestigio.")),
        Opcion(tr("Dejarlo estar"), lambda: p.app.cerrar(m))])
    p.app.abrir(m)


def contactos(p):
    d = p.jus()

    def ops():
        lista = []
        for ident in list(d["contactos"]):
            x = J.preso_def(ident)
            if not x:
                continue
            que = tr("tiene encargos") if x["oficio"] == "encargos" else tr("entraría en tu banda")
            from . import contactos_carcel                       # charlar, quedar, favores y soplos (1.8.3, con su opción)
            if contactos_carcel.activo(p):
                lista.append(Opcion(tr("{apodo}, {que}. {c}").format(apodo=x["apodo"], que=que, c=_may(confianza_txt(p.jus_confianza(x["id"])))),
                                    (lambda x=x: contactos_carcel.menu_contacto(p, x, _contacto)), ayuda=x["desc"] or None))
                continue
            lista.append(Opcion(tr("{apodo}, {que}").format(apodo=x["apodo"], que=que), (lambda x=x: _contacto(p, x)), ayuda=x["desc"] or None))
        lista.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
        return lista
    m = Menu(p.app, tr("Tus contactos de la cárcel"), ops)
    p.app.abrir(m)


def _contacto(p, x):
    app = p.app
    d = p.jus()
    if x["oficio"] == "banda":
        ok, texto = p.jus_contacto_banda(x["id"])
        if not ok:
            app.son("error")
        return p.decir(texto, True)
    if p.dia - int(d.get("encargo", -999)) < AJ("encargo_dias"):
        return p.decir(tr("{apodo} no tiene nada nuevo. Prueba dentro de unos días.").format(apodo=x["apodo"]), True)
    if p.mision or p.trabajo or getattr(p, "guerra", None):
        app.son("error")
        return p.decir(tr("Termina antes lo que tienes entre manos."), True)
    l, o = p.jus_contacto_encargo()
    if l is None or o is None:
        return p.decir(tr("Aquí no hay ninguna taberna donde veros. Busca una en una ciudad."), True)

    def aceptar():
        d["encargo"] = p.dia
        p.j.stats["encargos_carcel"] = p.j.stats.get("encargos_carcel", 0) + 1
        while app.pila and app.pila[-1] is not p:
            app.cerrar(app.pila[-1])
        p.decir(AJ.frase("frases_contacto_encargo", n=x["apodo"]))
        p.empezar_contrato_de(l, o)
    m = Menu(app, tr("{apodo}: {resumen} Paga {paga}.").format(apodo=x["apodo"], resumen=o["resumen"], paga=euros_txt(o["paga"])), [
        Opcion(tr("Aceptar el encargo"), aceptar, ayuda=tr("Es un contrato como los del tablón de la taberna: se cumple igual y se cobra igual.")),
        Opcion(tr("Ahora no"), lambda: app.cerrar(m))])
    app.abrir(m)
