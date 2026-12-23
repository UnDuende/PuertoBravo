"""Ayudas al volante de la 1.8.3: la conducción libre de oído, y un copiloto en las carreras y las persecuciones.

En conducción libre (F2), cada ayuda con su opción, para elegirlas sueltas:
- El carril (opción volante_carril: no, motor o tono): con motor, el sonido de tu motor se va hacia el borde del carril al
  que te acercas, a la derecha hacia el bordillo y a la izquierda hacia la línea del centro (del todo a la izquierda si
  invades el carril contrario); con tono, suena un toque desde ese lado, más seguido cuanto más te desvías.
- La cuenta atrás de los giros (opción volante_cuenta): antes de cada giro que pide el GPS, tres pitidos por el lado del
  giro; se gira tras el último.
- El tono de frenada (opción volante_frenada): un tono que sube y se repite más deprisa cuanto más hay que frenar antes de
  la curva del GPS o del semáforo en rojo que viene.
El copiloto (opción copiloto: no, poco, normal o mucho), en conducción asistida o libre, en las carreras y en las
persecuciones (te busca la policía, o persigues a alguien que huye), te canta las curvas que vienen por la ruta del GPS
(«derecha cerrada en cincuenta») y los peligros: un control o unos pinchos de la policía, un coche parado, el semáforo en
rojo o el final de la calle. Habla tu pareja o quien te acompaña si va contigo, si no alguien de tu banda que vaya en el
vehículo, con su nombre, y si no, un copiloto sin nombre. Con el piloto del GPS al volante no hace falta, y calla.

Los números y las frases están en data/datos/accesibilidad.json (secciones volante y copiloto).
"""
import math

from .i18n import tr
from .ajustes import Ajustes
from . import mundo as M

AJ = Ajustes("volante", {
    "carril_fuerza": 0.85, "carril_umbral": 0.35, "carril_cada_min": 0.18, "carril_cada_max": 0.9, "carril_vol": 0.45,
    "cuenta_separacion": 0.7, "cuenta_ultimo": 0.6, "cuenta_vel_min": 3, "cuenta_grados": 45, "cuenta_vol": 0.6,
    "frenada_umbral": 0.35, "frenada_cada_min": 0.12, "frenada_cada_max": 0.7, "frenada_curva_vel": 9, "frenada_metros": 120, "frenada_vol": 0.5,
}, {
    "frases_cuenta": [tr("Antes de cada giro del GPS suenan tres pitidos por el lado del giro: gira tras el último.")],
}, cero=())

AJC = Ajustes("copiloto", {
    "pausa": 2.0, "segundos_aviso": 4.0, "metros_min": 30, "metros_max": 160, "grados_suave": 30, "grados_normal": 55,
    "grados_cerrada": 100, "grados_horquilla": 150, "luego_metros": 50, "peligro_metros": 120,
}, {
    "nombres_lado": [tr("derecha"), tr("izquierda")],
    "nombre_generico": [tr("Copiloto")],
    "frases_suave": [tr("{lado} suave en {metros}")],
    "frases_normal": [tr("{lado} en {metros}"), tr("En {metros}, {lado}")],
    "frases_cerrada": [tr("{lado} cerrada en {metros}"), tr("Ojo, {lado} cerrada en {metros}")],
    "frases_horquilla": [tr("Media vuelta a la {lado} en {metros}")],
    "frases_luego": [tr("y luego {curva}")],
    "frases_control": [tr("Control de policía en {metros}")],
    "frases_pinchos": [tr("Pinchos en {metros}, por la {lado}")],
    "frases_parado": [tr("Coche parado delante, a {metros}")],
    "frases_rojo": [tr("Rojo en {metros}")],
    "frases_fin": [tr("Se acaba la calle en {metros}: gira")],
    "frases_empieza": [tr("{n} va de copiloto: te canta las curvas y los peligros.")],
})


def _dist_ruta(x, y, ruta, k):
    """Metros por la ruta desde (x, y) hasta su punto k."""
    d = math.hypot(ruta[0][0] - x, ruta[0][1] - y)
    for i in range(k):
        d += math.hypot(ruta[i + 1][0] - ruta[i][0], ruta[i + 1][1] - ruta[i][1])
    return d


def _redondo(d):
    return M.metros(max(10, int(round(d / 10.0)) * 10))


class Volante:
    """Mixin de Partida."""

    def _vol_libre_ok(self, v):
        return (v is not None and self.mundo.tipo != "mar" and not v.modelo.get("barco") and not v.modelo.get("vuela")
                and not getattr(v, "volando", False) and not self.chofer_conduce())

    def actualizar_volante(self, dt):
        v = self.j.veh
        libre = self._vol_libre_ok(v) and not self.modo_asistido()
        if libre and self.cfg["volante_carril"] != "no":
            self._vol_carril(v, dt)
        else:
            self._vol_pan(v, 0.0)
        if libre and self.cfg["volante_cuenta"]:
            self._vol_cuenta(v)
        if libre and self.cfg["volante_frenada"]:
            self._vol_frenada(v, dt)
        if self._vol_libre_ok(v):
            self._copiloto(v, dt)
        elif getattr(self, "_cop", None):
            self._cop = None

    # ------------------------------------------------------------------ el carril
    def vol_carril_desvio(self, v):
        """Cuánto te sales del centro de tu carril: 0 en el centro, 1 en el bordillo, -1 en la línea del centro y menos
        aún en el carril contrario. None si no vas por una calle (en un cruce, en diagonal, fuera de la calzada)."""
        m = self.mundo
        if m.superficie(v.x, v.y) != "calzada" or m.cruce(v.x, v.y, margen=M.CALZADA + 1):
            return None
        tipo, idx, _ = m.via_cercana(v.x, v.y)
        eje = 90.0 if tipo == "H" else 0.0
        desv = abs(M.norm180(v.rumbo - eje))
        if min(desv, 180 - desv) > 35:
            return None
        rad = math.radians(v.rumbo)
        sx, sy = math.sin(rad), math.cos(rad)
        if tipo == "H":
            r = (v.y - idx * M.B) * (-sx)
        else:
            r = (v.x - idx * M.B) * sy
        return (r - M.CARRIL) / M.CARRIL

    def _vol_pan(self, v, pan):
        c = getattr(v, "canal", None) if v is not None else None
        if c is None or c.xy is not None:
            return
        if pan == 0.0 and not getattr(self, "_vol_pan_puesto", False):
            return
        c.pan = pan
        self._vol_pan_puesto = pan != 0.0

    def _vol_carril(self, v, dt):
        off = self.vol_carril_desvio(v) if abs(v.vel) > 1.5 else None
        if self.cfg["volante_carril"] == "motor":
            self._vol_pan(v, 0.0 if off is None else max(-1.0, min(1.0, off * AJ("carril_fuerza"))))
            return
        self._vol_pan(v, 0.0)
        self._t_carril = getattr(self, "_t_carril", 0.0) - dt
        if off is None or abs(off) < AJ("carril_umbral") or self._t_carril > 0:
            return
        a, b = sorted((AJ("carril_cada_min"), AJ("carril_cada_max")))
        fuera = min(1.0, (abs(off) - AJ("carril_umbral")) / max(0.05, 1.0 - AJ("carril_umbral")))
        self._t_carril = b - (b - a) * fuera
        self.son("tono_carril", pan=max(-1.0, min(1.0, off)), vol=AJ("carril_vol"), tono=1.0 + 0.4 * fuera, cat="interfaz")

    # ------------------------------------------------------------------ la cuenta atrás de los giros
    def vol_giro_ruta(self, v):
        """El próximo giro de la ruta del GPS: (punto, grados del giro, metros) o None."""
        g = self.gps
        if not g or len(g.get("ruta") or []) < 2:
            return None
        p1, p2 = g["ruta"][0], g["ruta"][1]
        if len(g["ruta"]) == 2 and math.hypot(p2[0] - p1[0], p2[1] - p1[1]) < 15:
            return None                                          # lo siguiente es la puerta del destino, no un giro
        giro = M.norm180(M.rumbo_a(p2[0] - p1[0], p2[1] - p1[1]) - v.rumbo)
        return p1, giro, math.hypot(p1[0] - v.x, p1[1] - v.y)

    def _vol_cuenta(self, v):
        r = self.vol_giro_ruta(v)
        if r is None or abs(r[1]) < AJ("cuenta_grados") or v.vel < AJ("cuenta_vel_min"):
            return
        p1, giro, d = r
        clave = (int(p1[0]), int(p1[1]))
        c = getattr(self, "_cuenta", None)
        if c is None or c[0] != clave:
            c = self._cuenta = [clave, 0]
        if c[1] >= 3:
            return
        eta = d / max(0.1, v.vel)
        hecho = None
        while c[1] < 3 and eta <= AJ("cuenta_ultimo") + (2 - c[1]) * AJ("cuenta_separacion"):
            c[1] += 1
            hecho = c[1]
        if hecho is None:
            return
        if "cuenta_giro" not in self.j.recordado:
            self.j.recordado.append("cuenta_giro")
            self.decir(AJ.frase("frases_cuenta"), prioridad="urgente")
        lado = 0.7 if giro > 0 else -0.7
        self.son("tono_cuenta_giro", pan=lado, vol=AJ("cuenta_vol"), tono=1.5 if hecho == 3 else 1.0, cat="interfaz")

    # ------------------------------------------------------------------ el tono de frenada
    def _vol_semaforo_delante(self, v):
        """Metros hasta la línea de parada del semáforo en rojo de delante, o None."""
        m = self.mundo
        sentido = M.dir_de_rumbo(v.rumbo)
        if abs(M.norm180(v.rumbo - sentido * 90.0)) > 25:
            return None
        dx, dy = M.DIRS[sentido]
        a = v.y if dx == 0 else v.x
        s = dy if dx == 0 else dx
        idx = math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1
        if not (0 <= idx < (m.NY if dx == 0 else m.NX)):
            return None
        d = abs(idx * M.B - a)
        if dx == 0:
            verde = m.verde_vertical(m._idx(v.x, m.NX), idx, self.t)
        else:
            verde = not m.verde_vertical(idx, m._idx(v.y, m.NY), self.t)
        return None if verde or d < 8.5 else d - 8.5

    def vol_frenada(self, v):
        """Cuánto hay que frenar ahora para lo que viene: 0 nada; 1, todo lo que frena el vehículo; más, no da tiempo."""
        vel = max(0.0, v.vel)
        freno = max(1.0, float(v.modelo.get("freno", 8)))
        peor = 0.0
        r = self.vol_giro_ruta(v)
        if r is not None and abs(r[1]) >= 45 and r[2] <= AJ("frenada_metros"):
            obj = AJ("frenada_curva_vel")
            if vel > obj:
                peor = max(peor, (vel * vel - obj * obj) / (2.0 * max(1.0, r[2] - 6.0)) / freno)
        d = self._vol_semaforo_delante(v) if self.mundo.tipo != "mar" else None
        if d is not None and d <= AJ("frenada_metros") and vel > 1:
            peor = max(peor, vel * vel / (2.0 * max(1.0, d)) / freno)
        return peor

    def _vol_frenada(self, v, dt):
        self._t_frenada = getattr(self, "_t_frenada", 0.0) - dt
        if self._t_frenada > 0:
            return
        f = self.vol_frenada(v)
        if f < AJ("frenada_umbral"):
            self._t_frenada = 0.1
            return
        a, b = sorted((AJ("frenada_cada_min"), AJ("frenada_cada_max")))
        x = min(1.0, (f - AJ("frenada_umbral")) / max(0.05, 1.0 - AJ("frenada_umbral")))
        self._t_frenada = b - (b - a) * x
        self.son("tono_frenada", vol=AJ("frenada_vol"), tono=0.8 + 1.2 * x, cat="interfaz")

    # ------------------------------------------------------------------ el copiloto
    def copiloto_activo(self):
        if self.cfg["copiloto"] == "no" or not self.j.veh or self.piloto_completo():
            return False
        return self.piloto_en_carrera() or self.j.estrellas > 0 or self._vol_persigues()

    def _vol_persigues(self):
        from .entidades import Vehiculo
        g = self.gps
        s = g.get("sigue") if g else None
        if isinstance(s, Vehiculo) and getattr(s, "ia", None) == "huida":
            return True
        x, y = self.pos()
        return any(o.ia == "huida" and not o.muerto and o.dist(x, y) < 200 for o in self.vehiculos)

    def copiloto_nombre(self):
        """Quién canta: tu pareja o quien te acompaña, alguien de tu banda que va contigo, o un copiloto sin nombre."""
        try:
            from . import foro_183c
            _, n = foro_183c._con_quien(self)
            if n:
                return n
            va = foro_183c.aliados_contigo(self)
            if va and getattr(va[0], "nombre", ""):
                return va[0].nombre
        except Exception:
            pass
        return AJC.frase("nombre_generico") or tr("Copiloto")

    def _cop_lado(self, grados):
        lados = AJC.lista("nombres_lado")
        der, izq = (lados + [tr("derecha"), tr("izquierda")])[:2] if len(lados) < 2 else lados[:2]
        return der if grados > 0 else izq

    def copiloto_curvas(self, v):
        """Las curvas que vienen por la ruta del GPS: [(clave, grados, metros)], de la más cercana a la más lejana."""
        g = self.gps
        ruta = (g or {}).get("ruta") or []
        out = []
        ant, rumbo = (v.x, v.y), v.rumbo
        for k in range(len(ruta) - 1):
            p1, p2 = ruta[k], ruta[k + 1]
            if math.hypot(p1[0] - ant[0], p1[1] - ant[1]) > 4:
                rumbo = M.rumbo_a(p1[0] - ant[0], p1[1] - ant[1])
            giro = M.norm180(M.rumbo_a(p2[0] - p1[0], p2[1] - p1[1]) - rumbo)
            d = _dist_ruta(v.x, v.y, ruta, k)
            if d > AJC("metros_max") + AJC("luego_metros"):
                break
            if abs(giro) >= AJC("grados_suave") and not (k == len(ruta) - 2 and math.hypot(p2[0] - p1[0], p2[1] - p1[1]) < 15):
                out.append(((int(p1[0]), int(p1[1])), giro, d))
            ant = p1
        return out

    def _cop_curva_txt(self, giro, d):
        a = abs(giro)
        lado = self._cop_lado(giro)
        clave = ("frases_horquilla" if a >= AJC("grados_horquilla") else "frases_cerrada" if a >= AJC("grados_cerrada")
                 else "frases_normal" if a >= AJC("grados_normal") else "frases_suave")
        t = AJC.frase(clave, lado=lado, metros=_redondo(d))
        return t[:1].upper() + t[1:]

    def _cop_decir(self, texto):
        c = self._cop
        if not c["presentado"]:
            c["presentado"] = True
            if c["nombre"] != (AJC.frase("nombre_generico") or tr("Copiloto")):
                self.decir(AJC.frase("frases_empieza", n=c["nombre"]), prioridad="secundario")
        c["t"] = self.t
        self.decir(f"{c['nombre']}: {texto}", prioridad="urgente")

    def _copiloto(self, v, dt):
        if not self.copiloto_activo():
            self._cop = None
            return
        c = getattr(self, "_cop", None)
        if c is None:
            c = self._cop = {"dichos": set(), "t": -99.0, "presentado": False, "nombre": self.copiloto_nombre()}
        if self.t - c["t"] < AJC("pausa"):
            return
        grado = self.cfg["copiloto"]
        vel = max(0.0, v.vel)
        alcance = max(AJC("metros_min"), min(AJC("metros_max"), vel * AJC("segundos_aviso")))
        # los peligros primero
        for clave, texto in self._cop_peligros(v, grado):
            if clave not in c["dichos"]:
                c["dichos"].add(clave)
                self._cop_decir(texto)
                return
        minimo = {"poco": AJC("grados_cerrada"), "normal": AJC("grados_normal")}.get(grado, AJC("grados_suave"))
        curvas = [x for x in self.copiloto_curvas(v) if abs(x[1]) >= minimo]
        if not curvas:
            return
        clave, giro, d = curvas[0]
        if ("curva", clave) in c["dichos"] or d > alcance or d < 8:
            return
        c["dichos"].add(("curva", clave))
        texto = self._cop_curva_txt(giro, d)
        if grado != "poco" and len(curvas) > 1 and curvas[1][2] - d <= AJC("luego_metros"):
            c["dichos"].add(("curva", curvas[1][0]))
            sig = self._cop_curva_txt(curvas[1][1], curvas[1][2] - d)
            texto += ", " + AJC.frase("frases_luego", curva=sig[:1].lower() + sig[1:])
        self._cop_decir(texto + ".")

    def _cop_peligros(self, v, grado):
        """Los peligros de delante: [(clave, frase)]."""
        out = []
        lejos = AJC("peligro_metros")
        rad = math.radians(v.rumbo)
        sx, sy = math.sin(rad), math.cos(rad)

        def delante(x, y):
            a = (x - v.x) * sx + (y - v.y) * sy
            lat = (x - v.x) * sy - (y - v.y) * sx
            return a, lat
        ctrl = getattr(self, "pol_control", None)
        if isinstance(ctrl, dict) and not ctrl.get("roto"):
            a, lat = delante(ctrl["x"], ctrl["y"])
            if 10 < a < lejos and abs(lat) < 12:
                out.append((("control", int(ctrl["x"]), int(ctrl["y"])), AJC.frase("frases_control", metros=_redondo(a))))
        pin = getattr(self, "pol_pinchos", None)
        if isinstance(pin, dict):
            a, lat = delante(pin["x"], pin["y"])
            if 10 < a < lejos and abs(lat) < 12:
                out.append((("pinchos", int(pin["x"]), int(pin["y"])), AJC.frase("frases_pinchos", metros=_redondo(a), lado=self._cop_lado(lat))))
        if grado != "poco":
            for o in self.vehiculos:
                if o is v or o.muerto or abs(o.vel) > 1.0 or getattr(o, "volando", False) or o.ia in (None, "aparcado"):
                    continue
                a, lat = delante(o.x, o.y)
                if 15 < a < min(lejos, 70) and abs(lat) < 2.6:
                    out.append((("parado", id(o)), AJC.frase("frases_parado", metros=_redondo(a))))
                    break
        if grado == "mucho" and not self.cfg["semaforos_coche"]:
            d = self._vol_semaforo_delante(v)
            if d is not None and 12 < d < lejos:
                out.append((("rojo", int(v.x // M.B), int(v.y // M.B), int(self.t // 14)), AJC.frase("frases_rojo", metros=_redondo(d))))
        if self.mundo.tipo != "mar" and not self.gps:
            m = self.mundo
            sentido = M.dir_de_rumbo(v.rumbo)
            if abs(M.norm180(v.rumbo - sentido * 90.0)) <= 25:
                dx, dy = M.DIRS[sentido]
                a = v.y if dx == 0 else v.x
                s = dy if dx == 0 else dx
                idx = math.floor(a / M.B) + 1 if s > 0 else math.ceil(a / M.B) - 1
                tope = m.NY if dx == 0 else m.NX
                d = abs(idx * M.B - a)
                if 0 <= idx < tope and 15 < d < lejos:
                    i, jj = (m._idx(v.x, m.NX), idx) if dx == 0 else (idx, m._idx(v.y, m.NY))
                    if not m.dir_valida(i, jj, sentido):
                        out.append((("fin", i, jj, sentido), AJC.frase("frases_fin", metros=_redondo(d))))
        return out
