"""La maquinaria agrícola de tu granja: el tractor y la cosechadora, el gasóleo, el desgaste, las averías y alquilarla.

Son máquinas de la granja, no vehículos del mapa: no se conducen por la calle ni cambian el mundo en línea.

- Se compran en el menú de tu granja (menus_granja.py). Cada una tiene su depósito de gasóleo y su estado, de 0 a 100, y
  sus gastos fijos de cada día (el seguro y las revisiones), se use o no.
- Se alquilan a los vecinos por días, pero solo en su temporada (el tractor, en las labores de primavera y otoño; la
  cosechadora, en la siega del verano): fuera de ella nadie la necesita. El gasóleo de esos días se gasta al salir, cada
  día de trabajo gasta estado y el alquiler se cobra al devolverla, en el banco (contenido.ingreso, «vida»).
- Con normal puede averiarse en pleno alquiler (te la devuelven y no cobras lo que faltaba) y, de noche, pueden sifonarte
  el gasóleo del depósito; con sin averías ni robos, no. Una máquina gastada o averiada no sale hasta repararla.
- Si tienes una que sirve para cosechar (la cosechadora), cosechar tu parcela de la cooperativa lleva mucho menos tiempo,
  a cambio de su gasóleo y su desgaste (trabajos_mundo.parcela_cosechar).

Las máquinas (maquinas_campo) y los números y frases (maquinaria_campo) están en evolucion.json, con el editor. Opción «La
maquinaria agrícola» (El campo, la caza y la pesca). En un servidor, con la capacidad «vida». Subsistema
p.sis.maquinaria_campo; el estado en j.maquinaria_campo (estado_maquinaria_campo.py).
"""
import random

from . import contenido, ocio
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("maquinaria_campo", {
    "gasoil_centimos": 105, "desgaste_dia": 2, "estado_min": 30, "dias_max": 7, "reparacion_base": 120, "reparacion_punto": 15,
    "averia_pct": 3, "robo_gasoil_pct": 2, "robo_gasoil_l": 40, "reventa_pct": 50, "cosecha_horas_pct": 35,
    "horas_alquilar": 0.5, "horas_repostar": 0.25, "horas_reparar": 2,
}, {
    "frases_comprada": [tr("Te traen {maquina} a la granja: {euros}. Ya está en la nave, con el depósito vacío.")],
    "frases_alquiler": [tr("Unos vecinos se llevan {maquina} {dias} días para sus labores. Pagarán al devolverla.")],
    "frases_pago": [tr("Los vecinos te devuelven {maquina} y pagan los {dias} días de alquiler: {euros}, al banco.")],
    "frases_averia": [tr("Se rompe {maquina} en pleno alquiler: los vecinos te la devuelven y no cobras lo que faltaba. Habrá que repararla.")],
    "frases_repostada": [tr("Llenas el depósito {del_maquina}: {litros} litros de gasóleo agrícola por {euros}.")],
    "frases_reparada": [tr("El mecánico repasa {maquina}: cambia lo gastado y lo deja a punto por {euros}.")],
    "frases_robo_gasoil": [tr("Por la noche alguien ha sifonado el depósito {del_maquina}: faltan {litros} litros de gasóleo.")],
    "frases_vendida": [tr("Vendes {maquina} a un tratante de maquinaria por {euros}.")],
    "frases_gastos": [tr("No te llegaba para el seguro y las revisiones de tu maquinaria: la deuda sale del banco.")],
    "frases_cosecha": [tr("Cosechas tu parcela con {maquina}: en un rato está todo segado y en el remolque.")],
}, cero=("averia_pct", "robo_gasoil_pct", "reparacion_base", "cosecha_horas_pct", "desgaste_dia"))

MAQUINAS = []          # las de los datos (maquinas_campo): se llenan en configurar()
AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
GRADOS = ("normal", "tranquila", "no")
# Las estaciones de los datos de serie, para el catálogo de traducciones (las de los datos van en español, sin traducir).
EN_TEMPORADA = {"primavera": tr("en primavera"), "verano": tr("en verano"), "otoño": tr("en otoño"), "invierno": tr("en invierno")}


def configurar(datos):
    MAQUINAS[:] = [dict(x) for x in datos.get("maquinas_campo", []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]


def modelo(ident):
    return next((x for x in MAQUINAS if x["id"] == ident), None)


def sonido(m):
    """El motor de la máquina (su campo «sonido» en los datos); sin él, el del tractor."""
    return str(m.get("sonido") or "motor_tractor")


def num(x, k, serie=0.0):
    try:
        v = x.get(k)
        return float(serie if v is None or v == "" else v)
    except (TypeError, ValueError):
        return float(serie)


def del_(m):
    """«del tractor», «de la cosechadora»: como lo dicen los datos."""
    return str(m.get("del") or tr("de {maquina}").format(maquina=m["nombre"]))


def litros_txt(n):
    n = float(n or 0)
    return str(int(round(n))) if abs(n - round(n)) < 0.05 else f"{n:.1f}"


@registrar
class MaquinariaCampo(Subsistema):
    nombre = "maquinaria_campo"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def grado(self):
        g = self.p.cfg["maquinaria_campo"]
        return g if g in GRADOS else "normal"

    def si(self):
        p = self.p
        return self.grado() != "no" and bool(p.cfg["granja"]) and bool(p.j.mundo_vida.granja) and contenido.permite(p, "maquinaria_campo")

    def st(self):
        return self.j.maquinaria_campo

    def maquina(self, ident):
        """Lo tuyo de esa máquina ({"estado", "gasoil", "averiada", "alquiler"}), o None si no la tienes."""
        x = (self.st().maquinas or {}).get(ident)
        return x if isinstance(x, dict) else None

    def tuyas(self):
        return [m for m in MAQUINAS if self.maquina(m["id"]) is not None]

    def _stat(self, k, n=1):
        self.st().stats = dict(self.st().stats or {}, **{k: int((self.st().stats or {}).get(k, 0) or 0) + int(n)})

    def _precio_gasoil(self, litros):
        return max(0, int(round(float(litros) * AJ("gasoil_centimos") / 100.0)))

    # ------------------------------------------------------------------ comprar y vender
    def comprar(self, ident):
        p, m = self.p, modelo(ident)
        if m is None or self.maquina(ident) is not None:
            return tr("Ya tienes esa máquina en la granja.")
        precio = int(num(m, "precio"))
        if not p.pagar(precio):
            return ""
        self.st().maquinas = dict(self.st().maquinas or {}, **{ident: {"estado": 100.0, "gasoil": 0.0, "averiada": False, "alquiler": {}}})
        self._stat("compradas")
        p.son(sonido(m), vol=0.6)
        return AJ.frase("frases_comprada", rng=AZAR, maquina=m["nombre"], euros=euros(precio))

    def valor_venta(self, ident):
        m, x = modelo(ident), self.maquina(ident)
        if m is None or x is None:
            return 0
        estado = float(x.get("estado", 0) or 0) * (0.6 if x.get("averiada") else 1.0)
        return max(1, int(round(num(m, "precio") * AJ("reventa_pct") / 100.0 * estado / 100.0)))

    def vender(self, ident):
        p, m, x = self.p, modelo(ident), self.maquina(ident)
        if m is None or x is None:
            return tr("No tienes esa máquina.")
        if x.get("alquiler"):
            return tr("No puedes venderla mientras la tienen alquilada.")
        importe = self.valor_venta(ident)
        st = self.st()
        st.maquinas = {k: v for k, v in (st.maquinas or {}).items() if k != ident}
        contenido.ingreso(p, "vida", importe)
        p.j.banco += importe
        self._stat("vendidas")
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_vendida", rng=AZAR, maquina=m["nombre"], euros=euros(importe))

    # ------------------------------------------------------------------ el gasóleo y el taller
    def falta_gasoil(self, ident):
        m, x = modelo(ident), self.maquina(ident)
        return max(0.0, num(m, "deposito") - float(x.get("gasoil", 0) or 0)) if m and x else 0.0

    def repostar(self, ident):
        p, m, x = self.p, modelo(ident), self.maquina(ident)
        if m is None or x is None:
            return tr("No tienes esa máquina.")
        falta = self.falta_gasoil(ident)
        if falta < 0.5:
            return tr("El depósito ya está lleno.")
        coste = self._precio_gasoil(falta)
        if not p.pagar(coste):
            return ""
        x["gasoil"] = num(m, "deposito")
        p.pasar_horas(AJ("horas_repostar"))
        p.son("repostar", cat="interfaz")
        return AJ.frase("frases_repostada", rng=AZAR, del_maquina=del_(m), litros=litros_txt(falta), euros=euros(coste))

    def coste_reparar(self, ident):
        x = self.maquina(ident)
        if x is None:
            return 0
        return int(round(AJ("reparacion_base") + max(0.0, 100.0 - float(x.get("estado", 100) or 0)) * AJ("reparacion_punto")))

    def reparar(self, ident):
        p, m, x = self.p, modelo(ident), self.maquina(ident)
        if m is None or x is None:
            return tr("No tienes esa máquina.")
        if x.get("alquiler"):
            return tr("La tienen alquilada: se repara cuando vuelva.")
        if float(x.get("estado", 100) or 0) >= 99.5 and not x.get("averiada"):
            return tr("No le hace falta ningún arreglo.")
        coste = self.coste_reparar(ident)
        if not p.pagar(coste):
            return ""
        x.update(estado=100.0, averiada=False)
        p.pasar_horas(AJ("horas_reparar"))
        self._stat("reparaciones")
        p.son("martillo", cat="interfaz")
        return AJ.frase("frases_reparada", rng=AZAR, maquina=m["nombre"], euros=euros(coste))

    # ------------------------------------------------------------------ el alquiler
    def temporada(self, m):
        return ocio.estacion(self.p)[0] in (m.get("temporada") or [])

    def motivo_alquiler(self, ident, dias):
        """Por qué no se puede alquilar ahora; cadena vacía si se puede."""
        m, x = modelo(ident), self.maquina(ident)
        if m is None or x is None:
            return tr("No tienes esa máquina.")
        if x.get("alquiler"):
            return tr("Ya la tienen alquilada.")
        if not self.temporada(m):
            return tr("No es su temporada: ahora ningún vecino la necesita.")
        if x.get("averiada"):
            return tr("Está averiada: hay que repararla antes.")
        if float(x.get("estado", 0) or 0) < AJ("estado_min"):
            return tr("Está muy gastada: hay que repararla antes.")
        if float(x.get("gasoil", 0) or 0) + 1e-6 < num(m, "consumo_dia") * dias:
            return tr("No tiene gasóleo para tantos días: llena el depósito.")
        return ""

    def alquilar(self, ident, dias):
        p, m, x = self.p, modelo(ident), self.maquina(ident)
        dias = max(1, min(AJ.entero("dias_max"), int(dias)))
        motivo = self.motivo_alquiler(ident, dias)
        if motivo:
            p.app.son("error")
            return motivo
        x["gasoil"] = round(float(x.get("gasoil", 0) or 0) - num(m, "consumo_dia") * dias, 2)
        x["alquiler"] = {"dias": dias, "hechos": 0}
        p.pasar_horas(AJ("horas_alquilar"))
        self._stat("alquileres")
        p.son(sonido(m), vol=0.5)
        return AJ.frase("frases_alquiler", rng=AZAR, maquina=m["nombre"], dias=dias)

    def dias_que_quedan(self, ident):
        alq = (self.maquina(ident) or {}).get("alquiler") or {}
        return max(0, int(alq.get("dias", 0) or 0) - int(alq.get("hechos", 0) or 0))

    # ------------------------------------------------------------------ cosechar tu parcela
    def cosechadora_lista(self):
        """La máquina tuya que sirve para cosechar y está en casa, entera y con gasóleo, o None."""
        for m in self.tuyas():
            x = self.maquina(m["id"])
            if m.get("cosecha") and not x.get("alquiler") and not x.get("averiada") and float(x.get("estado", 0) or 0) >= AJ("estado_min") \
                    and float(x.get("gasoil", 0) or 0) >= num(m, "consumo_dia") / 2:
                return m
        return None

    def horas_cosechar(self, horas):
        """Las horas de cosechar tu parcela: muchas menos con tu cosechadora, que gasta medio día de gasóleo y de desgaste."""
        if not self.si():
            return horas
        m = self.cosechadora_lista()
        if m is None:
            return horas
        x = self.maquina(m["id"])
        x["gasoil"] = round(float(x["gasoil"]) - num(m, "consumo_dia") / 2, 2)
        x["estado"] = max(0.0, float(x.get("estado", 100)) - AJ("desgaste_dia") / 2)
        self._stat("cosechas")
        self.p.son(sonido(m), vol=0.5)
        self.p.decir(AJ.frase("frases_cosecha", rng=AZAR, maquina=m["nombre"]))
        return horas * AJ("cosecha_horas_pct") / 100.0

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        if not self.si() or not self.tuyas():
            return
        p = self.p
        gastos = sum(int(num(m, "gasto_dia")) for m in self.tuyas())
        if gastos > 0:
            p.j.banco -= gastos
            if p.j.banco < 0 and not self.st().aviso_gastos:
                self.st().aviso_gastos = True
                p.decir(AJ.frase("frases_gastos", rng=azar))
            elif p.j.banco >= 0:
                self.st().aviso_gastos = False
        for m in self.tuyas():
            x = self.maquina(m["id"])
            alq = x.get("alquiler") or {}
            if alq:
                self._dia_de_alquiler(m, x, alq, azar)
            elif self.grado() == "normal" and float(x.get("gasoil", 0) or 0) > 0 and azar.random() * 100 < AJ("robo_gasoil_pct"):
                robado = min(float(x["gasoil"]), AJ("robo_gasoil_l"))
                x["gasoil"] = round(float(x["gasoil"]) - robado, 2)
                self._stat("robos")
                p.decir(AJ.frase("frases_robo_gasoil", rng=azar, del_maquina=del_(m), litros=litros_txt(robado)))

    def _dia_de_alquiler(self, m, x, alq, azar):
        p = self.p
        hechos, dias = int(alq.get("hechos", 0) or 0) + 1, int(alq.get("dias", 1) or 1)
        x["estado"] = max(0.0, float(x.get("estado", 100)) - AJ("desgaste_dia"))
        if self.grado() == "normal" and azar.random() * 100 < AJ("averia_pct") * (2.0 if float(x["estado"]) < 50 else 1.0):
            pago = int(num(m, "alquiler_dia")) * (hechos - 1)
            x.update(averiada=True, alquiler={})
            self._cobrar(pago, m)
            self._stat("averias")
            p.son("averia_encendido", vol=0.6)
            p.decir(AJ.frase("frases_averia", rng=azar, maquina=m["nombre"]))
            return
        if hechos < dias:
            x["alquiler"] = {"dias": dias, "hechos": hechos}
            return
        x["alquiler"] = {}
        pago = self._cobrar(int(num(m, "alquiler_dia")) * dias, m)
        p.decir(AJ.frase("frases_pago", rng=azar, maquina=m["nombre"], dias=dias, euros=euros(pago)))

    def _cobrar(self, n, m):
        """Cobra el alquiler de una máquina: se apunta en el cuaderno de campo, como lo demás que te pagan del campo."""
        n = self.p.sis.registro_productos.al_vender("maquinaria", tr("Alquiler de la máquina: {maquina}").format(maquina=m["nombre"]), int(n))
        if n > 0:
            contenido.ingreso(self.p, "vida", n)
            self.p.j.banco += n
            self._stat("euros", n)
        return n

    # ------------------------------------------------------------------ textos y menús
    def estado_txt(self, ident):
        m, x = modelo(ident), self.maquina(ident)
        partes = [tr("{maquina}: estado {n} de 100, {litros} de {deposito} litros de gasóleo").format(
            maquina=m["nombre"][:1].upper() + m["nombre"][1:], n=int(x.get("estado", 0) or 0), litros=litros_txt(x.get("gasoil", 0)), deposito=litros_txt(num(m, "deposito")))]
        if x.get("alquiler"):
            partes.append(tr("alquilada, le quedan {n} días").format(n=self.dias_que_quedan(ident)))
        elif x.get("averiada"):
            partes.append(tr("averiada"))
        return ", ".join(partes)

    def opciones_campo(self, Opcion_):
        """En «El campo» del móvil: cómo está cada máquina (se maneja en el menú de tu granja)."""
        if not self.si():
            return []
        return [Opcion_(lambda m=m: self.estado_txt(m["id"]), ayuda=tr("Tu maquinaria se compra, se reposta, se repara y se alquila en el menú de tu granja."))
                for m in self.tuyas()]

    def opciones_granja(self, Opcion_, refrescar=lambda: None):
        if not self.si() or not MAQUINAS:
            return []
        n = len(self.tuyas())
        return [Opcion_(lambda: tr("La maquinaria agrícola: tienes {n}").format(n=n) if n else tr("La maquinaria agrícola: comprar un tractor o una cosechadora"),
                        lambda: self.menu(refrescar),
                        ayuda=tr("Compra maquinaria para la granja, llénale el depósito, llévala al taller y alquílala a los vecinos en su temporada. Con tu "
                                 "cosechadora, cosechar tu parcela lleva mucho menos tiempo."))]

    def menu(self, refrescar=lambda: None):
        p, app = self.p, self.p.app

        def hacer(fn, *args):
            def f():
                t = fn(*args)
                if t:
                    app.decir(t, True)
                m_.refrescar(False)
                refrescar()
            return f

        def ops():
            res = []
            for m in MAQUINAS:
                ident, x = m["id"], self.maquina(m["id"])
                cuando = ", ".join(EN_TEMPORADA.get(e, e) for e in (m.get("temporada") or []))
                if x is None:
                    res.append(Opcion(tr("Comprar {maquina}: {euros}").format(maquina=m["nombre"], euros=euros(int(num(m, "precio")))), hacer(self.comprar, ident),
                                      callado=True,
                                      ayuda=tr("Los vecinos la alquilan a {alquiler} el día {cuando}. Gasta {litros} litros de gasóleo al día de trabajo, y el seguro y "
                                               "las revisiones cuestan {gasto} cada día.").format(
                                          alquiler=euros(int(num(m, "alquiler_dia"))), cuando=cuando, litros=litros_txt(num(m, "consumo_dia")),
                                          gasto=euros(int(num(m, "gasto_dia"))))))
                    continue
                res.append(Opcion(lambda i=ident: self.estado_txt(i), ayuda=tr("Cómo está. Intro lo vuelve a leer.")))
                if x.get("alquiler"):
                    continue
                if self.falta_gasoil(ident) >= 0.5:
                    res.append(Opcion(tr("Llenar el depósito {del_maquina}: {euros}").format(del_maquina=del_(m), euros=euros(self._precio_gasoil(self.falta_gasoil(ident)))),
                                      hacer(self.repostar, ident), callado=True,
                                      ayuda=tr("{litros} litros de gasóleo agrícola.").format(litros=litros_txt(self.falta_gasoil(ident)))))
                if float(x.get("estado", 100) or 0) < 99.5 or x.get("averiada"):
                    res.append(Opcion(tr("Llevar {maquina} al taller: {euros}").format(maquina=m["nombre"], euros=euros(self.coste_reparar(ident))),
                                      hacer(self.reparar, ident), callado=True, ayuda=tr("La deja como nueva y le quita la avería, si la tiene.")))
                for dias in sorted({1, 3, AJ.entero("dias_max")}):
                    motivo = self.motivo_alquiler(ident, dias)
                    texto = tr("Alquilar {maquina} {dias} días: {euros}").format(maquina=m["nombre"], dias=dias, euros=euros(int(num(m, "alquiler_dia")) * dias))
                    res.append(Opcion(texto if not motivo else tr("{texto}. Ahora no: {motivo}").format(texto=texto, motivo=motivo.rstrip(".")),
                                      hacer(self.alquilar, ident, dias), callado=True,
                                      ayuda=tr("Solo {cuando}. Pagan al devolverla; cada día de trabajo la desgasta y puede romperse.").format(cuando=cuando)))
                res.append(Opcion(tr("Vender {maquina}: {euros}").format(maquina=m["nombre"], euros=euros(self.valor_venta(ident))), hacer(self.vender, ident),
                                  callado=True, ayuda=tr("Un tratante te la compra según cómo esté.")))
            return res + [Opcion(tr("Volver"), lambda: app.cerrar(m_), ayuda=tr("Vuelve a tu granja. También sirve Escape."))]
        m_ = Menu(app, tr("La maquinaria agrícola"), ops)
        app.abrir(m_)
        return m_


def opciones(lista_p):
    return [lista_p("maquinaria_campo", tr("La maquinaria agrícola"), {"normal": tr("normal"), "tranquila": tr("sin averías ni robos"), "no": tr("no")},
                    tr("En el menú de tu granja compras un tractor o una cosechadora: le llenas el depósito, la llevas al taller y la alquilas a los vecinos por "
                       "días en su temporada, cobrando al devolverla. Cada máquina tiene su seguro y sus revisiones cada día. Con tu cosechadora, cosechar tu "
                       "parcela lleva mucho menos tiempo. Con normal, que es lo de serie, puede romperse en pleno alquiler y de noche pueden robarte el gasóleo; "
                       "con sin averías ni robos, no. Con no, no hay maquinaria. En un servidor en línea, con la vida diaria encendida."),
                    depende="granja")]
