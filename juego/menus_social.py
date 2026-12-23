"""Los menús de la calle entre jugadores en un servidor (1.8.3, social_red.py): las notas y los ecos de aquí, dejar una
nota, la lonja de encargos, el mercado negro con su boletín y el suceso de temporada. Se abren desde En línea, La calle,
y la lonja también desde los Servicios del móvil."""
from .i18n import tr, tr_servidor
from .menus import Menu, Opcion
from . import comunidad_red, encargos_red


def _numero(p, titulo, hecho, tope):
    from .menus_enlinea import _numero as numero
    numero(p.app, titulo, hecho, tope)


def menu(p):
    app = p.app
    p.so_enviar("info")                          # el suceso y los precios al día, por si han cambiado

    def ops():
        out = []
        if not p.social_activo():
            return [Opcion(tr("Este servidor ya no tiene la calle entre jugadores"), ayuda=tr("Lo ha quitado quien lo lleva, o te has desconectado."))]
        if p.so_info("notas") or p.so_info("ecos"):
            out.append(Opcion(tr("Notas y ecos de aquí cerca"), lambda: pedir_cerca(p), callado=True,
                              ayuda=tr("Las notas que han dejado otros jugadores y los ecos de los que han caído hace poco, cerca de ti, de la más cercana a la más lejana. "
                                       "Intro en una nota la valora como útil o no.")))
        if p.so_info("notas"):
            out.append(Opcion(tr("Dejar una nota aquí"), lambda: dejar_nota(p),
                              ayuda=tr("Eliges una frase de la lista, y si quieres otra, y la nota se queda donde estás. La oirá quien pase cerca. Caduca sola, "
                                       "y si otros la valoran mal, desaparece. Si dejas demasiadas, la más antigua deja sitio a la nueva.")))
        if p.sis.encargos_red.activo() and not p.so_info("lonja"):      # si hay lonja, están dentro de ella
            out.append(encargos_red.opcion(p))
        if p.so_info("lonja"):
            out.append(Opcion(tr("Lonja de encargos entre jugadores"), lambda: pedir_lonja(p), callado=True,
                              ayuda=tr("Pide objetos a otros jugadores dejando el dinero en depósito, o cumple lo que piden ellos y cobra. También en los Servicios del móvil.")))
        if p.so_info("boletin"):
            out.append(Opcion(tr("Mercado negro: precios y el último boletín"), lambda: mercado(p),
                              ayuda=tr("Lo que pagan hoy el desguace por un coche robado y las casas de empeños por lo robado, según lo que vendéis todos, y el último boletín.")))
        if p.so_info("temporada"):
            out.append(Opcion(lambda: tr("Suceso de temporada: ") + (tr_servidor(str((p.so_info("suceso") or {}).get("nombre", ""))) if p.so_info("suceso") else tr("ninguno")),
                              lambda: temporada(p),
                              ayuda=tr("El suceso que ha lanzado quien lleva el servidor: cuánto queda, cómo va y, si es un cargamento, dónde está.")))
        out.append(Opcion(tr("Comunidad del servidor"), lambda: comunidad_red.menu(p), callado=True,
                          ayuda=tr("Alianzas, la prensa de los jugadores, el fondo mutuo, padrinos, contratos con depósito, subastas y las normas del servidor.")))
        if not out:
            out.append(Opcion(tr("Quien lleva este servidor lo ha quitado todo"), ayuda=tr("Ni notas, ni ecos, ni lonja, ni boletín, ni sucesos de temporada.")))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return out
    m = Menu(app, tr("La calle"), ops, intro=tr("F1 explica cada opción"))
    app.abrir(m)


# ------------------------------------------------------------------ notas y ecos
def pedir_cerca(p):
    if p.so_enviar("cerca"):
        p.so()["esperando"] = "cerca"


def notas_cerca(p):
    app = p.app
    d = p.so()

    def ops():
        out = []
        for n in d["notas"]:
            out.append(Opcion(lambda n=n: _nota_txt(p, n), lambda n=n: valorar(p, n),
                              ayuda=tr("Intro para valorarla. Las notas mal valoradas por varios jugadores desaparecen.")))
        for e in d["ecos"]:
            out.append(Opcion(lambda e=e: p.so_eco_txt(e), ayuda=tr("Un eco: alguien cayó aquí hace poco. Se va en unos minutos.")))
        if not out:
            out.append(Opcion(tr("No hay notas ni ecos cerca"), ayuda=tr("Cuando alguien deje una nota o caiga por aquí, aparecerá en esta lista.")))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(mm)))
        return out
    mm = Menu(app, tr("Notas y ecos de aquí"), ops)
    app.abrir(mm)


def _nota_txt(p, n):
    import math
    from . import mundo as M
    texto = tr("Nota de {nombre}: {texto}").format(nombre=n.get("nombre", ""), texto=p._so_texto_nota(n))
    x, y = float(n.get("x", p.j.x)), float(n.get("y", p.j.y))
    dist = math.hypot(x - p.j.x, y - p.j.y)
    donde = tr("aquí mismo") if dist < 3 else tr("a {metros}, {direccion}").format(metros=M.metros(dist), direccion=p.direccion_txt(x, y))
    valor = int(n.get("valor", 0))
    extra = tr("tuya") if n.get("mia") else (tr("ya la has valorado") if n.get("votada") else "")
    partes = [texto]
    if donde:
        partes.append(donde)
    partes.append(tr("valoración {v}").format(v=("+%d" % valor) if valor > 0 else str(valor)))
    if extra:
        partes.append(extra)
    return ", ".join(partes)


def valorar(p, n):
    app = p.app
    if n.get("mia"):
        app.son("error")
        return app.decir(tr("Es tu nota: no la puedes valorar."), True)
    if n.get("votada"):
        app.son("error")
        return app.decir(tr("Esa nota ya la has valorado."), True)

    def votar(util):
        def f():
            app.cerrar(v)
            p.so_enviar("valorar", id=n.get("id"), util=util)
        return f
    v = Menu(app, tr("¿Te sirve esta nota?"), [Opcion(tr("Sí, es útil"), votar(True), callado=True, ayuda=tr("Le suma un punto. Las útiles se oyen aunque tengas puesto oír solo las valoradas.")),
                                               Opcion(tr("No, no sirve"), votar(False), callado=True, ayuda=tr("Le resta un punto. Con varios votos en contra, desaparece.")),
                                               Opcion(tr("Volver"), lambda: app.cerrar(v))])
    app.abrir(v)


def dejar_nota(p):
    from . import social_red as S
    app = p.app
    tope = max(1, int(p.so_info("aj", {}).get("frases_max", 2)))
    frases = [(x[0], x[1]) for x in (p.so_info("frases") or []) if isinstance(x, list) and len(x) == 2] or [(x["id"], x["texto"]) for x in S.FRASES]
    elegidas = []

    def dejar():
        app.cerrar(m)
        p.so_enviar("nota", f=list(elegidas))

    def elegir(ident):
        def f():
            if ident in elegidas:
                elegidas.remove(ident)
                app.decir(tr("Quitada."), True)
            elif len(elegidas) >= tope:
                app.son("error")
                return app.decir(tr("Una nota lleva como mucho {n} frases.").format(n=tope), True)
            else:
                elegidas.append(ident)
                if len(elegidas) >= tope:
                    return dejar()
                app.decir(tr("Añadida. Elige otra, o Dejar la nota así."), True)
            m.refrescar(False)
        return f

    def ops():
        out = [Opcion(lambda i=i, t=t: tr_servidor(t) + (tr(", elegida") if i in elegidas else ""), elegir(i),
                      ayuda=tr("Intro la añade a tu nota; otra vez, la quita.")) for i, t in frases]
        if elegidas:
            out.insert(0, Opcion(lambda: tr("Dejar la nota así: ") + ". ".join(tr_servidor(dict(frases).get(i, "")) for i in elegidas), dejar, callado=True,
                                 ayuda=tr("La nota se queda donde estás.")))
        out.append(Opcion(tr("Cancelar"), lambda: app.cerrar(m)))
        return out
    m = Menu(app, tr("Elige una frase para tu nota"), ops)
    app.abrir(m)


# ------------------------------------------------------------------ la lonja
def pedir_lonja(p):
    if p.so_enviar("lonja"):
        p.so()["esperando"] = "lonja"


def _encargo_txt(p, e):
    horas = max(1, int(e.get("queda_seg", 0)) // 3600)
    return tr("{quien}: {quedan} de {n} {articulo} a {precio} euros cada uno; caduca en {h} horas").format(
        quien=tr("Tu encargo") if e.get("mio") else e.get("nombre", ""), quedan=e.get("quedan", 0), n=e.get("n", 0), articulo=p.so_articulo_txt(e),
        precio=e.get("precio", 0), h=horas) + ("" if e.get("mio") else tr(". Tienes {t}").format(t=p.so_tengo(e.get("clase"), e.get("objeto"))))


def lonja(p):
    app = p.app
    d = p.so()

    def ops():
        out = [encargos_red.opcion(p),
               Opcion(tr("Pedir algo en la lonja"), lambda: pedir_articulo(p),
                      ayuda=tr("Eliges qué, cuántos y a qué precio cada uno. El servidor te cobra el total al momento y lo guarda en depósito: si nadie lo cumple a tiempo, o lo anulas, te lo devuelve."))]
        lista = d["lonja"]
        if lista is None:
            out.append(Opcion(tr("Este servidor no tiene lonja"), ayuda=tr("Lo ha quitado quien lo lleva.")))
        else:
            for e in lista:
                if e.get("mio"):
                    out.append(Opcion(lambda e=e: _encargo_txt(p, e), lambda e=e: anular(p, e),
                                      ayuda=tr("Intro para anularlo. Lo que quede en depósito vuelve a ti.")))
                else:
                    out.append(Opcion(lambda e=e: _encargo_txt(p, e), lambda e=e: cumplir(p, e),
                                      ayuda=tr("Intro para entregarle lo que pide. Cobras al momento, o al volver si llegas al tope de cobro por hora del servidor.")))
            if not lista:
                out.append(Opcion(tr("No hay ningún encargo en la lonja"), ayuda=tr("Cuando alguien pida algo, aparecerá aquí.")))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return out
    for x in reversed(app.pila):                 # si ya estaba abierta, se cambia por la nueva
        if getattr(x, "es_lonja", False):
            app.cerrar(x)
            break
    m = Menu(app, tr("Lonja de encargos"), ops, intro=tr("F1 explica cada opción"))
    m.es_lonja = True
    app.abrir(m)


def pedir_articulo(p):
    from . import social_red as S
    app = p.app
    arts = [a for a in (p.so_info("articulos") or []) if isinstance(a, dict)] or S.ARTICULOS

    def elegir(a):
        def f():
            app.cerrar(m)

            def cantidad(n):
                def precio(pr):
                    if not int(a.get("precio_min", 1)) <= pr <= int(a.get("precio_max", 1)):
                        app.son("error")
                        return app.decir(tr("El precio va de {a} a {b} euros.").format(a=a.get("precio_min"), b=a.get("precio_max")), True)
                    p.so_enviar("lonja_crear", art=a.get("id"), n=n, precio=pr)
                _numero(p, tr("Precio por cada uno, de {a} a {b} euros").format(a=a.get("precio_min"), b=a.get("precio_max")), precio, int(a.get("precio_max", 1)))
            _numero(p, tr("Cuántos, de 1 a {n}").format(n=a.get("cantidad_max")), cantidad, int(a.get("cantidad_max", 1)))
        return f
    m = Menu(app, tr("¿Qué pides?"), [Opcion(tr("{nombre}, de {a} a {b} euros cada uno; tienes {t}").format(
        nombre=tr_servidor(str(a.get("nombre", ""))), a=a.get("precio_min"), b=a.get("precio_max"), t=p.so_tengo(a.get("clase"), a.get("objeto"))), elegir(a),
        ayuda=tr("Luego dices cuántos y el precio de cada uno.")) for a in arts] + [Opcion(tr("Cancelar"), lambda: app.cerrar(m))])
    app.abrir(m)


def anular(p, e):
    app = p.app

    def si():
        app.cerrar(c)
        p.so_enviar("lonja_cancelar", id=e.get("id"))
    c = Menu(app, tr("¿Anular tu encargo?"), [Opcion(tr("No, dejarlo"), lambda: app.cerrar(c)),
                                              Opcion(tr("Sí, anularlo y recuperar el depósito"), si, callado=True,
                                              ayuda=tr("Anulas tu encargo en la lonja y te devuelven el depósito."))])
    app.abrir(c)


def cumplir(p, e):
    app = p.app
    tengo = p.so_tengo(e.get("clase"), e.get("objeto"))
    tope = min(tengo, int(e.get("quedan", 0)))
    if tope <= 0:
        app.son("error")
        return app.decir(tr("No tienes nada de lo que pide."), True)

    def hecho(n):
        p.so_lonja_cumplir(e, n)
    if tope == 1:
        return hecho(1)
    _numero(p, tr("Cuántos entregas, de 1 a {n}").format(n=tope), hecho, tope)


# ------------------------------------------------------------------ el mercado y la temporada
def mercado(p):
    app = p.app
    from . import social_red as S

    def ops():
        precios = p.so_info("precios") or {}
        out = []
        for x in (p.so_info("productos") or []):
            pct = int(round(float(precios.get(x.get("gancho"), 100))))
            out.append(Opcion(tr("{nombre}: se pagan al {pct} por ciento de lo normal").format(nombre=tr_servidor(str(x.get("nombre", ""))).capitalize(), pct=pct),
                              ayuda=tr("Sube cuando se vende poco y baja cuando todos venden lo mismo. Cambia cada lunes del juego.")))
        partes = p.so_info("boletin_partes") or []
        out.append(Opcion(tr("Escuchar el último boletín") if partes else tr("Todavía no ha habido boletín"),
                          (lambda: app.decir(p.so_boletin_txt(partes), True)) if partes else None,
                          ayuda=tr("El boletín se lee cada lunes del juego por la radio pirata.")))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return out
    m = Menu(app, tr("Mercado negro"), ops)
    app.abrir(m)


def temporada(p):
    app = p.app

    def ir():
        l = p.so_lugar_suceso()
        if l is None:
            app.son("error")
            return app.decir(tr("El cargamento no está en esta localidad."), True)
        p.gps_a_lugar(l)

    def ops():
        s = p.so_info("suceso")
        out = [Opcion(lambda: p.so_suceso_txt(), ayuda=tr("Cómo va el suceso. El resultado depende de lo que hagáis todos."))]
        if s and s.get("efecto") == "botin" and s.get("lugar") and not s.get("ganador"):
            out.append(Opcion(tr("Marcar el cargamento en el GPS"), ir, ayuda=tr("Solo si está en la localidad en la que estás.")))
            out.append(Opcion(tr("Interceptar el cargamento"), lambda: p.so_enviar("interceptar"), callado=True,
                              ayuda=tr("Tienes que estar a su lado. El primero que lo intercepta se lo queda, y el suceso acaba.")))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return out
    m = Menu(app, tr("Suceso de temporada"), ops)
    app.abrir(m)
