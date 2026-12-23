"""La comunidad de un servidor (1.8.6, issue 145): lo que los jugadores hacen juntos, arbitrado por el servidor.

- Alianzas: un jugador funda una con un nombre de la lista del servidor y otros se unen; se ve quién está.
- La prensa de los jugadores: titulares hechos con frases de plantilla (nada de texto libre), que el servidor cuenta a
  todos y guarda los últimos.
- El fondo mutuo: los jugadores aportan a un fondo común; quien cae recibe una ayuda de él, con un tope.
- Padrinos: un jugador veterano se ofrece; uno nuevo le pide padrino y, al emparejarse, los dos cobran una ayuda.
- Contratos con depósito: uno ofrece a otro jugador un dinero por un encargo de la lista; el servidor lo guarda en depósito.
  Cuando quien encarga lo da por hecho, se paga; si lo anula antes de que se acepte, vuelve. Desde la 1.8.9 los lleva
  encargos.py, con sus plazos, junto a los encargos para cualquiera; aquí queda el mensaje de siempre.
- Subastas: alguien subasta un artículo de la lonja; los demás pujan con depósito (al que superan se le devuelve). Al
  cerrar, el artículo va a quien más pujó y el dinero a quien subastó.
- Las normas del servidor: quien lo lleva escribe sus normas (opción normas_servidor) y se leen al entrar.
- El registro de administración: cada orden de quien administra queda apuntada con la hora (lo hace nucleo con
  registrar_admin).

Todo pasa por los mensajes «social» de siempre (que: cm_...), así que un juego anterior no ve nada. El estado va dentro
del de la calle (so_st["comunidad"]) y se guarda con él. Opción comunidad_jugadores (si o no). Solo la biblioteca de serie.
"""
import time

from .idioma import es, tr

NOMBRES_ALIANZA = ("Los del Muelle", "La Marisma", "Faro Norte", "Barrio Viejo Unido", "Las Gaviotas", "Los de Monteferro", "Cala Brava", "Puerto Libre")
TITULARES = ("%s abre un negocio nuevo en el centro", "%s busca socios para un golpe limpio", "%s pide calma en las calles", "%s gana una carrera ilegal en el puerto",
             "%s dona dinero a las víctimas del temporal", "%s denuncia a la policía por abusos")
AJ = {"alianza_max": 12, "prensa_guardadas": 20, "fondo_ayuda": 500, "padrino_ayuda": 1000, "subasta_horas": 2, "puja_min": 50}


class Comunidad:
    """Mixin del servidor."""

    def _cm(self):
        st = self.so_st.get("comunidad")
        if not isinstance(st, dict):
            guardado = (self.alm.meta("social", None) or {}).get("comunidad") if isinstance(self.alm.meta("social", None), dict) else None
            st = self.so_st["comunidad"] = guardado if isinstance(guardado, dict) else {}
        for k, v in (("alianzas", {}), ("prensa", []), ("fondo", 0), ("padrinos", []), ("ahijados", {}), ("contratos", []), ("subastas", []), ("n", 0), ("admin", [])):
            st.setdefault(k, v if not isinstance(v, (dict, list)) else type(v)())
        return st

    def _cm_si(self):
        return self._so_si("comunidad_jugadores")

    def _cm_id(self):
        st = self._cm()
        st["n"] = int(st["n"]) + 1
        return st["n"]

    def comunidad_info(self, j):
        st = self._cm()
        return {"si": self._cm_si(), "normas": str(self.cfg.get("normas_servidor", "") or "")[:600], "nombres": list(NOMBRES_ALIANZA), "titulares": list(TITULARES),
                "encargos": [t[1] for t in self.encargos_def()["tipos"]], "fondo": int(st["fondo"]),
                "alianzas": [{"id": k, "nombre": a["nombre"], "miembros": list(a["miembros"].values())} for k, a in st["alianzas"].items()],
                "prensa": st["prensa"][-AJ["prensa_guardadas"]:],
                "contratos": self.encargos_como_contratos(j),
                "subastas": [dict(s, pujas=None) for s in st["subastas"]]}

    def _cm_enviar(self, j, **mas):
        self._so_enviar(j, "cm", e=dict(self.comunidad_info(j), **mas))

    def _so_m_cm(self, j, m):
        if not self._cm_si():
            return self._so_no(j, es("En este servidor no hay comunidad de jugadores."))
        self._cm_enviar(j)

    # ------------------------------------------------------------------ alianzas
    def _so_m_cm_alianza(self, j, m):
        if not self._cm_si():
            return
        st = self._cm()
        for a in st["alianzas"].values():
            a["miembros"].pop(str(j.cuenta), None)
        if m.get("accion") == "fundar":
            nombre = m.get("nombre")
            if nombre not in NOMBRES_ALIANZA or any(a["nombre"] == nombre for a in st["alianzas"].values()):
                return self._so_no(j, es("Ese nombre no está libre."))
            st["alianzas"][str(self._cm_id())] = {"nombre": nombre, "miembros": {str(j.cuenta): j.nombre}}
        elif m.get("accion") == "unirse":
            a = st["alianzas"].get(str(m.get("id")))
            if a is None or len(a["miembros"]) >= AJ["alianza_max"]:
                return self._so_no(j, es("No te puedes unir a esa alianza."))
            a["miembros"][str(j.cuenta)] = j.nombre
        st["alianzas"] = {k: a for k, a in st["alianzas"].items() if a["miembros"]}
        self._so_guardar()
        self._cm_enviar(j)

    # ------------------------------------------------------------------ la prensa
    def _so_m_cm_prensa(self, j, m):
        if not self._cm_si() or not self._so_espera(j, "prensa", 600):
            return self._so_no(j, es("Espera un poco antes de publicar otra noticia."))
        try:
            t = TITULARES[int(m.get("i"))] % j.nombre
        except (TypeError, ValueError, IndexError):
            return
        st = self._cm()
        st["prensa"] = (st["prensa"] + [t])[-AJ["prensa_guardadas"]:]
        self._so_guardar()
        for o in list(getattr(self, "jugadores", {}).values()):
            self._so_enviar(o, "cm_noticia", titular=t)

    # ------------------------------------------------------------------ el fondo mutuo
    def _so_m_cm_fondo(self, j, m):
        try:
            n = int(m.get("n"))
        except (TypeError, ValueError):
            return
        if not self._cm_si() or not 1 <= n <= 100000 or not self._cobrar(j, n, es("tu aporte al fondo mutuo")):
            return
        st = self._cm()
        st["fondo"] = int(st["fondo"]) + n
        self._so_guardar()
        self._cm_enviar(j)

    def comunidad_caida(self, j):
        """social_caida: quien cae recibe una ayuda del fondo, si hay."""
        if not hasattr(self, "so_st") or j is None or getattr(j, "bot", False) or not self._cm_si():
            return
        st = self._cm()
        n = min(int(st["fondo"]), AJ["fondo_ayuda"])
        if n > 0 and j.cuenta is not None:
            st["fondo"] = int(st["fondo"]) - n
            self._so_deber(j.cuenta, {"que": "dinero", "n": n, "devuelto": 1, "motivo": es("la ayuda del fondo mutuo de los jugadores")})
            self._so_entregar(j)

    # ------------------------------------------------------------------ padrinos
    def _so_m_cm_padrino(self, j, m):
        if not self._cm_si():
            return
        st = self._cm()
        c = str(j.cuenta)
        if m.get("accion") == "ofrecer":
            if c not in st["padrinos"]:
                st["padrinos"].append(c)
        elif m.get("accion") == "pedir" and c not in st["ahijados"]:
            libres = [x for x in st["padrinos"] if x != c]
            if not libres:
                return self._so_no(j, es("Ahora no hay ningún padrino libre."))
            padrino = libres[0]
            st["padrinos"].remove(padrino)
            st["ahijados"][c] = padrino
            for cuenta in (c, padrino):
                self._so_deber(cuenta, {"que": "dinero", "n": AJ["padrino_ayuda"], "devuelto": 1, "motivo": es("la ayuda de padrinos del servidor")})
            self._so_entregar(j)
        self._so_guardar()
        self._cm_enviar(j)

    # ------------------------------------------------------------------ contratos con depósito
    def _so_m_cm_contrato(self, j, m):
        if not self._cm_si():
            return
        self.encargo_contrato(j, m)                             # desde la 1.8.9, son encargos entre jugadores (encargos.py)
        self._cm_enviar(j)

    # ------------------------------------------------------------------ subastas
    def _so_m_cm_subasta(self, j, m):
        if not self._cm_si():
            return
        st = self._cm()
        if m.get("accion") == "abrir":
            art = self.so_def()["articulos"].get(m.get("art")) if isinstance(m.get("art"), str) else None
            if art is None:
                return self._so_no(j, es("Eso no se puede subastar en este servidor."))
            st["subastas"].append({"id": self._cm_id(), "c": j.cuenta, "nombre": j.nombre, "art": art["id"], "art_nombre": art["nombre"], "clase": art["clase"],
                                   "objeto": art["objeto"], "puja": AJ["puja_min"], "quien": None, "quien_n": "", "fin": self.ahora() + AJ["subasta_horas"] * 3600})
        elif m.get("accion") == "pujar":
            s = next((x for x in st["subastas"] if x["id"] == m.get("id")), None)
            try:
                n = int(m.get("n"))
            except (TypeError, ValueError):
                return
            if s is None or s["c"] == j.cuenta or n <= int(s["puja"]):
                return self._so_no(j, es("La puja tiene que superar la que hay."))
            if not self._cobrar(j, n, es("tu puja en una subasta")):
                return
            if s["quien"] is not None:
                self._so_deber(s["quien"], {"que": "dinero", "n": int(s["puja"]), "devuelto": 1, "motivo": es("tu puja superada en una subasta")})
            s["puja"], s["quien"], s["quien_n"] = n, j.cuenta, j.nombre
        self._so_guardar()
        self._cm_enviar(j)

    def comunidad_paso(self):
        """Cada rato: las subastas que cierran."""
        if not hasattr(self, "so_st"):
            return
        st = self._cm()
        ahora = self.ahora()
        cerradas = [s for s in st["subastas"] if s["fin"] <= ahora]
        for s in cerradas:
            st["subastas"].remove(s)
            if s["quien"] is not None:
                self._so_deber(s["quien"], {"que": "objeto", "clase": s["clase"], "objeto": s["objeto"], "n": 1, "art_nombre": s["art_nombre"], "de": s["nombre"]})
                self._so_deber(s["c"], {"que": "dinero", "n": int(s["puja"]), "motivo": es("tu subasta")})
            else:
                self._so_deber(s["c"], {"que": "objeto", "clase": s["clase"], "objeto": s["objeto"], "n": 1, "art_nombre": s["art_nombre"], "de": ""})
        if cerradas:
            self._so_guardar()

    # ------------------------------------------------------------------ el registro de administración
    def registrar_admin(self, quien, orden):
        st = self._cm() if hasattr(self, "so_st") else None
        if st is None:
            return
        st["admin"] = (st["admin"] + [[time.strftime("%Y-%m-%d %H:%M"), str(quien)[:40], str(orden)[:200]]])[-500:]
        self.log(tr("Registro de administración: %s, %s") % (quien, orden))
