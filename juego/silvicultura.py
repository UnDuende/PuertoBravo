"""Los aprovechamientos del bosque: corcho, leña, nueces, castañas, setas y resina; y lo que se elabora con ellos.

- Con una parcela forestal comprada en la cooperativa (bosque.py), en la cooperativa aparece «Aprovechamientos del
  bosque»: cada día se puede sacar un lote de cada producto de temporada (corcho y resina en verano; nueces, castañas y
  setas en otoño; leña todo el año). Lleva sus horas y el lote queda en el almacén de la silvicultura.
- Con lo recogido se elaboran carbón vegetal y pellets (con la leña), tapones de corcho, nueces peladas, castañas
  asadas, setas desecadas, aguarrás (de la resina) y barricas de roble (gastando tablones de roble de tu aserradero).
- Lo recogido y lo elaborado se vende en la cooperativa desde el mismo menú; el ingreso pasa por
  contenido.ingreso(..., "vida", ...).
- Opción «La silvicultura»: sí o no. En un servidor va con la vida diaria (contenido.py).
- Los números, los productos y las recetas están en evolucion.json (secciones «silvicultura», «productos_silvicultura»
  y «recetas_silvicultura»), con su esquema en el editor. Subsistema p.sis.silvicultura; estado en j.silvicultura
  (estado_silvicultura.py).
"""
import random

from . import contenido
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("silvicultura", {
    "precio_var": 8,              # cuánto cambia el precio de un día a otro, por ciento
    "vender_horas": 1.0,          # horas que lleva vender la producción del día
}, {
    "frases_sin_parcela": ["Primero compra una parcela forestal en la cooperativa: sin bosque no hay aprovechamientos."],
    "frases_temporada": ["Ahora no es temporada de {producto}: se recoge en {temporada}."],
    "frases_ya_hoy": ["Hoy ya has recogido {producto}. Vuelve mañana."],
    "frases_recoger": ["Recoges {kilos} kilos de {producto} en tu bosque. Tarda {horas} horas."],
    "frases_sin_entrada": ["Te falta {entrada}: hacen falta {cantidad} kilos y tienes {hay}."],
    "frases_elaborar": ["Elaboras {salida}: gastas {cantidad} kilos de {entrada}."],
    "frases_venta": ["La cooperativa te compra lo del bosque: {lista}. Te paga {euros}."],
    "frases_nada_vender": ["No tienes nada del bosque para vender."],
})

PRODUCTOS = []      # los de los datos, en orden
RECETAS = []        # las de los datos, en orden


def configurar(datos):
    """Lee los productos y las recetas de los datos (la llama mundo.py)."""
    PRODUCTOS[:] = [x for x in (datos.get("productos_silvicultura") or []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    RECETAS[:] = [x for x in (datos.get("recetas_silvicultura") or []) if isinstance(x, dict) and x.get("id") and x.get("entrada")]


def producto(ident):
    return next((x for x in PRODUCTOS if x.get("id") == ident), None)


def receta(ident):
    return next((x for x in RECETAS if x.get("id") == ident), None)


def _nombre_entrada(ident):
    if ident == "tablones_roble":
        return tr("tablones de roble")
    x = producto(ident)
    return str(x.get("nombre", ident)) if x else str(ident)


@registrar
class Silvicultura(Subsistema):
    nombre = "silvicultura"

    def st(self):
        return self.p.j.silvicultura

    def si(self):
        return bool(self.p.cfg["silvicultura"]) and bool(self.p.cfg["bosque"]) and contenido.permite(self.p, "silvicultura")

    def _stat(self, que, n=1):
        st = self.st()
        if not isinstance(st.stats, dict):
            st.stats = {}
        st.stats[que] = int(st.stats.get(que, 0) or 0) + int(n)

    def tiene_bosque(self):
        return bool(self.si() and self.p.sis.bosque.si() and self.p.j.bosque.parcela)

    def _hay(self, ident):
        if ident == "tablones_roble":
            return float(((self.p.j.bosque.tablones or {}).get("roble", 0)) or 0)
        return float((self.st().brutos or {}).get(ident, 0) or 0)

    def _gastar(self, ident, kg):
        kg = float(kg or 0)
        if ident == "tablones_roble":
            t = self.p.j.bosque.tablones or {}
            hay = float(t.get("roble", 0) or 0)
            toma = min(kg, hay)
            if toma > 0:
                t["roble"] = round(hay - toma, 2)
                if t["roble"] <= 0:
                    t.pop("roble", None)
            return toma
        st = self.st()
        hay = float((st.brutos or {}).get(ident, 0) or 0)
        toma = min(kg, hay)
        if toma > 0:
            st.brutos[ident] = round(hay - toma, 2)
            if st.brutos[ident] <= 0:
                st.brutos.pop(ident, None)
        return toma

    # ------------------------------------------------------------------ recoger
    def recolectar(self, x):
        p = self.p
        if not self.tiene_bosque():
            p.decir(AJ.frase("frases_sin_parcela"), True)
            return 0.0
        if not isinstance(x, dict):
            return 0.0
        x = producto(x.get("id")) or x
        st = self.st()
        if not isinstance(st.recogidos, dict):
            st.recogidos = {}
        if x["id"] in st.recogidos and int(st.recogidos[x["id"]] or 0) == int(p.dia):
            p.decir(AJ.frase("frases_ya_hoy", producto=x.get("nombre", x["id"])), True)
            return 0.0
        temporada = [str(t) for t in (x.get("temporada") or [])]
        estacion = TM.estacion(p)
        if temporada and estacion not in temporada:
            p.decir(AJ.frase("frases_temporada", producto=x.get("nombre", x["id"]), temporada=", ".join(temporada)), True)
            return 0.0
        coste = float(x.get("coste", 0) or 0)
        if coste > 0 and not p.pagar(coste):
            return 0.0
        kg = float(x.get("kg", 0) or 0)
        if not isinstance(st.brutos, dict):
            st.brutos = {}
        st.brutos[x["id"]] = round(float(st.brutos.get(x["id"], 0) or 0) + kg, 2)
        horas = float(x.get("horas", 0) or 0)
        if horas > 0:
            p.pasar_horas(horas)
        st.recogidos[x["id"]] = int(p.dia)
        self._stat("recogido", int(kg))
        p.decir(AJ.frase("frases_recoger", kilos=kg, producto=x.get("nombre", x["id"]), horas=horas), True)
        return kg

    # ------------------------------------------------------------------ elaborar
    def elaborar(self, r):
        p = self.p
        if not self.si() or not isinstance(r, dict):
            return 0
        r = receta(r.get("id")) or r
        cantidad = float(r.get("kg", 0) or 0)
        hay = self._hay(r["entrada"])
        if hay + 1e-9 < cantidad:
            p.decir(AJ.frase("frases_sin_entrada", entrada=_nombre_entrada(r["entrada"]), cantidad=cantidad, hay=hay), True)
            return 0
        coste = float(r.get("coste", 0) or 0)
        if coste > 0 and not p.pagar(coste):
            return 0
        self._gastar(r["entrada"], cantidad)
        sale = max(1, int(r.get("sale", 1) or 1))
        st = self.st()
        if not isinstance(st.productos, dict):
            st.productos = {}
        st.productos[r["id"]] = int(st.productos.get(r["id"], 0) or 0) + sale
        horas = float(r.get("horas", 0) or 0)
        if horas > 0:
            p.pasar_horas(horas)
        self._stat("elaborado", sale)
        p.decir(AJ.frase("frases_elaborar", salida=str(r.get("nombre", r["id"])), cantidad=cantidad,
                         entrada=_nombre_entrada(r["entrada"])), True)
        return sale

    # ------------------------------------------------------------------ vender
    def _factor(self, clave):
        return 1.0 + random.Random(int(self.p.dia) * 10111 + sum(ord(x) for x in str(clave))).uniform(-1, 1) * AJ("precio_var") / 100.0

    def existencias(self, rid):
        return max(0, int((self.st().productos or {}).get(rid, 0) or 0)) if self.si() else 0

    def valor(self):
        total = 0.0
        for x in PRODUCTOS:
            n = float((self.st().brutos or {}).get(x["id"], 0) or 0)
            if n > 0:
                total += n * float(x.get("precio_kg", 0) or 0) * self._factor(x["id"])
        for r in RECETAS:
            n = self.existencias(r["id"])
            if n > 0:
                total += n * float(r.get("precio", 0) or 0) * self._factor(r["id"])
        return int(round(total))

    def vender(self):
        p = self.p
        if not self.si():
            return 0
        piezas, total = [], 0.0
        for x in PRODUCTOS:
            n = float((self.st().brutos or {}).get(x["id"], 0) or 0)
            if n > 0:
                total += n * float(x.get("precio_kg", 0) or 0) * self._factor(x["id"])
                piezas.append(f"{n:g} kg de {x.get('nombre', x['id'])}")
        for r in RECETAS:
            n = self.existencias(r["id"])
            if n > 0:
                total += n * float(r.get("precio", 0) or 0) * self._factor(r["id"])
                piezas.append(f"{n} × {str(r.get('nombre', r['id']))}")
        if not piezas:
            p.decir(AJ.frase("frases_nada_vender"), True)
            return 0
        st = self.st()
        ids_prod = {x["id"] for x in PRODUCTOS}
        st.brutos = {k: v for k, v in (st.brutos or {}).items() if k not in ids_prod}
        st.productos = {k: v for k, v in (st.productos or {}).items() if receta(k) is None}
        importe = max(1, int(round(total)))
        horas = float(AJ("vender_horas") or 0)
        if horas > 0:
            p.pasar_horas(horas)
        contenido.ingreso(p, "vida", importe)
        p.dar_dinero(importe)
        self._stat("vendido", len(piezas))
        self._stat("euros", importe)
        p.decir(AJ.frase("frases_venta", lista=", ".join(piezas), euros=euros(importe)), True)
        return importe

    # ------------------------------------------------------------------ menú
    def _menu(self):
        p, app = self.p, self.p.app
        m = None

        def hacer(fn, *args):
            res = fn(*args)
            if m is not None:
                m.refrescar(False)
            return res

        def ops():
            res = []
            st = self.st()
            for x in PRODUCTOS:
                nombre = str(x.get("nombre", x["id"]))
                temporada = [str(t) for t in (x.get("temporada") or [])]
                ya = x["id"] in st.recogidos and int(st.recogidos[x["id"]] or 0) == int(p.dia)
                listo = (not temporada or TM.estacion(p) in temporada) and not ya
                etiqueta = tr("Recoger {producto}: {kg} kg").format(producto=nombre, kg=x.get("kg", 0))
                if listo:
                    res.append(Opcion(etiqueta, lambda x=x: hacer(self.recolectar, x), callado=True,
                                      ayuda=tr("Temporada: {temporada}. Tarda {horas} horas y deja el lote en el almacén.").format(
                                          temporada=", ".join(temporada) if temporada else tr("todo el año"), horas=x.get("horas", 0))))
                else:
                    razon = tr("ya recogido hoy") if ya else tr("fuera de temporada")
                    res.append(Opcion(etiqueta + " · " + razon, lambda: None, ayuda=razon))
            for r in RECETAS:
                nombre = str(r.get("nombre", r["id"]))
                entrada = _nombre_entrada(r["entrada"])
                etiqueta = tr("{nombre}: {kg} kg de {entrada}").format(nombre=nombre, kg=r.get("kg", 0), entrada=entrada)
                hay = self._hay(r["entrada"])
                if hay + 1e-9 >= float(r.get("kg", 0) or 0):
                    res.append(Opcion(etiqueta, lambda r=r: hacer(self.elaborar, r), callado=True,
                                      ayuda=tr("Salen {sale} × {unidades}.").format(sale=r.get("sale", 1), unidades=r.get("unidades", ""))))
                else:
                    falta = tr("Te falta {falta} kg de {entrada}.").format(falta=round(float(r.get("kg", 0) or 0) - hay, 2), entrada=entrada)
                    res.append(Opcion(etiqueta + " · " + falta, lambda: None, ayuda=falta))
            if self.valor() > 0:
                res.append(Opcion(tr("Vender lo del bosque: {euros}").format(euros=euros(self.valor())),
                                  lambda: hacer(self.vender), callado=True,
                                  ayuda=tr("La cooperativa compra lo recogido y lo elaborado al precio del día.")))
            res.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a la cooperativa.")))
            return res

        m = Menu(app, tr("Aprovechamientos del bosque: corcho, leña, setas, resina y lo que sale de ellos"), ops)
        app.abrir(m)
        return m

    def opciones_lugar(self, l):
        """En la cooperativa del campo (oficios_jugados.extras), si ya tienes parcela forestal."""
        if not self.tiene_bosque() or l is None or TM.campo_de(l) is None:
            return []
        return [Opcion(tr("Aprovechamientos del bosque"), self._menu,
                       ayuda=tr("Saca corcho, leña, nueces, castañas, setas y resina de tu parcela, y elabora carbón, pellets, tapones, conservas y barricas de roble."))]


def opciones(si_no):
    return [si_no("silvicultura", tr("La silvicultura: aprovechamientos del bosque y sus elaborados"),
                  tr("Con sí, que es lo de serie, con tu parcela forestal puedes sacar corcho, leña, nueces, castañas, setas y resina, "
                     "elaborar carbón, pellets, tapones, conservas y barricas de roble, y venderlo en la cooperativa. Con no, nada de eso."))]