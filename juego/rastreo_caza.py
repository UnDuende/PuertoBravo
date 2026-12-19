"""Seguir el rastro de una presa antes de salir a cazar. Opción «rastreo_caza» (Opciones, El campo, la caza y la pesca).

- En la caseta del coto, «Rastrear una pieza»: eliges una presa que se pueda cazar ahora (en temporada, no protegida y de
  esta localidad) y sigues sus huellas, a pie o con un perro. Cuesta horas y puede salir mal. Si sale bien, la próxima
  salida a cazar de hoy empieza con esa pieza localizada y más cerca. Al cambiar de día, o si la presa deja de poderse
  cazar, la ventaja se pierde.
- El perro: el del coto se alquila. Si llevas contigo tu propio perro (el de la protectora, perros.py) y es de una raza
  con buen olfato, va él, gratis, y rastrea según su olfato. Es el único perro de caza del juego.
- El rastro de sangre: si en la jornada hieres una pieza sin abatirla, huye herida y deja un rastro que ese día es más
  fácil de seguir. Solo con esta opción encendida (sin ella, un tiro que no abate es un tiro fallado).

Los números y las frases, en ocio.json («rastreo_caza») y en el editor. Subsistema p.sis.rastreo_caza; el estado en
j.rastreo_caza (estado_caza.py).
"""
import random

from . import contenido
from . import ocio
from . import perros
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AZAR = random.Random()

AJ = Ajustes("rastreo_caza", {
    "rastreo_horas": 1.5, "rastreo_prob": 45, "rastreo_perro": 25, "rastreo_precio_perro": 25, "rastreo_punteria": 3,
    "rastreo_cerca": 60, "rastreo_sangre": 20, "herida_pct": 35, "perro_olfato_min": 8, "perro_olfato_extra": 3,
}, {
    "frases_sin_presas": [tr("Ahora no hay en este coto ninguna presa que se pueda cazar: todo está en veda.")],
    "frases_ya_siguiendo": [tr("Ya tienes una pieza localizada para hoy. Sal a cazarla.")],
    "frases_sigue": [tr("Sigues las huellas durante {h}: te llevan cerca de la pieza. La próxima salida a cazar de hoy empezará con ella a tiro."),
                     tr("Encuentras sus excrementos frescos y unas huellas claras en el barro, y das con su querencia en {h}. Sal a cazar hoy y la tendrás cerca.")],
    "frases_pierde": [tr("Sigues las huellas durante {h}, pero se borran en un pedregal y pierdes la pieza."),
                      tr("Tras {h} de rastro, el viento cambia: la pieza te huele y se va lejos.")],
    "frases_sangre": [tr("La sangre en las hojas confirma que va herida: es fácil de seguir.")],
    "frases_herida": [tr("Le das, pero no cae: huye herida y deja un rastro de sangre que hoy se puede seguir.")],
}, cero=("rastreo_perro", "rastreo_precio_perro", "rastreo_punteria", "rastreo_sangre", "herida_pct", "perro_olfato_extra"))


@registrar
class RastreoCaza(Subsistema):
    nombre = "rastreo_caza"

    def si(self):
        return bool(self.p.cfg["rastreo_caza"]) and contenido.permite(self.p, "rastreo_caza")

    def st(self):
        return self.j.rastreo_caza

    # ------------------------------------------------------------------ las presas y la ventaja
    def presas(self):
        """Las presas que se pueden rastrear y cazar ahora aquí, en regla."""
        return [x for x in ocio.presas_normales(self.p) if ocio.en_temporada(self.p, x)]

    def ventaja(self):
        """La pieza localizada hoy, si la hay y aún se puede cazar: su presa, o None."""
        v = self.st().ventaja
        if not v or int(v.get("dia", -1)) != self.p.dia:
            return None
        pr = ocio.presa_de(self.p, v.get("presa"))
        return pr if pr and pr in self.presas() else None

    def perro_propio(self):
        """Tu perro, si va contigo, está sano y es de una raza con buen olfato para cazar: (nombre, olfato), o None."""
        p = self.p
        if not p.j.perro or p.perro() is None or p.j.mascotas_mas.enfermo or p.perro_asustado():
            return None
        olfato = perros.car(perros.raza(p), "olfato")
        return (p.j.perro, olfato) if olfato >= AJ("perro_olfato_min") else None

    def prob(self, perro=None, ident=None):
        """De 0 a 1. perro: None (a pie), "coto" o el olfato de tu perro."""
        pr = AJ("rastreo_prob") + AJ("rastreo_punteria") * self.p.nivel("punteria")
        if perro == "coto":
            pr += AJ("rastreo_perro")
        elif perro is not None:
            pr += AJ("rastreo_perro") + (float(perro) - AJ("perro_olfato_min")) * AJ("perro_olfato_extra")
        if ident and self.sangre_hoy(ident):
            pr += AJ("rastreo_sangre")
        return max(5.0, min(95.0, pr)) / 100.0

    def sangre_hoy(self, ident):
        return int(self.st().sangre.get(ident, -1)) == self.p.dia

    def herida(self, presa, rng=random):
        """Un tiro que no abate: ¿la deja herida, con su rastro de sangre? Solo con el rastreo encendido. Devuelve la frase."""
        if not self.si() or rng.random() * 100 >= AJ("herida_pct"):
            return ""
        st = self.st()
        st.sangre = dict(st.sangre, **{presa["id"]: self.p.dia})
        return AJ.frase("frases_herida", rng=rng)

    # ------------------------------------------------------------------ rastrear
    def rastrear(self, ident, perro=None, azar=None):
        """perro: None (a pie), "coto" (alquilado) o "propio". Devuelve lo que se dice."""
        azar = azar or AZAR
        p = self.p
        presa = ocio.presa_de(p, ident)
        if not presa or presa not in self.presas():
            return AJ.frase("frases_sin_presas", rng=azar)
        if self.ventaja() is not None:
            return AJ.frase("frases_ya_siguiendo", rng=azar)
        if perro == "coto" and not p.pagar(AJ.entero("rastreo_precio_perro")):
            return ""
        propio = self.perro_propio() if perro == "propio" else None
        if perro == "propio" and propio is None:
            return tr("Tu perro no puede rastrear ahora: tiene que ir contigo, estar sano y ser de una raza con buen olfato.")
        h = AJ("rastreo_horas")
        p.pasar_horas(h)
        st = self.st()
        st.stats = dict(st.stats, intentos=int(st.stats.get("intentos", 0)) + 1)
        if perro:
            st.stats["con_perro"] = int(st.stats.get("con_perro", 0)) + 1
            p.son("perro_olfatea", vol=0.7)
        else:
            p.son("caza_pista", vol=0.7)
        exito = azar.random() < self.prob(propio[1] if propio else perro, ident)
        quien = ""
        if perro == "coto":
            quien = tr("El perro del coto va delante, con la nariz pegada al suelo.") + " "
        elif propio:
            quien = tr("{perro} va delante, con la nariz pegada al suelo.").format(perro=propio[0]) + " "
        if not exito:
            return quien + AJ.frase("frases_pierde", rng=azar, h=ocio.horas_txt(h))
        st.ventaja = {"presa": ident, "dia": p.dia, "perro": perro or ""}
        st.stats["aciertos"] = int(st.stats.get("aciertos", 0)) + 1
        p.son("ladrido" if perro else str(presa.get("sonido") or "caza_pasos"), vol=0.6)      # el perro la levanta, o la oyes tú
        t = quien + AJ.frase("frases_sigue", rng=azar, h=ocio.horas_txt(h))
        return t + (" " + AJ.frase("frases_sangre", rng=azar) if self.sangre_hoy(ident) else "")

    def contexto_caza(self):
        """Lo que se pasa a la jornada de caza: la pieza localizada, que se gasta al salir."""
        pr = self.ventaja() if self.si() else None
        self.st().ventaja = {}
        if pr is None:
            return {}
        return {"ventaja": pr["id"], "ventaja_factor": max(0.3, min(1.0, AJ("rastreo_cerca") / 100.0))}

    # ------------------------------------------------------------------ textos y menús
    def estado_txt(self):
        pr = self.ventaja()
        if pr is not None:
            return ocio.segun_genero(pr, tr("Tienes localizado un {nombre}: sal a cazar hoy y empezarás con él cerca."),
                                     tr("Tienes localizada una {nombre}: sal a cazar hoy y empezarás con ella cerca.")).format(nombre=pr["nombre"])
        s = self.st().stats
        return tr("Hoy no tienes ninguna pieza localizada. Llevas {n} rastreos y has acertado en {ok}.").format(n=int(s.get("intentos", 0)), ok=int(s.get("aciertos", 0)))

    def opciones_coto(self, arriba=None):
        if not self.si():
            return []
        return [Opcion(lambda: self.estado_txt() if self.ventaja() is not None else tr("Rastrear una pieza, a pie o con un perro"), lambda: self.menu(arriba),
                       ayuda=tr("Sigues las huellas de una presa que se pueda cazar ahora. Si das con ella, la próxima salida a cazar de hoy empieza con ella cerca."))]

    def menu(self, arriba=None):
        app = self.p.app

        def hacer(ident, perro):
            def f():
                t = self.rastrear(ident, perro)
                if t:
                    app.decir(t, True)
                app.cerrar(m)
                if arriba is not None:
                    arriba.refrescar(False)
            return f

        def ops():
            o = [Opcion(lambda: self.estado_txt(), ayuda=tr("La pieza que tienes localizada hoy y cuántos rastreos llevas."))]
            propio = self.perro_propio()
            h = ocio.horas_txt(AJ("rastreo_horas"))
            for pr in self.presas():
                nombre = pr["nombre"]
                o.append(Opcion(tr("Seguir a pie el rastro: {presa}, {h}").format(presa=nombre, h=h), hacer(pr["id"], None),
                                ayuda=tr("A pie es más difícil: lo bien que leas las huellas depende de tu puntería y tu oficio. Probabilidad, un {pct} por ciento.").format(
                                    pct=int(self.prob(None, pr["id"]) * 100))))
                if propio:
                    o.append(Opcion(tr("Seguir el rastro con {perro}: {presa}").format(perro=propio[0], presa=nombre), hacer(pr["id"], "propio"),
                                    ayuda=tr("Tu perro tiene buen olfato y va gratis. Probabilidad, un {pct} por ciento.").format(pct=int(self.prob(propio[1], pr["id"]) * 100))))
                else:
                    o.append(Opcion(tr("Seguir el rastro con el perro del coto: {presa}, {euros}").format(presa=nombre, euros=euros(AJ.entero("rastreo_precio_perro"))),
                                    hacer(pr["id"], "coto"),
                                    ayuda=tr("Alquilas el perro del coto. Probabilidad, un {pct} por ciento. Si llevas contigo un perro tuyo de buen olfato, como un beagle o un podenco, va él gratis.").format(
                                        pct=int(self.prob("coto", pr["id"]) * 100))))
            if len(o) == 1:
                o.append(Opcion(AJ.frase("frases_sin_presas"), ayuda=tr("Mira la temporada en la caseta, o prueba en otro coto.")))
            o.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return o
        m = Menu(app, tr("Rastrear una pieza"), ops)
        app.abrir(m)
        return m

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: la pieza que tienes localizada hoy, si la hay."""
        if not self.si() or self.ventaja() is None:
            return []
        return [Opcion_(lambda: self.estado_txt(), None, ayuda=tr("La pieza que rastreaste hoy. Sal a cazar desde la caseta del coto antes de que acabe el día."))]


def opciones(si_no):
    return [si_no("rastreo_caza", tr("Rastrear las piezas de caza, con perro"),
                  tr("Con sí, que es lo de serie, en la caseta del coto puedes seguir el rastro de una presa en temporada, a pie, alquilando el perro del coto "
                     "o con tu propio perro si va contigo y tiene buen olfato. Si das con ella, la próxima caza del día empieza con la pieza cerca. "
                     "Además, un tiro que no abate puede dejar la pieza herida, con un rastro de sangre que ese día se sigue mejor. "
                     "Con no, nada de eso: un tiro que no abate es un tiro fallado."))]
