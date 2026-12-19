"""El taller de ataúdes (issue 168): en la trastienda de la funeraria se hacen ataúdes por encargo, paso a paso.

Como las reparaciones del taller mecánico (menus_taller.py), con su misma estantería que suena:

1. La funeraria tiene cada día unos encargos, cada uno con su plazo y su paga: un ataúd sencillo, uno de lujo o uno
   pequeño y blanco.
2. Eliges la madera en el montón (pino, roble, nogal): cada una suena distinta. Si no es la que pide el encargo, lo nota.
3. Coges cada herramienta de la estantería por su sonido y vas paso a paso, eligiendo el que toca: cortar, cepillar,
   montar, tallar, lijar, barnizar o lacar, las asas y el forro. Con la herramienta equivocada o el paso que no toca,
   pierdes tiempo y la pieza sale peor.
4. Al acabar, pasa el tiempo que has tardado y cobras según cómo ha salido y si has llegado al plazo.

Con unos cuantos ataúdes bien hechos puedes montar tu propio taller: trabajas por tu cuenta, pagas la madera y vendes a
las funerarias de la comarca, haces muebles (mesas, sillas, armarios) o, si la funeraria es tuya, llenas su almacén. Si
tienes tablones de esa madera de tu parcela forestal (bosque.py), se usan en lugar de pagarla.

Las maderas, los pasos con su herramienta y su sonido, y las piezas (ataúdes y muebles) están en evolucion.json
(maderas_ataud, pasos_carpinteria, piezas_carpinteria), con los números y las frases en la sección carpinteria; todo en
el editor. Opción «El taller de ataúdes». Subsistema p.sis.carpinteria; lo tuyo, en j.funeraria.carpinteria.
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from .menus_taller import Estante
from . import funeraria_comun as FC

AJ = Ajustes("carpinteria", {
    "encargos_dia": 3, "min_paso": 25, "min_mal_paso": 15, "min_herramienta": 3, "nota_mal_paso": 10, "nota_herramienta": 5,
    "nota_madera": 25, "tarde_pct": 40, "buena_nota": 70, "taller_buenos": 5, "taller_precio": 8000, "comarca_pct": 100,
    "paga_min_pct": 20, "prestigio_bien": 0.2,
}, {
    "frases_entrar": [tr("Huele a serrín y a barniz. Sobre los caballetes, tablas a medio cortar; en la pared, la estantería de las herramientas.")],
    "frases_encargo": [tr("Encargo de la funeraria: {pieza}. Lo necesitan en {horas} horas. Primero, la madera: elígela en el montón.")],
    "frases_por_tu_cuenta": [tr("Por tu cuenta: {pieza}. Primero, la madera: elígela en el montón. La pagas tú, o la pones con tus tablones si tienes.")],
    "frases_madera": [tr("Coges unas tablas de {madera}. Ahora, la herramienta del primer paso en la estantería.")],
    "frases_madera_mal": [tr("Coges unas tablas de {madera}, pero el encargo pedía otra madera. Lo notarán.")],
    "frases_sin_herramienta": [tr("Con las manos no se puede: coge antes la herramienta de la estantería.")],
    "frases_herramienta_mal": [tr("Con {herramienta} no se hace eso. Pierdes un rato.")],
    "frases_paso_mal": [tr("Eso no toca todavía. Lo deshaces y pierdes un rato.")],
    "frases_paso_bien": [tr("Hecho: {paso}."), tr("{paso}: hecho, y bien.")],
    "frases_coger": [tr("Coges {herramienta}.")],
    "frases_fin_encargo": [tr("Terminas {pieza} en {horas}. Ha quedado {calidad}. La funeraria te paga {euros}.")],
    "frases_fin_tarde": [tr("Llegas tarde al plazo: te pagan menos.")],
    "frases_fin_venta": [tr("Terminas {pieza} de {madera} en {horas}. Ha quedado {calidad}, y se vende por {euros}.")],
    "frases_fin_almacen": [tr("Terminas {pieza} de {madera} en {horas}. Ha quedado {calidad}, y va al almacén de tu funeraria.")],
    "frases_dejar": [tr("Dejas la pieza a medias. Las tablas se quedan en el caballete.")],
    "frases_sin_encargos": [tr("Hoy la funeraria no tiene más encargos. Vuelve mañana.")],
    "frases_taller": [tr("Alquilas el taller de atrás y lo pones a tu nombre: desde hoy puedes trabajar por tu cuenta.")],
    "calidad_muy_buena": [tr("impecable")], "calidad_buena": [tr("bien")], "calidad_regular": [tr("regular")], "calidad_mala": [tr("mal")],
    "frases_apagado": [tr("El taller de ataúdes está apagado en Opciones, en Vida, reputación y consecuencias.")],
})

_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego
_DATOS = {"maderas": [], "pasos": [], "piezas": []}


def configurar(d):
    _DATOS["maderas"] = [x for x in d.get("maderas_ataud", []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    _DATOS["pasos"] = [x for x in d.get("pasos_carpinteria", []) if isinstance(x, dict) and x.get("id") and x.get("herramienta")]
    ids = {x["id"] for x in _DATOS["pasos"]}
    _DATOS["piezas"] = [x for x in d.get("piezas_carpinteria", []) if isinstance(x, dict) and x.get("id") and x.get("nombre")
                        and [k for k in (x.get("pasos") or []) if k in ids]]


def maderas():
    return _DATOS["maderas"]


def madera(ident):
    return next((x for x in maderas() if x["id"] == ident), None)


def paso(ident):
    return next((x for x in _DATOS["pasos"] if x["id"] == ident), None)


def piezas(muebles=None):
    """Las piezas: con muebles=False, solo los ataúdes; con True, solo los muebles."""
    return [x for x in _DATOS["piezas"] if muebles is None or bool(x.get("mueble")) == muebles]


def pieza(ident):
    return next((x for x in _DATOS["piezas"] if x["id"] == ident), None)


def herramientas():
    """[(id, cómo se dice, sonido)] de cada herramienta que usa algún paso, una vez."""
    vistas, out = set(), []
    for x in _DATOS["pasos"]:
        h = x["herramienta"]
        if h not in vistas:
            vistas.add(h)
            out.append((h, str(x.get("herramienta_nombre") or h), x.get("sonido") or ""))
    return out


def herramienta_nombre(ident):
    return next((n for h, n, _ in herramientas() if h == ident), ident)


def _n(d, k, serie=0.0):
    try:
        return float(d.get(k, serie))
    except (TypeError, ValueError, AttributeError):
        return float(serie)


def horas_txt(minutos):
    h = minutos / 60.0
    return tr("1 hora") if 0.5 <= h < 1.5 else tr("{n} horas").format(n=int(round(h))) if h >= 1.5 else tr("{n} minutos").format(n=int(round(minutos)))


class Obra:
    """La pieza que tienes entre manos."""

    def __init__(self, pieza_, para, encargo=None, lugar=None):
        self.pieza = pieza_
        self.para = para                 # funeraria (un encargo), venta o almacen (tu funeraria)
        self.encargo = encargo
        self.lugar = lugar
        self.madera = None
        self.nota = 100.0
        self.minutos = 0.0
        self.k = 0                       # el paso que toca
        self.mano = None                 # la herramienta que llevas en la mano

    def pasos(self):
        return [x for x in (paso(i) for i in self.pieza.get("pasos") or []) if x is not None]

    def acabada(self):
        return self.k >= len(self.pasos())


@registrar
class Carpinteria(Subsistema):
    nombre = "carpinteria"

    def conectar(self, eventos):
        self.obra = None

    def activo(self):
        return bool(FC.cfg(self.p, "carpinteria_ataudes", True)) and contenido.permite(self.p, "oficios_jugados")

    def st(self):
        d = self.j.funeraria.carpinteria
        for k, v in (("dia", -1), ("encargos", []), ("hechos", 0), ("buenos", 0), ("taller", False), ("vendidos", 0)):
            d.setdefault(k, v)
        return d

    def encargos(self):
        """Los encargos de hoy de la funeraria: se renuevan cada día."""
        st = self.st()
        if st["dia"] != self.p.dia:
            st["dia"] = self.p.dia
            cand = [x for x in piezas(muebles=False) if x.get("encargo", True)]
            st["encargos"] = [{"pieza": x["id"], "plazo": _n(x, "plazo_horas", 6), "paga": int(_n(x, "paga", 100))}
                              for x in (_AZAR.choice(cand) for _ in range(AJ.entero("encargos_dia")))] if cand else []
        return st["encargos"]

    def propio(self):
        return bool(self.st()["taller"])

    # ------------------------------------------------------------------ en la funeraria
    def opciones_lugar(self, l):
        if not self.activo() or not FC.es_funeraria(l):
            return []
        return [Opcion(tr("El taller de ataúdes, en la trastienda"), lambda: self.menu(l), callado=True,
                       ayuda=tr("Haces ataúdes por encargo de la funeraria, con su plazo: eliges la madera, coges cada herramienta de la estantería por "
                                "su sonido y vas paso a paso. Con unos cuantos bien hechos puedes montar tu propio taller y trabajar por tu cuenta."))]

    def menu(self, l):
        p = self.p
        app = p.app
        st = self.st()
        p.son("martillo", cat="interfaz", vol=0.4)

        def ops():
            out = []
            if self.obra is not None:
                out.append(Opcion(tr("Seguir con {pieza}").format(pieza=self.obra.pieza["nombre"].lower()), lambda: self.menu_obra(), callado=True,
                                  ayuda=tr("La pieza que dejaste en el caballete.")))
            out.append(Opcion(lambda: tr("Los encargos de hoy de la funeraria: {n}").format(n=len(self.encargos())), lambda: self.menu_encargos(l), callado=True,
                              ayuda=tr("Cada encargo con su plazo y su paga. Lo que te pagan depende de cómo te salga y de si llegas a tiempo.")))
            if self.propio():
                out.append(Opcion(tr("Por tu cuenta: hacer una pieza"), lambda: self.menu_por_tu_cuenta(l), callado=True,
                                  ayuda=tr("Un ataúd para vender a las funerarias de la comarca, o para el almacén de tu funeraria, o un mueble. La madera la pagas tú, o la pones con tus tablones de la parcela forestal.")))
            elif st["buenos"] >= AJ.entero("taller_buenos"):
                out.append(Opcion(tr("Montar tu propio taller: {euros}").format(euros=euros(AJ.entero("taller_precio"))), lambda: self.montar_taller(), callado=True,
                                  ayuda=tr("Alquilas el taller de atrás para trabajar por tu cuenta: ataúdes para la comarca o para tu funeraria, y muebles.")))
            else:
                falta = AJ.entero("taller_buenos") - st["buenos"]
                out.append(Opcion(tr("Tu propio taller: te faltan {n} piezas bien hechas").format(n=falta),
                                  lambda: app.decir(tr("Con {n} ataúdes bien hechos para la funeraria puedes montar tu propio taller.").format(n=AJ.entero("taller_buenos")), True),
                                  ayuda=tr("Haz bien los encargos de la funeraria.")))
            out.append(Opcion(lambda: tr("Cómo vas: {h} piezas hechas, {b} bien").format(h=st["hechos"], b=st["buenos"]),
                              lambda: app.decir(tr("Has hecho {h} piezas, {b} bien hechas, y vendido {v}.").format(h=st["hechos"], b=st["buenos"], v=st["vendidos"]), True),
                              ayuda=tr("Las piezas que llevas hechas en el taller, cuántas salieron bien y cuántas has vendido.")))
            return out
        m = Menu(app, tr("El taller de ataúdes"), ops, intro=AJ.frase("frases_entrar"))
        app.abrir(m)
        return m

    def menu_encargos(self, l):
        p = self.p
        app = p.app
        lista = self.encargos()
        if not lista:
            return app.decir(AJ.frase("frases_sin_encargos"), True)

        def tomar(enc):
            def f():
                app.cerrar(m)
                pz = pieza(enc["pieza"])
                if pz is None:
                    return app.decir(AJ.frase("frases_sin_encargos"), True)
                self.empezar(Obra(pz, "funeraria", enc, l))
            return f
        ops = []
        for enc in lista:
            pz = pieza(enc["pieza"])
            if pz is not None:
                ops.append(Opcion(tr("{pieza}, en {h} horas: {euros}").format(pieza=pz["nombre"], h=int(enc["plazo"]), euros=euros(enc["paga"])), tomar(enc),
                                  callado=True, ayuda=pz.get("desc") or None))
        m = Menu(app, tr("Los encargos de hoy"), ops)
        app.abrir(m)
        return m

    def menu_por_tu_cuenta(self, l):
        p = self.p
        app = p.app
        mia = p.sis.funeraria_propia.mia(l)

        def tomar(pz, para):
            def f():
                app.cerrar(m)
                self.empezar(Obra(pz, para, None, l))
            return f
        ops = []
        for pz in piezas():
            venta = int(_n(pz, "venta") * AJ("comarca_pct") / 100.0)
            if pz.get("mueble"):
                ops.append(Opcion(tr("{pieza}, para vender: unos {euros}").format(pieza=pz["nombre"], euros=euros(venta)), tomar(pz, "venta"), callado=True,
                                  ayuda=pz.get("desc") or None))
                continue
            ops.append(Opcion(tr("{pieza}, para las funerarias de la comarca: unos {euros}").format(pieza=pz["nombre"], euros=euros(venta)), tomar(pz, "venta"),
                              callado=True, ayuda=pz.get("desc") or None))
            if mia:
                ops.append(Opcion(tr("{pieza}, para el almacén de tu funeraria").format(pieza=pz["nombre"]), tomar(pz, "almacen"), callado=True,
                                  ayuda=tr("No lo vendes: va a tu almacén, para las familias que vengan.")))
        m = Menu(app, tr("Por tu cuenta"), ops)
        app.abrir(m)
        return m

    def montar_taller(self):
        p = self.p
        if self.propio() or not p.pagar(AJ.entero("taller_precio")):
            return
        self.st()["taller"] = True
        p.son("llaves_local", cat="interfaz", vol=0.6)
        p.app.decir(AJ.frase("frases_taller"), True)
        if p.app.pila and isinstance(p.app.pila[-1], Menu):
            p.app.pila[-1].refrescar(False)

    # ------------------------------------------------------------------ la pieza
    def empezar(self, obra):
        p = self.p
        self.obra = obra
        pz = obra.pieza
        if obra.para == "funeraria":
            p.app.decir(AJ.frase("frases_encargo", pieza=pz["nombre"].lower(), horas=int(obra.encargo["plazo"])), True)
        else:
            p.app.decir(AJ.frase("frases_por_tu_cuenta", pieza=pz["nombre"].lower()), True)
        self.elegir_madera()

    def elegir_madera(self):
        p = self.p
        app = p.app
        o = self.obra
        cosas = [(x["id"], tr("{madera}: {desc}").format(madera=x["nombre"], desc=x.get("desc", "")).rstrip(": ") + self._precio_madera(x), x.get("sonido") or "")
                 for x in maderas()]
        app.abrir(Estante(app, tr("El montón de la madera"), cosas, self.coger_madera, intro=tr("Flechas arriba y abajo: suena cada madera. Intro la coge")))

    def _tablones(self, x):
        """Los kilos de tus tablones (bosque.py) que lleva una pieza de esta madera por tu cuenta, si te llegan; si no, cero."""
        kg = _n(x, "kg")
        return kg if self.obra is not None and self.obra.para != "funeraria" and kg > 0 and self.p.sis.bosque.tablones_de(x["id"]) >= kg else 0.0

    def _precio_madera(self, x):
        if self.obra is None or self.obra.para == "funeraria":
            return ""
        kg = self._tablones(x)
        if kg:
            return tr(", con {kg} kilos de tus tablones").format(kg=int(round(kg)))
        return tr(", {euros}").format(euros=euros(int(_n(x, "coste"))))

    def coger_madera(self, mid):
        p = self.p
        o = self.obra
        x = madera(mid)
        if o is None or x is None:
            return
        kg, antes = self._tablones(x), ""
        if kg:
            p.sis.bosque.usar_tablones(x["id"], kg)
            antes = tr("Usas {kg} kilos de tus tablones de {madera}: esta vez la madera no la pagas.").format(kg=int(round(kg)), madera=x["nombre"].lower()) + " "
        elif o.para != "funeraria" and _n(x, "coste") and not p.pagar(int(_n(x, "coste"))):
            return
        o.madera = x
        if x.get("sonido"):
            p.son(x["sonido"], cat="interfaz", vol=0.6)
        if mid not in (o.pieza.get("maderas") or [mid]):
            o.nota -= AJ("nota_madera")
            p.app.decir(antes + AJ.frase("frases_madera_mal", madera=x["nombre"].lower()), True)
        else:
            p.app.decir(antes + AJ.frase("frases_madera", madera=x["nombre"].lower()), True)
        self.menu_obra()

    def estado_txt(self):
        o = self.obra
        if o is None:
            return ""
        pasos = o.pasos()
        mano = herramienta_nombre(o.mano) if o.mano else tr("nada")
        return tr("{pieza}: paso {k} de {n}. En la mano, {mano}. Llevas {t}.").format(pieza=o.pieza["nombre"], k=min(o.k + 1, len(pasos)), n=len(pasos),
                                                                                    mano=mano, t=horas_txt(o.minutos))

    def menu_obra(self):
        p = self.p
        app = p.app
        if self.obra is None:
            return None
        if self.obra.madera is None:
            return self.elegir_madera()

        def ops():
            return [Opcion(tr("La estantería de las herramientas"), self.estante, callado=True, ayuda=tr("Al moverte suena cada herramienta. Intro la coge.")),
                    Opcion(tr("Hacer el siguiente paso"), self.menu_pasos, callado=True, ayuda=tr("Eliges el paso que toca. Hace falta llevar en la mano su herramienta.")),
                    Opcion(tr("Cómo voy"), lambda: app.decir(self.estado_txt(), True), ayuda=tr("La pieza, la madera, los pasos hechos y el que toca, y el tiempo que queda.")),
                    Opcion(tr("Dejar la pieza a medias"), self.dejar, ayuda=tr("La dejas en el caballete y no cobras. Puedes seguir luego, desde el menú del taller."))]
        m = Menu(app, self.estado_txt, ops)
        self._m_obra = m
        app.abrir(m)
        return m

    def estante(self):
        app = self.p.app
        app.abrir(Estante(app, tr("La estantería de las herramientas"), herramientas(), self.coger_herramienta,
                          intro=tr("Flechas arriba y abajo: suena cada herramienta. Intro la coge")))

    def coger_herramienta(self, hid):
        o = self.obra
        if o is None:
            return
        o.mano = hid
        o.minutos += AJ("min_herramienta")
        self.p.app.decir(AJ.frase("frases_coger", herramienta=herramienta_nombre(hid)), True)

    def candidatos(self):
        """El paso que toca y dos que no, revueltos."""
        o = self.obra
        pasos = o.pasos()
        if o.acabada():
            return []
        bueno = pasos[o.k]
        otros = [x for x in _DATOS["pasos"] if x["id"] != bueno["id"]]
        rng = random.Random(f"{id(o)}-{o.k}")
        rng.shuffle(otros)
        lista = [bueno] + otros[:2]
        rng.shuffle(lista)
        return lista

    def menu_pasos(self):
        app = self.p.app

        def hacer(x):
            def f():
                app.cerrar(m)
                self.hacer_paso(x["id"])
            return f
        m = Menu(app, tr("¿Qué haces ahora?"), [Opcion(str(x.get("nombre", x["id"])), hacer(x), callado=True, ayuda=tr("Un paso de la pieza. Si no es el que toca o no llevas su herramienta, pierdes tiempo y la pieza sale peor.")) for x in self.candidatos()])
        app.abrir(m)
        return m

    def hacer_paso(self, pid):
        """Haces un paso: si es el que toca y llevas su herramienta, avanza; si no, pierdes un rato y la pieza sale peor."""
        p = self.p
        o = self.obra
        if o is None or o.acabada():
            return ""
        bueno = o.pasos()[o.k]
        if o.mano is None:
            p.app.son("error")
            o.minutos += AJ("min_herramienta")
            texto = AJ.frase("frases_sin_herramienta")
        elif o.mano != bueno["herramienta"] and pid == bueno["id"]:
            p.app.son("error")
            o.minutos += AJ("min_mal_paso")
            o.nota -= AJ("nota_herramienta")
            texto = AJ.frase("frases_herramienta_mal", herramienta=herramienta_nombre(o.mano))
        elif pid != bueno["id"]:
            p.app.son("error")
            o.minutos += AJ("min_mal_paso")
            o.nota -= AJ("nota_mal_paso")
            texto = AJ.frase("frases_paso_mal")
        else:
            if bueno.get("sonido"):
                p.son(bueno["sonido"], cat="interfaz", vol=0.8)
            o.minutos += AJ("min_paso")
            o.k += 1
            texto = AJ.frase("frases_paso_bien", paso=str(bueno.get("hecho") or bueno.get("nombre", "")))
            if o.acabada():
                return self.terminar(texto)
        p.app.decir(texto, True)
        return texto

    def calidad_txt(self, nota):
        if nota >= 95:
            return AJ.frase("calidad_muy_buena")
        if nota >= AJ("buena_nota"):
            return AJ.frase("calidad_buena")
        if nota >= 40:
            return AJ.frase("calidad_regular")
        return AJ.frase("calidad_mala")

    def terminar(self, antes=""):
        p = self.p
        o = self.obra
        self.obra = None
        m = getattr(self, "_m_obra", None)
        if m is not None and m in p.app.pila:
            p.app.cerrar(m)
        st = self.st()
        nota = max(0.0, min(100.0, o.nota))
        p.pasar_horas(o.minutos / 60.0)
        st["hechos"] += 1
        pz, mad = o.pieza, o.madera or {}
        horas = horas_txt(o.minutos)
        calidad = self.calidad_txt(nota)
        p.son("taller_listo", cat="interfaz", vol=0.6)
        if o.para == "funeraria":
            enc = o.encargo
            n = enc["paga"] * max(AJ("paga_min_pct"), nota) / 100.0
            tarde = o.minutos / 60.0 > enc["plazo"]
            if tarde:
                n *= max(0.0, 1.0 - AJ("tarde_pct") / 100.0)
            n = int(round(n))
            if enc in st["encargos"]:
                st["encargos"].remove(enc)
            if nota >= AJ("buena_nota"):
                st["buenos"] += 1
                p.cambiar_ciudadania(AJ("prestigio_bien"))
            texto = AJ.frase("frases_fin_encargo", pieza=pz["nombre"].lower(), horas=horas, calidad=calidad, euros=euros(n)) + (" " + AJ.frase("frases_fin_tarde") if tarde else "")
            contenido.ingreso(p, "oficios", n)                   # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.dar_dinero(n)
        elif o.para == "almacen":
            p.sis.funeraria_propia.almacenar(o.lugar, pz["id"])
            if nota >= AJ("buena_nota"):
                st["buenos"] += 1
            texto = AJ.frase("frases_fin_almacen", pieza=pz["nombre"].lower(), madera=str(mad.get("nombre", "")).lower(), horas=horas, calidad=calidad)
        else:
            n = int(round(_n(pz, "venta") * AJ("comarca_pct") / 100.0 * _n(mad, "calidad", 100) / 100.0 * max(AJ("paga_min_pct"), nota) / 100.0))
            st["vendidos"] += 1
            if nota >= AJ("buena_nota"):
                st["buenos"] += 1
            texto = AJ.frase("frases_fin_venta", pieza=pz["nombre"].lower(), madera=str(mad.get("nombre", "")).lower(), horas=horas, calidad=calidad, euros=euros(n))
            contenido.ingreso(p, "oficios", n)
            p.dar_dinero(n)
        texto = (antes + " " + texto).strip()
        p.app.decir(texto, True)
        return texto

    def dejar(self):
        p = self.p
        m = getattr(self, "_m_obra", None)
        if m is not None and m in p.app.pila:
            p.app.cerrar(m)
        p.app.decir(AJ.frase("frases_dejar"), True)
