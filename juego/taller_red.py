"""El oficio de mecánico con otros jugadores, en un servidor en línea (issue 72, versión 1.8.1; servidor/talleres.py).

Sin conexión todo sigue como en talleres.py y menus_taller.py. En un servidor que lo sabe hacer (anuncia «talleres» y su
dueño no lo ha quitado), además:

- Reparar el coche de otro jugador. Si alguien está de turno de mecánico en un taller, quien llega con su coche dañado
  puede dejárselo: el servidor pone el precio según el daño, se lo cobra cuando el mecánico coge el coche y se lo paga
  al mecánico cuando lo entrega. El mecánico lo trabaja como un coche más de su turno, con el mismo diagnóstico de oído
  y los mismos pasos, sobre el daño de verdad de ese coche. El cliente oye cómo va: la espera, el diagnóstico, cada paso
  y cuando está listo; y puede llevárselo sin pagar mientras nadie lo ha cogido.
- Avisos de avería. Con el coche averiado o muy dañado en la carretera, desde el móvil (Servicios) se pide un mecánico:
  el aviso les llega a los que están de mecánico (en un taller o con la grúa) en esa localidad, con su sonido. El primero
  que lo acepta va guiado por el GPS hasta el coche y allí lo arregla o lo engancha y lo remolca a un taller. Si nadie lo
  acepta a tiempo, se dice y sigue la grúa de siempre, la que va sin jugadores.
- Trabajar juntos. En el taller, la J une a otro mecánico de turno a una reparación grande: el servidor reparte los
  pasos y cada uno hace los suyos, en orden; la paga se reparte según lo que ha hecho cada uno.

Sin nadie de mecánico, los talleres reparan como siempre, sin esperas, y el menú lo dice. Con un servidor anterior no
aparece nada de esto. Los números y las frases están en talleres.json, «talleres_en_linea».
"""
from .i18n import tr
import math
import random

from .ajustes import Ajustes
from .formato import euros
from .menus import Menu, Opcion

# Los números los usa sobre todo el servidor: le llegan con el mundo del juego («talleres»), y este juego los usa para
# decir lo que va a pasar. Los mismos nombres y valores de serie que servidor/talleres.py.
AJ = Ajustes("talleres_en_linea", {
    "metros_taller": 30, "tarifa_base": 40, "tarifa_punto": 6, "tarifa_grande": 60, "dano_minimo": 5, "dano_chapa": 25, "dano_grande": 55,
    "segundos_paso": 2, "espera_cliente": 600, "auxilio_base": 90, "auxilio_punto": 3, "remolque_extra": 60, "espera_aviso": 90, "dano_aviso": 30,
    "metros_auxilio": 20, "auxilio_max": 900, "parte_diagnostico": 2, "juntos_max": 3,
    # solo del juego: la grúa de siempre cuando nadie acepta un aviso, y a cuántos metros se para el mecánico
    "grua_recargo": 80, "metros_llegar": 12,
}, {
    "frases_cliente_espera": [tr("Dejas tu {coche} en la puerta de {taller}. {mecanicos} lo cogerá en cuanto pueda. La reparación cuesta {euros}, y no pagas nada hasta que lo coja.")],
    "frases_cliente_cogido": [tr("{mecanico} coge tu {coche} y lo mete en el taller.")],
    "frases_cliente_diagnostico": [tr("{mecanico} ha encontrado la avería: {averia}.")],
    "frases_cliente_paso": [tr("{mecanico}: {paso}. Van {hechos} de {pasos}.")],
    "frases_cliente_listo": [tr("{mecanico} te da las llaves: tu {coche} está como nuevo.")],
    "frases_cliente_ayuda": [tr("{mecanico} se une a la reparación de tu coche.")],
    "frases_mecanico_llega": [tr("Llega {cliente}, otro jugador, con su {coche}: {dano} por ciento de daño. La reparación la paga a {euros}.")],
    "frases_mecanico_coge": [tr("Vas a por el {coche} de {cliente} y lo metes en el taller.")],
    "frases_mecanico_cobra": [tr("El servidor te paga {euros} por {motivo}.")],
    "frases_juntos": [tr("Te unes a {companero} con el {coche} de {cliente}: os repartís los pasos. Te tocan {mios} de los {quedan} que quedan.")],
    "frases_le_toca": [tr("Ese paso le toca a {companero}. Espera: te avisarán cuando lo haga.")],
    "frases_aviso": [tr("Aviso de avería: {cliente} tiene su {coche} parado, a {metros}, {direccion}. Paga {euros}.")],
    "frases_aviso_enviado": [tr("Pides un mecánico por el móvil. El aviso les llega a {n} jugadores de mecánico. Costará {euros} si te lo arreglan allí, o {remolque} si te lo remolcan a un taller.")],
    "frases_aviso_aceptado": [tr("{mecanico} ha aceptado tu aviso y va de camino. Quédate junto a tu coche.")],
    "frases_aviso_nadie": [tr("Nadie ha aceptado tu aviso.")],
    "frases_auxilio_vas": [tr("Aceptas el aviso de {cliente}. El GPS te lleva hasta su {coche}.")],
    "frases_auxilio_llegas": [tr("Llegas junto al {coche} de {cliente}.")],
    "frases_auxilio_arreglado": [tr("{mecanico} te ha arreglado el coche allí mismo. Ya puedes seguir.")],
    "frases_auxilio_remolcado": [tr("{mecanico} ha dejado tu coche arreglado en la puerta de {taller}.")],
    "frases_remolcando": [tr("{mecanico} engancha tu coche a la grúa y se lo lleva a un taller.")],
    "frases_grua_siempre": [tr("Llega la grúa de siempre, te pone el coche a punto allí mismo y se va.")],
}, cero=("tarifa_base", "tarifa_punto", "tarifa_grande", "dano_minimo", "segundos_paso", "auxilio_base", "auxilio_punto", "remolque_extra",
         "dano_aviso", "parte_diagnostico", "grua_recargo"))

LOS_DE_SERVIDOR = ("metros_taller", "tarifa_base", "tarifa_punto", "tarifa_grande", "dano_minimo", "dano_chapa", "dano_grande", "segundos_paso",
                   "espera_cliente", "auxilio_base", "auxilio_punto", "remolque_extra", "espera_aviso", "dano_aviso", "metros_auxilio",
                   "auxilio_max", "parte_diagnostico", "juntos_max")


# Lo que el servidor le manda a este juego («taller», con su «que»): cada uno tiene aquí su _tlr_<que>.
MENSAJES = ("no", "mecanicos", "fuera_turno", "en_cola", "cogido", "diagnostico", "paso", "listo", "ayuda", "espera", "cancelado", "coche", "fuera",
            "acabado", "partes", "solo", "aviso_enviado", "aceptado", "bajate", "remolcado", "nadie", "auxilio_fin", "aviso", "aviso_fuera", "tuyo",
            "enganchado")


def para_servidor(datos):
    """Lo del oficio de mecánico que lleva un servidor desde la 1.8.1: los talleres (para comprobar que el coche, el
    cliente y el mecánico están en el mismo), las averías que pueden llegar con cuántos pasos tienen, y las tarifas. No
    entra en la huella: un servidor anterior no lo mira, y uno nuevo, si no viene, no lleva mecánicos entre jugadores."""
    from . import talleres as T
    try:
        ids = {t["lugar"] for t in T.TALLERES}
        for m in datos.get("mapas") or []:
            for l in m.get("lugares") or []:
                if isinstance(l, dict) and l.get("tipo") == "taller" and l.get("id"):
                    ids.add(l["id"])
        averias = {a["id"]: {"clase": a["clase"], "pasos": len(a["desmontar"]) + len(a["montar"])}
                   for a in T.AVERIAS if a["clase"] in ("pequena", "chapa", "grande")}
        if not ids or not averias:
            return {}
        return {"lugares": sorted(ids), "averias": averias, "ajustes": {k: AJ(k) for k in LOS_DE_SERVIDOR}}
    except (KeyError, TypeError, ValueError, AttributeError):
        return {}


def _frase(k, **kw):
    from .ajustes import quien_es
    return quien_es(AJ.frase(k, **kw))


def turno_de(p):
    """La pantalla del turno de mecánico (en un taller ajeno) que tienes abierta, o None."""
    from .menus_taller import PantallaTaller
    for x in reversed(p.app.pila):
        if (isinstance(x, PantallaTaller) and x.turno.propio is None and x.turno.suelto is None and not x.turno.terminado
                and getattr(x.turno, "modo", "normal") not in ("domicilio", "chapuza")):      # a domicilio no estás en un taller (1.8.4)
            return x
    return None


class TallerRed:
    """Mixin de Partida."""

    def tlr(self):
        d = getattr(self, "_tlr", None)
        if d is None:
            d = self._tlr = {"mecanicos": {}, "grua": 0, "cliente": None, "pedido": None, "aviso_mio": None, "avisos": {}, "auxilio": None,
                             "guardia": None, "coches": {}, "en_marcha": {}, "cogiendo": None, "t": 0.0}
        return d

    def tlr_activo(self):
        """¿Hay mecánicos entre jugadores en este servidor?"""
        return bool(getattr(self, "en_servidor", False)) and self.sv_sabe("talleres") and bool(self.sv["info"].get("talleres"))

    def tlr_enviar(self, que, **mas):
        if self.tlr_activo() and self.red is not None:
            self.red.enviar(dict({"t": "taller", "que": que}, **mas))
            return True
        return False

    def tlr_mecanicos_en(self, l):
        return list(self.tlr()["mecanicos"].get(getattr(l, "id", l)) or [])

    def tlr_veh(self, ident):
        """Tu vehículo con ese número del servidor, si lo tienes aquí."""
        for v in [self.j.veh] + list(self.vehiculos):
            if v is not None and getattr(v, "id_red", None) == ident and not v.muerto:
                return v
        return None

    def tlr_dano(self, v):
        return max(0, min(100, int(round(100.0 * (1.0 - v.salud / max(1.0, v.salud_max))))))

    # ------------------------------------------------------------------ cada fotograma
    def tlr_paso(self, dt):
        if not self.tlr_activo():
            return
        d = self.tlr()
        d["t"] -= dt
        pant = turno_de(self)
        from . import talleres as T
        from . import menus_taller
        avisos = bool(self.cfg["taller_avisos"])
        if d["auxilio"] is not None:                    # vas a por un coche averiado: sigues de mecánico, en la calle
            quiere = ("grua", None, True)
        elif pant is not None and T.activo(self):
            quiere = ("taller", pant.turno.l.id, avisos)
        elif self.trabajo and self.trabajo.get("tipo") == "grua" and menus_taller.grua_averias(self) and avisos:
            quiere = ("grua", None, True)
        else:
            quiere = None
        if quiere != d["guardia"]:
            d["guardia"] = quiere
            if quiere is None:
                self.tlr_enviar("guardia", modo=None)
                d["coches"].clear()
                d["avisos"].clear()
                d["en_marcha"].clear()
            else:
                self.tlr_enviar("guardia", modo=quiere[0], lugar=quiere[1], avisos=quiere[2])
        a = d["auxilio"]
        if a is not None:
            self._tlr_auxilio_paso(a)

    # ------------------------------------------------------------------ los mensajes del servidor
    def _svm_taller(self, m):
        d = self.tlr()
        que = str(m.get("que", ""))
        f = getattr(self, "_tlr_" + que, None) if que in MENSAJES else None
        if f is not None:
            f(d, m)

    def _svm_taller_paga(self, m):
        """El servidor te paga (o te devuelve) dinero del taller: una reparación, una asistencia o lo que no se hizo."""
        n = max(0, int(m.get("n", 0)))
        from .enlinea import tr_servidor
        self.j.dinero += n
        if not m.get("devuelto"):
            self.j.stats["dinero_ganado"] += n
        self.son("caja" if "caja" in self.mez.sonidos else "dinero", cat="interfaz", vol=0.6)
        motivo = tr_servidor(str(m.get("motivo", "")))
        if m.get("devuelto"):
            texto = tr("Te devuelven {euros}: {motivo}.").format(euros=euros(n), motivo=motivo)
        else:
            texto = _frase("frases_mecanico_cobra", euros=euros(n), motivo=motivo)
            if m.get("de") and m.get("parte") is not None and int(m.get("de", 0)) > int(m.get("parte", 0)):
                texto += " " + tr("Tu parte del trabajo: {a} de {b}.").format(a=int(m["parte"]), b=int(m["de"]))
        pant = turno_de(self)
        if m.get("trabajo") is not None and pant is not None:
            c = pant.turno.coche
            if c is not None and (c.get("red") or {}).get("trabajo") == m.get("trabajo"):
                texto = pant.turno.red_acabado() + " " + texto
        if m.get("aviso") is not None and self.tlr()["auxilio"] is not None and self.tlr()["auxilio"].get("aviso") == m.get("aviso"):
            self._tlr_auxilio_cerrar()
            self.j.stats["auxilios_jugadores"] = self.j.stats.get("auxilios_jugadores", 0) + 1
            from . import talleres as T
            self.tal_practicar(T.AJ("practica_buena") / 2)
        self.decir(texto)

    def _tlr_no(self, d, m):
        from .enlinea import tr_servidor
        para = m.get("para")
        if para == "coger":
            d["cogiendo"] = None
        if para == "paso":
            pant = turno_de(self)
            if pant is not None and pant.turno.coche is not None and pant.turno.coche.get("red"):
                pant.turno.coche["red"]["pend"] = None
        if para == "pedir":
            d["pedido"] = None
        if para == "auxilio":
            d["aviso_mio"] = None
        if para in ("arreglado", "remolcar") and d.get("auxilio") is not None:
            d["auxilio"].update(esperando=False, abierto=False)      # no ha valido: junto al coche, el menú vuelve a salir
        self.app.son("error")
        self.decir(tr_servidor(str(m.get("motivo", ""))))

    def _tlr_mecanicos(self, d, m):
        lug = m.get("lugares") if isinstance(m.get("lugares"), dict) else {}
        d["mecanicos"] = {str(k): [str(x) for x in v][:10] for k, v in lug.items() if isinstance(v, list)}
        d["grua"] = int(m.get("grua", 0) or 0)

    def _tlr_fuera_turno(self, d, m):
        from .enlinea import tr_servidor
        d["guardia"] = None
        self.decir(tr_servidor(str(m.get("motivo", ""))))

    # ------------------------------------------------------------------ 1. como cliente: tu coche en el taller
    def tlr_pedir(self, l, v):
        """Dejas tu vehículo para que te lo arregle un mecánico de turno (otro jugador)."""
        d = self.tlr()
        if d["cliente"] is not None or d["pedido"] is not None:
            self.app.son("error")
            return self.decir(tr("Ya tienes un coche en el taller."), True)
        ident = getattr(v, "id_red", None)
        if ident is None:
            self.app.son("error")
            return self.decir(tr("Este vehículo no está apuntado en el servidor: te lo reparan como siempre."), True)
        if v.salud >= v.salud_max:
            return self.decir(tr("El vehículo está perfecto."), True)
        d["pedido"] = l.id
        self.tlr_enviar("pedir", lugar=l.id, id=ident, salud=round(float(v.salud), 1), max=round(float(v.salud_max), 1))
        self.decir(tr("Preguntas por {mecanicos}...").format(mecanicos=", ".join(self.tlr_mecanicos_en(l)) or tr("el mecánico")), True)

    def tlr_cancelar(self):
        d = self.tlr()
        if d["cliente"] is not None:
            self.tlr_enviar("cancelar", trabajo=d["cliente"]["trabajo"])

    def _tlr_en_cola(self, d, m):
        l = self.lugares.get(m.get("lugar"))
        v = self.j.veh or self.tu_vehiculo(40)
        d["pedido"] = None
        d["cliente"] = {"trabajo": m.get("trabajo"), "precio": int(m.get("precio", 0)), "lugar": m.get("lugar"), "estado": "espera",
                        "modelo": v.nombre if v is not None else tr("coche"), "mecanico": ", ".join(str(x) for x in m.get("mecanicos") or []),
                        "hechos": 0, "pasos": 0, "averia": None}
        c = d["cliente"]
        self.son("taller_aceptado", cat="interfaz", vol=0.6)
        self.decir(_frase("frases_cliente_espera", coche=c["modelo"].lower(), taller=l.nombre if l is not None else tr("el taller"),
                          mecanicos=c["mecanico"] or tr("El mecánico"), euros=euros(c["precio"]))
                   + " " + tr("Desde el menú del taller puedes llevártelo sin pagar mientras nadie lo haya cogido."))

    def _tlr_cogido(self, d, m):
        c = d["cliente"]
        if c is None or c["trabajo"] != m.get("trabajo"):
            return
        c.update(estado="taller", mecanico=str(m.get("mecanico", "")))
        self.son("taller_aceptado", cat="interfaz", vol=0.6)
        self.decir(_frase("frases_cliente_cogido", mecanico=c["mecanico"], coche=c["modelo"].lower()))

    def _tlr_diagnostico(self, d, m):
        from . import talleres as T
        a = T.averia(m.get("averia"))
        nombre = a["nombre"].lower() if a else tr("algo que tu juego no conoce")
        c = d["cliente"]
        if c is not None and c["trabajo"] == m.get("trabajo"):
            c["averia"] = m.get("averia")
            self.son("diagnosis_pitido", cat="interfaz", vol=0.4)
            return self.decir(_frase("frases_cliente_diagnostico", mecanico=str(m.get("mecanico", "")), averia=nombre))
        pant = turno_de(self)                          # un compañero ha encontrado la avería del coche que trabajáis juntos
        if pant is not None:
            texto = pant.turno.red_diagnosticado(m.get("trabajo"), str(m.get("mecanico", "")))
            if texto:
                pant.decir(texto)

    def _tlr_paso(self, d, m):
        from . import talleres as T
        c = d["cliente"]
        if c is not None and c["trabajo"] == m.get("trabajo"):
            c.update(hechos=int(m.get("hechos", 0)), pasos=int(m.get("pasos", 0)))
            a = T.averia(c.get("averia"))
            pasos = (a["desmontar"] + a["montar"]) if a else []
            n = int(m.get("n", 0))
            paso = pasos[n] if 0 <= n < len(pasos) else None
            h = T.herramienta(a["herramienta"]) if a else None
            sonido = (paso or {}).get("sonido") or (h["sonido"] if h else "carraca")
            self.son(sonido, cat="interfaz", vol=0.35)
            texto = T.paso_txt(paso) if paso else tr("un paso más")
            return self.decir(_frase("frases_cliente_paso", mecanico=str(m.get("por", "")), paso=texto, hechos=c["hechos"], pasos=c["pasos"]), False)
        pant = turno_de(self)
        if pant is not None:
            texto = pant.turno.red_paso(m)
            if texto:
                pant.decir(texto)

    def _tlr_listo(self, d, m):
        c = d["cliente"]
        if c is None or c["trabajo"] != m.get("trabajo"):
            return
        d["cliente"] = None
        v = self.tlr_veh(m.get("id"))
        if v is not None:
            v.salud = v.salud_max
            if getattr(v, "pinchada", False):
                v.pinchada = v.reventada = False
        self.son("taller_listo", cat="interfaz", vol=0.7)
        self.j.stats["reparado_por_jugador"] = self.j.stats.get("reparado_por_jugador", 0) + 1
        self.decir(_frase("frases_cliente_listo", mecanico=str(m.get("mecanico", "")), coche=c["modelo"].lower()), True)

    def _tlr_ayuda(self, d, m):
        c = d["cliente"]
        if c is not None and c["trabajo"] == m.get("trabajo"):
            self.decir(_frase("frases_cliente_ayuda", mecanico=str(m.get("mecanico", ""))))

    def _tlr_espera(self, d, m):
        from .enlinea import tr_servidor
        c = d["cliente"]
        if c is not None and c["trabajo"] == m.get("trabajo"):
            c["estado"] = "espera"
            self.decir(tr_servidor(str(m.get("motivo", ""))))

    def _tlr_cancelado(self, d, m):
        from .enlinea import tr_servidor
        texto = tr_servidor(str(m.get("motivo", "")))
        c = d["cliente"]
        if c is not None and c["trabajo"] == m.get("trabajo"):
            d["cliente"] = None
            self.app.son("menu_atras")
            return self.decir(texto, True)
        d["coches"].pop(m.get("trabajo"), None)
        d["en_marcha"].pop(m.get("trabajo"), None)
        pant = turno_de(self)
        if pant is not None:
            t = pant.turno.red_cancelado(m.get("trabajo"), texto)
            if t:
                pant.decir(t)

    def tlr_cliente_txt(self):
        """Cómo va tu coche en el taller, para el menú."""
        c = self.tlr()["cliente"]
        if c is None:
            return ""
        if c["estado"] == "espera":
            return tr("Tu {coche} espera a que lo coja un mecánico: {euros}").format(coche=c["modelo"].lower(), euros=euros(c["precio"]))
        if c.get("pasos"):
            return tr("{mecanico} está con tu {coche}: van {hechos} pasos de {pasos}").format(mecanico=c["mecanico"], coche=c["modelo"].lower(), hechos=c["hechos"], pasos=c["pasos"])
        return tr("{mecanico} está buscando la avería de tu {coche}").format(mecanico=c["mecanico"], coche=c["modelo"].lower())

    # ------------------------------------------------------------------ 1. como mecánico: los coches de otros jugadores
    def _tlr_coche(self, d, m):
        """Ha llegado al taller en el que estás de turno el coche de otro jugador."""
        pant = turno_de(self)
        if pant is None or m.get("lugar") != pant.turno.l.id:
            return
        nuevo = m.get("trabajo") not in d["coches"]
        d["coches"][m.get("trabajo")] = dict(m)
        if nuevo:
            self.son("taller_cliente", cat="interfaz", vol=0.7)
            texto = _frase("frases_mecanico_llega", cliente=str(m.get("cliente", "")), coche=str(m.get("modelo", tr("coche"))).lower(),
                           dano=int(m.get("dano", 0)), euros=euros(int(m.get("precio", 0))))
            pant.decir(texto + " " + (tr("Intro para cogerlo.") if pant.turno.coche is None and not pant.turno.tarea else tr("Entra en cuanto acabes el que tienes.")))

    def _tlr_fuera(self, d, m):
        """Otro mecánico ha cogido un coche que esperaba: ya no está para ti. Si es grande, se le puede ayudar."""
        x = d["coches"].pop(m.get("trabajo"), None)
        if x is not None and x.get("grande"):
            d["en_marcha"][m.get("trabajo")] = dict(x, mecanico=str(m.get("por", "")))

    def _tlr_acabado(self, d, m):
        d["en_marcha"].pop(m.get("trabajo"), None)

    def tlr_siguiente(self, turno):
        """Si espera el coche de otro jugador, vas a por él: se lo dice al servidor y el coche entra al llegar la respuesta.
        Devuelve la frase, o cadena vacía si no hay ninguno."""
        d = self.tlr()
        if not self.tlr_activo() or d["cogiendo"] is not None:
            return tr("Vas a por el coche...") if d["cogiendo"] is not None else ""
        lista = [x for x in d["coches"].values() if x.get("lugar") == turno.l.id]
        if not lista:
            return ""
        x = lista[0]
        d["cogiendo"] = x["trabajo"]
        self.tlr_enviar("coger", trabajo=x["trabajo"])
        return _frase("frases_mecanico_coge", coche=str(x.get("modelo", tr("coche"))).lower(), cliente=str(x.get("cliente", "")))

    def tlr_hay_coches(self, turno):
        d = self.tlr()
        return self.tlr_activo() and (d["cogiendo"] is not None or any(x.get("lugar") == turno.l.id for x in d["coches"].values()))

    def _tlr_partes(self, d, m):
        """El servidor dice qué pasos te tocan del coche que trabajas (o al que te has unido)."""
        pant = turno_de(self)
        if pant is None:
            return self.tlr_enviar("dejar", trabajo=m.get("trabajo"))
        d["coches"].pop(m.get("trabajo"), None)
        d["en_marcha"].pop(m.get("trabajo"), None)
        if d["cogiendo"] == m.get("trabajo"):
            d["cogiendo"] = None
        texto = pant.turno.red_partes(m, self.red.id if self.red is not None else None)
        if texto:
            pant.decir(texto)

    def _tlr_solo(self, d, m):
        pant = turno_de(self)
        if pant is not None and pant.turno.coche is not None and (pant.turno.coche.get("red") or {}).get("trabajo") == m.get("trabajo"):
            pant.decir(tr("{quien} deja el coche: los pasos que quedan son tuyos.").format(quien=str(m.get("quien", ""))))

    def tlr_unirse(self, trabajo):
        self.tlr_enviar("unirse", trabajo=trabajo)

    def tlr_juntos_ops(self, turno):
        """Las reparaciones grandes de tus compañeros en este taller a las que te puedes unir: [(trabajo, texto)]."""
        d = self.tlr()
        return [(k, tr("Ayudar a {mecanico} con el {coche} de {cliente}: {dano} por ciento de daño").format(
            mecanico=x.get("mecanico", ""), coche=str(x.get("modelo", "")).lower(), cliente=x.get("cliente", ""), dano=int(x.get("dano", 0))))
            for k, x in d["en_marcha"].items() if x.get("lugar") == turno.l.id]

    # ------------------------------------------------------------------ 2. como quien pide asistencia en la carretera
    def tlr_puede_pedir(self):
        """El vehículo para el que se pide asistencia (el tuyo, o el que tienes al lado), o un motivo para no poder."""
        v = self.j.veh or self.tu_vehiculo(20)
        if v is None or v.modelo.get("vuela") or self.mundo.tipo == "mar":
            return None, tr("La asistencia viene a donde esté tu vehículo: tienes que estar en él o al lado.")
        if self.j.estrellas:
            return None, tr("Con la policía buscándote, nadie viene a ayudarte.")
        if self.tlr()["aviso_mio"] is not None:
            return None, tr("Ya has pedido asistencia: espera.")
        dano = self.tlr_dano(v)
        if dano < AJ("dano_aviso") and not getattr(v, "pinchada", False):
            return None, tr("{nombre} aún anda bien: la asistencia es para un vehículo averiado o muy dañado.").format(nombre=v.nombre)
        return v, ""

    def tlr_pedir_asistencia(self):
        v, motivo = self.tlr_puede_pedir()
        if v is None:
            self.app.son("error")
            return self.decir(motivo, True)
        if getattr(v, "id_red", None) is None:
            return self.tlr_grua_de_siempre(v, tr("Este vehículo no está apuntado en el servidor."))
        self.tlr()["aviso_mio"] = {"aviso": None, "estado": "pedido", "veh": v}
        self.tlr_enviar("auxilio", id=v.id_red, salud=round(float(v.salud), 1), max=round(float(v.salud_max), 1), pinchada=bool(getattr(v, "pinchada", False)))
        self.son("movil", cat="interfaz", vol=0.5)
        self.decir(tr("Llamas para pedir un mecánico..."), True)

    def tlr_anular_aviso(self):
        a = self.tlr()["aviso_mio"]
        if a is not None and a.get("aviso"):
            self.tlr_enviar("anular", aviso=a["aviso"])

    def _tlr_aviso_enviado(self, d, m):
        a = d["aviso_mio"] or {}
        a.update(aviso=m.get("aviso"), estado="espera")
        d["aviso_mio"] = a
        self.decir(_frase("frases_aviso_enviado", n=int(m.get("mecanicos", 1)), euros=euros(int(m.get("paga", 0))), remolque=euros(int(m.get("remolque", 0))))
                   + " " + tr("Si nadie lo acepta en {s} segundos, vendrá la grúa de siempre.").format(s=int(m.get("espera", 90))))

    def _tlr_aceptado(self, d, m):
        a = d["aviso_mio"]
        if a is None:
            return
        a.update(estado="camino", mecanico=str(m.get("mecanico", "")), mecanico_id=m.get("mecanico_id"))
        self.son("taller_aceptado", cat="interfaz", vol=0.7)
        self.app.vibrar(0.4, 0.4, 250)
        self.decir(_frase("frases_aviso_aceptado", mecanico=a["mecanico"]), True)

    def _tlr_bajate(self, d, m):
        from .enlinea import tr_servidor
        self.app.son("notificacion")
        self.decir(tr_servidor(str(m.get("motivo", ""))), True)

    def _tlr_remolcado(self, d, m):
        self.son("grua_cabrestante", cat="interfaz", vol=0.6)
        self.decir(_frase("frases_remolcando", mecanico=str(m.get("mecanico", ""))), True)

    def _tlr_nadie(self, d, m):
        """Nadie ha aceptado tu aviso (o no había nadie): se dice, y sigue la grúa de siempre."""
        from .enlinea import tr_servidor
        a = d["aviso_mio"] or {}
        d["aviso_mio"] = None
        motivo = tr_servidor(str(m.get("motivo", ""))) or _frase("frases_aviso_nadie")
        v = a.get("veh") or self.j.veh or self.tu_vehiculo(30)
        self.tlr_grua_de_siempre(v, motivo)

    def _tlr_auxilio_fin(self, d, m):
        from .enlinea import tr_servidor
        a = d["aviso_mio"] or {}
        como = m.get("como")
        if como in ("arreglado", "remolcado"):
            d["aviso_mio"] = None
            v = self.tlr_veh(m.get("id"))
            if v is not None:
                v.salud = v.salud_max
                if getattr(v, "pinchada", False):
                    v.pinchada = v.reventada = False
            self.son("taller_listo", cat="interfaz", vol=0.7)
            self.j.stats["reparado_por_jugador"] = self.j.stats.get("reparado_por_jugador", 0) + 1
            if como == "arreglado":
                return self.decir(_frase("frases_auxilio_arreglado", mecanico=str(m.get("mecanico", a.get("mecanico", "")))), True)
            l = self.lugares.get(m.get("lugar"))
            return self.decir(_frase("frases_auxilio_remolcado", mecanico=str(m.get("mecanico", "")), taller=l.nombre if l is not None else tr("un taller"))
                              + " " + tr("Ve a buscarlo, o pide que te lo traigan."), True)
        d["aviso_mio"] = None
        if como == "anulado":
            return self.decir(tr_servidor(str(m.get("motivo", ""))), True)
        v = a.get("veh") or self.j.veh or self.tu_vehiculo(30)
        self.tlr_grua_de_siempre(v, tr_servidor(str(m.get("motivo", ""))))

    def tlr_grua_de_siempre(self, v, motivo=""):
        """La grúa de siempre, la que va sin jugadores: te ofrece ponerte el coche a punto allí mismo, por lo que cuesta en
        un taller y un recargo por ir."""
        app = self.app
        if v is None or v.muerto or v.salud >= v.salud_max and not getattr(v, "pinchada", False):
            return self.decir(motivo, True) if motivo else None
        coste = self.tlr_coste_grua(v)

        def venga():
            app.cerrar(m)
            if self.j.estrellas:
                app.son("error")
                return app.decir(tr("Con la policía buscándote, la grúa no se acerca."), True)
            if self.pagar(coste):
                self.pasar_horas(0.5)
                v.salud = v.salud_max
                if getattr(v, "pinchada", False):
                    v.pinchada = v.reventada = False
                self.son("grua_cabrestante", cat="interfaz", vol=0.6)
                self.son("reparar", cat="interfaz")
                app.decir(_frase("frases_grua_siempre") + " " + tr("{nombre} queda al 100 por ciento.").format(nombre=v.nombre), True)

        def no():
            app.cerrar(m)
            app.decir(tr("No llamas a nadie."), True)
        self.app.son("notificacion")
        m = Menu(app, (motivo + " " if motivo else "") + tr("¿Llamas a la grúa de siempre?"), [
            Opcion(tr("Que venga la grúa de siempre y te lo ponga a punto: {euros}").format(euros=euros(coste)), venga, callado=True,
                   ayuda=tr("La grúa sin jugadores: tarda media hora y te deja el vehículo al 100 por ciento allí mismo. Cuesta lo de un taller y un recargo por venir.")),
            Opcion(tr("No, gracias"), no, callado=True, ayuda=tr("Te quedas como estás."))])
        app.abrir(m)
        return m

    def tlr_coste_grua(self, v):
        from .biblioteca import factor_taller
        return int((self.precio("reparacion_base", 40) + (1 - v.salud / v.salud_max) * max(300, v.modelo["valor"]) * 0.3) * factor_taller(self)
                   + AJ("grua_recargo"))

    def tlr_aviso_txt(self):
        a = self.tlr()["aviso_mio"]
        if a is None:
            return ""
        if a.get("estado") == "camino":
            return tr("{mecanico} viene a por tu coche").format(mecanico=a.get("mecanico", ""))
        return tr("Has pedido un mecánico: esperando a que alguien lo acepte")

    # ------------------------------------------------------------------ 2. como mecánico: los avisos de avería
    def _tlr_aviso(self, d, m):
        if m.get("m") != self.mundo.id or d["auxilio"] is not None:
            return
        d["avisos"][m.get("aviso")] = dict(m)
        self.son("taller_aviso", cat="interfaz", vol=0.8)
        self.app.vibrar(0.6, 0.6, 400)
        x, y = self.pos()
        dist = math.hypot(float(m.get("x", 0)) - x, float(m.get("y", 0)) - y)
        from . import mundo as M
        texto = _frase("frases_aviso", cliente=str(m.get("cliente_nombre", m.get("nombre", ""))), coche=str(m.get("modelo", tr("coche"))).lower(),
                       metros=M.metros(dist), direccion=self.direccion_txt(float(m.get("x", 0)), float(m.get("y", 0))), euros=euros(int(m.get("paga", 0))))
        como = tr("Para aceptarlo: la A en el taller, o en el móvil, Servicios, Avisos de avería.") if turno_de(self) is not None else tr("Para aceptarlo: en el móvil, Servicios, Avisos de avería.")
        self.decir(texto + " " + como)

    def _tlr_aviso_fuera(self, d, m):
        from .enlinea import tr_servidor
        d["avisos"].pop(m.get("aviso"), None)
        a = d["auxilio"]
        if a is not None and a.get("aviso") == m.get("aviso"):
            self._tlr_auxilio_cerrar()
            self.app.son("menu_atras")
            self.decir(tr_servidor(str(m.get("motivo", ""))) or tr("El aviso se ha anulado."), True)

    def tlr_avisos_ops(self):
        d = self.tlr()
        x, y = self.pos()
        from . import mundo as M
        return [(k, tr("{cliente}, su {coche}, a {metros}: {euros}").format(cliente=a.get("nombre", ""), coche=str(a.get("modelo", "")).lower(),
                                                                       metros=M.metros(math.hypot(float(a.get("x", 0)) - x, float(a.get("y", 0)) - y)),
                                                                       euros=euros(int(a.get("paga", 0)))))
                for k, a in d["avisos"].items()]

    def tlr_aceptar(self, aviso):
        self.tlr_enviar("aceptar", aviso=aviso)

    def menu_avisos(self):
        """Los avisos de avería que te han llegado: Intro acepta uno."""
        app = self.app
        ops = self.tlr_avisos_ops()

        def aceptar(k):
            def f():
                app.cerrar(m)
                self.tlr_aceptar(k)
                app.decir(tr("Aceptas el aviso..."), True)
            return f
        if not ops:
            app.son("menu_borde")
            return app.decir(tr("No te ha llegado ningún aviso de avería.") if self.tlr()["guardia"] else
                             tr("Los avisos de avería les llegan a quienes están de turno de mecánico en un taller o trabajando con la grúa."), True)
        m = Menu(app, tr("Avisos de avería"), [Opcion(t, aceptar(k), callado=True, ayuda=tr("Lo aceptas y el GPS te lleva hasta el coche. Allí lo arreglas o lo remolcas a un taller. Si estás en un turno del taller, el turno se acaba."))
                                               for k, t in ops])
        app.abrir(m)
        return m

    def _tlr_tuyo(self, d, m):
        """Has aceptado un aviso: vas a por el coche. Si estabas en el taller, el turno se acaba aquí."""
        d["avisos"].clear()
        d["auxilio"] = dict(m, fase="camino", abierto=False, t_gps=0.0)
        texto = _frase("frases_auxilio_vas", cliente=str(m.get("nombre", "")), coche=str(m.get("modelo", tr("coche"))).lower())
        self.son("taller_aceptado", cat="interfaz", vol=0.6)
        pant = turno_de(self)
        if pant is not None:
            pant.terminar(texto)
        else:
            self.decir(texto, True)
        self._tlr_gps_auxilio(d["auxilio"], forzar=True)

    def _tlr_destino(self, a):
        """Dónde está ahora el coche: con su dueño, si va en él; si no, donde lo dejó."""
        r = self.remotos.get(a.get("cliente"))
        if r is not None and r.mapa == self.mundo.id and r.visto and r.veh:
            return r.x, r.y
        v = self.sv["vehs"].get(a.get("vid")) if a.get("vid") is not None else None
        if v is not None and v.get("m") == self.mundo.id:
            return float(v["x"]), float(v["y"])
        return float(a.get("x", 0)), float(a.get("y", 0))

    def _tlr_gps_auxilio(self, a, forzar=False):
        x, y = self._tlr_destino(a)
        a["x"], a["y"] = x, y
        self.fijar_gps(x, y, tr("El coche de {cliente}").format(cliente=a.get("nombre", "")), auto=True, callar=not forzar)

    def _tlr_auxilio_paso(self, a):
        d = self.tlr()
        if a["fase"] == "camino":
            if d["t"] <= 0:
                d["t"] = 3.0
                x, y = self._tlr_destino(a)
                if math.hypot(x - a["x"], y - a["y"]) > 6:
                    self._tlr_gps_auxilio(a)
            x, y = self._tlr_destino(a)
            mx, my = self.pos()
            parado = self.j.veh is None or abs(self.j.veh.vel) < 2.5
            cerca = math.hypot(x - mx, y - my) <= AJ("metros_llegar")
            if cerca and parado and not a["abierto"] and not a.get("esperando") and self.app.pila and self.app.pila[-1] is self:
                a["abierto"] = True
                self.menu_auxilio_red(a)
            elif not cerca:
                a["abierto"] = False
        elif a["fase"] == "remolque":
            l = a.get("destino")
            if l is not None and self._parado_en(l, 18) and not a.get("entregando"):
                a["entregando"] = True
                self.tlr_enviar("entregar", aviso=a["aviso"], lugar=l.id)

    def menu_auxilio_red(self, a):
        """Junto al coche averiado de otro jugador: escuchar, arreglarlo allí o engancharlo para remolcarlo."""
        from . import talleres as T
        app = self.app
        av = T.averia(a.get("averia")) or (T.AVERIAS[0] if T.AVERIAS else None)
        self.son("taller_aceptado", cat="interfaz", vol=0.4)

        def escuchar():
            if av and av["sonido"]:
                self.son(av["sonido"], cat="interfaz", vol=0.8)
                app.decir(T.AJ.frase("frases_motor_mal") + (" " + av["vista"] if av.get("vista") else ""), True)
            else:
                self.son(av and av["sonido_vista"] or "ralenti_sano", cat="interfaz", vol=0.7)
                app.decir(T.AJ.frase("frases_motor_bien") + (" " + av["vista"] if av and av.get("vista") else ""), True)

        def arreglar(aid):
            def f():
                app.cerrar(m)
                h = T.herramienta(av["herramienta"]) if av else None
                self.son(h["sonido"] if h else "reparar", cat="interfaz", vol=0.8)
                a["esperando"] = bool(self.tlr_enviar("arreglado", aviso=a["aviso"], averia=aid))     # hasta que conteste, el menú no se reabre
                a["abierto"] = False
            return f

        def remolcar():
            app.cerrar(m)
            a["abierto"] = False
            v = self.j.veh
            if v is None or v.modelo.get("trabajo") != "grua":
                app.son("error")
                return app.decir(tr("Para remolcarlo tienes que venir con la grúa: súbete a una y pulsa J para trabajar con ella."), True)
            self.tlr_enviar("remolcar", aviso=a["aviso"])

        cand = ([av] if av else []) + [x for x in T.AVERIAS if x["clase"] == "pequena" and (av is None or x["id"] != av["id"])][:2]
        random.Random(f"auxilio-red-{a.get('aviso')}").shuffle(cand)
        ops = [Opcion(tr("Arrancarlo y escuchar"), escuchar, callado=True, ayuda=tr("Lo que suena te dice qué tiene."))]
        ops += [Opcion(tr("Arreglarlo aquí: {a}").format(a=x["nombre"].lower()), arreglar(x["id"]), callado=True,
                       ayuda=tr("Si es eso y no es algo grande, lo arreglas en la carretera y el servidor te paga. Lo grande no se arregla aquí: hay que remolcarlo.")) for x in cand]
        ops.append(Opcion(tr("Engancharlo a la grúa y remolcarlo a un taller"), remolcar, callado=True,
                          ayuda=tr("Hace falta venir con la grúa. Su dueño tiene que bajarse. Lo dejas en la puerta del taller más cercano, allí lo arreglan, y el servidor te paga algo más.")))
        m = Menu(app, _frase("frases_auxilio_llegas", coche=str(a.get("modelo", tr("coche"))).lower(), cliente=str(a.get("nombre", ""))), ops)
        app.abrir(m)
        return m

    def _tlr_enganchado(self, d, m):
        from . import menus_taller
        a = d["auxilio"]
        if a is None or a.get("aviso") != m.get("aviso"):
            return
        x, y = self.pos()
        dest = menus_taller.taller_destino(self, x, y)
        a.update(fase="remolque", destino=dest)
        self.son("grua_cabrestante", cat="interfaz", vol=0.8)
        if dest is None:
            return self.decir(tr("Enganchado. No hay ningún taller en esta localidad."), True)
        self.decir(tr("Enganchas el coche de {cliente}. Llévalo a {taller}.").format(cliente=a.get("nombre", ""), taller=dest.nombre), True)
        self.gps_a_lugar(dest, auto=True)

    def _tlr_auxilio_cerrar(self):
        d = self.tlr()
        d["auxilio"] = None
        if self.gps is not None and self.gps.get("auto") and not self.trabajo:
            self.quitar_gps_auto(fin=True)
        elif self.trabajo and self.trabajo.get("tipo") == "grua":
            self.gps_a_lugar(self.trabajo["lugar"], auto=True, callar=True) if self.trabajo.get("lugar") is not None else None

    def tlr_auxilio_txt(self):
        a = self.tlr()["auxilio"]
        if a is None:
            return ""
        if a["fase"] == "remolque":
            return tr("Llevas enganchado el coche de {cliente}").format(cliente=a.get("nombre", ""))
        return tr("Vas a por el coche de {cliente}").format(cliente=a.get("nombre", ""))

    # ------------------------------------------------------------------ el menú del taller y el del móvil
    def tlr_opciones_taller(self, l, v):
        """Lo que añade el oficio entre jugadores al menú de reparar en un taller, si estás en un servidor que lo lleva."""
        if not self.tlr_activo() or v is None:
            return []
        d = self.tlr()
        c = d["cliente"]
        if c is not None and c.get("lugar") == l.id:
            ops = [Opcion(lambda: self.tlr_cliente_txt(), ayuda=tr("Solo informa. Te irán contando cómo va."))]
            if c["estado"] == "espera":
                ops.append(Opcion(tr("Llevarte el coche sin arreglar, sin pagar nada"), self.tlr_cancelar, callado=True,
                                  ayuda=tr("Mientras nadie lo ha cogido, te lo llevas sin pagar.")))
            return ops
        mecs = self.tlr_mecanicos_en(l)
        if not mecs:
            return [Opcion(tr("Ningún jugador trabaja ahora aquí de mecánico: te lo reparan como siempre, sin esperas"),
                           ayuda=tr("Si alguien estuviera de turno aquí, podrías dejarle tu coche para que te lo arregle él."))]
        if v.salud >= v.salud_max:
            return [Opcion(tr("De turno aquí: {mecanicos}").format(mecanicos=", ".join(mecs)), ayuda=tr("Tu vehículo está perfecto: no hay nada que arreglar."))]
        return [Opcion(tr("Que te lo arregle {mecanicos}, de turno aquí: {dano} por ciento de daño").format(mecanicos=", ".join(mecs), dano=self.tlr_dano(v)),
                       lambda: self.tlr_pedir(l, v), callado=True,
                       ayuda=tr("Otro jugador te lo arregla en su turno de mecánico. El precio lo pone el servidor según el daño; te lo cobra cuando el mecánico coge el coche, y hasta entonces puedes llevártelo sin pagar. Te irán contando cómo va."))]

    def tlr_opciones_movil(self):
        """Lo que añade al menú de servicios del móvil: pedir un mecánico y, para quien está de mecánico, los avisos."""
        if not self.tlr_activo():
            return []
        d = self.tlr()
        ops = []
        if d["aviso_mio"] is not None:
            ops.append(Opcion(lambda: self.tlr_aviso_txt(), ayuda=tr("Solo informa.")))
            if d["aviso_mio"].get("estado") == "espera":
                ops.append(Opcion(tr("Anular tu aviso de avería"), self.tlr_anular_aviso, callado=True, ayuda=tr("Mientras nadie lo ha aceptado, no pagas nada.")))
        else:
            ops.append(Opcion(tr("Pedir un mecánico: otros jugadores de mecánico vienen a tu coche averiado"), self.tlr_pedir_asistencia, callado=True,
                              ayuda=tr("Con tu vehículo averiado o muy dañado, a tu lado. El aviso les llega a quienes están de mecánico en esta localidad; uno viene y te lo arregla allí o te lo remolca a un taller. El precio lo pone el servidor. Si nadie lo acepta a tiempo, viene la grúa de siempre.")))
        if d["auxilio"] is not None:
            ops.append(Opcion(lambda: self.tlr_auxilio_txt(), ayuda=tr("El aviso que has aceptado.")))
        elif d["guardia"]:
            ops.append(Opcion(lambda: tr("Avisos de avería: {n}").format(n=len(d["avisos"])), self.menu_avisos, callado=True,
                              ayuda=tr("Los avisos de otros jugadores con el coche averiado en esta localidad. Intro acepta uno y el GPS te lleva.")))
        return ops
