"""Los encargos entre jugadores (desde la 1.8.9), sobre la lonja: un jugador encarga algo que hay que hacer y paga por ello.

En la lonja se piden objetos; aquí, cosas que hacer en la calle: llevar un paquete, vigilar un local, conducir en un golpe.
Eso el servidor no lo puede comprobar, así que lo que hace es guardar el dinero y los plazos:

1. Quien encarga elige qué, de una lista (nada de texto libre), y cuánto paga. El servidor le cobra la paga al momento y la
   guarda en depósito. Puede dejarlo para cualquiera o para un jugador que esté dentro. Mientras nadie lo acepte lo puede
   retirar y se le devuelve entero; si nadie lo acepta a tiempo, también.
2. Quien lo acepta tiene un plazo para hacerlo. Mientras tanto quien paga no lo puede retirar. Si no lo hace a tiempo, el
   depósito vuelve entero; si lo deja, queda libre otra vez.
3. Cuando dice que está hecho, quien paga lo confirma y el servidor paga; o dice que no lo está, y vuelve a la calle con
   plazo nuevo. A la segunda vez que dice que no, se cierra y se le devuelve.
4. Si quien paga no contesta en su plazo, se resuelve como diga la opción encargos_sin_respuesta: se paga, se devuelve o a
   medias. Lo que valga ese día se apunta al aceptarlo y se dice a los dos: cambiar la opción no cambia un trato ya hecho.
   Lo que el servidor haya estado parado no cuenta para ningún plazo.

Cada cual ve cómo cumple el otro: cuántos ha pagado y cuántos ha rechazado, cuántos ha hecho y cuántos ha dejado a medias.

El dinero. Cada paso saca el encargo de su sitio y apunta lo que se debe en el mismo guardado, así que un mensaje repetido,
una reconexión o un reinicio no pagan dos veces. Y cada pago a un juego que sabe de esto lleva su número: se queda apuntado
hasta que llega un personaje guardado que dice que lo ha cobrado, y en ese mismo guardado entra en su saldo. Si la conexión
se corta por medio, se vuelve a mandar, y el juego no lo cobra otra vez. Un juego trucado que diga lo contrario no gana nada:
el servidor solo suma a su saldo los pagos que tiene apuntados, y cada uno una vez.

Los «contratos con depósito» de la comunidad (1.8.6) son desde ahora estos mismos encargos, para un jugador concreto: un
juego anterior los ve y los maneja como siempre.
"""
import secrets
import time

from .idioma import es, tr
from .social import MAX_CATALOGO, _general, _texto

SABE_ENCARGOS = "encargos_jugadores"
# número: (de serie, mínimo, máximo); los mismos que juego/encargos_red.py y data/datos/servidor_social.json
AJ_ENCARGOS = {"por_jugador": (3, 1, 20), "aceptados_max": (2, 1, 20), "paga_min": (100, 1, 10 ** 6), "paga_max": (50000, 1, 10 ** 7), "caduca_horas": (48, 1, 720),
               "hacer_horas": (24, 1, 720), "respuesta_horas": (72, 1, 720), "minutos_minimos": (3, 0, 1440), "rechazos_max": (2, 1, 10), "segundos_entre": (10, 0, 600),
               "lista_max": (40, 5, 200)}
# Los cinco primeros son los de los contratos de la 1.8.6, en su orden: un juego de entonces los pide por su número.
TIPOS_SERIE = (("paquete", es("llevar un paquete")), ("vigilar", es("vigilar un local")), ("conducir", es("conducir en un golpe")), ("entrega", es("cubrir una entrega")),
               ("guardaespaldas", es("hacer de guardaespaldas")))
ABIERTO, ACEPTADO, HECHO = "abierto", "aceptado", "hecho"
SIN_RESPUESTA = ("paga", "devuelve", "mitad")
# Lo que ha pasado estando fuera y se cuenta al volver. Lo que espera una respuesta (hecho) se recuerda siempre al entrar.
SE_GUARDAN = ("aceptado", "dejado", "rechazado", "vencido", "cerrado", "caducado")
MAX_AVISOS = 10
PARADO_MIN = 600                       # si el servidor ha estado más de esto parado, los plazos se alargan lo mismo


class Encargos:
    """Mixin del servidor."""

    # ------------------------------------------------------------------ lo guardado y los ajustes
    def encargos_iniciar(self, st):
        """Desde social_iniciar, con lo guardado. Pasa los contratos de la 1.8.6 a encargos y alarga los plazos lo que haya
        estado parado el servidor."""
        ahora = self.ahora()
        so = self.so_st
        so["encargos"] = [x for x in st.get("encargos") or [] if isinstance(x, dict)]
        for clave in ("encargos_rep", "encargos_avisos", "pagos"):
            so[clave] = dict(st.get(clave) or {})
        parado = ahora - float(st.get("encargos_vivo") or ahora)
        if parado > PARADO_MIN:
            for e in so["encargos"]:
                e["fin"] = float(e["fin"]) + parado
        so["encargos_vivo"] = ahora
        cm = self._cm()                                         # la comunidad, leída ya: va en el mismo guardado
        d = self.encargos_def()
        for c in cm["contratos"]:
            try:
                e = self._en_nuevo(c["de"], c["de_n"], int(c["n"]), str(c["que"]), "", (c["para"], c["para_n"]))
                if c.get("estado") == "aceptado":
                    self._en_aceptar(e, c["para"], c["para_n"], d)
                so["encargos"].append(e)
            except (KeyError, TypeError, ValueError):
                self.log(tr("Un contrato guardado no se entiende y no se puede pasar a encargo: %s") % (c,))
        cm["contratos"] = []

    def encargos_def(self):
        d = getattr(self, "_en_def", None)
        if d is None or getattr(self, "_en_de", None) is not self.mundo:
            s = self.mundo.get("social") if isinstance(self.mundo, dict) else None
            s = s if isinstance(s, dict) else {}
            d = _general(s, "encargos", AJ_ENCARGOS)
            d["paga_max"] = max(d["paga_min"], d["paga_max"])
            tipos = [[str(x[0])[:40], _texto(x[1], 80)] for x in (s.get("tipos_encargo") or [])[:MAX_CATALOGO]
                     if isinstance(x, (list, tuple)) and len(x) == 2 and _texto(x[1], 80)]
            d["tipos"] = tipos or [list(x) for x in TIPOS_SERIE]
            self._en_def, self._en_de = d, self.mundo
        return d

    def _en_si(self):
        return self._so_si("encargos_jugadores")

    def _en_sabe(self, j):
        return self._so_sabe(j) and SABE_ENCARGOS in j.sabe

    def _en_sin_respuesta(self):
        v = str(self.cfg.get("encargos_sin_respuesta", "paga")).strip().lower()
        return v if v in SIN_RESPUESTA else "paga"

    def _en_nuevo(self, de, de_n, n, que, donde, para=None):
        self.so_st["n"] += 1
        ahora = self.ahora()
        return {"id": self.so_st["n"], "de": de, "de_n": de_n, "para": para[0] if para else None, "para_n": para[1] if para else "", "quien": None, "quien_n": "",
                "que": que, "donde": donde, "n": n, "estado": ABIERTO, "t": ahora, "fin": ahora + self.encargos_def()["caduca_horas"] * 3600, "t_acep": 0, "rechazos": 0,
                "sin": self._en_sin_respuesta()}

    def _en_rep(self, cuenta, **suma):
        r = self.so_st["encargos_rep"].setdefault(str(cuenta), {"pagados": 0, "negados": 0, "cumplidos": 0, "fallados": 0})
        for k, n in suma.items():
            r[k] = int(r.get(k, 0)) + n
        return r

    def _en_publico(self, e, j):
        ahora = self.ahora()
        rep = self.so_st["encargos_rep"]
        d = self.encargos_def()
        return {"id": e["id"], "que": e["que"], "donde": e["donde"], "n": e["n"], "estado": e["estado"], "de": e["de_n"], "para": e["para_n"], "quien": e["quien_n"],
                "mio": e["de"] == j.cuenta, "lo_hago": e["quien"] == j.cuenta, "para_mi": e["para"] == j.cuenta, "queda_seg": int(max(0, e["fin"] - ahora)), "sin": e["sin"],
                "falta_seg": int(max(0, e["t_acep"] + d["minutos_minimos"] * 60 - ahora)) if e["estado"] == ACEPTADO else 0,
                "rechazos": e["rechazos"], "ultimo_no": e["rechazos"] + 1 >= int(d["rechazos_max"]),
                "rep_de": rep.get(str(e["de"])) or {}, "rep_quien": (rep.get(str(e["quien"])) or {}) if e["quien"] is not None else {}}

    def _en_avisar(self, cuenta, fase, e, **mas):
        """Le cuenta lo que ha pasado: ahora si está dentro con un juego que lo entiende, y si no, al volver."""
        j = next((o for o in self.jugadores.values() if o.cuenta == cuenta and o.dentro and not o.bot), None)
        if self._en_sabe(j):
            return self._so_enviar(j, "encargo", fase=fase, e=dict(self._en_publico(e, j), **mas))
        if j is not None and fase == "hecho":                   # un juego anterior: que sepa que tiene que confirmarlo
            self._aviso(j, es("%s dice que ya ha hecho tu encargo. Confírmalo en Contratos, en la comunidad del servidor.") % e["quien_n"], "notificacion")
        if fase in SE_GUARDAN:
            lista = self.so_st["encargos_avisos"].setdefault(str(cuenta), [])
            lista.append({"fase": fase, "e": {"que": e["que"], "de": e["de_n"], "quien": e["quien_n"], "n": e["n"], "sin": e["sin"], **mas}})
            del lista[:-MAX_AVISOS]

    def _en_entregar(self, *cuentas):
        for o in list(self.jugadores.values()):
            if o.cuenta in cuentas and self._so_sabe(o):
                self._so_entregar(o)

    # ------------------------------------------------------------------ entrar, ver y dejar uno
    def encargos_entra(self, j):
        """Al entrar: lo que pasó mientras no estaba, lo que espera su respuesta y los pagos que no llegó a decir que cobró."""
        c = str(j.cuenta)
        pagos = self.so_st["pagos"].get(c) or []
        if not self._en_sabe(j):
            if pagos:                                           # ha vuelto con un juego anterior, que no sabe decir que ha cobrado: como siempre
                self.so_st["pagos"].pop(c)
                for x in pagos:
                    self._so_deber(j.cuenta, {"que": "dinero", "n": int(x["n"]), "motivo": x["motivo"], "devuelto": 1})     # el tope por hora ya se le contó
                self._so_guardar()
            return
        if pagos:
            # Vuelve con la partida que tenía en memoria, quizá con el pago ya cobrado: lo dirá su primer personaje guardado,
            # que llega un instante después que su posición. Hasta entonces ese dinero no cuenta, pero tampoco se lo retira.
            j.t_saldo = max(j.t_saldo, time.monotonic() + 10)
            for x in pagos:
                self._so_enviar(j, "pago", **dict(x, espera=False))
        avisos = self.so_st["encargos_avisos"].pop(c, [])
        for e in self.so_st["encargos"]:
            if e["de"] == j.cuenta and e["estado"] == HECHO:
                avisos.append({"fase": "hecho", "e": self._en_publico(e, j)})
            elif e["quien"] == j.cuenta and e["estado"] == ACEPTADO:
                avisos.append({"fase": "pendiente", "e": self._en_publico(e, j)})
        if avisos:
            self._so_enviar(j, "encargos_avisos", lista=avisos)
            self._so_guardar()

    def _so_m_encargos(self, j, m):
        d = self.encargos_def()
        todos = self.so_st["encargos"]
        mios = [e for e in todos if j.cuenta in (e["de"], e["quien"])]
        otros = [e for e in todos if e not in mios and e["estado"] == ABIERTO and e["para"] in (None, j.cuenta)]
        otros.sort(key=lambda e: (e["para"] is None, e["fin"]))                 # primero lo que te ofrecen a ti
        self._so_enviar(j, "encargos", si=self._en_si(), lista=[self._en_publico(e, j) for e in mios + otros[:int(d["lista_max"])]], tipos=d["tipos"],
                        aj={k: int(d[k]) for k in AJ_ENCARGOS}, sin=self._en_sin_respuesta())

    def encargo_crear(self, j, que, n, para=None):
        """Lo deja, con su depósito. ``para``: el jugador (que está dentro) al que se le ofrece, o None. Devuelve si se pudo."""
        d = self.encargos_def()
        mios = len([e for e in self.so_st["encargos"] if e["de"] == j.cuenta])
        if not self._en_si():
            motivo = es("En este servidor no hay encargos entre jugadores.")
        elif not int(d["paga_min"]) <= n <= int(d["paga_max"]):
            motivo = es("Por un encargo se paga de %d a %d euros.") % (int(d["paga_min"]), int(d["paga_max"]))
        elif mios >= int(d["por_jugador"]):
            motivo = es("Ya tienes %d encargos puestos, lo más que admite este servidor.") % int(d["por_jugador"])
        elif j.saldo is None and self._so_si("economia"):
            motivo = es("El servidor todavía no sabe cuánto llevas. Prueba otra vez dentro de un momento.")
        elif j.dinero < n:
            motivo = es("No te llega: hacen falta %d euros y llevas %d.") % (n, j.dinero)
        elif not self._so_espera(j, "encargo", d["segundos_entre"]):
            motivo = es("Espera un poco antes de dejar otro encargo.")
        else:
            motivo = ""
        if motivo:
            self._so_no(j, motivo)
            return False
        if not self._cobrar(j, n, es("el depósito de tu encargo")):
            return False
        e = self._en_nuevo(j.cuenta, j.nombre, n, que, self._so_lugar_txt(j.mapa, j.x, j.y), (para.cuenta, para.nombre) if para is not None else None)
        self.so_st["encargos"].append(e)
        self._so_guardar()
        self.log(tr("%s deja un encargo entre jugadores: %s, por %d euros.") % (j.nombre, que, n))
        self._en_avisar(j.cuenta, "puesto", e)
        if para is not None:
            if self._en_sabe(para):
                self._en_avisar(para.cuenta, "para_ti", e)
            else:
                self._so_enviar(para, "cm_contrato", de=j.nombre, encargo=que, n=n)
        elif self._so_espera(j, "encargo_voz", 120):            # a los demás se les cuenta, pero no uno detrás de otro
            for o in list(self.jugadores.values()):
                if o is not j and self._en_sabe(o):
                    self._so_enviar(o, "encargo", fase="nuevo", e=self._en_publico(e, o))
        return True

    def _so_m_encargo_crear(self, j, m):
        tipo = next((t for t in self.encargos_def()["tipos"] if t[0] == m.get("tipo")), None)
        try:
            n = int(m.get("n"))
        except (TypeError, ValueError, OverflowError):
            tipo = None
        if tipo is None:
            return self._so_no(j, es("Ese encargo no se entiende."))
        para = None
        if m.get("para"):
            para = self.encargo_destinatario(j, m.get("para"))
            if para is None:
                return self._so_no(j, es("Ese jugador ya no está dentro."))
        self.encargo_crear(j, tipo[1], n, para)

    def encargo_destinatario(self, j, nombre):
        return next((o for o in self.jugadores.values() if o.nombre == nombre and o is not j and self._so_sabe(o) and o.cuenta != j.cuenta), None)

    # ------------------------------------------------------------------ lo que se hace con uno
    def _en_aceptar(self, e, cuenta, nombre, d):
        ahora = self.ahora()
        e.update(quien=cuenta, quien_n=nombre, estado=ACEPTADO, t_acep=ahora, fin=ahora + d["hacer_horas"] * 3600, sin=self._en_sin_respuesta())

    def _en_soltar(self, e, d):
        """Vuelve a quedar libre para quien quiera (o para quien era), con su plazo entero."""
        e.update(quien=None, quien_n="", estado=ABIERTO, t_acep=0, rechazos=0, fin=self.ahora() + d["caduca_horas"] * 3600)

    def _en_cerrar(self, e, a_quien, motivo_de=""):
        """Se acaba: ``a_quien`` euros para quien lo ha hecho y el resto del depósito, de vuelta. Sale de la lista y se apunta lo
        que se debe en el mismo guardado: ni un mensaje repetido ni un reinicio lo pagan dos veces."""
        self.so_st["encargos"].remove(e)
        a_quien = max(0, min(int(e["n"]), int(a_quien)))
        if a_quien:
            self._so_deber(e["quien"], {"que": "dinero", "n": a_quien, "motivo": es("el encargo de %s, %s") % (e["de_n"], e["que"])})
        self._so_deber(e["de"], {"que": "dinero", "n": int(e["n"]) - a_quien, "devuelto": 1, "motivo": motivo_de})

    def _so_m_encargo(self, j, m):
        """Aceptar, dejar, hecho, pagar, rechazar o retirar. Cada uno vale solo en su momento y para quien le toca; repetido, no hace nada."""
        accion = m.get("accion")
        ident = m.get("id")
        e = next((x for x in self.so_st["encargos"] if x["id"] == ident), None)
        f = getattr(self, "_en_" + accion, None) if accion in ("acepta", "deja", "termina", "paga", "rechaza", "retira") else None
        if e is None or f is None or (e["para"] not in (None, j.cuenta) and j.cuenta != e["de"]):
            self._so_no(j, es("Ese encargo ya no está."))
        else:
            if e["fin"] <= self.ahora():                         # se ha pasado el plazo en este mismo momento: primero se resuelve
                self.encargos_caducar(self.ahora())
                self._so_guardar()
                self._so_no(j, es("El plazo de ese encargo se acaba de cumplir."))
            else:
                motivo = f(j, e, self.encargos_def())
                if motivo:
                    self._so_no(j, motivo)
        self._so_m_encargos(j, {})

    def _en_acepta(self, j, e, d):
        if not self._en_si():
            return es("En este servidor no hay encargos entre jugadores.")
        if e["de"] == j.cuenta:
            return es("Ese encargo es tuyo.")
        if e["estado"] != ABIERTO:
            return es("Ese encargo ya lo ha aceptado alguien.")
        if len([x for x in self.so_st["encargos"] if x["quien"] == j.cuenta]) >= int(d["aceptados_max"]):
            return es("Ya tienes %d encargos aceptados, lo más que admite este servidor. Acaba uno antes.") % int(d["aceptados_max"])
        self._en_aceptar(e, j.cuenta, j.nombre, d)
        self._en_avisar(j.cuenta, "aceptas", e)
        self._en_avisar(e["de"], "aceptado", e)
        self._so_guardar()

    def _en_deja(self, j, e, d):
        if e["quien"] != j.cuenta or e["estado"] != ACEPTADO:
            return es("Ese encargo no lo tienes aceptado.")
        self._en_rep(j.cuenta, fallados=1)
        self._en_avisar(e["de"], "dejado", e)
        self._en_avisar(j.cuenta, "dejas", e)
        self._en_soltar(e, d)
        self._so_guardar()

    def _en_termina(self, j, e, d):
        if e["quien"] != j.cuenta or e["estado"] != ACEPTADO:
            return es("Ese encargo no lo tienes aceptado.")
        falta = e["t_acep"] + d["minutos_minimos"] * 60 - self.ahora()
        if falta > 0:
            return es("Acabas de aceptarlo: hasta dentro de %d minutos no puedes darlo por hecho.") % max(1, int((falta + 59) // 60))
        e.update(estado=HECHO, fin=self.ahora() + d["respuesta_horas"] * 3600)
        self._en_avisar(j.cuenta, "dices_hecho", e)
        self._en_avisar(e["de"], "hecho", e)
        self._so_guardar()

    def _en_paga(self, j, e, d):
        """Lo confirma quien paga: también antes de que el otro diga que está hecho, si ya lo ha visto."""
        if e["de"] != j.cuenta or e["estado"] not in (ACEPTADO, HECHO):
            return es("Ese encargo no se puede pagar ahora.")
        self._en_cerrar(e, e["n"])
        self._en_rep(e["de"], pagados=1)
        self._en_rep(e["quien"], cumplidos=1)
        self.log(tr("%s paga el encargo que ha hecho %s: %d euros.") % (e["de_n"], e["quien_n"], e["n"]))
        self._en_avisar(e["de"], "pagas", e)
        self._so_guardar()
        self._en_entregar(e["quien"])

    def _en_rechaza(self, j, e, d):
        if e["de"] != j.cuenta or e["estado"] != HECHO:
            return es("Ese encargo todavía no está dado por hecho.")
        e["rechazos"] += 1
        if e["rechazos"] < int(d["rechazos_max"]):
            e.update(estado=ACEPTADO, t_acep=self.ahora(), fin=self.ahora() + d["hacer_horas"] * 3600)
            self._en_avisar(e["quien"], "rechazado", e)
            self._en_avisar(j.cuenta, "rechazas", e)
        else:
            self._en_cerrar(e, 0, es("el depósito de un encargo que no se hizo"))
            self._en_rep(e["de"], negados=1)
            self._en_avisar(e["quien"], "cerrado", e)
            self.log(tr("%s rechaza por última vez el encargo de %s: se le devuelven %d euros.") % (e["de_n"], e["quien_n"], e["n"]))
        self._so_guardar()
        self._en_entregar(e["de"])

    def _en_retira(self, j, e, d):
        if e["de"] != j.cuenta:
            return es("Ese encargo no es tuyo.")
        if e["estado"] != ABIERTO:
            return es("Ya lo ha aceptado alguien: no se puede retirar hasta que se cumpla su plazo.")
        self._en_cerrar(e, 0, es("el depósito de un encargo que has retirado"))
        self._so_guardar()
        self._en_entregar(j.cuenta)

    # ------------------------------------------------------------------ los plazos
    def encargos_caducar(self, ahora):
        """Cada medio minuto: lo que nadie ha aceptado, lo que no se ha hecho y lo que nadie ha contestado. Devuelve si cambió algo."""
        so = self.so_st
        cambio = False
        if so["encargos"] and ahora - so["encargos_vivo"] > 300:         # para saber, al arrancar, cuánto ha estado parado
            so["encargos_vivo"] = ahora
            cambio = True
        for e in [x for x in so["encargos"] if x["fin"] <= ahora]:
            cambio = True
            if e["estado"] == ABIERTO:
                self._en_cerrar(e, 0, es("el depósito de un encargo que nadie ha aceptado a tiempo"))
                self._en_avisar(e["de"], "caducado", e)
            elif e["estado"] == ACEPTADO:
                self._en_cerrar(e, 0, es("el depósito de un encargo que no se hizo a tiempo"))
                self._en_rep(e["quien"], fallados=1)
                self._en_avisar(e["quien"], "vencido", e)
            else:
                parte = {"paga": e["n"], "devuelve": 0}.get(e["sin"], e["n"] // 2)
                self._en_cerrar(e, parte, es("lo que queda del depósito de un encargo sin contestar"))
                self.log(tr("Nadie contesta al encargo hecho por %s para %s: %d euros para quien lo hizo y %d de vuelta.") % (e["quien_n"], e["de_n"], parte, e["n"] - parte))
                if not parte:
                    self._en_avisar(e["quien"], "cerrado", e)
            self._en_entregar(e["de"], e["quien"])
        return cambio

    # ------------------------------------------------------------------ pagar una sola vez
    def _so_pagar(self, j, n, motivo, devuelto, espera):
        """El dinero de la lonja y de la comunidad, de _so_entregar. A un juego que sabe decir que lo ha cobrado se le manda con su
        número y se queda apuntado hasta entonces (encargos_cobrado); a uno anterior, como siempre."""
        if not self._en_sabe(j):
            return self._enviar(j, {"t": "social_paga", "n": n, "motivo": motivo, "devuelto": devuelto, "espera": espera})
        pago = {"id": secrets.token_hex(8), "n": int(n), "motivo": motivo, "devuelto": devuelto}
        self.so_st["pagos"].setdefault(str(j.cuenta), []).append(pago)
        self._so_enviar(j, "pago", **dict(pago, espera=espera))

    def encargos_cobrado(self, j, p):
        """Desde _m_guardar, con su personaje ya apuntado: los pagos que dice que ha cobrado dejan de estar pendientes y entran en su
        saldo, en el mismo guardado que el personaje que lleva ese dinero."""
        pagos = self.so_st["pagos"].get(str(j.cuenta))
        jd = p.get("jugador") if isinstance(p, dict) else None
        dichos = jd.get("encargos_cobrados") if isinstance(jd, dict) else None
        if not pagos or not isinstance(dichos, list):
            return
        dichos = {x for x in dichos if isinstance(x, str)}
        n = sum(int(x["n"]) for x in pagos if x["id"] in dichos)
        if n <= 0:
            return
        quedan = [x for x in pagos if x["id"] not in dichos]
        if quedan:
            self.so_st["pagos"][str(j.cuenta)] = quedan
        else:
            self.so_st["pagos"].pop(str(j.cuenta))
        if j.saldo is not None:
            tiene = self._dinero_de_partida(p)                  # si ya se ha gastado algo, no se le suma para restárselo después
            antes = j.saldo
            j.saldo = min(antes + n, max(antes, tiene)) if tiene is not None else antes + n
            j.dinero += j.saldo - antes
            self._guardar_saldo(j)
        self._so_guardar()

    # ------------------------------------------------------------------ los contratos de un juego anterior (1.8.6 a 1.8.8)
    def encargos_como_contratos(self, j):
        return [{"id": e["id"], "de": e["de"], "de_n": e["de_n"], "para": e["quien"] or e["para"], "para_n": e["quien_n"] or e["para_n"], "n": e["n"], "que": e["que"],
                 "estado": "ofrecido" if e["estado"] == ABIERTO else "aceptado"} for e in self.so_st["encargos"] if j.cuenta in (e["de"], e["para"], e["quien"])]

    def encargo_contrato(self, j, m):
        """El mensaje cm_contrato de siempre, sobre los encargos."""
        accion = m.get("accion")
        if accion == "ofrecer":
            tipos = self.encargos_def()["tipos"]
            para = self.encargo_destinatario(j, m.get("para"))
            try:
                n, i = int(m.get("n")), int(m.get("i"))
            except (TypeError, ValueError, OverflowError):
                return
            if para is None or not 0 <= i < len(tipos):
                return self._so_no(j, es("Ese contrato no se puede hacer."))
            self.encargo_crear(j, tipos[i][1], n, para)
            return
        e = next((x for x in self.so_st["encargos"] if x["id"] == m.get("id")), None)
        # Aquel menú manda «hecho» en un contrato aceptado, seas quien seas: de quien lo hace, es que lo ha acabado
        hecho = self._en_termina if e is not None and e["quien"] == j.cuenta else self._en_paga
        f = {"aceptar": self._en_acepta, "hecho": hecho, "anular": self._en_retira}.get(accion)
        if e is None or f is None or (accion == "aceptar" and e["para"] != j.cuenta):
            return
        motivo = f(j, e, self.encargos_def())
        if motivo:
            self._so_no(j, motivo)
