"""El silo de grano de la cooperativa: la cosecha por calidad, guardada y vendida al contado o en pedidos mayoristas.

- Lo cosechado en la parcela (trabajos_mundo.py) se puede llevar al silo de la cooperativa. Al guardarlo se clasifica por
  la salud con la que se cosechó: calidad normal, buena o excelente, y la calidad sube el precio. La excelente pide una
  salud que solo se alcanza con la parcela labrada antes de sembrar (la labranza sube el tope de la salud); un cultivo
  tratado con químico llega como mucho a buena, y uno cosechado con la plaga encima, a normal (sanidad_cultivos.py).
- El silo tiene un tope de kilos y guarda cada cultivo y calidad por separado: no se vende solo al cambiar de cultivo.
- Cada día la cooperativa publica unos pedidos mayoristas (un cultivo, una calidad y unos kilos) que pagan una prima. Se
  entregan con lo que hay en el silo de esa calidad y caducan al acabar el día.
- Lo del silo también sirve para el obrador de la granja (agroindustria.py), que lo pide con existencias() y quitar().

Se apaga con la opción «Silo de grano y pedidos mayoristas» (El campo, la caza y la pesca). En un servidor va con la
parcela, en la capacidad «vida», y cada venta se justifica con contenido.ingreso. Los números y las frases, en
trabajos_mundo.json (sección agronomia) y en el editor. Subsistema p.sis.agronomia; el estado en j.agronomia
(estado_campo.py).
"""
import random

from . import contenido
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .cultivo import num
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

CALIDADES = TM.CALIDADES

AJ = Ajustes("agronomia", {
    "capacidad_silo": 2000, "horas_guardar": 0.5, "calidad_buena": 85, "calidad_excelente": 105,
    "factor_normal": 1.0, "factor_buena": 1.12, "factor_excelente": 1.28, "precio_var": 8,
    "pedidos_dia": 3, "pedido_kg_min": 60, "pedido_kg_max": 250, "pedido_prima": 25,
    "pedido_peso_normal": 50, "pedido_peso_buena": 35, "pedido_peso_excelente": 15,
}, {
    "frases_guardar": [tr("Guardas {kg} kilos de {cultivo} {calidad} en el silo. Quedan libres {libre} kilos de {capacidad}.")],
    "frases_guardar_parcial": [tr("En el silo solo caben {kg} kilos más: los guardas, de {cultivo} {calidad}, y dejas {resto} kilos en el almacén de la parcela.")],
    "frases_silo_lleno": [tr("El silo está lleno: caben {capacidad} kilos. Vende algo antes de guardar más.")],
    "frases_sin_cosecha": [tr("No tienes cosecha en el almacén de la parcela para guardar en el silo.")],
    "frases_venta_silo": [tr("Vendes del silo {kg} kilos de {cultivo} {calidad}: te pagan {euros}.")],
    "frases_sin_lote": [tr("No queda nada de eso en el silo.")],
    "frases_pedido_hecho": [tr("Entregas el pedido mayorista: {kg} kilos de {cultivo} {calidad}. Te pagan {euros}.")],
    "frases_sin_existencia": [tr("No tienes en el silo {kg} kilos de {cultivo} {calidad}.")],
}, cero=("precio_var", "pedido_peso_normal", "pedido_peso_buena", "pedido_peso_excelente", "pedido_prima"))

CALIDAD_TXT = {"normal": tr("de calidad normal"), "buena": tr("de buena calidad"), "excelente": tr("de calidad excelente")}


def cultivo(ident):
    return next((c for c in TM.CULTIVOS if c["id"] == ident), None)


def nombre_cultivo(ident):
    c = cultivo(ident)
    return str(c["nombre"]) if c else str(ident)


def calidad_txt(q):
    return CALIDAD_TXT.get(q, CALIDAD_TXT["normal"])


def calificar(salud, tope=None):
    """La calidad de una cosecha por la salud con la que se cosechó, sin pasar de su tope («normal» o «buena»)."""
    try:
        salud = float(salud)
    except (TypeError, ValueError):
        salud = 100.0
    q = "excelente" if salud >= AJ("calidad_excelente") else "buena" if salud >= AJ("calidad_buena") else "normal"
    if tope in CALIDADES and CALIDADES.index(q) > CALIDADES.index(tope):
        q = tope
    return q


@registrar
class Agronomia(Subsistema):
    nombre = "agronomia"

    def si(self):
        return bool(self.p.cfg["agronomia"]) and TM.activo(self.p) and contenido.permite(self.p, "agronomia")

    @property
    def st(self):
        return self.j.agronomia

    # ------------------------------------------------------------------ precios
    def factor_calidad(self, calidad):
        return max(0.1, float(AJ("factor_" + (calidad if calidad in CALIDADES else "normal"))))

    def precio_kg(self, ident, calidad, pedido=False):
        base = max(0.01, num(cultivo(ident) or {}, "precio_kg", 1.0)) * self.factor_calidad(calidad)
        if pedido:
            return base * (1.0 + AJ("pedido_prima") / 100.0)
        var = AJ("precio_var") / 100.0
        r = random.Random(int(self.p.dia) * 7919 + sum(ord(x) for x in str(ident)))
        return base * (1.0 + r.uniform(-var, var))

    # ------------------------------------------------------------------ el silo
    def silo(self):
        if not isinstance(self.st.silo, dict):
            self.st.silo = {}
        return self.st.silo

    def total_silo(self):
        return sum(int(kg or 0) for lot in self.silo().values() if isinstance(lot, dict) for kg in lot.values())

    def lotes(self):
        """[(cultivo, calidad, kilos)] de lo que hay, en el orden de los cultivos y de peor a mejor calidad."""
        orden = {c["id"]: i for i, c in enumerate(TM.CULTIVOS)}
        out = [(ident, q, int(lot.get(q, 0) or 0)) for ident, lot in self.silo().items() if isinstance(lot, dict) for q in CALIDADES
               if int(lot.get(q, 0) or 0) > 0]
        return sorted(out, key=lambda x: (orden.get(x[0], 999), CALIDADES.index(x[1])))

    def _sumar(self, ident, calidad, kg):
        lot = self.silo().setdefault(ident, {})
        lot[calidad] = max(0, int(lot.get(calidad, 0) or 0) + int(kg))
        if not lot[calidad]:
            lot.pop(calidad)
        if not lot:
            self.silo().pop(ident, None)

    def _stat(self, k, n):
        st = self.st
        if not isinstance(st.stats, dict):
            st.stats = {}
        st.stats[k] = int(st.stats.get(k, 0) or 0) + int(n)

    def existencias(self, ident):
        """Los kilos de un cultivo que hay en el silo, de todas las calidades (para el obrador)."""
        return sum(int(kg or 0) for kg in (self.silo().get(ident) or {}).values())

    def quitar(self, ident, kg):
        """Saca kilos de un cultivo del silo, de la peor calidad a la mejor. Devuelve los que ha sacado."""
        kg, sacado = int(kg), 0
        for q in CALIDADES:
            hay = int((self.silo().get(ident) or {}).get(q, 0) or 0)
            n = min(hay, kg - sacado)
            if n > 0:
                self._sumar(ident, q, -n)
                sacado += n
        return sacado

    def guardar_cosecha(self):
        p = self.p
        pa = p.parcela()
        kg = int(pa.get("kg", 0) or 0)
        if kg <= 0:
            return AJ.frase("frases_sin_cosecha")
        cap = AJ.entero("capacidad_silo")
        libre = max(0, cap - self.total_silo())
        if libre < 1:
            return AJ.frase("frases_silo_lleno", capacidad=cap)
        meter = min(kg, libre)
        ident = pa.get("kg_id") or next((c["id"] for c in TM.CULTIVOS if c["nombre"] == pa.get("kg_nombre")), None) or str(pa.get("kg_nombre", ""))
        calidad = calificar(pa.get("kg_salud", 100), pa.get("kg_tope"))
        self._sumar(ident, calidad, meter)
        resto = kg - meter
        pa["kg"] = resto
        if resto <= 0:
            for k in ("kg_nombre", "kg_precio", "kg_salud", "kg_tope", "kg_id"):
                pa.pop(k, None)
        self._stat("guardados", 1)
        self._stat("kilos_guardados", meter)
        p.pasar_horas(AJ("horas_guardar"))
        p.son("saco_cargar", cat="interfaz", vol=0.6)
        if resto > 0:
            return AJ.frase("frases_guardar_parcial", kg=meter, cultivo=nombre_cultivo(ident), calidad=calidad_txt(calidad), resto=resto)
        return AJ.frase("frases_guardar", kg=meter, cultivo=nombre_cultivo(ident), calidad=calidad_txt(calidad), libre=max(0, cap - self.total_silo()), capacidad=cap)

    def vender_lote(self, ident, calidad):
        p = self.p
        kg = int((self.silo().get(ident) or {}).get(calidad, 0) or 0)
        if kg <= 0:
            return AJ.frase("frases_sin_lote")
        total = self.p.sis.registro_productos.al_vender("silo", tr("{kg} kilos de {cultivo} {calidad}").format(kg=kg, cultivo=nombre_cultivo(ident), calidad=calidad_txt(calidad)),
                                                        int(round(kg * self.precio_kg(ident, calidad))))
        self._sumar(ident, calidad, -kg)
        contenido.ingreso(p, "vida", total)
        p.dar_dinero(total)
        self._stat("euros_silo", total)
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_venta_silo", kg=kg, cultivo=nombre_cultivo(ident), calidad=calidad_txt(calidad), euros=euros(total))

    # ------------------------------------------------------------------ los pedidos mayoristas
    def _pedido(self, c, rng):
        pesos = [max(0.0, AJ("pedido_peso_" + q)) for q in CALIDADES]
        calidad = rng.choices(CALIDADES, weights=pesos)[0] if sum(pesos) > 0 else "normal"
        kmin = max(1, AJ.entero("pedido_kg_min"))
        kg = rng.randint(kmin, max(kmin, AJ.entero("pedido_kg_max")))
        return {"id": f"{c['id']}-{calidad}-{kg}", "cultivo": c["id"], "calidad": calidad, "kg": kg,
                "total": int(round(kg * self.precio_kg(c["id"], calidad, pedido=True)))}

    def pedidos_hoy(self):
        st, dia = self.st, int(self.p.dia)
        actual = st.pedidos if isinstance(st.pedidos, dict) else {}
        if actual.get("dia") == dia and isinstance(actual.get("items"), list):
            return actual["items"]
        rng = random.Random(dia * 7919 + 31)
        cs = list(TM.CULTIVOS)
        items = [self._pedido(c, rng) for c in rng.sample(cs, min(max(0, AJ.entero("pedidos_dia")), len(cs)))]
        st.pedidos = {"dia": dia, "items": items}
        return items

    def entregar_pedido(self, pid):
        p = self.p
        items = self.pedidos_hoy()
        item = next((x for x in items if str(x.get("id")) == str(pid)), None)
        if item is None:
            return tr("Ese pedido mayorista ya no está.")
        ident, calidad, kg = item["cultivo"], item["calidad"], int(item["kg"])
        if int((self.silo().get(ident) or {}).get(calidad, 0) or 0) < kg:
            return AJ.frase("frases_sin_existencia", kg=kg, cultivo=nombre_cultivo(ident), calidad=calidad_txt(calidad))
        self._sumar(ident, calidad, -kg)
        items.remove(item)
        total = p.sis.registro_productos.al_vender("pedido", tr("{kg} kilos de {cultivo} {calidad}").format(kg=kg, cultivo=nombre_cultivo(ident), calidad=calidad_txt(calidad)),
                                                   int(item["total"]))
        contenido.ingreso(p, "vida", total)
        p.dar_dinero(total)
        self._stat("pedidos", 1)
        self._stat("euros_pedidos", total)
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_pedido_hecho", kg=kg, cultivo=nombre_cultivo(ident), calidad=calidad_txt(calidad), euros=euros(total))

    # ------------------------------------------------------------------ textos y menús
    def estado_txt(self):
        partes = [tr("Silo de grano: {n} de {total} kilos ocupados").format(n=self.total_silo(), total=AJ.entero("capacidad_silo"))]
        lotes = self.lotes()
        if lotes:
            partes.append(tr("Guardado: {lista}").format(lista=", ".join(
                tr("{kg} kilos de {cultivo} {calidad}").format(kg=kg, cultivo=nombre_cultivo(i), calidad=calidad_txt(q)) for i, q, kg in lotes)))
        else:
            partes.append(tr("El silo está vacío"))
        return ". ".join(partes) + "."

    def opciones_parcela(self):
        """La entrada del silo en el menú de la parcela, en la cooperativa."""
        if not self.si():
            return []
        return [Opcion(lambda: tr("Silo de grano: {n} de {total} kilos").format(n=self.total_silo(), total=AJ.entero("capacidad_silo")), self.menu,
                       ayuda=tr("Guarda aquí la cosecha de la parcela: se clasifica por calidad, normal, buena o excelente, y la calidad sube el precio. "
                                "La excelente solo se logra con la parcela labrada antes de sembrar y el cultivo bien cuidado; con químico llega como mucho a buena. "
                                "Desde aquí se vende al contado o se entregan los pedidos mayoristas, que pagan más."))]

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: cómo está el silo, si tiene algo."""
        if not self.si() or not self.total_silo():
            return []
        return [Opcion_(lambda: self.estado_txt(), ayuda=tr("Lo que tienes en el silo de la cooperativa. Se vende allí, en el menú de tu parcela."))]

    def menu(self):
        p, app = self.p, self.p.app

        def decir(fn):
            def f():
                app.decir(fn(), True)
                m.refrescar(False)
            return f

        def pedidos():
            def ops_p():
                out = []
                for it in self.pedidos_hoy():
                    out.append(Opcion(tr("Entregar {kg} kilos de {cultivo} {calidad}: {euros}").format(
                        kg=int(it["kg"]), cultivo=nombre_cultivo(it["cultivo"]), calidad=calidad_txt(it["calidad"]), euros=euros(it["total"])),
                        (lambda pid=it["id"]: (app.decir(self.entregar_pedido(pid), True), sp.refrescar(False), m.refrescar(False))),
                        ayuda=tr("Se entrega con lo que tengas en el silo de esa calidad. Caduca al acabar el día.")))
                if not out:
                    out.append(Opcion(tr("Hoy no quedan pedidos mayoristas."), ayuda=tr("La cooperativa publica pedidos nuevos cada día.")))
                return out + [Opcion(tr("Volver"), lambda: app.cerrar(sp))]
            sp = Menu(app, tr("Pedidos mayoristas de hoy"), ops_p)
            app.abrir(sp)

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Lo que hay en el silo. Intro lo vuelve a leer."))]
            kg = int(p.parcela().get("kg", 0) or 0)
            if kg > 0:
                lista.append(Opcion(tr("Guardar en el silo la cosecha de la parcela: {kg} kilos de {cultivo}").format(kg=kg, cultivo=p.parcela().get("kg_nombre", "")),
                                    decir(self.guardar_cosecha), callado=True,
                                    ayuda=tr("Se clasifica por la salud con la que se cosechó: normal, buena o excelente.")))
            for ident, q, kg_lote in self.lotes():
                lista.append(Opcion(tr("Vender {kg} kilos de {cultivo} {calidad}: {euros}").format(
                    kg=kg_lote, cultivo=nombre_cultivo(ident), calidad=calidad_txt(q), euros=euros(int(round(kg_lote * self.precio_kg(ident, q))))),
                    decir(lambda i=ident, q=q: self.vender_lote(i, q)), callado=True, ayuda=tr("Al contado, al precio de hoy, que cambia un poco cada día.")))
            lista.append(Opcion(tr("Pedidos mayoristas de hoy"), pedidos,
                                ayuda=tr("Pedidos de un cultivo, una calidad y unos kilos concretos, que pagan una prima sobre el precio de hoy.")))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        m = Menu(app, tr("El silo de grano"), ops)
        app.abrir(m)
        return m


def opciones(si_no, D):
    return [si_no("agronomia", tr("Silo de grano y pedidos mayoristas"),
                  tr("Con sí, que es lo de serie, en la cooperativa puedes guardar la cosecha de la parcela en el silo, donde se clasifica por calidad: normal, buena o excelente. "
                     "La calidad sube el precio, y la excelente solo se logra con la parcela labrada antes de sembrar. Desde el silo se vende al contado "
                     "o se entregan pedidos mayoristas, que pagan más. Con no, la cosecha se vende como siempre, toda junta."),
                  depende=D("trabajos_mundo"))]
