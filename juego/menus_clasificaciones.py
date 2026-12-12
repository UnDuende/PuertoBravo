"""Los menús de las clasificaciones y del Salón de la Fama (issue 165).

- Desde el menú principal, «Clasificaciones»: la local (las partidas de este ordenador, sin verificar) y la de los
  servidores de tu lista, preguntada a todos a la vez sin entrar, con un tiempo corto, un tono de espera y Escape para
  cancelar. De cada servidor se dice una frase: sus tablas, que las tiene apagadas, que es de una versión anterior o que no
  contesta.
- Dentro de la partida, desde el móvil, y en el menú En línea de un servidor: la de ese servidor (o la local sin conexión),
  con tu sitio en ellas y borrar tu historial.
- El Salón de la Fama de las plazas: los tres primeros de las tablas principales, el récord de la semana y qué mide cada una.

Cada tabla: puesto, nombre, puntuación y fecha en cada fila; Intro abre la ficha de quien sale en ella; «A mi alrededor»
enseña tu puesto y los de cerca; filtros por temporada, si el servidor tiene, y por ciudad. Las cuentas están en
clasificaciones.py; el subsistema de la partida, en clasif_partida.py.
"""
import random
import threading

import pygame

from . import clasificaciones as C
from . import clasificaciones_red as R
from . import portapapeles, registro
from . import VERSION
from .i18n import tr, tr_servidor
from .menus import Menu, Opcion

TEMPORADA_TXT = {"siempre": tr("de siempre"), "actual": tr("la temporada en marcha")}


# ====================================================================== esperar sin parar el juego
class Espera:
    """Mientras se pregunta a uno o varios servidores: el juego sigue respondiendo, suena el tono de espera, cualquier tecla
    dice cómo va, F1 lo explica y Escape cancela. `trabajos` se hacen a la vez, cada uno en su hilo; `sondeo()` se mira en
    cada fotograma hasta que devuelve algo. Al acabar, o al pasar `limite` segundos, se cierra y llama a hecho(resultado)."""
    pausa_mundo = True
    CADA_TONO = 2.0

    def __init__(self, app, que, hecho, limite, trabajos=None, sondeo=None):
        self.app, self.que, self.hecho, self.limite = app, que, hecho, float(limite)
        self.trabajos, self.sondeo = list(trabajos or []), sondeo
        self.resultados = [None] * len(self.trabajos)
        self.listos = [False] * len(self.trabajos)
        self.t, self.t_tono = 0.0, self.CADA_TONO
        self.acabado = False
        self.empezado = False

    def _hilo(self, k):
        try:
            self.resultados[k] = self.trabajos[k]()
        except Exception:                                 # frontera del hilo: se registra y cuenta como que no contesta
            registro.excepcion("red", "Fallo al pedir las clasificaciones a un servidor")
        self.listos[k] = True

    def al_entrar(self):
        if self.empezado:
            self.app.decir(self._estado(), True)
            return
        self.empezado = True
        self.app.decir(tr("{que}. Escape cancela.").format(que=self.que), True)
        for k in range(len(self.trabajos)):
            threading.Thread(target=self._hilo, args=(k,), daemon=True).start()

    def _estado(self):
        if self.trabajos:
            return tr("Han contestado {n} de {total}. Escape cancela.").format(n=sum(self.listos), total=len(self.trabajos))
        return tr("Esperando al servidor. Escape cancela.")

    def ayuda(self):
        return tr("Se pregunta a los servidores por sus clasificaciones, sin entrar en ellos. El tono flojo quiere decir que sigue esperando. "
                  "Cualquier tecla dice cuántos han contestado. Escape cancela. Como mucho, unos segundos.")

    def tecla(self, ev):
        if ev.key == pygame.K_ESCAPE:
            self.acabado = True
            self.app.cerrar(self)
            self.app.son("menu_atras")
            self.app.decir(tr("Cancelado."), True)
        elif ev.key == pygame.K_F1:
            self.app.decir(self.ayuda(), True)
        else:
            self.app.decir(self._estado(), True)

    def _terminar(self, resultado):
        self.acabado = True
        self.app.cerrar(self)
        self.hecho(resultado)

    def actualizar(self, dt):
        if self.acabado:
            return
        self.t += dt
        if self.sondeo is not None:
            r = self.sondeo()
            if r is not None:
                return self._terminar(r)
        elif all(self.listos):
            return self._terminar(list(self.resultados))
        if self.t >= self.limite:
            return self._terminar(None if self.sondeo is not None else list(self.resultados))
        self.t_tono -= dt
        if self.t_tono <= 0:
            self.t_tono = self.CADA_TONO
            self.app.son("espera_servidor", vol=0.5)


def _a_la_vez(app, que, trabajos, hecho, limite):
    """Hace los trabajos a la vez, con la pantalla de espera. En las pruebas, salvo que pidan los hilos, uno tras otro."""
    if app.pruebas and not getattr(app, "conectar_en_hilo", False):
        app.decir(que, True)
        return hecho([f() for f in trabajos])
    app.abrir(Espera(app, que, hecho, limite, trabajos=trabajos))


# ====================================================================== desde el menú principal
def principal(app):
    m = Menu(app, tr("Clasificaciones"), [
        Opcion(tr("Local, sin verificar"), lambda: abrir_local(app),
               ayuda=tr("Las partidas guardadas en este ordenador, comparadas entre sí. No se suben a ningún sitio ni las comprueba nadie: por eso son sin verificar. "
                        "Una partida con trucos, o con reglas que la ponen fácil, sale aparte.")),
        Opcion(tr("De los servidores"), lambda: de_servidores(app),
               ayuda=tr("Pregunta a la vez a cada servidor de tu lista de Jugar en un servidor por sus clasificaciones, sin entrar. Las calcula cada servidor con "
                        "lo que él guarda y comprueba, y solo salen los jugadores que lo han autorizado. De cada uno se dice si las tiene, si las tiene apagadas, "
                        "si es de una versión anterior o si no contesta.")),
        Opcion(tr("Qué son las clasificaciones"),
               ayuda=tr("Cada tabla mide una sola cosa (la historia, la exploración, la fortuna, las carreras...) y dice cómo se desempata. Cada fila dice el puesto, "
                        "el nombre, la puntuación y la fecha; Intro abre la ficha de quien sale en ella. Son solo honor: títulos e insignias, nunca dinero ni ventajas. "
                        "No cuenta el tiempo jugado. En la plaza central de cada ciudad grande está el Salón de la Fama.")),
    ], intro=tr("Elige cuáles quieres ver. F1 explica cada opción"))
    app.abrir(m)


def abrir_local(app, p=None, ciudad=None):
    """La clasificación local. Con una partida sin conexión, la de ahora cuenta con lo que llevas."""
    if not app.cfg["clasificaciones"]:
        app.son("error")
        app.decir(tr("La clasificación local está apagada. Se enciende en Opciones, Jugar en línea."), True)
        return
    actual = p.sis.clasif.actual_guardable() if p is not None else None
    resp = C.local(app.datos, actual, ciudad, actual.get("id_partida") if actual else None)
    ver(app, resp, lambda filtro: abrir_local(app, p, filtro.get("ciudad")))


def de_servidores(app):
    lista = [s for s in app.cfg["servidores"] if isinstance(s, dict) and s.get("dir")]
    if not lista:
        app.son("error")
        app.decir(tr("Todavía no tienes ningún servidor en la lista. Se añaden en Jugar en un servidor."), True)
        return

    def preguntar(s, filtro=None):
        return lambda: R.consultar(s, filtro, pub=R.mi_pub())

    def hecho(resultados):
        if resultados is None:
            return
        ops = []
        for s, r in zip(lista, resultados):
            estado, resp = r if isinstance(r, tuple) else (R.NO_CONTESTA, None)
            ops.append(_opcion_servidor(app, s, estado, resp, preguntar))
        app.son("menu_ok")
        app.abrir(Menu(app, tr("Clasificaciones de los servidores"), ops, intro=tr("Uno por servidor de tu lista. Intro abre sus tablas")))
    _a_la_vez(app, tr("Preguntando a {n} servidores por sus clasificaciones").format(n=len(lista)) if len(lista) > 1 else
              tr("Preguntando a {nombre} por sus clasificaciones").format(nombre=lista[0].get("nombre") or lista[0]["dir"]),
              [preguntar(s) for s in lista], hecho, R.TIEMPO * 2 + 2)


def frase_estado(nombre, estado):
    return {R.APAGADAS: tr("{nombre}: tiene las clasificaciones apagadas."),
            R.ANTIGUO: tr("{nombre}: es de una versión anterior, sin clasificaciones."),
            R.NO_CONTESTA: tr("{nombre}: no contesta.")}.get(estado, tr("{nombre}: no contesta.")).format(nombre=nombre)


def _opcion_servidor(app, s, estado, resp, preguntar):
    nombre = s.get("nombre") or s.get("dir")
    if estado != R.BIEN:
        return Opcion(frase_estado(nombre, estado), ayuda=tr("Este servidor no enseña clasificaciones ahora. Prueba más tarde, o pregunta a quien lo lleva."))

    def cambiar(filtro):
        def llega(rs):
            if not rs or not isinstance(rs[0], tuple) or rs[0][0] != R.BIEN:
                app.son("error")
                app.decir(frase_estado(nombre, rs[0][0] if rs and isinstance(rs[0], tuple) else R.NO_CONTESTA), True)
                return
            ver(app, rs[0][1], cambiar)
        _a_la_vez(app, tr("Preguntando a {nombre} por sus clasificaciones").format(nombre=nombre), [preguntar(s, filtro)], llega, R.TIEMPO * 2 + 2)
    n = len(resp.get("tablas") or [])
    return Opcion(tr("{nombre}: {n} tablas").format(nombre=nombre, n=n) if n != 1 else tr("{nombre}: una tabla").format(nombre=nombre),
                  lambda: ver(app, resp, cambiar), ayuda=tr("Intro abre sus clasificaciones, tal como las calcula el servidor."))


# ====================================================================== dentro de la partida
def en_partida(p):
    """Desde el móvil: la del servidor en que juegas o, sin conexión, la local."""
    app = p.app
    if not getattr(p, "en_servidor", False):
        return abrir_local(app, p)
    c = p.sis.clasif.info()
    if c is None:
        app.son("error")
        return p.decir(tr("Este servidor es de una versión anterior y no tiene clasificaciones."), True)
    if not c.get("activa"):
        app.son("error")
        return p.decir(tr("Este servidor tiene las clasificaciones apagadas."), True)
    del_servidor(p, {})


def del_servidor(p, filtro):
    """Las tablas del servidor en que juegas, con ese filtro; al cambiar de filtro, se vuelven a pedir."""
    pedir_al_servidor(p, filtro, lambda resp: ver(p.app, resp, lambda otro: del_servidor(p, otro), p))


def pedir_al_servidor(p, filtro, hecho):
    app, sis = p.app, p.sis.clasif
    if sis.pedir(filtro) is None:
        app.son("error")
        return p.decir(tr("No hay conexión con el servidor."), True)

    def llega(resp):
        if resp is None:
            app.son("error")
            return p.decir(tr("El servidor no ha contestado. Prueba otra vez dentro de un momento."), True)
        if not resp.get("activa"):
            app.son("error")
            return p.decir(tr("Este servidor tiene las clasificaciones apagadas."), True)
        hecho(resp)
    app.abrir(Espera(app, tr("Pidiendo las clasificaciones al servidor"), llega, C.ESPERA_SERVIDOR, sondeo=lambda: sis.respuesta))


def preguntar_permiso(p):
    """La primera vez en un servidor con clasificaciones: si quieres aparecer y cómo. Escape lo deja sin contestar."""
    app = p.app

    def poner(v):
        def f():
            app.cerrar(m)
            p.sis.clasif.poner_permiso(v)
        return f
    app.son("notificacion")
    m = Menu(app, tr("Este servidor tiene clasificaciones. ¿Quieres aparecer en ellas?"), [
        Opcion(tr("Sí, con mi nombre"), poner("nombre"), ayuda=tr("Tu nombre de jugador sale en las tablas en las que tengas algo, con tu puesto y tu puntuación.")),
        Opcion(tr("Sí, como anónimo"), poner("anonimo"), ayuda=tr("Sales en las tablas, pero con el nombre Anónimo: nadie sabe que eres tú.")),
        Opcion(tr("No aparecer"), poner("no"), ayuda=tr("No sales en ninguna tabla de este servidor.")),
        Opcion(tr("Ahora no, decidir más tarde"), lambda: app.cerrar(m),
               ayuda=tr("Mientras no contestes, no apareces. Lo decides cuando quieras desde el móvil, en Clasificaciones, Tu sitio.")),
    ], intro=tr("Las calcula el servidor con lo que él guarda; nunca enseña tu dirección ni nada de tu cuenta. Lo puedes cambiar cuando quieras"))
    app.abrir(m)


# ====================================================================== las tablas
def _cabecera(resp):
    if resp.get("local"):
        return tr("Local, sin verificar: las partidas de este ordenador")
    t = resp.get("temporadas") or {}
    txt = tr("{nombre}, tal como lo calcula el servidor").format(nombre=tr_servidor(str(resp.get("nombre") or "")))
    if t.get("si"):
        txt += ". " + tr("Temporada {n}, de {d} días").format(n=t.get("actual"), d=t.get("dias"))
    return txt


def _ciclo(valores, actual, d):
    k = valores.index(actual) if actual in valores else 0
    return valores[(k + d) % len(valores)]


def ver(app, resp, cambiar=None, p=None):
    """Las tablas de una clasificación, con sus filtros. `cambiar(filtro)` vuelve a pedirla con otro filtro."""
    datos = app.datos
    filtro = dict(resp.get("filtro") or {})
    elegido = dict(filtro)
    temp = resp.get("temporadas") or {}
    temporadas = ["siempre"] + (["actual"] + list(temp.get("pasadas") or []) if temp.get("si") else [])
    ciudades = [None] + [c.get("id") for c in resp.get("ciudades") or []]
    nombre_ciudad = {c.get("id"): tr_servidor(str(c.get("nombre"))) for c in resp.get("ciudades") or []}

    def temp_txt(v):
        return TEMPORADA_TXT.get(v) or tr("la temporada {n}, ya cerrada").format(n=v)

    def aplicar():
        app.cerrar(m)
        cambiar(elegido)

    def ops():
        out = [Opcion(_cabecera(resp), ayuda=tr("De dónde salen estas tablas. Las locales comparan tus partidas guardadas; las de un servidor las calcula él."))]
        for ident in resp.get("tablas") or []:
            t = C.tabla(datos, ident)
            out.append(Opcion(lambda ident=ident: C.podio_txt(datos, resp, ident), lambda ident=ident: ver_tabla(app, resp, ident),
                              ayuda=" ".join(x for x in (t.get("descripcion"), t.get("desempate"), tr("Intro la abre entera.")) if x)))
        out.append(Opcion(lambda: C.record_semana_txt(datos, resp), ayuda=tr("Cada semana se destaca el primero de otra tabla.")))
        if cambiar is not None and len(temporadas) > 1:
            out.append(Opcion(lambda: tr("Ver: {t}").format(t=temp_txt(elegido.get("temporada") or "siempre")), aplicar,
                              ajuste=lambda d: elegido.__setitem__("temporada", _ciclo(temporadas, elegido.get("temporada") or "siempre", d)),
                              ayuda=tr("Con las flechas izquierda y derecha eliges: la clasificación de siempre, la de la temporada en marcha o la foto de una "
                                       "temporada ya cerrada. Intro la pide.")))
        if cambiar is not None and resp.get("por_ciudad") and len(ciudades) > 1:
            out.append(Opcion(lambda: tr("Ciudad: {c}").format(c=nombre_ciudad.get(elegido.get("ciudad")) or tr("todas")), aplicar,
                              ajuste=lambda d: elegido.__setitem__("ciudad", _ciclo(ciudades, elegido.get("ciudad"), d)),
                              ayuda=tr("Con las flechas eliges una ciudad o todas, e Intro la pide. Solo cambian las tablas que se reparten por ciudad: {t}.").format(
                                  t=", ".join(C.tabla(datos, x)["nombre"] for x in resp.get("por_ciudad") or []))))
        out.append(Opcion(tr("Copiar el resumen al portapapeles"), lambda: copiar(app, texto_resumen(datos, resp), tr("El resumen")),
                          ayuda=tr("Copia los tres primeros de cada tabla en texto, para pegarlos en un foro, un chat o una red social.")))
        if p is not None and getattr(p, "en_servidor", False) and not resp.get("local"):
            out += _tu_sitio(p, resp)
        return out
    titulo = tr("Clasificación local, sin verificar") if resp.get("local") else tr("Clasificaciones de {nombre}").format(nombre=tr_servidor(str(resp.get("nombre") or "")))
    m = Menu(app, titulo, ops, intro=tr("Cada tabla con sus tres primeros. Intro abre una tabla; F1 dice qué mide"))
    app.abrir(m)
    return m


def _tu_sitio(p, resp):
    app = p.app
    textos = {"nombre": tr("con tu nombre"), "anonimo": tr("como anónimo"), "no": tr("no apareces"), "": tr("sin contestar: no apareces")}

    def permiso():
        return str(resp.get("permiso") or "")

    def cambiar(d):
        v = _ciclo(list(C.PERMISOS), permiso() or "no", d)
        resp["permiso"] = v
        p.sis.clasif.poner_permiso(v)

    def borrar():
        def si():
            app.cerrar(mm)
            p.sis.clasif.enviar("borrar")
        mm = Menu(app, tr("¿Borrar tu historial en las clasificaciones de este servidor?"), [
            Opcion(tr("No, dejarlo como está"), lambda: app.cerrar(mm)),
            Opcion(tr("Sí, borrarlo"), si, ayuda=tr("Sales de las fotos de las temporadas pasadas y lo tuyo cuenta desde ahora, en todas las tablas. No se puede deshacer."))])
        app.abrir(mm)
    return [Opcion(lambda: tr("Tu sitio: {v}").format(v=textos.get(permiso(), permiso())), ajuste=cambiar,
                   ayuda=tr("Cómo apareces en las clasificaciones de este servidor. Cámbialo con las flechas izquierda y derecha: con tu nombre, como anónimo o no "
                            "aparecer. Se aplica al momento.")),
            Opcion(tr("Borrar mi historial en este servidor"), borrar, ayuda=tr("Te pregunta antes. Lo tuyo vuelve a contar desde cero.")),
            ]


def ver_tabla(app, resp, ident, alrededor=False):
    datos = app.datos
    t = C.tabla(datos, ident)
    d = (resp.get("datos") or {}).get(ident) or {}

    def ops():
        filas = (d.get("alrededor") if alrededor else d.get("filas")) or []
        out = [Opcion(C.fila_txt(t, r) + (tr(". Eres tú") if d.get("yo") is not None and r.get("p") == d["yo"].get("p") else ""),
                      lambda r=r: ver_ficha(app, resp, r), ayuda=tr("Puesto, nombre, puntuación y fecha. Intro abre su ficha."), callado=False) for r in filas]
        if not out:
            out.append(Opcion(tr("Todavía no aparece nadie en esta tabla."), ayuda=t.get("descripcion")))
        if d.get("yo") is not None:
            out.append(Opcion(tr("Ver la tabla desde el principio") if alrededor else tr("A mi alrededor: puesto {p}").format(p=d["yo"].get("p")),
                              lambda: (app.cerrar(m), ver_tabla(app, resp, ident, not alrededor)),
                              ayuda=tr("Tu puesto con los que van justo delante y detrás de ti, sin recorrer la tabla entera.")))
        elif not resp.get("local"):
            out.append(Opcion(tr("No sales en esta tabla"), ayuda=tr("No tienes puntuación en ella, o no has dicho que quieras aparecer en este servidor.")))
        if d.get("aparte"):
            out.append(Opcion(tr("Aparte, sin puntuar: {n}").format(n=len(d["aparte"])), lambda: ver_aparte(app, t, d["aparte"]),
                              ayuda=tr("Lo que tiene trucos, va con reglas a medida o un juego modificado, o lo ha descalificado quien administra: se ve, pero no puntúa.")))
        out.append(Opcion(tr("Qué mide esta tabla"), lambda: app.decir(" ".join(x for x in (t.get("mide"), t.get("descripcion"), t.get("desempate")) if x), True),
                          ayuda=tr("Lo que cuenta, lo que no y cómo se desempata.")))
        out.append(Opcion(tr("Copiar esta tabla al portapapeles"), lambda: copiar(app, texto_tabla(datos, resp, ident, alrededor), tr("La tabla")),
                          ayuda=tr("Copia la tabla en texto, una fila por línea, con de dónde es, para pegarla en un foro, un chat o una red social.")))
        if d.get("yo") is not None:
            out.append(Opcion(tr("Copiar tu puesto al portapapeles"), lambda: copiar(app, texto_puesto(datos, resp, ident), tr("Tu puesto")),
                              ayuda=tr("Copia en una frase tu puesto, tu puntuación y la tabla, para compartirlo.")))
        return out
    m = Menu(app, t["nombre"] + (tr(", a tu alrededor") if alrededor else ""), ops, intro=tr("Cada fila: puesto, nombre, puntuación y fecha. Intro abre la ficha"))
    app.abrir(m)


def _origen_txt(resp):
    """De dónde es la clasificación, para lo que se copia al portapapeles."""
    if resp.get("local"):
        return tr("clasificación local, sin verificar")
    return tr("servidor {nombre}").format(nombre=tr_servidor(str(resp.get("nombre") or "")))


def _pie_txt():
    return tr("Puerto Bravo {version}").format(version=VERSION)


def texto_tabla(datos, resp, ident, alrededor=False):
    """Una tabla entera en texto plano, una fila por línea, lista para pegar en un foro o una red social."""
    t = C.tabla(datos, ident)
    d = (resp.get("datos") or {}).get(ident) or {}
    filas = (d.get("alrededor") if alrededor else d.get("filas")) or []
    lineas = [tr("{tabla} ({origen})").format(tabla=t["nombre"], origen=_origen_txt(resp))]
    lineas += [C.fila_txt(t, r) for r in filas] or [tr("Todavía no aparece nadie en esta tabla.")]
    lineas.append(_pie_txt())
    return "\n".join(lineas)


def texto_puesto(datos, resp, ident):
    """Tu puesto en una tabla, en una frase."""
    t = C.tabla(datos, ident)
    yo = ((resp.get("datos") or {}).get(ident) or {}).get("yo")
    if yo is None:
        return ""
    return tr("{fila}, en {tabla} ({origen}). {pie}").format(fila=C.fila_txt(t, yo), tabla=t["nombre"], origen=_origen_txt(resp), pie=_pie_txt())


def texto_resumen(datos, resp):
    """Los tres primeros de cada tabla, para compartir de un vistazo."""
    lineas = [tr("Clasificaciones ({origen})").format(origen=_origen_txt(resp))]
    lineas += [C.podio_txt(datos, resp, ident) for ident in resp.get("tablas") or []]
    lineas.append(_pie_txt())
    return "\n".join(lineas)


def copiar(app, texto, que):
    """Copia al portapapeles y lo dice; si Windows no deja, también lo dice."""
    if texto and portapapeles.copiar(texto):
        app.son("menu_ok")
        app.decir(tr("{que}, copiado al portapapeles. Pégalo donde quieras con Control V.").format(que=que), True)
    else:
        app.son("error")
        app.decir(tr("No se ha podido copiar al portapapeles."), True)


def ver_aparte(app, t, filas):
    app.abrir(Menu(app, tr("{tabla}: aparte, sin puntuar").format(tabla=t["nombre"]),
                   [Opcion(tr("{nombre}, {valor}, {motivo}").format(nombre=C.nombre_fila(r), valor=C.valor_txt(t, int(r.get("v", 0))), motivo=C.motivo_txt(r.get("m"))),
                           ayuda=tr("No puntúa: sale aquí para que se vea.")) for r in filas]))


def ver_ficha(app, resp, r):
    app.son("menu_ok")
    app.abrir(Menu(app, tr("Ficha de {nombre}").format(nombre=C.nombre_fila(r)),
                   [Opcion(x, ayuda=tr("Sus puestos, sus títulos y sus insignias. Son solo honor.")) for x in C.ficha(app.datos, resp, r)]))


# ====================================================================== el Salón de la Fama
def salon(p, s):
    """El Salón de la Fama de una plaza: sin conexión, la clasificación local; en un servidor, la suya."""
    app = p.app
    if getattr(p, "en_servidor", False):
        return pedir_al_servidor(p, {}, lambda resp: _salon(p, s, resp))
    actual = p.sis.clasif.actual_guardable()
    _salon(p, s, C.local(app.datos, actual, None, actual.get("id_partida")))


def _salon(p, s, resp):
    app, datos = p.app, p.datos
    principales = [t["id"] for t in C.tablas(datos) if t.get("principal") and t["id"] in (resp.get("tablas") or [])]
    ops = [Opcion(C.podio_txt(datos, resp, ident), lambda ident=ident: ver_tabla(app, resp, ident),
                  ayuda=tr("Los tres primeros de esta tabla. Intro la abre entera.")) for ident in principales]
    ops.append(Opcion(C.record_semana_txt(datos, resp), ayuda=tr("Cada semana el panel destaca el primero de otra tabla.")))
    if not resp.get("local") and (resp.get("temporadas") or {}).get("si"):
        ops.append(Opcion(tr("Temporada {n} de {nombre}").format(n=resp["temporadas"].get("actual"), nombre=tr_servidor(str(resp.get("nombre") or ""))),
                          ayuda=tr("El servidor lleva temporadas: al cerrarse cada una, sus primeros quedan en la foto.")))
    for ident in resp.get("tablas") or []:
        t = C.tabla(datos, ident)
        ops.append(Opcion(tr("Qué mide {tabla}").format(tabla=t["nombre"]), lambda t=t: app.decir(" ".join(x for x in (t.get("descripcion"), t.get("desempate")) if x), True),
                          ayuda=t.get("mide")))
    ops.append(Opcion(tr("Ver las tablas de esta ciudad"), lambda: _salon_ciudad(p, s, resp),
                      ayuda=tr("Las clasificaciones enteras, con las que se reparten por ciudad puestas en esta.")))
    app.son("fama")
    origen = tr("Local, sin verificar") if resp.get("local") else tr_servidor(str(resp.get("nombre") or ""))
    intro = " ".join(x for x in (C.AJ.frase("frases_salon", rng=random.Random(p.dia)), s.get("intro"), origen) if x)
    app.abrir(Menu(app, s.get("nombre") or tr("Salón de la Fama"), ops, intro=intro))


def _salon_ciudad(p, s, resp):
    app = p.app
    if resp.get("local"):
        actual = p.sis.clasif.actual_guardable()
        return ver(app, C.local(app.datos, actual, s["mapa"], actual.get("id_partida")), lambda filtro: abrir_local(app, p, filtro.get("ciudad")))
    del_servidor(p, {"ciudad": s["mapa"]})
