"""Orientación de la 1.8.3: lo que faltaba para orientarse de oído.

- La baliza que se afina al quedar de frente (opción baliza_frente): cuando el punto al que te lleva la baliza del GPS
  (F4) queda delante de ti, dentro de un ángulo de los datos, suena además un segundo tono limpio. Basta con girar hasta
  oírlo. Delante es hacia donde miras a pie, o hacia donde va el morro al volante.
- Lo que tienes a los cuatro lados (Mayúsculas K, o el menú de acciones con el mando; opción cuatro_lados): lo más
  importante delante, a la derecha, detrás y a la izquierda, con su distancia, y cada aviso con un toque desde su lado.
  Lo más importante sale de unos pesos de los datos (un enemigo pesa más que un portal) y de lo cerca que está.
- Cuánto has explorado de cada barrio (opción exploracion): el juego recuerda los tramos de calle que has pisado, a pie
  o al volante (j.explorado), y en el móvil, Exploración, dice el porcentaje de cada barrio y el tramo sin visitar más
  cercano, que se marca en el GPS. Al recorrer entero un barrio, con premio, te llevas un dinero de los datos y suena;
  y hay dos logros. En un servidor en línea se cuenta, pero no hay premio en dinero.
- Protector de bordes (opción protector_bordes: no, avisar o impedir): avisa con su sonido y una vibración al acercarte
  al borde del muelle o a la orilla (donde se acaba la localidad y empieza el agua), a la vía del tren y al borde del
  andén, y al tranvía que viene. Con impedir no te deja caer al agua andando ni meterte en la vía con el tren encima,
  salvo que insistas: empujar varias veces seguidas hacia allí. Caer al agua te lleva al mar, nadando, cerca del muelle.
- El botín suena (opción botin_suena: no, todo, solo dinero, solo armas y munición): lo que sueltan los enemigos suena
  desde donde está, con un timbre para cada tipo.
- Varias balizas a la vez (opción balizas_varias, de serie no; y baliza_casa, baliza_marcador y baliza_companero): además
  del GPS, que sigue teniendo un solo destino, suenan con timbres distintos tu casa de esta localidad, el marcador que
  elijas como baliza en Marcadores personales y quien va contigo (tu acompañante, los tuyos que esperan o un amigo en línea).

Todos los números, listas y frases están en data/datos/accesibilidad.json (secciones orientacion, exploracion y bordes),
y se cambian con el editor de mods.
"""
import math
import random

import pygame

from .i18n import tr
from .ajustes import Ajustes
from . import mundo as M, salida_agua

AJ = Ajustes("orientacion", {
    "frente_grados": 20, "frente_retraso": 0.14, "frente_vol": 0.7,
    "lados_radio": 90, "lados_pausa": 1.1, "lados_escala": 25,
    "peso_hostil": 6, "peso_mision": 5, "peso_destino": 4, "peso_tu_vehiculo": 3, "peso_aliado": 3, "peso_marcador": 2.5,
    "peso_lugar": 2, "peso_objeto": 2, "peso_persona": 1, "peso_vehiculo": 1,
    "balizas_intervalo_min": 0.9, "balizas_intervalo_max": 2.8, "balizas_metros_min": 12, "balizas_metros_max": 1500, "balizas_vol": 0.6,
    "botin_vol": 0.8,
}, {
    "nombres_lados": [tr("Delante"), tr("A la derecha"), tr("Detrás"), tr("A la izquierda")],
    "frases_lado": [tr("{lado}: {que}, a {metros}.")],
    "frases_lado_nada": [tr("{lado}: nada cerca.")],
    "frases_balizas": [tr("Varias balizas: además del GPS suenan tu casa, tu marcador elegido y quien va contigo, cada uno con su timbre.")],
}, cero=("peso_hostil", "peso_mision", "peso_destino", "peso_tu_vehiculo", "peso_aliado", "peso_marcador", "peso_lugar", "peso_objeto",
         "peso_persona", "peso_vehiculo", "frente_retraso"))

AJX = Ajustes("exploracion", {
    "cada": 0.4, "premio_min": 50, "premio_max": 200, "barrios_cartografo": 8, "toque_vol": 0.3,
}, {
    "frases_barrio": [tr("Has recorrido entero {barrio}: no te queda ni una calle por pisar."),
                      tr("{barrio}, de punta a punta: ya conoces todas sus calles.")],
    "frases_premio": [tr("Por conocerte el barrio como la palma de la mano, te llevas {euros} euros."),
                      tr("Te ganas {euros} euros por patearte el barrio entero.")],
    "frases_sin_visitar": [tr("Hay un tramo sin visitar {direccion}: {via}, entre {a} y {b}, a {metros}.")],
    "frases_todo_visto": [tr("Te has recorrido entera {localidad}: no te queda ninguna calle sin pisar.")],
    "frases_servidor": [tr("En un servidor en línea se cuenta lo que exploras, pero los barrios recorridos no dan dinero.")],
}, cero=("premio_min", "premio_max", "toque_vol"))

AJB = Ajustes("bordes", {
    "metros_agua": 6, "metros_via": 3, "insistir_veces": 3, "insistir_segundos": 5, "aviso_cada": 5, "metros_estacion": 30,
    "tren_metros": 200, "tranvia_metros": 35, "nado_metros": 20, "vibrar": 1,
}, {
    "bloques_agua": ["muelle", "arena"],
    "tipos_anden": ["estacion", "tranvia"],
    "frases_muelle": [tr("Cuidado: el borde del muelle, a {metros}. Más allá, el agua.")],
    "frases_orilla": [tr("Cuidado: la orilla, a {metros}. Más allá, el agua.")],
    "frases_impedir": [tr("No te dejo caer: el agua está ahí mismo. Si de verdad quieres tirarte, empuja hacia ella {n} veces seguidas.")],
    "frases_caer": [tr("Te caes al agua. ¡Está fría! Nada hasta el muelle para salir: {situar}."),
                    tr("Das un paso de más y caes al agua. Nada hasta el muelle para salir: {situar}.")],
    "frases_via": [tr("Cuidado: la vía del tren, a {metros}.")],
    "frases_anden": [tr("Borde del andén: la vía, a {metros}.")],
    "frases_tranvia": [tr("Cuidado: viene el tranvía por la vía de delante.")],
    "frases_tren_viene": [tr("¡Viene el tren! Espera en la acera a que pase. Si de verdad quieres cruzar, empuja {n} veces seguidas.")],
    "frases_cruzas": [tr("Cruzas la vía por tu cuenta.")],
}, cero=("vibrar",))

LADOS = (0, 90, 180, 270)
SONIDO_BOTIN = {"dinero": "loc_botin_dinero", "valor": "loc_botin_dinero", "arma": "loc_botin_arma", "municion": "loc_botin_municion"}
FILTRO_BOTIN = {"todo": ("dinero", "valor", "arma", "municion"), "dinero": ("dinero", "valor"), "armas": ("arma", "municion"), "no": ()}
FLECHAS = (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT)


def configurar(datos):
    """Los ajustes van solos (Ajustes); aquí no hay tablas propias."""


def tramos(mundo):
    """Todos los tramos de calle de una localidad: {clave: (tipo, idx, seg, (x, y) del medio)}. Se guarda en el mundo."""
    t = getattr(mundo, "_tramos_expl", None)
    if t is not None:
        return t
    t = {}
    if mundo.tipo not in ("mar", "recinto"):
        for j in range(mundo.NY):
            for i in range(mundo.NX - 1):
                t[f"H,{j},{i}"] = ("H", j, i, ((i + 0.5) * M.B, j * M.B))
        for i in range(mundo.NX):
            for j in range(mundo.NY - 1):
                t[f"V,{i},{j}"] = ("V", i, j, (i * M.B, (j + 0.5) * M.B))
    mundo._tramos_expl = t
    return t


def barrio_de_tramo(mundo, tramo):
    tipo, idx, seg, (x, y) = tramo
    # el medio del tramo está en el eje: se mira un poco hacia dentro de la manzana de arriba o de la derecha
    return mundo.barrio(x + (0.0 if tipo == "H" else 1.0), y + (1.0 if tipo == "H" else 0.0))


class Orientacion:
    """Mixin de Partida."""

    # ------------------------------------------------------------------ comunes
    def _or_cara(self):
        """Hacia dónde miras de verdad: el morro al volante, y a pie hacia donde caminas o te giraste."""
        return self.j.veh.rumbo if self.j.veh else self.j.rumbo

    def _or_cola(self):
        c = getattr(self, "_or_cola_", None)
        if c is None:
            c = self._or_cola_ = []
        return c

    def actualizar_orientacion(self, dt):
        """Cada fotograma: lo que suena con retraso, las pulsaciones para insistir, la exploración y las demás balizas."""
        for e in list(self._or_cola()):
            if self.t >= e[0]:
                self._or_cola().remove(e)
                e[1]()
        teclas = self.app.teclas
        antes = getattr(self, "_or_flechas", frozenset())
        ahora = frozenset(k for k in FLECHAS if k in teclas)
        if ahora - antes:
            self._or_pulsos = getattr(self, "_or_pulsos", 0) + 1         # una flecha que se pulsa de nuevo: para insistir ante un borde
        self._or_flechas = ahora
        self._expl_paso(dt)
        self._balizas_paso(dt)

    # ------------------------------------------------------------------ 1. la baliza que se afina
    def baliza_afinar(self, bx, by):
        """La baliza del GPS acaba de sonar hacia (bx, by): si queda de frente, un segundo tono limpio."""
        if not self.cfg["baliza_frente"]:
            return False
        x, y = self.pos()
        if math.hypot(bx - x, by - y) < 1.0:
            return False
        if abs(M.norm180(M.rumbo_a(bx - x, by - y) - self._or_cara())) > AJ("frente_grados"):
            return False
        xy = (bx, by)
        self._or_cola().append((self.t + AJ("frente_retraso"),
                                lambda: self.son("baliza_frente", xy=xy, ref=8, maxd=70, vol=AJ("frente_vol"), cat="interfaz")))
        return True

    # ------------------------------------------------------------------ 2. los cuatro lados
    def _lados_candidatos(self):
        """Lo que puede salir en los cuatro lados: (peso, nombre, x, y, sonido)."""
        x, y = self.pos()
        radio = AJ("lados_radio")
        j = self.j
        out = []
        g = self.gps
        if g and g.get("dest") and math.hypot(g["dest"][0] - x, g["dest"][1] - y) <= radio * 2:
            out.append((AJ("peso_destino"), tr("tu destino, {n}").format(n=g["nombre"]), g["dest"][0], g["dest"][1], "baliza_destino"))
        for l in self.mundo.lugares.values():
            if math.hypot(l.x - x, l.y - y) <= radio:
                out.append((AJ("peso_lugar"), l.nombre, l.x, l.y, "radar"))
        for p in self.personas:
            if p.muerto or p.dist(x, y) > radio * 0.7:
                continue
            if p.hostil:
                peso, nom = AJ("peso_hostil"), p.nombre + tr(", hostil")
            elif p.tipo in ("aliado", "perro"):
                peso, nom = AJ("peso_aliado"), p.nombre
            elif getattr(p, "tag", None):
                peso, nom = AJ("peso_mision"), p.nombre
            else:
                peso, nom = AJ("peso_persona"), p.nombre
            out.append((peso, nom, p.x, p.y, "radar"))
        mio = getattr(self, "ultimo_veh", None)
        for v in self.vehiculos:
            if v is j.veh or v.muerto or v.dist(x, y) > radio * 0.7:
                continue
            if v is mio or (hasattr(self, "es_mio") and self.es_mio(v)):
                peso, nom = AJ("peso_tu_vehiculo"), tr("tu vehículo, {n}").format(n=v.nombre)
            elif v.hostil or v.tag == "objetivo":
                peso, nom = AJ("peso_mision"), v.nombre
            else:
                peso, nom = AJ("peso_vehiculo"), v.nombre
            out.append((peso, nom, v.x, v.y, "radar"))
        for o in self.objetos:
            if o.dist(x, y) <= radio * 0.7:
                out.append((AJ("peso_mision") if o.tipo == "mision" else AJ("peso_objeto"), o.nombre, o.x, o.y, "radar"))
        for mk in self.marc_aqui(radio):
            out.append((AJ("peso_marcador"), mk.nombre, mk.x, mk.y, "marcador_radar"))
        return [c for c in out if c[0] > 0]

    def cuatro_lados_datos(self):
        """Lo más importante de cada lado: [(nombre del lado, rumbo, candidato o None)], delante, derecha, detrás, izquierda."""
        x, y = self.pos()
        cara = self._or_cara()
        escala = max(1.0, AJ("lados_escala"))
        nombres = AJ.lista("nombres_lados")[:4]
        if len(nombres) < 4:                                     # unos datos con menos de cuatro: los que falten, los de serie
            nombres = nombres + [tr("Delante"), tr("A la derecha"), tr("Detrás"), tr("A la izquierda")][len(nombres):]
        mejor = [None, None, None, None]
        for c in self._lados_candidatos():
            peso, _, cx, cy, _ = c
            d = math.hypot(cx - x, cy - y)
            if d < 1.0:
                continue
            rel = M.norm180(M.rumbo_a(cx - x, cy - y) - cara) % 360
            k = int(((rel + 45) % 360) // 90)
            valor = peso / (1.0 + d / escala)
            if mejor[k] is None or valor > mejor[k][0]:
                mejor[k] = (valor, c, d)
        return [(nombres[k], (cara + LADOS[k]) % 360, mejor[k]) for k in range(4)]

    def cuatro_lados(self):
        """Mayúsculas K: lo más importante delante, a la derecha, detrás y a la izquierda, cada uno desde su lado."""
        x, y = self.pos()
        datos = self.cuatro_lados_datos()
        de_golpe = self.cfg["cuatro_lados"] == "de_golpe"
        pausa = 0.18 if de_golpe else max(0.3, AJ("lados_pausa"))
        textos = []
        for k, (lado, rumbo, m) in enumerate(datos):
            if m is None:
                texto = AJ.frase("frases_lado_nada", lado=lado)
                rad = math.radians(rumbo)
                xy, son = (x + math.sin(rad) * 8, y + math.cos(rad) * 8), None
            else:
                _, c, d = m
                texto = AJ.frase("frases_lado", lado=lado, que=c[1], metros=M.metros(d))
                f = min(d, 12.0) / d
                xy, son = (x + (c[2] - x) * f, y + (c[3] - y) * f), c[4]
            textos.append(texto)

            def tocar(xy=xy, son=son, texto=texto, primero=(k == 0)):
                self.son("tono_cuatro_lados", xy=xy, ref=6, maxd=60, vol=0.8 if son else 0.4, cat="interfaz")
                if not de_golpe:
                    self.decir(texto, primero)
            self._or_cola().append((self.t + 0.05 + pausa * k, tocar))
        if de_golpe:
            self.decir(" ".join(textos), True)
        return textos

    # ------------------------------------------------------------------ 3. la exploración
    def expl_activa(self):
        return self.cfg["exploracion"] != "no" and self.mundo.tipo not in ("mar", "recinto")

    def expl_mapa(self, mapa=None):
        d = self.j.explorado
        if not isinstance(d, dict):
            d = self.j.explorado = {}
        lista = d.setdefault(mapa or self.mundo.id, [])
        return lista

    def _expl_tramo_aqui(self):
        x, y = self.pos()
        m = self.mundo
        tipo, idx, dist = m.via_cercana(x, y)
        if dist > M.ACERA:
            return None
        if tipo == "H":
            seg = max(0, min(m.NX - 2, int(math.floor(x / M.B))))
        else:
            seg = max(0, min(m.NY - 2, int(math.floor(y / M.B))))
        return f"{tipo},{idx},{seg}"

    def _expl_paso(self, dt):
        if not self.expl_activa():
            return
        self._t_expl = getattr(self, "_t_expl", 0.0) - dt
        if self._t_expl > 0:
            return
        self._t_expl = AJX("cada")
        clave = self._expl_tramo_aqui()
        if clave is None or clave not in tramos(self.mundo):
            return
        vistos = self.expl_mapa()
        if clave in vistos:
            return
        vistos.append(clave)
        if self.cfg["exploracion"] == "premio_toque":
            self.son("tono_tramo_nuevo", cat="interfaz", vol=AJX("toque_vol"))
        b = barrio_de_tramo(self.mundo, tramos(self.mundo)[clave])
        hechos, total = self.expl_barrio(b)
        if total and hechos >= total:
            self._expl_barrio_completo(b)

    def expl_barrio(self, b, mundo=None):
        """(tramos pisados, tramos que tiene) de un barrio."""
        mundo = mundo or self.mundo
        vistos = set(self.expl_mapa(mundo.id))
        total = hechos = 0
        for clave, t in tramos(mundo).items():
            if barrio_de_tramo(mundo, t)["id"] == b["id"]:
                total += 1
                hechos += clave in vistos
        return hechos, total

    def expl_pct(self, b, mundo=None):
        hechos, total = self.expl_barrio(b, mundo)
        return int(100 * hechos / total) if total else 0

    def expl_completos(self):
        """Cuántos barrios has recorrido enteros, en todas las localidades."""
        d = self.j.explorado if isinstance(self.j.explorado, dict) else {}
        return len(d.get("_completos", []))

    def _expl_barrio_completo(self, b):
        completos = self.expl_mapa("_completos")
        clave = f"{self.mundo.id}:{b['id']}"
        if clave in completos:
            return
        completos.append(clave)
        texto = AJX.frase("frases_barrio", barrio=b["nombre"])
        if self.cfg["exploracion"] in ("premio", "premio_toque"):
            if getattr(self, "en_servidor", False):
                texto += " " + AJX.frase("frases_servidor")
            else:
                a, c = sorted((AJX.entero("premio_min"), AJX.entero("premio_max")))
                euros = random.randint(a, c) if c > 0 else 0
                if euros > 0:
                    self.dar_dinero(euros)
                    texto += " " + AJX.frase("frases_premio", euros=euros)
            self.son("explorado_barrio", cat="interfaz", vol=0.8)
        self.j.stats["barrios_explorados"] = len(completos)
        self.decir(texto)
        if hasattr(self, "comprobar_logros"):
            self.comprobar_logros()

    def expl_sin_visitar(self):
        """El tramo sin visitar más cercano de esta localidad: (clave, tramo, distancia), o None."""
        if self.mundo.tipo in ("mar", "recinto"):
            return None
        x, y = self.pos()
        vistos = set(self.expl_mapa())
        mejor = None
        for clave, t in tramos(self.mundo).items():
            if clave in vistos:
                continue
            d = math.hypot(t[3][0] - x, t[3][1] - y)
            if mejor is None or d < mejor[2]:
                mejor = (clave, t, d)
        return mejor

    def expl_tramo_txt(self, t):
        """(nombre de la vía, entre a, y b) de un tramo."""
        tipo, idx, seg, _ = t
        m = self.mundo
        if tipo == "H":
            return m.calles[idx], m.avenidas[seg], m.avenidas[seg + 1]
        return m.avenidas[idx], m.calles[seg], m.calles[seg + 1]

    def expl_sin_visitar_txt(self):
        s = self.expl_sin_visitar()
        if s is None:
            return AJX.frase("frases_todo_visto", localidad=self.mundo.nombre)
        _, t, d = s
        via, a, b = self.expl_tramo_txt(t)
        return AJX.frase("frases_sin_visitar", direccion=self.direccion_txt(*t[3]), via=via, a=a, b=b, metros=M.metros(d))

    def expl_resumen(self):
        if self.mundo.tipo in ("mar", "recinto"):
            return tr("aquí no hay calles que explorar")
        x, y = self.pos()
        b = self.mundo.barrio(x, y)
        return tr("{barrio}, {n} por ciento").format(barrio=b["nombre"], n=self.expl_pct(b))

    # ------------------------------------------------------------------ 4. el protector de bordes
    def _borde_agua(self, x, y):
        """El bloque de agua (muelle, arena...) si en (x, y) se acaba la localidad y empieza el agua; None si no."""
        m = self.mundo
        if m.tipo in ("mar", "recinto") or m.superficie(x, y) != "fuera":
            return None
        b = m.bloques.get(m.bloque(x, y))
        return b if b in AJB.lista("bloques_agua") else None

    def _borde_salida_mar(self):
        """La salida al mar de esta localidad: (embarcadero o None, el lugar del mar junto al que caes) o None (salida_agua.py)."""
        return salida_agua.salida(self)

    def _borde_insiste(self, que):
        """¿Has empujado ya las veces que hacen falta hacia ese borde? Cuenta cada pulsación nueva de una flecha."""
        b = getattr(self, "_borde_ins", None)
        pulsos = getattr(self, "_or_pulsos", 0)
        if b is None or b["que"] != que or self.t - b["t0"] > AJB("insistir_segundos"):
            b = self._borde_ins = {"que": que, "t0": self.t, "n": 1, "pulso": pulsos}
        elif pulsos != b["pulso"]:
            b["n"] += 1
            b["pulso"] = pulsos
        return b["n"] >= max(1, AJB.entero("insistir_veces"))

    def _borde_avisar(self, que, texto, xy, sonido):
        avisos = getattr(self, "_borde_avisos", None)
        if avisos is None:
            avisos = self._borde_avisos = {}
        if self.t - avisos.get(que, -999.0) < AJB("aviso_cada"):
            return False
        avisos[que] = self.t
        self.son(sonido, xy=xy, ref=4, maxd=40, vol=0.9, cat="interfaz")
        if AJB("vibrar") > 0:
            self.app.vibrar(0.5, 0.2, 180)
        self.decir(texto)
        return True

    def _tren_viene(self, x, y):
        tren = getattr(self, "tren", None)
        m = self.mundo
        if not tren or getattr(m, "tren_eje", None) is None or not self.paseo_junto_a_via(x, y):
            return False
        pos = x if m.tren_eje == "H" else y
        if tren.get("parado"):
            return abs(pos - tren["s"]) < 60
        return -10 < (pos - tren["s"]) * tren["sentido"] < AJB("tren_metros")

    def _tranvia_cerca(self, x, y):
        m = self.mundo
        if not getattr(m, "via_largo", 0) or not m.en_via(x, y):
            return False
        for t in getattr(self, "tranvias", []):
            if t.get("a_bordo"):
                continue
            tx, ty = m.via_punto(t["s"])
            if math.hypot(tx - x, ty - y) < AJB("tranvia_metros"):
                return True
        return False

    def borde_paso(self, nx, ny):
        """Caminando, antes de dar el paso a (nx, ny): avisa de los bordes y, con impedir, no deja caer. True si no se
        da el paso (o si te has caído al agua: ha cambiado el mapa)."""
        modo = self.cfg["protector_bordes"]
        j = self.j
        m = self.mundo
        if j.veh or m.tipo in ("mar", "recinto") or getattr(self, "paseo_auto", False):
            return False
        dx, dy = nx - j.x, ny - j.y
        n = math.hypot(dx, dy)
        if n <= 0:
            return False
        ux, uy = dx / n, dy / n
        # el agua: el borde del muelle o la orilla
        if modo != "no":
            d = 0.5
            while d <= AJB("metros_agua"):
                bloque = self._borde_agua(j.x + ux * d, j.y + uy * d)
                if bloque:
                    if self._borde_salida_mar() is not None:
                        clave = "frases_muelle" if bloque == "muelle" else "frases_orilla"
                        self._borde_avisar("agua", AJB.frase(clave, metros=M.metros(d)), (j.x + ux * d, j.y + uy * d), "tono_borde_agua")
                    break
                d += 0.5
        if self._borde_agua(nx, ny) and self._borde_salida_mar() is not None:
            if modo == "impedir" and not self._borde_insiste("agua"):
                self._borde_avisar("impedir", AJB.frase("frases_impedir", n=AJB.entero("insistir_veces")), (nx, ny), "tono_borde_agua")
                return True
            self._borde_ins = None
            return self.caer_al_agua()
        # la vía del tren, el andén y el tranvía
        if self.mundo.sobre_vias(j.x, j.y) or self.paseo_junto_a_via(j.x, j.y):
            return False
        lx, ly = j.x + ux * AJB("metros_via"), j.y + uy * AJB("metros_via")
        tren_zona = self.paseo_junto_a_via(lx, ly)
        tranvia = self._tranvia_cerca(lx, ly) or self._tranvia_cerca(nx, ny)
        if modo != "no" and (tren_zona or tranvia):
            if tranvia:
                self._borde_avisar("tranvia", AJB.frase("frases_tranvia"), (lx, ly), "tono_borde_via")
            else:
                d = 0.5
                while d < AJB("metros_via") and not self.paseo_junto_a_via(j.x + ux * d, j.y + uy * d):
                    d += 0.5
                anden = any(l.tipo in AJB.lista("tipos_anden") and math.hypot(l.x - j.x, l.y - j.y) < AJB("metros_estacion") for l in m.lugares.values())
                self._borde_avisar("via", AJB.frase("frases_anden" if anden else "frases_via", metros=M.metros(d)), (lx, ly), "tono_borde_via")
        if modo == "impedir":
            peligro = (self.paseo_junto_a_via(nx, ny) and self._tren_viene(nx, ny)) or self._tranvia_cerca(nx, ny)
            if peligro:
                if not self._borde_insiste("via"):
                    self._borde_avisar("tren", AJB.frase("frases_tren_viene", n=AJB.entero("insistir_veces")), (nx, ny), "tono_borde_via")
                    return True
                if getattr(self, "_borde_cruza_t", -99.0) < self.t - AJB("insistir_segundos"):
                    self._borde_cruza_t = self.t
                    self.decir(AJB.frase("frases_cruzas"))
        return False

    def caer_al_agua(self):
        """Te caes (o te tiras) al agua desde el borde: apareces en el mar, nadando, cerca del muelle de esta localidad."""
        sal = self._borde_salida_mar()
        if sal is None:
            return False
        l, dest = sal
        mar = self.mapas[dest.mapa]
        cx, cy = mar.ancho / 2.0, mar.alto / 2.0
        vx, vy = cx - dest.x, cy - dest.y
        n = math.hypot(vx, vy) or 1.0
        dist = max(15.0, AJB("nado_metros"))
        x, y = mar.punto_libre(dest.x + vx / n * dist, dest.y + vy / n * dist)
        self.j.stats["caidas_agua"] = self.j.stats.get("caidas_agua", 0) + 1
        self.son("salpicadura", vol=0.9)
        self.app.vibrar(0.8, 0.4, 300)
        rumbo = M.rumbo_a(dest.x - x, dest.y - y)
        texto = AJB.frase("frases_caer", situar=tr("a {m}, al {c}").format(m=M.metros(dist), c=M.cardinal(rumbo)))
        self.cambiar_mapa(dest.mapa, x, y, rumbo, texto)
        return True

    # ------------------------------------------------------------------ 9. el botín suena
    def botin_sonido(self, o):
        """El sonido en bucle de un objeto del suelo: el botín, con su timbre y su filtro; lo demás, el suyo. None: no suena."""
        tipo = getattr(o, "tipo", "")
        if tipo not in SONIDO_BOTIN:
            return o.sonido
        filtro = FILTRO_BOTIN.get(self.cfg["botin_suena"], FILTRO_BOTIN["todo"])
        return SONIDO_BOTIN[tipo] if tipo in filtro else None

    # ------------------------------------------------------------------ 10. varias balizas
    def balizas_puntos(self):
        """Las balizas que suenan además del GPS: [(clave, sonido, nombre, x, y)]."""
        if not self.cfg["balizas_varias"] or self.mundo.tipo == "recinto":
            return []
        x, y = self.pos()
        out = []
        if self.cfg["baliza_casa"]:
            from .mudanza import es_hogar
            casas = [l for l in self.mundo.lugares.values() if es_hogar(self, l)]      # también la de tu pareja, si vives allí (mudanza.py)
            if casas:
                c = min(casas, key=lambda l: math.hypot(l.x - x, l.y - y))
                out.append(("casa", "baliza_casa", c.nombre, c.x, c.y))
        if self.cfg["baliza_marcador"]:
            for mk in self.marc_lista():
                if mk.get("baliza") and mk.get("mapa") == self.mundo.id:
                    out.append(("marcador", "baliza_marcador", mk.get("nombre", ""), float(mk["x"]), float(mk["y"])))
                    break
        if self.cfg["baliza_companero"]:
            c = self.balizas_companero()
            if c:
                out.append(("companero", "baliza_companero") + c)
        return out

    def balizas_companero(self):
        """(nombre, x, y) de quien va contigo: tu acompañante, los tuyos (los que esperan, primero) o un amigo en línea."""
        x, y = self.pos()
        a = getattr(self, "acompanante", None)
        if a and "x" in a:
            return (a.get("nombre", ""), a["x"], a["y"])
        suyos = [q for q in self.personas if q.tipo == "aliado" and not q.muerto]
        if suyos:
            q = max(suyos, key=lambda q: (getattr(q, "espera", None) is not None, -q.dist(x, y)))
            return (q.nombre, q.x, q.y)
        rem = [r for r in getattr(self, "remotos", {}).values() if r.mapa == self.mundo.id and r.visto]
        if rem:
            r = min(rem, key=lambda r: r.dist(x, y))
            return (r.nombre, r.x, r.y)
        return None

    def _balizas_paso(self, dt):
        puntos = self.balizas_puntos()
        if not puntos:
            return
        tiempos = getattr(self, "_balizas_t", None)
        if tiempos is None:
            tiempos = self._balizas_t = {}
        x, y = self.pos()
        for k, (clave, son, _, bx, by) in enumerate(puntos):
            tiempos[clave] = tiempos.get(clave, 0.3 * k) - dt
            if tiempos[clave] > 0:
                continue
            d = math.hypot(bx - x, by - y)
            a, b = sorted((AJ("balizas_intervalo_min"), AJ("balizas_intervalo_max")))
            tiempos[clave] = max(a, min(b, d / 40.0))
            if d < AJ("balizas_metros_min") or d > AJ("balizas_metros_max"):
                continue
            f = min(d, 22.0) / d
            self.son(son, xy=(x + (bx - x) * f, y + (by - y) * f), ref=8, maxd=70, vol=AJ("balizas_vol"), cat="interfaz")


def menu_exploracion(p):
    """El móvil, Exploración: el barrio donde estás, el tramo sin visitar más cercano y cada barrio con su porcentaje."""
    from .menus import Menu, Opcion
    app = p.app

    def ir():
        s = p.expl_sin_visitar()
        if s is None:
            app.decir(AJX.frase("frases_todo_visto", localidad=p.mundo.nombre), True)
            return
        _, t, _ = s
        via, a, b = p.expl_tramo_txt(t)
        while app.pila and app.pila[-1] is not p:
            app.cerrar(app.pila[-1])
        p.fijar_gps(t[3][0], t[3][1], tr("{via}, entre {a} y {b}").format(via=via, a=a, b=b), desvio=True)
        p.decir(p.expl_sin_visitar_txt(), True)

    def ops():
        lista = []
        if p.cfg["exploracion"] == "no":
            return [Opcion(tr("La exploración está desactivada"), ayuda=tr("Se activa en Opciones, Orientación y avisos, Cuánto has explorado de cada barrio."))]
        if p.mundo.tipo in ("mar", "recinto"):
            lista.append(Opcion(tr("Aquí no hay calles que explorar"), ayuda=tr("La exploración cuenta las calles de las localidades, no el mar ni los recintos.")))
        else:
            lista.append(Opcion(lambda: tr("Dónde estás: ") + p.expl_resumen(), ayuda=tr("El barrio en el que estás y cuántas de sus calles has pisado, a pie o al volante.")))
            lista.append(Opcion(lambda: p.expl_sin_visitar_txt(), ir,
                                ayuda=tr("El tramo de calle sin visitar más cercano, con hacia dónde está. Intro lo marca en el GPS; si ya ibas a algún sitio, es un desvío.")))
            for b in p.mundo.barrios:
                lista.append(Opcion(lambda b=b: tr("{barrio}: {n} por ciento").format(barrio=b["nombre"], n=p.expl_pct(b)),
                                    ayuda=tr("Cuántas calles de este barrio has recorrido. Al recorrerlo entero, con el premio puesto en Opciones, te llevas un dinero.")))
        lista.append(Opcion(lambda: tr("Barrios recorridos enteros: {n}").format(n=p.expl_completos()),
                            ayuda=tr("En todas las localidades. Hay logros por el primero y por recorrer muchos.")))
        return lista
    app.abrir(Menu(app, tr("Exploración"), ops))
