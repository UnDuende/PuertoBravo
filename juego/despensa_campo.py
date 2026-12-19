"""La despensa del campo: la cosecha, la leche y lo del obrador salen de la granja y entran en tu cocina.

- La cesta de la granja: en el menú de Tu granja (menus_granja.py) eliges qué te llevas a casa. Lo que coges se
  guarda en la bolsa de la compra (j.encima, compra.py) como un lote normal, con su caducidad; al llegar a casa lo
  guardas en la nevera o la despensa y lo cocinas con las recetas de siempre. Los productos y las recetas nuevos
  están en vida.json, así que cualquier cocina equipada los reconoce sin tocar compra.py.
- Al restaurante: en bares, mesones, tabernas, restaurantes, pizzerías y hoteles con cocina puedes venderles una
  parte de lo que tienes en la granja. Pagan un poco más que en la tienda, con un tope diario de unidades.
- En un servidor, con la capacidad «vida» (contenido.py). Números y frases en trabajos_mundo.json (ajuste
  «despensa_campo»), con el editor; la tabla de qué producto sale de cada cosa es «cesta_granja».
Subsistema p.sis.despensa_campo; el estado en j.despensa_campo (estado_despensa_campo.py).
"""
from . import contenido
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("despensa_campo", {
    "coger_horas": 0.25,          # lo que se tarda en llenar la cesta en la granja
    "restaurante_pct": 15,        # cuánto pagan de más que en la tienda
    "restaurante_tope": 12,       # unidades de granja que compran entre todos los locales cada día
    "restaurante_horas": 0.5,     # lo que se tarda en hacer el reparto
}, {
    "frases_cesta": ["Llevas a casa {detalle} de la granja. Está en la bolsa; guárdalo en la cocina cuando llegues."],
    "frases_falta_sitio": ["No te cabe más encima: guarda antes la compra en la cocina de tu casa."],
    "frases_no_queda": ["Ya no queda de eso en la granja."],
    "frases_rest": ["El restaurante de {lugar} se queda lo de tu granja: {detalle}. Te paga {euros}."],
    "frases_rest_hecho": ["Hoy ya le has llevado género a {lugar}. Vuelve mañana."],
    "frases_rest_nada": ["Ahora mismo no tienes nada en la granja que interese al restaurante."],
}, cero=("restaurante_tope",))

TIPOS_RESTAURANTE = ("restaurante", "meson", "mesón", "taberna", "bar", "comida", "pizzeria", "pizzería", "hotel")
CESTA = []


def configurar(datos):
    """Lee la tabla de qué da cada producto de la granja y con qué cantidad (la llama mundo.py)."""
    CESTA[:] = [x for x in (datos.get("cesta_granja") or []) if isinstance(x, dict)
                and x.get("id") and x.get("origen") and x.get("clave")]


@registrar
class DespensaCampo(Subsistema):
    nombre = "despensa_campo"

    def st(self):
        return self.p.j.despensa_campo

    def si(self):
        return bool(self.p.cfg["despensa_campo"]) and contenido.permite(self.p, "despensa_campo")

    # ------------------------------------------------------------------ qué hay y de dónde sale
    def _entradas(self):
        tabla = CESTA or [x for x in (self.p.datos.get("cesta_granja") or []) if isinstance(x, dict)
                          and x.get("id") and x.get("origen") and x.get("clave")]
        return [x for x in tabla if self.p.producto(x["id"]) is not None and float(x.get("kg_por_unidad", 1) or 0) > 0]

    def _origen_activo(self, origen):
        p = self.p
        sub = getattr(p.sis, origen, None)
        if sub is None:
            return False
        if origen == "huerto":
            vale = bool(p.cfg["huerto"]) or bool(p.cfg["frutales"])
            return vale and contenido.permite(p, "huerto")
        f = getattr(sub, "si", None)
        if callable(f):
            try:
                return bool(f())
            except Exception:
                return False
        return bool(p.cfg[origen]) and contenido.permite(p, origen)

    def _existencias(self, entrada):
        p = self.p
        sub = getattr(p.sis, entrada["origen"], None)
        if sub is None or not self._origen_activo(entrada["origen"]):
            return 0.0
        if entrada["origen"] == "ganaderia":
            return float(sub.existencias(entrada["clave"], exacto=True) or 0)
        if hasattr(sub, "existencias_kg"):
            return float(sub.existencias_kg(entrada["clave"]) or 0)
        return float(sub.existencias(entrada["clave"]) or 0)

    def _sacar(self, entrada, cantidad):
        p = self.p
        sub = getattr(p.sis, entrada["origen"], None)
        if sub is None:
            return 0.0
        if entrada["origen"] == "ganaderia":
            return float(sub.quitar(entrada["clave"], cantidad, exacto=True) or 0)
        if hasattr(sub, "quitar_kg"):
            return float(sub.quitar_kg(entrada["clave"], cantidad) or 0)
        return float(sub.quitar(entrada["clave"], cantidad) or 0)

    def _unidades(self, entrada):
        factor = float(entrada.get("kg_por_unidad", 1) or 1)
        return max(0, int(self._existencias(entrada) / factor + 1e-9))

    def disponibles(self):
        """[(entrada, unidades)] de lo que hay ahora en la granja y se puede pasar a la cesta."""
        if not self.si():
            return []
        out = []
        for e in self._entradas():
            n = self._unidades(e)
            if n > 0:
                out.append((e, n))
        return out

    def total_listo(self):
        return sum(n for _, n in self.disponibles())

    def _stat(self, que, n):
        st = self.st()
        if not isinstance(st.stats, dict):
            st.stats = {}
        st.stats[que] = int(st.stats.get(que, 0) or 0) + int(n)

    # ------------------------------------------------------------------ la cesta de la granja
    def llevar(self, entrada, maximo=None):
        p = self.p
        if not self.si():
            return 0
        if not self._origen_activo(entrada["origen"]):
            return 0
        factor = float(entrada.get("kg_por_unidad", 1) or 1)
        hay = self._unidades(entrada)
        if hay <= 0:
            p.decir(AJ.frase("frases_no_queda"), True)
            return 0
        sitio = int(p.encima_cabe() or 0)
        if sitio <= 0:
            p.decir(AJ.frase("frases_falta_sitio"), True)
            return 0
        n = min(hay, sitio)
        if maximo is not None:
            n = min(n, int(maximo))
        if n <= 0:
            return 0
        sacado = self._sacar(entrada, n * factor)
        hechas = min(n, int(sacado / factor + 1e-9))
        if hechas <= 0:
            return 0
        prod = p.producto(entrada["id"])
        p._meter(p.j.encima, p._lote_de(prod, hechas))
        p.pasar_horas(AJ("coger_horas"))
        self._stat("cesta", hechas)
        detalle = f"{hechas} × {str(prod.get('nombre', entrada['id'])).lower()}"
        p.son("cesta", cat="interfaz")
        p.decir(AJ.frase("frases_cesta", detalle=detalle), True)
        return hechas

    def _menu_cesta(self, refrescar=None):
        p, app = self.p, self.p.app
        cm = None
        titulo = tr("La cesta de la granja: lo que te llevas a casa")

        def ops():
            lista = self.disponibles()
            res = []
            sitio = int(p.encima_cabe() or 0)
            for e, hay in lista:
                prod = p.producto(e["id"])
                nombre = str(prod.get("nombre", e["id"])).lower()
                cabe = min(hay, sitio)
                if cabe <= 0:
                    res.append(Opcion(tr("{producto}: {n} en la granja (no te cabe más encima)").format(producto=nombre.title(), n=hay),
                                      ayuda=tr("Guarda antes la compra en la cocina de tu casa.")))
                    continue
                res.append(Opcion(tr("Llevar 1: {producto} ({n} en la granja)").format(producto=nombre.title(), n=hay),
                                  lambda e=e: self._llevar_y_refrescar(e, cm, refrescar, 1), callado=True,
                                  ayuda=tr("Lo guarda en la bolsa de la compra para cocinarlo en casa.")))
                if cabe > 1:
                    res.append(Opcion(tr("Llenar la cesta: hasta {n} de {producto}").format(n=cabe, producto=nombre),
                                      lambda e=e: self._llevar_y_refrescar(e, cm, refrescar, None), callado=True,
                                      ayuda=tr("Lleva todo lo que quepa en la bolsa, hasta {n} unidades.").format(n=cabe)))
            if not res:
                res.append(Opcion(tr("No queda nada de la granja que llevar a casa."),
                                  ayuda=tr("Cosecha, ordeña o elabora algo en Tu granja y vuelve.")))
            res.append(Opcion(tr("Volver"), lambda: app.cerrar(cm), ayuda=tr("Vuelve al menú de Tu granja.")))
            return res

        cm = Menu(app, titulo, ops)
        app.abrir(cm)

    def _llevar_y_refrescar(self, entrada, cm, refrescar, maximo):
        self.llevar(entrada, maximo)
        if cm is not None:
            cm.refrescar(False)
        if refrescar is not None:
            refrescar()

    def opciones_granja(self, Opcion_, refrescar=None):
        if not self.si():
            return []
        total = self.total_listo()
        if total <= 0:
            return []
        return [Opcion_(lambda: tr("La cesta de la granja: {n} cosas listas para llevar a casa").format(n=total),
                        lambda: self._menu_cesta(refrescar), callado=True,
                        ayuda=tr("Elige qué te llevas a casa. Lo que cojas va a la bolsa de la compra y lo puedes guardar y cocinar en la cocina de tu casa."))]

    def opciones_campo(self, Opcion_):
        if not self.si():
            return []
        total = self.total_listo()
        if total <= 0:
            return []
        return [Opcion_(tr("Cesta de la granja: {n} cosas listas para llevar a casa").format(n=total),
                        ayuda=tr("Entra en Tu granja para elegir qué te llevas a casa."))]

    # ------------------------------------------------------------------ al restaurante
    def _es_restaurante(self, l):
        return l is not None and str(getattr(l, "tipo", "") or "").lower() in TIPOS_RESTAURANTE

    def _precio(self, prod):
        return max(0.0, float(prod.get("precio", 0) or 0))

    def _cesta_restaurante(self, tope):
        """Lo que puedes vender hoy, de lo más caro a lo más barato, sin pasarte del tope de unidades."""
        lista = []
        for e, hay in self.disponibles():
            prod = self.p.producto(e["id"])
            lista.append((self._precio(prod), e, prod, hay))
        lista.sort(key=lambda x: (-x[0], x[1]["id"]))
        cesta, quedan = [], max(0, int(tope))
        for precio, e, prod, hay in lista:
            if quedan <= 0:
                break
            n = min(hay, quedan)
            if n <= 0:
                continue
            cesta.append((e, prod, n, precio))
            quedan -= n
        return cesta

    def _poner_al_dia(self):
        st = self.st()
        if int(st.rest_dia) != int(self.p.dia):
            st.rest_dia = int(self.p.dia)
            st.rest_hecho = 0
        return st

    def vender_restaurante(self, l):
        p = self.p
        if not self.si() or not self._es_restaurante(l):
            return 0
        st = self._poner_al_dia()
        tope = AJ.entero("restaurante_tope")
        quedan = max(0, tope - int(st.rest_hecho or 0))
        if quedan <= 0:
            p.decir(AJ.frase("frases_rest_hecho", lugar=l.nombre), True)
            return 0
        cesta = self._cesta_restaurante(quedan)
        if not cesta:
            p.decir(AJ.frase("frases_rest_nada"), True)
            return 0
        detalle, unidades, base = [], 0, 0.0
        for e, prod, n, precio in cesta:
            factor = float(e.get("kg_por_unidad", 1) or 1)
            sacado = self._sacar(e, n * factor)
            hechas = min(n, int(sacado / factor + 1e-9))
            if hechas <= 0:
                continue
            unidades += hechas
            base += hechas * precio
            detalle.append(f"{hechas} × {str(prod.get('nombre', e['id'])).lower()}")
        if unidades <= 0:
            p.decir(AJ.frase("frases_rest_nada"), True)
            return 0
        total = max(1, int(round(base * (1.0 + AJ("restaurante_pct") / 100.0))))
        p.pasar_horas(AJ("restaurante_horas"))
        contenido.ingreso(p, "vida", total)
        p.dar_dinero(total)
        st.rest_hecho = int(st.rest_hecho or 0) + unidades
        self._stat("restaurante", unidades)
        p.son("dinero", cat="interfaz")
        p.decir(AJ.frase("frases_rest", lugar=l.nombre, detalle=", ".join(detalle), euros=euros(total)), True)
        self._refrescar_arriba(p.app)
        return total

    @staticmethod
    def _refrescar_arriba(app):
        m = next((x for x in reversed(app.pila) if isinstance(x, Menu)), None)
        if m is not None:
            m.refrescar(False)

    def opciones_lugar(self, l):
        p = self.p
        if not self.si() or not self._es_restaurante(l):
            return []
        st = self._poner_al_dia()
        tope = AJ.entero("restaurante_tope")
        quedan = max(0, tope - int(st.rest_hecho or 0))
        cesta = self._cesta_restaurante(quedan) if quedan > 0 else []
        if not cesta:
            if quedan <= 0 and self.disponibles():
                return [Opcion(tr("Hoy ya has surtido de género de la granja a {lugar}").format(lugar=l.nombre),
                               ayuda=tr("Los restaurantes compran una cantidad limitada al día. Vuelve mañana."))]
            return []
        unidades = sum(n for _, _, n, _ in cesta)
        base = sum(n * precio for _, _, n, precio in cesta)
        total = max(1, int(round(base * (1.0 + AJ("restaurante_pct") / 100.0))))
        return [Opcion(tr("Vender lo de la granja a {lugar}: {n} unidades, {euros}").format(
                    lugar=l.nombre, n=unidades, euros=euros(total)),
                       lambda: self.vender_restaurante(l), callado=True,
                       ayuda=tr("El restaurante paga un {pct}% más que la tienda por lo que tienes en la granja. "
                                "Hoy quedan {q} unidades de tope.").format(pct=AJ.entero("restaurante_pct"), q=quedan))]


def opciones(si_no):
    return [si_no("despensa_campo", tr("La despensa del campo: la cesta de la granja y los restaurantes"),
                  tr("Con sí, que es lo de serie, lo que cosechas, ordeñas y elaboras en tu granja lo puedes llevar a casa en la cesta "
                     "para guardarlo en tu cocina y cocinar recetas nuevas, y venderlo a restaurantes, mesones, tabernas, bares y hoteles "
                     "a mejor precio que en la tienda, con un tope de unidades al día. Con no, nada de eso."))]