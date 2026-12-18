"""La acuicultura (PR 239): estanque de engorde con alevines, pienso diario, salud del agua, enfermedad y cosecha.

- En la lonja se compra un lote de alevines (dorada, lubina o trucha) y queda en el estanque del jugador.
- Cada día hay que echar pienso: si se salta un día, los peces pierden salud; con el agua descuidada pueden
  enfermar (piojos de mar, infección branquial o agua podrida) y morir. El veterinario trata el estanque por dinero.
- Un temporal puede dañar el agua y llevarse algunos ejemplares.
- Cuando se cumple el engorde (y aunque sigan enfermos, con menos rendimiento), se cosecha y se vende en la lonja.
  La venta se audita con `contenido.ingreso(p, "pesca", total)`, como el resto de ingresos de pesca.
- Se puede apagar con la opción «Acuicultura» y respeta la capacidad «pesca» en servidores.

Datos: `evolucion.json`, secciones `especies_acuicultura` y `acuicultura`; ajustes de serie en `AJ`.
Subsistema `p.sis.acuicultura`; estado en `j.acuicultura` (estado_acuicultura.py).
"""
import random

from . import contenido
from .ajustes import Ajustes
from .estado_acuicultura import EstadoAcuicultura
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

_AZAR = random.Random()
_ESPECIES = []

AJ = Ajustes("acuicultura", {
    "lote": 100,
    "salud_inicial": 100,
    "hambre_salud": 12,
    "mejora_salud": 4,
    "enfermedad_pct": 4,
    "enfermedad_muerte_pct": 8,
    "tratamiento_precio": 120,
    "tratamiento_salud": 20,
    "horas_alimentar": 0.5,
    "horas_tratar": 1.0,
    "horas_cosechar": 2.0,
    "precio_var": 10,
    "temporal_pct": 4,
    "temporal_dano": 15,
}, {
    "enfermedades": [tr("piojos de mar"), tr("infección branquial"), tr("agua podrida")],
    "frases_compra": [tr("Compras un lote de {n} alevines de {especie} por {euros}. Ya están en tu estanque.")],
    "frases_estanque_lleno": [tr("Tu estanque ya tiene un lote de {especie} ({n} ejemplares). Cosecha antes de meter otro lote.")],
    "frases_sin_lote": [tr("No tienes ningún lote en el estanque.")],
    "frases_alimentar": [tr("Echas el pienso al estanque por {euros}. El lote de {especie} come y el agua se mantiene limpia.")],
    "frases_ya_alimentado": [tr("Ya has alimentado el estanque hoy.")],
    "frases_sin_enfermedad": [tr("El estanque está sano; no hay nada que tratar.")],
    "frases_tratado_hoy": [tr("Hoy ya ha venido el veterinario; vuelve mañana si hace falta.")],
    "frases_tratamiento": [tr("Tratas el agua del estanque durante {h} h y curas la enfermedad. Te cuesta {euros}.")],
    "frases_espera": [tr("Todavía tienen que engordar: les faltan {dias} días.")],
    "frases_cosecha": [tr("Cosechas {kg} kilos de {especie} y los vendes en la lonja por {euros}.")],
    "frases_enfermedad": [tr("El estanque se ha contaminado: el lote de {especie} tiene {enfermedad}. Avisa al veterinario o trata el agua.")],
    "frases_muertes": [tr("La enfermedad o el descuido se ha llevado {n} ejemplares de {especie}: quedan {vivos}.")],
    "frases_pierde_todo": [tr("Se te ha muerto todo el lote del estanque: toca vaciarlo y empezar de nuevo.")],
    "frases_temporal": [tr("Un temporal golpea el estanque: se pierden {n} ejemplares de {especie} y el agua se estropea.")],
    "frases_listo": [tr("El lote de {especie} del estanque ya está listo para cosechar.")],
}, cero=("enfermedad_pct", "temporal_pct", "temporal_dano", "mejora_salud"))


def configurar(datos):
    """Guarda las especies de los datos ya traducidos (se llama desde mundo.configurar_modulos)."""
    del _ESPECIES[:]
    for x in datos.get("especies_acuicultura", []):
        if not isinstance(x, dict) or not x.get("id"):
            continue
        try:
            e = {
                "id": str(x["id"]),
                "nombre": str(x.get("nombre") or x["id"]),
                "precio_allevin": float(x.get("precio_allevin", 45)),
                "dias_engorde": max(1, int(x.get("dias_engorde", 5))),
                "pienso_dia": max(0.0, float(x.get("pienso_dia", 12))),
                "kg_100": max(1.0, float(x.get("kg_100", 90))),
                "precio_kg": max(0.1, float(x.get("precio_kg", 3.2))),
            }
        except (TypeError, ValueError):
            continue
        _ESPECIES.append(e)


def especies():
    return list(_ESPECIES)


def especie(ident):
    return next((x for x in _ESPECIES if x["id"] == ident), None)


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class Acuicultura(Subsistema):
    nombre = "acuicultura"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        p = self.p
        return _cfg(p, "acuicultura") is not False and contenido.permite(p, "acuicultura")

    def st(self):
        return self.j.acuicultura

    def activo(self):
        return bool(self.st().especie) and int(self.st().cantidad) > 0

    def _stats(self, st):
        if not isinstance(getattr(st, "stats", None), dict):
            st.stats = {}
        for k in ("lotes", "cosechas", "kg", "euros", "muertos", "tratamientos"):
            st.stats.setdefault(k, 0)
        return st.stats

    def _vaciar(self, st):
        st.especie = ""
        st.cantidad = 0
        st.dia_inicio = -1
        st.salud = AJ("salud_inicial")
        st.alimentado = -1
        st.enfermo = ""
        st.tratado = -1
        st.avisado = False

    def dias_crianza(self):
        st = self.st()
        return max(0, int(self.p.dia) - int(st.dia_inicio))

    def dias_faltan(self):
        sp = especie(self.st().especie)
        if not sp:
            return 0
        return max(0, sp["dias_engorde"] - self.dias_crianza())

    def coste_pienso(self):
        st = self.st()
        sp = especie(st.especie)
        if not sp:
            return 0
        return max(0, int(round(sp["pienso_dia"] * max(0, int(st.cantidad)) / 100.0)))

    def resumen(self):
        st = self.st()
        if not self.activo():
            return tr("vacío")
        sp = especie(st.especie)
        if not sp:
            return tr("vacío")
        dias = self.dias_faltan()
        if dias <= 0:
            return tr("Lote de {especie}: {n}, listo").format(especie=sp["nombre"], n=int(st.cantidad))
        return tr("Lote de {especie}: {n}, {d} días").format(especie=sp["nombre"], n=int(st.cantidad), d=dias)

    def estado_txt(self):
        st = self.st()
        if not self.activo():
            return AJ.frase("frases_sin_lote")
        sp = especie(st.especie)
        if not sp:
            return AJ.frase("frases_sin_lote")
        dias = self.dias_faltan()
        if dias > 0:
            engorde = tr("faltan {d} días de engorde").format(d=dias)
        else:
            engorde = tr("listos para cosechar")
        salud = int(round(max(0, min(100, float(st.salud)))))
        agua = tr("salud {s} de 100").format(s=salud)
        if int(st.alimentado) == int(self.p.dia):
            pienso = tr("alimentado hoy")
        else:
            pienso = tr("sin pienso hoy")
        partes = [tr("Estanque: {n} ejemplares de {especie}").format(n=int(st.cantidad), especie=sp["nombre"]), engorde, agua, pienso]
        if st.enfermo:
            partes.append(tr("enfermedad: {e}").format(e=st.enfermo))
        return ". ".join(partes) + "."

    # ------------------------------------------------------------------ acciones
    def comprar(self, ident):
        p, st = self.p, self.st()
        if not self.si():
            return ""
        if self.activo():
            sp = especie(st.especie) or {"nombre": ""}
            return AJ.frase("frases_estanque_lleno", n=int(st.cantidad), especie=sp["nombre"])
        sp = especie(ident)
        if not sp:
            return ""
        coste = int(round(sp["precio_allevin"]))
        if not p.pagar(coste):
            return ""
        st.especie = sp["id"]
        st.cantidad = AJ.entero("lote")
        st.dia_inicio = int(p.dia)
        st.salud = AJ("salud_inicial")
        st.alimentado = int(p.dia)
        st.enfermo = ""
        st.tratado = -1
        st.avisado = False
        stats = self._stats(st)
        stats["lotes"] += 1
        if hasattr(p, "son"):
            p.son("recoger", vol=0.5)
        return AJ.frase("frases_compra", n=int(st.cantidad), especie=sp["nombre"], euros=euros(coste))

    def alimentar(self):
        p, st = self.p, self.st()
        if not self.si():
            return ""
        if not self.activo():
            return AJ.frase("frases_sin_lote")
        if int(st.alimentado) == int(p.dia):
            return AJ.frase("frases_ya_alimentado")
        sp = especie(st.especie)
        if not sp:
            return AJ.frase("frases_sin_lote")
        coste = self.coste_pienso()
        if coste > 0 and not p.pagar(coste):
            return ""
        st.alimentado = int(p.dia)
        mejora = AJ("mejora_salud")
        if st.enfermo:
            mejora = mejora / 2.0
        st.salud = min(100.0, float(st.salud) + mejora)
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(AJ("horas_alimentar"))
        if hasattr(p, "son"):
            p.son("recoger", vol=0.4)
        return AJ.frase("frases_alimentar", euros=euros(coste), especie=sp["nombre"])

    def tratar(self):
        p, st = self.p, self.st()
        if not self.si():
            return ""
        if not self.activo():
            return AJ.frase("frases_sin_lote")
        if not st.enfermo:
            return AJ.frase("frases_sin_enfermedad")
        if int(st.tratado) == int(p.dia):
            return AJ.frase("frases_tratado_hoy")
        coste = AJ.entero("tratamiento_precio")
        if not p.pagar(coste):
            return ""
        st.tratado = int(p.dia)
        st.enfermo = ""
        st.salud = min(100.0, float(st.salud) + AJ("tratamiento_salud"))
        self._stats(st)["tratamientos"] += 1
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(AJ("horas_tratar"))
        if hasattr(p, "son"):
            p.son("recoger", vol=0.4)
        return AJ.frase("frases_tratamiento", h=AJ.entero("horas_tratar"), euros=euros(coste))

    def cosechar(self):
        p, st = self.p, self.st()
        if not self.si():
            return ""
        if not self.activo():
            return AJ.frase("frases_sin_lote")
        sp = especie(st.especie)
        if not sp:
            return AJ.frase("frases_sin_lote")
        dias = self.dias_faltan()
        if dias > 0:
            return AJ.frase("frases_espera", dias=dias)
        salud = max(0.0, min(100.0, float(st.salud)))
        kg = int(round((int(st.cantidad) / 100.0) * sp["kg_100"] * (0.55 + 0.45 * salud / 100.0)))
        if st.enfermo:
            kg = int(round(kg * 0.85))
        if kg <= 0:
            self._vaciar(st)
            return AJ.frase("frases_pierde_todo")
        azar = random.Random("acuicultura:{d}:{e}".format(d=int(p.dia), e=sp["id"]))
        var = AJ("precio_var") / 100.0
        factor = (1.0 + azar.uniform(-var, var)) * contenido.agregado(p, "pesca")
        precio = max(0.05, sp["precio_kg"] * factor)
        total = max(1, int(round(kg * precio)))
        stats = self._stats(st)
        stats["cosechas"] += 1
        stats["kg"] += kg
        stats["euros"] += total
        self._vaciar(st)
        contenido.ingreso(p, "pesca", total)
        p.dar_dinero(total)
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(AJ("horas_cosechar"))
        if hasattr(p, "son"):
            p.son("dinero", cat="interfaz")
        return AJ.frase("frases_cosecha", kg=kg, especie=sp["nombre"], euros=euros(total))

    # ------------------------------------------------------------------ el día
    def _al_dia(self, dia, azar=_AZAR):
        p, st = self.p, self.st()
        if not self.si() or not self.activo():
            return
        sp = especie(st.especie)
        if not sp:
            return
        dia = int(dia)
        stats = self._stats(st)
        nombre = sp["nombre"]

        # Hambre: si ayer no se echó pienso, pierden salud.
        if int(st.alimentado) < dia - 1:
            st.salud = max(0.0, float(st.salud) - AJ("hambre_salud"))

        # Temporal: daña el agua y se lleva algunos ejemplares.
        if AJ("temporal_pct") > 0 and azar.random() * 100 < AJ("temporal_pct"):
            perdidos = max(1, int(round(int(st.cantidad) * azar.uniform(0.05, 0.15))))
            perdidos = min(perdidos, int(st.cantidad))
            st.cantidad = max(0, int(st.cantidad) - perdidos)
            st.salud = max(0.0, float(st.salud) - AJ("temporal_dano"))
            stats["muertos"] += perdidos
            p.decir(AJ.frase("frases_temporal", n=perdidos, especie=nombre))
            if int(st.cantidad) <= 0:
                self._vaciar(st)
                p.decir(AJ.frase("frases_pierde_todo"), True)
                return

        # Enfermedad: más probable si el agua está sucia o ya hay un brote.
        if not st.enfermo and AJ("enfermedad_pct") > 0:
            prob = AJ("enfermedad_pct") + (12 if float(st.salud) < 60 else 0)
            if azar.random() * 100 < prob and AJ.lista("enfermedades"):
                st.enfermo = azar.choice(AJ.lista("enfermedades"))
                p.decir(AJ.frase("frases_enfermedad", especie=nombre, enfermedad=st.enfermo))

        # Muerte por enfermedad o por descuido extremo.
        if st.enfermo:
            if azar.random() * 100 < 50:
                pct = AJ("enfermedad_muerte_pct")
                if float(st.salud) < 40:
                    pct *= 1.5
                muertos = max(1, int(round(int(st.cantidad) * pct / 100.0)))
                muertos = min(muertos, int(st.cantidad))
                st.cantidad = max(0, int(st.cantidad) - muertos)
                stats["muertos"] += muertos
                p.decir(AJ.frase("frases_muertes", n=muertos, especie=nombre, vivos=int(st.cantidad)))
        elif float(st.salud) <= 0 and int(st.cantidad) > 0:
            muertos = int(st.cantidad)
            st.cantidad = 0
            stats["muertos"] += muertos
            p.decir(AJ.frase("frases_muertes", n=muertos, especie=nombre, vivos=0))

        if int(st.cantidad) <= 0:
            self._vaciar(st)
            p.decir(AJ.frase("frases_pierde_todo"), True)
            return

        # Recuperación si ayer se alimentó y no hay enfermedad.
        if not st.enfermo and int(st.alimentado) >= dia - 1 and float(st.salud) < 100:
            st.salud = min(100.0, float(st.salud) + AJ("mejora_salud"))

        if self.dias_faltan() <= 0 and not st.avisado:
            st.avisado = True
            p.decir(AJ.frase("frases_listo", especie=nombre))

    # ------------------------------------------------------------------ en la lonja
    def opciones_lonja(self, refrescar=None):
        if not self.si():
            return []
        return [Opcion(lambda: tr("Estanque de engorde: {v}").format(v=self.resumen()), lambda: self.menu(refrescar),
                       ayuda=tr("Compra alevines, dales pienso cada día, cuida la salud del agua y cosecha para vender en la lonja."))]

    def menu(self, refrescar=None):
        p, st, app = self.p, self.st(), self.p.app

        def cerrar():
            app.cerrar(m)
            if refrescar:
                refrescar()

        def accion(fn):
            def _hacer():
                texto = fn()
                if texto:
                    app.decir(texto, True)
                cerrar()
            return _hacer

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), lambda: None,
                            ayuda=tr("Estado del lote que tienes ahora en el estanque."))]
            if self.activo():
                lista.append(Opcion(lambda: tr("Echar pienso al estanque: {euros}").format(euros=euros(self.coste_pienso())),
                                    accion(self.alimentar),
                                    ayuda=tr("Hace falta cada día; si te lo saltas, los peces pierden salud.")))
                if st.enfermo:
                    lista.append(Opcion(lambda: tr("Tratar el agua enferma: {euros}").format(euros=euros(AJ.entero("tratamiento_precio"))),
                                        accion(self.tratar),
                                        ayuda=tr("Viene el veterinario, cura la enfermedad y sube la salud del agua.")))
                lista.append(Opcion(tr("Cosechar y vender en la lonja"), accion(self.cosechar),
                                    ayuda=tr("Cuando hayan cumplido los días de engorde. Si están enfermos, se cobra menos.")))
            else:
                for sp in _ESPECIES:
                    def comprar(sp=sp):
                        return lambda: self.comprar(sp["id"])
                    lista.append(Opcion(
                        lambda sp=sp: tr("Sembrar {n} alevines de {especie}: {euros}").format(
                            n=AJ.entero("lote"), especie=sp["nombre"], euros=euros(int(round(sp["precio_allevin"])))),
                        accion(comprar()),
                        ayuda=tr("Engorda en {d} días: unos {kg} kg por lote y {pienso} al día de pienso. Se vende a {precio} por kg.").format(
                            d=sp["dias_engorde"], kg=int(sp["kg_100"]), pienso=euros(int(round(sp["pienso_dia"]))),
                            precio=str(sp["precio_kg"]).replace(".", ","))))
            return lista

        m = Menu(app, tr("El estanque de engorde"), ops)
        app.abrir(m)


def opciones(si_no):
    return [si_no("acuicultura", tr("La acuicultura"),
                  tr("En la lonja puedes comprar alevines y criar un lote de peces: echar pienso cada día, cuidar la salud del agua, tratar enfermedades y cosechar cuando estén gordos."))]