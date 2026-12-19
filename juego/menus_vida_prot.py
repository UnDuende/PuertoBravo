"""Las pantallas de la vida del protagonista (issue 60, versión 1.8.2): la peluquería, el centro de estética (1.8.3:
depilación, uñas y maquillaje, para cualquier protagonista) y el estudio de tatuajes, el salón
y el baño de casa, la tele por canales, la consola y sus dos juegos de oído, el móvil (tu aspecto, la red social El
Muelle, la aplicación Brava Cita y tus protagonistas) y lo que se habla con otro de tus protagonistas en la calle.

Lo que pasa con tiempo (un corte de pelo, un tatuaje, el informativo, el concurso, una película, un trabajo a dos) es
una Escena (ciudad_viva.py): Intro adelanta, N repite, Tabulador dice el momento, F1 las teclas y Escape sale. Los
juegos de la consola tienen sus teclas (ayuda.TECLAS_CONSOLA). La lógica está en vida_protagonista.py.
"""
from .i18n import tr
from .formato import euros as _euros
import random

import pygame

from . import aspecto_gente
from . import vida_protagonista as V
from .ciudad_viva import Escena
from .menus import EntradaTexto, Menu, Opcion
from .vida_protagonista import AJ

INTRO = (pygame.K_RETURN, pygame.K_KP_ENTER)


def _efecto_txt(cosa):
    """Lo que suma o resta una cosa de tu aspecto, dicho para la ayuda."""
    partes = []
    c, e = int(V._num(cosa.get("calle"), 0)), int(V._num(cosa.get("entrevista"), 0))
    if c > 0:
        partes.append(tr("En la calle impone y suma respeto."))
    elif c < 0:
        partes.append(tr("En la calle resta respeto."))
    if e > 0:
        partes.append(tr("En una entrevista de trabajo da buena impresión."))
    elif e < 0:
        partes.append(tr("En una entrevista de trabajo puede echar para atrás."))
    est = V.estilos().get(cosa.get("estilo"))
    if est:
        partes.append(tr("Estilo {e}: a quien le guste ese estilo, le encantará.").format(e=est))
    return " ".join(partes)


def _companero(p, lugar):
    """Quien está contigo en casa: tu pareja si vivís juntos y está, o quien te acompaña. La persona, o None."""
    try:
        if p.acompanante and p.acompanante.get("pid"):
            return p.persona_social(p.acompanante["pid"])
        pers = p.conviviente()
        if pers is not None and p.casa_comun() is not None and p.casa_comun().id == lugar.id and p.pareja_en_casa():
            return pers
    except Exception:
        return None
    return None


def _una_vez(p, que):
    """¿Es la primera vez hoy? Lo que sube el ánimo, una vez al día por cosa."""
    t = p.vp()["tele"]
    if t.get(que) == p.dia:
        return False
    t[que] = p.dia
    return True


# ====================================================================== la peluquería y el estudio de tatuajes
def opciones_lugar(p, l, menu):
    """Lo que añade un lugar con estudio de imagen a su menú: la peluquería, la barbería, los tatuajes y el láser."""
    if menu is None or not p.vp_aspecto_activo():
        return
    ests = V.estudio_de(p, l)
    if not ests:
        return
    ops = []
    for e in ests:
        serv = [s for s in (e.get("servicios") or []) if s in V.TIPOS_SERVICIO]
        nombre = e.get("nombre") or l.nombre
        if "pelo" in serv or "barba" in serv:
            ops.append(Opcion(tr("{n}: cortarte el pelo, peinarte{b}").format(n=nombre, b=tr(" o arreglarte la barba") if "barba" in serv and p.vp_puede_barba() else ""),
                              lambda e=e: menu_peluqueria(p, l, e), ayuda=e.get("desc") or tr("Cortes de pelo y barbas con su precio y su estilo. La gente lo nota.")))
        if "estetica" in serv and tipos_estetica(e):
            ops.append(Opcion(tr("{n}: estética, {que}").format(n=nombre, que=_tipos_txt(tipos_estetica(e))), lambda e=e: menu_estetica(p, l, e),
                              ayuda=tr("Depilación, uñas y maquillaje, para quien quiera, con su precio y su estilo. Como la barba, el vello vuelve y las uñas se estropean con los días; "
                                       "el maquillaje dura el día. La gente lo nota, y cuenta en la calle y en una entrevista de trabajo.")))
        if "tatuaje" in serv:
            ops.append(Opcion(tr("{n}: hacerte un tatuaje").format(n=nombre), lambda e=e: menu_tatuajes(p, l, e),
                              ayuda=e.get("desc") or tr("Un tatuaje en la zona que elijas. Es para siempre, salvo con láser, y según la zona duele más o menos.")))
        if "laser" in serv:
            ops.append(Opcion(tr("{n}: quitarte un tatuaje con láser").format(n=nombre), lambda e=e: menu_laser(p, l, e),
                              ayuda=tr("Borra un tatuaje que ya no quieres. Es caro y escuece.")))
    pos = max(0, len(menu.opciones) - 1)
    menu.opciones[pos:pos] = ops


def menu_peluqueria(p, l, est):
    app = p.app
    serv = est.get("servicios") or []

    def elegir(lista, tipo):
        def abrir():
            def hacer(cosa):
                def f():
                    app.cerrar(m)
                    sesion_pelo(p, l, est, cosa, tipo)
                return f
            actual = p.vp()["pelo" if tipo == "pelo" else "barba"]
            ops = [Opcion(tr("{n}: {euros}").format(n=c["nombre"], euros=_euros(V.precio_de(c, est))) + (tr(", el que llevas") if c["id"] == actual else ""), hacer(c),
                          ayuda=(c.get("desc", "") + " " + _efecto_txt(c)).strip()) for c in lista]
            m = Menu(app, tr("¿Qué te hacemos?") if tipo == "pelo" else tr("¿Cómo dejamos la barba?"), ops,
                     intro=tr("F1 dice cómo queda y qué efecto tiene. Tienes {d} euros").format(d=p.j.dinero))
            app.abrir(m)
        return abrir
    ops = []
    if "pelo" in serv and V.PEINADOS:
        ops.append(Opcion(tr("Cortarte el pelo"), elegir(V.PEINADOS, "pelo"), ayuda=tr("Cada corte dura unas semanas; luego el pelo crece y pide un repaso.")))
    if "pelo" in serv:
        ops += p.sis.peinado.opciones_peluqueria(Opcion, est, est.get("nombre") or l.nombre)      # lavar y peinar, y un repaso al corte de siempre (peinado.py)
    if "barba" in serv and p.vp_puede_barba() and V.BARBAS:
        ops.append(Opcion(tr("Arreglarte la barba"), elegir(V.BARBAS, "barba"), ayuda=tr("Un afeitado, una barba corta, una perilla... La barba también crece: en casa te afeitas gratis.")))
    ops.append(Opcion(lambda: tr("Cómo vas ahora: ") + p.vp_aspecto_txt(), ayuda=tr("Tu pelo, tu barba, tus tatuajes y, si está activado, tu cuerpo.")))
    m = Menu(app, lambda: tr("{n}. Tienes {d} euros").format(n=est.get("nombre") or l.nombre, d=p.j.dinero), ops)
    app.abrir(m)


def sesion_pelo(p, l, est, cosa, tipo):
    precio = V.precio_de(cosa, est)
    if not p.pagar(precio):
        return
    hecho = {"ya": False}

    def fin(a_medias=False):
        if hecho["ya"]:
            return
        hecho["ya"] = True
        if tipo == "pelo":
            p.vp_cortar_pelo(cosa)
            if a_medias:
                p.vp()["pelo_dia"] = p.dia - int(V._num(cosa.get("dura"), AJ("pelo_dura")))
        else:
            p.vp_arreglar_barba(cosa)
        p.pasar_horas(0.5 * (0.5 if a_medias else 1.0))
        p.cambiar_animo(2)
    c = Escena(p, tr("En el sillón de {n}").format(n=est.get("nombre") or l.nombre), al_acabar=fin)
    c.al_salir = lambda: (fin(True), setattr(c, "final", tr("Te levantas antes de que acabe: el corte se queda a medio repasar.")))
    c.paso(0.3, tr("te sientas"), lambda: (c.son("puerta_entrar", vol=0.4), c.decir(tr("Te sientas en el sillón y te ponen la capa. Pides: {c}.").format(c=cosa["nombre"].lower()))))
    if cosa.get("maquinilla") or tipo == "barba":
        c.paso(AJ("seg_corto"), tr("la maquinilla"), lambda: (c.son("maquinilla_pelo"), c.decir(tr("Zumba la maquinilla, despacio, de abajo arriba."))))
    if tipo == "pelo":
        c.paso(AJ("seg_medio"), tr("las tijeras"), lambda: (c.son("tijeras_pelo"), c.decir(tr("Las tijeras van y vienen junto a tu oreja. Cae pelo sobre la capa."))))
    chisme = p.ru_contexto("frases_peluquero")                   # el cotilleo de la peluquería (rumores.py)
    if chisme:
        c.paso(AJ("seg_corto"), tr("el cotilleo"), lambda: (c.son("murmullo", vol=0.5), c.decir(chisme)))
    c.paso(AJ("seg_corto"), tr("el espejo"), lambda: c.decir(tr("Te ponen el espejo detrás para que lo veas. {d}").format(d=cosa.get("desc", "")).strip()))
    c.final = lambda: tr("Listo: {c}. Pagas {e}. {a}").format(c=cosa["nombre"].lower(), e=_euros(precio), a=_efecto_txt(cosa)).strip()
    p.app.abrir(c)


# ====================================================================== el centro de estética (1.8.3)
_NOMBRE_TIPO = {"depilacion": tr("depilación"), "unas": tr("uñas"), "maquillaje": tr("maquillaje")}
_SONIDO_TIPO = {"depilacion": "depilacion_cera", "unas": "lima_unas", "maquillaje": "maquillaje_brocha"}


def tipos_estetica(est):
    """Los tipos de estética de un estudio que tienen algo que hacer allí: los que dice el estudio, o todos."""
    pedidos = [t for t in (est.get("cuidados") or V.TIPOS_CUIDADO) if t in V.TIPOS_CUIDADO]
    return [t for t in pedidos if V.cuidados_de(t, "salon")]


def _tipos_txt(tipos):
    nombres = [_NOMBRE_TIPO.get(t, t) for t in tipos]
    return nombres[0] if len(nombres) == 1 else ", ".join(nombres[:-1]) + tr(" y ") + nombres[-1]


def _cuidado_txt(p, cu, est=None):
    actual = p.vp_cuidado(cu["tipo"])
    precio = tr("gratis") if est is None else _euros(V.precio_de(cu, est))
    return tr("{n}: {euros}").format(n=cu["nombre"], euros=precio) + (tr(", lo que llevas") if actual is cu and p.vp_cuidado_fase(cu["tipo"]) < 2 else "")


def _cuidado_ayuda(cu):
    dura = V._num(cu.get("dura"), AJ("cuidado_dura"))
    cuanto = tr("Dura el día.") if dura < 1 else tr("Dura unos {d} días; luego pide un repaso.").format(d=int(dura))
    return " ".join(x for x in (cu.get("desc", ""), cuanto, _efecto_txt(cu)) if x).strip()


def menu_estetica(p, l, est):
    app = p.app

    def elegir(tipo):
        def abrir():
            def hacer(cu):
                def f():
                    app.cerrar(m)
                    sesion_cuidado(p, l, est, cu)
                return f
            ops = [Opcion(_cuidado_txt(p, cu, est), hacer(cu), ayuda=_cuidado_ayuda(cu)) for cu in V.cuidados_de(tipo, "salon")]
            m = Menu(app, {"depilacion": tr("¿Qué depilamos?"), "unas": tr("¿Cómo te hacemos las uñas?"), "maquillaje": tr("¿Qué maquillaje te ponemos?")}.get(tipo, tipo),
                     ops, intro=tr("F1 dice cómo queda, cuánto dura y qué efecto tiene. Tienes {d} euros").format(d=p.j.dinero))
            app.abrir(m)
        return abrir
    ayudas = {"depilacion": tr("Con cera, con hilo o con láser, para quien quiera. El vello vuelve con los días, como crece la barba: en casa te depilas gratis."),
              "unas": tr("Una manicura, uñas de gel o pintadas. Con los días el esmalte se salta y se nota: en casa te las arreglas gratis."),
              "maquillaje": tr("Para el día o para la noche. Dura lo que queda del día; en casa también te maquillas, gratis.")}
    ops = [Opcion({"depilacion": tr("Depilarte"), "unas": tr("Hacerte las uñas"), "maquillaje": tr("Maquillarte")}[t], elegir(t), ayuda=ayudas[t]) for t in tipos_estetica(est)]
    ops.append(Opcion(lambda: tr("Cómo vas ahora: ") + p.vp_aspecto_txt(), ayuda=tr("Tu pelo, tu barba si la tienes, la estética, tus tatuajes y, si está activado, tu cuerpo.")))
    m = Menu(app, lambda: tr("{n}. Tienes {d} euros").format(n=est.get("nombre") or l.nombre, d=p.j.dinero), ops)
    app.abrir(m)


def sesion_cuidado(p, l, est, cu):
    """En el sillón del centro de estética: una escena corta, como el corte de pelo."""
    precio = V.precio_de(cu, est)
    if not p.pagar(precio):
        return
    hecho = {"ya": False}
    tipo = cu["tipo"]

    def fin(a_medias=False):
        if hecho["ya"]:
            return
        hecho["ya"] = True
        p.vp_hacer_cuidado(cu)
        if a_medias:                                             # lo que se deja a medias dura la mitad
            p.vp()["cuidados"][tipo]["dia"] = p.dia - int(V._num(cu.get("dura"), AJ("cuidado_dura")) // 2)
        p.pasar_horas(0.5 * (0.5 if a_medias else 1.0))
        p.cambiar_animo(2)
    c = Escena(p, tr("En el sillón de {n}").format(n=est.get("nombre") or l.nombre), al_acabar=fin)
    c.al_salir = lambda: (fin(True), setattr(c, "final", tr("Te levantas antes de que acabe: se queda a medias y durará menos.")))
    c.paso(0.3, tr("te sientas"), lambda: (c.son("puerta_entrar", vol=0.4), c.decir(tr("Te sientas en el sillón. Pides: {c}.").format(c=cu["nombre"].lower()))))
    textos = {"depilacion": (tr("la cera"), tr("Cera tibia, una tira de tela y un tirón seco. Otro. Escuece un segundo y se pasa.")),
              "unas": (tr("la lima"), tr("La lima va y viene, luego el pincel: una capa, se seca, otra capa.")),
              "maquillaje": (tr("la brocha"), tr("Una brocha suave por la cara, el lápiz en los ojos y un toque de color en los labios."))}
    momento, texto = textos.get(tipo, (tr("el trabajo"), ""))
    c.paso(AJ("seg_medio"), momento, lambda: (c.son(_SONIDO_TIPO.get(tipo, "lima_unas")), c.decir(texto)))
    c.paso(AJ("seg_corto"), tr("el espejo"), lambda: c.decir(tr("Te ponen el espejo delante para que lo veas. {d}").format(d=cu.get("desc", "")).strip()))
    c.final = lambda: tr("Listo: {c}. Pagas {e}. {a}").format(c=cu["nombre"].lower(), e=_euros(precio), a=_efecto_txt(cu)).strip()
    p.app.abrir(c)


def menu_cuidados_casa(p):
    """En el baño de casa: depilarte, arreglarte las uñas o maquillarte, gratis."""
    app = p.app

    def hacer(cu):
        def f():
            app.cerrar(m)
            app.decir(p.vp_cuidado_en_casa(cu), True)
        return f
    ops = [Opcion(_cuidado_txt(p, cu), hacer(cu), ayuda=_cuidado_ayuda(cu)) for t in V.TIPOS_CUIDADO for cu in V.cuidados_de(t, "casa")]
    m = Menu(app, tr("Depilarte, arreglarte las uñas o maquillarte"), ops, intro=tr("En casa es gratis. F1 dice cuánto dura y qué efecto tiene"))
    app.abrir(m)


def menu_tatuajes(p, l, est):
    app = p.app
    if not V.TATUAJES or not V.ZONAS:
        app.decir(tr("Hoy el estudio no tiene diseños."), True)
        return

    def zona_para(ta):
        def abrir():
            medias = {(t.get("t"), t.get("z")) for t in p.vp()["tatuajes"] if isinstance(t, dict) and t.get("medias")}
            libres = [z for z in V.ZONAS if z in p.vp_zonas_libres() or (ta["id"], z["id"]) in medias]

            def hacer(z):
                def f():
                    app.cerrar(mz)
                    app.cerrar(mt)
                    sesion_tatuaje(p, l, est, ta, z, terminar=(ta["id"], z["id"]) in medias)
                return f
            if not libres:
                app.son("error")
                app.decir(tr("No te queda ninguna zona libre para un tatuaje."), True)
                return
            ops = []
            for z in libres:
                precio = V.precio_de(ta, est, V._num(z.get("precio_factor"), 1.0)) // (2 if (ta["id"], z["id"]) in medias else 1)
                dolor = int(V._num(ta.get("dolor"), 1) + V._num(z.get("dolor"), 1))
                ops.append(Opcion(tr("{z}: {euros}, duele {d}").format(z=z["nombre"], euros=_euros(precio), d=_dolor_txt(dolor))
                                  + (tr(", para terminar el que tienes a medias") if (ta["id"], z["id"]) in medias else ""), hacer(z),
                                  ayuda=(tr("Se ve siempre.") if z.get("visible", True) else tr("Con ropa, no se ve: en una entrevista no cuenta.")) + " " + (z.get("desc") or "")))
            mz = Menu(app, tr("¿Dónde te lo hacemos?"), ops, intro=tr("Las zonas libres, con su precio y lo que duele"))
            app.abrir(mz)
        return abrir
    ops = [Opcion(tr("{n}: desde {euros}").format(n=ta["nombre"], euros=_euros(V.precio_de(ta, est))), zona_para(ta), ayuda=(ta.get("desc", "") + " " + _efecto_txt(ta)).strip())
           for ta in V.TATUAJES]
    mt = Menu(app, lambda: tr("{n}: elige el diseño. Tienes {d} euros").format(n=est.get("nombre") or l.nombre, d=p.j.dinero), ops,
              intro=tr("Un tatuaje es para siempre: solo se quita con láser. F1 dice cómo es"))
    app.abrir(mt)


def _dolor_txt(n):
    return tr("poco") if n <= 2 else tr("bastante") if n <= 4 else tr("mucho")


def sesion_tatuaje(p, l, est, ta, z, terminar=False):
    precio = V.precio_de(ta, est, V._num(z.get("precio_factor"), 1.0)) // (2 if terminar else 1)
    if not p.pagar(precio):
        return
    dolor = int(V._num(ta.get("dolor"), 1) + V._num(z.get("dolor"), 1))
    estado = {"medias": False, "fin": False}

    def fin():
        if estado["fin"]:
            return
        estado["fin"] = True
        p.vp_tatuar(ta, z, medias=estado["medias"])
        p.pasar_horas(V._num(ta.get("horas"), 1.5) * (0.5 if terminar or estado["medias"] else 1.0))
        if not estado["medias"]:
            p.cambiar_animo(3)

    def dejar():
        estado["medias"] = True
        devuelto = precio // 2
        if devuelto:
            p.dar_dinero(devuelto)
        c.final = tr("Lo dejas a medias: te devuelven {e}. El tatuaje se queda sin terminar; se acaba otro día, aquí, por la mitad del precio.").format(e=_euros(devuelto))
        fin()
        c.pasos.clear()

    def aguantar():
        if AJ.entero("dolor_animo"):
            p.cambiar_animo(-AJ.entero("dolor_animo"))
        c.decir(tr("Aprietas los dientes y aguantas. La aguja sigue."))

    def descanso():
        p.pasar_horas(0.25)
        c.decir(tr("Paráis un cuarto de hora. Un vaso de agua y seguís."))

    c = Escena(p, tr("En el estudio: {t} {z}").format(t=ta["nombre"].lower(), z=z.get("de") or z["nombre"]), al_acabar=fin)
    c.al_salir = lambda: dejar() if not estado["fin"] else None
    c.paso(0.3, tr("la plantilla"), lambda: c.decir(tr("Te limpian la piel y te ponen la plantilla del dibujo. «¿Lo ves bien ahí? Pues empezamos».")))
    c.paso(AJ("seg_corto"), tr("la aguja"), lambda: (c.bucle("aguja_tatuaje", 0.35), c.decir(tr("Arranca la máquina con su zumbido. El primer pinchazo escuece más de lo que pensabas."))))
    momentos = max(1, min(4, dolor - 1))
    for k in range(momentos):
        c.paso(AJ("seg_medio"), tr("el dolor, {k} de {n}").format(k=k + 1, n=momentos), lambda: c.elegir(
            tr("Ahora duele de verdad: la aguja pasa por una parte sensible. ¿Qué haces?"),
            [(tr("Pedir un descanso"), tr("Un cuarto de hora y seguís."), descanso),
             (tr("Dejarlo a medias"), tr("Te devuelven la mitad y queda sin terminar. Se acaba otro día por la mitad del precio."), dejar),
             (tr("Aguantar"), tr("Seguís. Baja un poco el ánimo."), aguantar)]))
    c.paso(AJ("seg_medio"), tr("el sombreado"), lambda: c.decir(tr("Repasan las líneas y sombrean. Ya casi está.")))
    c.paso(AJ("seg_corto"), tr("el final"), lambda: c.decir(tr("Te lo limpian y te lo tapan con un plástico. «Crema dos veces al día y nada de sol en una semana».")))
    c.final = lambda: tr("Ya llevas {t}. {a}").format(t=p.vp_tatuaje_txt(ta, z), a=_efecto_txt(ta)).strip()
    p.app.abrir(c)


def menu_laser(p, l, est):
    app = p.app
    tats = p.vp_tatuajes()
    if not tats:
        app.decir(tr("No llevas ningún tatuaje que quitar."), True)
        return

    def quitar(ta, zo, ficha):
        def f():
            precio = V.precio_de(ta, est, AJ("laser_factor"))
            if not p.pagar(precio):
                return
            app.cerrar(m)

            def fin():
                p.vp_quitar_tatuaje(ficha)
                p.pasar_horas(1)
            c = Escena(p, tr("El láser"), al_acabar=fin)
            c.al_salir = lambda: (fin(), setattr(c, "final", tr("Se acaba igual: el láser ya había hecho su trabajo.")))
            c.paso(0.3, tr("las gafas"), lambda: c.decir(tr("Te ponen unas gafas oscuras y te enfrían la piel.")))
            c.paso(AJ("seg_medio"), tr("el láser"), lambda: (c.son("laser_tatuaje"), c.decir(tr("Chasquidos secos, uno tras otro: como gomas que te saltan en la piel."))))
            c.paso(AJ("seg_corto"), tr("el final"), lambda: c.decir(tr("La piel queda roja e hinchada. En unos días, ni rastro.")))
            c.final = tr("Adiós a {t}. Has pagado {e}.").format(t=p.vp_tatuaje_txt(ta, zo), e=_euros(precio))
            app.abrir(c)
        return f
    ops = [Opcion(tr("{t}: {euros}").format(t=p.vp_tatuaje_txt(ta, zo, ficha), euros=_euros(V.precio_de(ta, est, AJ("laser_factor")))), quitar(ta, zo, ficha),
                  ayuda=tr("Se borra del todo. Cuesta más que hacerlo.")) for ta, zo, ficha in tats]
    m = Menu(app, tr("¿Qué tatuaje te quitamos?"), ops)
    app.abrir(m)


# ====================================================================== el baño y el salón de casa
def bano(p, interior):
    """El baño: la ducha de siempre, afeitarte, depilarte, las uñas y el maquillaje, mirarte al espejo y la báscula."""
    app = p.app
    ops = [Opcion(tr("Ducharte"), lambda: (app.cerrar(m), interior._ducha()), ayuda=tr("Te deja limpio, como siempre. Con bañera, sube más el ánimo."))]
    ops += p.sis.bano.opcion_casa(Opcion)                        # ir al baño, con la vida realista (bano.py, issue 114)
    if p.vp_aspecto_activo() and p.vp_puede_barba():
        ops.append(Opcion(tr("Afeitarte"), lambda: app.decir(p.vp_afeitarse(), True), ayuda=tr("Gratis. La barba deja de estar descuidada; si llevas una barba arreglada, te la recortas.")))
    ops += p.sis.peinado.opcion_peinarse(Opcion)                 # el pelo revuelto, con un peine (peinado.py)
    if p.vp_aspecto_activo() and any(V.cuidados_de(t, "casa") for t in V.TIPOS_CUIDADO):
        ops.append(Opcion(tr("Depilarte, arreglarte las uñas o maquillarte"), lambda: menu_cuidados_casa(p),
                          ayuda=tr("Gratis, para quien quiera. El vello vuelve con los días, como la barba; las uñas se estropean; el maquillaje dura el día. En un centro de estética dura más y luce más.")))
    if p.vp_aspecto_activo() or p.vp_cuerpo_activo():
        ops.append(Opcion(tr("Mirarte al espejo"), lambda: app.decir(p.aspecto_txt() + " " + _con_mayuscula(p.vp_aspecto_txt()) + ".", True),
                          ayuda=tr("Cómo vas: la ropa, el pelo, la barba si la tienes, la estética, los tatuajes y el cuerpo.")))
    if p.vp_cuerpo_activo():
        def pesarse():
            p.son("bascula", cat="interfaz")
            d = p.vp()
            app.decir(tr("La báscula marca {k} kilos. Forma física: {f} sobre cien. {c}").format(k=p.vp_peso_kilos(), f=int(d["forma"]), c=_con_mayuscula(p.vp_cuerpo_txt())) + ".", True)
        ops.append(Opcion(tr("Pesarte en la báscula"), pesarse, ayuda=tr("Tu peso y tu forma física. Comer mucho sin moverte engorda; andar, nadar y el gimnasio ponen en forma.")))
    if len(ops) == 1:
        interior._ducha()
        return
    m = Menu(app, tr("El baño"), ops)
    app.abrir(m)


def _con_mayuscula(t):
    return t[:1].upper() + t[1:] if t else t


def salon(p, interior):
    """El salón: ver la tele un rato como siempre, elegir canal, o la consola."""
    app = p.app
    l = interior.l
    sofa = "sofa" in interior.muebles
    pers = _companero(p, l)
    if not V.CANALES and not V.JUEGOS:
        interior._tele()
        return

    def ops():
        lista = [Opcion(tr("Ver un rato lo que echen"), lambda: (app.cerrar(m), interior._tele()), ayuda=tr("Una hora de tele, de canal en canal. Sube el ánimo, el doble con un buen sofá."))]
        for cn in V.CANALES:
            lista.append(Opcion(tr("{n}: {d}").format(n=cn["nombre"], d=cn.get("desc", "")).rstrip(": "), (lambda cn=cn: canal(p, l, cn, pers, sofa)),
                                ayuda=_ayuda_canal(cn)))
        d = p.vp()
        if d["consola"]:
            lista.append(Opcion(tr("Jugar a la consola"), lambda: menu_consola(p, l, pers), ayuda=tr("Tus juegos, de oído. Media hora que sube el ánimo.")))
        elif V.JUEGOS:
            lista.append(Opcion(tr("Comprar una consola por internet: {e}").format(e=_euros(AJ.entero("consola_precio"))), lambda: comprar_consola(p, m),
                                ayuda=tr("Te la traen en el acto, con {j}. Luego se compran más juegos desde el salón.").format(j=V.JUEGOS[0]["nombre"])))
        if pers is not None:
            lista.append(Opcion(tr("{n} está contigo en el salón").format(n=pers["nombre"]), ayuda=tr("Lo que veáis juntos lo comentáis, y os acerca.")))
        return lista
    m = Menu(app, tr("El salón: la tele y el sofá"), ops, intro=tr("Elige qué ver"))
    app.abrir(m)


def _ayuda_canal(cn):
    return {"noticias": tr("El informativo: lo que de verdad pasa en la comarca, también lo que has hecho tú."),
            "concurso": tr("Un concurso de preguntas que contestas desde el sofá. Si las aciertas todas, llamas y te llevas el premio del espectador, una vez al día."),
            "futbol": tr("Los partidos del Atlético Bravo en directo, cuando hay jornada."),
            "cine": tr("Películas y series: eliges una y la ves entera, o te vas cuando quieras.")}.get(cn.get("tipo"), "")


def _comenta(p, pers, clave):
    """Lo que dice quien ve la tele contigo, y lo que os acerca."""
    if pers is None:
        return ""
    if AJ.entero("pareja_tele_afinidad") and _una_vez(p, "afinidad_" + clave):
        try:
            p.sumar_afinidad(pers["id"], AJ.entero("pareja_tele_afinidad"))
        except Exception:
            pass
    return AJ.frase(clave, n=pers["nombre"])


def canal(p, l, cn, pers, sofa):
    tipo = cn.get("tipo")
    if tipo == "noticias":
        return noticias(p, cn, pers, sofa)
    if tipo == "concurso":
        return concurso(p, cn, pers, sofa)
    if tipo == "futbol":
        return futbol(p, l, cn, pers)
    if tipo == "cine":
        return menu_cine(p, cn, pers, sofa)


def _animo_tele(p, que, cuanto, sofa):
    if _una_vez(p, que):
        p.cambiar_animo(cuanto * (AJ("sofa_factor") if sofa else 1))


def noticias(p, cn, pers, sofa):
    lista = p.vp_noticias()

    def fin():
        p.pasar_horas(AJ("tele_horas") / 2)                     # el informativo, media «tele» (el número, en el editor: 1.8.3)
        _animo_tele(p, "noticias", AJ("tele_animo") / 2, sofa)
    c = Escena(p, tr("{n}, el informativo").format(n=cn["nombre"]), al_acabar=fin)
    c.al_salir = lambda: p.pasar_horas(AJ("tele_horas") / 4)
    c.paso(0.3, tr("la sintonía"), lambda: (c.son(cn.get("sonido") or "tele_noticias", vol=0.7), c.decir(AJ.frase("frases_noticias_entrada"))))
    for k, t in enumerate(lista):
        c.paso(AJ("seg_tele"), tr("noticia {k} de {n}").format(k=k + 1, n=len(lista)), lambda t=t: c.decir(t))
    if pers is not None:
        c.paso(AJ("seg_corto"), tr("en el sofá"), lambda: c.decir(_comenta(p, pers, "frases_tele_pareja")))
    c.paso(AJ("seg_corto"), tr("el cierre"), lambda: c.decir(AJ.frase("frases_noticias_cierre")))
    p.app.abrir(c)
    return c


def concurso(p, cn, pers, sofa):
    if not V.PREGUNTAS:
        p.app.decir(tr("Hoy no hay concurso: ponen la repetición de un documental."), True)
        return None
    rng = random.Random(f"concurso:{getattr(p.j, 'semilla', 0)}:{p.dia}")
    preguntas = rng.sample(V.PREGUNTAS, min(5, len(V.PREGUNTAS)))
    marcador = {"bien": 0}

    def responder(pr, k):
        def f():
            if k == int(V._num(pr.get("correcta"), 0)):
                marcador["bien"] += 1
                c.son("concurso_acierto")
                c.decir(AJ.frase("frases_concurso_acierto"))
            else:
                c.son("concurso_fallo")
                c.decir(AJ.frase("frases_concurso_fallo", correcta=pr["opciones"][int(V._num(pr.get("correcta"), 0))]))
        return f

    def fin():
        p.pasar_horas(AJ("concurso_horas"))
        p.j.stats["concursos"] = p.j.stats.get("concursos", 0) + 1
        _animo_tele(p, "concurso", AJ("concurso_animo") * max(1, marcador["bien"]), sofa)
        partes = [AJ.frase("frases_concurso_final", n=marcador["bien"], total=len(preguntas))]
        if marcador["bien"] == len(preguntas) and AJ.entero("concurso_premio"):
            if getattr(p, "en_servidor", False):
                partes.append(tr("En un servidor en línea no se llama al concurso: el dinero lo lleva el servidor."))
            elif p.vp()["tele"].get("premio") == p.dia:
                partes.append(tr("El premio del espectador ya te lo llevaste hoy."))
            else:
                p.vp()["tele"]["premio"] = p.dia
                llamada = AJ.entero("concurso_llamada")
                if not llamada or p.pagar(llamada):
                    p.dar_dinero(AJ.entero("concurso_premio"))
                    p.j.stats["concursos_ganados"] = p.j.stats.get("concursos_ganados", 0) + 1
                    partes.append(AJ.frase("frases_concurso_premio", euros=AJ.entero("concurso_premio")))
        c.final = " ".join(partes)
    c = Escena(p, tr("{n}, el concurso").format(n=cn["nombre"]), al_acabar=fin)
    c.al_salir = lambda: p.pasar_horas(0.25)
    c.paso(0.3, tr("la presentación"), lambda: (c.son(cn.get("sonido") or "tele_concurso", vol=0.8), c.decir(AJ.frase("frases_concurso_entrada"))))
    for k, pr in enumerate(preguntas):
        def preguntar(pr=pr, k=k):
            ops = [(o, "", responder(pr, i)) for i, o in enumerate(pr["opciones"])]
            ops.append((tr("No contestar"), tr("Pasas a la siguiente."), lambda: c.decir(tr("Te quedas callad[o|a]. La respuesta era {r}.").format(r=pr["opciones"][int(V._num(pr.get("correcta"), 0))]))))
            c.elegir(tr("Pregunta {k} de {n}: {p}").format(k=k + 1, n=len(preguntas), p=pr["pregunta"]), ops)
        c.paso(AJ("seg_corto"), tr("pregunta {k}").format(k=k + 1), preguntar)
        if pers is not None and k == 1:
            c.paso(AJ("seg_corto"), tr("en el sofá"), lambda: c.decir(_comenta(p, pers, "frases_concurso_pareja")))
    p.app.abrir(c)
    return c


def futbol(p, l, cn, pers):
    from . import estadio
    app = p.app
    if not estadio.activo(p):
        app.decir(tr("El estadio y el Atlético Bravo están apagados en Opciones: en este canal solo ponen programas de tertulia."), True)
        return None
    p.est_resolver()
    hoy = p.est_hoy()
    st = p.est()
    if not hoy or f"{st['temporada']}:{hoy[0]}" in st["vistos"] or p.reloj > p.est_minuto() + estadio.AJ("tarde"):
        app.decir(AJ.frase("frases_futbol_no") + " " + p.est_resumen(), True)
        return None
    k, a, b = hoy
    espera = p.est_minuto() - p.reloj
    if espera > 120:
        app.decir(tr("Hoy juega el Atlético Bravo: {partido}, {cuando}. Vuelve a poner el canal un rato antes.").format(partido=p.est_partido_txt(k, a, b), cuando=p.est_cuando(k)), True)
        return None
    if espera > 0:
        p.son("pasan_horas", cat="interfaz")
        p.pasar_horas(espera / 60.0)
    from . import menus_estadio
    compania = [{"tipo": "pareja", "nombre": pers["nombre"], "pid": pers["id"]}] if pers is not None else []
    return menus_estadio.partido(p, l, k, a, b, compania=compania, radio=True, tele=True)


def menu_cine(p, cn, pers, sofa):
    app = p.app
    progs = [x for x in V.PROGRAMAS if not x.get("canal") or x.get("canal") == cn["id"]]
    if not progs:
        app.decir(tr("Hoy no echan nada que merezca la pena."), True)
        return

    def ver(pr):
        def f():
            app.cerrar(m)
            pelicula(p, cn, pr, pers, sofa)
        return f
    m = Menu(app, tr("{n}: ¿qué veis?").format(n=cn["nombre"]) if pers is not None else tr("{n}: ¿qué ves?").format(n=cn["nombre"]),
             [Opcion(tr("{n}, {g}").format(n=pr["nombre"], g=pr.get("genero", "")).rstrip(", "), ver(pr), ayuda=pr.get("desc", "")) for pr in progs])
    app.abrir(m)


def pelicula(p, cn, pr, pers, sofa):
    def fin():
        p.pasar_horas(V._num(pr.get("horas"), AJ("pelicula_horas")))
        _animo_tele(p, "cine", AJ("pelicula_animo"), sofa)
        p.j.stats["peliculas_casa"] = p.j.stats.get("peliculas_casa", 0) + 1
    c = Escena(p, tr("En la tele: {n}").format(n=pr["nombre"]), al_acabar=fin)
    c.al_salir = lambda: (p.pasar_horas(0.5), setattr(c, "final", tr("Apagas antes del final. Ya la acabarás otro día.")))
    c.paso(0.3, tr("el principio"), lambda: (c.son(cn.get("sonido") or "tele_pelicula", vol=0.7), c.decir(pr.get("desc") or pr["nombre"])))
    escenas = [e for e in pr["escenas"] if isinstance(e, str) and e.strip()]
    for k, e in enumerate(escenas):
        c.paso(AJ("seg_tele"), tr("escena {k} de {n}").format(k=k + 1, n=len(escenas)), lambda e=e: c.decir(e))
        if pers is not None and k == len(escenas) // 2:
            c.paso(AJ("seg_corto"), tr("en el sofá"), lambda: c.decir(_comenta(p, pers, "frases_tele_pareja")))
    c.final = tr("Fin. Apagas la tele con buen sabor de boca.")
    p.app.abrir(c)
    return c


def comprar_consola(p, menu=None):
    if p.vp()["consola"]:
        p.app.decir(tr("Ya tienes consola."), True)
        return False
    if not p.pagar(AJ.entero("consola_precio")):
        return False
    d = p.vp()
    d["consola"] = True
    if V.JUEGOS and V.JUEGOS[0]["id"] not in d["juegos"]:
        d["juegos"].append(V.JUEGOS[0]["id"])
    p.son("consola_encender", cat="interfaz")
    p.app.decir(tr("Te traen la consola en el acto y la conectas a la tele. Viene con {j}.").format(j=V.JUEGOS[0]["nombre"] if V.JUEGOS else tr("un juego")), True)
    if menu is not None:
        menu.refrescar(False)
    return True


def menu_consola(p, l, pers=None):
    app = p.app
    d = p.vp()

    def jugar(jg):
        def f():
            app.abrir((JuegoRitmo if jg["tipo"] == "ritmo" else JuegoEsquivar)(p, jg, pers))
        return f

    def comprar(jg):
        def f():
            if jg["id"] in d["juegos"]:
                return app.decir(tr("Ese ya lo tienes."), True)
            if p.pagar(int(V._num(jg.get("precio"), AJ("juego_precio")))):
                d["juegos"].append(jg["id"])
                p.son("consola_encender", cat="interfaz", vol=0.6)
                app.decir(tr("{n}, tuyo. Ya puedes jugarlo.").format(n=jg["nombre"]), True)
                m.refrescar(False)
        return f

    def ops():
        lista = []
        for jg in V.JUEGOS:
            rec = int(V._num(d["records"].get(jg["id"]), 0))
            if jg["id"] in d["juegos"]:
                lista.append(Opcion(tr("Jugar a {n}. Tu récord: {r}").format(n=jg["nombre"], r=rec), jugar(jg), ayuda=jg.get("desc", "")))
            else:
                lista.append(Opcion(tr("Comprar {n}: {e}").format(n=jg["nombre"], e=_euros(int(V._num(jg.get("precio"), AJ("juego_precio"))))), comprar(jg), ayuda=jg.get("desc", "")))
        return lista
    m = Menu(app, tr("La consola"), ops, intro=tr("Juegos de oído: F1 dentro dice las teclas"))
    app.abrir(m)


class _JuegoConsola:
    """Lo común de los juegos de la consola: rondas, puntos, récord y el final."""
    pausa_mundo = True

    def __init__(self, p, jg, pers=None):
        self.p, self.app, self.jg, self.pers = p, p.app, jg, pers
        self.rondas = max(3, int(V._num(jg.get("rondas"), 12)))
        from .accesibilidad import factor_tiempo
        self.vel = max(0.4, V._num(jg.get("velocidad"), 1.4)) * factor_tiempo(p)      # con el tiempo de más de Opciones, más margen (1.8.3)
        self.ronda = 0
        self.puntos = 0
        self.t = 2.0
        self.acabado = False
        self.rng = random.Random()

    def al_entrar(self):
        if self.ronda == 0 and not self.acabado:
            self.app.son("consola_encender", vol=0.6)
            self.app.decir(self.jg["nombre"] + ". " + self.instrucciones() + " " + tr("F1 repite las teclas; Escape sale."), True)

    def ayuda(self):
        from . import ayuda as A
        md = getattr(self.app, "mando", None)
        if md is not None:                                       # con mando, cada tecla dicha con su botón (1.8.4)
            return md.lineas_teclas(A.TECLAS_CONSOLA, __import__("juego.mando", fromlist=["x"]).PANTALLA)
        return ". ".join(f"{t}: {q}" for t, q in A.TECLAS_CONSOLA) + "."

    def acabar(self, salir=False):
        if self.acabado:
            return
        self.acabado = True
        p, d = self.p, self.p.vp()
        rec = int(V._num(d["records"].get(self.jg["id"]), 0))
        partes = [tr("Fin de la partida: {n} puntos.").format(n=self.puntos)]
        if self.puntos > rec and not salir:
            d["records"][self.jg["id"]] = self.puntos
            partes.append(tr("¡Nuevo récord! Antes tenías {r}.").format(r=rec))
            if AJ.entero("record_animo"):
                p.cambiar_animo(AJ.entero("record_animo"))
        if not salir:
            self.app.son("consola_victoria", vol=0.7)
            if _una_vez(p, "consola"):
                p.cambiar_animo(AJ("consola_animo"))
            if self.pers is not None:
                partes.append(_comenta(p, self.pers, "frases_consola_pareja"))
        p.pasar_horas(AJ("consola_horas") * (0.5 if salir else 1.0))
        p.j.stats["partidas_consola"] = p.j.stats.get("partidas_consola", 0) + 1
        self.app.cerrar(self)
        self.app.decir(" ".join(x for x in partes if x), True)

    def tecla(self, ev):
        k = ev.key
        if self.acabado:
            return
        if k == pygame.K_ESCAPE:
            self.acabar(salir=True)
        elif k == pygame.K_F1:
            self.app.decir(self.ayuda(), True)
        elif k == pygame.K_TAB:
            self.app.decir(tr("Ronda {r} de {n}. Llevas {p} puntos.").format(r=max(1, self.ronda), n=self.rondas, p=self.puntos), True)
        else:
            self.pulsar(k)

    def cerrado(self):
        pass


class JuegoRitmo(_JuegoConsola):
    """Suena una nota a la izquierda, en el centro o a la derecha: pulsa la flecha de ese lado antes de que se apague."""
    LADOS = ((pygame.K_LEFT, -0.85, 0.8), (pygame.K_UP, 0.0, 1.0), (pygame.K_RIGHT, 0.85, 1.25))

    def instrucciones(self):
        return tr("Suena una nota a la izquierda, en el centro o a la derecha: pulsa la flecha izquierda, arriba o derecha antes de que llegue la siguiente. Más grave a la izquierda, más aguda a la derecha.")

    def __init__(self, p, jg, pers=None):
        super().__init__(p, jg, pers)
        self.nota = None

    def actualizar(self, dt):
        if self.acabado:
            return
        self.t -= dt
        if self.t > 0:
            return
        if self.nota is not None:                                # no ha llegado a tiempo
            self.app.son("consola_choque", vol=0.5)
            self.nota = None
        if self.ronda >= self.rondas:
            self.acabar()
            return
        self.ronda += 1
        self.nota = self.rng.choice(self.LADOS)
        self.app.son("consola_nota", pan=self.nota[1], tono=self.nota[2], vol=0.8)
        self.t = max(0.45, self.vel * (1.0 - 0.03 * self.ronda))

    def pulsar(self, k):
        if self.nota is None:
            return
        if k == self.nota[0]:
            self.puntos += 1
            self.app.son("concurso_acierto", vol=0.4, tono=1.5)
        else:
            self.app.son("consola_choque", vol=0.5)
        self.nota = None


class JuegoEsquivar(_JuegoConsola):
    """Por la carretera de tres carriles viene algo de frente: suena en su carril, cada vez más fuerte. Cámbiate de carril."""
    CARRILES = (-0.85, 0.0, 0.85)

    def instrucciones(self):
        return tr("Conduces por una carretera de tres carriles. Algo viene de frente y suena en su carril, cada vez más cerca: cámbiate con las flechas izquierda y derecha. Tres choques y se acaba.")

    def __init__(self, p, jg, pers=None):
        super().__init__(p, jg, pers)
        self.carril = 1
        self.obstaculo = None
        self.vidas = 3
        self.t_ping = 0.0

    def actualizar(self, dt):
        if self.acabado:
            return
        if self.obstaculo is None:
            self.t -= dt
            if self.t > 0:
                return
            if self.ronda >= self.rondas:
                self.acabar()
                return
            self.ronda += 1
            self.obstaculo = {"c": self.rng.randrange(3), "t": max(0.9, self.vel * 1.6 * (1.0 - 0.025 * self.ronda))}
            self.obstaculo["total"] = self.obstaculo["t"]
            self.t_ping = 0.0
            return
        o = self.obstaculo
        o["t"] -= dt
        self.t_ping -= dt
        if self.t_ping <= 0:
            cerca = 1.0 - max(0.0, o["t"]) / o["total"]
            self.t_ping = 0.32 - 0.2 * cerca
            self.app.son("consola_nota", pan=self.CARRILES[o["c"]], tono=0.6 + 0.6 * cerca, vol=0.3 + 0.6 * cerca)
        if o["t"] <= 0:
            if o["c"] == self.carril:
                self.vidas -= 1
                self.app.son("consola_choque", vol=0.8)
                self.app.decir(tr("¡Choque! Te quedan {v}.").format(v=self.vidas) if self.vidas else tr("¡Choque!"), True)
                if self.vidas <= 0:
                    self.obstaculo = None
                    self.acabar()
                    return
            else:
                self.puntos += 1
                self.app.son("concurso_acierto", vol=0.35, tono=1.6)
            self.obstaculo = None
            self.t = 0.6

    def pulsar(self, k):
        if k in (pygame.K_LEFT, pygame.K_RIGHT):
            nuevo = self.carril + (-1 if k == pygame.K_LEFT else 1)
            if not 0 <= nuevo <= 2:
                self.app.son("menu_borde")
                return
            self.carril = nuevo
            self.app.son("menu_mover", pan=self.CARRILES[nuevo])
            self.app.decir((tr("izquierda"), tr("centro"), tr("derecha"))[nuevo], True)
        elif k in (pygame.K_UP, pygame.K_DOWN):
            self.app.decir(tr("Vas por el carril de la {c}.").format(c=(tr("izquierda"), tr("centro"), tr("derecha"))[self.carril]) if self.carril != 1
                           else tr("Vas por el carril del centro."), True)


# ====================================================================== el móvil
def opciones_movil(p, Opcion_=Opcion):
    ops = []
    if p.vp_aspecto_activo() or p.vp_cuerpo_activo():
        ops.append(Opcion_(tr("Tu aspecto y tu cuerpo"), lambda: menu_aspecto(p),
                           ayuda=tr("Cómo vas: el pelo, la barba, los tatuajes y el cuerpo, lo que suman en la calle y en una entrevista, y dónde arreglarte.")))
    if p.vp_red_activa():
        ops.append(Opcion_(lambda: tr("El Muelle, la red social: {n} seguidores").format(n=int(p.vp()["red"]["seguidores"])), lambda: menu_red(p),
                           ayuda=tr("Lo que se cuenta en la ciudad, pistas de lo que pasa, lo que dicen de lo que has hecho y tus publicaciones.")))
        if p.vida_sentimental():
            ops.append(Opcion_(tr("Brava Cita, la aplicación de citas"), lambda: menu_citas(p),
                               ayuda=tr("Perfiles de gente que busca pareja: si os gustáis, os escribís y quedáis. Quien conoces así entra en tu vida social.")))
    if p.vp_protas_activo():
        ops.append(Opcion_(lambda: tr("Protagonistas: {n}").format(n=1 + len(p.vp_otros)), lambda: menu_protagonistas(p),
                           ayuda=tr("Hasta {n} vidas en esta misma partida, cada una con su dinero, sus casas y su historia. Cambiar de una a otra, saber dónde anda cada una o empezar otra.").format(n=AJ.entero("max_protagonistas"))))
    return ops


def menu_aspecto(p):
    app = p.app

    def ops():
        lista = [Opcion(lambda: p.aspecto_txt(), ayuda=tr("La ropa, el calzado y los complementos. Se cambian en las tiendas de ropa y en casa."))]
        if p.vp_aspecto_activo():
            lista.append(Opcion(lambda: _con_mayuscula(p.vp_aspecto_txt()) + ".", ayuda=tr("El pelo y la barba crecen con los días. Los tatuajes se quedan, salvo con láser.")))
            v, que = p.vp_impresion("calle")
            lista.append(Opcion(tr("En la calle: {t}").format(t=_impresion_txt(v, que)), ayuda=tr("Imponer suma confianza al saludar y más fama; dar risa resta.")))
            v, que = p.vp_impresion("entrevista")
            lista.append(Opcion(tr("En una entrevista de trabajo: {t}").format(t=_impresion_txt(v, que)),
                                ayuda=tr("Lo que pesa tu aspecto al firmar un contrato fijo en la Oficina de empleo. Con mala impresión, a veces no te cogen.")))
            for e in V.ESTUDIOS:
                l = p.lug(e.get("lugar"))
                if l is not None:
                    lista.append(Opcion(tr("{n}, en {l}").format(n=e.get("nombre") or l.nombre, l=p.nombre_lugar(l)), (lambda l=l: (app.cerrar(m), p.gps_a_lugar(l))),
                                        ayuda=tr("Intro lo marca en el GPS.")))
        if p.vp_cuerpo_activo():
            lista.append(Opcion(lambda: _con_mayuscula(p.vp_cuerpo_txt()) + tr(". Forma física: {f} sobre cien").format(f=int(p.vp()["forma"])),
                                ayuda=tr("Comer mucho sin moverte engorda y te hace más lento; andar, nadar y el gimnasio te ponen en forma: más rápido y con más pegada. El peso exacto, en la báscula de casa.")))
            lista.append(Opcion(tr("Velocidad a pie: {v} por ciento. Fuerza de los golpes: {f} por ciento").format(v=int(round(p.vp_factor_velocidad() * 100)), f=int(round(p.vp_fuerza() * 100))),
                                ayuda=tr("Respecto a lo normal. En un servidor en línea el cuerpo no cambia la velocidad ni los golpes.")))
        return lista
    m = Menu(app, tr("Tu aspecto y tu cuerpo"), ops)
    app.abrir(m)


def _impresion_txt(v, que):
    if v > 0:
        return tr("buena, sobre todo por {q}").format(q=que)
    if v < 0:
        return tr("mala, sobre todo por {q}").format(q=que)
    return tr("normal")


# ---------------------------------------------------------------------- la red social
def menu_red(p):
    app = p.app
    d = p.vp()

    def leer():
        posts = p.vp_muro()
        p.son("red_notificacion", cat="interfaz", vol=0.5)
        app.abrir(Menu(app, tr("Lo último en El Muelle"), [Opcion(t, ayuda=tr("Una publicación. Lo que pasa de verdad en la ciudad suele estar aquí antes que en la tele.")) for t in posts]))

    def publicar():
        if getattr(p, "en_servidor", False):
            app.son("error")
            app.decir(tr("En un servidor en línea se lee El Muelle, pero no se publica."), True)
            return

        def hacer(pu, motivo):
            def f():
                if motivo:
                    app.son("error")
                    app.decir(tr("Ahora no: {m}.").format(m=motivo), True)
                    return
                ok, texto = p.vp_publicar(pu)
                if not ok:
                    app.son("error")
                app.cerrar(mp)
                app.decir(texto, True)
            return f
        lista = p.vp_publicaciones_posibles()
        ops = [Opcion(pu["nombre"] + (tr(", ahora no: {m}").format(m=motivo) if motivo else ""), hacer(pu, motivo),
                      ayuda=_ayuda_publicacion(pu)) for pu, motivo in lista]
        ops.append(Opcion(tr("Escribir lo que quieras"), escribir, ayuda=tr("Hasta doscientas letras. Cuidado con lo que cuentas: la policía también lee.")))
        mp = Menu(app, tr("¿Qué publicas?"), ops)
        app.abrir(mp)

    def escribir():
        if getattr(p, "en_servidor", False):
            app.son("error")
            app.decir(tr("En un servidor en línea se lee El Muelle, pero no se publica."), True)
            return

        def hecho(texto):
            ok, frase = p.vp_publicar(texto=texto)
            if not ok:
                app.son("error")
            app.decir(frase, True)
        app.abrir(EntradaTexto(app, tr("Tu publicación"), hecho, maximo=200, ayuda=tr("Escribe y pulsa Intro para publicar. Escape para no publicar nada.")))

    def se_busca():
        d = p.masc()
        a = d["aviso"]
        if not a:
            app.decir(tr("Ya no hace falta: esa publicación es antigua."), True)
            return

        def buscar():
            app.cerrar(mb)
            app.decir(p.masc_aceptar(), True)

        def dejar():
            app.cerrar(mb)
            app.decir(p.masc_dejar(), True)
        if d["busca"]:
            ops_b = [Opcion(M.huecos(tr("Dejar de buscarl{o}"), a["m"]), dejar,
                            ayuda=tr("Le dices a quien lo perdió que no puedes seguir. No pasa nada, pero no hay recompensa.")),
                     Opcion(tr("Seguir buscando"), lambda: app.cerrar(mb), ayuda=tr("Sigues buscando."))]
        else:
            ops_b = [Opcion(M.huecos(tr("Buscarl{o}"), a["m"]), buscar,
                            ayuda=tr("El GPS te lleva a donde lo vieron por última vez. Allí, escucha: maúlla o ladra de vez en cuando. El Tabulador también lo encuentra. Intro, a su lado, para cogerlo.")),
                     Opcion(tr("Ahora no"), lambda: app.cerrar(mb), ayuda=tr("La publicación sigue ahí un tiempo, por si cambias de idea."))]
        mb = Menu(app, p.masc_aviso_txt(), ops_b)
        app.abrir(mb)

    from . import mascotas as M
    ops = []
    if p.masc()["aviso"] and M.activo(p):
        ops.append(Opcion(lambda: p.masc_opcion_txt() if p.masc()["aviso"] else tr("Se busca: ya no hace falta"), se_busca,
                          ayuda=tr("Alguien ha perdido su mascota y pide ayuda. Si la encuentras y se la llevas, hay recompensa.")))
    ops += [Opcion(tr("Leer lo último"), leer, ayuda=tr("Cotilleos, pistas de lo que pasa hoy y lo que se dice de lo que has hecho.")),
            *p.sis.muelle.opcion_menu(Opcion),                   # lo que publican los tuyos (muelle_gente.py, foro 979)
           Opcion(tr("Publicar"), publicar, ayuda=tr("Lo que cuentes sube o baja tu fama y tu prestigio. Presumir de un delito te puede traer a la policía.")),
           Opcion(lambda: tr("Tus seguidores: {n}. Publicaciones: {m}").format(n=int(d["red"]["seguidores"]), m=p.j.stats.get("publicaciones", 0)),
                  ayuda=tr("Suben con lo que publicas y con tu fama en la calle."))]
    app.abrir(Menu(app, tr("El Muelle"), ops))


def _ayuda_publicacion(pu):
    partes = []
    if V._num(pu.get("fama"), 0) > 0:
        partes.append(tr("Sube tu fama en la calle."))
    if V._num(pu.get("prestigio"), 0) > 0:
        partes.append(tr("Sube tu prestigio entre los vecinos."))
    elif V._num(pu.get("prestigio"), 0) < 0:
        partes.append(tr("Baja tu prestigio entre los vecinos."))
    if V._num(pu.get("riesgo"), 0) > 0:
        partes.append(tr("Riesgo: la policía puede leerlo."))
    return " ".join(partes) or tr("Una publicación sin más.")


# ---------------------------------------------------------------------- la aplicación de citas
def menu_citas(p):
    app = p.app
    if getattr(p, "en_servidor", False):
        app.son("error")
        app.decir(tr("En un servidor en línea no hay aplicación de citas: la vida sentimental es para jugar sin conexión."), True)
        return
    if not p.vida_sentimental():
        app.son("error")
        app.decir(tr("Las relaciones están apagadas: se activan en Opciones, en las relaciones aptas para todos o con el contenido para adultos."), True)
        return
    d = p.vp()["citas"]

    def ver():
        perfiles = p.vp_perfiles()
        if not perfiles:
            app.decir(tr("Por hoy no hay más perfiles nuevos. Vuelve mañana."), True)
            return
        deslizar(p, perfiles)

    def charlas():
        ms = [(V.de_lista(V.PERFILES, pid), m) for pid, m in d["matches"].items()]
        ms = [(pf, m) for pf, m in ms if pf]
        if not ms:
            app.decir(tr("Aún no tienes conversaciones. Cuando os gustéis los dos, aparecen aquí."), True)
            return
        app.abrir(Menu(app, tr("Tus conversaciones"), [Opcion(tr("{n}, {e} años").format(n=pf["nombre"], e=pf.get("edad", "")), (lambda pf=pf: chat(p, pf)),
                                                              ayuda=tr("Escríbele; si va bien, proponle quedar.")) for pf, m in ms]))
    ops = [Opcion(lambda: tr("Ver perfiles: {n} nuevos hoy").format(n=len(p.vp_perfiles())), ver, ayuda=tr("Uno a uno: Me gusta o No me interesa. Si os gustáis los dos, podéis escribiros.")),
           Opcion(lambda: tr("Tus conversaciones: {n}").format(n=len(d["matches"])), charlas, ayuda=tr("La gente con la que habéis coincidido."))]
    app.abrir(Menu(app, tr("Brava Cita"), ops, intro=tr("Solo ves a quien te atrae según tus opciones")))


def deslizar(p, perfiles):
    app = p.app
    cola = list(perfiles)

    def actual():
        return cola[0] if cola else None

    def titulo():
        pf = actual()
        if pf is None:
            return tr("No quedan perfiles por hoy")
        return tr("{n}, {e} años, {o}. {b}").format(n=pf["nombre"], e=pf.get("edad", ""), o=pf.get("oficio", ""), b=pf.get("bio", "")).strip()

    def gusta():
        pf = actual()
        if pf is None:
            return app.cerrar(m)
        cola.pop(0)
        ok, frase = p.vp_like(pf)
        _siguiente(frase)

    def pasar():
        pf = actual()
        if pf is None:
            return app.cerrar(m)
        cola.pop(0)
        p.vp_pasar(pf)
        _siguiente(tr("Pasas."))

    def _siguiente(frase):
        if not cola:
            app.cerrar(m)
            app.decir(frase + " " + tr("No quedan más perfiles por hoy."), True)
            return
        m.i = 0
        m.antes = frase
        m.al_entrar()

    def ops():
        if actual() is None:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        return [Opcion(tr("Me gusta"), gusta, ayuda=tr("Si tú también le gustas, podéis escribiros."), callado=True),
                Opcion(tr("No me interesa"), pasar, ayuda=tr("No vuelve a salir en unos días."), callado=True),
                Opcion(tr("Leer otra vez su perfil"), lambda: app.decir(titulo(), True), ayuda=tr("Su nombre, su edad, su trabajo y lo que cuenta de sí."))] + \
            ([Opcion(tr("Ver sus fotos"), lambda: app.decir(aspecto_gente.texto(p, dict(actual(), perfil=actual()["id"])), True), ayuda=aspecto_gente.AYUDA)]     # issue 213
             if aspecto_gente.activo(p) else [])
    m = Menu(app, titulo, ops)
    app.abrir(m)


def chat(p, pf):
    app = p.app

    def escribir(tono):
        def f():
            app.decir(p.vp_escribir(pf, tono), True)
        return f

    def quedar():
        pers, frase = p.vp_quedar(pf)
        if pers is None:
            app.son("error")
            app.decir(frase, True)
            return
        app.cerrar(m)
        app.decir(frase, True)
        from . import encuentros
        encuentros.menu_quedar(p, pers)
    ops = [Opcion(tr("Preguntarle por su vida"), escribir("pregunta"), ayuda=tr("A la gente habladora y a la tímida le gusta que le pregunten.")),
           Opcion(tr("Hacerle una broma"), escribir("broma"), ayuda=tr("A la gente habladora y a la chula le hace gracia.")),
           Opcion(tr("Decirle algo bonito"), escribir("cumplido"), ayuda=tr("A la gente amable y a la seca le llega más un cumplido."))]
    if p.modo_adulto():
        ops.append(Opcion(tr("Subir el tono"), escribir("atrevido"), ayuda=tr("Solo con el contenido para adultos. A quien es chulo le va; a otros, no tanto.")))
    ops.append(Opcion(tr("Proponerle quedar"), quedar, ayuda=tr("Si la conversación ha ido bien, te da su número: entra en tu vida social y elegís plan y hora.")))
    m = Menu(app, tr("Chat con {n}").format(n=pf["nombre"]), ops)
    app.abrir(m)


# ---------------------------------------------------------------------- los protagonistas
def cambiar_a(p, o, aqui=False):
    """Cambiar a la vida de otro protagonista (1.8.3). El cambio no guarda nada por su cuenta: con la opción «Preguntar antes
    de cambiar de protagonista» (de serie, sí) se pregunta antes, diciendo qué hay sin guardar, si se cambia sin guardar o
    guardando antes en la ranura (con su confirmación clara); con no, se cambia sin guardar y se dice igual en voz."""
    app = p.app
    motivo = p.vp_cambio_motivo()
    if motivo or o not in p.vp_otros:
        app.son("error")
        app.decir(motivo or tr("Ese protagonista ya no está en esta partida."), True)
        return

    def hacer(guardar):
        ok, texto = p.vp_cambiar_a(o, aqui=aqui, guardar=guardar)
        if not ok:
            app.son("error")
            app.decir(texto, True)
    if not p.cfg["preguntar_cambio_protagonista"]:
        return hacer(False)
    n = p.vp_nombre_otro(o)
    r, donde = p.vp_destino_guardado()

    def guardar_y_cambiar():
        def si():
            app.cerrar(conf)
            hacer(True)
        conf = Menu(app, tr("Esto guarda tu partida en {donde}; lo de antes queda como copia anterior y se recupera en Cargar partida. ¿Seguir?").format(donde=donde), [
            Opcion(tr("Sí, guardar y cambiar"), si, ayuda=tr("Se guarda la partida entera, con todas tus vidas tal como están ahora, y luego cambias a {n}.").format(n=n)),
            Opcion(tr("No, volver"), lambda: app.cerrar(conf), ayuda=tr("No se guarda nada y vuelves a la pregunta anterior."))])
        app.abrir(conf)
    m = Menu(app, tr("Cambiar a la vida de {n}. El cambio no guarda tu partida. {estado} ¿Cómo quieres cambiar?").format(n=n, estado=p.vp_guardado_txt()), [
        Opcion(tr("Cambiar sin guardar"), lambda: (app.cerrar(m), hacer(False)),
               ayuda=tr("Cambias de vida sin escribir nada en tu partida guardada. Si luego sales sin guardar, tu ranura queda como estaba y lo de ahora se pierde. "
                        "Ojo: el próximo guardado, también el automático al acabar una misión, guarda la partida entera con el cambio.")),
        Opcion(tr("Guardar en su ranura y cambiar"), guardar_y_cambiar,
               ayuda=tr("Primero guarda tu partida en {donde}, tal como está ahora, y luego cambias. Lo que había en la ranura queda como copia anterior y se recupera en Cargar partida. "
                        "Pide confirmación.").format(donde=donde)),
        Opcion(tr("No, seguir con esta vida"), lambda: app.cerrar(m), ayuda=tr("No cambias ni se guarda nada."))],
        intro=tr("Se puede quitar esta pregunta en Opciones, Vida, reputación y consecuencias, Preguntar antes de cambiar de protagonista."))
    app.abrir(m)


def menu_protagonistas(p):
    app = p.app
    if getattr(p, "en_servidor", False):
        app.son("error")
        app.decir(p.vp_cambio_motivo(), True)
        return

    def ficha(o):
        def abrir():
            n = p.vp_nombre_otro(o)

            def llamar():
                l, x, y, mapa = p.vp_donde_esta(o)
                donde = p.nombre_lugar(l) if l is not None else (p.mapas[mapa].nombre if mapa in p.mapas else tr("por ahí"))
                p.son("movil", cat="interfaz", vol=0.6)
                app.decir(AJ.frase("frases_llamada_prot", n=n, donde=donde), True)

            def gps():
                l, x, y, mapa = p.vp_donde_esta(o)
                if mapa != p.mundo.id:
                    app.decir(tr("{n} anda por {m}: ve allí y búscale.").format(n=n, m=p.mapas[mapa].nombre if mapa in p.mapas else tr("otra localidad")), True)
                    return
                app.cerrar(mf)
                app.cerrar(mm)
                if l is not None:
                    p.gps_a_lugar(l)
                else:
                    p.fijar_gps(x, y, n)

            def cambiar():
                cambiar_a(p, o)

            def despues():                                   # tras quitarla: fuera la ficha y la lista al día
                if mf in app.pila:
                    app.cerrar(mf)
                mm.refrescar(False)
            jd = o.get("jugador") or {}
            mf = Menu(app, lambda: tr("{n}: {d} euros").format(n=p.vp_nombre_otro(o), d=int(V._num(jd.get("dinero"), 0))), [
                Opcion(tr("Cambiar a su vida"), cambiar, ayuda=tr("Tu vida de ahora se queda donde estás, con todo lo tuyo. Pasas a ser {n}, donde lo dejaste, y pasan unas horas. El cambio no guarda tu partida: antes te pregunta si quieres guardarla.").format(n=n)),
                Opcion(tr("Llamarle"), llamar, ayuda=tr("Te dice dónde anda.")),
                Opcion(tr("Marcar en el GPS dónde está"), gps, ayuda=tr("De día anda por sus sitios; de noche, en casa. Al acercarte, le encuentras en la calle y le hablas con la J."))]
                + _opciones_vida(p, o, lambda: mm.refrescar(False), despues))
            app.abrir(mf)
        return abrir

    def ficha_actual():
        n = f"{p.j.nombre} {p.j.apellido}".strip()
        mf = Menu(app, tr("Ahora eres {n}").format(n=n), [Opcion(tr("Tienes {d} euros y llevas esta vida.").format(d=p.j.dinero), ayuda=tr("La vida que llevas ahora."))]
                  + _opciones_vida(p, None, lambda: (mf.refrescar(False), mm.refrescar(False)), None))
        app.abrir(mf)

    def crear():
        motivo = p.vp_crear_motivo()
        if motivo:
            app.son("error")
            app.decir(motivo, True)
            return
        usados = {p.j.personaje} | {(o.get("jugador") or {}).get("personaje") for o in p.vp_otros}
        from . import genero
        from . import menus_vida as mv

        def creada(ident, g=None):
            o, texto = p.vp_crear(ident, g)
            if o is None:
                app.son("error")
            else:
                p.son("cambio_protagonista", cat="interfaz", vol=0.6)
            if mc in app.pila:
                app.cerrar(mc)
            app.decir(texto, True)
            mm.refrescar(False)

        def elegir(pj):
            def f():
                if pj.get("genero") in genero.GENEROS:
                    creada(pj["id"])
                else:
                    mv.elegir_genero(app, lambda g: creada(pj["id"], g), pj["nombre"])
            return f
        libres = [pj for pj in p.personajes() if pj.get("id") not in usados]
        lista = [Opcion(tr("Un protagonista a tu gusto"), lambda: mv.crear_personaje(app, mv.OTRA_VIDA, creada),
                        ayuda=tr("Con el mismo creador del principio de la partida: nombre y apellido, si te hablan en masculino o en femenino, la voz y cómo se "
                                 "pronuncia su nombre, las habilidades y la ventaja de salida. Empieza sin historia y con una casa libre si queda alguna. No guarda tu partida."))]
        lista += [Opcion(f"{pj['nombre']} {pj.get('apellido', '')}".strip() + f". {pj.get('desc', '')}", elegir(pj),
                         ayuda=tr("Empieza con lo de su personaje, sin historia y con una casa libre si queda alguna. No guarda tu partida: la vida nueva queda en ella cuando la guardes."))
                  for pj in libres]
        mc = Menu(app, tr("¿Quién más vive en la ciudad?"), lista,
                  intro=tr("La primera opción la haces a tu gusto; las demás son los personajes de la lista que no llevas ya"))
        app.abrir(mc)

    def ops():
        lista = [Opcion(tr("Ahora eres {n}").format(n=f"{p.j.nombre} {p.j.apellido}".strip()), ficha_actual,
                        ayuda=tr("La vida que llevas ahora. Intro: cambiarle el nombre y la voz si la hiciste a tu gusto."))]
        for o in p.vp_otros:
            l, x, y, mapa = p.vp_donde_esta(o)
            donde = p.nombre_lugar(l) if l is not None else (p.mapas[mapa].nombre if mapa in p.mapas else "")
            lista.append(Opcion(tr("{n}, en {d}").format(n=p.vp_nombre_otro(o), d=donde), ficha(o),
                                ayuda=tr("Intro: cambiar a su vida, llamarle, buscarle, cambiarle el nombre y la voz si la hiciste a tu gusto, o quitar esa vida de la partida.")))
        if 1 + len(p.vp_otros) < AJ.entero("max_protagonistas"):
            lista.append(Opcion(tr("Empezar otra vida en esta partida"), crear,
                                ayuda=tr("Otro protagonista en la misma ciudad, con su dinero, su casa y su historia: a tu gusto, con el creador del principio, o uno de la lista. "
                                         "Ni crearlo ni cambiar a su vida guardan tu partida por su cuenta.")))
        return lista
    mm = Menu(app, tr("Protagonistas"), ops, intro=tr("El reloj, el día y la ciudad son los mismos para todos"))
    app.abrir(mm)


def _opciones_vida(p, o, al_retocar, al_quitar):
    """Lo que se hace con una vida en su ficha (1.8.3): cambiarle el nombre y la voz si es propia, y quitarla de la partida.
    o=None, la que llevas ahora."""
    lista = []
    if p.vp_es_propio(o):
        lista.append(Opcion(tr("Cambiar su nombre y su voz") if o is not None else tr("Cambiar tu nombre y tu voz"), lambda: retocar(p, o, al_retocar),
                            ayuda=tr("Con el creador del personaje: nombre, apellido, cómo se pronuncia y la voz de las escenas. El trato, las habilidades, lo que tiene y su historia no cambian.")))
    if o is None or o.get("id") != "p1":
        lista.append(Opcion(tr("Quitar esta vida de la partida"), lambda: quitar_vida(p, o, al_quitar),
                            ayuda=tr("Para siempre: se pierden su dinero, su historia y sus vehículos, y sus casas y negocios vuelven a estar en venta. Antes te dice todo lo que se pierde y pide confirmación. "
                                     "La vida que llevas ahora no se puede quitar: cambia antes a otra.")))
    else:
        lista.append(Opcion(tr("Es tu primer protagonista: su vida no se puede quitar"), ayuda=tr("La vida del principio de la partida se queda siempre. Las demás sí se pueden quitar.")))
    return lista


def retocar(p, o=None, al_acabar=None):
    """Cambiar a un protagonista propio lo que el creador deja cambiar en una vida empezada (1.8.3): nombre, apellido,
    pronunciación y voz. o=None, el que llevas ahora."""
    app = p.app
    from . import menus_vida as mv
    n = p.vp_nombre_otro(o) if o is not None else f"{p.j.nombre} {p.j.apellido}".strip()

    def hecho(pj):
        ok, texto = p.vp_editar(o, pj)
        if ok:
            p.son("cambio_protagonista", cat="interfaz", vol=0.5)
        else:
            app.son("error")
        app.decir(texto, True)
        if ok and al_acabar is not None:
            al_acabar()
    return mv.crear_personaje(app, mv.EDITAR, hecho, p.vp_identidad(o), n)


def quitar_vida(p, o, al_acabar=None):
    """Quitar de la partida una vida que no es la primera (1.8.3). Siempre se confirma, diciendo todo lo que se pierde. No
    guarda nada por su cuenta: con «Preguntar antes de cambiar de protagonista» (de serie, sí) también se puede elegir
    quitarla y guardar ya la partida; con no, solo se quita, sin guardar, y se dice."""
    app = p.app
    motivo = p.vp_quitar_motivo(o)
    if motivo:
        app.son("error")
        app.decir(motivo, True)
        return None
    n = p.vp_nombre_otro(o)

    def hacer(guardar):
        def f():
            app.cerrar(conf)
            ok, texto = p.vp_quitar(o, guardar=guardar)
            if not ok:
                app.son("error")
            app.decir(texto, True)
            if ok and al_acabar is not None:
                al_acabar()
        return f
    perdidas = p.vp_perdidas_txt(o) + " " + p.vp_guardado_txt()
    ops = [Opcion(tr("No, que siga en la partida"), lambda: app.cerrar(conf), ayuda=tr("No se quita nada ni se guarda nada.")),
           Opcion(tr("Escuchar otra vez lo que se pierde"), lambda: app.decir(perdidas, True), ayuda=tr("Repite todo lo que se va con esa vida y cuándo guardaste por última vez.")),
           Opcion(tr("Sí, quitar a {n} sin guardar").format(n=n), hacer(False),
                  ayuda=tr("Se quita ahora de esta partida. No se guarda nada: si sales sin guardar, tu partida guardada la conserva. El próximo guardado, también el automático, ya no la tendrá."))]
    if p.cfg["preguntar_cambio_protagonista"]:
        r, donde = p.vp_destino_guardado()
        ops.append(Opcion(tr("Sí, quitar a {n} y guardar la partida en {donde}").format(n=n, donde=donde), hacer(True),
                          ayuda=tr("Se quita y se guarda al momento la partida ya sin esa vida. Lo que había en la ranura queda como copia anterior y se recupera en Cargar partida.")))
    conf = Menu(app, tr("¿Quitar a {n} de esta partida?").format(n=n), ops, intro=perdidas)
    app.son("menu_borde")
    app.abrir(conf)
    return conf


def hablar_protagonista(p, q):
    """Te has cruzado con otro de tus protagonistas en la calle y le hablas."""
    app = p.app
    o = p.vp_otro_de(q)
    if o is None:
        return False
    n = p.vp_nombre_otro(o)
    jd = o["jugador"]

    def charlar():
        app.decir(AJ.frase("frases_charla_prot", n=n, dinero=int(V._num(jd.get("dinero"), 0))), True)
        if _una_vez(p, "charla_" + o["id"]):
            p.cambiar_animo(2)

    def dar(euros):
        def f():
            if p.vp_dar_dinero(o, euros):
                app.decir(tr("Le das {e} a {n}. Ahora tiene {d}.").format(e=_euros(euros), n=n, d=_euros(V._num(jd.get("dinero"), 0))), True)
        return f

    def pedir():
        app.decir(p.vp_pedir_dinero(o), True)

    def trabajos():
        if p.mision or p.j.estrellas:
            app.son("error")
            app.decir(tr("Ahora no: termina antes lo que tienes entre manos."), True)
            return
        if not V.TRABAJOS:
            app.decir(tr("Ahora no se os ocurre nada que hacer juntos."), True)
            return
        app.abrir(Menu(app, tr("¿Qué hacéis juntos?"), [Opcion(t["nombre"], (lambda t=t: (app.cerrar(m), trabajo_juntos(p, o, t))), ayuda=t.get("desc", "")) for t in V.TRABAJOS]))

    def cambiar():
        cambiar_a(p, o, aqui=True)
    m = Menu(app, tr("Con {n}").format(n=n), [
        Opcion(tr("Charlar"), charlar, ayuda=tr("Os contáis cómo os va.")),
        Opcion(tr("Darle 50 euros"), dar(50), ayuda=tr("Lo que le des, lo tendrá cuando lleves su vida.")),
        Opcion(tr("Darle 500 euros"), dar(500), ayuda=tr("Lo que le des, lo tendrá cuando lleves su vida.")),
        Opcion(tr("Pedirle dinero"), pedir, ayuda=tr("Una vez al día te deja una parte de lo que lleva.")),
        Opcion(tr("Hacer un trabajo juntos"), trabajos, ayuda=tr("Un encargo a dos: sale mejor cuanto más sabéis los dos de lo que pide. Lo que se gana, a medias.")),
        Opcion(tr("Cambiar a su vida aquí mismo"), cambiar, ayuda=tr("Pasas a ser {n}, aquí; tu vida de ahora se queda en este sitio. El cambio no guarda tu partida: antes te pregunta si quieres guardarla.").format(n=n)),
        Opcion(tr("Despedirte"), lambda: app.cerrar(m))])
    app.abrir(m)
    return True


def trabajo_juntos(p, o, t):
    n = p.vp_nombre_otro(o)
    pasos = [x for x in t["pasos"] if isinstance(x, str) and x.strip()]
    estado = {"bonus": 0}

    def fin():
        p.pasar_horas(V._num(t.get("horas"), 2))
        ok = p.vp_trabajo_resultado(o, dict(t, exito=V._num(t.get("exito"), AJ("trabajo_exito")) + estado["bonus"]))
        pago = int(V._num(t.get("pago"), 0))
        p.j.stats["trabajos_a_dos"] = p.j.stats.get("trabajos_a_dos", 0) + 1
        if ok:
            mitad = pago // 2
            if mitad:
                p.dar_dinero(mitad)
                o["jugador"]["dinero"] = int(V._num(o["jugador"].get("dinero"), 0)) + (pago - mitad)
            p.son("mision_ok", cat="interfaz")
            p.cambiar_animo(4)
            c.final = (t.get("bien") or tr("Sale bien. Os repartís {e}: la mitad para cada uno.")).replace("{n}", n).replace("{e}", _euros(pago))
        else:
            p.son("mision_fallo", cat="interfaz")
            c.final = (t.get("mal") or tr("Sale mal y os vais con las manos vacías.")).replace("{n}", n)
            if V._num(t.get("delito"), 0) > 0:
                p.delito(V._num(t.get("delito"), 0), tr("un trabajo a dos que sale mal"), siempre=True)
    c = Escena(p, tr("{t}, con {n}").format(t=t["nombre"], n=n), al_acabar=fin)
    c.al_salir = lambda: setattr(c, "final", tr("Lo dejáis antes de empezar en serio. {n} se encoge de hombros.").format(n=n))
    mitad = len(pasos) // 2
    for k, x in enumerate(pasos):
        c.paso(AJ("seg_medio") if k else 0.3, tr("paso {k} de {t}").format(k=k + 1, t=len(pasos)), lambda x=x: c.decir(x.replace("{n}", n)))
        if k == mitad:
            c.paso(AJ("seg_corto"), tr("la decisión"), lambda: c.elegir(tr("{n} te mira: ¿cómo lo hacéis?").format(n=n), [
                (tr("Con calma, como lo habéis hablado"), tr("Sale mejor."), lambda: estado.update(bonus=10)),
                (tr("Deprisa, a lo que salga"), tr("Más arriesgado."), lambda: estado.update(bonus=-10)),
                (tr("Dejar que {n} decida").format(n=n), tr("Lo que diga."), lambda: c.decir(tr("{n} asiente y tira para delante.").format(n=n)))]))
    p.app.abrir(c)
    return c
