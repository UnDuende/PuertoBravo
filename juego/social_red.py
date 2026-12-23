"""La calle entre jugadores en un servidor en línea (1.8.3; la arbitra servidor/social.py).

Solo existe en un servidor que lo sabe hacer (anuncia «social») y con este juego. Sin conexión no hay nada de esto, y con
un servidor anterior no aparece. Cuatro cosas:

- Notas y ecos. Cada jugador puede dejar donde está una nota hablada hecha con frases de una lista (Cuidado: policía,
  Buen escondite), sin texto libre. Quien pasa cerca oye un papel y la nota, y puede valorarla como útil o no: las que
  salen mal paradas desaparecen, y todas caducan. Donde cae un jugador queda unos minutos un eco que cuenta qué le pasó.
  Opciones: notas_jugadores (todas, valoradas o nunca) y ecos_caidas (sí o no).
- La lonja de encargos. Pides una cantidad de un objeto a un precio y el servidor te cobra el total en depósito; otro
  jugador te lo trae aunque no estéis a la vez, y el servidor hace el cambio de una vez. Lo que caduca o anulas, vuelve.
- El boletín económico. Lo que vendes robado en el desguace y en las casas de empeños cuenta para el mercado negro de
  todos; cada lunes del juego la radio pirata lee cómo cambian los precios. Opción radio_pirata (completa, corta o nunca).
- Los sucesos de temporada que lanza quien lleva el servidor: un cerco de la Guardia Portuaria, un cargamento que interceptar,
  una fiesta con prima en los repartos. Los anuncia la radio pirata y se cuenta cómo acaban.

Todo está en el menú En línea, La calle, y la lonja también en el móvil (Servicios). Los números y las frases están en
servidor_social.json; el servidor recibe con el mundo del juego («social») lo que tiene que arbitrar.
"""
from .i18n import tr, tr_servidor
import math
import random

from . import encargos_red
from .ajustes import Ajustes, hueco
from .menus import Opcion

# Los números de las notas, la lonja, el mercado y la temporada los usa sobre todo el servidor: le llegan con el mundo del
# juego. Los mismos nombres y valores de serie que servidor/social.py.
AJ_NOTAS = Ajustes("notas_servidor", {
    "frases_max": 2, "caduca_horas": 48, "por_jugador": 5, "metros_oir": 12, "votos_borrar": 3, "saldo_borrar": 2, "total_max": 500,
    "segundos_entre": 20, "eco_minutos": 10, "eco_metros": 12, "cerca_metros": 40, "cerca_max": 10, "caida_segundos": 20,
}, {
    "frases_nota_oida": [tr("Una nota de {nombre}: {texto}.")],
    "frases_eco": [tr("Aquí cayó {nombre} {hace}: {causa}.")],
    "frases_nota_dejada": [tr("Dejas tu nota: {texto}. La oirá quien pase por aquí.")],
    "frases_valorada_util": [tr("Le dices a {nombre} que su nota es útil.")],
    "frases_valorada_no": [tr("Le dices a {nombre} que su nota no sirve.")],
    "frases_borrada": [tr("Con tu voto, la nota de {nombre} desaparece.")],
}, cero=("segundos_entre", "caida_segundos"))
AJ_LONJA = Ajustes("lonja_servidor", {"por_jugador": 3, "caduca_horas": 72, "total_max": 20000, "segundos_entre": 5, "lista_max": 40}, {
    "frases_hecho": [tr("Dejas el encargo en la lonja: {n} {articulo} a {precio} euros cada uno. El servidor guarda {total} euros en depósito.")],
    "frases_vendido": [tr("Entregas {n} {articulo} a {a} por la lonja. Te pagarán {euros} euros.")],
    "frases_recibe": [tr("Te llegan de la lonja {n} {articulo}, de {de}.")],
    "frases_devuelve": [tr("La entrega no ha valido: te devuelven {n} {articulo}.")],
    "frases_cobro": [tr("Cobras {euros} euros: {motivo}.")],
    "frases_espera": [tr("Lo demás lo cobrarás más tarde: has llegado al tope de cobro por hora de este servidor.")],
}, cero=("segundos_entre",))
AJ_MERCADO = Ajustes("mercado_servidor", {"dia_boletin": 0, "hora_boletin": 9, "paso_pct": 8, "cambio_max_pct": 15, "jugador_hora": 6}, {
    "frases_entrada": [tr("Boletín económico de la radio pirata, lo que mueve la calle esta semana.")],
    "frases_sube": [tr("{producto}: suben un {pct} por ciento.")],
    "frases_baja": [tr("{producto}: bajan un {pct} por ciento.")],
    "frases_igual": [tr("{producto}: siguen igual.")],
    "frases_cierre": [tr("Hasta el lunes que viene. Y cuidado ahí fuera.")],
}, cero=("dia_boletin", "hora_boletin", "paso_pct"))
AJ_TEMPORADA = Ajustes("temporada_servidor", {"minutos": 60, "metros_botin": 25, "segundos_aporte": 20, "historial": 20}, {
    "frases_entrada": [tr("Interrumpimos lo que suena: habla la radio pirata.")],
    "frases_fin": [tr("La radio pirata vuelve a sonar.")],
}, cero=("segundos_aporte",))
LOS_DE_SERVIDOR = {"notas": (AJ_NOTAS, ("frases_max", "caduca_horas", "por_jugador", "metros_oir", "votos_borrar", "saldo_borrar", "total_max", "segundos_entre",
                                        "eco_minutos", "eco_metros", "cerca_metros", "cerca_max", "caida_segundos")),
                   "lonja": (AJ_LONJA, ("por_jugador", "caduca_horas", "total_max", "segundos_entre", "lista_max")),
                   "mercado": (AJ_MERCADO, ("dia_boletin", "hora_boletin", "paso_pct", "cambio_max_pct", "jugador_hora")),
                   "temporada": (AJ_TEMPORADA, ("minutos", "metros_botin", "segundos_aporte", "historial"))}

# Los catálogos, con su copia de serie por si los datos no los traen.
FRASES_SERIE = [{"id": "policia", "texto": tr("Cuidado: policía")}, {"id": "escondite", "texto": tr("Buen escondite")}, {"id": "barato", "texto": tr("Aquí venden barato")},
                {"id": "peligro", "texto": tr("Peligro")}, {"id": "atajo", "texto": tr("Hay un atajo")}, {"id": "gracias", "texto": tr("Gracias")}]
CAUSAS_SERIE = [{"id": "jugador", "texto": tr("le tumbó otro jugador")}, {"id": "policia", "texto": tr("le abatió la policía")}, {"id": "agua", "texto": tr("se lo tragó el agua")},
                {"id": "accidente", "texto": tr("se mató con el vehículo")}, {"id": "calle", "texto": tr("cayó en la calle")}]
ARTICULOS_SERIE = [{"id": "botiquin", "clase": "objeto", "objeto": "botiquin", "nombre": tr("botiquines"), "precio_min": 20, "precio_max": 200, "cantidad_max": 20}]
PRODUCTOS_SERIE = [{"id": "coches_robados", "nombre": tr("los coches robados"), "gancho": "desguace_robado", "min_pct": 60, "max_pct": 130, "referencia": 12},
                   {"id": "objetos_robados", "nombre": tr("los objetos robados"), "gancho": "empenos_robado", "min_pct": 60, "max_pct": 130, "referencia": 15}]
SUCESOS_SERIE = [{"id": "fiesta_repartos", "nombre": tr("Fiesta en el puerto: dinero doble en los repartos"), "efecto": "prima", "valor": 100, "minutos": 60,
                  "objetivo": 20, "mapa": "", "lugares_tipo": [], "trabajos": ["pizza", "paqueteria", "mensajeria", "camion", "helados"], "aporte_max": 400,
                  "jugador_max": 4000, "anuncio": tr("Fiesta en el puerto: los repartos pagan el doble mientras dure."),
                  "fin_bien": tr("Se acaba la fiesta: {n} repartos entre todos."), "fin_mal": tr("Se acaba la fiesta: solo {n} repartos.")}]
EFECTOS = ("busqueda", "botin", "prima")
CLASES = ("objeto", "mercancia")
GANCHOS = ("desguace_robado", "empenos_robado")
FRASES, CAUSAS, ARTICULOS, PRODUCTOS, SUCESOS = [], [], [], [], []

# Lo que el servidor le manda a este juego («social», con su «que»): cada uno tiene aquí su _so_<que>.
MENSAJES = ("info", "no", "nota", "eco", "nota_dejada", "valorada", "cerca", "lonja", "lonja_hecho", "lonja_anulado", "lonja_vendido", "recibe", "devuelve",
            "boletin", "precios", "suceso", "cm", "cm_noticia", "cm_contrato")      # y la comunidad del servidor (comunidad_red.py, 1.8.6)


def _validos(v, prueba, serie):
    lista = [dict(x) for x in v if isinstance(x, dict) and x.get("id") and prueba(x)] if isinstance(v, list) else []
    return lista or [dict(x) for x in serie]


def configurar(datos):
    FRASES[:] = _validos(datos.get("notas_frases"), lambda x: str(x.get("texto", "")).strip(), FRASES_SERIE)
    CAUSAS[:] = _validos(datos.get("notas_causas"), lambda x: str(x.get("texto", "")).strip(), CAUSAS_SERIE)
    ARTICULOS[:] = _validos(datos.get("lonja_articulos"), lambda x: x.get("clase") in CLASES and x.get("objeto"), ARTICULOS_SERIE)
    PRODUCTOS[:] = _validos(datos.get("mercado_productos"), lambda x: x.get("gancho"), PRODUCTOS_SERIE)
    encargos_red.configurar(datos)
    SUCESOS[:] = _validos(datos.get("temporada_sucesos"), lambda x: x.get("efecto") in EFECTOS, SUCESOS_SERIE)


def para_servidor(datos):
    """Lo de la calle entre jugadores que lleva un servidor desde la 1.8.3: los números, las frases de las notas, las causas
    de los ecos, los artículos de la lonja, los productos del mercado negro y los sucesos de temporada. No entra en la
    huella: un servidor anterior no lo mira, y uno nuevo, si no viene, usa lo de serie que trae."""
    try:
        configurar(datos)
        out = {k: {c: AJ(c) for c in claves} for k, (AJ, claves) in LOS_DE_SERVIDOR.items()}
        out["frases"] = [[x["id"], str(x["texto"])] for x in FRASES]
        out["causas"] = [[x["id"], str(x["texto"])] for x in CAUSAS]
        out["articulos"] = [{k: x.get(k) for k in ("id", "clase", "objeto", "nombre", "precio_min", "precio_max", "cantidad_max")} for x in ARTICULOS]
        out["productos"] = [{k: x.get(k) for k in ("id", "nombre", "gancho", "min_pct", "max_pct", "referencia")} for x in PRODUCTOS]
        out["sucesos"] = [{k: x.get(k) for k in ("id", "nombre", "efecto", "valor", "minutos", "objetivo", "mapa", "lugares_tipo", "trabajos", "aporte_max",
                                                 "jugador_max", "anuncio", "fin_bien", "fin_mal")} for x in SUCESOS]
        out.update(encargos_red.para_servidor())
        return out
    except (KeyError, TypeError, ValueError, AttributeError):
        return {}


def factor_mercado(p, gancho):
    """Cuánto se paga hoy lo robado en ese comercio según el boletín del servidor (1.0 sin conexión o sin boletín)."""
    try:
        if not p.social_activo():
            return 1.0
        info = p.so()["info"] or {}
        if not info.get("boletin"):
            return 1.0
        f = float((info.get("precios") or {}).get(gancho, 100.0)) / 100.0
        return max(0.05, min(10.0, f))
    except (AttributeError, TypeError, ValueError, KeyError):
        return 1.0


def venta_mercado(p, gancho, n=1):
    """Cuenta al servidor que has vendido algo robado: suma para el boletín de la semana."""
    try:
        if n > 0 and p.social_activo() and (p.so()["info"] or {}).get("boletin"):
            p.so_enviar("venta", p=gancho, n=int(n))
    except (AttributeError, TypeError, ValueError, KeyError):
        pass


def hace_txt(segundos):
    s = max(0, int(segundos))
    if s < 60:
        return tr("hace un momento")
    if s < 3600:
        m = s // 60
        return tr("hace un minuto") if m == 1 else tr("hace {n} minutos").format(n=m)
    h = s // 3600
    return tr("hace una hora") if h == 1 else tr("hace {n} horas").format(n=h)


def _q(texto):
    from .ajustes import quien_es
    return quien_es(texto)


class SocialRed:
    """Mixin de Partida."""

    def so(self):
        d = getattr(self, "_so", None)
        if d is None:
            d = self._so = {"info": None, "notas": [], "ecos": [], "oidas": [], "lonja": None, "esperando": None, "trabajo": None, "ganado": 0,
                            "aporte": 0, "t_aporte": 0.0, "boletin": None}
        return d

    def social_activo(self):
        return bool(getattr(self, "en_servidor", False)) and self.sv_sabe("social") and self.so()["info"] is not None

    def so_enviar(self, que, **mas):
        if getattr(self, "en_servidor", False) and self.sv_sabe("social") and self.red is not None:
            self.red.enviar(dict({"t": "social", "que": que}, **mas))
            return True
        return False

    def so_info(self, clave, defecto=None):
        return (self.so()["info"] or {}).get(clave, defecto)

    # ------------------------------------------------------------------ cada fotograma
    def social_paso(self, dt):
        if not self.social_activo():
            return
        d = self.so()
        s = self.so_info("suceso")
        t = getattr(self, "trabajo", None)
        if not t or not isinstance(t, dict):
            d["trabajo"], d["ganado"] = None, 0
        elif d["trabajo"] is not t:
            d["trabajo"], d["ganado"] = t, int(t.get("ganado", 0) or 0)
        else:
            ganado = int(t.get("ganado", 0) or 0)
            if ganado > d["ganado"] and s and s.get("efecto") == "prima" and t.get("tipo") in (s.get("trabajos") or []):
                d["aporte"] += ganado - d["ganado"]
                d["aporte_tipo"] = t.get("tipo")
            d["ganado"] = ganado
        d["t_aporte"] -= dt
        if d["aporte"] > 0 and d["t_aporte"] <= 0:        # lo ganado en el trabajo, junto, sin agobiar al servidor
            self.so_enviar("aporte", trabajo=d.get("aporte_tipo"), n=int(d["aporte"]))
            d["aporte"] = 0
            d["t_aporte"] = AJ_TEMPORADA("segundos_aporte") + 1

    def social_caida(self):
        """Has caído sin que te tumbe otro jugador: tu juego le cuenta al servidor cómo, para el eco."""
        if not self.social_activo() or not self.so_info("ecos"):
            return
        j = self.j
        if getattr(self, "nadando", False) or getattr(self.mundo, "tipo", "") == "mar":
            causa = "agua"
        elif getattr(j, "puntos_busqueda", 0) > 0:
            causa = "policia"
        elif getattr(j, "veh", None) is not None:
            causa = "accidente"
        else:
            causa = "calle"
        self.so_enviar("caida", causa=causa)

    # ------------------------------------------------------------------ los mensajes del servidor
    def _svm_social(self, m):
        d = self.so()
        que = str(m.get("que", ""))
        if que in encargos_red.MENSAJES:
            return self.sis.encargos_red.recibir(que, m)
        f = getattr(self, "_so_" + que, None) if que in MENSAJES else None
        if f is not None:
            f(d, m)

    def _svm_social_paga(self, m):
        """El servidor te paga lo de la lonja, te devuelve un depósito o te da un premio de temporada."""
        n = max(0, int(m.get("n", 0)))
        if n > 0:
            self.cobro_red(n, m)
            self.sv_guardar()

    def cobro_red(self, n, m):
        """Suma y dice lo que paga el servidor de parte de otro jugador (también el pago con número, de encargos_red.py)."""
        self.j.dinero += n
        if not m.get("devuelto"):
            self.j.stats["dinero_ganado"] = self.j.stats.get("dinero_ganado", 0) + n
        self.son("social_trato", cat="interfaz", vol=0.6)
        texto = _q(AJ_LONJA.frase("frases_cobro", euros=n, motivo=tr_servidor(str(m.get("motivo", "")))))
        if m.get("espera"):
            texto += " " + _q(AJ_LONJA.frase("frases_espera"))
        self.decir(texto)

    def _so_cm(self, d, m):
        e = m.get("e")
        if isinstance(e, dict):
            d["cm"] = e
            pila = getattr(self.app, "pila", [])
            if pila and getattr(pila[-1], "es_comunidad", False):
                pila[-1].refrescar(False)

    def _so_cm_noticia(self, d, m):
        self.son("notificacion", cat="interfaz")
        self.decir(tr("Prensa de los jugadores: {t}").format(t=tr_servidor(str(m.get("titular", "")))))

    def _so_cm_contrato(self, d, m):
        self.son("social_trato", cat="interfaz", vol=0.6)
        self.decir(tr("{de} te ofrece un contrato: {que}, por {n} euros. Míralo en la comunidad del servidor.").format(
            de=m.get("de", ""), que=tr_servidor(str(m.get("encargo", ""))), n=int(m.get("n", 0) or 0)))
        self.so_enviar("cm")

    def _so_info(self, d, m):
        e = m.get("e")
        if isinstance(e, dict):
            d["info"] = e

    def _so_no(self, d, m):
        from .i18n import tr_servidor
        d["esperando"] = None
        self.app.son("error")
        self.decir(tr_servidor(str(m.get("motivo", ""))), True)

    def _so_texto_nota(self, n):
        from .i18n import tr_servidor
        return ". ".join(tr_servidor(str(f)) for f in (n.get("f") or []) if f)

    def _so_nota(self, d, m):
        n = m.get("n") if isinstance(m.get("n"), dict) else None
        if n is None:
            return
        d["oidas"] = [x for x in d["oidas"] if x.get("id") != n.get("id")][-19:] + [n]
        modo = self.cfg["notas_jugadores"]
        if modo == "nunca" or (modo == "valoradas" and int(n.get("valor", 0)) <= 0):
            return
        self.son("social_nota", xy=(float(n.get("x", self.j.x)), float(n.get("y", self.j.y))), vol=0.7)
        self.decir(_q(AJ_NOTAS.frase("frases_nota_oida", nombre=n.get("nombre", ""), texto=self._so_texto_nota(n))))

    def _so_eco(self, d, m):
        from .i18n import tr_servidor
        e = m.get("e") if isinstance(m.get("e"), dict) else None
        if e is None:
            return
        d["ecos"] = [x for x in d["ecos"] if x.get("id") != e.get("id")][-19:] + [e]
        if not self.cfg["ecos_caidas"]:
            return
        self.son("social_eco", xy=(float(e.get("x", self.j.x)), float(e.get("y", self.j.y))), vol=0.7)
        self.decir(_q(AJ_NOTAS.frase("frases_eco", nombre=e.get("nombre", ""), causa=tr_servidor(str(e.get("causa", ""))), hace=hace_txt(e.get("hace", 0)))))

    def so_eco_txt(self, e):
        from .i18n import tr_servidor
        return _q(AJ_NOTAS.frase("frases_eco", rng=random.Random(e.get("id")), nombre=e.get("nombre", ""), causa=tr_servidor(str(e.get("causa", ""))),
                                 hace=hace_txt(e.get("hace", 0))))

    def _so_nota_dejada(self, d, m):
        n = m.get("n") or {}
        self.son("social_nota", cat="interfaz", vol=0.6)
        self.decir(_q(AJ_NOTAS.frase("frases_nota_dejada", texto=self._so_texto_nota(n))), True)

    def _so_valorada(self, d, m):
        n = next((x for x in d["notas"] + d["oidas"] if x.get("id") == m.get("id")), {})
        n["votada"] = True
        nombre = n.get("nombre", "")
        if m.get("borrada"):
            texto = AJ_NOTAS.frase("frases_borrada", nombre=nombre)
            d["notas"] = [x for x in d["notas"] if x.get("id") != m.get("id")]
        else:
            texto = AJ_NOTAS.frase("frases_valorada_util" if m.get("util") else "frases_valorada_no", nombre=nombre)
        self.app.son("notificacion")
        self.decir(_q(texto), True)

    def _so_cerca(self, d, m):
        d["notas"] = [x for x in m.get("notas") or [] if isinstance(x, dict)]
        d["ecos"] = [x for x in m.get("ecos") or [] if isinstance(x, dict)]
        if d["esperando"] == "cerca":
            d["esperando"] = None
            from . import menus_social
            menus_social.notas_cerca(self)

    def _so_lonja(self, d, m):
        lista = m.get("lista")
        d["lonja"] = [x for x in lista if isinstance(x, dict)] if isinstance(lista, list) else None
        if d["esperando"] == "lonja":
            d["esperando"] = None
            from . import menus_social
            menus_social.lonja(self)

    def so_articulo_txt(self, e):
        from .i18n import tr_servidor
        return tr_servidor(str(e.get("art_nombre") or e.get("art") or ""))

    def _so_lonja_hecho(self, d, m):
        e, total = m.get("e") or {}, int(m.get("total", 0))
        self.son("social_trato", cat="interfaz", vol=0.6)
        self.decir(_q(AJ_LONJA.frase("frases_hecho", n=e.get("n", 0), articulo=self.so_articulo_txt(e), precio=e.get("precio", 0), total=total)))
        self.sv_guardar()
        self.so_enviar("lonja")

    def _so_lonja_anulado(self, d, m):
        self.app.son("notificacion")
        self.decir(tr("Encargo anulado. El depósito vuelve a ti."), True)
        self.so_enviar("lonja")

    def _so_lonja_vendido(self, d, m):
        self.son("social_trato", cat="interfaz", vol=0.6)
        self.decir(_q(AJ_LONJA.frase("frases_vendido", n=m.get("n", 0), articulo=self.so_articulo_txt(m), a=m.get("a", ""), euros=m.get("euros", 0))))
        self.so_enviar("lonja")

    def so_tengo(self, clase, objeto):
        """Cuántos tienes de un artículo de la lonja."""
        if clase == "objeto":
            return int(self.j.objetos.get(objeto, 0) or 0)
        if clase == "mercancia" and hasattr(self, "tac"):
            return int(self.tac()["mercancia"].get(objeto, 0) or 0)
        return 0

    def so_sumar(self, clase, objeto, n):
        """Suma (o resta, con n negativo) de un artículo. Devuelve False si tu juego no lo conoce."""
        if clase == "objeto":
            if objeto not in {o["id"] for o in self.datos.get("objetos", [])}:
                return False
            self.j.objetos[objeto] = max(0, int(self.j.objetos.get(objeto, 0) or 0) + int(n))
            return True
        if clase == "mercancia" and hasattr(self, "tac"):
            from .tactica import MERCANCIAS
            if objeto not in MERCANCIAS:
                return False
            d = self.tac()["mercancia"]
            d[objeto] = max(0, int(d.get(objeto, 0) or 0) + int(n))
            return True
        return False

    def _so_recibe(self, d, m):
        n = max(0, int(m.get("n", 0)))
        if n <= 0:
            return
        if not self.so_sumar(m.get("clase"), str(m.get("objeto", "")), n):
            self.decir(tr("Te llega de la lonja algo que no existe en tu versión del juego, y no lo puedes recibir."))
            return
        self.son("social_trato", cat="interfaz", vol=0.6)
        self.decir(_q(AJ_LONJA.frase("frases_recibe", n=n, articulo=self.so_articulo_txt(m), de=m.get("de", ""))))
        self.sv_guardar()

    def _so_devuelve(self, d, m):
        n = max(0, int(m.get("n", 0)))
        if n > 0 and self.so_sumar(m.get("clase"), str(m.get("objeto", "")), n):
            self.decir(_q(AJ_LONJA.frase("frases_devuelve", n=n, articulo=self.so_articulo_txt(m))))

    def so_lonja_cumplir(self, e, n):
        """Entregas n de lo que pide un encargo: se quitan ya; si el servidor no lo acepta, te los devuelve."""
        clase, objeto = e.get("clase"), str(e.get("objeto", ""))
        n = int(n)
        if n <= 0 or self.so_tengo(clase, objeto) < n:
            self.app.son("error")
            self.decir(tr("No tienes tantos."), True)
            return False
        if not self.so_sumar(clase, objeto, -n):
            self.app.son("error")
            self.decir(tr("Eso no existe en tu versión del juego."), True)
            return False
        if not self.so_enviar("lonja_cumplir", id=e.get("id"), n=n):
            self.so_sumar(clase, objeto, n)
            return False
        self.sv_guardar()
        return True

    # ------------------------------------------------------------------ el boletín y los sucesos
    def so_boletin_txt(self, partes, corta=False):
        from .i18n import tr_servidor
        trozos = []
        for x in partes or []:
            if not isinstance(x, dict):
                continue
            nombre = tr_servidor(str(x.get("nombre", "")))
            nombre = nombre[:1].upper() + nombre[1:]
            como = x.get("como")
            if corta and como == "igual":
                continue
            clave = {"sube": "frases_sube", "baja": "frases_baja"}.get(como, "frases_igual")
            trozos.append(_q(AJ_MERCADO.frase(clave, producto=nombre, pct=int(x.get("pct", 0)))))
        if corta:
            return " ".join(trozos) or tr("Boletín económico: todo sigue igual.")
        return " ".join([_q(AJ_MERCADO.frase("frases_entrada"))] + trozos + [_q(AJ_MERCADO.frase("frases_cierre"))])

    def _so_boletin(self, d, m):
        info = d["info"] if d["info"] is not None else {}
        info["boletin_partes"] = m.get("partes") or []
        info["precios"] = m.get("precios") or {}
        modo = self.cfg["radio_pirata"]
        if modo == "nunca":
            return
        if modo == "completa":
            self.son("boletin_radio", cat="interfaz", vol=0.6)
        self.decir(self.so_boletin_txt(info["boletin_partes"], corta=modo == "corta"))

    def _so_precios(self, d, m):
        if d["info"] is not None:
            d["info"]["precios"] = m.get("precios") or {}

    def so_suceso_txt(self, s=None):
        from .i18n import tr_servidor
        s = s if s is not None else self.so_info("suceso")
        if not s:
            return tr("No hay ningún suceso de temporada en marcha.")
        minutos = max(1, int(s.get("queda_seg", 0)) // 60)
        texto = tr("{nombre}. Quedan {m} minutos.").format(nombre=tr_servidor(str(s.get("nombre", ""))), m=minutos)
        if s.get("efecto") == "botin" and s.get("lugar"):
            texto += " " + tr("El cargamento está en {lugar}.").format(lugar=tr_servidor(str(s["lugar"].get("nombre", ""))))
        elif s.get("efecto") == "prima":
            texto += " " + tr("Lleváis {n} de {objetivo}.").format(n=int(s.get("progreso", 0)), objetivo=int(s.get("objetivo", 0)))
        elif s.get("efecto") == "busqueda":
            texto += " " + tr("Lleváis {n} golpes.").format(n=int(s.get("progreso", 0)))
        return texto

    def _so_suceso(self, d, m):
        from .i18n import tr_servidor
        if d["info"] is None:
            d["info"] = {}
        fase = m.get("fase")
        if fase == "empieza":
            d["info"]["suceso"] = m.get("s") if isinstance(m.get("s"), dict) else None
            texto = hueco(tr_servidor(str(m.get("texto", ""))), lugar=tr_servidor(str(m.get("lugar", ""))))
            sonido = "radio_pirata"
        else:
            d["info"]["suceso"] = None
            datos = m.get("datos") if isinstance(m.get("datos"), dict) else {}
            texto = hueco(tr_servidor(str(m.get("texto", ""))), **{k: str(v) for k, v in datos.items()})
            sonido = "temporada_fin"
        modo = self.cfg["radio_pirata"]
        if modo == "nunca":
            return
        if modo == "completa":
            self.son(sonido, cat="interfaz", vol=0.7)
            entrada = _q(AJ_TEMPORADA.frase("frases_entrada" if fase == "empieza" else "frases_fin"))
            texto = entrada + " " + texto
        self.decir(texto)

    def so_lugar_suceso(self):
        """El sitio del cargamento, si está en la localidad en la que estás."""
        s = self.so_info("suceso") or {}
        l = s.get("lugar") or {}
        if s.get("efecto") != "botin" or not l or l.get("m") != self.mundo.id:
            return None
        return self.mundo.lugares.get(l.get("id"))

    def so_lejos_cargamento(self):
        s = self.so_info("suceso") or {}
        l = s.get("lugar") or {}
        if not l or l.get("m") != self.mundo.id:
            return None
        return math.hypot(float(l.get("x", 0)) - self.j.x, float(l.get("y", 0)) - self.j.y)

    # ------------------------------------------------------------------ el móvil
    def social_opciones_movil(self):
        """En Servicios del móvil: la lonja de encargos entre jugadores."""
        if not self.social_activo() or not self.so_info("lonja"):
            return []
        from . import menus_social
        return [Opcion(tr("Lonja de encargos entre jugadores"), lambda: menus_social.pedir_lonja(self),
                       ayuda=tr("Pide objetos a otros jugadores con el dinero en depósito, o cumple lo que piden ellos. El servidor hace el cambio aunque no estéis a la vez."))]
