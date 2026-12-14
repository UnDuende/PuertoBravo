"""La universidad (la de San Lucero, y la que ponga un mod en su localidad): matricularse en una carrera, ir a clase, estudiar, aprobar los exámenes
y graduarse, con compañeros, becas y alguna fiesta de la facultad. Amplía los estudios con título que ya había (las
academias, honrado.py): un grado cuenta como los títulos de academia a los que equivale, paga más en su contrato fijo,
acerca los ascensos y abre trabajos de titulado en la Oficina de empleo.

- Cada carrera (carreras_universidad, en estadio_universidad.json) tiene sus asignaturas, en orden. Cada asignatura se
  paga al empezarla (o no, con beca), lleva unas clases y acaba en un examen.
- La clase se vive por partes, con su sonido: el timbre, el aula, la tiza, lo que explica el profesor y lo que haces tú
  (tomar apuntes, preguntar, charlar con quien tienes al lado o dormirte). Lo que haces prepara el examen. Una clase al
  día, de lunes a viernes, en horario de clase.
- Estudiar en la biblioteca también prepara (biblioteca.py). El examen son preguntas de la carrera, de los datos: la nota
  sale de lo que aciertas y de lo preparado que vas. Con un cinco, apruebas; si no, se puede repetir pasados unos días.
- Los compañeros: al charlar en clase os hacéis amigos y acaban dándote su número (van a tus conocidos y pueden venir
  contigo al fútbol). Los viernes por la noche hay fiesta de la facultad.
- La beca: con buenas notas o mucho prestigio y poco dinero, la matrícula es gratis mientras no suspendas.
- Al aprobar todo, la ceremonia de graduación, y el título es tuyo para siempre (j.titulos, como los de academia).

Todo se apaga con la opción «La universidad». En un servidor en línea que lleva la ciudad (1.8.1 o posterior) se estudia
igual: la matrícula sale de tu bolsillo, el progreso y los títulos van con tu personaje, que se guarda en el servidor, y
mientras dura una clase o un examen quedas a salvo. Lo único que no cuenta allí es el plus de la nómina: la paga el
servidor, con sus cifras. En un servidor anterior no hay matrícula ni clases.
"""
from .i18n import tr
from . import tipos_lugar
from .formato import euros
import random

from .ajustes import Ajustes

AJ = Ajustes("vida_universidad", {
    "abre": 8, "cierra": 21, "clase_desde": 9, "clase_hasta": 19, "clase_horas": 2, "seg_corto": 4, "seg_medio": 7, "seg_largo": 9,
    "prep_apuntes": 2, "prep_preguntar": 3, "prep_charlar": 1, "prep_dormir": 0, "prep_estudio": 2, "prep_nota": 0.5, "prep_max_nota": 3,
    "nota_aprobado": 5, "preguntas_examen": 3, "recuperar_dias": 2, "examen_horas": 1.5,
    "beca_media": 7, "beca_prestigio": 60, "beca_renta": 3000,
    "fiesta_dia": 4, "fiesta_hora": 21, "fiesta_horas": 3, "fiesta_animo": 8, "fiesta_sueno": 20, "clase_sueno": 6,
    "amistad_charla": 9, "amistad_fiesta": 6, "amistad_numero": 30, "titulo_prestigio": 8, "titulo_animo": 15, "graduacion_horas": 2,
    "plus_nomina": 15, "atajo_ascenso": 1, "abogado_descuento": 40,
}, {
    "lugares": ["sl_universidad"],
    "frases_entrar": [tr("Llegas a {lugar}. Cruzas el patio entre estudiantes con carpetas, bicicletas y prisas. En el tablón, horarios, pisos compartidos y una fiesta el viernes.")],
    "frases_cerrada": [tr("La universidad está cerrada a estas horas. Abre a las {abre}.")],
    "frases_fuera_horario": [tr("Ahora no hay clase. Se puede entrar a clase de lunes a viernes, de {desde} a {ultima}: la última empieza a las {ultima} y acaba a las {acaba}.")],
    "frases_clase_entra": [tr("Suena el timbre. Entras en el aula y te sientas. {profesor} deja sus papeles en la mesa: «Seguimos con {asignatura}»."),
                           tr("El aula se va llenando. {profesor} llega puntual, borra la pizarra y empieza sin preámbulos: hoy, {asignatura}.")],
    "frases_clase_fin": [tr("Suena el timbre. {profesor}: «Para el próximo día, repasad lo de hoy». Recogéis entre ruido de sillas.")],
    "frases_apuntes": [tr("Tomas apuntes sin parar. Se te cansa la mano, pero lo tienes todo.")],
    "frases_preguntar": [tr("Levantas la mano y preguntas. {profesor} sonríe: «Buena pregunta» y lo explica otra vez, más despacio."),
                         tr("Preguntas lo que no has entendido. {profesor} lo explica con un ejemplo y medio aula respira aliviada.")],
    "frases_charlar": [tr("Cuchicheas con {companero}, que se sienta a tu lado. Os reís bajito de un chiste del profesor."),
                       tr("{companero} te pasa una nota: «¿Vienes luego a la cafetería?». Os entendéis con la mirada.")],
    "frases_numero": [tr("Al salir, {companero} te da su número: «Para pasarnos apuntes... y lo que surja». Ya está entre tus conocidos.")],
    "frases_dormir": [tr("Los ojos se te cierran. Das una cabezada y te despierta el ruido de una carpeta al caer. No te has enterado de nada.")],
    "frases_examen_entra": [tr("Examen de {asignatura}. {profesor} reparte los folios boca abajo: «Podéis empezar». Solo se oyen los bolígrafos.")],
    "frases_examen_fin": [tr("Entregas el examen. {profesor} lo corrige allí mismo, con el bolígrafo rojo, mientras esperas.")],
    "frases_aprobado": [tr("Nota: {nota}. ¡Aprobado! {asignatura} es historia."), tr("Un {nota}. Aprobado. {profesor} te devuelve el folio con un gesto de aprobación.")],
    "frases_suspenso": [tr("Nota: {nota}. Suspenso. {profesor}: «Estudia un poco más y vuelve a presentarte dentro de {dias} días»."),],
    "frases_beca_si": [tr("En secretaría revisan tus papeles y te conceden la beca: la matrícula te sale gratis mientras no suspendas.")],
    "frases_beca_no": [tr("En secretaría niegan con la cabeza: la beca es para notas de {media} o más, o para quien tiene mucho prestigio y poco dinero.")],
    "frases_beca_pierdes": [tr("Con el suspenso pierdes la beca. Podrás volver a pedirla.")],
    "frases_fiesta": [tr("La fiesta de la facultad, en el patio: música alta, vasos de plástico y gente de todas las carreras."),
                      tr("Alguien sube el volumen y medio patio se pone a bailar. Otros discuten de política sentados en el césped."),
                      tr("De madrugada, la música para y alguien saca una guitarra. Se canta mal y con ganas.")],
    "frases_fiesta_bailar": [tr("Bailas hasta que te duelen los pies.")],
    "frases_fiesta_charlar": [tr("Te pasas la noche charlando con tus compañeros de clase. Os conocéis un poco más.")],
    "frases_graduacion": [tr("El paraninfo está lleno de familias. Sonando la música, los graduados entráis con la toga y el birrete."),
                          tr("El decano lee los nombres uno a uno. Cuando dice el tuyo, subes al estrado y te ponen la beca de tu facultad."),
                          tr("Lanzáis los birretes al aire. Fuera, fotos, abrazos y alguna lágrima.")],
    "frases_titulo": [tr("¡Te has graduado! {nombre}. {abre}")],
    "frases_estudio": [tr("Estudias {asignatura} en una mesa de la sala, con tus apuntes y un par de libros de consulta. Se te pasan las horas sin darte cuenta.")],
    "nombres_companeros": ["Lucía", "Marcos", "Irene", "Hugo", "Nerea", "Álvaro", "Carla", "Samuel", "Paula", "Iván"],
}, cero=("prep_charlar", "prep_dormir", "beca_media", "beca_prestigio", "beca_renta", "fiesta_animo", "fiesta_sueno", "clase_sueno", "amistad_charla",
         "amistad_fiesta", "titulo_prestigio", "titulo_animo", "plus_nomina", "atajo_ascenso", "abogado_descuento", "recuperar_dias"))

CARRERAS = []
_POR_ID = {}


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def _temas(v):
    """Lo que se explica en clase de cada asignatura (issue 96): [{"asignatura", "lecciones": [...]}], en el orden de las asignaturas."""
    out = []
    for t in v if isinstance(v, list) else []:
        if isinstance(t, dict) and _textos(t.get("lecciones")):
            out.append({"asignatura": str(t.get("asignatura") or ""), "lecciones": _textos(t.get("lecciones"))})
    return out


def lecciones_de(c, n):
    """Las lecciones de la asignatura número `n` de la carrera: las suyas (por su nombre o, si no, por su sitio) o, si no tiene,
    las generales de la carrera."""
    nombre = c["asignaturas"][n] if 0 <= n < len(c["asignaturas"]) else ""
    t = next((x for x in c.get("temas", []) if x["asignatura"] == nombre), None)
    if t is None and 0 <= n < len(c.get("temas", [])) and not c["temas"][n]["asignatura"]:
        t = c["temas"][n]
    return list(t["lecciones"]) if t else list(c["lecciones"])


def lecciones_por_clase(p):
    try:
        return max(1, int(p.cfg["lecciones_clase"]))
    except (KeyError, TypeError, ValueError):
        return 3


def configurar(datos):
    CARRERAS.clear()
    _POR_ID.clear()
    for d in datos.get("carreras_universidad") or []:
        if not isinstance(d, dict) or not d.get("id") or not _textos(d.get("asignaturas")):
            continue
        preguntas = []
        for q in d.get("preguntas") or []:
            ops = _textos(q.get("opciones")) if isinstance(q, dict) else []
            if isinstance(q, dict) and q.get("pregunta") and len(ops) >= 2:
                preguntas.append({"pregunta": str(q["pregunta"]), "opciones": ops, "correcta": max(0, min(len(ops) - 1, int(_num(q.get("correcta"), 0))))})
        c = {"id": str(d["id"]), "nombre": str(d.get("nombre") or d["id"]), "facultad": str(d.get("facultad") or ""), "desc": str(d.get("desc") or ""),
             "abre": str(d.get("abre") or ""), "precio": max(0, int(_num(d.get("precio"), 300))), "clases": max(1, int(_num(d.get("clases"), 3))),
             "prestigio": max(0, int(_num(d.get("prestigio"), 0))),
             "equivale": _textos(d.get("equivale")), "empleos": _textos(d.get("empleos")), "abogado": bool(d.get("abogado")),
             "jornada_nombre": str(d.get("jornada_nombre") or ""), "jornada_paga": max(0, int(_num(d.get("jornada_paga"), 0))),
             "asignaturas": _textos(d.get("asignaturas")), "lecciones": _textos(d.get("lecciones")), "profesores": _textos(d.get("profesores")) or [tr("la profesora")],
             "preguntas": preguntas, "temas": _temas(d.get("temas"))}
        CARRERAS.append(c)
        _POR_ID[c["id"]] = c


def activo(p):
    return bool(p.cfg["vida_universidad"]) and bool(CARRERAS)


def es_universidad(p, l):
    """¿Abre este lugar el menú? Si está en la lista de los datos, o si su tipo dice que es este servicio (tipos_lugar.py)."""
    return l is not None and activo(p) and (getattr(l, "id", l) in AJ.lista("lugares") or tipos_lugar.servicio(l) == "universidad")


def en_la_localidad(p, mapa=None):
    """Las universidades de una localidad (la de donde estás, sin decirla): sus lugares."""
    m = mapa or p.mundo
    return [l for l in (getattr(m, "lugares_todos", None) or m.lugares).values() if es_universidad(p, l)]


def opciones_academia(p, l, Opcion):
    """En una academia (los cursos de siempre): dónde está la universidad de la localidad, para no confundirlas."""
    if not activo(p):
        return []
    unis = en_la_localidad(p, p.mapas.get(l.mapa) if l is not None else None)
    if not unis:
        return []
    u = min(unis, key=lambda u: (u.x - l.x) ** 2 + (u.y - l.y) ** 2)
    return [Opcion(tr("Las carreras están en {lugar}: llevarte allí con el GPS").format(lugar=u.nombre),
                   lambda: p.fijar_gps(u.x, u.y, u.nombre, radio=3),
                   ayuda=tr("Aquí se dan los cursos de siempre, de cuatro horas. Matricularte en una carrera, ir a clase, los exámenes, las asignaturas y "
                            "las fiestas de la facultad son en la universidad: este GPS te lleva a su puerta."))]


def carrera(ident):
    return _POR_ID.get(ident)


def nota_txt(n):
    v = round(float(n), 1)
    return (str(int(v)) if v.is_integer() else str(v).replace(".", ","))


# ---------------------------------------------------------------------- lo que el grado abre en la vida honrada (honrado.py)
def graduados(p):
    if not activo(p):
        return []
    return [c for c in (carrera(i) for i in p.uni()["graduados"]) if c is not None]


def equivalentes(p):
    """Los títulos de academia que cuentan como tuyos por tus grados."""
    out = []
    for c in graduados(p):
        for t in c["equivale"]:
            if t not in out:
                out.append(t)
    return out


def sirve_en(p, empleo):
    """¿Tienes un grado que sirve en ese contrato fijo?"""
    ident = empleo.get("id") if isinstance(empleo, dict) else empleo
    return any(ident in c["empleos"] for c in graduados(p))


def plus_nomina(p, empleo):
    return AJ("plus_nomina") if empleo and sirve_en(p, empleo) else 0.0


def atajo_ascenso(p, empleo):
    return AJ.entero("atajo_ascenso") if empleo and sirve_en(p, empleo) else 0


def factor_abogado(p):
    return 1.0 - AJ("abogado_descuento") / 100.0 if any(c["abogado"] for c in graduados(p)) else 1.0


def jornadas_titulado(p):
    """[(clave, nombre, paga)] de los trabajos para titulados que abren tus grados."""
    return [("titulado_" + c["id"], c["jornada_nombre"], c["jornada_paga"]) for c in graduados(p) if c["jornada_nombre"] and c["jornada_paga"]]


def cuenta_turno(p, empleo, clave):
    """Una jornada de titulado cuenta como turno en el contrato fijo de su grado."""
    if not str(clave).startswith("jornada:titulado_") or not empleo:
        return False
    c = carrera(str(clave)[len("jornada:titulado_"):])
    return c is not None and c["id"] in p.uni()["graduados"] and empleo.get("id") in c["empleos"]


class Universidad:
    """Mixin de Partida."""

    def uni(self):
        d = self.j.universidad
        if not isinstance(d, dict):
            d = self.j.universidad = {}
        d.setdefault("carrera", "")
        d.setdefault("progreso", {})
        d.setdefault("companeros", {})
        d.setdefault("graduados", [])
        d.setdefault("hoy", {})
        return d

    def uni_prog(self, ident):
        pr = self.uni()["progreso"].setdefault(ident, {})
        pr.setdefault("asig", 0)
        pr.setdefault("prep", 0.0)
        pr.setdefault("clases", 0)
        pr.setdefault("notas", [])
        pr.setdefault("pagada", -1)
        pr.setdefault("suspenso", -999)
        pr.setdefault("beca", False)
        return pr

    def uni_actual(self):
        return carrera(self.uni()["carrera"])

    def uni_una_vez(self, que):
        hoy = self.uni()["hoy"]
        if hoy.get(que) == self.dia and not self.truco_estudiar():
            return False
        hoy[que] = self.dia
        return True

    def uni_hecho_hoy(self, que):
        return self.uni()["hoy"].get(que) == self.dia and not self.truco_estudiar()      # con el truco, sin esperar (trucos.py)

    def uni_motivo(self):
        if self.en_servidor and not self.sv_ciudad():
            return tr("En un servidor en línea no hay matrícula ni clases: el dinero y los títulos los arbitra él.")
        return ""

    def uni_asignatura(self, c=None):
        c = c or self.uni_actual()
        if c is None:
            return ""
        a = self.uni_prog(c["id"])["asig"]
        return c["asignaturas"][a] if a < len(c["asignaturas"]) else ""

    def uni_acabada(self, c):
        return self.uni_prog(c["id"])["asig"] >= len(c["asignaturas"])

    def uni_profesor(self, c):
        pr = self.uni_prog(c["id"])
        return c["profesores"][pr["asig"] % len(c["profesores"])]

    def uni_media(self, c=None):
        prog = self.uni()["progreso"]
        ids = [c["id"]] if c else list(prog)
        notas = [float(n) for i in ids for n in (prog.get(i) or {}).get("notas", [])]
        return sum(notas) / len(notas) if notas else 0.0

    def uni_companeros(self, c):
        lista = self.uni()["companeros"].get(c["id"])
        if not isinstance(lista, list) or not lista:
            rng = random.Random(f"companeros:{self.j.semilla}:{c['id']}")
            nombres = list(AJ.lista("nombres_companeros")) or [tr("tu compañero")]
            rng.shuffle(nombres)
            lista = [{"nombre": n, "genero": rng.choice("hm"), "amistad": 0, "numero": False} for n in nombres[:3]]
            self.uni()["companeros"][c["id"]] = lista
        return lista

    def uni_resumen(self):
        c = self.uni_actual()
        partes = []
        if c is not None:
            pr = self.uni_prog(c["id"])
            if self.uni_acabada(c):
                partes.append(tr("{carrera}: lo tienes todo aprobado; falta la ceremonia de graduación").format(carrera=c["nombre"]))
            else:
                partes.append(tr("{carrera}: asignatura {n} de {total}, {asignatura}. Clases: {clases} de {necesarias}. Preparación: {prep}").format(
                    carrera=c["nombre"], n=pr["asig"] + 1, total=len(c["asignaturas"]), asignatura=self.uni_asignatura(c), clases=pr["clases"],
                    necesarias=c["clases"], prep=nota_txt(pr["prep"])) + (tr(". Con beca") if pr["beca"] else ""))
        if self.uni()["graduados"]:
            partes.append(tr("Graduado en: {lista}").format(lista=", ".join(carrera(i)["nombre"] for i in self.uni()["graduados"] if carrera(i))))
        return ". ".join(partes) if partes else tr("No estás matriculad[o|a] en ninguna carrera")

    # ------------------------------------------------------------------ horario y motivos
    def uni_abierta(self):
        h = self.reloj / 60.0
        return AJ("abre") <= h < AJ("cierra")

    def uni_horario_txt(self):
        """Cuándo se puede entrar a clase (issue 96): hasta la hora de la última, no la hora a la que acaba."""
        def hora(x):
            x = float(x)
            return str(int(x)) if x.is_integer() else f"{int(x)}:{int(round((x - int(x)) * 60)):02d}"
        return AJ.frase("frases_fuera_horario", desde=hora(AJ("clase_desde")), ultima=hora(AJ("clase_hasta")),
                        acaba=hora(AJ("clase_hasta") + AJ("clase_horas")))

    def uni_lecciones(self, c, n):
        """Las lecciones de hoy: `n` al azar de su asignatura, sin repetir ninguna hasta haberlas oído todas (issue 96)."""
        pr = self.uni_prog(c["id"])
        todas = lecciones_de(c, pr["asig"])
        if not todas:
            return []
        vistas = pr.setdefault("vistas", {})
        clave = str(pr["asig"])
        ya = [int(i) for i in vistas.get(clave, []) if isinstance(i, int) and 0 <= i < len(todas)]
        out = []
        for _ in range(min(n, len(todas))):
            libres = [i for i in range(len(todas)) if i not in ya and i not in out]
            if not libres:                                       # ya se han oído todas: vuelve a empezar, sin repetir las de hoy
                ya = []
                libres = [i for i in range(len(todas)) if i not in out]
            if not libres:
                break
            out.append(random.choice(libres))
        vistas[clave] = ya + out
        return [todas[i] for i in out]

    def uni_motivo_clase(self, c):
        from .encuentros import dia_semana
        pr = self.uni_prog(c["id"])
        if self.uni_motivo():
            return self.uni_motivo()
        if self.uni_acabada(c):
            return tr("Ya lo tienes todo aprobado.")
        if pr["pagada"] != pr["asig"]:
            return tr("Antes hay que pagar la matrícula de {asignatura}.").format(asignatura=self.uni_asignatura(c))
        if dia_semana(self) >= 5:
            return tr("Hoy no hay clase: es fin de semana.")
        h = self.reloj / 60.0
        if not AJ("clase_desde") <= h <= AJ("clase_hasta"):
            return self.uni_horario_txt()
        if self.uni_hecho_hoy("clase"):
            return tr("Hoy ya has ido a clase. Una al día.")
        if self.j.estrellas:
            return tr("Con la policía buscándote no puedes sentarte en clase.")
        return ""

    def uni_motivo_examen(self, c):
        pr = self.uni_prog(c["id"])
        if self.uni_motivo():
            return self.uni_motivo()
        if self.uni_acabada(c):
            return tr("Ya lo tienes todo aprobado.")
        if pr["pagada"] != pr["asig"]:
            return tr("Antes hay que pagar la matrícula de {asignatura}.").format(asignatura=self.uni_asignatura(c))
        if pr["clases"] < c["clases"]:
            return tr("Para presentarte al examen hay que ir a {n} clases; llevas {llevas}.").format(n=c["clases"], llevas=pr["clases"])
        if self.dia < pr["suspenso"] + AJ.entero("recuperar_dias"):
            return tr("Has suspendido hace poco: puedes volver a presentarte el {dia}.").format(dia=self.fecha_txt(pr["suspenso"] + AJ.entero("recuperar_dias")))
        if self.uni_hecho_hoy("examen"):
            return tr("Hoy ya te has presentado a un examen.")
        if self.j.estrellas:
            return tr("Con la policía buscándote no puedes sentarte en un examen.")
        return ""

    # ------------------------------------------------------------------ matrícula y beca
    def uni_matricular(self, c):
        """Te matriculas en una carrera: será la tuya. Lo que llevabas de otra se guarda."""
        if self.uni_motivo():
            self.app.son("error")
            return self.decir(self.uni_motivo(), True)
        if self.j.ciudadania < c["prestigio"]:
            self.app.son("error")
            return self.decir(tr("No te admiten todavía: piden que los vecinos hablen mejor de ti. Tu prestigio es {p} y hacen falta {n}.").format(p=int(self.j.ciudadania), n=c["prestigio"]), True)
        if c["id"] in self.uni()["graduados"]:
            self.app.son("error")
            return self.decir(tr("Ya tienes ese título."), True)
        self.uni()["carrera"] = c["id"]
        self.uni_prog(c["id"])
        self.son("sello_biblioteca", cat="interfaz", vol=0.6)
        self.decir(tr("Te matriculas en {carrera}. Empiezas por {asignatura}: paga su matrícula y ve a clase.").format(carrera=c["nombre"], asignatura=self.uni_asignatura(c)), True)
        return True

    def uni_precio(self, c):
        return 0 if self.uni_prog(c["id"])["beca"] else c["precio"]

    def uni_pagar(self, c):
        pr = self.uni_prog(c["id"])
        if pr["pagada"] == pr["asig"]:
            return True
        precio = self.uni_precio(c)
        if precio and not self.pagar_sin_fiar(precio):
            return False
        pr["pagada"] = pr["asig"]
        self.son("sello_biblioteca", cat="interfaz", vol=0.6)
        self.decir(tr("Matrícula de {asignatura} pagada: {euros}.").format(asignatura=self.uni_asignatura(c), euros=euros(precio)) if precio else
                   tr("Matrícula de {asignatura}: con tu beca, no pagas nada.").format(asignatura=self.uni_asignatura(c)), True)
        return True

    def uni_beca_ok(self, c):
        media = self.uni_media(c)
        if self.uni_prog(c["id"])["notas"] and media >= AJ("beca_media"):
            return True
        return self.j.ciudadania >= AJ("beca_prestigio") and self.j.dinero + self.j.banco < AJ("beca_renta")

    def uni_pedir_beca(self, c):
        pr = self.uni_prog(c["id"])
        if self.uni_beca_ok(c):
            pr["beca"] = True
            self.son("titulo", cat="interfaz", vol=0.6)
            self.decir(AJ.frase("frases_beca_si"), True)
            return True
        self.app.son("error")
        self.decir(AJ.frase("frases_beca_no", media=nota_txt(AJ("beca_media"))), True)
        return False

    # ------------------------------------------------------------------ clase, estudio y examen
    def uni_sumar_prep(self, c, n):
        pr = self.uni_prog(c["id"])
        pr["prep"] = round(float(pr["prep"]) + float(n), 2)

    def uni_charlar(self, c, comp):
        """Charlar con un compañero: más amistad y, con bastante, su número."""
        comp["amistad"] = min(100, int(comp.get("amistad", 0)) + AJ.entero("amistad_charla"))
        if comp["amistad"] >= AJ("amistad_numero") and not comp.get("numero"):
            comp["numero"] = True
            j = self.j
            if not any(k.get("nombre") == comp["nombre"] and k.get("oficio") == tr("estudiante") for k in j.conocidos):
                j.conocidos.append({"nombre": comp["nombre"], "genero": comp.get("genero", "h"), "edad": 21, "oficio": tr("estudiante"), "caracter": "amistoso",
                                    "mapa": self.mundo.id, "dia": self.dia, "ultimo": self.dia, "amistad": comp["amistad"]})
                del j.conocidos[:-30]
            return AJ.frase("frases_numero", companero=comp["nombre"])
        return ""

    def uni_fin_clase(self, c):
        pr = self.uni_prog(c["id"])
        pr["clases"] += 1
        self.j.stats["clases_universidad"] = self.j.stats.get("clases_universidad", 0) + 1
        self.pasar_horas(AJ("clase_horas"))
        if self.vida_realista() and AJ("clase_sueno"):
            self.j.sueno = min(100.0, self.j.sueno + AJ("clase_sueno"))

    def uni_estudiar(self):
        """Estudiar tu asignatura en la biblioteca: prepara el examen. Una vez al día."""
        c = self.uni_actual()
        if c is None or self.uni_acabada(c):
            self.app.son("error")
            return self.decir(tr("No estás estudiando ninguna asignatura."), True)
        if self.uni_motivo():
            self.app.son("error")
            return self.decir(self.uni_motivo(), True)
        if not self.uni_una_vez("estudio"):
            self.app.son("error")
            return self.decir(tr("Hoy ya has estudiado para la universidad. Mañana más."), True)
        self.uni_sumar_prep(c, AJ("prep_estudio"))
        self.son("pasar_pagina", cat="interfaz", vol=0.7)
        from .biblioteca import AJ as BIB
        self.pasar_horas(BIB("estudio_horas"))
        self.j.stats["horas_estudio"] = self.j.stats.get("horas_estudio", 0) + BIB("estudio_horas")
        self.decir(AJ.frase("frases_estudio", asignatura=self.uni_asignatura(c)) + " " + tr("Preparación para el examen: {prep}. Son las {hora}.").format(
            prep=nota_txt(self.uni_prog(c["id"])["prep"]), hora=self.hora_txt()), True)
        return True

    def uni_nota(self, c, aciertos, total):
        pr = self.uni_prog(c["id"])
        maxp = max(0.0, min(9.0, AJ("prep_max_nota")))
        base = (10.0 - maxp) * aciertos / max(1, total)
        return round(min(10.0, base + min(maxp, float(pr["prep"]) * AJ("prep_nota"))), 1)

    def uni_corregir(self, c, nota):
        """La nota de un examen: aprobada, la asignatura siguiente; suspensa, a repetir. Devuelve lo dicho."""
        pr = self.uni_prog(c["id"])
        asignatura = self.uni_asignatura(c)
        profesor = self.uni_profesor(c)
        self.j.stats["examenes"] = self.j.stats.get("examenes", 0) + 1
        if nota >= AJ("nota_aprobado"):
            pr["notas"].append(nota)
            pr["asig"] += 1
            pr["clases"] = 0
            pr["prep"] = 0.0
            self.j.stats["examenes_aprobados"] = self.j.stats.get("examenes_aprobados", 0) + 1
            self.son("examen_aprobado", cat="interfaz")
            self.cambiar_animo(4)
            t = AJ.frase("frases_aprobado", nota=nota_txt(nota), asignatura=asignatura, profesor=profesor)
            if self.uni_acabada(c):
                t += " " + tr("¡Has aprobado la carrera entera! Te esperan en la universidad para la ceremonia de graduación.")
            else:
                t += " " + tr("La siguiente: {asignatura}.").format(asignatura=self.uni_asignatura(c))
            return t
        pr["suspenso"] = self.dia
        pr["prep"] = round(float(pr["prep"]) / 2.0, 2)              # algo se queda
        self.son("examen_suspenso", cat="interfaz")
        self.cambiar_animo(-3)
        t = AJ.frase("frases_suspenso", nota=nota_txt(nota), profesor=profesor, dias=AJ.entero("recuperar_dias"))
        if pr["beca"]:
            pr["beca"] = False
            t += " " + AJ.frase("frases_beca_pierdes")
        return t

    def uni_graduar(self, c):
        u = self.uni()
        if c["id"] not in u["graduados"]:
            u["graduados"].append(c["id"])
        self.j.titulos[c["id"]] = {"s": len(c["asignaturas"]), "ok": self.dia, "universidad": True}
        if u["carrera"] == c["id"]:
            u["carrera"] = ""
        self.j.stats["titulos"] = self.j.stats.get("titulos", 0) + 1
        self.j.stats["grados"] = self.j.stats.get("grados", 0) + 1
        self.pasar_horas(AJ("graduacion_horas"))
        self.cambiar_ciudadania(AJ("titulo_prestigio"))
        self.cambiar_animo(AJ("titulo_animo"))
        partes = [AJ.frase("frases_titulo", nombre=c["nombre"], abre=c["abre"])]
        if c["equivale"]:
            partes.append(tr("Cuenta también como {lista}.").format(lista=tr(" y ").join(self.hon_titulo_nombre(t) for t in c["equivale"])))
        if c["empleos"]:
            partes.append(tr("En su contrato fijo cobras un {pct} por ciento más de nómina y asciendes antes.").format(pct=int(AJ("plus_nomina"))))
            if self.en_servidor:
                partes.append(tr("En un servidor la nómina la paga él, con sus cifras: allí el plus no cuenta, pero asciendes antes igual."))
        if c["jornada_nombre"]:
            partes.append(tr("En la Oficina de empleo tienes un trabajo nuevo para titulados: {nombre}.").format(nombre=c["jornada_nombre"]))
        return " ".join(partes)


# ====================================================================== las pantallas
def _escena(p, titulo, **kw):
    from .ciudad_viva import Escena
    return Escena(p, titulo, **kw)


def clase(p, l, c):
    """Una clase, por partes y con su sonido. Lo que haces prepara el examen."""
    asignatura = p.uni_asignatura(c)
    profesor = p.uni_profesor(c)
    comps = p.uni_companeros(c)
    comp = random.choice(comps)
    e = _escena(p, tr("Clase de {asignatura}").format(asignatura=asignatura))
    estado = {"prep": 0.0, "extra": ""}

    def fin():
        p.uni_sumar_prep(c, estado["prep"])
        p.uni_fin_clase(c)
        pr = p.uni_prog(c["id"])
        e.final = " ".join(x for x in (estado["extra"], tr("Clases de {asignatura}: {n} de {total}. Preparación para el examen: {prep}. Son las {hora}.").format(
            asignatura=asignatura, n=pr["clases"], total=c["clases"], prep=nota_txt(pr["prep"]), hora=p.hora_txt())) if x)
    e.al_acabar = fin
    e.al_salir = lambda: (p.pasar_horas(AJ("clase_horas") * max(0.1, e.hechos / max(1, e.total))),
                          setattr(e, "final", tr("Sales del aula antes de que acabe. Esta clase no cuenta.")))
    e.bucle("aula_clase", 0.25)
    e.paso(0.5, tr("la entrada"), lambda: (e.son("timbre_clase", vol=0.7), e.decir(AJ.frase("frases_clase_entra", profesor=profesor, asignatura=asignatura))))
    for t in p.uni_lecciones(c, lecciones_por_clase(p)) or [tr("{profesor} explica la materia del día.")]:
        e.paso(AJ("seg_medio"), tr("la explicación"), lambda t=t: (e.son("tiza_pizarra", vol=0.6), e.decir(t.replace("{profesor}", profesor).replace("{asignatura}", asignatura))))

    def que_haces():
        def apuntes():
            estado["prep"] += AJ("prep_apuntes")
            e.son("pasar_pagina", vol=0.5)
            e.decir(AJ.frase("frases_apuntes"))

        def preguntar():
            estado["prep"] += AJ("prep_preguntar")
            e.decir(AJ.frase("frases_preguntar", profesor=profesor))

        def charlar():
            estado["prep"] += AJ("prep_charlar")
            e.decir(AJ.frase("frases_charlar", companero=comp["nombre"]))
            estado["extra"] = p.uni_charlar(c, comp)

        def dormir():
            estado["prep"] += AJ("prep_dormir")
            e.decir(AJ.frase("frases_dormir"))
            if p.vida_realista():
                p.j.sueno = max(0.0, p.j.sueno - 10)
        e.elegir(tr("{profesor} sigue con la explicación. ¿Qué haces?").format(profesor=profesor), [
            (tr("Tomar apuntes"), tr("Lo escribes todo. Prepara bien el examen."), apuntes),
            (tr("Preguntar lo que no entiendes"), tr("Lo que más prepara el examen."), preguntar),
            (tr("Charlar bajito con {n}").format(n=comp["nombre"]), tr("Prepara poco, pero os hacéis amigos. Con bastante amistad, te da su número."), charlar),
            (tr("Seguir medio dormid[o|a] en el pupitre"), tr("No aprendes nada, pero descansas un poco."), dormir)])
    e.paso(AJ("seg_medio"), tr("la explicación"), que_haces)
    e.paso(AJ("seg_largo"), tr("el final"), lambda: (e.son("timbre_clase", vol=0.7), e.decir(AJ.frase("frases_clase_fin", profesor=profesor))))
    p.uni_una_vez("clase")
    p.app.abrir(e)
    return e


def examen(p, l, c):
    """El examen de la asignatura: preguntas de la carrera, de los datos."""
    asignatura = p.uni_asignatura(c)
    profesor = p.uni_profesor(c)
    preguntas = list(c["preguntas"])
    random.shuffle(preguntas)
    preguntas = preguntas[:max(1, AJ.entero("preguntas_examen"))]
    estado = {"bien": 0}
    e = _escena(p, tr("Examen de {asignatura}").format(asignatura=asignatura))

    def fin():
        p.pasar_horas(AJ("examen_horas"))
        nota = p.uni_nota(c, estado["bien"], len(preguntas))
        e.final = p.uni_corregir(c, nota)
    e.al_acabar = fin
    e.al_salir = lambda: (p.pasar_horas(AJ("examen_horas") * max(0.1, e.hechos / max(1, e.total))),
                          setattr(e, "final", tr("Entregas en blanco y sales. No cuenta como suspenso, pero hoy ya no puedes volver a presentarte.")))
    e.bucle("aula_clase", 0.12)
    e.paso(0.5, tr("el reparto"), lambda: (e.son("pasar_pagina", vol=0.7), e.decir(AJ.frase("frases_examen_entra", asignatura=asignatura, profesor=profesor))))
    for n, q in enumerate(preguntas):
        def preguntar(q=q, n=n):
            ops = list(enumerate(q["opciones"]))
            random.shuffle(ops)

            def responder(k):
                def f():
                    if k == q["correcta"]:
                        estado["bien"] += 1
                    e.son("tiza_pizarra", vol=0.4)
                    e.decir(tr("Respondes y pasas a la siguiente."))
                return f
            e.elegir(tr("Pregunta {n} de {total}: {pregunta}").format(n=n + 1, total=len(preguntas), pregunta=q["pregunta"]),
                     [(t, None, responder(k)) for k, t in ops] + [(tr("Seguir sin contestar esta"), tr("La dejas en blanco."), lambda: e.decir(tr("La dejas en blanco.")))])
        e.paso(AJ("seg_corto"), tr("la pregunta {n}").format(n=n + 1), preguntar)
    e.paso(AJ("seg_corto"), tr("la corrección"), lambda: e.decir(AJ.frase("frases_examen_fin", profesor=profesor)))
    p.uni_una_vez("examen")
    p.app.abrir(e)
    return e


def graduacion(p, l, c):
    e = _escena(p, tr("Graduación: {carrera}").format(carrera=c["nombre"]))

    def fin():
        e.final = p.uni_graduar(c)
    e.al_acabar = fin
    e.al_salir = lambda: setattr(e, "final", tr("Sales del paraninfo antes de tiempo. El título te espera: vuelve cuando quieras a recogerlo."))
    frases = AJ.lista("frases_graduacion")
    for k, t in enumerate(frases):
        son = "graduacion" if k == len(frases) - 1 else None
        e.paso(0.5 if k == 0 else AJ("seg_medio"), tr("la ceremonia"), lambda t=t, son=son: ((e.son(son, vol=0.9) if son else e.son("megafonia_estadio", vol=0.3)), e.decir(t)))
    p.app.abrir(e)
    return e


def fiesta(p, l, c):
    """La fiesta de la facultad, los viernes por la noche."""
    comps = p.uni_companeros(c)
    e = _escena(p, tr("Fiesta de la facultad"))
    estado = {"extra": ""}

    def fin():
        p.pasar_horas(AJ("fiesta_horas"))
        p.j.stats["fiestas_universidad"] = p.j.stats.get("fiestas_universidad", 0) + 1
        p.cambiar_animo(AJ("fiesta_animo"))
        if p.vida_realista():
            p.j.sueno = min(100.0, p.j.sueno + AJ("fiesta_sueno"))
        e.final = " ".join(x for x in (estado["extra"], tr("Vuelves a casa de madrugada. Son las {hora}.").format(hora=p.hora_txt())) if x)
    e.al_acabar = fin
    e.al_salir = lambda: (p.pasar_horas(AJ("fiesta_horas") * max(0.1, e.hechos / max(1, e.total))), setattr(e, "final", tr("Te vas pronto de la fiesta.")))
    e.bucle("musica_local", 0.35)
    frases = AJ.lista("frases_fiesta")
    if frases:
        e.paso(0.5, tr("la fiesta"), lambda: e.decir(frases[0]))

    def que_haces():
        def charlar():
            e.decir(AJ.frase("frases_fiesta_charlar"))
            extra = []
            for comp in comps:
                comp["amistad"] = min(100, int(comp.get("amistad", 0)) + AJ.entero("amistad_fiesta"))
                if comp["amistad"] >= AJ("amistad_numero") and not comp.get("numero"):
                    comp["amistad"] -= AJ.entero("amistad_charla")       # uni_charlar vuelve a sumar lo suyo
                    extra.append(p.uni_charlar(c, comp))
            estado["extra"] = " ".join(x for x in extra if x)
        e.elegir(tr("¿Qué haces?"), [
            (tr("Bailar"), tr("Hasta que te duelan los pies."), lambda: e.decir(AJ.frase("frases_fiesta_bailar"))),
            (tr("Charlar con tus compañeros de clase"), tr("Os hacéis más amigos."), charlar),
            (tr("Seguir en un rincón con un refresco"), tr("Miras cómo se divierten los demás."), lambda: e.decir(tr("Te quedas en un rincón, mirando el ambiente.")))])
    e.paso(AJ("seg_medio"), tr("la fiesta"), que_haces)
    for t in frases[1:]:
        e.paso(AJ("seg_medio"), tr("la fiesta"), lambda t=t: e.decir(t))
    p.uni_una_vez("fiesta")
    p.app.abrir(e)
    return e


def menu_carrera(p, c, refrescar):
    """La ficha de una carrera antes de matricularse."""
    from .menus import Menu, Opcion
    app = p.app

    def matricular():
        if p.uni_matricular(c):
            app.cerrar(m)
            refrescar()
    pide = tr(". Piden prestigio {n}").format(n=c["prestigio"]) if c["prestigio"] else ""
    ops = [Opcion(c["desc"] or c["nombre"], ayuda=tr("De qué va la carrera.")),
           Opcion(tr("Asignaturas: {lista}").format(lista=", ".join(c["asignaturas"])),
                  ayuda=tr("Se hacen en orden. Cada una lleva {n} clases y un examen.").format(n=c["clases"])),
           Opcion(tr("Cada asignatura cuesta {euros} de matrícula{pide}").format(euros=euros(c["precio"]), pide=pide), ayuda=tr("Con beca, nada.")),
           Opcion(c["abre"] or tr("Un título universitario."), ayuda=tr("Lo que te abre el título.")),
           Opcion(tr("Matricularte"), matricular, ayuda=tr("Será tu carrera. Si estabas en otra, lo que llevabas se guarda."))]
    m = Menu(app, c["nombre"], ops)
    app.abrir(m)
    return m


def menu_lugar(p, l):
    from .menus import Menu, Opcion
    from .encuentros import dia_semana
    app = p.app
    if p.j.veh:
        app.decir(tr("{nombre}. Bájate del vehículo con F para entrar.").format(nombre=l.nombre), True)
        return None
    fiesta_ahora = dia_semana(p) == AJ.entero("fiesta_dia") and p.reloj >= AJ("fiesta_hora") * 60 and (not p.en_servidor or p.sv_ciudad())
    if not p.uni_abierta() and not fiesta_ahora and not p.en_servidor:
        app.son("error")
        app.decir(AJ.frase("frases_cerrada", abre=f"{AJ.entero('abre')}:00"), True)
        return None

    def refrescar():
        m.refrescar(False)

    def titulo():
        return l.nombre + ". " + p.uni_resumen()

    if p.en_servidor and p.sv_ciudad() and p.uni_una_vez("servidor"):
        p.decir(tr("En este servidor la universidad abre a cualquier hora; las clases, en su horario. Tu progreso va con tu personaje."))

    def accion(f, motivo):
        def g():
            if motivo():
                app.son("error")
                return app.decir(motivo(), True)
            f()
        return g

    def opciones():
        ops = []
        if p.uni_motivo():
            return [Opcion(p.uni_motivo(), ayuda=tr("Aquí se estudia en una partida propia."))]
        c = p.uni_actual()
        if c is not None:
            pr = p.uni_prog(c["id"])
            if p.uni_acabada(c):
                ops.append(Opcion(tr("La ceremonia de graduación: recoger tu título de {carrera}").format(carrera=c["nombre"]), lambda: graduacion(p, l, c), callado=True,
                                  ayuda=tr("En el paraninfo, con la toga y el birrete. Al acabar, el título es tuyo para siempre.")))
            else:
                asignatura = p.uni_asignatura(c)
                if pr["pagada"] != pr["asig"]:
                    precio = p.uni_precio(c)
                    ops.append(Opcion(tr("Pagar la matrícula de {asignatura}: {euros}").format(asignatura=asignatura, euros=euros(precio)) if precio else
                                      tr("Matricularte en {asignatura}: con beca, gratis").format(asignatura=asignatura),
                                      lambda: (p.uni_pagar(c), refrescar()), ayuda=tr("Cada asignatura se paga al empezarla.")))
                ops.append(Opcion(lambda: tr("Ir a clase de {asignatura}").format(asignatura=asignatura) + (". " + p.uni_motivo_clase(c) if p.uni_motivo_clase(c) else ""),
                                  accion(lambda: clase(p, l, c), lambda: p.uni_motivo_clase(c)), callado=True,
                                  ayuda=tr("La clase, por partes y con su sonido: el profesor explica y tú decides qué haces. Pasan dos horas. Una al día, de lunes a viernes.")))
                ops.append(Opcion(lambda: tr("Presentarte al examen de {asignatura}").format(asignatura=asignatura) + (". " + p.uni_motivo_examen(c) if p.uni_motivo_examen(c) else ""),
                                  accion(lambda: examen(p, l, c), lambda: p.uni_motivo_examen(c)), callado=True,
                                  ayuda=tr("Unas preguntas de la carrera. La nota sale de lo que aciertas y de lo que te has preparado en clase y estudiando en la biblioteca. Con un cinco, apruebas.")))
                if not pr["beca"]:
                    ops.append(Opcion(tr("Pedir una beca"), lambda: (p.uni_pedir_beca(c), refrescar()),
                                      ayuda=tr("Con una media de {media} o más, o con mucho prestigio y poco dinero, la matrícula te sale gratis mientras no suspendas.").format(media=nota_txt(AJ("beca_media")))))
            comps = p.uni_companeros(c)
            ops.append(Opcion(lambda: tr("Tus compañeros de clase: {lista}").format(lista=", ".join(x["nombre"] + (tr(", que te dio su número") if x.get("numero") else "") for x in comps)),
                              ayuda=tr("Charlando en clase o en las fiestas os hacéis amigos; con bastante amistad te dan su número y pueden venir contigo a otros planes, como el fútbol.")))
            if fiesta_ahora and not p.uni_hecho_hoy("fiesta"):
                ops.append(Opcion(tr("Ir a la fiesta de la facultad"), lambda: fiesta(p, l, c), callado=True,
                                  ayuda=tr("Los viernes por la noche, en el patio. Sube el ánimo, os hace más amigos y quita horas de sueño.")))
            ops.append(Opcion(tr("Dejar la carrera"), lambda: (p.uni().update(carrera=""), app.decir(tr("Dejas la carrera. Lo que llevas aprobado se guarda, por si vuelves."), True), refrescar()),
                              ayuda=tr("Lo que llevas se guarda: si te vuelves a matricular, sigues donde lo dejaste.")))
        for cc in CARRERAS:
            if c is not None and cc["id"] == c["id"]:
                continue
            if cc["id"] in p.uni()["graduados"]:
                ops.append(Opcion(tr("{carrera}: ya tienes el título").format(carrera=cc["nombre"]), ayuda=cc["abre"]))
                continue
            ops.append(Opcion(tr("{carrera}: {n} asignaturas, {euros} cada una").format(carrera=cc["nombre"], n=len(cc["asignaturas"]), euros=euros(cc["precio"])),
                              lambda cc=cc: menu_carrera(p, cc, refrescar), ayuda=cc["desc"]))
        ops += __import__("juego.asignaturas", fromlist=["x"]).opciones_universidad(p, l, refrescar)      # las asignaturas sueltas que abren algo (1.8.3)
        return ops
    m = Menu(app, titulo, opciones, intro=AJ.frase("frases_entrar", lugar=l.nombre) if p.uni_una_vez("entrar") else None)
    app.abrir(m)
    return m


def menu_movil(p):
    from .menus import Menu, Opcion
    ops = [Opcion(lambda: p.uni_resumen(), ayuda=tr("A clase y a los exámenes se va a la universidad: la de San Lucero, o la de la localidad de un mod que tenga una."))]
    for i in p.uni()["graduados"]:
        c = carrera(i)
        if c:
            ops.append(Opcion(tr("Título: {carrera}").format(carrera=c["nombre"]), ayuda=c["abre"]))
    c = p.uni_actual()
    if c is not None and p.uni_prog(c["id"])["notas"]:
        ops.append(Opcion(tr("Tus notas en {carrera}: {notas}. Media: {media}").format(carrera=c["nombre"], notas=", ".join(nota_txt(n) for n in p.uni_prog(c["id"])["notas"]),
                                                                                       media=nota_txt(p.uni_media(c))),
                          ayuda=tr("Las notas de las asignaturas que has aprobado en esta carrera y su media.")))
    p.app.abrir(Menu(p.app, tr("Tus estudios en la universidad"), ops))
