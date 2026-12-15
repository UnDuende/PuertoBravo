"""La academia de policía: la formación antes de la placa, como una carrera más.

Es un subsistema (p.sis.academia_policia) al que llama el menú de la comisaría (agente.py, opciones_comisaria) cuando
aún no eres agente. Con la opción «De agente, cómo se entra en la policía» en una de las academias:

- Te matriculas en cualquier comisaría, con lo mismo que pedía el ingreso: que los vecinos te aprecien algo, que no te
  busquen y que no tengas antecedentes en vigor. Se paga la matrícula (la tarifa academia_policia).
- Una clase al día, de día, en la academia de la comisaría: cada una con su tema y unas horas (normas, la emisora, dar el
  alto, conducir en persecución, el tiro, primeros auxilios...). Lo que aprendes prepara las pruebas.
- Al acabar las clases, tres pruebas: la teórica (unas preguntas, de los datos), la física y la de tiro (que salen
  mejor cuanto más preparad[o|a] vas, y también con tu aguante y tu puntería). Si suspendes una, la repites otro día.
- Con las tres aprobadas, juras el cargo y eres agente en prácticas, como con el ingreso directo.

Quien ya pasó por la academia y deja la placa vuelve por el ingreso directo, con su curso de unas horas. Con la opción en
«directo», como antes: un curso de unas horas y la placa. Lo que llevas se guarda en j.policia_equipo.academia. Los
números, las frases y las preguntas, en vida.json, sección policia_academia. Solo jugando en solitario, como el oficio.
"""
import random

from .i18n import tr
from .ajustes import Ajustes, quien_es
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

MODOS = ("directo", "corta", "normal", "larga")
PRUEBAS = ("teorica", "fisica", "tiro")

AJ = Ajustes("policia_academia", {
    "dias_corta": 3, "dias_normal": 5, "dias_larga": 10, "clase_horas": 6, "clase_desde": 8, "clase_hasta": 16,
    "prueba_horas": 2, "n_preguntas": 4, "aciertos": 3, "repetir_dias": 1,
    "fisica_base": 45, "fisica_prep": 45, "fisica_nivel": 3, "fisica_herido": 25,
    "tiro_base": 40, "tiro_prep": 45, "tiro_nivel": 3, "jura_prestigio": 3,
}, {
    "instructores": [tr("la instructora Salcedo"), tr("el instructor Brea"), tr("la subinspectora Lago"), tr("el oficial Arranz")],
    "temas": [tr("las normas del cuerpo y el trato con la gente"), tr("la emisora y cómo se acude a un aviso"), tr("dar el alto y reducir sin hacer más daño del necesario"),
              tr("conducir en persecución y parar a un conductor"), tr("el tiro: seguridad, posturas y puntería"), tr("primeros auxilios en la calle"),
              tr("los derechos del detenido y el traslado a comisaría"), tr("la cámara corporal, los informes y asuntos internos"),
              tr("defensa personal y esposar a quien se resiste"), tr("patrullar en pareja: órdenes y señales por la emisora")],
    "frases_matricula": [tr("Te matriculas en la academia de policía. Son {dias} días de clase, uno al día, que empiezan entre las {desde} y las {hasta}, y al final tres "
                            "pruebas: la teórica, la física y la de tiro. Con las tres aprobadas, juras el cargo y te dan la placa.")],
    "frases_clase": [tr("Clase {n} de {total}: {tema}. {instructor} explica, practicáis en el patio y salís {horas} horas después."),
                     tr("{instructor} pasa lista y empieza: hoy, {tema}. Clase {n} de {total}; acabáis {horas} horas más tarde.")],
    "frases_ya_hoy": [tr("Hoy ya has ido a clase. Vuelve mañana: las clases empiezan entre las {desde} y las {hasta}.")],
    "frases_fuera_hora": [tr("Ahora no hay clase en la academia: empiezan entre las {desde} y las {hasta}.")],
    "frases_fin_clases": [tr("Has terminado las clases. Te quedan las pruebas: la teórica, la física y la de tiro, en cualquier comisaría.")],
    "frases_fisica_entra": [tr("{instructor} toca el silbato: carrera, flexiones y el circuito de obstáculos, contra el reloj.")],
    "frases_fisica_bien": [tr("Llegas con la lengua fuera, pero dentro de tiempo. Prueba física aprobada.")],
    "frases_fisica_mal": [tr("Te falta el aire en la última vuelta y no llegas a tiempo. Puedes repetirla a partir del día {dia}.")],
    "frases_tiro_entra": [tr("En la galería de tiro te ponen los cascos: diez disparos a la diana, a quince metros.")],
    "frases_tiro_bien": [tr("{instructor} recoge la diana y asiente: casi todo en el centro. Prueba de tiro aprobada.")],
    "frases_tiro_mal": [tr("Demasiados disparos fuera del círculo. Puedes repetirla a partir del día {dia}.")],
    "frases_teorica_entra": [tr("Examen teórico: {n} preguntas sobre lo que habéis visto en clase. Necesitas {aciertos} bien.")],
    "frases_teorica_bien": [tr("{bien} de {n}: aprobad[o|a]. Prueba teórica superada.")],
    "frases_teorica_mal": [tr("{bien} de {n}: no llega. Puedes repetirla a partir del día {dia}.")],
    "frases_jura": [tr("Con las tres pruebas aprobadas, juras el cargo delante de {instructor} y te entregan la placa y tu número de agente. Ya eres agente en prácticas."),
                    tr("Juras el cargo con el resto de tu promoción; {instructor} te prende la placa en el pecho. Ya eres agente en prácticas.")],
    "frases_dejar": [tr("Dejas la academia. Lo pagado no se devuelve; si vuelves, empiezas de cero.")],
}, cero=("fisica_nivel", "tiro_nivel", "fisica_herido", "repetir_dias", "jura_prestigio", "fisica_base", "tiro_base"))

# Las preguntas de la prueba teórica, si los datos no traen otras (vida.json, policia_academia, «preguntas»): la buena es la «correcta», contando desde 0.
PREGUNTAS = [
    {"pregunta": tr("Un conductor para cuando le pones la sirena detrás. ¿Qué haces?"),
     "opciones": [tr("Te acercas a su ventanilla y decides: multa, aviso o detención, según lo que haya hecho"), tr("Le embistes para que no se escape"), tr("Sigues de largo")], "correcta": 0},
    {"pregunta": tr("Alguien del aviso se rinde y levanta las manos. ¿Qué toca?"),
     "opciones": [tr("Esposarle sin hacerle daño"), tr("Dispararle por si acaso"), tr("Dejarle ir")], "correcta": 0},
    {"pregunta": tr("¿Cuándo está justificado usar la fuerza estando de servicio?"),
     "opciones": [tr("Cuando alguien se resiste o te ataca"), tr("Siempre que tengas prisa"), tr("Nunca, ni para defenderte")], "correcta": 0},
    {"pregunta": tr("Hay varios sospechosos huyendo a pie y no puedes con todos. ¿Qué puedes hacer?"),
     "opciones": [tr("Pedir refuerzos por la emisora o mandar a quien patrulla contigo a por uno de ellos"), tr("Abandonar el aviso"), tr("Disparar a todos por la espalda")], "correcta": 0},
    {"pregunta": tr("¿Para qué sirve la cámara corporal?"),
     "opciones": [tr("Para que el aviso quede grabado: te protege de denuncias falsas y también deja ver lo que hagas mal"), tr("Para hacer fotos de recuerdo"),
                  tr("Para oír la emisora")], "correcta": 0},
    {"pregunta": tr("Tienes a alguien esposado. ¿Qué haces con él?"),
     "opciones": [tr("Llevarle a comisaría o entregárselo a la unidad que viene a recogerle"), tr("Soltarle al acabar el turno"), tr("Dejarle esposado en la calle")], "correcta": 0},
    {"pregunta": tr("Dos personas se están peleando en la calle. ¿Qué es lo primero?"),
     "opciones": [tr("Dar el alto y separarlas"), tr("Meterte en la pelea"), tr("Esperar a que acaben")], "correcta": 0},
    {"pregunta": tr("¿Qué pasa si cometes un delito estando de servicio?"),
     "opciones": [tr("Te ponen un apercibimiento o, si es grave, te quitan la placa"), tr("Nada: de servicio todo vale"), tr("Te suben el sueldo")], "correcta": 0},
]


def opciones(lista_p, si_no):
    """La opción de Opciones, en La calle, con las demás del oficio de policía."""
    return [
        lista_p("policia_academia", tr("De agente, cómo se entra en la policía"),
                {"directo": tr("directo, con un curso de unas horas"), "corta": tr("academia corta, {n} días").format(n=AJ.entero("dias_corta")),
                 "normal": tr("academia, {n} días").format(n=AJ.entero("dias_normal")), "larga": tr("academia larga, {n} días").format(n=AJ.entero("dias_larga"))},
                tr("Cómo te haces agente. Con academia, que es lo de serie, en la comisaría te matriculas en la academia de policía: una clase al día, de día, cada una "
                   "con su tema, y al final tres pruebas, la teórica (unas preguntas), la física y la de tiro. Las dos últimas salen mejor si has ido a todas las clases, "
                   "y también con tu aguante y tu puntería; la que suspendas, la repites otro día. Con las tres aprobadas, juras el cargo y eres agente en prácticas. "
                   "La academia corta son {c} días; la normal, {n}; la larga, {l}. Con directo, como antes: pagas el curso, unas horas, y tienes la placa. "
                   "Si ya pasaste por la academia y dejas la placa, para volver basta con el curso. Las cifras, las frases y las preguntas se cambian en el editor de mods. "
                   "Solo jugando en solitario.").format(c=AJ.entero("dias_corta"), n=AJ.entero("dias_normal"), l=AJ.entero("dias_larga")),
                depende="oficio_policia"),
    ]


@registrar
class AcademiaPolicia(Subsistema):
    nombre = "academia_policia"

    # ------------------------------------------------------------------ ayudantes
    def _st(self):
        return self.j.policia_equipo.academia

    def modo(self):
        return self.p.cfg["policia_academia"]

    def hace_falta(self):
        """¿Se entra por la academia? No con el ingreso directo, ni si ya pasaste por ella."""
        return self.modo() != "directo" and not self._st().get("graduado")

    def dias_curso(self):
        return max(1, AJ.entero("dias_" + (self.modo() if self.modo() in ("corta", "larga") else "normal")))

    def matriculado(self):
        return bool(self._st().get("dias"))

    def _instructor(self):
        return random.choice(AJ.lista("instructores") or [tr("el instructor")])

    def _hora(self):
        return int(self.p.reloj // 60) % 24

    def _horario(self):
        return {"desde": AJ.entero("clase_desde"), "hasta": AJ.entero("clase_hasta")}

    def preparacion(self):
        """De 0 a 1: las clases a las que has ido, de las del curso."""
        st = self._st()
        return min(1.0, int(st.get("hechas", 0)) / max(1, int(st.get("dias", 1))))

    def preguntas(self):
        """Las preguntas de la prueba teórica: las de los datos, si las hay; si no, las de serie."""
        lista = []
        for e in self.p.datos.get("policia_academia", []) or []:
            for q in (e.get("preguntas") or []) if isinstance(e, dict) else []:
                ops = [str(o) for o in (q.get("opciones") or []) if str(o).strip()] if isinstance(q, dict) else []
                if isinstance(q, dict) and str(q.get("pregunta", "")).strip() and len(ops) >= 2:
                    try:
                        k = int(q.get("correcta", 0))
                    except (TypeError, ValueError):
                        k = 0
                    lista.append({"pregunta": str(q["pregunta"]), "opciones": ops, "correcta": max(0, min(len(ops) - 1, k))})
        return lista or [dict(q) for q in PREGUNTAS]

    # ------------------------------------------------------------------ matricularse y las clases
    def matricula_motivo(self):
        return self.p.ingreso_motivo()

    def matricularse(self):
        p = self.p
        motivo = self.matricula_motivo()
        if motivo:
            p.app.son("error")
            p.decir(motivo, True)
            return False
        if not p.pagar(p.precio("academia_policia", 400)):
            return False
        dias = self.dias_curso()
        self.j.policia_equipo.academia = {"dias": dias, "hechas": 0, "ultimo": 0, "pruebas": {}, "repetir": {}, "desde": p.dia}
        p.son("timbre_clase", cat="interfaz")
        p.decir(AJ.frase("frases_matricula", dias=dias, **self._horario()), True)
        return True

    def clase_motivo(self):
        """Por qué no puedes ir hoy a clase, o cadena vacía."""
        p = self.p
        st = self._st()
        if p.j.estrellas:
            return tr("Con la policía buscándote, en la academia no te dejan ni pasar de la puerta.")
        if int(st.get("ultimo", 0)) == p.dia:
            return AJ.frase("frases_ya_hoy", **self._horario())
        if not (AJ.entero("clase_desde") <= self._hora() <= AJ.entero("clase_hasta")):
            return AJ.frase("frases_fuera_hora", **self._horario())
        return ""

    def ir_a_clase(self):
        p = self.p
        st = self._st()
        motivo = self.clase_motivo()
        if motivo:
            p.app.son("error")
            p.decir(motivo, True)
            return False
        temas = AJ.lista("temas") or [tr("las normas del cuerpo")]
        n = int(st.get("hechas", 0)) + 1
        st["hechas"], st["ultimo"] = n, p.dia
        tema = temas[(n - 1) % len(temas)]
        p.son("timbre_clase", cat="interfaz")
        p.son("tiza_pizarra", cat="interfaz", vol=0.5)
        horas = AJ.entero("clase_horas")
        p.pasar_horas(AJ("clase_horas"))
        texto = AJ.frase("frases_clase", n=n, total=st["dias"], tema=tema, instructor=self._instructor(), horas=horas)
        texto = texto[:1].upper() + texto[1:]
        if n >= int(st["dias"]):
            texto += " " + AJ.frase("frases_fin_clases")
        p.decir(quien_es(texto), True)
        return True

    # ------------------------------------------------------------------ las pruebas
    def prueba_motivo(self, prueba):
        p = self.p
        st = self._st()
        if int(st.get("hechas", 0)) < int(st.get("dias", 1)):
            return tr("Las pruebas son al acabar las clases.")
        if st.get("pruebas", {}).get(prueba):
            return tr("Esa ya la tienes aprobada.")
        if p.j.estrellas:
            return tr("Con la policía buscándote, en la academia no te dejan ni pasar de la puerta.")
        dia = int(st.get("repetir", {}).get(prueba, 0))
        if dia > p.dia:
            return tr("Podrás repetirla a partir del día {dia}; hoy es el día {hoy}.").format(dia=dia, hoy=p.dia)
        if not (AJ.entero("clase_desde") <= self._hora() <= AJ.entero("clase_hasta")):
            return AJ.frase("frases_fuera_hora", **self._horario())
        return ""

    def _nota(self, prueba, aprobada, frase_bien, frase_mal, **kw):
        """Apunta el resultado de una prueba y lo dice. Con las tres aprobadas, la jura."""
        p = self.p
        st = self._st()
        p.pasar_horas(AJ("prueba_horas"))
        if aprobada:
            st.setdefault("pruebas", {})[prueba] = p.dia
            p.son("examen_aprobado", cat="interfaz")
            p.decir(quien_es(AJ.frase(frase_bien, instructor=self._instructor(), **kw)), True)
            if all(st["pruebas"].get(x) for x in PRUEBAS):
                self.jurar()
            return True
        dia = p.dia + max(0, AJ.entero("repetir_dias"))
        st.setdefault("repetir", {})[prueba] = dia
        p.son("examen_suspenso", cat="interfaz")
        p.decir(quien_es(AJ.frase(frase_mal, dia=dia, **kw)), True)
        return False

    def probabilidad(self, prueba):
        """Por ciento de aprobar la prueba física o la de tiro, con lo preparad[o|a] que vas, tu aguante o tu puntería."""
        p = self.p
        prep = self.preparacion()
        if prueba == "fisica":
            pct = AJ("fisica_base") + AJ("fisica_prep") * prep + AJ("fisica_nivel") * p.nivel("resistencia")
            if p.j.salud < 50:
                pct -= AJ("fisica_herido")
        else:
            pct = AJ("tiro_base") + AJ("tiro_prep") * prep + AJ("tiro_nivel") * p.nivel("punteria")
        return max(5.0, min(98.0, pct))

    def prueba_fisica(self):
        return self._prueba_azar("fisica", "silbato", "respiracion_agitada")

    def prueba_tiro(self):
        return self._prueba_azar("tiro", "disparo_pistola", "disparo_pistola")

    def _prueba_azar(self, prueba, son1, son2):
        p = self.p
        motivo = self.prueba_motivo(prueba)
        if motivo:
            p.app.son("error")
            p.decir(motivo, True)
            return None
        p.son(son1, cat="interfaz", vol=0.6)
        p.son(son2, cat="interfaz", vol=0.5)
        p.decir(quien_es(AJ.frase("frases_" + prueba + "_entra", instructor=self._instructor())))
        return self._nota(prueba, random.random() * 100 < self.probabilidad(prueba), "frases_" + prueba + "_bien", "frases_" + prueba + "_mal")

    def prueba_teorica(self):
        """El examen teórico: unas preguntas al azar, una detrás de otra. Devuelve el primer menú, o None si no se puede."""
        p = self.p
        app = p.app
        motivo = self.prueba_motivo("teorica")
        if motivo:
            app.son("error")
            p.decir(motivo, True)
            return None
        preguntas = self.preguntas()
        random.shuffle(preguntas)
        preguntas = preguntas[:max(1, AJ.entero("n_preguntas"))]
        n = len(preguntas)
        necesita = max(1, min(n, AJ.entero("aciertos")))
        estado = {"bien": 0}
        p.son("aula_clase", cat="interfaz", vol=0.4)
        p.decir(AJ.frase("frases_teorica_entra", n=n, aciertos=necesita), True)

        def preguntar(k):
            q = preguntas[k]
            ops = list(enumerate(q["opciones"]))
            random.shuffle(ops)

            def responder(i):
                def f():
                    app.cerrar(m)
                    if i == q["correcta"]:
                        estado["bien"] += 1
                    p.son("tiza_pizarra", cat="interfaz", vol=0.4)
                    if k + 1 < n:
                        preguntar(k + 1)
                    else:
                        self._nota("teorica", estado["bien"] >= necesita, "frases_teorica_bien", "frases_teorica_mal", bien=estado["bien"], n=n)
                return f
            m = Menu(app, tr("Pregunta {k} de {n}: {pregunta}").format(k=k + 1, n=n, pregunta=q["pregunta"]),
                     [Opcion(t, responder(i), ayuda=tr("Esta es tu respuesta.")) for i, t in ops]
                     + [Opcion(tr("No lo sé"), responder(-1), ayuda=tr("La dejas en blanco: cuenta como fallada."))], escapable=False)
            app.abrir(m)
            return m
        return preguntar(0)

    def jurar(self):
        """Las tres pruebas aprobadas: la jura y la placa."""
        p = self.p
        st = self._st()
        if not p.ingresar_policia(jura=quien_es(AJ.frase("frases_jura", instructor=self._instructor()))):
            return False
        self.j.policia_equipo.academia = {"graduado": p.dia, "dias": int(st.get("dias", 0))}
        p.cambiar_ciudadania(AJ("jura_prestigio"))
        return True

    def dejar(self):
        self.j.policia_equipo.academia = {}
        self.p.decir(AJ.frase("frases_dejar"), True)

    # ------------------------------------------------------------------ el menú de la comisaría
    def _estado_txt(self):
        st = self._st()
        hechas, dias = int(st.get("hechas", 0)), int(st.get("dias", 1))
        nombres = {"teorica": tr("la teórica"), "fisica": tr("la física"), "tiro": tr("la de tiro")}
        aprobadas = [nombres[x] for x in PRUEBAS if st.get("pruebas", {}).get(x)]
        texto = tr("Academia de policía: llevas {h} de {d} clases").format(h=hechas, d=dias)
        if hechas >= dias:
            texto += ". " + (tr("Pruebas aprobadas: {lista}").format(lista=", ".join(aprobadas)) if aprobadas else tr("Aún no has aprobado ninguna prueba"))
        return texto

    def opciones_comisaria(self, Opcion_, refrescar=None):
        """Lo que sale en la comisaría antes de ser agente. None si se entra directamente (lo de agente.py)."""
        p = self.p
        if not self.hace_falta():
            return None
        app = p.app

        def y_refrescar(f):
            def g():
                f()
                if refrescar:
                    refrescar()
            return g
        if not self.matriculado():
            def txt():
                t = tr("Matricularte en la academia de policía: {precio} euros, {dias} días de clase y tres pruebas").format(
                    precio=p.precio("academia_policia", 400), dias=self.dias_curso())
                motivo = self.matricula_motivo()
                pol = p.j.policia
                if motivo and pol.get("motivo") and int(pol.get("expulsado", 0)) >= p.dia:      # por qué te quitaron la placa (1.8.4, foro)
                    motivo += " " + tr("Motivo: {motivo}.").format(motivo=pol["motivo"])
                return t + (". " + motivo if motivo else "")
            return [Opcion_(txt, y_refrescar(self.matricularse),
                            ayuda=tr("Para ser agente, primero la academia. Hace falta que los vecinos te aprecien algo, que no te busquen y que no tengas antecedentes. "
                                     "Una clase al día, de día; al final, las pruebas teórica, física y de tiro, y con las tres aprobadas juras el cargo y te dan la placa. "
                                     "Si prefieres entrar directamente, como antes, se cambia en Opciones, La calle."))]
        st = self._st()
        ops = [Opcion_(lambda: self._estado_txt(), ayuda=tr("Lo que llevas de la academia: las clases, una al día, y luego las tres pruebas."))]
        if int(st.get("hechas", 0)) < int(st["dias"]):
            def clase_txt():
                motivo = self.clase_motivo()
                t = tr("Ir a clase: la {n} de {d}, {h} horas").format(n=int(st.get("hechas", 0)) + 1, d=st["dias"], h=AJ.entero("clase_horas"))
                return t + (". " + motivo if motivo else "")
            ops.append(Opcion_(clase_txt, y_refrescar(self.ir_a_clase),
                               ayuda=tr("Una clase al día, de día. Cada una tiene su tema y te prepara para las pruebas del final.")))
        elif all(st.get("pruebas", {}).get(x) for x in PRUEBAS):    # aprobadas, pero el día de la jura no se pudo (te buscaban...)
            ops.append(Opcion_(lambda: tr("Jurar el cargo") + (". " + self.matricula_motivo() if self.matricula_motivo() else ""), y_refrescar(self.jurar),
                               ayuda=tr("Con las tres pruebas aprobadas, juras el cargo y te dan la placa.")))
        else:
            for prueba, nombre, accion, ayuda in (
                    ("teorica", tr("Prueba teórica"), self.prueba_teorica, tr("Unas preguntas sobre lo visto en clase, una detrás de otra.")),
                    ("fisica", tr("Prueba física"), self.prueba_fisica, tr("Carrera y circuito contra el reloj: ayuda haber ido a todas las clases, tu aguante, y no estar herid[o|a].")),
                    ("tiro", tr("Prueba de tiro"), self.prueba_tiro, tr("Diez disparos a la diana: ayuda haber ido a todas las clases y tu puntería."))):
                if st.get("pruebas", {}).get(prueba):
                    continue

                def ptxt(prueba=prueba, nombre=nombre):
                    motivo = self.prueba_motivo(prueba)
                    return nombre + (". " + motivo if motivo else "")
                ops.append(Opcion_(ptxt, y_refrescar(accion) if prueba != "teorica" else accion, ayuda=quien_es(ayuda)))

        def dejar():
            mm = Menu(app, tr("¿Dejas la academia? Lo pagado no se devuelve"),
                      [Opcion(tr("No"), lambda: app.cerrar(mm)),
                       Opcion(tr("Sí, dejar la academia"), lambda: (app.cerrar(mm), self.dejar(), refrescar and refrescar()),
                              ayuda=tr("Pierdes lo que llevas. Si vuelves, empiezas de cero."))])
            app.abrir(mm)
        ops.append(Opcion_(tr("Dejar la academia"), dejar, ayuda=tr("Abandonas el curso. Antes te pide que lo confirmes.")))
        return ops
