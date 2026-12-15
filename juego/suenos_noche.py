"""Los sueños al dormir: lo que sueñas cuando te acuestas, que se oye y, si quieres, se juega (foro, mensajes 1151 y 1152).

Nada tiene que ver con suenos.py, que son las metas de la gente. Aquí, al dormir unas horas (Partida.pasar_horas con
dormir=True, que emite «pasar_horas»), a veces sueñas. El sueño se elige por su tono (agradable, pesadilla, sin lógica y,
con el contenido para adultos, erótico, nunca explícito), por el sitio donde duermes y por tu vida (pareja, hijos, perro,
cárcel...), y se vive de una de dos formas:

- **Escena** (suenos_noche_escena.PantallaSueno): se cuenta paso a paso, con sus sonidos y sus elecciones, encima de la
  partida, que no se toca: solo se lee de ella.
- **En el mundo** (suenos_noche_mundo.py): una partida aparte, copia de la tuya con lo del sueño (otra localidad, de
  noche, con la policía detrás, con una pistola...), en la que juegas libre. Al despertar se vuelve a la partida de
  verdad tal como estaba al dormirte.

Nada de lo soñado cuenta: ni el dinero, ni la búsqueda, ni la salud, ni las relaciones, ni lo que se guarda. Lo único
que queda es lo que se apunta en j.suenos_noche (qué soñaste y cuándo, y tu diario de sueños) y, con la opción «Al
despertar, el sueño se nota», un poco de ánimo. Guardar soñando guarda la partida de verdad (real_para_guardar).

Subsistema p.sis.suenos_noche. El sueño no empieza en el mismo momento de dormir: el menú que te acuesta aún tiene que
hablar. Se apunta una TareaSueno en app.tareas_fondo, que espera unos segundos a que vuelvas al juego. Los números, las
frases, los sueños, los ruidos que despiertan y los giros sin lógica están en data/datos/suenos_noche.json y en el
editor. Solo sin conexión: en un servidor, o jugando con amigos, no se sueña.
"""
import copy
import random

from . import registro
from . import suenos_noche_escena, suenos_noche_mundo      # se importan entre sí: lo suyo solo se usa dentro de las funciones
from .ajustes import Ajustes
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_suenos_noche", {
    "prob_base": 35, "prob_siesta": 8, "horas_min": 4, "pocas": 0.4, "muchas": 2, "espera_inicio": 3, "espera_max": 20,
    "peso_agradable": 45, "peso_pesadilla": 30, "peso_raro": 25, "peso_erotico": 20, "erotico_a_menudo": 2,
    "pesadilla_animo_bajo": 2, "pesadilla_calle": 1.5, "humedo_pct": 35, "corte_normal": 30, "corte_pocos": 12, "corte_muchos": 55,
    "corte_min_pct": 35, "ruido_pct": 15, "giro_pct": 25, "giros_max": 2, "no_repetir_dias": 10, "max_segundos_mundo": 240,
    "max_segundos_escena": 150, "pausa_eleccion": 2, "animo_agradable": 4, "animo_pesadilla": 5, "suciedad_humedo": 15,
    "pareja_real_pct": 60, "diario_max": 20, "giro_cada": 30,
}, {
    "frases_empieza": [tr("Cierras los ojos y, poco a poco, empiezas a soñar."), tr("El sueño te lleva sin que te des cuenta.")],
    "frases_preguntar": [tr("Empiezas a soñar. ¿Qué haces?")],
    "frases_despertar_suave": [tr("Te despiertas despacio. Solo era un sueño.")],
    "frases_despertar_corte": [tr("Te despiertas de golpe, sin saber cómo acababa.")],
    "frases_despertar_muerte": [tr("Te despiertas de un salto, empapad[o|a] en sudor. Estás viv[o|a]: solo era una pesadilla.")],
    "frases_despertar_ruido": [tr("{ruido} Te despierta y el sueño se deshace.")],
    "frases_despertar_humedo": [tr("Te despiertas acalorad[o|a], con las sábanas revueltas y una sonrisa tonta. Toca cambiarlas y darte una ducha.")],
    "frases_al_despertar": [tr("Al despertar:")],
    "frases_no_guardar": [tr("Estás soñando: se guarda tu partida de verdad, tal como estaba al dormirte, no lo que pasa en el sueño.")],
    "destinos_sueno": [tr("Monteferro"), tr("San Lucero"), tr("una isla sin nombre")],
    "nombres_hijos_h": [tr("Pablo"), tr("Hugo")],
    "nombres_hijos_m": [tr("Lucía"), tr("Alba")],
    "nombres_sueno_h": [tr("Andrés"), tr("Bruno")],
    "nombres_sueno_m": [tr("Irene"), tr("Marta")],
}, cero=("prob_siesta", "peso_agradable", "peso_pesadilla", "peso_raro", "peso_erotico", "humedo_pct", "corte_normal", "corte_pocos",
         "corte_muchos", "corte_min_pct", "ruido_pct", "giro_pct", "giros_max", "no_repetir_dias", "animo_agradable", "animo_pesadilla",
         "suciedad_humedo", "pareja_real_pct", "espera_inicio"))

TONOS = ("agradable", "pesadilla", "raro", "erotico")
CLASES = ("escena", "mundo", "recuerdo")
FINALES = ("suave", "corte", "muerte", "ruido", "humedo")
DONDE = ("casa", "hotel", "calle", "coche", "carcel", "carretera")
REQUIERE = ("pareja", "sin_pareja", "hijos", "sin_hijos", "perro", "banda", "ex", "carcel")
PERSONAS = ("pareja", "ex", "desconocida")
SONIDO_FINAL = {"suave": "sueno_salir", "corte": "sueno_sobresalto", "muerte": "sueno_sobresalto", "ruido": "sueno_salir", "humedo": "sueno_salir"}
BUCLE_TONO = {"agradable": "amb_sueno", "erotico": "amb_sueno", "pesadilla": "amb_pesadilla", "raro": "amb_sueno"}
NOMBRES_TONO = {"agradable": tr("un sueño bonito"), "pesadilla": tr("una pesadilla"), "raro": tr("un sueño sin pies ni cabeza"), "erotico": tr("un sueño erótico")}
NOMBRES_FINAL = {"suave": tr("te despertaste con calma"), "corte": tr("te despertaste de golpe"), "muerte": tr("te despertaste de un salto"),
                 "ruido": tr("te despertó un ruido"), "humedo": tr("te despertaste acalorad[o|a]")}


def _n(x, serie=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return serie


def _lista(x):
    return [v for v in x if isinstance(v, dict)] if isinstance(x, list) else []


def catalogo(p):
    """Los sueños de los datos que se pueden soñar en esta partida: los que dicen bien su tono y su clase, con pasos, y
    cuyo mundo (localidad, vehículo, arma) existe. Los demás se apartan y quedan en el registro."""
    out = []
    for s in _lista(p.datos.get("suenos_noche")):
        if not s.get("id") or s.get("tono") not in TONOS or s.get("clase", "escena") not in CLASES:
            continue
        if s.get("clase", "escena") != "recuerdo" and not _lista(s.get("pasos")):
            continue
        m = s.get("mundo") if isinstance(s.get("mundo"), dict) else {}
        malo = ((m.get("mapa") and m["mapa"] not in p.mapas) or (m.get("vehiculo") and m["vehiculo"] not in p.modelos)
                or (m.get("arma") and m["arma"] not in p.armas_d) or (m.get("enemigo_arma") and m["enemigo_arma"] not in p.armas_d))
        if malo:
            registro.aviso("suenos", f"Sueño apartado: su mundo pide algo que no existe ({s['id']})")
            continue
        out.append(s)
    return out


def _hijos(p):
    """Tus hijos, solo leyéndolos: Partida.fam_hijos completa la ficha de la familia, y un sueño no cambia nada."""
    f = p.j.familia if isinstance(getattr(p.j, "familia", None), dict) else {}
    return [h for h in (f.get("hijos") or []) if isinstance(h, dict)]


def _ruidos(p):
    return [r for r in _lista(p.datos.get("ruidos_despertar")) if r.get("texto")]


def _giros(p):
    return [g for g in _lista(p.datos.get("giros_sueno")) if g.get("texto")]


def _elegir_peso(items, peso, rng):
    items = [x for x in items if peso(x) > 0]
    if not items:
        return None
    total = sum(peso(x) for x in items)
    r = rng.uniform(0, total)
    for x in items:
        r -= peso(x)
        if r <= 0:
            return x
    return items[-1]


def huecos(texto, ctx):
    """Rellena los huecos de una frase de sueño: {pareja}, {hijo1}, {hijo2}, {destino}, {lugar}, {localidad}, {nombre},
    {perro}, {ruido}, y las marcas de la otra persona ({p:él|ella}) y del primer hijo ({h:él|ella}). Las del protagonista
    ([o|a]) se resuelven al decirlo."""
    t = str(texto or "")
    for marca, clave in (("{p:", "pareja_genero"), ("{h:", "hijo1_genero")):
        while marca in t:
            i = t.index(marca)
            j = t.find("}", i)
            if j < 0:
                break
            formas = t[i + len(marca):j].split("|")
            forma = formas[-1] if ctx.get(clave) == "m" else formas[0]
            t = t[:i] + forma + t[j + 1:]
    for k in ("pareja", "hijo1", "hijo2", "destino", "lugar", "localidad", "nombre", "perro", "ruido"):
        t = t.replace("{" + k + "}", str(ctx.get(k, "")))
    return t


@registrar
class SuenosNoche(Subsistema):
    nombre = "suenos_noche"

    def conectar(self, eventos):
        eventos.escuchar("pasar_horas", self._al_pasar_horas)
        eventos.escuchar("tiempo", self._al_tiempo)

    # ------------------------------------------------------------------ cuándo se sueña
    def activo(self):
        p = self.p
        return (p.cfg["suenos_noche"] != "no" and not getattr(p, "en_servidor", False) and not p.online_activo())

    def mundo_activo(self):
        """El sueño en el mundo en curso, si esta partida es la del sueño; si no, None."""
        est = getattr(self.p.app, "sueno_mundo", None)
        return est if est is not None and est.get("partida") is self.p else None

    def sonando(self):
        """¿Estás soñando ahora, en una escena o en el mundo?"""
        return self.mundo_activo() is not None or any(isinstance(x, suenos_noche_escena.PantallaSueno) for x in self.p.app.pila)

    def pendiente(self):
        return any(isinstance(t, TareaSueno) for t in getattr(self.p.app, "tareas_fondo", ()))

    def donde(self):
        """Dónde duermes: casa, hotel, calle, coche, cárcel o carretera (el área de descanso de un viaje)."""
        p = self.p
        if p.jus_preso():
            return "carcel"
        if p.j.veh is not None:
            return "coche"
        if any(getattr(x, "admite_sueno", False) for x in p.app.pila):
            return "carretera"
        l = p.lugar_act if not isinstance(p.lugar_act, str) else p.lug(p.lugar_act)
        if l is not None and getattr(l, "tipo", "") == "hotel":
            return "hotel"
        x0, y0 = p.pos()
        for ident in p.j.propiedades:
            c = p.lugares.get(ident)
            if c is not None and c.mapa == p.mundo.id and ((c.x - x0) ** 2 + (c.y - y0) ** 2) ** 0.5 < 25:
                return "casa"
        return "casa" if l is not None and getattr(l, "tipo", "") == "casa" else "calle"

    def _al_pasar_horas(self, horas, dormir=False):
        if not dormir or not self.activo() or self.sonando() or self.pendiente():
            return
        suenos_noche_mundo.limpiar_abandonado(self.p.app)
        if getattr(self.p.app, "sueno_mundo", None) is not None:
            return                                                # dentro de un sueño no se sueña
        ficha = self.tirar(horas)
        if ficha is not None:
            app = self.p.app
            if not hasattr(app, "tareas_fondo"):
                app.tareas_fondo = []
            app.tareas_fondo.append(TareaSueno(self, ficha, self.donde()))

    def probabilidad(self, horas):
        """El tanto por ciento de soñar algo esta vez."""
        p, j = self.p, self.p.j
        cuantos = p.cfg["suenos_noche"]
        if cuantos == "cada_noche":
            return 100.0
        prob = AJ("prob_base") if horas >= AJ("horas_min") else AJ("prob_siesta")
        prob *= {"pocas": AJ("pocas"), "muchas": AJ("muchas")}.get(cuantos, 1.0)
        calidad = _n(getattr(getattr(j, "vida_mas", None), "sueno", 1.0), 1.0)
        if calidad < 0.5:
            prob *= 1.3                                           # se sueña más cuando se duerme mal
        if j.animo < 30:
            prob *= 1.2
        if j.efectos:
            prob *= 1.3                                           # lo que llevas encima, o el café
        return min(100.0, prob)

    def tirar(self, horas, rng=random):
        """Si esta noche sueñas, el sueño; si no, None."""
        j = self.j
        if j.suenos_noche.ultima == self.p.dia:
            return None
        if rng.uniform(0, 100) >= self.probabilidad(horas):
            return None
        return self.elegir(rng=rng)

    def pesos_tono(self, donde=None):
        p, cfg = self.p, self.p.cfg
        donde = donde or self.donde()
        pes = {"normal": 1.0, "pocas": AJ("pocas"), "muchas": AJ("muchas"), "no": 0.0}.get(cfg["suenos_pesadillas"], 1.0)
        if p.j.animo < 30:
            pes *= AJ("pesadilla_animo_bajo")
        if donde in ("calle", "carcel"):
            pes *= AJ("pesadilla_calle")
        if p.j.efectos:
            pes *= 1.5
        ero = 0.0
        if cfg["adultos"] and cfg["suenos_eroticos"] != "no":
            ero = AJ("peso_erotico") * (AJ("erotico_a_menudo") if cfg["suenos_eroticos"] == "a_menudo" else 1.0)
        return {"agradable": AJ("peso_agradable"), "pesadilla": AJ("peso_pesadilla") * pes, "raro": AJ("peso_raro"), "erotico": ero}

    def adultos_permite(self, s):
        """Un sueño para adultos, solo con el contenido para adultos; uno erótico, además, con los sueños eróticos."""
        cfg = self.p.cfg
        if s.get("adultos") or s.get("tono") == "erotico":
            return bool(cfg["adultos"]) and not (s.get("tono") == "erotico" and cfg["suenos_eroticos"] == "no")
        return True

    def cumple(self, s, donde):
        p, j = self.p, self.p.j
        if not self.adultos_permite(s):
            return False
        if s.get("tono") == "pesadilla" and p.cfg["suenos_pesadillas"] == "no":
            return False
        lugares = [x for x in (s.get("donde") or []) if x in DONDE]
        if lugares and donde not in lugares:
            return False
        req = s.get("requiere") or ""
        hijos = bool(_hijos(p))
        ex = any(isinstance(r, dict) and r.get("estado") == "ex" for r in (j.relaciones.values() if isinstance(j.relaciones, dict) else ()))
        ok = {"pareja": bool(j.pareja), "sin_pareja": not j.pareja, "hijos": hijos, "sin_hijos": not hijos, "perro": bool(j.perro),
              "banda": j.banda > 0, "ex": ex, "carcel": p.jus_preso()}
        if req in ok and not ok[req]:
            return False
        if s.get("clase") == "recuerdo" and not self._mision_para_recuerdo(random.Random(0)):
            return False
        visto = j.suenos_noche.vistos.get(s["id"]) if isinstance(j.suenos_noche.vistos, dict) else None
        return not (isinstance(visto, (int, float)) and AJ("no_repetir_dias") and p.dia - visto < AJ("no_repetir_dias"))

    def elegir(self, tono=None, rng=random, donde=None):
        """Un sueño para esta noche: primero el tono, por sus pesos; luego uno de ese tono que valga aquí. Si de ese tono
        no hay ninguno, de cualquier otro que valga."""
        donde = donde or self.donde()
        todos = [s for s in catalogo(self.p) if self.cumple(s, donde)]
        if not todos:
            return None
        pesos = self.pesos_tono(donde)
        if tono is None:
            tonos = [t for t in TONOS if pesos.get(t, 0) > 0 and any(s["tono"] == t for s in todos)]
            tono = _elegir_peso(tonos, lambda t: pesos[t], rng)
        candidatos = [s for s in todos if s["tono"] == tono] or [s for s in todos if pesos.get(s["tono"], 0) > 0]
        return _elegir_peso(candidatos, lambda s: max(0.0, _n(s.get("peso"), 1.0)), rng)

    # ------------------------------------------------------------------ lo que se cuenta en el sueño
    def _persona(self, cual, rng):
        """(nombre, género) de la otra persona del sueño: tu pareja, tu ex o alguien inventado que te atraiga."""
        p, j = self.p, self.p.j
        pid = ""
        if cual == "pareja" and j.pareja and rng.uniform(0, 100) < AJ("pareja_real_pct"):
            pid = j.pareja
        elif cual == "ex":
            exs = [k for k, r in (j.relaciones.items() if isinstance(j.relaciones, dict) else ()) if isinstance(r, dict) and r.get("estado") == "ex"]
            pid = rng.choice(sorted(exs)) if exs else ""
        pers = p.persona_social(pid) if pid else None
        if pers and pers.get("nombre"):
            return pers["nombre"], pers.get("genero", "m")
        pref = p.cfg["atraccion"]
        g = "m" if pref == "mujeres" else "h" if pref == "hombres" else rng.choice(("h", "m"))
        return AJ.frase("nombres_sueno_" + g, rng=rng), g

    def contexto(self, ficha, donde, rng=random):
        """Lo que se pone en los huecos de las frases de este sueño."""
        p, j = self.p, self.p.j
        nombre, g = self._persona(ficha.get("persona") or "pareja", rng)
        hijos = [h for h in _hijos(p) if h.get("nombre")]
        if len(hijos) < 2:
            inventados = [{"nombre": AJ.frase("nombres_hijos_" + g2, rng=rng), "genero": g2} for g2 in (rng.choice(("h", "m")), rng.choice(("h", "m")))]
            hijos = (hijos + inventados)[:2]
            if hijos[0]["nombre"] == hijos[1]["nombre"]:
                hijos[1] = {"nombre": AJ.frase("nombres_hijos_" + ("m" if hijos[0]["genero"] == "h" else "h"), rng=rng),
                            "genero": "m" if hijos[0]["genero"] == "h" else "h"}
        localidades = [m for m in p.mapas.values() if getattr(m, "tipo", "") in ("ciudad", "pueblo") and not getattr(m, "epoca", None)]
        loc = rng.choice(localidades) if localidades else p.mundo
        sitios = [l for l in loc.lugares.values() if getattr(l, "nombre", "")]
        return {"pareja": nombre, "pareja_genero": g, "hijo1": hijos[0]["nombre"], "hijo1_genero": hijos[0].get("genero", "h"),
                "hijo2": hijos[1]["nombre"], "destino": AJ.frase("destinos_sueno", rng=rng), "localidad": loc.nombre,
                "lugar": rng.choice(sitios).nombre if sitios else loc.nombre, "nombre": j.nombre,
                "perro": j.perro or tr("un perro que no conoces"), "ruido": "", "donde": donde, "ultimo": ""}

    def _mision_para_recuerdo(self, rng):
        """(misión, líneas) de una misión hecha con una conversación de al menos tres frases, o None."""
        por_id = {m.get("id"): m for m in self.p.datos.get("misiones", []) if isinstance(m, dict)}
        hechas = [por_id[c] for c in self.p.completadas if c in por_id]
        rng.shuffle(hechas)
        for m in hechas:
            for paso in m.get("pasos") or []:
                lineas = [l for l in (paso.get("lineas") or []) if isinstance(l, (list, tuple)) and len(l) == 2] if isinstance(paso, dict) and paso.get("tipo") == "dialogo" else []
                if len(lineas) >= 3:
                    return m, lineas
        return None

    def pasos_recuerdo(self, ficha, rng=random):
        """Los pasos de un sueño de recuerdo: unas frases de una misión que ya hiciste, y alguien que dice lo que no dijo."""
        hallado = self._mision_para_recuerdo(rng)
        if hallado is None:
            return list(_lista(ficha.get("pasos")))
        m, lineas = hallado
        i = rng.randrange(0, max(1, len(lineas) - 2))
        trozo = lineas[i:i + rng.randint(3, 5)]
        quienes = sorted({str(q) for q, _ in lineas if str(q) not in ("Narrador", tr("Narrador"))})
        pasos = [{"texto": tr("Sueñas con algo que ya pasó: {titulo}.").format(titulo=m.get("titulo") or m.get("id"))}]
        for k, (quien, texto) in enumerate(trozo):
            if k == len(trozo) - 1 and len(quienes) > 1:
                otro = rng.choice([q for q in quienes if q != quien] or quienes)
                pasos.append({"texto": tr("{quien}, con la voz de {otro}: {texto}").format(quien=quien, otro=otro, texto=texto), "giro": True})
            else:
                pasos.append({"texto": texto if quien in ("Narrador", tr("Narrador")) else f"{quien}: {texto}"})
        return pasos + list(_lista(ficha.get("pasos")))

    def corte_pct(self):
        return {"normal": AJ("corte_normal"), "pocos": AJ("corte_pocos"), "muchos": AJ("corte_muchos"), "no": 0.0}.get(self.p.cfg["suenos_cortes"], 0.0)

    def giro(self, rng=random):
        """Un giro sin lógica, si toca, o None."""
        if not self.p.cfg["suenos_sin_logica"] or rng.uniform(0, 100) >= AJ("giro_pct"):
            return None
        return rng.choice(_giros(self.p)) if _giros(self.p) else None

    def texto_giro(self, g, ctx):
        t = g.get("texto_adultos") if self.p.cfg["adultos"] and g.get("texto_adultos") else g.get("texto")
        return huecos(t, ctx)

    def ruido(self, donde, rng=random):
        """Un ruido de los que despiertan, de los que valen donde duermes y con el tiempo de ahora, o None."""
        lluvia = bool(getattr(self.p, "lluvia", False))
        vale = [r for r in _ruidos(self.p) if (not r.get("donde") or donde in r["donde"]) and (r.get("lluvia") is None or bool(r["lluvia"]) == lluvia)]
        return _elegir_peso(vale, lambda r: max(0.0, _n(r.get("peso"), 1.0)), rng)

    def final_de(self, pedido, rng=random):
        """El final de verdad de un sueño, según las opciones: lo húmedo solo con adultos y a veces; los cortes, si están."""
        cfg = self.p.cfg
        if pedido == "humedo":
            if not (cfg["adultos"] and cfg["suenos_eroticos"] != "no" and cfg["suenos_humedos"] and rng.uniform(0, 100) < AJ("humedo_pct")):
                pedido = "suave"
        if pedido == "corte" and cfg["suenos_cortes"] == "no":
            pedido = "suave"
        if pedido == "ruido" and not cfg["suenos_ruidos"]:
            pedido = "suave"
        if pedido in ("suave", "corte") and cfg["suenos_ruidos"] and rng.uniform(0, 100) < AJ("ruido_pct"):
            pedido = "ruido"
        return pedido if pedido in FINALES else "suave"

    # ------------------------------------------------------------------ empezar a soñar
    def sonar(self, ident=None, modo=None, mundo=None, donde=None, rng=random):
        """Empieza un sueño ya mismo: el que se diga o uno al azar. modo: jugar, solo o preguntar (lo de las opciones si no
        se dice); mundo=False lo cuenta aunque sea de los que se juegan en el mundo. Devuelve True si ha empezado."""
        p = self.p
        donde = donde or self.donde()
        if ident:
            ficha = next((s for s in catalogo(p) if s["id"] == ident), None)
            if ficha is not None and not self.adultos_permite(ficha):
                ficha = None                                      # sin el contenido para adultos, nunca uno erótico
        else:
            ficha = self.elegir(rng=rng, donde=donde)
        if ficha is None or not self.activo():
            return False
        modo = modo or p.cfg["suenos_modo"]
        ctx = self.contexto(ficha, donde, rng)
        ctx["ultimo"] = p.app.voz.ultimo() or ""
        if modo == "preguntar":
            self._preguntar(ficha, ctx, mundo)
            return True
        return self._empezar(ficha, ctx, modo, mundo)

    def sonar_ficha(self, ficha, donde):
        """Empieza el sueño ya elegido al dormirte (TareaSueno)."""
        ctx = self.contexto(ficha, donde)
        ctx["ultimo"] = self.p.app.voz.ultimo() or ""
        modo = self.p.cfg["suenos_modo"]
        if modo == "preguntar":
            self._preguntar(ficha, ctx, None)
            return True
        return self._empezar(ficha, ctx, modo)

    def _preguntar(self, ficha, ctx, mundo):
        app = self.p.app
        app.son("sueno_entrar")

        def con(modo):
            def f():
                app.cerrar(m)
                self._empezar(ficha, ctx, modo, mundo)
            return f

        def nada():
            app.cerrar(m)
            self.apuntar(ficha, "suave", recordado=False)
            app.decir(tr("Dejas que el sueño pase sin recordarlo."), True)
        m = Menu(app, AJ.frase("frases_preguntar"), [
            Opcion(tr("Vivirlo"), con("jugar"), ayuda=tr("Vives el sueño: eliges lo que haces en él y, si es de los que pasan en la calle, lo juegas. Nada de lo que pase cuenta en tu partida.")),
            Opcion(tr("Que se sueñe solo"), con("solo"), ayuda=tr("El sueño se cuenta solo, paso a paso, y el juego elige por ti. Espacio lo para y Escape te despierta.")),
            Opcion(tr("Despertar sin recordarlo"), nada, ayuda=tr("No sueñas nada que recuerdes: sigues como estabas."))], escapable=False)
        app.abrir(m)

    def puede_mundo(self):
        return suenos_noche_mundo.puede(self.p)

    def _empezar(self, ficha, ctx, modo, mundo=None):
        p = self.p
        if ficha.get("clase") == "recuerdo":
            ficha = dict(ficha, pasos=self.pasos_recuerdo(ficha))
        en_mundo = (ficha.get("clase") == "mundo" and isinstance(ficha.get("mundo"), dict) and modo == "jugar"
                    and p.cfg["suenos_mundo"] and mundo is not False and self.puede_mundo())
        registro.info("suenos", "Empieza un sueño", id=ficha["id"], tono=ficha["tono"], en_mundo=en_mundo, modo=modo)
        if en_mundo:
            return suenos_noche_mundo.entrar(self, ficha, ctx)
        p.app.abrir(suenos_noche_escena.PantallaSueno(p.app, self, ficha, ctx, "solo" if modo == "solo" else "jugar"))
        return True

    # ------------------------------------------------------------------ despertar
    def apuntar(self, ficha, final, recordado=True, ctx=None):
        """Lo único que queda de un sueño en la partida de verdad: que lo soñaste, cuándo y, con la opción, en tu diario."""
        p, st = self.p, self.j.suenos_noche
        if not isinstance(st.vistos, dict):
            st.vistos = {}
        st.vistos[ficha["id"]] = p.dia
        st.ultima = p.dia
        if not recordado:
            return
        st.noches = int(_n(st.noches)) + 1
        if p.cfg["suenos_diario"]:
            texto = huecos(ficha.get("resumen") or ficha.get("nombre") or "", ctx or {})
            st.diario = (list(st.diario) if isinstance(st.diario, list) else []) + [
                {"dia": p.dia, "id": ficha["id"], "nombre": huecos(ficha.get("nombre", ""), ctx or {}), "tono": ficha.get("tono", ""), "final": final, "texto": texto}]
            st.diario = st.diario[-max(1, AJ.entero("diario_max")):]

    def contar_despertar(self, ficha, final, ctx, sonido=True):
        """Al acabar el sueño, en la partida de verdad: el sonido y la frase de cómo despiertas, lo que se dijo al dormir,
        y lo que queda (j.suenos_noche y, con la opción, el ánimo)."""
        p = self.p
        if sonido:
            p.app.son(SONIDO_FINAL.get(final, "sueno_salir"))
        if final == "ruido":
            r = ctx.get("_ruido") or self.ruido(ctx.get("donde") or self.donde())
            if r is not None and r.get("sonido") and r["sonido"] in p.mez.sonidos:
                p.app.mez.sonar(r["sonido"], cat="interfaz", vol=0.7)
            texto = AJ.frase("frases_despertar_ruido", ruido=huecos(r["texto"], ctx) if r else "")
        else:
            texto = AJ.frase("frases_despertar_" + final)
        if ctx.get("ultimo"):
            texto += " " + AJ.frase("frases_al_despertar") + " " + ctx["ultimo"]
        self.apuntar(ficha, final, ctx=ctx)
        if p.cfg["suenos_huella"] == "animo":
            if ficha.get("tono") == "pesadilla" or final == "muerte":
                p.cambiar_animo(-AJ("animo_pesadilla"))
            elif ficha.get("tono") in ("agradable", "erotico"):
                p.cambiar_animo(AJ("animo_agradable"))
            if final == "humedo":
                p.j.suciedad = min(100.0, p.j.suciedad + AJ("suciedad_humedo"))
        p.app.decir(texto, True)
        registro.info("suenos", "Despiertas", id=ficha["id"], final=final)

    # ------------------------------------------------------------------ soñando en el mundo
    def _al_tiempo(self, minutos, dt):
        est = getattr(self.p.app, "sueno_mundo", None)
        if est is None:
            return
        if est.get("partida") is self.p:
            suenos_noche_mundo.vigilar(self.p, est, dt)
        else:
            suenos_noche_mundo.limpiar_abandonado(self.p.app)      # se cargó otra partida en pleno sueño

    def interceptar(self, que, motivo=""):
        """Soñando en el mundo, lo que acabaría tu partida (morir, la detención, una sobredosis, una misión fallida) acaba
        el sueño: te despiertas. Devuelve True si era un sueño y quien llama no debe seguir."""
        est = self.mundo_activo()
        if est is None:
            return False
        final = {"muerte": "muerte", "sobredosis": "muerte"}.get(que, "corte")
        suenos_noche_mundo.despertar(self.p, final, que)
        return True

    def real_para_guardar(self):
        """Soñando en el mundo, la partida de verdad (lo que se guarda); si no, None."""
        est = self.mundo_activo()
        if est is None:
            return None
        return copy.deepcopy(est["real"])

    def objetivo_txt(self):
        est = self.mundo_activo()
        if est is None:
            return ""
        obj = huecos((est["ficha"].get("mundo") or {}).get("objetivo") or "", est["ctx"])
        return tr("Estás soñando: {objetivo}").format(objetivo=obj or tr("haz lo que quieras; despertarás solo, o desde la pausa, con Despertar ahora."))

    def despertar_ahora(self):
        """Desde la pausa: te despiertas ya, con calma."""
        if self.mundo_activo() is not None:
            suenos_noche_mundo.despertar(self.p, "suave", "pausa")

    def aviso_guardar(self, antes=""):
        """Soñando en el mundo, lo que se dice al guardar: que se guarda la partida de verdad."""
        return antes + AJ.frase("frases_no_guardar") if self.mundo_activo() is not None else ""

    def opciones_pausa(self, cerrar):
        if self.mundo_activo() is None:
            return []

        def f():
            cerrar()
            self.despertar_ahora()
        return [Opcion(tr("Despertar ahora"), f, ayuda=tr("Estás soñando. Te despiertas ya, en tu partida de verdad, tal como estaba al dormirte."))]

    # ------------------------------------------------------------------ el móvil
    def diario_txt(self):
        st = self.j.suenos_noche
        d = st.diario if isinstance(st.diario, list) else []
        if not d:
            return tr("No recuerdas ningún sueño todavía.")
        partes = [tr("Has soñado {n} noches.").format(n=int(_n(st.noches)))]
        for x in reversed(d):
            if isinstance(x, dict):
                partes.append(tr("Día {dia}: {nombre}, {tono}; {final}. {texto}").format(
                    dia=x.get("dia", "?"), nombre=x.get("nombre", ""), tono=NOMBRES_TONO.get(x.get("tono"), ""),
                    final=NOMBRES_FINAL.get(x.get("final"), ""), texto=x.get("texto", "")))
        return " ".join(partes)

    def opciones_movil(self, Opcion):
        p = self.p
        if p.cfg["suenos_noche"] == "no" or getattr(p, "en_servidor", False):
            return []
        return [Opcion(tr("Tus sueños: lo que recuerdas de lo que has soñado"), lambda: p.app.decir(self.diario_txt(), True),
                       ayuda=tr("Lo que has soñado las últimas noches, de lo último a lo primero: qué fue, de qué tono y cómo despertaste. "
                                "Con la opción del diario de sueños apagada, no se apunta nada."))]


class TareaSueno:
    """Espera a que vuelvas al juego tras acostarte y empieza el sueño (app.tareas_fondo: un paso por fotograma)."""
    FPS = 60.0

    def __init__(self, sis, ficha, donde):
        self.sis, self.p, self.ficha, self.donde = sis, sis.p, ficha, donde
        self.n = 0
        pila = sis.p.app.pila
        self.origen = pila[-1] if pila and type(pila[-1]) is Menu else None    # el menú desde el que te has acostado, si lo hay

    def paso_fondo(self):
        """True cuando ya ha hecho lo suyo (o se descarta)."""
        app = self.p.app
        if app.partida is not self.p or not self.sis.activo():
            return True
        if self.donde == "carcel" and not self.p.jus_preso():
            return True          # te dormiste en la celda y esa mañana saliste: el sueño se queda dentro, no empieza en la puerta
        self.n += 1
        t = self.n / self.FPS
        if t < AJ("espera_inicio"):
            return False
        cima = app.pila[-1] if app.pila else None
        # sobre el juego, o sobre el menú desde el que te acostaste; no encima de otro que hayas abierto luego (la lotería de un bar)
        libre = cima is self.p or (cima is not None and cima is self.origen) or getattr(cima, "admite_sueno", False)
        if not libre:
            return t >= AJ("espera_max")
        self.sis.sonar_ficha(self.ficha, self.donde)
        return True


# ------------------------------------------------------------------ las opciones
def opciones(lista_p, si_no, D):
    """Las opciones de los sueños, en Vida, reputación y consecuencias (menus_opciones.py)."""
    dep = D("suenos_noche", cuando=lambda c: c["suenos_noche"] != "no")
    return [
        lista_p("suenos_noche", tr("Sueños al dormir"),
                {"normal": tr("a veces"), "pocas": tr("pocas veces"), "muchas": tr("a menudo"), "cada_noche": tr("cada noche"), "no": tr("no")},
                tr("Al dormir unas horas, a veces sueñas: un sueño bonito, una pesadilla, uno sin pies ni cabeza y, con el contenido para adultos, alguno erótico. "
                   "En el sueño pasan cosas y tú haces cosas: eliges, y en algunos juegas de verdad, en la calle, al volante o en un tiroteo. Nada de lo que sueñas "
                   "cuenta en tu partida: ni el dinero, ni la policía, ni la salud, ni lo que se guarda. Con a veces, que es lo de serie, sueñas en una de cada tres noches más o menos; "
                   "con pocas veces o a menudo, menos o más; con cada noche, siempre que duermes; con no, nunca. Se sueña más durmiendo mal. Solo jugando en solitario. "
                   "Cámbialo con las flechas izquierda y derecha.")),
        lista_p("suenos_modo", tr("Los sueños, cómo se viven"),
                {"jugar": tr("los vives tú"), "solo": tr("se sueñan solos"), "preguntar": tr("preguntar cada vez")},
                tr("Con los vives tú, que es lo de serie, eliges lo que haces en el sueño con las flechas e Intro, y los que pasan en la calle se juegan. "
                   "Con se sueñan solos, el sueño se cuenta solo, paso a paso, y el juego elige por ti: Espacio lo para. Con preguntar cada vez, al empezar a soñar "
                   "eliges si vivirlo, dejar que se sueñe solo o despertar sin recordarlo. En cualquier sueño, Escape para y F1 dice las teclas."), depende=dep),
        si_no("suenos_mundo", tr("Sueños que se juegan en la calle"),
              tr("Con sí, que es lo de serie, algunos sueños se juegan en el mundo: paseas por una calle cualquiera, te persigue la policía, hay un tiroteo, saltas en paracaídas "
                 "o llueve dinero. Es una copia de tu partida: al despertar, todo está como al dormirte. Si en ese momento no se puede (con una misión, en un servidor, "
                 "con la policía detrás...), se cuentan. Con no, todos los sueños se cuentan."), depende=dep),
        lista_p("suenos_pesadillas", tr("Pesadillas"), {"normal": tr("a veces"), "pocas": tr("pocas"), "muchas": tr("muchas"), "no": tr("ninguna")},
                tr("Cuántas de tus noches son pesadillas: caídas, persecuciones, el avión que cae. Con a veces, que es lo de serie, como salga; con pocas o muchas, "
                   "menos o más; con ninguna, nunca. Durmiendo en la calle o en la cárcel, o con el ánimo por los suelos, hay más."), depende=dep),
        si_no("suenos_sin_logica", tr("Sueños con giros sin lógica"),
              tr("Con sí, que es lo de serie, en mitad de un sueño a veces pasa algo sin lógica, como en los sueños de verdad: la calle se inunda, todos hablan con tu voz, "
                 "se hace de noche de golpe. Suena un remolino de notas al revés. Con no, cada sueño sigue su camino."), depende=dep),
        lista_p("suenos_cortes", tr("Sueños que se cortan de golpe"), {"normal": tr("a veces"), "pocos": tr("pocos"), "muchos": tr("muchos"), "no": tr("nunca")},
                tr("Como pasa al dormir, algunos sueños se cortan de golpe y te despiertas sin saber cómo acababan. Con a veces, que es lo de serie, de vez en cuando; "
                   "con pocos o muchos, menos o más; con nunca, cada sueño acaba con calma."), depende=dep),
        si_no("suenos_ruidos", tr("Ruidos que te despiertan"),
              tr("Con sí, que es lo de serie, a veces te despierta un ruido de donde duermes: un perro, el timbre, una alarma, un trueno si llueve, la sirena de la cárcel. "
                 "Con no, despiertas sin ruidos."), depende=dep),
        lista_p("suenos_huella", tr("Al despertar, el sueño se nota"), {"nada": tr("no, nada"), "animo": tr("sí, en el ánimo")},
                tr("Con no, nada, que es lo de serie, lo soñado no cambia nada de tu partida. Con sí, en el ánimo, un sueño bonito te levanta un poco el ánimo y una pesadilla "
                   "te lo baja; y tras un sueño húmedo, toca ducharse."), depende=dep),
        si_no("suenos_diario", tr("Diario de sueños"),
              tr("Con sí, que es lo de serie, lo que sueñas se apunta y lo repasas en el móvil, en Tus sueños. Con no, no se apunta nada."), depende=dep),
    ]


def opciones_adultos(lista_p, si_no, D):
    """Las de los sueños eróticos, en Contenido para adultos (menus_opciones.py)."""
    return [
        lista_p("suenos_eroticos", tr("Sueños eróticos"), {"a_veces": tr("a veces"), "a_menudo": tr("a menudo"), "no": tr("no")},
                tr("Con el contenido para adultos y los sueños al dormir, a veces sueñas algo erótico: una noche en la playa, alguien en el tren, una tormenta en el hotel. "
                   "Nunca es explícito: se cuenta con un fundido, entre personas adultas y con consentimiento. La otra persona es tu pareja o alguien que te atrae según Me atraen, "
                   "con protagonista hombre o mujer. Con a veces, que es lo de serie, de vez en cuando; con a menudo, más; con no, nunca."),
                depende=D("adultos", "suenos_noche", cuando=lambda c: c["adultos"] and c["suenos_noche"] != "no")),
        si_no("suenos_humedos", tr("Sueños húmedos"),
              tr("Con sí, que es lo de serie, algunos sueños eróticos acaban en un sueño húmedo: te despiertas acalorado o acalorada, con las sábanas revueltas. Nada explícito. "
                 "Con no, acaban con calma."),
              depende=D("adultos", "suenos_noche", "suenos_eroticos", cuando=lambda c: c["adultos"] and c["suenos_noche"] != "no" and c["suenos_eroticos"] != "no")),
    ]
