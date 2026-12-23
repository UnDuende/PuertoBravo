"""Los nombres que tú pones a los peatones (issue 304): una lista en Opciones, de serie apagada.

Con la opción encendida, una parte de la gente que sale a la calle lleva uno de los nombres de tu lista en vez de
«Peatón»: así los dice el radar («Kevin, 50 metros, al norte»), el fijado y la conversación. No hay dos a la vez con el
mismo nombre. De cada nombre se elige si es de hombre, de mujer o de cualquiera, y la voz va con él.

La lista está en las opciones (nombres_lista, [{"n": nombre, "g": "h", "m" o ""}]) y se edita con un menú: añadir,
cambiar y borrar. Solo jugando en solitario: en un servidor la gente de la calle es de todos. Cuántos la llevan, en
calle_cielo.json, sección nombres_gente."""
import random

from . import charla, opciones_dep
from . import opciones_serie as serie
from .ajustes import Ajustes
from .i18n import tr
from .menus import EntradaTexto, Menu, Opcion
from .subsistemas import Subsistema, registrar

GRADOS = ("pocos", "mitad", "todos")
LARGO = 30                                       # letras de un nombre, como mucho
TOPE = 200                                       # nombres de la lista, como mucho
_AZAR = random.Random()                          # aparte del azar del juego

AJ = Ajustes("nombres_gente", {"pocos": 20, "mitad": 50, "todos": 100, "repaso": 1})


# ---------------------------------------------------------------------- la lista
def limpio(texto):
    """Un nombre tal como se guarda: sin signos que el juego lee como marcas, sin espacios de más y no muy largo."""
    t = "".join(c for c in str(texto or "") if c.isprintable() and c not in "{}[]|<>")
    return " ".join(t.split())[:LARGO].strip()


def lista(cfg):
    """[{"n", "g"}] con lo que haya en las opciones que valga."""
    r = []
    for x in cfg["nombres_lista"]:
        n = limpio(x.get("n")) if isinstance(x, dict) else limpio(x) if isinstance(x, str) else ""
        if n:
            r.append({"n": n, "g": x.get("g") if isinstance(x, dict) and x.get("g") in ("h", "m") else ""})
    return r[:TOPE]


def _llano(n):
    return opciones_dep.llana(n)


def anadir(cfg, texto, g=""):
    """Añade uno o varios nombres separados por comas. Devuelve (los añadidos, los que ya estaban, los que no caben)."""
    actual = lista(cfg)
    hay = {_llano(x["n"]) for x in actual}
    nuevos, repetidos, fuera = [], [], []
    for trozo in str(texto or "").replace(";", ",").replace("\n", ",").split(","):
        n = limpio(trozo)
        if not n:
            continue
        if _llano(n) in hay:
            repetidos.append(n)
        elif len(actual) >= TOPE:
            fuera.append(n)
        else:
            hay.add(_llano(n))
            actual.append({"n": n, "g": g})
            nuevos.append(n)
    cfg["nombres_lista"] = actual
    return nuevos, repetidos, fuera


def _de_quien(g):
    return {"h": tr("de hombre"), "m": tr("de mujer")}.get(g, tr("de hombre o de mujer"))


def _cambiar(cfg, i, **kw):
    actual = lista(cfg)
    actual[i] = dict(actual[i], **kw)
    cfg["nombres_lista"] = actual


# ---------------------------------------------------------------------- los menús
def menu(app):
    """La lista de nombres: añadir, y cada uno con su menú."""
    cfg = app.cfg

    def ops():
        nombres = lista(cfg)
        r = [Opcion(tr("Añadir nombres"), lambda: _menu_anadir(app),
                    ayuda=tr("Escribes un nombre, o varios separados por comas, y luego dices si son de hombre, de mujer o de cualquiera de los dos."))]
        r += [Opcion(f"{x['n']}, {_de_quien(x['g'])}", (lambda i=i: _menu_nombre(app, i)),
                     ayuda=tr("Intro para cambiar el nombre, decir si es de hombre o de mujer, o borrarlo.")) for i, x in enumerate(nombres)]
        if nombres:
            r.append(Opcion(tr("Borrar todos los nombres"), lambda: _menu_borrar_todos(app), ayuda=tr("Vacía la lista. Pregunta antes.")))
        return r + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve al menú de opciones. También sirve Escape."))]
    m = Menu(app, tr("Tus nombres para los peatones"), ops, al_cerrar=cfg.guardar,
             intro=None if lista(cfg) else tr("La lista está vacía. Con Añadir nombres pones el primero."))
    app.abrir(m)


def _menu_genero(app, titulo, elegir):
    def hacer(g):
        def f():
            texto = elegir(g)                    # antes de cerrar: la lista de debajo ya sale con lo nuevo
            app.cerrar(m)
            app.decir(texto, True)
        return f
    m = Menu(app, titulo, [
        Opcion(tr("De hombre o de mujer, cualquiera"), hacer(""), ayuda=tr("Lo lleva quien toque, con la voz que tenga.")),
        Opcion(tr("De hombre"), hacer("h"), ayuda=tr("Solo lo llevan hombres, con su voz.")),
        Opcion(tr("De mujer"), hacer("m"), ayuda=tr("Solo lo llevan mujeres, con su voz."))])
    app.abrir(m)


def _menu_anadir(app):
    cfg = app.cfg

    def escrito(texto):
        if not any(limpio(t) for t in texto.replace(";", ",").split(",")):
            app.son("error")
            app.decir(tr("No has escrito ningún nombre."), True)
            return

        def elegir(g):
            nuevos, repetidos, fuera = anadir(cfg, texto, g)
            partes = []
            if nuevos:
                partes.append(tr("Añadido: {n}.").format(n=nuevos[0]) if len(nuevos) == 1 else tr("Añadidos {n}: {lista}.").format(n=len(nuevos), lista=", ".join(nuevos)))
            if repetidos:
                partes.append(tr("Ya en la lista: {lista}.").format(lista=", ".join(repetidos)))
            if fuera:
                partes.append(tr("No caben más de {n} nombres. Fuera se quedan: {lista}.").format(n=TOPE, lista=", ".join(fuera)))
            if not nuevos:
                app.son("error")
            if nuevos and cfg["nombres_peatones"] not in GRADOS:
                partes.append(tr("Para que se oigan por la calle, elige cuántos los llevan en la opción Peatones con los nombres de tu lista."))
            return " ".join(partes)
        _menu_genero(app, tr("¿De quién son esos nombres?") if len([t for t in texto.replace(";", ",").split(",") if limpio(t)]) > 1 else tr("¿De quién es ese nombre?"), elegir)
    app.abrir(EntradaTexto(app, tr("Nombres para añadir"), escrito, maximo=400,
                           ayuda=tr("Escribe un nombre, o varios separados por comas, e Intro. De cada uno valen hasta {n} letras.").format(n=LARGO)))


def _menu_nombre(app, i):
    cfg = app.cfg

    def x():
        return lista(cfg)[i]

    def cambiar():
        def escrito(texto):
            n = limpio(texto)
            if not n or any(k != i and _llano(y["n"]) == _llano(n) for k, y in enumerate(lista(cfg))):
                app.son("error")
                app.decir(tr("No has escrito ningún nombre.") if not n else tr("Ya en la lista: {lista}.").format(lista=n), True)
                return
            _cambiar(cfg, i, n=n)
            titulo[0] = n
            m.refrescar(False)
            app.decir(tr("Cambiado: ahora es {n}.").format(n=n), True)
        app.abrir(EntradaTexto(app, tr("Nombre"), escrito, inicial=x()["n"], maximo=LARGO, ayuda=tr("Corrige el nombre e Intro. Escape lo deja como estaba.")))

    def girar(d):
        orden = ("", "h", "m")
        _cambiar(cfg, i, g=orden[(orden.index(x()["g"]) + d) % 3])

    def borrar():
        n = x()["n"]
        cfg["nombres_lista"] = [y for k, y in enumerate(lista(cfg)) if k != i]
        app.cerrar(m)
        app.decir(tr("Borrado: {n}.").format(n=n), True)
    titulo = [x()["n"]]
    m = Menu(app, lambda: titulo[0], lambda: [
        Opcion(tr("Cambiar el nombre"), cambiar, ayuda=tr("Se abre con el nombre escrito, para corregirlo.")),
        Opcion(lambda: tr("De quién es: {q}").format(q=_de_quien(x()["g"])), ajuste=girar, ayuda=tr("Cámbialo con las flechas izquierda y derecha. La voz de quien lo lleve va con él.")),
        Opcion(tr("Borrarlo de la lista"), borrar, ayuda=tr("Lo quita de la lista. Quien lo lleve ahora por la calle deja de llamarse así.")),
        Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a la lista de nombres."))])
    app.abrir(m)


def _menu_borrar_todos(app):
    def si():
        app.cfg["nombres_lista"] = []
        app.cerrar(m)
        app.decir(tr("La lista se ha quedado vacía."), True)
    m = Menu(app, tr("¿Borrar los {n} nombres de la lista? No se puede deshacer.").format(n=len(lista(app.cfg))), [
        Opcion(tr("No, dejarlos"), lambda: app.cerrar(m), ayuda=tr("No borra nada.")),
        Opcion(tr("Sí, borrarlos todos"), si, ayuda=tr("La lista se queda vacía."))])
    app.abrir(m)


def opciones(si_no, lista_p, D):
    def texto():
        n = len(lista(opciones_dep.la_app().cfg))
        return tr("Tus nombres para los peatones") + ": " + (tr("ninguno") if not n else tr("un nombre") if n == 1 else tr("{n} nombres").format(n=n))
    return [
        lista_p("nombres_peatones", tr("Peatones con los nombres de tu lista"),
                {"no": tr("no"), "pocos": tr("unos pocos"), "mitad": tr("la mitad"), "todos": tr("todos los que se pueda")},
                tr("Una parte de la gente que pasea lleva uno de los nombres que pongas tú en la opción de al lado, en vez de Peatón: el radar te dice, por ejemplo, que Kevin está a 50 metros. "
                   "Con no, que es lo de serie, nadie los lleva. Con unos pocos, {p} de cada cien; con la mitad, {m}, y con todos, tantos como nombres tengas, porque no salen dos a la vez con el mismo. "
                   "Si hablas con uno, se presenta con ese nombre. Solo jugando en solitario.").format(p=AJ.entero("pocos"), m=AJ.entero("mitad"))),
        serie.contiene(opciones_dep.marcar(Opcion(texto, lambda: menu(opciones_dep.la_app()),
                                                  ayuda=tr("Abre la lista de nombres que has puesto: añadir uno o varios, cambiarlos, decir si son de hombre o de mujer, y borrarlos. "
                                                           "Se guarda con tus opciones y vale para todas tus partidas.")),
                                           None, tr("Tus nombres para los peatones")), ("nombres_lista",)),
    ]


# ---------------------------------------------------------------------- la gente de la calle
@registrar
class NombresGente(Subsistema):
    nombre = "nombres_gente"

    def __init__(self, p):
        super().__init__(p)
        self.puesto = self._huella()             # la opción y la lista con las que se puso nombre a quien hay en la calle
        self.t = 0.0

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    def _huella(self):
        cfg = self.p.cfg
        return (cfg["nombres_peatones"], tuple((x["n"], x["g"]) for x in lista(cfg)))

    def activo(self):
        return self.p.cfg["nombres_peatones"] in GRADOS and not self.p.en_servidor

    @staticmethod
    def _corriente(q):
        """Un peatón cualquiera, sin nombre propio todavía ni papel en nada."""
        return q.tipo == "civil" and not q.tag and not q.muerto and not getattr(q, "conocido", None) and not getattr(q, "ficha", None)

    def al_salir(self, q):
        """Alguien acaba de salir a la calle: a lo mejor lleva uno de tus nombres."""
        if not self.activo() or not self._corriente(q) or _AZAR.random() * 100 >= AJ(self.p.cfg["nombres_peatones"]):
            return False
        usados = {r.nombre for r in self.p.personas if not r.muerto}
        libres = [x for x in lista(self.p.cfg) if x["n"] not in usados]
        if not libres:
            return False
        x = _AZAR.choice(libres)
        self.bautizar(q, x["n"], x["g"])
        q.nombre_tuyo = True
        return True

    @staticmethod
    def bautizar(q, nombre, g=""):
        """Le pone el nombre a una persona, con la voz de hombre o de mujer que le toca, y su ficha."""
        if g and (q.tono > 1.1) != (g == "m"):
            q.tono = _AZAR.uniform(1.22, 1.42) if g == "m" else _AZAR.uniform(0.80, 0.98)
        f = charla.ficha(q, rng=_AZAR)
        f["nombre"] = q.nombre = nombre
        if " " in nombre:
            f["apellido"] = ""                   # ya lo has puesto tú entero
        return f

    def _al_tiempo(self, minutos, dt=0.0):
        """Si cambias la opción o la lista, la gente que ya está en la calle se pone al día."""
        self.t -= dt
        if self.t > 0:
            return
        self.t = AJ("repaso")
        h = self._huella()
        if h == self.puesto:
            return
        self.puesto = h
        valen = {n for n, _ in h[1]} if self.activo() else set()
        for q in self.p.personas:
            if getattr(q, "nombre_tuyo", False) and q.nombre not in valen and not q.ficha["presentado"]:
                q.nombre, q.ficha, q.nombre_tuyo = tr("Peatón"), None, False
        for q in list(self.p.personas):
            self.al_salir(q)
