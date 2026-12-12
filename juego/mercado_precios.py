"""El mercado de casas, negocios, armas y vehículos (issue 171): precios que se mueven con el mundo, y consultarlos desde el
móvil o el portátil sin ir a cada sitio.

- Cada cosa en venta (una casa, un negocio, un arma en una armería, un vehículo en un concesionario o una náutica) tiene su
  precio de hoy: el de los datos, por lo que vale su distrito, por cómo van la demanda y la oferta de su categoría allí, por
  lo que pasa en la ciudad (fiestas, lluvia o temporal, combustible caro, mano dura de la policía, turistas, rebajas,
  escasez, el barrio de moda y el que decae) y por un vaivén que se suaviza: cada día cambia como mucho un tanto, entre un
  mínimo y un máximo. Las cuentas están en cotizacion.py, iguales en el juego y en el servidor.
- En el móvil y el portátil, «Mercado»: buscar por categoría, distrito y precio; la ficha de cada cosa con su precio, lo
  que da al día un negocio (clientes por gasto medio, menos género, sueldos, impuestos) o una casa alquilada (renta menos
  arreglos, impagos y contribución), la reventa de un arma o un vehículo, la tendencia del día y de la semana, cuándo se
  actualizó, hasta cuándo vale y por qué está así; comparar dos o tres; seguir un precio y que avise el móvil al cruzar el
  umbral; y marcar el sitio en el GPS. Se compra allí, como siempre.
- En la tienda se cobra lo mismo que dice el mercado. Si el precio ha cambiado desde que lo miraste, se dice el nuevo antes
  de cobrar y se vuelve a pulsar.
- En un servidor manda el servidor (servidor/mercado.py): manda las cotizaciones y el juego no calcula ni escribe ningún
  precio. Con el mercado apagado en el servidor, o con un servidor anterior, todo es como antes.

Opción «El mercado de casas, negocios, armas y vehículos» (Vida, reputación y consecuencias): no, consulta (de serie: la
aplicación, con los precios de siempre) o vivo (los precios se mueven). Subsistema p.sis.mercado_precios; el estado en
j.mercado_precios (estado_evolucion.py). Los números y las frases en evolucion.json (mercado_precios), los sucesos en
eventos_mercado y lo que vale cada distrito en distritos_mercado, con su formulario en el editor.
"""
import time

from . import afluencia, alquiler, clientela, cotizacion, contenido, epocas, fiestas, honrado, menus_mercado, venta_lugares
from . import mundo as M
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .formato import euros

AJ = Ajustes("mercado_precios", dict({k: s for k, (s, _, _) in cotizacion.NUMEROS.items()}, **{
    "genero_pct": 30, "margen_pct": 15, "usado_arma_min": 55, "usado_arma_max": 80, "usado_vehiculo_min": 45, "usado_vehiculo_max": 75,
    "ventana_minutos": 60, "vende_presion": 1.0, "comparar_max": 3, "espera_red": 6,
}), {
    "frases_baja": [tr("Mercado: {nombre} ha bajado a {euros}, por debajo de los {umbral} que vigilabas.")],
    "frases_sube": [tr("Mercado: {nombre} ha subido a {euros}, por encima de los {umbral} que vigilabas.")],
    "frases_cambiado": [tr("El precio ha cambiado desde que lo miraste: ahora es {euros}. Vuelve a pulsar para comprar.")],
    "frases_caducado": [tr("El precio que tenías ha caducado: se lo pido al servidor. Vuelve a pulsar en un momento.")],
}, cero=("vuelta_pct", "demanda_max_pct", "oferta_max_pct", "vol_casa", "vol_negocio", "vol_arma", "vol_vehiculo", "vende_presion", "margen_pct",
         "genero_pct"), negativos=("moda_pct", "decae_pct"))

MODOS = ("no", "consulta", "vivo")
NOMBRE_CAT = {"casa": tr("casas"), "negocio": tr("negocios"), "arma": tr("armas"), "vehiculo": tr("vehículos")}


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def parametros(datos):
    """Los números de los datos (con lo de serie para lo que falte), los sucesos y los distritos, comprobados."""
    nums = {k: AJ(k) for k in cotizacion.NUMEROS}
    return cotizacion.parametros(nums, (datos or {}).get("eventos_mercado"), (datos or {}).get("distritos_mercado"))


def _vende_en_armeria(a):
    otros = a.get("tambien_en") if isinstance(a.get("tambien_en"), list) else []
    return (a.get("donde") or "armeria") == "armeria" or "armeria" in otros


def _distrito(m, l):
    try:
        b = m.barrio(l.x, l.y)
        return str(b.get("id") or m.id), str(b.get("nombre") or m.nombre)
    except (AttributeError, KeyError, IndexError, TypeError):
        return str(m.id), str(getattr(m, "nombre", m.id))


def catalogo(mapas, armas, vehiculos, en_red=False, fuera=None):
    """Todo lo que está en venta: [{"id", "cat", "dist", "base", "nombre", "lugar", "sitio", "distrito", "mapa", "cosa"}].
    en_red deja fuera lo que no existe en un servidor (los negocios que solo se llevan sin conexión). La misma lista, en el
    mismo orden, con los mismos datos, en el juego y en el mundo que se manda al servidor."""
    fuera = fuera or {}
    out = []
    for mid in sorted(mapas):
        m = mapas[mid]
        if getattr(m, "tipo", "") in ("recinto",) or mid in fuera.get("mapas", ()):
            continue
        epoca = epocas._anio(getattr(m, "epoca", None))           # cada tienda vende lo de su época, como en el juego
        for l in sorted(m.lugares.values(), key=lambda x: x.id):
            if l.id in fuera.get("lugares", ()) or l.get("requiere"):
                continue
            dist, dnom = _distrito(m, l)
            base_l = {"lugar": l.id, "sitio": l.nombre, "dist": dist, "distrito": dnom, "mapa": mid}
            if l.tipo in ("casa", "negocio") and venta_lugares.se_vende(l) and not (en_red and l.get("solo_sin_conexion")):
                out.append(dict(base_l, id="%s:%s" % (l.tipo, l.id), cat=l.tipo, base=venta_lugares.precio_valido(l), nombre=l.nombre, cosa=l.id))
            elif l.tipo == "armeria":
                desc = float(l.get("descuento", 1.0) or 1.0)
                for a in armas:
                    if (int(a.get("precio", 0) or 0) > 0 and _vende_en_armeria(a) and not a.get("opcion") and a["id"] not in fuera.get("armas", ())
                            and epocas.vale_en(a, epoca, "arma")):
                        out.append(dict(base_l, id="arma:%s@%s" % (a["id"], l.id), cat="arma", base=max(1, int(a["precio"] * desc)), nombre=a["nombre"], cosa=a["id"]))
            elif l.tipo in ("concesionario", "nautica"):
                marcas = l.get("modelos")
                for v in vehiculos:
                    if not int(v.get("precio", 0) or 0) or bool(v.get("barco")) != (l.tipo == "nautica") or v["id"] in fuera.get("vehiculos", ()):
                        continue
                    if not epocas.vale_en(v, epoca, "vehiculo"):
                        continue
                    if l.tipo == "concesionario" and marcas and v["id"] not in marcas:
                        continue
                    out.append(dict(base_l, id="vehiculo:%s@%s" % (v["id"], l.id), cat="vehiculo", base=int(v["precio"]), nombre=v["nombre"], cosa=v["id"]))
    return out


def para_servidor(datos, mapas):
    """Lo que necesita un servidor para llevar el mercado (mundo_servidor): los números, los sucesos, los distritos y el
    catálogo, sin nombres. No entra en la huella; un servidor anterior no lo mira."""
    fuera = {k: M.solo_sin_conexion(datos, k) for k in M.CLAVES_SIN_CONEXION}
    cat = catalogo(mapas, datos.get("armas") or [], datos.get("vehiculos") or [], en_red=True, fuera=fuera)
    prm = parametros(datos)
    eventos = [{"id": e["id"], "senal": e["senal"], "distritos": e["distritos"], **e["pct"]} for e in prm["eventos"]]
    return {"numeros": {k: prm[k] for k in cotizacion.NUMEROS}, "eventos": eventos, "distritos": [{"id": k, "pct": v} for k, v in sorted(prm["distritos"].items())],
            "catalogo": [[a["id"], a["cat"], a["dist"], a["base"]] for a in cat]}


def _fila(a):
    return [a["id"], a["cat"], a["dist"], a["base"]]


@registrar
class MercadoPrecios(Subsistema):
    nombre = "mercado_precios"

    def __init__(self, p):
        super().__init__(p)
        self._cat = None
        self._cat_de = None
        self._prm = None
        self._prm_de = None
        self._hora = None              # (día, hora) de la última cuenta sin conexión
        self._vistos = {}              # {activo: precio que se te ha dicho}: si cambia antes de cobrar, se avisa
        self._pagado = {}              # {lugar: lo que pagaste}: para devolverlo si el servidor dice que no
        self._red = None               # lo último que ha mandado el servidor
        self._red_de = None            # de qué conexión: al cambiar de servidor no vale lo del anterior
        self._pedido = 0.0
        self.filtro = {"cat": "", "dist": "", "min": 0, "max": 0}      # lo que buscas en la aplicación, mientras dura la partida

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("evento", self._al_evento)
        eventos.escuchar("tiempo", self._al_tiempo)

    # ------------------------------------------------------------------ qué hay
    def modo(self):
        m = _cfg(self.p, "mercado_precios", "consulta")
        return m if m in MODOS else "consulta"

    def en_red(self):
        return bool(getattr(self.p, "en_servidor", False))

    def red(self):
        """Lo último que ha dicho del mercado el servidor en el que juegas ahora, o None si todavía no ha dicho nada."""
        return self._red if self._red is not None and self._red_de == id(getattr(self.p, "red", None)) else None

    def red_activo(self):
        """¿Lleva el mercado el servidor en el que juegas?"""
        return self.en_red() and bool((self.red() or {}).get("si"))

    def vivo(self):
        """¿Se mueven los precios? Sin conexión, con la opción en vivo; en un servidor, si lo lleva el servidor."""
        return self.red_activo() if self.en_red() else self.modo() == "vivo"

    def visible(self):
        return self.modo() != "no"

    def prm(self):
        clave = (id(self.p.datos), tuple(sorted(AJ.n.items())))
        if self._prm_de != clave:
            self._prm, self._prm_de = parametros(self.p.datos), clave
        return self._prm

    def catalogo(self):
        """La lista de lo que está en venta, con un índice por id. En un servidor, lo que existe allí."""
        clave = (id(self.p.datos), self.en_red())
        if self._cat_de != clave:
            lista = catalogo(self.p.mapas, self.p.datos.get("armas") or [], self.p.datos.get("vehiculos") or [], en_red=self.en_red())
            self._cat, self._cat_de = (lista, {a["id"]: a for a in lista}), clave
        return self._cat

    def activo(self, aid):
        return self.catalogo()[1].get(aid)

    def claves(self):
        return sorted({cotizacion.clave(a["cat"], a["dist"]) for a in self.catalogo()[0]})

    # ------------------------------------------------------------------ las señales del mundo, sin conexión
    def senales(self):
        p = self.p
        s = {}
        dz = (getattr(p, "dia_azar", None) or {}).get("id") if p.azar_activo() else "normal"
        s["rebajas"], s["escasez"], s["turistas"] = dz == "rebajas", dz == "escasez", dz == "turistas"
        s["combustible"] = dz in ("escasez", "huelga")
        s["fiesta"] = dz == "fiesta" or (p.fi_activo() and any(p.fi_es_dia(f, p.dia) for f in fiestas.FIESTAS))
        if (p.cl_estacion() or {}).get("id") == "verano":
            s["turistas"] = True
        t = p.cl_tiempo()
        s["lluvia"] = t is not None and t.get("id") in ("lluvia", "temporal", "gota_fria")
        s["tormenta"] = t is not None and bool(t.get("temporal"))
        s["redada"] = int(p.po_efectos().get("patrullas", 0) or 0) > 0
        if p.sis.ciudad_mas.si("ciudad_gente"):
            cm = self.j.ciudad_mas
            s["moda"], s["decae"] = cm.moda or "", cm.decae or ""
        return s

    def _presion(self):
        """Lo que has vendido de armas estos días (mercado_vivo.py) sube la oferta de armas en todas partes."""
        n = float(self.j.mercado_vivo.ventas.get("armas", 0.0) or 0.0) if self.p.sis.mercado.activo() else 0.0
        if n <= 0:
            return {}
        empuje = n * AJ("vende_presion") / 100.0
        return {k: empuje for k in self.claves() if k.startswith("arma|")}

    def estado(self):
        st = self.j.mercado_precios
        st.estado = cotizacion.comprobar(st.estado)
        return st.estado

    def poner_al_dia(self, forzar=False):
        """Sin conexión, con los precios vivos: el mercado de hoy, mirado como mucho una vez por hora del juego."""
        p = self.p
        if self.en_red() or self.modo() != "vivo":
            return False
        ahora = (int(p.dia), int(p.reloj // 60))
        if ahora == self._hora and not forzar:
            return False
        self._hora = ahora
        est = self.estado()
        cambio = cotizacion.avanzar(est, int(p.dia), int(getattr(self.j, "semilla", 0) or 1), self.prm(), self.senales(), self.claves(), self._presion())
        if cambio:
            self.vigilar()
        return cambio

    def _al_dia(self, dia=None, **_):
        self.poner_al_dia(forzar=True)

    def _al_evento(self, cual=None, **_):
        if cual in ("hora", "llueve", "escampa"):
            self.poner_al_dia(forzar=cual != "hora")

    def _al_tiempo(self, **_):
        if self.en_red() and self.red() is None and self.visible() and self._red_de != ("pedido", id(getattr(self.p, "red", None))):
            self._red_de = ("pedido", id(getattr(self.p, "red", None)))
            self.pedir()                                         # al entrar en un servidor, se pregunta una vez si lleva el mercado

    # ------------------------------------------------------------------ el servidor
    def pedir(self):
        p = self.p
        if not self.en_red() or getattr(p, "red", None) is None:
            return
        self._pedido = time.monotonic()
        p.red.enviar({"t": "mk"})

    def del_servidor(self, m):
        """Las cotizaciones que manda el servidor: se guardan tal cual, sin tocarlas."""
        hasta = max(0.0, min(86400.0, float(m.get("hasta", 0) or 0)))
        cot = m.get("cot") if isinstance(m.get("cot"), dict) else {}
        self._red_de = id(getattr(self.p, "red", None))
        self._red = {"si": bool(m.get("si")), "n": int(m.get("n", 0) or 0), "dia": m.get("dia"), "t": time.monotonic(), "hasta": time.monotonic() + hasta,
                     "cot": {str(k): int(v) for k, v in cot.items() if isinstance(v, (int, float)) and v > 0},
                     "idx": m.get("idx") if isinstance(m.get("idx"), dict) else {}, "ev": [str(x) for x in (m.get("ev") or []) if isinstance(x, str)]}
        if self._red["si"]:
            self.vigilar()
        pila = getattr(self.p.app, "pila", [])
        if pila and getattr(pila[-1], "es_mercado", False):
            pila[-1].refrescar(False)

    def caducado(self):
        return self.red_activo() and time.monotonic() > self._red["hasta"]

    # ------------------------------------------------------------------ los precios
    def _lista(self, a):
        """Lo que cobra hoy la tienda con el mercado quieto, como siempre."""
        if a["cat"] == "arma":
            l = self.p.lug(a["lugar"])
            arma = next((x for x in self.p.datos.get("armas") or [] if x.get("id") == a["cosa"]), None)
            if l is not None and arma is not None:
                return int(arma["precio"] * float(l.get("descuento", 1.0) or 1.0) * self.p.mercado("armas", l.id))
        return int(a["base"])

    def precio(self, aid):
        """El precio de hoy de un activo, o None si no lo hay (en un servidor que no lo cotiza)."""
        a = self.activo(aid)
        if a is None:
            return None
        if self.en_red():
            return self._red["cot"].get(aid) if self.red_activo() else int(a["base"])
        if self.modo() == "vivo":
            self.poner_al_dia()
            return cotizacion.precio(self.prm(), self.estado(), _fila(a))
        return self._lista(a)

    def precio_compra(self, cat, l, cosa, antes):
        """Lo que se cobra en la tienda: el precio del mercado si se mueve, o el de siempre (antes)."""
        aid = "%s:%s" % (cat, l.id) if cat in ("casa", "negocio") else "%s:%s@%s" % (cat, cosa, l.id)
        if not self.vivo() or self.activo(aid) is None:
            return int(antes), None
        n = self.precio(aid)
        return (int(antes), None) if n is None else (int(n), aid)

    def precio_lugar(self, l):
        """El precio de una casa o un negocio (la compra, la hipoteca y lo que espera el servidor)."""
        return self.precio_compra(l.tipo, l, l.id, int(l.get("precio", 0) or 0))[0]

    def precio_dicho(self, cat, l, cosa, antes):
        """El precio que se dice en la tienda, apuntado para avisar si cambia antes de cobrar."""
        n, aid = self.precio_compra(cat, l, cosa, antes)
        return self.visto(aid, n)

    def visto(self, aid, n):
        if aid:
            self._vistos[aid] = int(n)
        return n

    def confirmar(self, aid, n):
        """Antes de cobrar: el precio que se te dijo sigue valiendo. Si ha cambiado, o en un servidor ha caducado, se dice y
        no se cobra: se vuelve a pulsar con el precio nuevo. True si se puede cobrar."""
        if not aid:
            return True
        app = self.p.app
        if self.caducado():
            self.pedir()
            app.son("error")
            app.decir(AJ.frase("frases_caducado"), True)
            return False
        antes = self._vistos.get(aid)
        self._vistos[aid] = int(n)
        if antes is not None and int(antes) != int(n):
            app.son("notificacion")
            app.decir(AJ.frase("frases_cambiado", euros=euros(n)), True)
            return False
        return True

    def pagado(self, l, n=None):
        """Apunta lo que has pagado por una casa o un negocio (con n), o lo devuelve: lo de serie es su precio de siempre."""
        if n is not None:
            self._pagado[l.id] = int(n)
        return int(self._pagado.get(l.id, int(l.get("precio", 0) or 0)))

    def cot_red(self):
        """Lo que va con la compra de una casa o un negocio a un servidor que lleva el mercado: la versión del precio."""
        return {"cot": self._red["n"]} if self.red_activo() else {}

    # ------------------------------------------------------------------ lo que se cuenta
    def indice(self, a):
        """[índice, tendencia del día, tendencia de la semana, demanda, oferta] de su categoría en su distrito."""
        k = cotizacion.clave(a["cat"], a["dist"])
        if self.en_red():
            v = self.red().get("idx", {}).get(k) if self.red_activo() else None
            return [float(x) for x in v[:5]] if isinstance(v, list) and len(v) >= 5 else [1.0, 0.0, 0.0, 0.0, 0.0]
        if self.modo() != "vivo":
            return [1.0, 0.0, 0.0, 0.0, 0.0]
        self.poner_al_dia()
        return cotizacion.publico(self.estado(), [k]).get(k) or [1.0, 0.0, 0.0, 0.0, 0.0]

    def eventos(self):
        """Los sucesos que mueven hoy el mercado: [{id, nombre, pct...}]."""
        ids = (self.red() or {}).get("ev", []) if self.en_red() else (self.estado().get("ev") or [] if self.modo() == "vivo" else [])
        nombres = {e.get("id"): e for e in self.p.datos.get("eventos_mercado") or [] if isinstance(e, dict)}
        return [dict(nombres.get(i) or {"id": i, "nombre": i}) for i in ids]

    def actualizado_txt(self):
        """Cuándo se actualizó y hasta cuándo vale."""
        if self.en_red():
            if not self.red_activo():
                return tr("Precios de siempre: este servidor no lleva el mercado.")
            hace = int((time.monotonic() - self._red["t"]) // 60)
            queda = int(max(0, self._red["hasta"] - time.monotonic()) // 60)
            return tr("Lo dice el servidor. Actualizado hace {a} minutos; vale {b} minutos más.").format(a=hace, b=queda) if queda > 0 else \
                tr("Lo dice el servidor, pero ha caducado: al comprar se pide el de ahora.")
        if self.modo() != "vivo":
            return tr("Precios de hoy en cada tienda. Con el mercado vivo, en Opciones, se moverían cada día.")
        self.poner_al_dia()
        h = int(self.p.reloj // 60) % 24
        return tr("Actualizado hoy a las {a}:00; vale hasta las {b}:00.").format(a=h, b=(h + 1) % 24)

    # ------------------------------------------------------------------ seguir precios
    def vigilar(self):
        """Lo que sigues: si un precio cruza tu umbral, avisa el móvil."""
        vig = self.j.mercado_precios.vigila
        for aid, v in list(vig.items()):
            a = self.activo(aid)
            n = self.precio(aid) if a is not None else None
            if n is None or not isinstance(v, dict):
                continue
            u, antes = int(v.get("u", 0) or 0), int(v.get("ul", n) or n)
            cruza = (v.get("d") == "baja" and antes > u >= n) or (v.get("d") == "sube" and antes < u <= n)
            v["ul"] = int(n)
            if cruza:
                self.p.son("movil", cat="interfaz")
                self.p.decir(AJ.frase("frases_baja" if v.get("d") == "baja" else "frases_sube", nombre=self.nombre_de(a), euros=euros(n), umbral=u))

    def seguir(self, aid, umbral, direccion):
        n = self.precio(aid)
        self.j.mercado_precios.vigila[aid] = {"u": int(umbral), "d": "sube" if direccion == "sube" else "baja", "ul": int(n or 0)}

    def dejar_de_seguir(self, aid):
        self.j.mercado_precios.vigila.pop(aid, None)

    def nombre_de(self, a):
        if a["cat"] in ("casa", "negocio"):
            return tr("{nombre}, en {distrito}").format(nombre=a["nombre"], distrito=a["distrito"])
        return tr("{nombre} en {sitio}").format(nombre=a["nombre"], sitio=a["sitio"])

    # ------------------------------------------------------------------ lo que da
    def estimacion(self, a, n):
        """Lo que da al día, con su horquilla: {"neto", "min", "max", "lineas": [...], "confianza"}. Para un arma o un vehículo,
        la reventa. Se cuenta con lo que el propio juego paga y cobra, no con números aparte."""
        if a["cat"] == "negocio":
            return self._estimar_negocio(a)
        if a["cat"] == "casa":
            return self._estimar_casa(a)
        lo, hi = AJ("usado_%s_min" % a["cat"]), AJ("usado_%s_max" % a["cat"])
        return {"reventa": (int(n * min(lo, hi) / 100.0), int(n * max(lo, hi) / 100.0))}

    def _demanda_negocio(self, l):
        p = self.p
        partes = []
        f = 1.0
        if l is not None and not self.en_red():
            fc = p.sis.ciudad_mas.factor(l)
            if fc > 1.001:
                partes.append(tr("Hay crucero o feria, o es el barrio de moda: más clientes."))
            elif fc < 0.999:
                partes.append(tr("Es el barrio que decae: menos clientes."))
            fv = p.sis.mundo_vida.factor_negocios()
            if fv < 1.0:
                partes.append(tr("Hoy hay una catástrofe: los negocios cierran."))
            f *= fc * fv
        fa = contenido.agregado(p, "negocios")
        if abs(fa - 1.0) > 0.001:
            partes.append(tr("El servidor dice que la demanda de los negocios está al {n} por ciento.").format(n=int(round(fa * 100))))
        return f * fa, partes

    def _estimar_negocio(self, a):
        l = self.p.lug(a["lugar"])
        base = int(l.get("ingresos", 0) or 0) if l is not None else 0
        f, partes = self._demanda_negocio(l)
        bruto = base * f
        g = min(90.0, AJ("genero_pct")) / 100.0
        ventas = bruto / max(0.1, 1 - g)
        genero = ventas - bruto
        clientes = (None if self.en_red() else afluencia.clientes_estimados(self.p, l, f)) or max(1, int(round(clientela.AJ("clientes_dia") * clientela.AJ("compra_pct") / 100.0 * max(0.1, f))))
        sueldo = int(base * honrado.AJ("encargado_sueldo") / 100.0)
        imp = 0
        if not self.en_red() and self.p.hon_impuestos():
            imp = int(round(bruto * honrado.AJ("impuesto_negocio") / 100.0 * self.p.po_factor("impuestos")))
        neto = max(0, int(round(bruto - sueldo - imp)))
        m = AJ("margen_pct") / 100.0
        lineas = [tr("{c} clientes al día con un gasto medio de {g}: ventas de {v}.").format(c=clientes, g=euros(int(round(ventas / clientes))), v=euros(int(round(ventas)))),
                  tr("Género que se vende: {e}.").format(e=euros(int(round(genero)))),
                  tr("Sueldo de un encargado: {e}.").format(e=euros(sueldo)),
                  tr("Impuestos: {e}.").format(e=euros(imp)) if imp else tr("Impuestos: ninguno ahora."),
                  tr("Alquiler del local y suministros: nada aparte, el local es tuyo al comprarlo.")]
        return {"neto": neto, "min": int(neto * (1 - m)), "max": int(neto * (1 + m)), "bruto": int(round(ventas)), "costes": int(round(genero)) + sueldo + imp,
                "lineas": lineas, "porque": partes, "confianza": tr("media") if partes else tr("alta")}

    def _estimar_casa(self, a):
        p = self.p
        l = p.lug(a["lugar"])
        if self.en_red() or l is None:
            return {"neto": 0, "min": 0, "max": 0, "lineas": [tr("En un servidor en línea no se alquilan casas: el dinero lo arbitra el servidor.")], "porque": [],
                    "confianza": tr("alta")}
        renta = p.renta_vacia(l)
        vacio = int(round(renta * alquiler.AJ("retraso_prob") / 100.0))
        arreglos = int(round(renta * alquiler.AJ.entero("desperfecto_dias") * alquiler.AJ("desperfecto_prob") / 100.0))
        imp = 0
        if p.hon_impuestos():
            imp = int(round(int(l.get("precio", 0) or 0) * honrado.AJ("impuesto_casa") / 10000.0 * p.po_factor("impuestos") / max(1, honrado.AJ.entero("cobro_dias"))))
        neto = max(0, renta - vacio - arreglos - imp)
        v = alquiler.AJ("variacion") / 100.0
        lineas = [tr("Renta de un inquilino: unos {e} al día.").format(e=euros(renta)),
                  tr("Días sin cobrar, de media: {e}.").format(e=euros(vacio)), tr("Arreglos, de media: {e}.").format(e=euros(arreglos)),
                  tr("Contribución: {e}.").format(e=euros(imp)) if imp else tr("Contribución: ninguna ahora.")]
        return {"neto": neto, "min": int(neto * (1 - v)), "max": int(neto * (1 + v)), "bruto": renta, "costes": vacio + arreglos + imp, "lineas": lineas, "porque": [],
                "confianza": tr("alta")}

    def porque(self, a):
        """Lo que mueve hoy su precio, en frases cortas."""
        out = []
        pct = self.prm()["distritos"].get(a["dist"], 100.0)
        if abs(pct - 100) >= 1:
            out.append(tr("En {d} los precios están un {n} por ciento por encima de lo normal.").format(d=a["distrito"], n=int(round(pct - 100))) if pct > 100 else
                       tr("En {d} los precios están un {n} por ciento por debajo de lo normal.").format(d=a["distrito"], n=int(round(100 - pct))))
        if not self.vivo():
            return out
        for e in self.eventos():
            dist = e.get("distritos") or []
            n = e.get(a["cat"], 0)
            if n and (not dist or a["dist"] in dist):
                out.append(tr("{nombre}: {n} por ciento.").format(nombre=e.get("nombre", e.get("id")), n=("+" if n > 0 else "") + str(int(n))))
        ind = self.indice(a)
        neta = ind[3] - ind[4]
        if neta > 0.04:
            out.append(tr("Hay más demanda que oferta."))
        elif neta < -0.04:
            out.append(tr("Hay más oferta que demanda."))
        return out

    def tendencia_txt(self, a):
        ind = self.indice(a)
        if not self.vivo():
            return tr("estable")
        d = ind[1]
        if abs(d) < 0.1:
            return tr("igual que ayer")
        return tr("sube un {n} por ciento desde ayer").format(n=_pct(d)) if d > 0 else tr("baja un {n} por ciento desde ayer").format(n=_pct(-d))

    def semana_txt(self, a):
        ind = self.indice(a)
        if not self.vivo() or abs(ind[2]) < 0.1:
            return tr("En la semana, estable.")
        return tr("En la semana, sube un {n} por ciento.").format(n=_pct(ind[2])) if ind[2] > 0 else tr("En la semana, baja un {n} por ciento.").format(n=_pct(-ind[2]))

    # ------------------------------------------------------------------ el móvil y el portátil
    def opciones_movil(self, Opcion_):
        if not self.visible():
            return []
        return [Opcion_(tr("Mercado: casas, negocios, armas y vehículos"), lambda: menus_mercado.abrir(self.p),
                        ayuda=tr("Consulta sin ir a cada sitio el precio de hoy, lo que da al día un negocio o una casa alquilada, la reventa de un arma o un "
                                 "vehículo y cómo va el precio. Buscas por categoría, distrito y precio, comparas, sigues un precio para que te avise "
                                 "el móvil y lo marcas en el GPS. Se compra en el propio sitio."))]


def _pct(x):
    x = abs(float(x))
    return str(int(round(x))) if x >= 1 else ("%.1f" % x).replace(".", ",")


def opciones(lista_p):
    """La opción, para Opciones, Vida, reputación y consecuencias."""
    return [lista_p("mercado_precios", tr("El mercado de casas, negocios, armas y vehículos"),
                    {"consulta": tr("consulta"), "vivo": tr("vivo"), "no": tr("no")},
                    tr("Con consulta, que es lo de serie, en el móvil y el portátil sale Mercado: el precio de hoy de cada casa, negocio, arma y "
                       "vehículo en venta, lo que da al día un negocio o una casa alquilada, la reventa, comparar, seguir un precio y llevarte en el "
                       "GPS; los precios son los de siempre. Con vivo, además, los precios se mueven cada día con el distrito, la demanda y la oferta, "
                       "las fiestas, el tiempo, el combustible, la policía y los turistas, poco a poco y entre un mínimo y un máximo, y en la tienda "
                       "se cobra lo que dice el mercado, sin rebajas por trato en las armerías. Con no, nada de esto, como antes. En un servidor "
                       "en línea los precios los decide el servidor, si lo lleva."))]
