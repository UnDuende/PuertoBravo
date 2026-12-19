"""El voluntariado del pueblo: echar una mano en la cooperativa del campo (el consultorio, la campaña de vacunación del
ganado, el comedor de la escuela, los bomberos voluntarios, la patrulla del monte, replantar, la asamblea...).

- En la cooperativa del campo, «Echar una mano en el pueblo». Cada labor lleva sus horas, algunas su material o su
  donativo, y tiene su espera entre veces. No se cobra: sube tu prestigio entre los vecinos (cambiar_ciudadania) y en la
  cooperativa (campo_vida.prestigio, que te paga mejor lo que da tu ganado), y el ánimo.
- Es voluntariado de verdad, el mismo de la ONG de la ciudad (vida.voluntariado): una vez al día entre los dos, cuenta para
  la penitencia de la parroquia (iglesias.igl_cumplir) y en tus estadísticas. Y cada semana el pueblo da para unas
  pocas labores, no para vivir de ellas.
- Hacer guardias con los bomberos voluntarios o patrullar el monte te enseña: en las emergencias del campo
  (emergencias_campo.py) se te da mejor.

Las labores (servicios_rurales) y los números y frases (ajuste_servicios_rurales) están en evolucion.json, con el editor.
Opción «El voluntariado del pueblo» (El campo, la caza y la pesca). En un servidor, con la capacidad «vida». Subsistema
p.sis.servicios_rurales; el estado en j.servicios_rurales (estado_servicios_rurales.py).
"""
from . import contenido
from . import trabajos_mundo as TM
from .ajustes import Ajustes, quien_es
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_servicios_rurales", {"semana_max": 3, "animo": 3}, {
    "frases_hoy_ya": [tr("Hoy ya has echado una mano. Vuelve mañana.")],
    "frases_semana": [tr("Esta semana ya has hecho bastante por el pueblo: los vecinos te dicen que descanses, que ya habrá ocasión.")],
}, cero=("animo",))

SERVICIOS = []         # las labores de los datos (servicios_rurales): se llenan en configurar()


def configurar(datos):
    SERVICIOS[:] = [dict(x) for x in datos.get("servicios_rurales", []) if isinstance(x, dict) and x.get("id") and x.get("nombre") and x.get("hecho")]


def servicio(ident):
    return next((x for x in SERVICIOS if x["id"] == ident), None)


def _num(x, k, serie=0.0):
    try:
        v = x.get(k)
        return float(serie if v is None or v == "" else v)
    except (TypeError, ValueError):
        return float(serie)


@registrar
class ServiciosRurales(Subsistema):
    nombre = "servicios_rurales"

    def si(self):
        return bool(self.p.cfg["servicios_rurales"]) and contenido.permite(self.p, "servicios_rurales")

    def st(self):
        return self.j.servicios_rurales

    def veces(self, ident):
        """Cuántas veces has hecho esa labor (las emergencias del campo miran las de los bomberos y la patrulla)."""
        return int((self.st().stats or {}).get(ident, 0) or 0)

    def faltan(self, x):
        """Días que faltan para poder repetir esa labor; 0 si ya se puede."""
        ultimo = int((self.st().ultimos or {}).get(x["id"], -9999) or -9999)
        return max(0, int(_num(x, "cada", 1)) - (int(self.p.dia) - ultimo))

    def esta_semana(self):
        return sum(1 for d in (self.st().ultimos or {}).values() if int(self.p.dia) - int(d or -9999) < 7)

    def motivo(self, x):
        """Por qué no se puede hacer ahora esa labor; cadena vacía si se puede."""
        if self.j.voluntario_dia == self.p.dia:
            return AJ.frase("frases_hoy_ya")
        if self.faltan(x):
            return tr("Esa labor ya la hiciste hace poco: vuelve dentro de {dias} días.").format(dias=self.faltan(x))
        if self.esta_semana() >= AJ.entero("semana_max"):
            return AJ.frase("frases_semana")
        return ""

    def prestar(self, ident):
        p, x = self.p, servicio(ident)
        if x is None:
            return ""
        mot = self.motivo(x)
        if mot:
            p.app.son("error")
            return mot
        coste = int(_num(x, "coste"))
        if coste > 0 and not p.pagar(coste):
            return ""
        st = self.st()
        st.ultimos = dict(st.ultimos or {}, **{ident: int(p.dia)})
        st.stats = dict(st.stats or {}, **{ident: self.veces(ident) + 1, "labores": int((st.stats or {}).get("labores", 0) or 0) + 1})
        self.j.voluntario_dia = p.dia
        self.j.stats["voluntariado"] = self.j.stats.get("voluntariado", 0) + 1
        p.pasar_horas(_num(x, "horas", 2))
        p.cambiar_ciudadania(_num(x, "ciudadania"))
        if int(_num(x, "prestigio")) and p.sis.campo_vida.si():
            p.sis.campo_vida.prestigio(int(_num(x, "prestigio")))
        p.cambiar_animo(AJ("animo"))
        p.igl_cumplir("voluntariado")                       # cuenta para la penitencia de la parroquia, si tienes una
        p.son(str(x.get("sonido") or "lugar_ong"), cat="interfaz")
        return quien_es(str(x["hecho"]))

    # ------------------------------------------------------------------ el menú de la cooperativa
    def opciones_lugar(self, l):
        if not self.si() or l is None or TM.campo_de(l) is None or not SERVICIOS:
            return []
        return [Opcion(tr("Echar una mano en el pueblo"), self.menu,
                       ayuda=tr("El voluntariado del pueblo: el consultorio, la vacunación del ganado, el comedor de la escuela, los bomberos voluntarios, la "
                                "patrulla del monte y más. No se cobra: sube tu prestigio entre los vecinos y en la cooperativa. Una labor al día como mucho, "
                                "contando la de la ONG de la ciudad, y unas pocas a la semana."))]

    def menu(self):
        app = self.p.app

        def hacer(ident):
            def f():
                t = self.prestar(ident)
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def ops():
            res = []
            for x in SERVICIOS:
                coste = int(_num(x, "coste"))
                texto = tr("{labor}: {horas} horas y {euros}").format(labor=x["nombre"], horas=int(_num(x, "horas", 2)), euros=euros(coste)) if coste \
                    else tr("{labor}: {horas} horas").format(labor=x["nombre"], horas=int(_num(x, "horas", 2)))
                if self.faltan(x):
                    texto = tr("{labor}, dentro de {dias} días").format(labor=texto, dias=self.faltan(x))
                res.append(Opcion(texto, hacer(x["id"]), callado=True, ayuda=str(x.get("ayuda") or "")))
            return res + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a la cooperativa. También sirve Escape."))]
        m = Menu(app, tr("Echar una mano en el pueblo"), ops)
        app.abrir(m)
        return m


def opciones(si_no):
    return [si_no("servicios_rurales", tr("El voluntariado del pueblo"),
                  tr("Con sí, que es lo de serie, en la cooperativa del campo puedes echar una mano en el pueblo: llevar material al consultorio, ayudar en la "
                     "vacunación del ganado, en el comedor de la escuela, hacer guardia con los bomberos voluntarios, patrullar el monte, replantar, ir a la "
                     "asamblea de la cooperativa y más. No se cobra: sube tu prestigio entre los vecinos y en la cooperativa, y las guardias con los bomberos y "
                     "la patrulla te enseñan para las emergencias del campo. Es el mismo voluntariado que el de la ONG: una vez al día entre los dos, y unas "
                     "pocas labores a la semana. Con no, nada de esto. En un servidor en línea, con la vida diaria encendida."))]
