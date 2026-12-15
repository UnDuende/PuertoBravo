"""La vigilancia de fondo (1.8.3). Opción «Vigilancia de fondo» (Opciones, La calle: gente, policía y bandas): no,
suave, normal (lo de serie) o fuerte.

Es distinta del nivel de búsqueda: va de 0 a 100 y mide cuánto se fija en ti la policía aunque no te busque. Sube si
mueves mucha mercancía (la reventa y los encargos de suministro), con los delitos que nadie ve, con los sucesos graves
(cada uno con lo suyo en los datos) y con las pruebas que encuentra la policía cuando no hay juicio. Con ella alta
pasan más patrullas por donde andas (se oyen sirenas a lo lejos) y, más alta aún, aparece un coche camuflado aparcado
cerca, con el motor al ralentí, que sale en el radar del Tabulador: lo que hagas delante de él lo ve la policía. Baja
cada medianoche, y más si ese día no has hecho nada; o sobornando a quien hay que sobornar, desde el móvil. La V dice
cómo está, con palabras, cuando se fijan en ti. En un servidor en línea solo funciona si el servidor reparte la
capacidad de delitos.

Los números y las frases están en data/datos/crimen_memoria.json (sección vigilancia_fondo).
"""
from .i18n import tr
import math
import random

from .ajustes import Ajustes, quien_es
from .crimen_memoria import activo_aqui

AJ = Ajustes("vigilancia_fondo", {
    "suave": 0.5, "fuerte": 1.6, "sin_testigos": 2.0, "mercancia": 0.4, "baja_dia": 6, "baja_quieto": 15,
    "soborno_euros": 600, "soborno_baja": 35, "soborno_ok": 80, "umbral_mostrar": 10, "umbral_patrullas": 40, "umbral_camuflado": 65,
    "sirena_cada_min": 60, "sirena_cada_max": 150, "camuflado_cada": 120, "camuflado_prob": 35, "camuflado_min": 35, "camuflado_max": 70,
    "camuflado_ve": 60, "camuflado_dura": 300, "camuflado_agentes": 2,
}, {
    "niveles": [tr("La policía no se fija en ti."), tr("Hay quien empieza a fijarse en ti."), tr("La policía te tiene vist[o|a]: pasan más patrullas por donde andas."),
                tr("Te vigilan de cerca: hay coches camuflados siguiéndote los pasos.")],
    "modelos_camuflado": ["sedan", "utilitario"],
    "nombre_camuflado": [tr("Coche camuflado de la policía, con el motor al ralentí")],
    "nombre_paisano": [tr("Agente de paisano")],
    "frases_sube": [tr("Notas que te miran más de la cuenta: {nivel}")],
    "frases_camuflado": [tr("Hay un coche aparcado con el motor al ralentí y dos personas dentro que no se bajan. Huele a policía.")],
    "frases_camuflado_forcejeo": [tr("Al tocar la puerta del coche camuflado, los dos ocupantes se bajan con la placa en alto: «¡Policía! Aparta las manos de ese coche.»")],
    "frases_soborno_ok": [tr("El sobre llega a quien tiene que llegar. Durante un tiempo, miran a otro lado.")],
    "frases_soborno_no": [tr("Nadie quiere tu dinero: se lo guardan, y se fijan en ti todavía más.")],
}, cero=("sin_testigos", "mercancia", "baja_dia", "baja_quieto", "soborno_baja", "camuflado_prob"))

NIVELES = ("no", "suave", "normal", "fuerte")


def nivel(p):
    n = p.cfg["vigilancia_fondo"]
    return "no" if not activo_aqui(p) or n not in NIVELES else n


class Vigilancia:
    """Mixin de Partida."""

    def vg_valor(self):
        return float(self.cm().get("vigilancia", 0.0)) if nivel(self) != "no" else 0.0

    def vg_tramo(self, v=None):
        v = self.vg_valor() if v is None else v
        n = len(AJ.lista("niveles")) or 1
        if v >= AJ("umbral_camuflado"):
            return n - 1
        if v >= AJ("umbral_patrullas"):
            return min(n - 1, 2)
        if v >= AJ("umbral_mostrar"):
            return min(n - 1, 1)
        return 0

    def vg_subir(self, n):
        nv = nivel(self)
        if nv == "no" or n <= 0:
            return
        f = AJ(nv) if nv in ("suave", "fuerte") else 1.0
        d = self.cm()
        antes = self.vg_tramo()
        d["vigilancia"] = max(0.0, min(100.0, float(d.get("vigilancia", 0.0)) + n * f))
        ahora = self.vg_tramo()
        if ahora > antes:
            self.decir(quien_es(AJ.frase("frases_sube", nivel=AJ.lista("niveles")[ahora])))

    def vg_bajar(self, n):
        d = self.cm()
        d["vigilancia"] = max(0.0, float(d.get("vigilancia", 0.0)) - n)

    def vg_sin_testigos(self, puntos):
        """combate.delito: un delito que nadie ha visto. No sube la búsqueda, pero la policía acaba atando cabos."""
        if nivel(self) == "no":
            return
        dd = self.cm()["delitos_dia"]
        dd[str(self.dia)] = int(dd.get(str(self.dia), 0)) + 1
        self.vg_subir(AJ("sin_testigos") * max(0.0, puntos))

    def vg_mercancia(self, unidades):
        self.vg_subir(AJ("mercancia") * max(0, unidades))

    def vg_estado_txt(self):
        """Para la V: cómo te vigilan, con palabras, si se fijan en ti."""
        if nivel(self) == "no" or self.vg_valor() < AJ("umbral_mostrar"):
            return ""
        return " " + quien_es(AJ.lista("niveles")[self.vg_tramo()])

    # ------------------------------------------------------------------ el coche camuflado
    def vg_camuflado(self):
        v = getattr(self, "_vg_coche", None)
        if v is not None and (v.muerto or v not in self.vehiculos or v is self.j.veh or getattr(v, "propio", False) or v.tag != "camuflado"):
            self._vg_coche = v = None
        return v

    def vg_te_ve(self, x, y):
        """¿Hay un coche camuflado lo bastante cerca para verte? Cuenta como un agente."""
        v = self.vg_camuflado()
        return v is not None and v.dist(x, y) <= AJ("camuflado_ve")

    def _vg_soltar(self, v):
        """El coche camuflado deja de estarlo: se bajan los ocupantes, lo abandonas o te lo llevas tú."""
        if v is None:
            return
        v.callar()
        v.ocupado = False
        if v.tag == "camuflado":
            v.tag = None
        v.nombre = v.modelo["nombre"]
        if getattr(self, "_vg_coche", None) is v:
            self._vg_coche = None

    def _vg_quitar(self):
        v = self.vg_camuflado()
        if v is not None:
            self._vg_soltar(v)
            if v in self.vehiculos and v is not self.j.veh and not getattr(v, "propio", False):
                self.vehiculos.remove(v)
        self._vg_coche = None

    def _vg_poner(self):
        ids = [m for m in AJ.lista("modelos_camuflado") if m in self.modelos]
        if not ids:
            return None
        x, y = self.pos()
        for _ in range(20):
            ang = random.uniform(0, 2 * math.pi)
            r = random.uniform(*sorted((AJ("camuflado_min"), AJ("camuflado_max"))))
            cx, cy = x + math.sin(ang) * r, y + math.cos(ang) * r
            if self.mundo.superficie(cx, cy) == "calzada":
                break
        else:
            return None
        v = self.crear_vehiculo(random.choice(ids), cx, cy, random.randint(0, 3), ia="aparcado", nombre=AJ.frase("nombre_camuflado"), tag="camuflado")
        v.cerrado = True
        v.ocupado = True                                 # los dos ocupantes que dice la frase están dentro de verdad
        v.canal = self.son("motor_ralenti", bucle=True, xy=(cx, cy), ref=4, maxd=45, vol=0.6)
        self._vg_coche = v
        self._vg_hasta = self.t + AJ("camuflado_dura")
        self.decir(AJ.frase("frases_camuflado"))
        return v

    def vg_forcejeo_camuflado(self, v):
        """Intentas abrir el coche camuflado: sus ocupantes se bajan, dejan de vigilar y te encaran. Devuelve True si era el coche."""
        if self.vg_camuflado() is not v:
            return False
        self._vg_soltar(v)
        from . import gente as G
        from .entidades import Persona
        e = G.agentes_nivel(1)
        n = max(1, AJ.entero("camuflado_agentes"))
        for k in range(n):
            x, y = self.mundo.punto_libre(v.x + (1.8 if k % 2 else -1.8) + random.uniform(-.5, .5), v.y + 1.4 + random.uniform(-.5, .5))
            f = G.enemigo({"clase": e["clase"]}) if k and e["clase"] else e
            p = G.vestir(Persona("policia", x, y, AJ.frase("nombre_paisano")), f)
            p.hostil, p.estado, p.t_disparo = True, "ataca", random.uniform(0.5, 1.1)
            self.personas.append(p)
        self.son("puerta_coche", xy=(v.x, v.y))
        self.decir(AJ.frase("frases_camuflado_forcejeo"))
        self.delito(4, tr("forzar un coche de paisano"), siempre=True)
        return True

    def vg_revisar(self):
        nv = nivel(self)
        if nv == "no" or self.mundo.tipo not in ("ciudad", "pueblo") or self.transicion:
            self._vg_quitar()
            return
        v = self.vg_valor()
        cam = self.vg_camuflado()
        if cam is not None:
            if cam.canal is not None:
                cam.canal.mover(cam.x, cam.y)
            if self.t >= getattr(self, "_vg_hasta", 0) or v < AJ("umbral_camuflado") or cam.dist(*self.pos()) > 150:
                self._vg_quitar()
        if v < AJ("umbral_patrullas") or self.j.estrellas or self.mision:
            return
        if self.t >= getattr(self, "_vg_t_sirena", 0.0):                # una patrulla que pasa cerca: la sirena, a lo lejos
            self._vg_t_sirena = self.t + random.uniform(*sorted((AJ("sirena_cada_min"), AJ("sirena_cada_max"))))
            if getattr(self, "_vg_sirena_hecha", False):
                x, y = self.pos()
                ang = random.uniform(0, 2 * math.pi)
                self.son("sirena_lejana", xy=(x + math.sin(ang) * 120, y + math.cos(ang) * 120), ref=40, maxd=300, vol=0.6)
            self._vg_sirena_hecha = True
        if v >= AJ("umbral_camuflado") and cam is None and self.t >= getattr(self, "_vg_t_cam", 0.0):
            self._vg_t_cam = self.t + AJ("camuflado_cada")
            if random.random() * 100 < AJ("camuflado_prob"):
                self._vg_poner()

    # ------------------------------------------------------------------ baja
    def dia_vigilancia(self):
        if nivel(self) == "no":
            return
        d = self.cm()
        ayer = str(self.dia - 1)
        quieto = int(d["delitos_dia"].get(ayer, 0)) == 0 and int(d["delitos_dia"].get(str(self.dia), 0)) == 0
        self.vg_bajar(AJ("baja_quieto") if quieto else AJ("baja_dia"))

    def vg_sobornar(self):
        if not self.pagar(AJ.entero("soborno_euros")):
            return False
        if random.random() * 100 < AJ("soborno_ok"):
            self.vg_bajar(AJ("soborno_baja"))
            self.son("trato", cat="interfaz", vol=0.6)
            self.decir(AJ.frase("frases_soborno_ok"), True)
            return True
        self.vg_subir(AJ("soborno_baja") / 3)
        self.decir(AJ.frase("frases_soborno_no"), True)
        return False
