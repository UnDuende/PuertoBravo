"""La radio y tu música desde el teclado, y las noticias a pie (propuestas del foro).

- «Mi música» es una emisora más. Con la opción «Mi música, una sola parada en la R» (de serie, sí), la R pasa a la
  emisora siguiente también desde Mi música, y Alt y el punto pasan a la canción siguiente, y Alt y la coma a la
  anterior. Con no, como antes: dentro de Mi música la R pasa de canción y, tras la última, a la emisora siguiente.
- Alt R vuelve a la emisora anterior: al volante y con el reproductor con auriculares puesto.
- Las noticias de El Faro Noticias se oyen en el vehículo y con los auriculares puestos en esa emisora. Con «Las noticias
  de la radio a pie» en «también por el móvil» (lo de serie), si te bajas con la radio en El Faro Noticias, los titulares
  te siguen llegando al móvil, más espaciados, con el sonido del móvil.

Opciones en Sonido y música. Subsistema p.sis.radio_propia; no guarda nada con la partida (la emisora es de la
configuración). Cada cuánto llega un titular al móvil, en los datos (vida.json, ambiente).
"""
import random

import pygame

from .i18n import tr
from .subsistemas import Subsistema, registrar

ESPERA_MOVIL = (90, 150)          # segundos entre titulares por el móvil, si los datos no dicen otra cosa


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class RadioPropia(Subsistema):
    nombre = "radio_propia"

    @property
    def radio(self):
        return self.p.app.radio

    def suena(self):
        """¿Hay una radio tuya encendida: la del vehículo o los auriculares?"""
        return self.j.veh is not None or self.p.walkman_puesto()

    def una_parada(self):
        return bool(_cfg(self.p, "radio_una_parada", True))

    # ------------------------------------------------------------------ la R al volante
    def tecla_r(self, mayus):
        """La R al volante: emisora siguiente; con Mayúsculas, apagada. Con la opción de serie, Mi música es una parada más."""
        p, radio = self.p, self.radio
        p.son("radio_cambio", vol=0.5, cat="musica")
        if mayus:
            p.cfg["emisora"] = 0
        else:
            if not self.una_parada() and radio.id_actual() == "usuario" and \
                    len(radio.pistas_usuario) > radio.pista_idx % max(1, len(radio.pistas_usuario)) + 1:
                p.decir(radio.siguiente_pista(), True)          # como antes: dentro de Mi música, la R pasa de canción
                return
            if not self.una_parada():
                radio.pista_idx = 0
            p.cfg["emisora"] = (p.cfg["emisora"] + 1) % len(radio.emisoras)
        p.decir(radio.sintonizar(p.cfg["emisora"]), True)

    # ------------------------------------------------------------------ Alt R, Alt punto y Alt coma
    def tecla_alt(self, k):
        """Las teclas con Alt de la radio. Devuelve True si la tecla era suya."""
        if k == pygame.K_r:
            self.emisora_anterior()
        elif k in (pygame.K_PERIOD, pygame.K_COMMA):
            self.cancion(1 if k == pygame.K_PERIOD else -1)
        else:
            return False
        return True

    def emisora_anterior(self):
        p, radio = self.p, self.radio
        if not self.suena():
            p.app.son("error")
            return p.decir(tr("Alt R vuelve a la emisora anterior en la radio del vehículo o en el reproductor con auriculares puesto."), True)
        p.son("radio_cambio", vol=0.5, cat="musica")
        p.cfg["emisora"] = (p.cfg["emisora"] - 1) % len(radio.emisoras)
        if p.j.veh is None:
            radio.poner_nivel(p.ambiente_cfg()["walkman"])
        texto = radio.sintonizar(p.cfg["emisora"])
        if p.j.veh is None and radio.id_actual() == "apagada":
            p.j.walkman = False
            return p.decir(tr("Reproductor apagado. Te quitas los auriculares."), True)
        p.decir(texto, True)

    def cancion(self, paso):
        """Alt y el punto, la canción siguiente de Mi música; Alt y la coma, la anterior."""
        p, radio = self.p, self.radio
        if not self.suena() or radio.id_actual() != "usuario":
            p.app.son("error")
            return p.decir(tr("Alt y el punto pasan a la canción siguiente, y Alt y la coma a la anterior, cuando suena Mi música en la radio del vehículo "
                              "o en el reproductor con auriculares."), True)
        texto = radio.siguiente_pista(paso)
        if texto is None:                                       # Mi música sin canciones: lo que hay que hacer para ponerlas
            texto = radio.sintonizar(radio.actual)
        else:
            p.son("radio_cambio", vol=0.4, cat="musica")
        p.decir(texto, True)

    # ------------------------------------------------------------------ las noticias
    def emisora_guardada(self):
        """La emisora en la que dejaste la radio (la del vehículo y la de los auriculares son la misma)."""
        emisoras = self.radio.emisoras
        return emisoras[_cfg(self.p, "emisora", 0) % len(emisoras)]["id"] if emisoras else ""

    def noticias_por(self):
        """Por dónde llegan ahora las noticias de El Faro Noticias: «radio» (el vehículo o los auriculares), «movil» o None."""
        p, radio = self.p, self.radio
        if self.suena():
            return "radio" if radio.id_actual() == "noticias" else None
        if _cfg(p, "noticias_a_pie", "movil") != "movil" or self.emisora_guardada() != "noticias":
            return None
        movil = getattr(p.sis, "movil", None)
        if movil is not None and (movil.sin_bateria() or not movil.cobertura()):
            return None
        return "movil"

    def espera_movil(self):
        """Los segundos hasta el titular siguiente por el móvil, de los datos (vida.json, ambiente)."""
        d = next((x for x in self.p.datos.get("ambiente", []) if isinstance(x, dict)), {})
        try:
            lo = max(20.0, float(d.get("noticias_movil_min", ESPERA_MOVIL[0])))
            hi = max(lo, float(d.get("noticias_movil_max", ESPERA_MOVIL[1])))
        except (TypeError, ValueError):
            lo, hi = ESPERA_MOVIL
        return random.uniform(lo, hi)

    def noticia_al_movil(self, titular):
        p = self.p
        p.son("movil", cat="interfaz", vol=0.5)
        p.decir(tr("En el móvil, El Faro Noticias: {titular}").format(titular=titular))


def opciones(si_no, lista_p):
    """En Opciones, Sonido y música (menus_opciones.py)."""
    return [
        si_no("radio_una_parada", tr("Mi música, una sola parada en la R"),
              tr("Con sí, que es lo de serie, Mi música es una emisora más: la R pasa a la emisora siguiente aunque estés en ella, y dentro de Mi música "
                 "Alt y el punto pasan a la canción siguiente, y Alt y la coma a la anterior. Con no, como antes: dentro de Mi música la R pasa de canción y, "
                 "tras la última, a la emisora siguiente. Con cualquiera de las dos, Alt R vuelve a la emisora anterior. Vale en la radio del vehículo y en el "
                 "reproductor con auriculares.")),
        lista_p("noticias_a_pie", tr("Las noticias de la radio a pie"),
                {"movil": tr("también por el móvil"), "auriculares": tr("solo con los auriculares")},
                tr("El Faro Noticias se oye en la radio del vehículo y, a pie, en el reproductor con auriculares puesto en esa emisora. Con también por el móvil, "
                   "que es lo de serie, si te bajas con la radio en El Faro Noticias, los titulares te siguen llegando al móvil, más espaciados y con su sonido, "
                   "mientras tenga batería y cobertura. Para dejar de oírlos, cambia de emisora antes de bajarte. Con solo con los auriculares, a pie solo los oyes "
                   "con ellos puestos. Cada cuánto llegan al móvil está en el editor de mods.")),
    ]
