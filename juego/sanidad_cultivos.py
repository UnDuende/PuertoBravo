"""El suelo y la sanidad de la parcela: la fertilidad, la rotación, las plagas, los tratamientos y el abono.

Todo cambia de verdad la cosecha de la parcela (trabajos_mundo.py, con las reglas comunes de cultivo.py):

- La fertilidad del suelo (de 0 a 100) sube o baja la salud del cultivo cada día y los kilos al cosechar. Cada cosecha se
  lleva lo suyo (el campo «suelo» de cada cultivo: el trigo y el girasol agotan; las habas, que son legumbre, la
  devuelven). Repetir el mismo cultivo agota más y trae más plagas; cambiar, rota y no castiga.
- El abono la sube: el abono verde entre cosechas (unos días en que no se siembra), el abono de la cooperativa y el
  estiércol de tu ganado. abonar(kilos, origen) es la puerta para todos: la llama la ganadería (p.sis.ganaderia) con su
  estiércol. Hay un tope por cosecha, porque de más quema la planta.
- Las plagas salen al azar, más con el suelo pobre, con el mismo cultivo repetido y con calor. Crecen cada día y comen
  salud; si no las buscas (inspeccionar), solo las notas cuando ya están extendidas. El tratamiento ecológico es barato y
  no daña el suelo, pero no siempre acaba con ella; el químico casi siempre, pero quita fertilidad, obliga a esperar unos
  días antes de cosechar (el plazo de seguridad) y deja la cosecha como mucho en buena calidad (agronomia.py). Cosechar con
  la plaga extendida deja menos kilos y calidad normal.
- El análisis del suelo dice la fertilidad, el último cultivo y qué hacer.
- La ayuda de buenas prácticas de la cooperativa: una vez por semana, solo con la parcela sembrada, el suelo fértil, sin
  plaga, sin químico en las dos últimas semanas y con un análisis reciente. Es poco dinero, menos que el alquiler.

Opciones (El campo, la caza y la pesca): «Suelo y plagas de la parcela» con grados (no, suave, normal o exigente) y «Ayuda
de buenas prácticas». Los números y las frases, en trabajos_mundo.json (sección sanidad_cultivos) y en el editor. En un
servidor va con la parcela, en la capacidad «vida». Subsistema p.sis.sanidad_cultivos; el estado en j.sanidad_cultivos
(estado_campo.py).
"""
import random

from . import contenido
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .cultivo import num
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("sanidad_cultivos", {
    # el suelo
    "fert_salud": 4.0, "fert_kilos": 25, "suelo_serie": -6, "repetir_suelo": 6, "verde_precio": 30, "verde_dias": 3, "verde_suelo": 12,
    "verde_horas": 2, "abono_kg_punto": 100, "abono_max_ciclo": 20, "abono_salud": 0.5, "abono_saco_kg": 25, "abono_saco_precio": 2,
    "abono_sacos": 20, "abono_horas": 1,
    # las plagas
    "plaga_pct": 3, "plaga_inicio": 10, "plaga_crece": 8, "plaga_dano": 15, "plaga_visible": 40, "plaga_kilos": 50, "repetir_plaga": 50,
    "calor_plaga": 30, "inspeccion_horas": 1,
    # los tratamientos
    "eco_precio": 35, "eco_horas": 2, "eco_pct": 70, "eco_baja": 80, "eco_baja_fallo": 25,
    "quimico_precio": 60, "quimico_horas": 1, "quimico_pct": 95, "quimico_suelo": 4, "plazo_seguridad": 3,
    # el análisis y la ayuda
    "analisis_precio": 40, "analisis_dias": 7, "ayuda_euros": 30, "ayuda_dias": 7, "ayuda_fert": 65, "ayuda_sin_quimico": 14, "ayuda_analisis": 14,
}, {
    "sonidos_abonar": ["cultivo_abonar"], "sonidos_tratar": ["cultivo_fumigar"],
    "frases_plaga_vista": [tr("Al recorrer tu parcela ves hojas comidas y bichos en los brotes: el {cultivo} tiene plaga. Hay que tratarla.")],
    "frases_plaga_sola": [tr("La plaga del {cultivo} de tu parcela ya se ve desde el camino: está extendida y se come la cosecha.")],
    "frases_sano": [tr("Recorres el {cultivo} surco a surco, mirando el envés de las hojas: está sano, ni plagas ni manchas.")],
    "frases_eco_bien": [tr("Sueltas los insectos que se comen la plaga y rocías jabón potásico: la plaga cae y el suelo ni se entera.")],
    "frases_eco_mal": [tr("El tratamiento ecológico frena la plaga, pero no acaba con ella. Habrá que repetir.")],
    "frases_quimico_bien": [tr("Fumigas con el insecticida: la plaga muere en un día. Hasta dentro de {dias} días no se puede cosechar, por el plazo de seguridad.")],
    "frases_quimico_mal": [tr("El insecticida se queda corto: queda plaga, y el suelo lo ha notado igual.")],
    "frases_verde": [tr("Siembras veza y avena como abono verde. En {dias} días las enterrarás y el suelo lo agradecerá; mientras, no se puede sembrar.")],
    "frases_verde_enterrado": [tr("Entierras el abono verde de tu parcela: la tierra queda más suelta y fértil.")],
    "frases_abonar": [tr("Echas {kilos} kilos de {origen} en tu parcela. La fertilidad del suelo sube a {fert} de 100.")],
    "frases_abono_tope": [tr("La parcela ya tiene todo el abono que admite hasta la próxima cosecha: más quemaría la planta.")],
    "frases_ayuda": [tr("La cooperativa te paga la ayuda de buenas prácticas de esta semana: {euros}.")],
}, cero=("fert_salud", "fert_kilos", "repetir_suelo", "abono_salud", "plaga_pct", "plaga_crece", "plaga_dano", "repetir_plaga", "calor_plaga",
         "quimico_suelo", "plazo_seguridad", "ayuda_euros", "verde_precio", "eco_precio", "quimico_precio", "analisis_precio", "abono_saco_precio"))

GRADO = {"suave": 0.5, "normal": 1.0, "exigente": 1.6}
ORIGEN = {"estiercol": tr("estiércol de tu ganado"), "compra": tr("abono de la cooperativa"), "compost": tr("compost"),
          "mantillo": tr("mantillo de tu bosque"), "lodo": tr("lodo del fondo de tu estanque")}


@registrar
class SanidadCultivos(Subsistema):
    nombre = "sanidad_cultivos"

    def __init__(self, p):
        super().__init__(p)
        self._azar = random.Random()                       # sus tiradas no tocan el azar del resto del juego

    # ------------------------------------------------------------------ lo básico
    def grado(self):
        return self.p.cfg["sanidad_cultivos"]

    def si(self):
        return self.grado() in GRADO and TM.activo(self.p) and contenido.permite(self.p, "sanidad_cultivos")

    def f(self):
        return GRADO.get(self.grado(), 1.0)

    @property
    def st(self):
        return self.j.sanidad_cultivos

    def fert(self):
        return max(0.0, min(100.0, float(self.st.fertilidad or 0)))

    def _sumar_fert(self, n):
        self.st.fertilidad = max(0.0, min(100.0, self.fert() + float(n)))

    def _stat(self, k, n=1):
        if not isinstance(self.st.stats, dict):
            self.st.stats = {}
        self.st.stats[k] = int(self.st.stats.get(k, 0) or 0) + int(n)

    def _hace(self, k):
        """Días desde la última vez que se hizo algo (análisis, inspección, ayuda), o muchos si nunca."""
        return int(self.p.dia) - int((self.st.ultima or {}).get(k, -999))

    def _marcar(self, k):
        self.st.ultima = dict(self.st.ultima or {})
        self.st.ultima[k] = int(self.p.dia)

    def plaga(self):
        return max(0.0, float(self.st.plaga or 0))

    # ------------------------------------------------------------------ lo que pregunta la parcela
    def motivo_no_sembrar(self):
        if self.si() and int(self.st.verde_hasta) >= int(self.p.dia):
            return tr("El abono verde está creciendo en la parcela: hasta el día {d} no se puede sembrar.").format(d=int(self.st.verde_hasta) + 1)
        return ""

    def motivo_no_cosechar(self):
        if self.si() and self.st.quimico_ciclo:
            faltan = int(self.st.quimico_dia) + AJ.entero("plazo_seguridad") - int(self.p.dia)
            if faltan > 0:
                return tr("Todavía no se puede cosechar: el insecticida tiene un plazo de seguridad y faltan {n} días.").format(n=faltan)
        return ""

    def al_sembrar(self, c):
        """La rotación: repetir cultivo agota el suelo; cambiar, no."""
        if not self.si():
            return
        st = self.st
        if st.ultimo_cultivo == c["id"]:
            st.repetido = int(st.repetido or 0) + 1
            self._sumar_fert(-AJ("repetir_suelo") * self.f())
        else:
            if st.ultimo_cultivo:
                self._stat("rotaciones")
            st.repetido = 0
        st.ultimo_cultivo = c["id"]
        st.plaga, st.plaga_vista, st.quimico_ciclo = 0.0, False, False

    def dia(self, pa, c, est):
        """Un día de la parcela sembrada: lo que el suelo y la plaga suman o restan a la salud (lo aplica cultivo.crecer)."""
        if not self.si():
            return 0.0
        st, f = self.st, self.f()
        ajuste = (self.fert() - 50.0) / 50.0 * AJ("fert_salud") * f
        if self.plaga() > 0:
            st.plaga = min(100.0, self.plaga() + AJ("plaga_crece") * f)
            ajuste -= self.plaga() * AJ("plaga_dano") / 100.0 * f
            if not st.plaga_vista and self.plaga() >= AJ("plaga_visible"):
                st.plaga_vista = True
                self.p.son("notificacion", cat="interfaz")
                self.p.decir(AJ.frase("frases_plaga_sola", cultivo=c["nombre"]))
        else:
            pct = AJ("plaga_pct") * f
            if self.fert() < 50:
                pct *= 1.0 + (50.0 - self.fert()) / 50.0
            pct *= 1.0 + AJ("repetir_plaga") / 100.0 * int(st.repetido or 0)
            if est in ("primavera", "verano"):
                pct *= 1.0 + AJ("calor_plaga") / 100.0
            if self._azar.random() * 100 < pct:
                st.plaga, st.plaga_vista = AJ("plaga_inicio"), False
                self._stat("plagas")
        return ajuste

    def dia_sin_cultivo(self):
        """Un día de la parcela sin sembrar: el abono verde que acaba de crecer se entierra."""
        st = self.st
        if self.si() and int(st.verde_hasta) >= 0 and int(st.verde_hasta) < int(self.p.dia):
            st.verde_hasta = -1
            self._sumar_fert(AJ("verde_suelo"))
            self.p.decir(AJ.frase("frases_verde_enterrado"))

    def al_cosechar(self, c):
        """(factor de los kilos, calidad tope) de la cosecha; y el suelo que se lleva la planta."""
        if not self.si():
            return 1.0, None
        st, f = self.st, self.f()
        factor = 1.0 + (self.fert() - 50.0) / 50.0 * AJ("fert_kilos") / 100.0 * f
        factor *= max(0.0, 1.0 - self.plaga() / 100.0 * AJ("plaga_kilos") / 100.0 * f)
        tope = "normal" if self.plaga() >= AJ("plaga_visible") else "buena" if st.quimico_ciclo else None
        self._sumar_fert(num(c, "suelo", AJ("suelo_serie")) * (f if num(c, "suelo", AJ("suelo_serie")) < 0 else 1.0))
        st.plaga, st.plaga_vista, st.quimico_ciclo, st.abono_ciclo = 0.0, False, False, 0.0
        return max(0.1, factor), tope

    # ------------------------------------------------------------------ el abono (también para la ganadería)
    def cabe_abono(self):
        """Kilos de abono que admite ahora la parcela (cero si no tienes parcela o si ya tiene todo el que cabe)."""
        if not self.si() or not self.p.parcela_tiene():
            return 0
        puntos = min(AJ("abono_max_ciclo") - float(self.st.abono_ciclo or 0), 100.0 - self.fert())
        return max(0, int(puntos * AJ.entero("abono_kg_punto")))

    def abonar(self, kilos, origen="estiercol"):
        """Echa abono en la parcela: sube la fertilidad (y, con el cultivo en pie, algo de salud). origen: «estiercol» (el de tu
        ganado), «compra» (el de la cooperativa), «compost», «mantillo» (el de tu bosque, silvicultura.py) o «lodo» (el del fondo de tu
        estanque, acuicultura.py). Dice lo que pasa y devuelve los kilos que se han usado (lo demás
        se queda donde estaba): quien lo llama solo quita esos."""
        if not self.si() or not self.p.parcela_tiene():
            return 0
        usados = min(max(0, int(kilos)), self.cabe_abono())
        if usados <= 0:
            self.p.decir(AJ.frase("frases_abono_tope"), True)
            return 0
        puntos = usados / max(1.0, AJ("abono_kg_punto"))
        self._sumar_fert(puntos)
        self.st.abono_ciclo = float(self.st.abono_ciclo or 0) + puntos
        pa = self.p.parcela()
        if pa.get("cultivo"):
            pa["salud"] = min(TM.tope(pa), float(pa.get("salud", 100)) + puntos * AJ("abono_salud"))
        self._stat("kilos_abono", usados)
        self.p.pasar_horas(AJ("abono_horas"))
        self.p.son(AJ.sonido("sonidos_abonar", self._azar), cat="interfaz")
        self.p.decir(AJ.frase("frases_abonar", kilos=usados, origen=ORIGEN.get(origen, ORIGEN["compost"]), fert=int(self.fert())), True)
        return usados

    def comprar_abono(self):
        kilos = min(AJ.entero("abono_sacos") * AJ.entero("abono_saco_kg"), self.cabe_abono())
        if kilos <= 0:
            return self.p.decir(AJ.frase("frases_abono_tope"), True)
        sacos = -(-kilos // max(1, AJ.entero("abono_saco_kg")))
        if not self.p.pagar(sacos * AJ.entero("abono_saco_precio")):
            return 0
        return self.abonar(kilos, "compra")

    def abono_verde(self):
        p = self.p
        if p.parcela_cultivo() is not None:
            return p.decir(tr("Primero cosecha: el abono verde se siembra entre una cosecha y otra."), True)
        if int(self.st.verde_hasta) >= int(p.dia):
            return p.decir(self.motivo_no_sembrar(), True)
        if not p.pagar(AJ.entero("verde_precio")):
            return None
        self.st.verde_hasta = int(p.dia) + AJ.entero("verde_dias") - 1
        self._stat("abonos_verdes")
        p.pasar_horas(AJ("verde_horas"))
        p.son("hojas_rama", cat="interfaz", vol=0.5)
        p.decir(AJ.frase("frases_verde", dias=AJ.entero("verde_dias")), True)

    # ------------------------------------------------------------------ las plagas
    def inspeccionar(self):
        p, st = self.p, self.st
        c = p.parcela_cultivo()
        if c is None:
            return p.decir(tr("No hay nada sembrado que inspeccionar."), True)
        if self._hace("inspeccion") < 1:
            return p.decir(tr("Hoy ya has recorrido el cultivo. Vuelve a mirarlo mañana."), True)
        self._marcar("inspeccion")
        p.pasar_horas(AJ("inspeccion_horas"))
        p.son("hojas_rama", cat="interfaz", vol=0.4)
        if self.plaga() > 0:
            st.plaga_vista = True
            p.decir(AJ.frase("frases_plaga_vista", cultivo=c["nombre"]) + " " + self.plaga_txt(), True)
        else:
            p.decir(AJ.frase("frases_sano", cultivo=c["nombre"]), True)

    def plaga_txt(self):
        n = self.plaga()
        if n <= 0:
            return tr("Sin plaga.")
        if n < 25:
            return tr("Es un foco pequeño, todavía.")
        if n < 60:
            return tr("Está extendida por buena parte de la parcela.")
        return tr("Es grave: se está comiendo la cosecha.")

    def tratar(self, quimico):
        p, st = self.p, self.st
        if self.plaga() <= 0 or not st.plaga_vista:
            return p.decir(tr("No has visto ninguna plaga que tratar. Inspecciona antes el cultivo."), True)
        clave = "quimico" if quimico else "eco"
        if not p.pagar(AJ.entero(clave + "_precio")):
            return None
        p.pasar_horas(AJ(clave + "_horas"))
        p.son(AJ.sonido("sonidos_tratar", self._azar), cat="interfaz", vol=0.6)
        self._stat("tratamientos")
        bien = self._azar.random() * 100 < AJ(clave + "_pct")
        if quimico:
            st.quimico_dia, st.quimico_ciclo = int(p.dia), True
            p.sis.certificacion_campo.al_quimico()                # el sello ecológico se pierde (certificacion_campo.py)
            self._sumar_fert(-AJ("quimico_suelo"))
            if bien:
                st.plaga, st.plaga_vista = 0.0, False
            p.decir(AJ.frase("frases_quimico_bien", dias=AJ.entero("plazo_seguridad")) if bien else AJ.frase("frases_quimico_mal"), True)
            riesgo = self.p.sis.riesgos_campo.al_trabajar("fitosanitario")      # sin protección, el producto intoxica (riesgos_campo.py)
            if riesgo:
                p.decir(riesgo)
        else:
            st.plaga = max(0.0, self.plaga() - (AJ("eco_baja") if bien else AJ("eco_baja_fallo")))
            if st.plaga <= 0:
                st.plaga_vista = False
            p.decir(AJ.frase("frases_eco_bien") if st.plaga <= 0 else AJ.frase("frases_eco_mal") + " " + self.plaga_txt(), True)

    # ------------------------------------------------------------------ el análisis y la ayuda
    def consejo(self):
        st = self.st
        if int(st.repetido or 0) > 0:
            return tr("Has repetido el mismo cultivo: cambia en la próxima siembra, mejor por una legumbre como las habas.")
        if self.fert() < 40:
            return tr("Está pobre: siembra abono verde o echa abono antes de la próxima siembra, y alterna los cultivos.")
        if self.fert() < 65:
            return tr("Está aceptable: rota de cultivo y abona un poco para mejorarlo.")
        return tr("Está fértil y en buen estado: sigue rotando.")

    def analizar(self):
        p, st = self.p, self.st
        if self._hace("analisis") < AJ.entero("analisis_dias"):
            return p.decir(tr("El laboratorio de la cooperativa analiza tu suelo una vez cada {n} días: aún tienes reciente el último.").format(n=AJ.entero("analisis_dias")), True)
        if not p.pagar(AJ.entero("analisis_precio")):
            return None
        self._marcar("analisis")
        self._stat("analisis")
        p.son("sello_documentos", cat="interfaz")
        c = next((x for x in TM.CULTIVOS if x["id"] == st.ultimo_cultivo), None)
        ultimo = c["nombre"] if c else tr("ninguno todavía")
        p.decir(tr("Análisis del suelo de tu parcela: fertilidad {f} de 100. Último cultivo: {c}. {consejo}").format(f=int(self.fert()), c=ultimo, consejo=self.consejo()), True)

    def ayuda_motivo(self):
        """Por qué no se puede cobrar ahora la ayuda de buenas prácticas, o cadena vacía."""
        p, st = self.p, self.st
        if not p.cfg["ayuda_cultivos"]:
            return tr("La ayuda de buenas prácticas está apagada en Opciones.")
        if p.parcela_cultivo() is None:
            return tr("La ayuda solo se da con la parcela sembrada.")
        if self._hace("ayuda") < AJ.entero("ayuda_dias"):
            return tr("La ayuda se cobra una vez cada {n} días.").format(n=AJ.entero("ayuda_dias"))
        if self.fert() < AJ("ayuda_fert"):
            return tr("Pide un suelo con fertilidad de {n} o más, y el tuyo tiene {f}.").format(n=int(AJ("ayuda_fert")), f=int(self.fert()))
        if self.plaga() > 0 and st.plaga_vista:
            return tr("Pide el cultivo sin plaga, y el tuyo la tiene.")
        if int(p.dia) - int(st.quimico_dia) < AJ.entero("ayuda_sin_quimico"):
            return tr("Pide no haber usado químicos en los últimos {n} días.").format(n=AJ.entero("ayuda_sin_quimico"))
        if self._hace("analisis") >= AJ.entero("ayuda_analisis"):
            return tr("Pide un análisis del suelo de los últimos {n} días.").format(n=AJ.entero("ayuda_analisis"))
        return ""

    def cobrar_ayuda(self):
        p = self.p
        mot = self.ayuda_motivo()
        if mot:
            p.app.son("error")
            return p.decir(mot, True)
        n = AJ.entero("ayuda_euros")
        self._marcar("ayuda")
        self._stat("ayudas")
        contenido.ingreso(p, "vida", n)
        p.dar_dinero(n)
        p.son("dinero", cat="interfaz")
        p.decir(AJ.frase("frases_ayuda", euros=euros(n)), True)

    # ------------------------------------------------------------------ textos y menús
    def estado_txt(self):
        partes = [tr("Suelo con fertilidad {f} de 100").format(f=int(self.fert()))]
        if int(self.st.verde_hasta) >= int(self.p.dia):
            partes.append(tr("con abono verde creciendo"))
        if self.plaga() > 0 and self.st.plaga_vista:
            partes.append(self.plaga_txt().rstrip("."))
        return ", ".join(partes) + "."

    def opciones_parcela(self, refrescar):
        """Lo del suelo y las plagas en el menú de la parcela, en la cooperativa."""
        p = self.p
        if not self.si() or not p.parcela_tiene():
            return []

        def hacer(fn):
            return lambda: (fn(), refrescar())
        out = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está el suelo de tu parcela. Un suelo fértil da plantas más sanas y más kilos; uno pobre, menos y más plagas."))]
        if p.parcela_cultivo() is not None:
            out.append(Opcion(tr("Inspeccionar el cultivo: {h} hora").format(h=AJ.entero("inspeccion_horas")), hacer(self.inspeccionar), callado=True,
                              ayuda=tr("Una vez al día. Encuentra la plaga cuando todavía es pequeña; si no, solo la notas cuando ya está extendida.")))
            if self.plaga() > 0 and self.st.plaga_vista:
                out.append(Opcion(tr("Tratar la plaga en ecológico: {e}").format(e=euros(AJ.entero("eco_precio"))), hacer(lambda: self.tratar(False)), callado=True,
                                  ayuda=tr("Insectos que se comen la plaga y jabón potásico. Barato y no daña el suelo, pero no siempre acaba con ella: a veces hay que repetir.")))
                out.append(Opcion(tr("Tratar la plaga con químico: {e}").format(e=euros(AJ.entero("quimico_precio"))), hacer(lambda: self.tratar(True)), callado=True,
                                  ayuda=tr("Casi siempre acaba con ella, pero quita fertilidad al suelo, obliga a esperar {n} días para cosechar y la cosecha no pasa de buena calidad.").format(n=AJ.entero("plazo_seguridad"))))
        elif int(self.st.verde_hasta) < int(p.dia):
            out.append(Opcion(tr("Sembrar abono verde: {e}").format(e=euros(AJ.entero("verde_precio"))), hacer(self.abono_verde), callado=True,
                              ayuda=tr("Veza y avena entre cosechas. En {n} días se entierran solas y el suelo sube bastante; mientras, no se puede sembrar.").format(n=AJ.entero("verde_dias"))))
        estiercol = p.sis.ganaderia.kilos_para_parcela()
        if estiercol > 0:
            out.append(Opcion(tr("Echar el estiércol de tu ganado: {n} kilos").format(n=estiercol), hacer(p.sis.ganaderia.abonar_parcela), callado=True,
                              ayuda=tr("El estiércol que ha ido dejando tu ganado en la granja. Sube la fertilidad como el abono comprado, pero no cuesta nada. "
                                       "Se echa lo que admite el suelo hasta la próxima cosecha; lo demás se queda en la granja.")))
        out += p.sis.ganado_aprovecha.opciones_parcela(hacer)    # el compost de la granja: del estiércol y de las sobras de tus cocinas (ganado_aprovecha.py)
        if self.cabe_abono() > 0:
            kilos = min(AJ.entero("abono_sacos") * AJ.entero("abono_saco_kg"), self.cabe_abono())
            sacos = -(-kilos // max(1, AJ.entero("abono_saco_kg")))
            out.append(Opcion(tr("Comprar y echar abono: {n} sacos, {e}").format(n=sacos, e=euros(sacos * AJ.entero("abono_saco_precio"))), hacer(self.comprar_abono), callado=True,
                              ayuda=tr("Compost de la cooperativa. Sube la fertilidad; con el cultivo en pie, también algo de salud. Hasta la próxima cosecha admite un tope: de más quemaría la planta. "
                                       "El estiércol de tu ganado, si tienes, también vale, y se echa desde aquí.")))
        out.append(Opcion(tr("Analizar el suelo: {e}").format(e=euros(AJ.entero("analisis_precio"))), hacer(self.analizar), callado=True,
                          ayuda=tr("El laboratorio de la cooperativa te dice la fertilidad, el último cultivo y qué te conviene hacer. Una vez por semana.")))
        if p.cfg["ayuda_cultivos"]:
            out.append(Opcion(tr("Cobrar la ayuda de buenas prácticas: {e}").format(e=euros(AJ.entero("ayuda_euros"))), hacer(self.cobrar_ayuda), callado=True,
                              ayuda=tr("Una vez por semana, con la parcela sembrada, el suelo con fertilidad de {n} o más, sin plaga, sin químicos en las dos últimas semanas "
                                       "y con un análisis del suelo reciente. Si falta algo, te dice qué.").format(n=int(AJ("ayuda_fert")))))
        return out

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: cómo está tu parcela, si tienes una."""
        p = self.p
        if not TM.activo(p) or not p.parcela_tiene():
            return []
        return [Opcion_(lambda: tr("Tu parcela. ") + p.parcela_estado_txt() + (" " + self.estado_txt() if self.si() else ""),
                        ayuda=tr("Cómo está tu parcela de la cooperativa. Lo que se hace en ella, se hace allí."))]


def opciones(lista_p, si_no, D):
    return [lista_p("sanidad_cultivos", tr("Suelo y plagas de la parcela"),
                    {"no": tr("no, el suelo no cuenta y no hay plagas"), "suave": tr("suave, plagas raras y el suelo cuenta poco"),
                     "normal": tr("normal"), "exigente": tr("exigente, más plagas y el suelo cuenta mucho")},
                    tr("La fertilidad del suelo de tu parcela sube o baja la salud del cultivo y los kilos. Cada cosecha se lleva algo del suelo, y repetir cultivo agota más; "
                       "las legumbres lo devuelven. El abono verde, el abono y el estiércol de tu ganado lo suben. Salen plagas, más con el suelo pobre y el cultivo repetido: "
                       "se buscan inspeccionando y se tratan en ecológico, barato y sin dañar el suelo, o con químico, que casi siempre funciona pero quita fertilidad, "
                       "obliga a esperar para cosechar y deja la cosecha en buena calidad como mucho. Con no, todo es como antes. Suave, plagas raras; exigente, más y más dañinas."),
                    depende=D("trabajos_mundo")),
            si_no("ayuda_cultivos", tr("Ayuda de buenas prácticas de la cooperativa"),
                  tr("Con sí, que es lo de serie, la cooperativa paga una pequeña ayuda una vez por semana si tienes la parcela sembrada, el suelo fértil, sin plaga, "
                     "sin químicos en las dos últimas semanas y un análisis del suelo reciente. Con no, no hay ayuda."),
                  depende=D("trabajos_mundo", cuando=lambda c: c["trabajos_mundo"] and c["sanidad_cultivos"] != "no"))]
