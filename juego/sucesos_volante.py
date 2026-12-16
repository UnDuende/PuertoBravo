"""Al volante, pararse cuando pasa algo cerca: lo mismo que a pie hace el paseo con la U (paseo_sucesos), en un vehículo.

Cuando empieza un suceso callejero cerca (un maletín perdido, un atraco, una pelea) y vas en un vehículo de tierra:

- con el piloto del GPS llevándolo, el piloto se para (como al llegar a un destino) y la Y lo vuelve a poner en marcha;
- conduciendo tú despacio (los kilómetros por hora de los datos, como mucho), el coche frena solo hasta pararse, salvo que
  vuelvas a pisar el acelerador; la velocidad fija se quita.

Así no te pasas de largo: lo que se ha perdido se queda a tiro del radar y te bajas a por ello. Además, lo del suceso que
ocurre ahora (el objeto, la gente) sale en el radar desde más lejos que lo demás.

Opción «Al volante, pararse cuando pasa algo cerca» (Movimiento y conducción): con el piloto o yendo despacio (lo de
serie), solo con el piloto, o no (solo suena el aviso, como antes). Los números y las frases, en vida.json, sección
ajuste_sucesos_volante. Con tu chófer al volante no se para solo: se lo pides tú.
"""
import pygame

from .ajustes import Ajustes
from .i18n import tr
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_sucesos_volante", {
    "vel_despacio": 40, "frenada": 6, "radar_alcance": 200,
}, {
    "frases_piloto": [tr("El piloto se para: pasa algo cerca. La Y sigue el camino.")],
    "frases_frenas": [tr("Frenas: pasa algo cerca.")],
    "frases_objeto": [tr("Para recogerlo, bájate del vehículo con la F.")],
})


@registrar
class SucesosVolante(Subsistema):
    nombre = "sucesos_volante"

    def __init__(self, p):
        super().__init__(p)
        self.frenando = None               # el vehículo que está frenando solo, o None
        self.arriba_pisado = False         # el acelerador ya estaba pisado al empezar a frenar: no cuenta hasta soltarlo

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._paso)

    def _vehiculo(self):
        v = self.j.veh
        if v is None or v.modelo.get("vuela") or v.modelo.get("barco") or self.p.mundo.tipo == "mar":
            return None
        return v

    def al_suceso(self, clase=None):
        """Empieza un suceso cerca. Si toca, para el vehículo y lo dice. True si lo ha parado."""
        p = self.p
        modo = p.cfg["sucesos_volante"]
        v = self._vehiculo()
        if modo == "no" or v is None or p.chofer_conduce():
            return False
        extra = (" " + AJ.frase("frases_objeto")) if clase == "objeto" else ""
        if p.piloto_completo():
            p.piloto_en_pausa = True                             # el piloto frena hasta parar (conduccion.py) y espera a la Y
            p.app.son("menu_atras")
            p.decir(AJ.frase("frases_piloto") + extra, True)
            return True
        if modo != "despacio" or abs(v.vel) * 3.6 > AJ("vel_despacio"):
            return False
        p.crucero_quitar(hablar=False)
        self.frenando = v
        self.arriba_pisado = pygame.K_UP in p.app.teclas
        if abs(v.vel) > 1.0:
            p.son("frenazo", vol=0.4)
        p.decir(AJ.frase("frases_frenas") + extra, True)
        return True

    def _paso(self, minutos=0.0, dt=0.0):
        v = self.frenando
        if v is None:
            return
        teclas = self.p.app.teclas
        if pygame.K_UP not in teclas:
            self.arriba_pisado = False
        if v is not self.j.veh or (pygame.K_UP in teclas and not self.arriba_pisado):
            self.frenando = None                                 # te has bajado, o vuelves a acelerar: conduces tú
            return
        v.vel -= min(abs(v.vel), AJ("frenada") * dt) * (1 if v.vel > 0 else -1)
        if abs(v.vel) < 0.05:
            v.vel = 0.0
            self.frenando = None

    def alcance(self, cosa, base):
        """Hasta dónde llega el radar para `cosa`: lo del suceso de ahora, más lejos que lo demás."""
        ev = self.p.evento
        if ev and (cosa is ev.get("objeto") or cosa in (ev.get("personas") or [])):
            return max(base, AJ("radar_alcance"))
        return base


def opciones(lista_p, D):
    """La opción, en Opciones, Movimiento y conducción, junto a la de pararse caminando solo."""
    return [lista_p("sucesos_volante", tr("Al volante, pararse cuando pasa algo cerca"),
                    {"despacio": tr("con el piloto o yendo despacio"), "piloto": tr("solo con el piloto"), "no": tr("no, solo el aviso")},
                    tr("Cuando empieza un suceso callejero cerca (un maletín perdido, un atraco, una pelea) y vas en un coche o una moto. Con el piloto o yendo despacio, "
                       "que es lo de serie: si conduce el piloto del GPS, se para y espera, y la Y sigue el camino; si conduces tú a {vel} kilómetros por hora o menos, "
                       "el vehículo frena solo hasta pararse, a no ser que vuelvas a acelerar, y se quita la velocidad fija. Con solo con el piloto, conduciendo tú no frena. "
                       "Con no, solo suena el aviso y sigues: eres tú quien decide pararse. Con tu chófer al volante, se lo pides tú. Lo del suceso que está pasando "
                       "sale en el radar hasta a {radar} metros, más lejos que lo demás.").format(vel=AJ.entero("vel_despacio"), radar=AJ.entero("radar_alcance")),
                    depende=D("sucesos"))]
