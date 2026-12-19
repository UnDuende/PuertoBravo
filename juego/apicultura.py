"""Las colmenas de tu granja: miel, cera y la polinización del huerto, los frutales y la parcela.

- En el menú de tu granja se montan colmenas, cada una con su enjambre, hasta las que caben. Las abejas hacen miel cada día
  que hay flor: mucha en primavera, algo menos en verano, poca en otoño y nada en invierno (lo dicen los datos). La miel se
  queda en la colmena hasta que la catas; si la colmena se llena, dejan de hacer más.
- Al catar sacas la miel y la cera de los opérculos. Se venden a granel a la cooperativa, o se elaboran en el obrador
  (agroindustria.py): tarros de miel, velas de cera y jabón de miel. Catar lleva horas y alguna picadura (riesgos_campo.py).
- La varroa: un ácaro que debilita las colmenas; dan menos miel y, si no se tratan, alguna se pierde. Y alguna noche roban
  una colmena. Con la opción en tranquila, ni lo uno ni lo otro.
- La polinización: las colmenas sanas que había en la última floración suben los kilos de lo que se cosecha en el huerto,
  en los frutales y en la parcela, según lo que cada cultivo necesita de las abejas (el campo «polinizacion» de cada cultivo,
  hortaliza y frutal de los datos: el almendro y el melón mucho; el trigo y el olivo, nada).

Los números y las frases, en evolucion.json (sección «apicultura»), con su formulario en el editor. Opción «Las colmenas»
(El campo, la caza y la pesca): normal, tranquila o no. En un servidor, con la vida diaria. Subsistema p.sis.apicultura; el
estado en j.apicultura (estado_ganaderia.py); su entrada, en el menú de tu granja (menus_granja.py).
"""
import random

from . import contenido
from . import ganaderia as G
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("apicultura", {
    "precio_colmena": 150, "colmenas_max": 20,
    # lo que hace cada colmena sana en un día de flor, y cuánta flor hay en cada estación (por ciento)
    "miel_dia": 0.4, "cera_dia": 0.02, "flor_primavera": 100, "flor_verano": 70, "flor_otono": 20, "flor_invierno": 0,
    "colmena_llena": 15, "catar_min": 1, "catar_horas": 0.25,
    # lo que paga la cooperativa a granel, por kilo
    "miel_precio": 6, "cera_precio": 8, "precio_var": 8,
    # la varroa y los robos
    "varroa_pct": 1.5, "varroa_prod": 50, "varroa_muerte_pct": 3, "tratar_precio": 8, "tratar_horas": 0.2, "robo_pct": 0.5,
    # la polinización: lo que sube la cosecha por cada colmena sana, hasta el tope, en un cultivo que necesita mucho a las abejas
    "bono_colmena": 5, "bono_max": 25,
}, {
    "frases_montar": [tr("Montas una colmena con su enjambre junto a los frutales de la granja: ya tienes {n}. Te ha costado {euros}.")],
    "frases_catar": [tr("Te pones la careta, ahúmas las piqueras y sacas los cuadros: {miel} de miel y {cera} de cera de {colmenas}.")],
    "frases_llenas": [tr("Tus colmenas están llenas de miel: cátalas o las abejas dejarán de hacer más.")],
    "frases_varroa": [tr("Ves abejas con las alas torcidas en las piqueras: tus colmenas tienen varroa. Darán menos miel hasta que las trates, y alguna puede perderse.")],
    "frases_muere": [tr("La varroa ha acabado con una de tus colmenas. Te quedan {n}.")],
    "frases_robada": [tr("Esta noche alguien ha cargado una de tus colmenas en una furgoneta. Te quedan {n}.")],
    "frases_tratada": [tr("Tratas tus colmenas contra la varroa: {euros} y {horas} horas de trabajo. Vuelven a estar sanas.")],
    "frases_venta": [tr("La cooperativa te compra a granel {lista} por {euros}.")],
    "sonidos_colmena": ["abejas_colmena"], "sonidos_catar": ["ahumador_colmena"], "sonidos_tratar": ["cultivo_fumigar"],
}, cero=("flor_primavera", "flor_verano", "flor_otono", "flor_invierno", "cera_dia", "precio_var", "varroa_pct", "varroa_prod",
         "varroa_muerte_pct", "robo_pct", "bono_colmena", "tratar_precio", "catar_min"))

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
FLOR = {"primavera": "flor_primavera", "verano": "flor_verano", "otoño": "flor_otono", "invierno": "flor_invierno"}


@registrar
class Apicultura(Subsistema):
    nombre = "apicultura"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def modo(self):
        m = self.p.cfg["apicultura"]
        return m if m in ("normal", "tranquila", "no") else "normal"

    def si(self):
        return (self.modo() != "no" and bool(self.p.cfg["granja"]) and bool(self.j.mundo_vida.granja)
                and contenido.permite(self.p, "apicultura"))

    def st(self):
        return self.j.apicultura

    def colmenas(self):
        return max(0, int(self.st().colmenas or 0))

    def tus_colmenas(self):
        """«tu colmena» o «tus 3 colmenas»."""
        return tr("tu colmena") if self.colmenas() == 1 else tr("tus {n} colmenas").format(n=self.colmenas())

    def _stat(self, k, n=1):
        st = self.st()
        st.stats = dict(st.stats or {})
        st.stats[k] = round(float(st.stats.get(k, 0) or 0) + n, 2)

    def _aviso(self, t, sonido=""):
        if sonido:
            self.p.son(sonido, cat="interfaz", vol=0.5)
        self.p.sis.movil.notificar(t)
        self.p.decir(t)

    # ------------------------------------------------------------------ la flor y la polinización
    def flor(self):
        """La flor que hay hoy, de 0 a 100, según la estación."""
        clave = FLOR.get(G.estacion_clave(self.p))
        return max(0.0, min(100.0, AJ(clave))) if clave else 0.0

    def sanas(self):
        """Las colmenas que polinizan: las enfermas de varroa cuentan la mitad."""
        n = self.colmenas()
        return n * 0.5 if self.st().enfermas else float(n)

    def bono(self):
        """Lo que suben por ciento las cosechas de un cultivo que depende del todo de las abejas: el de las colmenas que había en
        la última floración, hasta el tope."""
        if not self.si():
            return 0.0
        return max(0.0, min(AJ("bono_max"), float(self.st().poliniza or 0) * AJ("bono_colmena")))

    def factor_polinizacion(self, cultivo):
        """Por cuánto se multiplican los kilos de una cosecha (de la parcela, el huerto o un frutal) gracias a tus abejas. Cada
        cultivo dice en los datos cuánto le importan, de 0 (el trigo, el olivo) a 100 (el almendro, el melón)."""
        try:
            pct = max(0.0, min(100.0, float((cultivo or {}).get("polinizacion", 0) or 0)))
        except (TypeError, ValueError, AttributeError):
            pct = 0.0
        return 1.0 + self.bono() / 100.0 * pct / 100.0

    # ------------------------------------------------------------------ las colmenas
    def montar(self):
        st = self.st()
        if self.colmenas() >= AJ.entero("colmenas_max"):
            return tr("En la granja no caben más colmenas: ya tienes {n}.").format(n=self.colmenas())
        precio = AJ.entero("precio_colmena")
        if not self.p.pagar(precio):
            return ""
        st.colmenas = self.colmenas() + 1
        self._stat("montadas")
        self.p.son(AJ.sonido("sonidos_colmena"), cat="interfaz", vol=0.6)
        return AJ.frase("frases_montar", n=st.colmenas, euros=euros(precio))

    def tope(self):
        """Los kilos de miel que caben en tus colmenas antes de catarlas."""
        return self.colmenas() * AJ("colmena_llena")

    def se_puede_catar(self):
        return self.colmenas() > 0 and float(self.st().en_colmena or 0) >= max(0.1, self.colmenas() * AJ("catar_min"))

    def horas_catar(self):
        return max(1, int(round(self.colmenas() * AJ("catar_horas"))))

    def catar(self):
        """Saca la miel y la cera de las colmenas al almacén."""
        st = self.st()
        if not self.colmenas():
            return tr("No tienes colmenas. Se montan en este menú.")
        if not self.se_puede_catar():
            return tr("Todavía no hay miel que catar: las abejas la hacen los días de flor, en primavera y en verano sobre todo.")
        miel = round(float(st.en_colmena or 0), 2)
        cera = round(float(st.cera_colmena or 0), 2)
        st.miel = round(float(st.miel or 0) + miel, 2)
        st.cera = round(float(st.cera or 0) + cera, 2)
        st.en_colmena, st.cera_colmena = 0.0, 0.0
        self.p.pasar_horas(self.horas_catar())
        self.p.son(AJ.sonido("sonidos_catar"), cat="interfaz", vol=0.6)
        self._stat("miel", miel)
        t = AJ.frase("frases_catar", miel=G.kilos(miel), cera=G.kilos(cera), colmenas=self.tus_colmenas())
        riesgo = self.p.sis.riesgos_campo.al_trabajar("colmenas")
        return (t + " " + riesgo).strip()

    def coste_tratar(self):
        return AJ.entero("tratar_precio") * self.colmenas()

    def tratar(self):
        st = self.st()
        if not st.enfermas:
            return tr("Tus colmenas están sanas: no hay varroa que tratar.")
        if not self.p.pagar(self.coste_tratar()):
            return ""
        horas = max(1, int(round(self.colmenas() * AJ("tratar_horas"))))
        st.enfermas = False
        self.p.pasar_horas(horas)
        self.p.son(AJ.sonido("sonidos_tratar"), cat="interfaz", vol=0.6)
        self._stat("tratamientos")
        return AJ.frase("frases_tratada", euros=euros(self.coste_tratar()), horas=horas)

    # ------------------------------------------------------------------ el almacén (también para el obrador)
    def existencias(self, producto):
        """Kilos de miel o de cera catadas que tienes («miel», «cera»)."""
        if producto not in ("miel", "cera") or not self.si():
            return 0.0
        return float(getattr(self.st(), producto) or 0)

    def quitar(self, producto, cantidad):
        if producto not in ("miel", "cera"):
            return 0.0
        st = self.st()
        sale = min(max(0.0, float(cantidad)), float(getattr(st, producto) or 0))
        setattr(st, producto, round(float(getattr(st, producto) or 0) - sale, 2))
        return sale

    def _precio(self, base, clave):
        var = AJ("precio_var") / 100.0
        r = random.Random(int(self.p.dia) * 7907 + sum(ord(c) for c in clave))
        return float(base) * (1.0 + r.uniform(-var, var))

    def valor(self):
        st = self.st()
        return float(st.miel or 0) * self._precio(AJ("miel_precio"), "miel") + float(st.cera or 0) * self._precio(AJ("cera_precio"), "cera")

    def vender(self):
        st = self.st()
        partes = [G.kilos(getattr(st, k), nombre) for k, nombre in (("miel", tr("miel")), ("cera", tr("cera"))) if float(getattr(st, k) or 0) > 0]
        total = int(round(self.valor()))
        if not partes or total <= 0:
            return tr("No tienes miel ni cera que vender.")
        st.miel, st.cera = 0.0, 0.0
        total = self.p.sis.registro_productos.al_vender("colmenas", ", ".join(partes), total)      # al cuaderno de campo
        contenido.ingreso(self.p, "vida", total)
        self.p.dar_dinero(total)
        self._stat("euros", total)
        self.p.son("dinero", cat="interfaz")
        return AJ.frase("frases_venta", lista=", ".join(partes), euros=euros(total))

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        st = self.st()
        if not self.si() or not self.colmenas():
            return
        flor = self.flor()
        if flor > 0:
            st.poliniza = self.sanas()                       # las que polinizan lo que florece ahora
            factor = flor / 100.0 * ((1.0 - AJ("varroa_prod") / 100.0) if st.enfermas else 1.0)
            antes = float(st.en_colmena or 0)
            st.en_colmena = round(min(self.tope(), antes + self.colmenas() * AJ("miel_dia") * factor), 2)
            st.cera_colmena = round(float(st.cera_colmena or 0) + (st.en_colmena - antes) / max(0.01, AJ("miel_dia")) * AJ("cera_dia"), 3)
            if antes < self.tope() <= st.en_colmena + 1e-6:
                self._aviso(AJ.frase("frases_llenas"))
        if self.modo() == "tranquila":
            return
        if not st.enfermas and azar.random() * 100 < AJ("varroa_pct"):
            st.enfermas = True
            self._stat("varroa")
            self._aviso(AJ.frase("frases_varroa"), AJ.sonido("sonidos_colmena"))
        elif st.enfermas and azar.random() * 100 < AJ("varroa_muerte_pct"):
            st.colmenas = self.colmenas() - 1
            self._stat("perdidas")
            self._aviso(AJ.frase("frases_muere", n=st.colmenas))
        if self.colmenas() and azar.random() * 100 < AJ("robo_pct"):
            st.colmenas = self.colmenas() - 1
            self._stat("robadas")
            self._aviso(AJ.frase("frases_robada", n=st.colmenas))
        if not self.colmenas():
            st.enfermas, st.en_colmena, st.cera_colmena = False, 0.0, 0.0

    # ------------------------------------------------------------------ lo que se dice y los menús
    def estado_txt(self):
        st = self.st()
        if not self.colmenas():
            partes = [tr("No tienes colmenas")]
        else:
            partes = [(tr("Tienes una colmena, con {miel} de miel por catar") if self.colmenas() == 1
                       else tr("Tienes {n} colmenas, con {miel} de miel por catar")).format(n=self.colmenas(), miel=G.kilos(st.en_colmena or 0))]
            if st.enfermas:
                partes.append(tr("con varroa"))
            partes.append(tr("hoy hay flor al {pct} por ciento").format(pct=int(self.flor())))
        if float(st.miel or 0) > 0 or float(st.cera or 0) > 0:
            partes.append(tr("En el almacén: {miel} de miel y {cera} de cera").format(miel=G.kilos(st.miel or 0), cera=G.kilos(st.cera or 0)))
        if self.bono() > 0:
            partes.append(tr("Tus abejas suben hasta un {pct} por ciento la cosecha de lo que necesita polinizar").format(pct=int(self.bono())))
        return ". ".join(partes) + "."

    def opciones_campo(self, Opcion_):
        if not self.si() or not self.colmenas():
            return []
        return [Opcion_(tr("Tus colmenas"), lambda: self.p.app.decir(self.estado_txt(), True),
                        ayuda=tr("Cómo están tus colmenas, la miel por catar y lo que suben tus cosechas. Lo que se hace con ellas, en tu granja."))]

    def opciones_granja(self, Opcion_, refrescar=None):
        if not self.si():
            return []
        return [Opcion_(lambda: tr("Las colmenas: {n}").format(n=self.colmenas()) if self.colmenas() else tr("Las colmenas: todavía ninguna"), self.menu,
                        ayuda=tr("Montar colmenas, catar la miel y la cera, tratar la varroa y venderlo a granel. Las colmenas sanas polinizan el huerto, los frutales y la parcela."))]

    def menu(self):
        app = self.p.app

        def decir(fn):
            def f():
                t = fn()
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def ops():
            st = self.st()
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo están tus colmenas. Intro lo vuelve a leer."))]
            if self.colmenas() < AJ.entero("colmenas_max"):
                lista.append(Opcion(tr("Montar una colmena: {euros}").format(euros=euros(AJ.entero("precio_colmena"))), decir(self.montar),
                                    ayuda=tr("Una colmena con su enjambre. Caben {n} en la granja.").format(n=AJ.entero("colmenas_max"))))
            if self.se_puede_catar():
                lista.append(Opcion(lambda: tr("Catar las colmenas: {miel} de miel, unas {horas} horas").format(miel=G.kilos(st.en_colmena or 0), horas=self.horas_catar()),
                                    decir(self.catar), ayuda=tr("Sacas la miel y la cera al almacén. Sin equipo de protección, alguna abeja te picará.")))
            if st.enfermas:
                lista.append(Opcion(lambda: tr("Tratar la varroa: {euros}").format(euros=euros(self.coste_tratar())), decir(self.tratar),
                                    ayuda=tr("Mientras tienen varroa dan menos miel y alguna colmena puede perderse.")))
            if self.valor() >= 1:
                lista.append(Opcion(lambda: tr("Vender a la cooperativa la miel y la cera a granel: {euros}").format(euros=euros(int(round(self.valor())))),
                                    decir(self.vender), ayuda=tr("Al precio del día. En el obrador, envasada en tarros o hecha velas y jabón, vale más.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a tu granja. También sirve Escape.")))
            return lista
        m = Menu(app, tr("Tus colmenas"), ops)
        app.abrir(m)
        return m


def opciones(lista_p):
    return [lista_p("apicultura", tr("Las colmenas"), {"normal": tr("normal"), "tranquila": tr("tranquila"), "no": tr("no")},
                    tr("Con normal, que es lo de serie, en Tu granja puedes montar colmenas: las abejas hacen miel los días de flor, mucha en primavera, menos en verano "
                       "y nada en invierno; la catas y la vendes a granel con la cera, o la elaboras en el obrador en tarros, velas y jabón. Las colmenas sanas polinizan el "
                       "huerto, los frutales y la parcela y suben su cosecha, más la de lo que depende de las abejas, como los almendros, los cerezos o los melones. Puede "
                       "entrarles la varroa, que hay que tratar, y alguna noche te roban una. Con tranquila, ni varroa ni robos. Con no, no hay colmenas. En un servidor en "
                       "línea, con la vida diaria encendida."),
                    depende="granja")]
