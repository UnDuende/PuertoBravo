"""El instituto de tus hijos adolescentes y el permiso para salir (issue 224). Sobre los hijos de familia.py.

El instituto. Entre semana, un hijo o una hija adolescente que vive contigo va al instituto, como el niño va al colegio:

- Por la mañana, en casa, puedes despertarle y mandarle a clase (desde su menú): se le cuida y lo nota.
- Si a la hora de entrar nadie le ha despertado, va solo según sus ganas (sus estudios y sus valores); si no, hace
  novillos, y del instituto te llaman.
- A la hora de salida vuelve solo a casa; antes puedes ir a recogerle, estés donde estés, y eso acerca.
- Los viernes, al salir, llegan las notas de la semana: según sus estudios y las faltas.
- Mientras está en clase no se le puede sacar de paseo; sin instituto, tampoco hay aviso de clase.

El permiso para salir. Algunas tardes, más los fines de semana, te pide permiso para salir con sus amigos y dice a qué
hora volverá. Un menú: dárselo, dárselo pero que vuelva antes, dárselo e ir tú a recogerle, o negárselo. Dárselo acerca,
pero a veces vuelve tarde; negárselo le enfada y, a veces, se va igualmente. Si quedas en recogerle y no vas, vuelve solo
y enfadado. Mientras está fuera, no se le puede sacar de paseo.

Opciones «El instituto de tus hijos adolescentes» (normal, suave: siempre va a clase; no) y «Tus hijos adolescentes te
piden permiso para salir» (normal, rebeldes, tranquilos, no), en Vida, reputación y consecuencias. Igual para hijos e
hijas y para protagonistas hombres y mujeres. Sin conexión, como los hijos. Los números y las frases, en los datos
(evolucion.json, sección instituto) y en el editor. Subsistema p.sis.instituto; lo de cada hijo se guarda con él, en la
familia (h["insti"], h["notas"], h["permiso"]).
"""
import random
import zlib

from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from . import familia as F
from . import familia_vida as FV
from .encuentros import dia_semana

AJ = Ajustes("instituto", {
    "manana_desde": 7, "entrada": 9, "recoger_desde": 14, "salida": 15,
    "despertar_minutos": 20, "despertar_cuidado": 12, "despertar_carino": 2, "va_cuidado": 8, "va_solo_pct": 85,
    "novillos_cuidado": 6, "novillos_carino": 2, "estudios_va": 0.6, "estudios_novillos": 2, "valores_novillos": 0.5,
    "recoger_minutos": 30, "recoger_carino": 4, "notas_dia": 4, "notas_buenas": 7, "notas_aprobado": 5,
    "notas_carino": 3, "notas_animo": 3, "notas_azar": 1,
    "permiso_desde": 17, "permiso_hasta": 21, "permiso_pct": 35, "permiso_finde_pct": 70, "vuelta_min": 21, "vuelta_max": 23,
    "si_carino": 4, "si_confianza": 2, "pronto_carino": 1, "recoge_carino": 3, "no_carino": 5, "no_confianza": 2,
    "tarde_pct": 20, "tarde_cuidado": 6, "tarde_carino": 2, "rebelde_pct": 25, "escapa_cuidado": 10, "escapa_carino": 6,
    "escapa_confianza": 4, "escapa_valores": 2, "olvido_carino": 6, "vuelta_cuidado": 3, "rebeldes_veces": 2.0, "tranquilos_veces": 0.5,
}, {
    "frases_aviso_manana": [tr("Son las {hora}: {n} tiene instituto. Despiértal{lo} desde su menú, en casa, o tendrá que ir sol{o}... si le apetece.")],
    "frases_despertar": [tr("Llamas tres veces a la puerta de {n}. Sale despeinad{o}, desayuna de pie y se va al instituto con la mochila a medio cerrar."),
                         tr("Subes la persiana del cuarto de {n}. Un gruñido, cinco minutos más y, al final, sale corriendo hacia el instituto.")],
    "frases_va_solo": [tr("{n} se ha ido sol{o} al instituto.")],
    "frases_novillos": [tr("Del instituto llaman: {n} no ha ido hoy a clase.")],
    "frases_vuelve": [tr("{n} vuelve del instituto, deja la mochila en la entrada y se encierra en su cuarto.")],
    "frases_recoger": [tr("Esperas a {n} en la puerta del instituto. Delante de sus amigos hace como que no te conoce, pero por el camino te lo cuenta todo.")],
    "frases_notas_buenas": [tr("Llegan las notas de {n}: un {nota}, {nombre}. Te las enseña sin decir nada, pero se le nota orgullos{o}.")],
    "frases_notas_aprobado": [tr("Llegan las notas de {n}: un {nota}, {nombre}. Aprueba, sin más.")],
    "frases_notas_malas": [tr("Llegan las notas de {n}: un {nota}, {nombre}. Te las da mirando al suelo. Ayudarle con los deberes y que no falte a clase se notará.")],
    "notas_nombres": [tr("0=muy deficiente"), tr("3=insuficiente"), tr("5=suficiente"), tr("6=bien"), tr("7=notable"), tr("9=sobresaliente")],
    "frases_pide": [tr("{n} asoma la cabeza: «¿Puedo salir esta noche con mis amigos? Vuelvo a las {hora}, de verdad»."),
                    tr("{n} se te acerca con su mejor cara: «Han quedado todos. ¿Me dejas salir? A las {hora} estoy en casa»."),],
    "frases_pide_movil": [tr("{n} te escribe al móvil: «¿Puedo salir esta noche con mis amigos? Vuelvo a las {hora}»."),],
    "frases_si": [tr("«¡Gracias!». {n} sale por la puerta antes de que te lo pienses mejor.")],
    "frases_pronto": [tr("{n} protesta por la hora, pero acepta: «Vale, a las {hora}»."),],
    "frases_recoge": [tr("{n} pone los ojos en blanco: «¿Tienes que venir tú?». Pero acepta: le recoges a las {hora}.")],
    "frases_no": [tr("{n} se encierra en su cuarto dando un portazo."), tr("«¡Nunca me dejas hacer nada!». {n} se va a su cuarto y pone la música muy alta.")],
    "frases_escapa": [tr("Vas a su cuarto y está vacío, con la ventana abierta: {n} se ha ido igualmente.")],
    "frases_vuelve_hora": [tr("Se abre la puerta a las {hora} en punto: {n} vuelve a casa, cansad{o} y content{o}.")],
    "frases_vuelve_tarde": [tr("{n} llega a las {hora}, una hora tarde y con el móvil sin batería. Ni una disculpa.")],
    "frases_vuelve_escapada": [tr("A las {hora} oyes la ventana: {n} vuelve a escondidas. Habrá que hablar.")],
    "frases_recordar_recoge": [tr("Son las {hora}: tienes que ir a recoger a {n}. Desde su menú, estés donde estés.")],
    "frases_recogido": [tr("Recoges a {n} donde quedasteis. Se despide de sus amigos y, de vuelta, te cuenta más de lo que esperabas.")],
    "frases_recoge_olvido": [tr("{n} te ha esperado y al final vuelve sol{o} y enfadad{o}: nadie fue a recogerl{lo}.")],
}, cero=("despertar_minutos", "despertar_cuidado", "despertar_carino", "va_cuidado", "novillos_cuidado", "novillos_carino", "estudios_va",
         "estudios_novillos", "valores_novillos", "recoger_minutos", "recoger_carino", "notas_dia", "notas_carino", "notas_animo", "notas_azar",
         "permiso_pct", "permiso_finde_pct", "si_carino", "si_confianza", "pronto_carino", "recoge_carino", "no_carino", "no_confianza",
         "tarde_pct", "tarde_cuidado", "tarde_carino", "rebelde_pct", "escapa_cuidado", "escapa_carino", "escapa_confianza", "escapa_valores",
         "olvido_carino", "vuelta_cuidado", "notas_aprobado", "manana_desde"))

MODOS = ("normal", "suave", "no")
MODOS_PERMISO = ("normal", "rebeldes", "tranquilos", "no")
FUERA = ("si", "pronto", "recoge", "escapa")             # los permisos con los que está en la calle hasta que vuelve


def _h(clave, h, **kw):
    return F.huecos(AJ.frase(clave), h, **kw)


def _n(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


def _hora_txt(hora):
    return "%d:00" % (int(hora) % 24)


def nombre_nota(nota):
    """El nombre de una nota de 0 a 10, de la lista de los datos («7=notable»)."""
    mejor = ""
    for x in AJ.lista("notas_nombres"):
        a, _, b = str(x).partition("=")
        try:
            if nota >= float(a):
                mejor = b.strip()
        except ValueError:
            continue
    return mejor


@registrar
class Instituto(Subsistema):
    nombre = "instituto"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    # ------------------------------------------------------------------ cuándo cuenta
    def _cfg(self, k, serie, validos):
        try:
            v = self.p.cfg[k]
        except (KeyError, TypeError, AttributeError):
            v = serie
        return v if v in validos else serie

    def modo(self):
        return self._cfg("instituto", "normal", MODOS)

    def modo_permiso(self):
        return self._cfg("permiso_salir", "normal", MODOS_PERMISO)

    def _familia(self):
        return F.activo(self.p) and not getattr(self.p, "en_servidor", False)

    def activo(self):
        return self.modo() != "no" and self._familia()

    def permiso_activo(self):
        return self.modo_permiso() != "no" and self._familia()

    def _hora(self):
        return int(self.p.reloj // 60) % 24

    def _ahora(self):
        return self.p.dia * 24 + self._hora()

    def lectivo(self, dia=None):
        return dia_semana(self.p, self.p.dia if dia is None else dia) < 5

    def es_suyo(self, h):
        """¿Es un hijo adolescente que vive hoy contigo, en una casa?"""
        p = self.p
        return not p.fam_es_adulto(h) and p.fam_etapa(h)["id"] == "adolescente" and p.fam_contigo(h) and p.fam_casa(h) is not None

    def _hoy(self, h, dia=None):
        """Lo del instituto de hoy: {"dia", "estado" (despertado, va, novillos o vacío), "recogido", "fue", "falto"}."""
        dia = self.p.dia if dia is None else dia
        i = h.get("insti")
        if not isinstance(i, dict):
            i = h["insti"] = {"fue": 0, "falto": 0}
        if i.get("dia") != dia:
            i.update(dia=dia, estado="", recogido=False)
        return i

    def _castigo(self):
        return self.p.fam_cuidados()

    def _sumar(self, h, cuidado=0.0, carino=0.0):
        h["cuidado"] = max(0.0, min(100.0, _n(h.get("cuidado"), 50) + cuidado))
        h["carino"] = max(0.0, min(100.0, _n(h.get("carino"), 50) + carino))

    # ------------------------------------------------------------------ cada hora
    def _al_tiempo(self, minutos=0.0, dt=0.0):
        if not self.activo() and not self.permiso_activo():
            return
        p = self.p
        f = p.fam()
        ahora = self._ahora()
        ultima = f.get("insti_hora")
        if not isinstance(ultima, (int, float)) or ultima > ahora:
            ultima = ahora - 1
        ultima = max(int(ultima), ahora - 24 * 7)
        if ultima < ahora:
            f["insti_hora"] = ahora
            for k in range(ultima + 1, ahora + 1):
                self._hora_llega(k % 24, k // 24, avisar=k == ahora)
        self._quizas_pedir()

    def _hora_llega(self, hora, dia, avisar=True):
        p = self.p
        for h in p.fam_hijos():
            if not self.es_suyo(h):
                continue
            if self.activo() and self.lectivo(dia):
                self._hora_clase(h, hora, dia, avisar)
            if self.permiso_activo():
                self._hora_permiso(h, dia * 24 + hora, avisar)

    def _hora_clase(self, h, hora, dia, avisar):
        p = self.p
        i = self._hoy(h, dia)
        if hora == AJ.entero("manana_desde") and avisar and not i["estado"]:
            p.son("colegio_timbre", cat="interfaz", vol=0.4)
            p.decir(_h("frases_aviso_manana", h, hora=_hora_txt(hora)))
        elif hora == AJ.entero("entrada") and not i["estado"]:
            c = FV.crianza(h)
            pct = 100.0 if self.modo() == "suave" else max(5.0, min(99.0, AJ("va_solo_pct") + (c["estudios"] - 50) / 5 + (c["valores"] - 50) / 5))
            if random.random() * 100 < pct:
                i["estado"] = "va"
                self._sumar(h, cuidado=AJ("va_cuidado"))
                if avisar:
                    p.decir(_h("frases_va_solo", h))
            else:
                i["estado"] = "novillos"
                i["falto"] = int(i.get("falto", 0)) + 1
                self._sumar(h, cuidado=-AJ("novillos_cuidado") * self._castigo(), carino=-AJ("novillos_carino") * self._castigo())
                FV.sumar(h, {"estudios": -AJ("estudios_novillos"), "valores": -AJ("valores_novillos")})
                p.son("movil", cat="interfaz", vol=0.6)
                p.decir(_h("frases_novillos", h))
        elif hora == AJ.entero("salida") and i["estado"] in ("va", "despertado"):
            i["fue"] = int(i.get("fue", 0)) + 1
            FV.sumar(h, {"estudios": AJ("estudios_va")})
            if avisar and not i.get("recogido"):
                p.son("puerta_entrar", cat="interfaz", vol=0.5)
                p.decir(_h("frases_vuelve", h))
            if dia_semana(p, dia) == AJ.entero("notas_dia"):
                self._notas(h, i)

    def _notas(self, h, i):
        p = self.p
        dias = int(i.get("fue", 0)) + int(i.get("falto", 0))
        asistencia = int(i.get("fue", 0)) / dias if dias else 1.0
        azar = random.uniform(-AJ("notas_azar"), AJ("notas_azar"))
        nota = int(round(max(0.0, min(10.0, FV.crianza(h)["estudios"] / 10.0 + (asistencia - 0.8) * 5 + azar))))
        h["notas"] = {"nota": nota, "dia": p.dia}
        i["fue"] = i["falto"] = 0
        kw = dict(nota=nota, nombre=nombre_nota(nota))
        if nota >= AJ("notas_buenas"):
            self._sumar(h, carino=AJ("notas_carino"))
            p.cambiar_animo(AJ("notas_animo"))
            p.decir(_h("frases_notas_buenas", h, **kw))
        elif nota >= AJ("notas_aprobado"):
            p.decir(_h("frases_notas_aprobado", h, **kw))
        else:
            p.cambiar_animo(-AJ("notas_animo"))
            p.decir(_h("frases_notas_malas", h, **kw))
        p.son("notificacion", cat="interfaz", vol=0.5)

    # ------------------------------------------------------------------ el permiso para salir
    def _veces(self):
        return {"rebeldes": AJ("rebeldes_veces"), "tranquilos": AJ("tranquilos_veces")}.get(self.modo_permiso(), 1.0)

    def _pide_hoy(self, h, dia):
        """Si hoy te pide salir, a qué hora lo pide y a qué hora dice que vuelve: (hora, vuelta), o None. Fijo para cada día."""
        p = self.p
        rng = random.Random(zlib.crc32(f"permiso:{p.j.semilla}:{h.get('id')}:{dia}".encode("utf-8")))
        pct = (AJ("permiso_finde_pct") if dia_semana(p, dia) >= 5 else AJ("permiso_pct")) * min(1.5, self._veces())
        if rng.random() * 100 >= pct:
            return None
        desde, hasta = AJ.entero("permiso_desde"), max(AJ.entero("permiso_desde"), AJ.entero("permiso_hasta") - 1)
        hora = rng.randint(desde, hasta)
        vmin = max(hora + 1, AJ.entero("vuelta_min"))
        return hora, rng.randint(vmin, max(vmin, AJ.entero("vuelta_max")))

    def permiso(self, h):
        pm = h.get("permiso")
        return pm if isinstance(pm, dict) else None

    def fuera(self, h):
        """¿Está ahora en la calle con sus amigos? Devuelve la hora a la que vuelve, o None."""
        pm = self.permiso(h)
        if pm and pm.get("tipo") in FUERA and not pm.get("fin"):
            return int(pm.get("vuelta_abs", 0)) % 24
        return None

    def _hora_permiso(self, h, k, avisar):
        p = self.p
        pm = self.permiso(h)
        if pm is None or pm.get("fin") or pm.get("tipo") not in FUERA:
            return
        vuelta = int(pm.get("vuelta_abs", 0))
        tipo = pm["tipo"]
        hora = _hora_txt(k)
        if tipo == "recoge":
            if k == vuelta and not pm.get("recogido") and avisar:
                p.son("movil", cat="interfaz", vol=0.6)
                p.decir(_h("frases_recordar_recoge", h, hora=hora))
            elif k >= vuelta + 1 and not pm.get("recogido"):
                pm["fin"] = True
                self._sumar(h, carino=-AJ("olvido_carino") * self._castigo())
                p.son("puerta_entrar", cat="interfaz", vol=0.5)
                p.decir(_h("frases_recoge_olvido", h))
            return
        if tipo == "escapa":
            if k >= vuelta + 1:
                pm["fin"] = True
                self._sumar(h, cuidado=-AJ("escapa_cuidado") * self._castigo(), carino=-AJ("escapa_carino") * self._castigo())
                FV.sumar(h, {"confianza": -AJ("escapa_confianza"), "valores": -AJ("escapa_valores")})
                p.son("puerta_entrar", cat="interfaz", vol=0.4)
                p.decir(_h("frases_vuelve_escapada", h, hora=hora))
            return
        if k < vuelta:
            return
        if not pm.get("tarde") and k == vuelta:
            c = FV.crianza(h)
            pct = AJ("tarde_pct") * (1.5 if tipo == "pronto" else 1.0) * self._veces() * (1.0 + max(0.0, 50.0 - c["valores"]) / 50.0)
            if random.random() * 100 < pct:
                pm["tarde"] = True
                pm["vuelta_abs"] = vuelta + 1
                return
        pm["fin"] = True
        p.son("puerta_entrar", cat="interfaz", vol=0.5)
        if pm.get("tarde"):
            self._sumar(h, cuidado=-AJ("tarde_cuidado") * self._castigo(), carino=-AJ("tarde_carino") * self._castigo())
            p.decir(_h("frases_vuelve_tarde", h, hora=hora))
        else:
            self._sumar(h, cuidado=AJ("vuelta_cuidado"))
            p.decir(_h("frases_vuelve_hora", h, hora=hora))

    def _puede_preguntar(self):
        p = self.p
        return bool(p.app.pila) and p.app.pila[-1] is p and not getattr(p, "mision", None)

    def _quizas_pedir(self):
        """A su hora, te pide permiso: si estás jugando (sin un menú abierto ni una misión); si no, en cuanto se pueda, hasta
        que se hace tarde para salir."""
        if not self.permiso_activo():
            return
        p = self.p
        hora = self._hora()
        if not AJ.entero("permiso_desde") <= hora < AJ.entero("permiso_hasta"):
            return
        for h in p.fam_hijos():
            if not self.es_suyo(h):
                continue
            pm = self.permiso(h)
            if pm is not None and pm.get("dia") == p.dia:
                continue                                         # hoy ya lo ha pedido
            cuando = self._pide_hoy(h, p.dia)
            if cuando is None or hora < cuando[0]:
                continue
            if self.fuera(h) is not None or (self.activo() and self.lectivo() and self._hoy(h)["estado"] == "novillos" and hora < AJ.entero("salida")):
                continue
            if not self._puede_preguntar():
                return
            self.pedir(h, cuando[1])
            return

    def pedir(self, h, vuelta):
        """Te pide permiso para salir y dice a qué hora vuelve: un menú para decidir (no se cierra con Escape)."""
        p = self.p
        dia = p.dia
        h["permiso"] = {"dia": dia, "tipo": "", "vuelta_abs": dia * 24 + int(vuelta)}
        l = getattr(p, "_local", None)
        en_casa = l is not None and p.fam_en_casa(h, l)
        p.son("notificacion" if en_casa else "movil", cat="interfaz", vol=0.6)
        titulo = _h("frases_pide" if en_casa else "frases_pide_movil", h, hora=_hora_txt(vuelta))
        pronto = max(int(vuelta) - 1, self._hora() + 1)
        n = h.get("nombre") or tr("tu hijo")

        def decidir(tipo, hora=None):
            def f():
                p.app.cerrar(m)
                p.decir(self.decidir(h, tipo, hora), True)
            return f
        ops = [Opcion(tr("Darle permiso hasta las {hora}").format(hora=_hora_txt(vuelta)), decidir("si"),
                      ayuda=tr("Le acerca y gana confianza. A veces vuelve tarde, más si sus valores flojean.")),
               Opcion(tr("Darle permiso, pero que vuelva a las {hora}").format(hora=_hora_txt(pronto)), decidir("pronto", pronto),
                      ayuda=tr("Le acerca menos, y es más fácil que llegue tarde.")),
               Opcion(tr("Darle permiso e ir tú a recogerl{lo} a las {hora}").format(lo="a" if h.get("genero") == "m" else "o", hora=_hora_txt(vuelta)), decidir("recoge"),
                      ayuda=tr("Vuelve a su hora y seguro. A esa hora, desde su menú, vas a recogerle, estés donde estés; si no vas, vuelve solo y enfadado.")),
               Opcion(tr("Negárselo: hoy no sale"), decidir("no"),
                      ayuda=tr("Se enfada y te quiere un poco menos. A veces se rebela y se va igualmente, más si no os lleváis bien o sus valores flojean."))]
        m = Menu(p.app, titulo, ops, escapable=False, intro=tr("Decide qué le dices a {n}.").format(n=n))
        p.app.abrir(m)
        return m

    def decidir(self, h, tipo, hora=None):
        """Lo que le contestas: «si», «pronto» (con `hora`), «recoge» o «no». Devuelve la frase."""
        p = self.p
        pm = h.get("permiso") if isinstance(h.get("permiso"), dict) else {"dia": p.dia, "vuelta_abs": p.dia * 24 + AJ.entero("vuelta_min")}
        h["permiso"] = pm
        pm["tipo"] = tipo
        if tipo == "pronto" and hora is not None:
            pm["vuelta_abs"] = p.dia * 24 + int(hora)
        vuelta = _hora_txt(pm["vuelta_abs"])
        if tipo == "si":
            self._sumar(h, carino=AJ("si_carino"))
            FV.sumar(h, {"confianza": AJ("si_confianza")})
            p.son("puerta_salir", cat="interfaz", vol=0.5)
            return _h("frases_si", h)
        if tipo == "pronto":
            self._sumar(h, carino=AJ("pronto_carino"))
            p.son("puerta_salir", cat="interfaz", vol=0.5)
            return _h("frases_pronto", h, hora=vuelta)
        if tipo == "recoge":
            self._sumar(h, carino=AJ("recoge_carino"))
            p.son("puerta_salir", cat="interfaz", vol=0.5)
            return _h("frases_recoge", h, hora=vuelta)
        self._sumar(h, carino=-AJ("no_carino") * self._castigo())
        FV.sumar(h, {"confianza": -AJ("no_confianza")})
        c = FV.crianza(h)
        pct = AJ("rebelde_pct") * self._veces() * (1.0 + max(0.0, 50.0 - _n(h.get("carino"), 50)) / 100.0 + max(0.0, 50.0 - c["valores"]) / 100.0)
        if random.random() * 100 < pct:
            pm["tipo"] = "escapa"
            p.son("puerta_salir", cat="interfaz", vol=0.3)
            return _h("frases_no", h) + " " + _h("frases_escapa", h)
        pm["fin"] = True
        p.son("puerta_entrar", cat="interfaz", vol=0.6)
        return _h("frases_no", h)

    # ------------------------------------------------------------------ lo que haces
    def despertar(self, h):
        p = self.p
        i = self._hoy(h)
        if i["estado"]:
            return False, tr("Hoy ya está decidido.")
        i["estado"] = "despertado"
        self._sumar(h, cuidado=AJ("despertar_cuidado"), carino=AJ("despertar_carino"))
        p.son("colegio_timbre", cat="interfaz", vol=0.5)
        if AJ("despertar_minutos"):
            p.pasar_horas(AJ("despertar_minutos") / 60.0)
        return True, _h("frases_despertar", h)

    def recoger_instituto(self, h):
        p = self.p
        i = self._hoy(h)
        i["recogido"] = True
        self._sumar(h, carino=AJ("recoger_carino"))
        p.son("colegio_timbre", cat="interfaz", vol=0.5)
        if AJ("recoger_minutos"):
            p.pasar_horas(AJ("recoger_minutos") / 60.0)
        return True, _h("frases_recoger", h)

    def recoger_amigos(self, h):
        p = self.p
        pm = self.permiso(h)
        pm["recogido"] = pm["fin"] = True
        self._sumar(h, cuidado=AJ("vuelta_cuidado"), carino=AJ("recoger_carino"))
        FV.sumar(h, {"confianza": 1})
        p.son("puerta_coche", cat="interfaz", vol=0.5)
        if AJ("recoger_minutos"):
            p.pasar_horas(AJ("recoger_minutos") / 60.0)
        return True, _h("frases_recogido", h)

    def motivo_salida(self, h):
        """Por qué no se puede salir con él ahora (salidas en familia): en clase o en la calle con sus amigos. Vacío si se puede."""
        if not self._familia() or self.p.fam_etapa(h)["id"] != "adolescente":
            return ""
        vuelta = self.fuera(h)
        if vuelta is not None:
            return tr("ha salido con sus amigos: vuelve a las {hora}").format(hora=_hora_txt(vuelta))
        if not self.activo() or not self.lectivo():
            return ""
        i = self._hoy(h)
        if i["estado"] == "novillos" or self._hora() >= AJ.entero("salida"):
            return ""
        return tr("entre semana está en el instituto: sale a las {hora}").format(hora=_hora_txt(AJ.entero("salida")))

    def opciones_hijo(self, h, en_casa, refrescar):
        """Lo que se añade al menú de tu hijo (menus_familia.menu_hijo)."""
        p = self.p
        if not self._familia() or not self.es_suyo(h):
            return []

        def hacer(f):
            def g():
                ok, t = f(h)
                if t:
                    p.app.decir(t, True)
                if ok:
                    refrescar()
            return g
        out = []
        hora = self._hora()
        n = h.get("nombre") or tr("tu hijo")
        if self.activo() and self.lectivo():
            i = self._hoy(h)
            txt = {"despertado": tr("hoy ha ido a clase: le despertaste tú"), "va": tr("hoy ha ido a clase"),
                   "novillos": tr("hoy ha hecho novillos")}.get(i["estado"], tr("hoy aún no ha ido"))
            notas = h.get("notas") if isinstance(h.get("notas"), dict) else None
            if notas:
                txt += tr("; sus últimas notas: un {nota}, {nombre}").format(nota=notas.get("nota"), nombre=nombre_nota(_n(notas.get("nota"))))
            out.append(Opcion(tr("El instituto: {txt}").format(txt=txt),
                              ayuda=tr("Entre semana va al instituto de {a} a {b}. Si le despiertas por la mañana, va seguro; si no, va solo según sus ganas. "
                                       "Los viernes llegan las notas: suben con sus estudios y bajan con las faltas.").format(
                                  a=_hora_txt(AJ.entero("entrada")), b=_hora_txt(AJ.entero("salida")))))
            if en_casa and not i["estado"] and AJ.entero("manana_desde") <= hora < AJ.entero("entrada"):
                out.append(Opcion(tr("Despertar a {n} y mandarl{lo} al instituto").format(n=n, lo="a" if h.get("genero") == "m" else "o"), hacer(self.despertar), callado=True,
                                  ayuda=tr("Un rato por la mañana: se levanta, desayuna y se va a clase. Le cuidas, y no hará novillos.")))
            if i["estado"] in ("va", "despertado") and not i.get("recogido") and AJ.entero("recoger_desde") <= hora < AJ.entero("salida"):
                out.append(Opcion(tr("Ir a recoger a {n} al instituto").format(n=n), hacer(self.recoger_instituto), callado=True,
                                  ayuda=tr("Estés donde estés: le esperas a la salida y volvéis juntos. Le acerca; si no vas, vuelve solo.")))
        pm = self.permiso(h)
        vuelta = self.fuera(h)
        if vuelta is not None:
            out.append(Opcion(tr("Ha salido con sus amigos: vuelve a las {hora}").format(hora=_hora_txt(vuelta)),
                              ayuda=tr("Le diste permiso, o se fue sin él. Cuando vuelva, se dice.")))
            if pm.get("tipo") == "recoge" and not pm.get("recogido") and int(pm["vuelta_abs"]) - 1 <= self._ahora() <= int(pm["vuelta_abs"]):
                out.append(Opcion(tr("Ir a recoger a {n}, como quedasteis").format(n=n), hacer(self.recoger_amigos), callado=True,
                                  ayuda=tr("Estés donde estés: vas a buscarle y volvéis juntos a casa.")))
        return out


def opciones(lista_p, depende=None):
    return [
        lista_p("instituto", tr("El instituto de tus hijos adolescentes"),
                {"normal": tr("normal"), "suave": tr("suave"), "no": tr("no")},
                tr("Con hijos adolescentes que viven contigo. Con normal, que es lo de serie, entre semana van al instituto: por la mañana, en casa, puedes despertarles "
                   "y mandarles a clase; si no, van solos según sus ganas o hacen novillos, y te llaman. Al salir vuelven solos, o vas tú a recogerles. Los viernes "
                   "llegan las notas, que suben con sus estudios y bajan con las faltas. Ir a clase les cuida. Con suave, siempre van a clase, aunque nadie les despierte. "
                   "Con no, no hay instituto, ni aviso de que tienen clase."), depende=depende),
        lista_p("permiso_salir", tr("Tus hijos adolescentes te piden permiso para salir"),
                {"normal": tr("normal"), "rebeldes": tr("rebeldes"), "tranquilos": tr("tranquilos"), "no": tr("no")},
                tr("Con hijos adolescentes que viven contigo. Con normal, que es lo de serie, algunas tardes, más los fines de semana, te piden permiso para salir "
                   "con sus amigos y dicen a qué hora vuelven: se lo das, se lo das pero que vuelvan antes, se lo das y vas tú a recogerles, o se lo niegas. Dárselo "
                   "acerca, pero a veces vuelven tarde; negárselo les enfada y, a veces, se van igualmente. Con rebeldes, piden más, llegan tarde y se rebelan más a "
                   "menudo; con tranquilos, menos. Con no, no piden permiso."), depende=depende),
    ]
