"""Cruzarte por la calle con la gente que ya conoces (issue 304).

De vez en cuando, uno de los que pasean es alguien de tu Vida social o de tus conocidos que vive en esa localidad y no está
en otro sitio. Al acercarte a pie se dice quién es y dónde está; con la J le saludas, hablas con tus palabras, le preguntas
qué se cuenta o abres su ficha para quedar, y te contesta según su carácter y cómo estéis. Cada persona, como mucho una vez
al día; saludarla acerca un poco, también una vez al día.

- Tu pareja te saluda como pareja; quien es tu ex y sigue dolido, corta.
- Mientras la tienes al lado, estáis juntos para lo que pide hacerse en persona (encuentros.juntos).
- Si le haces daño tú, lo vuestro cambia, según «Si atacas a alguien que conoces» (agresion_social.py).

La persona es un peatón de la calle más (`q.conocido` dice quién es), así que cuenta en el tope de gente. Los números y las
frases, en calle_cielo.json, sección gente_conocida. Solo jugando en solitario."""
import random

from . import agresion_social, conocidos_mas, encuentros, epocas
from . import mundo as M
from . import pareja_altibajos
from .ajustes import Ajustes
from .familia import huecos
from .i18n import tr
from .menus import EntradaTexto, Menu, Opcion
from .nombres_gente import NombresGente
from .subsistemas import Subsistema, registrar

GRADOS = ("pocas", "normal", "muchas")
_AZAR = random.Random()                          # aparte del azar del juego

AJ = Ajustes("gente_conocida", {
    "espera_pocas": 1200, "espera_normal": 600, "espera_muchas": 240, "prob": 40,
    "avisa_metros": 28, "al_lado_metros": 9, "desde": 8, "hasta": 23,
    "afinidad": 2, "amistad": 3, "culpa_segundos": 3, "susto_segundos": 1.5,
}, {
    "frases_cruce": [tr("Alguien que conoces: {quien}. {donde}. Con la J, a su lado, le saludas.")],
    "frases_saludo_amable": [tr("{n}: ¡Qué alegría verte! ¿Cómo te va todo?"), tr("{n}: ¡Hombre, tú por aquí! Dame un abrazo.")],
    "frases_saludo_hablador": [tr("{n}: ¡Anda, qué casualidad! Justo me estaba acordando de ti. No veas la semana que llevo."), tr("{n}: ¡Pero bueno! Ven, que tengo que contarte una cosa.")],
    "frases_saludo_seco": [tr("{n}: Hola."), tr("{n}: Ah, eres tú. Buenas.")],
    "frases_saludo_timido": [tr("{n}: Hola... No te había visto. ¿Qué tal?"), tr("{n}: Ay, hola. Qué vergüenza, voy hech{o} un desastre.")],
    "frases_saludo_chulo": [tr("{n}: Mira quién anda suelt[o|a] por mi barrio."), tr("{n}: ¿Qué pasa? Hoy es tu día de suerte: me has encontrado.")],
    "frases_saludo_pareja": [tr("{n} te ve, se le ilumina la cara y te da un beso: «Qué bien encontrarte»."), tr("{n} te coge de la mano: «¿Me echabas de menos?».")],
    "frases_saludo_otra_vez": [tr("{n}: Otra vez tú. Anda, que se nos va el día.")],
    "frases_despedida": [tr("{n}: Me alegro de verte. Hablamos."), tr("{n}: Venga, cuídate. Nos vemos.")],
    "frases_ataque": [tr("{n} no se lo puede creer: le has hecho daño tú. No quiere volver a saber de ti.")],
    "frases_ataque_conocido": [tr("{n} no se lo puede creer: le has hecho daño tú. Borra tu número y ya no está entre tus conocidos.")],
    "frases_grave": [tr("{n} queda malherid{o} y se recupera en el hospital. No quiere volver a saber de ti.")],
    "frases_muere": [tr("Has matado a {n}, que se había parado a saludarte.")],
}, cero=("prob", "afinidad", "amistad", "desde"))

CARACTERES = ("amable", "hablador", "seco", "timido", "chulo")
# El temperamento de las personas de Vida social (relaciones.json) que se saluda como cada carácter de la gente de la calle.
_TEMPERAMENTOS = {"apasionado": "hablador", "fiel": "amable", "estable": "amable", "inquieto": "chulo", "independiente": "seco"}


def opciones(si_no, lista_p, D):
    return [
        lista_p("conocidos_calle", tr("Cruzarte con gente que conoces"),
                {"no": tr("no"), "pocas": tr("pocas veces"), "normal": tr("normal"), "muchas": tr("a menudo")},
                tr("De vez en cuando, uno de los que pasean por la calle es alguien que ya conoces, de tu Vida social o de tus conocidos, que vive en esa localidad. Al acercarte a pie se dice quién es "
                   "y dónde está, y con la J, a su lado, le saludas, hablas con tus palabras, le preguntas qué se cuenta o abres su ficha para quedar. Contesta según su carácter y cómo estéis: tu "
                   "pareja, con cariño, y quien es tu ex y sigue dolido, con frialdad. Con normal, que es lo de serie, te cruzas con alguien cada diez minutos o más, y con cada persona una vez al día "
                   "como mucho. Con no, solo les ves en sus sitios, como antes. Si le haces daño, lo vuestro se resiente. Solo jugando en solitario.")),
    ]


@registrar
class GenteConocida(Subsistema):
    nombre = "gente_conocida"

    def __init__(self, p):
        super().__init__(p)
        self.t = AJ("espera_normal") * 0.3       # segundos hasta que pueda salir alguien
        self.q = None                            # la persona de la calle que es alguien que conoces
        self.dicho = False

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    # ------------------------------------------------------------------ quién puede salir
    def activo(self):
        return self.p.cfg["conocidos_calle"] in GRADOS and not self.p.en_servidor

    def candidatos(self):
        """[(clave, "social" o "conocido", datos)] de quien podría estar paseando ahora por aquí."""
        p, j = self.p, self.j
        vistos = j.gente_conocida.vistos
        r = []
        if p.vida_sentimental():
            for pid in list(j.relaciones):
                pers = p.persona_social(pid)
                if pers is None or vistos.get("s:" + pid) == p.dia or not self._libre(pid, pers):
                    continue
                r.append(("s:" + pid, "social", pers))
        for k in j.conocidos:
            clave = "c:" + str(k.get("nombre", "")) + "|" + str(k.get("oficio", ""))
            if k.get("nombre") and k.get("mapa") == p.mundo.id and vistos.get(clave) != p.dia:
                r.append((clave, "conocido", k))
        return r

    def _libre(self, pid, pers):
        """¿Puede andar esta persona de tu Vida social por la calle ahora mismo?"""
        p = self.p
        if pid in self.j.agresion_social.muertos or p.sis.agresion_social.le_teme(pid) or not encuentros.sale_en_vida_social(p, pid):
            return False
        if not encuentros.misma_localidad(p, pers) or encuentros.quedada_en_curso(p, pid) is not None or encuentros.juntos(p, pers):
            return False
        c = getattr(p, "chofer", None)
        if c and pid in (c.get("conocido"), c.get("pareja")):
            return False
        return encuentros.modo(p) == "apagado" or not encuentros.presente(p, pers)      # con horarios, no a la hora en que está en su sitio

    def _momento(self):
        """¿Es buen momento para cruzarte con alguien?"""
        p = self.p
        hora = p.reloj / 60.0
        return (self.q is None and self.t <= 0 and not p.j.estrellas and not p.mision and not epocas.en_otra(p)
                and AJ("desde") <= hora < AJ("hasta") and not p.guerra)

    # ------------------------------------------------------------------ sale a la calle
    def al_salir(self, q):
        """Alguien acaba de salir a la calle: a lo mejor es alguien que conoces. Devuelve True si lo es."""
        if not self.activo() or not self._momento() or not NombresGente._corriente(q) or _AZAR.random() * 100 >= AJ("prob"):
            return False
        cand = self.candidatos()
        if not cand:
            self.t = 30.0
            return False
        self.poner(q, *_AZAR.choice(cand))
        return True

    def poner(self, q, clave, tipo, quien):
        """Esa persona de la calle pasa a ser alguien que conoces."""
        p = self.p
        g = str(quien.get("genero") or "")
        f = NombresGente.bautizar(q, str(quien["nombre"]), g if g in ("h", "m") else "")
        f.update(presentado=True, invitado=True, disponible=True, caracter=self.caracter(tipo, quien))
        if tipo == "social":
            pid = quien["id"]
            r = p.relacion(pid)
            f.update(edad=p.vs_edad_de(quien), relacion=p.relacion_ia_txt(pid), confianza=int(min(60, r["afinidad"] * 0.6)) + (15 if self.j.pareja == pid else 0))
            f["oficio"] = str(quien.get("oficio") or "").strip() or str(quien.get("desc") or "").split(".")[0].strip() or f["oficio"]
        else:
            f.update(edad=quien.get("edad", f["edad"]), oficio=quien.get("oficio", f["oficio"]), confianza=max(30, conocidos_mas.amistad(quien)))
        q.conocido = {"clave": clave, "tipo": tipo, "datos": quien, "saludado": False, "agredido": None}
        self.q, self.dicho = q, False
        dia = p.dia
        vistos = self.j.gente_conocida.vistos
        self.j.gente_conocida.vistos = {k: d for k, d in vistos.items() if d == dia}      # los de otros días ya no hacen falta
        self.j.gente_conocida.vistos[clave] = dia
        self.t = AJ("espera_" + self.p.cfg["conocidos_calle"]) * _AZAR.uniform(0.7, 1.4) if self.activo() else 0.0

    def caracter(self, tipo, quien):
        c = str(quien.get("caracter") or "")
        if c not in CARACTERES and tipo == "social":
            t = pareja_altibajos.temperamento_de(self.p, quien) or {}
            c = _TEMPERAMENTOS.get(t.get("id"), "")
        return c if c in CARACTERES else "amable"

    # ------------------------------------------------------------------ cada fotograma
    def _al_tiempo(self, minutos, dt=0.0):
        self.t = max(0.0, self.t - dt)
        q, p = self.q, self.p
        if q is None:
            return
        c = q.conocido
        if q not in p.personas and c["agredido"] is None:
            self.q = None
            return
        if getattr(q, "atracado", False) and c["agredido"] is None:      # atracarle también es hacerle daño
            c["agredido"] = p.t
        if c["agredido"] is not None:
            if p.t - c["agredido"] > AJ("susto_segundos"):
                self._fin(q, "ataque")
            return
        if not self.dicho and not self.j.veh and not p.mision_en_escena() and q.dist(*p.pos()) <= AJ("avisa_metros"):
            self.dicho = True
            p.son("afinidad_sube", xy=(q.x, q.y), ref=10, maxd=60, cat="interfaz", vol=0.6)
            p.decir(AJ.frase("frases_cruce", quien=self.quien_txt(q), donde=f"{M.metros(q.dist(*p.pos()))}, {p.direccion_txt(q.x, q.y)}"))

    def quien_txt(self, q):
        """«Lucía, tu pareja», «Marta, de tu Vida social», «Paco, fontanero, uno de tus conocidos»."""
        c = q.conocido
        mujer = q.ficha["genero"] == "m"
        n = q.nombre
        if c["tipo"] == "conocido":
            return (tr("{n}, {oficio}, una de tus conocidas") if mujer else tr("{n}, {oficio}, uno de tus conocidos")).format(n=n, oficio=q.ficha["oficio"])
        pid = c["datos"]["id"]
        if self.j.pareja == pid:
            return tr("{n}, tu pareja").format(n=n)
        if self.p.relacion(pid).get("estado") == "ex":
            return tr("{n}, tu ex").format(n=n)
        return tr("{n}, de tu Vida social").format(n=n)

    def al_lado(self, pid):
        """¿Tienes al lado, en la calle, a esa persona de tu Vida social? (encuentros.juntos)"""
        q = self.q
        return (q is not None and q.conocido["tipo"] == "social" and q.conocido["datos"]["id"] == pid and not q.muerto and not q.hostil
                and q.conocido["agredido"] is None and q in self.p.personas and q.dist(*self.p.pos()) <= AJ("al_lado_metros"))

    # ------------------------------------------------------------------ hablar
    def hablar(self, q):
        """J al lado de esa persona. Devuelve True si era alguien que conoces."""
        if getattr(q, "conocido", None) is None or q.conocido["agredido"] is not None or q.estado == "huye" or q.ficha["ofendido"]:
            return False
        self._menu(q)
        return True

    def _hielo(self, q, que):
        """La frase cortante de tu ex, si sigue dolido, o cadena vacía."""
        c, p = q.conocido, self.p
        if c["tipo"] == "social" and p.hielo_ex(p.relacion(c["datos"]["id"])):
            return p.frase_hielo(que, c["datos"])
        return ""

    def frase(self, clave, q):
        return huecos(AJ.frase(clave), {"nombre": q.nombre, "genero": q.ficha["genero"]})

    def saludar(self, q):
        """Le saludas: contesta según su carácter y, la primera vez del día, os acerca un poco."""
        p, c = self.p, q.conocido
        p.son("murmullo", xy=(q.x, q.y), vol=0.5)
        frio = self._hielo(q, "charla")
        if frio:
            return frio
        if c["saludado"]:
            return self.frase("frases_saludo_otra_vez", q)
        c["saludado"] = True
        datos = c["datos"]
        if c["tipo"] == "social":
            pid = datos["id"]
            if not p._hecho_hoy(p.relacion(pid), "calle") and AJ.entero("afinidad"):
                p.sumar_afinidad(pid, AJ.entero("afinidad"))
                p.cambiar_animo(1)
            if self.j.pareja == pid:
                return self.frase("frases_saludo_pareja", q)
        elif datos.get("calle_dia") != p.dia:
            datos["calle_dia"] = p.dia
            conocidos_mas.sumar(p, datos, AJ.entero("amistad"))
            p.cambiar_animo(1)
        return self.frase("frases_saludo_" + q.ficha["caracter"], q)

    def _menu(self, q):
        p, app, c = self.p, self.p.app, q.conocido

        def decir(f):
            return lambda: app.decir(f(), True)

        def rumor():
            return self._hielo(q, "charla") or p.responder(q, "rumor")

        def libre():
            def hecho(texto):
                if not texto.strip():
                    return
                frio = self._hielo(q, "charla")
                if frio:
                    app.decir(frio, True)
                    return
                antes = q.ficha["confianza"]
                if p.ia_disponible():
                    app.decir(tr("Espera un momento."), True)
                app.decir(p.responder_libre(q, texto), True)
                if q.ficha["confianza"] < antes - 5:             # le has faltado: también se nota en lo vuestro
                    if c["tipo"] == "social":
                        p.sumar_afinidad(c["datos"]["id"], -3)
                    else:
                        conocidos_mas.sumar(p, c["datos"], -5)
                if q.estado in ("huye", "ataca", "sigue") or q.hostil or q not in p.personas:
                    app.cerrar(m)
            app.abrir(EntradaTexto(app, tr("Qué le dices a {nombre}").format(nombre=q.nombre), hecho, maximo=200,
                                   ayuda=tr("Escribe con tus palabras: cómo te ha ido, una pregunta, un cumplido, lo que quieras. ")
                                   + (tr("Con el modo IA, contesta con libertad.") if p.ia_disponible() else tr("El juego entiende de qué va lo que escribes y contesta a eso."))))

        def ficha():
            app.cerrar(m)
            if c["tipo"] == "social":
                from . import menus_adultos
                menus_adultos.vida_social(p, directo=c["datos"]["id"])
            else:
                encuentros.menu_quedar_conocido(p, c["datos"])

        def adios():
            app.cerrar(m)
            app.decir(self._hielo(q, "charla") or self.frase("frases_despedida", q), True)
        m = Menu(app, self.quien_txt(q), [
            Opcion(tr("Saludar"), decir(lambda: self.saludar(q)), ayuda=tr("Te contesta según su carácter y cómo estéis. La primera vez del día os acerca un poco.")),
            Opcion(tr("Hablar con tus palabras"), libre, ayuda=tr("Escribes lo que quieras decirle y te contesta.")),
            Opcion(tr("Preguntar qué se cuenta"), decir(rumor), ayuda=tr("Lo que te diga sale de lo que de verdad está pasando en tu partida.")),
            Opcion(tr("Abrir su ficha de Vida social") if c["tipo"] == "social" else tr("Quedar para tomar algo"), ficha,
                   ayuda=tr("Todo lo que podéis hacer: quedar, darle un regalo, salir a dar una vuelta. Estáis juntos, así que vale también lo que pide hacerse en persona.")
                   if c["tipo"] == "social" else tr("Eliges la hora y quedáis en un bar de su localidad.")),
            Opcion(tr("Despedirte"), adios, ayuda=tr("Sigue su camino."))])
        app.abrir(m)

    # ------------------------------------------------------------------ si le haces daño
    def al_golpe(self, q, atropello):
        """combate.danar_persona: le han dado a alguien. Si es quien conoces y has sido tú, se acuerda."""
        c = getattr(q, "conocido", None)
        if c is None or c["agredido"] is not None:
            return
        p = self.p
        tuyo = (atropello and p.j.veh is not None) or p.t - getattr(p, "_t_ultimo_ataque", -999.0) < AJ("culpa_segundos")
        if tuyo:
            c["agredido"] = p.t

    def al_caer(self, q):
        """combate.danar_persona: ha caído."""
        c = getattr(q, "conocido", None)
        if c is not None and c["agredido"] is not None:
            self._fin(q, "muere" if agresion_social.grado(self.p) == "todo" else "grave")

    def _fin(self, q, que):
        """Lo que queda de lo vuestro después de atacarle, según la opción de agredir a gente que conoces."""
        p, j, c = self.p, self.j, q.conocido
        if self.q is not q:
            return
        self.q = None
        if agresion_social.grado(p) == "no":
            return
        if c["tipo"] == "conocido":
            j.conocidos[:] = [k for k in j.conocidos if k is not c["datos"]]
            p.son("ruptura", cat="interfaz")
            p.decir(self.frase({"muere": "frases_muere", "grave": "frases_grave"}.get(que, "frases_ataque_conocido"), q), True)
            return
        p.sis.agresion_social.en_la_calle(c["datos"]["id"], c["datos"], muere=que == "muere")
        p.decir(self.frase("frases_" + que, q), True)
