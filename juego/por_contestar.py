"""«Por contestar», en el móvil: todo lo que alguien te ha pedido y espera que digas algo, en un solo sitio, para aceptarlo,
rechazarlo o ir.

No guarda lo que te piden: lo lee de donde está (la invitación, de tus relaciones; el favor, de tu familia...), así que lo
que ya no vale desaparece solo. Contestar llama a lo de cada sitio, que sigue decidiendo lo que pasa. Lo que antes era solo
una frase se puede contestar aquí: ir juntos a la fiesta, el cumpleaños de quien te alquila una casa y lo que te pide quien
vive contigo.

Cuando aparece algo nuevo, se dice una vez dónde se contesta, salvo con la opción «Decir dónde se contesta» en no.

Un subsistema suma lo suyo con por_contestar(), que devuelve una lista de Peticion. Subsistema p.sis.por_contestar; lo
contestado, en j.contestado (estado_avisos_movil.py).
"""
from dataclasses import dataclass
from typing import Callable, Optional

from . import alcaldia, convivencia, decisiones_pendientes, domicilio, encuentros, inquilinos_trato, menus_alcaldia, menus_poder, policia_bandas, reserva_policia
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_por_contestar", {"mirar_cada": 3, "fiesta_minutos": 60, "rechazar_cumple": 1, "rechazar_pareja": 1}, {
    "frases_donde": [tr("Contéstalo en el móvil, en Por contestar.")],
    "frases_fiesta_si": [tr("Quedas con {n} en {lugar}. Te lo marco en el GPS.")],
    "frases_fiesta_no": [tr("{n}: «Otra vez será. Pásalo bien»."), tr("{n} lo entiende. Ya habrá otra fiesta.")],
    "frases_cumple_si": [tr("Le dices que cuente contigo. El día de su cumpleaños, llama a su puerta: {casa}.")],
    "frases_cumple_no": [tr("Le dices que no puedes. {n} te lo agradece: mejor saberlo.")],
    "frases_pareja_no": [tr("Le dices que ahora no puede ser. {n} pone mala cara, pero prefiere que se lo digas.")],
}, cero=("rechazar_cumple", "rechazar_pareja"))


@dataclass(frozen=True)
class Peticion:
    """Algo que espera respuesta. Con `abrir`, ya tiene su menú para contestar; si no, lo que haya de aceptar, rechazar e ir:
    cada uno, (texto, función que devuelve lo que se dice, ayuda)."""
    clave: str
    texto: str
    ayuda: str = ""
    abrir: Optional[Callable] = None
    aceptar: Optional[tuple] = None
    rechazar: Optional[tuple] = None
    ir: Optional[tuple] = None


@registrar
class PorContestar(Subsistema):
    nombre = "por_contestar"

    def __init__(self, p):
        super().__init__(p)
        self._vistas = None                                  # las claves que ya se han dicho; None, aún sin mirar
        self._t = 0.0

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    def activo(self):
        return self.p.sis.movil.activo()

    def st(self):
        return self.j.contestado

    # ------------------------------------------------------------------ lo que hay
    def pendientes(self):
        """Todas las peticiones, primero las de la gente y luego las del trabajo y la calle."""
        if not self.activo():
            return []
        lista = []
        for fuente in (self._invitacion, self._fiesta, self._cumples_inquilinos, self._cumples_gente, self._cumples_hijos, self._cumples_banda,
                       self._pareja, self._coche, self._oficio, self._cita_esquiva, self._notificaciones, self._decisiones, self._campana,
                       self._testigo, self._policia):
            lista += fuente()
        for s in self.p.sis:
            f = getattr(s, "por_contestar", None)
            if f is not None:
                lista += list(f() or [])
        hechas = self.st().hecho
        return [x for x in lista if hechas.get(x.clave) != self.p.dia]

    def dejar(self, clave):
        """No quieres saber más de esto hoy."""
        h = self.st().hecho
        for k in [k for k, dia in h.items() if dia != self.p.dia]:
            del h[k]
        h[clave] = self.p.dia

    # ---- tu gente
    def _invitacion(self):
        x = encuentros.llamada_social(self.p)
        if x is None:
            return []
        pers, plan = x
        return [Peticion("invitacion:" + pers["id"], tr("{n} te invita. {plan}").format(n=pers["nombre"], plan=encuentros.texto_invitacion(self.p, plan)),
                         tr("Una invitación a salir: puedes aceptarla o decir que mejor otro día."), abrir=lambda: encuentros.atender_invitacion(self.p, pers))]

    def pedir_fiesta(self):
        """Tu pareja quiere ir contigo a la fiesta de ahora (la regla «fiesta_y_pareja»). Devuelve si se le puede contestar."""
        p = self.p
        f = next((f for f in p.fi_ahora() if p.fi_lugar(f) is not None), None)
        if f is None or not p.j.pareja:
            return False
        self.st().fiesta = {"id": f["id"], "dia": p.dia, "pid": p.j.pareja}
        return True

    def _fiesta(self):
        p, x = self.p, self.st().fiesta
        if not x or x.get("pid") != p.j.pareja or not p.vida_sentimental():
            return []
        f = next((f for f in p.fi_ahora() if f["id"] == x.get("id")), None)
        pers, l = p.persona_social(x["pid"]), p.fi_lugar(f) if f else None
        if pers is None or l is None:
            return []
        n = pers["nombre"]

        def si():
            self.st().fiesta = {}
            encuentros.quedar(p, x["pid"], n, l, encuentros.ahora(p) + AJ("fiesta_minutos"))
            p.gps_a_lugar(l, callar=True)
            return AJ.frase("frases_fiesta_si", n=n, lugar=l.nombre)

        def no():
            self.st().fiesta = {}
            return AJ.frase("frases_fiesta_no", n=n)
        return [Peticion("fiesta:%s:%s" % (x["id"], x["dia"]), tr("{n} quiere ir contigo a la fiesta: {fiesta}, en {lugar}").format(n=n, fiesta=f["nombre"], lugar=l.nombre),
                         tr("Puedes quedar allí o decirle que hoy no. Decir que no, no os separa."),
                         aceptar=(tr("Quedar allí, dentro de una hora"), si, tr("Se apunta como cualquier cita y el GPS te lleva.")),
                         rechazar=(tr("Decirle que hoy no"), no, tr("No pasa nada: ya habrá otra fiesta.")))]

    def _cumples_inquilinos(self):
        p, out = self.p, []
        for lid, _, f in inquilinos_trato.fichas(p):
            if f.get("invita") is None or f.get("fue") or int(f["invita"]) < p.dia:
                continue
            l, n = p.lug(lid), f["nombre"]
            if l is None:
                continue
            casa, hoy = p.nombre_lugar(l), int(f["invita"]) == p.dia
            if f.get("cumple_si") == f["invita"] and not hoy:
                continue                                     # ya le has dicho que irás: vuelve a salir el día del cumpleaños

            def si(f=f, casa=casa):
                f["cumple_si"] = f["invita"]
                return AJ.frase("frases_cumple_si", n=f["nombre"], casa=casa)

            def no(f=f):
                f.pop("invita", None)
                inquilinos_trato.cambiar_confianza(p, f, -AJ("rechazar_cumple"), sonar=False)
                return AJ.frase("frases_cumple_no", n=f["nombre"])
            texto = tr("Hoy es el cumpleaños de {n}, que te ha invitado. Es en {casa}") if hoy else tr("{n} te invita mañana a su cumpleaños. Es en {casa}")
            out.append(Peticion("cumple:%s:%s%s" % (lid, f["invita"], ":hoy" if hoy else ""), texto.format(n=n, casa=casa),
                                tr("Para ir, llama a su puerta el día del cumpleaños. Si no puedes, díselo: molesta menos que faltar."),
                                aceptar=None if hoy else (tr("Decirle que irás"), si, tr("El día del cumpleaños vuelve a salir aquí, para que no se te pase.")),
                                rechazar=(tr("Decirle que no puedes"), no, tr("Se queda un poco triste, pero mucho menos que si faltas sin avisar.")),
                                ir=self._ir(l) if hoy else None))
        return out

    def _cumples_gente(self):
        p, out = self.p, []
        if not p.cfg["gustos_cumples"] or p.en_servidor:
            return out
        for clave, n, pers, social in p.vs_gente():
            if p.vs_cumple_en(clave) != 0 or p.vs_ficha(clave).get("fel") == p.dia:
                continue

            def felicitar(clave=clave, n=n, pers=pers, social=social):
                return p.vs_felicitar(clave, n, pers.get("genero", "h"), pid=pers.get("id") if social else None, conocido=None if social else pers)
            out.append(Peticion("felicitar:" + clave, tr("Hoy es el cumpleaños de {n}").format(n=n),
                                tr("Con felicitarle ya quedas bien. Un regalo de lo que le gusta vale más."),
                                aceptar=(tr("Llamar para felicitarle"), felicitar, tr("Una llamada corta.")), rechazar=self._no_hacer("felicitar:" + clave)))
        return out

    def _cumples_hijos(self):
        p, out = self.p, []
        for h in (p.fam().get("hijos") or []) if p.cfg["tener_hijos"] else []:
            if h.get("cumple_hoy") == p.dia:
                casa = p.fam_casa(h)
                out.append(Peticion("hijo:%s" % h.get("id", h.get("nombre")), tr("Hoy es el cumpleaños de {n}: celébralo en casa").format(n=h.get("nombre", "")),
                                    tr("En el menú de vuestra casa, con {n}, está celebrar su cumpleaños.").format(n=h.get("nombre", "")), ir=self._ir(casa)))
        return out

    def _cumples_banda(self):
        p, s = self.p, self.p.sis.sedes
        if not s.activo() or not s.lista():
            return []
        sede = next((l for l in p.lugares.values() if s.sede_de_lugar(l) is not None), None)
        return [Peticion("miembro:%s" % f["id"], tr("Hoy es el cumpleaños de {n}, de tu banda: celébralo en la sede").format(n=f["n"]),
                         tr("En el menú de la sede está celebrar su cumpleaños."), rechazar=self._no_hacer("miembro:%s" % f["id"]), ir=self._ir(sede))
                for f in s.cumplen_hoy() if self.j.sedes.celebrado.get(str(f["id"])) != p.dia]

    def _pareja(self):
        """Lo que te ha pedido quien vive contigo."""
        p, pet, pers = self.p, self.j.peticion_pareja, self.p.conviviente()
        if not pet or not pers:
            return []
        que, aceptar, ir = pet.get("que"), None, self._ir(p.casa_comun())
        if que == "dinero":
            n = convivencia.AJ.entero("dinero_minimo")
            aceptar = (tr("Darle {euros}").format(euros=euros(n)), lambda: p.dar_dinero_pareja(pers, n), tr("Sale de lo que llevas encima."))
        elif que == "cena":
            aceptar = (tr("Pedir la cena a domicilio"), lambda: domicilio.menu_domicilio(p), tr("Abre la carta. Tiene que llegar a vuestra casa."))

        def no():
            self.j.peticion_pareja = None
            p.sumar_afinidad(pers["id"], -AJ.entero("rechazar_pareja"))
            return AJ.frase("frases_pareja_no", n=pers["nombre"])
        return [Peticion("pareja:%s:%s" % (que, pet.get("dia")), p.peticion_txt(), tr("Si se pasa el plazo sin contestar, le sienta peor que un no."),
                         aceptar=aceptar, rechazar=(tr("Decirle que ahora no puede ser"), no, tr("Le sienta un poco mal, pero menos que olvidarlo.")), ir=ir)]

    def _coche(self):
        p = self.p
        x, pers = p.cp_peticion(), p.persona_social(self.j.pareja) if self.j.pareja else None
        if x is None or pers is None:
            return []
        return [Peticion("coche:%s" % p.dia, tr("{n} te pide prestado hoy tu {coche}").format(n=pers["nombre"], coche=p.cp_nombre_ficha(x[1])),
                         tr("Si no contestas hoy, se apaña sin él."),
                         aceptar=(tr("Dejárselo"), lambda: p.cp_responder(pers, True), tr("Te lo devuelve en unas horas.")),
                         rechazar=(tr("Decirle que no"), lambda: p.cp_responder(pers, False), ""))]

    def _oficio(self):
        p, s = self.p, self.p.sis.pareja_banda
        o = s.st.oficio if isinstance(s.st.oficio, dict) else {}
        pers = p.persona_social(self.j.pareja) if self.j.pareja else None
        if o.get("exige") is None or pers is None:
            return []
        return [Peticion("oficio:%s" % o["exige"], tr("{n} quiere que habléis de tu trabajo").format(n=pers["nombre"]), tr("Tu trabajo le preocupa. Si lo dejas estar, os aleja."),
                         aceptar=(tr("Hablarlo por teléfono"), lambda: s.calmar(self.j.pareja, pers), tr("Le escuchas y se tranquiliza.")),
                         rechazar=self._no_hacer("oficio:%s" % o["exige"]))]

    def _cita_esquiva(self):
        p, pr = self.p, self.j.esquiva.prueba
        l = p.lug(pr["lugar"]) if pr else None
        if l is None:
            return []
        cuando = tr("hoy") if int(pr["dia"]) == p.dia else tr("mañana")
        return [Peticion("esquiva:%s" % pr["dia"], tr("{n} te espera {cuando} a las {hora} en {lugar}").format(
            n=p.sis.esquiva.perfil()["nombre"], cuando=cuando, hora=encuentros._hora(int(pr["hora"]) * 60), lugar=p.nombre_lugar(l)),
            tr("No hace falta contestar: basta con ir a esa hora."), ir=self._ir(l))]

    # ---- el trabajo y la calle
    def _notificaciones(self):
        """Lo que pide respuesta desde su propia notificación: tu familia, los de tu banda, tus locales, el casino..."""
        movil = self.p.sis.movil
        return [Peticion("aviso:%s:%s" % (n["accion"]["sis"], n["accion"]["ref"]), n["t"], tr("Intro abre lo que puedes contestar."), abrir=lambda n=n: movil.abrir_notificacion(n))
                for n in reversed(movil.pendientes())]

    def _decisiones(self):
        p = self.p
        con_aviso = any(n["accion"].get("sis") == "clientela" for n in p.sis.movil.pendientes())      # el pedido de género ya sale por su notificación
        return [Peticion("decision:" + ":".join(str(x) for x in d.clave), d.texto, d.ayuda, abrir=d.abrir)
                for d in decisiones_pendientes.reunir(p) if not (con_aviso and d.clave[0] == "genero")]

    def _campana(self):
        p, out = self.p, []
        c = None if p.en_servidor else p.alc_cand()
        q = alcaldia.pregunta_def(c["pregunta"]) if c and c.get("pregunta") else None
        if q:
            out.append(Peticion("campana:%s" % c["loc"], tr("La periodista espera respuesta: {q}").format(q=q["texto"]),
                                tr("Si no contestas antes de medianoche, pierdes apoyo."), abrir=lambda: menus_alcaldia.menu_campana(p, c["loc"])))
        return out

    def _testigo(self):
        p = self.p
        return [Peticion("testigo", p.po_testigo_txt(), tr("Pagarle, hacerle un recado, amenazarle o negarte."), abrir=lambda: menus_poder.menu_testigo(p))] if p.po().get("testigo") else []

    def _policia(self):
        """El soborno de una banda y el encargo de la comisaría: sus opciones de siempre, las mismas de arriba del móvil."""
        p, out = self.p, []
        for que, ops in (("soborno", policia_bandas.opciones_movil(p, Opcion)), ("encargo", reserva_policia.opciones_encargo(p, Opcion))):
            if len(ops) == 1:
                out.append(Peticion(que, ops[0].texto, ops[0].ayuda, abrir=ops[0].accion))
            elif ops:
                out.append(Peticion(que, p.res_encargo_txt(), ops[0].ayuda, aceptar=(tr("Aceptarlo"), ops[0].accion, ops[0].ayuda),
                                    rechazar=(tr("Rechazarlo"), ops[1].accion, ops[1].ayuda)))
        return out

    # ---- piezas
    def _ir(self, l):
        if l is None:
            return None
        return (tr("Ir: marcar {lugar} en el GPS").format(lugar=self.p.nombre_lugar(l)), lambda: self._marcar(l), tr("Cierra el móvil y el GPS te lleva. Tu objetivo se recupera con Mayúsculas O."))

    def _marcar(self, l):
        self._al_juego()
        self.p.gps_a_lugar(l, desvio=True)

    def _no_hacer(self, clave):
        return (tr("Dejarlo estar"), lambda: (self.dejar(clave), tr("De acuerdo: no te lo recuerdo más hoy."))[1], tr("Lo quita de la lista por hoy. No contesta nada."))

    def _al_juego(self):
        app = self.p.app
        while app.pila and app.pila[-1] is not self.p:
            app.cerrar(app.pila[-1])

    # ------------------------------------------------------------------ decir dónde se contesta
    def _al_tiempo(self, minutos, dt=0.0):
        self._t -= dt
        if self._t > 0 and self._vistas is not None or not self.activo():
            return
        self._t = AJ("mirar_cada")
        ahora = {x.clave for x in self.pendientes()}
        nuevas = ahora - self._vistas if self._vistas is not None else set()
        self._vistas = ahora
        if nuevas and self.p.cfg["avisos_donde"] and dt:
            dicho = list(self.p.voz.historial)[-3:]
            if not any(tr("Por contestar") in t for t in dicho):
                self.p.decir(AJ.frase("frases_donde"))

    # ------------------------------------------------------------------ el menú
    def opciones_movil(self, Opcion_, refrescar):
        """Arriba del móvil, suelta, en la lista y por categorías; solo si hay algo."""
        n = len(self.pendientes())
        if not n:
            return []
        return [Opcion_(tr("Por contestar: {n}").format(n=n), lambda: self.menu(refrescar),
                        ayuda=tr("Lo que alguien te ha pedido y espera que digas algo: invitaciones, cumpleaños, favores y decisiones. Desde aquí se acepta, se rechaza o se va."))]

    def menu(self, al_cerrar=None):
        app = self.p.app

        def abrir(x):
            return lambda: self.abrir(x, lambda: m.refrescar(False))

        def ops():
            lista = [Opcion(x.texto, abrir(x), ayuda=x.ayuda) for x in self.pendientes()]
            return lista or [Opcion(tr("No hay nada que espere tu respuesta"), ayuda=tr("Cuando alguien te pida algo, saldrá aquí."))]
        m = Menu(app, tr("Por contestar"), ops, al_cerrar=al_cerrar)
        app.abrir(m)

    def abrir(self, x, al_volver=None):
        """Contestar a una petición: su menú de siempre o aceptar, rechazar e ir."""
        app = self.p.app
        if x.clave not in {y.clave for y in self.pendientes()}:
            app.decir(tr("Eso ya no espera respuesta."), True)
            return al_volver and al_volver()
        if x.abrir is not None:
            if x.abrir() is False:
                app.decir(tr("Eso ya no espera respuesta."), True)
            return None

        def hacer(fn):
            def f():
                app.cerrar(m)
                t = fn()
                if isinstance(t, str) and t:
                    app.decir(t, True)
                if al_volver:
                    al_volver()
            return f
        m = Menu(app, x.texto, [Opcion(q[0], hacer(q[1]), ayuda=q[2] or None, callado=True) for q in (x.aceptar, x.rechazar, x.ir) if q]
                 + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Sin contestar: sigue en Por contestar."))], intro=x.ayuda)
        app.abrir(m)


def opciones(si_no, lista_p, D):
    return [si_no("avisos_donde", tr("Decir dónde se contesta"),
                  tr("Con sí, que es lo de serie, cuando alguien te pide algo que espera respuesta se dice también dónde se contesta: en el móvil, en Por contestar. Con no, "
                     "solo se oye lo que te piden, y sigue saliendo en el móvil."))]
