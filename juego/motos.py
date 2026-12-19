"""Caerse de la moto y el casco (1.8.3).

- Caerse: al chocar en moto, bici, quad o scooter por encima de cierta velocidad, contra un vehículo o contra una pared,
  sales despedid[o|a] unos metros hacia delante, caes al suelo fuera del vehículo y pierdes salud según la velocidad. Con
  los atropellos realistas puestos, también puedes romperte algo o hacerte una herida, como en un atropello
  (vehiculos_calle.py). Se oye la caída, el vehículo se queda en el suelo, de lado y parado, y para volver a subir te
  acercas y lo levantas con la F. Igual si conduce el piloto del GPS. Se ajusta en Opciones, Movimiento y conducción
  («Caerse de la moto al chocar»): normal, que es lo de serie; leve (menos daño, sin lesiones y hace falta ir más rápido);
  realista (más daño y más lesiones, y basta con menos velocidad); o sin caída, y un choque en moto es como en un coche.
- Las motos nuevas de la 1.8.3 se venden siempre en las tiendas de motos; con la opción «Las motos nuevas por la calle»
  también circulan y aparecen aparcadas.
- El casco: se vende en las tiendas de motos (los concesionarios que tienen motos). Si lo tienes, te lo pones al subir a
  una moto, una bici, un quad o un scooter (se oye el cierre) y te lo quitas al bajar. Con él, la caída hace menos daño y
  es más difícil lesionarse. Sin casco, la primera vez que subes a una moto se te avisa.
- Las motos y los demás vehículos de dos ruedas se reconocen por su motor o por la marca «dos_ruedas» del modelo.

Los números y las frases están en data/datos/aliento_motos.json (sección caidas_moto), que un mod puede cambiar.
"""
from .i18n import tr
import math
import random

from .ajustes import Ajustes, quien_es
from . import vehiculos_calle, vehiculos_electricos

AJ = Ajustes("caidas_moto", {
    "vel_minima": 9, "dano_base": 12, "dano_ms": 2.6, "casco_pct": 45, "metros_despedido": 6, "lesion_vel": 12, "lesion_pct": 45,
    "casco_lesion_pct": 50, "leve_dano": 0.5, "leve_vel": 1.3, "realista_dano": 1.5, "realista_vel": 0.8, "realista_lesion": 1.4,
}, {
    "modelos_nuevos": ["moto_rayo", "chopper", "trail", "ciclomotor", "moto_electrica"],
    "clases": ["moto", "bici"],
    "excluidos": ["buggy"],
    "objeto_casco": ["casco_moto"],
    "frases_caida": [tr("¡Te caes de {vehiculo}! Sales despedid[o|a] y ruedas por el asfalto.")],
    "frases_casco": [tr("El casco se lleva el golpe en la cabeza.")],
    "frases_sin_casco": [tr("Sin casco, el golpe es mucho peor.")],
    "frases_tumbada": [tr("{Vehiculo} se queda en el suelo, de lado. Acércate y pulsa F para levantar {vehiculo} y volver a subir.")],
    "frases_levantar": [tr("Levantas {vehiculo} del suelo.")],
    "frases_ponerse_casco": [tr("Te pones el casco.")],
    "frases_aviso_casco": [tr("Vas sin casco: si te caes, te harás mucho más daño. Se venden en las tiendas de motos.")],
}, cero=("dano_base", "dano_ms", "casco_pct", "lesion_pct", "casco_lesion_pct", "metros_despedido"))

# Los motores de los vehículos de dos ruedas: no tienen puerta ni cabina ni cinturón
MOTORES_DOS_RUEDAS = ("motor_moto", "motor_bici", "motor_chopper", "motor_electrico")


def dos_ruedas(modelo):
    """¿Es una moto, una bici, un quad o un scooter? Porque el modelo lo dice, o por su motor, salvo que su clase de masa
    lo ponga con los coches o los pesados (el taxi eléctrico lleva el zumbido de la moto eléctrica y es un coche)."""
    modelo = modelo or {}
    if modelo.get("dos_ruedas"):
        return True
    if modelo.get("motor", "") not in MOTORES_DOS_RUEDAS:
        return False
    return not any(modelo.get("id") in c["modelos"] for c in vehiculos_calle.CLASES if c["id"] not in ("moto", "bici"))


def puede_caer(modelo):
    """Los que te tiran al suelo al chocar: los de las clases de masa de la lista (moto y bici), salvo los excluidos."""
    modelo = modelo or {}
    if modelo.get("barco") or modelo.get("vuela") or modelo.get("id") in AJ.lista("excluidos"):
        return False
    return vehiculos_calle.clase_de(modelo)["id"] in AJ.lista("clases") or dos_ruedas(modelo)


def id_casco():
    lista = AJ.lista("objeto_casco")
    return lista[0] if lista else "casco_moto"


def _frase(k, **kw):
    extra = {c[:1].upper() + c[1:]: (str(v)[:1].upper() + str(v)[1:]) for c, v in kw.items()}
    return quien_es(AJ.frase(k, **kw, **extra))


def vende_cascos(p, l):
    """Una tienda de motos: un concesionario que vende algún vehículo de dos ruedas."""
    if l is None or l.tipo != "concesionario":
        return False
    marcas = l.get("modelos")
    return any(dos_ruedas(mo) and mo.get("precio") and not mo.get("barco") and (not marcas or mo["id"] in marcas) for mo in p.datos["vehiculos"])


def objeto_casco(p):
    return next((o for o in p.datos.get("objetos", []) if o.get("id") == id_casco()), None)


def opcion_casco(p, l, Opcion):
    """La compra del casco en una tienda de motos, o None si aquí no se venden."""
    o = objeto_casco(p)
    if o is None or not vende_cascos(p, l):
        return None

    def comprar():
        if p.j.objetos.get(o["id"], 0) > 0:
            p.app.son("error")
            p.decir(tr("Ya tienes casco: te lo pones solo al subir a una moto."), True)
            return
        if p.pagar(int(o.get("precio", 0))):
            p.j.objetos[o["id"]] = 1
            p.son("casco_moto", cat="interfaz")
            p.decir(tr('Compras {nombre}. Te lo pones solo al subir a una moto, una bici, un quad o un scooter, y te protege si te caes.').format(nombre=o["nombre"].lower()), True)
    return Opcion(lambda: tr('{nombre}: {precio} euros').format(nombre=o["nombre"], precio=o.get("precio", 0)) + (tr(", ya lo tienes") if p.j.objetos.get(o["id"], 0) > 0 else ""),
                  comprar, ayuda=o.get("desc") or "")


class Motos:
    """Mixin de Partida."""

    def mt_en_calle(self, ident):
        """¿Puede salir este modelo en el tráfico o aparcado? Las motos nuevas y los eléctricos nuevos, solo con su opción."""
        return (self.cfg["motos_calle"] or ident not in AJ.lista("modelos_nuevos")) and vehiculos_electricos.en_calle(self, ident)

    def mt_tiene_casco(self):
        return self.j.objetos.get(id_casco(), 0) > 0

    def mt_al_subir(self, v, txt):
        """Al subir: si estaba en el suelo, lo levantas; en una moto, te pones el casco si lo tienes. Devuelve el texto."""
        antes = ""
        if getattr(v, "tumbada", False):
            v.tumbada = False
            self.son("levantarse", vol=0.8, tono=0.7)
            antes = _frase("frases_levantar", vehiculo=v.nombre) + " "
        self.mt_casco_puesto = False
        if not dos_ruedas(v.modelo) and not puede_caer(v.modelo):
            return antes + txt
        if self.mt_tiene_casco():
            self.mt_casco_puesto = True
            self.sis.peinado.al_subir_con_casco()               # al bajar, el pelo aplastado (peinado.py)
            self.son("casco_moto", vol=0.7)
            return antes + _frase("frases_ponerse_casco") + " " + txt
        if self.cfg["caidas_moto"] != "sin" and not getattr(self, "mt_avisado_casco", False):
            self.mt_avisado_casco = True
            return antes + txt + " " + _frase("frases_aviso_casco")
        return antes + txt

    def mt_al_bajar(self, v):
        if getattr(self, "mt_casco_puesto", False):
            self.mt_casco_puesto = False
            self.son("casco_moto", vol=0.45, tono=0.85)          # te lo quitas

    def mt_caida(self, v, imp):
        """Un choque en tu vehículo a imp metros por segundo. Si es de los que tiran al suelo y vas rápido, sales despedid[o|a].
        Devuelve True si te has caído (el daño al cuerpo ya está hecho)."""
        j = self.j
        nivel = self.cfg["caidas_moto"]
        f_dano = AJ(nivel + "_dano") if nivel in ("leve", "realista") else 1.0
        f_vel = AJ(nivel + "_vel") if nivel in ("leve", "realista") else 1.0
        minima = AJ("vel_minima") * f_vel
        if (v is None or j.veh is not v or nivel == "sin" or imp < minima or not puede_caer(v.modelo)
                or self.transicion or self.chofer_conduce() or getattr(v, "fase", None) not in (None, "tierra")):
            return False
        casco = self.mt_tiene_casco()
        rad = math.radians(v.rumbo)
        sx, sy = math.sin(rad), math.cos(rad)
        if v.vel < 0:
            sx, sy = -sx, -sy
        self.salir_vehiculo(forzado=True)
        self.pas_veh = None                                      # quien iba contigo cae también: sin puertas (pasajeros.py)
        self.mt_casco_puesto = False
        v.vel = 0.0
        v.tumbada = True
        v.en_marcha = False
        v.motor_apagado = True
        lejos = AJ("metros_despedido") * min(1.5, imp / 20.0) + 1.0
        x, y = v.x, v.y
        for k in range(int(lejos * 2), 0, -1):                   # despedid[o|a] hacia delante, hasta donde no haya pared
            px, py = v.x + sx * k * 0.5, v.y + sy * k * 0.5
            if self.mundo.transitable(px, py):
                x, y = px, py
                break
        if (x, y) == (v.x, v.y) or not self.mundo.transitable(x, y):
            x, y = self.mundo.punto_libre(v.x, v.y)
        j.x, j.y = x, y
        j.agachado = False
        self.son("caida_moto", xy=(v.x, v.y), ref=6, maxd=90, vol=1.0)
        self.app.vibrar(1.0, 1.0, 600)
        j.stats["caidas_moto"] = j.stats.get("caidas_moto", 0) + 1
        dano = (AJ("dano_base") + max(0.0, imp - minima) * AJ("dano_ms")) * f_dano
        if casco:
            dano *= max(0.0, 1.0 - AJ("casco_pct") / 100.0)
        texto = _frase("frases_caida", vehiculo=v.nombre) + " " + _frase("frases_casco" if casco else "frases_sin_casco")
        self.decir(texto, True)
        self.danar_jugador(dano, None)
        if self.transicion or j.salud <= 0:
            return True
        if self.cfg["atropellos_realistas"] and nivel != "leve" and imp >= AJ("lesion_vel") * f_vel:
            from . import vehiculos_calle as VC
            prob = AJ("lesion_pct") * ((1.0 - AJ("casco_lesion_pct") / 100.0) if casco else 1.0) * (AJ("realista_lesion") if nivel == "realista" else 1.0)
            if random.random() * 100 < prob:
                ops = [x for x in VC.LESIONES if x["fractura"] and x["peso"] > 0]
                if ops and random.random() < 0.6:
                    self.vc_lesionar(random.choices(ops, weights=[x["peso"] for x in ops])[0]["id"])
                elif VC.lesion("herida"):
                    self.vc_lesionar("herida")
        self.decir(_frase("frases_tumbada", vehiculo=v.nombre))
        return True
