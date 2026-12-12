"""Lo que se oye trabajando de taxista o de repartidor (opción «charla_pasajeros»: normal, pocas, muchas o no).

En el trabajo de taxista (trabajos.py), cuando el cliente sube y te dice a dónde va, a veces los pasajeros hablan durante
el viaje: unas frases, una tras otra, con el sonido de la charla. Al repartir (mensajería o pizzas), quien abre la puerta
a veces habla por teléfono. Algunas conversaciones traen un dato (pistas_pasajeros): alguien del casino que suelta lo que
no debe, un golpe que se prepara, cómo se deciden los concursos. Los datos quedan en el móvil unos días y sirven:

- los del casino, en el casino: juegas siguiendo el dato, con más posibilidades de ganar (o no: quizá ya lo arreglaron);
- los de la policía, en una comisaría: lo cuentas, cobras una recompensa y los vecinos te aprecian algo más;
- los de los concursos, en las licitaciones de tu empresa (licitaciones.py): denuncias la trampa de un rival o afinas tu
  oferta. También el pescadero de la lonja te pasa alguno (puesto_mercado.py).

El estado, en j.charla_pasajeros (estado_vida_honrada.py). Los números y las frases, las conversaciones y los datos, en
data/datos/vida_honrada.json (ajuste_charla_pasajeros, charlas_pasajeros y pistas_pasajeros) y en el editor."""
import random

from . import vida_honrada as VH
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_charla_pasajeros", {
    "charla_pct": 55, "pocas_mult": 0.4, "muchas_mult": 1.8, "pista_pct": 30, "primera_seg": 3, "entre_seg": 7,
    "reparto_pct": 30, "pistas_max": 5, "casino_apuesta": 100, "policia_prestigio": 2,
}, {
    "frases_pista": [tr("Te quedas con el dato: {resumen}. Lo tienes en el móvil, en Vida honrada, Lo que oyes trabajando.")],
    "frases_casino_gana": [tr("Juegas siguiendo lo que oíste: {resumen}. ¡Sale! Ganas {euros}.")],
    "frases_casino_pierde": [tr("Juegas siguiendo lo que oíste, pero hoy no sale. Pierdes {euros}. Quizá ya lo habían arreglado.")],
    "frases_policia": [tr("Cuentas a la policía lo que oíste: {resumen}. Toman nota, te dan las gracias y {euros} de recompensa.")],
    "frases_reparto": [tr("Al entregar, quien abre la puerta habla por teléfono sin cortarse: «{linea}»")],
}, cero=("charla_pct", "pista_pct", "reparto_pct", "policia_prestigio", "primera_seg"))

REPARTO = ("paqueteria", "pizzas")
USOS = ("casino", "policia", "licitacion")


def nivel(p):
    return VH.nivel(p, "charla_pasajeros")


def _prob(p, k):
    return min(100.0, AJ(k) * {"pocas": AJ("pocas_mult"), "muchas": AJ("muchas_mult")}.get(nivel(p), 1.0) * p.sis.estilos.factor("charla"))


@registrar
class CharlaPasajeros(Subsistema):
    nombre = "charla_pasajeros"

    def __init__(self, p):
        super().__init__(p)
        self._viaje = None          # el viaje de taxi en curso: (trabajo, destino)
        self._lineas = []           # lo que queda por oír de la conversación
        self._t = 0.0
        self._pista = ""
        self._reparto = None        # (trabajo, entregas hechas) del reparto en curso

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.charla_pasajeros

    def activo(self):
        return nivel(self.p) != "no"

    # ------------------------------------------------------------------ durante el trabajo
    def _al_tiempo(self, minutos=0.0, dt=0.0, **_):
        t = getattr(self.p, "trabajo", None)
        if not t or not self.activo():
            self._viaje, self._lineas, self._reparto = None, [], None
            return
        tipo = t.get("tipo")
        if tipo == "taxi":
            clave = (id(t), id(t.get("lugar"))) if t.get("fase") == "llevar" else None
            if clave != self._viaje:
                self._viaje, self._lineas, self._pista = clave, [], ""
                if clave is not None:
                    self.empezar("taxi")
            if self._lineas:
                self._t -= dt
                if self._t <= 0:
                    self._siguiente()
        elif tipo in REPARTO:
            hechas = int(t.get("hechas", 0))
            if self._reparto is not None and self._reparto[0] == id(t) and hechas > self._reparto[1]:
                self.en_la_puerta()
            self._reparto = (id(t), hechas)

    def _elegir(self, trabajo, rng):
        ops = [c for c in VH.tabla("charlas") if trabajo in (c.get("trabajos") or ["taxi"]) and c.get("lineas")]
        con = [c for c in ops if VH.ficha("pistas", c.get("pista")) and not self.tiene(c["pista"])]
        sin = [c for c in ops if not c.get("pista")]
        if con and (rng.random() * 100 < AJ("pista_pct") or not sin):
            return rng.choice(con)
        return rng.choice(sin) if sin else None

    def empezar(self, trabajo="taxi", rng=random):
        """Al subir el cliente: puede que hablen por el camino."""
        if rng.random() * 100 >= _prob(self.p, "charla_pct"):
            return None
        c = self._elegir(trabajo, rng)
        if c is None:
            return None
        self._lineas = [str(x) for x in c["lineas"] if str(x).strip()]
        self._pista = c.get("pista") or ""
        self._t = AJ("primera_seg")
        self.st.oidas += 1
        return c

    def _siguiente(self):
        p = self.p
        linea = self._lineas.pop(0)
        p.son("charla", cat="interfaz", vol=0.5)
        p.decir(linea)
        if self._lineas:
            self._t = AJ("entre_seg")
        elif self._pista:
            self.dar_pista(self._pista)
            self._pista = ""

    def en_la_puerta(self, rng=random):
        """Al entregar un reparto: quien abre puede estar hablando por teléfono."""
        if rng.random() * 100 >= _prob(self.p, "reparto_pct"):
            return None
        c = self._elegir("reparto", rng)
        if c is None:
            return None
        self.st.oidas += 1
        self.p.son("charla", cat="interfaz", vol=0.5)
        self.p.decir(AJ.frase("frases_reparto", linea=" ".join(str(x) for x in c["lineas"])))
        if c.get("pista"):
            self.dar_pista(c["pista"])
        return c

    # ------------------------------------------------------------------ los datos
    def tiene(self, ident):
        return any(x.get("id") == ident for x in self.st.pistas)

    def dar_pista(self, ident, decir=True):
        """Apunta un dato que sirve (también lo usa el pescadero del mercado, puesto_mercado.py)."""
        p = self.p
        f = VH.ficha("pistas", ident)
        if f is None or self.tiene(ident) or not self.activo():
            return False
        self.st.pistas = (self.st.pistas + [{"id": ident, "hasta": p.dia + int(VH.num(f, "dias", 3))}])[-AJ.entero("pistas_max"):]
        if decir:
            p.son("notificacion", cat="interfaz")
            p.decir(AJ.frase("frases_pista", resumen=f.get("resumen", "")))
        return True

    def pistas(self, uso=None):
        out = []
        for x in self.st.pistas:
            f = VH.ficha("pistas", x.get("id"))
            if f is not None and int(x.get("hasta", -1)) >= self.p.dia and (uso is None or f.get("uso") == uso):
                out.append(f)
        return out

    def gastar(self, ident):
        if not self.tiene(ident):
            return False
        self.st.pistas = [x for x in self.st.pistas if x.get("id") != ident]
        self.st.usadas += 1
        return True

    def jugar_casino(self, ident, rng=random):
        p = self.p
        f = VH.ficha("pistas", ident)
        apuesta = AJ.entero("casino_apuesta")
        if f is None or not p.pagar(apuesta):
            return None
        self.gastar(ident)
        if rng.random() * 100 < VH.num(f, "acierto_pct"):
            premio = int(apuesta * VH.num(f, "multiplica", 2))
            p.dar_dinero(premio)
            p.son("tragaperras_premio", cat="interfaz")
            texto = AJ.frase("frases_casino_gana", resumen=f.get("resumen", ""), euros=euros(premio))
        else:
            p.son("ruleta", cat="interfaz")
            texto = AJ.frase("frases_casino_pierde", euros=euros(apuesta))
        p.app.decir(texto, True)
        return texto

    def contar_policia(self, ident):
        p = self.p
        f = VH.ficha("pistas", ident)
        if f is None or not self.gastar(ident):
            return None
        valor = int(VH.num(f, "valor"))
        p.dar_dinero(valor)
        p.cambiar_ciudadania(AJ("policia_prestigio"))
        texto = AJ.frase("frases_policia", resumen=f.get("resumen", ""), euros=euros(valor))
        p.app.decir(texto, True)
        return texto

    def _al_dia(self, dia):
        self.st.pistas = [x for x in self.st.pistas if int(x.get("hasta", -1)) >= dia]

    # ------------------------------------------------------------------ los menús
    def opciones_lugar(self, l):
        if not self.activo():
            return []
        if l.tipo == "casino":
            return [Opcion(tr("Jugar siguiendo lo que oíste: {r}. Apuestas {e}").format(r=f.get("resumen", ""), e=euros(AJ.entero("casino_apuesta"))),
                           (lambda i=f["id"]: self.jugar_casino(i)), callado=True,
                           ayuda=tr("Un dato que oíste trabajando. Con él ganas más a menudo que a ciegas, pero no siempre: quizá ya lo han arreglado. Se usa una vez."))
                    for f in self.pistas("casino")]
        if l.tipo == "comisaria":
            return [Opcion(tr("Contar a la policía lo que oíste: {r}").format(r=f.get("resumen", "")), (lambda i=f["id"]: self.contar_policia(i)), callado=True,
                           ayuda=tr("Te dan una recompensa y los vecinos te aprecian algo más. Se cuenta una vez."))
                    for f in self.pistas("policia")]
        return []

    _DONDE = {"casino": tr("Sirve en el casino."), "policia": tr("Se cuenta en una comisaría, por una recompensa."),
              "licitacion": tr("Sirve en los concursos de tu empresa: en el móvil, Vida honrada, Licitaciones.")}

    def menu(self):
        p, app = self.p, self.p.app

        def ops():
            out = [Opcion(tr("{r}. Hasta el día {d}").format(r=f.get("resumen", "").capitalize(), d=next(int(x["hasta"]) for x in self.st.pistas if x["id"] == f["id"])),
                          ayuda=self._DONDE.get(f.get("uso"), "")) for f in self.pistas()]
            if not out:
                out.append(Opcion(tr("No tienes ningún dato ahora"), ayuda=tr("Se oyen trabajando de taxista o de repartidor, y te los cuenta el pescadero si te tiene confianza.")))
            out.append(Opcion(tr("Conversaciones oídas: {n}. Datos usados: {u}").format(n=self.st.oidas, u=self.st.usadas), ayuda=tr("Lo que llevas oído trabajando.")))
            return out + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás."))]
        m = Menu(app, tr("Lo que oyes trabajando"), ops)
        app.abrir(m)

    def hay_movil(self):
        return self.activo() and bool(self.st.pistas or self.st.oidas)

    def opciones_movil(self):
        if not self.hay_movil():
            return []
        return [Opcion(lambda: tr("Lo que oyes trabajando: {n} datos").format(n=len(self.pistas())), self.menu,
                       ayuda=tr("Los datos que has oído de taxista o de repartidor y aún sirven, y dónde usar cada uno."))]
