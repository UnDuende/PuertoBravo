"""Trabajar detrás del mostrador, jugándolo (issue 55): la jornada de dependiente y llevar en persona tu tienda, tu bar, tu
club o tu taller.

Cómo va una jornada:

- Los clientes entran de uno en uno y piden algo. Lo buscas de oído por las secciones de la tienda (en una tienda de comida,
  sus pasillos de verdad, los de la tienda por dentro, compra.py), lo llevas al mostrador y lo pasas por caja.
- En la caja dices el precio, cobras y das el cambio, eligiendo entre unas cifras. Lo que cobres de menos o devuelvas de
  más falta al cerrar la caja y sale de tu sueldo.
- Entre cliente y cliente, a veces, hay tareas: reponer un estante, colocar un pedido que ha llegado al almacén o mirar
  lo que caduca.
- Hay clientes de todo tipo, cada uno con su manera de ser: con prisa, charlatanes, maleducados, quien pide descuento,
  un ladrón al que puedes parar o denunciar, y una persona mayor que necesita ayuda.
- Al terminar: sueldo, más un extra por cada cliente contento y otro si la caja cuadra. Cuenta como jornada para el
  contrato fijo y los ascensos, y una jornada buena cuenta más.

En un local tuyo (locales.py) la jornada es la misma, pero el dinero es tuyo: lo que vendes, menos lo que te costó el
género, y un extra sobre lo que da el local. Allí lo que se vende sale de tu género, y si se acaba no hay qué vender.

Todo lo que se dice, los clientes, las secciones de cada mostrador y los números están en los datos (vida.json:
dependiente, clientes_tienda y mostradores). La jornada rápida de siempre (vida.py) sigue estando para quien no quiera
jugarla.
"""
from .i18n import tr
import random

import pygame

from . import sistemas
from .ajustes import Ajustes
from .menus import Menu, Opcion

AJ = Ajustes("dependiente", {
    "clientes_min": 4, "clientes_max": 6, "articulos_max": 3, "paciencia": 8, "paciencia_prisa": 4, "opciones": 4,
    "extra_contento": 5, "extra_caja": 15, "nota_buena": 70, "nota_mala": 40, "servicio_extra": 1, "horas": 8, "prob_tarea": 70,
    "prob_queja_precio": 60, "ladron_parar": 65, "ladron_dano": 12, "ladron_policia": 75, "ladron_pista": 70, "descuento_pct": 10,
    "prestigio_ayuda": 1, "prestigio_ladron": 1, "propina_max": 2, "en_persona_pct": 150, "margen_propio": 40, "genero_tope": 8,
    "genero_coste": 45, "charla_minutos": 20, "paciencia_por_articulo": 2, "paciencia_recorrido_pct": 100, "paciencia_poca_pct": 60, "paciencia_mucha_pct": 200,
    "nota_inicio": 60, "nota_contento": 6, "nota_enfado": 8, "nota_error": 4, "nota_tarea": 4, "nota_pendiente": 3, "nota_ladron": 6,
}, {
    "billetes": ["5", "10", "20", "50"],
    "frases_inicio": [tr("Te colocas detrás del mostrador de {lugar}. La jornada empieza.")],
    "frases_siguiente": [tr("Entra otro cliente.")],
    "frases_sin_clientes": [tr("Ya no entra nadie más: es la hora de cerrar la caja.")],
    "frases_mal_articulo": [tr("«Esto no es lo que le he pedido». Lo devuelves a su sitio.")],
    "frases_precio_bien": [tr("Asiente y saca la cartera.")],
    "frases_precio_alto": [tr("«Si eso son {total}», protesta. Lo corriges.")],
    "frases_precio_alto_cuela": [tr("Paga {dices} sin rechistar. Le has cobrado {sobra} de más.")],
    "frases_precio_bajo": [tr("Paga {dices}. Eran {total}: faltan {falta}.")],
    "frases_cambio_bien": [tr("Cuenta el cambio y se lo guarda.")],
    "frases_cambio_mas": [tr("Le has dado {euros} de más.")],
    "frases_cambio_menos": [tr("«Me faltan {euros}». Se los das.")],
    "frases_impaciente": [tr("El cliente resopla y mira el reloj.")],
    "frases_se_va": [tr("Se cansa de esperar y se va sin comprar.")],
    "frases_ultimo_aviso": [tr("«¿Le falta mucho? Si no, me voy», avisa el cliente.")],
    "frases_tarea_reponer": [tr("Falta género en {seccion}.")],
    "frases_tarea_pedido": [tr("Ha llegado un pedido: hay cajas en el almacén para colocar.")],
    "frases_tarea_caduca": [tr("En {seccion} hay que revisar lo que caduca.")],
    "frases_reponer": [tr("Repones el estante de {seccion}.")],
    "frases_pedido_bien": [tr("{cosa}: a {seccion}, donde le toca.")],
    "frases_pedido_mal": [tr("{cosa} no va en {seccion}.")],
    "frases_caduca_bien": [tr("Retiras {cosa}: estaba caducado.")],
    "frases_caduca_mal": [tr("{cosa} aún aguanta: lo vuelves a colocar.")],
    "frases_caja_cuadra": [tr("La caja cuadra.")],
    "frases_caja_falta": [tr("Faltan {euros} en la caja: salen de tu sueldo.")],
    "frases_caja_sobra": [tr("Sobran {euros} en la caja.")],
    "frases_fin": [tr("Fin de la jornada: {clientes} atendidos, {contentos} contentos. Cobras {euros} euros. Son las {hora}.")],
    "frases_fin_propio": [tr("Cierras tu local: {clientes} atendidos, {contentos} contentos, y {euros} euros para ti. Son las {hora}.")],
    "frases_nota_buena": [tr("«Buena jornada», te dicen.")],
    "frases_nota_mala": [tr("«Mañana mejor, ¿eh?», te dicen al salir.")],
}, cero=("extra_contento", "extra_caja", "servicio_extra", "prob_tarea", "prob_queja_precio", "ladron_dano", "ladron_pista", "descuento_pct", "prestigio_ayuda",
         "prestigio_ladron", "propina_max", "en_persona_pct", "margen_propio", "genero_coste", "charla_minutos", "paciencia_por_articulo", "paciencia_recorrido_pct", "nota_contento", "nota_enfado", "nota_error",
         "nota_tarea", "nota_pendiente", "nota_ladron"))

CLASES = ("normal", "prisa", "charlatan", "maleducado", "descuento", "ladron", "mayor")
TAREAS = ("reponer", "pedido", "caduca")
SIN_PRISA = 10 ** 6                                              # los pasos de quien no se va nunca (paciencia_clientes «sin_prisa»)


def paciencia_clientes(p):
    """La opción «La paciencia de tus clientes»: normal, poca, mucha o sin_prisa."""
    cfg = getattr(p, "cfg", None)
    return cfg["paciencia_clientes"] if cfg is not None else "normal"


def opciones(lista_p):
    """La opción, en Opciones, Vida, reputación y consecuencias, junto a la gente que entra en tus negocios."""
    return [lista_p("paciencia_clientes", tr("La paciencia de tus clientes detrás del mostrador"),
                    {"normal": tr("normal"), "poca": tr("poca, se van antes"), "mucha": tr("mucha, esperan el doble"), "sin_prisa": tr("sin prisa, no se van nunca")},
                    tr("Cuando atiendes tú en persona, de dependiente o en tu propio local, cada vez que vas de una sección a otra el cliente espera un paso. "
                       "Con normal, que es lo de serie, espera lo que le hace falta para ir a la sección más lejana de lo que pide y volver, y algo más por cada cosa de más: "
                       "quien pide una caña, unos calamares y un cortado espera más que quien pide solo un café. A mitad de su paciencia resopla, y en el último paso avisa "
                       "de que se va; los dos avisos suenan con un tamborileo en el mostrador. Quien tiene prisa espera menos. Con poca, se van antes; con mucha, esperan el doble; "
                       "con sin prisa, nadie se va ni se enfada por esperar, y no hay avisos."))]

# ------------------------------------------------------------------ lo de serie, por si faltan los datos
CLIENTES = [{"id": "normal", "nombre": tr("Un cliente de siempre"), "clase": "normal", "peso": 1, "entra": [tr("Entra un cliente.")],
             "pide": [tr("«Buenas. Quería {cosas}».")], "contento": [tr("«Gracias».")], "enfado": [tr("Se va de mal humor.")]}]
MOSTRADORES = [{"id": "supermercado", "nombre": tr("dependiente de supermercado"), "jornada": "dependiente", "sueldo": 95, "empleo": True,
                "tipos_tienda": ["supermercado", "ultramarinos"]}]


def _lista(p, clave, serie):
    lista = [x for x in p.datos.get(clave, []) if isinstance(x, dict) and x.get("id")]
    return lista or serie


def _n(d, k, serie=0.0):
    try:
        return float((d or {}).get(k, serie) or 0)
    except (TypeError, ValueError):
        return float(serie)


def clientes(p):
    return [c for c in _lista(p, "clientes_tienda", CLIENTES) if c.get("clase", "normal") in CLASES]


def mostradores(p):
    return _lista(p, "mostradores", MOSTRADORES)


def mostrador(p, ident):
    return next((m for m in mostradores(p) if m["id"] == ident), None)


def mostrador_de(p, l, empleo=False):
    """El mostrador que tiene un lugar: por su identificador, por la clase de tienda de comida que es o por su tipo. None si
    no tiene. Con `empleo`, solo los que se pueden trabajar de dependiente para otro."""
    if l is None:
        return None
    lista = [m for m in mostradores(p) if not empleo or m.get("empleo")]
    m = next((m for m in lista if l.id in (m.get("lugares") or [])), None)
    if m is None and l.tipo == "tienda":
        tt = p.tipo_tienda(l)
        m = next((m for m in lista if tt and tt["id"] in (m.get("tipos_tienda") or [])), None) if tt else None
    if m is None:
        m = next((m for m in lista if l.tipo in (m.get("tipos_lugar") or [])), None)
    if m is not None and not m.get("secciones") and not p.surtido(l):
        return None                                            # una tienda de comida sin nada que vender
    return m


def catalogo(p, l, mo):
    """Las secciones de un mostrador con lo que se vende en cada una: [(sección, [artículos])]. Un artículo es
    {"id", "nombre", "precio", "pista"}. Con secciones propias en los datos, esas; si no, los pasillos de la tienda de comida."""
    out = []
    if mo.get("secciones"):
        for s in mo["secciones"]:
            if not isinstance(s, dict) or not s.get("id"):
                continue
            arts = [dict(a, precio=max(1, int(_n(a, "precio", 1)))) for a in s.get("articulos") or [] if isinstance(a, dict) and a.get("id") and a.get("nombre")]
            if arts:
                out.append(({"id": s["id"], "nombre": s.get("nombre") or s["id"], "desc": s.get("desc", ""), **({"genero_coste": s["genero_coste"]} if s.get("genero_coste") else {})}, arts))
        return out
    for pa, genero in p.surtido(l):
        arts = [{"id": x["id"], "nombre": x["nombre"], "precio": p.precio_producto(l, x)} for x in genero]
        out.append(({"id": pa["id"], "nombre": pa["nombre"], "desc": pa.get("desc", "")}, arts))
    return out


def _euros(n):
    n = int(n)
    return tr("{n} euro").format(n=n) if n == 1 else tr("{n} euros").format(n=n)


def _junta(nombres):
    nombres = [x for x in nombres if x]
    if not nombres:
        return tr("nada")
    return nombres[0] if len(nombres) == 1 else ", ".join(nombres[:-1]) + tr(" y ") + nombres[-1]


def _frase(lista, rng, **kw):
    t = rng.choice(lista) if lista else ""
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return t


# ============================================================================ la jornada, sin pantalla
class Turno:
    """El estado de una jornada detrás del mostrador. No sabe nada de teclas: la pantalla lo maneja, y las pruebas también.
    Cada método devuelve la frase que hay que decir."""

    def __init__(self, p, l, mo, propio=None, rng=None):
        self.p, self.l, self.mo = p, l, mo
        self.propio = propio                                     # el estado del local (locales.py) si es tuyo, o None
        self.rng = rng or random.Random()
        precios = (propio or {}).get("precios", "normales")
        from . import locales
        self.factor = 1.0 + {"bajos": -locales.AJ("precios_bajos"), "altos": locales.AJ("precios_altos")}.get(precios, 0.0) / 100.0 if propio else 1.0
        vendes = (propio or {}).get("vendes")
        self.secciones = [(s, [dict(a, precio=max(1, int(round(a["precio"] * self.factor)))) for a in arts]) for s, arts in catalogo(p, l, mo)
                          if not propio or vendes is None or s["id"] in vendes]
        self.arts = {a["id"]: (s, a) for s, arts in self.secciones for a in arts}
        self.tareas_ok = [t for t in (mo.get("tareas") or TAREAS) if t in TAREAS]
        self.n = self.rng.randint(*sorted((AJ.entero("clientes_min"), AJ.entero("clientes_max"))))
        self.atendidos = 0                                       # los que han pasado por el mostrador, compren o no
        self.servidos = 0
        self.contentos = self.enfadados = 0
        self.falta = self.sobra = 0                              # lo que no cuadra en la caja
        self.ventas = 0                                          # lo que de verdad ha entrado en la caja
        self.merma = 0                                           # lo que se ha llevado un ladrón
        self.propinas = 0
        self.errores = self.tareas_hechas = self.tareas_mal = 0
        self.ladrones_parados = self.ladrones_idos = 0
        self.ayudados = 0
        self.extra_nota = 0
        self.cliente = None
        self.llevas = {}
        self.tareas = []
        self.terminado = False

    # ------------------------------------------------------------------ clientes
    def quedan(self):
        return max(0, self.n - self.atendidos - (1 if self.cliente else 0))

    def _stock(self, aid):
        if not self.propio:
            return 99
        s = self.arts[aid][0]["id"]
        return int((self.propio.get("genero") or {}).get(s, 0))

    def _sacar_stock(self, aid, k=1):
        if self.propio:
            g = self.propio.setdefault("genero", {})
            s = self.arts[aid][0]["id"]
            g[s] = max(0, int(g.get(s, 0)) - k)

    def nuevo_cliente(self):
        """Entra el siguiente cliente y dice lo que quiere. Devuelve la frase, o la de que ya no entra nadie."""
        if self.cliente or not self.secciones:
            return ""
        if self.atendidos >= self.n:
            return _frase(AJ.lista("frases_sin_clientes"), self.rng)
        permitidas = self.mo.get("clientes")
        tipos = [c for c in clientes(self.p) if not permitidas or c.get("clase", "normal") in permitidas or c["id"] in permitidas] or clientes(self.p)
        tipo = self.rng.choices(tipos, weights=[max(0.0, _n(c, "peso", 1)) or 0.01 for c in tipos])[0]
        clase = tipo.get("clase", "normal")
        cuantos = self.rng.randint(1, max(1, min(AJ.entero("articulos_max"), int(_n(tipo, "articulos_max", AJ("articulos_max"))))))
        if self.mo.get("pide_pista"):
            cuantos = 1                                          # en el taller, una avería cada vez
        pide = {}
        todos = list(self.arts)
        for _ in range(cuantos):
            aid = self.rng.choice(todos)
            pide[aid] = pide.get(aid, 0) + 1
        self.cliente = {"tipo": tipo, "clase": clase, "pide": pide, "paciencia": self.paciencia_de(tipo, clase, pide), "pasos": 0, "fase": "pide", "errores": 0,
                        "charla": None, "trato": None, "descuento": None, "ayudado": False, "sospecha": False, "robado": None, "aviso": False,
                        "ultimo_aviso": False}
        if clase == "ladron":
            self.cliente["robado"] = self.rng.choice(todos)
        self.llevas = {}
        return self._entra_txt()

    def paciencia_de(self, tipo, clase, pide):
        """Los pasos que espera un cliente: los suyos (o los de los números de la jornada), más los que hacen falta para ir
        a la sección más lejana a por lo que pide y volver, más unos pocos por cada cosa de más; y todo, según la opción
        «La paciencia de tus clientes». Sin prisa, no se va nunca."""
        modo = paciencia_clientes(self.p)
        if modo == "sin_prisa":
            return SIN_PRISA
        base = _n(tipo, "paciencia", AJ("paciencia_prisa") if clase == "prisa" else AJ("paciencia"))
        orden = [s["id"] for s, _ in self.secciones]
        lejos = max((orden.index(self.arts[aid][0]["id"]) + 1 for aid in pide if aid in self.arts), default=0)
        base += 2 * lejos * AJ("paciencia_recorrido_pct") / 100.0 + AJ("paciencia_por_articulo") * max(0, sum(pide.values()) - 1)
        base *= {"poca": AJ("paciencia_poca_pct"), "mucha": AJ("paciencia_mucha_pct")}.get(modo, 100) / 100.0
        return max(2, int(round(base)))

    def cosas_txt(self, pide=None):
        pide = self.cliente["pide"] if pide is None else pide
        partes = []
        for aid, k in pide.items():
            a = self.arts[aid][1]
            if self.mo.get("pide_pista") and a.get("pista"):
                partes.append(a["pista"])
            else:
                partes.append(a["nombre"].lower() if k == 1 else tr("{n} de {cosa}").format(n=k, cosa=a["nombre"].lower()))
        return _junta(partes)

    def _entra_txt(self):
        c = self.cliente
        t = c["tipo"]
        partes = [_frase(t.get("entra") or AJ.lista("frases_siguiente"), self.rng), _frase(t.get("pide") or [tr("«Quería {cosas}».")], self.rng, cosas=self.cosas_txt())]
        if c["clase"] == "charlatan" and t.get("extra"):
            partes.append(_frase(t["extra"], self.rng))
        elif c["clase"] == "maleducado" and t.get("extra"):
            partes.append(_frase(t["extra"], self.rng))
        if self.mo.get("pide_pista"):
            partes.append(tr("Tendrás que saber qué arreglo le hace falta."))
        return " ".join(x for x in partes if x)

    def pide_txt(self):
        """Lo que pide el cliente y lo que llevas, para repetirlo."""
        if not self.cliente:
            return (tr("No hay nadie en el mostrador. Quedan {n} clientes por llegar.").format(n=self.quedan()) if self.quedan() else tr("Ya no queda nadie por atender."))
        c = self.cliente
        t = tr("{cliente} pide {cosas}.").format(cliente=c["tipo"].get("nombre", tr("El cliente")), cosas=self.cosas_txt())
        t += " " + (tr("Llevas {cosas}.").format(cosas=self.llevas_txt()) if self.llevas else tr("No llevas nada todavía."))
        if c["fase"] == "precio":
            t += " " + tr("Ya está en la caja: falta decirle el precio.")
        elif c["fase"] == "cambio":
            t += " " + tr("Te ha dado {billete}: falta darle el cambio.").format(billete=_euros(c["billete"]))
        return t

    def llevas_txt(self):
        return _junta(self.arts[aid][1]["nombre"].lower() if k == 1 else tr("{n} de {cosa}").format(n=k, cosa=self.arts[aid][1]["nombre"].lower())
                      for aid, k in self.llevas.items())

    def paso(self):
        """Te mueves por la tienda: el cliente espera, y si es un ladrón, quizá lo notas. Devuelve la frase, o vacía."""
        c = self.cliente
        if not c or c["fase"] != "pide" or c["ayudado"]:
            return ""
        c["pasos"] += 1
        partes = []
        if c["clase"] == "ladron" and not c["sospecha"] and self.rng.random() * 100 < AJ("ladron_pista"):
            c["sospecha"] = True
            sec = self.arts[c["robado"]][0]["nombre"]
            partes.append(_frase(c["tipo"].get("extra") or [tr("Desde {seccion} oyes algo raro: alguien se ha guardado algo.")], self.rng, seccion=sec)
                          + " " + tr("Al volver al mostrador podrás pararle o llamar a la policía."))
        if c["pasos"] >= c["paciencia"] // 2 + 1 and not c["aviso"]:
            c["aviso"] = True
            self.p.son("cliente_impaciente", cat="interfaz", vol=0.6)
            partes.append(_frase(AJ.lista("frases_impaciente"), self.rng))
        elif c["pasos"] == c["paciencia"] and not c["ultimo_aviso"] and c["paciencia"] >= 4:
            c["ultimo_aviso"] = True                             # el último paso que aguanta: avisa antes de irse
            self.p.son("cliente_impaciente", cat="interfaz", vol=0.8)
            partes.append(_frase(AJ.lista("frases_ultimo_aviso"), self.rng))
        if c["pasos"] > c["paciencia"]:
            partes.append(self._se_va())
        return " ".join(partes)

    def _se_va(self):
        c = self.cliente
        frase = _frase(AJ.lista("frases_se_va"), self.rng)
        self._enfado()
        if c["clase"] == "ladron":
            self._ladron_se_va()
        return (frase + " " + self._fin_cliente()).strip()

    def _contento(self):
        self.contentos += 1
        self.p.son("cliente_contento", cat="interfaz", vol=0.6)
        return _frase(self.cliente["tipo"].get("contento") or [tr("«Gracias».")], self.rng)

    def _enfado(self):
        self.enfadados += 1
        self.p.son("cliente_enfadado", cat="interfaz", vol=0.6)
        return _frase(self.cliente["tipo"].get("enfado") or [tr("Se va de mal humor.")], self.rng)

    def _fin_cliente(self):
        self.atendidos += 1
        self.cliente = None
        self.llevas = {}
        if self.tareas_ok and len(self.tareas) < 3 and self.rng.random() * 100 < AJ("prob_tarea"):
            return self._nueva_tarea()
        return ""

    # ------------------------------------------------------------------ lo que llevas
    def coger(self, aid, delta=1):
        s, a = self.arts[aid]
        if delta > 0:
            if self._stock(aid) - self.llevas.get(aid, 0) <= 0:
                self.p.app.son("error")
                return tr("{cosa}: no queda. Habrá que encargar género.").format(cosa=a["nombre"])
            self.llevas[aid] = self.llevas.get(aid, 0) + 1
            self.p.app.son("cesta")
            return tr("Coges {cosa}. Llevas {n} de esto.").format(cosa=a["nombre"].lower(), n=self.llevas[aid])
        if not self.llevas.get(aid):
            self.p.app.son("menu_borde")
            return tr("De eso no llevas.")
        self.llevas[aid] -= 1
        if self.llevas[aid] <= 0:
            del self.llevas[aid]
        self.p.app.son("cesta", tono=0.75, vol=0.7)
        return tr("Devuelves {cosa} al estante.").format(cosa=a["nombre"].lower())

    def ayudar_mayor(self):
        """Acompañas a la persona mayor a buscarlo: se lo encuentras tú, sin prisa."""
        c = self.cliente
        if not c or c["clase"] != "mayor" or c["ayudado"]:
            return ""
        c["ayudado"] = True
        faltan = {aid: k for aid, k in c["pide"].items() if self._stock(aid) >= k}
        self.llevas = dict(faltan)
        self.p.pasar_horas(AJ("charla_minutos") / 60.0)
        self.ayudados += 1
        return _frase(c["tipo"].get("extra") or [tr("Le acompañas despacio y le ayudas a encontrarlo todo.")], self.rng) + " " + tr("Ya lo tienes todo en el mostrador.")

    def charla(self, como):
        """Al charlatán: escucharle («escuchar»), cortarle con amabilidad («cortar») o despacharle sin más («seco»)."""
        c = self.cliente
        if not c or c["clase"] != "charlatan" or c["charla"]:
            return ""
        c["charla"] = como
        if como == "escuchar":
            self.p.pasar_horas(AJ("charla_minutos") / 60.0)
            c["paciencia"] += 4
            return tr("Le escuchas un rato. Se le ilumina la cara.")
        if como == "cortar":
            return tr("Le sonríes y le dices que hoy vas con prisa. Lo entiende.")
        return tr("Le cortas en seco. Se calla, ofendido.")

    def trato(self, como):
        """Al maleducado: calma («calma»), contestarle igual («igual») o pedirle que se vaya («echar»)."""
        c = self.cliente
        if not c or c["clase"] != "maleducado" or c["trato"]:
            return ""
        c["trato"] = como
        if como == "calma":
            self.extra_nota += 2
            return tr("Respiras hondo y le contestas con educación. Se queda sin argumentos.")
        if como == "igual":
            self.errores += 1
            return tr("Le contestas igual de mal. Se arma una buena en el mostrador.")
        frase = tr("Le pides que se vaya. Se marcha, maldiciendo.")
        self._enfado()
        return (frase + " " + self._fin_cliente()).strip()

    def no_hay(self):
        """Le dices que no os queda de lo que pide. Si es verdad, se va sin comprar; si sí que queda, es un error."""
        c = self.cliente
        if not c or c["fase"] != "pide":
            return ""
        if all(self._stock(aid) >= k for aid, k in c["pide"].items()):
            self.errores += 1
            c["errores"] += 1
            return tr("Sí que queda: está en su sección. Ve a buscarlo.")
        frase = tr("Le dices que no os queda. ") + self._enfado()
        if c["clase"] == "ladron":
            self._ladron_se_va()
        return (frase + " " + self._fin_cliente()).strip()

    def servir(self):
        """Pasas por caja lo que llevas. Si no es lo que pide, lo dice; si lo es, pasa a decir el precio."""
        c = self.cliente
        if not c or c["fase"] != "pide":
            return ""
        if not self.llevas:
            self.p.app.son("error")
            return tr("No llevas nada. Ve a buscar lo que pide a su sección.")
        if self.llevas != c["pide"]:
            c["errores"] += 1
            self.errores += 1
            self.llevas = {}
            c["paciencia"] -= 2
            frase = _frase(AJ.lista("frases_mal_articulo"), self.rng) + " " + tr("Pedía {cosas}.").format(cosas=self.cosas_txt())
            if c["pasos"] > c["paciencia"]:
                frase += " " + self._se_va()
            return frase
        for _ in range(sum(self.llevas.values())):
            self.p.son("escaner_caja", cat="interfaz", vol=0.6)
        c["fase"] = "descuento" if c["clase"] == "descuento" else "precio"
        if c["fase"] == "descuento":
            return tr("Pasas todo por el lector. ") + _frase(c["tipo"].get("extra") or [tr("«¿Me hace un descuento?»")], self.rng)
        return tr("Pasas todo por el lector. Ahora, el precio: ¿cuánto es?")

    def descuento(self, dar):
        c = self.cliente
        if not c or c["fase"] != "descuento":
            return ""
        c["descuento"] = bool(dar)
        c["fase"] = "precio"
        if dar:
            return tr("Le haces un {n} por ciento de descuento. Ahora, el precio: ¿cuánto es, con el descuento?").format(n=AJ.entero("descuento_pct"))
        return tr("Le dices que no, con educación. Ahora, el precio: ¿cuánto es?")

    def total_lista(self):
        """El precio de la lista, sin descuento."""
        return sum(self.arts[aid][1]["precio"] * k for aid, k in self.cliente["pide"].items())

    def total(self):
        """Lo que hay que cobrar de verdad: con el descuento, si se lo has hecho."""
        t = self.total_lista()
        if self.cliente.get("descuento"):
            t = max(1, int(round(t * (1 - AJ("descuento_pct") / 100.0))))
        return t

    def _opciones(self, correcto):
        """Unas cuantas cifras para elegir, una de ellas la buena, sin repetir y sin negativos."""
        n = max(2, AJ.entero("opciones"))
        ops = {correcto}
        saltos = [1, 2, 3, 5, 10, -1, -2, -3, -5]
        while len(ops) < n:
            x = correcto + self.rng.choice(saltos)
            if x >= 0:
                ops.add(x)
        ops = list(ops)
        self.rng.shuffle(ops)
        return ops

    def opciones_precio(self):
        c = self.cliente
        if "ops_precio" not in c:
            c["ops_precio"] = self._opciones(self.total())
        return c["ops_precio"]

    def decir_precio(self, dices):
        """Le dices al cliente lo que es. Si cobras de más, puede notarlo; si cobras de menos, falta en la caja."""
        c = self.cliente
        if not c or c["fase"] != "precio":
            return ""
        total = self.total()
        partes = []
        if dices > total:
            if self.rng.random() * 100 < AJ("prob_queja_precio"):
                c["errores"] += 1
                self.errores += 1
                c.pop("ops_precio", None)
                return _frase(AJ.lista("frases_precio_alto"), self.rng, dices=_euros(dices), total=_euros(total)) + " " + tr("Vuelve a decirle el precio.")
            self.errores += 1
            partes.append(_frase(AJ.lista("frases_precio_alto_cuela"), self.rng, dices=_euros(dices), sobra=_euros(dices - total)))
        elif dices < total:
            self.errores += 1
            partes.append(_frase(AJ.lista("frases_precio_bajo"), self.rng, dices=_euros(dices), total=_euros(total), falta=_euros(total - dices)))
        else:
            partes.append(_frase(AJ.lista("frases_precio_bien"), self.rng))
        c["cobras"] = dices
        c["debe"] = total
        billetes = sorted(int(b) for b in AJ.lista("billetes") if str(b).isdigit() and int(b) > 0) or [5, 10, 20, 50]
        mayores = [b for b in billetes if b >= dices]
        if not mayores:
            bil = (dices // billetes[-1] + 1) * billetes[-1]
        else:
            bil = mayores[0] if self.rng.random() < 0.6 or len(mayores) == 1 else mayores[1]
        c["billete"] = bil
        c["fase"] = "cambio"
        partes.append(tr("Te da {billete}. ¿Cuánto le devuelves?").format(billete=_euros(bil)))
        return " ".join(partes)

    def opciones_cambio(self):
        c = self.cliente
        if "ops_cambio" not in c:
            c["ops_cambio"] = self._opciones(c["billete"] - c["cobras"])
        return c["ops_cambio"]

    def dar_cambio(self, das):
        """Das el cambio y se cierra la venta: cuenta para la caja, el género y el humor del cliente."""
        c = self.cliente
        if not c or c["fase"] != "cambio":
            return ""
        bueno = c["billete"] - c["cobras"]
        partes = []
        self.p.son("caja", cat="interfaz", vol=0.6)
        if das > bueno:
            self.errores += 1
            c["errores"] += 1
            partes.append(_frase(AJ.lista("frases_cambio_mas"), self.rng, euros=_euros(das - bueno)))
        elif das < bueno:
            self.errores += 1
            c["errores"] += 1
            partes.append(_frase(AJ.lista("frases_cambio_menos"), self.rng, euros=_euros(bueno - das)))
            das = bueno                                          # te lo reclama y se lo das
        else:
            partes.append(_frase(AJ.lista("frases_cambio_bien"), self.rng))
        entra = c["billete"] - das                               # lo que de verdad se queda en la caja
        self.ventas += entra
        diferencia = entra - (self.total_lista() if not self.propio else c["debe"])     # para otro, el descuento que no te han autorizado también falta
        if diferencia < 0:
            self.falta += -diferencia
        elif diferencia > 0:
            self.sobra += diferencia
        for aid, k in c["pide"].items():
            self._sacar_stock(aid, k)
        self.servidos += 1
        # ¿se va contento?
        bien = c["errores"] == 0 and c["pasos"] <= c["paciencia"]
        if c["clase"] == "charlatan":
            bien = bien and (c["charla"] == "escuchar" or (c["charla"] == "cortar" and self.rng.random() < 0.5))
        elif c["clase"] == "maleducado":
            bien = bien and c["trato"] == "calma"
        elif c["clase"] == "descuento":
            bien = bien and (c["descuento"] or self.rng.random() < 0.4)
        elif c["clase"] == "mayor":
            bien = bien and c["ayudado"]
        if self.propio and self.factor > 1.0 and self.rng.random() < self.factor - 1.0:
            bien = False
            partes.append(tr("«Qué caro está todo aquí», refunfuña."))
        if c["clase"] == "mayor" and c["ayudado"]:
            self.p.cambiar_ciudadania(AJ("prestigio_ayuda"))
        if c["clase"] == "ladron":
            partes.append(self._ladron_paga())
        elif bien:
            partes.append(self._contento())
            if AJ.entero("propina_max") > 0 and self.rng.random() < 0.3:
                pr = self.rng.randint(1, AJ.entero("propina_max"))
                self.propinas += pr
                partes.append(tr("Te deja {euros} de propina.").format(euros=_euros(pr)))
        else:
            partes.append(self._enfado())
        tarea = self._fin_cliente()
        if tarea:
            partes.append(tarea)
        return " ".join(x for x in partes if x)

    # ------------------------------------------------------------------ el ladrón
    def ladron_visible(self):
        c = self.cliente
        return bool(c and c["clase"] == "ladron" and c["sospecha"])

    def _ladron_paga(self):
        """El ladrón paga lo que pidió y se va con lo que se ha guardado, si nadie le ha parado."""
        c = self.cliente
        robado = self.arts[c["robado"]][1]["nombre"].lower() if c.get("robado") else ""     # antes de que se vaya con ello
        self._ladron_se_va()
        frase = tr("Paga lo poco que ha pedido y sale deprisa.")
        if robado and not c["sospecha"]:
            frase += " " + tr("Más tarde echas en falta {cosa} en el estante: te lo han robado.").format(cosa=robado)
        return frase

    def _ladron_se_va(self):
        c = self.cliente
        if c and c.get("robado"):
            a = self.arts[c["robado"]][1]
            self.merma += a["precio"]
            self._sacar_stock(c["robado"])
            self.ladrones_idos += 1
            c["robado"] = None

    def ladron(self, que):
        """Lo que haces con el ladrón: pararle («parar»), llamar a la policía («policia») o dejarle ir («dejar»)."""
        c = self.cliente
        if not self.ladron_visible():
            return ""
        a = self.arts[c["robado"]][1] if c.get("robado") else None
        if que == "parar":
            if self.rng.random() * 100 < AJ("ladron_parar"):
                frase = tr("Le cortas el paso en la puerta y le haces vaciar los bolsillos: lleva {cosa}. Se va con las manos vacías.").format(cosa=a["nombre"].lower() if a else tr("nada"))
                self._ladron_parado()
            else:
                self.p.j.salud = max(1.0, self.p.j.salud - AJ("ladron_dano"))
                self.p.son("golpe", cat="interfaz")
                frase = tr("Le cortas el paso, pero te da un empujón y escapa con lo que llevaba. Te has llevado un golpe.")
                self._ladron_se_va()
        elif que == "policia":
            self.p.son("sirena", cat="interfaz", vol=0.4)
            self.p.pasar_horas(0.5)
            if self.rng.random() * 100 < AJ("ladron_policia"):
                frase = tr("Llamas a la policía. Una patrulla le alcanza a la vuelta de la esquina y te devuelven {cosa}.").format(cosa=a["nombre"].lower() if a else tr("lo robado"))
                self._ladron_parado()
            else:
                frase = tr("Llamas a la policía, pero cuando llegan ya no está. Se ha llevado {cosa}.").format(cosa=a["nombre"].lower() if a else tr("algo"))
                self._ladron_se_va()
        else:
            frase = tr("Le dejas ir. Se lleva {cosa} sin pagar.").format(cosa=a["nombre"].lower() if a else tr("algo"))
            self._ladron_se_va()
            self.errores += 1
        return (frase + " " + self._fin_cliente()).strip()

    def _ladron_parado(self):
        self.ladrones_parados += 1
        self.p.cambiar_ciudadania(AJ("prestigio_ladron"))
        self.cliente["robado"] = None

    # ------------------------------------------------------------------ tareas entre clientes
    def _nueva_tarea(self):
        tipos = [t for t in self.tareas_ok if not any(x["tipo"] == t for x in self.tareas)]
        if not tipos:
            return ""
        tipo = self.rng.choice(tipos)
        s, arts = self.rng.choice(self.secciones)
        if tipo == "reponer":
            self.tareas.append({"tipo": "reponer", "seccion": s["id"]})
            return _frase(AJ.lista("frases_tarea_reponer"), self.rng, seccion=s["nombre"])
        if tipo == "pedido":
            cajas = [self.rng.choice(list(self.arts)) for _ in range(self.rng.randint(2, 3))]
            self.tareas.append({"tipo": "pedido", "cajas": cajas})
            return _frase(AJ.lista("frases_tarea_pedido"), self.rng)
        lotes = []
        for a in self.rng.sample(arts, min(len(arts), 4)):
            lotes.append({"id": a["id"], "dias": self.rng.choice((-1, 0, 2, 4, 7))})
        if not any(x["dias"] <= 0 for x in lotes):
            self.rng.choice(lotes)["dias"] = 0          # el que caduca, en cualquier puesto de la lista
        self.tareas.append({"tipo": "caduca", "seccion": s["id"], "lotes": lotes})
        return _frase(AJ.lista("frases_tarea_caduca"), self.rng, seccion=s["nombre"])

    def tarea(self, tipo, seccion=None):
        return next((t for t in self.tareas if t["tipo"] == tipo and (seccion is None or t.get("seccion") == seccion)), None)

    def _sec(self, ident):
        return next((s for s, _ in self.secciones if s["id"] == ident), {"nombre": ident})

    def reponer(self, seccion):
        t = self.tarea("reponer", seccion)
        if not t:
            return ""
        self.tareas.remove(t)
        self.tareas_hechas += 1
        self.p.son("reponer", cat="interfaz", vol=0.6)
        return _frase(AJ.lista("frases_reponer"), self.rng, seccion=self._sec(seccion)["nombre"])

    def colocar(self, k, seccion):
        """Coloca la caja k del pedido en una sección. Bien si es la suya."""
        t = self.tarea("pedido")
        if not t or not 0 <= k < len(t["cajas"]):
            return ""
        aid = t["cajas"].pop(k)
        s, a = self.arts[aid]
        self.p.son("reponer", cat="interfaz", vol=0.5)
        if s["id"] == seccion:
            frase = _frase(AJ.lista("frases_pedido_bien"), self.rng, cosa=a["nombre"], seccion=s["nombre"])
        else:
            self.tareas_mal += 1
            frase = _frase(AJ.lista("frases_pedido_mal"), self.rng, cosa=a["nombre"], seccion=self._sec(seccion)["nombre"]) + " " + tr("Va en {seccion}.").format(seccion=s["nombre"])
        if not t["cajas"]:
            self.tareas.remove(t)
            self.tareas_hechas += 1
            frase += " " + tr("Pedido colocado.")
        return frase

    def lote_txt(self, lote):
        a = self.arts[lote["id"]][1]
        d = lote["dias"]
        cuando = tr("caducado desde ayer") if d < 0 else tr("caduca hoy") if d == 0 else tr("caduca en {n} días").format(n=d)
        return f"{a['nombre']}: {cuando}"

    def retirar(self, seccion, k):
        """Retira un lote de un estante al mirar lo que caduca. Bien si caduca hoy o ya ha caducado."""
        t = self.tarea("caduca", seccion)
        if not t or not 0 <= k < len(t["lotes"]):
            return ""
        lote = t["lotes"].pop(k)
        a = self.arts[lote["id"]][1]
        if lote["dias"] <= 0:
            frase = _frase(AJ.lista("frases_caduca_bien"), self.rng, cosa=a["nombre"])
            self.tareas_hechas += 1
        else:
            self.tareas_mal += 1
            frase = _frase(AJ.lista("frases_caduca_mal"), self.rng, cosa=a["nombre"])
        if not any(x["dias"] <= 0 for x in t["lotes"]):
            self.tareas.remove(t)
            frase += " " + tr("Ya no queda nada caducado en este estante.")
        return frase

    def tareas_txt(self):
        if not self.tareas:
            return tr("No hay tareas pendientes.")
        partes = []
        for t in self.tareas:
            if t["tipo"] == "reponer":
                partes.append(tr("reponer {seccion}").format(seccion=self._sec(t["seccion"])["nombre"]))
            elif t["tipo"] == "pedido":
                partes.append(tr("colocar el pedido del almacén, {n} cajas").format(n=len(t["cajas"])))
            else:
                partes.append(tr("mirar lo que caduca en {seccion}").format(seccion=self._sec(t["seccion"])["nombre"]))
        return tr("Tareas pendientes: {lista}.").format(lista=_junta(partes))

    # ------------------------------------------------------------------ el final
    def nota(self):
        n = (AJ("nota_inicio") + AJ("nota_contento") * self.contentos - AJ("nota_enfado") * self.enfadados - AJ("nota_error") * self.errores
             + AJ("nota_tarea") * self.tareas_hechas - AJ("nota_error") / 2.0 * self.tareas_mal - AJ("nota_pendiente") * len(self.tareas)
             + AJ("nota_ladron") * self.ladrones_parados + self.extra_nota)
        if self.atendidos < self.n:                              # dejarlo a medias
            n -= AJ("nota_pendiente") * (self.n - self.atendidos)
        return max(0, min(100, int(round(n))))


# ============================================================================ la pantalla
class PantallaTurno(sistemas.Interior):
    """El mostrador, las secciones y el almacén, con las flechas izquierda y derecha, como la tienda por dentro."""
    pausa_mundo = True

    def __init__(self, p, turno, al_terminar):
        self.p, self.app, self.l, self.acciones = p, p.app, turno.l, {}
        self.turno = turno
        self.al_terminar = al_terminar
        sitio = turno.mo.get("sitio") or tr("el mostrador")
        self.habitaciones = ([(sitio, tr("Aquí atiendes a los clientes y está la caja."), "mostrador")]
                             + [(s["nombre"], s.get("desc", ""), ("seccion", s["id"])) for s, _ in turno.secciones]
                             + ([(tr("el almacén"), tr("Cajas apiladas y una carretilla. Aquí llegan los pedidos."), "almacen")] if "pedido" in turno.tareas_ok else []))
        self.i = 0
        self.visto = False
        self.salir_avisado = False
        self.pared = tr("Pared. No hay más tienda por ese lado.")

    def _tecla_pide(self):
        md = getattr(self.app, "mando", None)
        return md.boton_pantalla(pygame.K_TAB, "C") if md is not None else "C"

    def ayuda(self):
        nombre, _, que = self.habitaciones[self.i]
        aqui = (tr("atiendes al cliente: le pasas por caja lo que llevas, le dices el precio y le das el cambio") if que == "mostrador" else
                tr("ves lo que hay y coges lo que pide el cliente") if isinstance(que, tuple) else tr("colocas los pedidos que llegan"))
        return tr("Estás trabajando en {lugar}. Flechas izquierda y derecha para ir de una sección a otra, Intro para usar el sitio donde estás, {tecla} para oír qué pide el cliente, "
                  "qué llevas y las tareas pendientes, y Escape para terminar la jornada. Ahora estás en {sitio}: con Intro, {aqui}. En cada sección, Intro o flecha derecha coge un artículo y "
                  "flecha izquierda lo devuelve. Cada paso que das, el cliente espera: cuanto más pide y más lejos está, más aguanta, pero si se impacienta lo oirás tamborilear en el mostrador. "
                  "Su paciencia se cambia en Opciones, Vida, reputación y consecuencias.").format(lugar=self.l.nombre, tecla=self._tecla_pide(), sitio=nombre, aqui=aqui)

    def al_entrar(self):
        self.app.mez.entorno = "interior"
        nombre = self.habitaciones[self.i][0]
        if self.visto:
            self.app.decir(f"{nombre.capitalize()}. " + (self.turno.pide_txt() if self.turno.cliente else ""), True)
            return
        self.visto = True
        t = self.turno
        inicio = _frase(AJ.lista("frases_inicio"), t.rng, lugar=self.l.nombre)
        self.app.decir(tr("{inicio} Vas a atender a unos {n} clientes. Flechas izquierda y derecha para moverte, Intro para usar cada sitio, {tecla} para oír qué pide el cliente y qué llevas, F1 para la ayuda y Escape para terminar.").format(
            inicio=inicio, n=t.n, tecla=self._tecla_pide()), True)
        self._siguiente()

    def _siguiente(self, hablar=True):
        frase = self.turno.nuevo_cliente()
        if self.turno.cliente:
            self.app.son("campanilla_tienda", vol=0.7)
        if frase and hablar:
            self.app.decir(frase)
        return frase

    def tecla(self, ev):
        if ev.key in (pygame.K_c, pygame.K_TAB):
            self.app.son("cesta", vol=0.5)
            self.app.decir(self.turno.pide_txt() + " " + self.turno.tareas_txt(), True)
            return
        if ev.key == pygame.K_ESCAPE:                             # una vez avisa; la segunda seguida, terminas
            if self.salir_avisado:
                self._terminar()
            else:
                self.salir_avisado = True
                self.app.son("menu_borde")
                self.app.decir(tr("¿Terminar ya la jornada? Cierras la caja con lo hecho y los clientes que falten cuentan en contra. Pulsa Escape otra vez para terminar, o cualquier otra tecla para seguir."), True)
            return
        self.salir_avisado = False
        antes = self.i
        super().tecla(ev)
        if self.i != antes and self in self.app.pila:
            frase = self.turno.paso()
            if frase:
                self.app.decir(frase)

    def _usar(self):
        que = self.habitaciones[self.i][2]
        if que == "mostrador":
            self._mostrador()
        elif que == "almacen":
            self._almacen()
        elif isinstance(que, tuple):
            self._seccion(que[1])

    # ------------------------------------------------------------------ una sección
    def _seccion(self, ident):
        t, app = self.turno, self.app
        s, arts = next((s, a) for s, a in t.secciones if s["id"] == ident)

        def texto(a):
            def f():
                partes = [f"{a['nombre']}: {_euros(a['precio'])}"]
                if t.propio:
                    partes.append(tr("quedan {n}").format(n=max(0, t._stock(a["id"]) - t.llevas.get(a["id"], 0))))
                if t.llevas.get(a["id"]):
                    partes.append(tr("llevas {n}").format(n=t.llevas[a["id"]]))
                return ", ".join(partes)
            return f

        def mover(a):
            def f(delta=1):
                app.decir(t.coger(a["id"], delta), True)
            return f

        def ops():
            lista = []
            if t.tarea("reponer", ident):
                lista.append(Opcion(tr("Reponer este estante"), lambda: (app.decir(t.reponer(ident), True), m.refrescar(False)), callado=True,
                                    ayuda=tr("Una tarea entre clientes: llenas el estante que se había quedado vacío. Cuenta para cómo te ha ido la jornada.")))
            if t.tarea("caduca", ident):
                lista.append(Opcion(tr("Mirar lo que caduca"), lambda: self._caduca(ident), ayuda=tr("Repasas las fechas del estante y retiras lo que caduca hoy o ya ha caducado. Retirar lo que aún vale es un error.")))
            lista += [Opcion(texto(a), mover(a), ajuste=mover(a), callado=True, ayuda=(tr("Para el arreglo: ") + a["pista"] + ". " if a.get("pista") else "")
                             + tr("Intro o flecha derecha coge uno; flecha izquierda lo devuelve. Llévalo al mostrador.")) for a in arts]
            lista.append(Opcion(lambda: tr("Lo que pide el cliente: ") + (t.cosas_txt() if t.cliente else tr("no hay nadie esperando")),
                                lambda: app.decir(t.pide_txt(), True), ayuda=tr("Repite lo que pide el cliente y lo que llevas.")))
            return lista
        from .compra import MenuCesta
        m = MenuCesta(app, lambda: s["nombre"].capitalize(), ops, intro=tr("Intro coge un artículo; flecha izquierda lo devuelve"))
        app.abrir(m)

    def _caduca(self, ident):
        t, app = self.turno, self.app

        def ops():
            tarea = t.tarea("caduca", ident)
            if not tarea:
                return [Opcion(tr("Ya está revisado"), lambda: app.cerrar(m), ayuda=tr("En este estante no queda nada que caduque hoy. Intro vuelve."))]
            return [Opcion(t.lote_txt(lote), (lambda k=k: (app.decir(t.retirar(ident, k), True), m.refrescar(False) if t.tarea("caduca", ident) else app.cerrar(m))), callado=True,
                           ayuda=tr("Intro lo retira del estante. Retira solo lo que caduca hoy o ya ha caducado.")) for k, lote in enumerate(tarea["lotes"])]
        m = Menu(app, tr("Las fechas del estante"), ops, intro=tr("Intro retira el que elijas"))
        app.abrir(m)

    # ------------------------------------------------------------------ el almacén
    def _almacen(self):
        t, app = self.turno, self.app
        tarea = t.tarea("pedido")
        if not tarea:
            app.son("menu_borde")
            app.decir(tr("En el almacén no hay nada que colocar ahora."), True)
            return

        def caja(k):
            def f():
                sub = Menu(app, tr("¿Dónde va {cosa}?").format(cosa=t.arts[tarea["cajas"][k]][1]["nombre"].lower()),
                           [Opcion(s["nombre"], (lambda sid=s["id"]: (app.cerrar(sub), app.decir(t.colocar(k, sid), True), m.refrescar(False) if t.tarea("pedido") else app.cerrar(m))), callado=True,
                                   ayuda=tr("Intro coloca la caja en esta sección. Si no es la suya, cuenta como error."))
                            for s, _ in t.secciones])
                app.abrir(sub)
            return f

        def ops():
            tt = t.tarea("pedido")
            if not tt:
                return [Opcion(tr("Pedido colocado"), lambda: app.cerrar(m), ayuda=tr("Todas las cajas del pedido están en su sección. Intro vuelve."))]
            return [Opcion(tr("Caja de {cosa}").format(cosa=t.arts[aid][1]["nombre"].lower()), caja(k), ayuda=tr("Intro y eliges a qué sección va. Si te equivocas, cuenta como error."))
                    for k, aid in enumerate(tt["cajas"])]
        m = Menu(app, tr("El pedido del almacén"), ops, intro=tr("Cada caja, a su sección"))
        app.abrir(m)

    # ------------------------------------------------------------------ el mostrador
    def _mostrador(self):
        t, app = self.turno, self.app
        antes = self._siguiente(hablar=False) if not t.cliente and t.quedan() else ""

        def hacer(f, *a):
            def g():
                frase = f(*a)
                if frase:
                    app.decir(frase, True)
                if not t.cliente and t.quedan() and self.turno is t:
                    self._siguiente()
                if m in app.pila:
                    m.refrescar(False)
            return g

        def ops():
            c = t.cliente
            lista = []
            if c is None:
                if not t.quedan():
                    lista.append(Opcion(tr("Cerrar la caja y terminar la jornada"), lambda: self._terminar(), callado=True,
                                        ayuda=tr("Cuentas la caja y te vas a casa. Si falta dinero, sale de tu sueldo.")))
                return lista
            lista.append(Opcion(tr("Volver a escuchar lo que pide"), lambda: app.decir(t.pide_txt(), True), ayuda=tr("Repite lo que quiere el cliente y lo que llevas.")))
            if t.ladron_visible():
                lista += [Opcion(tr("Pararle antes de que salga"), hacer(t.ladron, "parar"), callado=True, ayuda=tr("Le cortas el paso y le haces vaciar los bolsillos. Puede salir bien o llevarte un empujón.")),
                          Opcion(tr("Llamar a la policía"), hacer(t.ladron, "policia"), callado=True, ayuda=tr("Más seguro para ti. Tarda un poco y puede que no lleguen a tiempo.")),
                          Opcion(tr("Dejarle ir"), hacer(t.ladron, "dejar"), callado=True, ayuda=tr("No te la juegas, pero se lleva lo que ha cogido y cuenta como un error."))]
            if c["fase"] == "pide":
                if c["clase"] == "charlatan" and not c["charla"]:
                    lista += [Opcion(tr("Escucharle un rato"), hacer(t.charla, "escuchar"), ayuda=tr("Pasan unos minutos, pero se irá contento y tendrá más paciencia.")),
                              Opcion(tr("Cortarle con amabilidad"), hacer(t.charla, "cortar"), ayuda=tr("No pierdes tiempo. A veces se va contento igual.")),
                              Opcion(tr("Cortarle en seco"), hacer(t.charla, "seco"), ayuda=tr("No se irá contento."))]
                if c["clase"] == "maleducado" and not c["trato"]:
                    lista += [Opcion(tr("Contestarle con calma"), hacer(t.trato, "calma"), ayuda=tr("Lo profesional: cuenta a tu favor y puede irse servido.")),
                              Opcion(tr("Contestarle igual de mal"), hacer(t.trato, "igual"), ayuda=tr("Te desahogas, pero cuenta como un error y no se irá contento.")),
                              Opcion(tr("Pedirle que se vaya"), hacer(t.trato, "echar"), callado=True, ayuda=tr("Se va sin comprar.")),]
                if c["clase"] == "mayor" and not c["ayudado"]:
                    lista.append(Opcion(tr("Acompañarle a buscarlo"), hacer(t.ayudar_mayor), ayuda=tr("Vais juntos, despacio. Lleva un rato, pero lo encuentras todo y sube tu prestigio.")))
                lista.append(Opcion(lambda: tr("Pasar por caja lo que llevas: {cosas}").format(cosas=t.llevas_txt()) if t.llevas else tr("Pasar por caja: no llevas nada"),
                                    hacer(t.servir), callado=True, ayuda=tr("Si es lo que pide, pasas a decirle el precio. Si no, lo devuelves y vuelves a buscar.")))
                lista.append(Opcion(tr("Decirle que no os queda"), hacer(t.no_hay), callado=True,
                                    ayuda=tr("Si de verdad se ha acabado, se va sin comprar. Si sí que queda, es un error: búscalo en su sección.")))
            elif c["fase"] == "descuento":
                lista += [Opcion(tr("Hacerle un {n} por ciento de descuento").format(n=AJ.entero("descuento_pct")), hacer(t.descuento, True),
                                 ayuda=tr("Se irá contento. Si trabajas para otro, nadie te lo ha autorizado: lo que rebajes faltará en la caja.") if not t.propio else tr("Se irá contento, y ganas algo menos.")),
                          Opcion(tr("Decirle que no, con educación"), hacer(t.descuento, False), ayuda=tr("La caja cuadra, pero puede que no se vaya contento."))]
            elif c["fase"] == "precio":
                lista += [Opcion(tr("Decirle: son {euros}").format(euros=_euros(x)), hacer(t.decir_precio, x), callado=True,
                                 ayuda=tr("Suma lo que vale cada cosa. Si cobras de menos, faltará en la caja; si cobras de más, puede que se dé cuenta."))
                          for x in t.opciones_precio()]
            elif c["fase"] == "cambio":
                lista += [Opcion(tr("Devolverle {euros}").format(euros=_euros(x)), hacer(t.dar_cambio, x), callado=True,
                                 ayuda=tr("El cambio es lo que te ha dado menos lo que le has cobrado.")) for x in t.opciones_cambio()]
            return lista
        m = Menu(app, lambda: (t.pide_txt() if t.cliente else (tr("No queda nadie por atender") if not t.quedan() else tr("Mostrador vacío"))), ops)
        m.antes = antes.rstrip(".") if antes else None          # lo que dice el cliente al entrar, delante del título
        app.abrir(m)

    def _terminar(self):
        app = self.app
        while self in app.pila and app.pila[-1] is not self:
            app.cerrar(app.pila[-1])
        if self in app.pila:
            app.cerrar(self)
        self.turno.terminado = True
        app.decir(self.al_terminar(self.turno), True)


# ============================================================================ empezar y acabar
def puede_trabajar(p):
    """Por qué hoy no puedes hacer una jornada, o cadena vacía."""
    j = p.j
    if j.jornada_dia == p.dia:
        return tr("Hoy ya has trabajado una jornada. Vuelve mañana.")
    if j.estrellas:
        return tr("Con la policía buscándote no te contratan.")
    return ""


def jornada_jugada(p, l, mo=None):
    """Empieza una jornada de dependiente jugándola, en una tienda que no es tuya."""
    mo = mo or mostrador_de(p, l, empleo=True)
    motivo = puede_trabajar(p) if mo else tr("Aquí no buscan dependientes.")
    if motivo:
        p.app.son("error")
        p.decir(motivo, True)
        return None
    t = Turno(p, l, mo)
    if not t.secciones:
        p.app.son("error")
        p.decir(tr("Aquí hoy no hay nada que vender."), True)
        return None
    p.j.jornada_dia = p.dia
    pant = PantallaTurno(p, t, lambda turno: terminar(p, turno))
    p.app.abrir(pant)
    return pant


def jornada_rapida(p, l, mo=None):
    """La jornada de siempre: pasan las ocho horas de una vez y cobras."""
    mo = mo or mostrador_de(p, l, empleo=True)
    if not mo:
        return
    p.jornada(mo.get("jornada") or "dependiente", tr("Jornada de {nombre}").format(nombre=mo.get("nombre", tr("dependiente"))), int(_n(mo, "sueldo", 85)), 0)


def terminar(p, t):
    """Cierra la caja: cobras, cuenta para tu vida laboral y se dice cómo ha ido."""
    j = p.j
    nota = t.nota()
    partes = []
    if t.falta and not t.propio:
        partes.append(_frase(AJ.lista("frases_caja_falta"), t.rng, euros=t.falta))
    elif t.sobra:
        partes.append(_frase(AJ.lista("frases_caja_sobra"), t.rng, euros=t.sobra))
    elif not t.falta:
        partes.append(_frase(AJ.lista("frases_caja_cuadra"), t.rng))
    horas = AJ("horas") * (0.5 + 0.5 * min(1.0, t.atendidos / max(1, t.n)))
    p.pasar_horas(horas)
    j.stats["jornadas_jugadas"] = j.stats.get("jornadas_jugadas", 0) + 1
    j.stats["clientes_atendidos"] = j.stats.get("clientes_atendidos", 0) + t.servidos
    j.stats["ladrones_parados"] = j.stats.get("ladrones_parados", 0) + t.ladrones_parados
    p.son("jornada", cat="interfaz")
    if t.propio is not None:
        from . import locales
        euros = locales.cobrar_en_persona(p, t, nota)
        partes.append(_frase(AJ.lista("frases_fin_propio"), t.rng, clientes=t.servidos, contentos=t.contentos, euros=euros, hora=p.hora_txt()))
        return " ".join(partes)
    mo = t.mo
    parte = min(1.0, t.atendidos / max(1, t.n))
    sueldo = int(_n(mo, "sueldo", 85) * p.mult_trabajo("jornada") * parte)
    extra = AJ.entero("extra_contento") * t.contentos + (AJ.entero("extra_caja") if not t.falta and not t.sobra and t.servidos else 0)
    paga = max(0, sueldo + extra + t.propinas - t.falta)
    p.dar_dinero(paga)
    p.servicio_hecho("jornada", "trabajador")
    if nota >= AJ("nota_buena"):
        for _ in range(AJ.entero("servicio_extra")):
            j.stats["serv_jornada"] = p.servicios_de("jornada") + 1
    p.cambiar_ciudadania(1.0)
    p.cambiar_animo(3 if nota >= AJ("nota_buena") else -3 if nota < AJ("nota_mala") else 0)
    partes.append(_frase(AJ.lista("frases_fin"), t.rng, clientes=t.servidos, contentos=t.contentos, euros=paga, hora=p.hora_txt()))
    partes.append(tr("Sueldo {sueldo}, extra {extra}, propinas {propinas}{descuento}.").format(
        sueldo=_euros(sueldo), extra=_euros(extra), propinas=_euros(t.propinas), descuento=(tr(", menos {euros} que faltaban en la caja").format(euros=_euros(t.falta)) if t.falta else "")))
    partes.append(tr("Tu nota de hoy: {nota} de 100.").format(nota=nota))
    if nota >= AJ("nota_buena"):
        partes.append(_frase(AJ.lista("frases_nota_buena"), t.rng))
    elif nota < AJ("nota_mala"):
        partes.append(_frase(AJ.lista("frases_nota_mala"), t.rng))
    ct = j.contrato
    antes = len(ct.get("calidad") or []) if ct else 0
    p.hon_turno("jornada:" + str(mo.get("jornada") or "dependiente"))   # si es de tu contrato fijo, cuenta como turno, y su calidad es tu nota
    if ct and len(ct.get("calidad") or []) > antes:
        ct["calidad"][-1] = max(0.0, min(100.0, (ct["calidad"][-1] + 2 * nota) / 3.0))
    return " ".join(partes)
