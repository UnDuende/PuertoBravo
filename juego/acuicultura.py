"""La acuicultura: un estanque de engorde en la lonja, con alevines, pienso, enfermedades, temporales y cosecha.

- En la lonja (la pescadería) se siembra un lote de alevines de una especie de los datos (dorada, lubina, trucha...). El
  estanque admite un lote a la vez; con el vivero de jaulas en la bahía (pesca_mas.py), cada lote es varias veces mayor,
  con los alevines y el pienso en proporción.
- Cada día hay que echar pienso: a mano, en la lonja, o pagando a quien se lo eche (el cuidador, que cobra su jornal
  cada día). Un día sin pienso baja la salud del lote; con la salud baja enferman antes y, enfermos, se mueren algunos
  cada día hasta que el veterinario trata el agua. En otoño e invierno un temporal puede llevarse parte del lote.
- Cuando se cumplen los días de engorde se cosecha (lleva su tiempo): se vende en la lonja, al precio del día, o te lo
  llevas como pesca fresca para el ahumadero y las conservas (conservera.py). Lo que pesa la cosecha sale de los peces
  que quedan, de lo que pesa cada uno al llegar a ración y de lo bien que han comido.
- Opción «La acuicultura»: normal (con enfermedades y temporales), tranquila (sin ellos) o no. En un servidor va con la
  pesca (contenido.py), y la venta se justifica con contenido.ingreso(p, "pesca", ...).

Los números, las frases y las especies, en evolucion.json (secciones acuicultura y especies_acuicultura), en el editor de
mods. Subsistema p.sis.acuicultura; lo tuyo, en j.acuicultura (estado_acuicultura.py).
"""
import random

from . import contenido
from . import estanque_cuidados
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

_AZAR = random.Random()                     # sus tiradas no tocan el azar del resto del juego
MODOS = ("normal", "tranquila", "no")

AJ = Ajustes("acuicultura", {
    "lote": 1000, "supervivencia": 92, "salud_inicial": 100, "hambre_salud": 12, "mejora_salud": 4,
    "enfermedad_pct": 2, "enfermedad_salud_baja": 10, "enfermedad_muerte_pct": 6,
    "tratamiento_precio": 180, "tratamiento_salud": 20, "cuidador_dia": 35,
    "horas_alimentar": 0.5, "horas_tratar": 1.0, "horas_cosechar": 3.0, "precio_var": 10,
    "temporal_pct": 3, "temporal_dano": 15,
}, {
    "enfermedades": [tr("piojos de mar"), tr("una infección en las branquias"), tr("el agua podrida")],
    "estaciones_temporal": ["otoño", "invierno"],
    "sonidos_alimentar": ["estanque_peces"], "sonidos_cosechar": ["red_cosecha"],
    "frases_compra": [tr("Echas al estanque {n} alevines de {especie}. Te cuestan {euros}.")],
    "frases_estanque_lleno": [tr("Tu estanque ya tiene un lote de {especie}, con {n} peces. Cosecha antes de sembrar otro.")],
    "frases_sin_lote": [tr("No tienes ningún lote en el estanque.")],
    "frases_alimentar": [tr("Echas el pienso al estanque y el agua hierve de bocas. Te cuesta {euros}.")],
    "frases_ya_alimentado": [tr("Hoy ya han comido.")],
    "frases_cuidador": [tr("Contratas a quien eche el pienso cada mañana: cobra {euros} al día, más el pienso.")],
    "frases_cuidador_fuera": [tr("Ya no hay quien eche el pienso por ti: desde mañana tendrás que venir tú.")],
    "frases_cuidador_sin_dinero": [tr("No tenías para pagar el pienso y el jornal del estanque: hoy los peces se han quedado sin comer.")],
    "frases_sin_enfermedad": [tr("El estanque está sano: no hay nada que tratar.")],
    "frases_tratado_hoy": [tr("Hoy ya ha venido el veterinario. Vuelve mañana si hace falta.")],
    "frases_tratamiento": [tr("El veterinario trata el agua del estanque y cura {enfermedad}. Te cobra {euros}.")],
    "frases_espera": [tr("Todavía tienen que engordar: les faltan {dias} días.")],
    "frases_cosecha": [tr("Sacas el lote con la red: {kg} kilos de {especie}. Los vendes en la lonja por {euros}.")],
    "frases_cosecha_llevar": [tr("Sacas el lote con la red: {kg} kilos de {especie}, en cajas con hielo. Te los llevas como pesca fresca.")],
    "frases_enfermedad": [tr("En tu estanque, el lote de {especie} tiene {enfermedad}. Llama al veterinario desde la lonja.")],
    "frases_muertes": [tr("En tu estanque se han muerto {n} peces de {especie}. Quedan {vivos}.")],
    "frases_pierde_todo": [tr("Se ha muerto todo el lote de tu estanque. Toca vaciarlo y empezar de nuevo.")],
    "frases_temporal": [tr("El temporal ha roto parte de la red de tu estanque: se han escapado {n} peces de {especie} y el agua está revuelta.")],
    "frases_listo": [tr("El lote de {especie} de tu estanque ya está para cosechar.")],
}, cero=("enfermedad_pct", "enfermedad_salud_baja", "temporal_pct", "temporal_dano", "mejora_salud", "cuidador_dia", "precio_var"))


def _num(x, k, serie, minimo):
    """Un número de una especie de los datos. El precio del lote se llamaba precio_allevin: los mods que lo traen así valen."""
    v = x.get(k)
    if v is None and k == "precio_alevin":
        v = x.get("precio_allevin")
    try:
        return max(minimo, float(serie if v is None else v))
    except (TypeError, ValueError):
        return float(serie)


def especies(datos):
    """Las especies de los datos de la partida (ya traducidos y con los mods), con sus números comprobados."""
    return [{"id": str(x["id"]), "nombre": str(x.get("nombre") or x["id"]),
             "precio_alevin": _num(x, "precio_alevin", 300, 0), "dias_engorde": int(_num(x, "dias_engorde", 33, 1)),
             "pienso_dia": _num(x, "pienso_dia", 30, 0), "peso_racion": _num(x, "peso_racion", 0.4, 0.01),
             "precio_kg": _num(x, "precio_kg", 5.5, 0.1)}
            for x in datos.get("especies_acuicultura") or [] if isinstance(x, dict) and x.get("id")]


def modo(p):
    v = p.cfg["acuicultura"]
    return v if v in MODOS else "normal"


@registrar
class Acuicultura(Subsistema):
    nombre = "acuicultura"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        return modo(self.p) != "no" and contenido.permite(self.p, "acuicultura")

    def st(self):
        return self.j.acuicultura

    def especies(self):
        return especies(self.p.datos)

    def especie(self, ident):
        return next((x for x in self.especies() if x["id"] == ident), None)

    def activo(self):
        return bool(self.st().especie) and int(self.st().cantidad) > 0

    def _avisar(self, texto):
        self.p.sis.movil.notificar(texto)
        self.p.decir(texto)

    def _vaciar(self, st):
        st.especie, st.cantidad, st.dia_inicio = "", 0, -1
        st.salud, st.alimentado, st.enfermo, st.tratado, st.avisado = AJ("salud_inicial"), -1, "", -1, False

    def lote_base(self):
        """Los alevines de un lote de los datos, sin el vivero."""
        return AJ.entero("lote")

    def lotes(self):
        """Cuántos lotes de los datos caben de una vez: uno, o los del vivero de la lonja si lo tienes (pesca_mas.py)."""
        return self.p.sis.pesca_mas.lotes_vivero()

    def coste_lote(self, sp):
        return int(round(sp["precio_alevin"] * self.lotes()))

    def dias_faltan(self):
        sp = self.especie(self.st().especie)
        return max(0, sp["dias_engorde"] - (int(self.p.dia) - int(self.st().dia_inicio))) if sp else 0

    def coste_pienso(self):
        """El pienso de un día para los peces que hay: el de los datos es para un lote entero."""
        st = self.st()
        sp = self.especie(st.especie)
        if not sp:
            return 0
        return max(1, int(round(sp["pienso_dia"] * int(st.cantidad) / max(1, AJ.entero("lote")))))

    def kilos(self):
        """Lo que pesaría la cosecha ahora: los peces que quedan, a su peso de ración, menos si han comido mal o están enfermos."""
        st = self.st()
        sp = self.especie(st.especie)
        if not sp:
            return 0
        salud = max(0.0, min(100.0, float(st.salud)))
        kg = int(st.cantidad) * sp["peso_racion"] * (0.7 + 0.3 * salud / 100.0)
        return int(round(kg * (0.85 if st.enfermo else 1.0)))

    def precio_kg(self, sp):
        azar = random.Random("acuicultura:{d}:{e}".format(d=int(self.p.dia), e=sp["id"]))
        var = AJ("precio_var") / 100.0
        return max(0.05, sp["precio_kg"] * (1.0 + azar.uniform(-var, var)) * contenido.agregado(self.p, "pesca"))

    def resumen(self):
        st = self.st()
        sp = self.especie(st.especie) if self.activo() else None
        if sp is None:
            return tr("vacío")
        dias = self.dias_faltan()
        if dias <= 0:
            return tr("{n} peces de {especie}, listos para cosechar").format(especie=sp["nombre"], n=int(st.cantidad))
        return tr("{n} peces de {especie}, les faltan {d} días").format(especie=sp["nombre"], n=int(st.cantidad), d=dias)

    def estado_txt(self):
        st = self.st()
        sp = self.especie(st.especie) if self.activo() else None
        if sp is None:
            return AJ.frase("frases_sin_lote")
        dias = self.dias_faltan()
        partes = [tr("Tu estanque: {n} peces de {especie}").format(n=int(st.cantidad), especie=sp["nombre"]),
                  tr("les faltan {d} días de engorde").format(d=dias) if dias > 0 else tr("listos para cosechar, unos {kg} kilos").format(kg=self.kilos()),
                  tr("salud del lote: {s} de 100").format(s=int(round(max(0, min(100, float(st.salud)))))),
                  tr("hoy ya han comido") if int(st.alimentado) == int(self.p.dia) else tr("hoy todavía no han comido")]
        if st.cuidador:
            partes.append(tr("el pienso lo echa tu cuidador"))
        if st.enfermo:
            partes.append(tr("tienen {e}").format(e=st.enfermo))
        return ". ".join(partes) + "."

    # ------------------------------------------------------------------ acciones
    def comprar(self, ident):
        p, st = self.p, self.st()
        if not self.si():
            return ""
        if self.activo():
            sp = self.especie(st.especie) or {"nombre": ""}
            return AJ.frase("frases_estanque_lleno", n=int(st.cantidad), especie=sp["nombre"])
        sp = self.especie(ident)
        if not sp:
            return ""
        if not p.sis.estanque_cuidados.puede_sembrar():
            return estanque_cuidados.AJ.frase("frases_veda", dias=p.sis.estanque_cuidados.dias_veda())
        coste = self.coste_lote(sp)
        if not p.pagar(coste):
            return ""
        self._vaciar(st)
        st.especie, st.dia_inicio = sp["id"], int(p.dia)
        st.cantidad = AJ.entero("lote") * self.lotes()
        st.alimentado = int(p.dia)
        st.stats["lotes"] = int(st.stats.get("lotes", 0)) + 1
        p.son("salpicadura", vol=0.6)
        return AJ.frase("frases_compra", n=int(st.cantidad), especie=sp["nombre"], euros=euros(coste))

    def alimentar(self):
        p, st = self.p, self.st()
        if not self.si():
            return ""
        if not self.activo():
            return AJ.frase("frases_sin_lote")
        if int(st.alimentado) == int(p.dia):
            return AJ.frase("frases_ya_alimentado")
        coste = self.coste_pienso()
        if not p.pagar(coste):
            return ""
        st.alimentado = int(p.dia)
        st.salud = min(100.0, float(st.salud) + AJ("mejora_salud") / (2.0 if st.enfermo else 1.0))
        p.pasar_horas(AJ("horas_alimentar"))
        p.son(AJ.sonido("sonidos_alimentar", _AZAR), vol=0.5)
        return AJ.frase("frases_alimentar", euros=euros(coste))

    def cuidador(self, si=True):
        st = self.st()
        if not self.si() or not self.activo():
            return ""
        st.cuidador = bool(si)
        self.p.son("trato" if si else "menu_atras", cat="interfaz")
        return AJ.frase("frases_cuidador", euros=euros(AJ.entero("cuidador_dia"))) if si else AJ.frase("frases_cuidador_fuera")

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
        curada = st.enfermo
        st.tratado, st.enfermo = int(p.dia), ""
        st.salud = min(100.0, float(st.salud) + AJ("tratamiento_salud"))
        st.stats["tratamientos"] = int(st.stats.get("tratamientos", 0)) + 1
        p.pasar_horas(AJ("horas_tratar"))
        p.son("agua_limpia", vol=0.6)
        return AJ.frase("frases_tratamiento", enfermedad=curada, euros=euros(coste))

    def cosechar(self, llevar=False):
        """Saca el lote. Con llevar, a tu pesca (para el ahumadero o venderlo luego); si no, se vende ya en la lonja."""
        p, st = self.p, self.st()
        if not self.si():
            return ""
        sp = self.especie(st.especie) if self.activo() else None
        if sp is None:
            return AJ.frase("frases_sin_lote")
        dias = self.dias_faltan()
        if dias > 0:
            return AJ.frase("frases_espera", dias=dias)
        kg = self.kilos()
        if kg <= 0:
            self._vaciar(st)
            return AJ.frase("frases_pierde_todo")
        total = max(1, int(round(kg * self.precio_kg(sp))))
        p.sis.estanque_cuidados.registrar_cosecha(sp, kg)
        st.stats["cosechas"] = int(st.stats.get("cosechas", 0)) + 1
        st.stats["kg"] = int(st.stats.get("kg", 0)) + kg
        self._vaciar(st)
        p.pasar_horas(AJ("horas_cosechar"))
        p.son(AJ.sonido("sonidos_cosechar", _AZAR), vol=0.6)
        if llevar:
            p.j.pescado.append({"nombre": tr("{kg} kilos de {especie} de tu estanque").format(kg=kg, especie=sp["nombre"]), "valor": total,
                                "kg": kg, "estanque": sp["id"]})
            return AJ.frase("frases_cosecha_llevar", kg=kg, especie=sp["nombre"])
        st.stats["euros"] = int(st.stats.get("euros", 0)) + total
        contenido.ingreso(p, "pesca", total)
        p.dar_dinero(total)
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_cosecha", kg=kg, especie=sp["nombre"], euros=euros(total))

    # ------------------------------------------------------------------ el día
    def _al_dia(self, dia, azar=_AZAR):
        p, st = self.p, self.st()
        if not self.si() or not self.activo():
            return
        sp = self.especie(st.especie)
        if not sp:
            return
        dia = int(dia)
        p.sis.estanque_cuidados.al_dia(st, dia)
        if st.cuidador and int(st.alimentado) < dia:
            coste = self.coste_pienso() + AJ.entero("cuidador_dia")
            if p.j.dinero >= coste:
                p.j.dinero -= coste
                st.alimentado = dia
                st.salud = min(100.0, float(st.salud) + AJ("mejora_salud") / (2.0 if st.enfermo else 1.0))
            else:
                st.cuidador = False
                self._avisar(AJ.frase("frases_cuidador_sin_dinero", rng=azar))
        if int(st.alimentado) < dia - 1:                          # ayer no comieron
            st.salud = max(0.0, float(st.salud) - AJ("hambre_salud"))
        riesgos = modo(p) == "normal"
        if riesgos and AJ("temporal_pct") > 0 and TM.estacion(p) in AJ.lista("estaciones_temporal") and azar.random() * 100 < AJ("temporal_pct"):
            perdidos = min(int(st.cantidad), max(1, int(round(int(st.cantidad) * azar.uniform(0.05, 0.15)))))
            st.cantidad = int(st.cantidad) - perdidos
            st.salud = max(0.0, float(st.salud) - AJ("temporal_dano"))
            st.stats["muertos"] = int(st.stats.get("muertos", 0)) + perdidos
            p.son("temporal_ola", vol=0.5)
            self._avisar(AJ.frase("frases_temporal", rng=azar, n=perdidos, especie=sp["nombre"]))
        if riesgos and not st.enfermo and AJ("enfermedad_pct") > 0 and AJ.lista("enfermedades"):
            prob = AJ("enfermedad_pct") + (AJ("enfermedad_salud_baja") if float(st.salud) < 60 else 0)
            if azar.random() * 100 < prob:
                st.enfermo = azar.choice(AJ.lista("enfermedades"))
                self._avisar(AJ.frase("frases_enfermedad", rng=azar, especie=sp["nombre"], enfermedad=st.enfermo))
        muertos = 0
        if st.enfermo:
            pct = AJ("enfermedad_muerte_pct") * (1.5 if float(st.salud) < 40 else 1.0)
            muertos = min(int(st.cantidad), max(1, int(round(int(st.cantidad) * pct / 100.0))))
        elif float(st.salud) <= 0:
            muertos = int(st.cantidad)                          # de hambre
        else:                                                   # la mortalidad de siempre, repartida por los días de engorde
            perdida = int(st.cantidad) * (100 - AJ("supervivencia")) / 100.0 / max(1, sp["dias_engorde"])
            muertos = int(perdida) + (1 if azar.random() < perdida - int(perdida) else 0)
            muertos = min(muertos, int(st.cantidad))
        if muertos:
            st.cantidad = int(st.cantidad) - muertos
            st.stats["muertos"] = int(st.stats.get("muertos", 0)) + muertos
            if st.enfermo or st.cantidad <= 0:
                self._avisar(AJ.frase("frases_muertes", rng=azar, n=muertos, especie=sp["nombre"], vivos=int(st.cantidad)))
        if int(st.cantidad) <= 0:
            self._vaciar(st)
            self._avisar(AJ.frase("frases_pierde_todo", rng=azar))
            return
        if not st.enfermo and int(st.alimentado) >= dia - 1 and float(st.salud) < 100:
            st.salud = min(100.0, float(st.salud) + AJ("mejora_salud"))
        if self.dias_faltan() <= 0 and not st.avisado:
            st.avisado = True
            self._avisar(AJ.frase("frases_listo", rng=azar, especie=sp["nombre"]))

    # ------------------------------------------------------------------ en la lonja y en el móvil
    def opciones_lonja(self, refrescar=None):
        if not self.si():
            return []
        return [Opcion(lambda: tr("Tu estanque de engorde: {v}").format(v=self.resumen()), lambda: self.menu(refrescar),
                       ayuda=tr("Siembras alevines, les das pienso cada día, o pagas a quien se lo eche, llamas al veterinario si enferman y, "
                                "cuando han engordado, cosechas: lo vendes aquí o te lo llevas para el ahumadero."))]

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: cómo está tu estanque. Se cuida en la lonja."""
        if not self.si() or not self.activo():
            return []
        return [Opcion_(lambda: self.estado_txt(), ayuda=tr("Tu estanque de engorde. Se cuida en la lonja: el pienso, el veterinario y la cosecha."))]

    def menu(self, refrescar=None):
        p, st, app = self.p, self.st(), self.p.app

        def cerrar():
            app.cerrar(m)
            if refrescar:
                refrescar()

        def accion(fn):
            def hacer():
                texto = fn()
                if texto:
                    app.decir(texto, True)
                cerrar()
            return hacer

        def comprar(sp):
            return accion(lambda: self.comprar(sp["id"]))

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está el lote que tienes en el estanque."))]
            if self.activo():
                if int(st.alimentado) != int(p.dia):
                    lista.append(Opcion(lambda: tr("Echar el pienso: {euros}").format(euros=euros(self.coste_pienso())), accion(self.alimentar),
                                        ayuda=tr("Una vez al día. Si un día no comen, el lote pierde salud y enferma antes.")))
                if st.cuidador:
                    lista.append(Opcion(tr("Despedir a quien echa el pienso"), accion(lambda: self.cuidador(False)),
                                        ayuda=tr("Desde mañana tendrás que venir tú a echarlo.")))
                else:
                    lista.append(Opcion(tr("Pagar a quien eche el pienso cada día: {euros} al día, más el pienso").format(euros=euros(AJ.entero("cuidador_dia"))),
                                        accion(lambda: self.cuidador(True)),
                                        ayuda=tr("Cada mañana echa el pienso y te lo cobra con su jornal. Si un día no tienes para pagarle, se va.")))
                if st.enfermo:
                    lista.append(Opcion(tr("Llamar al veterinario: {euros}").format(euros=euros(AJ.entero("tratamiento_precio"))), accion(self.tratar),
                                        ayuda=tr("Trata el agua, cura la enfermedad y el lote recupera salud. Mientras no venga, se mueren peces cada día.")))
                if self.dias_faltan() <= 0:
                    lista.append(Opcion(lambda: tr("Cosechar y vender aquí: unos {kg} kilos").format(kg=self.kilos()), accion(self.cosechar),
                                        ayuda=tr("Se vende al precio de hoy en la lonja. Lleva unas horas.")))
                    lista.append(Opcion(tr("Cosechar y llevártelo como pesca fresca"), accion(lambda: self.cosechar(llevar=True)),
                                        ayuda=tr("Para curarlo en el ahumadero o hacer conservas, o venderlo después.")))
            else:
                for sp in self.especies():
                    lista.append(Opcion(
                        tr("Sembrar {n} alevines de {especie}: {euros}").format(n=AJ.entero("lote") * self.lotes(), especie=sp["nombre"], euros=euros(self.coste_lote(sp))),
                        comprar(sp),
                        ayuda=tr("Engordan en {d} días. El pienso cuesta unos {pienso} al día y en la lonja se paga a unos {precio} el kilo.").format(
                            d=sp["dias_engorde"], pienso=euros(int(round(sp["pienso_dia"] * self.lotes()))), precio=euros(int(round(sp["precio_kg"]))))))
            extra = p.sis.estanque_cuidados.opciones_estanque(refrescar)
            if extra:
                lista.extend(extra)
            lista.append(Opcion(tr("Volver"), cerrar))
            return lista

        m = Menu(app, tr("Tu estanque de engorde"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [lista_p("acuicultura", tr("La acuicultura"),
                    {"normal": tr("normal"), "tranquila": tr("tranquila"), "no": tr("no")},
                    tr("Un estanque de engorde en la lonja: siembras alevines de dorada, lubina o trucha, les das pienso cada día o pagas a quien se lo eche, "
                       "y cuando han engordado los cosechas para venderlos o llevarlos al ahumadero. Con normal, que es lo de serie, pueden enfermar si comen "
                       "mal, y en otoño y en invierno un temporal puede llevarse parte del lote. Con tranquila, no hay enfermedades ni temporales. Con no, no "
                       "hay estanque. En un servidor en línea, si tiene la pesca."))]
