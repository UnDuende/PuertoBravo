"""El obrador de tu granja: lo que cosechas, elaborado y vendido.

- Se monta en la granja (mundo_vida.py) y se mejora por niveles: cada nivel saca algo más de cada lote y deja hacer
  recetas que piden más oficio (el vino, el queso).
- Cada receta gasta tu cosecha: el trigo y los tomates del silo de la parcela (agronomia.py), la aceituna, la uva y la
  fruta del huerto y los frutales (huerto.py), lo que sale de tu ganado, si lo tienes (p.sis.ganaderia: la leche, la carne,
  la lana, las pieles, el sebo y las plumas), y la miel y la cera de tus colmenas (p.sis.apicultura), todos con
  existencias() y quitar(). Lo que no se pesa en kilos (las pieles) lo dice la receta con crudo_uno y crudo_varios. Lo que no se cosecha en la granja, como la leche sin ganado, se puede comprar en la cooperativa si la
  receta lo permite. Cada lote lleva horas y lo que haga falta además (botellas, tarros, azúcar, la almazara); el vino
  fermenta y el queso cura unos días antes de estar listos.
- Se vende en tu puesto del mercado (puesto_mercado.py), al precio de la calle y con lo que el mercado pide cada día, o a
  la cooperativa, al por mayor, más barato. Las conservas de pescado no son de aquí: son de la lonja.

Las recetas están en trabajos_mundo.json (sección recetas_obrador), con su nombre, sus unidades y sus precios, editables
en el editor; los números y las frases, en la sección agroindustria. Opción «El obrador de la granja» (El campo, la caza y
la pesca). En un servidor, en la capacidad «vida», como la granja; cada venta se justifica con contenido.ingreso.
Subsistema p.sis.agroindustria; el estado en j.agroindustria (estado_campo.py). Su menú sale en el de tu granja
(menus_granja.py) y su venta, en tu puesto del mercado.
"""
import random

from . import contenido, cultivo
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("agroindustria", {
    "obrador_precio": 3000, "mejora_precio": 2500, "niveles": 3, "nivel_rinde": 10, "demanda_dia": 15, "puesto_horas": 2,
    "precio_var": 10,
}, {
    "frases_obrador": [tr("Montas el obrador en la nave de la granja: mesas de acero, un molino de piedra, la prensa, una cámara para curar y un banco de taller para la piel, la lana y la cera.")],
    "frases_mejora": [tr("Mejoras el obrador: ya es de nivel {n}. Sacas más de cada lote y puedes hacer más cosas.")],
    "frases_elaborar": [tr("Pasas {horas} horas en el obrador: {lote}, de {cantidad}.")],
    "frases_proceso": [tr("Queda reposando: estará listo en {dias} días.")],
    "frases_listo": [tr("En el obrador de tu granja ya está listo: {lote}.")],
    "frases_puesto": [tr("Pones en tu puesto lo de tu granja y la gente se lo lleva: {lista}. Sacas {euros}.")],
    "frases_mayor": [tr("La cooperativa te compra lo elaborado al por mayor: {lista}. Te pagan {euros}.")],
}, cero=("nivel_rinde", "precio_var"))

# El crudo de las recetas de serie que es una palabra en minúscula, para que entre en el catálogo de traducciones (como
# huerto.NOMBRES_SERIE); los demás textos de las recetas entran solos.
CRUDO_SERIE = (tr("fruta"), tr("leche"))
RECETAS = []        # las del obrador, de los datos


def configurar(datos):
    RECETAS[:] = [r for r in datos.get("recetas_obrador", []) if isinstance(r, dict) and r.get("id") and r.get("crudo") and r.get("unidades")]


def receta(ident):
    return next((r for r in RECETAS if r["id"] == ident), None)


def crudo_txt(r, n):
    """Lo que gasta un lote: «10 kilos de leche», o lo que diga la receta si no se pesa («una piel de vaca», «3 pieles de vaca»)."""
    n = int(n)
    if r.get("crudo_varios"):
        return str(r.get("crudo_uno") or r["crudo_varios"]) if n == 1 else str(r["crudo_varios"]).replace("{n}", str(n))
    nombre = r.get("crudo_nombre", r["crudo"])
    return (tr("1 kilo de {crudo}") if n == 1 else tr("{kg} kilos de {crudo}")).format(kg=n, crudo=nombre)


def unidades_txt(r, n):
    """«una botella de aceite de un litro» o «5 botellas de aceite de un litro»."""
    n = int(n)
    return str(r.get("una") or r["unidades"]) if n == 1 else tr("{n} {cosa}").format(n=n, cosa=r["unidades"])


@registrar
class Agroindustria(Subsistema):
    nombre = "agroindustria"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.agroindustria

    def si(self):
        return bool(self.p.cfg["agroindustria"]) and bool(self.p.cfg["granja"]) and bool(self.j.mundo_vida.granja) and contenido.permite(self.p, "agroindustria")

    def nivel(self):
        return max(0, int(self.st.obrador or 0))

    def _stat(self, k, n=1):
        if not isinstance(self.st.stats, dict):
            self.st.stats = {}
        self.st.stats[k] = int(self.st.stats.get(k, 0) or 0) + int(n)

    # ------------------------------------------------------------------ de dónde sale el crudo
    def _fuentes(self):
        """Lo que guarda tu cosecha, en el orden en que se gasta: el huerto y los frutales, el silo, el ganado y las colmenas."""
        sis = self.p.sis
        return [sis.huerto, sis.agronomia, sis.ganaderia, sis.apicultura]

    def tienes(self, crudo):
        """Kilos de un crudo (un producto o un grupo, como «fruta») que tienes: lo cosechado, lo comprado y lo elaborado antes
        en el propio obrador (la harina para el pan, el vino para el vinagre...)."""
        return sum(int(f.existencias(crudo) or 0) for f in self._fuentes()) + int((self.st.crudo or {}).get(crudo, 0) or 0) \
            + int((self.st.producto or {}).get(crudo, 0) or 0)

    def _gastar(self, crudo, kg):
        falta = int(kg)
        for f in self._fuentes():
            antes = int(f.existencias(crudo) or 0)
            if falta > 0 and antes > 0:
                f.quitar(crudo, min(falta, antes))
                falta -= antes - int(f.existencias(crudo) or 0)
        propio = int((self.st.producto or {}).get(crudo, 0) or 0)
        if falta > 0 and propio > 0:
            toma = min(falta, propio)
            self.st.producto[crudo] = propio - toma
            if self.st.producto[crudo] <= 0:
                self.st.producto.pop(crudo, None)
            falta -= toma
        if falta > 0:
            if not isinstance(self.st.crudo, dict):
                self.st.crudo = {}
            self.st.crudo[crudo] = int(self.st.crudo.get(crudo, 0) or 0) - falta
            if self.st.crudo[crudo] <= 0:
                self.st.crudo.pop(crudo)

    def comprar(self, r):
        """Compra en la cooperativa el crudo de un lote, si la receta deja comprarlo."""
        p = self.p
        precio = cultivo.num(r, "comprar", 0)
        if precio <= 0:
            return p.decir(tr("Eso no se compra: sale de tu cosecha."), True)
        kg = int(cultivo.num(r, "kg", 10))
        coste = max(1, int(round(kg * precio)))
        if not p.pagar(coste):
            return None
        if not isinstance(self.st.crudo, dict):
            self.st.crudo = {}
        self.st.crudo[r["crudo"]] = int(self.st.crudo.get(r["crudo"], 0) or 0) + kg
        p.son("cesta", cat="interfaz")
        p.decir(tr("Compras en la cooperativa {kg} kilos de {crudo} por {euros}.").format(kg=kg, crudo=r.get("crudo_nombre", r["crudo"]), euros=euros(coste)), True)

    # ------------------------------------------------------------------ el obrador
    def montar(self):
        p, st = self.p, self.st
        n = self.nivel()
        if n >= AJ.entero("niveles"):
            return p.decir(tr("El obrador ya está al máximo."), True)
        precio = AJ.entero("obrador_precio") if n == 0 else AJ.entero("mejora_precio") * n
        if not p.pagar(precio):
            return None
        st.obrador = n + 1
        p.son("martillo", cat="interfaz")
        p.decir(AJ.frase("frases_obrador") if n == 0 else AJ.frase("frases_mejora", n=n + 1), True)

    def salen(self, r):
        return max(1, int(int(cultivo.num(r, "sale", 1)) * (1.0 + AJ("nivel_rinde") / 100.0 * max(0, self.nivel() - 1))))

    def motivo(self, r):
        if self.nivel() < max(1, int(cultivo.num(r, "nivel", 1))):
            return tr("Hace falta un obrador de nivel {n}.").format(n=max(1, int(cultivo.num(r, "nivel", 1))))
        kg = int(cultivo.num(r, "kg", 10))
        if self.tienes(r["crudo"]) < kg:
            return tr("Hacen falta {cantidad} y tienes {n}.").format(cantidad=crudo_txt(r, kg), n=self.tienes(r["crudo"]))
        return ""

    def elaborar(self, r):
        p, st = self.p, self.st
        mot = self.motivo(r)
        if mot:
            p.app.son("error")
            return p.decir(mot, True)
        coste = int(cultivo.num(r, "coste", 0))
        if coste and not p.pagar(coste):
            return None
        kg = int(cultivo.num(r, "kg", 10))
        self._gastar(r["crudo"], kg)
        n = self.salen(r)
        horas = max(1, int(cultivo.num(r, "horas", 2)))
        p.pasar_horas(horas)
        p.son(str(r.get("sonido") or "cocina_hervir"), cat="interfaz", vol=0.6)
        texto = AJ.frase("frases_elaborar", horas=horas, lote=unidades_txt(r, n), cantidad=crudo_txt(r, kg), kg=kg, crudo=r.get("crudo_nombre", r["crudo"]))
        dias = int(cultivo.num(r, "dias", 0))
        if dias > 0:
            st.proceso = list(st.proceso or []) + [{"receta": r["id"], "n": n, "listo": int(p.dia) + dias}]
            texto += " " + AJ.frase("frases_proceso", dias=dias)
        else:
            self._sumar(r["id"], n)
        self._stat("lotes")
        p.decir(texto, True)

    def remedios_ganado(self):
        """Dosis que tienes de lo que cura al ganado (las recetas con «remedio_ganado»): el remedio de hierbas (ganaderia.remedio)."""
        if not self.si():
            return 0
        return sum(int((self.st.producto or {}).get(r["id"], 0) or 0) for r in RECETAS if r.get("remedio_ganado"))

    def gastar_remedio_ganado(self, n):
        n = int(n)
        for r in RECETAS:
            hay = int((self.st.producto or {}).get(r["id"], 0) or 0)
            if r.get("remedio_ganado") and n > 0 and hay > 0:
                quita = min(n, hay)
                self.st.producto[r["id"]] = hay - quita
                n -= quita
        self.st.producto = {k: v for k, v in (self.st.producto or {}).items() if int(v or 0) > 0}

    def _sumar(self, rid, n):
        if not isinstance(self.st.producto, dict):
            self.st.producto = {}
        self.st.producto[rid] = int(self.st.producto.get(rid, 0) or 0) + int(n)

    def existencias(self, rid):
        """Unidades de una receta del obrador listas para vender o llevar a casa."""
        return max(0, int((self.st.producto or {}).get(rid, 0) or 0))

    def quitar(self, rid, cantidad):
        """Saca del obrador hasta esas unidades y devuelve las que han salido de verdad."""
        if not isinstance(self.st.producto, dict):
            self.st.producto = {}
        hay = max(0, int(self.st.producto.get(rid, 0) or 0))
        n = max(0, min(hay, int(cantidad)))
        if n:
            if hay - n > 0:
                self.st.producto[rid] = hay - n
            else:
                self.st.producto.pop(rid, None)
        return n

    def _al_dia(self, dia=None):
        st = self.st
        listos = [x for x in (st.proceso or []) if int(x.get("listo", 0)) <= int(self.p.dia)]
        if not listos:
            return
        st.proceso = [x for x in st.proceso if x not in listos]
        for x in listos:
            r = receta(x.get("receta"))
            if r is not None:
                self._sumar(r["id"], x.get("n", 0))
                if self.si():
                    self.p.decir(AJ.frase("frases_listo", lote=unidades_txt(r, x.get("n", 0))))

    # ------------------------------------------------------------------ la venta
    def producto_txt(self):
        return ", ".join(unidades_txt(r, self.st.producto.get(r["id"], 0)) for r in RECETAS if int((self.st.producto or {}).get(r["id"], 0) or 0) > 0)

    def _factor_dia(self, rid):
        return 1.0 + random.Random(int(self.p.dia) * 10103 + sum(ord(x) for x in rid)).uniform(-1, 1) * AJ("precio_var") / 100.0

    def quedan_hoy(self):
        if int(self.st.puesto_dia) != int(self.p.dia):
            return AJ.entero("demanda_dia")
        return max(0, AJ.entero("demanda_dia") - int(self.st.puesto_hoy or 0))

    def vender(self, en_puesto):
        """Vende lo elaborado: en tu puesto (al precio de la calle, hasta lo que pide hoy el mercado) o a la cooperativa."""
        p, st = self.p, self.st
        cupo = self.quedan_hoy() if en_puesto else 10 ** 9
        if en_puesto and cupo <= 0:
            return p.decir(tr("Hoy el mercado ya no te compra más de lo tuyo. Vuelve mañana."), True)
        total, vendido, lista = 0, 0, []
        for r in RECETAS:
            n = min(int((st.producto or {}).get(r["id"], 0) or 0), cupo - vendido)
            if n <= 0 or r.get("remedio_ganado"):          # el remedio para el ganado se guarda para el tuyo
                continue
            precio = cultivo.num(r, "precio" if en_puesto else "precio_mayor", 1.0) * self._factor_dia(r["id"])
            total += n * precio
            vendido += n
            lista.append(unidades_txt(r, n))
            st.producto[r["id"]] -= n
        if not vendido:
            return p.decir(tr("No tienes nada elaborado que vender."), True)
        st.producto = {k: v for k, v in st.producto.items() if int(v or 0) > 0}
        total = p.sis.registro_productos.al_vender("obrador", ", ".join(lista), int(total))
        if en_puesto:
            if int(st.puesto_dia) != int(p.dia):
                st.puesto_dia, st.puesto_hoy = int(p.dia), 0
            st.puesto_hoy = int(st.puesto_hoy or 0) + vendido
            p.pasar_horas(AJ("puesto_horas"))
        self._stat("euros", total)
        contenido.ingreso(p, "vida", total)
        p.dar_dinero(total)
        p.son("dinero", cat="interfaz")
        p.decir(AJ.frase("frases_puesto" if en_puesto else "frases_mayor", lista=", ".join(lista), euros=euros(total)), True)

    # ------------------------------------------------------------------ textos y menús
    def estado_txt(self):
        if not self.nivel():
            return tr("No tienes obrador.")
        partes = [tr("Obrador de nivel {n}").format(n=self.nivel())]
        if self.producto_txt():
            partes.append(tr("listo para vender: {lista}").format(lista=self.producto_txt()))
        for x in self.st.proceso or []:
            r = receta(x.get("receta"))
            if r is not None:
                partes.append(tr("{lote}, listo en {d} días").format(lote=unidades_txt(r, x.get("n", 0)), d=max(0, int(x["listo"]) - int(self.p.dia))))
        return ". ".join(partes) + "."

    def opciones_campo(self, Opcion_):
        if not self.si() or not self.nivel():
            return []
        return [Opcion_(lambda: self.estado_txt(), ayuda=tr("Cómo está el obrador de tu granja. Se elabora en la granja y se vende en tu puesto del mercado o en la cooperativa."))]

    def opciones_granja(self, Opcion_, refrescar=None):
        if not self.si():
            return []
        out = [Opcion_(lambda: tr("El obrador. ") + self.estado_txt(), self.menu,
                       ayuda=tr("Harina, aceite, vino, mermelada, conservas, lácteos, embutidos, cuero, lana, jabón, velas y miel, y lo de las plantas medicinales "
                                "del huerto (infusiones, jarabes, pomadas y el remedio de hierbas para el ganado), con lo que cosechas en la parcela, el huerto y "
                                "los frutales, lo que sale de tu ganado y lo de tus colmenas."))]
        if self.producto_txt():
            out.append(Opcion_(tr("Vender lo elaborado a la cooperativa, al por mayor"), lambda: self.vender(False),
                               ayuda=lambda: tr("Tienes {lista}. Al por mayor se paga menos que en tu puesto del mercado, pero se lo quedan todo.").format(lista=self.producto_txt())))
        return out

    def opciones_puesto(self):
        """En tu puesto del mercado (puesto_mercado.py): vender lo de tu granja."""
        if not self.si() or not self.producto_txt():
            return []
        return [Opcion(lambda: tr("Vender lo de tu granja en el puesto: hoy te compran {n} cosas más").format(n=self.quedan_hoy()), lambda: self.vender(True), callado=True,
                       ayuda=lambda: tr("Tienes {lista}. Se vende al precio de la calle, más que a la cooperativa, pero cada día el mercado compra hasta {n} cosas tuyas. Son {h} horas.").format(
                           lista=self.producto_txt(), n=AJ.entero("demanda_dia"), h=AJ.entero("puesto_horas")))]

    def menu(self):
        p, app = self.p, self.p.app

        def hacer(fn):
            return lambda: (fn(), m.refrescar(False))

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está el obrador. Intro lo vuelve a leer."))]
            n = self.nivel()
            if n < AJ.entero("niveles"):
                precio = AJ.entero("obrador_precio") if n == 0 else AJ.entero("mejora_precio") * n
                lista.append(Opcion((tr("Montar el obrador: {e}") if n == 0 else tr("Mejorar el obrador al nivel {n}: {e}")).format(n=n + 1, e=euros(precio)), hacer(self.montar), callado=True,
                                    ayuda=tr("Cada nivel saca algo más de cada lote y deja hacer recetas que piden más oficio.")))
            if n:
                for r in RECETAS:
                    mot = self.motivo(r)
                    texto = tr("{nombre}: {cantidad} para {lote}").format(nombre=r.get("nombre", r["id"]), cantidad=crudo_txt(r, int(cultivo.num(r, "kg", 10))),
                                                                          lote=unidades_txt(r, self.salen(r)))
                    ayuda = tr("Lleva {h} horas y {e} de lo demás. En tu puesto del mercado, el lote vale unos {p}; a la cooperativa, unos {m}.").format(
                        h=max(1, int(cultivo.num(r, "horas", 2))), e=euros(int(cultivo.num(r, "coste", 0))),
                        p=euros(int(self.salen(r) * cultivo.num(r, "precio", 1))), m=euros(int(self.salen(r) * cultivo.num(r, "precio_mayor", 1))))
                    if int(cultivo.num(r, "dias", 0)):
                        ayuda += " " + tr("Necesita {d} días para estar listo.").format(d=int(cultivo.num(r, "dias", 0)))
                    lista.append(Opcion(texto + (tr(". Ahora no: {m}").format(m=mot.rstrip(".")) if mot else ""), hacer(lambda r=r: self.elaborar(r)), callado=True, ayuda=ayuda))
                    if cultivo.num(r, "comprar", 0) > 0 and self.tienes(r["crudo"]) < int(cultivo.num(r, "kg", 10)):
                        coste = max(1, int(round(int(cultivo.num(r, "kg", 10)) * cultivo.num(r, "comprar", 0))))
                        lista.append(Opcion(tr("Comprar en la cooperativa {kg} kilos de {crudo}: {e}").format(kg=int(cultivo.num(r, "kg", 10)), crudo=r.get("crudo_nombre", r["crudo"]), e=euros(coste)),
                                            hacer(lambda r=r: self.comprar(r)), callado=True, ayuda=tr("Para un lote, si no lo tienes de lo tuyo.")))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        m = Menu(app, tr("El obrador de tu granja"), ops)
        app.abrir(m)
        return m


def opciones(si_no, D):
    return [si_no("agroindustria", tr("El obrador de la granja"),
                  tr("Con sí, que es lo de serie, en tu granja puedes montar un obrador y elaborar harina, aceite, vino, mermelada, conservas de tomate, queso, mantequilla, yogur, "
                     "requesón, embutidos, jamón, cuero curtido, lana hilada, mantas, almohadas de plumas, jabón, velas y tarros de miel con lo que cosechas: el trigo y los tomates del "
                     "silo, la aceituna, la uva y la fruta del huerto y los frutales, lo que sale de tu ganado y la miel y la cera de tus colmenas. El vino fermenta, y el queso, los "
                     "embutidos, el jamón y el cuero curan unos días. "
                     "Se vende en tu puesto del mercado, a mejor precio, o a la cooperativa, al por mayor. Con no, no hay obrador."),
                  depende=D("granja"))]
