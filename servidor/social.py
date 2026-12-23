"""La calle entre jugadores en un servidor (desde la 1.8.3): notas y ecos, la lonja de encargos, el boletín económico y
el director de temporada.

- Notas que dejan los jugadores. Una nota se hace con frases de plantilla del mundo del juego («Cuidado: policía»,
  «Buen escondite»), sin texto libre: así nadie puede escribir lo que no debe. El servidor la guarda donde está quien la
  deja, con caducidad y un límite por jugador, y se la cuenta a quien pasa cerca (una vez por sesión). Cada cual puede
  valorarla una vez, útil o no: las que salen mal paradas desaparecen.
- Ecos: donde cae un jugador queda unos minutos un eco, con lo que le pasó («le disparó la policía», «se cayó al
  agua»). Si le tumba otro jugador lo sabe el propio servidor; lo demás lo cuenta su juego, de una lista cerrada.
- La lonja de encargos: un jugador pide una cantidad de un objeto o una mercancía a un precio. El servidor le cobra el
  total al momento y lo guarda en depósito; otro jugador lo cumple aunque no estén a la vez. El servidor apunta el
  intercambio de una sola vez (el dinero sale del depósito y los objetos van a quien los pidió) y lo entrega a cada uno
  cuando está dentro con un juego que lo entiende. Lo cobrado de la lonja respeta un tope por hora: lo que pase espera.
  Lo que no se cumple a tiempo, o se anula, vuelve a su dueño.
- El boletín económico: los juegos cuentan lo que venden en el mercado negro (coches robados en el desguace, objetos
  robados en las casas de empeños). Cada lunes del juego el servidor mueve los precios según lo vendido por todos, entre
  los límites del mundo, y la radio lo cuenta. Quien administra puede fijar un precio o quitar el boletín.
- El director de temporada: quien administra lanza un suceso de la lista del mundo (desde la consola, el chat o el
  panel), ya o a una hora. Lo anuncia una radio pirata a todos, tiene un efecto que arbitra el servidor (más policía,
  un cargamento que interceptar, una prima en los repartos) y su resultado depende de lo que hagan todos.

El contenido sale del mundo del juego («social», que no entra en la huella); si no viene (un mundo anterior), vale el de
serie que hay aquí. Las opciones de quien lleva el servidor: notas_jugadores, ecos_caidas, lonja, lonja_tope_hora,
boletin_economico y sucesos_temporada. A un juego anterior no se le manda nada de esto, salvo los anuncios de la radio
pirata y el boletín, que le llegan como un aviso de los de siempre.

Solo usa la biblioteca de serie, como el resto del servidor.
"""
import math
import random
import time

from .idioma import es, tr

# Lo que vale si el mundo no lo dice, y entre qué límites se acepta lo que diga: los mismos números que el juego
# (data/datos/servidor_social.json).
AJ_NOTAS = {"frases_max": (2, 1, 4), "caduca_horas": (48, 1, 720), "por_jugador": (5, 1, 50), "metros_oir": (12, 2, 100), "votos_borrar": (3, 1, 50),
            "saldo_borrar": (2, 1, 50), "total_max": (500, 10, 5000), "segundos_entre": (20, 0, 3600), "eco_minutos": (10, 1, 240),
            "eco_metros": (12, 2, 100), "cerca_metros": (40, 5, 300), "cerca_max": (10, 1, 40), "caida_segundos": (20, 0, 600)}
AJ_LONJA = {"por_jugador": (3, 1, 20), "caduca_horas": (72, 1, 720), "total_max": (20000, 10, 10 ** 7), "segundos_entre": (5, 0, 600), "lista_max": (40, 5, 200)}
AJ_MERCADO = {"dia_boletin": (0, 0, 6), "hora_boletin": (9, 0, 23), "paso_pct": (8, 0, 100), "cambio_max_pct": (15, 1, 100), "jugador_hora": (6, 1, 1000)}
AJ_TEMPORADA = {"minutos": (60, 5, 10080), "metros_botin": (25, 5, 300), "segundos_aporte": (20, 0, 3600), "historial": (20, 1, 200)}
EFECTOS = ("busqueda", "botin", "prima")
CLASES = ("objeto", "mercancia")
MAX_CATALOGO = 200

# La copia de serie, por si el mundo del servidor no trae nada (el de una versión anterior a la 1.8.3).
FRASES_SERIE = (("policia", "Cuidado: policía"), ("escondite", "Buen escondite"), ("barato", "Aquí venden barato"), ("peligro", "Peligro"),
                ("banda", "Zona de banda"), ("atajo", "Hay un atajo"), ("vigilado", "Te vigilan"), ("ayuda", "Aquí ayudan"))
CAUSAS_SERIE = (("jugador", "le tumbó otro jugador"), ("policia", "le disparó la policía"), ("agua", "se cayó al agua"),
                ("accidente", "se mató con el vehículo"), ("calle", "cayó en la calle"))
ARTICULOS_SERIE = ({"id": "botiquin", "clase": "objeto", "objeto": "botiquin", "nombre": "botiquines", "precio_min": 20, "precio_max": 200, "cantidad_max": 20},
                   {"id": "ganzua", "clase": "objeto", "objeto": "ganzua", "nombre": "juegos de ganzúas", "precio_min": 50, "precio_max": 400, "cantidad_max": 20},
                   {"id": "tabaco", "clase": "mercancia", "objeto": "tabaco", "nombre": "cartones de tabaco de contrabando", "precio_min": 10, "precio_max": 90, "cantidad_max": 50})
PRODUCTOS_SERIE = ({"id": "coches_robados", "nombre": "los coches robados", "gancho": "desguace_robado", "min_pct": 60, "max_pct": 130, "referencia": 12},
                   {"id": "objetos_robados", "nombre": "los objetos robados", "gancho": "empenos_robado", "min_pct": 60, "max_pct": 130, "referencia": 15})
SUCESOS_SERIE = ({"id": "cerco_puerto", "nombre": "La Guardia Portuaria cerca el puerto", "efecto": "busqueda", "valor": 160, "minutos": 60, "objetivo": 15,
                  "mapa": "puerto_bravo", "anuncio": "Aquí la radio pirata: la Guardia Portuaria cerca el puerto. Más controles y la búsqueda sube antes.",
                  "fin_bien": "Se acaba el cerco: la calle no se ha escondido, {n} golpes durante el cerco.",
                  "fin_mal": "Se acaba el cerco: la calle ha agachado la cabeza, solo {n} golpes."},
                 {"id": "cargamento", "nombre": "Llega un cargamento grande", "efecto": "botin", "valor": 4000, "minutos": 45, "objetivo": 1,
                  "lugares_tipo": ["muelle", "embarcadero", "contrabando", "exportacion"],
                  "anuncio": "Aquí la radio pirata: llega un cargamento grande a {lugar}. Quien lo intercepte se lo queda.",
                  "fin_bien": "{jugador} ha interceptado el cargamento.", "fin_mal": "Nadie ha interceptado el cargamento: se lo han llevado."},
                 {"id": "fiesta_repartos", "nombre": "Fiesta en el puerto: dinero doble en los repartos", "efecto": "prima", "valor": 100, "minutos": 60,
                  "objetivo": 20, "trabajos": ["pizza", "paqueteria", "mensajeria", "camion", "helados"], "aporte_max": 400, "jugador_max": 4000,
                  "anuncio": "Aquí la radio pirata: fiesta en el puerto. Los repartos pagan el doble mientras dure.",
                  "fin_bien": "Se acaba la fiesta: {n} repartos entre todos. Buena fiesta.", "fin_mal": "Se acaba la fiesta: solo {n} repartos. Poca fiesta."})


def _num(v, serie, minimo, maximo):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return serie
    if n != n:                                              # NaN
        return serie
    return max(minimo, min(maximo, n))


def _texto(v, tope=300):
    return " ".join(str(v or "").split())[:tope]


def _general(d, clave, tabla):
    """Los números de una sección del mundo, cada uno entre sus límites."""
    g = d.get(clave) if isinstance(d, dict) else None
    g = g if isinstance(g, dict) else {}
    return {k: _num(g.get(k), s, a, b) for k, (s, a, b) in tabla.items()}


def _frases(g, clave, serie):
    v = g.get(clave) if isinstance(g, dict) else None
    lista = [_texto(x) for x in v if _texto(x)] if isinstance(v, list) else []
    return lista or list(serie)


def social_valido(mundo):
    """Lo de la calle entre jugadores que trae el mundo, comprobado, o lo de serie si no lo trae."""
    try:
        d = mundo.get("social") if isinstance(mundo, dict) else None
    except AttributeError:
        d = None
    d = d if isinstance(d, dict) else {}
    out = {"notas": _general(d, "notas", AJ_NOTAS), "lonja": _general(d, "lonja", AJ_LONJA), "mercado": _general(d, "mercado", AJ_MERCADO),
           "temporada": _general(d, "temporada", AJ_TEMPORADA)}
    frases = {}
    for x in (d.get("frases") or [])[:MAX_CATALOGO]:
        if isinstance(x, (list, tuple)) and len(x) == 2 and isinstance(x[0], str) and _texto(x[1], 80):
            frases[x[0][:40]] = _texto(x[1], 80)
    out["frases"] = frases or {k: v for k, v in FRASES_SERIE}
    causas = {}
    for x in (d.get("causas") or [])[:MAX_CATALOGO]:
        if isinstance(x, (list, tuple)) and len(x) == 2 and isinstance(x[0], str) and _texto(x[1], 120):
            causas[x[0][:40]] = _texto(x[1], 120)
    out["causas"] = causas or {k: v for k, v in CAUSAS_SERIE}
    if "jugador" not in out["causas"]:
        out["causas"]["jugador"] = dict(CAUSAS_SERIE)["jugador"]
    arts = {}
    for a in list(d.get("articulos") or ARTICULOS_SERIE)[:MAX_CATALOGO]:
        if isinstance(a, dict) and isinstance(a.get("id"), str) and a.get("clase") in CLASES and isinstance(a.get("objeto"), str):
            pmin, pmax = sorted((int(_num(a.get("precio_min"), 1, 1, 10 ** 6)), int(_num(a.get("precio_max"), 100, 1, 10 ** 6))))
            arts[a["id"][:40]] = {"id": a["id"][:40], "clase": a["clase"], "objeto": a["objeto"][:40], "nombre": _texto(a.get("nombre") or a["id"], 80),
                                  "precio_min": pmin, "precio_max": pmax, "cantidad_max": int(_num(a.get("cantidad_max"), 20, 1, 999))}
    out["articulos"] = arts
    prods = {}
    for p in list(d.get("productos") or PRODUCTOS_SERIE)[:MAX_CATALOGO]:
        if isinstance(p, dict) and isinstance(p.get("id"), str) and isinstance(p.get("gancho"), str):
            a, b = sorted((_num(p.get("min_pct"), 60, 5, 1000), _num(p.get("max_pct"), 130, 5, 1000)))
            prods[p["id"][:40]] = {"id": p["id"][:40], "nombre": _texto(p.get("nombre") or p["id"], 80), "gancho": p["gancho"][:40], "min_pct": a,
                                   "max_pct": max(a, b), "referencia": _num(p.get("referencia"), 10, 1, 100000)}
    out["productos"] = prods
    sucesos = {}
    for s in list(d.get("sucesos") or SUCESOS_SERIE)[:MAX_CATALOGO]:
        if isinstance(s, dict) and isinstance(s.get("id"), str) and s.get("efecto") in EFECTOS:
            sucesos[s["id"][:40]] = {
                "id": s["id"][:40], "nombre": _texto(s.get("nombre") or s["id"], 120), "efecto": s["efecto"], "valor": _num(s.get("valor"), 100, 0, 100000),
                "minutos": int(_num(s.get("minutos"), out["temporada"]["minutos"], 5, 10080)), "objetivo": int(_num(s.get("objetivo"), 1, 1, 100000)),
                "mapa": str(s.get("mapa") or "")[:40] or None, "lugares_tipo": [str(x)[:30] for x in (s.get("lugares_tipo") or [])[:20] if isinstance(x, str)],
                "trabajos": [str(x)[:30] for x in (s.get("trabajos") or [])[:40] if isinstance(x, str)],
                "aporte_max": int(_num(s.get("aporte_max"), 400, 1, 100000)), "jugador_max": int(_num(s.get("jugador_max"), 4000, 1, 10 ** 7)),
                "anuncio": _texto(s.get("anuncio"), 400), "fin_bien": _texto(s.get("fin_bien"), 400), "fin_mal": _texto(s.get("fin_mal"), 400)}
    out["sucesos"] = sucesos
    return out


def _pct(f):
    return int(round(f))


class Social:
    """Mixin del servidor."""

    def social_iniciar(self):
        st = self.alm.meta("social", None)
        st = st if isinstance(st, dict) else {}
        self.so_st = {"notas": [x for x in st.get("notas") or [] if isinstance(x, dict)], "n": int(st.get("n") or 0),
                      "lonja": [x for x in st.get("lonja") or [] if isinstance(x, dict)],
                      "entregas": {str(k): [x for x in v if isinstance(x, dict)] for k, v in dict(st.get("entregas") or {}).items() if isinstance(v, list)},
                      "cobrado": {str(k): [x for x in v if isinstance(x, list) and len(x) == 2] for k, v in dict(st.get("cobrado") or {}).items() if isinstance(v, list)},
                      "mercado": dict(st.get("mercado") or {}), "temporada": dict(st.get("temporada") or {})}
        self.so_st["mercado"].setdefault("f", {})
        self.so_st["mercado"].setdefault("ventas", {})
        self.so_st["mercado"].setdefault("dia", getattr(self, "dia", 1))     # un servidor nuevo no lee el boletín nada más arrancar
        self.so_st["temporada"].setdefault("activo", None)
        self.so_st["temporada"].setdefault("programados", [])
        self.so_st["temporada"].setdefault("historial", [])
        self.encargos_iniciar(st)         # los encargos entre jugadores y los pagos que faltan por cobrar (encargos.py, 1.8.9)
        self.so_ecos = []                 # donde ha caído alguien hace poco: solo en memoria
        self.so_oido = {}                 # cuenta -> lo que ya se le ha contado en esta vida del servidor
        self.so_t = {}                    # cuenta -> {qué: momento}: para no dejar que nadie lo llene todo
        self._so_k = 0

    # ------------------------------------------------------------------ qué hay
    def so_def(self):
        d = getattr(self, "_so_def", None)
        if d is None or getattr(self, "_so_de", None) is not self.mundo:
            d = self._so_def = social_valido(self.mundo)
            self._so_de = self.mundo
        return d

    def _so_si(self, clave):
        return str(self.cfg.get(clave, "si")).strip().lower() in ("si", "sí", "1", "true", "yes", "s", "verdadero")

    def _so_sabe(self, j):
        return j is not None and j.dentro and not j.bot and j.cuenta is not None and "social" in j.sabe

    def _so_enviar(self, j, que, **mas):
        if self._so_sabe(j):
            self._enviar(j, dict({"t": "social", "que": que}, **mas))

    def _so_no(self, j, motivo):
        self._so_enviar(j, "no", motivo=motivo)

    def _so_guardar(self):
        self.alm.poner_meta("social", self.so_st)
        self.alm.guardar()

    def _so_espera(self, j, que, segundos):
        """¿Puede volver a hacer eso ya? Para que nadie lo llene todo a base de repetirlo."""
        ahora = time.monotonic()
        t = self.so_t.setdefault(j.cuenta, {})
        if ahora - t.get(que, -1e9) < segundos:
            return False
        t[que] = ahora
        return True

    def _so_lugar_txt(self, mapa, x, y):
        m = self.mundo["mapas"].get(mapa) or {}
        cerca = min(m.get("lugares") or [], key=lambda l: math.hypot(l["x"] - x, l["y"] - y), default=None)
        if cerca is not None and math.hypot(cerca["x"] - x, cerca["y"] - y) < 80:
            return "%s, %s" % (cerca.get("nombre", ""), m.get("nombre", mapa))
        return str(m.get("nombre", mapa))

    def social_info(self, j):
        """Lo que su juego necesita para enseñarlo todo: los catálogos, qué está encendido, los precios y el suceso."""
        d = self.so_def()
        mc = self.so_st["mercado"]
        return {"notas": self._so_si("notas_jugadores"), "ecos": self._so_si("ecos_caidas"), "lonja": self._so_si("lonja"),
                "boletin": self._so_si("boletin_economico"), "temporada": self._so_si("sucesos_temporada"),
                "aj": {"frases_max": int(d["notas"]["frases_max"]), "por_jugador": int(d["notas"]["por_jugador"]), "caduca_horas": int(d["notas"]["caduca_horas"]),
                       "lonja_por_jugador": int(d["lonja"]["por_jugador"]), "lonja_horas": int(d["lonja"]["caduca_horas"]), "lonja_total_max": int(d["lonja"]["total_max"]),
                       "tope_hora": int(self.cfg.get("lonja_tope_hora", 0) or 0)},
                "frases": [[k, v] for k, v in d["frases"].items()], "causas": [[k, v] for k, v in d["causas"].items()],
                "articulos": list(d["articulos"].values()),
                "productos": [{"id": p["id"], "nombre": p["nombre"], "gancho": p["gancho"]} for p in d["productos"].values()],
                "precios": self._so_precios(), "boletin_partes": mc.get("partes") or [], "boletin_dia": mc.get("dia"),
                "suceso": self._so_suceso_publico()}

    def social_entra(self, j):
        if not self._so_sabe(j):
            return
        self._so_enviar(j, "info", e=self.social_info(j))
        self.encargos_entra(j)
        self._so_entregar(j)

    # ------------------------------------------------------------------ cada segundo
    def social_paso(self, k=0):
        if not hasattr(self, "so_st"):
            return
        self._so_k += 1
        ahora = self.ahora()
        cambio = False
        if self._so_k % 30 == 0:
            cambio = self._so_caducar(ahora) or cambio
            cambio = self.encargos_caducar(ahora) or cambio
        self.so_ecos = [e for e in self.so_ecos if ahora < e["fin"]]
        if self._so_k % 2 == 0:
            self._so_cercania()
        cambio = self._so_temporada_paso(ahora) or cambio
        cambio = self._so_boletin_paso() or cambio
        if self._so_k % 60 == 0:
            for j in list(self.jugadores.values()):
                if self._so_sabe(j):
                    self._so_entregar(j)
        if cambio:
            self._so_guardar()

    def _so_cercania(self):
        """A quien pasa cerca de una nota o de un eco, se le cuenta una vez."""
        d = self.so_def()["notas"]
        notas_si, ecos_si = self._so_si("notas_jugadores"), self._so_si("ecos_caidas")
        if not notas_si and not ecos_si:
            return
        for j in self.jugadores.values():
            if not self._so_sabe(j) or j.mapa is None:
                continue
            oido = self.so_oido.setdefault(j.cuenta, set())
            if notas_si:
                for n in self.so_st["notas"]:
                    clave = "n%s" % n["id"]
                    if n["m"] == j.mapa and clave not in oido and math.hypot(n["x"] - j.x, n["y"] - j.y) <= d["metros_oir"]:
                        oido.add(clave)
                        self._so_enviar(j, "nota", n=self._so_nota_publica(n, j))
            if ecos_si:
                for e in self.so_ecos:
                    clave = "e%s" % e["id"]
                    if e["m"] == j.mapa and clave not in oido and e["c"] != j.cuenta and math.hypot(e["x"] - j.x, e["y"] - j.y) <= d["eco_metros"]:
                        oido.add(clave)
                        self._so_enviar(j, "eco", e=self._so_eco_publico(e))
            if len(oido) > 3000:
                oido.clear()

    def _so_nota_publica(self, n, j=None):
        frases = self.so_def()["frases"]
        return {"id": n["id"], "nombre": n["nombre"], "f": [frases.get(f, "") for f in n["f"] if frases.get(f)], "m": n["m"], "x": round(n["x"], 1), "y": round(n["y"], 1),
                "valor": len(n.get("si") or []) - len(n.get("no") or []), "mia": j is not None and n["c"] == j.cuenta,
                "votada": j is not None and (j.cuenta in (n.get("si") or []) or j.cuenta in (n.get("no") or [])),
                "hace": int(max(0, self.ahora() - n["t"]))}

    def _so_eco_publico(self, e):
        return {"id": e["id"], "nombre": e["nombre"], "causa": self.so_def()["causas"].get(e["causa"], ""), "m": e["m"], "x": round(e["x"], 1), "y": round(e["y"], 1),
                "hace": int(max(0, self.ahora() - e["t"]))}

    def _so_caducar(self, ahora):
        d = self.so_def()
        cambio = False
        antes = len(self.so_st["notas"])
        self.so_st["notas"] = [n for n in self.so_st["notas"] if ahora - n["t"] < d["notas"]["caduca_horas"] * 3600]
        cambio = len(self.so_st["notas"]) != antes
        for e in [e for e in self.so_st["lonja"] if ahora >= e["fin"]]:
            self.so_st["lonja"].remove(e)
            self._so_deber(e["c"], {"que": "dinero", "n": int(e["quedan"]) * int(e["precio"]), "devuelto": 1,
                                    "motivo": es("lo que quedaba en depósito de tu encargo de la lonja, que ha caducado")})
            cambio = True
        return cambio

    # ------------------------------------------------------------------ las notas y los ecos
    def _m_social(self, j, m):
        if not self._so_sabe(j):
            return
        que = m.get("que")
        f = getattr(self, "_so_m_" + que, None) if isinstance(que, str) and que.replace("_", "").isalnum() and len(que) < 30 else None
        if f is not None:
            f(j, m)

    def _so_m_info(self, j, m):
        self._so_enviar(j, "info", e=self.social_info(j))

    def _so_m_nota(self, j, m):
        if not self._so_si("notas_jugadores"):
            return self._so_no(j, es("En este servidor no se dejan notas."))
        d = self.so_def()
        f = m.get("f")
        if not isinstance(f, list) or not f or len(f) > int(d["notas"]["frases_max"]) or any(not isinstance(x, str) or x not in d["frases"] for x in f) or len(set(f)) != len(f):
            return self._so_no(j, es("Esa nota no se entiende: se hace con las frases de la lista."))
        if j.mapa is None:
            return self._so_no(j, es("Aquí no se puede dejar una nota."))
        if not self._so_espera(j, "nota", d["notas"]["segundos_entre"]):
            return self._so_no(j, es("Espera un poco antes de dejar otra nota."))
        mias = [n for n in self.so_st["notas"] if n["c"] == j.cuenta]
        quitada = False
        if len(mias) >= int(d["notas"]["por_jugador"]):            # la más antigua deja sitio
            self.so_st["notas"].remove(min(mias, key=lambda n: n["t"]))
            quitada = True
        if len(self.so_st["notas"]) >= int(d["notas"]["total_max"]):
            self.so_st["notas"].remove(min(self.so_st["notas"], key=lambda n: n["t"]))
        self.so_st["n"] += 1
        n = {"id": self.so_st["n"], "c": j.cuenta, "nombre": j.nombre, "m": j.mapa, "x": float(j.x), "y": float(j.y), "f": list(f), "t": self.ahora(), "si": [], "no": []}
        self.so_st["notas"].append(n)
        self.so_oido.setdefault(j.cuenta, set()).add("n%s" % n["id"])
        self._so_guardar()
        self._so_enviar(j, "nota_dejada", n=self._so_nota_publica(n, j), quitada=quitada)

    def _so_m_valorar(self, j, m):
        n = next((x for x in self.so_st["notas"] if x["id"] == m.get("id")), None)
        if n is None:
            return self._so_no(j, es("Esa nota ya no está."))
        if n["c"] == j.cuenta:
            return self._so_no(j, es("Tus propias notas no las puedes valorar."))
        if j.cuenta in n["si"] or j.cuenta in n["no"]:
            return self._so_no(j, es("Esa nota ya la has valorado."))
        (n["si"] if m.get("util") else n["no"]).append(j.cuenta)
        d = self.so_def()["notas"]
        borrada = len(n["no"]) >= d["votos_borrar"] and len(n["no"]) - len(n["si"]) >= d["saldo_borrar"]
        if borrada:
            self.so_st["notas"].remove(n)
        self._so_guardar()
        self._so_enviar(j, "valorada", id=n["id"], util=bool(m.get("util")), borrada=borrada, valor=len(n["si"]) - len(n["no"]))

    def _so_m_cerca(self, j, m):
        """Lo que hay alrededor: las notas y los ecos más cercanos, para el móvil."""
        d = self.so_def()["notas"]
        if j.mapa is None:
            return self._so_enviar(j, "cerca", notas=[], ecos=[])
        dist = lambda o: math.hypot(o["x"] - j.x, o["y"] - j.y)
        notas = sorted([n for n in self.so_st["notas"] if n["m"] == j.mapa and dist(n) <= d["cerca_metros"]], key=dist)[:int(d["cerca_max"])] if self._so_si("notas_jugadores") else []
        ecos = sorted([e for e in self.so_ecos if e["m"] == j.mapa and dist(e) <= d["cerca_metros"]], key=dist)[:int(d["cerca_max"])] if self._so_si("ecos_caidas") else []
        self._so_enviar(j, "cerca", notas=[self._so_nota_publica(n, j) for n in notas], ecos=[self._so_eco_publico(e) for e in ecos])

    def social_caida(self, j, causa):
        """Ha caído alguien: queda un eco donde estaba, y el fondo mutuo le ayuda (comunidad.py)."""
        self.comunidad_caida(j)
        if not hasattr(self, "so_st") or j is None or j.bot or j.mapa is None or not self._so_si("ecos_caidas"):
            return
        d = self.so_def()
        if causa not in d["causas"]:
            return
        self.so_st["n"] += 1
        self.so_ecos.append({"id": self.so_st["n"], "c": j.cuenta, "nombre": j.nombre, "m": j.mapa, "x": float(j.x), "y": float(j.y), "causa": causa,
                             "t": self.ahora(), "fin": self.ahora() + d["notas"]["eco_minutos"] * 60})
        del self.so_ecos[:-300]

    def _so_m_caida(self, j, m):
        """Su juego cuenta cómo ha caído (de una lista cerrada). Si le ha tumbado otro jugador, eso ya lo sabe el servidor."""
        causa = m.get("causa")
        if not isinstance(causa, str) or causa == "jugador" or causa not in self.so_def()["causas"]:
            return
        if self._so_espera(j, "caida", self.so_def()["notas"]["caida_segundos"]):
            self.social_caida(j, causa)

    # ------------------------------------------------------------------ la lonja de encargos
    def _so_lonja_publica(self, e, j):
        art = self.so_def()["articulos"].get(e["art"]) or {}
        return {"id": e["id"], "nombre": e["nombre"], "art": e["art"], "clase": art.get("clase"), "objeto": art.get("objeto"), "art_nombre": art.get("nombre", e["art"]),
                "n": e["n"], "quedan": e["quedan"], "precio": e["precio"], "queda_seg": int(max(0, e["fin"] - self.ahora())), "mio": e["c"] == j.cuenta}

    def _so_m_lonja(self, j, m):
        if not self._so_si("lonja"):
            return self._so_enviar(j, "lonja", lista=None)
        tope = int(self.so_def()["lonja"]["lista_max"])
        mios = [e for e in self.so_st["lonja"] if e["c"] == j.cuenta]
        otros = sorted([e for e in self.so_st["lonja"] if e["c"] != j.cuenta], key=lambda e: e["fin"])[:tope]
        self._so_enviar(j, "lonja", lista=[self._so_lonja_publica(e, j) for e in mios + otros])

    def _so_m_lonja_crear(self, j, m):
        if not self._so_si("lonja"):
            return self._so_no(j, es("En este servidor no hay lonja de encargos."))
        d = self.so_def()
        art = d["articulos"].get(m.get("art")) if isinstance(m.get("art"), str) else None
        try:
            n, precio = int(m.get("n")), int(m.get("precio"))
        except (TypeError, ValueError):
            return self._so_no(j, es("Ese encargo no se entiende."))
        if art is None:
            return self._so_no(j, es("Eso no se puede pedir en la lonja de este servidor."))
        if not 1 <= n <= art["cantidad_max"]:
            return self._so_no(j, es("De eso se piden de 1 a %d de una vez.") % art["cantidad_max"])
        if not art["precio_min"] <= precio <= art["precio_max"]:
            return self._so_no(j, es("Por cada una se paga de %d a %d euros.") % (art["precio_min"], art["precio_max"]))
        total = n * precio
        if total > d["lonja"]["total_max"]:
            return self._so_no(j, es("Un encargo no puede pasar de %d euros en total.") % int(d["lonja"]["total_max"]))
        if len([e for e in self.so_st["lonja"] if e["c"] == j.cuenta]) >= int(d["lonja"]["por_jugador"]):
            return self._so_no(j, es("Ya tienes %d encargos en la lonja, lo más que admite este servidor.") % int(d["lonja"]["por_jugador"]))
        if j.saldo is None and self._so_si("economia"):
            return self._so_no(j, es("El servidor todavía no sabe cuánto llevas. Prueba otra vez dentro de un momento."))
        if j.dinero < total:
            return self._so_no(j, es("No te llega: hacen falta %d euros y llevas %d.") % (total, j.dinero))
        if not self._so_espera(j, "lonja", d["lonja"]["segundos_entre"]):
            return self._so_no(j, es("Espera un poco antes de dejar otro encargo."))
        if not self._cobrar(j, total, es("depósito de tu encargo en la lonja")):
            return
        self.so_st["n"] += 1
        e = {"id": self.so_st["n"], "c": j.cuenta, "nombre": j.nombre, "art": art["id"], "n": n, "quedan": n, "precio": precio, "t": self.ahora(),
             "fin": self.ahora() + d["lonja"]["caduca_horas"] * 3600}
        self.so_st["lonja"].append(e)
        self._so_guardar()
        self.log(tr("%s deja un encargo en la lonja: %d de %s a %d euros.") % (j.nombre, n, art["id"], precio))
        self._so_enviar(j, "lonja_hecho", e=self._so_lonja_publica(e, j), total=total)

    def _so_m_lonja_cancelar(self, j, m):
        e = next((x for x in self.so_st["lonja"] if x["id"] == m.get("id") and x["c"] == j.cuenta), None)
        if e is None:
            return self._so_no(j, es("Ese encargo tuyo ya no está en la lonja."))
        self.so_st["lonja"].remove(e)
        self._so_deber(j.cuenta, {"que": "dinero", "n": int(e["quedan"]) * int(e["precio"]), "devuelto": 1, "motivo": es("el depósito de un encargo que has anulado")})
        self._so_guardar()
        self._so_enviar(j, "lonja_anulado", id=e["id"])
        self._so_entregar(j)

    def _so_m_lonja_cumplir(self, j, m):
        """Entrega a un encargo. Su juego ya ha quitado lo que entrega: si no vale, se le devuelve."""
        e = next((x for x in self.so_st["lonja"] if x["id"] == m.get("id")), None)
        try:
            n = int(m.get("n"))
        except (TypeError, ValueError):
            n = 0
        art = self.so_def()["articulos"].get(e["art"]) if e is not None else None

        def devolver(motivo):
            if art is not None and 0 < n <= 999:
                self._so_enviar(j, "devuelve", clase=art["clase"], objeto=art["objeto"], n=n, art_nombre=art["nombre"])
            return self._so_no(j, motivo)
        if not self._so_si("lonja"):
            return devolver(es("En este servidor no hay lonja de encargos."))
        if e is None or art is None:
            return devolver(es("Ese encargo ya no está en la lonja: alguien lo ha cumplido o ha caducado."))
        if e["c"] == j.cuenta:
            return devolver(es("Ese encargo es tuyo."))
        if not 1 <= n <= int(e["quedan"]):
            return devolver(es("A ese encargo solo le faltan %d.") % int(e["quedan"]))
        euros = n * int(e["precio"])
        e["quedan"] = int(e["quedan"]) - n
        if e["quedan"] <= 0:
            self.so_st["lonja"].remove(e)
        self._so_deber(e["c"], {"que": "objeto", "clase": art["clase"], "objeto": art["objeto"], "n": n, "art_nombre": art["nombre"], "de": j.nombre})
        self._so_deber(j.cuenta, {"que": "dinero", "n": euros, "motivo": es("lo que te pagan en la lonja por %d %s") % (n, art["nombre"])})
        self._so_guardar()
        self.log(tr("%s cumple en la lonja el encargo de %s: %d de %s por %d euros.") % (j.nombre, e["nombre"], n, art["id"], euros))
        self._so_enviar(j, "lonja_vendido", id=e["id"], n=n, euros=euros, a=e["nombre"], art_nombre=art["nombre"])
        for o in [j] + [o for o in self.jugadores.values() if o.cuenta == e["c"]]:
            if self._so_sabe(o):
                self._so_entregar(o)

    def _so_deber(self, cuenta, cosa):
        """Algo que hay que darle a una cuenta (dinero o lo que pidió): se le entrega cuando esté dentro con un juego que lo entienda."""
        if cosa.get("que") == "dinero" and int(cosa.get("n", 0)) <= 0:
            return
        self.so_st["entregas"].setdefault(str(cuenta), []).append(cosa)

    def _so_entregar(self, j):
        """Le da lo que tiene pendiente. El dinero de la lonja respeta el tope por hora de quien lleva el servidor: lo que
        pase de ahí espera a la hora siguiente. Lo que es suyo (un depósito que vuelve) no espera."""
        if not self._so_sabe(j):
            return
        lista = self.so_st["entregas"].get(str(j.cuenta))
        if not lista:
            return
        tope = int(self.cfg.get("lonja_tope_hora", 0) or 0)
        ahora = self.ahora()
        cobrado = [x for x in self.so_st["cobrado"].get(str(j.cuenta), []) if ahora - float(x[0]) < 3600]
        libre = (tope - sum(int(x[1]) for x in cobrado)) if tope > 0 else None
        quedan = []
        for c in lista:
            if c.get("que") == "objeto":
                self._so_enviar(j, "recibe", clase=c.get("clase"), objeto=c.get("objeto"), n=int(c.get("n", 0)), art_nombre=c.get("art_nombre", ""), de=c.get("de", ""))
                continue
            n = int(c.get("n", 0))
            if n <= 0:
                continue
            if not c.get("devuelto") and libre is not None:
                parte = max(0, min(n, libre))
                if parte <= 0:
                    quedan.append(c)
                    continue
                libre -= parte
                cobrado.append([ahora, parte])
                if parte < n:
                    quedan.append(dict(c, n=n - parte))
                n = parte
            self._so_pagar(j, n, c.get("motivo", ""), 1 if c.get("devuelto") else 0, bool(quedan))
        if quedan:
            self.so_st["entregas"][str(j.cuenta)] = quedan
        else:
            self.so_st["entregas"].pop(str(j.cuenta), None)
        if cobrado:
            self.so_st["cobrado"][str(j.cuenta)] = cobrado[-50:]
        self._so_guardar()

    # ------------------------------------------------------------------ el mercado y el boletín
    def _so_precios(self):
        """El precio de hoy de cada cosa del mercado negro, en tanto por ciento de lo normal, por su gancho."""
        if not self._so_si("boletin_economico"):
            return {}
        out = {}
        for p in self.so_def()["productos"].values():
            f = float(self.so_st["mercado"]["f"].get(p["id"], 100.0))
            out[p["gancho"]] = round(max(p["min_pct"], min(p["max_pct"], f)), 1)
        return out

    def _so_m_venta(self, j, m):
        """Su juego cuenta que ha vendido en el mercado negro. Cuenta, con un tope por jugador y hora."""
        if not self._so_si("boletin_economico"):
            return
        p = next((x for x in self.so_def()["productos"].values() if x["gancho"] == m.get("p")), None)
        try:
            n = max(1, min(5, int(m.get("n", 1))))
        except (TypeError, ValueError):
            return
        if p is None:
            return
        ahora = time.monotonic()
        t = self.so_t.setdefault(j.cuenta, {})
        hechas = [x for x in t.get("ventas", []) if ahora - x < 3600]
        n = min(n, int(self.so_def()["mercado"]["jugador_hora"]) - len(hechas))
        if n <= 0:
            t["ventas"] = hechas
            return
        t["ventas"] = hechas + [ahora] * n
        v = self.so_st["mercado"]["ventas"]
        v[p["id"]] = int(v.get(p["id"], 0)) + n

    def _so_boletin_paso(self):
        if not self._so_si("boletin_economico"):
            return False
        aj = self.so_def()["mercado"]
        mc = self.so_st["mercado"]
        if (self.dia - 1) % 7 != int(aj["dia_boletin"]) or self.reloj < aj["hora_boletin"] * 60 or mc.get("dia") == self.dia:
            return False
        self.social_boletin()
        return True

    def social_boletin(self):
        """Mueve los precios con lo vendido desde el último boletín y lo cuenta por la radio."""
        aj = self.so_def()["mercado"]
        mc = self.so_st["mercado"]
        partes = []
        for p in self.so_def()["productos"].values():
            ventas = int(mc["ventas"].get(p["id"], 0))
            antes = float(mc["f"].get(p["id"], 100.0))
            cambio = aj["paso_pct"] * (p["referencia"] - ventas) / max(1.0, p["referencia"])
            cambio = max(-aj["cambio_max_pct"], min(aj["cambio_max_pct"], cambio))
            ahora = round(max(p["min_pct"], min(p["max_pct"], antes * (1 + cambio / 100.0))), 1)
            mc["f"][p["id"]] = ahora
            pct = abs(_pct((ahora - antes) / antes * 100.0)) if antes else 0
            partes.append({"p": p["id"], "nombre": p["nombre"], "pct": pct, "como": "igual" if pct == 0 else "sube" if ahora > antes else "baja",
                           "ventas": ventas, "precio": _pct(ahora)})
        mc["ventas"] = {}
        mc["dia"] = self.dia
        mc["partes"] = partes
        self._so_guardar()
        self.log(tr("Boletín económico del día %d: %s.") % (self.dia, ", ".join("%s %s %d%%" % (x["p"], x["como"], x["pct"]) for x in partes) or tr("sin productos")))
        precios = self._so_precios()
        texto = self._so_boletin_texto(partes)
        for j in self.jugadores.values():
            if not j.dentro or j.bot:
                continue
            if self._so_sabe(j):
                self._so_enviar(j, "boletin", partes=partes, precios=precios)
            elif texto:
                self._aviso(j, texto, "notificacion")
        return partes

    def _so_boletin_texto(self, partes):
        """El boletín en una frase, para quien juega con una versión que no lo entiende."""
        if not partes:
            return ""
        trozos = []
        for x in partes:
            if x["como"] == "igual":
                trozos.append(es("%s sigue igual") % x["nombre"])
            else:
                trozos.append((es("%s sube un %d por ciento") if x["como"] == "sube" else es("%s baja un %d por ciento")) % (x["nombre"], x["pct"]))
        return es("Boletín económico de la radio pirata: %s.") % "; ".join(trozos)

    def social_fijar_precio(self, ident, pct):
        p = self.so_def()["productos"].get(ident)
        if p is None:
            return False
        self.so_st["mercado"]["f"][ident] = round(max(p["min_pct"], min(p["max_pct"], float(pct))), 1)
        self._so_guardar()
        precios = self._so_precios()
        for j in self.jugadores.values():
            self._so_enviar(j, "precios", precios=precios)
        return True

    # ------------------------------------------------------------------ el director de temporada
    def _so_suceso_publico(self):
        a = self.so_st["temporada"].get("activo")
        if not a or not self._so_si("sucesos_temporada"):
            return None
        s = self.so_def()["sucesos"].get(a["id"])
        if s is None:
            return None
        return {"id": s["id"], "nombre": s["nombre"], "efecto": s["efecto"], "valor": s["valor"], "anuncio": s["anuncio"], "objetivo": s["objetivo"],
                "progreso": int(a.get("progreso", 0)), "queda_seg": int(max(0, a["fin"] - self.ahora())), "mapa": s["mapa"], "trabajos": s["trabajos"],
                "lugar": a.get("lugar"), "ganador": a.get("ganador")}

    def _so_hueco(self, texto, **kw):
        for k, v in kw.items():
            texto = texto.replace("{" + k + "}", str(v))
        return texto

    def social_lanzar(self, ident, minutos=None):
        """Lanza un suceso de la lista. Devuelve un texto para quien administra."""
        if not self._so_si("sucesos_temporada"):
            return tr("Los sucesos de temporada están quitados en la configuración (sucesos_temporada).")
        s = self.so_def()["sucesos"].get(ident)
        if s is None:
            return tr("No hay ningún suceso con ese identificador. Escribe temporada para ver la lista.")
        if self.so_st["temporada"].get("activo"):
            return tr("Ya hay un suceso en marcha. Termínalo antes con temporada parar.")
        try:
            minutos = int(minutos) if minutos else int(s["minutos"])
        except (TypeError, ValueError):
            minutos = int(s["minutos"])
        minutos = max(1, min(10080, minutos))
        a = {"id": s["id"], "inicio": self.ahora(), "fin": self.ahora() + minutos * 60, "progreso": 0, "aportes": {}, "lugar": None, "ganador": None}
        if s["efecto"] == "botin":
            cand = []
            for mid, mp in self.mundo["mapas"].items():
                if s["mapa"] and mid != s["mapa"]:
                    continue
                cand += [dict(l, m=mid) for l in mp.get("lugares") or [] if l.get("tipo") in s["lugares_tipo"]]
            if not cand:
                cand = [dict(l, m=mid) for mid, mp in self.mundo["mapas"].items() for l in mp.get("lugares") or [] if mp.get("tipo") != "mar"][:200]
            if not cand:
                return tr("El mundo de este servidor no tiene ningún sitio donde dejar el cargamento.")
            l = random.choice(cand)
            a["lugar"] = {"id": l["id"], "nombre": l.get("nombre", l["id"]), "m": l["m"], "x": float(l["x"]), "y": float(l["y"])}
        self.so_st["temporada"]["activo"] = a
        self._so_guardar()
        lugar = a["lugar"]["nombre"] if a["lugar"] else ""
        texto = self._so_hueco(s["anuncio"], lugar=lugar, minutos=minutos)
        self.log(tr("Empieza el suceso de temporada «%s», durante %d minutos.") % (s["nombre"], minutos))
        pub = self._so_suceso_publico()
        for j in self.jugadores.values():
            if not j.dentro or j.bot:
                continue
            if self._so_sabe(j):
                self._so_enviar(j, "suceso", fase="empieza", s=pub, texto=s["anuncio"], lugar=lugar)
            elif texto:
                self._aviso(j, es("Radio pirata: %s") % texto, "notificacion")
        return tr("Suceso «%s» en marcha durante %d minutos.") % (s["nombre"], minutos)

    def social_terminar(self, motivo="fin"):
        a = self.so_st["temporada"].get("activo")
        if not a:
            return tr("No hay ningún suceso en marcha.")
        s = self.so_def()["sucesos"].get(a["id"]) or {"nombre": a["id"], "objetivo": 1, "fin_bien": "", "fin_mal": ""}
        bien = int(a.get("progreso", 0)) >= int(s["objetivo"])
        plantilla = s["fin_bien"] if bien else s["fin_mal"]
        datos = {"n": int(a.get("progreso", 0)), "objetivo": int(s["objetivo"]), "jugador": a.get("ganador") or ""}
        texto = self._so_hueco(plantilla, **datos)
        self.so_st["temporada"]["activo"] = None
        hist = self.so_st["temporada"]["historial"]
        hist.append({"id": a["id"], "nombre": s["nombre"], "bien": bien, "progreso": datos["n"], "ganador": datos["jugador"], "dia": self.dia, "t": self.ahora()})
        del hist[:-int(self.so_def()["temporada"]["historial"])]
        self._so_guardar()
        self.log(tr("Acaba el suceso de temporada «%s»: %s.") % (s["nombre"], tr("sale bien") if bien else tr("sale mal")))
        for j in self.jugadores.values():
            if not j.dentro or j.bot:
                continue
            if self._so_sabe(j):
                self._so_enviar(j, "suceso", fase="acaba", s=None, texto=plantilla, datos=datos, bien=bien, nombre=s["nombre"])
            elif texto:
                self._aviso(j, es("Radio pirata: %s") % texto, "notificacion")
        return tr("Suceso «%s» terminado.") % s["nombre"]

    def social_programar(self, ident, hora, minutos=None):
        """Lo deja programado para la próxima vez que el reloj de quien lleva el servidor marque esa hora (HH:MM)."""
        if ident not in self.so_def()["sucesos"]:
            return tr("No hay ningún suceso con ese identificador. Escribe temporada para ver la lista.")
        try:
            h, mi = (int(x) for x in str(hora).replace(".", ":").split(":", 1))
        except (ValueError, TypeError):
            return tr("La hora se escribe así: 21:30.")
        if not (0 <= h <= 23 and 0 <= mi <= 59):                # sin assert: el servidor compilado se lo saltaría
            return tr("La hora se escribe así: 21:30.")
        ahora = self.ahora()
        lt = time.localtime(ahora)
        cuando = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, h, mi, 0, 0, 0, -1))
        if cuando <= ahora:
            cuando += 86400
        try:
            minutos = int(minutos) if minutos else None
        except (TypeError, ValueError):
            minutos = None
        self.so_st["temporada"]["programados"].append({"id": ident, "cuando": cuando, "minutos": minutos})
        self.so_st["temporada"]["programados"].sort(key=lambda x: x["cuando"])
        self._so_guardar()
        return tr("Suceso «%s» programado para las %02d:%02d.") % (self.so_def()["sucesos"][ident]["nombre"], h, mi)

    def _so_temporada_paso(self, ahora):
        st = self.so_st["temporada"]
        a = st.get("activo")
        if a and (ahora >= a["fin"] or not self._so_si("sucesos_temporada")):
            self.social_terminar()
            return True
        if not st.get("activo") and st["programados"] and st["programados"][0]["cuando"] <= ahora and self._so_si("sucesos_temporada"):
            p = st["programados"].pop(0)
            self.log(self.social_lanzar(p["id"], p.get("minutos")))
            return True
        return False

    def _so_activo(self, efecto):
        """El suceso en marcha y su definición, si es de ese efecto."""
        a = self.so_st["temporada"].get("activo") if hasattr(self, "so_st") else None
        if not a or not self._so_si("sucesos_temporada"):
            return None, None
        s = self.so_def()["sucesos"].get(a["id"])
        if s is None or s["efecto"] != efecto:
            return None, None
        return a, s

    def social_delito(self, j, n):
        """Un delito durante un cerco cuenta más para la búsqueda, y suma al resultado del suceso."""
        a, s = self._so_activo("busqueda")
        if a is None or (s["mapa"] and j.mapa != s["mapa"]):
            return n
        if self._so_espera(j, "delito", 10):             # cada jugador suma al resultado como mucho una vez cada diez segundos
            a["progreso"] = int(a.get("progreso", 0)) + 1
        return n * s["valor"] / 100.0

    def _so_m_interceptar(self, j, m):
        a, s = self._so_activo("botin")
        if a is None or not a.get("lugar"):
            return self._so_no(j, es("Ahora no hay ningún cargamento que interceptar."))
        if a.get("ganador"):
            return self._so_no(j, es("El cargamento ya lo ha interceptado otro."))
        l = a["lugar"]
        if j.mapa != l["m"] or math.hypot(j.x - l["x"], j.y - l["y"]) > self.so_def()["temporada"]["metros_botin"]:
            return self._so_no(j, es("El cargamento no está aquí: está en %s.") % l["nombre"])
        a["ganador"], a["progreso"] = j.nombre, 1
        valor = int(s["valor"])
        self.log(tr("%s intercepta el cargamento del suceso de temporada y cobra %d euros.") % (j.nombre, valor))
        if valor > 0:
            self._enviar(j, {"t": "social_paga", "n": valor, "motivo": es("el cargamento que has interceptado"), "devuelto": 0})
        self.social_terminar()

    def _so_m_aporte(self, j, m):
        """Un trabajo hecho durante una fiesta: el servidor paga la prima, con sus topes."""
        a, s = self._so_activo("prima")
        if a is None or m.get("trabajo") not in s["trabajos"]:
            return
        try:
            n = max(0, min(int(s["aporte_max"]), int(m.get("n", 0))))
        except (TypeError, ValueError):
            return
        if n <= 0 or not self._so_espera(j, "aporte", self.so_def()["temporada"]["segundos_aporte"]):
            return
        ya = int(a["aportes"].get(str(j.cuenta), 0))
        prima = min(int(n * s["valor"] / 100.0), int(s["jugador_max"]) - ya)
        a["progreso"] = int(a.get("progreso", 0)) + 1
        if prima > 0:
            a["aportes"][str(j.cuenta)] = ya + prima
            self._enviar(j, {"t": "social_paga", "n": prima, "motivo": es("la prima de la fiesta por tu trabajo"), "devuelto": 0})

    # ------------------------------------------------------------------ para quien administra
    def social_panel(self):
        """Lo que enseña el panel: el estado, la lista de sucesos, las notas y los precios."""
        d = self.so_def()
        st = self.so_st["temporada"]
        sucesos = [{"id": s["id"], "nombre": s["nombre"], "efecto": s["efecto"], "minutos": s["minutos"]} for s in d["sucesos"].values()]
        notas = [{"id": n["id"], "nombre": n["nombre"], "texto": ". ".join(d["frases"].get(f, f) for f in n["f"]), "lugar": self._so_lugar_txt(n["m"], n["x"], n["y"]),
                  "valor": len(n["si"]) - len(n["no"])} for n in sorted(self.so_st["notas"], key=lambda n: -n["t"])]
        productos = [{"id": p["id"], "nombre": p["nombre"], "pct": _pct(float(self.so_st["mercado"]["f"].get(p["id"], 100.0))),
                      "ventas": int(self.so_st["mercado"]["ventas"].get(p["id"], 0))} for p in d["productos"].values()]
        return {"estado": self.social_estado_txt(), "sucesos": sucesos, "notas": notas, "productos": productos,
                "programados": [{"id": p["id"], "cuando": p["cuando"]} for p in st["programados"]]}

    def social_estado_txt(self):
        st = self.so_st["temporada"]
        a = st.get("activo")
        d = self.so_def()
        lineas = []
        if a:
            s = d["sucesos"].get(a["id"]) or {"nombre": a["id"], "objetivo": 1}
            lineas.append(tr("En marcha: %s. Quedan %d minutos. Lleva %d de %d.") % (s["nombre"], int(max(0, a["fin"] - self.ahora())) // 60 + 1,
                                                                                       int(a.get("progreso", 0)), int(s["objetivo"])))
        else:
            lineas.append(tr("No hay ningún suceso en marcha."))
        for p in st["programados"]:
            lineas.append(tr("Programado: %s a las %s.") % ((d["sucesos"].get(p["id"]) or {}).get("nombre", p["id"]), time.strftime("%H:%M", time.localtime(p["cuando"]))))
        for h in st["historial"][-3:]:
            lineas.append(tr("Acabó: %s, %s.") % (h["nombre"], tr("salió bien") if h["bien"] else tr("salió mal")))
        lineas.append(tr("Notas de los jugadores: %d. Encargos en la lonja: %d.") % (len(self.so_st["notas"]), len(self.so_st["lonja"])))
        if self._so_si("boletin_economico"):
            lineas.append(tr("Precios del mercado negro: ") + ", ".join("%s %d%%" % (p["nombre"], _pct(float(self.so_st["mercado"]["f"].get(p["id"], 100.0))))
                                                                         for p in d["productos"].values()) + ".")
        else:
            lineas.append(tr("El boletín económico está quitado."))
        if not self._so_si("sucesos_temporada"):
            lineas.append(tr("Los sucesos de temporada están quitados en la configuración."))
        return "\n".join(lineas)

    def social_borrar_notas(self, que):
        """Borra una nota por su número, todas, o las de un jugador. Devuelve cuántas."""
        antes = len(self.so_st["notas"])
        q = str(que or "").strip()
        if q.lower() in ("todas", "all"):
            self.so_st["notas"] = []
        elif q.isdigit():
            self.so_st["notas"] = [n for n in self.so_st["notas"] if n["id"] != int(q)]
        else:
            self.so_st["notas"] = [n for n in self.so_st["notas"] if n["nombre"].lower() != q.lower()]
        n = antes - len(self.so_st["notas"])
        if n:
            self._so_guardar()
        return n

    def orden_social(self, que, resto):
        """Las órdenes notas, mercado y temporada. Devuelve el texto de la respuesta."""
        partes = resto.split()
        sub = partes[0].lower() if partes else ""
        if que == "notas":
            if sub in ("borrar", "delete"):
                if len(partes) < 2:
                    return tr("Detrás de notas borrar va el número de la nota, todas, o el nombre de un jugador.")
                n = self.social_borrar_notas(" ".join(partes[1:]))
                return tr("Notas borradas: %d.") % n
            d = self.so_def()["frases"]
            notas = sorted(self.so_st["notas"], key=lambda n: -n["t"])[:20]
            if not notas:
                return tr("No hay ninguna nota de los jugadores.")
            return (tr("Hay %d notas. ") % len(self.so_st["notas"])) + "; ".join(
                tr("número %d, de %s en %s: %s (%+d)") % (n["id"], n["nombre"], self._so_lugar_txt(n["m"], n["x"], n["y"]), ". ".join(d.get(f, f) for f in n["f"]),
                                                          len(n["si"]) - len(n["no"])) for n in notas) + "."
        if que == "mercado":
            if sub in ("boletin", "boletín", "bulletin"):
                partes_b = self.social_boletin()
                return self._so_boletin_texto(partes_b) or tr("No hay productos en el mercado.")
            if sub and len(partes) >= 2:
                try:
                    pct = float(partes[1].replace(",", "."))
                except ValueError:
                    return tr("Escribe mercado, el producto y su precio en tanto por ciento: mercado coches_robados 90.")
                return tr("Precio cambiado.") if self.social_fijar_precio(partes[0], pct) else tr("No hay ningún producto con ese identificador.")
            prods = self.so_def()["productos"].values()
            return tr("Precios del mercado negro: ") + ", ".join("%s (%s) %d%%, %d ventas desde el último boletín" % (
                p["nombre"], p["id"], _pct(float(self.so_st["mercado"]["f"].get(p["id"], 100.0))), int(self.so_st["mercado"]["ventas"].get(p["id"], 0))) for p in prods) + "."
        # temporada
        if sub in ("lanzar", "launch", "start"):
            if len(partes) < 2:
                return tr("Detrás de temporada lanzar va el identificador del suceso y, si quieres, los minutos.")
            return self.social_lanzar(partes[1], partes[2] if len(partes) > 2 else None)
        if sub in ("programar", "schedule"):
            if len(partes) < 3:
                return tr("Se escribe así: temporada programar identificador 21:30, y si quieres los minutos detrás.")
            return self.social_programar(partes[1], partes[2], partes[3] if len(partes) > 3 else None)
        if sub in ("parar", "stop", "terminar"):
            return self.social_terminar()
        if sub in ("quitar", "unschedule"):
            if not self.so_st["temporada"]["programados"]:
                return tr("No hay ningún suceso programado.")
            self.so_st["temporada"]["programados"] = []
            self._so_guardar()
            return tr("Sucesos programados anulados.")
        lista = "; ".join("%s (%s, %d minutos)" % (s["id"], s["nombre"], s["minutos"]) for s in self.so_def()["sucesos"].values())
        return self.social_estado_txt().replace("\n", " ") + " " + tr("Sucesos: ") + (lista or tr("ninguno")) + "."
