"""La cámara frigorífica de la granja, la inspección sanitaria y los sellos de la cooperativa: ecológico y de origen.

- Lo fresco que guardas en la granja (las hortalizas y la fruta marcadas como perecederas en los datos) se echa a perder
  un poco cada día. Con la cámara frigorífica, mucho menos. La opción «Lo fresco se estropea» dice cuánto, o nada.
- La inspección sanitaria de la cooperativa: se paga y dura un año. Puede salir mal (más sin cámara, si guardas fresco).
  Sin ella no hay sellos.
- El sello ecológico: para tu parcela, tu huerto y tu obrador. Pide la inspección al día y no haber tratado con químico en
  las últimas semanas; si vuelves a tratar con químico, la cooperativa te lo retira (sanidad_cultivos.py avisa). Mientras
  lo tengas, lo que vendes de ahí se paga más.
- El sello de origen de la comarca: para lo elaborado en tu obrador. Pide la inspección al día; se paga más.
- Cada venta pasa por el cuaderno de campo (registro_productos.al_vender), que pregunta aquí sellos() y factor(): el sello
  solo sube el precio de lo que vendes de verdad, no paga nada por sí mismo.

Opciones «Los sellos y la inspección del campo» y «Lo fresco se estropea» (El campo, la caza y la pesca). En un servidor, en
la capacidad «vida». Los números y las frases, en trabajos_mundo.json (sección certificacion_campo) y en el editor.
Subsistema p.sis.certificacion_campo; el estado en j.certificacion_campo (estado_campo.py). Los sellos y la inspección, en
la cooperativa del campo; la cámara, en tu granja.
"""
import random

from . import contenido, huerto
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("certificacion_campo", {
    "camara_precio": 2800, "merma_dia": 8, "merma_camara": 1,
    "inspeccion_precio": 60, "inspeccion_dias": 28, "inspeccion_horas": 2, "suspenso_pct": 20, "suspenso_camara": 5,
    "eco_precio": 200, "eco_dias": 28, "eco_sin_quimico": 14, "eco_prima": 20,
    "origen_precio": 150, "origen_dias": 28, "origen_prima": 12,
}, {
    "sonidos_camara": ["nevera"],
    "sonidos_sello": ["sello_documentos"],
    "sonidos_inspeccion": ["inspeccion"],
    "frases_camara": [tr("Montan la cámara frigorífica en la nave de la granja: paneles aislantes, una puerta gruesa y el compresor zumbando. Lo fresco aguantará mucho más.")],
    "frases_merma": [tr("En tu granja se ha echado a perder algo de lo fresco: {lista}.")],
    "frases_inspeccion_bien": [tr("El inspector de la cooperativa repasa la nave, el obrador y tu cuaderno de campo, y firma el acta: aprobado hasta el día {dia}.")],
    "frases_inspeccion_mal": [tr("El inspector encuentra fruta y verdura pasada en la nave y te suspende. Vuelve a pedir la inspección cuando lo tengas en orden.")],
    "frases_eco": [tr("La cooperativa te da el sello ecológico hasta el día {dia}: lo de tu parcela, tu huerto y tu obrador se pagará un {pct} por ciento más.")],
    "frases_origen": [tr("La cooperativa te da el sello de origen de la comarca hasta el día {dia}: lo de tu obrador se pagará un {pct} por ciento más.")],
    "frases_eco_retirado": [tr("Has tratado con químico: la cooperativa te retira el sello ecológico.")],
    "frases_caducado": [tr("Se te ha acabado {que}. Se renueva en la cooperativa del campo.")],
}, cero=("merma_dia", "merma_camara", "suspenso_pct", "suspenso_camara", "eco_sin_quimico", "eco_prima", "origen_prima",
         "inspeccion_precio", "eco_precio", "origen_precio"))

# A qué ventas sube el precio cada sello (los orígenes de registro_productos.al_vender).
SELLOS = {"eco": ("parcela", "silo", "pedido", "huerto", "obrador"), "origen": ("obrador",)}
MERMA = {"normal": 1.0, "poca": 0.5, "no": 0.0}


@registrar
class CertificacionCampo(Subsistema):
    nombre = "certificacion_campo"

    def __init__(self, p):
        super().__init__(p)
        self._azar = random.Random()                       # sus tiradas no tocan el azar del resto del juego

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.certificacion_campo

    def permitido(self):
        return contenido.permite(self.p, "certificacion_campo")

    def si(self):
        """Los sellos y la inspección: piden también el cuaderno de campo, que es lo que se inspecciona."""
        return bool(self.p.cfg["certificacion_campo"]) and bool(self.p.cfg["registro_productos"]) and TM.activo(self.p) and self.permitido()

    def granja(self):
        return bool(self.p.cfg["granja"]) and bool(self.j.mundo_vida.granja) and self.permitido()

    def _stat(self, k, n=1):
        stats = dict(self.st.stats or {})
        stats[k] = int(stats.get(k, 0) or 0) + int(n)
        self.st.stats = stats

    # ------------------------------------------------------------------ lo que vale tener
    def inspeccion(self):
        return self.si() and int(self.st.inspeccion_hasta) >= int(self.p.dia)

    def eco(self):
        return self.inspeccion() and int(self.st.eco_hasta) >= int(self.p.dia)

    def origen(self):
        return self.inspeccion() and int(self.st.origen_hasta) >= int(self.p.dia)

    def sellos(self, origen):
        """Los sellos con los que sale una venta de ese origen."""
        return [s for s, de in (("eco", self.eco()), ("origen", self.origen())) if de and origen in SELLOS[s]]

    def factor(self, sellos):
        return 1.0 + sum(AJ(s + "_prima") for s in sellos) / 100.0

    # ------------------------------------------------------------------ la cámara y lo que se estropea
    def merma_pct(self):
        f = MERMA.get(self.p.cfg["merma_campo"], 1.0)
        if not f or not self.granja():
            return 0.0
        return f * (AJ("merma_camara") if self.st.camara else AJ("merma_dia"))

    def perecederos(self):
        """{producto: kilos} de lo fresco que hay guardado en la granja."""
        return {k: int(kg or 0) for k, kg in (self.j.huerto.cosecha or {}).items() if int(kg or 0) > 0 and perecedero(k)}

    def comprar_camara(self):
        p = self.p
        if self.st.camara:
            return p.decir(tr("Ya tienes cámara frigorífica."), True)
        if not p.pagar(AJ.entero("camara_precio")):
            return None
        self.st.camara = True
        p.son(AJ.sonido("sonidos_camara", self._azar), cat="interfaz")
        p.decir(AJ.frase("frases_camara"), True)

    def _mermar(self):
        pct = self.merma_pct()
        if pct <= 0:
            return
        perdido = []
        for k, kg in sorted(self.perecederos().items()):
            n = min(kg, int(round(kg * pct / 100.0)))
            if n > 0:
                self.j.huerto.cosecha[k] = kg - n
                perdido.append(tr("{kg} kilos de {producto}").format(kg=n, producto=huerto.nombre_producto(k)))
        self.j.huerto.cosecha = {k: v for k, v in self.j.huerto.cosecha.items() if int(v or 0) > 0}
        if perdido:
            self._stat("mermas")
            self.p.decir(AJ.frase("frases_merma", lista=", ".join(perdido)))

    # ------------------------------------------------------------------ la inspección y los sellos
    def pedir_inspeccion(self):
        p, st = self.p, self.st
        if not p.pagar(AJ.entero("inspeccion_precio")):
            return None
        p.pasar_horas(AJ("inspeccion_horas"))
        p.son(AJ.sonido("sonidos_inspeccion", self._azar), cat="interfaz", vol=0.6)
        riesgo = 0.0
        if self.perecederos():
            riesgo = AJ("suspenso_camara") if st.camara else AJ("suspenso_pct")
        self._stat("inspecciones")
        if self._azar.random() * 100 < riesgo:
            st.inspeccion_hasta = -1
            self._stat("suspensos")
            return p.decir(AJ.frase("frases_inspeccion_mal"), True)
        st.inspeccion_hasta = int(p.dia) + AJ.entero("inspeccion_dias")
        p.decir(AJ.frase("frases_inspeccion_bien", dia=st.inspeccion_hasta), True)

    def motivo_eco(self):
        if not self.inspeccion():
            return tr("Antes hace falta pasar la inspección sanitaria.")
        falta = int(self.j.sanidad_cultivos.quimico_dia) + AJ.entero("eco_sin_quimico") - int(self.p.dia)
        if falta > 0:
            return tr("Pide no haber tratado con químico en los últimos {n} días: te faltan {f}.").format(n=AJ.entero("eco_sin_quimico"), f=falta)
        return ""

    def pedir_eco(self):
        p, st = self.p, self.st
        mot = self.motivo_eco()
        if mot:
            p.app.son("error")
            return p.decir(mot, True)
        if not p.pagar(AJ.entero("eco_precio")):
            return None
        st.eco_hasta = int(p.dia) + AJ.entero("eco_dias")
        self._stat("sellos")
        p.son(AJ.sonido("sonidos_sello", self._azar), cat="interfaz")
        p.decir(AJ.frase("frases_eco", dia=st.eco_hasta, pct=AJ.entero("eco_prima")), True)

    def pedir_origen(self):
        p, st = self.p, self.st
        if not self.inspeccion():
            p.app.son("error")
            return p.decir(tr("Antes hace falta pasar la inspección sanitaria."), True)
        if not p.pagar(AJ.entero("origen_precio")):
            return None
        st.origen_hasta = int(p.dia) + AJ.entero("origen_dias")
        self._stat("sellos")
        p.son(AJ.sonido("sonidos_sello", self._azar), cat="interfaz")
        p.decir(AJ.frase("frases_origen", dia=st.origen_hasta, pct=AJ.entero("origen_prima")), True)

    def al_quimico(self):
        """Has tratado tu parcela con químico (sanidad_cultivos.py): si tenías el sello ecológico, se pierde."""
        if int(self.st.eco_hasta) >= int(self.p.dia):
            self.st.eco_hasta = -1
            if self.si():
                self.p.decir(AJ.frase("frases_eco_retirado"), True)

    def _caducar(self):
        dia = int(self.p.dia)
        for clave, que in (("inspeccion_hasta", tr("la inspección sanitaria")), ("eco_hasta", tr("el sello ecológico")), ("origen_hasta", tr("el sello de origen"))):
            if int(getattr(self.st, clave)) == dia - 1:
                self.p.decir(AJ.frase("frases_caducado", que=que))

    def _al_dia(self, dia=None):
        self._mermar()
        if self.si():
            self._caducar()

    # ------------------------------------------------------------------ textos y menús
    def estado_txt(self):
        st, dia = self.st, int(self.p.dia)
        partes = [tr("Inspección sanitaria al día, hasta el día {d}").format(d=int(st.inspeccion_hasta)) if int(st.inspeccion_hasta) >= dia else tr("Sin inspección sanitaria"),
                  tr("sello ecológico hasta el día {d}").format(d=int(st.eco_hasta)) if int(st.eco_hasta) >= dia else tr("sin sello ecológico"),
                  tr("sello de origen hasta el día {d}").format(d=int(st.origen_hasta)) if int(st.origen_hasta) >= dia else tr("sin sello de origen")]
        texto = ", ".join(partes) + "."
        if not self.inspeccion() and (int(st.eco_hasta) >= dia or int(st.origen_hasta) >= dia):
            texto += " " + tr("Sin la inspección al día, los sellos no valen.")
        return texto

    def opciones_lugar(self, l):
        """En la cooperativa del campo (oficios_jugados.extras): la inspección y los sellos."""
        if not self.si() or l is None or TM.campo_de(l) is None:
            return []
        return [Opcion(tr("La inspección y los sellos de la cooperativa"), self.menu,
                       ayuda=tr("La inspección sanitaria, que dura un año, y con ella los sellos: el ecológico, para tu parcela, tu huerto y tu obrador, "
                                "y el de origen de la comarca, para tu obrador. Con un sello, lo que vendes de ahí se paga más."))]

    def opciones_granja(self, Opcion_, refrescar=lambda: None):
        """En tu granja: la cámara frigorífica."""
        if not self.granja() or self.st.camara or not MERMA.get(self.p.cfg["merma_campo"], 1.0):
            return []
        return [Opcion_(tr("Montar una cámara frigorífica: {e}").format(e=euros(AJ.entero("camara_precio"))), lambda: (self.comprar_camara(), refrescar()), callado=True,
                        ayuda=tr("Lo fresco que guardas en la granja, las hortalizas y la fruta, se echa a perder un {a} por ciento cada día; con la cámara, solo un {b}.").format(
                            a=AJ.entero("merma_dia"), b=AJ.entero("merma_camara")))]

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: cómo van la inspección y los sellos, si tienes alguno."""
        if not self.si() or not (self.inspeccion() or int(self.st.eco_hasta) >= 0 or int(self.st.origen_hasta) >= 0):
            return []
        return [Opcion_(lambda: self.estado_txt(), ayuda=tr("Hasta cuándo te valen la inspección y los sellos. Se piden y se renuevan en la cooperativa del campo."))]

    def menu(self):
        app = self.p.app

        def hacer(fn):
            return lambda: (fn(), m.refrescar(False))

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo van la inspección y los sellos. Intro lo vuelve a leer."))]
            lista.append(Opcion(tr("Pedir la inspección sanitaria: {e}").format(e=euros(AJ.entero("inspeccion_precio"))), hacer(self.pedir_inspeccion), callado=True,
                                ayuda=tr("El inspector repasa la nave, el obrador y tu cuaderno de campo. Dura {d} días. Si guardas fruta o verdura y no tienes cámara frigorífica, "
                                         "es más fácil que te suspenda.").format(d=AJ.entero("inspeccion_dias"))))
            mot = self.motivo_eco()
            lista.append(Opcion(tr("Pedir el sello ecológico: {e}").format(e=euros(AJ.entero("eco_precio"))) + (tr(". Ahora no: {m}").format(m=mot.rstrip(".")) if mot else ""),
                                hacer(self.pedir_eco), callado=True,
                                ayuda=tr("Dura {d} días. Lo de tu parcela, tu huerto y tu obrador se paga un {pct} por ciento más. Pide la inspección al día y no haber tratado con "
                                         "químico en los últimos {n} días; si tratas con químico, te lo retiran.").format(d=AJ.entero("eco_dias"), pct=AJ.entero("eco_prima"), n=AJ.entero("eco_sin_quimico"))))
            lista.append(Opcion(tr("Pedir el sello de origen de la comarca: {e}").format(e=euros(AJ.entero("origen_precio"))), hacer(self.pedir_origen), callado=True,
                                ayuda=tr("Dura {d} días. Lo elaborado en tu obrador se paga un {pct} por ciento más. Pide la inspección al día.").format(
                                    d=AJ.entero("origen_dias"), pct=AJ.entero("origen_prima"))))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        m = Menu(app, tr("La inspección y los sellos de la cooperativa"), ops)
        app.abrir(m)
        return m


def perecedero(producto):
    """¿Se estropea guardado? Lo dice cada hortaliza o frutal de los datos (campo perecedero)."""
    h = huerto.hortaliza(producto)
    if h is None:
        h = next((f for f in huerto.FRUTALES if f.get("fruto") == producto), None)
    return bool(h and h.get("perecedero"))


def opciones(si_no, lista_p, D):
    return [si_no("certificacion_campo", tr("Los sellos y la inspección del campo"),
                  tr("Con sí, que es lo de serie, en la cooperativa del campo puedes pedir la inspección sanitaria, que dura un año, y con ella el sello ecológico, "
                     "para tu parcela, tu huerto y tu obrador, y el sello de origen de la comarca, para tu obrador. Con un sello, lo que vendes de ahí se paga más; "
                     "el ecológico pide no tratar con químico y se pierde si lo haces. Pide el cuaderno de campo. Con no, no hay sellos."),
                  depende=D("trabajos_mundo", cuando=lambda c: c["trabajos_mundo"] and c["registro_productos"])),
            lista_p("merma_campo", tr("Lo fresco se estropea"),
                    {"normal": tr("normal"), "poca": tr("poco, la mitad"), "no": tr("no, nunca se estropea")},
                    tr("Con normal, que es lo de serie, las hortalizas y la fruta que guardas en tu granja se echan a perder un poco cada día, como en la vida; "
                       "una cámara frigorífica en la granja lo frena mucho. Lo seco, como el grano del silo, las almendras o el aceite, no se estropea. "
                       "Con poco, la mitad. Con no, nada se estropea y no hace falta cámara."),
                    depende=D("granja"))]
