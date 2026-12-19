"""El bosque y la madera: una parcela forestal de la cooperativa, árboles que crecen años, la tala, la serrería y los incendios.

- La parcela forestal se compra en la cooperativa del campo, una vez. Tiene sus sitios: cada árbol ocupa uno, y los de
  copa grande (el roble) más.
- Se planta en las estaciones de los datos (otoño e invierno, con la tierra húmeda). Cada especie tarda lo suyo en estar
  para cortar: el chopo y el eucalipto, poco; el pino, más; el roble, mucho, pero su madera vale mucho más. En el juego el
  año son cuatro estaciones y todo va más deprisa que en la vida, pero en el mismo orden.
- Los árboles para cortar se talan en la cooperativa, unos cuantos al día (lleva su tiempo), y los troncos se apilan en
  el patio, que tiene un tope de kilos. Los troncos se venden tal cual, baratos, o se llevan a la serrería, que cobra por
  kilo y pierde unos dos tercios del peso entre serrín, costeros y el agua que suelta la madera al secarse, pero los
  tablones valen mucho más.
- En verano puede haber un incendio, que quema parte de los árboles; mucho menos el resto del año. Desbrozar la parcela
  (un día de trabajo) lo hace bastante menos probable durante un año.
- Opción «El bosque y la madera»: normal (con incendios), sin incendios o no. En un servidor, con la vida diaria
  (contenido.py); lo que vendes se justifica con contenido.ingreso(p, "vida", ...).

Los números, las frases y las especies, en evolucion.json (secciones bosque y especies_bosque), en el editor de mods.
Subsistema p.sis.bosque; lo tuyo, en j.bosque (estado_bosque.py).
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
MODOS = ("normal", "sin_incendios", "no")

AJ = Ajustes("bosque", {
    "precio_parcela": 5000, "plazas": 150, "capacidad_madera": 40000, "plantar_horas": 0.05, "talar_horas": 0.25, "talar_dia": 20,
    "incendio_verano_pct": 1.5, "incendio_pct": 0.2, "incendio_pierde": 30, "desbroce_horas": 8, "desbroce_dias": 28, "desbroce_factor": 0.3,
    "aserrado_kg": 0.06, "aserrado_merma": 65, "aserrado_horas": 3, "precio_var": 12,
}, {
    "estaciones_plantar": ["otoño", "invierno"],
    "estaciones_incendio": ["verano"],
    "sonidos_talar": ["arbol_cae"], "sonidos_desbrozar": ["desbrozadora"], "sonidos_aserrar": ["sierra_cinta"],
    "frases_sin_parcela": [tr("Primero tienes que comprar una parcela forestal aquí, en la cooperativa: cuesta {euros}.")],
    "frases_compra_parcela": [tr("Firmas en la cooperativa: la parcela forestal es tuya. Caben {plazas} árboles, y la tierra está esperando.")],
    "frases_no_es_tiempo": [tr("Ahora no es tiempo de plantar: los árboles se plantan en otoño y en invierno, con la tierra húmeda.")],
    "frases_plantar": [tr("Plantas {n} {especie}. Estarán para cortar dentro de {dias} días.")],
    "frases_plantar_uno": [tr("Plantas {uno}. Estará para cortar dentro de {dias} días.")],
    "frases_sin_sitio": [tr("Ya no caben tantos: en tu parcela queda sitio para {libres}.")],
    "frases_talar": [tr("Talas {n} {especie} y apilas {kg} kilos de troncos en el patio de la cooperativa.")],
    "frases_talar_uno": [tr("Talas {uno} y apilas {kg} kilos de troncos en el patio de la cooperativa.")],
    "frases_tope_dia": [tr("Por hoy ya has talado bastante. Mañana puedes seguir.")],
    "frases_sin_madera": [tr("En el patio no cabe más madera: caben {n} kilos. Vende o asierra antes.")],
    "frases_listos": [tr("En tu parcela forestal ya hay {n} árboles para cortar.")],
    "frases_incendio": [tr("¡Fuego en tu parcela forestal! Cuando los bomberos lo apagan, se han quemado {n} árboles.")],
    "frases_desbrozar": [tr("Te pasas el día desbrozando la parcela: sin maleza seca, un incendio prende mucho peor.")],
    "frases_aserrar": [tr("La serrería convierte tus troncos en {kg} kilos de tablones. Te cobra {euros}.")],
    "frases_sin_troncos": [tr("No tienes troncos en el patio.")],
    "frases_venta_troncos": [tr("La cooperativa te compra {kg} kilos de troncos por {euros}.")],
    "frases_venta_tablones": [tr("La cooperativa te compra {kg} kilos de tablones por {euros}.")],
    "frases_sin_tablones": [tr("No tienes tablones que vender.")],
}, cero=("incendio_verano_pct", "incendio_pct", "incendio_pierde", "aserrado_kg", "aserrado_merma", "precio_var", "plantar_horas", "desbroce_factor"))


def _num(d, k, serie, minimo=0.0):
    try:
        return max(minimo, float(d.get(k, serie)))
    except (TypeError, ValueError):
        return float(serie)


def especies(datos):
    """Las especies de árbol de los datos de la partida (con los mods), con sus números comprobados."""
    out = []
    for e in datos.get("especies_bosque") or []:
        if isinstance(e, dict) and e.get("id") and e.get("nombre"):
            out.append({"id": str(e["id"]), "nombre": str(e["nombre"]), "uno": str(e.get("uno") or e["nombre"]), "madera": str(e.get("madera") or e["nombre"]),
                        "precio_planton": int(_num(e, "precio_planton", 2)), "dias": int(_num(e, "dias", 84, 1)), "plazas": int(_num(e, "plazas", 1, 1)),
                        "madera_kg": _num(e, "madera_kg", 400), "troncos_precio": _num(e, "troncos_precio", 0.05), "tablon_precio": _num(e, "tablon_precio", 0.5),
                        "sonido": str(e.get("sonido") or "")})
    return out


def modo(p):
    v = p.cfg["bosque"]
    return v if v in MODOS else "normal"


def _kg(n):
    return int(round(float(n or 0)))


@registrar
class Bosque(Subsistema):
    nombre = "bosque"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        return modo(self.p) != "no" and contenido.permite(self.p, "bosque")

    def st(self):
        return self.j.bosque

    def especies(self):
        return especies(self.p.datos)

    def especie(self, ident):
        return next((e for e in self.especies() if e["id"] == ident), None)

    def cuantos(self, sp, n):
        """«un pino», «3 pinos»."""
        return sp["uno"] if n == 1 else tr("{n} {especie}").format(n=n, especie=sp["nombre"])

    def _avisar(self, texto):
        self.p.sis.movil.notificar(texto)
        self.p.decir(texto)

    # ------------------------------------------------------------------ cuentas
    def rodal(self, ident):
        r = self.st().rodales.get(ident)
        return r if isinstance(r, dict) else {"adultos": 0, "jovenes": []}

    def ocupadas(self):
        return sum((int(self.rodal(sp["id"]).get("adultos", 0)) + len(self.rodal(sp["id"]).get("jovenes") or [])) * sp["plazas"] for sp in self.especies())

    def arboles_total(self):
        """Los árboles que hay en la parcela, hechos y creciendo."""
        return sum(int(self.rodal(sp["id"]).get("adultos", 0)) + len(self.rodal(sp["id"]).get("jovenes") or []) for sp in self.especies())

    def libres(self):
        return max(0, AJ.entero("plazas") - self.ocupadas())

    def madera(self):
        st = self.st()
        return sum(float(v or 0) for v in list(st.troncos.values()) + list(st.tablones.values()))

    def precio_hoy(self, base, clave):
        var = AJ("precio_var") / 100.0
        r = random.Random("bosque:{d}:{c}".format(d=int(self.p.dia), c=clave))
        return float(base) * (1.0 + r.uniform(-var, var)) * self.p.sis.silvicultura.factor_certificado()

    def tablones_de(self, ident):
        """Los kilos de tablones de esa madera que tienes (cero sin el bosque)."""
        return float(self.st().tablones.get(ident, 0) or 0) if self.si() else 0.0

    def usar_tablones(self, ident, kg):
        """Gasta esos kilos de tus tablones (la carpintería de ataúdes, por tu cuenta). False si no llegan."""
        kg = float(kg)
        if kg <= 0 or self.tablones_de(ident) < kg:
            return False
        st = self.st()
        st.tablones[ident] = round(float(st.tablones[ident]) - kg, 1)
        if st.tablones[ident] <= 0:
            del st.tablones[ident]
        return True

    def valor_troncos(self):
        return int(round(sum(float(self.st().troncos.get(sp["id"], 0) or 0) * self.precio_hoy(sp["troncos_precio"], "t" + sp["id"]) for sp in self.especies())))

    def valor_tablones(self):
        return int(round(sum(float(self.st().tablones.get(sp["id"], 0) or 0) * self.precio_hoy(sp["tablon_precio"], "b" + sp["id"]) for sp in self.especies())))

    def es_tiempo_de_plantar(self):
        return TM.estacion(self.p) in AJ.lista("estaciones_plantar")

    def talados_hoy(self):
        t = self.st().talados
        return int(t.get("n", 0)) if t.get("dia") == int(self.p.dia) else 0

    def estado_txt(self):
        st = self.st()
        if not st.parcela:
            return tr("Todavía no tienes parcela forestal. Se compra en la cooperativa del campo por {euros}.").format(euros=euros(AJ.entero("precio_parcela")))
        partes = [tr("Tu parcela forestal: {o} de {t} sitios ocupados").format(o=self.ocupadas(), t=AJ.entero("plazas"))]
        for sp in self.especies():
            r = self.rodal(sp["id"])
            adultos, jovenes = int(r.get("adultos", 0)), len(r.get("jovenes") or [])
            if adultos or jovenes:
                partes.append(tr("{arboles}: {a} para cortar y {j} creciendo").format(arboles=self.cuantos(sp, adultos + jovenes), a=adultos, j=jovenes))
        troncos = [tr("{kg} kilos de {madera}").format(kg=_kg(st.troncos[sp["id"]]), madera=sp["madera"]) for sp in self.especies() if float(st.troncos.get(sp["id"], 0) or 0) > 0]
        tablones = [tr("{kg} kilos de {madera}").format(kg=_kg(st.tablones[sp["id"]]), madera=sp["madera"]) for sp in self.especies() if float(st.tablones.get(sp["id"], 0) or 0) > 0]
        if troncos:
            partes.append(tr("Troncos en el patio: {lista}").format(lista=", ".join(troncos)))
        if tablones:
            partes.append(tr("Tablones: {lista}").format(lista=", ".join(tablones)))
        if int(st.desbrozado) >= 0 and int(self.p.dia) - int(st.desbrozado) < AJ.entero("desbroce_dias"):
            partes.append(tr("Desbrozada hace {d} días").format(d=int(self.p.dia) - int(st.desbrozado)))
        return ". ".join(partes) + "."

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        p, st = self.p, self.st()
        if not self.si() or not st.parcela:
            return
        dia = int(p.dia if dia is None else dia)
        if int(st.ultimo) == dia:
            return
        st.ultimo = dia
        if modo(p) == "normal" and self.ocupadas() > 0:
            pct = AJ("incendio_verano_pct") if TM.estacion(p) in AJ.lista("estaciones_incendio") else AJ("incendio_pct")
            if int(st.desbrozado) >= 0 and dia - int(st.desbrozado) < AJ.entero("desbroce_dias"):
                pct *= AJ("desbroce_factor")
            if azar.random() * 100 < pct:
                self._incendio(azar)
        listos = 0
        for ident, r in list(st.rodales.items()):
            if not isinstance(r, dict):
                st.rodales.pop(ident, None)
                continue
            quedan = []
            for faltan in r.get("jovenes") or []:
                if int(faltan) - 1 <= 0:
                    listos += 1
                else:
                    quedan.append(int(faltan) - 1)
            st.rodales[ident] = {"adultos": int(r.get("adultos", 0)) + (len(r.get("jovenes") or []) - len(quedan)), "jovenes": quedan}
        if listos:
            self._avisar(AJ.frase("frases_listos", rng=azar, n=listos))

    def perder_arboles(self, n, azar=None):
        """Quita n árboles de la parcela (incendios, plagas) y devuelve cuántos se han perdido."""
        st = self.st()
        if not st.parcela:
            return 0
        arboles = [(ident, "adultos") for ident, r in st.rodales.items() for _ in range(int(r.get("adultos", 0)))]
        arboles += [(ident, -1 - k) for ident, r in st.rodales.items() for k in range(len(r.get("jovenes") or []))]
        if not arboles:
            return 0
        azar = azar or AZAR
        quitar = azar.sample(arboles, min(len(arboles), max(1, int(n))))
        # los jóvenes se quitan de mayor índice a menor para que los índices no bailen
        orden = sorted(quitar, key=lambda x: (-1, 0) if x[1] == "adultos" else (0, x[1]))
        for ident, k in orden:
            r = st.rodales.get(ident)
            if not isinstance(r, dict):
                continue
            if k == "adultos":
                r["adultos"] = max(0, int(r.get("adultos", 0)) - 1)
            else:
                idx = -1 - k
                js = r.get("jovenes") or []
                if 0 <= idx < len(js):
                    js.pop(idx)
        return len(quitar)

    def _incendio(self, azar):
        st = self.st()
        perder = max(1, int(round(self.arboles_total() * AJ("incendio_pierde") / 100.0)))
        quemar = self.perder_arboles(perder, azar)
        if quemar <= 0:
            return
        st.stats["quemados"] = int(st.stats.get("quemados", 0)) + quemar
        self.p.son("fuego_propaga", vol=0.6)
        self._avisar(AJ.frase("frases_incendio", rng=azar, n=quemar))

    # ------------------------------------------------------------------ acciones
    def comprar_parcela(self):
        st = self.st()
        if not self.si() or st.parcela:
            return ""
        coste = AJ.entero("precio_parcela")
        if not self.p.pagar(coste):
            return ""
        st.parcela = True
        self.p.son("sello_documentos", cat="interfaz")
        return AJ.frase("frases_compra_parcela", rng=AZAR, plazas=AJ.entero("plazas"))

    def plantar(self, ident, n=1):
        p, st = self.p, self.st()
        sp = self.especie(ident)
        if sp is None or not self.si():
            return ""
        if not st.parcela:
            return AJ.frase("frases_sin_parcela", rng=AZAR, euros=euros(AJ.entero("precio_parcela")))
        if not self.es_tiempo_de_plantar():
            return AJ.frase("frases_no_es_tiempo", rng=AZAR)
        n = max(1, int(n))
        if n * sp["plazas"] > self.libres():
            return AJ.frase("frases_sin_sitio", rng=AZAR, libres=self.libres() // sp["plazas"])
        if not p.pagar(sp["precio_planton"] * n):
            return ""
        r = self.rodal(ident)
        st.rodales[ident] = {"adultos": int(r.get("adultos", 0)), "jovenes": list(r.get("jovenes") or []) + [sp["dias"]] * n}
        st.stats["plantados"] = int(st.stats.get("plantados", 0)) + n
        p.pasar_horas(max(0.25, AJ("plantar_horas") * n))
        p.son(sp["sonido"] or "tierra_pala", vol=0.6)
        if n == 1:
            return AJ.frase("frases_plantar_uno", rng=AZAR, uno=sp["uno"], dias=sp["dias"])
        return AJ.frase("frases_plantar", rng=AZAR, n=n, especie=sp["nombre"], dias=sp["dias"])

    def talar(self, ident, n=1):
        """Tala n árboles para cortar (o los que se pueda hoy, si n es None)."""
        p, st = self.p, self.st()
        sp = self.especie(ident)
        if sp is None or not self.si():
            return ""
        r = self.rodal(ident)
        hoy = AJ.entero("talar_dia") - self.talados_hoy()
        if hoy <= 0:
            return AJ.frase("frases_tope_dia", rng=AZAR)
        cabe = int((AJ.entero("capacidad_madera") - self.madera()) // max(1.0, sp["madera_kg"]))
        if cabe <= 0:
            return AJ.frase("frases_sin_madera", rng=AZAR, n=AJ.entero("capacidad_madera"))
        n = min(int(r.get("adultos", 0)), hoy, cabe, int(r.get("adultos", 0)) if n is None else max(1, int(n)))
        if n <= 0:
            return ""
        kg = n * sp["madera_kg"]
        st.rodales[ident] = {"adultos": int(r["adultos"]) - n, "jovenes": list(r.get("jovenes") or [])}
        st.troncos[ident] = round(float(st.troncos.get(ident, 0) or 0) + kg, 1)
        st.talados = {"dia": int(p.dia), "n": self.talados_hoy() + n}
        st.stats["talados"] = int(st.stats.get("talados", 0)) + n
        p.son(AJ.sonido("sonidos_talar", AZAR), vol=0.7)
        p.pasar_horas(AJ("talar_horas") * n)
        if n == 1:
            return AJ.frase("frases_talar_uno", rng=AZAR, uno=sp["uno"], kg=_kg(kg))
        return AJ.frase("frases_talar", rng=AZAR, n=n, especie=sp["nombre"], kg=_kg(kg))

    def desbrozar(self):
        st = self.st()
        if not self.si() or not st.parcela:
            return ""
        st.desbrozado = int(self.p.dia)
        self.p.son(AJ.sonido("sonidos_desbrozar", AZAR), vol=0.6)
        self.p.pasar_horas(AJ("desbroce_horas"))
        return AJ.frase("frases_desbrozar", rng=AZAR)

    def aserrar(self):
        p, st = self.p, self.st()
        kg = sum(float(v or 0) for v in st.troncos.values())
        if kg <= 0:
            return AJ.frase("frases_sin_troncos", rng=AZAR)
        coste = max(1, int(round(kg * AJ("aserrado_kg"))))
        if not p.pagar(coste):
            return ""
        sale, total = 1.0 - AJ("aserrado_merma") / 100.0, 0.0
        for ident, v in st.troncos.items():
            st.tablones[ident] = round(float(st.tablones.get(ident, 0) or 0) + float(v or 0) * sale, 1)
            total += float(v or 0) * sale
        st.troncos = {}
        p.son(AJ.sonido("sonidos_aserrar", AZAR), vol=0.6)
        p.pasar_horas(AJ("aserrado_horas"))
        return AJ.frase("frases_aserrar", rng=AZAR, kg=_kg(total), euros=euros(coste))

    def _vender(self, que):
        p, st = self.p, self.st()
        pila = st.troncos if que == "troncos" else st.tablones
        kg = sum(float(v or 0) for v in pila.values())
        if kg <= 0:
            return AJ.frase("frases_sin_troncos" if que == "troncos" else "frases_sin_tablones", rng=AZAR)
        total = p.sis.registro_productos.al_vender("madera", tr("{kg} kilos de madera en troncos").format(kg=_kg(kg)) if que == "troncos" else tr("{kg} kilos de tablones").format(kg=_kg(kg)),
                                                   self.valor_troncos() if que == "troncos" else self.valor_tablones())
        if que == "troncos":
            st.troncos = {}
        else:
            st.tablones = {}
        st.stats["euros"] = int(st.stats.get("euros", 0)) + total
        if total > 0:
            contenido.ingreso(p, "vida", total)
            p.dar_dinero(total)
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_venta_troncos" if que == "troncos" else "frases_venta_tablones", rng=AZAR, kg=_kg(kg), euros=euros(total))

    def vender_troncos(self):
        return self._vender("troncos")

    def vender_tablones(self):
        return self._vender("tablones")

    # ------------------------------------------------------------------ menús
    def opciones_lugar(self, l):
        """En la cooperativa del campo (oficios_jugados.extras)."""
        if not self.si() or l is None or TM.campo_de(l) is None:
            return []
        return [Opcion(lambda: tr("Tu parcela forestal") if self.st().parcela else tr("Comprar una parcela forestal: {euros}").format(euros=euros(AJ.entero("precio_parcela"))),
                       self.menu,
                       ayuda=tr("Un bosque tuyo: plantar pinos, robles, castaños, nogales, alcornoques y otros árboles, esperar a que crezcan, talarlos y vender la madera "
                                "aquí, en troncos o, pasando por la serrería, en tablones; o dejarlos en pie y recoger lo que dan."))]

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: cómo está tu bosque. Se trabaja en la cooperativa."""
        if not self.si() or not self.st().parcela:
            return []
        return [Opcion_(lambda: self.estado_txt(), ayuda=tr("Tu parcela forestal. Se planta, se tala y se vende la madera en la cooperativa del campo."))]

    def menu(self):
        p, st, app = self.p, self.st(), self.p.app

        def decir(fn):
            def f():
                t = fn()
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def submenu(titulo, crear):
            def abrir():
                def volver():
                    app.cerrar(sm)
                    m.refrescar(False)

                def hacer(fn):
                    def f():
                        t = fn()
                        if t:
                            app.decir(t, True)
                        volver()
                    return f
                sm = Menu(app, titulo, crear(hacer) + [Opcion(tr("Volver"), volver)])
                app.abrir(sm)
            return abrir

        def plantar_ops(hacer):
            out = []
            for sp in self.especies():
                ayuda = tr("Cada plantón ocupa {s} sitios. Al cortarlo da unos {kg} kilos de troncos de {madera}.").format(
                    s=sp["plazas"], kg=_kg(sp["madera_kg"]), madera=sp["madera"]) if sp["plazas"] > 1 else tr(
                    "Al cortarlo da unos {kg} kilos de troncos de {madera}.").format(kg=_kg(sp["madera_kg"]), madera=sp["madera"])
                out.append(Opcion(tr("Plantar uno: {uno}, {euros}, para cortar en {dias} días").format(uno=sp["uno"], euros=euros(sp["precio_planton"]), dias=sp["dias"]),
                                  hacer(lambda s=sp: self.plantar(s["id"], 1)), ayuda=ayuda + " " + tr("Con Mayúsculas Intro eliges cuántos."),
                                  varios=lambda n, s=sp: hacer(lambda: self.plantar(s["id"], n))()))
                diez = 10
                out.append(Opcion(tr("Plantar {n} {especie}: {euros}").format(n=diez, especie=sp["nombre"], euros=euros(sp["precio_planton"] * diez)),
                                  hacer(lambda s=sp: self.plantar(s["id"], diez)), ayuda=ayuda))
            return out

        def talar_ops(hacer):
            out = []
            for sp in self.especies():
                n = int(self.rodal(sp["id"]).get("adultos", 0))
                if n <= 0:
                    continue
                out.append(Opcion(tr("Talar {uno}").format(uno=sp["uno"]), hacer(lambda s=sp: self.talar(s["id"], 1)),
                                  ayuda=tr("Tienes {arboles} para cortar. Cada uno da unos {kg} kilos de troncos.").format(arboles=self.cuantos(sp, n), kg=_kg(sp["madera_kg"]))))
                out.append(Opcion(tr("Talar hoy todo lo que puedas: {especie}").format(especie=sp["nombre"]), hacer(lambda s=sp: self.talar(s["id"], None)),
                                  ayuda=tr("Hasta {n} árboles al día, y lo que quepa en el patio. Cada árbol lleva su tiempo.").format(n=AJ.entero("talar_dia"))))
            return out

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está tu parcela, los árboles, los troncos y los tablones."))]
            if not st.parcela:
                lista.append(Opcion(tr("Comprar la parcela forestal: {euros}").format(euros=euros(AJ.entero("precio_parcela"))), decir(self.comprar_parcela),
                                    ayuda=tr("Se paga una vez. Caben {n} árboles; un roble ocupa más que un pino.").format(n=AJ.entero("plazas"))))
            else:
                lista.append(Opcion(tr("Plantar árboles") if self.es_tiempo_de_plantar() else tr("Plantar árboles: ahora no es tiempo"), submenu(tr("¿Qué plantas?"), plantar_ops),
                                    ayuda=tr("Se planta en otoño y en invierno. Cada especie tarda lo suyo en estar para cortar.")))
                if any(int(self.rodal(sp["id"]).get("adultos", 0)) > 0 for sp in self.especies()):
                    lista.append(Opcion(tr("Talar árboles"), submenu(tr("¿Qué talas?"), talar_ops),
                                        ayuda=tr("Los troncos se apilan en el patio de la cooperativa. Después se venden o se llevan a la serrería.")))
                lista.append(Opcion(tr("Desbrozar la parcela: un día de trabajo"), decir(self.desbrozar),
                                    ayuda=tr("Quitar la maleza seca. Durante un año, un incendio es mucho menos probable.")))
                if self.valor_troncos() > 0:
                    lista.append(Opcion(lambda: tr("Vender los troncos: {euros}").format(euros=euros(self.valor_troncos())), decir(self.vender_troncos),
                                        ayuda=tr("La cooperativa los compra tal cual, al precio de hoy.")))
                    lista.append(Opcion(lambda: tr("Llevar los troncos a la serrería: {euros}").format(
                                            euros=euros(max(1, int(round(sum(float(v or 0) for v in st.troncos.values()) * AJ("aserrado_kg")))))),
                                        decir(self.aserrar),
                                        ayuda=tr("Se pierden unos dos tercios del peso entre serrín, costeros y el agua que suelta la madera al secarse, pero los tablones valen mucho más. Lleva unas horas.")))
                if self.valor_tablones() > 0:
                    lista.append(Opcion(lambda: tr("Vender los tablones: {euros}").format(euros=euros(self.valor_tablones())), decir(self.vender_tablones),
                                        ayuda=tr("La cooperativa los compra al precio de hoy.")))
            lista += p.sis.silvicultura.opciones_bosque()          # lo que dan los árboles sin talarlos (silvicultura.py)
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return lista
        m = Menu(app, tr("Tu parcela forestal"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [lista_p("bosque", tr("El bosque y la madera"),
                    {"normal": tr("normal"), "sin_incendios": tr("sin incendios"), "no": tr("no")},
                    tr("En la cooperativa del campo puedes comprar una parcela forestal, plantar pinos, robles, castaños, nogales, alcornoques y otros árboles en otoño y en invierno, esperar "
                       "a que crezcan, talarlos y vender la madera en troncos o, pasando por la serrería, en tablones, que valen mucho más. El chopo crece deprisa y "
                       "el roble muy despacio, pero su madera es la más cara. Con normal, que es lo de serie, en verano puede haber un incendio que quema parte de "
                       "los árboles; desbrozar la parcela lo hace mucho menos probable. Con sin incendios, no los hay. Con no, no hay parcela forestal."))]
