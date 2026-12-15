"""La vida cívica: los rescates graves (emergencias.py), los juicios orales (juicios_orales.py) y el informante del
periódico (informante.py), juntos donde se tocan con el resto del juego.

- En los sitios: menus_lugar llama a tras_menu_lugar() después de abrir el menú de un sitio, y lo de estas tres mecánicas
  se pone delante de la opción de salir; en un sitio que no tenía menú (el Parque de bomberos, el Ayuntamiento sin la
  alcaldía), menu_lugar() abre uno con ellas.
- En el móvil: «Vida cívica: rescates, juicios y la verdad», con lo de cada una.
- En Opciones (Vida, reputación y consecuencias): las de las tres.

Subsistema p.sis.civica, sin estado propio: lo de cada mecánica está en su Estado (estado_vida_civica.py). Los datos, en
data/datos/vida_civica.json.
"""
from . import emergencias, informante, juicios_orales, periodismo, periodismo_menus
from .i18n import tr
from .menus import SALIDAS, Menu, Opcion
from .subsistemas import Subsistema, registrar


def opciones(lista_p, si_no, D):
    """Las opciones de las tres, en Vida, reputación y consecuencias (menus_opciones.py)."""
    return (emergencias.opciones(lista_p, si_no, D) + juicios_orales.opciones(lista_p, si_no, D) + informante.opciones(lista_p, si_no, D)
            + periodismo.opciones(lista_p))


@registrar
class VidaCivica(Subsistema):
    nombre = "civica"

    def opciones_lugar(self, l):
        s = self.p.sis
        return s.emergencias.opciones_lugar(l) + s.juicios.opciones_lugar(l) + s.informante.opciones_lugar(l) + periodismo_menus.opciones_lugar(self.p, l)

    def es_suyo(self, l):
        """Un sitio sin menú propio en el que hay algo de esto: abre el suyo."""
        return bool(self.opciones_lugar(l))

    def menu_lugar(self, p, l):
        def ops():
            return [Opcion(l.desc or l.nombre, ayuda=tr("Cómo es este sitio. Intro lo vuelve a leer."))] + self.opciones_lugar(l)
        m = Menu(p.app, l.nombre, ops)
        m.vida_civica = True
        p.app.abrir(m)
        return m

    def tras_menu_lugar(self, l, en_coche):
        """Añade lo de estas mecánicas al menú del sitio que se acaba de abrir, delante de la opción de salir."""
        p = self.p
        if en_coche or not p.app.pila or not self.opciones_lugar(l):
            return
        menu = p.app.pila[-1]
        if type(menu) is not Menu or getattr(menu, "vida_civica", False):
            return
        menu.vida_civica = True
        fuente = menu._fuente

        def ops():
            lista = list(fuente() if callable(fuente) else fuente)
            nuevas = [o for o in self.opciones_lugar(l)]
            pos = len(lista) - 1 if lista and str(lista[-1].texto).startswith(SALIDAS) else len(lista)
            lista[pos:pos] = nuevas
            return lista
        menu._fuente = ops
        menu.refrescar(False)

    # ------------------------------------------------------------------ el móvil
    def activa(self):
        s = self.p.sis
        return s.emergencias.activo() or s.juicios.activo() or s.informante.activo()

    def opciones_movil(self, Opcion_=Opcion):
        trabajo = periodismo_menus.opciones_movil(self.p, Opcion_)          # tu trabajo de periodista (periodismo.py)
        if not self.activa():
            return trabajo
        return trabajo + [Opcion_(tr("Vida cívica: rescates, juicios y la verdad"), self.menu_movil,
                        ayuda=tr("Cómo te va en las emergencias, en los juicios y con tu contacto de la redacción: las pruebas que llevas y cómo va cada expediente."))]

    def menu_movil(self):
        p, app, s = self.p, self.p.app, self.p.sis

        def ops():
            out = []
            if s.emergencias.activo():
                out.append(Opcion(s.emergencias.resumen(), ayuda=tr("Las guardias de emergencias graves, en el Parque de bomberos y en los hospitales.")))
            if s.juicios.activo():
                out.append(Opcion(s.juicios.resumen(), ayuda=tr("Las vistas orales, en los juzgados del Ayuntamiento.")))
            if s.informante.activo():
                out.append(Opcion(s.informante.resumen(), s.informante.menu_movil, ayuda=tr("Intro abre los expedientes, las pruebas que llevas y la llamada a tu contacto.")))
            out += s.estilos.opciones_honrada(Opcion)                # tu estilo de vida honrada (estilos.py)
            out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return out
        m = Menu(app, tr("Vida cívica"), ops)
        app.abrir(m)
