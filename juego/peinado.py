"""Peinarse: el pelo revuelto y dónde se arregla. Opción «peinarse» (Opciones, Vida, reputación y consecuencias, junto a
«Tu aspecto»), con la vida del protagonista.

El corte de pelo crece con las semanas y lo arregla la peluquería (vida_protagonista.py). Esto es lo del día a día, igual
para protagonistas hombres y mujeres:

- Al levantarte después de dormir unas horas llevas el pelo revuelto; con «realista», también después de un rato bajo
  la lluvia, de quitarte el casco de la moto o de nadar en el mar. Se nota en «cómo vas», alguien te lo dice por la calle
  y en una entrevista de trabajo resta un poco; nunca te cierra una puerta.
- Peinarte es gratis y un momento: en el baño de casa, al vestirte en casa, y en el hotel y los vestuarios del gimnasio.
- En las peluquerías y barberías, además del corte: «Lavar y peinar», de pago, que aguanta una noche sin despeinarse, y
  «Un repaso a tu corte de siempre», que deja el pelo como recién cortado sin cambiarte el estilo.

Lo que se guarda va con tu aspecto, en j.vida_prot («despeinado» y «peinado_salon»). Los números y las frases, en los
datos (vida_protagonista.json, sección vida_protagonista) y en el editor.
"""
from .i18n import tr
from .formato import euros
from .subsistemas import Subsistema, registrar
from . import vida_protagonista as V
from .vida_protagonista import AJ
from .ciudad_viva import Escena
from .menus import Opcion

MODOS = ("suave", "realista", "no")
MOTIVOS_REALISTA = ("lluvia", "casco", "mar")              # lo que solo despeina con «realista»; dormir despeina con los dos


def _sonido(p, nombre, vol=0.5):
    p.son(nombre, cat="interfaz", vol=vol)


@registrar
class Peinado(Subsistema):
    nombre = "peinado"

    def __init__(self, p):
        super().__init__(p)
        self._lluvia_min = 0.0
        self._pos = None
        self._casco = False

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("pasar_horas", self._al_pasar_horas)

    # ------------------------------------------------------------------ el estado
    def modo(self):
        v = self.p.cfg["peinarse"]
        return v if v in MODOS else "suave"

    def activo(self):
        return self.p.vp_aspecto_activo() and self.modo() != "no"

    def _ahora(self):
        p = self.p
        return int(p.dia) * 1440 + int(p.reloj)

    def despeinado(self):
        return self.activo() and bool(self.p.vp().get("despeinado"))

    def salon_vigente(self):
        return int(self.p.vp().get("peinado_salon") or 0) > self._ahora()

    def despeinar(self, motivo, avisar=True):
        """El pelo se revuelve (dormir, lluvia, casco o mar). Devuelve si ha cambiado algo."""
        if not self.activo() or (motivo in MOTIVOS_REALISTA and self.modo() != "realista"):
            return False
        d = self.p.vp()
        if motivo == "dormir" and self.salon_vigente():
            d["peinado_salon"] = 0                               # el peinado de peluquería aguanta una noche, y solo una
            return False
        if d.get("despeinado"):
            return False
        d["despeinado"] = motivo
        d["peinado_salon"] = 0
        if avisar:
            clave = "frases_despeina_" + motivo
            if clave in AJ._l:
                self.p.decir(AJ.frase(clave))
        return True

    # ------------------------------------------------------------------ peinarse
    def peinarse(self):
        """Gratis y un momento, donde hay un espejo. Devuelve la frase."""
        p = self.p
        d = p.vp()
        estaba = bool(d.get("despeinado"))
        d["despeinado"] = ""
        _sonido(p, AJ.sonido("sonidos_peinarse"))
        if AJ("peinarse_minutos"):
            p.pasar_horas(AJ("peinarse_minutos") / 60.0)
        return AJ.frase("frases_peinarte") if estaba else AJ.frase("frases_peinarte_ya")

    def opcion_peinarse(self, Opcion, refrescar=None):
        """La opción de peinarte (en el baño de casa, al vestirte, en el hotel y en el gimnasio), o []."""
        if not self.p.vp_aspecto_activo():
            return []

        def f():
            self.p.app.decir(self.peinarse(), True)
            if refrescar:
                refrescar()
        return [Opcion(lambda: tr("Peinarte, que llevas el pelo revuelto") if self.despeinado() else tr("Peinarte"), f, callado=True,
                       ayuda=tr("Gratis y en un momento, frente al espejo. Al dormir, y con la opción en realista también con la lluvia, el casco o el mar, el pelo se revuelve "
                                "y se nota. El corte que ha crecido no se arregla peinándose: eso, en una peluquería o una barbería."))]

    def opciones_lugar(self, l):
        """En el hotel y en los vestuarios del gimnasio, donde hay espejo: peinarte."""
        if getattr(l, "tipo", "") not in AJ.lista("tipos_espejo"):
            return []
        return self.opcion_peinarse(Opcion)

    # ------------------------------------------------------------------ en la peluquería
    def lavar_y_peinar(self, est, nombre_sitio):
        """Lavar y peinar en una peluquería o barbería: de pago, como una escena corta. Aguanta una noche."""
        p = self.p
        precio = V.precio_de({"precio": AJ("peinado_precio")}, est)
        if not p.pagar(precio):
            return
        hecho = {"ya": False}

        def fin():
            if hecho["ya"]:
                return
            hecho["ya"] = True
            d = p.vp()
            d["despeinado"] = ""
            d["peinado_salon"] = self._ahora() + int(AJ("peinado_salon_horas") * 60)
            p.pasar_horas(AJ("peinado_horas"))
            p.cambiar_animo(1)
        c = Escena(p, tr("En el lavacabezas de {n}").format(n=nombre_sitio), al_acabar=fin)
        c.al_salir = fin
        c.paso(0.3, tr("el lavacabezas"), lambda: (c.son("salpicadura", vol=0.4), c.decir(tr("Te echan la cabeza atrás en el lavacabezas. Agua tibia y champú."))))
        c.paso(AJ("seg_medio"), tr("el secador"), lambda: (c.son(AJ.sonido("sonidos_secador"), vol=0.5), c.decir(tr("El secador zumba mientras te pasan el cepillo, mechón a mechón."))))
        c.paso(AJ("seg_corto"), tr("el espejo"), lambda: c.decir(AJ.frase("frases_peinado_salon")))
        c.final = lambda: tr("Listo. Pagas {e}. Este peinado aguanta una noche sin revolverse.").format(e=euros(precio))
        p.app.abrir(c)

    def repaso(self, est, nombre_sitio):
        """Un repaso a tu corte de siempre: las puntas y la forma, sin cambiar de estilo. Deja el pelo como recién cortado."""
        p = self.p
        precio = V.precio_de({"precio": AJ("repaso_precio")}, est)
        if not p.pagar(precio):
            return
        hecho = {"ya": False}

        def fin():
            if hecho["ya"]:
                return
            hecho["ya"] = True
            d = p.vp()
            d["pelo_dia"] = p.dia
            d["despeinado"] = ""
            p.pasar_horas(AJ("peinado_horas"))
            p.cambiar_animo(1)
        c = Escena(p, tr("En el sillón de {n}").format(n=nombre_sitio), al_acabar=fin)
        c.al_salir = fin
        c.paso(0.3, tr("te sientas"), lambda: (c.son("puerta_entrar", vol=0.4), c.decir(tr("Te sientas en el sillón y pides lo de siempre, solo un repaso."))))
        c.paso(AJ("seg_medio"), tr("las tijeras"), lambda: (c.son("tijeras_pelo"), c.decir(tr("Unos tijeretazos en las puntas y por detrás de las orejas, sin cambiar nada."))))
        c.paso(AJ("seg_corto"), tr("el peine"), lambda: (c.son(AJ.sonido("sonidos_peinarse"), vol=0.5), c.decir(tr("Te peinan como siempre y te enseñan la nuca con el espejo."))))
        c.final = lambda: tr("Listo: tu corte de siempre, como recién hecho. Pagas {e}.").format(e=euros(precio))
        p.app.abrir(c)

    def opciones_peluqueria(self, Opcion, est, nombre_sitio):
        """Lo que se añade al sillón de una peluquería o barbería que corta el pelo."""
        if not self.p.vp_aspecto_activo():
            return []
        return [Opcion(lambda: tr("Lavar y peinar: {e}").format(e=euros(V.precio_de({"precio": AJ("peinado_precio")}, est))),
                       lambda: self.lavar_y_peinar(est, nombre_sitio),
                       ayuda=tr("Te lavan el pelo, te lo secan y te peinan. Quita el pelo revuelto y aguanta una noche sin revolverse; no cambia tu corte.")),
                Opcion(lambda: tr("Un repaso a tu corte de siempre: {e}").format(e=euros(V.precio_de({"precio": AJ("repaso_precio")}, est))),
                       lambda: self.repaso(est, nombre_sitio),
                       ayuda=tr("Las puntas y la forma, sin cambiar de estilo: el pelo que ha crecido queda como recién cortado. También sirve si nunca te has hecho un corte."))]

    # ------------------------------------------------------------------ lo que lo revuelve
    def _al_pasar_horas(self, horas=0, dormir=False):
        if not dormir or horas < AJ("despeina_dormir_horas"):
            return
        if self.despeinar("dormir", avisar=False) and "pelo_revuelto" not in self.j.recordado:
            self.j.recordado.append("pelo_revuelto")             # la primera vez se explica; luego ya lo sabes
            self.p.decir(AJ.frase("frases_despeina_dormir"))

    def al_subir_con_casco(self):
        """motos.mt_al_subir: te pones el casco; al bajar, el pelo aplastado."""
        self._casco = True

    def al_mojarse(self):
        """necesidades.bano_en_el_mar: al meterte en el mar."""
        self.despeinar("mar")

    def _al_tiempo(self, minutos, dt=0.0):
        p, j = self.p, self.j
        if self._casco and j.veh is None:
            self._casco = False
            self.despeinar("casco")
        if not p.lluvia or j.veh is not None or self.modo() != "realista" or not p.vp_aspecto_activo():
            self._lluvia_min = 0.0
            self._pos = None
            return
        pos = p.pos()
        if self._pos is not None and abs(pos[0] - self._pos[0]) + abs(pos[1] - self._pos[1]) > 1.0:
            self._lluvia_min += minutos                          # andando bajo la lluvia, no metido en un sitio
        self._pos = pos
        if self._lluvia_min >= AJ("despeina_lluvia_min"):
            self._lluvia_min = 0.0
            self.despeinar("lluvia")


def opciones(lista_p, Depende):
    return [lista_p("peinarse", tr("El pelo revuelto: peinarte"),
                    {"suave": tr("suave"), "realista": tr("realista"), "no": tr("no")},
                    tr("Con suave, que es lo de serie, al levantarte después de dormir llevas el pelo revuelto; con realista, también después de un rato andando "
                       "bajo la lluvia, al quitarte el casco de la moto o al nadar en el mar. Se nota en cómo vas, alguien te lo dice por la calle y en una entrevista "
                       "resta un poco. Peinarte es gratis y un momento: en el baño de casa, al vestirte en casa, en el hotel y en los vestuarios del gimnasio. En las "
                       "peluquerías y barberías, Lavar y peinar aguanta una noche, y Un repaso a tu corte de siempre deja como recién cortado el pelo que ha crecido. "
                       "Igual para protagonistas hombres y mujeres. Con no, el pelo no se revuelve. En un servidor en línea se hace igual, con tu aspecto."),
                    depende="aspecto_personal")]
