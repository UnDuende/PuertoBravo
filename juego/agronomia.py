"""El silo de grano y los pedidos mayoristas (1.8.8): clasificación por calidad, almacenamiento y contratos.

- La cosecha que queda en el almacén de la parcela se lleva al silo de la cooperativa y se clasifica según la
  salud con la que se cosechó: normal, buena o excelente. La calidad multiplica el precio de venta.
- El silo tiene un tope de kilos y conserva los lotes separados por cultivo y calidad; no se venden solos al
  cambiar de cultivo.
- Cada día la cooperativa publica pedidos mayoristas: cultivo, calidad exigida y kilos, pagados con prima.
  Se entregan con existencias del silo de esa calidad exacta y caducan al terminar el día.
- Se puede apagar con la opción «Silo de grano y pedidos mayoristas» y respeta la capacidad «negocios» en
  servidores; las ventas se justifican con contenido.ingreso.

Datos: evolucion.json, sección «agronomia»; números y frases con Ajustes. Subsistema p.sis.agronomia; estado
en j.agronomia (estado_agronomia.py).
"""
import random

from . import contenido
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .estado_agronomia import EstadoAgronomia
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AZAR = random.Random()
CALIDADES = ("normal", "buena", "excelente")

AJ = Ajustes("agronomia", {
    "capacidad_silo": 800,
    "horas_guardar": 0.5,
    "calidad_buena": 85,
    "calidad_excelente": 105,
    "factor_normal": 1.0,
    "factor_buena": 1.12,
    "factor_excelente": 1.28,
    "precio_var": 8,
    "pedidos_dia": 3,
    "pedido_kg_min": 40,
    "pedido_kg_max": 120,
    "pedido_prima": 25,
    "pedido_peso_normal": 50,
    "pedido_peso_buena": 35,
    "pedido_peso_excelente": 15,
}, {
    "frases_guardar": [tr("Guardas {kg} kilos de {cultivo} ({calidad}) en el silo. Quedan {libre} kilos libres de {capacidad}.")],
    "frases_guardar_parcial": [tr("El silo solo admite {n} kilos más: guardas {kg} kilos de {cultivo} como {calidad} y dejas {resto} en la parcela.")],
    "frases_silo_lleno": [tr("El silo está lleno: caben {capacidad} kilos. Vende algo antes de guardar más.")],
    "frases_sin_cosecha": [tr("No tienes cosecha en el almacén de la parcela para guardar en el silo.")],
    "frases_venta_silo": [tr("Vendes {kg} kilos de {cultivo} ({calidad}) del silo por {euros}.")],
    "frases_sin_lote": [tr("No queda nada de ese lote en el silo.")],
    "frases_pedido_hecho": [tr("Entregas el pedido mayorista: {kg} kilos de {cultivo} ({calidad}) por {euros}.")],
    "frases_sin_existencia": [tr("No tienes en el silo {kg} kilos de {cultivo} de calidad {calidad}.")],
}, cero=("precio_var", "pedido_peso_normal", "pedido_peso_buena", "pedido_peso_excelente"))


def _num(d, k, por=0.0):
    try:
        return float(d.get(k, por) if d.get(k) is not None else por)
    except (TypeError, ValueError):
        return float(por)


def _cant(n):
    n = float(n or 0)
    return str(int(round(n))) if abs(n - round(n)) < 0.05 else f"{n:.1f}"


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def cultivos():
    return [c for c in TM.CULTIVOS if isinstance(c, dict) and c.get("id") and c.get("nombre")]


def cultivo(ident):
    return next((c for c in cultivos() if c.get("id") == ident), None)


def _nombre_cultivo(ident):
    c = cultivo(ident)
    return str(c["nombre"]) if c else str(ident)


def _precio_base(ident):
    c = cultivo(ident)
    return max(0.05, _num(c or {}, "precio_kg", 1.0))


def _etiqueta_calidad(q):
    return {"normal": tr("normal"), "buena": tr("buena"), "excelente": tr("excelente")}.get(q, tr("normal"))


@registrar
class Agronomia(Subsistema):
    nombre = "agronomia"

    def si(self):
        return _cfg(self.p, "agronomia") is not False and contenido.permite(self.p, "agronomia")

    def st(self):
        return self.j.agronomia

    # ------------------------------------------------------------------ clasificación y precios
    def calificar(self, salud):
        try:
            salud = float(salud)
        except (TypeError, ValueError):
            salud = 100.0
        if salud >= AJ("calidad_excelente"):
            return "excelente"
        if salud >= AJ("calidad_buena"):
            return "buena"
        return "normal"

    def factor_calidad(self, calidad):
        return max(0.5, float(AJ("factor_" + (calidad if calidad in CALIDADES else "normal"))))

    def precio_kg(self, ident, calidad, pedido=False):
        base = _precio_base(ident)
        factor = self.factor_calidad(calidad)
        if pedido:
            return base * factor * (1.0 + AJ("pedido_prima") / 100.0)
        var = AJ("precio_var") / 100.0
        dia = int(getattr(self.p, "dia", 0) or 0)
        r = random.Random(dia * 7919 + sum(ord(c) for c in str(ident)))
        return base * factor * (1.0 + r.uniform(-var, var))

    # ------------------------------------------------------------------ silo
    def _silo(self):
        silo = self.st().silo
        if not isinstance(silo, dict):
            silo = {}
            self.st().silo = silo
        return silo

    def total_silo(self):
        total = 0.0
        for lot in self._silo().values():
            if isinstance(lot, dict):
                total += sum(max(0.0, float(v or 0)) for v in lot.values() if isinstance(v, (int, float)))
        return round(total, 1)

    def lotes(self):
        out = []
        orden = {c["id"]: i for i, c in enumerate(cultivos())}
        for ident, lot in self._silo().items():
            if not isinstance(lot, dict):
                continue
            for calidad in CALIDADES:
                kg = float(lot.get(calidad, 0) or 0)
                if kg > 0:
                    out.append((ident, calidad, kg))
        out.sort(key=lambda x: (orden.get(x[0], 999), CALIDADES.index(x[1])))
        return out

    def _salud_para_clasificar(self):
        pa = self.p.parcela()
        if pa.get("cultivo"):
            return float(pa.get("kg_salud", pa.get("salud", 100)) or 100)
        return float(pa.get("salud", 100) or 100)

    def guardar_cosecha(self):
        if not self.si():
            return ""
        p, st = self.p, self.st()
        pa = p.parcela()
        kg = int(pa.get("kg", 0) or 0)
        if kg <= 0:
            return AJ.frase("frases_sin_cosecha", rng=AZAR)
        cap = AJ.entero("capacidad_silo")
        libre = max(0.0, cap - self.total_silo())
        if libre < 1:
            return AJ.frase("frases_silo_lleno", rng=AZAR, capacidad=cap)
        meter = int(min(kg, libre))
        if meter < 1:
            return AJ.frase("frases_silo_lleno", rng=AZAR, capacidad=cap)
        nombre = str(pa.get("kg_nombre", ""))
        c = next((x for x in cultivos() if x.get("nombre") == nombre), None)
        ident = c["id"] if c else (nombre or "grano")
        calidad = self.calificar(self._salud_para_clasificar())
        silo = self._silo()
        lot = dict(silo.get(ident) or {})
        lot[calidad] = round(float(lot.get(calidad, 0) or 0) + meter, 1)
        silo[ident] = lot
        resto = kg - meter
        pa["kg"] = resto
        if resto <= 0:
            pa.pop("kg_nombre", None)
            pa.pop("kg_precio", None)
            pa.pop("kg_salud", None)
        stats = dict(st.stats or {})
        stats["guardados"] = int(stats.get("guardados", 0)) + 1
        stats["kilos_guardados"] = round(float(stats.get("kilos_guardados", 0) or 0) + meter, 1)
        st.stats = stats
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(AJ("horas_guardar"))
        p.son("saco_cargar", cat="interfaz", vol=0.6)
        if resto > 0:
            return AJ.frase("frases_guardar_parcial", rng=AZAR, n=meter, kg=meter, cultivo=_nombre_cultivo(ident),
                            calidad=_etiqueta_calidad(calidad), resto=resto)
        return AJ.frase("frases_guardar", rng=AZAR, kg=_cant(meter), cultivo=_nombre_cultivo(ident),
                        calidad=_etiqueta_calidad(calidad), libre=_cant(cap - self.total_silo()), capacidad=cap)

    def vender_lote(self, ident, calidad):
        if not self.si():
            return ""
        p, st = self.p, self.st()
        silo = self._silo()
        lot = dict(silo.get(ident) or {})
        kg = float(lot.get(calidad, 0) or 0)
        if kg <= 0:
            return AJ.frase("frases_sin_lote", rng=AZAR)
        total = int(round(kg * self.precio_kg(ident, calidad)))
        lot.pop(calidad, None)
        if lot:
            silo[ident] = lot
        else:
            silo.pop(ident, None)
        contenido.ingreso(p, "negocios", total)
        p.dar_dinero(total)
        stats = dict(st.stats or {})
        stats["euros_silo"] = int(stats.get("euros_silo", 0) or 0) + total
        st.stats = stats
        return AJ.frase("frases_venta_silo", rng=AZAR, kg=_cant(kg), cultivo=_nombre_cultivo(ident),
                        calidad=_etiqueta_calidad(calidad), euros=euros(total))

    # ------------------------------------------------------------------ pedidos mayoristas
    def _nuevo_pedido_para(self, c, rng):
        ident = str(c["id"])
        pesos = [(q, max(0.0, AJ("pedido_peso_" + q))) for q in CALIDADES]
        total_peso = sum(p for _, p in pesos)
        r = rng.random() * total_peso if total_peso > 0 else 0.0
        calidad = CALIDADES[0]
        acum = 0.0
        for q, peso in pesos:
            acum += peso
            if r <= acum:
                calidad = q
                break
        kmin = max(1, AJ.entero("pedido_kg_min"))
        kmax = max(kmin, AJ.entero("pedido_kg_max"))
        kg = rng.randint(kmin, kmax)
        precio = round(self.precio_kg(ident, calidad, pedido=True), 2)
        total = int(round(kg * precio))
        return {"id": f"{ident}-{calidad}-{kg}", "cultivo": ident, "calidad": calidad, "kg": kg,
                "precio_kg": precio, "total": total}

    def _generar_pedidos(self, dia):
        cs = cultivos()
        if not cs:
            return []
        rng = random.Random(int(dia) * 7919 + 31)
        n = min(max(1, AJ.entero("pedidos_dia")), len(cs))
        elegidos = rng.sample(cs, n)
        out = []
        for c in elegidos:
            out.append(self._nuevo_pedido_para(c, rng))
        return out

    def pedidos_hoy(self):
        st = self.st()
        dia = int(getattr(self.p, "dia", 0) or 0)
        actual = st.pedidos if isinstance(st.pedidos, dict) else {}
        if actual.get("dia") == dia and isinstance(actual.get("items"), list):
            return actual["items"]
        items = self._generar_pedidos(dia)
        st.pedidos = {"dia": dia, "items": items}
        return items

    def entregar_pedido(self, pid):
        if not self.si():
            return ""
        p, st = self.p, self.st()
        items = self.pedidos_hoy()
        item = next((x for x in items if isinstance(x, dict) and str(x.get("id")) == str(pid)), None)
        if item is None:
            return tr("Ese pedido mayorista ya no está disponible.")
        ident = str(item.get("cultivo", ""))
        calidad = str(item.get("calidad", "normal"))
        kg = int(item.get("kg", 0) or 0)
        silo = self._silo()
        lot = dict(silo.get(ident) or {})
        tiene = float(lot.get(calidad, 0) or 0)
        if tiene + 1e-6 < kg:
            return AJ.frase("frases_sin_existencia", rng=AZAR, kg=kg, cultivo=_nombre_cultivo(ident),
                            calidad=_etiqueta_calidad(calidad))
        resta = round(tiene - kg, 1)
        if resta > 0:
            lot[calidad] = resta
            silo[ident] = lot
        else:
            lot.pop(calidad, None)
            if lot:
                silo[ident] = lot
            else:
                silo.pop(ident, None)
        dia = int(getattr(p, "dia", 0) or 0)
        quedan = [x for x in items if x is not item and str(x.get("id")) != str(pid)]
        st.pedidos = {"dia": dia, "items": quedan}
        total = int(item.get("total", 0) or 0)
        contenido.ingreso(p, "negocios", total)
        p.dar_dinero(total)
        stats = dict(st.stats or {})
        stats["pedidos"] = int(stats.get("pedidos", 0)) + 1
        stats["euros_pedidos"] = int(stats.get("euros_pedidos", 0) or 0) + total
        st.stats = stats
        return AJ.frase("frases_pedido_hecho", rng=AZAR, kg=kg, cultivo=_nombre_cultivo(ident),
                        calidad=_etiqueta_calidad(calidad), euros=euros(total))

    # ------------------------------------------------------------------ textos
    def estado_txt(self):
        partes = [tr("Silo de grano: {n} de {total} kilos ocupados").format(
            n=_cant(self.total_silo()), total=AJ.entero("capacidad_silo"))]
        lotes = self.lotes()
        if lotes:
            partes.append(tr("Guardado: {lista}").format(lista=", ".join(
                tr("{kg} kg de {cultivo} ({calidad})").format(
                    kg=_cant(kg), cultivo=_nombre_cultivo(ident), calidad=_etiqueta_calidad(calidad))
                for ident, calidad, kg in lotes)))
        else:
            partes.append(tr("El silo está vacío"))
        pa = self.p.parcela()
        kg = int(pa.get("kg", 0) or 0)
        if kg > 0:
            partes.append(tr("En la parcela hay {kg} kilos de {cultivo} sin clasificar").format(
                kg=kg, cultivo=str(pa.get("kg_nombre", ""))))
        return ". ".join(partes) + "."

    # ------------------------------------------------------------------ menús
    def opciones_parcela(self, refrescar=None):
        if not self.si():
            return []
        return [Opcion(lambda: tr("Silo de grano: {n} de {total} kilos").format(
                           n=_cant(self.total_silo()), total=AJ.entero("capacidad_silo")),
                       self.menu,
                       ayuda=tr("Clasificar la cosecha por calidad, guardarla en el silo y entregar los pedidos mayoristas de la cooperativa."))]

    def menu(self):
        p = self.p
        app = p.app

        def decir(fn):
            def f():
                t = fn()
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def abrir_pedidos():
            items = self.pedidos_hoy()
            sp = None

            def cerrar():
                app.cerrar(sp)
                m.refrescar(False)

            def entregar(pid):
                def f():
                    t = self.entregar_pedido(pid)
                    if t:
                        app.decir(t, True)
                    cerrar()
                return f

            def ops_p():
                out = []
                for it in items:
                    ident = str(it.get("cultivo", ""))
                    calidad = str(it.get("calidad", "normal"))
                    kg = int(it.get("kg", 0) or 0)
                    out.append(Opcion(tr("Entregar {kg} kg de {cultivo} ({calidad}) por {euros}").format(
                                          kg=kg, cultivo=_nombre_cultivo(ident), calidad=_etiqueta_calidad(calidad),
                                          euros=euros(it.get("total", 0))),
                                      entregar(it.get("id")),
                                      ayuda=tr("Paga {precio} euros por kilo. Caduca al terminar el día.").format(
                                          precio=round(float(it.get("precio_kg", 0) or 0), 2))))
                if not out:
                    out.append(Opcion(tr("Hoy no hay pedidos mayoristas."),
                                      ayuda=tr("La cooperativa publica pedidos nuevos cada día.")))
                out.append(Opcion(tr("Volver"), cerrar))
                return out
            sp = Menu(app, tr("Pedidos mayoristas de hoy"), ops_p)
            app.abrir(sp)

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está el silo y qué queda sin clasificar en la parcela."))]
            pa = p.parcela()
            kg = int(pa.get("kg", 0) or 0)
            if kg > 0:
                nombre = str(pa.get("kg_nombre", ""))
                lista.append(Opcion(tr("Guardar la cosecha de la parcela en el silo: {kg} kg de {cultivo}").format(
                                        kg=kg, cultivo=nombre),
                                    decir(self.guardar_cosecha),
                                    ayuda=tr("Se clasifica según la salud con la que se cosechó: normal, buena o excelente. La calidad multiplica el precio.")))
            for ident, calidad, kg_lote in self.lotes():
                precio = round(self.precio_kg(ident, calidad), 2)
                total = int(round(kg_lote * precio))
                lista.append(Opcion(tr("Vender {kg} kg de {cultivo} ({calidad}) del silo: {euros}").format(
                                        kg=_cant(kg_lote), cultivo=_nombre_cultivo(ident),
                                        calidad=_etiqueta_calidad(calidad), euros=euros(total)),
                                    decir((lambda i=ident, q=calidad: self.vender_lote(i, q))),
                                    ayuda=tr("Precio de hoy: {precio} euros por kilo.").format(precio=precio)))
            lista.append(Opcion(tr("Pedidos mayoristas de hoy"), abrir_pedidos,
                                ayuda=tr("La cooperativa paga una prima por pedidos de cultivo, kilos y calidad concretos. Se entregan con el silo.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return lista
        m = Menu(app, tr("El silo de grano y los pedidos mayoristas"), ops)
        app.abrir(m)
        return m


def opciones(si_no):
    return [si_no("agronomia", tr("Silo de grano y pedidos mayoristas"),
                  tr("Con sí, que es lo de serie, puedes clasificar la cosecha de la parcela por calidad, guardarla en el silo de la cooperativa y entregar pedidos mayoristas con prima. Con no, la opción desaparece de los menús."))]