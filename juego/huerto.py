"""El huerto y los frutales de tu granja de Villaseca.

No es la parcela de la cooperativa (trabajos_mundo.py), que es una tierra alquilada de cultivo extensivo (trigo, girasol,
melones...): el huerto es tuyo, va con la granja (mundo_vida.py) y es de lo pequeño.

- Los bancales: hortalizas de ciclo corto (lechugas, rábanos, espinacas, judías verdes...) y plantas medicinales
  (manzanilla, tomillo, caléndula...), cada bancal con la suya. Las medicinales van al obrador (agroindustria.py), que hace
  infusiones, jarabes, pomadas y el remedio de hierbas para el ganado (ganaderia.remedio).
  Crecen con las mismas reglas que la parcela (cultivo.py): se riegan y se escardan (aquí, todo el huerto a la vez), la
  lluvia riega, el verano seca, fuera de su estación sufren y, listas, hay unos días para cogerlas. La granja trae unos
  bancales y se pueden hacer más.
- El invernadero cubre unos bancales: dentro se siembra cualquier hortaliza en cualquier estación, la lluvia no riega y
  la tierra se seca menos. El riego por goteo hace que se sequen todos más despacio. Un jornalero, por su jornal de cada
  día, riega y escarda por las mañanas; si no le puedes pagar, se va.
- Los frutales, olivos y viñas: se plantan por filas de plantones ya formados y empiezan a dar al cabo de un tiempo. Dan
  una cosecha al año, en su estación: si no la recoges, ese año se pierde. Podarlos en invierno da más al año siguiente.
- Lo cosechado se guarda en la granja: se vende en la cooperativa o va al obrador (agroindustria.py, que lo pide con
  existencias() y quitar()).

Las hortalizas y los frutales están en trabajos_mundo.json (secciones hortalizas y frutales), con su nombre y sus números,
editables en el editor; los números y las frases, en la sección huerto. Opciones «El huerto de la granja» y «Los
frutales de la granja» (El campo, la caza y la pesca). En un servidor, en la capacidad «vida», como la granja. Subsistema
p.sis.huerto; el estado en j.huerto (estado_campo.py). Su menú sale en el de tu granja (menus_granja.py).
"""
import random

from . import contenido, cultivo, ocio
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("huerto", {
    "bancales_serie": 4, "bancales_max": 10, "bancal_precio": 150, "invernadero_precio": 2500, "invernadero_bancales": 4,
    "goteo_precio": 400, "goteo_pct": 40, "jornal_dia": 20, "cuidar_horas": 1, "sembrar_horas": 0.5, "coger_horas": 0.5,
    "agua_dia": 30, "agua_verano": 45, "agua_invernadero": 15, "lluvia": 40, "hierba_dia": 10, "dano_seca": 15, "dano_hierba": 8,
    "dano_fuera": 20, "mejora": 5, "pasada_dias": 3, "dano_pasada": 20, "precio_var": 15,
    "fila": 10, "frutales_max": 60, "plantar_horas_fila": 2, "coger_horas_arbol": 0.15, "podar_horas_arbol": 0.1, "poda_pct": 25,
}, {
    "sonidos_podar": ["frutal_poda"],
    "frases_sembrar": [tr("Siembras {cultivo} en el bancal {n}. Estarán para coger en unos {dias} días, si los riegas y los escardas.")],
    "frases_cuidar": [tr("Riegas el huerto con la manguera y quitas las malas hierbas de los bancales. Huele a tierra mojada.")],
    "frases_coger": [tr("Coges {kg} kilos de {cultivo} del bancal {n}.")],
    "frases_lista": [tr("En tu huerto hay {cultivo} para coger. No dejes que se pasen.")],
    "frases_pasada": [tr("Se te están pasando {cultivo} en el huerto: espigan y se echan a perder.")],
    "frases_perdida": [tr("Se te ha secado un bancal del huerto: {cultivo} perdidos.")],
    "frases_invernadero": [tr("Montan el invernadero sobre {n} bancales: arcos de acero y plástico. Dentro hace otro clima.")],
    "frases_bancal": [tr("Levantas un bancal nuevo con tablas y tierra buena. Ya tienes {n}.")],
    "frases_goteo": [tr("Tiendes las gomas del riego por goteo por todos los bancales: la tierra se secará más despacio.")],
    "frases_jornalero": [tr("Contratas a un jornalero del pueblo por {euros} al día: regará y escardará el huerto cada mañana.")],
    "frases_jornalero_fuera": [tr("Despides al jornalero del huerto.")],
    "frases_jornalero_impagado": [tr("Hoy no has podido pagar al jornalero del huerto: deja la azada y se va.")],
    "frases_plantar": [tr("Plantas una fila de {n} {arboles}. Darán su primera cosecha en unos {dias} días, en su estación.")],
    "frases_frutales_listos": [tr("Tus {arboles} de la granja tienen la cosecha lista. Si no la recoges esta estación, este año se pierde.")],
    "frases_coger_frutales": [tr("Recoges la cosecha de tus {n} {arboles}: {kg} kilos de {fruto}.")],
    "frases_podar": [tr("Podas tus {n} {arboles}: fuera las ramas secas y los chupones. El año que viene darán más.")],
    "frases_venta": [tr("La cooperativa te compra la cosecha de la granja: {detalle}. Te pagan {euros}.")],
}, cero=("precio_var", "goteo_pct", "poda_pct", "jornal_dia", "dano_pasada", "mejora"))

# Los nombres de serie que son una palabra en minúscula: así entran en el catálogo de traducciones (las frases de los datos
# entran solas), y los datos salen traducidos al cargarlos, como los cultivos de la parcela (trabajos_mundo.CULTIVOS_SERIE).
NOMBRES_SERIE = (tr("lechugas"), tr("rábanos"), tr("espinacas"), tr("acelgas"), tr("zanahorias"), tr("calabacines"), tr("pimientos"), tr("fresas"),
                 tr("olivos"), tr("cepas"), tr("manzanos"), tr("cerezos"), tr("melocotoneros"), tr("higueras"), tr("almendros"),
                 tr("aceituna"), tr("uva"), tr("manzanas"), tr("cerezas"), tr("melocotones"), tr("higos"), tr("almendras"),
                 tr("manzanilla"), tr("menta"), tr("tomillo"), tr("salvia"), tr("romero"), tr("lavanda"), tr("caléndula"), tr("valeriana"), tr("hinojo"),
                 tr("ortiga"))
HORTALIZAS = []     # las de los datos: lo que se siembra en los bancales
FRUTALES = []       # los de los datos: frutales, olivos y viñas


def configurar(datos):
    HORTALIZAS[:] = [h for h in datos.get("hortalizas", []) if isinstance(h, dict) and h.get("id") and h.get("nombre")]
    FRUTALES[:] = [f for f in datos.get("frutales", []) if isinstance(f, dict) and f.get("id") and f.get("arboles") and f.get("fruto")]


def hortaliza(ident):
    return next((h for h in HORTALIZAS if h["id"] == ident), None)


def frutal(ident):
    return next((f for f in FRUTALES if f["id"] == ident), None)


def producto(ident):
    """Lo que se guarda en la granja: una hortaliza (por su identificador) o el fruto de un frutal (por el suyo). Devuelve
    {"nombre", "precio_kg", "grupo"} o None."""
    h = hortaliza(ident)
    if h is not None:
        return {"nombre": h["nombre"], "precio_kg": cultivo.num(h, "precio_kg", 1.0), "grupo": h.get("grupo", "")}
    f = next((f for f in FRUTALES if f["fruto"] == ident), None)
    if f is not None:
        return {"nombre": f.get("nombre", ident), "precio_kg": cultivo.num(f, "precio_kg", 1.0), "grupo": f.get("grupo", "")}
    return None


def nombre_producto(ident):
    pr = producto(ident)
    return pr["nombre"] if pr else str(ident)


@registrar
class Huerto(Subsistema):
    nombre = "huerto"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.huerto

    def granja(self):
        return bool(self.p.cfg["granja"]) and bool(self.j.mundo_vida.granja) and contenido.permite(self.p, "huerto")

    def si(self):
        return bool(self.p.cfg["huerto"]) and self.granja()

    def si_frutales(self):
        return bool(self.p.cfg["frutales"]) and self.granja()

    def _stat(self, k, n=1):
        if not isinstance(self.st.stats, dict):
            self.st.stats = {}
        self.st.stats[k] = int(self.st.stats.get(k, 0) or 0) + int(n)

    def anio(self, dia=None):
        _, _, n = ocio.estacion(self.p)
        return ((int(self.p.dia if dia is None else dia)) - 1) // max(1, n * 4)

    # ------------------------------------------------------------------ los bancales
    def bancales(self):
        st = self.st
        if not isinstance(st.bancales, list):
            st.bancales = []
        n = max(0, AJ.entero("bancales_serie") + int(st.extra or 0))
        while len(st.bancales) < n:
            st.bancales.append({"cultivo": None})
        for i, b in enumerate(st.bancales):
            b["invernadero"] = i < int(st.invernadero or 0)
        return st.bancales

    def _numeros(self, invernadero):
        goteo = 1.0 - (AJ("goteo_pct") / 100.0 if self.st.goteo else 0.0)
        return {"agua_dia": (AJ("agua_invernadero") if invernadero else AJ("agua_dia")) * goteo, "agua_verano": AJ("agua_verano") * goteo,
                "lluvia": AJ("lluvia"), "hierba_dia": AJ("hierba_dia"), "dano_seca": AJ("dano_seca"), "dano_hierba": AJ("dano_hierba"),
                "dano_fuera": AJ("dano_fuera"), "mejora": AJ("mejora"), "pasada_dias": AJ.entero("pasada_dias"), "dano_pasada": AJ("dano_pasada")}

    def se_puede_sembrar(self, h, b):
        return bool(b.get("invernadero")) or TM.estacion(self.p) in (h.get("siembra") or [])

    def sembrar(self, i, h):
        p = self.p
        b = self.bancales()[i]
        if b.get("cultivo"):
            return p.decir(tr("Ese bancal ya está sembrado."), True)
        if not self.se_puede_sembrar(h, b):
            return p.decir(tr("No es tiempo de sembrar {cultivo} al aire libre. Bajo el invernadero, sí.").format(cultivo=h["nombre"]), True)
        if not p.pagar(int(cultivo.num(h, "semilla", 5))):
            return None
        inv = b.get("invernadero")
        b.clear()
        b.update(cultivo=h["id"], siembra=int(p.dia), agua=100.0, hierba=0.0, salud=100.0, lista_dicha=False, invernadero=inv)
        p.pasar_horas(AJ("sembrar_horas"))
        p.son("hojas_rama", cat="interfaz", vol=0.5)
        p.decir(AJ.frase("frases_sembrar", cultivo=h["nombre"], n=i + 1, dias=cultivo.dias(h)), True)

    def cuidar(self):
        p = self.p
        sembrados = [b for b in self.bancales() if b.get("cultivo")]
        if not sembrados:
            return p.decir(tr("No hay nada sembrado en el huerto."), True)
        for b in sembrados:
            b["agua"], b["hierba"] = 100.0, 0.0
        p.pasar_horas(AJ("cuidar_horas"))
        p.son("riego", cat="interfaz")
        p.decir(AJ.frase("frases_cuidar"), True)

    def coger(self, i):
        p = self.p
        b = self.bancales()[i]
        h = hortaliza(b.get("cultivo"))
        if h is None or not cultivo.lista(b, h, p.dia):
            return p.decir(tr("Ese bancal todavía no tiene nada que coger."), True)
        kg = cultivo.kilos(h, b.get("salud", 100), tope=100.0)
        if not b.get("invernadero"):                            # al aire libre lo polinizan tus abejas (apicultura.py)
            kg = int(kg * p.sis.apicultura.factor_polinizacion(h))
        self._guardar(h["id"], kg)
        inv = b.get("invernadero")
        b.clear()
        b.update(cultivo=None, invernadero=inv)
        self._stat("kilos_huerto", kg)
        p.pasar_horas(AJ("coger_horas"))
        p.son("cesta", cat="interfaz")
        p.decir(AJ.frase("frases_coger", kg=kg, cultivo=h["nombre"], n=i + 1), True)

    def _guardar(self, ident, kg):
        if not isinstance(self.st.cosecha, dict):
            self.st.cosecha = {}
        self.st.cosecha[ident] = int(self.st.cosecha.get(ident, 0) or 0) + int(kg)

    # ------------------------------------------------------------------ mejoras y jornalero
    def comprar_bancal(self):
        p, st = self.p, self.st
        if len(self.bancales()) >= AJ.entero("bancales_max"):
            return p.decir(tr("En el huerto no caben más bancales."), True)
        if not p.pagar(AJ.entero("bancal_precio")):
            return None
        st.extra = int(st.extra or 0) + 1
        p.son("martillo", cat="interfaz")
        p.decir(AJ.frase("frases_bancal", n=len(self.bancales())), True)

    def comprar_invernadero(self):
        p, st = self.p, self.st
        if int(st.invernadero or 0):
            return p.decir(tr("Ya tienes invernadero."), True)
        if not p.pagar(AJ.entero("invernadero_precio")):
            return None
        st.invernadero = AJ.entero("invernadero_bancales")
        self.bancales()
        p.son("martillo", cat="interfaz")
        p.decir(AJ.frase("frases_invernadero", n=min(len(self.bancales()), st.invernadero)), True)

    def comprar_goteo(self):
        p = self.p
        if self.st.goteo:
            return p.decir(tr("Ya tienes riego por goteo."), True)
        if not p.pagar(AJ.entero("goteo_precio")):
            return None
        self.st.goteo = True
        p.son("riego", cat="interfaz", vol=0.5)
        p.decir(AJ.frase("frases_goteo"), True)

    def jornalero(self):
        st = self.st
        st.jornalero = not st.jornalero
        self.p.decir(AJ.frase("frases_jornalero", euros=euros(AJ.entero("jornal_dia"))) if st.jornalero else AJ.frase("frases_jornalero_fuera"), True)

    # ------------------------------------------------------------------ los frutales
    def frutales(self):
        if not isinstance(self.st.frutales, dict):
            self.st.frutales = {}
        return self.st.frutales

    def total_arboles(self):
        return sum(int(x.get("n", 0) or 0) for x in self.frutales().values())

    def da_desde(self, f, x):
        """El primer día en que unos frutales dan cosecha."""
        return int(x.get("plantado", 0)) + int(cultivo.num(f, "dias", 28))

    def listos(self, f, x):
        """¿Tienen ahora la cosecha del año para recoger?"""
        return (int(x.get("n", 0) or 0) > 0 and self.p.dia >= self.da_desde(f, x) and TM.estacion(self.p) in (f.get("cosecha") or [])
                and int(x.get("cosechado", -1)) != self.anio())

    def plantar(self, f):
        p = self.p
        n = AJ.entero("fila")
        if self.total_arboles() + n > AJ.entero("frutales_max"):
            return p.decir(tr("En la granja no caben más frutales: como mucho, {n}.").format(n=AJ.entero("frutales_max")), True)
        if not p.pagar(n * int(cultivo.num(f, "precio", 10))):
            return None
        x = self.frutales().setdefault(f["id"], {"n": 0, "plantado": int(p.dia), "cosechado": -1, "podado": -1})
        if int(x.get("n", 0) or 0) == 0:
            x["plantado"] = int(p.dia)
        x["n"] = int(x.get("n", 0) or 0) + n
        p.pasar_horas(AJ("plantar_horas_fila"))
        p.son("hojas_rama", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_plantar", n=n, arboles=f["arboles"], dias=max(0, self.da_desde(f, x) - int(p.dia))), True)

    def coger_frutales(self, f):
        p = self.p
        x = self.frutales().get(f["id"]) or {}
        if not self.listos(f, x):
            return p.decir(tr("Tus {arboles} no tienen ahora cosecha que recoger.").format(arboles=f["arboles"]), True)
        n = int(x["n"])
        poda = 1.0 + (AJ("poda_pct") / 100.0 if int(x.get("podado", -1)) == self.anio() else 0.0)
        kg = int(n * cultivo.num(f, "kg", 10) * poda * random.Random(int(p.dia) * 31 + n).uniform(0.9, 1.1))
        if int(x.get("comido_anio", -1)) == self.anio():        # lo que se han comido los jabalíes este año
            kg = int(kg * max(0.0, 100.0 - float(x.get("comido", 0) or 0)) / 100.0)
        kg = int(kg * p.sis.agua_campo.factor_frutal(x))      # lo que se han llevado la helada y el granizo desde la última cosecha
        kg = int(kg * p.sis.apicultura.factor_polinizacion(f))      # lo que han polinizado tus abejas en la floración (apicultura.py)
        x.pop("tiempo", None)
        x["cosechado"] = self.anio()
        self._guardar(f["fruto"], kg)
        self._stat("kilos_frutales", kg)
        p.pasar_horas(n * AJ("coger_horas_arbol"))
        p.son("tijera_vendimia", cat="interfaz")
        p.decir(AJ.frase("frases_coger_frutales", n=n, arboles=f["arboles"], kg=kg, fruto=nombre_producto(f["fruto"])), True)

    def al_aire(self):
        """¿Hay algo que puedan estropear los animales del monte: un bancal sembrado fuera del invernadero o fruta madura?"""
        return ((self.si() and any(hortaliza(b.get("cultivo")) is not None and not b.get("invernadero") for b in self.bancales()))
                or (self.si_frutales() and any(self.listos(f, self.frutales()[f["id"]]) for f in FRUTALES if f["id"] in self.frutales())))

    def danar_monte(self, pct):
        """Los animales del monte (los jabalíes, campo_conflictos.py) entran en la granja: estropean los bancales al aire libre
        (el invernadero los protege) y se comen ese tanto por ciento de la fruta que espera en los árboles. Devuelve los nombres
        de lo dañado, sin repetir."""
        out = []
        if self.si():
            for b in self.bancales():
                h = hortaliza(b.get("cultivo"))
                if h is None or b.get("invernadero"):
                    continue
                if cultivo.danar(b, pct):
                    b.clear()
                    b.update(cultivo=None, invernadero=False)
                if h["nombre"] not in out:
                    out.append(h["nombre"])
        if self.si_frutales():
            for f in FRUTALES:
                x = self.frutales().get(f["id"])
                if x and self.listos(f, x):
                    x["comido"] = min(100.0, (float(x.get("comido", 0) or 0) if int(x.get("comido_anio", -1)) == self.anio() else 0.0) + float(pct))
                    x["comido_anio"] = self.anio()
                    out.append(f["arboles"])
        return out

    def podar(self, f):
        p = self.p
        x = self.frutales().get(f["id"]) or {}
        if TM.estacion(p) != "invierno":
            return p.decir(tr("Los frutales se podan en invierno, con la savia parada."), True)
        if int(x.get("podado", -1)) == self.anio() + 1:
            return p.decir(tr("Este invierno ya los has podado."), True)
        x["podado"] = self.anio() + 1                    # cuenta para la cosecha del año que viene
        n = int(x.get("n", 0) or 0)
        p.pasar_horas(n * AJ("podar_horas_arbol"))
        p.son(AJ.sonido("sonidos_podar"), cat="interfaz", vol=0.7)
        p.decir(AJ.frase("frases_podar", n=n, arboles=f["arboles"]), True)

    # ------------------------------------------------------------------ lo guardado (también para el obrador)
    def existencias(self, ident):
        """Kilos guardados de un producto, o de todos los de un grupo (por ejemplo «fruta»)."""
        return sum(int(kg or 0) for k, kg in (self.st.cosecha or {}).items() if k == ident or (producto(k) or {}).get("grupo") == ident)

    def quitar(self, ident, kg):
        """Saca kilos de un producto, o de los de un grupo. Devuelve los que ha sacado."""
        kg, sacado = int(kg), 0
        for k in sorted(self.st.cosecha or {}):
            if k == ident or (producto(k) or {}).get("grupo") == ident:
                n = min(int(self.st.cosecha[k] or 0), kg - sacado)
                self.st.cosecha[k] = int(self.st.cosecha[k] or 0) - n
                sacado += n
        self.st.cosecha = {k: v for k, v in self.st.cosecha.items() if int(v or 0) > 0}
        return sacado

    def detalle(self):
        return ", ".join(tr("{kg} kilos de {producto}").format(kg=int(kg), producto=nombre_producto(k)) for k, kg in sorted((self.st.cosecha or {}).items()) if int(kg or 0) > 0)

    def valor_hoy(self):
        f = 1.0 + random.Random(int(self.p.dia) * 7919 + 77).uniform(-1, 1) * AJ("precio_var") / 100.0
        return int(sum(int(kg or 0) * (producto(k) or {"precio_kg": 0})["precio_kg"] for k, kg in (self.st.cosecha or {}).items()) * f)

    def vender(self):
        p = self.p
        total = self.valor_hoy()
        detalle = self.detalle()
        if not detalle:
            return p.decir(tr("No tienes cosecha de la granja que vender."), True)
        total = p.sis.registro_productos.al_vender("huerto", detalle, total)
        self.st.cosecha = {}
        self._stat("euros", total)
        contenido.ingreso(p, "vida", total)
        p.dar_dinero(total)
        p.son("dinero", cat="interfaz")
        p.decir(AJ.frase("frases_venta", detalle=detalle, euros=euros(total)), True)

    # ------------------------------------------------------------------ el paso de los días
    def _pagar_jornal(self):
        """El jornal del día, de lo que llevas o, si no llega, del banco; sin decir nada. ¿Se ha podido pagar?"""
        n, j = AJ.entero("jornal_dia"), self.j
        if j.dinero >= n:
            j.dinero -= n
        elif j.banco >= n:
            j.banco -= n
        else:
            return False
        return True

    def _al_dia(self, dia=None):
        p, st = self.p, self.st
        if self.si():
            if st.jornalero:
                if self._pagar_jornal():
                    for b in self.bancales():
                        if b.get("cultivo"):
                            b["agua"], b["hierba"] = 100.0, 0.0
                else:
                    st.jornalero = False
                    p.decir(AJ.frase("frases_jornalero_impagado"))
            est = TM.estacion(p)
            avisar = {}
            for b in self.bancales():
                h = hortaliza(b.get("cultivo"))
                if h is None:
                    continue
                pasa = cultivo.crecer(b, h, est, p.lluvia, p.dia, self._numeros(b.get("invernadero")), invernadero=bool(b.get("invernadero")))
                for k in ("lista", "pasada", "perdida"):
                    if k in pasa:
                        avisar.setdefault(k, h["nombre"])
                if "perdida" in pasa:
                    p.sis.despensa_campo.bancal_seco()                  # lo seco, al compostador de la granja (despensa_campo.py)
                    inv = b.get("invernadero")
                    b.clear()
                    b.update(cultivo=None, invernadero=inv)
            if "perdida" in avisar:
                p.decir(AJ.frase("frases_perdida", cultivo=avisar["perdida"]))
            if "pasada" in avisar:
                p.decir(AJ.frase("frases_pasada", cultivo=avisar["pasada"]))
            elif "lista" in avisar:
                p.son("notificacion", cat="interfaz")
                p.decir(AJ.frase("frases_lista", cultivo=avisar["lista"]))
        if self.si_frutales():
            for f in FRUTALES:
                x = self.frutales().get(f["id"])
                if x and self.listos(f, x) and int(x.get("avisado", -1)) != self.anio():
                    x["avisado"] = self.anio()
                    p.son("notificacion", cat="interfaz")
                    p.decir(AJ.frase("frases_frutales_listos", arboles=f["arboles"]))

    # ------------------------------------------------------------------ textos y menús
    def bancal_txt(self, i, b):
        donde = tr("Bancal {n}, bajo el invernadero").format(n=i + 1) if b.get("invernadero") else tr("Bancal {n}").format(n=i + 1)
        h = hortaliza(b.get("cultivo"))
        if h is None:
            return tr("{donde}: vacío").format(donde=donde)
        falta = cultivo.faltan(b, h, self.p.dia)
        cuando = tr("listos para coger") if falta <= 0 else tr("les faltan {n} días").format(n=falta)
        return tr("{donde}: {cultivo}, {cuando}. Salud {s} de 100, agua {a}").format(donde=donde, cultivo=h["nombre"], cuando=cuando, s=int(b.get("salud", 100)), a=int(b.get("agua", 0)))

    def frutales_txt(self, f):
        x = self.frutales().get(f["id"]) or {}
        n = int(x.get("n", 0) or 0)
        if self.listos(f, x):
            cuando = tr("con la cosecha lista")
        elif self.p.dia < self.da_desde(f, x):
            cuando = tr("darán su primera cosecha en {d} días").format(d=self.da_desde(f, x) - int(self.p.dia))
        else:
            cuando = tr("dan su cosecha {est}").format(est=", ".join(TM.en_estacion(e) for e in (f.get("cosecha") or [])))
        return tr("{n} {arboles}, {cuando}").format(n=n, arboles=f["arboles"], cuando=cuando)

    def estado_txt(self):
        partes = []
        if self.si():
            ocupados = sum(1 for b in self.bancales() if b.get("cultivo"))
            partes.append(tr("Huerto: {n} bancales, sembrados {o}").format(n=len(self.bancales()), o=ocupados))
        if self.si_frutales() and self.total_arboles():
            partes.append(tr("frutales: {lista}").format(lista="; ".join(self.frutales_txt(f) for f in FRUTALES if int((self.frutales().get(f["id"]) or {}).get("n", 0) or 0))))
        if self.detalle():
            partes.append(tr("guardado en la granja: {d}").format(d=self.detalle()))
        return ". ".join(partes) + "." if partes else ""

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: cómo están el huerto y los frutales."""
        if not (self.si() or self.si_frutales()):
            return []
        return [Opcion_(lambda: self.estado_txt(), ayuda=tr("Cómo están el huerto y los frutales de tu granja. Lo que se hace en ellos, se hace en la granja, desde la cooperativa."))]

    def opciones_granja(self, Opcion_, refrescar=None):
        out = []
        if self.si():
            out.append(Opcion_(lambda: tr("El huerto: {n} bancales").format(n=len(self.bancales())), self.menu_huerto,
                               ayuda=tr("Hortalizas de ciclo corto y plantas medicinales en bancales, con invernadero para sembrar fuera de temporada, riego por goteo y un "
                                        "jornalero si quieres. Las plantas medicinales se llevan al obrador.")))
        if self.si_frutales():
            out.append(Opcion_(lambda: tr("Los frutales: {n} árboles").format(n=self.total_arboles()), self.menu_frutales,
                               ayuda=tr("Olivos, viñas y frutales: se plantan por filas y dan una cosecha al año en su estación. Se podan en invierno.")))
        if (self.si() or self.si_frutales()) and self.detalle():
            out.append(Opcion_(lambda: tr("Vender a la cooperativa lo cosechado: {e}").format(e=euros(self.valor_hoy())), self.vender,
                               ayuda=lambda: tr("Tienes {d}. El precio cambia un poco cada día. Lo que vayas a llevar al obrador, no lo vendas.").format(d=self.detalle())))
        return out

    def menu_huerto(self):
        p, app = self.p, self.p.app

        def bancal(i):
            def f():
                b = self.bancales()[i]
                h = hortaliza(b.get("cultivo"))
                if h is None:
                    return elegir(i)
                if cultivo.lista(b, h, p.dia):
                    self.coger(i)
                    return m.refrescar(False)
                app.decir(self.bancal_txt(i, b), True)
            return f

        def elegir(i):
            b = self.bancales()[i]
            ops = [Opcion(tr("{cultivo}: semilla {e}, listos en {d} días, unos {kg} kilos").format(cultivo=h["nombre"], e=euros(int(cultivo.num(h, "semilla", 5))), d=cultivo.dias(h), kg=int(cultivo.num(h, "kg", 10))),
                          (lambda h=h: (app.cerrar(ms), self.sembrar(i, h), m.refrescar(False))),
                          ayuda=tr("Crecen bien {est}.").format(est=", ".join(TM.en_estacion(e) for e in cultivo.estaciones_crece(h))))
                   for h in HORTALIZAS if self.se_puede_sembrar(h, b)]
            if not ops:
                app.son("error")
                return app.decir(tr("Ahora, al aire libre, no se siembra nada. Con invernadero, sí."), True)
            ms = Menu(app, tr("¿Qué siembras en el bancal {n}?").format(n=i + 1), ops + [Opcion(tr("Volver"), lambda: app.cerrar(ms))])
            app.abrir(ms)

        def hacer(fn):
            return lambda: (fn(), m.refrescar(False))

        def ops():
            st = self.st
            lista = [Opcion((lambda i=i: self.bancal_txt(i, self.bancales()[i])), bancal(i), callado=True,
                            ayuda=tr("Intro: si está vacío, eliges qué sembrar; si está listo, lo coges; si no, te dice cómo va."))
                     for i in range(len(self.bancales()))]
            lista.append(Opcion(tr("Regar y escardar el huerto: {h} hora").format(h=AJ.entero("cuidar_horas")), hacer(self.cuidar), callado=True,
                                ayuda=tr("Todos los bancales a la vez. La tierra se seca cada día, más en verano y menos bajo el invernadero; las malas hierbas le quitan fuerza.")))
            if len(self.bancales()) < AJ.entero("bancales_max"):
                lista.append(Opcion(tr("Hacer un bancal más: {e}").format(e=euros(AJ.entero("bancal_precio"))), hacer(self.comprar_bancal), callado=True,
                                    ayuda=tr("Un bancal más para sembrar otra hortaliza a la vez.")))
            if not int(st.invernadero or 0):
                lista.append(Opcion(tr("Montar un invernadero: {e}").format(e=euros(AJ.entero("invernadero_precio"))), hacer(self.comprar_invernadero), callado=True,
                                    ayuda=tr("Cubre {n} bancales: dentro se siembra cualquier hortaliza en cualquier estación, la lluvia no riega y la tierra se seca menos.").format(n=AJ.entero("invernadero_bancales"))))
            if not st.goteo:
                lista.append(Opcion(tr("Poner riego por goteo: {e}").format(e=euros(AJ.entero("goteo_precio"))), hacer(self.comprar_goteo), callado=True,
                                    ayuda=tr("Todos los bancales se secan más despacio.")))
            lista.append(Opcion(tr("Despedir al jornalero") if st.jornalero else tr("Contratar a un jornalero: {e} al día").format(e=euros(AJ.entero("jornal_dia"))),
                                hacer(self.jornalero), callado=True,
                                ayuda=tr("Riega y escarda el huerto cada mañana. Cobra cada día; si no hay dinero, se va.")))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        m = Menu(app, tr("El huerto de tu granja"), ops)
        app.abrir(m)
        return m

    def menu_frutales(self):
        p, app = self.p, self.p.app

        def hacer(fn):
            return lambda: (fn(), m.refrescar(False))

        def ops():
            lista = []
            for f in FRUTALES:
                x = self.frutales().get(f["id"]) or {}
                n = int(x.get("n", 0) or 0)
                if n:
                    lista.append(Opcion((lambda f=f: self.frutales_txt(f)), hacer(lambda f=f: self.coger_frutales(f) if self.listos(f, self.frutales().get(f["id"]) or {}) else app.decir(self.frutales_txt(f), True)),
                                        callado=True, ayuda=tr("Intro: si tienen la cosecha lista, la recoges; si no, te dice cuándo.")))
                    if TM.estacion(p) == "invierno" and int(x.get("podado", -1)) != self.anio() + 1:
                        lista.append(Opcion(tr("Podar tus {n} {arboles}").format(n=n, arboles=f["arboles"]), hacer(lambda f=f: self.podar(f)), callado=True,
                                            ayuda=tr("En invierno. Al año siguiente dan más.")))
                lista.append(Opcion(tr("Plantar una fila de {n} {arboles}: {e}").format(n=AJ.entero("fila"), arboles=f["arboles"], e=euros(AJ.entero("fila") * int(cultivo.num(f, "precio", 10)))),
                                    hacer(lambda f=f: self.plantar(f)), callado=True,
                                    ayuda=tr("Plantones ya formados. Empiezan a dar en unos {d} días; luego, una cosecha al año {est}, de unos {kg} kilos por árbol.").format(
                                        d=int(cultivo.num(f, "dias", 28)), est=", ".join(TM.en_estacion(e) for e in (f.get("cosecha") or [])), kg=int(cultivo.num(f, "kg", 10)))))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        m = Menu(app, tr("Los frutales de tu granja"), ops)
        app.abrir(m)
        return m


def opciones(si_no, D):
    return [si_no("huerto", tr("El huerto de la granja"),
                  tr("Con sí, que es lo de serie, tu granja tiene un huerto de bancales con hortalizas de ciclo corto. Se riega y se escarda, se coge a su tiempo y se vende "
                     "en la cooperativa o va al obrador. Se puede montar un invernadero para sembrar fuera de temporada, poner riego por goteo y contratar a un jornalero. Con no, no hay huerto."),
                  depende=D("granja")),
            si_no("frutales", tr("Los frutales, olivos y viñas de la granja"),
                  tr("Con sí, que es lo de serie, en tu granja puedes plantar filas de frutales, olivos y viñas. Tardan en dar y luego dan una cosecha al año en su estación: "
                     "si no la recoges, ese año se pierde. Podarlos en invierno da más. La aceituna y la uva van al obrador. Con no, no hay frutales."),
                  depende=D("granja"))]
