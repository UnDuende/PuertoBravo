"""Cuidados del estanque de engorde: contaminación del agua, limpieza, huevas y abono de pescado, y veda.

Se integra con acuicultura.py: el menú del estanque añade las opciones de limpiar y vender huevas/abono, la
cosecha genera huevas y fertilizante, el día sube la contaminación (si llega al máximo resta salud) y durante
la veda no se siembran nuevos lotes. Respeta contenido.permite(..., "estanque_cuidados") y el ajuste sí/no.
"""
from . import contenido
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("estanque_cuidados", {
    "contaminacion_dia": 3.0,
    "contaminacion_max": 60.0,
    "dano_salud": 3.0,
    "limpiar_precio": 80,
    "limpiar_baja": 75.0,
    "limpiar_horas": 2.0,
    "veda_inicio": 90,
    "veda_fin": 120,
    "huevas_kg": 0.05,
    "fertilizante_kg": 0.25,
    "precio_hueva": 18.0,
    "precio_fertilizante": 3.0,
}, {
    "frases_contaminada": ["El agua del estanque está muy sucia: conviene limpiarlo."],
    "frases_veda": ["Estamos en veda: no se siembran nuevos lotes hasta dentro de {dias} días."],
    "frases_limpiar": ["Limpias el estanque y renuevas parte del agua. Pagas {euros}."],
    "frases_sin_nada": ["No tienes huevas ni abono de pescado que vender."],
    "frases_vender": ["Vendes {h} huevas y {f} kilos de abono de pescado por {euros}."],
})


@registrar
class EstanqueCuidados(Subsistema):
    nombre = "estanque_cuidados"

    def conectar(self, eventos):
        pass

    def si(self):
        return bool(self.p.cfg["estanque_cuidados"]) and contenido.permite(self.p, "estanque_cuidados")

    def st(self):
        return self.p.j.estanque_cuidados

    def _stat(self, k, n=1):
        st = self.st()
        if not isinstance(st.stats, dict):
            st.stats = {}
        st.stats[k] = int(st.stats.get(k, 0) or 0) + int(n)

    def veda(self, dia=None):
        d = int(self.p.dia if dia is None else dia) % 365
        ini, fin = AJ.entero("veda_inicio"), AJ.entero("veda_fin")
        return ini <= d <= fin

    def dias_veda(self):
        d, fin = int(self.p.dia) % 365, AJ.entero("veda_fin")
        if self.veda(d):
            return max(1, fin - d + 1)
        return 0

    def puede_sembrar(self):
        if not self.si() or not self.veda():
            return True
        return False

    def al_dia(self, st, dia):
        if not self.si():
            return
        ec = self.st()
        dia = int(dia)
        if int(ec.ultimo_dia) == dia:
            return
        ec.ultimo_dia = dia
        activo = bool(st.especie) and int(st.cantidad or 0) > 0
        if activo:
            ec.contaminacion = min(100.0, float(ec.contaminacion or 0) + float(AJ("contaminacion_dia")))
        if activo and float(ec.contaminacion or 0) >= float(AJ("contaminacion_max")):
            st.salud = max(0.0, float(st.salud or 0) - float(AJ("dano_salud")))
            self._stat("dias_sucio")

    def limpiar(self):
        p, ec = self.p, self.st()
        if not self.si():
            return ""
        coste = AJ.entero("limpiar_precio")
        if not p.pagar(coste):
            return ""
        p.pasar_horas(float(AJ("limpiar_horas")))
        ec.contaminacion = max(0.0, float(ec.contaminacion or 0) - float(AJ("limpiar_baja")))
        ec.ultima_limpieza = int(p.dia)
        self._stat("limpiezas")
        return AJ.frase("frases_limpiar", euros=euros(coste))

    def registrar_cosecha(self, sp, kg):
        if not self.si():
            return
        ec = self.st()
        ec.huevas = int(ec.huevas or 0) + max(1, int(round(float(kg) * float(AJ("huevas_kg")))))
        ec.fertilizante = int(ec.fertilizante or 0) + max(1, int(round(float(kg) * float(AJ("fertilizante_kg")))))
        self._stat("cosechas")

    def valor(self):
        ec = self.st()
        return int(ec.huevas or 0) * float(AJ("precio_hueva")) + int(ec.fertilizante or 0) * float(AJ("precio_fertilizante"))

    def vender(self):
        p, ec = self.p, self.st()
        if not self.si():
            return ""
        h, f = int(ec.huevas or 0), int(ec.fertilizante or 0)
        if h <= 0 and f <= 0:
            return AJ.frase("frases_sin_nada")
        importe = int(round(self.valor()))
        ec.huevas, ec.fertilizante = 0, 0
        contenido.ingreso(p, "pesca", importe)
        p.dar_dinero(importe)
        self._stat("euros", importe)
        return AJ.frase("frases_vender", h=h, f=f, euros=euros(importe))

    def resumen(self):
        ec = self.st()
        partes = [tr("contaminación {p}%").format(p=int(round(float(ec.contaminacion or 0)))),
                  tr("huevas {h}").format(h=int(ec.huevas or 0)),
                  tr("abono {f}").format(f=int(ec.fertilizante or 0))]
        if self.veda():
            partes.append(tr("veda activa"))
        return ", ".join(partes)

    def opciones_estanque(self, refrescar=None):
        if not self.si():
            return None
        from . import acuicultura as acu
        p, app = self.p, self.p.app
        ops = []

        def accion(fn):
            def hacer():
                t = fn()
                if t:
                    app.decir(t, True)
                if refrescar:
                    refrescar()
            return hacer

        ec = self.st()
        if float(ec.contaminacion or 0) > 0:
            ops.append(Opcion(tr("Limpiar el estanque: {e}").format(e=euros(AJ.entero("limpiar_precio"))), accion(self.limpiar),
                              ayuda=tr("Renueva el agua y baja la contaminación; si está muy sucia, los peces pierden salud cada día.")))
        if int(ec.huevas or 0) or int(ec.fertilizante or 0):
            ops.append(Opcion(tr("Vender huevas y abono de pescado: {e}").format(e=euros(int(round(self.valor())))), accion(self.vender),
                              ayuda=tr("Vende en la lonja lo que sacas al cosechar.")))
        return ops
