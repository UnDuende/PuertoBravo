"""Los bajos fondos (1.8.6, issue 143): lo del crimen que no es un trabajo de un día.

- La clínica clandestina: una cara nueva. Cuesta caro, duele y tarda en curar, pero la policía deja de buscarte, lo que
  te habían visto hacer estos días se olvida y, si estás fugad[o|a], los controles ya no te reconocen. No se puede
  repetir hasta pasado un tiempo.
- Cumplir condena por otro: de vez en cuando alguien te ofrece, por el móvil, un buen dinero por entrar en la cárcel en
  su lugar. Cobras al aceptar, te queda el antecedente y la calle te respeta.
- Recurrir la sentencia: ya en la cárcel, con condena firme, pagas a un abogado que recurre. Días después llega la
  respuesta: a veces te rebajan la condena, a veces no.
- La sociedad de la cárcel: en el patio se trapichea con tabaco y teléfonos; con un funcionario comprado se gana más y
  se arriesga menos. Y de vez en cuando hay un motín: te unes, te encierras en la celda o ayudas a los funcionarios.
- Infiltrados: con una banda de unos cuantos, la policía puede colarte a alguien. Llegan pistas por el móvil; puedes
  pagar a quien investigue y señalar al que crees que es. Si aciertas, se va y la calle lo sabe; si te equivocas,
  ofendes a uno de los tuyos. Si no lo encuentras a tiempo, la policía llega con lo que le ha contado.
- Mover mercancía en el sótano: de vez en cuando, desde el móvil, bajas a un sótano a cargar cajas (tabaco, teléfonos,
  relojes, tarjetas) hasta la furgoneta, con calma o deprisa: deprisa cargas más, pero haces ruido y puede llegar una
  redada que se lo lleva todo. Al salir te pagan tu parte de lo que vale lo cargado. En un servidor es una escena privada
  (servidor/instancias.py), solo o con tu grupo, y lo que vale lo cargado lo calcula el servidor con los precios de los
  datos (botin_para_servidor).

Los números y las frases están en los datos (evolucion.json, ajuste_bajos_fondos) y en el editor. Cada parte tiene su
opción (Opciones, La calle: gente, policía y bandas): sí o no. En un servidor, con los delitos por tu cuenta encendidos
(contenido.py); si no, el móvil dice por qué. Subsistema p.sis.bajos_fondos; el estado en j.bajos_fondos (estado_evolucion.py).
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import justicia

AJ = Ajustes("bajos_fondos", {
    "cara_precio": 9000, "cara_salud": 35, "cara_animo": 10, "cara_dias": 45,
    "oferta_pct": 4, "oferta_dias_min": 5, "oferta_dias_max": 30, "oferta_por_dia": 450, "oferta_caduca": 3, "oferta_fama": 2,
    "recurso_precio": 1500, "recurso_dias": 7, "recurso_pct": 35, "recurso_rebaja": 50,
    "soborno_precio": 400, "trapicheo_min": 30, "trapicheo_max": 120, "trapicheo_guardia": 1.6, "pillado_pct": 25, "pillado_guardia_pct": 8,
    "pillado_conducta": 15, "motin_pct": 3, "motin_conducta": 25, "motin_salud": 15, "motin_dias": 5, "motin_dias_pct": 30, "ayudar_conducta": 20,
    "infiltrado_pct": 3, "infiltrado_banda": 3, "infiltrado_dias": 14, "pista_pct": 35, "investigar_precio": 600, "redada_busqueda": 2,
    "acierto_fama": 2, "error_lealtad": 25,
    "sotano_horas": 12, "sotano_rondas": 4, "sotano_unidades": 6, "sotano_prisa": 1.6, "sotano_redada_pct": 5, "sotano_redada_prisa_pct": 14,
    "sotano_parte_pct": 35, "sotano_busqueda": 2, "sotano_max": 60,
    "precio_tabaco": 30, "precio_telefonos": 90, "precio_relojes": 140, "precio_tarjetas": 220,
}, {
    "frases_cara": [tr("Una camilla en un sótano que huele a lejía. Al despertar, la cara te arde bajo las vendas. Cuando te las quiten, nadie te va a reconocer.")],
    "frases_cara_espera": [tr("La doctora no repite tan pronto: vuelve el {dia}.")],
    "frases_oferta": [tr("Un mensaje sin nombre: {quien} paga {euros} a quien cumpla {dias} en su lugar. Tienes hasta el {hasta} para decidirlo.")],
    "quien_oferta": [tr("alguien con mucho que perder"), tr("el hijo de un empresario"), tr("una concejala con prisa"), tr("un capo que no puede caer")],
    "frases_acepta": [tr("Te presentas en el juzgado con la historia aprendida. El dinero ya está en tu cuenta.")],
    "frases_recurso": [tr("Tu abogado presenta el recurso. La respuesta tardará unos días.")],
    "frases_recurso_bien": [tr("¡Te estiman el recurso! La condena baja: ahora te quedan {dias}.")],
    "frases_recurso_mal": [tr("Te desestiman el recurso. La condena se queda como estaba.")],
    "frases_soborno": [tr("El funcionario cuenta los billetes sin mirarte. Desde hoy mira hacia otro lado.")],
    "frases_trapicheo": [tr("Tabaco, un par de teléfonos y unas tarjetas. Ganas {euros} para el peculio.")],
    "frases_pillado": [tr("Un registro en la celda: te pillan la mercancía. Tu conducta baja.")],
    "frases_motin": [tr("Gritos en el módulo, golpes en las rejas, humo en el pasillo: ¡motín!")],
    "frases_motin_unirte": [tr("Te unes a la revuelta. Cuando entran los antidisturbios, te llevas tu parte.")],
    "frases_motin_celda": [tr("Te encierras en la celda y esperas a que pase. Nadie te lo reprocha, nadie te lo agradece.")],
    "frases_motin_ayudar": [tr("Ayudas a sacar a un funcionario herido. Dentro, algunos no lo olvidarán.")],
    "frases_pista": [tr("Algo no cuadra con {nombre}: {pista}")],
    "pistas": [tr("hace demasiadas preguntas sobre los golpes."), tr("tiene un teléfono que no conocías."), tr("lleva dinero que no sale de ningún sitio."),
               tr("siempre llega tarde cuando hay redada."), tr("alguien le vio tomando café con un hombre de traje.")],
    "frases_acierto": [tr("{nombre} no niega nada. Recoge sus cosas y se va. En la calle se sabe que contigo no se juega.")],
    "frases_error": [tr("{nombre} te mira como si le hubieras dado una bofetada. No era quien buscabas.")],
    "frases_redada": [tr("La policía llega con lo que le han contado. {nombre} no vuelve a aparecer.")],
    "nombres_mercancia": [tr("cartones de tabaco"), tr("teléfonos sin dueño"), tr("relojes de imitación"), tr("tarjetas clonadas")],
    "frases_sotano": [tr("Una puerta de hierro en un callejón, una escalera que baja y huele a humedad. Abajo, cajas sin etiqueta y una furgoneta esperando en el muelle de atrás.")],
    "frases_sotano_espera": [tr("En el sótano no hay nada que mover hasta las {hora} del {dia}.")],
    "frases_sotano_carga": [tr("Subes {n} {cosa} hasta la furgoneta."), tr("Cargas {n} {cosa} sin que nadie pregunte.")],
    "frases_sotano_redada": [tr("¡Luces azules en el callejón! Sueltas las cajas y sales corriendo por el muelle. Lo cargado se queda allí.")],
    "frases_sotano_cobras": [tr("El de la trastienda cuenta los billetes sin levantar la vista: {euros} para ti.")],
    "frases_sotano_nada": [tr("Te vas con las manos vacías.")],
}, cero=("oferta_pct", "motin_pct", "infiltrado_pct", "pista_pct", "recurso_rebaja", "oferta_fama", "acierto_fama", "sotano_redada_pct", "sotano_redada_prisa_pct",
         "sotano_busqueda"))
MERCANCIAS = ("tabaco", "telefonos", "relojes", "tarjetas")       # en el orden de la lista «nombres_mercancia»; su precio, en precio_<id>
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def botin_para_servidor():
    """Los precios del botín del sótano, para que el servidor valore lo que se carga en su escena privada
    (servidor/arbitro.cn_valorar): {"precios", "parte_pct", "max"}."""
    return {"precios": {m: AJ.entero("precio_" + m) for m in MERCANCIAS}, "parte_pct": AJ.entero("sotano_parte_pct"), "max": AJ.entero("sotano_max")}


def valor_carga(carga):
    """Tu parte de lo que vale lo cargado, como la calcula el servidor: carga es {id: unidades}."""
    total = sum(AJ.entero("precio_" + m) * max(0, min(AJ.entero("sotano_max"), int(n))) for m, n in carga.items() if m in MERCANCIAS)
    return int(total * AJ.entero("sotano_parte_pct") / 100.0)


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class BajosFondos(Subsistema):
    nombre = "bajos_fondos"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        self.carga = {}                                          # lo cargado en el sótano: {mercancía: unidades}
        self.ronda = 0

    def activo(self, parte):
        p = self.p
        return _cfg(p, parte) is not False and contenido.permite(p, "bajos_fondos")

    def st(self):
        return self.j.bajos_fondos

    def _avisar(self, texto):
        p = self.p
        try:
            p.sis.movil.notificar(texto)
        except AttributeError:
            pass
        p.decir(texto)

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=_AZAR):
        p, st = self.p, self.st()
        preso = p.jus_preso() if justicia.activo(p) else None
        o = st.oferta
        if o and int(o.get("hasta", 0)) < p.dia:
            st.oferta = {}
        if (not preso and not st.oferta and self.activo("condena_por_otro") and justicia.activo(p)
                and azar.random() * 100 < AJ("oferta_pct")):
            dias = azar.randint(AJ.entero("oferta_dias_min"), max(AJ.entero("oferta_dias_min"), AJ.entero("oferta_dias_max")))
            st.oferta = {"dias": dias, "euros": dias * AJ.entero("oferta_por_dia"), "quien": azar.choice(AJ.lista("quien_oferta")),
                         "hasta": p.dia + AJ.entero("oferta_caduca")}
            self._avisar(AJ.frase("frases_oferta", rng=azar, quien=st.oferta["quien"], euros=euros(st.oferta["euros"]),
                                  dias=justicia.dias_txt(dias), hasta=p.fecha_txt(st.oferta["hasta"])))
        r = st.recurso
        if r and preso and int(r.get("dia", 0)) <= p.dia:
            st.recurso = {}
            self._resolver_recurso(preso, azar)
        elif r and not preso:
            st.recurso = {}
        if preso and self.activo("sociedad_carcel") and not preso.get("preventiva") and azar.random() * 100 < AJ("motin_pct"):
            preso["motin"] = p.dia
            p.son("multitud", vol=0.7)
            p.decir(AJ.frase("frases_motin", rng=azar))
        self._infiltrado_dia(azar)

    # ------------------------------------------------------------------ la cara nueva
    def cara_nueva(self):
        p, st, j = self.p, self.st(), self.j
        espera = int(st.cara) + AJ.entero("cara_dias")
        if p.dia < espera:
            return AJ.frase("frases_cara_espera", dia=p.fecha_txt(espera))
        precio = AJ.entero("cara_precio")
        if j.dinero < precio:
            return tr("Te faltan {euros}.").format(euros=euros(precio - j.dinero))
        j.dinero -= precio
        st.cara = p.dia
        j.estrellas = 0
        j.puntos_busqueda = 0.0
        if justicia.activo(p):
            d = p.jus()
            d["sumario"] = []
            d["control"] = None
        j.salud = max(1.0, float(j.salud) - AJ("cara_salud"))
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(-AJ("cara_animo"))
        j.stats["caras_nuevas"] = j.stats.get("caras_nuevas", 0) + 1
        p.son("curar")
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(8)
        return AJ.frase("frases_cara")

    # ------------------------------------------------------------------ cumplir condena por otro
    def aceptar_oferta(self):
        p, st, j = self.p, self.st(), self.j
        o = st.oferta
        if not o:
            return ""
        st.oferta = {}
        contenido.ingreso(p, "bajos_fondos", int(o["euros"]))      # en un servidor que lo tiene en privado, se justifica (contenido.py)
        j.dinero += int(o["euros"])
        if hasattr(p, "hon_antecedente"):
            p.hon_antecedente(2, tr("Condena cumplida por otra persona"))
        if AJ("oferta_fama") and hasattr(p, "cambiar_reputacion"):
            p.cambiar_reputacion(AJ("oferta_fama"))
        j.stats["condenas_por_otro"] = j.stats.get("condenas_por_otro", 0) + 1
        p.son("dinero")
        p.decir(AJ.frase("frases_acepta"), True)
        p.jus_ingresar(int(o["dias"]))
        return ""

    # ------------------------------------------------------------------ recurrir
    def puede_recurrir(self, preso):
        return (self.activo("recursos_juicio") and preso and not preso.get("preventiva") and not preso.get("recurrida")
                and not self.st().recurso)

    def recurrir(self):
        p, st, j = self.p, self.st(), self.j
        preso = p.jus_preso()
        if not self.puede_recurrir(preso):
            return tr("Ahora no puedes recurrir.")
        precio = AJ.entero("recurso_precio")
        if j.dinero < precio:
            return tr("El abogado pide {euros} y no los tienes.").format(euros=euros(precio))
        j.dinero -= precio
        preso["recurrida"] = True
        st.recurso = {"dia": p.dia + AJ.entero("recurso_dias")}
        return AJ.frase("frases_recurso")

    def _resolver_recurso(self, preso, azar):
        p = self.p
        if azar.random() * 100 < AJ("recurso_pct"):
            cumplidos = p.dia - int(preso.get("desde", p.dia))
            nuevos = max(cumplidos + 1, int(int(preso["dias"]) * (100 - AJ("recurso_rebaja")) / 100))
            preso["dias"] = min(int(preso["dias"]), nuevos)
            self._avisar(AJ.frase("frases_recurso_bien", rng=azar, dias=justicia.dias_txt(max(1, preso["dias"] - cumplidos))))
        else:
            self._avisar(AJ.frase("frases_recurso_mal", rng=azar))

    # ------------------------------------------------------------------ la sociedad de la cárcel
    def sobornar(self):
        p, j = self.p, self.j
        preso = p.jus_preso()
        precio = AJ.entero("soborno_precio")
        if j.dinero < precio:
            return tr("Te faltan {euros}.").format(euros=euros(precio - j.dinero))
        j.dinero -= precio
        preso["guardia"] = True
        return AJ.frase("frases_soborno")

    def trapichear(self, azar=_AZAR):
        p = self.p
        preso = p.jus_preso()
        hoy = preso.setdefault("hoy", {})
        if hoy.get("trapicheo") == p.dia:
            return tr("Hoy ya has hecho tus tratos. Mañana más.")
        hoy["trapicheo"] = p.dia
        guardia = bool(preso.get("guardia"))
        if azar.random() * 100 < AJ("pillado_guardia_pct" if guardia else "pillado_pct"):
            p.jus_conducta(-AJ("pillado_conducta"))
            return AJ.frase("frases_pillado", rng=azar)
        n = int(azar.randint(AJ.entero("trapicheo_min"), max(AJ.entero("trapicheo_min"), AJ.entero("trapicheo_max"))) * (AJ("trapicheo_guardia") if guardia else 1))
        preso["peculio"] = int(preso.get("peculio", 0)) + n
        p.son("dinero", vol=0.4)
        return AJ.frase("frases_trapicheo", rng=azar, euros=euros(n))

    def motin(self, como, azar=_AZAR):
        p, j = self.p, self.j
        preso = p.jus_preso()
        preso["motin"] = -1
        if como == "unirte":
            p.jus_conducta(-AJ("motin_conducta"))
            j.salud = max(1.0, float(j.salud) - AJ("motin_salud"))
            if hasattr(p, "cambiar_reputacion"):
                p.cambiar_reputacion(2)
            if azar.random() * 100 < AJ("motin_dias_pct"):
                preso["dias"] = int(preso["dias"]) + AJ.entero("motin_dias")
            return AJ.frase("frases_motin_unirte", rng=azar)
        if como == "ayudar":
            p.jus_conducta(AJ("ayudar_conducta"))
            if hasattr(p, "cambiar_reputacion"):
                p.cambiar_reputacion(-2)
            return AJ.frase("frases_motin_ayudar", rng=azar)
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(-3)
        return AJ.frase("frases_motin_celda", rng=azar)

    def opciones_carcel(self, Opcion_):
        p = self.p
        preso = p.jus_preso()
        if not preso:
            return []
        lista = []

        def decir(fn):
            def f():
                p.app.decir(fn() or "", True)
            return f
        if self.activo("sociedad_carcel") and preso.get("motin") == p.dia:
            def menu_motin():
                def hacer(como):
                    def f():
                        p.app.cerrar(m)
                        p.app.decir(self.motin(como), True)
                    return f
                m = Menu(p.app, tr("Motín en el módulo: qué haces"), [
                    Opcion(tr("Unirte a la revuelta"), hacer("unirte"), ayuda=tr("La calle te respeta, pero la conducta baja, te puedes llevar golpes y quizá unos días más.")),
                    Opcion(tr("Encerrarte en la celda"), hacer("celda"), ayuda=tr("Esperar a que pase. Ni gana ni pierde nada, salvo un mal rato.")),
                    Opcion(tr("Ayudar a los funcionarios"), hacer("ayudar"), ayuda=tr("La conducta sube mucho, pero en la calle se sabrá."))])
                p.app.abrir(m)
            lista.append(Opcion_(tr("¡Motín en el módulo! Qué haces"), menu_motin, ayuda=tr("Hay un motín hoy. Decide de qué lado estás.")))
        if self.activo("sociedad_carcel"):
            def negocios():
                def ops():
                    out = [Opcion(tr("Trapichear con tabaco y teléfonos"), decir(self.trapichear),
                                  ayuda=tr("Una vez al día. Se gana para el peculio; si te pillan, baja tu conducta. Con un funcionario comprado, más y con menos riesgo."))]
                    if not preso.get("guardia"):
                        out.append(Opcion(tr("Comprar a un funcionario: {euros}").format(euros=euros(AJ.entero("soborno_precio"))), decir(self.sobornar),
                                          ayuda=tr("Mira hacia otro lado hasta que salgas.")))
                    out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(mn)))
                    return out
                mn = Menu(p.app, tr("Los negocios del patio"), ops)
                p.app.abrir(mn)
            lista.append(Opcion_(tr("Los negocios del patio"), negocios, ayuda=tr("Tabaco, teléfonos y funcionarios que se dejan comprar: la otra economía de la cárcel.")))
        if self.puede_recurrir(preso):
            lista.append(Opcion_(tr("Recurrir la sentencia: {euros}").format(euros=euros(AJ.entero("recurso_precio"))), decir(self.recurrir),
                                 ayuda=tr("Una vez por condena. Días después llega la respuesta: a veces te rebajan la condena.")))
        elif self.st().recurso:
            lista.append(Opcion_(tr("Tu recurso: esperando respuesta"), ayuda=tr("El abogado ya lo ha presentado. La respuesta llega en unos días.")))
        return lista

    # ------------------------------------------------------------------ infiltrados
    def _infiltrado_dia(self, azar):
        p, st = self.p, self.st()
        if not self.activo("infiltrados") or not hasattr(p, "banda_fichas"):
            st.infiltrado = {}
            return
        if p.sis.prision_fuera.congelada():                      # dentro y con lo tuyo como estaba: el infiltrado también espera
            if st.infiltrado:
                st.infiltrado["desde"] = int(st.infiltrado.get("desde", p.dia)) + 1
            return
        fichas = p.banda_fichas() if p.j.banda else []
        inf = st.infiltrado
        if inf:
            f = next((x for x in fichas if str(x.get("id")) == str(inf.get("id"))), None)
            if f is None:
                st.infiltrado = {}
                return
            if p.dia - int(inf.get("desde", p.dia)) >= AJ.entero("infiltrado_dias"):
                st.infiltrado = {}
                if p.sis.tratos_hampa.avisa_redada(tr("tu banda")):      # tu infiltrado en la comisaría avisa a tiempo (tratos_hampa.py)
                    return p.banda_echar(f.get("id"), callar=True)
                self.j.estrellas = max(0, min(5, int(self.j.estrellas or 0) + AJ.entero("redada_busqueda")))
                if justicia.activo(p):
                    p.jus_apuntar(tr("lo que contó un infiltrado en tu banda"), 3)
                self._avisar(AJ.frase("frases_redada", rng=azar, nombre=f.get("n", "")))
                p.banda_echar(f.get("id"), callar=True)
            elif azar.random() * 100 < AJ("pista_pct"):
                self._pista(f, azar)
        elif len(fichas) >= AJ.entero("infiltrado_banda") and azar.random() * 100 < AJ("infiltrado_pct"):
            f = min(fichas, key=lambda x: (int(x.get("lealtad", 50)), azar.random()))
            st.infiltrado = {"id": f.get("id"), "desde": p.dia}

    def _pista(self, f, azar=_AZAR):
        self._avisar(AJ.frase("frases_pista", rng=azar, nombre=f.get("n", ""), pista=azar.choice(AJ.lista("pistas"))))

    def investigar(self, azar=_AZAR):
        p, st, j = self.p, self.st(), self.j
        precio = AJ.entero("investigar_precio")
        if j.dinero < precio:
            return tr("Te faltan {euros}.").format(euros=euros(precio - j.dinero))
        j.dinero -= precio
        f = next((x for x in p.banda_fichas() if str(x.get("id")) == str(st.infiltrado.get("id"))), None) if st.infiltrado else None
        if f is None or azar.random() < 0.3:                   # a veces no hay nada, o la pista apunta a otro
            otros = [x for x in p.banda_fichas() if f is None or x is not f]
            if not otros:
                return tr("Quien investiga no encuentra nada raro.")
            f = azar.choice(otros)
        self._pista(f, azar)
        return ""

    def senalar(self, f, azar=_AZAR):
        p, st = self.p, self.st()
        nombre = f.get("n", "")
        if st.infiltrado and str(st.infiltrado.get("id")) == str(f.get("id")):
            st.infiltrado = {}
            if hasattr(p, "cambiar_reputacion"):
                p.cambiar_reputacion(AJ("acierto_fama"))
            p.banda_echar(f.get("id"), callar=True)
            self.j.stats["infiltrados"] = self.j.stats.get("infiltrados", 0) + 1
            return AJ.frase("frases_acierto", rng=azar, nombre=nombre)
        f["lealtad"] = max(0, int(f.get("lealtad", 50)) - AJ.entero("error_lealtad"))
        return AJ.frase("frases_error", rng=azar, nombre=nombre)

    # ------------------------------------------------------------------ el sótano
    def _minuto(self):
        p = self.p
        return int(p.dia) * 1440 + int(p.reloj)

    def sotano_listo(self):
        """El minuto del juego desde el que se puede volver a bajar al sótano."""
        return int(self.st().sotano) + int(AJ("sotano_horas") * 60)

    def sotano(self, azar=_AZAR):
        """Bajar al sótano a mover mercancía. Devuelve el texto de por qué no se puede, o cadena vacía si se empieza."""
        p, st = self.p, self.st()
        if not self.activo("sotano_mercancia"):
            return tr("Mover mercancía en el sótano está apagado en Opciones.")
        if p.mision or getattr(p, "trabajo", None):
            return tr("Termina antes lo que tienes entre manos.")
        listo = self.sotano_listo()
        if self._minuto() < listo:
            return AJ.frase("frases_sotano_espera", rng=azar, hora="%02d:%02d" % (listo % 1440 // 60, listo % 60), dia=p.fecha_txt(listo // 1440))
        st.sotano = self._minuto()
        self.carga = {}
        self.ronda = 0
        p.sis.contenido.instancia_abrir("bajos_fondos", "sotano", p.sis.robo_casas.grupo_cerca())      # en un servidor, una escena privada
        p.son("llaves_local", vol=0.6)
        p.decir(AJ.frase("frases_sotano", rng=azar))
        self._sotano_menu(azar)
        return ""

    def _sotano_menu(self, azar):
        p = self.p
        nombres = dict(zip(MERCANCIAS, AJ.lista("nombres_mercancia")))
        ops = []
        if self.ronda < AJ.entero("sotano_rondas"):
            hoy = azar.sample(MERCANCIAS, 2)
            for m in hoy:
                ops.append(Opcion(tr("Cargar {cosa} con calma").format(cosa=nombres.get(m, m)), (lambda m=m: self._cargar(m, False, azar)),
                                  ayuda=tr("Poco ruido: casi nunca llega nadie. Cada una vale {euros}.").format(euros=euros(AJ.entero("precio_" + m)))))
                ops.append(Opcion(tr("Cargar {cosa} deprisa").format(cosa=nombres.get(m, m)), (lambda m=m: self._cargar(m, True, azar)),
                                  ayuda=tr("Cargas más, pero haces ruido y es más fácil que llegue una redada que se lo lleve todo.")))
        ops.append(Opcion(tr("Salir y cobrar tu parte"), lambda: self._sotano_salir(azar),
                          ayuda=tr("Te pagan tu parte de lo que vale lo cargado: {pct} por ciento.").format(pct=AJ.entero("sotano_parte_pct"))))
        llevas = ", ".join("%d %s" % (n, nombres.get(m, m)) for m, n in self.carga.items()) or tr("nada")
        rondas = max(0, AJ.entero("sotano_rondas") - self.ronda)
        titulo = tr("El sótano. Llevas {llevas}. Te queda tiempo para {n} cargas.").format(llevas=llevas, n=rondas) if rondas else \
            tr("El sótano. Llevas {llevas}. La furgoneta está llena: toca salir.").format(llevas=llevas)
        p.app.abrir(Menu(p.app, titulo, ops, escapable=False))

    def _cerrar_menu(self):
        p = self.p
        if isinstance(p.app.pila[-1], Menu) and p.app.pila[-1] is not p:
            p.app.cerrar(p.app.pila[-1])

    def _cargar(self, m, prisa, azar):
        p = self.p
        self._cerrar_menu()
        self.ronda += 1
        p.pasar_horas(0.25)
        p.son("caza_pasos", vol=0.5)
        if azar.random() * 100 < AJ("sotano_redada_prisa_pct" if prisa else "sotano_redada_pct"):
            return self._redada(azar)
        n = max(1, int(round(AJ("sotano_unidades") * (AJ("sotano_prisa") if prisa else 1.0) * azar.uniform(0.6, 1.4))))
        self.carga[m] = min(AJ.entero("sotano_max"), self.carga.get(m, 0) + n)
        nombres = dict(zip(MERCANCIAS, AJ.lista("nombres_mercancia")))
        p.decir(AJ.frase("frases_sotano_carga", rng=azar, n=n, cosa=nombres.get(m, m)))
        p.sis.contenido.instancia_punto(valor_carga(self.carga))
        self._sotano_menu(azar)

    def _redada(self, azar):
        p, j = self.p, self.j
        p.son("sirena_lejana", vol=0.7)
        p.decir(AJ.frase("frases_sotano_redada", rng=azar), True)
        self.carga = {}
        busqueda = AJ.entero("sotano_busqueda")
        if busqueda and not getattr(p, "en_servidor", False):
            j.estrellas = max(int(j.estrellas or 0), busqueda)
        p.sis.contenido.instancia_cerrar(0, float(busqueda), "redada")
        j.stats["redadas_sotano"] = j.stats.get("redadas_sotano", 0) + 1

    def _sotano_salir(self, azar):
        p, j = self.p, self.j
        self._cerrar_menu()
        neto = valor_carga(self.carga)
        botin = [[m, n] for m, n in self.carga.items()]
        self.carga = {}
        if neto <= 0:
            p.sis.contenido.instancia_cerrar(0, 0.0, "nada")
            p.decir(AJ.frase("frases_sotano_nada", rng=azar))
            return
        parte = p.sis.contenido.instancia_cerrar(neto, 0.0, "ok", botin)     # en un servidor: su escena privada, valorada por él
        if parte is None:
            contenido.ingreso(p, "bajos_fondos", neto)                       # o, sin escena, un ingreso que se justifica
        else:
            neto = parte
        j.dinero += neto
        if hasattr(p, "hon_negro"):
            p.hon_negro(neto)
        j.stats["sotanos"] = j.stats.get("sotanos", 0) + 1
        p.son("dinero", cat="interfaz", vol=0.5)
        p.decir(AJ.frase("frases_sotano_cobras", rng=azar, euros=euros(neto)))

    # ------------------------------------------------------------------ el móvil
    def opciones_movil(self, Opcion_):
        p = self.p
        if not contenido.permite(p, "bajos_fondos"):
            return contenido.opciones_fuera(p, "bajos_fondos", Opcion_, tr("Bajos fondos"))
        partes = [k for k in ("cara_nueva", "condena_por_otro", "infiltrados", "sotano_mercancia") if self.activo(k)]
        if not partes:
            return []
        return [Opcion_(tr("Bajos fondos"), self.menu, ayuda=tr("La clínica clandestina, quien paga por que cumplas su condena, buscar al infiltrado en tu banda "
                                                                "y mover mercancía en el sótano."))]

    def menu(self):
        p, st = self.p, self.st()

        def decir(fn):
            def f():
                t = fn()
                if t:
                    p.app.decir(t, True)
                m.refrescar(False)
            return f

        def ir_sotano():
            p.app.cerrar(m)
            texto = self.sotano()
            if texto:
                p.app.son("error")
                p.app.decir(texto, True)

        def senalar():
            def ops():
                out = [Opcion(f.get("n", "?"), (lambda f=f: (p.app.cerrar(ms), p.app.decir(self.senalar(f), True))),
                              ayuda=tr("Si es quien buscas, se va. Si no, le ofendes.")) for f in p.banda_fichas()]
                out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(ms)))
                return out
            ms = Menu(p.app, tr("¿Quién es el infiltrado?"), ops)
            p.app.abrir(ms)

        def ops():
            lista = []
            if self.activo("cara_nueva"):
                lista.append(Opcion(tr("La clínica clandestina: una cara nueva, {euros}").format(euros=euros(AJ.entero("cara_precio"))), decir(self.cara_nueva),
                                    ayuda=tr("La policía deja de buscarte y lo que te vieron hacer estos días se olvida. Duele y tarda en curar. No se repite hasta pasado un tiempo.")))
            o = st.oferta
            if o and self.activo("condena_por_otro"):
                lista.append(Opcion(tr("Cumplir {dias} por {quien} y cobrar {euros}").format(dias=justicia.dias_txt(o["dias"]), quien=o["quien"], euros=euros(o["euros"])),
                                    lambda: (p.app.cerrar(m), self.aceptar_oferta()),
                                    ayuda=tr("Cobras ya y entras en la cárcel en su lugar. Te queda el antecedente.")))
                lista.append(Opcion(tr("Rechazar la oferta"), decir(lambda: (setattr(st, "oferta", {}), tr("Borras el mensaje."))[1]), ayuda=tr("No vuelven a preguntar.")))
            if self.activo("sotano_mercancia"):
                listo = self.sotano_listo()
                lista.append(Opcion(tr("Mover mercancía en el sótano") + ("" if self._minuto() >= listo else tr(": hasta las {hora} no hay nada").format(
                                    hora="%02d:%02d" % (listo % 1440 // 60, listo % 60))), ir_sotano,
                                    ayuda=tr("Bajas a un sótano a cargar cajas hasta una furgoneta, con calma o deprisa. Deprisa cargas más, pero puede llegar una "
                                             "redada que se lo lleve todo. Al salir te pagan tu parte. En un servidor, es una escena privada para ti y tu grupo.")))
            if self.activo("infiltrados") and p.j.banda and hasattr(p, "banda_fichas"):
                lista.append(Opcion(tr("Pagar a alguien para que investigue a los tuyos: {euros}").format(euros=euros(AJ.entero("investigar_precio"))), decir(self.investigar),
                                    ayuda=tr("Te trae una pista. No siempre es buena.")))
                lista.append(Opcion(tr("Señalar al infiltrado"), senalar, ayuda=tr("Eliges a uno de los tuyos. Piénsalo bien.")))
            lista.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
            return lista
        m = Menu(p.app, tr("Bajos fondos"), ops)
        p.app.abrir(m)


def opciones(si_no):
    return [si_no("cara_nueva", tr("La clínica clandestina: cambiar de cara"),
                  tr("Con sí, que es lo de serie, en el móvil, en Bajos fondos, puedes pagar una cara nueva: la policía deja de buscarte y se olvida lo que te vieron "
                     "hacer estos días. Duele, tarda en curar y no se repite hasta pasado un tiempo. Con no, no sale.")),
            si_no("condena_por_otro", tr("Cumplir condena por otro"),
                  tr("Con sí, que es lo de serie, de vez en cuando alguien te ofrece por el móvil un buen dinero por entrar en la cárcel en su lugar. Hace falta tener activado el juicio y la cárcel. Con no, no llegan ofertas.")),
            si_no("recursos_juicio", tr("Recurrir la sentencia"),
                  tr("Con sí, que es lo de serie, ya en la cárcel puedes pagar a un abogado que recurra tu condena: días después llega la respuesta, y a veces te la rebajan. "
                     "Hace falta tener activado el juicio y la cárcel. Con no, la sentencia es firme.")),
            si_no("sociedad_carcel", tr("La sociedad de la cárcel: negocios y motines"),
                  tr("Con sí, que es lo de serie, en la cárcel se trapichea con tabaco y teléfonos, hay funcionarios que se dejan comprar y de vez en cuando hay motines en "
                     "los que eliges de qué lado estás. Hace falta tener activado el juicio y la cárcel. Con no, nada de eso.")),
            si_no("sotano_mercancia", tr("Mover mercancía en el sótano"),
                  tr("Con sí, que es lo de serie, en el móvil, en Bajos fondos, puedes bajar de vez en cuando a un sótano a cargar cajas de tabaco, teléfonos, "
                     "relojes o tarjetas hasta una furgoneta: con calma o deprisa, que carga más pero puede traer una redada que se lo lleva todo. Al salir te "
                     "pagan tu parte. En un servidor es una escena privada para ti y tu grupo, y lo que vale lo cargado lo calcula el servidor. Con no, no sale.")),
            si_no("infiltrados", tr("Infiltrados en tu banda"),
                  tr("Con sí, que es lo de serie, con una banda de unos cuantos la policía puede colarte a alguien: llegan pistas, puedes pagar a quien investigue y señalar "
                     "al que crees que es. Si no lo encuentras a tiempo, llega una redada. Con no, no hay infiltrados."))]
