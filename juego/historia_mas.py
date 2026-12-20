"""Historia y relaciones (1.8.6, issues 145, 147 y 141): de dónde vienes, con quién te llevas y las historias que se generan.

- Tu origen: los primeros días, en el móvil, eliges de dónde vienes (el barrio, una familia de pescadores, el ejército,
  recién llegad[o|a] o una familia con dinero). Cada origen da lo suyo: algo de dinero, una habilidad, fama o prestigio.
- Tus relaciones: en el móvil, cada persona importante (tu pareja, tu familia, los tuyos de la banda, los contactos de la
  cárcel) en cinco ejes: confianza, cariño, respeto, miedo y deuda.
- El árbol de familia y el heredero: tus padres y hermanos, tu pareja y tus hijos. Con una hija o un hijo mayor de edad
  hay dos caminos (1.8.9). Llevar también su vida: pasa a ser otra de tus vidas, con lo suyo, y tú sigues siendo quien
  eras; se vuelve desde el móvil, en Protagonistas. O pasarle el testigo y retirarte: sigues jugando como esa persona,
  con su edad y su aspecto, con lo que le dejas (menos la parte del impuesto), y quien eras queda en su familia como su
  madre o su padre. Esto no se deshace y pide confirmación.
- Casos de investigación: un detective privado te pasa casos. Hablas con tres testigos que cuentan el mismo suceso desde
  su punto de vista: uno dice la verdad, otro recuerda mal un detalle y otro miente por proteger a alguien. Comparas y
  señalas al culpable.
- Historias que se generan: cadenas de encargos de tres a cinco pasos, uno por día, hechos con plantillas (alguien que
  pide ayuda, un sitio al que ir, lo que pasa allí). Sirven también como capítulos cuando acabas la historia.
- Cuartos que cuentan una historia: al robar en una casa, cada habitación deja ver algo de quien vive allí.
- Sucesos en dominó: van en las reglas del mundo (reglas.py), con reglas que lanzan eventos que otras escuchan.

Las plantillas, los orígenes y las frases están en los datos (evolucion.json, ajuste_historia_mas) y en el editor. Cada
parte con su opción (Opciones, Vida, reputación y consecuencias). Solo sin conexión. Subsistema p.sis.historia_mas; el
estado en j.historia_mas.
"""
import random
import re

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from .familia_prota import parentesco_txt

AJ = Ajustes("historia_mas", {
    "origen_dias": 7, "impuesto_herencia": 20, "caso_paga": 600, "caso_fama": 1, "caso_fallo_animo": 5,
    "cadena_pasos_min": 3, "cadena_pasos_max": 5, "cadena_paga": 900, "cadena_pct": 15,
}, {
    "origenes": [tr("barrio|Del Barrio Viejo: creciste en la calle y la calle te conoce.|fama|3"),
                 tr("pescadores|De una familia de pescadores: el mar no tiene secretos para ti.|habilidad|pesca"),
                 tr("ejercito|Del ejército: disciplina y buena puntería.|habilidad|punteria"),
                 tr("llegado|Recién llegad[o|a]: nadie te conoce, y eso a veces es bueno.|dinero|1500"),
                 tr("dinero|De una familia con dinero: te dejan una ayuda para empezar.|dinero|5000")],
    "nombres": [tr("Marga Ruiz"), tr("Tomás Villar"), tr("Lidia Soto"), tr("Ramón Peña"), tr("Inés Calvo"), tr("Fermín Gil"), tr("Celia Mora"), tr("Julián Roca")],
    "crimenes": [tr("el robo de un cuadro en una galería"), tr("un incendio en un almacén del puerto"), tr("una caja fuerte vaciada en una notaría"),
                 tr("un coche de lujo desaparecido de un garaje")],
    "detalles": [tr("una chaqueta roja"), tr("una moto negra"), tr("una gorra azul"), tr("un maletín plateado"), tr("una furgoneta blanca")],
    "lugares_cadena": ["bar", "taberna", "hospital", "comisaria", "banco", "tienda", "embarcadero", "hotel"],
    # cómo se dice cada tipo de lugar dentro de un paso, con su artículo: «tipo|cómo se dice» (issue 205)
    "nombres_lugar_cadena": [tr("bar|un bar"), tr("taberna|una taberna"), tr("hospital|un hospital"), tr("comisaria|una comisaría"),
                             tr("banco|un banco"), tr("tienda|una tienda"), tr("embarcadero|un embarcadero"), tr("hotel|un hotel")],
    "plantillas_cadena": [tr("{quien} te pide ayuda: alguien le debe dinero y no da la cara."),
                          tr("{quien} ha perdido el rastro de su hermano y no se fía de la policía."),
                          tr("{quien} quiere saber quién le está saboteando el negocio.")],
    "pasos_cadena": [tr("Ve a {lugar}: allí te esperan con una pista."), tr("Pásate por {lugar}: alguien vio algo."),
                     tr("Habla con quien está en {lugar}."), tr("Recoge un sobre en {lugar}.")],
    "historias_cuarto": [tr("Fotos de una boda en la pared, y una de ellas boca abajo."), tr("Un montón de cartas sin abrir del banco."),
                         tr("Una maleta a medio hacer, como si alguien fuera a irse deprisa."), tr("Dibujos de niños pegados en la nevera."),
                         tr("Un trofeo de pesca polvoriento y una caña rota."), tr("Una cuna vacía, todavía con el precio puesto.")],
    "frases_caso": [tr("Un detective privado te pasa un caso: {crimen}. Hay tres sospechosos y tres testigos.")],
    "frases_acierto": [tr("¡Era {nombre}! El detective te paga {euros} y tu nombre corre por la calle.")],
    "frases_fallo": [tr("No era {nombre}. El verdadero culpable se ha esfumado.")],
    "frases_cadena": [tr("Nueva historia: {texto}")],
    "frases_paso": [tr("Paso {n} de {t}. {texto}")],
    "frases_cadena_fin": [tr("Historia acabada. Te pagan {euros}.")],
    "frases_heredero": [tr("Pasas el testigo. Desde hoy, la vida sigue con {nombre}.")],
}, cero=("cadena_pct", "impuesto_herencia", "caso_fama"))
def nombre_lugar(tipo):
    """Cómo se dice un tipo de lugar dentro de un paso de una historia, con su artículo y en el idioma del juego («una comisaría»).
    El tipo sigue siendo el identificador con el que se comprueba el paso; esto es solo lo que se dice (issue 205)."""
    for v in AJ.lista("nombres_lugar_cadena"):
        clave, _, dicho = str(v).partition("|")
        if clave.strip() == tipo and dicho.strip():
            return dicho.strip()
    return tr(tipo.replace("_", " "))


EJES = (("confianza", tr("confianza")), ("carino", tr("cariño")), ("respeto", tr("respeto")), ("miedo", tr("miedo")), ("deuda", tr("deuda")))
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def nivel_txt(n):
    n = int(n)
    return tr("mucha") if n >= 70 else tr("bastante") if n >= 45 else tr("poca") if n >= 20 else tr("ninguna")


def origenes():
    out = []
    for t in AJ.lista("origenes"):
        partes = [x.strip() for x in re.split(r"\|(?![^\[]*\])", t)]      # sin partir dentro de [o|a]
        if len(partes) >= 4:
            out.append({"id": partes[0], "texto": partes[1], "que": partes[2], "valor": partes[3]})
    return out


@registrar
class HistoriaMas(Subsistema):
    nombre = "historia_mas"

    def conectar(self, eventos):
        eventos.escuchar("evento", self._al_evento)
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self, k):
        return _cfg(self.p, k) is not False and contenido.permite(self.p, "historia_mas")

    def st(self):
        return self.j.historia_mas

    # ------------------------------------------------------------------ el origen
    def elegir_origen(self, o):
        p, st = self.p, self.st()
        if st.origen:
            return tr("Ya elegiste tu origen.")
        st.origen = o["id"]
        if o["que"] == "dinero":
            contenido.ingreso(p, "historias", int(float(o["valor"])))      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.j.dinero += int(float(o["valor"]))
        elif o["que"] == "fama" and hasattr(p, "cambiar_reputacion"):
            p.cambiar_reputacion(float(o["valor"]))
        elif o["que"] == "habilidad" and hasattr(p, "ganar_xp"):
            p.ganar_xp(o["valor"], 300)
        return o["texto"]

    # ------------------------------------------------------------------ las relaciones
    def gente(self):
        """[(nombre, quién es, {eje: 0..100})]: tu pareja, tu familia, los tuyos y los contactos."""
        p, st = self.p, self.st()
        out = []

        def ejes(clave, base):
            e = dict(base)
            for k, v in (st.ajustes.get(clave) or {}).items():
                e[k] = max(0, min(100, int(e.get(k, 0)) + int(v)))
            return e
        if p.j.pareja:
            out.append((p.nombre_social(p.j.pareja, tr("Sin nombre")), tr("tu pareja"), ejes("pareja", {"confianza": 70, "carino": 80, "respeto": 60, "miedo": 5, "deuda": 10})))
        try:
            for x in p.sis.familia_prota.miembros():
                c = int(p.sis.familia_prota.reg(x).get("carino", 60))
                out.append((x["nombre"], x.get("parentesco", ""), ejes("fam:" + x["id"], {"confianza": c, "carino": c, "respeto": 50, "miedo": 0, "deuda": 20})))
        except AttributeError:
            pass
        if p.j.banda and hasattr(p, "banda_fichas"):
            for f in p.banda_fichas():
                le = int(f.get("lealtad", 50))
                out.append((f.get("n", "?"), tr("de tu banda"), ejes("banda:" + str(f.get("id")), {"confianza": le, "carino": le // 2, "respeto": 40 + le // 3,
                                                                                                     "miedo": max(0, 60 - le), "deuda": 0})))
        return out

    def ajustar(self, clave, eje, n):
        a = self.st().ajustes.setdefault(clave, {})
        a[eje] = int(a.get(eje, 0)) + int(n)

    # ------------------------------------------------------------------ el árbol y el heredero
    def arbol(self):
        p = self.p
        lineas = []
        try:
            for x in p.sis.familia_prota.miembros():
                lineas.append(tr("{n}: {p}").format(n=x["nombre"], p=x.get("parentesco", "")))
        except AttributeError:
            pass
        if p.j.pareja:
            lineas.append(tr("{n}: tu pareja").format(n=p.nombre_social(p.j.pareja, tr("Sin nombre"))))
        for h in (p.j.familia or {}).get("hijos", []) if isinstance(p.j.familia, dict) else []:
            if isinstance(h, dict) and h.get("nombre"):
                if h.get("tutela"):                              # un hermano o un sobrino a tu cargo (familia_prota.al_relevo)
                    que = parentesco_txt(h["tutela"], h.get("genero"))
                else:
                    que = tr("tu hija") if h.get("genero") == "m" else tr("tu hijo")
                if self._vida_de(h):
                    que = tr("{h}, otra de tus vidas").format(h=que)
                lineas.append(tr("{n}: {h}").format(n=h["nombre"], h=que))
        return lineas

    def _vida_de(self, h):
        """Si esa hija o ese hijo es otra de tus vidas (llevar_vida), su identificador de protagonista; si no, vacío."""
        v = h.get("vida") if isinstance(h, dict) else None
        p = self.p
        if not v:
            return ""
        ids = {o.get("id") for o in getattr(p, "vp_otros", [])} | {p.vp_prot_id()}
        return v if v in ids else ""

    def candidatos(self):
        """Quien puede tomar el testigo: tus hijas e hijos mayores de edad."""
        p = self.p
        return [{"nombre": h["nombre"], "genero": "m" if h.get("genero") == "m" else "h", "id": h.get("id")}
                for h in p.fam_hijos() if h.get("nombre") and not h.get("tutela") and p.fam_es_adulto(h) and not self._vida_de(h)]

    def vida_motivo(self):
        """Por qué no se puede llevar ahora también la vida de una hija o un hijo, o vacío."""
        p = self.p
        return p.vp_cambio_motivo() or p.vp_crear_motivo()

    def llevar_vida(self, c):
        """Tu hija o tu hijo pasa a ser otra de tus vidas (1.8.9): con su nombre, su edad y su aspecto, su casa si queda
        alguna libre y lo poco que tiene una persona que empieza; tú sigues siendo quien eras, con todo lo tuyo. En su
        familia estás tú, como su madre o su padre, y sus hermanos. Devuelve (vida nueva o None, frase)."""
        from .vida import PROPIO
        p, j = self.p, self.p.j
        motivo = self.vida_motivo()
        h = next((h for h in p.fam_hijos() if h.get("id") == c.get("id")), None)
        if motivo or h is None:
            return None, motivo or tr("Esa persona ya no está en tu familia.")
        edad = p.fam_anios(h)
        aspecto = h.get("aspecto") if isinstance(h.get("aspecto"), dict) else {}
        voces = ("dani", "alex", "sam", "cris")
        voz = getattr(j, "voz", "dani")
        voz = voces[(voces.index(voz) + 1) % len(voces)] if voz in voces else "alex"
        yo = {"id": "vida_" + p.vp_prot_id(), "nombre": f"{j.nombre} {j.apellido}".strip(), "genero": j.genero}
        hermanos = [x for x in p.fam_hijos() if x is not h and x.get("nombre") and not x.get("tutela")]
        carino = int(max(0, min(100, float(h.get("carino", 60) or 60))))

        def ajustar():
            d = p.mv()
            d.update(edad=edad, edad_dia=p.dia, edad_frac=0.0, edad_visto=p.dia)
            p._vs_aspecto_nuevo(aspecto, edad)
            fp = p.sis.familia_prota
            stf = fp.st()
            extra = [x for x in stf.extra if isinstance(x, dict)] if isinstance(stf.extra, list) else []
            extra.append({"id": yo["id"], "nombre": yo["nombre"], "genero": yo["genero"], "rol": "progenitor",
                          "parentesco": parentesco_txt("progenitor", yo["genero"]), "lugar": "",
                          "desc": tr("Otra de tus vidas. Desde el móvil, en Protagonistas, vuelves a llevarla cuando quieras.")})
            stf.gente[yo["id"]] = {"carino": carino, "llamada": -1, "visita": -1, "ultimo": p.dia}
            for x in hermanos:
                extra.append(fp._de_hijo(x, "hermano", parentesco_txt("hermano", x.get("genero"))))
            stf.extra = extra
        o, texto = p.vp_crear({"id": PROPIO, "nombre": h["nombre"], "apellido": j.apellido, "genero": "m" if h.get("genero") == "m" else "h",
                               "voz": voz}, ajustar=ajustar)
        if o is not None:
            h["vida"] = o["id"]
        return o, texto

    def pasar_testigo(self, c):
        """Sigues como tu hija o tu hijo: deja de ser tu hijo, y sus hermanos son tus hermanos (familia_prota.al_relevo)."""
        p, st, j = self.p, self.st(), self.j
        h = next((h for h in p.fam_hijos() if h.get("id") == c.get("id")), None)
        yo = {"nombre": f"{j.nombre} {j.apellido}".strip(), "genero": j.genero, "carino": h.get("carino", 60) if h else 60}
        if h is not None:
            p.fam()["hijos"].remove(h)
            if j.pareja:                                         # la pareja de quien pasa el testigo es tu madre o tu padre
                r = j.relaciones.get(j.pareja)
                if isinstance(r, dict):
                    r["estado"] = "conocida"
                    r["parentesco"] = "progenitor"
                if j.convive == j.pareja:
                    j.convive, j.convive_casa, j.convive_desde = "", "", 0
                j.pareja = ""
            fp = p.sis.familia_prota
            fp.al_relevo("hijo")
            j.personaje = "propio"
            mid = fp._nuevo_id("retirado")                       # quien pasa el testigo no muere: se retira y es tu madre o tu padre (1.8.9)
            extra = [x for x in fp.st().extra if isinstance(x, dict)] if isinstance(fp.st().extra, list) else []
            fp.st().extra = extra + [{"id": mid, "nombre": yo["nombre"], "genero": yo["genero"], "rol": "progenitor",
                                      "parentesco": parentesco_txt("progenitor", yo["genero"]), "lugar": "",
                                      "desc": tr("Te pasó el testigo y se retiró. Le llamas desde el móvil, en tu familia.")}]
            fp.st().gente[mid] = {"carino": int(max(0, min(100, float(yo["carino"] or 60)))), "llamada": -1, "visita": -1, "ultimo": p.dia}
        imp = AJ("impuesto_herencia") / 100.0
        j.dinero = int(j.dinero * (1 - imp))
        j.banco = int(j.banco * (1 - imp))
        st.antes.append(j.nombre)
        j.nombre = c["nombre"]
        if c.get("genero") in ("m", "h"):
            j.genero = c["genero"]
        j.estrellas = 0
        j.salud = j.salud_max
        st.heredero = ""
        if h is not None:
            self._ser_otra_persona(h)
        return AJ.frase("frases_heredero", nombre=c["nombre"])

    def _ser_otra_persona(self, h):
        """Quien toma el testigo es otra persona (1.8.9): con su edad y su aspecto, su voz, su ropa, su cuerpo y su historial,
        y lo que sabe hacer, que es parte de lo que sabía quien se lo pasa (como en el relevo al morir, vida_sigue)."""
        from .entidades import Jugador
        from .vida_sigue import AJV
        from . import genero
        p, j = self.p, self.p.j
        edad = p.fam_anios(h)
        aspecto = h.get("aspecto") if isinstance(h.get("aspecto"), dict) else {}
        base = Jugador()
        for k in p.PERSONAL:
            if hasattr(base, k):
                setattr(j, k, getattr(base, k))
        voces = ("dani", "alex", "sam", "cris")
        voz = getattr(j, "voz", "dani")
        j.voz = voces[(voces.index(voz) + 1) % len(voces)] if voz in voces else "alex"
        j.nombre_dicho = ""
        for k in list(j.hab):
            j.hab[k] = j.hab[k] * AJV("herencia_habilidad")
        j.stats["generacion"] = int(j.stats.get("generacion", 0)) + 1
        d = p.mv()
        d.update(edad=edad, edad_dia=p.dia, edad_frac=0.0, edad_visto=p.dia, pens={}, habitos={}, afronta={}, secuelas={},
                 testamento=None, ropa={}, cotilleos=[], hoy_citas=[])
        genero.poner(j.genero)
        p._vs_aspecto_nuevo(aspecto, edad)
        try:
            from . import vozgen
            vozgen.al_jugar(p)                                   # las frases que dicen tu nombre, con el nombre y la voz de ahora
        except Exception:
            pass

    def menu_testigo(self, c):
        """Lo que se puede hacer con una hija o un hijo mayor de edad: llevar también su vida o pasarle el testigo (1.8.9)."""
        from . import menus_vida_prot
        p, app = self.p, self.p.app
        n = c["nombre"]
        motivo = self.vida_motivo()

        def llevar():
            app.cerrar(m)
            o, texto = self.llevar_vida(c)
            if o is None:
                app.son("error")
                app.decir(texto, True)
                return
            app.decir(texto, True)
            menus_vida_prot.cambiar_a(p, o)

        def confirmar():
            def si():
                app.cerrar(conf)
                app.cerrar(m)
                if app.pila and app.pila[-1] is not None and getattr(app.pila[-1], "titulo", "") == tr("Tu árbol de familia"):
                    app.cerrar(app.pila[-1])
                app.decir(self.pasar_testigo(c), True)
            conf = Menu(app, tr("Pasar el testigo a {n} no se deshace: dejas de jugar como quien eres y sigues como {n}, con lo tuyo menos el impuesto. "
                                "Quien eres ahora no será otra de tus vidas: queda en su familia, retirad[o|a]. ¿Seguir?").format(n=n), [
                Opcion(tr("Sí, pasar el testigo"), si, ayuda=tr("No se deshace. Si te arrepientes, solo te queda cargar una partida guardada de antes.")),
                Opcion(tr("No, volver"), lambda: app.cerrar(conf), ayuda=tr("No pasa nada y vuelves a elegir."))])
            app.abrir(conf)
        ops = []
        if motivo:
            ops.append(Opcion(tr("Llevar también la vida de {n}: ahora no se puede").format(n=n), lambda: (app.son("error"), app.decir(motivo, True)),
                              ayuda=motivo))
        else:
            ops.append(Opcion(tr("Llevar también la vida de {n}").format(n=n), llevar,
                              ayuda=tr("{n} pasa a ser otra de tus vidas, con lo suyo, y tú sigues siendo quien eres, con todo lo tuyo. "
                                       "Vuelves cuando quieras desde el móvil, en Protagonistas. Antes de cambiar te pregunta si guardas.").format(n=n)))
        ops.append(Opcion(tr("Pasar el testigo a {n} y retirarte").format(n=n), confirmar,
                          ayuda=tr("Sigues jugando como {n}, con su edad y su aspecto, y con lo tuyo menos el impuesto. No se deshace: pide confirmación.").format(n=n)))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        m = Menu(app, tr("¿Cómo sigue tu historia con {n}?").format(n=n), ops,
                 intro=tr("Para cambiar entre las vidas que ya llevas, usa el móvil, Protagonistas."))
        app.abrir(m)

    # ------------------------------------------------------------------ casos de investigación
    def nuevo_caso(self, azar=_AZAR):
        st = self.st()
        nombres = azar.sample(AJ.lista("nombres"), 6)
        sospechosos, testigos = nombres[:3], nombres[3:]
        culpable = azar.randrange(3)
        detalle, falso = azar.sample(AJ.lista("detalles"), 2)
        crimen = azar.choice(AJ.lista("crimenes"))
        orden = ["verdad", "recuerda_mal", "miente"]
        azar.shuffle(orden)
        dichos = []
        for t, tipo in zip(testigos, orden):
            if tipo == "verdad":
                d = tr("Vi a {s} salir de allí con {det}. Estoy segur[o|a] de la hora.").format(s=sospechosos[culpable], det=detalle)
            elif tipo == "recuerda_mal":
                d = tr("Me pareció ver a {s} con {det}... aunque era de noche y no lo juraría.").format(s=sospechosos[culpable], det=falso)
            else:
                otro = sospechosos[(culpable + 1) % 3]
                d = tr("Fue {s}, seguro. Yo estaba allí y lo vi todo con {det}.").format(s=otro, det=falso)
            dichos.append({"testigo": t, "dice": d, "tipo": tipo})
        st.caso = {"crimen": crimen, "sospechosos": sospechosos, "culpable": culpable, "testigos": dichos, "detalle": detalle}
        return AJ.frase("frases_caso", rng=azar, crimen=crimen)

    def acusar(self, i):
        p, st = self.p, self.st()
        c = st.caso
        if not c:
            return ""
        nombre = c["sospechosos"][i]
        st.caso = {}
        if i == c["culpable"]:
            n = AJ.entero("caso_paga")
            contenido.ingreso(p, "historias", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.dar_dinero(n)
            if hasattr(p, "cambiar_reputacion"):
                p.cambiar_reputacion(AJ("caso_fama"))
            st.casos += 1
            return AJ.frase("frases_acierto", nombre=nombre, euros=euros(n))
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(-AJ("caso_fallo_animo"))
        return AJ.frase("frases_fallo", nombre=nombre)

    # ------------------------------------------------------------------ historias generadas
    def nueva_cadena(self, azar=_AZAR):
        st = self.st()
        quien = azar.choice(AJ.lista("nombres"))
        n = azar.randint(AJ.entero("cadena_pasos_min"), max(AJ.entero("cadena_pasos_min"), AJ.entero("cadena_pasos_max")))
        plantillas = AJ.lista("pasos_cadena")
        pasos = []
        for _ in range(n):
            k = azar.randrange(len(plantillas))
            pasos.append({"tipo": azar.choice(AJ.lista("lugares_cadena")), "p": k, "texto": plantillas[k]})     # «p»: la plantilla, para decirla en el idioma de ahora
        st.cadena = {"quien": quien, "texto": azar.choice(AJ.lista("plantillas_cadena")).replace("{quien}", quien), "pasos": pasos, "i": 0, "dia": -1}
        return AJ.frase("frases_cadena", rng=azar, texto=st.cadena["texto"]) + " " + self.paso_txt()

    def paso_txt(self):
        c = self.st().cadena
        if not c:
            return ""
        x = c["pasos"][c["i"]]
        plantillas = AJ.lista("pasos_cadena")
        if isinstance(x.get("p"), int) and 0 <= x["p"] < len(plantillas):
            texto = plantillas[x["p"]]
        else:                                                   # una historia de antes de la 1.8.7: su texto traía «un {lugar}»
            texto = x.get("texto", "{lugar}").replace("un {lugar}", "{lugar}")
        return AJ.frase("frases_paso", n=c["i"] + 1, t=len(c["pasos"]), texto=texto.replace("{lugar}", nombre_lugar(x["tipo"])))

    def _al_evento(self, cual="", datos=None, **kw):
        p, st = self.p, self.st()
        c = st.cadena
        if cual != "entra_lugar" or not c or not self.si("historias_generadas"):
            return
        datos = datos or {}
        if datos.get("tipo") != c["pasos"][c["i"]]["tipo"] or int(c.get("dia", -1)) == p.dia:
            return
        c["i"] += 1
        c["dia"] = p.dia                                         # el ritmo: un paso por día
        p.son("mision_ok", cat="interfaz")
        if c["i"] >= len(c["pasos"]):
            n = AJ.entero("cadena_paga")
            st.cadena = {}
            st.cadenas += 1
            contenido.ingreso(p, "historias", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.dar_dinero(n)
            p.decir(AJ.frase("frases_cadena_fin", euros=euros(n)), True)
        else:
            p.decir(self.paso_txt(), True)

    def _al_dia(self, dia=None, azar=_AZAR):
        st = self.st()
        if self.si("historias_generadas") and not st.cadena and azar.random() * 100 < AJ("cadena_pct"):
            t = self.nueva_cadena(azar)
            try:
                self.p.sis.movil.notificar(t)
            except AttributeError:
                pass

    def cuarto(self, azar=_AZAR):
        """robo_casas._registrar: lo que cuenta esta habitación de quien vive en la casa."""
        if not self.si("historias_generadas"):
            return ""
        return azar.choice(AJ.lista("historias_cuarto"))

    # ------------------------------------------------------------------ el móvil
    def opciones_movil(self, Opcion_):
        p = self.p
        if not contenido.permite(p, "historia_mas"):
            return []
        return [Opcion_(tr("Tu historia y tu gente"), self.menu,
                        ayuda=tr("Tu origen, tus relaciones en cinco ejes, tu árbol de familia y el heredero, los casos del detective y las historias en curso."))]

    def menu(self):
        p, st = self.p, self.st()

        def decir(fn):
            def f():
                t = fn()
                if t:
                    p.app.decir(t, True)
                m.refrescar(False)
            return f

        def lista_menu(titulo, opciones):
            def f():
                sm = Menu(p.app, titulo, opciones() + [Opcion(tr("Volver"), lambda: p.app.cerrar(sm))])
                p.app.abrir(sm)
            return f

        def ops():
            lista = []
            if self.si("origen") and not st.origen and p.dia <= AJ.entero("origen_dias"):
                lista.append(Opcion(tr("Elegir tu origen"), lista_menu(tr("¿De dónde vienes?"), lambda: [
                    Opcion(o["texto"], (lambda o=o: (p.app.cerrar(p.app.pila[-1]), p.app.decir(self.elegir_origen(o), True))),
                           ayuda=tr("Solo se elige una vez.")) for o in origenes()]), ayuda=tr("Solo los primeros días. Cada origen da lo suyo.")))
            if self.si("relaciones"):
                lista.append(Opcion(tr("Tus relaciones"), lista_menu(tr("Tus relaciones"), lambda: [
                    Opcion(tr("{n}, {q}: ").format(n=n, q=q) + ", ".join(tr("{e} {v}").format(e=nom, v=nivel_txt(e.get(k, 0))) for k, nom in EJES),
                           ayuda=tr("Confianza, cariño, respeto, miedo y deuda.")) for n, q, e in self.gente()] or [Opcion(tr("Aún no hay nadie importante en tu vida."), ayuda=tr("Tu pareja, tu familia y los tuyos aparecerán aquí."))]),
                                    ayuda=tr("Cada persona importante en cinco ejes.")))
                lista.append(Opcion(tr("Tu árbol de familia"), lista_menu(tr("Tu árbol de familia"), lambda: [Opcion(t, ayuda=tr("Alguien de tu familia.")) for t in self.arbol()] + [
                    Opcion(tr("Seguir con {n}").format(n=c["nombre"]), (lambda c=c: self.menu_testigo(c)),
                           ayuda=tr("Llevar también su vida, que se puede deshacer, o pasarle el testigo y retirarte, que no.")) for c in self.candidatos()]),
                                    ayuda=tr("Tus padres y hermanos, tu pareja y tus hijos. Con hijos mayores de edad, puedes llevar también su vida o seguir con tu heredero.")))
            if self.si("casos_investigacion"):
                if not st.caso:
                    lista.append(Opcion(tr("Pedir un caso al detective"), decir(self.nuevo_caso), ayuda=tr("Tres testigos, tres versiones, un culpable.")))
                else:
                    c = st.caso
                    lista.append(Opcion(tr("El caso: {c}").format(c=c["crimen"]), lista_menu(tr("Los testigos"), lambda: [
                        Opcion(tr("{t}: «{d}»").format(t=x["testigo"], d=x["dice"]), ayuda=tr("Uno dice la verdad, otro recuerda mal, otro miente.")) for x in st.caso.get("testigos", [])]),
                                        ayuda=tr("Lo que dice cada testigo.")))
                    lista.append(Opcion(tr("Señalar al culpable"), lista_menu(tr("¿Quién fue?"), lambda: [
                        Opcion(s, (lambda i=i: (p.app.cerrar(p.app.pila[-1]), p.app.decir(self.acusar(i), True))), ayuda=tr("Piénsalo bien: solo hay una oportunidad."))
                        for i, s in enumerate(st.caso.get("sospechosos", []))]), ayuda=tr("Uno de los tres sospechosos.")))
            if self.si("historias_generadas"):
                if st.cadena:
                    lista.append(Opcion(lambda: tr("Historia en curso: {t} {p}").format(t=st.cadena.get("texto", ""), p=self.paso_txt()), ayuda=tr("Un paso por día.")))
                else:
                    lista.append(Opcion(tr("Buscar una historia nueva"), decir(self.nueva_cadena), ayuda=tr("Alguien que necesita algo, en unos cuantos pasos.")))
            lista.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
            return lista
        m = Menu(p.app, tr("Tu historia y tu gente"), ops)
        p.app.abrir(m)


def opciones(si_no):
    return [si_no("origen", tr("Tu origen"),
                  tr("Con sí, que es lo de serie, los primeros días eliges en el móvil de dónde vienes, y cada origen da lo suyo. Con no, no se elige.")),
            si_no("relaciones", tr("Tus relaciones y tu árbol de familia"),
                  tr("Con sí, que es lo de serie, en el móvil ves a cada persona importante en cinco ejes (confianza, cariño, respeto, miedo y deuda), tu árbol de "
                     "familia y, con hijos, puedes pasar el testigo y seguir con tu heredero. Con no, no sale.")),
            si_no("casos_investigacion", tr("Casos de investigación"),
                  tr("Con sí, que es lo de serie, un detective privado te pasa casos: tres testigos cuentan el mismo suceso, uno dice la verdad, otro recuerda mal y otro "
                     "miente. Señalas al culpable. Con no, no hay casos.")),
            si_no("historias_generadas", tr("Historias que se generan"),
                  tr("Con sí, que es lo de serie, de vez en cuando alguien te pide ayuda en una historia de unos cuantos pasos, uno por día, y las casas que robas "
                     "cuentan algo de quien vive en ellas. Con no, no salen."))]
