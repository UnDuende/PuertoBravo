"""Cocinar por pasos (opción «cocina_pasos», apagada de serie): en vez de oír cómo se hace el plato, lo haces tú, como los
trabajos del taller. Según la receta: cortar, elegir el fuego, echar la sal y sacarlo en su punto.

- «sencillo»: sin prisa. Se dice qué pide la receta, nada se quema por tardar y el plato sale como siempre, según tu
  práctica en la cocina.
- «completo»: con tiempo. El fuego que pide lo dice la F1, y según cómo lo hagas el plato sale de categoría, normal o
  quemado. El tiempo de más de Accesibilidad estira los relojes.

Dejarlo a medias con Escape no gasta nada: los ingredientes se gastan al servir (compra.cocinar). Qué pasos lleva cada
clase de receta, los tiempos y las frases, en los datos (tiendas_casa.json, sección cocina_pasos) y en el editor.
"""
import random

import pygame

from .i18n import tr
from .accesibilidad import factor_tiempo
from .ajustes import Ajustes, quien_es
from . import compra as C

MODOS = ("no", "sencillo", "completo")
PASOS = ("cortar", "fuego", "sazonar", "punto")

AJ = Ajustes("cocina_pasos", {
    "cortes": 5, "segundos_cortar": 4, "pizcas_max": 3, "fuego_freir": 3, "fuego_hervir": 2, "segundos_fuego": 8, "segundos_sazonar": 8,
    "punto_minimo": 3, "punto_maximo": 7, "margen_punto": 2, "se_quema": 5,
}, {
    "pasos_no": ["cortar", "sazonar"], "pasos_freir": ["cortar", "fuego", "sazonar", "punto"], "pasos_hervir": ["cortar", "fuego", "sazonar", "punto"],
    "sonidos_sal": ["paso_arena0"], "sonidos_punto": ["campanilla"],
    "frases_bien": [tr("Bien."), tr("Eso es."), tr("Perfecto.")],
    "frases_mal": [tr("No ha quedado muy fino."), tr("Regular."), tr("Se podía hacer mejor.")],
    "frases_dejar": [tr("Lo dejas para otro momento. No has gastado nada.")],
})


def _fuegos():
    return [tr("fuego bajo"), tr("fuego medio"), tr("fuego fuerte")]


def modo(p):
    v = p.cfg["cocina_pasos"]
    return v if v in MODOS else "no"


class CocinaPasos:
    """La receta, paso a paso. Se maneja con Intro, el espacio y las flechas; F1 repite qué hay que hacer."""
    pausa_mundo = True
    cerrado_al_final = True

    def __init__(self, p, casa, receta, rng=None):
        self.p, self.app, self.casa, self.r = p, p.app, casa, receta
        self.rng = rng or random
        self.con_tiempo = modo(p) == "completo"
        self.clase = receta.get("fuego") if receta.get("fuego") in C.FUEGOS else "hervir"
        self.pasos = [x for x in AJ.lista("pasos_" + self.clase) if x in PASOS and (self.clase != "no" or x in ("cortar", "sazonar"))]
        self.k = -1
        self.t = 0.0
        self.fallos = 0
        self.quemado = False
        self.fuego = 1                                           # el que hay puesto: 1 bajo, 2 medio, 3 fuerte
        self.pide_fuego = max(1, min(3, AJ.entero("fuego_freir" if self.clase == "freir" else "fuego_hervir")))
        self.pide_sal = self.rng.randint(1, max(1, AJ.entero("pizcas_max")))
        self.n = 0
        self.listo_en = 0.0
        self.avisado = False
        self.canal = None
        self.hecho = False
        self.texto = None

    # ------------------------------------------------------------------ lo que se dice
    def paso(self):
        return self.pasos[self.k] if 0 <= self.k < len(self.pasos) else ""

    def _tecla(self, key, nombre):
        md = self.app.mando                                      # con mando, su botón
        return md.boton_pantalla(key, nombre) if md is not None else nombre

    def instruccion(self, entera=False):
        intro, espacio = self._tecla(pygame.K_RETURN, tr("Intro")), self._tecla(pygame.K_SPACE, tr("Espacio"))
        paso = self.paso()
        if paso == "cortar":
            return tr("Corta los ingredientes: pulsa {n} veces {tecla}.").format(n=AJ.entero("cortes"), tecla=intro)
        if paso == "fuego":
            pide = tr(" La receta pide {f}.").format(f=_fuegos()[self.pide_fuego - 1]) if entera or not self.con_tiempo else ""
            return tr("Elige el fuego con las flechas y confirma con {tecla}. Ahora, {f}.").format(tecla=intro, f=_fuegos()[self.fuego - 1]) + pide
        if paso == "sazonar":
            cuanta = tr("una pizca") if self.pide_sal == 1 else tr("{n} pizcas").format(n=self.pide_sal)
            return tr("Sal: la receta pide {cuanta}. {espacio} echa una; {tecla}, cuando esté.").format(cuanta=cuanta, espacio=espacio, tecla=intro)
        if paso == "punto":
            return tr("Espera a oír la campanilla y sácalo con {tecla}.").format(tecla=intro)
        return ""

    def al_entrar(self):
        if self.k < 0:
            self._siguiente(tr("{nombre}, por pasos.").format(nombre=self.r["nombre"]))
        else:
            self.app.decir(self.instruccion(), True)

    # ------------------------------------------------------------------ pasar de un paso a otro
    def _siguiente(self, delante=""):
        self.k += 1
        self.t, self.n = 0.0, 0
        if self.k >= len(self.pasos):
            self._servir(delante)
            return
        if self.paso() == "punto":
            self.listo_en = AJ.entre("punto_minimo", "punto_maximo", self.rng)
            self.canal = self.app.son(C.FUEGOS[self.clase][1], bucle=True, vol=0.7)
        self.app.decir(" ".join(x for x in (delante, self.instruccion()) if x), True)

    def _acabar(self, bien, frase=""):
        if not bien:
            self.fallos += 1
        self._callar()
        self._siguiente(frase or quien_es(AJ.frase("frases_bien" if bien else "frases_mal", self.rng)))

    def _callar(self):
        if self.canal is not None:
            self.canal.parar()
            self.canal = None

    def mano(self):
        """Cómo sale el plato según lo que has hecho: 1 de categoría, 0 normal, -1 quemado; None si lo decide la práctica."""
        if not self.con_tiempo:
            return None
        if self.quemado:
            return -1
        return 1 if not self.fallos else 0

    def _servir(self, delante=""):
        if self.hecho:
            return
        self.hecho = True
        resumen = tr("Pasos bien hechos: {a} de {b}. ").format(a=len(self.pasos) - self.fallos, b=len(self.pasos)) if self.con_tiempo else ""
        txt = self.p.cocinar(self.casa, self.r, self.rng, mano=self.mano())
        if txt:
            self.texto = " ".join(x for x in (delante, resumen.strip(), txt) if x)      # y cómo ha ido el último paso
            self.app.son("plato_servido")
        self.app.cerrar(self)

    def _dejar(self):
        self.hecho = True
        self._callar()
        self.texto = quien_es(AJ.frase("frases_dejar", self.rng))
        self.app.cerrar(self)

    # ------------------------------------------------------------------ el teclado y el tiempo
    def tecla(self, ev):
        if self.hecho:
            return
        k, paso = ev.key, self.paso()
        intro, espacio = k in (pygame.K_RETURN, pygame.K_KP_ENTER), k == pygame.K_SPACE
        if k == pygame.K_ESCAPE:
            self._dejar()
        elif paso == "cortar" and (intro or espacio):
            self.n += 1
            self.app.son("cocina_cortar", vol=0.8)
            if self.n >= AJ.entero("cortes"):
                self._acabar(True)
        elif paso == "fuego" and k in (pygame.K_LEFT, pygame.K_DOWN, pygame.K_RIGHT, pygame.K_UP):
            nuevo = self.fuego + (1 if k in (pygame.K_RIGHT, pygame.K_UP) else -1)
            self.app.son("menu_ajuste" if 1 <= nuevo <= 3 else "menu_borde")
            self.fuego = max(1, min(3, nuevo))
            self.app.decir(_fuegos()[self.fuego - 1], True)
        elif paso == "fuego" and intro:
            bien = self.fuego == self.pide_fuego
            self._acabar(bien, "" if bien else tr("Pedía {f}.").format(f=_fuegos()[self.pide_fuego - 1]))
        elif paso == "sazonar" and espacio:
            self.n += 1
            self.app.son(AJ.sonido("sonidos_sal"), vol=0.5)
            self.app.decir(str(self.n), True)
        elif paso == "sazonar" and intro:
            self._acabar(self.n == self.pide_sal, "" if self.n == self.pide_sal else tr("Soso.") if self.n < self.pide_sal else tr("Salado."))
        elif paso == "punto" and (intro or espacio):
            self._sacar()
        else:
            self.app.decir(self.instruccion(entera=True), True)

    def _sacar(self):
        if self.t < self.listo_en:
            if self.con_tiempo:
                self._acabar(False, tr("Lo sacas antes de tiempo: le faltaba."))
            else:
                self.app.decir(tr("Todavía le falta. Espera a la campanilla."), True)
            return
        self._acabar(not self.con_tiempo or self.t <= self.listo_en + AJ("margen_punto") * factor_tiempo(self.p))

    def actualizar(self, dt):
        if self.hecho:
            return
        self.t += dt
        paso, f = self.paso(), factor_tiempo(self.p)
        if paso == "punto":
            if not self.avisado and self.t >= self.listo_en:
                self.avisado = True
                self.app.son(AJ.sonido("sonidos_punto"))
                self.app.decir(tr("¡En su punto!"), True)
            elif self.con_tiempo and self.t >= self.listo_en + max(AJ("se_quema"), AJ("margen_punto")) * f:
                self.quemado = True
                self._acabar(False, tr("Huele a quemado."))
        elif self.con_tiempo and self.t >= AJ({"cortar": "segundos_cortar", "fuego": "segundos_fuego", "sazonar": "segundos_sazonar"}[paso]) * f:
            self._acabar(False, tr("Se te ha ido el tiempo."))

    def cerrado(self):
        self._callar()                                           # también si la pantalla la cierra otra cosa
        if self.texto:
            self.app.decir(self.texto, True)


def opciones(si_no, lista_p, D):
    return [lista_p("cocina_pasos", tr("Cocinar por pasos"),
                    {"no": tr("no"), "sencillo": tr("sencillo, sin prisa"), "completo": tr("completo, con tiempo")},
                    tr("Al elegir una receta en la cocina de tu casa. Con no, que es lo de serie, se oye cómo cocinas y el plato sale según tu práctica. Con sencillo, haces tú los "
                       "pasos sin prisa: cortar, elegir el fuego, echar la sal y sacarlo cuando suena la campanilla; nada se quema por tardar. Con completo, cada paso tiene su "
                       "tiempo y cuenta: si los haces todos bien, el plato sale de categoría, y si te despistas, quemado. F1 repite el paso, y Escape lo deja sin gastar "
                       "los ingredientes. El tiempo de más de Accesibilidad también vale aquí, menos en un servidor en línea."))]
