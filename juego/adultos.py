"""Contenido para mayores de 18 años: relaciones, compañía de pago, sustancias, adicción y trapicheo.

Solo funciona con la opción «Contenido para adultos» activada. Nada es explícito: las escenas
íntimas se resuelven con un fundido. Lo importante son las consecuencias: todo afecta al ánimo,
a la salud, a la reputación en la calle y a las relaciones.

El ánimo y la reputación existen siempre, con o sin esta opción, y también dependen del resto del juego.
"""
from .i18n import tr
import math
import random

from . import gente as G
from . import mundo as M
from . import suenos
from . import vida_protagonista as VP
from .ajustes import Ajustes

CAPACIDAD = 100         # unidades de mercancía que caben en la mochila

# Cómo se pasa cada efecto (issue 51): los números y las frases están en data/datos/sustancias.json, sección
# ajustes_sustancias; esto es solo la copia de serie por si faltan. Todo es inventado para el juego, sin dosis reales.
#   - Cada toma sube (subida_pct del tiempo, con subida_fuerza por ciento de su fuerza), llega a lo más fuerte y baja
#     (bajada_pct del tiempo, hasta bajada_fuerza por ciento). Después, si la sustancia lo tiene, el bajón de siempre.
#   - Lo afectado que vas, de 0 a 100, junta todas las tomas sin pasarse nunca de 100: cada una cubre una parte de lo
#     que queda. Con leve, moderado y severo se dice cómo vas; con severo no hay nada íntimo con nadie.
#   - Las mezclas: tomas activas de sustancias distintas con el mismo riesgo (mezcla del arquetipo). Con mezcla_aviso se
#     avisa; con mezcla_riesgo, al hospital, como una sobredosis.
AJS = Ajustes("ajustes_sustancias", {
    "leve": 15, "moderado": 35, "severo": 55, "subida_pct": 15, "bajada_pct": 35, "subida_fuerza": 50, "bajada_fuerza": 40,
    "mezcla_aviso": 3, "mezcla_riesgo": 4,
}, {
    "frases_nivel_0": [tr("Se te ha despejado la cabeza.")],
    "frases_nivel_1": [tr("Lo empiezas a notar: estás un poco tocad[o|a].")],
    "frases_nivel_2": [tr("Vas bastante afectad[o|a]: te cuesta concentrarte y moverte bien.")],
    "frases_nivel_3": [tr("Vas muy mal. Apenas controlas lo que haces: hoy no es momento de nada más que de estar a salvo.")],
    "frases_mezcla": [tr("Lo que llevas encima no se lleva bien con esto. Otra más y acabas en el hospital.")],
    "frases_sin_consentimiento": [tr("Vas demasiado afectad[o|a] para algo así. {n} no quiere seguir, y es lo justo.")],
    "frases_sin_consentimiento_solo": [tr("Vas demasiado afectad[o|a] para algo así. Ahora no.")],
})
NIVELES = (tr("despejad[o|a]"), tr("un poco tocad[o|a]"), tr("bastante afectad[o|a]"), tr("muy afectad[o|a]"))
FASES = {"subida": tr("subiendo"), "pico": tr("en lo más fuerte"), "bajada": tr("bajando"), "bajon": tr("bajón")}


def reparar_contacto(r):
    """Una relación de una partida guardada con los datos de su contacto (quien te dio su número) mal guardados: un
    texto, o un diccionario sin identificador. Los datos rotos se quitan, pero el nombre que se pueda leer se queda en la
    relación, para que se la siga nombrando por su nombre y no por su identificador (Adultos.nombre_social)."""
    c = r.get("contacto")
    if isinstance(c, dict) and c.get("id"):
        if c.get("perfil") and G.solo_nombre(c.get("nombre")):          # de Brava Cita, de antes de los apellidos: el de su perfil
            pf = next((x for x in VP.PERFILES if x.get("id") == c["perfil"]), {})
            c["nombre"] = G.con_apellido(c["nombre"], pf.get("apellido"), "perfil:{}".format(c["perfil"]))
        return
    if c is None:
        return
    nombre = c.get("nombre") if isinstance(c, dict) else c if isinstance(c, str) else ""
    r.pop("contacto")
    if isinstance(nombre, str) and nombre.strip() and not r.get("nombre"):
        r["nombre"] = nombre.strip()[:60]


class Adultos:
    # ------------------------------------------------------------ utilidades
    def modo_adulto(self):
        return bool(self.cfg["adultos"])

    def dato_adulto(self, clave):
        datos = self.datos.get("adultos", {}).get(clave, [])
        if clave == "personas":                                 # y la gente de la calle con la que te has dado el número (1.7.7)
            contactos = [r["contacto"] for r in self.j.relaciones.values() if isinstance(r.get("contacto"), dict) and r["contacto"].get("id")]
            if contactos:
                datos = list(datos) + contactos
            m = getattr(self.j, "mente", None)
            fuera = set(m.get("relevados") or ()) if isinstance(m, dict) else set()      # quien siguió tu historia al morir eres tú (vida_sigue.py)
            fuera |= set(self.j.agresion_social.muertos)          # y quien murió a tus manos ya no está (agresion_social.py)
            if fuera:
                return [x for x in datos if x.get("id") not in fuera]
        return datos

    def sustancia(self, ident):
        return next((s for s in self.dato_adulto("sustancias") if s["id"] == ident), None)

    def arquetipo(self, s):
        """El arquetipo de una sustancia (sustancias.json), o None si no dice ninguno (un mod antiguo)."""
        a = (s or {}).get("arquetipo")
        return next((x for x in self.datos.get("arquetipos_sustancias", []) if x.get("id") == a), None) if a else None

    def ficha_sustancia(self, s):
        """La ayuda de F1 de una sustancia: lo que hace en el juego, su arquetipo y sus riesgos."""
        a = self.arquetipo(s)
        texto = s.get("desc", "")
        if a:
            texto += " " + tr("Arquetipo: {nombre}. {desc} Riesgos: {riesgos}").format(nombre=a.get("nombre", a["id"]), desc=a.get("desc", ""), riesgos=a.get("riesgos", ""))
        return texto.strip()

    # ------------------------------------------------- fases y lo afectado que vas
    def fase_efecto(self, e):
        """(fase, fuerza de 0 a 1) de una toma: subida, pico o bajada; el bajón va aparte."""
        if e.get("bajon"):
            return "bajon", 0.0
        total = float(e.get("total") or (self.sustancia(e["id"]) or {}).get("duracion") or e["t"] or 1.0)
        hecho = max(0.0, min(1.0, 1.0 - e["t"] / total)) if total > 0 else 1.0
        sube, baja = AJS("subida_pct") / 100.0, AJS("bajada_pct") / 100.0
        f_sube, f_baja = AJS("subida_fuerza") / 100.0, AJS("bajada_fuerza") / 100.0
        if hecho < sube:
            return "subida", f_sube + (1.0 - f_sube) * hecho / sube
        if hecho > 1.0 - baja:
            return "bajada", 1.0 - (1.0 - f_baja) * (hecho - (1.0 - baja)) / baja
        return "pico", 1.0

    def deterioro(self):
        """Lo afectado que vas, de 0 a 100. Cada toma cubre una parte de lo que queda: nunca pasa de 100."""
        if not self.modo_adulto():
            return 0.0
        libre = 1.0
        for e in self.j.efectos:
            if e.get("bajon"):
                continue
            s = self.sustancia(e["id"])
            a = self.arquetipo(s) or {}
            base = (s or {}).get("deterioro", a.get("deterioro", 0))
            try:
                x = max(0.0, min(95.0, float(base))) / 100.0
            except (TypeError, ValueError):
                continue
            libre *= 1.0 - x * self.fase_efecto(e)[1]
        return round((1.0 - libre) * 100.0, 1)

    def nivel_deterioro(self):
        """0 despejado, 1 leve, 2 moderado, 3 severo."""
        d = self.deterioro()
        return 3 if d >= AJS("severo") else 2 if d >= AJS("moderado") else 1 if d >= AJS("leve") else 0

    def deterioro_txt(self):
        return NIVELES[self.nivel_deterioro()]

    def sin_consentimiento(self, nombre=None):
        """Con lo afectado que vas en severo, nada íntimo con nadie (issue 51). Lo dice y devuelve True si lo impide."""
        if self.nivel_deterioro() < 3:
            return False
        self.app.son("error")
        self.decir(AJS.frase("frases_sin_consentimiento", n=nombre) if nombre else AJS.frase("frases_sin_consentimiento_solo"), True)
        return True

    def _avisar_deterioro(self):
        """Dice cómo vas cuando cambia de nivel. Solo cuando cambia, para no repetir."""
        j = self.j
        nivel = self.nivel_deterioro()
        if nivel != j.nivel_aviso:
            j.nivel_aviso = nivel
            self.decir(AJS.frase("frases_nivel_%d" % nivel))

    def _mezclas(self, nueva=None):
        """{riesgo: (tomas activas, sustancias distintas)} de lo que llevas encima, contando la nueva toma si la hay."""
        out = {}
        ids = [e["id"] for e in self.j.efectos if not e.get("bajon")] + ([nueva] if nueva else [])
        for ident in ids:
            for r in (self.arquetipo(self.sustancia(ident)) or {}).get("mezcla", []):
                n, distintas = out.get(r, (0, set()))
                out[r] = (n + 1, distintas | {ident})
        return {r: (n, len(d)) for r, (n, d) in out.items()}

    def persona_social(self, ident):
        return next((p for p in self.dato_adulto("personas") if p["id"] == ident), None)

    def nombre_social(self, ident, defecto=None):
        """El nombre de una persona de tu vida social, por su identificador: la de los datos, quien te dio su número en
        la calle o en Brava Cita (sus datos van en su relación), el nombre que salvó una partida antigua que perdió esos
        datos, o el que se guardó con ella en una quedada o un paseo. Nunca el identificador («contacto_» y treinta y dos
        letras y números): si no se sabe, `defecto` o «alguien»."""
        j = self.j
        if ident:
            for x in self.datos.get("adultos", {}).get("personas", []) + self.datos.get("perfiles_esquiva", []):
                if isinstance(x, dict) and x.get("id") == ident and x.get("nombre"):
                    return str(x["nombre"])
            r = j.relaciones.get(ident) if isinstance(j.relaciones, dict) else None
            if isinstance(r, dict):
                c = r.get("contacto")
                if isinstance(c, dict) and c.get("nombre"):
                    return str(c["nombre"])
                if r.get("nombre"):
                    return str(r["nombre"])
            a = getattr(self, "acompanante", None)
            for x in list(getattr(j, "quedadas", None) or []) + [a]:
                if isinstance(x, dict) and ident in (x.get("con"), x.get("pid")) and x.get("nombre"):
                    return str(x["nombre"])
        return defecto if defecto is not None else tr("alguien")

    # ------------------------------------------------------ ánimo y reputación
    def animo_txt(self):
        a = self.j.animo
        return tr("por los suelos") if a < 20 else "bajo" if a < 40 else "normal" if a < 65 else "bueno" if a < 85 else tr("por las nubes")

    def reputacion_txt(self):
        r = self.j.reputacion
        return tr("nadie te conoce") if r < 5 else tr("empiezan a conocerte") if r < 20 else tr("te respetan") if r < 50 else tr("te temen") if r < 90 else tr("eres una leyenda")

    def cambiar_animo(self, n, motivo=None):
        j = self.j
        antes = self.animo_txt()
        j.animo = max(0.0, min(100.0, j.animo + n))
        ahora = self.animo_txt()
        if ahora != antes:
            self.son("animo_sube" if n > 0 else "animo_baja", cat="interfaz")
            self.decir((f"{motivo}. " if motivo else "") + tr('Tu ánimo ahora es {ahora}.').format(ahora=(ahora)))

    def cambiar_reputacion(self, n):
        antes = self.reputacion_txt()
        if n > 0:
            n *= self.vp_factor_fama()                           # tu imagen impone, o da risa (vida_protagonista.py)
        self.j.reputacion = max(0.0, self.j.reputacion + n)
        if self.reputacion_txt() != antes:
            self.son("fama", cat="interfaz")
            self.decir(tr('Tu fama en la calle cambia: {reputacion_txt}.').format(reputacion_txt=(self.reputacion_txt())))

    def mod_punteria(self):
        m = 0.04 if self.j.animo >= 75 else -0.06 if self.j.animo <= 25 else 0.0
        m += self.mv_mod_punteria() + self.sis.salud.mod_punteria() + self.sis.heridas.mod_punteria()      # pensamientos, hábitos y estar malo (mente.py, salud.py)
        for e in self.j.efectos:
            m += e.get("punteria", 0.0)
        if self._abstinencia():
            m -= 0.06
        return m

    def mod_velocidad(self):
        m = (0.9 if self.j.animo <= 25 else 1.0) * self.vp_factor_velocidad() * self.vs_factor_velocidad() * self.sis.salud.factor_velocidad() * self.sis.heridas.factor_velocidad() * self.sis.combate_mas.velocidad()      # los años, la forma y estar malo
        for e in self.j.efectos:
            m *= e.get("velocidad", 1.0)
        return m

    def mod_dano(self):
        m = 1.0
        for e in self.j.efectos:
            m *= e.get("dano", 1.0)
        if self._abstinencia():
            m *= 1.2
        return m

    def deriva(self):
        return sum(e.get("deriva", 0.0) for e in self.j.efectos)

    # ---------------------------------------------------------------- consumo
    def _abstinencia(self):
        """El mono: solo con el modo adulto, que es donde se cura (la desintoxicación del hospital) y donde baja con los días."""
        j = self.j
        if not self.modo_adulto():
            return False
        return any(nivel >= 40 and self.dia - j.ultima_dosis.get(s, self.dia) >= 1 for s, nivel in j.adiccion.items())

    def consumir(self, ident, de_inventario=True):
        j = self.j
        s = self.sustancia(ident)
        if s is None or self.fam_bloquea_sustancias():         # embarazada, nada (familia.py)
            return
        if de_inventario:
            if j.sustancias.get(ident, 0) <= 0:
                self.decir(tr('No te queda {lower}.').format(lower=(s['nombre'].lower())), True)
                return
            j.sustancias[ident] -= 1
        activas = sum(1 for e in j.efectos if e["id"] == ident and not e.get("bajon"))
        mezclas = self._mezclas(ident)                           # antes de añadirla: cuenta la toma nueva una vez
        j.efectos.append({"id": ident, "t": float(s["duracion"]), "total": float(s["duracion"]), "fase": "subida",
                          "punteria": s.get("punteria", 0.0), "velocidad": s.get("velocidad", 1.0),
                          "dano": s.get("dano", 1.0), "deriva": s.get("deriva", 0.0), "tono": s.get("tono", 0.0)})
        j.adiccion[ident] = min(100.0, j.adiccion.get(ident, 0.0) + s.get("adiccion", 0))
        j.ultima_dosis[ident] = self.dia
        j.stats["consumos"] = j.stats.get("consumos", 0) + 1
        if ident == "alcohol":
            self.sis.salud.al_beber()                            # pasarse con las copas trae resaca (salud.py)
        sonido = s.get("sonido") or {"alcohol": "tomar_copa"}.get(ident, "tomar_" + ident)      # la que dice su sonido (la Niebla, voluntad.py)
        self.son(sonido if sonido in self.mez.sonidos else "comer", cat="interfaz")
        self.decir(tr('Tomas {unidad} de {lower}.').format(unidad=(s['unidad']), lower=(s['nombre'].lower())), True)
        self.cambiar_animo(s.get("animo", 0))
        if activas + 1 >= s.get("sobredosis", 99):
            self.sobredosis(s)
            return
        mezcla = [n for n, distintas in mezclas.values() if distintas >= 2]   # la misma sustancia sola ya la cuenta la sobredosis
        if mezcla and max(mezcla) >= AJS.entero("mezcla_riesgo"):
            self.sobredosis(s)
            return
        if activas + 1 == s.get("sobredosis", 99) - 1:
            self.decir(tr("Notas que te has pasado. Una más y acabas en el hospital."))
        elif mezcla and max(mezcla) >= AJS.entero("mezcla_aviso"):
            self.decir(AJS.frase("frases_mezcla"))
        nivel = j.adiccion[ident]
        if nivel >= 40 and nivel - s.get("adiccion", 0) < 40:
            self.son("abstinencia", cat="interfaz")
            self.decir(tr('Empiezas a necesitar {lower}. Si pasas un día sin tomar, lo notarás: peor puntería, peor ánimo y más daño. En un hospital pueden desintoxicarte.').format(lower=(s['nombre'].lower())))

    def sobredosis(self, s):
        if self.transicion or self.sis.suenos_noche.interceptar("sobredosis"):
            return
        from .menus import Dialogo
        j = self.j
        self.transicion = True
        j.efectos = []
        j.nivel_aviso = 0
        j.stats["sobredosis"] = j.stats.get("sobredosis", 0) + 1
        self.son("sobredosis", cat="interfaz")
        self.app.vibrar(1.0, 0.3, 900)
        if j.veh:
            self.salir_vehiculo(forzado=True)
        self._fin_persecucion()
        if self.trabajo:
            self.terminar_trabajo(None)
        coste = min(j.dinero, self.precio("hospital_sobredosis", 400))
        j.dinero -= coste
        h = self._reaparecer("hospital")
        j.salud = max(20.0, j.salud_max * 0.4)
        self.pasar_horas(12)
        j.animo = max(0.0, j.animo - 25)
        self.cancelar_gps()

        def fin():
            self.transicion = False
            if self.mision and not self.mision_en_escena():
                self.fallar_mision(tr("Has perdido el conocimiento."))
        self.app.abrir(Dialogo(self.app, [(tr("Narrador"), tr('El mundo se apaga de golpe. Demasiado {lower}. Despiertas doce horas después en {nombre} con un gotero en el brazo, {coste} euros menos y la peor resaca de tu vida.').format(lower=(s['nombre'].lower()), nombre=(h.nombre), coste=(coste)))], fin))

    def actualizar_adultos(self, dt):
        j = self.j
        base = 0.72 if getattr(self, "lento", False) else 1.0          # con el tiempo lento, todo suena más grave
        if not j.efectos:
            if self.mez.tono_mundo != base:
                self.mez.tono_mundo = base
            if j.nivel_aviso:
                self._avisar_deterioro()
            return
        tono = 0.0
        for e in list(j.efectos):
            e["t"] -= dt
            tono += e.get("tono", 0.0)
            if not e.get("bajon") and e["t"] > 0:
                fase = self.fase_efecto(e)[0]
                if fase != e.get("fase", "subida"):
                    e["fase"] = fase
                    ultima = max((x for x in j.efectos if x["id"] == e["id"] and not x.get("bajon")), key=lambda x: x["t"])
                    a = self.arquetipo(self.sustancia(e["id"]))
                    frase = (a or {}).get("frase_" + fase)
                    if frase and ultima is e:                    # con varias tomas de lo mismo, solo lo cuenta la última
                        self.decir(frase)
            if e["t"] <= 0:
                j.efectos.remove(e)
                if not e.get("bajon"):
                    s = self.sustancia(e["id"])
                    b = (s or {}).get("bajon")
                    if b and not any(x["id"] == e["id"] and not x.get("bajon") for x in j.efectos):
                        j.efectos.append({"id": e["id"], "bajon": True, "t": float(b.get("duracion", 60)), "punteria": b.get("punteria", 0.0)})
                        self.son("bajon", cat="interfaz")
                        self.decir(tr('Se pasa el efecto de {lower} y llega el bajón.').format(lower=(s['nombre'].lower())))
                        self.cambiar_animo(b.get("animo", 0))
                        if b.get("salud"):
                            j.salud = max(5.0, j.salud + b["salud"])
        self.mez.tono_mundo = (1.0 + tono * math.sin(self.t * 1.7) if tono else 1.0) * base
        self._avisar_deterioro()

    def pasar_efectos(self, segundos):
        """Al dormir o pasar horas de golpe, el efecto también pasa: lo que se acaba deja su bajón, como al despertar.
        Un minuto del reloj del juego son dos segundos de efecto con el día normal (lo que diga la duración del día, duracion_dia.py)."""
        for e in self.j.efectos:
            if e.get("bajon") or e["t"] <= segundos:
                e["t"] = e["t"] - segundos if e.get("bajon") else 0.0
            else:
                e["t"] -= segundos
                e["fase"] = self.fase_efecto(e)[0]
        if self.j.efectos:
            self.actualizar_adultos(0.0)

    def dia_adultos(self):
        """Lo que cambia cada medianoche: ánimo, adicciones y relaciones."""
        j = self.j
        # el ánimo tiende a 55, con ayuda de la pareja y del perro
        j.animo += (55 - j.animo) * 0.12 + (2 if j.perro else 0)
        if not self.vida_sentimental():
            j.animo = max(0.0, min(100.0, j.animo))
            return
        for ident in list(j.adiccion) if self.modo_adulto() else ():
            if self.dia - j.ultima_dosis.get(ident, self.dia) >= 1:
                if j.adiccion[ident] >= 40:
                    self.son("abstinencia", cat="interfaz")
                    s = self.sustancia(ident)
                    self.cambiar_animo(-10, tr('Tu cuerpo pide {v}').format(v=(s['nombre'].lower() if s else ident)))
                j.adiccion[ident] = max(0.0, j.adiccion[ident] - 3)
                if j.adiccion[ident] <= 0:
                    del j.adiccion[ident]
        for pid, r in list(j.relaciones.items()):
            p = self.persona_social(pid)
            if p is None:
                continue
            dias = self.dia - r.get("ultimo", self.dia)
            if r["estado"] == "pareja":
                if dias >= 3:
                    r["afinidad"] = max(0, r["afinidad"] - 3)
                    if dias in (3, 6):
                        self.decir(tr('{nombre} te escribe: hace días que no sabe de ti. Llámale o quedad, desde el móvil, en Vida social.').format(nombre=(p['nombre'])))
                else:
                    j.animo += 3
                    if random.random() < 0.12:
                        self.dar_dinero(random.randint(20, 80), tr('{nombre} te ha dejado un detalle en casa').format(nombre=(p['nombre'])))
                if r["afinidad"] < 30 and not self.sis.prision_fuera.aguanta_pareja(pid) and not self.sep_separar(pid, "desgaste"):      # casados: os separáis (divorcio.py)
                    self.marcar_ruptura(r)
                    r.pop("compromiso", None)
                    j.pareja = ""
                    self.son("ruptura", cat="interfaz")
                    self.cambiar_animo(-25, tr('{nombre} te ha dejado').format(nombre=(p['nombre'])))
                    self.decir(self.sis.prision_fuera.motivo_ruptura(r))      # y por qué, que antes no se decía (prision_fuera.py)
            elif dias >= 4 and r["estado"] != "ex":
                r["afinidad"] = max(0, r["afinidad"] - 1)
        j.animo = max(0.0, min(100.0, j.animo))
        from .encuentros import invitacion_diaria
        invitacion_diaria(self)                                  # a lo mejor, hoy alguien te invita a salir (1.7.7)

    # -------------------------------------------------------------- relaciones
    def marcar_ruptura(self, r):
        """Se acaba una relación, la dejes tú o te deje: pasa a ex y se apunta el día, para los días de hielo (hielo_ex)."""
        r["estado"] = "ex"
        r["ruptura_dia"] = self.dia
        hijos = self.fam_ruptura(r)                              # vuestros hijos: la custodia (familia.py)
        if hijos:
            self.decir(hijos)

    def relacion_ia_txt(self, pid):
        """Lo que sois el jugador y esta persona, para la IA de conversación (foro, 1.8.1: tu mujer o tu marido contestaba
        como si nunca os hubierais casado). Pareja, prometidos o casados, desde cuándo, si vivís juntos y cómo os va."""
        j = self.j
        r = j.relaciones.get(pid) if isinstance(j.relaciones, dict) else None
        if not isinstance(r, dict):
            return ""
        yo = j.nombre

        def hace(dia):
            try:
                n = max(0, int(self.dia) - int(dia))
            except (TypeError, ValueError):
                return ""
            return tr("hoy mismo") if n == 0 else tr("hace un día") if n == 1 else tr('hace {n} días').format(n=n)
        partes = []
        if j.pareja == pid:
            comp = r.get("compromiso")
            if comp == "casados":
                partes.append(tr('{yo} y tú estáis casados: es tu marido o tu mujer, y tú lo eres de {yo}.').format(yo=yo) +
                              (" " + tr('Os casasteis {hace}.').format(hace=hace(r["boda_dia"])) if r.get("boda_dia") is not None else ""))
            elif comp == "prometidos":
                partes.append(tr('{yo} y tú sois pareja y estáis prometidos: os vais a casar.').format(yo=yo) +
                              (" " + tr('Os prometisteis {hace}.').format(hace=hace(r["compromiso_dia"])) if r.get("compromiso_dia") is not None else ""))
            else:
                partes.append(tr('{yo} y tú sois pareja.').format(yo=yo) +
                              (" " + tr('Empezasteis a salir {hace}.').format(hace=hace(r["pareja_dia"])) if r.get("pareja_dia") is not None else ""))
            if getattr(j, "convive", "") == pid:
                casa = self.lug(getattr(j, "convive_casa", "")) if getattr(j, "convive_casa", "") else None
                partes.append((tr('Vivís juntos, en {casa}.').format(casa=casa.nombre) if casa is not None else tr("Vivís juntos.")) +
                              (" " + tr('Os fuisteis a vivir juntos {hace}.').format(hace=hace(j.convive_desde)) if getattr(j, "convive_desde", None) is not None else ""))
            else:
                partes.append(tr("No vivís juntos."))
            partes.append(self.fam_ia_txt(pid))                  # los hijos, el embarazo o la adopción (familia.py)
            partes.append(tr('Cómo os va ahora: {txt}.').format(txt=self.afinidad_txt(r)))
            partes.append(self.sis.pareja_altibajos.ia_txt(pid))   # la racha en que estáis (pareja_altibajos.py)
            partes.append(self.sis.pareja_banda.ia_txt(pid))       # si está en tu banda (pareja_banda.py)
        elif r.get("estado") == "ex":
            partes.append(tr('{yo} fue tu pareja, pero lo dejasteis.').format(yo=yo) +
                          (" " + tr('Rompisteis {hace}.').format(hace=hace(r["ruptura_dia"])) if r.get("ruptura_dia") is not None else ""))
        else:
            partes.append(tr('{yo} es alguien que conoces de tu vida: {txt}.').format(yo=yo, txt=self.afinidad_txt(r)))
        oficio = suenos.oficio_de(self, self.persona_social(pid))
        if oficio:                                               # cumplió su sueño: ya no trabaja donde antes
            partes.append(tr("A qué te dedicas ahora: {oficio}.").format(oficio=oficio))
        return " ".join(x for x in partes if x)

    def hielo_ex(self, r):
        """Cuántos días le quedan a la expareja de resentimiento tras la ruptura (issue 41): mientras tanto corta al
        charlar, cuelga, no contesta, rechaza los gestos, las citas y volver. 0 si no es ex o ya se le ha pasado. Cuánto dura
        está en los datos (encuentros, hielo_ex_dias); a cero, nunca. Una ruptura de antes de la 1.7.6 no tiene día: nada."""
        from .encuentros import AJ
        if not r or r.get("estado") != "ex" or r.get("ruptura_dia") is None:
            return 0
        try:
            return max(0, int(r["ruptura_dia"]) + AJ.entero("hielo_ex_dias") - int(self.dia))
        except (TypeError, ValueError):
            return 0

    def frase_hielo(self, que, pers):
        """La frase cortante de la expareja para charlar, llamada, mensaje, gesto, cita o pedir."""
        from .encuentros import AJ
        return AJ.frase("frases_hielo_" + que, n=pers["nombre"])

    def relacion(self, pid):
        return self.j.relaciones.setdefault(pid, {"estado": "conocida", "afinidad": 5, "ultimo": self.dia, "hoy": {}})

    def afinidad_txt(self, r):
        a = r["afinidad"]
        return tr("os acabáis de conocer") if a < 15 else tr("os caéis bien") if a < 35 else tr("hay confianza") if a < 55 else tr("hay mucha química") if a < 80 else tr("estáis locos el uno por el otro")

    def _hecho_hoy(self, r, que):
        hoy = r.setdefault("hoy", {})
        if hoy.get(que) == self.dia:
            return True
        hoy[que] = self.dia
        return False

    def sumar_afinidad(self, pid, n):
        r = self.relacion(pid)
        sis = getattr(self, "sis", None)
        if sis is not None:
            n = sis.esquiva.afinidad(pid, n)                     # con la persona que no se deja conquistar, todo cuesta más (esquiva.py)
        if n > 0 and self.j.pareja == pid and int(r.get("desconfia_hasta", 0)) > self.dia:
            n = max(1, n // 2)                                   # mientras no se fía de ti, lo que hacéis juntos acerca la mitad (encuentros.py)
        r["afinidad"] = max(0, min(100, r["afinidad"] + n))
        r["ultimo"] = self.dia
        j = self.j
        if n > 0 and pid and pid == j.convive and hasattr(self, "visto_con_pareja"):     # lo que hacéis juntos, cara a cara, cuenta como pasar por casa (1.8.4, foro)
            from . import encuentros
            pers = self.persona_social(pid)
            if pers is not None and encuentros.juntos(self, pers):
                self.visto_con_pareja(pid)
        self.son("afinidad_sube" if n >= 0 else "afinidad_baja", cat="interfaz")
        return r

    def celos(self, con_quien=None, tipo="cita", nombre=None):
        """Si tienes pareja y haces algo a sus espaldas, puede enterarse. `tipo`: cita, gesto (un beso, un baile), noche,
        aventura o club. Con la opción realista (1.8.4) solo si hay forma de enterarse, ahora o días después
        (pareja_se_entera.py); con «al momento», como antes: a veces en el acto, esté donde esté."""
        j = self.j
        if not j.pareja or j.pareja == con_quien:
            return False
        tipo = self.sis.amistades.tipo_celos(con_quien, tipo)   # una salida de amigos no es un ligue, y la opción Celos de tu pareja (amistades.py)
        if tipo is None:
            return False
        from . import pareja_se_entera
        if pareja_se_entera.modo(self) != "al_momento":
            return pareja_se_entera.indiscrecion(self, con_quien, tipo, nombre)
        if random.random() * 100 < pareja_se_entera.AJ("al_momento_pct"):
            return self.celos_descubre()
        return False

    def celos_descubre(self, previo=""):
        """Tu pareja se ha enterado: se aleja y desconfía unos días; si vuelve a pasar, o ya no queda afinidad, se acabó.
        `previo`: cómo se ha enterado, dicho antes (pareja_se_entera.py)."""
        j = self.j
        if not j.pareja:
            return False
        if previo:
            self.decir(previo)
        from . import encuentros
        p = self.persona_social(j.pareja)
        r = self.relacion(j.pareja)
        reincide = encuentros.herir(self, j.pareja)          # la herida dura días; si vuelve a pasar mientras tanto, se acabó
        r["afinidad"] = max(0, r["afinidad"] - 35)
        self.son("afinidad_baja", cat="interfaz")
        self.cambiar_animo(-15)
        if reincide:
            r["afinidad"] = min(r["afinidad"], 25)
        if r["afinidad"] < 30:
            if self.sep_separar(j.pareja, "infidelidad"):    # casados y con la opción: separación, no un matrimonio borrado (divorcio.py)
                return True
            self.son("ruptura", cat="interfaz")
            self.marcar_ruptura(r)
            j.pareja = ""
            self.decir(tr('{nombre} se ha enterado de todo y no quiere volver a verte.').format(nombre=(p['nombre'])))
        else:
            self.decir(tr('{nombre} se ha enterado y le has hecho mucho daño. Vas a tener que ganarte otra vez su confianza: unos días en los que lo que hagáis juntos acerca la mitad. Pedirle perdón en persona ayuda. Si vuelve a pasar mientras tanto, se acabó.').format(nombre=(p['nombre'])))
        return True

    # ---------------------------------------------------------------- trapicheo
    def carga(self):
        return sum(n for s, n in self.j.sustancias.items() if s != "alcohol")

    def precio_sustancia(self, ident, lugar):
        """Precio del día en un proveedor. Cambia cada día y con cada sitio; a veces hay ganga o escasez."""
        s = self.sustancia(ident)
        rng = random.Random(f"{self.dia}:{lugar.id}:{ident}")
        f = float(lugar.get("factor", {}).get(ident, 1.0)) * rng.uniform(0.75, 1.3)
        suerte = rng.random()
        nota = ""
        if suerte < 0.08:
            f *= 0.45
            nota = "ganga"
        elif suerte > 0.92:
            f *= 1.9
            nota = "escasez"
        f *= 1.0 - min(0.15, self.j.reputacion / 600.0)
        f *= self.factor_proveedor(lugar)                        # si le has asaltado, puede que te cobre más una temporada
        return max(1, int(round(s["precio"] * f))), nota

    def precio_calle(self, ident):
        s = self.sustancia(ident)
        x, y = self.pos()
        b = self.mundo.barrio(x, y)["id"]
        extra = 1.2 if b in self.j.territorios else 1.0
        return int(s["precio"] * 1.7 * extra * self.factor_barrio(b) * self.sis.mercado.factor("droga"))      # hoy en este barrio (tactica.py) y lo que has vendido (mercado_vivo.py)

    def ofrecer_mercancia(self):
        """Vender al menudeo al peatón que tienes al lado."""
        j = self.j
        cerca = [p for p in self.personas if p.tipo == "civil" and not p.muerto and p.dist(j.x, j.y) < 4.5]
        if not cerca:
            self.decir(tr("No hay nadie a tu lado a quien ofrecer."), True)
            return
        tengo = [s for s, n in j.sustancias.items() if n > 0 and s != "alcohol"]
        if not tengo:
            self.decir(tr("No llevas mercancía encima."), True)
            return
        p = min(cerca, key=lambda p: p.dist(j.x, j.y))
        if getattr(p, "ofrecido", False):
            self.decir(tr("A ese ya le has ofrecido."), True)
            return
        p.ofrecido = True
        azar = random.random()
        if azar < 0.08:
            self.son("paisano", xy=(p.x, p.y))
            self.app.vibrar(0.8, 0.8, 300)
            self.decir(tr("¡Era un policía de paisano! Saca la placa."), True)
            self.poner_busqueda(2)
            self.cambiar_reputacion(-1)
            return
        if azar < 0.2:
            p.estado = "huye"
            p.t_estado = 10
            self.son("rechazo", xy=(p.x, p.y))
            self.decir(tr("Se indigna y se aleja amenazando con llamar a la policía."), True)
            self.delito(1, tr("venta de sustancias"), siempre=random.random() < 0.5)
            return
        if azar < 0.2 + 0.42 + min(0.2, j.reputacion / 300.0):
            ident = random.choice(tengo)
            s = self.sustancia(ident)
            n = min(j.sustancias[ident], random.randint(1, 3))
            cobro = self.precio_calle(ident) * n
            j.sustancias[ident] -= n
            self.sis.mercado.vendido("droga", n)
            j.stats["vendido"] = j.stats.get("vendido", 0) + cobro
            self.son("trato", xy=(p.x, p.y))
            self.dar_dinero(cobro)
            self.hon_negro(cobro)                                # lo de la droga no se puede justificar (capo.py)
            self.cambiar_reputacion(0.4)
            self.decir(tr('Te compra {n} de {lower} por {cobro} euros. Te quedan {v}.').format(n=(n), lower=(s['nombre'].lower()), cobro=(cobro), v=(j.sustancias[ident])), True)
            self.delito(0.5, tr("venta de sustancias"))
            return
        self.son("rechazo", xy=(p.x, p.y), vol=0.6)
        self.decir(tr("No le interesa."), True)

    def perder_mercancia(self, todo=True):
        j = self.j
        n = self.carga()
        if n <= 0:
            return 0
        for s in list(j.sustancias):
            if s != "alcohol":
                j.sustancias[s] = 0 if todo else j.sustancias[s] // 2
        return n
