"""Los menús de tus animales (foro, mensaje 1327): «Tus animales» en el móvil, con dónde está cada uno y en qué casa vive,
los perros que guardan tus sitios y el vecino que los cuida; lo que se ve de ellos en el sitio que guardan; y lo que
añade la protectora (adoptar otro perro, el veterinario de los demás). La lógica está en mascotas_hogar.py y
perros_guardia.py.
"""
import random

from . import gente
from . import mascotas_hogar as H
from . import menus_extra
from . import perros
from . import perros_guardia as PG
from .i18n import tr
from .mascotas_aj import AJ
from .menus import Menu, Opcion


def _cerrar(app, m):
    if m in app.pila:
        app.cerrar(m)


def elegir_casa(p, titulo, al_elegir, excepto=None):
    """Un menú con tus casas donde puede vivir un animal."""
    app = p.app
    casas = H.viviendas(p, excepto)
    if not casas:
        app.son("error")
        app.decir(tr("No tienes otra casa tuya libre, sin alquilar, donde pueda vivir."), True)
        return

    def f(l):
        def g():
            _cerrar(app, m)
            al_elegir(l)
        return g
    m = Menu(app, titulo, [Opcion(p.nombre_lugar(l), f(l), ayuda=tr("Se muda a esta casa tuya y vive aquí desde ahora.")) for l in casas] + [Opcion(tr("Volver"), lambda: _cerrar(app, m))])
    app.abrir(m)


def elegir_puesto(p, titulo, al_elegir):
    app = p.app
    hay = PG.puestos(p)
    if not hay:
        app.son("error")
        app.decir(tr("No tienes ningún sitio que guardar: ni casas, ni negocios, ni sede, ni barrios."), True)
        return

    def f(pu):
        def g():
            _cerrar(app, m)
            al_elegir(pu)
        return g
    m = Menu(app, titulo, [Opcion(n, f(pu), ayuda=tr("Se queda allí y, si alguien intenta entrar, ladra y lo defiende según su raza y su adiestramiento."))
                           for pu, n in hay] + [Opcion(tr("Volver"), lambda: _cerrar(app, m))])
    app.abrir(m)


def _mudar(p, que, nombre, sexo, refrescar):
    def al_elegir(l):
        precio = AJ.entero("traslado_precio")
        if precio and not p.pagar(precio):
            return
        H.mudar(p, que, l)
        p.son("puerta_entrar", cat="interfaz", vol=0.5)
        p.app.decir(H.frase("frases_traslado", sexo, animal=nombre, casa=p.nombre_lugar(l)), True)
        refrescar()
    return al_elegir


# ====================================================================== el móvil
def opcion_movil(p):
    """La entrada del móvil: tus animales, si tienes alguno."""
    j, st = p.j, p.j.mascotas_mas
    if not (j.perro or (H.activo(p) and (st.gato or st.perros))):
        return []
    return [Opcion(lambda: tr("Tus animales: dónde está cada uno"), lambda: menu(p),
                   ayuda=tr("Tu perro, tu gato y los perros que guardan tus sitios: dónde está cada uno, en qué casa vive y qué guarda. Desde aquí los cambias de casa o de sitio, "
                            "te llevas a otro perro contigo y contratas a un vecino que los cuide. A pie, el menú de tu perro también se abre con Mayúsculas Y."))]


def menu(p):
    app = p.app

    def refrescar():
        m.refrescar(False)
    m = Menu(app, tr("Tus animales"), lambda: ops(p, refrescar))
    app.abrir(m)


def ops(p, refrescar):
    j, st = p.j, p.j.mascotas_mas
    lista = []
    if j.perro:
        lista.append(Opcion(lambda: tr("Tu perro. ") + p.perro_txt(), lambda: menus_extra.menu_perro(p),
                            ayuda=tr("Acariciarlo, darle de comer, adiestrarlo, mandarlo a casa o llamarlo. A pie también se abre con Mayúsculas Y.")))
        if H.activo(p) and j.perro_en_casa:
            lista.append(Opcion(lambda: tr("Cambiar la casa donde espera {n}").format(n=j.perro),
                                lambda: elegir_casa(p, tr("¿A qué casa llevas a {n}?").format(n=j.perro), _mudar(p, "perro", j.perro, st.perro_sexo or "h", refrescar),
                                                    excepto=st.perro_casa),
                                ayuda=tr("Se muda a otra casa tuya sin alquilar y te espera allí. El traslado cuesta {e} euros.").format(e=AJ.entero("traslado_precio"))))
        if H.activo(p) and PG.activo(p) and p.perro() is not None:
            lista.append(Opcion(lambda: tr("Dejar a {n} guardando un sitio").format(n=j.perro), lambda: elegir_puesto(p, tr("¿Qué guarda {n}?").format(n=j.perro), guardar_compa(p, refrescar)),
                                ayuda=tr("Deja de ir contigo y guarda una casa, un negocio, la sede de tu banda o un barrio tuyo. En una casa, es como dejarlo en casa.")))
    if H.activo(p) and st.gato:
        g = st.gato

        def gato_txt():
            c = H.casa_gato(p)
            donde = tr("vive en {c}").format(c=p.nombre_lugar(c)) if c is not None else tr("lo cuidan en la protectora hasta que tengas una casa")
            return tr("{n}, tu gato, {sexo}: {donde}").format(n=g.get("nombre", ""), sexo=H.sexo_txt(g.get("sexo", "h")), donde=donde)
        lista.append(Opcion(gato_txt, lambda: elegir_casa(p, tr("¿A qué casa llevas a {n}?").format(n=g.get("nombre", "")), _mudar(p, "gato", g.get("nombre", ""), g.get("sexo", "h"), refrescar),
                                                          excepto=g.get("casa")),
                            ayuda=tr("Intro lo cambia de casa: elige una tuya sin alquilar. El traslado cuesta {e} euros. Allí le das de comer y le haces caso.").format(e=AJ.entero("traslado_precio"))))
    for f in list(PG.lista(p)) if H.activo(p) else []:
        lista.append(Opcion(lambda f=f: PG.estado_txt(p, f), lambda f=f: menu_guardian(p, f, refrescar),
                            ayuda=tr("Un perro tuyo que guarda un sitio. Intro abre lo que puedes hacer con él.")))
    if H.vecino_puede(p) and H.hay_animales(p):
        if st.vecino:
            lista.append(Opcion(lambda: tr("{v} cuida de tus animales por {e} euros al día. Intro: ya no hace falta").format(v=st.vecino.get("nombre", ""), e=AJ.entero("vecino_precio")),
                                lambda: (p.app.decir(H.despedir_vecino(p), True), refrescar()),
                                ayuda=tr("Deja de cobrar y de cuidarlos.")))
        else:
            lista.append(Opcion(lambda: tr("Pagar a un vecino de confianza que cuide de tus animales: {e} euros al día").format(e=AJ.entero("vecino_precio")),
                                lambda: (p.app.decir(H.contratar_vecino(p), True), refrescar()),
                                ayuda=tr("Cada día da de comer y de beber a tu gato, a tu perro si está en casa o tú en prisión, y a los perros que guardan tus sitios, "
                                         "y te avisa si alguno se pone malo. Cobra cada medianoche, del bolsillo o del banco; si no le llega, lo deja.")))
    if not lista:
        lista.append(Opcion(tr("No tienes animales."), ayuda=tr("En la protectora se adoptan perros y gatos.")))
    return lista


def guardar_compa(p, refrescar):
    def al_elegir(pu):
        texto = PG.compa_a_guardar(p, pu)
        if texto:
            p.son("ladrido", cat="interfaz", vol=0.6)
            p.app.decir(texto, True)
        refrescar()
    return al_elegir


def menu_guardian(p, f, refrescar):
    app = p.app

    def cambiar(pu):
        app.decir(PG.a_guardar(p, f, pu), True)
        p.son("ladrido", cat="interfaz", vol=0.6)
        m.refrescar(False)

    def contigo():
        _cerrar(app, m)
        app.decir(PG.llevar_contigo(p, f), True)
        refrescar()

    def adios():
        def si():
            _cerrar(app, mm)
            _cerrar(app, m)
            app.decir(PG.dejar(p, f), True)
            refrescar()
        mm = Menu(app, tr("¿Dejas a {n} en la protectora para siempre?").format(n=f["nombre"]),
                  [Opcion(tr("No"), lambda: _cerrar(app, mm)), Opcion(tr("Sí, dejarl{o} allí").replace("{o}", "a" if f.get("sexo") == "m" else "o"), si, ayuda=tr("Se queda en la protectora para siempre. No se puede deshacer."))])
        app.abrir(mm)

    def ops_g():
        lista = [Opcion(lambda: PG.estado_txt(p, f), ayuda=tr("Con hambre, enfermo o herido no guarda. Le da de comer el vecino, si lo has contratado, o tú en persona allí."))]
        lista += opciones_comer(p, f, lambda: m.refrescar(False))
        lista += [Opcion(tr("Cambiar el sitio que guarda"), lambda: elegir_puesto(p, tr("¿Qué guarda {n}?").format(n=f["nombre"]), cambiar),
                         ayuda=tr("Una casa, un negocio, la sede de tu banda o un barrio tuyo.")),
                  Opcion(tr("Llevarte a {n} contigo").format(n=f["nombre"]), contigo,
                         ayuda=tr("Viene contigo y es tu perro de compañía: lo adiestras, te defiende y rastrea. El que iba contigo se queda guardando lo que guardaba este, o su casa.")),
                  Opcion(tr("Dejar a {n} en la protectora").format(n=f["nombre"]), adios, ayuda=tr("Te despides de este perro para siempre. Antes te pide que lo confirmes."))]
        return lista
    m = Menu(app, lambda: tr("{n}, tu perro guardián").format(n=f["nombre"]), ops_g)
    app.abrir(m)


def opciones_comer(p, f, refrescar):
    if not PG.cerca(p, f):
        return []
    return [Opcion(lambda: tr("Dar de comer a {n}: te quedan {k} raciones de pienso").format(n=f["nombre"], k=p.j.objetos.get("pienso", 0)),
                   lambda: (p.app.decir(PG.dar_de_comer(p, f), True), refrescar()),
                   ayuda=tr("Una ración le quita el hambre de casi un día. Solo en el sitio que guarda."))]


# ====================================================================== en el sitio que guardan
def opciones_lugar(p, l):
    """En una casa, un negocio o una sede tuya: los perros que la guardan."""
    lid = getattr(l, "id", None) if H.activo(p) else None
    if not lid:
        return []
    tipo, ident = ("sede", lid[len(PG.PREFIJO_SEDE):]) if lid.startswith(PG.PREFIJO_SEDE) else ("lugar", lid)
    lista = []
    for f in PG.guardianes(p, tipo, ident):
        if f.get("_compa"):
            continue
        lista.append(Opcion(lambda f=f: PG.estado_txt(p, f), lambda f=f: menu_guardian(p, f, lambda: None),
                            ayuda=tr("Un perro tuyo que guarda este sitio. Intro abre lo que puedes hacer con él.")))
    return lista


# ====================================================================== la protectora
def opciones_protectora(p):
    """Adoptar otro perro y el veterinario de los que guardan."""
    if not H.activo(p):
        return []
    app = p.app
    ops = []
    if p.j.perro and PG.cabe_otro(p):
        ops.append(Opcion(tr("Adoptar otro perro, para que guarde tus sitios"), lambda: _adoptar_otro(p),
                          ayuda=tr("Tienes {n} de {m} perros. El nuevo guarda tu casa y luego, en el móvil, Tus animales, eliges qué guarda o te lo llevas contigo.").format(
                              n=PG.total(p), m=PG.max_perros(p))))
    malos = PG.necesitan_veterinario(p)
    if malos:
        precio = AJ.entero("veterinario_precio") * len(malos)

        def vet():
            if not p.pagar(precio):
                return
            PG.curar(p)
            p.son("ladrido", cat="interfaz", vol=0.6)
            app.decir(tr("El veterinario cura a {n} y les pone la vacuna.").format(n=H.nombres_y([f["nombre"] for f in malos])), True)
        ops.append(Opcion(tr("Veterinario para tus perros guardianes enfermos o heridos: {e} euros").format(e=precio), vet,
                          ayuda=tr("Los cura del todo y los vacuna. Te los traen y los devuelven a su sitio.")))
    return ops


def _adoptar_otro(p):
    app = p.app
    nombres = gente.lista("perros")

    def f(n, rz, sx):
        def g():
            if not PG.cabe_otro(p):
                app.son("error")
                app.decir(tr("Ya tienes todos los perros que deja la opción Cuántos perros puedes tener."), True)
                return
            if not p.pagar(p.precio("adoptar_perro", 200)):
                return
            _cerrar(app, m)
            casa = PG.adoptar(p, n, rz["id"], sx)
            p.son("ladrido", cat="interfaz")
            app.decir((tr("{n} se va a guardar {c}.").format(n=n, c=p.nombre_lugar(casa)) if casa is not None else
                       tr("{n} espera en la protectora a que le digas qué guardar.").format(n=n))
                      + " " + tr("En el móvil, Tus animales, cambias lo que guarda o te lo llevas contigo."), True)
        return g
    ops = []
    for n in random.sample(nombres, min(4, len(nombres))):
        rz, sx = perros.sortear_raza(), random.choice("hm")
        ops.append(Opcion(tr("Adoptar a {n}, {sexo}, {raza}: {precio} euros de donativo").format(n=n, raza=rz.get("nombre", ""), sexo=H.sexo_txt(sx), precio=p.precio("adoptar_perro", 200)),
                          f(n, rz, sx), ayuda=str(rz.get("desc", "")) + " " + perros.raza_txt(rz)))
    m = Menu(app, tr("Otro perro para guardar tus sitios"), ops + [Opcion(tr("Volver"), lambda: _cerrar(app, m))])
    app.abrir(m)
