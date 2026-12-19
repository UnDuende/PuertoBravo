"""La ayuda de teclas y botones: Teclas y mando (F1 en el juego, el menú principal, la pausa y Opciones), por
categorías (1.8.5).

Dos partes, cada una con sus subcategorías por lo que hace cada cosa:

- El teclado: moverse a pie, conducir y vehículos, saber dónde estás, destinos y GPS, armas y combate, interactuar y
  móvil, la ayuda y el sonido, y las situaciones especiales (volar, el mar, las rampas, el paracaídas); además, las
  teclas de otras pantallas (la cabina del tren, recorrer un local por dentro, los juegos del tiempo libre, el juicio...)
  y la lista entera. Cada línea dice la tecla que tienes tú: la de serie o la que hayas puesto.
- El mando: las mismas subcategorías por función, cada acción con el botón que la hace a pie, al volante y en las
  combinaciones (la tuya si la has cambiado), las palancas, los menús y las otras pantallas, el menú de acciones con
  todo lo que no tiene botón propio, y la lista entera.

Con F1 jugando se abre primero lo del aparato con el que juegas (F1 con el teclado, el teclado; el botón de la ayuda
del mando, el mando), con lo del momento (a pie o al volante) delante, y se puede mirar el otro. Desde el menú principal,
la pausa y Opciones se elige teclado o mando. Intro entra; Escape o Volver sube un nivel.
"""
import re

import pygame

from .i18n import tr
from . import ayuda, i18n, teclado
from . import mando as mando_
from .menus import Menu, Opcion

TITULOS = {"general": tr("En cualquier momento"), "pie": tr("A pie"), "coche": tr("Al volante")}
GRUPOS = {"pie": ("pie", "general"), "coche": ("coche", "general"), "todo": ("general", "pie", "coche")}
_K = pygame
_CAT = {cid: (titulo, que, set(teclas)) for cid, titulo, que, teclas in teclado.CATEGORIAS}

# Las subcategorías del teclado para consultar: (id, título, explicación, teclas). Se reparten por la tecla de cada línea
# de la ayuda; al volante, las teclas de conducir van a «Conducir y vehículos» aunque a pie hagan otra cosa.
CATEGORIAS = (
    ("moverse", tr("Moverse a pie"), tr("Caminar, correr, agacharte, cambiar cómo te mueves y el tiempo lento."), _CAT["moverse"][2]),
    ("conducir", tr("Conducir y vehículos"), tr("Subir y bajar, acelerar y frenar, la conducción asistida o libre, la velocidad fija, el nitro, la sirena, las ventanillas, el motor y la radio."),
     _CAT["vehiculos"][2]),
    ("orientarse", _CAT["orientarse"][0], _CAT["orientarse"][1], _CAT["orientarse"][2]),
    ("destinos", _CAT["destinos"][0], _CAT["destinos"][1], _CAT["destinos"][2]),
    ("combate", _CAT["combate"][0], _CAT["combate"][1], _CAT["combate"][2] | {_K.K_1, _K.K_2, _K.K_3, _K.K_4, _K.K_5, _K.K_6, _K.K_7, _K.K_8, _K.K_9, _K.K_LCTRL}),
    ("gente", tr("Interactuar, móvil, gente y partida"), tr("Intro para entrar, recoger y hablar; el móvil, hablar con la gente, los mensajes a otros jugadores y el guardado rápido."),
     _CAT["gente"][2] | {_K.K_RETURN}),
    ("ayuda", tr("Ayuda, pausa y sonido"), tr("La pausa, esta ayuda, aprender las teclas, pregúntale al juego, el volumen de la música y la marca en el registro."),
     {_K.K_ESCAPE, _K.K_F1, _K.K_F7, _K.K_F8, _K.K_F12}),
)
# Al volante, estas teclas son de conducir (acelerar, frenar, girar, el freno de mano, la velocidad, el carril, la acera,
# el nitro, el motor, la media vuelta, la velocidad fija, la sirena, la radio, el claxon).
CONDUCIR = {_K.K_UP, _K.K_DOWN, _K.K_LEFT, _K.K_RIGHT, _K.K_SPACE, _K.K_w, _K.K_a, _K.K_d, _K.K_s, _K.K_e, _K.K_u, _K.K_END, _K.K_F2, _K.K_p, _K.K_r, _K.K_h,
            _K.K_x}
ESPECIALES = ("especiales", tr("Situaciones especiales: volar, el mar, las rampas y el paracaídas"),
              tr("Lo que se hace distinto en un helicóptero o una avioneta, en un barco, en las rampas, con la frenada automática y en caída libre."))


def _solo():
    return tr("Solo informa: Intro lo vuelve a leer. Las teclas se cambian en Opciones, Teclas y mando.")


_FIJAS = {"f1": _K.K_F1, "f12": _K.K_F12, "escape": _K.K_ESCAPE, "esc": _K.K_ESCAPE, "intro": _K.K_RETURN, "enter": _K.K_RETURN,
          "control": _K.K_LCTRL, "ctrl": _K.K_LCTRL, "strg": _K.K_LCTRL, "home": _K.K_HOME, "end": _K.K_END, "space": _K.K_SPACE, "tab": _K.K_TAB,
          "backspace": _K.K_BACKSPACE}


def _codigo(etiqueta):
    """La tecla que nombra una etiqueta, también las que no se pueden cambiar (F1, F12, Escape, Intro, Control) y los
    nombres en inglés que usan algunas traducciones («Home 键») y el «Strg» de los teclados alemanes."""
    e = etiqueta.strip().lower()
    for fin in ("键", "鍵", " key"):
        e = e[:-len(fin)].strip() if e.endswith(fin) else e
    return _FIJAS.get(e) or teclado._codigo(e)


def _clave(etiqueta):
    """La tecla por la que se clasifica una línea de la ayuda: la que nombra, o la principal de una combinación
    («Mayúsculas R», la R; «Flechas», las flechas). None si no nombra ninguna conocida."""
    k = _codigo(etiqueta)
    if k is not None:
        return k
    trozos = [t for t in re.split(r"[\s,+/]+", etiqueta.strip()) if t]
    if any(t.lower().startswith(("flecha", "arrow", "strzał", "seta", "mũi", "стрел", "pfeil")) for t in trozos) or "方向" in etiqueta:
        return pygame.K_UP
    for t in reversed(trozos):
        k = _codigo(t)
        if k is not None:
            return k
    return None


def lineas(cfg, grupos):
    """[(código de la tecla o None, contexto, texto)] de las teclas de esos contextos, con la tecla que hayas puesto tú."""
    out = []
    for g in grupos:
        for tecla, que in ayuda.TECLAS[g]:
            k = _codigo(tecla)
            if k is None:                                # «Mayúsculas T» traducida: se clasifica por la etiqueta en español,
                orig = i18n.original(tecla)              # igual en todos los idiomas
                k = _codigo(orig)
                clave = k if k is not None else _clave(orig)
            else:
                clave = k
            if k is not None and teclado.tecla_de(cfg, k) != k:
                tecla = teclado.nombre(teclado.tecla_de(cfg, k)).capitalize()        # la ayuda dice la tecla que has puesto tú
            out.append((clave, g, f"{TITULOS[g]}. {tecla}: {que}."))
    return out


def categoria_de(k, g):
    """La subcategoría de una línea: por su tecla y, al volante, las de conducir en conducir."""
    if k is None:
        return ESPECIALES[0]
    if g == "coche" and k in CONDUCIR:
        return "conducir"
    for cid, _t, _q, teclas in CATEGORIAS:
        if k in teclas:
            return cid
    return "otras"


def por_categorias(cfg, grupos):
    """[(título, explicación, [textos])]: las teclas de esos contextos, por subcategorías, en su orden."""
    todas = lineas(cfg, grupos)
    orden = [(cid, t, q) for cid, t, q, _ in CATEGORIAS] + [ESPECIALES, ("otras", tr("Otras teclas"), tr("Las que no encajan en ningún otro bloque."))]
    bloques = []
    for cid, titulo, que in orden:
        dentro = [texto for k, g, texto in todas if categoria_de(k, g) == cid]
        if dentro:
            bloques.append((titulo, que, dentro))
    return bloques


def otras_pantallas():
    """[(título, explicación, [textos] o [(subtítulo, [textos])])]: las teclas de las pantallas aparte."""
    def f(lista):
        return [f"{tecla}: {que}." for tecla, que in lista]
    a, b = mando_.boton_txt("a"), mando_.boton_txt("b")
    ocio = [(ayuda.TITULOS_OCIO.get(g, g), f(lista)) for g, lista in ayuda.TECLAS_OCIO.items()]
    return [
        (tr("Recorriendo una casa, un local o una tienda por dentro"), tr("Estas teclas valen al recorrer un sitio por dentro y no se cambian."), f(ayuda.TECLAS_RECORRIDO)),
        (tr("En la cabina de un tren o de un tranvía"), tr("Estas teclas valen dentro de la cabina y no se cambian."), f(ayuda.TECLAS_CABINA)),
        (tr("Conduciendo la carretera entre localidades"), tr("Estas teclas valen en el viaje por carretera y no se cambian."), f(ayuda.TECLAS_CARRETERA)),
        (tr("En los juegos del tiempo libre"), tr("Dentro de cada juego del tiempo libre, F1 dice sus teclas. Con el mando, la cruceta son las flechas, {a} es Intro y {b}, Escape.").format(a=a, b=b), ocio),
        (tr("En el juicio y en las escenas de la cárcel"), tr("El juez de guardia, el juicio, el ingreso, las peleas, las visitas y la fuga. Dentro, F1 dice estas teclas."), f(ayuda.TECLAS_JUSTICIA)),
        (tr("En un juego de la consola"), tr("La consola se compra desde el salón de casa. Dentro de cada juego, F1 dice estas teclas."), f(ayuda.TECLAS_CONSOLA)),
        (tr("En una ceremonia de la iglesia"), tr("La misa, la confesión, la boda, la procesión, el coro, los bautizos y los funerales. Dentro, F1 dice estas teclas. Con el mando, {a} es Intro y {b}, Escape.").format(a=a, b=b),
         f(ayuda.TECLAS_CEREMONIA)),
        (tr("En un partido, una clase, un examen o un audiolibro"), tr("El fútbol en el estadio o por la radio, las clases y los exámenes de la universidad y los libros de la biblioteca. Dentro, F1 dice estas teclas."),
         f(ayuda.TECLAS_ESCENA)),
        (tr("En un partido desde la grada del estadio"), tr("Además de las de un partido: la vuvuzela y el menú de la grada. Con el mando, {lt} toca la vuvuzela y {rb} abre el menú de la grada.").format(lt=mando_.boton_txt("lt"), rb=mando_.boton_txt("rb")),
         f(ayuda.TECLAS_GRADA[len(ayuda.TECLAS_ESCENA):])),
        (tr("En la mina, el campo y el ferry"), tr("Los turnos de la mina, las faenas del campo y los trabajos del ferry. Dentro, F1 dice las teclas de cada uno."), f(ayuda.TECLAS_FAENA)),
        (tr("En un turno en el taller"), tr("El oficio de mecánico, tu propio taller, las mejoras que montas tú y las restauraciones. Dentro, F1 dice estas teclas."), f(ayuda.TECLAS_TALLER)),
    ]


# ====================================================================== el mando
_DONDE = {"pie": tr("a pie"), "coche": tr("al volante")}


def _sitio(md, ctx, b):
    """«a pie, gatillo derecho» o «al volante, botón Vista mantenido más X»."""
    base = ctx.replace("_combo", "")
    if ctx.endswith("_combo"):
        return tr("{donde}, {mod} mantenido más {boton}").format(donde=_DONDE[base], mod=md.nombre_boton(mando_.COMBINAR), boton=md.nombre_boton(b))
    return tr("{donde}, {boton}").format(donde=_DONDE[base], boton=md.nombre_boton(b))


def donde_accion(md, a):
    """Dónde hace el mando esta acción: [(contexto, botón)], en el orden de los botones."""
    out, vistas = [], set()
    for ctx in ("pie", "coche", "pie_combo", "coche_combo"):
        for b in mando_.ORDEN_BOTONES:
            if ctx.endswith("_combo") and b == mando_.COMBINAR:
                continue
            if md.mapa.get(ctx, {}).get(b) == a and (ctx, a, b in ("touchpad", "misc")) not in vistas:
                vistas.add((ctx, a, b in ("touchpad", "misc")))
                out.append((ctx, b))
    return out


def _en_menu_acciones(a):
    _q, tecla, mod, _m = mando_.ACCIONES.get(a, mando_.ACCIONES["nada"])
    return any(t == tecla and m == mod for _f, t, m, *_r in mando_.MENU_ACCIONES)


def linea_accion(md, a):
    que = mando_.ACCIONES[a][0]
    sitios = donde_accion(md, a)
    if sitios:
        return tr("{que}: {donde}.").format(que=que[:1].upper() + que[1:], donde="; ".join(_sitio(md, c, b) for c, b in sitios))
    if _en_menu_acciones(a):
        return tr("{que}: sin botón propio; está en el menú de acciones.").format(que=que[:1].upper() + que[1:])
    return tr("{que}: sin botón; ponle uno en Opciones, Teclas y mando.").format(que=que[:1].upper() + que[1:])


def botones_cambiados(md):
    """Frases con los botones que no hacen lo de serie."""
    out = []
    for ctx in ("pie", "coche", "pie_combo", "coche_combo"):
        serie = mando_.POR_DEFECTO.get(ctx, {})
        for b in mando_.ORDEN_BOTONES:
            a = md.mapa.get(ctx, {}).get(b, "nada")
            if a != serie.get(b, "nada") and not (ctx.endswith("_combo") and b == mando_.COMBINAR):
                out.append(tr("{sitio}: {que}, antes {antes}.").format(sitio=_sitio(md, ctx, b)[:1].upper() + _sitio(md, ctx, b)[1:], que=mando_.ACCIONES.get(a, mando_.ACCIONES["nada"])[0],
                                                                     antes=mando_.ACCIONES.get(serie.get(b, "nada"), mando_.ACCIONES["nada"])[0]))
    return out


def mando_por_categorias(md):
    """[(título, explicación, [textos])]: lo que hace el mando, por subcategorías."""
    bloques = []
    for titulo, que, ids in mando_.por_categorias():
        dentro = [linea_accion(md, a) for a in ids if a != "nada"]
        if dentro:
            bloques.append((titulo, que, dentro))
    palancas = [mando_.rellenar(t) + "." for c in ("pie", "coche") for t in [tr("{d}: ").format(d=_DONDE[c].capitalize()) + x for x in mando_.PALANCAS_AYUDA[c]]]
    bloques.append((tr("Las palancas"), tr("Lo que hacen las dos palancas a pie y al volante: caminar, el escáner, el volante, el carril, la radio y el nitro."), palancas))
    bloques.append((tr("En los menús y en otras pantallas"), tr("Cómo se mueve uno por los menús con el mando, y los botones de las pantallas aparte: el vuelo, la cabina del tren, el taller, la mina, los juegos, tu casa por dentro y escribir."),
                    [mando_.rellenar(t) + "." for t in mando_.PALANCAS_AYUDA["menu"]]))
    acciones = [f"{f}." + (f" {e}" if e else "") for f, _t, _m, *r in mando_.MENU_ACCIONES for e in [r[2] if len(r) > 2 else None]]
    abre = [s for s in donde_accion(md, "menu_acciones")]
    como = ("; ".join(_sitio(md, c, b) for c, b in abre)) if abre else tr("ningún botón: ponle uno en Opciones")
    bloques.append((tr("El menú de acciones: lo que no tiene botón propio"), tr("Se abre con {como}. Trae todo lo que el mando no tiene en un botón.").format(como=como), acciones))
    return bloques


# ====================================================================== los menús
def _lista(app, titulo, textos, explicacion):
    """Un submenú que solo informa: cada línea, una tecla o un botón; al final, Volver."""
    def abrir():
        ops = [Opcion(t, ayuda=explicacion) for t in textos]
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a la lista de categorías. Escape hace lo mismo.")))
        m = Menu(app, titulo, ops, intro=tr("{n} líneas. Recorre la lista con las flechas. Escape o Volver, a las categorías").format(n=len(textos)))
        app.abrir(m)
    return abrir


def _grupos(app, titulo, bloques, intro):
    """Un menú de categorías: cada una abre su lista (o, si trae subgrupos, otro menú de categorías)."""
    def abrir():
        app.abrir(Menu(app, titulo, _ops_grupos(app, bloques, lambda: m), intro=intro))
        m = app.pila[-1]
    return abrir


def _ops_grupos(app, bloques, menu):
    ops = []
    for t, explicacion, dentro in bloques:
        if dentro and isinstance(dentro[0], tuple):              # subgrupos: los juegos del tiempo libre
            sub = [(st, explicacion, textos) for st, textos in dentro]
            ops.append(Opcion(tr("{t}: {n}").format(t=t, n=len(sub)), _grupos(app, t, sub, tr("Elige un juego con Intro. Escape o Volver, atrás")), ayuda=explicacion))
        else:
            ops.append(Opcion(tr("{t}: {n}").format(t=t, n=len(dentro)), _lista(app, t, dentro, explicacion), ayuda=explicacion + " " + tr("Intro abre la lista.")))
    ops.append(Opcion(tr("Volver"), lambda: app.cerrar(menu()), ayuda=tr("Sube un nivel. Escape hace lo mismo.")))
    return ops


def _ops_teclado(app, contexto):
    """Las subcategorías del teclado: las del momento primero y, jugando, las del otro modo y las otras pantallas."""
    cfg = app.cfg
    grupos = GRUPOS.get(contexto, GRUPOS["todo"])
    ops = []
    cambios = teclado.cambios(cfg)
    if cambios:
        ops.append(Opcion(tr("Las teclas que has cambiado: {n}").format(n=len(cambios)),
                          _lista(app, tr("Las teclas que has cambiado"), [tr("Tecla cambiada. {c}.").format(c=c) for c in cambios],
                                 tr("Una tecla que has cambiado tú. Se cambia o se restablece en Opciones, Teclas y mando.")),
                          ayuda=tr("Las funciones que tienes con una tecla distinta de la original.")))
    for titulo, que, textos in por_categorias(cfg, grupos):
        ops.append(Opcion(tr("{t}: {n} teclas").format(t=titulo, n=len(textos)), _lista(app, titulo, textos, que),
                          ayuda=que + " " + tr("Intro abre la lista de sus teclas.")))
    if contexto in ("pie", "coche"):                             # lo del otro modo, por si lo quieres mirar
        otro = "coche" if contexto == "pie" else "pie"
        ops.append(Opcion(tr("Las teclas al volante") if otro == "coche" else tr("Las teclas a pie"),
                          _grupos(app, TITULOS[otro], por_categorias(cfg, (otro,)), tr("Las teclas por categorías. Intro entra en una; Escape o Volver, atrás")),
                          ayuda=tr("Las de cuando no estás en este modo, por las mismas categorías.")))
    ops.append(Opcion(tr("En otras pantallas"), _grupos(app, tr("En otras pantallas"), otras_pantallas(), tr("Las teclas de las pantallas aparte. Intro entra; Escape o Volver, atrás")),
                      ayuda=tr("Recorrer un sitio por dentro, la cabina del tren, los juegos del tiempo libre, el juicio, la consola, la iglesia, los partidos y las clases, la mina y el taller.")))
    ops.append(Opcion(tr("Todas las teclas, en una sola lista"), _lista(app, tr("Todas las teclas"), [t for _k, _g, t in lineas(cfg, grupos)], _solo()),
                      ayuda=tr("Las mismas teclas de las categorías, todas seguidas, como antes.")))
    return ops


def _ops_mando(app):
    md = app.mando
    ops = []
    cambiados = botones_cambiados(md)
    if cambiados:
        ops.append(Opcion(tr("Los botones que has cambiado: {n}").format(n=len(cambiados)),
                          _lista(app, tr("Los botones que has cambiado"), cambiados, tr("Un botón que hace otra cosa que la de serie. Se cambia o se restablece en Opciones, Teclas y mando.")),
                          ayuda=tr("Los botones que tienes con una acción distinta de la original.")))
    for titulo, que, textos in mando_por_categorias(md):
        ops.append(Opcion(tr("{t}: {n}").format(t=titulo, n=len(textos)), _lista(app, titulo, textos, que), ayuda=que + " " + tr("Intro abre la lista.")))
    ops.append(Opcion(tr("Todos los botones, en una sola lista"), _lista(app, tr("Todos los botones"), md.lineas_ayuda(),
                                                                         tr("Lo que hace este botón del mando. Los botones se cambian en Opciones, Teclas y mando.")),
                      ayuda=tr("Cada botón y lo que hace, a pie, al volante, con la combinación y en los menús, todos seguidos.")))
    return ops


def _intro_mando(app):
    md = app.mando
    return (tr("Mando conectado: {n}").format(n=md.nombre) if md.conectado else tr("Sin mando conectado: los nombres son los de la nomenclatura elegida")) + ". " + \
        tr("Las acciones van por categorías: Intro entra en una y Escape o Volver sale")


def abrir_teclado(app, contexto="todo"):
    def ops():
        return _ops_teclado(app, contexto) + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Sube un nivel. Escape hace lo mismo."))]
    m = Menu(app, tr("El teclado"), ops, intro=tr("Las teclas van por categorías: Intro entra en una y Escape o Volver sale. Cada línea dice tu tecla: la de serie o la que hayas puesto"))
    app.abrir(m)


def abrir_mando(app):
    def ops():
        return _ops_mando(app) + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Sube un nivel. Escape hace lo mismo."))]
    m = Menu(app, tr("El mando"), ops, intro=_intro_mando(app))
    app.abrir(m)


def abrir(app, contexto, con_mando=None):
    """Teclas y mando. contexto «pie» o «coche» (F1 jugando: lo del aparato con el que juegas primero, con lo de ese
    momento delante, y el otro aparato en su opción) o «todo» (menú principal, pausa y Opciones: eliges teclado o mando)."""
    md = app.mando
    if contexto in ("pie", "coche"):
        mando_primero = bool(md.conectado) if con_mando is None else bool(con_mando)
        if mando_primero:
            def ops():
                return _ops_mando(app) + [
                    Opcion(tr("El teclado"), lambda: abrir_teclado(app, contexto), ayuda=tr("Las teclas por categorías, por si juegas también con el teclado o quieres saberlas.")),
                    Opcion(tr("Volver al juego"), lambda: app.cerrar(m), ayuda=tr("Cierra la ayuda. Escape hace lo mismo."))]
            m = Menu(app, tr("Ayuda del mando"), ops, intro=_intro_mando(app))
        else:
            def ops():
                return _ops_teclado(app, contexto) + [
                    Opcion(tr("El mando"), lambda: abrir_mando(app), ayuda=tr("Los botones del mando por categorías, aunque no tengas uno conectado, con tu asignación de ahora.")),
                    Opcion(tr("Volver al juego"), lambda: app.cerrar(m), ayuda=tr("Cierra la ayuda. Escape hace lo mismo."))]
            m = Menu(app, tr("Ayuda de teclas"), ops,
                     intro=tr("Las teclas van por categorías, con lo de ahora primero: Intro entra en una y Escape o Volver sale, hasta volver a donde estabas"))
        app.abrir(m)
        return
    ops = [Opcion(tr("El teclado"), lambda: abrir_teclado(app), ayuda=tr("Todas las teclas por categorías: moverse, conducir, orientarse, destinos, combate, gente, la ayuda y las situaciones especiales, "
                                                                    "y las de otras pantallas. Cada una dice tu tecla: la de serie o la que hayas puesto.")),
           Opcion(tr("El mando"), lambda: abrir_mando(app), ayuda=tr("Lo que hace cada botón, por las mismas categorías, a pie, al volante y con las combinaciones; las palancas, los menús y el menú de acciones. "
                                                                 "Con tu asignación: la de serie o la que hayas puesto.")),
           Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Cierra la ayuda. Escape hace lo mismo."))]
    m = Menu(app, tr("Teclas y mando"), ops, intro=tr("Elige teclado o mando. Dentro, todo va por categorías"))
    app.abrir(m)
