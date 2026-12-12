"""Juicios orales en la sala: como abogado defensor, fiscal o juez (propuesta de un jugador para la vida honrada).

Es la carrera de abogado del oficio que se juega (oficios_jugados.py) llevada a la sala. En los juzgados (el Ayuntamiento
de Puerto Bravo, o los juzgados de justicia.json), «Trabajar en una vista oral» deja elegir el papel y uno de los casos del
día. Para la defensa hace falta el grado en Derecho; para la fiscalía y para juzgar, además, experiencia: los juicios
ganados y las jornadas bien hechas de abogado en la comisaría.

Cada vista se juega por menús y por oído, con la sala sonando: el caso, las declaraciones de los testigos y las pruebas,
que se escuchan una a una; «Señalar una contradicción» entre dos de ellas (un testigo que vio lo que una prueba dice que
no pudo ver); y luego los alegatos, eligiendo argumentos, o la sentencia, si juzgas. Un argumento que se apoya en una
contradicción que no has encontrado no convence; señalar algo que no se contradice resta. No todos son culpables: el fiscal
puede retirar la acusación y el juez absolver.

Las revisiones son aparte: gente sin dinero que lleva años presa por algo que no hizo. Se defienden gratis. Si ganas, sube
mucho tu prestigio, la calle lo cuenta, la persona te llama para darte las gracias y llegan más casos así; si pierdes, se
nota el peso unos días. Condenar a un inocente pesa igual.

Opciones (Vida, reputación y consecuencias): «Juicios orales» (normales, fáciles, difíciles o no) y «Revisiones de presos
inocentes». Solo sin conexión. Subsistema p.sis.juicios; lo que guarda, en j.juicios (estado_vida_civica.py). Los números
y las frases (ajuste_juicios_orales), los papeles (roles_juicio) y los casos (juicios_orales) están en
data/datos/vida_civica.json y en el editor de mods.
"""
import random

from . import genero, justicia, oficios_jugados
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

GRADOS = ("normal", "facil", "dificil", "no")
ROLES = ("defensa", "fiscal", "juez")
PENAS = ("leve", "media", "grave")
FAVORECE = ("defensa", "acusacion")

AJ = Ajustes("ajuste_juicios_orales", {
    "facil": 0.7, "dificil": 1.3, "fallo_resta": 1, "fallos_max": 3, "argumentos_max": 2, "sin_base": -1,
    "casos_dia": 3, "horas": 5, "categoria_pct": 10, "perder_pct": 40,
    "prestigio_inocente": 4, "prestigio_revision": 10, "prestigio_culpable": 1, "prestigio_pena": 1, "prestigio_error": 3,
    "animo_gana": 5, "animo_peso": 4, "peso_dias": 4, "peso_revision_dias": 8,
    "revision_peso": 25, "revision_extra": 15, "revision_max": 70, "vistos_max": 4,
}, {
    "frases_entrada": [tr("Entras en la sala. Bancos de madera, el escudo de Puerto Bravo en la pared y un ventilador que no gira.")],
    "frases_rol_defensa": [tr("Hoy defiendes a {acusado}, acusad[o|a] de {cargo}.")],
    "frases_rol_fiscal": [tr("Hoy acusas, en nombre de la fiscalía, a {acusado}, por {cargo}.")],
    "frases_rol_juez": [tr("Hoy presides la sala. Se juzga a {acusado} por {cargo}.")],
    "frases_revision": [tr("Es una revisión: {acusado} lleva {anos} años en prisión y jura que no lo hizo. No tiene dinero para pagarte.")],
    "frases_hoy": [tr("Hoy ya has trabajado en una vista. Vuelve mañana.")],
    "frases_sin_casos": [tr("Hoy no hay vistas para ti en este juzgado.")],
    "frases_requisito_titulo": [tr("Para trabajar de {rol} hace falta uno de estos estudios: {lista}.")],
    "frases_requisito_experiencia": [tr("Para trabajar de {rol} hace falta más experiencia: {n} juicios ganados o jornadas bien hechas de abogado. Llevas {tienes}.")],
    "frases_contradiccion": [tr("«¡Señoría!», dices. {texto}")],
    "frases_contradiccion_otra": [tr("Lo señalas, pero eso no ayuda a tu parte: {texto}")],
    "frases_ya_dicha": [tr("Eso ya lo has señalado.")],
    "frases_no_contradice": [tr("«Eso no se contradice, letrad[o|a]», dice el juez. La sala murmura.")],
    "frases_sin_fallos": [tr("La sala ya no te escucha: has señalado demasiadas cosas que no eran.")],
    "frases_mismo": [tr("Tienes que elegir dos cosas distintas.")],
    "frases_argumento_sin_base": [tr("Sin nada que lo sostenga, la sala no se lo cree.")],
    "frases_retirar": [tr("Te levantas: «Señoría, a la vista de lo que ha salido aquí, la fiscalía retira la acusación».")],
    "frases_absuelto": [tr("El juez golpea el mazo: {acusado}, absuelt[o|a]. Puede irse a casa.")],
    "frases_condenado": [tr("El juez golpea el mazo: {acusado}, condenad[o|a] a una pena {pena}.")],
    "frases_justo": [tr("Se ha hecho justicia.")],
    "frases_injusto_inocente": [tr("Al salir lo sabes: {acusado} no lo hizo, y va a pagar por ello.")],
    "frases_culpable_libre": [tr("Has ganado. Al salir, tu cliente no te mira a los ojos.")],
    "frases_revision_gana": [tr("{acusado} sale por la puerta de los juzgados después de {anos} años. Llora, te abraza y no sabe qué decir.")],
    "frases_revision_pierde": [tr("{acusado} vuelve a la furgoneta con la cabeza baja. Te cuesta dormir.")],
    "frases_peso": [tr("Sigues pensando en {quien}. Hoy te cuesta concentrarte.")],
    "frases_agradece": [tr("Te llama {acusado}: «Solo quería darte las gracias. Hoy he desayunado en una terraza, mirando el mar.»")],
    "frases_paga": [tr("Cobras {euros} por la vista.")],
    "frases_mas_revisiones": [tr("Se corre la voz en la cárcel: más presos sin dinero piden que lleves su caso.")],
    "lugares": ["ayuntamiento"],
    "pena_leve": [tr("leve")], "pena_media": [tr("media")], "pena_grave": [tr("grave")],
}, cero=("fallo_resta", "prestigio_inocente", "prestigio_revision", "prestigio_culpable", "prestigio_pena", "prestigio_error", "animo_gana",
         "animo_peso", "peso_dias", "peso_revision_dias", "revision_peso", "revision_extra", "categoria_pct", "perder_pct", "horas"),
   negativos=("sin_base",))


def lista(p, clave):
    v = (getattr(p, "datos", None) or {}).get(clave)
    return [x for x in v if isinstance(x, dict) and x.get("id")] if isinstance(v, list) else []


def num(x, serie=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return serie


def grado(p):
    v = p.cfg["juicios_orales"]
    return v if v in GRADOS else "normal"


def activo(p):
    return grado(p) != "no" and not getattr(p, "en_servidor", False)


def _may(t):
    t = genero.resolver(str(t)).strip()
    return t[:1].upper() + t[1:]


def _rellenar(t, **kw):
    t = str(t)
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return _may(t)


# ====================================================================== una vista
class Vista:
    """Un juicio que se está celebrando: lo oído, las contradicciones halladas, los fallos y los argumentos."""

    def __init__(self, sis, caso, rol):
        self.sis, self.p, self.caso, self.rol = sis, sis.p, caso, rol
        self.oidos = set()
        self.halladas = []
        self.fallos = 0
        self.puntos = 0.0
        self.elegidos = []
        self.retirada = False
        self.menu = None

    # ------------------------------------------------------------- lo del caso
    def partes(self):
        """Las declaraciones y las pruebas: [(id, nombre, texto, sonido)]."""
        out = [(str(d["id"]), tr("Declara {quien}").format(quien=d.get("quien", "")), str(d.get("texto", "")), str(d.get("sonido") or "murmullo"))
               for d in self.caso.get("declaraciones") or [] if isinstance(d, dict) and d.get("id")]
        out += [(str(x["id"]), tr("Prueba: {nombre}").format(nombre=x.get("nombre", "")), str(x.get("texto", "")), str(x.get("sonido") or "sello_documentos"))
                for x in self.caso.get("pruebas") or [] if isinstance(x, dict) and x.get("id")]
        return out

    def contradicciones(self):
        return [c for c in self.caso.get("contradicciones") or [] if isinstance(c, dict) and c.get("id") and c.get("a") and c.get("b")]

    def umbral(self):
        f = {"facil": AJ("facil"), "dificil": AJ("dificil")}.get(grado(self.p), 1.0)
        return max(1.0, num(self.caso.get("dificultad"), 3) * f)

    def acusado(self):
        return str(self.caso.get("acusado") or tr("la persona acusada"))

    # ------------------------------------------------------------- empezar
    def abrir(self):
        p, c = self.p, self.caso
        p.son("sala_juicio", cat="interfaz", vol=0.5)
        p.son("mazo_juez", cat="interfaz", vol=0.7)
        txt = [AJ.frase("frases_entrada"), _rellenar(AJ.frase("frases_rol_" + self.rol), acusado=self.acusado(), cargo=c.get("cargo", ""))]
        if c.get("revision"):
            txt.append(_rellenar(AJ.frase("frases_revision"), acusado=self.acusado(), anos=int(num(c.get("anos"), 1))))
        txt.append(tr("Escucha las declaraciones y las pruebas, y señala lo que no cuadra."))
        self.menu = Menu(p.app, lambda: tr("La vista: {titulo}").format(titulo=c.get("titulo", "")), self.ops, escapable=False, intro=_may(" ".join(txt)))
        p.app.abrir(self.menu)

    def ops(self):
        c = self.caso
        out = [Opcion(tr("El caso"), lambda: self.p.app.decir(_may(c.get("resumen", "")), True), ayuda=tr("De qué va el juicio. Intro lo vuelve a leer."))]
        for ident, nombre, texto, son in self.partes():
            out.append(Opcion(nombre + ("" if ident in self.oidos else tr(" (sin oír)")), (lambda i=ident, t=texto, s=son: self.oir(i, t, s)),
                              ayuda=tr("Intro lo escucha. Lo que dice cada uno se puede contradecir con lo que dice otro o con una prueba.")))
        out.append(Opcion(tr("Señalar una contradicción ({n} encontradas)").format(n=len(self.halladas)), self.senalar,
                          ayuda=tr("Eliges una declaración o una prueba y luego otra que no cuadra con ella. Si de verdad se contradicen, ayuda a tu parte; "
                                   "si no, la sala te cree menos.")))
        if self.rol == "juez":
            out.append(Opcion(tr("Dictar sentencia"), self.sentencia, ayuda=tr("Absolver o condenar, y con qué pena. Lo justo depende de lo que ha pasado de verdad.")))
        else:
            out.append(Opcion(tr("Pasar a los alegatos"), self.alegatos, ayuda=tr("Eliges los argumentos con los que cierras. Los que se apoyan en una contradicción encontrada convencen.")))
        return out

    def oir(self, ident, texto, son):
        self.oidos.add(ident)
        self.p.son(son, cat="interfaz", vol=0.5)
        self.p.app.decir(_may(texto), True)
        self.menu.refrescar(False)

    # ------------------------------------------------------------- las contradicciones
    def senalar(self):
        app = self.p.app
        partes = self.partes()
        if self.fallos >= AJ.entero("fallos_max"):
            return app.decir(AJ.frase("frases_sin_fallos"), True)

        def primera(a, nombre_a):
            def f():
                app.cerrar(m1)
                ops2 = [Opcion(nombre, (lambda b=i: self.comprobar(a, b, m2)), ayuda=_may(texto)[:200]) for i, nombre, texto, _ in partes if i != a]
                ops2.append(Opcion(tr("Cancelar"), lambda: app.cerrar(m2)))
                m2 = Menu(app, tr("¿Con qué no cuadra {nombre}?").format(nombre=nombre_a), ops2)
                app.abrir(m2)
            return f
        ops1 = [Opcion(nombre, primera(i, nombre), ayuda=_may(texto)[:200]) for i, nombre, texto, _ in partes]
        ops1.append(Opcion(tr("Cancelar"), lambda: app.cerrar(m1)))
        m1 = Menu(app, tr("¿Qué no cuadra? Elige lo primero"), ops1)
        app.abrir(m1)

    def comprobar(self, a, b, menu=None):
        p = self.p
        if menu is not None and menu in p.app.pila:
            p.app.cerrar(menu)
        if a == b:
            return p.app.decir(AJ.frase("frases_mismo"), True)
        c = next((x for x in self.contradicciones() if {str(x["a"]), str(x["b"])} == {a, b}), None)
        if c is None:
            self.fallos += 1
            self.puntos -= AJ("fallo_resta")
            p.son("error", cat="interfaz", vol=0.6)
            p.son("murmullo", cat="interfaz", vol=0.4)
            p.app.decir(_may(AJ.frase("frases_no_contradice")), True)
        elif c["id"] in self.halladas:
            p.app.decir(AJ.frase("frases_ya_dicha"), True)
        else:
            self.halladas.append(c["id"])
            mia = "acusacion" if self.rol == "fiscal" else "defensa"
            if self.rol == "juez" or c.get("favorece", "defensa") == mia:
                self.puntos += num(c.get("puntos"), 2)
                p.son("po_mazo" if self.rol == "juez" else "murmullo", cat="interfaz", vol=0.5)
                p.app.decir(_rellenar(AJ.frase("frases_contradiccion"), texto=c.get("texto", "")), True)
            else:
                p.son("murmullo", cat="interfaz", vol=0.5)
                p.app.decir(_rellenar(AJ.frase("frases_contradiccion_otra"), texto=c.get("texto", "")), True)
            if c.get("prueba") and self.caso.get("corrupto"):
                self.p.sis.informante.dar_prueba("juicio", str(self.caso["corrupto"]))     # lo que sale en la sala, para la redacción (informante.py)
        if self.menu is not None:
            self.menu.refrescar(False)
        return c

    # ------------------------------------------------------------- los alegatos
    def argumentos(self):
        return [x for x in self.caso.get("argumentos") or [] if isinstance(x, dict) and x.get("rol") == self.rol and x.get("texto")]

    def valor(self, x):
        req = str(x.get("requiere") or "")
        if req and req not in self.halladas:
            return AJ("sin_base")
        return num(x.get("puntos"), 1)

    def alegatos(self):
        app = self.p.app

        def elegir(x):
            def f():
                self.elegidos.append(x["texto"])
                v = self.valor(x)
                self.puntos += v
                self.p.son("murmullo", cat="interfaz", vol=0.4)
                dicho = _may(x.get("r") or "") if v > 0 or not x.get("requiere") else AJ.frase("frases_argumento_sin_base")
                app.decir(tr("«{texto}». {dicho}").format(texto=x["texto"], dicho=dicho), True)
                if len(self.elegidos) >= AJ.entero("argumentos_max"):
                    app.cerrar(m)
                    self.veredicto()
                else:
                    m.refrescar(False)
            return f

        def ops():
            out = [Opcion(x["texto"], elegir(x), ayuda=tr("Un argumento para cerrar. Si se apoya en algo que no has demostrado, no convence."))
                   for x in self.argumentos() if x["texto"] not in self.elegidos]
            if self.rol == "fiscal":
                out.append(Opcion(tr("Retirar la acusación"), lambda: (app.cerrar(m), self.retirar()),
                                  ayuda=tr("Si lo que ha salido en la sala dice que no fue, lo justo es no acusar. La persona sale libre.")))
            out.append(Opcion(tr("Terminar el alegato"), lambda: (app.cerrar(m), self.veredicto()), ayuda=tr("El juez decide con lo que has dicho.")))
            return out
        m = Menu(app, tr("Tus alegatos: elige hasta {n} argumentos").format(n=AJ.entero("argumentos_max")), ops, escapable=False)
        app.abrir(m)

    def retirar(self):
        self.retirada = True
        self.p.app.decir(AJ.frase("frases_retirar"), True)
        self.resolver(condena=False, pena="")

    def veredicto(self):
        condena = self.puntos >= self.umbral() if self.rol == "fiscal" else self.puntos < self.umbral()
        pena = str(self.caso.get("pena_justa") or "media") if condena else ""
        self.resolver(condena, pena)

    # ------------------------------------------------------------- la sentencia, si juzgas
    def sentencia(self):
        app = self.p.app

        def dictar(condena, pena):
            return lambda: (app.cerrar(m), self.resolver(condena, pena))
        ops = [Opcion(tr("Absolver"), dictar(False, ""), ayuda=tr("No ha quedado probado: sale libre."))]
        ops += [Opcion(tr("Condenar con una pena {pena}").format(pena=AJ.frase("pena_" + x)), dictar(True, x),
                       ayuda=tr("Culpable. La pena, según lo que hizo.")) for x in PENAS]
        ops.append(Opcion(tr("Volver a la vista"), lambda: app.cerrar(m)))
        m = Menu(app, tr("La sentencia"), ops)
        app.abrir(m)

    # ------------------------------------------------------------- el final
    def resolver(self, condena, pena):
        if self.menu is not None and self.menu in self.p.app.pila:
            self.p.app.cerrar(self.menu)
        self.sis.acabar(self, condena, pena)


# ====================================================================== el subsistema
@registrar
class JuiciosOrales(Subsistema):
    nombre = "juicios"

    def __init__(self, p):
        super().__init__(p)
        self.ultima = None                       # la vista que se está celebrando, o la última

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.juicios

    def activo(self):
        return activo(self.p)

    def revisiones(self):
        return self.activo() and bool(self.p.cfg["juicios_revision"])

    def roles(self):
        return [r for r in lista(self.p, "roles_juicio") if r["id"] in ROLES]

    def casos(self):
        return lista(self.p, "juicios_orales")

    def lugares(self):
        return set(AJ.lista("lugares")) | {z.get("lugar") for z in justicia.JUZGADOS if z.get("lugar")}

    def nombre_rol(self, r):
        return (r.get("nombre_f") or r.get("nombre") or r["id"]) if self.j.genero == "m" else (r.get("nombre") or r["id"])

    # ------------------------------------------------------------------ la carrera
    def experiencia(self):
        """Juicios ganados más las jornadas bien hechas de abogado en la comisaría (oficios_jugados.py)."""
        n = int(int(self.st.ganados) * self.p.sis.estilos.factor("juicio_experiencia"))      # con la ley como estilo, cuenta más (estilos.py)
        o = oficios_jugados.oficio("abogado")
        if o is not None:
            n += int(self.p.sis.oficios.registro(o).get("bien", 0))
        return n

    def categoria(self):
        o = oficios_jugados.oficio("abogado")
        return int(self.p.sis.oficios.registro(o).get("categoria", 1)) if o is not None else 1

    def motivo(self, r):
        p = self.p
        if p.sis.estilos.motivo_juicio():                        # inhabilitado por un soborno que salió a la luz (estilos.py)
            return p.sis.estilos.motivo_juicio()
        titulos = [t for t in (r.get("requisito_titulos") or []) if t]
        if titulos and not set(p.hon_titulos()) & set(titulos):
            return AJ.frase("frases_requisito_titulo", rol=self.nombre_rol(r), lista=", ".join(p.hon_titulo_nombre(t) for t in titulos[:4]))
        n = int(num(r.get("experiencia"), 0))
        if self.experiencia() < n:
            return AJ.frase("frases_requisito_experiencia", rol=self.nombre_rol(r), n=n, tienes=self.experiencia())
        return ""

    # ------------------------------------------------------------------ los casos del día
    def del_dia(self, rol, rng=None):
        """Los casos que hay hoy para ese papel: unos cuantos, con más revisiones cuantas más has ganado."""
        p, st = self.p, self.st
        rng = rng or random.Random(f"{getattr(p.j, 'semilla', 0)}-juicios-{p.dia}-{rol}")
        cand = [c for c in self.casos() if rol in (c.get("roles") or ROLES)
                and (not c.get("revision") or (rol == "defensa" and self.revisiones()))]
        frescos = [c for c in cand if c["id"] not in (st.vistos or [])]
        cand = frescos or cand
        if not cand:
            return []
        rev = min(AJ("revision_max"), AJ("revision_peso") + AJ("revision_extra") * int(st.revisiones))
        pesos = [max(0.1, rev if c.get("revision") else 100 - rev) for c in cand]
        out = []
        while cand and len(out) < AJ.entero("casos_dia"):
            c = rng.choices(cand, weights=pesos)[0]
            k = cand.index(c)
            cand.pop(k)
            pesos.pop(k)
            out.append(c)
        return out

    # ------------------------------------------------------------------ entrar
    def opciones_lugar(self, l):
        if not self.activo() or l is None or l.id not in self.lugares() or not self.roles():
            return []
        texto = tr("Trabajar en una vista oral: defensa, fiscalía o juzgado")
        if self.st.dia == self.p.dia:
            texto += ". " + tr("Hoy ya has trabajado")
        return [Opcion(texto, self.menu_roles,
                       ayuda=tr("Un juicio de verdad, por partes: escuchas a los testigos y las pruebas, señalas lo que no cuadra y eliges tus argumentos, "
                                "o dictas sentencia. No todos son culpables. Hace falta el grado en Derecho, y para acusar o juzgar, experiencia. Una al día."))]

    def menu_roles(self):
        p = self.p
        app = p.app
        if self.st.dia == p.dia:
            return app.decir(AJ.frase("frases_hoy"), True)

        def ops():
            out = []
            for r in self.roles():
                motivo = self.motivo(r)
                out.append(Opcion(_may(self.nombre_rol(r)) + ((". " + motivo) if motivo else ""), (lambda r=r: self.menu_casos(r, m)),
                                  ayuda=_may(r.get("desc") or tr("Tu papel en la sala."))))
            out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return out
        m = Menu(app, tr("¿Con qué papel?"), ops)
        app.abrir(m)

    def menu_casos(self, r, m_roles=None):
        p, app = self.p, self.p.app
        motivo = self.motivo(r)
        if motivo:
            p.son("error", cat="interfaz")
            return app.decir(motivo, True)
        casos = self.del_dia(r["id"])
        if not casos:
            return app.decir(AJ.frase("frases_sin_casos"), True)

        def empezar(c):
            def f():
                app.cerrar(m)
                if m_roles is not None and m_roles in app.pila:
                    app.cerrar(m_roles)
                self.empezar(c, r["id"])
            return f
        ops = []
        for c in casos:
            t = tr("{titulo}: {acusado}, por {cargo}").format(titulo=c.get("titulo", ""), acusado=c.get("acusado", ""), cargo=c.get("cargo", ""))
            if c.get("revision"):
                t += ". " + tr("Revisión: lleva {n} años en prisión").format(n=int(num(c.get("anos"), 1)))
            ops.append(Opcion(_may(t), empezar(c), ayuda=_may(c.get("resumen") or "")))
        ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        m = Menu(app, tr("Los casos de hoy"), ops)
        app.abrir(m)

    def empezar(self, caso, rol):
        self.st.dia = self.p.dia
        self.st.vistos = (list(self.st.vistos or []) + [caso["id"]])[-AJ.entero("vistos_max"):]
        v = Vista(self, caso, rol)
        self.ultima = v
        v.abrir()
        self.p.sis.estilos.al_empezar_vista(v)                   # con la ley como estilo, a veces alguien quiere que pierdas (estilos.py)
        return v

    # ------------------------------------------------------------------ el final
    def acabar(self, v, condena, pena):
        p, st, c = self.p, self.st, v.caso
        culpable = bool(c.get("culpable"))
        justo = condena == culpable
        ganado = (not condena) if v.rol == "defensa" else justo
        reg = st.por_rol.setdefault(v.rol, {"ganados": 0, "perdidos": 0})
        if ganado:
            st.ganados += 1
            reg["ganados"] += 1
        else:
            st.perdidos += 1
            reg["perdidos"] += 1
        p.j.stats["juicios_orales"] = p.j.stats.get("juicios_orales", 0) + 1
        p.son("mazo_juez", cat="interfaz", vol=0.8)
        acusado = v.acusado()
        texto = [_rellenar(AJ.frase("frases_condenado") if condena else AJ.frase("frases_absuelto"), acusado=acusado, pena=AJ.frase("pena_" + pena) if pena else "")]
        fin = c.get("fin_condenado") if condena else c.get("fin_absuelto")
        if fin:
            texto.append(_may(fin))
        prestigio, animo = 0.0, 0.0
        if c.get("revision"):
            if not condena:
                st.revisiones += 1
                st.agradece = list(st.agradece or []) + [c["id"]]
                texto.append(_rellenar(AJ.frase("frases_revision_gana"), acusado=acusado, anos=int(num(c.get("anos"), 1))))
                prestigio += AJ("prestigio_revision")
                animo += AJ("animo_gana") * 2
                p.cm_suceso("inocente_liberado")                     # la calle lo cuenta (crimen_memoria.py)
                p.pe_apuntar("juicio_revision", que=acusado)         # y el periódico de mañana (periodico.py)
                if self.revisiones() and st.revisiones in (1, 3, 6):
                    texto.append(AJ.frase("frases_mas_revisiones"))
            else:
                st.revisiones_perdidas += 1
                texto.append(_rellenar(AJ.frase("frases_revision_pierde"), acusado=acusado))
                self._pesar(acusado, AJ.entero("peso_revision_dias"))
                animo -= AJ("animo_peso") * 2
        elif not culpable and not condena:
            prestigio += AJ("prestigio_inocente")
            animo += AJ("animo_gana")
            texto.append(AJ.frase("frases_justo"))
        elif not culpable and condena:
            prestigio -= AJ("prestigio_error") if v.rol != "defensa" else 0
            texto.append(_rellenar(AJ.frase("frases_injusto_inocente"), acusado=acusado))
            self._pesar(acusado, AJ.entero("peso_dias"))
            animo -= AJ("animo_peso")
        elif culpable and condena:
            if v.rol != "defensa":
                prestigio += AJ("prestigio_culpable") + (AJ("prestigio_pena") if pena == c.get("pena_justa") else 0)
                texto.append(AJ.frase("frases_justo"))
        elif v.rol == "defensa":
            texto.append(AJ.frase("frases_culpable_libre"))
        else:
            prestigio -= AJ("prestigio_error")
        if not c.get("revision"):
            paga = self.paga(v.rol, ganado)
            if paga > 0:
                p.dar_dinero(paga, tr("Una vista oral"))
                texto.append(AJ.frase("frases_paga", euros=euros(paga)))
        p.pasar_horas(AJ("horas"))
        if prestigio:
            texto.append(p.sis.estilos.nota("juicio_prestigio").strip())
        p.app.decir(_may(" ".join(x for x in texto if x)), True)
        if prestigio:
            p.cambiar_ciudadania(prestigio * p.sis.estilos.factor("juicio_prestigio"))      # la ley como estilo: se gana y se pierde más (estilos.py)
        if animo:
            p.cambiar_animo(animo)
        return ganado

    def paga(self, rol, ganado):
        r = next((x for x in self.roles() if x["id"] == rol), {})
        base = num(r.get("paga"), 0) * (1 + AJ("categoria_pct") / 100.0 * (self.categoria() - 1))
        return int((base if ganado else base * AJ("perder_pct") / 100.0) * self.p.sis.estilos.factor("juicio_paga"))

    def _pesar(self, quien, dias):
        self.st.peso = max(int(self.st.peso), int(dias))
        self.st.pesa = quien

    def _al_dia(self, dia):
        p, st = self.p, self.st
        if not self.activo():
            return
        if st.agradece:
            c = next((x for x in self.casos() if x["id"] == st.agradece[0]), None)
            st.agradece = list(st.agradece[1:])
            if c is not None:
                t = _rellenar(c.get("agradece") or AJ.frase("frases_agradece"), acusado=c.get("acusado", ""))
                p.son("movil", cat="interfaz", vol=0.6)
                p.sis.movil.notificar(t)
                p.decir(t)
        if int(st.peso) > 0:
            st.peso = int(st.peso) - 1
            p.decir(_rellenar(AJ.frase("frases_peso"), quien=st.pesa or tr("aquel juicio")))
            p.cambiar_animo(-AJ("animo_peso"))

    def resumen(self):
        st = self.st
        t = tr("Juicios: {g} ganados y {pe} perdidos.").format(g=st.ganados, pe=st.perdidos)
        if st.revisiones or st.revisiones_perdidas:
            t += " " + tr("Has sacado de la cárcel a {n} personas inocentes.").format(n=st.revisiones)
        if int(st.peso) > 0 and st.pesa:
            t += " " + tr("Te sigue pesando lo de {q}.").format(q=st.pesa)
        return t


def opciones(lista_p, si_no, D):
    return [
        lista_p("juicios_orales", tr("Juicios orales"),
                {"normal": tr("normales"), "facil": tr("fáciles"), "dificil": tr("difíciles"), "no": tr("no")},
                tr("Con normales, que es lo de serie, en los juzgados (el Ayuntamiento) puedes trabajar en una vista oral una vez al día: como abogado "
                   "defensor (con el grado en Derecho), como fiscal o como juez (además, con experiencia: juicios ganados y jornadas de abogado). "
                   "Escuchas las declaraciones y las pruebas, señalas las contradicciones entre testigos o pruebas y eliges tus argumentos, o dictas "
                   "sentencia. No todos son culpables: el fiscal puede retirar la acusación. Con fáciles, convencer cuesta menos; con difíciles, más. "
                   "Con no, no hay vistas. Solo jugando sin conexión.")),
        si_no("juicios_revision", tr("Revisiones de presos inocentes"),
              tr("Con sí, que es lo de serie, como defensa también llegan revisiones: gente sin dinero que lleva años presa por algo que no hizo. "
                 "Se defienden gratis. Si ganas, sube mucho tu prestigio, te llaman para darte las gracias y llegan más casos así; si pierdes, se nota "
                 "el peso unos días. Con no, solo hay juicios normales."), depende=D("juicios_orales", cuando=lambda c: c["juicios_orales"] != "no")),
    ]
