"""La maquinaria agrícola de la granja: comprar tractor o cosechadora, repostar, reparar, alquilar a los vecinos y vender.

- En «Tu granja» se compra la máquina (los modelos y sus números están en datos: maquinas_campo, con su ajuste en
  evolucion.json). Cada máquina tiene depósito de gasóleo y estado (0-100).
- El alquiler se cobra al terminar los días pactados y entra en el banco con ingreso auditado (contenido.ingreso,
  «vida»). El gasóleo de los días alquilados se descuenta al empezar y el uso gasta estado.
- En modo normal puede averiarse una máquina en alquiler (se pierde lo que quede del alquiler hasta repararla) y pueden
  robar gasóleo del depósito por la noche. En modo tranquila no pasan esas cosas.
- La opción «La maquinaria agrícola» admite normal, tranquila o no; en un servidor va con la capacidad «vida».
Subsistema p.sis.maquinaria_campo; estado en j.maquinaria_campo (estado_maquinaria_campo.py).
"""
import random

from . import contenido
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("maquinaria_campo", {
    "gasoil_precio": 1.25,
    "desgaste_dia": 2.0,
    "estado_min": 30,
    "dias_max": 7,
    "reparacion_base": 80,
    "reparacion_punto": 12,
    "averia_pct": 3,
    "robo_gasoil_pct": 2,
    "robo_gasoil_l": 25,
    "horas_alquilar": 0.5,
    "horas_repostar": 0.25,
    "horas_reparar": 1.0,
}, {
    "frases_comprada": ["Compras {maquina}: te cuesta {euros}. Queda en la granja, lista para trabajar."],
    "frases_ya_tienes": ["Ya tienes {maquina} en la granja."],
    "frases_sin_maquina": ["No tienes esa máquina."],
    "frases_alquilada": ["{maquina} está alquilada: quedan {dias} días."],
    "frases_averiada": ["{maquina} está averiada: repárala antes de alquilarla."],
    "frases_sin_estado": ["{maquina} está demasiado gastada (estado {estado}): repárala antes de alquilarla."],
    "frases_sin_gasoil": ["A {maquina} le falta gasóleo para {dias} días: hacen falta {litros} litros y tiene {hay}."],
    "frases_alquiler": ["Alquilas {maquina} a unos vecinos por {dias} días. Ya tiene el gasóleo descontado."],
    "frases_pago": ["Los vecinos devuelven {maquina} y pagan el alquiler de {dias} días: {euros}, al banco."],
    "frases_averia": ["{maquina} se avería en pleno alquiler: los vecinos la devuelven y no cobras lo que faltaba."],
    "frases_repostada": ["Llenas el depósito de {maquina}: {litros} litros por {euros}."],
    "frases_deposito_lleno": ["El depósito de {maquina} ya está lleno."],
    "frases_reparada": ["Reparas {maquina}: vuelve a estar como nueva por {euros}."],
    "frases_sin_reparacion": ["{maquina} no necesita reparación: está entera."],
    "frases_sin_averia": ["{maquina} no está averiada."],
    "frases_robo_gasoil": ["Por la noche alguien ha sifonado el depósito de {maquina}: faltan {litros} litros de gasóleo."],
    "frases_vendida": ["Vendes {maquina} por {euros}."],
    "frases_en_alquiler_vender": ["No puedes vender {maquina} mientras está alquilada."],
})

MAQUINAS = []
AZAR = random.Random()


def maquinas_de(datos):
    return [dict(x) for x in (datos.get("maquinas_campo") or []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]


@registrar
class MaquinariaCampo(Subsistema):
    nombre = "maquinaria_campo"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def modo(self):
        m = self.p.cfg["maquinaria_campo"]
        return m if m in ("normal", "tranquila", "no") else "normal"

    def si(self):
        p = self.p
        return (self.modo() != "no" and bool(p.cfg["granja"]) and bool(p.j.mundo_vida.granja)
                and contenido.permite(p, "maquinaria_campo"))

    def st(self):
        return self.p.j.maquinaria_campo

    def maquinas(self):
        return maquinas_de(self.p.datos)

    def modelo(self, ident):
        return next((x for x in self.maquinas() if x.get("id") == ident), None)

    def tengo(self, ident):
        return dict((self.st().maquinas or {}).get(ident) or {})

    def _stat(self, que, n=1):
        st = self.st()
        if not isinstance(st.stats, dict):
            st.stats = {}
        st.stats[que] = int(st.stats.get(que, 0) or 0) + int(n)

    def _guardar(self, ident, datos):
        st = self.st()
        if not isinstance(st.maquinas, dict):
            st.maquinas = {}
        st.maquinas[ident] = dict(datos)

    def _quitar(self, ident):
        if isinstance(self.st().maquinas, dict):
            self.st().maquinas.pop(ident, None)

    # ------------------------------------------------------------------ compra y venta
    def comprar(self, ident):
        p, mod = self.p, self.modelo(ident)
        if not self.si() or not mod:
            return 0
        if self.tengo(ident):
            p.decir(AJ.frase("frases_ya_tienes", maquina=mod["nombre"]), True)
            return 0
        precio = int(mod.get("precio", 0) or 0)
        if not p.pagar(precio):
            return 0
        self._guardar(ident, {"estado": 100.0, "gasoil": 0.0, "averiada": False, "alquiler": {}})
        self._stat("compradas")
        p.son("dinero", cat="interfaz")
        p.decir(AJ.frase("frases_comprada", maquina=mod["nombre"], euros=euros(precio)), True)
        return 1

    def valor_venta(self, ident):
        m, x = self.modelo(ident), self.tengo(ident)
        if not m or not x:
            return 0
        return max(1, int(round(float(m.get("precio_reventa", 0) or 0) * float(x.get("estado", 0) or 0) / 100.0)))

    def vender(self, ident):
        p, m, x = self.p, self.modelo(ident), self.tengo(ident)
        if not self.si() or not m or not x:
            return 0
        if x.get("alquiler"):
            p.decir(AJ.frase("frases_en_alquiler_vender", maquina=m["nombre"]), True)
            return 0
        importe = self.valor_venta(ident)
        self._quitar(ident)
        contenido.ingreso(p, "vida", importe)
        p.dar_dinero(importe)
        self._stat("vendidas")
        p.decir(AJ.frase("frases_vendida", maquina=m["nombre"], euros=euros(importe)), True)
        return importe

    # ------------------------------------------------------------------ repostar y reparar
    def coste_repostar(self, ident):
        m, x = self.modelo(ident), self.tengo(ident)
        if not m or not x:
            return 0
        falta = max(0.0, float(m.get("capacidad_gasoil", 0) or 0) - float(x.get("gasoil", 0) or 0))
        return int(round(falta * AJ("gasoil_precio")))

    def repostar(self, ident):
        p, m, x = self.p, self.modelo(ident), self.tengo(ident)
        if not self.si() or not m or not x:
            return 0
        cap = float(m.get("capacidad_gasoil", 0) or 0)
        hay = float(x.get("gasoil", 0) or 0)
        falta = max(0.0, cap - hay)
        if falta <= 0.01:
            p.decir(AJ.frase("frases_deposito_lleno", maquina=m["nombre"]), True)
            return 0
        coste = int(round(falta * AJ("gasoil_precio")))
        if not p.pagar(coste):
            return 0
        self._guardar(ident, dict(x, gasoil=cap))
        p.pasar_horas(AJ("horas_repostar"))
        self._stat("repostados")
        p.decir(AJ.frase("frases_repostada", maquina=m["nombre"], litros=round(falta, 1), euros=euros(coste)), True)
        return 1

    def coste_reparar(self, ident):
        x = self.tengo(ident)
        if not x:
            return 0
        estado = float(x.get("estado", 100) or 0)
        coste = AJ("reparacion_base") + max(0.0, 100.0 - estado) * AJ("reparacion_punto")
        return max(1, int(round(coste)))

    def reparar(self, ident):
        p, m, x = self.p, self.modelo(ident), self.tengo(ident)
        if not self.si() or not m or not x:
            return 0
        estado = float(x.get("estado", 100) or 0)
        if estado >= 99.9 and not x.get("averiada"):
            p.decir(AJ.frase("frases_sin_reparacion", maquina=m["nombre"]), True)
            return 0
        coste = self.coste_reparar(ident)
        if not p.pagar(coste):
            return 0
        self._guardar(ident, dict(x, estado=100.0, averiada=False))
        p.pasar_horas(AJ("horas_reparar"))
        self._stat("reparaciones")
        p.decir(AJ.frase("frases_reparada", maquina=m["nombre"], euros=euros(coste)), True)
        return 1

    # ------------------------------------------------------------------ alquiler
    def dias_alquiler(self, ident):
        x = self.tengo(ident)
        return int((x.get("alquiler") or {}).get("dias", 0) or 0) - int((x.get("alquiler") or {}).get("hechos", 0) or 0) if x.get("alquiler") else 0

    def puede_alquilar(self, ident, dias=1):
        m, x = self.modelo(ident), self.tengo(ident)
        if not m or not x:
            return tr("No tienes esa máquina.")
        if x.get("alquiler"):
            return AJ.frase("frases_alquilada", maquina=m["nombre"], dias=max(0, self.dias_alquiler(ident)))
        if x.get("averiada"):
            return AJ.frase("frases_averiada", maquina=m["nombre"])
        if float(x.get("estado", 0) or 0) < AJ("estado_min"):
            return AJ.frase("frases_sin_estado", maquina=m["nombre"], estado=int(x.get("estado", 0) or 0))
        falta = float(m.get("consumo_dia", 0) or 0) * int(dias)
        hay = float(x.get("gasoil", 0) or 0)
        if hay + 1e-9 < falta:
            return AJ.frase("frases_sin_gasoil", maquina=m["nombre"], dias=int(dias), litros=round(falta, 1), hay=round(hay, 1))
        return ""

    def alquilar(self, ident, dias=1):
        p, m, x = self.p, self.modelo(ident), self.tengo(ident)
        if not self.si() or not m or not x:
            return 0
        dias = max(1, min(int(AJ.entero("dias_max")), int(dias)))
        motivo = self.puede_alquilar(ident, dias)
        if motivo:
            p.decir(motivo, True)
            return 0
        gasto = round(float(m.get("consumo_dia", 0) or 0) * dias, 2)
        self._guardar(ident, dict(x, gasoil=round(float(x.get("gasoil", 0) or 0) - gasto, 2),
                                  alquiler={"dias": dias, "hechos": 0}))
        p.pasar_horas(AJ("horas_alquilar"))
        self._stat("alquileres")
        p.decir(AJ.frase("frases_alquiler", maquina=m["nombre"], dias=dias), True)
        return 1

    def _al_dia(self, dia=None):
        p, st = self.p, self.st()
        if not self.si():
            return
        for ident in list((st.maquinas or {}).keys()):
            m, x = self.modelo(ident), self.tengo(ident)
            if not m or not x:
                continue
            alq = x.get("alquiler") or {}
            if alq:
                hechos = int(alq.get("hechos", 0) or 0) + 1
                dias = int(alq.get("dias", 0) or 0)
                estado = max(0.0, float(x.get("estado", 0) or 0) - AJ("desgaste_dia"))
                averia = self.modo() != "tranquila" and AZAR.random() * 100 < float(AJ("averia_pct") or 0)
                if averia:
                    self._guardar(ident, dict(x, estado=estado, averiada=True, alquiler={}))
                    self._stat("averias")
                    p.decir(AJ.frase("frases_averia", maquina=m["nombre"]), True)
                    continue
                if hechos >= dias:
                    pago = int(m.get("alquiler_dia", 0) or 0) * max(1, dias)
                    self._guardar(ident, dict(x, estado=estado, alquiler={}))
                    contenido.ingreso(p, "vida", pago)
                    p.j.banco += pago
                    self._stat("pagas")
                    self._stat("euros", pago)
                    p.decir(AJ.frase("frases_pago", maquina=m["nombre"], dias=dias, euros=euros(pago)), True)
                else:
                    self._guardar(ident, dict(x, estado=estado, alquiler={"dias": dias, "hechos": hechos}))
                continue
            if self.modo() != "tranquila" and float(x.get("gasoil", 0) or 0) > 0:
                if AZAR.random() * 100 < float(AJ("robo_gasoil_pct") or 0):
                    robado = min(float(x.get("gasoil", 0) or 0), float(AJ("robo_gasoil_l") or 0))
                    if robado > 0:
                        self._guardar(ident, dict(x, gasoil=round(float(x.get("gasoil", 0) or 0) - robado, 2)))
                        self._stat("robos")
                        p.decir(AJ.frase("frases_robo_gasoil", maquina=m["nombre"], litros=round(robado, 1)), True)

    # ------------------------------------------------------------------ menú
    def opciones_granja(self, Opcion_, refrescar=None):
        if not self.si():
            return []
        st = self.st()
        n = len(st.maquinas or {})
        etiqueta = (tr("La maquinaria agrícola: {n} máquinas").format(n=n) if n
                    else tr("La maquinaria agrícola: comprar tractor o cosechadora"))
        return [Opcion_(lambda: etiqueta, lambda: self._menu(refrescar), callado=True,
                        ayuda=tr("Compra maquinaria para la granja, reposta el gasóleo, repárala y alquílala a los vecinos por días."))]

    def _menu(self, refrescar=None):
        p, app = self.p, self.p.app
        m = None

        def hacer(fn, *args):
            res = fn(*args)
            if m is not None:
                m.refrescar(False)
            if refrescar is not None:
                refrescar()
            return res

        def ops():
            res = []
            propias = self.st().maquinas or {}
            for mod in self.maquinas():
                ident, nombre = mod["id"], mod["nombre"]
                x = self.tengo(ident)
                if not x:
                    res.append(Opcion(tr("Comprar {maquina}: {euros}").format(maquina=nombre, euros=euros(int(mod.get("precio", 0) or 0))),
                                      lambda ident=ident: hacer(self.comprar, ident), callado=True,
                                      ayuda=tr("Alquiler {euros}/día, gasta {litros} litros de gasóleo al día y {cap} litros de depósito.").format(
                                          euros=euros(int(mod.get("alquiler_dia", 0) or 0)), litros=mod.get("consumo_dia", 0), cap=mod.get("capacidad_gasoil", 0))))
                    continue
                alq = self.dias_alquiler(ident)
                estado = tr("alquilada, quedan {dias} días").format(dias=alq) if alq else (
                    tr("averiada") if x.get("averiada") else tr("lista"))
                res.append(Opcion(tr("{maquina}: estado {estado} %, gasóleo {litros} L, {situacion}").format(
                    maquina=nombre, estado=int(x.get("estado", 0) or 0), litros=round(float(x.get("gasoil", 0) or 0), 1), situacion=estado),
                    ayuda=tr("Se alquila a {euros}/día. El uso gasta estado y el gasóleo se descuenta al empezar el alquiler.").format(
                        euros=euros(int(mod.get("alquiler_dia", 0) or 0)))))
                if not x.get("alquiler"):
                    falta = max(0.0, float(mod.get("capacidad_gasoil", 0) or 0) - float(x.get("gasoil", 0) or 0))
                    if falta > 0.01:
                        res.append(Opcion(tr("Repostar {maquina}: {euros}").format(maquina=nombre, euros=euros(self.coste_repostar(ident))),
                                          lambda ident=ident: hacer(self.repostar, ident), callado=True,
                                          ayuda=tr("Llena el depósito: {litros} litros a {precio} euros el litro.").format(
                                              litros=round(falta, 1), precio=AJ("gasoil_precio"))))
                    if float(x.get("estado", 0) or 0) < 99.9 or x.get("averiada"):
                        res.append(Opcion(tr("Reparar {maquina}: {euros}").format(maquina=nombre, euros=euros(self.coste_reparar(ident))),
                                          lambda ident=ident: hacer(self.reparar, ident), callado=True,
                                          ayuda=tr("Deja la máquina como nueva y quita la avería.")))
                    for dias in (1, 3):
                        motivo = self.puede_alquilar(ident, dias)
                        etiqueta = tr("Alquilar {maquina} {dias} días ({euros})").format(
                            maquina=nombre, dias=dias, euros=euros(int(mod.get("alquiler_dia", 0) or 0) * dias))
                        if motivo:
                            res.append(Opcion(etiqueta + " · " + motivo, lambda: None, ayuda=motivo))
                        else:
                            res.append(Opcion(etiqueta, lambda ident=ident, dias=dias: hacer(self.alquilar, ident, dias), callado=True,
                                              ayuda=tr("Los vecinos se la llevan y pagan al terminar el alquiler, con ingreso auditado.")))
                    res.append(Opcion(tr("Vender {maquina}: {euros}").format(maquina=nombre, euros=euros(self.valor_venta(ident))),
                                      lambda ident=ident: hacer(self.vender, ident), callado=True,
                                      ayuda=tr("La vendes según el estado en que esté.")))
            if not propias and not self.maquinas():
                res.append(Opcion(tr("No hay máquinas en los datos."), ayuda=tr("Revisa maquinas_campo en los datos o en un mod.")))
            res.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a Tu granja.")))
            return res

        m = Menu(app, tr("La maquinaria agrícola"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [lista_p("maquinaria_campo", tr("La maquinaria agrícola"), {"normal": tr("normal"), "tranquila": tr("sin averías ni robos"), "no": tr("no")},
                    tr("Tractor y cosechadora de la granja: se reposta el gasóleo, se reparan y se alquilan a los vecinos por días con ingreso auditado. "
                       "En modo normal puede haber averías en alquiler y robo de gasóleo; en tranquila no. En un servidor, si tiene la vida diaria."))]