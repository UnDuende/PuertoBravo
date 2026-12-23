"""Lo que se consulta sin dejar de conducir la carretera (carretera_viaje.py): la hora y el día, cómo estás y la radio.

Son las mismas teclas que en la ciudad: la T, la hora, el día y el cielo; la V, la salud y el dinero, y con Mayúsculas el
hambre, la sed y el sueño; la R, la emisora siguiente, y con Mayúsculas apaga la radio; Alt R, la emisora anterior; Alt y
el punto o la coma, la canción siguiente o la anterior de Mi música. Valen conduciendo y como un viaje, y están también en
el menú del viaje (Escape), para el mando y para quien prefiera los menús.
"""
import pygame

from .i18n import tr
from .menus import Menu, Opcion

# Los botones del mando en la carretera: cada uno manda la tecla que hace lo mismo con el teclado. Lo que no cabe está en
# el menú del viaje.
K = pygame
BOTONES = {"a": K.K_RETURN, "b": K.K_ESCAPE, "start": K.K_ESCAPE, "x": K.K_TAB, "y": K.K_n, "back": K.K_F1, "lb": K.K_h, "rb": K.K_r,
           "l3": K.K_v, "r3": K.K_t, "misc": K.K_p, "touchpad": K.K_p,
           "rt": K.K_UP, "lt": K.K_DOWN, "arriba": K.K_UP, "abajo": K.K_DOWN, "izquierda": K.K_LEFT, "derecha": K.K_RIGHT}
# Los que se mantienen pulsados: los pedales. La palanca izquierda, arriba y abajo, también.
PEDALES = {"rt": K.K_UP, "arriba": K.K_UP, "lt": K.K_DOWN, "abajo": K.K_DOWN}


def minutos(vj):
    """Los minutos que marca el reloj ahora, contando lo que llevas de viaje (al reloj de la partida se le suma al llegar)."""
    return vj.p.reloj + vj.t_mundo / 60.0


def con_la_hora_de_ahora(vj, f):
    """Lo que devuelve f() con el reloj y el día de la partida puestos en el momento del viaje; luego, como estaban."""
    p = vj.p
    dia, reloj = p.dia, p.reloj
    total = minutos(vj)
    p.dia, p.reloj = dia + int(total // 1440), total % 1440
    try:
        return f()
    finally:
        p.dia, p.reloj = dia, reloj


def es_noche(vj):
    return con_la_hora_de_ahora(vj, vj.p.es_noche)


def hora_txt(vj):
    p = vj.p
    return con_la_hora_de_ahora(vj, lambda: tr("Son las {hora}, {fecha}. {cielo} {dia_txt}").format(
        hora=p.hora_txt(), fecha=p.fecha_txt(), cielo=p.cl_cielo_txt(), dia_txt=p.dia_txt()).strip())


def necesidades(vj):
    vj.p.decir(vj.p.necesidades_txt().strip() or tr("La vida realista está desactivada: no pasas hambre, sed ni sueño. Se activa en Opciones, Combate y dificultad."), True)


def tecla(vj, ev):
    """Las teclas de consultar. Devuelve True si la tecla era suya."""
    k, mayus, alt = ev.key, ev.mod & pygame.KMOD_SHIFT, ev.mod & pygame.KMOD_ALT
    radio = vj.p.sis.radio_propia
    if alt:
        return radio.tecla_alt(k)
    if k == pygame.K_t:
        vj.decir(hora_txt(vj), True)
    elif k == pygame.K_v and mayus:
        necesidades(vj)
    elif k == pygame.K_v:
        vj.p.estado()
    elif k == pygame.K_r:
        radio.tecla_r(bool(mayus))
    else:
        return False
    return True


# ====================================================================== en el menú del viaje
def opciones_menu(vj):
    p, app = vj.p, vj.app
    return [Opcion(tr("La hora, el día y el cielo"), lambda: vj.decir(hora_txt(vj), True), ayuda=tr("Lo mismo que la T en el viaje.")),
            Opcion(tr("Cómo estás: salud y dinero"), p.estado, ayuda=tr("Lo mismo que la V en el viaje.")),
            Opcion(tr("Hambre, sed y sueño"), lambda: necesidades(vj), ayuda=tr("Lo mismo que Mayúsculas V en el viaje.")),
            Opcion(lambda: tr("Radio: {emisora}. Pasar a la siguiente").format(emisora=app.radio.nombre()), lambda: p.sis.radio_propia.tecla_r(False),
                   ayuda=tr("Lo mismo que la R en el viaje. Una de las paradas es la radio apagada; Mayúsculas R la apaga de una vez.")),
            Opcion(tr("Más cosas que puedes hacer"), lambda: menu_mas(vj),
                   ayuda=tr("Parar en la próxima parada, bajarte en el arcén, las ventanillas y el freno motor, sin sus teclas."))]


def menu_mas(vj):
    """Lo que tiene su tecla en el viaje pero no botón en el mando: se hace y se vuelve a la carretera."""
    app = vj.app

    def hacer(f):
        def g():
            while app.pila[-1] is not vj:
                app.cerrar(app.pila[-1])
            f()
        return g
    ops = [Opcion(tr("Parar en la próxima parada, o anularlo"), hacer(vj.pedir_parada), ayuda=tr("Lo mismo que la P en el viaje.")),
           Opcion(tr("Apartarte al arcén para bajarte"), hacer(vj.pedir_arcen), ayuda=tr("Lo mismo que la F en el viaje.")),
           Opcion(tr("Subir o bajar las ventanillas"), hacer(vj.ventanilla), ayuda=tr("Lo mismo que Mayúsculas P en el viaje."))]
    if not vj.trayecto:
        ops.append(Opcion(tr("Poner o quitar el freno motor"), hacer(vj.cambiar_freno_motor), ayuda=tr("Lo mismo que la B en el viaje.")))
    m = Menu(app, tr("Más cosas que puedes hacer"), ops + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
    app.abrir(m)
