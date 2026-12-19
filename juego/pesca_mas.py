"""La pesca de verdad: mareas, vedas, la subasta de la lonja, el vivero y los turistas.

- Las mareas: con la marea subiendo pican más los peces buenos; con la bajamar, menos. Se dice al lanzar.
- Las vedas: algunos peces no se pueden pescar en ciertas estaciones (los datos dicen cuáles). Si sacas uno y lo vendes,
  a veces hay un inspector en la lonja: multa y se lo quedan.
- La subasta de la lonja: además de vender de una vez, puedes subastar tu pesca. Cada día el precio es otro, y las pujas
  se oyen una a una: aceptas la que te convenga o esperas a la siguiente, que puede subir o no llegar.
- El vivero: compras unas jaulas en la bahía, en la lonja, y tu estanque de engorde (acuicultura.py) admite lotes varias
  veces mayores. Los peces hay que sembrarlos, darles pienso y cosecharlos igual: el vivero no da dinero solo.
- Los turistas: con tu barco amarrado, en el embarcadero puedes sacar a turistas a ver la costa unas horas y cobrar.

Los números, las vedas y las frases están en los datos (evolucion.json, ajuste_pesca_mas) y en el editor. Opción «La
pesca de verdad» (Opciones, Vida, reputación y consecuencias). Solo sin conexión. Subsistema p.sis.pesca_mas.
"""
import random
import re

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import ocio, cruces

AJ = Ajustes("pesca_mas", {
    "marea_buenos": 1.3, "bajamar_buenos": 0.8, "valor_bueno": 30,
    "inspector_pct": 30, "veda_multa": 300,
    "precio_min": 0.7, "precio_max": 1.5, "pujas": 4, "puja_sube": 0.08, "puja_cae_pct": 25,
    "vivero_precio": 15000, "vivero_lotes": 4,
    "turistas_horas": 3, "turistas_paga": 250, "turistas_fama": 0.5,
}, {
    "vedas": ["un atún rojo|primavera", "una langosta|verano", "un pulpo|invierno", "una anguila|otoño"],
    "frases_marea_alta": [tr("La marea sube: es buen momento.")],
    "frases_bajamar": [tr("Bajamar: pican pocos.")],
    "frases_veda": [tr("Ojo: {pez} está en veda esta estación.")],
    "frases_inspector": [tr("Un inspector de pesca revisa tus cajas: llevas {pez}, en veda. Multa de {euros} y te lo quitan.")],
    "frases_puja": [tr("Pujan {euros}.")],
    "frases_puja_cae": [tr("Nadie sube. La subasta se queda en lo último.")],
    "frases_vendido": [tr("¡Adjudicado! {euros} por tu pesca.")],
    "frases_vivero": [tr("Las jaulas del vivero son tuyas. Desde el próximo lote, en tu estanque de engorde caben {n} alevines en lugar de {m}, con su pienso y sus riesgos.")],
    "frases_turistas": [tr("Sacas a un grupo de turistas a ver la costa. Fotos, risas y algún mareo. Te pagan {euros}.")],
}, cero=("inspector_pct", "puja_cae_pct", "turistas_fama"))
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def vedas():
    out = {}
    for t in AJ.lista("vedas"):
        if "|" in t:
            pez, est = re.split(r"\|(?![^\[]*\])", t, maxsplit=1)
            out[pez.strip()] = [x.strip() for x in est.split(",") if x.strip()]
    return out


@registrar
class PescaMas(Subsistema):
    nombre = "pesca_mas"

    def activo(self):
        p = self.p
        return _cfg(p, "pesca_real") is not False and contenido.permite(p, "pesca_mas")

    def st(self):
        return self.j.pesca_mas

    def marea_sube(self):
        return (self.p.reloj / 60.0) % 12.4 < 6.2

    def en_veda(self, nombre):
        return ocio.estacion(self.p)[0] in vedas().get(nombre, [])

    # ------------------------------------------------------------------ al pescar (extras.tirar_pesca)
    def pesos(self, peces, w):
        if not self.activo():
            return w
        f = AJ("marea_buenos") if self.marea_sube() else AJ("bajamar_buenos")
        return [x * (f if pz.get("valor", 0) >= AJ("valor_bueno") else 1.0) for pz, x in zip(peces, w)]

    def al_lanzar(self):
        if self.activo():
            self.p.decir(AJ.frase("frases_marea_alta" if self.marea_sube() else "frases_bajamar"))

    def al_pescar(self, captura):
        if not self.activo():
            return
        if self.en_veda(captura.get("nombre", "")):
            captura["veda"] = True
            self.p.decir(AJ.frase("frases_veda", pez=captura["nombre"]))

    # ------------------------------------------------------------------ en la lonja
    def revisar_veda(self, azar=_AZAR):
        """pescaderia.vender, antes de cobrar: a veces mira un inspector."""
        p, j = self.p, self.j
        malos = [x for x in j.pescado if x.get("veda")]
        if not malos or not self.activo() or azar.random() * 100 >= AJ("inspector_pct"):
            return ""
        j.pescado = [x for x in j.pescado if not x.get("veda")]
        p.j.dinero = max(0, p.j.dinero - AJ.entero("veda_multa"))
        return AJ.frase("frases_inspector", rng=azar, pez=malos[0]["nombre"], euros=euros(AJ.entero("veda_multa")))

    def precio_hoy(self):
        r = random.Random("lonja:{d}".format(d=self.p.dia))
        return round(r.uniform(AJ("precio_min"), AJ("precio_max")) * contenido.agregado(self.p, "pesca"), 2)      # con la pesca en común, lo que venden todos

    def subastar(self, azar=_AZAR):
        p, j = self.p, self.j
        if not j.pescado:
            p.app.decir(tr("No traes pescado."), True)
            return
        aviso = self.revisar_veda(azar)
        if aviso:
            p.app.decir(aviso, True)
            if not j.pescado:
                return
        base = sum(x["valor"] for x in j.pescado) * self.precio_hoy()
        estado = {"puja": int(base * 0.8), "n": 0}

        def vender():
            p.app.cerrar(m)
            n = estado["puja"]
            j.pescado = []
            contenido.ingreso(p, "pesca", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.dar_dinero(n)
            p.son("dinero", cat="interfaz")
            p.app.decir(AJ.frase("frases_vendido", euros=euros(n)), True)

        def esperar():
            estado["n"] += 1
            if estado["n"] >= AJ.entero("pujas") or azar.random() * 100 < AJ("puja_cae_pct"):
                p.app.decir(AJ.frase("frases_puja_cae"), True)
                vender()
                return
            estado["puja"] = int(estado["puja"] * (1 + AJ("puja_sube") * azar.uniform(0.5, 1.5)))
            p.son("martillo", vol=0.5)
            p.app.decir(AJ.frase("frases_puja", euros=euros(estado["puja"])), True)
            m.refrescar(False)

        def ops():
            return [Opcion(lambda: tr("Aceptar la puja: {euros}").format(euros=euros(estado["puja"])), vender, ayuda=tr("Vendes ahora por lo que han pujado.")),
                    Opcion(tr("Esperar otra puja"), esperar, ayuda=tr("Puede subir, o que nadie suba y se quede como está.")),
                    ]
        m = Menu(p.app, tr("La subasta de la lonja. Hoy se paga a {f} veces").format(f=str(self.precio_hoy()).replace(".", ",")), ops)
        p.app.abrir(m)
        p.app.decir(AJ.frase("frases_puja", euros=euros(estado["puja"])))

    def comprar_vivero(self):
        p, st = self.p, self.st()
        if st.vivero:
            return tr("Ya tienes un vivero.")
        if not p.pagar(AJ.entero("vivero_precio")):
            return ""
        st.vivero = True                                         # pagar ya suena a caja
        return AJ.frase("frases_vivero", n=self.p.sis.acuicultura.lote_base() * self.lotes_vivero(), m=self.p.sis.acuicultura.lote_base())

    def lotes_vivero(self):
        """Los lotes de alevines que caben de una vez en tu estanque de engorde: uno, o los del vivero si lo tienes."""
        return max(1, AJ.entero("vivero_lotes")) if self.st().vivero else 1

    def opciones_lonja(self, refrescar):
        p, st = self.p, self.st()
        out = []
        if self.activo():
            out.append(Opcion(lambda: tr("Subastar tu pesca. Hoy la lonja paga a {f} veces").format(f=str(self.precio_hoy()).replace(".", ",")), self.subastar,
                              ayuda=tr("Las pujas se oyen una a una: aceptas la que te convenga o esperas a la siguiente.")))
            base = p.sis.acuicultura.lote_base()
            if not p.sis.acuicultura.si():                           # sin estanque de engorde, las jaulas no sirven de nada
                base = 0
            if base and not st.vivero:
                out.append(Opcion(tr("Comprar un vivero de jaulas en la bahía: {euros}").format(euros=euros(AJ.entero("vivero_precio"))),
                                  lambda: (p.app.decir(self.comprar_vivero() or "", True), refrescar()),
                                  ayuda=tr("Agranda tu estanque de engorde: cada lote, {n} alevines en lugar de {m}. Los alevines y el pienso cuestan en proporción, y "
                                           "hay que cuidarlos y cosecharlos igual.").format(n=base * max(1, AJ.entero("vivero_lotes")), m=base)))
            elif base:
                out.append(Opcion(tr("Tu vivero: lotes de {n} alevines en tu estanque de engorde").format(n=base * self.lotes_vivero()),
                                  ayuda=tr("Las jaulas de la bahía. Los peces se siembran, se cuidan y se cosechan en Tu estanque de engorde.")))
        out += p.sis.acuicultura.opciones_lonja(refrescar)          # tu estanque de engorde (acuicultura.py)
        out += p.sis.litoral.opciones_lonja(refrescar)              # el marisqueo, las algas y la salina (litoral.py)
        return out

    # ------------------------------------------------------------------ los turistas, desde el embarcadero
    def opciones_embarcadero(self, l, cerrar):
        p = self.p
        if not self.activo() or not any(b.get("en") == l.id for b in (p.j.barcos or [])) or (cruces.activo(p) and p.sis.mundo_vida.fase() == "golpe"):      # la catástrofe y el mar
            return []

        def salir():
            cerrar()
            if hasattr(p, "pasar_horas"):
                p.pasar_horas(AJ("turistas_horas"))
            n = AJ.entero("turistas_paga")
            contenido.ingreso(p, "pesca", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.dar_dinero(n)
            if hasattr(p, "cambiar_ciudadania"):
                p.cambiar_ciudadania(AJ("turistas_fama"))
            p.son("olas_casco", vol=0.6)
            p.app.decir(AJ.frase("frases_turistas", euros=euros(n)), True)
        return [Opcion(tr("Salir con turistas en tu barco: unas {h} horas, {euros}").format(h=AJ.entero("turistas_horas"), euros=euros(AJ.entero("turistas_paga"))), salir,
                       ayuda=tr("Un paseo por la costa con un grupo que paga bien."))]


def opciones(si_no):
    return [si_no("pesca_real", tr("La pesca de verdad"),
                  tr("Con sí, que es lo de serie, la marea cambia lo que pica, hay peces en veda según la estación (si los vendes, a veces hay multa), en la lonja puedes "
                     "subastar tu pesca puja a puja, comprar un vivero que agranda tu estanque de engorde y sacar a turistas en tu barco. Con no, se pesca y se vende como siempre."))]
