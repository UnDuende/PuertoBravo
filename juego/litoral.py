"""El litoral: el marisqueo a pie con permiso, las algas de la orilla y las eras de la salina.

- Se trabaja desde la lonja (pesca_mas.opciones_lonja), en «El litoral».
- El marisco (almejas, mejillones de roca, ostras y percebes) se saca con el permiso de marisqueo, que se compra en la
  lonja y vale un año del juego. Cada especie tiene su veda (se saca solo en sus estaciones) y su cupo: lo que se puede
  sacar en un día por persona, como en la vida real. Los percebes se arrancan en las rocas batidas por el mar: con la
  opción en normal, a veces un golpe de mar te tira, te hace daño y pierdes lo de ese día.
- Las algas que deja el mar en la orilla se recogen sin permiso, todo el año, y se venden baratas o se secan.
- La salina: en primavera y en verano se alquila una era, se llena de agua de mar y, al cabo de unos días de sol, se
  rastrilla la sal que deja (el agua del mar tiene un tres y medio por ciento), con un poco de flor de sal, que vale más.
  Si llueve no evapora y espera un día más.
- Todo se vende en la lonja, al precio del día. Opción «El litoral»: normal (con golpes de mar), sin riesgos o no. En un
  servidor va con la pesca; lo que vendes se justifica con contenido.ingreso(p, "pesca", ...).

Los números, el marisco y las recetas, en evolucion.json (secciones litoral, productos_litoral y recetas_litoral), en el
editor de mods. Subsistema p.sis.litoral; lo tuyo, en j.litoral (estado_litoral.py).
"""
import random

from . import contenido
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
MODOS = ("normal", "sin_riesgos", "no")

AJ = Ajustes("litoral", {
    "precio_var": 10, "vender_horas": 0.5, "permiso_precio": 60, "permiso_dias": 28,
    "eras": 4, "era_precio": 6, "era_horas": 2, "dias_sal": 3, "sal_kg": 30, "flor_kg": 1, "rastrillar_horas": 2,
    "precio_sal": 0.5, "precio_flor": 9,
}, {
    "estaciones_sal": ["primavera", "verano"],
    "sonidos_llenar": ["salpicadura"], "sonidos_rastrillar": ["palada_mineral"], "sonidos_golpe": ["temporal_ola"],
    "frases_permiso": [tr("Sacas el permiso de marisqueo en la lonja: {euros}. Vale para {dias} días.")],
    "frases_sin_permiso": [tr("Para sacar {producto} hace falta el permiso de marisqueo. Se saca aquí, en la lonja.")],
    "frases_veda": [tr("Ahora {producto} está en veda: se saca {cuando}.")],
    "frases_cupo": [tr("Ya has sacado hoy tu cupo de {producto}. Mañana puedes volver.")],
    "frases_sacar": [tr("Sacas {kg} kilos de {producto}, el cupo de un día.")],
    "frases_golpe": [tr("Un golpe de mar te tira de la roca. Te levantas magullad[o|a] y empapad[o|a], y lo que habías arrancado se lo lleva el agua.")],
    "frases_sin_entrada": [tr("Para eso hacen falta {kg} kilos de {entrada}, y tienes {hay}.")],
    "frases_elaborar": [tr("Elaboras {sale}: gastas {kg} kilos de {entrada}.")],
    "frases_era": [tr("Alquilas una era de la salina por {euros} y la llenas de agua de mar. Si hace sol, en {dias} días podrás rastrillar la sal.")],
    "frases_sin_eras": [tr("Ya tienes todas las eras que se pueden alquilar: {n}.")],
    "frases_no_es_tiempo": [tr("Ahora no es tiempo de salina: el agua solo se evapora bien en primavera y en verano.")],
    "frases_rastrillar": [tr("Rastrillas {n} eras: {sal} kilos de sal y {flor} de flor de sal.")],
    "frases_lluvia": [tr("Ha llovido sobre la salina: tus eras tardarán un día más en dar la sal.")],
    "frases_venta": [tr("En la lonja te compran lo del litoral: {lista}. Te pagan {euros}.")],
    "frases_nada_vender": [tr("No tienes nada del litoral para vender.")],
}, cero=("precio_var", "vender_horas", "permiso_precio", "era_precio", "flor_kg", "precio_flor"))

PRODUCTOS = []      # el marisco y las algas de los datos, en orden
RECETAS = []        # lo que se elabora, de los datos


def _num(x, k, serie, minimo=0.0):
    try:
        return max(minimo, float(x.get(k, serie)))
    except (TypeError, ValueError):
        return float(serie)


def configurar(datos):
    """Lee el marisco y las recetas de los datos, con sus números comprobados (la llama mundo.py)."""
    PRODUCTOS[:] = [{"id": str(x["id"]), "nombre": str(x["nombre"]), "temporada": [str(t) for t in x.get("temporada") or []],
                     "kg": _num(x, "kg", 3, 0.1), "precio_kg": _num(x, "precio_kg", 1), "horas": _num(x, "horas", 3),
                     "permiso": bool(x.get("permiso")), "riesgo_pct": _num(x, "riesgo_pct", 0), "riesgo_salud": _num(x, "riesgo_salud", 0),
                     "sonido": str(x.get("sonido") or "")}
                    for x in datos.get("productos_litoral") or [] if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    RECETAS[:] = [{"id": str(x["id"]), "nombre": str(x["nombre"]), "entrada": str(x["entrada"]), "kg": _num(x, "kg", 10, 0.1),
                   "sale": int(_num(x, "sale", 1, 1)), "una": str(x.get("una") or x["nombre"]), "unidades": str(x.get("unidades") or x["nombre"]),
                   "horas": _num(x, "horas", 2), "coste": int(_num(x, "coste", 0)), "precio": _num(x, "precio", 1), "sonido": str(x.get("sonido") or "")}
                  for x in datos.get("recetas_litoral") or [] if isinstance(x, dict) and x.get("id") and x.get("nombre") and x.get("entrada")]


def producto(ident):
    return next((x for x in PRODUCTOS if x["id"] == ident), None)


def receta(ident):
    return next((x for x in RECETAS if x["id"] == ident), None)


def modo(p):
    v = p.cfg["litoral"]
    return v if v in MODOS else "normal"


def _kg(n):
    n = float(n or 0)
    return str(int(round(n))) if n >= 10 or n == int(n) else str(round(n, 1)).replace(".", ",")


def kilos(kg, cosa):
    """«un kilo de sal», «30 kilos de sal», «0,6 kilos de trufa»."""
    return tr("un kilo de {cosa}").format(cosa=cosa) if _kg(kg) == "1" else tr("{kg} kilos de {cosa}").format(kg=_kg(kg), cosa=cosa)


def unidades(r, n):
    return r["una"] if n == 1 else tr("{n} {unidades}").format(n=n, unidades=r["unidades"])


@registrar
class Litoral(Subsistema):
    nombre = "litoral"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        return modo(self.p) != "no" and contenido.permite(self.p, "litoral")

    def st(self):
        return self.j.litoral

    def _stat(self, k, n=1):
        self.st().stats[k] = int(self.st().stats.get(k, 0)) + int(n)

    # ------------------------------------------------------------------ el permiso y el marisco
    def permiso(self):
        """¿Tienes el permiso de marisqueo en vigor?"""
        return int(self.st().permiso) >= 0 and int(self.p.dia) - int(self.st().permiso) < AJ.entero("permiso_dias")

    def dias_permiso(self):
        return max(0, AJ.entero("permiso_dias") - (int(self.p.dia) - int(self.st().permiso))) if self.permiso() else 0

    def sacar_permiso(self):
        p = self.p
        if not self.si() or self.permiso():
            return ""
        coste = AJ.entero("permiso_precio")
        if coste > 0 and not p.pagar(coste):
            return ""
        self.st().permiso = int(p.dia)
        p.son("sello_documentos", cat="interfaz")
        return AJ.frase("frases_permiso", rng=AZAR, euros=euros(coste), dias=AJ.entero("permiso_dias"))

    def en_temporada(self, x):
        return not x["temporada"] or TM.estacion(self.p) in x["temporada"]

    def cuando(self, x):
        partes = [TM.en_estacion(e) for e in x["temporada"]]
        if not partes:
            return tr("todo el año")
        return partes[0] if len(partes) == 1 else tr("{a} y {b}").format(a=", ".join(partes[:-1]), b=partes[-1])

    def motivo(self, x):
        """Por qué hoy no se puede sacar eso, en una frase entera, o vacío si se puede."""
        if not self.en_temporada(x):
            return AJ.frase("frases_veda", rng=AZAR, producto=x["nombre"], cuando=self.cuando(x))
        if x["permiso"] and not self.permiso():
            return AJ.frase("frases_sin_permiso", rng=AZAR, producto=x["nombre"])
        if int(self.st().sacado.get(x["id"], -1)) == int(self.p.dia):
            return AJ.frase("frases_cupo", rng=AZAR, producto=x["nombre"])
        return ""

    def sacar(self, ident, azar=AZAR):
        p, st = self.p, self.st()
        x = producto(ident)
        if x is None or not self.si():
            return ""
        no = self.motivo(x)
        if no:
            return no
        st.sacado[x["id"]] = int(p.dia)
        p.pasar_horas(x["horas"])
        if modo(p) == "normal" and x["riesgo_pct"] > 0 and azar.random() * 100 < x["riesgo_pct"]:
            p.j.salud = max(10.0, p.j.salud - x["riesgo_salud"])
            self._stat("golpes")
            p.son(AJ.sonido("sonidos_golpe", azar) or "temporal_ola", vol=0.8)
            return AJ.frase("frases_golpe", rng=azar)
        st.brutos[x["id"]] = round(float(st.brutos.get(x["id"], 0) or 0) + x["kg"], 2)
        self._stat("kilos", int(round(x["kg"])))
        p.son(x["sonido"] or "salpicadura", vol=0.6)
        return AJ.frase("frases_sacar", rng=azar, kg=_kg(x["kg"]), producto=x["nombre"])

    # ------------------------------------------------------------------ elaborar
    def hay(self, entrada):
        return float(self.st().brutos.get(entrada, 0) or 0)

    def nombre_entrada(self, entrada):
        x = producto(entrada)
        return x["nombre"] if x else entrada

    def elaborar(self, ident):
        p, st = self.p, self.st()
        r = receta(ident)
        if r is None or not self.si():
            return ""
        hay = self.hay(r["entrada"])
        if hay + 1e-9 < r["kg"]:
            return AJ.frase("frases_sin_entrada", rng=AZAR, kg=_kg(r["kg"]), entrada=self.nombre_entrada(r["entrada"]), hay=_kg(hay))
        if r["coste"] > 0 and not p.pagar(r["coste"]):
            return ""
        st.brutos[r["entrada"]] = round(hay - r["kg"], 2)
        if st.brutos[r["entrada"]] <= 0.001:
            del st.brutos[r["entrada"]]
        st.productos[r["id"]] = int(st.productos.get(r["id"], 0) or 0) + r["sale"]
        p.pasar_horas(r["horas"])
        p.son(r["sonido"] or "saco_cargar", vol=0.6)
        return AJ.frase("frases_elaborar", rng=AZAR, sale=unidades(r, r["sale"]), kg=_kg(r["kg"]), entrada=self.nombre_entrada(r["entrada"]))

    # ------------------------------------------------------------------ la salina
    def tiempo_de_sal(self):
        return TM.estacion(self.p) in AJ.lista("estaciones_sal")

    def eras_listas(self):
        return [d for d in self.st().eras if int(d) <= int(self.p.dia)]

    def llenar_era(self):
        p, st = self.p, self.st()
        if not self.si():
            return ""
        if not self.tiempo_de_sal():
            return AJ.frase("frases_no_es_tiempo", rng=AZAR)
        if len(st.eras) >= AJ.entero("eras"):
            return AJ.frase("frases_sin_eras", rng=AZAR, n=AJ.entero("eras"))
        coste = AJ.entero("era_precio")
        if coste > 0 and not p.pagar(coste):
            return ""
        st.eras.append(int(p.dia) + AJ.entero("dias_sal"))
        p.pasar_horas(AJ("era_horas"))
        p.son(AJ.sonido("sonidos_llenar", AZAR) or "salpicadura", vol=0.6)
        return AJ.frase("frases_era", rng=AZAR, euros=euros(coste), dias=AJ.entero("dias_sal"))

    def rastrillar(self):
        p, st = self.p, self.st()
        listas = self.eras_listas()
        if not self.si() or not listas:
            return ""
        n = len(listas)
        st.eras = [d for d in st.eras if int(d) > int(p.dia)]
        sal, flor = n * AJ("sal_kg"), n * AJ("flor_kg")
        st.sal = round(float(st.sal) + sal, 1)
        st.flor = round(float(st.flor) + flor, 1)
        self._stat("sal", int(sal))
        p.pasar_horas(AJ("rastrillar_horas"))
        p.son(AJ.sonido("sonidos_rastrillar", AZAR) or "palada_mineral", vol=0.6)
        return AJ.frase("frases_rastrillar", rng=AZAR, n=n, sal=_kg(sal), flor=_kg(flor))

    def _al_dia(self, dia=None, azar=AZAR):
        """La lluvia retrasa un día las eras que todavía no han dado la sal."""
        p, st = self.p, self.st()
        if not self.si() or not st.eras or not p.lluvia:
            return
        dia = int(p.dia if dia is None else dia)
        pendientes = [d for d in st.eras if int(d) > dia]
        if pendientes:
            st.eras = [int(d) + 1 if int(d) > dia else int(d) for d in st.eras]
            p.sis.movil.notificar(AJ.frase("frases_lluvia", rng=azar))

    # ------------------------------------------------------------------ vender
    def precio(self, base, clave):
        var = AJ("precio_var") / 100.0
        r = random.Random("litoral:{d}:{c}".format(d=int(self.p.dia), c=clave))
        return float(base) * (1.0 + r.uniform(-var, var)) * contenido.agregado(self.p, "pesca")

    def _lineas_venta(self):
        st, out = self.st(), []
        for x in PRODUCTOS:
            kg = float(st.brutos.get(x["id"], 0) or 0)
            if kg > 0 and x["precio_kg"] > 0:
                out.append((kilos(kg, x["nombre"]), kg * self.precio(x["precio_kg"], x["id"]), ("b", x["id"])))
        for r in RECETAS:
            n = int(st.productos.get(r["id"], 0) or 0)
            if n > 0:
                out.append((unidades(r, n), n * self.precio(r["precio"], r["id"]), ("p", r["id"])))
        if float(st.sal) > 0:
            out.append((kilos(st.sal, tr("sal")), float(st.sal) * self.precio(AJ("precio_sal"), "sal"), ("s", "sal")))
        if float(st.flor) > 0:
            out.append((kilos(st.flor, tr("flor de sal")), float(st.flor) * self.precio(AJ("precio_flor"), "flor"), ("s", "flor")))
        return out

    def valor(self):
        return int(round(sum(v for _t, v, _k in self._lineas_venta())))

    def lista_txt(self):
        """Lo que tienes para vender, dicho cosa a cosa (el cuaderno de campo, registro_productos.py)."""
        return [t for t, _v, _k in self._lineas_venta()]

    def vender(self):
        p, st = self.p, self.st()
        if not self.si():
            return ""
        lineas = self._lineas_venta()
        if not lineas:
            return AJ.frase("frases_nada_vender", rng=AZAR)
        total = int(round(sum(v for _t, v, _k in lineas)))
        for _t, _v, (que, ident) in lineas:
            if que == "s":
                setattr(st, ident, 0.0)
            else:
                (st.brutos if que == "b" else st.productos).pop(ident, None)
        self._stat("euros", total)
        p.pasar_horas(AJ("vender_horas"))
        total = p.sis.registro_productos.al_vender("litoral", ", ".join(t for t, _v, _k in lineas), total)      # al cuaderno de campo
        if total > 0:
            contenido.ingreso(p, "pesca", total)
            p.dar_dinero(total)
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_venta", rng=AZAR, lista=", ".join(t for t, _v, _k in lineas), euros=euros(total))

    def estado_txt(self):
        st = self.st()
        partes = [tr("Permiso de marisqueo: {d} días más").format(d=self.dias_permiso()) if self.permiso() else tr("Sin permiso de marisqueo")]
        guardado = [kilos(st.brutos[x["id"]], x["nombre"]) for x in PRODUCTOS if float(st.brutos.get(x["id"], 0) or 0) > 0]
        guardado += [unidades(r, int(st.productos[r["id"]])) for r in RECETAS if int(st.productos.get(r["id"], 0) or 0) > 0]
        if float(st.sal) > 0:
            guardado.append(kilos(st.sal, tr("sal")))
        if float(st.flor) > 0:
            guardado.append(kilos(st.flor, tr("flor de sal")))
        if guardado:
            partes.append(tr("Tienes: {lista}").format(lista=", ".join(guardado)))
        if st.eras:
            listas = len(self.eras_listas())
            partes.append(tr("Eras en la salina: {n}, {l} listas para rastrillar").format(n=len(st.eras), l=listas))
        return ". ".join(partes) + "."

    # ------------------------------------------------------------------ menús
    def opciones_lonja(self, refrescar=None):
        """En la lonja (pesca_mas.opciones_lonja)."""
        if not self.si():
            return []
        return [Opcion(tr("El litoral: marisqueo, algas y salina"), lambda: self.menu(refrescar),
                       ayuda=tr("Con el permiso de marisqueo, almejas, mejillones, ostras y percebes, cada uno en su temporada y con su cupo diario; "
                                "las algas de la orilla, sin permiso; y las eras de la salina en primavera y en verano. Todo se vende aquí."))]

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: cómo va lo tuyo del litoral. Se trabaja en la lonja."""
        st = self.st()
        if not self.si() or not (self.permiso() or st.eras or st.brutos or st.productos or float(st.sal) > 0):
            return []
        return [Opcion_(lambda: tr("El litoral. {estado}").format(estado=self.estado_txt()),
                        ayuda=tr("Se marisca, se trabaja la salina y se vende en la lonja."))]

    def menu(self, refrescar=None):
        p, st, app = self.p, self.st(), self.p.app

        def decir(fn):
            def f():
                t = fn()
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def cerrar():
            app.cerrar(m)
            if refrescar:
                refrescar()

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Tu permiso, lo que tienes para vender y cómo van tus eras de la salina."))]
            if not self.permiso():
                lista.append(Opcion(tr("Sacar el permiso de marisqueo: {euros}, para {d} días").format(euros=euros(AJ.entero("permiso_precio")), d=AJ.entero("permiso_dias")),
                                    decir(self.sacar_permiso), ayuda=tr("Sin él no se puede sacar marisco. Las algas de la orilla no lo necesitan.")))
            for x in PRODUCTOS:
                no = self.motivo(x)
                if no:
                    lista.append(Opcion(tr("Sacar {producto}: ahora no").format(producto=x["nombre"]), lambda: None, ayuda=no))
                    continue
                ayuda = tr("El cupo de un día son {kg} kilos y lleva unas {h} horas. En la lonja se paga a unos {precio} el kilo. Temporada: {cuando}.").format(
                    kg=_kg(x["kg"]), h=_kg(x["horas"]), precio=euros(max(1, int(round(x["precio_kg"])))), cuando=self.cuando(x))
                if x["riesgo_pct"] > 0 and modo(p) == "normal":
                    ayuda += " " + tr("Se arrancan en rocas batidas por el mar: a veces un golpe de mar te tira y pierdes lo de ese día.")
                lista.append(Opcion(tr("Sacar {producto}: {kg} kilos").format(producto=x["nombre"], kg=_kg(x["kg"])), decir(lambda i=x["id"]: self.sacar(i)), ayuda=ayuda))
            for r in RECETAS:
                if self.hay(r["entrada"]) + 1e-9 >= r["kg"]:
                    lista.append(Opcion(tr("{nombre}: {kg} kilos de {entrada}").format(nombre=r["nombre"], kg=_kg(r["kg"]), entrada=self.nombre_entrada(r["entrada"])),
                                        decir(lambda i=r["id"]: self.elaborar(i)),
                                        ayuda=tr("Sale {sale}, que en la lonja se paga a unos {precio} cada uno.").format(sale=unidades(r, r["sale"]), precio=euros(max(1, int(round(r["precio"])))))))
            if self.tiempo_de_sal() and len(st.eras) < AJ.entero("eras"):
                lista.append(Opcion(tr("Alquilar y llenar una era de la salina: {euros}").format(euros=euros(AJ.entero("era_precio"))), decir(self.llenar_era),
                                    ayuda=tr("En {d} días de sol el agua se evapora y deja unos {sal} kilos de sal y {flor} de flor de sal. Caben {n} eras a la vez.").format(
                                        d=AJ.entero("dias_sal"), sal=_kg(AJ("sal_kg")), flor=_kg(AJ("flor_kg")), n=AJ.entero("eras"))))
            if self.eras_listas():
                lista.append(Opcion(lambda: tr("Rastrillar la sal de {n} eras").format(n=len(self.eras_listas())), decir(self.rastrillar),
                                    ayuda=tr("Recoges la sal y la flor de sal, y la era queda libre.")))
            if self.valor() > 0:
                lista.append(Opcion(lambda: tr("Vender lo del litoral: {euros}").format(euros=euros(self.valor())), decir(self.vender),
                                    ayuda=tr("La lonja lo compra todo al precio de hoy.")))
            lista.append(Opcion(tr("Volver"), cerrar))
            return lista
        m = Menu(app, tr("El litoral"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [lista_p("litoral", tr("El litoral"),
                    {"normal": tr("normal"), "sin_riesgos": tr("sin riesgos"), "no": tr("no")},
                    tr("En la lonja: con el permiso de marisqueo, que vale un año del juego, sacas almejas, mejillones de roca, ostras y percebes, cada uno en "
                       "su temporada y con su cupo de un día; recoges las algas de la orilla sin permiso; y en primavera y en verano alquilas eras de la salina, "
                       "que al cabo de unos días de sol dan sal y un poco de flor de sal. Todo se vende en la lonja. Con normal, que es lo de serie, al arrancar "
                       "percebes a veces un golpe de mar te tira y te hace daño. Con sin riesgos, no. Con no, no hay litoral. En un servidor en línea, si tiene la pesca."))]
