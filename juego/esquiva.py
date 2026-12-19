"""La persona que no se deja conquistar (1.8.5, foro 999 a 1001).

Una persona única del mundo, que no es de nadie y es muy difícil de encontrar y de ganarse: mujer si te atraen las
mujeres, hombre si te atraen los hombres (Opciones, Contenido para adultos, A quién te atrae; con «todos», una de las
dos, al azar de la partida). Su ficha, en los datos (vida_cotidiana.json, perfiles_esquiva): de serie, Vera Lasko o
Adrián Lasko, tasador de joyas y relojes antiguos llegado del norte, elegante, con un anillo antiguo de plata que no se
quita nunca, buena puntería, genio vivo y la costumbre de tomarse las cosas al pie de la letra.

Cómo va:

- Antes de conocerla. Unos días al principio se oye hablar de ella. Sale pocos días, nunca dos seguidos, a uno de sus
  sitios (el mirador, el casino, la joyería, el museo, el hotel, el faro, el club de golf o la galería de tiro) y a
  unas horas; si entras en ese sitio a esa hora, la ves. Con el móvil, en la gente, a veces se sabe por dónde anda hoy.
- Los encuentros. Una vez al día: una escena con varias formas de reaccionar (escenas_esquiva). Lo que le gusta, que
  estés a su altura sin presumir, que cumplas lo que dices, el silencio a tiempo, la verdad aunque no sea bonita, sube
  su confianza; lo que no, los piropos, las prisas, las mentiras, preguntar por su pasado, la baja, y a veces se deja
  de ver unos días.
- Ser alguien. No basta con caerle bien: para que te reconozca, para que te dé su número y para ser pareja tienes que
  ser alguien en la ciudad, por un camino o por otro: misiones completadas, dinero, propiedades y fama (en la calle o
  entre los vecinos, lo que sea más alto). Tres niveles, con sus números en los datos.
- Su número. Con confianza y el segundo nivel, te lo da: entra en tu vida social como cualquier otra persona, con las
  citas, los regalos, la noche, vivir juntos, la boda y los hijos de siempre. Pero lo que acerca, con ella acerca menos,
  y lo que aleja, aleja más.
- Sus pruebas. De vez en cuando te cita en uno de sus sitios a una hora exacta. Si estás (entrando en el sitio a esa
  hora, media hora arriba o abajo), cuenta mucho; si no, la relación se enfría.
- Pareja, la noche y la boda tienen su propio listón: más química, pruebas cumplidas, días juntos y el tercer nivel.
  Y no comparte: con otra pareja no hay nada que hacer.
- Si rompéis, se va de la ciudad para siempre.

Opción «persona_esquiva» (Opciones, Contenido para adultos): normal, difícil (de serie), muy difícil o no. Va con la
vida sentimental (el contenido para adultos o la vida sentimental sin él). Solo sin conexión.

Subsistema p.sis.esquiva; lo que guarda del protagonista va en j.esquiva (estado_esquiva.py). Escucha «dia_nuevo».
Los números, las frases, sus sitios, sus dos fichas y las escenas están en vida_cotidiana.json y en el editor de mods.
"""
import random
import re

from . import contenido, museos
from .i18n import tr
from .ajustes import Ajustes
from .encuentros import dia_semana
from .familia import huecos as _huecos
from .menus import Dialogo, Menu, Opcion
from .subsistemas import Subsistema, registrar
from . import voces

AJ = Ajustes("persona_esquiva", {
    # cuántos días de cada cien sale a algún sitio, por grado
    "aparece_normal": 30, "aparece_dificil": 20, "aparece_muy_dificil": 12,
    # la confianza para que te dé su número, por grado
    "numero_normal": 45, "numero_dificil": 60, "numero_muy_dificil": 75,
    "reconoce_pct": 50,                  # con este tanto de esa confianza, te reconoce (fase 3)
    # cuánto de lo que acerca con los demás acerca con ella (por ciento), por grado, y cuánto más aleja
    "gana_normal": 70, "gana_dificil": 50, "gana_muy_dificil": 35, "pierde_pct": 150,
    # para ser pareja: la química y las pruebas cumplidas, por grado
    "pareja_normal": 70, "pareja_dificil": 80, "pareja_muy_dificil": 90,
    "pruebas_normal": 1, "pruebas_dificil": 2, "pruebas_muy_dificil": 3,
    # los días de pareja antes de la primera noche y antes de prometerse, por grado
    "noche_normal": 3, "noche_dificil": 6, "noche_muy_dificil": 10,
    "promesa_normal": 15, "promesa_dificil": 30, "promesa_muy_dificil": 45, "promesa_afinidad": 90,
    # ser alguien: lo que se pide en el grado difícil para cada nivel (en normal, la mitad; en muy difícil, vez y media)
    "misiones_1": 10, "dinero_1": 50000, "fama_1": 20, "propiedades_1": 0,
    "misiones_2": 30, "dinero_2": 300000, "fama_2": 45, "propiedades_2": 3,
    "misiones_3": 60, "dinero_3": 1000000, "fama_3": 70, "propiedades_3": 6,
    "afinidad_numero": 10,               # la química con la que entra en tu vida social
    "aviso_dia": 3,                      # el día en que se empieza a hablar de ella
    "pista_pct": 50,                     # cuántas veces de cada cien se sabe por dónde anda hoy
    "fuera_min": 2, "fuera_max": 5,      # los días que se deja de ver tras algo que no le ha gustado
    "prueba_pct": 18,                    # cada medianoche, la probabilidad de que te cite
    "prueba_margen": 30,                 # los minutos de margen, antes y después de la hora
    "prueba_afinidad": 10, "prueba_falla": 12,
    "pedir_pronto": 10,                  # la confianza que pierde si le pides el número antes de tiempo
    "elegancia": 70,                     # con esta elegancia o más (joyas_puestas.py), lo que acerca un encuentro suma uno
}, {
    "sitios": ["mirador@19-23", "casino@21-24", "joyeria_pb@11-14", "museo@11-14", "hotel@20-24", "faro@6-9", "golf@9-12",
               "galeria_tiro_puesto@17-20"],
    "frases_aviso": [tr("En el puerto se habla de {h:un hombre|una mujer} que llegó hace poco a la ciudad: elegante, con un anillo antiguo de plata y muy pocas "
                        "ganas de que le hablen. Nadie sabe dónde vive. Dicen que aparece en los sitios caros, y en otros que no lo son tanto, a horas raras.")],
    "frases_aparece": [tr("Hay alguien aquí que no encaja: {quien}. No mira a nadie, y todo el mundo {h:le|la} mira.")],
    "frases_pista": [tr("Dicen que hoy anda por {lugar}, de {desde} a {hasta}."), tr("Alguien {h:lo|la} ha visto camino de {lugar}. Suele estar de {desde} a {hasta}.")],
    "frases_sin_pista": [tr("Hoy nadie sabe nada de {quien}."), tr("Hoy no {h:lo|la} ha visto nadie.")],
    "frases_se_va": [tr("{Quien} se va sin despedirse."), tr("{Quien} se levanta. «Hasta otra.» No dice cuándo.")],
    "frases_nivel_1": [tr("«No hablo de mí con quien todavía no ha hecho nada en esta ciudad.» Te lo dice sin desprecio, como quien da la hora.")],
    "frases_nivel_2": [tr("«Mi número no se lo doy a cualquiera. Cuando esta ciudad sepa quién eres, pregúntamelo otra vez.»")],
    "frases_nivel_3": [tr("«Contigo me río. Pero no me ato a alguien que todavía está empezando.»")],
    "frases_numero_pronto": [tr("«¿Mi número? Ni siquiera sabes mi nombre entero.» {Quien} se va, y tardará en volver.")],
    "frases_numero_si": [tr("{Quien} te mira un rato largo. Luego escribe su número en el reverso de una tarjeta de tasador{h:|a}. «{n}. Si llamas para nada, no vuelvo "
                            "a contestar.» Ya está en tu vida social.")],
    "frases_reconoce": [tr("{Quien} te reconoce y, por primera vez, no hace como que no te ha visto.")],
    "frases_prueba": [tr("Un mensaje de {n}: «Mañana a las {hora} en {lugar}. Ni antes ni después.»")],
    "frases_prueba_ok": [tr("{n} mira el reloj cuando llegas. «A la hora.» No dice nada más, pero se queda contigo un buen rato.")],
    "frases_prueba_falla": [tr("Un mensaje de {n}, a medianoche: «Te esperé. Una vez.»")],
    "frases_veto_pareja": [tr("{n} niega despacio. «Todavía no. Cuando sea que sí, te lo diré yo.»")],
    "frases_veto_otra": [tr("«Tienes a alguien. Yo no comparto, y no me pongo a la cola.»")],
    "frases_veto_noche": [tr("{n} te para con una mano en el pecho. «Despacio. Lo que corre, se rompe.»")],
    "frases_veto_promesa": [tr("«¿Prometernos? Te quiero. Dame tiempo para creérmelo.»")],
    "frases_perdida": [tr("{n} se ha ido de la ciudad. Su número ya no existe. Hay puertas que se cierran una sola vez.")],
}, cero=("pista_pct", "prueba_pct", "propiedades_1", "propiedades_2", "propiedades_3", "fama_1", "pedir_pronto", "reconoce_pct",
         "misiones_1", "dinero_1", "pruebas_normal", "pruebas_dificil", "pruebas_muy_dificil", "noche_normal", "noche_dificil",
         "noche_muy_dificil", "promesa_normal", "promesa_dificil", "promesa_muy_dificil", "fuera_min", "fuera_max", "aviso_dia"))

GRADOS = ("normal", "dificil", "muy_dificil", "no")
ESCALA = {"normal": 0.5, "dificil": 1.0, "muy_dificil": 1.5}
PIDS = ("esquiva_m", "esquiva_h")


def grado(p):
    v = p.cfg["persona_esquiva"]
    return v if v in GRADOS else "dificil"


def activo(p):
    return contenido.permite(p, "esquiva") and grado(p) != "no" and p.vida_sentimental()


def es_suyo(pid):
    return pid in PIDS


def _sitio(texto):
    """«mirador@19-23» -> ("mirador", 19, 23): el sitio y de qué hora a qué hora. Hasta 24 como mucho: a medianoche se va."""
    try:
        lugar, horas = str(texto).split("@", 1)
        a, b = horas.split("-", 1)
        return lugar.strip(), int(a), int(b)
    except ValueError:
        return None


def _en_franja(hora, desde, hasta):
    return desde <= hora < hasta


# Lo que dice entre comillas, en cualquier idioma: «...», “...”, „...” o "..."
_CITA = re.compile(r'«([^»]*)»|“([^”]*)”|„([^”“]*)[”“]|"([^"]*)"')


def trozos(texto):
    """[(es_suyo, texto)]: lo que dice ella (entre comillas, sin ellas) y lo que cuenta el narrador, en orden."""
    out, k = [], 0
    for m in _CITA.finditer(texto):
        antes = texto[k:m.start()].strip()
        if antes:
            out.append((False, antes))
        dicho = next(g for g in m.groups() if g is not None).strip()
        if dicho:
            out.append((True, dicho))
        k = m.end()
    resto = texto[k:].strip()
    if resto:
        out.append((False, resto))
    return out


def clave_voz(clave_frase):
    """La «misión» con la que se graban sus frases: esq_<escena> o esq_<frase> (frases_numero_si -> esq_numero_si)."""
    return "esq_" + str(clave_frase).replace("frases_", "", 1)


@registrar
class Esquiva(Subsistema):
    nombre = "esquiva"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    # ------------------------------------------------------------------ quién es
    def _genero(self):
        """Mujer u hombre, según lo que te atrae. Se decide al verla por primera vez y ya no cambia, salvo que aún no
        hayáis hablado y cambies lo que te atrae."""
        st, p = self.j.esquiva, self.p
        pref = p.cfg["atraccion"]
        quiere = "m" if pref == "mujeres" else "h" if pref == "hombres" else None
        if st.genero in ("m", "h") and (st.fase >= 2 or quiere in (None, st.genero)):
            return st.genero
        if quiere is None:
            quiere = random.Random(f"{getattr(self.j, 'semilla', 0)}-esquiva").choice(("m", "h"))
        st.genero = quiere
        return quiere

    def pid(self):
        return "esquiva_" + self._genero()

    def perfil(self):
        """Su ficha, de los datos, como una persona de la vida social."""
        pid = self.pid()
        for x in self.p.datos.get("perfiles_esquiva", []):
            if isinstance(x, dict) and x.get("id") == pid:
                return dict(x)
        g = self._genero()
        return {"id": pid, "nombre": "Vera Lasko" if g == "m" else "Adrián Lasko", "genero": g, "edad": 34, "lugar": "joyeria_pb",
                "desc": tr("Tasadora de joyas y relojes antiguos.") if g == "m" else tr("Tasador de joyas y relojes antiguos."), "gustos": ["museo"], "regalo": "reloj"}

    def su_nombre(self):
        return str(self.perfil().get("nombre", ""))

    def quien(self):
        """Cómo la llamas: por su nombre, si ya te lo ha dicho; si no, por lo que se ve de ella."""
        if self.j.esquiva.fase >= 4:
            return self.su_nombre()
        return tr("la mujer del anillo antiguo") if self._genero() == "m" else tr("el hombre del anillo antiguo")

    def huecos(self, texto, **kw):
        q = self.quien()
        kw.setdefault("quien", q)
        kw.setdefault("Quien", q[:1].upper() + q[1:])
        kw.setdefault("n", self.su_nombre())
        return _huecos(str(texto), {"genero": self._genero(), "nombre": kw["n"]}, **kw)

    def frase(self, clave, **kw):
        return self.huecos(AJ.frase(clave), **kw)

    def dicha(self, clave, **kw):
        """Una frase suya, con lo que hace falta para buscar su voz: (texto, misión, paso)."""
        lista = AJ.lista(clave)
        if not lista:
            return ("", None, 0)
        k = random.randrange(len(lista))
        return (self.huecos(lista[k], **kw), clave_voz(clave), k + 1)

    # ------------------------------------------------------------------ su voz
    def contar(self, partes):
        """Dice lo que pasa: lo que dice ella con su voz grabada, si la hay en este idioma, y lo demás con el lector, en
        un diálogo como los de las misiones; sin ninguna grabación, todo seguido con el lector, como siempre. Cada parte
        es un texto, o (texto, misión, paso) si es suya y puede tener voz (data/voces/persona_esquiva_<idioma>)."""
        p, app = self.p, self.p.app
        partes = [x if isinstance(x, tuple) else (x, None, 0) for x in partes if x and (not isinstance(x, tuple) or x[0])]
        if not partes:
            return
        texto = " ".join(x[0] for x in partes)
        quien = self.su_nombre() if self.j.esquiva.fase >= 4 else self.quien()[:1].upper() + self.quien()[1:]
        lineas, grabadas = [], []
        for t, mision, paso in partes:
            q = 0
            for suyo, trozo in trozos(t):
                if suyo:
                    q += 1
                    lineas.append((quien, trozo))
                    grabadas.append(voces.buscar(mision, paso - 1, q - 1, "@" + self._genero()) if mision else None)     # buscar cuenta desde cero
                else:
                    lineas.append(("Narrador", trozo))
                    grabadas.append(None)
        if not any(grabadas) or not p.cfg["voces_grabadas"]:
            p.decir(texto, True)
            return
        app.abrir(Dialogo(app, lineas, voces=grabadas))

    # ------------------------------------------------------------------ ser alguien
    def _n(self, clave):
        """Un número de los que cambian con el grado: «aparece» -> aparece_dificil."""
        return AJ(clave + "_" + (grado(self.p) if grado(self.p) in ESCALA else "dificil"))

    def estatus(self):
        """Lo que eres en la ciudad: misiones, dinero, propiedades y fama (la más alta de la calle y de los vecinos)."""
        p, j = self.p, self.j
        return {"misiones": len(set(p.completadas)), "dinero": int(j.dinero + j.banco), "propiedades": len(j.propiedades),
                "fama": max(float(j.reputacion), float(j.ciudadania))}

    def falta(self, nivel):
        """Lo que te falta para el nivel 1, 2 o 3: una lista de textos, vacía si ya llegas."""
        e = self.estatus()
        k = ESCALA.get(grado(self.p), 1.0)
        out = []
        pide = {c: AJ(f"{c}_{nivel}") * k for c in ("misiones", "dinero", "propiedades", "fama")}
        if e["misiones"] < pide["misiones"]:
            out.append(tr("más misiones completadas ({a} de {b})").format(a=e["misiones"], b=int(pide["misiones"])))
        if e["dinero"] < pide["dinero"]:
            out.append(tr("más dinero ({a} de {b} euros, entre el bolsillo y el banco)").format(a=e["dinero"], b=int(pide["dinero"])))
        if e["propiedades"] < pide["propiedades"]:
            out.append(tr("más propiedades ({a} de {b})").format(a=e["propiedades"], b=int(pide["propiedades"])))
        if e["fama"] < pide["fama"]:
            out.append(tr("más fama, en la calle o entre los vecinos ({a} de {b})").format(a=int(e["fama"]), b=int(pide["fama"])))
        return out

    # ------------------------------------------------------------------ dónde anda
    def _al_dia(self, dia):
        p, st = self.p, self.j.esquiva
        if not activo(p) or st.perdida:
            return
        self._mirar_ruptura()
        if st.perdida:
            return
        if not st.aviso and dia >= AJ.entero("aviso_dia"):
            st.aviso = True
            self._genero()
            p.decir(self.frase("frases_aviso"))
        self._prueba_al_dia(dia)
        if st.fase >= 4:
            st.sitio = ""                                        # con su número, se queda con ella como con cualquiera
            return
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-esquiva-{dia}")
        sitios = [s for s in (_sitio(x) for x in AJ.lista("sitios")) if s and p.lug(s[0]) is not None and self._abre(p.lug(s[0]), dia, s[1], s[2])]
        st.dia_sitio = dia
        st.sitio = ""
        if not sitios or dia < st.fuera_hasta or st.visto == dia - 1 or rng.random() * 100 >= self._n("aparece"):
            return
        s = rng.choice(sitios)
        st.sitio = f"{s[0]}@{s[1]}-{s[2]}"
        st.visto = dia

    def _abre(self, l, dia, desde, hasta):
        """¿Se puede entrar ese día en ese sitio a esas horas? Un museo cierra su día de descanso y fuera de su horario."""
        m = museos.museo(l)
        if m is None:
            return True
        if m["descanso"] and museos.DIAS[dia_semana(self.p, dia)] == m["descanso"]:
            return False
        return m["abre"] <= desde and hasta <= m["cierra"]

    def aqui(self, l):
        """¿Está ahora en este sitio?"""
        p, st = self.p, self.j.esquiva
        if not activo(p) or st.perdida or st.fase >= 4 or l is None or st.dia_sitio != p.dia or not st.sitio:
            return False
        s = _sitio(st.sitio)
        return bool(s) and s[0] == getattr(l, "id", None) and _en_franja(int(p.reloj // 60) % 24, s[1], s[2])

    def pista(self):
        """Lo que se dice hoy de por dónde anda (en el móvil, una vez la has visto)."""
        p, st = self.p, self.j.esquiva
        s = _sitio(st.sitio) if st.dia_sitio == p.dia else None
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-esquiva-pista-{p.dia}")
        if not s or rng.random() * 100 >= AJ("pista_pct"):
            return self.frase("frases_sin_pista")
        l = p.lug(s[0])
        return self.frase("frases_pista", lugar=p.nombre_lugar(l) if l is not None else s[0], desde=s[1] % 24, hasta=s[2] % 24)

    # ------------------------------------------------------------------ los encuentros
    def _escenas(self):
        st = self.j.esquiva
        todas = [e for e in self.p.datos.get("escenas_esquiva", []) if isinstance(e, dict) and e.get("elecciones")]
        aptas = [e for e in todas if int(e.get("fase_min", 0)) <= st.fase <= int(e.get("fase_max", 3))]
        nuevas = [e for e in aptas if e.get("id") not in st.vistas]
        return nuevas or aptas

    def encuentro(self, l, Menu, Opcion):
        """Te acercas: una escena y lo que haces. Una vez al día."""
        p, st, app = self.p, self.j.esquiva, self.p.app
        if st.hablado == p.dia:
            return
        if st.fase == 0:
            st.fase = 1
        escenas = self._escenas()
        if not escenas:
            return
        e = random.Random(f"{getattr(self.j, 'semilla', 0)}-esquiva-escena-{p.dia}").choice(escenas)
        ops = []
        for el in e.get("elecciones", []):
            if isinstance(el, dict) and el.get("texto"):
                ops.append(Opcion(self.huecos(el["texto"]), lambda el=el: (app.cerrar(m), self._elegir(e, el)), ayuda=self.huecos(el.get("ayuda", ""))))
        if st.fase >= 2:
            ops.append(Opcion(tr("Pedirle su número"), lambda: (app.cerrar(m), self._pedir_numero()),
                              ayuda=tr("Solo cuando de verdad confíe en ti y seas alguien en la ciudad. Antes de tiempo, se va y tarda en volver.")))
        ops.append(Opcion(tr("Dejarl{lo} tranquil{lo} e irte").replace("{lo}", "a" if self._genero() == "m" else "o"),
                          lambda: (app.cerrar(m), self._terminar(0, 0)), ayuda=tr("No pasa nada. A veces es lo mejor.")))
        m = Menu(app, self.huecos(e.get("texto", "")), ops)
        app.abrir(m)

    def _elegir(self, e, el):
        p, st = self.p, self.j.esquiva
        if e.get("id") and e["id"] not in st.vistas:
            st.vistas = list(st.vistas) + [e["id"]]
        n = int(el.get("confianza", 0) or 0)
        if n > 0 and p.sis.joyas.con_elegancia(AJ("elegancia")):
            n += 1                                               # se fija en cómo vas: la elegancia suma un poco (joyas_puestas.py, 1.8.5)
        k = next((i for i, x in enumerate(e.get("elecciones", [])) if x is el), 0)
        partes = [(self.huecos(el.get("respuesta", "")), clave_voz(e.get("id", "")), k + 1)]
        nivel = 1 if st.fase < 3 else 2
        if n > 0 and st.fase >= 2 and self.falta(nivel):
            n = min(n, 2)                                        # te escucha, pero no le basta con eso
            partes.append(self.dicha(f"frases_nivel_{nivel}"))
        self._terminar(n, int(el.get("dias_fuera", 0) or 0), partes)

    def _terminar(self, n, dias_fuera, partes=()):
        p, st = self.p, self.j.esquiva
        st.hablado = p.dia
        st.encuentros += 1
        st.confianza = max(0, min(100, st.confianza + n))
        partes = [x for x in partes if x]
        if st.fase < 2:
            st.fase = 2
        if st.fase == 2 and st.confianza >= self._n("numero") * AJ("reconoce_pct") / 100 and not self.falta(1):
            st.fase = 3
            partes.append(self.frase("frases_reconoce"))
        if dias_fuera > 0 or n < 0:
            fmin = AJ.entero("fuera_min")
            extra = dias_fuera or (random.randint(fmin, max(fmin, AJ.entero("fuera_max"))) if n <= -5 else 0)
            st.fuera_hasta = max(st.fuera_hasta, p.dia + 1 + extra)       # se deja de ver unos días
            p.son("afinidad_baja", cat="interfaz")
        elif n > 0:
            p.son("afinidad_sube", cat="interfaz")
        partes.append(self.dicha("frases_se_va"))
        st.sitio = ""                                            # por hoy, ya no está
        self.contar(partes)

    def _pedir_numero(self):
        p, st = self.p, self.j.esquiva
        if st.confianza < self._n("numero"):
            st.confianza = max(0, st.confianza - AJ.entero("pedir_pronto"))
            self._terminar(0, AJ.entero("fuera_max"), [self.dicha("frases_numero_pronto")])
            return
        if self.falta(2):
            self._terminar(0, 0, [self.dicha("frases_nivel_2")])
            return
        pers = self.perfil()
        r = p.relacion(pers["id"])
        r["contacto"] = pers
        r["afinidad"] = max(int(r.get("afinidad", 0)), AJ.entero("afinidad_numero"))
        r["estado"] = "conocida"
        st.fase = 4
        st.hablado = p.dia
        st.sitio = ""
        p.j.stats["esquiva_numero"] = 1
        p.son("esquiva_aparece", cat="interfaz")
        self.contar([self.dicha("frases_numero_si")])

    # ------------------------------------------------------------------ sus pruebas
    def _prueba_al_dia(self, dia):
        p, st = self.p, self.j.esquiva
        pr = st.prueba
        if pr and int(pr.get("dia", 0)) < dia:                   # no fuiste
            st.prueba = {}
            st.fallos += 1
            r = p.relacion(self.pid())
            r["afinidad"] = max(0, r["afinidad"] - AJ.entero("prueba_falla"))
            p.decir(self.frase("frases_prueba_falla"))
            return
        if pr or st.fase < 4 or p.j.pareja not in (None, "", self.pid()):
            return
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-esquiva-prueba-{dia}")
        if rng.random() * 100 >= AJ("prueba_pct"):
            return
        sitios = [s for s in (_sitio(x) for x in AJ.lista("sitios")) if s and p.lug(s[0]) is not None and self._abre(p.lug(s[0]), dia, s[1], s[2])]
        if not sitios:
            return
        s = rng.choice(sitios)
        hora = rng.randint(s[1], max(s[1], s[2] - 1)) % 24
        st.prueba = {"lugar": s[0], "dia": dia + 1, "hora": hora}
        l = p.lug(s[0])
        p.son("movil", cat="interfaz", vol=0.6)
        p.decir(self.frase("frases_prueba", hora=f"{hora}:00", lugar=p.nombre_lugar(l)))

    def _a_tiempo(self, l):
        p, pr = self.p, self.j.esquiva.prueba
        if not pr or pr.get("lugar") != getattr(l, "id", None) or int(pr.get("dia", -1)) != p.dia:
            return False
        ahora = p.reloj % (24 * 60)
        return abs(ahora - int(pr.get("hora", 0)) * 60) <= AJ("prueba_margen")

    def _cumplir(self):
        p, st = self.p, self.j.esquiva
        st.prueba = {}
        st.pruebas += 1
        p.sumar_afinidad(self.pid(), AJ.entero("prueba_afinidad"))
        self.contar([self.dicha("frases_prueba_ok")])

    # ------------------------------------------------------------------ lo que pide para cada paso
    def afinidad(self, pid, n):
        """Lo que acerca, con ella acerca menos; lo que aleja, más (adultos.sumar_afinidad)."""
        if not es_suyo(pid) or not activo(self.p) or not n:
            return n
        if n > 0:
            return max(1, int(round(n * self._n("gana") / 100)))
        return min(-1, int(round(n * AJ("pierde_pct") / 100)))

    def veto_decir(self, pid, que):
        """Si hay un porqué no, lo dice (con su voz, si la hay) y devuelve True (menus_adultos)."""
        v = self.veto(pid, que)
        if v:
            self.contar([self._veto_dicho or v])
        return bool(v)

    _veto_dicho = None

    def veto(self, pid, que):
        """Por qué no, o "" si puede ser: «pareja», «noche» o «promesa» (menus_adultos)."""
        p = self.p
        self._veto_dicho = None
        if not es_suyo(pid) or not activo(p):
            return ""
        r = p.relacion(pid)
        if que == "pareja":
            if p.j.pareja and p.j.pareja != pid:
                return self._por_que("frases_veto_otra")
            if r["afinidad"] < self._n("pareja") or self.j.esquiva.pruebas < self._n("pruebas"):
                return self._por_que("frases_veto_pareja")
            if self.falta(3):
                return self._por_que("frases_nivel_3")
        elif que == "noche":
            if p.j.pareja != pid or p.dia - int(r.get("pareja_dia", p.dia)) < self._n("noche"):
                return self._por_que("frases_veto_noche")
        elif que == "promesa":
            if p.dia - int(r.get("pareja_dia", p.dia)) < self._n("promesa") or r["afinidad"] < AJ("promesa_afinidad"):
                return self._por_que("frases_veto_promesa")
        return ""

    def _por_que(self, clave):
        self._veto_dicho = self.dicha(clave)
        return self._veto_dicho[0]

    def comprometerse(self, pid, pers):
        if self.veto_decir(pid, "promesa"):
            return
        self.p.hon_comprometerse(pers)

    def _mirar_ruptura(self):
        """Si lo vuestro se ha roto, se va para siempre; y si os habéis casado, el logro."""
        p, st = self.p, self.j.esquiva
        if st.fase < 4:
            return
        r = self.j.relaciones.get(self.pid())
        if not isinstance(r, dict):
            return
        if r.get("compromiso") == "casados":
            p.j.stats["esquiva_boda"] = 1
        if r.get("estado") == "ex" and not r.get("sep"):
            st.perdida = True
            st.prueba = {}
            r.pop("contacto", None)                              # sale de tu vida social
            if p.j.pareja == self.pid():
                p.j.pareja = None
            p.decir(self.frase("frases_perdida"))

    # ------------------------------------------------------------------ los menús
    def opciones_lugar(self, l):
        """En sus sitios: verla, si está; y su cita, si te ha citado aquí."""
        p = self.p
        if not activo(p) or self.j.esquiva.perdida:
            return []
        st = self.j.esquiva
        lista = []
        if self._a_tiempo(l):
            lista.append(Opcion(self.huecos(tr("{n} te espera, a la hora")), self._cumplir, ayuda=tr("La cita a la que te ha citado. Has llegado a tiempo.")))
        if self.aqui(l) and st.hablado != p.dia:
            if getattr(self, "_sonado", None) != (p.dia, l.id):
                self._sonado = (p.dia, l.id)
                p.son("esquiva_aparece", cat="interfaz", vol=0.7)
            texto = self.frase("frases_aparece") if st.fase < 2 else self.huecos(tr("Acercarte a {quien}"))
            lista.append(Opcion(texto, lambda: self.encuentro(l, Menu, Opcion),
                                ayuda=tr("Una persona única, muy difícil de ganarse. Hoy está aquí, a estas horas; otro día, quién sabe. Piensa lo que haces.")))
        return lista

    def opciones_movil(self, p, Opcion):
        """En el móvil, en la gente: lo que se dice de por dónde anda, desde que la has visto y hasta que te da su número."""
        st = self.j.esquiva
        if not activo(p) or st.perdida or not 1 <= st.fase < 4:
            return []
        return [Opcion(self.huecos(tr("Lo que se dice de {quien}")), lambda: p.decir(self.pista(), True),
                       ayuda=tr("A veces se sabe por dónde anda hoy y a qué horas. No sale todos los días, ni dos días seguidos."))]

    def opciones_ficha(self, pid, pers):
        """En su ficha de la vida social: lo que sabes de ella y lo que te falta, y su cita si te ha citado."""
        if not es_suyo(pid) or not activo(self.p):
            return []
        return [Opcion(self.huecos(tr("Lo que sabes de {n}")), lambda: self.p.decir(self.ficha_txt(), True),
                       ayuda=tr("Cómo es, lo que no soporta y lo que te falta para dar el siguiente paso."))]

    def ficha_txt(self):
        p, st = self.p, self.j.esquiva
        partes = [self.huecos(tr("{n} no se toma nada a broma que no sea una broma. Entiende lo que dices al pie de la letra: no prometas lo que no vas "
                                  "a cumplir. No soporta las mentiras, los piropos de manual, las prisas ni que le pregunten por su pasado; lo contará cuando "
                                  "quiera. Valora la puntualidad, el silencio a tiempo y que {h:lo|la} trates de igual a igual. No comparte."))]
        if st.prueba:
            l = p.lug(st.prueba.get("lugar"))
            partes.append(tr("Te ha citado el día {d} a las {h}:00 en {l}.").format(d=st.prueba.get("dia"), h=st.prueba.get("hora"),
                                                                                    l=p.nombre_lugar(l) if l is not None else ""))
        partes.append(tr("Citas a la hora cumplidas: {n}.").format(n=st.pruebas))
        if p.j.pareja != self.pid():
            falta = self.falta(3)
            partes.append(tr("Para ser pareja te falta: {f}.").format(f="; ".join(falta)) if falta else tr("Por lo que eres en la ciudad, ya estás a su altura."))
        return " ".join(partes)


def opciones(lista_p, D, sentimental):
    """La opción, en Contenido para adultos, junto a lo que te atrae (menus_opciones.py)."""
    return [lista_p("persona_esquiva", tr("La persona que no se deja conquistar"),
                    {"dificil": tr("difícil"), "muy_dificil": tr("muy difícil"), "normal": tr("normal"), "no": tr("no")},
                    tr("Una persona única en el mundo, mujer u hombre según lo que te atrae, muy difícil de encontrar y de ganarse. Se oye hablar de ella al "
                       "principio; sale pocos días, a uno de sus sitios caros a unas horas, y si entras en ese sitio a esa hora la ves. Cada encuentro es una "
                       "escena: la verdad, el silencio a tiempo y cumplir lo que dices acercan; los piropos, las prisas y las mentiras alejan, y a veces deja de "
                       "verse unos días. Además tienes que ser alguien en la ciudad: misiones completadas, dinero, propiedades y fama. Con su número entra en tu "
                       "vida social, con citas, la noche, la boda y la familia, pero todo cuesta más, te pone a prueba citándote a una hora exacta y, si rompéis, "
                       "se va para siempre. Con difícil, que es lo de serie, como está pensada; con normal, sale más a menudo y pide la mitad; con muy difícil, "
                       "sale menos y pide más; con no, no existe. Va con la vida sentimental."),
                    depende=sentimental)]
