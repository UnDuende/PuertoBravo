"""El bosque y la madera (1.8.8): parcela forestal, plantación, tala, troncos, serrería y venta.

- La parcela se compra una vez (precio_parcela). En ella se plantan árboles jóvenes de las especies de
  data/datos/evolucion.json («especies_bosque»), que crecen cada día hasta hacerse adultos.
- Los adultos se talan y dan troncos; los troncos se venden tal cual o se llevan a la serrería para hacer
  tablones (se pierde una parte en el aserrado y valen más). El almacén tiene un tope de kilos.
- Un incendio puede quemar parte de los árboles de vez en cuando; el bosque avisa y sigue.
- Solo con la opción «Bosque y silvicultura». El dinero que entra se justifica en servidores con economía
  (contenido.py, fuente «vida»).

Subsistema p.sis.bosque; el estado en j.bosque (estado_bosque.py).
"""
import random

from . import contenido
from . import trabajos_mundo as TM
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros

AJ = Ajustes("bosque", {
    "precio_parcela": 3500, "capacidad_arboles": 80, "capacidad_madera": 250,
    "incendio_pct": 1.0, "incendio_pierde": 15.0,
    "aserrado_precio": 25, "aserrado_horas": 2.0, "aserrado_merma": 15.0, "aserrado_factor": 1.55,
    "precio_var": 12,
}, {
    "frases_sin_parcela": [tr("Primero compra tu parcela forestal desde el móvil o la cooperativa: cuesta {euros}.")],
    "frases_compra_parcela": [tr("Compras una parcela forestal. Ya puedes plantar árboles y cuidarla cada día.")],
    "frases_plantar": [tr("Plantas {n} {especie}: en {dias} días estarán listos para talar.")],
    "frases_talar": [tr("Talas {n} {especie} y guardas {kg} kilos de troncos.")],
    "frases_sin_sitio": [tr("No cabe más: la parcela admite {n} árboles.")],
    "frases_sin_madera": [tr("No hay sitio en el almacén de madera: caben {n} kilos.")],
    "frases_incendio": [tr("Un incendio quema parte del bosque: pierdes {n} árboles.")],
    "frases_aserrar": [tr("Llevas los troncos a la serrería: salen {kg} kilos de tablones y pagas {euros}.")],
    "frases_sin_troncos": [tr("No tienes troncos para llevar a la serrería.")],
    "frases_venta_troncos": [tr("Vendes {kg} kilos de troncos por {euros}.")],
    "frases_venta_tablones": [tr("Vendes {kg} kilos de tablones por {euros}.")],
    "frases_sin_tablones": [tr("No tienes tablones para vender.")],
}, cero=("incendio_pct", "incendio_pierde", "aserrado_merma", "precio_var"))

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
ESPECIES = []                          # las especies de árbol de los datos (y de los mods)


def configurar(datos):
    """Las especies de árbol de los datos (evolucion.json) y de los mods que las traigan."""
    ESPECIES[:] = [dict(e) for e in datos.get("especies_bosque", [])
                   if isinstance(e, dict) and e.get("id") and e.get("nombre")]


def especie(ident):
    return next((e for e in ESPECIES if e.get("id") == ident), None)


def _num(d, k, por=0.0):
    try:
        return float(d.get(k, por) if d.get(k) is not None else por)
    except (TypeError, ValueError):
        return float(por)


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _cant(n):
    n = float(n or 0)
    return str(int(round(n))) if abs(n - round(n)) < 0.05 else f"{n:.1f}"


@registrar
class Bosque(Subsistema):
    nombre = "bosque"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        return _cfg(self.p, "bosque") is not False and contenido.permite(self.p, "mundo_vida")

    def st(self):
        return self.j.bosque

    def tiene_parcela(self):
        return bool(self.st().parcela)

    def _aviso(self, t):
        try:
            self.p.sis.movil.notificar(t)
        except AttributeError:
            pass
        self.p.decir(t)

    # ------------------------------------------------------------------ árboles y madera
    def total_arboles(self, rodales=None):
        rodales = self.st().rodales if rodales is None else rodales
        total = 0
        for r in (rodales or {}).values():
            if isinstance(r, dict):
                total += int(r.get("adultos", 0) or 0) + len(r.get("jovenes") or [])
        return total

    def total_madera(self, troncos=None, tablones=None):
        troncos = self.st().troncos if troncos is None else troncos
        tablones = self.st().tablones if tablones is None else tablones
        return (sum(float(v or 0) for k, v in (troncos or {}).items() if isinstance(v, (int, float)))
                + sum(float(v or 0) for k, v in (tablones or {}).items() if isinstance(v, (int, float))))

    def _entrada(self, ident):
        st = self.st()
        r = st.rodales.get(ident)
        if not isinstance(r, dict):
            r = {"adultos": 0, "jovenes": []}
            st.rodales[ident] = r
        r.setdefault("adultos", 0)
        r.setdefault("jovenes", [])
        return r

    def precio_hoy(self, base, clave):
        var = AJ("precio_var") / 100.0
        dia = int(getattr(self.p, "dia", 0) or 0)
        r = random.Random(dia * 7919 + sum(ord(c) for c in str(clave)))
        return float(base) * (1.0 + r.uniform(-var, var))

    def valor_troncos(self):
        st, total = self.st(), 0.0
        for sp in ESPECIES:
            kg = float(st.troncos.get(sp["id"], 0) or 0)
            if kg > 0:
                total += kg * self.precio_hoy(_num(sp, "madera_precio"), "tronco_" + sp["id"])
        return total

    def valor_tablones(self):
        st, total = self.st(), 0.0
        factor = AJ("aserrado_factor")
        for sp in ESPECIES:
            kg = float(st.tablones.get(sp["id"], 0) or 0)
            if kg > 0:
                total += kg * self.precio_hoy(_num(sp, "madera_precio") * factor, "tablon_" + sp["id"])
        return total

    def estado_txt(self):
        st = self.st()
        if not st.parcela:
            return tr("Todavía no tienes parcela forestal. Se compra por {euros}.").format(euros=euros(AJ.entero("precio_parcela")))
        partes = [tr("Parcela forestal: {n} de {total} árboles").format(n=self.total_arboles(), total=AJ.entero("capacidad_arboles"))]
        hay = []
        for sp in ESPECIES:
            r = st.rodales.get(sp["id"]) or {}
            adultos, jovenes = int(r.get("adultos", 0) or 0), len(r.get("jovenes") or [])
            if adultos or jovenes:
                t = tr("{n} {especie}").format(n=adultos + jovenes, especie=sp["nombre"])
                if jovenes:
                    t += tr(" ({n} jóvenes)").format(n=jovenes)
                hay.append(t)
        partes.append(tr("Bosque: {lista}").format(lista=", ".join(hay)) if hay else tr("No hay árboles plantados todavía"))
        troncos = [tr("{kg} kg de {especie}").format(kg=_cant(st.troncos.get(sp["id"], 0)), especie=sp["singular"])
                   for sp in ESPECIES if float(st.troncos.get(sp["id"], 0) or 0) > 0]
        tablones = [tr("{kg} kg de {especie}").format(kg=_cant(st.tablones.get(sp["id"], 0)), especie=sp["singular"])
                    for sp in ESPECIES if float(st.tablones.get(sp["id"], 0) or 0) > 0]
        if troncos:
            partes.append(tr("Troncos: {lista}").format(lista=", ".join(troncos)))
        if tablones:
            partes.append(tr("Tablones: {lista}").format(lista=", ".join(tablones)))
        partes.append(tr("Almacén de madera: {n} de {total} kilos").format(n=_cant(self.total_madera()), total=AJ.entero("capacidad_madera")))
        return ". ".join(partes) + "."

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        p, st = self.p, self.st()
        if not self.si() or not st.parcela or not isinstance(st.rodales, dict):
            return
        dia = int(getattr(p, "dia", 0) if dia is None else dia)
        if st.ultimo == dia:
            return
        st.ultimo = dia
        total = self.total_arboles(st.rodales)
        if total <= 0:
            return
        if azar.random() * 100 < AJ("incendio_pct"):
            perder = max(1, int(round(total * AJ("incendio_pierde") / 100.0)))
            quitados = 0
            for ident in list(st.rodales):
                r = st.rodales.get(ident)
                if not isinstance(r, dict):
                    continue
                jovenes = list(r.get("jovenes") or [])
                adultos = int(r.get("adultos", 0) or 0)
                for _ in range(min(perder - quitados, adultos)):
                    adultos -= 1
                    quitados += 1
                while quitados < perder and jovenes:
                    jovenes.pop()
                    quitados += 1
                if adultos <= 0 and not jovenes:
                    st.rodales.pop(ident, None)
                else:
                    st.rodales[ident] = {"adultos": max(0, adultos), "jovenes": jovenes}
                if quitados >= perder:
                    break
            aviso = dict(st.aviso or {})
            aviso["incendio"] = dia
            st.aviso = aviso
            if quitados > 0:
                self._aviso(AJ.frase("frases_incendio", rng=azar, n=quitados))
        for sp in ESPECIES:
            r = st.rodales.get(sp["id"])
            if not isinstance(r, dict):
                continue
            adultos = max(0, int(r.get("adultos", 0) or 0))
            quedan, crecidos = [], 0
            for faltan in (r.get("jovenes") or []):
                faltan = int(faltan or 0) - 1
                if faltan <= 0:
                    crecidos += 1
                else:
                    quedan.append(faltan)
            adultos += crecidos
            if adultos <= 0 and not quedan:
                st.rodales.pop(sp["id"], None)
            else:
                st.rodales[sp["id"]] = {"adultos": adultos, "jovenes": quedan}

    # ------------------------------------------------------------------ acciones
    def comprar_parcela(self):
        if not self.si():
            return ""
        if self.st().parcela:
            return tr("Ya tienes tu parcela forestal.")
        coste = AJ.entero("precio_parcela")
        if not self.p.pagar(coste):
            return ""
        st = self.st()
        st.parcela = True
        st.stats = dict(st.stats or {})
        st.stats["parcelas"] = int(st.stats.get("parcelas", 0)) + 1
        self.p.son("llaves_local", cat="interfaz")
        return AJ.frase("frases_compra_parcela", rng=AZAR, euros=euros(coste))

    def plantar(self, ident, n=1):
        sp = especie(ident)
        if sp is None:
            return ""
        if not self.st().parcela:
            return AJ.frase("frases_sin_parcela", rng=AZAR, euros=euros(AJ.entero("precio_parcela")))
        n = max(1, int(n))
        if self.total_arboles() + n > AJ.entero("capacidad_arboles"):
            return AJ.frase("frases_sin_sitio", rng=AZAR, n=AJ.entero("capacidad_arboles"))
        coste = int(round(_num(sp, "precio_planton"))) * n
        if not self.p.pagar(coste):
            return ""
        r = self._entrada(ident)
        dias = max(1, int(_num(sp, "dias", 1)))
        r["jovenes"] = list(r.get("jovenes") or []) + [dias] * n
        st = self.st()
        st.stats = dict(st.stats or {})
        st.stats["plantados"] = int(st.stats.get("plantados", 0)) + n
        self.p.son(str(sp.get("sonido") or "campo_arboles"), vol=0.5)
        return AJ.frase("frases_plantar", rng=AZAR, n=n, especie=sp["nombre"], dias=dias)

    def talar(self, ident, n=1):
        sp = especie(ident)
        r = self.st().rodales.get(ident) if sp else None
        if sp is None or not r or int(r.get("adultos", 0) or 0) < 1:
            return tr("No tienes {especie} adultos para talar.").format(especie=sp["nombre"] if sp else "")
        n = min(max(1, int(n)), int(r.get("adultos", 0) or 0))
        kg = n * _num(sp, "madera_kg")
        if self.total_madera() + kg > AJ.entero("capacidad_madera"):
            return AJ.frase("frases_sin_madera", rng=AZAR, n=AJ.entero("capacidad_madera"))
        r["adultos"] = int(r["adultos"]) - n
        if r["adultos"] <= 0 and not r.get("jovenes"):
            self.st().rodales.pop(ident, None)
        st = self.st()
        st.troncos = dict(st.troncos or {})
        st.troncos[ident] = round(float(st.troncos.get(ident, 0) or 0) + kg, 1)
        st.stats = dict(st.stats or {})
        st.stats["talados"] = int(st.stats.get("talados", 0)) + n
        self.p.son(str(sp.get("sonido") or "campo_arboles"), vol=0.5)
        if hasattr(self.p, "pasar_horas"):
            self.p.pasar_horas(max(0.25, n * 0.25))
        return AJ.frase("frases_talar", rng=AZAR, n=n, especie=sp["singular"], kg=_cant(kg))

    def aserrar(self):
        st = self.st()
        troncos = {k: float(v or 0) for k, v in (st.troncos or {}).items() if float(v or 0) > 0}
        if not troncos:
            return AJ.frase("frases_sin_troncos", rng=AZAR)
        coste = AJ.entero("aserrado_precio")
        if not self.p.pagar(coste):
            return ""
        merma = 1.0 - AJ("aserrado_merma") / 100.0
        tablones = dict(st.tablones or {})
        total_kg = 0.0
        for ident, kg in troncos.items():
            sale = round(kg * merma, 1)
            if sale > 0:
                tablones[ident] = round(float(tablones.get(ident, 0) or 0) + sale, 1)
                total_kg += sale
        st.troncos = {}
        st.tablones = tablones
        if hasattr(self.p, "pasar_horas"):
            self.p.pasar_horas(AJ("aserrado_horas"))
        self.p.son("recoger", vol=0.6)
        return AJ.frase("frases_aserrar", rng=AZAR, kg=_cant(total_kg), euros=euros(coste))

    def vender_troncos(self):
        st = self.st()
        if not any(float(v or 0) > 0 for v in (st.troncos or {}).values()):
            return tr("No tienes troncos para vender.")
        kg = sum(float(v or 0) for v in st.troncos.values())
        total = int(round(self.valor_troncos()))
        st.troncos = {}
        contenido.ingreso(self.p, "vida", total)
        self.p.dar_dinero(total)
        st.stats = dict(st.stats or {})
        st.stats["troncos_vendidos"] = float(st.stats.get("troncos_vendidos", 0) or 0) + total
        return AJ.frase("frases_venta_troncos", rng=AZAR, kg=_cant(kg), euros=euros(total))

    def vender_tablones(self):
        st = self.st()
        tablones = {k: float(v or 0) for k, v in (st.tablones or {}).items() if float(v or 0) > 0}
        if not tablones:
            return AJ.frase("frases_sin_tablones", rng=AZAR)
        kg = sum(tablones.values())
        total = int(round(self.valor_tablones()))
        st.tablones = {}
        contenido.ingreso(self.p, "vida", total)
        self.p.dar_dinero(total)
        st.stats = dict(st.stats or {})
        st.stats["tablones_vendidos"] = float(st.stats.get("tablones_vendidos", 0) or 0) + total
        return AJ.frase("frases_venta_tablones", rng=AZAR, kg=_cant(kg), euros=euros(total))

    # ------------------------------------------------------------------ menús
    def opciones_movil(self, Opcion_):
        if not self.si():
            return []
        return [Opcion_(tr("El bosque: madera y plantaciones"), self.menu,
                        ayuda=tr("Comprar la parcela forestal, plantar y talar árboles, aserrar los troncos y vender la madera."))]

    def opciones_lugar(self, l):
        if not self.si() or l is None:
            return []
        if TM.campo_de(l) is None:
            return []
        return [Opcion(tr("Bosque y madera de la cooperativa"), self.menu,
                       ayuda=tr("Plantar, talar y vender troncos o tablones en la cooperativa."))]

    def menu(self):
        p, st = self.p, self.st()
        app = p.app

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
                sm = Menu(app, titulo, crear(volver, hacer) + [Opcion(tr("Volver"), volver)])
                app.abrir(sm)
            return abrir

        def plantar_ops(volver, hacer):
            return [Opcion(tr("{nombre}: {euros} cada uno, maduran en {dias} días").format(
                               nombre=sp["nombre"], euros=euros(int(round(_num(sp, "precio_planton")))), dias=int(_num(sp, "dias", 1))),
                           hacer((lambda s=sp["id"]: self.plantar(s))),
                           ayuda=tr("Cada adulto da {kg} kilos de troncos al talarlo.").format(kg=_cant(_num(sp, "madera_kg"))))
                    for sp in ESPECIES]

        def talar_ops(volver, hacer):
            return [Opcion(tr("{nombre}: {n} adultos, {kg} kg de troncos cada uno").format(
                               nombre=sp["nombre"], n=int((st.rodales.get(sp["id"]) or {}).get("adultos", 0) or 0),
                               kg=_cant(_num(sp, "madera_kg"))),
                           hacer((lambda s=sp["id"]: self.talar(s))),
                           ayuda=tr("Tala un árbol adulto y guarda los troncos en el almacén."))
                    for sp in ESPECIES if int((st.rodales.get(sp["id"]) or {}).get("adultos", 0) or 0) > 0]

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está tu parcela, los árboles, los troncos y los tablones."))]
            if not st.parcela:
                lista.append(Opcion(tr("Comprar una parcela forestal: {euros}").format(euros=euros(AJ.entero("precio_parcela"))),
                                    decir(self.comprar_parcela),
                                    ayuda=tr("Se paga una sola vez. En ella se plantan árboles que crecen cada día.")))
            else:
                lista.append(Opcion(tr("Plantar árboles"), submenu(tr("¿Qué plantas?"), plantar_ops),
                                    ayuda=tr("Los árboles jóvenes crecen cada día hasta que se pueden talar.")))
                if any(int((st.rodales.get(sp["id"]) or {}).get("adultos", 0) or 0) > 0 for sp in ESPECIES):
                    lista.append(Opcion(tr("Talar árboles adultos"), submenu(tr("¿Qué talas?"), talar_ops),
                                        ayuda=tr("Saca troncos al almacén de madera. Después se venden o se asierran.")))
                if self.valor_troncos() > 0:
                    lista.append(Opcion(lambda: tr("Vender los troncos: {euros}").format(euros=euros(int(round(self.valor_troncos())))),
                                        decir(self.vender_troncos), ayuda=tr("La cooperativa compra los troncos tal cual.")))
                    lista.append(Opcion(tr("Llevar los troncos a la serrería: {euros}, {h} horas").format(
                                        euros=euros(AJ.entero("aserrado_precio")), h=AJ("aserrado_horas")),
                                        decir(self.aserrar),
                                        ayuda=tr("Pierde un {m} por ciento en el aserrado, pero los tablones valen un {f} por ciento más.").format(
                                            m=int(AJ("aserrado_merma")), f=int(round((AJ("aserrado_factor") - 1.0) * 100)))))
                if self.valor_tablones() > 0:
                    lista.append(Opcion(lambda: tr("Vender los tablones: {euros}").format(euros=euros(int(round(self.valor_tablones())))),
                                        decir(self.vender_tablones), ayuda=tr("La cooperativa compra la madera ya aserrada.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return lista
        m = Menu(app, tr("El bosque: madera y plantaciones"), ops)
        app.abrir(m)
        return m


def opciones(si_no):
    return [si_no("bosque", tr("Bosque y silvicultura"),
                  tr("Con sí, que es lo de serie, puedes comprar una parcela forestal y plantar, criar y talar árboles; "
                     "los troncos se venden en la cooperativa o se asierran para vender tablones más caros. De vez en cuando un incendio quema parte del bosque. "
                     "Con no, la opción desaparece de los menús."))]