"""El clima de verdad y las estaciones del año (1.8.3). Opciones, El tiempo, las noticias y las fiestas: «Tiempo
variado», «Temporales y gota fría», «La niebla acorta el radar y el escáner» y «Estaciones del año».

- El tiempo. Con «como hoy» (de serie), solo llueve o no, como siempre. Con variado o muy variado, cada hora puede
  cambiar a uno de los tiempos de los datos (tiempos), según la estación y la previsión del día:
  la lluvia de siempre; la niebla (la policía y los testigos ven menos, el ferry hace sonar la sirena y, si la opción lo
  dice, el radar y el escáner alcanzan menos); el levante (viento fuerte: la pesca va peor, el golf, el paracaídas y el
  vuelo notan el viento); el calor (con la vida realista, más sed, y a mediodía la gente se queda a la sombra); y, con
  «Temporales y gota fría», el temporal en la costa (olas contra el espigón, el ferry no sale y el mar golpea tu barco) y
  la gota fría (calles inundadas durante unas horas: el coche se cala, el garaje se inunda y el seguro paga, o lo
  hinchas; y el agua arrastra género de las tiendas, que se puede coger). Cada tiempo con su sonido de fondo y su
  anuncio; la T lo dice.
- Las estaciones. Toda la ciudad sigue el mismo calendario que el campo y la caza (ocio.estacion): con «Estaciones del
  año», en verano hay turistas (más gente, más carteristas, más policía, más ambiente en la playa y los chiringuitos) y
  en invierno la costa se queda vacía; cambian algunos precios y el ambiente. Cuánto dura cada estación, en los datos.

En un servidor en línea no hay nada de esto: el tiempo es el de siempre y lo lleva el servidor.
Los números, las frases, los tiempos y las estaciones están en data/datos/mundo_cuenta.json (secciones clima, tiempos y
estaciones_ciudad).
"""
from .i18n import tr
import math
import random

from .ajustes import Ajustes

AJ = Ajustes("clima", {
    "dias_estacion": 0,
    "cambia_variado": 14, "cambia_muy": 30, "muy_horas": 0.6, "prevision_pct": 70,
    "sirena_cada": 45, "ola_cada": 22, "ola_dano": 6, "calado_cada": 20, "calado_pct": 22, "calado_vel": 4,
    "saqueo_cada": 70, "saqueo_pct": 35, "garaje_pct": 50, "garaje_dano": 25,
    "seguro_min": 150, "seguro_max": 600, "inflar_factor": 2.2, "inflar_pillado_pct": 35, "inflar_multa": 300,
    "carterista_cada": 80, "carterista_min": 10, "carterista_max": 70, "carterista_gente": 4,
    "sombra_desde": 13, "sombra_hasta": 17, "sombra_peatones": 0.5,
}, {
    "frases_calado": [tr("El agua te llega por los tapacubos y el motor tose y se cala. Arráncalo otra vez con {tecla}."),
                      tr("Una balsa de agua en mitad de la calle: el motor traga agua y se para. Prueba a arrancarlo con {tecla}.")],
    "frases_ola": [tr("Una ola rompe contra el casco y te empapa. El barco cruje."), tr("El mar te golpea de costado: agárrate.")],
    "frases_mar_peligro": [tr("Hay temporal: navegar ahora es peligroso. Cada ola daña el barco.")],
    "frases_saqueo": [tr("El agua arrastra género de una tienda inundada: {objeto}. {situar}."),
                      tr("De un escaparate roto por la riada sale flotando {objeto}. {situar}.")],
    "frases_garaje": [tr("Mensaje de tu comunidad de vecinos: el garaje de {casa} se ha inundado con la gota fría. {vehiculo} ha cogido agua.")],
    "frases_seguro_ok": [tr("Tu aseguradora acepta el parte de la gota fría: te ingresan {euros} euros.")],
    "frases_seguro_inflar_ok": [tr("Hinchas el parte con cosas que no tenías. Cuela: la aseguradora te ingresa {euros} euros.")],
    "frases_seguro_inflar_mal": [tr("El perito de la aseguradora no se cree el parte: lo rechazan y te ponen una multa de {euros} euros por intentar engañarles.")],
    "frases_sin_seguro": [tr("No tienes seguro: lo de la gota fría lo pagas tú.")],
    "frases_ferry_cerrado": [tr("Hoy no sale ningún ferry: hay temporal en la costa y Capitanía ha cerrado el puerto. Vuelve cuando amaine.")],
    "frases_carterista": [tr("Notas un empujón entre la gente y, al momento, te falta algo del bolsillo: un carterista te ha quitado {euros} euros."),
                          tr("Alguien tropieza contigo y se disculpa con prisa. Luego te das cuenta: te han robado {euros} euros.")],
    "frases_prevision": [tr("Previsión para mañana: {tiempo}.")],
    "nombre_despejado": [tr("cielo despejado")],
    "cielo_despejado": [tr("Cielo despejado.")],
}, cero=("dias_estacion", "cambia_variado", "cambia_muy", "prevision_pct", "ola_dano", "calado_pct", "saqueo_pct", "garaje_pct", "garaje_dano",
         "inflar_pillado_pct", "inflar_multa", "carterista_min", "carterista_max"))

# Cada tiempo: {"id", "nombre" (en minúscula), "cielo" (lo que dice la T), "anuncio" y "fin" (al empezar y al acabar), "anuncio_corto" (con los avisos cortos),
# "sonido" y "vol" (su fondo en bucle), "lluvia" (si llueve: el asfalto mojado y la lluvia de siempre), "temporal" (solo
# con la opción de temporales), "peso_primavera"... (cuánto sale en cada estación), "horas_min" y "horas_max", "vista"
# (lo que ven la policía y los testigos: 1 es lo normal), "sed", "viento" (golf, paracaídas y vuelo), "pesca" (lo que
# tardan en picar), "peatones", "trafico", "ferry_cierra", "mar_peligro", "inunda" (gota fría), "sirena" (la del ferry)}
TIEMPOS_SERIE = [
    {"id": "lluvia", "nombre": tr("lluvia"), "cielo": tr("Llueve."), "anuncio": [tr("Empieza a llover. El asfalto mojado alarga las frenadas.")], "anuncio_corto": [tr("Empieza a llover.")],
     "fin": [tr("Deja de llover.")], "sonido": "", "vol": 0.0, "lluvia": True,
     "peso_primavera": 30, "peso_verano": 8, "peso_otono": 35, "peso_invierno": 30, "horas_min": 2, "horas_max": 7,
     "vista": 0.9, "sed": 1.0, "viento": 1.2, "pesca": 1.0, "peatones": 0.8, "trafico": 1.0},
    {"id": "niebla", "nombre": tr("niebla"), "cielo": tr("Hay niebla espesa: se ve muy poco."), "anuncio": [tr("Entra la niebla desde el mar. Se ve muy poco: la policía y los testigos tampoco ven bien.")], "anuncio_corto": [tr("Entra la niebla.")],
     "fin": [tr("La niebla se levanta.")], "sonido": "tiempo_niebla", "vol": 0.35, "sirena": True,
     "peso_primavera": 15, "peso_verano": 5, "peso_otono": 25, "peso_invierno": 25, "horas_min": 2, "horas_max": 6,
     "vista": 0.55, "sed": 1.0, "viento": 0.6, "pesca": 1.1, "peatones": 0.85, "trafico": 0.85},
    {"id": "levante", "nombre": tr("levante"), "cielo": tr("Sopla levante, fuerte y racheado."), "anuncio": [tr("Se levanta el viento de levante. Sopla fuerte: el mar se riza, en el golf y en el aire se nota, y los peces no pican.")], "anuncio_corto": [tr("Se levanta el levante.")],
     "fin": [tr("Amaina el levante.")], "sonido": "tiempo_levante", "vol": 0.35,
     "peso_primavera": 20, "peso_verano": 25, "peso_otono": 15, "peso_invierno": 10, "horas_min": 3, "horas_max": 10,
     "vista": 1.0, "sed": 1.15, "viento": 2.2, "pesca": 1.8, "peatones": 0.8, "trafico": 1.0},
    {"id": "calor", "nombre": tr("calor"), "cielo": tr("Hace un calor sofocante."), "anuncio": [tr("Aprieta el calor. Bebe agua: a mediodía la gente se refugia a la sombra.")], "anuncio_corto": [tr("Aprieta el calor.")],
     "fin": [tr("Corre algo de brisa: el calor afloja.")], "sonido": "tiempo_calor", "vol": 0.3, "sombra": True,
     "peso_primavera": 10, "peso_verano": 45, "peso_otono": 5, "peso_invierno": 0, "horas_min": 4, "horas_max": 10,
     "vista": 1.0, "sed": 1.8, "viento": 0.5, "pesca": 1.2, "peatones": 1.0, "trafico": 1.0},
    {"id": "temporal", "nombre": tr("temporal en la costa"), "cielo": tr("Hay temporal en la costa: el mar está bravo."), "temporal": True,
     "anuncio": [tr("Temporal en la costa: las olas saltan por encima del espigón. Capitanía cierra el puerto y no sale ningún ferry; navegar ahora es peligroso.")], "anuncio_corto": [tr("Temporal en la costa.")],
     "fin": [tr("El temporal amaina. El ferry vuelve a salir.")], "sonido": "tiempo_temporal", "vol": 0.45, "lluvia": True, "costa": True,
     "peso_primavera": 6, "peso_verano": 2, "peso_otono": 12, "peso_invierno": 14, "horas_min": 4, "horas_max": 12,
     "vista": 0.8, "sed": 1.0, "viento": 2.6, "pesca": 3.0, "peatones": 0.6, "trafico": 0.8, "ferry_cierra": True, "mar_peligro": True},
    {"id": "gota_fria", "nombre": tr("gota fría"), "cielo": tr("Gota fría: las calles están inundadas."), "temporal": True,
     "anuncio": [tr("¡Gota fría! Cae una tromba de agua y las calles se inundan. Los coches se calan en los charcos, los garajes cogen agua, y en las tiendas inundadas el agua se lleva el género.")], "anuncio_corto": [tr("¡Gota fría!")],
     "fin": [tr("Deja de diluviar. El agua de las calles empieza a bajar.")], "sonido": "tiempo_gota_fria", "vol": 0.45, "lluvia": True, "inunda": True,
     "peso_primavera": 3, "peso_verano": 0, "peso_otono": 10, "peso_invierno": 2, "horas_min": 3, "horas_max": 6,
     "vista": 0.75, "sed": 1.0, "viento": 1.5, "pesca": 2.0, "peatones": 0.4, "trafico": 0.5},
]
TIEMPOS = {t["id"]: dict(t) for t in TIEMPOS_SERIE}

# Cada estación de la ciudad: {"id" (como las del campo: primavera, verano, otoño, invierno), "nombre", "anuncio",
# "peatones", "trafico", "comida" (lo que multiplica los precios de comer), "patrullas" (de más), "carteristas" (por
# ciento cada rato entre la gente), "playa" (gente en los barrios de playa: 1 es lo normal), "ambiente" (frase de la T)}
ESTACIONES_SERIE = [
    {"id": "primavera", "nombre": tr("primavera"), "anuncio": [tr("Empieza la primavera: los naranjos huelen a azahar y las terrazas se llenan otra vez.")], "anuncio_corto": [tr("Empieza la primavera.")],
     "ambiente": tr("Es primavera."), "peatones": 1.05, "trafico": 1.0, "comida": 1.0, "patrullas": 0, "carteristas": 0, "playa": 1.0},
    {"id": "verano", "nombre": tr("verano"), "anuncio": [tr("Empieza el verano: llegan los turistas, abren los chiringuitos y la playa se llena. Hay más carteristas y más policía.")], "anuncio_corto": [tr("Empieza el verano.")],
     "ambiente": tr("Es verano: la ciudad está llena de turistas."), "peatones": 1.35, "trafico": 1.15, "comida": 1.15, "patrullas": 1, "carteristas": 12, "playa": 1.6},
    {"id": "otoño", "nombre": tr("otoño"), "anuncio": [tr("Empieza el otoño: se van los turistas y vuelven las lluvias.")], "anuncio_corto": [tr("Empieza el otoño.")],
     "ambiente": tr("Es otoño."), "peatones": 1.0, "trafico": 1.0, "comida": 1.0, "patrullas": 0, "carteristas": 0, "playa": 0.8},
    {"id": "invierno", "nombre": tr("invierno"), "anuncio": [tr("Empieza el invierno: la costa se queda vacía y los chiringuitos echan el cierre.")], "anuncio_corto": [tr("Empieza el invierno.")],
     "ambiente": tr("Es invierno: la costa está vacía."), "peatones": 0.85, "trafico": 0.95, "comida": 0.95, "patrullas": 0, "carteristas": 0, "playa": 0.35},
]
ESTACIONES = {e["id"]: dict(e) for e in ESTACIONES_SERIE}
MODOS = ("como_hoy", "variado", "muy_variado")
_NUM_TIEMPO = ("vol", "peso_primavera", "peso_verano", "peso_otono", "peso_invierno", "horas_min", "horas_max", "vista", "sed", "viento", "pesca", "peatones", "trafico")
_SI_NO_TIEMPO = ("lluvia", "temporal", "ferry_cierra", "mar_peligro", "inunda", "sirena", "sombra", "costa")
_NUM_ESTACION = ("peatones", "trafico", "comida", "patrullas", "carteristas", "playa")


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def _tiempo(t, serie):
    out = {"id": str(t["id"]), "nombre": str(t.get("nombre") or t["id"]), "cielo": str(t.get("cielo") or ""), "sonido": str(t.get("sonido") or ""),
           "anuncio": _textos(t.get("anuncio")), "anuncio_corto": _textos(t.get("anuncio_corto")), "fin": _textos(t.get("fin"))}
    for k in _NUM_TIEMPO:
        out[k] = max(0.0, _num(t.get(k), _num((serie or {}).get(k), 1.0 if k in ("vista", "sed", "viento", "pesca", "peatones", "trafico") else 0.0)))
    for k in _SI_NO_TIEMPO:
        out[k] = bool(t.get(k))
    return out


def configurar(datos):
    lista = [t for t in (datos.get("tiempos") or []) if isinstance(t, dict) and t.get("id")]
    serie = {t["id"]: t for t in TIEMPOS_SERIE}
    TIEMPOS.clear()
    for t in (lista or TIEMPOS_SERIE):
        TIEMPOS[str(t["id"])] = _tiempo(t, serie.get(t["id"]))
    lista = [e for e in (datos.get("estaciones_ciudad") or []) if isinstance(e, dict) and e.get("id")]
    ESTACIONES.clear()
    for e in (lista or ESTACIONES_SERIE):
        d = {"id": str(e["id"]), "nombre": str(e.get("nombre") or e["id"]), "anuncio": _textos(e.get("anuncio")), "anuncio_corto": _textos(e.get("anuncio_corto")), "ambiente": str(e.get("ambiente") or "")}
        for k in _NUM_ESTACION:
            d[k] = max(0.0, _num(e.get(k), 1.0 if k in ("peatones", "trafico", "comida", "playa") else 0.0))
        ESTACIONES[d["id"]] = d


def dias_estacion():
    """Los días que dura cada estación si los datos lo dicen (0: los del calendario del campo y la caza)."""
    return AJ.entero("dias_estacion")


class Clima:
    """Mixin de Partida."""

    # ------------------------------------------------------------------ qué tiempo hace
    def cl_activo(self):
        return self.cfg["tiempo_variado"] in ("variado", "muy_variado") and not self.en_servidor

    def cl_tiempo(self):
        """El tiempo especial que hace ahora ({ficha de los datos}), o None si hace el de siempre."""
        if not self.cl_activo():
            return None
        t = self.mc().get("tiempo")
        if not isinstance(t, dict):
            return None
        ficha = TIEMPOS.get(t.get("id"))
        if ficha is None or (ficha["temporal"] and not self.cfg["temporales"]):
            return None
        return ficha

    def cl_es(self, ident):
        t = self.cl_tiempo()
        return t is not None and t["id"] == ident

    def cl_valor(self, clave, serie=1.0):
        t = self.cl_tiempo()
        return serie if t is None else t.get(clave, serie)

    def cl_vista(self):
        """Lo que ven la policía y los testigos: 1 es lo normal; con niebla, menos."""
        return self.cl_valor("vista")

    def cl_alcance(self):
        """Lo que alcanzan el radar y el escáner: menos con niebla, si la opción lo dice."""
        return min(1.0, self.cl_vista()) if self.cfg["niebla_radar"] else 1.0

    def cl_sed(self):
        return self.cl_valor("sed")

    def cl_viento(self):
        return self.cl_valor("viento")

    def cl_pesca(self):
        return self.cl_valor("pesca") * self.sis.fases.factor("pesca")      # y con la marea roja, más (sucesos_fases.py)

    def cl_ferry_cerrado(self):
        """La frase de por qué no sale el ferry hoy, o cadena vacía si sale."""
        return AJ.frase("frases_ferry_cerrado") if self.cl_valor("ferry_cierra", False) else ""

    def cl_cielo_txt(self):
        """Lo que dice la T del cielo: lo de siempre, o el tiempo especial, la estación y la fiesta de hoy."""
        t = self.cl_tiempo()
        if t is not None and t["cielo"]:
            cielo = t["cielo"]
        else:
            cielo = tr("Llueve.") if self.lluvia else AJ.frase("cielo_despejado")
        e = self.cl_estacion()
        if e is not None and e["ambiente"]:
            cielo += " " + e["ambiente"]
        f = self.fi_hoy_txt() if hasattr(self, "fi_hoy_txt") else ""
        return (cielo + (" " + f if f else "")).strip()

    def cl_nombre(self, ident):
        t = TIEMPOS.get(ident)
        return t["nombre"] if t else AJ.frase("nombre_despejado")

    # ------------------------------------------------------------------ cada hora
    def cl_hora(self):
        """Cada hora, con el tiempo variado: se acaba el tiempo que toca y, a veces, empieza otro."""
        d = self.mc()
        ahora = self.dia * 1440 + self.reloj
        t = d.get("tiempo")
        if isinstance(t, dict) and ahora >= t.get("hasta", 0):
            self._cl_acabar(t)
            t = None
        if isinstance(t, dict):
            return
        prob = AJ("cambia_muy" if self.cfg["tiempo_variado"] == "muy_variado" else "cambia_variado")
        if random.random() * 100 >= prob:
            return
        ident = None
        hoy = self.cl_prevision(self.dia)
        if hoy in TIEMPOS and random.random() * 100 < AJ("prevision_pct"):
            ident = hoy
        ident = ident or self.cl_sortear()
        if ident and not (TIEMPOS[ident]["lluvia"] and self.sis.fases.seco()):      # lo que se esperaba antes de la sequía
            self.cl_empezar(ident)

    def cl_posibles(self):
        est = self.cl_nombre_estacion()
        clave = "peso_" + {"otoño": "otono"}.get(est, est)
        out = []
        seco = self.sis.fases.seco()                             # en una sequía no llueve (sucesos_fases.py)
        for t in TIEMPOS.values():
            if (t["temporal"] and not self.cfg["temporales"]) or (seco and t["lluvia"]):
                continue
            peso = t.get(clave, 0.0)
            if peso > 0:
                out.append((t["id"], peso))
        return out

    def cl_sortear(self, rng=random):
        pos = self.cl_posibles()
        if not pos:
            return None
        return rng.choices([i for i, _ in pos], weights=[w for _, w in pos])[0]

    def cl_empezar(self, ident, anunciar=True):
        t = TIEMPOS.get(ident)
        if t is None:
            return False
        a, b = sorted((t["horas_min"] or 1, t["horas_max"] or 1))
        horas = random.uniform(a, b) * (AJ("muy_horas") if self.cfg["tiempo_variado"] == "muy_variado" else 1.0)
        self.mc()["tiempo"] = {"id": ident, "desde": self.dia * 1440 + self.reloj, "hasta": self.dia * 1440 + self.reloj + max(30.0, horas * 60)}
        self.lluvia = bool(t["lluvia"])
        if anunciar:
            self.son("trueno" if t["lluvia"] else (t["sonido"] or "evento"), cat="ambiente", vol=0.6)
            if t["anuncio"]:
                self.sis.avisos_voz.corto(random.choice(t["anuncio"]), random.choice(t["anuncio_corto"] or [""]), prioridad="secundario")
        if t["inunda"]:
            self._cl_garajes()
        self.pe_apuntar("tiempo", que=ident) if hasattr(self, "pe_apuntar") else None
        if t["temporal"] and hasattr(self, "cr_apuntar"):
            self.cr_apuntar("clima_" + ident)
        return True

    def _cl_acabar(self, t):
        ficha = TIEMPOS.get(t.get("id"))
        self.mc()["tiempo"] = None
        if self.lluvia:
            self.lluvia = False
        if ficha and ficha["fin"]:
            self.son("pajaro", cat="ambiente")
            self.sis.avisos_voz.corto(random.choice(ficha["fin"]), prioridad="secundario")

    def cl_prevision(self, dia=None):
        """El tiempo que se espera un día (el de mañana, si no se dice): lo que sale en el periódico y lo que más probable
        es que haga ese día. Se sortea una vez por día y se guarda; None es cielo despejado."""
        dia = self.dia + 1 if dia is None else int(dia)
        d = self.mc()
        prev = d.get("prevision")
        if not isinstance(prev, dict) or "dia" in prev:
            prev = d["prevision"] = {}
        if str(dia) not in prev:
            rng = random.Random(f"{getattr(self.j, 'semilla', 0)}-tiempo-{dia}")
            prev[str(dia)] = self.cl_sortear(rng) if rng.random() * 100 < min(90.0, max(AJ("cambia_variado"), AJ("cambia_muy")) * 3) else None
            for k in [k for k in prev if not str(k).lstrip("-").isdigit() or int(k) < self.dia - 1]:
                prev.pop(k, None)
        return prev.get(str(dia))

    # ------------------------------------------------------------------ las estaciones
    def cl_nombre_estacion(self):
        from . import ocio
        return ocio.estacion(self)[0]

    def cl_estacion(self):
        """La estación de la ciudad ({ficha}) si está la opción; si no, None."""
        if not self.cfg["estaciones_ciudad"] or self.en_servidor:
            return None
        return ESTACIONES.get(self.cl_nombre_estacion())

    def cl_dia(self):
        """A medianoche: si cambia la estación, se anuncia."""
        e = self.cl_estacion()
        d = self.mc()
        if e is None:
            d["estacion"] = None
            return
        if d.get("estacion") not in (None, e["id"]) and e["anuncio"]:
            self.son("evento", cat="interfaz", vol=0.5)
            self.sis.avisos_voz.corto(random.choice(e["anuncio"]), random.choice(e["anuncio_corto"] or [""]), prioridad="secundario")
        d["estacion"] = e["id"]
        if self.cl_activo():
            self.cl_prevision()

    def cl_factor(self, que):
        """Lo que multiplica el tiempo y la estación: la gente por la calle, el tráfico o los precios de una categoría."""
        f = 1.0
        t = self.cl_tiempo()
        if t is not None and que in ("peatones", "trafico"):
            f *= t.get(que, 1.0)
            if que == "peatones" and t["sombra"] and AJ("sombra_desde") <= self.reloj / 60 < AJ("sombra_hasta"):
                f *= AJ("sombra_peatones")
        e = self.cl_estacion()
        if e is not None and que in e:
            f *= e[que]
            if que == "peatones" and self.mundo.tipo != "mar":
                try:
                    if self.mundo.barrio(*self.pos()).get("ambiente") == "amb_playa":
                        f *= e["playa"]
                except Exception:
                    pass
        return f

    def cl_patrullas(self):
        e = self.cl_estacion()
        return int(e["patrullas"]) if e is not None else 0

    # ------------------------------------------------------------------ cada fotograma
    def cl_paso(self, dt):
        t = self.cl_tiempo()
        self._cl_fondo(t)
        if t is None or self.transicion:
            return
        self._cl_t = getattr(self, "_cl_t", {})
        if t["sirena"]:
            self._cl_cada("sirena", AJ("sirena_cada"), dt, self._cl_sirena)
        if t["mar_peligro"]:
            self._cl_cada("ola", AJ("ola_cada"), dt, self._cl_ola)
        if t["inunda"]:
            self._cl_cada("calado", AJ("calado_cada"), dt, self._cl_calado)
            self._cl_cada("saqueo", AJ("saqueo_cada"), dt, self._cl_saqueo)

    def _cl_cada(self, clave, cada, dt, f):
        self._cl_t[clave] = self._cl_t.get(clave, random.uniform(0.3, 1.0) * cada) - dt
        if self._cl_t[clave] <= 0:
            self._cl_t[clave] = max(1.0, cada) * random.uniform(0.7, 1.3)
            f()

    def _cl_fondo(self, t):
        """El sonido de fondo del tiempo que hace (bajo techo no se oye)."""
        canal = getattr(self, "_cl_canal", None)
        quiero = t["sonido"] if t is not None and t["sonido"] and self.mundo.tipo != "recinto" else ""
        if quiero and t["costa"] and self.mundo.tipo != "mar":
            try:
                if self.mundo.barrio(*self.pos()).get("ambiente") not in ("amb_puerto", "amb_playa"):
                    quiero = ""
            except Exception:
                quiero = ""
        if canal is not None and (getattr(canal, "_cl_nombre", "") != quiero or getattr(canal, "fin", False)):
            canal.parar()
            canal = self._cl_canal = None
        if quiero and canal is None:
            canal = self.son(quiero, bucle=True, cat="ambiente", vol=t["vol"] or 0.3)
            canal._cl_nombre = quiero
            self._cl_canal = canal

    def _cl_sirena(self):
        """Con niebla, la sirena del ferry suena a lo lejos, por el lado del mar."""
        if self.mundo.tipo == "mar" or any(b.get("ambiente") == "amb_puerto" for b in getattr(self.mundo, "barrios", [])):
            x, y = self.pos()
            a = random.uniform(0, 2 * math.pi)
            self.son("niebla_sirena", xy=(x + math.sin(a) * 90, y + math.cos(a) * 90), ref=40, maxd=300, cat="ambiente", vol=0.7)

    def _cl_ola(self):
        v = self.j.veh
        if v is None or not v.modelo.get("barco") or self.mundo.tipo != "mar":
            return
        self.son("temporal_ola", cat="efectos", vol=0.9)
        v.salud = max(1.0, v.salud - AJ("ola_dano"))
        self.app.vibrar(0.6, 0.6, 300)
        if not getattr(self, "_cl_avisado_mar", False):
            self._cl_avisado_mar = True
            self.decir(AJ.frase("frases_mar_peligro"), prioridad="urgente")
        else:
            self.decir(AJ.frase("frases_ola"))

    def _cl_calado(self):
        v = self.j.veh
        if v is None or v.modelo.get("barco") or v.modelo.get("vuela") or getattr(v, "motor_apagado", False) or self.mundo.tipo in ("mar", "recinto"):
            return
        if v.modelo.get("motor") == "motor_bici" or v.modelo.get("sin_motor") or abs(v.vel) < AJ("calado_vel"):
            return
        if random.random() * 100 >= AJ("calado_pct"):
            return
        v.motor_apagado = True
        v.vel = 0.0
        if v.canal:
            v.canal.parar()
            v.canal = None
        self.son("coche_calado", vol=0.8)
        tecla = self.tecla_motor_txt() if hasattr(self, "tecla_motor_txt") else tr("Mayúsculas E")
        self.decir(AJ.frase("frases_calado", tecla=tecla), True)

    def _cl_saqueo(self):
        if self.j.veh or self.mundo.tipo in ("mar", "recinto", "isla") or random.random() * 100 >= AJ("saqueo_pct"):
            return
        from . import mochila
        o = mochila.de("guantera")
        pos = self._punto_cercano(15, 40) if hasattr(self, "_punto_cercano") else None
        if o is None or pos is None:
            return
        ob = self.moc_soltar(pos[0], pos[1], o["id"], True)
        if ob is None:
            return
        self.son("evento", xy=pos, ref=8, maxd=60, vol=0.6)
        self.decir(AJ.frase("frases_saqueo", objeto=o["nombre"], situar=self.situar(ob.x, ob.y, tr("Está"))))

    def _cl_garajes(self):
        """La gota fría inunda un garaje tuyo, a veces: el vehículo coge agua y el seguro lo paga, si lo tienes."""
        garajes = [(pid, f) for pid, lista in (getattr(self.j, "garajes", None) or {}).items() for f in (lista or []) if isinstance(f, dict)]
        if not garajes or random.random() * 100 >= AJ("garaje_pct"):
            return
        pid, f = random.choice(garajes)
        try:
            f["salud"] = max(1.0, float(f.get("salud", 100)) * (1.0 - AJ("garaje_dano") / 100.0))
        except (TypeError, ValueError):
            pass
        l = self.lugares.get(pid)
        nombre = f.get("nombre") or (self.modelos.get(f.get("modelo")) or {}).get("nombre") or tr("tu vehículo")
        self.son("movil", cat="interfaz", vol=0.6)
        self.decir(AJ.frase("frases_garaje", casa=l.nombre if l else tr("tu casa"), vehiculo=nombre))
        if int(getattr(self.j, "seguro_desde", 0) or 0) > 0:
            self.mcj()["parte"] = {"dia": self.dia, "euros": random.randint(*sorted((AJ.entero("seguro_min"), AJ.entero("seguro_max")))), "vehiculo": nombre}
        else:
            self.decir(AJ.frase("frases_sin_seguro"))

    def cl_parte(self):
        p = self.mcj().get("parte")
        return p if isinstance(p, dict) else None

    def cl_cobrar_parte(self, inflar=False):
        """Reclamas al seguro lo de la gota fría: lo justo, o hinchado, con el riesgo de que te pillen."""
        p = self.cl_parte()
        if p is None:
            return tr("No tienes ningún parte pendiente.")
        self.mcj()["parte"] = None
        euros = int(p.get("euros", 0))
        if inflar:
            if random.random() * 100 < AJ("inflar_pillado_pct"):
                multa = AJ.entero("inflar_multa")
                self.j.dinero = max(0, self.j.dinero - multa)
                self.son("error", cat="interfaz")
                return AJ.frase("frases_seguro_inflar_mal", euros=multa)
            euros = int(euros * AJ("inflar_factor"))
            self.dar_dinero(euros)
            return AJ.frase("frases_seguro_inflar_ok", euros=euros)
        self.dar_dinero(euros)
        return AJ.frase("frases_seguro_ok", euros=euros)

    # ------------------------------------------------------------------ los carteristas
    def cl_carteristas(self, dt, prob):
        """Entre mucha gente, en verano o en las fiestas, un carterista te puede quitar algo de dinero."""
        if prob <= 0 or self.j.veh or self.j.dinero <= 0 or self.transicion or self.mundo.tipo in ("mar", "recinto"):
            return
        self._cl_tc = getattr(self, "_cl_tc", AJ("carterista_cada")) - dt
        if self._cl_tc > 0:
            return
        self._cl_tc = AJ("carterista_cada") * random.uniform(0.7, 1.3)
        x, y = self.pos()
        gente = sum(1 for q in self.personas if q.tipo == "civil" and not q.muerto and q.dist(x, y) < 12)
        if gente < AJ("carterista_gente") or random.random() * 100 >= prob:
            return
        euros = min(self.j.dinero, random.randint(*sorted((AJ.entero("carterista_min"), AJ.entero("carterista_max")))))
        if euros <= 0:
            return
        self.j.dinero -= euros
        self.son("carterista_tiron", cat="efectos", vol=0.8)
        self.decir(AJ.frase("frases_carterista", euros=euros), True)
