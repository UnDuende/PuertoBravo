"""Los aprovechamientos del bosque: lo que dan tus árboles sin talarlos, lo que se elabora con ello y cómo se cuida el monte.

- Se trabaja desde tu parcela forestal, en la cooperativa del campo (bosque.py): «Aprovechamientos del bosque».
- Cada producto sale de unos árboles concretos y en su estación: el corcho, de los alcornoques en verano; la resina, de
  los pinos en verano; las nueces, de los nogales en otoño; las castañas y las avellanas, de castaños y avellanos en
  otoño; las setas, en otoño, al pie de pinos, robles, castaños y alcornoques; la trufa, en invierno, entre robles y
  avellanos, con el perro trufero de la cooperativa, que se alquila; las piñas, de los pinos en invierno; la leña, de la
  poda de invierno, y el mantillo, de la hoja caída en otoño. Solo cuentan los árboles ya hechos (los que se podrían
  cortar). Cada árbol da sus kilos una vez por temporada y en un día se recoge lo que da de sí una jornada: lo que no se
  recoge antes de que acabe la estación se pierde. Talar un árbol quita lo que daría.
- Con lo recogido se elabora: carbón y pellets con la leña, tapones con el corcho, nueces peladas, castañas pilongas,
  setas desecadas, aguarrás de la resina, piñones de las piñas y barricas con los tablones de roble de la serrería.
- El mantillo se puede echar en tu parcela de cultivo: abona como el estiércol (sanidad_cultivos.abonar).
- Cuidar el monte: en primavera y verano puede entrar una plaga que seca parte de los árboles; tratarlo la evita durante
  un tiempo. Podar y abonar hace que den más. Certificar la gestión hace que lo del bosque y la madera se paguen algo más.
  Contra el fuego ya está desbrozar, en la parcela forestal.
- Opción «Los aprovechamientos del bosque»: normal (con plagas), sin plagas o no. En un servidor, con la vida diaria; lo
  que vendes se justifica con contenido.ingreso(p, "vida", ...).

Los números, los productos y las recetas, en evolucion.json (secciones silvicultura, productos_silvicultura y
recetas_silvicultura), en el editor de mods. Subsistema p.sis.silvicultura; lo tuyo, en j.silvicultura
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

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
MODOS = ("normal", "sin_plagas", "no")

AJ = Ajustes("silvicultura", {
    "precio_var": 8, "vender_horas": 0.5,
    "plaga_pct": 0.6, "plaga_pierde": 10,
    "tratamiento_horas": 3, "tratamiento_precio": 180, "tratamiento_dias": 56,
    "mejora_horas": 4, "mejora_precio": 90, "mejora_dias": 28, "mejora_pct": 20,
    "certificado_horas": 2, "certificado_precio": 400, "certificado_dias": 112, "certificado_pct": 8,
}, {
    "estaciones_plaga": ["primavera", "verano"],
    "sonidos_tratar": ["cultivo_fumigar"], "sonidos_podar": ["frutal_poda"], "sonidos_elaborar": ["saco_cargar"],
    "frases_temporada": [tr("Ahora no es temporada de {producto}: se recoge {cuando}.")],
    "frases_sin_arboles": [tr("En tu parcela no hay árboles hechos que den {producto}.")],
    "frases_ya_hoy": [tr("Por hoy ya has recogido {producto}. Mañana puedes seguir.")],
    "frases_agotado": [tr("Ya has recogido todo lo que tus árboles dan de {producto} esta temporada.")],
    "frases_recoger": [tr("Recoges {kg} kilos de {producto} en tu bosque. Esta temporada quedan unos {quedan} kilos por recoger.")],
    "frases_recoger_fin": [tr("Recoges {kg} kilos de {producto} en tu bosque. Con eso ya no queda más esta temporada.")],
    "frases_sin_entrada": [tr("Para eso hacen falta {kg} kilos de {entrada}, y tienes {hay}.")],
    "frases_elaborar": [tr("Elaboras {sale}: gastas {kg} kilos de {entrada}.")],
    "frases_venta": [tr("La cooperativa te compra lo del bosque: {lista}. Te paga {euros}.")],
    "frases_nada_vender": [tr("No tienes nada del bosque para vender.")],
    "frases_tratamiento": [tr("Tratas el arbolado contra la plaga y los hongos: {euros}. Durante {dias} días la parcela queda protegida.")],
    "frases_mejora": [tr("Podas y abonas los árboles: {euros}. Durante {dias} días darán un {pct} por ciento más.")],
    "frases_certificado": [tr("El técnico certifica que tu bosque se cuida bien: {euros}. Durante {dias} días lo del bosque y la madera se pagan un {pct} por ciento más.")],
    "frases_sigue": [tr("No hace falta todavía: aún le quedan {dias} días.")],
    "frases_plaga": [tr("Ha entrado una plaga en tu parcela forestal: se han secado {n} árboles. Tratar el arbolado evita que vuelva durante un tiempo.")],
    "frases_mantillo": [tr("Te llevas {kg} kilos de mantillo del bosque a tu parcela de cultivo.")],
}, cero=("precio_var", "vender_horas", "plaga_pct", "plaga_pierde", "tratamiento_precio", "mejora_precio", "mejora_pct",
         "certificado_precio", "certificado_pct", "tratamiento_horas", "mejora_horas", "certificado_horas"))

PRODUCTOS = []      # los de los datos, en orden
RECETAS = []        # los de los datos, en orden


def _num(x, k, serie, minimo=0.0):
    try:
        return max(minimo, float(x.get(k, serie)))
    except (TypeError, ValueError):
        return float(serie)


def configurar(datos):
    """Lee los productos y las recetas de los datos, con sus números comprobados (la llama mundo.py)."""
    PRODUCTOS[:] = [{"id": str(x["id"]), "nombre": str(x["nombre"]), "temporada": [str(t) for t in x.get("temporada") or []],
                     "especies": [str(t) for t in x.get("especies") or []], "kg_arbol": _num(x, "kg_arbol", 5),
                     "kg_dia": _num(x, "kg_dia", 50, 0.1), "precio_kg": _num(x, "precio_kg", 1), "horas": _num(x, "horas", 4),
                     "coste": int(_num(x, "coste", 0)), "sonido": str(x.get("sonido") or ""), "abono": bool(x.get("abono"))}
                    for x in datos.get("productos_silvicultura") or [] if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    RECETAS[:] = [{"id": str(x["id"]), "nombre": str(x["nombre"]), "entrada": str(x["entrada"]), "kg": _num(x, "kg", 10, 0.1),
                   "sale": int(_num(x, "sale", 1, 1)), "una": str(x.get("una") or x["nombre"]), "unidades": str(x.get("unidades") or x["nombre"]),
                   "horas": _num(x, "horas", 2), "coste": int(_num(x, "coste", 0)), "precio": _num(x, "precio", 1), "sonido": str(x.get("sonido") or "")}
                  for x in datos.get("recetas_silvicultura") or [] if isinstance(x, dict) and x.get("id") and x.get("nombre") and x.get("entrada")]


def producto(ident):
    return next((x for x in PRODUCTOS if x["id"] == ident), None)


def receta(ident):
    return next((x for x in RECETAS if x["id"] == ident), None)


def modo(p):
    v = p.cfg["silvicultura"]
    return v if v in MODOS else "normal"


def _kg(n):
    """Los kilos como se dicen: enteros, o con una cifra decimal si es poco (la trufa)."""
    n = float(n or 0)
    return str(int(round(n))) if n >= 10 or n == int(n) else str(round(n, 1)).replace(".", ",")


def kilos(kg, cosa):
    """«un kilo de sal», «30 kilos de sal», «0,6 kilos de trufa»."""
    return tr("un kilo de {cosa}").format(cosa=cosa) if _kg(kg) == "1" else tr("{kg} kilos de {cosa}").format(kg=_kg(kg), cosa=cosa)


def unidades(r, n):
    """«un saco de carbón vegetal», «3 bolsas de nueces peladas»."""
    return r["una"] if n == 1 else tr("{n} {unidades}").format(n=n, unidades=r["unidades"])


@registrar
class Silvicultura(Subsistema):
    nombre = "silvicultura"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        return modo(self.p) != "no" and contenido.permite(self.p, "silvicultura")

    def st(self):
        return self.j.silvicultura

    def tiene_bosque(self):
        return self.si() and self.p.sis.bosque.si() and bool(self.j.bosque.parcela)

    def _stat(self, k, n=1):
        self.st().stats[k] = int(self.st().stats.get(k, 0)) + int(n)

    def _avisar(self, texto):
        self.p.sis.movil.notificar(texto)
        self.p.decir(texto)

    # ------------------------------------------------------------------ cuentas
    def inicio_estacion(self):
        """El primer día de la estación de ahora: lo que se recoge se cuenta por temporada."""
        from . import ocio
        _est, dia, _n = ocio.estacion(self.p)
        return int(self.p.dia) - (dia - 1)

    def arboles(self, x):
        """Los árboles hechos de tu parcela que dan ese producto (los de sus especies, o todos si no dice ninguna)."""
        b = self.p.sis.bosque
        ids = x["especies"] or [sp["id"] for sp in b.especies()]
        return sum(int(b.rodal(i).get("adultos", 0)) for i in ids)

    def en_temporada(self, x):
        return not x["temporada"] or TM.estacion(self.p) in x["temporada"]

    def cuando(self, x):
        """«en otoño», «en otoño y en invierno»."""
        partes = [TM.en_estacion(e) for e in x["temporada"]]
        if not partes:
            return tr("todo el año")
        return partes[0] if len(partes) == 1 else tr("{a} y {b}").format(a=", ".join(partes[:-1]), b=partes[-1])

    def _cosecha(self, x):
        """[inicio de la temporada, kilos recogidos en ella, último día que se recogió]."""
        c = self.st().cosecha.get(x["id"])
        if not isinstance(c, list) or len(c) != 3 or int(c[0]) != self.inicio_estacion():
            c = [self.inicio_estacion(), 0.0, -1]
        return c

    def total_temporada(self, x):
        return x["kg_arbol"] * self.arboles(x) * self.factor_mejora()

    def quedan(self, x):
        """Kilos que tus árboles todavía dan esta temporada (cero fuera de ella)."""
        if not self.en_temporada(x):
            return 0.0
        return max(0.0, self.total_temporada(x) - float(self._cosecha(x)[1]))

    def hoy(self, x):
        """Lo que se recogería hoy: una jornada, o lo que quede."""
        return min(x["kg_dia"], self.quedan(x))

    def hay(self, entrada):
        """Lo que tienes de una entrada de receta: un producto del almacén o «tablones:<madera>» de la serrería."""
        if entrada.startswith("tablones:"):
            return self.p.sis.bosque.tablones_de(entrada.split(":", 1)[1])
        return float(self.st().brutos.get(entrada, 0) or 0)

    def nombre_entrada(self, entrada):
        if entrada.startswith("tablones:"):
            sp = self.p.sis.bosque.especie(entrada.split(":", 1)[1])
            return tr("tablones de {madera}").format(madera=sp["madera"] if sp else entrada.split(":", 1)[1])
        x = producto(entrada)
        return x["nombre"] if x else entrada

    def _gastar(self, entrada, kg):
        if entrada.startswith("tablones:"):
            return self.p.sis.bosque.usar_tablones(entrada.split(":", 1)[1], kg)
        st = self.st()
        hay = float(st.brutos.get(entrada, 0) or 0)
        if hay + 1e-9 < kg:
            return False
        st.brutos[entrada] = round(hay - kg, 2)
        if st.brutos[entrada] <= 0.001:
            del st.brutos[entrada]
        return True

    # ------------------------------------------------------------------ cuidar el monte
    def activa(self, clave):
        g = self.st().gestion
        return clave in g and int(self.p.dia) - int(g[clave]) < AJ.entero(clave + "_dias")

    def dias_quedan(self, clave):
        return max(0, AJ.entero(clave + "_dias") - (int(self.p.dia) - int(self.st().gestion.get(clave, -10 ** 6)))) if self.activa(clave) else 0

    def factor_mejora(self):
        return 1.0 + AJ("mejora_pct") / 100.0 if self.si() and self.activa("mejora") else 1.0

    def factor_certificado(self):
        """Lo que se paga de más por lo del bosque y la madera con la gestión certificada (bosque.py lo usa)."""
        return 1.0 + AJ("certificado_pct") / 100.0 if self.si() and self.activa("certificado") else 1.0

    def _gestion(self, clave, frase, sonido, **mas):
        p = self.p
        if not self.tiene_bosque():
            return ""
        if self.activa(clave):
            return AJ.frase("frases_sigue", rng=AZAR, dias=self.dias_quedan(clave))
        coste = AJ.entero(clave + "_precio")
        if coste > 0 and not p.pagar(coste):
            return ""
        self.st().gestion[clave] = int(p.dia)
        self._stat(clave)
        p.pasar_horas(AJ(clave + "_horas"))
        if sonido:
            p.son(sonido, vol=0.6)
        return AJ.frase(frase, rng=AZAR, euros=euros(coste), dias=AJ.entero(clave + "_dias"), **mas)

    def tratar(self):
        return self._gestion("tratamiento", "frases_tratamiento", AJ.sonido("sonidos_tratar", AZAR))

    def podar(self):
        return self._gestion("mejora", "frases_mejora", AJ.sonido("sonidos_podar", AZAR), pct=AJ.entero("mejora_pct"))

    def certificar(self):
        return self._gestion("certificado", "frases_certificado", "sello_documentos", pct=AJ.entero("certificado_pct"))

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        p, st = self.p, self.st()
        if not self.tiene_bosque():
            return
        dia = int(p.dia if dia is None else dia)
        if int(st.ultimo) == dia:
            return
        st.ultimo = dia
        if modo(p) != "normal" or self.activa("tratamiento") or TM.estacion(p) not in AJ.lista("estaciones_plaga"):
            return
        if azar.random() * 100 >= AJ("plaga_pct"):
            return
        b = p.sis.bosque
        n = max(1, int(round(b.arboles_total() * AJ("plaga_pierde") / 100.0)))
        perdidos = b.perder_arboles(n, azar)
        if perdidos:
            self._stat("plaga", perdidos)
            self._avisar(AJ.frase("frases_plaga", rng=azar, n=perdidos))

    # ------------------------------------------------------------------ recoger, elaborar y vender
    def motivo(self, x):
        """Por qué hoy no se puede recoger ese producto, en una frase entera, o vacío si se puede."""
        if not self.en_temporada(x):
            return AJ.frase("frases_temporada", rng=AZAR, producto=x["nombre"], cuando=self.cuando(x))
        if self.arboles(x) <= 0:
            return AJ.frase("frases_sin_arboles", rng=AZAR, producto=x["nombre"])
        if int(self._cosecha(x)[2]) == int(self.p.dia):
            return AJ.frase("frases_ya_hoy", rng=AZAR, producto=x["nombre"])
        if self.quedan(x) <= 0.01:
            return AJ.frase("frases_agotado", rng=AZAR, producto=x["nombre"])
        return ""

    def recoger(self, ident):
        p, st = self.p, self.st()
        x = producto(ident)
        if x is None or not self.tiene_bosque():
            return ""
        no = self.motivo(x)
        if no:
            return no
        if x["coste"] > 0 and not p.pagar(x["coste"]):
            return ""
        kg = round(self.hoy(x), 2)
        c = self._cosecha(x)
        st.cosecha[x["id"]] = [c[0], round(float(c[1]) + kg, 2), int(p.dia)]
        st.brutos[x["id"]] = round(float(st.brutos.get(x["id"], 0) or 0) + kg, 2)
        self._stat("kilos", int(round(kg)))
        p.pasar_horas(x["horas"])
        p.son(x["sonido"] or "hojas_rama", vol=0.6)
        quedan = self.quedan(x)
        if quedan <= 0.01:
            return AJ.frase("frases_recoger_fin", rng=AZAR, kg=_kg(kg), producto=x["nombre"])
        return AJ.frase("frases_recoger", rng=AZAR, kg=_kg(kg), producto=x["nombre"], quedan=_kg(quedan))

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
        if not self._gastar(r["entrada"], r["kg"]):
            return ""
        st.productos[r["id"]] = int(st.productos.get(r["id"], 0) or 0) + r["sale"]
        self._stat("elaborado", r["sale"])
        p.pasar_horas(r["horas"])
        p.son(r["sonido"] or AJ.sonido("sonidos_elaborar", AZAR), vol=0.6)
        return AJ.frase("frases_elaborar", rng=AZAR, sale=unidades(r, r["sale"]), kg=_kg(r["kg"]), entrada=self.nombre_entrada(r["entrada"]))

    def mantillo(self):
        """Lleva el mantillo del almacén a tu parcela de cultivo, como abono. Devuelve la frase."""
        p, st = self.p, self.st()
        x = next((y for y in PRODUCTOS if y["abono"] and float(st.brutos.get(y["id"], 0) or 0) >= 1), None)
        if x is None or not self.si():
            return ""
        usados = p.sis.sanidad_cultivos.abonar(int(st.brutos[x["id"]]), origen="mantillo")
        if usados > 0:
            self._gastar(x["id"], usados)
            return AJ.frase("frases_mantillo", rng=AZAR, kg=usados)
        return ""

    def puede_abonar(self):
        return (self.si() and self.p.sis.sanidad_cultivos.si() and self.p.parcela_tiene()
                and any(y["abono"] and float(self.st().brutos.get(y["id"], 0) or 0) >= 1 for y in PRODUCTOS))

    def precio(self, base, clave):
        var = AJ("precio_var") / 100.0
        r = random.Random("silvicultura:{d}:{c}".format(d=int(self.p.dia), c=clave))
        return float(base) * (1.0 + r.uniform(-var, var)) * self.factor_certificado()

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
            (st.brutos if que == "b" else st.productos).pop(ident, None)
        self._stat("euros", total)
        p.pasar_horas(AJ("vender_horas"))
        total = p.sis.registro_productos.al_vender("bosque", ", ".join(t for t, _v, _k in lineas), total)      # al cuaderno de campo
        if total > 0:
            contenido.ingreso(p, "vida", total)
            p.dar_dinero(total)
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_venta", rng=AZAR, lista=", ".join(t for t, _v, _k in lineas), euros=euros(total))

    def estado_txt(self):
        st = self.st()
        almacen = [kilos(st.brutos[x["id"]], x["nombre"])
                   for x in PRODUCTOS if float(st.brutos.get(x["id"], 0) or 0) > 0]
        almacen += [unidades(r, int(st.productos[r["id"]])) for r in RECETAS if int(st.productos.get(r["id"], 0) or 0) > 0]
        partes = [tr("En el almacén: {lista}").format(lista=", ".join(almacen)) if almacen else tr("El almacén de lo del bosque está vacío")]
        for clave, txt in (("tratamiento", tr("tratada contra la plaga {d} días más")), ("mejora", tr("podada y abonada {d} días más")),
                           ("certificado", tr("con la gestión certificada {d} días más"))):
            if self.activa(clave):
                partes.append(txt.format(d=self.dias_quedan(clave)))
        return ". ".join(partes) + "."

    # ------------------------------------------------------------------ menús
    def opciones_bosque(self):
        """En el menú de tu parcela forestal (bosque.py)."""
        if not self.tiene_bosque():
            return []
        return [Opcion(tr("Aprovechamientos del bosque"), self.menu,
                       ayuda=tr("Lo que dan tus árboles sin talarlos, cada cosa en su estación: corcho, resina, nueces, castañas, avellanas, setas, trufa, "
                                "piñas, leña y mantillo. Aquí también se elabora con ello, se cuida el monte y se vende."))]

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: lo que tienes en el almacén. Se trabaja en la cooperativa."""
        if not self.tiene_bosque() or not (self.st().brutos or self.st().productos):
            return []
        return [Opcion_(lambda: tr("Lo de tu bosque. {estado}").format(estado=self.estado_txt()),
                        ayuda=tr("Se recoge, se elabora y se vende en la cooperativa del campo, en tu parcela forestal."))]

    def menu(self):
        app = self.p.app

        def decir(fn):
            def f():
                t = fn()
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def submenu(titulo, crear):
            def abrir():
                caja = []

                def hacer(fn):
                    def f():
                        t = fn()
                        if t:
                            app.decir(t, True)
                        caja[0].refrescar(False)
                    return f

                def volver():
                    app.cerrar(caja[0])
                    m.refrescar(False)
                caja.append(Menu(app, titulo, lambda: crear(hacer) + [Opcion(tr("Volver"), volver)]))
                app.abrir(caja[0])
            return abrir

        def recoger_ops(hacer):
            out = []
            for x in PRODUCTOS:
                if self.arboles(x) <= 0:
                    continue
                no = self.motivo(x)
                if no:
                    out.append(Opcion(tr("Recoger {producto}: ahora no").format(producto=x["nombre"]), lambda: None, ayuda=no))
                    continue
                txt = tr("Recoger {producto}: hoy unos {kg} kilos").format(producto=x["nombre"], kg=_kg(self.hoy(x)))
                if x["coste"]:
                    txt = tr("Recoger {producto}: hoy unos {kg} kilos, con el perro trufero por {euros}").format(
                        producto=x["nombre"], kg=_kg(self.hoy(x)), euros=euros(x["coste"]))
                out.append(Opcion(txt, hacer(lambda i=x["id"]: self.recoger(i)),
                                  ayuda=tr("Esta temporada tus árboles dan unos {total} kilos y quedan {quedan}. Una jornada recoge {dia} como mucho; "
                                           "lo que no se recoja antes de que acabe la estación se pierde. A la cooperativa se vende a unos {precio} el kilo.").format(
                                      total=_kg(self.total_temporada(x)), quedan=_kg(self.quedan(x)), dia=_kg(x["kg_dia"]), precio=euros(max(1, int(round(x["precio_kg"])))))))
            return out or [Opcion(tr("Tus árboles todavía no dan nada: tienen que estar hechos."), lambda: None,
                                  ayuda=tr("Solo dan los árboles que ya se podrían cortar. Para el corcho hacen falta alcornoques; para las nueces, nogales; "
                                           "para las castañas, castaños; y así cada cosa."))]

        def elaborar_ops(hacer):
            out = []
            for r in RECETAS:
                ayuda = tr("Gasta {kg} kilos de {entrada}; tienes {hay}. Sale {sale}, que en la cooperativa se paga a unos {precio} cada uno.").format(
                    kg=_kg(r["kg"]), entrada=self.nombre_entrada(r["entrada"]), hay=_kg(self.hay(r["entrada"])), sale=unidades(r, r["sale"]),
                    precio=euros(max(1, int(round(r["precio"])))))
                if self.hay(r["entrada"]) + 1e-9 >= r["kg"]:
                    out.append(Opcion(tr("{nombre}: {kg} kilos de {entrada}").format(nombre=r["nombre"], kg=_kg(r["kg"]), entrada=self.nombre_entrada(r["entrada"])),
                                      hacer(lambda i=r["id"]: self.elaborar(i)), ayuda=ayuda))
            return out or [Opcion(tr("Todavía no tienes con qué elaborar nada."), lambda: None,
                                  ayuda=tr("Recoge antes lo del bosque, o lleva troncos de roble a la serrería para las barricas."))]

        def cuidar_ops(hacer):
            out = []
            for clave, txt, fn, ayuda in (
                    ("tratamiento", tr("Tratar el arbolado contra la plaga: {euros}"), self.tratar,
                     tr("En primavera y en verano puede entrar una plaga que seca parte de los árboles. Tratado, durante {dias} días no entra.").format(
                         dias=AJ.entero("tratamiento_dias"))),
                    ("mejora", tr("Podar y abonar los árboles: {euros}"), self.podar,
                     tr("Durante {dias} días los árboles dan un {pct} por ciento más de todo lo que se recoge.").format(
                         dias=AJ.entero("mejora_dias"), pct=AJ.entero("mejora_pct"))),
                    ("certificado", tr("Certificar la gestión del bosque: {euros}"), self.certificar,
                     tr("Durante {dias} días lo del bosque y la madera se pagan un {pct} por ciento más.").format(
                         dias=AJ.entero("certificado_dias"), pct=AJ.entero("certificado_pct")))):
                t = txt.format(euros=euros(AJ.entero(clave + "_precio")))
                if self.activa(clave):
                    t = tr("{que}. Le quedan {d} días").format(que=t, d=self.dias_quedan(clave))
                out.append(Opcion(t, hacer(fn), ayuda=ayuda))
            return out

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Lo que tienes recogido y elaborado, y cómo está cuidado el monte."))]
            lista.append(Opcion(tr("Recoger lo del bosque"), submenu(tr("¿Qué recoges?"), recoger_ops),
                                ayuda=tr("Cada cosa en su estación y de los árboles que la dan. Lleva su jornada.")))
            lista.append(Opcion(tr("Elaborar"), submenu(tr("¿Qué elaboras?"), elaborar_ops),
                                ayuda=tr("Carbón, pellets, tapones, nueces peladas, castañas pilongas, setas desecadas, aguarrás, piñones y barricas de roble.")))
            lista.append(Opcion(tr("Cuidar el monte"), submenu(tr("¿Qué haces en el monte?"), cuidar_ops),
                                ayuda=tr("Tratar contra la plaga, podar y abonar, o certificar la gestión. Contra el fuego, desbroza la parcela.")))
            if self.puede_abonar():
                lista.append(Opcion(tr("Echar el mantillo en tu parcela de cultivo"), decir(self.mantillo),
                                    ayuda=tr("Abona la tierra como el estiércol: sube su fertilidad. Lo que la parcela no admite se queda en el almacén.")))
            v = self.valor()
            if v > 0:
                lista.append(Opcion(lambda: tr("Vender lo del bosque: {euros}").format(euros=euros(self.valor())), decir(self.vender),
                                    ayuda=tr("La cooperativa lo compra todo, lo recogido y lo elaborado, al precio de hoy.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return lista
        m = Menu(app, tr("Aprovechamientos del bosque"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [lista_p("silvicultura", tr("Los aprovechamientos del bosque"),
                    {"normal": tr("normal"), "sin_plagas": tr("sin plagas"), "no": tr("no")},
                    tr("Con tu parcela forestal, lo que dan los árboles sin talarlos, cada cosa en su estación y de los árboles que la dan: corcho de los "
                       "alcornoques y resina de los pinos en verano; nueces, castañas, avellanas, setas y mantillo en otoño; trufa, con el perro trufero, "
                       "piñas y leña de la poda en invierno. Con ello se elabora carbón, pellets, tapones, castañas pilongas, piñones o barricas de roble, "
                       "y todo se vende en la cooperativa. El mantillo abona tu parcela de cultivo. Con normal, que es lo de serie, en primavera y en verano "
                       "puede entrar una plaga que seca parte de los árboles, si no los tratas. Con sin plagas, no la hay. Con no, no hay aprovechamientos. "
                       "En un servidor en línea, si tiene la vida diaria."))]
