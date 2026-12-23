"""La vida social que propuso el foro para la 1.8.3: que te lleve alguien que conoces (llevar_conocido.py), el coche de
tu pareja (coche_pareja.py), los sueños de la gente (suenos.py), dormir en la calle (dormir_calle.py) y llamar a quien
conociste en la cárcel (contactos_carcel.py). Cada cosa con su opción en Opciones, Vida, reputación y consecuencias.

Aquí se juntan en un mixin de Partida, con su estado guardado (Jugador.social_foro), lo que se hace cada segundo y a
medianoche, y lo que sale en la ficha de cada persona de Vida social y en el móvil. Los datos están en
data/datos/social_foro.json.
"""
from .coche_pareja import CochePareja
from .contactos_carcel import ContactosCarcel
from .dormir_calle import DormirCalle
from .i18n import tr
from .recuperar_regalo import aviso_negocio, confirmar_regalo
from .suenos import Suenos
from .menus import Menu, Opcion


class SocialForo(CochePareja, Suenos, DormirCalle, ContactosCarcel):
    """Mixin de Partida."""

    def sf(self):
        d = getattr(self.j, "social_foro", None)
        if not isinstance(d, dict):
            d = self.j.social_foro = {}
        return d

    def actualizar_social_foro(self, dt):
        """Cada fotograma: quien te lleva en coche; y cada segundo, el coche prestado, la quedada y el soplo."""
        from . import llevar_conocido
        llevar_conocido.actualizar(self, dt)
        self._sf_t = getattr(self, "_sf_t", 0.0) + dt
        if self._sf_t < 1.0:
            return
        self._sf_t = 0.0
        self.cp_actualizar()
        self.cc_actualizar()

    def dia_social_foro(self):
        """A medianoche: el coche de tu pareja, los sueños y los contactos de la cárcel."""
        if self.en_servidor:
            return
        self.cp_dia()
        self.sn_dia()
        self.cc_dia()


# ====================================================================== menús
def opciones_ficha(p, pid, pers, refrescar):
    """Lo que se añade a la ficha de una persona de Vida social: que te lleve, su coche y su sueño."""
    from . import coche_pareja, llevar_conocido, suenos
    ops = []
    if p.en_servidor or p.j.relaciones.get(pid) is None:
        return ops
    app = p.app

    def decir(t, ok=True):
        if not ok:
            app.son("error")
        app.decir(t, True)
        refrescar()

    if llevar_conocido.activo(p) and llevar_conocido.puede(p, pid)[0]:
        c = llevar_conocido.es_suyo(p)
        if c and c["conocido"] == pid:
            ops.append(Opcion(tr("Te está llevando en coche: pedirle que pare aquí"), lambda: decir(llevar_conocido.parar(p)),
                              ayuda=tr("Para en cuanto puede y te bajas con la F. Al bajarte se despide. En el móvil, en Vida social, también le pides otro destino.")))
            ops.append(Opcion(tr("Pedirle que te lleve a otro sitio"), lambda: _elegir_destino(p, lambda l: (llevar_conocido.otro_destino(p, l), app.decir(tr("«Vale, vamos a {l}.»").format(l=l.nombre), True))),
                              ayuda=tr("Eliges el sitio de la lista de lugares, o de otra localidad.")))
            ops.append(Opcion(tr("Despedirte: que se vaya"), lambda: (p.despedir_chofer(), refrescar()),
                              ayuda=tr("Si ibas en su coche, te deja en la acera; si en el tuyo, te devuelve las llaves.")))
        else:
            ops.append(Opcion(tr("Pedirle que te lleve en su coche"), lambda: _pedir_llevar(p, pers, False, refrescar),
                              ayuda=tr("Eliges a dónde, o al destino que ya tengas en el GPS. Si estáis juntos, su coche está aquí al lado; si no, viene a buscarte y toca el claxon. "
                                       "Subes de pasajero con la F y te da conversación por el camino. Puede decirte que no: según vuestra relación, la hora y si te busca la policía.")))
            ops.append(Opcion(tr("Pedirle que te lleve en tu coche"), lambda: _pedir_llevar(p, pers, True, refrescar),
                              ayuda=tr("Tu coche tiene que estar cerca, y tú a pie. Le das las llaves y conduce; al llegar te las devuelve.")))
    if coche_pareja.activo(p) and p.j.pareja == pid:
        estado = p.cp_estado_txt()
        pr = p.cp()["prestamo"]
        if pr and pr["pid"] == pid:
            ops.append(Opcion(lambda: tr("Devolverle su coche. ") + p.cp_estado_txt(), lambda: decir(*_inv(p.cp_devolver(pers))),
                              ayuda=tr("Su coche tiene que estar cerca. Mira si tiene golpes, si está sin gasolina, si llegas tarde o con la policía detrás: cada cosa le enfada. "
                                       "Si está como lo dejó, os acerca.")))
        else:
            if estado:
                ops.append(Opcion(estado, ayuda=tr("Uno de tus coches, prestado a tu pareja.")))
            ops.append(Opcion(tr("Pedirle su coche prestado"), lambda: _en_persona(p, pers, lambda: decir(*_inv(p.cp_pedir(pers)))),
                              ayuda=tr("En persona, cuando la relación va muy en serio. Puede decir que sí o que no. Si dice que sí, te da las llaves: tienes que devolvérselo a tiempo, "
                                       "sin golpes, con gasolina y sin la policía detrás. Si te lo roban o lo destrozas, se enfada mucho y le pagas buena parte de lo que vale.")))
        if p.cp_peticion():
            pe, f = p.cp_peticion()
            ops.append(Opcion(tr("Te pide tu {coche}: dejárselo").format(coche=p.cp_nombre_ficha(f)), lambda: decir(p.cp_responder(pers, True)),
                              ayuda=tr("Se lo lleva de donde está y te lo devuelve en unos días en el mismo sitio. Os acerca.")))
            ops.append(Opcion(tr("Decirle que no te deja el coche"), lambda: decir(p.cp_responder(pers, False)), ayuda=tr("Le sienta algo mal.")))
        ops += coche_pareja.opciones_reclamo(p, pers, decir)
    if suenos.activo(p):
        ops += _opciones_sueno(p, pers, decir)
    return ops


def _inv(par):
    """(hecho, frase) → (frase, hecho), para decir()."""
    return par[1], par[0]


def _en_persona(p, pers, f):
    from . import encuentros
    if not encuentros.cara_a_cara(p, pers):
        p.app.son("error")
        p.app.decir(encuentros.lejos_txt(p, pers), True)
        return
    f()


def _elegir_destino(p, al_elegir):
    from .menus_juego import lista_lugares

    lista_lugares(p, al_elegir, tr("¿A dónde te lleva?"))    # al elegir, se cierran los menús y vuelves al juego


def _pedir_llevar(p, pers, en_tuyo, refrescar):
    from . import llevar_conocido
    app = p.app
    motivo = llevar_conocido.motivo_ahora(p)
    if motivo:
        app.son("error")
        app.decir(motivo, True)
        return

    def hecho(l):
        ok, t = llevar_conocido.pedir(p, pers, l, en_tuyo)
        if not ok:
            app.son("error")
        while app.pila and app.pila[-1] is not p:
            app.cerrar(app.pila[-1])
        app.decir(t, True)
    ops = []
    if p.gps:
        ops.append(Opcion(tr("Al destino de tu GPS: {d}").format(d=p.gps.get("nombre", "")), lambda: hecho(None), ayuda=tr("Te lleva a donde ya tienes marcado.")))
    ops.append(Opcion(tr("Elegir el sitio en la lista de lugares"), lambda: _elegir_destino(p, hecho), ayuda=tr("Todos los lugares de la localidad, y de otras.")))
    ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
    m = Menu(app, tr("¿A dónde le pides que te lleve?"), ops)
    app.abrir(m)


def _opciones_sueno(p, pers, decir):
    s = p.sn_actual(pers)
    ops = [Opcion(lambda: p.sn_txt(pers), ayuda=tr("Lo que sueña y lo que lleva ahorrado, cuando hay confianza para que te lo cuente. Si lo cumple, aquí se dice."))]
    if s is None or not p.sn_conoce(pers["id"]):
        return ops
    app = p.app
    falta = p.sn_falta(pers)

    def dar(euros):
        return lambda: decir(*_inv(p.sn_dar_dinero(pers, euros)))
    if falta > 0:
        total = {"estudios": tr("Pagarle los estudios: {e} euros"), "viaje": tr("Pagarle el viaje: {e} euros")}.get(s["tipo"], tr("Darle todo lo que le falta: {e} euros"))

        def menu_dinero():
            lista = [Opcion(tr("{pct} por ciento de lo que le falta: {e} euros").format(pct=pct, e=max(1, falta * pct // 100)), dar(max(1, falta * pct // 100)),
                            ayuda=tr("Cuanto más le das, más os acerca, y más le cuesta aceptarlo si es orgullos{o}.").replace("{o}", "a" if pers.get("genero") == "m" else "o"))
                     for pct in (10, 25, 50)]
            lista.append(Opcion(total.format(e=falta), dar(falta), ayuda=tr("Con esto ya lo tiene todo, si lo acepta. Se cumple cuando diga la opción Cuánto tarda en cumplirse un sueño pagado: de serie, en unos días, y te lo cuenta.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(mm)))
            mm = Menu(app, tr("Ayudarle con dinero. Le faltan {e} euros").format(e=falta), lista)
            app.abrir(mm)
        ops.append(Opcion(tr("Ayudarle con dinero para su sueño"), menu_dinero,
                          ayuda=tr("Le das una parte o todo lo que falta. Decide si lo acepta: según su orgullo, lo que os queréis y lo mucho que le das.")))
    if s["tipo"] == "negocio":
        negocios = p.sn_negocios_tuyos(s)
        for l, _ in negocios:
            ops.append(Opcion(tr("Regalarle tu negocio {local}").format(local=l.nombre), (lambda l=l: _en_persona(p, pers, lambda: confirmar_regalo(
                p, tr("¿Regalarle {local} a {n}?").format(local=l.nombre, n=pers["nombre"]), aviso_negocio(p), lambda: decir(*_inv(p.sn_dar_negocio(pers, l)))))),
                              ayuda=tr("Se lo cedes, como al cederlo a su gente: sigue igual, pero es suyo y tú entras como cliente. Su sueño se cumple, si lo acepta. Antes de dárselo se te pregunta: no se puede deshacer.")))
    if s["tipo"] == "vehiculo":
        for g, f in p.sn_vehiculos_tuyos(s)[:6]:
            ops.append(Opcion(tr("Regalarle tu {coche}").format(coche=p.cp_nombre_ficha(f)), (lambda g=g, f=f: _en_persona(p, pers, lambda: confirmar_regalo(
                p, tr("¿Regalarle tu {coche} a {n}?").format(coche=p.cp_nombre_ficha(f), n=pers["nombre"]), tr("Será suyo para siempre: no se puede recuperar."),
                lambda: decir(*_inv(p.sn_dar_vehiculo(pers, g, f)))))),
                              ayuda=tr("Sale de tu garaje y es suyo para siempre. Su sueño se cumple, si lo acepta.")))
    return ops


def opciones_movil(p, Opcion_):
    """Lo que se añade al móvil: dormir en la calle y, si alguien te lleva, pedirle que pare."""
    from . import dormir_calle, llevar_conocido
    ops = []
    if p.en_servidor:
        return ops
    c = llevar_conocido.es_suyo(p)
    if c:
        def parar():
            p.app.decir(llevar_conocido.parar(p), True)
        ops.append(Opcion_(tr("Te lleva {n}: pedirle que pare aquí").format(n=c["nombre"]), parar,
                           ayuda=tr("Para en cuanto puede y te bajas con la F. Para otro destino o para despedirle, su ficha en Vida social.")))
    if dormir_calle.activo(p) and p.casa_aqui() is None:
        def dormir(noche):
            def f():
                while p.app.pila and p.app.pila[-1] is not p:
                    p.app.cerrar(p.app.pila[-1])
                t = p.dc_dormir(noche)
                if t:
                    p.decir(t, True)
            return f

        def menu():
            s, nombre = p.dc_sitio()
            if s is None:
                p.app.son("error")
                p.app.decir(nombre, True)
                return
            m = Menu(p.app, tr("Dormir aquí: {sitio}").format(sitio=nombre), [
                Opcion_(tr("Pasar la noche: unas {h} horas").format(h=int(dormir_calle.AJ("horas_noche"))), dormir(True),
                        ayuda=tr("No descansas como en una cama, y según el sitio, el barrio, la hora y el tiempo te pueden robar, despertar la policía o calar la lluvia. Alguien amable, a veces, te deja una manta.")),
                Opcion_(tr("Echar una cabezada: unas {h} horas").format(h=int(dormir_calle.AJ("horas_cabezada"))), dormir(False),
                        ayuda=tr("Menos tiempo, los mismos riesgos.")),
                Opcion_(tr("Mejor no"), lambda: p.app.cerrar(m))])
            p.app.abrir(m)
        ops.append(Opcion_(tr("Dormir aquí, en la calle o en tu coche"), menu,
                           ayuda=tr("Cuando no tienes casa o no llegas. El sitio sale de lo que tienes cerca: tu coche, un cajero, un portal, la playa o un banco de la calle.")))
    return ops
