"""El litoral: marisco, algas, salinas y harina de pescado.

- En la lonja y en la pescadería aparece «El litoral»: cada día se puede sacar un lote de cada producto de temporada
  (almejas, mejillones, algas y agua de mar todo el año; percebes en otoño y en invierno). Lleva sus horas y el lote
  queda en el almacén del litoral.
- Con lo recogido se elaboran alga desecada, sal marina, sal en escamas y harina de pescado. La harina gasta pesca
  fresca (sin veda y sin curar) de tu cesta; es la salida para el pescado que no quieres llevar al ahumadero.
- Lo recogido y lo elaborado se vende en la lonja o en la pescadería desde el mismo menú; el ingreso pasa por
  contenido.ingreso(..., "pesca", ...).
- Opción «El litoral»: sí o no. En un servidor va con la pesca (contenido.py).
- Los números, los productos y las recetas están en evolucion.json (secciones «litoral», «productos_litoral» y
  «recetas_litoral»), con su esquema en el editor. Subsistema p.sis.litoral; estado en j.litoral (estado_litoral.py).
"""
import random

from . import contenido
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("litoral", {
    "precio_var": 8,              # cuánto cambia el precio de un día a otro, por ciento
    "vender_horas": 1.0,          # horas que lleva vender la producción del día
}, {
    "frases_temporada": ["Ahora no es temporada de {producto}: se recoge en {temporada}."],
    "frases_ya_hoy": ["Hoy ya has sacado {producto}. Vuelve mañana."],
    "frases_recoger": ["Sacas {kilos} kilos de {producto} en el litoral. Tarda {horas} horas."],
    "frases_sin_entrada": ["Te falta {entrada}: hacen falta {cantidad} y tienes {hay}."],
    "frases_sin_pescado": ["No tienes pesca fresca para hacer harina de pescado."],
    "frases_elaborar": ["Elaboras {salida}: gastas {cantidad} de {entrada}."],
    "frases_venta": ["Te compran lo del litoral: {lista}. Te pagan {euros}."],
    "frases_nada_vender": ["No tienes nada del litoral para vender."],
})

PRODUCTOS = []      # los de los datos, en orden
RECETAS = []        # las de los datos, en orden


def configurar(datos):
    """Lee los productos y las recetas de los datos (la llama mundo.py)."""
    PRODUCTOS[:] = [x for x in (datos.get("productos_litoral") or []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    RECETAS[:] = [x for x in (datos.get("recetas_litoral") or []) if isinstance(x, dict) and x.get("id") and x.get("entrada")]


def producto(ident):
    return next((x for x in PRODUCTOS if x.get("id") == ident), None)


def receta(ident):
    return next((x for x in RECETAS if x.get("id") == ident), None)


def _nombre_entrada(ident):
    if ident == "pescado":
        return tr("pescado fresco")
    x = producto(ident) or receta(ident)
    return str(x.get("nombre", ident)) if x else str(ident)


def _unidades(r):
    return str(r.get("unidades") or tr("unidades"))


@registrar
class Litoral(Subsistema):
    nombre = "litoral"

    def st(self):
        return self.p.j.litoral

    def si(self):
        return bool(self.p.cfg["litoral"]) and contenido.permite(self.p, "litoral")

    def _stat(self, que, n=1):
        st = self.st()
        if not isinstance(st.stats, dict):
            st.stats = {}
        st.stats[que] = int(st.stats.get(que, 0) or 0) + int(n)

    def sitio(self, l):
        """¿Se trabaja el litoral aquí? En la lonja y en la pescadería."""
        return l is not None and getattr(l, "tipo", None) == "pescaderia"

    def _pescado_fresco(self):
        """Pescado que se puede convertir en harina: fresco, sin veda y sin curar."""
        return [x for x in self.p.j.pescado if isinstance(x, dict) and float(x.get("valor", 0) or 0) > 0
                and not x.get("conservera") and not x.get("veda")]

    def _hay(self, ident):
        st = self.st()
        if ident == "pescado":
            return float(len(self._pescado_fresco()))
        if producto(ident) is not None or receta(ident) is None:
            return float((st.brutos or {}).get(ident, 0) or 0)
        return float((st.productos or {}).get(ident, 0) or 0)

    def _gastar(self, ident, kg):
        kg = float(kg or 0)
        st = self.st()
        if ident == "pescado":
            frescos = sorted(self._pescado_fresco(), key=lambda x: float(x.get("valor", 0) or 0))
            quitar = frescos[:int(round(kg))]
            self.p.j.pescado = [x for x in self.p.j.pescado if all(x is not y for y in quitar)]
            return float(len(quitar))
        if producto(ident) is not None or receta(ident) is None:
            hay = float((st.brutos or {}).get(ident, 0) or 0)
            toma = min(kg, hay)
            if toma > 0:
                st.brutos[ident] = round(hay - toma, 2)
                if st.brutos[ident] <= 0:
                    st.brutos.pop(ident, None)
            return toma
        hay = float((st.productos or {}).get(ident, 0) or 0)
        toma = min(kg, hay)
        if toma > 0:
            st.productos[ident] = int(round(hay - toma))
            if st.productos[ident] <= 0:
                st.productos.pop(ident, None)
        return toma

    # ------------------------------------------------------------------ recoger
    def recolectar(self, x):
        p = self.p
        if not self.si() or not isinstance(x, dict):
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
            if r["entrada"] == "pescado":
                p.decir(AJ.frase("frases_sin_pescado"), True)
            else:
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
            if n > 0 and float(x.get("precio_kg", 0) or 0) > 0:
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
            if n > 0 and float(x.get("precio_kg", 0) or 0) > 0:
                total += n * float(x.get("precio_kg", 0) or 0) * self._factor(x["id"])
                piezas.append(f"{n:g} kg de {x.get('nombre', x['id'])}")
        for r in RECETAS:
            n = self.existencias(r["id"])
            if n > 0:
                total += n * float(r.get("precio", 0) or 0) * self._factor(r["id"])
                piezas.append(f"{n} {_unidades(r)}")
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
        contenido.ingreso(p, "pesca", importe)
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
                etiqueta = tr("Sacar {producto}: {kg} kg").format(producto=nombre, kg=x.get("kg", 0))
                if listo:
                    res.append(Opcion(etiqueta, lambda x=x: hacer(self.recolectar, x), callado=True,
                                      ayuda=tr("Temporada: {temporada}. Tarda {horas} horas y deja el lote en el almacén del litoral.").format(
                                          temporada=", ".join(temporada) if temporada else tr("todo el año"), horas=x.get("horas", 0))))
                else:
                    razon = tr("ya sacado hoy") if ya else tr("fuera de temporada")
                    res.append(Opcion(etiqueta + " · " + razon, lambda: None, ayuda=razon))
            for r in RECETAS:
                nombre = str(r.get("nombre", r["id"]))
                entrada = _nombre_entrada(r["entrada"])
                etiqueta = tr("{nombre}: {kg} de {entrada}").format(nombre=nombre, kg=r.get("kg", 0), entrada=entrada)
                hay = self._hay(r["entrada"])
                if hay + 1e-9 >= float(r.get("kg", 0) or 0):
                    res.append(Opcion(etiqueta, lambda r=r: hacer(self.elaborar, r), callado=True,
                                      ayuda=tr("Salen {sale} {unidades}.").format(sale=r.get("sale", 1), unidades=_unidades(r))))
                else:
                    falta = tr("Te falta {falta} de {entrada}.").format(falta=round(float(r.get("kg", 0) or 0) - hay, 2), entrada=entrada)
                    res.append(Opcion(etiqueta + " · " + falta, lambda: None, ayuda=falta))
            if self.valor() > 0:
                res.append(Opcion(tr("Vender lo del litoral: {euros}").format(euros=euros(self.valor())),
                                  lambda: hacer(self.vender), callado=True,
                                  ayuda=tr("En la lonja y en la pescadería compran lo recogido y lo elaborado al precio del día.")))
            res.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a la pescadería.")))
            return res

        m = Menu(app, tr("El litoral: marisco, algas, salinas y harina de pescado"), ops)
        app.abrir(m)
        return m

    def opciones_lugar(self, l):
        """En la lonja y la pescadería (oficios_jugados.extras)."""
        if not self.si() or not self.sitio(l):
            return []
        return [Opcion(tr("El litoral: marisco, algas, salinas y harina de pescado"), self._menu,
                       ayuda=tr("Saca almejas, mejillones, percebes, algas y agua de mar, y elabora alga desecada, sal marina, sal en escamas y harina de pescado."))]


def opciones(si_no, lista_p, D):
    return [si_no("litoral", tr("El litoral: marisco, algas, sal y harina de pescado"),
                  tr("En la lonja y en la pescadería puedes sacar cada día marisco, algas y agua de mar, y elaborar con ello alga desecada, sal marina, sal en escamas y harina de pescado (esta con pesca fresca que no esté en veda ni curada). "
                     "Con sí, que es lo de serie, tienes el litoral; con no, nada de eso. En un servidor en línea, si tiene la pesca."))]