"""Sacar de la cárcel a los tuyos (versión 1.8.3, lo que pide el foro tras la 1.8.2). Opcional: con la opción «Sacar a
los tuyos cuando los detienen» en no, una detención en tu banda es la de siempre: unos días fuera y vuelve solo.

Con la opción en sí, cuando detienen a uno de los tuyos (cobrando protección, en una redada, vendiendo o de vigilante en
un golpe), le llega un aviso al móvil: en qué comisaría está, cuánto pide el juez de fianza y qué día lo trasladan a la
Prisión de Monteferro. A partir de ahí decides:

- Pagar la fianza en persona, en el mostrador de la comisaría donde está: sale contigo.
- Mandarle un abogado desde el móvil (los abogados de justicia.py): el de pago le saca al día siguiente, fianza y
  honorarios aparte; el de oficio no cobra, pero solo acorta la espera.
- Esperar a que salga solo, al cabo de unos días: si sale sin que hayas movido un dedo, se lo toma mal, y la banda también.
- Asaltar el furgón del traslado (el día del traslado) o la comisaría (antes del traslado): una misión jugada, con
  agentes armados, la puerta que hay que abrir y la búsqueda de la policía después.

Sacarlo sube su lealtad y la de toda la banda (más si es a tiros); dejarlo tirado las baja, y quien sale muy quemado se
va. Solo sin conexión: en un servidor la banda la lleva el servidor. Los números y las frases están en los datos
(foro_183.json, detenidos_banda) y en el editor de mods.
"""
from . import contenido
from .i18n import tr
import random

from .ajustes import Ajustes

AJ = Ajustes("detenidos_banda", {
    "espera_min": 6, "espera_max": 10, "traslado_dias": 2, "fianza_base": 600, "fianza_nivel": 400, "fianza_pct_prision": 150,
    "abogado_pct": 100, "oficio_pct": 50, "libera_lealtad": 20, "libera_banda": 3, "rescate_lealtad": 30, "rescate_banda": 6,
    "abandono_lealtad": 15, "abandono_banda": 2, "se_va_lealtad": 20, "furgon_agentes": 3, "furgon_busqueda": 3, "furgon_minutos": 4,
    "comisaria_agentes": 5, "comisaria_busqueda": 4, "rescate_fama": 3,
}, {
    "frases_aviso": [tr("Te llama un abogado del barrio: han detenido a {n} y está en el calabozo de {comisaria}. El juez pide {fianza} de fianza. Si nadie hace nada, el día {traslado} lo trasladan a la Prisión de Monteferro. Lo tienes en Tu banda, en los tuyos detenidos."),
                     tr("Un mensaje corto al móvil: «{n} está en {comisaria}. Fianza: {fianza}. Traslado a Monteferro el día {traslado}». Lo tienes en Tu banda, en los tuyos detenidos.")],
    "frases_traslado_hoy": [tr("Hoy trasladan a {n} de {comisaria} a la Prisión de Monteferro. Si vas a hacer algo con el furgón, es hoy."),
                            tr("Te avisan de que el furgón que lleva a {n} a Monteferro sale hoy de {comisaria}.")],
    "frases_traslado_perdido": [tr("Has estado fuera y te has perdido el día del traslado de {n}. El furgón sale mañana de {comisaria}: todavía puedes cortarle el paso."),
                                tr("Vuelves y te enteras de que el traslado de {n} era mientras no estabas. El furgón sale mañana de {comisaria}; aún llegas a tiempo.")],
    "frases_trasladado": [tr("{n} ya está en la Prisión de Monteferro. Desde allí, o un abogado o esperar."),
                          tr("Han trasladado a {n} a Monteferro. Ahora solo un abogado le saca antes de tiempo.")],
    "frases_fianza": [tr("Pagas la fianza en el mostrador. Al rato se abre la puerta de los calabozos y sale {n}, frotándose las muñecas: «Sabía que vendrías»."),
                      tr("Firmas, pagas y esperas en el banco del pasillo. {n} sale con una bolsa de plástico con sus cosas y te da un abrazo que no se acaba.")],
    "frases_abogado": [tr("{abogado} se pone con lo de {n}. Mañana estará en la calle."), tr("{abogado} coge el caso de {n}: «Mañana lo tienes fuera, déjamelo a mí»."),],
    "frases_oficio": [tr("La abogada de oficio coge el caso de {n}, entre otros veinte. Saldrá antes, pero no mañana."),],
    "frases_sale_espera": [tr("{n} ha salido por su cuenta, sin que nadie fuera a buscarle. Se le nota dolido: «Ya veo lo que valgo para ti»."),
                           tr("Sueltan a {n}. Vuelve a la banda sin decir mucho, y los demás toman nota de que nadie movió un dedo por él.")],
    "frases_sale_ayuda": [tr("{n} vuelve a la banda. Ya está libre.")],
    "frases_se_va": [tr("{n} no vuelve: dice que con quien deja tirados a los suyos no quiere saber nada. Se va de la banda."),
                     tr("{n} sale de la cárcel y se va con otros. Contigo, dice, se acabó.")],
    "frases_furgon": [tr("El furgón que lleva a {n} sale de {comisaria} hacia Monteferro. Llega a {lugar} antes que él, en {minutos} minutos, y córtale el paso."),],
    "frases_furgon_para": [tr("El furgón frena en seco: le habéis cortado el paso. Los agentes del traslado se bajan con las armas en la mano.")],
    "frases_comisaria": [tr("Vas a por {n} a {comisaria}. Dentro hay agentes armados: acaba con ellos y abre los calabozos."),],
    "frases_rescate": [tr("Abres la puerta y sale {n}, esposado todavía, con una sonrisa de oreja a oreja: «¡Esto no se me olvida en la vida!». La banda entera lo va a contar durante años."),
                       tr("{n} salta afuera: «¡Sabía que no me dejarías ahí!». Ahora, a correr: toda la policía viene a por vosotros.")],
    "frases_banda_alegra": [tr("Los tuyos lo celebran: con un jefe así, se juegan el cuello a gusto.")],
    "frases_banda_dolida": [tr("En la banda se comenta que dejaste tirado a {n}. No sienta bien.")],
}, cero=("libera_banda", "rescate_banda", "abandono_banda", "abandono_lealtad", "se_va_lealtad", "rescate_fama", "fianza_nivel", "traslado_dias", "oficio_pct"))


def activo(p):
    """¿Va lo de sacar a los tuyos? Con la opción y sin conexión: en un servidor la banda la lleva el servidor."""
    return bool(p.cfg["detenidos_banda"]) and contenido.permite(p, "detenidos")


def euros_txt(n):
    return tr("1 euro") if int(n) == 1 else tr("{n} euros").format(n=int(n))


class Detenidos:
    """Mixin de Partida."""

    def det_activo(self):
        return activo(self)

    def det_lista(self):
        """Los tuyos que están detenidos ahora y se pueden sacar: [ficha]."""
        return [f for f in self.banda_fichas() if isinstance(f.get("det"), dict)]

    def det_comisaria(self):
        """La comisaría a la que se lo llevan: la más cercana de esta localidad; si aquí no hay, la de la localidad más
        cercana por carretera, y si no, la de Puerto Bravo. Tu banda es del presente: aunque estés en otra época (New
        Calder, 1929), se lo llevan a una comisaría de hoy (1.8.4, foro: acababa en la de 1929)."""
        from . import epocas
        base = epocas.mapa_presente(self)
        hoy = [l for l in self.lugares.values() if l.tipo == "comisaria" and epocas.del_presente(self, l)]
        cand = [l for l in hoy if l.mapa == base.id]
        if cand:
            x, y = self.pos() if base is self.mundo else (cand[0].x, cand[0].y)
            return min(cand, key=lambda l: (l.x - x) ** 2 + (l.y - y) ** 2)
        km = self.km_por_tierra(base.id)
        cerca = [l for l in hoy if l.mapa in km]
        if cerca:
            return min(cerca, key=lambda l: (km[l.mapa], l.id))
        return next((l for l in hoy if l.mapa == "puerto_bravo"), hoy[0] if hoy else None)

    def det_detener(self, f, motivo=""):
        """Le acaban de detener (ya tiene su baja de siempre): con la opción, se queda dentro hasta que hagas algo."""
        if not self.det_activo() or not isinstance(f, dict):
            return False
        from .banda_propia import rango_de
        c = self.det_comisaria()
        espera = random.randint(*sorted((AJ.entero("espera_min"), AJ.entero("espera_max"))))
        fianza = int(round((AJ("fianza_base") + AJ("fianza_nivel") * rango_de(f)["nivel"]) / 10.0) * 10)
        f["det"] = {"dia": self.dia, "sale": self.dia + espera, "fianza": fianza, "traslado": self.dia + AJ.entero("traslado_dias"),
                    "comisaria": c.id if c is not None else "", "motivo": str(motivo or ""), "ayuda": "", "prision": False,
                    "visto": self.dia}
        f["baja"] = self.dia + espera - 1
        f["detenido"] = True
        f["tarea"] = ""
        self.j.stats["banda_detenciones"] = self.j.stats.get("banda_detenciones", 0) + 1
        self.son("movil", cat="interfaz", vol=0.6)
        self.decir(AJ.frase("frases_aviso", n=f["n"], comisaria=self.det_comisaria_nombre(f), fianza=euros_txt(fianza), traslado=f["det"]["traslado"]))
        return True

    def det_comisaria_nombre(self, f):
        l = self.lug((f.get("det") or {}).get("comisaria"))
        return self.nombre_lugar(l) if l is not None else tr("la comisaría")

    def det_fianza(self, f):
        """La fianza de hoy: en prisión, ya trasladado, sale más cara."""
        d = f["det"]
        return int(d["fianza"] * (AJ("fianza_pct_prision") / 100.0 if d.get("prision") else 1.0))

    def det_estado_txt(self, f):
        d = f["det"]
        dias = max(0, int(d["sale"]) - self.dia)
        if d.get("ayuda") == "abogado":
            return tr("{n}: su abogado le saca mañana").format(n=f["n"])
        donde = tr("en la Prisión de Monteferro") if d.get("prision") else tr("en el calabozo de {c}").format(c=self.det_comisaria_nombre(f))
        traslado = "" if d.get("prision") else (tr(", lo trasladan hoy") if d["traslado"] == self.dia else tr(", lo trasladan el día {d}").format(d=d["traslado"]))
        return tr("{n}, {donde}{traslado}. Fianza: {fianza}. Si nadie hace nada, sale en {dias} días").format(
            n=f["n"], donde=donde, traslado=traslado, fianza=euros_txt(self.det_fianza(f)), dias=dias)

    # ------------------------------------------------------------------ sacarle
    def _det_libre(self, f, como):
        """Sale ya. `como`: fianza, abogado, rescate o espera. Sube o baja la lealtad según cómo ha salido."""
        f.pop("det", None)
        f.pop("detenido", None)
        f["baja"] = self.dia - 1
        st = self.j.stats
        if como in ("fianza", "abogado", "rescate"):
            sube, grupo = (AJ.entero("rescate_lealtad"), AJ.entero("rescate_banda")) if como == "rescate" else (AJ.entero("libera_lealtad"), AJ.entero("libera_banda"))
            f["lealtad"] = min(100, int(f.get("lealtad", 50)) + sube)
            for o in self.banda_fichas():
                if o is not f:
                    o["lealtad"] = min(100, int(o.get("lealtad", 50)) + grupo)
            st["banda_liberados"] = st.get("banda_liberados", 0) + 1
            if como == "rescate":
                st["banda_rescates"] = st.get("banda_rescates", 0) + 1
                self.cambiar_reputacion(AJ.entero("rescate_fama"))
            return AJ.frase("frases_banda_alegra") if grupo else ""
        f["lealtad"] = max(0, int(f.get("lealtad", 50)) - AJ.entero("abandono_lealtad"))
        for o in self.banda_fichas():
            if o is not f:
                o["lealtad"] = max(0, int(o.get("lealtad", 50)) - AJ.entero("abandono_banda"))
        st["banda_abandonados"] = st.get("banda_abandonados", 0) + 1
        if f["lealtad"] < AJ.entero("se_va_lealtad"):
            texto = AJ.frase("frases_se_va", n=f["n"])
            self.banda_echar(f["id"])
            return texto
        return AJ.frase("frases_sale_espera", n=f["n"]) + (" " + AJ.frase("frases_banda_dolida", n=f["n"]) if AJ.entero("abandono_banda") else "")

    def det_aqui(self, f, l):
        """¿Está detenido en este lugar (la comisaría donde estás)?"""
        d = f.get("det") or {}
        return l is not None and not d.get("prision") and d.get("comisaria") == l.id and d.get("ayuda") != "abogado"

    def det_pagar_fianza(self, f):
        """En persona, en la comisaría donde está. (bien, texto)"""
        if not isinstance(f.get("det"), dict):
            return False, ""
        n = self.det_fianza(f)
        if not self.pagar(n):
            return False, ""
        self.son("calabozo_puerta", cat="interfaz", vol=0.8)
        texto = AJ.frase("frases_fianza", n=f["n"])
        extra = self._det_libre(f, "fianza")
        return True, (texto + " " + extra).strip()

    def det_abogados(self):
        """Los abogados que se pueden mandar: los de justicia.py, con sus honorarios."""
        from . import justicia
        return list(justicia.ABOGADOS)

    def det_honorarios(self, a):
        return int(round(int(a.get("precio", 0)) * AJ("abogado_pct") / 100.0))

    def det_mandar_abogado(self, f, a):
        """Desde el móvil: el de pago le saca mañana (fianza y honorarios); el de oficio, gratis, acorta la espera."""
        d = f.get("det")
        if not isinstance(d, dict) or d.get("ayuda"):
            return False, tr("Ya tiene quien se ocupe de su caso.")
        if not int(a.get("precio", 0)):
            quedan = max(1, int(round((int(d["sale"]) - self.dia) * AJ("oficio_pct") / 100.0)))
            d["sale"] = self.dia + quedan
            d["ayuda"] = "oficio"
            f["baja"] = d["sale"] - 1
            self.son("movil", cat="interfaz", vol=0.5)
            return True, AJ.frase("frases_oficio", n=f["n"]) + " " + tr("Sale en {d} días.").format(d=quedan)
        total = self.det_fianza(f) + self.det_honorarios(a)
        if not self.jus_cobrar(total):                          # por transferencia: del bolsillo y, si no llega, del banco
            return False, ""
        d["sale"] = self.dia + 1
        d["ayuda"] = "abogado"
        f["baja"] = self.dia
        return True, AJ.frase("frases_abogado", n=f["n"], abogado=a["nombre"][:1].upper() + a["nombre"][1:]) + " " + tr("Pagas {e} entre fianza y honorarios.").format(e=euros_txt(total))

    def det_puede_asaltar(self, f, cual):
        """'' si se puede asaltar el furgón (solo el día del traslado) o la comisaría (antes del traslado); si no, por qué."""
        d = f.get("det")
        if not isinstance(d, dict):
            return tr("Ya no está detenido.")
        if d.get("prision") or d.get("ayuda") == "abogado":
            return tr("Ya está en Monteferro: de allí no se le saca a tiros.") if d.get("prision") else tr("Su abogado le saca mañana.")
        if cual == "furgon" and d["traslado"] != self.dia:
            return tr("El furgón sale el día {d}, no hoy.").format(d=d["traslado"])
        if self.lug(d.get("comisaria")) is None:
            return tr("No se sabe en qué comisaría está.")
        if self.mision or self.trabajo or getattr(self, "guerra", None) or getattr(self, "golpe", None):
            return tr("Termina antes lo que tienes entre manos.")
        return ""

    def det_asaltar(self, f, cual):
        """Una misión jugada: cortar el paso al furgón del traslado o entrar en la comisaría. Al salir bien, sale."""
        motivo = self.det_puede_asaltar(f, cual)
        if motivo:
            self.app.son("error")
            self.decir(motivo, True)
            return False
        from . import gente as G
        c = self.lug(f["det"]["comisaria"])
        bid = f["id"]

        def hecho():
            g = self.banda_ficha(bid)
            if g is None or not isinstance(g.get("det"), dict):
                return
            self.son("calabozo_puerta", cat="interfaz", vol=0.8)
            texto = AJ.frase("frases_rescate", n=g["n"])
            extra = self._det_libre(g, "rescate")
            self.decir((texto + " " + extra).strip())
        if cual == "furgon":
            cruce = self._det_punto_furgon(c)
            agentes = [G.grupo("agente", AJ.entero("furgon_agentes"), tipo=tr("Agente del traslado"), arma="pistola", salud=90)]
            m = {"id": "rescate_furgon", "titulo": tr("El furgón de {n}").format(n=f["n"]), "lugar": c.id, "contador": "rescates_furgon", "al_completar": hecho,
                 "pasos": [
                     {"tipo": "ir", "lugar": cruce.id, "limite": AJ.entero("furgon_minutos") * 60,
                      "texto": AJ.frase("frases_furgon", n=f["n"], comisaria=c.nombre, lugar=cruce.nombre, minutos=AJ.entero("furgon_minutos"))},
                     {"tipo": "eliminar", "lugar": cruce.id, "ya": True, "texto": AJ.frase("frases_furgon_para"), "enemigos": agentes},
                     {"tipo": "recoger", "lugar": cruce.id, "objeto": tr("La puerta trasera del furgón"), "texto": tr("No queda ningún agente en pie. Abre la puerta trasera del furgón.")},
                     {"tipo": "policia", "nivel": max(1, AJ.entero("furgon_busqueda")), "texto": tr("¡Toda la policía viene hacia aquí! Despístala con {n}.").format(n=f["n"])}],
                 "recompensa": {"dinero": 0}}
        else:
            agentes = [G.grupo("agente", max(1, AJ.entero("comisaria_agentes") - 2), tipo=tr("Agente de guardia"), arma="pistola", salud=90),
                       G.grupo("agente_escopeta", 2, tipo=tr("Agente con escopeta"), arma="escopeta", salud=100)]
            m = {"id": "rescate_comisaria", "titulo": tr("Sacar a {n} de {c}").format(n=f["n"], c=c.nombre), "lugar": c.id, "contador": "rescates_comisaria", "al_completar": hecho,
                 "pasos": [
                     {"tipo": "eliminar", "lugar": c.id, "texto": AJ.frase("frases_comisaria", n=f["n"], comisaria=c.nombre), "enemigos": agentes},
                     {"tipo": "recoger", "lugar": c.id, "objeto": tr("Las llaves de los calabozos"), "texto": tr("La guardia está en el suelo. Coge las llaves de los calabozos y abre.")},
                     {"tipo": "policia", "nivel": max(1, AJ.entero("comisaria_busqueda")), "texto": tr("¡Han dado la alarma! Despista a la policía con {n}.").format(n=f["n"])}],
                 "recompensa": {"dinero": 0}}
        self.delito(3, tr("asalto a un traslado de presos") if cual == "furgon" else tr("asalto a una comisaría"), siempre=True)
        self.son("furgon_traslado" if cual == "furgon" else "sirena", cat="interfaz", vol=0.6)
        self._empezar_repetible(m)
        return True

    def _det_punto_furgon(self, c):
        """Dónde se le corta el paso al furgón: un lugar de la misma localidad, ni muy cerca ni muy lejos de la comisaría."""
        cand = [l for l in self.mapas[c.mapa].lugares.values() if l.id != c.id and l.tipo not in ("salida", "muelle", "embarcadero", "comisaria") and "xy" not in l.d]
        if not cand:
            return c
        cand.sort(key=lambda l: abs(((l.x - c.x) ** 2 + (l.y - c.y) ** 2) ** 0.5 - 220))
        return random.choice(cand[:4])

    # ------------------------------------------------------------------ cada medianoche
    def dia_detenidos(self):
        if not self.det_activo():
            return
        avisos = []
        for f in list(self.det_lista()):
            d = f["det"]
            visto = int(d.get("visto", d.get("dia", self.dia)))
            d["visto"] = self.dia
            if self.dia >= int(d["sale"]):
                if d.get("ayuda") in ("abogado", "oficio"):
                    texto = self._det_libre(f, "abogado")
                    avisos.append((AJ.frase("frases_sale_ayuda", n=f["n"]) + " " + texto).strip())
                else:
                    avisos.append(self._det_libre(f, "espera"))
                continue
            if not d.get("prision") and self.dia > int(d["traslado"]) and d.get("ayuda") != "abogado":
                if self.dia - visto > 1:
                    # el jugador no estaba cuando salía el furgón: se le da un día más para poder asaltarlo
                    d["traslado"] = self.dia + 1
                    avisos.append(AJ.frase("frases_traslado_perdido", n=f["n"], comisaria=self.det_comisaria_nombre(f)))
                    continue
                d["prision"] = True
                avisos.append(AJ.frase("frases_trasladado", n=f["n"]))
            elif not d.get("prision") and self.dia == int(d["traslado"]) and d.get("ayuda") != "abogado":
                avisos.append(AJ.frase("frases_traslado_hoy", n=f["n"], comisaria=self.det_comisaria_nombre(f)))
        if avisos:
            self.son("movil", cat="interfaz", vol=0.5)
        for t in avisos:
            if t:
                self.decir(t)

    def det_quitar_sin_opcion(self):
        """Con la opción apagada, los que estaban detenidos vuelven como antes: su baja de siempre, sin más."""
        for f in self.banda_fichas():
            if isinstance(f.get("det"), dict):
                f["baja"] = min(int(f.get("baja", 0)), self.dia + 3)
                f.pop("det", None)


# ====================================================================== los menús
def opciones_banda(p, Menu, Opcion, refrescar=None):
    """La opción que se añade a Tu banda: los tuyos detenidos."""
    if not p.det_activo():
        return []

    def txt():
        n = len(p.det_lista())
        return tr("Los tuyos detenidos: {n}").format(n=n) if n else tr("Los tuyos detenidos: nadie")
    return [Opcion(txt, lambda: menu_detenidos(p, Menu, Opcion, refrescar),
                   ayuda=tr("Quién de los tuyos está en el calabozo o en Monteferro. Puedes pagar su fianza en la comisaría, mandarle un abogado, esperar a que salga o ir a por él: "
                            "el furgón del traslado o la comisaría. Sacarle sube su lealtad y la de la banda; dejarle tirado las baja."))]


def menu_detenidos(p, Menu, Opcion, refrescar=None):
    app = p.app

    def ops():
        lista = [Opcion(lambda f=f: p.det_estado_txt(f), lambda f=f: menu_uno(p, f, Menu, Opcion, lambda: (m.refrescar(False), refrescar and refrescar())),
                        ayuda=tr("Intro abre lo que puedes hacer por él.")) for f in p.det_lista()]
        if not lista:
            lista.append(Opcion(tr("No hay nadie de los tuyos detenido"), ayuda=tr("Cuando detengan a alguno, te llegará un aviso al móvil.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Los tuyos detenidos"), ops)
    app.abrir(m)


def menu_uno(p, f, Menu, Opcion, refrescar=None):
    app = p.app

    def hecho(ok, texto):
        if texto:
            if not ok:
                app.son("error")
            app.decir(texto, True)
        if ok:
            app.cerrar(m)
            if refrescar:
                refrescar()

    def abogados():
        def mandar(a):
            def g():
                app.cerrar(ma)
                hecho(*p.det_mandar_abogado(f, a))
            return g
        lista = []
        for a in p.det_abogados():
            nombre = a["nombre"][:1].upper() + a["nombre"][1:]
            if int(a.get("precio", 0)):
                total = p.det_fianza(f) + p.det_honorarios(a)
                lista.append(Opcion(tr("{a}: le saca mañana. {e} entre fianza y honorarios").format(a=nombre, e=euros_txt(total)), mandar(a),
                                    ayuda=(a.get("desc") or "") + " " + tr("Se paga por transferencia: del bolsillo y, si no llega, del banco.")))
            else:
                lista.append(Opcion(tr("{a}: gratis, pero solo acorta la espera").format(a=nombre), mandar(a),
                                    ayuda=tr("La espera se queda en la mitad, más o menos. No cuenta como dejarle tirado.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(ma)))
        ma = Menu(app, tr("¿Qué abogado le mandas a {n}?").format(n=f["n"]), lista)
        app.abrir(ma)

    def asaltar(cual):
        def g():
            if p.det_asaltar(f, cual):
                while app.pila and app.pila[-1] is not p:
                    app.cerrar(app.pila[-1])
        return g

    def ops():
        d = f.get("det") or {}
        lista = [Opcion(p.det_estado_txt(f), ayuda=tr("Lo que pidió el juez y lo que pasará si no haces nada."))]
        if not d:
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        lista.append(Opcion(tr("Pagar su fianza: en persona, en {c}").format(c=p.det_comisaria_nombre(f)) if not d.get("prision") else
                            tr("Pagar su fianza: ya está en Monteferro, solo con un abogado"),
                            lambda: (app.son("error"), app.decir(tr("La fianza se paga en el mostrador de la comisaría donde está: ve allí y entra."), True)),
                            ayuda=tr("En la comisaría, en su mostrador, aparece la opción de pagar su fianza. Sale contigo.")))
        if d.get("ayuda") != "abogado":
            lista.append(Opcion(tr("Mandarle un abogado"), abogados,
                                ayuda=tr("Desde aquí mismo. El de pago le saca mañana; el de oficio no cobra, pero solo acorta la espera.")))
            motivo = p.det_puede_asaltar(f, "furgon")
            lista.append(Opcion(tr("Asaltar el furgón del traslado") + (". " + motivo if motivo else ""), asaltar("furgon"), callado=True,
                                ayuda=tr("Solo el día del traslado. Una misión: llegas antes que el furgón, acabas con los agentes, abres la puerta y despistas a la policía. "
                                         "Si sale bien, su lealtad y la de la banda suben mucho.")))
            motivo = p.det_puede_asaltar(f, "comisaria")
            lista.append(Opcion(tr("Asaltar la comisaría") + (". " + motivo if motivo else ""), asaltar("comisaria"), callado=True,
                                ayuda=tr("Antes del traslado. Más agentes y más búsqueda que el furgón, pero se puede hacer cualquier día.")))
        lista.append(Opcion(tr("Esperar a que salga"), lambda: app.cerrar(m),
                            ayuda=tr("No haces nada: sale solo al cabo de los días que quedan, pero se lo toma mal, y la banda también. Si ya está muy quemado, se va.")))
        return lista
    m = Menu(app, tr("{n}, detenido").format(n=f["n"]), ops)
    app.abrir(m)


def opciones_comisaria(p, l, Menu, Opcion, refrescar=None):
    """En el mostrador de la comisaría: pagar la fianza de los tuyos que estén aquí."""
    if not p.det_activo():
        return []
    ops = []
    for f in p.det_lista():
        if not p.det_aqui(f, l):
            continue

        def pagar(f=f):
            ok, texto = p.det_pagar_fianza(f)
            if texto:
                p.app.decir(texto, True)
            if ok and refrescar:
                refrescar()
        ops.append(Opcion(lambda f=f: tr("Pagar la fianza de {n}: {e}").format(n=f["n"], e=euros_txt(p.det_fianza(f))), pagar, callado=True,
                          ayuda=tr("Uno de los tuyos está en el calabozo de aquí. Pagas y sale contigo: su lealtad y la de la banda suben.")))
    return ops
