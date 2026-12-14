"""Las puertas de los pasajeros (1.8.3): cuando alguien sube o baja de tu vehículo, se oye su puerta desde su asiento.

Ya sonaba tu puerta (conduccion.son_puerta) y la de quien te acompaña de la vida social (sistemas.py, el asiento de al
lado). Ahora también la de los de tu banda y tus guardaespaldas que viajan contigo, la de tu perro, la del chófer cuando
se baja y te deja el coche, la de los clientes del taxi, los heridos de la ambulancia y los viajeros del autobús en tus
trabajos, y la de los amigos o jugadores que suben a tu vehículo en una partida con amigos o en un servidor.

Cada uno por su lado (detrás a la derecha, detrás a la izquierda, delante...) y un poco después que el anterior, para que
no se amontonen. En una moto, una bici o un quad no hay puerta: suena el subir o bajar, y solo cabe uno detrás. Se quitan
en Opciones, Movimiento y conducción («Puertas de los pasajeros»): con no, solo suenan la tuya y la de tu acompañante.

En los autobuses, con la opción «puerta_autobus», se oye la puerta neumática: se abre antes de que bajen y suban los
viajeros de una parada y se cierra después, y se abre y se cierra cuando subes o bajas tú (vehiculos_electricos.py).

Los retrasos y cuántos caben están en data/datos/aliento_motos.json (sección puertas_pasajeros), que un mod puede cambiar.
"""
import bisect
import math

from .ajustes import Ajustes
from .motos import dos_ruedas
from . import vehiculos_electricos as EL

AJ = Ajustes("puertas_pasajeros", {
    "retraso_primero": 0.8, "retraso_entre": 0.55, "maximo": 4, "maximo_dos_ruedas": 1, "pasajeros_autobus": 3,
}, {}, cero=("retraso_primero",))

# Los asientos, en metros: (a la derecha del centro, hacia delante). El conductor va delante a la izquierda; el asiento de
# al lado es de tu acompañante de la vida social (sistemas.py), así que los demás empiezan por detrás.
ASIENTOS = {"detras_der": (0.9, -1.0), "detras_izq": (-0.9, -1.0), "delante_der": (0.9, 0.4), "conductor": (-0.9, 0.4),
            "atras": (0.0, -2.3), "moto": (0.0, -0.7), "autobus": (1.3, 4.5)}
PUERTA_BUS = ("bus_abrir", "bus_cerrar")                         # la puerta del autobús en la cola, con los pasajeros
ORDEN = ("detras_der", "detras_izq", "delante_der", "atras")


def sitio(x, y, rumbo, asiento):
    lat, lon = ASIENTOS.get(asiento, (0.0, 0.0))
    r = math.radians(rumbo)
    fx, fy = math.sin(r), math.cos(r)                            # hacia delante
    dx, dy = math.sin(r + math.pi / 2), math.cos(r + math.pi / 2)      # hacia la derecha
    return x + fx * lon + dx * lat, y + fy * lon + dy * lat


class Pasajeros:
    """Mixin de Partida."""

    def pas_activo(self):
        return bool(self.cfg["puertas_pasajeros"])

    def _pas_viajan(self):
        """Los tuyos que van contigo: los de tu banda, tus guardaespaldas y tu perro (no los que están en su puesto de un golpe)."""
        return [p for p in self.personas if p.tipo in ("aliado", "perro") and not p.muerto and getattr(p, "puesto", None) is None
                and getattr(p, "espera", None) is None]                  # los que esperan donde les dijiste no viajan (foro_183c.py)

    def pas_puertas(self, v=None, cuantos=1, asientos=None, retraso=None, modelo=None, xy=None, rumbo=None, quien="pasajero"):
        """Programa las puertas de «cuantos» pasajeros de v, cada una desde su asiento y un poco después de la anterior.
        Sin v (un vehículo de otro jugador), con su modelo y dónde está."""
        if not self.pas_activo() or cuantos <= 0:
            return
        mo = modelo if modelo is not None else (v.modelo if v is not None else {})
        moto = dos_ruedas(mo)
        if moto:
            cuantos = min(cuantos, AJ.entero("maximo_dos_ruedas"))
            asientos = ["moto"] * cuantos
        else:
            ocupado = bool(getattr(self, "acompanante", None)) and v is not None and v is self.j.veh
            libres = [a for a in ORDEN if not (ocupado and a == "delante_der")]
            asientos = list(asientos or [libres[k % len(libres)] for k in range(cuantos)])
        cola = self.__dict__.setdefault("pas_cola", [])
        t0 = max([c["t"] for c in cola] + [self.t + (AJ("retraso_primero") if retraso is None else retraso) - AJ("retraso_entre")])
        tope = len(asientos) if quien == "autobus" else max(1, AJ.entero("maximo"))
        for k, a in enumerate(asientos[:tope]):
            cola.append({"t": t0 + AJ("retraso_entre") * (k + 1), "v": v, "asiento": a, "modelo": mo, "xy": xy, "rumbo": rumbo, "quien": quien})

    def _pas_encolar(self, t, v, quien, modelo=None, xy=None):
        """Mete en la cola, en su momento, un sonido que no es la puerta de un pasajero (la del autobús)."""
        cola = self.__dict__.setdefault("pas_cola", [])
        c = {"t": t, "v": v, "asiento": None if xy else "autobus", "modelo": modelo if modelo is not None else (v.modelo if v is not None else {}),
             "xy": xy, "rumbo": None, "quien": quien}
        cola.insert(bisect.bisect_right([x["t"] for x in cola], t), c)

    def pas_puerta_autobus(self, modelo, xy=None):
        """Tu puerta en un autobús: la neumática se abre ahora y se cierra un momento después. Devuelve si ha sonado."""
        if not EL.puerta_autobus(self.cfg, modelo):
            return False
        kw = {"xy": xy} if xy else {}
        self.son(EL.sonido("sonido_puerta_abrir"), vol=0.9, **kw)
        self._pas_encolar(self.t + EL.AJ("puerta_subir"), None, "bus_cerrar", modelo, xy=xy or self.pos())
        return True

    def _pas_sonar(self, c):
        v = c["v"]
        if v is not None:
            x, y, rumbo = v.x, v.y, v.rumbo
        elif c["xy"] is not None:
            x, y = c["xy"]
            rumbo = c["rumbo"] or 0.0
        else:
            x, y = self.pos()
            rumbo = self.j.veh.rumbo if self.j.veh else self.j.rumbo
        xy = sitio(x, y, rumbo, c["asiento"]) if c["asiento"] else (x, y)
        if c["quien"] in PUERTA_BUS:
            self.son(EL.sonido("sonido_puerta_abrir" if c["quien"] == "bus_abrir" else "sonido_puerta_cerrar"), xy=xy, ref=5, maxd=40, vol=0.9)
            return
        if EL.puerta_autobus(self.cfg, c["modelo"]):             # en el autobús se sube por la puerta ya abierta: solo los pasos
            self.son("paso_npc", xy=xy, ref=3, maxd=25, vol=0.6)
            return
        self.son_puerta_modelo(c["modelo"], xy=xy)
        if c["quien"] == "perro":                                # salta al asiento: las patas
            self.son("paso_hierba0", xy=xy, ref=2, maxd=18, vol=0.5, tono=1.5)
        elif c["quien"] == "autobus":                            # los pasos de quien sube o baja
            self.son("paso_npc", xy=xy, ref=3, maxd=25, vol=0.6)

    def actualizar_pasajeros(self, dt):
        """Cada fotograma: si has subido o bajado, las puertas de los que van contigo; y las que tocan ya, suenan."""
        v = self.j.veh
        if "pas_veh" not in self.__dict__:
            self.pas_veh = v                                     # al cargar una partida, ya ibas así: no suena nada
        antes = self.pas_veh
        if v is not antes:
            self.pas_veh = v
            if not getattr(self, "transicion", None):
                gente = self._pas_viajan()
                for veh in (antes, v):
                    if veh is None:
                        continue
                    perros = [p for p in gente if p.tipo == "perro"]
                    otros = [p for p in gente if p.tipo != "perro"]
                    if otros:
                        self.pas_puertas(veh, len(otros))
                    if perros:
                        self.pas_puertas(veh, len(perros), quien="perro")
        cola = self.__dict__.get("pas_cola")
        while cola and cola[0]["t"] <= self.t:
            self._pas_sonar(cola.pop(0))

    # --------------------------------------------------- los que suben en tus trabajos y los de la red
    def pas_trabajo(self, v, tipo):
        """Un cliente sube o baja del taxi, un herido de la ambulancia, viajeros del autobús en una parada."""
        if tipo == "autobus" and v is not None and EL.puerta_autobus(self.cfg, v.modelo):
            self._pas_parada_autobus(v)
            return
        if v is None or not self.pas_activo():
            if tipo != "autobus":
                self.son("puerta_coche")                         # sin las puertas de los pasajeros, como antes
            return
        if tipo == "taxi":
            self.pas_puertas(v, 1, asientos=["detras_der"], retraso=0.2)
        elif tipo == "ambulancia":
            self.pas_puertas(v, 1, asientos=["atras"], retraso=0.2)
        elif tipo == "autobus":
            self.pas_puertas(v, max(1, AJ.entero("pasajeros_autobus")), asientos=["autobus"] * max(1, AJ.entero("pasajeros_autobus")), retraso=0.2, quien="autobus")
        else:
            self.pas_puertas(v, 1, retraso=0.2)

    def _pas_parada_autobus(self, v):
        """Una parada: se abre la puerta, bajan y suben los viajeros (con las puertas de los pasajeros) y se cierra."""
        self._pas_encolar(self.t + 0.2, v, "bus_abrir")
        if self.pas_activo():
            n = max(1, AJ.entero("pasajeros_autobus"))
            self.pas_puertas(v, n, asientos=["autobus"] * n, retraso=0.2, quien="autobus")
        fin = max(c["t"] for c in self.__dict__["pas_cola"])
        self._pas_encolar(fin + EL.AJ("puerta_cierra"), v, "bus_cerrar")

    def pas_remoto(self, de, sube=True):
        """Un amigo o un jugador sube a tu vehículo o se baja: su puerta, desde donde está él o desde el asiento de al lado."""
        v = self.j.veh
        if v is None:
            self.son("puerta_coche", vol=0.7)
            return
        if not self.pas_activo():
            self.son_puerta(v)                                   # sin las puertas de los pasajeros, como antes: una puerta sin más
            return
        r = getattr(self, "remotos", {}).get(de)
        asiento = "delante_der" if not getattr(self, "acompanante", None) else "detras_der"
        if r is not None and getattr(r, "x", None) is not None and not dos_ruedas(v.modelo):
            dx, dy = r.x - v.x, r.y - v.y                        # por el lado en que está
            der = dx * math.cos(math.radians(v.rumbo)) - dy * math.sin(math.radians(v.rumbo))
            asiento = ("delante_der" if not getattr(self, "acompanante", None) else "detras_der") if der >= 0 else "detras_izq"
        self.pas_puertas(v, 1, asientos=[asiento], retraso=0.3)
