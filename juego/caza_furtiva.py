"""La caza furtiva y su mercado negro. Opción «caza_furtiva» (Opciones, El campo, la caza y la pesca): todo, piezas o no.

Cazar furtivo ya existe: cazar sin licencia, en veda o una especie protegida es una multa si te ve el guarda del coto
(ocio.py). Lo de aquí es lo que pasa cuando no te ve:

- Las piezas sin precinto: lo que cazas fuera de la ley sin que te vea nadie no se puede vender a quien trabaja en regla
  (el coto, la taberna). Va a lo que llevas marcado como sin precinto, y su trofeo no lo monta el taxidermista.
- El mercado negro (con «piezas» o «todo»): en las casas de empeños y en el contrabando te compran las piezas sin
  precinto y sus trofeos, por bastante menos de lo que valen. A veces el comprador es un agente de paisano: te quitan lo
  que llevas, la multa (se dice lo que de verdad te cobran) y queda en tus antecedentes.
- La carne sin inspeccionar (solo con «todo»): por la puerta de atrás de la taberna te compran la carne sin precinto, a
  poco el kilo. Sin el control del veterinario puede venir enferma, sobre todo la del jabalí: si alguien enferma, te
  denuncian, viene la policía, multa y antecedentes. Comértela tú también es jugársela: una intoxicación de verdad, si
  las enfermedades están encendidas (salud.py).
- Las medicinas veterinarias sin receta (solo con «todo»): en el contrabando se mueve un lote de antibióticos y
  antiparasitarios para el ganado; se gana algo, pero el veterinario oficial los rastrea: si te pillan, pierdes el lote,
  multa y antecedentes. Un lote cada pocos días.

Lo ganado y lo perdido se lleva en j.caza_furtiva, y el beneficio es lo cobrado menos lo pagado (lotes y multas). Los
números y las frases, en ocio.json («caza_furtiva») y en el editor. En un servidor en línea va con los delitos por tu
cuenta, y el dinero se justifica como de los bajos fondos. Subsistema p.sis.caza_furtiva.
"""
import random

from . import contenido
from . import ocio
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

AZAR = random.Random()

AJ = Ajustes("caza_furtiva", {
    "negro_pct": 55, "negro_trofeo_pct": 50, "negro_riesgo": 10, "negro_multa": 900,
    "carne_kg_precio": 3, "carne_riesgo": 6, "carne_multa": 1500, "carne_puntos": 4,
    "comer_hambre": 35, "comer_intox_pct": 25,
    "medicinas_coste": 90, "medicinas_min": 200, "medicinas_max": 320, "medicinas_riesgo": 30, "medicinas_multa": 600, "medicinas_dias": 3, "medicinas_horas": 2,
}, {
    "tipos_mercado_negro": ["empenos", "contrabando"],
    "tipos_carne": ["taberna"],
    "tipos_medicinas": ["contrabando"],
    "frases_venta": [tr("El comprador mira la mercancía sin hacer preguntas, cuenta los billetes y te paga {euros}."),
                     tr("Lo envuelven en un saco en la trastienda y te dan {euros}, sin factura ni preguntas.")],
    "frases_pillado_venta": [tr("Al ir a cobrar, el comprador enseña una placa: era un agente de paisano. Te requisan todo lo que llevabas sin precinto.")],
    "frases_carne": [tr("El cocinero pesa la carne en la puerta de atrás y te paga {euros} por {kg} kilos, sin preguntar de dónde sale.")],
    "frases_carne_brote": [tr("Días después, varios clientes de la taberna enferman por la carne. El cocinero da tu nombre: te denuncian por vender carne sin inspeccionar.")],
    "frases_comer": [tr("Asas un trozo de carne en las brasas de la caseta. Sabe a monte.")],
    "frases_medicinas": [tr("Colocas el lote de medicinas para el ganado a unos ganaderos de la comarca, sin receta y sin preguntas: ganas {euros} limpios.")],
    "frases_pillado_medicinas": [tr("El veterinario oficial rastrea el lote hasta ti: lo pierdes todo.")],
}, cero=("negro_riesgo", "carne_riesgo", "carne_puntos", "comer_intox_pct", "medicinas_riesgo"))


@registrar
class CazaFurtiva(Subsistema):
    nombre = "caza_furtiva"

    def modo(self):
        v = self.p.cfg["caza_furtiva"]
        return v if v in ("todo", "piezas", "no") else "todo"

    def si(self):
        return self.modo() != "no" and contenido.permite(self.p, "caza_furtiva")

    def todo(self):
        return self.si() and self.modo() == "todo"

    def st(self):
        return self.j.caza_furtiva

    def beneficio(self):
        st = self.st()
        return int(st.ingresos) - int(st.gastos)

    # ------------------------------------------------------------------ lo que cuesta que te pillen
    def _cobrar(self, n):
        st = self.st()
        st.ingresos += n
        st.ventas += 1
        contenido.ingreso(self.p, "bajos_fondos", n)            # en un servidor, el dinero de los bajos fondos se justifica
        self.p.dar_dinero(n)
        self.p.son("dinero", cat="interfaz", vol=0.6)

    def _pillado(self, importe, gravedad, delito):
        """Multa (lo que de verdad se cobra), antecedentes y la cuenta del mercado negro. Devuelve la frase de la multa."""
        p, st = self.p, self.st()
        pagado = ocio.cobrar_multa(p, importe)
        st.gastos += pagado
        st.pillado += 1
        p.hon_antecedente(gravedad, delito)
        return ocio.multa_txt(p, importe, pagado)

    # ------------------------------------------------------------------ el mercado negro: piezas y trofeos
    def trofeos(self):
        return [t for t in self.j.caza_mayor.trofeos if t.get("furtivo")]

    def valor_negro(self):
        p = self.p
        piezas = sum(ocio.valor_pieza(p, x) for x in ocio.furtivas(p)) * AJ("negro_pct") / 100.0
        trofeos = sum(p.sis.caza_mayor.valor(t) for t in self.trofeos()) * AJ("negro_trofeo_pct") / 100.0
        return int(round(piezas + trofeos))

    def vender_negro(self, azar=None):
        azar = azar or AZAR
        p = self.p
        if not ocio.furtivas(p) and not self.trofeos():
            return tr("No llevas nada sin precinto que vender.")
        total = self.valor_negro()
        o = ocio.estado(p)
        o["capturas"] = ocio.legales(p)
        p.j.caza_mayor.trofeos = [t for t in p.j.caza_mayor.trofeos if not t.get("furtivo")]
        if azar.random() * 100 < AJ("negro_riesgo"):
            return AJ.frase("frases_pillado_venta", rng=azar) + " " + self._pillado(AJ.entero("negro_multa"), 1, tr("venta de caza furtiva"))
        self._cobrar(total)
        return AJ.frase("frases_venta", rng=azar, euros=euros(total))

    # ------------------------------------------------------------------ la carne sin inspeccionar
    def kg_furtivos(self):
        return sum(ocio.kg_pieza(self.p, x) for x in ocio.furtivas(self.p))

    def vender_carne(self, azar=None):
        azar = azar or AZAR
        p = self.p
        piezas = [x for x in ocio.furtivas(p) if ocio.kg_pieza(p, x) > 0]
        if not piezas:
            return tr("No llevas carne sin precinto.")
        kg = sum(ocio.kg_pieza(p, x) for x in piezas)
        total = int(round(kg * AJ("carne_kg_precio")))
        riesgo = AJ("carne_riesgo") + max(float(ocio.presa_de(p, x.get("presa")).get("riesgo_sanitario", 0) or 0) for x in piezas)
        for x in piezas:
            x["carne"], x["kg"] = 0, 0.0
        o = ocio.estado(p)
        o["capturas"] = [x for x in o["capturas"] if not x.get("furtiva") or int(x.get("piel", 0) or 0) > 0]
        self._cobrar(total)
        t = AJ.frase("frases_carne", rng=azar, euros=euros(total), kg=int(round(kg)))
        if azar.random() * 100 < riesgo:
            p.delito(AJ("carne_puntos"), tr("venta de carne sin inspeccionar"), denuncia=True)
            t += " " + AJ.frase("frases_carne_brote", rng=azar) + " " + self._pillado(AJ.entero("carne_multa"), 2, tr("venta de carne sin inspeccionar"))
        return t

    def comer(self, azar=None):
        """Comerte tú un trozo de la carne sin inspeccionar: quita el hambre, y puede sentar mal de verdad."""
        azar = azar or AZAR
        p, st = self.p, self.st()
        piezas = [x for x in ocio.furtivas(p) if ocio.kg_pieza(p, x) >= 0.5]
        if not piezas:
            return tr("No llevas carne sin precinto.")
        if int(st.comido) == p.dia:
            return tr("Por hoy ya has comido bastante carne de monte.")
        x = piezas[0]
        total = ocio.kg_pieza(p, x)
        x["carne"] = int(round(int(x.get("carne", 0) or 0) * (total - 0.5) / total))
        x["kg"] = round(total - 0.5, 1)
        st.comido = p.dia
        p.j.hambre = max(0.0, p.j.hambre - AJ("comer_hambre"))
        p.son("cocina_freir", vol=0.6)
        t = AJ.frase("frases_comer", rng=azar)
        riesgo = AJ("comer_intox_pct") + float(ocio.presa_de(p, x.get("presa")).get("riesgo_sanitario", 0) or 0)
        if azar.random() * 100 < riesgo:
            p.sis.salud.enfermar("intoxicacion")      # con las enfermedades apagadas no pasa nada
        return t

    # ------------------------------------------------------------------ las medicinas veterinarias sin receta
    def motivo_medicinas(self):
        espera = int(self.st().medicinas) + AJ.entero("medicinas_dias") - self.p.dia
        if espera > 0:
            return tr("El veterinario oficial anda sobre aviso: espera {d} días antes de mover otro lote.").format(d=espera)
        return ""

    def medicinas(self, azar=None):
        azar = azar or AZAR
        p, st = self.p, self.st()
        motivo = self.motivo_medicinas()
        if motivo:
            p.app.son("error")
            return motivo
        coste = AJ.entero("medicinas_coste")
        if not p.pagar(coste):
            return ""
        st.gastos += coste
        st.medicinas = p.dia
        p.pasar_horas(AJ("medicinas_horas"))
        if azar.random() * 100 < AJ("medicinas_riesgo"):
            return AJ.frase("frases_pillado_medicinas", rng=azar) + " " + self._pillado(AJ.entero("medicinas_multa"), 1, tr("venta de medicinas veterinarias sin receta"))
        cobro = int(round(azar.uniform(AJ("medicinas_min"), AJ("medicinas_max"))))
        self._cobrar(cobro)
        return AJ.frase("frases_medicinas", rng=azar, euros=euros(cobro - coste))

    # ------------------------------------------------------------------ en los sitios
    def estado_txt(self):
        p, st = self.p, self.st()
        lleva = len(ocio.furtivas(p)) + len(self.trofeos())
        t = tr("Llevas {n} cosas sin precinto, que en el mercado negro te pagarían {euros}.").format(n=lleva, euros=euros(self.valor_negro())) if lleva \
            else tr("No llevas nada sin precinto.")
        if st.ventas or st.gastos:
            t += " " + tr("En el mercado negro llevas cobrados {i} y pagados {g} en lotes y multas: un beneficio de {b}.").format(
                i=euros(st.ingresos), g=euros(st.gastos), b=euros(self.beneficio()))
        return t

    def opciones_local(self, l):
        """En las casas de empeños y el contrabando, el mercado negro; en la taberna, la carne por la puerta de atrás."""
        if not self.si():
            return []
        p, app = self.p, self.p.app
        o = []

        def decir(f):
            return lambda: app.decir(f(), True)
        if l.tipo in AJ.lista("tipos_mercado_negro") and (ocio.furtivas(p) or self.trofeos()):
            o.append(Opcion(lambda: tr("Vender en el mercado negro lo que llevas sin precinto: {euros}").format(euros=euros(self.valor_negro())), decir(self.vender_negro),
                            ayuda=tr("Te compran las piezas cazadas fuera de la ley y sus trofeos, por bastante menos de lo que valen. A veces el comprador es un agente de paisano: "
                                     "te lo quitan todo, te multan y queda en tus antecedentes.")))
        if self.todo() and l.tipo in AJ.lista("tipos_carne") and self.kg_furtivos() > 0:
            o.append(Opcion(lambda: tr("Vender por la puerta de atrás la carne sin inspeccionar: {euros}").format(euros=euros(int(round(self.kg_furtivos() * AJ("carne_kg_precio"))))),
                            decir(self.vender_carne),
                            ayuda=tr("Sin el control del veterinario la carne puede venir enferma, sobre todo la del jabalí. Si alguien enferma, te denuncian: policía, multa y antecedentes.")))
        if self.todo() and l.tipo in AJ.lista("tipos_medicinas"):
            o.append(Opcion(lambda: tr("Mover un lote de medicinas veterinarias sin receta: cuesta {euros}").format(euros=euros(AJ.entero("medicinas_coste"))), decir(self.medicinas),
                            ayuda=tr("Antibióticos y antiparasitarios para el ganado, vendidos a ganaderos sin receta. Se gana algo, pero el veterinario oficial los rastrea: "
                                     "si te pillan, pierdes el lote, te multan y queda en tus antecedentes. Uno cada {d} días.").format(d=AJ.entero("medicinas_dias"))))
        return o

    def opciones_coto(self, arriba=None):
        """En la caseta del coto: lo que llevas sin precinto y, con «todo», comerte la carne."""
        p = self.p
        if not self.si() or not (ocio.furtivas(p) or self.trofeos() or self.st().ventas):
            return []
        app = p.app
        o = [Opcion(lambda: self.estado_txt(), ayuda=tr("Lo cazado fuera de la ley no se vende en el coto ni en la taberna: solo en el mercado negro, en las casas de empeños y el contrabando."))]
        if self.todo() and any(ocio.kg_pieza(p, x) >= 0.5 for x in ocio.furtivas(p)):
            def comer():
                app.decir(self.comer(), True)
                if arriba is not None:
                    arriba.refrescar(False)
            o.append(Opcion(tr("Asar y comerte un trozo de la carne sin inspeccionar"), comer,
                            ayuda=tr("Te quita el hambre, pero sin el control del veterinario te puede sentar mal de verdad.")))
        return o

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: lo que llevas sin precinto y cómo va el mercado negro, si has empezado."""
        if not self.si() or not (ocio.furtivas(self.p) or self.trofeos() or self.st().ventas):
            return []
        return [Opcion_(lambda: self.estado_txt(), None, ayuda=tr("El mercado negro de la caza está en las casas de empeños y el contrabando."))]


def opciones(lista_p):
    return [lista_p("caza_furtiva", tr("Caza furtiva y su mercado negro"),
                    {"todo": tr("todo"), "piezas": tr("solo las piezas y los trofeos"), "no": tr("no")},
                    tr("Lo que cazas fuera de la ley sin que te vea el guarda. Todo, que es lo de serie: esas piezas no tienen precinto y no te las compra quien trabaja en regla; "
                       "se venden en el mercado negro de las casas de empeños y el contrabando, la carne sin inspeccionar por la puerta de atrás de la taberna, y en el contrabando se "
                       "mueven medicinas para el ganado sin receta. Todo tiene su riesgo: agentes de paisano, clientes que enferman, multas, policía y antecedentes. "
                       "Solo las piezas y los trofeos: el mercado negro, sin la carne ni las medicinas. No: lo cazado fuera de la ley sin que te vean se vende como lo demás. "
                       "En un servidor en línea va con los delitos por tu cuenta."))]
