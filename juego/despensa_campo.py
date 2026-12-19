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
from . import trabajos_mundo as TM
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
    "envase_precio": 2,           # lo que cuesta cada envase de vidrio o lata
    "nevera_precio": 350,         # la cámara frigorífica de la granja, una sola vez
    "nevera_cap": 40,             # unidades envasadas que caben en la cámara
    "conserva_dias": 60,          # días que aguanta una unidad envasada
    "conserva_extra_pct": 30,     # lo que pagan de más en la cooperativa por lo envasado
    "envasar_horas": 0.5,         # lo que se tarda en envasar una tanda
    "conserva_vender_horas": 0.25,
}, {
    "frases_cesta": ["Llevas a casa {detalle} de la granja. Está en la bolsa; guárdalo en la cocina cuando llegues."],
    "frases_falta_sitio": ["No te cabe más encima: guarda antes la compra en la cocina de tu casa."],
    "frases_no_queda": ["Ya no queda de eso en la granja."],
    "frases_rest": ["El restaurante de {lugar} se queda lo de tu granja: {detalle}. Te paga {euros}."],
    "frases_rest_hecho": ["Hoy ya le has llevado género a {lugar}. Vuelve mañana."],
    "frases_rest_nada": ["Ahora mismo no tienes nada en la granja que interese al restaurante."],
    "frases_nevera_comprada": ["Montas la cámara frigorífica de la granja: {euros} y ya tienes sitio para {cap} envases."],
    "frases_nevera_ya": ["Ya tienes la cámara frigorífica de la granja."],
    "frases_envases_comprados": ["Compras {n} envases de vidrio y lata por {euros}."],
    "frases_sin_envases": ["No te quedan envases: compra más en el menú de envasado."],
    "frases_sin_nevera": ["Primero hace falta la cámara frigorífica de la granja para guardar lo envasado."],
    "frases_nevera_llena": ["La cámara frigorífica está llena: vende conservas o espera a que caduquen."],
    "frases_envasado": ["Envansas {n} × {producto}: aguantarán {dias} días en la cámara."],
    "frases_sin_conservas": ["No tienes conservas en la cámara."],
    "frases_conserva_vendida": ["Vendes en la cooperativa {detalle}. Te pagan {euros}."],
    "frases_conserva_caducada": ["Se han caducado {n} unidades envasadas en la cámara."],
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
            except (AttributeError, KeyError, TypeError):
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

    # ------------------------------------------------------------------ envasado y frío
    def _limpiar_lotes(self, avisar=False):
        p, st = self.p, self.st()
        lotes = [dict(x) for x in (st.lotes or []) if isinstance(x, dict) and x.get("id") and int(x.get("n", 0) or 0) > 0]
        vivos, cad_ = [], 0
        for x in lotes:
            if int(x.get("caduca", 999999) or 999999) < int(p.dia):
                cad_ += int(x.get("n", 0) or 0)
            else:
                vivos.append(x)
        st.lotes = vivos
        if cad_ > 0:
            self._stat("caducadas", cad_)
            if avisar:
                p.decir(AJ.frase("frases_conserva_caducada", n=cad_), True)
        return cad_

    def nevera_comprada(self):
        return bool(self.st().nevera)

    def comprar_nevera(self):
        p, st = self.p, self.st()
        if not self.si():
            return False
        if st.nevera:
            p.decir(AJ.frase("frases_nevera_ya"), True)
            return False
        precio = AJ.entero("nevera_precio")
        if not p.pagar(precio):
            return False
        st.nevera = 1
        self._stat("neveras", 1)
        p.decir(AJ.frase("frases_nevera_comprada", euros=euros(precio), cap=AJ.entero("nevera_cap")), True)
        return True

    def comprar_envases(self, n=5):
        p = self.p
        n = max(1, int(n))
        if not self.si():
            return 0
        precio = AJ.entero("envase_precio") * n
        if not p.pagar(precio):
            return 0
        st = self.st()
        st.envases = int(st.envases or 0) + n
        self._stat("envases", n)
        p.decir(AJ.frase("frases_envases_comprados", n=n, euros=euros(precio)), True)
        return n

    def total_envasado(self):
        self._limpiar_lotes(False)
        return sum(int(x.get("n", 0) or 0) for x in (self.st().lotes or []) if isinstance(x, dict))

    def envasar(self, entrada, maximo=None):
        p, st = self.p, self.st()
        if not self.si() or not self._origen_activo(entrada["origen"]):
            return 0
        if not st.nevera:
            p.decir(AJ.frase("frases_sin_nevera"), True)
            return 0
        hay = self._unidades(entrada)
        if hay <= 0:
            p.decir(AJ.frase("frases_no_queda"), True)
            return 0
        envases = int(st.envases or 0)
        if envases <= 0:
            p.decir(AJ.frase("frases_sin_envases"), True)
            return 0
        libre = max(0, AJ.entero("nevera_cap") - self.total_envasado())
        if libre <= 0:
            p.decir(AJ.frase("frases_nevera_llena"), True)
            return 0
        n = min(hay, envases, libre)
        if maximo is not None:
            n = min(n, int(maximo))
        if n <= 0:
            return 0
        factor = float(entrada.get("kg_por_unidad", 1) or 1)
        sacado = self._sacar(entrada, n * factor)
        hechas = min(n, int(sacado / factor + 1e-9))
        if hechas <= 0:
            return 0
        st.envases = max(0, envases - hechas)
        caduca = int(p.dia) + AJ.entero("conserva_dias")
        lotes = list(st.lotes or [])
        for x in lotes:
            if isinstance(x, dict) and x.get("id") == entrada["id"] and int(x.get("caduca", -1)) == caduca:
                x["n"] = int(x.get("n", 0) or 0) + hechas
                break
        else:
            lotes.append({"id": entrada["id"], "n": hechas, "caduca": caduca})
        st.lotes = lotes
        p.pasar_horas(AJ("envasar_horas"))
        self._stat("envasadas", hechas)
        prod = p.producto(entrada["id"])
        p.decir(AJ.frase("frases_envasado", n=hechas, producto=str(prod.get("nombre", entrada["id"])).lower(),
                         dias=AJ.entero("conserva_dias")), True)
        return hechas

    def conservas(self):
        self._limpiar_lotes(False)
        return [dict(x) for x in (self.st().lotes or []) if isinstance(x, dict) and int(x.get("n", 0) or 0) > 0]

    def vender_conservas(self):
        p = self.p
        if not self.si():
            return 0
        lotes = self.conservas()
        if not lotes:
            p.decir(AJ.frase("frases_sin_conservas"), True)
            return 0
        detalle, base, total_u = [], 0.0, 0
        for x in lotes:
            prod = p.producto(x["id"])
            if prod is None:
                continue
            n = int(x.get("n", 0) or 0)
            total_u += n
            base += n * self._precio(prod)
            detalle.append(f"{n} × {str(prod.get('nombre', x['id'])).lower()}")
        if total_u <= 0:
            p.decir(AJ.frase("frases_sin_conservas"), True)
            return 0
        total = max(1, int(round(base * (1.0 + AJ("conserva_extra_pct") / 100.0))))
        p.pasar_horas(AJ("conserva_vender_horas"))
        contenido.ingreso(p, "vida", total)
        p.dar_dinero(total)
        self.st().lotes = []
        self._stat("conservas_vendidas", total_u)
        p.son("dinero", cat="interfaz")
        p.decir(AJ.frase("frases_conserva_vendida", detalle=", ".join(detalle), euros=euros(total)), True)
        return total

    def _menu_envasado(self, refrescar=None):
        p, app = self.p, self.p.app
        em = None

        def ops():
            self._limpiar_lotes(False)
            st = self.st()
            res = []
            if not st.nevera:
                res.append(Opcion(tr("Montar la cámara frigorífica: {euros}").format(euros=euros(AJ.entero("nevera_precio"))),
                                  lambda: self._compra_nevera(em, refrescar),
                                  ayuda=tr("Cabe {cap} unidades envasadas. Sin ella no se puede guardar lo envasado.").format(cap=AJ.entero("nevera_cap"))))
            else:
                libre = max(0, AJ.entero("nevera_cap") - self.total_envasado())
                res.append(Opcion(tr("Cámara frigorífica: {n} envases libres y {e} envases vacíos").format(
                    n=libre, e=int(st.envases or 0)), ayuda=tr("Cada conserva aguanta {dias} días antes de caducar.").format(dias=AJ.entero("conserva_dias"))))
                for cantidad in (5, 10):
                    res.append(Opcion(tr("Comprar {n} envases: {euros}").format(n=cantidad, euros=euros(AJ.entero("envase_precio") * cantidad)),
                                      lambda cantidad=cantidad: self._compra_envases(em, refrescar, cantidad),
                                      ayuda=tr("Vidrio y lata para envasar lo que cosechas o elaboras en la granja.")))
                for e, hay in self.disponibles():
                    prod = p.producto(e["id"])
                    nombre = str(prod.get("nombre", e["id"])).lower()
                    n_cabe = min(hay, int(st.envases or 0), libre)
                    if n_cabe <= 0:
                        continue
                    res.append(Opcion(tr("Envasar 1: {producto} ({n} disponibles)").format(producto=nombre.title(), n=hay),
                                      lambda e=e: self._envasar_y_refrescar(e, em, refrescar, 1), callado=True,
                                      ayuda=tr("Lo guarda en la cámara {dias} días y luego se vende mejor en la cooperativa.").format(dias=AJ.entero("conserva_dias"))))
                    if n_cabe > 1:
                        res.append(Opcion(tr("Envasar tanda: hasta {n} de {producto}").format(n=n_cabe, producto=nombre),
                                          lambda e=e: self._envasar_y_refrescar(e, em, refrescar, None), callado=True,
                                          ayuda=tr("Gasta los envases y el sitio libre de la cámara.")))
            if self.conservas():
                base = sum(int(x["n"]) * self._precio(p.producto(x["id"])) for x in self.conservas() if p.producto(x["id"]))
                euros_tot = max(1, int(round(base * (1.0 + AJ("conserva_extra_pct") / 100.0))))
                res.append(Opcion(tr("Vender las conservas en la cooperativa: {euros}").format(euros=euros(euros_tot)),
                                  lambda: self._vender_y_refrescar(em, refrescar),
                                  ayuda=tr("Las conservas se venden aquí, en la cooperativa, con un {pct}% más que el género fresco.").format(pct=AJ.entero("conserva_extra_pct"))))
            res.append(Opcion(tr("Volver"), lambda: app.cerrar(em), ayuda=tr("Vuelve al menú de Tu granja.")))
            return res

        em = Menu(app, tr("Envasado y frío de la granja"), ops)
        app.abrir(em)

    def _compra_nevera(self, em, refrescar):
        self.comprar_nevera()
        if em is not None:
            em.refrescar(False)
        if refrescar is not None:
            refrescar()

    def _compra_envases(self, em, refrescar, cantidad):
        self.comprar_envases(cantidad)
        if em is not None:
            em.refrescar(False)
        if refrescar is not None:
            refrescar()

    def _envasar_y_refrescar(self, entrada, em, refrescar, maximo):
        self.envasar(entrada, maximo)
        if em is not None:
            em.refrescar(False)
        if refrescar is not None:
            refrescar()

    def _vender_y_refrescar(self, em, refrescar):
        self.vender_conservas()
        if em is not None:
            em.refrescar(False)
        if refrescar is not None:
            refrescar()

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
                        ayuda=tr("Elige qué te llevas a casa. Lo que cojas va a la bolsa de la compra y lo puedes guardar y cocinar en la cocina de tu casa.")),
                Opcion_(lambda: tr("Envasado y frío de la granja: {n} conservas en la cámara").format(n=self.total_envasado()),
                        lambda: self._menu_envasado(refrescar), callado=True,
                        ayuda=tr("Compra la cámara frigorífica y los envases, envasa lo que cosechas o elaboras y véndelo en la cooperativa con un {pct}% más. Aguanta {dias} días.").format(
                            pct=AJ.entero("conserva_extra_pct"), dias=AJ.entero("conserva_dias")))]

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
        if not self.si():
            return []
        res = []
        if l is not None and getattr(l, "id", None) and TM.campo_de(l) is not None:
            self._limpiar_lotes(True)
            lotes = self.conservas()
            if lotes:
                base = sum(int(x["n"]) * self._precio(p.producto(x["id"])) for x in lotes if p.producto(x["id"]))
                total = max(1, int(round(base * (1.0 + AJ("conserva_extra_pct") / 100.0))))
                n = sum(int(x["n"]) for x in lotes)
                res.append(Opcion(tr("Vender las conservas de la cámara: {n} unidades, {euros}").format(n=n, euros=euros(total)),
                                  lambda: self.vender_conservas(), callado=True,
                                  ayuda=tr("Lo envasado en la granja se paga un {pct}% más que el género fresco.").format(pct=AJ.entero("conserva_extra_pct"))))
        if not self._es_restaurante(l):
            return res
        st = self._poner_al_dia()
        tope = AJ.entero("restaurante_tope")
        quedan = max(0, tope - int(st.rest_hecho or 0))
        cesta = self._cesta_restaurante(quedan) if quedan > 0 else []
        if not cesta:
            if quedan <= 0 and self.disponibles():
                res.append(Opcion(tr("Hoy ya has surtido de género de la granja a {lugar}").format(lugar=l.nombre),
                                  ayuda=tr("Los restaurantes compran una cantidad limitada al día. Vuelve mañana.")))
            return res
        unidades = sum(n for _, _, n, _ in cesta)
        base = sum(n * precio for _, _, n, precio in cesta)
        total = max(1, int(round(base * (1.0 + AJ("restaurante_pct") / 100.0))))
        res.append(Opcion(tr("Vender lo de la granja a {lugar}: {n} unidades, {euros}").format(
                    lugar=l.nombre, n=unidades, euros=euros(total)),
                       lambda: self.vender_restaurante(l), callado=True,
                       ayuda=tr("El restaurante paga un {pct}% más que la tienda por lo que tienes en la granja. "
                                "Hoy quedan {q} unidades de tope.").format(pct=AJ.entero("restaurante_pct"), q=quedan)))
        return res


def opciones(si_no):
    return [si_no("despensa_campo", tr("La despensa del campo: la cesta de la granja y los restaurantes"),
                  tr("Con sí, que es lo de serie, lo que cosechas, ordeñas y elaboras en tu granja lo puedes llevar a casa en la cesta "
                     "para guardarlo en tu cocina y cocinar recetas nuevas, y venderlo a restaurantes, mesones, tabernas, bares y hoteles "
                     "a mejor precio que en la tienda, con un tope de unidades al día. Con no, nada de eso."))]