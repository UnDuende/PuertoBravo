"""La despensa del campo: lo que da tu granja llega a tu cocina, a los restaurantes, a tu casa rural y al compost de la granja.

No guarda otro inventario: todo sale de donde ya está (el huerto y los frutales, huerto.py; el silo de la parcela,
agronomia.py; la leche, los huevos y la carne de tu ganado, ganaderia.py; la miel de tus colmenas, apicultura.py; lo
elaborado en el obrador, agroindustria.py) en el momento de usarlo.

- La cesta de la granja (en el menú de Tu granja, menus_granja.py): eliges qué te llevas a casa. Va a la bolsa de la
  compra (j.encima, compra.py) como un lote normal, con su caducidad; en casa se guarda en la nevera o la despensa y se
  cocina con las recetas de siempre.
- A los bares, tabernas, restaurantes y hoteles: les vendes lo de tu granja algo más caro que a la cooperativa, con un
  tope de unidades al día entre todos los locales. Cada día el menú del día pide unas cuantas
  cosas de la cesta, que pagan algo más. Nunca más que en tu puesto del mercado (agroindustria.py), que vende al precio
  de la calle. Cada venta queda en el cuaderno de campo (registro_productos.al_vender), con su origen.
- Tu casa rural (campo_vida.py): los desayunos de los huéspedes salen de tu granja y ahorran lo que costaría comprarlos;
  y de vez en cuando puedes organizar una cata de lo que elaboras en el obrador, que cobra la entrada a cada asistente.
- El compost: la comida que se echa a perder en tus cocinas y los bancales que se secan en el huerto van al mismo
  compost de la granja que el estiércol (j.ganaderia.compost); se echa en la parcela de una sola forma, con
  ganado_aprovecha.abonar_con_compost (sanidad_cultivos.abonar).

Opción «La despensa del campo» (El campo, la caza y la pesca): todo, solo la casa (la cesta y el compost, sin vender
nada) o no. Números y frases en trabajos_mundo.json (sección despensa_campo); qué producto de la despensa sale de cada
cosa de la granja, en cesta_granja; todo, en el editor. En un servidor, con la capacidad «vida», como la granja; cada
cobro se justifica con contenido.ingreso. Subsistema p.sis.despensa_campo; el estado en j.despensa_campo
(estado_despensa_campo.py).
"""
import math
import random

from . import agroindustria, apicultura, contenido, cultivo, huerto
from . import ganaderia as G
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("despensa_campo", {
    "coger_horas": 0.25,            # lo que se tarda en llenar la cesta en la granja
    "restaurante_pct": 20,          # lo que paga un restaurante de más sobre lo que paga la cooperativa
    "restaurante_tope": 12,         # unidades que compran entre todos los locales cada día
    "restaurante_horas": 0.5,       # lo que se tarda en hacer el reparto
    "menu_platos": 3,               # cosas de la cesta que pide cada día el menú del día
    "menu_pct": 25,                 # lo que pagan de más por lo que pide el menú del día
    "desayuno_ahorro": 3,           # euros que ahorra cada desayuno de la casa rural hecho con lo de tu granja
    "cata_cada": 7,                 # días entre una cata y la siguiente en tu casa rural
    "cata_precio": 12,              # lo que paga cada asistente a la cata
    "cata_personas_hab": 2,         # personas que caben en cada habitación de la casa rural
    "cata_por_unidad": 3,           # asistentes que se reparten cada unidad de lo elaborado
    "cata_minimo": 2,               # unidades de lo elaborado que hacen falta para una cata
    "cata_horas": 3,
    "cata_prestigio": 1,            # prestigio que da cada cata en la cooperativa
    "compost_kg_unidad": 0.4,       # kilos de compost de cada unidad de comida que se echa a perder
    "compost_bancal_kg": 6,         # kilos de compost de un bancal del huerto que se seca
}, {
    "tipos_restaurante": ["comida", "taberna", "bar", "pizzeria", "hotel"],
    "frases_cesta": [tr("Llenas la cesta en la granja y te lo llevas a casa: {detalle}. Va en la bolsa; guárdalo en tu cocina cuando llegues.")],
    "frases_falta_sitio": [tr("No te cabe más encima: guarda antes la compra en la cocina de tu casa.")],
    "frases_no_queda": [tr("Ya no queda de eso en la granja.")],
    "frases_rest": [tr("En {lugar} se quedan lo de tu granja: {detalle}. Te pagan {euros}."),
                    tr("La cocina de {lugar} revisa el género y se lo queda: {detalle}. Son {euros}.")],
    "frases_rest_hecho": [tr("Hoy los restaurantes ya no te compran más. Vuelve mañana.")],
    "frases_rest_nada": [tr("Ahora mismo no tienes nada en la granja que interese a la cocina.")],
    "frases_desayunos": [tr("Los desayunos de tu casa rural salen de tu granja: {n}. Te ahorras {euros}.")],
    "frases_cata": [tr("Organizas una cata en tu casa rural: {personas} personas prueban {detalle}. Cobras {euros} de entradas.")],
}, cero=("restaurante_tope", "restaurante_pct", "menu_pct", "desayuno_ahorro", "cata_prestigio", "compost_kg_unidad", "compost_bancal_kg"))

ORIGENES = ("huerto", "agronomia", "ganaderia", "carne", "apicultura", "agroindustria")
# a qué origen del cuaderno de campo (registro_productos.al_vender) va cada venta a un restaurante
REGISTRO = {"huerto": "huerto", "agronomia": "silo", "ganaderia": "ganado", "carne": "ganado", "apicultura": "colmenas", "agroindustria": "obrador"}
GRADOS = ("todo", "casa", "no")
CESTA = []          # de la tabla cesta_granja: qué producto de la despensa sale de cada cosa de la granja


def configurar(datos):
    """Lee la tabla cesta_granja de los datos (la llama mundo.py)."""
    CESTA[:] = [x for x in (datos.get("cesta_granja") or []) if isinstance(x, dict) and x.get("id") and x.get("origen") in ORIGENES
                and x.get("clave") and cultivo.num(x, "kg_por_unidad", 1) > 0]


def _prod(e):
    """El producto de la despensa (vida.json) de una entrada: su campo producto o, si no lo tiene, su identificador."""
    return str(e.get("producto") or e["id"])


def _da(e):
    """Unidades de la despensa que salen de cada lote (un queso curado de un kilo son cuatro cuñas)."""
    return max(1, int(cultivo.num(e, "da", 1)))


def _detalle(partes):
    return ", ".join(tr("{cosa} ({n})").format(cosa=nombre, n=n) for nombre, n in partes)


@registrar
class DespensaCampo(Subsistema):
    nombre = "despensa_campo"

    def st(self):
        return self.p.j.despensa_campo

    def grado(self):
        g = self.p.cfg["despensa_campo"]
        return g if g in GRADOS else "todo"

    def si(self):
        return self.grado() != "no" and contenido.permite(self.p, "despensa_campo")

    def vende(self):
        return self.si() and self.grado() == "todo"

    def _stat(self, que, n):
        st = self.st()
        st.stats = dict(st.stats or {}, **{que: int((st.stats or {}).get(que, 0) or 0) + int(n)})

    # ------------------------------------------------------------------ de dónde sale cada cosa
    def _activo(self, origen):
        s = self.p.sis
        if origen == "huerto":
            return s.huerto.si() or s.huerto.si_frutales()
        if origen in ("ganaderia", "carne"):
            return s.ganaderia.activa()
        if origen == "apicultura":
            return s.apicultura.si()
        return {"agronomia": s.agronomia, "agroindustria": s.agroindustria}[origen].si()

    def _existencias(self, e):
        """Lo que hay de esa cosa en la granja, en kilos, litros o unidades de su origen."""
        s, k = self.p.sis, e["clave"]
        if not self._activo(e["origen"]):
            return 0.0
        if e["origen"] == "ganaderia":
            return float(s.ganaderia.existencias(k, exacto=True) or 0)
        if e["origen"] == "carne":
            return float(s.ganaderia.carne_kg(k) or 0)
        if e["origen"] == "apicultura":
            return float(s.apicultura.existencias(k) or 0)
        if e["origen"] == "agroindustria":
            return float(s.agroindustria.existencias(k))
        return float({"huerto": s.huerto, "agronomia": s.agronomia}[e["origen"]].existencias(k) or 0)

    def _sacar(self, e, cantidad):
        s, k = self.p.sis, e["clave"]
        if e["origen"] == "ganaderia":
            return float(s.ganaderia.quitar(k, cantidad, exacto=True) or 0)
        if e["origen"] == "carne":
            return float(s.ganaderia.quitar_carne(k, cantidad) or 0)
        if e["origen"] == "apicultura":
            return float(s.apicultura.quitar(k, cantidad) or 0)
        if e["origen"] == "agroindustria":
            return float(s.agroindustria.quitar(k, int(math.ceil(cantidad - 1e-9))))
        return float({"huerto": s.huerto, "agronomia": s.agronomia}[e["origen"]].quitar(k, int(math.ceil(cantidad - 1e-9))) or 0)

    def _precio_origen(self, e):
        """Lo que paga la cooperativa por lo que hace falta para un lote: el precio de partida de un restaurante."""
        k, kg = e["clave"], cultivo.num(e, "kg_por_unidad", 1)
        o = e["origen"]
        if o == "huerto":
            base = (huerto.producto(k) or {"precio_kg": 0})["precio_kg"]
        elif o == "agronomia":
            base = self.p.sis.agronomia.precio_kg(k, "normal")
        elif o == "agroindustria":
            base = cultivo.num(agroindustria.receta(k) or {}, "precio_mayor", 0)
        elif o == "apicultura":
            base = apicultura.AJ("miel_precio" if k == "miel" else "cera_precio")
        else:
            sp = next((x for x in G.ESPECIES if (x.get("id") if o == "carne" else str(x.get("producto") or "")) == k), None)
            base = cultivo.num(sp or {}, "carne_precio" if o == "carne" else "producto_precio", 0)
        return max(0.0, float(base) * kg)

    def _lotes(self, e):
        return max(0, int(self._existencias(e) / cultivo.num(e, "kg_por_unidad", 1) + 1e-9))

    def _nombre(self, e):
        prod = self.p.producto(_prod(e))
        return str(prod["nombre"]) if prod else _prod(e)

    def entradas(self):
        """[(entrada, lotes)] de lo que hay ahora en la granja y tiene su producto en la despensa."""
        if not self.si():
            return []
        out = []
        for e in CESTA:
            if self.p.producto(_prod(e)) is not None:
                n = self._lotes(e)
                if n > 0:
                    out.append((e, n))
        return out

    def total_listo(self):
        return sum(n * _da(e) for e, n in self.entradas())

    def _tomar(self, e, lotes):
        """Saca de la granja hasta esos lotes de una entrada y devuelve los que han salido enteros."""
        kg = cultivo.num(e, "kg_por_unidad", 1)
        return min(int(lotes), int(self._sacar(e, lotes * kg) / kg + 1e-9))

    # ------------------------------------------------------------------ la cesta de la granja
    def llevar(self, e, maximo=None):
        """Pasa a la bolsa hasta `maximo` lotes de una entrada (todos los que quepan sin máximo). Devuelve los lotes."""
        p = self.p
        if not self.si() or not self._activo(e["origen"]):
            return 0
        hay = self._lotes(e)
        if hay <= 0:
            p.decir(AJ.frase("frases_no_queda"), True)
            return 0
        cabe = int(p.encima_cabe()) // _da(e)
        if cabe <= 0:
            p.decir(AJ.frase("frases_falta_sitio"), True)
            return 0
        n = min(hay, cabe, int(maximo) if maximo is not None else hay)
        hechos = self._tomar(e, n)
        if hechos <= 0:
            return 0
        p._meter(p.j.encima, p._lote_de(p.producto(_prod(e)), hechos * _da(e)))
        p.pasar_horas(AJ("coger_horas"))
        self._stat("cesta", hechos * _da(e))
        p.son("cesta", cat="interfaz")
        p.decir(AJ.frase("frases_cesta", detalle=_detalle([(self._nombre(e).lower(), hechos * _da(e))])), True)
        return hechos

    def _menu_cesta(self, refrescar):
        p, app = self.p, self.p.app

        def hacer(e, maximo):
            def f():
                self.llevar(e, maximo)
                m.refrescar(False)
                refrescar()
            return f

        def ops():
            res = []
            for e, hay in self.entradas():
                nombre, da = self._nombre(e), _da(e)
                cabe = min(hay, int(p.encima_cabe()) // da)
                if cabe <= 0:
                    res.append(Opcion(tr("{cosa}: {n} en la granja. No te cabe más encima").format(cosa=nombre, n=hay * da),
                                      ayuda=tr("Guarda antes la compra en la cocina de tu casa.")))
                    continue
                res.append(Opcion(tr("{cosa}: {n} en la granja").format(cosa=nombre, n=hay * da), hacer(e, 1), callado=True,
                                  ayuda=tr("Intro mete una en la bolsa de la compra; en casa la guardas en la cocina y la cocinas.") if da == 1 else
                                  tr("Intro mete un lote en la bolsa de la compra: son {n}. En casa los guardas en la cocina y los cocinas.").format(n=da)))
                if cabe > 1:
                    res.append(Opcion(tr("Llevarte todo lo que quepa de {cosa}: {n}").format(cosa=nombre.lower(), n=cabe * da), hacer(e, None), callado=True,
                                      ayuda=tr("Llena la bolsa de la compra con eso, hasta donde quepa.")))
            if not res:
                res.append(Opcion(tr("En la granja no queda nada que llevar a casa."),
                                  ayuda=tr("Coge lo del huerto, guarda la cosecha en el silo, ordeña o elabora algo en el obrador, y vuelve.")))
            return res + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve al menú de Tu granja. También sirve Escape."))]
        m = Menu(app, tr("La cesta de la granja"), ops)
        app.abrir(m)
        return m

    # ------------------------------------------------------------------ el compost
    def compostar(self, kilos):
        """Suma kilos al compost de la granja, el mismo que el del estiércol (j.ganaderia.compost, ganado_aprovecha.py): la
        comida que se echa a perder, un bancal seco. Sin granja, nada."""
        if not self.si() or not self.p.sis.huerto.granja() or kilos <= 0:
            return 0.0
        g = self.p.j.ganaderia
        g.compost = round(float(g.compost or 0) + float(kilos), 2)
        self._stat("compost", int(round(kilos)))
        return float(kilos)

    def sobras(self, unidades):
        """La comida que se tira en una cocina tuya (compra.tirar_caducado)."""
        return self.compostar(int(unidades) * AJ("compost_kg_unidad"))

    def bancal_seco(self):
        """Un bancal del huerto que se ha secado (huerto.py)."""
        return self.compostar(AJ("compost_bancal_kg"))

    # ------------------------------------------------------------------ los restaurantes y el menú del día
    def es_restaurante(self, l):
        return l is not None and str(l.tipo) in AJ.lista("tipos_restaurante")

    def menu_del_dia(self):
        """Las entradas de la cesta que pide hoy el menú del día de los restaurantes (las mismas todo el día)."""
        ids = sorted({e["id"] for e in CESTA if self.p.producto(_prod(e)) is not None})
        n = min(AJ.entero("menu_platos"), len(ids))
        return set(random.Random(f"{self.p.j.semilla}-{self.p.dia}-menu-del-dia").sample(ids, n)) if n > 0 else set()

    def menu_txt(self):
        nombres = sorted({self._nombre(e).lower() for e in CESTA if e["id"] in self.menu_del_dia()})
        return ", ".join(nombres)

    def _precio_rest(self, e):
        """Lo que paga un restaurante por un lote: algo más que la cooperativa, y más si va en el menú del día; pero lo del
        obrador nunca más que en tu puesto del mercado, al precio de la calle (no hay dos precios sin sentido para lo mismo)."""
        f = (1.0 + AJ("restaurante_pct") / 100.0) * (1.0 + AJ("menu_pct") / 100.0 if e["id"] in self.menu_del_dia() else 1.0)
        precio = self._precio_origen(e) * f
        if e["origen"] == "agroindustria":
            r = agroindustria.receta(e["clave"]) or {}
            precio = min(precio, cultivo.num(r, "precio", 0) * cultivo.num(e, "kg_por_unidad", 1) or precio)
        return precio

    def quedan_hoy(self):
        st = self.st()
        if int(st.rest_dia) != int(self.p.dia):
            return AJ.entero("restaurante_tope")
        return max(0, AJ.entero("restaurante_tope") - int(st.rest_hecho or 0))

    def _pedido(self):
        """[(entrada, lotes, precio_lote)] de lo que te compran hoy: primero lo del menú del día, luego lo que más vale."""
        menu = self.menu_del_dia()
        lista = sorted(self.entradas(), key=lambda x: (x[0]["id"] not in menu, -self._precio_rest(x[0]), x[0]["id"]))
        out, quedan = [], self.quedan_hoy()
        for e, hay in lista:
            n = min(hay, quedan // _da(e))
            if n > 0:
                out.append((e, n, self._precio_rest(e)))
                quedan -= n * _da(e)
        return out

    def vender_restaurante(self, l):
        p = self.p
        if not self.vende() or not self.es_restaurante(l):
            return 0
        if self.quedan_hoy() <= 0:
            p.decir(AJ.frase("frases_rest_hecho"), True)
            return 0
        partes, unidades, por_origen = [], 0, {}
        for e, n, precio in self._pedido():
            hechos = self._tomar(e, n)
            if hechos > 0:
                unidades += hechos * _da(e)
                o = REGISTRO[e["origen"]]
                x = por_origen.setdefault(o, [0.0, []])
                x[0] += hechos * precio
                x[1].append((self._nombre(e).lower(), hechos * _da(e)))
                partes.append((self._nombre(e).lower(), hechos * _da(e)))
        if not unidades:
            p.decir(AJ.frase("frases_rest_nada"), True)
            return 0
        # cada origen, su lote en el cuaderno de campo (y sus sellos, si los tiene)
        total = max(1, sum(p.sis.registro_productos.al_vender(o, tr("Vendido a {lugar}: {detalle}").format(lugar=l.nombre, detalle=_detalle(det)), int(round(v)))
                           for o, (v, det) in por_origen.items()))
        st = self.st()
        if int(st.rest_dia) != int(p.dia):
            st.rest_dia, st.rest_hecho = int(p.dia), 0
        st.rest_hecho = int(st.rest_hecho or 0) + unidades
        p.pasar_horas(AJ("restaurante_horas"))
        contenido.ingreso(p, "vida", total)
        p.dar_dinero(total)
        self._stat("restaurante", unidades)
        self._stat("euros", total)
        p.son("dinero", cat="interfaz")
        p.decir(AJ.frase("frases_rest", lugar=l.nombre, detalle=_detalle(partes), euros=euros(total)), True)
        return total

    def opciones_lugar(self, l):
        """En un bar, una taberna, un restaurante o un hotel: venderle lo de tu granja."""
        if not self.vende() or not self.es_restaurante(l) or not self.entradas():
            return []
        if self.quedan_hoy() <= 0:
            return [Opcion(tr("Hoy los restaurantes ya no te compran más género de tu granja"),
                           ayuda=tr("Entre todos los locales compran {n} unidades al día. Vuelve mañana.").format(n=AJ.entero("restaurante_tope")))]
        pedido = self._pedido()
        if not pedido:
            return []
        total = max(1, int(round(sum(n * precio for _, n, precio in pedido))))
        unidades = sum(n * _da(e) for e, n, _ in pedido)

        def vender():
            self.vender_restaurante(l)
            m = next((x for x in reversed(self.p.app.pila) if isinstance(x, Menu)), None)
            if m is not None:
                m.refrescar(False)
        return [Opcion(tr("Vender a la cocina lo de tu granja: {n} unidades, {euros}").format(n=unidades, euros=euros(total)), vender, callado=True,
                       ayuda=tr("Pagan algo más que la cooperativa, y entre todos los locales compran {tope} unidades al día; hoy quedan {q}. "
                                "El menú del día de hoy lleva {menu}: eso lo pagan un {pct} por ciento más.").format(
                           tope=AJ.entero("restaurante_tope"), q=self.quedan_hoy(), menu=self.menu_txt() or tr("nada de tu granja"), pct=AJ.entero("menu_pct")))]

    # ------------------------------------------------------------------ la casa rural: desayunos y catas
    def desayunos(self, n):
        """Los desayunos de los huéspedes de esta noche que salen de tu granja (campo_vida._casa_noche). Devuelve lo ahorrado."""
        if not self.vende() or n <= 0 or AJ("desayuno_ahorro") <= 0:
            return 0
        hechos = 0
        for e, hay in sorted(self.entradas(), key=lambda x: -x[1]):
            if hechos >= n:
                break
            if e.get("desayuno") and _da(e) == 1:
                hechos += self._tomar(e, min(hay, n - hechos))
        if not hechos:
            return 0
        ahorro = hechos * AJ.entero("desayuno_ahorro")
        self._stat("desayunos", hechos)
        self.p.decir(AJ.frase("frases_desayunos", n=hechos, euros=euros(ahorro)))
        return ahorro

    def _de_cata(self):
        return [(e, hay) for e, hay in self.entradas() if e.get("cata")]

    def cata_lista(self):
        st = self.st()
        return int(self.p.dia) - int(st.cata_dia) >= AJ.entero("cata_cada")

    def personas_cata(self, l):
        cv = self.p.sis.campo_vida
        return max(2, int(round(cv.habitaciones(l) * AJ("cata_personas_hab") * cv.ocupacion(l) / 100.0)))

    def cata(self, l):
        p = self.p
        if not self.vende() or not p.sis.campo_vida.es_casa_rural(l.id):
            return ""
        if not self.cata_lista():
            faltan = AJ.entero("cata_cada") - (int(p.dia) - int(self.st().cata_dia))
            return tr("La próxima cata en tu casa rural puede ser dentro de {n} días.").format(n=faltan)
        personas = self.personas_cata(l)
        hace_falta = max(AJ.entero("cata_minimo"), int(math.ceil(personas / max(1.0, AJ("cata_por_unidad")))))
        lista = self._de_cata()
        if sum(hay for _, hay in lista) < hace_falta:
            return tr("Para una cata hacen falta {n} cosas de tu obrador, como vino, queso o aceite, y no tienes tantas.").format(n=hace_falta)
        partes, falta = [], hace_falta
        for e, hay in sorted(lista, key=lambda x: -x[1]):
            if falta <= 0:
                break
            hechos = self._tomar(e, min(hay, falta))
            if hechos:
                partes.append((self._nombre(e).lower(), hechos))
                falta -= hechos
        total = p.sis.registro_productos.al_vender("cata", tr("Una cata en tu casa rural: {detalle}").format(detalle=_detalle(partes)),
                                                   personas * AJ.entero("cata_precio"))
        st = self.st()
        st.cata_dia = int(p.dia)
        p.pasar_horas(AJ("cata_horas"))
        contenido.ingreso(p, "vida", total)
        p.dar_dinero(total)
        p.sis.campo_vida.prestigio(AJ.entero("cata_prestigio"))
        self._stat("catas", 1)
        self._stat("euros", total)
        p.son("tomar_copa", cat="interfaz")
        return AJ.frase("frases_cata", personas=personas, detalle=_detalle(partes), euros=euros(total))

    def opciones_cata(self, l, hacer):
        """En el menú de tu casa rural (campo_vida.opciones_casa): organizar una cata."""
        if not self.vende() or not self._de_cata():
            return []
        return [Opcion(lambda: tr("Organizar una cata de lo de tu granja: unas {n} personas a {euros}").format(n=self.personas_cata(l), euros=euros(AJ.entero("cata_precio")))
                       if self.cata_lista() else tr("La próxima cata, dentro de {n} días").format(n=AJ.entero("cata_cada") - (int(self.p.dia) - int(self.st().cata_dia))),
                       hacer(lambda: self.cata(l)), callado=True,
                       ayuda=tr("Los huéspedes y gente del pueblo prueban lo que elaboras en el obrador: el vino, el queso, el aceite... Gasta una unidad por cada {u} "
                                "personas, lleva {h} horas, cada asistente paga su entrada y sube tu prestigio en la cooperativa. Vienen más cuanto más se llena la casa. "
                                "Una cada {d} días.").format(u=AJ.entero("cata_por_unidad"), h=AJ.entero("cata_horas"), d=AJ.entero("cata_cada")))]

    # ------------------------------------------------------------------ los menús
    def opciones_granja(self, Opcion_, refrescar=lambda: None):
        if not self.si() or not self.p.sis.huerto.granja():
            return []
        out = []
        total = self.total_listo()
        if total > 0:
            out.append(Opcion_(lambda: tr("La cesta de la granja: {n} cosas para llevar a casa").format(n=self.total_listo()), lambda: self._menu_cesta(refrescar),
                               ayuda=tr("Eliges qué te llevas a casa de lo que da tu granja: el huerto, el silo, tu ganado y el obrador. Va en la bolsa de la compra, "
                                        "y en casa lo guardas en la cocina y lo cocinas.")))
        return out

    def opciones_campo(self, Opcion_):
        """En El campo del móvil: cuánto hay para llevar a casa y el menú del día de los restaurantes (solo se lee)."""
        if not self.si() or not self.p.sis.huerto.granja():
            return []
        out = []
        if self.total_listo() > 0:
            out.append(Opcion_(lambda: tr("En tu granja hay {n} cosas para llevar a casa").format(n=self.total_listo()),
                               ayuda=tr("Se cogen en la cesta de la granja, en el menú de Tu granja, en la cooperativa.")))
        if self.vende() and self.menu_txt():
            out.append(Opcion_(lambda: tr("El menú del día de los restaurantes lleva hoy {menu}").format(menu=self.menu_txt()),
                               ayuda=tr("Si llevas eso a un bar, una taberna, un restaurante o un hotel, te lo pagan un {pct} por ciento más.").format(pct=AJ.entero("menu_pct"))))
        return out


def opciones(lista_p, D):
    return [lista_p("despensa_campo", tr("La despensa del campo"), {"todo": tr("todo"), "casa": tr("solo para casa"), "no": tr("no")},
                    tr("Lo que da tu granja fuera de la granja. Con todo, que es lo de serie: en el menú de Tu granja lo llevas a casa en la cesta para cocinarlo, "
                       "lo vendes a bares, tabernas, restaurantes y hoteles (mejor que a la cooperativa, con un tope al día y el menú del día, que paga más), "
                       "los desayunos de tu casa rural salen de tu granja y puedes organizar catas de lo que elaboras; y la comida que se echa a perder va al "
                       "compost de la granja, para la parcela. Con solo para casa, la cesta y el compost, sin vender nada. Con no, nada de esto."),
                    depende=D("granja"))]
