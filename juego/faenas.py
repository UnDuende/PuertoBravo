"""Las pantallas de los trabajos de la mina, el campo y el ferry (issue 68, versión 1.8.1), que se juegan de oído.

Todas comparten las teclas de una faena (ayuda.TECLAS_FAENA): F1 dice las teclas de esa faena, Tabulador cómo vas y qué
toca, N repite lo último, R descansa y Escape abre el menú para seguir o dejarlo. Las demás teclas son de cada una:

- El turno de la mina (TurnoMina): la jaula, las galerías (flechas para elegir camino en los cruces, siguiendo el ruido
  de los martillos; flecha arriba para avanzar), el tajo (Espacio perfora y pica, Intro carga, flecha arriba empuja la
  vagoneta) y los peligros (flecha abajo para apartarse de un entibado que cruje, retirarse de la pega o del grisú).
- El tractor (FaenaTractor): arar o cosechar, con izquierda y derecha para seguir el surco por el sonido de la tierra
  abierta, e Intro para dar la vuelta en la cabecera.
- La recolección (FaenaRecoleccion): varear aceituna o vendimiar: izquierda y derecha para ponerse bajo la rama que suena,
  Espacio para varear o cortar e Intro para recoger la manta o vaciar el cubo.
- Los sacos (FaenaSacos): Espacio al hombro, flecha arriba hasta el remolque e Intro para dejarlo.
- El marinero del ferry (TurnoMarinero): las voces del contramaestre se cumplen con la tecla que dicen (flechas, Intro,
  Espacio), se atiende al pasaje y se lanza la estacha con Espacio cuando el bolardo suena delante.
- El puente del ferry (PuenteFerry): flecha arriba y abajo llevan el telégrafo, izquierda y derecha el timón; H la bocina,
  A la megafonía y W la velocidad.

Lo que se cobra, los números y las frases salen de trabajos_mundo.py (los datos, trabajos_mundo.json).
"""
from .i18n import tr
import math
import random

import pygame

from . import trabajos_mundo as TM
from .trabajos_mundo import AJ
from .menus import Menu, Opcion

IZQ, DER, ARR, ABA = pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN
INTRO = (pygame.K_RETURN, pygame.K_KP_ENTER)
PAN = {-1: -0.85, 0: 0.0, 1: 0.85}


def _mayus(t):
    t = str(t).lstrip()
    return t[:1].upper() + t[1:]


class Faena:
    """Lo común: hablar, sonar en bucle, el cansancio, las teclas comunes, el menú y el final."""
    pausa_mundo = True
    botones_mando = __import__("juego.mando", fromlist=["x"]).FAENA     # con mando: gatillo derecho Espacio, gatillo izquierdo descansar (1.8.4)
    titulo = ""
    con_descanso = True

    def __init__(self, p, semilla=None):
        self.p, self.app = p, p.app
        self.rng = random.Random(semilla)
        self.t = 0.0
        self.cansancio = 0.0
        self.ultimo = ""
        self.hecho = False
        self.empezado = False
        self.canales = {}

    # ------------------------------------------------------------- hablar y sonar
    def decir(self, texto, interrumpir=False):
        if not texto:
            return
        from . import genero
        texto = _mayus(genero.resolver(str(texto)))
        self.ultimo = texto
        self.app.decir(texto, interrumpir)

    def son(self, nombre, **kw):
        return self.app.son(nombre, cat="interfaz", **kw)

    def bucle(self, clave, nombre, vol=0.4, pan=0.0, tono=1.0):
        c = self.canales.get(clave)
        if c is not None and not getattr(c, "fin", False):
            return c
        c = self.app.son(nombre, cat="interfaz", bucle=True, vol=vol, pan=pan, tono=tono)
        self.canales[clave] = c
        return c

    def parar(self, clave):
        c = self.canales.pop(clave, None)
        if c is not None:
            c.parar()

    def _callar(self):
        for c in list(self.canales.values()):
            if c is not None:
                c.parar()
        self.canales = {}

    # ------------------------------------------------------------- pantalla
    def al_entrar(self):
        if not self.empezado:
            self.empezado = True
            self.empezar()

    def empezar(self):
        pass

    def cerrado(self):
        if not self.hecho:                       # si algo la cierra por fuera, se deja donde estés
            self.terminar("fuera", cerrar=False)

    def cansar(self, n):
        antes = self.cansancio
        self.cansancio = max(0.0, min(100.0, self.cansancio + n))
        if antes < AJ("mina_agotado") <= self.cansancio:
            self.decir(AJ.frase("frases_mina_agotado"))
        return self.cansancio

    def agotado(self):
        return self.cansancio >= AJ("mina_agotado")

    def descansar(self):
        if self.cansancio <= 1:
            return self.decir(tr("No estás cansad[o|a]."), True)
        self.cansancio = max(0.0, self.cansancio - AJ("mina_descanso"))
        self.son("beber", vol=0.5)
        self.decir(AJ.frase("frases_mina_descanso") + " " + tr("Cansancio: {n} de 100.").format(n=int(self.cansancio)), True)

    def tecla(self, ev):
        k = ev.key
        if self.hecho:
            return
        if k == pygame.K_F1:
            return self.decir(self.ayuda_txt(), True)
        if k == pygame.K_TAB:
            return self.decir(self.estado_txt(), True)
        if k == pygame.K_n:
            return self.app.decir(self.ultimo or self.titulo, True)
        if k == pygame.K_ESCAPE:
            return self.menu()
        if k == pygame.K_r and self.con_descanso:
            return self.descansar()
        self.tecla_propia(k)

    def tecla_propia(self, k):
        pass

    def estado_txt(self):
        return self.titulo

    def ayuda_txt(self):
        return tr("Tabulador, cómo vas y qué toca. N repite lo último. R, descansar. Escape, el menú para seguir o dejarlo.")

    def menu(self):
        app = self.app

        def seguir():
            app.cerrar(m)

        def dejar():
            app.cerrar(m)
            self.terminar("dejar")
        m = Menu(app, tr("Menú: {t}").format(t=self.titulo), [
            Opcion(tr("Seguir trabajando"), seguir),
            Opcion(lambda: self.estado_txt(), ayuda=tr("Solo informa. Intro lo vuelve a leer.")),
            Opcion(self.dejar_txt(), dejar, ayuda=tr("Se acaba aquí. Lo que ya has hecho cuenta según el trabajo.")),
            Opcion(tr("Las teclas de este trabajo"), lambda: app.decir(self.ayuda_txt(), True), ayuda=tr("Lo que hace cada tecla aquí.")),
            Opcion(tr("Volver al trabajo"), seguir)])
        app.abrir(m)

    def dejar_txt(self):
        return tr("Dejarlo aquí")

    def terminar(self, motivo, cerrar=True):
        if self.hecho:
            return
        self.hecho = True
        self._callar()
        if cerrar and self in self.app.pila:
            self.app.cerrar(self)
        self.fin(motivo)

    def fin(self, motivo):
        pass

    def mas_tiempo(self):
        """El tiempo de más de Opciones para reaccionar (1.8.3, accesibilidad.py): 1 es lo normal."""
        from .accesibilidad import factor_tiempo
        return factor_tiempo(self.p)

    def actualizar(self, dt):
        if self.hecho:
            return
        self.t += dt
        self.paso(dt)

    def paso(self, dt):
        pass


# ============================================================================ la mina
class TurnoMina(Faena):
    """Un turno en la mina: jaula, galerías, tajo, pega, saneo, carga y peligros."""
    titulo = tr("Turno en la mina")

    def __init__(self, p, mina, turno, semilla=None):
        super().__init__(p, semilla)
        self.mina, self.turno = mina, turno
        self.estado_mina = p.mina_estado(mina)
        self.riesgo = p.mina_riesgo(mina)
        self.fase = "jaula"
        self.reloj = AJ("mina_jaula_s")
        self.planta = self.rng.randint(1, max(1, int(TM._num(mina, "plantas", 3))))
        n = self.rng.randint(AJ.entero("mina_cruces_min"), max(AJ.entero("mina_cruces_min"), AJ.entero("mina_cruces_max")))
        self.cruces = [self.rng.choice((-1, 0, 1)) for _ in range(n)]
        self.k = 0                                   # el cruce al que se va
        self.pasos = AJ.entero("mina_pasos_tramo")
        self.en_cruce = False
        self.errores = 0
        self.barrenos = 0
        self.golpes = 0
        self.refugio = False
        self.saneos = 0
        self.paladas = 0
        self.empujes = 0
        self.vagonetas = 0
        self.peligro = None
        self.t_crujido = self._siguiente("mina_crujido_cada")
        self.t_grisu = self._siguiente("mina_grisu_cada")
        self.herido = False
        self.grave = False
        self.capataz = str(mina.get("capataz") or tr("El capataz"))

    def _siguiente(self, clave):
        return self.rng.uniform(0.6, 1.4) * AJ(clave) / max(0.2, self.riesgo)

    def reaccion(self):
        s = AJ("mina_reaccion_s") + (AJ("mina_reaccion_coop") if self.estado_mina == "cooperativa" else 0.0)
        return s * (0.6 if self.agotado() else 1.0) * self.mas_tiempo()

    def empezar(self):
        p = self.p
        self.son("jaula_mina", vol=0.8)
        txt = AJ.frase("frases_mina_jaula", metros=150 * self.planta + self.rng.randint(0, 40), planta=self.planta)
        if self.estado_mina == "cooperativa":
            txt += " " + AJ.frase("frases_mina_coop")
        self.decir(txt + " " + tr("Intro para llegar ya. F1, las teclas."), True)
        p.j.stats["mina_turnos_empezados"] = p.j.stats.get("mina_turnos_empezados", 0) + 1

    def ayuda_txt(self):
        return (tr("En las galerías, flecha arriba avanza; en un cruce, flecha izquierda, derecha o arriba elige el camino: sigue el ruido de los martillos del tajo. "
                   "En el tajo, Espacio perfora los barrenos y, después de la pega, pica el techo para sanearlo; Intro carga una palada en la vagoneta y flecha arriba la empuja hasta el pozo. "
                   "Flecha abajo te aparta: de un entibado que cruje, al refugio cuando gritan «¡pega!» y a la galería ventilada si pita el grisú. Con grisú, nunca Espacio: las chispas lo hacen estallar. ")
                + super().ayuda_txt())

    def estado_txt(self):
        f = self.fase
        if f == "jaula":
            t = tr("Bajando en la jaula a la planta {n}.").format(n=self.planta)
        elif f == "galeria":
            t = tr("En las galerías: cruce {k} de {n}.").format(k=min(self.k + 1, len(self.cruces)), n=len(self.cruces)) + " " + (
                tr("Estás en el cruce: elige camino.") if self.en_cruce else tr("Te faltan {n} pasos para el siguiente cruce.").format(n=self.pasos))
        elif f == "barrenos":
            t = tr("Perforando: {n} de {total} barrenos. Espacio.").format(n=self.barrenos, total=AJ.entero("mina_barrenos"))
        elif f == "pega":
            t = tr("¡Pega! Flecha abajo, al refugio.") if not self.refugio else tr("En el refugio, esperando la pega.")
        elif f == "sanear":
            t = tr("Saneando el techo con el pico: Espacio.")
        elif f == "cargar":
            t = tr("Cargando la vagoneta {v}: {n} de {total} paladas. Intro.").format(v=self.vagonetas + 1, n=self.paladas, total=AJ.entero("mina_paladas"))
        elif f == "empujar":
            t = tr("Empujando la vagoneta hasta el pozo: flecha arriba.")
        else:
            t = tr("Subiendo en la jaula.")
        t += " " + tr("Vagonetas: {v} de {total}. Cansancio: {c} de 100. Salud: {s}.").format(v=self.vagonetas, total=AJ.entero("mina_vagonetas"), c=int(self.cansancio), s=int(self.p.j.salud))
        if self.peligro:
            t = (tr("¡Peligro: grisú!") if self.peligro["tipo"] == "grisu" else tr("¡Peligro: cruje el entibado!")) + " " + t
        return t

    def dejar_txt(self):
        return tr("Dejar el turno y subir: cobras solo las vagonetas, sin pluses")

    # ------------------------------------------------------------- teclas
    def tecla_propia(self, k):
        f = self.fase
        if k in INTRO and f == "jaula":
            self.reloj = 0.0
            return
        if self.peligro is not None:
            if k == ABA:
                return self._apartarse()
            if k == pygame.K_SPACE and self.peligro["tipo"] == "grisu" and not self.peligro.get("retirado"):
                return self._explosion_grisu()
            if self.peligro.get("retirado"):
                return self.decir(tr("Espera en la galería ventilada a que se vaya el grisú."), True)
            return self.decir(AJ.frase("frases_mina_grisu") if self.peligro["tipo"] == "grisu" else AJ.frase("frases_mina_crujido", lado=TM.lado_txt(self.peligro["pan"])), True)
        if f == "galeria":
            return self._galeria(k)
        if f == "barrenos" and k == pygame.K_SPACE:
            return self._perforar()
        if f == "pega" and k == ABA:
            if not self.refugio:
                self.refugio = True
                self.son("pasos_nave", vol=0.4, tono=0.8)
                return self.decir(tr("Corres al refugio y te agachas tras el muro."), True)
            return None
        if f == "sanear" and k == pygame.K_SPACE:
            return self._sanear()
        if f == "cargar" and k in INTRO:
            return self._palada()
        if f == "empujar" and k == ARR:
            return self._empujar()
        if k in (IZQ, DER, ARR, ABA, pygame.K_SPACE) + INTRO:
            self.son("menu_borde", vol=0.4)
            return self.decir(self.estado_txt(), True)

    def _galeria(self, k):
        if self.en_cruce:
            elegido = {IZQ: -1, DER: 1, ARR: 0}.get(k)
            if elegido is None:
                return self.decir(AJ.frase("frases_mina_cruce"), True)
            bueno = self.cruces[self.k]
            if elegido != bueno:
                self.errores += 1
                self.cansar(4)
                self.son("pasos_nave", vol=0.4, tono=0.7)
                return self.decir(AJ.frase("frases_mina_ciega", rng=self.rng), True)
            self.en_cruce = False
            self.parar("guia")
            self.k += 1
            self.pasos = AJ.entero("mina_pasos_tramo")
            self.son("pasos_nave", vol=0.5, tono=0.75)
            return self.decir(AJ.frase("frases_mina_bien"), True)
        if k != ARR:
            return self.decir(tr("Flecha arriba para avanzar por la galería."), True)
        self.pasos -= 1
        self.cansar(AJ("mina_cansancio_paso"))
        self.son(f"paso_via{self.pasos % 2}", vol=0.6)
        if self.pasos > 0:
            return None
        if self.k >= len(self.cruces):
            return self._al_tajo()
        self.en_cruce = True
        bueno = self.cruces[self.k]
        g = self.bucle("guia", "perforadora", vol=0.25 + 0.1 * self.k, pan=PAN[bueno])
        if g is not None:
            g.pan = PAN[bueno]
        self.son("cruce", vol=0.5)
        self.decir(AJ.frase("frases_mina_cruce"), True)

    def _al_tajo(self):
        self.parar("guia")
        self.fase = "barrenos"
        self.son("vagoneta", vol=0.5)
        self.decir(AJ.frase("frases_mina_tajo", capataz=self.capataz, barrenos=AJ.entero("mina_barrenos")), True)

    def _perforar(self):
        self.golpes += 1
        self.cansar(AJ("mina_cansancio_golpe"))
        self.son("perforadora", vol=0.7)
        if self.golpes < AJ.entero("mina_golpes_barreno"):
            return None
        self.golpes = 0
        self.barrenos += 1
        if self.barrenos < AJ.entero("mina_barrenos"):
            return self.decir(AJ.frase("frases_mina_barreno", n=self.barrenos, total=AJ.entero("mina_barrenos")))
        self.fase = "pega"
        self.refugio = False
        self.reloj = AJ("mina_refugio_s")
        self.son("silbato", vol=0.6)
        self.decir(AJ.frase("frases_mina_pega", segundos=AJ.entero("mina_refugio_s")), True)

    def _sanear(self):
        self.saneos += 1
        self.cansar(AJ("mina_cansancio_golpe"))
        self.son("pico_roca", vol=0.8, tono=0.9 + 0.05 * self.saneos)
        if self.saneos < AJ.entero("mina_golpes_sanear"):
            return None
        self.fase = "cargar"
        self.paladas = 0
        self.decir(AJ.frase("frases_mina_saneado") + " " + AJ.frase("frases_mina_cargar"), True)

    def _palada(self):
        self.paladas += 1
        self.cansar(AJ("mina_cansancio_golpe"))
        self.son("palada_mineral", vol=0.8)
        if self.paladas < AJ.entero("mina_paladas"):
            return None
        self.fase = "empujar"
        self.empujes = 0
        self.decir(AJ.frase("frases_mina_llena"), True)

    def _empujar(self):
        self.empujes += 1
        self.cansar(AJ("mina_cansancio_golpe"))
        self.son("vagoneta", vol=0.7, pan=-0.4 + 0.8 * self.empujes / max(1, AJ.entero("mina_empujes")))
        if self.empujes < AJ.entero("mina_empujes"):
            return None
        self.vagonetas += 1
        self.p.j.stats["mina_vagonetas"] = self.p.j.stats.get("mina_vagonetas", 0) + 1
        if self.vagonetas >= AJ.entero("mina_vagonetas"):
            return self._cumplido()
        self.fase = "cargar"
        self.paladas = 0
        self.decir(AJ.frase("frases_mina_vagoneta", n=self.vagonetas, total=AJ.entero("mina_vagonetas")) + " " + AJ.frase("frases_mina_cargar"), True)

    def _cumplido(self):
        self.fase = "sube"
        self.reloj = AJ("mina_jaula_s") / 2.0
        self.peligro = None
        self.parar("grisu")
        self.son("jornada", vol=0.6)
        self.decir(AJ.frase("frases_mina_cumplido"), True)

    # ------------------------------------------------------------- los peligros
    def _apartarse(self):
        pe = self.peligro
        if pe["tipo"] == "crujido":
            self.peligro = None
            self.son("derrumbe", vol=0.5, pan=pe["pan"])
            self.p.j.stats["mina_esquivados"] = self.p.j.stats.get("mina_esquivados", 0) + 1
            return self.decir(AJ.frase("frases_mina_crujido_bien"), True)
        if not pe.get("retirado"):
            pe["retirado"] = True
            pe["t"] = AJ("mina_grisu_s") / 2.0
            self.son("pasos_nave", vol=0.4, tono=0.8)
            return self.decir(tr("Te retiras a la galería ventilada. El detector sigue pitando."), True)
        return None

    def _explosion_grisu(self):
        self.peligro = None
        self.parar("grisu")
        self.son("explosion", vol=0.9)
        self.decir(AJ.frase("frases_mina_grisu_explota"), True)
        self._accidente(AJ("mina_dano_grisu"), grave=True)

    def _accidente(self, dano, grave=False):
        j = self.p.j
        j.salud = max(5.0, j.salud - dano)
        self.herido = True
        self.son("dolor", vol=0.8)
        j.stats["mina_accidentes"] = j.stats.get("mina_accidentes", 0) + 1
        if grave or j.salud <= AJ("mina_grave_salud"):
            self.grave = True
            return self.terminar("accidente")
        self.decir(AJ.frase("frases_mina_herido") + " " + tr("Salud: {s}.").format(s=int(j.salud)))

    def _peligros(self, dt):
        if self.fase not in ("galeria", "barrenos", "sanear", "cargar", "empujar"):
            return
        pe = self.peligro
        if pe is not None:
            pe["t"] -= dt
            if pe["t"] > 0:
                return
            self.peligro = None
            if pe["tipo"] == "crujido":
                self.son("derrumbe", vol=0.9, pan=pe["pan"])
                self.decir(AJ.frase("frases_mina_derrumbe"), True)
                return self._accidente(AJ("mina_dano_derrumbe"))
            self.parar("grisu")
            if pe.get("retirado"):
                return self.decir(AJ.frase("frases_mina_grisu_bien"), True)
            self.cansar(20)
            self.decir(AJ.frase("frases_mina_mareo"), True)
            return self._accidente(AJ("mina_dano_mareo"))
        f = 1.3 if self.agotado() else 1.0
        self.t_crujido -= dt * f
        self.t_grisu -= dt * f
        if self.t_crujido <= 0:
            self.t_crujido = self._siguiente("mina_crujido_cada")
            pan = self.rng.choice((-0.7, 0.7))
            self.peligro = {"tipo": "crujido", "t": self.reaccion(), "pan": pan}
            self.son("crujido_entibado", vol=0.9, pan=pan)
            return self.decir(AJ.frase("frases_mina_crujido", lado=TM.lado_txt(pan)), True)
        if self.t_grisu <= 0 and self.fase != "galeria":
            self.t_grisu = self._siguiente("mina_grisu_cada")
            self.peligro = {"tipo": "grisu", "t": AJ("mina_grisu_s") * (1.0 if self.estado_mina != "cooperativa" else 1.2) * self.mas_tiempo(), "pan": 0.0}
            self.bucle("grisu", "alarma_grisu", vol=0.6)
            return self.decir(AJ.frase("frases_mina_grisu"), True)

    def paso(self, dt):
        if self.fase == "jaula":
            self.reloj -= dt
            if self.reloj <= 0:
                self.fase = "galeria"
                self.bucle("galeria", "galeria_mina", vol=0.35)
                self.decir(AJ.frase("frases_mina_abajo", planta=self.planta), True)
            return
        if self.fase == "pega":
            self.reloj -= dt
            if self.reloj <= 0:
                self.son("explosion", vol=0.5 if self.refugio else 1.0)
                self.son("derrumbe", vol=0.6)
                self.fase = "sanear"
                self.saneos = 0
                if self.refugio:
                    self.decir(AJ.frase("frases_mina_pega_bien") + " " + AJ.frase("frases_mina_sanear"), True)
                else:
                    self.decir(AJ.frase("frases_mina_pega_mal"), True)
                    self._accidente(AJ("mina_dano_voladura"), grave=True)
            return
        if self.fase == "sube":
            self.reloj -= dt
            if self.reloj <= 0:
                self.terminar("fin")
            return
        self._peligros(dt)

    # ------------------------------------------------------------- el final
    def fin(self, motivo):
        p, j = self.p, self.p.j
        p.tm_apuntar_hoy("mina")
        p.pasar_horas(AJ("mina_horas") if motivo in ("fin", "accidente") else max(1.0, AJ("mina_horas") * min(1.0, self.vagonetas / max(1, AJ.entero("mina_vagonetas")))))
        p.cambiar_animo(-3)
        if motivo == "accidente":
            euros = int(p.mina_paga(self.mina, self.turno, self.vagonetas, self.errores, completo=False)[0] * AJ("mina_baja_pct") / 100.0)
            hosp = p.lug(self.mina.get("hospital")) if self.mina.get("hospital") else None
            if hosp is not None and hosp.mapa == p.mundo.id:
                p.teletransportar(hosp.x, hosp.y)
            p.son("hospital_despertar", cat="interfaz")
            if euros:
                p.dar_dinero(euros)
            p.decir(AJ.frase("frases_mina_grave", euros=euros) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)
            return
        if motivo == "fin":
            j.stats["mina_turnos"] = j.stats.get("mina_turnos", 0) + 1
            euros, detalle = p.mina_paga(self.mina, self.turno, self.vagonetas, self.errores)
            p.tm_cobrar(euros, "minero", "minero")
            p.decir(AJ.frase("frases_mina_paga", euros=euros, detalle=detalle) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)
            __import__("juego.joyeria", fromlist=["x"]).hallazgo_mina(p, self.mina, self.vagonetas)      # oro, plata o una piedra entre el mineral (1.8.4)
            return
        euros, detalle = p.mina_paga(self.mina, self.turno, self.vagonetas, self.errores, completo=False)
        euros = int(euros * self.vagonetas / max(1, AJ.entero("mina_vagonetas")))
        if euros:
            p.dar_dinero(euros)
        p.decir(tr("Dejas el turno a medias y subes en la jaula. Cobras {e} por {v} vagonetas, sin pluses. Son las {hora}.").format(e=TM.euros_txt(euros), v=self.vagonetas, hora=p.hora_txt()), True)


# ============================================================================ el campo: el tractor
class FaenaTractor(Faena):
    """Arar o cosechar: el tractor va solo y tú sigues el surco con el volante, de oído."""

    def __init__(self, p, campo, faena, surcos=None, al_acabar=None, semilla=None):
        super().__init__(p, semilla)
        self.campo, self.faena = campo, faena
        self.titulo = str(faena.get("nombre", tr("Faena con el tractor")))
        self.surcos = int(surcos or TM._num(faena, "surcos", AJ("campo_surcos")))
        self.largo = TM._num(faena, "largo", AJ("campo_largo"))
        self.vel = AJ("campo_vel")
        self.n = 0
        self.s = 0.0
        self.x = 0.0
        self.dir = self.rng.choice((-1, 1))
        self.t_dir = self.rng.uniform(2, 4)
        self.bien = 0.0
        self.mal = 0.0
        self.salidas = 0
        self.ribazos = 0
        self.avisado = False
        self.t_linde = 0.0
        self.calidades = []
        self.al_acabar = al_acabar
        self.lluvia = p.lluvia

    def empezar(self):
        self.bucle("motor", "motor_tractor", vol=0.35)
        self.bucle("surco", "surco_tierra", vol=0.5)
        self.decir(AJ.frase("frases_tractor", surcos=self.surcos, largo=int(self.largo)) + " " + tr("F1, las teclas."), True)

    def ayuda_txt(self):
        return tr("El tractor avanza solo. Flecha izquierda y derecha mueven el volante: el ruido de la tierra abierta suena hacia donde está el surco, llévalo delante. "
                  "Si oyes piedras y rastrojo, te estás saliendo por ese lado. Al oír «cabecera», Intro para dar la vuelta; pasarse te mete en el ribazo. ") + super().ayuda_txt()

    def estado_txt(self):
        return tr("Surco {n} de {total}: quedan {m} metros hasta la cabecera. Te desvías {d} hacia la {lado}.").format(
            n=self.n + 1, total=self.surcos, m=max(0, int(self.largo - self.s)), d=tr("{n} centímetros").format(n=int(abs(self.x) * 100)), lado=TM.lado_txt(self.x or 1)) if self.x and abs(self.x) > 0.05 else \
            tr("Surco {n} de {total}: quedan {m} metros hasta la cabecera. Vas por el centro del surco.").format(n=self.n + 1, total=self.surcos, m=max(0, int(self.largo - self.s)))

    def dejar_txt(self):
        return tr("Dejar la faena: cobras los surcos hechos")

    def tecla_propia(self, k):
        if k == IZQ:
            self.x -= AJ("campo_volante")
            self.son("menu_ajuste", vol=0.25, tono=0.9)
        elif k == DER:
            self.x += AJ("campo_volante")
            self.son("menu_ajuste", vol=0.25, tono=1.1)
        elif k in INTRO:
            falta = self.largo - self.s
            if falta > AJ("campo_cabecera"):
                return self.decir(tr("Todavía no: la cabecera está a {m} metros.").format(m=int(falta)), True)
            self._vuelta(bien=True)
        elif k == pygame.K_w:
            self.decir(self.estado_txt(), True)

    def _vuelta(self, bien=True):
        cal = self.bien / max(0.01, self.bien + self.mal)
        cal = max(0.0, cal - 0.15 * self.salidas - (0.0 if bien else 0.25))
        self.calidades.append(cal)
        self.n += 1
        self.son("cruce", vol=0.4)
        if self.n >= self.surcos:
            return self.terminar("fin")
        self.decir(AJ.frase("frases_surco_bien" if cal >= 0.7 else "frases_surco_regular", n=self.n, total=self.surcos), True)
        self.s, self.x, self.bien, self.mal, self.salidas, self.avisado = 0.0, 0.0, 0.0, 0.0, 0, False

    def calidad(self):
        return sum(self.calidades) / len(self.calidades) if self.calidades else 0.0

    def paso(self, dt):
        self.s += self.vel * dt
        self.t_dir -= dt
        if self.t_dir <= 0:
            self.t_dir = self.rng.uniform(1.5, 4.0)
            self.dir = self.rng.choice((-1, 1))
        self.x += self.dir * (AJ("campo_deriva_lluvia") if self.lluvia else AJ("campo_deriva")) * dt
        ax = abs(self.x)
        if ax <= AJ("campo_margen"):
            self.bien += dt
        else:
            self.mal += dt
            self.t_linde -= dt
            if self.t_linde <= 0:
                self.t_linde = 0.7
                self.son("linde_aviso", vol=0.6, pan=0.8 if self.x > 0 else -0.8)
        if ax > AJ("campo_fuera"):
            self.salidas += 1
            self.x = 0.0
            self.decir(AJ.frase("frases_fuera_surco"), True)
        c = self.canales.get("surco")
        if c is not None:
            c.pan = max(-1.0, min(1.0, -self.x / AJ("campo_fuera")))
        falta = self.largo - self.s
        if not self.avisado and falta <= AJ("campo_cabecera"):
            self.avisado = True
            self.son("llegada", vol=0.5)
            self.decir(AJ.frase("frases_cabecera"), True)
        if falta < -3:
            self.ribazos += 1
            self.son("linde_aviso", vol=0.9)
            self.decir(AJ.frase("frases_ribazo"), True)
            self._vuelta(bien=False)

    def fin(self, motivo):
        if self.al_acabar is not None:
            return self.al_acabar(self, motivo)
        p = self.p
        p.tm_apuntar_hoy("campo")
        p.pasar_horas(AJ("campo_horas") * max(0.3, self.n / max(1, self.surcos)))
        euros, detalle = p.campo_paga(self.campo, self.faena, self.n, self.calidad())
        p.j.stats["surcos"] = p.j.stats.get("surcos", 0) + self.n
        if motivo == "fin":
            p.j.stats["jornales_campo"] = p.j.stats.get("jornales_campo", 0) + 1
            p.tm_cobrar(euros, "jornalero", "jornalero")
        elif euros:
            p.dar_dinero(euros)
        p.decir(AJ.frase("frases_campo_paga", jefe=self.campo.get("jefe", ""), euros=euros, detalle=detalle) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)


# ============================================================================ el campo: varear y vendimiar
class FaenaRecoleccion(Faena):
    """Bajo cada árbol o cepa, las ramas con fruto suenan en su sitio: ponte debajo y vareas o cortas."""

    def __init__(self, p, campo, faena, semilla=None):
        super().__init__(p, semilla)
        self.campo, self.faena = campo, faena
        self.titulo = str(faena.get("nombre", tr("Recolección")))
        self.cubo = bool(faena.get("cubo"))
        self.arboles = int(TM._num(faena, "arboles", AJ("campo_arboles")))
        self.kg_rama = TM._num(faena, "kg_rama", AJ("campo_kg_rama"))     # lo que da cada golpe de vara o cada corte de tijera
        self.a = 0
        self.ramas = self._ramas()
        self.pos = 0
        self.kg = 0.0
        self.en_cubo = 0.0
        self.manta = False
        self.fallos = 0
        self.t_ping = 0.0

    def _ramas(self):
        n = self.rng.randint(AJ.entero("campo_ramas_min"), max(AJ.entero("campo_ramas_min"), AJ.entero("campo_ramas_max")))
        return [self.rng.choice((-1, 0, 1)) for _ in range(n)]

    def _planta(self, plural=False):
        if plural:
            return str(self.faena.get("plantas") or tr("árboles en la finca"))
        return str(self.faena.get("planta") or tr("el árbol"))

    def empezar(self):
        accion = str(self.faena.get("accion") or tr("varear la rama"))
        self.decir(AJ.frase("frases_recoleccion", faena=self.titulo, arboles=self.arboles, plantas=self._planta(True), accion=accion) + " " + tr("F1, las teclas."), True)

    def ayuda_txt(self):
        return tr("Flecha izquierda y derecha te mueven bajo el árbol o a lo largo de la cepa: la rama con fruto suena a tu izquierda, a tu derecha o delante. "
                  "Cuando suene delante, Espacio. Intro recoge la manta o vacía el cubo en el remolque cuando toca. ") + super().ayuda_txt()

    def estado_txt(self):
        if self.manta:
            return AJ.frase("frases_recoger_manta")
        if self.cubo and self.en_cubo >= AJ("campo_cubo_kg"):
            return AJ.frase("frases_cubo_lleno")
        r = self.ramas[0] if self.ramas else 0
        donde = tr("delante") if r == self.pos else tr("a tu {lado}").format(lado=TM.lado_txt(r - self.pos))
        return tr("Vas por {planta}, {a} de {n}: quedan {r} ramas con fruto; la siguiente suena {donde}. Llevas {kg} kilos.").format(
            planta=self._planta(), a=self.a + 1, n=self.arboles, r=len(self.ramas), donde=donde, kg=int(self.kg))

    def dejar_txt(self):
        return tr("Dejar la faena: cobras los kilos que llevas")

    def tecla_propia(self, k):
        if self.manta:
            if k in INTRO:
                self.manta = False
                self.son("aceitunas_manta", vol=0.7)
                self.son("saco_cargar", vol=0.5)
                return self._siguiente_arbol()
            return self.decir(AJ.frase("frases_recoger_manta"), True)
        if self.cubo and self.en_cubo >= AJ("campo_cubo_kg"):
            if k in INTRO:
                self.en_cubo = 0.0
                self.son("aceitunas_manta", vol=0.6, tono=0.8)
                return self.decir(tr("Cubo vaciado en el remolque."), True)
            return self.decir(AJ.frase("frases_cubo_lleno"), True)
        if k in (IZQ, DER):
            nuevo = max(-1, min(1, self.pos + (-1 if k == IZQ else 1)))
            if nuevo == self.pos:
                self.son("menu_borde", vol=0.4)
                return None
            self.pos = nuevo
            self.son(f"paso_hierba{nuevo % 2}", vol=0.5)
            self.t_ping = 0.0
            return None
        if k == pygame.K_SPACE:
            return self._golpe()
        if k in INTRO and self.cubo and self.en_cubo > 0:
            self.en_cubo = 0.0
            self.son("aceitunas_manta", vol=0.6, tono=0.8)
            return self.decir(tr("Cubo vaciado en el remolque."), True)

    def _golpe(self):
        if not self.ramas:
            return None
        self.cansar(AJ("mina_cansancio_golpe"))
        sonido = str(self.faena.get("sonido") or "varear")
        if self.ramas[0] != self.pos:
            self.fallos += 1
            self.son("golpe_aire", vol=0.5)
            return self.decir(tr("Ahí no hay fruto: la rama suena a tu {lado}.").format(lado=TM.lado_txt(self.ramas[0] - self.pos)), True)
        self.ramas.pop(0)
        kg = self.kg_rama * self.rng.uniform(0.7, 1.3)
        self.kg += kg
        self.en_cubo += kg
        self.son(sonido, vol=0.8, pan=PAN[self.pos] * 0.5)
        if not self.cubo:
            self.son("aceitunas_manta", vol=0.5)
        if not self.ramas:
            self.p.j.stats["arboles_cosechados"] = self.p.j.stats.get("arboles_cosechados", 0) + 1
            if self.cubo:
                self.decir(AJ.frase("frases_arbol_fin", planta=self._planta(), kg=int(self.kg)), True)
                return self._siguiente_arbol()
            self.manta = True
            return self.decir(AJ.frase("frases_arbol_fin", planta=self._planta(), kg=int(self.kg)) + " " + AJ.frase("frases_recoger_manta"), True)
        if self.cubo and self.en_cubo >= AJ("campo_cubo_kg"):
            return self.decir(AJ.frase("frases_cubo_lleno"), True)

    def _siguiente_arbol(self):
        self.a += 1
        if self.a >= self.arboles:
            return self.terminar("fin")
        self.ramas = self._ramas()
        self.pos = 0
        self.son("paso_hierba0", vol=0.5)
        self.t_ping = 0.5

    def paso(self, dt):
        if self.manta or not self.ramas or (self.cubo and self.en_cubo >= AJ("campo_cubo_kg")):
            return
        self.t_ping -= dt
        if self.t_ping <= 0:
            self.t_ping = 1.3
            self.son("hojas_rama", vol=0.55, pan=PAN[max(-1, min(1, self.ramas[0] - self.pos))])

    def fin(self, motivo):
        p = self.p
        p.tm_apuntar_hoy("campo")
        p.pasar_horas(AJ("campo_horas") * max(0.3, self.a / max(1, self.arboles)))
        euros, detalle = p.campo_paga(self.campo, self.faena, self.kg)
        p.j.stats["kilos_recogidos"] = p.j.stats.get("kilos_recogidos", 0) + int(self.kg)
        if motivo == "fin":
            p.j.stats["jornales_campo"] = p.j.stats.get("jornales_campo", 0) + 1
            p.tm_cobrar(euros, "jornalero", "jornalero")
        elif euros:
            p.dar_dinero(euros)
        p.decir(AJ.frase("frases_campo_paga", jefe=self.campo.get("jefe", ""), euros=euros, detalle=detalle) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)


# ============================================================================ el campo: los sacos
class FaenaSacos(Faena):
    """Cargar sacos en el remolque: al hombro, hasta el remolque y dejarlo."""

    def __init__(self, p, campo, faena, semilla=None):
        super().__init__(p, semilla)
        self.campo, self.faena = campo, faena
        self.titulo = str(faena.get("nombre", tr("Cargar sacos")))
        self.total = int(TM._num(faena, "sacos", AJ("campo_sacos")))
        self.hechos = 0
        self.estado = "suelo"
        self.pasos = 0

    def empezar(self):
        self.decir(AJ.frase("frases_sacos", sacos=self.total) + " " + tr("F1, las teclas."), True)

    def ayuda_txt(self):
        return tr("Espacio te echa un saco al hombro; flecha arriba lo lleva hasta el remolque, paso a paso; allí, Intro lo deja. Con mucho cansancio, la espalda se resiente: descansa con la R. ") + super().ayuda_txt()

    def estado_txt(self):
        e = {"suelo": tr("Junto a la pila de sacos: Espacio para cargar uno."), "hombro": tr("Con el saco al hombro: flecha arriba hacia el remolque, faltan {n} pasos.").format(n=self.pasos),
             "remolque": tr("En el remolque: Intro para dejar el saco.")}[self.estado]
        return e + " " + tr("Sacos: {h} de {t}. Cansancio: {c} de 100.").format(h=self.hechos, t=self.total, c=int(self.cansancio))

    def dejar_txt(self):
        return tr("Dejar la faena: cobras los sacos cargados")

    def tecla_propia(self, k):
        if self.estado == "suelo" and k == pygame.K_SPACE:
            self.estado = "hombro"
            self.pasos = AJ.entero("campo_pasos_remolque")
            self.son("saco_cargar", vol=0.7)
            if self.cansar(AJ("campo_cansancio_saco")) >= AJ("campo_espalda"):
                self.p.j.salud = max(5.0, self.p.j.salud - AJ("campo_dano_espalda"))
                self.son("dolor", vol=0.6)
                self.decir(AJ.frase("frases_espalda"), True)
            return None
        if self.estado == "hombro" and k == ARR:
            self.pasos -= 1
            self.son(f"paso_calzada{self.pasos % 2}", vol=0.6)
            if self.pasos <= 0:
                self.estado = "remolque"
                self.decir(tr("En el remolque."))
            return None
        if self.estado == "remolque" and k in INTRO:
            self.hechos += 1
            self.estado = "suelo"
            self.son("carga_cajas", vol=0.7)
            if self.hechos >= self.total:
                return self.terminar("fin")
            return self.decir(tr("Saco {h} de {t}.").format(h=self.hechos, t=self.total))
        self.son("menu_borde", vol=0.4)
        self.decir(self.estado_txt(), True)

    def fin(self, motivo):
        p = self.p
        p.tm_apuntar_hoy("campo")
        p.pasar_horas(AJ("campo_horas") * max(0.3, self.hechos / max(1, self.total)))
        euros, detalle = p.campo_paga(self.campo, self.faena, self.hechos)
        p.j.stats["sacos"] = p.j.stats.get("sacos", 0) + self.hechos
        if motivo == "fin":
            p.j.stats["jornales_campo"] = p.j.stats.get("jornales_campo", 0) + 1
            p.tm_cobrar(euros, "jornalero", "jornalero")
        elif euros:
            p.dar_dinero(euros)
        p.decir(AJ.frase("frases_campo_paga", jefe=self.campo.get("jefe", ""), euros=euros, detalle=detalle) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)


# ============================================================================ el ferry: marinero
ORDENES = (("proa", ARR, tr("¡Larga a proa!"), tr("flecha arriba")), ("popa", ABA, tr("¡Larga a popa!"), tr("flecha abajo")),
           ("babor", IZQ, tr("¡Cabo de babor!"), tr("flecha izquierda")), ("estribor", DER, tr("¡Cabo de estribor!"), tr("flecha derecha")),
           ("rampa", pygame.K_RETURN, tr("¡Sube la rampa!"), tr("Intro")), ("cadena", pygame.K_SPACE, tr("¡Trinca los coches!"), tr("Espacio")))
SUCESOS_MAR = ("mareado", "hombre_agua", "baldear")


class TurnoMarinero(Faena):
    """Una travesía de marinero: zarpar a las voces del contramaestre, atender al pasaje y amarrar con la estacha."""
    titulo = tr("Marinero en el ferry")

    def __init__(self, p, linea, sentido, semilla=None):
        super().__init__(p, semilla)
        self.linea, self.sentido = linea, sentido
        self.dest = p.ferry_destino(linea, sentido)
        from . import gente as G
        g = self.rng.choice("hm")
        self.contramaestre = f"{self.rng.choice(G.nombres(g) or ['Paco'])}"
        self.fase = "zarpar"
        self.ordenes = [self.rng.choice(ORDENES) for _ in range(AJ.entero("marinero_ordenes"))]
        self.orden = None
        self.reloj = 2.0
        self.bien = 0
        self.mal = 0
        self.sucesos = [self.rng.choice(SUCESOS_MAR) for _ in range(AJ.entero("marinero_sucesos"))]
        self.suceso = None
        self.baldeos = 0
        self.fase_bolardo = 0.0
        self.estachas = 0

    def empezar(self):
        from . import accesibilidad
        if accesibilidad.resuelve_solo(self.p, "marinero"):     # los reflejos, resueltos solos con un resultado medio (1.8.3)
            total = len(self.ordenes) + len(self.sucesos) + 1
            self.mal = int(round(total * (1.0 - accesibilidad.medio())))
            self.bien = total - self.mal
            self.ordenes, self.sucesos = [], []
            self.decir(accesibilidad.frase_resuelto(), True)
            return self.terminar("fin")
        self.bucle("mar", "olas_casco", vol=0.3)
        self.bucle("motor", "ferry_motor", vol=0.2)
        self.decir(AJ.frase("frases_marinero", contramaestre=self.contramaestre) + " " + tr("Cada voz dice su tecla. F1, las teclas."), True)

    def ayuda_txt(self):
        return tr("Las voces del contramaestre se cumplen con su tecla, antes de que pasen unos segundos: «larga a proa», flecha arriba; «larga a popa», flecha abajo; «cabo de babor», flecha izquierda; "
                  "«cabo de estribor», flecha derecha; «sube la rampa», Intro; «trinca los coches», Espacio. En la travesía: un pasajero mareado se atiende con Intro; con «hombre al agua», "
                  "la flecha del lado por el que ha caído lanza el aro; baldear la cubierta es Espacio. Al llegar, el bolardo del muelle suena y se mueve: Espacio lanza la estacha cuando suena delante. ") + super().ayuda_txt()

    def estado_txt(self):
        if self.orden is not None:
            return tr("Orden: {o} Con {t}.").format(o=self.orden[2], t=self.orden[3])
        if self.suceso is not None:
            return self._suceso_txt()
        return {"zarpar": tr("Zarpando."), "travesia": tr("En plena travesía hacia {d}.").format(d=self.dest.nombre if self.dest else ""),
                "amarrar": tr("Amarrando: Espacio cuando el bolardo suene delante.")}.get(self.fase, "") + " " + tr("Bien: {b}. Fallos: {m}.").format(b=self.bien, m=self.mal)

    def dejar_txt(self):
        return tr("Dejar el turno: no cobras esta travesía")

    def _suceso_txt(self):
        s = self.suceso
        if s["tipo"] == "mareado":
            return tr("Un pasajero mareado en el salón: Intro para atenderle.")
        if s["tipo"] == "hombre_agua":
            return tr("¡Hombre al agua por {lado}! La flecha de ese lado lanza el aro.").format(lado=tr("babor") if s["lado"] < 0 else tr("estribor"))
        return tr("Baldea la cubierta: Espacio, {n} veces más.").format(n=max(0, 4 - self.baldeos))

    def tecla_propia(self, k):
        if self.orden is not None:
            o = self.orden
            self.orden = None
            if k == o[1] or (o[1] == pygame.K_RETURN and k in INTRO):
                self.bien += 1
                self.son("cabo_amarre" if o[0] not in ("rampa", "cadena") else ("rampa_ferry" if o[0] == "rampa" else "carga_cajas"), vol=0.7,
                         pan={"babor": -0.8, "estribor": 0.8}.get(o[0], 0.0))
                self.decir(AJ.frase("frases_marinero_orden_bien", rng=self.rng))
            else:
                self.mal += 1
                self.son("error", vol=0.5)
                self.decir(AJ.frase("frases_marinero_orden_mal", contramaestre=self.contramaestre, rng=self.rng), True)
            self.reloj = 1.5
            return None
        if self.suceso is not None:
            return self._atender(k)
        if self.fase == "amarrar" and k == pygame.K_SPACE:
            return self._estacha()
        self.son("menu_borde", vol=0.4)
        self.decir(self.estado_txt(), True)

    def _atender(self, k):
        s = self.suceso
        if s["tipo"] == "mareado" and k in INTRO:
            self.suceso = None
            self.bien += 1
            self.son("beber", vol=0.5)
            return self.decir(tr("Le llevas una bolsa y un vaso de agua, y le acompañas a cubierta a que le dé el aire. Te lo agradece."), True)
        if s["tipo"] == "hombre_agua" and k in (IZQ, DER):
            self.suceso = None
            if (k == IZQ) == (s["lado"] < 0):
                self.bien += 2
                self.son("salpicadura", vol=0.8, pan=0.8 * s["lado"])
                self.p.cambiar_ciudadania(1.0)
                return self.decir(tr("¡El aro cae junto a él! Lo subís a bordo empapado pero sano. El pasaje aplaude."), True)
            self.mal += 1
            self.son("salpicadura", vol=0.5, pan=-0.8 * s["lado"])
            return self.decir(tr("Lanzas el aro por el otro lado. Un compañero lanza otro a tiempo y lo sacan, pero el contramaestre lo apunta."), True)
        if s["tipo"] == "baldear" and k == pygame.K_SPACE:
            self.baldeos += 1
            self.son("salpicadura", vol=0.5)
            if self.baldeos >= 4:
                self.suceso = None
                self.bien += 1
                return self.decir(tr("Cubierta limpia."), True)
            return None
        return self.decir(self._suceso_txt(), True)

    def _estacha(self):
        cerca = abs(math.sin(self.fase_bolardo)) < 0.3
        self.estachas += 1
        self.son("cabo_amarre", vol=0.8, pan=math.sin(self.fase_bolardo))
        if cerca:
            self.bien += 2
            self.son("lugar_embarcadero", vol=0.5)
            self.decir(AJ.frase("frases_marinero_estacha_bien"), True)
            return self.terminar("fin")
        self.mal += 1
        self.son("salpicadura", vol=0.5)
        if self.estachas >= AJ.entero("marinero_estachas"):
            self.decir(tr("Al final la lanza un compañero. El ferry queda amarrado."), True)
            return self.terminar("fin")
        self.decir(AJ.frase("frases_marinero_estacha_mal"), True)

    def paso(self, dt):
        if self.orden is not None:
            self.orden_t -= dt
            if self.orden_t <= 0:
                self.orden = None
                self.mal += 1
                self.decir(AJ.frase("frases_marinero_orden_mal", contramaestre=self.contramaestre, rng=self.rng), True)
                self.reloj = 1.5
            return
        if self.suceso is not None:
            self.suceso["t"] -= dt
            if self.suceso["t"] <= 0:
                self.suceso = None
                self.mal += 1
                self.decir(tr("Se ha encargado otro compañero. El contramaestre lo apunta."), True)
                self.reloj = 2.0
            return
        if self.fase == "amarrar":
            self.fase_bolardo += dt * 1.6 / self.mas_tiempo()      # con el tiempo de más, el bolardo pasa más despacio (1.8.3)
            c = self.canales.get("bolardo")
            if c is not None:
                c.pan = math.sin(self.fase_bolardo)
            return
        self.reloj -= dt
        if self.reloj > 0:
            return
        if self.fase == "zarpar":
            if self.ordenes:
                o = self.ordenes.pop(0)
                self.orden, self.orden_t = o, AJ("marinero_orden_s") * self.mas_tiempo()
                self.son("silbato", vol=0.4)
                return self.decir(tr("{c}: «{o}»").format(c=self.contramaestre, o=o[2]) + " " + tr("Con {t}.").format(t=o[3]), True)
            self.fase = "travesia"
            self.son("ferry_bocina", vol=0.8)
            self.decir(tr("Amarras fuera y rampa arriba: el ferry sale del puerto."), True)
            self.reloj = 3.0
            return
        if self.fase == "travesia":
            if self.sucesos:
                tipo = self.sucesos.pop(0)
                self.suceso = {"tipo": tipo, "t": AJ("marinero_orden_s") * 2 * self.mas_tiempo(), "lado": self.rng.choice((-1, 1))}
                self.baldeos = 0
                if tipo == "hombre_agua":
                    self.son("grito", vol=0.7, pan=0.8 * self.suceso["lado"])
                    self.son("salpicadura", vol=0.6, pan=0.8 * self.suceso["lado"])
                elif tipo == "mareado":
                    self.son("tos", vol=0.5)
                else:
                    self.son("silbato", vol=0.4)
                return self.decir(self._suceso_txt(), True)
            self.fase = "amarrar"
            self.son("ferry_bocina", vol=0.7)
            self.bucle("bolardo", "lugar_embarcadero", vol=0.5)
            self.decir(AJ.frase("frases_marinero_estacha", destino=self.dest.nombre if self.dest else ""), True)

    def fin(self, motivo):
        p = self.p
        if motivo in ("dejar", "fuera"):
            p.decir(tr("Dejas el turno a medias: la naviera no te paga esta travesía."), True)
            return
        base = TM._num(self.linea, "paga_marinero", 140)
        resta = min(80.0, self.mal * AJ("marinero_resta"))
        euros = int(base * (100.0 - resta) / 100.0 * p.mult_trabajo("marinero"))
        detalle = tr("Aciertos: {b}. Fallos: {m}.").format(b=self.bien, m=self.mal)
        p.j.stats["travesias_marinero"] = p.j.stats.get("travesias_marinero", 0) + 1
        p.pasar_horas(TM._num(self.linea, "minutos", 50) / 60.0)
        p.tm_cobrar(euros, "marinero", "marinero")
        p.ferry_llegar(self.linea, self.sentido, AJ.frase("frases_marinero_paga", euros=euros, detalle=detalle) + " " + tr("Bajas a tierra en {d}. Son las {hora}.").format(
            d=self.dest.nombre if self.dest else "", hora=p.hora_txt()))


# ============================================================================ el ferry: el puente
class PuenteFerry(Faena):
    """Llevar el ferry de patrón: el telégrafo, el timón, el canal balizado, los veleros y el atraque."""
    titulo = tr("Puente del ferry")
    con_descanso = False

    def __init__(self, p, linea, sentido, semilla=None):
        super().__init__(p, semilla)
        self.linea, self.sentido = linea, sentido
        self.dest = p.ferry_destino(linea, sentido)
        self.L = TM._num(linea, "metros", AJ("patron_metros"))
        self.d = self.L                 # metros hasta el muelle de destino
        self.v = 0.0                    # nudos
        self.mando = 0
        self.N = max(1, AJ.entero("patron_puntos"))
        self.rumbo = 0.0                # grados respecto a la línea al destino: positivo, a estribor
        self.y = 0.0                    # metros a un lado de la derrota: positivo, a estribor
        self.deriva = 0.0
        self.t_deriva = 0.0
        self.quejas = 0
        self.multas = 0
        self.faltas = []
        self.anunciado = False
        self.velero = None
        self.t_velero = self.rng.uniform(0.6, 1.4) * AJ("patron_velero_cada")
        self.fuera_canal = False
        self.exceso = False
        k = 0.514 * AJ("patron_escala")
        canal = min(self.L / 2.0, AJ("patron_canal"))
        self.prevista = (2 * canal / max(0.5, AJ("patron_lim_canal") * k) + (self.L - 2 * canal) / max(0.5, AJ("patron_lim_mar") * k)) * 1.3 + 20.0
        self.t_ping = 0.0
        self.t_boya = 0.0
        self.sin_anuncio = False
        self.lluvia = p.lluvia

    def empezar(self):
        self.bucle("motor", "ferry_motor", vol=0.25, tono=0.6)
        self.bucle("mar", "olas_casco", vol=0.2)
        self.son("ferry_bocina", vol=0.8)
        barco = self.linea.get("barco", "")
        self.decir(AJ.frase("frases_patron", barco=barco, destino=self.dest.nombre if self.dest else "", distancia=self._metros(self.L)) + " " + tr("F1, las teclas."), True)

    def _metros(self, m):
        return tr("{n} kilómetros").format(n=round(m / 1000.0, 1)) if m >= 1000 else tr("{n} metros").format(n=int(m))

    def ayuda_txt(self):
        return tr("Flecha arriba y abajo mueven el telégrafo de máquinas, un punto cada vez: avante o atrás. Izquierda y derecha meten timón a babor o a estribor. "
                  "La baliza del puerto de destino suena hacia donde está: llévala delante. En los canales de salida y de llegada, las boyas suenan si te acercas a su borde, "
                  "y el límite es de {lc} nudos; en mar abierto, {lm}. Para atracar, llega al muelle a menos de {at} nudos. H, la bocina, para avisar a los veleros; A, la megafonía para anunciar la llegada; "
                  "W, la velocidad; Intro, cómo vas.").format(lc=AJ.entero("patron_lim_canal"), lm=AJ.entero("patron_lim_mar"), at=AJ("patron_atraque_vel")) + " " + \
            tr("Tabulador, cómo vas. N repite lo último. Escape, el menú.")

    def vel_de(self, mando):
        """Los nudos a los que lleva cada punto del telégrafo: el primero, muy despacio, para atracar; el último, toda máquina."""
        if mando <= 0:
            return -AJ("patron_vel_max") * 0.15 if mando < 0 else 0.0
        return AJ("patron_vel_max") * (mando / float(self.N)) ** 1.6

    def limite(self):
        return AJ("patron_lim_canal") if self.en_canal() else AJ("patron_lim_mar")

    def en_canal(self):
        return self.L - self.d < AJ("patron_canal") or self.d < AJ("patron_canal")

    def estado_txt(self):
        rumbo = tr("a la vía") if abs(self.rumbo) < 2 else tr("{g} grados a {lado}").format(g=int(abs(self.rumbo)), lado=tr("estribor") if self.rumbo > 0 else tr("babor"))
        t = tr("Faltan {d} para el muelle de {dest}. Velocidad, {v} nudos; límite, {l}. Telégrafo: {m}. Rumbo: {r}.").format(
            d=self._metros(max(0, self.d)), dest=self.dest.nombre if self.dest else "", v=int(round(self.v)), l=int(self.limite()), m=self.mando_txt(), r=rumbo)
        if abs(self.y) > 5:
            t += " " + tr("Vas {n} metros a {lado} de la derrota.").format(n=int(abs(self.y)), lado=tr("estribor") if self.y > 0 else tr("babor"))
        if self.velero is not None:
            t += " " + tr("Hay un velero cruzándose.")
        return t

    def mando_txt(self):
        if self.mando == 0:
            return tr("parado")
        return (tr("avante, {n} de {t}, unos {v} nudos") if self.mando > 0 else tr("atrás, {n} de {t}, unos {v} nudos")).format(n=abs(self.mando), t=self.N, v=int(round(abs(self.vel_de(self.mando)))))

    def dejar_txt(self):
        return tr("Dejar el puente al segundo oficial: no cobras")

    def tecla_propia(self, k):
        if k in (ARR, ABA):
            nuevo = max(-1, min(self.N, self.mando + (1 if k == ARR else -1)))
            if nuevo == self.mando:
                return self.decir(tr("El telégrafo ya está al tope."), True)
            self.mando = nuevo
            self.son("campanilla_tienda", vol=0.4, tono=1.0 + 0.06 * nuevo)
            return self.decir(tr("Telégrafo: {m}.").format(m=self.mando_txt()), True)
        if k in (IZQ, DER):
            self.rumbo = max(-45.0, min(45.0, self.rumbo + (AJ("patron_timon") if k == DER else -AJ("patron_timon"))))
            self.son("menu_ajuste", vol=0.3, tono=0.8 if k == IZQ else 1.2)
            return self.decir(tr("Timón a {lado}: rumbo {g} grados a {lado}.").format(lado=tr("estribor") if self.rumbo > 0 else tr("babor"), g=int(abs(self.rumbo))) if abs(self.rumbo) >= 1 else tr("A la vía."), True)
        if k == pygame.K_h:
            self.son("ferry_bocina", vol=0.9)
            if self.velero is not None:
                self.velero = None
                return self.decir(AJ.frase("frases_patron_velero_bien"), True)
            return None
        if k == pygame.K_a:
            self.son("megafonia_ferry", vol=0.6)
            if self.d <= AJ("patron_megafonia") * 2:
                self.anunciado = True
                return self.decir(AJ.frase("frases_ferry_llegada", destino=self.dest.nombre if self.dest else ""), True)
            return self.decir(tr("Ding, dong. «Señoras y señores, les habla el patrón. Buena travesía»."), True)
        if k == pygame.K_w:
            return self.decir(tr("{v} nudos; límite, {l}.").format(v=int(round(self.v)), l=int(self.limite())), True)
        if k in INTRO:
            return self.decir(self.estado_txt(), True)

    def paso(self, dt):
        esc = AJ("patron_escala")
        objetivo = self.vel_de(self.mando)
        self.v += max(-1.2 * dt, min(0.8 * dt, objetivo - self.v))
        ms = self.v * 0.514 * esc
        rad = math.radians(self.rumbo)
        self.d -= ms * math.cos(rad) * dt
        self.t_deriva -= dt
        if self.t_deriva <= 0:
            self.t_deriva = self.rng.uniform(3, 7)
            self.deriva = self.rng.uniform(-1, 1) * (AJ("patron_deriva_lluvia") if self.lluvia else AJ("patron_deriva"))
        self.y += (ms * math.sin(rad) + self.deriva * esc * (1 if self.v > 0.5 else 0.2)) * dt
        c = self.canales.get("motor")
        if c is not None:
            c.tono(0.6 + 0.04 * abs(self.v))
        self.t_ping -= dt
        if self.t_ping <= 0:
            self.t_ping = 1.5
            ang = math.degrees(math.atan2(-self.y, max(1.0, self.d))) - self.rumbo
            self.son("baliza_destino", vol=0.35, pan=max(-1.0, min(1.0, ang / 30.0)))
        # el canal balizado
        if self.en_canal():
            if abs(self.y) > AJ("patron_ancho"):
                if not self.fuera_canal:
                    self.fuera_canal = True
                    self.multas += AJ.entero("patron_multa_canal")
                    self.faltas.append(tr("salirte del canal"))
                    lado = -1 if self.y > 0 else 1
                    self.son("lugar_boya", vol=0.8, pan=-lado * 0.8)
                    self.decir(AJ.frase("frases_patron_canal", lado=tr("estribor") if self.y > 0 else tr("babor")), True)
            else:
                self.fuera_canal = False
                self.t_boya -= dt
                if abs(self.y) > AJ("patron_ancho") * 0.7 and self.t_boya <= 0:
                    self.t_boya = 1.5
                    self.son("lugar_boya", vol=0.5, pan=0.8 if self.y > 0 else -0.8)
        # la velocidad
        if self.v > self.limite() + 1:
            if not self.exceso:
                self.exceso = True
                self.multas += AJ.entero("patron_multa_exceso")
                self.faltas.append(tr("exceso de velocidad"))
                self.son("aviso_senal", vol=0.5)
                self.decir(tr("Vas a {v} nudos y el límite es {l}: reduce.").format(v=int(self.v), l=int(self.limite())), True)
        else:
            self.exceso = False
        # los veleros
        if self.velero is None and not self.en_canal():
            self.t_velero -= dt
            if self.t_velero <= 0:
                self.t_velero = self.rng.uniform(0.6, 1.4) * AJ("patron_velero_cada")
                lado = self.rng.choice((-1, 1))
                self.velero = {"t": AJ("patron_velero_s"), "lado": lado}
                self.son("grito", vol=0.3, pan=0.8 * lado)
                self.decir(AJ.frase("frases_patron_velero", lado=tr("estribor") if lado > 0 else tr("babor")), True)
        elif self.velero is not None:
            self.velero["t"] -= dt
            if self.v < 4:
                self.velero = None
                self.decir(tr("Reduces y el velero cruza por delante sin peligro."), True)
            elif self.velero["t"] <= 0:
                self.velero = None
                self.quejas += 2
                self.faltas.append(tr("un velero por la proa"))
                self.decir(AJ.frase("frases_patron_velero_mal"), True)
        # la megafonía y el atraque
        if not self.anunciado and not self.sin_anuncio and self.d < AJ("patron_megafonia") / 2:
            if True:
                self.sin_anuncio = True
                self.quejas += 1
                self.decir(AJ.frase("frases_patron_sin_megafonia"), True)
        if self.d <= 0:
            if self.v > AJ("patron_atraque_vel"):
                self.quejas += 3
                self.multas += AJ.entero("patron_multa_golpe")
                self.faltas.append(tr("golpear el muelle"))
                self.son("choque", vol=0.9)
                self.decir(AJ.frase("frases_patron_golpe"), True)
            else:
                self.son("cabo_amarre", vol=0.7)
            self.terminar("fin")
        elif self.d > self.L + 300:
            self.decir(tr("Te alejas del destino: vuelve proa a la baliza."), True)
            self.d = self.L + 200

    def fin(self, motivo):
        p = self.p
        if motivo in ("dejar", "fuera"):
            p.decir(tr("Dejas el puente al segundo oficial, que lleva el ferry a puerto. No cobras la travesía."), True)
            p.pasar_horas(TM._num(self.linea, "minutos", 50) / 60.0)
            p.ferry_llegar(self.linea, self.sentido)
            return
        base = TM._num(self.linea, "paga_patron", 320)
        partes = []
        extra = 0.0
        if self.t <= self.prevista:
            extra = base * AJ("patron_puntual_extra") / 100.0
            partes.append(tr("{n} de puntualidad").format(n=int(extra)))
        resta = base * min(90.0, self.quejas * AJ("patron_queja")) / 100.0
        euros = int(max(0.0, base + extra - resta) * p.mult_trabajo("patron")) - self.multas
        if self.quejas:
            partes.append(tr("descuento por {n} quejas del pasaje").format(n=self.quejas))
        if self.multas:
            partes.append(tr("sanciones de {n} euros por {que}").format(n=self.multas, que=", ".join(sorted(set(self.faltas)))))
        detalle = (tr("Incluye {lista}.").format(lista=", ".join(partes)) if partes else "")
        p.j.stats["travesias_patron"] = p.j.stats.get("travesias_patron", 0) + 1
        p.pasar_horas(TM._num(self.linea, "minutos", 50) / 60.0)
        p.tm_cobrar(max(0, euros), "patron", "patron")
        p.ferry_llegar(self.linea, self.sentido, AJ.frase("frases_patron_paga", destino=self.dest.nombre if self.dest else "", euros=max(0, euros), detalle=detalle) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()))
